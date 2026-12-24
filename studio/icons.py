"""Draws the phone app's icons from the same picture and thin V as the TV app's icon. Run from the project folder: python studio/icons.py"""
from PIL import Image, ImageDraw, ImageFilter
N = 2048
src = Image.open('img/clear.jpg').convert('RGB'); w, h = src.size
side = int(h * .9); left = int(w * .5 - side / 2); base = src.crop((left, h - side, left + side, h)).resize((N, N), Image.LANCZOS)
def v(size, scale, colour, stroke):
    im = Image.new('RGBA', (size, size)); d = ImageDraw.Draw(im); c = size / 2; hw, hh = size * scale * .43, size * scale * .5; s = size * stroke
    d.polygon([(c - hw, c - hh), (c - hw + s, c - hh), (c, c + hh - s * 1.5), (c + hw - s, c - hh), (c + hw, c - hh), (c + s * .52, c + hh), (c - s * .52, c + hh)], fill=colour); return im
mark = v(N, .4, (246, 246, 248, 255), .036); shade = v(N, .4, (0, 0, 0, 120), .036).filter(ImageFilter.GaussianBlur(26))
full = Image.alpha_composite(Image.alpha_composite(base.convert('RGBA'), shade), mark).convert('RGB') # the V stays inside the middle, so any mask shape can cut the corners
for n in (512, 192, 180): full.resize((n, n), Image.LANCZOS).save(f'app/icon-{n}.png', optimize=True)
v(768, .8, (255, 255, 255, 255), .13).resize((96, 96), Image.LANCZOS).save('app/badge.png', optimize=True) # Android shows only its shape, in the status bar
