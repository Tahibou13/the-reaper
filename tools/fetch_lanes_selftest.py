"""The multi-lane footage fetch (2026-10-30: one video's shots on every free download lane at once) - a dry run, fully offline: the
home internet + fake proxies that are never dialled (their handshake is set as working), a fake YouTube search / download, a fake
picture check, temp .env / .lanes / projects / cookies.txt. Real studio.netproxy lanes (lock files, take / release / swap), the
real shot code (studio.fetch._do_shot) and the real lane workers.

  .venv\\Scripts\\python.exe tools\\fetch_lanes_selftest.py      -> "ALL OK (N checks)" or the first failed check

The 20 checks of the build plan: 1 the kill switch (YTA_FETCH_LANES=1 = the one-lane run), 2 every lane used (wall time), 3 one job
per IP (and the search gap per lane, after a swap too), 4 the home login on the home IP only, 5 no double use under pressure,
6 reservations given back, 7 a spare lane stops at its first bot check, 8 the login lane's BOT_LIMIT, 9 the hand-back cap, 10 every
lane blocked, 11 a lane that comes back, 12 another video waiting, 13 errors, 14 atomic saves, 15 resume / redo, 16 progress + the
page's log filter, 17 one picture check at a time + a face finder per thread, 18 the claims lock never held for slow work, 19 the
Openverse switch-off, 20 no secrets anywhere; 21 (2026-10-31, footage fetch speed) a window refused raw before its re-encode
(a cut / a talking head): another moment, its reservation given back, on one lane and on several; 22 (footage fetch speed) the
run's search memory: one search per (query, cc) for every lane, an empty answer never kept, searches.json for a resumed run / a
redo (an old one ignored), YTA_FETCH_MEMORY=0 = as before; 23 a subject that keeps finding nothing skipped after SUBJ_DEAD_N
searches (said once, a probe every SUBJ_PROBE_EVERY-th shot, back on at its first clip), its photo / Commons / web searches too;
24 the reject memory: a moment refused for a cut / a talking head is never downloaded again (another shot, another query), a picture
miss is re-scored from its frames for the next shot's words (skipped for the same words, downloaded for others), a possible weak
fallback still downloaded, overlapping windows with sure cuts, YTA_FETCH_MEMORY=0 = as before; 24b (footage round 3, gap 20) the
memory across runs: a shorter take inside a window refused for a cut whose longest clean run is shorter (never _cut_next's own retry
after the cut), a shorter take starting inside a picture miss re-scored, a talking head exact only; rejected.jsonl's window rows read
back by a new run's claims (never a remembered skip / another version / a subject film's row); a redo downloads no window the first
fetch refused; a montage verdict holds for its whole video on that shot in a later run (21 too: a search's talking head is logged
with its window); 24c (C gap 4) a picture on screen already inside another video's black bars: refused before the commit, the used
clip's "pics" in sources.json refuse it again in a redo; 25 (2026-10-31) a redo never loses a
shot's old clip, on one lane and on several: nothing better found keeps it (its own bytes, "kept", no copy left), refused downloads
that deleted the file too, a soft miss never takes library stock or a weaker clip while a hard one may, a better clip frees the old
window, a redo killed / stopped by an error puts the old clip back (a shot that had finished keeps its new one); an untouched old clip
held open by another program needs no swap, a stale copy whose file is held waits for the next run (no crash), a fill shot sharing the
redo shot's clip gets its own copy, a hard miss never gets the same library clip back, a photo redo never brings back its rejected photo,
an unscored old photo is scored once against a weak clip, the copy stays until sources.json holds the new clip, and lanes stopped by
Ctrl+C while a worker is mid-shot leave its copy alone (put back by the next run). Check 17 also: every checked clip's
frames are decoded once (gate.prefetch, the face check's 3 among them) on its own lane before the face check, never under the
claims lock (18). 19b: a ride mark left by a killed job is dropped once its pid is another program's, checked as this PC and as a
Mac (no /proc there: only a cheap=False _pstart knows a start time - bug mw6auskb, 2026-11-07). A file "held open by another
program" (25) is held for real AND refused by hand the way Windows refuses it, so a Mac / Linux run tests the same thing.
Checks 1-21 run with the memory off (fetch.RUN_MEMORY = False): their plans repeat one query on purpose (the search gap)."""
import contextlib, glob, io, json, os, re, shutil, subprocess, sys, tempfile, textwrap, threading, time
__import__("os").environ.setdefault("YTA_NO_COMMUNITYLIB", "1")   # (the community library is ON since 2026-11-26: this test never asks the real index)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
TMP = tempfile.mkdtemp(prefix="fetch_lanes_selftest_")
for k in ("YTA_PROXY", "YTA_PROXIES", "YTA_LANES_DIRECT", "YTA_MAX_LANES", "YTA_LANES_COOKIES", "YTA_FETCH_LANES", "http_proxy",
          "HTTP_PROXY", "https_proxy", "HTTPS_PROXY"):
    os.environ.pop(k, None)                                     # the member's own settings never leak into the dry run
os.environ["YTA_LOGIN_WAIT_MIN"] = "0"                          # every lane out = the stand-ins at once, as these checks expect (the
#                                                                 bounded wait for a fresh proxy login: tools/lane_login_selftest.py)
os.environ["YTA_NO_GATE"] = "1"                                 # no SigLIP here (the picture check is faked)
os.environ["YTA_NO_POOL"] = "1"                                 # no subject photos from Wikipedia here (the network: ~60 s a run)
os.environ["YTA_NO_OVERLAY"] = "1"                              # (the test pattern clips carry their own counter text: tools/overlay_selftest.py)
os.environ["NO_PROXY"] = os.environ["no_proxy"] = ""
os.makedirs(os.path.join(TMP, "tmp"))
tempfile.tempdir = os.path.join(TMP, "tmp")
N = [0]
PW, SID, SID2 = "fakePassW0rdLanes", "fakeSIDvalueHOME778899", "fakeSIDvalueSPARE445566"


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}", flush=True)


def chk(what, fn):
    """ok() on fn() - an error is a FAIL with its message (an older fetch.py without a function fails the check, never crashes)"""
    try:
        cond, why = bool(fn()), ""
    except Exception as e:                                       # noqa: BLE001 - a selftest reports every error as a FAIL
        cond, why = False, f"  ({e.__class__.__name__}: {str(e)[:140]})"
    ok(cond, what + why)


import requests
from studio import netproxy, fetch, progress, gate as G
from studio import cookiecopy as CC                             # noqa: E402 (whose login a temp cookie copy is: CC.source)

netproxy.ENV_FILE = os.path.join(TMP, ".env")
netproxy.LANE_DIR = LANES = os.path.join(TMP, ".lanes")
netproxy.HANDOVER_S = 0
progress.ROOT = TMP
os.makedirs(LANES)
open(os.path.join(LANES, "cookies_spare1.txt"), "w").write(f"# Netscape HTTP Cookie File\n.youtube.com\tTRUE\t/\tTRUE\t0\tSID\t{SID2}\n")
fetch.COOKIES_TXT = os.path.join(TMP, "cookies.txt")
open(fetch.COOKIES_TXT, "w").write(f"# Netscape HTTP Cookie File\n.youtube.com\tTRUE\t/\tTRUE\t0\tSID\t{SID}\n")
PX = {1: f"http://alice:{PW}@127.0.0.1:9101", 2: f"http://bob:{PW}@127.0.0.1:9102", 3: f"http://carol:{PW}@127.0.0.1:9103"}


def env(direct=True, proxies=(1, 2), login1=True):
    """the saved lanes: the home internet (direct) + the fake proxies (proxy 1 with its own spare-account login); every handshake
    'works' (never dialled); every per-run state cleared"""
    lines = (["YTA_LANES_DIRECT=1"] if direct else []) + [f"YTA_PROXIES={PX[i]}" + (" # login:spare1" if i == 1 and login1 else "")
                                                            for i in proxies]
    open(netproxy.ENV_FILE, "w").write("\n".join(lines) + "\n")
    netproxy._STATE.clear(); netproxy._HINTED.clear()
    for l in netproxy.lanes(every=True):
        if l["proxy"]:
            netproxy._STATE[l["proxy"]] = ("", time.time())
    fetch._BOT.clear(); fetch._BOT["n"] = 0; fetch._LOOK.clear(); fetch._SLOW.clear(); fetch._BOT_N.clear()
    return {l["n"]: l for l in netproxy.lanes()}


# ------------------------------------------------------------------ the fakes (they also watch the rules)
LK = threading.Lock()
REC, LOGIN, VIOL, CLAIMS, BOTSEEN, ALL_OUT, PSET = [], [], [], [], [], [], []
LIMITS = []                                                      # the hits each search asked for (gap 16)
INFL = {}
SC = {"cur": 0, "max": 0}
CFG = {}


def cfg(**k):
    CFG.clear()
    ONCE.clear()
    CFG.update({"hits": vids(6), "bot_once": set(), "dl_s": 0.05, "search_s": 0.02, "bot": set(), "score": {}, "photos": [], "probe_err": None,
                "head": None, "refuse": None})
    CFG.update(k)


def vids(n, dur=700, name="Boat harbour drone footage"):
    return [{"id": f"vid{chr(97 + i) * 8}", "title": f"{name} {chr(65 + i)}", "duration": dur} for i in range(n)]


def held(where):
    if any(c.lock.mine() for c in list(CLAIMS)):
        VIOL.append(f"the claims lock was held during {where}")


def enter(where):
    lid = fetch._lid()
    held(where)
    with LK:
        INFL[lid] = INFL.get(lid, 0) + 1
        if INFL[lid] > 1:
            VIOL.append(f"two YouTube calls at once on lane {lid}")
    return lid, time.time()


def leave(lid):
    with LK:
        INFL[lid] -= 1


def login(lid, o, kind):
    ck = o.get("cookiefile") or ""
    home = bool(o.get("cookiesfrombrowser")) or bool(ck and os.path.exists(ck) and SID in open(ck).read())
    src = CC.source(ck) if ck else None                         # (security report 1, M-04: a copy's own name no longer holds its
    LOGIN.append((lid, home, os.path.basename(ck) + (f" <- {os.path.basename(src)}" if src else ""), kind))   # login file's: beside it)


def fake_search(q, limit=8, cc=True, own_login=None):
    LIMITS.append(limit)
    lid, t0 = enter("a search")
    try:
        login(lid, fetch._yt_base(own_login), "search")
        time.sleep(CFG["search_s"])
        if CFG.get("empty_first") and "empty" not in ONCE:     # YouTube answers one search with nothing (throttling)
            ONCE.add("empty")
            return []
        return [dict(h) for h in (CFG["hits_fn"](q) if CFG.get("hits_fn") else CFG["hits"])]
    finally:
        leave(lid)
        REC.append(("search", lid, t0, time.time(), q))


def fake_dl(vid, dest, start, dur, total=0, tell=None):
    lid, t0 = enter("a download")
    try:
        if fetch._bot_n() >= fetch._bot_limit():                # what the real _lookup does first
            raise fetch.YouTubeBlocked("YouTube keeps asking for a bot check")
        login(lid, fetch._yt_base(), "download")
        if lid in CFG["bot"] or (lid in CFG["bot_once"] and lid not in ONCE):
            ONCE.add(lid)
            BOTSEEN.append(lid)
            fetch._bot_seen()
            raise fetch.BotCheck("ERROR: [youtube] x: Sign in to confirm you're not a bot")
        time.sleep(CFG["dl_s"])
        with LK:
            NEEDS.append((getattr(fetch._PRE, "need", None), dur))
        why = CFG["refuse"] and CFG["refuse"](vid, start)
        if why:                                                 # the raw window's verdict (studio.fetch._precheck): no clip made
            raise fetch.Refused(*why)
        open(dest, "wb").write(b"\0" * 6000)
        return {"title": vid, "uploader": "Someone", "license": "Creative Commons Attribution license (reuse allowed)"}
    finally:
        leave(lid)
        REC.append(("dl", lid, t0, time.time(), (vid, round(start, 2), os.path.basename(dest))))
        WIN.append(((vid, round(start, 2), round(dur, 2)), os.path.basename(dest)))   # the exact window (moment AND length)


DESTV, ONCE, NEEDS, REMB, WIN = {}, set(), [], [], []


def fake_probe(p):
    held("a probe")
    if CFG["probe_err"] and CFG["probe_err"](p):
        raise RuntimeError("probe boom (test)")
    return 1920, 1080, 60.0


def last_dl(path):
    """(video, start) of the last download into this file (each shot has its own)"""
    return next((r[4][:2] for r in reversed(REC) if r[0] == "dl" and r[4][2] == os.path.basename(path)), ("", 0.0))


def pic_score(vid, texts):
    if CFG.get("score_fn"):                                     # a score per (video, the shot's wanted words)
        return CFG["score_fn"](vid, texts)
    return CFG["score"].get(vid, 0.5)


def fake_score(path, texts):
    held("the picture check")
    with LK:
        SC["cur"] += 1
        SC["max"] = max(SC["max"], SC["cur"])
    time.sleep(0.01)
    with LK:
        SC["cur"] -= 1
    return pic_score(last_dl(path)[0], texts)


def fake_clip_emb(path):                                        # gate.clip_emb: the frames' 'embedding' = which video it was
    held("the picture check")
    return ("emb", last_dl(path)[0])


def fake_score_emb(emb, texts):                                 # gate.score_emb: the same score as fake_score for those frames
    held("the picture re-check")
    REMB.append((emb[1], tuple(texts)))
    return pic_score(emb[1], texts)


def fake_clean(path, need, have):
    """clean_offset: CFG cut_vids = videos with a sure cut 5 s and 30 s into every window (no clean `need` s anywhere); the
    real one hands its sure cut times over in fetch._SEEN_T.bad (times past the clip's start)"""
    held("the cut check")
    vid = last_dl(path)[0]
    if vid in CFG.get("cut_vids", ()):
        fetch._SEEN_T.bad = [5.0, 30.0]
        return None
    return 0.0


PF_T, PF = threading.local(), {"n": 0, "miss": [], "extra": []}


def fake_prefetch(path, extra=None):                            # gate.prefetch: the one decode of a clip's check frames
    held("the check frames' decode")
    with LK:
        PF["n"] += 1
        if extra:
            PF["extra"].append(extra(60.0))
    PF_T.last = path


def fake_head(p):
    held("the face check")
    if getattr(PF_T, "last", None) != p:                        # the face check reads the frames prefetched just before
        PF["miss"].append(p)
    PF_T.last = None
    return bool(CFG["head"] and CFG["head"](p))


def fake_openverse(q, dest, min_w=900, exclude=None, subject=None, line=""):
    held("a photo search")
    time.sleep(0.02)
    for u in CFG["photos"]:
        if exclude and u in exclude:
            continue
        open(dest, "wb").write(b"x" * 100)
        return {"title": "a boat photo", "url": u, "license": "CC BY", "author": "someone"}
    return None


_ci = fetch.Claims.__init__


def _claims_init(self, *a, **k):
    _ci(self, *a, **k)
    CLAIMS.append(self)


REAL_OV = fetch.openverse_image
REAL_LOOKUP = fetch._lookup
LANES_RUNS = []
_li = fetch._Lanes.__init__


def _lanes_init(self, *a, **k):
    _li(self, *a, **k)
    LANES_RUNS.append(self)


fetch._Lanes.__init__ = _lanes_init
fetch.Claims.__init__ = _claims_init
fetch._yt_search, fetch.yt_download, fetch._probe = fake_search, fake_dl, fake_probe


def fake_lookup(vid):
    """the storyboard scan's lookup (a film of 600 s+): no network here (a fake proxy lane hung 18 s on it) - no storyboard, so
    the usual starts; a video known to have no HD stream answers from memory like the real one"""
    if vid in fetch._NOHD:
        raise RuntimeError(f"lookup failed earlier: {fetch._NOHD[vid]}")
    return {"id": vid, "formats": []}


fetch._lookup = fake_lookup
fetch.clean_offset = fake_clean
fetch.has_talking_head = fake_head
fetch.openverse_image = fake_openverse
fetch.wiki_image = lambda q, dest, subject=None, line="": held("a Commons search") or None
fetch.web_image = lambda *a, **k: None
fetch.web_screenshot = lambda *a, **k: None
fetch.sheets = lambda slug: None
fetch._Ahead.start = lambda *a, **k: None                       # (the one-lane run's search-ahead is not what is tested here)
fetch.SEARCH_GAP_S = 0.05
fetch.LOGIN_CHECK_SHOTS = 10 ** 9                               # no login check before a long run here (its yt-dlp call is not faked:
#                                                                 tools/lane_login_selftest.py tests it)
fetch.RUN_MEMORY = False                                        # checks 1-21: every search made (their plans repeat one query)
G.score, G.warm, G.clip_emb, G.score_emb = fake_score, (lambda: None), fake_clip_emb, fake_score_emb
G.slide_prob = lambda path, ws=None, lt="": None
G.slide_reason = lambda path, lt="": None
G.file_reason = lambda path: None
G.slide_ban = lambda *a, **k: None
G.prefetch = fake_prefetch
_pset = progress.set


def _rec_set(slug, step, pct, detail="", quiet=False):
    PSET.append((slug, pct, detail))
    return _pset(slug, step, pct, detail, quiet)


progress.set = _rec_set
_BS = fetch._bot_seen


def _bot_seen_rec():
    BOTSEEN.append(("counted", fetch._lid()))
    return _BS()


# library clips: a real 80 s file (local_stock cuts it with ffmpeg -c copy)
STOCK = os.path.join(TMP, "stock")
os.makedirs(STOCK)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=160x90:rate=10", "-t", "80", "-c:v", "libx264",
                "-preset", "ultrafast", "-pix_fmt", "yuv420p", os.path.join(STOCK, "harbour1.mp4")], check=True)
shutil.copy(os.path.join(STOCK, "harbour1.mp4"), os.path.join(STOCK, "harbour2.mp4"))
json.dump([{"file": "harbour1.mp4", "words": ["boat", "harbour"]}, {"file": "harbour2.mp4", "words": ["boat", "harbour"]}],
          open(os.path.join(STOCK, "stock.json"), "w"))
fetch.STOCK_DIR = STOCK
os.makedirs(os.path.join(TMP, "projects"))
os.environ["YTA_SOURCING_QUEUE"] = "0"                            # these runs test the lanes, not the one-video-at-a-time line (studio/joblock.py)
os.chdir(TMP)                                                   # fetch works in projects/<slug> of the folder it runs in


def plan(slug, n, gap=10.0, photo_every=0, subject="boat", queries=None):
    d = os.path.join(TMP, "projects", slug)
    os.makedirs(d, exist_ok=True)
    shots = [{"id": i + 1, "kind": "video", "start": i * gap, "text": f"the boat in the harbour, line {i + 1}",
              "queries": queries(i) if queries else ["boat harbour", "boat harbour drone"]} for i in range(n)]
    json.dump({"subject": subject, "photo_every": photo_every, "commentary": False, "shots": shots},
              open(os.path.join(d, "plan.json"), "w", encoding="utf-8"))
    json.dump({"duration": n * gap}, open(os.path.join(d, "words.json"), "w", encoding="utf-8"))
    return d


def sources(slug):
    return json.load(open(os.path.join(TMP, "projects", slug, "sources.json"), encoding="utf-8"))


def run(slug, redo=None, lanes=None, timeout=90, during=None):
    """fetch.fetch(slug) as the page runs it -> (console lines, seconds, the error raised or None)"""
    if lanes:
        os.environ["YTA_FETCH_LANES"] = str(lanes)
    else:
        os.environ.pop("YTA_FETCH_LANES", None)
    REC.clear(); LOGIN.clear(); CLAIMS.clear(); BOTSEEN.clear()
    out, res = io.StringIO(), {}

    def go():
        try:
            fetch.fetch(slug, redo)
        except BaseException as e:
            res["e"] = e
    t0 = time.time()
    with contextlib.redirect_stdout(out):
        th = threading.Thread(target=go, daemon=True)
        th.start()
        if during:
            during()
        th.join(timeout)
    ALL_OUT.append(out.getvalue())
    if th.is_alive():
        raise SystemExit(f"FAILED: the fetch of {slug} hung (over {timeout} s)")
    os.environ.pop("YTA_FETCH_LANES", None)
    ok(not glob.glob(os.path.join(LANES, "*.lock")) and not fetch._LM["on"],
       f"{slug}: every lane given back, one-lane rules again ({time.time() - t0:.1f} s)")
    return out.getvalue().splitlines(), time.time() - t0, res.get("e")


def did(lines):
    m = next((l for l in lines if l.startswith("[fetch] lanes: ")), "")
    return {int(a): int(b) for a, b in re.findall(r"lane (\d+) did (\d+)", m)}


def at_once(rs):
    rs = sorted(rs, key=lambda r: r[2])
    return any(b[2] < a[3] - 1e-4 for a, b in zip(rs, rs[1:]))


try:
    # ================================================================ 1. the kill switch
    print("1. YTA_FETCH_LANES=1: the one-lane run, exactly as before")
    L = env()
    cfg()
    plan("k1", 6); plan("k1ref", 6)
    lines, _, e = run("k1", lanes=1)
    seq1 = [(r[0], r[4][:2] if r[0] == "dl" else r[4]) for r in REC]
    os.environ.pop("YTA_FETCH_LANES", None)
    REC.clear()
    with contextlib.redirect_stdout(io.StringIO()):
        with netproxy.run_lane("reference"):
            fetch._fetch("k1ref")
    seq0 = [(r[0], r[4][:2] if r[0] == "dl" else r[4]) for r in REC]
    ok(e is None and seq1 == seq0 and sources("k1") == sources("k1ref"),
       f"same calls in the same order ({len(seq0)}) and the same sources.json as the one-lane reference")
    ok(not any("(lane " in l for l in lines if l.startswith("[fetch] shot")) and not any(re.match(r"\[fetch\] \d+ lanes?:", l) for l in lines),
       "...and its lines read as before (no lane tags, no lanes line)")

    # ================================================================ 2. every lane used
    print("2. three lanes: three workers, downloads at the same time, wall time")
    cfg(hits=vids(9), dl_s=0.3)
    plan("t2s", 9, gap=50.0); plan("t2", 9, gap=50.0)
    _, t_one, e1 = run("t2s", lanes=1)
    lines2, t_lanes, e2 = run("t2")
    rec2, login2 = list(REC), list(LOGIN)
    d2 = did(lines2)
    dls = [r for r in rec2 if r[0] == "dl"]
    ok(e1 is None and e2 is None and len(d2) == 3 and all(v > 0 for v in d2.values()) and sum(d2.values()) == 9,
       f"3 workers each did shots: {d2}")
    ok(any(a[1] != b[1] and a[2] < b[3] and b[2] < a[3] for a in dls for b in dls), "downloads on different lanes overlap in time")
    ok(t_lanes <= 0.65 * t_one, f"wall time {t_lanes:.2f} s on 3 lanes vs {t_one:.2f} s on one (<= 0.65x)")
    ok(all(v.get("platform") == "youtube" for v in sources("t2").values()) and len(sources("t2")) == 9, "every shot got its clip")
    ok(LIMITS and set(LIMITS) == {getattr(fetch, "SEARCH_HITS", 8)} and getattr(fetch, "SEARCH_HITS", 8) >= 16,
       f"footage round 3, gap 16: every search of the one- and three-lane runs asks for fetch.SEARCH_HITS hits "
       f"(one results page: {sorted(set(LIMITS))})")

    # ================================================================ 3. one job per IP, the search gap per lane (a lane replaced too)
    print("3. one job per IP; SEARCH_GAP_S per lane; a lane that dies stops (never swapped) and a free one joins")
    by = {}
    for r in rec2:
        by.setdefault(r[1], []).append(r)
    ok(not any(at_once(rs) for rs in by.values()), "3 lanes: never two calls at once on one lane")
    cfg(hits=vids(9), dl_s=0.15)
    plan("t3", 12, gap=50.0)

    def down_p1():
        time.sleep(0.5)
        netproxy._STATE[L[2]["proxy"]] = ("the proxy stopped answering (test)", time.time())
    lines3, _, e3 = run("t3", lanes=2, during=down_p1)
    rec3 = list(REC)
    lanes3 = {r[1] for r in rec3}
    ok(e3 is None and any(l.startswith("[fetch] lane 2 stopped: ") and "goes to another lane" in l for l in lines3)
       and any(l.startswith("[fetch] lane 3 (") and "joins" in l for l in lines3) and L[3]["id"] in lanes3
       and not any(l.startswith("[lanes]") and "is not working" in l for l in lines3),
       "a lane that went down mid-run stops and hands its shot back (no swap); the free lane 3 joins at once")
    by = {}
    for r in rec3:
        by.setdefault(r[1], []).append(r)
    ok(not any(at_once(rs) for rs in by.values()), "...never two calls at once on one lane, before or after")
    gaps = []
    for recs in (rec2, rec3):
        for lid in {r[1] for r in recs}:
            ss = sorted(r[2] for r in recs if r[0] == "search" and r[1] == lid)
            gaps += [b - a for a, b in zip(ss, ss[1:])]
    ok(gaps and min(gaps) >= fetch.SEARCH_GAP_S - 0.005, f"searches on one lane start >= SEARCH_GAP_S apart (closest {min(gaps):.3f} s)")
    ok(all(v.get("platform") == "youtube" for v in sources("t3").values()), "...and every shot still got its clip")

    # ================================================================ 4. the home login only on the home IP
    print("4. cookies.txt / the Chrome login only through the home lane")
    ok(login2 and all(lid == "direct" for lid, home, _, _ in login2 if home) and any(home for _, home, _, _ in login2),
       "3 lanes: the home login is only ever in options built on the home lane")
    ok(all(SID2 and "spare1" in ck for lid, home, ck, _ in login2 if lid == L[2]["id"]) and
       all(not ck for lid, home, ck, _ in login2 if lid == L[3]["id"]),
       "proxy lane 2 uses its own spare-account login, proxy lane 3 (no login of its own) none")
    names = {}
    for lid, home, ck, _ in login2:
        if ck:
            names.setdefault(lid, set()).add(ck)
    ok(len(names) == 2 and not (names["direct"] & names[L[2]["id"]]),
       f"the temp cookie copies are named per lane ({sorted(n for s in names.values() for n in s)})")
    ok(not glob.glob(os.path.join(tempfile.gettempdir(), f"yta_cookies_fetch_{os.getpid()}_*")), "...and none is left after the run")
    L = env()
    cfg(hits=vids(9), dl_s=0.15)
    plan("t4", 12, gap=50.0)

    def down_home():
        time.sleep(0.5)
        netproxy._STATE["direct"] = ("YouTube sends your own internet too slowly (test)", time.time())
    lines4, _, e4 = run("t4", lanes=2, during=down_home)
    swapped = [x for x in LOGIN if x[0] == L[3]["id"]]
    ok(e4 is None and any(l.startswith("[fetch] lane 1 stopped: ") for l in lines4) and swapped
       and not any(home for _, home, _, _ in swapped) and all(lid == "direct" for lid, home, _, _ in LOGIN if home)
       and not any(l.startswith("[lanes]") and "is not working" in l for l in lines4),
       f"the home lane stops (never swapped onto a proxy); proxy lane 3 joins with no home login ({len(swapped)} calls)")
    env(direct=False, proxies=(1, 2, 3), login1=False)
    netproxy._STATE.pop("direct", None)
    cfg(hits=vids(9))
    plan("t4b", 6, gap=50.0)
    _, _, e4b = run("t4b")
    ok(e4b is None and LOGIN and not any(home for _, home, _, _ in LOGIN),
       f"home internet not a lane: no lane gets cookies.txt or the Chrome login ({len(LOGIN)} calls)")

    # ================================================================ 5. no double use under pressure
    print("5. 3 lanes, 40 shots, every search the same 3 videos: the rules of one run hold")
    L = env()
    cfg(hits=vids(3), dl_s=0.03, photos=["https://img.example/a.jpg", "https://img.example/b.jpg", "https://img.example/c.jpg"])
    d5 = plan("t5", 40, gap=10.0, photo_every=3)
    lines5, _, e5 = run("t5")
    reg5 = sources("t5")
    tl = {str(i + 1): i * 10.0 for i in range(40)}
    yt = {}
    for sid, v in reg5.items():
        if v.get("platform") == "youtube":
            yt.setdefault(v["id"], []).append((v["from"], v["to"], tl[sid]))
    ok(e5 is None and len(reg5) == 40 and yt, f"40 shots done ({sum(len(x) for x in yt.values())} clips, the rest photos / library / cards)")
    ok(all(len(x) <= fetch.max_uses(700) for x in yt.values()), f"max_uses kept ({ {k: len(x) for k, x in yt.items()} })")
    ok(all(not (a[0] < b[1] and b[0] < a[1]) for x in yt.values() for i, a in enumerate(x) for b in x[i + 1:]),
       "no two windows of one video overlap")
    ok(all(abs(a[2] - b[2]) >= fetch.MIN_GAP_S for x in yt.values() for i, a in enumerate(x) for b in x[i + 1:]),
       "MIN_GAP_S holds on the timeline")
    ph = [v["url"] for v in reg5.values() if v.get("kind") == "image"]
    st = [v["title"] for v in reg5.values() if v.get("platform") == "library"]
    ok(ph and len(ph) == len(set(ph)) and st and all(st.count(f) <= 2 for f in st),
       f"each photo used once ({len(ph)}), each library clip at most twice ({len(st)} uses)")

    # ================================================================ 6. reservations given back
    print("6. reservations: a refused try frees its window, an unused weak clip is released")
    cl = fetch.Claims({}, {}, pad=fetch.EXTRA)
    t1 = cl.reserve("1", "v", 700, 100.0, 10.0, 0.0)
    ok(t1 and cl.reserve("2", "v", 700, 104.0, 10.0, 100.0) is None and cl.reserve("2", "v", 700, 300.0, 10.0, 20.0) is None,
       "a window held by shot 1 blocks the same window and the same 45 s of timeline for shot 2")
    ok(cl.reserve("1", "v", 700, 300.0, 10.0, 0.0), "...but never shot 1 itself (its own picks stay as on one lane)")
    cl.release_owner("1")
    ok(cl.reserve("2", "v", 700, 104.0, 10.0, 100.0), "refused (released): shot 2 may take that window now")
    ta = cl.hold_alt(cl.reserve("3", "w", 700, 50.0, 10.0, 300.0))
    ok(cl.reserve("4", "w", 700, 52.0, 10.0, 500.0) is None, "a held weak clip keeps its window")
    cl.release(ta)
    ok(cl.reserve("4", "w", 700, 52.0, 10.0, 500.0), "...and gives it back when its shot does not use it")
    c2 = fetch.Claims({}, {})
    tk = c2.reserve("5", "x", 80, 10.0, 5.0, 0.0)
    ok(c2.commit_alt(tk, 10.0, 15.0) and c2.reserve("6", "x", 80, 40.0, 5.0, 200.0) is None,
       "a used weak clip counts (a short video's only use)")
    L = env()
    cfg(hits=vids(2), score={"vidaaaaaaaa": 0.005})
    plan("t6", 3, gap=50.0)
    _, _, e6 = run("t6")
    reg6 = sources("t6")
    ok(e6 is None and all(v.get("id") == "vidbbbbbbbb" for v in reg6.values()) and CLAIMS and not CLAIMS[-1].res
       and "vidaaaaaaaa" not in CLAIMS[-1].used,
       "a run: the weak clip (refused by the picture check) is released once a better one is used - nothing left reserved")
    cfg(hits=vids(1), score={"vidaaaaaaaa": 0.005})
    plan("t6b", 1)
    _, _, e6b = run("t6b")
    ok(e6b is None and sources("t6b")["1"].get("weak_match") and not CLAIMS[-1].res, "...the only clip, weak: used as the closest clip")

    # ================================================================ 7. a spare lane stops at its first bot check
    print("7. a spare lane: its first bot check stops it, its shot goes to another lane")
    L = env()
    cfg(hits=vids(6), bot={L[2]["id"]})
    plan("t7", 6, gap=50.0)
    fetch._bot_seen = _bot_seen_rec
    try:
        lines7, _, e7 = run("t7")
    finally:
        fetch._bot_seen = _BS
    cnt = [x[1] for x in BOTSEEN if isinstance(x, tuple)]
    stop7 = [l for l in lines7 if l.startswith("[fetch] lane 2 stopped:")]
    ok(e7 is None and len(stop7) == 1 and "goes to another lane" in stop7[0], f"lane 2 stopped once: {stop7[:1]}")
    ok(cnt == [L[2]["id"]], f"one bot check counted, on lane 2 only - the login lane's count untouched ({len(cnt)})")
    ok(len(sources("t7")) == 6 and all(v.get("platform") == "youtube" for v in sources("t7").values()) and not did(lines7).get(2),
       f"its shot was redone on another lane: every shot has its clip ({did(lines7)})")

    # ================================================================ 8. the login lane's BOT_LIMIT
    print("8. the home lane: BOT_LIMIT bot checks stop only it")
    L = env()
    cfg(hits=vids(6), bot={"direct"})
    plan("t8", 8, gap=50.0)
    fetch._bot_seen = _bot_seen_rec
    try:
        lines8, _, e8 = run("t8")
    finally:
        fetch._bot_seen = _BS
    cnt = [x[1] for x in BOTSEEN if isinstance(x, tuple)]
    ok(e8 is None and any(l.startswith("[fetch] lane 1 stopped:") for l in lines8) and cnt == ["direct"] * fetch.BOT_LIMIT,
       f"the home lane stopped after {len(cnt)} bot checks (BOT_LIMIT {fetch.BOT_LIMIT}), only its own counted")
    ok(all(v.get("platform") == "youtube" for v in sources("t8").values()) and len(sources("t8")) == 8
       and not any(l.startswith(("[fetch] lane 2 stopped", "[fetch] lane 3 stopped")) for l in lines8),
       f"the proxy lanes finished the shots ({did(lines8)})")

    # ================================================================ 9. the hand-back cap
    print("9. a shot handed back twice falls back where it is")
    L = env(direct=False, proxies=(1, 2, 3))
    cfg(hits=vids(3), bot={l["id"] for l in L.values()})
    plan("t9", 1)
    lines9, _, e9 = run("t9")
    ok(e9 is None and sum("goes to another lane" in l for l in lines9) == fetch.HANDBACK_MAX
       and sources("t9")["1"].get("platform") in ("library", "none"),
       f"handed back {fetch.HANDBACK_MAX} times, then a library clip / card on the third lane ({sources('t9')['1'].get('platform')})")

    # ================================================================ 10. every lane blocked
    print("10. every lane blocked: photos / library clips / cards, no hang, 100 %")
    L = env()
    cfg(hits=vids(6), bot={l["id"] for l in L.values()})
    plan("t10", 6, gap=50.0)
    PSET.clear()
    lines10, t10, e10 = run("t10")
    reg10 = sources("t10")
    last = [p for p in PSET if p[0] == "t10"]
    ok(e10 is None and len(reg10) == 6 and not any(v.get("platform") == "youtube" for v in reg10.values()),
       f"every shot fell back ({sorted({v.get('platform') for v in reg10.values()})}) in {t10:.1f} s")
    ok(last and last[-1][1] == 100 and any("no download lane is left" in l for l in lines10), "the bar ends at 100 %, said once in plain words")

    # ================================================================ 11. a lane that comes back
    print("11. a lane down at the start joins when it works again")
    L = env()
    netproxy._STATE[L[3]["proxy"]] = ("down (test)", time.time())
    cfg(hits=vids(12), dl_s=0.15)
    plan("t11", 12, gap=50.0)
    _j = fetch.JOIN_S
    fetch.JOIN_S = 0.3

    def back():
        time.sleep(0.5)
        netproxy._STATE[L[3]["proxy"]] = ("", time.time())
    try:
        lines11, _, e11 = run("t11", during=back)
    finally:
        fetch.JOIN_S = _j
    ok(e11 is None and any(re.match(r"\[fetch\] 2 lanes: ", l) for l in lines11) and any(l.startswith("[fetch] lane 3 (") and "joins" in l
                                                                                          for l in lines11)
       and did(lines11).get(3, 0) > 0, f"started on 2 lanes, lane 3 joined later and did shots ({did(lines11)})")

    # ================================================================ 12. another video waiting
    print("12. another video waits for a lane: the extra lanes go to it after their shot")
    L = env()
    cfg(hits=vids(10), dl_s=0.1)
    plan("t12", 10, gap=50.0)
    wf = os.path.join(LANES, f"wait_{os.getppid()}_1.json")
    json.dump({"pid": os.getppid(), "what": "footage fetch (another video)", "since": time.time()}, open(wf, "w"))
    try:
        lines12, _, e12 = run("t12")
    finally:
        os.remove(wf)
    gave = [l for l in lines12 if "another video is waiting" in l and "stopped" in l]
    ok(e12 is None and netproxy.others_waiting() == 0 and len(gave) == 2 and not any(l.startswith("[fetch] lane 1 stopped") for l in gave)
       and all(v.get("platform") == "youtube" for v in sources("t12").values()) and len(sources("t12")) == 10,
       f"lanes 2 and 3 were given away, lane 1 went on to the end ({did(lines12)})")

    # ================================================================ 13. errors
    print("13. a shot's first error: tried again; a second: the run stops, lanes given back")
    L = env()
    seen = set()

    def once(p):
        if p.endswith("shot_3.mp4") and "3" not in seen:
            seen.add("3")
            return True
        return False
    cfg(hits=vids(6), probe_err=once)
    plan("t13", 6, gap=50.0)
    lines13, _, e13 = run("t13")
    ok(e13 is None and any(re.match(r"\[fetch\] shot 3: error probe boom \(test\) - tried again on another lane", l) for l in lines13)
       and sources("t13")["3"].get("platform") == "youtube", "one error: the shot went back once and got its clip")
    cfg(hits=vids(6), probe_err=lambda p: p.endswith("shot_2.mp4"))
    plan("t13b", 6, gap=50.0)
    _, _, e13b = run("t13b")
    ok(isinstance(e13b, RuntimeError) and "probe boom" in str(e13b) and isinstance(sources("t13b"), dict),
       "a second error on the same shot is raised; no lane lock is left and sources.json is valid")

    # ================================================================ 14. atomic saves
    print("14. sources.json: a reader never sees half a file; Windows' refused swap is retried; a stray temp file is ignored")
    L = env()
    cfg(hits=vids(12), dl_s=0.02)
    d14 = plan("t14", 20, gap=50.0)
    open(os.path.join(d14, "sources.json.4242.tmp"), "w").write("{half a file")
    rd = {"bad": 0, "reads": 0, "stop": False}

    def reader():
        p = os.path.join(d14, "sources.json")
        while not rd["stop"]:
            try:
                with open(p, encoding="utf-8") as f:
                    json.load(f)
                rd["reads"] += 1
            except (FileNotFoundError, PermissionError):
                pass
            except ValueError:
                rd["bad"] += 1
    rt_ = threading.Thread(target=reader, daemon=True)
    rt_.start()
    _rep, fails = os.replace, [0]

    def flaky(a, b):
        if str(b).endswith("sources.json") and fails[0] < 3:
            fails[0] += 1
            raise PermissionError(13, "The process cannot access the file because it is being used by another process")
        return _rep(a, b)
    os.replace = flaky
    try:
        _, _, e14 = run("t14")
    finally:
        os.replace = _rep
        rd["stop"] = True
        rt_.join(5)
    ok(e14 is None and rd["bad"] == 0 and rd["reads"] > 0, f"{rd['reads']} reads during the run, none saw a broken file")
    ok(fails[0] == 3 and len(sources("t14")) == 20, "the refused swaps were retried, every shot is in the file")
    ok(not glob.glob(os.path.join(d14, "sources.json.*.tmp")), "the stray temp file was dropped, no temp file left")

    # ================================================================ 15. resume and redo
    print("15. resume and redo")
    reg = sources("t14")
    for sid in ("4", "5"):
        reg.pop(sid)
    json.dump(reg, open(os.path.join(d14, "sources.json"), "w", encoding="utf-8"))
    _, _, e15 = run("t14")
    ok(e15 is None and sorted({r[4][2] for r in REC if r[0] == "dl"}) == ["shot_4.mp4", "shot_5.mp4"] and len(sources("t14")) == 20,
       "a resume downloads only the shots without footage")
    old = sources("t14")["2"]["id"]
    _, _, e15b = run("t14", redo=[2])
    ok(e15b is None and {r[4][2] for r in REC if r[0] == "dl"} == {"shot_2.mp4"} and sources("t14")["2"]["id"] != old,
       f"a redo runs only its shot and avoids its old video ({old} -> {sources('t14')['2']['id']})")

    # ================================================================ 16. progress and the page's log filter
    print("16. the bar never goes back and ends at N/N; the page's log keeps every lane line")
    PSET.clear()
    L = env()
    cfg(hits=vids(12), dl_s=0.05)
    plan("t16", 12, gap=50.0)
    lines16, _, e16 = run("t16")
    ps = [p for p in PSET if p[0] == "t16"]
    ok(e16 is None and all(b[1] >= a[1] for a, b in zip(ps, ps[1:])) and any(p[2] == "12/12 shots" for p in ps) and ps[-1][1] == 100,
       f"{len(ps)} bar updates, never backwards, '12/12 shots', then 100 %")
    src = open(os.path.join(ROOT, "app", "jobs.py"), encoding="utf-8").read()
    m = re.search(r"\n(    def filt\(l\):\n(?:        .*\n)+)", src)
    ns = {"re": re, "seen": {"n": 0, "ids": set()}}
    exec(textwrap.dedent(m.group(1)), ns)
    filt = ns["filt"]
    lane_lines = [l for l in lines16 + lines3 + lines4 + lines7 if re.match(r"\[fetch\] (shot \d+ \(lane \d+\)|\d+ lanes?:|lanes:|lane \d+)", l)]
    ok(any(re.match(r"\[fetch\] shot \d+ \(lane \d\): ", l) for l in lines16) and lane_lines and all(filt(l) for l in lane_lines),
       f"every [fetch] lane line ({len(lane_lines)}) and every 'shot N (lane M)' line reaches job.log")
    ok(filt("[lanes] lane 2 is not working - footage fetch (x) goes on through lane 3") and ns["seen"]["n"] > 0,
       "...and the [lanes] lines too")

    # ================================================================ 17. one picture check at a time; a face finder per thread
    print("17. one picture check at a time; one face finder per thread")
    ok(SC["max"] == 1, f"the picture check never ran twice at once (max {SC['max']} over every run)")
    got = []
    ths = [threading.Thread(target=lambda: got.append((fetch._face(), fetch._face()))) for _ in range(2)]
    for t in ths:
        t.start()
    for t in ths:
        t.join()
    ok(got[0][0] is got[0][1] and got[0][0] is not got[1][0], "each thread its own OpenCV face finder (kept for that thread)")
    ok(PF["n"] > 0 and not PF["miss"] and PF["extra"] and all(x == [(f"{t:.6f}", "scale=640:-1") for t in (6.0, 18.0, 30.0, 42.0, 54.0)]
                                                              for x in PF["extra"]),
       f"(footage fetch speed) every checked clip's frames decoded once first, on its own lane ({PF['n']} clips): the face "
       f"check's 5 frames among them (10 / 30 / 50 / 70 / 90 % at 640 px - the overlay check's moments)")

    # ================================================================ 18. the claims lock is a leaf
    print("18. the claims lock is never held for a download, a cut, a check or a photo search")
    ok(not VIOL, f"no rule broken in any run ({VIOL[:2]})")

    # ================================================================ 19. Openverse switch-off
    print("19. Openverse down: skipped for 15 min after its first timeout, said once")
    calls, said = [], io.StringIO()
    _get = requests.get

    def hang(*a, **k):
        calls.append(k.get("timeout"))
        raise requests.Timeout("read timed out (test)")
    requests.get = hang
    fetch._OV.update(until=0.0, said=False)
    try:
        with contextlib.redirect_stdout(said):
            r1 = REAL_OV("boat harbour", os.path.join(TMP, "ov.jpg"))
            t = time.perf_counter()
            r2 = REAL_OV("boat harbour 2", os.path.join(TMP, "ov.jpg"))
            dt = time.perf_counter() - t
            fetch._OV["until"] = time.time() - 1                    # 15 min later
            REAL_OV("boat harbour 3", os.path.join(TMP, "ov.jpg"))
    finally:
        requests.get = _get
        fetch._OV.update(until=0.0, said=False)
    ALL_OUT.append(said.getvalue())
    ok(r1 is None and r2 is None and calls[:1] == [fetch.OV_TIMEOUT] and fetch.OV_TIMEOUT <= 8 and dt < 0.001,
       f"a {fetch.OV_TIMEOUT} s timeout, then the next call returns at once ({dt * 1e6:.0f} us)")
    ok(len(calls) == 2 and said.getvalue().count("Openverse is not answering") == 1 and fetch.OV_OFF_S == 900,
       "tried again after 15 min; the switch-off was said once")

    # ================================================================ review fixes (2026-10-30)
    print("R0/R7. a resume in lane mode: the bar starts at the shots already done, never past N/N")
    L = env()
    cfg(hits=vids(12), dl_s=0.05)
    d21 = plan("r0", 20, gap=50.0)
    _, _, e = run("r0")
    reg = sources("r0")
    for sid in ("18", "19", "20"):
        reg.pop(sid)
    json.dump(reg, open(os.path.join(d21, "sources.json"), "w", encoding="utf-8"))
    PSET.clear()
    _, _, e21 = run("r0")
    ds = [int(m.group(1)) for _, _, d in [p for p in PSET if p[0] == "r0"] for m in [re.match(r"(\d+)/20 shots", d or "")] if m]
    ok(e is None and e21 is None and LANES_RUNS and LANES_RUNS[-1].k0 == 17 and ds[:2] == [0, 17] and max(ds) == 20
       and all(b >= a for a, b in zip(ds, ds[1:])),
       f"the bar (0 at its start) says 17 before any lane starts, then up to 20/20 - never past it ({sorted(set(ds))})")

    print("R1/R3/R8. lane workers never swap; a bot-checked lane stays out; a lane stopped for another reason is not blamed")
    L = env()
    cfg(hits=vids(12), dl_s=0.12, bot={L[2]["id"]}, bot_once={"direct"})
    plan("r1", 14, gap=50.0)

    def home_down():
        time.sleep(0.6)
        netproxy._STATE["direct"] = ("YouTube sends your own internet too slowly (test)", time.time())
    lines_r1, _, er1 = run("r1", during=home_down)
    inst = LANES_RUNS[-1]
    p1_dl = [r for r in REC if r[0] == "dl" and r[1] == L[2]["id"]]
    ok(er1 is None and L[2]["id"] in inst.botout and "direct" not in inst.botout,
       f"lane 2 (bot check) is kept out; the home lane, stopped as too slow after 1 bot check, is not ({len(inst.botout)} out)")
    ok(len(p1_dl) == 1 and not any(l.startswith("[lanes]") and "is not working" in l for l in lines_r1)
       and all(v.get("platform") == "youtube" for v in sources("r1").values()),
       "no worker ever lands on the stopped lane again (one call there: its bot check); every shot got its clip")

    print("R5. a proxy lane without a login: a bot-checked lookup is asked ONCE")
    import yt_dlp
    L = env(login1=False)
    calls = []

    class BotYDL:
        def __init__(self, o):
            calls.append(dict(o))

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def extract_info(self, url, download=False, process=True):
            raise Exception("ERROR: [youtube] x: Sign in to confirm you're not a bot")
    _Y, _lk = yt_dlp.YoutubeDL, fetch._lookup
    yt_dlp.YoutubeDL, fetch._lookup = BotYDL, REAL_LOOKUP
    fetch._LM.update(on=True, login="direct")
    e5, n_bot = None, -1
    try:
        with netproxy.using(L[3]):
            try:
                fetch._lookup("vidnologin1")
            except fetch.BotCheck as x:
                e5 = x
            n_bot = fetch._bot_n()
    finally:
        yt_dlp.YoutubeDL, fetch._lookup = _Y, _lk
        fetch._lm_off()
        fetch._LOOK.clear()
    ok(e5 is not None and len(calls) == 1 and not calls[0].get("cookiefile") and n_bot == 1,
       f"one request, no login, the bot check counted once ({len(calls)} request(s))")

    print("R6/R9. a save another program blocked: its temp file is taken back in by the next run, never deleted unread")
    L = env()
    cfg(hits=vids(12), dl_s=0.02)
    d6 = plan("r6", 6, gap=50.0)
    _rep2 = os.replace

    def blocked(a, b):
        if str(b).endswith(os.path.join("r6", "sources.json")):
            raise PermissionError(13, "in use (test)")
        return _rep2(a, b)
    os.replace = blocked
    try:
        _, _, e6a = run("r6")
    finally:
        os.replace = _rep2
    tmps = glob.glob(os.path.join(d6, "sources.json.*.tmp"))
    ok(isinstance(e6a, RuntimeError) and "takes them back in" in str(e6a) and len(tmps) == 1 and not os.path.exists(os.path.join(d6, "sources.json")),
       "every save refused: the run says the shots wait in the temp file, and they do")
    lines6, _, e6b = run("r6")
    ok(e6b is None and not [r for r in REC if r[0] == "dl"] and len(sources("r6")) == 6 and not glob.glob(os.path.join(d6, "sources.json.*.tmp"))
       and any("are back in sources.json" in l for l in lines6), "the next run takes the 6 shots back in: nothing downloaded again, temp file gone")
    reg = sources("r6")
    old2 = reg.pop("2")
    json.dump(reg, open(os.path.join(d6, "sources.json"), "w", encoding="utf-8"))
    stray = os.path.join(d6, "sources.json.31337.tmp")
    json.dump({**reg, "2": old2}, open(stray, "w", encoding="utf-8"))
    os.utime(stray, (time.time() - 3600, time.time() - 3600))                 # OLDER than sources.json: it predates a later rewrite
    _, _, e6c = run("r6")
    ok(e6c is None and [r for r in REC if r[0] == "dl"] and "2" in sources("r6") and not os.path.exists(stray),
       "an older temp file is dropped, never merged (a review may have removed that shot on purpose): the missing shot is fetched again")

    print("R10. another job riding a lane's IP unlocked: the fetch's next call there waits for it")
    L = env()
    cfg(hits=vids(12), dl_s=0.05)
    plan("r10", 12, gap=50.0)
    _rp = fetch.RIDE_POLL_S
    fetch.RIDE_POLL_S = 0.05
    ride = {}

    def rider():
        with netproxy._unlocked("a link download (test)"):
            ride["t0"] = time.time()
            ride["marks"] = netproxy.riders(L[2]["id"])            # (its own mark is not "another job" for itself)
            time.sleep(0.8)
            ride["t1"] = time.time()
    rth = threading.Thread(target=rider, daemon=True)
    rth.start()
    time.sleep(0.05)
    try:
        lines10, _, e10 = run("r10")
    finally:
        rth.join(5)
        fetch.RIDE_POLL_S = _rp
    p1 = [r for r in REC if r[1] == L[2]["id"] and ride["t0"] <= r[2] < ride["t1"]]
    ok(e10 is None and ride.get("marks") == [] and not p1
       and any(l.startswith("[fetch] lane 2 waits: a link download (test) uses this IP") for l in lines10)
       and [r for r in REC if r[1] == L[2]["id"]] and not netproxy.riders(L[2]["id"]) and not glob.glob(os.path.join(LANES, "ride_*.json")),
       "lane 2 made no YouTube call while the link download rode its IP, said so once, then worked; the mark is gone")

    print("R11. the page's redo counter counts shots FINISHED, not started")
    src = open(os.path.join(ROOT, "app", "jobs.py"), encoding="utf-8").read()
    m = re.search(r"\n(def redo_done\(.*?\n)(?=\n\n)", src, re.S)
    ns2 = {"os": os}
    exec(m.group(1), ns2)
    rd_ = ns2["redo_done"]
    dr = plan("r11", 3)
    os.makedirs(os.path.join(dr, "media"), exist_ok=True)
    old = {"1": {"platform": "youtube", "file": "media/shot_1.mp4"}, "2": {"platform": "none", "file": None},
           "3": {"platform": "youtube", "file": "media/shot_3.mp4"}}
    for f in ("shot_1.mp4", "shot_3.mp4"):
        open(os.path.join(dr, "media", f), "w").write("x")
    t0r = time.time() + 1
    ok(rd_(dr, old, [1, 2, 3], t0r, dict(old)) == 0, "3 redo shots started (their old entries still there, the old card too): 0 finished")
    new = dict(old, **{"2": {"platform": "library", "file": "media/shot_3.mp4"}})
    os.utime(os.path.join(dr, "media", "shot_1.mp4"), (t0r + 5, t0r + 5))
    ok(rd_(dr, new, [1, 2, 3], t0r, dict(old)) == 2, "one new entry + one new file: 2 finished")

    # ================================================================ 19b. a ride mark left by a killed job
    print("19b. a ride mark whose pid now belongs to another program is dropped, and a lane never waits on a mark for hours")
    os.makedirs(LANES, exist_ok=True)
    mk = os.path.join(LANES, "ride_%d_1.json" % os.getpid())                 # our live pid, another thread id: "another job"
    ps19 = netproxy._pstart
    try:
        # twice: as this PC, then as a Mac - no /proc there, so a cheap _pstart is None and only cheap=False runs `ps`. Every Mac
        # mark held None and riders() never saw a reused pid (bug mw6auskb, 2026-11-07); checked this way, a Windows run sees it too
        for mac19 in (False, True):
            tag19 = "macOS" if mac19 else "this PC"
            netproxy._pstart = (lambda pid, cheap=True: None if cheap else ps19(pid, cheap=False)) if mac19 else ps19
            netproxy._ME.clear()
            json.dump({"pid": os.getpid(), "started": "not-this-process", "lane": "px-x", "what": "a link download",
                       "since": time.time()}, open(mk, "w", encoding="utf-8"))
            ok(netproxy.riders("px-x") == [] and not os.path.exists(mk),
               f"{tag19}: pid reused by another program (start time differs): mark dropped")
            got19 = {}

            def ride19():
                with netproxy._unlocked("a link download"):                  # the real writer: a link download riding unlocked
                    f19 = [p for p in glob.glob(os.path.join(LANES, "ride_*.json")) if p != mk]
                    got19["mark"] = json.load(open(f19[0], encoding="utf-8")) if f19 else {}
            th19 = threading.Thread(target=ride19)
            th19.start()
            th19.join(10)
            mark19 = dict(got19.get("mark") or {}, lane="px-x")
            ok(mark19.get("started") is not None and mark19["started"] == netproxy._me(),
               f"{tag19}: a riding job's mark holds its start time ({mark19.get('started')!r}), the one its lane locks hold")
            json.dump(mark19, open(mk, "w", encoding="utf-8"))               # that job killed (Force Quit): its mark stays behind
            ok(netproxy.riders("px-x") == ["a link download"], f"{tag19}: the same mark from the real, running job is kept")
            netproxy._pstart = lambda pid, cheap=True: None if (mac19 and cheap) else "a later start"   # its pid: another program's
            ok(netproxy.riders("px-x") == [] and not os.path.exists(mk),
               f"{tag19}: ...and dropped once its pid belongs to another program (another start time)")
    finally:
        netproxy._pstart = ps19
        netproxy._ME.clear()
    json.dump({"pid": os.getpid(), "started": netproxy._me(), "lane": "px-x", "what": "a link download",
               "since": time.time()}, open(mk, "w", encoding="utf-8"))
    old_max, old_poll, old_lid = fetch.RIDE_MAX_S, fetch.RIDE_POLL_S, fetch._lid
    fetch.RIDE_MAX_S, fetch.RIDE_POLL_S, fetch._lid = 0.3, 0.05, (lambda: "px-x")
    try:
        t0w = time.time(); fetch._ride_wait()
        ok(time.time() - t0w < 5, "a mark nothing removes holds the lane only RIDE_MAX_S, then the lane goes on")
    finally:
        fetch.RIDE_MAX_S, fetch.RIDE_POLL_S, fetch._lid = old_max, old_poll, old_lid
        os.remove(mk)

    # ================================================================ 21. the raw window refused before its re-encode
    print("21. a window refused raw (a cut / a talking head, before the re-encode): another moment, its reservation given back")
    for ln in (1, None):
        L = env()
        firsts = {}

        def refuse(vid, start):                                 # video A: a cut everywhere; video B: a face at its first moment
            if vid == "vidaaaaaaaa":
                return ("cut",)
            if vid == "vidbbbbbbbb" and firsts.setdefault(vid, start) == start:
                return ("face", 0.0)
            return None
        cfg(hits=vids(4), refuse=refuse)
        NEEDS.clear()
        slug21 = f"t21_{ln or 'n'}"
        plan(slug21, 4, gap=50.0)
        lines21, _, e21 = run(slug21, lanes=ln)
        reg21 = sources(slug21)
        rej21 = [json.loads(x) for x in open(os.path.join(TMP, "projects", slug21, "rejected.jsonl"), encoding="utf-8")]
        dla = [r for r in REC if r[0] == "dl" and r[4][0] == "vidaaaaaaaa"]
        cuts21 = [l for l in lines21 if "cut / black flash inside the clip" in l and "(seen before cutting it) -> trying another moment" in l]
        faces21 = [l for l in lines21 if "talking head at" in l and "(seen before cutting it)" in l]
        tag = "one lane" if ln == 1 else "several lanes"
        ok(e21 is None and len(reg21) == 4 and all(v.get("platform") == "youtube" and v["id"] != "vidaaaaaaaa" for v in reg21.values())
           and len({r[4][1] for r in dla}) >= 2 and len(cuts21) == len(dla)
           and len(faces21) == sum(1 for r in REC if r[0] == "dl" and r[4][:2] == ("vidbbbbbbbb", round(firsts["vidbbbbbbbb"], 2))) >= 1,
           f"{tag}: every shot got a clip; video A refused raw {len(dla)} times at {len({r[4][1] for r in dla})} moments (another "
           f"moment each time, not another video), B's face at its first moment each time it was tried ({len(faces21)})")
        ok(sum(1 for r in rej21 if r["source"].startswith("vidaaaaaaaa") and "cut / black flash" in r["reason"]) == len(dla)
           and CLAIMS and not CLAIMS[-1].res and "vidaaaaaaaa" not in CLAIMS[-1].used,
           f"{tag}: each cut logged in rejected.jsonl like the clip check's; every refused window's reservation given back")
        ok(NEEDS and all(n is not None and abs(n + fetch.EXTRA - d) < 1e-6 for n, d in NEEDS),
           f"{tag}: every footage try asked for the raw check with the shot's own length ({len(NEEDS)} tries)")
        # footage round 3, gap 20: a search's talking head is a rejected.jsonl row now (a subject film's always was), with its
        # window - a redo / a later run reads it back (fetch._seen_load) and never downloads it again
        heads21 = [r for r in rej21 if r["source"].startswith("vidbbbbbbbb@") and r["reason"].startswith("talking head")]
        chk(f"{tag}: each raw talking-head refusal of B is a rejected.jsonl row 'talking head ...' with its window (moment, "
            f"length, verdict 'face') - {len(heads21)} rows for {len(faces21)} refusals",
            lambda: len(heads21) == len(faces21) >= 1
            and all(r["window"]["v"] == "face" and abs(r["window"]["s"] - firsts["vidbbbbbbbb"]) < 0.01
                    and r["window"]["d"] > fetch.TAKE_MIN for r in heads21))

    # ================================================================ 22. the run's search memory
    print("22. the run's search memory: one search per (query, cc) for every lane, [] never kept, searches.json, the switch")
    fetch.RUN_MEMORY = True
    try:
        for ln in (1, None):
            tag = "one lane" if ln == 1 else "several lanes"
            L = env()
            cfg(hits=vids(9))
            slug22 = f"t22_{ln or 'n'}"
            d22 = plan(slug22, 8, gap=50.0)
            lines22, _, e22 = run(slug22, lanes=ln)
            s22 = [r for r in REC if r[0] == "search"]
            reg22 = sources(slug22)
            memo22 = [l for l in lines22 if "remembered from an earlier search, no new YouTube search" in l]
            nl = len({r[1] for r in REC})
            ok(e22 is None and len(reg22) == 8 and all(v.get("platform") == "youtube" for v in reg22.values())
               and [r[4] for r in s22] == ["boat harbour"] * len(s22) and 1 <= len(s22) <= (1 if ln == 1 else nl)
               and len(memo22) == 8 - len(s22),
               f"{tag}: 8 shots, 'boat harbour' searched {len(s22)} time(s) ({nl} lane(s): two lanes asking a new search at the "
               f"same instant may both search), {len(memo22)} shots took it from the memory - every shot got its clip")
            sj = json.load(open(os.path.join(d22, "searches.json"), encoding="utf-8"))["searches"]
            ok([(x["q"], x["cc"]) for x in sj] == [("boat harbour", True)] and len(sj[0]["hits"]) == 9
               and set(sj[0]["hits"][0]) <= set(fetch._Found.KEEP) and not glob.glob(os.path.join(d22, "searches.json.*.tmp")),
               f"{tag}: searches.json holds the one search (its hits trimmed to what the shot code reads), no temp file left")
            _, _, e22b = run(slug22, redo=list(range(1, 9)), lanes=ln)
            ok(e22b is None and not [r for r in REC if r[0] == "search"]
               and all(v.get("platform") == "youtube" for v in sources(slug22).values()),
               f"{tag}: a redo of all 8 shots searches nothing (searches.json) and still gets clips")
            sj[0]["t"] = time.time() - fetch.SEARCH_KEEP_S - 60
            json.dump({"searches": sj}, open(os.path.join(d22, "searches.json"), "w", encoding="utf-8"))
            _, _, e22c = run(slug22, redo=[1], lanes=ln)
            ok(e22c is None and [r[4] for r in REC if r[0] == "search"] == ["boat harbour"],
               f"{tag}: a searches.json older than SEARCH_KEEP_S is not used (searched again)")

        L = env()
        cfg(hits=vids(9), empty_first=True)
        plan("t22e", 4, gap=50.0)
        lines22e, _, e22e = run("t22e", lanes=1)
        sq = [r[4] for r in REC if r[0] == "search"]
        ok(e22e is None and sq == ["boat harbour", "boat harbour drone", "boat harbour"]
           and all(v.get("platform") == "youtube" for v in sources("t22e").values()),
           f"an empty answer is never kept: the next shot searches 'boat harbour' again, then the memory serves it ({sq})")

        L = env()
        cfg(hits=vids(12), search_s=0.03)
        qs5 = [f"boat harbour {k}" for k in range(5)]
        plan("t22d", 30, gap=50.0, queries=lambda i: [qs5[i % 5], "boat harbour drone"])
        VIOL.clear()
        _, _, e22d = run("t22d", timeout=180)
        per = {}
        for r in REC:
            if r[0] == "search":
                per[(r[1], r[4])] = per.get((r[1], r[4]), 0) + 1
        nl = len({r[1] for r in REC})
        # (footage round 3, batch 12: a search's ranks 9-12 wait for the shot's 2nd planned search - a shot whose first 8 hits
        # are held by other shots searches 'boat harbour drone' first: a 6th shared query, once per lane like the others)
        qset = {q for _, q in per}
        ok(e22d is None and not VIOL and max(per.values()) == 1 and set(qs5) <= qset <= set(qs5) | {"boat harbour drone"}
           and sum(per.values()) <= len(qset) * nl and all(v.get("platform") == "youtube" for v in sources("t22d").values()),
           f"3 lanes, 30 shots, 5 shared queries (+ the shots' 2nd one): {sum(per.values())} searches ({sorted(qset)}), each query "
           f"at most once per lane, no rule broken {VIOL[:1]}")

        os.environ["YTA_FETCH_MEMORY"] = "0"
        try:
            L = env()
            cfg(hits=vids(9))
            d22o = plan("t22o", 6, gap=50.0)
            lines22o, _, e22o = run("t22o", lanes=1)
        finally:
            os.environ.pop("YTA_FETCH_MEMORY", None)
        ok(e22o is None and len([r for r in REC if r[0] == "search"]) == 6 and not os.path.exists(os.path.join(d22o, "searches.json"))
           and not any("remembered from an earlier search" in l for l in lines22o),
           "YTA_FETCH_MEMORY=0: every shot searches as before, no searches.json")

        f22 = fetch._Found(True, "boat")
        f22.put(("x", True), [{"id": "a", "title": "t", "duration": 9, "thumbnails": [1]}])
        a22 = fetch._Ahead([(0, ("x", True)), (1, ("y", True)), (2, ("x", True))], "test", f22)
        a22.forget(0, ("x", True))
        g22 = f22.get(("x", True))
        g22[0]["title"] = "changed"
        ok([k for k in a22.q] == [(1, ("y", True)), (2, ("x", True))] and f22.get(("x", True))[0] == {"id": "a", "title": "t", "duration": 9}
           and f22.get(("z", True)) is None,
           "the one-lane search-ahead forgets a search the memory answered; the memory hands out copies (a shot never changes it)")

        # ============================================================ 23. dead subjects
        print("23. a subject that keeps finding nothing: skipped after SUBJ_DEAD_N searches, a probe every SUBJ_PROBE_EVERY-th shot")
        zq = lambda i: [f"Zork 9 hull {i}", f"Zork 9 wake {i}", "boat harbour"]
        for ln in (1, None):
            tag = "one lane" if ln == 1 else "several lanes"
            L = env()
            cfg(hits=vids(6))
            slug23 = f"t23_{ln or 'n'}"
            plan(slug23, 14, gap=50.0, subject="Zork 9", queries=zq)
            lines23, _, e23 = run(slug23, lanes=ln)
            zs = [r for r in REC if r[0] == "search" and r[4].startswith("Zork")]
            once = [l for l in lines23 if l.startswith(f"[fetch] the last {fetch.SUBJ_DEAD_N} YouTube searches naming 'Zork 9' found no usable video")]
            skips = [l for l in lines23 if "skipped: YouTube searches naming 'Zork 9' found no usable video this run" in l]
            probes = [l for l in lines23 if "trying the subject once more" in l]
            reg23 = sources(slug23)
            if ln == 1:
                ok(e23 is None and len(zs) == fetch.SUBJ_DEAD_N + 2 and len(probes) == 2 and len(skips) == 18 and len(once) == 1
                   and all(v.get("platform") == "youtube" for v in reg23.values()),
                   f"{tag}: {len(zs)} 'Zork 9' searches (8, then a probe on shots 9 and 14), {len(skips)} skipped, said once; "
                   f"every shot still got its clip from 'boat harbour'")
                ok(not any(r[4].startswith("Zork 9") and r[4].endswith(" wake 8") for r in zs)
                   and any(r[4] == "Zork 9 hull 8" for r in zs),
                   f"{tag}: a probe tries one search of the subject (the shot's first), its other subject query stays skipped")
            else:
                ok(e23 is None and fetch.SUBJ_DEAD_N <= len(zs) <= fetch.SUBJ_DEAD_N + 2 + 4 and len(skips) >= 10 and len(once) == 1
                   and all(v.get("platform") == "youtube" for v in reg23.values()),
                   f"{tag}: {len(zs)} 'Zork 9' searches (the lanes share the count), {len(skips)} skipped, said once; every shot got a clip")

        L = env()
        nz = [0]

        def zhits(q):                                          # the first 8 'Zork 9' searches find nothing about it, later ones do
            if q.startswith("Zork"):
                with LK:
                    nz[0] += 1
                    if nz[0] > fetch.SUBJ_DEAD_N:
                        return vids(6, name="Zork 9 at sea")
            return vids(6)
        cfg(hits_fn=zhits)
        plan("t23b", 14, gap=50.0, subject="Zork 9", queries=zq)
        lines23b, _, e23b = run("t23b", lanes=1)
        reg23b = sources("t23b")
        back = [l for l in lines23b if "YouTube searches naming 'Zork 9' found something again" in l]
        pi = next(i for i, l in enumerate(lines23b) if "trying the subject once more" in l)
        ok(e23b is None and len(back) == 1 and reg23b["9"].get("query") == "Zork 9 hull 8"
           and not any("skipped: YouTube searches" in l for l in lines23b[pi:])
           and all(reg23b[str(k)].get("query", "").startswith("Zork 9 hull") for k in range(10, 15)),
           "a probe that finds the subject switches the rule off (said once); its clip keeps it off - later shots search it again")

        L = env()
        cfg(hits=vids(12))
        ov = []
        _ov = fetch.openverse_image
        fetch.openverse_image = lambda q, dest, *a, **k: ov.append(q) or None
        try:
            plan("t23p", 30, gap=50.0, photo_every=2, subject="Zork 9", queries=lambda i: [f"Zork 9 deck {i}", "boat harbour"])
            lines23p, _, e23p = run("t23p", lanes=1, timeout=180)
        finally:
            fetch.openverse_image = _ov
        once_p = [l for l in lines23p if f"photo searches (Openverse / web / Commons) naming 'Zork 9' found no photo" in l
                  and l.startswith("[fetch] the last")]
        ok(e23p is None and once_p and len(ov) < 30 and all(v.get("platform") == "youtube" for v in sources("t23p").values()),
           f"its subject photo searches too: {len(ov)} Openverse asks for 15 photo shots (30 before), said once; clips still found")

        f23 = fetch._Found(True, "Zork 9")
        for k in range(fetch.SUBJ_DEAD_N - 1):
            f23.note("commons", (f"Zork 9 a{k}", "commons"), False)
        f23.note("commons", ("Zork 9 a0", "commons"), False)       # the same search again: counted once
        before = f23.skip("commons", "1")
        f23.note("commons", ("Zork 9 last", "commons"), False)
        sk = [f23.skip("commons", str(k)) for k in range(2, 12)]
        ok(before == (False, "") and sk[0] == (True, "first") and [x[1] for x in sk].count("probe") == 2
           and f23.dead_now("commons", "zork 9 x") and not f23.dead_now("web", "zork 9 x") and not f23.dead_now("commons", "boat"),
           "Commons: a repeated search counts once; skipped after 8 different misses, said once, every 5th shot a probe; kinds apart")
        f23.ok("commons")
        f23.note("commons", ("Zork 9 more", "commons"), False)
        off = fetch._Found(False, "Zork 9")
        for k in range(20):
            off.note("youtube", (f"Zork {k}", "youtube"), False)
        ok(f23.skip("commons", "99") == (False, "") and off.skip("youtube", "1") == (False, "") and off.get(("x", True)) is None,
           "a picture from it switches the rule off for good; memory off = nothing remembered, nothing skipped")

        # ============================================================ 24. the reject memory
        print("24. the reject memory: a moment refused for a cut / a talking head / its picture is not downloaded again")
        A, B, C = "vidaaaaaaaa", "vidbbbbbbbb", "vidcccccccc"
        eng = lambda texts: any("engine" in t for t in texts)
        # A: a cut in every window (the clip check), B: a talking head in every window (the raw check), C: shows an engine room
        # only - 0.0004 for a harbour line; the rest are fine
        sfn = lambda vid, texts: (0.5 if eng(texts) else 0.0004) if vid == C else 0.5
        q24 = lambda i: ["boat engine room", "boat harbour"] if i in (4, 5) else ["boat harbour", "boat harbour drone"]
        for ln in (1, None):
            tag = "one lane" if ln == 1 else "several lanes"
            L = env()
            cfg(hits=vids(6), cut_vids={A}, refuse=lambda vid, start: ("face", 0.0) if vid == B else None, score_fn=sfn)
            REMB.clear(); VIOL.clear(); WIN.clear()
            slug24 = f"t24_{ln or 'n'}"
            plan(slug24, 6, gap=50.0, queries=q24)
            lines24, _, e24 = run(slug24, lanes=ln)
            reg24 = sources(slug24)
            dl24 = [r[4] for r in REC if r[0] == "dl"]
            per = {}                                            # (shots 1-5 are 51.5 s long, shot 6 52 s: other windows)
            for v, st, f in dl24:
                if f != "shot_6.mp4":
                    per[(v, st)] = per.get((v, st), 0) + 1
            # the memory skips the EXACT window (moment AND length: "the same bytes, the same checks, the same no"). A shot that
            # met 2 cuts asks for the shorter take (SHORT_TAKE): the same moment at another length is another window - downloaded
            # once more on purpose (one lane: shot 1 met A's cuts twice, so its B@25 s was the 75 % take, shot 2's the full one)
            win = {}
            for (v, st, d), f in WIN:
                if f != "shot_6.mp4" and v in (A, B):
                    win[(v, st, d)] = win.get((v, st, d), 0) + 1
            harb = {}                                           # C's downloads by a harbour shot, per moment
            for v, st, f in dl24:
                if v == C and f not in ("shot_5.mp4", "shot_6.mp4"):
                    harb[st] = harb.get(st, 0) + 1
            sk = lambda w: [l for l in lines24 if "skipped, no download: " + w in l]
            # (footage round 3, batch 14: a remembered cut counts as the refusal it remembers - _cut_next's next step and the shot's
            # cut count. Every shot meets A's two cuts - live or from the memory - and asks for the shorter take before B, as shot 1
            # did: B's full-length window at 209.5 s may never be asked - B's windows (3+, each once) are the shorter take's)
            ok(e24 is None and len(reg24) == 6 and all(v.get("platform") == "youtube" for v in reg24.values())
               and win and all(n == 1 for n in win.values()) and per.get((A, 209.5)) == 1
               and sum(1 for (v, _, _) in win if v == B) >= 3
               and (ln != 1 or sum(1 for v, st, f in dl24 if v == A) == 3),
               f"{tag}: every shot got a clip; each exact window (moment + length) of A (a cut) and B (a talking head) downloaded "
               f"ONCE" + (", A's sure cuts also skip the 52 s shot's windows over them " if ln == 1 else " ")
               + f"({sum(n for (v, _), n in per.items() if v == A)} / {sum(n for (v, _), n in per.items() if v == B)} downloads)")
            ok(sk("a cut / black flash was found in this exact window before -> trying another moment")
               and sk("a talking head was found in this exact window before -> trying another moment")
               # (several lanes: three lanes can reach C at the same instant - the claims steer each to its OWN window, so no
               # harbour shot asks for a refused one again and nothing is left to skip; the one-lane run always meets it)
               and (sk("picture already checked: does not show 'boat harbour' (match 0.000) -> trying another video") or ln != 1)
               and harb and max(harb.values()) == 1 and not VIOL,
               f"{tag}: said plainly ({len(sk(''))} skips); C's moments downloaded at most once by the harbour shots ({harb}); the claims "
               f"lock never held for the picture re-check {VIOL[:1]}")
            ok((reg24["5"].get("id") == C and reg24["6"].get("id") == C or ln != 1 and C in (reg24["5"].get("id"), reg24["6"].get("id")))
               and (any(not eng(t) for _, t in REMB) or ln != 1)    # (several lanes: see the harbour note above)
               and (ln != 1 or (any(f == "shot_5.mp4" and v == C and st in harb for v, st, f in dl24)
                                and any(v == C and eng(t) for v, t in REMB))),
               f"{tag}: a different wanted picture is re-scored, not blindly skipped: the engine-room shots downloaded C "
               + ("at the very moment the harbour shots refused, and used it" if ln == 1 else "and used it"))
        rej24 = [json.loads(x) for x in open(os.path.join(TMP, "projects", "t24_1", "rejected.jsonl"), encoding="utf-8")]
        ok(any(r["reason"].endswith("(remembered, not downloaded again)") for r in rej24),
           "rejected.jsonl names the remembered refusals")

        L = env()                                               # the weak fallback: a moment that could still become it is downloaded
        cfg(hits=vids(2), score={A: 0.005})
        plan("t24w", 3, gap=50.0)
        lines24w, _, e24w = run("t24w", lanes=1)
        ok(e24w is None and sum(1 for r in REC if r[0] == "dl" and r[4][:2] == (A, 209.5)) == 2
           and not any("picture already checked" in l for l in lines24w)
           and all(v.get("id") == B for v in sources("t24w").values()),
           "a moment scoring 0.005 (a possible weak fallback, above the shot's best refused one) is downloaded again by the next shot")
        cfg(hits=vids(1), score={A: 0.005})
        plan("t24w1", 1)
        _, _, e24w1 = run("t24w1", lanes=1)
        ok(e24w1 is None and sources("t24w1")["1"].get("weak_match"), "...and the only clip, weak, is still used as the closest clip")

        os.environ["YTA_FETCH_MEMORY"] = "0"                    # memory off: every moment downloaded as before
        try:
            L = env()
            cfg(hits=vids(6), cut_vids={A}, refuse=lambda vid, start: ("face", 0.0) if vid == B else None, score_fn=sfn)
            plan("t24o", 6, gap=50.0, queries=q24)
            lines24o, _, e24o = run("t24o", lanes=1)
        finally:
            os.environ.pop("YTA_FETCH_MEMORY", None)
        ok(e24o is None and sum(1 for r in REC if r[0] == "dl" and r[4][:2] == (A, 209.5)) > 1
           and not any("skipped, no download" in l for l in lines24o),
           "YTA_FETCH_MEMORY=0: the same moments downloaded again, as before")

        cl24 = fetch.Claims({}, {})                             # the rules on their own
        cl24.seen_add("v", fetch._seen_rec(100.0, 10.0, None, [104.0, 112.0]))
        CFG["score_fn"] = lambda vid, texts: {"E1": 0.0, "E2": 0.005}.get(vid, 0.5) if not eng(texts) else 0.5
        cl24.seen_add("w", fetch._seen_rec(200.0, 10.0, "picture", [], ("emb", "E1")))
        cl24.seen_add("w", fetch._seen_rec(300.0, 10.0, "picture", [], ("emb", "E2")))
        cl24.seen_add("w", fetch._seen_rec(400.0, 10.0, "cut"))
        sk24 = lambda *a: fetch._seen_skip(cl24, *a)
        ok((sk24("v", 101.0, 10.0, ["harbour"], -1.0) or ("",))[0] == "moment" and sk24("v", 90.0, 10.0, ["harbour"], -1.0) is None
           and sk24("v", 93.0, 10.0, ["harbour"], -1.0) is None,
           "an overlapping window with sure cuts at 104 s and 112 s leaving no clean 10 s is skipped; one with the cuts outside, or "
           "with a clean 10 s before them, is downloaded")
        ok((sk24("w", 200.0, 10.0, ["harbour"], -1.0) or ("",))[0] == "video" and sk24("w", 200.0, 10.0, ["engine room"], -1.0) is None
           and sk24("w", 200.0, 11.0, ["harbour"], -1.0) is None and sk24("w", 200.4, 10.0, ["harbour"], -1.0) is None,
           "a picture miss: skipped for the same words, re-scored and downloaded for other words; only the exact window counts")
        ok(sk24("w", 300.0, 10.0, ["harbour"], -1.0) is None and sk24("w", 300.0, 10.0, ["harbour"], 0.001) is None
           and (sk24("w", 300.0, 10.0, ["harbour"], 0.006) or ("",))[0] == "video",
           "re-scoring 0.005: downloaded while it could be the weak fallback (best refused so far -1 / 0.001), skipped below 0.006")
        ok((sk24("w", 400.0, 10.0, ["engine room"], -1.0) or ("",))[0] == "moment" and sk24("w", 400.0, 12.0, ["x"], -1.0) is None
           and fetch._seen_skip(fetch.Claims({}, {}), "w", 400.0, 10.0, ["x"], -1.0) is None,
           "a cut verdict holds for any words, the exact window only; an empty memory skips nothing")
        os.environ["YTA_FETCH_MEMORY"] = "0"
        try:
            off24 = fetch.Claims({}, {})
        finally:
            os.environ.pop("YTA_FETCH_MEMORY", None)
        off24.seen_add("w", fetch._seen_rec(400.0, 10.0, "cut"))
        ok(not off24.seen and fetch._seen_skip(off24, "w", 400.0, 10.0, ["x"], -1.0) is None, "memory off: nothing kept, nothing skipped")
        cl25 = fetch.Claims({}, {})
        for k in range(fetch.SEEN_MAX + 5):
            cl25.seen_add("v", fetch._seen_rec(float(k), 10.0, "cut"))
        ok(len(cl25.seen_get("v")) == fetch.SEEN_MAX and cl25.seen_get("v")[0]["start"] == 5.0,
           f"at most SEEN_MAX ({fetch.SEEN_MAX}) moments per video, the newest kept")

        # ------------------------------------------------------------ 24b. footage round 3, gap 20: the memory outlives the run
        print("24b. the reject memory across runs (gap 20): a shorter take inside a refused window, rejected.jsonl read back by "
              "a redo, a montage for the whole video on its shot")
        CFG["score_fn"] = lambda vid, texts: {"E1": 0.0, "E2": 0.005}.get(vid, 0.5) if not eng(texts) else 0.5
        cl20 = fetch.Claims({}, {})
        sk20 = lambda *a: fetch._seen_skip(cl20, *a)
        H20 = ["harbour"]

        def cut20():                                            # one cut at 6 s of a 13 s window (a 10 s take): runs 6 / 7 s
            pat = fetch._cut_pattern([6.0], 13.0)
            cl20.seen_add("c", fetch._seen_rec(100.0, 10.0, "cut", [], long=pat["longest"], have=pat["have"]))
            cl20.seen_add("c8", fetch._seen_rec(100.0, 10.0, "cut", [], long=8.0, have=13.0))
            how, s_, _ = fetch._cut_next(pat, 1, 100.0, 10.0, 600.0, True)   # (the retry right after its cut, the shorter take)
            return ((sk20("c", 100.0, 7.5, H20, -1.0) or ("",))[0] == "moment" and "longest clean run 7.0 s" in sk20("c", 100.0, 7.5, H20, -1.0)[1]
                    and (sk20("c", 102.0, 7.5, H20, -1.0) or ("",))[0] == "moment"
                    and sk20("c", 103.0, 7.5, H20, -1.0) is None              # (its window reaches 113.5 s, past the old 113 s)
                    and how == "moment" and s_ is not None and sk20("c", s_, 7.5, H20, -1.0) is None
                    and sk20("c8", 100.0, 7.5, H20, -1.0) is None)              # (a clean 8 s run there holds a 7.5 s take)
        chk("a shorter take (7.5 s) INSIDE a window refused for a cut whose longest clean run (7 s) is shorter is skipped; one "
            "reaching past it, _cut_next's own retry right after the cut, or an old run long enough for it: downloaded", cut20)

        def face_pic20():
            cl20.seen_add("f", fetch._seen_rec(200.0, 10.0, "face"))
            cl20.seen_add("p", fetch._seen_rec(300.0, 10.0, "picture", [], ("emb", "E1")))
            cl20.seen_add("q", fetch._seen_rec(300.0, 10.0, "picture", [], ("emb", "E2")))
            p = sk20("p", 302.0, 7.5, H20, -1.0) or ("", "")
            return (sk20("f", 200.0, 7.5, H20, -1.0) is None and (sk20("f", 200.0, 10.0, H20, -1.0) or ("",))[0] == "moment"
                    and p[0] == "video" and "a shorter take inside its window at 300s" in p[1]
                    and sk20("p", 310.5, 7.5, H20, -1.0) is None and sk20("p", 302.0, 7.5, ["engine room"], -1.0) is None
                    and sk20("q", 302.0, 7.5, H20, -1.0) is None and (sk20("q", 302.0, 7.5, H20, 0.006) or ("",))[0] == "video")
        chk("a shorter take STARTING inside a picture miss is re-scored for its words (skipped: does not show them; downloaded: "
            "they show / it could be the weak fallback / it starts past the window); a talking head counts for its exact window "
            "only", face_pic20)

        # rejected.jsonl read back: the cut / face / picture windows of an earlier run; never a remembered skip, a row of another
        # version, a subject film's row or a picture without its embeddings
        EK = "e_" + "0" * 40 + ".json"
        el0 = getattr(G, "emb_load", None)                      # (an older gate.py has none: the check fails, never crashes)

        def persisted():
            G.emb_load = lambda k: ("emb", "E1") if k == EK else None
            os.makedirs(os.path.join(TMP, "projects", "t20p"), exist_ok=True)
            Av, Bv, Cv = "vidaaaaaaaa", "vidbbbbbbbb", "vidcccccccc"
            # (A's row: no sure cut - the 'inside' rule alone judges a shorter take - and a scan of 10 s, shorter than the 13 s
            # window: a lost "have" would fall back to 13 s and skip the 7.5 s take too - the code review of gap 20)
            rows = [(f"{Av}@100", "source cut / black flash inside",
                     fetch._seen_row(fetch._seen_rec(100.0, 10.0, "cut", [], long=4.0, have=10.0))),
                    (f"{Bv}@200", "talking head", fetch._seen_row(fetch._seen_rec(200.0, 10.0, "face"))),
                    (f"{Cv}@300", "picture does not show 'harbour' (match 0.000)",
                     fetch._seen_row(fetch._seen_rec(300.0, 10.0, "picture", [], ("emb", "E1"), ek=EK))),
                    (f"{Cv}@350", "picture does not show 'harbour' (match 0.000)",          # (no cache entry: nothing to re-score)
                     fetch._seen_row(fetch._seen_rec(350.0, 10.0, "picture", [], ("emb", "E1")))),
                    (f"{Av}@400", "a cut / black flash was found in this exact window before (remembered, not downloaded again)", {}),
                    (f"{Av}@500", "source cut / black flash inside",
                     {"window": dict(fetch._seen_row(fetch._seen_rec(500.0, 10.0, "cut"))["window"], ver="0/an older check")}),
                    (f"{Bv}@600 (subject film 'x')", "talking head", {})]
            for src, why, extra in rows:
                G.log("t20p", "3", src, why, **extra)
            root = os.path.join("projects", "t20p")
            cl = fetch.Claims({}, {}, root=root)
            got = {v: [(r["start"], r["dur"], r["verdict"], bool(r.get("old"))) for r in cl.seen_get(v)] for v in (Av, Bv, Cv)}
            os.environ["YTA_FETCH_MEMORY"] = "0"
            try:
                off = fetch.Claims({}, {}, root=root)
            finally:
                os.environ.pop("YTA_FETCH_MEMORY", None)
            c = fetch._seen_skip(cl, Av, 100.0, 10.0, H20, -1.0) or ("", "")
            p = fetch._seen_skip(cl, Cv, 300.0, 10.0, H20, -1.0) or ("", "")
            print(f"       read back: {got}")
            return (got == {Av: [(100.0, 10.0, "cut", True)], Bv: [(200.0, 10.0, "face", True)], Cv: [(300.0, 10.0, "picture", True)]}
                    and c[0] == "moment" and c[1].endswith("(an earlier run)")
                    and (fetch._seen_skip(cl, Av, 100.0, 7.0, H20, -1.0) or ("", ""))[1].startswith(
                        "inside a window refused for a cut")                  # (inside it: long 4 s, read back with its have)
                    and fetch._seen_skip(cl, Av, 100.0, 7.5, H20, -1.0) is None          # (reaches past its 10 s scan)
                    and (fetch._seen_skip(cl, Bv, 200.0, 10.0, H20, -1.0) or ("",))[0] == "moment"
                    and p[0] == "video" and p[1].endswith("(an earlier run)")
                    and not off.seen and fetch._seen_skip(off, Av, 100.0, 10.0, H20, -1.0) is None)
        try:
            chk("rejected.jsonl read back by a new run's claims: exactly the cut / talking-head / picture windows (said '(an earlier "
                "run)'; the picture re-scored from its gate cache entry; a cut window's longest run and scan length read back: a "
                "shorter take inside its scan skipped, one reaching past it downloaded) - never a remembered skip, another "
                "version's row, a subject film's row or a picture miss with no cache entry; YTA_FETCH_MEMORY=0 reads nothing",
                persisted)

            def torn():                                         # (the code review of gap 20: two processes appending at once / a
                Au, Bu = "vidaaaaaaaa", "vidbbbbbbbb"          # full disk cut a title's multi-byte letter - one undecodable byte
                d = os.path.join(TMP, "projects", "t20u")      # crashed every later fetch of the project in Claims())
                os.makedirs(d, exist_ok=True)
                G.log("t20u", "3", f"{Au}@100", "source cut / black flash inside",
                      **fetch._seen_row(fetch._seen_rec(100.0, 10.0, "cut", [], long=4.0, have=13.0)))
                with open(os.path.join(d, "rejected.jsonl"), "ab") as f:   # (a row cut after the first byte of a 2-byte
                    f.write(b'{"shot": "2", "source": "vidxxxxxxxx@5", "reason": "Ba\xc3\n')   # letter, then the next writer's row)
                G.log("t20u", "3", f"{Bu}@200", "talking head", **fetch._seen_row(fetch._seen_rec(200.0, 10.0, "face")))
                with open(os.path.join(d, "rejected.jsonl"), "ab") as f:   # (and a last row cut short mid-letter)
                    f.write(b'{"shot": "2", "source": "vidyyyyyyyy@9", "reason": "Caf\xc3')
                root = os.path.join("projects", "t20u")
                sl0 = fetch._seen_load
                try:
                    cl, back = fetch.Claims({}, {}, root=root), set(fetch._seen_load(root))
                    fetch._seen_load = lambda r: 1 / 0          # (any other error: the memory is only a speed-up)
                    cz = fetch.Claims({}, {}, root=root)
                finally:
                    fetch._seen_load = sl0
                    shutil.rmtree(d, ignore_errors=True)        # (check 20 reads every rejected.jsonl as plain UTF-8)
                return sorted(cl.seen) == [Au, Bu] and back == {Au, Bu} and cz.seen == {}
            chk("rejected.jsonl with a torn multi-byte letter (an undecodable byte mid-file, a row cut short at the end): its good "
                "rows are read, the broken ones skipped - never an error that stops the fetch (any error reading it: no memory, "
                "the fetch goes on)", torn)
        finally:
            if el0 is None:
                G.__dict__.pop("emb_load", None)
            else:
                G.emb_load = el0

        # end to end: a redo never downloads a window the first fetch refused (the handoff's bar - 12 of the QA redos' 159
        # downloads were such windows): A cut everywhere (its scan: one cut, clean runs of 40 / 2 s), B a talking head everywhere
        Av, Bv = "vidaaaaaaaa", "vidbbbbbbbb"
        L = env()
        cfg(hits=vids(6), refuse=lambda vid, start: ("face", 0.0) if vid == Bv else ("cut", 0.0, {"events": 1, "longest": 2.0,
                                                                                                     "after": 40.0, "have": 54.5})
            if vid == Av else None)
        WIN.clear()
        plan("t20r", 3, gap=50.0)
        _, _, e20a = run("t20r", lanes=1)
        first20 = {w for w, _ in WIN if w[0] in (Av, Bv)}
        WIN.clear()
        lines20, _, e20b = run("t20r", redo=[1, 2], lanes=1)
        again20 = {w for w, _ in WIN if w[0] in (Av, Bv)}
        chk(f"a redo of shots 1-2 downloads no window of A (cut) / B (talking head) the first fetch refused ({len(first20)} refused "
            f"then; {len(again20)} new ones now, {len(first20 & again20)} twice) - its lines say '(an earlier run)'",
            lambda: e20a is None and e20b is None and first20 and not (first20 & again20)
            and any("(an earlier run)" in l and "skipped, no download" in l for l in lines20)
            and all(v.get("platform") == "youtube" for v in sources("t20r").values()))

        # a montage verdict holds for the whole video on its shot - in a later run too; another shot still tries the video
        L = env()
        cfg(hits=vids(4), refuse=lambda vid, start: ("cut", 0.0, {"events": 3, "longest": 1.0, "after": 12.0, "have": 54.5})
            if vid == Av else None)
        plan("t20m", 3, gap=50.0)
        _, _, e20m = run("t20m", lanes=1)
        a1 = [r[4] for r in REC if r[0] == "dl" and r[4][0] == Av]
        lines20m, _, e20n = run("t20m", redo=[1], lanes=1)
        a2 = [r[4] for r in REC if r[0] == "dl" and r[4][0] == Av]
        # (footage round 3, batch 14: shot 2 - the same length, so the same exact window - leaves the video at its remembered
        # montage window, as its live refusal would (_cut_next); shot 3's other length is another window: it still tries it)
        chk(f"a montage (3 cuts, longest clean run 1 s) seen by shot 1: a redo of shot 1 downloads no window of it (one line says "
            f"'a montage for this shot ... an earlier run') - another shot of the first run still tried it ({a1} / redo {a2})",
            lambda: e20m is None and e20n is None and sum(1 for x in a1 if x[2] == "shot_1.mp4") == 1
            and any(x[2] in ("shot_2.mp4", "shot_3.mp4") for x in a1) and not a2
            and any(Av in l and "a montage for this shot" in l and "an earlier run" in l for l in lines20m)
            and sources("t20m")["1"].get("platform") == "youtube")

        # a montage verdict is judged again for the shot's take NOW (the code review of gap 20: studio.retime / a re-plan in the
        # same folder keeps the shot ids and changes their lengths). Rows of an earlier run on shot 1: B's scan (longest clean run
        # 20 s) is still a montage for its 51.5 s take; A's (40 s, judged when shot 1 was 70 s long) no longer is - A is tried
        L = env()
        V20 = {h["id"]: h for h in vids(3)}
        Cv = "vidcccccccc"
        cfg(hits=[V20[Bv], V20[Av], V20[Cv]])
        plan("t20x", 1, gap=50.0)
        for v, d, lg in ((Bv, 51.5, 20.0), (Av, 71.5, 40.0)):
            G.log("t20x", "1", f"{v}@650", "source cut / black flash inside",
                  **fetch._seen_row(fetch._seen_rec(650.0, d, "cut", [], long=lg, have=d + fetch.EXTRA, mont="1")))
        lines20x, _, e20x = run("t20x", lanes=1)
        mo20 = lambda v: [l for l in lines20x if v in l and "a montage for this shot" in l]
        chk("a montage verdict of an earlier run is judged again for the shot's take now: B (longest clean run 20 s of a 51.5 s "
            "take) stays left; A (40 s, a montage when shot 1 was 70 s long) is downloaded and used",
            lambda: e20x is None and mo20(Bv) and not mo20(Av) and sources("t20x")["1"].get("id") == Av
            and not any(r[4][0] == Bv for r in REC if r[0] == "dl"))

        # ------------------------------------------------------------ 24c. footage round 3, C gap 4: the picture inside the bars
        print("24c. a picture on screen already, inside another video's black bars (C gap 4): a PHOTO on screen refuses such a "
              "clip before its commit; a used clip's inside refuses a later photo of it (its sources.json 'pics' for a redo); two "
              "clips' insides are never compared with each other")
        A4, B4, C4, D4, H4 = "vidaaaaaaaa", "vidbbbbbbbb", "vidcccccccc", "viddddddddd", 0x0123456789ABCDEF
        V4 = {h["id"]: h for h in vids(4)}
        import numpy as np
        from PIL import Image as Im4
        PH4 = {}                                                # a query's last word -> (url, file, title): two real photos
        for k, seed in (("pic1", 41), ("pic2", 42)):
            f4 = os.path.join(TMP, f"photo_{k}.jpg")
            Im4.fromarray(np.kron(np.random.default_rng(seed).integers(0, 256, (8, 9)), np.ones((90, 100))).astype("uint8")
                          ).convert("RGB").save(f4, quality=92)
            PH4[k] = (f"https://photos/{k}", f4, f"photo {k}")
        HP, HQ = fetch.pic_hash(PH4["pic1"][1]), fetch.pic_hash(PH4["pic2"][1])
        ok(HP is not None and HQ is not None and not fetch.same_pic(HP, HQ),
           f"24c's two photos are two pictures ({bin(HP ^ HQ).count('1')} bits apart)")
        HIT4 = {"one": [A4, B4], "two": [C4, B4], "solo": [A4], "pair": [A4, D4]}
        hits4 = lambda q: [V4[v] for v in next((vs for e, vs in HIT4.items() if q.endswith(e)), [B4])]
        PICS4 = {}                                              # video -> its inside's dHashes (fetch.clip_pics)

        def ov4(q, dest, min_w=900, exclude=None, subject=None, line="", **k):
            held("a photo search")
            for end, (u, f, t) in PH4.items():
                if q.endswith(end) and not (exclude and u in exclude):
                    shutil.copy(f, dest)
                    return {"title": t, "url": u, "license": "CC BY", "author": "someone"}
            return None

        def plan4(slug, kinds, qs):
            d = plan(slug, len(kinds), gap=50.0, queries=lambda i: qs[i])
            with open(os.path.join(d, "plan.json"), encoding="utf-8") as f:
                pl = json.load(f)
            for s, k in zip(pl["shots"], kinds):
                s["kind"] = k
            with open(os.path.join(d, "plan.json"), "w", encoding="utf-8") as f:
                json.dump(pl, f)
        cp0, ov0 = getattr(fetch, "clip_pics", None), fetch.openverse_image
        fetch.clip_pics = lambda p: list(PICS4.get(last_dl(p)[0], []))
        fetch.openverse_image = ov4
        same4 = lambda ls: [l for l in ls if "the same picture is on screen already (inside this video's black bars)" in l]
        try:
            # a photo on screen (shot 1), C shows it inside its bars (2 bits off): refused at each try, also by a redo
            L = env()
            PICS4.clear(); PICS4[C4] = [HP ^ 0b11]
            cfg(hits_fn=hits4)
            plan4("t4p", ("image", "video"), (["boat harbour pic1"], ["boat harbour two"]))
            lines4, _, e4 = run("t4p", lanes=1)
            reg4 = sources("t4p")
            c4 = [r[4] for r in REC if r[0] == "dl" and r[4][0] == C4]
            chk(f"shot 1 shows a photo; shot 2 refuses C, that picture inside its bars, at each try ({len(same4(lines4))} lines, "
                f"{len(c4)} downloads) and takes B",
                lambda: e4 is None and reg4["1"].get("url") == PH4["pic1"][0] and reg4["2"].get("id") == B4
                and "pics" not in reg4["2"] and len(same4(lines4)) == len(c4) >= 1)
            lines4r, _, e4r = run("t4p", redo=[2], lanes=1)
            reg4r = sources("t4p")
            chk("a redo of shot 2 (a new run: its claims seeded from sources.json) refuses C again - never the picture shot 1 shows",
                lambda: e4r is None and same4(lines4r) and reg4r["2"].get("id") != C4 and reg4r["1"].get("url") == PH4["pic1"][0])

            # two clips: their insides are never compared (moving film inside bars - dark underwater scenes - fell within 4 bits)
            L = env()
            PICS4.clear(); PICS4.update({A4: [H4], C4: [H4 ^ 0b111]})
            cfg(hits_fn=hits4)
            plan("t4c", 2, gap=50.0, queries=lambda i: ["boat harbour " + ("one", "two")[i]])
            lines4c, _, e4c = run("t4c", lanes=1)
            reg4c = sources("t4c")
            chk("two clips whose insides are 3 bits apart are both used (a clip's inside is compared with the photos on screen only); "
                "each entry keeps its inside ('pics')",
                lambda: e4c is None and reg4c["1"].get("id") == A4 and reg4c["1"].get("pics") == [f"{H4:016x}"]
                and reg4c["2"].get("id") == C4 and reg4c["2"].get("pics") == [f"{H4 ^ 0b111:016x}"] and not same4(lines4c))

            # a used clip's inside refuses a later photo of that picture - a clip taken at its try, and the closest (weak) clip
            for weak in (False, True):
                L = env()
                PICS4.clear(); PICS4[A4] = [HP ^ 0b1]
                cfg(hits_fn=hits4, score={A4: 0.005} if weak else {})
                sl4 = "t4w" if weak else "t4a"
                plan4(sl4, ("video", "image"), (["boat harbour solo"], ["boat harbour pic1", "boat harbour pic2"]))
                lines4a, _, e4a = run(sl4, lanes=1)
                reg4a = sources(sl4)
                chk(f"{'the closest (weak) clip' if weak else 'a clip'} A with a picture inside its bars is used on shot 1 ('pics' "
                    f"kept); shot 2's photo of that picture is refused ('photo pic1' is taken already), its next photo taken",
                    lambda: e4a is None and reg4a["1"].get("id") == A4 and bool(reg4a["1"].get("weak_match")) == weak
                    and reg4a["1"].get("pics") == [f"{HP ^ 1:016x}"] and reg4a["2"].get("url") == PH4["pic2"][0]
                    and any("'photo pic1' is taken already" in l for l in lines4a))
            lines4ar, _, e4ar = run("t4a", redo=[2], lanes=1)
            chk("a redo of that photo shot (its claims seeded from shot 1's 'pics') refuses the photo of A's inside again",
                lambda: e4ar is None and any("'photo pic1' is taken already" in l for l in lines4ar)
                and sources("t4a")["2"].get("url") != PH4["pic1"][0])

            # the closest clip is checked again before it is used: another lane put a photo of its inside on screen meanwhile
            L = env()
            PICS4.clear(); PICS4[A4] = [HP ^ 0b1]
            mw4 = []

            def meanwhile(vid, start):                          # (D's download: another lane claims that photo now)
                if vid == D4 and not mw4:
                    mw4.append(CLAIMS[-1].photo(PH4["pic1"][0], PH4["pic1"][1]))
                return None
            cfg(hits_fn=hits4, score={A4: 0.005, D4: 0.003}, refuse=meanwhile)
            plan("t4m", 1, gap=50.0, queries=lambda i: ["boat harbour pair"])
            lines4m, _, e4m = run("t4m", lanes=1)
            chk("the closest clip A (weak, a picture inside its bars) is not used once a photo of that picture went on screen "
                "after its try - said so",
                lambda: e4m is None and mw4 == [True] and sources("t4m")["1"].get("id") != A4
                and any("shows a picture another shot took meanwhile (inside its black bars) - not used" in l for l in lines4m))
        finally:
            fetch.openverse_image = ov0
            if cp0 is None:
                del fetch.clip_pics
            else:
                fetch.clip_pics = cp0
    finally:
        fetch.RUN_MEMORY = False

    # ================================================================ 25. a redo never loses a shot's old clip
    # (owner, 2026-10-31: a redo that found nothing turned the flagged shot into a card - Nordhavn went from 77 to 100 cards)
    print("25. a redo never loses a shot's old clip (one lane and several)")
    OLD = b"OLDCLIP-" * 800                                      # the old clip's own bytes (the fake download writes zeros)

    @contextlib.contextmanager
    def held_open(path):
        """another program (a player, the preview pane) has path open: Windows then refuses to replace, rename or delete it. Held
        open for real AND that refusal made by hand (as 14 and R6 do for sources.json): on a Mac or Linux an open file blocks none
        of it, so holding it alone tested nothing there - the old clip was simply put back (bug mw6auskb, 2026-11-07)"""
        mine, real = os.path.normcase(os.path.abspath(path)), {k: getattr(os, k) for k in ("replace", "rename", "remove", "unlink")}

        def refused(k):
            def call(*a, **kw):
                if any(isinstance(p, (str, os.PathLike)) and os.path.normcase(os.path.abspath(p)) == mine for p in a[:2]):
                    raise PermissionError(13, "The process cannot access the file because it is being used by another process (test)")
                return real[k](*a, **kw)
            return call
        with open(path, "rb"):
            for k in real:
                setattr(os, k, refused(k))
            try:
                yield
            finally:
                for k, f in real.items():
                    setattr(os, k, f)

    def media(slug, name):
        return os.path.join(TMP, "projects", slug, "media", name)

    def prevs(slug):
        return glob.glob(media(slug, "shot_*.prev*"))

    def first(slug, ln):
        """3 shots fetched, then shot 2's file made recognisable -> its sources.json entry"""
        L = env()
        cfg(hits=vids(6))
        plan(slug, 3, gap=50.0)
        _, _, e = run(slug, lanes=ln)
        open(media(slug, "shot_2.mp4"), "wb").write(OLD)
        return e, sources(slug)["2"]

    def mark(slug, sid, **k):
        p = os.path.join(TMP, "projects", slug, "plan.json")
        pl = json.load(open(p, encoding="utf-8"))
        for s in pl["shots"]:
            if s["id"] == sid:
                s.update(k)
        json.dump(pl, open(p, "w", encoding="utf-8"))
    for ln, tag in ((1, "one lane"), (None, "several lanes")):
        sl = f"t25{'a' if ln else 'b'}"
        e0, old = first(sl, ln)
        others = [v for v in vids(6) if v["id"] != old["id"]]
        cfg(hits=[v for v in vids(6) if v["id"] == old["id"]])  # (its own video only: avoided - YouTube has nothing else)
        lines25, _, e = run(sl, redo=[2], lanes=ln)
        new = sources(sl)["2"]
        ok(e0 is None and e is None and new.get("id") == old["id"] and new.get("kept") and new["file"] == "media/shot_2.mp4"
           and open(media(sl, "shot_2.mp4"), "rb").read() == OLD and not prevs(sl),
           f"{tag}: nothing better found -> the shot KEEPS its old clip (same video, its own bytes, stamped 'kept'), no copy left")
        ok(any("shot 2" in l and "nothing better found -> keeps its old clip" in l for l in lines25)
           and any(l.startswith("[fetch] nothing better found for shot(s) 2:") for l in lines25)
           and not any("NOTHING FOUND" in l for l in lines25) and not any(r[0] == "dl" for r in REC),
           f"{tag}: said on the shot's line and in the summary; never a card, no download (its old video is avoided)")
        ok(not any("library clip" in l for l in lines25), f"{tag}: a soft miss: generic library stock never replaces its old clip")
        cfg(hits=others, head=lambda p: True)                    # every download refused AFTER it wrote media/shot_2.mp4
        lines25, _, e = run(sl, redo=[2], lanes=ln)
        new = sources(sl)["2"]
        ok(e is None and any(r[0] == "dl" and r[4][2] == "shot_2.mp4" for r in REC) and new.get("id") == old["id"] and new.get("kept")
           and open(media(sl, "shot_2.mp4"), "rb").read() == OLD and not prevs(sl),
           f"{tag}: downloads refused (talking heads) overwrote then deleted media/shot_2.mp4 - the old clip is back, byte for byte")
        cfg(hits=[v for v in vids(6) if v["id"] == old["id"]])
        mark(sl, 2, miss="hard")                                 # a hard miss (a talking head, a logo ...): a clean library clip may replace it
        lines25, _, e = run(sl, redo=[2], lanes=ln)
        new = sources(sl)["2"]
        ok(e is None and new.get("platform") == "library" and "kept" not in new and not prevs(sl),
           f"{tag}: a HARD miss with nothing on YouTube takes the library clip ({new.get('title')}); the copy goes")
        mark(sl, 2, miss="soft")
        reg = sources(sl)
        reg["2"] = old                                           # the old clip back in place (as the soft runs left it)
        json.dump(reg, open(os.path.join(TMP, "projects", sl, "sources.json"), "w", encoding="utf-8"))
        open(media(sl, "shot_2.mp4"), "wb").write(OLD)
        cfg(hits=others, score={v["id"]: 0.005 for v in others})  # weak clips only (0.005 < MIN_MATCH): the old one matched 0.5
        lines25, _, e = run(sl, redo=[2], lanes=ln)
        new = sources(sl)["2"]
        ok(e is None and new.get("id") == old["id"] and new.get("kept") and any("is no better than the old one" in l for l in lines25),
           f"{tag}: a soft miss: a weak clip no better than the old one never replaces it")
        mark(sl, 2, miss="hard")
        lines25, _, e = run(sl, redo=[2], lanes=ln)
        new = sources(sl)["2"]
        ok(e is None and new.get("id") != old["id"] and new.get("weak_match") and not prevs(sl),
           f"{tag}: a hard miss takes the closest clip (match 0.005) as before")
        mark(sl, 2, miss="soft")
        reg = sources(sl); reg["2"] = old
        json.dump(reg, open(os.path.join(TMP, "projects", sl, "sources.json"), "w", encoding="utf-8"))
        open(media(sl, "shot_2.mp4"), "wb").write(OLD)
        cfg(hits=others)
        lines25, _, e = run(sl, redo=[2], lanes=ln)
        new = sources(sl)["2"]
        cl_ = CLAIMS[-1]
        ok(e is None and new.get("id") not in (None, old["id"]) and "kept" not in new and not prevs(sl)
           and (old["from"], old["to"]) not in cl_.used.get(old["id"], []) and 50.0 not in cl_.at.get(old["id"], [])
           and any(w == (new["from"], new["to"]) for w in cl_.used.get(new["id"], [])),
           f"{tag}: a better clip wins ({old['id']} -> {new.get('id')}): the copy goes, the old clip's window and second are free again")
    # a redo stopped half-way (killed / Cancel): its copy waits beside the shot; the next run puts the old clip back first
    sl = "t25c"
    e0, old = first(sl, None)
    shutil.copy(media(sl, "shot_2.mp4"), media(sl, "shot_2.prev.mp4"))
    json.dump({"entry": old, "copy": "shot_2.prev.mp4"}, open(media(sl, "shot_2.prev.json"), "w", encoding="utf-8"))
    os.remove(media(sl, "shot_2.mp4"))                           # (its last try was refused: deleted)
    lines25, _, e = run(sl)
    ok(e is None and open(media(sl, "shot_2.mp4"), "rb").read() == OLD and sources(sl)["2"] == old and not prevs(sl)
       and not any(r[0] == "dl" for r in REC) and any("its old clip is back in place" in l for l in lines25),
       "a redo killed mid-shot: the next run puts the old clip back before anything else (nothing downloaded again, no copy left)")
    shutil.copy(media(sl, "shot_2.mp4"), media(sl, "shot_2.prev.mp4"))
    json.dump({"entry": dict(old, id="vidSOMEOTHER"), "copy": "shot_2.prev.mp4"}, open(media(sl, "shot_2.prev.json"), "w", encoding="utf-8"))
    open(media(sl, "shot_2.mp4"), "wb").write(b"NEWCLIP-" * 50)  # the shot DID finish with a new clip before the stop
    lines25, _, e = run(sl)
    ok(e is None and open(media(sl, "shot_2.mp4"), "rb").read() == b"NEWCLIP-" * 50 and not prevs(sl),
       "...but a shot that had finished (sources.json holds its new clip) keeps it - the stale copy just goes")
    open(media(sl, "shot_9.prev.mp4"), "wb").write(b"x")         # a copy without its entry (killed mid-copy): removed
    run(sl)
    ok(not prevs(sl), "a copy without its entry file (killed mid-copy) is removed")
    sl = "t25d"                                                  # an error stops the run: the copy is put back at once
    e0, old = first(sl, 1)
    cfg(hits=[v for v in vids(6) if v["id"] != old["id"]], probe_err=lambda p: p.endswith("shot_2.mp4"))
    _, _, e = run(sl, redo=[2], lanes=1)
    ok(e is not None and open(media(sl, "shot_2.mp4"), "rb").read() == OLD and sources(sl)["2"] == old and not prevs(sl),
       f"a redo that stops with an error ({type(e).__name__}): the old clip is back at once, sources.json untouched")
    cx_ = fetch.Claims({"7": {"platform": "youtube", "id": "v7", "from": 10.0, "to": 16.0}}, {"7": 70.0})
    cx_.forget("v7", (10.0, 16.0), 70.0); cx_.forget("v7", (10.0, 16.0), 70.0)
    ok(cx_.used["v7"] == [] and cx_.at["v7"] == [], "Claims.forget frees one window + one timeline second (twice: no error)")

    # ---- review-3 fixes (2026-10-31)
    # an old clip no try touched, held open by another program (a player, the preview pane): nothing to swap - no 5-s retry, no crash
    sl = "t25e"
    e0, old = first(sl, 1)
    cfg(hits=[v for v in vids(6) if v["id"] == old["id"]])     # (its own video only: avoided - nothing is downloaded)
    with held_open(media(sl, "shot_2.mp4")):
        t0 = time.time()
        lines25, _, e = run(sl, redo=[2, 3], lanes=1)
        took = time.time() - t0
    new = sources(sl)["2"]
    ok(e is None and new.get("kept") and new.get("id") == old["id"] and open(media(sl, "shot_2.mp4"), "rb").read() == OLD
       and any(re.match(r"\[fetch\] shot 3\b", l) for l in lines25) and not prevs(sl) and took < 4.5,
       f"an untouched old clip held open by another program: kept with no swap (no PermissionError, shot 3 still redone, {took:.1f} s)")
    # a stale copy whose shot file is held open: the next run's setup says so and goes on; the run after puts it back
    shutil.copy(media(sl, "shot_2.mp4"), media(sl, "shot_2.prev.mp4"))
    json.dump({"entry": sources(sl)["2"], "copy": "shot_2.prev.mp4"}, open(media(sl, "shot_2.prev.json"), "w", encoding="utf-8"))
    open(media(sl, "shot_2.mp4"), "wb").write(b"HALFWRITTEN" * 40)   # (a refused try left something else there)
    with held_open(media(sl, "shot_2.mp4")):
        lines25, _, e = run(sl, lanes=1)
    ok(e is None and os.path.exists(media(sl, "shot_2.prev.mp4")) and os.path.exists(media(sl, "shot_2.prev.json"))
       and any("could not be put back yet" in l for l in lines25),
       "a stale copy whose shot file another program holds: the run goes on (no crash in setup), the copy waits for the next run")
    lines25, _, e = run(sl, lanes=1)
    ok(e is None and open(media(sl, "shot_2.mp4"), "rb").read() == OLD and not prevs(sl),
       "...and the next run (file free again) puts the old clip back and removes the copy")
    # a review-fill shot sharing the redo shot's file gets its own copy first (the redo's tries write that file)
    sl = "t25f"
    e0, old = first(sl, 1)
    reg = sources(sl); reg["3"] = dict(reg["3"], file="media/shot_2.mp4", reused_from=2)
    json.dump(reg, open(os.path.join(TMP, "projects", sl, "sources.json"), "w", encoding="utf-8"))
    cfg(hits=[v for v in vids(6) if v["id"] != old["id"]], head=lambda p: True)   # every try writes shot_2.mp4, then is refused
    lines25, _, e = run(sl, redo=[2], lanes=1)
    r3 = sources(sl)["3"]
    ok(e is None and r3["file"] == "media/shot_3.mp4" and open(media(sl, "shot_3.mp4"), "rb").read() == OLD
       and open(media(sl, "shot_2.mp4"), "rb").read() == OLD and any("each has its own copy now" in l for l in lines25),
       "a fill shot sharing the redo shot's clip keeps that clip: its own copy before the first try (said)")
    # a HARD miss whose old clip is library stock never gets the same library clip back
    sl = "t25g"
    e0, old = first(sl, 1)
    cfg(hits=[v for v in vids(6) if v["id"] == old["id"]])
    mark(sl, 2, miss="hard")
    run(sl, redo=[2], lanes=1)
    lib1 = sources(sl)["2"]
    cfg(hits=[])                                                 # (fetch's own avoid lives in one run: review redo writes it to plan.json)
    run(sl, redo=[2], lanes=1)
    lib2 = sources(sl)["2"]
    ok(lib1.get("platform") == "library" and lib2.get("platform") == "library" and lib2["title"] != lib1["title"],
       f"a hard miss on a library clip: the next library pick is another clip ({lib1.get('title')} -> {lib2.get('title')})")
    # photo shots: a redo never brings back the photo it replaces; an unscored old photo beats a weak clip on a soft miss
    sl = "t25h"
    plan(sl, 3, gap=50.0)
    p_ = os.path.join(TMP, "projects", sl, "plan.json"); pl = json.load(open(p_, encoding="utf-8"))
    pl["shots"][1]["kind"] = "image"; json.dump(pl, open(p_, "w", encoding="utf-8"))
    env(); cfg(hits=vids(6), photos=["https://photos.example/p1.jpg"])
    run(sl, lanes=1)
    ph = sources(sl)["2"]
    cfg(hits=[], photos=["https://photos.example/p1.jpg"])     # the only photo is the one being replaced
    lines25, _, e = run(sl, redo=[2], lanes=1)
    ph2 = sources(sl)["2"]
    ok(ph.get("url") == "https://photos.example/p1.jpg" and e is None and ph2.get("url") == ph["url"] and ph2.get("kept"),
       "an image shot's redo never takes back the same photo as 'new': nothing else -> it keeps it (stamped kept)")
    others = vids(6)
    cfg(hits=others, score={v["id"]: 0.005 for v in others}, photos=[])
    lines25, _, e = run(sl, redo=[2], lanes=1)
    ph3 = sources(sl)["2"]
    ok(e is None and ph3.get("url") == ph["url"] and ph3.get("kept") and any("is no better than the old one" in l for l in lines25),
       "a soft miss on a photo with no stored score: its copy is scored once - a weak clip (0.005) does not replace it")
    # _redo_end with a new clip keeps the copy until sources.json holds the new entry (a kill in between keeps the old clip)
    class _X:
        pass
    cx9 = _X(); cx9.root = os.path.join(TMP, "projects", "t25e"); cx9.media = os.path.join(cx9.root, "media"); cx9.kept = []
    cx9.claims = fetch.Claims({}, {}); keep9 = os.path.join(cx9.media, "shot_3.prev.mp4"); open(keep9, "wb").write(b"x")
    json.dump({"entry": {"id": "o"}, "copy": "shot_3.prev.mp4"}, open(os.path.join(cx9.media, "shot_3.prev.json"), "w"))
    cx9.prev = {"3": ({"platform": "youtube", "id": "o", "from": 1.0, "to": 2.0}, keep9, None)}
    cx9.reg = {"3": {"id": "o"}}
    fetch._redo_end(cx9, "3", {"id": "new"}, 0.0, lambda m: None)
    ok(os.path.exists(keep9) and os.path.exists(os.path.join(cx9.media, "shot_3.prev.json")),
       "a new clip: the old clip's copy stays until sources.json holds the new entry")
    cx9.reg["3"] = {"id": "new"}
    fetch._prev_back(cx9)
    ok(not os.path.exists(keep9), "...and goes once sources.json holds the new entry")
    # several lanes, the main loop stops (Ctrl+C) while a worker is still on a redo shot: the copies are NOT put back + deleted under
    # it - they wait for the next run (a put-back clip was overwritten by the still-running worker and its copy deleted)
    sl = "t25i"
    e0, old = first(sl, None)
    open(media(sl, "shot_3.mp4"), "wb").write(OLD)
    cfg(hits=[v for v in vids(6) if v["id"] not in (old["id"], sources(sl)["3"]["id"])], head=lambda p: p.endswith("shot_3.mp4"),
        dl_s=1.0)
    real_save, hit, res9 = fetch._save, {"n": 0}, {}

    def ctrl_c_save(cx, tries=10):
        if cx.slug == "t25i" and not hit["n"] and any(t.name.startswith("fetch-lane") and t.is_alive() for t in threading.enumerate()):
            hit["n"] = 1                                   # (the main loop saving shot 2's new clip while shot 3 is still worked on)
            raise KeyboardInterrupt("selftest: Ctrl+C in the main loop")
        return real_save(cx, tries)

    def go9():
        try:
            fetch.fetch(sl, [2, 3])
        except BaseException as e9:
            res9["e"] = e9
    os.environ.pop("YTA_FETCH_LANES", None)
    REC.clear(); CLAIMS.clear()
    fetch._save = ctrl_c_save
    out9 = io.StringIO()
    try:
        with contextlib.redirect_stdout(out9):
            th9 = threading.Thread(target=go9, daemon=True)
            th9.start(); th9.join(60)
        left = sorted(os.path.basename(p) for p in prevs(sl))
    finally:
        fetch._save = real_save
    end_ = time.time() + 40
    while any(t.name.startswith("fetch-lane") and t.is_alive() for t in threading.enumerate()) and time.time() < end_:
        time.sleep(0.2)
    ALL_OUT.append(out9.getvalue())
    ok(isinstance(res9.get("e"), KeyboardInterrupt) and "shot_3.prev.json" in left and "still finishing its shot" in out9.getvalue()
       and not any(t.name.startswith("fetch-lane") and t.is_alive() for t in threading.enumerate()),
       f"lanes stopped by Ctrl+C while a worker is mid-shot: its redo copy is left alone ({left}) - said; the worker ends by itself")
    ok(not glob.glob(os.path.join(LANES, "*.lock")), "...and every lane is given back once it ends")
    cfg(hits=[])
    lines25, _, e = run(sl, lanes=1)
    f3 = os.path.join(TMP, "projects", sl, sources(sl)["3"].get("file") or "-")
    ok(e is None and not prevs(sl) and os.path.exists(f3),
       f"...the next run settles it (the old clip back, or the finished new one kept) - no copy left, the shot's file exists "
       f"(e={e!r}, left={[os.path.basename(p) for p in prevs(sl)]}, shot 3={sources(sl)['3'].get('file')}: {os.path.exists(f3)})")

    # ================================================================ 26. a window refused for a cut: what it says about the video
    # (2026-11-03, tests 8-10: after a video's first window had a cut its later moments gave a clip on 7-12 % of tries, a new
    # video's first try on 13-30 % - most are montages; a single cut: the take right after it)
    print("26. a cut window read for its video: a montage is left at once, one cut -> the take right after it, a 2nd cut -> next video")
    pat = fetch._cut_pattern([3.0, 3.033, 3.066, 7.5], 11.5)
    ok(pat == {"events": 2, "longest": 4.43, "after": 7.5, "have": 11.5, "runs": [[0.0, 3.0], [3.066, 7.5], [7.5, 11.5]]}
       and fetch._cut_pattern([], 9.0) == {"events": 0, "longest": 9.0, "after": 0.0, "have": 9.0, "runs": [[0.0, 9.0]]},
       f"the cut pattern: frames of one dissolve are ONE cut, the longest clean run, where the last cut ends, the clean runs "
       f"(2026-12-01: a two-take's pieces) ({pat})")
    mont = {"events": 3, "longest": 2.0, "after": 9.0, "have": 15.0}
    one = {"events": 1, "longest": 6.0, "after": 6.0, "have": 15.0}
    ok(fetch._cut_next(mont, 1, 100.0, 12.0, 700, False)[0] == "video"
       and fetch._cut_next(one, 1, 100.0, 12.0, 700, False)[:2] == ("moment", 106.1)
       and fetch._cut_next(one, 2, 106.1, 12.0, 700, False)[0] == "video"
       and fetch._cut_next(one, 2, 106.1, 12.0, 700, True)[:2] == ("moment", 112.2)
       and fetch._cut_next(None, 2, 106.1, 12.0, 700, True)[:2] == ("moment", None)
       and fetch._cut_next(mont, 1, 100.0, 12.0, 700, True)[0] == "video"
       and fetch._cut_next(one, 1, 615.0, 12.0, 700, False)[:2] == ("moment", None)   # (621 s: past the body's end at 618 s)
       and fetch._cut_next(None, 1, 100.0, 12.0, 700, False)[:2] == ("moment", None)
       and fetch._cut_next({"events": 2, "longest": 9.0, "after": 9.0, "have": 15.0}, 1, 100.0, 12.0, 700, False)[0] == "moment",
       "the rule: a montage -> next video (also with a shorter take); one cut -> the take after it (inside the video's body only, "
       "with a shorter take too); a 2nd cut -> next video (unless the shot just asked for a shorter take); no pattern -> another "
       "moment; 2 cuts with a long clean run -> not a montage")
    A26, B26, C26 = "vidaaaaaaaa", "vidbbbbbbbb", "vidcccccccc"
    for ln in (1, None):
        tag = "one lane" if ln == 1 else "several lanes"
        L = env()                                               # A: a montage; B: one cut at its first moment, clean right after
        b_ok = {}                                               # it; the shot gets B's take that starts after the cut

        def refuse26(vid, start):
            if vid == A26:
                return ("cut", 0.0, dict(mont))
            if vid == B26 and B26 not in b_ok:
                b_ok[B26] = round(start + one["after"] + fetch.AFTER_CUT, 2)
                return ("cut", 0.0, dict(one))
            return None
        cfg(hits=vids(4), refuse=refuse26)
        plan(f"t26_{ln or 'n'}", 1, gap=10.0)
        lines26, _, e26 = run(f"t26_{ln or 'n'}", lanes=ln)
        dl26 = [r[4] for r in REC if r[0] == "dl"]
        got = sources(f"t26_{ln or 'n'}")["1"]
        ok(e26 is None and [v for v, _, _ in dl26].count(A26) == 1 and any("next video: a montage (3 cuts in 15 s" in l for l in lines26),
           f"{tag}: the montage's other moments are never downloaded - next video at once (said)")
        ok(got.get("id") == B26 and abs(got.get("from", -1) - b_ok[B26]) < 0.02 and [v for v, _, _ in dl26].count(B26) == 2
           and any(f"the take that starts right after its cut at {b_ok[B26]:.0f}s" in l for l in lines26),
           f"{tag}: one cut -> the next try of the same video is the take right after it, and it is used (from {got.get('from')})")
        L = env()                                               # C (first hit): one cut in every window, a shot too short for a
        cfg(hits=[v for v in vids(4) if v["id"] == C26] + [v for v in vids(4) if v["id"] != C26],      # shorter take
            refuse=lambda vid, start: ("cut", 0.0, dict(one, have=4.5, after=2.0, longest=2.0)) if vid == C26 else None)
        plan(f"t26c_{ln or 'n'}", 1, gap=1.5)
        lines26c, _, e26c = run(f"t26c_{ln or 'n'}", lanes=ln)
        dlc = [r[4] for r in REC if r[0] == "dl" and r[4][0] == C26]
        ok(e26c is None and len(dlc) == 2 and any("next video: its 2nd window with a cut" in l for l in lines26c)
           and sources(f"t26c_{ln or 'n'}")["1"].get("id") not in (None, C26),
           f"{tag}: a 2nd window with a cut on the same video -> next video ({len(dlc)} downloads of it)")

    # ================================================================ 27. no 720-1080p stream: never twice, never a try
    print("27. a video with no 720-1080p stream: no lane looks it up again this run, and it costs the shot no try")
    NOHD27 = {f"vid{chr(97 + i) * 8}" for i in range(9)}

    def dl27(vid, dest, start, dur, total=0, tell=None):
        if vid in NOHD27:
            REC.append(("nohd", fetch._lid(), time.time(), time.time(), (vid, round(start, 2), os.path.basename(dest))))
            raise RuntimeError(f"ERROR: [youtube] {vid}: Requested format is not available. Use --list-formats for a list of formats")
        return fake_dl(vid, dest, start, dur, total, tell)
    real_dl27 = fetch.yt_download
    fetch.yt_download = dl27
    try:
        for ln in (1, None):
            tag = "one lane" if ln == 1 else "several lanes"
            L = env()
            cfg(hits=vids(10))                                  # 9 videos without an HD stream ahead of a good one (MAX_TRIES 8)
            plan(f"t27_{ln or 'n'}", 3, gap=50.0)
            lines27, _, e27 = run(f"t27_{ln or 'n'}", lanes=ln)
            reg27 = sources(f"t27_{ln or 'n'}")
            nohd = [(r[1], r[4][0]) for r in REC if r[0] == "nohd"]
            ok(e27 is None and all(v.get("platform") == "youtube" and v.get("id") == "vidjjjjjjjj" for v in reg27.values())
               and len(nohd) == len(set(nohd)) and (len(nohd) == 9 if ln == 1 else len({v for _, v in nohd}) == 9),
               f"{tag}: every shot behind 9 such videos still gets its clip (no try spent on them); each asked at most once "
               + ("in the whole run" if ln == 1 else "per lane (lanes asking the same video at the same moment: both ask)")
               + f" ({len(nohd)} lookups for 3 shots)")
            if ln == 1:
                ok(sum(1 for l in lines27 if "no 720-1080p stream (found earlier this run) -> next video, no try spent" in l) == 18
                   and sum(1 for l in lines27 if l.endswith(" - no try spent")) == 9,
                   f"{tag}: said on the shots' lines (the first time: 'no try spent', the next shots: skipped without a request)")
    finally:
        fetch.yt_download = real_dl27
    fetch._NOHD["vidxxxxxxxx"] = "ERROR: [youtube] vidxxxxxxxx: Requested format is not available"
    try:
        REAL_LOOKUP("vidxxxxxxxx")                              # (the real one: it answers from memory before any request)
        r27 = None
    except RuntimeError as e:
        r27 = str(e)
    ok(r27 and r27.startswith("lookup failed earlier:") and fetch._doomed(r27, "vidxxxxxxxx"),
       "the real lookup answers a known no-HD video from memory (no yt-dlp call) - and that answer is 'doomed' (no slower way)")
    fetch._NOHD.clear()

    # ================================================================ 28. the assembly line's inbox
    print("28. a reviewed part's redo handed to the RUNNING fetch: taken between shots, plan order, the run waits while it is open")
    for ln in (1, None):
        tag = "one lane" if ln == 1 else "several lanes"
        sl = f"t28_{ln or 'n'}"
        L = env()
        cfg(hits=vids(8), dl_s=0.25)
        d28 = plan(sl, 8, gap=50.0)
        inbox = os.path.join(d28, "inbox.json")
        for f in (inbox, inbox + ".taken.json"):
            with contextlib.suppress(OSError):
                os.remove(f)
        json.dump({"pid": os.getpid(), "open": True, "adds": []}, open(inbox, "w", encoding="utf-8"))
        st28 = {}

        def reg_now():
            try:
                return sources(sl)
            except (OSError, ValueError):
                return {}

        def put(path, obj):
            with open(path + ".tmp", "w", encoding="utf-8") as fh:
                json.dump(obj, fh)
            os.replace(path + ".tmp", path)

        def during28():
            end = time.time() + 60
            while time.time() < end and not ("1" in reg_now() and "2" in reg_now()):   # part 1 (shots 1-2) fetched + reviewed
                time.sleep(0.05)
            reg = reg_now()
            st28["old"] = {k: reg[k]["id"] for k in ("1", "2")}
            p_ = os.path.join(d28, "plan.json"); pl = json.load(open(p_, encoding="utf-8"))
            for s in pl["shots"]:
                if s["id"] in (1, 2):                           # what review.redo writes: new searches, the old video avoided
                    s.update(queries=["boat harbour night"], avoid=[reg[str(s["id"])]["id"]], miss="hard")
            put(p_, pl)
            put(inbox, {"pid": os.getpid(), "open": True, "adds": [{"n": "r1", "ids": [1, 2, 99], "part": 1}]})
            while time.time() < end:                            # both redone (stamped) and every first-pass shot done
                reg = reg_now()
                if all(reg.get(k, {}).get("redo_at") for k in ("1", "2")) and all(str(i) in reg for i in range(1, 9)):
                    break
                time.sleep(0.05)
            time.sleep(1.5)                                     # nothing left: the run must still be there, waiting
            st28["t_close"] = time.time()
            put(inbox, {"pid": os.getpid(), "open": False, "adds": [{"n": "r1", "ids": [1, 2, 99], "part": 1}]})
        os.environ[fetch.INBOX_ENV] = inbox
        try:
            t28 = time.time()
            lines28, secs28, e28 = run(sl, lanes=ln, during=during28)
        finally:
            os.environ.pop(fetch.INBOX_ENV, None)
        reg28 = sources(sl)
        ack = json.load(open(inbox + ".taken.json", encoding="utf-8"))
        ok(e28 is None and all(reg28[k].get("redo_at") and reg28[k]["id"] != st28["old"][k] for k in ("1", "2"))
           and all(str(i) in reg28 for i in range(1, 9)) and not reg28["3"].get("redo_at"),
           f"{tag}: shots 1-2 redone in the same run (new videos: their old ones avoided, stamped redo_at); every other shot fetched once")
        ok(ack.get("taken") == ["r1"] and ack.get("left", {}).get("r1") == [99]
           and any("the assembly line handed this fetch 2 shot(s) to redo (1,2)" in l and "not taken" in l and "99" in l for l in lines28)
           and any(l.startswith("[fetch] 2 redo shot(s) the assembly line handed over during this run: 1,2") for l in lines28),
           f"{tag}: answered in inbox.json.taken.json (r1 taken; id 99 not in the plan: left), said when taken and at the end")
        # plan order: once handed over, the redo starts before the first-pass shots still WAITING in the queue (a shot a lane
        # had already started may finish first) - the old way it waited for every first-pass shot
        hand = next(i for i, l in enumerate(lines28) if "the assembly line handed this fetch" in l)
        starts28 = [(i, int(m[1])) for i, l in enumerate(lines28)
                    for m in [re.search(r"\[fetch\] shot (\d+)(?: \(lane \d+\))?: yt 'boat harbour( night)?'$", l)] if m]
        redo_at = next((i for i, s in starts28 if i > hand and s in (1, 2)), None)
        fp_after = [i for i, s in starts28 if i > hand and s > 2]
        ok(redo_at is not None and (not fp_after or redo_at < max(fp_after)),
           f"{tag}: plan order - the handed-over redo went before the first-pass shots still waiting ({len(fp_after)} started after it)")
        ok(secs28 >= st28["t_close"] - t28 - 0.05,
           f"{tag}: with nothing left the run waited while the inbox was open, and ended after the close ({secs28:.1f} s)")
    L = env()                                                   # an open inbox nobody writes to: the run ends after LINGER_MAX
    cfg(hits=vids(3))
    d28b = plan("t28b", 2, gap=50.0)
    json.dump({"pid": os.getpid(), "open": True, "adds": []}, open(os.path.join(d28b, "inbox.json"), "w", encoding="utf-8"))
    os.environ[fetch.INBOX_ENV] = os.path.join(d28b, "inbox.json")
    old_lm = fetch.LINGER_MAX
    fetch.LINGER_MAX = 2.0
    try:
        _, secs28b, e28b = run("t28b")
    finally:
        fetch.LINGER_MAX = old_lm
        os.environ.pop(fetch.INBOX_ENV, None)
    ok(e28b is None and 1.5 <= secs28b < 15, f"an open inbox with no request: the run waits LINGER_MAX, then ends ({secs28b:.1f} s)")
    json.dump({"pid": 999999, "open": True, "adds": []}, open(os.path.join(d28b, "inbox.json"), "w", encoding="utf-8"))
    os.environ[fetch.INBOX_ENV] = os.path.join(d28b, "inbox.json")
    try:
        _, secs28c, e28c = run("t28b")
    finally:
        os.environ.pop(fetch.INBOX_ENV, None)
    ok(e28c is None and secs28c < 10, f"an inbox whose line is gone (its pid dead): no waiting ({secs28c:.1f} s)")

    # ================================================================ 20. no secrets
    print("20. no proxy password, no cookie value anywhere")
    files = glob.glob(os.path.join(TMP, "projects", "*", "sources.json")) + glob.glob(os.path.join(TMP, "projects", "*", "rejected.jsonl"))
    text = "\n".join(ALL_OUT) + "".join(open(f, encoding="utf-8").read() for f in files)
    ok(files and PW not in text and SID not in text and SID2 not in text and "alice" in text,
       f"not in the console of any run nor in {len(files)} sources.json / rejected.jsonl files (the proxies are shown masked)")
finally:
    os.chdir(ROOT)
    shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)")
