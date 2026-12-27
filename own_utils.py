
import random
from discord.ext import commands
import discord
from datetime import datetime, timedelta
import time
from dateutil.relativedelta import relativedelta

from my_constants import ME, BOT_ROLE, MOD_ROLE
from my_constants import DATE_FORMAT, TZ
from my_constants import CHANNEL_IDS
from my_constants import BOT_ID
from my_constants import FUNLOCK_SERVER_ID
from my_constants import IGNORED_LOG_TYPES
from debug import printLogToDc
from classes.bot_faces import Faces
from logPrinter.logPrinter import _Colors

BOTFACES=Faces

def activeTimerExists(bot:commands.Bot):
    """
    Returns True if the bot arg has any timers that are not `None`
    """
    for i, (timerName,timerData) in enumerate(bot.timers.items()):
        if timerData["time"]!=None:
            return True
    return False

def stopActiveChildren(bot:commands.Bot):
    for name in bot.childIdCounts:
        if bot.childIdCounts[name]>0:
            bot.logger.printLog("debug",f"Child count in {name}: {bot.childIdCounts[name]}.")
            for i in range(bot.childIdCounts[name]):
                bot.stop_other(name)
                bot.logger.printLog("debug","Stoped child.")
    bot.logger.printLog("debug","Stoped all children.")

def getShhValue(id:int,data) -> float:
    finValue=0
    if str(id) in data:
        for report in data[str(id)]:
            #report is a dict
            finValue+=report["mult"]
    return finValue

def updateShh(data:dict)->dict:
    newData={}
    for key,value in data.items():
        newData[key]=[]
        #value is a list of reports
        for report in value:
            #report is a dict
            if report["expires"]>=time.time():
                newData[key].append(report)
    return newData

def colorTextForDc(text:str,color:str,putCodeBlock:bool=True):
    """
    color must be something from _Colors.`var`
    """
    extra=""
    begin=""
    if putCodeBlock:
        extra="\n```"
        begin="ansi\n"
    return extra+begin+color+text+_Colors.END+extra

def colorTextForDcRainbow(text:str,blockLength:int=1):
    if blockLength<1:
        raise ValueError("BlockLength must be at least 1")
    
    final=""
    rain_Colors=[_Colors.RED,_Colors.YELLOW,_Colors.GREEN,_Colors.BLUE,_Colors.PURPLE]
    colorIDX=0
    for letter in text:
        if letter==" ":
            #colorIDX=0 #lookes bad
            final+=letter
            continue
        final+=colorTextForDc(letter,rain_Colors[(colorIDX//blockLength)%len(rain_Colors)],False)
        colorIDX+=1
    return "```ansi\n"+final+_Colors.END+"\n```"

def chooseFaceFromCategory(category:str|list[str]) -> str:
    """
    
    Randomly selects a face from the given category
    """
    if isinstance(category,list):
        category=random.choice(category)
    if category not in BOTFACES.faces:
        return f"(face category {category} not found)"
    curFaces=BOTFACES.faces[category]
    return random.choice(curFaces)

async def canUseCommand(ctx:commands.Context, mode:int=3, inChannel:bool=True, inVoice:bool=False, tellReason:bool=True):
    """
    
    Check if user can use this command\n
    `mode`\n
    - 0: user id must match ME\n
    - 1: check for "Day ones" role\n
    - 2: check for "can use the bot" role\n
    - 3: anyone (default)\n
    \n
    `inChannel`\n
    \tMust be sent in the correct channel\n\n
    `inVoice`\n
    \tIf True, user must be in a voice channel\n\n
    `tellReason`\n
    \tSend a reply to tell the user why they CAN'T use the command
    """
    
    if inChannel and ctx.channel.id!=CHANNEL_IDS.BOTS_CHANNEL_ID:
        return False
    if inVoice and ctx.author.voice==None:
        if tellReason:
            await ctx.reply("You must be in a voice channel to use this command.")
        return False

    if mode==-1 and ctx.author.id!=BOT_ID:
        if tellReason:
            await ctx.reply("You are not me.")
        return False
    
    if mode==0 and ctx.author.id!=ME:
        if tellReason:
            await ctx.reply("You are not the main guy.")
        return False

    elif mode==1 and not any(role.id == MOD_ROLE for role in ctx.author.roles) and not await canUseCommand(ctx,0,inChannel,inVoice,False):
        if tellReason:
            await ctx.reply("You are not a moderator.")
        return False

    elif mode==2 and not any(role.id==BOT_ROLE for role in ctx.author.roles) and not await canUseCommand(ctx,1,inChannel,inVoice,False):
        if tellReason:
            await ctx.reply("You do not have permission to use this command.")
        return False

    return True

async def getDictStr(d: dict, hideSome:bool=False, hideThese:dict={"hidden":"normal","items":"len==#0","steamID3":"normal","steamID64":"normal","rank":"value==#None"}, format:bool=True, indent=0):
    """

    Creates a str from a dict <key>:<value> format\n\n
    hideSome: skips specific keys specified in hideThese\n
    hideThese: a dict containing the keys to hide and when to hide them.

    """
    inData=""
    for innerKey, innerData in d.items():
        if hideSome:
            skip=False
            for key,data in hideThese.items():
                if innerKey==key:
                    if data=="normal":
                        skip=True
                        break
                    elif "len" in data:
                        inDataLen=len(innerData)
                        compareTo=int(data.split("#")[1])
                        if "!=" in data:
                            if inDataLen!=compareTo:
                                skip=True
                                break
                        elif "==" in data:
                            if inDataLen==compareTo:
                                skip=True
                                break
                        elif ">" in data:
                            if inDataLen>compareTo:
                                skip=True
                                break
                        elif "<" in data:
                            if inDataLen<compareTo:
                                skip=True
                                break
                    elif "value" in data:
                        inDataVal=str(innerData)
                        if inDataVal.isnumeric():
                            inDataVal=int(inDataVal)
                        
                        compareTo=data.split("#")[1]
                        if compareTo.isnumeric():
                            compareTo=int(compareTo)
                        if "!=" in data:
                            if inDataVal!=compareTo:
                                skip=True
                                break
                        elif "==" in data:
                            if inDataVal==compareTo:
                                skip=True
                                break
                        elif ">" in data:
                            if inDataVal>compareTo:
                                skip=True
                                break
                        elif "<" in data:
                            if inDataVal<compareTo:
                                skip=True
                                break
            if skip:
                continue
        if indent==0:
            if format:
                inData+="# "
        if isinstance(innerData, dict):
            inData+="\t"*indent+str(innerKey)+":\n"
            inData+="\t"*indent+await getDictStr(innerData, hideSome, hideThese, format, indent+1)
        else:
            inData+="\t"*indent+str(innerKey)+": "
            inData+=str(innerData)+"\n"
    return inData

def format_duration(seconds: int) -> str:
    """
    Turns a second interval into year month etc format leaving out leading zeros. (NOT a date)\nReturns a str
    """
    units=[
        ("year", 365 * 24 * 60 * 60),
        ("month", 30 * 24 * 60 * 60),
        ("day", 24 * 60 * 60),
        ("hour", 60 * 60),
        ("minute", 60),
        ("second", 1),
    ]
    parts=[]
    for name, size in units:
        value, seconds=divmod(seconds, size)
        # Don't show leading zeros
        if value or parts:
            parts.append(f"{value} {name}{'s' if value!=1 else ''}")
    return ", ".join(parts)

def formatedCurTime(tz=None) -> str:
    """
    Returns the current time as a str
    """
    if tz is not None:
        return datetime.now(tz).strftime(DATE_FORMAT)
    return datetime.now().strftime(DATE_FORMAT)

def date_to_timestamp(date_str):
    return datetime.strptime(date_str, DATE_FORMAT).timestamp()

def add_time_offset(amount: int, unit: str) -> str:
    """
    returns the curent date + <amount> in <unit>
    """
    now=datetime.now(TZ)

    if unit=="day":
        future=now+timedelta(days=amount)
    elif unit=="hour":
        future=now+timedelta(hours=amount)
    elif unit=="minute":
        future=now+timedelta(minutes=amount)
    else:
        raise ValueError("Unit must be 'day', 'hour', or 'minute'.")
    return future.strftime(DATE_FORMAT)

def add_duration_string(time_str: str) -> datetime:
    #time_str is NOT a DATE
    years, months, days = map(int, time_str.split()[0].split("."))
    hours, minutes, seconds = map(int, time_str.split()[1].split(":"))
    
    now=datetime.now(TZ)
    result=now+relativedelta(
        years=years,
        months=months,
        days=days,
        hours=hours,
        minutes=minutes,
        seconds=seconds
    )
    return result

def countdown_dates(target_date: str) -> dict[str, str]:
    target=datetime.strptime(target_date, DATE_FORMAT)
    offsets={
        "NOW": timedelta(seconds=0),
        "5 seconds": timedelta(seconds=5),
        "10 seconds": timedelta(seconds=10),
        "30 seconds": timedelta(seconds=30),
        "1 minute": timedelta(minutes=1),
        "5 minutes": timedelta(minutes=5),
        "10 minutes": timedelta(minutes=10),
        "15 minutes": timedelta(minutes=15),
        "30 minutes": timedelta(minutes=30),
        "1 hour": timedelta(hours=1),
    }
    return {name: (target - offset).strftime(DATE_FORMAT) for name, offset in offsets.items()}

"""def dateCompare(list1:list[str], op:str, list2:list[str]) -> bool:
    if op not in ["==","!=",">","<",">=","<="]:
        bot.logger.printLog("warning",f"Operasion not supported: {op}")
        return False
    if len(list1)!=len(list2):
        bot.logger.printLog("warning",f"Lists are not the same length.")
        return False
    for a, b in zip(list1, list2):
        try:
            if op=="==":
                if float(a)!=float(b):
                    return False
            elif op=="!=":
                if float(a)==float(b):
                    return False
            elif op==">":
                if float(a)<=float(b):
                    return False
            elif op=="<":
                if float(a)>=float(b):
                    return False
            elif op==">=":
                if float(a)<float(b):
                    return False
            elif op=="<=":
                if float(a)>float(b):
                    return False
        except ValueError:
            continue
    return True"""

def add_auto_message(bot:commands.Bot, message:str,where:str,difA:int,difMes:str,date:str):
    if difMes.removesuffix("s") not in ["hour","day","minute","second"]:
        printLogToDc(bot,"error",f"Argument difMes is incorrect.\nExpected: ['hour','day','minute','second']\nWas given: {difMes}")
        raise KeyError(f"Argument difMes is incorrect.\nExpected: ['hour','day','minute','second']\nWas given: {difMes}")
    mesDict={}
    mesDict["toWhere"]=where
    mesDict["done"]=False
    mesDict["allowedDiference"]={}
    mesDict["allowedDiference"]["amount"]=difA
    mesDict["allowedDiference"]["measurement"]=difMes.removesuffix("s")
    mesDict["date"]=date
    bot.autoMessages[message]=mesDict


async def cleanChannel(bot:commands.Bot, channelID:int,cleanRange:int):
    wasMin2=False
    if cleanRange==-1:
        cleanRange=None
    elif cleanRange==-1:
        wasMin2=True
        cleanRange=None
        
    async for msg in bot.get_channel(channelID).history(limit=cleanRange):
        should_delete = True

        if wasMin2:
            should_delete=(msg.author.id == ME or (
                    msg.author.bot
                    and msg.reference is not None
                    and msg.reference.message_id is not None
                    and msg.reference.resolved is not None
                    and msg.reference.resolved.author.id == ME
                )
            )
        if not should_delete:
            continue
        
        try:
            await msg.delete()
        except discord.Forbidden:
            bot.logger.printLog("error","I don't have permission to delete this messages.")
            break
        except discord.HTTPException:
            pass
    bot.logger.printLog("info",f"Finished deleting all messages in channel: {channelID}")

async def sendToChannel(bot:discord.Client, channelId:int, message:str, file:discord.File=None):
    channel=await getChannelById(bot,channelId)
    await channel.send(message,file=file)
    bot.logger.printLog("log","Sent message to channel.")

async def getChannelById(bot: discord.Client,id: int):
    channel=bot.get_channel(id)
    if channel is None:
        channel=await bot.fetch_channel(id)
    return channel

async def getUserById(bot:commands.Bot, user_id:int):
    """
    Return a user object found with id
    """
    user=bot.get_user(user_id)
    if user is None:
        user=await bot.fetch_user(user_id)
    return user

async def userHasRoleById(user:discord.User,roleId:int):
    if any(role.id==roleId for role in user.roles):
        return True
    return False

async def removeRoleFromEveryone(bot:commands.Bot,roleID:int,guildID:int=FUNLOCK_SERVER_ID):
    guild=bot.get_guild(guildID)
    if guild is None:
        bot.logger.printLog("error","Guild not found")
        return
    role=guild.get_role(roleID)
    if role is None:
        bot.logger.printLog("error","Role not found")
        return
    
    for member in role.members:
        try:
            await member.remove_roles(role)
            bot.logger.printLog("error",f"Removed role from {member.name}")
        except discord.Forbidden:
            bot.logger.printLog("error",f"Missing permissions for {member.name}")
        except discord.HTTPException as e:
            bot.logger.printLog("error",f"Failed to remove role from {member.name}: {e}")





