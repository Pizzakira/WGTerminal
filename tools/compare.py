"""Film crop above, glyph set rendered on the fitted lattice below, for visual comparison.
usage: compare.py out.png min_px [ref|src] [text filter a|b|c] [zoom]"""
import sys, pickle, numpy as np
from PIL import Image
sys.path.insert(0, 'tools')
sys.path.insert(0, 'font')
import fit

out, min_px = sys.argv[1], float(sys.argv[2])
if len(sys.argv) > 3 and sys.argv[3] == 'src':
    import build
    fit.REF = {chr(cp): rows for cp, rows in build.load_sources().items()}
K = int(sys.argv[5]) if len(sys.argv) > 5 else 4
FILTER = sys.argv[4].split('|') if len(sys.argv) > 4 else None
strips = []
for prefix, text, c, p, maps in pickle.load(open('tools/fits.pkl', 'rb')):
    if p[2] < min_px or (FILTER and not any(f in text for f in FILTER)):
        continue
    im = fit.img(prefix)
    xa, xb = int(max(0, p[0] - p[2] / 2)), int(min(im.shape[1], p[0] + (len(text) + 0.5) * p[2]))
    ya, yb = int(max(0, p[1] - 2 * p[3])), int(min(im.shape[0], p[1] + 10.5 * p[3]))
    # synthetic view at K x resolution
    X = np.arange(xa, xb, 1 / K) + 0.5 / K - 0.5
    Y = np.arange(ya, yb, 1 / K) + 0.5 / K - 0.5
    q = list(p)
    q[5], q[6] = p[2] / 8 * 0.55, p[3] * 0.30
    m = fit.model(fit.dots(text), q, X, Y)
    m = np.clip(m / 1.0, 0, 1) * 255
    real = Image.fromarray(im[ya:yb, xa:xb].astype(np.uint8)).resize((len(X), len(Y)), Image.BICUBIC)
    pair = Image.new('L', (len(X), 2 * len(Y) + 6), 60)
    pair.paste(real, (0, 0))
    pair.paste(Image.fromarray(m.astype(np.uint8)), (0, len(Y) + 6))
    strips.append(pair)
W = max(s.width for s in strips)
sheet = Image.new('L', (W, sum(s.height + 14 for s in strips)), 0)
y = 0
for s in strips:
    sheet.paste(s, (0, y))
    y += s.height + 14
sheet.save(out)
print(out, sheet.size, len(strips), 'lines')
