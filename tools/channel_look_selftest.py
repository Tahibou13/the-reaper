"""THE LOOK CHECK of the channel analysis (studio/reapchannel.py, 2026-11-16 - the Gaming Docs live test of the V5 Channel Analyzer):
CHANNEL_STYLE.md's "What to build" named detector clusters that each MIXED several graphics (one 'logo card' look held GTA logos,
covers over their blur, a chapter card, a stamp and an article strip) as ONE device each, while the channel's signature - article
excerpts with a highlighter, one template in 4 videos - sat under "label only". Since then a group is ONE graphic only when its
content-light layout + kind AND its picture-model look agree across its videos; a group that does not is peeled to its core, or is a
MIXED group listed in What to build with its montage - never one device; a text device whose letters come back in several graphics
is a TYPE, not a template.

  .venv\\Scripts\\python.exe tools\\channel_look_selftest.py      -> "ALL OK (N checks)" or the failed checks (exit 1)

1. the content-light distance: two article cards with other words sit closer than an article card and a logo; the same cards
   in 3 videos AGREE (one graphic), cards + logos + numbers do not
2. _look_groups: a label group of 6 cards + 1 logo in 3 videos is peeled to the 6 cards (one graphic) and the logo leaves; a group of
   cards, logos and numbers in 3 videos is MIXED with >= 2 graphics; a minority that agrees is no core (LOOK_CORE); two groups of the
   same cards merge; a SigLIP look of one subject on different layouts (the 'logo card' case) is MIXED
3. CHANNEL_STYLE.md's What to build (_style_md): templates only for the STYLE graphics, every MIXED group named with its montage and
   "NEVER one template", a text device that is a TYPE listed as a text style (not a template), a label-only line only when one is left
4. the card background: the live test's three near-whites are ONE colour (nothing to ask the member), white vs cream paper differ
No network, no picture model (stand-in embeddings and label probabilities), every file in a temp folder.
"""
import os, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ["YTA_NO_GATE"] = "1"
import studio                                                   # noqa: E402,F401  (the licence check)
from studio import reapchannel as RC                            # noqa: E402
import numpy as np                                              # noqa: E402
from PIL import Image, ImageDraw, ImageFilter, ImageFont        # noqa: E402

TMP = tempfile.mkdtemp(prefix="channel_look_selftest_")
RC.U.DIR = os.path.join(TMP, "user_styles")
N, BAD = [0], []
RNG = np.random.default_rng(7)
FONT = ImageFont.truetype(os.path.join(ROOT, "library", "fonts", "Inter.ttf"), 64)


def ok(cond, what):
    N[0] += 1
    print(("ok   " if cond else "FAIL ") + what)
    if not cond:
        BAD.append(what)


def stage(w=384, h=216):
    """a dark slate gradient (the stage designed cards sit on)"""
    y = np.linspace(0, 1, h)[:, None, None]
    top, bot = np.array([35, 43, 45]), np.array([13, 18, 21])
    return Image.fromarray(np.broadcast_to(top * (1 - y) + bot * y, (h, w, 3)).astype("uint8"))


def card(seed):
    """an article excerpt: a paper card with lines of 'text' (other words each time) and a yellow highlight"""
    r = np.random.default_rng(seed)
    im = stage(); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 58, 62, 326, 150
    d.rectangle([x0, y0, x1, y1], fill=(246, 246, 240))
    for k in range(5):
        y = y0 + 12 + k * 15
        x = x0 + 10
        while x < x1 - 30:
            wl = int(r.integers(8, 30))
            d.rectangle([x, y, min(x + wl, x1 - 12), y + 5], fill=(40, 40, 40))
            x += wl + 5
        if k == int(r.integers(1, 4)):
            d.rectangle([x0 + 40, y - 3, x0 + 40 + int(r.integers(60, 150)), y + 8], outline=None, fill=(222, 212, 111))
    return im


def logo(seed):
    """a logo alone on the stage: a coloured mark, no text lines"""
    r = np.random.default_rng(seed)
    im = stage(); d = ImageDraw.Draw(im)
    c = tuple(int(v) for v in r.integers(60, 255, 3))
    cx, cy, s = 192 + int(r.integers(-6, 6)), 108, int(r.integers(34, 48))
    d.ellipse([cx - s, cy - s, cx + s, cy + s], fill=c)
    d.polygon([(cx - s // 2, cy + s // 2), (cx, cy - s // 2), (cx + s // 2, cy + s // 2)], fill=(250, 250, 250))
    return im


def number(seed):
    """a big number on the stage"""
    r = np.random.default_rng(seed)
    im = stage(); d = ImageDraw.Draw(im)
    d.text((70, 70), f"{int(r.integers(1000, 9999))}", font=FONT, fill=(245, 245, 240))
    return im


def photo(seed):
    """footage-like: a busy picture over its own blurred copy (another subject each time)"""
    a = (np.random.default_rng(seed).random((216, 384, 3)) * 255).astype("uint8")
    im = Image.fromarray(a).resize((96, 54)).resize((384, 216))
    bg = im.filter(ImageFilter.GaussianBlur(12))
    bg.paste(im.crop((96, 22, 288, 194)), (96, 22))
    return bg


KINDS = {"card": card, "logo": logo, "number": number, "photo": photo}
LAB = {"card": "quote card", "logo": "logo card", "number": "big number", "photo": "headline over picture"}
GL = [lab for lab, _ in RC.GRAPHIC_P]
NGF = len(RC.GRAPHIC_P) + len(RC.FOOTAGE_P)
BASE_E = {k: RNG.normal(size=32) for k in KINDS}            # the picture model's look of each kind (content-free part)


def _vids(js, U):
    return {U[j]["v"] for j in js}


def world(spec, subject=None):
    """spec = [(kind, video)] -> (U, F, PR, UE): one unit per shot, 2 frames each; PR = the kind's label most likely; UE = the
    kind's look + this shot's content (subject: one shared content vector = the same subject on every shot, the 'logo card' case)"""
    U, F, PR, UE = [], [], [], {}
    sub = RNG.normal(size=32) * 3 if subject is not None else None
    for j, (kind, v) in enumerate(spec):
        ks = []
        for i in range(2):
            p = os.path.join(TMP, f"f_{len(F):04d}.jpg")
            KINDS[kind](1000 * j + i).save(p, quality=92)
            F.append({"f": p, "t": 2.0 * j + i * 0.5, "v": v})
            row = np.full(NGF, 0.2 / (NGF - 1)); row[GL.index(LAB[kind])] = 0.8
            PR.append(row); ks.append(len(F) - 1)
        U.append({"v": v, "w": "w1", "a": 2.0 * j, "b": 2.0 * j + 1.8, "frames": ks, "label": LAB[kind], "look": 1})
        e = BASE_E[kind] + (sub if sub is not None else RNG.normal(size=32) * 0.35)
        UE[j] = e / np.linalg.norm(e)
    return U, F, np.array(PR), UE


try:
    # 1. the distances
    print("1. the content-light distance")
    U, F, PR, UE = world([("card", 1), ("card", 2), ("logo", 1), ("card", 3), ("number", 2), ("logo", 3)])
    LS = RC._LookSpace(U, F, PR, NGF, UE)
    ok(LS.d(0, 1) < LS.d(0, 2) and LS.d(0, 3) < LS.d(0, 4), f"two article cards with other words sit closer ({LS.d(0, 1):.2f}) than a card "
       f"and a logo ({LS.d(0, 2):.2f}) or a number ({LS.d(0, 4):.2f})")
    ok(LS.agrees([0, 1, 3]), f"the same card in 3 videos AGREES - one graphic {LS.spread([0, 1, 3])}")
    ok(not LS.agrees([0, 2, 4]) and not LS.agrees([0, 1, 2, 3, 4, 5]), f"cards + logos + numbers do not {LS.spread([0, 2, 4])}")

    # 2. the groups
    print("2. _look_groups")
    spec = [("card", 1), ("card", 1), ("card", 2), ("card", 2), ("card", 3), ("card", 3), ("logo", 2)]
    U, F, PR, UE = world(spec)
    LS = RC._LookSpace(U, F, PR, NGF, UE)
    gs = RC._look_groups([(list(range(7)), "label")], LS, U, 3)
    core = [g for g in gs if g["one"] and len(g["js"]) >= 6]
    ok(core and sorted(core[0]["js"]) == [0, 1, 2, 3, 4, 5] and core[0].get("peeled") == 1 and any(g["js"] == [6] for g in gs),
       f"6 cards + 1 logo in 3 videos: peeled to the 6 cards (one graphic), the logo left {[(g['js'], g['one']) for g in gs]}")
    spec = [("card", 1), ("logo", 1), ("number", 1), ("card", 2), ("logo", 2), ("number", 2), ("photo", 3), ("logo", 3), ("number", 3)]
    U, F, PR, UE = world(spec)
    LS = RC._LookSpace(U, F, PR, NGF, UE)
    gs = RC._look_groups([(list(range(9)), "label")], LS, U, 3)
    mixed = [g for g in gs if not g["one"]]
    ok(len(gs) == 1 and mixed and mixed[0]["graphics"] >= 2, f"cards, logos, numbers and a photo in 3 videos: MIXED, never one graphic "
       f"({[(len(g['js']), g['one'], g['graphics']) for g in gs]})")
    spec = [("card", 1), ("card", 2), ("card", 3)] + [("logo", 1), ("number", 2), ("photo", 3), ("logo", 2), ("number", 3), ("photo", 1)]
    U, F, PR, UE = world(spec)
    LS = RC._LookSpace(U, F, PR, NGF, UE)
    core, out = LS.peel(list(range(9)), 3)
    ok(core == [], f"3 cards that agree among 9 shots of other graphics are no core (LOOK_CORE {RC.LOOK_CORE}): {core}")
    spec = [("card", 1), ("card", 2), ("card", 3), ("card", 1), ("card", 2), ("card", 3)]
    U, F, PR, UE = world(spec)
    LS = RC._LookSpace(U, F, PR, NGF, UE)
    gs = RC._look_groups([([0, 1, 2], "look"), ([3, 4, 5], "label")], LS, U, 3)
    ok(len(gs) == 1 and sorted(gs[0]["js"]) == list(range(6)) and gs[0]["one"] and gs[0]["origin"] == "merged",
       "two groups of the same cards (a SigLIP look + a label group) merge into ONE graphic")
    spec = [("photo", 1), ("card", 1), ("photo", 2), ("card", 2), ("photo", 3), ("card", 3)]
    U, F, PR, UE = world(spec, subject=True)
    LS = RC._LookSpace(U, F, PR, NGF, UE)
    gs = RC._look_groups([(list(range(6)), "look")], LS, U, 3)
    ok(LS.two([0, 1, 2, 3]) and not LS.two([1, 3, 5]) and not any(g["one"] and len(_vids(g["js"], U)) >= 3 for g in gs)
       and LS.spread(list(range(6)))[1] <= RC.LOOK_SIG,
       f"one SUBJECT on two layouts (the picture model's look agrees {LS.spread(list(range(6)))}): two looks, never one device "
       f"({[(g['js'], g['one']) for g in gs]})")

    # 3. CHANNEL_STYLE.md's What to build
    print("3. What to build")
    occ = lambda vn: {"occ": [{"w": "w1", "t": 1.0, "src": 1.0, "hold": 2.0, "ge": False}], "frames": 2}
    dev = lambda k, cls, kind, lab, **kw: dict({"k": k, "class": cls, "kind": kind, "label": lab, "n_videos": 3, "occurrences": 6,
                                                "hold_median_s": 2.0, "hold_ge": 0, "where": {"w1": 6}, "videos": {1: occ(1), 2: occ(2), 3: occ(3)},
                                                "labels": [(lab, 6)], "looks": [{"look": 1, "frames": 6, "videos": [1, 2, 3]}],
                                                "same_look_videos": 3}, **kw)
    devices = [dev(1, "style", "text", "text: medium white letters on a dark background (middle centre)", size_pct=5.0, colour="#FFFFFF",
                   look_check={"one": False, "spread": (0.8, 0.45), "graphics": 6}),
               dev(2, "style", "graphic", "quote card", look_check={"one": True, "spread": (0.5, 0.35), "graphics": 1, "origin": "label",
                                                                    "peeled": 4}),
               dev(3, "mixed", "graphic", "logo card", look_check={"one": False, "spread": (0.84, 0.23), "graphics": 12, "origin": "look"}),
               dev(4, "occasional", "graphic", "map", n_videos=2)]
    rhythm = {"median": 1.9, "mean": 2.3, "p10": 0.8, "p90": 4.7, "under2": 0.5, "over8": 0.0, "shots": 400, "unit_median": 1.8,
              "cuts_per_min": 25, "changes_per_min": 26, "cuts": 100, "pops": 5, "detections": 120, "missed": 3}
    out = {"videos": 3, "need": 3, "rhythm": {"combined": rhythm, "videos": {1: {"all": rhythm}}, "by_window": {}},
           "palette": {"videos": {}, "graphics": {}, "card_bg": {}, "accents": [], "shared": []}, "structure": {}, "illustrated": 0.0,
           "drawn": {}, "warnings": [], "frames": 100, "shots": 60, "every_s": 1.5, "graphic_shots": 30, "text_events": 10, "base_layer": {}}
    ch = {"channel": {"name": "Test", "url": "https://www.youtube.com/channel/UCtest", "subs": 1000, "median_views": 10000}, "kind": "long"}
    vids = [{"n": n, "title": f"video {n}", "views": 1000, "x": 2.0, "dur": 600, "date": "2026-11-01", "refs": [{"w": "w1", "a": 0, "b": 75}]}
            for n in (1, 2, 3)]
    md = RC._style_md("zz_look", ch, vids, out, devices, {})
    wb = md.split("## What to build", 1)[1]
    ok("Templates for the STYLE graphics (one graphic in >= 3 videos: dev_2)" in wb and "dev_1" not in wb.split("\n")[2],
       "What to build: a template only for the STYLE graphic dev_2 (the text TYPE dev_1 is no template)")
    ok("MIXED groups - several graphics each" in wb and "dev_3 (12 graphics, research/dev_3.jpg)" in wb and "NEVER one template" in wb,
       "...the MIXED group named with its montage and 'NEVER one template'")
    ok("Text styles (the same letters in several graphics" in wb and "dev_1 (6 graphics)" in wb, "...the text TYPE listed as a text style")
    ok("label-only" not in wb and "occasional dev_4" in wb, "...no label-only line when none is left; occasional dev_4 to check by eye")
    ok("## Mixed groups: SEVERAL graphics in one group" in md and "Looks: MIXED - about 12 different graphics" in md
       and "Look: ONE graphic in 3 videos" in md and "A TYPE, not one graphic" in md, "the device sections say it too")

    # 4. card backgrounds: near-whites are ONE colour (the live test's #FDFDFD / #F5F5F5 / #F1F1F1), cream vs white differ
    print("4. the card background")
    import cv2
    lab = lambda hx: [float(v) for v in RC._labf(cv2.cvtColor(np.array([[[int(hx[i:i + 2], 16) for i in (1, 3, 5)]]], "uint8"),
                                                              cv2.COLOR_RGB2LAB))[0]]
    sp, dif = RC.card_bg_differs([{"lab": lab(h)} for h in ("#FDFDFD", "#F5F5F5", "#F1F1F1")])
    ok(not dif and 0 < sp <= RC.CARD_SAME_DE, f"#FDFDFD / #F5F5F5 / #F1F1F1: ONE colour (spread {sp})")
    sp, dif = RC.card_bg_differs([{"lab": lab(h)} for h in ("#FDFDFD", "#F2E6CF")])
    ok(dif, f"white vs cream paper: they differ (spread {sp})")
    out["palette"]["card_bg"] = {1: {"hex": "#FDFDFD", "name": "white", "shots": 2, "of": 9, "lab": lab("#FDFDFD")},
                                 2: {"hex": "#F1F1F1", "name": "light grey", "shots": 3, "of": 7, "lab": lab("#F1F1F1")}}
    out["palette"]["card_bg_spread"], out["palette"]["card_bg_differs"] = RC.card_bg_differs(list(out["palette"]["card_bg"].values()))
    md = RC._style_md("zz_look", ch, vids, out, devices, {})
    ok("ONE colour in every video" in md and "differs between videos" not in md and "nothing to ask" in md,
       "CHANNEL_STYLE.md: near-white backgrounds are one colour, nothing to ask the member")
finally:
    shutil.rmtree(TMP, ignore_errors=True)
print(f"\n{'ALL OK' if not BAD else 'FAILED: ' + str(len(BAD)) + ' of'} ({N[0]} checks)")
sys.exit(1 if BAD else 0)
