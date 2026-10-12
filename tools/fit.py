"""Fit a dot lattice to each known text line of the screenshots, then deconvolve the
per-dot intensities so every glyph of the reference font can be checked against the film."""
import glob, sys, pickle, numpy as np
from PIL import Image
from scipy.optimize import minimize, nnls
sys.path.insert(0, 'tools')
from dump_ref import glyphs
from lines import L

REF = glyphs('references/WarGames Terminal Fonts/WarGames Terminal N F.xpm')
IMG = {}


def img(prefix):
    if prefix not in IMG:
        f = glob.glob(f'references/{prefix}*.jpg')[0]
        IMG[prefix] = np.asarray(Image.open(f).convert('RGB')).astype(float).max(axis=2)
    return IMG[prefix]


def dots(text, all_cells=False):
    """(char index, col, row) of dots; lit dots of the reference, or every cell position."""
    out = []
    for i, ch in enumerate(text):
        g = REF[ch]
        for r in range(10):
            for c in range(8):
                if all_cells or g[r][c] == '#':
                    out.append((i, c, r))
    return np.array(out, float).reshape(-1, 3)


def centres(d, p):
    x0, y0, px, py, slope = p[:5]
    x = x0 + (d[:, 0] + (d[:, 1] + 0.5) / 8) * px
    y = y0 + (d[:, 2] + 0.5) * py + slope * (x - x0)
    return x, y


def model(d, p, X, Y):
    x, y = centres(d, p)
    gx = np.exp(-(X[None, :] - x[:, None]) ** 2 / (2 * p[5] ** 2))
    gy = np.exp(-(Y[None, :] - y[:, None]) ** 2 / (2 * p[6] ** 2))
    return gy.T @ gx


def corr(a, b):
    a = a - a.mean()
    b = b - b.mean()
    return float((a * b).sum() / (np.sqrt((a * a).sum() * (b * b).sum()) + 1e-9))


def fit_line(prefix, text, xl, yt, px, py):
    im = img(prefix)
    first = min(c for c in range(8) if any(row[c] == '#' for row in REF[text[0]]))
    x0 = xl - first * px / 8
    xa, xb = int(max(0, x0 - px)), int(min(im.shape[1], x0 + (len(text) + 1) * px))
    ya, yb = int(max(0, yt - 1.5 * py)), int(min(im.shape[0], yt + (9.3 if any(ch in 'gjpqy,;' for ch in text) else 7.8) * py))
    X, Y = np.arange(xa, xb, dtype=float), np.arange(ya, yb, dtype=float)
    crop = im[ya:yb, xa:xb]
    d = dots(text)
    best = (-2, None)
    for dx in np.arange(-0.6, 0.61, 0.1) * px:
        for dy in np.arange(-1.5, 1.51, 0.25) * py:
            for kx in (0.97, 1.0, 1.03):
                p = [x0 + dx, yt + dy, px * kx, py, 0.0, px / 8 * 0.7, py * 0.35]
                c = corr(model(d, p, X, Y), crop)
                if c > best[0]:
                    best = (c, p)

    def cost(p):
        if p[5] < 0.3 or p[6] < 0.3 or abs(p[2] / px - 1) > 0.08 or abs(p[3] / py - 1) > 0.12 or abs(p[4]) > 0.04:
            return 1.0
        return -corr(model(d, p, X, Y), crop)

    res = minimize(cost, best[1], method='Nelder-Mead',
                   options=dict(xatol=0.01, fatol=1e-5, maxiter=1200, adaptive=True))
    p = res.x
    # non-negative deconvolution of every cell position (8x10), one character at a time;
    # the two nearest dot columns of each neighbour are solved too, as nuisance terms
    maps = np.zeros((len(text), 10, 8))
    amp = []
    for i in range(len(text)):
        cells = [(i, c, r) for r in range(10) for c in range(8)]
        cells += [(i - 1, c, r) for r in range(10) for c in (5, 6, 7)] + [(i + 1, c, r) for r in range(10) for c in (0, 1, 2)]
        d1 = np.array(cells, float)
        x, y = centres(d1, p)
        wx = (X > x[:80].min() - p[2] / 8) & (X < x[:80].max() + p[2] / 8)
        wy = (Y > y[:80].min() - p[3]) & (Y < y[:80].max() + p[3])
        if wx.sum() < 4 or wy.sum() < 4:
            continue
        gx = np.exp(-(X[wx][None, :] - x[:, None]) ** 2 / (2 * p[5] ** 2))
        gy = np.exp(-(Y[wy][None, :] - y[:, None]) ** 2 / (2 * p[6] ** 2))
        A = (gy[:, :, None] * gx[:, None, :]).reshape(len(d1), -1).T
        n = A.shape[1]
        A2 = np.vstack([np.hstack([A, np.ones((A.shape[0], 1))]), np.hstack([0.15 * np.eye(n), np.zeros((n, 1))])])
        b = np.concatenate([crop[np.ix_(wy, wx)].ravel() / 255.0, np.zeros(n)])
        sol = nnls(A2, b, maxiter=20 * n)[0]
        maps[i] = sol[:80].reshape(10, 8)
        g = REF[text[i]]
        amp += [maps[i][r, c] for r in range(10) for c in range(8) if g[r][c] == '#']
    maps /= max(np.percentile(amp, 60), 1e-6) if amp else 1.0
    return -res.fun, p, maps


if __name__ == '__main__':
    only = sys.argv[1] if len(sys.argv) > 1 else ''
    out = []
    for prefix, text, xl, yt, px, py in L:
        if not prefix.startswith(only):
            continue
        c, p, maps = fit_line(prefix, text, xl, yt, px, py)
        print(f'{prefix} {text[:28]:<28} corr {c:.3f}  x0 {p[0]:6.1f} y0 {p[1]:6.1f} px {p[2]:6.2f} '
              f'py {p[3]:5.2f} cell 1:{10 * p[3] / p[2]:.2f} slope {p[4]:+.4f} '
              f'sx {p[5] / (p[2] / 8):.2f}dot sy {p[6] / p[3]:.2f}row', flush=True)
        out.append((prefix, text, c, p, maps))
    pickle.dump(out, open(f'tools/fits{only}.pkl', 'wb'))
