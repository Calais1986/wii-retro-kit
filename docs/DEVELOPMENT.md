# Development

One main branch and one release per version, with two platform packages. No separate executable, shell, or portable editions. Windows includes the official embeddable Python runtime plus matching Tk; Linux/macOS uses system Python. One shared installer and manifest. CI scripts may use platform tooling, but users never need PowerShell.

Pinned official Wii release assets for USB Loader GX, VBA GX, Snes9x GX and FCE Ultra GX are verified by SHA-256 and size. Other apps use OSC v4 with integrity checks and bounded retries. Do not bypass a failing hash for automatically downloaded files. The GUI offers explicit recovery (retry, trusted local ZIP, skip, cancel). CLI remains strict. All live downloads, offline ZIP build and Windows GUI smoke test must pass before publishing.

Historical source tags remain. Arcade expansion (13 apps) is not part of this release; retain its manifest and controller research for future integration. The working nine-app release comes first.

See the licensing, provenance and release checklist documents in this folder. Third-party Wii binaries remain upstream-only.
