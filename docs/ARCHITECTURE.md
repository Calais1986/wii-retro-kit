# Wii Retro Kit — architecture

Reviewed 2026-12-09. Current published release: v0.5.3. Target architecture: approved upstream-first design; source migration and manifest consolidation are pending.

## Goals and boundaries

Prepare a FAT32 SD card for an original Wii with Homebrew Channel, with minimal effort for a non-expert user. Nine applications, one installer, online and offline input, SD or ZIP output. No console modification, formatting, new cIOS, WADs, firmware, FAKEMOTE or bundled commercial games/BIOS. Arcade expansion is deferred.

## Distribution

| Platform | Release asset | Entry point |
| --- | --- | --- |
| Windows x64 | Wii-Retro-Kit-Windows.zip | Start-Wii-Retro-Kit.bat |
| Linux/macOS | Wii-Retro-Kit-Linux-macOS.zip | python3 installer.py |

Windows includes official CPython 3.13.17 x64 and matching Tcl/Tk, in isolated mode; the BAT prefers the bundled runtime. Linux/macOS uses system Python 3.10+ and Tkinter. Shared standard-library Python code. No custom EXE, separate portable edition, user-side PowerShell or Windows Python installation. Official Python itself includes python.exe and DLLs. One permanent main branch, one current public release and two assets. Preserve historical tags.

## Logical architecture

```mermaid
flowchart TD
    W[Windows BAT and runtime] --> I[Shared Python installer]
    U[Linux/macOS Python] --> I
    I --> M[Application configuration]
    M --> S{Input mode}
    S -->|Online| D[Source resolver and downloader]
    S -->|Offline| L[User ZIP folder]
    D --> V[Integrity and ZIP validation]
    L --> V
    V -->|Online GUI failure| R[Retry / Local ZIP / Skip / Cancel]
    R -->|Retry| D
    R -->|Local ZIP| V
    R -->|Skip| N[Next application]
    V -->|Valid| T[Isolated extraction and staging]
    T --> N
    N -->|More apps| S
    N -->|Finished| P[Publish ZIP or empty SD folder]
    P --> O[SD layout and report]
```

| Component | Current implementation |
| --- | --- |
| Entry points | Start-Wii-Retro-Kit.bat; installer.py main() |
| Presentation | gui(): Tk main thread, worker thread, event queue for progress and recovery |
| Configuration | apps.json (IDs), installer.py OFFICIAL_RELEASES (direct pins) |
| Acquisition | receive(), official_release(), verified_download() |
| Validation | validate_paths(), build_sd.py unpack() |
| Orchestration | stage_apps(), prepare(), publish() |
| Windows packaging | packaging/build_portable.py (internal name only) |
| CI | .github/workflows/test-source.yml |

## Source strategy: deployed versus target

**Decision:** developer-owned sources first; reviewed OSC fallback only if necessary. v0.5.3 does not yet automatically switch between official and OSC sources. Four apps use pinned official release archives, five use OSC v4.

| Application | v0.5.3 source | Target primary / pending work |
| --- | --- | --- |
| USB Loader GX | GitHub 4.0 r1283 | Same; move pin into manifest |
| Snes9x GX | GitHub 5.0.6 Wii ZIP | Same |
| FCE Ultra GX | GitHub 4.0.5 Wii ZIP | Same |
| Visual Boy Advance GX | GitHub 3.0.6 Wii ZIP | Same |
| Not64 | OSC v4 | Official 20260410 release; inspect layout and demo assets |
| WiiStation | OSC v4 | xjsxjs197/WiiSXRX_2022 3.2 release; establish SHA-256 and inspect layout |
| Nintendont | OSC v4 | FIX94 pinned tracked DOL; validate companion metadata/icon/controller files |
| Genesis Plus GX | OSC v4 | ekeeke pinned tracked DOL; validate companion files and paths |
| Homebrew Browser | OSC v4 | Developer 0.3.9e archive candidate; establish digest and validate layout |

See [provenance](upstream-provenance.json). Candidate URLs are evidence, not proof of working installation. Do not select Wii U, GameCube or channel-installer packages.

### Target manifest contract (not implemented)

Consolidate in apps.json: stable app ID, name, supported systems, pinned version/commit, ordered sources (provider, exact URL, type ZIP or file set, expected size, SHA-256, allowed redirect hosts), installation mappings and required boot path. A file set describes individually verified boot.dol, meta.xml, icon.png and companion files. OSC fallback uses its own slug and independently advertised digest. Never reuse the digest of a differently packaged archive. Record whether a digest is upstream-published or locally reviewed; neither is a signature. A missing digest requires review and an established pin before automatic use, or a trusted manual ZIP. Do not silently bypass verification.

## Acquisition lifecycle

v0.5.3 streams archives in 1 MiB chunks to a uniquely owned upstream/download-*/<app-id>.zip path beside the installer. Catalog JSON is bounded at 16 MiB. Archive and expanded size limit is 256 MiB per archive. OSC retries transfer/checksum mismatches up to four times with fresh catalog metadata. Official downloads have one attempt per user retry.

Verify complete archive, FAT-safe paths, absolute paths/traversal, aliases, case collisions, symlinks, expansion limits, executable presence and CRC via extraction. Extract into an isolated system temporary directory, check conflicts with common stage, merge. Delete only installer-owned ZIPs after extraction or handled failures. Manual ZIPs are never deleted or overwritten. Forced interruption may leave installer-owned temporary files; no persistent cache.

## Recovery and output

Online GUI: Retry, Select local ZIP, Skip application, Cancel build. Invalid replacement returns to recovery. Skip retains successful apps and records omission. All skipped or canceled builds produce no completed output. Offline mode requires all nine valid archives; CLI is strict. Target resolver tries the next reviewed source before prompting, without silently substituting versions.

Final output is a new ZIP or existing empty directory. Exclusive file creation and best-effort rollback; device failure or forced interruption can leave partial output. Never erase existing content. Shared game directories are created even when apps are skipped. wii-retro-manifest.json records ID, status, source/input, observed SHA-256, verification flags, boot files or skip reason. WII-RETRO-README.txt lists skipped and manually supplied replacements. Manual inputs receive structural checks but are not upstream-verified. Checksums do not prove executable safety or hardware compatibility.

## Release and next milestone

Required: unit tests, offline fixtures Windows/Linux/macOS and Windows GUI smoke test. Live upstream checks are diagnostic; inspect results separately. No public Wii binaries or personal builds. Keep README overview separate from detailed tutorial. Do not replace existing release assets for docs-only edits.

Next: validate five remaining primary sources and layouts, consolidate manifest, implement reviewed fallback and tests, verify each live source independently, test actual Wii hardware where possible, then publish the next stable two-asset release. No installer code changes are included in this documentation revision.
