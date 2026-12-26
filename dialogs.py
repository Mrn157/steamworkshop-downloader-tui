from pathlib import Path
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Input, Static

class DirectoryDialog(ModalScreen):

    def compose(self):

        yield Vertical(
            Static("Enter the game directory:"),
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
            elif new_dir.is_dir():
                Path(self.app.config_dir, "config").write_text(str(new_dir)) # write the new_dir to config file
                self.dismiss(new_dir)
            else:
                self.notify("Invalid folder. Did you enter it correctly?", severity="error")
        elif event.button.id == "dir_default_button":
            new_dir = Path("~/.config/steamworkshop-downloader-tui/").expanduser()
            Path(self.app.config_dir, "config").write_text(str(new_dir))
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

class GameDialog(ModalScreen):
    def compose(self):
        yield Vertical(
            Static("Select a game preset:")
        )
        yield Vertical(
            Button("Project Zomboid (108600)", id="pz_preset"),
            Button("Black Ops III (311210)", id="bo3_preset"),
            Button("Others (Automatic)", id="custom_preset"),
            Button("Default", id="default_preset"),
            Button("Cancel", id="game_cancel_button")
        )

    def on_button_pressed(self, event: Button.Pressed):
        if event.button.id == "game_cancel_button":
            self.dismiss()
        elif event.button.id == "pz_preset":
            # dismiss only takes one optional argument so we
            self.dismiss(("Project Zomboid", "108600")) # Wrap it in two parentheses to make a tuple, a single container
        elif event.button.id == "bo3_preset":
            self.dismiss(("Black Ops III", "311210"))
        elif event.button.id == "custom_preset":
            self.dismiss(("Custom", "Automatic"))
        elif event.button.id == "default_preset":
            self.dismiss(("Default", "Automatic"))

class GamePresetDirectoryDialog(ModalScreen):

    def compose(self):

        yield Vertical(
            Static("You are entering the game preset's directory."),
            Static("Enter the game directory:"),
            Horizontal(
                Input(placeholder="~/Zomboid", id="input_dir"),
                Button("Cancel", id="dir_cancel_button"),
                Button("Save", id="dir_save_button"),
                id="dialog"
            ),
        )

    def on_button_pressed(self, event: Button.Pressed):
        if event.button.id == "dir_cancel_button":

            self.dismiss()
        elif event.button.id == "dir_save_button":
            new_dir = Path(self.query_one("#input_dir").value.strip()).expanduser()
            if (new_dir / "zone").is_dir(): # Detect if Black Ops 3 / BO3 For now use zone for checking if BO3, maybe change this in the future
                Path(self.app.config_dir, "bo3").write_text(str(new_dir))
            elif (new_dir / "Sandbox Presets").is_dir(): # For Project Zomboid
                Path(self.app.config_dir, "pz").write_text(str(new_dir))
            else:
                Path(self.app.config_dir, "custom").write_text(str(new_dir))
            if new_dir == Path(".").expanduser():
                self.notify("Please enter a folder.", severity="error")
            elif new_dir.is_dir():
                Path(self.app.config_dir, "config").write_text(str(new_dir)) # write the new_dir to config file
                self.dismiss(new_dir)
            else:
                self.notify("Invalid folder. Did you enter it correctly?", severity="error")
        elif event.button.id == "dir_default_button":
            new_dir = Path("~/.config/steamworkshop-downloader-tui/").expanduser()
            Path(self.app.config_dir, "config").write_text(str(new_dir))
            self.dismiss(new_dir)
