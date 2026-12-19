# Wii Retro Kit

**Download. Prepare. Play.**

A platform-independent Homebrew SD distribution for original Nintendo Wii consoles with Homebrew Channel already installed. Prepare one FAT32 SD card with nine applications covering Wii, GameCube and classic console systems, without installing each emulator manually.

[![Download Windows](https://img.shields.io/badge/Download-Windows%20x64-0078D4?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/Calais1986/wii-retro-kit/releases/latest/download/Wii-Retro-Kit-Windows.zip)
[![Download Linux%20%2F%20macOS](https://img.shields.io/badge/Download-Linux%20%2F%20macOS-555555?style=for-the-badge)](https://github.com/Calais1986/wii-retro-kit/releases/latest/download/Wii-Retro-Kit-Linux-macOS.zip)

[Current stable release — v0.5.3](https://github.com/Calais1986/wii-retro-kit/releases/tag/v0.5.3) · [Complete installation tutorial](docs/USER-GUIDE.md) · [Report a problem](https://github.com/Calais1986/wii-retro-kit/issues)

## Overview

| Platform | Requirements |
| --- | --- |
| Windows 10/11 x64 | Extract the Windows ZIP and launch `Start-Wii-Retro-Kit.bat`. Python and Tk are included. |
| Linux / macOS | Python 3.10+ with Tkinter. Run `python3 installer.py`. |
| Nintendo Wii | Working Homebrew Channel, compatible FAT32 SD/SDHC card, supported controller. Existing compatible cIOS is required for Wii game loading. |

The installer supports automatic upstream downloads, offline ZIPs, direct preparation of an empty SD card or generation of a ZIP for later extraction. If an automatic download fails, retry, select the original local ZIP, skip the application or cancel. It records missing applications and distinguishes verified downloads from manually supplied files.

Automatic downloads are streamed into temporary subfolders of `upstream/` and removed after extraction or handled failures. The user's own ZIPs are never deleted or overwritten. No formatting, firmware changes, new cIOS, WADs, channels or other Wii system modifications are performed.

## Target systems

| System | Application | Expected compatibility |
| --- | --- | --- |
| Nintendo Wii | [USB Loader GX](https://github.com/wiidev/usbloadergx/releases) | Native; existing compatible cIOS required |
| Nintendo GameCube | [Nintendont](https://github.com/FIX94/Nintendont) | Native execution with compatibility patches |
| Nintendo 64 | [Not64](https://github.com/extremscorner/not64) | Game-dependent |
| Nintendo NES / Famicom | [FCE Ultra GX](https://github.com/dborth/fceugx/releases) | Generally good |
| Super Nintendo / Super Famicom | [Snes9x GX](https://github.com/dborth/snes9xgx/releases) | Generally good |
| Game Boy | [Visual Boy Advance GX](https://github.com/dborth/vbagx/releases) | Generally good |
| Game Boy Color | Visual Boy Advance GX | Generally good |
| Game Boy Advance | Visual Boy Advance GX | Game-dependent |
| Sega Mega Drive / Genesis | [Genesis Plus GX](https://github.com/ekeeke/Genesis-Plus-GX) | Generally good |
| Sega Master System | Genesis Plus GX | Generally good |
| Sega Game Gear | Genesis Plus GX | Generally good |
| Sega Mega-CD / Sega CD | Genesis Plus GX | BIOS required; game-dependent |
| Sega SG-1000 | Genesis Plus GX | Supported upstream; selected build untested |
| Sony PlayStation (PS1) | [WiiStation](https://github.com/xjsxjs197/WiiSXRX_2022/releases) | Game-dependent; BIOS may be needed |

[Homebrew Browser](https://oscwii.org/library/app/homebrew_browser) is the ninth application and provides access to additional homebrew. Compatibility descriptions are general upstream expectations, not certification of every game or controller.

## Documentation

- **[Complete installation and usage tutorial](docs/USER-GUIDE.md)** — first-time setup, Windows/Linux/macOS, SD and USB preparation, online/offline modes, recovery, game directories, controllers and troubleshooting.
- [Original ZIP download checklist](upstream/README.md) — manual installation and offline files.
- [Installer documentation](docs/INSTALLER.md) — technical and command-line options.
- [Architecture](docs/ARCHITECTURE.md) · [Documentation index](docs/README.md) · [Application manifest](apps.json)
- [Genesis Plus GX documentation](https://github.com/ekeeke/Genesis-Plus-GX/blob/master/wiki/Getting%20Started.md) · [Not64 documentation](https://github.com/extremscorner/not64) · [WiiStation documentation](https://github.com/xjsxjs197/WiiSXRX_2022)

## DualShock 3 preview

The development build 0.5.4-ds3-preview generates per-app USB maps for Nintendont and WiiStation and preserves existing maps. Physical Wii testing is still pending. Native Wii games need separately installed compatible FAKEMOTE; no cIOS is installed or bundled. The last published stable release remains v0.5.3. See the [tutorial](docs/USER-GUIDE.md#dualshock-3-ps3-usb--v054-preview).

## Current status

v0.5.3 is the current published version. Windows GUI, offline preparation and simulated failure recovery were tested automatically; live downloads can still fail when an upstream server supplies inconsistent archive metadata. Physical Wii and controller compatibility testing remains incomplete. The current installer uses pinned official releases for USB Loader GX, Snes9x GX, FCE Ultra GX and Visual Boy Advance GX; the remaining five use Open Shop Channel. The approved next architecture prioritizes official developer sources with reviewed OSC fallback; this migration is not yet implemented. Arcade expansion is research only and is not included in this release.

## Third-party licensing

MIT covers the original integration code and documentation only. Third-party applications are downloaded directly by the user; no third-party Wii application binaries are bundled in the public installer. The Windows ZIP includes the official Python runtime and its accompanying license notices. No commercial games, BIOS or Nintendo firmware are intentionally added.

[Third-party notices and credits](THIRD_PARTY_NOTICES.md) · [License records](licenses/README.md) · [Distribution policy](docs/DISTRIBUTION.md) · [Upstream provenance](docs/upstream-provenance.json)

Independent community project, not affiliated with Nintendo, Sony or Sega. See the [disclaimer](DISCLAIMER.md) for lawful use, warranty and rights-holder contact.
