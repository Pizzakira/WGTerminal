"""Dump the reference bitmap (Walden's N .xpm) as ASCII art glyph rows."""
import re, sys
def load_xpm(path):
    rows = re.findall(r'"([^"]*)"', open(path).read())
    w, h = map(int, rows[0].split()[:2])
    return [r for r in rows[3:3 + h]]
def glyphs(path):
    px = load_xpm(path)
    marks = [i for i, c in enumerate(px[0]) if c == '#']
    out = {}
    for n, (a, b) in enumerate(zip(marks, marks[1:])):
        out[chr(32 + n)] = [row[a + 1:b] for row in px[1:]]
    return out
if __name__ == '__main__':
    g = glyphs(sys.argv[1])
    chars = list(g)
    print(len(chars), 'glyphs, cell', len(g['A'][0]), 'x', len(g['A']))
    for i in range(0, len(chars), 12):
        grp = chars[i:i + 12]
        print('  '.join(f'{c:<8}' for c in grp))
        for r in range(len(g['A'])):
            print('  '.join(g[c][r] for c in grp))
        print()
