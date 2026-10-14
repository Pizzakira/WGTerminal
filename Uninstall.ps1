<#
.SYNOPSIS
Removes everything Install.ps1 put in place: fonts, module, shortcuts and the console profile.
#>
[CmdletBinding()]
param()
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Import-Module (Join-Path $root 'powershell\WGTerminal\WGTerminal.psd1') -Force

$fontDir = Join-Path $env:LOCALAPPDATA 'Microsoft\Windows\Fonts'
$fontKey = 'HKCU:\Software\Microsoft\Windows NT\CurrentVersion\Fonts'
foreach ($style in 'Faithful', 'Movie', 'Comfort', 'Solid', 'Scan', 'CRT', 'Tube', 'WideSolid', 'WideScan', 'WideCRT', 'WideTube') {
    $target = Join-Path $fontDir "WGTerminal-$style.ttf"
    # every AddFontResource counts: release until the file is really unloaded
    for ($n = 0; $n -lt 32 -and [WGTerminal.Native]::RemoveFontResource($target); $n++) { }
    Remove-ItemProperty $fontKey -Name "WGTerminal-$style (TrueType)" -ErrorAction SilentlyContinue
    if (Test-Path $target) {
        try { Remove-Item $target -Force -ErrorAction Stop }
        catch { Write-Warning "$target est en cours d'utilisation : fermez les consoles WOPR et supprimez-le a la main." }
    }
}
[WGTerminal.Native]::BroadcastFontChange()

$docs = [Environment]::GetFolderPath('MyDocuments')
foreach ($edition in 'WindowsPowerShell', 'PowerShell') {
    $dest = Join-Path $docs "$edition\Modules\WGTerminal"
    if (Test-Path $dest) { Remove-Item $dest -Recurse -Force }
}
$menu = Join-Path ([Environment]::GetFolderPath('Programs')) 'WGTerminal'
if (Test-Path $menu) { Remove-Item $menu -Recurse -Force }
$desk = [Environment]::GetFolderPath('DesktopDirectory')
Get-ChildItem $desk -Filter 'WOPR - *.lnk' -ErrorAction SilentlyContinue | Remove-Item -Force
Remove-Item (Join-Path $desk 'WOPR.lnk') -Force -ErrorAction SilentlyContinue
if (Test-Path 'HKCU:\Console\WOPR') { Remove-Item 'HKCU:\Console\WOPR' -Recurse -Force }
Write-Host 'WGTerminal desinstalle.'
