# Python installer v0.5.0 (Linux/macOS)

## Architecture

The installer reads the nine app IDs from apps.json, queries the official [Open Shop Channel catalog](https://hbb1.oscwii.org/api/v4/contents), downloads the archive URLs reported by that catalog, compares each size and advertised MD5 or SHA-256 checksum, and records the SHA-256 of every archive. All apps are staged locally before writing the user's destination. See [OSC API documentation](https://docs.oscwii.org/repository-manager/api/retrieving-contents).

The desktop interface uses Python Tkinter; no third-party Python packages are required. The CLI works without Tkinter. It supports creating a ZIP or writing to an existing empty directory. It does not format storage, choose a physical drive automatically, install system software or replace existing files. On write failure, the installer attempts to remove only files and directories it created; interruption or device failure can leave partial output. Always back up an existing SD card.

The --local option uses user-provided archives from the upstream directory instead of network downloads. Local inputs receive recorded SHA-256 hashes and ZIP/path checks but no online catalog checksum comparison.

## Offline mode (v0.4.2)

Select **Use existing ZIP files (offline)**, then either output button. Select the directory containing all nine ZIPs listed in [upstream](../upstream/README.md). No catalog lookup or network download is performed. Filenames are matched case-insensitively; one browser duplicate suffix such as `usbloader_gx (1).zip` is accepted if the exact name is absent. Missing or ambiguous archives are rejected before writing output. Local files receive ZIP/path checks and recorded SHA-256 values, not verified online checksums. Existing destinations are never overwritten.

## Distribution

Only our MIT integration code, launcher and documentation are published. All nine homebrew applications are fetched by the user's machine directly from the third-party distributor. Upstream license notices and original archive contents are retained. The installer does not add commercial ROMs or BIOS; upstream archives may include demo assets. The existing binary-release compliance checklist remains applicable if we ever publish a preassembled binary distribution.

## Validation

- Local mode tested with the nine supplied real archives: ZIP created and CRC validated.
- Direct output to an empty test directory produced nine boot.dol files.
- Nonempty SD target and existing ZIP target were rejected.
- All nine unit tests passed locally, including the four original archive tests and five installer tests covering a simulated online download, checksum mismatch, FAT path aliases, case collisions and nonempty destinations.
- Actual OSC network access could not be tested from the development environment because DNS resolution failed.
- Desktop GUI, physical SD media and Wii hardware behavior remain unverified. Python/Tk availability varies by platform.

Use `python -m unittest -v` to run the test suite. Versions 0.4.1 and 0.4.2 passed live download tests on GitHub Actions; v0.4.2 also passed the frozen offline fixture test. The Python installer remains available for Linux/macOS (Python 3.10+ and optional Tcl/Tk). Starting with v0.5.0 Windows has a separate [native shell installer](WINDOWS.md). No standalone executable is distributed. CI tests source directly; hardware and desktop GUI testing remain pending.
