# Upstream package audit — 2026-12-09

> **Historical evidence:** this audit concerns the nine supplied OSC archives for the v0.3.0 personal build, not every archive downloaded by v0.5.3. The current desktop installer is published in two platform ZIPs; Wii binary redistribution remains uncleared. See [architecture](ARCHITECTURE.md), [distribution policy](DISTRIBUTION.md) and [provenance](upstream-provenance.json).

Status: first complete personal SD build assembled from nine user-supplied Open Shop Channel archives. Binary redistribution approval remains pending. Version strings below are read from the supplied meta.xml files; they are not independent proof of upstream authenticity or exact source revisions.

| Archive | Reported version | SHA-256 |
| --- | --- | --- |
| fceugx.zip | 4.0.5 | `ca58a8ca78764ad515278063f428fbac56e947b8e58df8fc72543b77c6a6e37d` |
| genplus-gx.zip | 1.7.5 | `3342a5b28e4b2700bfba482097d098cf25854d2c44afe153063a585341cca0f1` |
| homebrew_browser.zip | 0.3.9e (OSC Edition) | `2c6076952acce91b2badb482535fcd71803109d2b1f8a823c36565889b4ec73f` |
| Nintendont.zip | Newer than 4.431 | `1d768e87cc185fb67a9be75fd542f9a09109a727e21f80a7534609df7e9e7557` |
| not64.zip | 2026-04-10 | `43b944417ac55b8c04e845650b3d21ff894a403f3e60995cb0189ee8d6de8728` |
| snes9xgx.zip | 5.0.6 | `e423d4fc426bf97c24efa987c0066bee6131b362d924e168bbb98c67a84ea167` |
| usbloader_gx.zip | 4.0 r1283 | `f0e0d9f808ef598d6d5410029ac25b45d2ace8c7a257ccadcb0b602fb0e52f40` |
| vbagx.zip | 3.0.6 | `1984f4c72d0afebe468c2c75c714c5b36f312ac08805eeb1b6049d8a969fe43a` |
| WiiStation.zip | 3.2 | `43d085fd89012f19b6044bfd6379379fb4db6c78436a6a9af8a9a293aba2c5d2` |

## Validation performed

- Renamed usbloader_gx (1).zip to usbloader_gx.zip without modifying bytes.
- Outer and all nine inner archives passed ZIP CRC tests.
- All nine boot.dol files passed basic DOL section bounds checks; no executable was run.
- Existing four unit tests passed.
- Local builder produced Wii-Retro-Kit-v0.3.0-personal.zip (36,267,804 bytes, 189 ZIP entries), final ZIP CRC test passed.
- Nintendont includes controllers/054C_0268.ini, identified as a DualShock 3 profile. Hardware compatibility remains untested.
- No new cIOS, FAKEMOTE installer or firmware was added by the builder.

## Third-party redistribution review

Only Genesis Plus GX and Not64 contain explicitly named license files in the supplied archives. Genesis Plus GX's included license restricts commercial distribution and activity and requires notices. Not64 contains a main licence and component notices. The other seven archives need individual license and exact corresponding source verification before public redistribution; the upstream source URLs are candidates, not verified matching source snapshots.

Additional bundled assets require review: USB Loader GX includes wiitdb.xml and language files; Homebrew Browser includes music and illustrated documentation; Not64 includes data.iso, a .gci file and a supplied demo-like ROM named mupen64plus.v64. These were preserved as supplied for the personal build; no user-supplied commercial game or BIOS was added. The ROM and ISO contents and redistribution rights have not been independently established.

Candidate upstream references:
- https://github.com/wiidev/usbloadergx
- https://github.com/OpenShopChannel/OSCHomebrewBrowser
- https://github.com/FIX94/Nintendont
- https://github.com/extremscorner/not64
- https://github.com/dborth/snes9xgx
- https://github.com/dborth/fceugx
- https://github.com/dborth/vbagx
- https://github.com/ekeeke/Genesis-Plus-GX
- https://github.com/saulfabregwiivc/WiiStation

Keep Wii application binaries and preassembled SD packages out of public distribution until redistribution obligations, source access, version identity and assets are resolved. See [distribution policy](DISTRIBUTION.md).

## Next steps

Test on an original Wii with a separate FAT32 SD card, validate application-specific game paths (the supplied Not64 archive uses not64/roms), controller mappings and exact source revisions. No universal controller configuration or hardware test is claimed.

## Follow-up investigation

See [REDISTRIBUTION-REVIEW.md](REDISTRIBUTION-REVIEW.md) and [upstream-provenance.json](upstream-provenance.json). The original OSC recipe for WiiStation 3.2 points to xjsxjs197/WiiSXRX_2022; this supersedes the earlier candidate reference. Six release commits and two matching tracked DOLs were identified, but public binary redistribution remains pending.
