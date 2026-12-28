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
        catch { Write-Warning "$target is in use: close the WOPR windows and delete it by hand." }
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
$wsh = New-Object -ComObject WScript.Shell
# only the shortcuts that open WGTerminal, whatever else is called WOPR on the desktop
Get-ChildItem $desk -Filter 'WOPR*.lnk' -ErrorAction SilentlyContinue |
    Where-Object { $wsh.CreateShortcut($_.FullName).Arguments -match 'Start-WGTerminal' } | Remove-Item -Force
if (Test-Path 'HKCU:\Console\WOPR') { Remove-Item 'HKCU:\Console\WOPR' -Recurse -Force }
Write-Host 'WGTerminal is uninstalled.'
