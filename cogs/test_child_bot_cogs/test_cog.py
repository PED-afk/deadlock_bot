
import discord
from discord.ext import commands, tasks
import datetime

from own_utils import canUseCommand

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
