
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
#ezek legyenek elősször


import os
from dotenv import load_dotenv

import discord
from discord.ext import commands, tasks

from classes.child_bot_classes import Test
from constants import CHANNEL_IDS


#Set up the bot with a command prefix
intents = discord.Intents.default()
intents.messages = True
intents.message_content = True
"""
intents.voice_states = True
intents.reactions = True
intents.members = True
intents.guilds = True
intents.presences = True
"""

bot=Test(command_prefix='?', intents=intents,help_command=None)
@bot.event
async def on_ready():
    channel=bot.get_channel(CHANNEL_IDS.BOTS_CHANNEL_ID)
    await channel.send("I have awakened.")


load_dotenv()
bot.run(os.getenv("DISCORD_TOKEN_TEST_REMLING"))

