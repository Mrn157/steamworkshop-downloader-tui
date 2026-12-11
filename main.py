# For running terminal commands
import subprocess
import shutil
from pathlib import Path

print("=== Steam Workshop Downloader ===")

# Loop program
while True:
    # Ask for these for these two: appID = game, workshopID = mod

    game = input("Choose one PZ/BO3/Custom: ")
    if game == "PZ":
        print("You have chosen Project Zomboid.")
        # AppID of the game
        appid = 108600
        directory = input("Enter the path to the Zomboid folder location: ")
        workshopid = input("Enter Workshop ID: ")
    elif game == "BO3":
        print("You have chosen Call of Duty: Black Ops 3.")
        # AppID of the game
        appid = 311210
        directory = input("Enter the path to the BO3 folder location: ")
        workshopid = input("Enter Workshop ID: ")
    else:
        print("Custom has been chosen.")
        appid = input("Enter AppID: ")
        workshopid = input("Enter Workshop ID: ")
        directory = input("Download Location: ")

    # REMEMBER: Path(directory) turns it into a folder object, expanduser() turns the path into the whole path.
    # E.G ~/Zomboid would be /home/mrn1/Zomboid without it, steam will think ~/Downloads are two folders: "~" and "Downloads"
    game_directory = Path(directory).expanduser() # EX: /home/mrn1/Zomboid
    # This is a temporary folder, where steamcmd downloads things to.
    staging_directory = game_directory / ".steamcmdtmp"


    # Python executes this command
    subprocess.run(["steamcmd", "+force_install_dir", str(staging_directory), "+login", "anonymous", "+workshop_download_item", str(appid), str(workshopid), "+quit"])

    mod_directory = staging_directory / "steamapps" / "workshop" / "content" / str(appid) / str(workshopid) / "mods"

    for folder in mod_directory.iterdir():
        if folder.is_dir():
            mod_destination = game_directory / "mods" / folder.name # EX: /home/mrn1/Zomboid/mods/CommonSense
            mod_subdirectory = mod_directory / folder.name # I can also just use the folder variable
            shutil.move(mod_subdirectory, mod_destination)

# Remove temporary folder
shutil.rmtree(staging_directory)
