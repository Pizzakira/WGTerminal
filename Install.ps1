<#
.SYNOPSIS
Installs WGTerminal for the current user (no administrator rights needed):
the three fonts, the PowerShell module, one Start-menu shortcut per theme (three for Blue, one per font) and a "WOPR" shortcut
on the desktop that opens the Blue theme.
Fonts and shortcuts left by earlier versions are removed.
.PARAMETER Desktop
Also puts the shortcut of every theme on the desktop. Without it, those already on the desktop are still updated.
.PARAMETER Font
Font the shortcuts open: Comfort (default), Movie or Faithful.
.PARAMETER Size
Cell height in pixels used by the shortcuts. Default: chosen from the font and the screen DPI.
#>
[CmdletBinding()]
param(
    [switch]$Desktop,
    [ValidateSet('Faithful', 'Movie', 'Comfort')][string]$Font = 'Comfort',
    [int]$Size = 0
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
foreach ($old in 'Solid', 'Scan', 'CRT', 'Tube', 'WideSolid', 'WideScan', 'WideCRT', 'WideTube') {
    # fonts of versions 1.x
    $target = Join-Path $fontDir "WGTerminal-$old.ttf"
    if (-not (Test-Path $target)) { continue }
    for ($n = 0; $n -lt 32 -and [WGTerminal.Native]::RemoveFontResource($target); $n++) { }
    Remove-ItemProperty $fontKey -Name "WGTerminal-$old (TrueType)" -ErrorAction SilentlyContinue
    try { Remove-Item $target -Force -ErrorAction Stop }
    catch { Write-Warning "$target est en cours d'utilisation : fermez les consoles WOPR puis relancez Install.ps1." }
}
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
    Blue = 'WOPR - Bleu'; Joshua = 'WOPR - Joshua'; Green = 'WOPR - Vert'
    Norad = 'WOPR - NORAD'; Amber = 'WOPR - Ambre'; White = 'WOPR - Blanc'
}
$menu = Join-Path ([Environment]::GetFolderPath('Programs')) 'WGTerminal'
$desk = [Environment]::GetFolderPath('DesktopDirectory')
New-Item -ItemType Directory -Force $menu | Out-Null
$wsh = New-Object -ComObject WScript.Shell
$sizeArg = if ($Size) { " -Size $Size" } else { '' }
function New-WGShortcut([string]$Path, [string]$Theme, [string]$Face = $Font) {
    $lnk = $wsh.CreateShortcut($Path)
    $lnk.TargetPath = $shell.Source
    $lnk.Arguments = "-NoProfile -WindowStyle Hidden -Command `"Import-Module WGTerminal; Start-WGTerminal $Theme -Font $Face$sizeArg`""
    $lnk.WorkingDirectory = '%USERPROFILE%'
    $lnk.WindowStyle = 7
    $lnk.Description = "Terminal WarGames - $Theme"
    $lnk.Save()
}
foreach ($folder in $menu, $desk) {
    foreach ($theme in $labels.Keys) {
        # names used up to version 2.1
        $film = Join-Path $folder "$($labels[$theme]) (film).lnk"
        $hadFilm = Test-Path $film
        Remove-Item $film -Force -ErrorAction SilentlyContinue
        foreach ($old in ' - large', ' - tube', ' - movie', ' - fidele') {
            # one shortcut per font, as earlier versions made
            Remove-Item (Join-Path $folder "$($labels[$theme])$old.lnk") -Force -ErrorAction SilentlyContinue
        }
        $path = Join-Path $folder "$($labels[$theme]).lnk"
        # on the desktop: every shortcut with -Desktop, otherwise only those already there
        if ($folder -eq $desk -and -not $Desktop -and -not $hadFilm -and -not (Test-Path $path)) { continue }
        New-WGShortcut $path $theme
    }
}
# the Blue theme with the two other fonts, in the Start menu only
foreach ($face in 'Movie', 'Faithful') { New-WGShortcut (Join-Path $menu "WOPR - Bleu ($face).lnk") 'Blue' $face }
# the shortcut offered by default: Blue theme, font chosen by -Font (Comfort unless told otherwise)
New-WGShortcut (Join-Path $desk 'WOPR.lnk') 'Blue'
Write-Host "Raccourcis -> $menu"
Write-Host "Raccourci  -> $(Join-Path $desk 'WOPR.lnk') (Bleu, $Font)"
Write-Host ''
Write-Host 'Termine. Raccourci WOPR sur le bureau, Menu Demarrer > WGTerminal, ou dans une console : Start-WGTerminal Blue / Set-WGTheme Green (-Font Movie : comme dans le film ; -Font Faithful : les points exacts de la ROM)'
