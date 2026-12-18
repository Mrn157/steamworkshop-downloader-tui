import subprocess
import shutil
import json
import urllib.request
import urllib.parse
from pathlib import Path
from textual import work
from textual.screen import ModalScreen
from textual.binding import Binding
from textual.app import App
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, Footer, Header, Static, Input, DataTable

# This is a temporary folder, where steamcmd downloads things to.
staging_directory = Path("~/.cache").expanduser() / ".steamcmdtmp"
Path("~/.config/steamworkshop-downloader-tui").expanduser().mkdir(parents=True, exist_ok=True)
config_dir = Path("~/.config/steamworkshop-downloader-tui").expanduser()
if (config_dir / "config").exists():
    # Default game_dir
    game_dir = Path((config_dir / "config").read_text()).expanduser()
else:
    game_dir = config_dir
if (game_dir / "mods").is_dir():
    mods_dir = Path(game_dir / "mods").expanduser()
else:
    Path(game_dir / "mods").mkdir()
    mods_dir = game_dir / "mods"


class DirectoryDialog(ModalScreen):
    def compose(self):
        yield Vertical(
            Static("Enter the game directory (NOT the mod directory and the directory must have a directory called 'mods'):"),
            Horizontal(
                Input(placeholder="E.g ~/Zomboid/mods or /home/mrn1/Zomboid/mods", id="input_dir"),
                Button("Cancel", id="dir_cancel_button"),
                Button("Save", id="dir_save_button"),
                Button("Use Default", id="dir_default_button"),
                id="dialog"
            ),
        )

    def on_button_pressed(self, event: Button.Pressed):
        if event.button.id == "dir_cancel_button":
            self.dismiss()
        elif event.button.id == "dir_save_button":
            new_dir = Path(self.query_one("#input_dir").value.strip()).expanduser()
            if new_dir == Path(".").expanduser():
                self.notify("Please enter a folder.", severity="error")
            elif new_dir.is_dir():
                Path(config_dir, "config").write_text(str(new_dir)) # write the new_dir to config file
                self.dismiss(new_dir)
            else:
                self.notify("Invalid folder. Did you enter it correctly?", severity="error")
        elif event.button.id == "dir_default_button":
            new_dir = Path("~/.config/steamworkshop-downloader-tui/").expanduser()
            Path(config_dir, "config").write_text(str(new_dir))
            self.dismiss(new_dir)

# INCOMPLETE
class InstallFromListDialog(ModalScreen):
    def compose(self):
        yield Vertical(
            Static("Enter the list:"),
            Horizontal(
                Input(placeholder="E.g ~/Downloads/servermods.txt", id="input_dir"),
                Button("Cancel", id="dir_cancel_button"),
                Button("Save", id="dir_download_button"),
                id="dialog"
            ),
        )

    def on_button_pressed(self, event: Button.Pressed):
        if event.button.id == "dir_cancel_button":
            self.dismiss()
        elif event.button.id == "dir_download_button":

            new_dir = Path(self.query_one("#input_dir").value.strip()).expanduser()
            if new_dir == Path(".").expanduser():
                self.notify("Please enter a file list.", severity="error")
            elif new_dir.is_dir():
                Path(config_dir, "config").write_text(str(new_dir)) # write the new_dir to config file
                self.dismiss(new_dir)
            else:
                self.notify("Invalid file. Did you enter it correctly?", severity="error")

##############
# FUNCTION/S #
##############

# API STUFF
api_url = "https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/"

def get_app_id(workshopID): # workshopID is a placeholder variable which then get moved o/n data =
     # API STUFF
    data = urllib.parse.urlencode({"itemcount": 1, "publishedfileids[0]": workshopID}).encode()
    response = urllib.request.urlopen(api_url, data=data)
    raw_text = response.read().decode("utf-8")
    # print(raw_text)

    parsed = json.loads(raw_text) # Like urlencode, converts raw_text, in this case,  into a python dictionary
    # remember goto response goto publishedfile details .....  grab the first item in publishedfiledetails which is the first and only mod,  and assign it to "consumer_app_id":108600-,
    app_id = parsed["response"]["publishedfiledetails"][0]["consumer_app_id"]
    return app_id # remeber that this hands the app_id back to whoever called this function

def get_name_of_mod(workshopID): # workshopID is a placeholder variable which then get moved o/n data =
    data = urllib.parse.urlencode({"itemcount": 1, "publishedfileids[0]": workshopID}).encode()
    response = urllib.request.urlopen(api_url, data=data)
    raw_text = response.read().decode("utf-8")
    parsed = json.loads(raw_text) # Like urlencode, converts raw_text, in this case,  into a python dictionary
    # remember goto response goto publishedfile details .....  grab the first item in publishedfiledetails which is the first and only mod,  and assign it to "consumer_app_id":108600-,
    name_of_mod = parsed["response"]["publishedfiledetails"][0]["title"]
    return name_of_mod

def get_time_of_mod(workshopID): # workshopID is a placeholder variable which then get moved o/n data =
    data = urllib.parse.urlencode({"itemcount": 1, "publishedfileids[0]": workshopID}).encode()
    response = urllib.request.urlopen(api_url, data=data)
    raw_text = response.read().decode("utf-8")
    parsed = json.loads(raw_text) # Like urlencode, converts raw_text, in this case,  into a python dictionary
    # remember goto response goto publishedfile details .....  grab the first item in publishedfiledetails which is the first and only mod,  and assign it to "consumer_app_id":108600-,
    name_of_mod = parsed["response"]["publishedfiledetails"][0]["time_updated"]
    return name_of_mod

#######
# APP #
#######

class WorkshopTUI(App):
    TITLE = "Steam Workshop Downloader TUI by Mrn1"

    BINDINGS = [
        # Mockup UI
        # ("B", "placeholder", "Browse to install a workshop item"), Remember to consider this in the future
        ("Ctrl+Q", "nothing", "Exit"),
        ("c", "select_directory", "Select game directory"),
        # ("G", "placeholder4", "Change Game"), Rememeber to consider this in the future
        ("u", "update", "Update"),
        ("x", "uninstall", "Uninstall"),
        ("r", "refresh", "Refresh mod list"),
        ("i", "select_list", "Install from a list"),
        Binding("j", "move_down", "Move down in the mod list", show=False), # remember show=False makes it so the footer doesnt display the keybind
        Binding("k", "move_up", "Move up in the mod list", show=False)
    ]

    def action_select_directory(self):
        def manage_directory(new_dir):
            if new_dir:
                global game_dir, mods_dir # remember mods_dir so it has access to the new game directory
                game_dir = Path(new_dir).expanduser()
                mods_dir = game_dir / "mods"
                self.refresh_table()
                self.notify(f"Directory set to {game_dir}")
                self.query_one("#display_current_dir_header").update(f"Downloading mods in: {mods_dir}")
        self.push_screen(DirectoryDialog(), manage_directory) # Creates and shows the subclass screen, 2nd argument runs when that screen is closed. For inputting game directory.
    # INCOMPLETE
    def action_select_list(self):
        def manage_directory(new_dir):
            if new_dir:
                global game_dir, mods_dir # remember mods_dir so it has access to the new game directory
                game_dir = Path(new_dir).expanduser()
                mods_dir = game_dir / "mods"
                self.refresh_table()
                self.notify(f"Directory set to {game_dir}")
                self.query_one("#display_current_dir_header").update(f"Downloading mods in: {mods_dir}")
        self.push_screen(InstallFromListDialog(), manage_directory) # Creates and shows the subclass screen, 2nd argument runs when that screen is closed. For inputting game directory.
        # if new_dir doesnt count as something (not a 0, "" or None) then closing simply does nothing because the if statement got false

    def action_move_down(self):
        self.query_one("#ModTableWidget").action_cursor_down()

    def action_move_up(self):
        self.query_one("#ModTableWidget").action_cursor_up()


    def action_uninstall(self):
        table = self.query_one(DataTable)
        if table.row_count >= 1:
            row = table.get_row_at(table.cursor_row) # gets the row of the current row that the cursor is on
            mod_name = row[1] # 0 is the first cell of a row so its the mod folder name
            self.notify(f"Deleting the mod: {mod_name}")
            selected_mod = Path(mods_dir).expanduser() / mod_name
            if (selected_mod).exists():
                shutil.rmtree(selected_mod)
            self.notify(f"Successfuly deleted the mod: {mod_name}")
            self.refresh_table()
        else:
            self.notify("Why are you trying to uninstall nothing?", severity="error")

    def action_refresh(self):
        self.refresh_table()
        self.notify("Refreshed the mod table.")

    @work(thread=True)
    def action_update(self):
        table = self.query_one(DataTable)
        if table.row_count >= 1:
            row = table.get_row_at(table.cursor_row)
            selected_workshopID = row[2]
            time_updated = get_time_of_mod(selected_workshopID)

            if selected_workshopID == "-":
                self.notify("ERROR: Workshop ID not found. Try reinstalling with this tool.", severity="error")
            else:
                appID = get_app_id(selected_workshopID) # rememebr that this passes the variable stored inside workshopID to the function which then that function will use and run with the variable
                self.notify(f"Attempting to update item with Workshop ID: {selected_workshopID}.")
                subprocess.run(["steamcmd", "+force_install_dir", str(staging_directory), "+login", "anonymous", "+workshop_download_item", str(appID), str(selected_workshopID), "+quit"], capture_output=True)
                if appID == 108600: # Project Zomboid
                    mod_directory = staging_directory / "steamapps" / "workshop" / "content" / str(appID) / str(selected_workshopID) / "mods"
                    game_directory = Path(game_dir).expanduser()
                    # Remember: Iterdir creates smart objects of all top level files and subdirectories
                    for folder in mod_directory.iterdir():
                        # Remember: is_dir() is used to check whether a given path actually points to a directory
                        if folder.is_dir():
                            mod_destination = game_directory / "mods" / folder.name # EX: /home/mrn1/Zomboid/mods/CommonSense
                            mod_subdirectory = mod_directory / folder.name # I can also just use the folder variable
                            if (mod_destination).exists():
                                shutil.rmtree(mod_destination)
                            shutil.move(mod_subdirectory, mod_destination)
                            (mod_destination / "workshop_id").write_text(selected_workshopID) # On the root directory of a mod, create a file with the workshopID
                            (mod_destination / "time_updated").write_text(str(time_updated)) # On the root directory of a mod, create a file with the workshopID
                            self.refresh_table()
                            self.notify("Updated sucessfully!")
                else:
                    root_downloaded_mod = staging_directory / "steamapps" / "workshop" / "content" / str(appID) / str(selected_workshopID)
                    game_directory = Path(game_dir).expanduser() # Example: ~/.config/steamworkshop-downloader-tui/
                    # Remember: Iterdir creates smart objects of all top level files and subdirectories
                    mod_destination = game_directory / "mods" # EX: /home/mrn1/BO3/BO4HUD
                    if (mod_destination / selected_workshopID).exists():
                        shutil.rmtree(mod_destination / selected_workshopID)
                    shutil.move(root_downloaded_mod, mod_destination)
                    (mod_destination / selected_workshopID /  "workshop_id").write_text(selected_workshopID) # On the root directory of a mod, create a file with the workshopID
                    self.refresh_table()
                    self.notify("Updated sucessfully!")
        else:
            self.notify("Why are you trying to update nothing?", severity="error")


    CSS = """

    /* # = An id */

    #column_headers {
        /* height: 1fr;  Remember to learn the how Xfr works */
        height: auto; /* Remember auto in this case does like the bare-minimum height that column_headers fits */
        border-bottom: solid grey;
    }

    /* . = classes */

    .header-column {
        width: 1fr;
    }

    #installedbar {
        layout: horizontal;
        height: auto;
        width: 1fr;
    }

    .gameinfo {
        width: 1fr;
    }

    .modsituation {
        text-align: right;
        width: 1fr;

    }

    /* No # = A class */

    InstalledMods {
       width: 1fr;
    }

    VersionChecker {
        width: 1fr;
    }

    UpdateChecker {
        width: 1fr;
    }

    SizeChecker {
        width: 1fr;
    }

    /* Root container */

    Screen {
        padding: 0 0;
    }

    #DownloaderInput {
        width: 1fr;
    }

    #Downloader {
        height: auto;
    }

    DataTable {
        height: 1fr;
    }

    /* Rememeber this is how you fix widget pushing away the others in the same column */
    #input_dir {
        width: 1fr;
    }

    /* Input + Save/Cancel Directory dialog */
    #dialog {
        align: center middle;
    }




    """

    def compose(self):
        yield Header()
        yield Footer()

        yield Static(f"Downloading mods in: {mods_dir}", id="display_current_dir_header")
        yield DataTable(id="ModTableWidget")

        yield Static("Enter a workshop item ID or link:")


        with Horizontal(id="Downloader"):
            yield Input(placeholder="Enter Here..", id="DownloaderInput")
            yield Button("Download",id="download-button")



        with Static(id="installedbar"):
            # yield Static("Project Zomboid | ID: 108600",classes="gameinfo") Remember to make this work in the future
            yield Static("0 mods installed.",id="mod_counter", classes="modsituation") # Future additiona is to make a "1 mod out of date.""

    def install_workshop_item(self, workshopID):
        time_updated = get_time_of_mod(workshopID)
        appID = get_app_id(workshopID) # rememebr that this passes the variable stored inside workshopID to the function which then that function will use and run with the variable
        self.notify(f"Attempting to download item with Workshop ID: {workshopID}.")
        subprocess.run(["steamcmd", "+force_install_dir", str(staging_directory), "+login", "anonymous", "+workshop_download_item", str(appID), str(workshopID), "+quit"], capture_output=True)
        root_downloaded_mod = staging_directory / "steamapps" / "workshop" / "content" / str(appID) / str(workshopID)
        if appID == 108600: # Project Zomboid
            mod_directory = staging_directory / "steamapps" / "workshop" / "content" / str(appID) / str(workshopID) / "mods"
            game_directory = Path(game_dir).expanduser()
            # Remember: Iterdir creates smart objects of all top level files and subdirectories
            for folder in mod_directory.iterdir():
                # Remember: is_dir() is used to check whether a given path actually points to a directory
                if folder.is_dir():
                    mod_destination = game_directory / "mods" / folder.name # EX: /home/mrn1/Zomboid/mods/CommonSense
                    mod_subdirectory = mod_directory / folder.name # I can also just use the folder variable
                    update = mod_destination.exists() # Will give True if mod_destinaton.exists()
                    if update:
                        shutil.rmtree(mod_destination)
                    shutil.move(mod_subdirectory, mod_destination)
                    (mod_destination / "workshop_id").write_text(workshopID) # On the root directory of a mod, create a file with the workshopID
                    (mod_destination / "time_updated").write_text(time_updated)
                    self.refresh_table()
                    if update:
                        self.notify("Updated sucessfully!")
                    else:
                        self.notify("Installed sucessfully!")
        else:
            root_downloaded_mod = staging_directory / "steamapps" / "workshop" / "content" / str(appID)
            game_directory = Path(game_dir).expanduser()
            mod_destination = game_directory / "mods" / str(workshopID) # EX: /home/mrn1/.config/steamworkshop-downloader-tui/mods/
            update = mod_destination.exists# Will give True if mod_destinaton.exists()
            if update: # So if mod_destination does exist then delete it, if not then don't
                shutil.rmtree(mod_destination)
            shutil.move(root_downloaded_mod / str(workshopID), mod_destination)
            (mod_destination / "workshop_id").write_text(workshopID) # On the root directory of a mod, create a file with the workshopID
            self.refresh_table()
            if update:
                self.notify("Updated sucessfully!")
            else:
                self.notify("Installed sucessfully!")

    # Add this, without the next line, textual waits for on_mount to be finished before showing first frame
    @work(thread=True)
    # I thought of def compose being a cup while def on_mount is the juice
    def on_mount(self):
        modtable = self.query_one(DataTable) # Remember this is added so you can control the widget DataTable
        modtable.add_columns("Mod Name", "Directory", "ID", "Version", "Status", "File Size") # Remember to add Status for up-to-date/ out of date in the future!
        modtable.cursor_type = "row" # Remember to make the cursor select the whole row
        for folder in mods_dir.iterdir():
            # Dont place inside in the for item loop because it'll keep wiping this variable everytime it loops
            totalmod_bytes = 0
            totalmod_mb = 0

            # Remember that these variables are to prevent crashes from directories not downloaded from this tool
            mod_name_from_api = "-"
            WmodID = "-"
            local_mod_update_time = "-"
            remote_mod_update_time = "-"

            for workshop_id in folder.rglob("workshop_id"):
                if workshop_id.is_file():
                    WmodID = workshop_id.read_text()

            if WmodID != "-":
                mod_name_from_api = get_name_of_mod(WmodID)

            for time_updated in folder.rglob("time_updated"):
                if time_updated.is_file():
                    local_mod_update_time = time_updated.read_text()
                    remote_mod_update_time = str(get_time_of_mod(WmodID))

            if local_mod_update_time == "-":
                uptodate_or_outdated = "-"
            elif local_mod_update_time == remote_mod_update_time:
                uptodate_or_outdated = "Up to date"
            else:
                uptodate_or_outdated = "Out of date"

            # For loop for calculating size
            for item in folder.rglob("*"):
                if item.is_file():
                    totalmod_bytes += item.stat().st_size # .st_size gets the size of a file in bytes
                    totalmod_mb = totalmod_bytes / (1024 * 1024)

            modversion = "-"
            for modinfo in folder.rglob("mod.info"):
                if modinfo.exists():
                    if modinfo.is_file():
                        data = modinfo.read_text(errors="ignore") # to avoid crash from unrecognised symbols
                        for line in data.splitlines():
                            if line.startswith("modversion="):
                                modversion = line.split("=", 1)[1]
                                break
                            if line.startswith("modVersion="):
                                modversion = line.split("=", 1)[1]
                                break

            if folder.is_dir(): # Remember So only folders are listed
                modtable.add_row(mod_name_from_api, folder.name, WmodID, modversion, uptodate_or_outdated, f"{totalmod_mb:.2f}MB")

        modcounter = modtable.row_count # modcounter will be assigned the number of the amount of rows
        self.query_one("#mod_counter").update(f"{modcounter} mods installed.") #.update changes the previous content with the parameter

    @work(thread=True)
    # Nested code will run when the event, which is a Button being pressed occurs.
    def on_button_pressed(self, event: Button.Pressed):
        if event.button.id == "download-button":
            input_box = self.query_one("#DownloaderInput")
            workshopID = input_box.value.strip() # Add .strip() to avoid human input error
            if workshopID.startswith("https://steamcommunity.com/sharedfiles/filedetails/?id="):
                for input in workshopID.splitlines():
                        workshopID = input.split("=", 1)[1]
            elif workshopID.startswith("https://steamcommunity.com/workshop/filedetails/?id="):
                for input in workshopID.splitlines():
                    workshopID = input.split("=", 1)[1]
            else:
                None

            time_updated = get_time_of_mod(workshopID)

            if not workshopID:
                self.notify("ERROR: Not a valid link or workshop ID.", severity="error")
            elif not workshopID.startswith("https://steamcommunity.com/sharedfiles/filedetails/?id=") and not workshopID.isdigit():
                self.notify("ERROR: Not a valid link or workshop ID.", severity="error")
            else:
                appID = get_app_id(workshopID) # rememebr that this passes the variable stored inside workshopID to the function which then that function will use and run with the variable
                self.notify(f"Attempting to download item with Workshop ID: {workshopID}.")
                subprocess.run(["steamcmd", "+force_install_dir", str(staging_directory), "+login", "anonymous", "+workshop_download_item", str(appID), str(workshopID), "+quit"], capture_output=True)
                root_downloaded_mod = staging_directory / "steamapps" / "workshop" / "content" / str(appID) / str(workshopID)
                if appID == 108600: # Project Zomboid
                    mod_directory = staging_directory / "steamapps" / "workshop" / "content" / str(appID) / str(workshopID) / "mods"
                    game_directory = Path(game_dir).expanduser()
                    # Remember: Iterdir creates smart objects of all top level files and subdirectories
                    for folder in mod_directory.iterdir():
                        # Remember: is_dir() is used to check whether a given path actually points to a directory
                        if folder.is_dir():
                            mod_destination = game_directory / "mods" / folder.name # EX: /home/mrn1/Zomboid/mods/CommonSense
                            mod_subdirectory = mod_directory / folder.name # I can also just use the folder variable
                            shutil.move(mod_subdirectory, mod_destination)
                            (mod_destination / "workshop_id").write_text(workshopID) # On the root directory of a mod, create a file with the workshopID
                            (mod_destination / "time_updated").write_text(time_updated)
                            self.refresh_table()
                            self.notify("Installed sucessfully!")
                else:
                    root_downloaded_mod = staging_directory / "steamapps" / "workshop" / "content" / str(appID)
                    game_directory = Path(game_dir).expanduser()
                    mod_destination = game_directory / "mods" / str(workshopID) # EX: /home/mrn1/.config/steamworkshop-downloader-tui/mods/
                    shutil.move(root_downloaded_mod / str(workshopID), mod_destination)
                    (mod_destination / "workshop_id").write_text(workshopID) # On the root directory of a mod, create a file with the workshopID
                    self.refresh_table()
                    self.notify("Installed sucessfully!")

    # A custom method
    def refresh_table(self):
        self.query_one(DataTable).clear()

        # Basically this was copy of  what def on_mount(self): does, but this one does what the other does, but on command and also tweaked.
        modtable = self.query_one(DataTable) # Remember this is added so you can control the widget DataTable
        modtable.cursor_type = "row" # Remember to make the cursor select the whole row

        for folder in mods_dir.iterdir():
            # Dont place inside in the for item loop because it'll keep wiping this variable everytime it loops
            totalmod_bytes = 0
            totalmod_mb = 0

            mod_name_from_api = "-"
            local_mod_update_time = "-"
            remote_mod_update_time = "-"

            mod_name_from_api = "-" # Placeholder, remember I added this so name duplication to non-downloaded by my tool  dont occur
            WmodID = "-"
            for workshop_id in folder.rglob("workshop_id"):
                if workshop_id.is_file():
                    WmodID = workshop_id.read_text()

            if WmodID != "-":
                mod_name_from_api = get_name_of_mod(WmodID)

            for time_updated in folder.rglob("time_updated"):
                if time_updated.is_file():
                    local_mod_update_time = time_updated.read_text()
                    remote_mod_update_time = str(get_time_of_mod(WmodID))

            if local_mod_update_time == "-":
                uptodate_or_outdated = "-"
            elif local_mod_update_time == remote_mod_update_time:
                uptodate_or_outdated = "Up to date"
            else:
                uptodate_or_outdated = "Out of date"

            # For loop for calculating size
            for item in folder.rglob("*"):
                if item.is_file():
                    totalmod_bytes += item.stat().st_size # .st_size gets the size of a file in bytes
                    totalmod_mb = totalmod_bytes / (1024 * 1024)

            modversion = "-"
            for modinfo in folder.rglob("mod.info"):
                if modinfo.exists():
                    if modinfo.is_file():
                        data = modinfo.read_text(errors="ignore") # to avoid crash from unrecognised symbols
                        for line in data.splitlines():
                            if line.startswith("modversion="):
                                modversion = line.split("=", 1)[1]
                                break
                            if line.startswith("modVersion="):
                                modversion = line.split("=", 1)[1]
                                break


            if folder.is_dir(): # Remember So only folders are listed
                modtable.add_row(mod_name_from_api, folder.name, WmodID, modversion, uptodate_or_outdated, f"{totalmod_mb:.2f}MB")

        modcounter = modtable.row_count # modcounter will be assigned the number of the amount of rows
        self.query_one("#mod_counter").update(f"{modcounter} mods installed.") #.update changes the previous content with the parameter



if __name__ == "__main__":
    WorkshopTUI().run()
