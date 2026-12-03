# research-kit installer for Windows PowerShell 5.1+ and PowerShell 7+.
#
#   irm https://raw.githubusercontent.com/AftabAhmedFahim/research-kit/main/install.ps1 | iex
#
# Options (as parameters when run as a file, or as environment variables with irm | iex):
#   -Version v0.1.0   / $env:RESEARCH_KIT_VERSION = 'v0.1.0'   install this release instead of the latest
#   -Project          / $env:RESEARCH_KIT_PROJECT = '1'        install into .\.claude\skills instead of ~\.claude\skills
#   -Uninstall        / $env:RESEARCH_KIT_UNINSTALL = '1'      remove the installed skill (backups are kept)
#   -FromDir <dir>    / $env:RESEARCH_KIT_FROM_DIR = '<dir>'   install from a folder holding research-kit.zip and SHA256SUMS
#
# Downloads the release ZIP, verifies it against SHA256SUMS, moves any existing install to
# research-kit.bak-<timestamp>, and installs. Never needs administrator rights. Prints every action.
[CmdletBinding()]
param(
    [string]$Version = $env:RESEARCH_KIT_VERSION,
    [switch]$Project,
    [switch]$Uninstall,
    [string]$FromDir = $env:RESEARCH_KIT_FROM_DIR
)

$ErrorActionPreference = 'Stop'
$Repo = 'AftabAhmedFahim/research-kit'
$Skill = 'research-kit'
$ReleasesUrl = if ($env:RESEARCH_KIT_RELEASES_URL) { $env:RESEARCH_KIT_RELEASES_URL } else { "https://github.com/$Repo/releases" }
if ($env:RESEARCH_KIT_PROJECT -eq '1') { $Project = $true }
if ($env:RESEARCH_KIT_UNINSTALL -eq '1') { $Uninstall = $true }

function Write-Step([string]$Message) { Write-Host "research-kit: $Message" }
function Stop-Install([string]$Message) { throw "research-kit: error: $Message" }

function Test-OurSkill([string]$Dir) {
    $skillMd = Join-Path $Dir 'SKILL.md'
    if (-not (Test-Path -LiteralPath $skillMd)) { return $false }
    return [bool](Select-String -LiteralPath $skillMd -Pattern "^name: $Skill\s*$" -Quiet)
}

if ($Version -and ($Version -notmatch '^v\d+\.\d+\.\d+$')) { Stop-Install "Version must look like v0.1.0 (got '$Version')" }

$HomeDir = if ($env:RESEARCH_KIT_HOME) { $env:RESEARCH_KIT_HOME } else { $HOME }
if ($Project) {
    $SkillsDir = Join-Path (Get-Location).Path '.claude\skills'
} else {
    $SkillsDir = Join-Path $HomeDir '.claude\skills'
}
$Target = Join-Path $SkillsDir $Skill

if ($Uninstall) {
    if (-not (Test-Path -LiteralPath $Target)) { Write-Step "nothing to uninstall at $Target"; return }
    if (-not (Test-OurSkill $Target)) { Stop-Install "$Target exists but is not the research-kit skill; leaving it alone" }
    Write-Step "removing $Target"
    Remove-Item -LiteralPath $Target -Recurse -Force
    Write-Step "uninstalled (backups named $Skill.bak-* in $SkillsDir were kept)"
    return
}

# PowerShell 5.1 defaults to old TLS versions; GitHub needs TLS 1.2+.
try { [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12 } catch { }

$Work = Join-Path ([IO.Path]::GetTempPath()) ("research-kit-" + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $Work | Out-Null
try {
    $Zip = Join-Path $Work "$Skill.zip"
    $Sums = Join-Path $Work 'SHA256SUMS'
    if ($FromDir) {
        if (-not ((Test-Path -LiteralPath (Join-Path $FromDir "$Skill.zip")) -and (Test-Path -LiteralPath (Join-Path $FromDir 'SHA256SUMS')))) {
            Stop-Install "$FromDir must contain $Skill.zip and SHA256SUMS"
        }
        Write-Step "using local release files in $FromDir"
        Copy-Item -LiteralPath (Join-Path $FromDir "$Skill.zip") -Destination $Zip
        Copy-Item -LiteralPath (Join-Path $FromDir 'SHA256SUMS') -Destination $Sums
    } else {
        $Base = if ($Version) { "$ReleasesUrl/download/$Version" } else { "$ReleasesUrl/latest/download" }
        Write-Step "downloading $Base/$Skill.zip"
        try { Invoke-WebRequest -UseBasicParsing -Uri "$Base/$Skill.zip" -OutFile $Zip } catch { Stop-Install "download failed (does release $(if ($Version) { $Version } else { 'latest' }) exist?): $($_.Exception.Message)" }
        Write-Step "downloading $Base/SHA256SUMS"
        try { Invoke-WebRequest -UseBasicParsing -Uri "$Base/SHA256SUMS" -OutFile $Sums } catch { Stop-Install "could not download SHA256SUMS: $($_.Exception.Message)" }
    }

    $Expected = $null
    foreach ($line in Get-Content -LiteralPath $Sums) {
        $parts = $line -split '\s+', 2
        if ($parts.Count -eq 2 -and ($parts[1].TrimStart('*').Trim() -eq "$Skill.zip")) { $Expected = $parts[0].ToLower(); break }
    }
    if (-not $Expected) { Stop-Install "SHA256SUMS has no line for $Skill.zip" }
    $Actual = (Get-FileHash -LiteralPath $Zip -Algorithm SHA256).Hash.ToLower()
    if ($Expected -ne $Actual) { Stop-Install "checksum mismatch for $Skill.zip (expected $Expected, got $Actual); nothing was installed" }
    Write-Step "checksum ok (sha256 $Actual)"

    $Unpacked = Join-Path $Work 'unpacked'
    Expand-Archive -LiteralPath $Zip -DestinationPath $Unpacked -Force
    $Source = Join-Path $Unpacked $Skill
    if (-not (Test-OurSkill $Source)) { Stop-Install "the ZIP does not contain $Skill/SKILL.md; nothing was installed" }

    Write-Step "installing into $Target"
    New-Item -ItemType Directory -Path $SkillsDir -Force | Out-Null
    if (Test-Path -LiteralPath $Target) {
        $BackupBase = Join-Path $SkillsDir ("$Skill.bak-" + (Get-Date -Format 'yyyyMMdd-HHmmss'))
        $Backup = $BackupBase
        $n = 1
        while (Test-Path -LiteralPath $Backup) { $Backup = "$BackupBase-$n"; $n++ }
        Write-Step "backing up the existing install to $Backup"
        Move-Item -LiteralPath $Target -Destination $Backup
    }
    Move-Item -LiteralPath $Source -Destination $Target

    $VersionLine = (Select-String -LiteralPath (Join-Path $Target 'SKILL.md') -Pattern 'version:\s*"?([0-9.]+)' | Select-Object -First 1)
    $Installed = if ($VersionLine) { $VersionLine.Matches[0].Groups[1].Value } else { '' }
    Write-Step "installed research-kit $Installed at $Target"
    Write-Step "start a new Claude Code session (or your agent) and ask, e.g.: research-kit survey: <your topic>"
} finally {
    Remove-Item -LiteralPath $Work -Recurse -Force -ErrorAction SilentlyContinue
}
