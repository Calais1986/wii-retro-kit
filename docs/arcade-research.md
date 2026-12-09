# Arcade expansion — archived research (not included)

Four proposed OSC packages were investigated in a historical development branch. They are not included in the current release. These historical OSC candidates are not validated by the active installer. Future integration must follow the official-source-first policy in [ARCHITECTURE.md](ARCHITECTURE.md), with explicit fallback, source/layout review and tests. No commercial ROMs, BIOS or firmware are intentionally added; upstream archives can contain sample assets or optional gamepacks. Do not select or distribute a gamepack without verifying its licensing. No system IOS changes.

| App | Target | Upstream OSC version | Controller documentation |
| --- | --- | --- | --- |
| [MAME4Wii](https://oscwii.org/library/app/mame4wii) | Arcade / MAME 0.135s | 1.35.2 | Wii Remote, Nunchuk, Classic Controller |
| [WiiMednafen](https://oscwii.org/library/app/wiimednafen) | PC Engine, Lynx, WonderSwan, Virtual Boy, others | 0.2-pre | Wii Remote, Nunchuk, Classic, GameCube |
| [Wii2600](https://oscwii.org/library/app/wii2600) | Atari 2600 | 0.2 | Wii Remote, Nunchuk, Classic, GameCube |
| [BlueMSX-Wii](https://oscwii.org/library/app/bluemsx-wii) | MSX/MSX2 | V1.0.3B | Wii Remote, Nunchuk, Classic, GameCube |

The 2026-12-09 catalog pages show Classic Controller support, not specific SNES Mini peripheral testing. DS3 USB support is unconfirmed for all four. MAME4Wii may need ROMs matching its old MAME version; no individual game is promised compatible. BlueMSX creates its MSX folder on first start; optional gamepacks are not part of this integration.

## RetroArch (pending)
Official [platform downloads](https://www.retroarch.com/platforms.html) and [Wii port](https://wiibrew.org/wiki/RetroArch_Wii) describe arcade cores. No confirmed OSC slug, archive format or verified download endpoint has been integrated. Need inspect the actual Wii archive and core list, support its format in the shared installer and verify license notices. USB HID support has had [regressions](https://github.com/libretro/RetroArch/issues/7015); don't promise DS3 support.

## Controller checks on Wii
- Nintendont: [USB HID support](https://github.com/FIX94/Nintendont), use a genuine DS3 with a data-capable USB cable and press PS. Native Control off if appropriate. Existing built-in mappings first; do not overwrite configs blindly.
- WiiStation: [upstream](https://github.com/saulfabregwiivc/WiiStation) documents HID support; exact installed version, profile and USB/SD configuration need hardware verification.
- Test each SNES Mini pad through its own Wii Remote, button mappings, player 2, pause/exit, and reconnect behavior. No analog sticks on this pad.
- DS3: test in each individual app. Not a universal Wii controller. No FAKEMOTE/cIOS installation by this project.
- Do not claim hardware validation from CI.

## Free ROMs (pending)
Official MAME free ROMs: https://www.mamedev.org/roms/. Check game-specific permission, user acceptance and ROM-set compatibility before adding any optional download. No ROM manifest integrated yet. This research is deferred until the nine-app installer is stable.
