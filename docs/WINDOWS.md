# Windows graphical installer

Windows 10/11 with built-in Windows PowerShell 5.1 and .NET Framework. No Python, administrator access, or custom EXE is needed.

1. Extract the Windows release ZIP.
2. Double-click Start-Wii-Retro-Kit.bat.
3. In the Windows Forms window choose **Download automatically** or **Use existing ZIP files (offline)**. Browse to your folder with the nine ZIPs if offline (see [upstream list](../upstream/README.md)).
4. Click **Create ZIP** or **Prepare SD card**. Choose the destination, confirm and follow the progress log. The worker runs without blocking the interface.
5. Extract the resulting ZIP to the root of a FAT32 SD, if applicable. Safely eject and open Homebrew Channel on the Wii.

Command line examples (from cmd.exe):

    Start-Wii-Retro-Kit.bat -Mode Zip -Destination "C:\Users\Public\Wii-Retro-Kit.zip"
    Start-Wii-Retro-Kit.bat -Mode Zip -Destination "C:\Users\Public\Wii-Retro-Kit.zip" -Local "C:\Downloads\upstream"
    Start-Wii-Retro-Kit.bat -Mode SD -Destination "E:\"

The launcher requests RemoteSigned for its own PowerShell process only. It never uses Bypass or changes system/user policy. An unsigned downloaded script may be blocked; review the source and verify the download before using Windows Properties > Unblock on the specific trusted ZIP or script, if permitted. Group Policy restrictions take precedence; contact your administrator if applicable. See [Microsoft execution policies](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_execution_policies?view=powershell-5.1). Windows can still display security warnings.

No formatting or overwriting. Online inputs are checked against OSC v4 catalog metadata; local archives are hashed and validated structurally. All content is staged before output. Back up your SD first. No cIOS or NAND modification is performed by the installer. Controller behavior and physical Wii compatibility require hardware testing.
