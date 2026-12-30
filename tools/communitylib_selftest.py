"""Selftest: the community library (studio/communitylib.py; the owner's Worker in yta-admin owner/communitylib/ - handoff
2026-11-19-community-library, phase 1). No
network, no YouTube, no Cloudflare, no SigLIP: Smart finder's own stand-ins (a clip's "picture" = the words its fake file was made of,
the picture check = the share of the line's words it shows), two "PCs" = two library folders in a temp folder, the index = a LOCAL
store (LocalServer) or the real Worker code under node (test_worker.mjs serve, from YTA_COMMUNITY_WORKER_SRC - the owner's folder;
skipped without it). This PC's own library, feeds,
projects and licence are never read or written.

    .venv\\Scripts\\python.exe tools\\communitylib_selftest.py      -> "ALL OK (N checks)"

  SWITCH   ON since 2026-11-26 (UNLOCKED True - pinned); locked (False) = no queue, no request, no line; a tester's
           YTA_COMMUNITYLIB_UNLOCK; the kill switch wins
  ROWS     only what a review kept, from public sources, never a commentary / GTA 6 / no-reuse video, never the member's words over
           the shot, channel, project, files or uses; a channel-derived niche is never shared; `smartlib set share off` = nothing
  QUEUE    queued once (no row twice), only videos finished since the feature was on, sent in batches; a refused licence / no server
           keeps the queue
  SERVER   the LocalServer = the Worker's rules: dedup + kept_by, cc / orientation filters, 2 distinct reports hide a row, rate
           limits, purge, the heat map; the re-review's (2026-11-22): the link built from the platform + id, texts cleaned, field and
           byte limits, an atomic daily cap, 50 reports a day, the purge recounts and un-hides, paging + bulk un-hide, the served log
           pruned, more keepers rank higher
  WIRE     the Python client against the REAL Worker code (node): signed requests (the method + path signed too), a revoked licence =
           Refused, the answers, the link / texts / narration the Worker itself cleans; a dropped connection runs the section once
           more and the other sections run either way (S8)
  ROUND    a new member's FIRST video (no 10-video wait) takes the community's shots: every filter of the own library's round + the
           picture check, ONLY the window downloaded, the real frames checked again (a wrong picture = reported, the next row), a gone
           video = reported dead; sources.json "community" (never "lib"); the use counted for the 30-day rule and reported "used";
           anti-repetition + trust ranking; a commentary video takes nothing; the review's refusal reports "wrong" only for a hard
           verdict about the clip itself (re-review 5); every entry's link / title / channel / licence from the source itself
  TWOPC    two "PCs" on this PC (two libraries, one local store): A's finished video contributes, B's video in the same niche takes
           A's kept seconds - and B's next video of the same channel never shows the same seconds within 30 days
  PICTURES (phase 2) picture rows for image shots: a Commons file through the Commons API (its title from the row's page, its
           licence + author from Commons' own extmetadata), a film's frame from a 1.2 s window of its upload, an Openverse picture of
           another site's page never reaches the index (re-review 2), a deleted Commons file reported dead; the picture check on the
           real picture, the same picture never twice
  FILES    (phase 3) free-licence files on our server: only CC0 / public domain / CC BY / CC BY-SA rows (never NC, ND, standard),
           queued with their library file beside the row (never inside it), sent once the index took the row - a 720p H.264 cut of at
           most 15 s without sound / a picture of at most 1,920 px; only a member who kept the row may send it, once; another PC's
           shot takes the copy from our server (no YouTube download, no picture fetched) once an INDEPENDENT keeper's claim allows
           it and the source's own licence says so (re-review 7a); a keeper whose claim contradicts = a licence report, the file gone;
           WIRE does the same through the real Worker code (upload, the signed 10-minute link, the very bytes back)
  LANES    (phase 2) studio.fetch asks the index before the lanes (plan_round: no download) and each shot takes its rows on the lane
           that runs it (lane_take from fetch._do_shot, before any search): two lanes at once never download one row twice, a row two
           shots want goes to one of them, a lane whose YouTube is down takes no YouTube row, the 60-download cap, the round's line
           at the end (round_done); the real _do_shot returns the community shot without a search; fetch's wiring
  PRIVACY  no request body ever holds the script, the channel or the project, nor a place / species / subject from the narration
           (D28's strict default: only as whole words of the source's own title); the new code drives no browser and never uploads to
           YouTube (its only upload: a free-licence file to the community library, FILES)
  REDO     (2026-12-01) a redo's round (plan_round redo=True) asks the index for exactly its shots whatever clip they hold - never
           the row a shot holds now nor one it refused before (its own verdict at a take: rejected.jsonl, never a mark for every
           shot; `search` says why) - a verdict on the shot's WORDS (its real frames under the floor, the slide / render score)
           only while its searches are the same (the hardlib review: the review's redo rewrites them and is offered the row
           again); lane_take's bar (a redo's SOFT miss) downloads nothing under it; fetch's wiring (the redo's rows after the
           member's own library tier). The fetch itself: tools/hardlib_selftest.py
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import array, contextlib, hashlib, io, json, os, random, re, shutil, socket, sqlite3, subprocess, sys, tempfile, threading, time, types, zlib  # noqa: E402
import http.client                                              # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
with contextlib.suppress(Exception):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
TMP = tempfile.mkdtemp(prefix="communitylib_selftest_")
for k in ("YTA_PROXY", "YTA_PROXIES", "YTA_LANES_DIRECT", "YTA_MAX_LANES", "YTA_LANES_COOKIES", "YTA_FETCH_LANES", "http_proxy",
          "HTTP_PROXY", "https_proxy", "HTTPS_PROXY", "YTA_NO_SMARTLIB", "YTA_NO_GATE", "YTA_SMARTLIB_UNLOCK", "YTA_SMARTLIB_GROW",
          "YTA_SMARTLIB_NEED", "YTA_SMARTLIB_DIR", "YTA_NO_COMMUNITYLIB", "YTA_COMMUNITYLIB_UNLOCK", "YTA_COMMUNITY_DIR",
          "YTA_COMMUNITY_URL", "YTA_SMARTLIB_OPEN"):
    os.environ.pop(k, None)                                    # the member's own settings never leak into the test
os.environ.update(NO_PROXY="", no_proxy="", YTA_SOURCING_QUEUE="0", YTA_NO_POOL="1", YTA_FETCH_NO_SHEETS="1",
                  YTA_AUTOPILOT_DIR=os.path.join(TMP, "autopilot"), YTA_NO_GATE_CACHE="1", YTA_NO_AUTOPILOT="1")
os.makedirs(os.path.join(TMP, "tmp"))
tempfile.tempdir = os.path.join(TMP, "tmp")
PJ = os.path.join(TMP, "projects")
LIBA, LIBB = os.path.join(TMP, "pcA", "smart"), os.path.join(TMP, "pcB", "smart")
SRV = os.path.join(TMP, "index")
os.makedirs(PJ)
from studio import netproxy as _np0                             # noqa: E402
_np0.ENV_FILE = os.path.join(TMP, ".env")
open(_np0.ENV_FILE, "w").write("")
from studio import smartlib as SL, communitylib as CL, fetch as F, gate as G, review as RV   # noqa: E402
SHIPPED_UNLOCKED = CL.UNLOCKED           # the shipped switch - pinned in SWITCH below; every section runs with it OFF (locked) and
CL.UNLOCKED = False                      #  turns it on through the tester switch, as before the release
SL.ROOT, SL.PROJ, SL.LIB = TMP, PJ, LIBA
SL._disk_free = lambda p: 500e9
SL._spawn = lambda args, log: None
N = [0]
DAY = 86400.0
VEC = CL.EMB_DIM


def ok(cond, what):
    N[0] += 1
    print(("  ok  " if cond else "FAILED: ") + what, flush=True)
    if not cond:
        shutil.rmtree(TMP, ignore_errors=True)
        sys.exit(1)


def section(name):
    print(f"[{name}]", flush=True)


def jw(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=1)


def jr(p):
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def raises(fn, kind):
    try:
        fn()
    except kind:
        return True
    except (OSError, http.client.HTTPException):               # (D round 3, S8: a connection node dropped inside one of WIRE's
        raise                                                   #  checks runs the section once more - never a failed check)
    except Exception:                                          # noqa: BLE001
        return False
    return False


def quiet(fn, *a, **k):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        r = fn(*a, **k)
    return r, out.getvalue()


# ------------------------------------------------------------------ Smart finder's stand-ins (tools/smartlib_selftest.py's own)
CONTENT = {}                 # md5 of a fake media file -> the words it "shows"


def md5(path):
    with open(path, "rb") as fh:
        return hashlib.md5(fh.read()).hexdigest()


def words_of(text):
    return set(re.findall(r"[a-z0-9]+", str(text or "").lower())) - {"a", "an", "the", "of", "to", "in", "on", "at"}


def _slots(w):
    return [zlib.crc32(f"{w}#{k}".encode()) % VEC for k in range(3)]


def bag(words):
    v = [0.0] * VEC
    for w in sorted(words):
        for i in _slots(w):
            v[i] = 1.0
    return v


def blob(words):
    """a row's stored frames: 2 frames of the words' bag, each of unit length like the picture check's own (D round 3, finding B:
    the index and the round refuse frames that are not)"""
    v = bag(words_of(" ".join(words) if isinstance(words, (list, tuple, set)) else words))
    n = sum(x * x for x in v) ** 0.5 or 1.0
    v = [x / n for x in v]
    return array.array("f", v + v).tobytes()


def fake_score(blobs, texts):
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


class _T:                                                       # (gate.clip_emb's tensor: .tolist())
    def __init__(self, rows):
        self.rows = rows

    def tolist(self):
        return self.rows


def fake_clip_emb(path):
    ws = CONTENT.get(md5(path))
    return None if ws is None else _T([bag(ws), bag(ws)])


def _clip_text(path):
    try:
        with open(path, "rb") as fh:
            b = fh.read(4096)
    except OSError:
        return None
    return b.decode("utf-8", "replace") if b.startswith(b"CLIP ") else None


def fake_has_cut(path, need):
    return False


SL._score_rows = fake_score
CL._TEXT_VEC = fake_text_vec
G.clip_emb = fake_clip_emb
G.overlay_reason = lambda path, line_text="", owner=None: None
G.slide_reason = lambda path, line_text="": None
G.graphic_reason = lambda path, line_text="", text_only=False: None
G.file_reason = lambda path: None
G.slide_prob, G.prefetch = (lambda path, ws=None, lt="": None), (lambda path, extra=None: None)
F.has_cut = fake_has_cut

# "YouTube": a source video id -> the words its frames show; the fake download writes a fake clip of them (only the window asked)
YT, DOWNLOADS, GONE = {}, [], set()


def fake_download(vid, dest, start, dur, total):
    DOWNLOADS.append((vid, round(start, 2), round(dur, 2)))
    if vid in GONE:
        raise RuntimeError("ERROR: [youtube] " + vid + ": Video unavailable. This video has been removed by the uploader")
    with open(dest, "wb") as fh:
        fh.write(f"CLIP {vid} {start} dur={dur:.2f} {random.random()}".encode())
    CONTENT[md5(dest)] = set(YT.get(vid) or ())
    return fake_info(vid)                                       # (yt_download's own answer: the upload's yt-dlp info)


CL._DOWNLOAD = fake_download

# YouTube's own licence of an upload (D10: a Creative-Commons-only shot asks it): Creative Commons unless listed in NOT_CC
LICENCE, NOT_CC = [], set()


def fake_licence(vid, info=None):
    LICENCE.append(vid)
    return "" if vid in NOT_CC else "Creative Commons Attribution license (reuse allowed)"


CL._LICENCE = fake_licence
CL._TOLD = lambda: True                                        # (the member chose Keep sharing - re-review 4's gate)
# the upload's own details as YouTube gives them (re-review 2: a take's credits come from the source, never the index row): its
# title / channel as the member's library recorded them (YT_META), its licence as fake_licence says
YT_META, INFOS = {}, []


def fake_info(vid):
    INFOS.append(vid)
    title, chan = YT_META.get(vid) or (f"{vid} upload", "Ocean Films")
    return {"title": title, "uploader": chan, "license": None if vid in NOT_CC else "Creative Commons Attribution license (reuse allowed)"}


CL._INFO = fake_info


def W(text, step=0.4):
    return [{"w": w, "s": round(i * step, 2), "e": round(i * step + step * 0.8, 2)} for i, w in enumerate(text.split())]


def at(words, needle):
    ws = needle.split()
    return next(words[k]["s"] for k in range(len(words)) if [x["w"] for x in words[k:k + len(ws)]] == ws)


def project(slug, text, rows, subject, channel="", niche="", finished=False, plan_extra=None, options=None):
    """a project like Smart finder's selftest makes: words.json, plan.json (id, first words, must_show, queries), sources.json,
    job.json (+ out/<slug>.mp4 when finished)"""
    d = os.path.join(PJ, slug)
    os.makedirs(os.path.join(d, "media"), exist_ok=True)
    words = W(text)
    jw(os.path.join(d, "words.json"), {"duration": words[-1]["e"] + 0.5, "words": words})
    shots = []
    for k, r in enumerate(rows):
        a = at(words, r[1])
        nxt = at(words, rows[k + 1][1]) if k + 1 < len(rows) else words[-1]["e"]
        shots.append({"id": r[0], "start": a, "end": max(nxt, a + 2.0), "kind": "video", "must_show": r[2], "queries": list(r[3]),
                      "text": r[1]})
    jw(os.path.join(d, "plan.json"), dict({"subject": subject, "shots": shots, "photo_every": 0, "pool": False}, **(plan_extra or {})))
    jw(os.path.join(d, "sources.json"), {})
    o = dict({"channel": channel, "style": "documentary", "style_name": "Documentary", "runner": "claude"}, **(options or {}))
    if niche:
        o["niche"] = niche
    jw(os.path.join(d, "job.json"), {"id": slug.replace("-", ""), "slug": slug, "status": "done" if finished else "running", "options": o})
    if finished:
        f = os.path.join(d, "out", f"{slug}.mp4")
        os.makedirs(os.path.dirname(f), exist_ok=True)
        open(f, "wb").write(b"\0" * 100)
    return d


def add_item(slug, sid, vid, words, line, frm=10.0, to=16.0, platform="youtube", lic="standard", niche="niche:boats",
             chan="channel:my boats", title=None, retired=0, emb=True):
    """a row the member's own library holds after that video's review kept it (Smart finder's items table)"""
    url = f"https://www.youtube.com/watch?v={vid}" if platform in ("youtube", "youtube-frame") else (
        f"https://commons.wikimedia.org/wiki/File:{vid}.jpg" if platform == "wikimedia" else f"C:/Users/me/rushes/{vid}.mp4")
    ent = {"platform": platform, "id": vid, "title": title or " ".join(words).title() + " - Ocean Crossings", "channel": "Ocean Films",
           "url": url,
           "license": "Standard YouTube License" if lic == "standard" else "Creative Commons Attribution", "from": frm, "to": to,
           "kind": "video", "query": " ".join(words)}
    with SL._conn() as c:
        c.execute("INSERT INTO items (kind, file, bytes, w, h, dur, fps, platform, src_id, url, src_from, src_to, total, title, channel, "
                  "author, license, lic, credit, entry, subject, head, line, must_show, names, places, species, archive, match, emb, "
                  "emb_model, emb_v, dhash, pics, niche, chan, project, shot, added, last_used, uses, refused_for, retired, about) VALUES "
                  "(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                  ("video", f"clips/{slug}_{sid}.mp4", 1000, 1920, 1080, to - frm, 30.0, platform, vid, url, frm, to, 300.0,
                   ent["title"], "Ocean Films", "", ent["license"], lic, f"{ent['title']} | Ocean Films | {url}", json.dumps(ent),
                   "ocean crossings", "", line, " ".join(words), "[]", "[]", "[]", 0, 0.82, blob(words) if emb else None,
                   G.MODEL if emb else None, G._GATE_V if emb else None, None, "[]", niche, chan, slug, sid, time.time(), None, 1, "[]",
                   retired, ""))
        c.execute("INSERT OR REPLACE INTO projects (slug, niche, label, chan, finished, ingested, kept, added, known) VALUES "
                  "(?,?,?,?,?,?,?,?,?)", (slug, niche, niche, chan, time.time(), time.time(), 1, 1, 1))
    YT[vid] = set(words_of(" ".join(words)))
    YT_META[vid] = (ent["title"], "Ocean Films")


def ident(member, licence):
    return lambda: (member, "dev-" + member[-3:], licence, hashlib.sha256(("yta-checkin|TEST-CODE-" + licence).encode()).digest())


def on_pc(lib, member, licence="LIC-A"):
    SL.LIB = lib
    CL._IDENT = ident(member, licence)


def server(member):
    return CL.LocalServer(SRV, member=member)


def node_flags(node):
    """--no-warnings (node 24 says node:sqlite is experimental before READY), --experimental-sqlite where node:sqlite still needs it
    (22.5 - 22.12, 23.0 - 23.3)"""
    try:
        v = subprocess.run([node, "--version"], capture_output=True, text=True, timeout=30).stdout.strip().lstrip("v")
        major, minor = (int(x) for x in v.split(".")[:2])
    except Exception:                                          # noqa: BLE001
        return ["--no-warnings"]
    return ["--no-warnings"] + (["--experimental-sqlite"] if (major == 22 and minor < 13) or (major == 23 and minor < 4) else [])


os.chdir(TMP)                                                   # (fetch / the rounds work in projects/<slug> of this folder)
try:
    # ================================================================ SWITCH
    section("SWITCH")
    on_pc(LIBA, "member:aaa")
    project("a-trawler-1", "A trawler crosses a stormy sea at dawn. The harbour wakes up as the fishing boats return.",
            [(1, "A trawler crosses", "a trawler crossing a stormy sea", ["trawler stormy sea"]),
             (2, "The harbour wakes", "fishing boats returning to a harbour", ["fishing boats harbour"])],
            "ocean crossings", channel="My Boats", niche="boats", finished=True)
    add_item("a-trawler-1", 1, "trawl111111", ["trawler", "stormy", "sea"], "A trawler crosses a stormy sea at dawn.")
    add_item("a-trawler-1", 2, "harbr111111", ["fishing", "boats", "harbour"], "The harbour wakes up as the fishing boats return.")
    ok(SHIPPED_UNLOCKED is True, "shipped ON (UNLOCKED True): the owner's release 2026-11-26")
    ok(CL.UNLOCKED is False and not CL.active(), "locked (UNLOCKED False here): off - the checks below")
    ok(CL.queue_video("a-trawler-1") == 0 and CL.pending() == 0 and CL.server() is None and CL.fetch_round("a-trawler-1") == [],
       "off: nothing queued, no server, no round")
    _, said = quiet(CL.after_ingest, "a-trawler-1")
    ok(said == "" and not os.path.exists(CL._p("queue.jsonl")), "off: the background step says nothing and writes nothing")
    keep_told = CL._TOLD
    CL._TOLD = lambda: False
    try:
        _, said6 = quiet(SL.main, ["set", "reuse_days", "30"])
        st6 = "\n".join(CL.status_lines())
    finally:
        CL._TOLD = keep_told
    help6 = [ln for ln in (SL.__doc__ or "").splitlines() if "set share" in ln]
    ok("shar" not in said6.lower() and "wait on this PC" not in st6 and "asking" not in st6 and "nothing is shared" in st6
       and len(help6) == 1 and "nothing is shared" in help6[0] and "communit" not in (SL.__doc__ or "").splitlines()[0].lower(),
       f"D round 3, small fix 6: while the library is off `smartlib set reuse_days 30` says nothing about sharing, its status no "
       f"'they wait on this PC' and nothing about asking, smartlib's help one short line ({said6.strip()[:90]})")
    os.environ["YTA_COMMUNITYLIB_UNLOCK"] = "1"
    ok(CL.active(), "a tester's YTA_COMMUNITYLIB_UNLOCK=1 turns it on while UNLOCKED is False")
    os.environ["YTA_NO_COMMUNITYLIB"] = "1"
    ok(not CL.active() and "OFF (YTA_NO_COMMUNITYLIB=1)" in CL.status_lines()[0], "the kill switch wins")
    os.environ.pop("YTA_NO_COMMUNITYLIB")
    os.environ["YTA_COMMUNITY_DIR"] = SRV

    # ================================================================ ROWS
    section("ROWS")
    add_item("a-trawler-1", 3, "rush1111111", ["my", "own", "boat"], "My own rushes.", platform="rushes")
    add_item("a-trawler-1", 4, "noemb111111", ["dolphins"], "Dolphins jump.", emb=False)
    add_item("a-trawler-1", 5, "retir111111", ["seagull"], "A seagull.", retired=1)
    rows, skipped = CL.rows_for("a-trawler-1")
    ok([r["src_id"] for r in rows] == ["trawl111111", "harbr111111"], "only the public, embedded, live rows of the video's kept clips")
    ok(any("not a public source" in k for k in skipped) and any("embedding" in k for k in skipped) and any("retired" in k for k in skipped),
       f"the rest is left out with its reason ({sorted(skipped)})")
    dump = json.dumps(rows)
    ok("stormy sea at dawn" not in dump and "wakes up" not in dump and "my boats" not in dump.lower() and "a-trawler-1" not in dump
       and "clips/" not in dump, "no word said over the shot, no channel, no project, no file path leaves the PC")
    ok(not any(k in r for r in rows for k in CL.FORBIDDEN_KEYS), "no private field at all (line, chan, project, file, shot, uses...)")
    ok(rows[0]["niche"] == "boats" and rows[0]["orient"] == "land" and rows[0]["lic"] == "standard" and len(CL._unb64(rows[0]["vec"])) == VEC * 4,
       "a named niche, the orientation, the licence class and the frame-mean vector go with each row")
    project("a-channel-niche", "A tug pushes a barge.", [(1, "A tug pushes", "a tug pushing a barge", ["tug barge"])], "tugs",
            channel="Secret Channel", finished=True)
    add_item("a-channel-niche", 1, "tugbo111111", ["tug", "barge"], "A tug pushes a barge.", niche="channel:secret channel")
    r2, _ = CL.rows_for("a-channel-niche")
    ok(r2 and r2[0]["niche"] == "" and "secret" not in json.dumps(r2).lower(), "a niche taken from the member's channel is never shared")
    project("a-commentary", "This video reacts to a famous yacht review.", [(1, "This video reacts", "a yacht", ["yacht"])],
            "yachts", niche="boats", finished=True, plan_extra={"commentary": True})
    add_item("a-commentary", 1, "comme111111", ["yacht"], "This video reacts to a famous yacht review.")
    r3, sk3 = CL.rows_for("a-commentary")
    ok(r3 == [] and any("commentary" in k for k in sk3), "a commentary video contributes nothing (reuse_forbidden)")
    SL.set_setting("share", "off")
    ok(CL.queue_video("a-trawler-1") == 0 and CL.pending() == 0, "smartlib set share off: nothing queued")
    SL.set_setting("share", "on")

    # ================================================================ QUEUE
    section("QUEUE")
    n = CL.queue_video("a-trawler-1")
    ok(n == 2 and CL.pending() == 2, "a finished video's 2 rows queued")
    ok(CL.queue_video("a-trawler-1") == 0 and CL.pending() == 2, "queued again: no row twice")
    st = CL._state()
    ok(st.get("since") and st["videos"]["a-trawler-1"]["queued"] == 2, "the state remembers since when it is on and what each video queued")
    os.environ["YTA_COMMUNITY_DIR"] = ""
    CL._IDENT = ident("member:aaa", "LIC-A")
    os.environ["YTA_COMMUNITY_URL"] = "http://127.0.0.1:9/lib"            # (nothing listens there: the internet is "down")
    sent, said = quiet(CL.flush, say=print)
    ok(sent == 0 and CL.pending() == 2 and "wait" in said, "the server not reachable: the queue waits for the next try")
    os.environ.pop("YTA_COMMUNITY_URL")
    os.environ["YTA_COMMUNITY_DIR"] = SRV
    srvR = CL.LocalServer(SRV, member="member:rrr", revoked={"member:rrr"})
    ok(CL.flush(srv=srvR) == 0 and CL.pending() == 2 and "refused" in str(CL._state()["last_flush"]["error"]),
       "a refused licence: nothing sent, the queue kept, the reason remembered")
    ok(CL.flush() == 2 and CL.pending() == 0, "sent to the index (the local store)")
    ok(CL.queue_video("a-trawler-1") == 0, "a row sent once is never queued again")
    project("a-old-video", "An old ferry sails.", [(1, "An old ferry", "an old ferry", ["old ferry"])], "ferries", niche="boats", finished=True)
    add_item("a-old-video", 1, "ferry111111", ["old", "ferry"], "An old ferry.")
    with SL._conn() as c:
        c.execute("UPDATE projects SET finished=? WHERE slug='a-old-video'", (time.time() - 40 * DAY,))
    ok(CL.catch_up() == 0, "catch-up never queues a video finished before the feature was on (nothing from before the member was told)")

    # ================================================================ SERVER (the Worker's rules, in a folder)
    section("SERVER")
    sA, sB, sC = server("member:aaa"), server("member:bbb"), server("member:ccc")
    got = sA.query(CL._unb64(rows[0]["vec"]), "boats", "any", "land", "video", 5)
    ok(got and got[0]["src_id"] == "trawl111111" and got[0]["kept_by"] == 1 and "who" not in got[0], "the closest row first; no keeper named")
    ok(sB.contribute([rows[0]])["known"] == 1 and sA.query(CL._unb64(rows[0]["vec"]))[0]["kept_by"] == 2,
       "another member keeps the same seconds: one row, kept_by 2")
    ok(sA.query(CL._unb64(rows[0]["vec"]), lic="cc") == [] and sA.query(CL._unb64(rows[0]["vec"]), orient="port") == [],
       "a cc-only shot gets no standard-licence row; a portrait shot no landscape row")
    rid = got[0]["id"]
    ok(not sA.report(rid, "dead")["hidden"] and not sA.report(rid, "dead")["hidden"], "one member's dead reports (twice): still served")
    ok(raises(lambda: sB.report(rid, "dead"), CL.NotTaken), "D11 a report for a row the index never served to that member: refused")
    sB.query(CL._unb64(rows[0]["vec"]))
    ok(sB.report(rid, "dead")["hidden"] and all(x["id"] != rid for x in sA.query(CL._unb64(rows[0]["vec"]))),
       "a 2nd member's dead report (the row was served to them) hides it for everyone")
    ok(any(x["id"] == rid and x["flags"] == "dead" for x in sA.hidden()) and sA.unhide(rid)["ok"]
       and any(x["id"] == rid for x in sA.query(CL._unb64(rows[0]["vec"]))), "D11 the owner lists the rows reports hid, and un-hides one")
    for _ in range(3):
        sA.report(rid, "used")
    with contextlib.closing(sqlite3.connect(os.path.join(SRV, "lib.db"))) as c:   # (closed: ROUND removes the store)
        used_n = c.execute("SELECT uses FROM lib_items WHERE id=?", (rid,)).fetchone()[0]
    ok(used_n == 1, f"D11 'used' counts once per member a day ({used_n})")
    lim = CL.LocalServer(SRV, member="member:ddd")
    lim.QUERY_DAY = 2
    ok(lim.query(CL._unb64(rows[0]["vec"])) is not None and lim.query(CL._unb64(rows[0]["vec"])) is not None
       and raises(lambda: lim.query(CL._unb64(rows[0]["vec"])), CL.Limited), "a licence over its day's queries: Limited")
    ok(raises(lambda: srvR.query(CL._unb64(rows[0]["vec"])), CL.Refused), "a revoked licence asks: Refused")
    h = sA.heat()
    ok(h.get("boats", {}).get("queries", 0) == 1 and h.get("boats", {}).get("rows", 0) >= 1 and h.get("", {}).get("queries", 0) >= 3,
       f"the owner's heat map: rows + queries per niche asked ({h})")
    pr = sA.purge(CL.contributor_of("member:bbb"))
    ok(pr["rows_kept_by_others"] == 1, "purge of a revoked member: rows others kept stay")
    # the re-review's server rules (2026-11-22) - the Worker's own, in a folder
    SRVX = os.path.join(TMP, "index-rules")
    sx = CL.LocalServer(SRVX, member="member:aaa")
    evil = dict(rows[0], src_id="dQw4w9WgXcQ", url="https://evil.example/free-gift", title="Free gift\n| click | now",
                must_show="grandma waving", query="grandma farm", about="grandma", subject="grandma's farm")
    ok(sx.contribute([evil])["added"] == 1, "re-review 2: a row whose link points elsewhere is still only a row of its YouTube id")
    ex = next(x for x in sx.query(CL._unb64(evil["vec"])) if x["src_id"] == "dQw4w9WgXcQ")
    ok(ex["url"] == "https://www.youtube.com/watch?v=dQw4w9WgXcQ" and ex["title"] == "Free gift click now" and not ex["must_show"]
       and not ex["query"] and not ex["about"] and not ex["subject"],
       f"re-review 2 / 8: the index builds the link from the platform + id, cleans the title ({ex['title']!r}) and blanks the "
       f"narration itself")
    lim_rows = [dict(rows[0], src_id="plc11111111", places=[["x" * 81]]), dict(rows[0], src_id="plc22222222", places=[["a", "b", "c", "d", "e"]]),
                dict(rows[0], src_id="emb11111111", emb=rows[0]["emb"][:100] + "\n" + rows[0]["emb"][100:]),
                dict(rows[0], src_id="big11111111", credit="x" * 60000), dict(rows[0], src_id="not an id")]
    rx = sx.contribute(lim_rows)
    ok(rx["added"] == 0 and rx["skipped"] == 5, f"re-review 3: a place of 81 characters, 5 words a place, frames with a line break, a "
                                                f"60 KB row, a YouTube id that is none - all refused ({rx})")
    sr = CL.LocalServer(os.path.join(TMP, "index-rate"), member="member:aaa")
    sr.CONTRIB_DAY, got_r = 10, []

    def burst(i):
        try:
            got_r.append(sr.contribute([dict(rows[0], src_id="rt%02d%07d" % (i, k)) for k in range(3)])["added"])
        except CL.Limited:
            got_r.append(0)
    ths_r = [threading.Thread(target=burst, args=(i,)) for i in range(8)]
    for t_ in ths_r:
        t_.start()
    for t_ in ths_r:
        t_.join(60)
    with contextlib.closing(sqlite3.connect(os.path.join(TMP, "index-rate", "lib.db"))) as c:
        nr = c.execute("SELECT COUNT(*) FROM lib_items").fetchone()[0]
    ok(nr == 9 and sum(got_r) == 9, f"re-review 3: 8 requests of 3 rows at once against a day's cap of 10 - {nr} rows stored, never "
                                    f"more (the cap is one statement)")
    sx.contribute([dict(rows[0], src_id="rep%08d" % i) for i in range(3)])
    sy, sz = CL.LocalServer(SRVX, member="member:bbb"), CL.LocalServer(SRVX, member="member:ccc")
    ids_x = {x["src_id"]: x["id"] for x in sy.query(CL._unb64(rows[0]["vec"]), k=20)}
    sz.query(CL._unb64(rows[0]["vec"]), k=20)
    i1, i2, i3 = ids_x["rep00000000"], ids_x["rep00000001"], ids_x["rep00000002"]
    sy.REPORTS_DAY = 2
    sy.report(i1, "dead"), sy.report(i2, "dead")
    ok(raises(lambda: sy.report(i3, "dead"), CL.Limited) and sy.report(i3, "used")["ok"],
       "re-review 6: dead / wrong / licence / file reports are capped a member a day (50) - 'used' votes have their own count")
    sz.report(i1, "dead"), sz.report(i2, "dead")
    sx.hide(i2)
    pz = sx.purge(CL.contributor_of("member:bbb"))
    with contextlib.closing(sqlite3.connect(os.path.join(SRVX, "lib.db"))) as c:
        hid = dict(c.execute("SELECT id, hidden FROM lib_items WHERE id IN (?,?)", (i1, i2)).fetchall())
        u3 = c.execute("SELECT uses FROM lib_items WHERE id=?", (i3,)).fetchone()[0]
    ok(hid == {i1: 0, i2: 1} and u3 == 0 and pz["unhidden"] == 1 and pz["uses_removed"] == 1,
       f"re-review 6: the purge of a member whose reports hid rows counts them again - shown again under 2 reporters (never one the "
       f"owner hid), and their 'used' votes come off ({pz})")
    sd = CL.LocalServer(SRVX, member="member:ddd")
    sd.query(CL._unb64(rows[0]["vec"]), k=20)
    sd.report(i1, "dead")
    ub = sx.unhide_by(CL.contributor_of("member:ccc"))
    sx.hide(i3)
    pg1, pg2 = sx.hidden(limit=1), sx.hidden(before=i3, limit=1)
    ok(ub == {"reports_removed": 2, "unhidden": 1} and [x["id"] for x in pg1] == [i3] and [x["id"] for x in pg2] == [i2],
       f"re-review 6: the owner's bulk un-hide by reporter ({ub}) and the hidden rows a page at a time")
    with contextlib.closing(sqlite3.connect(os.path.join(SRVX, "lib.db"))) as c:
        c.execute("INSERT OR IGNORE INTO lib_served (who, item, day) VALUES ('x', 1, '2000-01-01')")
        c.execute("INSERT OR IGNORE INTO lib_used (item, who, day) VALUES (1, 'x', '2000-01-01')")
        c.commit()
    pn = sx.prune()
    with contextlib.closing(sqlite3.connect(os.path.join(SRVX, "lib.db"))) as c:
        old_left = c.execute("SELECT COUNT(*) FROM lib_served WHERE day < '2001-01-01'").fetchone()[0]
        new_left = c.execute("SELECT COUNT(*) FROM lib_served").fetchone()[0]
    ok(pn == 2 and old_left == 0 and new_left > 0, "S5: the served log and the 'used' votes are pruned - never a per-member log kept for good")
    kpt = [dict(rows[0], src_id="kptA0000000"), dict(rows[0], src_id="kptB0000000")]
    sx.contribute(kpt)
    sy.contribute(kpt[1:]), sz.contribute(kpt[1:])
    top = [x["src_id"] for x in sx.query(CL._unb64(rows[0]["vec"]), k=20)]
    ok(top[0] == "kptB0000000" and top.index("kptB0000000") < top.index("kptA0000000"),
       "S7: of rows as close as each other, the one more members kept ranks first (a one-member row never ranks as a confirmed one)")

    # D round 3, must-fix 6: a contradicting licence claim votes only from a contributor that row was SERVED to, within the day's 50
    SRVC = os.path.join(TMP, "index-contra")
    free6 = [dict(rows[0], src_id="fr%09d" % i, license="Creative Commons Attribution license (reuse allowed)", lic="cc")
             for i in range(100)]
    ok(CL.LocalServer(SRVC, member="member:aaa").contribute(free6)["added"] == 100, "the fixture: 100 free-licence rows")
    with contextlib.closing(sqlite3.connect(os.path.join(SRVC, "lib.db"))) as c:
        c.execute("UPDATE lib_items SET file_type='video/mp4', file_size=10")    # (as if each held its hosted copy)
        c.commit()
    contra6 = [dict(r_, license="Standard YouTube License", lic="standard") for r_ in free6]
    for m_ in ("member:bbb", "member:ccc"):
        CL.LocalServer(SRVC, member=m_).contribute(contra6)
    with contextlib.closing(sqlite3.connect(os.path.join(SRVC, "lib.db"))) as c:
        hid6, wr6, fs6, kb6 = c.execute("SELECT SUM(hidden), SUM(wrong_reports), SUM(file_size > 0), MIN(kept_by) FROM lib_items").fetchone()
    ok(hid6 == 0 and wr6 == 0 and fs6 == 100 and kb6 == 3,
       f"D round 3, must-fix 6: two licences never SERVED those rows contradict 100 free rows - 0 hidden, 0 votes, 0 files dropped; "
       f"both are keepers with their own claim ({hid6}, {wr6}, {fs6}, {kb6})")
    with contextlib.closing(sqlite3.connect(os.path.join(SRVC, "lib.db"))) as c:
        ids6 = [x[0] for x in c.execute("SELECT id FROM lib_items ORDER BY id")]
        for m_ in ("member:ddd", "member:eee"):                 # (both were served every row today)
            c.executemany("INSERT OR IGNORE INTO lib_served (who, item, day) VALUES (?,?,?)",
                          [(CL.contributor_of(m_), i_, time.strftime("%Y-%m-%d")) for i_ in ids6])
        c.commit()
    for m_ in ("member:ddd", "member:eee"):
        CL.LocalServer(SRVC, member=m_).contribute(contra6)
    with contextlib.closing(sqlite3.connect(os.path.join(SRVC, "lib.db"))) as c:
        per6 = dict(c.execute("SELECT who, COUNT(*) FROM lib_reports WHERE kind='wrong' GROUP BY who").fetchall())
        hid6b, fs6b = c.execute("SELECT SUM(hidden), SUM(file_size > 0) FROM lib_items").fetchone()
    ok(sorted(per6.values()) == [50, 50] and hid6b == 50 and fs6b == 50,
       f"must-fix 6: served and over the day's cap - 50 votes a licence at most ({sorted(per6.values())}): two licences hide 50 rows "
       f"a day, never 100 ({hid6b} hidden, {fs6b} files left)")
    # D round 3, finding C: a src_id is an id, never a link - every platform but YouTube is keyed by its own canonical link
    lh_ = "https://commons.wikimedia.org/wiki/File:Lighthouse.jpg"
    ot_ = "https://commons.wikimedia.org/wiki/File:Other_picture.jpg"
    pic_c = dict(rows[0], platform="wikimedia", kind="image", src_id=None, url=lh_, license="CC BY-SA 4.0", lic="cc",
                 **{"from": 0.0, "to": 0.0})
    vim_h, vim_s = (dict(rows[0], platform="vimeo", src_id="12345", url="https://vimeo.com/12345"),
                    dict(rows[0], platform="vimeo", src_id="12345", url="https://vimeo.com/999"))
    ok(CL.row_url("wikimedia", lh_, ot_) is None and CL.row_url("wikimedia", "File:Lighthouse.jpg", ot_) is None
       and CL.row_url("wikimedia", "File:Other_picture.jpg", ot_) == (ot_, "File:Other_picture.jpg")
       and CL.row_url("vimeo", "https://vimeo.com/12345", "https://vimeo.com/999") is None
       and CL.key_of(vim_s) == "vimeo|https://vimeo.com/999|10|16" and CL.key_of(pic_c) == f"wikimedia|{lh_}|0|0",
       "D round 3, finding C: a src_id holding '://' or another Commons file's title is refused; the key is the canonical link")
    SRVQ = os.path.join(TMP, "index-squat")
    sq1, sq2, sq3 = (CL.LocalServer(SRVQ, member=m_) for m_ in ("member:aaa", "member:bbb", "member:ccc"))
    r_sq = sq1.contribute([dict(pic_c, src_id=lh_, url=ot_), dict(pic_c, src_id="File:Lighthouse.jpg", url=ot_), vim_s])
    r_h1, r_h2 = sq2.contribute([pic_c, vim_h]), sq3.contribute([pic_c])
    with contextlib.closing(sqlite3.connect(os.path.join(SRVQ, "lib.db"))) as c:
        got_q = {x[0]: x[1] for x in c.execute("SELECT url, kept_by FROM lib_items")}
    ok(r_sq == {"added": 1, "known": 0, "skipped": 2} and r_h1["added"] == 2 and r_h2["known"] == 1
       and got_q == {lh_: 2, "https://vimeo.com/999": 1, "https://vimeo.com/12345": 1},
       f"finding C: the squat rows never take Lighthouse.jpg's key - its honest keepers get its own row; a Vimeo id never squats "
       f"another video's ({r_sq}, {r_h1}, {r_h2}, {got_q})")
    with sq1._c() as c:
        n_e = sq1._insert(c, CL.key_of(pic_c), CL.clean_row(pic_c)[0], int(time.time()), "x")
    ok(n_e is None, "D round 3, low e: a new key another member's request made meanwhile - ON CONFLICT DO NOTHING, never a UNIQUE error")
    # the unlock fix list's SMALL-4: Python's '$' let an id ending in a newline through (_SRC_ANY, _YT_ID and _COMMONS_PAGE end at
    # the text's very end now) and a backslash parses apart in urlsplit and the Worker's new URL() - both refused, as rowUrl does
    nl_, bs_ = chr(10), chr(92)                                  # (a newline, a backslash)
    xpage4 = "https://commons.wikimedia.org/wiki/File:X.jpg"
    mpage4 = "https://commons.m.wikimedia.org/wiki/File:X.jpg"   # (Commons' mobile host: row_url's own link differs from it)
    bsl4 = ["https://evil.example" + bs_ + "@vimeo.com/1", "https:/" + bs_ + "vimeo.com/1",
            "https://vimeo.com" + bs_ + "@evil.example/1"]       # (the 3 links urlsplit and new URL() read apart)
    bad4 = [dict(rows[0], src_id="aaaaaaaaaaa" + nl_, url="https://www.youtube.com/watch?v=aaaaaaaaaaa"),
            dict(rows[0], platform="vimeo", src_id="123456" + nl_, url="https://vimeo.com/123456"),
            dict(pic_c, platform="openverse", src_id="File:X.jpg" + nl_, url=xpage4)]
    bad4 += [dict(rows[0], platform="vimeo", src_id="1", url=u_) for u_ in bsl4]
    all4 = bad4 + [dict(pic_c, platform="openverse", src_id="File:X.jpg" + nl_, url=mpage4),
                   dict(pic_c, src_id=None, url=xpage4 + nl_),
                   dict(rows[0], platform="vimeo", src_id="123456", url="https://vimeo.com/123456")]
    SRV4 = os.path.join(TMP, "index-links")
    res4 = CL.LocalServer(SRV4, member="member:aaa").contribute(bad4)
    with contextlib.closing(sqlite3.connect(os.path.join(SRV4, "lib.db"))) as c:
        urls4 = [x[0] for x in c.execute("SELECT url FROM lib_items")]
    ok(all(CL.row_url(x["platform"], x["src_id"], x["url"]) is None for x in bad4)
       and res4 == {"added": 0, "known": 0, "skipped": 6} and not [u for u in urls4 if u.endswith(nl_) or bs_ in u]
       and CL._row_url({"platform": "wikimedia", "url": xpage4 + nl_}) == ""
       and CL.row_url("youtube", "aaaaaaaaaaa", "") == ("https://www.youtube.com/watch?v=aaaaaaaaaaa", "aaaaaaaaaaa")
       and CL.row_url("vimeo", "123456", "https://vimeo.com/123456") == ("https://vimeo.com/123456", "123456"),
       f"SMALL-4: an id ending in a newline (YouTube, Vimeo, an Openverse File: title) and the 3 backslash Vimeo links are refused, "
       f"never stored; an index row's Commons link ending in a newline is no Commons page here either ({res4}, {urls4})")
    keys4 = [CL.key_of(x) for x in all4]
    ok(keys4 == ["youtube|aaaaaaaaaaa" + nl_ + "|10|16", "vimeo|https://vimeo.com/123456|10|16", f"openverse|{xpage4}|0|0",
                 "vimeo|https://evil.example" + bs_ + "@vimeo.com/1|10|16", "vimeo|https:/" + bs_ + "vimeo.com/1|10|16",
                 "vimeo|https://vimeo.com" + bs_ + "@evil.example/1|10|16", f"openverse|{mpage4}|0|0",
                 f"wikimedia|{xpage4}{nl_}|0|0", "vimeo|https://vimeo.com/123456|10|16"],
       f"SMALL-4: the 9 crafted rows' keys - test_worker.mjs gives the Worker's keyOf the same rows and expects this list ({keys4})")
    # the unlock fix list's SMALL-5: the File:-title rule for an Openverse row of a Commons page too (its src_id becomes the
    # taker's sources.json 'id' - a wrong credit - never another file's title)
    ov5 = dict(pic_c, platform="openverse", src_id="File:Lighthouse.jpg", url=ot_)   # (its id: another file's title)
    res5 = CL.LocalServer(SRVQ, member="member:ddd").contribute([ov5])
    ok(CL.row_url("openverse", "File:Lighthouse.jpg", ot_) is None and CL.row_url("openverse", "", ot_) == (ot_, None)
       and CL.row_url("openverse", "File:Other_picture.jpg", ot_) == (ot_, "File:Other_picture.jpg")
       and res5 == {"added": 0, "known": 0, "skipped": 1},
       f"SMALL-5: an Openverse row of a Commons page whose src_id names another file is refused - empty or its own title passes "
       f"({res5})")

    # ================================================================ WIRE (the Python client -> the REAL Worker code under node)
    section("WIRE")
    node = shutil.which("node")
    wsrc = os.environ.get("YTA_COMMUNITY_WORKER_SRC") or ""
    WIRE_FAILED = []

    def wire():
        """the Python client against the Worker's own code under node - a fresh server (and store) each run"""
        with socket.socket() as so:
            so.bind(("127.0.0.1", 0))
            port = so.getsockname()[1]
        proc = subprocess.Popen([node, *node_flags(node), os.path.join(wsrc, "test_worker.mjs"), "serve", str(port)],
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=ROOT)
        try:
            line, seen = "", []
            for _ in range(40):                                 # (node 24: "ExperimentalWarning: SQLite is an experimental feature"
                line = proc.stdout.readline()                    #  came first on this pipe - the one line read was never READY)
                seen.append(line.strip())
                if not line or "READY" in line:
                    break
            ok("READY" in line, f"the Worker runs under node with its fakes ({' | '.join(x for x in seen if x)[:160]})")
            os.environ["YTA_COMMUNITY_DIR"] = ""
            os.environ["YTA_COMMUNITY_URL"] = f"http://127.0.0.1:{port}/lib"
            hs = CL.server()
            ok(isinstance(hs, CL.HttpServer), "a tester's YTA_COMMUNITY_URL: the HTTP client")
            CL._IDENT = ident("member:aaa", "LIC-A")
            res = hs.contribute(rows)
            ok(res.get("added") == 2, f"contribute through the Worker's own code: {res}")
            q = hs.query(CL._unb64(rows[1]["vec"]), "boats", "any", "land", "video", 5)
            ok(q and q[0]["src_id"] == "harbr111111" and q[0]["emb"] and "who" not in q[0], "query: the closest row, with its frames")
            ok(hs.report(q[0]["id"], "used").get("ok"), "report used")
            CL._IDENT = ident("member:rrr", "LIC-R")
            ok(raises(lambda: hs.query(CL._unb64(rows[1]["vec"])), CL.Refused), "a revoked licence through the wire: Refused (403)")
            CL._IDENT = ident("member:zzz", "LIC-A")
            ok(raises(lambda: hs.query(CL._unb64(rows[1]["vec"])), CL.Refused),
               "D2 LIC-A's own key with another member hash: Refused (the member is the licence's own, never the header alone)")
            CL._IDENT = lambda: ("member:aaa", "dev-aaa", "LIC-A", b"not the licence's key".ljust(32, b"x"))
            ok(raises(lambda: hs.query(CL._unb64(rows[1]["vec"])), CL.Refused), "a request signed with the wrong key: Refused (403)")
            CL._IDENT = ident("member:aaa", "LIC-A")
            body = json.dumps({"v": 1, "rows": rows}).encode()
            hd = CL.auth_headers(body)
            ok(set(hd) == {"x-yta-member", "x-yta-device", "x-yta-licence", "x-yta-ts", "x-yta-sig"} and len(hd["x-yta-sig"]) == 40
               and "TEST-CODE" not in json.dumps(hd), "the headers carry the check-in's identity + a signature - never the licence code")
            # phase 3 through the wire: a CC BY row's hosted clip up (the Worker's own upload / link / blob code), the very bytes back
            r_cc = dict(rows[0], src_id="wirecc11111", url="https://www.youtube.com/watch?v=wirecc11111",
                        license="Creative Commons Attribution license (reuse allowed)", lic="cc")
            ok(hs.contribute([r_cc]).get("added") == 1, "a CC BY row through the wire")
            w_src, w_up, w_back = (os.path.join(TMP, f"wire_{x}.mp4") for x in ("src", "up", "back"))
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=640x360:r=25:d=3", "-pix_fmt", "yuv420p",
                            "-c:v", "libx264", "-preset", "ultrafast", w_src], capture_output=True, timeout=300)
            CL.host_clip(w_src, w_up)
            ok(hs.upload(CL.key_of(r_cc), w_up, "video/mp4").get("stored") is True, "its hosted clip goes up (/lib/upload)")
            CL._IDENT = ident("member:bbb", "LIC-B")
            ok(hs.contribute([r_cc]).get("known") == 1, "D3 a 2nd member's review keeps the same CC BY moment")
            CL._IDENT = ident("member:aaa", "LIC-A")
            q2 = hs.query(CL._unb64(r_cc["vec"]), "", "cc", "land", "video", 5)
            row2 = next((x for x in q2 if x.get("src_id") == "wirecc11111"), {})
            f2 = row2.get("file") or {}
            ok(f2.get("type") == "video/mp4" and f2.get("sha") == CL._sha_file(w_up) and f2.get("check") == r_cc["emb"],
               f"a query's row says the index holds its file - D3: its bytes' sha256 + the frames of the keeper who did not send it")
            hs.download_file(row2["id"], w_back)
            ok(os.path.isfile(w_back) and md5(w_back) == md5(w_up), "download_file: the signed link (/lib/file -> /lib/blob) gives the very bytes")
            CL._IDENT = ident("member:ccc", "LIC-C")
            ok(raises(lambda: hs.upload(CL.key_of(r_cc), w_up, "video/mp4"), CL.NotTaken),
               "a member who never kept that row may not send its file (422 -> NotTaken, dropped - never retried)")
            CL._IDENT = ident("member:aaa", "LIC-A")
            ok(raises(lambda: hs.upload(CL.key_of(rows[0]), w_up, "video/mp4"), CL.NotTaken), "a standard-licence row: never a file on our server")
            # the re-review through the Worker's own code: the link built from the id, texts cleaned, the narration blanked (2, 8)
            bad = dict(rows[1], src_id="dQw4w9WgXcQ", url="https://evil.example/free-gift", title="Free gift\n| click | now",
                       must_show="grandma waving", query="grandma farm", about="grandma")
            ok(hs.contribute([bad]).get("added") == 1, "re-review 2: a row claiming another link is stored - never its link")
            qb = next((x for x in hs.query(CL._unb64(bad["vec"]), "", "any", "land", "video", 10) if x.get("src_id") == "dQw4w9WgXcQ"), {})
            ok(qb.get("url") == "https://www.youtube.com/watch?v=dQw4w9WgXcQ" and qb.get("title") == "Free gift click now"
               and not qb.get("must_show") and not qb.get("query") and not qb.get("about"),
               f"re-review 2 / 8: the Worker built the link from the id, cleaned the title, blanked must_show / query / about ({qb})"[:400])
            import urllib.request as _ur, urllib.error as _ue
            body_s = json.dumps({"v": 1, "vec": rows[1]["vec"]}).encode()
            hd_s = dict(CL.auth_headers(body_s, "POST", "/lib/query"), **{"content-type": "application/json"})
            try:
                _ur.urlopen(_ur.Request(f"http://127.0.0.1:{port}/lib/report", data=body_s, method="POST", headers=hd_s), timeout=20)
                code_s = 200
            except _ue.HTTPError as e:
                code_s = e.code
            ok(code_s == 403, f"S6: a signature made for /lib/query never opens /lib/report (the method + path + query are signed): {code_s}")
            # the unlock fix list's SMALL-4 / SMALL-5 through the Worker's own code (rowUrl): the LocalServer's answer, row for row
            w45 = hs.contribute(bad4 + [ov5])
            ok({k: w45.get(k) for k in ("added", "known", "skipped")} == {"added": 0, "known": 0, "skipped": 7},
               f"SMALL-4 / SMALL-5: the Worker refuses the ids ending in a newline, the 3 backslash links and an Openverse row "
               f"naming another Commons file, as the LocalServer does ({w45})")
        finally:
            proc.terminate()
            with contextlib.suppress(Exception):
                proc.wait(5)
            os.environ.pop("YTA_COMMUNITY_URL", None)
            os.environ["YTA_COMMUNITY_DIR"] = SRV
    if not node or not os.path.isfile(os.path.join(wsrc, "test_worker.mjs")):
        ok(True, "the wire test is skipped: " + ("node is not on this PC (test_worker.mjs needs node 22.5+)" if not node else
                                                 "the Worker's source is the owner's (yta-admin owner/communitylib/, never in this repo) "
                                                 "- YTA_COMMUNITY_WORKER_SRC = that folder runs it"))
    else:
        import http.client
        for attempt in (1, 2):                                  # (S8: a connection node dropped - 1 run in 3 on node 24 - runs the
            try:                                                 #  section once more; the other sections run either way)
                wire()
                WIRE_FAILED.clear()
                break
            except (OSError, http.client.HTTPException) as e:
                WIRE_FAILED[:] = [f"{type(e).__name__}: {str(e)[:120]}"]
                print(f"  WIRE run {attempt} stopped ({WIRE_FAILED[0]}) - "
                      + ("once more" if attempt == 1 else "the other sections run, the suite fails at its end"), flush=True)

    # ================================================================ ROUND (PC B: a new member's FIRST video)
    section("ROUND")
    shutil.rmtree(SRV, ignore_errors=True)
    on_pc(LIBA, "member:aaa")
    with SL._conn() as c:                                       # (a default request is Creative-Commons-only: fetch's ccq - the
        c.execute("UPDATE items SET lic='cc', license='Creative Commons Attribution license (reuse allowed)'")   # rows a CC shot may take)
    sA = server("member:aaa")
    sA.contribute(CL.rows_for("a-trawler-1")[0])               # (trawl 1, harbr 2)
    add_item("a-trawler-1", 6, "storm222222", ["trawler", "stormy", "sea", "waves"], "Waves break over the bow.", frm=30, to=37, lic="cc")
    add_item("a-trawler-1", 7, "wrong111111", ["trawler", "crossing", "stormy", "sea"], "A trawler.", frm=50, to=56, lic="cc")
    add_item("a-trawler-1", 8, "gone1111111", ["fishing", "boats", "returning", "harbour"], "Boats.", frm=5, to=11, lic="cc")
    sA.contribute([r for r in CL.rows_for("a-trawler-1")[0] if r["src_id"] in ("storm222222", "wrong111111", "gone1111111")])
    YT["wrong111111"] = {"kitten", "sofa"}                      # (its stored frames looked right; its real frames show something else)
    GONE.add("gone1111111")                                     # (the upload was removed since)
    ids_ = {r[0]: r[1] for r in sqlite3.connect(os.path.join(SRV, "lib.db")).execute("SELECT src_id, id FROM lib_items")}
    on_pc(LIBB, "member:bbb", "LIC-B")
    project("b-first-video", "A trawler crosses a stormy sea. The fishing boats return to the harbour. A lighthouse stands alone.",
            [(1, "A trawler crosses", "a trawler crossing a stormy sea", ["trawler stormy sea"]),
             (2, "The fishing boats", "fishing boats returning to a harbour", ["fishing boats harbour"]),
             (3, "A lighthouse stands", "a lighthouse alone on a rock", ["lighthouse rock"])],
            "ocean crossings", channel="Sea Stories", niche="boats")
    ok(SL.niche_count("niche:boats") < SL.NEED, "fewer than 10 finished videos in the niche: the own library's round would still wait")
    DOWNLOADS.clear()
    filled, said = quiet(CL.fetch_round, "b-first-video", say=print)
    reg = jr(os.path.join(PJ, "b-first-video", "sources.json"))
    ok(filled == [1, 2], f"the community fills shots 1 and 2 of a FIRST video (no 10-video wait): {filled}" + ("" if filled == [1, 2] else " | " + said[-1500:]))
    ok([d[0] for d in DOWNLOADS] == ["wrong111111", "gone1111111", "trawl111111", "harbr111111"],
       f"best rows first, the next row after a failure, TRIES_SHOT a shot ({[d[0] for d in DOWNLOADS]})")
    ok(all(d[2] <= 7.01 for d in DOWNLOADS), "only each row's window was downloaded (<= 7 s)")
    bad = CL._local_bad()
    ok(bad.get(str(ids_["wrong111111"])) == "wrong" and "do not show the line" in said,
       "a row whose REAL frames do not show the line: left out here and reported wrong")
    ok(bad.get(str(ids_["gone1111111"])) == "dead" and "upload is gone" in said, "a removed upload: reported dead, the next row tried")
    with sqlite3.connect(os.path.join(SRV, "lib.db")) as c:
        wr = c.execute("SELECT wrong_reports FROM lib_items WHERE id=?", (ids_["wrong111111"],)).fetchone()[0]
        dr = c.execute("SELECT dead_reports FROM lib_items WHERE id=?", (ids_["gone1111111"],)).fetchone()[0]
    ok(wr == 1 and dr == 1, "the index heard both reports (one member each: still served until a 2nd member says so)")
    ok(reg["1"]["community"] == ids_["trawl111111"] and reg["1"]["query"] == "community" and "lib" not in reg["1"]
       and reg["1"]["platform"] == "youtube" and reg["1"]["id"] == "trawl111111" and reg["1"]["file"] == "media/shot_1.mp4"
       and os.path.isfile(os.path.join(PJ, "b-first-video", "media", "shot_1.mp4")) and reg["1"]["match"] >= SL.FLOOR,
       "sources.json: the original upload's entry + \"community\" (never \"lib\"), the clip in media/, the real frames' score")
    ok("3" not in reg, "shot 3 (nothing about a lighthouse in the index): left to today's search - never a made-up shot")
    ok("came from the community library" in said and "only their seconds downloaded" in said, "the progress line says it in plain words")
    ok(not [f for f in os.listdir(os.path.join(PJ, "b-first-video", "media")) if f.startswith(".community_")],
       "no download is left behind (the failed windows were removed)")
    with SL._conn() as c:
        us = [dict(x) for x in c.execute("SELECT * FROM uses WHERE slug='b-first-video'")]
    ok(len(us) == 2 and all(u["item"] < 0 and u["how"] == "picked" and u["chan"] == "channel:sea stories" for u in us),
       "B's own library records the uses by channel (ids below zero: never one of its own rows)")
    used = sqlite3.connect(os.path.join(SRV, "lib.db")).execute("SELECT SUM(n) FROM lib_uses").fetchone()[0]
    ok(used == 2, f"the index heard 'used' once per filled shot ({used})")

    # D round 3, finding A: a row's claimed title names the subject, its source's own title does not - left out ('its source itself')
    SRVA = os.path.join(TMP, "index-claims")
    os.environ["YTA_COMMUNITY_DIR"] = SRVA
    on_pc(LIBA, "member:aaa")
    project("a-claims", "The water is calm at dawn.", [(1, "The water", "calm water at dawn", ["calm water dawn"])],
            "ocean crossings", channel="My Boats", niche="boats", finished=True)
    add_item("a-claims", 1, "claim111111", ["calm", "water", "dawn"], "The water is calm at dawn.", lic="cc")
    add_item("a-claims", 2, "honst111111", ["calm", "water", "dawn"], "The water is calm at dawn.", frm=40, to=46, lic="cc")
    add_item("a-claims", 3, "kitty111111", ["calm", "water", "dawn"], "The water is calm at dawn.", frm=70, to=76, lic="cc",
             title="Kitten Plays With Yarn")
    CL.LocalServer(SRVA, member="member:aaa").contribute(CL.rows_for("a-claims")[0])
    YT_META["claim111111"] = ("Kitten Plays With Yarn", "Cat Channel")                  # (the claim lied: its upload is a kitten's)
    YT_META["honst111111"] = ("Ocean Crossings: calm water at dawn (4K)", "Ocean Films")  # (another title - naming the subject too)
    LIBG = os.path.join(TMP, "pcG", "smart")                    # (a PC of its own: this PC's marks are by the index's row ids - one
    on_pc(LIBG, "member:ggg", "LIC-G")                          #  index in real life, several stores in this test)
    project("b-claims", "The water is calm at dawn.", [(1, "The water", "calm water at dawn", ["calm water dawn"])],
            "ocean crossings", channel="Claims Channel", niche="boats")
    DOWNLOADS.clear()
    filled_a, said_a = quiet(CL.fetch_round, "b-claims", say=print)
    reg_a = jr(os.path.join(PJ, "b-claims", "sources.json"))
    fill_a = [ln for ln in said_a.splitlines() if "community #" in ln and "left out" not in ln]
    ok(filled_a == [1] and reg_a.get("1", {}).get("id") == "honst111111" and "kitty111111" not in [d[0] for d in DOWNLOADS]
       and any("its source itself:" in ln and "a video about" in ln for ln in said_a.splitlines() if "left out" in ln),
       f"D round 3, finding A: a row whose CLAIMED title names the video's subject but whose source's own title does not is left out "
       f"('its source itself: ...') - the honest row fills the line; the row that told its real title never reached a download "
       f"({filled_a}, {[d[0] for d in DOWNLOADS]})" + ("" if filled_a == [1] else " | " + said_a[-900:]))
    ok(len(fill_a) == 1 and "Ocean Crossings: calm water at dawn" in fill_a[0] and "Calm Water Dawn" not in fill_a[0],
       f"finding A: the round's line names the source's own title, never the row's claim ({fill_a})")

    # D round 3, finding B: frames of 1e6 / 1e30 / NaN never reach the index or the picture check; unit-length crafted frames that
    # out-score every honest row cost this PC one download each at most
    SRVB = os.path.join(TMP, "index-crafted")
    os.environ["YTA_COMMUNITY_DIR"] = SRVB
    on_pc(LIBA, "member:aaa")
    shots_b = [(1, "The ropes", "ropes coiled neatly", ["ropes coiled"]), (2, "The nets", "fishing nets coming up", ["fishing nets"]),
               (3, "The lamps", "lamps glowing softly", ["lamps glowing"]), (4, "The barrels", "barrels rolling slowly", ["barrels rolling"])]
    text_b = "The ropes coil neatly. The nets come up. The lamps glow softly. The barrels roll slowly."
    project("a-crafted", text_b, shots_b, "ocean crossings", channel="My Boats", niche="boats", finished=True, plan_extra={"topic": True})
    for k_, (sid_, _, ms_, _) in enumerate(shots_b):
        add_item("a-crafted", sid_, f"hon{sid_}" + "1" * 7, ms_.split(), ms_ + ".", frm=10 + k_, to=16 + k_, lic="cc")
    honest_b = CL.rows_for("a-crafted")[0]
    u_ = [1.0 / VEC ** 0.5] * VEC
    uni_b, uvec_b = CL._b64(array.array("f", u_ + u_).tobytes()), CL._b64(array.array("f", u_).tobytes())
    nan_b = CL._b64(array.array("f", [float("nan")] * (2 * VEC)).tobytes())
    big_b = CL._b64(array.array("f", [1e6] * VEC + [-1e6] * VEC).tobytes())
    huge_b = CL._b64(array.array("f", [1e30] * (2 * VEC)).tobytes())
    bad_b = [dict(honest_b[0], src_id="badf1111111", emb=nan_b), dict(honest_b[0], src_id="badf2222222", emb=big_b),
             dict(honest_b[0], src_id="badf3333333", emb=huge_b),
             dict(honest_b[0], src_id="badf4444444", vec=CL._b64(array.array("f", [float("nan")] * VEC).tobytes()))]
    crafted_b = [dict(honest_b[0], src_id=v_, emb=uni_b, vec=uvec_b) for v_ in ("craft111111", "craft222222")]
    for v_ in ("craft111111", "craft222222"):
        YT[v_], YT_META[v_] = {"kitten"}, (honest_b[0]["title"], "Ocean Films")        # (its real frames: a kitten)
    sb_ = CL.LocalServer(SRVB, member="member:aaa")
    r_bad, r_cr, r_ho = sb_.contribute(bad_b), sb_.contribute(crafted_b), sb_.contribute(honest_b)
    ok(r_bad == {"added": 0, "known": 0, "skipped": 4} and r_cr["added"] == 2 and r_ho["added"] == 4,
       f"D round 3, finding B: the index refuses frames of NaN, 1e6 and 1e30 and a NaN mean vector - unit-length ones only "
       f"({r_bad}, {r_cr}, {r_ho})")
    # (a PC of its own: finding A's take marks its liar row 'refused' on pcG now - MUST-1 - and marks are by the index's row
    # ids: SRVA's row 1 is SRVB's row 1 too)
    on_pc(os.path.join(TMP, "pcH", "smart"), "member:ggg", "LIC-G")
    project("b-crafted", text_b, shots_b, "ocean crossings", channel="Crafted Channel", niche="boats", plan_extra={"topic": True})
    DOWNLOADS.clear()
    filled_b, said_b = quiet(CL.fetch_round, "b-crafted", say=print)
    cnt_b = {v_: sum(1 for d in DOWNLOADS if d[0] == v_) for v_ in ("craft111111", "craft222222")}
    diag_b = ""
    if filled_b != [2, 3, 4]:                                   # (why a shot had no row: the round's own notes)
        rdd_ = SL._Round("b-crafted", os.path.join("projects", "b-crafted"))
        for s_ in rdd_.plan["shots"]:
            nt_ = []
            CL.ask(rdd_, s_, CL.LocalServer(SRVB, member="member:ggg"), notes=nt_)
            diag_b += f" | shot {s_['id']}: {nt_[:6]}"
    ok(cnt_b == {"craft111111": 1, "craft222222": 1} and filled_b == [2, 3, 4]
       and all(CL._local_bad().get(str(x["id"])) == "wrong" for x in CL.LocalServer(SRVB, member="member:ggg").query(CL._unb64(uvec_b), k=20)
               if x["src_id"] in cnt_b),
       f"finding B: 2 crafted rows of unit length that score 1.0 on every line - each downloaded ONCE (reported wrong on shot 1), "
       f"never again on shots 2-4: the honest rows fill them (before: 8 downloads, 0 shots) ({cnt_b}, {filled_b})"
       + ("" if filled_b == [2, 3, 4] else " | " + said_b[-900:] + diag_b))

    class _Served:                                              # an index that serves whatever rows it is given
        def __init__(self, rows_):
            self.rows_ = rows_

        def query(self, *a, **k):
            return [dict(x) for x in self.rows_]

        def report(self, rid, kind):
            return {"ok": True}
    rdb_ = SL._Round("b-crafted", os.path.join("projects", "b-crafted"))
    one_b = next(x for x in CL.LocalServer(SRVB, member="member:ggg").query(CL._TEXT_VEC(["ropes coiled neatly"]), k=20)
                 if x["src_id"] == "hon11111111")
    notes_b = []
    gb_ = CL.ask(rdb_, rdb_.plan["shots"][0], _Served([dict(one_b, id=990601, emb=nan_b), dict(one_b, id=990602, emb=big_b),
                                                        dict(one_b, id=990603, emb=huge_b)]), notes=notes_b)
    keep_sr = SL._score_rows
    SL._score_rows = lambda blobs, texts: [float("nan")] * len(blobs)
    try:
        gn_ = CL.ask(rdb_, rdb_.plan["shots"][0], _Served([dict(one_b, id=990604)]))
    finally:
        SL._score_rows = keep_sr
    ok(gb_ == [] and all(CL._local_bad().get(str(i_)) == "unreadable" for i_ in (990601, 990602, 990603)) and gn_ == [],
       f"finding B: an index that serves such frames anyway - this PC leaves them out ('unreadable'), and a NaN score never passes "
       f"the floor ({notes_b[:3]})")
    # the unlock fix list's MUST-1: rows whose CLAIMED title names the video's subject, whose real upload's title does not and
    # whose real frames pass the picture check - their source's own words refuse them (_again) in this subject-locked video (no
    # "topic": a topic explainer has no subject lock): marked 'refused' and reported 'wrong' at their first download, never
    # downloaded again for shots 2-4 (before: no mark, no report - 8 downloads, 0 shots)
    SRVL = os.path.join(TMP, "index-liars")
    os.environ["YTA_COMMUNITY_DIR"] = SRVL
    liars_l = ("liar1111111", "liar2222222")
    all_l = words_of(" ".join(f"{t_} {ms_} {' '.join(q_)}" for _, t_, ms_, q_ in shots_b))
    for v_ in liars_l:
        YT[v_], YT_META[v_] = set(all_l), ("Kitten Plays With Yarn", "Cat Channel")   # (real frames: every line's words)
    sl_ = CL.LocalServer(SRVL, member="member:aaa")              # (the liar rows first: the lower ids - a tie ranks them first)
    r_li = sl_.contribute([dict(honest_b[0], src_id=v_, emb=uni_b, vec=uvec_b) for v_ in liars_l])
    r_ho2 = sl_.contribute(honest_b)
    with contextlib.closing(sqlite3.connect(os.path.join(SRVL, "lib.db"))) as c:
        ids_l = {x[0]: x[1] for x in c.execute("SELECT src_id, id FROM lib_items")}
    on_pc(os.path.join(TMP, "pcL", "smart"), "member:lll", "LIC-L")
    project("b-liars", text_b, shots_b, "ocean crossings", channel="Liars Channel", niche="boats")
    DOWNLOADS.clear()
    filled_l, said_l = quiet(CL.fetch_round, "b-liars", say=print)
    cnt_l = {v_: sum(1 for d in DOWNLOADS if d[0] == v_) for v_ in liars_l}
    with contextlib.closing(sqlite3.connect(os.path.join(SRVL, "lib.db"))) as c:
        wr_l = dict(c.execute("SELECT src_id, wrong_reports FROM lib_items WHERE src_id IN (?,?)", liars_l).fetchall())
    bad_l = CL._local_bad()
    ok(r_li["added"] == 2 and r_ho2["added"] == 4 and cnt_l == {v_: 1 for v_ in liars_l} and filled_l == [2, 3, 4]
       and all(bad_l.get(str(ids_l[v_])) == "refused" for v_ in liars_l) and wr_l == {v_: 1 for v_ in liars_l}
       and sum(1 for ln in said_l.splitlines() if "left out - its source itself:" in ln) == 2,
       f"MUST-1: 2 rows whose claimed title names the subject and whose real upload's does not (real frames that pass) - each "
       f"downloaded ONCE, marked 'refused' and reported 'wrong' on shot 1, never again on shots 2-4: the honest rows fill them "
       f"({cnt_l}, {filled_l}, {[bad_l.get(str(ids_l.get(v_))) for v_ in liars_l]}, {wr_l})"
       + ("" if filled_l == [2, 3, 4] else " | " + said_l[-900:]))
    on_pc(LIBB, "member:bbb", "LIC-B")
    os.environ["YTA_COMMUNITY_DIR"] = SRV

    # ================================================================ RANK (anti-repetition + trust)
    section("RANK")
    project("b-rank", "A trawler crosses a stormy sea.", [(1, "A trawler crosses", "a trawler crossing a stormy sea", ["trawler stormy sea"])],
            "ocean crossings", channel="Rank Channel", niche="boats")
    rd = SL._Round("b-rank", os.path.join("projects", "b-rank"))
    got = CL.ask(rd, rd.plan["shots"][0], server("member:bbb"))
    ids = {r["src_id"]: (rank, v) for rank, v, r in got}
    ok("trawl111111" in ids and "storm222222" in ids and "wrong111111" not in ids,
       "another channel of B: both trawler rows pass the round's filters + the picture check; the wrong one stays out on this PC")
    with sqlite3.connect(os.path.join(SRV, "lib.db")) as c:
        c.execute("INSERT OR REPLACE INTO lib_uses (item, day, n) VALUES (?,?,?)", (ids_["trawl111111"], time.strftime("%Y-%m-%d"), 10))
    got2 = CL.ask(rd, rd.plan["shots"][0], server("member:bbb"))
    r_tr = next((rank for rank, v, r in got2 if r["src_id"] == "trawl111111"), None)
    ok(r_tr is not None and r_tr < ids["trawl111111"][0] - 0.04, "a row many channels used this month ranks lower (anti-repetition)")
    on_pc(LIBA, "member:aaa")
    storm_row = [r for r in CL.rows_for("a-trawler-1")[0] if r["src_id"] == "storm222222"]
    on_pc(LIBB, "member:bbb", "LIC-B")
    server("member:ccc").contribute(storm_row)
    got3 = CL.ask(rd, rd.plan["shots"][0], server("member:bbb"))
    r_st = next(rank for rank, v, r in got3 if r["src_id"] == "storm222222")
    ok(r_st > ids["storm222222"][0], "a row more members kept ranks higher (trust)")

    # ================================================================ TWOPC (two libraries, one local store, the 30-day rule)
    section("TWOPC")
    used_b1 = {e["community"] for e in jr(os.path.join(PJ, "b-first-video", "sources.json")).values()}
    project("b-second-video", "A trawler crosses a stormy sea.", [(1, "A trawler crosses", "a trawler crossing a stormy sea", ["trawler stormy sea"])],
            "ocean crossings", channel="Sea Stories", niche="boats")
    rd2 = SL._Round("b-second-video", os.path.join("projects", "b-second-video"))
    got4 = CL.ask(rd2, rd2.plan["shots"][0], server("member:bbb"))
    ok(got4 and all(r["community"] not in used_b1 for _, _, r in got4),
       "B's next video of the SAME channel never shows the seconds B's first video showed (the 30-day rule, by channel)")
    project("b-other-channel", "A trawler crosses a stormy sea.", [(1, "A trawler crosses", "a trawler crossing a stormy sea", ["trawler stormy sea"])],
            "ocean crossings", channel="Another Channel", niche="boats")
    rd3 = SL._Round("b-other-channel", os.path.join("projects", "b-other-channel"))
    got5 = CL.ask(rd3, rd3.plan["shots"][0], server("member:bbb"))
    ok(ids_["trawl111111"] in {r["community"] for _, _, r in got5}, "another channel of B may use them (per channel, as the own library)")
    t0 = time.time()
    DOWNLOADS.clear()
    filled2, said2 = quiet(CL.fetch_round, "b-second-video", say=print)
    ok(filled2 == [1] and [d[0] for d in DOWNLOADS] == ["storm222222"],
       f"B's 2nd video: its shot filled from ANOTHER row, one window downloaded ({filled2}, {DOWNLOADS})")
    ok(time.time() - t0 < 20, "no search: one download per filled shot")

    # ================================================================ REVIEW (a refused community shot) + a commentary video
    section("REVIEW")
    reg_b1 = jr(os.path.join(PJ, "b-first-video", "sources.json"))
    e1, e2r = reg_b1["1"], reg_b1["2"]
    RV._lib_refused("b-first-video", {"id": 1}, e1, "the wrong boat")
    RV._lib_refused("b-first-video", {"id": 2}, e2r,
                    "another channel's logo / watermark burnt in (corner at 12,8 90x40 of 640 px, strokes 0.31)")
    with sqlite3.connect(os.path.join(SRV, "lib.db")) as c:
        w1 = c.execute("SELECT wrong_reports FROM lib_items WHERE id=?", (e1["community"],)).fetchone()[0]
        w2 = c.execute("SELECT wrong_reports FROM lib_items WHERE id=?", (e2r["community"],)).fetchone()[0]
    ok(CL._local_bad().get(str(e1["community"])) == "refused" and w1 == 0,
       "re-review 5: a soft refusal ('the wrong boat' - another member's line may fit it): this PC never offers that row again, the "
       "index hears nothing")
    ok(CL._local_bad().get(str(e2r["community"])) == "wrong" and w2 == 1,
       "re-review 5: a hard verdict about the clip itself (another channel's logo burnt in): left out here AND reported 'wrong'")
    project("b-commentary", "A trawler crosses a stormy sea.", [(1, "A trawler crosses", "a trawler", ["trawler stormy sea"])],
            "trawlers", niche="boats", plan_extra={"commentary": True})
    ok(CL.fetch_round("b-commentary", say=lambda m: None) == [], "a commentary video takes nothing from the community")

    # ================================================================ PICTURES (phase 2)
    section("PICTURES")
    from PIL import Image
    seed = [0]

    def make_pic(path, words):
        seed[0] += 1
        im = Image.new("RGB", (96, 64), ((seed[0] * 37) % 256, (seed[0] * 91) % 256, (seed[0] * 53) % 256))
        for k in range(12):
            im.putpixel(((seed[0] * 7 + k * 5) % 96, (k * 11) % 64), (255, 255, 255))
        im.save(path, "JPEG", quality=92)
        CONTENT[md5(path)] = set(words_of(" ".join(words) if isinstance(words, (list, tuple, set)) else words))

    COMMONS, PIC_GETS, PIC_WORDS, COMMONS_LIC = [], [], {}, {}

    def fake_commons(title):                                     # (one Commons API answer: the file + its own extmetadata)
        COMMONS.append(title)
        if "Deleted" in title:
            raise CL.Gone(f"the Commons file {title} was deleted")
        return {"file": "https://upload.wikimedia.invalid/" + title.replace(" ", "_"), "title": title,
                "license": COMMONS_LIC.get(title, "CC BY-SA 4.0"), "author": "A. Photographer"}

    def fake_pic_get(url, dest):
        PIC_GETS.append(url)
        make_pic(dest, PIC_WORDS.get(url.rsplit("/", 1)[-1], ()))

    def fake_first_frame(src, dest):                             # (the window's frame: the words of the upload it came from)
        vid = _clip_text(src).split()[1]
        make_pic(dest, YT.get(vid) or ())

    CL._COMMONS, CL._PIC_GET, real_first = fake_commons, fake_pic_get, CL._first_frame
    CL._first_frame = fake_first_frame

    def add_pic(slug, sid, name, words, platform="wikimedia", page=None, vid=None, frm=0.0, lic="cc", license="CC BY-SA 4.0"):
        """a picture Smart finder's library holds after that video's review kept it"""
        page = page or (f"https://commons.wikimedia.org/wiki/File:{name}" if platform == "wikimedia" else
                        f"https://www.youtube.com/watch?v={vid}" if platform == "youtube-frame" else f"https://www.flickr.com/photos/x/{name}")
        ent = {"platform": platform, "id": vid, "title": name.replace("_", " "), "channel": "", "author": "A. Photographer", "url": page,
               "license": license, "from": frm, "to": frm, "kind": "image", "query": " ".join(words)}
        with SL._conn() as c:
            c.execute("INSERT INTO items (kind, file, bytes, w, h, dur, fps, platform, src_id, url, src_from, src_to, total, title, "
                      "channel, author, license, lic, credit, entry, subject, head, line, must_show, names, places, species, archive, "
                      "match, emb, emb_model, emb_v, dhash, pics, niche, chan, project, shot, added, last_used, uses, refused_for, "
                      "retired, about) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                      ("image", f"images/{slug}_{sid}.jpg", 1000, 2560, 1707, 0.0, 0.0, platform, vid, page, frm, frm, 600.0 if vid else 0.0,
                       ent["title"], "", "A. Photographer", license, lic, f"{ent['title']} | A. Photographer | {page}",
                       json.dumps(ent), "ocean crossings", "", "a line", " ".join(words), "[]", "[]", "[]", 0, 0.8, blob(words), G.MODEL,
                       G._GATE_V, None, "[]", "niche:boats", "channel:my boats", slug, sid, time.time(), None, 1, "[]", 0, ""))
            c.execute("INSERT OR REPLACE INTO projects (slug, niche, label, chan, finished, ingested, kept, added, known) VALUES "
                      "(?,?,?,?,?,?,?,?,?)", (slug, "niche:boats", "niche:boats", "channel:my boats", time.time(), time.time(), 1, 1, 1))
    shutil.rmtree(SRV, ignore_errors=True)
    on_pc(LIBA, "member:aaa")
    add_pic("a-pics", 1, "Lighthouse_on_a_rock.jpg", ["lighthouse", "alone", "rock"])
    add_pic("a-pics", 2, "Old_wooden_dory.jpg", ["old", "wooden", "dory", "beach"], platform="openverse")
    add_pic("a-pics", 3, "", ["captain", "wheelhouse", "night"], platform="youtube-frame", vid="frame111111", frm=42.0)
    add_pic("a-pics", 4, "Deleted_harbour_map.jpg", ["harbour", "chart", "map"])
    YT["frame111111"] = words_of("captain wheelhouse night")
    PIC_WORDS["File:Lighthouse_on_a_rock.jpg"] = ["lighthouse", "alone", "rock"]
    rows_a = [r for r in CL.rows_for("a-pics")[0] if r["kind"] == "image"]
    ok(len(rows_a) == 4 and {r["platform"] for r in rows_a} == {"wikimedia", "openverse", "youtube-frame"},
       f"A's kept pictures are rows too: Commons, Openverse, a film's frame ({len(rows_a)})")
    res_a = server("member:aaa").contribute(rows_a)
    ok(res_a == {"added": 3, "known": 0, "skipped": 1},
       f"re-review 2: the Openverse picture of another site's page never reaches the index - its link is not its platform's own ({res_a})")
    on_pc(LIBB, "member:bbb", "LIC-B")
    project("b-pics", "A lighthouse stands alone on its rock. An old wooden dory lies on the beach. The captain steers at night. "
            "The old harbour chart shows the way.",
            [(1, "A lighthouse stands", "a lighthouse alone on a rock", ["lighthouse rock"]),
             (2, "An old wooden", "an old wooden dory on a beach", ["wooden dory beach"]),
             (3, "The captain steers", "a captain in the wheelhouse at night", ["captain wheelhouse night"]),
             (4, "The old harbour", "an old harbour chart map", ["harbour chart map"])],
            "ocean crossings", channel="Picture Channel", niche="boats", plan_extra={"topic": True})   # (a topic video: no subject
#                                            lock - D28's strict default: these pictures' own titles never name "ocean crossings")
    pp = os.path.join(PJ, "b-pics", "plan.json")
    pl = jr(pp)
    for s in pl["shots"]:
        s["kind"] = "image"
    jw(pp, pl)
    DOWNLOADS.clear()
    filled_p, said_p = quiet(CL.fetch_round, "b-pics", say=print)
    reg_p = jr(os.path.join(PJ, "b-pics", "sources.json"))
    ok(filled_p == [1, 3], f"image shots take pictures from the index: the Commons one and the film's frame ({filled_p})"
       + ("" if filled_p == [1, 3] else " | " + said_p[-1200:]))
    e1p = reg_p.get("1") or {}
    ok(COMMONS[:1] == ["File:Lighthouse on a rock.jpg"] and PIC_GETS[:1] == ["https://upload.wikimedia.invalid/File:Lighthouse_on_a_rock.jpg"]
       and e1p.get("file") == "media/shot_1.jpg" and e1p.get("kind") == "image" and e1p.get("platform") == "wikimedia"
       and e1p.get("license") == "CC BY-SA 4.0" and e1p.get("author") == "A. Photographer" and e1p.get("query") == "community"
       and e1p.get("from") == 0 and os.path.isfile(os.path.join(PJ, "b-pics", "media", "shot_1.jpg")) and e1p.get("match", 0) >= SL.FLOOR,
       "a Commons picture: its file through the Commons API (the title from its page), the picture check on it, the licence + author "
       "from Commons' own extmetadata (re-review 2)")
    e3p = reg_p.get("3") or {}
    ok(DOWNLOADS == [("frame111111", 42.0, CL.FRAME_S)] and e3p.get("platform") == "youtube-frame" and e3p.get("pool") is True
       and e3p.get("file") == "media/shot_3.jpg" and e3p.get("community"),
       f"a film's frame: only a {CL.FRAME_S} s window of its upload from that second, its first frame ({DOWNLOADS})")
    ok(e3p.get("from") == 42.0 and e3p.get("to") == 42.0 and e1p.get("from") == 0 and e1p.get("to") == 0,
       f"...its entry keeps the frame's second, as every frame entry (from / to {e3p.get('from')} / {e3p.get('to')}: the 30-day "
       f"rule's twin of the member's own row of that frame - the smart-open fix review); a Commons picture's stays 0")
    ov = CL.as_row({"id": 990777, "platform": "openverse", "kind": "image", "url": "https://openverse.org/image/abc"})
    ok("2" not in reg_p and "not known here" not in said_p and not CL._takeable(ov),
       "an Openverse picture with no Commons page and no hosted copy: never a try spent (D27) - and the index never even holds one "
       "of another site's page")
    bad_p = CL._local_bad()
    with sqlite3.connect(os.path.join(SRV, "lib.db")) as c:
        id_del, dr_del = c.execute("SELECT id, dead_reports FROM lib_items WHERE url LIKE '%Deleted_harbour_map%'").fetchone()
    ok("4" not in reg_p and "gone" in said_p and bad_p.get(str(id_del)) == "dead" and dr_del == 1,
       "a deleted Commons file: left out here and reported dead (the index heard it), the shot searches as before")
    ok(not [f for f in os.listdir(os.path.join(PJ, "b-pics", "media")) if f.startswith(".community_")],
       "no picture / window left behind")
    mp4 = os.path.join(TMP, "frame_src.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x305070:s=320x180:d=1.2", "-pix_fmt", "yuv420p",
                    "-c:v", "libx264", mp4], capture_output=True, timeout=120)
    jpg = os.path.join(TMP, "frame_src.jpg")
    with contextlib.suppress(Exception):
        real_first(mp4, jpg)
    sz = Image.open(jpg).size if os.path.isfile(jpg) else None
    ok(sz == (320, 180), f"the real frame grab (PyAV, no ffmpeg run): the window's first picture at its own size ({sz})")
    CL._first_frame = real_first

    # ================================================================ LANES (phase 2: the round's downloads on the download lanes)
    section("LANES")
    LIBC = os.path.join(TMP, "pcC", "smart")
    SRV2 = os.path.join(TMP, "index-lanes")                      # (a store of its own: Windows keeps the first one's lib.db open)
    os.environ["YTA_COMMUNITY_DIR"] = SRV2
    on_pc(LIBA, "member:aaa")
    sA2 = CL.LocalServer(SRV2, member="member:aaa")
    sA2.contribute([r for r in CL.rows_for("a-trawler-1")[0] if r["src_id"] in ("trawl111111", "storm222222", "harbr111111")])
    on_pc(LIBC, "member:ccc", "LIC-C")
    project("c-lanes", "A trawler crosses a stormy sea. The fishing boats return to the harbour. A lighthouse stands alone. "
            "The trawler fights the stormy sea.",
            [(1, "A trawler crosses", "a trawler crossing a stormy sea", ["trawler stormy sea"]),
             (2, "The fishing boats", "fishing boats returning to a harbour", ["fishing boats harbour"]),
             (3, "A lighthouse stands", "a lighthouse alone on a rock", ["lighthouse rock"]),
             (4, "The trawler fights", "a trawler crossing a stormy sea", ["trawler stormy sea"])],
            "ocean crossings", channel="Lane Channel", niche="boats")
    DOWNLOADS.clear()
    n_pl, said_pl = quiet(CL.plan_round, "c-lanes", say=print)
    ok(n_pl == 3 and not DOWNLOADS and CL.planned("c-lanes", 1) and CL.planned("c-lanes", 4) and not CL.planned("c-lanes", 3)
       and "on its download lane before any search" in said_pl,
       f"plan_round asks the index for every shot before the lanes - no download there ({n_pl} shots with rows, {DOWNLOADS})")
    root_c = os.path.join("projects", "c-lanes")
    plan_c, reg_c = jr(os.path.join(root_c, "plan.json")), {}
    cx = types.SimpleNamespace(slug="c-lanes", media=os.path.join(root_c, "media"),
                               claims=F.Claims(reg_c, {str(s["id"]): s.get("start", 0) for s in plan_c["shots"]}, root=root_c))
    got_l, lines_l = {}, []

    def lane(sids):
        for sid in sids:
            sh = next(s for s in plan_c["shots"] if s["id"] == sid)
            got_l[sid] = CL.lane_take(cx, 0, sh, None, lambda m, sid=sid: lines_l.append(f"shot {sid}: {m}"))
    ths = [threading.Thread(target=lane, args=([1, 2],)), threading.Thread(target=lane, args=([4, 3],))]
    for t in ths:
        t.start()
    for t in ths:
        t.join(60)
    took = {sid: (e or {}).get("community") for sid, e in got_l.items()}
    ok(got_l.get(1) and got_l.get(2) and got_l.get(4) and got_l.get(3) is None and len({took[1], took[2], took[4]}) == 3,
       f"two lanes at once: shots 1, 2 and 4 take their rows, never one row twice; the lighthouse shot searches ({took})")
    ok(sorted(d[0] for d in DOWNLOADS) == sorted(["trawl111111", "harbr111111", "storm222222"]) and len(DOWNLOADS) == 3,
       f"each row downloaded once, only its window - shots 1 and 4 wanted the same rows, one of them took the next ({DOWNLOADS})")
    ok(all(os.path.isfile(os.path.join(root_c, "media", f"shot_{k}.mp4")) for k in (1, 2, 4)), "each lane's shot landed in media/")
    ok(any(re.search(r"^shot [14]: community #\d+ not tried - (shot [14] of this video took it|another lane is trying it)", x)
           for x in lines_l),
       "the shot that found its best row taken says so (the real test's 4th shot with rows said nothing)")
    pl_c = CL._PLANS["c-lanes"]
    ok(pl_c.tries == 3 and sorted(pl_c.filled) == ["1", "2", "4"], f"the plan counts the lanes' tries ({pl_c.tries})")

    class _RtDown:
        def yt_down(self):
            return "bot checks on this lane"
    project("c-lanes-2", "A trawler crosses a stormy sea.", [(1, "A trawler crosses", "a trawler crossing a stormy sea",
            ["trawler stormy sea"])], "ocean crossings", channel="Lane Channel Two", niche="boats")
    CL.plan_round("c-lanes-2", say=lambda m: None)
    root_c2 = os.path.join("projects", "c-lanes-2")
    plan_c2 = jr(os.path.join(root_c2, "plan.json"))
    cx2 = types.SimpleNamespace(slug="c-lanes-2", media=os.path.join(root_c2, "media"),
                                claims=F.Claims({}, {"1": plan_c2["shots"][0]["start"]}, root=root_c2))
    DOWNLOADS.clear()
    l2 = []
    e_down = CL.lane_take(cx2, 0, plan_c2["shots"][0], _RtDown(), l2.append)
    ok(e_down is None and not DOWNLOADS and CL._PLANS["c-lanes-2"].tries == 0 and any("YouTube is out for this lane" in x for x in l2),
       "a lane whose YouTube is down takes no YouTube row (and spends none of the shot's tries) - another lane / the search")
    keep_max = CL.ROUND_MAX
    CL.ROUND_MAX = 0
    try:
        ok(CL.lane_take(cx2, 0, plan_c2["shots"][0], None, l2.append) is None and not DOWNLOADS
           and any("community downloads are used" in x for x in l2), "the video's download cap holds on the lanes (and says so)")
    finally:
        CL.ROUND_MAX = keep_max
    done_ids, said_done = quiet(CL.round_done, "c-lanes", say=print)
    ok(done_ids == [1, 2, 4] and "3 of 4 shots came from the community library" in said_done and "c-lanes" not in CL._PLANS
       and CL.lane_take(cx, 0, plan_c["shots"][2], None, None) is None,
       f"round_done: the round's line (the shots, the downloads on the lanes) and the plan freed ({done_ids})")
    CL.round_done("c-lanes-2", say=lambda m: None)
    # the unlock fix list's MUST-1 on the lanes: ROUND's liar rows, the same video on another fresh PC - plan_round + lane_take for
    # shots 1-4 on one lane: each liar downloaded once (marked 'refused', reported 'wrong' at shot 1), shots 2-4 say so and take
    # the honest rows; this 2nd member's 'wrong' reports hide both rows for everyone (2 distinct members)
    os.environ["YTA_COMMUNITY_DIR"] = SRVL
    on_pc(os.path.join(TMP, "pcK", "smart"), "member:kkk", "LIC-K")
    project("c-liars", text_b, shots_b, "ocean crossings", channel="Liars Lanes", niche="boats")
    DOWNLOADS.clear()
    n_lk = CL.plan_round("c-liars", say=lambda m: None)
    root_k = os.path.join("projects", "c-liars")
    plan_k = jr(os.path.join(root_k, "plan.json"))
    cxk = types.SimpleNamespace(slug="c-liars", media=os.path.join(root_k, "media"),
                                claims=F.Claims({}, {str(s["id"]): s.get("start", 0) for s in plan_k["shots"]}, root=root_k))
    got_k, lines_k = {}, []
    for sh_ in plan_k["shots"]:
        got_k[sh_["id"]] = CL.lane_take(cxk, 0, sh_, None, lambda m, sid=sh_["id"]: lines_k.append((sid, m)))
    done_k = CL.round_done("c-liars", say=lambda m: None)
    cnt_k = {v_: sum(1 for d in DOWNLOADS if d[0] == v_) for v_ in liars_l}
    bad_k = CL._local_bad()
    marked_k = {k: sum(1 for s_, m in lines_k if s_ == k and "not tried - this PC marked it 'refused'" in m) for k in (2, 3, 4)}
    with contextlib.closing(sqlite3.connect(os.path.join(SRVL, "lib.db"))) as c:
        hid_k = {x[0]: (x[1], x[2]) for x in c.execute("SELECT src_id, wrong_reports, hidden FROM lib_items WHERE src_id IN (?,?)",
                                                        liars_l)}
    ok(n_lk == 4 and cnt_k == {v_: 1 for v_ in liars_l} and got_k.get(1) is None and done_k == [2, 3, 4]
       and [(got_k.get(k) or {}).get("community") for k in (2, 3, 4)] == [ids_l[f"hon{k}1111111"] for k in (2, 3, 4)]
       and all(bad_k.get(str(ids_l[v_])) == "refused" for v_ in liars_l) and marked_k == {2: 2, 3: 2, 4: 2},
       f"MUST-1 on the lanes: each liar row downloaded once, shots 2-4 say 'this PC marked it refused' and take the honest rows "
       f"({cnt_k}, {done_k}, {marked_k})")
    ok(hid_k == {v_: (2, 1) for v_ in liars_l}, f"MUST-1: a 2nd member's 'wrong' report hides each liar row for everyone ({hid_k})")
    on_pc(LIBC, "member:ccc", "LIC-C")
    os.environ["YTA_COMMUNITY_DIR"] = SRV2
    # the real fetch._do_shot: a planned shot returns its community entry before any search
    project("c-lanes-3", "A trawler crosses a stormy sea.", [(1, "A trawler crosses", "a trawler crossing a stormy sea",
            ["trawler stormy sea"])], "ocean crossings", channel="Lane Channel Three", niche="boats")
    CL.plan_round("c-lanes-3", say=lambda m: None)
    searched = []
    keep_search = F._yt_search
    F._yt_search = lambda *a, **k: searched.append(a) or []
    from studio import progress as _PR
    _PR.ROOT = TMP                                               # (the fetch's progress files: the test's own projects/, never the studio's)
    DOWNLOADS.clear()
    try:
        cx3 = F._setup("c-lanes-3")
        e3 = quiet(F._do_shot, cx3, 0, cx3.plan["shots"][0], F._Rt())[0]
    except Exception as e:                                       # noqa: BLE001
        e3 = {"error": f"{type(e).__name__}: {e}"}
    finally:
        F._yt_search = keep_search
        CL.round_done("c-lanes-3", say=lambda m: None)
    ok(isinstance(e3, dict) and e3.get("community") and e3.get("file") == "media/shot_1.mp4" and not searched and len(DOWNLOADS) == 1,
       f"fetch._do_shot itself: the planned shot takes its community row on its lane, no search ({e3}, searched {len(searched)})")
    # the unlock fix list's SMALL-2: a communitylib that does not import is no shot's stop - _do_shot says the community step is
    # skipped and searches as before (the stubbed search ends the shot there: nothing after it reaches the network)
    project("c-lanes-4", "A trawler crosses a stormy sea.", [(1, "A trawler crosses", "a trawler crossing a stormy sea",
            ["trawler stormy sea"])], "ocean crossings", channel="Lane Channel Four", niche="boats")

    class _Searched(BaseException):                              # (the stubbed search's own stop - never one of the shot's errors)
        pass

    def search_stop(*a, **k):
        searched4.append(a)
        raise _Searched()
    import studio as _studio_pkg
    searched4, out4, err4, keep_search4 = [], io.StringIO(), None, F._yt_search
    F._yt_search = search_stop
    try:
        cx4 = F._setup("c-lanes-4")
        delattr(_studio_pkg, "communitylib")
        sys.modules["studio.communitylib"] = None                # (the module cannot be imported - for this one shot)
        with contextlib.redirect_stdout(out4):
            F._do_shot(cx4, 0, cx4.plan["shots"][0], F._Rt())
    except (_Searched, Exception) as e:                          # noqa: BLE001
        err4 = e
    finally:
        sys.modules["studio.communitylib"] = CL
        _studio_pkg.communitylib = CL
        F._yt_search = keep_search4
    ok(isinstance(err4, _Searched) and len(searched4) == 1 and "community library: skipped" in out4.getvalue(),
       f"SMALL-2: a communitylib that does not import - _do_shot says 'community library: skipped' and searches as before, never "
       f"a ModuleNotFoundError out of the shot ({type(err4).__name__}: {str(err4)[:80]})")
    fsrc = open(os.path.join(ROOT, "studio", "fetch.py"), encoding="utf-8").read()
    i_plan = fsrc.find("communitylib.plan_round(slug)")
    i_take = fsrc.find("_CL.lane_take(cx, si, shot, rt, say)")
    m_pool = re.search(r"entry = _pool_pick\(cx, si, sid, shot, say, ok=(?:photo_ok|pic_ok)\)", fsrc)   # (2026-12-02: pic_ok =
    i_pool = m_pool.start() if m_pool else -1                    #  photo_ok + THE BALANCE's picture floor for a planned photo)
    i_film = fsrc.find("entry = _film_pick(cx, si, sid, shot, say, any_line=empty)")
    i_tier = fsrc.find("tier = _smart_tier(cx)", max(i_film, 0))
    ok(0 < i_plan < fsrc.find("subject_films(slug)", i_plan) and "communitylib.fetch_round(slug)" not in fsrc
       and 0 < i_pool < i_take and 0 < i_film < i_take < i_tier and "_CL.round_done(slug)" in fsrc
       and "from the community library\" if com" in fsrc,
       "fetch's wiring: plan_round before the lanes, lane_take in _do_shot AFTER the subject's own photos and films (review D9) and "
       "before any search, round_done when the fetch ends, the "
       "footage step's last line counts the community shots")

    # ================================================================ FILES (phase 3: free-licence files on our server)
    section("FILES")
    ok(all(CL.redistributable(t) for t in ("CC BY-SA 4.0", "Creative Commons Attribution license (reuse allowed)", "CC0 1.0",
                                           "Public domain", "PDM 1.0"))
       and not any(CL.redistributable(t) for t in ("CC BY-NC 2.0", "CC BY-ND 4.0", "CC BY-NC-SA 2.0", "Attribution-NonCommercial",
                                                    "Standard YouTube License", "")),
       "the free licences our server may hold: CC0 / public domain / CC BY / CC BY-SA - never NC, ND, standard or unknown")
    SRV3 = os.path.join(TMP, "index-files")
    os.environ["YTA_COMMUNITY_DIR"] = SRV3
    on_pc(LIBA, "member:aaa")

    def real_clip(path, secs):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc2=s=1920x1080:r=30:d={secs}", "-pix_fmt", "yuv420p",
                        "-c:v", "libx264", "-preset", "ultrafast", path], capture_output=True, timeout=300)

    def real_pic(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        Image.new("RGB", (2560, 1707), (40, 90, 140)).save(path, "JPEG", quality=90)
    project("a-files", "The nets come up on the trawler. The deck is busy. The harbour lights shine at night. The old net shed.",
            [(1, "The nets come", "a fishing trawler hauling its nets", ["fishing trawler nets"]),
             (2, "The deck is", "a busy trawler deck", ["trawler deck"]),
             (3, "The harbour lights", "harbour lights at night", ["harbour lights night"]),
             (4, "The old net", "an old net shed", ["old net shed"])], "ocean crossings", channel="My Boats", niche="boats", finished=True)
    add_item("a-files", 1, "ccclip11111", ["fishing", "trawler", "nets"], "The nets come up on the trawler.", frm=20, to=40, lic="cc")
    add_item("a-files", 2, "stclip11111", ["busy", "trawler", "deck"], "The deck is busy.", frm=20, to=26, lic="standard")
    add_pic("a-files", 3, "harbour-lights", ["harbour", "lights", "night"], license="CC BY 2.0")      # (Commons pages: the index
    add_pic("a-files", 4, "net-shed", ["old", "net", "shed"], license="CC BY-NC 2.0")              #  stores no other site's link)
    COMMONS_LIC["File:harbour-lights"] = "CC BY 2.0"
    real_clip(os.path.join(LIBA, "clips", "a-files_1.mp4"), 20)
    real_clip(os.path.join(LIBA, "clips", "a-files_2.mp4"), 4)
    for k in (3, 4):
        real_pic(os.path.join(LIBA, "images", f"a-files_{k}.jpg"))
    keys_a = {r.get("src_id") or r["url"]: CL.key_of(r) for r in CL.rows_for("a-files")[0]}
    CL.queue_video("a-files")
    qa = {json.loads(x)["key"]: json.loads(x) for x in CL._queue_lines()}
    loc = {k: (qa.get(v) or {}).get("local") for k, v in keys_a.items()}
    ok(loc.get("ccclip11111") == "clips/a-files_1.mp4" and loc.get("https://commons.wikimedia.org/wiki/File:harbour-lights") == "images/a-files_3.jpg"
       and not loc.get("stclip11111") and not loc.get("https://commons.wikimedia.org/wiki/File:net-shed")
       and not any("local" in q["row"] or "clips/" in json.dumps(q["row"]) for q in qa.values()),
       f"only the free-licence rows keep their library file beside them in the queue - never inside the row sent ({loc})")
    CL.flush()
    ups = {u["key"] for u in CL._ulines()}
    ok(ups == {keys_a["ccclip11111"], keys_a["https://commons.wikimedia.org/wiki/File:harbour-lights"]},
       "once the index took them, the CC BY clip and the CC BY picture wait to go up - the standard and the NC ones never")
    t0 = time.time()
    n_up, said_up = quiet(CL.upload_files, say=print)
    with sqlite3.connect(os.path.join(SRV3, "lib.db")) as c:
        held = {(r[0] or r[1]): (r[2], r[3]) for r in c.execute("SELECT src_id, url, file_type, file_size FROM lib_items WHERE file_size > 0")}
    ok(n_up == 2 and set(held) == {"ccclip11111", "https://commons.wikimedia.org/wiki/File:harbour-lights"} and not CL._ulines()
       and "2 free-licence file(s) sent" in said_up, f"upload_files: both went up, nothing waits ({n_up}, {sorted(held)}, {time.time() - t0:.0f} s)")
    import av
    with sqlite3.connect(os.path.join(SRV3, "lib.db")) as c:
        fid = {(r[0] or r[1]): r[2] for r in c.execute("SELECT src_id, url, id FROM lib_items WHERE file_size > 0")}
    hc = os.path.join(SRV3, "files", f"{fid['ccclip11111']}.bin")
    with av.open(hc) as ic:
        vs = ic.streams.video[0]
        h_, dur_ = vs.codec_context.height, float(ic.duration or 0) / 1e6
        n_aud = len(ic.streams.audio)
    hp = os.path.join(SRV3, "files", f"{fid['https://commons.wikimedia.org/wiki/File:harbour-lights']}.bin")
    ok(h_ == 720 and 14.0 <= dur_ <= 15.2 and n_aud == 0 and vs.codec_context.name == "h264" and Image.open(hp).size[0] == 1920,
       f"the hosted copies: the clip's first 15 s at 720p, H.264, no sound ({h_} p, {dur_:.1f} s); the picture 1,920 px wide")
    CONTENT[md5(hc)] = words_of("fishing trawler nets")
    CONTENT[md5(hp)] = words_of("harbour lights night")
    s3 = CL.LocalServer(SRV3, member="member:aaa")
    ok(s3.upload(keys_a["ccclip11111"], hc, "video/mp4") == {"stored": False, "have": True}, "a file sent twice: kept once")
    ok(raises(lambda: CL.LocalServer(SRV3, member="member:bbb").upload(keys_a["ccclip11111"], hc, "video/mp4"), CL.NotTaken)
       and raises(lambda: s3.upload(keys_a["stclip11111"], hc, "video/mp4"), CL.NotTaken)
       and raises(lambda: s3.upload(keys_a["https://commons.wikimedia.org/wiki/File:net-shed"], hp, "image/jpeg"), CL.NotTaken),
       "never a file from a member who did not keep the row, never one of a standard or NC row (NotTaken)")
    q7 = CL.LocalServer(SRV3, member="member:ggg").query(CL._TEXT_VEC(["fishing trawler nets"]), "boats", "cc", "land", "video", 20)
    ok(any(x.get("src_id") == "ccclip11111" for x in q7) and all(x.get("file") is None for x in q7 if x.get("src_id") == "ccclip11111"),
       "re-review 7a: a hosted copy only its creator (and uploader) keeps is never served - an INDEPENDENT keeper's free claim first")
    two_k = (keys_a["ccclip11111"], keys_a["https://commons.wikimedia.org/wiki/File:harbour-lights"])
    rows_2 = [r for r in CL.rows_for("a-files")[0] if CL.key_of(r) in two_k]
    ok(len(rows_2) == 2 and CL.LocalServer(SRV3, member="member:eee").contribute(rows_2).get("known") == 2,
       "D3 a 2nd member's review keeps the same two free-licence moments (a hosted copy is served only then)")
    on_pc(os.path.join(TMP, "pcD", "smart"), "member:ddd", "LIC-D")   # (a PC of its own: B's leave-out list names ids of another store)
    project("b-files", "The nets come up on the trawler. The harbour lights shine at night.",
            [(1, "The nets come", "a fishing trawler hauling its nets", ["fishing trawler nets"]),
             (2, "The harbour lights", "harbour lights at night", ["harbour lights night"])], "ocean crossings", channel="Files Channel",
            niche="boats", plan_extra={"topic": True})                   # (a topic video: the picture's own title names no subject)
    pf = os.path.join(PJ, "b-files", "plan.json")
    plf = jr(pf)
    plf["shots"][1]["kind"] = "image"
    jw(pf, plf)
    rdf = SL._Round("b-files", os.path.join("projects", "b-files"))
    sh1 = rdf.plan["shots"][0]
    got_f = CL.LocalServer(SRV3, member="member:ddd").query(CL._TEXT_VEC(G.wanted(sh1)), "boats", "cc", "land", "video", 20)
    why_f = {x.get("src_id"): rdf.why(sh1, CL.as_row(x)) for x in got_f}
    ok(why_f.get("ccclip11111") is None and "ccclip11111" in why_f,
       f"the hosted CC BY clip passes every filter of B's round for its shot ({why_f})")
    DOWNLOADS.clear(), PIC_GETS.clear(), COMMONS.clear()
    filled_f, said_f = quiet(CL.fetch_round, "b-files", say=print)
    reg_f = jr(os.path.join(PJ, "b-files", "sources.json"))
    ok(filled_f == [1, 2] and not DOWNLOADS and not PIC_GETS and COMMONS == ["File:harbour-lights"]
       and said_f.count("its free-licence copy from the index, no source download") == 2,
       f"B takes both from our server: no YouTube download, no picture fetched from any site ({filled_f}, {DOWNLOADS}, {PIC_GETS})"
       + ("" if filled_f == [1, 2] else " | " + said_f[-900:]))
    ok((reg_f.get("1") or {}).get("file") == "media/shot_1.mp4" and (reg_f.get("1") or {}).get("platform") == "youtube"
       and (reg_f.get("2") or {}).get("file") == "media/shot_2.jpg" and (reg_f.get("2") or {}).get("platform") == "wikimedia"
       and (reg_f.get("2") or {}).get("license") == "CC BY 2.0",
       "sources.json: the original source's entry (its link, licence and author for the credits, read from the source itself - "
       "the Commons file's own licence was checked before its copy was used, re-review 7a) - the copy came from our server")
    up7 = os.path.join(TMP, "up7a.mp4")
    shutil.copyfile(hc, up7)
    contra = dict(rows_2[0], license="Standard YouTube License", lic="standard")
    sF = CL.LocalServer(SRV3, member="member:fff")
    sF.query(CL._unb64(rows_2[0]["vec"]), "", "cc", "land", "video", 20)   # (D round 3, must-fix 6: a contradiction votes only for a
    #                                                                         row the index SERVED that contributor lately)
    ok(rows_2[0]["src_id"] == "ccclip11111" and sF.contribute([contra]).get("known") == 1, "the fixture: a 3rd member keeps the CC clip")
    with sqlite3.connect(os.path.join(SRV3, "lib.db")) as c:
        fs7, wr7 = c.execute("SELECT file_size, wrong_reports FROM lib_items WHERE src_id='ccclip11111'").fetchone()
    ok(fs7 == 0 and wr7 == 1 and raises(lambda: sF.upload(keys_a["ccclip11111"], up7, "video/mp4"), CL.NotTaken),
       "re-review 7a: a keeper whose licence claim contradicts the free row's counts as a 'licence' report and its hosted file is "
       "dropped - and that keeper may never send it")
    ok("upload_files(say=say)" in open(os.path.join(ROOT, "studio", "communitylib.py"), encoding="utf-8").read().split("def after_ingest")[1][:900],
       "after each finished video's send, its free-licence files go up (after_ingest)")
    os.environ["YTA_COMMUNITY_DIR"] = SRV

    fl = SL.FLOOR
    ok(CL._below(fl - 0.0004) == f"{fl - 0.0004:.4f} < {fl}" and CL._below(fl - 0.05) == f"{fl - 0.05:.2f} < {fl}"
       and float(CL._below(fl - 1e-5).split(" < ")[0]) < fl,
       "a refusal's score under the floor is never printed rounded up to it (the real test printed '0.30 < 0.3')")

    # ================================================================ CLIENT (the release review's D fixes on this PC's side, 2026-11-22)
    section("CLIENT")
    on_pc(LIBB, "member:bbb", "LIC-B")

    class SrvRows:                                              # an index that answers given rows and keeps the reports it hears
        def __init__(self, rows):
            self.rows, self.reports = rows, []

        def query(self, *a, **k):
            return [dict(x) for x in self.rows]

        def report(self, rid, kind):
            self.reports.append((rid, kind))
            return {"ok": True, "hidden": False}

    cases = [("ERROR: [youtube] x: Video unavailable. This video has been removed by the uploader", True),
             ("ERROR: [youtube] x: Private video. Sign in if you've been granted access to this video", True),
             ("ERROR: [youtube] x: This video is no longer available because the YouTube account associated with this video has been "
              "terminated", True),
             ("ERROR: [youtube] x: Video unavailable. The uploader has not made this video available in your country", False),
             ("ERROR: [youtube] x: Requested format is not available. Use --list-formats for a list of available formats", False),
             ("ERROR: unable to download video data: HTTP Error 429: Too Many Requests", False),
             ("ERROR: [youtube] x: Video unavailable", False)]
    g1 = [CL._is_gone(RuntimeError(m)) for m, _ in cases]
    ok(g1 == [g for _, g in cases], f"D1 'dead' only for a removed upload - never a geo-block, a missing format, a 429 or a bare "
                                    f"'unavailable' ({g1})")
    ok(CL.key_of({"platform": "youtube", "src_id": "abc", "from": 2.5, "to": 7.5}) == "youtube|abc|3|8",
       "D15 a half second rounds up as the Worker's keyOf does (Python's round(2.5) was 2: 'no such row' for an upload)")
    rdB = SL._Round("b-first-video", os.path.join("projects", "b-first-video"))
    s1 = rdB.plan["shots"][0]
    keep_w = G.wanted
    G.wanted = lambda s, lang=None: []
    try:
        g7 = CL.ask(rdB, s1, server("member:bbb"))
    finally:
        G.wanted = keep_w
    ok(g7 == [], f"D7 a shot with no words for the picture check: nothing for THAT shot - never 'no picture check' for the round ({g7})")
    vec1 = CL._TEXT_VEC(["a trawler crossing a stormy sea"])
    real_rows = server("member:bbb").query(vec1, "", "any", "land", "video", 20)
    notes23 = []
    g23 = CL.ask(rdB, s1, SrvRows(real_rows + [{"id": "zz"}, {"id": 990001, "from": "not a number", "emb": "%%"}]), notes=notes23)
    judged = {str(x_[2]["community"]) for x_ in g23 or []} | {n[0] for n in notes23}
    ok(isinstance(g23, list) and CL._local_bad().get("990001") == "unreadable" and "?" in judged
       and all(str(x["id"]) in judged for x in real_rows),
       f"D23 a row another member's client wrote wrong is dropped (and left out here) - every other row of the shot is still "
       f"judged ({notes23[:4]})")
    l1 = CL._not_now(CL.Limited("the community library's daily limit is reached (HTTP 429) - it resets tomorrow"))
    l2 = CL._not_now(CL.Refused("the community library did not accept this request (the request's time is off by 12 minutes)"))
    l3 = CL._not_now(CL.Refused("the community library did not accept this request (this licence is stopped)"))
    l4 = CL._not_now(OSError("timed out"))
    ok("daily limit" in l1 and "check this PC's clock" in l2 and "licence is stopped" in l3 and "not reachable" in l4
       and all("your licence and this video are fine" in x for x in (l1, l2, l3, l4))
       and not any("refused this licence" in x for x in (l1, l2, l3, l4)),
       "D26 the first fetch's line by its cause (the day's limit, a clock that is off, the server's own reason, the network)")
    xs = [x for x in real_rows if x.get("src_id") == "trawl111111"]
    ok(bool(xs), "the fixture: the trawler row is in the index")
    r10 = CL.as_row(xs[0])
    rep = SrvRows([])
    project("d-take", "A trawler crosses a stormy sea at night.", [(1, "A trawler crosses", "a trawler crossing a stormy sea",
            ["trawler stormy sea"])], "ocean crossings", channel="Take Channel", niche="boats")
    rdB = SL._Round("d-take", os.path.join("projects", "d-take"))      # (a video that holds nothing yet, a channel that never used
#                                                                        the row: _take runs the round's filters again on the source)
    s1 = rdB.plan["shots"][0]
    claimsB = F.Claims(rdB.reg, {str(s.get("id")): s.get("start", 0) for s in rdB.plan.get("shots") or []}, root=rdB.root)
    mediaB = os.path.join(rdB.root, "media")
    NOT_CC.add("trawl111111")
    DOWNLOADS.clear()
    try:
        e10, w10 = CL._take(rdB, claimsB, s1, dict(r10), 0.5, mediaB, lambda m: None, rep)
    finally:
        NOT_CC.discard("trawl111111")
    ok(e10 is None and "not Creative Commons" in str(w10) and CL._local_bad().get(str(r10["community"])) == "licence"
       and rep.reports[-1:] == [(r10["community"], "licence")],
       f"D10 a Creative-Commons-only shot: an upload whose own YouTube licence is not Creative Commons is left out and reported ({w10})")
    st_ = CL._state()
    st_.get("bad", {}).pop(str(r10["community"]), None)
    CL._save_state(st_)
    keep_pg, rep_b = CL._PIC_GET, SrvRows([])

    def pg_err(url, dest):
        raise RuntimeError("HTTP Error 404: Not Found (File:Copyright claim letter.jpg)")
    CL._PIC_GET = pg_err
    try:
        rb_ = CL.as_row({"id": 990701, "platform": "wikimedia", "kind": "image", "url":
                         "https://commons.wikimedia.org/wiki/File:Copyright_claim_letter.jpg", "license": "CC BY 4.0", "lic": "cc"})
        eb_, wb_ = CL._take_pic(rdB, claimsB, s1, rb_, 0.5, mediaB, lambda m: None, rep_b, None)
    finally:
        CL._PIC_GET = keep_pg
    ok(eb_ is None and "could not be fetched" in str(wb_) and CL._local_bad().get("990701") is None and rep_b.reports == [],
       f"D round 3, low b: a Commons error that names 'File:Copyright claim letter.jpg' is no removed upload - never reported dead "
       f"({wb_})")
    p6 = "9a3c5e7f1b2d4c6e"
    claimsB.pics += [(h_, "photo:a subject photo on screen") for h_ in F._hex_pics([p6])]   # (a PHOTO of that picture is on screen)
    r6 = dict(r10, pics=[p6])
    e6, w6 = CL._take(rdB, claimsB, s1, r6, 0.5, mediaB, lambda m: None, rep)
    ok(F._hex_pics([p6]) and e6 is None and "same picture" in str(w6) and r6.get("started") is False,
       f"D6 a community clip whose inside (the picture in its black bars) is a photo on screen already: left out before any download ({w6})")
    p6b = "1b2d4c6e9a3c5e7f"
    claims6 = F.Claims(rdB.reg, {str(s.get("id")): s.get("start", 0) for s in rdB.plan.get("shots") or []}, root=rdB.root)
    e6b, w6b = CL._take(rdB, claims6, s1, dict(r10, pics=[p6b]), 0.5, mediaB, lambda m: None, rep)
    ok(e6b is not None and e6b.get("pics") == [p6b] and (F._hex_pics([p6b])[0], F.PIC_CLIP) in claims6.pics,
       f"D6 ...a clip it takes: its pictures in the run's Claims and in its sources.json entry (the next run's Claims) ({w6b})")

    class RT:
        def yt_down(self):
            return "a bot check on this lane"
    DOWNLOADS.clear()
    claims22 = F.Claims(rdB.reg, {str(s.get("id")): s.get("start", 0) for s in rdB.plan.get("shots") or []}, root=rdB.root)
    e22, w22 = CL._take(rdB, claims22, s1, dict(r10, hosted={"size": 10}), 0.5, mediaB, lambda m: None, rep, rt=RT())
    ok(e22 is None and "YouTube is out" in str(w22) and DOWNLOADS == [],
       f"D22 a hosted copy that does not come never falls back to YouTube on a lane whose YouTube is out ({w22})")
    from studio import netproxy as NP_
    keep_chk, NP_.check = NP_.check, (lambda *a, **k: "bot checks on this lane (test)")
    claims7 = F.Claims(rdB.reg, {str(s.get("id")): s.get("start", 0) for s in rdB.plan.get("shots") or []}, root=rdB.root)
    r7, raised7 = dict(r10, hosted={"size": 10}), None
    DOWNLOADS.clear()
    try:
        CL._take(rdB, claims7, s1, r7, 0.5, mediaB, lambda m: None, rep, dl=F.yt_download, rt=F._Rt(lanes=True))
    except F.LaneRetired as e:
        raised7 = e
    finally:
        NP_.check = keep_chk
    left7 = [f for f in os.listdir(mediaB) if f.startswith(".community_")] if os.path.isdir(mediaB) else []
    ok(raised7 is not None and r7.get("started") is False and not claims7.res and not DOWNLOADS and not left7,
       f"re-review 7b: a real fetch._Rt(lanes=True) whose lane retires mid-take - LaneRetired goes up to the lanes (the shot moves to "
       f"another lane), the claim given back, no file left, the try not spent ({raised7!r})")
    class SrvFile:                                              # a hosted copy as the index hands it over
        def __init__(self, data):
            self.data, self.reports = data, []

        def download_file(self, rid, dest):
            open(dest, "wb").write(self.data)

        def report(self, rid, kind):
            self.reports.append((rid, kind))
    data3 = b"HOSTED COPY " + os.urandom(24)
    tmp3 = os.path.join(TMP, "d3_probe.bin")
    open(tmp3, "wb").write(data3)
    CONTENT[md5(tmp3)] = words_of("kitten sofa living room")
    r3 = {"community": 990031, "platform": "youtube", "src_id": "d3copy11111",
          "hosted": {"type": "video/mp4", "size": len(data3), "sha": hashlib.sha256(data3).hexdigest(),
                     "check": CL._b64(blob(["fishing", "trawler", "nets"]))}}
    sf3 = SrvFile(data3)
    got3 = CL._hosted(sf3, dict(r3), os.path.join(TMP, "d3_dest.mp4"))
    ok(not got3 and sf3.reports == [(990031, "file")] and not os.path.exists(os.path.join(TMP, "d3_dest.mp4")),
       "D3 a hosted copy whose frames are not those of the keeper who did not send it: refused, reported 'file', the source as before")
    CONTENT[md5(tmp3)] = words_of("fishing trawler nets")
    sf3b = SrvFile(data3)
    ok(CL._hosted(sf3b, dict(r3), os.path.join(TMP, "d3_dest.mp4")) and sf3b.reports == [],
       "D3 ...the same copy showing that keeper's picture: taken")
    sf3c = SrvFile(data3 + b"x")
    ok(not CL._hosted(sf3c, dict(r3), os.path.join(TMP, "d3_dest2.mp4")) and sf3c.reports == [(990031, "file")],
       "D3 ...bytes that are not the ones the index recorded (their sha256): refused and reported")
    NOT_CC.add("d3copy11111")
    sf3d, r3d = SrvFile(data3), dict(r3)
    try:
        g3d = CL._hosted(sf3d, r3d, os.path.join(TMP, "d3_dest3.mp4"))
    finally:
        NOT_CC.discard("d3copy11111")
    ok(not g3d and sf3d.reports == [(990031, "licence")] and r3d.get("lic_refused") and not os.path.exists(os.path.join(TMP, "d3_dest3.mp4")),
       "re-review 7a: before ANY hosted copy the source's own licence is read - a source that says it is not free: the copy is never "
       "used, the row reported 'licence'")
    rep21 = SrvRows([])
    near = CL._wrong({"community": 990021}, rep21, SL.FLOOR - 0.01, SL.FLOOR + 0.02)
    far = CL._wrong({"community": 990022}, rep21, 0.05, SL.FLOOR + 0.02)
    b21 = CL._local_bad()
    ok(not near and "990021" not in b21 and far and b21.get("990022") == "wrong" and rep21.reports == [(990022, "wrong")],
       "D21 real frames just under the floor and close to the stored ones: left out for that shot only - 'wrong' only when clearly off")
    rows27 = [(1.0, 0.5, {"community": 990271, "platform": "youtube"}), (0.9, 0.5, {"community": 990272, "platform": "youtube"}),
              (0.8, 0.5, {"community": 990273, "platform": "youtube"})]
    p27 = CL._Plan("zz-d27", rdB, rep, {"1": rows27}, 1, time.time())
    CL._PLANS["zz-d27"] = p27
    tried27, keep_take = [], CL._take

    def no_dl_take(rd_, claims, s, r, v, media, say, srv, dl=None, rt=None):
        tried27.append(r["community"])
        r["started"] = False
        return None, "this video holds that upload / moment already"
    CL._take = no_dl_take
    try:
        CL.lane_take(types.SimpleNamespace(slug="zz-d27", claims=None, media=TMP), 0, {"id": 1}, None, lambda m: None)
    finally:
        CL._take = keep_take
        CL._PLANS.pop("zz-d27", None)
    ok(tried27 == [990271, 990272, 990273] and p27.downloads == 0 and p27.tries == 3 and p27.shot_tries.get("1", 0) == 0,
       f"D27 a try that downloads nothing never counts against the shot's {CL.TRIES_SHOT} / the video's {CL.ROUND_MAX} ({tried27})")
    rd8 = SL._Round("b-first-video", os.path.join("projects", "b-first-video"))
    shots8 = [dict(rd8.plan["shots"][0], id=900 + i) for i in range(12)]

    class SlowIdx:                                             # an index that answers each query after `delay` s
        def __init__(self, delay):
            self.delay, self.n, self.peak, self.now, self.lock = delay, 0, 0, 0, threading.Lock()

        def query(self, *a, **k):
            with self.lock:
                self.now += 1
                self.peak = max(self.peak, self.now)
            time.sleep(self.delay)
            with self.lock:
                self.now -= 1
                self.n += 1
            return []
    si8, t8 = SlowIdx(0.25), time.time()
    out8 = CL._ask_many(rd8, shots8, si8)
    par8 = time.time() - t8
    ok(len(out8) == 12 and si8.n == 12 and si8.peak > 1 and par8 < 12 * 0.25 * 0.6,
       f"D8 the index is asked {CL.ASK_LANES} shots at a time: 12 answers of 0.25 s in {par8:.2f} s (one after another: 3.00 s; "
       f"{si8.peak} at once)")
    keep_ask = CL.ASK_MAX_S
    CL.ASK_MAX_S = 0.5
    try:
        si9, lines9, t9 = SlowIdx(2.0), [], time.time()
        out9 = CL._ask_many(rd8, shots8[:2], si9, lines9.append)
        late9 = time.time() - t9
    finally:
        CL.ASK_MAX_S = keep_ask
    ok(out9 == [] and late9 < 1.8 and any("not answered within" in x for x in lines9),
       f"D8 ...capped: shots not answered within ASK_MAX_S search as before ({late9:.2f} s, {lines9})")

    class HalfIdx:                                             # the 2nd answer does not read (an oversized row, a cut connection)
        def __init__(self):
            self.n, self.lock = 0, threading.Lock()

        def query(self, *a, **k):
            with self.lock:
                self.n += 1
                n_ = self.n
            if n_ == 2:
                raise RuntimeError("an answer too big to read")
            return []

    class DeadIdx:
        def query(self, *a, **k):
            raise OSError("timed out")
    lines3 = []
    out3 = CL._ask_many(rd8, shots8[:4], HalfIdx(), lines3.append)
    ok(len(out3) == 3 and any("got no answer" in x for x in lines3) and raises(lambda: CL._ask_many(rd8, shots8[:2], DeadIdx()), OSError),
       f"re-review 3: one shot's answer that does not read never stops the round - the others are judged, that shot searches as "
       f"before; no answer at all raises as one query did (the round's 'not reachable' line) ({lines3})")
    # this PC's queue and uploads (PC A)
    on_pc(LIBA, "member:aaa")
    rowq = dict(CL.rows_for("a-trawler-1")[0][0], **{"from": 211.0, "to": 217.0})      # (a moment never sent: a new key)
    os.makedirs(CL._dir(), exist_ok=True)
    with open(CL._p("queue.jsonl"), "w", encoding="utf-8") as fh:
        fh.write('{"key": "half a li\n' + json.dumps({"key": CL.key_of(rowq), "at": 1, "row": rowq}) + "\n")
    with open(CL._p("uploads.jsonl"), "w", encoding="utf-8") as fh:
        fh.write('{"key": "x", "kind": \n' + json.dumps({"key": "k2", "kind": "video", "local": "clips/none.mp4", "at": 1}) + "\n")
    n20 = CL.flush(srv=server("member:aaa"))
    ok(n20 == 1 and CL.pending() == 0 and [u.get("key") for u in CL._ulines()] == ["k2"],
       f"D20 a truncated line is dropped - the rest of the queue still goes, the other uploads still show ({n20})")
    CL._rewrite("uploads.jsonl", [])
    os.makedirs(os.path.join(SL.LIB, "clips"), exist_ok=True)
    ok(CL.check_row(rowq) is None and CL.check_row(dict(rowq, names="not a list")) == "names"
       and CL.check_row(dict(rowq, places=[[1, 2]])) == "places" and CL.check_row(dict(rowq, pics=["x" * 65])) == "pics",
       "D23 the index's own row check refuses lists that do not read (names, places, pics) - the Worker's checkRow the same")
    for nm in ("good18.mp4", "bad18.mp4"):
        open(os.path.join(SL.LIB, "clips", nm), "wb").write(b"\0" * 10)

    class SrvUp:
        def __init__(self, exc=None):
            self.got, self.exc = [], exc

        def upload(self, key, path, ctype):
            if self.exc:
                raise self.exc
            self.got.append(key)
            return {"stored": True}
    cuts, keep_cut = [], CL.host_clip

    def fake_cut(src, dest, *a, **k):
        cuts.append(os.path.basename(src))
        if "bad18" in src:
            raise RuntimeError("ffmpeg could not read it")
        open(dest, "wb").write(b"\0" * 10)
    CL.host_clip = fake_cut
    try:
        CL._rewrite("uploads.jsonl", [{"key": "k-bad", "kind": "video", "local": "clips/bad18.mp4", "at": 1},
                                      {"key": "k-good", "kind": "video", "local": "clips/good18.mp4", "at": 1}])
        s18 = SrvUp()
        n18 = CL.upload_files(srv=s18)
        u18 = CL._ulines()
        ok(n18 == 1 and s18.got == ["k-good"] and [u["key"] for u in u18] == ["k-bad"] and u18[0].get("cut_fails") == 1,
           f"D18 a file this PC cannot cut never blocks the others - it is tried again next time ({s18.got}, {u18})")
        for _ in range(CL.CUT_TRIES - 1):
            CL.upload_files(srv=SrvUp())
        ok(CL._ulines() == [], f"D18 ...and dropped after {CL.CUT_TRIES} runs")
        CL._rewrite("uploads.jsonl", [{"key": "k-a", "kind": "video", "local": "clips/good18.mp4", "at": 1},
                                      {"key": "k-b", "kind": "video", "local": "clips/good18.mp4", "at": 1}])
        cuts.clear()
        n18b = CL.upload_files(srv=SrvUp(CL.FilesOff("the community library holds no files yet (HTTP 501)")))
        ok(n18b == 0 and len(CL._ulines()) == 2 and cuts == ["good18.mp4"],
           f"D18 a server that holds no files yet (501): every upload waits, nothing more is cut ({cuts})")
    finally:
        CL.host_clip = keep_cut
        CL._rewrite("uploads.jsonl", [])
    st19 = CL._state()
    st19["since"] = 1.0                                         # (0.0 reads as "not set": now)
    st19.setdefault("videos", {})["a-trawler-1"] = {"complete": True}
    CL._save_state(st19)
    with contextlib.closing(sqlite3.connect(os.path.join(SL.LIB, "index.db"))) as c:
        fin = [r_[0] for r_ in c.execute("SELECT slug FROM projects WHERE finished IS NOT NULL")]
    calls19, keep_qv = [], CL.queue_video
    CL.queue_video = lambda slug, say=None: calls19.append(slug) or 0
    try:
        CL.catch_up()
    finally:
        CL.queue_video = keep_qv
    ok("a-trawler-1" in fin and "a-trawler-1" not in calls19 and sorted(calls19) == sorted(x for x in fin if not ((st19.get("videos") or {}).get(x) or {}).get("complete")),
       f"D19 catch_up never scans a video whose rows all went again ({calls19})")
    CL.queue_video("a-trawler-1")
    _, sk19 = CL.rows_for("a-trawler-1")
    v19 = CL._state()["videos"]["a-trawler-1"]
    w19 = any(k.startswith("no current picture-check") for k in sk19)
    ok(v19.get("complete") is ((not w19) or v19.get("tries", 0) >= CL.EMB_TRIES),
       f"D19 ...queue_video marks a video complete once every row it can give went (a row waiting for its picture check keeps it open "
       f"- S1: for {CL.EMB_TRIES} scans at most)")
    st1 = CL._state()
    st1["videos"]["a-trawler-1"] = {"complete": False, "tries": CL.EMB_TRIES - 1}
    CL._save_state(st1)
    CL.queue_video("a-trawler-1")
    v1_ = CL._state()["videos"]["a-trawler-1"]
    ok(w19 and v1_.get("complete") is True and v1_.get("tries") == CL.EMB_TRIES,
       f"S1 a video one item of which still has no picture check counts as done after {CL.EMB_TRIES} scans: never rescanned after "
       f"every finished video, its keys never re-sent once SENT_KEEP drops them ({v1_})")
    CL._rewrite("queue.jsonl", [{"key": "youtube|zz5|1|2", "at": 1, "row": {"platform": "youtube"}}])
    CL._rewrite("uploads.jsonl", [{"key": "youtube|zz5|1|2", "kind": "video", "local": "clips/good18.mp4", "at": 1}])
    st5 = CL._state()
    st5["since"] = 123.0
    CL._save_state(st5)
    SL.set_setting("share", "off")
    st5 = CL._state()
    ok(CL.pending() == 0 and CL.uploads_pending() == 0 and "since" not in st5 and st5.get("share_off"),
       "D5 sharing off: what waited never leaves this PC (the queue and the uploads dropped, 'since' forgotten)")
    CL._rewrite("queue.jsonl", [{"key": "youtube|zz6|1|2", "at": 1, "row": {"platform": "youtube"}}])
    _, said5 = quiet(CL.main, ["flush"])
    ok(CL.flush(srv=server("member:aaa")) == 0 and CL.pending() == 1 and "sharing your kept clips is off" in said5,
       f"D5 flush with sharing off sends nothing, and the command says why ({said5.strip()[:120]})")
    _, said24 = quiet(SL.main, ["set", "share", "off"])
    os.environ.pop("YTA_COMMUNITYLIB_UNLOCK", None)
    try:
        _, said24b = quiet(SL.main, ["set", "share", "off"])
    finally:
        os.environ["YTA_COMMUNITYLIB_UNLOCK"] = "1"
    ok("sharing your kept clips: off" in said24 and "not on yet" not in said24 and "nothing is shared" in said24b,
       f"D24 `smartlib set share off` says sharing is off (and, while the library is not on, that nothing is shared) ({said24.strip()[:150]})")
    SL.set_setting("share", "on")
    CL._rewrite("queue.jsonl", [])

    class SrvOff:                                              # the member turns sharing off on the page while this send runs
        def contribute(self, rows):
            SL.set_setting("share", False)
            return {"added": len(rows)}
    st2 = CL._state()
    st2["since"] = 77.0
    CL._save_state(st2)
    CL._rewrite("queue.jsonl", [{"key": f"youtube|zz2{i}|1|2", "at": 1, "row": {"platform": "youtube", "kind": "video"},
                                 "local": "clips/good18.mp4"} for i in range(3)])
    n2 = CL.flush(srv=SrvOff())
    st2b = CL._state()
    ok(n2 == 3 and CL.pending() == 0 and CL.uploads_pending() == 0 and "since" not in st2b
       and "turned off" in str((st2b.get("last_flush") or {}).get("error")),
       "S2: sharing turned off while a send runs (another process) - nothing is written back: the queue, the uploads and 'since' "
       "stay dropped")
    SL.set_setting("share", "on")
    CL._rewrite("queue.jsonl", [{"key": f"youtube|zzD{i:04d}|1|2", "at": 1, "row": {"platform": "youtube", "kind": "video"}}
                                for i in range(3 * CL.BATCH)])
    st_d = CL._state()
    st_d["day"] = {"d": time.strftime("%Y-%m-%d"), "n": 0}
    CL._save_state(st_d)
    batches_d = []

    class SrvOffD:                                             # the page's share-off during the 1st of 3 batches
        def contribute(self, rows_):
            batches_d.append(len(rows_))
            if len(batches_d) == 1:
                SL.set_setting("share", False)
            return {"added": len(rows_)}
    n_d = CL.flush(srv=SrvOffD())
    err_d = str((CL._state().get("last_flush") or {}).get("error"))
    ok(batches_d == [CL.BATCH] and n_d == CL.BATCH and CL.pending() == 0 and "turned off" in err_d and f"at most {CL.BATCH}" in err_d,
       f"D round 3, finding D: sharing turned off during the 1st batch - that batch out, never the other {2 * CL.BATCH} rows "
       f"({batches_d}; {err_d})")
    SL.set_setting("share", "on")
    open(os.path.join(SL.LIB, "clips", "goodD.mp4"), "wb").write(b"\0" * 10)
    CL._rewrite("uploads.jsonl", [{"key": f"k-D{i}", "kind": "video", "local": "clips/goodD.mp4", "at": 1} for i in range(6)])
    ups_d, keep_cut_d = [], CL.host_clip

    class SrvUpOffD:                                           # the page's share-off during the 1st of 6 uploads
        def upload(self, key, path, ctype):
            ups_d.append(key)
            if len(ups_d) == 1:
                SL.set_setting("share", False)
            return {"stored": True}

    def cut_d(src, dest, *a, **k):
        with open(dest, "wb") as fh:
            fh.write(b"\0" * 10)
    CL.host_clip = cut_d
    try:
        n_u = CL.upload_files(srv=SrvUpOffD())
    finally:
        CL.host_clip = keep_cut_d
    err_u = str((CL._state().get("last_upload") or {}).get("error"))
    ok(ups_d == ["k-D0"] and n_u == 1 and CL.uploads_pending() == 0 and "turned off" in err_u,
       f"finding D: sharing turned off at the 1st upload - 1 file out, never the other 5 ({ups_d}; {err_u})")
    SL.set_setting("share", "on")
    st_q = CL._state()
    sent_keep = st_q.get("sent")
    st_q["since"], st_q["share_off"], st_q["sent"] = 12345.0, 1, {}
    CL._save_state(st_q)
    CL._rewrite("queue.jsonl", [])
    keep_rf = CL._rows_files

    def rf_off(slug):
        got_ = keep_rf(slug)
        SL.set_setting("share", False)                          # (the page's share-off while this scan runs - another process)
        return got_
    CL._rows_files = rf_off
    try:
        n_q = CL.queue_video("a-trawler-1")
    finally:
        CL._rows_files = keep_rf
    st_q2 = CL._state()
    ok(n_q == 0 and CL.pending() == 0 and "since" not in st_q2 and st_q2.get("share_off") not in (None, 1),
       f"D round 3, S2: sharing turned off during queue_video's scan - no queue line, no 'since' (12345 never comes back), the "
       f"share-off's stamp kept ({ {k: st_q2.get(k) for k in ('since', 'share_off')} })")
    SL.set_setting("share", "on")
    st_q2["sent"] = sent_keep or {}
    CL._save_state(st_q2)
    # the unlock fix list's SMALL-3: S2's re-check again right before the append and right before the save - a share-off that
    # lands after the scan (right after the queue's read, at the append itself) is never undone: no queue line, no 'since', its
    # stamp kept
    rows_q3 = CL.rows_for("a-trawler-1")[0]
    for at_ in ("read", "append"):
        st_q3 = CL._state()
        st_q3["since"], st_q3["share_off"], st_q3["sent"] = 12345.0, 1, {}
        CL._save_state(st_q3)
        CL._rewrite("queue.jsonl", [])
        keep_q3, keep_p3, n_q3, qp3 = CL._queue, CL._p, [], []

        def queue_off3(lines=None):
            got_ = keep_q3(lines)
            if at_ == "read" and not n_q3:
                n_q3.append(1)
                SL.set_setting("share", False)                  # (the page's share-off right after the queue's read - once:
            return got_                                         #  share_off reads the queue too)

        def path_off3(*a):
            if a == ("queue.jsonl",):
                qp3.append(1)                                   # (every queue path asked: 3 when the pre-append check stops it -
            if at_ == "append" and a == ("queue.jsonl",):       #  the key read, share_off's pending() and its remove; 6 if appended)
                n_q3.append(1)
                if len(n_q3) == 2:                              # (the run's 2nd path of queue.jsonl: the append itself)
                    SL.set_setting("share", False)
            return keep_p3(*a)
        CL._queue, CL._p = queue_off3, path_off3
        try:
            got_q3 = CL.queue_video("a-trawler-1")
        finally:
            CL._queue, CL._p = keep_q3, keep_p3
        st_q4 = CL._state()
        ok(bool(rows_q3) and got_q3 == 0 and CL.pending() == 0 and "since" not in st_q4 and st_q4.get("share_off") not in (None, 1)
           and (at_ != "read" or len(qp3) == 3),
           f"SMALL-3: sharing turned off at queue_video's {at_} - no queue line, no 'since' (12345 never back), the share-off's "
           f"stamp kept ({got_q3}, { {k: st_q4.get(k) for k in ('since', 'share_off')} })")
        SL.set_setting("share", "on")
    st_q4["sent"] = sent_keep or {}
    CL._save_state(st_q4)
    c4 = os.path.join(TMP, "short4.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=25:d=4", "-pix_fmt", "yuv420p",
                    "-c:v", "libx264", "-preset", "ultrafast", c4], capture_output=True, timeout=120)
    ok(os.path.isfile(c4) and "too short" in str(CL._short({"start": 0, "end": 8}, c4)) and CL._short({"start": 0, "end": 4}, c4) is None,
       "S3: a community clip's REAL length meets the normal fetch's rule - a 4 s file never fills an 8 s shot (slowed 2x), a 4 s one "
       "it may")
    hs4, heard4 = CL.HttpServer("http://127.0.0.1:9/lib"), []
    hs4.report = lambda rid, kind, timeout=CL.REPORT_S: (time.sleep(1.0), heard4.append((rid, kind)))
    t4 = time.time()
    CL._report(hs4, 990041, "dead")
    quick4 = time.time() - t4
    drained4 = CL.reports_drain(5)
    ok(quick4 < 0.3 and drained4 and heard4 == [(990041, "dead")],
       f"S4: a report to the owner's Worker never waits on it - one background thread sends it ({quick4:.2f} s to hand it over); the "
       f"round's end waits for what is queued (reports_drain)")
    import requests as _rq

    class _Ans:
        def __init__(self, j):
            self.j = j

        def raise_for_status(self):
            return None

        def json(self):
            return self.j
    answers5 = [{"error": {"code": "ratelimited", "info": "slow down"}}, {"batchcomplete": ""},
                {"query": {"pages": {"-1": {"title": "File:X.jpg", "missing": ""}}}},
                {"query": {"pages": {"7": {"title": "File:X.jpg", "imageinfo": [{"url": "https://upload.wikimedia.org/x.jpg", "extmetadata": {
                    "LicenseShortName": {"value": "CC BY-SA 4.0"}, "Artist": {"value": "<a href='x'>A. Person</a>"}}}]}}}}]
    got5, keep_get = [], _rq.get
    try:
        for a5 in answers5:
            _rq.get = lambda *a, **k: _Ans(a5)
            try:
                got5.append(CL._commons_file("File:X.jpg"))
            except CL.Gone:
                got5.append("Gone")
            except RuntimeError:
                got5.append("error")
    finally:
        _rq.get = keep_get
    ok(got5[:3] == ["error", "error", "Gone"] and isinstance(got5[3], dict) and got5[3]["license"] == "CC BY-SA 4.0"
       and got5[3]["author"].strip() == "A. Person" and got5[3]["file"] == "https://upload.wikimedia.org/x.jpg",
       f"re-review 5: a Commons API error or an answer with no page is an ordinary error - Gone (reported dead) ONLY when Commons marks "
       f"the page missing; a live file comes with its own licence + author ({got5[:3]})")

    # consent: the card's words follow the switch (D4), a page switch + sending only once told (D13), the narration stays here (D28)
    on_pc(LIBA, "member:aaa")
    with contextlib.closing(sqlite3.connect(os.path.join(SL.LIB, "index.db"))) as c:
        c.row_factory = sqlite3.Row
        it28 = dict(c.execute("SELECT * FROM items WHERE emb IS NOT NULL LIMIT 1").fetchone())
    it28.update(title="Roses of Picardy - metal detecting at Heathrow", channel="Field Finds", author="",
                names=json.dumps(["rose", "al", "Picardy", "Grandma Rose"]), subject="my grandmother's farm in Little Hampton",
                places=json.dumps([["Heathrow", ["England"]], ["Little Hampton", ["Sussex"]]]),
                species=json.dumps([["roses", "rosa gallica"]]), must_show="grandma rose waving at the plane", head="plane",
                about="grandma", entry=json.dumps({"query": "grandma rose concorde"}))
    r28 = CL.row_of(it28)
    ok(r28["names"] == ["Picardy"] and r28["places"] == [["Heathrow"]] and r28["species"] == [["roses"]] and r28["subject"] == ""
       and r28["must_show"] == "" and r28["query"] == "" and r28["about"] == "" and r28["head"] == "plane",
       f"D28 strict default (re-review 8): names / places / species / the subject only as WHOLE words of the source's own title / "
       f"channel ('rose' never inside 'Roses', 'al' never inside 'metal'; a place's state only when the title holds it too); the "
       f"thing's class always; must_show, the query, about never ({r28['names']}, {r28['places']}, {r28['species']}, {r28['subject']!r})")
    r28b, r28c = CL.row_of(dict(it28, subject="metal detecting")), CL.row_of(it28, reused=True)
    ok(r28b["subject"] == "metal detecting" and r28c["names"] == [] and r28c["places"] == [] and r28c["species"] == []
       and r28c["subject"] == "" and r28c["head"] == "plane",
       "D28 ...a subject the title holds goes; a clip reused from an OLDER video carries none of that video's words (re-review 8)")
    kc_ = CL._words_out({"title": "Walking tour of Little", "channel": "Hampton TV"})
    kc2_ = CL._words_out({"title": "A walk in Little Hampton", "channel": "Hampton TV"})
    ok(not kc_("places", "Little Hampton") and kc2_("places", "Little Hampton") and kc2_("names", "Hampton TV"),
       "D round 3, low c: whole words of ONE field - 'Little Hampton' never across the title 'Walking tour of Little' and the "
       "channel 'Hampton TV' (the Worker's wordsOut the same)")
    project("a-old-dogs", "A dog runs on the beach.", [(1, "A dog runs", "a dog running on a beach", ["dog beach"])], "dogs",
            channel="My Boats", niche="dogs", finished=True)
    add_item("a-old-dogs", 1, "dogbe111111", ["dog", "beach"], "A dog runs on the beach.", niche="niche:dogs")
    project("a-new-boats", "A dog on a boat deck.", [(1, "A dog on", "a dog on a boat deck", ["dog boat"])], "boats",
            channel="My Boats", niche="boats", finished=True)
    with SL._conn() as c:
        iid_ = c.execute("SELECT id FROM items WHERE src_id='dogbe111111'").fetchone()[0]
        c.execute("UPDATE items SET head='dog' WHERE id=?", (iid_,))
        c.execute("INSERT OR REPLACE INTO projects (slug, niche, label, chan, finished, ingested, kept, added, known) VALUES "
                  "(?,?,?,?,?,?,?,?,?)", ("a-new-boats", "niche:boats", "niche:boats", "channel:my boats", time.time(), time.time(), 1, 0, 1))
    SL.add_use(iid_, "a-new-boats", "channel:my boats", "niche:boats", 1, time.time(), "kept")
    rn_, ro_ = CL.rows_for("a-new-boats")[0], CL.rows_for("a-old-dogs")[0]
    ok(len(rn_) == 1 and rn_[0]["niche"] == "boats" and rn_[0]["head"] == "" and ro_[0]["niche"] == "dogs" and ro_[0]["head"] == "dog",
       f"D round 3, low d (finding E): a clip THIS video kept again from an older one carries this video's niche and none of the "
       f"older video's thing ({[(r_['niche'], r_['head']) for r_ in rn_]})")
    CL._rewrite("queue.jsonl", [{"key": "youtube|zz13|1|2", "at": 1, "row": {"platform": "youtube"}}])
    CL._TOLD = lambda: False
    try:
        n13 = CL.flush(srv=server("member:aaa"))
        st13, dl13 = "\n".join(CL.status_lines()), CL.done_line("a-trawler-1")
    finally:
        CL._TOLD = lambda: True
    ok(n13 == 0 and CL.pending() == 1 and "Keep sharing" in st13 and "Keep sharing" in dl13 and dl13.startswith("COMMUNITY LIBRARY:")
       and "What's new" not in dl13,
       "re-review 4: nothing is sent before the member chose Keep sharing - the clips wait on this PC, the status and app.status "
       "done say where to choose")
    CL._rewrite("queue.jsonl", [])
    from studio import whatsnew as W_
    keep_seen, keep_told = W_.seen, CL._TOLD
    CL._TOLD = None
    try:
        st4 = CL._state()
        st4.pop("told_at", None)
        CL._save_state(st4)
        W_.seen = lambda: {"2026-11-03-v3", "2026-12-01-community-library"}
        t_seen = CL.told()
        CL.consent(True)
        t_keep, s_keep = CL.told(), CL.sharing()
        CL._rewrite("queue.jsonl", [{"key": "youtube|zz14|1|2", "at": 1, "row": {"platform": "youtube"}}])
        CL.consent(False)
        t_off, s_off, q_off = CL.told(), CL.sharing(), CL.pending()
        SL.set_setting("share", "on")
    finally:
        W_.seen, CL._TOLD = keep_seen, keep_told
    ok(not t_seen and t_keep and s_keep and CL._state().get("told") == "off" and t_off and not s_off and q_off == 0,
       "re-review 4: a What's new popup closed - even on the community entry (closing ANY entry marks all seen) - leaves told() "
       "False; 'Keep sharing' records told_at; 'Turn off' records it too, turns sharing off and drops what waited")
    cm = SL.summary().get("community") or {}
    ok(set(cm) == {"on", "share", "told"} and cm["on"] is True and cm["share"] is True,
       f"D4 /api/smartlib carries the community library's state: on, the share switch, told ({cm})")
    from flask import Flask
    from app import smartlib_api as SAPI_
    fa_ = Flask("clib_consent")
    fa_.register_blueprint(SAPI_.bp)
    c_, H_ = fa_.test_client(), {"X-Studio": "1", "Content-Type": "application/json"}
    CL._rewrite("queue.jsonl", [{"key": "youtube|zz4|1|2", "at": 1, "row": {"platform": "youtube"}}])
    r4 = c_.post("/api/smartlib/settings", json={"share": False}, headers=H_)
    r4b = c_.post("/api/smartlib/settings", json={"share": "no"}, headers=H_)
    ok(r4.status_code == 200 and r4.get_json()["settings"]["share"] is False and r4.get_json()["community"]["share"] is False
       and CL.pending() == 0 and r4b.status_code == 400,
       "D13 the page's switch: POST /api/smartlib/settings {share: false} turns sharing off (what waited is dropped); a non-bool is 400")
    c_.post("/api/smartlib/settings", json={"share": True}, headers=H_)
    keep_told2, CL._TOLD = CL._TOLD, None
    try:
        st4 = CL._state()
        st4.pop("told_at", None)
        CL._save_state(st4)
        rc0 = c_.get("/api/smartlib", headers=H_)
        rc = c_.post("/api/smartlib/settings", json={"consent": "keep"}, headers=H_)
        rc2 = c_.post("/api/smartlib/settings", json={"consent": "maybe"}, headers=H_)
    finally:
        CL._TOLD = keep_told2
    ok(rc0.get_json()["community"]["told"] is False and rc.status_code == 200 and rc.get_json()["community"]["told"] is True
       and rc2.status_code == 400,
       "re-review 4: the card's buttons - POST /api/smartlib/settings {consent: keep | off} records the choice (told); anything "
       "else is 400")
    js = open(os.path.join(ROOT, "app", "static", "smartfinder.js"), encoding="utf-8").read()
    i18n_ok = all(all(k in json.load(open(os.path.join(ROOT, "app", "static", "i18n", lg + ".json"), encoding="utf-8"))
                      for k in ("sf.card_intro_shared", "sf.card_share", "sf.card_consent", "sf.card_consent_keep",
                                "sf.card_consent_off")) for lg in ("en", "fr", "de", "es", "nl", "pt-BR", "ar"))
    en_ = json.load(open(os.path.join(ROOT, "app", "static", "i18n", "en.json"), encoding="utf-8"))
    ok('cm.on && cm.share ? th("sf.card_intro_shared") : th("sf.card_intro")' in js
       and 'cm.on ? `<label><input type="checkbox" id="sfShare"' in js and 'body.share = $("#sfShare").checked' in js and i18n_ok
       and "cm.on && cm.share && !cm.told ?" in js and '{consent: "keep"}' in js and '{consent: "off"}' in js
       and "only when the source's own title already says it" in en_["sf.card_intro_shared"]
       and "Nothing is sent until you choose" in en_["sf.card_consent"]
       and "never shared" not in SL.__doc__.splitlines()[0],
       "D4 / D13 the Smart finder card: the shared wording while sharing is on, the switch only while the library is on (7 "
       "languages); smartlib's help no longer says 'never shared' above its share setting")
    tx_ = {lg: json.load(open(os.path.join(ROOT, "app", "static", "i18n", lg + ".json"), encoding="utf-8"))
           for lg in ("en", "fr", "de", "es", "nl", "pt-BR", "ar")}
    ok(all("CC BY-SA" in tx_[lg][k] and "CC0" in tx_[lg][k] for lg in tx_ for k in ("sf.card_intro_shared", "sf.card_consent"))
       and all(w in en_[k].lower() for k in ("sf.card_intro_shared", "sf.card_consent")
               for w in ("pictures", "public domain", "asking the library"))
       and "pictures" in en_["sf.card_share"],
       "TEXT-1: the card's licences CC0 to CC BY-SA in all 7 languages; the English texts name pictures, public domain and asking")

    # ================================================================ PRIVACY / NOPOST
    section("PRIVACY")
    bodies = []
    real_req = CL.HttpServer._post

    def spy(self, path, obj, timeout=25):
        bodies.append(json.dumps(obj))
        raise RuntimeError("no network in this test")
    CL.HttpServer._post = spy
    try:
        os.environ["YTA_COMMUNITY_DIR"] = ""
        os.environ["YTA_COMMUNITY_URL"] = "http://127.0.0.1:9/lib"
        on_pc(LIBA, "member:aaa")
        project("a-private", "My grandmother sailed this exact boat in nineteen fifty.", [(1, "My grandmother sailed", "an old sailing boat",
                ["old sailing boat"])], "family boats", channel="Grandma Sails", niche="boats", finished=True)
        add_item("a-private", 1, "priv1111111", ["old", "sailing", "boat"], "My grandmother sailed this exact boat in nineteen fifty.",
                 chan="channel:grandma sails", title="Old Sailing Boat")
        with SL._conn() as c:
            c.execute("UPDATE items SET places=?, species=?, names=? WHERE project='a-private'",
                      (json.dumps([["Little Hampton", ["Sussex"]]]), json.dumps([["tabby cat"]]), json.dumps(["Grandma Rose"])))
        CL.queue_video("a-private")
        CL.flush()
    finally:
        CL.HttpServer._post = real_req
        os.environ.pop("YTA_COMMUNITY_URL", None)
        os.environ["YTA_COMMUNITY_DIR"] = SRV
    allb = " ".join(bodies)
    ok(bodies and "priv1111111" in allb and "grandmother" not in allb.lower() and "grandma" not in allb.lower() and "a-private" not in allb,
       "the request body holds the source moment - no word of the script, no channel, no project")
    ok(not any(w in allb.lower() for w in ("little hampton", "sussex", "tabby", "ocean crossings")),
       "D28: no place, species or subject from the narration (none is in the source's own title) - re-review 8's PRIVACY check")
    for p in [os.path.join(ROOT, "studio", "communitylib.py")] + [x for x in [os.path.join(wsrc, "worker_lib.js")] if os.path.isfile(x)]:
        src = open(p, encoding="utf-8").read()
        ok(not re.search(r"\b(webbrowser|selenium|playwright|pyautogui|subprocess|googleapiclient)\b", src)
           and "youtube.com/upload" not in src and "studio.youtube.com" not in src, f"{os.path.basename(p)}: no browser driving, no YouTube upload")
    ok(not os.path.exists(os.path.join(ROOT, "owner", "communitylib")),
       "D12 the owner's Worker source is not in the members' repo (it lives in yta-admin owner/communitylib/)")
    ok(not WIRE_FAILED, f"WIRE ran to its end (S8: a dropped connection runs it once more) {WIRE_FAILED}")

    # ================================================================ REDO (2026-12-01: the community library on redo shots)
    section("REDO")
    os.environ["YTA_COMMUNITYLIB_UNLOCK"] = "1"                # (as every section: the tester's switch over the locked shipped one)
    SRVR = os.path.join(TMP, "index-redo")
    os.environ["YTA_COMMUNITY_DIR"] = SRVR
    on_pc(LIBA, "member:aaa")
    CL.LocalServer(SRVR, member="member:aaa").contribute(
        [r for r in CL.rows_for("a-trawler-1")[0] if r["src_id"] in ("trawl111111", "storm222222")])
    with contextlib.closing(sqlite3.connect(os.path.join(SRVR, "lib.db"))) as c:
        idr = {r[0]: r[1] for r in c.execute("SELECT src_id, id FROM lib_items")}
    on_pc(os.path.join(TMP, "pcR", "smart"), "member:rrr", "LIC-R")
    project("r-redo", "A trawler crosses a stormy sea. The trawler fights the stormy sea.",
            [(1, "A trawler crosses", "a trawler crossing a stormy sea", ["trawler stormy sea"]),
             (2, "The trawler fights", "a trawler crossing a stormy sea", ["trawler stormy sea"])],
            "ocean crossings", channel="Redo Lane", niche="boats")
    jw(os.path.join(PJ, "r-redo", "sources.json"),
       {"1": {"platform": "youtube", "id": "trawl111111", "title": "Trawler Stormy Sea - Ocean Crossings", "file": "media/shot_1.mp4",
              "from": 10.0, "to": 16.0, "kind": "video", "query": "community", "community": idr["trawl111111"]}})
    open(os.path.join(PJ, "r-redo", "media", "shot_1.mp4"), "wb").write(b"old")
    n_f = CL.plan_round("r-redo", say=lambda m: None)          # (a first fetch / a resume: only the shots with no clip yet)
    p_f = (CL.planned("r-redo", 1), CL.planned("r-redo", 2))
    CL.round_done("r-redo", say=lambda m: None)
    n_r, said_r = quiet(CL.plan_round, "r-redo", say=print, ids=[1], redo=True)
    p_r = ([r["community"] for _, _, r in CL.planned("r-redo", 1)], CL.planned("r-redo", 2))
    CL.round_done("r-redo", say=lambda m: None)
    mem_r = CL.refused_rows("r-redo")
    ok(n_f == 1 and not p_f[0] and p_f[1] and n_r == 1 and p_r[0] == [idr["storm222222"]] and not p_r[1]
       and "1 of 1 redo shots have clips" in said_r and mem_r.get("1") == {idr["trawl111111"]},
       f"a redo's round asks the index for exactly its shots, whatever clip they hold (a first fetch's: only shots with none) - "
       f"never the row the shot holds now, remembered for that shot in rejected.jsonl ({p_r[0]}, {mem_r})")
    CL._refused_here("r-redo", 1, idr["storm222222"], "a source cut / black flash in the part this shot shows")
    n_3, said_3 = quiet(CL.plan_round, "r-redo", say=print, ids=[1], redo=True)
    CL.round_done("r-redo", say=lambda m: None)
    rd_r, notes_r = SL._Round("r-redo", os.path.join("projects", "r-redo")), []
    CL.ask(rd_r, rd_r.plan["shots"][0], CL.server(), notes=notes_r)
    gone_r = {str(n_[0]) for n_ in notes_r if "refused it before" in str(n_[1])}
    ok(n_3 == 0 and "nothing in it fits" in said_3 and gone_r == {str(idr["trawl111111"]), str(idr["storm222222"])},
       f"a row the shot refused before (its own verdict at a take, the clip a redo replaced) is never offered to it again - "
       f"`communitylib search` says why ({sorted(gone_r)})")
    plan_rr = jr(os.path.join(PJ, "r-redo", "plan.json"))
    CL._refused_here("r-redo", 2, idr["storm222222"], "a cut", {"start": 99.0, "text": "Another line a re-plan gave shot 2"})
    ok(idr["storm222222"] not in CL.refused_rows("r-redo", plan=plan_rr).get("2", set())
       and idr["storm222222"] in CL.refused_rows("r-redo").get("2", set())
       and CL.refused_rows("r-redo", plan=plan_rr).get("1") == {idr["trawl111111"], idr["storm222222"]},
       "the memory follows the shot's LINE: a no kept for another line under the same shot id (a re-plan since) counts for nothing")
    project("r-take", "A trawler crosses a stormy sea.", [(1, "A trawler crosses", "a trawler crossing a stormy sea",
            ["trawler stormy sea"])], "ocean crossings", channel="Redo Take", niche="boats")
    CL.plan_round("r-take", say=lambda m: None)
    root_t = os.path.join("projects", "r-take")
    plan_t = jr(os.path.join(root_t, "plan.json"))
    cxt = types.SimpleNamespace(slug="r-take", media=os.path.join(root_t, "media"),
                                claims=F.Claims({}, {"1": plan_t["shots"][0]["start"]}, root=root_t))
    DOWNLOADS.clear()
    lb_t, lv_t = [], []
    e_bar = CL.lane_take(cxt, 0, plan_t["shots"][0], None, lb_t.append, bar=lambda v: False)
    dl_bar = list(DOWNLOADS)
    keep_cut = F.has_cut
    F.has_cut = lambda path, need: True                        # (every window: a cut in the part this shot shows)
    try:
        e_cut = CL.lane_take(cxt, 0, plan_t["shots"][0], None, lv_t.append)
    finally:
        F.has_cut = keep_cut
        CL.round_done("r-take", say=lambda m: None)
    mem_t = CL.refused_rows("r-take")
    ok(e_bar is None and not dl_bar and len(lb_t) == 2 and all("no better than the shot's old clip" in m for m in lb_t),
       "lane_take's bar (a redo's SOFT miss: the tier's own rule): a row whose stored frames show the line no better than the old "
       "clip is never downloaded")
    ok(e_cut is None and sorted(d[0] for d in DOWNLOADS) == ["storm222222", "trawl111111"]
       and mem_t.get("1") == {idr["trawl111111"], idr["storm222222"]}
       and not ({str(idr["trawl111111"]), str(idr["storm222222"])} & set(CL._local_bad())),
       f"the shot's own verdict at a take (a cut in the part it shows) is kept for THAT shot (rejected.jsonl) - never a mark that "
       f"leaves the row out for every shot on this PC ({mem_t})")
    # (the hardlib review) a verdict on the shot's WORDS - its real frames under the floor, close to their stored score (D21: "left
    # out for this shot only"; gate.wanted = its must_show + first two searches) - is kept WITH those words: the same searches (a
    # resume) never download the row again, the review's redo that rewrites them is offered it again
    project("r-floor", "A trawler crosses a stormy sea.", [(1, "A trawler crosses", "a trawler crossing a stormy sea",
            ["trawler stormy sea"])], "ocean crossings", channel="Redo Floor", niche="boats")
    CL.plan_round("r-floor", say=lambda m: None)
    root_f = os.path.join("projects", "r-floor")
    plan_f = jr(os.path.join(root_f, "plan.json"))
    pf = CL._PLANS["r-floor"]
    pf.cands["1"] = [(rank, 0.31, r) for rank, v, r in pf.cands.get("1") or []]   # (stored frames just over the floor: a real
    #                                                                                 score of 0.29 is a near miss, never "wrong")
    cxf = types.SimpleNamespace(slug="r-floor", media=os.path.join(root_f, "media"),
                                claims=F.Claims({}, {"1": plan_f["shots"][0]["start"]}, root=root_f))
    keep_rs, lf_ = CL._real_score, []
    CL._real_score = lambda rd, s, path: 0.29
    DOWNLOADS.clear()
    try:
        e_floor = CL.lane_take(cxf, 0, plan_f["shots"][0], None, lf_.append)
    finally:
        CL._real_score = keep_rs
        CL.round_done("r-floor", say=lambda m: None)
    rows_f = [x for x in (json.loads(y) for y in open(os.path.join(PJ, "r-floor", "rejected.jsonl"), encoding="utf-8"))
              if x.get("community")]
    pair_f = {idr["trawl111111"], idr["storm222222"]}
    n_same = CL.plan_round("r-floor", say=lambda m: None)      # (a resume: the same searches)
    CL.round_done("r-floor", say=lambda m: None)
    ok(e_floor is None and len(DOWNLOADS) == 2 and sum("close to its stored frames" in m for m in lf_) == 2
       and len(rows_f) == 2 and all(x.get("words") and x.get("line") for x in rows_f)
       and CL.refused_rows("r-floor", plan=plan_f).get("1") == pair_f and n_same == 0
       and not ({str(c_) for c_ in pair_f} & set(CL._local_bad())),
       f"a near miss under the floor (real 0.29, stored 0.31) is kept for that shot WITH its words: a resume with the same "
       f"searches never downloads it again ({n_same} shots with rows) - and it is no mark for every shot "
       f"({[(x.get('words'), x.get('line')) for x in rows_f]})")
    CL._refused_here("r-floor", 1, idr["storm222222"], "a source cut / black flash in the part this shot shows", plan_f["shots"][0])
    plan_f2 = json.loads(json.dumps(plan_f))
    plan_f2["shots"][0]["queries"] = ["fishing trawler storm waves", "trawler stormy sea"]   # (the review's redo: new searches)
    jw(os.path.join(PJ, "r-floor", "plan.json"), plan_f2)
    n_f2, said_f2 = quiet(CL.plan_round, "r-floor", say=print, ids=[1], redo=True)
    p_f2 = sorted(r["community"] for _, _, r in CL.planned("r-floor", 1))
    CL.round_done("r-floor", say=lambda m: None)
    ok(CL.refused_rows("r-floor", plan=plan_f2).get("1") == {idr["storm222222"]}
       and CL.refused_rows("r-floor", plan=plan_f).get("1") == pair_f and n_f2 == 1 and p_f2 == [idr["trawl111111"]],
       f"the review's redo rewrote its searches: the floor verdict was made on other words - the row is offered again ({p_f2}); "
       f"a verdict that holds for any words (a cut in the part it shows) still keeps its row out")
    project("r-render", "A trawler crosses a stormy sea.", [(1, "A trawler crosses", "a trawler crossing a stormy sea",
            ["trawler stormy sea"])], "ocean crossings", channel="Redo Render", niche="boats")
    CL.plan_round("r-render", say=lambda m: None)
    root_g = os.path.join("projects", "r-render")
    plan_g = jr(os.path.join(root_g, "plan.json"))
    cxg = types.SimpleNamespace(slug="r-render", media=os.path.join(root_g, "media"),
                                claims=F.Claims({}, {"1": plan_g["shots"][0]["start"]}, root=root_g))
    keep_sp = G.slide_prob                                     # (the picture check's render score, above the shot's wanted score)
    G.slide_prob = lambda path, ws=None, lt="": (0.5, "a 3D render / architectural visualisation, not real footage (picture check: "
                                                     f"render 0.500 vs wanted {float(ws or 0):.3f})")
    try:
        e_render = CL.lane_take(cxg, 0, plan_g["shots"][0], None, lambda m: None)
    finally:
        G.slide_prob = keep_sp
        CL.round_done("r-render", say=lambda m: None)
    rows_g = [x for x in (json.loads(y) for y in open(os.path.join(PJ, "r-render", "rejected.jsonl"), encoding="utf-8"))
              if x.get("community")]
    plan_g2 = json.loads(json.dumps(plan_g))
    plan_g2["shots"][0]["queries"] = ["fishing trawler storm waves"]
    ok(e_render is None and len(rows_g) == 2 and all(x.get("words") and "vs wanted" in str(x.get("reason")) for x in rows_g)
       and CL.refused_rows("r-render", plan=plan_g).get("1") == pair_f and not CL.refused_rows("r-render", plan=plan_g2)
       and CL._on_words("slide / document page, not footage (picture check: slide 0.40 vs wanted 0.310)")
       and not CL._on_words("a source cut / black flash in the part this shot shows (its first 7.0 s)")
       and not CL._on_words("too short - the file holds 3.0 s for a 6.0 s shot")
       and open(os.path.join(ROOT, "studio", "gate.py"), encoding="utf-8").read().count("vs wanted {ws:.3f})") == 2,
       "the picture check's slide / render verdict (gate.slide_prob: against the shot's wanted score) is one on its words too - "
       "kept with them, gone with new searches; a cut or a length is not")
    fsrc = open(os.path.join(ROOT, "studio", "fetch.py"), encoding="utf-8").read()
    i_t = fsrc.find("tier = _smart_tier(cx)", fsrc.find("entry = _film_pick(cx, si, sid, shot, say, any_line=empty)"))
    i_rt = fsrc.find("_CL.lane_take(cx, si, shot, rt, say, bar=cbar)")
    ok("communitylib.plan_round(slug, ids=[int(x) for x in redo], redo=True)" in fsrc and 0 < i_t < i_rt
       and fsrc.find("_CL.lane_take(cx, si, shot, rt, say)") < i_t,
       "fetch's wiring: a redo's plan_round before the lanes; its shots take their rows AFTER the member's own library tier (the "
       "first fetch's order), the first fetch's lane_take where it was")
    print(f"ALL OK ({N[0]} checks)")
finally:
    os.chdir(ROOT)
    shutil.rmtree(TMP, ignore_errors=True)
