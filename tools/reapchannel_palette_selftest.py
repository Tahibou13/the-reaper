"""Video Reaper channel analysis: its palette picture and the END of the analysis (studio/reapchannel.py). Member report 2026-11-11:
a 5-video channel analysis (python -m studio.reapchannel analyze <id>) stopped at its very end with "ValueError: x1 must be greater
than or equal to x0" in _palette_png - every swatch is at least 26 px wide, so a row with many small shares ran past the 1100 px
picture and Pillow refused the swatch that started past its edge: palette.png and CHANNEL_STYLE.md were never written and the reap
could not go on. The member ran the code from before 2026-11-10 (since then a row too long for one line goes on in a "(continued)"
line: tools/palette_selftest.py checks that layout). Since 2026-11-11 a picture that cannot be drawn - palette.png or a device
montage dev_<k>.jpg, whatever the error (a drawing bug, a full disk, a locked file) - never stops the analysis: CHANNEL_STYLE.md is
written and says which picture is missing and why, the analysis log says so, and an earlier run's palette.png is not left behind.

  .venv\\Scripts\\python.exe tools\\reapchannel_palette_selftest.py      -> "ALL OK (N checks)" or the failed checks (exit 1)
  .venv\\Scripts\\python.exe tools\\reapchannel_palette_selftest.py --module <a copy of reapchannel.py>   the same checks on that
        copy (the code of 2026-11-10 fails the 3 failing pictures of 3.; the member's code from before it fails 1., 2. and all of 3. -
        even the plain analysis of the tiny channel: its graphics rows, the page colour in 87 % of the card pixels, start a
        swatch at x 1097 of the 1100 px picture)

What it checks:
1. the report's palette (a 5-video ice hockey channel: 6 colours of footage + 6 of graphics a video, 5 card backgrounds, 20 accents -
   two big ones and a tail of 3-shot ones -, 7 shared colours): the member's drawing (kept below) raises the member's error on it,
   _palette_png draws it - every colour once, in its order, at least 26 px wide, inside the picture;
2. 60 random 5-video palettes (k-means-like and dominant shares, up to 20 accents, up to 30 shared colours): the same;
3. the end of a REAL analysis: analyze() on a 2-video channel made by ffmpeg in a temp folder (SigLIP off: graphics by flat colour +
   edges): every picture drawn (palette.png, dev_1.jpg; CHANNEL_STYLE.md points at them); then the member's drawing as the
   analysis' palette drawing (Pillow raises the member's error inside the analysis), palette.png that cannot be written (a folder in
   its place) and the device montage failing (a full disk): each time analyze() finishes, CHANNEL_STYLE.md and channel_style.json
   are written by that run, the log line names the picture and says CHANNEL_STYLE.md is written without it, CHANNEL_STYLE.md says
   which picture is missing and why (the colours / times still listed), and an earlier run's palette.png is gone.
No network, no download, no SigLIP: every file lives in a temp folder (user_styles points there), nothing is written into the repo.
"""
import contextlib, functools, io, json, os, random, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ["YTA_NO_GATE"] = "1"                                 # SigLIP off: no 800 MB model, graphics by flat colour + edges
import studio                                                   # noqa: E402,F401  (the licence check)
if "--module" in sys.argv:                                      # a copy of reapchannel.py (the code before this fix fails)
    import importlib.util
    SRC = os.path.abspath(sys.argv[sys.argv.index("--module") + 1])
    _sp = importlib.util.spec_from_file_location("studio.reapchannel", SRC)
    RC = importlib.util.module_from_spec(_sp); sys.modules["studio.reapchannel"] = RC; _sp.loader.exec_module(RC)
    RC.FONT = os.path.join(ROOT, "library", "fonts", "Inter.ttf")   # (a copy outside the repo looks for the font next to itself)
else:
    from studio import reapchannel as RC                        # noqa: E402
    SRC = RC.__file__
import cv2                                                      # noqa: E402
import numpy as np                                              # noqa: E402
from PIL import Image, ImageDraw                                # noqa: E402

TMP = tempfile.mkdtemp(prefix="reapchannel_palette_selftest_")
RC.U.DIR = os.path.join(TMP, "user_styles")                     # every channel of this test lives in the temp folder
MEMBER_ERR = "x1 must be greater than or equal to x0"
N, BAD = [0], []
print(f"module under test: {SRC}")


def ok(cond, what):
    N[0] += 1
    print(("ok   " if cond else "FAIL ") + what)
    if not cond:
        BAD.append(what)


def _member_drawing(out, rows):
    """the palette drawing of the member's version (before 2026-11-10): every swatch at least 26 px, its right side clamped at the
    picture's edge - a swatch that STARTS past the edge makes Pillow raise (the hex labels are left out: they never raised)"""
    W, rh = 1100, 54
    im = Image.new("RGB", (W, 20 + len(rows) * (rh + 26)), (16, 18, 24)); dr = ImageDraw.Draw(im)
    y = 10
    for lab, sw in rows:
        x, tot = 10, sum(s for _, s in sw) or 1
        for hx, s in sw:
            w = max(26, int((W - 20) * s / tot))
            dr.rectangle([x, y + 22, min(W - 10, x + w), y + 22 + rh - 8], fill=hx)
            x += w
        y += rh + 26
    im.save(out)


# ---- 1. + 2. the palette picture
RECTS = []
_rect = ImageDraw.ImageDraw.rectangle


def _spy(self, xy, *a, **k):
    RECTS.append((tuple(xy), k.get("fill")))
    return _rect(self, xy, *a, **k)


def palette(rows, name):
    """rows through _palette_png -> (None, the picture's size, its swatches [(x0, y0, x1, y1, hex)]) or (the error, None, None)"""
    del RECTS[:]
    p = os.path.join(TMP, name + ".png")
    ImageDraw.ImageDraw.rectangle = _spy
    try:
        RC._palette_png(p, rows)
    except Exception as e:
        return f"{type(e).__name__}: {e}", None, None
    finally:
        ImageDraw.ImageDraw.rectangle = _rect
    with Image.open(p) as im:
        return None, im.size, [(*xy, f) for xy, f in RECTS]


def problems(rows, size, rects):
    """every colour once, in its order, at least 26 px wide (it can be seen), inside the picture -> [what is wrong]"""
    want = [hx for _, sw in rows for hx, _ in sw]
    if [r[4] for r in rects] != want:
        return [f"{len(rects)} swatches drawn for {len(want)} colours, or not in their order"]
    bad = []
    for x0, y0, x1, y1, hx in rects:
        if x1 - x0 < 26:
            bad.append(f"{hx} is {x1 - x0} px wide: its colour cannot be seen")
        if not (10 <= x0 and x1 <= size[0] - 10 and 0 <= y0 and y1 <= size[1]):
            bad.append(f"{hx} drawn at x {x0}..{x1}, y {y0}..{y1}: outside the {size[0]}x{size[1]} picture")
    return bad


ACC = "accents (once per shot, in enough videos): red text accent, blue text accent, yellow fill accent, green fill accent, ..."
SHARED = "colours shared by the videos (same colour, >= 5 % of a video's frames)"
TEAM = ["#C8102E", "#041E42", "#FFB81C", "#00843D", "#6F263D", "#F47A38", "#8E9090", "#B9975B", "#003087", "#FC4C02",
        "#A2AAAD", "#E31837", "#5E3A87", "#00205B", "#97D700", "#D50032", "#00A3E0", "#FFC72C", "#4E2A84", "#E4002B"]
REPORT = []
for v in range(1, 6):
    REPORT += [(f"v{v} footage: The underdog season, part {v}", [("#E9EEF2", .46), ("#C9D3DC", .21), ("#1C2733", .12), ("#7D8A96", .09),
                                                                 ("#B0303A", .07), ("#2B4C7E", .05)]),
               (f"v{v} graphics ({30 + v} shots)", [("#0E1116", .52), ("#F2F2F2", .2), ("#C8102E", .12), ("#041E42", .08),
                                                    ("#FFB81C", .05), ("#6F263D", .03)])]
REPORT += [("card / page background per video", [("#F4F4F4", 1), ("#F0F0EE", 1), ("#FAFAFA", 1), ("#F2F4F7", 1), ("#EEEEEE", 1)]),
           (ACC, list(zip(TEAM, [180, 95, 60, 40, 22, 9, 7, 5, 5, 4, 4, 3, 3, 3, 3, 3, 3, 3, 3, 3]))),
           (SHARED, [("#E9EEF2", 5), ("#0E1116", 5), ("#C9D3DC", 4), ("#1C2733", 4), ("#F2F2F2", 3), ("#C8102E", 3), ("#7D8A96", 3)])]

print("1. the report's palette (a 5-video channel)")
try:
    _member_drawing(os.path.join(TMP, "member.png"), REPORT); old = None
except ValueError as e:
    old = str(e)
ok(old == MEMBER_ERR, f"the member's drawing raises the member's error on it: the rows reproduce the report ({old or 'no error'})")
err, size, rects = palette(REPORT, "report")
ok(err is None, "_palette_png draws it" + (f" - {err}" if err else ""))
if err is None:
    bad = problems(REPORT, size, rects)
    ok(not bad, f"every one of its {len(rects)} colours once, in its order, at least 26 px wide, inside the {size[0]}x{size[1]} picture"
       + (" - " + "; ".join(bad[:3]) if bad else ""))

print("2. random 5-video palettes")
_font = RC._font
RC._font = functools.lru_cache(maxsize=None)(_font)            # one font object a size: the same pictures, much faster
rnd = random.Random(20261111)


def _hx():
    return "#%06X" % rnd.randrange(1 << 24)


def _shares(n):
    if rnd.random() < 0.25:                                     # one colour in nearly every frame (a pitch, the ice, a page)
        rest = [rnd.random() for _ in range(n - 1)]
        return [round(0.9 + rnd.random() * 0.09, 3)] + sorted((round(0.08 * v / (sum(rest) or 1), 3) for v in rest), reverse=True)
    raw = [rnd.random() ** 2.5 for _ in range(n)]
    return sorted((round(v / (sum(raw) or 1), 3) for v in raw), reverse=True)


T, errs, wrong, crashed_before, first = 60, 0, 0, 0, ""
for t in range(T):
    rows = []
    for v in range(1, 6):
        rows.append((f"v{v} footage: video {v}", [(_hx(), s) for s in _shares(6)]))
        if rnd.random() < 0.8:
            rows.append((f"v{v} graphics ({rnd.randint(2, 90)} shots)", [(_hx(), s) for s in _shares(6)]))
    rows.append(("card / page background per video", [(_hx(), 1) for _ in range(rnd.randint(1, 5))]))
    acc = sorted((rnd.choice((3, 3, 3, 3, 4, 4, 5, 7, 9, 22, 40, 60, 95, 180)) for _ in range(rnd.randint(0, 20))), reverse=True)
    if acc:
        rows.append((ACC, [(_hx(), s) for s in acc]))
    sh = rnd.randint(0, 30)
    if sh:
        rows.append((SHARED, [(_hx(), rnd.randint(3, 5)) for _ in range(sh)]))
    try:
        _member_drawing(os.path.join(TMP, "member.png"), rows)
    except ValueError:
        crashed_before += 1
    err, size, rects = palette(rows, "random")
    if err:
        errs += 1; first = first or f"palette {t}: {err}"
        continue
    bad = problems(rows, size, rects)
    if bad:
        wrong += 1; first = first or f"palette {t}: {bad[0]}"
RC._font = _font
ok(errs == 0 and wrong == 0, f"{T} palettes drawn, every colour once, in its order, at least 26 px wide, inside the picture ({errs} raised, "
   f"{wrong} wrong{' - ' + first if first else ''}; the member's drawing raised on {crashed_before} of them)")

# ---- 3. the end of a real analysis
SID, W0, H0, FPS = "zz_palette_selftest", 640, 360, 10
STALE = b"an earlier run's palette.png"


def _frames(kind, n, seed):
    """'footage' = a moving colour field with grain (a photo-like frame); 'card' = a cream page, 3 lines of black letters, a red bar"""
    r = np.random.default_rng(seed)
    if kind == "footage":
        field = cv2.resize(r.integers(30, 226, (9, 16, 3)).astype("uint8"), (W0 + 4 * n, H0), interpolation=cv2.INTER_CUBIC)
        for i in range(n):
            yield np.clip(field[:, 4 * i:4 * i + W0].astype(int) + r.integers(-18, 19, (H0, W0, 3)), 0, 255).astype("uint8")
        return
    f = np.full((H0, W0, 3), (244, 241, 234), "uint8")
    for line in range(3):
        x = 48
        while x < 430:
            f[52 + line * 22:66 + line * 22, x:x + 7] = (22, 22, 26); x += 11 + (r.integers(0, 3) == 0) * 8
    f[236:262, 48:208] = (205, 32, 44)
    for _ in range(n):
        yield f


def _video(path, segs, seed):
    p = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W0}x{H0}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for j, (kind, secs) in enumerate(segs):
        for fr in _frames(kind, int(secs * FPS), seed * 10 + j):
            p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()


def _dump(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f)


home = RC._home(SID); res = RC._home(SID, "research"); os.makedirs(os.path.join(home, "refs"))
picks = []
for n in (1, 2):
    segs = [("footage", 5), ("card", 4), ("footage", 5), ("card", 4), ("footage", 4)]
    _video(os.path.join(home, "refs", f"v{n}_w1.mp4"), segs, n)
    d = sum(s for _, s in segs)
    picks.append({"n": n, "id": f"selftest{n}", "title": f"Synthetic video {n}", "url": f"https://www.youtube.com/watch?v=selftest{n}",
                  "views": 1000 * n, "x": 2.0, "dur": d, "date": "2026-11-01",
                  "refs": [{"file": f"refs/v{n}_w1.mp4", "w": "w1", "a": 0, "b": d, "dur": d}]})
_dump(os.path.join(home, "channel.json"), {"id": SID, "kind": "long", "picks": picks, "channel": {
    "name": "Synthetic", "url": "https://www.youtube.com/@synthetic", "subs": 1000, "median_views": 500}})
_dump(os.path.join(home, "request.json"), {"id": SID, "status": "running", "pct": 0})
MD, JS, PNG, DEV1 = (os.path.join(res, f) for f in ("CHANNEL_STYLE.md", "channel_style.json", "palette.png", "dev_1.jpg"))
os.makedirs(os.path.join(TMP, "a_folder"))
try:                                                            # what writing a picture onto a folder raises here (Windows: 13, a Mac: 21)
    open(os.path.join(TMP, "a_folder"), "w+b").close(); FOLDER_WHY = "(no error)"
except OSError as e:
    FOLDER_WHY = f"{type(e).__name__}: [Errno {e.errno}]"


def analysis(mode):
    """analyze() of the synthetic channel with one picture failing -> (its error or None, its log, CHANNEL_STYLE.md or None,
    channel_style.json or None): CHANNEL_STYLE.md / channel_style.json are only returned when THIS run wrote them"""
    os.makedirs(res, exist_ok=True)
    for f in (MD, JS):
        if os.path.exists(f):
            os.remove(f)
    if os.path.isdir(PNG):
        os.rmdir(PNG)
    with open(PNG, "wb") as f:                                  # an earlier run's palette.png
        f.write(STALE)
    pal, mont = RC._palette_png, RC._montage
    if mode == "member":                                        # the member's drawing as the analysis' palette drawing, given the
        RC._palette_png = lambda out, rows: _member_drawing(out, rows + REPORT)   # report's rows too: Pillow raises inside analyze()
    elif mode == "folder":                                      # palette.png cannot be written (a folder in its place)
        os.remove(PNG); os.makedirs(PNG)
    elif mode == "montage":                                     # the device montage cannot be written (a full disk)
        def full_disk(rows, out, *a, **k):
            if os.path.basename(out) == "dev_1.jpg":
                raise OSError(28, "No space left on device")
            return mont(rows, out, *a, **k)
        RC._montage = full_disk
    buf, err = io.StringIO(), None
    try:
        with contextlib.redirect_stdout(buf):
            RC.analyze(SID, force=True)
    except BaseException as e:                                  # (SystemExit too: the test reports it and goes on)
        err = f"{type(e).__name__}: {e}"
    finally:
        RC._palette_png, RC._montage = pal, mont
    md = open(MD, encoding="utf-8").read() if os.path.exists(MD) else None
    js = json.load(open(JS, encoding="utf-8")) if os.path.exists(JS) else None
    return err, buf.getvalue(), md, js


def png_drawn():
    try:
        with Image.open(PNG) as im:
            return im.size[0] == 1100
    except Exception:
        return False


print("3. the end of a real analysis (a 2-video channel made by ffmpeg)")
t0 = time.time()
err, log, md, js = analysis("normal")
ok(err is None and md is not None and js is not None, "every picture drawn: analyze() finishes, CHANNEL_STYLE.md + channel_style.json written"
   + (f" - {err}" if err else ""))
devs = [d for d in (js or {}).get("devices") or [] if d.get("k")]
ok(bool(devs) and os.path.exists(DEV1) and png_drawn(), f"palette.png drawn over the earlier run's file, dev_1.jpg drawn ({len(devs)} device(s))")
ok(md is not None and "See `palette.png`" in md and "Montage: `research/dev_1.jpg`" in md and "could not be drawn" not in md + log
   and "+ palette.png +" in log and "NOT drawn" not in log, "CHANNEL_STYLE.md and the log point at palette.png and dev_1.jpg, nothing 'not drawn'")
ok(js is not None and "not_drawn" not in js["palette"] and not any("not_drawn" in d for d in devs), "channel_style.json: nothing 'not drawn'")
for mode, what, why in (("member", "the member's drawing raises inside the analysis", f"ValueError: {MEMBER_ERR}"),
                        ("folder", "palette.png cannot be written (a folder in its place)", FOLDER_WHY),
                        ("montage", "the device montage dev_1.jpg cannot be written (a full disk)", "OSError: [Errno 28] No space left on device")):
    pic = "dev_1.jpg" if mode == "montage" else "palette.png"
    err, log, md, js = analysis(mode)
    ok(err is None and md is not None and js is not None, f"{what}: analyze() finishes, CHANNEL_STYLE.md + channel_style.json written by this run"
       + (f" - it raised {err}" if err else ""))
    line = next((l for l in log.splitlines() if l.startswith(f"[analyze] {pic} could not be drawn")), "")
    ok(why in line and "the analysis goes on: CHANNEL_STYLE.md is written without it" in line and f"NOT drawn: {pic}" in log,
       f"{what}: its log line says so" + (f" - {line.strip()[:160]!r}" if line else " - no such line"))
    if mode == "montage":
        sect = (md or "").split("### dev_1:")[-1].split("###")[0]
        ok(md is not None and f"Montage: `research/dev_1.jpg` could not be drawn ({why}" in sect and "- strip: `python -m studio.reapchannel seq" in sect
           and not os.path.exists(DEV1), f"{what}: CHANNEL_STYLE.md says dev_1.jpg is missing and why, its times + strip command still there")
        ok(png_drawn() and md is not None and "See `palette.png`" in md and "+ palette.png +" in log,
           f"{what}: palette.png still drawn, CHANNEL_STYLE.md and the log point at it")
        ok(js is not None and any(why in (d.get("not_drawn") or "") for d in js.get("devices") or []), f"{what}: channel_style.json says which device's montage")
    else:
        ok(md is not None and f"`palette.png` could not be drawn this time ({why}" in md and "See `palette.png`" not in md
           and "\n- v1 footage: #" in md and "\n- v2 graphics: #" in md,
           f"{what}: CHANNEL_STYLE.md says palette.png is missing and why, every video's colours still listed")
        ok(js is not None and why in (js["palette"].get("not_drawn") or "") and "+ palette.png +" not in log,
           f"{what}: channel_style.json says so, the LOOK line leaves palette.png out")
        ok(os.path.isdir(PNG) if mode == "folder" else not os.path.exists(PNG),
           f"{what}: the earlier run's palette.png is not left behind as this run's" if mode == "member" else f"{what}: the folder is left alone")
print(f"   (4 analyses, {time.time() - t0:.0f} s)")

shutil.rmtree(TMP, ignore_errors=True)
print(f"\n{'ALL OK' if not BAD else f'{len(BAD)} FAILED'} ({N[0]} checks)")
sys.exit(1 if BAD else 0)
