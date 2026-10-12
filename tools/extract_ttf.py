"""Read a dot-matrix TrueType font back into 8x10 matrices by testing the centre of every dot.
usage: extract_ttf.py font.ttf col_pitch col0_centre row_pitch row0_centre   (font units)
Prints the glyphs that differ from the reference transcription (Walden's .xpm)."""
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.pointInsidePen import PointInsidePen
sys.path.insert(0, 'tools')
from dump_ref import glyphs


def extract(path, cp, c0, rp, r0):
    f = TTFont(path)
    gs, cm = f.getGlyphSet(), f.getBestCmap()
    out = {}
    for code in range(33, 127):
        if code not in cm:
            continue
        rows = []
        for r in range(10):
            row = ''
            for c in range(8):
                pen = PointInsidePen(gs, (c0 + cp * c, r0 - rp * r))
                gs[cm[code]].draw(pen)
                row += '#' if pen.getResult() else '.'
            rows.append(row)
        out[chr(code)] = rows
    return out


if __name__ == '__main__':
    other = extract(sys.argv[1], *map(float, sys.argv[2:6]))
    ref = glyphs('references/WarGames Terminal Fonts/WarGames Terminal N F.xpm')
    same = [ch for ch in other if other[ch] == ref[ch]]
    diff = [ch for ch in other if other[ch] != ref[ch]]
    print(len(same), 'identical:', ''.join(same))
    print(len(diff), 'different:', ''.join(diff))
    for i in range(0, len(diff), 6):
        grp = diff[i:i + 6]
        print('   '.join(f'{ch}  ref      other  ' for ch in grp))
        for r in range(10):
            print('   '.join(f'{ref[ch][r]} {other[ch][r]}' for ch in grp))
        print()
