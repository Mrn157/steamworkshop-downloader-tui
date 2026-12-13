from textual.app import App
from textual.containers import Horizontal, Vertical
from textual.widgets import Footer, Header, Static

###########
# WIDGETS #
###########

class InstalledMods(Static):
    """Mockup. Will become the the list to show mods installed."""

    def compose(self):
        with Vertical():
            yield Static("Common Sense")
            yield Static("Has Been Read")
            yield Static("SpawnSelector")

class UpdateChecker(Static):
    """Mockup. Can become the the list to show status of wheter a mod is outdated maybe if possible."""

    def compose(self):
        with Vertical():
            yield Static("Up to date")
            yield Static("Outdated")
            yield Static("Up to date")


class ModSize(Static):
    """Mockup. Can become the the list to size of the installed mod maybe if possible."""

    def compose(self):
        with Vertical():
            yield Static("4MB")
            yield Static("2MB")
            yield Static("3MB")

#######
# APP #
#######

class WorkshopTUI(App):
    TITLE = "Steam Workshop Downloader TUI by Mrn1"

    BINDINGS = [
        # Mockup UI
        ("I", "placeholder", "Install a workshop item"),
        ("C", "placeholder2", "Open configuration menu"),
        ("G", "placeholder3", "Change Game"),
        ("g", "placeholder4", "Update package"),
        ("x", "placeholder5", "Uninstall package"),
    ]

    CSS = """

    /* # = An id */

    #installedbar {
        height: auto;
    }

    /* No # = A class */

    InstalledMods {
       width: 1fr;
    }

    UpdateChecker {
        width: 1fr;
    }

    ModSize {
        width: 1fr;
    }


    """

    def compose(self):
        yield Header()
        yield Footer()

        # Mockup
        with Vertical():
            with Horizontal():
                yield InstalledMods()
                yield UpdateChecker()
                yield ModSize()
            with Vertical(id="installedbar"):
                yield Static("3 mods installed. 1 mod outdated.")

if __name__ == "__main__":
    WorkshopTUI().run()
