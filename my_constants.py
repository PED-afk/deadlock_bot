
import discord
from pathlib import Path

from holidayfyi import easter_western
from datetime import date, datetime, timezone

DATE_FORMAT="%Y.%m.%d %H:%M:%S"
DATE_FORMAT_DATE="%Y.%m.%d"
DATE_FORMAT_TIME="%H:%M:%S"
TZ=timezone.utc

IGNORED_LOG_TYPES=[]

BASE = Path(__file__).parent
SECOND_BASE=BASE.parent / "second_deadlock_bot"

RANK_NAMES = [
    "initiate", "seeker", "alchemist", "arcanist", "ritualist",
    "emissary", "archon", "oracle", "phantom", "ascendant", "eternus"
]

RANK_COLORS = {
    "initiate":   discord.Color.from_rgb(180, 180, 180),
    "seeker":     discord.Color.from_rgb(150, 30, 30),
    "alchemist":  discord.Color.from_rgb(50, 120, 200),
    "arcanist":   discord.Color.from_rgb(40, 140, 60),
    "ritualist":  discord.Color.from_rgb(160, 90, 40),
    "emissary":   discord.Color.from_rgb(180, 40, 40),
    "archon":     discord.Color.from_rgb(120, 50, 180),
    "oracle":     discord.Color.from_rgb(160, 110, 50),
    "phantom":    discord.Color.from_rgb(180, 180, 190),
    "ascendant":  discord.Color.from_rgb(210, 170, 50),
    "eternus":    discord.Color.from_rgb(0, 210, 200),
}

HERO_ID_MAP = {
    1: "Infernus", 2: "Seven", 3: "Vindicta", 4: "Lady Geist", 6: "Abrams",
    7: "Wraith", 8: "McGinnis", 10: "Paradox", 11: "Dynamo", 12: "Kelvin",
    13: "Haze", 14: "Bebop", 15: "Ivy", 17: "Warden", 18: "Viscous",
    19: "Yamato", 20: "Mo & Krill", 25: "Shiv", 27: "Pocket", 31: "Mirage",
    35: "Calico", 50: "Holliday", 52: "Grey Talon", 53: "Lash", 55: "Sinclair",
    56: "Viper", 57: "Wraith", 58: "Dynamo", 60: "Magician", 61: "Trapper",
    62: "Nano", 63: "Fathom", 64: "Slork", 70: "Viscous", 71: "Yamato",
    80: "Kali", 81: "The Doorman",
}




class SPECIALCHARACTERS():
    EMPTY="‎ "
    INF="∞"


class ROLES():
    BOT_PROGRAMMER=1523561168956817578
    GITHUB_HELPER=1542983727632752740
    GITHUB_HELPER_APLICANT=1543929441225412608
    BOT_ROLE_NOT_AUTO_CREATED=1544310435451248660
    BOT_ROLE_AUTO=1515063240097534178
    ANNOUNCEMENTS=1557693455772164096
    PROGRAMMER=1543698321279946874
    MODER=1573725539452194907
    REGULAR=1530270967736041712
    IFONLINE=1550424746720624640
    BOT_PROGRAMMER_APLICANT=1543929441225412608
    CUSTOM_MATCH=1569045662887055480
    CUSTOM_MATCH_PART=1569082222181355690
    class COLORS():
        PURPLE=1543693742031249418
        BLUE=1535060305116401704
        GREEN=1543685911328460980
        PINK=1534677907358879765
        YELLOW=1543685960292900884
        ORANGE=1543689973117489212
        RED=1543686317228167311
        BLACK=1557696742420512811
        WHITE=1557696656990801971
    FUN_POLICE=1582453785425617086

class CHANNEL_IDS():
    FLOOR_PLAN_CHANNEL_ID=1554145604840456222
    RULES_CHANNEL_ID=1526999395092922469
    ROLE_CHANNEL_ID=1543701162581168228
        
    BOTS_CHANNEL_ID=1515333724269445270
    BOT_DEBUG_CHANNEL_ID=1524176375903420466
    TEST_CHANNEL_ID=1577319324530647164
    LOUNGE_CHANNEL_ID=1510049700416327753
    
    JUST_ZIPLINE_ID=1520781404315848736
    GHOUL_CATCHER_ID=1585828078393757807
    PA_ID=1535310773684019201
    LOBBY_CODES_ID=1515295871028432977
    CURIOSITY_ID=1544085021156184214
    SEMINAR_ROOM_ID=1521993492572799037
    PROJECTOR_ID=1515343404383473775
    PROJECT_SHARE=1523560126806622298
    SUGGESTIONS_CHANNEL_ID=1544060319263883324
    STAT_TRACKER_CHANNEL_ID=1515053044813791282
    
    class VC():
        GENERAL=1510049700416327754
        TEST=1562412044144349194

APP_NAME="FUNLOCK_BOT"

MESSAGE_CD=60*60*0.1  #6 minutes
GREET_CD=60*60*12     #12 hours

MAX_MESSAGE_LEN=2000

MAX_PLAYLIST_PER_USER=5
MAX_PLAYLIST_PER_USER_HARD=10
PLAYLIST_PAGE_LEN=10

TIMER_LENGTH_MINUTE=11

VOICE_CHANNEL_CAT_NAME_PREFIX="Standard Matches "

#dc_ids
#server
FUNLOCK_SERVER_ID=1510049699695165471

#bot owner
ME=616710497378631709

#bot id(s)
BOT_ID=1322673965633638511

class MUSIC_BOT_IDS():
    M0=1577287820266049720
    M1=1578382255255191623
    M2=1578397146645012512

class BOT_FLAGS():
    HOTBOOT="hotBoot"
    RESTART="restart"
    RESTARTTYPE="restartType"
    LOOKFORUPDATES="lookForUpdates"


WAIT_BEFORE_JOIN_CHECK=3


#can use funlock bot role id
BOT_ROLE=1516075439347470437
MOD_ROLE=1515132970019848212

#in seconds
BOT_INTERACTION_TIMEOUT=60*15

BOT_SERVER_SPEC_NAME={
    #FUNLOCK_SERVER_ID:"FUNLOCK BOT"
    FUNLOCK_SERVER_ID:"Operator Rem"
}
BOT_SECRET_NICKNAMES=["Remling"]

REMLING_NAMES={
    "M0":{
        FUNLOCK_SERVER_ID:"Musical Remling"
    },
    "M1":{
        FUNLOCK_SERVER_ID:"Musician Remling"
    },
    "M2":{
        FUNLOCK_SERVER_ID:"Music Remling"
    }
}


#greets and responses
ACCEPTED_GREETS=["hello","hi","good morning","good evening","good afternoon","hey","hey there","hoi","hoy"  ]
#empty str is intentional
GREET_RESPONSES=["Hello!","Hewwo!","","Hi!","Hiiiii!","Hoi!","Hoy!"]
GREET_SEARCH_LIMIT=10



COLOR_CHOOSER_MESSAGE_ID=1543703073992745011
COLOR_CHOOSER_MESSAGE_CONTENT="React to this message to set your name's color.\n You can only have 1."
COLORED_ROLES={
    "purple":{"id":ROLES.COLORS.PURPLE,"emoji":"🟣"},
    "red":{"id":ROLES.COLORS.RED,"emoji":"🔴"},
    "orange":{"id":ROLES.COLORS.ORANGE,"emoji":"🟠"},
    "yellow":{"id":ROLES.COLORS.YELLOW,"emoji":"🟡"},
    "green":{"id":ROLES.COLORS.GREEN,"emoji":"🟢"},
    "blue":{"id":ROLES.COLORS.BLUE,"emoji":"🔵"},
    "pink":{"id":ROLES.COLORS.PINK,"emoji":"🩷"},
    "black":{"id":ROLES.COLORS.BLACK,"emoji":"⚫"},
    "white":{"id":ROLES.COLORS.WHITE,"emoji":"⚪"}
}

IAM_MESSAGE_ID=1548721180603842654
IAM_MESSAGE_CONTENT=(
    "What do you do?"
    "\nWhat notifications do you want?"
    "\nYou can choose more than 1."
    "\n"
    "\n- If you are usually available to play with (you will be pinged by people looking for players): 🎮"
    "\n- If someone is looking for players and you want to be pinged only if you appear as online: 👻"
    "\n- If you want to get notified if there is a planned custom match happening: 🎭"
    "\n"r"- If you want to get notifications about all server announcements (\*3): 📢"
    "\n"
    "\n- If you made/make mods for Deadlock: ⚙️"
    "\n"
    "\n- If you know programming: ⌨️"
    "\n"r"- If you want to help edit the bot's code (\*)(\*2): 🤖"
    "\n"
    "\n-# (*)We will periodically check this role to grant access to the GitHub repository; until we do use `!source` to get the active link to it."
    "\n-# (*2)Getting this role won't necessarily mean you get access, we may deny your 'application'"
    "\n"r"-# (\*3) By ""\"default\" we use `@everyone` when an important announcement is posted; for less important announcement, we will use this role to ping you."
    )

WHO_AM_I_ROLES={
    "regular_gamer":{
        "id":ROLES.REGULAR,
        "emoji":"🎮"
    },
    "ping_if_online":{
        "id":ROLES.IFONLINE,
        "emoji":"👻"
    },
    "custom_match":{
        "id":ROLES.CUSTOM_MATCH,
        "emoji":"🎭"
    },
    "announcements":{
        "id":ROLES.ANNOUNCEMENTS,
        "emoji":"📢"
    },
    "dl_moder":{
        "id":ROLES.MODER,
        "emoji":"⚙️"
    },
    "programer":{
        "id":ROLES.PROGRAMMER,
        "emoji":"⌨️"
    },
    "bot_coder_wannabe":{
        "id":ROLES.BOT_PROGRAMMER_APLICANT,
        "emoji":"🤖"
    }
}

WARNING_MESSAGE_IN_NAMETAG_CHANNEL=(
    "Warning!!!"
    "\nBefore you add a reaction, check if the @ is online. If not, wait until it is."
    "\nIf you haven't received the roles you wanted, remove and re-add your reactions (when the bot is online)."
    "\n"
    "\n-# The bot may appear online right after it shuts down or crashes. Check the  # channel for shutdown and startup messages."
    "\n-# In the  # channel use the `!ping` or `!status` command to see if the bot really is online."
    )
WARNING_MESSAGE_IN_NAMETAG_CHANNEL_ID=1553357812409704489

class SuggestionForum():
    ACCEPTED_MESSAGE=(
        "Your suggestion was **accepted** and have been **implemented**!"
        "\n"
        "\nIf your suggestion concerns a server channel, it should already be implemented."
        "\nIf your suggestion concerns the bot, work on it will begin soon and will be completed based on its complexity "
        "and will be included in a future update (0.x.y; x is the major update number)."
        "\n"
        "\nThis thread will be closed."
    )
    REJECTED_MESSAGE=(
        "Your suggestion was **rejected**!"
        "\n"
        "\nThe reason should have been explained before this message apeared."
        "\n"
        "\nThis thread will be closed."
    )
    CANT_DO_MESSAGE=(
        "Your suggestion was tagged as \"`Unable to do`\"!"
        "\n"
        "\nThis means that your idea would be implemented if it was possible."
        "\n"
        "\nThe reason should have been explained to you by a moderator."
        "\nIf it wasn't the reason may be one of the following:"
        "\n- It goes against the rules."
        "\n- No method is available to achive what you suggested."
        "\n- The available tools cannot support this functionality."
    )
    MORE_DETAIL_MESSAGE=(
        "Your suggestion was tagged as \"`More details needed`\"!"
        "\n"
        "\nYour idea requires further explanation so that the moderators can evaluate your suggestion."
    )
    LIGHT_REJ_MESSAGE=(
        "Your idea was \"light rejected\"!"
        "\n"
        "\nThis means the fundamental idea is not bad, but the complete idea cannot be implemented "
        "because it goes against the rules or has no purpose"
        "\nand the fundamental idea alone is too insignificant to consider."
        "\n"
        "\nIf you want to know the specific reason please ask."
    )
    class SuggestionTags():
        NEW=1544065933948223558

        REJ=1544065901794426981
        ACC=1544065868537794660
        CANT=1545425498581110846
        
        REJ_LIGHT=1571926188581060809
        MORE_DETAIL_PLS=1571913203028332625


HANDPICKED_SUP_USER_IDS=[
    534796790105505794 #clever
]
USER_CLEVER=534796790105505794

AUTODELETE_TRESHOLD=2.5
AUTODELETE_TIME_SECONDS=60*60*0.16 #~10 minutes
MAX_MODERATABLE_MESSAGE_AGE_HOUR=12
MIN_TIME_BETWEEN_SHH_UPDATE_SECONDS=60*5 #5 minutes


DEGEN_TIMER_RESET_MESSAGES=["reset the timer","reset timer","!reset_the_timer","0 days without degenerate nonsense","0 days without degeneracy","🕰️","⏰","🕐","🕙","🕥","🕚","🕦","🕛","🕧","🕜","🕑","🕝","🕒","🕞","🕓","🕟","🕔","🕠","🕕","🕡","🕖","🕢","🕗","🕣","🕘","🕤","⏱️","⏲️","⌚"]
DEGEN_TIMER_RESET_MESSAGES_HALF=["reset the timer?","reset timer?","!reset_the_timer?","0 days without degenerate nonsense?","0 days without degeneracy?","🕰️?","⏰?","🕐?","🕙?","🕥?","🕚?","🕦?","🕛?","🕧?","🕜?","🕑?","🕝?","🕒?","🕞?","🕓?","🕟?","🕔?","🕠?","🕕?","🕡?","🕖?","🕢?","🕗?","🕣?","🕘?","🕤?","⏱️?","⏲️?","⌚?","🕰️❓","⏰❓","🕐❓","🕙❓","🕥❓","🕚❓","🕦❓","🕛❓","🕧❓","🕜❓","🕑❓","🕝❓","🕒❓","🕞❓","🕓❓","🕟❓","🕔❓","🕠❓","🕕❓","🕡❓","🕖❓","🕢❓","🕗❓","🕣❓","🕘❓","🕤❓","⏱️❓","⏲️❓","⌚❓"]
#,"🕰️ ❓","⏰ ❓","🕐 ❓","🕙 ❓","🕥 ❓","🕚 ❓","🕦 ❓","🕛 ❓","🕧 ❓","🕜 ❓","🕑 ❓","🕝 ❓","🕒 ❓","🕞 ❓","🕓 ❓","🕟 ❓","🕔 ❓","🕠 ❓","🕕 ❓","🕡 ❓","🕖 ❓","🕢 ❓","🕗 ❓","🕣 ❓","🕘 ❓","🕤 ❓","⏱️ ❓","⏲️ ❓","⌚ ❓"
DEGEN_TIMER_ASK_MESSAGES=["the timer","what's the time","!the_timer"]


FUN_POLICE_MESSAGES=["🔨"]




THANKING_MESSAGES=["thank you!","thank you","thanks!","thanks"]


FLOOR_PLAN_MESSAGE=("Here are the channels and what they are used for!\n"
                    "- Reception\n"
                    "  - #0#  This is where you can greet the newcomers.\n"
                    "  - #1#  Here you can find the rules you must follow on this server.\n"
                    "  - #2#  This is where you are right now, and where you can read where to find what.\n"
                    "  - #3#  Choose your name color and roles here, check it out to learn more.\n"
                    "  - #4#  Here you can read about server wide announcements.\n"
                    "- The Hideout\n"
                    "  - #5# Talk about all kind of things.\n"
                    "  - #6# When you want to play with others this is where you put your in-game lobby codes.\n"
                    "  - #7# Share your builds.\n"
                    "  - #8# You seek knowledge or want to share some of yours? You can do it here.\n"
                    "  - #9# You can share your videos, clips, and pictures here. End of game scoreboards are welcome too!\n"
                    "  - #10# Share whatever you made.\n"
                    "  - #11# Suggestions/changes about the server or our bot go here.\n"
                    "- Miss Shelly's Workshop\n"
                    "  - #12# Commands for our dedicated bot and the outputs from those commands. Use `!help` to learn more.\n"
                    "  - #13# Deadlock stat tracker bot and its commands.\n"
                    )

FLOOR_PLAN_MESSAGE_ID=1554149941826551850


RULES_MESSAGE=("1. Good Vibes. Positive coms. No bitching. It's a game, Have **`FUN`**!\n"
                "\n"
                "2. Treat everyone with respect. Absolutely no harassment, witch-hunting, sexism, racism, homophobia or hate speech will be tolerated.\n"
                "\n"
                "3. No spam or self-promotion (server invites, advertisements etc) without permission from a staff member. This includes DM-ing fellow members.\n"
                "\n"
                "4. No age-restricted or obscene content. This includes text, images or links featuring nudity, sex, hard violence or other disturbing graphic content.\n"
                "\n"
                "5. Use the proper channels.\n"
                )
RULES_MESSAGE_ID=1554150097887957173

GHOUL_CATCHER_MESSAGE=("Don't send messages here!\n"
                       "This channel is here to catch compromised/\"hacked\" (and maybe in the future? botted) accounts.\n"
                       "\n"
                       "-# Unnecessary? Probably... Are we limited by text channel numbers or is it bothering anyone? No, so it is here.\n"
                       )
GHOUL_CATCHER_MESSAGE_ID=1585844044506992703

PRIVATE_MESSAGE_CONTENT=(
    "### Hello friend! Welcome to the Funlock server!"
    "\n\tI am the server's dedicated bot!"
    "\n"
    "\n## What you should do:"
    "\n- Please read our rules in #0#!"
    "\n- After that, visit #1# to select a name color for yourself and set when you want to be pinged!"
    "\n-#   We would really **appreciate** it if you **didn't** skip out on this. #f#"
    "\n- Finally check out the #2# to see what your options are."
    "\n"
    "\n# -# Warning:"
    "\n-# - (This is an automated message)"
    "\n-# - If you notice any spelling mistakes or bad formatting please take a screenshot of this message,"
    " send it to the #3# channel with the `BUG Report` tag applied and describe the problem."
    "\n"
    "\n### Thank you for your time and again: Welcome!"
    )


CUSTOM_MATCH_ORGANIZE_MESSAGE=(
    f"<@&{ROLES.CUSTOM_MATCH}> and <@&{ROLES.ANNOUNCEMENTS}>"
    "\nThere will be a custom match at: <t:÷:F>:"
    "\n-# <t:÷:R>"
    f"\nGet the role in <#{CHANNEL_IDS.ROLE_CHANNEL_ID}>"
    "\nReact to this message if you can participate!"
    "\n"
    "\nYou can/should react even if there are more than 12 reactions on this message, as others may decide to leave before or between the matches or we might start a second/third/etc. lobby."
    )

CUSTOM_MATCH_REMINDER_MESSAGE="If you haven't done so check out the custom match we are organising at <t:÷:F>:"
CUSTOM_MATCH_REMINDER_MESSAGE_BORDER=[SPECIALCHARACTERS.EMPTY,"\n","\n","\n","\n","================================","\n"]



class BOT_MESSAGES():
    MAIN={
        "HOT":"Back online! ",
        "COLD":"I'm awake!\nGood morning!\n"
    }
    class MUSIC():
        START={
            "M0":"🎶So wake me up!🎶\n-#\tSubbot version: ",
            "M1":"🎶Here I am!🎶\n-#\tVersion: ",
            "M2":"🎶We like to party🎶\n🎶We like, we like to party!🎶\n-#\tMy subbot version: ",
            #extras
            "M3":"🎶Look out 'cause here I come!🎶\n-#\tMy subbot version: "
        }
        STATUS={
            "M0":"🎶And the feelin' goes on...🎶",
            "M1":"🎶I'm still standing after all this time!🎶",
            "M2":"🎶We live, we love, we lie!🎶"
        }


class LOBBY_CODE_FUN_MESSAGES():
    START="Your lobby code contanins "
    
    REPEATS="# repeating characters."
    ORDER="consecutive numbers in # order."
    WORD="a # letter word: $"
    MIRROR="a mirrored part: #."
    FUNNY_NUM_69="NICE."
    FUNNY_NUM_420="NICE"
    
    END=" How lucky! ÷"


MAX_MONEY_SECURE_AFTER_GAME=500


_CUR_YEAR=date.today().year
_EASTER=easter_western(_CUR_YEAR).strftime(DATE_FORMAT_DATE)
HOLIDAYS={
    "xmas":{
        "MESSAGE":"Merry Christmas @everyone!",
        "DATE":{
            "START":f"{_CUR_YEAR}.12.24 20:00:00",
            "END":f"{_CUR_YEAR}.12.26 23:59:59"
        }
    },
    "new_year":{
        "MESSAGE":f"Happy New Year @everyone!\nGood luck and Have fun in {_CUR_YEAR}!",
        "DATE":{
            "START":f"{_CUR_YEAR}.01.01 00:00:00",
            "END":f"{_CUR_YEAR}.01.01 01:00:00"
        }
    },
    "easter":{
        "MESSAGE":"",
        "DATE":{
            "START":f"{_EASTER} 06:00:00",
            "END":f"{_EASTER} 23:59:59"
        }
    }
}




#BOT_NOT_WORK
"""
# **Note for people looking to use the bot:**
Currently the bot does **NOT** work!
Until this message is removed any message indicating otherwise is because of testing or temporary and limited reenabling on an other device.
Thank you for your patience and understanding!
"""


























