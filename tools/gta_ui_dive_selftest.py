"""GTA UI device gta_ui_dive (handoffs/2026-11-22-gta-components.md item 7 on the owner's PC; studio/gtaui/dive.py) - the globe dive
down to Vice City. No network: the levels are made small, in a scratch cache, from our Blue Marble and a stand-in NASA GIBS answer.
  1. registered: a plain function on studio.motion that studio/motion_gtaui.py loaded by itself, the spec's params, the header line
     (its source path); no hold, not hand-plan only; its CSS once in the shared sheet (host accent);
  2. the projection + our Leonida map: fwd / inv round trip, the place at the plane's origin, gh_map's Vice City pin = the real
     Miami the dive lands on, map mode's last view puts our Leonida map's box where gh_map draws it;
  3. the levels: made once and cached (a second call makes nothing and asks GIBS nothing), nested on one plane, each one's edge =
     the level under it (no seam), WELD asked with the right layer / year / box order and used where it answers (land, shallow
     water - never its no-data), GIBS down = our Blue Marble alone (said, not asked again), fetch=False never asks; Pillow's
     decompression-bomb limit lifted for the Blue Marble's own open only (put back after: 2026-11-23 review);
  4. the camera: from the whole globe to the city view ON the landing, the zoom never backs up, the globe upright by then, the baked
     tweens within TOL px of the exact camera on every frame (fewer tweens than frames), map mode's place stays put after landing,
     a level hidden only once the one above covers the page;
  5. its planner line: once in each of the 8 GTA planners, str.format() surviving, on the cut, once a video; plan_gemini keeps a
     planned one (its on_cut too) and drops a copied "<placeholder>";
  6. bad / missing values never crash (a shot too short, an unknown place, junk numbers, levels that cannot be made: nothing drawn
     and it says why - what it drew rolled back), the hand-off only with footage and room for it, a name too long left out, an
     accented and an Arabic label; every timeline parses (node) with no NaN, studio.fastx._tl_calls reads every tween (none made at
     runtime), named eases only, nothing emitted holds http / three / Math.random / Date / document.fonts / getBoundingClientRect,
     every id and selector scoped by its element id;
  7. real pages (hf_build, ffmpeg test clips, a words.json): Game Hype in English - on the cut, the pin ON "Vice", the hand-off to
     the shot's own clip, the game tag only from the hand-off, our sheet once in the host accent; Neon Atlas in French, map mode -
     our Leonida map, the chip in French, no hand-off, no game tag on the card; Sunset Syllabus in Arabic - right to left;
  8. 9:16: none (the dive is 16:9 only); none of their media/ files is in the repo (nor in the levels' cache); its demo turn.
The scratch projects projects/_gtaui_dv_test_* are removed at the end.
   python tools/gta_ui_dive_selftest.py"""
import contextlib, hashlib, inspect, io, json, math, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


from studio import motion as M, motion_gtaui as GU, styles as S, plan_gemini as PG, gtaui as U, gtakit as K   # noqa: E402
from studio import fastx as FX, photodl                                                                         # noqa: E402
from studio.gtaui import dive as DV                                                                             # noqa: E402

NAME = "gta_ui_dive"
SRC = "components/56-earth-zoom/"
SPEC = [("bg", None), ("target", "vice_city"), ("game_name", None), ("real", ""), ("ends", "shot"), ("on_word", ""),
        ("imagery", None), ("chip", None)]
THEIRS = {"0a208f22e4871999950de82965bbf0738b2c22a0": "earth_day_4k.jpg", "1001a3be74289674817c5bec72fd3cd1fe15faea": "la_city.jpg",
          "4cac74e5341f3814ad2dd992aa86830a7b77206e": "earth_water_4k.jpg", "5e87d4a3f8c5acaa3b0e57e8bbff8781742ab1e2": "socal_detail.jpg",
          "6ddb3f304eb72f8a13434bb89099ce7368cda092": "socal_water.jpg", "75069b863958e6257d3dc46834800fd5acfdf8f2": "wna_mid.jpg",
          "944e9e8df79280991ac77fc50ffaba9cf0174697": "earth_clouds_2k.jpg", "c2166f4f729d43076a1d2c75bbb992f453cd3106": "wna_mid_water.jpg",
          "deda477bf14bfbaa794893c7f448dee414cbab43": "la_city_water.jpg", "fc928549b95113184fd80eeaaf13571db224cba9": "earth_lights_4k.jpg"}
#   (components/56-earth-zoom/{long-form,shorts}/media at 81181fd - git/trees, read through the API; the two folders hold the same blobs)
BANNED = re.compile(r"http|three|Math\.random|document\.fonts|getBoundingClientRect", re.I)
TMP = tempfile.mkdtemp(prefix="gtaui_dv_")
SLUGS = []
REAL_CACHE, REAL_LEVELS, REAL_MAP_WH = DV.CACHE, DV.LEVELS, DV.MAP_WH


def _listing(d):
    return sorted((f, os.path.getsize(os.path.join(d, f)), os.path.getmtime(os.path.join(d, f))) for f in os.listdir(d)) if os.path.isdir(d) else []


REAL_BEFORE = _listing(REAL_CACHE)
# small levels in a scratch cache (the recipe is the same at any size): the selftest never touches library/maps/cache
DV.CACHE = os.path.join(TMP, "cache")
DV.LEVELS = (("L0", 2 * DV.R_KM, 256, 256, "globe", 0.0), ("L1", 7600.0, 320, 180, "bm", 0.0), ("L2", 1900.0, 320, 180, "weld", 0.2),
             ("L3", 480.0, 320, 180, "weld", 0.45), ("L4", 120.0, 384, 216, "weld", 0.7))
DV.MAP_WH = (320, 180)


# ---- a stand-in NASA GIBS: a WELD-like picture of the size the URL asks (land west, a shallow bank, deep water east, a no-data
#      block in one corner) - or no answer at all
class _Resp:
    def __init__(self, content, ct="image/jpeg"):
        self.content, self.headers, self.status_code = content, {"Content-Type": ct}, 200


GIBS = {"calls": [], "mode": "ok"}


def _fake_weld(w, h):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (w, h), (14, 30, 52))                          # deep water (dark navy)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, int(w * 0.48), h), fill=(150, 140, 112))          # land (redder than blue)
    d.rectangle((int(w * 0.48), 0, int(w * 0.56), h), fill=(40, 135, 140))   # a shallow bank (greener / brighter water)
    d.rectangle((int(w * 0.8), int(h * 0.75), w, h), fill=(0, 0, 0))     # no-data
    b = io.BytesIO()
    im.save(b, "JPEG", quality=90)
    return b.getvalue()


def fake_get(url, timeout=30, headers=None):
    GIBS["calls"].append(url)
    if GIBS["mode"] == "down":
        return None, "no answer after 2 tries (ConnectionError)"
    if GIBS["mode"] == "xml":
        return _Resp(b"<ServiceExceptionReport>" + b"x" * 3000 + b"</ServiceExceptionReport>", "text/xml"), None
    if GIBS["mode"] == "huge":                                       # a picture far bigger than asked (checked before it is decoded)
        from PIL import Image
        b_ = io.BytesIO()
        Image.new("RGB", (5000, 64), (90, 90, 90)).save(b_, "JPEG")
        return _Resp(b_.getvalue()), None
    w = int(re.search(r"WIDTH=(\d+)", url).group(1))
    h = int(re.search(r"HEIGHT=(\d+)", url).group(1))
    return _Resp(_fake_weld(w, h)), None


REAL_GET = photodl.get
photodl.get = fake_get


def ff(*a):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True, timeout=300)


def clip(path, secs, hue=0, size="1280x720"):
    ff("-f", "lavfi", "-t", f"{secs:.2f}", "-i", f"testsrc2=s={size}:r=30", "-vf", f"hue=h={hue}", "-c:v", "libx264", "-preset",
       "ultrafast", "-pix_fmt", "yuv420p", path)
    return path


def js_ok(js):
    """the timeline parses as JavaScript (node); None = no node on this PC"""
    try:
        r = subprocess.run(["node", "-e", "new Function(require('fs').readFileSync(0,'utf8'))"], input=js, capture_output=True,
                           text=True, encoding="utf-8", timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.returncode == 0


def blob(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def call(kw=None, t0=0.0, dur=6.05, theme="gamehype", accent=None, words=None, hf=None):
    """one call in a fresh page context (words = [(word, start)] on the page's words.json) -> {"r", "el", "js", "log", "err",
    "frame"}"""
    d = hf or tempfile.mkdtemp(dir=TMP)
    if words is not None:
        json.dump({"duration": 60.0, "words": [{"w": w, "s": s, "e": s + 0.25} for w, s in words]},
                  open(os.path.join(d, "words.json"), "w", encoding="utf-8"))
    ctx = M.Ctx(os.path.join(d, "hf"), accent=accent, theme=theme)
    K.begin(ctx)
    out = io.StringIO()
    err = r = None
    with contextlib.redirect_stdout(out):
        try:
            r = M.gta_ui_dive(ctx, t0, dur, **dict({"bg": BG}, **(kw or {})))
        except Exception as e:                                       # noqa: BLE001
            err = f"{type(e).__name__}: {e}"
    return {"r": r, "el": "".join(ctx.els), "js": "".join(ctx.js), "log": out.getvalue(), "err": err,
            "frame": getattr(ctx, "_gk_frame", None)}


def at(js, sel_tail, kind="fromTo"):
    """the time of the first tl.<kind>(... "<selector ending with sel_tail>" ...) in js, or None"""
    m = re.search(r'tl\.' + kind + r'\("[^"]*' + re.escape(sel_tail) + r'",\{[^}]*\},(?:\{[^}]*\},)?([\d.]+)\)', js)
    return float(m.group(1)) if m else None


BG = clip(os.path.join(TMP, "bg.mp4"), 8.0, 60, "640x360")

try:
    # ====================================================================================== 1. registered
    print("1. registered:")
    fn = getattr(M, NAME, None)
    ok(fn is DV.gta_ui_dive and fn in GU.TEMPLATES and DV in GU.MODULES and DV.THEME is GU.THEME and "studio.gtaui.dive" not in GU.FAILED,
       f"{NAME} is a plain function on studio.motion, loaded by studio/motion_gtaui.py from studio/gtaui/dive.py (shared sheet)")
    ps = list(inspect.signature(DV.gta_ui_dive).parameters.values())
    got = [(p.name, p.default) for p in ps[3:]]
    ok([p.name for p in ps[:3]] == ["ctx", "t0", "dur"] and got == SPEC, f"  its params = the spec ({', '.join(n for n, _ in got)})")
    ok(U.ported(DV.gta_ui_dive) == SRC and U.ported(DV) == SRC, f"  the header line first in the template's and the module's docstring ({SRC})")
    ok("hold" not in dict(got) and not getattr(fn, "hand_only", False) and not getattr(fn, "hold_span", False),
       "  no hold (it is its own shot, on its cut), not hand-plan only (the automatic planner may use it)")
    ok(GU.THEME["css"].count(".gtu-dive-w{") == 1 and "__A__" in DV.CSS and not BANNED.search(DV.CSS),
       "  its CSS joins the shared sheet once, in the host accent (__A__)")
    T = open(os.path.join(ROOT, "THIRD_PARTY_NOTICES.md"), encoding="utf-8").read()
    print(f"  note THIRD_PARTY_NOTICES.md 'What we ported': {NAME} "
          + ("is named" if re.search(r"^  - `?" + NAME + r"`? *<-", T, re.M) else "is not named yet (the integrator adds its row: "
                                                                                 "tools/gta_ui_selftest.py checks it)"))

    # ====================================================================================== 2. the projection + our Leonida map
    print("2. the projection + our Leonida map:")
    import numpy as np                                                   # noqa: E402
    P = DV.PLACES["vice_city"]
    la, lo = np.meshgrid(np.linspace(P["lat"] - 50, P["lat"] + 50, 21), np.linspace(P["lon"] - 60, P["lon"] + 60, 25))
    x, y, vis = DV.fwd(la, lo, P["lat"], P["lon"])
    la2, lo2 = DV.inv(x[vis], y[vis], P["lat"], P["lon"])
    err = max(float(np.abs(la2 - la[vis]).max()), float(np.abs(lo2 - lo[vis]).max()))
    x0, y0, _v = DV.fwd(P["lat"], P["lon"], P["lat"], P["lon"])
    xn, yn, _v = DV.fwd(P["lat"] + 1.0, P["lon"], P["lat"], P["lon"])
    ok(err < 1e-6 and abs(float(x0)) < 1e-9 and abs(float(y0)) < 1e-9 and float(yn) < -100,
       f"fwd / inv: an orthographic plane centred on the place (round trip {err:.1e} deg, the place at the origin, north is up)")
    from studio import motion_gamehype as GH                             # noqa: E402
    nm_, vx, vy = GH.REGION_PINS["vice_city"]
    vlon, vlat = DV.LEO_LON0 + vx / DV.LEO_KX, DV.LEO_LAT0 - vy / DV.LEO_KY
    km = math.hypot((vlon - P["lon"]) * 111.32 * math.cos(math.radians(vlat)), (vlat - P["lat"]) * 110.57)
    ok(km < 2.5, f"gh_map's {nm_} pin on our Leonida map is the real Miami the dive lands on ({vlat:.4f}, {vlon:.4f}: {km:.2f} km away)")
    cx, cy, span = DV.map_view("vice_city")
    k = DV.W / span
    lp = DV._leonida_pts()
    xs_, ys_, _v = DV.fwd(DV.LEO_LAT0 - lp[:, 1] / DV.LEO_KY, DV.LEO_LON0 + lp[:, 0] / DV.LEO_KX, P["lat"], P["lon"])
    bx, by, bw, bh = DV.GH_BOX
    off = np.hypot(DV.W / 2 + (xs_ - cx) * k - (bx + lp[:, 0] * bw / 1000), DV.H / 2 + (ys_ - cy) * k - (by + lp[:, 1] * bh / 969))
    pin_off = math.hypot(DV.W / 2 - cx * k - (bx + vx * bw / 1000), DV.H / 2 - cy * k - (by + vy * bh / 969))
    ok(float(off.mean()) < 12 and float(off.max()) < 36 and pin_off < 10,
       f"map mode's last view puts our Leonida map where gh_map draws it: its {len(lp)} coastline points {off.mean():.1f} px off on "
       f"average ({off.max():.1f} at most: gh_map's drawing is equirectangular), the Vice City pin {pin_off:.1f} px off gh_map's")
    d_ = DV._leonida_world("vice_city")
    ok(d_.count("M") == GH.LEONIDA["d"].count("M") and "nan" not in d_.lower(),
       f"  our Leonida coastline on the dive's plane: every ring of gh_map's outline ({d_.count('M')})")

    # ====================================================================================== 3. the levels
    print("3. the levels (small, a scratch cache, a stand-in GIBS):")
    from PIL import Image                                                # noqa: E402
    px0 = Image.MAX_IMAGE_PIXELS                                         # (Pillow's decompression-bomb limit, before the dive decodes)
    DV._BM.clear()
    with contextlib.redirect_stdout(io.StringIO()) as o1:
        m1 = DV.levels("vice_city", "shot")
    n1 = len(GIBS["calls"])
    ok(px0 is not None and Image.MAX_IMAGE_PIXELS == px0 and DV._BM,
       f"  our 233-megapixel Blue Marble decoded with Pillow's decompression-bomb limit lifted for its own open only - put back "
       f"after ({px0:,} pixels; 2026-11-23 review: it stayed off for the whole process)" if px0 else "  Pillow's limit was off already")
    ok(len(m1["levels"]) == 5 and all(os.path.isfile(lv["file"]) for lv in m1["levels"]) and m1["weld"] and not m1["note"]
       and [lv["used"] for lv in m1["levels"]] == ["bm", "bm", "weld", "weld", "weld"] and n1 == 3,
       f"shot mode: 5 levels made (the globe, the Gulf, South Florida, the coast, the city), WELD asked once per close-up level ({n1})")
    q_ = GIBS["calls"][0]
    bb = [float(v) for v in re.search(r"BBOX=([^&]+)", q_).group(1).split(",")]
    ok(q_.startswith(DV.GIBS + "?") and "LAYERS=Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual" in q_ and "TIME=2000-12-01" in q_
       and "CRS=EPSG:4326" in q_ and "VERSION=1.3.0" in q_ and bb[0] < P["lat"] < bb[2] and bb[1] < P["lon"] < bb[3],
       "  the GIBS request: Landsat WELD annual 2000, WMS 1.3.0 EPSG:4326, its box lat,lon order round the place")
    mt = {lv["id"]: os.path.getmtime(lv["file"]) for lv in m1["levels"]}
    with contextlib.redirect_stdout(io.StringIO()):
        m2 = DV.levels("vice_city", "shot")
    ok([lv["file"] for lv in m2["levels"]] == [lv["file"] for lv in m1["levels"]] and len(GIBS["calls"]) == n1
       and all(os.path.getmtime(lv["file"]) == mt[lv["id"]] for lv in m2["levels"]),
       "  cached: a second call makes nothing and asks GIBS nothing (the same files)")
    lv = m1["levels"]
    ok(all(lv[i + 1]["span"] < lv[i]["span"] for i in range(4)) and all(abs(v["cx"]) < 1e-9 and abs(v["cy"]) < 1e-9 for v in lv),
       "  nested on one plane: each level a sharper inset of the one under it, all centred on the place")
    seam = []
    for i in range(1, 5):
        cut = DV._cut(lv[i - 1]["file"], lv[i - 1], lv[i])
        own = np.asarray(Image.open(lv[i]["file"]).convert("RGB"), np.float32)
        e = np.concatenate([own[0], own[-1], own[:, 0], own[:, -1]]) - np.concatenate([cut[0], cut[-1], cut[:, 0], cut[:, -1]])
        seam.append(round(float(np.abs(e).mean()), 2))
    ok(max(seam) < 6.0, f"  no seam: each level's edge IS the level under it (mean difference on the edge {seam}, of 255)")
    L4 = np.asarray(Image.open(lv[4]["file"]).convert("RGB"), np.float32)
    h4, w4 = L4.shape[:2]
    land_px, deep_px = L4[h4 // 2, int(w4 * 0.3)], L4[h4 // 2, int(w4 * 0.75)]
    ok(land_px[0] > land_px[2] and deep_px[2] > deep_px[0] + 20,
       f"  WELD where it answers (its land west of the place {land_px.astype(int).tolist()}), its deep water never (the ocean of the "
       f"level under it {deep_px.astype(int).tolist()})")
    DV._GIBS_STATE.update(down=0.0, why="")
    GIBS["mode"] = "down"
    shutil.rmtree(DV.CACHE, ignore_errors=True)
    with contextlib.redirect_stdout(io.StringIO()) as o2:
        m3 = DV.levels("vice_city", "shot")
    n3 = len(GIBS["calls"])
    with contextlib.redirect_stdout(io.StringIO()):
        DV.levels("vice_city", "map")
    ok(not m3["weld"] and "Blue Marble alone" in m3["note"] and [v["used"] for v in m3["levels"]] == ["bm"] * 5
       and "NASA GIBS not reachable" in o2.getvalue() and n3 == n1 + 1 and len(GIBS["calls"]) == n3,
       "GIBS down: our Blue Marble alone (softer close up), said once - not asked again for an hour (map mode asked nothing)")
    DV._GIBS_STATE.update(down=0.0, why="")
    GIBS["mode"] = "xml"
    with contextlib.redirect_stdout(io.StringIO()) as o3:
        DV.levels("vice_city", "shot")
    DV._GIBS_STATE.update(down=0.0, why="")
    GIBS["mode"] = "huge"
    with contextlib.redirect_stdout(io.StringIO()) as o4:
        DV.levels("vice_city", "shot")
    ok("GIBS answered text/xml" in o3.getvalue() and "GIBS answered a JPEG picture of 5000 x 64 px" in o4.getvalue()
       and not [f for f in os.listdir(DV.CACHE) if f.endswith(".part")],
       "  an answer that is no picture (a WMS error page) or a picture bigger than asked counts as not reached (nothing half-kept)")
    DV._GIBS_STATE.update(down=0.0, why="")
    GIBS["mode"] = "ok"
    n4 = len(GIBS["calls"])
    with contextlib.redirect_stdout(io.StringIO()):
        m5 = DV.levels("vice_city", "shot", fetch=False)
    ok(len(GIBS["calls"]) == n4 and not m5["weld"], "  fetch=False never asks GIBS (the Blue Marble where WELD is not cached)")
    with contextlib.redirect_stdout(io.StringIO()):
        m6 = DV.levels("vice_city", "shot")
        mm = DV.levels("vice_city", "map")
    ok(m6["weld"] and mm["weld"] and [v["id"] for v in mm["levels"]] == ["L0", "L1", "M2"] and mm["levels"][2]["span"] >= DV.MAP_SPAN,
       "  GIBS back: the WELD levels are made (map mode: the globe, the Gulf and one level over the whole state)")
    ok(_listing(REAL_CACHE) == REAL_BEFORE and len(os.listdir(DV.CACHE)) >= 10,
       "  (all of it in the scratch cache - library/maps/cache untouched)")

    # ====================================================================================== 4. the camera
    print("4. the camera:")
    t0_, end_, tl_ = 2.0, 8.0, 5.6
    plan = DV._plan(t0_, end_, tl_, (DV.END_KM, 0.0, 0.0), True)
    fr = [(t0_ + i / 30, DV._xf(*DV._cam_at(t0_ + i / 30, plan))) for i in range(int((end_ - t0_) * 30) + 1)]
    spans = [DV._cam_at(t, plan)[0] for t, _p in fr]
    C0, Cl = DV._cam_at(t0_, plan)[0], DV._cam_at(tl_, plan)[0]
    ok(abs(C0 - DV.START_KM) < 1 and abs(Cl - DV.END_KM) < 0.01 and all(b <= a + 1e-9 for a, b in zip(spans, spans[1:])),
       f"from the whole globe ({C0:.0f} km across) to the city view ON the landing ({Cl:.1f} km), the zoom never backs up")
    ok(abs(DV._cam_at(t0_, plan)[1] - DV.ROT0) < 1e-6 and abs(DV._cam_at(tl_, plan)[1]) < 1e-6 and plan["ta"] == max(t0_, tl_ - DV.DIVE_MAX),
       f"  the globe turned {DV.ROT0:g} deg at the cut, upright by the landing; the dive takes at most {DV.DIVE_MAX:g} s")
    segs = DV._bake(fr)
    worst = 0.0
    for t, p in fr:
        sg = next(s for s in segs if s[0] - 1e-9 <= t <= s[1] + 1e-9)
        u = 0.0 if sg[1] == sg[0] else (t - sg[0]) / (sg[1] - sg[0])
        pi = tuple(sg[2][m] + (sg[3][m] - sg[2][m]) * u for m in range(4))
        for qx, qy in DV._PROBES:
            wx, wy = DV._unapply(p, qx, qy)
            ex, ey = DV._apply(pi, wx, wy)
            worst = max(worst, math.hypot(ex - qx, ey - qy))
    ok(worst <= DV.TOL + 1e-6 and len(segs) < len(fr) - 1 and segs[0][0] == t0_ and abs(segs[-1][1] - fr[-1][0]) < 1e-9,
       f"  baked: {len(segs)} linear tweens for {len(fr)} frames, every page pixel within {worst:.3f} px (TOL {DV.TOL}) on every frame")
    mx_, my_, ms_ = DV.map_view("vice_city")
    pm = DV._plan(t0_, end_, tl_, (ms_, mx_, my_), False)
    spots = [DV._apply(DV._xf(*DV._cam_at(t, pm)), 0.0, 0.0) for t in (tl_, tl_ + 0.7, end_)]
    ok(max(math.hypot(a[0] - spots[0][0], a[1] - spots[0][1]) for a in spots) < 0.5 and spots[0][0] > DV.W * 0.8,
       f"  map mode: the place stays put on the page after the landing while the camera pushes ({spots[0][0]:.0f}, {spots[0][1]:.0f})")
    lvx = m6["levels"]
    hides = [next((t for t, p in fr if DV._covered(p, lvx[i + 1])), None) for i in range(4)]
    r_h = call({}, t0_, end_ - t0_ + 0.05, "gamehype", None, [("Vice", tl_)])
    got_h = [float(t_) for _v, t_ in re.findall(r'tl\.set\("#gtudv\d+ \.gtu-dive-l\.v(\d)",\{opacity:0\},([\d.]+)\);', r_h["js"])]
    ok(all(h is not None for h in hides) and hides == sorted(hides) and len(got_h) == 4 and all(abs(a_ - b_) < 1e-3 for a_, b_ in zip(got_h, hides)),
       f"  a level is hidden once the one above covers the whole page, in order ({', '.join(f'{h:.2f}' for h in hides if h)} s) - the "
       f"template's own tl.set times")

    # ====================================================================================== 5. the planner line
    print("5. its planner line:")
    mine = [ln for n, ln in GU.PLANNER if n == NAME]
    ok(len(mine) == 1 and '"on_cut":true' in mine[0] and all(w_ in mine[0] for w_ in ("once a video", "Vice City", "real map", "4-8 s")),
       "one line: on the cut, on the line that puts Vice City on the real map, a 4-8 s shot, once a video")
    for sid in S.GTA_STYLES:
        st = S.get(sid)
        pl = (st or {}).get("planner") or ""
        try:
            txt = PG._braces(pl).format()
        except (KeyError, IndexError, ValueError):
            txt = None
        ok(st is not None and pl.count(f'"type":"{NAME}"') == 1 and PG._style_tpl(st, NAME) and txt is not None
           and txt.count('{"type":"gta_ui_dive","on_cut":true') == 1,
           f"  {sid}: offered once (BORROWED DEVICES), str.format() survives, single braces to the planner")
    notes = []
    st = S.get("gamehype")
    with contextlib.redirect_stdout(io.StringIO()):
        tp1, _n = PG.check_template({"type": NAME, "on_cut": True, "game_name": "Vice City", "real": "Miami, Florida", "ends": "shot"},
                                    st, 30.0, lambda k_, m_: notes.append(m_))
        tp2, _n = PG.check_template({"type": NAME, "on_cut": True, "game_name": "<the Leonida place as the line names it: VICE CITY>",
                                     "real": "<the real place the line puts it on, as said: MIAMI, FLORIDA - else leave it out>"},
                                    st, 30.0, lambda k_, m_: notes.append(m_))
    ok(isinstance(tp1, dict) and tp1.get("on_cut") is True and tp1.get("game_name") == "Vice City" and tp1.get("real") == "Miami, Florida"
       and tp1.get("ends") == "shot", f"plan_gemini keeps a planned one as written, its on_cut too ({tp1})")
    ok(isinstance(tp2, dict) and "game_name" not in tp2 and "real" not in tp2 and tp2.get("on_cut") is True,
       "  a copied \"<placeholder>\" goes (the place's own name stays the default), the device stays")

    # ====================================================================================== 6. bad / missing values
    print("6. bad / missing values never crash:")
    WV = [("Vice", 3.6), ("City", 3.9), ("is", 4.2), ("Miami", 4.5)]
    CALLS = [   # (what, kwargs, t0, dur, drawn?, a phrase it says, theme, accent, words)
        ("all defaults", {}, 0.0, 6.05, True, None, "gamehype", None, WV),
        ("no words on the page", {}, 0.0, 6.05, True, None, "gamehype", None, None),
        ("a shot of 3.0 s", {}, 0.0, 3.05, False, "the dive needs at least", "gamehype", None, None),
        ("a shot of 3.4 s with footage", {}, 0.0, 3.45, True, "too short for the hand-off", "gamehype", None, None),
        ("no footage", {"bg": None}, 0.0, 6.05, True, None, "gamehype", None, WV),
        ("a file that is not there", {"bg": os.path.join(TMP, "nope.mp4")}, 0.0, 6.05, True, None, "gamehype", None, WV),
        ("footage as a number", {"bg": 7}, 0.0, 6.05, True, None, "gamehype", None, WV),
        ("an unknown place", {"target": "liberty_city"}, 0.0, 6.05, False, "is not one it knows", "gamehype", None, None),
        ("a place in other words", {"target": "Vice City"}, 0.0, 6.05, True, None, "gamehype", None, WV),
        ("t0 junk", {}, "soon", 6.05, False, "no numbers", "gamehype", None, None),
        ("dur NaN", {}, 0.0, float("nan"), False, "no numbers", "gamehype", None, None),
        ("dur None", {}, 0.0, None, False, "no numbers", "gamehype", None, None),
        ("ends junk", {"ends": "space"}, 0.0, 6.05, True, "is not shot / map", "gamehype", None, WV),
        ("map mode", {"ends": "map", "real": "Miami, Florida"}, 0.0, 6.05, True, None, "gta_atlas", None, WV),
        ("map mode in French", {"ends": "map"}, 0.0, 6.05, True, None, "gta_atlas", None, WV),
        ("a name far too long", {"game_name": "Vice City " * 12, "real": "Miami"}, 0.0, 6.05, True, "too long to fit", "gamehype",
         None, WV),
        ("a long real place", {"real": "Miami-Dade County, South Florida, the United States of America, North America"}, 0.0, 6.05,
         True, None, "gamehype", None, WV),
        ("no name, no real place", {"game_name": "", "real": ""}, 0.0, 6.05, True, None, "gamehype", None, WV),
        ("a name as a list", {"game_name": ["Vice", "City", None]}, 0.0, 6.05, True, None, "gamehype", None, WV),
        ("a name as a dict", {"game_name": {"x": 1}}, 0.0, 6.05, True, None, "gamehype", None, WV),
        ("an accented real place", {"real": "Miami, Flórida"}, 0.0, 6.05, True, None, "gamehype", None, WV),
        ("an Arabic label", {"game_name": "فايس سيتي", "real": "ميامي، فلوريدا"}, 0.0, 6.05, True, None, "gamehype", None,
         [("فايس", 3.6), ("سيتي", 3.9)]),
        ("its word said too early", {"on_word": "Leonida"}, 0.0, 6.05, True, "the dive needs", "gamehype", None, [("Leonida", 0.8)]),
        ("its word said too late", {}, 0.0, 6.05, True, "the hand-off needs", "gamehype", None, [("Vice", 5.7)]),
        ("junk word", {"on_word": ["x", 3]}, 0.0, 6.05, True, None, "gamehype", None, WV),
        ("no credit", {"imagery": ""}, 0.0, 6.05, True, None, "gamehype", None, WV),
        ("an accent that is no colour", {}, 0.0, 6.05, True, None, "gamehype", "var(--x)", WV),
        ("a style that is not GTA (Deep Dive)", {}, 0.0, 6.05, True, None, "deepdive", None, WV),
        ("a long shot (the globe floats first)", {}, 10.0, 12.05, True, None, "gamehype", None, [("Vice", 19.0)]),
    ]
    res = {}
    for what, kw, t0, dur, drawn, says, theme, acc, wds in CALLS:
        if what == "map mode in French":
            from studio import vlang as VL                               # noqa: E402
            VL.use("fr")
            try:
                res[what] = call(kw, t0, dur, theme, acc, wds)
            finally:
                VL.use("en")
        else:
            res[what] = call(kw, t0, dur, theme, acc, wds)
    crashed = [f"{w_}: {x_['err']}" for w_, x_ in res.items() if x_["err"]]
    ok(not crashed, f"{len(CALLS)} calls with good, odd and junk values: none raised" + (f" ({crashed[:3]})" if crashed else ""))
    wrong = [w_ for w_, kw, t0, dur, drawn, says, th, ac, wd in CALLS if bool(res[w_]["r"]) != drawn or (drawn and not res[w_]["el"])
             or (not drawn and (res[w_]["el"] or res[w_]["js"]))]
    ok(not wrong, "  drawn when it can, nothing at all (no element, no timeline) when it cannot" + (f" - wrong: {wrong}" if wrong else ""))
    mute = [w_ for w_, kw, t0, dur, drawn, says, th, ac, wd in CALLS if says and says not in res[w_]["log"]]
    ok(not mute, "  and it says why (too short, no hand-off room, an unknown place, no numbers, a word it cannot land on, too long)"
       + (f" - silent: {mute}" if mute else ""))
    r0 = res["all defaults"]
    j0 = r0["js"]
    ok(at(j0, ".gtu-dive-pb") is not None and abs(at(j0, ".gtu-dive-pb") - 3.3) < 1e-6 and abs(at(j0, ".gtu-dive-nm") - 3.64) < 1e-6,
       "the pin lands ON 'Vice' (3.60 s: its drop from 3.30 s), the name springs out with it")
    th0 = 3.6 + DV.HOLD
    ok(re.search(r'tl\.to\("#gtudv\d+w,[^"]*",\{opacity:0,duration:0\.500,ease:"power2\.inOut"\},' + f"{th0:.3f}" + r'\)', j0) is not None
       and r0["frame"] == {"kind": K.CARD, "until": th0 + DV.FADE / 2, "corner": None, "top": None},
       f"  the hand-off at {th0:.2f} s (the satellite fades into the shot's own clip); a \"card\" frame until it shows ({th0 + 0.25:.2f} s)")
    ok(re.search(r'tl\.set\("#gtudv\d+",\{opacity:0\},6\.000\);', j0) is not None,
       "  off at its own cut (6.00 s: its clip runs 0.05 s past it by the house rule - nothing of it over the next shot)")
    ok('<img class="gtu-dive-l gtu-dive-g v0"' in r0["el"] and r0["el"].count('class="gtu-dive-l') == 5 and 'decoding="sync"' in r0["el"]
       and r0["el"].count("<video") == 0, "  five level pictures on one world element (the globe rounded), no clip of its own (the shot's own plays under it)")
    nf = res["no footage"]
    ok("opacity:0,duration:0.500" not in nf["js"] and nf["frame"]["kind"] == K.CARD and nf["frame"]["until"] is None,
       "no footage: no hand-off, a \"card\" to the cut (no game tag on it)")
    s3 = res["a shot of 3.4 s with footage"]
    ok("opacity:0,duration:0.500" not in s3["js"] and s3["frame"]["until"] is None, "  too short for the hand-off: it stays on the satellite")
    mp = res["map mode"]
    ok('class="gtu-dive-mp"' in mp["el"] and "OUR LEONIDA MAP · NOT OFFICIAL" in mp["el"] and "opacity:0,duration:0.500" not in mp["js"]
       and re.search(r'\.gtu-dive-mp \.o",\{strokeDashoffset:1\}', mp["js"]) and "text-align:right" in mp["el"],
       "map mode: real Florida becomes our Leonida map (traced on), its honesty chip, the name beside the pin, no hand-off")
    ok("NOTRE CARTE DE LEONIDA · NON OFFICIELLE" in res["map mode in French"]["el"], "  the chip in the video's language (French)")
    pm_ = re.search(r'class="gtu-dive-p" style="left:([\d.]+)px;top:([\d.]+)px"', mp["el"])
    ok(pm_ is not None and abs(float(pm_.group(1)) - (920 + 963 * 0.86)) < 12 and abs(float(pm_.group(2)) - (143 + 769 * 0.86)) < 12,
       f"  the pin on Vice City where gh_map puts it ({pm_.groups() if pm_ else None})")
    kf = re.search(r'class="gtu-dive-kk" style="font-size:(\d+)px"', res["a long real place"]["el"])
    ok("gtu-dive-nm" not in res["a name far too long"]["el"] and "gtu-dive-kk" in res["a name far too long"]["el"]
       and kf is not None and 18 <= int(kf.group(1)) < DV.KICK_PX,
       f"  a name far too long to fit: left out and said, never drawn cut off (the rest stays); a long real place: smaller "
       f"({kf.group(1) if kf else '?'} px)")
    nn = res["no name, no real place"]
    ok("gtu-dive-nm" not in nn["el"] and "gtu-dive-kk" not in nn["el"] and "gtu-dive-sc" not in nn["el"] and "gtu-dive-pb" in nn["el"],
       "  no name and no real place: the pin alone (no scrim)")
    ok(">VICE CITY</span>" in res["a name as a list"]["el"] and ">VICE CITY</span>" in res["a name as a dict"]["el"],
       "  a name as a list: its words; as a dict: the place's own name")
    ok("MIAMI, FLÓRIDA" in res["an accented real place"]["el"], "  an accented real place in capitals as written (MIAMI, FLÓRIDA)")
    ar = res["an Arabic label"]
    ok(re.search(r'class="gtu-dive-nm"[^>]*dir="rtl">فايس سيتي<', ar["el"]) is not None
       and re.search(r'class="gtu-dive-kk"[^>]*dir="rtl"', ar["el"]) is not None and abs(at(ar["js"], ".gtu-dive-pb") - 3.3) < 1e-6,
       "  an Arabic label: its words, right to left, the pin ON its first word")
    ok(abs(at(res["its word said too early"]["js"], ".gtu-dive-pb") - (DV.DIVE_MIN - 0.3)) < 1e-6
       and abs(at(res["its word said too late"]["js"], ".gtu-dive-pb") - (6.0 - DV.HOLD - DV.FADE - 0.15 - 0.3)) < 1e-6,
       f"  a word said too early lands {DV.DIVE_MIN:g} s in, one too late as late as the hand-off allows (both said)")
    lg = res["a long shot (the globe floats first)"]
    first = re.findall(r'tl\.fromTo\("#gtudv\d+w",\{[^}]*\},\{[^}]*scale:([\d.e-]+),duration:([\d.]+)[^}]*\},([\d.]+)\)', lg["js"])
    ok(abs(at(lg["js"], ".gtu-dive-pb") - 18.7) < 1e-6 and first and float(first[0][2]) == 10.0,
       "  a long shot: the globe floats from the cut, the dive lands ON its word 9 s in")
    ok("gtu-dive-cr" not in res["no credit"]["el"] and "NASA · USGS" in r0["el"], "  the imagery credit NASA · USGS (\"\" = none)")
    ok('stop-color="#FF2E93"' in res["an accent that is no colour"]["el"] and 'stop-color="#E9B44C"' in res["a style that is not GTA (Deep Dive)"]["el"],
       "  an accent that is no colour: Game Hype's pink; a style that is not GTA: its own accent")
    real_lv = DV.levels
    DV.levels = lambda *a, **k_: (_ for _ in ()).throw(OSError("library/maps/bluemarble_bathy_21600.jpg is not on this PC"))
    try:
        fl = call({}, 0.0, 6.05, "gamehype", None, WV)
    finally:
        DV.levels = real_lv
    ok(fl["r"] is None and not fl["el"] and not fl["js"] and fl["frame"] is None and "is not on this PC" in fl["log"],
       "levels that cannot be made: nothing drawn (what it drew rolled back, no \"card\" frame left), and it says why")
    alljs = "\n".join(x_["js"] for x_ in res.values())
    allel = "\n".join(x_["el"] for x_ in res.values())
    ok(not re.search(r"[:,(\[]\s*-?(nan|inf|infinity|undefined|None)\b", alljs, re.I), "no NaN / Infinity / None in any timeline value")
    p_ = js_ok(alljs)
    ok(p_ is not False, "every call's timeline parses as JavaScript" + (" (node not found: skipped)" if p_ is None else ""))
    calls = re.findall(r"\btl\.(\w+)\(", alljs)
    tl = FX._tl_calls(alljs)
    ok(calls and set(calls) <= {"set", "to", "fromTo", "from"} and len(tl) == len(calls) and all(c[4] for c in tl)
       and not re.search(r"gsap\.|onUpdate|onComplete|onStart|function|=>|\.call\(|\.add\(", alljs),
       f"studio.fastx._tl_calls reads every tween ({len(tl)} literal tl calls, every time and length read; no runtime tween, callback "
       f"or gsap.* call)")
    eases = re.findall(r"ease:([^,}]+)", alljs)
    ok(eases and all(re.fullmatch(r'"[A-Za-z0-9.()]+"', e_.strip()) for e_ in eases), f"  named eases only ({len(set(eases))} kinds)")
    txt = allel + alljs + DV.CSS
    ok(not BANNED.search(txt) and not re.search(r"\bDate\b", txt),
       "nothing emitted holds http, three, Math.random, Date, document.fonts or getBoundingClientRect")
    ids = set(re.findall(r'\bid="([^"]+)"', allel))
    ok(all(i.startswith("gtudv") for i in ids) and all(s_.startswith("#gtudv") for s_ in re.findall(r'tl\.\w+\("([^"]+)"', alljs)),
       f"  every id it writes and every selector it tweens is scoped by its element id ({len(ids)} ids)")
    with contextlib.redirect_stdout(io.StringIO()):
        dry1, dry2 = PG._dry(DV.gta_ui_dive, "gamehype", {}), PG._dry(DV.gta_ui_dive, "gamehype", {}, footage=False)
    ok(dry1 is None and dry2 is None, "the planner's dry build passes (with and without footage)")

    # ====================================================================================== 7. real pages
    print("7. real pages (hf_build):")
    from studio import hf_build                                          # noqa: E402
    ROCK = {"platform": "youtube", "kind": "video", "from": 0, "to": 5, "channel": "Rockstar Games",
            "title": "Grand Theft Auto V: The Official Trailer", "query": "Grand Theft Auto V official trailer"}

    def build(slug, style, shots, words, total, lang=None):
        """a scratch project in projects/<slug> built by hf_build -> (its build log, its page)"""
        SLUGS.append(slug)
        hd = os.path.join(ROOT, "projects", slug)
        shutil.rmtree(hd, ignore_errors=True)
        os.makedirs(os.path.join(hd, "media"))
        ff("-f", "lavfi", "-t", f"{total + 0.5:.2f}", "-i", "anullsrc=r=48000:cl=mono", os.path.join(hd, "voice.wav"))
        reg = {}
        for i, s_ in enumerate(shots, 1):
            s_.update(id=i, queries=["x"], must_show="x", overlays=[])
            s_.setdefault("kind", "video")
            end_ = shots[i]["start"] if i < len(shots) else total
            clip(os.path.join(hd, "media", f"shot_{i}.mp4"), end_ - s_["start"] + 0.8, hue=i * 47)
            reg[str(i)] = dict(ROCK, file=f"media/shot_{i}.mp4")
        wd = {"duration": round(total - 0.4, 3), "audio": os.path.join(hd, "voice.wav"),
              "words": [{"w": w, "s": s, "e": s + 0.25} for w, s in words]}
        if lang:
            wd["language"] = lang
        json.dump(wd, open(os.path.join(hd, "words.json"), "w", encoding="utf-8"))
        json.dump({"subject": "dive test", "motion": True, "theme": style, "style": style, "cuts_only": True, "burns": 0, "wipes": 0,
                   "glitch": False, "icons": False, "money_rain": False, "captions": False, "shots": shots},
                  open(os.path.join(hd, "plan.json"), "w", encoding="utf-8"))
        json.dump(reg, open(os.path.join(hd, "sources.json"), "w", encoding="utf-8"))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            hf_build.build(slug)
        return out.getvalue(), open(os.path.join(hd, "hf", "index.html"), encoding="utf-8").read()

    def tags(pg):
        return [float(a_) for a_, _d in re.findall(r'data-start="([\d.]+)" data-duration="([\d.]+)"[^>]*><div class="rcp-gt', pg)]

    def scripts(pg):
        return "\n".join(re.findall(r"<script>([\s\S]*?)</script>", pg))

    # ---- A. Game Hype (a GTA style), English: the dive on its cut, the pin ON "Vice", the hand-off, the tag only from there
    W_A = [("GTA", 0.4), ("6", 0.7), ("is", 1.0), ("set", 1.3), ("in", 1.6), ("a", 1.8), ("real", 2.1), ("place", 2.5),
           ("Vice", 6.6), ("City", 6.9), ("is", 7.2), ("Miami", 7.5), ("and", 9.4), ("it", 9.7), ("looks", 10.0), ("real", 10.4)]
    SH_A = [{"start": 0.0}, {"start": 3.0, "template": {"type": NAME, "on_cut": True, "game_name": "Vice City", "real": "Miami, Florida"}},
            {"start": 9.0}]
    lg_, pg = build("_gtaui_dv_test_a", "gamehype", SH_A, W_A, 12.0)
    m_ = re.search(r'<div id="(gtudv\d+)" class="clip tpl gtu-dive" data-start="([\d.]+)" data-duration="([\d.]+)"', pg)
    eid = m_.group(1) if m_ else "none"
    ok(m_ is not None and m_.group(2) == "3.000" and m_.group(3) == "6.050", "Game Hype: the dive on its cut (3.00 s) for its whole shot")
    sj = scripts(pg)
    ok(abs((at(sj, f"#{eid} .gtu-dive-pb") or 0) - 6.3) < 1e-6 and abs((at(sj, f"#{eid} .gtu-dive-nm") or 0) - 6.64) < 1e-6,
       "  the pin lands ON 'Vice' (6.60 s), the name springs out with it")
    th_ = 6.6 + DV.HOLD
    v2 = re.search(r'<video id="s2" class="clip media" data-start="([\d.]+)" data-duration="([\d.]+)"', pg)
    ok(re.search(r'tl\.to\("#' + eid + r'w,[^"]*",\{opacity:0,duration:0\.500,ease:"power2\.inOut"\},' + f"{th_:.3f}" + r'\)', sj) is not None
       and v2 is not None and float(v2.group(1)) <= 3.0 and float(v2.group(1)) + float(v2.group(2)) >= 9.0 - 1e-6,
       f"  the hand-off at {th_:.2f} s, onto the shot's own clip (hf_build's, playing under the dive from its cut to the next: "
       f"{v2.groups() if v2 else None})")
    tg = tags(pg)
    ok(0.0 in tg and 9.0 in tg and not any(3.0 <= t_ < th_ + 0.2 for t_ in tg) and any(abs(t_ - (th_ + 0.25)) < 0.01 for t_ in tg),
       f"  no game tag on the dive; its shot's tag from when the footage shows ({th_ + 0.25:.2f} s); the plain shots keep theirs ({tg})")
    ok(pg.count(".gtu-dive-w{") == 1 and ".gtu-dive-rp{position:absolute;border-radius:50%;border:3px solid #FF2E93" in pg
       and pg.count('class="gtu-dive-l') == 5 and ">VICE CITY</span>" in pg and "MIAMI, FLORIDA" in pg,
       "  our sheet on the page once, in the host accent (Game Hype's pink); five levels; the name and the real place in capitals")
    pa = js_ok(sj)
    ok(pa is not False and "WARNING" not in lg_, "  the page's timeline parses, no WARNING" + (" (node not found: skipped)" if pa is None else ""))
    mine_tl = [c for c in FX._tl_calls(sj) if c[1] and eid in c[1]]
    ok(mine_tl and all(c[4] for c in mine_tl), f"  Fast export reads every one of its {len(mine_tl)} tweens on the page")
    # ---- B. Neon Atlas, French, map mode: our Leonida map, the chip in French, no hand-off, no tag on the card
    W_B = [("Dans", 0.3), ("GTA", 0.6), ("6", 0.9), ("la", 1.2), ("vraie", 1.5), ("Floride", 1.9), ("devient", 2.4), ("Leonida", 2.8),
           ("et", 4.6), ("Vice", 6.4), ("City", 6.7), ("est", 7.0), ("Miami", 7.3), ("voila", 9.6)]
    SH_B = [{"start": 0.0}, {"start": 3.0, "template": {"type": NAME, "ends": "map"}}, {"start": 9.0}]   # (no on_cut: its params
    #                                                       give tplsync no name to move it by - it stays on the cut)
    lg_, pg = build("_gtaui_dv_test_b", "gta_atlas", SH_B, W_B, 12.0, lang="fr")
    m_ = re.search(r'<div id="(gtudv\d+)" class="clip tpl gtu-dive" data-start="([\d.]+)"', pg)
    eid = m_.group(1) if m_ else "none"
    sj = scripts(pg)
    ok(m_ is not None and 'class="gtu-dive-mp"' in pg and "NOTRE CARTE DE LEONIDA · NON OFFICIELLE" in pg
       and abs((at(sj, f"#{eid} .gtu-dive-pb") or 0) - 6.1) < 1e-6,
       "Neon Atlas in French, map mode: our Leonida map, its chip in French, the pin ON 'Vice' (6.40 s)")
    tg = tags(pg)
    ok(not re.search(r'tl\.to\("#' + eid + r'w,', sj) and not any(3.0 <= t_ < 9.0 for t_ in tg) and 0.0 in tg,
       f"  no hand-off (it stays on our map to the cut), no game tag on the card ({tg})")
    pb = js_ok(sj)
    ok(pb is not False and "WARNING" not in lg_, "  the page's timeline parses, no WARNING")
    # ---- C. Sunset Syllabus, Arabic: right to left, ON its first word
    W_C = [("في", 0.3), ("اللعبة", 0.8), ("فايس", 5.2), ("سيتي", 5.5), ("هي", 5.8), ("ميامي", 6.1)]
    SH_C = [{"start": 0.0}, {"start": 2.0, "template": {"type": NAME, "on_cut": True, "game_name": "فايس سيتي", "real": "ميامي، فلوريدا"}}]
    lg_, pg = build("_gtaui_dv_test_c", "gta_guide", SH_C, W_C, 8.5, lang="ar")
    m_ = re.search(r'<div id="(gtudv\d+)" class="clip tpl gtu-dive"', pg)
    eid = m_.group(1) if m_ else "none"
    sj = scripts(pg)
    ok(m_ is not None and re.search(r'class="gtu-dive-nm"[^>]*dir="rtl">فايس سيتي<', pg) is not None
       and abs((at(sj, f"#{eid} .gtu-dive-pb") or 0) - 4.9) < 1e-6 and js_ok(sj) is not False and "WARNING" not in lg_,
       "Sunset Syllabus in Arabic: the label right to left, the pin ON its first word (5.20 s), the timeline parses")
except Exception as e:                                                   # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the run: {type(e).__name__}: {e}")
finally:
    for s_ in SLUGS:
        shutil.rmtree(os.path.join(ROOT, "projects", s_), ignore_errors=True)

# ====================================================================================== 8. 9:16, their media, the demo turn
print("8. 9:16, their media, the demo turn:")
from studio import shortstyles as SS                                     # noqa: E402
ok(not any(re.search(r"dive|globe|earth", k_, re.I) for k_ in SS.DEVICES)
   and not [n for n in vars(DV) if callable(getattr(DV, n)) and re.search(r"short|vertical|916", n, re.I)],
   "9:16: none - the dive is 16:9 only (no Shorts device)")
r1 = subprocess.run(["git", "ls-files", "-s"], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
shas = {ln.split()[1] for ln in r1.stdout.splitlines() if len(ln.split()) >= 2}
r2 = subprocess.run(["git", "ls-files", "-o", "--exclude-standard"], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
more = [os.path.join(ROOT, f) for f in r2.stdout.splitlines()]
more += [os.path.join(REAL_CACHE, f) for f in (os.listdir(REAL_CACHE) if os.path.isdir(REAL_CACHE) else [])]
for p in more:
    if os.path.isfile(p) and os.path.getsize(p) < 60 * 1024 * 1024:
        shas.add(blob(open(p, "rb").read()))
ok(r1.returncode == 0 and len(shas) > 100 and not (shas & set(THEIRS)),
   f"none of their media/ files ({', '.join(sorted(set(THEIRS.values()))[:3])} ...) is in the repo or the levels' cache ({len(shas)} "
   f"blobs compared)")


class _NoPack(GU.Reel):
    def clip(self, *a, **k_):
        raise SystemExit("[gtaui] the demo shows Rockstar's official GTA 6 footage only and trailer1.mp4 is not on this PC")


class _Pack(GU.Reel):
    def clip(self, *a, **k_):
        return clip(os.path.join(self.hf, "src", "aerial.mp4"), 6.5, 30, "640x360")


dh = os.path.join(TMP, "demo", "hf")
os.makedirs(os.path.join(dh, "src"))
D1 = _NoPack(M.Ctx(dh, theme="gamehype"), dh)
out = io.StringIO()
with contextlib.redirect_stdout(out):
    DV.demo(D1)
ok(D1.t == 0 and not D1.shown and "no demo turn" in out.getvalue(), "its demo turn on a PC without the official pack: left out, said")
D2 = _Pack(M.Ctx(dh, theme="gamehype"), dh)
with contextlib.redirect_stdout(io.StringIO()):
    DV.demo(D2)
wds = [w["w"] for w in json.load(open(os.path.join(TMP, "demo", "words.json"), encoding="utf-8"))["words"]]
ok(D2.shown == [(NAME, 0.0)] and abs(D2.t - 6.3) < 1e-6 and "Vice" in wds and abs((at("".join(D2.ctx.js), ".gtu-dive-pb") or 0) - 3.25) < 1e-6,
   "  with it: the template on its Vice City aerial, the pin ON the reel's 'Vice' (3.55 s)")

photodl.get = REAL_GET
DV.CACHE, DV.LEVELS, DV.MAP_WH = REAL_CACHE, REAL_LEVELS, REAL_MAP_WH
shutil.rmtree(TMP, ignore_errors=True)
print(f"\n{N['ok']} ok, {N['bad']} failed")
sys.exit(1 if N["bad"] else 0)
