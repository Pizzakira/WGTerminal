# Console self-test: applies a theme in this (new) console window, prints a sample,
# records what the console host really did and saves a screenshot of the window.
param([string]$Theme = 'Blue', [string]$Font = 'Faithful', [int]$Size = 20, [string]$Out = "$env:TEMP\wgt", [switch]$AlreadyThemed)
$ErrorActionPreference = 'Continue'
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System; using System.Runtime.InteropServices;
public static class WgtShot {
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("kernel32.dll")] public static extern IntPtr GetConsoleWindow();
  [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr h, ref RECT r);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
}
'@
[void][WgtShot]::SetProcessDPIAware()
$log = "$Out.txt"
try {
    Import-Module WGTerminal -Force
    if (-not $AlreadyThemed) { Set-WGTheme $Theme -Font $Font -Size $Size }
    $f = [WGTerminal.Native]::GetFont()
    "PS $($PSVersionTable.PSVersion) face='$($f.FaceName)' cell=$($f.dwFontSize.X)x$($f.dwFontSize.Y) window=$([Console]::WindowWidth)x$([Console]::WindowHeight) cursor=$([Console]::CursorSize)" | Set-Content $log
    Write-Host 'GREETINGS PROFESSOR FALKEN.'
    Write-Host ''
    Write-Host 'SHALL WE PLAY A GAME?   (311) 437-8739   0123456789'
    Write-Host "Voila l'ete : deja vu, garcon, oeuvre -> àéèêëîïôùûüç ÀÉÈÊÇ œ€ «»"
    Write-Host '┌──────┬─────┐ ╔═════╗ ░▒▓█ abcdefghijklmnopqrstuvwxyz'
    Write-Host '│ WOPR │ ok  │ ║ 0 1 ║ !"#$%&()*+,-./:;<=>?@[\]^_`{|}~'
    Write-Host '└──────┴─────┘ ╚═════╝'
    foreach ($c in [enum]::GetValues([ConsoleColor])) { Write-Host ("{0,-12}" -f $c) -ForegroundColor $c -NoNewline; if ([int]$c % 8 -eq 7) { Write-Host '' } }
    Write-Error 'exemple erreur' 2>&1 | Out-Host
    Get-ChildItem $env:WINDIR | Select-Object -First 4 | Format-Table Mode, LastWriteTime, Name | Out-Host
    Write-Host 'PS C:\WOPR> ' -NoNewline
    $h = [WgtShot]::GetConsoleWindow()
    [void][WgtShot]::SetForegroundWindow($h)
    Start-Sleep -Milliseconds 900
    $r = New-Object WgtShot+RECT
    [void][WgtShot]::GetClientRect($h, [ref]$r)
    $w = $r.R; $hgt = $r.B
    [void][WgtShot]::ClientToScreen($h, [ref]$r)
    $bmp = New-Object System.Drawing.Bitmap $w, $hgt
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($r.L, $r.T, 0, 0, $bmp.Size)
    $bmp.Save("$Out.png")
    "client=${w}x${hgt}" | Add-Content $log
}
catch { "ERROR $_ $($_.ScriptStackTrace)" | Add-Content $log }
