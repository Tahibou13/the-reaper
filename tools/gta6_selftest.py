"""Checks for the GTA 6 Farm (studio/gta6.py, app/gta6_api.py, the GTA 6 pieces of studio/motion_gamehype.py) - no network.
    python tools/gta6_selftest.py
The placement checks need the official pack on this PC (python -m studio.gta6 pack download); without it they are skipped.
No network, no headless Claude, no background job, never this PC's own GTA 6 files (2026-11-07): GET /api/gta6 starts the real
daily refreshes when the files it reads are old (RSS news after 3 h, YouTube format numbers after 20 h - so the test failed on any
PC whose numbers were a day old: "the format numbers are already being refreshed", while the real refresh searched YouTube), and
POST /api/gta6/write asks headless Claude whether auto mode is on (a real `claude -p`; logged in: a real writer on the test's
requests). Every GTA 6 file the page writes lives in a temp folder, the page's background jobs are recorded and never run,
headless Claude is never asked, and a connection out of this PC fails the run (the last check)."""
import os, sys, json, re, socket, tempfile, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ["YTA_SCRIPT_LAB"] = tempfile.mkdtemp(prefix="g6lab_")     # Script Reaper requests go to a throwaway lab
from studio import gta6 as G, scripter as SC
from studio import gta6lab as _LB0, headless as _HL

NET, BG, HEADLESS = [], [], []                                     # blocked connections, recorded page jobs, headless Claude asks
_LOCAL_H = ("127.0.0.1", "::1", "localhost", "", None)


def _no_net(self, addr, _real=socket.socket.connect):
    host = addr[0] if isinstance(addr, tuple) else addr
    if host not in _LOCAL_H:
        NET.append(str(host))
        raise OSError(f"gta6_selftest: no network ({host})")
    return _real(self, addr)


def _no_dns(host, *a, _real=socket.getaddrinfo, **k):
    if host not in _LOCAL_H:
        NET.append(str(host))
        raise socket.gaierror(f"gta6_selftest: no network ({host})")
    return _real(host, *a, **k)


def _no_headless(*a, **k):
    HEADLESS.append(str(a[:1])[:80])
    raise RuntimeError("gta6_selftest: headless Claude is never asked")


socket.socket.connect, socket.getaddrinfo = _no_net, _no_dns
_HL.run = _no_headless
SC.auto_ok = lambda: False                                         # (the Script Reaper's auto mode: off, without asking Claude)
_LB0.auto_ok = lambda fresh=False: False                           # (the idea lab's)
_BG_REAL = G._bg                                                   # (2026-11-16 review: the real one names its thread - checked below)
G._bg = lambda fn, *a, **k: BG.append(getattr(fn, "__name__", repr(fn)))   # the page's background jobs: recorded, never run
_G0 = tempfile.mkdtemp(prefix="g6state_")                          # this PC's own state / numbers / news / notes / idea lab: untouched
G.STATE_P, G.HEAT_P, G.NEWS_P, G.NOTES_P = (os.path.join(_G0, "state.json"), os.path.join(_G0, "heat.json"),
                                             os.path.join(_G0, "news", "news.json"), os.path.join(_G0, "notes.md"))
G.EXTRA_P, G.WATCH_P = os.path.join(_G0, "pack_extra.json"), os.path.join(_G0, "official_watch.json")   # (2026-11-16: the watcher's files)
_LB0.LAB_D = os.path.join(_G0, "lab")

ok = bad = 0


def check(name, cond):
    global ok, bad
    ok, bad = (ok + 1, bad) if cond else (ok, bad + 1)
    print(("  ok   " if cond else "  FAIL ") + name)


print("farm data + calendar")
F = G.farm()
check("farm.json loads with dates, phases, formats, channels, official videos", all(F.get(k) for k in ("dates", "phases", "formats", "channels", "official")))
ph = F["phases"]
check("the phases follow each other day after day", all(G._d(b["from"]) - G._d(a["to"]) == G._dt.timedelta(days=1) for a, b in zip(ph, ph[1:])))
check("launch day is the first day of the launch phase", G.phase(G._d(F["dates"]["launch"]))["id"] == "launch")
check("preload day starts the preload phase", G.phase(G._d(F["dates"]["preload"]))["id"] == "preload")
check("2026-11-04: 15 days to launch, phase prep", G.days_left(G._d("2026-11-04")) == 15 and G.phase(G._d("2026-11-04"))["id"] == "prep")
check("long after launch: the last phase", G.phase(G._d("2027-06-01"))["id"] == "after")
keys = {f["key"] for f in F["formats"]}
check("every phase names only known formats", all(k in keys for p in ph for k in p.get("long", []) + p.get("shorts", [])))
check("every proof names a known channel", all(p["ch"] in G._channels() for f in F["formats"] for p in f.get("proof", [])))
check("the My feeds seed is a known channel", F["feed_seed"] in G._channels())

print("formats (Script Reaper catalogues gta6:<key>)")
for f in F["formats"]:
    c = G.catalog(f["key"])
    good = bool(c) and all(c.get(k) for k in ("name", "promise", "hook", "structure", "voice", "title_patterns", "topic_ideas", "gta6"))
    good = good and sum(b["share_pct"] for b in c["structure"]) == 100 and c["gta6"].get("rules")
    good = good and (bool(c.get("short")) == (f["kind"] == "short"))
    check(f"gta6:{f['key']} is a complete {f['kind']} catalogue", good)
check("no shipped sample states an unchecked fact as a placeholder-free claim about a trailer second",
      not any(re.search(r"at one minute|second trailer, at", (G.catalog(f["key"]) or {}).get("future_script_sound", "")) for f in F["formats"]))
check("scripter reads gta6: catalogues", (SC._catalog("gta6:map") or {}).get("name") == G.catalog("map")["name"])
check("a GTA 6 Shorts format is a short for the Script Reaper", SC._cat_is_short(SC._catalog("gta6:s_detail")))
check("an unknown key is no catalogue", G.catalog("../farm") is None and G.catalog("nope") is None)
r = G.write("map", "The GTA 6 Map Explained", minutes=16, lang="es")
check("write() = a waiting write request on gta6:map", r["kind"] == "write" and r["args"]["catalog"] == "gta6:map" and r["status"] == "waiting")
check("...a language code becomes its name, and the notes say to write in it", r["args"]["lang"] == "Spanish" and "in Spanish" in r["args"]["notes"])
check("...the notes carry the GTA 6 rules and the days to launch", "GTA 6 FARM format" in r["args"]["notes"] and "days to launch" in r["args"]["notes"])
r2 = G.write("s_detail", "The billboard in Vice City")
check("a Shorts format asks for a measured length (seconds=auto)", r2["args"].get("seconds") == "auto" and "minutes" not in r2["args"])
check("a used GTA 6 format shows in the Script Reaper list, read-only", any(c["id"] == "gta6:map" and c.get("addon") for c in SC.catalogs()))
try:
    G.write("nope")
    check("an unknown format is refused", False)
except SystemExit:
    check("an unknown format is refused", True)
p0 = SC.build_prompt(SC._j(SC.D("requests", r["id"] + ".json")))
p0 = open(p0, encoding="utf-8").read() if os.path.exists(str(p0)) else str(p0)      # (build_prompt returns the prompt file's path)
check("the writer's prompt holds the GTA 6 catalogue (HYPE FIRST: its fact-check budget, Papa Tahibou TALL 2026-11-10)",
      "FORMAT CATALOGUE TO WRITE IN" in p0 and "HYPE FIRST" in p0 and "the Script Reaper prints this script's budget" in p0)

print("the described shot list")
S = json.load(open(G.SHOTS_P, encoding="utf-8"))
off = {o["name"]: o for o in F["official"]}
_pend = sorted(n for n, o in off.items() if o.get("moments") == "pending")      # (2026-11-16: a video added before its moments)
check(f"every pack video has its shot list - a video whose moments are still being described says so in farm.json (\"moments\": "
      f"\"pending\") and has none yet; its shot list in, the mark goes {_pend}", all((n in S["videos"]) != (n in _pend) for n in off))
allshots = [(n, s) for n, v in S["videos"].items() for s in v["shots"]]
check(f"{len(allshots)} moments, each with a time span inside its video",
      all(0 <= s["a"] < s["b"] <= off[n]["seconds"] + 1 for n, s in allshots))
check("each moment is described with tags", all(len(s.get("d", "")) >= 8 and s.get("tags") for _n, s in allshots))
check("violence is 0, 1 or 2; letterbox is [top, bottom]", all(s.get("violence", 0) in (0, 1, 2) and len(s.get("lb", [0, 0])) == 2 for _n, s in allshots))
check("moments do not overlap within a video", all(a["b"] <= b["a"] + 0.01 for v in S["videos"].values() for a, b in zip(v["shots"], v["shots"][1:])))
_ex6, _pl6 = ((S["videos"].get(n) or {}).get("shots") or [] for n in ("extended", "preload"))
check(f"the Extended Look ({len(_ex6)} moments) and Pre-Load Now ({len(_pl6)}) are described (2026-11-16): the whole video each, a long "
      "take in parts of ~6 s (none over 12 s), letterbox only where the picture has bars (Pre-Load Now's 60 / 60 px; on the Extended "
      "Look only its rating card and black screens), the leads and Vice City named where seen",
      len(_ex6) >= 300 and _ex6[0]["a"] == 0 and _ex6[-1]["b"] >= 1600 and len(_pl6) >= 20 and _pl6[-1]["b"] >= 29.9
      and max(s["b"] - s["a"] for s in _ex6) <= 12 and all(s.get("lb") == [60, 60] for s in _pl6)
      and all(s.get("text") or s.get("dark") for s in _ex6 if s.get("lb"))
      and sum("lucia" in (s.get("who") or []) for s in _ex6) >= 50 and sum(s.get("place") == "vice_city" for s in _ex6) >= 50)

print("matching words to moments")
check("filler words are dropped before and after stemming", G._toks("across inside the camera flies") == [])
check("synonyms meet: cops / chase -> police, yacht -> boat", set(G._toks("cops chase")) == {"police"} and G._toks("yacht") == ["boat"])
check("'parking' is a parking lot, never a forest (2026-11-16: it stemmed to park -> forest - the Extended Look's parking garages and "
      "lots met every forest line)", G._toks("parking garage") == ["parking", "garage"] and G._toks("the woods park") == ["forest", "forest"])
top = G.shots("Lucia prison jumpsuit", 3, gameplay=False)
check("'Lucia prison jumpsuit' finds Lucia in prison first", bool(top) and "lucia" in (top[0].get("who") or []) and "prison" in top[0]["d"].lower() + " ".join(top[0]["tags"]))
top = G.shots("airboat swamp", 3, gameplay=False)
check("'airboat swamp' finds the swamp", bool(top) and "swamp" in (top[0]["d"].lower() + " ".join(top[0]["tags"])))
L = G.shot_list(False)
idf = G._idf(L)
check("a rare word weighs more than a common one", idf["w"].get("airboat", 0) > idf["w"].get("city", 99))
txt = dict(L[0], text=True, d="ROCKSTAR GAMES PRESENTS title card", tags=["title", "logo"])
check("a title card loses to footage unless the line asks for a title",
      G._score(G._toks("rockstar city"), txt, idf=idf) < G._score(G._toks("title card"), txt, idf=idf))
check("a line about another GTA game never gets a GTA 6 shot; a line naming GTA 6 too does",
      G.other_game("In GTA 5, swapping your mask dropped a star.") and G.other_game("Franklin and Trevor in Los Santos")
      and not G.other_game("Confirmed in Trailer 2: a bald officer") and not G.other_game("GTA 5's cops were easy. GTA 6 shows more")
      and not G.other_game("Vice City is back in Leonida"))
check("a script request carries the official moments its topic can show", any("police" in G._moment_line(s).lower()
      for s in G.moments_for("GTA 6 police cops patrol car")))

print("trailer windows (the commentary fetch's clean-edge rule)")
ci = {"montage": [10.0, 11.0, 15.0], "black": []}
check("a long take: the clip starts inside it, no cut at all", G._window(ci, 20.0, 30.0, 3.85) == 20.1)
check("a short take between fast cuts: no clean window -> a still", G._window(ci, 10.0, 11.0, 3.85) is None)
check("a take whose seen edges are clean opens a trailer window", G._window({"montage": [5.0, 8.4], "black": []}, 5.0, 7.5, 2.0) is not None)
check("a black frame in view refuses the window", G._window({"montage": [5.0], "black": [7.0]}, 5.0, 8.0, 2.4) is None)

print("letterboxed pack moments keep their whole picture (bug mwjmxkk5)")
# (2026-11-16) Trailer 2 (2.22:1), the Launch trailer and Pre-Load Now (2.0:1) are wider than the video: place cut each moment by its
# own shots.json "lb", filled 16:9 (a fifth of the width gone) and the renderer punched in to 1.40 - the member's bench press lost
# both women and the weight plates. Now: the video's OWN measured bars cut away, its whole picture full-width over its own blurred
# copy (rushes.HFILL), the framing stored on the entry (every re-cut keeps it)
import numpy as _np                                                  # noqa: E402
import subprocess as _sp0                                            # noqa: E402
from studio import rushes as _RU                                     # noqa: E402


def _t(fn, default=None):
    """a check's value - the code before the fix has none of these: its error is said and the check FAILs (never a crash)"""
    try:
        return fn()
    except Exception as e:                                           # noqa: BLE001
        print(f"  ..   {type(e).__name__}: {str(e)[:160]}")
        return default


_rg = _np.random.default_rng(7)


def _lbf(top, bot, dark=None, w=1920, h=1080):
    """a gray test frame: a noisy picture, YouTube's flat black (16) in the bars, dark but textured rows [a, b) when asked"""
    g = _rg.integers(40, 220, size=(h, w)).astype(_np.uint8)
    g[:top] = 16
    g[h - bot:] = 16
    if dark:
        g[dark[0]:dark[1]] = _rg.integers(0, 60, size=(dark[1] - dark[0], w)).astype(_np.uint8)
    return g


def _gray(path, t=None, w=1920, h=1080):
    """one frame of a video (at t s) or a picture as gray rows (h x w) - None when it is not exactly w x h"""
    raw = _sp0.run(["ffmpeg", "-v", "error"] + (["-ss", f"{t:.3f}"] if t is not None else []) + ["-i", path, "-frames:v", "1", "-vf",
                    "format=gray", "-f", "rawvideo", "-"], capture_output=True, stdin=_sp0.DEVNULL).stdout
    return _np.frombuffer(raw, _np.uint8).reshape(h, w).astype(float) if len(raw) == w * h else None


def _psnr(a, b):
    mse = float(((a - b) ** 2).mean())
    return 99.0 if mse < 1e-9 else float(10 * _np.log10(255.0 ** 2 / mse))


def _blur_rows(g, a, b):
    """rows a..b-1 hold picture (the blur), never flat black: each row's 99th-percentile luma above 22 (the bar rule)"""
    return g is not None and bool((_np.percentile(g[a:b], 99, axis=1) > 22).all())


check("_bar_rows: the flat black rows from each edge are the bars (108 / 108), a 16:9 picture has none, dark but textured picture "
      "rows under a bar are picture (the dark moments whose shots.json 'lb' says 278)",
      _t(lambda: (tuple(G._bar_rows(_lbf(108, 108))), tuple(G._bar_rows(_lbf(0, 0))),
                  tuple(G._bar_rows(_lbf(108, 108, dark=(108, 300)))))) == ((108, 108), (0, 0), (108, 108)))
check("_median_bars: the median of each side - 3 dark frames (278) and an odd one (184) never move Trailer 2's 108; sides of 40 rows "
      "or less are no bars",
      _t(lambda: (G._median_bars([(108, 108)] * 12 + [(278, 108)] * 3 + [(184, 108)], 1080), G._median_bars([(30, 30)] * 5, 1080)))
      == ([108, 108], [0, 0]))
_lbd = tempfile.mkdtemp(prefix="g6lb_")
_lbsrc, _lbout, _vert = (os.path.join(_lbd, n) for n in ("lb.mp4", "hfill.mp4", "vert.mp4"))
_sp0.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=1920x864:r=30:d=2", "-vf", "pad=1920:1080:0:108:black", "-c:v",
          "libx264", "-preset", "ultrafast", "-crf", "16", "-pix_fmt", "yuv420p", _lbsrc], check=True, stdin=_sp0.DEVNULL)
_sp0.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=360x640:r=30:d=1", "-c:v", "libx264", "-preset", "ultrafast",
          "-pix_fmt", "yuv420p", _vert], check=True, stdin=_sp0.DEVNULL)
_vf3 = _t(lambda: _RU.entry_vf({"crop": "crop=iw:860:0:110,", "layout": "hfill"}, _lbsrc))
if _vf3:
    _sp0.run(["ffmpeg", "-v", "error", "-y", "-i", _lbsrc, "-an", "-vf", _vf3, "-c:v", "libx264", "-preset", "ultrafast", "-crf", "16",
              _lbout], check=True, stdin=_sp0.DEVNULL)
_o3, _s3 = (_gray(_lbout, 1.0), _gray(_lbsrc, 1.0)) if _vf3 else (None, None)
check("the composite (layout hfill): a letterboxed clip keeps its whole picture, full-width and where Rockstar's frame has it (rows "
      f"112-967 = the source's: {_o3 is not None and _s3 is not None and round(_psnr(_o3[112:968], _s3[112:968]), 1)} dB) over its own "
      "blurred copy - 1920x1080, the bands never black, no black hairline where they meet the picture",
      _o3 is not None and _s3 is not None and _psnr(_o3[112:968], _s3[112:968]) >= 30 and _blur_rows(_o3, 0, 101)
      and _blur_rows(_o3, 980, 1080) and _blur_rows(_o3, 100, 121) and _blur_rows(_o3, 960, 981))
_pb0 = getattr(G, "pack_bars", None)
_BARS = {"trailer2": {"w": 1920, "h": 1080, "bars": [108, 108]}, "trailer1": {"w": 1920, "h": 1080, "bars": [0, 0]},
         "wide": {"w": 1920, "h": 804, "bars": [0, 0]}}
G.pack_bars = lambda name, **k: json.loads(json.dumps(_BARS[name]))
try:
    _fits = _t(lambda: [tuple(G.pack_fit(dict({"src": "pack"}, **c))) for c in (
        {"v": "trailer2", "id": "trailer2:41.00", "lb": [106, 108]}, {"v": "trailer2", "id": "trailer2:106.10", "lb": [278, 108]},
        {"v": "trailer2", "id": "trailer2:9.00"}, {"v": "gp_x", "id": "gp_x:1.00", "src": "gameplay", "lb": [108, 108]},
        {"v": "trailer1", "id": "trailer1:17.50", "lb": [360, 360]}, {"v": "wide", "id": "wide:3.00"})])
    check("pack_fit: a Trailer 2 moment is cut by its VIDEO's bars + 2 rows (110 / 110) whatever its own lb says (106: a black hairline "
          "over the blur; 278: a dark moment's picture swallowed) and laid on its blurred copy; a moment shots.json gives no letterbox, "
          "My gameplay and a 16:9 video's title card (its 360 lb blew it up 3x) as filmed; a wide master with no bars: the blur, no cut "
          f"({_fits})",
          _fits == [("crop=iw:860:0:110,", "hfill"), ("crop=iw:860:0:110,", "hfill"), ("", ""), ("", ""), ("", ""), ("", "hfill")])
    _fits2 = _t(lambda: [tuple(G.pack_fit(dict({"src": "pack", "v": "trailer2"}, **c))) for c in (
        {"id": "trailer2:156.00", "lb": [182, 282], "text": True, "dark": True}, {"id": "trailer2:0.17", "lb": [244, 244], "text": True,
                                                                                  "dark": True},
        {"id": "trailer2:71.50", "lb": [108, 108], "text": True})])
    check("pack_fit (2026-11-16 review): a card on black (shots.json text + dark: the VI logo / date card, whose platform and legal "
          "lines sit in the letterbox rows; the ESRB card) as filmed - never cut by the bars nor laid on its blur (the logo's glow over "
          f"the band); a title over the picture keeps the whole picture on its blur ({_fits2})",
          _fits2 == [("", ""), ("", ""), ("crop=iw:860:0:110,", "hfill")])
    _old = {"gta6": "trailer2:41.00", "kind": "video", "file": "media/shot_1.mp4"}
    check("an official clip placed before the fix (no crop / layout on its entry) is cut again with its video's framing - the composite "
          "+ the crop clean_cuts then stores (it rebuilt it with the plain fill: the bars came back); a vertical clip keeps its blurred "
          "full-height layout, any other clip the plain fill",
          _t(lambda: _RU.entry_fit(_old) == ("crop=iw:860:0:110,", "hfill", True)
             and _RU.entry_vf(_old, _lbsrc) == "crop=iw:860:0:110," + _RU.HFILL
             and _RU.entry_vf(_old, _lbsrc, still=True) == "crop=iw:860:0:110," + _RU.hfill_vf(still=True)
             and _RU.entry_vf({"kind": "video"}, _vert) == _RU.vfill_vf() and _RU.entry_vf({"kind": "video"}, _lbsrc) == _RU.VF, False))
finally:
    if _pb0 is None:
        del G.pack_bars
    else:
        G.pack_bars = _pb0
    shutil.rmtree(_lbd, ignore_errors=True)

print("the GTA 6 styles' preview reels frame Rockstar's trailers like a member's video (2026-11-17, bug mwjmxkk5 follow-up)")
# (2026-11-17) the 7 GTA 6 Farm styles' demo() reels (library/style_pack/gta_*: python -m app.reaper preview gta_<name>) cut their
# official clips themselves - the bars off by their own lb numbers / crop tables, then scaled to cover 1920x1080: the picture's sides
# cut away (Trailer 2's bench press lost its plates), gta_doc even squashed the Launch trailer. gtakit.pack_vf frames a pack clip
# exactly as gta6.place frames that moment in a member's video, and every demo() cuts its official clips with it
import ast as _ast, glob as _glob, io as _io, tokenize as _tok         # noqa: E402
from studio import gtakit as _GK                                     # noqa: E402
_pb1 = G.pack_bars
G.pack_bars = lambda name, **k: {"w": 1920, "h": 1080, "bars": {"trailer2": [108, 108], "launch": [60, 60]}.get(name, [0, 0])}
_pv = lambda *a, **k: _GK.pack_vf(*a, **k)                          # noqa: E731
_HD = lambda vf: vf[:-len(_RU._TAIL)]                               # noqa: E731  (a filter without its fps / format tail)
try:
    check("pack_vf: Trailer 2 (bars 108 / 108: the bench press) and the Launch trailer (60 / 60: the beach) keep their whole width - "
          "their bars + 2 rows cut, the picture full-width over its own blurred copy (gta6.place's framing: pack_fit -> rushes.entry_vf)",
          _t(lambda: (_pv("trailer2", 38.42), _pv("launch", 54.55))) == ("crop=iw:860:0:110," + _RU.HFILL, "crop=iw:956:0:62," + _RU.HFILL))
    check("pack_vf: Trailer 1 (16:9, no bars) - nothing cut: the 16:9 fill of its 1920x1080 frame, no crop before it",
          _t(lambda: _pv("trailer1", 2.72)) == _RU.VF)
    check("pack_vf: a slow-down's setpts sits BEFORE the fps / format tail (blend: its frames blended, studio.shorts.cut_shot's slow "
          "passes); slow 1 = none",
          _t(lambda: (_pv("trailer2", 6.55, slow=2.2), _pv("trailer1", 6.63, slow=1.5, blend=True), _pv("launch", 54.55, slow=1.0)))
          == ("crop=iw:860:0:110," + _HD(_RU.HFILL) + ",setpts=2.2*PTS" + _RU._TAIL,
              _HD(_RU.VF) + ",setpts=1.5*PTS,framerate=fps=30" + _RU._TAIL, "crop=iw:956:0:62," + _RU.HFILL))
    _st = _t(lambda: (_pv("launch", 4.05, still=True), _pv("trailer1", 19.8, still=True), _pv("trailer2", 7.2, still=True, slow=2.0)))
    check("pack_vf: a still's filter (still=True) has no fps / format and no slow-down - the same framing",
          _st == ("crop=iw:956:0:62," + _RU.hfill_vf(still=True), _HD(_RU.VF), "crop=iw:860:0:110," + _RU.hfill_vf(still=True))
          and not any(w in x for x in _st for w in ("fps", "format", "setpts")))
    check("pack_vf: a card on black (Trailer 2's VI logo / date card at 156 s - its legal lines in the bar rows -, the Launch trailer's "
          "logo at 76.5 s) is never cut; a time no shots.json moment holds (Trailer 2 before 0.17 s) gets the video's own bars, never a "
          "side cut",
          _t(lambda: (_pv("trailer2", 156.0), _pv("launch", 76.5), _pv("trailer2", 0.05), _pv("trailer1", 0.0)))
          == (_RU.VF, _RU.VF, "crop=iw:860:0:110," + _RU.HFILL, _RU.VF))
finally:
    G.pack_bars = _pb1
_users, _bad = [], []
_tps = sorted(_glob.glob(os.path.join(ROOT, "library", "style_pack", "gta_*", "theme.py")))
for _tp in _tps:
    _sid, _src = os.path.basename(os.path.dirname(_tp)), open(_tp, encoding="utf-8").read()
    _ln = _src.splitlines()
    _cm = {k.start[0]: k.string for k in _tok.generate_tokens(_io.StringIO(_src).readline) if k.type == _tok.COMMENT}
    _body = [i + 1 for f in _ast.parse(_src).body if isinstance(f, _ast.FunctionDef) and "demo" in f.name   # demo() + its own cutter
             for i in range(f.lineno - 1, f.end_lineno)]                                                     # (gta_recap's _cut_demo)
    if any("pack_vf(" in _ln[n - 1] for n in _body):
        _users.append(_sid)
    for n in _body:
        x = _ln[n - 1]
        if "force_original_aspect_ratio=increase" in x or re.search(r"""fit=["']cover""", x) or (
                re.search(r"crop=|\.crop\(", x) and not re.search(r"\b20\d\d-\d\d-\d\d\b", _cm.get(n, "") + _cm.get(n - 1, ""))):
            _bad.append(f"{_sid}:{n}")
check(f"the 7 GTA 6 styles' demo() reels cut every official clip with gtakit.pack_vf ({len(_users)}: {_users}) - none frames a pack "
      "clip with force_original_aspect_ratio=increase, a cover fit or a crop of its own; a template's special crop (gta_doc's portrait "
      f"Lucia for its portrait slot) carries a dated comment saying why ({_bad[:6]})",
      len(_users) == len(_tps) >= 7 and not _bad)

print("the preview's camera treats Rockstar's trailer clips like a member's video (2026-11-17, bug mwjmxkk5 follow-up)")
# (2026-11-17) the first real render of gta_atlas: its clips were framed right (pack_vf), but the PREVIEW renderer cut them again -
# app.reaper _demo_plan wrote every demo clip {"platform": "demo"} with no "gta6", so hf_build gave it the plain video camera (1.04 ->
# 1.14, then the 1.28 -> 1.40 punch-in on a shot over ~5 s: the drive clip at x1.36-1.40 lost 13-14 % of the width each side and the
# picture's bottom 9-10 %) and a still the ordinary still moves. A clip / still pack_vf framed for its file (out=) carries its moment
# into the preview's sources ("gta6", + "hud" when the pack tags it): the camera a member's video gives that moment; a file it never
# framed stays "demo" as before
import contextlib as _ctl, types as _ty                              # noqa: E402
_CAM_ID = "zz_gta_cam_selftest"
_CAM_THEME = r'''
import os, shutil, subprocess
from studio import motion as M, gtakit as K
ID = "zz_gta_cam_selftest"
THEME = dict(M.THEMES[M.DEFAULT_THEME])
STYLE = {"plan": {}}
SRC = ""


def zz_gta_cam_selftest_tag(ctx, t0, dur, text="tag"):
    ctx.clip('<div class="zzt">' + M.esc(text) + '</div>', t0, dur, 10)


TEMPLATES = [zz_gta_cam_selftest_tag]


def _vf(out, video, t, **k):
    try:
        return K.pack_vf(video, t, out=out, **k)
    except TypeError:                                    # (the code before the fix has no out=: its framing alone)
        return K.pack_vf(video, t, **k)


def demo(hf):
    shutil.rmtree(hf, ignore_errors=True); os.makedirs(os.path.join(hf, "src"))

    def cut(name, d, vf, still=False):
        out = os.path.join(hf, "src", name)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", f"{d}", "-i", SRC, "-an", "-vf", vf(out)]
                       + (["-frames:v", "1", "-q:v", "2"] if still else ["-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p"])
                       + [out], check=True, stdin=subprocess.DEVNULL)
        return out
    drive = cut("drive.mp4", 4.5, lambda o: _vf(o, "trailer2", 27.38, slow=1.28))   # Rockstar's clip, slowed (gta_atlas's drive)
    lucia = cut("lucia.jpg", 1.0, lambda o: _vf(o, "trailer2", 63.15, still=True), still=True)   # a still of a trailer moment
    own = cut("own.mp4", 6.0, lambda o: "scale=1920:1080,fps=30,format=yuv420p")     # a clip the demo cut itself (never pack_vf)
    hud = cut("hud.mp4", 2.2, lambda o: _vf(o, "extended", 40.0))                     # a moment the pack tags HUD
    ctx = M.Ctx(hf, theme=ID)
    ctx.bg(drive, 0.0, 5.6, move="none")
    zz_gta_cam_selftest_tag(ctx, 0.0, 5.6, text="pack clip")
    ctx.bg(lucia, 5.6, 2.4, move="none")
    ctx.bg(own, 8.0, 5.6, move="none")
    ctx.bg(hud, 13.6, 2.0, move="none")
    open(os.path.join(hf, "index.html"), "w", encoding="utf-8").write(M.page(ctx, 15.6))
'''
_cd = tempfile.mkdtemp(prefix="g6cam_")
_cproj = os.path.join(ROOT, "projects", "_reapprev_" + _CAM_ID)
_csrc = os.path.join(_cd, "src.mp4")
_cmo0, _cpb0 = G.moment, G.pack_bars
G.pack_bars = lambda name, **k: {"w": 1920, "h": 1080, "bars": {"trailer2": [108, 108], "launch": [60, 60]}.get(name, [0, 0])}
G.moment = lambda ref, _m=_cmo0: ({"a": 39.0, "b": 42.0, "lb": [0, 0], "tags": ["hud", "minimap"], "video": "extended"}
                                  if str(ref).startswith("extended:") else _m(ref))
try:
    _ox = os.path.join(_cd, "x.jpg")
    check("pack_vf(out=...) records which official moment it framed that file for (gtakit.pack_cut: its \"gta6\", + \"hud\": true for "
          "a moment the pack tags HUD); the filter is the same with or without out=, and a file it never framed has none",
          _t(lambda: (_GK.pack_vf("trailer2", 63.15, still=True, out=_ox) == _GK.pack_vf("trailer2", 63.15, still=True),
                      _GK.pack_cut(_ox), _GK.pack_vf("extended", 40.0, out=_ox + ".mp4") == _GK.pack_vf("extended", 40.0),
                      _GK.pack_cut(_ox + ".mp4"), _GK.pack_cut(os.path.join(_cd, "y.jpg"))))
          == (True, {"gta6": "trailer2:63.15"}, True, {"gta6": "extended:40.0", "hud": True}, None))
    # (2026-11-17, review fixes) the calls are read as Python (ast), each style's demo() must have some: a line regex never saw a call
    # over several lines or with a call inside it, and a demo() with no pack_vf call at all passed (origin/main: 0 calls, "ok")
    _nout, _ncall = [], {}
    for _tp in _tps:
        _sid = os.path.basename(os.path.dirname(_tp))
        for _f in _ast.parse(open(_tp, encoding="utf-8").read()).body:
            if isinstance(_f, _ast.FunctionDef) and "demo" in _f.name:
                for _c in _ast.walk(_f):
                    _fn = _c.func if isinstance(_c, _ast.Call) else None
                    if (getattr(_fn, "attr", None) or getattr(_fn, "id", None)) == "pack_vf":
                        _ncall[_sid] = _ncall.get(_sid, 0) + 1
                        if not any(_k.arg == "out" for _k in _c.keywords):
                            _nout.append(f"{_sid}:{_c.lineno}")
    check(f"...and every pack_vf call of the 7 GTA 6 styles' demo() names the file it frames (out=): their preview knows each official "
          f"clip / still - every style's demo() has its calls, each read whole ({_ncall}; without out=: {_nout[:6]})",
          len(_ncall) == len(_tps) >= 7 and all(_ncall.values()) and not _nout)
    _sp0.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=30:d=7", "-c:v", "libx264", "-preset",
              "ultrafast", "-pix_fmt", "yuv420p", _csrc], check=True, stdin=_sp0.DEVNULL)
    _cmod = _ty.ModuleType(_CAM_ID)
    exec(compile(_CAM_THEME, f"<{_CAM_ID} theme.py>", "exec"), _cmod.__dict__)
    _cmod.SRC = _csrc
    from app import reaper as _RPc                                   # noqa: E402
    from studio import hf_build as _HBc                              # noqa: E402

    def _cam_build():
        with _ctl.redirect_stdout(_io.StringIO()):
            return _RPc._preview_build({"id": _CAM_ID}, _cmod, os.path.join(_cd, "hf"))
    _cpd, _cpv = _t(_cam_build, (None, {}))
    if not _cpd:
        print(f"  ..   the reel was not built: {(_cpv or {}).get('why')}")
    _creg = G._j(os.path.join(_cproj, "sources.json"), {}) or {}
    _cpage = open(os.path.join(_cpd, "index.html"), encoding="utf-8").read() if _cpd else ""
    _ce = lambda k: _creg.get(k) or {}                                                         # noqa: E731
    check("a demo reel's preview: its sources carry the moment of each clip / still pack_vf framed (Rockstar's clip \"trailer2:27.38\", "
          "its still \"trailer2:63.15\", a HUD moment with its own \"hud\": true) - the clip the demo cut itself stays {\"platform\": "
          f"\"demo\"}} exactly as before ({[_ce(k).get('gta6') for k in '1234']}, hud {[_ce(k).get('hud') for k in '1234']}, "
          f"{sorted(_ce('3'))})",
          _ce("1").get("gta6") == "trailer2:27.38" and _ce("2").get("gta6") == "trailer2:63.15" and _ce("2").get("kind") == "image"
          and _ce("4").get("gta6") == "extended:40.0" and [_ce(k).get("hud") for k in "1234"] == [None, None, None, True]
          and all(_ce(k).get("platform") == "demo" for k in "1234")
          and sorted(_ce("3")) == ["file", "from", "kind", "platform", "title", "to"])
    _ctag = lambda k: (re.search(r'<(?:video|img) id="s%s"[^>]*>' % k, _cpage) or [""])[0]   # noqa: E731
    _ccam = lambda k, js=None: [(float(a), float(b)) for a, b in re.findall(                     # noqa: E731
        r'tl\.fromTo\("#s%s",\{scale:([\d.]+)\},\{scale:([\d.]+),' % k, _cpage if js is None else js)]
    _cat = lambda k, n: float((re.search(r'\b%s="([\d.]+)"' % n, _ctag(k)) or [0, 0])[1])    # noqa: E731
    _cold = _t(lambda: _ccam(3, _HBc.motion_js("#s3", "video", _cat(3, "data-start"), _cat(3, "data-duration"))), [])
    check("...and hf_build gives them the camera a member's video gives that moment: data-cam=\"pack\" and ONE push 1.00 -> 1.06 over "
          f"the whole shot on the clip ({_ccam(1)}) and on the still ({_ccam(2)}), the HUD moment the 1.2 % drift ({_ccam(4)}); the "
          f"demo's own clip keeps the old camera, its 1.28 -> 1.40 punch-in included ({_ccam(3)})",
          _ctag(1).startswith("<video") and _ctag(2).startswith("<img") and _ctag(3).startswith("<video")
          and all('data-cam="pack"' in _ctag(k) for k in (1, 2, 4)) and "data-cam" not in _ctag(3)
          and _ccam(1) == _ccam(2) == [(1.0, 1.06)] and _ccam(4) == [(1.0, 1.012)] and _ccam(3) == _cold and (1.28, 1.4) in _cold)
    _cg0 = _gray(os.path.join(_cd, "hf", "src", "drive.mp4"), 2.0)
    _cps = [_psnr(_g, _cg0) for _g in (_gray(os.path.join(_cpd, "media", "s1.mp4"), 2.3 + _d) if _cpd else None
                                       for _d in (-1 / 30, 0.0, 1 / 30)) if _g is not None and _cg0 is not None]
    check("...and the page plays the demo's own cut of Rockstar's clip - its framing, its 1.28x slow-down, its timing; nothing cuts it "
          f"again from the pack media (the shot clip at 2.3 s = the demo's clip at 2.0 s: {max(_cps or [0.0]):.1f} dB)",
          max(_cps or [0.0]) >= 30)
finally:
    G.moment, G.pack_bars = _cmo0, _cpb0
    shutil.rmtree(_cd, ignore_errors=True)
    shutil.rmtree(_cproj, ignore_errors=True)

print("a demo() that holds a template over the cuts is a real render too; a reel of Rockstar's footage is a GTA 6 video (2026-11-17)")
# (2026-11-17, review fixes) gta_briefing's and gta_guide's demo() hold their caption / checklist / map / meter ... over the next cuts
# the way hf_build does (hold=gtakit.Hold.demo(...), dur = the held length): app.reaper _demo_record could not write a gtakit.Hold into
# the plan ("Object of type Hold is not JSON serializable"), every such call went into rec["bad"] and both reels stayed the demo's own
# page - the pack camera never reached their official clips. A Hold is recorded as the plan value hf_build resolves into it (the cuts
# it spans), the recorder's wrapper keeps the template's own attributes (a demo reads its hold_after - gta_reveal's stopped there), and
# a reel of Rockstar's official footage is a GTA 6 video (plan "gta6": gtakit.no_six had blanked gta_countdown's "GTA 6" chip). The
# full-frame templates that draw the shot's own footage push it at most 1.06, a member's push (gta_countdown_entry and gta_recap's
# shelf / eras pushed an official clip to 1.07)
_HOLD_ID = "zz_gta_hold_selftest"
_HOLD_THEME = r'''
import os, shutil, subprocess
from studio import motion as M, gtakit as K
ID = "zz_gta_hold_selftest"
THEME = dict(M.THEMES[M.DEFAULT_THEME])
STYLE = {"plan": {}}
SRC, PACK = "", True


def zz_gta_hold_selftest_held(ctx, t0, dur, text="held", hold=0):
    h = K.hold(hold, t0, dur)
    eid = ctx.clip('<div class="zzh">' + M.esc(text) + '</div>', t0, dur, 10)
    K.exit(ctx, "#" + eid, h, t0, dur)


zz_gta_hold_selftest_held.hold_after = 0.3
TEMPLATES = [zz_gta_hold_selftest_held]


def demo(hf):
    shutil.rmtree(hf, ignore_errors=True); os.makedirs(os.path.join(hf, "src"))
    ctx = M.Ctx(hf, theme=ID)
    for k in range(3):                                   # three takes of one official shot (or three of the demo's own)
        out = os.path.join(hf, "src", f"c{k}.mp4")
        vf = K.pack_vf("trailer2", 13.7 + k, out=out) if PACK else "scale=1920:1080,fps=30,format=yuv420p"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", "2.2", "-i", SRC, "-an", "-vf", vf, "-c:v", "libx264", "-preset",
                        "ultrafast", "-pix_fmt", "yuv420p", out], check=True, stdin=subprocess.DEVNULL)
        ctx.bg(out, 2.0 * k, 2.0, move="none")
    h = K.Hold.demo(0.0, [2.0], limit=4.0, after=zz_gta_hold_selftest_held.hold_after)   # (its own attribute, read in demo())
    zz_gta_hold_selftest_held(ctx, 0.0, h.dur, text="held over the cut", hold=h)
    open(os.path.join(hf, "index.html"), "w", encoding="utf-8").write(M.page(ctx, 6.0))
'''
_hd = tempfile.mkdtemp(prefix="g6hold_")
_hproj = os.path.join(ROOT, "projects", "_reapprev_" + _HOLD_ID)
_hmo0, _hpb0 = G.moment, G.pack_bars
G.pack_bars = lambda name, **k: {"w": 1920, "h": 1080, "bars": {"trailer2": [108, 108], "launch": [60, 60]}.get(name, [0, 0])}
try:
    _hsrc = os.path.join(_hd, "src.mp4")
    _sp0.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=30:d=3", "-c:v", "libx264", "-preset",
              "ultrafast", "-pix_fmt", "yuv420p", _hsrc], check=True, stdin=_sp0.DEVNULL)
    _hmod = _ty.ModuleType(_HOLD_ID)
    exec(compile(_HOLD_THEME, f"<{_HOLD_ID} theme.py>", "exec"), _hmod.__dict__)
    _hmod.SRC = _hsrc
    from app import reaper as _RPh                                   # noqa: E402
    from studio import motion as _Mh                                 # noqa: E402

    def _hold_build():
        with _ctl.redirect_stdout(_io.StringIO()):
            return _RPh._preview_build({"id": _HOLD_ID}, _hmod, os.path.join(_hd, "hf"))
    _hpd, _hpv = _t(_hold_build, (None, {}))
    if not _hpd:
        print(f"  ..   the reel was not built: {(_hpv or {}).get('why')}")
    _hplan = G._j(os.path.join(_hproj, "plan.json"), {}) or {}
    _hreg = G._j(os.path.join(_hproj, "sources.json"), {}) or {}
    _htp = ((_hplan.get("shots") or [{}])[0].get("template") or {})
    _hx = next((x for x in (_hpv or {}).get("templates") or [] if x.get("type") == "zz_gta_hold_selftest_held"), {})
    check("a demo() call with hold=gtakit.Hold.demo(...) (a template held over the next cut, as hf_build holds it) and its template's "
          "own hold_after read in demo(): the reel is a real render - the plan holds it over that 1 cut, hf_build draws it until "
          f"0.3 + 0.15 s after the cut, its clip gets its official moment ({(_hpv or {}).get('through')}, hold {_htp.get('hold')!r}, "
          f"drawn {_hx.get('reel')}-{_hx.get('end')} s, {(_hreg.get('1') or {}).get('gta6')})",
          bool(_hpd) and (_hpv or {}).get("through") == "hf_build" and _htp.get("hold") == 1 and abs(float(_hx.get("end") or 0) - 2.45) < 0.02
          and (_hreg.get("1") or {}).get("gta6") == "trailer2:13.7")
    _hmod.PACK = False
    _hplan2 = _t(lambda: _RPh._demo_plan({"id": _HOLD_ID}, _hmod, _RPh._demo_record(_hmod, os.path.join(_hd, "hf2")),
                                         os.path.join(_hd, "hf2"))[0], {}) or {}
    check("...a reel of Rockstar's official footage is a GTA 6 video (plan \"gta6\": its chips may name GTA 6 - studio.gta6.six_video); "
          f"a reel of the demo's own clips decides nothing ({_hplan.get('gta6')!r}, {_t(lambda: G.six_video(_hplan, []))!r}; "
          f"{_hplan2.get('gta6')!r})",
          _hplan.get("gta6") is True and _t(lambda: G.six_video(_hplan, [])) is True and bool(_hplan2.get("shots")) and "gta6" not in _hplan2)

    def _pushes(fn, *a, **k):
        cx = _Mh.Ctx(os.path.join(_hd, f"push_{fn.__name__}", "hf"), theme=fn.__name__.split("_")[0] + "_" + fn.__name__.split("_")[1])
        with _ctl.redirect_stdout(_io.StringIO()):
            fn(cx, 1.0, 3.05, *a, bg=_hsrc, **k)
        return [float(b) for b in re.findall(r'tl\.fromTo\("#[\w-]+ (?:\.gcfoot > \*|\.rcp-sbgi)",\{scale:[\d.]+\},\{scale:([\d.]+),',
                                                "".join(cx.js))]
    _hpu = {n: _t(lambda n=n, a=a: _pushes(getattr(_Mh, n), *a), []) for n, a in (("gta_countdown_entry", (3, "a title")),
                                                                                ("gta_recap_shelf", ()), ("gta_recap_eras", ()))}
    check(f"the camera rule on the templates that draw the shot's own footage full-frame: a push of at most 1.06, a member's ({_hpu})",
          all(v and max(v) <= 1.06 + 1e-9 for v in _hpu.values()))
finally:
    G.moment, G.pack_bars = _hmo0, _hpb0
    shutil.rmtree(_hd, ignore_errors=True)
    shutil.rmtree(_hproj, ignore_errors=True)

print("placement on a plan (needs the pack on this PC)")
if not all(o["file"] for o in G.pack() if o["name"] in ("trailer1", "trailer2")):   # (2026-11-16: its lines need the trailers' moments - a PC
    print("  skip: the trailers are not on this PC (python -m studio.gta6 pack download)")   # with only Pre-Load Now / the Extended Look skips)
else:
    slug = "_gta6_selftest"
    pdir = os.path.join(ROOT, "projects", slug)
    shutil.rmtree(pdir, ignore_errors=True); os.makedirs(pdir)
    lines = [("gunfight shooting police officers", ["GTA 6 police shootout gun"], "a police shootout"),
             ("Lucia sits in an orange prison jumpsuit.", ["GTA 6 trailer Lucia prison"], "Lucia in an orange prison jumpsuit"),
             ("Today's biggest GTA 6 news report.", ["GTA 6 news report article"], "a news article"),
             ("An airboat skims through the Grassrivers swamp.", ["GTA 6 Grassrivers airboat swamp"], "an airboat in the swamp")]
    words, shots_ = [], []
    for i, (txt_, q, m) in enumerate(lines):
        t0 = i * 3.4
        ws = txt_.split()
        words += [{"w": w, "s": round(t0 + k * 3.0 / len(ws), 2), "e": round(t0 + (k + 1) * 3.0 / len(ws), 2)} for k, w in enumerate(ws)]
        shots_.append({"id": i + 1, "start": t0, "kind": "video", "queries": q, "must_show": m, "overlays": []})
    json.dump({"duration": 13.4, "words": words}, open(os.path.join(pdir, "words.json"), "w"))
    json.dump({"theme": "gamehype", "shots": shots_}, open(os.path.join(pdir, "plan.json"), "w"))
    picks = G.place(slug, dry=True, say=lambda *a, **k: None)
    sl = {s["id"]: s for s in G.shot_list(True, True)}
    check("GTA lines get a moment, the news line is left to fetch", "3" not in picks and {"2", "4"} <= set(picks))
    check("never a violent moment in the first 7 seconds", "1" not in picks or not sl[picks["1"][3]["id"]].get("violence"))
    check("Lucia's line gets Lucia", "2" in picks and "lucia" in (picks["2"][3].get("who") or []))
    check("one moment is used once", len({v[3]["id"] for v in picks.values()}) == len(picks))
    got = G.place(slug, say=lambda *a, **k: None)
    reg = json.load(open(os.path.join(pdir, "sources.json"), encoding="utf-8"))
    check("every placed shot has its media file", all(os.path.exists(os.path.join(pdir, reg[k]["file"])) for k in got))
    check("...credited to Rockstar Games with the trailer link", all(reg[k]["channel"] == "Rockstar Games" and "youtube.com/watch" in reg[k]["url"] for k in got))
    vids = [reg[k]["file"] for k in got if reg[k]["kind"] == "video"]
    import subprocess
    check("a placed video clip carries no sound (the game's radio is licensed)",
          all(not subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0",
                                  os.path.join(pdir, f)], capture_output=True, text=True).stdout.strip() for f in vids))
    plan2 = json.load(open(os.path.join(pdir, "plan.json"), encoding="utf-8"))
    check("the plan's shot kind follows what was cut (video / image)", all(next(s for s in plan2["shots"] if str(s["id"]) == k)["kind"] == reg[k]["kind"] for k in got))
    again = G.place(slug, dry=True, say=lambda *a, **k: None)
    check("placing again leaves the shots that have footage alone", not again)
    forced = G.place(slug, dry=True, force=True, say=lambda *a, **k: None)
    check("--force re-places every line on its own best moment again (its old moments are free, not 'used')",
          {k: v[3]["id"] for k, v in forced.items()} == {k: v[3]["id"] for k, v in picks.items()})
    shutil.rmtree(pdir, ignore_errors=True); os.makedirs(pdir)
    other = [("Elden Ring's map hides a whole second world.", ["Elden Ring map"], "the Elden Ring map"),
             ("The boss fight everyone talks about.", ["Elden Ring boss fight"], "a boss fight"),
             ("A dragon on the castle wall.", ["Elden Ring dragon castle"], "a dragon on a castle"),
             ("And the ending nobody expected.", ["Elden Ring ending"], "the ending")]
    words = [{"w": w, "s": i * 3.4 + k * 0.3, "e": i * 3.4 + k * 0.3 + 0.3} for i, (t_, q, m) in enumerate(other) for k, w in enumerate(t_.split())]
    json.dump({"duration": 13.4, "words": words}, open(os.path.join(pdir, "words.json"), "w"))
    json.dump({"theme": "gamehype", "shots": [{"id": i + 1, "start": i * 3.4, "kind": "video", "queries": q, "must_show": m, "overlays": []}
                                              for i, (t_, q, m) in enumerate(other)]}, open(os.path.join(pdir, "plan.json"), "w"))
    check("a Game Hype video about ANOTHER game is not a GTA 6 video (the page job skips it)", not G.wants(slug))
    check("...and place() puts no GTA shot on its lines", not G.place(slug, dry=True, say=lambda *a, **k: None))
    shutil.rmtree(pdir, ignore_errors=True); os.makedirs(pdir)
    vs = [("Here is every police moment in GTA 6.", ["GTA 6 trailer police cruiser officer"], "GTA 6 police", "video"),
          ("In GTA 5, the cops gave up fast.", ["GTA 5 police chase"], "GTA 5 police", "video"),
          ("Confirmed in Trailer 2: from a driver's seat, a police cruiser and an officer near a mural wall.",
           ["GTA 6 Trailer 2 police cruiser mural wall driver seat"], "Trailer 2 cruiser and officer by a mural wall", "video"),
          ("How many cars come for you is a guess.", ["GTA 6 Trailer 2 police cruiser mural still"], "Trailer 2 police cruiser near the mural wall", "image")]
    words = [{"w": w, "s": 8 + i * 5 + k * 0.3, "e": 8 + i * 5 + k * 0.3 + 0.3} for i, (t_, *_r) in enumerate(vs) for k, w in enumerate(t_.split())]
    json.dump({"duration": 28.0, "words": words}, open(os.path.join(pdir, "words.json"), "w"))
    json.dump({"theme": "gta_countdown", "gta6": True, "shots": [{"id": i + 1, "start": 8 + i * 5, "kind": kd, "queries": q, "must_show": m,
               "overlays": []} for i, (t_, q, m, kd) in enumerate(vs)]}, open(os.path.join(pdir, "plan.json"), "w"))
    pk = G.place(slug, dry=True, say=lambda *a, **k: None)
    check("a GTA 5 line never gets a GTA 6 shot (a 5 vs 6 list: the footage search finds GTA 5's own trailers)", "2" not in pk)
    check("best match first: the line that names a moment exactly gets it, not an earlier line that half matches it",
          "3" in pk and "mural" in pk["3"][3].get("d", "").lower() and ("1" not in pk or pk["1"][3]["id"] != pk["3"][3]["id"]))
    check("a freeze-frame: the still right after may show the same moment again (a later frame), nowhere else - the clip line plays "
          "it whichever of the two scores higher (2026-11-16: the Extended Look's word weights put the still first)",
          "4" in pk and pk["4"][3]["id"] == pk["3"][3]["id"] and pk["4"][5] and not pk["3"][5])
    shutil.rmtree(pdir, ignore_errors=True)
    # ---- (2026-11-16, bug mwjmxkk5) the pack's own letterbox, measured once per video file; place lays a letterboxed trailer's whole
    #      picture on its blurred copy and stores the framing on the entry; place --recut brings a video placed before that to it
    _cat0, _run0, _calls = G.CAT_D, subprocess.run, []
    G.CAT_D = tempfile.mkdtemp(prefix="g6bars_")                     # (a fresh bars.json, measured here - this PC's own is kept)

    def _count(cmd, *a, **k):
        if isinstance(cmd, (list, tuple)) and cmd and os.path.basename(str(cmd[0])).lower().startswith(("ffmpeg", "ffprobe")):
            _calls.append(os.path.basename(str(cmd[0])))
        return _run0(cmd, *a, **k)
    try:
        _b2, _b1 = _t(lambda: G.pack_bars("trailer2")), _t(lambda: G.pack_bars("trailer1"))
        _bp = _t(lambda: G.pack_bars("preload")) if os.path.exists(os.path.join(G.MEDIA_D, "preload.mp4")) else {"bars": [60, 60]}
        subprocess.run = _count
        _again = _t(lambda: [G.pack_bars(n)["bars"] for n in ("trailer2", "trailer1")])
        subprocess.run = _run0
        _bj = G._j(os.path.join(G.CAT_D, "bars.json"), {}) or {}
        check("pack_bars: each video's own letterbox, measured on its frames - Trailer 2 108 / 108, Pre-Load Now 60 / 60, Trailer 1 none "
              f"({[(x or {}).get('bars') for x in (_b2, _bp, _b1)]}); kept per file version in bars.json, a second call decodes nothing "
              f"({_calls or 'no ffmpeg call'})",
              (_b2 or {}).get("bars") == [108, 108] and (_bp or {}).get("bars") == [60, 60] and (_b1 or {}).get("bars") == [0, 0]
              and _again == [[108, 108], [0, 0]] and not _calls
              and (_bj.get("trailer2") or {}).get("size") == os.path.getsize(os.path.join(G.MEDIA_D, "trailer2.mp4")))
    finally:
        subprocess.run = _run0
        shutil.rmtree(G.CAT_D, ignore_errors=True)
        G.CAT_D = _cat0
    # ---- (2026-11-16 review) Trailer 2's VI logo / date card (trailer2:156.00, a card on black) puts its platform and legal lines in
    #      the letterbox rows from 161.75 s: placed as filmed - never cut by the bars nor laid on its blur (the logo's purple glow over
    #      the top band); one placed by the fix's first version is put back so by place --recut
    _vs = "_gta6_vicard_selftest"
    _vd = os.path.join(ROOT, "projects", _vs)
    _T2 = os.path.join(G.MEDIA_D, "trailer2.mp4")
    shutil.rmtree(_vd, ignore_errors=True); os.makedirs(_vd)
    _SV = ["The neon logo glows on the black screen.", "Then the date comes up with every console listed."]
    _wv, _tv, _shv = [], 0.0, []
    for _i, _s in enumerate(_SV):
        _shv.append({"id": _i + 1, "start": round(_tv, 2), "kind": "video", "queries": ["q"], "must_show": "x", "overlays": []})
        for _x in _s.split():
            _wv.append({"w": _x, "s": round(_tv, 2), "e": round(_tv + 0.3, 2)}); _tv += 0.4
        _tv += 0.6
    json.dump({"duration": round(_tv, 2), "words": _wv}, open(os.path.join(_vd, "words.json"), "w"))
    json.dump({"style": "gta_countdown", "gta6": True, "shots": _shv}, open(os.path.join(_vd, "plan.json"), "w"))
    open(os.path.join(_vd, "script.md"), "w", encoding="utf-8").write(
        "# T\n## SCRIPT\n" + " ".join(_SV) + "\n## SHOTS\n" + "".join(f"{_i + 1} | ON SCREEN: shot {_i + 1} | SOURCE: pack trailer2:156.00\n"
                                                                     for _i in range(len(_SV))) + "## BEATS\n0 | a | b | c\n")
    _vf = lambda e: (_gray(os.path.join(_vd, e.get("file") or "-")), _gray(_T2, float(e.get("from") or 0)))
    _p99 = lambda g: float(_np.percentile(g[:110], 99)) if g is not None else 999.0          # the top band (rows 0-109)
    _lgl = lambda g: float(g[990:1053].max()) if g is not None else 0.0                        # the platform + legal lines
    _ps = lambda g, s: round(_psnr(g[960:], s[960:]), 1) if g is not None and s is not None else 0.0
    try:
        _t(lambda: G.place(_vs, say=lambda *a, **k: None))
        _rv = G._j(os.path.join(_vd, "sources.json"), {}) or {}
        _v1, _v2 = _rv.get("1") or {}, _rv.get("2") or {}
        (_a1, _s1), (_a2, _s2) = _vf(_v1), _vf(_v2)
        check("the VI logo / date card (trailer2:156.00) placed as filmed: no crop, no layout; the still at "
              f"{_v2.get('from')} s keeps its platform and legal lines (rows 990-1052: {_lgl(_a2):.0f}, the source {_lgl(_s2):.0f}; "
              f"rows 960-1079 {_ps(_a2, _s2)} dB) and its top band stays black - no glow ({_p99(_a1):.0f} / {_p99(_a2):.0f}, the "
              f"source {_p99(_s1):.0f})",
              [_v1.get("gta6"), _v2.get("gta6")] == ["trailer2:156.00"] * 2 and _v1.get("kind") == _v2.get("kind") == "image"
              and _v1.get("crop") == "" and _v2.get("crop") == "" and "layout" not in _v1 and "layout" not in _v2
              and float(_v2.get("from") or 0) >= 161.8 and _lgl(_s2) > 150 and _lgl(_a2) > 150 and _ps(_a2, _s2) >= 30
              and _p99(_a1) <= 22 and _p99(_a2) <= 22)
        if _v2.get("file"):                                # (placed by the fix's first version: cut by the bars, on its blur)
            _sp0.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{float(_v2['from']):.2f}", "-i", _T2, "-frames:v", "1", "-vf",
                      _RU.entry_vf({"crop": "crop=iw:860:0:110,", "layout": "hfill"}, _T2, still=True), "-q:v", "2",
                      os.path.join(_vd, _v2["file"])], check=True, stdin=_sp0.DEVNULL)
            json.dump(dict(_rv, **{"2": dict(_v2, crop="crop=iw:860:0:110,", layout="hfill")}),
                      open(os.path.join(_vd, "sources.json"), "w", encoding="utf-8"), indent=1)
        _gv = _t(lambda: G.recut(_vs, say=lambda *a, **k: None)) or {}
        _v3 = (G._j(os.path.join(_vd, "sources.json"), {}) or {}).get("2") or {}
        _a3 = _vf(_v3)[0] if _v3.get("file") else None
        check(f"...one placed by the fix's first version (cut by the bars, on its blur): place --recut puts it back as filmed ({_gv}, "
              f"its legal lines {_lgl(_a3):.0f}, {_ps(_a3, _s2)} dB)",
              _gv.get("recut") == ["2"] and _v3.get("crop") == "" and "layout" not in _v3 and _lgl(_a3) > 150 and _ps(_a3, _s2) >= 30)
        # (2026-11-16, final check) the render's camera: the card's last legal line sits at rows 1041-1052 - the 1.06 push (origin
        # 50 % 35 %) leaves every row past 1040 under the frame's bottom edge by the shot's end; hf_build's camera for each entry here
        from studio import gtakit as _GKv, hf_build as _HBv
        _end = lambda e: max([float(x) for x in re.findall(r"\{scale:([\d.]+),duration", _HBv.motion_js(
            "#s2", "hud" if _GKv.hud_whole(e) else "pack" if _GKv.pack_moment(e) else "video", 0.0, 5.0))] or [1.0])
        _low = lambda e: 0.35 * 1080 + 0.65 * 1080 / _end(e)   # (the last source row still on screen at the camera's end)
        check("...and its camera keeps the whole card on screen to the shot's end: the entries carry their own \"hud\": true - the "
              "1.2 % drift, never the 1.06 push that slid its last legal line (rows 1041-1052) under the frame's bottom edge (x"
              f"{_end(_v2):g}: source rows to {_low(_v2):.0f} on screen; after --recut x{_end(_v3):g})",
              all(_x.get("hud") is True and _low(_x) >= 1053 for _x in (_v1, _v2, _v3)))
    finally:
        shutil.rmtree(_vd, ignore_errors=True)
    # ---- (2026-11-16 review) a trailer window clean_cuts moved inside its clip (its seen edges held a cut once the shot got shorter):
    #      its entry's from / to move with it - place --recut cuts it again THERE; one moved before that (its old from / to) is
    #      checked again by --recut on the shot's length now (clean_cuts' rule): never the cut back at its edge
    from studio import clean_cuts as _CC
    _ms = "_gta6_montage_selftest"
    _md = os.path.join(ROOT, "projects", _ms)
    shutil.rmtree(_md, ignore_errors=True); os.makedirs(os.path.join(_md, "media"))
    json.dump({"subject": "GTA 6", "gta6": True, "shots": [{"id": _i + 1, "start": _st, "kind": "video" if _i == 2 else "image",
               "queries": ["q"], "must_show": "x", "overlays": []} for _i, _st in enumerate((0.0, 2.5, 5.0, 7.2, 9.5))]},
              open(os.path.join(_md, "plan.json"), "w"))
    json.dump({"duration": 11.6, "words": [{"w": "x", "s": 0.0, "e": 0.3}]}, open(os.path.join(_md, "words.json"), "w"))
    _e3 = {"platform": "youtube", "title": "Grand Theft Auto VI Trailer 2", "channel": "Rockstar Games", "gta6": "trailer2:18.83",
           "file": "media/shot_3.mp4", "kind": "video", "from": 18.45, "to": 22.15, "montage": True}   # (placed before the fix)
    _sp0.run(["ffmpeg", "-v", "error", "-y", "-ss", "18.45", "-i", _T2, "-t", "3.70", "-an", "-vf", _RU.VF, "-c:v", "libx264", "-preset",
              "ultrafast", "-pix_fmt", "yuv420p", os.path.join(_md, "media", "shot_3.mp4")], check=True, stdin=_sp0.DEVNULL)
    json.dump({"3": _e3}, open(os.path.join(_md, "sources.json"), "w"), indent=1)
    _pl3 = 7.2 - 5.0 + 0.45                                # (clean_cuts' seen length of shot 3: to the next shot + 0.45 s)

    def _dirty(e):
        """the shot's SEEN view (its clip from 0.3 s, as rendered) holds a cut at its edges / a black frame (clean_cuts' rule)"""
        c = os.path.join(_md, e.get("file") or "-")
        sc = _CC.scores(c, 0.3, _pl3)
        return _CC.montage_dirty([x + 0.3 for x in _CC.montage_times(sc, _CC.drift_times(c, 0.3, _pl3))],
                                 [x + 0.3 for x in _CC.black_times(sc)], 0.3, _pl3)
    _cwd0 = os.getcwd()
    try:
        os.chdir(ROOT)                                     # (clean_cuts reads projects/<slug> from the tool folder)
        _d0 = _t(lambda: _dirty(_e3))
        _f1 = _t(lambda: _CC.run(_ms, apply=True)) or ([], [])
        _e3b = (G._j(os.path.join(_md, "sources.json"), {}) or {}).get("3") or {}
        _k = float(_f1[0][0][2]) if _f1[0] else 0.0
        check(f"clean_cuts moves a dirty trailer window inside its clip ({_d0} -> {_f1[0]}) AND its entry with it: from "
              f"{_e3['from']} -> {_e3b.get('from')}, to {_e3b.get('to')} - its seen view clean",
              _d0 is True and len(_f1[0]) == 1 and _k >= 0.1 and abs(float(_e3b.get("from") or 0) - (18.45 + _k)) < 0.011
              and float(_e3b.get("from") or 0) < float(_e3b.get("to") or 0) <= 22.15 + 1e-6 and _t(lambda: _dirty(_e3b)) is False)
        json.dump({"3": dict(_e3b, **{"from": 18.45, "to": 22.15})}, open(os.path.join(_md, "sources.json"), "w"), indent=1)
        _g3 = _t(lambda: G.recut(_ms, say=lambda *a, **k: None)) or {}
        _e3c = (G._j(os.path.join(_md, "sources.json"), {}) or {}).get("3") or {}
        _f2 = _t(lambda: _CC.run(_ms, apply=False)) or ([None], [])
        check("place --recut of a window clean_cuts moved before the fix (its old from / to): its whole picture, cut again with clean "
              f"seen edges on the shot's length now - from {_e3c.get('from')}, nothing left for clean_cuts to move ({_f2[0]})",
              _g3.get("recut") == ["3"] and _e3c.get("layout") == "hfill" and float(_e3c.get("from") or 0) >= 18.55
              and _t(lambda: _dirty(_e3c)) is False and not _f2[0] and not _f2[1])
    finally:
        os.chdir(_cwd0)
        shutil.rmtree(_md, ignore_errors=True)
    if not os.path.exists(os.path.join(G.MEDIA_D, "extended.mp4")):
        print("  skip: the Extended Look is not on this PC - the whole-picture place / --recut checks need its HUD moment")
    else:
        _ws = "_gta6_wholepic_selftest"
        _wd = os.path.join(ROOT, "projects", _ws)
        _S8 = ["Jason pushes the heavy barbell on the beach.", "An old man in sunglasses waves.",
               "A dark sedan climbs the sunny overpass downtown.", "Two tattooed men with gold chains stare."]
        _I8 = ["trailer2:41.00", "trailer2:13.67", "extended:770.03", "trailer1:30.00"]   # the bench still, a 5.2 s take, HUD, 16:9
        shutil.rmtree(_wd, ignore_errors=True); os.makedirs(_wd)
        _w8, _t8, _sh8 = [], 0.0, []
        for _i, _s in enumerate(_S8):                                   # (gta6_cues_selftest's project(): a ## SHOTS row per sentence)
            _sh8.append({"id": _i + 1, "start": round(_t8, 2), "kind": "video", "queries": ["q"], "must_show": "x", "overlays": []})
            for _x in _s.split():
                _w8.append({"w": _x, "s": round(_t8, 2), "e": round(_t8 + 0.3, 2)}); _t8 += 0.4
            _t8 += 0.6
        json.dump({"duration": round(_t8, 2), "words": _w8}, open(os.path.join(_wd, "words.json"), "w"))
        json.dump({"style": "gta_countdown", "gta6": True, "shots": _sh8}, open(os.path.join(_wd, "plan.json"), "w"))
        open(os.path.join(_wd, "script.md"), "w", encoding="utf-8").write(
            "# T\n## SCRIPT\n" + " ".join(_S8) + "\n## SHOTS\n" + "".join(f"{_i + 1} | ON SCREEN: shot {_i + 1} | SOURCE: pack {_m}\n"
                                                                         for _i, _m in enumerate(_I8)) + "## BEATS\n0 | a | b | c\n")
        _T2 = os.path.join(G.MEDIA_D, "trailer2.mp4")
        _HF8 = {"layout": "hfill", "crop": "crop=iw:860:0:110,"}

        def _still_vs_src(e):
            """(whole rows 112-967, its 61 left columns, its 60 right columns) PSNR of a Trailer 2 still against the frame it shows"""
            a, b = _gray(os.path.join(_wd, e.get("file") or "-")), _gray(_T2, float(e.get("from") or 0))
            if a is None or b is None:
                return (0.0, 0.0, 0.0), a
            return tuple(round(_psnr(a[112:968, c0:c1], b[112:968, c0:c1]), 1) for c0, c1 in ((0, 1920), (0, 61), (1860, 1920))), a

        def _clip_vs_src(e, src):
            """the clip's middle frame against the source frames around that moment -> the best PSNR of rows 112-967"""
            a0, tm = float(e.get("from") or 0), round((float(e.get("to") or 0) - float(e.get("from") or 0)) / 2, 3)
            c = _gray(os.path.join(_wd, e.get("file") or "-"), tm)
            ss = [_gray(src, a0 + tm + k / 30) for k in (-1, 0, 1)]
            return round(max([_psnr(c[112:968], s[112:968]) for s in ss if s is not None and c is not None] or [0.0]), 1)
        try:
            G.place(_ws, say=lambda *a, **k: None)
            _r8 = json.load(open(os.path.join(_wd, "sources.json"), encoding="utf-8"))
            _e = [_r8.get(str(_i)) or {} for _i in (1, 2, 3, 4)]
            _pb, _im1 = _still_vs_src(_e[0])
            _pc = _clip_vs_src(_e[1], _T2)
            check("place: both Trailer 2 shots framed whole, the entry storing it (layout hfill, the video's crop); the bench still keeps "
                  f"Rockstar's whole frame where it was, both edges too (the fill cut 192 columns a side: the women, the gold plate) - rows "
                  f"112-967 whole / left / right {_pb} dB - over its blurred copy; the clip's middle frame the same ({_pc} dB)",
                  [_x.get("gta6") for _x in _e] == _I8 and all(_e[_i].get(k) == v for _i in (0, 1) for k, v in _HF8.items())
                  and _e[0].get("kind") == "image" and _e[1].get("kind") == "video" and min(_pb) >= 30 and _blur_rows(_im1, 0, 101)
                  and _pc >= 30)
            _t1 = _gray(os.path.join(_wd, _e[3].get("file") or "-"))
            _t1s = _gray(os.path.join(G.MEDIA_D, "trailer1.mp4"), float(_e[3].get("from") or 0))
            check("...the Extended Look's HUD moment (a clip) carries its OWN \"hud\": true - never called gameplay - and no layout (16:9); "
                  "the Trailer 1 still has no layout and is framed as before",
                  _e[2].get("hud") is True and "layout" not in _e[2] and _e[2].get("kind") == "video" and "layout" not in _e[3]
                  and _e[3].get("kind") == "image" and _t1 is not None and _t1s is not None and _psnr(_t1, _t1s) >= 30)
            # a video placed before the fix: no crop / layout / hud on its entries, its files cut with the old fill (each moment's lb)
            _OLD = lambda lb: (f"crop=iw:ih*{(1080 - lb[0] - lb[1]) / 1080:.4f}:0:ih*{lb[0] / 1080:.4f},"
                               if lb and lb[0] > 40 and lb[1] > 40 else "")
            _FILL = "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080"
            _pre = {}
            for _i, _x in enumerate(_e, 1):
                _m = G.moment(_x["gta6"])
                _src, _f = os.path.join(G.MEDIA_D, _m["video"] + ".mp4"), os.path.join(_wd, _x["file"])
                if _x["kind"] == "video":
                    _sp0.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{float(_x['from']):.2f}", "-i", _src, "-t",
                              f"{float(_x['to']) - float(_x['from']):.2f}", "-an", "-vf", _OLD(_m.get("lb")) + _FILL + ",fps=30,format=yuv420p",
                              "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", _f], check=True, stdin=_sp0.DEVNULL)
                else:
                    _sp0.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{float(_x['from']):.2f}", "-i", _src, "-frames:v", "1", "-vf",
                              _OLD(_m.get("lb")) + _FILL, "-q:v", "2", _f], check=True, stdin=_sp0.DEVNULL)
                _pre[str(_i)] = {k: v for k, v in _x.items() if k not in ("crop", "layout", "hud")}
            json.dump(dict(_r8, **_pre), open(os.path.join(_wd, "sources.json"), "w", encoding="utf-8"), indent=1)
            _snap = lambda: {k: (os.path.getsize(os.path.join(_wd, v["file"])), os.path.getmtime(os.path.join(_wd, v["file"])))
                             for k, v in _pre.items()}
            _s0 = _snap()
            _d9 = _t(lambda: G.recut(_ws, dry=True, say=lambda *a, **k: None))
            check("place --recut --dry: names the two Trailer 2 shots placed before the fix, cuts and writes nothing",
                  isinstance(_d9, dict) and _d9.get("recut") == ["1", "2"] and _snap() == _s0
                  and json.load(open(os.path.join(_wd, "sources.json"), encoding="utf-8")) == dict(_r8, **_pre))
            _say9 = []
            _g9 = _t(lambda: G.recut(_ws, say=lambda *a, **k: _say9.append(" ".join(map(str, a)))))
            _r9 = json.load(open(os.path.join(_wd, "sources.json"), encoding="utf-8"))
            _pb9, _im9 = _still_vs_src(_r9.get("1") or {})
            _pc9 = _clip_vs_src(_r9.get("2") or {}, _T2)
            check("place --recut: exactly the Trailer 2 shots cut again at their own from / to (the same moment, nothing matched again) - "
                  f"now the whole picture on its blur ({_pb9} dB, clip {_pc9} dB) - their framing and the HUD flag written, the 16:9 "
                  f"shots' files left as they were; it ends with the shot ids and 'render the video again' ({_say9[-1:]})",
                  isinstance(_g9, dict) and _g9.get("recut") == ["1", "2"] and _g9.get("keys") == ["3", "4"]
                  and all(_r9[k]["from"] == _pre[k]["from"] and _r9[k]["to"] == _pre[k]["to"] for k in _pre)
                  and all(_r9[k].get(x) == v for k in ("1", "2") for x, v in _HF8.items()) and _r9["3"].get("hud") is True
                  and "layout" not in _r9["3"] and "layout" not in _r9["4"] and min(_pb9) >= 30 and _blur_rows(_im9, 0, 101)
                  and _pc9 >= 30 and all(_snap()[k] == _s0[k] for k in ("3", "4"))
                  and bool(_say9) and "1, 2" in _say9[-1] and "render the video again" in _say9[-1])
            _g9b = _t(lambda: G.recut(_ws, say=lambda *a, **k: None))
            check("...run again: nothing left to cut", isinstance(_g9b, dict) and not _g9b.get("recut") and not _g9b.get("keys"))
        finally:
            shutil.rmtree(_wd, ignore_errors=True)

print("older games + fan projects (2026-11-08, research/gta_anim_study_1108 section 3)")
check("--game names an older game (gta5 | online | sa | iv | rdr2); none = GTA 6",
      G.gp_game("gta5") == "gta5" and G.gp_game("GTA V") == "gta5" and G.gp_game("San Andreas") == "sa" and G.gp_game("rdr2") == "rdr2"
      and G.gp_game(None) is None and G.gp_game("gta6") == "gta6")
try:
    G.gp_game("minecraft"); check("an unknown game is refused", False)
except SystemExit:
    check("an unknown game is refused", True)
import subprocess as _sp                                            # noqa: E402
_gpd, G.GP_D = G.GP_D, os.path.join(_G0, "gameplay")              # (this PC's own gameplay folder is never touched)
_od = os.path.join(ROOT, "projects", "_gta6_older_selftest")
try:
    _clip = os.path.join(_G0, "my_gta5_run.mp4")
    _sp.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-t", "6", "-i", "testsrc2=s=1280x720:r=30", "-c:v", "libx264",
             "-preset", "ultrafast", "-pix_fmt", "yuv420p", _clip], check=True)
    gid = G.gameplay_add(_clip, name="my GTA 5 police chase", game="GTA 5")
    meta = json.load(open(os.path.join(G.GP_D, gid, "meta.json"), encoding="utf-8"))
    check("gameplay add --game gta5: the recording remembers its game", meta.get("game") == "gta5")
    json.dump({"shots": [{"a": 0.3, "b": 5.6, "d": "a police chase: the cops give up fast on a city street", "tags": ["police", "chase", "street"],
                          "violence": 0}]}, open(os.path.join(G.GP_D, gid, "tags.json"), "w", encoding="utf-8"))
    check("...it is never a GTA 6 moment (search, Shorts pool, a script's 'seen in the trailer')",
          not any(s["v"] == "gp_" + gid for s in G.shot_list(True, True)) and any(s["v"] == "gp_" + gid and s["game"] == "gta5"
                                                                                  for s in G.shot_list(True, True, older=True)))
    shutil.rmtree(_od, ignore_errors=True); os.makedirs(_od)
    ol = [("In GTA 5, the cops gave up the chase fast.", ["GTA 5 police chase street"], "GTA 5 police chase", "video"),
          ("In GTA 6 the police chase you through Vice City.", ["GTA 6 police chase Vice City"], "GTA 6 police chase", "video"),
          ("GTA 5 had it, San Andreas had it too.", ["GTA 5 police street"], "GTA 5 police", "video"),
          ("That is the whole list.", ["GTA 6 logo"], "the end", "card")]
    _w = [{"w": w, "s": 1 + i * 4 + k * 0.3, "e": 1 + i * 4 + k * 0.3 + 0.25} for i, (t_, *_r) in enumerate(ol) for k, w in enumerate(t_.split())]
    json.dump({"duration": 16.6, "words": _w}, open(os.path.join(_od, "words.json"), "w"))
    json.dump({"theme": "gta_countdown", "style": "gta_countdown", "gta6": True,
               "shots": [{"id": i + 1, "start": 0.0 if not i else 1 + i * 4, "kind": kd, "queries": q, "must_show": m, "overlays": []}
                         for i, (t_, q, m, kd) in enumerate(ol)]}, open(os.path.join(_od, "plan.json"), "w"))
    said = []
    pk = G.place("_gta6_older_selftest", dry=True, say=lambda *a, **k: said.append(" ".join(map(str, a))))
    check("a GTA 5 line gets the member's own GTA 5 capture first", "1" in pk and pk["1"][3]["v"] == "gp_" + gid)
    check("...and a GTA 6 line never gets an older game's capture", not any(v[3]["v"] == "gp_" + gid for k, v in pk.items() if k == "2"))
    sh = next((x for x in said if "older games:" in x), "")
    check(f"place says the older games' share - above ~20 % a WARNING ({sh[:90]!r})", "older games:" in sh and "WARNING" in sh)
    check("...and the description credit they need", any('"GTA V footage: Rockstar Games"' in x for x in said))
    G.place("_gta6_older_selftest", say=lambda *a, **k: None)
    reg = json.load(open(os.path.join(_od, "sources.json"), encoding="utf-8"))
    from studio import gtakit as _GK
    g1 = _GK.game_of({}, reg.get("1") or {})
    check(f"the placed capture carries its game: the tag reads GTA 5 · YOUR GAMEPLAY ({g1 and (g1['game'], g1['credit'])})",
          bool(g1) and (g1["game"], g1["credit"]) == ("GTA 5", "YOUR GAMEPLAY") and (reg.get("1") or {}).get("game") == "gta5")
    pl = json.load(open(os.path.join(_od, "plan.json"), encoding="utf-8"))
    pl.update(style="gta_recap", theme="gta_recap")
    pl["shots"][1]["fan"] = {"name": "Leonida Mapping Project", "what": "FAN MAP"}
    json.dump(pl, open(os.path.join(_od, "plan.json"), "w"))
    said = []
    G._older_share(pl, G._lines("_gta6_older_selftest")[1], say=lambda *a, **k: said.append(" ".join(map(str, a))))
    check("a whole-series recap: no WARNING (the older games are the story); a fan map gets its description credit",
          any("older games:" in x and "WARNING" not in x for x in said)
          and any('"Fan map: Leonida Mapping Project (fan project, not affiliated with Rockstar)"' in x for x in said))
    # 2026-11-08 review: gameplay add --game rdr2 did nothing - a Red Dead line was a GTA 6 line (an official GTA 6 moment, no tag)
    check("a line about Red Dead / the 2D-era GTAs is another game's line (never a GTA 6 shot); one naming GTA 6 too is not",
          G.other_game("In Red Dead Redemption 2 the law remembers every bounty in town.") and G.other_game("RDR2's horses")
          and G.other_game("GTA London 1969 had a ska soundtrack") and G.other_game("Back in 1997, the first Grand Theft Auto was top-down")
          and not G.other_game("Arthur Morgan would never last in GTA 6's Leonida") and not G.other_game("the red deadline for the next trailer"))
    _clip2 = os.path.join(_G0, "my_rdr2_ride.mp4")
    _sp.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-t", "6", "-i", "testsrc2=s=1280x720:r=30", "-c:v", "libx264",
             "-preset", "ultrafast", "-pix_fmt", "yuv420p", _clip2], check=True)
    gid2 = G.gameplay_add(_clip2, name="my RDR2 ride", game="rdr2")
    json.dump({"shots": [{"a": 0.3, "b": 5.6, "d": "a bounty hunter rides into town where the law remembers every bounty",
                          "tags": ["bounty", "law", "town", "horse"], "violence": 0}]}, open(os.path.join(G.GP_D, gid2, "tags.json"), "w", encoding="utf-8"))
    shutil.rmtree(_od, ignore_errors=True); os.makedirs(_od)
    rl = [("In Red Dead Redemption 2 the law remembers every bounty in town.", ["Red Dead Redemption 2 bounty law town"], "RDR2 bounty law", "video"),
          ("In GTA 6 the police chase you through Vice City.", ["GTA 6 police chase Vice City"], "GTA 6 police chase", "video"),
          ("RDR2's sheriffs forget you after a few days.", ["Red Dead Redemption 2 sheriff"], "RDR2 sheriff", "video"),
          ("That is the whole list.", ["GTA 6 logo"], "the end", "card")]
    _w = [{"w": w, "s": 1 + i * 4 + k * 0.3, "e": 1 + i * 4 + k * 0.3 + 0.25} for i, (t_, *_r) in enumerate(rl) for k, w in enumerate(t_.split())]
    json.dump({"duration": 16.6, "words": _w}, open(os.path.join(_od, "words.json"), "w"))
    json.dump({"theme": "gta_countdown", "style": "gta_countdown", "gta6": True,
               "shots": [{"id": i + 1, "start": 0.0 if not i else 1 + i * 4, "kind": kd, "queries": q, "must_show": m, "overlays": []}
                         for i, (t_, q, m, kd) in enumerate(rl)]}, open(os.path.join(_od, "plan.json"), "w"))
    said = []
    pk = G.place("_gta6_older_selftest", dry=True, say=lambda *a, **k: said.append(" ".join(map(str, a))))
    check("a Red Dead line gets the member's RDR2 capture (gameplay add --game rdr2), never an official GTA 6 moment",
          "1" in pk and pk["1"][3]["v"] == "gp_" + gid2 and all(v[3]["v"] == "gp_" + gid2 for k, v in pk.items() if k in ("1", "3")))
    check("...another Red Dead line its one capture cannot fit again: left to the footage search (its own trailers)",
          "3" not in pk and any("shot 3" in x and "another game (RDR2)" in x for x in said))
    sh = next((x for x in said if "older games:" in x), "")
    check(f"...and the older games' share counts the Red Dead lines ({sh[:70]!r})", "on 2 lines" in sh)
except Exception as e:                                              # noqa: BLE001
    import traceback; traceback.print_exc()
    check(f"the older-games checks ran ({type(e).__name__}: {e})", False)
finally:
    G.GP_D = _gpd
    shutil.rmtree(_od, ignore_errors=True)
from studio import commentary as _CM                               # noqa: E402
check("a fan map's picture ('GTA VI Mapping Project') is never an official still - unless the query asks for it by name",
      _CM.fan_img("gta vi mapping project - the full leonida map https://x/map.jpg", ["gta", "vi", "leonida"]) is not None
      and _CM.fan_img("gta vi mapping project - the full leonida map", ["mapping", "project", "leonida"]) is None
      and _CM.fan_img("grand theft auto vi official screenshot rockstar games", ["grand", "theft", "auto", "vi"]) is None)
check("the commentary fetch still keeps official uploads only (a Rockstar 'Official Gameplay Video' is one, a creator's is not)",
      _CM.work_title("Grand Theft Auto V: The Official Gameplay Video", "Rockstar Games", "Grand Theft Auto V Official Gameplay Video", True)
      and not _CM.work_title("GTA 5 gameplay walkthrough part 1", "SomeGamer", "GTA 5 gameplay", False))

print("news")
raw = """<rss><channel><item><title>GTA 6 pre-load begins - Rockstar Games</title><link>https://x/1</link>
<pubDate>Tue, 04 Nov 2026 11:18:00 GMT</pubDate><source url="https://rockstargames.com">Rockstar Games</source></item>
<item><title><![CDATA[Big &amp; small GTA 6 news]]></title><link>https://x/2</link><pubDate>Mon, 03 Nov 2026 09:00:00 GMT</pubDate></item></channel></rss>"""
it = G.parse_rss(raw)
check("RSS items: title, link, time, source; entities and CDATA undone", len(it) == 2 and it[0]["source"] == "Rockstar Games" and it[1]["title"] == "Big & small GTA 6 news" and it[0]["t"] > it[1]["t"])

print("the GTA 6 pieces of the Game Hype style")
from studio import motion as M
hf = tempfile.mkdtemp(prefix="g6hf_")
ctx = M.Ctx(hf, theme="gamehype")
M.gh_chapter(ctx, 0, 3, 2, "The map, region by region", sub="Vice City to the Keys")
M.gh_map(ctx, 3, 5, ["vice_city", "grassrivers", "leonida_keys"], title="Leonida", focus=0)
M.gh_map(ctx, 8, 4, [["Port", 0.2, 0.15], ["Vice City", 0.96, 0.79]], title="Leonida")
M.gh_stamp(ctx, 12, 3, "rumour", sub="unconfirmed report")
M.gh_countdown(ctx, 15, 3, 15)
page = M.page(ctx, 18)
check("chapter, map, stamp and countdown build into one page", all(c in page for c in ("ghchn", "ghmsvg", "ghstamp", "ghcdn")))
check("close pins become numbered pins with a legend", "ghmleg" in page and 'class="ghpin n"' in page)
check("far-apart pins keep their own labels", 'class="r"' in page or 'class="l"' in page or 'class="c"' in page)
check("an unknown stamp kind still renders in its own words", "MAYBE" in (lambda c: (M.gh_stamp(c, 0, 2, "maybe"), M.page(c, 2))[1])(M.Ctx(tempfile.mkdtemp(prefix="g6hf_"), theme="gamehype")))
from studio import styles as ST
gh = next(s for s in ST.STYLES if s["id"] == "gamehype")
check("the Game Hype planner knows the new pieces and the 7-second rule",
      all(x in gh["planner"] for x in ("gh_chapter", "gh_map", "gh_stamp", "gh_countdown", "First 7 seconds")))

print("page + API")
from app.server import app
c = app.test_client()
check("GET /gta6 serves the page", c.get("/gta6").status_code == 200)
v = c.get("/api/gta6").get_json()
check("GET /api/gta6: status, formats, pack, news, hunt, rules", all(k in v for k in ("status", "formats", "pack", "news", "hunt", "rules", "clip")))
r3 = c.post("/api/gta6/write", json={"format": "five_vs_six", "topic": "GTA 5 vs GTA 6: the police", "lang": "fr"})
check("POST /api/gta6/write makes a request", r3.status_code == 200 and r3.get_json().get("id"))
check("POST /api/gta6/write with an unknown format is refused", c.post("/api/gta6/write", json={"format": "nope"}).status_code == 400)
check("a bad gameplay id is refused", c.delete("/api/gta6/gameplay/..%2f..").status_code in (400, 404))

print("styles + the page's look")
st_ids = {e["id"] for e in F.get("styles", [])}
check("every long-form format names a style the farm lists", all(f.get("style") in st_ids for f in F["formats"] if f["kind"] == "long"))
gs = G.styles()
check("Game Hype is on the Styles tab with its GTA preview", any(x["id"] == "gamehype" and x["preview"].endswith("gamehype_gta6.mp4") for x in gs))
check("every style farm.json lists is on the Styles tab (none missing on this PC)", st_ids <= {x["id"] for x in gs})
from studio import user_styles as US
packs = {e["id"]: e for e in US.entries()}
GTA_PACKS = ("gta_countdown", "gta_atlas", "gta_guide", "gta_reveal", "gta_doc", "gta_recap", "gta_briefing")
check("the 7 GTA style packs are built-in catalog styles with a preview and their own templates",
      all(p in packs and not packs[p]["user"] and packs[p]["preview_url"] and packs[p]["templates"] for p in GTA_PACKS))
import studio.motion as MO
check("each GTA pack's templates are registered for plans (<id>_<what>, 8+ each)",
      all(sum(1 for n in dir(MO) if n.startswith(p + "_") and callable(getattr(MO, n))) >= 8 for p in GTA_PACKS))
check("each GTA pack ships its theme, preview, poster and a pack request (nothing from research/)",
      all(all(os.path.exists(os.path.join(ROOT, "library", "style_pack", p, f)) for f in ("theme.py", "preview.mp4", "poster.jpg", "request.json"))
          and json.load(open(os.path.join(ROOT, "library", "style_pack", p, "request.json"), encoding="utf-8")).get("pack") is True
          and not os.path.exists(os.path.join(ROOT, "library", "style_pack", p, "research")) for p in GTA_PACKS))
_cuts = (G._j(os.path.join(G.CAT_D, "cuts.json"), {}) or {}).get("trailer2")
if _cuts and os.path.exists(os.path.join(G.MEDIA_D, "trailer2.mp4")):
    _edges = [s["a"] for s in G._j(G.SHOTS_P, {})["videos"]["trailer2"]["shots"]][1:]
    check("a trailer window's cut list holds every shots.json take edge (dark cuts the scan scores too low)",
          set(_edges) <= set(G._src_of("trailer2")[1]["montage"]))
check("the page fonts are served, nothing else from library/fonts", c.get("/gta6/font/Inter.ttf").status_code == 200
      and c.get("/gta6/font/Montserrat-Black.ttf").status_code == 404)
page = open(os.path.join(ROOT, "app", "static", "gta6.html"), encoding="utf-8").read()
check("the page has the 8 tabs and the write dialog", all(f'data-t="{x}"' in page for x in ("today", "formats", "styles", "footage", "news", "clips", "channels", "rules")) and "<dialog" in page)
check("Download the pack, Remove (My gameplay) and Reap this style ask with the page's own box (ask.js) - never confirm() / alert() / "
      "prompt(), which the Claude app's Browser pane answers 'no' at once (the pack button did nothing there, 2026-11-09)",
      '<script src="/static/ask.js"></script>' in page and not re.search(r"(?<![\w$.])(?:(?:window|self|globalThis|top|parent)\.)?(?:confirm|alert|prompt)\(", page)
      and all(f in page for f in ('if(!await ask(t("gta6.pack.confirm")', 'if(!await ask(t("gta6.gp.remove_q")', 'if(!await ask(t("gta6.hunt.reap_q"')))
idx = open(os.path.join(ROOT, "app", "static", "index.html"), encoding="utf-8").read()
check("the catalog opens a style from /#style:<id> and the stream preset from /#pod:gta6", 'startsWith("style:")' in idx and "srGta6" in idx)

print("format numbers + the idea lab (YouTube mocked, files in a temp folder)")
from studio import gta6lab as LB, nichefinder as NFm
_tmp = tempfile.mkdtemp(prefix="g6lab_")
_keep = (G.STATE_P, G.HEAT_P, LB.LAB_D, NFm._search_flat)
G.STATE_P, G.HEAT_P, LB.LAB_D = os.path.join(_tmp, "state.json"), os.path.join(_tmp, "heat.json"), os.path.join(_tmp, "lab")
OFF = F.get("official_channel")
FAKE = [{"id": "offic1", "title": "Grand Theft Auto VI Trailer 3", "views": 9_000_000, "dur": 120, "cid": OFF, "channel": "Rockstar Games", "short": False},
        {"id": "bigrev", "title": "GTA 6 - BIGGEST REVEAL YET!", "views": 1_300_000, "dur": 900, "cid": "c1", "channel": "Big", "short": False},
        {"id": "vs5v6x", "title": "GTA 5 vs GTA 6: 50 changes", "views": 420_000, "dur": 1100, "cid": "c2", "channel": "Small", "short": False},
        {"id": "notgta", "title": "Minecraft but every block is a car", "views": 5_000_000, "dur": 600, "cid": "c3", "channel": "Other", "short": False},
        {"id": "shrt01", "title": "GTA 5 vs GTA 6 in 30 seconds #shorts", "views": 1_500_000, "dur": 30, "cid": "c4", "channel": "Shorty", "short": True},
        {"id": "polic1", "title": "GTA 6 police AI explained - wanted system", "views": 150_000, "dur": 700, "cid": "c5", "channel": "Cop", "short": False},
        {"id": "polic2", "title": "GTA 6 police chases are insane", "views": 260_000, "dur": 800, "cid": "c6", "channel": "Cop2", "short": False}]
NFm._search_flat = lambda url, n, cb=None, fresh=False: [dict(e) for e in FAKE]
try:
    H = LB.heat_refresh()
    check("the page's automatic refresh measures only the long-form formats of this phase",
          set(H["formats"]) == {f["key"] for f in F["formats"] if f["kind"] == "long" and f.get("q") and f["key"] in G.phase().get("long", [])})
    H = LB.heat_refresh(force=True)
    hf = H["formats"]
    check("the Refresh button measures every long-form format", set(hf) == {f["key"] for f in F["formats"] if f["kind"] == "long" and f.get("q")}
          and H.get("checked"))
    check("Rockstar's own upload and non-GTA videos never count", all(t["id"] not in ("offic1", "notgta") for h in hf.values() for t in h["top"]))
    check("a format only counts uploads whose title uses it (the week's biggest video is not a 5 vs 6 video)",
          [t["id"] for t in hf["five_vs_six"]["top"]] == ["vs5v6x"] and hf["five_vs_six"]["stars"] == 4)
    check("daily news counts every GTA 6 upload of the week", hf["daily_news"]["top"][0]["id"] == "bigrev" and hf["daily_news"]["stars"] == 5)
    check("a Short never counts for a long-form format", all(t["id"] != "shrt01" for h in hf.values() for t in h["top"]))
    check("a format nobody posted this week has 0 stars (an open lane)", hf["recap_timeline"]["stars"] == 0 and not hf["recap_timeline"]["top"])
    fm = {f["key"]: f for f in G.formats()}
    check("formats() carries this PC's numbers of this week; Shorts formats keep their shipped proof",
          fm["five_vs_six"]["fresh"]["stars"] == 4 and fm["s_five_vs_six"]["fresh"] is None and fm["s_five_vs_six"]["proof"])
    check("the refresh job ends as done (the page's bar stops)", G.job("heat").get("status") == "done")
    s = LB.search("police AI")
    check("the evidence: a search for an idea flags the matching uploads and gives a verdict",
          s["q"] == "GTA 6 police AI" and any(e["rel"] for e in s["week"]) and s["verdict"] in ("proven", "crowded", "open", "weak")
          and all(e["id"] != "offic1" for e in s["week"] + s["month"]))
    check("verdicts: proven / crowded / open / weak", (LB.verdict(3, 6, 2), LB.verdict(12, 20, 3), LB.verdict(0, 1, 0), LB.verdict(4, 9, 1)) ==
          ("proven", "crowded", "open", "weak"))
    r = LB.trend("only Shorts ideas", "fr")
    ev = r["evidence"]
    check("a trending-ideas request carries this week's uploads as refs v1.. (Rockstar left out)",
          r["status"] == "waiting" and ev and ev[0]["ref"] == "v1" and all(e["id"] != "offic1" for e in ev) and r["lang"] == "French")
    p = LB.build_prompt(r)
    pr = open(p, encoding="utf-8").read()
    check("its prompt has the evidence, the member's wish, the formats, the rules and the answer layout",
          "v1:" in pr and "only Shorts ideas" in pr and "five_vs_six" in pr and "never a leak" in pr and "```json" in pr and "French" in pr)
    vs = next(e["ref"] for e in ev if e["id"] == "vs5v6x")
    ans = json.dumps({"ideas": [
        {"title": "50 things GTA 5 players must unlearn", "idea": "x", "format": "five_vs_six", "style": "gta_countdown", "hook": "h",
         "why": f"{vs} has 420K views on a small channel", "risk": "crowded", "evidence": [vs, "v999"], "confidence": "high"},
        {"title": "No proof idea", "idea": "y", "format": "map", "evidence": ["v999"]}]})
    ids = LB.save(r["id"], "```json\n" + ans + "\n```")
    c = LB.card(ids[0])
    check("save keeps only ideas that cite the evidence, and only the refs that exist",
          len(ids) == 1 and [e["id"] for e in c["versions"][0]["evidence"]] == ["vs5v6x"] and LB.request(r["id"])["status"] == "done")
    try:
        r2 = LB.trend()
        LB.save(r2["id"], '```json\n{"ideas": [{"title": "t", "evidence": ["v999"]}]}\n```'); bad_ok = False
    except SystemExit:
        bad_ok = LB.request(r2["id"])["status"] == "error"
    check("an answer whose ideas cite no upload of the evidence is refused (marked error)", bad_ok)
    r3 = LB.check("make it about the police instead", title="GTA 6 police AI explained", idea=ids[0])
    check("a tweak of a card: the evidence is searched on its new title, the card waits for Claude", r3["status"] == "waiting"
          and r3.get("numbers", {}).get("q") == "GTA 6 police AI explained" and LB.card(ids[0])["pending"] == r3["id"])
    pr3 = open(LB.build_prompt(r3), encoding="utf-8").read()
    check("its prompt keeps the member's words and the earlier version", "make it about the police instead" in pr3 and "EARLIER VERSION" in pr3)
    LB.save(r3["id"], '{"idea": {"title": "How GTA 6 police AI hunts you", "idea": "z", "format": "systems", "style": "gta_atlas", '
                      '"why": "v1 and v2 pull 400K together", "evidence": ["v1", "v2"], "confidence": "medium", "tweak": ""}}')
    c = LB.card(ids[0])
    check("Claude's check becomes version 2 of the same card (the member's words kept)", len(c["versions"]) == 2 and not c.get("pending")
          and c["versions"][-1]["mine"] == "make it about the police instead" and c["versions"][-1]["format"] == "systems")
    w = LB.write_idea(ids[0], "Spanish")
    wa = w.get("args") or {}
    check("write: a Script Reaper request in the idea's format with the idea, why and the proof links",
          wa.get("catalog") == "gta6:systems" and "PROOF" in wa.get("notes", "") and "youtu.be/" in wa.get("notes", "")
          and "Spanish" in wa.get("notes", "") and LB.card(ids[0])["status"] == "written")
    r4 = LB.trend()
    nx = LB.next_request(say=lambda m: None)
    check("the console flow: next takes the oldest waiting request and writes its prompt file", nx and nx["id"] == r4["id"]
          and os.path.exists(os.path.join(LB.LAB_D, "requests", r4["id"] + ".prompt.md")))
    LB.dismiss(ids[0])
    check("a dismissed card leaves the page view", all(i["id"] != ids[0] for i in LB.view()["ideas"]))
    v = app.test_client().get("/api/gta6").get_json()
    check("GET /api/gta6 carries the numbers and the idea lab", "heat" in v and "lab" in v and "ideas" in v["lab"])
    check("POST /api/gta6/lab/search refuses an empty idea", app.test_client().post("/api/gta6/lab/search", json={"text": "x"}).status_code == 400)
finally:
    G.STATE_P, G.HEAT_P, LB.LAB_D, NFm._search_flat = _keep
    shutil.rmtree(_tmp, ignore_errors=True)

print("the real videos behind each format (thumbnails on Today + Formats, 2026-11-05)")
farm = G.farm()
proofs = [p for f in farm["formats"] for p in f.get("proof", [])]
check("every shipped proof names its video (an 11-character YouTube id + its title)",
      proofs and all(len((p.get("video") or {}).get("id") or "") == 11 and (p.get("video") or {}).get("title") for p in proofs))
fmt = {"key": "map", "kind": "long", "rel": ["map"]}
pr = [{"name": "Glooby", "handle": "@glooby", "cid": "UCx", "views": 1400000, "x": 5, "video": {"id": "0qCw4co8QCg", "title": "The GTA 6 Map Is Impossible", "views": 1400000}},
      {"name": "GTA666", "views": 251500, "reupload": True, "video": {"id": "swRpApG_Sv4", "title": "a Short", "views": 8200000}}]
fr = {"top": [{"id": "small000001", "title": "GTA 6 map tiny upload", "channel": "A", "views": 4},
              {"id": "big00000001", "title": "The GTA 6 Map Makes No Sense", "channel": "B", "views": 322864},
              {"id": "online00001", "title": "15 Best Ways to MAXIMIZE Money in GTA Online", "channel": "C", "views": 34394},
              {"id": "0qCw4co8QCg", "title": "The GTA 6 Map Is Impossible", "channel": "Glooby", "views": 1500000}]}
R = G._refs(fmt, fr, pr)
check("refs: the shipped proof first (with this week's views when it is also this week's), then this week's",
      [r["id"] for r in R] == ["0qCw4co8QCg", "swRpApG_Sv4", "big00000001"] and R[0]["views"] == 1500000 and R[0].get("week"))
check("refs: a 4-view upload and a GTA Online guide are never shown as an example", all(r["id"] not in ("small000001", "online00001") for r in R))
check("refs: a re-upload channel's video is tagged (demand proof, never the model) - the channel link data kept",
      R[1].get("reupload") and R[0]["handle"] == "@glooby" and R[0]["cid"] == "UCx" and R[0]["x"] == 5)
news = {"key": "daily_news", "kind": "long", "news": True, "rel": []}
frn = {"top": [{"id": "flaws000001", "title": "20 Flaws GTA 6 Is Trying To Fix", "channel": "g", "views": 990381},
               {"id": "pc000000001", "title": "GTA 6 on PC May be Coming Sooner than We Thought", "channel": "L", "views": 1079641},
               {"id": "brk00000001", "title": "BREAKING: GTA 6 Pre-Load Beginning EARLY", "channel": "T", "views": 864847}]}
Rn = G._refs(news, frn, [{"name": "Hazard", "views": 554000, "video": {"id": "BQvC8KDhgqw", "title": "GTA 6: EVERYTHING We Know", "views": 554000}}])
check("refs of daily news: this week's NEWS titles first by views, the shipped proof after, a non-news title left out",
      [r["id"] for r in Rn] == ["pc000000001", "brk00000001", "BQvC8KDhgqw"])
check("refs: at most 4, each video once", len(G._refs(fmt, {"top": [dict(fr["top"][1], id=f"v{k:010d}", views=50000 + k) for k in range(9)]}, pr)) == 4)
check("formats() carries refs for every format (a list)", all(isinstance(f.get("refs"), list) for f in G.formats()))
pg = open(os.path.join(ROOT, "app", "static", "gta6.html"), encoding="utf-8").read()
check("the page: each pick shows the video (thumbnail, title, channel, views) + Write / Watch, re-uploads tagged, no Watch for them",
      "function pickCard" in pg and "i.ytimg.com/vi/" in pg and "gta6.pick.write" in pg and "gta6.pick.watch" in pg
      and "gta6.hunt.tag_reupload" in pg and "m&&!m.reupload" in pg and "<bdi>" in pg)

print("notes for Claude, Add my style, the Clips desk (2026-11-05)")
_keep2 = (G.NOTES_P, G.STATE_P, G.HEAT_P, LB.LAB_D, NFm._search_flat, G.playlist_top)
_nt = tempfile.mkdtemp(prefix="g6notes_")
G.NOTES_P, G.STATE_P, G.HEAT_P, LB.LAB_D = (os.path.join(_nt, "notes.md"), os.path.join(_nt, "state.json"), os.path.join(_nt, "heat.json"),
                                            os.path.join(_nt, "lab"))
NFm._search_flat = lambda url, n, cb=None, fresh=False: [dict(e) for e in FAKE]
_ns = "_gta6_selftest_notes"
_nd = os.path.join(ROOT, "projects", _ns)
from app import gta6_api as GA
from studio import user_styles as USx
_rq = USx.requests
try:
    check("no notes = no block (every request stays as it was)", G.notes() == "" and G.notes_block() == "")
    G.set_notes("  Always write in Spanish.\r\nMy Lucia Shorts did 3x.  ")
    check("set_notes keeps the text (line ends normalised, trimmed)", G.notes() == "Always write in Spanish.\nMy Lucia Shorts did 3x.")
    G.add_note("Neon Sitcom clips did best")
    check("add_note adds one dated line at the end", G.notes().splitlines()[-1] == f"- {G.today().isoformat()}: Neon Sitcom clips did best")
    G.set_notes("x" * (G.NOTES_MAX + 500))
    check("the notes are capped at NOTES_MAX characters", len(G.notes()) == G.NOTES_MAX)
    G.set_notes("\n".join(f"line {i:04d} " + "y" * 40 for i in range(80)))
    G.add_note("the newest lesson")
    _n = G.notes()
    check("a full box drops its OLDEST lines for a new one", len(_n) <= G.NOTES_MAX and _n.endswith("the newest lesson") and "line 0000" not in _n)
    G.set_notes("Always write in Spanish.")
    _w = G.write("map", "The GTA 6 Map Explained")
    check("every GTA 6 script request carries the member's notes", "THE MEMBER'S OWN GTA 6 NOTES" in _w["args"]["notes"]
          and "Always write in Spanish." in _w["args"]["notes"])
    _lp = open(LB.build_prompt(LB.trend()), encoding="utf-8").read()
    check("every idea request (trending ideas / check my idea) carries them", "Always write in Spanish." in _lp)
    shutil.rmtree(_nd, ignore_errors=True); os.makedirs(_nd)
    json.dump({"title": "GTA 6 map explained", "kind": "video"}, open(os.path.join(_nd, "job.json"), "w"))
    open(os.path.join(_nd, "script.txt"), "w", encoding="utf-8").write("GTA 6 is huge. Vice City is back. Leonida has the Keys.")
    check("a GTA 6 video's steps (app.status show) carry them", "Always write in Spanish." in G.show_block(_ns))
    _sb = G.show_block(_ns)
    check("...and the older-game rules: the game tag on every non-GTA-6 shot, the extra description credits",
          "shows its game tag" in _sb and "GTA V footage: Rockstar Games" in _sb and "not affiliated with Rockstar" in _sb)
    c2 = app.test_client()
    check("POST /api/gta6/notes refuses anything but text", c2.post("/api/gta6/notes", json={"text": 5}).status_code == 400)
    _r = c2.post("/api/gta6/notes", json={"text": "Short hooks, under 9 minutes."}).get_json()
    _v = c2.get("/api/gta6").get_json()
    check("POST /api/gta6/notes saves them; GET /api/gta6 shows them, the limit, my styles and my clip styles",
          _r["notes"] == "Short hooks, under 9 minutes." and _v["notes"] == _r["notes"] and _v["notes_max"] == G.NOTES_MAX
          and isinstance(_v.get("mine"), list) and isinstance(_v.get("myclips"), list))
    G.playlist_top = lambda pid, n=50: ([{"id": "AAAAAAAAAAA", "title": "what happens if you jump", "views": 9_000_000},
                                         {"id": "BBBBBBBBBBB", "title": "b", "views": 10}] if pid == "PLek4tCqPqIpoXX" else [])
    _j1 = c2.post("/api/gta6/resolve", json={"link": "https://youtube.com/playlist?list=PLek4tCqPqIpoXX&si=GBeg"}).get_json()
    check("a playlist link becomes its most-watched video (the Video Reaper takes videos and channels, never playlists)",
          _j1.get("playlist") is True and _j1["link"] == "https://www.youtube.com/watch?v=AAAAAAAAAAA" and _j1["n"] == 2)
    check("a video or channel link comes back as it is",
          c2.post("/api/gta6/resolve", json={"link": "https://www.youtube.com/@someone"}).get_json() == {"link": "https://www.youtube.com/@someone", "playlist": False})
    check("a list= on another site is never read", c2.post("/api/gta6/resolve", json={"link": "https://example.com/?list=PLek4tCqPqIpoXX"}).get_json().get("playlist") is False)
    check("an empty / private playlist is refused in plain words",
          c2.post("/api/gta6/resolve", json={"link": "https://www.youtube.com/playlist?list=PLempty000000"}).status_code == 400)
    USx.requests = lambda: [
        {"id": "gta_clip", "niche": "GTA 6", "format": "short", "created": 6},
        {"id": "ig_pack", "pack": True, "format": "short", "created": 5},
        {"id": "cooking", "niche": "Cooking", "created": 4},
        {"id": "pack_gta", "niche": "GTA 6", "pack": True, "created": 3},
        {"id": "mine_gta", "name": "My GTA", "niche": "GTA 6", "format": None, "status": "waiting", "created": 2},
        {"id": "mine_old", "name": "Old", "niche": "gta 6 news", "format": "long", "status": "done", "created": 1, "files": ["preview.mp4"]}]
    _ms = GA._my_styles()
    check("Add my style lists only the member's own long GTA styles, newest first, the preview once built",
          [m["id"] for m in _ms] == ["mine_gta", "mine_old"] and _ms[0]["preview"] is None and _ms[1]["preview"] == "/user_styles/mine_old/preview.mp4")
    check("the Clips desk marks only the member's own clip styles as YOURS (never a built-in pack)", GA._my_clip_styles() == ["gta_clip"])
finally:
    USx.requests = _rq
    G.NOTES_P, G.STATE_P, G.HEAT_P, LB.LAB_D, NFm._search_flat, G.playlist_top = _keep2
    shutil.rmtree(_nt, ignore_errors=True)
    shutil.rmtree(_nd, ignore_errors=True)
pg = open(os.path.join(ROOT, "app", "static", "gta6.html"), encoding="utf-8").read()
check("the page: Add my style, notes for Claude, Customize, the Clips desk + Bring your clip style",
      all(x in pg for x in ('id="addStyleCard"', 'id="sGridMine"', 'id="notesTx"', '/api/gta6/notes', 'id="custBtn"', "yta_gta6_tabs_off",
                            'id="cDesk"', 'id="cStyle"', '/api/gta6/resolve', '"/api/podcast"', "source_type")))
check("clipping stays on the GTA page (no jump to the Clipping Farm)", "#pod:gta6" not in pg)
check("this week's numbers line sits BELOW the format cards, with the wait / open-the-feed hint",
      pg.index('id="fGrid"') < pg.index('id="heatF"') and "gta6.heat.hint" in pg)

print("pack download: the last line says what really came (2026-11-15, seen in mwfjey50's log: \"pack ready\" after HTTP 403s)")
import types, time as _time                                       # noqa: E402
from studio import ytlock as _YL, netproxy as _NPX, cookiecopy as _CC6   # noqa: E402
_FAIL = {}                                                         # video id -> the error the fake YouTube gives (else: it downloads)
_OPTS, _DL = {}, []                                                # (2026-11-16) the options each video was asked with; the download
#                                                                    jobs that took the YouTube turn (ytlock.downloading)
_ASKED = []                                                        # (2026-11-21) every YouTube session: (video id, its options)


class _FakeYDL:
    def __init__(self, opts):
        self.o = opts
        self.seen = dict(opts)                                     # (security report 1, M-04) a temp copy of a login file is noted as
        _src = _CC6.source(opts.get("cookiefile"))                 # the file it copies ("cookiefile", what the checks below compare)
        if _src:                                                   # + the copy itself ("copy") and whether it was there ("copy_there")
            self.seen.update(cookiefile=_src, copy=opts["cookiefile"], copy_there=os.path.isfile(opts["cookiefile"]))

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def extract_info(self, url):
        vid = url.rsplit("=", 1)[-1]
        _OPTS[vid] = dict(self.seen)
        _ASKED.append((vid, dict(self.seen)))
        err = _FAIL.get(vid)
        err = err(self.seen) if callable(err) else err             # (2026-11-21) a YouTube whose answer depends on the login it is asked with
        if err:
            raise Exception(err)
        open(self.o["outtmpl"].replace("%(ext)s", "mp4"), "wb").write(b"fake mp4")


class _FakeLock:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def touch(self):
        pass


_ids = {o["name"]: o["id"] for o in G.farm()["official"]}
_keep3 = (G.MEDIA_D, G.CAT_D, G._scan, G._height, G._free_gb, _YL.downloading, _YL.YtLock, _NPX.apply, _time.sleep,
          {k: sys.modules.get(k) for k in ("yt_dlp", "truststore")})
_root3 = G.ROOT
_pk = tempfile.mkdtemp(prefix="g6pack_")
try:
    sys.modules["yt_dlp"] = types.SimpleNamespace(YoutubeDL=_FakeYDL)
    sys.modules["truststore"] = types.SimpleNamespace(inject_into_ssl=lambda: None)
    G.ROOT = _pk                                                   # (2026-11-21: no cookies.txt here - this PC's own login never decides
    G.CAT_D = os.path.join(_pk, "cat")                             # the kind of a refusal: an age wall WITH a login is "age_login")
    G._scan, G._height, G._free_gb = (lambda name: None), (lambda p: 1080), (lambda p: 99.0)
    _YL.downloading = lambda *a, **k: (_DL.append(a[0] if a else k.get("what")), _FakeLock())[1]
    _YL.YtLock = lambda *a, **k: _FakeLock()
    _NPX.apply = lambda opts: None
    _time.sleep = lambda s: None

    def _pack(media, fail, names=None):
        G.MEDIA_D = media
        _FAIL.clear(); _FAIL.update({_ids[n]: e for n, e in fail.items()})
        said = []
        G._job("download", failed={}, lane={})                     # (a fresh job record: nothing from an earlier run)
        G.pack_download(names, say=lambda *a, **k: said.append(" ".join(map(str, a))))
        return said, G.job("download")

    said, jb = _pack(os.path.join(_pk, "m1"), {"trailer2": "ERROR: [youtube] VQRLujxTm3c: HTTP Error 403: Forbidden",
                                                "launch": "ERROR: Sign in to confirm your age. This video may be inappropriate for some users."})
    ready = [s for s in said if "pack ready" in s]
    miss = [s for s in said if "NOT downloaded" in s]
    _came = [n for n in _ids if n not in ("trailer2", "launch")]   # (2026-11-16: six videos - Pre-Load Now + the Extended Look too)
    check(f"two of {len(_ids)} failed (a 403, an age wall): 'pack ready' names only the ones that came {ready}",
          ready == ["[gta6] pack ready: " + ", ".join(_came)])
    check(f"...and the next line names what failed and why, with the command that tries them again {miss}",
          len(miss) == 1 and "trailer2 (YouTube gave this PC no copy it can download" in miss[0] and "launch (age-restricted" in miss[0]
          and "trailer1" not in miss[0] and miss[0].rstrip().endswith("python -m studio.gta6 pack download trailer2 launch"))
    check("...the job record keeps why each one failed (the page shows it; 2026-11-21, bug mwngxwor: an HTTP 403 on the stream is "
          "'noplay' - YouTube gave no copy this PC may download)", jb.get("failed") == {"trailer2": "noplay", "launch": "age"}
          and jb.get("status") == "done")
    said, jb = _pack(os.path.join(_pk, "m2"), {"trailer2": "ERROR: [youtube] VQRLujxTm3c: Sign in to confirm you're not a bot"})
    miss = [s for s in said if "NOT downloaded" in s]
    check(f"YouTube blocks this PC at the 2nd video: only trailer1 is ready, the ones after it were never tried {[s for s in said if 'pack' in s]}",
          "[gta6] pack ready: trailer1" in said and len(miss) == 1 and "trailer2 (YouTube is blocking this PC" in miss[0]
          and all(f"{n} (not tried" in miss[0] for n in list(_ids)[2:]))
    said, jb = _pack(os.path.join(_pk, "m2"), {})
    check(f"run again later: the rest comes, and 'pack ready' names all {len(_ids)}, no failure line {said[-1:]}",
          "[gta6] pack ready: " + ", ".join(_ids) in said and not any("NOT downloaded" in s for s in said))
    said, jb = _pack(os.path.join(_pk, "m3"), {n: "ERROR: HTTP Error 403: Forbidden" for n in _ids})
    check(f"nothing came: no 'pack ready' at all {[s for s in said if 'pack' in s.lower()]}",
          not any("pack ready" in s for s in said) and "[gta6] pack: nothing downloaded" in said)
finally:
    (G.MEDIA_D, G.CAT_D, G._scan, G._height, G._free_gb, _YL.downloading, _YL.YtLock, _NPX.apply, _time.sleep, _mods) = _keep3
    G.ROOT = _root3
    for _k, _v in _mods.items():
        if _v is None:
            sys.modules.pop(_k, None)
        else:
            sys.modules[_k] = _v
    shutil.rmtree(_pk, ignore_errors=True)

print("the Extended Look + Pre-Load Now in the pack, Rockstar's own copy, the new-upload watcher (2026-11-16, bug mwj9oo4f)")
import copy as _copy, http.server as _hs, threading as _thr                       # noqa: E402
from studio import teamflag as _TF, enc as _ENC, scripter as _SCx                 # noqa: E402
F6 = G.farm()
off6 = {o["name"]: o for o in F6["official"]}
EXT, PRE = off6.get("extended") or {}, off6.get("preload") or {}
RK6 = EXT.get("rockstar") or {}
check("farm.json: Pre-Load Now joins the official list like the trailers (preload, _yl5ELcmugI, 30 s, posted 2026-11-10)",
      (PRE.get("id"), PRE.get("seconds"), PRE.get("date")) == ("_yl5ELcmugI", 30, "2026-11-10") and "Pre-Load Now" in PRE.get("title", ""))
check("farm.json: the Extended Look moves into the pack (extended, tJbzMqJGH4k, 1609 s) - no longer under official_later",
      (EXT.get("id"), EXT.get("seconds")) == ("tJbzMqJGH4k", 1609) and "An Extended Look" in EXT.get("title", "")
      and all(o.get("id") != "tJbzMqJGH4k" for o in F6.get("official_later") or []))
check("...with Rockstar's own copy: the file on Rockstar's media host, its 14,115,273,308 bytes, and that Rockstar asks for an age "
      "confirmation first", RK6.get("url") == "https://media-rockstargames-com.akamaized.net/VI/downloads/videos/GTAVI_An_Extended_Look/"
      "GTAVI_An_Extended_Look.mp4" and RK6.get("bytes") == 14115273308 and RK6.get("age_check") is True)
check("official sources only: every pack video is an upload of Rockstar's channel (its YouTube id); the only file host is Rockstar's own",
      all(re.fullmatch(r"[A-Za-z0-9_-]{11}", o.get("id", "")) for o in F6["official"])
      and all(re.match(r"https://(media-rockstargames-com\.akamaized\.net|[\w.-]*rockstargames\.com)/", o["rockstar"].get("url", ""))
              for o in F6["official"] if o.get("rockstar")))
check("the pack version is bumped (farm.json version 3) and names what it adds (pack_new: preload, extended)",
      F6.get("version") == 3 and set(F6.get("pack_new") or []) == {"preload", "extended"})
check("the writer's moment lines name both videos", G.VID_NAME.get("extended") == "the Extended Look" and "Pre-Load Now" in G.VID_NAME.get("preload", ""))
_md6, _mm6 = G.MEDIA_D, tempfile.mkdtemp(prefix="g6mom_")         # (2026-11-16 review) the pack on this PC as each check needs it -
for _o6 in F6["official"]:                                          # empty stand-ins: only whether a video is here counts
    open(os.path.join(_mm6, _o6["name"] + ".mp4"), "wb").close()
G.MEDIA_D = _mm6
_wb6 = G.write("systems", "Lucia skydiving over Vice City")["args"]["notes"]     # (2026-11-16: the Extended Look's moments reach the writer)
check("the writer's OFFICIAL MOMENTS note carries the Extended Look's moments, each named by its video - 'seen in the trailer' only "
      "for a trailer's moment, 'seen in the Extended Look' for one of its own (27 minutes of gameplay is not a trailer)",
      "[extended:" in _wb6 and "the Extended Look at" in _wb6 and "Rockstar's official videos" in _wb6
      and "'seen in the Extended Look'" in _wb6 and "only for what a trailer's moment shows" in _wb6)
_Q6 = ("Lucia skydiving over Vice City", "Vice City nightlife clubs", "police chase wanted level")
_CUE6 = ("# T\n## SCRIPT\nLucia skydives over Vice City.\n## SHOTS\n1 | SAYS: Lucia skydives over Vice City | ON SCREEN: Lucia skydiving "
         "over Vice City | SOURCE: capture\n## BEATS\n0 | a | b | c\n")
_vids6 = lambda: {m["id"].split(":")[0] for q in _Q6 for m in G.moments_for(q)}   # noqa: E731 - the videos the writer is offered
check(f"the Extended Look on this PC: the writer and the cue sheet are offered its moments ({sorted(_vids6())})", "extended" in _vids6())
os.remove(os.path.join(_mm6, "extended.mp4"))
G._job("download", failed={"extended": "age"})
_va6, _wa6, _ca6 = _vids6(), G.write("systems", "Lucia skydiving over Vice City")["args"]["notes"], G.cue_check(_CUE6)[1]
check(f"YouTube refused the Extended Look for age, the rest of the pack is on this PC: the writer's OFFICIAL MOMENTS and the cue sheet's "
      f"suggestion never offer its moments - place shows only what is on this PC, so 'seen in the Extended Look' would play another "
      f"shot ({sorted(_va6)}, suggest {[c.get('suggest') for c in _ca6]})",
      bool(_va6) and "extended" not in _va6 and "[extended:" not in _wa6
      and not any(str(c.get("suggest") or "").startswith("extended:") for c in _ca6))
G._job("download", failed={})
check(f"...nor those of any pack video that is not here while the pack is (one new in this pack version, one YouTube blocked): place "
      f"could not show them either ({sorted(_vids6())})", "extended" not in _vids6())
for _f6 in os.listdir(_mm6):
    os.remove(os.path.join(_mm6, _f6))
check(f"no pack on this PC yet (it is downloaded before place): every video's moments are offered ({sorted(_vids6())})", "extended" in _vids6())
G._job("download", failed={"extended": "age"})
check(f"...but never those of a video YouTube refused for age - only the member's own choice brings it ({sorted(_vids6())})",
      bool(_vids6()) and "extended" not in _vids6())
_cs6 = {}
for _k6 in ("age_lane", "age_login"):                              # (2026-11-22 review F3: the age wall on a download proxy's own login
    G._job("download", failed={"extended": _k6}, lane={"extended": "off"} if _k6 == "age_lane" else {})   # is an age refusal too)
    _cs6[_k6] = sorted(_vids6())
check(f"...nor those of one refused for age on a download proxy's own login ('age_lane') or a login YouTube still age-checks "
      f"({_cs6})", all(v and "extended" not in v for v in _cs6.values()))
G._job("download", failed={}, lane={})
G.MEDIA_D = _md6
shutil.rmtree(_mm6, ignore_errors=True)
_keep6 = {k: getattr(G, k, None) for k in ("MEDIA_D", "CAT_D", "EXTRA_P", "WATCH_P", "ROOT", "_scan", "_height", "_free_gb", "farm",
                                            "_yt_blocked", "_rk_fetch", "pack_rockstar", "RK_SAY_EVERY")}
_keep6b = (_YL.downloading, _YL.YtLock, _NPX.apply, _NPX.web_only, _NPX.home_lane, _time.sleep, _TF.yt_turn, _ENC.hw, _ENC.v, _ENC.hwdec,
           _SCx._ydl_base, {k: sys.modules.get(k) for k in ("yt_dlp", "truststore")}, os.environ.get("NO_PROXY"))
_x6 = tempfile.mkdtemp(prefix="g6ext_")
_RKS = {"reqs": [], "data": b"", "etag": '"v1"', "drop": 0}
SCANNED, _srv6 = [], None


class _RkH(_hs.BaseHTTPRequestHandler):                            # Rockstar's media host, on this PC: Range, ETag, If-Range
    def log_message(self, *a):
        pass

    def do_GET(self):
        S = _RKS
        rng, ir = self.headers.get("Range"), self.headers.get("If-Range")
        S["reqs"].append((rng, ir))
        data, start = S["data"], 0
        if rng and (not ir or ir == S["etag"]):
            start = int(rng.split("=")[1].split("-")[0])
            if start >= len(data):
                self.send_response(416); self.send_header("Content-Range", f"bytes */{len(data)}"); self.end_headers(); return
            self.send_response(206); self.send_header("Content-Range", f"bytes {start}-{len(data) - 1}/{len(data)}")
        else:
            self.send_response(200)
        self.send_header("Content-Length", str(len(data) - start)); self.send_header("ETag", S["etag"])
        self.send_header("Accept-Ranges", "bytes"); self.send_header("Content-Type", "video/mp4"); self.end_headers()
        body = data[start:]
        if S["drop"] and len(S["reqs"]) == 1:                     # the connection drops part way (the client must resume)
            body = body[:S["drop"]]
        self.wfile.write(body)
        try:                                                       # a graceful end: half-close, then wait for the client's own close
            self.wfile.flush()                                     # (Windows resets a client whose server closes right after the
            self.connection.shutdown(socket.SHUT_WR)               # write - the test's drop came out as "nothing at all")
            self.connection.settimeout(5)
            while self.connection.recv(65536):
                pass
        except OSError:
            pass


try:
    sys.modules["yt_dlp"] = types.SimpleNamespace(YoutubeDL=_FakeYDL)
    sys.modules["truststore"] = types.SimpleNamespace(inject_into_ssl=lambda: None)
    G.CAT_D, G.EXTRA_P, G.WATCH_P = os.path.join(_x6, "cat"), os.path.join(_x6, "pack_extra.json"), os.path.join(_x6, "official_watch.json")
    G._scan, G._height, G._free_gb = (lambda name: SCANNED.append(name)), (lambda p: 1080), (lambda p: 99.0)
    _YL.downloading = lambda *a, **k: (_DL.append(a[0] if a else k.get("what")), _FakeLock())[1]
    _YL.YtLock = lambda *a, **k: _FakeLock()
    _NPX.apply = lambda opts: None
    _time.sleep = lambda s: None
    PR6, RKF6 = [], []
    G.pack_rockstar = lambda *a, **k: PR6.append((a, k))           # (spies: the YouTube path must never reach Rockstar by itself)
    G._rk_fetch = lambda *a, **k: RKF6.append(a) or (_ for _ in ()).throw(AssertionError("no Rockstar fetch here"))
    G.MEDIA_D = os.path.join(_x6, "m0")
    rows = {o["name"]: o for o in G.pack()}
    check("pack() lists both new videos, not on this PC yet and marked NEW - the page's Download the pack offers them again",
          all(n in rows and rows[n]["new"] and not rows[n]["file"] for n in ("preload", "extended"))
          and (rows["extended"].get("rockstar") or {}).get("bytes") == 14115273308)
    with open(os.path.join(_x6, "cookies.txt"), "w") as _fh:
        _fh.write("# Netscape HTTP Cookie File\n")
    G.ROOT = _x6                                                   # (this test's cookies.txt = the member's YouTube login)
    _DL.clear(); _OPTS.clear()
    said, jb = _pack(os.path.join(_x6, "m1"), {}, ["preload", "extended"])
    eo = _OPTS.get("tJbzMqJGH4k") or {}
    check(f"YouTube first: the Extended Look and Pre-Load Now download like the trailers {said[-1:]}",
          os.path.exists(os.path.join(_x6, "m1", "extended.mp4")) and os.path.exists(os.path.join(_x6, "m1", "preload.mp4")))
    check("...with the member's own login (cookies.txt), video only, h264 1080p first, under Team mode's YouTube turn (ytlock.downloading)",
          eo.get("cookiefile") == os.path.join(_x6, "cookies.txt") and str(eo.get("format", "")).startswith("bv*[height<=1080][height>=720][vcodec^=avc1]")
          and "GTA 6 footage pack" in _DL)
    _cp6 = [o.get("copy") for _v, o in _ASKED if o.get("cookiefile") == os.path.join(_x6, "cookies.txt")]
    check(f"...(security report 1, M-04) yt-dlp itself got a temp copy of that cookies.txt, never the member's file - it writes its "
          f"cookie jar back on close - and every copy is gone once its YoutubeDL closed ({len(_cp6)} copies)",
          bool(_cp6) and all(c and os.path.basename(c).startswith("yta_cookies_gta6_") and not os.path.exists(c) for c in _cp6)
          and all(o.get("copy_there") for _v, o in _ASKED if o.get("copy"))
          and open(os.path.join(_x6, "cookies.txt"), encoding="utf-8").read() == "# Netscape HTTP Cookie File\n")
    check("...and Rockstar's site is never asked when YouTube gives it", not PR6 and not RKF6)
    _age6 = ("ERROR: [youtube] tJbzMqJGH4k: Sign in to confirm your age. This video may be inappropriate for some users. Use "
             "--cookies-from-browser or --cookies for the authentication. See  https://github.com/yt-dlp/yt-dlp/wiki/FAQ#how-do-i-pass-"
             "cookies-to-yt-dlp  for how to manually pass cookies")   # (YouTube's own words on 2026-11-21, read without a login)
    _ck6 = os.path.join(_x6, "cookies.txt")
    os.rename(_ck6, _ck6 + ".off")                                 # (2026-11-21: no login on this PC for this one - with a login the
    said, jb = _pack(os.path.join(_x6, "m2"), {"extended": _age6}, ["preload", "extended"])   # age wall is "age_login", below)
    os.rename(_ck6 + ".off", _ck6)
    miss = [s for s in said if "NOT downloaded" in s]
    check(f"YouTube refuses the Extended Look for age (no login on this PC): why 'age' is recorded {jb.get('failed')}",
          jb.get("failed") == {"extended": "age"} and not os.path.exists(os.path.join(_x6, "m2", "extended.mp4"))
          and os.path.exists(os.path.join(_x6, "m2", "preload.mp4")))
    check("...and it NEVER falls back to Rockstar's copy by itself (no Rockstar request, no Rockstar job)",
          not PR6 and not RKF6 and G.job("rockstar").get("status") != "running")
    check(f"...its line names the two ways: a cookies.txt from an age-verified SECOND Google account that owns no channel - never the "
          f"channel's own (2026-11-22 review F5) -, or Rockstar's copy only after the member's OWN age confirmation (that command asks "
          f"first) {miss}",
          len(miss) == 1 and "extended (age-restricted" in miss[0] and "cookies.txt from an age-verified SECOND Google account that "
          "owns no channel" in miss[0] and "never your channel's account" in miss[0]
          and "pack rockstar extended" in miss[0] and "own age" in miss[0])
    rows = {o["name"]: o for o in G.pack()}
    check("pack() shows the row as refused for age, with Rockstar's copy (the page's Get it from Rockstar button)",
          rows["extended"]["why"] == "age" and rows["extended"]["rockstar"]["bytes"] == 14115273308 and not rows["extended"]["file"])

    # ---- (2026-11-21, bug mwngxwor) a member's fresh, age-verified cookies.txt still got nothing for the Extended Look: the pack asked
    # YouTube with its no-login player clients (yt-dlp drops tv_simply with a login; mweb / web_safari's streams need a PO token this
    # PC has not) -> "Requested format is not available", classed "error": "Did not download - try again", no Rockstar offer, again
    _ASKED.clear()
    said, jb = _pack(os.path.join(_x6, "lg1"), {}, ["extended"])
    _cl6 = [((o.get("extractor_args") or {}).get("youtube") or {}).get("player_client") for v, o in _ASKED if v == "tJbzMqJGH4k"]
    check(f"with the member's login (cookies.txt) the pack asks YouTube with yt-dlp's own clients for a logged-in session + Safari's "
          f"stream - never the no-login ones {_cl6}",
          _cl6 == [["default", "web_safari"]] and G.PACK_LOGIN_CLIENTS == ["default", "web_safari"]
          and os.path.exists(os.path.join(_x6, "lg1", "extended.mp4")))
    os.rename(_ck6, _ck6 + ".off")
    _ASKED.clear()
    said, jb = _pack(os.path.join(_x6, "lg2"), {}, ["extended"])
    os.rename(_ck6 + ".off", _ck6)
    _cl6 = [((o.get("extractor_args") or {}).get("youtube") or {}).get("player_client") for v, o in _ASKED if v == "tJbzMqJGH4k"]
    check(f"...no login on this PC: the no-login clients, as before {_cl6}",
          _cl6 == [["mweb", "tv_simply", "web_embedded", "web_safari"]] and not any("cookiefile" in o for _v, o in _ASKED))
    _ref6 = [("age_login", _age6),
             ("age_login", "ERROR: [youtube] tJbzMqJGH4k: This video may be inappropriate for some users."),
             ("noplay", "ERROR: [youtube] tJbzMqJGH4k: Requested format is not available. Use --list-formats for a list of available formats"),
             ("noplay", "ERROR: [youtube] tJbzMqJGH4k: No video formats found!"),
             ("noplay", "WARNING: [youtube] tJbzMqJGH4k: web_safari client https formats require a GVS PO Token which was not provided. "
                        "They will be skipped as they may yield HTTP Error 403."),
             ("noplay", "ERROR: unable to download video data: HTTP Error 403: Forbidden"),
             ("blocked", "ERROR: [youtube] tJbzMqJGH4k: Sign in to confirm you’re not a bot. Use --cookies-from-browser or --cookies "
                         "for the authentication."),
             ("blocked", "ERROR: [youtube] tJbzMqJGH4k: HTTP Error 429: Too Many Requests"),
             ("blocked", "ERROR: [youtube] tJbzMqJGH4k: This content isn't available, try again later. Your account has been "
                         "rate-limited by YouTube for up to an hour."),
             ("error", "ERROR: unable to download video data: <urlopen error timed out> https://rr1---sn-ab.googlevideo.com/"
                       "videoplayback?itag=403&id=o-429&expire=1")]          # (a 403 / 429 inside a URL is no status code)
    for _j6, (_w6, _e6) in enumerate(_ref6):
        _ASKED.clear()
        said, jb = _pack(os.path.join(_x6, f"lgr{_j6}"), {"extended": _e6}, ["extended"])
        miss = [s for s in said if "NOT downloaded" in s]
        _now6 = [s for s in said if "not downloaded (" in s]
        rows = {o["name"]: o for o in G.pack()}
        check(f"with a login, YouTube's {_e6[:64]!r}... -> {_w6!r} ({jb.get('failed')}): ONE YouTube session (no loop), a plain line "
              f"why that names Rockstar's copy - only after the member's own age confirmation -, and the row offers Get it from Rockstar "
              f"(never fetched by itself)",
              jb.get("failed") == {"extended": _w6} and len([1 for v, _o in _ASKED if v == "tJbzMqJGH4k"]) == 1
              and len(miss) == 1 and f"extended ({G.PACK_WHY[_w6]}" in miss[0] and "pack rockstar extended" in miss[0]
              and "own age" in miss[0] and len(_now6) == 1 and (_w6 == "error" or "YouTube said:" in _now6[0])
              and rows["extended"]["why"] == _w6 and bool((rows["extended"].get("rockstar") or {}).get("url")) and not PR6 and not RKF6)
    check("the age wall WITH a login never says 'it needs your cookies.txt' (the member has one): that Google account is not "
          "age-verified on YouTube, or the export is old - export it from an age-verified SECOND Google account that owns no channel, "
          "never the channel's own (2026-11-22 review F5)", "it needs" not in G.PACK_WHY["age_login"]
          and all(x in G.PACK_WHY["age_login"] for x in ("not age-verified", "export", "SECOND Google account that owns no channel",
                                                          "never your channel's account")))
    check("...word edges: a 'webpage check' is no age check and a 'repo token' no PO token (a plain error); YouTube's own status "
          "AGE_VERIFICATION_REQUIRED with a login is the login's age wall",
          G._pack_why("ERROR: Unable to download webpage check: timed out") == "error" and G._pack_why("ERROR: repo token expired") == "error"
          and G._pack_why("ERROR: [youtube] tJbzMqJGH4k: AGE_VERIFICATION_REQUIRED", True) == "age_login")
    _lane6 = os.path.join(_x6, "lane_login.txt")
    with open(_lane6, "w") as _fh:                                 # (a file that exists: the pack hands yt-dlp a temp copy of whatever
        _fh.write("# Netscape HTTP Cookie File\n")                 #  cookie file its options name - security report 1, M-04)

    # ---- (2026-11-22 review F2) netproxy.home_lane(): the home connection is a download lane only with YTA_LANES_DIRECT on or no
    # usable proxy saved - lanes()' own "direct" lane rule. The real function on a test .env (never this PC's own; no network)
    _npe6 = (_NPX.ENV_FILE, _NPX.LANE_DIR, {k: os.environ.pop(k, None) for k in (_NPX.KEY, _NPX.KEYS, _NPX.DIRECT)})
    _NPX.ENV_FILE, _NPX.LANE_DIR = os.path.join(_x6, "np_test.env"), os.path.join(_x6, "lanes")
    try:
        _px6 = "http://u6:p6@203.0.113.7:8080"                     # (TEST-NET-3: a documentation address, never a real proxy)
        _hlc6 = [("", True), (f"YTA_PROXY={_px6}\n", False), (f"YTA_PROXY={_px6}\nYTA_LANES_DIRECT=1\n", True),
                 (f"YTA_PROXY={_px6}\nYTA_LANES_DIRECT=0\n", False), (f"YTA_PROXIES={_px6}\n", False), ("YTA_PROXY=nonsense\n", True)]
        _hlg6 = []
        for _env6, _hw6 in _hlc6:
            with open(_NPX.ENV_FILE, "w", encoding="utf-8") as _fh:
                _fh.write(_env6)
            _hlg6.append((_NPX.home_lane(), any(not l["proxy"] for l in _NPX.lanes())))
        check(f"netproxy.home_lane(): the home connection is a download lane with no proxy saved (or only an unusable one) or "
              f"YTA_LANES_DIRECT on - never with a proxy saved and it off (the default once proxies exist) - lanes()' own rule {_hlg6}",
              _hlg6 == [(w, w) for _e, w in _hlc6])
    finally:
        _NPX.ENV_FILE, _NPX.LANE_DIR = _npe6[0], _npe6[1]
        os.environ.update({k: v for k, v in _npe6[2].items() if v is not None})

    def _apply6(opts, force_direct=False):                         # a download proxy whose lane has its OWN YouTube login (a spare
        if not force_direct:                                       # account): netproxy sends the call through it, with that login in
            opts["proxy"] = "http://127.0.0.1:9"                   # place of cookies.txt (netproxy.with_lane_login)
            opts["cookiefile"] = _lane6
        return opts
    _NPX.apply = _apply6
    _wo6, _NPX.web_only = _NPX.web_only, (lambda: False)          # (2026-11-22 review: this PC's own .env never decides it here)
    _hl6, _NPX.home_lane = _NPX.home_lane, (lambda: True)         # (F2: the home connection is a download lane here - `direct on`)
    _ASKED.clear()
    said, jb = _pack(os.path.join(_x6, "lane1"), {"extended": lambda o: None if o.get("cookiefile") == _ck6 else _age6}, ["extended"])
    _a6 = [o for v, o in _ASKED if v == "tJbzMqJGH4k"]
    check(f"the age wall on the proxy's own spare login, the home connection a download lane: asked ONCE more with the member's own "
          f"cookies.txt on the home connection (no proxy) - it comes ({[(o.get('cookiefile') == _lane6, bool(o.get('proxy'))) for o in _a6]})",
          len(_a6) == 2 and _a6[0].get("cookiefile") == _lane6 and bool(_a6[0].get("proxy")) and _a6[1].get("cookiefile") == _ck6
          and not _a6[1].get("proxy") and os.path.exists(os.path.join(_x6, "lane1", "extended.mp4")) and not jb.get("failed")
          and any("own YouTube login" in s and "your own cookies.txt" in s for s in said))
    _ASKED.clear()
    said, jb = _pack(os.path.join(_x6, "lane2"), {"extended": _age6}, ["extended"])
    _a6 = [o for v, o in _ASKED if v == "tJbzMqJGH4k"]
    check(f"...the member's own login refused for age too: that one more try only, then 'age_login' with the Rockstar offer "
          f"({len(_a6)} sessions, {jb.get('failed')})", len(_a6) == 2 and jb.get("failed") == {"extended": "age_login"})
    _ASKED.clear()
    said, jb = _pack(os.path.join(_x6, "lane3"), {"extended": "ERROR: unable to download video data: HTTP Error 403: Forbidden"}, ["extended"])
    check(f"...another refusal on the proxy's login (HTTP 403) is no age wall: no second try, 'noplay' ({jb.get('failed')})",
          len([1 for v, _o in _ASKED if v == "tJbzMqJGH4k"]) == 1 and jb.get("failed") == {"extended": "noplay"})
    os.rename(_ck6, _ck6 + ".off")
    _ASKED.clear()
    said, jb = _pack(os.path.join(_x6, "lane4"), {"extended": _age6}, ["extended"])
    os.rename(_ck6 + ".off", _ck6)
    check(f"...no cookies.txt on this PC: nothing to try again with - 'age' ({jb.get('failed')})",
          len([1 for v, _o in _ASKED if v == "tJbzMqJGH4k"]) == 1 and jb.get("failed") == {"extended": "age"})

    # ---- (2026-11-22 review) that one more try is the HOME internet: never for a member who keeps all footage traffic on the proxies
    # (YTA_WEB_VIA_PROXY - the tick says "never my home internet") - and a bot check there (YouTube blocks the home internet: why
    # most members have proxies) stops no run: the proxy still works, the videos after the Extended Look still come through it
    _NPX.web_only = lambda: True
    for _hl5 in (True, False):                                     # (F2: the same whether the home connection is a download lane or not)
        _NPX.home_lane = lambda _v=_hl5: _v
        _ASKED.clear()
        _d5 = os.path.join(_x6, "lane5" + ("" if _hl5 else "b"))
        said, jb = _pack(_d5, {"extended": lambda o: None if o.get("cookiefile") == _ck6 else _age6}, ["extended"])
        _a6 = [o for v, o in _ASKED if v == "tJbzMqJGH4k"]
        miss = [s for s in said if "NOT downloaded" in s]
        _r5 = {o["name"]: o for o in G.pack()}["extended"]
        check(f"...'Send ALL footage web traffic through my proxies' ticked (the home connection {'a' if _hl5 else 'no'} download lane): "
              f"no try on the home internet - ONE YouTube session (the proxy's), the age wall kept - 'age_lane', its lane in the job "
              f"record for the page and `pack` (review F3) -, its line says the proxy's own spare login did not pass the age check: give "
              f"that proxy an age-verified spare account, or Rockstar's copy ({len(_a6)} sessions, {jb.get('failed')} {jb.get('lane')}, "
              f"{miss[:1]})",
              len(_a6) == 1 and bool(_a6[0].get("proxy")) and _a6[0].get("cookiefile") == _lane6
              and not any(not o.get("proxy") for _v, o in _ASKED) and not any("once more" in s for s in said)
              and jb.get("failed") == {"extended": "age_lane"} and jb.get("lane") == {"extended": "web"}
              and not os.path.exists(os.path.join(_d5, "extended.mp4"))
              and len(miss) == 1 and f"extended ({G.PACK_LANE['web']}" in miss[0] and "age-verified spare account" in miss[0]
              and "pack rockstar extended" in miss[0] and "own age" in miss[0] and (_r5["why"], _r5["lane"]) == ("age_lane", "web"))
    _NPX.web_only, _NPX.home_lane = (lambda: False), (lambda: True)
    _ex6 = open(G.EXTRA_P, "rb").read() if os.path.exists(G.EXTRA_P) else None
    _xl6 = G._extra_add([{"id": "NEWafterXL1", "title": "Grand Theft Auto VI: After the Extended Look", "dur": 60}], say=lambda *a, **k: None)
    _nx6 = (_xl6 or [{}])[0].get("name") or "?"                    # (a new official upload the watcher found: it comes after the Extended Look)
    _bot6 = "ERROR: [youtube] tJbzMqJGH4k: Sign in to confirm you're not a bot. Use --cookies-from-browser or --cookies for the authentication."
    _ASKED.clear()
    said, jb = _pack(os.path.join(_x6, "lane6"), {"extended": lambda o: _age6 if o.get("proxy") else _bot6}, ["extended", _nx6])
    _a6 = [o for v, o in _ASKED if v == "tJbzMqJGH4k"]
    miss = [s for s in said if "NOT downloaded" in s]
    check(f"...YouTube blocks the home internet: that one more try gets the bot check, and the run goes on - the next video comes "
          f"through the proxy ({_nx6}), the Extended Look keeps the age wall with its line - never 'YouTube is blocking this PC', never "
          f"'not tried' ({[(bool(o.get('proxy')), o.get('cookiefile') == _ck6) for o in _a6]}, {jb.get('failed')}, {miss[:1]})",
          [(bool(o.get("proxy")), o.get("cookiefile") == _ck6) for o in _a6] == [(True, False), (False, True)]
          and "NEWafterXL1" in [v for v, _o in _ASKED] and os.path.exists(os.path.join(_x6, "lane6", _nx6 + ".mp4"))
          and jb.get("failed") == {"extended": "age_lane"} and jb.get("lane") == {"extended": "home"}
          and len(miss) == 1 and f"extended ({G.PACK_LANE['home']}" in miss[0]
          and "pack rockstar extended" in miss[0] and "not tried" not in miss[0] and "blocking this PC" not in " ".join(said)
          and f"[gta6] pack ready: {_nx6}" in said)

    # ---- (2026-11-22 review F2) the home connection is no download lane (proxies saved, YTA_LANES_DIRECT off: the default once
    # proxies exist, and the proxies-youtube skill's `direct off` when YouTube blocks the home IP): that one more try never goes out
    # on it - the member's cookies.txt login never reaches YouTube from the home internet. The age wall stays, with its own line
    _NPX.home_lane = lambda: False
    _ASKED.clear()
    said, jb = _pack(os.path.join(_x6, "lane7"), {"extended": lambda o: None if o.get("cookiefile") == _ck6 else _age6}, ["extended", _nx6])
    _a6 = [o for v, o in _ASKED if v == "tJbzMqJGH4k"]
    miss = [s for s in said if "NOT downloaded" in s]
    check(f"...the home connection no download lane (proxies saved, YTA_LANES_DIRECT off): no try on the home internet - ONE YouTube "
          f"session for the Extended Look (the proxy's, its own login), none without the proxy or with cookies.txt, the age wall kept "
          f"('age_lane', lane 'off') with its line - your own internet is off for YouTube: give that proxy an age-verified second "
          f"Google account, or Rockstar's copy - and the next video still comes through the proxy ({len(_a6)} sessions, "
          f"{jb.get('failed')} {jb.get('lane')}, {miss[:1]})",
          len(_a6) == 1 and bool(_a6[0].get("proxy")) and _a6[0].get("cookiefile") == _lane6
          and not any(not o.get("proxy") or o.get("cookiefile") == _ck6 for _v, o in _ASKED) and not any("once more" in s for s in said)
          and jb.get("failed") == {"extended": "age_lane"} and jb.get("lane") == {"extended": "off"}
          and not os.path.exists(os.path.join(_x6, "lane7", "extended.mp4"))
          and "NEWafterXL1" in [v for v, _o in _ASKED] and os.path.exists(os.path.join(_x6, "lane7", _nx6 + ".mp4"))
          and f"[gta6] pack ready: {_nx6}" in said and any(f"not downloaded ({G.PACK_LANE['off']})" in s for s in said)
          and len(miss) == 1 and f"extended ({G.PACK_LANE['off']}" in miss[0] and "own internet is off for YouTube" in miss[0]
          and "age-verified second Google account" in miss[0] and "pack rockstar extended" in miss[0] and "own age" in miss[0]
          and ({o["name"]: o for o in G.pack()}["extended"]["why"], {o["name"]: o for o in G.pack()}["extended"]["lane"]) == ("age_lane", "off"))
    # ---- (2026-11-22 review F3) that lane's line reaches the console's pack listing too (it printed "it needs an age-verified
    # YouTube login (cookies.txt)" - the opposite of the fix), and a video that came prunes its lane from the job record
    _ow6, G.official_watch = G.official_watch, (lambda fresh=False, say=print: {})   # (the listing's daily look: never here)
    try:
        with _ctl.redirect_stdout(_io.StringIO()) as _lo6:
            G.main(["pack"])
    finally:
        G.official_watch = _ow6
    _ls6 = [ln for ln in _lo6.getvalue().splitlines() if ln.strip().startswith("extended ")]
    check(f"...`python -m studio.gta6 pack` lists the Extended Look with that lane's own line and Rockstar's copy "
          f"({[ln.strip()[:150] for ln in _ls6]})",
          len(_ls6) == 1 and f"YouTube did not give it ({G.PACK_LANE['off']})" in _ls6[0] and "pack rockstar extended" in _ls6[0])
    _ASKED.clear()
    G.MEDIA_D = os.path.join(_x6, "lane7")
    _FAIL.clear()
    G.pack_download(["extended"], say=lambda *a, **k: None)        # (the member gave the proxy an age-verified account: it comes)
    _jb7 = G.job("download")
    check(f"...and once it comes, the job record keeps neither its kind nor its lane ({_jb7.get('failed')}, {_jb7.get('lane')})",
          os.path.exists(os.path.join(_x6, "lane7", "extended.mp4")) and not (_jb7.get("failed") or {}).get("extended")
          and not (_jb7.get("lane") or {}).get("extended"))
    if _ex6 is None:
        os.remove(G.EXTRA_P)
    else:
        open(G.EXTRA_P, "wb").write(_ex6)
    _NPX.apply, _NPX.web_only, _NPX.home_lane = (lambda opts: None), _wo6, _hl6
    G.pack_rockstar, G._rk_fetch, G.ROOT = _keep6["pack_rockstar"], _keep6["_rk_fetch"], _keep6["ROOT"]

    # ---- Rockstar's own copy: only after the member's own age confirmation; the size, the free space, the time first
    _src6 = os.path.join(_x6, "rk_src.mp4")
    _sp.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=s=640x360:r=30", "-f", "lavfi", "-i", "sine=f=440",
             "-t", "3", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
             "-timecode", "00:00:00:00", _src6], check=True)     # (2026-11-16) a timecode track (tmcd), as Rockstar's real file has
    _tc6 = [s.get("codec_tag_string") for s in (json.loads(_sp.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_tag_string",
            "-of", "json", _src6], capture_output=True, text=True).stdout or "{}").get("streams") or [])]
    check(f"the test's Rockstar file is like Rockstar's real one: video, sound and a timecode track ({_tc6})", "tmcd" in _tc6)
    _RKS["data"] = open(_src6, "rb").read()
    _srv6 = _hs.ThreadingHTTPServer(("127.0.0.1", 0), _RkH)
    _thr.Thread(target=_srv6.serve_forever, daemon=True).start()
    os.environ["NO_PROXY"] = "127.0.0.1,localhost"
    FF = _copy.deepcopy(F6)
    _fe = next(o for o in FF["official"] if o["name"] == "extended")
    _fe["rockstar"] = dict(_fe["rockstar"], url=f"http://127.0.0.1:{_srv6.server_address[1]}/VI/GTAVI_An_Extended_Look.mp4",
                           bytes=len(_RKS["data"]))
    G.farm = lambda: FF
    G.MEDIA_D = os.path.join(_x6, "m3")
    G._job("download", failed={"extended": "age_lane"}, lane={"extended": "off"})   # (review F3: a proxy's login refused for age)
    _ENC.hw, _ENC.v, _ENC.hwdec = (lambda: None), (lambda: list(_ENC.X264)), (lambda: [])
    G.RK_SAY_EVERY = 0
    said = []
    sy = lambda *a, **k: said.append(" ".join(map(str, a)))       # noqa: E731
    try:
        G.pack_rockstar("extended", say=sy); refused = ""
    except SystemExit as e:
        refused = str(e)
    check(f"without the member's own age confirmation nothing starts: Rockstar is never asked; it says the age question, the size, "
          f"the free space, the conversion time and how the member confirms ({refused[:100]!r})",
          bool(refused) and not _RKS["reqs"] and "--member-confirmed-age" in refused and "confirm their age" in refused
          and "GB" in refused and "free space" in refused and " min" in refused)
    G._free_gb = lambda p: 2.0
    try:
        G.pack_rockstar("extended", confirmed=True, say=sy); low = ""
    except SystemExit as e:
        low = str(e)
    check(f"not enough free space (the file + its conversion + a margin): refused before anything downloads ({low[:100]!r})",
          bool(low) and not _RKS["reqs"] and "free space" in low and not os.path.exists(os.path.join(_x6, "m3", "extended.rockstar.part")))
    G._free_gb = lambda p: 99.0
    _RKS["drop"] = len(_RKS["data"]) // 3
    said.clear()
    try:
        G.pack_rockstar("extended", confirmed=True, say=sy); conv6 = ""
    except SystemExit as e:                                         # (2026-11-16: the timecode track failed the copy's check)
        conv6 = str(e)
    _out = os.path.join(_x6, "m3", "extended.mp4")
    _pr = _sp.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,height", "-of", "json", _out],
                  capture_output=True, text=True)
    _st6 = (json.loads(_pr.stdout or "{}") or {}).get("streams") or []
    check(f"the connection drops part way: it carries on with an HTTP Range from where it stopped, only on the same file (If-Range) "
          f"{_RKS['reqs']}", len(_RKS["reqs"]) >= 2 and _RKS["reqs"][1] == (f"bytes={_RKS['drop']}-", _RKS["etag"]))
    check(f"...a progress line as it goes {[s for s in said if '%' in s][:2]}", any("Rockstar" in s and "%" in s and "GB" in s for s in said))
    check(f"...converted to the pack's copy: h264, 1080p, video only - the game's sound and Rockstar's timecode track are never kept "
          f"({_st6} {conv6[:120]!r})", not conv6 and [s.get("codec_type") for s in _st6] == ["video"] and _st6[0].get("codec_name") == "h264"
          and _st6[0].get("height") == 1080)
    check("...with its encoder (studio.enc's choice) and an honest time estimate said before it runs",
          any("converting" in s and "processor" in s and " min" in s for s in said))
    check(f"...the Rockstar file is deleted once the copy checks out, and it says so {[s for s in said if 'deleted' in s][:1]}",
          not [f for f in os.listdir(os.path.join(_x6, "m3")) if "rockstar" in f] and any("deleted" in s for s in said))
    check("...then the one-time cut scan like the trailers; the age refusal is no longer the row's state (nor its lane - review F3)",
          SCANNED[-1:] == ["extended"] and G.job("rockstar").get("status") == "done"
          and not (G.job("download").get("failed") or {}).get("extended") and not (G.job("download").get("lane") or {}).get("extended")
          and {o["name"]: o for o in G.pack()}["extended"]["file"])
    G.MEDIA_D = os.path.join(_x6, "m4"); os.makedirs(G.MEDIA_D, exist_ok=True)
    _part = os.path.join(G.MEDIA_D, "extended.rockstar.part")
    _k6 = len(_RKS["data"]) // 2
    with open(_part, "wb") as _fh:
        _fh.write(_RKS["data"][:_k6])
    with open(_part + ".json", "w") as _fh:
        json.dump({"url": _fe["rockstar"]["url"], "etag": _RKS["etag"], "total": len(_RKS["data"])}, _fh)
    _RKS["reqs"].clear(); _RKS["drop"] = 0
    G.pack_rockstar("extended", confirmed=True, say=sy)
    check(f"a run that stopped (a restart): the next one carries on from the part already on this PC {_RKS['reqs'][:1]}",
          _RKS["reqs"][:1] == [(f"bytes={_k6}-", _RKS["etag"])] and os.path.exists(os.path.join(G.MEDIA_D, "extended.mp4")))
    G.MEDIA_D = os.path.join(_x6, "m5"); os.makedirs(G.MEDIA_D, exist_ok=True)
    _part = os.path.join(G.MEDIA_D, "extended.rockstar.part")
    with open(_part, "wb") as _fh:
        _fh.write(b"x" * _k6)                                      # a part of an OLDER version of Rockstar's file
    with open(_part + ".json", "w") as _fh:
        json.dump({"url": _fe["rockstar"]["url"], "etag": '"old"', "total": len(_RKS["data"])}, _fh)
    _RKS["reqs"].clear()
    G.pack_rockstar("extended", confirmed=True, say=sy)
    check("Rockstar changed the file since that part was saved: the server sends it whole (If-Range) and it starts over - the copy is right",
          _RKS["reqs"][:1] == [(f"bytes={_k6}-", '"old"')] and os.path.exists(os.path.join(G.MEDIA_D, "extended.mp4")))
    G.MEDIA_D = os.path.join(_x6, "m6")
    _bad6 = os.path.join(_x6, "not_rockstar.mkv")
    with open(_bad6, "wb") as _fh:
        _fh.write(b"y" * 1000)
    try:
        G.pack_rockstar("extended", confirmed=True, source=_bad6, say=sy); wrong = ""
    except SystemExit as e:
        wrong = str(e)
    check(f"--source: a file that is not Rockstar's own (not its exact size) is refused - never another copy ({wrong[:90]!r})",
          bool(wrong) and not os.path.exists(os.path.join(_x6, "m6", "extended.mp4")))
    _RKS["reqs"].clear(); said.clear()
    G.pack_rockstar("extended", confirmed=True, source=_src6, say=sy)
    check("--source: Rockstar's own file already on this PC is converted with no download, and kept where it is (it is the owner's)",
          os.path.exists(os.path.join(_x6, "m6", "extended.mp4")) and os.path.exists(_src6) and not _RKS["reqs"]
          and any("stays" in s for s in said))
    G.MEDIA_D = os.path.join(_x6, "m9")                             # (2026-11-16 review) Rockstar's file is in use when the copy is
    _p9, _rm6 = os.path.join(G.MEDIA_D, "extended.rockstar.part"), os.remove   # done: an antivirus scan, an ffmpeg a closed studio left

    def _rm_busy(p, *a, **k):                                       # running - its delete fails
        if str(p).endswith(".rockstar.part"):
            raise PermissionError(13, "The process cannot access the file because it is being used by another process", str(p))
        return _rm6(p, *a, **k)
    _RKS["reqs"].clear(); said.clear()
    os.remove = _rm_busy
    try:
        G.pack_rockstar("extended", confirmed=True, say=sy)
    finally:
        os.remove = _rm6
    _sl9 = [s for s in said if "rockstar.part" in s]
    check(f"Rockstar's file cannot be deleted when the copy is done (in use): it never says 'deleted' - it names the file still on this "
          f"PC and its size {_sl9[:1]}", os.path.isfile(_p9) and os.path.exists(os.path.join(G.MEDIA_D, "extended.mp4"))
          and not any("is deleted" in s for s in said) and any(_p9 in s and re.search(r"\d (GB|MB)\b", s) for s in _sl9))
    _RKS["reqs"].clear(); said.clear()
    G.pack_rockstar("extended", confirmed=True, say=sy)
    check(f"...the next Get it from Rockstar (it is in the pack already: nothing downloads) deletes what is left, and says so {said[:1]}",
          not os.path.exists(_p9) and not os.path.exists(_p9 + ".json") and not _RKS["reqs"] and any(_p9 in s for s in said))
    with open(_p9, "wb") as _fh:
        _fh.write(b"z" * 1000)                                      # (left again)
    _pack(G.MEDIA_D, {}, ["extended"])
    check("...and so does the pack step (Download the pack, python -m studio.gta6 pack download)", not os.path.exists(_p9))
    _lc, _hc = G._rk_minutes(1609, "nvenc")
    _lp, _hp = G._rk_minutes(1609, None)
    check(f"the time estimate: a range from the video's length, a graphics card faster than the processor (card {_lc}-{_hc} min, "
          f"processor {_lp}-{_hp} min)", 0 < _lc < _hc and 0 < _lp < _hp and _lc < _lp and _hc < _hp)
    G.farm = _keep6["farm"]
    G.MEDIA_D = os.path.join(_x6, "m0")
    _inf = G.rockstar_info("extended")
    check(f"rockstar_info (the page's box, the console): the size, the free space, what it needs, the conversion time "
          f"({ {k: _inf.get(k) for k in ('gb', 'free_gb', 'need_gb', 'out_gb', 'conv_min', 'enc')} })",
          _inf["gb"] == 14.1 and _inf["need_gb"] >= 14.1 + _inf["out_gb"] and _inf["space_ok"] and len(_inf["conv_min"]) == 2 and "enc" in _inf)

    # ---- the new-upload watcher: Rockstar's channel, once a day, under the YouTube turn + lock, quiet when it cannot
    _LIST6 = [{"id": "NEWlaunch02", "title": "Grand Theft Auto VI: Launch Trailer 2", "duration": 125, "timestamp": 1763510400},
              {"id": "RDOupdate01", "title": "Red Dead Online: Blood Money Update", "duration": 90},
              {"id": "LIVEgta6xx1", "title": "Grand Theft Auto VI: Launch Day Stream", "live_status": "is_upcoming"},
              {"id": "_yl5ELcmugI", "title": "Grand Theft Auto VI: Pre-Load Now", "duration": 30},
              {"id": "OLDgta6xxx1", "title": "Grand Theft Auto VI Trailer 2 (Audio Description)", "duration": 170}]
    W_CALLS, HELD6, W_ERR = [], {"turn": False, "lock": False}, []

    class _Held:
        def __init__(self, k):
            self.k = k

        def __enter__(self):
            HELD6[self.k] = True
            return self

        def __exit__(self, *a):
            HELD6[self.k] = False
            return False

        def touch(self):
            pass

    class _FakeList:
        def __init__(self, o):
            self.o = o

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def extract_info(self, url, download=True):
            W_CALLS.append((url, dict(HELD6), download, self.o.get("extract_flat")))
            if W_ERR:
                raise Exception(W_ERR[0])
            return {"entries": [dict(e) for e in _LIST6]}

    sys.modules["yt_dlp"] = types.SimpleNamespace(YoutubeDL=_FakeList)
    _TF.yt_turn = lambda slug, what, say=None, keep=None: _Held("turn")
    _YL.YtLock = lambda what=None, wait=None: _Held("lock")
    _SCx._ydl_base = lambda: {"quiet": True}
    G._yt_blocked = lambda: ""
    G.MEDIA_D = os.path.join(_x6, "m7")
    said.clear()
    _wv = G.official_watch(say=sy)
    _cid = G.farm()["official_channel"]
    check(f"the watcher reads Rockstar's channel ONCE: a flat list (no video page), under Team mode's YouTube turn and this PC's YouTube "
          f"lock {W_CALLS}", len(W_CALLS) == 1 and W_CALLS[0][0] == f"https://www.youtube.com/channel/{_cid}/videos"
          and W_CALLS[0][1] == {"turn": True, "lock": True} and W_CALLS[0][2] is False and bool(W_CALLS[0][3]))
    check(f"...it names the official GTA VI uploads newer than the newest one farm.json knows - not Red Dead, not an upcoming stream, not "
          f"an older one {[v['id'] for v in _wv.get('new', [])]}", [v["id"] for v in _wv.get("new", [])] == ["NEWlaunch02"])
    _nm6 = ((_wv.get("new") or [{}])[0]).get("name") or "?"
    rows = {o["name"]: o for o in G.pack()}
    check(f"...it is in this PC's pack at once (its own git-ignored list - no tracked file changes), marked NEW, its moments still to come "
          f"({_nm6})", _nm6 in rows and rows[_nm6].get("extra") and rows[_nm6]["new"] and rows[_nm6]["pending"] and not rows[_nm6]["file"])
    _gi = [_sp.run(["git", "check-ignore", "-q", f], cwd=ROOT).returncode for f in ("library/gta6/pack_extra.json", "library/gta6/official_watch.json")]
    check(f"...the watcher's two files are git-ignored (an update never sees them as the member's own changes) {_gi}", _gi == [0, 0])
    check(f"...and the console names it with the command that brings it {[s for s in said if 'NEW' in s][:1]}",
          any("NEW" in s and "Launch Trailer 2" in s and f"pack download {_nm6}" in s for s in said))
    sys.modules["yt_dlp"] = types.SimpleNamespace(YoutubeDL=_FakeYDL)
    _DL.clear()
    said2, jb = _pack(os.path.join(_x6, "m7"), {}, [_nm6])
    check("Download the pack brings it like the trailers (the YouTube turn, video only)",
          os.path.exists(os.path.join(_x6, "m7", _nm6 + ".mp4")) and "GTA 6 footage pack" in _DL)
    sys.modules["yt_dlp"] = types.SimpleNamespace(YoutubeDL=_FakeList)
    _n0 = len(W_CALLS)
    G.official_watch(say=sy)
    check("at most once a day: another look the same day asks YouTube nothing (its answer is cached)", len(W_CALLS) == _n0)
    _p7 = os.path.join(G.MEDIA_D, "extended.rockstar.part")         # (2026-11-16 review) what a Rockstar run could not delete
    for _f7 in ("extended.mp4", "extended.rockstar.part"):
        with open(os.path.join(G.MEDIA_D, _f7), "wb") as _fh:
            _fh.write(b"x" * 100)
    G.official_watch(say=sy)
    check("...each look (the page's once a day, the console's pack step) also deletes what a Rockstar run could not, once its copy is "
          "in the pack - no YouTube request for it", not os.path.exists(_p7) and len(W_CALLS) == _n0)
    os.remove(os.path.join(G.MEDIA_D, "extended.mp4"))

    def _age_watch(h=25):
        wj = json.load(open(G.WATCH_P, encoding="utf-8"))
        wj["tried"] = float(wj.get("tried") or 0) - h * 3600
        json.dump(wj, open(G.WATCH_P, "w", encoding="utf-8"))
    _age_watch()
    G.official_watch(say=sy)
    check("...a day later it reads the list again", len(W_CALLS) == _n0 + 1)
    _age_watch()
    W_ERR.append("ERROR: [youtube:tab] Unable to download API page: <urlopen error [Errno 11001] getaddrinfo failed>")
    try:
        _wq = G.official_watch(say=sy); _quiet = True
    except BaseException:                                         # noqa: BLE001
        _wq, _quiet = {}, False
    check("offline: it fails quietly - nothing raised, the pack and the new video it found stay as they were",
          _quiet and [v["id"] for v in _wq.get("new", [])] == ["NEWlaunch02"] and _nm6 in {o["name"] for o in G.pack()})
    W_ERR.clear()
    _age_watch()
    G._yt_blocked = lambda: "YouTube blocked this PC for about an hour"
    _n1 = len(W_CALLS)
    G.official_watch(say=sy)
    check("YouTube blocks this PC right now: no request at all (quiet)", len(W_CALLS) == _n1)
    G._yt_blocked = lambda: ""
    _TF.yt_turn = lambda *a, **k: (_ for _ in ()).throw(SystemExit("[team] Team mode could not check the team's YouTube turn"))
    try:
        G.official_watch(say=sy); _tq = True
    except BaseException:                                         # noqa: BLE001
        _tq = False
    check("Team mode's YouTube turn cannot be had: no YouTube request, quiet (never beside the other PC)", _tq and len(W_CALLS) == _n1)
    _TF.yt_turn = lambda slug, what, say=None, keep=None: _Held("turn")
    FF2 = _copy.deepcopy(G.farm())
    FF2["official"].append({"id": "NEWlaunch02", "name": "launch2", "title": "Grand Theft Auto VI: Launch Trailer 2", "seconds": 125})
    G.farm = lambda: FF2
    G._adopt(say=sy)
    check("the next pack update lists it (as launch2): this PC's copy takes the shipped name - no second download - and leaves the extra list",
          os.path.exists(os.path.join(_x6, "m7", "launch2.mp4")) and not os.path.exists(os.path.join(_x6, "m7", _nm6 + ".mp4"))
          and not G._extras() and {o["name"]: o for o in G.pack()}["launch2"]["file"])
    G.farm = _keep6["farm"]

    # ---- the page: the pack card's watcher line + Get it from Rockstar (POST in WORK), GET /api/gta6 starts the look by itself
    from app import gta6_api as GA6, server as SV6
    c6 = SV6.app.test_client()
    G.MEDIA_D = os.path.join(_x6, "m8")
    G._extra_add([{"id": "NEWlaunch02", "title": "Grand Theft Auto VI: Launch Trailer 2", "dur": 125}], say=sy)   # (found again)
    _age_watch()
    GA6._WATCH_BG["t"] = 0
    _nbw = BG.count("official_watch")
    _v6 = c6.get("/api/gta6").get_json() or {}
    check("GET /api/gta6: the pack card's watcher line (the new official video) and the look started by itself when a day old - in the "
          "background (recorded here, never run)", BG.count("official_watch") == _nbw + 1 and [v["id"] for v in (_v6.get("watch") or {}).get("new", [])]
          == ["NEWlaunch02"] and "rockstar" in (_v6.get("jobs") or {}))
    c6.get("/api/gta6")
    check("...once - not again at the next page poll", BG.count("official_watch") == _nbw + 1)
    G._job("rockstar", status="done")
    G._job("download", status="done")
    _nb = BG.count("pack_rockstar")
    _r1 = c6.post("/api/gta6/pack/rockstar", json={"name": "extended"})
    _r2 = c6.post("/api/gta6/pack/rockstar", json={"name": "extended", "confirm_age": "yes"})
    check("POST /api/gta6/pack/rockstar: without the member's own age confirmation (confirm_age: true) it is refused - nothing starts",
          _r1.status_code == 400 and (_r1.get_json() or {}).get("code") == "age" and _r2.status_code == 400 and BG.count("pack_rockstar") == _nb)
    check("...a video with no Rockstar copy is refused", c6.post("/api/gta6/pack/rockstar", json={"name": "trailer1", "confirm_age": True}).status_code == 400)
    G._free_gb = lambda p: 3.0
    _r4 = c6.post("/api/gta6/pack/rockstar", json={"name": "extended", "confirm_age": True})
    check(f"...not enough free space: 409 with the numbers, nothing starts ({str((_r4.get_json() or {}).get('error', ''))[:70]})",
          _r4.status_code == 409 and (_r4.get_json() or {}).get("code") == "space" and BG.count("pack_rockstar") == _nb)
    G._free_gb = lambda p: 99.0
    _bgr6, _BGK6 = G._bg, []
    G._bg = lambda fn, *a, **k: (_BGK6.append(k), _bgr6(fn, *a, **k))[1]   # noqa: E731 - (2026-11-16 review) its thread's name too
    try:
        _r5 = c6.post("/api/gta6/pack/rockstar", json={"name": "extended", "confirm_age": True})
    finally:
        G._bg = _bgr6
    check("...with the member's confirmation and the space: the job starts in the background (recorded here, never run)",
          _r5.status_code == 200 and BG.count("pack_rockstar") == _nb + 1)
    G._job("rockstar", status="running", pid=os.getpid(), video="extended")
    check("...one at a time: busy while it runs (409)",
          c6.post("/api/gta6/pack/rockstar", json={"name": "extended", "confirm_age": True}).status_code == 409)
    G._job("rockstar", status="done")
    _tn6 = str((_BGK6[-1:] or [{}])[0].get("thread") or "")
    _ev6 = _thr.Event()
    _t6 = _BG_REAL(lambda *a, **k: _ev6.wait(20), thread="gta6-rockstar-extended")   # the real _bg: a stand-in job, nothing fetched
    _busy6 = SV6._busy_now()
    _ev6.set(); _t6.join(5)
    _ev6b = _thr.Event()
    _tc6 = _thr.Thread(target=_ev6b.wait, args=(20,), daemon=True, name="gta6-rockstar-convert")
    _tc6.start()
    _busy6b = SV6._busy_now()
    _ev6b.set(); _tc6.join(5)
    check(f"a studio restart waits for Get it from Rockstar (a 14 GB download + up to an hour of conversion - a restart killed it, and "
          f"its ffmpeg ran on): the job runs in a thread named for it ({_tn6}, {_t6.name}) and the restart's busy check names it, the "
          f"conversion too ({_busy6!r} / {_busy6b!r})",
          _tn6 == "gta6-rockstar-extended" and _t6.name == _tn6 and bool(_busy6) and "Rockstar" in _busy6 and _busy6b == _busy6
          and 'name="gta6-rockstar-convert"' in open(os.path.join(ROOT, "studio", "gta6.py"), encoding="utf-8").read())
    _gi6 = c6.get("/api/gta6/pack/rockstar/extended")
    _gj6 = _gi6.get_json() or {}
    check(f"GET /api/gta6/pack/rockstar/extended: what the page's box shows BEFORE anything downloads - the size, the free space, the "
          f"need, the conversion time ({ {k: _gj6.get(k) for k in ('gb', 'free_gb', 'need_gb', 'conv_min')} })",
          _gi6.status_code == 200 and _gj6.get("gb") == 14.1 and _gj6.get("need_gb", 0) > 14.1 and len(_gj6.get("conv_min") or []) == 2)
    check("the new route is new work: in the server's WORK set (refused while the 48-hour update rule stops this copy)",
          "gta6.gta6_pack_rockstar" in SV6.WORK and "gta6.gta6_pack_rockstar" not in SV6.OPEN)
    _pg6 = open(os.path.join(ROOT, "app", "static", "gta6.html"), encoding="utf-8").read()
    _I6 = {lg: json.load(open(os.path.join(ROOT, "app", "static", "i18n", lg + ".json"), encoding="utf-8"))
           for lg in ("en", "de", "es", "pt-BR", "fr", "nl", "ar")}
    _keys6 = sorted(set(re.findall(r"gta6\.pack\.(?:rk|watch)_[a-z_]+", _pg6)))
    _gm6 = re.search(r"async function rkGo\(\)\{[^\n]*", _pg6)
    check(f"the page: its own Rockstar box (the age question with a box the member ticks, the size, the free space, the conversion time), "
          f"POST /api/gta6/pack/rockstar only with confirm_age, the watcher's new-video line - every text in the 7 languages ({len(_keys6)} keys)",
          all(x in _pg6 for x in ('<dialog id="rkDlg"', 'id="rkAge"', "/api/gta6/pack/rockstar", "confirm_age:true", 'id="packNew"'))
          and bool(_gm6) and '$("#rkAge").checked' in _gm6.group(0) and len(_keys6) >= 10
          and all(all(k in L for k in _keys6) for L in _I6.values()))
    _ps6 = re.search(r"function packSt\(o,rj\)\{.*?\n(?=function )", _pg6, re.S)
    check("the page (2026-11-21, bug mwngxwor): the row of a video Rockstar has offers Get it from Rockstar for ANY refusal and says "
          "why in one line (the age wall, a login YouTube still age-checks, no copy this PC may download, a block, an error); Today's "
          "step 1 is not held by it - every text in the 7 languages",
          bool(_ps6) and "if(o.why&&o.rockstar)" in _ps6.group(0) and "packWhy(o)" in _ps6.group(0)
          and 'const REFUSED=["age","age_lane","age_login","noplay","blocked"];' in _pg6
          and "have=P.every(o=>o.file||(REFUSED.includes(o.why)&&o.rockstar))" in _pg6
          and all(all(k in L for k in ("gta6.pack.why_age_login", "gta6.pack.why_noplay", "gta6.pack.refused_left", "gta6.pack.why_age_lane",
                                       "gta6.pack.age_lane_left")) for L in _I6.values()))
    # (2026-11-22 review F3 + F6) the page's own code, run in node: what YouTube REFUSED (the age wall - also on a download proxy's own
    # login, "age_lane" -, a login YouTube still age-checks, no copy this PC may download, a block) waits for the member's Get it from
    # Rockstar - Today's step 1 is ticked and the card names it; a plain download ERROR is no refusal: step 1 keeps its Download button
    # and the card its size line (it was shown as YouTube refusing it: step 1 ticked, the card pointing at the 14 GB copy)
    _rf6 = [re.search(p_, _pg6) for p_ in (r"const REFUSED=\[[^\]\n]*\];", r"function packWhy\(o\)\{.*?\}\n", r",have=(P\.every\(.*?\));\n",
                                            r"aged=(miss\.filter\(.*?\)),all=", r"(miss\.length===aged\.length\?.*?:t\(\"gta6\.pack\.size_hint\"\))")]
    _nd6 = shutil.which("node")
    if _nd6 and all(_rf6):
        _js6 = ("const t=(k,p)=>k,th=t,I18N={list:a=>a.join(', ')};\n" + _rf6[0].group(0) + "\n" + _rf6[1].group(0)
                + f"const have=P=>{_rf6[2].group(1)};\n"
                + f"const msg=P=>{{const miss=P.filter(o=>!o.file),aged={_rf6[3].group(1)};return {_rf6[4].group(1)};}};\n"
                + "const rk={bytes:14115273308,url:'x'},one={name:'trailer1',title:'Trailer 1',file:true},C={};\n"
                + "for(const w of ['age','age_lane','age_login','noplay','blocked','error',null]){const o={name:'extended',title:'XL',"
                  "file:false,why:w,rockstar:rk},P=[one,o];C[String(w)]=[have(P),msg(P),w?packWhy(o):null];}\n"
                + "console.log(JSON.stringify(C));\n")
        _jf6 = os.path.join(_x6, "pack_page_test.js")
        with open(_jf6, "w", encoding="utf-8") as _fh:
            _fh.write(_js6)
        _pr6 = _sp.run([_nd6, _jf6], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
        try:
            _pc6 = json.loads(_pr6.stdout)
        except ValueError:
            _pc6 = {}
        _P = "gta6.pack."
        _want6 = {"age": [True, _P + "age_left", _P + "why_age"], "age_lane": [True, _P + "age_lane_left", _P + "why_age_lane"],
                  "age_login": [True, _P + "refused_left", _P + "why_age_login"], "noplay": [True, _P + "refused_left", _P + "why_noplay"],
                  "blocked": [True, _P + "refused_left", _P + "why_blocked"], "error": [False, _P + "size_hint", _P + "why_error"],
                  "null": [False, _P + "size_hint", None]}            # (null: not tried yet - YouTube asked this PC to wait)
        check(f"the page: a refusal - the age wall on a download proxy's own login too - ticks Today's step 1 and the card names it "
              f"(age_lane: its own line); a plain download error keeps the try-again path (step 1's Download button, the size line) "
              f"- its row still says why ({ {k: v for k, v in _pc6.items() if v != _want6.get(k)} or 'all as wanted'} "
              f"{_pr6.stderr.strip()[-160:]})", _pc6 == _want6)
    else:
        check(f"the page's REFUSED / have / aged / card lines are where this check reads them ({[bool(m_) for m_ in _rf6]}; no node: "
              f"{not _nd6})", all(_rf6))
    _st6b = re.search(r'\$\("#st1b"\)\.innerHTML=have\?`[^`]*`', _pg6)   # (2026-11-16 review)
    check("Today's step 1 counts only the moments on this PC: a video YouTube refused for age (waiting for the member's own Get it from "
          "Rockstar) no longer holds the step, and its moments are not counted as ready",
          bool(_st6b) and "P.filter(o=>o.file).reduce((a,o)=>a+o.shots,0)" in _st6b.group(0))
    check("the page never promises that Get it from Rockstar carries on by itself after a restart (a restart waits for it; a closed "
          "studio stops it): its running line names the button that resumes it, in every language",
          all(L["gta6.pack.rk_head"] in L["gta6.pack.rk_running"] for L in _I6.values())
          and "If the studio restarts, it carries on" not in _I6["en"]["gta6.pack.rk_running"])
except Exception as e:                                             # noqa: BLE001
    import traceback; traceback.print_exc()
    check(f"the Extended Look / watcher checks ran ({type(e).__name__}: {e})", False)
finally:
    for _k, _v in _keep6.items():
        if _v is not None:
            setattr(G, _k, _v)
    (_YL.downloading, _YL.YtLock, _NPX.apply, _NPX.web_only, _NPX.home_lane, _time.sleep, _TF.yt_turn, _ENC.hw, _ENC.v, _ENC.hwdec,
     _SCx._ydl_base, _mods6, _np6) = _keep6b
    for _k, _v in _mods6.items():
        if _v is None:
            sys.modules.pop(_k, None)
        else:
            sys.modules[_k] = _v
    if _np6 is None:
        os.environ.pop("NO_PROXY", None)
    else:
        os.environ["NO_PROXY"] = _np6
    if _srv6 is not None:
        _srv6.shutdown()
        _srv6.server_close()
    shutil.rmtree(_x6, ignore_errors=True)

print("pack download with a login: the player clients THIS PC's yt-dlp really asks (offline - a made-up login, no network; bug mwngxwor)")
try:
    import http.cookiejar as _cj7, yt_dlp as _yd7                                          # noqa: E402
    from yt_dlp.extractor.youtube import _base as _yb7                                     # noqa: E402

    def _asked7(pc):
        """(logged in?, the clients yt-dlp asks) for these player_client options with a made-up YouTube login in its cookie jar"""
        y = _yd7.YoutubeDL({"quiet": True, "no_warnings": True, "extractor_args": {"youtube": {"player_client": list(pc)}}})
        for n, v in (("LOGIN_INFO", "x"), ("SAPISID", "x/y")):    # (made-up values: they only make yt-dlp count it as logged in)
            y.cookiejar.set_cookie(_cj7.Cookie(0, n, v, None, False, ".youtube.com", True, True, "/", True, True,
                                               int(_time.time()) + 3600, False, None, None, {}))
        ie = y.get_info_extractor("Youtube")
        ie._jsc_director = types.SimpleNamespace(providers={"node": types.SimpleNamespace(is_available=lambda: True)})  # (Node: the pack's)
        ie.report_warning = lambda *a, **k: None
        return ie.is_authenticated, list(ie._get_requested_clients(G.WATCH + "tJbzMqJGH4k", {}, False))

    def _free7(c):
        """this client uses the login AND gives its https / DASH streams without a PO token (the pack has none) - and is no embedded
        player (YouTube plays no age-restricted video in one: yt-dlp's own 'embedding is disabled' path)"""
        C, P = _yb7.INNERTUBE_CLIENTS[c], _yb7.StreamingProtocol
        pol = C.get("GVS_PO_TOKEN_POLICY") or {}
        return (bool(C.get("SUPPORTS_COOKIES")) and "embedded" not in c
                and not any(getattr(pol.get(p), "required", False) for p in (P.HTTPS, P.DASH)))
    _a7, _old7 = _asked7(G.PACK_CLIENTS)
    _b7, _new7 = _asked7(G.PACK_LOGIN_CLIENTS)
    check(f"yt-dlp {_yd7.version.__version__} with a login: the pack's login clients reach one that uses the login and needs no PO "
          f"token - an age-verified login can get its stream ({_new7}; the no-login clients asked with a login: {_old7}, of them usable "
          f"so: {[c for c in _old7 if _free7(c)]})", _a7 and _b7 and any(_free7(c) for c in _new7))
except (ImportError, AttributeError, KeyError, TypeError) as e:                            # (yt-dlp's insides moved: said, not failed)
    print(f"  ..   not checked: this yt-dlp's insides moved ({type(e).__name__}: {e})")

print("docs")
from tools._docs import docs_text                   # noqa: E402  CLAUDE.md + the .claude/skills (this section: the gta6-farm skill)
md = docs_text()
check("the docs have the GTA 6 Farm section", "## GTA 6 Farm" in md and "studio.gta6 place" in md and "check7" in md)
check("the docs explain the notes, Add my style and the Clips desk", all(x in md for x in ("notes --add", "Add my style", "Clips desk", "reap my stream")))
wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
check("What's new has the GTA 6 Farm entry", any(e["id"] == "2026-11-04-gta6-farm" for e in wn))
check("the gta6-farm skill (2026-11-16): the Extended Look's two paths - YouTube first, Rockstar's copy only after the member's own age "
      "confirmation - and the new-upload watcher",
      all(x in md for x in ("pack rockstar extended", "--member-confirmed-age", "never answer", "pack_extra.json", "at most once a day")))
_wids = [e["id"] for e in wn]
_wx = next((e for e in wn if e["id"] == "2026-11-16-gta6-extended-look"), {})
_wi = _wids.index(_wx["id"]) if _wx else -1
_wtx = json.dumps(_wx, ensure_ascii=False)
# (2026-11-16 builder: newer Fix entries may sit above it - the next push's own Fix entry at the head of the Fix block must never
# break this suite; the same rule as reaper_drawn's: it stays in the Fix block's head run, below the feature entries)
_wff = next((j for j, x in enumerate(wn) if str(x.get("title", "")).startswith(("Fix:", "Fixes:"))), -1)
# (2026-11-17: a newer MAJOR release goes on top of V5 - Smart finder's unlock -, CLAUDE.md "After every update": above V5 only
# such entries, never a Fix or a V5.1 point entry)
_wv5 = _wids.index("2026-11-16-v5") if "2026-11-16-v5" in _wids else -1
_wv5top = _wv5 >= 0 and all(not str(x.get("title", "")).startswith(("Fix:", "Fixes:", "V5.1")) for x in wn[:_wv5])
check(f"What's new: ONE entry names both videos - a Fix: in the Fix block's head run (newer Fix entries may sit above it), V5 stays "
      f"on top - only a newer major release above it ({_wi})",
      _wv5top and _wi > 2 and _wx["title"].startswith("Fix:") and 0 <= _wff <= _wi
      and all(str(x.get("title", "")).startswith(("Fix:", "Fixes:")) for x in wn[_wff:_wi + 1])
      and str(wn[_wi + 1].get("title", "")).startswith("Fix:") and "Extended Look" in _wtx and "Pre-Load Now" in _wtx
      and _wx.get("try") and not any(x in _wtx for x in (".py", "studio.", "/api/", "--")))
_wp = next((e for e in wn if e["id"] == "2026-11-16-gta6-whole-picture"), {})       # (2026-11-16, bug mwjmxkk5)
_wpi = _wids.index(_wp["id"]) if _wp else -1
_wpt = json.dumps(_wp, ensure_ascii=False)
# (2026-11-17, the rebase on main: V5 stays on top - only a newer major release above it, Smart finder's unlock -, never a Fix or a
# V5.1 point entry: _wv5top, the Extended Look check's rule just above)
check(f"What's new: the GTA 6 whole-picture fix is a Fix: in the Fix block's head run, above the pack's own entry (newer Fix entries "
      f"may sit above it; the feature entries before the block keep their order, V5 on top - only a newer major release above it) - "
      f"one item that names Trailer 2 and the blurred copy, in the member's words ({_wpi})",
      _wv5top and _wpi > 2 and str(_wp.get("title", "")).startswith("Fix:") and 0 < _wff <= _wpi < _wi
      and all(str(x.get("title", "")).startswith(("Fix:", "Fixes:")) for x in wn[_wff:_wpi + 1])
      and not str(wn[_wff - 1].get("title", "")).startswith(("Fix:", "Fixes:")) and len(_wp.get("items") or []) == 1
      and "Trailer 2" in _wpt and "blurred copy" in _wpt and _wp.get("try") and not any(x in _wpt for x in (".py", "studio.", "/api/", "--")))
_wl = next((e for e in wn if e["id"] == "2026-11-21-gta6-extended-login"), {})          # (2026-11-21, bug mwngxwor)
_wli = _wids.index(_wl["id"]) if _wl else -1
_wlt = json.dumps(_wl, ensure_ascii=False)
check(f"What's new: the age-verified login fix is a Fix: in the Fix block's head run (newer Fix entries may sit above it; V5 on top) - "
      f"the Extended Look with an age-verified login, any refusal offers Get it from Rockstar, in the member's words ({_wli})",
      _wv5top and _wli > 2 and _wl["title"].startswith("Fix:") and 0 <= _wff <= _wli
      and all(str(x.get("title", "")).startswith(("Fix:", "Fixes:")) for x in wn[_wff:_wli + 1])
      and "Extended Look" in _wlt and "age-verified" in _wlt and "Get it from Rockstar" in _wlt and _wl.get("try")
      and not any(x in _wlt for x in (".py", "studio.", "/api/", "--")))
from tools._docs import docs_file                    # noqa: E402
_g6s = docs_file("gta6-farm")
check("the gta6-farm skill: a letterboxed trailer's whole picture on its own blurred copy, the 1.06 push, place --recut for a video placed "
      "before the fix - 'letterbox cropped' is gone from the docs",
      all(x in _g6s for x in ("blurred copy", "1.06", "--recut")) and "letterbox cropped" not in md)
check("(2026-11-22 review F5) the age guidance names WHICH login - an age-verified SECOND Google account that owns no channel, never the "
      "channel's own, or Get it from Rockstar: the What's new item and the gta6-farm skill's two-paths line (PACK_WHY: the pack checks)",
      "from an age-verified second Google account that owns no channel - never your channel's account - or use Get it from Rockstar" in _wlt
      and "from an age-verified SECOND Google account that owns no channel, never their channel's account - or Get it from Rockstar" in _g6s)

print("isolation")
check("no connection out of this PC and no headless Claude during the whole test"
      + (f" - blocked: {sorted(set(NET))[:5]} {HEADLESS[:2]}" if NET or HEADLESS else ""), not NET and not HEADLESS)
check("the page asked for its news refresh (no news file here) - recorded, never run (the format numbers' refresh too, unless a "
      "YouTube download runs on this PC right now)", "news" in BG)
print(f"  ..   page jobs recorded (never run): {sorted(set(BG))}")
shutil.rmtree(os.environ["YTA_SCRIPT_LAB"], ignore_errors=True)
shutil.rmtree(_G0, ignore_errors=True)
print(f"\n{ok} ok, {bad} failed")
sys.exit(1 if bad else 0)
