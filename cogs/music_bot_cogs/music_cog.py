
import discord
from discord.ext import commands, tasks
import asyncio
import time
import random
import shutil

import yt_dlp

from own_utils import chooseFaceFromCategory, canUseCommand
from my_constants import BOT_MESSAGES
from my_constants import WAIT_BEFORE_JOIN_CHECK
from classes.file_paths import BotPaths
from classes.bot_faces import Faces

#commands to controll playing music/audio in voicechat

class PlayList():
    PL_name=None
    queue=None
    userID=None
    curIDX=0
    supressLastAfterPlay=False


class Music(commands.Cog):
    def __init__(self,bot):
        self.bot=bot
        self.volume=0.02
        self.curentPlayList=PlayList()


    async def play_sound(self, ctx, path:str, volume:float=1.0):
        if ctx.author.voice is None or ctx.author.voice.channel is None:
            await ctx.send("You must be in a voice channel.")
            return
        channel=ctx.author.voice.channel
        beforeChannel=None
        vc=ctx.voice_client
        was_connected=vc is not None
        if vc is None:
            vc=await channel.connect()
        elif vc.channel!=channel:
            beforeChannel=vc.channel
            await vc.move_to(channel)
        # Stop any previous playback before creating the new source.
        if vc.is_playing() or vc.is_paused():
            vc.stop()
        loop=asyncio.get_running_loop()
        finished=asyncio.Event()
        start_time=time.monotonic()

        def after_playing(error):
            elapsed=time.monotonic()-start_time
            if error:
                self.bot.logger.printLog("sub_error",f"Playback error after {elapsed:.2f}s: {error!r}")
            else:
                self.bot.logger.printLog("sub_debug",f"Playback finished after {elapsed:.2f}s")
            loop.call_soon_threadsafe(finished.set)
        source=None
        try:
            source=discord.PCMVolumeTransformer(discord.FFmpegPCMAudio(path,before_options="-nostdin",options="-loglevel warning",),volume=max(0.0, min(2.0, volume)))
            vc.play(source, after=after_playing)
            self.bot.logger.printLog("sub_debug", f"Started playback: {path}")
            await finished.wait()
        except Exception as e:
            self.bot.logger.printLog("sub_error",f"Could not play {path}: {type(e).__name__}{e!r}")
            raise
        finally:
            if source is not None:
                source.cleanup()
            if not was_connected and vc.is_connected():
                await vc.disconnect()
            if beforeChannel!=None:
                await vc.move_to(beforeChannel)

    @commands.command()
    async def status(self,ctx):
        await ctx.reply(BOT_MESSAGES.MUSIC.STATUS[f"M{self.bot.id}"])

    @commands.command()
    async def join(self,ctx,silently:int=0):
        self.bot.logger.printLog("sub_debug","Join command in sub bot")
        if not await canUseCommand(ctx,2,True,True):
            return
        await asyncio.sleep(self.bot.id*WAIT_BEFORE_JOIN_CHECK)
        channel=ctx.author.voice.channel
        bots=[
            member for member in channel.members
            if member.bot and member.id!=self.bot.user.id
        ]
        if bots:
            return
        if ctx.guild.voice_client==None:
            try:
                await channel.connect()
                if silently!=0:
                    return
                await self.play_sound(ctx,str(BotPaths.sounds_folder / BotPaths.vcSounds.JOIN_REM),volume=0.2)
            except asyncio.TimeoutError:
                self.bot.logger.printLog("sub_error","Sub bot join timeout")

    @commands.command()
    async def leave(self,ctx):
        if not await canUseCommand(ctx,2,True,True):
            return
        if ctx.voice_client:
            if ctx.author.voice.channel == ctx.voice_client.channel:
                await ctx.guild.voice_client.disconnect()
    
    @commands.command()
    async def volume(self,ctx,volume:float=None):
        if not await canUseCommand(ctx,2,True,True,True):
            return
        if ctx.voice_client:
            if ctx.author.voice.channel == ctx.voice_client.channel:
                if volume==None:
                    v=self.volume*100
                    await ctx.send(f"Volume is set to **{v}%**")
                    return
                if not (0<=volume and volume<=100):
                    await ctx.send("Volume must be between 0 and 100.")
                    return

                self.volume=volume/100
                voice=ctx.voice_client
                if voice and voice.is_playing():
                    if isinstance(voice.source, discord.PCMVolumeTransformer):
                        voice.source.volume=self.volume
                await ctx.send(f"Volume set to **{volume}%**")
        
    @commands.command()
    async def stops(self,ctx):
        if not await canUseCommand(ctx,2,True,True,True):
            return
        if ctx.voice_client:
            if ctx.author.voice.channel == ctx.voice_client.channel:
                self.curentPlayList.supressLastAfterPlay=True
                await self.play_sound(ctx,str(BotPaths.sounds_folder / BotPaths.vcSounds.SILENCE),volume=1.0)


    @commands.command()
    async def play(self, ctx, url: str):
        def get_audio_info(url):
            with yt_dlp.YoutubeDL({"format": "bestaudio/best","noplaylist": True,"quiet": True,}) as ydl:
                return ydl.extract_info(url, download=False)
        
        def after_playing(error):
            if error:
                self.bot.logger.printLog("sub_error",f"Playback error: {error}")
            
            if self.curentPlayList.supressLastAfterPlay or self.bot.dangerousPlayAfterOverride:
                self.bot.logger.printLog("info","Supressed or dangerous overode.")
                self.curentPlayList.supressLastAfterPlay=False
                self.bot.dangerousPlayAfterOverride=False
                self.bot.dangerousPlayAfter=False
                return
            if self.curentPlayList.queue==None:
                self.bot.dangerousPlayAfter=False
                self.bot.logger.printLog("info","Queue is none.")
                return
            
            self.bot.logger.printLog("info","Attempting to play next.")
            self.curentPlayList.curIDX+=1
            if self.curentPlayList.curIDX==len(self.curentPlayList.queue):
                self.curentPlayList=PlayList()
                self.bot.logger.printLog("info","End of playlist.")
                self.bot.dangerousPlayAfter=False
                return
            nextUrl=self.curentPlayList.queue[self.curentPlayList.curIDX]
            self.bot.loop.call_soon_threadsafe(lambda: asyncio.create_task(self.play(ctx,nextUrl)))
            
        if not await canUseCommand(ctx,2,True,inVoice=True,tellReason=True):
            return
        
        self.bot.dangerousPlayAfter=False
        
        channel=ctx.author.voice.channel
        voice=ctx.voice_client

        if voice is None:
            voice=await channel.connect()
        elif voice.channel!=channel:
            await voice.move_to(channel)

        if voice.is_playing() or voice.is_paused():
            voice.stop()

        await ctx.send("Loading audio...")

        try:
            info=await asyncio.to_thread(get_audio_info, url)
            audio_url=info["url"]
            title=info.get("title", "Unknown title")

            FFMPEG_OPTIONS={
                "before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
                "options": "-vn",
            }
            source=discord.PCMVolumeTransformer(
                discord.FFmpegPCMAudio(audio_url, **FFMPEG_OPTIONS),
                volume=self.volume
            )

            voice.play(source,after=after_playing)
            await ctx.send(f"Now playing: **{title}**")

        except Exception as e:
            await ctx.send(f"Could not play audio: {type(e).__name__}")



    
        
    @commands.command()
    async def playPL(self,ctx,name:str=None,idx:int=1):
        """
        idx defaults to one because user expects 1 to be the first item
        later we do `idx-1`
        """
        if not await canUseCommand(ctx,2):
            return
        if not (ctx.voice_client and ctx.author.voice.channel == ctx.voice_client.channel):
            return

        if "playlists" not in self.bot.user_playlists[str(ctx.author.id)]:
            await ctx.reply("You don't have any playlists.\nCreate one with `!createPL <playlist name>`!")
            return
        if name is None:
            await ctx.reply("Give me the name of the playlist you want to play.\nYou can view your playlists with `!playlists`!")
            return
        if name not in self.bot.user_playlists[str(ctx.author.id)]["playlists"]:
            await ctx.reply("You don't have a playlist with that name.\nCreate one with `!createPL <playlist name>`!\nSee your playlists with `!playlists`!")
            return
        if self.curentPlayList.queue!=None and not await canUseCommand(ctx,1,tellReason=False):
            await ctx.reply("There is a playlist already playing somewhere.\nUse `!stopPL` to stop it if it's yours!")
            return
        if len(self.bot.user_playlists[str(ctx.author.id)]["playlists"][name])==0:
            await ctx.reply("This playlist is empty.\nUse `!addtoPL <youtube link/URL>` to add more links to it!")
            return
        self.curentPlayList.supressLastAfterPlay=False
        self.curentPlayList.curIDX=idx-1
        self.curentPlayList.userID=ctx.author.id
        self.curentPlayList.queue=list(self.bot.user_playlists[str(ctx.author.id)]["playlists"][name])
        self.curentPlayList.PL_name=name
        await ctx.reply(f"Playing playlist {name}")
        await ctx.invoke(self.bot.get_command("play"),url=self.bot.user_playlists[str(ctx.author.id)]["playlists"][name][idx-1])
        
    @commands.command()
    async def stopPL(self,ctx):
        if not await canUseCommand(ctx,2):
            return
        if not (ctx.voice_client and ctx.author.voice.channel == ctx.voice_client.channel):
            return

        if self.curentPlayList.userID==None:
            await ctx.reply("There isn't a active playlist.")
            return
        if self.curentPlayList.userID!=ctx.author.id and not await canUseCommand(ctx,1,tellReason=False):
            await ctx.reply("You are not the user who started this playlist.\nThe playlist must end or the user must stop it.")
            return
        
        #self.bot.logger.printLog("info","stopPL reset")
        self.curentPlayList=PlayList()
        self.curentPlayList.supressLastAfterPlay=True
        await ctx.reply("Stoping playlist.")
        await self.play_sound(ctx,str(BotPaths.sounds_folder / BotPaths.vcSounds.SILENCE),volume=1.0)

    @commands.command()
    async def playNEXT(self,ctx):
        if not await canUseCommand(ctx,2):
            return
        if not (ctx.voice_client and ctx.author.voice.channel == ctx.voice_client.channel):
            return
        
        if self.curentPlayList.userID!=ctx.author.id and not await canUseCommand(ctx,1,tellReason=False):
            await ctx.reply("You are not the user who started this playlist.\nThe playlist must end or the user must stop it.")
            return
        if self.curentPlayList.userID==None:
            await ctx.reply("There isn't a active playlist.")
            return
        self.curentPlayList.curIDX+=1
        if self.curentPlayList.curIDX>=len(self.curentPlayList.queue):
            await ctx.reply("You reached the end of the playlist.")
            self.curentPlayList=PlayList()
            return
        await ctx.reply("Playing next video.")
        self.curentPlayList.supressLastAfterPlay=True
        await ctx.invoke(self.bot.get_command("play"),url=self.curentPlayList.queue[self.curentPlayList.curIDX])
        
    @commands.command()
    async def playPREV(self,ctx):
        if not await canUseCommand(ctx,2):
            return
        if not (ctx.voice_client and ctx.author.voice.channel == ctx.voice_client.channel):
            return
        
        if self.curentPlayList.userID!=ctx.author.id and not await canUseCommand(ctx,1,tellReason=False):
            await ctx.reply("You are not the user who started this playlist.\nThe playlist must end or the user must stop it.")
            return
        if self.curentPlayList.userID==None:
            await ctx.reply("There isn't a active playlist.")
            return
        self.curentPlayList.curIDX-=1
        if self.curentPlayList.curIDX<0:
            self.curentPlayList.curIDX=0
            await ctx.reply("You are at the beginning of the playlist.")
            return
        await ctx.reply("Playing previous video.")
        self.curentPlayList.supressLastAfterPlay=True
        await ctx.invoke(self.bot.get_command("play"),url=self.curentPlayList.queue[self.curentPlayList.curIDX])

async def setup(bot):
    await bot.add_cog(Music(bot))
