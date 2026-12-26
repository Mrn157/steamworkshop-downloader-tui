import time
import sys
import shutil
import os
import subprocess
import urllib.request
import json
from rich import print as rprint
from rich.text import Text
from pathlib import Path
from textual import work
from textual.coordinate import Coordinate
from textual.binding import Binding
from textual.app import App
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, Footer, Header, Static, Input, DataTable, ProgressBar, Log
from textual.widgets._progress_bar import PercentageStatus
# local
import cli
from initialisation import user_os, staging_directory, config_dir, game_dir, mods_dir, steamcmd  # remember that these are variables
from steam_api import get_app_id, get_name_of_mod, get_time_of_mod, get_size_of_mod
from dialogs import DirectoryDialog, InstallFromListDialog, GameDialog, GamePresetDirectoryDialog


#######
# APP #
#######

class WorkshopTUI(App):
    TITLE = "SWDT Version 3 WIP by Mrn1"

    # For cancel download feature
    current_process = None # attaches to Popen
    cancel_requested = False # will be True, when *drum roll* a request to cancel is evoked

    refreshing = False # Remember so I can stop refreshing if refreshing = True
    number_must_match = 0 # Remember for duplication bugs
    selected_mods = set() # Remember for selecting mods
    config_dir = config_dir

    # Game Detection
    if (game_dir / "Sandbox Presets").is_dir():
            current_game = "Project Zomboid"
            current_appID = "108600"
    elif (game_dir / "zone").is_dir():
        current_game = "Black Ops III"
        current_appID = "311210"
    elif (config_dir / "config").is_file():
        current_game = "Press [underline]g[/underline] to select a game preset"
        mods_dir = (config_dir / "mods")
        current_appID = "Automatic"
    else:
        current_game = "Custom"
        current_appID = "Automatic"

    BINDINGS = [
        # Mockup UI
        # ("B", "placeholder", "Browse to install a workshop item"), Remember to consider this in the future
        ("Ctrl+Q", "nothing", "Exit"),
        ("U", "all_outdated_updater", "Update All"),
        ("u", "update", "Update"),
        ("x", "uninstall", "Uninstall"),
        ("r", "refresh", "Refresh"),
        ("d", "select_list", "Download List"),
        ("e", "export_list", "Export List"),
        ("g", "game_preset", "Select game preset"),
        ("c", "cancel_download", "Cancel download"),
        ("C", "select_directory", "Select game directory"),
        ("C", "game_preset_select_directory", "Change game preset's game directory"),
        ("o", "open_mods_directory_fm", "Open game directory"),
        ("O", "open_selected_mod_directory_fm", "Open mod directory"),
        ("space", "select_mods", "Select"),
        ("v", "toggle_logs", "Toggle logs"),
        ("i", "open_mod_information", "Mod Information"),
        Binding("j", "move_down", "Move down in the mod list", show=False), # remember show=False makes it so the footer doesnt display the keybind
        Binding("k", "move_up", "Move up in the mod list", show=False),
        Binding("h", "move_left", "Move left in the mod list", show=False),
        Binding("l", "move_right", "Move right in the mod list", show=False)
    ]


    # Remember this is a helper for displaying writing steamcmd logs to the log widget
    def write_log(self, text):
        self.query_one("#steamcmd_log").write_line(text)

    ################
    # ACTION STUFF #
    ################

    def action_open_mod_information(self):
        table = self.query_one(DataTable)
        get = table.get_row_at(table.cursor_row)
        workshopID = get[3]
        if workshopID == "-":
            self.notify("Error, ID is invalid.", severity="error")
        else:
            self.notify(workshopID)

    def action_cancel_download(self):
        if self.current_process is not None:
            self.cancel_requested = True
            self.notify("Cancelling download....", severity="warning")
            self.current_process.terminate()
        else:
            self.notify("No mod is currently downloading.", severity="error")


    def action_toggle_logs(self):
        log_box = self.query_one("#log_box")
        log_box.display = not log_box.display # Toggle will set display to true/false dependign on variable status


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
        elif (mods_dir / "usermaps" / modfolder) in self.selected_mods:
            self.selected_mods.remove(mods_dir / "usermaps" / modfolder)
            modtable.update_cell_at(Coordinate(modtable.cursor_row, 0), "   ")
        elif (mods_dir / "mods" / modfolder) in self.selected_mods:
            self.selected_mods.remove(mods_dir / "mods" / modfolder)
            modtable.update_cell_at(Coordinate(modtable.cursor_row, 0), "   ")
        else: # but if it is, then run this
            if (mods_dir / "usermaps" / modfolder).is_dir():
                self.selected_mods.add(mods_dir / "usermaps" / modfolder)
            elif (mods_dir / "mods" / modfolder).is_dir():
                self.selected_mods.add(mods_dir / "mods" / modfolder)
            else:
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
        folder_name = selected_mod_directory[2]

        # For BO3, so usermaps and mods opening can oork
        if (game_dir / "usermaps" / folder_name).is_dir():
            selected_mod = game_dir / "usermaps" / folder_name / "zone"
        elif (game_dir / "mods" / folder_name).is_dir():
            selected_mod = game_dir / "mods" / folder_name / "zone"
        else:
            selected_mod = mods_dir / folder_name

        self.notify(f"Opening {selected_mod_directory[1]} directory...", severity="warning")
        if user_os == "Linux":
            subprocess.Popen(["xdg-open", str(selected_mod)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        elif user_os == "Windows":
            os.startfile(str(selected_mod))
        elif user_os == "Darwin":
            subprocess.Popen(["open", str(selected_mod)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        else:
            self.notify("Sorry. Your Operating System is unsupported for this feature.")

    @work(thread=True)
    def action_all_outdated_updater(self):
        table = self.query_one(DataTable)
        outdated_ids = [] # To track outdated ids
        if outdated_ids:
            self.notify("Attemping to update all outdated mods...", severity="warning")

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
                if self.cancel_requested: # each time for this for loop, which if a cancel request is evoked, if yes then cancel batch download
                    break
                self.call_from_thread(self.advance_progressbar)
            else: # This nested code in else will only run if for loop doesnt hit a break
                self.notify("All outdated mods sucessfully updated!", severity="warning")
        self.call_from_thread(self.stop_progressbar)

        ########### END ############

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
            if self.cancel_requested: # each time for this for loop, which if a cancel request is evoked, if yes then cancel batch download
                break
        else:
            # Make it a warning to differentiate from other notifications
            self.notify("Finished dowloading all mods in the list!", severity="warning")
        self.call_from_thread(self.stop_progressbar)

    def check_action(self, action, parameters): # parameters for tuple, prevent error
        if action == "select_directory" and self.current_game != "Default":
            return None # Hide keybind and disable
        return True # Keep
    #######################
    # MODALSCREEN RELATED #
    #######################

    def action_game_preset(self):
        def manage_game(choice):
            if choice:
                global mods_dir, game_dir
                new_game_name, new_appID = choice # catches the tuple, remember this is tuple unpacking
                self.current_game = new_game_name
                self.current_appID = new_appID
                if self.current_game == "Black Ops III":
                    mods_dir = game_dir
                    if (config_dir / "bo3").is_file():
                        mods_dir = Path((config_dir / "bo3").read_text().strip()) # remember wrap so str fix
                        game_dir = mods_dir
                        if not (mods_dir / "mods").is_dir():
                            (mods_dir / "mods").mkdir(parents=True)
                        if not (mods_dir / "usermaps").is_dir():
                            (mods_dir / "usermaps").mkdir(parents=True)
                    else:
                        self.action_game_preset_select_directory()
                    self.query_one("#display_current_dir_header").update(f"Downloading mods and usermaps in: [underline]{mods_dir}[/underline]")
                elif self.current_game == "Project Zomboid":
                    if (config_dir / "pz").is_file():
                        pre_mods_dir = Path((config_dir / "pz").read_text().strip())
                        mods_dir = pre_mods_dir / "mods"
                    else:
                        self.action_game_preset_select_directory()
                    self.query_one("#display_current_dir_header").update(f"Downloading mods in: [underline]{mods_dir}[/underline]")
                elif self.current_game == "Custom":
                    if (config_dir / "custom").is_file():
                        mods_dir = Path((config_dir / "custom").read_text().strip())
                    else:
                        self.action_game_preset_select_directory()
                elif self.current_game == "Default":
                    mods_dir = (config_dir / "mods")
                    self.query_one("#display_current_dir_header").update(f"Downloading mods in: [underline]{mods_dir}[/underline]")
                self.refresh_bindings() # check_action
                self.refresh_table()
                self.query_one("#gamesituation").update(f"{self.current_game} | ID: {self.current_appID}")
                self.notify(f"Switched game to [underline]{self.current_game}[/underline]")

        self.push_screen(GameDialog(), manage_game)

    def action_game_preset_select_directory(self):
        def manage_directory(new_dir):
            if new_dir:
                global game_dir, mods_dir # remember mods_dir so it has access to the new game directory
                game_dir = Path(new_dir).expanduser()
                if (game_dir / "mods").is_dir():
                    mods_dir = Path(game_dir / "mods").expanduser()
                else:
                    mods_dir = game_dir
                self.selected_mods.clear()
                self.refresh_table()
                self.notify(f"Directory set to {game_dir}", timeout=0.9)
                self.query_one("#display_current_dir_header").update(f"Downloading mods in: [underline]{mods_dir}[/underline]")
        self.push_screen(GamePresetDirectoryDialog(), manage_directory) # Creates and shows the subclass screen, 2nd argument runs when that screen is closed. For inputting game directory.

    def action_select_directory(self):
        def manage_directory(new_dir):
            if new_dir:
                global game_dir, mods_dir # remember mods_dir so it has access to the new game directory
                game_dir = Path(new_dir).expanduser()
                if (game_dir / "mods").is_dir():
                    mods_dir = Path(game_dir / "mods").expanduser()
                else:
                    mods_dir = game_dir
                self.selected_mods.clear()
                self.refresh_table()
                self.notify(f"Directory set to {game_dir}", timeout=0.9)
                self.query_one("#display_current_dir_header").update(f"Downloading mods in: [underline]{mods_dir}[/underline]")
        self.push_screen(DirectoryDialog(), manage_directory) # Creates and shows the subclass screen, 2nd argument runs when that screen is closed. For inputting game directory.

    def action_select_list(self):
        def list_downloader(download_list):
            if download_list:
                self.download_list(download_list)
                self.notify(f"All mods installed!")
        self.push_screen(InstallFromListDialog()) # Creates and shows the subclass screen, 2nd argument runs when that screen is closed. For inputting game directory.
        # if new_dir doesnt count as something (not a 0, "" or None) then closing simply does nothing because the if statement got false

    ##### END ########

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
        if not (mods_dir / "mods.txt").is_file():
            (mods_dir / "mods.txt").write_text(output)
        else:
            if list_path.is_file():
                count = 2 # mods.txt = 1 mods_2 = 2 so start with 2
                while (mods_dir / f"mods_{count}.txt").exists():
                    count += 1 # will stop adding to count once it loops to a mods_X number that doesnt exist
                list_path = (mods_dir / f"mods_{count}.txt")
                list_path.write_text(output)
        self.notify(f"{total_mods} mods exported! File exported to: {list_path}\nPress [underline]o[/underline] to open the directory", timeout=4)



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
        table = self.query_one(DataTable)
        row = table.get_row_at(table.cursor_row) # gets the row of the current row that the cursor is on
        if self.selected_mods: # future me, this is different from selected_mod
            for mod in self.selected_mods: # mod will keep changing to each one of the items in the list
                if (mods_dir / "usermaps" / mod).is_dir():
                    selected_mod = mods_dir / "usermaps" / mod
                elif (mods_dir / "mods" / mod).is_dir():
                    selected_mod = mods_dir / "mods" / mod
                else:
                    selected_mod = Path(mods_dir).expanduser() / mod

                mod = Path(mods_dir / mod)
                shutil.rmtree(selected_mod)
            self.refresh_table()
            self.notify(f"Successfuly deleted {len(self.selected_mods)} mods!")
            self.selected_mods.clear()
            return
        row = table.get_row_at(table.cursor_row) # gets the row of the current row that the cursor is on
        if table.row_count >= 1:
            mod_name = row[2] # 0 is the first cell of a row so its the mod folder name
            self.notify(f"Deleting the mod: {mod_name}")
            folder_name = row[2]
            if (mods_dir / "usermaps" / folder_name).is_dir():
                selected_mod = mods_dir / "usermaps" / folder_name
            elif (mods_dir / "mods" / folder_name).is_dir():
                selected_mod = mods_dir / "mods" / folder_name
            else:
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


    CSS_PATH = "styles.css"

    def compose(self):
        yield Header()
        yield Footer()

        yield DataTable(id="ModTableWidget")

        yield Vertical(
            Static("[bold]Console Logs:[/bold]"),
            Log(id="steamcmd_log"),
            id="log_box"
        )

        yield Vertical(
            Static(f"Loading...", id="progress_bar_mod_status"),
            Static(f"Speed: 0.00MB/s", id="progress_bar_mod_speed_status"),
            Static(f"Progress: 0/0MB", id="progress_bar_status_out_of"),
            ProgressBar(total=100, show_eta=False, id="actual_progress_bar"),
            Static("Percentage of the mods in the batch done:", id="items_progress_bar_status"),
            ProgressBar(show_eta=False, id="items_progress_bar"),
            id="progress_bar_container"
        )

        yield Static(f"Downloading mods in: [underline]{mods_dir}[/underline]", id="display_current_dir_header")
        yield Static("Enter a workshop item ID or link:")


        with Horizontal(id="Downloader"):
            yield Input(placeholder="Enter Here..", id="DownloaderInput")
            yield Button("Download",id="download-button")


        with Static(id="footerbar"):
            yield Static(f"{self.current_game} | ID: {self.current_appID}", id="gamesituation")
            yield Static("Loading...",id="mod_counter", classes="modsituation") # Future additiona is to make a "1 mod out of date.""

    def set_progress(self, current_bytes): # The progress bar E.G -------- 99%
        self.query_one("#actual_progress_bar").update(progress=current_bytes)

    def set_speed_status(self, mb_per_sec): # the current speed: N/A
        self.query_one("#progress_bar_mod_speed_status").update(f"Speed: {mb_per_sec:.2f}MB/s")

    def set_out_of_status(self, current, workshopID):
        size = get_size_of_mod(workshopID)
        to_mb = size / (1024 * 1024)
        self.query_one("#progress_bar_status_out_of").update(f"Progress: {current:.2f}MB/{to_mb:.2f}MB")

    @work(thread=True)
    def track_download_progress_out_of(self, process, appID, workshopID, total_bytes):
        if total_bytes == 0:
            self.notify("Hid 'Out Of' status widget due to api file_size inaccuracy.", severity="error")
            self.query_one("#progress_bar_status_out_of").display = False
            return
        else:
            self.query_one("#progress_bar_status_out_of").display = True
        dl_dir = staging_directory / "steamapps" / "workshop" / "downloads" / str(appID) / str(workshopID)
        last_bytes = 0
        while process.poll() is None: # None = subprocess Popen is  runbning
            downloaded_bytes = 0 # downloaded bytes per 0.5 second
            if dl_dir.exists():
                for item in dl_dir.rglob("*"):
                    if item.is_file():
                        # downloaded_bytes is the directories total size, but it changes because yk its downloading
                        downloaded_bytes += item.stat().st_size # st_size ges the size of a file in bytes
                mb_per_sec = downloaded_bytes / (1024 * 1024) # how u calculate bytes > mb
                current = mb_per_sec
                self.set_out_of_status(current, workshopID)
                time.sleep(1.0) # to make it not rapidly change the download


    @work(thread=True)
    def track_download_progress(self, process, appID, workshopID, total_bytes):
        if total_bytes == 0:
            self.notify("Failed to get mod's file_size, falling back to looping progress bar.", severity="warning")
            self.call_from_thread(self.start_fallback_progressbar)
            return
        dl_dir = staging_directory / "steamapps" / "workshop" / "downloads" / str(appID) / str(workshopID)
        self.call_from_thread(self.start_progressbar, total_bytes)
        last_bytes = 0 # this is default, varialbe will be used for remembering the amount downloaded in the 0.5 time frame
        while process.poll() is None: # None = subprocess Popen is  runbning
            downloaded_bytes = 0 # downloaded bytes per 0.5 second
            if dl_dir.exists():
                for item in dl_dir.rglob("*"):
                    if item.is_file():
                        # downloaded_bytes is the directories total size, but it changes because yk its downloading
                        downloaded_bytes += item.stat().st_size # st_size ges the size of a file in bytes
                self.call_from_thread(self.set_progress, downloaded_bytes)
                bytes_per_sec = (downloaded_bytes - last_bytes) / 1 # get the difference of the old new size vs the previous directory size e.g (3 - 2) / 0.5
                mb_per_sec = bytes_per_sec / (1024 * 1024) # how u calculate bytes > mb
                last_bytes = downloaded_bytes
                self.call_from_thread(self.set_speed_status, mb_per_sec)
                time.sleep(1.0) # to make it not rapidly change the download

    def start_fallback_progressbar(self):
        bar_container = self.query_one("#progress_bar_container")
        bar_container.display = True
        bar = self.query_one("#actual_progress_bar")
        speed_status = self.query_one("#progress_bar_mod_speed_status")
        self.query_one(PercentageStatus).display = False
        bar.update(total=None) # this makes it a looping progress bar than a 0-100%
        speed_status.update("Speed: N/A")

    def stop_progressbar(self):
        bar_container = self.query_one("#progress_bar_container")
        bar_container.display = False
        bar = self.query_one("#actual_progress_bar")

    def start_progressbar(self, total_items):
        bar_container = self.query_one("#progress_bar_container")
        bar_container.display = True
        bar = self.query_one("#actual_progress_bar")
        self.query_one(PercentageStatus).display = True
        bar.update(total=total_items, progress=0) # makes the total be the total_items in a batch

    def start_batch_progressbar(self, total_items):
        bar_container = self.query_one("#progress_bar_container")
        bar_container.display = True
        actual_bar = self.query_one("#actual_progress_bar")
        self.query_one(PercentageStatus).display = True
        items_bar = self.query_one("#items_progress_bar")
        items_bar.display = True
        items_bar.update(total=total_items, progress=0) # makes the total be the total_items in a batch

    def advance_progressbar(self):
        self.query_one("#items_progress_bar").advance(1) # Advances by one like +=

    def install_workshop_item(self, workshopID, update=False, batch=False): # update= for canceling installation and batch= for enabling batch progress bar functions
        self.cancel_requested = False # for cancel download feature, each time installworkshopitem cancel request is false initially.
        if staging_directory.exists():
            shutil.rmtree(staging_directory) # Remember that this fixed corrupted/malfunctioning staging directory
        time_updated = str(get_time_of_mod(workshopID))
        name_mod = str(get_name_of_mod(workshopID))
        appID = get_app_id(workshopID) # rememebr that this passes the variable stored inside workshopID to the function which then that function will use and run with the variable
        modtable = self.query_one(DataTable)
        if modtable.row_count != 0:
            row = modtable.get_row_at(modtable.cursor_row)
        if update:
            self.notify(f"Attempting to update [underline]{name_mod}[/underline].")
        else:
            self.notify(f"Attempting to download [underline]{name_mod}[/underline].")

        self.current_process = subprocess.Popen(
            [steamcmd, "+force_install_dir", str(staging_directory),
             "+login", "anonymous", "+workshop_download_item", str(appID), str(workshopID), "+quit"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, # so errors will be in same pipe, so error logs will be visible in logs
            text=True,
        )
        if not batch:
            self.query_one("#items_progress_bar").display = False
            self.query_one("#items_progress_bar_status").display = False

        self.call_from_thread(self.track_download_progress, self.current_process, appID, workshopID, get_size_of_mod(workshopID))
        self.call_from_thread(self.track_download_progress_out_of, self.current_process, appID, workshopID, get_size_of_mod(workshopID))

        self.query_one("#progress_bar_mod_status").update(f"Downloading {name_mod}...")

        for line in self.current_process.stdout:
            self.call_from_thread(self.write_log, line.rstrip()) #line.rstrip() to strip lines

        self.current_process.wait() # remember that we're using popen and not run,  this makes it so behave like run, to make sure steacmd finishsd before the other code runws
        self.current_process = None  # when the wait finishes meaning popen finishes, run
        if self.cancel_requested:
            if staging_directory.exists():
                shutil.rmtree(staging_directory)
            self.notify("Downloaded cancelled.")
            self.call_from_thread(self.stop_progressbar)
            return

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
                    update = mod_destination.is_dir() # Will give True if mod_destinaton.is_dir()
                    if update:
                        shutil.rmtree(mod_destination)
                    shutil.move(mod_subdirectory, mod_destination)
                    (mod_destination / "workshop_id").write_text(workshopID) # On the root directory of a mod, create a file with the workshopID
                    (mod_destination / "time_updated").write_text(time_updated)
                    self.refresh_table()
                    if not batch:
                        self.call_from_thread(self.stop_progressbar)
                    if update:
                        self.notify(f"[underline]{name_mod}[/underline] updated sucessfully!")
                    else:
                        self.notify(f"[underline]{name_mod}[/underline] installed sucessfully!")

        elif appID == 311210: # Black Ops III
            root_downloaded_mod = staging_directory / "steamapps" / "workshop" / "content" / str(appID)
            workshop_json = root_downloaded_mod / str(workshopID) / "workshop.json"
            if workshop_json.is_file():
                bo3_mod_data = json.loads(workshop_json.read_text(errors="ignore"))
                bo3_type = bo3_mod_data.get("Type", "mod").lower() # return "mod" is there as a failsafe (misery signals)
                bo3_dir_name = bo3_mod_data.get("FolderName")
                if bo3_type == "map":
                    target_dir = (game_dir / "usermaps" / bo3_dir_name / "zone")
                else:
                    target_dir = (game_dir / "mods" / bo3_dir_name / "zone")
            game_directory = Path(game_dir).expanduser()
            mod_destination = game_directory / target_dir
            update = mod_destination.exists() # Will give True if mod_destinaton.exists()
            target_dir.mkdir(parents=True, exist_ok=True)

            if update: # So if mod_destination does exist then delete it, if not then don't
                shutil.rmtree(mod_destination)
            shutil.move(root_downloaded_mod / str(workshopID), mod_destination)
            (mod_destination / "workshop_id").write_text(workshopID) # On the root directory of a mod, create a file with the workshopID
            (mod_destination / "time_updated").write_text(time_updated)
            if not batch:
                self.call_from_thread(self.stop_progressbar)
            if update:
                self.notify(f"[underline]{name_mod}[/underline] updated sucessfully!")
            else:
                self.notify(f"[underline]{name_mod}[/underline] installed sucessfully!")
            self.refresh_table()


        else:
            root_downloaded_mod = staging_directory / "steamapps" / "workshop" / "content" / str(appID)
            game_directory = Path(game_dir).expanduser()
            mod_destination = game_directory / str(workshopID) # EX: /home/mrn1/.config/steamworkshop-downloader-tui/mods/
            update = mod_destination.exists() # Will give True if mod_destinaton.exists()
            if update: # So if mod_destination does exist then delete it, if not then don't
                shutil.rmtree(mod_destination)
            shutil.move(root_downloaded_mod / str(workshopID), mod_destination)
            (mod_destination / "workshop_id").write_text(workshopID) # On the root directory of a mod, create a file with the workshopID
            (mod_destination / "time_updated").write_text(time_updated)
            if not batch:
                self.call_from_thread(self.stop_progressbar)
            if update:
                self.notify(f"[underline]{name_mod}[/underline] updated sucessfully!")
            else:
                self.notify(f"[underline]{name_mod}[/underline] installed sucessfully!")
            self.refresh_table()
    # Add this, without the next line, textual waits for on_mount to be finished before showing first frame
    @work(thread=True)
    # I thought of def compose being a cup while def on_mount is the juice
    def on_mount(self):
        if self.refreshing:
            return
        self.refreshing = True
        modtable = self.query_one(DataTable) # Remember this is added so you can control the widget DataTable
        modtable.add_columns(
            "",
            Text("Mod Name", style="bold underline green"),
            Text("Directory", style="bold underline magenta"),
            Text("ID", style="bold underline purple"),
            Text("Version", style="bold underline blue"),
            Text("Status", style="bold underline yellow"),
            Text("File Size", style="bold underline cyan")
        )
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
        # Check if BO3, if not bo3 then just scan single folder as usual
        if self.current_game == "Black Ops III":
            scan_dirs = [game_dir / "mods", game_dir / "usermaps"]
        else:
            scan_dirs = [mods_dir]

        self.refreshing = True
        self.number_must_match += 1
        # Since this isnt on a loop it doesnt change, so when its called in the for loop the variable still set to dis value
        current_number = self.number_must_match
        self.query_one("#mod_counter").update("Loading...") #.update changes the previous content with the parameter
        self.query_one(DataTable).clear()

        # Basically this was copy of  what def on_mount(self): does, but this one does what the other does, but on command and also tweaked.
        modtable = self.query_one(DataTable) # Remember this is added so you can control the widget DataTable
        modtable.cursor_type = "row" # Remember to make the cursor select the whole row

        for base_dir in scan_dirs:
            if not base_dir.is_dir():
                continue
            for folder in base_dir.iterdir():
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
        if modcounter == 0:
            self.query_one("#mod_counter").update(f"No mods installed.")
        elif outdatedcounter == 0:
            outdatedcounter = "All mods up to date."
            self.query_one("#mod_counter").update(f"[underline]{modcounter}[/underline] mods installed. {outdatedcounter}") #.update changes the previous content with the parameter
        else:
            self.query_one("#mod_counter").update(f"[underline]{modcounter}[/underline] mods installed. [red]{outdatedcounter}[/red] mods are out of date.") #.update changes the previous content with the parameter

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
