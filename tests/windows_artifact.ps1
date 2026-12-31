#Requires -Version 7.4
[CmdletBinding()]
param(
    [Parameter(Mandatory, ParameterSetName='Fixtures')][switch]$SelfTest,
    [Parameter(Mandatory, ParameterSetName='Staged')][string]$Root,
    [Parameter(Mandatory, ParameterSetName='Staged')]
    [ValidatePattern('\A[0-9a-fA-F]{64}\z')][string]$ExecutableSha256
)
$ErrorActionPreference = 'Stop'

function Get-TextDigest([string]$Text) {
    $bytes = [Text.Encoding]::UTF8.GetBytes($Text)
    [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($bytes)).ToLowerInvariant()
}

function Get-FileDigest([string]$Path) {
    (Get-FileHash -Algorithm SHA256 -LiteralPath $Path).Hash.ToLowerInvariant()
}

function Test-Contents([IO.DirectoryInfo]$Directory, [string[]]$Names) {
    if (!$Directory.Exists -or ($Directory.Attributes -band [IO.FileAttributes]::ReparsePoint)) { return $false }
    $count = 0
    foreach ($entry in $Directory.EnumerateFileSystemInfos()) {
        if (($entry.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
            [Array]::IndexOf($Names, $entry.Name) -lt 0) { return $false }
        $count++
    }
    return $count -eq $Names.Length
}

function Test-WindowsArtifact([string]$Folder, $Expected, $Lengths) {
    if (![IO.Path]::IsPathFullyQualified($Folder)) { return $false }
    if (!(Test-Contents $Folder @('INSTALL.md','LICENSE','BLOOD-WEB-NOTICE.txt','openmsp.exe','resources','SHA256SUMS'))) { return $false }
    if (!(Test-Contents "$Folder/resources" @('zoneinfo.zip'))) { return $false }
    foreach ($file in $Expected.Keys) {
        $item = [IO.FileInfo]::new("$Folder/$file")
        if (!$item.Exists -or !$item.Length) { return $false }
        if ($Lengths.ContainsKey($file) -and $item.Length -ne $Lengths[$file]) { return $false }
        if ((Get-FileDigest $item.FullName) -cne $Expected[$file]) { return $false }
    }
    return $true
}

$checkout = Split-Path -Parent $PSScriptRoot
$guide = Join-Path $checkout 'docs/windows-install.md'
$license = Join-Path $checkout 'LICENSE'
$notice = Join-Path $checkout 'docs/licenses/blood-web.txt'
$zones = Join-Path $checkout 'resources/zoneinfo.zip'
$clock = [IO.File]::ReadAllText((Join-Path $checkout 'adapters/clock/portable.blood'))
$pin = [regex]::Matches($clock, '(?m)^priv const ZONE_ARCHIVE_SHA256: str = "([0-9a-f]{64})"$')
if ($pin.Count -ne 1) { throw 'Review the timezone pin in the clock adapter' }
$zoneDigest = $pin[0].Groups[1].Value
if ([IO.FileInfo]::new($zones).Length -gt 524288 -or (Get-FileDigest $zones) -cne $zoneDigest) {
    throw 'Check the pinned timezone archive'
}
$zip = [IO.Compression.ZipFile]::OpenRead($zones)
try {
    if (!$zip.GetEntry('Europe/Oslo')) { throw 'Missing Europe/Oslo' }
} finally { $zip.Dispose() }

# Use trusted checkout bytes, never instructions or filenames from the candidate.
$instructions = [IO.File]::ReadAllText($guide)
if (!$instructions.Contains('resources/zoneinfo.zip')) { throw 'Missing working directory resource' }
$offset = 0
foreach ($step in @(
    "Set-Location -LiteralPath 'D:\OpenMSP\app'",
    '.\openmsp.exe methods --json | Out-Null',
    '$env:OPENMSP_DB = ''D:\OpenMSP\data\openmsp.db''',
    '$env:OPENMSP_SECRET = .\openmsp.exe generate-key',
    '.\openmsp.exe init-store', '.\openmsp.exe status',
    '.\openmsp.exe call CreateTenant ''{"slug":"acme","display_name":"Acme"}''',
    '.\openmsp.exe call UpsertBusinessCalendar ''{"tenant_id":"acme","name":"Oslo","iana_timezone":"Europe/Oslo"}''',
    '.\openmsp.exe call ListBusinessCalendars ''{"tenant_id":"acme"}''',
    '.\openmsp.exe verify-store'
)) {
    $line = "`n$step`n"
    $index = $instructions.IndexOf($line, [StringComparison]::Ordinal)
    if ($index -lt $offset -or $index -ne $instructions.LastIndexOf($line, [StringComparison]::Ordinal)) {
        throw "Missing, repeated or misplaced Windows setup step $step"
    }
    $offset = $index + 1
}

$lengths = @{
    'INSTALL.md' = [IO.FileInfo]::new($guide).Length
    'LICENSE' = [IO.FileInfo]::new($license).Length
    'BLOOD-WEB-NOTICE.txt' = [IO.FileInfo]::new($notice).Length
    'resources/zoneinfo.zip' = [IO.FileInfo]::new($zones).Length
}
if ($PSCmdlet.ParameterSetName -eq 'Fixtures') {
    # Only the disposable tree uses inert placeholders.
    $ExecutableSha256 = Get-TextDigest 'inert executable'
    $zoneDigest = Get-TextDigest 'inert timezone data'
    $lengths['resources/zoneinfo.zip'] = 'inert timezone data'.Length
}
$expected = [ordered]@{
    'INSTALL.md' = Get-FileDigest $guide
    'LICENSE' = Get-FileDigest $license
    'BLOOD-WEB-NOTICE.txt' = Get-FileDigest $notice
    'openmsp.exe' = $ExecutableSha256.ToLowerInvariant()
    'resources/zoneinfo.zip' = $zoneDigest
}
$lines = foreach ($file in $expected.Keys) { "$($expected[$file])  $file`n" }
$expected['SHA256SUMS'] = Get-TextDigest ($lines -join '')
$lengths['SHA256SUMS'] = ($lines -join '').Length

if ($PSCmdlet.ParameterSetName -eq 'Staged') {
    if (!(Test-WindowsArtifact $Root $expected $lengths)) { throw 'Windows artifact layout or digest mismatch' }
    return
}

function Write-FixtureManifest([string]$Folder) {
    $rows = foreach ($name in 'INSTALL.md','LICENSE','BLOOD-WEB-NOTICE.txt','openmsp.exe','resources/zoneinfo.zip') {
        $hash = Get-FileDigest "$Folder/$name"
        "$hash  $name"
    }
    [IO.File]::WriteAllText("$Folder/SHA256SUMS", ($rows -join "`n") + "`n")
}

# Flip one bit after writing the manifest. Only the payload digest changes.
function Edit-FixtureByte([string]$Path) {
    $bytes = [IO.File]::ReadAllBytes($Path)
    $bytes[0] = $bytes[0] -bxor 1
    [IO.File]::WriteAllBytes($Path,$bytes)
}

$cases = [ordered]@{
    ready = {}
    missing_exe = { [IO.File]::Delete($exe) }
    empty_exe = { [IO.File]::WriteAllText($exe,'') }
    directory_exe = { [IO.File]::Delete($exe); $null = [IO.Directory]::CreateDirectory($exe) }
    renamed_exe = { [IO.File]::Move($exe,"$dir/openmsp") }
    replaced_exe = { [IO.File]::WriteAllText($exe,'different executable') }
    missing_zones = { [IO.File]::Delete($archive) }
    replaced_zones = { [IO.File]::WriteAllText($archive,'wrong timezone data') }
    missing_guide = { [IO.File]::Delete($install) }
    wrong_guide = { [IO.File]::WriteAllText($install,$instructions.Replace('Europe/Oslo','Europe/Rome')) }
    missing_notice = { [IO.File]::Delete($noticeFile); [IO.File]::WriteAllText($sums,($lines[0,1,3,4] -join '')) }
    replaced_notice = { Edit-FixtureByte $noticeFile }
    missing_manifest = { [IO.File]::Delete($sums) }
    duplicate = { [IO.File]::AppendAllText($sums,$lines[0]) }
    bad_digest = { [IO.File]::WriteAllText($sums,($lines -join '').Replace($zoneDigest,('0' * 64))) }
    extra = { [IO.File]::WriteAllText("$dir/unexpected",'extra') }
    corrupt_guide = { Edit-FixtureByte $install }
    corrupt_license = { Edit-FixtureByte "$dir/LICENSE" }
    corrupt_exe = { Edit-FixtureByte $exe }
    corrupt_zones = { Edit-FixtureByte $archive }
    corrupt_notice = { Edit-FixtureByte $noticeFile }
}
$results = [ordered]@{}
$temp = [IO.Directory]::CreateTempSubdirectory('OpenMSP [東京] ')
try {
    foreach ($case in $cases.Keys) {
        $dir = $temp.CreateSubdirectory($case).FullName
        $exe = Join-Path $dir 'openmsp.exe'
        $archive = Join-Path $dir 'resources/zoneinfo.zip'
        $install = Join-Path $dir 'INSTALL.md'
        $noticeFile = Join-Path $dir 'BLOOD-WEB-NOTICE.txt'
        $sums = Join-Path $dir 'SHA256SUMS'
        $null = [IO.Directory]::CreateDirectory("$dir/resources")
        [IO.File]::WriteAllText($exe,'inert executable')
        [IO.File]::WriteAllText($archive,'inert timezone data')
        [IO.File]::Copy($guide,$install)
        [IO.File]::Copy($license,"$dir/LICENSE")
        [IO.File]::Copy($notice,"$dir/BLOOD-WEB-NOTICE.txt")
        Write-FixtureManifest $dir
        & $cases[$case]
        if ($case -in 'replaced_exe','replaced_zones','wrong_guide','replaced_notice') {
            # An internally consistent manifest must still match independent expectations.
            Write-FixtureManifest $dir
        }
        $results[$case] = Test-WindowsArtifact $dir $expected $lengths
        if ($results[$case] -ne ($case -eq 'ready')) { throw "Unexpected result for $case" }
    }
    $repair = $temp.GetDirectories('extra')[0].FullName
    [IO.File]::Delete("$repair/unexpected")
    $results['recovered'] = Test-WindowsArtifact $repair $expected $lengths
    if (!$results['recovered']) { throw 'Could not recheck the repaired layout' }
} finally { $temp.Delete($true) }
$results | ConvertTo-Json -Compress
