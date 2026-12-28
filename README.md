# WGTerminal

The terminal of the film *WarGames* (1983) for the Windows console.

- **The font** is the character set of the video board that drove the screens of the film, a
  [Solid State Music VB3](https://www.s100computers.com/Hardware%20Folder/SSM/VB3/VB3.htm)
  (S-100 bus, 1980): its 95 ASCII characters are read from the printed dump of the board's
  optional character EPROM (1981), and checked on the film frames. It comes in
  three versions, listed below.
- **The skin** is a PowerShell module: phosphor colours measured on the film, block cursor, in a
  window of its own.

| Version (`-Font`) | Name in the Windows font list | What it is |
|---|---|---|
| **Faithful** | `WGT Faithful` | the image of the ROM, dot for dot |
| **Movie** | `WGT Movie` | the look of the film |
| **Comfort** | `WGT Comfort` | for everyday use, with `i` and `l` redrawn; the one the shortcuts open |

A frame of the film, then the same screen replayed in a real console window with each font:

![The film, at 0:30](dist/scene-film.png)

![Faithful: the character ROM, dot for dot](dist/scene-faithful.png)

![Movie: the look of the film](dist/scene-movie.png)

![Comfort: everyday use, i and l redrawn](dist/scene-comfort.png)

## Installation

```powershell
powershell -ExecutionPolicy Bypass -File .\Install.ps1
```

Options: `-Desktop` puts a shortcut for every theme on the desktop; `-Font Movie` or `-Font Faithful`
makes the shortcuts open that font instead of Comfort.

Then double-click **WOPR** on the desktop: the Blue theme with the Comfort font.

No administrator rights needed: fonts go to `%LOCALAPPDATA%\Microsoft\Windows\Fonts`, the module to
`Documents\PowerShell\Modules` and `Documents\WindowsPowerShell\Modules`, shortcuts to
*Start menu > WGTerminal* and the desktop. `Uninstall.ps1` removes everything. The fonts are
already built, Python is only needed to rebuild them.

The shortcuts work as they are. To type `Start-WGTerminal` or `Set-WGTheme` in a console of your own,
Windows PowerShell must be allowed to load modules, which it is not by default:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, once.

Tested on Windows 10 (build 17763) with its classic console window, in Windows PowerShell 5.1 and
PowerShell 7, and on Windows 11 (build 26200) with Windows Terminal installed as the default
terminal: `Start-WGTerminal` and the shortcuts open the window with `conhost.exe`, so it stays a
classic console window instead of becoming a Windows Terminal tab, where the font and colours
would be ignored.

## Usage

| Command | Effect |
|---|---|
| `Start-WGTerminal Blue` | opens a **new** skinned PowerShell window; your usual console is untouched |
| `Start-WGTerminal Blue -Font Movie` | the same window with the font as it looks in the film |
| `Start-WGTerminal Blue -Font Faithful` | the same window with the bare dots of the ROM |
| `Set-WGTheme Green -Size 40` | skins the current console |
| `Reset-WGTheme` | puts it back as it was |
| `Get-WGTheme` | lists the themes |

Themes. The first four are measured on the film frames (brightest phosphor pixels, median of the
background):

| Theme | Text | Background | Source |
|---|---|---|---|
| `Blue` | `#8AD2FF` | `#262324` | David Lightman's screen, 0:21; the values published by M. Walden |
| `Joshua` | `#A8F1FE` | `#12152D` | dialogue with Joshua, 0:39–0:41 |
| `Green` | `#6EEB9A` | `#020503` | launch console in the silo, 0:04 |
| `Norad` | `#A0E8CE` | `#020204` | NORAD, "CHANGES LOCKED OUT", 1:44 |
| `Amber` | `#FFB000` | `#140C00` | not in the film |
| `White` | `#E6EEFF` | `#0C0D10` | not in the film |

Options shared by `Set-WGTheme` and `Start-WGTerminal`:

- `-Font Comfort` (default): for everyday use; `Movie`: as in the film; `Faithful`: the dots of
  the ROM. See "The font" below.
- `-Size`: cell height in real pixels. `Comfort` and `Movie`: default 30 (12×30 cell), or 60 from
  150 % display scaling; 40 gives a 16×40 cell. `Faithful`: **20 and 40 fall exactly on the grid**
  (8×20 or 16×40 cell); default 20, or 40. Display scaling is compensated; if the window moves to
  another screen, run `Set-WGTheme` again.
- `-Palette Mono` (default): the 16 console colours become brightness levels of the phosphor;
  `Tinted` leaves them a hint of hue (reddish errors, and so on).

Quick start: the **WOPR** shortcut on the desktop opens the Blue theme; *Start menu > WGTerminal*
holds one shortcut per theme ("WOPR - Blue" is the Blue theme). All open the Comfort font
unless `Install.ps1` was given another `-Font`; "WOPR - Blue (Movie)" and "WOPR - Blue (Faithful)"
open the Blue theme with the two other fonts. The
folder is also reached with Windows + R, `shell:programs\WGTerminal`; the Start menu may only
show it after signing out and in again.

### Changing the look of an open window

`Set-WGTheme` works at any time in a window, whether it was opened by a shortcut, by
`Start-WGTerminal` or is your ordinary PowerShell console:

```powershell
Set-WGTheme Green                        # another colour, Comfort font
Set-WGTheme Blue -Font Movie             # another font
Set-WGTheme Amber -Font Faithful -Size 40 -NoClear    # everything at once, without clearing the screen
Reset-WGTheme                            # back to what the window was
```

Always name the theme: `Set-WGTheme -Font Movie` alone goes back to `Blue`. The change lasts as
long as the window; the shortcuts keep opening what `Install.ps1` gave them.

A program that takes over the window keeps the look the window had when it started, and the
commands it runs itself may go to a hidden console of its own, where `Set-WGTheme` changes nothing
you can see (this is the case of Claude Code). Set the theme first, then start the program:

```powershell
Set-WGTheme Blue
claude
```

To get the skin in every PowerShell session, add `Set-WGTheme Blue` to `$PROFILE`.
In a Windows Terminal tab the skin does not show (font and colours stay those of the tab): open
it with `Start-WGTerminal` or a shortcut, or start a classic console with `conhost.exe powershell`
first. For Windows Terminal itself, the colour schemes are in
`powershell/windows-terminal-schemes.json`; this is untested.

## The font

The 95 ASCII glyphs are the content of the "6×7" character EPROM of the Solid State Music VB3
board (see "The original ROM"). The project started from Michael Walden's transcription of the
film frames, which turned out to match the ROM for 81 glyphs; it no longer depends on it.

Three files in `dist/fonts`, 794 glyphs each, built by `font/build.py` from 8×10 matrices written
as text (`font/src/*.txt`):

| Version | File | Family name | What it is |
|---|---|---|---|
| **Faithful** | `WGTerminal-Faithful.ttf` | WGT Faithful | the image of the ROM: every dot a full block, exactly where the ROM puts it |
| **Movie** | `WGTerminal-Movie.ttf` | WGT Movie | the look of the film: the same dots, drawn as the tube shows them |
| **Comfort** | `WGTerminal-Comfort.ttf` | WGT Comfort | everyday use: the Movie strokes, with `i` and `l` redrawn |

**Faithful** is the plain data, and the place to start if you want to make your own version: edit
the matrices in `font/src/*.txt`, or write another pen function next to `draw_faithful` and
`draw_movie` in `font/build.py`, and run the script. Its outlines are plain rectangles.

**Movie** aims at what the camera saw. On the tube of the film the spot of the beam is wider than a
dot and the phosphor glows: a stroke one dot wide looks nearly two, and the dark gap between
scanlines almost closes. Each run of dots is drawn as a rounded dash that spills 0.38 dot over
each side and fills 80 % of the height of its row (`MOVIE_BLEED`, `MOVIE_THICKNESS` in
`font/build.py`), which agrees with the blur measured on the frames. The glyphs are those of the
ROM, untouched.

**Comfort** is what we make of it for daily work in a console. In the ROM, and in the film, `i` and
`l` are bare sticks one dot wide in the middle of a fixed cell, which leaves wide gaps around them
in running text ("Hello" on the screen of the film shows it). Comfort gives them a flag and a
foot, in the manner of the `1` and the `I` of the ROM; the accented `ì í î ï` follow. These
glyphs are in `font/src-comfort/*.txt`. Everything else is Movie.

A sample of the character set in Movie, Comfort and Faithful, from top to bottom:

![Sample of the three fonts: Movie, Comfort, Faithful](dist/specimen.png)

### Checking on the film frames

`tools/fit.py` fits a dot lattice (position, pitch, slope, blur) to each readable line of text in
the 14 frames, about a hundred lines, then `tools/compare.py` redraws the font on that lattice
under the film image. Result: `dist/verification.png` (film above, font below).

- **No glyph visible in the frames contradicts the font**, `(` apart (see "The original ROM"): all
  capitals except X, the digits, `a c d e g h i l m n o p s t v`, and `# ' ) * , - . : ? { }`. The
  serifs of D, B, I and T, the dot of `?` hanging below the baseline: all of it is in the film.
- `tools/identify.py` puts a figure on it: each character on the screen is compared with the 95
  glyphs of the font, and **956 of 1067 are recognised as themselves** (95 % where a dot covers more
  than 2.4 image pixels, 87 % where it covers less than 1.9). The confusions are between
  neighbouring shapes: `I` and `[`, `R` and `P`, `O` and `C`.
- Few glyphs can be followed dot by dot: digits other than 1 and 2 and the lowercase letters only
  appear small (1.3 to 2 image pixels per dot), and the blur fills the gaps between close strokes.
- The other glyphs cannot be checked with these frames (resolution, or never on screen). They
  rest on the ROM of the video board alone, see "The original ROM".
- **Proportions**: the measured cell is between 1:2.0 and 1:2.5 depending on the camera angle,
  1:2.4–2.5 on head-on shots. The font uses 1:2.5, that is 8×20 pixels: the proportion of an 80×24
  display on a 4:3 tube, a format confirmed by the 1984 article cited below.
- **Scanning**: in the film each dot row is a single scanline, neighbouring dots of a row merge
  into a continuous stroke, and the underline is a solid line on the tenth row of the cell. This is
  what `Movie` and `Comfort` draw.

### Cross-checking with other projects

| Project | Method | What it brings |
|---|---|---|
| [WarGames Terminal Fonts](https://mw.rat.bz/wgterm/), M. Walden | manual transcription of film frames, 2007 | the starting point of this project; 81 of its 95 glyphs are those of the ROM |
| [WOPR Tweaked](https://fontstruct.com/fontstructions/show/1854233/wopr-terminal-1), Lord Nightmare (CC BY-SA 3.0) | independent redrawing from frames, FontStruct, 2020 | a second transcription, compared dot by dot |
| [sirjamesp/WarGamesFont](https://github.com/sirjamesp/WarGamesFont) | none: it is "Glass TTY VT220" renamed | nothing, it is not the font of the film |
| [zompiexx/wargames](https://github.com/zompiexx/wargames), [alainfurter/woprcrt-terminal](https://github.com/alainfurter/woprcrt-terminal), [ldodds/scifi-terminals](https://github.com/ldodds/scifi-terminals) | simulators of the dialogues; borrowed fonts (Walden, WOPR Tweaked, VT323) | no work on the glyphs |

`tools/extract_ttf.py` reads a dot-matrix TrueType font back into 8×10 matrices. Applied to
*WOPR Tweaked* (copy found in the woprcrt-terminal repository, older than its November 2025
revision): **76 glyphs of 94 identical to Walden, 18 different** (``" $ % ( + 3 < > ? @ Z ^ _ ` j w | ~``).

- Three of these differences are settled by the frames, in favour of Walden: `3`, `?`, `Z`.
- Lord Nightmare himself states that `$`, `"`, `@`, `_`, `+`, `` ` ``, `~`, `j` are guesses.
- The ROM (below) settles the rest: Walden was right for `+ 3 > ? Z ^` and `` ` ``; for the eleven
  others (`" $ % ( < @ _ j w | ~`) his drawing is not that of the ROM.

### Hardware origin

The CompuPro article ["Making WarGames"](http://bitsavers.org/magazines/Mini-Micro_Systems/198406_Making_Wargames.pdf)
(Mini-Micro Systems, June 1984) establishes that the display is **80 columns × 24 lines**, scanned
at 24 frames per second for the camera, and that the font is that of the stock ROM of an S-100
video board, in which 34 characters (the 32 control characters and two others that were not used)
were replaced by line segments to draw the maps.
Lord Nightmare believed it had been designed for the film; the article says otherwise.

The article does not name the board, and accounts differ (STB or Solid State Music). The
[SSM VB3A manual](https://www.s100computers.com/Hardware%20Folder/SSM/VB3/VB3.htm) describes an
alternate "6×7" character set in EPROM, recommended at 8 dots per character and 10 scans per row:
exactly the 8×10 cell measured on the film, with capitals 6 dots wide and 7 high. The instruction
sheet of the EPROM gives the settings for the 80×24 display of the article, 10 scans per row. The two internal
fonts of the CRT 8002 reproduced in the manual (7×11 and 5×7) are not that of the film.

### The original ROM

**The font of the film is that of the "6×7" EPROM of the Solid State Music VB3 board**, an S-100
video board. Herb Johnson
([retrotechnology.com, SSM page](https://www.retrotechnology.com/herbs_stuff/s_ssm.html)) found
and scanned the printed dump of this EPROM ("ROM CONTENTS", 2048 bytes, SSM 1981). The reading
below was made on his scan (`SSM_VB3_6by7ROM.JPG`, 8 MB), which is not in the repository; the same
dump is printed on page 97 of the
[VB3 manual](https://deramp.com/downloads/mfe_archive/010-S100%20Computers%20and%20Boards/01-Solid%20State%20Music/10-SSM%20S100%20Boards/SSM%20VB3%20Video/SSM-VB3.pdf).

- `tools/rom_ocr.py` reads the page: 128 lines of 16 bytes, one character per line, one byte per
  scanline, bit 6 on the left. Built-in check: the 384 digits of the address column, known in
  advance, are all read correctly. Output in `ssm_vb3_6x7.hex` and `ssm_vb3_6x7.bin`.
- Herb Johnson made a transcription of his own (OCR corrected by eye against the scan, then
  compared with a second OCR run by a colleague). Its 2048 bytes are identical to those read by
  `rom_ocr.py`: the content of the ROM rests on independent readings that agree.
- `tools/rom_compare.py` compares it with the matrices of the font. **81 glyphs of Walden's
  transcription out of 95 are identical to the ROM, to the dot**, among them every glyph checked on
  the film except `(`: such a coincidence is ruled out, the board is identified.
- The 14 others now follow the ROM: `! " $ % ( < @ _ j q w x | ~`. These are the glyphs Walden
  had guessed or misread. The three retouches of version 1.0 (`+`, `_`, `~`) were wrong as well:
  Walden's own `+` was that of the ROM. The bar `|` is solid over the ten scanlines, `_` sits on the
  baseline, `!` has a dot two scanlines high.
- The case of `(`: the ROM puts it one column further left than Walden, mirroring `)` as `<`
  mirrors `>`. In the frames it only appears in the phone numbers at 0:26, at 1.4 image pixels per
  dot. The eleven lines on the left, at the edge of the picture, all clearly favour Walden; the
  eleven on the right are divided (seven for the ROM). The frames do not settle it: the new PROM
  burned for the film may differ here. The ROM is followed.
- Codes 00 to 1F of the ROM are two-letter pictograms (NU, SH, SX...); these are, with two others,
  the ones the production replaced by line segments. They are not in the font.
- Byte 7F5 is printed `0A` where the checkerboard of character 7F would suggest `2A`; all the
  readings agree on it, so it is what the page says: a typo in the printout or the real content,
  to be checked on a chip.

### What was added

- Metrics: the em is the cell height, so the dots of `Faithful` fall on whole pixels at 20 px and
  40 px (Walden's TTFs only do at 14, 43 and 57).
- Accented letters and Windows-1252 signs, box drawing (single and double), blocks and shades,
  arrows, maths of code pages 437/850, Greek with its accents and breathings. None of these exist
  in the film: they are drawn in the same style, on the same matrix. The accents of Greek capitals
  sit above the letter, not beside it: a cell of 8 dots has no room for that.
- `Faithful` asks for black-and-white rendering (`gasp` table); `Movie` and `Comfort` are smoothed.

### Rebuilding

```
pip install fonttools pillow numpy scipy
python font/build.py                      # -> dist/fonts
python tools/specimen.py dist/specimen.png
python tools/fit.py                       # ~10 min, -> tools/fits.pkl
python tools/compare.py out.png 15 src    # film against font
python tools/identify.py                  # film characters recognised among the 95 glyphs
python -I tools/rom_ocr.py "references/SSM VB3/SSM_VB3_6by7ROM.JPG" "references/SSM VB3/ssm_vb3_6x7"
python tools/rom_compare.py "references/SSM VB3/ssm_vb3_6x7.hex"      # ROM against font
```

The four pictures at the top: `tools/scene.ps1` replays the frame in a console window of its own
and saves a screenshot, once per font, then `python tools/comparison.py shots dist` labels them and
adds the frame.

## Project status

As of 14 October 2026: font and skin finished, installed and tested (Windows PowerShell 5.1 and
PowerShell 7, Windows 10 console build 17763, display at 125 %; Windows 11 build 26200 with
Windows Terminal as the default terminal).

- 1.0: glyphs transcribed from the film frames (Walden's font, checked and retouched).
- 1.1: the 95 ASCII characters are those of the SSM VB3 EPROM, received from Herb Johnson on
  13 October 2026.
- 2.0: three fonts, Faithful, Movie and Comfort, replace the Solid, Scan and CRT renderings of
  versions 1.x. `Install.ps1` removes the old fonts and shortcuts. Since 14 October 2026 the
  window is opened with `conhost.exe` (Windows 11) and a **WOPR** shortcut is put on the desktop.
- 2.1 (14 October 2026): no more empty boxes. Superscript letters and digits (`1ʳᵉ`, `3ᵉ`, `nᵒ`),
  the signs printed by command-line tools such as Claude Code (`⎿ ✻ ❯ ⏵ ☐ ✔ ⚠`…), and every space,
  hyphen and zero-width character of Unicode mapped to an existing glyph. Every character of a
  French AZERTY keyboard, dead keys included, was already there.
- 2.2 (22 December 2026): one-colour `✅ ❌ ⭐ ⚡ ⏳`, and `◐ ◑ ⏺ ★`. The box that the Windows
  console draws before every other emoji is gone; the emoji itself comes from a Windows font, so
  one that this Windows does not know is still a box.
- 2.3 (28 December 2026): the whole Greek alphabet, with the accents, breathings and iota subscript
  of ancient Greek, and the signs of papyrus editions (lunate sigma, `⟦ ⟧`, dot below). The shortcuts
  now work with the default execution policy of Windows and from a downloaded ZIP; a window opened
  from a Windows Terminal tab obeys `Set-WGTheme`. Messages and shortcut names in English. The
  Faithful font is called `WGT Faithful`, like the two others (it was `WGTerminal`). Count of
  Walden's glyphs corrected (81, not 80); `tools/identify.py` added.

Open points, minor:

- the position of `(` in the film (see "The original ROM"): an HD (Blu-ray) frame of the phone
  number scene, added to `references/` and to `tools/lines.py`, would confirm it;
- byte 7F5 of the ROM;
- `¡` (not in the ROM) is still the `!` of version 1.0 turned upside down, not that of the ROM.

## Repository layout

| Folder | Content |
|---|---|
| `references/` | film frames and Walden's font (as supplied); `SSM VB3/`: the EPROM dump as read (`.hex`, `.bin`); the scan is not included |
| `font/src/*.txt` | the glyphs, as 8×10 matrices that can be read and edited by hand; `font/src-comfort/` holds the glyphs redrawn for Comfort |
| `font/build.py`, `font/generated.py` | builds the three TTFs; accents, boxes and blocks are generated by rule |
| `dist/` | built fonts, the four scene pictures, specimen, verification sheet |
| `powershell/WGTerminal/` | the module (themes, font, separate window) |
| `tools/` | measurement on the frames (`fit.py`, `compare.py`, `identify.py`, `report.py`; the lines of text are in `lines.py`), reading of the ROM (`rom_ocr.py`, `rom_compare.py`), reading back a TTF (`extract_ttf.py`), console tests and screenshots (`contest.ps1`, `shot.ps1`, `scene.ps1`, `comparison.py`) |
| `Install.ps1`, `Uninstall.ps1` | per-user installation, no administrator rights |

## Known limits

- Windows 10 console (build 17763): the block cursor stays grey-white, its colour cannot be set.
- The fonts have short names on purpose (under 16 characters): given a longer font name, this
  console ignores it without any message and shows another font. "WGTerminal Movie" has 16, hence
  "WGT Movie" and its two sisters.
- At a size that is not a multiple of 20 real pixels, the dot rows of `Faithful` are uneven.
- This console applies ClearType despite the black-and-white request of `Faithful`: the dots keep
  a thin coloured fringe on their left and right edges, and one-pixel strokes (size 20) come out
  slightly dimmer than the theme colour.
- The console has no glow effect: `Movie` gives the strokes the weight they have in the film, not
  the halo around them.

## Licence

**CC BY-NC-SA 4.0** (full text in [`LICENSE`](LICENSE)): non-commercial use, attribution kept. This
is the licence of *WarGames Terminal Fonts* by Michael Walden (2007–2025, https://mw.rat.bz/wgterm), from which the project
started and whose files are kept in `references/` for comparison. The ASCII glyphs themselves are
the 1981 character set of the Solid State Music VB3 board.

The dump of the SSM VB3 EPROM was found, scanned and transcribed by Herb Johnson, who preserves
and distributes the Solid State Music documentation:
https://www.retrotechnology.com/herbs_stuff/s_ssm.html. Without his help the board could not have
been identified; many thanks to him.

The frames of *WarGames* in `references/` and in the pictures above are shown for comparison only
and belong to the owners of the film.
