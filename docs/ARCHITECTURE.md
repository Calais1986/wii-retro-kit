# Wii Retro Kit — architecture overview

The shared Python installer runs on Windows, Linux and macOS and prepares a FAT32 SD card or ZIP for an original Wii with Homebrew Channel already installed. Android is an optional usage example, not a requirement.

## Components

- Desktop launcher and installer interface.
- Application configuration and upstream acquisition, with offline ZIP support.
- Archive validation, isolated extraction and staging.
- SD directory or ZIP output with installation report.

The installer does not format storage, overwrite existing user files or modify Wii system software. Third-party Wii binaries are acquired locally, not bundled in public installer releases. See the [installer reference](INSTALLER.md), [user guide](USER-GUIDE.md), [distribution policy](DISTRIBUTION.md) and [upstream provenance](upstream-provenance.json).

Physical Wii and controller validation remains incomplete. Detailed engineering records are maintained separately.
