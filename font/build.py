"""Build the WGTerminal TrueType fonts from the ASCII-art glyph sources in font/src/*.txt.

Every glyph is an 8x10 dot matrix (the character cell of the terminal seen in WarGames); the 95
ASCII ones are the content of the character EPROM of the Solid State Music VB3 video board.
Three fonts are produced from the same matrices:

  WGT Faithful      Faithful: every dot is a full 1x2.5 rectangle, exactly where the ROM puts it.
                    The plain data, and the starting point for a rendering of your own.
  WGT Movie         Movie: the same dots as they look in the film, where the spot of the beam is
                    wider than a dot and the phosphor glows: fat rounded dashes, thin scanline gaps.
  WGT Comfort       Comfort: the Movie rendering for everyday use, with a few glyphs redrawn for
                    legibility (font/src-comfort/*.txt).

usage: python font/build.py [outdir]
"""
import glob, os, sys
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import newTable
from fontTools.ttLib.tables.ttProgram import Program

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from generated import generated_glyphs  # noqa: E402

COLS, ROWS = 8, 10
DOT_W, DOT_H = 50, 100          # font units; cell = 400 x 1000 = 1 : 2.5
UPM = ROWS * DOT_H              # so that a pixel size of 20 (or 40) maps one dot row to 2 (4) px
ADVANCE = COLS * DOT_W
ASCENT, DESCENT = 7 * DOT_H, 3 * DOT_H
VERSION = '2.3'

# The Movie rendering, fitted by eye to the film frames and consistent with the blur measured on
# them by tools/fit.py (about 0.6 dot across, 0.3 row down).
MOVIE_BLEED = 0.38              # how far a dash spills over each side of its dots, in dot widths
MOVIE_THICKNESS = 0.80          # lit part of a dot row; the dark gap is then one pixel in four at
                                # size 40, one in three at 30, and disappears at 20


def load_sources(folder='src'):
    """Return {codepoint: [10 strings of 8 chars]}."""
    glyphs = {}
    for path in sorted(glob.glob(os.path.join(HERE, folder, '*.txt'))):
        cp, rows = None, []
        for n, line in enumerate(open(path, encoding='utf-8').read().split('\n') + ['']):
            line = line.rstrip()
            if line.startswith('U+'):
                cp, rows = int(line[2:].split()[0], 16), []
            elif line.startswith('#') and cp is None:
                continue
            elif line == '':
                if cp is not None:
                    if len(rows) != ROWS or any(len(r) != COLS or set(r) - set('.#') for r in rows):
                        raise SystemExit(f'{path}:{n}: bad glyph U+{cp:04X}: {rows}')
                    glyphs[cp] = rows
                cp = None
            elif cp is not None:
                rows.append(line)
    return glyphs


def row_top(r):
    return ASCENT - r * DOT_H


def runs(row):
    """Horizontal runs of lit dots in a row string: [(c0, c1_exclusive)]."""
    out, c = [], 0
    while c < len(row):
        if row[c] == '#':
            c0 = c
            while c < len(row) and row[c] == '#':
                c += 1
            out.append((c0, c))
        else:
            c += 1
    return out


def draw_faithful(rows, pen):
    """Full dots. Each horizontal run and each vertical run of dots is one rectangle; the two
    sets overlap (non-zero winding fills the union), which leaves no seam between neighbouring
    dots at any size and keeps every contour a plain rectangle."""
    def rect(c0, r0, c1, r1):
        x0, x1, y0, y1 = c0 * DOT_W, c1 * DOT_W, ASCENT - r1 * DOT_H, ASCENT - r0 * DOT_H
        pen.moveTo((x0, y1))
        pen.lineTo((x1, y1))
        pen.lineTo((x1, y0))
        pen.lineTo((x0, y0))
        pen.closePath()
    for r, row in enumerate(rows):
        for c0, c1 in runs(row):
            rect(c0, r, c1, r + 1)
    for c in range(COLS):
        for r0, r1 in runs(''.join(row[c] for row in rows)):
            if r1 - r0 > 1:
                rect(c, r0, c + 1, r1)


def draw_movie(rows, pen):
    """Rounded dashes: each run of dots in a row is a stadium, as the beam draws it on the
    phosphor, wider than its dots and nearly as high as its row."""
    thickness, bleed = round(DOT_H * MOVIE_THICKNESS), round(DOT_W * MOVIE_BLEED)
    rad = thickness // 2
    for r, row in enumerate(rows):
        top = row_top(r)
        mid, bot = top - rad, top - thickness
        for c0, c1 in runs(row):
            # runs touching the cell edge (box drawing, blocks) must join their neighbours
            x0 = c0 * DOT_W - (bleed if c0 > 0 else 0)
            x1 = c1 * DOT_W + (bleed if c1 < COLS else 0)
            k = min(rad, (x1 - x0) // 2)
            la, ra = (x0 + k if c0 > 0 else x0), (x1 - k if c1 < COLS else x1)
            pen.moveTo((la, top))
            pen.lineTo((ra, top))
            if c1 < COLS:
                pen.qCurveTo((x1, top), (x1, mid))
                pen.qCurveTo((x1, bot), (ra, bot))
            else:
                pen.lineTo((ra, bot))
            pen.lineTo((la, bot))
            if c0 > 0:
                pen.qCurveTo((x0, bot), (x0, mid))
                pen.qCurveTo((x0, top), (la, top))
            pen.closePath()


# Family names must stay under 16 characters: the Windows 10 console host silently falls back to
# another font when asked for a longer one (tested on build 17763: "WGTerminal Movie", 16
# characters, gives Courier New).
STYLES = {  # name: (family, pen function, description, anti-aliased, folder of redrawn glyphs)
    'Faithful': ('WGT Faithful', draw_faithful, 'every dot is a full block, as in the character ROM', False, None),
    'Movie': ('WGT Movie', draw_movie, 'fat glowing scanlines, as on the tube of the film', True, None),
    'Comfort': ('WGT Comfort', draw_movie, 'the Movie rendering with a few glyphs redrawn for legibility', True,
                'src-comfort'),
}
assert all(len(family) < 16 for family, *_ in STYLES.values())


# Characters drawn with the glyph of another: spaces of every width (a console cell is a cell), the
# zero-width characters (the console still gives them a cell: better blank than a box), hyphens and
# the minus sign, the large circle, the emoji that have a plain counterpart. For the other
# emoji the Windows console draws a box for the first half (high surrogate), then the emoji itself,
# taken from a Windows font: the first half is left blank. The second half must stay unmapped.
ALIASES = {**{cp: 0x20 for cp in (0x2002, 0x2003, 0x2007, 0x2009, 0x200A, 0x202F,
                                  0x200B, 0x200C, 0x200D, 0x2060, 0xFEFF)},
           **{cp: 0x2D for cp in (0x2010, 0x2011, 0x2012, 0x2212)},
           0x25EF: 0x25CB, 0x23FA: 0x25CF, 0xFE0E: 0x20, 0xFE0F: 0x20,
           # Greek letters drawn like a Latin one, variants of a letter, Greek punctuation
           **{ord(g): ord(l) for g, l in zip('ΑΒΕΖΗΙΚΜΝΟΡΤΥΧϹϜϒοϲν', 'ABEZHIKMNOPTYXCFYocv')},
           0x3BC: 0xB5, 0x3D5: 0x3C6, 0x3F0: 0x3BA, 0x3F1: 0x3C1, 0x3F5: 0x3B5, 0x3D6: 0x3C0, 0x3F4: 0x398,
           0x3DB: 0x3C2, 0x3DA: 0x3C2, 0x3D8: 0x3D9, 0x3E0: 0x3E1, 0x37E: 0x3B, 0x387: 0xB7, 0x1FEF: 0x60, 0x1FBE: 0x3B9,
           0x2705: 0x2714, 0x274C: 0x2718, 0x2B50: 0x2605,
           **{cp: 0x20 for cp in range(0xD800, 0xDC00)}}


def glyph_name(cp):
    return 'space' if cp == 0x20 else f'uni{cp:04X}'


def build(style, outdir):
    family, draw, blurb, smooth, redrawn = STYLES[style]
    glyphs = load_sources()
    if redrawn:
        glyphs.update(load_sources(redrawn))
    for cp, rows in generated_glyphs(glyphs).items():   # accents follow the redrawn letters
        glyphs.setdefault(cp, rows)
    order = ['.notdef'] + [glyph_name(cp) for cp in sorted(glyphs)]
    cmap = {cp: glyph_name(cp) for cp in glyphs}
    cmap.setdefault(0xA0, 'space')
    for cp, target in ALIASES.items():
        cmap.setdefault(cp, glyph_name(target))
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    notdef = ['.######.', '.#....#.', '.#....#.', '.#....#.', '.#....#.', '.#....#.', '.######.',
              '........', '........', '........']
    tt = {}
    for name, rows in [('.notdef', notdef)] + [(glyph_name(cp), glyphs[cp]) for cp in sorted(glyphs)]:
        pen = TTGlyphPen(None)
        draw(rows, pen)
        tt[name] = pen.glyph()
    fb.setupGlyf(tt)
    fb.setupHorizontalMetrics({n: (ADVANCE, 0) for n in order})
    # lsb must equal xMin for each glyph
    glyf = fb.font['glyf']
    fb.font['hmtx'].metrics = {n: (ADVANCE, getattr(glyf[n], 'xMin', 0) if glyf[n].numberOfContours else 0)
                               for n in order}
    fb.setupHorizontalHeader(ascent=ASCENT, descent=-DESCENT, lineGap=0)
    fb.setupNameTable({
        'familyName': family,
        'styleName': 'Regular',
        'uniqueFontIdentifier': f'WGTerminal{style}:{VERSION}',
        'fullName': family,
        'psName': f'WGTerminal-{style}',
        'version': f'Version {VERSION}',
        'copyright': 'WGTerminal: the 6x7 character set of the Solid State Music VB3 video board (1981), read from '
                     'its EPROM dump and checked on the film frames, extended. The project started '
                     'from WarGames Terminal by Michael Walden (2007), CC BY-NC-SA 4.0.',
        'licenseDescription': 'Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International',
        'licenseInfoURL': 'https://creativecommons.org/licenses/by-nc-sa/4.0/',
        'description': f'Terminal font of the film WarGames (1983), {blurb}. 8x10 dot cell, 1:2.5.',
    })
    fb.setupOS2(sTypoAscender=ASCENT, sTypoDescender=-DESCENT, sTypoLineGap=0,
                usWinAscent=ASCENT, usWinDescent=DESCENT,
                xAvgCharWidth=ADVANCE, sxHeight=5 * DOT_H, sCapHeight=7 * DOT_H,
                achVendID='WGT ', fsSelection=0x40 | 0x80, usWeightClass=400, usWidthClass=5,
                panose=dict(bFamilyType=2, bSerifStyle=0, bWeight=5, bProportion=9, bContrast=0,
                            bStrokeVariation=0, bArmStyle=0, bLetterForm=0, bMidline=0, bXHeight=0),
                ulCodePageRange1=0x00000003 | 0x40000000 | 0x80000000,  # 1252, 1250, + symbol/OEM hints
                ulCodePageRange2=0x00020000 | 0x40000000 | 0x80000000,  # 850, 437
                yStrikeoutPosition=3 * DOT_H + DOT_H // 2, yStrikeoutSize=DOT_H // 2,
                version=4)
    fb.font['OS/2'].ulCodePageRange1 = 0x00000001 | 0x00000008 | 0x40000000  # 1252, 1253
    fb.font['OS/2'].ulCodePageRange2 = 0x00020000 | 0x80000000  # bit 49: cp850, bit 63: cp437
    fb.setupPost(isFixedPitch=1, underlinePosition=-2 * DOT_H, underlineThickness=DOT_H // 2)
    gasp = newTable('gasp')
    gasp.version = 1
    if smooth:
        gasp.gaspRange = {0xFFFF: 0x000A}  # rounded dashes: anti-aliased at every size
    else:
        # The outlines are the pixels: ask for plain black-and-white rendering, and turn drop-out
        # control on so that no dot row disappears at sizes that are not a multiple of the 8x20 grid.
        gasp.gaspRange = {0xFFFF: 0x0001}
        prep = newTable('prep')
        prep.program = Program()
        prep.program.fromBytecode(bytes([0xB8, 0x01, 0xFF, 0x85, 0xB0, 0x04, 0x8D]))  # SCANCTRL 511, SCANTYPE 4
        fb.font['prep'] = prep
        fb.font['maxp'].maxStackElements = 2
    fb.font['gasp'] = gasp
    fb.font['head'].flags |= 0x0008   # force ppem to integer
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, f'WGTerminal-{style}.ttf')
    fb.save(path)
    return path, len(glyphs)


if __name__ == '__main__':
    outdir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'dist', 'fonts')
    for style in STYLES:
        path, count = build(style, outdir)
        print(os.path.normpath(path), count, 'glyphs')
