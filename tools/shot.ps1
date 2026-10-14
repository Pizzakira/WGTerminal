# Launches Start-WGTerminal with the given arguments, screenshots the new window, closes it.
param([string]$Out, [string]$Theme = 'Blue', [string]$Font = 'Comfort', [int]$Size = 0, [int]$Wait = 5, [int]$ExistingPid = 0)
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System; using System.Runtime.InteropServices;
public static class Sh2 { [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L,T,R,B; }
 [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
 [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r); [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h); }
'@
[void][Sh2]::SetProcessDPIAware()
Import-Module WGTerminal -Force
if ($ExistingPid) { $id = $ExistingPid } else {
    $v = Start-WGTerminal $Theme -Font $Font -Size $Size -Verbose 4>&1 | Out-String
    if ($v -notmatch 'PID (\d+)') { throw "no pid: $v" }
    $id = [int]$Matches[1]
    Start-Sleep -Seconds $Wait
}
$p = Get-Process -Id $id
# launched through conhost.exe: the window belongs to the shell it started
$launcher = $null
if ($p.MainWindowHandle -eq 0) {
    $launcher = $p
    $child = Get-CimInstance Win32_Process -Filter "ParentProcessId=$id" | Select-Object -First 1
    if (-not $child) { throw "no window for pid $id" }
    $id = [int]$child.ProcessId
    $p = Get-Process -Id $id
}
[void][Sh2]::SetForegroundWindow($p.MainWindowHandle); Start-Sleep -Milliseconds 600
$r = New-Object Sh2+RECT; [void][Sh2]::GetWindowRect($p.MainWindowHandle, [ref]$r)
$bmp = New-Object System.Drawing.Bitmap ($r.R - $r.L), ($r.B - $r.T)
[System.Drawing.Graphics]::FromImage($bmp).CopyFromScreen($r.L, $r.T, 0, 0, $bmp.Size); $bmp.Save($Out)
"pid=$id title='$($p.MainWindowTitle)' window=$($r.R - $r.L)x$($r.B - $r.T)"
Stop-Process -Id $id
if ($launcher) { Stop-Process -Id $launcher.Id -ErrorAction SilentlyContinue }
