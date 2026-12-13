from textual.app import App
from textual.containers import Horizontal, Vertical
from textual.widgets import Footer, Header, Static
class InstalledMods(Static):
    """Mockup. Will become the the list to show mods installed."""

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
    #installedbar {
        border-bottom: solid gray;
        height: auto;
    }


    """

    def compose(self):
        yield Header()
        yield Footer()

        # Mockup
        with Vertical():
            with Vertical(id="installedbar"):
                yield Static("Installed Mods")
            with Vertical():
                yield Static("Common Sense")
                yield Static("Has Been Read")
                yield Static("Simple Admin Menu")

if __name__ == "__main__":
    WorkshopTUI().run()
