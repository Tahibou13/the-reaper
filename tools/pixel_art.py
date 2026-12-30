"""Pixel art for the catalog page (app/static/px/): block textures for the style cards + the YouTube Reaper. Original, generated.
python tools/pixel_art.py"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import os, random
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app", "static", "px")
os.makedirs(OUT, exist_ok=True)


def tile(colors, seed, w=16, h=16):
    r = random.Random(seed); im = Image.new("RGB", (w, h))
    for y in range(h):
        for x in range(w):
            im.putpixel((x, y), r.choice(colors))
    return im


def save(im, name, scale=1):
    if scale > 1:
        im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    im.save(os.path.join(OUT, name))


save(tile([(54, 56, 62), (60, 62, 68), (48, 50, 56), (66, 68, 74), (44, 46, 52)], 11), "stone.png")
save(tile([(118, 118, 118), (128, 128, 128), (110, 110, 110), (136, 136, 136), (102, 102, 102)], 12), "stone_light.png")
save(tile([(46, 160, 70), (54, 176, 80), (40, 144, 62), (62, 190, 90)], 21), "emerald.png")
dirt = tile([(121, 85, 58), (134, 96, 67), (108, 76, 52), (150, 108, 76), (97, 68, 46)], 3)
grass = dirt.copy(); r = random.Random(7)
for x in range(16):
    for y in range(r.choice([3, 4, 4, 5, 6])):
        grass.putpixel((x, y), r.choice([(92, 160, 52), (106, 178, 60), (80, 142, 44), (118, 190, 70)]))
save(grass, "grass.png")

# ---- the YouTube Reaper: hooded reaper, glowing red eyes, scythe, YouTube play emblem on the chest (44x48, scaled x8)
W, H = 44, 48
im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
ROBE, ROBE2, ROBE3, VOID, EYE = (34, 26, 58), (50, 40, 86), (22, 16, 38), (8, 6, 14), (255, 40, 48)
WOOD, WOOD2, BLADE, BLADE2, BLADE3, BONE = (130, 86, 44), (92, 58, 28), (236, 240, 246), (170, 182, 196), (108, 118, 132), (233, 228, 212)
YT, YT2 = (230, 33, 23), (160, 18, 12)
d.line([(34, 5), (27, 47)], fill=WOOD, width=2); d.line([(35, 6), (28, 47)], fill=WOOD2, width=1)
d.polygon([(34, 5), (25, 2), (14, 3), (6, 8), (2, 15), (9, 10), (18, 7), (28, 7), (34, 8)], fill=BLADE2)
d.polygon([(34, 5), (25, 2), (14, 3), (7, 7), (15, 5), (25, 4)], fill=BLADE)
d.line([(3, 14), (9, 10), (18, 7), (28, 7), (34, 8)], fill=BLADE3)
d.polygon([(12, 21), (30, 21), (37, 47), (5, 47)], fill=ROBE)
d.polygon([(21, 22), (30, 21), (37, 47), (24, 47)], fill=ROBE2)
d.polygon([(12, 21), (16, 22), (13, 47), (5, 47)], fill=ROBE3)
d.ellipse([(11, 8), (31, 29)], fill=ROBE)
d.ellipse([(13, 9), (30, 26)], fill=ROBE2)
d.ellipse([(15, 12), (28, 26)], fill=VOID)
for x, y in ((18, 18), (19, 18), (23, 18), (24, 18)):
    im.putpixel((x, y), EYE)
for x, y in ((18, 19), (24, 19)):
    im.putpixel((x, y), (150, 20, 28))
# YouTube emblem on the chest
d.rectangle([(15, 32), (25, 39)], fill=YT); d.line([(15, 39), (25, 39)], fill=YT2)
d.polygon([(19, 33), (19, 37), (22, 35)], fill=(255, 255, 255))
# bony hand on the handle + sleeve
d.polygon([(23, 26), (30, 27), (30, 30), (24, 31)], fill=ROBE2)
for x, y in ((29, 28), (30, 28), (31, 28), (29, 29), (30, 29), (31, 29), (28, 29)):
    im.putpixel((x, y), BONE)
d.line([(5, 47), (37, 47)], fill=ROBE3)
save(im, "reaper.png", 8)
# blink frame: eyes off
blink = im.copy()
for x, y in ((18, 18), (19, 18), (23, 18), (24, 18), (18, 19), (24, 19)):
    blink.putpixel((x, y), VOID)
save(blink, "reaper_blink.png", 8)

# floating YouTube play block
yt = Image.new("RGBA", (16, 12), (0, 0, 0, 0)); d = ImageDraw.Draw(yt)
d.rectangle([(1, 0), (14, 11)], fill=YT); d.rectangle([(0, 1), (15, 10)], fill=YT)
d.rectangle([(1, 1), (14, 2)], fill=(250, 70, 60)); d.rectangle([(1, 10), (14, 10)], fill=YT2)
d.polygon([(6, 3), (6, 8), (10, 5)], fill=(255, 255, 255))
save(yt, "yt.png", 8)
print("pixel art ->", OUT, sorted(os.listdir(OUT)))
