"""Make the four pictures of the README: the film frame and the same scene in the three fonts.

The three screenshots are made by tools/scene.ps1 (real console windows, 16x40 cell):
    comparison.py shots_dir out_dir      with shots_dir/Faithful.png, Movie.png, Comfort.png
    -> out_dir/scene-film.png, scene-faithful.png, scene-movie.png, scene-comfort.png
"""
import glob, os, sys
from PIL import Image, ImageDraw, ImageFont

shots, out = sys.argv[1], sys.argv[2]
W, H, BAR = 58 * 16, 11 * 40, 36               # the text of the scene: 58 columns by 11 rows
FG, DARK = (0x8A, 0xD2, 0xFF), (0x14, 0x14, 0x16)
label = ImageFont.truetype('dist/fonts/WGTerminal-Faithful.ttf', 20)


def save(name, image, caption):
    p = Image.new('RGB', (W, image.height + BAR), DARK)
    p.paste(image, (0, BAR))
    d = ImageDraw.Draw(p)
    d.fontmode = '1'
    d.text((8, 8), caption, font=label, fill=FG)
    path = os.path.join(out, f'scene-{name}.png')
    p.save(path)
    print(path, p.size)


film = Image.open(glob.glob('references/0.30.09*.jpg')[0]).convert('RGB')
save('film', film.resize((W, round(film.height * W / film.width)), Image.LANCZOS), 'THE FILM (0:30)')
for name, caption in (('Faithful', 'FAITHFUL - the character ROM, dot for dot'),
                      ('Movie', 'MOVIE - the look of the film'),
                      ('Comfort', 'COMFORT - everyday use, i and l redrawn')):
    shot = Image.open(os.path.join(shots, name + '.png')).convert('RGB').crop((0, 0, W, H))
    save(name.lower(), shot, caption)
