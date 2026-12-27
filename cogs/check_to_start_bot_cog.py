

import discord
from discord.ext import commands, tasks

from my_constants import MUSIC_BOT_IDS, FUNLOCK_SERVER_ID, BOT_ID
from classes.file_paths import BotPaths
from own_utils import canUseCommand, getUserById


class ChildStarter(commands.Cog):
    def __init__(self,bot):
        self.bot=bot
        self.guild=None
        self.running={"M":[0,0,0]}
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
        await self.bot.logger.printLogToDc(self.bot,"debug",str(self.autoUpdate))
        self.bot.logger.printLog("debug",str(self.autoUpdate))
        await ctx.message.delete()
    
    @tasks.loop(seconds=1)
    async def tick(self):
        async def botInVoice(guild: discord.Guild, botId: int) -> bool:
            member = guild.get_member(botId)
            if member is None:
                try:
                    member=await guild.fetch_member(botId)
                except discord.NotFound:
                    #self.bot.logger.printLog("warning", f"Member {botId} not found.")
                    return False
                except discord.HTTPException as e:
                    #self.bot.logger.printLog("warning", f"Could not fetch member {botId}: {e}")
                    return False
            if member.voice is None:
                #self.bot.logger.printLog("debug", f"Member {botId} has no voice state.")
                return False
            if member.voice.channel is None:
                return False

            self.bot.logger.printLog("debug",f"Member {botId} is in voice channel {member.voice.channel.name}")
            return True

        
        self.guild=self.bot.get_guild(FUNLOCK_SERVER_ID)
        if self.guild is None:
            self.guild=await self.bot.fetch_guild(FUNLOCK_SERVER_ID)
        
        if not self.autoUpdate:
            return

        #start new bot if prev is busy
        if await botInVoice(self.guild,BOT_ID):
            self.bot.logger.printLog("debug","Main in voice.")
            if not await botInVoice(self.guild,MUSIC_BOT_IDS.M0):
                self.bot.logger.printLog("debug","Starting 1st music child.")
                self.bot.start_other(BotPaths.CHILDREN_BOT_PATHS.MUSIC)
                self.running["M"][0]=1
            if await botInVoice(self.guild,MUSIC_BOT_IDS.M0) and not await botInVoice(self.guild,MUSIC_BOT_IDS.M1):
                self.bot.logger.printLog("debug","Starting 2nd music child.")
                self.bot.start_other(BotPaths.CHILDREN_BOT_PATHS.MUSIC)
                self.running["M"][1]=1
            if await botInVoice(self.guild,MUSIC_BOT_IDS.M0) and await botInVoice(self.guild,MUSIC_BOT_IDS.M1) and not await botInVoice(self.guild,MUSIC_BOT_IDS.M2):
                self.bot.logger.printLog("debug","Starting 3rd music child.")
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

    @commands.Cog.listener()
    async def on_voice_state_update(self, member, before, after):
        self.bot.logger.printLog(
            "debug",
            f"VOICE UPDATE: {member.id} | "
            f"Before: {before.channel} | "
            f"After: {after.channel}"
        )

async def setup(bot):
    await bot.add_cog(ChildStarter(bot))
