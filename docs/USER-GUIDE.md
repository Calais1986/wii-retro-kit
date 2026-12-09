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

1. Generate `Wii-Retro-Kit.zip` with the installer. Download the appropriate ZIP from the Releases page first.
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

