Note: This branch was created so I can keep working on my project while waiting for the final check.

# SteamWorkshop-Downloader-tui

[Keybinds](#Keybinds)
[Disclaimer](#Disclaimer)
[How to Run](#How-to-Run)
[Compilation Instructions](Compilation-Instructions)
[Description](#Description)
[Why?](#Why?)
[Questions](#Questions)
[AI Disclosure](#AI-Disclosure)

## Screenshot

The image below shows the progress of the TUI when this was commited.

![UI Sketch](https://i.ibb.co/qLYCHKsg/image.png)

## Keybinds

| Shorcut | Action |
| :--- | :--- |
| <kbd>Shift</kbd> or <kbd>P</kbd> | Opens the current mod directory in the file manager. |
| <kbd>Ctrl</kbd> + <kbd>Q</kbd> | Exits the TUI |
| <kbd>Shift</kbd> + <kbd>U</kbd> | Updates all outdated programs |
| <kbd>x</kbd> | Uninstalls selected mod/s |
| <kbd>r</kbd> | Refresh mod list |
| <kbd>Shift</kbd> + <kbd>U</kbd> | Updates all outdated mods |
| <kbd>d</kbd> | Installs all the mods in a file list |
| <kbd>i</kbd> | Open mod information (WIP) |
| <kbd>e</kbd> | Exports all the mods in the directory into a file list |
| <kbd>C</kbd> | Opens a menu where you can select a directory |
| <kbd>c</kbd> | Cancel download |
| <kbd>o</kbd> | Opens the current mod directory in the file manager. |
| <kbd>O</kbd> | Opens the current mod's directory in the file manager. |
| <kbd>space</kbd> | Selects a mod, for uninstaller/updating selected mods |
| <kbd>v</kbd> | Show SteamCMD console logs  |
| <kbd>h</kbd> or <kbd>left_arrow</kbd> | Move left in mod list|
| <kbd>l</kbd> or <kbd>right_arrow</kbd> | Move right  in mod list|
| <kbd>k</kbd> or <kbd>up_arrow</kbd> | Move up in mod list |
| <kbd>j</kbd> or <kbd>down_arrow</kbd> | Move down in mod lsit|

## How to Run
Download the executable from the "Releases" page. Make sure you don't download the source code (unless you wanna compile it yourself).

``` sh
chmod +x steamworkshop-downloader-tui
```
Then run the file with

``` sh
./steamworkshop-downloader-tui
```

### Disclaimer

For NixOS or forks users, a method to get steamcmd command in my TUI working
is to install it in package manager instead, my program detects if steamcmd is installed like on $PATH

## Compilation Instructions

### Prerequisites

Python 3.7 or a later version. (May change)

#### Linux and MacOS:

``` sh
python3 -m venv .venv && source .venv/bin/activate
```
``` sh
pip install -r requirements.txt
```
##### If you want to run the program without compiling

``` sh 
python main.py
```

``` sh
pip install pyinstaller && pyinstaller --onefile --name steamworkshop-downloader-tui main.py
```

Find the executable in `dist\steamworkshop-downloader-tui.exe`.

#### Windows

``` powershell
python -m venv .venv
```
``` powershell
.venv\Scripts\activate
```

``` powershell
pip installer pyinstaller && pyinstaller --onefile --name steamworkshop-downloader-tui main.py
```

Find the executable in `dist\steamworkshop-downloader-tui.exe`.

## Description

A TUI Steam Workshop Downloader for terminals. I have learned how to code for what I want in this project. I started off with making it a CLI first then I convert it into a TUI version.

Please feel free to open any issues or contact me, if you find a bug.

### Why?

I have a currently inactive Project Zomboid server. The Project Zomboid server runs on non-steam
mode so automatically pulling workshop mods is not possible.  I believe I would love to have a tool that I 
can use that can do what I want it to do. I chose to not make it a Project Zomboid Workshop
Downloader only tool so it can be used not just by people who want a terminal tool Project Zomboid
Workshop Downloade tool like mine, but for also to avoid a scenario where a person
stumbles upon my tool but is disappointed when they find out its a Project Zomboid exclusive tool.

Idea list :

- [x] Basic Steam Workshop Downloader
- [x] Make it a TUI
- [ ] Game presets
   - [ ] Project Zomboid
       - [ ] Find mod dependencies
   - [ ] Black Ops 3
       - [ ] Differentiate mods and usermaps
- [x] Operating System Support
    - [x] Linux
    - [x] Windows
    - [x] MacOS
- [ ] If possible, a search or a browse workshop feature
- [x] Update Feature
- [x] A feature where a file can be read by the program that automates downloading multiple mods
  
(Disclaimer: Things in the idea list can have things removed, added, or modified. This is not final.)

### Questions

#### How do I use install from list?
The TUI has a export and installer for mod lists. If u wanna create a list  manually, a file must be formatted like this:

``` 
https://steamcommunity.com/sharedfiles/filedetails/?id=3781486512
https://steamcommunity.com/workshop/filedetails/?id=2875848298
https://steamcommunity.com/sharedfiles/filedetails/?id=3781486512
https://steamcommunity.com/sharedfiles/filedetails/?id=3712105107
https://steamcommunity.com/sharedfiles/filedetails/?id=3775549570
https://steamcommunity.com/sharedfiles/filedetails/?id=3816324722
https://steamcommunity.com/sharedfiles/filedetails/?id=2875848298
```
You can see in 2nd line that the link is different, but it is supported.

#### Why are my mod workshop ID's showing "-"?
Likely because that mod has been installed outside of my steam workshop downloader. Reinstall the mod with my tool to make it appear.

#### Why is the version section in a mod showing "-"?
It is likely because either the mod is not Project Zomboid mod or it is but doesn't list out the modv(V)ersion.

#### What is CLI mode?
What I first started on in my project, now it is launchable through --cli flag.

## AI Disclosure

I have used AI for guided learning. To be clear, I have used it as a tutor, I have not copy pasted any AI code in my project. For example, I can ask it how to do something, but I cannot copy-paste their code to my project. I try to learn or know how their solution works. I have also used AI for help in fixing bugs or unwanted actions, and have asked how to implement something or stuff. Earlier while learning Python/Textual (before sometime in December, 26, 2026), I allowed myself to type and adapt small helper/syntax examples for my program from AI explanations, I tried to learn how they worked either before or after, maybe both, typing them up. I saw a conversation about AI suggested code in Slack. I think im really sorry if i violated a rule/s. 'll plan to stop using like those kind of AI code snippets completely if asked +  will only ask for plain english explanations and debugging hints if asked.
