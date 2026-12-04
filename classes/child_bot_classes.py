
import discord
from discord.app_commands.tree import CommandTree
from discord.ext import commands, tasks
from discord.ext.commands.bot import _default

import time
import sys
from pathlib import Path

from classes.file_paths import BotPaths
from data_manage import load_json, save_json, deep_load_txt, deep_load_json, load_txt, deep_save_json, deep_save_txt
from constants import APP_NAME
from debug import printLog


class Test(commands.Bot):
    async def setup_hook(self):
        await self.load_extension("cogs.test_child_bot_cogs.test_cog")
        pass
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        def opsysCheck():
            import platform
            try:
                platform.freedesktop_os_release()
            except:
                return False
            return True
        
        self.bootTime=time.time()//1
        self.version="0.0.0"
        self.versionSTR=""
        
        self.opSys=opsysCheck()

        
    def saveAll(self):
        printLog("debug","Nothing to save yet.")



class Music(commands.Bot):
    async def setup_hook(self):
        await self.load_extension("cogs.music_bot_cogs.music_cog")
        await self.load_extension("cogs.show_errors_cog")
    
    def __init__(self, id, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        def opsysCheck():
            import platform
            try:
                platform.freedesktop_os_release()
            except:
                return False
            return True
        
        self.bootTime=time.time()//1
        self.version="0.0.1"
        self.versionSTR=""
        self.id=id
        
        self.opSys=opsysCheck()

        def keep_playlists(data:dict):
            for id in data:
                data[id] = {"playlists": data[id].get("playlists", [])}
            return data
        self.user_playlists=keep_playlists(deep_load_json(BotPaths.user_data_file))
        #printLog("sub_debug",deep_load_json(BotPaths.user_data_file))
        #printLog("sub_debug",self.user_playlists)

        self.dangerousPlayAfterOverride=False

        
    def saveAll(self):
        printLog("debug","Nothing to save yet.")


