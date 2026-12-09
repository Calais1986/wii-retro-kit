# Wii Retro Kit

**Download. Prepare. Play.**

Prepare a Nintendo Wii SD card with nine homebrew applications for Wii, GameCube, NES, SNES, Nintendo 64, Game Boy, Sega and PlayStation games.

## 1. Download

Choose your operating system on the [Releases page](https://github.com/Calais1986/wii-retro-kit/releases/latest).

| Operating system | File |
| --- | --- |
| Windows 10/11 (64-bit) | **Wii-Retro-Kit-Windows.zip** |
| Linux / macOS | **Wii-Retro-Kit-Linux-macOS.zip** |

If the new packages are not yet listed, the last published release remains available on [All releases](https://github.com/Calais1986/wii-retro-kit/releases). Do not use GitHub's green Code button to get the Windows package.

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

## Help

- **Download error:** The installer checks upstream archive sizes and hashes. If one application fails, choose **Retry**, **Select local ZIP**, **Skip application**, or **Cancel build**. A local ZIP must be from a source you trust; it is checked structurally but not verified against upstream. Skipped applications are listed at the end and in the output manifest. The other apps are retained.
- **SD card not empty:** Create a ZIP instead; back up and copy its contents manually.
- **Game or controller not detected:** Check the [user guide](docs/USER-GUIDE.md).
- [Report a problem](https://github.com/Calais1986/wii-retro-kit/issues)

## About

Independent community project. MIT covers the original installer code, not third-party software. [Licenses and credits](THIRD_PARTY_NOTICES.md) · [Disclaimer](DISCLAIMER.md) · [Developer documentation](docs/DEVELOPMENT.md).
