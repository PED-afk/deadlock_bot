

import discord
from discord.ext import commands, tasks

import os
from dotenv import load_dotenv

from classes.mybot_class import MyBot

from my_constants import IGNORED_LOG_TYPES
from logPrinter.logPrinter import Logger
logger=Logger(IGNORED_LOG_TYPES)


#Set up the bot with a command prefix
intents=discord.Intents.default()
intents.messages=True
intents.message_content=True
intents.voice_states=True
intents.reactions=True
intents.members=True
intents.guilds=True
intents.presences=True

#later maybe remove help_command=None
#if do:
#put hidden=True into @bot.command() in the hidden cog so they dont show up
#description="" into @bot.command() so the auto help command looks good(?)

#idk if we want this because the auto help looks somewhat bad (ours is not better either)
#and we have more controll over custom with `help_command=None`
doAll=True
bot=MyBot(command_prefix='!', intents=intents, help_command=None,logger=logger, doAll=doAll)


load_dotenv()
bot.run(os.getenv("DISCORD_TOKEN"))

