# Wii Retro Kit v0.5.0 - MIT. Windows PowerShell 5.1.
[CmdletBinding()]
param(
    [ValidateSet('Zip','SD')][string]$Mode,
    [string]$Destination,
    [string]$Local,
    [switch]$GuiWorker,
    [switch]$GuiSmokeTest
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 2
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
$InstallerPath = $PSCommandPath
$Limit = 256MB
$Catalog = 'https://hbb1.oscwii.org/api/v4/contents'
$Apps = @((Get-Content -LiteralPath (Join-Path $PSScriptRoot 'apps.json') -Raw | ConvertFrom-Json))
$Dirs = @('wbfs','games','snes9xgx/roms','snes9xgx/saves','fceugx/roms','fceugx/saves','vbagx/roms','vbagx/saves','genplus/roms','genplus/bios','not64/roms','wiisxrx/isos','wiisxrx/bios')

function Write-Status([string]$Message) {
    Write-Host $Message
    if ($GuiWorker -and $env:WRK_PROGRESS) {
        [IO.File]::AppendAllText($env:WRK_PROGRESS,$Message + [Environment]::NewLine,[Text.UTF8Encoding]::new($false))
    }
}

function Get-RemoteFile([string]$Url,[string]$Path,[long]$Maximum) {
    $uri = [Uri]$Url
    if ($uri.Scheme -ne 'https' -or $uri.Host -ne 'hbb1.oscwii.org' -or $uri.UserInfo -or $uri.Port -ne 443) {
        throw "Unexpected download URL: $Url"
    }
    $request = [Net.HttpWebRequest]::Create($uri)
    $request.AllowAutoRedirect = $false
    $request.Timeout = 60000
    $request.ReadWriteTimeout = 60000
    $request.UserAgent = 'WiiRetroKit/0.5.0'
    $request.CachePolicy = [Net.Cache.RequestCachePolicy]::new([Net.Cache.RequestCacheLevel]::NoCacheNoStore)
    $request.Headers['Cache-Control'] = 'no-cache'
    $response = $request.GetResponse()
    try {
        if ([int]$response.StatusCode -ne 200 -or $response.ContentLength -gt $Maximum) { throw 'Unexpected HTTP status or size' }
        $inputStream = $response.GetResponseStream()
        $output = [IO.File]::Open($Path,[IO.FileMode]::CreateNew)
        try {
            $buffer = New-Object byte[] 65536
            [long]$total = 0
            while (($n = $inputStream.Read($buffer,0,$buffer.Length)) -gt 0) {
                $total += $n
                if ($total -gt $Maximum) { throw 'Download exceeds size limit' }
                $output.Write($buffer,0,$n)
            }
        } finally { $output.Dispose(); $inputStream.Dispose() }
    } finally { $response.Dispose() }
}

function Get-LocalArchives([string]$Folder) {
    $files = @(Get-ChildItem -LiteralPath $Folder -File -Force | Where-Object { -not ($_.Attributes -band [IO.FileAttributes]::ReparsePoint) })
    $result = @{}
    foreach ($app in $Apps) {
        $matches = @($files | Where-Object { $_.Name -ieq ($app.id + '.zip') })
        if ($matches.Count -eq 0) {
            $pattern = '^' + [regex]::Escape($app.id) + ' \(\d+\)\.zip$'
            $matches = @($files | Where-Object { $_.Name -match $pattern })
        }
        if ($matches.Count -ne 1) { throw "Missing or ambiguous archive: $($app.id).zip" }
        $result[$app.id] = $matches[0].FullName
    }
    return $result
}

function Expand-SafeArchive([string]$Archive,[string]$Stage,[hashtable]$Seen) {
    if ((Get-Item -LiteralPath $Archive).Length -gt $Limit) { throw 'Archive exceeds size limit' }
    $zip = [IO.Compression.ZipFile]::OpenRead($Archive)
    try {
        [long]$total = 0
        $boots = New-Object 'System.Collections.Generic.List[string]'
        $inside = @{}
        foreach ($entry in $zip.Entries) {
            $total += $entry.Length
            if ($total -gt $Limit) { throw 'Expanded archive exceeds size limit' }
            $name = $entry.FullName.Replace('\','/')
            $directory = $name.EndsWith('/')
            $name = $name.TrimEnd('/')
            if ($name.StartsWith('__MACOSX/')) { continue }
            if (-not $name -or $name.StartsWith('/') -or ($name -match '[\x00-\x1f<>:"|?*]')) { throw "Unsafe archive path: $name" }
            $parts = $name.Split('/')
            for ($i=0; $i -lt $parts.Count; $i++) {
                $part = $parts[$i]
                if (-not $part -or $part -eq '.' -or $part -eq '..' -or $part -ne $part.TrimEnd([char[]]' .') -or $part -match '^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(\.|$)') { throw "Unsafe archive path: $name" }
                $prefix = ($parts[0..$i] -join '/')
                if ($Seen.ContainsKey($prefix) -and $Seen[$prefix] -cne $prefix) { throw "Case collision: $name" }
                $Seen[$prefix] = $prefix
            }
            if ($entry.PSObject.Properties['ExternalAttributes'] -and (($entry.ExternalAttributes -shr 16) -band 0xF000) -eq 0xA000) { throw "Symlink not allowed: $name" }
            if ($inside.ContainsKey($name)) { throw "Duplicate archive path: $name" }
            $inside[$name] = $true
            $target = Join-Path $Stage ($name.Replace('/','\'))
            if ($directory) { [void][IO.Directory]::CreateDirectory($target); continue }
            [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($target))
            $stream = $entry.Open()
            try {
                if ([IO.File]::Exists($target)) {
                    $sha = [Security.Cryptography.SHA256]::Create()
                    try {
                        $incoming = [BitConverter]::ToString($sha.ComputeHash($stream)).Replace('-','')
                        $existing = (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash
                        if ($incoming -ne $existing) { throw "Archive conflict: $name" }
                    } finally { $sha.Dispose() }
                } else {
                    $out = [IO.File]::Open($target,[IO.FileMode]::CreateNew)
                    try { $stream.CopyTo($out) } finally { $out.Dispose() }
                    if ((Get-Item -LiteralPath $target).Length -ne $entry.Length) { throw "Invalid extracted length: $name" }
                }
            } finally { $stream.Dispose() }
            if ($name -match '^apps/[^/]+/boot\.(dol|elf)$') { $boots.Add($name) }
        }
        if ($boots.Count -eq 0) { throw 'No Homebrew boot executable found' }
        return $boots.ToArray()
    } finally { $zip.Dispose() }
}

function Assert-Destination([string]$Target,[string]$Kind) {
    if ($Kind -eq 'SD') {
        if (-not [IO.Directory]::Exists($Target)) { throw 'Choose an existing empty SD card or folder.' }
        $item = Get-Item -LiteralPath $Target -Force
        if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or @(Get-ChildItem -LiteralPath $Target -Force).Count) { throw 'Destination is not empty or is a link. Nothing will be overwritten.' }
    } elseif ((Test-Path -LiteralPath $Target) -or -not [IO.Directory]::Exists([IO.Path]::GetDirectoryName($Target))) {
        throw 'Choose a new ZIP filename in an existing folder.'
    }
}

function Write-OutputPackage([string]$Stage,[string]$Target,[string]$Kind) {
    Assert-Destination $Target $Kind
    $created = New-Object 'System.Collections.Generic.List[string]'
    try {
        if ($Kind -eq 'Zip') {
            $stream = [IO.File]::Open($Target,[IO.FileMode]::CreateNew)
            $created.Add($Target)
            try {
                $zip = [IO.Compression.ZipArchive]::new($stream,[IO.Compression.ZipArchiveMode]::Create,$true)
                try {
                    foreach ($p in Get-ChildItem -LiteralPath $Stage -Recurse -Force) {
                        $relative = $p.FullName.Substring($Stage.Length + 1).Replace('\','/')
                        if ($p.PSIsContainer) { [void]$zip.CreateEntry($relative + '/') }
                        else { [void][IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip,$p.FullName,$relative) }
                    }
                } finally { $zip.Dispose() }
            } finally { $stream.Dispose() }
        } else {
            foreach ($p in Get-ChildItem -LiteralPath $Stage -Recurse -Force | Sort-Object { $_.FullName.Length }) {
                $dest = Join-Path $Target $p.FullName.Substring($Stage.Length + 1)
                if ($p.PSIsContainer) {
                    if (Test-Path -LiteralPath $dest) { throw "Destination conflict: $dest" }
                    [void][IO.Directory]::CreateDirectory($dest)
                    $created.Add($dest)
                } else {
                    $out = [IO.File]::Open($dest,[IO.FileMode]::CreateNew)
                    $created.Add($dest)
                    try {
                        $source = [IO.File]::OpenRead($p.FullName)
                        try { $source.CopyTo($out) } finally { $source.Dispose() }
                    } finally { $out.Dispose() }
                }
            }
        }
    } catch {
        for ($i=$created.Count-1; $i -ge 0; $i--) {
            try {
                if ([IO.Directory]::Exists($created[$i])) { [IO.Directory]::Delete($created[$i],$false) }
                else { [IO.File]::Delete($created[$i]) }
            } catch { Write-Warning "Could not remove partial output: $($created[$i])" }
        }
        throw
    }
}

function Get-VerifiedArchive($App,[string]$Temp) {
    $archive = Join-Path $Temp ($App.id + '.zip')
    $metadata = Join-Path $Temp 'catalog-current.json'
    for ($attempt=1; $attempt -le 3; $attempt++) {
        Remove-Item -LiteralPath $metadata,$archive -Force -ErrorAction SilentlyContinue
        Get-RemoteFile $Catalog $metadata 16MB
        $entries = @((Get-Content -LiteralPath $metadata -Raw | ConvertFrom-Json))
        $matches = @($entries | Where-Object { $_.slug -ieq $App.id })
        if ($matches.Count -ne 1) { throw "Missing or ambiguous OSC app: $($App.id)" }
        $asset = $matches[0].assets.archive
        Get-RemoteFile $asset.url $archive $Limit
        $expected = [string]$asset.hash
        if ($expected -match '^[a-fA-F0-9]{32}([string]$Kind,[string]$Target,[string]$Folder) {
    $Target = [IO.Path]::GetFullPath($Target)
    Assert-Destination $Target $Kind
    $temp = Join-Path ([IO.Path]::GetTempPath()) ('wii-retro-' + [Guid]::NewGuid().ToString('N'))
    [void][IO.Directory]::CreateDirectory($temp)
    $stage = Join-Path $temp 'sd'
    [void][IO.Directory]::CreateDirectory($stage)
    $seen = @{}
    $report = @()
    try {
        if ($Folder) { $localFiles = Get-LocalArchives $Folder; Write-Status 'Offline: local ZIP files' }
        else {
            Write-Status 'Online: Open Shop Channel'
            [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        }
        $i = 0
        foreach ($app in $Apps) {
            $i++
            Write-Status "[$i/$($Apps.Count)] $($app.name)"
            $verified = $false
            $url = $app.url
            if ($Folder) { $archive = $localFiles[$app.id] }
            else {
                $downloaded = Get-VerifiedArchive $app $temp
                $archive = $downloaded.path
                $url = $downloaded.url
                $verified = $true
            }
            $boots = @(Expand-SafeArchive $archive $stage $seen)
            $report += [pscustomobject]@{ id=$app.id; url=$url; sha256=(Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash.ToLowerInvariant(); osc_checksum_verified=$verified; boot_files=$boots }
        }
        foreach ($dir in $Dirs) { [void][IO.Directory]::CreateDirectory((Join-Path $stage $dir)) }
        $utf8 = New-Object Text.UTF8Encoding($false)
        [IO.File]::WriteAllText((Join-Path $stage 'wii-retro-manifest.json'),(ConvertTo-Json -InputObject @($report) -Depth 6),$utf8)
        [IO.File]::WriteAllText((Join-Path $stage 'WII-RETRO-README.txt'),'Personal SD build. Third-party licenses apply. No commercial games, BIOS or firmware intentionally added. Upstream packages may contain demo assets. No system modifications by this installer.',$utf8)
        Write-Status 'All archives staged. Writing output...'
        Write-OutputPackage $stage $Target $Kind
        Write-Status "Done: $Target"
    } finally { Remove-Item -LiteralPath $temp -Recurse -Force -ErrorAction SilentlyContinue }
}

try {
    if (-not $Mode) {
        Write-Host '=== Wii Retro Kit 0.5.0 ===' -ForegroundColor Cyan
        Write-Host '1. Download automatically'
        Write-Host '2. Use existing ZIP files (offline)'
        Write-Host '0. Exit'
        $choice = Read-Host 'Source'
        if ($choice -eq '0') { exit 0 }
        if ($choice -eq '2') { $Local = (Read-Host 'Folder with nine ZIPs').Trim('"') }
        elseif ($choice -ne '1') { throw 'Invalid source selection' }
        if ($choice -eq '2' -and -not $Local) { throw 'Local folder required' }
        Write-Host '1. Create ZIP'
        Write-Host '2. Prepare empty SD card'
        $choice = Read-Host 'Output'
        if ($choice -eq '1') { $Mode='Zip' }
        elseif ($choice -eq '2') { $Mode='SD' }
        else { throw 'Invalid output selection' }
        $Destination = (Read-Host 'Destination path (new ZIP or empty SD folder)').Trim('"')
        if (-not $Destination) { throw 'Destination required' }
        if ((Read-Host "Prepare $Destination without overwriting existing files? [y/N]") -ine 'y') { exit 0 }
    }
    if (-not $Destination) { throw 'Destination required' }
    Invoke-Prepare $Mode $Destination $Local
    exit 0
} catch {
    Write-Host ("Error: " + $_.Exception.Message) -ForegroundColor Red
    exit 1
}
) { $algorithm = 'MD5' }
        elseif ($expected -match '^[a-fA-F0-9]{64}([string]$Kind,[string]$Target,[string]$Folder) {
    $Target = [IO.Path]::GetFullPath($Target)
    Assert-Destination $Target $Kind
    $temp = Join-Path ([IO.Path]::GetTempPath()) ('wii-retro-' + [Guid]::NewGuid().ToString('N'))
    [void][IO.Directory]::CreateDirectory($temp)
    $stage = Join-Path $temp 'sd'
    [void][IO.Directory]::CreateDirectory($stage)
    $seen = @{}
    $report = @()
    try {
        if ($Folder) { $localFiles = Get-LocalArchives $Folder; Write-Status 'Offline: local ZIP files' }
        else {
            Write-Status 'Online: Open Shop Channel'
            [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
            $catalogFile = Join-Path $temp 'catalog.json'
            Get-RemoteFile $Catalog $catalogFile 16MB
            $index = @{}
            foreach ($entry in @((Get-Content -LiteralPath $catalogFile -Raw | ConvertFrom-Json))) { $index[$entry.slug] = $entry }
        }
        $i = 0
        foreach ($app in $Apps) {
            $i++
            Write-Status "[$i/$($Apps.Count)] $($app.name)"
            $verified = $false
            $url = $app.url
            if ($Folder) { $archive = $localFiles[$app.id] }
            else {
                if (-not $index.ContainsKey($app.id)) { throw "Missing OSC app: $($app.id)" }
                $asset = $index[$app.id].assets.archive
                $url = $asset.url
                $archive = Join-Path $temp ($app.id + '.zip')
                Get-RemoteFile $url $archive $Limit
                $expected = [string]$asset.hash
                if ($expected -match '^[a-fA-F0-9]{32}$') { $algorithm = 'MD5' }
                elseif ($expected -match '^[a-fA-F0-9]{64}$') { $algorithm = 'SHA256' }
                else { throw 'Unexpected OSC checksum format' }
                if ((Get-Item -LiteralPath $archive).Length -ne [long]$asset.size -or (Get-FileHash -LiteralPath $archive -Algorithm $algorithm).Hash -ine $expected) { throw "Checksum/size mismatch: $($app.id)" }
                $verified = $true
            }
            $boots = @(Expand-SafeArchive $archive $stage $seen)
            $report += [pscustomobject]@{ id=$app.id; url=$url; sha256=(Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash.ToLowerInvariant(); osc_checksum_verified=$verified; boot_files=$boots }
        }
        foreach ($dir in $Dirs) { [void][IO.Directory]::CreateDirectory((Join-Path $stage $dir)) }
        $utf8 = New-Object Text.UTF8Encoding($false)
        [IO.File]::WriteAllText((Join-Path $stage 'wii-retro-manifest.json'),(ConvertTo-Json -InputObject @($report) -Depth 6),$utf8)
        [IO.File]::WriteAllText((Join-Path $stage 'WII-RETRO-README.txt'),'Personal SD build. Third-party licenses apply. No commercial games, BIOS or firmware intentionally added. Upstream packages may contain demo assets. No system modifications by this installer.',$utf8)
        Write-Status 'All archives staged. Writing output...'
        Write-OutputPackage $stage $Target $Kind
        Write-Status "Done: $Target"
    } finally { Remove-Item -LiteralPath $temp -Recurse -Force -ErrorAction SilentlyContinue }
}

try {
    if (-not $Mode) {
        Write-Host '=== Wii Retro Kit 0.5.0 ===' -ForegroundColor Cyan
        Write-Host '1. Download automatically'
        Write-Host '2. Use existing ZIP files (offline)'
        Write-Host '0. Exit'
        $choice = Read-Host 'Source'
        if ($choice -eq '0') { exit 0 }
        if ($choice -eq '2') { $Local = (Read-Host 'Folder with nine ZIPs').Trim('"') }
        elseif ($choice -ne '1') { throw 'Invalid source selection' }
        if ($choice -eq '2' -and -not $Local) { throw 'Local folder required' }
        Write-Host '1. Create ZIP'
        Write-Host '2. Prepare empty SD card'
        $choice = Read-Host 'Output'
        if ($choice -eq '1') { $Mode='Zip' }
        elseif ($choice -eq '2') { $Mode='SD' }
        else { throw 'Invalid output selection' }
        $Destination = (Read-Host 'Destination path (new ZIP or empty SD folder)').Trim('"')
        if (-not $Destination) { throw 'Destination required' }
        if ((Read-Host "Prepare $Destination without overwriting existing files? [y/N]") -ine 'y') { exit 0 }
    }
    if (-not $Destination) { throw 'Destination required' }
    Invoke-Prepare $Mode $Destination $Local
    exit 0
} catch {
    Write-Host ("Error: " + $_.Exception.Message) -ForegroundColor Red
    exit 1
}
) { $algorithm = 'SHA256' }
        else { throw 'Unexpected OSC checksum format' }
        $actual = (Get-FileHash -LiteralPath $archive -Algorithm $algorithm).Hash
        $size = (Get-Item -LiteralPath $archive).Length
        if ($size -eq [long]$asset.size -and $actual -ieq $expected) {
            return @{ path=$archive; url=$asset.url }
        }
        Write-Status "OSC checksum/size mismatch; refreshing metadata ($attempt/3). Expected size $($asset.size), received $size."
        if ($attempt -lt 3) { Start-Sleep -Seconds 2 }
    }
    throw "OSC archive failed checksum verification: $($App.id). No output created."
}

function Invoke-Prepare([string]$Kind,[string]$Target,[string]$Folder) {
    $Target = [IO.Path]::GetFullPath($Target)
    Assert-Destination $Target $Kind
    $temp = Join-Path ([IO.Path]::GetTempPath()) ('wii-retro-' + [Guid]::NewGuid().ToString('N'))
    [void][IO.Directory]::CreateDirectory($temp)
    $stage = Join-Path $temp 'sd'
    [void][IO.Directory]::CreateDirectory($stage)
    $seen = @{}
    $report = @()
    try {
        if ($Folder) { $localFiles = Get-LocalArchives $Folder; Write-Status 'Offline: local ZIP files' }
        else {
            Write-Status 'Online: Open Shop Channel'
            [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
            $catalogFile = Join-Path $temp 'catalog.json'
            Get-RemoteFile $Catalog $catalogFile 16MB
            $index = @{}
            foreach ($entry in @((Get-Content -LiteralPath $catalogFile -Raw | ConvertFrom-Json))) { $index[$entry.slug] = $entry }
        }
        $i = 0
        foreach ($app in $Apps) {
            $i++
            Write-Status "[$i/$($Apps.Count)] $($app.name)"
            $verified = $false
            $url = $app.url
            if ($Folder) { $archive = $localFiles[$app.id] }
            else {
                if (-not $index.ContainsKey($app.id)) { throw "Missing OSC app: $($app.id)" }
                $asset = $index[$app.id].assets.archive
                $url = $asset.url
                $archive = Join-Path $temp ($app.id + '.zip')
                Get-RemoteFile $url $archive $Limit
                $expected = [string]$asset.hash
                if ($expected -match '^[a-fA-F0-9]{32}$') { $algorithm = 'MD5' }
                elseif ($expected -match '^[a-fA-F0-9]{64}$') { $algorithm = 'SHA256' }
                else { throw 'Unexpected OSC checksum format' }
                if ((Get-Item -LiteralPath $archive).Length -ne [long]$asset.size -or (Get-FileHash -LiteralPath $archive -Algorithm $algorithm).Hash -ine $expected) { throw "Checksum/size mismatch: $($app.id)" }
                $verified = $true
            }
            $boots = @(Expand-SafeArchive $archive $stage $seen)
            $report += [pscustomobject]@{ id=$app.id; url=$url; sha256=(Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash.ToLowerInvariant(); osc_checksum_verified=$verified; boot_files=$boots }
        }
        foreach ($dir in $Dirs) { [void][IO.Directory]::CreateDirectory((Join-Path $stage $dir)) }
        $utf8 = New-Object Text.UTF8Encoding($false)
        [IO.File]::WriteAllText((Join-Path $stage 'wii-retro-manifest.json'),(ConvertTo-Json -InputObject @($report) -Depth 6),$utf8)
        [IO.File]::WriteAllText((Join-Path $stage 'WII-RETRO-README.txt'),'Personal SD build. Third-party licenses apply. No commercial games, BIOS or firmware intentionally added. Upstream packages may contain demo assets. No system modifications by this installer.',$utf8)
        Write-Status 'All archives staged. Writing output...'
        Write-OutputPackage $stage $Target $Kind
        Write-Status "Done: $Target"
    } finally { Remove-Item -LiteralPath $temp -Recurse -Force -ErrorAction SilentlyContinue }
}

function Show-Installer([switch]$SmokeTest) {
    Add-Type -AssemblyName System.Windows.Forms
    Add-Type -AssemblyName System.Drawing
    [Windows.Forms.Application]::EnableVisualStyles()
    $form = [Windows.Forms.Form]::new()
    $form.Text = 'Wii Retro Kit 0.5.0'
    $form.StartPosition = 'CenterScreen'
    $form.ClientSize = [Drawing.Size]::new(700,490)
    $form.FormBorderStyle = 'FixedDialog'
    $form.MaximizeBox = $false
    $form.Font = [Drawing.Font]::new('Segoe UI',10)
    function Place($control,[int]$x,[int]$y,[int]$w,[int]$h) {
        $control.Location = [Drawing.Point]::new($x,$y)
        $control.Size = [Drawing.Size]::new($w,$h)
        $form.Controls.Add($control)
        return $control
    }
    $title = Place ([Windows.Forms.Label]::new()) 20 15 660 36
    $title.Text = 'Prepare your Wii SD card'
    $title.Font = [Drawing.Font]::new('Segoe UI',19,[Drawing.FontStyle]::Bold)
    $subtitle = Place ([Windows.Forms.Label]::new()) 22 58 656 28
    $subtitle.Text = '9 homebrew applications | 14 target systems | No Python required'
    $group = Place ([Windows.Forms.GroupBox]::new()) 20 93 660 122
    $group.Text = 'Application source'
    $online = [Windows.Forms.RadioButton]::new()
    $online.Text = 'Download automatically'
    $online.Location = [Drawing.Point]::new(14,24)
    $online.AutoSize = $true
    $online.Checked = $true
    $group.Controls.Add($online)
    $offline = [Windows.Forms.RadioButton]::new()
    $offline.Text = 'Use existing ZIP files (offline)'
    $offline.Location = [Drawing.Point]::new(14,54)
    $offline.AutoSize = $true
    $group.Controls.Add($offline)
    $folder = [Windows.Forms.TextBox]::new()
    $folder.Location = [Drawing.Point]::new(15,84)
    $folder.Size = [Drawing.Size]::new(525,25)
    $folder.Enabled = $false
    $group.Controls.Add($folder)
    $browse = [Windows.Forms.Button]::new()
    $browse.Text = 'Browse...'
    $browse.Location = [Drawing.Point]::new(550,81)
    $browse.Size = [Drawing.Size]::new(92,30)
    $browse.Enabled = $false
    $group.Controls.Add($browse)
    $offline.Add_CheckedChanged({ $folder.Enabled = $offline.Checked; $browse.Enabled = $offline.Checked })
    $browse.Add_Click({
        $dialog = [Windows.Forms.FolderBrowserDialog]::new()
        try {
            $dialog.Description = 'Select the folder containing the nine original ZIP files'
            if ($dialog.ShowDialog($form) -eq 'OK') { $folder.Text = $dialog.SelectedPath }
        } finally { $dialog.Dispose() }
    })
    $sdButton = Place ([Windows.Forms.Button]::new()) 20 230 322 42
    $sdButton.Text = 'Prepare SD card'
    $zipButton = Place ([Windows.Forms.Button]::new()) 358 230 322 42
    $zipButton.Text = 'Create ZIP'
    $bar = Place ([Windows.Forms.ProgressBar]::new()) 20 286 660 20
    $bar.Minimum = 0
    $bar.Maximum = 9
    $status = Place ([Windows.Forms.Label]::new()) 20 313 660 25
    $status.Text = 'Ready'
    $log = Place ([Windows.Forms.TextBox]::new()) 20 343 660 104
    $log.Multiline = $true
    $log.ReadOnly = $true
    $log.ScrollBars = 'Vertical'
    $note = Place ([Windows.Forms.Label]::new()) 20 460 660 24
    $note.Text = 'No formatting. No overwriting. No cIOS or firmware installation.'
    $state = @{ process=$null; file=$null; stdout=$null; stderr=$null }
    $timer = [Windows.Forms.Timer]::new()
    $timer.Interval = 250
    $launch = {
        param([string]$kind)
        if ($null -ne $state.process) { return }
        $localPath = ''
        if ($offline.Checked) {
            $localPath = $folder.Text.Trim()
            if (-not [IO.Directory]::Exists($localPath)) {
                [void][Windows.Forms.MessageBox]::Show($form,'Select the folder containing your nine ZIP files.','Wii Retro Kit')
                return
            }
        }
        if ($kind -eq 'SD') {
            $dialog = [Windows.Forms.FolderBrowserDialog]::new()
            $dialog.Description = 'Select an existing EMPTY SD card or folder'
        } else {
            $dialog = [Windows.Forms.SaveFileDialog]::new()
            $dialog.Filter = 'ZIP archives (*.zip)|*.zip'
            $dialog.FileName = 'Wii-Retro-Kit.zip'
            $dialog.OverwritePrompt = $true
            $dialog.AddExtension = $true
        }
        try {
            if ($dialog.ShowDialog($form) -ne 'OK') { return }
            if ($kind -eq 'SD') { $target = $dialog.SelectedPath } else { $target = $dialog.FileName }
        } finally { $dialog.Dispose() }
        try {
            Assert-Destination ([IO.Path]::GetFullPath($target)) $kind
            if ($localPath) { [void](Get-LocalArchives $localPath) }
        } catch {
            [void][Windows.Forms.MessageBox]::Show($form,$_.Exception.Message,'Cannot prepare output','OK','Error')
            return
        }
        if ([Windows.Forms.MessageBox]::Show($form,"Prepare $target ? Existing files will never be overwritten.",'Confirm destination','YesNo','Question') -ne 'Yes') { return }
        $state.file = [IO.Path]::GetTempFileName()
        $psi = [Diagnostics.ProcessStartInfo]::new()
        $psi.FileName = Join-Path $PSHOME 'powershell.exe'
        $psi.Arguments = '-NoLogo -NoProfile -NonInteractive -File "' + $InstallerPath + '" -GuiWorker'
        $psi.UseShellExecute = $false
        $psi.CreateNoWindow = $true
        $psi.RedirectStandardOutput = $true
        $psi.RedirectStandardError = $true
        $psi.EnvironmentVariables['WRK_MODE'] = $kind
        $psi.EnvironmentVariables['WRK_DESTINATION'] = $target
        $psi.EnvironmentVariables['WRK_LOCAL'] = $localPath
        $psi.EnvironmentVariables['WRK_PROGRESS'] = $state.file
        try {
            $state.process = [Diagnostics.Process]::Start($psi)
            $state.stdout = $state.process.StandardOutput.ReadToEndAsync()
            $state.stderr = $state.process.StandardError.ReadToEndAsync()
        } catch {
            if ($state.process) { $state.process.Dispose() }
            $state.process = $null
            Remove-Item -LiteralPath $state.file -Force -ErrorAction SilentlyContinue
            [void][Windows.Forms.MessageBox]::Show($form,$_.Exception.Message,'Unable to start preparation','OK','Error')
            return
        }
        $group.Enabled = $false
        $sdButton.Enabled = $false
        $zipButton.Enabled = $false
        $bar.Value = 0
        $log.Clear()
        $status.Text = 'Preparing applications...'
        $timer.Start()
    }
    $sdButton.Add_Click({ & $launch 'SD' })
    $zipButton.Add_Click({ & $launch 'Zip' })
    $timer.Add_Tick({
        if ($null -eq $state.process) { return }
        try {
            $content = [IO.File]::ReadAllText($state.file)
            if ($log.Text -ne $content) {
                $log.Text = $content
                $log.SelectionStart = $log.TextLength
                $log.ScrollToCaret()
                $matches = [regex]::Matches($content,'(?m)^\[(\d+)/9\]')
                if ($matches.Count) { $bar.Value = [Math]::Min(8,[int]$matches[$matches.Count-1].Groups[1].Value-1) }
                $lines = @($content -split '\r?\n' | Where-Object { $_ })
                if ($lines.Count) { $status.Text = $lines[$lines.Count-1] }
            }
        } catch { }
        if ($state.process.HasExited) {
            $timer.Stop()
            $code = $state.process.ExitCode
            $stdout = $state.stdout.GetAwaiter().GetResult()
            $stderr = $state.stderr.GetAwaiter().GetResult()
            $state.process.Dispose()
            $state.process = $null
            Remove-Item -LiteralPath $state.file -Force -ErrorAction SilentlyContinue
            $group.Enabled = $true
            $sdButton.Enabled = $true
            $zipButton.Enabled = $true
            if ($code -eq 0) {
                $bar.Value = 9
                $status.Text = 'Completed successfully'
                [void][Windows.Forms.MessageBox]::Show($form,'Package ready. Safely eject your SD before removing it.','Wii Retro Kit','OK','Information')
            } else {
                $status.Text = 'Preparation failed'
                $log.AppendText([Environment]::NewLine + $stdout + $stderr)
                [void][Windows.Forms.MessageBox]::Show($form,'Preparation failed. See the log for details. No existing files were overwritten.','Wii Retro Kit','OK','Error')
            }
        }
    })
    $form.Add_FormClosing({
        param($sender,$eventArgs)
        if ($null -ne $state.process) {
            $eventArgs.Cancel = $true
            [void][Windows.Forms.MessageBox]::Show($form,'Preparation is still running.','Wii Retro Kit')
        }
    })
    if ($SmokeTest) {
        if ($form.Controls.Count -lt 8 -or -not $online.Checked -or $folder.Enabled) { throw 'GUI construction failed' }
        $offline.Checked = $true
        if (-not $folder.Enabled -or -not $browse.Enabled) { throw 'GUI source selection failed' }
        Write-Host 'Windows Forms construction and source selection passed'
    } else { [void]$form.ShowDialog() }
    $timer.Dispose()
    $form.Dispose()
}

try {
    if ($GuiWorker) {
        $Mode = $env:WRK_MODE
        $Destination = $env:WRK_DESTINATION
        $Local = $env:WRK_LOCAL
    }
    if ($GuiSmokeTest) { Show-Installer -SmokeTest; exit 0 }
    if (-not $Mode) { Show-Installer; exit 0 }
    if ($Mode -notin @('Zip','SD') -or -not $Destination) { throw 'Valid mode and destination required' }
    Invoke-Prepare $Mode $Destination $Local
    exit 0
} catch {
    Write-Status ("Error: " + $_.Exception.Message)
    exit 1
}
