"""Logos never go in as photos (2026-11-07: a member's Deep Dive video "picks images that have logos" - a Commons search for a
company returns its logo, an SVG drawn as a PNG that passed every test). studio.gate.logo_name_reason (a result named like a logo /
emblem / icon / SVG, before the download) + graphic_reason (a downloaded picture that is mostly flat colour), and fetch's three
picture searches (Commons, Openverse, the web search) skipping both. No network: requests is faked.
   python tools/graphic_check_selftest.py"""
import io, json, os, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np                                                   # noqa: E402
from PIL import Image, ImageDraw, ImageFont                          # noqa: E402
from studio import gate as G                                         # noqa: E402

N = {"ok": 0, "bad": 0}
TMP = tempfile.mkdtemp(prefix="graphic_")


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


def logo(path, w=1600, h=900, bg=(255, 255, 255), alpha=False):
    im = Image.new("RGBA" if alpha else "RGB", (w, h), (0, 0, 0, 0) if alpha else bg)
    d = ImageDraw.Draw(im)
    d.ellipse((w * .1, h * .2, w * .35, h * .8), fill=(200, 30, 40, 255))
    try:
        f = ImageFont.truetype(os.path.join(ROOT, "library", "fonts", "Archivo-900.ttf"), int(h * .22))
    except OSError:
        f = ImageFont.load_default()
    d.text((w * .42, h * .36), "ACME MINING", fill=(20, 30, 90, 255), font=f)
    im.save(path)
    return path


def photo(path, w=1600, h=900, seed=1, dark=False, sky=0.0):
    rnd = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w]
    base = np.stack([60 + 120 * x / w, 90 + 80 * y / h, 140 - 60 * x / w], axis=2)
    if dark:
        base = base * 0.18
    a = base + rnd.normal(0, 6, base.shape)                          # sensor grain
    if sky:
        a[: int(h * sky)] = 255                                      # a blown-out sky: pure white
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(path, quality=88)
    return path


print("by name (before the download):")
ok(G.logo_name_reason("File:Rio Tinto logo.svg") is not None, "'File:Rio Tinto logo.svg' is a logo")
ok(G.logo_name_reason("https://upload.wikimedia.org/wikipedia/commons/thumb/a/ab/Acme.svg/2560px-Acme.svg.png") is not None,
   "a Commons SVG drawn as a PNG (the url) is a drawing")
ok(G.logo_name_reason("Coat of arms of Chile") is not None and G.logo_name_reason("Flag of Indonesia.png") is not None,
   "a coat of arms and a flag file are graphics")
ok(G.logo_name_reason("File:Grasberg mine aerial 2014.jpg") is None, "an aerial photo's name passes")
ok(G.logo_name_reason("Logan Airport terminal at night") is None and G.logo_name_reason("Iconic bridge at dusk") is None,
   "'Logan' / 'Iconic' are no logo / icon")
ok(G.logo_name_reason("File:Rio Tinto logo.svg", "the company changed its logo in 2023") is None,
   "a line about a logo keeps it")

print("by its pixels (after the download):")
r = G.graphic_reason(logo(os.path.join(TMP, "logo.png")))
ok(r is not None, f"a wordmark on white: {r}")
r = G.graphic_reason(logo(os.path.join(TMP, "logo_a.png"), alpha=True))
ok(r is not None, f"a transparent PNG logo (shown on white): {r}")
r = G.graphic_reason(logo(os.path.join(TMP, "logo_dark.jpg"), bg=(12, 14, 40)))
ok(r is not None, f"a logo on a dark plate, saved as a JPEG: {r}")
ok(G.graphic_reason(photo(os.path.join(TMP, "p1.jpg"))) is None, "a photo (gradient + grain) passes")
ok(G.graphic_reason(photo(os.path.join(TMP, "p2.jpg"), dark=True)) is None, "a dark night photo passes")
ok(G.graphic_reason(photo(os.path.join(TMP, "p3.jpg"), sky=0.55)) is None, "a photo with a blown-out white sky over half of it passes")
ok(G.graphic_reason(os.path.join(TMP, "logo.png"), "the old logo on the wall") is None, "a line about a logo keeps it")
ok(all(G.graphic_reason(photo(os.path.join(TMP, f"p{k}.jpg"), seed=k)) is None for k in range(4, 9)), "5 more photos pass")

print("fetch's picture searches skip them (no network):")
from studio import fetch                                             # noqa: E402


class R:
    def __init__(self, js=None, content=b"", ctype="image/jpeg", status=200):
        self._js, self.content, self.status_code, self.headers = js, content, status, {"content-type": ctype}

    def json(self):
        return self._js


LOGO = open(logo(os.path.join(TMP, "l.png")), "rb").read()
LOGO2 = open(logo(os.path.join(TMP, "l2.jpg"), bg=(250, 250, 250)), "rb").read()
PHOTO = open(photo(os.path.join(TMP, "ph.jpg"), seed=11), "rb").read()
got = []


def fake_get(url, params=None, headers=None, timeout=None, **k):
    got.append(url)
    if "commons.wikimedia.org/w/api.php" in url:
        pages = {"1": {"title": "File:Acme Mining logo.svg", "imageinfo": [{"thumburl": "https://u/thumb/Acme_Mining_logo.svg/2560px-Acme_Mining_logo.svg.png",
                                                                           "width": 2560, "extmetadata": {}}]},
                 "2": {"title": "File:Acme Mining headframe.jpg", "imageinfo": [{"thumburl": "https://u/plain_headframe.jpg", "width": 2560,
                                                                                 "extmetadata": {"ImageDescription": {"value": "acme mining"}}}]},
                 "3": {"title": "File:Acme Mining pit 2019.jpg", "imageinfo": [{"thumburl": "https://u/pit.jpg", "width": 2560,
                                                                                "descriptionurl": "https://c/pit", "extmetadata": {}}]}}
        return R({"query": {"pages": pages}})
    if "api.openverse.org" in url:
        return R({"results": [{"title": "Acme Mining emblem", "url": "https://o/emblem.png", "width": 2000, "license": "by", "tags": []},
                              {"title": "Acme Mining truck", "url": "https://o/flatlogo.png", "width": 2000, "license": "by", "tags": []},
                              {"title": "Acme Mining truck at dawn", "url": "https://o/truck.jpg", "width": 2000, "license": "by",
                               "tags": [], "foreign_landing_url": "https://o/l/truck"}]})
    if url.endswith(("plain_headframe.jpg", "flatlogo.png")):
        return R(content=LOGO2 + b"\0" * 70000)                       # an innocent name, a logo's pixels
    if url.endswith(("pit.jpg", "truck.jpg")):
        return R(content=PHOTO + b"\0" * 70000)
    return R(content=LOGO)


_get = fetch.requests.get
fetch.requests.get = fake_get
try:
    dest = os.path.join(TMP, "shot_1.jpg")
    got.clear()
    m = fetch.wiki_image("Acme Mining pit", dest, line="Acme's open pit is the biggest in the region")
    ok(m and m["title"] == "File:Acme Mining pit 2019.jpg", f"Commons: the logo skipped by name, the drawing by its pixels, the photo taken ({m and m['title']})")
    ok(not any("Acme_Mining_logo" in u for u in got), "Commons: the logo file was never downloaded")
    got.clear()
    m = fetch.wiki_image("Acme Mining logo", dest, line="Acme's new logo cost millions")
    ok(m and m["title"] == "File:Acme Mining logo.svg", "Commons: a line about the logo keeps it")
    got.clear()
    m = fetch.openverse_image("Acme Mining truck", dest, line="its trucks run day and night")
    ok(m and m["url"] == "https://o/l/truck", f"Openverse: an emblem by name and a flat logo by pixels skipped, the photo taken ({m and m['url']})")
finally:
    fetch.requests.get = _get
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{N['ok']} ok, {N['bad']} failed")
sys.exit(1 if N["bad"] else 0)
