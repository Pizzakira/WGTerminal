"""Build the WGTerminal TrueType fonts from the ASCII-art glyph sources in font/src/*.txt.

Every glyph is an 8x10 dot matrix (the character cell of the terminal seen in WarGames).
Three renderings are produced from the same matrices:

  WGTerminal        every dot is a full 1x2.5 rectangle (clean, most readable; file WGTerminal-Solid.ttf)
  WGTerminal Scan   every dot row is one scanline with a dark gap under it (film look, pixel exact)
  WGTerminal CRT    scanlines with rounded, slightly bleeding dashes (film look for large sizes)

The same three renderings are also built on a wider and taller cell, for comfortable reading
rather than fidelity to the film: WGT Wide, WGT Wide Scan, WGT Wide CRT (files WGTerminal-Wide*.ttf).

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
VERSION = '1.1'

CELLS = {  # name: (family, dot width, dot height, scanline thickness, CRT dash thickness), font units
    # the film cell, 400 x 1000 = 1 : 2.5; a pixel size of 20 (or 40) maps one dot row to 2 (4) px
    '': ('WGTerminal', 50, 100, 50, 60),
    # wider and taller, 640 x 1200 = 1 : 1.875; a pixel size of 30 (or 60) maps one dot to 2x3
    # (4x6) px, each dot row being 2 (4) lit px over 1 (2) dark
    'Wide': ('WGT Wide', 80, 120, 80, 84),
}


def set_cell(cell):
    """Select the cell geometry used by the pen functions and by build()."""
    global FAMILY, DOT_W, DOT_H, SCAN, CRT, UPM, ADVANCE, ASCENT, DESCENT
    FAMILY, DOT_W, DOT_H, SCAN, CRT = CELLS[cell]
    UPM = ROWS * DOT_H              # the em is the cell height
    ADVANCE = COLS * DOT_W
    ASCENT, DESCENT = 7 * DOT_H, 3 * DOT_H


set_cell('')


def load_sources():
    """Return {codepoint: [10 strings of 8 chars]}."""
    glyphs = {}
    for path in sorted(glob.glob(os.path.join(HERE, 'src', '*.txt'))):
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


def draw_solid(rows, pen):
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


def draw_scan(rows, pen):
    thickness = SCAN
    for r, row in enumerate(rows):
        top = row_top(r)
        for c0, c1 in runs(row):
            x0, x1 = c0 * DOT_W, c1 * DOT_W
            pen.moveTo((x0, top))
            pen.lineTo((x1, top))
            pen.lineTo((x1, top - thickness))
            pen.lineTo((x0, top - thickness))
            pen.closePath()


def draw_crt(rows, pen):
    """Rounded dashes: each run of dots is a stadium, as the beam draws it on the phosphor."""
    thickness, bleed = CRT, round(DOT_W * 0.12)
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


STYLES = {  # name: (pen function, description, anti-aliased)
    'Solid': (draw_solid, 'every dot is a full block', False),
    'Scan': (draw_scan, 'one scanline per dot row', False),
    'CRT': (draw_crt, 'rounded phosphor scanlines', True),
}


def glyph_name(cp):
    return 'space' if cp == 0x20 else f'uni{cp:04X}'


def build(style, glyphs, outdir, cell=''):
    set_cell(cell)
    draw, blurb, smooth = STYLES[style]
    # Family names must stay under 16 characters: the Windows 10 console host silently falls
    # back to another font when asked for a longer one (found by testing, build 17763).
    family = FAMILY if style == 'Solid' else f'{FAMILY} {style}'
    assert len(family) < 16
    order = ['.notdef'] + [glyph_name(cp) for cp in sorted(glyphs)]
    cmap = {cp: glyph_name(cp) for cp in glyphs}
    cmap.setdefault(0xA0, 'space')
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
        'uniqueFontIdentifier': f'WGTerminal{cell}{style}:{VERSION}',
        'fullName': family,
        'psName': f'WGTerminal-{cell}{style}',
        'version': f'Version {VERSION}',
        'copyright': 'WGTerminal: glyphs re-measured on the film frames, corrected and extended. '
                     'Based on WarGames Terminal by Michael Walden (2007), CC BY-NC-SA 4.0.',
        'licenseDescription': 'Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International',
        'licenseInfoURL': 'https://creativecommons.org/licenses/by-nc-sa/4.0/',
        'description': f'Terminal font of the film WarGames (1983), {blurb}. 8x10 dot cell, '
                       f'1:{UPM / ADVANCE:g}.',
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
    fb.font['OS/2'].ulCodePageRange1 = 0x00000001 | 0x40000000
    fb.font['OS/2'].ulCodePageRange2 = 0x00020000 | 0x80000000  # bit 49: cp850, bit 63: cp437
    fb.setupPost(isFixedPitch=1, underlinePosition=-2 * DOT_H, underlineThickness=DOT_H // 2)
    gasp = newTable('gasp')
    gasp.version = 1
    if smooth:
        gasp.gaspRange = {0xFFFF: 0x000A}  # rounded dashes: anti-aliased at every size
    else:
        # The outlines are the pixels: ask for plain black-and-white rendering, which keeps the
        # dots free of ClearType colour fringes, and turn drop-out control on so that no
        # scanline disappears at sizes that are not a multiple of the 8x20 grid.
        gasp.gaspRange = {0xFFFF: 0x0001}
        prep = newTable('prep')
        prep.program = Program()
        prep.program.fromBytecode(bytes([0xB8, 0x01, 0xFF, 0x85, 0xB0, 0x04, 0x8D]))  # SCANCTRL 511, SCANTYPE 4
        fb.font['prep'] = prep
        fb.font['maxp'].maxStackElements = 2
    fb.font['gasp'] = gasp
    fb.font['head'].flags |= 0x0008   # force ppem to integer
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, f'WGTerminal-{cell}{style}.ttf')
    fb.save(path)
    return path


if __name__ == '__main__':
    outdir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'dist', 'fonts')
    glyphs = load_sources()
    for cp, rows in generated_glyphs(glyphs).items():
        glyphs.setdefault(cp, rows)
    for cell in CELLS:
        for style in STYLES:
            print(os.path.normpath(build(style, glyphs, outdir, cell)), len(glyphs), 'glyphs')
