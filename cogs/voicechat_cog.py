
import discord
from discord.ext import commands, tasks
import asyncio
import time
import random
import shutil

import yt_dlp

from own_utils import canUseCommand
from my_constants import MAX_MESSAGE_LEN, MAX_PLAYLIST_PER_USER, MAX_PLAYLIST_PER_USER_HARD
from my_constants import SPECIALCHARACTERS
from my_constants import PLAYLIST_PAGE_LEN
from debug import printLogToDc
from classes.file_paths import BotPaths

from classes.page_buttons import PageButton

#commands to controll playing music/audio in voicechat

class PlayList():
    PL_name=None
    queue=None
    userID=None
    curIDX=0
    supressLastAfterPlay=False


class VoiceChat(commands.Cog):
    def __init__(self,bot):
        self.bot=bot
        self.volume=0.5
        self.curentPlayList=PlayList()


    async def play_sound(self, ctx, path: str,volume:float=1.0):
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
                self.bot.logger.printLog("error",f"Playback error after {elapsed:.2f}s: {error!r}")
            else:
                self.bot.logger.printLog("debug",f"Playback finished after {elapsed:.2f}s")
            loop.call_soon_threadsafe(finished.set)
        source=None
        try:
            source=discord.PCMVolumeTransformer(discord.FFmpegPCMAudio(path,before_options="-nostdin",options="-loglevel warning",),volume=max(0.0, min(2.0, volume)))
            vc.play(source, after=after_playing)
            self.bot.logger.printLog("debug", f"Started playback: {path}")
            await finished.wait()
        except Exception as e:
            self.bot.logger.printLog("error",f"Could not play {path}: {e!r}")
            raise
        finally:
            if source is not None:
                source.cleanup()
            if not was_connected and vc.is_connected():
                await vc.disconnect()
            if beforeChannel!=None:
                await vc.move_to(beforeChannel)



    @commands.command()
    async def join(self,ctx,silently:int=0):
        if not await canUseCommand(ctx,2,True,True):
            return
        if ctx.guild.voice_client!=None:
            await ctx.reply("Sorry I'm busy in another channel. "+chooseFaceFromCategory("nervous"))
        else:
            if ctx.author.voice==None:
                await ctx.reply("You must be in a voice channel so I know which channel to join.")
            else:
                self.bot.logger.printLog("debug","Trying to join.")
                channel=ctx.author.voice.channel
                await channel.connect()
                if silently!=0:
                    return
                message=await channel.send(SPECIALCHARACTERS.EMPTY)
                ctx2=await self.bot.get_context(message)
                await message.delete()
                await ctx2.invoke(self.bot.get_command("join_vc_bot"))

    @commands.command()
    async def leave(self,ctx):
        if not await canUseCommand(ctx,2) and not await canUseCommand(ctx,0,True,False,False):
            return
        if ctx.voice_client:
            if ctx.author.voice==None:
                await ctx.reply("You must be in a voice channel so I know if you are allowed to make me leave.")
            else:
                if ctx.author.voice.channel == ctx.voice_client.channel:
                    await ctx.guild.voice_client.disconnect()
        else:
            await ctx.reply("I'm not in any voice channels.")
    
    @commands.command()
    async def volume(self,ctx,volume:float=None):
        if await canUseCommand(ctx,2,True,True,True):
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
        if await canUseCommand(ctx,2,True,True,True):
            self.curentPlayList.supressLastAfterPlay=True
            await self.play_sound(ctx,str(BotPaths.sounds_folder / BotPaths.vcSounds.SILENCE),volume=1.0)


    @commands.command()
    async def play(self, ctx, url: str):
        def get_audio_info(url):
            with yt_dlp.YoutubeDL({"format": "bestaudio/best","noplaylist": True,"quiet": True,}) as ydl:
                return ydl.extract_info(url, download=False)
        def after_playing(error):
            if error:
                self.bot.logger.printLog("error",f"Playback error: {error}")
            
            if self.curentPlayList.supressLastAfterPlay or self.bot.dangerousPlayAfterOverride:
                self.bot.logger.printLog("info","Supressed or dangerouse overode.")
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
            await ctx.send(f"Could not play audio: {e}")



    @commands.command()
    async def playlists(self, ctx):
        if not await canUseCommand(ctx,2):
            return
        if "playlists" not in self.bot.user_data[str(ctx.author.id)]:
            await ctx.reply("You don't have any playlists.\nCreate one with `!createPL <playlist name>`!")
            return
        msg="You have the following playlist(s):\n==============================="
        extra="\n===============================\nPlay one with `!playPL <playlist name>`!\nSee what is in one of them with `!playlist <playlist name>`!"
        for i in self.bot.user_data[str(ctx.author.id)]["playlists"]:
            curMsgLen=len(msg)+len(f"\n{i}")+len(extra)
            if curMsgLen>=MAX_MESSAGE_LEN:
                self.bot.logger.printLog("info",f"message longer than limit:{curMsgLen}/{MAX_MESSAGE_LEN}")
                break
            msg+=f"\n{i}"
        msg+=extra
        await ctx.reply(msg)
        
    @commands.command()
    async def playlist(self,ctx,name:str=None,page:int=0):
        def get_audio_info(url):
            with yt_dlp.YoutubeDL({"format": "bestaudio/best","noplaylist": True,"quiet": True,}) as ydl:
                return ydl.extract_info(url, download=False)
        if not await canUseCommand(ctx,2):
            return
        if name is None:
            await ctx.reply("Give me the name of the playlist you want to view.\nSee your playlists with `!playlists`!")
            return
        if "playlists" not in self.bot.user_data[str(ctx.author.id)]:
            await ctx.reply("You don't have any playlists.\nCreate one with `!createPL <playlist name>`!")
            return
        if name not in self.bot.user_data[str(ctx.author.id)]["playlists"]:
            await ctx.reply("You don't have a playlist with that name.\nSee your playlists with `!playlists`!")
            return
        if len(self.bot.user_data[str(ctx.author.id)]["playlists"][name])==0:
            await ctx.reply("This playlist doesn't have any videos.\nAdd videos with `!addtoPL <playlist name> <youtube url>")
            return
        
        msgToDelete=await ctx.send("Getting video titles...\n-# (This may take a minute.)")
        msg="This playlist has the following videos:"
        plLen=len(self.bot.user_data[str(ctx.author.id)]["playlists"][name])
        if plLen==1:
            extra=f"\n{plLen} video in this playlist."
        else:
            extra=f"\n{plLen} videos in this playlist."

        urls=self.bot.user_data[str(ctx.author.id)]["playlists"][name]
        rangeEnd=(page+1)*PLAYLIST_PAGE_LEN
        if rangeEnd>len(urls):
            rangeEnd=len(urls)
        rangeStart=page*PLAYLIST_PAGE_LEN
        while rangeStart>len(urls) or rangeStart==rangeEnd:
            rangeStart-=PLAYLIST_PAGE_LEN
            page-=1
        if rangeStart<0:
            rangeStart=0
        for url in urls[rangeStart:rangeEnd]:
            info=await asyncio.to_thread(get_audio_info, url)
            title=info.get("title", "Unknown title")
            curMsgLen=len(msg)+len(f"\n{title}")+len(extra)
            if curMsgLen>=MAX_MESSAGE_LEN:
                self.bot.logger.printLog("info",f"message longer than limit:{curMsgLen}/{MAX_MESSAGE_LEN}")
                break
            msg+=f"\n{title}"
        msg+=extra
        await ctx.reply(msg,ephemeral=True, view=PageButton(self.bot,ctx,name,page,[0,len(urls)//PLAYLIST_PAGE_LEN]))
        await msgToDelete.delete()
        
    @commands.command()
    async def createPL(self,ctx,name:str):
        if not await canUseCommand(ctx,2):
            return
        if "playlists" not in self.bot.user_data[str(ctx.author.id)]:
            self.bot.user_data[str(ctx.author.id)]["playlists"]={}
        if name in self.bot.user_data[str(ctx.author.id)]["playlists"]:
            await ctx.reply("You have a playlist with that name.\nSee your playlists with `!playlists`!")
            return
        if len(self.bot.user_data[str(ctx.author.id)]["playlists"])>=MAX_PLAYLIST_PER_USER and not await canUseCommand(ctx,1,tellReason=False):
            await ctx.reply(f"You already have {MAX_PLAYLIST_PER_USER} playlists (which is the maximum).")
            return
        if len(self.bot.user_data[str(ctx.author.id)]["playlists"])>=MAX_PLAYLIST_PER_USER_HARD and await canUseCommand(ctx,1,tellReason=False):
            await ctx.reply(f"You already have {MAX_PLAYLIST_PER_USER} playlists (which is the maximum).")
            return
        
        self.bot.user_data[str(ctx.author.id)]["playlists"][name]=[]
        await ctx.reply(f"Created playlist named {name}. Add links to it with `!addtoPL <playlist name> <youtube link/URL>`!")

    @commands.command()
    async def deletePL(self,ctx,name:str):
        if not await canUseCommand(ctx,2):
            return
        if "playlists" not in self.bot.user_data[str(ctx.author.id)]:
            await ctx.reply("You don't have any playlists.\nCreate one with `!createPL <playlist name>`!")
            return
        if name not in self.bot.user_data[str(ctx.author.id)]["playlists"]:
            await ctx.reply("You don't have a playlist with that name.\nSee your playlists with `!playlists`!")
            return
        
        self.bot.user_data[str(ctx.author.id)]["playlists"].pop(name, None)
        await ctx.reply(f"Deleted playlist named {name}.")
        
    @commands.command()
    async def playPL(self,ctx,name:str=None,idx:int=1):
        """
        idx defaults to one because user expects 1 to be the first item
        later we do `idx-1`
        """
        if not await canUseCommand(ctx,2):
            return
        if "playlists" not in self.bot.user_data[str(ctx.author.id)]:
            await ctx.reply("You don't have any playlists.\nCreate one with `!createPL <playlist name>`!")
            return
        if name is None:
            await ctx.reply("Give me the name of the playlist you want to play.\nYou can view your playlists with `!playlists`!")
            return
        if name not in self.bot.user_data[str(ctx.author.id)]["playlists"]:
            await ctx.reply("You don't have a playlist with that name.\nCreate one with `!createPL <playlist name>`!\nSee your playlists with `!playlists`!")
            return
        if self.curentPlayList.queue!=None and not await canUseCommand(ctx,1,tellReason=False):
            await ctx.reply("There is a playlist already playing somewhere.\nUse `!stopPL` to stop it if it's yours!")
            return
        if len(self.bot.user_data[str(ctx.author.id)]["playlists"][name])==0:
            await ctx.reply("This playlist is empty.\nUse `!addtoPL <youtube link/URL>` to add more links to it!")
            return
        self.curentPlayList.supressLastAfterPlay=False
        self.curentPlayList.curIDX=idx-1
        self.curentPlayList.userID=ctx.author.id
        self.curentPlayList.queue=list(self.bot.user_data[str(ctx.author.id)]["playlists"][name])
        self.curentPlayList.PL_name=name
        await ctx.reply(f"Playing playlist {name}")
        await ctx.invoke(self.bot.get_command("play"),url=self.bot.user_data[str(ctx.author.id)]["playlists"][name][idx-1])
        
    @commands.command()
    async def stopPL(self,ctx):
        if not await canUseCommand(ctx,2):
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

    @commands.command()
    async def addtoPL(self,ctx,name:str,url:str):
        if not await canUseCommand(ctx,2):
            return
        if "playlists" not in self.bot.user_data[str(ctx.author.id)]:
            await ctx.reply("You don't have any playlists.\nCreate one with `!createPL <playlist name>`!")
            return
        if name not in self.bot.user_data[str(ctx.author.id)]["playlists"]:
            await ctx.reply("You don't have a playlist with that name.\nCreate one with `!createPL <playlist name>`!\nSee your playlists with `!playlists`!")
            return
        self.bot.user_data[str(ctx.author.id)]["playlists"][name].append(url)
        await ctx.reply("Added url to playlist.")

    @commands.command()
    async def removeFromPL(self,ctx,name:str,url:str):
        if not await canUseCommand(ctx,2):
            return
        if "playlists" not in self.bot.user_data[str(ctx.author.id)]:
            await ctx.reply("You don't have any playlists.\nCreate one with `!createPL <playlist name>`!")
            return
        if name not in self.bot.user_data[str(ctx.author.id)]["playlists"]:
            await ctx.reply("You don't have a playlist with that name.\nCreate one with `!createPL <playlist name>`!\nSee your playlists with `!playlists`!")
            return
        if not url.startswith("title:"):
            if url not in self.bot.user_data[str(ctx.author.id)]["playlists"][name]:
                await ctx.reply("You don't have this url in your playlist.")
                return
            self.bot.user_data[str(ctx.author.id)]["playlists"][name].remove(url)
            await ctx.reply(f"Removed video from playlist.")
        else:
            def get_audio_info(url):
                with yt_dlp.YoutubeDL({"format": "bestaudio/best","noplaylist": True,"quiet": True,}) as ydl:
                    return ydl.extract_info(url, download=False)
            delTitle=url.removeprefix("title:")
            for link in self.bot.user_data[str(ctx.author.id)]["playlists"][name]:
                info=await asyncio.to_thread(get_audio_info, link)
                title=info.get("title", "Unknown title")
                if title==delTitle:
                    self.bot.user_data[str(ctx.author.id)]["playlists"][name].remove(link)
                    await ctx.reply(f"Removed {title} from playlist.")
                    break

    @commands.command()
    async def removeFromPL_id(self,ctx,name:str,sId:int):
        if not await canUseCommand(ctx,2):
            return
        if "playlists" not in self.bot.user_data[str(ctx.author.id)]:
            await ctx.reply("You don't have any playlists.\nCreate one with `!createPL <playlist name>`!")
            return
        if name not in self.bot.user_data[str(ctx.author.id)]["playlists"]:
            await ctx.reply("You don't have a playlist with that name.\nCreate one with `!createPL <playlist name>`!\nSee your playlists with `!playlists`!")
            return
        if sId>len(self.bot.user_data[str(ctx.author.id)]["playlists"][name]):
            await ctx.reply("You don't have this many songs in your playlist")
            return
        self.bot.user_data[str(ctx.author.id)]["playlists"][name].pop(sId-1)
        await ctx.reply(f"Removed video from playlist.")

    @commands.command()
    async def renamePL(self,ctx,oldName:str, newName:str):
        if not await canUseCommand(ctx,2):
            return
        if "playlists" not in self.bot.user_data[str(ctx.author.id)]:
            await ctx.reply("You don't have any playlists.")
            return
        if oldName not in self.bot.user_data[str(ctx.author.id)]["playlists"]:
            await ctx.reply("You don't have a playlist with that name.\nSee your playlists with `!playlists`!")
            return
        self.bot.user_data[str(ctx.author.id)]["playlists"][newName]=self.bot.user_data[str(ctx.author.id)]["playlists"][oldName].copy()
        self.bot.user_data[str(ctx.author.id)]["playlists"].pop(oldName, None)
        await ctx.reply(f"Renamed playlist.")


async def setup(bot):
    await bot.add_cog(VoiceChat(bot))
