import sys
import cli # local cli.py
import os
import tarfile
import zipfile
import platform
import subprocess
import shutil
import json
import urllib.request
import urllib.parse
from rich import print as rprint
from rich.text import Text
from pathlib import Path
from textual import work
from textual.coordinate import Coordinate
from textual.screen import ModalScreen
from textual.binding import Binding
from textual.app import App
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, Footer, Header, Static, Input, DataTable, ProgressBar
from textual.widgets._progress_bar import PercentageStatus

user_os = platform.system()

# This is a temporary folder, where steamcmd downloads things to.

if user_os == "Linux":
    staging_directory = Path("~/.cache").expanduser() / ".steamcmdtmp"
    Path("~/.config/steamworkshop-downloader-tui").expanduser().mkdir(parents=True, exist_ok=True)
    config_dir = Path("~/.config/steamworkshop-downloader-tui/").expanduser()
elif user_os == "Windows":
    staging_directory = Path("~/AppData/Local/Temp").expanduser() / ".steamcmdtmp"
    Path("~/AppData/Roaming/steamworkshop-downloader-tui").expanduser().mkdir(parents=True, exist_ok=True)
    config_dir = Path("~/AppData/Roaming/steamworkshop-downloader-tui").expanduser()
else:
    staging_directory = Path("~/.cache").expanduser() / ".steamcmdtmp" # Same as linux, maybe for now
    Path("~/.config/steamworkshop-downloader-tui").expanduser().mkdir(parents=True, exist_ok=True)
    config_dir = Path("~/.config/steamworkshop-downloader-tui").expanduser()

if (config_dir / "config").exists():
    game_dir = Path((config_dir / "config").read_text()).expanduser()
else:
    game_dir = config_dir # If config doesnt exist, use default folder

if (game_dir / "mods").is_dir():
    mods_dir = Path(game_dir / "mods").expanduser()
else:
    Path(game_dir / "mods").mkdir()
    mods_dir = game_dir / "mods"



# ###################
# SETUP  STEAMCMD #
# #################


if user_os == "Linux":
    if not (config_dir / "steamcmd").is_dir():
        steamcmd_download_temp_dir = Path("~/.cache/steamworkshop-downloader-tui").expanduser()
        steamcmd_download_temp_dir.mkdir(exist_ok=True)
        url = "https://client-update.steamstatic.com/installer/steamcmd_linux.tar.gz"
        save_path = steamcmd_download_temp_dir / "steamcmd_linux.tar.gz"
        urllib.request.urlretrieve(url, save_path)
        with tarfile.open(save_path, "r:gz") as tar: # use with to evoke as which is like aliasing or assinging something to a variable
            tar.extractall(path=config_dir / "steamcmd")
        shutil.rmtree(steamcmd_download_temp_dir)
elif user_os == "Windows":
    if not (config_dir / "steamcmd").is_dir():
        steamcmd_download_temp_dir = Path("~/AppData/Local/Temp/steamworkshop-downloader-tui").expanduser()
        steamcmd_download_temp_dir.mkdir(exist_ok=True)
        url = "https://client-update.steamstatic.com/installer/steamcmd.zip"
        save_path = steamcmd_download_temp_dir / "steamcmd.zip"
        urllib.request.urlretrieve(url, save_path)
        with zipfile.ZipFile(save_path, "r") as zip_ref:
            zip_ref.extractall(path=config_dir / "steamcmd")
        shutil.rmtree(steamcmd_download_temp_dir)
elif user_os == "Darwin":
    if not (config_dir / "steamcmd").is_dir():
        steamcmd_downloader_temp_dir = Path("~/Library/Caches").expanduser()
        steamcmd_download_temp_dir.mkdir(exist_ok=True)
        url = "https://client-update.steamstatic.com/installer/steamcmd_osx.tar.gz"
        save_path = steamcmd_download_temp_dir / "steamcmd_osx.tar.gz"
        urllib.request.urlretrieve(url, save_path)
        with tarfile.open(save_path, "r:gz") as tar:
            tar.extractall(path=config_dir / "steamcmd")
        shutil.rmtree(steamcmd_download_temp_dir)
else:
    print("Sorry. Your Operating System is not supported for automatic SteamCMD downloading.")
    print("Try installing SteamCMD on your OS's PATH equivalent.")

if user_os == "Linux":
    steamcmd = (config_dir / "steamcmd" / "linux32" / "steamcmd")
elif user_os == "Windows":
    steamcmd = (config_dir / "steamcmd" / "steamcmd.exe")
elif user_os == "Darwin":
    steamcmd = (config_dir / "steamcmd" / "steamcmd")

# Fix for NixOS and forks (like Finix) users and potentially for non supported OS
steamcmd_installed = shutil.which("steamcmd")
if steamcmd_installed:
    steamcmd = Path(steamcmd_installed)

###3#######
# WIDGETS #
###########

class DirectoryDialog(ModalScreen):
    def compose(self):
        yield Vertical(
            Static("Enter the game directory (NOT the mod directory and the directory must have a directory called 'mods'):"),
            Horizontal(
                Input(placeholder="~/Zomboid", id="input_dir"),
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
            elif not (new_dir / "mods").is_dir():
                self.notify("This directory does not have a mods folder.", severity="error")
            elif new_dir.is_dir():
                Path(config_dir, "config").write_text(str(new_dir)) # write the new_dir to config file
                self.dismiss(new_dir)
            else:
                self.notify("Invalid folder. Did you enter it correctly?", severity="error")
        elif event.button.id == "dir_default_button":
            new_dir = Path("~/.config/steamworkshop-downloader-tui/").expanduser()
            Path(config_dir, "config").write_text(str(new_dir))
            self.dismiss(new_dir)

class InstallFromListDialog(ModalScreen):
    def compose(self):
        yield Vertical(
            Static("This lets you download mods from a list, useful for bulk downloading and sending to people."),
            Static("Enter file location:"),
            Horizontal(
                Input(placeholder="~/Downloads/mods.txt", id="input_file_list"),
                Button("Cancel", id="dir_cancel_button"),
                Button("Download", id="dir_download_button"),
                id="dialog"
            ),
        )

    def on_button_pressed(self, event: Button.Pressed):
        if event.button.id == "dir_cancel_button":
            self.dismiss()
        elif event.button.id == "dir_download_button":
            download_list = Path(self.query_one("#input_file_list").value.strip()).expanduser()
            if download_list == Path(".").expanduser():
                self.notify("Please enter a file list.", severity="error")
            elif download_list.is_file():
                self.dismiss(download_list)
                self.app.download_list(download_list)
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

    refreshing = False # Remember so I can stop refreshing if refreshing = True
    number_must_match = 0 # Remember for duplication bugs
    selected_mods = set() # Remember for selecting mods

    BINDINGS = [
        # Mockup UI
        # ("B", "placeholder", "Browse to install a workshop item"), Remember to consider this in the future
        ("Ctrl+Q", "nothing", "Exit"),
        # ("G", "placeholder4", "Change Game"), Rememeber to consider this in the future
        ("U", "all_outdated_updater", "Update All"),
        ("u", "update", "Update"),
        ("x", "uninstall", "Uninstall"),
        ("r", "refresh", "Refresh"),
        ("i", "select_list", "Install List"),
        ("e", "export_list", "Export List"),
        ("c", "select_directory", "Select game directory"),
        ("o", "open_mods_directory_fm", "Open game directory"),
        ("O", "open_selected_mod_directory_fm", "Open game directory"),
        ("space", "select_mods", "Select"),
        Binding("j", "move_down", "Move down in the mod list", show=False), # remember show=False makes it so the footer doesnt display the keybind
        Binding("k", "move_up", "Move up in the mod list", show=False),
        Binding("h", "move_left", "Move left in the mod list", show=False),
        Binding("l", "move_right", "Move right in the mod list", show=False)
    ]

    def action_select_mods(self):
        modtable = self.query_one(DataTable)
        # Avoid issue if theres no mods
        if modtable.row_count == 0:
            return
        row_cursor_highlighted = modtable.get_row_at(modtable.cursor_row)
        modfolder = row_cursor_highlighted[2]
        if modfolder in self.selected_mods: # if the current cursor row isnt in the selected_mods list, then run this
            self.selected_mods.remove(modfolder)
            modtable.update_cell_at(Coordinate(modtable.cursor_row, 0), "   ") # Change the index 0's column to [x]
        else: # but if it is, then run this
            self.selected_mods.add(modfolder)
            modtable.update_cell_at(Coordinate(modtable.cursor_row, 0), "[ ]") # Change the index 0's column to [x]

    def action_open_mods_directory_fm(self):
        if user_os == "Linux":
            self.notify(f"Opening: {mods_dir}", severity="warning")
            subprocess.Popen(["xdg-open", str(mods_dir)], stdout=subprocess.PIPE, stderr=subprocess.PIPE) # Poen is like @work(thread=True)
        elif user_os == "Windows":
            os.startfile(str(mods_dir))
        elif user_os == "Darwin":
            subprocess.Popen(["open", str(mods_dir)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        else:
            self.notify("Sorry. Your Operating System is unsupported for this feature.")
            os.startfile(str(mods_dir))

    def action_open_selected_mod_directory_fm(self):
        modtable = self.query_one(DataTable)
        selected_mod_directory = modtable.get_row_at(modtable.cursor_row)
        selected_mod = mods_dir / selected_mod_directory[2]
        self.notify(f"Opening {selected_mod_directory[1]} directory...")
        if user_os == "Linux":
            subprocess.Popen(["xdg-open", str(selected_mod)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        elif user_os == "Windows":
            os.startfile(str(mods_dir / selected_mod_directory[2]))
        elif user_os == "Darwin":
            subprocess.Popen(["open", str(mods_dir)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        else:
            self.notify("Sorry. Your Operating System is unsupported for this feature.")

    @work(thread=True)
    def action_all_outdated_updater(self):
        self.notify("Attemping to update all outdated mods...", severity="warning")
        table = self.query_one(DataTable)
        outdated_ids = [] # To track outdated ids

        for current_row in range(table.row_count): # remember that this will repeat code for how many rows there are in the table
            row = table.get_row_at(current_row)
            if str(row[5]) == "Out of date" and row[3] != "-":
                outdated_ids.append(row[3]) # append adds the value in row [3] (is ID) to the end of the list
        if not outdated_ids:
            self.notify("All mods are already up to date.", severity="error")
        else:
            self.call_from_thread(self.start_batch_progressbar, len(outdated_ids)) # 2nd remember that it replaces total_items
            # outdated_workshop_id will hold a value and loop through each value in the list
            for outdated_workshop_id in outdated_ids:
                self.install_workshop_item(outdated_workshop_id, update=True, batch=True)
                self.call_from_thread(self.advance_progressbar)
            self.notify("All outdated mods sucessfully updated!", severity="warning")
        self.call_from_thread(self.stop_progressbar)

    def action_select_directory(self):
        def manage_directory(new_dir):
            if new_dir:
                global game_dir, mods_dir # remember mods_dir so it has access to the new game directory
                game_dir = Path(new_dir).expanduser()
                mods_dir = game_dir / "mods"
                self.selected_mods.clear()
                self.refresh_table()
                self.notify(f"Directory set to {game_dir}", timeout=0.9)
                self.query_one("#display_current_dir_header").update(f"Downloading mods in: [red]{mods_dir}[/red]")
        self.push_screen(DirectoryDialog(), manage_directory) # Creates and shows the subclass screen, 2nd argument runs when that screen is closed. For inputting game directory.

    def action_select_list(self):
        def list_downloader(download_list):
            if download_list:
                self.download_list(download_list)
                self.notify(f"All mods installed!")
        self.push_screen(InstallFromListDialog()) # Creates and shows the subclass screen, 2nd argument runs when that screen is closed. For inputting game directory.
        # if new_dir doesnt count as something (not a 0, "" or None) then closing simply does nothing because the if statement got false

    @work(thread=True)
    def download_list(self, download_list):
        data_in_list = download_list.read_text(errors="ignore") # to avoid crash from unrecognised symbols
        self.notify("Downloading all mods from the list, this may take a while.", severity="warning")
        self.call_from_thread(self.start_batch_progressbar, len(data_in_list.splitlines()))
        for line in data_in_list.splitlines():
            if line.startswith("https://steamcommunity.com/sharedfiles/filedetails/?id="):
                individual_mod = line.split("=", 1)[1]
                self.install_workshop_item(individual_mod, batch=True)
                self.call_from_thread(self.advance_progressbar)
            if line.startswith("https://steamcommunity.com/workshop/filedetails/?id="):
                individual_mod = line.split("=", 1)[1]
                self.install_workshop_item(individual_mod, batch=True)
                self.call_from_thread(self.advance_progressbar)
        self.call_from_thread(self.stop_progressbar)
        # Make it a warning to differentiate from other notifications
        self.notify("Finished dowloading all mods in the list!", severity="warning")

    @work(thread=True)
    def action_export_list(self):
        total_mods = 0
        export_lines = []
        WmodID = "-"
        for folder in mods_dir.iterdir():
            for workshop_id in folder.rglob("workshop_id"):
                if workshop_id.is_file():
                    WmodID = workshop_id.read_text()
                    export_lines.append(f"https://steamcommunity.com/workshop/filedetails/?id={WmodID}")
                    total_mods += 1
        output = "\n".join(export_lines) # \n to indiciate new line, to seperate, .join makes the whole list (export_lines) into a single string
        list_path = (mods_dir / "mods.txt")
        (mods_dir / "mods.txt").write_text(output)
        self.notify(f"{total_mods} mods exported! File exported to: {list_path}", timeout=3)



    def action_move_down(self):
        self.query_one("#ModTableWidget").action_cursor_down()

    def action_move_up(self):
        self.query_one("#ModTableWidget").action_cursor_up()

    def action_move_left(self):
        self.query_one("#ModTableWidget").action_cursor_left()

    def action_move_right(self):
        self.query_one("#ModTableWidget").action_cursor_right()

    @work(thread=True)
    def action_uninstall(self):
        if self.selected_mods: # future me, this is different from selected_mod
            for mod in self.selected_mods: # mod will keep changing to each one of the items in the list
                mod = Path(mods_dir / mod)
                shutil.rmtree(mod)
                self.refresh_table()
            self.selected_mods.clear()
            return
        table = self.query_one(DataTable)
        if table.row_count >= 1:
            row = table.get_row_at(table.cursor_row) # gets the row of the current row that the cursor is on
            mod_name = row[2] # 0 is the first cell of a row so its the mod folder name
            self.notify(f"Deleting the mod: {mod_name}")
            selected_mod = Path(mods_dir).expanduser() / mod_name
            if (selected_mod).exists():
                shutil.rmtree(selected_mod)
            self.notify(f"Successfuly deleted the mod: {mod_name}")
            self.refresh_table()
        else:
            self.notify("Why are you trying to uninstall nothing?", severity="error")

    def action_refresh(self):
        if not self.refreshing:
            self.notify("Refreshing mod table...", timeout=0.9)
            self.refresh_table()
        else:
            self.notify("Already refreshing mod table.", severity="error")

    @work(thread=True)
    def action_update(self):
        table = self.query_one(DataTable)
        if self.selected_mods:
            selected_mods_to_dir = list(self.selected_mods)
            self.call_from_thread(self.start_batch_progressbar, len(selected_mods_to_dir))
            # This for loop loops, updating the each worksohp items in the list, until the list runs out
            for mod_name in selected_mods_to_dir: # Remember that each item in the list becomes mod_name E.g CommonSense
                mod_path = mods_dir / mod_name
                for mod in (mod_path).rglob("workshop_id"): # Remember that variable mod will point to workshop_id file
                    wmodID = mod.read_text()
                    self.install_workshop_item(wmodID, update=True, batch=True)
                    self.call_from_thread(self.advance_progressbar)
            self.selected_mods.clear()
            self.call_from_thread(self.stop_progressbar)
            return
        if table.row_count >= 1:
            row = table.get_row_at(table.cursor_row)
            selected_workshopID = row[3]

            if selected_workshopID == "-":
                self.notify("ERROR: Workshop ID not found. Try reinstalling with this tool.", severity="error")
            else:
                self.install_workshop_item(selected_workshopID, update=True)
        else:
            self.notify("Why are you trying to update nothing?", severity="error")


    CSS = """

    #progress_bar {
        display: none; # Hide progressbar
        height: auto;
    }

    Bar {
        width: 1fr; # Remember to make the bar take the whole column
    }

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

    #input_file_list {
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

        yield DataTable(id="ModTableWidget")

        yield ProgressBar(total=100, show_eta=False, id="progress_bar")

        yield Static(f"Downloading mods in: [red]{mods_dir}[/red]", id="display_current_dir_header")
        yield Static("Enter a workshop item ID or link:")


        with Horizontal(id="Downloader"):
            yield Input(placeholder="Enter Here..", id="DownloaderInput")
            yield Button("Download",id="download-button")



        with Static(id="installedbar"):
            # yield Static("Project Zomboid | ID: 108600",classes="gameinfo") Remember to make this work in the future
            yield Static("Loading...",id="mod_counter", classes="modsituation") # Future additiona is to make a "1 mod out of date.""

    def start_progressbar(self):
        bar = self.query_one("#progress_bar")
        self.query_one(PercentageStatus).display = False
        bar.update(total=None) # this makes it a looping progress bar than a 0-100%
        bar.display = True # activate progress bar

    def stop_progressbar(self):
        bar = self.query_one("#progress_bar")
        bar.display = False

    def start_batch_progressbar(self, total_items):
        bar = self.query_one("#progress_bar")
        self.query_one(PercentageStatus).display = True
        bar.update(total=total_items, progress=0) # makes the total be the total_items in a batch
        bar.display = True

    def advance_progressbar(self):
        self.query_one("#progress_bar").advance(1) # Advances by one like +=

    def install_workshop_item(self, workshopID, update=False, batch=False): # update= for canceling installation and batch= for enabling batch progress bar functions
        if staging_directory.exists():
            shutil.rmtree(staging_directory) # Remember that this fixed corrupted/malfunctioning staging directory
        time_updated = str(get_time_of_mod(workshopID))
        appID = get_app_id(workshopID) # rememebr that this passes the variable stored inside workshopID to the function which then that function will use and run with the variable
        if update:
            self.notify(f"Attempting to update item with Workshop ID: {workshopID}.")
        else:
            self.notify(f"Attempting to download item with Workshop ID: {workshopID}")
        if not batch:
            self.call_from_thread(self.start_progressbar) # Remember that I used call_from_thread because of crash
        subprocess.run([steamcmd, "+force_install_dir", str(staging_directory), "+login", "anonymous", "+workshop_download_item", str(appID), str(workshopID), "+quit"], capture_output=True)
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
                    if not batch:
                        self.call_from_thread(self.stop_progressbar)
                    if update:
                        self.notify(f"Workshop ID: {workshopID} updated sucessfully!")
                    else:
                        self.notify(f"Workshop ID: {workshopID} installed sucessfully!")
        else:
            root_downloaded_mod = staging_directory / "steamapps" / "workshop" / "content" / str(appID)
            game_directory = Path(game_dir).expanduser()
            mod_destination = game_directory / "mods" / str(workshopID) # EX: /home/mrn1/.config/steamworkshop-downloader-tui/mods/
            update = mod_destination.exists() # Will give True if mod_destinaton.exists()
            if update: # So if mod_destination does exist then delete it, if not then don't
                shutil.rmtree(mod_destination)
            shutil.move(root_downloaded_mod / str(workshopID), mod_destination)
            (mod_destination / "workshop_id").write_text(workshopID) # On the root directory of a mod, create a file with the workshopID
            (mod_destination / "time_updated").write_text(time_updated)
            if not batch:
                self.call_from_thread(self.stop_progressbar)
            if update:
                self.notify("Updated sucessfully!")
            else:
                self.notify("Installed sucessfully!")

    # Add this, without the next line, textual waits for on_mount to be finished before showing first frame
    @work(thread=True)
    # I thought of def compose being a cup while def on_mount is the juice
    def on_mount(self):
        if self.refreshing:
            return
        self.refreshing = True
        modtable = self.query_one(DataTable) # Remember this is added so you can control the widget DataTable
        modtable.add_columns("", Text("Mod Name", style="green"), Text("Directory", style="pink"), Text("ID", style="purple"), Text("Version", style="blue"), Text("Status", style="yellow"), Text("File Size", style="orange")) # Remember to add Status for up-to-date/ out of date in the future!
        modtable.cursor_type = "row" # Remember to make the cursor select the whole row
        self.refresh_table()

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

            if not workshopID:
                self.notify("ERROR: Not a valid link or workshop ID.", severity="error")
            elif not workshopID.startswith("https://steamcommunity.com/sharedfiles/filedetails/?id=") and not workshopID.isdigit():
                self.notify("ERROR: Not a valid link or workshop ID.", severity="error")
            else:
                self.install_workshop_item(workshopID=workshopID)

    @work(thread=True)
    # A custom method
    def refresh_table(self):
        self.refreshing = True
        self.number_must_match += 1
        # Since this isnt on a loop it doesnt change, so when its called in the for loop the variable still set to dis value
        current_number = self.number_must_match
        self.query_one("#mod_counter").update("Loading...") #.update changes the previous content with the parameter
        self.query_one(DataTable).clear()

        # Basically this was copy of  what def on_mount(self): does, but this one does what the other does, but on command and also tweaked.
        modtable = self.query_one(DataTable) # Remember this is added so you can control the widget DataTable
        modtable.cursor_type = "row" # Remember to make the cursor select the whole row

        for folder in mods_dir.iterdir():
            if current_number != self.number_must_match:
                return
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
                uptodate_or_outdated = Text("Up to date", style="green")
            else:
                uptodate_or_outdated = Text("Out of date", style="red")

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

            if current_number != self.number_must_match:
                return
            if folder.is_dir(): # Remember So only folders are listed
                modtable.add_row("   ", mod_name_from_api, folder.name, WmodID, modversion, uptodate_or_outdated, f"{totalmod_mb:.2f}MB")

        modcounter = modtable.row_count # modcounter will be assigned the number of the amount of rows
        outdatedcounter = 0
        for current_row in range(modtable.row_count):
            row = modtable.get_row_at(current_row)
            if str(row[5]) == "Out of date":
                outdatedcounter += 1
        if outdatedcounter == 0:
            outdatedcounter = "All mods up to date."
            self.query_one("#mod_counter").update(f"{modcounter} mods installed. {outdatedcounter}") #.update changes the previous content with the parameter
        else:
            self.query_one("#mod_counter").update(f"{modcounter} mods installed. [red]{outdatedcounter}[/red] mods are out of date.") #.update changes the previous content with the parameter

        if current_number == self.number_must_match: # Only the new refresher will set the variable to False
            self.refreshing = False

if "--cli" in sys.argv: # if file is run with --cli
    cli.run_cli() # run the function from imported local cli.py
elif "--help" in sys.argv or "-h" in sys.argv:
    print("Steam Workshop Downloader TUI is a tool made by Mrn1 for managing Steam Workshop mods.")
    print("")
    rprint("[bold]Options:[/bold]")
    print("  --cli      Run program in legacy cli mode")
else:
    if __name__ == "__main__":
        WorkshopTUI().run()
