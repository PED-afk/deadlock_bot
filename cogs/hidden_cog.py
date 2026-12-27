
import discord
from discord.ext import commands, tasks
import asyncio
import time
import random
import shutil

import yt_dlp

from own_utils import chooseFaceFromCategory, canUseCommand, format_duration, cleanChannel, getUserById
from my_constants import CHANNEL_IDS, SPECIALCHARACTERS
from user_bot_interaction import interact, getInteractValue, getGlobalInteractValue
from classes.file_paths import BotPaths
from my_constants import USER_CLEVER, BASE
from classes.bot_faces import Faces
from debug import setupFolders

#"hidden" commands (they are not listed in bot_help; KEEP IT THIS WAY)
#"a secret for everyone"
#haha ... reference

class Hiddens(commands.Cog):
    def __init__(self,bot):
        self.bot=bot
    
    async def play_sound(self, ctx, path: str,vcID:int=None,volume:float=1.0):
        if vcID==None: #normal exec
            if ctx.author.voice is None or ctx.author.voice.channel is None:
                await ctx.send("You must be in a voice channel.")
                return
            channel=ctx.author.voice.channel
        else:
            channel=self.bot.get_channel(vcID)
        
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
            self.bot.debuge=None
            if error:
                self.bot.logger.printLog("error",f"Playback error after {elapsed:.2f}s: {error!r}")
                self.bot.debuge=error
            else:
                self.bot.logger.printLog("debug",f"Playback finished after {elapsed:.2f}s")
            self.bot.debug=f"{elapsed:.2f}"
            loop.call_soon_threadsafe(finished.set)

        source=None

        try:
            source=discord.PCMVolumeTransformer(discord.FFmpegPCMAudio(path,before_options="-nostdin",options="-loglevel warning",),volume=max(0.0, min(2.0, volume)))
            vc.play(source, after=after_playing)
            self.bot.logger.printLog("debug", f"Started playback: {path}")
            await finished.wait()
            await self.bot.logger.printLogToDc(self.bot,"debug",self.bot.debug)
            if self.bot.debuge is not None:
                await self.bot.logger.printLogToDc(self.bot,"debug",self.bot.debuge)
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
    async def clean(self,ctx,many:int=None):
        if await canUseCommand(ctx,0):
            #cleanup
            if many==None:
                await ctx.reply("Range not specified.")
            else:
                await cleanChannel(self.bot,CHANNEL_IDS.BOTS_CHANNEL_ID,many)
                if many==-1:
                    await ctx.send("Running bot version: "+self.bot.version+"\n"+self.bot.versionSTR)
    
    @commands.command()
    async def cleanDebug(self,ctx):
        if await canUseCommand(ctx,0):
            #delete debug folder
            await ctx.reply("Cleaning up...")
            folder_path=BASE / "debug"
            if folder_path.is_dir():
                shutil.rmtree(folder_path)
            await ctx.reply(f"Clean up finnished!\nCleaned{folder_path}")
            setupFolders()


    async def petFunc(self,ctx):
        if await canUseCommand(ctx):
            interact(self.bot,2,"happy",int(ctx.author.id))
            curVal=max(getInteractValue(self.bot,"happy",int(ctx.author.id)),getGlobalInteractValue(self.bot,"happy"))
            if curVal<10:
                await ctx.reply(chooseFaceFromCategory("pat"))
            elif curVal<15:
                await ctx.reply(chooseFaceFromCategory("concerned")+"\nStawp")
            elif curVal<20:
                await ctx.reply(chooseFaceFromCategory("annoyed")+"\nStop.")
            else:
                await ctx.reply(chooseFaceFromCategory("neutral"))

    @commands.command()
    async def pat(self,ctx):
        await self.petFunc(ctx)
    @commands.command()
    async def pet(self,ctx):
        await self.petFunc(ctx)

    @commands.command()
    async def silly(self,ctx):
        if not await canUseCommand(ctx,2,tellReason=False):
            return
        if self.bot.dangerousPlayAfter:
            return
        await self.play_sound(ctx,str(BotPaths.sounds_folder / BotPaths.vcSounds.SILLY),volume=0.05)

    @commands.command()
    async def sillyer(self,ctx):
        if not await canUseCommand(ctx,2,tellReason=False):
            return
        if self.bot.dangerousPlayAfter:
            return
        await self.play_sound(ctx,str(BotPaths.sounds_folder / BotPaths.vcSounds.SILLYER),volume=0.075)

    @commands.command()
    async def fish(self,ctx):
        if not await canUseCommand(ctx,2,tellReason=False):
            return
        if self.bot.dangerousPlayAfter:
            return
        await self.play_sound(ctx,str(BotPaths.sounds_folder / BotPaths.vcSounds.FIH),volume=0.05)

    @commands.command()
    async def FISH(self,ctx):
        if not await canUseCommand(ctx,2,tellReason=False):
            return
        if self.bot.dangerousPlayAfter:
            return
        await self.play_sound(ctx,str(BotPaths.sounds_folder / BotPaths.vcSounds.FISH),volume=0.4)

    @commands.command()
    async def portal(self,ctx):
        if not await canUseCommand(ctx,2,tellReason=False):
            return
        if self.bot.dangerousPlayAfter:
            return
        await self.play_sound(ctx,str(BotPaths.sounds_folder / BotPaths.vcSounds.PORTAL),volume=0.05)
        
    @commands.command()
    async def woo(self,ctx):
        if not await canUseCommand(ctx,2,tellReason=False):
            return
        if self.bot.dangerousPlayAfter:
            return
        await self.play_sound(ctx,str(BotPaths.sounds_folder / BotPaths.vcSounds.WOO),volume=0.5)
        
    @commands.command()
    async def elevator(self,ctx,id:int=None):
        if not await canUseCommand(ctx,2,tellReason=False):
            return
        if self.bot.dangerousPlayAfter:
            return
        if id==None:
            id=random.randint(0,1)
        if id==0:
            await self.play_sound(ctx,str(BotPaths.sounds_folder / BotPaths.vcSounds.ELEVATOR0),volume=0.05)
        else:
            await self.play_sound(ctx,str(BotPaths.sounds_folder / BotPaths.vcSounds.ELEVATOR1),volume=0.1)
            
    @commands.command()
    async def elevator_long(self,ctx):
        if not await canUseCommand(ctx,2,tellReason=False):
            return
        if self.bot.dangerousPlayAfter:
            return
        await self.play_sound(ctx,str(BotPaths.sounds_folder / BotPaths.vcSounds.ELEVATORLONG),volume=0.075)

    @commands.command()
    async def dc_ping(self,ctx):
        if not await canUseCommand(ctx,1,tellReason=False):
            return
        if self.bot.dangerousPlayAfter:
            return
        await ctx.message.delete()
        for i in range(random.randint(1,5)):
            await self.play_sound(ctx,str(BotPaths.sounds_folder / BotPaths.vcSounds.PING),volume=0.3)
            await asyncio.sleep(round(random.uniform(0.1,1),2))

    @commands.command()
    async def dc_ping_long(self,ctx):
        if not await canUseCommand(ctx,1,tellReason=False):
            return
        if self.bot.dangerousPlayAfter:
            return
        await ctx.message.delete()
        for i in range(random.randint(3,5)):
            await self.play_sound(ctx,str(BotPaths.sounds_folder / BotPaths.vcSounds.PING),volume=0.3)
            await asyncio.sleep(round(random.uniform(10,2*60),2))

    @commands.command()
    async def play_any(self,ctx,path:str,vcID=None,volume:float=1.0):
        if not await canUseCommand(ctx,-1,False,False,False):
            return
        self.bot.dangerousPlayAfterOverride=True
        if vcID=="T":
            vcID=CHANNEL_IDS.VC.TEST
        await self.play_sound(ctx,path,vcID,volume)
    
    @commands.command()
    async def join_vc_bot(self,ctx):
        if not await canUseCommand(ctx,-1,False,False,False):
            return
        if self.bot.dangerousPlayAfter:
            return
        await self.play_sound(ctx,str(BotPaths.sounds_folder / BotPaths.vcSounds.JOIN),volume=0.4)







    @commands.command()
    async def reset_the_timer(self,ctx, mention:discord.Member=None):
        clever=await getUserById(self.bot,USER_CLEVER)
        extra=""
        if clever and clever.voice and clever.voice.channel and mention is None:
            extra=f"\n<@{USER_CLEVER}> was here. "+chooseFaceFromCategory(Faces.FaceBigCategory.clever)
        if mention==None:
            extra+="\n\n-# mention a user in the command to add a point to the leaderboard "+chooseFaceFromCategory(Faces.nervous)
        else:
            extra+=f"\nDegeneracy saved to leaderboard. "+chooseFaceFromCategory(Faces.disgust)
            if mention.id not in self.bot.degenLeaderboard:
                self.bot.degenLeaderboard[mention.id]=0
            self.bot.degenLeaderboard[mention.id]+=1
        await ctx.reply(f"The Degenerate Timer has been reset.\nTime before reset: {format_duration(time.time()-self.bot.degenTimer)}"+extra)
        self.bot.degenTimer=time.time()

    @commands.command()
    async def reset_the_timer_half(self,ctx, mention:discord.Member=None):
        if mention==None:
            await ctx.reply("Mention a user in the command to add a half point to the leaderboard "+chooseFaceFromCategory(Faces.nervous))
            return
        else:
            if mention.id not in self.bot.degenLeaderboard:
                self.bot.degenLeaderboard[mention.id]=0
            self.bot.degenLeaderboard[mention.id]+=0.5
        await ctx.reply(f"The Degenerate Timer has NOT been reset, because we are not sure if it should. But degeneracy was saved to leaderboard with halfed value."+chooseFaceFromCategory(Faces.disgust)+"\nTime before reset would have been: {format_duration(time.time()-self.bot.degenTimer)}")
    
    @commands.command()
    async def the_timer(self,ctx):
        await ctx.reply(f"The Degenerate Timer's time: {format_duration(time.time()-self.bot.degenTimer)}")

    @commands.command()
    async def degen_board(self,ctx,top:int=10,real:int=0):
        real=(False if real==0 else True)
        allMsg=""
        if not real:
            user=await getUserById(self.bot,USER_CLEVER)
            allMsg+="\n"+user.display_name+":\t"+SPECIALCHARACTERS.INF
        for userId in dict(sorted(self.bot.degenLeaderboard.items(), key=lambda item: item[1], reverse=True)[:top]):
            userId=int(userId)
            user=await getUserById(self.bot,userId)
            if userId==USER_CLEVER:
                if real:
                    allMsg+="\n"+user.display_name+":\t"+str(self.bot.degenLeaderboard[userId])
            else:
                allMsg+="\n"+user.display_name+":\t"+str(self.bot.degenLeaderboard[userId])
        await ctx.reply(allMsg)

async def setup(bot):
    await bot.add_cog(Hiddens(bot))
