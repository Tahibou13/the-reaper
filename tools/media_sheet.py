"""Contact sheet of every image / video in a folder (bad downloads are deleted). python tools/media_sheet.py <dir> <out.jpg>"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import glob, os, subprocess, sys
from PIL import Image, ImageDraw

d, out = sys.argv[1], sys.argv[2]
fs = sorted(f for f in glob.glob(os.path.join(d, "*")) if f.lower().endswith((".jpg", ".png", ".webm", ".mp4", ".ogv")))
W, H, cols = 360, 203, 6
ims = []
for f in fs:
    try:
        if f.lower().endswith((".webm", ".mp4", ".ogv")):
            tmp = f + ".thumb.png"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "2", "-i", f, "-frames:v", "1", tmp], check=True)
            im = Image.open(tmp).convert("RGB"); os.remove(tmp)
        else:
            im = Image.open(f).convert("RGB")
        ims.append((f, im))
    except Exception:
        os.remove(f); print("removed bad", os.path.basename(f))
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (W * cols, (H + 18) * max(rows, 1)), "black"); dr = ImageDraw.Draw(sheet)
for k, (f, im) in enumerate(ims):
    im.thumbnail((W, H)); x, y = (k % cols) * W, (k // cols) * (H + 18)
    sheet.paste(im, (x, y)); dr.text((x + 2, y + H + 2), os.path.basename(f)[:44], fill="yellow")
sheet.save(out); print(len(ims), "files ->", out)
