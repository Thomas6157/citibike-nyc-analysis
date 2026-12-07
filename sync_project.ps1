<#
.SYNOPSIS
Copy tracked repository files to a course project folder and optionally push.
.DESCRIPTION
Input: ProjectPath (existing folder), optional Push switch.
Output: synchronized tracked files, SHA-256 checks and a backup directory.
Existing changed files are backed up in a sibling folder beside this repository.
Extra files, raw data, environments and Git metadata are never deleted or copied.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$ProjectPath,
    [switch]$Push
)
$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path -LiteralPath $PSScriptRoot).Path
$projectRoot = (Resolve-Path -LiteralPath $ProjectPath).Path
if (-not (Test-Path -LiteralPath $projectRoot -PathType Container)) {
    throw 'ProjectPath must be an existing directory.'
}
if ($repoRoot.TrimEnd('\') -eq $projectRoot.TrimEnd('\')) {
    throw 'Choose the course folder, not the repository folder itself.'
}
$trackedFiles = @(git -C $repoRoot -c core.quotepath=false ls-files)
if ($LASTEXITCODE -ne 0 -or $trackedFiles.Count -eq 0) {
    throw 'Cannot list tracked repository files. Run this from the Git checkout.'
}
$dirtyFiles = @(git -C $repoRoot status --porcelain)
if ($LASTEXITCODE -ne 0 -or $dirtyFiles.Count -gt 0) {
    throw 'The repository has uncommitted changes. Review and commit them before synchronization.'
}
$backupRoot = Join-Path (Split-Path -Parent $repoRoot) ('citibike-backup-' + [guid]::NewGuid().ToString('N'))
$changedCount = 0
foreach ($relative in $trackedFiles) {
    if ([System.IO.Path]::IsPathRooted($relative) -or $relative -match '(^|[\\/])\.\.([\\/]|$)') {
        throw "Unexpected tracked path: $relative"
    }
    $from = Join-Path $repoRoot $relative
    $to = [System.IO.Path]::GetFullPath((Join-Path $projectRoot $relative))
    if (-not $to.StartsWith($projectRoot.TrimEnd('\') + '\', [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Destination escapes project directory: $relative"
    }
    if (Test-Path -LiteralPath $to) {
        if ((Get-FileHash -LiteralPath $from -Algorithm SHA256).Hash -eq (Get-FileHash -LiteralPath $to -Algorithm SHA256).Hash) {
            continue
        }
        $backupFile = Join-Path $backupRoot $relative
        [System.IO.Directory]::CreateDirectory((Split-Path -Parent $backupFile)) | Out-Null
        Copy-Item -LiteralPath $to -Destination $backupFile
    }
    [System.IO.Directory]::CreateDirectory((Split-Path -Parent $to)) | Out-Null
    Copy-Item -LiteralPath $from -Destination $to -Force
    $changedCount++
}
foreach ($relative in $trackedFiles) {
    $a = (Get-FileHash -LiteralPath (Join-Path $repoRoot $relative) -Algorithm SHA256).Hash
    $b = (Get-FileHash -LiteralPath (Join-Path $projectRoot $relative) -Algorithm SHA256).Hash
    if ($a -ne $b) { throw "Hash mismatch: $relative" }
}
Write-Host "Verified: all $($trackedFiles.Count) tracked files are identical; $changedCount copied."
if (Test-Path -LiteralPath $backupRoot) { Write-Host "Previous versions backed up in: $backupRoot" }
Write-Host 'Extra local files and raw data have been preserved.'
if ($Push) {
    git -C $repoRoot push origin main
    if ($LASTEXITCODE -ne 0) { throw 'Copy succeeded, but GitHub push failed. Resolve authentication and rerun git push origin main.' }
    $localCommit = git -C $repoRoot rev-parse HEAD
    $remoteLine = git -C $repoRoot ls-remote origin refs/heads/main
    if ($LASTEXITCODE -ne 0 -or -not $remoteLine -or ($remoteLine -split '\s+')[0] -ne $localCommit) {
        throw 'Push returned, but remote commit verification did not match.'
    }
    Write-Host "GitHub main verified at $localCommit"
}
