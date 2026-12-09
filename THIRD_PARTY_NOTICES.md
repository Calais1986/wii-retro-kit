# Third-party notices

Review date: 2026-12-09. Applies to the nine archives used for the v0.3.0 personal test build. The names, credits and versions below are transcribed from the supplied `meta.xml` files, not a complete list of copyright holders. The linked upstream projects are reference sources; **six candidate release commits and two matching tracked binaries have been identified; complete corresponding source and redistribution clearance remain unverified**. See [audit](docs/UPSTREAM-AUDIT.md) for hashes.

| Application | Reported version | Package credits | License evidence / upstream reference | Public binary status |
|---|---|---|---|---|
| USB Loader GX | 4.0 r1283 | blackb0x and contributors | [Source and releases](https://github.com/wiidev/usbloadergx/releases); GPL notices in upstream code (including v3-or-later notices); check all components of the exact release | Pending source, notices and database/assets review |
| Homebrew Browser | 0.3.9e (OSC Edition) | teknecal; OSC contributors | [OSC fork](https://github.com/OpenShopChannel/OSCHomebrewBrowser), [package recipe](https://github.com/OpenShopChannel/Apps/blob/master/contents/homebrew_browser.oscmeta); [GPLv2-or-later reported](https://wiibrew.org/wiki/Homebrew_Browser) | Pending exact source and music/documentation rights |
| Nintendont | Newer than 4.431 | FIX94, crediar | [Source](https://github.com/FIX94/Nintendont); GPL notices in source, including [multidol GPLv2 notice](https://github.com/FIX94/Nintendont/blob/master/multidol/README) | Pending identification of exact revision and component terms |
| FCE Ultra GX | 4.0.5 | Tantric, Zopenko, Askot, others | [Source and releases](https://github.com/dborth/fceugx); upstream describes GPL licensing | Pending exact version, source and notices |
| Snes9x GX | 5.0.6 | Tantric, Zopenko, Askot | [Port source](https://github.com/dborth/snes9xgx), [Snes9x core license](https://github.com/snes9xgit/snes9x/blob/master/LICENSE); noncommercial restrictions and other component terms | Pending matching source, port/core license reconciliation and notices |
| Visual Boy Advance GX | 3.0.6 | Tantric | [Source and releases](https://github.com/dborth/vbagx); upstream describes GPL licensing | Pending exact version, source and notices |
| Genesis Plus GX | 1.7.5 | Eke-Eke; Charles MacDonald, Nicola Salmoria and MAME team named in bundled license | [Upstream license](https://github.com/ekeeke/Genesis-Plus-GX/blob/master/LICENSE.txt); archive includes LICENSE.txt with noncommercial redistribution restrictions and other component terms | Pending source provenance and remaining assets/conditions review |
| Not64 | 2026-04-10 | Extrems | [Source and releases](https://github.com/extremscorner/not64); bundled LICENCE.txt is GPLv2 and licences/ contains component notices | Pending corresponding source and supplied .v64, .iso and .gci asset review |
| WiiStation | 3.2 | xjsxjs197 | [Original 3.2 release](https://github.com/xjsxjs197/WiiSXRX_2022/releases/tag/WiiStation_Ver3.2); GPLv3 root license, with separate component licenses | Pending matching source, notices and assets |

All copyright, trademark and license notices belong to the respective rights holders. This project does not relicense third-party work or impose additional restrictions on GPL-covered code. Noncommercial restrictions apply only where the relevant third-party license imposes them. The integration code retains the MIT license.

## Distribution model

The public GitHub repository currently contains only our integration code, documentation and download references. Users obtain upstream packages directly from their distributors and assemble an SD package locally. A personal build is not permission to redistribute its contents. No public binary package is approved by this notice.

For binary publication, retain all required notices and license texts, provide complete corresponding source and build scripts as required by the applicable GPL version, review separately licensed assets, and record immutable source revisions and hashes. A generic link to a moving repository is not necessarily sufficient. See [GPLv2 section 3](https://www.gnu.org/licenses/old-licenses/gpl-2.0.html), [GPLv3 section 6](https://www.gnu.org/licenses/gpl-3.0.html) and the [GNU GPL FAQ](https://www.gnu.org/licenses/gpl-faq.html).

See [license records](licenses/README.md), [release checklist](docs/RELEASE-CHECKLIST.md), [disclaimer](DISCLAIMER.md) and [distribution policy](docs/DISTRIBUTION.md).

See the [version-specific redistribution review](docs/REDISTRIBUTION-REVIEW.md) and [pinned provenance record](docs/upstream-provenance.json) for the latest evidence.
