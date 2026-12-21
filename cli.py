# For running terminal commands
import subprocess
import shutil
from pathlib import Path

def run_cli():
    print("=== Steam Workshop Downloader ===")

    # This is a temporary folder, where steamcmd downloads things to.
    staging_directory = Path("~/.cache").expanduser() / ".steamcmdtmp"

    # Loop program
    while True:
        # Ask for these for these two: appID = game, workshopID = mod
        print("What do you want to do?")
        print("1: Project Zomboid")
        print("2: Call of Duty: Black Ops 3")
        print("3: Other")
        print("4: Quit")
        game = input("Choose one 1/2/3/4: ")
        if game == "1":
            print("You have chosen Project Zomboid.")
            # AppID of the game
            appid = 108600
            directory = input("Enter the path to the Zomboid folder location: ")
            workshopid = input("Enter Workshop ID: ")
        elif game == "2":
            print("You have chosen Call of Duty: Black Ops 3.")
            # AppID of the game
            appid = 311210
            directory = input("Enter the path to the BO3 folder location: ")
            workshopid = input("Enter Workshop ID: ")
        elif game == "3":
            print("Custom has been chosen.")
            appid = input("Enter AppID: ")
            workshopid = input("Enter Workshop ID: ")
            directory = input("Download Location: ")
        else:
            print("Exiting...")
            break

        # REMEMBER: Path(directory) turns it into a smart object, expanduser() turns a path that uses ~ into the whole path.
        # E.G ~/Zomboid would be /home/mrn1/Zomboid without it, steam will think ~/Downloads are two folders: "~" and "Downloads"
        game_directory = Path(directory).expanduser() # EX: /home/mrn1/Zomboid


        # Python executes this command
        subprocess.run(["steamcmd", "+force_install_dir", str(staging_directory), "+login", "anonymous", "+workshop_download_item", str(appid), str(workshopid), "+quit"])

        mod_directory = staging_directory / "steamapps" / "workshop" / "content" / str(appid) / str(workshopid) / "mods"

        # Remember: Iterdir creates smart objects of all top level files and subdirectories
        for folder in mod_directory.iterdir():
            # Remember: is_dir() is used to check whether a given path actually points to a directory
            if folder.is_dir():
                mod_destination = game_directory / "mods" / folder.name # EX: /home/mrn1/Zomboid/mods/CommonSense
                mod_subdirectory = mod_directory / folder.name # I can also just use the folder variable
                shutil.move(mod_subdirectory, mod_destination)

    # Remember: this is like is_dir() but instead of just a directory it can be either a directory or a file
    if staging_directory.exists():
        # Remove temporary folder
        shutil.rmtree(staging_directory)

if __name__ == "__main__":
    run_cli()
