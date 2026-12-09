# Public binary release checklist

Status: **NOT CLEARED** (2026-12-09). The v0.3.0 personal test package is not a public release. The public source-only project may be used with locally acquired upstream archives.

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

No disclaimer, checksum, private repository, or free price replaces permission or license compliance. Use a source-only publication and local build while this gate is incomplete. See [notices](../THIRD_PARTY_NOTICES.md) and [audit](UPSTREAM-AUDIT.md).
