
import discord
from discord.app_commands.tree import CommandTree
from discord.ext import commands, tasks
from discord.ext.commands.bot import _default

import time
import sys
from pathlib import Path
import subprocess

from classes.file_paths import BotPaths
from classes.item import DeadlockItem
from data_manage import load_json, save_json, deep_load_txt, deep_load_json, load_txt, deep_save_json, deep_save_txt
from my_constants import GREET_CD, MESSAGE_CD, SECOND_BASE, TIMER_LENGTH_MINUTE
from my_constants import APP_NAME
from logPrinter.logPrinter import Logger


class MyBot(commands.Bot):
    def __init__(self, logger:Logger,doAll:bool=False, *args, **kwargs):
        self.logger=logger
        self.__DOALL=doAll
        super().__init__(*args, **kwargs)
        
        def loadItemsProper(items:list[str])->list[DeadlockItem]:
            """
            Creates and returns a list of DeadlockItem objects from a list of str
            Str-s must have at least 3 arguments in them searated by ` `
            """
            newItems=[]
            for curItem in items:
                curItemParts=curItem.split(" ")
                newItems.append(DeadlockItem(curItemParts[0],int(curItemParts[1]),curItemParts[2]))
            return newItems
        
        def opsysCheck():
            """
            True if linux\n
            False otherwise
            """
            import platform
            try:
                platform.freedesktop_os_release()
            except:
                return False
            return True
        
        self.autoMessages=load_json(BotPaths.autoMessage_file)
        self.autoMessagesOld=load_json(BotPaths.autoMessage_file_gitignored)

        self.autoMessagesOld.update(self.autoMessages)
        save_json(BotPaths.autoMessage_file_gitignored,self.autoMessagesOld)
        self.autoMessages=self.autoMessagesOld
        del self.autoMessagesOld
        for key, value in self.autoMessages.items():
            if key=="delAll":
                self.autoMessages={}
                save_json(BotPaths.autoMessage_file_gitignored,self.autoMessages)
                break


        self.startTimers={"A":TIMER_LENGTH_MINUTE*60,"B":TIMER_LENGTH_MINUTE*60}
        self.timers={"A":{"time":None,"paused":False},"B":{"time":None,"paused":False}}

        self.shhMod={}
        self.lastShhCheck=time.time()//1


        self.bootTime=time.time()//1
        self.version="0.16.0"
        self.versionSTR="New year, New me"



        self.messageCD=MESSAGE_CD
        self.greetCD=GREET_CD
        self.degenTimer=int(float(deep_load_txt(BotPaths.degen_timer_file)))
        self.degenLeaderboard=deep_load_json(BotPaths.degen_leaderboard_file)

        self.poorTasteLeaderboard=deep_load_json(BotPaths.poor_taste_leaderboard_file)

        self.brainSyncCounter=int(deep_load_txt(BotPaths.brain_sync_file,APP_NAME))
        if self.brainSyncCounter==-1:
            self.brainSyncCounter=0
            deep_save_txt(BotPaths.brain_sync_file,str(self.brainSyncCounter))

        self.user_data=deep_load_json(BotPaths.user_data_file)
        idSTR="global"
        if idSTR not in self.user_data.keys():
            self.user_data[idSTR]={}
            self.user_data[idSTR]["main"]="None"
            self.user_data[idSTR]["steamID"]="None"
            self.user_data[idSTR]["steamID3"]="None"
            self.user_data[idSTR]["steamID64"]="None"
            self.user_data[idSTR]["rank"]="None"
            self.user_data[idSTR]["lvl"]=1
            self.user_data[idSTR]["XP"]=0
            self.user_data[idSTR]["wins"]=0
        if "money" not in self.user_data[idSTR].keys():
            self.user_data[idSTR]["money"]={}
            self.user_data[idSTR]["money"]["unsecured"]=0
            self.user_data[idSTR]["money"]["secured"]=0
        if "items" not in self.user_data[idSTR].keys():
            self.user_data[idSTR]["items"]=[]
        if "hidden" not in self.user_data[idSTR].keys():
            self.user_data[idSTR]["hidden"]={}
            self.user_data[idSTR]["hidden"]["messageCD"]=0
            self.user_data[idSTR]["hidden"]["greetMessageCD"]=0
        if "interact" not in self.user_data[idSTR]["hidden"].keys():
            self.user_data[idSTR]["hidden"]["interact"]={}

        self.characters=load_json(BotPaths.characters_file_json)
        self.maxLevel=self.characters[list(self.characters.keys())[0]]["maxLvl"]

        self.items=loadItemsProper(load_txt(BotPaths.items_file))
        self.map_graph=load_json(BotPaths.map_graph_file)

        self.ranks=load_json(BotPaths.ranks_file)

        self.opSys=(True if self.__DOALL else opsysCheck())
        self.opSysTrue=opsysCheck()
        
        self.dangerousPlayAfter=False
        self.dangerousPlayAfterOverride=False


        x=deep_load_txt(BotPaths.autoOrgTimeStamp_file,APP_NAME)
        try:
            self.organizedMessageTime=(int(x) if x!=-1 else None)
        except:
            self.organizedMessageTime=None
        x=deep_load_txt(BotPaths.autoOrgID_file,APP_NAME)
        try:
            self.organizedMessageID=(int(x) if x!=-1 else None)
        except:
            self.organizedMessageID=None
            
        x=deep_load_txt(BotPaths.autoOrgLastMentionDate_file,APP_NAME)
        try:
            self.organizedMessageLastMention=(x if x!=-1 else None)
        except:
            self.organizedMessageLastMention=None

        self.childExists=[]

        #assume everyone is active and stop them
        self.childIdCounts={
            BotPaths.CHILDREN_BOT_PATHS.MUSIC:3
        }
        self.stop_other(BotPaths.CHILDREN_BOT_PATHS.MUSIC)
        self.stop_other(BotPaths.CHILDREN_BOT_PATHS.MUSIC)
        self.stop_other(BotPaths.CHILDREN_BOT_PATHS.MUSIC)

        #remove assumption
        self.childIdCounts={
            BotPaths.CHILDREN_BOT_PATHS.MUSIC:0
        }
        
        #don't worry about these
        
        self.ttnskwii=time.time()
        self.tsnskwii=-1
    async def on_message(self, message):
        pass
    sys.path.insert(0, str(SECOND_BASE))
    async def setup_hook(self):
        if self.opSysTrue:
            await self.load_extension("cogs.auto_for_custom_6v6_cog")
        await self.load_extension("cogs.check_to_start_bot_cog")
        await self.load_extension("cogs.debug_cog")
        await self.load_extension("cogs.funones_cog")
        await self.load_extension("cogs.funpolice_cog")
        await self.load_extension("cogs.games_cog")
        await self.load_extension("cogs.hidden_cog")
        await self.load_extension("cogs.member_join_cog")
        await self.load_extension("cogs.moderator_cog")
        await self.load_extension("cogs.on_message_cog")
        await self.load_extension("cogs.on_reaction_add_cog")
        await self.load_extension("cogs.on_ready_cog")
        await self.load_extension("cogs.on_thread_cog")
        await self.load_extension("cogs.power_cog")
        await self.load_extension("cogs.show_errors_cog")
        await self.load_extension("cogs.tick_cog")
        await self.load_extension("cogs.timer_cog")
        await self.load_extension("cogs.tool_cog")
        await self.load_extension("cogs.unorganized_cog")
        await self.load_extension("cogs.voicechat_cog")
        await self.load_extension("cogs.holidays_tick_cog")

        #do not reenable
        #await self.load_extension("cogs.spok_cog")
        #await self.load_extension("cogs.priority_cog")

        await self.load_extension("external_cogs.debug_cog")
    
    def start_other(self,name:str):
        """
        name is just the name of the bot file without extention.\nThe path will be constructred in this function
        """
        fullPath=BotPaths.CHILDREN_BOT_PATHS.CHILD_BASE / (name+".py")
        if Path(fullPath).is_file():
            with open(BotPaths.CHILDREN_BOT_PATHS.COMS_FOLDER / (name+str(self.childIdCounts[name])+".txt"),"w") as f:
                f.write('0')
            subprocess.Popen([sys.executable, fullPath,str(self.childIdCounts[name])],start_new_session=True)
            self.childExists.append(BotPaths.CHILDREN_BOT_PATHS.COMS_FOLDER / (name+str(self.childIdCounts[name])+".txt"))
            self.logger.printLog("debug",f"Started child {name+str(self.childIdCounts[name])}.")
            self.childIdCounts[name]+=1
        else:
            self.logger.printLog("warning",f"Child bot named '{name+str(self.childIdCounts[name])}' was not found.")
        
    def stop_other(self,name:str):
        self.logger.printLog("debug",f"Stopping child: '{name+str(self.childIdCounts[name]-1)}'")
        fullPath=BotPaths.CHILDREN_BOT_PATHS.COMS_FOLDER / (name+str(self.childIdCounts[name]-1)+".txt")
        if Path(fullPath).is_file():
            while True:
                try:
                    skip=False
                    with open(fullPath,"r") as f:
                        if f.readline().strip()=="1":
                            self.logger.printLog("warning",f"Child '{name+str(self.childIdCounts[name]-1)}' was already stopped.")
                            skip=True
                    if not skip:
                        with open(fullPath,"w") as f:
                            f.write('1')
                            self.logger.printLog("debug",f"Stoped child {name+str(self.childIdCounts[name]-1)}.")
                            if self.childIdCounts[name]<0:
                                self.childIdCounts[name]=0
                    self.childIdCounts[name]-=1
                    break
                except Exception as e:
                    self.logger.printLog("warning",f"Exception when stoping child: {type(e).__name__}")
            return
        self.logger.printLog("warning",f"No child with name '{name+str(self.childIdCounts[name]-1)}' is running.")
        
    def saveAll(self):
        cog=self.get_cog("Holiday")
        cog.save()
        save_json(BotPaths.user_data_path,self.user_data)
        deep_save_json(BotPaths.user_data_file,self.user_data)
        
        deep_save_txt(BotPaths.degen_timer_file,str(self.degenTimer))
        deep_save_json(BotPaths.degen_leaderboard_file,self.degenLeaderboard)

        deep_save_json(BotPaths.poor_taste_leaderboard_file,self.poorTasteLeaderboard)
        
        deep_save_txt(BotPaths.brain_sync_file,str(self.brainSyncCounter))

