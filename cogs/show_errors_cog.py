
import discord
from discord.ext import commands, tasks
import asyncio
import time
import random

from debug import printLogToDc

#tell people (who need to know) about things going wrong

class ErrorOverwrite(commands.Cog):
    def __init__(self,bot):
        self.bot=bot


    @commands.Cog.listener()
    async def on_error(self,event, *args, **kwargs):
        import sys
        exc_type, exc, tb = sys.exc_info()

        printLogToDc(self.bot,"error",f"Exception in event: {event}")
        import traceback
        traceback.print_exception(exc_type, exc, tb)
        
        
    @commands.Cog.listener()
    async def on_command_error(self,ctx, error):
        command_name = ctx.command.qualified_name if ctx.command else ctx.invoked_with
        await printLogToDc(self.bot,"error",f"Command error: {command_name} {error}")


async def setup(bot):
    await bot.add_cog(ErrorOverwrite(bot))
