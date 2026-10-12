"""Crop + upscale a region of a screenshot: crop.py src out x0 y0 x1 y1 [scale]"""
import sys
from PIL import Image
src, out, x0, y0, x1, y1 = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7])
k = int(sys.argv[7]) if len(sys.argv) > 7 else 4
im = Image.open(src).convert('RGB').crop((x0, y0, x1, y1))
im.resize((im.width * k, im.height * k), Image.LANCZOS).save(out)
