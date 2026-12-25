import subprocess
import sys
import time
import os
from datetime import datetime
from zoneinfo import ZoneInfo
import platform
import shutil

from pathlib import Path

from debug import setupFolders, writeLog, printLog, clean, readback
from classes.file_paths import BotPaths
from deadlock_bot.my_constants import SECOND_BASE, BOT_FLAGS

from data_manage import deep_save_json, deep_load_json

import importlib.util
"""spec = importlib.util.spec_from_file_location("second", SECOND_BASE / "second_main.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
print(module.test())"""

setupFolders()


process=None
shouldrestart=1
fromrestart=0
BASE=Path(__file__).parent
bot_file=BASE / "discord_deadlock_bot.py"


raspberry_update_name="deadlock_bot_update"
"""
with open(BotPaths.restart_file,"w") as f:
    f.write("1")

with open(BotPaths.lookForUpdates,"w") as f:
    f.write("1")

with open(BotPaths.update_check_file,"w") as f:
    f.write("")
"""

flags=deep_load_json(BotPaths.flagsFile)
flags[BOT_FLAGS.RESTART]=1
flags[BOT_FLAGS.RESTARTTYPE]="h"
flags[BOT_FLAGS.LOOKFORUPDATES]=1
#flags[BOT_FLAGS.UPDATECHECK]=""
deep_save_json(BotPaths.flagsFile,flags)



pauseStart=4
pauseEnd=12

def install_requirements():
    printLog("info","Installing and updating requirements...")
    req_file = BASE / "requirements.txt"
    if req_file.exists():
        result=subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "-r", str(req_file)],capture_output=True,text=True)
        """
        printLog("debug2","\n###########\n")
        printLog("debug2",result.stdout)
        printLog("debug2",result.stderr)
        printLog("debug2","\n###########\n")
        """
    else:
        printLog("warning","requirements file does not exist. This should never happen.")
    printLog("info","Installed requirements!")

def enable_ssh():
    enabled=subprocess.run(["systemctl", "is-enabled", "ssh"],capture_output=True,text=True).stdout.strip()
    active=subprocess.run(["systemctl", "is-active", "ssh"],capture_output=True,text=True).stdout.strip()

    if enabled=="enabled" and active=="active":
        printLog("info", "SSH is already enabled and running.")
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
        printLog("info","SSH enabled and started.")
    else:
        with open(BotPaths.update_check_file,"a") as f:
            f.write("\n")
            f.write("SSH could not be enabled.")
        printLog("info","SSH could not be enabled.")

def update():
    # Try git pull first
    returnLater=False
    try:
        result = subprocess.run(["git", "pull"],cwd=Path(__file__).resolve().parent,capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            printLog("log",f"Git pull successful: {result.stdout.strip()}")
            with open(BotPaths.update_check_file,"a") as f:
                f.write("\n")
                f.write("An update was found and applied from github.")
            returnLater=True
        else:
            printLog("warning",f"Git pull failed: {result.stderr.strip()}")
            with open(BotPaths.update_check_file,"a") as f:
                f.write("\n")
                f.write(result.stderr.strip())

    except Exception as e:
        printLog("warning",f"Git pull error: {e}\nTrying USB method.")
        with open(BotPaths.update_check_file,"a") as f:
            f.write("\n")
            f.write(str(e))

    #leave this here
    printLog("info","")
    printLog("info","Pulling second")
    printLog("info","")
    try:
        from dotenv import load_dotenv
        load_dotenv()
        result = subprocess.run(["git", "-C", SECOND_BASE,"pull"],cwd=Path(__file__).resolve().parent,capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            printLog("log",f"2nd git pull successful: {result.stdout.strip()}")
            with open(BotPaths.update_check_file,"a") as f:
                f.write("\n")
                f.write("An update was found and applied from github. (2)")
        else:
            printLog("warning",f"Git pull failed: {result.stderr.strip()} (2)")
            with open(BotPaths.update_check_file,"a") as f:
                f.write("\n")
                f.write(result.stderr.strip())

    except Exception as e:
        printLog("warning",f"Git pull error: {e} (2)")
        with open(BotPaths.update_check_file,"a") as f:
            f.write("\n")
            f.write(str(e))
    printLog("info","")
    printLog("info","Pulling second done")
    printLog("info","")
    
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
            printLog("error",f"Update error {e}")

while True:
    if process is None or process.poll() is not None:
        with open(BotPaths.pause_file,"r") as f:
            pauseStart=int(f.readline().strip())
            pauseEnd=int(f.readline().strip())
        #with open(BotPaths.restart_file,"r") as f:
            #shouldrestart=int(f.readline().strip())
            #shouldrestartType=f.readline().strip()
        flags=deep_load_json(BotPaths.flagsFile)
        shouldrestart=flags[BOT_FLAGS.RESTART]
        shouldrestartType=flags[BOT_FLAGS.RESTARTTYPE]
        if shouldrestart==2 and pauseStart<=datetime.now(ZoneInfo("Europe/Berlin")).hour<=pauseEnd:
            time.sleep(1*60) #1 minute
        else:
            try:
                lindistr=platform.freedesktop_os_release()
            except:
                lindistr=None
            
            if shouldrestart:
                #with open(BotPaths.hotboot_file,"w") as f:
                    #f.write(str(fromrestart))
                flags=deep_load_json(BotPaths.flagsFile)
                flags[BOT_FLAGS.HOTBOOT]=fromrestart
                deep_save_json(BotPaths.flagsFile,flags)

                if lindistr==None:
                    #runs on windows
                    process = subprocess.Popen([sys.executable, bot_file],stderr=subprocess.PIPE,text=True)
                else:
                    #runs on linux
                    printLog("info","Running on Linux")
                    #with open(BotPaths.lookForUpdates,"r") as f:
                        #tryUpdate=int(f.readline().strip())
                    tryUpdate=deep_load_json(BotPaths.flagsFile)[BOT_FLAGS.LOOKFORUPDATES]

                    if tryUpdate==1:
                        update()
                    install_requirements()

                    #start ssh so can acces from other machines to fix errors
                    enable_ssh()
                    
                    printLog("info","")
                    printLog("info","Starting bot...")
                    printLog("info","")
                    process=subprocess.Popen([sys.executable, bot_file],stderr=subprocess.PIPE,text=True)


                stdout, stderr = process.communicate()
                printLog("debug",stdout)
                printLog("debug",stderr)
                if process.returncode != 0:
                    printLog("starter","Bot crashed!")
                    printLog("error",stderr) #Python traceback
                    writeLog("error",stderr,"crash",False,True,"w","starter.py")

                fromrestart=1
            else:
                if lindistr==None:
                    exit()
                else:
                    if shouldrestartType=="h":
                        subprocess.run(["sudo","shutdown","-h","now"])
                    elif shouldrestartType=="r":
                        subprocess.run(["sudo", "shutdown", "-r", "now"])


    time.sleep(1)



