# For running terminal commands
import subprocess

print("=== Steam Workshop Downloader TUI ===")
appid = input("Enter App ID: ")
workshopid = input("Enter Workshop ID: ")

subprocess.run(["steamcmd", "+login", "anonymous", "workshop_download_item", appid, workshopid, "+quit"])
