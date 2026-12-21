Note: This branch was created so I can keep working on my project while waiting for the final check.

# SteamWorkshop-Downloader-tui

## Screenshot

The image below shows the progress of the TUI when this was commited.

![UI Sketch](https://i.ibb.co/xq79HQXC/image.png)

## Keybinds

| Shorcut | Action |
| :--- | :--- |
| <kbd>Shift</kbd> or <kbd>P</kbd> | Opens the current mod directory in the file manager. |
| <kbd>Ctrl</kbd> + <kbd>Q</kbd> | Exits the TUI |
| <kbd>Shift</kbd> + <kbd>U</kbd> | Updates all outdated programs |
| <kbd>x</kbd> | Uninstalls selected mod/s |
| <kbd>r</kbd> | Refresh mod list |
| <kbd>Shift</kbd> + <kbd>U</kbd> | Updates all outdated mods |
| <kbd>i</kbd> | Installs all the mods in a file list |
| <kbd>e</kbd> | Exports all the mods in the directory into a file list |
| <kbd>c</kbd> | Opens a menu where you can select a directory |
| <kbd>o</kbd> | Opens the current mod directory in the file manager. |
| <kbd>space</kbd> | Selects a mod, for uninstaller/updating selected mods |
| <kbd>space</kbd> | Opens the current mod directory in the file manager. |
| <kbd>h</kbd> or <kbd>left_arrow</kbd> | Move left in mod list|
| <kbd>l</kbd> or <kbd>right_arrow</kbd> | Move right  in mod list|
| <kbd>k</kbd> or <kbd>up_arrow</kbd> | Move up in mod list |
| <kbd>j</kbd> or <kbd>down_arrow</kbd> | Move down in mod lsit|

### Disclaimer
Linux is the only supported operating system for now. Before installing, you must have the `steamcmd` package installed in your linux distribution. Please check your distribution's way of how to install the package if you don't know how to.

## How to Run
Download the executable from the "Releases" page. Make sure you don't download the source code (unless you wanna compile it yourself).

``` sh
chmod +x steamworkshop-downloader-tui
```
Then run the file with

``` sh
./steamworkshop-downloader-tui
```

## Description

A TUI Steam Workshop Downloader for terminals. I have learned how to code for what I want in this project. I started off with making it a CLI first then I convert it into a TUI version.

Please feel free to open any issues or contact me, if you find a bug.

### Why?

I have an currently inactive Project Zomboid server. The Project Zomboid server runs on non-steam
mode so automatically pulling workshop mods is not possbile.  I believe I would love to have a tool that I 
can use that can do what I want it to do. I choose to not make it a Project Zomboid Workshop
Downloader only tool so it can be used not just by people who want a terminal tool Project Zomboid
Workshop Downloade tool like mine for some reason, but for also to avoid a scenario where a person
stumbles upon my tool but is disappointed when they find out its a Project Zomboid exclusive tool.

Idea List :

- [x] Basic Steam Workshop Downloader
- [x] Make it a TUI
- [ ] Game presets
   - [ ] Project Zomboid
       - [ ] Find mod dependencies
   - [ ] Black Ops 3
       - [ ] Differentiate mods and usermaps
- [x] Operating System Support
    - [x] Linux
    - [ ] Windows
- [x] Update Feature
- [] A feature where a file can be read by the program that automates downloading multiple mods
  
(Disclaimer: Things in the idea list can have things removed, added, or modified. This is not final.)

### Help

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

#### Same thing as the top but for Version
It is likely because either the mod is not Project Zomboid mod or it is but doesn't list out the modv(V)ersion.

## AI Disclosure

I have used AI for guided learning. To be clear, I have used it as a tutor, I have not copy pasted
any AI code in my project. For example, I can ask it how to do something, but I cannot copy-paste
their code to my project. I learn how their solution works. I have also used AI for help in fixing
bugs or unwanted actions.
