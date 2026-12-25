
import discord
from discord.ext import commands, tasks
import datetime

from own_utils import chooseFaceFromCategory, canUseCommand, removeRoleFromEveryone
from debug import printLogToDc, printLog
from classes.bot_faces import Faces
from deadlock_bot.my_constants import CHANNEL_IDS, ROLES
from deadlock_bot.my_constants import CUSTOM_MATCH_ORGANIZE_MESSAGE, FUNLOCK_SERVER_ID, CUSTOM_MATCH_REMINDER_MESSAGE,CUSTOM_MATCH_REMINDER_MESSAGE_BORDER
from data_manage import deep_save_txt
from classes.file_paths import BotPaths

#test cog for test child bot

class Test(commands.Cog):
    def __init__(self,bot):
        self.bot=bot
    
    @commands.command()
    async def help(self,ctx):
        if not await canUseCommand(ctx,1):
            return
        message=""
        message="No commands for this bot yet."
        await ctx.reply(message)

async def setup(bot):
    await bot.add_cog(Test(bot))
