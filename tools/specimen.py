"""Render a specimen of the built fonts: specimen.py out.png [px]"""
import sys
from PIL import Image, ImageDraw, ImageFont
out, px = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 40
TEXT = ['GREETINGS PROFESSOR FALKEN.', '', 'Hello.', '', 'HOW ARE YOU FEELING TODAY?', '',
        "I'm fine. How are you?", '', 'SHALL WE PLAY A GAME?  (311) 437-8739',
        r'PS C:\Users\falken> Get-ChildItem -Path ~ | Where-Object { $_.Length -gt 1kb }',
        '┌──────┬─────┐ ╔═════╗ àéèêëîïôùûüç ÀÉÈÊÇ œ€ «déjà vu» ░▒▓█',
        '│ WOPR │ ok  │ ║ 0 1 ║ !"#$%&\'()*+,-./:;<=>?@[\\]^_`{|}~',
        '└──────┴─────┘ ╚═════╝ abcdefghijklmnopqrstuvwxyz 0123456789',
        'Μῆνιν ἄειδε, θεά, Πηληϊάδεω Ἀχιλῆος   ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ']
themes = {'Movie': ((0xA8, 0xF1, 0xFE), (0x12, 0x15, 0x2D)), 'Comfort': ((0x6E, 0xEB, 0x9A), (2, 5, 3)),
          'Faithful': ((0x8A, 0xD2, 0xFF), (0x26, 0x23, 0x24))}
w, h = int(px * 0.4), px
tiles = []
for style, (fg, bg) in themes.items():
    font = ImageFont.truetype(f'dist/fonts/WGTerminal-{style}.ttf', px)
    im = Image.new('RGB', (w * 82, h * (len(TEXT) + 1)), bg)
    d = ImageDraw.Draw(im)
    for i, line in enumerate(TEXT):
        for j, ch in enumerate(line):
            d.text((w * (j + 1), h * i + h // 2), ch, font=font, fill=fg)
    tiles.append(im)
sheet = Image.new('RGB', (tiles[0].width, sum(t.height for t in tiles)))
y = 0
for t in tiles:
    sheet.paste(t, (0, y)); y += t.height
sheet.save(out)
print(sheet.size)
