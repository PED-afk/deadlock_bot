

import discord
from discord.ext import commands, tasks

import asyncio
from datetime import datetime, timedelta, timezone

from my_constants import CHANNEL_IDS
from my_constants import HOLIDAYS, DATE_FORMAT, TZ
from classes.file_paths import BotPaths
from own_utils import canUseCommand, formatedCurTime, sendToChannel
from data_manage import deep_load_json, deep_save_json
from logPrinter import printLog

class Holiday(commands.Cog):
    def __init__(self,bot):
        self.bot=bot
        self.__holidays=HOLIDAYS.copy()
        self.did_these=deep_load_json(BotPaths.holiday_check_file)

    async def cog_load(self):
        self.htick.start()

    async def cog_unload(self):
        self.htick.cancel()

    @commands.command()
    async def a(self,ctx):
        if not canUseCommand(ctx,0):
            return
    
    _hour=1
    interval=_hour*60*60
    @tasks.loop(seconds=interval)
    async def htick(self):
        now=datetime.strptime(formatedCurTime(TZ),DATE_FORMAT)
        curYear=now.year
        for key,value in self.__holidays.items():
            if key in self.did_these and self.did_these[key]==curYear:
                continue
            #.replace("yyyy",curYear).replace("mm",curMonth).replace("dd",curDay)
            start=datetime.strptime(value["DATE"]["START"],DATE_FORMAT)
            end=datetime.strptime(value["DATE"]["END"],DATE_FORMAT)
            if start<=now<=end:
                try:
                    await sendToChannel(self.bot,CHANNEL_IDS.LOUNGE_CHANNEL_ID,value["MESSAGE"])
                    self.did_these[key]=curYear
                    self.save()
                except Exception as e:
                    printLog("error",e)
                    print(e)

    @htick.before_loop
    async def before_htick(self):
        now=datetime.now(TZ)
        next_hour=(now+timedelta(hours=1)).replace(minute=0,second=0,microsecond=0)
        await asyncio.sleep((next_hour-now).total_seconds())
    
    def save(self):
        deep_save_json(BotPaths.holiday_check_file,self.did_these)

async def setup(bot):
    await bot.add_cog(Holiday(bot))
