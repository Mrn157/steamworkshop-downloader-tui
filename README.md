# SteamWorkshop-Downloader-tui

## Screenshot

The image below shows the progress of the TUI when this was commited.

![UI Sketch](https://crossroads.hackclub.com/uploads/a8da07b7eab00f068e0728ac42603ce0719d0a749ae8b14952e2eceea89a04cc.png)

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

#### Why are my mod workshop ID's showing "-"?
Likely because that mod has been installed outside of my steam workshop downloader. Reinstall the mod with my tool to make it appear.

## AI Disclosure

I have used AI for guided learning. To be clear, I have used it as a tutor, I have not copy pasted any AI code in my project. For example, I can ask it how to do something, but I cannot copy-paste their code to my project. I try to learn or know how their solution works. I have also used AI for help in fixing bugs or unwanted actions, and have asked how to implement something or stuff. Earlier while learning Python/Textual (before sometime in December, 26, 2026), I allowed myself to type and adapt small helper/syntax examples for my program from AI explanations, I tried to learn how they worked either before or after, maybe both, typing them up. I saw a conversation about AI suggested code in Slack. I think im really sorry if i violated a rule/s. 'll plan to stop using like those kind of AI code snippets completely if asked +  will only ask for plain english explanations and debugging hints if asked.
