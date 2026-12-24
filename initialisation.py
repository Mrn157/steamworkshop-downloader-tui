import platform
import shutil
import tarfile
import zipfile
import urllib.request
from pathlib import Path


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

if not (config_dir / "mods").exists():
    (config_dir / "mods").mkdir(parents=True)

if (config_dir / "config").exists():
    game_dir = Path((config_dir / "config").read_text()).expanduser()
else:
    game_dir = config_dir # If config doesnt exist, use default folder

if (game_dir / "mods").is_dir():
    mods_dir = Path(game_dir / "mods").expanduser()
else:
    mods_dir = game_dir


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
