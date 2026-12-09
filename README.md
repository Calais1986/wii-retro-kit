# Wii Retro Kit — v0.2.0 (source project)

A platform-independent Homebrew SD distribution for original Nintendo Wii consoles with Homebrew Channel already installed. The intended deliverable is **Wii-Retro-Kit.zip**, containing actual upstream applications, not a platform-specific installer. This source archive does not yet contain that binary distribution.

## End-user installation (completed distribution only)

1. Download Wii-Retro-Kit.zip.
2. Extract its contents to the root of a FAT32 SD card.
3. With the Wii off, insert the SD card. Start the Homebrew Channel and select an app.

No PC or Android application is necessary once the binary package exists. An Android build example is in [examples/android](examples/android/README.md).

## Build the distribution

Run `python build_sd.py --output dist/Wii-Retro-Kit.zip` using Python 3 on any platform with Internet access. The builder fetches the app packages from Open Shop Channel, preserves their contents, checks archive paths and boot files, and writes a build manifest with SHA-256 digests. No output is produced if a download or extraction fails. To build using locally acquired upstream archives, use `--local /path/to/archives` (file names must match IDs in apps.json plus `.zip`). Use `--only` followed by app IDs for a smaller personal build.

A manual GitHub Actions workflow is included. In a **private** repository, enable Actions, select **Build personal Wii SD package**, and use **Run workflow**. After a successful run, download the build artifact and extract the inner Wii-Retro-Kit.zip to SD. The workflow is not a public release pipeline. No repository has been created and no remote workflow has been run.

## Applications

Homebrew Browser, USB Loader GX, Snes9x GX, FCE Ultra GX, VBA GX, Genesis Plus GX, Nintendont, Not64 and WiiStation. See apps.json for the sources. Versions currently follow upstream; pin and verify versions before a public release. The archive is intended to include apps/ and the directory structure for games/ROMs; paths may vary with the emulator. Controller profiles must be validated on the Wii before being bundled. No cIOS or console firmware changes are performed.

## Status and licenses

Local tests use synthetic ZIPs only. The creation environment could not resolve external download hosts, so real packages, configuration profiles and hardware behavior are unverified. MIT applies to the integration code, not the third-party apps. See [distribution policy](docs/DISTRIBUTION.md) before publishing binaries. The project includes no commercial games or BIOS.
