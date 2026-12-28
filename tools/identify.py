"""Recognise every character of the film frames among the 95 glyphs of the font.

Each character of the lines fitted by tools/fit.py is compared with the 95 ASCII glyphs, drawn on the
fitted lattice with the fitted blur; the best correlation wins. If the font is the one on the screen,
each character is recognised as itself.

usage: python tools/identify.py        (needs tools/fits.pkl, made by tools/fit.py)
"""
import collections, pickle, sys
import numpy as np
sys.path[:0] = ['tools', 'font']
import build, fit

MIN_CORR = 0.8                      # lines fitted worse than this are too blurred to tell anything
font = {chr(cp): rows for cp, rows in build.load_sources().items() if 32 <= cp < 127}
fit.REF = font
names = [ch for ch in font if ch != ' ']
dots = np.array([[c == '#' for row in font[ch] for c in row] for ch in names], float)     # 94 x 80
tally = {}
for prefix, text, corr, p, _ in pickle.load(open('tools/fits.pkl', 'rb')):
    if corr < MIN_CORR:
        continue
    im, lit = fit.img(prefix) / 255, fit.dots(text)
    for i, ch in enumerate(text):
        x0, y0 = p[0] + i * p[2], p[1] + p[4] * i * p[2]
        X = np.arange(int(max(0, x0 - 1)), int(min(im.shape[1], x0 + p[2] + 1)), dtype=float)
        Y = np.arange(int(max(0, y0 - p[3])), int(min(im.shape[0], y0 + 10 * p[3])), dtype=float)
        if ch == ' ' or len(X) < 5:
            continue
        film = im[int(Y[0]):int(Y[-1]) + 1, int(X[0]):int(X[-1]) + 1].ravel()
        x, y = fit.centres(np.array([(i, c, r) for r in range(10) for c in range(8)], float), p)
        gx = np.exp(-(X[None, :] - x[:, None]) ** 2 / (2 * p[5] ** 2))
        gy = np.exp(-(Y[None, :] - y[:, None]) ** 2 / (2 * p[6] ** 2))
        near = lit[abs(lit[:, 0] - i) == 1]                                # the light of both neighbours
        drawn = dots @ (gy[:, :, None] * gx[:, None, :]).reshape(80, -1)
        if len(near):
            drawn = drawn + fit.model(near, p, X, Y).ravel()
        drawn, film = drawn - drawn.mean(1, keepdims=True), film - film.mean()
        best = names[int((drawn @ film / np.linalg.norm(drawn, axis=1)).argmax())]
        size = p[2] / 8
        group = 'over 2.4 pixels per dot' if size >= 2.4 else '1.9 to 2.4' if size >= 1.9 else 'under 1.9'
        n = tally.setdefault(group, [0, 0, collections.Counter()])
        n[0] += 1
        n[1] += best == ch
        if best != ch:
            n[2][f'{ch}>{best}'] += 1
for group in sorted(tally):
    n, right, wrong = tally[group]
    print(f'{group:<24} {right} of {n} ({100 * right / n:.0f} %)   ' + '  '.join(f'{k} x{v}' for k, v in wrong.most_common(8)))
print('all', sum(t[1] for t in tally.values()), 'of', sum(t[0] for t in tally.values()))
