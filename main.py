# For running terminal commands
import subprocess

print("=== Steam Workshop Downloader ===")

# Loop program
while True:
    # Ask for these for these two, they are determine what you download, appID = game, workshopID = mod

    game = input("Choose one PZ/BO3/Custom: ")

    if game == "PZ":
        print("You have chosen Project Zomboid.")
        # AppID of the game
        appid = 108600
        directory = input("Enter your full path to the Zomboid folder location: ")
        workshopid = input("Enter Workshop ID: ")
    elif game == "BO3":
        print("You have chosen Call of Duty: Black Ops 3.")
        # AppID of the game
        appid = 311210
        directory = input("Enter your full path to the BO3 folder location: ")
        workshopid = input("Enter Workshop ID: ")
    else:
        print("Custom has been chosen.")
        appid = input("Enter AppID: ")
        workshopid = input("Enter Workshop ID: ")
        directory = input("Download Location: ")


    # This does the steacmd commands so you do not have to keep going
    subprocess.run(["steamcmd", "+force_install_dir", directory, "+login", "anonymous", "+workshop_download_item", str(appid), str(workshopid), "+quit"])
