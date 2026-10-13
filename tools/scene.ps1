# Replays a screen of the film in this (new) console window and saves a screenshot of it.
# Launch it in a window of its own:
#   Start-Process powershell '-NoProfile -ExecutionPolicy Bypass -File tools\scene.ps1 -Font Movie -Out movie.png' -Wait
# The scene is the "Help Logon" frame (references\0.30.09*.jpg): same text, same place, same field of view.
param([string]$Font = 'Comfort', [string]$Theme = 'Blue', [int]$Size = 40, [string]$Out = "$env:TEMP\wgt-scene.png")
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System; using System.Runtime.InteropServices;
public static class WgtScene {
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("kernel32.dll")] public static extern IntPtr GetConsoleWindow();
  [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint flags);
}
'@
[void][WgtScene]::SetProcessDPIAware()
$columns, $rows = 58, 14            # what the frame shows of the 80x24 screen
$scene = @(                         # row, column, text
    @(1, 7, 'LOGON:  Help Logon'),
    @(3, 7, 'HELP NOT AVAILABLE'),
    @(6, 7, 'LOGON:  Help Games'),
    @(8, 6, "'GAMES' REFERS TO MODELS, SIMULATIONS AND GAMES"),
    @(9, 6, "WHICH HAVE TACTICAL AND STRATEGIC APPLIC$([char]0x2588)")
)
try {
    Import-Module WGTerminal -Force
    Set-WGTheme $Theme -Font $Font -Size $Size
    [Console]::SetWindowSize($columns, $rows)
    [Console]::SetBufferSize($columns, $rows)
    [Console]::CursorVisible = $false
    Clear-Host
    foreach ($line in $scene) {
        [Console]::SetCursorPosition($line[1], $line[0])
        [Console]::Write($line[2])
    }
    $h = [WgtScene]::GetConsoleWindow()
    Start-Sleep -Milliseconds 900
    $r = New-Object WgtScene+RECT
    [void][WgtScene]::GetClientRect($h, [ref]$r)
    $w = $r.R; $hgt = $r.B
    $bmp = New-Object System.Drawing.Bitmap $w, $hgt
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    # the window draws itself into the bitmap: unlike a copy of the screen, this does not
    # depend on what happens to be in front of it
    $hdc = $g.GetHdc()
    $drawn = [WgtScene]::PrintWindow($h, $hdc, 3)      # PW_CLIENTONLY | PW_RENDERFULLCONTENT
    $g.ReleaseHdc($hdc)
    if (-not $drawn) { throw 'PrintWindow failed' }
    $bmp.Save($Out)
    $f = [WGTerminal.Native]::GetFont()
    "font='$($f.FaceName)' cell=$($f.dwFontSize.X)x$($f.dwFontSize.Y) client=${w}x${hgt}" | Set-Content "$Out.txt"
}
catch { "ERROR $_ $($_.ScriptStackTrace)" | Set-Content "$Out.txt" }
