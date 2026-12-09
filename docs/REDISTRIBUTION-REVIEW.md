# Redistribution investigation — 2026-12-09

> **Historical evidence:** this audit concerns the nine supplied OSC archives for the v0.3.0 personal build, not every archive downloaded by v0.5.3. The current desktop installer is published in two platform ZIPs; Wii binary redistribution remains uncleared. See [architecture](ARCHITECTURE.md), [distribution policy](DISTRIBUTION.md) and [provenance](upstream-provenance.json).

Scope: the nine exact OSC ZIPs supplied for the personal v0.3.0 build. This is a technical licensing audit, not a legal opinion or a release authorization.

## Evidence obtained

The [machine-readable provenance record](upstream-provenance.json) records six upstream releases, their resolved Git commits, official release asset URLs, available release asset SHA-256 digests and SHA-256 hashes of the supplied DOL files. The archive hashes are recorded separately in [UPSTREAM-AUDIT.md](UPSTREAM-AUDIT.md). The release asset digests are NOT the hashes of the OSC repackaged ZIPs. The upstream release binaries could not be downloaded in the current environment (DNS failure), so matching the six supplied DOLs to the upstream release assets is still outstanding.

For Nintendont and Genesis Plus GX, the supplied DOLs were hashed locally using Git's blob encoding (SHA-1 of blob header plus contents) and compared with GitHub's tree metadata. Both match the tracked files at the exact commits in the provenance record. This proves file identity to the tracked binary with the usual hash caveat; it does not prove that the source tree is complete corresponding source or that all assets are licensed.

The OSC package recipe files were inspected directly at [OpenShopChannel/Apps](https://github.com/OpenShopChannel/Apps/tree/master/contents). The recipes explain why upstream releases and repackaged ZIPs must not be conflated.

| Application | Findings | Remaining gate |
| --- | --- | --- |
| USB Loader GX | Release v4.0-r1283 and exact tag commit resolved; OSC recipe references the official release. | Verify DOL against release, source headers and dependencies, database and other assets; exact tree has no standalone named license file. |
| FCE Ultra GX | 4.0.5 release and commit resolved; upstream describes the program as GPL. | Verify DOL and complete corresponding source, core/dependency and asset notices. |
| VBA GX | 3.0.6 release and commit resolved; upstream describes GPL licensing. | Verify DOL, source/dependency and asset notices. |
| Snes9x GX | 5.0.6 release and commit resolved. Its exact source file `source/snes9x/snes9x.h` identifies core version 1.61 and refers to the separate Snes9x license. | Verify DOL, core license for the embedded version, combined-work terms and complete source; do not assume the whole program is unrestricted GPL. |
| Not64 | Release 20260410 resolved; exact source tree includes GPLv2 license. Upstream release 20250202 describes data.iso as a FlippyDrive sample. | Match supplied DOL and additional files; review demo ROM, GCI and ISO provenance and component sources. |
| WiiStation | OSC recipe points to xjsxjs197/WiiSXRX_2022, not the later WiiStation fork. Release WiiStation_Ver3.2 and commit resolved; root LICENSE is GPLv3, with several separate dependency license files. | Match DOL, verify all component terms, source and assets; release API provides no asset digest. |
| Nintendont | DOL matches tracked loader/loader.dol at pinned commit. OSC pulls from master and substitutes a generic version string. The multidol component has GPLv2 and other components have their own notices. | Identify source actually used to build the DOL, verify all linked/embedded components and controller files. |
| Genesis Plus GX | DOL matches tracked builds/genplus_wii.dol at pinned commit. OSC combines an older 1.7.5-RC1 archive with a newer executable. Bundled license dated 2006–2013 differs from the current source license dated 2007–2026. Both prohibit commercial redistribution and require notices; modified-source redistribution requires complete source under the terms. | Reconcile old archive assets and current source/dependency license notices, confirm build/source provenance. |
| Homebrew Browser | OSC recipe references the fixed historical 0.3.9e ZIP. OSC fork has a matching version label in source/main.c but no matching build commit established. Supplied ZIP contains loop.ogg, loop.mod, illustrated guide, and settings. | Verify binary/source correspondence and independent permissions for music, images and documentation. |

## License texts

Verbatim upstream reference copies are preserved in [licenses/reference](../licenses/reference/), with exact origins listed in [licenses/README.md](../licenses/README.md). These are not a complete license bundle and do not replace the required source and component notices.

## Decision

No supplied archive is yet approved for public binary redistribution. The public desktop installer with local SD assembly remains the recommended distribution method while the evidence gaps persist. It can assemble all nine applications locally; no need to change the target systems. Do not publish the supplied binary collection or a public CI artifact containing it until the release checklist is satisfied.

For GPL obligations, consult the actual [GPLv2 section 3](https://www.gnu.org/licenses/old-licenses/gpl-2.0.html), [GPLv3 section 6](https://www.gnu.org/licenses/gpl-3.0.html) and [GNU GPL FAQ](https://www.gnu.org/licenses/gpl-faq.html). A tag, license copy or disclaimer alone does not demonstrate complete corresponding source. A source tree containing an identical tracked binary is not in itself proof of a reproducible build.
