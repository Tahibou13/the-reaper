"""THE HARD SHOT + the community library on REDO shots (2026-12-01) - fully offline: the footage fetch runs for real
(studio.fetch.fetch) with fake searches / downloads / lookups / photo sites / picture checks, a temp library (Smart finder's
stand-ins: a clip's "picture" = the words its fake file was made of) and a LOCAL community store (communitylib.LocalServer). The
member's projects, library and the real index are never touched.

    .venv\\Scripts\\python.exe tools\\hardlib_selftest.py      -> "ALL OK (N checks)" or every failed check

A. THE HARD SHOT (studio/fetch.py _hard_lib, smartlib.reuse_ok hard=True) - Papa Tahibou TALL's order for an empty shot (2026-11-15: "(1) a
   PHOTO of that exact thing, with the calm still moves, (2) a clip of the same subject this member already downloaded, (3) only
   then a card") under the 10-videos niche lock (1/10 videos in the niche here):
 1. a shot whose searches ran to their end without a clip that shows its line, whose photo step finds no photo and that nothing
    after it fills takes a clip of its own subject from the member's library - one plain line, sources.json "lib" + "lib_hard";
    app.status's SMART FINDER line names it
 2. the rest of the lock holds: the first fetch's round fills nothing (it says 'locked') - a shot a library row WOULD fit is
    searched as before; a redo shot (a hard miss) asks no library before its search and keeps its old clip
 3. never a shot that found something: a clip from its search, a photo from its photo step, the closest clip - each keeps it
 4. never a commentary video nor a GTA 6 video (the shot stays 'nothing found': GTA 6's official-moment tier needs it)
 5. the 30-day rule holds (the row in another video of the same channel: a card; another channel's video: the row); the kill
    switch, the member's reuse off and a no-reuse request: no pick
 6. the fetch's face check runs on it: a row whose clip shows a talking head is never taken
 7. (the hardlib review) a shot whose YouTube search did NOT run to its end is no hard shot - every search came back empty, a
    search failed, a download failed, the lanes cut it short: it ends 'nothing found' with its reason ("partly"; the lanes' also
    "yt_skipped": --retry-skipped, app.status), and the next plain run / --retry-missing / --retry-skipped searches it again - once
    that search runs to its end, the library's clip. A later redo whose lanes are cut short gives that clip back as a stand-in
    ("yt_skipped"); offline = no hard shot
B. THE COMMUNITY LIBRARY ON REDO SHOTS (communitylib.plan_round redo=True, lane_take from _do_shot):
 8. a redo asks the index for exactly its shots with their current searches; a hard-miss redo shot takes a community row before
    any search (its own library is locked) - one plain line, the old clip's window free
 9. a row the shot refused before is never downloaded for it again: its own verdict at a take (a cut in the part it shows - kept
    in rejected.jsonl, never a mark for every shot: another video's shot still tries it), the clip a redo replaces, a row the
    review refused (this PC's mark)
10. a SOFT miss takes a row only when it shows the line better than its old clip (no download otherwise)
C. THE OPEN LIBRARY (2026-12-01, its switch YTA_SMARTLIB_OPEN on - studio/smartlib.py's module text):
11. no niche lock; the first fetch's round fills a shot before any search only with a strong, fresh row (the trawler line); a
    weaker row (0.4) waits: its shot is searched first and, its search over with nothing that shows the line, the library takes
    that row after it (fetch._lib_after, "[after the search]"); a 90-day-old row (1.0) never beats the search - today's clip is
    used. The switch off, an unlocked niche: today's round fills all three before any search
12. (the smart-open review, R1) after the search the library comes BEFORE the closest clip: a 61-day-old row waits for the search,
    the search finds only 0.004 clips, the row fills the shot - never the refused clip (the switch off: the closest clip, as before)
13. (R6) a search cut short - a failed search, the lanes: the row stands in, marked yt_skipped (fetch.CUT_SKIP / the lanes'
    reason) for --retry-skipped, never NOTHING FOUND; --retry-skipped's search runs to its end - the stand-in stays, unmarked.
    (the smart-open fix review) A CUT_SKIP stand-in is no YouTube skip for the brain (fetch_run.json skipped_yt 0); one that
    --retry-skipped replaces with a clip its search found never shipped: its use is "replaced" - the channel's next video may
    take the row again; a stand-in that stays keeps its "picked" use
14. (R3) a redo: before its search only a strong, fresh row (the old crane row waits - the redo searches first, the row comes back
    after it, instead of its old clip); a strong, fresh row still fills a redo shot before any search
D. THE COMMUNITY LIBRARY WITH THE OPEN LIBRARY (R2, R5):
15. other members' rows still go first at the floor (PC B - the owner's 11-30 decision); PC A's own 40-day-old keeper row's
    community copy is held to that row's bar (the shot is searched, its own row comes back after the search, no download; the
    switch off: the community copy first, as before); the 30-day rule holds across the two libraries both ways (the trawler's
    community copy in the channel whose hard shot it was today; the keeper row in the channel that took its community copy)
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import array, contextlib, hashlib, io, json, os, random, re, shutil, sqlite3, sys, tempfile, time, zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
try:
    sys.stdout.reconfigure(errors="backslashreplace")
except Exception:                                           # noqa: BLE001
    pass
TMP = tempfile.mkdtemp(prefix="hardlib_selftest_")
for k in ("YTA_PROXY", "YTA_PROXIES", "YTA_LANES_DIRECT", "YTA_MAX_LANES", "YTA_LANES_COOKIES", "YTA_FETCH_LANES", "http_proxy",
          "HTTP_PROXY", "https_proxy", "HTTPS_PROXY", "YTA_NO_GATE", "YTA_NO_PHOTO_FALLBACK", "YTA_FETCH_INBOX", "YTA_NO_SMARTLIB",
          "YTA_SMARTLIB_UNLOCK", "YTA_SMARTLIB_GROW", "YTA_SMARTLIB_NEED", "YTA_SMARTLIB_DIR", "YTA_NO_COMMUNITYLIB",
          "YTA_COMMUNITYLIB_UNLOCK", "YTA_COMMUNITY_URL", "YTA_COMMUNITY_HOME", "YTA_ADAPT", "YTA_SHOT_BUDGET_S", "YTA_SMARTLIB_OPEN"):
    os.environ.pop(k, None)                                     # the member's own settings never leak into the dry run
SRV = os.path.join(TMP, "index")
os.environ.update(NO_PROXY="", no_proxy="", YTA_SOURCING_QUEUE="0", YTA_NO_POOL="1", YTA_FETCH_NO_SHEETS="1",
                  YTA_NO_GATE_CACHE="1", YTA_AUTOPILOT_DIR=os.path.join(TMP, "autopilot"), YTA_NO_AUTOPILOT="1",
                  YTA_COMMUNITY_DIR=SRV)                        # (a LOCAL community store: the real index is never asked)
os.makedirs(os.path.join(TMP, "tmp"))
tempfile.tempdir = os.path.join(TMP, "tmp")
N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(f"  {'ok' if cond else 'FAILED'}  {what}", flush=True)


def jw(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=1)


def jr(p):
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


from studio import netproxy as _np0                             # noqa: E402
_np0.ENV_FILE = os.path.join(TMP, ".env")                        # (the tester's switches come from this run's environment only)
open(_np0.ENV_FILE, "w").write("")
from studio import fetch as F, gate as G, netproxy, progress, smartlib as SL, communitylib as CL   # noqa: E402

PJ = os.path.join(TMP, "projects")
os.makedirs(PJ)
LIBA, LIBB = os.path.join(TMP, "pcA", "smart"), os.path.join(TMP, "pcB", "smart")
SL.ROOT, SL.PROJ, SL.LIB = TMP, PJ, LIBA                        # (never the real library/smart, never the studio's projects/)
SL._disk_free = lambda p: 500e9
SL._spawn = lambda args, log: None
netproxy.LANE_DIR = os.path.join(TMP, ".lanes")
os.makedirs(netproxy.LANE_DIR, exist_ok=True)
progress.ROOT = TMP
F.COOKIES_TXT = os.path.join(TMP, "cookies.txt")
open(F.COOKIES_TXT, "w").write("# Netscape HTTP Cookie File\n")

# ------------------------------------------------------------------ the picture check's stand-ins (tools/communitylib_selftest.py's)
VEC = CL.EMB_DIM
CONTENT = {}                 # md5 of a fake clip -> the words its "picture" shows
FILEVID = {}                 # md5 of a downloaded community window -> its YouTube id
STOP = {"a", "an", "the", "of", "to", "in", "on", "at"}


def md5(path):
    with open(path, "rb") as fh:
        return hashlib.md5(fh.read()).hexdigest()


def words_of(text):
    return set(re.findall(r"[a-z0-9]+", str(text or "").lower())) - STOP


def _slots(w):
    return [zlib.crc32(f"{w}#{k}".encode()) % VEC for k in range(3)]


def bag(words):
    v = [0.0] * VEC
    for w in sorted(words):
        for i in _slots(w):
            v[i] = 1.0
    return v


def blob(words):
    """a row's stored frames: 2 unit frames of the words' bag (the picture check's own are L2-normalised)"""
    v = bag(words_of(" ".join(words)))
    n = sum(x * x for x in v) ** 0.5 or 1.0
    v = [x / n for x in v]
    return array.array("f", v + v).tobytes()


def fake_score_rows(blobs, texts):
    """the share of the line's words (gate.wanted) the frames show - deterministic, 0..1"""
    tw = set().union(*(words_of(t) for t in texts))
    if not tw:
        return None
    out = []
    for b in blobs:
        a = array.array("f")
        a.frombytes(bytes(b))
        out.append(round(sum(all(a[i] > 0.0 for i in _slots(w)) for w in tw) / len(tw), 4))
    return out


def fake_text_vec(texts):
    v = bag(set().union(*(words_of(t) for t in texts)))
    n = sum(x * x for x in v) ** 0.5 or 1.0
    return array.array("f", [x / n for x in v]).tobytes()


class _T:                                                       # (gate.clip_emb's tensor: .tolist() - never a torch "Tensor")
    def __init__(self, rows):
        self.rows = rows

    def tolist(self):
        return self.rows


def fake_clip_emb(path):
    try:
        ws = CONTENT.get(md5(path))
    except OSError:
        return None
    return None if ws is None else _T([bag(ws), bag(ws)])


SCORE = {"clip": 0.5, "prev": 0.0, "photo": 0.6, "slug": {}, "vid": {}}   # the fetch's picture check: a download (by the start of
#                                                                          its video id, else per video), a redo's old clip, a photo


def _dl_vid(path):
    """the video id a fake download wrote into its file (fake_dl) - None for any other file"""
    try:
        with open(path, "rb") as fh:
            head = fh.read(40)
    except OSError:
        return None
    return head[3:].split(b"\n", 1)[0].decode("ascii", "replace") if head.startswith(b"DL ") else None


def fake_score(path, texts):
    p = str(path).replace("\\", "/")
    if ".prev" in p:
        return SCORE["prev"]
    if p.endswith((".jpg", ".png")):
        return SCORE["photo"]
    vid = _dl_vid(path) or ""
    for k, v in SCORE["vid"].items():
        if vid.startswith(k):
            return v
    m = re.search(r"projects/([^/]+)/", p)
    return SCORE["slug"].get(m.group(1) if m else "", SCORE["clip"])


# ------------------------------------------------------------------ YouTube, the photo sites, cuts and faces
REC = []                     # ("search", q) / ("dl", video) / (photo site, q)
HITS = {}                    # words in a search -> how many hits it gets (default 0: nothing found)
PHOTOS = {}                  # a Commons search -> {"title", "url"}
FACES = set()                # library files (normcased) whose clip shows a talking head
CUT_VIDS = set()             # YouTube ids whose downloaded window has a cut in the part a shot shows
NET = [True]                 # the internet (fetch._net_ok)
FAIL_Q = set()               # words in a search -> that YouTube search fails (the hardlib review: a search cut short)
FAIL_DL = set()              # the start of a video id -> its download fails


def fake_search(q, limit=8, cc=True, own_login=None):
    REC.append(("search", q))
    if any(k in q for k in FAIL_Q):
        raise RuntimeError("the search page did not load (connection reset by peer)")
    n = next((v for k, v in HITS.items() if k in q), 0)
    k = re.sub(r"\W+", "", q)[:6]
    return [{"id": f"v{k}{c}aaaaaaaaaa"[:11], "title": f"{q} footage {c}", "duration": 700} for c in "ABC"[:n]]


def fake_dl(vid, dest, start, dur, total=0, tell=None):
    REC.append(("dl", vid))
    if any(vid.startswith(k) for k in FAIL_DL):
        raise RuntimeError("the download broke off (connection reset by peer)")
    open(dest, "wb").write(f"DL {vid}\n".encode() + b"\0" * 6000)   # (its id inside: fake_score reads it back - SCORE["vid"])
    return {"title": vid, "uploader": "Someone", "license": "Creative Commons Attribution license (reuse allowed)"}


def jpeg(path, seed):
    from PIL import Image, ImageDraw
    rnd = random.Random(seed)
    im = Image.new("RGB", (1200, 800), (rnd.randrange(256), rnd.randrange(256), rnd.randrange(256)))
    d = ImageDraw.Draw(im)
    for _ in range(12):
        x, y = rnd.randrange(1100), rnd.randrange(700)
        d.rectangle([x, y, x + rnd.randrange(40, 300), y + rnd.randrange(30, 200)], fill=(rnd.randrange(256), rnd.randrange(256), 9))
    im.save(path, quality=90)


def photo_site(kind):
    def fake(q, dest, subject=None, line="", refuse=None, exclude=None, **kw):
        REC.append((kind, q))
        m = PHOTOS.get(q) if kind == "commons" else None
        if not m:
            return None
        jpeg(dest, sum(map(ord, m["url"])) % 1000)
        return {"title": m["title"], "url": m["url"], "license": "CC BY-SA 4.0", "author": "A. Photographer"}
    return fake


def fake_has_cut(path, need):
    try:
        return FILEVID.get(md5(path)) in CUT_VIDS
    except OSError:
        return False


LOOKUPS = []                 # a video's own YouTube lookup (fetch._lookup - a long film's storyboard look, a commentary hit's
#                              channel): never sent from this selftest - it fails here as an unreachable lookup would


def no_lookup(vid):
    LOOKUPS.append(vid)
    raise RuntimeError("no YouTube lookup in this selftest")


F._yt_search, F.yt_download, F._lookup = fake_search, fake_dl, no_lookup
F._probe = lambda p: (1920, 1080, 60.0)
F.clean_offset = lambda path, need, have: 0.0
F.has_talking_head = lambda p: os.path.normcase(os.path.abspath(p)) in FACES
F.has_cut = fake_has_cut
F.has_qr = lambda p: False                                      # (the fake clips are no video: no QR frame to read)
F.wiki_image, F.openverse_image = photo_site("commons"), photo_site("openverse")
F.web_image = lambda *a, **k: None
F.web_screenshot = lambda *a, **k: None
F.sheets = lambda slug: None
F._Ahead.start = lambda *a, **k: None
F._net_ok = lambda timeout=5.0: NET[0]
F.SEARCH_GAP_S = 0.0
F.subject_films = lambda slug, say=None: None
G.score, G.warm = fake_score, (lambda: None)
G.clip_emb, G.score_emb = fake_clip_emb, (lambda emb, texts: 0.5)
for nm in ("overlay_reason", "slide_reason", "graphic_reason", "file_reason"):
    setattr(G, nm, lambda *a, **k: None)
G.slide_prob, G.prefetch, G.slide_ban = (lambda *a, **k: None), (lambda *a, **k: None), (lambda *a, **k: None)
SL._score_rows = fake_score_rows
CL._TEXT_VEC = fake_text_vec
STOCK = os.path.join(TMP, "stock")
os.makedirs(STOCK)
jw(os.path.join(STOCK, "stock.json"), [])
F.STOCK_DIR = STOCK

# the community index's YouTube: a window's download writes a fake clip of the words its upload shows (only the window asked)
YT, YT_META, DOWNLOADS = {}, {}, []


def fake_window(vid, dest, start, dur, total):
    DOWNLOADS.append(vid)
    with open(dest, "wb") as fh:
        fh.write(f"CLIP {vid} {start} dur={dur:.2f} {random.random()}".encode())
    CONTENT[md5(dest)] = set(YT.get(vid) or ())
    FILEVID[md5(dest)] = vid
    title, chan = YT_META.get(vid) or (f"{vid} upload", "Ocean Films")
    return {"title": title, "uploader": chan, "license": "Creative Commons Attribution license (reuse allowed)"}


CL._DOWNLOAD = fake_window
CL._LICENCE = lambda vid, info=None: "Creative Commons Attribution license (reuse allowed)"
CL._INFO = lambda vid: {"title": (YT_META.get(vid) or (f"{vid} upload",))[0], "uploader": "Ocean Films",
                        "license": "Creative Commons Attribution license (reuse allowed)"}
CL._TOLD = lambda: True
QUERIES = []                 # (shot words) of every query the local index answered
_q0 = CL.LocalServer.query


def counted_query(self, vec, *a, **k):
    QUERIES.append(1)
    return _q0(self, vec, *a, **k)


CL.LocalServer.query = counted_query


def ident(member, licence):
    return lambda: (member, "dev-" + member[-3:], licence, hashlib.sha256(("yta-checkin|TEST-CODE-" + licence).encode()).digest())


# ------------------------------------------------------------------ projects and library rows
def W(text, step=0.4):
    return [{"w": w, "s": round(i * step, 2), "e": round(i * step + step * 0.8, 2)} for i, w in enumerate(text.split())]


def at(words, needle):
    ws = needle.split()
    return next(words[k]["s"] for k in range(len(words)) if [x["w"] for x in words[k:k + len(ws)]] == ws)


def project(slug, text, rows, subject="ocean crossings", channel="Sea Stories", niche="boats", finished=False, plan_extra=None,
            options=None, entries=None):
    """a project: words.json, plan.json (id, first words, must_show, queries[, miss]), sources.json (+ the entries' files), job.json
    (+ out/<slug>.mp4 when finished)"""
    d = os.path.join(PJ, slug)
    os.makedirs(os.path.join(d, "media"), exist_ok=True)
    words = W(text)
    jw(os.path.join(d, "words.json"), {"duration": words[-1]["e"] + 0.5, "words": words})
    shots = []
    for r in rows:
        s = {"id": r[0], "start": at(words, r[1]), "kind": "video", "must_show": r[2], "queries": list(r[3]), "text": r[1]}
        if len(r) > 4 and r[4]:
            s["miss"] = r[4]
        shots.append(s)
    jw(os.path.join(d, "plan.json"), dict({"subject": subject, "shots": shots, "photo_every": 0, "pool": False}, **(plan_extra or {})))
    for e in (entries or {}).values():
        if e.get("file"):
            open(os.path.join(d, *e["file"].split("/")), "wb").write(f"OLD {slug} {e.get('id')}".encode())
    jw(os.path.join(d, "sources.json"), entries or {})
    o = dict({"channel": channel, "style": "documentary", "style_name": "Documentary", "runner": "claude", "niche": niche}, **(options or {}))
    jw(os.path.join(d, "job.json"), {"id": slug.replace("-", ""), "slug": slug, "status": "done" if finished else "running", "options": o})
    if finished:
        f = os.path.join(d, "out", f"{slug}.mp4")
        os.makedirs(os.path.dirname(f), exist_ok=True)
        open(f, "wb").write(b"\0" * 100)
    return d


def old_clip(vid, title="Old clip", match=0.2):
    return {"platform": "youtube", "id": vid, "title": title, "channel": "Old Cam", "url": f"https://www.youtube.com/watch?v={vid}",
            "license": "Creative Commons Attribution license (reuse allowed)", "file": "media/shot_1.mp4", "from": 1.0, "to": 7.0,
            "kind": "video", "query": "q", "match": match}


def add_item(slug, sid, vid, words, frm=10.0, to=16.0, niche="niche:boats", chan="channel:my boats", subject="ocean crossings"):
    """a row the member's own library holds after that video's review kept it (Smart finder's items table) - its file too"""
    url = f"https://www.youtube.com/watch?v={vid}"
    title = " ".join(words).title() + " - Ocean Crossings"
    ent = {"platform": "youtube", "id": vid, "title": title, "channel": "Ocean Films", "url": url,
           "license": "Creative Commons Attribution license (reuse allowed)", "from": frm, "to": to, "kind": "video",
           "query": " ".join(words)}
    rel = f"clips/{slug}_{sid}.mp4"
    f = os.path.join(SL.LIB, *rel.split("/"))
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, "wb") as fh:
        fh.write(f"CLIP {vid} dur={to - frm:.2f} {random.random()}".encode())
    with SL._conn() as c:
        cur = c.execute(
            "INSERT INTO items (kind, file, bytes, w, h, dur, fps, platform, src_id, url, src_from, src_to, total, title, channel, "
            "author, license, lic, credit, entry, subject, head, line, must_show, names, places, species, archive, match, emb, "
            "emb_model, emb_v, dhash, pics, niche, chan, project, shot, added, last_used, uses, refused_for, retired, about) VALUES "
            "(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            ("video", rel, 1000, 1920, 1080, to - frm, 30.0, "youtube", vid, url, frm, to, 300.0, title, "Ocean Films", "",
             ent["license"], "cc", f"{title} | Ocean Films | {url}", json.dumps(ent), subject, "", " ".join(words),
             " ".join(words), "[]", "[]", "[]", 0, 0.82, blob(words), G.MODEL, G._GATE_V, None, "[]", niche, chan, slug, sid,
             time.time(), None, 1, "[]", 0, ""))
        rid = cur.lastrowid
        c.execute("INSERT OR REPLACE INTO projects (slug, niche, label, chan, finished, ingested, kept, added, known) VALUES "
                  "(?,?,?,?,?,?,?,?,?)", (slug, niche, niche, chan, time.time(), time.time(), 1, 1, 1))
    YT[vid] = words_of(" ".join(words))
    YT_META[vid] = (title, "Ocean Films")
    return rid, f


def run(slug, redo=None, retry=False):
    REC.clear()
    out, err = io.StringIO(), None
    with contextlib.redirect_stdout(out):
        try:
            F.fetch(slug, redo=redo, retry=retry)
        except BaseException as e:                       # noqa: BLE001 - (SystemExit too)
            err = e
    return jr(os.path.join(PJ, slug, "sources.json")), out.getvalue(), err


def uses_of(rid):
    with SL._conn() as c:
        return [dict(u) for u in c.execute("SELECT * FROM uses WHERE item=?", (int(rid),))]


def line_of(log, needle):
    return next((ln_ for ln_ in log.splitlines() if needle in ln_), "")


def rejected(slug):
    p = os.path.join(PJ, slug, "rejected.jsonl")
    return [json.loads(x) for x in open(p, encoding="utf-8")] if os.path.isfile(p) else []


TRAWL = ("A trawler crosses", "a trawler crossing a stormy sea", ["trawler stormy sea"])
FISH = ("The fishing boats", "fishing boats returning to a harbour", ["fishing boats harbour"])
LIGHT = ("A lighthouse stands", "a lighthouse alone on a rock", ["lighthouse rock"])
T3 = "A trawler crosses a stormy sea. The fishing boats return to the harbour. A lighthouse stands alone on the rock."
T1_ = "A trawler crosses a stormy sea at dawn and the crew holds on."

os.chdir(TMP)                                                   # (fetch works in projects/<slug> of this folder)
try:
    # ================================================================ PC A: the member's own library, 1/10 videos in the niche
    CL._IDENT = ident("member:aaa", "LIC-A")
    project("a-old", T3, [(1,) + TRAWL, (2,) + FISH, (3,) + LIGHT], channel="My Boats", finished=True)
    t1, t1_file = add_item("a-old", 1, "trawl111111", ["trawler", "stormy", "sea"])
    h1, _ = add_item("a-old", 2, "harbr111111", ["fishing", "boats", "harbour"])
    l1, _ = add_item("a-old", 3, "light111111", ["lighthouse", "rock", "alone"])
    k1, _ = add_item("a-old", 4, "keepr111111", ["lighthouse", "keeper", "looking", "sea"])
    p1, p1_file = add_item("a-old", 5, "piers111111", ["old", "wooden", "pier", "fog"])
    FACES.add(os.path.normcase(os.path.abspath(p1_file)))       # (the pier clip shows a talking head for the fetch's face check)

    print("1. a shot nothing else fills takes a clip of its own subject from the library - under the 10-videos lock")
    HITS["fishing boats harbour"] = 2
    HITS["trawler stormy sea"] = 3                              # (the trawler line's search runs to its END: 3 hits whose clips
    SCORE["vid"]["vtrawle"] = 0.0                               #  show nothing of the line - under the closest clip's 0.002 too)
    PHOTOS["lighthouse rock"] = {"title": "File:Lighthouse on a rock.jpg", "url": "https://c.org/lighthouse.jpg"}
    project("a-hard", T3, [(1,) + TRAWL, (2,) + FISH, (3,) + LIGHT])
    ls = SL.lock_status("a-hard")
    ok(not ls["unlocked"] and ls["line"] == "1/10 videos in this niche", f"the niche is locked: {ls['line']}")
    reg, log, err = run("a-hard")
    e1 = reg.get("1") or {}
    ok(err is None, f"the fetch ran to its end ({err!r})")
    ok(e1.get("lib") == t1 and e1.get("lib_hard") is True and e1.get("file") == "media/shot_1.mp4"
       and os.path.isfile(os.path.join(PJ, "a-hard", "media", "shot_1.mp4")) and e1.get("platform") == "youtube"
       and e1.get("id") == "trawl111111" and e1.get("url") == "https://www.youtube.com/watch?v=trawl111111",
       f"shot 1 (no clip, no photo, no stock): the library's trawler clip, the original upload credited ({e1.get('lib')}, "
       f"{e1.get('title')})")
    hl = line_of(log, "[hard shot] your library #")
    ok(hl and f"#{t1} " in hl and "nothing else showed this line" in hl and "instead of a card" in hl
       and "NOTHING FOUND" not in "\n".join(x for x in log.splitlines() if "shot 1:" in x),
       f"one plain line says so: {hl.split('shot 1: ', 1)[-1][:150]}")
    ok([u["shot"] for u in uses_of(t1) if u["slug"] == "a-hard"] == [1], "the use is recorded at once (the 30-day rule sees it)")
    ok(any(q == "trawler stormy sea" for k, q in REC if k == "search") and sum(1 for k, v in REC if k == "dl"
                                                                              and v.startswith("vtrawle")) >= 3
       and "partly" not in e1 and "yt_skipped" not in e1,
       "...after its own search ran to its end (its hits downloaded and refused: the library comes after the search and the photo "
       "step, never instead of them)")
    sl = SL.show_line("a-hard")
    ok("1 of them hard shots - nothing else showed their lines: 1" in sl and "reusing earlier clips starts at 10 videos" in sl,
       f"app.status's SMART FINDER line names it: {sl[:160]}")

    print("2. the rest of the lock holds: the first fetch's round, the redo tier")
    ok("[fetch] your library: locked - 1/10 videos in this niche" in log and "your library: 1 of" not in log,
       "the first fetch's round says 'locked' and fills nothing")
    e2 = reg.get("2") or {}
    ok(e2.get("platform") == "youtube" and not e2.get("lib") and any(q == "fishing boats harbour" for k, q in REC if k == "search"),
       f"shot 2, which the library's harbour clip WOULD fit, is searched and gets its own clip as before ({e2.get('id')})")
    project("a-redo", T1_, [(1,) + TRAWL + ("hard",)], channel="Redo Channel A", entries={"1": old_clip("oldTrawl001")})
    reg, log, err = run("a-redo", redo=[1])
    er = reg.get("1") or {}
    ok(err is None and er.get("id") == "oldTrawl001" and er.get("kept") and not er.get("lib")
       and any(q == "trawler stormy sea" for k, q in REC if k == "search") and "your library: locked" in log,
       f"a redo shot (a hard miss): the redo tier is locked (it says so), its search runs, nothing better = its old clip back - "
       f"never the library ({er.get('id')}, kept {bool(er.get('kept'))})")

    print("3. never a shot that found something: its search's clip, its photo, the closest clip")
    reg_h = jr(os.path.join(PJ, "a-hard", "sources.json"))
    ok((reg_h.get("2") or {}).get("platform") == "youtube" and not (reg_h.get("2") or {}).get("lib_hard"),
       "a shot whose search found a clip keeps it (shot 2)")
    e3 = reg_h.get("3") or {}
    ok(e3.get("platform") == "wikimedia" and e3.get("url") == "https://c.org/lighthouse.jpg" and not e3.get("lib"),
       f"a shot whose photo step found the line's photo keeps the photo - the library's lighthouse clip waits ({e3.get('title')})")
    HITS["lighthouse keeper"] = 3
    SCORE["slug"]["a-close"] = 0.004                            # (every clip it downloads shows almost nothing: the closest clip)
    project("a-close", "The lighthouse keeper looks out to sea and waits for the boats.",
            [(1, "The lighthouse keeper", "lighthouse keeper looking at the sea", ["lighthouse keeper looking sea"])],
            channel="Close Channel")
    reg, log, err = run("a-close")
    ec = reg.get("1") or {}
    ok(err is None and ec.get("platform") == "youtube" and ec.get("weak_match") and not ec.get("lib") and not uses_of(k1),
       f"the closest clip comes first (the hard shot is the last step before a card) - the library's keeper clip is never asked "
       f"({ec.get('id')}, match {ec.get('match')})")

    print("4. never a commentary video nor a GTA 6 video")
    TRAWL_0 = ("A trawler crosses", "a trawler crossing a stormy sea", ["trawler storm documentary"])   # (no hits: a commentary /
    #                                                                     GTA 6 hit would send a channel lookup - never one here)
    keep_wp = F._web_pick
    F._web_pick = lambda cx, sid, qs, say: None
    try:
        project("a-com", T1_, [(1,) + TRAWL_0], channel="Com Channel", plan_extra={"commentary": True, "any_license": True})
        reg, log, err = run("a-com")
    finally:
        F._web_pick = keep_wp
    with contextlib.redirect_stdout(io.StringIO()):
        cxc = F._setup("a-com")
    ok(err is None and F._nothing(reg.get("1")) and "[hard shot]" not in log
       and F._hard_lib(cxc, 0, cxc.plan["shots"][0], print) is None,
       "a commentary video: its line stays 'nothing found' (its footage is the work - never another video's clip); _hard_lib "
       "says no to it even after a search that ran to its end")
    from studio import gta6 as G6
    placed, keep_g6 = [], (G6.wants, G6.place)
    G6.wants = lambda slug: True
    G6.place = lambda slug, only=None, gaps=False, say=None, **k: placed.append(list(only or [])) or {}
    try:
        project("a-gta", T1_, [(1,) + TRAWL_0], channel="Gta Channel", plan_extra={"gta6": True})
        reg, log, err = run("a-gta")
        with contextlib.redirect_stdout(io.StringIO()):
            cxg = F._setup("a-gta")
        g_hard = F._hard_lib(cxg, 0, cxg.plan["shots"][0], print)
    finally:
        G6.wants, G6.place = keep_g6
    ok(err is None and F._nothing(reg.get("1")) and "[hard shot]" not in log and any("1" in [str(x) for x in p] for p in placed)
       and g_hard is None,
       f"a GTA 6 video: the line reaches the official-moment tier 'nothing found' (gta6.place only=[1]) - never the library, "
       f"even after a search that ran to its end ({placed[-1:]})")

    print("5. the 30-day rule, the kill switch, reuse off, a no-reuse request")
    project("a-30", T1_, [(1,) + TRAWL], channel="Sea Stories")
    reg, log, err = run("a-30")
    ok(err is None and F._nothing(reg.get("1")) and "[hard shot]" not in log,
       "the same channel's next video: the trawler clip was used in 'a-hard' today - never again within 30 days: a card")
    SL.add_use(t1, "a-far", "channel:far channel", "niche:boats", 1, time.time() - 10 * 86400, "kept")
    project("a-far2", T1_, [(1,) + TRAWL], channel="Far Channel")
    reg, log, err = run("a-far2")
    ok(F._nothing(reg.get("1")), "a use 10 days ago in another video of the channel: never again (the rule's 30 days)")
    project("a-other", T1_, [(1,) + TRAWL], channel="Another Channel")
    reg, log, err = run("a-other")
    ok((reg.get("1") or {}).get("lib") == t1 and (reg.get("1") or {}).get("lib_hard"),
       "...while another channel's video may take it (per channel, as every reuse path)")
    os.environ["YTA_NO_SMARTLIB"] = "1"
    try:
        project("a-kill", T1_, [(1,) + TRAWL], channel="Kill Channel")
        reg, log, err = run("a-kill")
    finally:
        os.environ.pop("YTA_NO_SMARTLIB", None)
    ok(F._nothing(reg.get("1")) and "[hard shot]" not in log, "the kill switch YTA_NO_SMARTLIB=1: no pick")
    SL.set_setting("smart_reuse", False)
    try:
        project("a-off", T1_, [(1,) + TRAWL], channel="Off Channel")
        reg, log, err = run("a-off")
    finally:
        SL.set_setting("smart_reuse", True)
    ok(F._nothing(reg.get("1")) and "[hard shot]" not in log, "the member's 'Reuse my earlier clips' off: no pick")
    project("a-noreuse", T1_, [(1,) + TRAWL], channel="NoReuse Channel", options={"no_reuse": True})
    reg, log, err = run("a-noreuse")
    ok(F._nothing(reg.get("1")) and "[hard shot]" not in log, "a request that says no reuse: no pick")
    ok(SL.reuse_ok("a-hard", hard=True) == (True, "") and SL.reuse_ok("a-hard")[0] is False
       and SL.reuse_ok("a-noreuse", hard=True) == (False, "") and SL.reuse_ok("a-com", hard=True) == (False, "")
       and SL.reuse_ok("a-gta", hard=True) == (False, ""),
       "smartlib.reuse_ok: hard=True passes the niche lock only - every ordinary caller still gets 'locked', a no-reuse / "
       "commentary / GTA 6 video no")

    print("6. the fetch's face check on the library's clip")
    HITS["old wooden pier fog"] = 3                             # (its search runs to its end: hits that show nothing of the line)
    SCORE["vid"]["voldwoo"] = 0.0
    project("a-face", "An old wooden pier in the fog creaks.", [(1, "An old wooden", "an old wooden pier in fog", ["old wooden pier fog"])],
            channel="Face Channel")
    reg, log, err = run("a-face")
    ok(err is None and F._nothing(reg.get("1")) and "a talking head (the fetch's face check)" in log and not uses_of(p1),
       f"a row whose clip shows a talking head is never taken - a card: {line_of(log, 'talking head').split('shot 1: ', 1)[-1][:110]}")

    print("7. a search that did not run to its end makes no hard shot: its reason kept, searched again first; offline: none")

    class _RtDown(F._Rt):
        def yt_down(self):
            return "bot checks on this lane"
    from app import status as ST
    uses_in = lambda slug: [u for u in uses_of(t1) + uses_of(h1) if u["slug"] == slug]
    # (a) the lanes cut its YouTube search short: 'nothing found' with its reasons - the library is not asked
    project("a-skip", T1_, [(1,) + TRAWL], channel="Skip Channel")
    o7 = io.StringIO()
    with contextlib.redirect_stdout(o7):
        cxs = F._setup("a-skip")
        es = F._do_shot(cxs, 0, cxs.plan["shots"][0], _RtDown())
    jw(os.path.join(PJ, "a-skip", "sources.json"), {"1": es})
    nl = line_of(o7.getvalue(), "[hard shot]")
    ok(F._nothing(es) and es.get("partly") and es.get("yt_skipped") and not es.get("lib") and not uses_in("a-skip")
       and F.skipped_ids("a-skip") == [1] and ST._skipped(os.path.join(PJ, "a-skip")) == ["1"]
       and "not asked yet" in nl and "did not run to its end" in nl,
       f"the lanes cut its YouTube search short: no hard shot - 'nothing found' with its reasons (partly '{es.get('partly')}', "
       f"yt_skipped '{es.get('yt_skipped')}': --retry-skipped and app.status list it), nothing copied, one line: "
       f"{nl.split('shot 1: ', 1)[-1][:110]}")
    # (b) --retry-skipped searches it again: its search runs to its end now and nothing else shows the line - the library's clip
    reg, log, err = run("a-skip", redo=F.skipped_ids("a-skip"))
    e7 = reg.get("1") or {}
    ok(err is None and any(q == "trawler stormy sea" for k, q in REC if k == "search") and e7.get("lib") == t1
       and e7.get("lib_hard") and not e7.get("yt_skipped") and not e7.get("partly") and F.skipped_ids("a-skip") == [],
       f"--retry-skipped searches it again; that search ran to its end - the hard shot's library clip ({e7.get('lib')}), no "
       f"stand-in left to retry")
    # (c) a later redo of the shot whose lanes are cut short: its library clip back - a stand-in again (yt_skipped)
    with contextlib.redirect_stdout(io.StringIO()):
        cxr = F._setup("a-skip", redo=[1])
        er7 = F._do_shot(cxr, 0, cxr.plan["shots"][0], _RtDown())
    jw(os.path.join(PJ, "a-skip", "sources.json"), {"1": er7})
    ok(isinstance(er7, dict) and er7.get("lib_hard") and er7.get("kept") and er7.get("yt_skipped")
       and F.skipped_ids("a-skip") == [1] and ST._skipped(os.path.join(PJ, "a-skip")) == ["1"] and F._weak(er7)
       and F._stand_in(er7) and not F._stand_in({"platform": "youtube", "id": "x", "lib": 3})
       and not F._weak({"platform": "youtube", "lib": 3}),
       f"a later redo whose lanes cut its search short keeps the hard shot's clip as a stand-in: yt_skipped "
       f"({(er7 or {}).get('yt_skipped')}), --retry-skipped and app.status count it; fetch._weak calls it offline-made - an "
       f"ordinary library pick neither")
    # (d) every YouTube search came back empty (YouTube may slow this PC down): the reason kept; the next plain run searches it
    project("a-empty", T1_, [(1, "A trawler crosses", "a trawler crossing a stormy sea", ["stormy crossing trawler"])],
            channel="Empty Channel")
    reg, log, err = run("a-empty")
    ee = reg.get("1") or {}
    ok(err is None and F._nothing(ee) and "came back empty" in str(ee.get("partly")) and not ee.get("lib")
       and "not asked yet" in line_of(log, "[hard shot]") and not uses_in("a-empty"),
       f"every YouTube search came back empty: no hard shot - its 'nothing found' keeps the reason ({ee.get('partly')})")
    HITS["stormy crossing trawler"] = 3                         # (YouTube answers again: hits that show nothing of the line)
    SCORE["vid"]["vstormy"] = 0.0
    reg, log, err = run("a-empty")
    ee2 = reg.get("1") or {}
    ok(err is None and any(q == "stormy crossing trawler" for k, q in REC if k == "search") and ee2.get("lib") == t1
       and ee2.get("lib_hard") and not ee2.get("partly"),
       f"the next plain run searches it again; that search runs to its end - the library's clip ({ee2.get('lib')})")
    # (e) a failed search, failed downloads: the reason kept; --retry-missing searches them again
    FAIL_Q.add("failing search")
    HITS["harbour fishing boats dock"] = 2
    FAIL_DL.add("vharbou")
    project("a-fail", T3, [(1, "A trawler crosses", "a trawler crossing a stormy sea", ["trawler failing search"]),
                           (2, "The fishing boats", "fishing boats returning to a harbour", ["harbour fishing boats dock"])],
            channel="Fail Channel")
    reg, log, err = run("a-fail")
    f1, f2 = reg.get("1") or {}, reg.get("2") or {}
    ok(err is None and F._nothing(f1) and f1.get("partly") == "a YouTube search failed" and F._nothing(f2)
       and f2.get("partly") == "a download failed" and any(k == "dl" and v.startswith("vharbou") for k, v in REC)
       and not uses_in("a-fail"),
       f"a failed search ({f1.get('partly')}), failed downloads ({f2.get('partly')}): no hard shot - each keeps its reason")
    FAIL_Q.clear()
    FAIL_DL.clear()
    HITS["trawler failing search"] = 3
    SCORE["vid"]["vharbou"] = 0.0
    reg, log, err = run("a-fail", retry=True)
    f1, f2 = reg.get("1") or {}, reg.get("2") or {}
    srch_f, dl_f = {q for k, q in REC if k == "search"}, [v for k, v in REC if k == "dl"]
    ok(err is None and "trawler failing search" in srch_f and any(v.startswith("vharbou") for v in dl_f)
       and f1.get("lib") == t1 and f1.get("lib_hard") and not f1.get("partly")
       and f2.get("lib") == h1 and f2.get("lib_hard") and not f2.get("partly"),
       f"--retry-missing searches both again (shot 1's search made again, shot 2's remembered hits downloaded again); their "
       f"searches run to their end - each its own subject's library clip ({f1.get('lib')}, {f2.get('lib')})")
    # (f) offline
    project("a-net", T1_, [(1,) + TRAWL], channel="Net Channel")
    with contextlib.redirect_stdout(io.StringIO()):
        cxn = F._setup("a-net")
    n_uses = len(uses_of(t1))
    NET[0] = False
    try:
        off = F._hard_lib(cxn, 0, cxn.plan["shots"][0], lambda m: None)
    finally:
        NET[0] = True
    on = F._hard_lib(cxn, 0, cxn.plan["shots"][0], lambda m: None)
    ok(off is None and (on or {}).get("lib") == t1 and len(uses_of(t1)) == n_uses + 1,
       "offline: no hard shot (nothing copied, no use recorded - the shot waits for the internet); online: the library's clip")

    # ================================================================ PC B: the community library on redo shots
    print("8. a redo asks the index for exactly its shots and a redo shot takes a community row before any search")
    x1, _ = add_item("a-old", 6, "cross111111", ["trawler", "crossing", "stormy", "sea"])   # (the trawler line's best row)
    rows_a, _skip_a = CL.rows_for("a-old")
    CL.LocalServer(SRV, member="member:aaa").contribute(rows_a)
    with contextlib.closing(sqlite3.connect(os.path.join(SRV, "lib.db"))) as c_:
        cid = {r[0]: r[1] for r in c_.execute("SELECT src_id, id FROM lib_items")}
    ok({"trawl111111", "cross111111", "harbr111111"} <= set(cid), f"PC A's kept clips are in the local index ({sorted(cid)})")
    SL.LIB = LIBB                                               # (PC B: its own library empty, another member)
    CL._IDENT = ident("member:bbb", "LIC-B")
    CUT_VIDS.add("cross111111")                                 # (its window has a cut in the part a trawler shot shows)
    HITS.clear()
    project("b-redo", T3, [(1,) + TRAWL + ("hard",), (2,) + FISH], channel="Redo Stories",
            entries={"1": old_clip("oldB1aaaaaa"), "2": dict(old_clip("oldB2aaaaaa"), file="media/shot_2.mp4")})
    QUERIES.clear()
    DOWNLOADS.clear()
    reg, log, err = run("b-redo", redo=[1])
    eb = reg.get("1") or {}
    ok(err is None and len(QUERIES) == 1, f"the redo asked the index for its one shot only ({len(QUERIES)} query; shot 2 is not in it)")
    ok(eb.get("community") == cid["trawl111111"] and eb.get("query") == "community" and eb.get("redo_at")
       and eb.get("file") == "media/shot_1.mp4" and not any(k == "search" for k, _ in REC),
       f"the hard-miss redo shot took a community row before any search ({eb.get('community')}, {eb.get('title')})")
    ok(DOWNLOADS == ["cross111111", "trawl111111"], f"only the rows' windows were downloaded, best first ({DOWNLOADS})")
    cl = line_of(log, f"community #{cid['trawl111111']} '")
    ok(cl and "a redo shot" in cl and "no search" in cl and "1 of 1 redo shots have clips" in log
       and "1 of 1 redo shots came from the community library" in log,
       f"plain lines say so: {cl.split('shot 1: ', 1)[-1][:140]}")
    ok((reg.get("2") or {}).get("id") == "oldB2aaaaaa", "shot 2 (not in the redo) is untouched")

    print("9. a row the shot refused before is never downloaded for it again")
    rj = rejected("b-redo")
    ok(any(r.get("shot") == "1" and r.get("community") == cid["cross111111"] and "cut" in str(r.get("reason")) for r in rj)
       and str(cid["cross111111"]) not in CL._local_bad(),
       "the cut row's verdict is THIS shot's: kept in rejected.jsonl (the fetch's reject memory) - never a mark for every shot")
    QUERIES.clear()
    DOWNLOADS.clear()
    reg, log, err = run("b-redo", redo=[1])
    eb2 = reg.get("1") or {}
    rj = rejected("b-redo")
    ok(err is None and not DOWNLOADS and eb2.get("community") == cid["trawl111111"] and eb2.get("kept")
       and any(k == "search" for k, _ in REC),
       f"the next redo of the shot: the cut row (its verdict) and the row it holds (the clip this redo replaces) are never "
       f"downloaded again - it searches as before and keeps its clip ({DOWNLOADS})")
    ok(any(r.get("shot") == "1" and r.get("community") == cid["trawl111111"] and "replaces" in str(r.get("reason")) for r in rj),
       "the clip a redo replaces is remembered for that shot too")
    rd9 = SL._Round("b-redo", os.path.join("projects", "b-redo"))
    notes = []
    CL.ask(rd9, rd9.plan["shots"][0], CL.server(), notes=notes)
    ok(any(str(cid["cross111111"]) == str(n_[0]) and "refused it before" in n_[1] for n_ in notes),
       f"`communitylib search` says why: {[n_ for n_ in notes if 'refused' in str(n_[1])][:2]}")
    project("b-review", T1_, [(1,) + TRAWL + ("hard",)], channel="Review Channel", entries={"1": old_clip("oldR1aaaaaa")})
    CL.refused({"community": cid["trawl111111"]}, "b-redo", 1, "the wrong boat")
    DOWNLOADS.clear()
    reg, log, err = run("b-review", redo=[1])
    ok(err is None and "trawl111111" not in DOWNLOADS and DOWNLOADS == ["cross111111"]
       and (reg.get("1") or {}).get("id") == "oldR1aaaaaa",
       f"a row the review refused (this PC's mark) is never offered; another video's shot still tries the cut row - the verdict "
       f"was one shot's ({DOWNLOADS})")

    print("10. a SOFT miss: only a row that shows the line better than its old clip")
    project("b-soft", T3, [(1,) + FISH + ("soft",)], channel="Soft Channel", entries={"1": old_clip("oldS1aaaaaa", match=0.95)})
    SCORE["prev"] = 0.95
    DOWNLOADS.clear()
    reg, log, err = run("b-soft", redo=[1])
    ok(err is None and not DOWNLOADS and (reg.get("1") or {}).get("id") == "oldS1aaaaaa"
       and "shows the line no better than the shot's old clip" in log,
       f"its old clip shows the line better (0.95): the harbour row (0.75) is never downloaded - the shot keeps its clip")
    project("b-soft2", T3, [(1,) + FISH + ("soft",)], channel="Soft Channel Two", entries={"1": old_clip("oldS2aaaaaa", match=0.2)})
    SCORE["prev"] = 0.2
    DOWNLOADS.clear()
    reg, log, err = run("b-soft2", redo=[1])
    SCORE["prev"] = 0.0
    ok(err is None and DOWNLOADS == ["harbr111111"] and (reg.get("1") or {}).get("community") == cid["harbr111111"],
       f"its old clip shows less (0.2): the harbour row is taken ({DOWNLOADS})")

    # ================================================================ PC A again: THE OPEN LIBRARY (its switch on)
    print("11. THE OPEN LIBRARY (YTA_SMARTLIB_OPEN=1): a strong, fresh row fills its shot before any search; a weaker one waits - "
          "the shot is searched first and the row comes back after the search (fetch._lib_after); an old one never beats the search")
    SL.LIB = LIBA                                               # (PC A's library: the trawler / keeper rows, added minutes ago)
    CL._IDENT = ident("member:aaa", "LIC-A")
    keep_need = SL.NEED
    os.environ["YTA_NO_COMMUNITYLIB"] = "1"                     # (the member's own library alone: the community has its own tests)
    os.environ["YTA_SMARTLIB_OPEN"] = "1"
    try:
        d1, _ = add_item("a-old", 7, "dunes111111", ["golden", "sand", "dunes", "dusk"])
        with SL._conn() as c_:                                  # (a row a review kept 90 days ago: never before the search)
            c_.execute("UPDATE items SET added=? WHERE id=?", (time.time() - 90 * 86400, d1))
        HITS["lighthouse keeper climbing narrow stairs"] = 3    # (its search runs to its end: hits that show nothing of the line)
        SCORE["vid"]["vlighth"] = 0.0
        HITS["golden sand dunes"] = 2                           # (today's search finds a clip that shows the line)
        SCORE["vid"]["vgolden"] = 0.5
        TO = "A trawler crosses a stormy sea. The lighthouse keeper climbs the narrow stairs. The sand dunes glow at dusk."
        RO = [(1,) + TRAWL,                                     # (trawler rows: 1.0 / 0.75, fresh - before any search)
              (2, "The lighthouse keeper", "a lighthouse keeper climbing narrow stairs",
               ["lighthouse keeper climbing narrow stairs"]),   # (the keeper row: 0.4 - weaker than a strong match)
              (3, "The sand dunes", "golden sand dunes at dusk", ["golden sand dunes"])]   # (the dunes row: 1.0, 90 days old)
        project("o-open", TO, RO, channel="Open Sea", niche="open sea")
        ok(SL.lock_status("o-open")["unlocked"] and "/10" not in SL.lock_status("o-open")["line"],
           f"the switch on: no niche lock ({SL.lock_status('o-open')['line']})")
        reg, log, err = run("o-open")
        e1, e2, e3 = (reg.get(k) or {} for k in ("1", "2", "3"))
        srch = [q for k, q in REC if k == "search"]
        ok(err is None and e1.get("lib") in (t1, x1) and not e1.get("lib_hard") and "trawler stormy sea" not in srch
           and "[fetch] your library: 1 of 3 shots (no search, no download): 1" in log
           and "2 other shot(s) with a weaker or older row are searched fresh first" in log,
           f"shot 1: a strong, fresh trawler row before any search ({e1.get('lib')}); the round left 2 shots to the search: "
           f"{line_of(log, 'your library: 1 of 3')[-150:]}")
        ok(e2.get("lib") == k1 and e2.get("lib_hard") is True and "lighthouse keeper climbing narrow stairs" in srch
           and sum(1 for k, v in REC if k == "dl" and v.startswith("vlighth")) >= 3 and "partly" not in e2,
           f"shot 2: its weaker keeper row (0.4) waited - the shot was searched first (its hits showed nothing of the line), then "
           f"the library took that row after the search ({e2.get('lib')}, lib_hard)")
        ok(not e3.get("lib") and str(e3.get("id") or "").startswith("vgolden") and "golden sand dunes" in srch
           and not [u for u in uses_of(d1) if u["slug"] == "o-open"],
           f"shot 3: the 90-day-old dunes row (1.0) never beat the search - today's clip ({e3.get('id')}, match {e3.get('match')})")
        sl11 = SL.show_line("o-open")
        ok("the open library" in sl11 and "1 of them after the search - nothing it found showed their lines" in sl11
           and "[after the search] your library #" in log and "instead of a card (the open library)" in log,
           f"app.status's SMART FINDER line: {sl11[:120]}")
        os.environ.pop("YTA_SMARTLIB_OPEN", None)               # (today's rule on the same lines: the switch off, a niche unlocked)
        SL.NEED = 0
        project("o-old", TO, RO, channel="Old Sea", niche="old sea")
        reg, log, err = run("o-old")
        srch = [q for k, q in REC if k == "search"]
        ok(err is None and (reg.get("2") or {}).get("lib") == k1 and not (reg.get("2") or {}).get("lib_hard")
           and (reg.get("3") or {}).get("lib") == d1 and not srch,
           f"the switch off, an unlocked niche: today's round fills all 3 before any search - the weak keeper row and the "
           f"90-day-old dunes row too ({[(reg.get(k) or {}).get('lib') for k in ('1', '2', '3')]}, searches: {srch})")
        SL.NEED = keep_need

        # ============================================================ 12. after the search: BEFORE the closest clip (review R1)
        print("12. THE OPEN LIBRARY after the search: a weaker / older row comes back BEFORE the closest clip (a clip the picture "
              "check refused) - never a 0.004 clip over a kept row")
        os.environ["YTA_SMARTLIB_OPEN"] = "1"
        cr1, _ = add_item("a-old", 8, "crane111111", ["old", "harbour", "crane", "rusting", "rain"])
        cr2, _ = add_item("a-old", 9, "crane222222", ["harbour", "crane"])
        with SL._conn() as c_:                                  # (cr1 kept 61 days ago: never before its search; cr2 a day ago, 0.4)
            c_.execute("UPDATE items SET added=? WHERE id=?", (time.time() - 61 * 86400, cr1))
            c_.execute("UPDATE items SET added=? WHERE id=?", (time.time() - 86400, cr2))
        TC = "The old harbour crane rusts in the rain."
        RC = [(1, "The old harbour", "old harbour crane rusting in rain", ["rusting crane rain"])]
        HITS["rusting crane rain"] = 3                          # (its search runs to its end: every clip shows almost nothing - 0.004,
        SCORE["slug"]["o-crane"] = SCORE["slug"]["o-crane-off"] = 0.004   #  the closest clip; no photo of it)
        project("o-crane", TC, RC, channel="Crane Open", niche="cranes")
        reg, log, err = run("o-crane")
        e12 = reg.get("1") or {}
        ok(err is None and e12.get("lib") == cr1 and e12.get("lib_hard") and not e12.get("weak_match")
           and "rusting crane rain" in [q for k, q in REC if k == "search"]
           and f"shot 1: your library #{cr1} waits (match 1.000, last kept 61 day(s) ago - a row kept 60+ days ago never goes "
               f"before its search)" in log
           and "instead of the closest clip (match 0.004) (the open library)" in log and "using the closest clip" not in log
           and not os.path.exists(os.path.join(PJ, "o-crane", "media", "shot_1.alt.mp4")),
           f"switch on: the 61-day-old crane row (1.0) waited for the search; the search found only 0.004 clips - the row comes "
           f"back after the photo step, before the closest clip ({e12.get('lib')}, lib_hard): "
           f"{line_of(log, '[after the search]').split('shot 1: ', 1)[-1][:120]}")
        os.environ.pop("YTA_SMARTLIB_OPEN", None)
        project("o-crane-off", TC, RC, channel="Crane Off", niche="cranes off")
        reg, log, err = run("o-crane-off")
        ok(err is None and (reg.get("1") or {}).get("weak_match") and not (reg.get("1") or {}).get("lib")
           and "using the closest clip (match 0.004)" in log,
           "the switch off (a locked niche): the closest clip, as before - the hard shot stays the last step before a card")

        # ============================================================ 13. a search cut short: the row stands in (review R6)
        print("13. THE OPEN LIBRARY when YouTube cuts the search short: the row stands in, marked for --retry-skipped - never "
              "NOTHING FOUND where a kept row shows the line")
        os.environ["YTA_SMARTLIB_OPEN"] = "1"
        FAIL_Q.add("crane failing")
        RF = [(1, "The old harbour", "old harbour crane rusting in rain", ["rusting crane failing"])]
        project("o-cut", TC, RF, channel="Cut Open", niche="cut cranes")
        reg, log, err = run("o-cut")
        e13 = reg.get("1") or {}
        ok(err is None and e13.get("lib") == cr1 and e13.get("lib_hard") and e13.get("yt_skipped") == F.CUT_SKIP
           and not F._nothing(e13) and F.skipped_ids("o-cut") == [1] and ST._skipped(os.path.join(PJ, "o-cut")) == ["1"]
           and "NOTHING FOUND" not in log and "its YouTube search did not run to its end (a YouTube search failed)" in log
           and "--retry-skipped searches it again" in log,
           f"a failed search: the row stands in (yt_skipped '{e13.get('yt_skipped')}' - --retry-skipped and app.status list it), "
           f"never 'nothing found': {line_of(log, '[after the search]').split('shot 1: ', 1)[-1][:120]}")
        FAIL_Q.discard("crane failing")
        HITS["rusting crane failing"] = 3                       # (YouTube answers again: hits that show nothing of the line)
        SCORE["vid"]["vrustin"] = 0.0
        reg, log, err = run("o-cut", redo=F.skipped_ids("o-cut"))
        e13b = reg.get("1") or {}
        ok(err is None and "rusting crane failing" in [q for k, q in REC if k == "search"] and e13b.get("lib") == cr1
           and e13b.get("lib_hard") and not e13b.get("yt_skipped") and F.skipped_ids("o-cut") == [],
           f"--retry-skipped searches it again: that search runs to its end and finds nothing better - the stand-in stays, no "
           f"longer marked ({e13b.get('lib')}, yt_skipped {e13b.get('yt_skipped')!r})")
        # (the smart-open fix review) a CUT_SKIP stand-in is no YouTube skip for the brain's Faster rule (fetch_run.json skipped_yt:
        # the lanes', a held-back HD's, an old yt-dlp's only - the switch off, such a shot is 'nothing found' and was never counted);
        # and a stand-in --retry-skipped REPLACES with a clip its search found never shipped: its use is "replaced" - the channel's
        # next video may take the row again (the 30-day rule reads it through _on_screen); a stand-in that stays keeps its pick
        FAIL_Q.add("crane flaky")
        RX = [(1, "The old harbour", "old harbour crane rusting in rain", ["rusting crane flaky"])]
        project("o-swap", TC, RX, channel="Swap Open", niche="swap cranes")
        reg, log, err = run("o-swap")
        es1 = reg.get("1") or {}
        sk13 = (jr(os.path.join(PJ, "o-swap", F.RUN_FILE)) if os.path.isfile(os.path.join(PJ, "o-swap", F.RUN_FILE)) else {})
        FAIL_Q.discard("crane flaky")
        HITS["rusting crane flaky"] = 3                         # (YouTube answers again: a clip that shows the line - 0.9)
        SCORE["vid"]["vrustin"] = 0.9
        try:
            reg, log, err = run("o-swap", redo=F.skipped_ids("o-swap"))
        finally:
            SCORE["vid"]["vrustin"] = 0.0
        es2 = reg.get("1") or {}
        how13 = [u["how"] for u in uses_of(cr1) if u["slug"] == "o-swap"]
        stay13 = [u["how"] for u in uses_of(cr1) if u["slug"] == "o-cut"]
        project("o-swap2", TC, RC, channel="Swap Open", niche="swap cranes")
        rd13 = SL._Round("o-swap2", os.path.join("projects", "o-swap2"))
        crow13 = next((r for r in rd13.rows if r["id"] == cr1), None)
        why13 = rd13.why(rd13.plan["shots"][0], crow13) if crow13 else "no row"
        ok(es1.get("lib") == cr1 and es1.get("yt_skipped") == F.CUT_SKIP and sk13.get("skipped_yt") == 0
           and err is None and not es2.get("lib") and str(es2.get("id") or "").startswith("vrustin") and how13 == ["replaced"]
           and stay13 == ["picked"] and crow13 is not None and cr1 not in rd13.recent
           and "used in another video of this channel" not in str(why13),
           f"a CUT_SKIP stand-in: fetch_run.json skipped_yt {sk13.get('skipped_yt')} (the brain stays Full); --retry-skipped found a "
           f"clip ({es2.get('id')}): the stand-in's use is {how13} - the channel's next video may take the row ({str(why13)[:80]}); "
           f"the stand-in that stayed (o-cut) keeps {stay13}")
        project("o-lanes", TC, RC, channel="Lanes Open", niche="lane cranes")
        with contextlib.redirect_stdout(io.StringIO()):
            cxl = F._setup("o-lanes")
            el = F._do_shot(cxl, 0, cxl.plan["shots"][0], _RtDown())
        ok(isinstance(el, dict) and el.get("lib") == cr1 and el.get("lib_hard") and el.get("yt_skipped")
           and el.get("yt_skipped") != F.CUT_SKIP and F._stand_in(el) and F._weak(el),
           f"the lanes cut it short (bot checks): the row stands in with the lanes' reason ({el.get('yt_skipped')}) - the switch off "
           f"keeps today's 'nothing found' with its reason (section 7)")

        # ============================================================ 14. the redo tier: the round's own gate before a redo's search
        print("14. THE OPEN LIBRARY in a redo: before its search only a strong, fresh row; a weaker / older one comes back after "
              "the redo's new search (review R3)")
        SCORE["vid"]["vrustin"] = 0.0
        project("o-redo", TC, [RC[0] + ("hard",)], channel="Redo Open", niche="redo cranes",
                entries={"1": old_clip("oldCrane001")})
        reg, log, err = run("o-redo", redo=[1])
        e14 = reg.get("1") or {}
        ok(err is None and "rusting crane rain" in [q for k, q in REC if k == "search"] and e14.get("lib") == cr1
           and e14.get("lib_hard") and f"your library #{cr2} waits" not in log
           and "this redo shot is searched fresh first" in log and "instead of its old clip (the open library)" in log,
           f"a hard-miss redo: the old crane row (61 days) waits - the redo searches first (its hits show nothing), then the row "
           f"comes back after the search ({e14.get('lib')}): {line_of(log, 'this redo shot').split('shot 1: ', 1)[-1][:110]}")
        project("o-redo2", T1_, [(1,) + TRAWL + ("hard",)], channel="Redo Open Two", niche="redo trawlers",
                entries={"1": old_clip("oldTrawl002")})
        reg, log, err = run("o-redo2", redo=[1])
        e14b = reg.get("1") or {}
        ok(err is None and e14b.get("lib") in (t1, x1) and not e14b.get("lib_hard") and not [q for k, q in REC if k == "search"]
           and "a strong, fresh match needs 0.5" in log,
           f"...a strong, fresh row (the trawler, added minutes ago) still fills a redo shot before any search ({e14b.get('lib')})")
        os.environ.pop("YTA_SMARTLIB_OPEN", None)
    finally:
        SL.NEED = keep_need
        os.environ.pop("YTA_SMARTLIB_OPEN", None)
        os.environ.pop("YTA_NO_COMMUNITYLIB", None)

    # ================================================================ 15. the community library with the open library
    print("15. the community library: other members' rows still go first (the 11-30 decision); the member's OWN old clip never "
          "comes back first through it; the 30-day rule holds across the two libraries (review R2, R5)")
    os.environ["YTA_SMARTLIB_OPEN"] = "1"
    try:
        SL.LIB = LIBB                                           # (a) PC B: no row of its own - PC A's rows are other members'
        CL._IDENT = ident("member:bbb", "LIC-B")
        HITS.pop("fishing boats harbour", None)
        DOWNLOADS.clear()
        project("b-open", T3, [(1,) + FISH, (2,) + LIGHT], channel="B Open", niche="b open")
        reg, log, err = run("b-open")
        ok(err is None and (reg.get("1") or {}).get("community") == cid["harbr111111"]
           and (reg.get("2") or {}).get("community") == cid["light111111"] and not [q for k, q in REC if k == "search"]
           and "harbr111111" in DOWNLOADS,
           f"PC B, the switch on: other members' rows go first at the floor, before any search, as before ({DOWNLOADS})")
        SL.LIB = LIBA                                           # (b) PC A: its own keeper row kept 40 days ago (0.4 for this line)
        CL._IDENT = ident("member:aaa", "LIC-A")
        with SL._conn() as c_:
            c_.execute("UPDATE items SET added=? WHERE id=?", (time.time() - 40 * 86400, k1))
        TK = "The lighthouse keeper climbs the narrow stairs."
        RK = [(1, "The lighthouse keeper", "a lighthouse keeper climbing narrow stairs", ["lighthouse keeper climbing narrow stairs"])]
        DOWNLOADS.clear()
        project("o-twin", TK, RK, channel="Twin Sea", niche="twin sea")
        reg, log, err = run("o-twin")
        et = reg.get("1") or {}
        rdt = SL._Round("o-twin", os.path.join("projects", "o-twin"))
        notes = []
        CL.ask(rdt, rdt.plan["shots"][0], CL.server(), notes=notes)
        ok(err is None and et.get("lib") == k1 and et.get("lib_hard") and not et.get("community") and "keepr111111" not in DOWNLOADS
           and "lighthouse keeper climbing narrow stairs" in [q for k, q in REC if k == "search"]
           and any(str(n_[0]) == str(cid["keepr111111"]) and f"the same clip as your library #{k1}" in n_[1]
                   and "needs 0.81" in n_[1] for n_ in notes)
           and "go on to the community library and a fresh search first" in log,
           f"PC A, the switch on: the community copy of its own 40-day-old keeper row (0.4, needs 0.81) is held to that row's bar - "
           f"the shot is searched first and its own row comes back after the search, no download ({et.get('lib')}): "
           f"{[n_[1][:90] for n_ in notes if str(n_[0]) == str(cid['keepr111111'])]}")
        os.environ.pop("YTA_SMARTLIB_OPEN", None)
        DOWNLOADS.clear()
        project("o-twin-off", TK, RK, channel="Twin Off", niche="twin off")
        reg, log, err = run("o-twin-off")
        ok(err is None and (reg.get("1") or {}).get("community") == cid["keepr111111"] and "keepr111111" in DOWNLOADS,
           "...the switch off (a locked niche): that community row goes first, as before")
        # (c) the 30-day rule across the two libraries (switch off): the trawler row was this channel's hard shot today (a-hard,
        # "Sea Stories") - its community copy never comes back to the channel the same day; and the other way round
        project("o-sea", T1_, [(1,) + TRAWL], channel="Sea Stories")
        rds = SL._Round("o-sea", os.path.join("projects", "o-sea"))
        notes = []
        CL.ask(rds, rds.plan["shots"][0], CL.server(), notes=notes)
        why_t = next((n_[1] for n_ in notes if str(n_[0]) == str(cid["trawl111111"])), "")
        ok(f"the same clip as your library #{t1}, used in another video of this channel 0 day(s) ago (a-hard)" in why_t
           and "not reused within 30 days" in why_t,
           f"a community row of the member's own trawler window, used by this channel today: the 30-day rule holds ({why_t[:110]})")
        project("o-twin-off2", TK, [(1, "The lighthouse keeper", "lighthouse keeper looking at the sea",
                                     ["lighthouse keeper looking sea"])], channel="Twin Off", niche="twin off")
        rdo = SL._Round("o-twin-off2", os.path.join("projects", "o-twin-off2"))
        krow = next((r for r in rdo.rows if r["id"] == k1), None)
        why_k = rdo.why(rdo.plan["shots"][0], krow) if krow else ""
        ok(krow is not None and f"the same clip as community #{cid['keepr111111']}, used in another video of this channel "
           f"0 day(s) ago (o-twin-off)" in str(why_k),
           f"...and the other way round: this channel took the community copy today - its own keeper row waits 30 days too "
           f"({str(why_k)[:110]})")
    finally:
        os.environ.pop("YTA_SMARTLIB_OPEN", None)
except Exception as e:                                          # noqa: BLE001 - a crash is a failed check, never a pass
    import traceback
    traceback.print_exc()
    ok(False, f"the selftest itself crashed: {type(e).__name__}: {e}")
finally:
    CL.LocalServer.query = _q0
    with contextlib.suppress(Exception):
        CL.reports_drain(5)
    os.chdir(ROOT)
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{'ALL OK' if not N['bad'] else str(N['bad']) + ' FAILED'} ({N['ok'] + N['bad']} checks)")
sys.exit(1 if N["bad"] else 0)
