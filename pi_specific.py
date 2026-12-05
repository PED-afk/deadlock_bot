
import os
import time
import psutil


def getTemp():
    return "CPU tempriture: "+str(os.popen('vcgencmd measure_temp').readline())

def usedSpace():
    disk=psutil.disk_usage("/")
    disk_usage=disk.percent
    disk_used=disk.used / (1024 ** 3)
    disk_total=disk.total / (1024 ** 3)
    return f"Disk Usage: {disk_usage:.1f}% ({disk_used:.2f} GB / {disk_total:.2f} GB)"

def ramUse():
    ram=psutil.virtual_memory()
    ram_usage=ram.percent
    ram_used=ram.used / (1024 ** 3)
    ram_total=ram.total / (1024 ** 3)
    return f"RAM Usage: {ram_usage:.1f}% ({ram_used:.2f} GB / {ram_total:.2f} GB)"

def cpuUptime():
    a=str(os.popen('uptime').readline())
    return "CPU uptime: "+a

def cpuUsage():
    cpu_usage=psutil.cpu_percent(interval=1)
    return f"CPU usage: {cpu_usage}%"

def getAll():
    data=[getTemp(),cpuUsage(),cpuUptime(),ramUse(),usedSpace()]
    return "\n".join(data)


