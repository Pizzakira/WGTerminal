
For information on these fonts, see my web page for this font pack:

WarGames Terminal Fonts By Michael Walden
 https://MW.Rat.bz/wgterm


License
-------
The WarGames font files in this pack (.TTF, .OTF, .FON, etc.) are my own work,
hereby licensed under a Creative Commons Attribution-NonCommercial-ShareAlike
4.0 International - CC BY-NC-SA 4.0 License.
https://CreativeCommons.org/licenses/by-nc-sa/4.0/
Attribution: By Michael Walden
Copyright: Transcribed and filled in by Michael Walden 2007 CC BY-NC-SA


WarGames Terminal Font file creation steps
------------------------------------------

Below are notes on how I created the fonts in the WarGames Terminal Font font
pack.  There are more steps that I have omitted and I am saying that for now
those steps are outside the scope of this file.  I may expand with details
in a future revision of the font pack.

The following three files are text files that I started with to create my
fonts.  Open them in a text editor to see the text character data.

WarGames Terminal N F.xpm
WarGames Terminal D F.xpm
WarGames Terminal R F.xpm

These files are images encoded in the XPM3 file format.  More information on
XPM3 files can be found on the following links:

X PixMap (XPM3) - Wikipedia
 https://en.Wikipedia.org/wiki/X_PixMap
XPM File Format Summary
 https://www.FileFormat.info/format/xpm/egff.htm
XPM Manual - The X PixMap Format - Version: 3.4i - September 10th 1996
 https://www.X.org/docs/XPM/xpm.pdf
libXpm (These are links that lead to the libxpm library)
 https://www.x.org/wiki/Releases/Download/
 https://www.x.org/releases/current/
 https://gitlab.freedesktop.org/xorg
 https://gitlab.freedesktop.org/xorg/lib
 https://gitlab.freedesktop.org/xorg/lib/libxpm  <<<<<<<<< HERE IT IS

I use these .XPM files with ImageMagic and convert them to .PNG files using the
following example ImageMagic commands:
 convert "WarGames Terminal N F.xpm" "WarGames Terminal N F.png"
 convert "WarGames Terminal D F.xpm" "WarGames Terminal D F.png"
 convert "WarGames Terminal R F.xpm" "WarGames Terminal R F.png"

The image in the .XPM file, which is converted into a .PNG file, is formatted as
described in the following text file:

How to Create Your Own Bitmap Font Writer Fonts.txt
(which is in the same folder as this ReadMe.txt file.)

If you want to get Bitmap Font Writer, go to the following url:

Bitmap Font Writer by Stefan Pettersson:  http://Stefan-Pettersson.nu/bmpfont

The following exceptions also need to be considered relative to the description
file above when working with Bitmap Font Writer Fonts for use with Fony:

When creating Bitmap Font Writer fonts for use with Fony, limit your color depth
to one bit per pixel black & white images.  Use white for the delimiter pixel
and for "on" pixels and use black for "off" pixels in you characters.  It is
recommended that you start each font at character 32 which represents a blank
space character.  You can use .PNG, .BMP, .JPG or .JPEG files with Fony, unlike
Bitmap Font Writer which only accepts .BMP files.  I recommend using .PNGs which
are losslessly compressed, unlike .BMP (which is not not compressed), .JPG and
.JPEG (which has lossy compression) files.

The .PNG files are now used as input to Fony by using:
File > Import > Bitmap Font Writer Font... > First Character: 32
 Basic Tab > Name: WarGames Terminal N F
                   WarGames Terminal D F
		   WarGames Terminal R F
 Basic Tab > Copyright: Transcribed and filled in by Michael Walden 2007 CC BY-NC-SA
 Basic Tab > Ascent: 7 for Normal
                     14 for Double
                     14 for Raster
 Basic Tab > [/] Monospaced 
 More Tab > Charset: ANSI/Latin1/CP1252
 FON Tab > Module name: WarGames Terminal N F
                        WarGames Terminal D F
                        WarGames Terminal R F
 FON Tab > Description: WarGames Terminal Normal .FON 10
                        WarGames Terminal Double .FON 20
                        WarGames Terminal Raster .FON 20

WarGames Terminal N F.png
WarGames Terminal D F.png
WarGames Terminal R F.png

The following .FON files are then created using Fony:
File > Save As... >
 File name: WarGames Terminal N F.fon
            WarGames Terminal D F.fon
            WarGames Terminal R F.fon
 Save as type [FON font container (*.fon)]
 Click [Save]
They are Microsoft Windows bitmapped font files for use with Windows programs.

WarGames Terminal N F.fon
WarGames Terminal D F.fon
WarGames Terminal R F.fon

The following .FNT font files are then created using Fony:
Edit > Properties
 Basic Tab > Name: WarGames Terminal N T
                   WarGames Terminal D T
		   WarGames Terminal R T
File > Save As > File name: WarGames Terminal N T.fnt
                            WarGames Terminal D T.fnt
			    WarGames Terminal R T.fnt
                 Save as type [FNT font resource (*.fnt)]
 Click [Save]
They are Microsoft Windows bitmapped font resource files used as input to
Bits'n'Picas.

WarGames Terminal N T.fnt
WarGames Terminal D T.fnt
WarGames Terminal R T.fnt

I use the above .FNT files as input into Bits'n'Picas using:
File > Open... > Select a File name: WarGames Terminal N T.fnt > Select an encoding such as windows-1252, Click [Open]
                                     WarGames Terminal D T.fnt
				     WarGames Terminal R T.fnt
Double Click on "A" and move red (Em Ascent) and orange (X Height) horizontal lines to top edge of "A" and click [X]
File > Font Info
Font Family & Style Name: WarGames Terminal N T Normal
                          WarGames Terminal D T Normal
                          WarGames Terminal R T Normal
Font Family Name........: WarGames Terminal N T
                          WarGames Terminal D T
			  WarGames Terminal R T
Font Style Name.........: Normal
Copyright Notice........: Transcribed and filled in by Michael Walden 2007 CC BY-NC-SA
Click [OK]
I then create the following temporary .TTF TrueType fonts using:
File > Export... > [TTF (TrueType) > [Export]
"WarGames Terminal N T TEMP.ttf" - Click [Save]
"WarGames Terminal D T TEMP.ttf"
"WarGames Terminal R T TEMP.ttf"
File > Exit [Don't Save]

These temporary .TTF files need to be imported into FontForge to create new good
 looking .TTF files as follows:
Open Font > Specify temporary .TTF font file path and name > Click [OK]
                WarGames Terminal N T TEMP.ttf
		WarGames Terminal D T TEMP.ttf
		WarGames Terminal R T TEMP.ttf
Now, generate new .TTF files from FontForge as follows:

 Encoding > Reencode > Windows Latin ("ANSI")
 Element > Font Info...
 PS Names - EDIT AS NEEDED
   Fontname: WarGamesTerminalNT
             WarGamesTerminalDT
	     WarGamesTerminalRT
   Family Name: WarGames Terminal N T
                WarGames Terminal D T
		WarGames Terminal R T
   Name For Humans: WarGames Terminal N T Normal
                    WarGames Terminal D T Normal
                    WarGames Terminal R T Normal
   Weight: Medium
   Version: 2.0
   sfnt Revision: 2
   Copyright: Transcribed and filled in by Michael Walden 2007 CC BY-NC-SA
 OS/2 > Misc. > OS/2 Version [4]  <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< THIS IS THE MAGIC SETTING TO CREATE GOOD TTF, OTF, WOFF and WOFF2 FONTS
 OS/2 > Metrics - EDIT AS NEEDED
   (I made no changes here)
 TTF Names - EDIT AS NEEDED
   UniqueID: WarGamesTerminalNT: 2025
             WarGamesTerminalDT: 2025
             WarGamesTerminalRT: 2025
   Manufacturer: "" - Click [OK]
   Vendor URL: "" - Click [OK]
   (AT LEAST REMOVE http://www.kreativekorp.com/software/bitsnpicas/ OR REPLACE WITH WORKING URL: https://GitHub.com/kreativekorp/bitsnpicas )
 Click [OK]

File > Generate Fonts... "WarGames Terminal N T.ttf" (Select TrueType below file name) - Click [Generate]
                         "WarGames Terminal D T.ttf"
			 "WarGames Terminal R T.ttf"
   Non-standard Em-Size
    (Element->Font Info->General dialog - Make Em-Size a Power of 2) - Click [Yes]
   Errors detected
    The font contains errors. Self Intersecting - Click [Generate]
Now they are TrueType font files for use with your operating system's programs.

With the .TTF files loaded in FontForge in the previous step, generate new .OTF files from FontForge as follows:
   Element > Font Info...
   PS Names - EDIT AS NEEDED
     Fontname: WarGamesTerminalNO
               WarGamesTerminalDO
               WarGamesTerminalRO
     Family Name: WarGames Terminal N O
                  WarGames Terminal D O
                  WarGames Terminal R O
     Name For Humans: WarGames Terminal N O Normal
                      WarGames Terminal D O Normal
                      WarGames Terminal R O Normal
     Weight: Medium
     Version: 2.0
     sfnt Revision: 2
     Copyright: Transcribed and filled in by Michael Walden 2007 CC BY-NC-SA
   OS/2 > Misc. > OS/2 Version [4]  <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< THIS IS THE MAGIC SETTING TO CREATE GOOD TTF, OTF, WOFF and WOFF2 FONTS
   OS/2 > Metrics - EDIT AS NEEDED
     (I made no changes here)
   TTF Names - EDIT AS NEEDED
     UniqueID: WarGamesTerminalNO: 2025
               WarGamesTerminalDO: 2025
	       WarGamesTerminalRO: 2025
     Manufacturer: "" - Click [OK]
     Vendor URL: "" - Click [OK]
     (AT LEAST REMOVE http://www.kreativekorp.com/software/bitsnpicas/ OR REPLACE WITH WORKING URL: https://GitHub.com/kreativekorp/bitsnpicas )
   Click [OK]
File > Generate Fonts... "WarGames Terminal N O.otf" (Select OpenType below file name) - Click [Generate]
                         "WarGames Terminal D O.otf"
                         "WarGames Terminal R O.otf"
The .OTF OpenType font files are for use with your operating system's programs.

WarGames Terminal N O.otf
WarGames Terminal D O.otf
WarGames Terminal R O.otf

With the .TTF files loaded in FontForge in the previous step, generate new .WOFF files from FontForge as follows:
   Element > Font Info...
   PS Names - EDIT AS NEEDED
     Fontname: WarGamesTerminalNW
               WarGamesTerminalDW
               WarGamesTerminalRW
     Family Name: WarGames Terminal N W
                  WarGames Terminal D W
                  WarGames Terminal R W
     Name For Humans: WarGames Terminal N W Normal
                      WarGames Terminal D W Normal
                      WarGames Terminal R W Normal
   OS/2 > Misc. > OS/2 Version [4]
   OS/2 > Metrics - EDIT AS NEEDED
     (I made no changes here)
   TTF Names - EDIT AS NEEDED
     UniqueID: WarGamesTerminalNW: 2025
               WarGamesTerminalDW: 2025
               WarGamesTerminalRW: 2025
   Click [OK]
File > Generate Fonts... "WarGames Terminal N W.woff" (Select Web Open Font (WOFF) below file name) - Click [Generate]
                         "WarGames Terminal D W.woff"
                         "WarGames Terminal R W.woff"
File > Generate Fonts... "WarGames Terminal N W.woff2" (Select Web Open Font (WOFF2) below file name) - Click [Generate]
                         "WarGames Terminal D W.woff2"
                         "WarGames Terminal R W.woff2"
The following .WOFF & .WOFF2 Web Open Font files are for use with your web browser in web pages that you create.

WarGames Terminal N W.woff
WarGames Terminal N W.woff2
WarGames Terminal D W.woff
WarGames Terminal D W.woff2
WarGames Terminal R W.woff
WarGames Terminal R W.woff2

The following six files are demonstrations of how to load the Web Open Fonts in HTML files you create.

WarGames Terminal N W WOFF Demo.htm
WarGames Terminal N W WOFF2 Demo.htm
WarGames Terminal D W WOFF Demo.htm
WarGames Terminal D W WOFF2 Demo.htm
WarGames Terminal R W WOFF Demo.htm
WarGames Terminal R W WOFF2 Demo.htm

Tools used
----------
ImageMagick for text matrix (.xpm) to image (.png) conversion
 https://ImageMagick.org
Fony 1.4.7 by hukka for Bitmap font creation http://hukka.ncn.fi/?fony
Bits'n'Picas by Kreative Korp / Rebecca G. Bettencourt for Bitmap-to-outline
 vectorization https://GitHub.com/kreativekorp/bitsnpicas
FontForge by George Williams and the FontForge Project for TrueType font
 editing, fine-tuning, re-encoding etc. https://FontForge.org/en-US/

[]
