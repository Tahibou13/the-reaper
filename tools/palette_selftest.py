"""The Video Reaper channel analysis' palette picture (studio/reapchannel.py _palette_png). 2 member reports of 2026-11-08: a
3-video channel analysis (an ocean documentary channel, a football channel) stopped at its palette step with "ValueError: x1 must
be greater than or equal to x0" - after its 5-18 minutes of work, before CHANNEL_STYLE.md was written, and again on every rerun.
Each swatch is at least 26 px wide, so a row with a long tail of rare colours (12+ accents, or one colour in over 90 % of a video's
frames) added up past the 1100 px picture: a swatch started past the edge and Pillow refused it (a row just over the edge lost
part of its last colour). Since 2026-11-10 a row too long for one line goes on in a "(continued)" line under it, every swatch
whole. Pure Python + Pillow, every picture in a temp folder: no analysis, no video, no network.

  .venv\\Scripts\\python.exe tools\\palette_selftest.py      -> "ALL OK (N checks)" or the failed checks (exit 1)

What it checks:
1. the rows that crashed (an ocean documentary's accents, a football channel's 95 % pitch-green footage and its 20 accents, a real
   style's accents with one more, 43 shared colours, 200 colours) and the rows that were cut at the edge (a real style's 12
   accents, 1108 px for 1080 px of room; a real graphics row, 1090 px): drawn without an error, every swatch once and in its
   order, whole (its share's width, at least 26 px) and inside the picture, a line filled before the next one starts, the
   overflow on "(continued)" lines and the picture as tall as its lines;
2. a palette whose rows fit comes out pixel for pixel as before (the drawing before the fix is kept below as the reference);
3. 150 random palettes (0-200 swatches a row: equal, dominant, zero, k-means-like shares, shot counts): the same as 1.
"""
import functools, os, random, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from PIL import Image, ImageChops, ImageDraw                    # noqa: E402
from studio import reapchannel as RC                            # noqa: E402

W, ROOM = 1100, 1080                                            # the picture's width; the swatches go in x 10 .. 1090
TMP = tempfile.mkdtemp(prefix="palette_selftest_")
N, BAD = [0], []


def ok(cond, what):
    N[0] += 1
    print(("ok   " if cond else "FAIL ") + what)
    if not cond:
        BAD.append(what)


RECTS, TEXTS = [], []                                           # the draw calls of the picture being made
_rect, _text = ImageDraw.ImageDraw.rectangle, ImageDraw.ImageDraw.text


def _spy_rect(self, xy, *a, **k):
    RECTS.append((tuple(xy), k.get("fill")))
    return _rect(self, xy, *a, **k)


def _spy_text(self, xy, text, *a, **k):
    TEXTS.append((tuple(xy), text))
    return _text(self, xy, text, *a, **k)


ImageDraw.ImageDraw.rectangle, ImageDraw.ImageDraw.text = _spy_rect, _spy_text


def hexes(n, seed):
    r = random.Random(seed)
    return ["#%06X" % r.randrange(1 << 24) for _ in range(n)]


def draw(rows, name):
    """the palette picture of these rows -> (its size, None), or (None, the error it raised)"""
    del RECTS[:], TEXTS[:]
    p = os.path.join(TMP, name + ".png")
    try:
        RC._palette_png(p, rows)
    except Exception as e:
        return None, f"{type(e).__name__}: {e}"
    with Image.open(p) as im:
        return im.size, None


def problems(rows, size):
    """what is wrong with the picture just drawn (its draw calls in RECTS / TEXTS) -> ([problems], its number of lines)"""
    want = [hx for _, sw in rows for hx, _ in sw]
    if [f for _, f in RECTS] != want:
        return [f"{len(RECTS)} swatches drawn for {len(want)}, or not in their order"], 0
    hexs = {(xy, t) for xy, t in TEXTS if xy[0] != 10}           # a swatch's hex sits at (x + 4, y + 26), a line's label at (10, y)
    bad, labels, k, i = [], [], -1, 0
    for lab, sw in rows:
        k += 1
        labels.append(lab[:110])
        tot, prev = sum(s for _, s in sw) or 1, None
        for j, (hx, s) in enumerate(sw, 1):
            (x0, y0, x1, y1), _ = RECTS[i]
            i += 1
            w, where = max(26, int(ROOM * s / tot)), f"{lab[:24]!r} {hx} (swatch {j} of its row)"
            if prev and y0 != prev[1]:                          # it goes on in a new line
                k += 1
                labels.append("(continued)")
                if prev[2] + w <= W - 10:
                    bad.append(f"{where} went on a new line though it fitted on the line before")
            if x1 - x0 != w:
                bad.append(f"{where} is drawn {x1 - x0} px wide, its share is {w} px")
            if not 10 <= x0 <= x1 <= W - 10:
                bad.append(f"{where} is drawn at x {x0}..{x1}, outside 10..{W - 10}")
            if (y0, y1) != (32 + 80 * k, 78 + 80 * k):
                bad.append(f"{where} is drawn at y {y0}..{y1}, its line's band is {32 + 80 * k}..{78 + 80 * k}")
            if x0 != (prev[2] if prev and y0 == prev[1] else 10):
                bad.append(f"{where} starts at x {x0}, not where its line goes on")
            if ((x0 + 4, y0 + 4), hx) not in hexs:
                bad.append(f"{where}: its hex is not written on it")
            prev = (x0, y0, x1)
    got = [(xy[1], t) for xy, t in TEXTS if xy[0] == 10]
    if len(got) != len(labels) or any((t.strip() if want_t == "(continued)" else t) != want_t for (_, t), want_t in zip(got, labels)):
        bad.append(f"line labels {[t for _, t in got]} - want {labels}")
    if [y for y, _ in got] != [10 + 80 * j for j in range(len(got))]:
        bad.append(f"line labels at y {[y for y, _ in got]}, want one every 80 px from y 10")
    if tuple(size) != (W, 20 + 80 * (k + 1)):
        bad.append(f"the picture is {size[0]}x{size[1]}, want {W}x{20 + 80 * (k + 1)} for its {k + 1} lines")
    return bad, k + 1


def check(name, rows, want_lines):
    size, err = draw(rows, "case")
    ok(err is None, f"{name}: drawn without an error" + (f" - {err}" if err else ""))
    if err is None:
        bad, lines = problems(rows, size)
        ok(not bad and lines == want_lines, f"{name}: every swatch whole and inside the picture, lines: {lines} (want {want_lines})"
           + (" - " + "; ".join(bad[:3]) if bad else ""))


def _before(out, rows):
    """the drawing before 2026-11-10, kept as the reference for palettes whose rows fit (a row that did not crashed it or was cut)"""
    rh = 54
    im = Image.new("RGB", (W, 20 + len(rows) * (rh + 26)), (16, 18, 24)); dr = ImageDraw.Draw(im)
    y = 10
    for lab, sw in rows:
        dr.text((10, y), lab[:110], fill=(230, 232, 240), font=RC._font(16))
        x, tot = 10, sum(s for _, s in sw) or 1
        for hx, s in sw:
            w = max(26, int((W - 20) * s / tot))
            dr.rectangle([x, y + 22, min(W - 10, x + w), y + 22 + rh - 8], fill=hx)
            dr.text((x + 4, y + 26), hx, fill=(0, 0, 0) if sum(int(hx[i:i + 2], 16) for i in (1, 3, 5)) > 380 else (255, 255, 255), font=RC._font(13))
            x += w
        y += rh + 26
    im.save(out)


def fits(rows):
    """every row fits in one line by the old rule (its widths add up to 1080 px or less)"""
    return all(sum(max(26, int(ROOM * s / (sum(v for _, v in sw) or 1))) for _, s in sw) <= ROOM for _, sw in rows)


def same_as_before(rows):
    a, b = os.path.join(TMP, "before.png"), os.path.join(TMP, "now.png")
    _before(a, rows)
    try:
        RC._palette_png(b, rows)
    except Exception:
        return False
    with Image.open(a) as ia, Image.open(b) as ib:
        return ia.size == ib.size and ImageChops.difference(ia.convert("RGB"), ib.convert("RGB")).getbbox() is None


ACC = "accents (once per shot, in enough videos): "
SHARED = "colours shared by the videos (same colour, >= 5 % of a video's frames)"
OCEAN = [("v1 footage: Antarctica", [("#0B1E3A", .41), ("#1E5AA8", .22), ("#DDE6F0", .14), ("#14324F", .11), ("#5A7FA6", .08),
                                      ("#2A2A2A", .04)]),
         (ACC + "blue fill accent, teal fill accent, yellow text accent, red text accent, orange fill accent",
          [("#1E5AA8", 180), ("#2BB3C0", 95), ("#F2C230", 22), ("#E04848", 9), ("#F08A24", 7), ("#9BC53D", 5), ("#3FA34D", 5),
           ("#7B4FD0", 4), ("#C04FA0", 4), ("#E0407A", 3), ("#F2D060", 3), ("#36C2CF", 3)])]
PITCH = [("v1 footage: Le match", [("#2E7D32", .95), ("#1B5E20", .01), ("#E8F5E9", .01), ("#212121", .01), ("#C62828", .01),
                                   ("#1565C0", .01)])]
FOOT_ACC = [(ACC + "red text accent, blue text accent, ...", [("#E04848", 60), ("#1E5AA8", 40)]
             + list(zip(hexes(18, 2), [2 + j % 3 for j in range(18)])))]
REAL = [("v1 footage: The last flight", list(zip(hexes(6, 4), [.212, .193, .178, .174, .142, .102]))),
        ("v1 graphics (88 shots)", list(zip(hexes(6, 5), [.329, .167, .167, .164, .127, .046]))),
        ("card / page background per video", [("#F4F1EA", 1)]),
        (ACC + "violet text accent, red text accent, yellow text accent, ...",
         list(zip(hexes(12, 3), [11, 11, 5, 3, 3, 53, 41, 39, 32, 31, 20, 18])))]
REAL_PLUS = REAL[:3] + [(REAL[3][0], REAL[3][1] + [("#E05030", 3)])]

print("1. the rows that crashed or were cut at the edge")
check("an ocean documentary channel's accents (report 1: blue / teal in most shots + 10 rarer accents)", OCEAN, 3)
check("a football channel's footage (report 2): pitch green in 95 % of the frames", PITCH, 2)
check("a football channel's 20 accents: 2 big ones + a tail of 2-4 shots", FOOT_ACC, 2)
check("a real style's 12 accents + one more of 3 shots (one more video's accent)", REAL_PLUS, 5)
check("43 colours shared by the videos", [(SHARED, list(zip(hexes(43, 7), [2] * 43)))], 2)
check("200 colours in one row", [(SHARED, list(zip(hexes(200, 8), [1] * 200)))], 5)
check("a real style's 12 accents, 1108 px for 1080 px of room (its last one was cut at the edge)", REAL, 5)
check("a real graphics row, 1090 px (its last colour was cut by 10 px)",
      [("v1 graphics (40 shots)", list(zip(hexes(6, 6), [.287, .261, .205, .122, .113, .012])))], 2)

print("2. a palette whose rows fit: pixel for pixel as before")
ONE = [("v1 footage: How it works", list(zip(hexes(6, 9), [.521, .165, .143, .089, .052, .03]))),
       ("v1 graphics (31 shots)", list(zip(hexes(6, 10), [.339, .2, .165, .158, .076, .062]))),
       ("card / page background per video", [("#FAFAF7", 1)]),
       (ACC + "red fill accent, orange fill accent", [("#D83A2E", 7), ("#F08A24", 3)])]
THREE = [(f"v{v} {kind}", list(zip(hexes(6, 20 + j), sh))) for j, (v, kind, sh) in enumerate([
    (1, "footage: Part one", [.217, .187, .185, .147, .137, .127]), (2, "footage: Part two", [.266, .23, .168, .151, .095, .09]),
    (2, "graphics (52 shots)", [.47, .157, .135, .104, .074, .06]), (3, "footage: Part three", [.216, .201, .165, .148, .144, .128]),
    (3, "graphics (47 shots)", [.607, .131, .08, .076, .059, .047])])]
THREE += [("card / page background per video", [("#F7F4EE", 1), ("#F2F2F2", 1), ("#FBF8F1", 1)]),
          (ACC + "red text accent, yellow text accent, ...", list(zip(hexes(6, 30), [26, 7, 42, 29, 12, 8]))),
          (SHARED, list(zip(hexes(11, 31), [3, 2, 2, 2, 2, 3, 2, 2, 2, 2, 2])))]
EDGE = [(ACC.strip(), []), ("zero shares", [(h, 0) for h in hexes(3, 40)]), ("one colour", [("#F9F9F9", 1)]),
        ("41 equal colours (1066 px)", list(zip(hexes(41, 41), [1] * 41))),
        ("card / page background per video (30 videos: 1080 px)", list(zip(hexes(30, 42), [1] * 30)))]
for name, rows in (("a 1-video channel (footage, graphics, card, 2 accents)", ONE),
                   ("a 3-video documentary (8 rows, its 11 shared colours 1080 px exactly)", THREE),
                   ("edge rows: no swatch, zero shares, one colour, 41 equal colours, 30 card backgrounds", EDGE)):
    ok(fits(rows) and same_as_before(rows), f"{name}: pixel for pixel as before")
_font = RC._font
RC._font = functools.lru_cache(maxsize=None)(_font)            # from here one font object a size: the same picture, ~10x faster
rnd = random.Random(1110)
fit_rows = []
while len(fit_rows) < 40:
    rows = [(f"row {r}", [("#%06X" % rnd.randrange(1 << 24), round(rnd.random(), 3)) for _ in range(rnd.randint(1, 9))])
            for r in range(rnd.randint(1, 8))]
    if fits(rows):
        fit_rows.append(rows)
differ = sum(not same_as_before(rows) for rows in fit_rows)
ok(differ == 0, f"40 random palettes whose rows fit: pixel for pixel as before ({differ} differ)")

print("3. random palettes")
rnd, T = random.Random(20261110), 150
errs, wrong, first_err, first_bad = 0, 0, "", ""
for t in range(T):
    rows = []
    for r in range(rnd.randint(1, 6)):
        n = rnd.choice([0, 1, 2, 6, 6, 12, 20, rnd.randint(0, 60), rnd.randint(0, 200)])
        mode = rnd.choice(("equal", "geo", "dominant", "zeros", "counts", "kmeans"))
        if mode == "equal":
            sh = [1] * n
        elif mode == "geo":
            sh = [0.6 ** j for j in range(n)]
        elif mode == "dominant":
            sh = ([0.85 + rnd.random() * 0.15] if n else []) + [rnd.random() * 0.02 for _ in range(n - 1)]
        elif mode == "zeros":
            sh = [0] * n
        elif mode == "counts":
            sh = [rnd.choice((2, 2, 3, 3, 4, 5, 7, 9, 22, 60, 95, 180)) for _ in range(n)]
        else:
            raw = [rnd.random() ** 3 for _ in range(n)]
            sh = sorted((round(v / (sum(raw) or 1), 3) for v in raw), reverse=True)
        rows.append((f"row {r} {mode}", [("#%06X" % rnd.randrange(1 << 24), s) for s in sh]))
    size, err = draw(rows, "stress")
    if err:
        errs += 1
        first_err = first_err or f"palette {t}: {err}"
        continue
    bad, _ = problems(rows, size)
    if bad:
        wrong += 1
        first_bad = first_bad or f"palette {t}: {bad[0]}"
RC._font = _font
ok(errs == 0, f"{T} random palettes drawn without an error ({errs} raised{' - ' + first_err if errs else ''})")
ok(wrong == 0, f"...every swatch whole and inside the picture, its lines filled, labelled and as tall as needed ({wrong} wrong"
   f"{' - ' + first_bad if wrong else ''})")

shutil.rmtree(TMP, ignore_errors=True)
print(f"\n{'ALL OK' if not BAD else f'{len(BAD)} FAILED'} ({N[0]} checks)")
sys.exit(1 if BAD else 0)
