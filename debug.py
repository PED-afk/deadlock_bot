


import datetime
import os
from pathlib import Path
import shutil
from discord.ext import commands
import inspect
import discord

from my_constants import BASE, IGNORED_LOG_TYPES
from my_constants import CHANNEL_IDS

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

class _Colors:
    """ ANSI color codes """
    BLACK="\033[0;30m"
    RED="\033[0;31m"
    GREEN="\033[0;32m"
    BROWN="\033[0;33m"
    BLUE="\033[0;34m"
    PURPLE="\033[0;35m"
    CYAN="\033[0;36m"
    LIGHT_GRAY="\033[0;37m"
    DARK_GRAY="\033[1;30m"
    LIGHT_RED="\033[1;31m"
    LIGHT_GREEN="\033[1;32m"
    YELLOW="\033[1;33m"
    LIGHT_BLUE="\033[1;34m"
    LIGHT_PURPLE="\033[1;35m"
    LIGHT_CYAN="\033[1;36m"
    LIGHT_WHITE="\033[1;37m"

    BOLD="\033[1m"
    FAINT="\033[2m"
    ITALIC="\033[3m"
    UNDERLINE="\033[4m"
    BLINK="\033[5m"
    NEGATIVE="\033[7m"
    CROSSED="\033[9m"

    END="\033[0m"

    #own finds
    CLEAR="\033[K"
    BLACK_ON_BLACK="\033[30;40m"
    BLACK_ON_BLACK="\033[38;2;0;0;0;48;2;0;0;0m"
    #these dont work in dc formating
    ORANGE="\033[38;2;255;165;0m"
    ORANGE="\033[38;5;208m"

def _getPrintColor(logType:str)->str:
    if logType in ["error"]:
        return _Colors.RED+_Colors.NEGATIVE
    elif logType in ["warning"]:
        return _Colors.LIGHT_RED+_Colors.FAINT
    elif logType in ["warn_low"]:
        return _Colors.ORANGE+_Colors.FAINT
    elif logType in ["debug"]:
        return _Colors.YELLOW
    elif logType in ["debug2"]:
        return _Colors.YELLOW+_Colors.FAINT
    elif logType in ["log"]:
        return _Colors.CYAN
    elif logType in ["log2"]:
        return _Colors.CYAN+_Colors.FAINT
    elif logType in ["input"]:
        return _Colors.PURPLE
    elif logType in ["info"]:
        return _Colors.BLUE
    elif logType in ["info_ext"]:
        return _Colors.BLACK_ON_BLACK
    return ""

async def printLogToDc(bot:commands.Bot,logType:str, content:str, file:str=None,fileName:str=None):
    """
    """
    from own_utils import colorTextForDc, sendToChannel
    extra=_getPrintColor(logType)
    fromFunction = inspect.currentframe().f_back.f_code.co_name
    
    sendFile=None
    if file!=None:
        try:
            sendFile=discord.File(file)
            oldFileName=sendFile.filename
            oldFileExtention=oldFileName.split(".")[-1]
            if fileName!=None:
                sendFile.filename=fileName+"."+oldFileExtention
            await sendToChannel(bot,CHANNEL_IDS.BOT_DEBUG_CHANNEL_ID,"```ansi\n"+colorTextForDc(f"[{logType.upper()}]",extra,False)+colorTextForDc(f" [{fromFunction.upper()}]",_Colors.BLUE,False)+f"  {content}"+"\n```",sendFile)
        except Exception as e:
            printLog("error",e)
            await printLogToDc(bot,"error",e)
    else:
        await sendToChannel(bot,CHANNEL_IDS.BOT_DEBUG_CHANNEL_ID,"```ansi\n"+colorTextForDc(f"[{logType.upper()}]",extra,False)+colorTextForDc(f" [{fromFunction.upper()}]",_Colors.BLUE,False)+f"  {content}"+"\n```",sendFile)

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




def printLog(logType:str, content:any, colorAll:bool=False, depth:int=1, end:str="\n"):
    """
    """
    from own_utils import formatedCurTime
    if not content:
        return
    if logType in IGNORED_LOG_TYPES:
        return
    content=str(content)
    extra=_getPrintColor(logType)
    extra+=_Colors.BOLD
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
    newLines=content[:len(content)-len(content.lstrip("\n"))]
    content=content.lstrip("\n")
    if newLines!="":
        print(newLines)
    print(_Colors.CLEAR+_Colors.DARK_GRAY+formatedCurTime()+" "+extra+f"[{logType.upper()}]"+f"\t[{fromFunction.upper()}]"+(_Colors.END if not colorAll else "")+f"  {content}"+(_Colors.END if colorAll else ""),flush=True,end=end)
    print(_Colors.DARK_GRAY+formatedCurTime()+" "+extra+f"[{logType.upper()}]"+f"\t[{fromFunction.upper()}]"+(_Colors.END if not colorAll else "")+f"  {content}"+(_Colors.END if colorAll else ""),flush=True,end=end)











setupFolders()
