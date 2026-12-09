# Distribution and licensing gate

The original builder, documentation and integration code use MIT. Each bundled application has its own license; MIT cannot relicense those binaries. Keep upstream notices intact. Before a public binary release, verify each upstream version, license, corresponding source availability and source-offer requirements, any noncommercial restrictions and bundled assets. Publish a source-only MIT repository until that review is done. A personal build is not permission to redistribute the binaries. The manual workflow is intended for a private repository and private build artifact, not public Releases.

No commercial games, BIOS, Nintendo firmware or cIOS are included. FAKEMOTE installation and actual per-emulator controller profiles need separate hardware validation. No preconfigured controller support is claimed.

## Current compliance records

- [Third-party notices](../THIRD_PARTY_NOTICES.md)
- [License records](../licenses/README.md)
- [Release checklist](RELEASE-CHECKLIST.md)
- [Audit of supplied archives](UPSTREAM-AUDIT.md)

Public binary distribution is not yet cleared. Use the existing source-only builder with local or direct upstream downloads. Keep binary archives and personal builds out of the public Git history, releases and CI artifacts until the checklist is complete.
