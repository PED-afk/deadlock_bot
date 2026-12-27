



from logPrinter.logPrinter import Logger
from my_constants import IGNORED_LOG_TYPES
logger=Logger(IGNORED_LOG_TYPES)
logger.printLog("log","Importing imports.")
import subprocess
import sys
import time
import os
from datetime import datetime
from zoneinfo import ZoneInfo
import platform
import shutil

from pathlib import Path

from debug import setupFolders, writeLog, clean, readback
from classes.file_paths import BotPaths
from my_constants import SECOND_BASE, BOT_FLAGS

from data_manage import deep_save_json, deep_load_json

import importlib.util
"""spec = importlib.util.spec_from_file_location("second", SECOND_BASE / "second_main.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
print(module.test())"""

logger.printLog("log","Imports done.")


setupFolders()


process=None
shouldrestart=1
fromrestart=0
BASE=Path(__file__).parent
bot_file=BASE / "discord_deadlock_bot.py"


raspberry_update_name="deadlock_bot_update"

flags=deep_load_json(BotPaths.flagsFile)
flags[BOT_FLAGS.RESTART]=1
flags[BOT_FLAGS.RESTARTTYPE]="h"
flags[BOT_FLAGS.LOOKFORUPDATES]=1
flags[BOT_FLAGS.HOTBOOT]=0
deep_save_json(BotPaths.flagsFile,flags)



pauseStart=4
pauseEnd=12

def install_requirements():
    logger.printLog("info","Installing and updating requirements...")
    req_file = BASE / "requirements.txt"
    if req_file.exists():
        result=subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "-r", str(req_file)],capture_output=True,text=True)
        """
        logger.printLog("debug2","\n###########\n")
        logger.printLog("debug2",result.stdout)
        logger.printLog("debug2",result.stderr)
        logger.printLog("debug2","\n###########\n")
        """
    else:
        logger.printLog("warning","requirements file does not exist. This should never happen.")
    logger.printLog("info","Installed requirements!")

def enable_ssh():
    enabled=subprocess.run(["systemctl", "is-enabled", "ssh"],capture_output=True,text=True).stdout.strip()
    active=subprocess.run(["systemctl", "is-active", "ssh"],capture_output=True,text=True).stdout.strip()

    if enabled=="enabled" and active=="active":
        logger.printLog("info", "SSH is already enabled and running.")
        with open(BotPaths.update_check_file, "a") as f:
            f.write("\nSSH was already enabled and running.")
        
        return

    subprocess.run(["sudo", "systemctl", "enable", "--now", "ssh"],check=True)

    result=subprocess.run(["systemctl", "is-active", "ssh"],capture_output=True,text=True)
    result=result.stdout.strip()

    if result=="active":
        with open(BotPaths.update_check_file,"a") as f:
            f.write("\n")
            f.write("SSH was enabled.")
        logger.printLog("info","SSH enabled and started.")
    else:
        with open(BotPaths.update_check_file,"a") as f:
            f.write("\n")
            f.write("SSH could not be enabled.")
        logger.printLog("info","SSH could not be enabled.")

def update():
    # Try git pull first
    if not tryedToPullGit:
        returnLater=False
        try:
            result=subprocess.run(["git", "pull"],cwd=Path(__file__).resolve().parent,capture_output=True, text=True, timeout=30)
            tryedToPullGit=True
            if result.returncode == 0:
                logger.printLog("log",f"Git pull successful: {result.stdout.strip()}")
                with open(BotPaths.update_check_file,"a") as f:
                    f.write("\n")
                    f.write("An update was found and applied from github.")
                returnLater=True
            else:
                logger.printLog("warning",f"Git pull failed: {result.stderr.strip()}")
                with open(BotPaths.update_check_file,"a") as f:
                    f.write("\n")
                    f.write(result.stderr.strip())

        except Exception as e:
            logger.printLog("warning",f"Git pull error: {e}\nTrying USB method.")
            with open(BotPaths.update_check_file,"a") as f:
                f.write("\n")
                f.write(str(e))
        

        #leave this here
        logger.printLog("info","")
        logger.printLog("info","Pulling second")
        logger.printLog("info","")
        try:
            from dotenv import load_dotenv
            load_dotenv()
            result = subprocess.run(["git", "-C", SECOND_BASE,"pull"],cwd=Path(__file__).resolve().parent,capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                logger.printLog("log",f"2nd git pull successful: {result.stdout.strip()}")
                with open(BotPaths.update_check_file,"a") as f:
                    f.write("\n")
                    f.write("An update was found and applied from github. (2)")
            else:
                logger.printLog("warning",f"Git pull failed: {result.stderr.strip()} (2)")
                with open(BotPaths.update_check_file,"a") as f:
                    f.write("\n")
                    f.write(result.stderr.strip())

        except Exception as e:
            logger.printLog("warning",f"Git pull error: {e} (2)")
            with open(BotPaths.update_check_file,"a") as f:
                f.write("\n")
                f.write(str(e))
        logger.printLog("info","")
        logger.printLog("info","Pulling second done")
        logger.printLog("info","")
    
    if returnLater:
        return
    
    # Fall back to USB stick if git pull didn't work
    def copy_contents(scr,dest):
        for item in scr.iterdir():
            target=dest / item.name
            if item.is_dir():
                if target.exists():
                    shutil.rmtree(target)
                shutil.copytree(item,target)
            else:
                shutil.copy2(item,target)
    def find_update_folder():
        paths=[
            Path("/media"),
            Path("/mnt"),
            Path("/run/media"),
        ]
        for base_path in paths:
            if not base_path.exists():
                continue
            for root, dirs, files in os.walk(base_path):
                if raspberry_update_name in dirs:
                    return Path(root) / raspberry_update_name
        return None
    path=find_update_folder()
    if path:
        try:
            copy_contents(path,Path(__file__).resolve().parent)
            with open(BotPaths.update_check_file,"a") as f:
                f.write("\n")
                f.write("An update was found and applied from USB.")
        except Exception as e:
            logger.printLog("error",f"Update error {e}")


sleepPrintCount=0

#this is so the bot remains functional even if it can't update
tryedToPullGit=False
while True:
    logger.printLog("log","Started starter.py")
    if process is None or process.poll() is not None:
        with open(BotPaths.pause_file,"r") as f:
            pauseStart=int(f.readline().strip())
            pauseEnd=int(f.readline().strip())
        flags=deep_load_json(BotPaths.flagsFile)
        shouldrestart=flags[BOT_FLAGS.RESTART]
        shouldrestartType=flags[BOT_FLAGS.RESTARTTYPE]
        if shouldrestart==2 and pauseStart<=datetime.now(ZoneInfo("Europe/Berlin")).hour<=pauseEnd:
            dots="."*(sleepPrintCount%3+1)
            logger.printLog("log",f"Sleeping{dots}",end="\r")
            time.sleep(1*60) #1 minute
        else:
            try:
                lindistr=platform.freedesktop_os_release()
            except:
                lindistr=None
            
            if shouldrestart:
                flags=deep_load_json(BotPaths.flagsFile)
                flags[BOT_FLAGS.HOTBOOT]=fromrestart
                deep_save_json(BotPaths.flagsFile,flags)

                if lindistr==None:
                    #runs on windows
                    logger.printLog("info","Running on windows")
                    process=subprocess.Popen([sys.executable, bot_file],stderr=subprocess.PIPE,text=True)
                else:
                    #runs on linux
                    logger.printLog("info","Running on Linux")
                    tryUpdate=deep_load_json(BotPaths.flagsFile)[BOT_FLAGS.LOOKFORUPDATES]

                    if tryUpdate==1:
                        update()
                    install_requirements()

                    #start ssh so can acces from other machines to fix errors
                    enable_ssh()
                    
                    logger.printLog("info","")
                    logger.printLog("info","Starting bot...")
                    logger.printLog("info","")
                    process=subprocess.Popen([sys.executable, bot_file],stderr=subprocess.PIPE,text=True)


                stdout, stderr = process.communicate()
                logger.printLog("debug","It's me.")
                logger.printLog("debug","stdout: ")
                logger.printLog("debug",stdout)
                logger.printLog("debug","stderr: ")
                logger.printLog("debug",stderr)
                print(stderr)
                if process.returncode != 0:
                    logger.printLog("starter","Bot crashed!")
                    writeLog(logType="error",content=stderr,fileName="crash",addNumber=False,addDate=True,writeType="w",fromFile="starter.py",special=True)
                    logger.printLog("warning","Bot crashed!")

                fromrestart=1
                exit()
            else:
                if lindistr==None:
                    exit()
                else:
                    if shouldrestartType=="h":
                        subprocess.run(["sudo","shutdown","-h","now"])
                    elif shouldrestartType=="r":
                        subprocess.run(["sudo", "shutdown", "-r", "now"])


    time.sleep(1)



