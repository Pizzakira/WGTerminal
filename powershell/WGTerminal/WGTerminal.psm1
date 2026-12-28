# WGTerminal - the terminal of the film WarGames (1983) as a skin for the Windows console.
# Works in Windows PowerShell 5.1 and PowerShell 7+, in the classic console host (conhost).

Set-StrictMode -Version 2

if (-not ('WGTerminal.Native' -as [type])) {
    Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;

namespace WGTerminal
{
    public static class Native
    {
        [StructLayout(LayoutKind.Sequential)]
        public struct COORD { public short X, Y; }

        [StructLayout(LayoutKind.Sequential)]
        public struct SMALL_RECT { public short Left, Top, Right, Bottom; }

        [StructLayout(LayoutKind.Sequential)]
        public struct CONSOLE_SCREEN_BUFFER_INFOEX
        {
            public uint cbSize;
            public COORD dwSize;
            public COORD dwCursorPosition;
            public ushort wAttributes;
            public SMALL_RECT srWindow;
            public COORD dwMaximumWindowSize;
            public ushort wPopupAttributes;
            public bool bFullscreenSupported;
            [MarshalAs(UnmanagedType.ByValArray, SizeConst = 16)]
            public uint[] ColorTable;
        }

        [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
        public struct CONSOLE_FONT_INFOEX
        {
            public uint cbSize;
            public uint nFont;
            public COORD dwFontSize;
            public uint FontFamily;
            public uint FontWeight;
            [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 32)]
            public string FaceName;
        }

        [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
        struct STARTUPINFO
        {
            public int cb;
            public string lpReserved, lpDesktop, lpTitle;
            public int dwX, dwY, dwXSize, dwYSize, dwXCountChars, dwYCountChars, dwFillAttribute, dwFlags;
            public short wShowWindow, cbReserved2;
            public IntPtr lpReserved2, hStdInput, hStdOutput, hStdError;
        }

        [StructLayout(LayoutKind.Sequential)]
        struct PROCESS_INFORMATION { public IntPtr hProcess, hThread; public int dwProcessId, dwThreadId; }

        [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
        static extern IntPtr CreateFile(string name, uint access, uint share, IntPtr sa, uint disposition, uint flags, IntPtr template);
        [DllImport("kernel32.dll", SetLastError = true)]
        static extern bool CloseHandle(IntPtr h);
        [DllImport("kernel32.dll", SetLastError = true)]
        static extern bool GetConsoleScreenBufferInfoEx(IntPtr h, ref CONSOLE_SCREEN_BUFFER_INFOEX info);
        [DllImport("kernel32.dll", SetLastError = true)]
        static extern bool SetConsoleScreenBufferInfoEx(IntPtr h, ref CONSOLE_SCREEN_BUFFER_INFOEX info);
        [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
        static extern bool GetCurrentConsoleFontEx(IntPtr h, bool max, ref CONSOLE_FONT_INFOEX info);
        [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
        static extern bool SetCurrentConsoleFontEx(IntPtr h, bool max, ref CONSOLE_FONT_INFOEX info);
        [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
        static extern bool CreateProcess(string app, System.Text.StringBuilder cmd, IntPtr pa, IntPtr ta, bool inherit,
            uint flags, IntPtr env, string dir, ref STARTUPINFO si, out PROCESS_INFORMATION pi);
        [DllImport("gdi32.dll", CharSet = CharSet.Unicode)]
        public static extern int AddFontResource(string path);
        [DllImport("gdi32.dll", CharSet = CharSet.Unicode)]
        public static extern bool RemoveFontResource(string path);
        [DllImport("user32.dll")]
        static extern IntPtr SendMessageTimeout(IntPtr hwnd, uint msg, IntPtr wp, IntPtr lp, uint flags, uint timeout, out IntPtr result);
        [DllImport("user32.dll")]
        static extern uint GetDpiForWindow(IntPtr hwnd);
        [DllImport("kernel32.dll")]
        static extern IntPtr GetConsoleWindow();

        static IntPtr Open()
        {
            // CONOUT$ rather than the standard handle: still the console when output is redirected
            IntPtr h = CreateFile("CONOUT$", 0xC0000000, 3, IntPtr.Zero, 3, 0, IntPtr.Zero);
            if (h == new IntPtr(-1)) throw new InvalidOperationException("No console attached to this process.");
            return h;
        }

        public static CONSOLE_SCREEN_BUFFER_INFOEX GetScreen()
        {
            IntPtr h = Open();
            try
            {
                var i = new CONSOLE_SCREEN_BUFFER_INFOEX();
                i.cbSize = (uint)Marshal.SizeOf(typeof(CONSOLE_SCREEN_BUFFER_INFOEX));
                if (!GetConsoleScreenBufferInfoEx(h, ref i)) throw new System.ComponentModel.Win32Exception();
                return i;
            }
            finally { CloseHandle(h); }
        }

        public static void SetScreen(CONSOLE_SCREEN_BUFFER_INFOEX i)
        {
            IntPtr h = Open();
            try
            {
                // the API reads srWindow as exclusive although it reports it inclusive:
                // without this the window loses one row and one column on every call
                i.srWindow.Right++;
                i.srWindow.Bottom++;
                if (!SetConsoleScreenBufferInfoEx(h, ref i)) throw new System.ComponentModel.Win32Exception();
            }
            finally { CloseHandle(h); }
        }

        public static CONSOLE_FONT_INFOEX GetFont()
        {
            IntPtr h = Open();
            try
            {
                var f = new CONSOLE_FONT_INFOEX();
                f.cbSize = (uint)Marshal.SizeOf(typeof(CONSOLE_FONT_INFOEX));
                if (!GetCurrentConsoleFontEx(h, false, ref f)) throw new System.ComponentModel.Win32Exception();
                return f;
            }
            finally { CloseHandle(h); }
        }

        public static void SetFont(string face, short height, short width, uint family, uint weight)
        {
            IntPtr h = Open();
            try
            {
                var f = new CONSOLE_FONT_INFOEX();
                f.cbSize = (uint)Marshal.SizeOf(typeof(CONSOLE_FONT_INFOEX));
                f.dwFontSize.X = width;
                f.dwFontSize.Y = height;
                f.FontFamily = family;
                f.FontWeight = weight;
                f.FaceName = face;
                if (!SetCurrentConsoleFontEx(h, false, ref f)) throw new System.ComponentModel.Win32Exception();
            }
            finally { CloseHandle(h); }
        }

        public static uint ConsoleDpi()
        {
            IntPtr w = GetConsoleWindow();
            if (w == IntPtr.Zero) return 96;
            try { uint d = GetDpiForWindow(w); return d == 0 ? 96 : d; } catch (EntryPointNotFoundException) { return 96; }
        }

        public static void BroadcastFontChange()
        {
            IntPtr r;
            SendMessageTimeout(new IntPtr(0xFFFF), 0x001D, IntPtr.Zero, IntPtr.Zero, 2, 1000, out r);
        }

        // Starts a program in a new console window whose title is set at creation: the console
        // host then loads its settings (font, colours, size) from HKCU\Console\<title>.
        public static int StartInNewConsole(string commandLine, string title, string directory)
        {
            var si = new STARTUPINFO();
            si.cb = Marshal.SizeOf(typeof(STARTUPINFO));
            si.lpTitle = title;
            PROCESS_INFORMATION pi;
            if (!CreateProcess(null, new System.Text.StringBuilder(commandLine), IntPtr.Zero, IntPtr.Zero, false,
                    0x00000010 /* CREATE_NEW_CONSOLE */, IntPtr.Zero, directory, ref si, out pi))
                throw new System.ComponentModel.Win32Exception();
            CloseHandle(pi.hThread);
            CloseHandle(pi.hProcess);
            return pi.dwProcessId;
        }
    }
}
'@
}

# Colours measured on the film frames (brightest phosphor pixels / median of the dark screen).
$script:Themes = [ordered]@{
    Blue   = @{ Fg = '#8AD2FF'; Bg = '#262324'; Film = $true;  About = "David Lightman's screen (IMSAI, 0:21) - sky blue" }
    Joshua = @{ Fg = '#A8F1FE'; Bg = '#12152D'; Film = $true;  About = "Dialogue with Joshua (0:39-0:41) - cyan on midnight blue" }
    Green  = @{ Fg = '#6EEB9A'; Bg = '#020503'; Film = $true;  About = "Launch console in the silo (0:04) - phosphor green" }
    Norad  = @{ Fg = '#A0E8CE'; Bg = '#020204'; Film = $true;  About = "NORAD, CHANGES LOCKED OUT (1:44) - sea green" }
    Amber  = @{ Fg = '#FFB000'; Bg = '#140C00'; Film = $false; About = "Amber phosphor, P3 (not in the film)" }
    White  = @{ Fg = '#E6EEFF'; Bg = '#0C0D10'; Film = $false; About = "White phosphor, P4 (not in the film)" }
}
$script:Fonts = @{ Faithful = 'WGT Faithful'; Movie = 'WGT Movie'; Comfort = 'WGT Comfort' }
$script:Saved = $null

# Brightness of the 16 console colours on a one-colour tube. Above 1 the phosphor saturates
# towards white, as the over-driven strokes do in the film.
$script:Levels = @(0, 0.45, 0.65, 0.70, 0.55, 0.60, 0.80, 1.00, 0.45, 0.70, 0.92, 1.25, 0.85, 0.90, 1.35, 1.60)
$script:Classic = '#0C0C0C', '#0037DA', '#13A10E', '#3A96DD', '#C50F1F', '#881798', '#C19C00', '#CCCCCC',
                  '#767676', '#3B78FF', '#16C60C', '#61D6D6', '#E74856', '#B4009E', '#F9F1A5', '#F2F2F2'

function ConvertTo-Rgb([string]$Hex) {
    $h = $Hex.TrimStart('#')
    , @([Convert]::ToInt32($h.Substring(0, 2), 16), [Convert]::ToInt32($h.Substring(2, 2), 16), [Convert]::ToInt32($h.Substring(4, 2), 16))
}

function Get-WGPalette {
    <#
    .SYNOPSIS
    Computes the 16-colour console table of a theme, as '#RRGGBB' strings.
    #>
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][string]$Theme,
        [ValidateSet('Mono', 'Tinted')][string]$Palette = 'Mono'
    )
    $t = $script:Themes[$Theme]
    if (-not $t) { throw "Unknown theme: $Theme. Themes: $($script:Themes.Keys -join ', ')" }
    $fg = ConvertTo-Rgb $t.Fg
    $bg = ConvertTo-Rgb $t.Bg
    for ($i = 0; $i -lt 16; $i++) {
        $l = $script:Levels[$i]
        $c = foreach ($k in 0..2) {
            if ($l -le 1) { $bg[$k] + ($fg[$k] - $bg[$k]) * $l }
            else { $fg[$k] + (255 - $fg[$k]) * ($l - 1) }
        }
        if ($Palette -eq 'Tinted' -and $i -ne 0 -and $i -ne 7 -and $i -ne 15) {
            $o = ConvertTo-Rgb $script:Classic[$i]
            $c = foreach ($k in 0..2) { $c[$k] * 0.55 + $o[$k] * 0.45 }
        }
        '#{0:X2}{1:X2}{2:X2}' -f [int]$c[0], [int]$c[1], [int]$c[2]
    }
}

function ConvertTo-ColorRef([string]$Hex) {
    $c = ConvertTo-Rgb $Hex
    [uint32]($c[0] -bor ($c[1] -shl 8) -bor ($c[2] -shl 16))
}

function Get-WGTheme {
    <#
    .SYNOPSIS
    Lists the available themes.
    #>
    [CmdletBinding()]
    param()
    foreach ($k in $script:Themes.Keys) {
        $t = $script:Themes[$k]
        [pscustomobject]@{ Theme = $k; Text = $t.Fg; Background = $t.Bg; Film = $t.Film; Description = $t.About }
    }
}

function Get-WGDefaultSize([string]$Font) {
    # Faithful: 20 px gives one screen pixel per dot (two per dot row); 40 px doubles it on dense
    # screens. Movie and Comfort are smoothed and need room for their round strokes: 30 px
    # (12x30 cell), or 60.
    $dense = [WGTerminal.Native]::ConsoleDpi() -ge 144
    if ($Font -ne 'Faithful') { if ($dense) { 60 } else { 30 } }
    elseif ($dense) { 40 } else { 20 }
}

function ConvertTo-WGLogicalSize([int]$Pixels) {
    # The console host multiplies the font size it is given by the scaling of the screen
    # (125 % -> x1.25). Sizes are asked for in real pixels, so divide first.
    $dpi = [WGTerminal.Native]::ConsoleDpi()
    $logical = [math]::Max(1, [int][math]::Round($Pixels * 96 / $dpi))
    $real = $logical * $dpi / 96
    if ($real % 10 -ne 0) {
        Write-Verbose "Display scaling $([int]($dpi / 0.96)) %: the cell will be $real px high, the scanlines will not fall on whole pixels."
    }
    $logical
}

function Test-WGConhost {
    # Windows Terminal and other pseudo-console hosts ignore the console font and palette APIs
    -not ($env:WT_SESSION -or $env:TERM_PROGRAM -or $env:ConEmuPID)
}

function Set-WGTheme {
    <#
    .SYNOPSIS
    Turns the current console into the WarGames terminal: font, phosphor colour, block cursor.
    .PARAMETER Theme
    Blue, Joshua, Green, Norad (measured on the film), Amber, White.
    .PARAMETER Font
    Comfort (default): for everyday use, the Movie strokes with "i" and "l" redrawn to close the gaps around them.
    Movie: fat rounded strokes with thin scanline gaps, as the glowing tube shows them in the film.
    Faithful: every dot a full block, exactly as in the character ROM of the video board.
    .PARAMETER Size
    Cell height in real screen pixels.
    Comfort, Movie: default 30 (12x30 cell), or 60 on screens scaled 150 % and more; 40 gives a 16x40 cell.
    Faithful: multiples of 20 are pixel exact (20 = 8x20 cell, 40 = 16x40); default 20, or 40.
    .PARAMETER Palette
    Mono: the 16 colours become brightness levels of the phosphor. Tinted: they keep a hint of hue.
    .EXAMPLE
    Set-WGTheme Green -Size 40
    .EXAMPLE
    Set-WGTheme Blue -Font Faithful
    #>
    [CmdletBinding()]
    param(
        [Parameter(Position = 0)][ValidateSet('Blue', 'Joshua', 'Green', 'Norad', 'Amber', 'White')][string]$Theme = 'Blue',
        [ValidateSet('Faithful', 'Movie', 'Comfort')][string]$Font = 'Comfort',
        [ValidateScript({ $_ -eq 0 -or ($_ -ge 10 -and $_ -le 120) })][int]$Size = 0,
        [ValidateSet('Mono', 'Tinted')][string]$Palette = 'Mono',
        [switch]$NoClear,
        [switch]$Greeting
    )
    $colors = @(Get-WGPalette -Theme $Theme -Palette $Palette)
    $face = $script:Fonts[$Font]
    if (Test-WGConhost) {
        if (-not $script:Saved) { Save-WGState }
        if (-not $Size) { $Size = Get-WGDefaultSize $Font }
        [WGTerminal.Native]::SetFont($face, [int16](ConvertTo-WGLogicalSize $Size), 0, 0x36, 400)
        $got = [WGTerminal.Native]::GetFont()
        if ($got.FaceName -ne $face) {
            Write-Warning "The font '$face' is not installed (the console took '$($got.FaceName)'). Run Install.ps1."
        }
        $s = [WGTerminal.Native]::GetScreen()
        for ($i = 0; $i -lt 16; $i++) { $s.ColorTable[$i] = ConvertTo-ColorRef $colors[$i] }
        $s.wAttributes = 0x07
        $s.wPopupAttributes = 0x70
        [WGTerminal.Native]::SetScreen($s)
        try { [Console]::CursorSize = 100 } catch { }
    }
    else {
        # pseudo-console (Windows Terminal...): the palette goes through escape sequences,
        # the font has to be chosen in the terminal's own settings
        $e = [char]27
        $seq = for ($i = 0; $i -lt 16; $i++) {
            $c = ConvertTo-Rgb $colors[$i]
            # ANSI order differs from the console order: red and blue are swapped
            $n = (0, 4, 2, 6, 1, 5, 3, 7)[$i % 8] + 8 * [math]::Floor($i / 8)
            '{0}]4;{1};rgb:{2:x2}/{3:x2}/{4:x2}{0}\' -f $e, $n, $c[0], $c[1], $c[2]
        }
        $fg = ConvertTo-Rgb $colors[7]; $bg = ConvertTo-Rgb $colors[0]
        $seq += '{0}]10;rgb:{1:x2}/{2:x2}/{3:x2}{0}\' -f $e, $fg[0], $fg[1], $fg[2]
        $seq += '{0}]11;rgb:{1:x2}/{2:x2}/{3:x2}{0}\' -f $e, $bg[0], $bg[1], $bg[2]
        $seq += '{0}]12;rgb:{1:x2}/{2:x2}/{3:x2}{0}\' -f $e, $fg[0], $fg[1], $fg[2]
        $seq += "$e[2 q"
        [Console]::Write(-join $seq)
        Write-Verbose "This terminal is not conhost: choose the font '$face' in its own settings."
    }
    Set-WGReadLineColors
    $Host.UI.RawUI.ForegroundColor = 'Gray'
    $Host.UI.RawUI.BackgroundColor = 'Black'
    $Host.UI.RawUI.WindowTitle = 'WOPR'
    if (-not $NoClear) { Clear-Host }
    if ($Greeting) { Show-WGGreeting }
}

function Set-WGReadLineColors {
    if (-not (Get-Module PSReadLine)) { return }
    $c = @{
        Command = 'White'; Keyword = 'Yellow'; String = 'Cyan'; Number = 'White'; Variable = 'Green'
        Operator = 'Gray'; Parameter = 'Gray'; Type = 'Gray'; Member = 'Gray'; Default = 'Gray'
        Comment = 'DarkGray'; Error = 'Red'; ContinuationPrompt = 'Gray'; Emphasis = 'White'; Selection = 'DarkCyan'
    }
    $known = (Get-PSReadLineOption).PSObject.Properties.Name
    foreach ($k in 'InlinePrediction', 'ListPrediction', 'ListPredictionSelected', 'ListPredictionTooltip') {
        if ($known -contains "${k}Color") { $c[$k] = 'DarkGray' }
    }
    if ($known -contains 'ListPredictionSelectedColor') { $c['ListPredictionSelected'] = 'DarkCyan' }
    try { Set-PSReadLineOption -Colors $c } catch { Write-Verbose "PSReadLine : $_" }
}

function Save-WGState {
    $rl = $null
    if (Get-Module PSReadLine) {
        $o = Get-PSReadLineOption
        $rl = @{}
        foreach ($p in $o.PSObject.Properties) {
            if ($p.Name -like '*Color' -and $p.Name -ne 'ErrorBackgroundColor' -and $p.Value) { $rl[$p.Name -replace 'Color$'] = $p.Value }
        }
    }
    $script:Saved = @{
        Screen = [WGTerminal.Native]::GetScreen()
        Font = [WGTerminal.Native]::GetFont()
        Cursor = [Console]::CursorSize
        Title = $Host.UI.RawUI.WindowTitle
        Fg = $Host.UI.RawUI.ForegroundColor
        Bg = $Host.UI.RawUI.BackgroundColor
        ReadLine = $rl
    }
}

function Reset-WGTheme {
    <#
    .SYNOPSIS
    Puts the console back as it was before the first Set-WGTheme of this session.
    #>
    [CmdletBinding()]
    param()
    if (-not $script:Saved) { Write-Warning "Nothing to restore in this session."; return }
    $s = $script:Saved
    [WGTerminal.Native]::SetFont($s.Font.FaceName, $s.Font.dwFontSize.Y, 0, $s.Font.FontFamily, $s.Font.FontWeight)
    $now = [WGTerminal.Native]::GetScreen()
    $now.ColorTable = $s.Screen.ColorTable
    $now.wAttributes = $s.Screen.wAttributes
    $now.wPopupAttributes = $s.Screen.wPopupAttributes
    [WGTerminal.Native]::SetScreen($now)
    try { [Console]::CursorSize = $s.Cursor } catch { }
    $Host.UI.RawUI.ForegroundColor = $s.Fg
    $Host.UI.RawUI.BackgroundColor = $s.Bg
    $Host.UI.RawUI.WindowTitle = $s.Title
    if ($s.ReadLine) { try { Set-PSReadLineOption -Colors $s.ReadLine } catch { Write-Verbose "PSReadLine : $_" } }
    $script:Saved = $null
    Clear-Host
}

function Set-WGConsoleProfile {
    # Registers HKCU\Console\<Title>: a console window created with that title opens directly
    # with the font, colours and size of the theme, before any PowerShell code has run.
    param([string]$Title, [string]$Theme, [string]$Font, [int]$Size, [string]$Palette, [int]$Columns = 80, [int]$Rows = 25)
    $key = "HKCU:\Console\$Title"
    if (-not (Test-Path $key)) { New-Item $key -Force | Out-Null }
    $colors = @(Get-WGPalette -Theme $Theme -Palette $Palette)
    for ($i = 0; $i -lt 16; $i++) {
        $v = ConvertTo-ColorRef $colors[$i]
        Set-ItemProperty $key -Name ('ColorTable{0:D2}' -f $i) -Value ([BitConverter]::ToInt32([BitConverter]::GetBytes($v), 0)) -Type DWord
    }
    Set-ItemProperty $key -Name FaceName -Value $script:Fonts[$Font] -Type String
    Set-ItemProperty $key -Name FontFamily -Value 0x36 -Type DWord
    Set-ItemProperty $key -Name FontWeight -Value 400 -Type DWord
    Set-ItemProperty $key -Name FontSize -Value ($Size -shl 16) -Type DWord
    Set-ItemProperty $key -Name ScreenColors -Value 0x07 -Type DWord
    Set-ItemProperty $key -Name PopupColors -Value 0x70 -Type DWord
    Set-ItemProperty $key -Name CursorSize -Value 100 -Type DWord
    Set-ItemProperty $key -Name CursorColor -Value ([BitConverter]::ToInt32([BitConverter]::GetBytes((ConvertTo-ColorRef $colors[7])), 0)) -Type DWord
    Set-ItemProperty $key -Name WindowSize -Value (($Rows -shl 16) -bor $Columns) -Type DWord
    Set-ItemProperty $key -Name ScreenBufferSize -Value ((3000 -shl 16) -bor $Columns) -Type DWord
}

function Start-WGTerminal {
    <#
    .SYNOPSIS
    Opens a separate PowerShell window dressed as the WarGames terminal; your usual console is untouched.
    .PARAMETER Shell
    Executable to run. Default: the PowerShell that runs this command.
    .EXAMPLE
    Start-WGTerminal Green -Size 40
    .EXAMPLE
    Start-WGTerminal Joshua -Font Movie
    #>
    [CmdletBinding()]
    param(
        [Parameter(Position = 0)][ValidateSet('Blue', 'Joshua', 'Green', 'Norad', 'Amber', 'White')][string]$Theme = 'Blue',
        [ValidateSet('Faithful', 'Movie', 'Comfort')][string]$Font = 'Comfort',
        [ValidateScript({ $_ -eq 0 -or ($_ -ge 10 -and $_ -le 120) })][int]$Size = 0,
        [ValidateSet('Mono', 'Tinted')][string]$Palette = 'Mono',
        [string]$Shell = (Get-Process -Id $PID).Path,
        [switch]$NoGreeting
    )
    if (-not $Size) { $Size = Get-WGDefaultSize $Font }
    $title = 'WOPR'
    Set-WGConsoleProfile -Title $title -Theme $Theme -Font $Font -Size (ConvertTo-WGLogicalSize $Size) -Palette $Palette
    $manifest = Join-Path $PSScriptRoot 'WGTerminal.psd1'
    $inner = "Import-Module '$($manifest -replace "'", "''")'; Set-WGTheme $Theme -Font $Font -Size $Size -Palette $Palette"
    if (-not $NoGreeting) { $inner += ' -Greeting' }
    # opened from a Windows Terminal tab, the new window would inherit the variables Test-WGConhost looks at
    $inner = 'Remove-Item Env:WT_SESSION, Env:TERM_PROGRAM, Env:ConEmuPID -ErrorAction SilentlyContinue; ' + $inner
    $cmd = '"{0}" -NoLogo -NoExit -Command "{1}"' -f $Shell, $inner
    # Windows 11 hands a new console to Windows Terminal, which ignores the font and colours:
    # conhost.exe named on the command line keeps the classic console window
    $conhost = Join-Path ([Environment]::SystemDirectory) 'conhost.exe'
    if (Test-Path $conhost) { $cmd = '"{0}" {1}' -f $conhost, $cmd }
    $id = [WGTerminal.Native]::StartInNewConsole($cmd, $title, (Get-Location -PSProvider FileSystem).Path)
    Write-Verbose "WOPR console started (PID $id)."
}

function Write-WGTyped {
    <#
    .SYNOPSIS
    Prints text one character at a time, at the pace of the WOPR.
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory, Position = 0, ValueFromPipeline)][AllowEmptyString()][string]$Text, [int]$DelayMs = 22)
    process {
        foreach ($ch in $Text.ToCharArray()) {
            [Console]::Write($ch)
            if ($ch -ne ' ') { Start-Sleep -Milliseconds $DelayMs }
        }
        [Console]::WriteLine()
    }
}

function Show-WGGreeting {
    <#
    .SYNOPSIS
    The WOPR logon exchange.
    #>
    [CmdletBinding()]
    param()
    Write-WGTyped ''
    Write-WGTyped 'GREETINGS PROFESSOR FALKEN.'
    Write-WGTyped ''
    Write-WGTyped 'SHALL WE PLAY A GAME?'
    Write-WGTyped ''
}

Export-ModuleMember -Function Set-WGTheme, Reset-WGTheme, Get-WGTheme, Get-WGPalette, Start-WGTerminal, Write-WGTyped, Show-WGGreeting, Set-WGConsoleProfile
