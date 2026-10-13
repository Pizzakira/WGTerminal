<#
.SYNOPSIS
Installs WGTerminal for the current user (no administrator rights needed):
the fonts, the PowerShell module and two Start-menu shortcuts per theme (film cell and wide cell).
.PARAMETER Desktop
Also puts the shortcuts on the desktop.
.PARAMETER Size
Cell height in pixels used by the shortcuts (20 or 40 are pixel exact). Default: chosen from the screen DPI.
.PARAMETER WideSize
The same for the "large" shortcuts (30 or 60 are pixel exact).
.PARAMETER Font
Font used by the shortcuts: Scan (default), Solid or CRT.
#>
[CmdletBinding()]
param(
    [switch]$Desktop,
    [int]$Size = 0,
    [int]$WideSize = 0,
    [ValidateSet('Solid', 'Scan', 'CRT')][string]$Font = 'Scan'
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path

# --- module (for Windows PowerShell and PowerShell 7)
$docs = [Environment]::GetFolderPath('MyDocuments')
foreach ($edition in 'WindowsPowerShell', 'PowerShell') {
    $dest = Join-Path $docs "$edition\Modules\WGTerminal"
    New-Item -ItemType Directory -Force $dest | Out-Null
    Copy-Item (Join-Path $root 'powershell\WGTerminal\*') $dest -Force
    Write-Host "Module  -> $dest"
}
Import-Module (Join-Path $root 'powershell\WGTerminal\WGTerminal.psd1') -Force

# --- fonts, per user
$fontDir = Join-Path $env:LOCALAPPDATA 'Microsoft\Windows\Fonts'
$fontKey = 'HKCU:\Software\Microsoft\Windows NT\CurrentVersion\Fonts'
New-Item -ItemType Directory -Force $fontDir | Out-Null
if (-not (Test-Path $fontKey)) { New-Item $fontKey -Force | Out-Null }
foreach ($ttf in Get-ChildItem (Join-Path $root 'dist\fonts\WGTerminal-*.ttf')) {
    $target = Join-Path $fontDir $ttf.Name
    # every AddFontResource counts: release until the file is really unloaded
    for ($n = 0; $n -lt 32 -and [WGTerminal.Native]::RemoveFontResource($target); $n++) { }
    try { Copy-Item $ttf.FullName $target -Force }
    catch { Write-Warning "$($ttf.Name) est en cours d'utilisation : fermez les consoles WOPR puis relancez Install.ps1." }
    $style = $ttf.BaseName -replace '^WGTerminal-'
    Set-ItemProperty $fontKey -Name "WGTerminal-$style (TrueType)" -Value $target -Type String
    if ([WGTerminal.Native]::AddFontResource($target) -eq 0) { Write-Warning "Chargement impossible : $target" }
    Write-Host "Police  -> $target"
}
[WGTerminal.Native]::BroadcastFontChange()

# --- shortcuts
$shell = Get-Command pwsh.exe -ErrorAction SilentlyContinue
if (-not $shell) { $shell = Get-Command powershell.exe }
$labels = [ordered]@{
    Blue = 'WOPR - Bleu (film)'; Joshua = 'WOPR - Joshua (film)'; Green = 'WOPR - Vert (film)'
    Norad = 'WOPR - NORAD (film)'; Amber = 'WOPR - Ambre'; White = 'WOPR - Blanc'
}
$folders = @(Join-Path ([Environment]::GetFolderPath('Programs')) 'WGTerminal')
if ($Desktop) { $folders += [Environment]::GetFolderPath('DesktopDirectory') }
$wsh = New-Object -ComObject WScript.Shell
foreach ($folder in $folders) {
    New-Item -ItemType Directory -Force $folder | Out-Null
    foreach ($theme in $labels.Keys) {
        foreach ($wide in $false, $true) {
            $suffix, $cellArg, $px = if ($wide) { ' - large', ' -Wide', $WideSize } else { '', '', $Size }
            $lnk = $wsh.CreateShortcut((Join-Path $folder "$($labels[$theme])$suffix.lnk"))
            $lnk.TargetPath = $shell.Source
            $sizeArg = if ($px) { " -Size $px" } else { '' }
            $lnk.Arguments = "-NoProfile -WindowStyle Hidden -Command `"Import-Module WGTerminal; Start-WGTerminal $theme -Font $Font$cellArg$sizeArg`""
            $lnk.WorkingDirectory = '%USERPROFILE%'
            $lnk.WindowStyle = 7
            $lnk.Description = "Terminal WarGames - $theme$suffix"
            $lnk.Save()
        }
    }
    Write-Host "Raccourcis -> $folder"
}
Write-Host ''
Write-Host 'Termine. Menu Demarrer > WGTerminal, ou dans une console : Start-WGTerminal Blue / Set-WGTheme Green (-Wide : plus grand et plus large)'
