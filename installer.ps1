# Wii Retro Kit v0.5.0 - MIT. Windows PowerShell 5.1.
[CmdletBinding()]
param(
    [ValidateSet('Zip','SD')][string]$Mode,
    [string]$Destination,
    [string]$Local
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 2
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
$Limit = 256MB
$Catalog = 'https://hbb1.oscwii.org/api/v4/contents'
$Apps = @(Get-Content -LiteralPath (Join-Path $PSScriptRoot 'apps.json') -Raw | ConvertFrom-Json)
$Dirs = @('wbfs','games','snes9xgx/roms','snes9xgx/saves','fceugx/roms','fceugx/saves','vbagx/roms','vbagx/saves','genplus/roms','genplus/bios','not64/roms','wiisxrx/isos','wiisxrx/bios')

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
                if (-not $part -or $part -eq '.' -or $part -eq '..' -or $part -ne $part.TrimEnd(' ','.') -or $part -match '^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(\.|$)') { throw "Unsafe archive path: $name" }
                $prefix = ($parts[0..$i] -join '/')
                if ($Seen.ContainsKey($prefix) -and $Seen[$prefix] -cne $prefix) { throw "Case collision: $name" }
                $Seen[$prefix] = $prefix
            }
            if ((($entry.ExternalAttributes -shr 16) -band 0xF000) -eq 0xA000) { throw "Symlink not allowed: $name" }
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
                $zip = New-Object IO.Compression.ZipArchive($stream,[IO.Compression.ZipArchiveMode]::Create,$true)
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
        if ($Folder) { $localFiles = Get-LocalArchives $Folder; Write-Host 'Offline: local ZIP files' }
        else {
            Write-Host 'Online: Open Shop Channel'
            [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
            $catalogFile = Join-Path $temp 'catalog.json'
            Get-RemoteFile $Catalog $catalogFile 16MB
            $index = @{}
            foreach ($entry in @(Get-Content -LiteralPath $catalogFile -Raw | ConvertFrom-Json)) { $index[$entry.slug] = $entry }
        }
        $i = 0
        foreach ($app in $Apps) {
            $i++
            Write-Host "[$i/$($Apps.Count)] $($app.name)"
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
        Write-Host 'All archives staged. Writing output...'
        Write-OutputPackage $stage $Target $Kind
        Write-Host "Done: $Target" -ForegroundColor Green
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
