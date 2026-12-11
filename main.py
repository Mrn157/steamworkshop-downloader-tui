# For running terminal commands
import subprocess

print("=== Steam Workshop Downloader TUI ===")


# Loop program
while True:
    # Ask for these for these two, they are determine what you download, appID = game, workshopID = mod
    appid = input("Enter App ID: ")
    workshopid = input("Enter Workshop ID: ")

    # This does the steacmd commands so you do not have to keep going
    subprocess.run(["steamcmd", "+login", "anonymous", "+workshop_download_item", appid, workshopid, "+quit"])
