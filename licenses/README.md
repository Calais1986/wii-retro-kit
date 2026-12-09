# Third-party license records

This directory indexes license evidence for the supplied personal test build. It is not a complete license bundle for a binary release. The project's own license remains [MIT](../LICENSE).

## Texts present in supplied archives

- Genesis Plus GX: `apps/genplus-gx/LICENSE.txt` (includes main noncommercial terms and additional component terms).
- Not64: `apps/not64/LICENCE.txt` (GPL version 2) and `apps/not64/licences/` (libogc-rice, zlib, wiiuse, libgloss, lwip, newlib, lwbt, libdvm, rtems).

These original files must be preserved if redistribution is cleared. The other seven supplied ZIPs did not contain explicitly named license files in the audit. This does not imply they are unlicensed or that redistribution is permitted unconditionally.

## Reference texts

- [GNU GPL version 2](https://www.gnu.org/licenses/old-licenses/gpl-2.0.html)
- [GNU GPL version 3](https://www.gnu.org/licenses/gpl-3.0.html)
- [Snes9x core license](https://github.com/snes9xgit/snes9x/blob/master/LICENSE)
- [Genesis Plus GX upstream license](https://github.com/ekeeke/Genesis-Plus-GX/blob/master/LICENSE.txt)

These references are not substitutes for the exact license texts, copyright notices and corresponding source of a particular release. Add verified copies for each approved binary and dependency before publishing a binary package. Record provenance, version, commit and review date. Do not copy the repository's MIT license into third-party directories as their license.

See [third-party notices](../THIRD_PARTY_NOTICES.md) and [release checklist](../docs/RELEASE-CHECKLIST.md).

## Preserved upstream reference copies (2026-12-09)

- [WiiStation GPLv3](reference/WiiStation-GPL-3.0.txt): [original at resolved 3.2 commit](https://github.com/xjsxjs197/WiiSXRX_2022/blob/8d8e75ad0ee4e172871d00199d24eb07e6fcc474/LICENSE).
- [Not64 GPLv2](reference/Not64-GPL-2.0.txt): [original at resolved 20260410 commit](https://github.com/extremscorner/not64/blob/d35a7a1c454eca973995939dbca3f06725cf4a6e/LICENCE.TXT).
- [Genesis Plus GX license](reference/Genesis-Plus-GX-LICENSE.txt): [original at matching tracked DOL commit](https://github.com/ekeeke/Genesis-Plus-GX/blob/2499cd3e3d1d8b7d0130d8b2825adb4cc608b2c0/LICENSE.txt); different from the older license inside the supplied OSC archive.
- [Nintendont multidol GPLv2](reference/Nintendont-multidol-GPL-2.0.txt): [original at matching tracked DOL commit](https://github.com/FIX94/Nintendont/blob/7a183459939653cb7bcf59ab137c2758a9f9fae0/multidol/COPYING); this is a component license, not a whole-package clearance.

See the [version-specific redistribution review](../docs/REDISTRIBUTION-REVIEW.md).
