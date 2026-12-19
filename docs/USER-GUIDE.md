# Wii Retro Kit — complete user tutorial

[Back to project](../README.md) · [Download the current release](https://github.com/Calais1986/wii-retro-kit/releases/latest)

This tutorial is for a first-time user who already has Homebrew Channel on an original Wii. It explains how to prepare the SD card, install the applications and add your own games. You do not need to modify Wii system software.

## 1. Before you start

- Original Wii with a working Homebrew Channel. This guide does not install Homebrew Channel.
- SD/SDHC card, preferably up to 32 GB, formatted FAT32. A single MBR partition with 32 KiB clusters is a useful starting point.
- A PC with an SD card reader, a Wii Remote or an appropriate controller, and internet access for automatic downloads.
- Optional FAT32 USB hard drive for Wii and GameCube games. Existing compatible cIOS is necessary for Wii games in USB Loader GX. USB flash drives can be unreliable.
- Back up your existing SD card and its saves/configuration to a separate folder before copying anything. Do not format a drive containing files you want to keep. The kit never formats a drive or changes NAND, firmware, cIOS, WADs or channels.

### Check the SD card

On Windows, open File Explorer, right-click the SD drive and choose Properties; check File system. On macOS, use Disk Utility and select the correct card. On Linux, use the Disks utility or `lsblk -f` to identify the filesystem. FAT32 may be displayed as MS-DOS (FAT) or vfat. If it is not FAT32, use another correctly prepared card or back up everything and format the correct card separately. Do not confuse the SD card with your computer's internal drive.

## 2. Download and open the installer

Open [Releases](https://github.com/Calais1986/wii-retro-kit/releases/latest), expand **Assets** if necessary, and select the correct file. Do not download the automatic GitHub source-code archives.

### Windows 10/11 (64-bit)

1. Download [Wii-Retro-Kit-Windows.zip](https://github.com/Calais1986/wii-retro-kit/releases/latest/download/Wii-Retro-Kit-Windows.zip).
2. In File Explorer, right-click the downloaded ZIP and choose **Extract All**. Choose a new writable folder, for example `Documents\Wii-Retro-Kit`.
3. Open the extracted folder. Keep `Start-Wii-Retro-Kit.bat`, `installer.py`, `apps.json`, `runtime/` and `upstream/` together. Do not move the BAT alone or run it from inside the ZIP.
4. Double-click `Start-Wii-Retro-Kit.bat`. The GUI should open. No Python installation, administrator access or PowerShell is necessary.
5. If Windows blocks the download, verify it came from the official release page; do not disable security protections. Report the exact error if the GUI does not start.

### Linux

Download and extract [Wii-Retro-Kit-Linux-macOS.zip](https://github.com/Calais1986/wii-retro-kit/releases/latest/download/Wii-Retro-Kit-Linux-macOS.zip). Python 3.10+ and Tkinter are required. On Debian/Ubuntu install them if missing using:

```sh
sudo apt install python3 python3-tk
```

Open a terminal in the extracted folder (or use `cd` to navigate there), then:

```sh
python3 --version
python3 -m tkinter
python3 installer.py
```

The Tkinter test opens a small window; close it before starting the installer. Other distributions use their own package manager. No pip dependencies are required.

### macOS

Download the same Linux/macOS ZIP, extract it, and install a supported [Python 3](https://www.python.org/downloads/macos/) with Tkinter if needed. Open Terminal, type `cd ` followed by the extracted folder path (you can drag the folder into Terminal), and press Return. Run `python3 --version`, `python3 -m tkinter` and then `python3 installer.py`. Do not use sudo to run the installer.

## 3. Choose the source of the applications

The window has two radio buttons and two output buttons.

### Online — Download automatically

Choose **Download automatically**. In v0.5.3 the installer uses four pinned official releases and five Open Shop Channel packages, checks size and checksum, validates ZIP contents and extracts each into a temporary staging area. A future upstream-first design is documented separately; it is not required for using this release. Downloaded ZIPs are streamed to subfolders of `upstream/` and removed after extraction or handled errors.

If an application cannot be prepared, a dialog identifies it. The current release does not automatically switch between official and OSC sources. You can continue without the failing application:

| Button | Action |
| --- | --- |
| Retry | Try the same application again. |
| Select local ZIP | Select an original, trusted ZIP already on your PC. Its contents are checked but the upstream checksum is not verified. |
| Skip application | Continue with the remaining applications. The skipped application will not be on the SD card. |
| Cancel build | Stop the whole build without publishing a completed package. |

Use the [original ZIP checklist](../upstream/README.md) to obtain individual archives. Do not provide ROM ZIPs, source-code ZIPs or Wii U/GC builds instead of the Wii application package. Keep any archive you manually downloaded: the installer does not delete it.

### Offline — Use existing ZIP files

Choose **Use existing ZIP files (offline)** if you have all nine original archives. Download the files listed in the [checklist](../upstream/README.md) beforehand, and name them using the listed app IDs. Leave them compressed. Put them into one folder, for example `upstream/`. The installer also accepts an unambiguous browser suffix such as `usbloader_gx (1).zip`. It will report missing or ambiguous files.

The offline build makes no network requests. This mode requires all nine archives; for a single missing online application use the recovery dialog instead.

## 4. Choose how to create the SD card

### Option A — Create ZIP (recommended for first use)

1. Click **Create ZIP**. If using offline mode, select the folder with the nine ZIPs first.
2. Select a new output filename, for example `Wii-Retro-Kit-SD.zip` in Documents.
3. Confirm the destination. Follow the progress log and respond to any application failures.
4. Read the completion summary. If any app was skipped, note its name. The generated `wii-retro-manifest.json` records included and skipped applications.
5. Open the output ZIP and extract its **contents** to the root of your backed-up FAT32 SD card. The root is the top level, not another folder named Wii-Retro-Kit-SD.
6. If the card already contains homebrew or saves, compare folders first and avoid overwriting existing settings. Using a separate empty card is safest.

### Option B — Prepare SD card

1. Insert an existing, empty FAT32 SD card (or create an empty folder to inspect the result first).
2. Click **Prepare SD card**. If using offline mode, select the source folder first.
3. Choose the correct drive/folder, then confirm. The installer refuses nonempty destinations, including cards with hidden files. It does not erase or format them.
4. When complete, read the summary and safely eject the card. Do not remove it during the build.

### Check the result

An example SD root (actual folders depend on the included applications):

```text
SD:/
  apps/
    usbloader_gx/
      boot.dol
    snes9xgx/
      boot.dol
    ...
  wbfs/
  games/
  snes9xgx/
    roms/
    saves/
  fceugx/
    roms/
  vbagx/
    roms/
  genplus/
    roms/
    bios/
  not64/
    roms/
  wiisxrx/
    isos/
    bios/
  wii-retro-manifest.json
  WII-RETRO-README.txt
```

A homebrew application must have a `boot.dol` or `boot.elf` inside its folder under `apps/`. Some also contain `meta.xml` and `icon.png`. Do not copy the PC installer, BAT or Python runtime to the Wii.

## 5. Add your games

Use only games and BIOS files you are entitled to use. No commercial games or BIOS are included.

| System | Suggested game location | Format |
| --- | --- | --- |
| Wii | `/wbfs/Game Name [GAMEID]/GAMEID.wbfs` | WBFS; split as .wbfs and .wbf1 if needed |
| GameCube | `/games/Game Name [GAMEID]/game.iso` | ISO; second disc disc2.iso |
| NES | `SD:/fceugx/roms/` | .nes |
| SNES | `SD:/snes9xgx/roms/` | .sfc, .smc |
| Game Boy family | `SD:/vbagx/roms/` | .gb, .gbc, .gba |
| Sega systems | `SD:/genplus/roms/` | ROM or supported CD image |
| Nintendo 64 | `SD:/not64/roms/` | .z64, .n64, .v64 |
| PS1 | `SD:/wiisxrx/isos/` | Supported disc images, e.g. .bin/.cue |

Wii/GameCube directories may be on compatible SD or USB storage, according to loader configuration. Sega CD BIOS files belong under `genplus/bios/`; PS1 BIOS files under `wiisxrx/bios/`. Consult the selected upstream version for exact names, paths and formats. The supplied Not64 archive uses `not64/roms/`; older upstream documentation refers to `wii64/roms/`. Try the supplied directory first; confirm the actual path on the console.

### Wii and GameCube examples

A Wii game may be stored as `USB:/wbfs/Game Name [GAMEID]/GAMEID.wbfs`. Use the real six-character game ID and a supported backup format. FAT32 has a 4 GiB maximum individual file size; larger WBFS files may require a properly split .wbfs/.wbf1 pair. For GameCube use `USB:/games/Game Name [GAMEID]/game.iso` (or SD when supported), with `disc2.iso` for the second disc if required. Do not simply rename an ISO to WBFS. Consult the loader documentation for supported devices, paths and formats.

## 6. Start the Wii and play

1. Safely eject the card from the computer.
2. With the Wii powered off, insert the card. Connect a compatible USB drive if using one.
3. Start the Wii, then launch Homebrew Channel. If apps do not appear, press 1 and select SD Card.
4. Select an application, then select the correct storage device within it. Browse to your game and launch it.
5. Configure video, controller mappings and save directories in the individual emulator.

Wii Remote, Classic Controller and compatible wired GameCube controllers may be supported depending on the application. NES/SNES Mini controllers attached to a Wii Remote can be useful for classic games but lack analog sticks. DualShock 3 USB compatibility is application-specific; Xbox 360 wireless controllers are not supported universally. No universal controller mapping is bundled or validated.

### DualShock 3 (PS3) USB — v0.5.4 preview

The installer generates distinct Sony 054C:0268 HID mappings for included Nintendont and WiiStation applications, preserving existing maps in supplied archives. See `WII-RETRO-DUALSHOCK3.txt` and the manifest in the generated SD root.

- **GameCube:** connect a genuine DualShock 3 with a Mini-USB data cable; disable Native Control in Nintendont. Mapping: `controllers/054C_0268.ini`.
- **PlayStation:** select HID input for player 1 in WiiStation. Mapping: `wiisxrx/controllers/054C_0268.ini`.
- **Wii native games (Mario Kart Wii):** requires a separately installed compatible [FAKEMOTE cIOS](https://github.com/xerpi/fakemote). The SD builder does not install or include any cIOS or change the Wii's system software. Verify the console's current IOS configuration before considering any manual installation.
- Other emulators and controller clones are not certified. Test on hardware with a Wii Remote available.

Do not assume the same controller works in every emulator. USB Loader GX uses the Wii's existing compatible cIOS; do not change global IOS settings just to troubleshoot a single game.

See [the DualShock 3 integration notes](DUALSHOCK3.md) for provenance and acceptance tests.

## 7. Troubleshooting

| Problem | What to check |
| --- | --- |
| Installer will not start | Extract the whole ZIP, use the correct OS package and keep the runtime beside the BAT. Linux/macOS: check Python and Tkinter. |
| Download fails | Retry, choose a trusted original ZIP or skip the app. A checksum mismatch is not proof of corruption, but the installer will not accept the unverified automatic download. |
| Output folder is not empty | Choose Create ZIP or a new empty folder. Do not erase existing data. |
| App missing in Homebrew Channel | Check the selected SD device, correct root and `apps/<app>/boot.dol` or `boot.elf`. |
| Game missing | Check device, file extension, path and emulator settings. |
| USB not recognized | Try a compatible drive, correct USB port for the loader, and supported filesystem. |
| Controller not recognized | Check the individual app's supported controllers and configure input. |
| Return to previous setup | Power off and insert your backed-up original SD card. This does not undo saves or other changes made by individual apps. |

If a problem persists, open an [issue](https://github.com/Calais1986/wii-retro-kit/issues) with your OS, installer version, failing application, exact error and whether you used online or offline mode. Do not upload personal information, commercial games or BIOS files.

## 8. Advanced command line (optional)

From the extracted folder on Linux/macOS:

```sh
python3 installer.py --zip Wii-Retro-Kit-SD.zip
python3 installer.py --local upstream --zip Wii-Retro-Kit-offline.zip
python3 installer.py --sd /path/to/empty-sd
```

On Windows use the BAT followed by the same arguments. CLI mode is strict and exits if an application fails; use the GUI for interactive recovery. See [installer documentation](INSTALLER.md).

[Back to project](../README.md)
