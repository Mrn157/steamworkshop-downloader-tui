from textual.app import App
from textual.widgets import Footer, Header

class WorkshopTUI(App):
    TITLE = "Steam Workshop Downloader TUI by Mrn1"

    BINDINGS = [
        # For Mockup
        ("S", "placeholder", "Search Steam Workshop"),
        ("C", "placeholder2", "Open Configuration Menu"),
        ("G", "placeholder3", "Change Game"),
    ]

    def compose(self):
        yield Header()
        yield Footer()

if __name__ == "__main__":
    WorkshopTUI().run()
