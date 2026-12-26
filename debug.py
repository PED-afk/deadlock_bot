


import datetime
import os
#import traceback
from pathlib import Path
import shutil
from discord.ext import commands
import inspect
import discord

from my_constants import BASE
from my_constants import CHANNEL_IDS
from my_constants import IGNORED__LOG_TYPES
from classes.dc_colors import Colors
from classes.file_paths import BotPaths


def setupFolders():
    """
    This automatically gets called on startup.\nDO NOT CALL AGAIN!
    """
    ROOT_PATH=BASE
    folder=ROOT_PATH / "debug"
    folder.mkdir(parents=True, exist_ok=True)
    folder=ROOT_PATH / "debug" / "crash_reports"
    folder.mkdir(parents=True, exist_ok=True)
    folder=ROOT_PATH / "debug" / "logs"
    folder.mkdir(parents=True, exist_ok=True)
    folder=ROOT_PATH / "debug" / "logs" / "log_errors"
    folder.mkdir(parents=True, exist_ok=True)

def writeLog(logType:str, content:any, fileName:str, addNumber:bool=True, addDate:bool=True, writeType:str="w", fromFile:str="UNKNOWN", fromFunc:str="UNKNOWN", special:bool=False):
    """
        logType: "crash"/"error", "log" ("log_e" is not for you)\n
        content: what to write into the file (may be anything, if not supported: will be)\n
        fileName: the name of the file !!!Without the extention!!!\n
        addNumber: add 0,1,2,3,.. to end of file (can only write; can't append) (can only add number or date)\n
        addDate: add date and time at end of file (can only add number or date)\n
        writeType: "w", "a"\n
        fromFile: please include file name where this log originates from, for easier trace\n
        fromFunc: please include function name where this log originates from, for easier trace\n
    """
    if not special:
        return
    if content==None:
        return
    ROOT_PATH=os.path.dirname(os.path.abspath(__file__))
    folderPath=Path(ROOT_PATH)
    fileExtention="txt"
    if logType=="crash" or logType=="error":
        folderPath=folderPath / "debug" / "crash_reports"
        fileExtention="txt"
    elif logType=="log":
        folderPath=folderPath / "debug" / "logs"
        fileExtention="log"
    elif logType=="log_e":
        folderPath=folderPath / "debug" / "logs" / "log_errors"
        fileExtention="log"
    else:
        writeLog("log_e",f"Log with unknown logType from: {fromFile}; {fromFunc}\nWith logType: {logType}","LogError",True,False,"w","debug.py","writeLog")
        return


    if addNumber:
        folder=Path(folderPath)
        folder.mkdir(exist_ok=True)
        i=0
        while True:
            filename=f"{fileName}{i}.{fileExtention}"
            filepath=folder / filename
            if not filepath.exists():
                if isinstance(content,list):
                    filepath.write_text("From file: "+fromFile+"; From function: "+fromFunc+"\t->\t"+"\n".join(str(i) for i in content))
                else:
                    filepath.write_text("From file: "+fromFile+"; From function: "+fromFunc+"\t->\t"+content)
                break
            i += 1
        return
    if addDate:
        printLog("debug","Writing log file...")
        fullPath=folderPath / (fileName+str(datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S"))+"."+fileExtention)
        with open(fullPath,writeType) as f:
            f.write(fromFile)
            f.write("; ")
            f.write(fromFunc)
            f.write("\n\n")
            f.write(content)
        printLog("debug","Done")
        return
    
    fullPath=folderPath / (fileName+"."+fileExtention)
    with open(fullPath,writeType) as f:
        f.write(fromFile)
        f.write("; ")
        f.write(fromFunc)
        f.write("\n\n")
        f.write(content)
    return

def getPrintColor(logType:str)->str:
    logType=logType.removeprefix("sub_")
    if logType in ["error","sub_error"]:
        return Colors.RED+Colors.NEGATIVE
    elif logType in ["warning","sub_warning"]:
        return Colors.LIGHT_RED+Colors.FAINT
    elif logType in ["warn_low"]:
        return Colors.ORANGE+Colors.FAINT
    elif logType in ["debug","sub_debug"]:
        return Colors.YELLOW
    elif logType=="debug2":
        return Colors.YELLOW+Colors.FAINT
    elif logType in ["log"]:
        return Colors.CYAN
    elif logType=="log2":
        return Colors.CYAN+Colors.FAINT
    elif logType in ["input"]:
        return Colors.PURPLE
    elif logType in ["info","sub_info"]:
        return Colors.BLUE
    elif logType in ["info_ext"]:
        return Colors.BLACK_ON_BLACK
    return ""

def printLog(logType:str, content:any, colorAll:bool=False, depth:int=1, end:str="\n"):
    """
    """
    from own_utils import formatedCurTime #this here to avoid circle import
    if not content:
        return
    if logType not in IGNORED__LOG_TYPES:
        return
    extra=getPrintColor(logType)
    extra+=Colors.BOLD
    fromFunction=""
    frame=inspect.currentframe()
    if depth!=0:
        for i in range(abs(depth)):
            try:
                frame=frame.f_back
                fromFunction+=("<-" if i!=0 else "")+frame.f_code.co_name
            except Exception as e:
                break
        if depth>0:
            fromFunction="->".join(reversed((fromFunction.split("<-"))))
    else:
        i=0
        while True:
            try:
                frame=frame.f_back
                fromFunction+=("<-" if i!=0 else "")+frame.f_code.co_name
                i+=1
            except Exception as e:
                break
    newLines=""
    while content[0]=="\n":
        newLines+="\n"
        content=content.removeprefix("\n")
    if newLines!="":
        print(newLines)
    print(Colors.CLEAR+Colors.DARK_GRAY+formatedCurTime()+" "+extra+f"[{logType.upper()}]"+f"\t[{fromFunction.upper()}]"+(Colors.END if not colorAll else "")+f"  {content}"+(Colors.END if colorAll else ""),flush=True,end=end)




async def printLogToDc(bot:commands.Bot,logType:str, content:str, file:str=None,fileName:str=None):
    """
    """
    from own_utils import colorTextForDc
    
    extra=getPrintColor(logType)
    
    fromFunction = inspect.currentframe().f_back.f_code.co_name
    
    channel=bot.get_channel(CHANNEL_IDS.BOT_DEBUG_CHANNEL)
    if channel is None:
        channel=await bot.fetch_channel(CHANNEL_IDS.BOT_DEBUG_CHANNEL)
    
    if file!=None:
        try:
            sendFile=discord.File(file)
            oldFileName=sendFile.filename
            oldFileExtention=oldFileName.split(".")[-1]
            if fileName!=None:
                sendFile.filename=fileName+"."+oldFileExtention
            await channel.send("```ansi\n"+colorTextForDc(f"[{logType.upper()}]",extra,False)+colorTextForDc(f" [{fromFunction.upper()}]",Colors.BLUE,False)+f"  {content}"+"\n```",file=sendFile)
        except Exception as e:
            printLog("error",e)
            await printLogToDc(bot,"error",e)
    else:
        await channel.send("```ansi\n"+colorTextForDc(f"[{logType.upper()}]",extra,False)+colorTextForDc(f" [{fromFunction.upper()}]",Colors.BLUE,False)+f"  {content}"+"\n```")

def readback(what:str="all",deleteAfter:bool=False)->str:
    """

    gives back a str of all the file contents in the specified debug folder(s)
    <what>:
    all: errors, logs and loging errors
    error
    log
    log_error
    """

    if what not in ["all","error","log","log_error"]:
        return f"Bad argument: {what}"

    all_contents=""
    ROOT_PATH=os.path.dirname(os.path.abspath(__file__))
    
    if what in ["all","error"]:
        all_contents+="------------\nErrors/crashes:\n"
        for file in sorted(Path(ROOT_PATH+"\\debug\\crash_reports").glob("*.txt")):
            all_contents+=f"{file.name}\n"+file.read_text(encoding="utf-8")+"\n\n"

    if what in ["all","log"]:
        all_contents+="------------\nLogs/Debug:\n"
        for file in sorted(Path(ROOT_PATH+"\\debug\\logs").glob("*.txt")):
            all_contents+=f"{file.name}\n"+file.read_text(encoding="utf-8")+"\n\n"

    if what in ["all","log"]:
        all_contents+="------------\nErrors during logging:\n"
        for file in sorted(Path(ROOT_PATH+"\\debug\\logs\\log_errors").glob("*.txt")):
            all_contents+=f"{file.name}\n"+file.read_text(encoding="utf-8")+"\n\n"
    
    if deleteAfter:
        clean(what)
    
    return all_contents

def clean(what:str="all"):
    """

    cleans out the specified folder in the debug folder\n
    <what>:\n
    all: errors, logs and loging errors\n
    error\n
    log\n
    log_error\n
    """
    ROOT_PATH=os.path.dirname(os.path.abspath(__file__))

    if what=="all":
        folder_path=Path(ROOT_PATH+"\\debug")
        if folder_path.exists():
            shutil.rmtree(folder_path)
        return
    
    if what=="error":
        folder_path=Path(ROOT_PATH+"\\debug\\crash_reports")
        if folder_path.exists():
            shutil.rmtree(folder_path)
    elif what=="log":
        folder_path=Path(ROOT_PATH+"\\debug\\logs")
        if folder_path.exists():
            shutil.rmtree(folder_path)
    elif what=="log_error":
        folder_path=Path(ROOT_PATH+"\\debug\\logs\\log_errors")
        if folder_path.exists():
            shutil.rmtree(folder_path)

setupFolders()
