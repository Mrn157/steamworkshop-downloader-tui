from textual.app import App
from textual.widgets import Footer, Header

class WorkshopTUI(App):
    TITLE = "Steam Workshop Downloader TUI by Mrn1"

    BINDINGS = [
        # Mockup UI
        ("S", "placeholder", "Search steam workshop"),
        ("C", "placeholder2", "Open configuration menu"),
        ("G", "placeholder3", "Change Game"),
        ("g", "placeholder4", "Update package"),
        ("x", "placeholder5", "Uninstall package"),
    ]

    def compose(self):
        yield Header()
        yield Footer()

if __name__ == "__main__":
    WorkshopTUI().run()
