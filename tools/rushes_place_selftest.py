"""studio.rushes: `place` keeps every pick inside its camera take, and `download` frees the project lock before the pre-scan.
Fake films (ffmpeg lavfi colours), hand-written cut lists, a fake yt-dlp - no network, no YouTube, temp folders only.
  .venv\\Scripts\\python.exe tools\\rushes_place_selftest.py        -> "ALL OK (N checks)" or the failed checks (exit 1)
1. place (2026-11-08, a Learjet crash video: picks slid off a cut into OTHER takes of their film - a fire scene became a press
   conference, cockpit picks landed on takes with burnt-in labels): a pick whose shot runs over a cut stays inside its take; a
   take too short -> a still of the picked moment, same take; a clean pick is cut where it is; "window" and "layout" picks work
   exactly as before; the take from segments.json when the film has no cut list; a film never catalogued is scanned once; a
   re-place of unchanged picks is all "unchanged"; a clip an older place slid into another take is cut again (and said).
2. download: the project lock is held while the films download and released before the catalog pre-scan ends (the footage
   fetch waited 4+ min for it); download still returns only after the pre-scan.
3. the cache files a pre-scan and a catalog share: a catalog in ANOTHER process during a pre-scan scans each film once (it
   waits for the film being scanned), every file is whole, cuts.json keeps every film; two processes saving cut lists at once
   lose none and no reader sees half a file; a scan lock left by a dead run is taken over.
"""
import contextlib, io, json, os, re, shutil, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ["YTA_NO_CUT_CACHE"] = "1"                    # never put the test films into %TEMP%/yta_cutscan
for k in ("YTA_PROXY", "YTA_PROXIES", "YTA_LANES_DIRECT", "YTA_MAX_LANES", "YTA_LANES_COOKIES"):
    os.environ.pop(k, None)
from studio import rushes, joblock, netproxy, enc as ENC  # noqa: E402

N, BAD = [0], []


def ok(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what); print("FAIL", what)
    else:
        print("  ok ", what)


TMP = tempfile.mkdtemp(prefix="rushes_place_selftest_")
os.chdir(TMP)                                            # joblock's projects/<slug>/.fetch.lock is relative to the working folder
rushes.ROOT = TMP
rushes.VF = "scale=320:180,fps=30,format=yuv420p"      # small clips: the cut logic is under test, not the 1080p encode
_VFILL = "scale=100:180,pad=320:180:110:0,setsar=1,format=yuv420p"     # (a stand-in: full height in the middle of the frame)
rushes.vfill_vf = lambda: _VFILL


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


def film(path, parts, size="320x180"):
    """a film of flat-colour takes with a hard cut between them: parts = [(colour, seconds), ...]"""
    ins, fc = [], ""
    for i, (c, d) in enumerate(parts):
        ins += ["-f", "lavfi", "-i", f"color=c={c}:s={size}:r=30:d={d}"]
        fc += f"[{i}:v]"
    ff(*ins, "-filter_complex", fc + f"concat=n={len(parts)}:v=1:a=0[o]", "-map", "[o]", "-c:v", "libx264", "-preset", "ultrafast",
       "-pix_fmt", "yuv420p", "-g", "15", path)


def run(fn, *a, **k):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = fn(*a, **k)
    return r, buf.getvalue()


def jl(p):
    return json.load(open(p, encoding="utf-8"))


def jw(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(o, open(p, "w", encoding="utf-8"), indent=1)


try:
    # ============================================================== 1. place never leaves a pick's take
    print("1. place keeps every pick inside its camera take:")
    SLUG = "rp_place"
    PD = os.path.join(TMP, "projects", SLUG); POOL = os.path.join(PD, "pool"); CAT = os.path.join(POOL, "cat")
    os.makedirs(CAT)
    # f1: takes 0-6 | 6-9 (3 s) | 9-20 | 20-31 | 31-40, a black frame at 14.0 inside the 9-20 take; cut list + scan by hand
    film(os.path.join(POOL, "f1.mp4"), [("0x2050a0", 6), ("0xa02050", 3), ("0x20a050", 11), ("0xa0a020", 11), ("0x505050", 9)])
    # f2: takes 0-8 | 8-20, catalogued (segments.json) but its cut list is missing (lost / never saved)
    film(os.path.join(POOL, "f2.mp4"), [("0x3070c0", 8), ("0xc07030", 12)])
    # f3: takes 0-4 | 4-10, never catalogued, no scan at all: place scans it once
    film(os.path.join(POOL, "f3.mp4"), [("0x3060a0", 4), ("0xe0c040", 6)])
    ff("-f", "lavfi", "-i", "color=c=0x806040:s=640x360", "-frames:v", "1", os.path.join(POOL, "photo_0.jpg"))
    time.sleep(0.05)                                     # the scans are newer than the films
    jw(os.path.join(CAT, "cuts.json"), {"f1": {"cuts": [6.0, 9.0, 20.0, 31.0], "dur": 40.0}})
    jw(os.path.join(CAT, "bad2_f1.json"), [6.0, 9.0, 14.0, 20.0, 31.0])
    jw(os.path.join(CAT, "bad2_f2.json"), [8.0])
    jw(os.path.join(CAT, "segments.json"), [{"film": "f2", "a": 0.25, "e": 7.75, "i": 0}, {"film": "f2", "a": 8.25, "e": 19.75, "i": 1}])
    jw(os.path.join(POOL, "films.json"), {n: {"id": f"id_{n}", "title": f"Film {n}", "channel": "Someone",
                                             "url": f"https://www.youtube.com/watch?v=id_{n}"} for n in ("f1", "f2", "f3")})
    #             id  start  length -> play = length + 0.45 (what is SEEN: the transition overlap), clip = length + 1.5
    SHOTS = [(1, 0.0, 4.0), (2, 4.0, 9.0), (3, 13.0, 5.0), (4, 18.0, 4.0), (5, 22.0, 3.0), (6, 25.0, 3.0), (7, 28.0, 2.0), (8, 30.0, 3.0)]
    jw(os.path.join(PD, "plan.json"), {"shots": [{"id": i, "start": s, "kind": "video", "text": f"line {i}"} for i, s, _ in SHOTS]})
    jw(os.path.join(PD, "words.json"), {"duration": 32.6, "words": []})          # + 0.4 = the last shot ends at 33.0
    PICKS = {"1": {"film": "f1", "from": 18.5},                      # 4 s shot over the cut at 20: stays in 9-20 (14.0 is black)
             "2": {"film": "f1", "from": 6.5},                       # 9 s shot in the 3 s take 6-9: a still of 6.5
             "3": {"film": "f1", "from": 21.0},                      # clean inside 20-31: cut where it is
             "4": {"film": "f1", "from": 18.5, "window": [17.0, 26.0]},   # a reviewed window: the rules of before
             "5": {"film": "f1", "from": 32.0, "layout": "vfill", "crop": ""},
             "6": {"film": "f2", "from": 6.0},                       # the take from segments.json (no cut list)
             "7": {"film": "f3", "from": 2.5},                       # no cut list, no catalog: scanned once
             "8": {"image": "photo_0.jpg", "url": "https://example.org/photo"}}
    PJ = os.path.join(POOL, "picks.json"); jw(PJ, PICKS)

    # what the OLD search does with these picks (documents the bug: _clean_start is unchanged and still serves window picks)
    o1, o2 = rushes._clean_start(SLUG, "f1", 18.5, 4.45), rushes._clean_start(SLUG, "f1", 6.5, 9.45)
    ok(o1[1] is None and 20.0 < o1[0] + 0.3 < 31.0, f"(the old +-8 s search moves pick 1 into the NEXT take: start {o1[0]})")
    ok(o2[1] is not None and not 6.0 <= o2[1] <= 9.0, f"(the old still of pick 2 is a frame of another take: {o2[1]} s)")

    # unit checks: the take lookup and the still's second
    ok(rushes._take(SLUG, "f1", 20.0)[:2] == (20.0, 31.0) and rushes._take(SLUG, "f1", 19.99)[:2] == (9.0, 20.0)
       and rushes._take(SLUG, "f1", 39.9)[:2] == (31.0, 40.0) and rushes._take(SLUG, "f1", 0.0)[:2] == (0.0, 6.0),
       "the take of a second: the cuts around it (a second ON a cut = the take it starts; the film's ends count as cuts)")
    ok(rushes._take(SLUG, "f2", 6.3) == (0.0, 8.0, "catalog") and rushes._take(SLUG, "f3", 1.0, scan=False) is None,
       "no cut list: the catalog's take (its label widened by the 0.25 s it keeps off each cut); nothing known = None")
    ok(rushes._still_in([6.0, 9.0], 6.1, 6.0, 9.0) == 6.25 and rushes._still_in([6.0, 9.0], 7.4, 6.0, 9.0) == 7.4
       and rushes._still_in([6.0, 7.0, 9.0], 7.05, 6.0, 9.0) == 7.25 and rushes._still_in([], 5.0, 5.0, 5.08) == 5.04,
       "a still: the picked second, nudged >= 0.25 s off a cut / dissolve / black frame, never out of its take")

    CMDS = []
    _run = ENC.run

    def rec(cmd, **kw):
        CMDS.append(cmd)
        return _run(cmd, **kw)
    ENC.run = rec
    try:
        _, out = run(rushes.place, SLUG, PJ)
    finally:
        ENC.run = _run
    print("  ---- place:\n" + "\n".join("     " + l for l in out.strip().splitlines()))
    reg = jl(os.path.join(PD, "sources.json"))
    r1, r2, r3, r4, r5, r6, r7, r8 = (reg[str(i)] for i in range(1, 9))
    seen = lambda r, play: (r["from"] + 0.3, r["from"] + 0.3 + play)            # what the shot shows of its film
    s1 = seen(r1, 4.45)
    ok(r1["kind"] == "video" and r1["take"] == [9.0, 20.0] and 14.05 < s1[0] and s1[1] <= 20.0 + 1e-6 and r1["from"] < 18.5
       and f"shot 1: kept inside its take - f1 18.5 -> {r1['from']:.1f} (take 9.0-20.0s" in out,
       f"a shot over a cut moves to the nearest clean start INSIDE its take, past the black frame at 14 ({r1['from']}; the old "
       f"search: {o1[0]}, in the next take)")
    ok(r2["kind"] == "image" and abs(r2["from"] - 6.5) < 0.01 and r2["take"] == [6.0, 9.0] and r2["platform"] == "youtube-frame"
       and "shot 2: take too short -> still at 6.5s (f1 take 6.0-9.0s = 3.0s, the shot shows" in out
       and os.path.exists(os.path.join(PD, "media", "shot_2.jpg")),
       "a take too short for the shot: a still of the picked moment, the same take (said: take too short -> still at X s)")
    ok(r3["kind"] == "video" and r3["from"] == 21.0 and "shot 3: f1 @ 21.0s (6.5s)" in out, "a clean pick is cut where it is")
    w4 = rushes._clean_start(SLUG, "f1", 18.5, 4.45, 17.0, 26.0)[0]
    ok(r4["kind"] == "video" and abs(r4["from"] - 19.8) < 0.01 and abs(w4 - 19.8) < 0.01 and "take" not in r4
       and "shot 4: f1 18.5 -> 19.8 (clean cut)" in out and r4["pick"].get("window") == [17.0, 26.0],
       "a \"window\" pick: the clean start inside its window, exactly as before (19.8)")
    vf5 = [c[c.index("-vf") + 1] for c in CMDS if c[-1].endswith("shot_5.mp4")]
    vf3 = [c[c.index("-vf") + 1] for c in CMDS if c[-1].endswith("shot_3.mp4")]
    ok(r5["kind"] == "video" and r5["from"] == 32.0 and vf5 == [_VFILL] and vf3 == [rushes.VF] and r5["pick"].get("layout") == "vfill",
       "\"layout\": \"vfill\" still cuts the full-height layout (the others the normal frame)")
    s6 = seen(r6, 3.45)
    ok(r6["kind"] == "video" and r6["take"] == [0.0, 8.0] and 0.05 < s6[0] and s6[1] <= 8.0 + 1e-6 and r6["from"] < 6.0
       and "f2" not in jl(os.path.join(CAT, "cuts.json")),
       f"no cut list: the take comes from segments.json (kept inside 0-8, at {r6['from']}) - no scan for it")
    cl = jl(os.path.join(CAT, "cuts.json"))
    t7 = r7.get("take") or [0, 0]
    ok("f3" in cl and any(abs(c - 4.0) < 0.1 for c in cl["f3"]["cuts"]) and "f3 not catalogued yet" in out
       and r7["kind"] == "video" and t7[0] == 0.0 and abs(t7[1] - 4.0) < 0.1 and r7["from"] + 0.3 + 2.45 <= t7[1]
       and r7["from"] < 2.5 and "shot 7: kept inside its take - f3 2.5 ->" in out,
       f"a film never catalogued: its cut list is scanned once up front (said) and the shot stays inside its take ({r7['from']})")
    ok(r8["kind"] == "image" and r8["platform"] == "web-image" and os.path.exists(os.path.join(PD, "media", "shot_8.jpg")),
       "a pool photo pick works as before")
    ok(re.search(r"kept inside their take \(moved off a cut / dissolve / the take's end\): 1,6,7", out) and
       "moved off a cut / dissolve (inside the pick's window): 4" in out and "stills (take too short for the shot): 2" in out,
       "the summary line names the shots kept inside their take, the window moves and the stills")
    vids = [c for c in CMDS if c[-1].endswith(".mp4")]
    ok(len(vids) == 6 and all(os.path.getsize(os.path.join(PD, "media", f"shot_{i}.mp4")) > 1000 for i in (1, 3, 4, 5, 6, 7)),
       "every video shot was really cut (6 clips)")
    plan = jl(os.path.join(PD, "plan.json"))
    ok([s["kind"] for s in plan["shots"]] == ["video", "image", "video", "video", "video", "video", "video", "image"],
       "plan.json kinds follow (stills are images)")

    # ---- a re-place of the same picks: nothing changes
    mt = {f: os.path.getmtime(os.path.join(PD, "media", f)) for f in os.listdir(os.path.join(PD, "media"))}
    reg0 = jl(os.path.join(PD, "sources.json"))
    _, out2 = run(rushes.place, SLUG, PJ)
    mt2 = {f: os.path.getmtime(os.path.join(PD, "media", f)) for f in os.listdir(os.path.join(PD, "media"))}
    reg1 = jl(os.path.join(PD, "sources.json"))
    ok("8 picks: 0 cut now, 8 unchanged" in out2 and "placed - nothing changed, nothing to re-check" in out2 and mt == mt2
       and all(reg0[k]["from"] == reg1[k]["from"] for k in reg0),
       "a re-place of unchanged picks: all 8 unchanged, no file cut again (window, layout, stills, catalog take, photo too)")

    # ---- the shot gets longer: same moment when it still fits its take
    plan["shots"][3]["start"] = 19.0                      # shot 3: 5 -> 6 s (21.3 + 6.45 still inside 20-31); shot 4: 4 -> 3 s
    jw(os.path.join(PD, "plan.json"), plan)
    _, out3 = run(rushes.place, SLUG, PJ)
    reg = jl(os.path.join(PD, "sources.json"))
    ok("shot 3: f1 @ 21.0s, same moment, longer clip" in out3 and reg["3"]["from"] == 21.0 and "1 cut now, 7 unchanged" in out3,
       "a longer shot that still fits its take: the same moment, a longer clip; the rest unchanged")

    # ---- clips an OLDER place slid into other takes (what tonight's sources.json holds): cut again, inside their takes
    first1 = reg["1"]["from"]
    old1 = dict(reg["1"], **{"from": o1[0], "to": o1[0] + 5.5}); old1.pop("take", None)
    old2 = dict(reg["2"], **{"from": o2[1], "to": o2[1]}); old2.pop("take", None)
    shutil.copy(os.path.join(PD, "media", "shot_3.mp4"), os.path.join(PD, "media", "shot_1.mp4"))
    reg["1"], reg["2"] = old1, old2
    jw(os.path.join(PD, "sources.json"), reg)
    _, out4 = run(rushes.place, SLUG, PJ)
    print("  ---- re-place over an older place's drift:\n" + "\n".join("     " + l for l in out4.strip().splitlines()))
    reg = jl(os.path.join(PD, "sources.json"))
    ok(f"shot 1: the clip an earlier place gave it (f1 @ {o1[0]:.1f}s) is in another take - cut again inside its own take 9.0-20.0s" in out4
       and reg["1"]["from"] == first1 and f"shot 2: the clip an earlier place gave it (f1 @ {o2[1]:.1f}s) is in another take" in out4
       and abs(reg["2"]["from"] - 6.5) < 0.01 and reg["2"]["kind"] == "image" and "2 cut now, 6 unchanged" in out4,
       "a clip / still an older place slid into another take is cut again inside its own take (said); the others stay unchanged")
    old1b = dict(reg["1"], **{"from": 14.5, "to": 14.5 + 5.5})    # moved, but INSIDE its take and clean: an older place's choice is kept
    reg["1"] = old1b; jw(os.path.join(PD, "sources.json"), reg)
    _, out5 = run(rushes.place, SLUG, PJ)
    ok("0 cut now, 8 unchanged" in out5 and jl(os.path.join(PD, "sources.json"))["1"]["from"] == 14.5,
       "a clip moved INSIDE its take (clean) by an earlier place is kept - no shot that passed is cut again")
    plan = jl(os.path.join(PD, "plan.json"))
    plan["shots"][1]["start"] = 5.3                       # shot 1: 4.0 -> 5.3 s, its clip at 14.5 now runs into the cut at 20
    jw(os.path.join(PD, "plan.json"), plan)
    _, out6 = run(rushes.place, SLUG, PJ)
    r1n = jl(os.path.join(PD, "sources.json"))["1"]
    s1n = seen(r1n, 5.75)
    ok("1 cut now, 7 unchanged" in out6 and r1n["from"] < 14.5 and 14.05 < s1n[0] and s1n[1] <= 20.0 + 1e-6
       and f"shot 1: f1 14.5 -> {r1n['from']:.1f} (nearest clean start to the clip it had - kept inside its take 9.0-20.0s)" in out6,
       f"a longer shot that now runs into its take's end: the nearest clean start to its clip, still inside the take ({r1n['from']})")
    ok(not [f for f in os.listdir(CAT) if f.startswith(".")], "no temp / lock file left in pool/cat")

    # ============================================================== 2. download frees the project lock before the pre-scan
    print("2. rushes download: the lock is held while the films download, the pre-scan runs without it:")
    DSL = "rp_dl"
    os.makedirs(os.path.join(TMP, "projects", DSL))
    LOCK = os.path.join(TMP, "projects", DSL, ".fetch.lock")
    open(os.path.join(TMP, ".env"), "w", encoding="utf-8").write("YTA_PROXY=\nYTA_PROXIES=\n")
    _np = (netproxy.ENV_FILE, netproxy.LANE_DIR, netproxy.ROOT, netproxy.check)
    netproxy.ENV_FILE, netproxy.LANE_DIR, netproxy.ROOT = os.path.join(TMP, ".env"), os.path.join(TMP, ".lanes"), TMP
    netproxy.check = lambda: ""
    netproxy._STATE.clear()
    import yt_dlp
    SEEN, SCANS = [], []

    class FilmYDL:                                       # yt-dlp without the internet: the "download" lands a small film
        def __init__(self, o):
            self.o = o

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def close(self):
            pass

        def extract_info(self, url, download=True, process=True):   # rushes looks first (process=False), then downloads that
            raw = {"id": url[-11:], "title": "A film", "channel": "Someone", "duration": 10,
                   "formats": [{"url": "https://example.invalid/f.mp4", "vcodec": "avc1", "height": 1080}]}
            return self.process_ie_result(raw) if process else raw

        def process_ie_result(self, info, download=True):
            SEEN.append(os.path.exists(LOCK))
            shutil.copy(os.path.join(POOL, "f3.mp4"), self.o["outtmpl"].replace("%(ext)s", "mp4"))
            return {**info, "height": 1080}

    def slow_scan(slug, name, min_len=3.2):              # the catalog pre-scan: minutes on a real video
        time.sleep(1.2)
        SCANS.append((name, os.path.exists(LOCK), joblock.holder(slug)))
        return []
    _y, _ft, _gap = yt_dlp.YoutubeDL, rushes._film_takes, rushes.GAP_S
    yt_dlp.YoutubeDL, rushes._film_takes, rushes.GAP_S = FilmYDL, slow_scan, 0
    try:
        t0 = time.time()
        _, dout = run(rushes.download, DSL, ["aaaaaaaaaaa:d1", "bbbbbbbbbbb:d2"])
        took = time.time() - t0
    finally:
        yt_dlp.YoutubeDL, rushes._film_takes, rushes.GAP_S = _y, _ft, _gap
        netproxy.ENV_FILE, netproxy.LANE_DIR, netproxy.ROOT, netproxy.check = _np
    print("  ---- download:\n" + "\n".join("     " + l for l in dout.strip().splitlines()))
    ok(SEEN == [True, True], "the project lock is held while each film downloads")
    ok(len(SCANS) == 2 and all(not held and h is None for _, held, h in SCANS),
       f"the pre-scan runs with the project lock released (studio.fetch / place may start): {SCANS}")
    ok("downloads done - the project lock is released" in dout and "still being pre-scanned for the catalog" in dout
       and "2 films pre-scanned for the catalog" in dout and "without the project lock" in dout,
       "the console says when the lock is released and that the pre-scan finished without it")
    ok(took >= 1.2 and not os.path.exists(LOCK), "download returns only after the pre-scan (callers get a complete cache)")
    ok(sorted(jl(os.path.join(TMP, "projects", DSL, "pool", "films.json"))) == ["d1", "d2"], "films.json is written as before")

    # ============================================================== 3. the cache files a pre-scan and a catalog share
    print("3. a pre-scan and a catalog in another process at once:")
    CSL = "rp_cat"
    CP = os.path.join(TMP, "projects", CSL, "pool"); CC_ = os.path.join(CP, "cat")
    os.makedirs(CP)
    for n, cols in (("c1", ("0x2050a0", "0xa0a020")), ("c2", ("0xa02050", "0x20a0a0")), ("c3", ("0x60a020", "0x2020a0"))):
        film(os.path.join(CP, n + ".mp4"), [(cols[0], 4), (cols[1], 4)], size="320x180")
    LOCAL = []
    _sf = rushes._scan_film

    def local_scan(slug, name):
        LOCAL.append(name)
        time.sleep(6.0 if name == "c1" else 0.5)         # c1 is still being scanned here when the other process gets to it
        return _sf(slug, name)
    code = (f"import sys, time; sys.path.insert(0, {ROOT!r}); from studio import rushes; rushes.ROOT = {TMP!r}\n"
            "real = rushes._scan_film\n"
            "def slow(slug, name):\n    sys.stdout.write('SCAN ' + name + '\\n'); sys.stdout.flush(); time.sleep(0.5); return real(slug, name)\n"
            f"rushes._scan_film = slow\nrushes.catalog({CSL!r})\n")
    rushes._scan_film = local_scan
    try:
        with ThreadPoolExecutor(2) as ex:                # the download's pre-scan pool (2 films at a time)
            j1 = ex.submit(rushes._film_takes, CSL, "c1")
            time.sleep(0.3)
            env = dict(os.environ, YTA_NO_CUT_CACHE="1")
            pr = subprocess.Popen([sys.executable, "-c", code], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
            time.sleep(0.5)
            jobs = [j1] + [ex.submit(rushes._film_takes, CSL, n) for n in ("c2", "c3")]
            local = [j.result() for j in jobs]
            cout = pr.communicate(timeout=180)[0].decode("utf-8", "replace")
    finally:
        rushes._scan_film = _sf
    print("  ---- the other process's catalog:\n" + "\n".join("     " + l for l in cout.strip().splitlines()[-8:]))
    sub = re.findall(r"SCAN (c\d)\b", cout)              # (2026-11-21: one write per line - print's 'SCAN' and name came apart between
    #                                                      the catalog's two threads: "SCAN SCAN c2" / "c3"; a [rushes] line can still be cut)
    per = {n: LOCAL.count(n) + sub.count(n) for n in ("c1", "c2", "c3")}
    ok(pr.returncode == 0 and per == {"c1": 1, "c2": 1, "c3": 1} and "c1" in LOCAL and "c1" not in sub,
       f"each film is scanned ONCE across both runs (here {LOCAL}, the catalog {sub})")
    ok("c1: another run is scanning this film right now - waiting for it" in cout,
       "the catalog waits for the film the pre-scan is scanning (never a second decode at once)")
    cuts = jl(os.path.join(CC_, "cuts.json"))
    ok(sorted(cuts) == ["c1", "c2", "c3"] and all(any(abs(t - 4.0) < 0.1 for t in cuts[n]["cuts"]) for n in cuts),
       "cuts.json holds every film's cut list (no film lost when both runs saved)")
    from PIL import Image
    good = True
    for n in ("c1", "c2", "c3"):
        tk = jl(os.path.join(CC_, f"takes_{n}.json"))["takes"]
        good &= len(tk) == 2
        for t in tk:
            for f in t["th"]:
                good &= os.path.basename(f).startswith(f"t_{n}_{t['a']:.2f}_{t['e']:.2f}_")
                with Image.open(f) as im:
                    im.load()
    seg = jl(os.path.join(CC_, "segments.json"))
    ok(good and len(seg) == 6 and all(len(x) == 2 for x in local),
       "every takes_<film>.json, thumbnail and segments.json is whole (thumbnails named after their take)")
    ok(not [f for f in os.listdir(CC_) if f.startswith(".") or f.endswith(".lock")], "no temp file and no lock left behind")

    # ---- two processes saving cut lists at once + a reader: nothing lost, never half a file
    print("   two processes saving cut lists while a third reads them:")
    SSL = "rp_cut"
    os.makedirs(os.path.join(TMP, "projects", SSL, "pool", "cat"))
    GO = os.path.join(TMP, "go")
    code2 = (f"import sys, os, time; sys.path.insert(0, {ROOT!r}); from studio import rushes; rushes.ROOT = {TMP!r}\n"
             "print('ready', flush=True)\n"
             f"while not os.path.exists({GO!r}): time.sleep(0.01)\n"
             f"for i in range(30): rushes._save_scan({SSL!r}, ('p%d_%d' % (os.getpid(), i), [1.0, 2.0], 10.0))\n")
    ps = [subprocess.Popen([sys.executable, "-c", code2], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT) for _ in range(2)]
    for p in ps:
        p.stdout.readline()
    open(GO, "w").close()
    torn, reads, cpth = 0, 0, os.path.join(TMP, "projects", SSL, "pool", "cat", "cuts.json")
    while any(p.poll() is None for p in ps):
        try:
            with open(cpth) as fh:
                json.load(fh)
            reads += 1
        except ValueError:
            torn += 1
        except OSError:
            pass
        time.sleep(0.002)                                # a reader like place / catalog: one quick read, not a file held open
    outs = [p.communicate()[0].decode("utf-8", "replace") for p in ps]
    allc = jl(cpth)
    ok(all(p.returncode == 0 for p in ps) and len(allc) == 60, f"60 cut lists saved by 2 processes at once: {len(allc)} kept"
       + ("" if all(p.returncode == 0 for p in ps) else " " + " | ".join(o[-300:] for o in outs)))
    ok(torn == 0 and reads > 0, f"a reader never sees half a cuts.json ({reads} reads while they wrote, {torn} torn)")
    ok(not [f for f in os.listdir(os.path.dirname(cpth)) if f != "cuts.json"], "no lock / temp file left")

    # ---- a scan lock left by a run that is gone is taken over at once
    dead = subprocess.Popen([sys.executable, "-c", "pass"]); dead.wait()
    lp = os.path.join(CC_, ".scan_c9.lock")
    open(lp, "w").write(json.dumps({"pid": dead.pid, "t": time.time()}))
    t0 = time.time()
    with rushes._film_lock(CSL, "c9"):
        inside = os.path.exists(lp) and json.load(open(lp))["pid"] == os.getpid()
    ok(inside and time.time() - t0 < 1.0 and not os.path.exists(lp),
       "a scan lock of a dead run is taken over at once (and removed after)")

    # ============================================================== 4. what a re-place / a re-cut must never break (2026-11-08 review)
    print("4. own copies before a delete, every cut ended before place stops, a stale take, device shots, clean_cuts' bounds:")
    from studio import clean_cuts as CCM
    MSL = "rp_more"
    MD = os.path.join(TMP, "projects", MSL); MP_ = os.path.join(MD, "pool"); MC = os.path.join(MP_, "cat")
    os.makedirs(MC); os.makedirs(os.path.join(MD, "media"))
    film(os.path.join(MP_, "h1.mp4"), [("0x2050a0", 10), ("0xa02050", 20), ("0x20a050", 20)])    # takes 0-10 | 10-30 | 30-50
    time.sleep(0.05)
    jw(os.path.join(MC, "cuts.json"), {"h1": {"cuts": [10.0, 30.0], "dur": 50.0}})
    jw(os.path.join(MC, "bad2_h1.json"), [10.0, 30.0])
    jw(os.path.join(MP_, "films.json"), {"h1": {"id": "id_h1", "title": "Film h1", "channel": "Someone"}})
    SH4 = [(1, 0.0), (2, 4.0), (3, 8.0), (4, 12.0)]
    plan4 = {"shots": [{"id": i, "start": s, "kind": "video"} for i, s in SH4]}
    plan4["shots"][1].update(kind="card", template={"type": "zz_device"}, no_footage={"kind": "video", "as": "device"})
    jw(os.path.join(MD, "plan.json"), plan4)
    jw(os.path.join(MD, "words.json"), {"duration": 15.6, "words": []})
    open(os.path.join(MD, "media", "shot_1.mp4"), "wb").write(b"LENDER-OLD-CUT")
    reg4 = {"1": {"platform": "youtube", "kind": "video", "file": "media/shot_1.mp4", "from": 2.0, "to": 7.5, "query": "hand-cut",
                  "pool_src": "h1", "crop": "", "pick": {"film": "h1", "from": 2.0}},
            "2": {"platform": "none", "kind": "card", "file": None, "device": "zz_device"},
            "3": {"platform": "youtube", "kind": "video", "file": "media/shot_1.mp4", "from": 2.0, "to": 7.5, "reused_from": 1,
                  "title": "an older fill's borrower of shot 1"}}
    jw(os.path.join(MD, "sources.json"), reg4)
    PJ4 = os.path.join(MP_, "picks.json")
    jw(PJ4, {"1": {"film": "h1", "from": 12.0}, "2": {"film": "h1", "from": 35.0}})
    _, out = run(rushes.place, MSL, PJ4)
    r4 = jl(os.path.join(MD, "sources.json"))
    ok(r4["3"]["file"] not in ("media/shot_1.mp4", None) and open(os.path.join(MD, r4["3"]["file"]), "rb").read() == b"LENDER-OLD-CUT"
       and r4["1"]["from"] == 12.0 and "played a file of a shot cut again here" in out,
       f"F8: a re-place that cuts the lender again gives the older borrower its OWN copy first ({r4['3']['file']}) - no "
       f"FileNotFoundError at its build")
    p4 = jl(os.path.join(MD, "plan.json"))
    ok(r4["2"] == reg4["2"] and p4["shots"][1]["kind"] == "card" and p4["shots"][1]["template"]["type"] == "zz_device"
       and "shot(s) 2 are a style device / a text card now" in out,
       "F6: a shot review cards made a device keeps it - its old pick in a picks file is left out (no rejected clip back under it)")
    # a pick that gains a window while its clip is kept: its stored take goes (clean_cuts bounded re-cuts by the old take)
    ok(r4["1"].get("take") == [10.0, 30.0], f"(the pick without a window got its take: {r4['1'].get('take')})")
    jw(PJ4, {"1": {"film": "h1", "from": 12.0, "window": [11.0, 22.0]}})
    _, out = run(rushes.place, MSL, PJ4)
    r4 = jl(os.path.join(MD, "sources.json"))
    ok("0 cut now, 1 unchanged" in out and "take" not in r4["1"] and r4["1"]["pick"]["window"] == [11.0, 22.0],
       "a kept shot whose pick gained a window: its old take is dropped (the reviewed window bounds the next re-cut)")
    # a cut that fails stops place only after every other cut has ended (a caller then puts files back: no ffmpeg writes beside it)
    jw(PJ4, {"1": {"film": "h1", "from": 13.0, "crop": "crop=9999:9999:0:0,"}, "3": {"film": "h1", "from": 40.0},
             "4": {"film": "h1", "from": 44.0}})
    _run2 = ENC.run

    def slow_good(cmd, **kw):
        if not any("9999" in str(x) for x in cmd):
            time.sleep(1.0)                              # the good cuts are still encoding when the bad one fails
        return _run2(cmd, **kw)
    ENC.run = slow_good
    t0, err = time.time(), None
    try:
        run(rushes.place, MSL, PJ4)
    except Exception as e:                               # noqa: BLE001
        err = e
    finally:
        ENC.run = _run2
    took = time.time() - t0
    whole = all(os.path.getsize(os.path.join(MD, "media", f"shot_{i}.mp4")) > 1000 for i in (3, 4)
                if os.path.exists(os.path.join(MD, "media", f"shot_{i}.mp4"))) and all(
        os.path.exists(os.path.join(MD, "media", f"shot_{i}.mp4")) for i in (3, 4))
    ok(err is not None and took >= 1.0 and whole,
       f"F5: a failing cut (a crop bigger than the film) is raised only after the other cuts ended ({took:.1f} s, their files whole)")

    # ---- clean_cuts on hand picks: the camera take (an older pick: looked up), +-8 s from the pick, the length place keeps
    CSL4 = "rp_cc"
    CD = os.path.join(TMP, "projects", CSL4); CPL = os.path.join(CD, "pool"); CCT = os.path.join(CPL, "cat")
    os.makedirs(CCT); os.makedirs(os.path.join(CD, "media"))
    shutil.copy(os.path.join(MP_, "h1.mp4"), os.path.join(CPL, "h1.mp4"))
    time.sleep(0.05)
    jw(os.path.join(CCT, "cuts.json"), {"h1": {"cuts": [10.0, 30.0], "dur": 50.0}})
    jw(os.path.join(CCT, "bad2_h1.json"), [10.0, 30.0])
    jw(os.path.join(CD, "plan.json"), {"shots": [{"id": 1, "start": 0.0, "kind": "video"}, {"id": 2, "start": 4.0, "kind": "video"}]})
    jw(os.path.join(CD, "words.json"), {"duration": 9.6, "words": []})
    ff("-ss", "27.0", "-i", os.path.join(CPL, "h1.mp4"), "-t", "5.95", "-an", "-vf", rushes.VF, "-c:v", "libx264", "-preset",
       "ultrafast", "-pix_fmt", "yuv420p", os.path.join(CD, "media", "shot_1.mp4"))      # an older place's drift: over the cut at 30
    jw(os.path.join(CD, "sources.json"), {"1": {"platform": "youtube", "kind": "video", "file": "media/shot_1.mp4", "from": 27.0,
                                                "to": 32.95, "query": "hand-cut", "pool_src": "h1", "crop": "",
                                                "pick": {"film": "h1", "from": 35.0}}})          # placed before "take" existed
    _, cco = run(CCM.run, CSL4, True)
    e1 = jl(os.path.join(CD, "sources.json"))["1"]
    ok(30.0 <= e1["from"] + 0.3 and e1["from"] + 0.3 + 4.45 <= 50.0 and e1.get("take") == [30.0, 50.0],
       f"F1 / cc-older-pick: an older hand-cut pick (no take saved) is re-cut inside ITS take 30-50 (seen from "
       f"{e1['from'] + 0.3:.2f} s), its take looked up and saved - never the take 10-30 before the cut ({cco.strip()[-120:]})")
    ok(abs(e1["to"] - (e1["from"] + 4.45 + 1.05)) < 0.011, f"cc-to-length: the re-cut's 'to' = from + the shot + 1.5 s, as place cuts "
                                                          f"({e1['from']}, {e1['to']})")
    jw(os.path.join(CPL, "picks.json"), {"1": {"film": "h1", "from": 35.0}})
    _, out = run(rushes.place, CSL4, os.path.join(CPL, "picks.json"))
    ok("0 cut now, 1 unchanged" in out and jl(os.path.join(CD, "sources.json"))["1"]["from"] == e1["from"],
       "...and a re-place of the unchanged pick keeps clean_cuts' re-cut (0 cut now - before: 'same moment, longer clip', re-review)")
    # the bounds themselves (unit): a long take -> +-8 s from the PICKED moment, as rushes._take_bounds; a window wins over a take
    e = {"pick": {"film": "h1", "from": 35.0}, "take": [0.0, 100.0], "query": "hand-cut", "from": 41.0}
    lo, hi, edges = CCM._hand_bounds(CSL4, e, os.path.join(CPL, "h1.mp4"), 3.45, 0.0, 100.0)
    rlo, rhi = rushes._take_bounds((0.0, 100.0), 35.0, 3.45, 100.0)
    ok(abs(lo + 0.3 - rlo) < 1e-6 and abs(hi - rhi) < 1e-6 and edges == [0.0, 100.0],
       f"cc-take-bound-no-8s: in a 100 s take the re-cut stays within 8 s of the picked moment, exactly rushes' bounds "
       f"(seen {lo + 0.3:.2f}-{hi:.2f} = {rlo:.2f}-{rhi:.2f}) - never the clip's own drifted from")
    e = {"pick": {"film": "h1", "from": 15.0, "window": [14.0, 22.0]}, "take": [10.0, 30.0], "query": "hand-cut", "from": 15.0}
    ok(CCM._hand_bounds(CSL4, e, os.path.join(CPL, "h1.mp4"), 3.45, 0.0, 50.0) == (14.0, 22.0, []),
       "stale-take: a reviewed window bounds the re-cut, not an older take saved next to it")
    ok(CCM._hand_bounds(CSL4, {"query": "web", "from": 3.0}, os.path.join(CPL, "h1.mp4"), 3.45, 0.0, 50.0) == (0.0, 50.0, []),
       "an entry that is no hand pick keeps its bounds as before")
finally:
    os.chdir(ROOT)
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{'ALL OK' if not BAD else 'FAILED'} ({N[0]} checks{', ' + str(len(BAD)) + ' failed' if BAD else ''})")
sys.exit(1 if BAD else 0)
