
import discord
from discord.ext import commands, tasks
import time
import platform
from pathlib import Path
import random

from own_utils import chooseFaceFromCategory, activeTimerExists, canUseCommand, getDictStr, colorTextForDc, colorTextForDcRainbow
from data_manage import save_json, load_json, load_txt, deep_save_json, deep_save_txt
from constants import ME, BOT_ROLE
from constants import DATE_FORMAT
from constants import CHANNEL_IDS, SpecialCharacters
from pi_specific import getAll
from debug import printLog, printLogToDc
from data_manage import load_json
from classes.bot_faces import Faces

from classes.button import Button, MultButton
from classes.find_rem import FindRem
from classes.run_home import runHome
from classes.file_paths import BotPaths
from classes.dc_colors import Colors


#there should be no commands here

#this exists because I wanted to quickly move
#all commands from the main bot file to cogs

#these commands should be organized into their own cogs later

class Unorganized(commands.Cog):
    def __init__(self,bot):
        self.bot=bot

    @commands.command()
    async def minigames(self, ctx, game:str=None):
        senderID=ctx.author.id
        if await canUseCommand(ctx,3):
            if game==None:
                games=[
                    "`!minigames find_Rem`: Try to find the enemy Rem and stop them from getting the sinners.",
                    "`!minigames run_home`: Try to go back to your base to secure your unsecured souls. (can only use if you have unsecured souls: `!my_data`)"
                ]
                await ctx.reply('\n'.join(games))
            elif game=="find_Rem":
                view=FindRem(ctx,self.bot)
                print(view.buttonTexts)
                await ctx.reply("Find the enemy Rem:", view=view)
            elif game=="run_home_not_done":
                if self.bot.user_data[str(senderID)]["main"]=="None":
                    await ctx.reply("You need to set a main first using `!set_main` in order to play this minigame")
                else:
                    userData={
                        "maxHP":self.bot.characters[self.bot.user_data[str(senderID)]["main"]]["base_HP"]+self.bot.user_data[str(senderID)]["lvl"]*self.bot.characters[self.bot.user_data[str(senderID)]["main"]]["perLvl"],
                        "HP":self.bot.characters[self.bot.user_data[str(senderID)]["main"]]["base_HP"]+self.bot.user_data[str(senderID)]["lvl"]*self.bot.characters[self.bot.user_data[str(senderID)]["main"]]["perLvl"],
                        "Lvl":self.bot.user_data[str(senderID)]["lvl"],
                        "main":self.bot.user_data[str(senderID)]["main"]
                    }
                    view=runHome(ctx,"before start",userData,self.bot)
                    await ctx.reply("Get back to the base!\nYou have: "+str(self.bot.user_data[str(senderID)]["money"]["unsecured"])+" unsecured souls!", view=view)
            else:
                await ctx.reply("No minigame exists with that name."+chooseFaceFromCategory("nervous"))


    @commands.command()
    async def help(self, ctx, section:str=None):
        senderID=ctx.author.id
        if await canUseCommand(ctx,3) or await canUseCommand(ctx,0,False,tellReason=False):
            from datetime import datetime
            tz=datetime.now().astimezone().tzinfo
            anyView=True
            if section==None:
                anyView=True
                botcommands=[
                    "`!help timer`: Commands about my timer functionality.",
                    "`!help voice`: Commands about me using voice channels.",
                    "`!help music`: Commands to play music using the bot in voice channels.",
                    "`!help moderation`: Commands about moderating what's happening in the server",
                    "`!help admin`: Commands that only 'important' people can use.",
                    "`!help data`: Commands about a minigame that is in development.",
                    "`!help tools`: Commands about some 'tools' and tools I can provide to spice up your game.",
                    "`!help extra`: Commands about no particular topic.",
                    "`!help regret`: We don't talk about these",
                ]
            elif section=="timer":
                anyView=True
                botcommands=[
                    "`!start`: Start an x minute timer. When the timer ends I put everyone into the `Deadlock [#]` channel (from lane channels).\n(Timer lenght is configureable)",
                    "`!pause`: Pauses the timer for the voice channel.",
                    "`!unpause`: Resumes the timer for the voice channel.",
                    "`!end`: Ends the timer and moves everyone immediately.",
                    "`!endit`: Ends the timer without sending people to the `Deadlock [#]` channel.",
                    "`!settimer x`: Set the timer lenght to x minutes.",
                    "`!gettimer`: Tells you the timer lenght.",
                    "`!remaining:` Tells you how much time remains on the timer.",
                ]
            elif section=="voice":
                anyView=True
                botcommands=[
                    "`!join`: I will join you in a voice chat.",
                    "`!leave`: I will leave the voice chat. (will contionue counting for the timer)"
                ]
            elif section=="music":
                anyView=True
                botcommands=[
                    "### New users may not have access to these commands.",
                    "`!join`: I will join you in a voice chat.",
                    "`!leave`: I will leave the voice chat.",
                    "`!volume`: Set my loudnes in voice chat. (between 0 and 100)",
                    "`!stops`: Stop all/any sound curently playing",
                    "`!play <youtube url>`: I will play the sound from any youtube video.",
                    "`!playlists`: I will list all your playlists.",
                    "`!playlist <playlist name> <start point>`: I will list all videos in a playlist. <start point> is at witch url to start at.(1 is the first)",
                    "`!createPL <playlist name>`: I will create a playlist for you with the given name.",
                    "`!deletePL <playlist name>`: I will delete the playlist with the given name.",
                    "`!renamePL <old name> <new name>`: Rename a playlist.",
                    "`!playPL <playlist name>`: I will start playing the playlist.",
                    "`!stopPL`: I will stop the playback of the curently active playlist.",
                    "`!playNEXT` and `!playPREV`: Play the next or previous video in the playlist.",
                    "`!addtoPL <playlist name> <youtube url>`: Add url to the given playlist.",
                    "`!removeFromPL <playlist name> <youtube url or title:<video title>>`: I will remove the given url or video with the name (format must be \"title:<exact video title>\") from the playlist.",
                    "`!removeFromPL_id <playlist name> <video number>`: I will remove the video at index <video number> from the playlist. (first video in the list is index 1)"
                ]
            elif section=="admin":
                anyView=False
                face1=chooseFaceFromCategory(Faces.sad)
                face2=chooseFaceFromCategory(Faces.nervous)
                botcommands=[
                    "`!ping`: I will send 'Pong!' if I'm alive.",
                    "`!status`: The state of the machine I'm running on and my own. (Bot version, OS and hardware)",
                    "`!version`: Current bot version.",
                    "`!check_cog`: Check if a cog is loaded.",
                    "`!get_logs`: I send you certain logs.",
                    "`!dumpAutoMes`: Sends the auto messages file into the debug channel",
                    "`!save <deep>`: Save from variable to a file. (will save automaticaly on shutdown and restart). (<deep> can be left empty; set it to `deep` to save data to appdata folder)",
                    "`!sleep`: I will sleep until a certain hour to save on energy and hardware integrity. (the bot is unavailable during sleep but will automatically start at* the designated hour)",
                    "`!restart` or `!reload`: I will restart.",
                    "`!update`: I will restart and apply changes to my code.",
                    "`!clear_loaded`: I forget stuff so I don't save incorrect data.",
                    "`!clear_user_data`: Clears user_data.json",
                    "`!shutdown`: This kills me "+face1+" (Only use in emergency no alternative "+face2+")"
                ]
            elif section=="data":
                anyView=True
                botcommands=[
                    "## The following are currently not really used.",
                    "`!set_main`: Set this to your most played character so others can know.",
                    "`!set_rank`: Manually set your rank if the API can't fetch it.",
                    "`!my_data`: I will tell you what I know about you.",
                    "`!remove_me`: I will remove your data from the \"database\""
                    "## The following are currently disabled",
                    "### And will remain disabled until determined date.",
                    #"### These were (there is no credible evidence) AI generated. And we don't know if even the creator knows what is happening in them.",
                    "~~`!set_steam_id <steamid64>`: Add your Steam ID64 — your rank will be fetched automatically from the Deadlock API and your Discord role will be assigned.~~",
                    "~~`!profile`: Show your deadlock steam profile.~~",
                    "~~`!update_rank`: Refresh your rank from the Deadlock API (use after ranking up/down).~~"
                ]
            elif section=="extra":
                anyView=True
                botcommands=[
                    "`!gl`: Wish good luck to people.",
                    "`!braincell`: When 2 or more people synced their brainwaves.",
                    "`!minigames`: Play some games while you wait for matchmaking. (W.I.P.)",
                    "`!shop`: Buy items for our minigames.",
                    "`!source`: Lobotomy (source code).",
                    "`!credit`: Give credit to people we use the works of."
                ]
            elif section=="tools":
                anyView=True
                botcommands=[
                    f"`!onlines`: Ping peopple who selected the \"ping me if I'm online\" role in {self.bot.get_channel(CHANNEL_IDS.ROLE_CHANNEL_ID).mention}"
                    "`!rand`: All sorts of randomly given stuff. (use `!rand` to learn more)",
                    "`!remind @<person_to_be_reminded> <number of> <minute/hour/day later> <reminder text>`: I will send a message after the specified amount of time, to remind someone about something.",
                    f"`!countdown <countdown name> | <date in {tz}(*)>`: I will send multiple reminder before the countdown expires.",
                    '`!countdownRemainingTime <countdown name> | <time remaining(*)>`: I will send multiple reminder before the countdown expires but instead of a date you can define the time until the countdown finishes.'
                    f"\n\n-# (*) The date/time format: {DATE_FORMAT}"
                    "## The following are currently disfunctional/not in use",
                    "`!people_at_rank <rank> <radius> <online>`: Give you the names of people who have ranks around `<rank>`(±`<radius>` (if present)). If `<online>` is present and is set to `1`, will only search from people currently online. If `<rank>` is omited I will use your rank as base.",
                ]
            elif section=="moderation":
                anyView=True
                botcommands=[
                    "`!shh`: Tell me if a user is misbehaving and if enough people do it I will mute them for a bit.\nUse ```!help shh``` to learn more!"
                ]
            elif section=="shh":
                anyView=True
                botcommands=[
                    "`!shh`: I will give you a list of predefined user names and their ids to choose from.",
                    "`!shh <Discord user id>`: You tell me that the user with this is is misbehaving; I will remember that!",
                    "`!shh`: If you use `!shh` as a reply to the message I will know that that message's author was misbehaving.",
                    "`!shh clear`: Use this in a reply to a user to clear their \"votes\". -# Moderators only!"
                ]
            elif section=="regret":
                anyView=True
                botcommands=[
                    "`!reset_the_timer`: When someone said something 'bad'. You can also trigger this command by sending a clock emoji.",
                    "`!the_timer`: I tell you how much time has passed since the last timer reset.",
                    "`!degen_board <top>`: I tell you who are the top degenerate(s)... <top> can be left out to default to <top=10>"
                ]
            elif section=="all":
                anyView=False
                botcommands=[
                    "Timer commands:",
                    "`!start`: Start an x minute timer. When the timer ends I put everyone into the `Deadlock [#]` channel (from lane channels).\n(Timer lenght is configureable)",
                    "`!pause`: Pauses the timer for the voice channel.",
                    "`!unpause`: Resumes the timer for the voice channel.",
                    "`!end`: Ends the timer and moves everyone immediately.",
                    "`!endit`: Ends the timer without sending people to the `Deadlock [#]` channel.",
                    "`!settimer x`: Set the timer lenght to x minutes.",
                    "`!gettimer`: Tells you the timer lenght.",
                    "`!remaining:` Tells you how much time remains on the timer.",
                    ""
                    "Voice channel commands:"
                    "`!join`: I will join you in a voice chat.",
                    "`!leave`: I will leave the voice chat. (will contionue counting for the timer)",
                    ""
                    "Music commands:"
                    "### New users may not have access to these commands.",
                    "`!join`: I will join you in a voice chat.",
                    "`!leave`: I will leave the voice chat.",
                    "`!volume`: Set my loudnes in voice chat. (between 0 and 100)",
                    "`!stops`: Stop all/any sound curently playing",
                    "`!play <youtube url>`: I will play the sound from any youtube video.",
                    "`!playlists`: I will list all your playlists.",
                    "`!playlist <playlist name> <start point>`: I will list all videos in a playlist. <start point> is at witch url to start at.(1 is the first)",
                    "`!createPL <playlist name>`: I will create a playlist for you with the given name.",
                    "`!deletePL <playlist name>`: I will delete the playlist with the given name.",
                    "`!renamePL <old name> <new name>`: Rename a playlist.",
                    "`!playPL <playlist name>`: I will start playing the playlist.",
                    "`!stopPL`: I will stop the playback of the curently active playlist.",
                    "`!playNEXT` and `!playPREV`: Play the next or previous video in the playlist.",
                    "`!addtoPL <playlist name> <youtube url>`: Add url to the given playlist.",
                    "`!removeFromPL <playlist name> <youtube url or title:<video title>>`: I will remove the given url or video with the name (format must be \"title:<exact video title>\") from the playlist.",
                    "`!removeFromPL_id <playlist name> <video number>`: I will remove the video at index <video number> from the playlist. (first video in the list is index 1)",
                    ""
                    "Admin commands:"
                    "`!ping`: I will send 'Pong!' if I'm alive.",
                    "`!status`: The state of the machine I'm running on and my own. (Bot version, OS and hardware)",
                    "`!version`: Current bot version.",
                    "`!check_cog`: Check if a cog is loaded.",
                    "`!get_logs`: I send you certain logs.",
                    "`!dumpAutoMes`: Sends the auto messages file into the debug channel",
                    "`!save <deep>`: Save from variable to a file. (will save automaticaly on shutdown and restart). (<deep> can be left empty; set it to `deep` to save data to appdata folder)",
                    "`!sleep`: I will sleep until a certain hour to save on energy and hardware integrity. (the bot is unavailable during sleep but will automatically start at* the designated hour)",
                    "`!restart` or `!reload`: I will restart.",
                    "`!update`: I will restart and apply changes to my code.",
                    "`!clear_loaded`: I forget stuff so I don't save incorrect data.",
                    "`!clear_user_data`: Clears user_data.json",
                    "`!shutdown`: This kills me "+face1+" (Only use in emergency no alternative "+face2+")",
                    ""
                    "Data manipulation:",
                    "## The following are currently not really used.",
                    "`!set_main`: Set this to your most played character so others can know.",
                    "`!set_rank`: Manually set your rank if the API can't fetch it.",
                    "`!my_data`: I will tell you what I know about you.",
                    "`!remove_me`: I will remove your data from the \"database\"",
                    "## The following are currently disabled",
                    "### And will remain disabled until determined date.",
                    "~~`!set_steam_id <steamid64>`: Add your Steam ID64 — your rank will be fetched automatically from the Deadlock API and your Discord role will be assigned.~~",
                    "~~`!profile`: Show your deadlock steam profile.~~",
                    "~~`!update_rank`: Refresh your rank from the Deadlock API (use after ranking up/down).~~",
                    ""
                    "Unorganized commands:",
                    "`!gl`: Wish good luck to people.",
                    "`!braincell`: When 2 or more people synced their brainwaves.",
                    "`!minigames`: Play some games while you wait for matchmaking. (W.I.P.)",
                    "`!shop`: Buy items for our minigames.",
                    "`!source`: Lobotomy (source code).",
                    "`!credit`: Give credit to people we use the works of.",
                    ""
                    "Tools:"
                    f"`!onlines`: Ping peopple who selected the \"ping me if I'm online\" role in {self.bot.get_channel(CHANNEL_IDS.ROLE_CHANNEL_ID).mention}"
                    "`!rand`: All sorts of randomly given stuff. (use `!rand` to learn more)",
                    "`!remind @<person_to_be_reminded> <number of> <minute/hour/day later> <reminder text>`: I will send a message after the specified amount of time, to remind someone about something.",
                    f"`!countdown <countdown name> | <date in {tz}(*)>`: I will send multiple reminder before the countdown expires.",
                    '`!countdownRemainingTime <countdown name> | <time remaining(*)>`: I will send multiple reminder before the countdown expires but instead of a date you can define the time until the countdown finishes.'
                    f"\n\n-# (*) The date/time format: {DATE_FORMAT}"
                    "## The following are currently disfunctional/not in use",
                    "`!people_at_rank <rank> <radius> <online>`: Give you the names of people who have ranks around `<rank>`(±`<radius>` (if present)). If `<online>` is present and is set to `1`, will only search from people currently online. If `<rank>` is omited I will use your rank as base.",
                    ""
                    "shh commands.",
                    "`!shh`: Tell me if a user is misbehaving and if enough people do it I will mute them for a bit.\nUse ```!help shh``` to learn more!",
                    "`!shh`: I will give you a list of predefined user names and their ids to choose from.",
                    "`!shh <Discord user id>`: You tell me that the user with this is is misbehaving; I will remember that!",
                    "`!shh`: If you use `!shh` as a reply to the message I will know that that message's author was misbehaving.",
                    "`!shh clear`: Use this in a reply to a user to clear their \"votes\". -# Moderators only!",
                    ""
                    "Commands we don't speak about:",
                    "`!reset_the_timer`: When someone said something 'bad'. You can also trigger this command by sending a clock emoji.",
                    "`!the_timer`: I tell you how much time has passed since the last timer reset.",
                    "`!degen_board <top>`: I tell you who are the top degenerate(s)... <top> can be left out to default to <top=10>"
                ]
            else:
                anyView=True
                await ctx.reply("No command 'folder' exist with that name.")
                return

            if (senderID==ME or any(role.id == BOT_ROLE for role in ctx.author.roles)) or anyView:
                if len(botcommands)!=0:
                    await ctx.reply('\n'.join(botcommands))
            else:
                await ctx.reply("You are not allowed to view these commands.")

    @commands.command()
    async def status(self,ctx):
        senderID=ctx.author.id
        if await canUseCommand(ctx,3):
            if random.randint(0,9)==0:
                if senderID==ME:
                    face=chooseFaceFromCategory("annoyed")
                    #WATCH OUT!!!
                    #DO NOT DELETE OR REPLACE
                    l="‎ " #this is not a 'space' character (that wouldn't work) this is an invisible character different from a 'space'
                    #DO NOT DELETE OR REPLACE
                    #WATCH OUT!!!
                    l=SpecialCharacters.EMPTY
                    for i in face:
                        l+=" "
                    l+="(Why do you want to know?)"
                    await ctx.reply(l+"\n"+face)
            winlin=platform.system()
            cpu=platform.machine()
            try:
                lindistr=platform.freedesktop_os_release()
            except:
                lindistr=None
            curTime=time.time()//1
            diff=curTime-self.bot.bootTime
            hours=diff//60//60
            diff-=diff//60//60*60*60
            minutes=diff//60
            diff-=diff//60*60
            seconds=diff
            extra=""
            if hours>24:
                extra="\nI'm tired. "+chooseFaceFromCategory("tired")
            await ctx.reply("Bot version: "+self.bot.version+" "+self.bot.versionSTR+"\nOS: "+winlin+"\nHardware I'm living on: "+cpu+"\nI've been running for: "+str(hours)+" hours, "+str(minutes)+" minutes and "+str(seconds)+" seconds."+extra)
            if lindistr!=None:
                await ctx.reply(getAll()+lindistr["PRETTY_NAME"],delete_after=30)
                printLog("info",getAll()+lindistr["PRETTY_NAME"])
                #await ctx.send("Fun fact: Most likely I'm running on a rasberry pi 5. :D\nLinux dist: "+lindistr["PRETTY_NAME"],delete_after=30)

    @commands.command()
    async def version(self,ctx):
        senderID=ctx.author.id
        if await canUseCommand(ctx,3):
            await ctx.reply("Bot version: "+self.bot.version+"\n"+self.bot.versionSTR)

    @commands.command()
    async def source(self,ctx):
        if await canUseCommand(ctx):
            file=discord.File(Path(__file__))
            await ctx.reply("My brain: `https://github.com/PED-afk/deadlock_bot`",file=file)

    @commands.command()
    async def credit(self,ctx):
        if await canUseCommand(ctx):
            await ctx.reply(await getDictStr(load_json(BotPaths.credits_file)))

    @commands.command()
    async def set_main(self, ctx,main:str):
        senderID=ctx.author.id
        if await canUseCommand(ctx,3):
            character=self.bot.characters
            if main in character.keys():
                self.bot.user_data[str(senderID)]["main"]=main
                await ctx.reply("You set your main to: "+main)
            else:
                await ctx.reply("That is not a valid character.")

    @commands.command()
    async def my_data(self,ctx):
        senderID=ctx.author.id
        if await canUseCommand(ctx,3):
            message=await getDictStr(self.bot.user_data[str(senderID)],True,format=False)
            await ctx.reply(message,delete_after=30)

    @commands.command()
    async def my_data_admin(self,ctx):
        senderID=ctx.author.id
        if await canUseCommand(ctx,2):
            await printLogToDc(self.bot,"debug",self.bot.user_data[str(senderID)])
            message=await getDictStr(self.bot.user_data[str(senderID)],format=False)
            await ctx.reply(message,delete_after=30)
            
    @commands.command()
    async def remove_me(self,ctx):
        senderID=ctx.author.id
        if await canUseCommand(ctx,3):
            self.bot.user_data.pop(str(senderID),None)
            if random.randint(0,1)==0:
                face=chooseFaceFromCategory("nervous")
            else:
                face=chooseFaceFromCategory("question")
            await ctx.reply("Who are you?\n"+face)

    @commands.command()
    async def save(self,ctx,deep:str=""):
        senderID=ctx.author.id
        if await canUseCommand(ctx,2):
            save_json(BotPaths.user_data_path,self.bot.user_data)
            face=chooseFaceFromCategory("concentrate")
            extra=" "
            if deep=="deep":
                face=chooseFaceFromCategory("deep_concentrate")
                deep_save_json(BotPaths.user_data_file,self.bot.user_data)
                deep_save_txt(BotPaths.degen_timer_file,str(self.bot.degenTimer))
                extra=".. HARDER! "
            await ctx.reply("Saving some stuff."+extra+face,delete_after=10)

    @commands.command()
    async def clear_loaded(self,ctx):
        senderID=ctx.author.id
        if await canUseCommand(ctx,3):
            if senderID==ME:
                self.bot.user_data={}
        await ctx.reply("I forgor. Head empty...\n"+chooseFaceFromCategory("big_eyes"))

    @commands.command()
    async def clear_user_data(self,ctx):
        senderID=ctx.author.id
        if await canUseCommand(ctx,3):
            if senderID==ME:
                self.bot.user_data={}
                save_json(BotPaths.user_data_path,{})
        await ctx.reply("I forgor. Head empty...\n"+chooseFaceFromCategory("big_eyes"))

    @commands.command()
    async def set_rank(self, ctx,rank:str=None):
        senderID=ctx.author.id
        if await canUseCommand(ctx,3):
            if rank==None:
                await ctx.reply("Please provide a rank.")
            else:
                rank=rank.lower()
                if rank in self.bot.ranks.keys():
                    self.bot.user_data[str(senderID)]["rank"]=rank
                    await ctx.reply("Your rank has been set to: "+rank)
                else:
                    await ctx.reply("The rank you want to set does not exist.")

    @commands.command()
    async def people_at_rank(self, ctx,rank:str=None,r:int=0,online:int=0):
        r=abs(r)
        senderID=ctx.author.id
        if await canUseCommand(ctx,3):
            if rank==None:
                rank=self.bot.user_data[str(senderID)]["rank"]
                if rank=="None":
                    await ctx.reply("I can't use your rank as a base, because you haven't set your rank yet.")
                    return
            base=list(self.bot.ranks.keys()).index(rank)
            lookedForRanks=list(self.bot.ranks.keys())[max(0,base-r):min(base+r,len(list(self.bot.ranks.keys()))-1)]
            lookedForPeople=[]
            for i,(key,value) in enumerate(self.bot.user_data.items()):
                if key==str(senderID):
                    continue
                if value["rank"] in lookedForRanks:
                    if online:
                        for guild in self.bot.guilds:
                            member = guild.get_member(int(key))
                            if member:
                                if member.status!=discord.Status.online:
                                    continue
                    lookedForPeople.append((await self.bot.fetch_user(int(key))).display_name+": "+value["rank"])
            if len(lookedForPeople)!=0:
                await ctx.reply("These people have rank simmilar to what you are looking for:\n"+'\n'.join(lookedForPeople))
            else:
                if online:
                    await ctx.reply("No online people are in that rank. "+chooseFaceFromCategory("sad"))
                else:
                    await ctx.reply("No people found. "+chooseFaceFromCategory("sad"))










async def setup(bot):
    await bot.add_cog(Unorganized(bot))


