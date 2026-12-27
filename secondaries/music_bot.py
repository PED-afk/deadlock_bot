
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
#ezek legyenek elősször


import os
from dotenv import load_dotenv

import discord
from discord.ext import commands, tasks

from classes.child_bot_classes import Music
from debug import printLogToDc
from my_constants import CHANNEL_IDS
from my_constants import FUNLOCK_SERVER_ID, REMLING_NAMES
from my_constants import BOT_MESSAGES
from classes.file_paths import BotPaths
from logPrinter.logPrinter import Logger

#Set up the bot with a command prefix
intents = discord.Intents.default()
intents.messages = True
intents.message_content = True
intents.voice_states = True
intents.members = True
"""
intents.reactions = True
intents.guilds = True
intents.presences = True
"""

bot_id=int(sys.argv[1])
if 2<bot_id or bot_id<0:
    Logger().printLog("sub_error",f"ID out of range: {bot_id}")
    exit()
bot=Music(id=bot_id,command_prefix='?', intents=intents,help_command=None)

@bot.event
async def on_ready():
    channel=bot.get_channel(CHANNEL_IDS.BOTS_CHANNEL_ID)
    message=BOT_MESSAGES.MUSIC.START[f"M{bot.id}"]+f"{bot.version}\n\t\t{bot.versionSTR}"
    #await channel.send(message)
    printLogToDc(bot,"sub_debug","Music child started.")
    
    guild=bot.get_guild(FUNLOCK_SERVER_ID)
    name=REMLING_NAMES[f"M{bot.id}"][FUNLOCK_SERVER_ID]
    bot.logger.printLog("sub_debug",name)
    if guild:
        await guild.me.edit(nick=name)
    tick.start()

@bot.event
async def on_message(message):
    if message.author.bot:
        return
    await bot.process_commands(message)

@tasks.loop(seconds=1)
async def tick():
    name=BotPaths.CHILDREN_BOT_PATHS.MUSIC
    #self.bot.logger.printLog("sub_debug",f"Reading {(name+str(bot.id)+'.txt')}")
    with open(BotPaths.CHILDREN_BOT_PATHS.COMS_FOLDER / (name+str(bot.id)+".txt"),"r") as f:
        if f.readline().strip()=='1':
            bot.logger.printLog("sub_info","Sub stop request recieved. Stopping!")
            printLogToDc(bot,"sub_debug","Music child stoped.")
            await bot.close()


load_dotenv()
bot.run(os.getenv(f"DISCORD_TOKEN_M{bot_id}_REMLING"))

