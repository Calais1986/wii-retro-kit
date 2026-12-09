# Wii Retro Kit — v0.4.2 installer preview

**Download. Prepare. Play.**

[![Download for Windows x64](https://img.shields.io/badge/Download-Windows%20x64-0078D4?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/Calais1986/wii-retro-kit/releases/latest/download/Wii-Retro-Kit-Windows-x64.zip)

[All releases](https://github.com/Calais1986/wii-retro-kit/releases) · [Installation instructions](#windows-standalone-executable-preview)

A platform-independent Homebrew SD distribution for original Nintendo Wii consoles with Homebrew Channel already installed. The goal is a single FAT32 SD package containing the upstream applications, with optional USB storage for games.

> **Development status:** v0.4.0 adds a local automatic downloader and SD/ZIP installer. The nine supplied real packages passed local ZIP and directory builds; live download and Wii hardware behavior still need testing. No third-party binaries are hosted in this repository.

## Windows standalone executable (preview)

**Version note:** v0.4.1 fixed the OSC API v3 metadata error and passed the nine-application live download test. v0.4.2 adds a graphical offline source selector; its release is gated on automated offline and online integration tests.

1. [Download the Windows x64 installer ZIP](https://github.com/Calais1986/wii-retro-kit/releases/latest/download/Wii-Retro-Kit-Windows-x64.zip) from the public Releases page. No GitHub account or Python installation is required.
2. Extract the ZIP and open `Wii-Retro-Kit.exe`.
3. Choose **Download automatically** or **Use existing ZIP files (offline)** (v0.4.2 or newer). Select **Prepare SD card** or **Create ZIP** and follow the instructions. For offline mode, select the folder containing the nine original ZIP files listed in [upstream](upstream/README.md).

The archive includes runtime notices and an executable SHA-256 checksum. A separate ZIP checksum is available under [Releases](https://github.com/Calais1986/wii-retro-kit/releases). The executable is unsigned and may trigger Windows SmartScreen; verify its provenance and checksum. Only our installer and its runtime are bundled, not the Wii applications.

Developer builds are available through the [Build Windows EXE workflow](https://github.com/Calais1986/wii-retro-kit/actions/workflows/windows-exe.yml).

## Quick start

1. Download this repository via [Code → Download ZIP](https://github.com/Calais1986/wii-retro-kit/archive/refs/heads/main.zip) and extract it.
2. Install Python 3 with Tcl/Tk support if not already available.
3. On Windows, double-click **Start-Wii-Retro-Kit.bat**. On Linux/macOS, run `python3 installer.py`.
4. Choose **Prepare SD card** (an existing, empty FAT32 SD card/folder) or **Create ZIP** (a new ZIP filename).
5. Confirm the destination. The installer downloads all nine apps from the Open Shop Channel catalog, checks the advertised archive sizes/checksums, validates archive paths and stages the contents before writing output.
6. If creating a ZIP, extract it to the root of your SD card. Safely eject the card and open Homebrew Channel on your Wii.

The installer never formats storage or overwrites existing files. If the SD card has hidden system folders or other files, use a fresh folder/ZIP and copy the result after backing up the card. The installer does not install cIOS, WADs, channels or firmware. Checksums help detect corruption, not establish publisher authenticity. The online catalog follows current upstream versions, not the historical audited build.

### Command line

```sh
python installer.py --zip Wii-Retro-Kit.zip
python installer.py --sd /path/to/empty-sd
python installer.py --local upstream --zip Wii-Retro-Kit-local.zip
```

No external Python packages are needed for the desktop installer. Linux distributions may require their python3-tk package. Android can use the command-line installer in a compatible Python environment; no Android GUI or APK is included yet.

See the [installer documentation](docs/INSTALLER.md) and [code signing status](docs/CODE-SIGNING.md).

## Target systems

| System | Application | Expected compatibility |
| --- | --- | --- |
| Nintendo Wii | [USB Loader GX](https://oscwii.org/library/app/usbloader_gx) | Native; existing compatible cIOS required |
| Nintendo GameCube | [Nintendont](https://oscwii.org/library/app/Nintendont) | Native execution with compatibility patches |
| Nintendo 64 | [Not64](https://oscwii.org/library/app/not64) | Game-dependent |
| Nintendo NES / Famicom | [FCE Ultra GX](https://oscwii.org/library/app/fceugx) | Generally good |
| Super Nintendo / Super Famicom | [Snes9x GX](https://oscwii.org/library/app/snes9xgx) | Generally good |
| Game Boy | [Visual Boy Advance GX](https://oscwii.org/library/app/vbagx) | Generally good |
| Game Boy Color | Visual Boy Advance GX | Generally good |
| Game Boy Advance | Visual Boy Advance GX | Game-dependent |
| Sega Mega Drive / Genesis | [Genesis Plus GX](https://oscwii.org/library/app/genplus-gx) | Generally good |
| Sega Master System | Genesis Plus GX | Generally good |
| Sega Game Gear | Genesis Plus GX | Generally good |
| Sega Mega-CD / Sega CD | Genesis Plus GX | BIOS required; game-dependent |
| Sega SG-1000 | Genesis Plus GX | Supported upstream; selected build untested |
| Sony PlayStation (PS1) | [WiiStation](https://oscwii.org/library/app/WiiStation) | Game-dependent; BIOS may be needed |

[Homebrew Browser](https://oscwii.org/library/app/homebrew_browser) is the ninth application and provides access to additional homebrew. Arcade, Nintendo DS, Saturn and Dreamcast are outside the current package scope.

## User manual

### 1. Requirements

- Original Nintendo Wii with a working Homebrew Channel.
- FAT32 SD/SDHC card, preferably up to 32 GB. A single MBR partition with 32 KiB clusters is a recommended starting point.
- Wii Remote or controller supported by the selected application.
- Optional FAT32 USB hard drive for Wii and GameCube games. USB flash drives can be unreliable.
- Existing compatible cIOS for Wii game loading via USB Loader GX.

This kit is not a softmod installer. It does not install new cIOS, FAKEMOTE, WADs, system firmware or channels to NAND.

### 2. Install the completed SD package

After generating your local SD package:

1. Generate `Wii-Retro-Kit.zip` with the installer above. GitHub's **Code > Download ZIP** downloads source code, not the finished SD package.
2. Back up your existing SD card or use a separate FAT32 card.
3. Extract the package directly to the root of the SD card, without an extra enclosing directory.
4. Check for `apps/<application>/boot.dol` or `boot.elf`.
5. Safely eject the card and insert it with the Wii powered off.
6. Start the Wii, open Homebrew Channel and select an application. If necessary, press 1 and select SD Card.

The completed package can be extracted from Windows, Linux, macOS or Android. Python is only needed to build the package, not to use it.

### 3. Add games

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

### 4. Launch and configure

Open the relevant application in Homebrew Channel, select SD or USB storage, browse to a game and launch it. Configure controllers, video and save storage in each emulator. Keep existing USB Loader GX settings backed up; do not change global IOS settings just to troubleshoot a single game.

Wii Remote, Classic Controller and compatible wired GameCube controllers may be supported depending on the application. NES/SNES Mini controllers attached to a Wii Remote can be useful for classic games but lack analog sticks. DualShock 3 USB compatibility is application-specific; Xbox 360 wireless controllers are not supported universally. No universal controller mapping is bundled or validated.

### 5. Troubleshooting

- App missing: check the SD root and the executable under apps/.
- Game missing: check the game folder, file format and selected storage device.
- Wii game fails to load: verify its files and existing cIOS compatibility; do not reinstall system components automatically.
- USB drive not recognized: test another compatible drive and confirm FAT32.
- Controller not recognized: consult the emulator's supported controllers and settings.
- To return to the previous setup, power off and insert the original SD card. This does not undo saves or other changes made by individual applications.

## Build the distribution

See [upstream package checklist](upstream/README.md) and [apps.json](apps.json).

Online build (Python 3 and Internet access):

```sh
python build_sd.py --output dist/Wii-Retro-Kit.zip
```

Local build (nine original ZIP archives named by manifest ID):

```sh
python build_sd.py --local upstream --output dist/Wii-Retro-Kit.zip
```

Use `--only` followed by app IDs to build a subset. The builder checks archive paths, boot files and conflicts and records SHA-256 digests in a build manifest. These digests identify downloaded inputs; they do not prove upstream authenticity. It does not produce a completed package if an input fails. Choose a new output filename if one already exists.

The original builder remains available for advanced use. The installer is the recommended entry point. Android is an optional CLI build environment; see [Android example](examples/android/README.md). No public binary CI artifact is planned under the source-only distribution model.

## Third-party licensing

- [Third-party notices and credits](THIRD_PARTY_NOTICES.md)
- [License records](licenses/README.md)
- [Public binary release checklist](docs/RELEASE-CHECKLIST.md)
- [Version-specific redistribution investigation](docs/REDISTRIBUTION-REVIEW.md)
- [Pinned upstream provenance and binary hashes](docs/upstream-provenance.json)

The public repository is source-only; download upstream archives directly and build locally using the instructions above. The release checklist must be completed before publishing any bundled binaries. The `.gitignore` excludes local archives and build outputs from normal Git staging.

## Disclaimer

Wii Retro Kit is an independent community project, not affiliated with Nintendo, Sony or Sega. MIT applies to the original integration code and documentation only. Third-party software retains its own terms. See the [full disclaimer](DISCLAIMER.md) for lawful use, warranty, rights-holder contact and redistribution conditions.

## Status and licenses

The public repository remains source-only pending upstream licensing and hardware validation. The first personal package was built successfully from nine actual supplied ZIPs, and four synthetic unit tests passed. Exact corresponding upstream source revisions, authenticity, controller behavior and hardware compatibility still require validation. See [upstream audit](docs/UPSTREAM-AUDIT.md). MIT covers the integration code, not third-party applications. Review [distribution policy](docs/DISTRIBUTION.md) before publishing binaries, including ZIP archives in the public repository. No commercial games, BIOS or Nintendo firmware are intentionally added. The original Not64 archive includes a demo-like ROM and data ISO whose contents and redistribution rights still require review.

### Upstream documentation

- [Genesis Plus GX getting started](https://github.com/ekeeke/Genesis-Plus-GX/blob/master/wiki/Getting%20Started.md)
- [Not64 documentation](https://github.com/extremscorner/not64)
- [WiiStation documentation](https://github.com/saulfabregwiivc/WiiStation)
