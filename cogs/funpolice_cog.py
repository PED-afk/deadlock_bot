
import discord
from discord.ext import commands, tasks
import asyncio
import time
import random
import shutil

import yt_dlp

from own_utils import chooseFaceFromCategory, canUseCommand, getUserById
from deadlock_bot.my_constants import CHANNEL_IDS, SPECIALCHARACTERS
from debug import printLogToDc, printLog
from classes.file_paths import BotPaths
from deadlock_bot.my_constants import USER_CLEVER
from classes.bot_faces import Faces
from debug import setupFolders

#to tell users if their jokes are not very good

class FunPolice(commands.Cog):
    def __init__(self,bot):
        self.bot=bot
    
    @commands.command()
    async def poor_taste(self,ctx, mention:discord.Member=None):
        extra=""
        if mention==None:
            extra+="\n\n-# mention a user in the command to add a point to the leaderboard "
        else:
            extra+=f"\nPoor taste saved to the leaderboard. "+chooseFaceFromCategory(Faces.nervous)
            if mention.id not in self.bot.poorTasteLeaderboard:
                self.bot.poorTasteLeaderboard[mention.id]=0
            self.bot.poorTasteLeaderboard[mention.id]+=1
        await ctx.reply(f"Poor taste in jokes detected!"+extra)

    @commands.command()
    async def poor_taste_board(self,ctx,top:int=10,real:int=0):
        real=(False if real==0 else True)
        specialUsers=[]
        allMsg=""
        if not real:
            for id in specialUsers:
                user=await getUserById(self.bot,id)
                allMsg+="\n"+user.display_name+":\t"+SPECIALCHARACTERS.INF
        for userId in dict(sorted(self.bot.poorTasteLeaderboard.items(), key=lambda item: item[1], reverse=True)[:top]):
            userId=int(userId)
            user=await getUserById(self.bot,userId)
            if userId in specialUsers:
                if real:
                    allMsg+="\n"+user.display_name+":\t"+str(self.bot.poorTasteLeaderboard[userId])
            else:
                allMsg+="\n"+user.display_name+":\t"+str(self.bot.poorTasteLeaderboard[userId])
        await ctx.reply(allMsg)

async def setup(bot):
    await bot.add_cog(FunPolice(bot))
