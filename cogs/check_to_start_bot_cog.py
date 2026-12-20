

import discord
from discord.ext import commands, tasks

from constants import MUSIC_BOT_IDS, FUNLOCK_SERVER_ID, BOT_ID
from classes.file_paths import BotPaths
from own_utils import canUseCommand, getUserById
from debug import printLog, printLogToDc


class ChildStarter(commands.Cog):
    def __init__(self,bot):
        self.bot=bot
        self.guild=None
        self.running={"M":(0,0,0)}
        self.autoUpdate=True

    async def cog_load(self):
        #await self.bot.wait_until_ready()
        self.tick.start()

    async def cog_unload(self):
        self.tick.cancel()
    
    @commands.command()
    async def setAutoChildren(self,ctx, to:int):
        if not await canUseCommand(ctx,0):
            return
        if to==0:
            self.autoUpdate=False
            await ctx.reply("Disabled auto child start/stop.")
        else:
            self.autoUpdate=True
            await ctx.reply("Enabled auto child start/stop.")

    @commands.command()
    async def getAutoChildren(self,ctx):
        if not await canUseCommand(ctx,0):
            return
        await printLogToDc(self.bot,"debug",str(self.autoUpdate))
        printLog("debug",str(self.autoUpdate))
        await ctx.message.delete()
    
    @tasks.loop(seconds=1)
    async def tick(self):
        """async def botInVoice(guild:discord.Guild, botId:int) -> bool:
            member=guild.get_member(botId)
            if member is None:
                try:
                    member=await guild.fetch_member(botId)
                except discord.NotFound:
                    return False
                except discord.HTTPException:
                    return False
            return member.voice is not None and member.voice.channel is not None"""
        async def botInVoice(guild: discord.Guild, botId: int) -> bool:
            member=guild.get_member(botId)
            member=await guild.fetch_member(botId)
            if member is None:
                member=await guild.fetch_member(botId)
            printLog("debug",member)
            if member is None:
                printLog("warning", f"Member {botId} not found in guild cache.")
                return False
            if member.voice is None:
                printLog("debug", f"Member {botId} has no voice state.")
                return False
            if member.voice.channel is None:
                printLog("debug", f"Member {botId} is not in a voice channel.")
                return False

            printLog("debug",f"Member {botId} is in voice channel {member.voice.channel.name}")
            return True

        if self.guild==None:
            try:
                self.guild=self.bot.get_guild(FUNLOCK_SERVER_ID)
                if self.guild is None:
                    self.guild=await self.bot.fetch_guild(FUNLOCK_SERVER_ID)
            except Exception as e:
                printLog("warning","Could not get guild.")
                return
        if not self.autoUpdate:
            return

        #start new bot if prev is busy
        if await botInVoice(self.guild,BOT_ID):
            printLog("debug","Main in voice.")
            if not await botInVoice(self.guild,MUSIC_BOT_IDS.M0):
                printLog("debug","Starting 1st music child.")
                self.bot.start_other(BotPaths.CHILDREN_BOT_PATHS.MUSIC)
                self.running["M"][0]=1
            if await botInVoice(self.guild,MUSIC_BOT_IDS.M0) and not await botInVoice(self.guild,MUSIC_BOT_IDS.M1):
                printLog("debug","Starting 2nd music child.")
                self.bot.start_other(BotPaths.CHILDREN_BOT_PATHS.MUSIC)
                self.running["M"][1]=1
            if await botInVoice(self.guild,MUSIC_BOT_IDS.M0) and await botInVoice(self.guild,MUSIC_BOT_IDS.M1) and not await botInVoice(self.guild,MUSIC_BOT_IDS.M2):
                printLog("debug","Starting 3rd music child.")
                self.bot.start_other(BotPaths.CHILDREN_BOT_PATHS.MUSIC)
                self.running["M"][2]=1
        
        if False:
            #stop them if not needed
            if not await botInVoice(self.guild,MUSIC_BOT_IDS.M1) and not await botInVoice(self.guild,MUSIC_BOT_IDS.M2) and self.running["M"][2]==1:
                self.bot.stop_other(BotPaths.CHILDREN_BOT_PATHS.MUSIC)
                self.running["M"][2]=0
            if not await botInVoice(self.guild,MUSIC_BOT_IDS.M0) and not await botInVoice(self.guild,MUSIC_BOT_IDS.M1) and self.running["M"][1]==1:
                self.bot.stop_other(BotPaths.CHILDREN_BOT_PATHS.MUSIC)
                self.running["M"][1]=0
            if not await botInVoice(self.guild,BOT_ID) and not await botInVoice(self.guild,MUSIC_BOT_IDS.M0) and self.running["M"][0]==1:
                self.bot.stop_other(BotPaths.CHILDREN_BOT_PATHS.MUSIC)
                self.running["M"][0]=0

async def setup(bot):
    await bot.add_cog(ChildStarter(bot))
