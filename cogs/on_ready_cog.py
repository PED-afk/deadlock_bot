


import discord
from discord.ext import commands, tasks
from pathlib import Path
from platformdirs import user_data_dir

from debug import printLogToDc, writeLog
from logPrinter.logPrinter import Logger
from my_constants import CHANNEL_IDS
from own_utils import chooseFaceFromCategory, cleanChannel, sendToChannel
from data_manage import load_txt, deep_save_json, deep_load_json
from my_constants import ME, APP_NAME
from my_constants import WARNING_MESSAGE_IN_NAMETAG_CHANNEL_ID, WARNING_MESSAGE_IN_NAMETAG_CHANNEL
from my_constants import FLOOR_PLAN_MESSAGE, FLOOR_PLAN_MESSAGE_ID, RULES_MESSAGE, RULES_MESSAGE_ID
from my_constants import CHANNEL_IDS, ROLES, FUNLOCK_SERVER_ID, BOT_SERVER_SPEC_NAME
from my_constants import WHO_AM_I_ROLES, COLOR_CHOOSER_MESSAGE_ID, IAM_MESSAGE_ID, IAM_MESSAGE_CONTENT, COLOR_CHOOSER_MESSAGE_CONTENT, COLORED_ROLES
from my_constants import GHOUL_CATCHER_MESSAGE_ID, GHOUL_CATCHER_MESSAGE
from my_constants import BOT_MESSAGES, BOT_FLAGS
from my_constants import FUNLOCK_SERVER_ID
from classes.file_paths import BotPaths
from classes.mybot_class import MyBot
from logPrinter.logPrinter import Logger


import asyncio
import random

#on ready event

class Ready(commands.Cog):
    def __init__(self,bot):
        self.bot:MyBot=bot
        self.logger:Logger=self.bot.logger

    @commands.Cog.listener()
    async def on_ready(self):
        self.logger.printLog("debug","on_ready started")
        if self.bot.opSys: #skip these running on windows (this assumes we test on windows and run on linux (or other op sys))
            #asyncio.create_task(cleanChannel(self.bot,CHANNEL_IDS.BOT_DEBUG_CHANNEL_ID,None))
            #send ME the hostname and ip of the raspberry so errors can be fixed
            if self.bot.opSysTrue:
                import socket
                import getpass
                hostname=socket.gethostname()
                s=socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                s.connect(("8.8.8.8", 80))
                ip=s.getsockname()[0]
                s.close()
                piUser=getpass.getuser()
                user=await self.bot.fetch_user(ME)
                #await user.send(f"hostname: ```{hostname}```\nIP: ```{ip}```\nPi user: ```{piUser}```")
                await user.send(f"```ssh {piUser}@{ip}```")
                await user.send(file=discord.File(Path(user_data_dir(APP_NAME)) / BotPaths.user_data_file))
                
            if False:
                collect=""
                for guild in self.bot.guilds:
                    if guild.id==FUNLOCK_SERVER_ID:
                        for channel in guild.channels:
                            if str(channel.type) not in ("voice", "category"):
                                collect+=f"Name: {channel.name} | ID: {channel.id} | Type: {channel.type}\n"
                for i in range(len(collect)//2000+1):
                    await user.send(collect[i*2000:(i+1)*2000])

            #setup the bot name and profile picture
            guild=self.bot.get_guild(FUNLOCK_SERVER_ID)
            name=BOT_SERVER_SPEC_NAME[FUNLOCK_SERVER_ID]
            if guild:
                await guild.me.edit(nick=name)

            async def changePFP():
                pfp_files=list(BotPaths.pfp_folder.glob("*.jpg"))
                if pfp_files:
                    pfp_path=random.choice(pfp_files)
                    self.bot.logger.printLog("info",f"Chosen PFP: `{pfp_path}`.")
                    try:
                        with pfp_path.open("rb") as f:
                            await self.bot.user.edit(avatar=f.read())
                        self.bot.logger.printLog("info",f"Changed PFP to `{pfp_path.name}`.")
                    except Exception as e:
                        self.bot.logger.printLog("error",f"Exception {type(e).__name__} when changing profile picture.")
                    
                    #change name(role) color accordingly
                    botRole=guild.get_role(ROLES.BOT_ROLE_NOT_AUTO_CREATED)
                    if botRole is not None:
                        find=pfp_path.name.lower()
                        rgb=next((self.bot.characters[i]["color"] for i in self.bot.characters if i.lower().removeprefix("the ").split(" ")[0] in find),None)
                        self.bot.logger.printLog("debug","rgb variable assigned.")
                        if rgb is None:
                            self.bot.logger.printLog("error",f"Couldn't find color to match profile picture {pfp_path.name}.")
                            await printLogToDc(self.bot,"error",f"Couldn't find color to match profile picture {pfp_path.name}.")
                            rgb=[200,0,200]
                        color=discord.Color.from_rgb(*rgb)
                        self.bot.logger.printLog("debug","Changing role color.")
                        try:
                            await botRole.edit(color=color)
                            self.bot.logger.printLog("info","Changed role color.")
                        except Exception as e:
                            self.bot.logger.printLog("error",f"Exception {type(e).__name__} when changing role color.")
                    else:
                        self.bot.logger.printLog("error","Couldn't find bot role.")
                else:
                    self.bot.logger.printLog("error",f"No .jpg files found in `{BotPaths.pfp_folder}`.")
                self.bot.logger.printLog("debug","PFP update done.")
            
            changeTask=asyncio.create_task(changePFP())


        self.bot.logger.printLog("info",f"Bot connected as {self.bot.user}")

        guild=self.bot.get_guild(FUNLOCK_SERVER_ID)
        self.bot.tree.copy_global_to(guild=guild)
        await self.bot.tree.sync(guild=guild)
        self.bot.logger.printLog("debug","Synced tree.")

        #print debug about updates
        #something is broken here
        #nothing seems to be sent
        """
        tempData=load_txt(BotPaths.update_check_file)
        if len(tempData)!=0:
            await printLogToDc(self.bot,"info",tempData[0])
        """

        async def editBotMessages():
            #edit bot created messages
            self.bot.logger.printLog("debug","Updating bot messages.")
            channel=self.bot.get_channel(CHANNEL_IDS.ROLE_CHANNEL_ID)
            message=await channel.fetch_message(COLOR_CHOOSER_MESSAGE_ID)
            await message.edit(content=COLOR_CHOOSER_MESSAGE_CONTENT)
            for i in COLORED_ROLES:
                await message.add_reaction(COLORED_ROLES[i]["emoji"])
            self.bot.logger.printLog("debug","Colors updated.")

            message=await channel.fetch_message(IAM_MESSAGE_ID)
            await message.edit(content=IAM_MESSAGE_CONTENT)
            for i in WHO_AM_I_ROLES:
                await message.add_reaction(WHO_AM_I_ROLES[i]["emoji"])
            self.bot.logger.printLog("debug","WhoamI updated.")

            message=await channel.fetch_message(WARNING_MESSAGE_IN_NAMETAG_CHANNEL_ID)
            await message.edit(content=WARNING_MESSAGE_IN_NAMETAG_CHANNEL.replace("@",self.bot.user.mention).replace(" #",self.bot.get_channel(CHANNEL_IDS.BOTS_CHANNEL_ID).mention))
            self.bot.logger.printLog("debug","Warning updated.")

            channel=self.bot.get_channel(CHANNEL_IDS.FLOOR_PLAN_CHANNEL_ID)
            message=await channel.fetch_message(FLOOR_PLAN_MESSAGE_ID)
            cont=FLOOR_PLAN_MESSAGE.replace("#13#",self.bot.get_channel(CHANNEL_IDS.STAT_TRACKER_CHANNEL_ID).mention)
            cont=cont.replace("#12#",self.bot.get_channel(CHANNEL_IDS.BOTS_CHANNEL_ID).mention)
            cont=cont.replace("#11#",self.bot.get_channel(CHANNEL_IDS.SUGGESTIONS_CHANNEL_ID).mention)
            cont=cont.replace("#10#",self.bot.get_channel(CHANNEL_IDS.PROJECT_SHARE).mention)
            cont=cont.replace("#9#",self.bot.get_channel(CHANNEL_IDS.PROJECTOR_ID).mention)
            cont=cont.replace("#8#",self.bot.get_channel(CHANNEL_IDS.SEMINAR_ROOM_ID).mention)
            cont=cont.replace("#7#",self.bot.get_channel(CHANNEL_IDS.CURIOSITY_ID).mention)
            cont=cont.replace("#6#",self.bot.get_channel(CHANNEL_IDS.LOBBY_CODES_ID).mention)
            cont=cont.replace("#5#",self.bot.get_channel(CHANNEL_IDS.LOUNGE_CHANNEL_ID).mention)
            cont=cont.replace("#4#",self.bot.get_channel(CHANNEL_IDS.PA_ID).mention)
            cont=cont.replace("#3#",self.bot.get_channel(CHANNEL_IDS.ROLE_CHANNEL_ID).mention)
            cont=cont.replace("#2#",self.bot.get_channel(CHANNEL_IDS.FLOOR_PLAN_CHANNEL_ID).mention)
            cont=cont.replace("#1#",self.bot.get_channel(CHANNEL_IDS.RULES_CHANNEL_ID).mention)
            cont=cont.replace("#0#",self.bot.get_channel(CHANNEL_IDS.JUST_ZIPLINE_ID).mention)
            await message.edit(content=cont)
            self.bot.logger.printLog("debug","Floorplan updated.")
            
            channel=self.bot.get_channel(CHANNEL_IDS.RULES_CHANNEL_ID)
            message=await channel.fetch_message(RULES_MESSAGE_ID)
            await message.edit(content=RULES_MESSAGE)
            self.bot.logger.printLog("debug","Rules updated.")
            
            channel=self.bot.get_channel(CHANNEL_IDS.GHOUL_CATCHER_ID)
            message=await channel.fetch_message(GHOUL_CATCHER_MESSAGE_ID)
            await message.edit(content=GHOUL_CATCHER_MESSAGE)
            self.bot.logger.printLog("debug","Ghoul message updated.")
            self.bot.logger.printLog("debug","Message updates done.")
        
        editMesTask=asyncio.create_task(editBotMessages())

        #need a message in a channel? use this:
        if False:
            here=CHANNEL_IDS.GHOUL_CATCHER_ID
            channel=self.bot.get_channel(here)
            if channel is None:
                channel=await self.bot.fetch_channel(here)
            await channel.send("New message!")

        #add tags to forum
        if False:
            forum=self.bot.get_channel(1544085021156184214)
            if not isinstance(forum, discord.ForumChannel):
                raise ValueError("The specified channel is not a forum channel.")

            existing={tag.name for tag in forum.available_tags}
            for name in ["Tank","Support","Spirit Carry","Gun Carry","Spirit focus","Gun focus","Vitality focus","Lane bully","Assasin","Controll"]:
                if name in existing:
                    continue
                await forum.create_tag(name=name)

        
        #start the tick task
        #ticks every 1s
        cog=self.bot.get_cog("tick_cog")
        if cog and not cog.tick.is_running():
            cog.tick.start()
        self.bot.logger.printLog("debug","Tick cog checked.")
        
        if not self.bot.opSysTrue: #skip this on linux (we want this when testing)
            a=""
            for command in self.bot.commands:
                cogName=command.cog.qualified_name if command.cog else "No Cog"
                commandName=command.name
                s=f"- {cogName}: {commandName}"
                a+=s+"\n"
            writeLog("log",a,"all_commands",False,False,"w","discord_deadlock_self.bot.py","on_ready",True)


        if self.bot.opSys: #skip these running on windows (same as before)
            await asyncio.gather(changeTask, editMesTask)
            
            face=chooseFaceFromCategory("big_eyes")
            hotboot_data=deep_load_json(BotPaths.flagsFile).setdefault(BOT_FLAGS.HOTBOOT,0)
            
            if hotboot_data==0:
                await sendToChannel(self.bot,CHANNEL_IDS.BOTS_CHANNEL_ID,BOT_MESSAGES.MAIN["COLD"]+face)
            else:
                await sendToChannel(self.bot,CHANNEL_IDS.BOTS_CHANNEL_ID,BOT_MESSAGES.MAIN["HOT"]+face)
            await sendToChannel(self.bot,CHANNEL_IDS.BOTS_CHANNEL_ID,"Running bot version: "+self.bot.version+"\n"+self.bot.versionSTR)
            self.logger.printLog("debug","Startup messages sent.")
        else:
            await asyncio.gather(editMesTask)
            self.logger.printLog("debug","Task gathered.")



            
        #this is last in on_ready()
        self.bot.logger.printLog("info",f"Bot running version: {self.bot.version}\t(on_ready finished)")
        
        

async def setup(bot):
    await bot.add_cog(Ready(bot))