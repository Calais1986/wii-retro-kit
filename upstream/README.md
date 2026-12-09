Automatic downloads use temporary subfolders in this directory and are removed after extraction or handled errors. Manually supplied archives in this directory are never overwritten or deleted.

# Upstream application packages

Place the original, unextracted ZIP archives in this directory **on your own computer** for a local build. Do not upload unreviewed archives to the public repository. Local archives are excluded by `.gitignore`. Filenames are case-sensitive and must match the IDs in [apps.json](../apps.json).

| Filename | Official package page |
| --- | --- |
| `homebrew_browser.zip` | [Homebrew Browser](https://oscwii.org/library/app/homebrew_browser) |
| `usbloader_gx.zip` | [USB Loader GX](https://oscwii.org/library/app/usbloader_gx) |
| `snes9xgx.zip` | [Snes9x GX](https://oscwii.org/library/app/snes9xgx) |
| `fceugx.zip` | [FCE Ultra GX](https://oscwii.org/library/app/fceugx) |
| `vbagx.zip` | [Visual Boy Advance GX](https://oscwii.org/library/app/vbagx) |
| `genplus-gx.zip` | [Genesis Plus GX](https://oscwii.org/library/app/genplus-gx) |
| `Nintendont.zip` | [Nintendont](https://oscwii.org/library/app/Nintendont) |
| `not64.zip` | [Not64](https://oscwii.org/library/app/not64) |
| `WiiStation.zip` | [WiiStation](https://oscwii.org/library/app/WiiStation) |

From the repository root:

```sh
python build_sd.py --local upstream --output dist/Wii-Retro-Kit.zip
```

All nine archives are required for a complete build; use `--only` with the available app IDs for a partial build. Archives must contain the original SD directory layout, including an executable under `apps/<app>/`.

**Public repository:** keep unreviewed binaries local or in private storage until their individual redistribution requirements have been checked. Preserve notices, record exact versions and obtain corresponding source where required. MIT covers our integration code, not third-party applications. No commercial games, BIOS or Nintendo firmware here. See [distribution policy](../docs/DISTRIBUTION.md), [third-party notices](../THIRD_PARTY_NOTICES.md) and [release checklist](../docs/RELEASE-CHECKLIST.md).
