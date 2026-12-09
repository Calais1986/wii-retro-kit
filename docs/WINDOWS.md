# Windows shell installer

Windows 10/11 with built-in Windows PowerShell 5.1 and .NET Framework. No Python, administrator access, or custom EXE is needed.

1. Extract the Windows release ZIP.
2. Double-click Start-Wii-Retro-Kit.bat.
3. Choose 1 to download automatically or 2 to reuse the nine local ZIPs (see [upstream list](../upstream/README.md)).
4. Choose 1 to create a ZIP or 2 to prepare an empty SD card. Enter the full destination path and confirm with y.
5. Extract the resulting ZIP to the root of a FAT32 SD, if applicable. Safely eject and open Homebrew Channel on the Wii.

Command line examples (from cmd.exe):

    Start-Wii-Retro-Kit.bat -Mode Zip -Destination "C:\Users\Public\Wii-Retro-Kit.zip"
    Start-Wii-Retro-Kit.bat -Mode Zip -Destination "C:\Users\Public\Wii-Retro-Kit.zip" -Local "C:\Downloads\upstream"
    Start-Wii-Retro-Kit.bat -Mode SD -Destination "E:\"

The launcher requests RemoteSigned for its own PowerShell process only. It never uses Bypass or changes system/user policy. An unsigned downloaded script may be blocked; review the source and verify the download before using Windows Properties > Unblock on the specific trusted ZIP or script, if permitted. Group Policy restrictions take precedence; contact your administrator if applicable. See [Microsoft execution policies](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_execution_policies?view=powershell-5.1). Windows can still display security warnings.

No formatting or overwriting. Online inputs are checked against OSC v4 catalog metadata; local archives are hashed and validated structurally. All content is staged before output. Back up your SD first. No cIOS or NAND modification is performed by the installer. Controller behavior and physical Wii compatibility require hardware testing.
