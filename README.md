# Wii Retro Kit

**Download. Prepare. Play.**

Prepare a Nintendo Wii SD card with nine homebrew applications for Wii, GameCube, NES, SNES, Nintendo 64, Game Boy, Sega and PlayStation games.

## 1. Download

Choose your operating system on the [Releases page](https://github.com/Calais1986/wii-retro-kit/releases/latest).

| Operating system | File |
| --- | --- |
| Windows 10/11 (64-bit) | **Wii-Retro-Kit-Windows.zip** |
| Linux / macOS | **Wii-Retro-Kit-Linux-macOS.zip** |

Download the file for your operating system under **Assets**. Do not select **Source code (zip)** or the green **Code** button.

## 2. Open the installer

**Windows:** Extract the entire ZIP into a new folder. Double-click `Start-Wii-Retro-Kit.bat`. The Windows package includes the official Python runtime and graphical libraries; no installation is necessary.

**Linux / macOS:** Install Python 3.10+ with Tkinter if needed (on Debian/Ubuntu: `sudo apt install python3 python3-tk`). Extract the ZIP, open a terminal in its folder and run:

```sh
python3 installer.py
```

## 3. Create your Wii SD card

1. Choose **Download automatically**. If you already have the nine original application ZIPs, choose **Use existing ZIP files (offline)** instead.
2. Select **Create ZIP**, choose a filename and confirm. Or select **Prepare SD card** if you have an existing empty FAT32 SD card.
3. When the installer finishes, extract the generated ZIP to the root of your FAT32 SD card. Do not copy the installer or its Python runtime onto the SD card.
4. Safely eject the card, insert it into your Wii and open **Homebrew Channel**.
5. Choose an application, then select your own compatible games from SD or USB.

**Before starting:** Your original Wii must already have Homebrew Channel. Back up your existing SD card. The installer never formats a drive, overwrites existing files, or modifies the Wii system. Wii game loading requires an existing compatible cIOS.

Automatic downloads are streamed to a private per-download folder inside `upstream/` beside the installer. Their ZIPs are deleted after extraction (or on a handled failure). Your manually supplied ZIPs are never deleted or overwritten. Temporary extraction folders are still used for safe staging and are cleaned up automatically.

## What's included?

| Application | System |
| --- | --- |
| Homebrew Browser | Additional homebrew |
| USB Loader GX | Wii |
| Nintendont | GameCube |
| FCE Ultra GX | NES |
| Snes9x GX | Super Nintendo |
| Visual Boy Advance GX | Game Boy / Color / Advance |
| Genesis Plus GX | Mega Drive, Master System, Game Gear, Sega CD, SG-1000 |
| Not64 | Nintendo 64 |
| WiiStation | PlayStation |

No commercial ROMs, BIOS or firmware are intentionally added. Use only games you are entitled to use. Controller support varies by emulator.

## 4. Add your games

The generated SD card contains the application folders. Copy your own lawfully obtained games to the matching directory.

| System | Folder | Format |
| --- | --- | --- |
| Wii | `/wbfs/Game Name [GAMEID]/GAMEID.wbfs` | WBFS |
| GameCube | `/games/Game Name [GAMEID]/game.iso` | ISO |
| NES | `/fceugx/roms/` | NES |
| SNES | `/snes9xgx/roms/` | SFC, SMC |
| Game Boy family | `/vbagx/roms/` | GB, GBC, GBA |
| Sega | `/genplus/roms/` | ROM or supported CD image |
| Nintendo 64 | `/not64/roms/` | Z64, N64, V64 |
| PlayStation | `/wiisxrx/isos/` | BIN/CUE or other supported image |

These are suggested paths; check the emulator's storage settings if a game is not found. Wii/GameCube games can use a compatible USB drive. Some systems require a legally obtained BIOS. See the [complete guide](docs/USER-GUIDE.md).

## 5. Play on the Wii

1. Turn off the Wii before inserting the SD card.
2. Start the Wii and open Homebrew Channel.
3. Select an emulator. If no apps appear, press 1 and select SD Card.
4. Choose the SD or USB device and browse for your game.
5. Configure the controller in the emulator's settings. Wii Remote, Classic Controller and GameCube controller support varies by app. SNES Mini and DualShock 3 support is not guaranteed.

## Offline mode

Download the original application ZIPs yourself using the links in [upstream/README.md](upstream/README.md). Place them, still compressed, in a folder and select that folder in **Use existing ZIP files (offline)**. The names must match the IDs listed there; browser duplicate suffixes such as ` (1)` are accepted when unambiguous. No internet connection is needed for this mode.

If an automatic download fails, use **Select local ZIP** to provide just that application, **Retry** to attempt it again, or **Skip application** to finish without it. You do not have to restart the entire installation. At the end, the application reports what was included and skipped.

## Help

- **Download error:** The installer checks upstream archive sizes and hashes. If one application fails, choose **Retry**, **Select local ZIP**, **Skip application**, or **Cancel build**. A local ZIP must be from a source you trust; it is checked structurally but not verified against upstream. Skipped applications are listed at the end and in the output manifest. The other apps are retained.
- **SD card not empty:** Create a ZIP instead; back up and copy its contents manually.
- **Game or controller not detected:** Check the [user guide](docs/USER-GUIDE.md).
- [Report a problem](https://github.com/Calais1986/wii-retro-kit/issues)

## About

Independent community project. MIT covers the original installer code, not third-party software. [Licenses and credits](THIRD_PARTY_NOTICES.md) · [Disclaimer](DISCLAIMER.md) · [Developer documentation](docs/DEVELOPMENT.md).
