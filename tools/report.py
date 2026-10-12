"""Aggregate the deconvolved dot maps per character and compare with a glyph set.
usage: report.py fits.pkl [min_corr] [chars]"""
import sys, pickle, numpy as np
sys.path.insert(0, 'tools')
from dump_ref import glyphs

REF = glyphs('references/WarGames Terminal Fonts/WarGames Terminal N F.xpm')
RAMP = ' .:-=+*#%@'


def aggregate(path, min_corr=0.8):
    acc = {}
    for prefix, text, c, p, maps in pickle.load(open(path, 'rb')):
        if c < min_corr:
            continue
        w = (p[2] / 8) ** 2 * c  # weight: resolution (px per dot) squared
        for ch, m in zip(text, maps):
            if ch != ' ':
                acc.setdefault(ch, []).append((w, np.clip(m, 0, 1.5)))
    out = {}
    for ch, lst in acc.items():
        ws = np.array([w for w, _ in lst])
        ms = np.array([m for _, m in lst])
        out[ch] = ((ms * ws[:, None, None]).sum(0) / ws.sum(), len(lst), ws.sum())
    return out


if __name__ == '__main__':
    agg = aggregate(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 0.8)
    chars = sys.argv[3] if len(sys.argv) > 3 else ''.join(sorted(agg))
    for ch in chars:
        if ch not in agg:
            continue
        m, n, w = agg[ch]
        ref = REF[ch]
        bad = []
        print(f"'{ch}'  n={n}  weight={w:.0f}")
        for r in range(10):
            line = ''.join(RAMP[min(9, int(m[r, c] * 8))] for c in range(8))
            flag = ''
            for c in range(8):
                on = ref[r][c] == '#'
                if on and m[r, c] < 0.3:
                    flag += f' -({c},{r})={m[r, c]:.2f}'
                if not on and m[r, c] > 0.45:
                    flag += f' +({c},{r})={m[r, c]:.2f}'
            print(f'   {ref[r]}   {line}  {flag}')
        print()
