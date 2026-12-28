"""Glyphs derived by rule rather than drawn by hand: accented letters (Latin and Greek), box drawing, block
elements.
All of them stay on the 8x10 dot matrix of the film terminal so that they render like the rest."""
import unicodedata

COLS, ROWS = 8, 10
BLANK = ['.' * COLS] * ROWS


def grid(cells):
    g = [['.'] * COLS for _ in range(ROWS)]
    for c, r in cells:
        if 0 <= c < COLS and 0 <= r < ROWS:
            g[r][c] = '#'
    return [''.join(row) for row in g]


def overlay(*glyphs):
    return [''.join('#' if any(g[r][c] == '#' for g in glyphs) else '.' for c in range(COLS)) for r in range(ROWS)]


def place(rows, top):
    """Put a few rows at a given row offset in an otherwise empty cell."""
    g = list(BLANK)
    g[top:top + len(rows)] = rows
    return g


# ---------------------------------------------------------------- accented letters
# Lowercase letters leave rows 0-1 free; capitals are redrawn 5 rows high (rows 2-6) to make room.
SMALL_CAPS = {
    'A': ['..##....', '.#..#...', '#....#..', '######..', '#....#..'],
    'C': ['.####...', '#....#..', '#.......', '#....#..', '.####...'],
    'E': ['######..', '#.......', '####....', '#.......', '######..'],
    'I': ['..###...', '...#....', '...#....', '...#....', '..###...'],
    'N': ['#....#..', '##...#..', '#.##.#..', '#...##..', '#....#..'],
    'O': ['.####...', '#....#..', '#....#..', '#....#..', '.####...'],
    'S': ['.#####..', '#.......', '.####...', '.....#..', '#####...'],
    'U': ['#....#..', '#....#..', '#....#..', '#....#..', '.####...'],
    'Y': ['#.....#.', '.#...#..', '..#.#...', '...#....', '...#....'],
    'Z': ['######..', '....#...', '..##....', '.#......', '######..'],
}
# accents for 6-dot-wide letters (axis between columns 2 and 3) and for the 'i' stem (column 3)
ACCENTS = {
    'grave': (['..#.....', '...#....'], ['..#.....', '...#....']),
    'acute': (['...#....', '..#.....'], ['....#...', '...#....']),
    'circumflex': (['..##....', '.#..#...'], ['...#....', '..#.#...']),
    'tilde': (['.##..#..', '#..##...'], ['..##.#..', '.#..##..']),
    'diaeresis': (['.#..#...', '........'], ['..#.#...', '........']),
    'ring': (['..##....', '..##....'], ['...#....', '...#....']),
    'caron': (['.#..#...', '..##....'], ['..#.#...', '...#....']),
}
CEDILLA = place(['...#....', '..#.....'], 7)
COMPOSED = {
    'grave': 'ÀàÈèÌìÒòÙù', 'acute': 'ÁáÉéÍíÓóÚúÝý', 'circumflex': 'ÂâÊêÎîÔôÛû', 'tilde': 'ÃãÑñÕõ',
    'diaeresis': 'ÄäËëÏïÖöÜüŸÿ', 'ring': 'Åå', 'caron': 'ŠšŽž',
}
BASE = dict(zip('ÀàÈèÌìÒòÙùÁáÉéÍíÓóÚúÝýÂâÊêÎîÔôÛûÃãÑñÕõÄäËëÏïÖöÜüŸÿÅåŠšŽž',
                'AaEeIiOoUuAaEeIiOoUuYyAaEeIiOoUuAaNnOoAaEeIiOoUuYyAaSsZz'))


def accented(base):
    out = {}
    for accent, chars in COMPOSED.items():
        wide, narrow = ACCENTS[accent]
        for ch in chars:
            b = BASE[ch]
            if b.isupper():
                body = place(SMALL_CAPS[b], 2)
            else:
                body = list(base[ord(b)])
                body[0] = body[1] = '.' * COLS      # also removes the dot of the i
            out[ord(ch)] = overlay(body, place(narrow if b in 'iI' else wide, 0))
    out[ord('Ç')] = overlay(base[ord('C')], CEDILLA)
    out[ord('ç')] = overlay(base[ord('c')], CEDILLA)
    out[0x131] = accented_dotless(base)
    return out


def accented_dotless(base):
    body = list(base[ord('i')])
    body[0] = body[1] = '.' * COLS
    return body


# ---------------------------------------------------------------- accented Greek (monotonic and polytonic)
# Same principle as the Latin accents: marks on rows 0-1, capitals redrawn 5 rows high under them (rather
# than beside them, where a cell of 8 dots has no room), iota subscript on rows 8-9. The marks of a letter
# come from its Unicode decomposition. In two rows of dots a breathing is a small hook, open to the left
# (smooth) or to the right (rough).
GRAVE, ACUTE, TILDE, MACRON, BREVE, DIAERESIS = '\u0300', '\u0301', '\u0342', '\u0304', '\u0306', '\u0308'
SMOOTH, ROUGH, IOTA_SUB = '\u0313', '\u0314', '\u0345'
GREEK_MARKS = {     # for the 6-dot letters, axis between columns 2 and 3
    '': ['........', '........'],
    GRAVE: ACCENTS['grave'][0], ACUTE: ACCENTS['acute'][0], TILDE: ACCENTS['tilde'][0],
    DIAERESIS: ACCENTS['diaeresis'][0], BREVE: ACCENTS['caron'][0], MACRON: ['........', '.####...'],
    SMOOTH: ['..##....', '...#....'], ROUGH: ['..##....', '..#.....'],
    SMOOTH + GRAVE: ['##.#....', '.#..#...'], ROUGH + GRAVE: ['##.#....', '#...#...'],
    SMOOTH + ACUTE: ['##..#...', '.#.#....'], ROUGH + ACUTE: ['##..#...', '#..#....'],
    SMOOTH + TILDE: ['##..#.#.', '.#.#.#..'], ROUGH + TILDE: ['##..#.#.', '#..#.#..'],
    DIAERESIS + GRAVE: ['#.#..#..', '...#....'], DIAERESIS + ACUTE: ['#..#.#..', '..#.....'],
    DIAERESIS + TILDE: ['#.#.##..', '.#.#....'],
}
GREEK_SMALL_CAPS = {
    **{greek: SMALL_CAPS[latin] for greek, latin in zip('\u0391\u0395\u0399\u039f\u03a5', 'AEIOY')},
    '\u0397': ['#....#..', '#....#..', '######..', '#....#..', '#....#..'],
    '\u03a9': ['.#####..', '#.....#.', '#.....#.', '.#...#..', '###.###.'],
    '\u03a1': ['#####...', '#....#..', '#####...', '#.......', '#.......'],
}
IOTA_SUBSCRIPT = place(['..#.....', '..##....'], 8)
CENTRED = '\u0399\u03a5\u03a9\u03b9\u03c9 '      # letters whose axis is column 3, and the marks on their own


def greek_marks(marks, centred):
    rows = GREEK_MARKS[marks]
    if centred and all(row[-2] == '.' for row in rows):    # one dot to the right, never into the next cell
        rows = ['.' + row[:-1] for row in rows]
    return place(rows, 0)


def greek(base):
    out = {}
    for cp in (*range(0x370, 0x400), *range(0x1F00, 0x2000)):
        letter, *marks = unicodedata.normalize('NFKD', chr(cp))
        if not marks:
            continue
        above = ''.join(m for m in marks if m != IOTA_SUB)
        if above not in GREEK_MARKS or any(unicodedata.combining(m) == 0 for m in marks):
            continue
        if letter == ' ':
            body = BLANK
        elif letter in GREEK_SMALL_CAPS:
            body = place(GREEK_SMALL_CAPS[letter], 2)
        else:
            body = base.get(ord(letter)) or base[ord({'\u03bf': 'o'}[letter])]
        layers = [body, greek_marks(above, letter in CENTRED)]
        if IOTA_SUB in marks:
            layers.append(IOTA_SUBSCRIPT)
        out[cp] = overlay(*layers)
    # combining marks: the console gives them a cell of their own, after the letter
    for mark in (GRAVE, ACUTE, TILDE, MACRON, BREVE, DIAERESIS, SMOOTH, ROUGH):
        out[ord(mark)] = greek_marks(mark, True)
    out[0x345] = IOTA_SUBSCRIPT
    out[0x302] = place(ACCENTS['circumflex'][1], 0)
    out[0x305], out[0x332] = place(['.#####..'], 0), place(['.#####..'], 8)
    out[0x323] = place(['...#....'], 8)          # dot below: uncertain letter in an edited papyrus
    out[0x359] = place(['..#.#...', '...#....', '..#.#...'], 7)
    out[0x374], out[0x375] = greek_marks(ACUTE, True), place(['...#....', '..#.....'], 7)    # numeral signs
    return out


# ---------------------------------------------------------------- box drawing
# Arms are 0 none, 1 light, 3 double. Light lines run on column 3 / row 4 (the '|' and the middle
# of the cell); double lines on columns 2,4 / rows 3,5. Heavy, dashed and rounded forms of Unicode
# are mapped to the light ones: one dot is the only stroke width this terminal has.
def _up_extent(u, d, l, r):
    """How far the tracks of the upper arm run into the 3x3 junction: {track index: last row}."""
    res = {}
    for i in ([1] if u == 1 else [0, 2]):
        if not l and not r:
            je = 1
        elif d:
            je = 1 if u == 1 else (0 if (l if i == 0 else r) == 3 else 1)
        elif u == 1:
            je = 0 if (l == 3 and r == 3) else 2 if 3 in (l, r) else 1
        elif l and r:
            je = 0 if 3 in (l, r) else 1
        elif (l or r) == 3:
            je = (2 if i == 0 else 0) if r else (2 if i == 2 else 0)
        else:
            je = 1
        res[i] = je
    return res


def box(u, d, l, r):
    cells = set()
    vt = lambda t: [3] if t == 1 else [2, 4]
    ht = lambda t: [4] if t == 1 else [3, 5]
    if u:
        cells |= {(c, rr) for c in vt(u) for rr in range(0, 3)}
        cells |= {(2 + i, 3 + j) for i, je in _up_extent(u, d, l, r).items() for j in range(je + 1)}
    if d:
        cells |= {(c, rr) for c in vt(d) for rr in range(6, ROWS)}
        cells |= {(2 + i, 5 - j) for i, je in _up_extent(d, u, l, r).items() for j in range(je + 1)}
    if l:
        cells |= {(c, rr) for rr in ht(l) for c in range(0, 2)}
        cells |= {(2 + j, 3 + i) for i, je in _up_extent(l, r, u, d).items() for j in range(je + 1)}
    if r:
        cells |= {(c, rr) for rr in ht(r) for c in range(5, COLS)}
        cells |= {(4 - j, 3 + i) for i, je in _up_extent(r, l, u, d).items() for j in range(je + 1)}
    return grid(cells)


def box_drawing():
    out = {}
    # light / heavy block U+2500-254B: (up, down, left, right) with heavy folded into light
    table = {
        0x2500: (0, 0, 1, 1), 0x2502: (1, 1, 0, 0), 0x250C: (0, 1, 0, 1), 0x2510: (0, 1, 1, 0),
        0x2514: (1, 0, 0, 1), 0x2518: (1, 0, 1, 0), 0x251C: (1, 1, 0, 1), 0x2524: (1, 1, 1, 0),
        0x252C: (0, 1, 1, 1), 0x2534: (1, 0, 1, 1), 0x253C: (1, 1, 1, 1),
    }
    spans = {0x2500: 2, 0x2502: 2, 0x250C: 4, 0x2510: 4, 0x2514: 4, 0x2518: 4, 0x251C: 8, 0x2524: 8,
             0x252C: 8, 0x2534: 8, 0x253C: 16}
    for cp, arms in table.items():
        for k in range(spans[cp]):
            out[cp + k] = box(*arms)
    for cp in (0x2504, 0x2506, 0x2508, 0x250A, 0x254C, 0x254E):      # dashed
        vertical = cp in (0x2506, 0x250A, 0x254E)
        out[cp] = out[cp + 1] = box(1, 1, 0, 0) if vertical else box(0, 0, 1, 1)
    D = 3
    double = [(0, 0, D, D), (D, D, 0, 0), (0, 1, 0, D), (0, D, 0, 1), (0, D, 0, D), (0, 1, D, 0), (0, D, 1, 0),
              (0, D, D, 0), (1, 0, 0, D), (D, 0, 0, 1), (D, 0, 0, D), (1, 0, D, 0), (D, 0, 1, 0), (D, 0, D, 0),
              (1, 1, 0, D), (D, D, 0, 1), (D, D, 0, D), (1, 1, D, 0), (D, D, 1, 0), (D, D, D, 0), (0, 1, D, D),
              (0, D, 1, 1), (0, D, D, D), (1, 0, D, D), (D, 0, 1, 1), (D, 0, D, D), (1, 1, D, D), (D, D, 1, 1),
              (D, D, D, D)]
    for k, arms in enumerate(double):
        out[0x2550 + k] = box(*arms)
    for cp, arms in {0x256D: (0, 1, 0, 1), 0x256E: (0, 1, 1, 0), 0x256F: (1, 0, 1, 0), 0x2570: (1, 0, 0, 1)}.items():
        out[cp] = box(*arms)                                           # rounded corners
    for k, arms in enumerate([(0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1), (0, 1, 0, 0)] * 2
                             + [(0, 0, 1, 1), (1, 1, 0, 0)] * 2):      # half lines
        out[0x2574 + k] = box(*arms)
    return out


def blocks():
    out = {}
    rect = lambda c0, c1, r0, r1: {(c, r) for c in range(c0, c1) for r in range(r0, r1)}
    out[0x2580] = grid(rect(0, 8, 0, 5))
    for n in range(1, 9):
        out[0x2580 + n] = grid(rect(0, 8, ROWS - max(1, round(n * ROWS / 8)), ROWS))
    out[0x2588] = grid(rect(0, 8, 0, ROWS))
    for n in range(1, 8):                                             # left n/8 blocks U+2589-258F
        out[0x2588 + n] = grid(rect(0, 8 - n, 0, ROWS))
    out[0x2590] = grid(rect(4, 8, 0, ROWS))
    out[0x2591] = grid({(c, r) for c in range(8) for r in range(ROWS) if (c + 2 * r) % 4 == 0})
    out[0x2592] = grid({(c, r) for c in range(8) for r in range(ROWS) if (c + r) % 2 == 0})
    out[0x2593] = grid({(c, r) for c in range(8) for r in range(ROWS) if (c + 2 * r) % 4 != 0})
    out[0x2594] = grid(rect(0, 8, 0, 1))
    out[0x2595] = grid(rect(7, 8, 0, ROWS))
    q = {'ll': rect(0, 4, 5, 10), 'lr': rect(4, 8, 5, 10), 'ul': rect(0, 4, 0, 5), 'ur': rect(4, 8, 0, 5)}
    quads = ['ll', 'lr', 'ul', 'ul ll lr', 'ul lr', 'ul ur ll', 'ul ur lr', 'ur', 'ur ll', 'ur ll lr']
    for k, names in enumerate(quads):
        out[0x2596 + k] = grid(set().union(*(q[n] for n in names.split())))
    return out


def generated_glyphs(base):
    out = {}
    out.update(accented(base))
    out.update(greek(base))
    out.update(box_drawing())
    out.update(blocks())
    return out
