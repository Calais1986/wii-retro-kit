# Release checklist

## A. Desktop installer — next release

Current published version: v0.5.3. Complete for the next version, not for docs-only edits.

- [ ] Scope frozen; architecture and version documented; one shared installer.
- [ ] Exact upstream sources, versions, digests and layout mappings reviewed.
- [ ] Unit tests pass: integrity, archive paths, offline, retry/replacement/skip/cancel and cleanup.
- [ ] Offline fixture passes on Windows, Linux and macOS.
- [ ] Windows bundled runtime and GUI smoke test pass; official runtime checksum and notices included.
- [ ] Live source diagnostics reviewed per app; failures disclosed and recovery tested.
- [ ] User and physical Wii/controller tests recorded separately; CI is not hardware validation.
- [ ] Windows ZIP contains BAT/runtime; Linux/macOS ZIP contains neither.
- [ ] No Wii program archives, personal SD packages, commercial games or BIOS in release assets.
- [ ] README overview, separate tutorial and architecture match deployed behavior.
- [ ] Publish one version with two named ZIPs; verify links before retiring older public release pages.
- [ ] Main remains the only permanent branch; preserve history in tags.

## B. Separate Wii binary redistribution gate

Status: **NOT CLEARED** (2026-12-09). The v0.3.0 personal test package is not a public release. The current desktop installer may be used with locally acquired or direct upstream archives. This gate concerns preassembled Wii application binaries, not the published desktop installer.

For each of the nine applications:

- [ ] Verify archive origin and authenticity; record exact version and SHA-256.
- [ ] Identify immutable corresponding source revision(s), dependencies, patches and scripts needed to build the distributed version.
- [ ] Review exact license terms and all applicable copyright notices.
- [ ] Preserve required license texts and notices alongside binaries.
- [ ] Provide complete corresponding source in the manner required by applicable GPL terms, including ongoing access; do not rely on an unverified moving branch.
- [ ] Check graphics, music, data files, documentation, demos and other non-code assets separately.
- [ ] Respect applicable noncommercial restrictions without imposing them on GPL-covered programs or original MIT code.
- [ ] Obtain permission for unclear components or exclude them from public distribution.
- [ ] Record reviewer/date and decision per archive.

Package-wide:

- [x] Record supplied archive hashes and reported versions.
- [x] Check supplied archives and basic executable structure.
- [x] Assemble personal SD test package.
- [ ] Complete per-app rights review.
- [ ] Test all applications and controller configurations on original Wii.
- [ ] Confirm no unauthorized commercial ROMs, BIOS or proprietary firmware.
- [ ] Include complete release-specific notices, license texts and source access information.
- [ ] Approve the release contents before publishing binaries, including GitHub Releases and public CI artifacts.

No disclaimer, checksum, private repository, or free price replaces permission or license compliance. Use the current desktop installer and local SD assembly while this gate is incomplete. See [notices](../THIRD_PARTY_NOTICES.md) and [audit](UPSTREAM-AUDIT.md).
