"""Read the hex dump of the SSM VB3 "6x7" character EPROM from Herb Johnson's 600 dpi scan.

The page is a typewritten dump of 128 lines (two blocks, of 63 and 65): a 3-digit address and 16 bytes,
2048 bytes in all, 16 per character. The address column is known in advance (000, 010 ... 7F0)
and contains every hex digit: it provides the labelled samples the 4096 data digits are
matched against, then the digits read with a clear margin refine the templates.

usage: python -I tools/rom_ocr.py scan.jpg out_prefix [doubtful.png]
  -> out_prefix.hex (same layout as the page), out_prefix.bin
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

HEX = '0123456789ABCDEF'
ROI = (850, 5150, 400, 4800)      # y0, y1, x0, x1: the dump, without the page title and the margins
INK = 128                         # grey level under which a pixel is ink
SLOTS = [0, 1, 2] + [3 * j + 4 + k for j in range(16) for k in (0, 1)]   # character positions in a line
CW, CH = 48, 64                   # canvas a glyph is centred on, in scan pixels


def runs(mask, gap=0):
    """[(start, end)] of the True runs of a 1-D mask, runs closer than `gap` being merged."""
    out = []
    for i in np.flatnonzero(mask):
        if out and i - out[-1][1] <= gap:
            out[-1][1] = i + 1
        else:
            out.append([i, i + 1])
    return [tuple(r) for r in out]


def glyph(dark, cx, y0, y1, pitch):
    """The character whose centre is near column cx, centred by its ink on a CW x CH canvas."""
    half = int(round(pitch / 2))
    x0 = int(round(cx)) - half
    win = dark[y0:y1, x0:x0 + 2 * half].copy()
    lab, n = ndimage.label(win > 0.5)
    if n:
        sizes = ndimage.sum(np.ones_like(win), lab, range(1, n + 1))
        for i, s in enumerate(sizes, 1):
            if s < 25:                      # specks of dust
                win[lab == i] = 0
    ys, xs = np.nonzero(win > 0.5)
    canvas = np.zeros((CH, CW), np.float32)
    if len(ys) == 0:
        return canvas
    my, mx = (ys.min() + ys.max() + 1) // 2, (xs.min() + xs.max() + 1) // 2
    for y in range(CH):
        sy = my - CH // 2 + y
        if 0 <= sy < win.shape[0]:
            sx0 = mx - CW // 2
            a, b = max(sx0, 0), min(sx0 + CW, win.shape[1])
            canvas[y, a - sx0:b - sx0] = win[sy, a:b]
    return canvas


def read_cells(path):
    """Return the glyph canvases, shape (128 lines, 35 characters, CH, CW)."""
    grey = np.asarray(Image.open(path).convert('L')).astype(np.float32)
    y0, y1, x0, x1 = ROI
    grey = grey[y0:y1, x0:x1]
    ink = grey < INK
    dark = np.clip((255 - grey) / 255, 0, 1)
    blocks = [r for r in runs(ink.sum(0) > 3, gap=120) if r[1] - r[0] > 1000]
    if len(blocks) != 2:
        raise SystemExit(f'expected 2 blocks of text, found {blocks}')
    cells = []
    for bx0, bx1 in blocks:
        # the page is about half a degree askew, enough for neighbouring lines to overlap over the
        # width of a block: measure the slope between both ends of the lines, then shift the
        # columns of pixels to straighten them
        ends = [[r for r in runs(ink[:, a:a + 120].sum(1) > 3, gap=3) if r[1] - r[0] > 20]
                for a in (bx0, bx1 - 120)]
        if len(ends[0]) != len(ends[1]):
            raise SystemExit(f'block {bx0}-{bx1}: {len(ends[0])} lines on the left, {len(ends[1])} on the right')
        slope = np.median([r[0] - l[0] for l, r in zip(*ends)]) / (bx1 - bx0 - 120)
        for x in range(bx0, bx1):
            shift = -int(round(slope * (x - bx0)))
            ink[:, x], dark[:, x] = np.roll(ink[:, x], shift), np.roll(dark[:, x], shift)
        lines = [r for r in runs(ink[:, bx0:bx1].sum(1) > 8, gap=3) if r[1] - r[0] > 20]
        if len(lines) != len(ends[0]):
            raise SystemExit(f'block {bx0}-{bx1}: {len(lines)} lines once straightened, {len(ends[0])} before')
        for ly0, ly1 in lines:
            band = ink[ly0:ly1, bx0:bx1]
            lab, n = ndimage.label(band)
            objs = [s for s in ndimage.find_objects(lab) if (s[0].stop - s[0].start) > 18]
            cx = np.array(sorted((s[1].start + s[1].stop) / 2 for s in objs))
            pitch = (cx[-1] - cx[0]) / 50           # a line is 51 characters long
            slot = np.round((cx - cx[0]) / pitch)
            pitch, origin = np.polyfit(slot, cx, 1)  # least-squares grid through the characters
            pad = 6
            cells.append([glyph(dark, bx0 + origin + pitch * s, max(ly0 - pad, 0), ly1 + pad, pitch)
                          for s in SLOTS])
    if len(cells) != 128:
        raise SystemExit(f'expected 128 lines, found {len(cells)}')
    return np.array(cells)


def features(cells):
    """Blur and halve the canvases: (n, CH/2 * CW/2) vectors."""
    f = ndimage.gaussian_filter(cells, sigma=(0, 1.2, 1.2))
    return f[:, ::2, ::2]


def scores(feat, templates, reach=3):
    """Best normalised correlation of every glyph with every template over small shifts."""
    n = len(feat)
    best = np.full((n, len(templates)), -1.0, np.float32)
    flat = feat.reshape(n, -1)
    flat = flat / (np.linalg.norm(flat, axis=1, keepdims=True) + 1e-9)
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            t = np.roll(templates, (dy, dx), axis=(1, 2)).reshape(len(templates), -1)
            t = t / (np.linalg.norm(t, axis=1, keepdims=True) + 1e-9)
            best = np.maximum(best, flat @ t.T)
    return best


def main(scan, prefix, doubtful=None):
    cells = read_cells(scan)                       # 128 x 35
    feat = features(cells.reshape(-1, CH, CW))
    truth = np.full((128, 35), -1)
    for line in range(128):
        truth[line, :3] = [HEX.index(c) for c in f'{line * 16:03X}']
    truth = truth.reshape(-1)
    labels, known = truth.copy(), truth >= 0
    for step in range(3):
        templates = np.array([feat[known & (labels == d)].mean(0) for d in range(16)])
        s = scores(feat, templates)
        order = np.sort(s, axis=1)
        margin = order[:, -1] - order[:, -2]
        labels = s.argmax(1)
        known = margin > 0.04                       # the next templates use the clear readings only
    wrong = np.flatnonzero((truth >= 0) & (labels != truth))
    print(f'address column: {int((truth >= 0).sum()) - len(wrong)} of {int((truth >= 0).sum())} digits read right')
    data_idx = np.arange(128 * 35).reshape(128, 35)[:, 3:]
    digits = labels[data_idx].reshape(128, 16, 2)
    rom = (digits[..., 0] * 16 + digits[..., 1]).astype(np.uint8)
    m = margin[data_idx].reshape(128, 16, 2)
    print(f'data digits: lowest margin {m.min():.3f}, {int((m < 0.04).sum())} under 0.04')
    with open(prefix + '.hex', 'w', newline='\n') as f:
        for line in range(128):
            f.write(f'{line * 16:03X} ' + ' '.join(f'{b:02X}' for b in rom[line]) + '\n')
    rom.tofile(prefix + '.bin')
    print(f'{prefix}.hex, {prefix}.bin: {rom.size} bytes')
    if doubtful:
        # the least certain digits, each with the two bytes around it, for a check by eye
        worst = np.argsort(m.reshape(-1))[:120]
        tiles = []
        for w in worst:
            line, byte, k = w // 32, (w % 32) // 2, w % 2
            idx = data_idx[line, byte * 2 + k]
            tiles.append((f'{line * 16 + byte:03X}{"hl"[k]}={HEX[labels[idx]]} {m.reshape(-1)[w]:.2f}', cells.reshape(-1, CH, CW)[idx]))
        from PIL import ImageDraw
        sheet = Image.new('L', (12 * 110, 10 * 90), 255)
        d = ImageDraw.Draw(sheet)
        for i, (text, c) in enumerate(tiles):
            x, y = (i % 12) * 110, (i // 12) * 90
            sheet.paste(Image.fromarray((255 - c * 255).astype(np.uint8)), (x + 4, y + 2))
            d.text((x + 4, y + 68), text, fill=0)
        sheet.save(doubtful)


if __name__ == '__main__':
    main(*sys.argv[1:])
