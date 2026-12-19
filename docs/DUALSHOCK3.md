# DualShock 3 USB — 0.5.4-ds3-preview

## Scope

Genuine Sony DualShock 3, USB VID 054C and PID 0268. Use a Mini-USB cable with data wires. Wii Remote remains necessary for Homebrew Channel and unsupported menus. No Bluetooth pairing is implemented.

The installer generates two separate HID mappings after successful staging of the respective applications. Existing files are preserved, and the per-app manifest includes path, status, SHA-256 and hardware verification state. It generates no map for skipped or absent apps. Offline mode uses no additional downloads.

| Target | SD path | First test |
|---|---|---|
| Nintendont / GameCube | controllers/054C_0268.ini | Disable Native Control, connect DS3 and launch a game |
| WiiStation / PS1 | wiisxrx/controllers/054C_0268.ini | Select HID input for player 1 and test every button |

The file locations and data fields are based on the public upstream controller definitions and loader code, which use different button schema. Reference: [Nintendont config](https://github.com/FIX94/Nintendont/blob/master/controllerconfigs/controller_ps3.ini) (Git blob 1e2ee0c4c73dcf89e12328a7fe3ecaddf7605aa5) and [WiiStation config](https://github.com/xjsxjs197/WiiSXRX_2022/blob/main/Gamecube/release/controllers/054C_0268.ini) (Git blob 939849b567216251005f3b9b51662cb8125d3dde). [Nintendont loader](https://github.com/FIX94/Nintendont/blob/master/loader/source/HID.c); [WiiStation loader](https://github.com/xjsxjs197/WiiSXRX_2022/blob/main/HidController/PADReadGC.c). Upstream licensing remains applicable; the generated maps express the USB device's functional key assignments, and no upstream binaries are bundled by this change.

## Native Wii games

FAKEMOTE is a different integration: a compatible cIOS module emulates Wii Remote input from USB devices. Merely copying the controller INIs to SD does not enable this. The kit does not bundle, install, patch or select a cIOS automatically. See [official FAKEMOTE instructions](https://github.com/xerpi/fakemote). Before changing anything, identify Wii vs vWii and inspect existing slots with a current system report. Never overwrite a working slot to test a controller; plan a separately reviewed install and per-game loader selection. Mario Kart Wii is the proposed first hardware acceptance test. No global IOS changes are performed by the installer.

## Verification

Automated offline fixture tests verify generated mappings, distinct paths, preserved existing configuration and safe ZIP/SD creation. Hardware, genuine controller enumeration, actual game input, live upstream availability and native Wii FAKEMOTE operation are not established. This is a preview, not a new stable release.
