"""GTA 6 POLL SPEED (2026-11-22, a member's bug report with his own py-spy profile: on the GTA 6 Farm page whole sections - "Pick
today's video", the live box - kept going blank and coming back, the studio server sat at 100 % of a core; /api/gta6 and
/api/livehunt?ctx=gta6 timed out, /api/live?ctx=gta6&m=6 took 58 s). Every page poll worked out the suggestions of every cue of every
GTA script again (studio/gta6.py capture -> cue_check -> moments_for -> shots -> shot_list + _score, from livehunt's ranking through
livememory.ideas and from the page's view through gtafill.due / capture_view). studio/gta6.py "poll caches" + studio/statcache.py
keep each step's result on what it is made of (stat signatures + content tokens, never a timer alone). On a synthetic library in a
temp folder (~250 moments: the 6 pack videos + My gameplay, 10 GTA scripts of 30 cues) this checks:
  0. studio.statcache: sig / racy / cp, Memo's one computation per key (8 threads, a value not kept, a computation that raises)
  1. the cached answers are EXACTLY the plain ones (YTA_GTA6_NOCACHE=1): every shot list, gameplay_list, shots, moments_for, cue_check,
     capture (GTA 6 + the GTA 5 rehearsal), cap_state, pack, the page's checklist (capture_view), the AI fill's block + due, the clip
     memory's ideas, the hunter's title fit + score
  2. a repeated poll that finds nothing changed is at least 10x faster than the first (all timings printed, the plain path's too)
  3. callers get copies: changing what one gets never changes the next answer
  4. a change shows on the next poll (and only the plain answer is ever given): a script edited / added / removed, a tags.json,
     shots.json, the pack videos on this PC, the age refusals, the member's switch, a fill's take (no new suggestion: the shot list's
     token stays); a same-size rewrite in the same clock tick (the racy rule - and without it the same rewrite IS missed: the check is real)
  5. 8 polls at once from a cold start give the plain answers
  6. the page's routes (Flask test client): GET /api/gta6, /api/livehunt?ctx=gta6, /api/live?ctx=gta6&m=6 - answered, timed
  (the review of 2026-11-22:)
  7. a capture list is worked out from exactly what its key was read from: a save landing between the key and the work (text A ->
     B -> A), the script's Turn off then Turn on in that window, a refused read of the format file - the next polls give the plain
     answers (the list was kept under the OLD key and served again); a cold list reads its script / meta.json / format once each
  8. 150 more recordings, the member's switch never chosen: a warm round of the page's polls reads none of My gameplay's meta.json
     files (the consent mode read every one for every script, every poll) - timed against the switch on
  9. /api/gta6 reads state.json once for every recording's tag job (it parsed it once per recording: N x N) - the reads per view do
     not grow with the recordings; each other process is asked once a view, a job silent for 2 h never
    .venv\\Scripts\\python.exe tools\\gta6_pollspeed_selftest.py      -> "ALL OK (N checks)" or the failed checks (exit 1)
No network (a connection out fails the run), no background job, temp folders only - nothing of this PC's library is written."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import json, os, random, re, shutil, socket, sys, tempfile, threading, time, traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="g6poll_")
LIB = os.path.join(TMP, "library", "gta6")
os.environ.update(YTA_SCRIPT_LAB=os.path.join(TMP, "lab"), YTA_LIVE_MEMORY_DIR=os.path.join(TMP, "live"),
                  YTA_HUNT_DIR=os.path.join(TMP, "hunt"), YTA_HUNT_SEEDS=os.path.join(TMP, "live_streamers.json"),
                  YTA_LIVE_NO_BRAIN="1", HF_HUB_OFFLINE="1")
for _k in ("YTA_GTA6_NOCACHE", "YTA_GTA6_TODAY", "YTA_GTA6_NOW", "YTA_LIVE_FREE_GB_FAKE"):
    os.environ.pop(_k, None)
NET = []


def _no_net(self, addr, _real=socket.socket.connect):
    host = addr[0] if isinstance(addr, tuple) else addr
    if host not in ("127.0.0.1", "::1", "localhost", "", None):
        NET.append(str(host)); raise OSError(f"gta6_pollspeed_selftest: no network ({host})")
    return _real(self, addr)


socket.socket.connect = _no_net
from studio import gta6 as G, gtacue as GC, gtafill as GF, gta6lab as LB, livehunt as LH, livememory as LM, livewatch as LW  # noqa: E402
from studio import jsonio as JIO, scripter as SC, statcache as SCC  # noqa: E402

N, BAD = [0], []


def ok(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what); print("FAIL", what, flush=True)
    else:
        print("  ok ", what[:160], flush=True)
    return bool(cond)


def section(t):
    print(f"\n== {t}", flush=True)


def jw(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(obj, fh)


def age_all(sec=600):
    """every file of the temp library changed `sec` s ago (outside statcache's racy window: the caches keep what they read)"""
    t = time.time() - sec
    for d, _ds, fs in os.walk(TMP):
        for f in fs:
            try:
                os.utime(os.path.join(d, f), (t, t))
            except OSError:
                pass


# ------------------------------------------------------------------------------------------------ the isolated library
KEEP = dict(root=G.ROOT, shots=G.SHOTS_P, media=G.MEDIA_D, cat=G.CAT_D, gp=G.GP_D, state=G.STATE_P, news=G.NEWS_P, heat=G.HEAT_P,
            extra=G.EXTRA_P, watch=G.WATCH_P, notes=G.NOTES_P, bg=G._bg, blk=G._yt_blocked, croot=GC.ROOT, find=GC.FIND_D, lab=LB.LAB_D,
            proj=LW.PROJ, kick=GF.kick)
G._yt_blocked = lambda: ""                                          # (this PC's own YouTube block note never decides a check here)
G.ROOT = TMP
G.SHOTS_P, G.MEDIA_D, G.CAT_D = os.path.join(LIB, "pack", "shots.json"), os.path.join(LIB, "pack", "media"), os.path.join(LIB, "pack", "cat")
G.GP_D, G.STATE_P = os.path.join(LIB, "gameplay"), os.path.join(LIB, "state.json")
G.NEWS_P, G.HEAT_P = os.path.join(LIB, "news", "news.json"), os.path.join(LIB, "heat.json")
G.EXTRA_P, G.WATCH_P, G.NOTES_P = os.path.join(LIB, "pack_extra.json"), os.path.join(LIB, "official_watch.json"), os.path.join(LIB, "notes.md")
G._bg = lambda *a, **k: None                                        # (the page's view starts no background job here)
GC.ROOT, GC.FIND_D = TMP, os.path.join(TMP, "research", "gta_cues", "finds")
LB.LAB_D, LW.PROJ = os.path.join(LIB, "lab"), os.path.join(TMP, "projects")
KICKS = []
GF.kick = lambda *a, **k: KICKS.append((a, k))                     # (due() decides, nothing is started)

R = random.Random(1122)
NOW = time.time()
WHO = [("Jason", ["jason"]), ("Lucia", ["lucia"]), ("Jason and Lucia", ["jason", "lucia"]), ("a man in a cap", None),
       ("a woman in sunglasses", None), ("a police officer", None), ("two bikers", None), ("a crowd of tourists", None),
       ("a street vendor", None), ("an old fisherman", None)]
DOING = ["driving a red convertible", "running along the boardwalk", "robbing a convenience store", "dancing in a neon nightclub",
         "fishing off a wooden pier", "riding an airboat through the swamp", "watching the sunset", "filming a selfie on a phone",
         "racing a speedboat past yachts", "waiting at a gas station", "climbing a water tower", "lifting weights at a beach gym",
         "chased by police cars", "counting cash in a motel room", "flying a helicopter over the city", "walking through a shopping mall",
         "skating past palm trees", "loading a pickup truck", "hiding behind a dumpster", "posing for a photo on a yacht"]
WHERE = [("on Ocean Drive", "vice_city"), ("at the Vice Beach marina", "vice_city"), ("in Grassrivers", "grassrivers"),
         ("in Port Gellhorn", "port_gellhorn"), ("in the Leonida Keys", "leonida_keys"), ("near Mount Kalaga", "mount_kalaga"),
         ("in Ambrosia", "ambrosia"), ("downtown", "vice_city"), ("under a highway bridge", None), ("at a strip mall", None)]
WHEN = ["at night", "at golden hour", "in the rain", "at noon", "at dawn", "", "", ""]
FRAME = ["wide shot", "close-up", "aerial view", "tracking shot", "", ""]
FORMATS = ["secrets", "tips", "map", "systems", "confirmed", "before_you_play", "five_vs_six", "money", "day_one", "overanalyze"]
COUNTS = {"trailer1": 40, "trailer2": 50, "launch": 40, "coverart": 8, "preload": 22, "extended": 72}


def moment(a, b, who=None, act=None, where=None, when=None):
    who, wl = who or R.choice(WHO)
    act, (wh, pl) = act or R.choice(DOING), where or R.choice(WHERE)
    when = R.choice(WHEN) if when is None else when
    fr = R.choice(FRAME)
    d = " ".join(x for x in (who, act, wh, when) if x) + (", " + fr if fr else "")
    s = {"a": round(a, 2), "b": round(b, 2), "d": d[0].upper() + d[1:],
         "tags": list(dict.fromkeys(w for w in re.findall(r"[a-z]+", (act + " " + when).lower()) if len(w) > 3))[:6]}
    if pl:
        s["place"] = pl
    if wl:
        s["who"] = list(wl)
    if "robbing" in act or "chased" in act:
        s["violence"] = 1
    if when == "at night" and R.random() < 0.4:
        s["dark"] = True
    return s


def build_pack():
    vids = {}
    for o in G.farm()["official"]:
        n = COUNTS.get(o["name"], 30)
        shots = [{"a": 0.0, "b": 2.5, "d": "Title card with the GTA VI logo on black", "tags": ["logo", "title", "text"], "text": True,
                  "dark": True}]
        t = 2.5
        for _ in range(n - 1):
            ln = round(R.uniform(1.5, 6.0), 2)
            shots.append(moment(t, t + ln))
            t += ln
        vids[o["name"]] = {"id": o["id"], "title": o.get("title") or o["name"], "seconds": round(t, 1), "shots": shots}
    jw(G.SHOTS_P, {"v": 3, "videos": vids})
    os.makedirs(G.MEDIA_D, exist_ok=True)
    for name in vids:
        if name != "extended":                                       # (the Extended Look is not on this PC: YouTube refused it for age)
            open(os.path.join(G.MEDIA_D, name + ".mp4"), "wb").close()
    jw(G.STATE_P, {"download": {"status": "done", "failed": {"extended": "age"}, "t": NOW - 9000}, "fill_jitter": {"min": 3.0, "t": NOW}})
    return vids


PACK = build_pack()
PACK_IDS = [f"{n}:{float(s['a']):.2f}" for n, v in PACK.items() for s in v["shots"]]
PACK_D = {f"{n}:{float(s['a']):.2f}": s["d"] for n, v in PACK.items() for s in v["shots"]}
SIDS = [f"1122-s{i:02d}aa" for i in range(1, 11)]
FLAMINGO = "Lucia feeding a pink flamingo by the canal"            # (gp1's moment 1 - script 1's cue 30 asks for it: section 4)


def gp(gid, meta, shots):
    jw(os.path.join(G.GP_D, gid, "meta.json"), meta)
    jw(os.path.join(G.GP_D, gid, "tags.json"), {"shots": shots, "tagged": NOW - 8000})


def build_gameplay():
    s1 = [{"a": 0.0, "b": 6.0, "d": FLAMINGO, "tags": ["flamingo", "canal", "lucia"], "who": ["lucia"], "place": "vice_city"}]
    s1 += [moment(6.0 * k, 6.0 * k + 6.0) for k in range(1, 9)]
    gp("1120-a1b2c3", {"name": "my sunset drive", "file": "clip.mp4", "added": NOW - 5000, "seconds": 54.0, "cue": "cue03",
                       "script": SIDS[0]}, s1)
    gp("1121-b2c3d4", {"name": "their airboat clip", "file": "clip.mp4", "added": NOW - 4000, "seconds": 30.0, "cue": "cue05",
                       "script": SIDS[0], "creator": {"via": "link", "channel": "Chan B", "checked": True, "t": 12,
                                                      "url": "https://www.youtube.com/watch?v=abcdefghijk",
                                                      "ok": {"t": NOW - 4000, "via": "page"}}},
       [moment(5.0 * k, 5.0 * k + 5.0) for k in range(6)])
    gp("1121-c3d4e5", {"name": "gta5 rehearsal", "file": "clip.mp4", "added": NOW - 3000, "seconds": 30.0, "game": "gta5", "cue": "cue02"},
       [moment(5.0 * k, 5.0 * k + 5.0) for k in range(6)])
    gp("1122-d4e5f6", {"name": "Claude's pick", "file": "clip.mp4", "added": NOW - 2000, "seconds": 20.0, "cue": "cue07",
                       "script": SIDS[1], "creator": {"via": "find", "fill": True, "channel": "Chan D", "checked": True, "t": 40}},
       [moment(5.0 * k, 5.0 * k + 5.0) for k in range(4)])
    open(os.path.join(G.GP_D, "tmp_upload.mp4"), "wb").close()      # (a page upload on its way in: a file in the folder, no recording)


def script_md(i, n_cues=30, extra=None, caps_at=()):
    """a GTA script of n_cues sentences, each with its ## SHOTS row: capture rows (an id / bare / the words of an official moment - a
    suggestion), pack rows, devices, creator clips and a vague one; caps_at = the sentences that are always "capture cueNN" """
    r = random.Random(1000 + i)
    sents, rows, caps = [], [], 0
    for n in range(1, n_cues + 1):
        who, _wl = r.choice(WHO)
        act, (wh, _pl), when = r.choice(DOING), r.choice(WHERE), r.choice(WHEN)
        sent = (" ".join(x for x in (who, act, wh, when) if x) + ".")
        sent = sent[0].upper() + sent[1:]
        roll = 0.0 if n in caps_at else r.random()
        if roll < 0.35:
            on, src = f"{who} {act} {wh}, {when or 'daytime'}", f"capture cue{n:02d}"
        elif roll < 0.5:
            on, src = PACK_D[r.choice(PACK_IDS)], "capture"
        elif roll < 0.7:
            pid = r.choice(PACK_IDS)
            on, src = PACK_D[pid], f"pack {pid}"
        elif roll < 0.82:
            on, src = "a map of Leonida with the spot marked", "device map of Leonida"
        elif roll < 0.92:
            on, src = f"{who} {act} {wh}", "creator clip"
        else:
            on, src = "gameplay", "whatever"
        caps += src.startswith(("capture", "creator", "whatever"))
        sents.append(sent)
        rows.append(f"{n} | SAYS: {' '.join(sent.split()[:5])} | ON SCREEN: {on} | SOURCE: {src}")
    for k, (sent, on, src) in enumerate(extra or [], n_cues + 1):
        sents.append(sent)
        rows.append(f"{k} | SAYS: {' '.join(sent.split()[:5])} | ON SCREEN: {on} | SOURCE: {src}")
        caps += 1
    return (f"# GTA 6 secrets #{i}\nTITLES: a | b | c\n## SCRIPT\n" + " ".join(sents) + "\n## SHOTS\n" + "\n".join(rows) +
            "\n## BEATS\n0 | hook | open loop | the swamp\n"), caps


def put_script(sid, md, caps, title, created, catalog="gta6:secrets", short=False):
    os.makedirs(SC.D("scripts", sid), exist_ok=True)
    with open(SC.D("scripts", sid, "script.md"), "w", encoding="utf-8") as fh:
        fh.write(md)
    jw(SC.D("scripts", sid, "meta.json"), {"title": title, "catalog": catalog, "created": created, "cues": {"captures": caps},
                                           **({"short": True} if short else {})})


def build_scripts():
    for i, sid in enumerate(SIDS, 1):
        extra = [("Lucia stops by the canal.", "a pink flamingo by the canal", "capture")] if i == 1 else None
        md, caps = script_md(i, extra=extra, caps_at=(3, 5) if i == 1 else ())   # (My gameplay's cue03 / cue05 are script 1's shots)
        put_script(sid, md, caps, f"GTA 6 secrets #{i}", NOW - 100000 + i * 1000, "gta6:" + FORMATS[(i - 1) % len(FORMATS)])
    md, caps = script_md(50, 6)
    put_script("1122-shortaa", md, caps, "a Short", NOW, short=True)                 # (a Short: never a capture list)
    put_script("1122-otheraa", md, caps, "not GTA", NOW, catalog="0101-my-format")   # (another niche's script)
    put_script("1122-noshots", "# T\n## SCRIPT\nOne line. Two lines.\n", 0, "no shots", NOW - 50)
    for sid in (SIDS[1], SIDS[3]):                                    # (2 scripts with shots queued for the fill: due()'s candidates)
        jw(os.path.join(os.path.dirname(G._cap_p(sid)), "fill.json"),
           {"v": 1, "sid": sid, "games": {"gta6": {"shots": {"cue01": {"state": "queued", "t": NOW - 100}}}}, "runs": []})


def build_rest():
    jw(GC.consent_p(), {"on": True, "t": NOW - 7200, "notice": "x", "notice_key": "gta6.ai.notice", "notice_lang": "en", "via": "page"})
    jw(os.path.join(LB.LAB_D, "ideas.json"), {"ideas": [
        {"id": "i1122000000aa01", "created": NOW - 600, "status": "new", "versions": [
            {"title": "Every airboat secret in Grassrivers", "idea": "the swamp routes streamers found", "format": "map"}]},
        {"id": "i1122000000aa02", "created": NOW - 500, "status": "new", "versions": [
            {"title": "The best nightclubs of Vice City", "idea": "neon dance floors and their secrets", "format": "secrets"}]},
        {"id": "i1122000000aa03", "created": NOW - 400, "status": "dismissed", "versions": [{"title": "gone", "idea": "x"}]}]})
    jw(os.environ["YTA_HUNT_SEEDS"], {"streamers": [{"login": f"gtastreamer{k:02d}", "platform": "twitch", "lang": "en",
                                                     "games": ["gta6"], "why": "test"} for k in range(20)]})


build_gameplay()
build_scripts()
build_rest()
age_all()
TITLES = ["GTA 6 police chase in Vice City", "Lucia dancing in a neon nightclub - day one", "first reactions!!",
          "fishing off the pier at golden hour", "airboat swamp run in Grassrivers", "100% map explore", "robbing every store",
          "GTA 6 story mode playthrough", "helicopter over the city at night", "speedboat race past yachts", "just chatting",
          "GTA 6 easter eggs and secrets", "money glitch??", "the boardwalk skate", "Port Gellhorn tour", "Mount Kalaga hike",
          "gas station robbery speedrun", "motel room cash count", "a pink flamingo by the canal", "GTA 6 vs GTA 5"]
ROWS = [{"title": t, "category": "Grand Theft Auto VI", "cpm": 40 + 7 * k, "chatters": 150 + 20 * k, "growth": 1.1, "since": NOW - 900 - k,
         "start_seen": True, "lang": "en", "stance": "unknown", "farmed_last": None, "farming": None, "site": "twitch"}
        for k, t in enumerate(TITLES)]


def _strip(cap):
    return dict(cap, made=None) if isinstance(cap, dict) else cap


def _try(fn, *a, **k):
    try:
        return fn(*a, **k)
    except SystemExit as e:
        return f"SystemExit: {e}"


def answers():
    """everything the caches stand in front of, as one value (capture's "made" is the time of the call: left out)"""
    GF._DUE.update(t=0.0)                                            # (due's own 30-s throttle: every poll here works it out)
    ids = LM.ideas("gta6")
    pins, launched = LH._pins(), LH._launch().get("launched")
    st = LH.settings()
    mds = {sid: open(SC.D("scripts", sid, "script.md"), encoding="utf-8").read() for sid in SIDS if os.path.exists(SC.D("scripts", sid, "script.md"))}
    qs = ["a police chase at night in vice city", "a pink flamingo by the canal", "an airboat in the swamp", "the GTA VI logo", "x", ""]
    return {
        "sl": G.shot_list(True, False), "sl_local_older": G.shot_list(True, True, older=True), "sl_pack": G.shot_list(False, False),
        "gl": G.gameplay_list(), "shots": [G.shots(q, 12) for q in qs], "shots_local": [G.shots(q, 6, True, True) for q in qs],
        "mf": [G.moments_for(q, n) for q in qs for n in (1, 3, 8)],
        "cc": {sid: G.cue_check(md) for sid, md in mds.items()},
        "cap": {sid: _strip(_try(G.capture, sid, None, False)) for sid in SIDS + ["1122-noshots", "1122-nosuchone"]},
        "cap5": {sid: _strip(_try(G.capture, sid, "gta5", False)) for sid in SIDS[:3]},
        "cs": {sid: G.cap_state(sid) for sid in SIDS}, "pack": G.pack(),
        "own": GC.own_clips(), "modes": [GC.script_mode(sid) for sid in SIDS],
        "cv": G.capture_view(), "cv5": G.capture_view("gta5"), "ai": GF.view(), "due": GF.due(),
        "ideas": ids, "fit": [LH.fit(t, ids, pins) for t in TITLES],
        "score": [LH.score(r, "gta6", st, NOW, ids, pins, launched)[:3] for r in ROWS]}


def poll():
    """what one round of the page's polls works out of the chain (the member's py-spy), as the page does it: GET /api/gta6's view -
    the checklist, the AI fill's block and due() (behind its own 30-s throttle, as _fill_bg reaches it), in ONE poll scope as
    app/gta6_api._view opens it - and GET /api/livehunt's clip memory ideas (the hunter's ranking reads them). (answers() checks the
    GTA 5 checklist and a due() worked out every time)"""
    with G.poll_scope():
        out = [G.capture_view(), GF.view(), GF.due()]
    return out + [LM.ideas("gta6")]


def rank():
    """the hunter's own per-row work on top: 20 live titles scored against those ideas (their titles change every round)"""
    ids = LM.ideas("gta6")
    pins, launched, st = LH._pins(), LH._launch().get("launched"), LH.settings()
    return [LH.score(r, "gta6", st, NOW, ids, pins, launched)[:3] for r in ROWS]


def cold():
    """every cache empty - the plain path's own ones too (a studio just started)"""
    G.poll_cache_clear()
    with LM._M_LOCK:
        LM._M.clear(); LM._RJK.clear(); LM._CUE_RX.clear()
    GF._VIEW.update(k=None, v=None)
    GF._DUE.update(t=0.0, k=None, v=None)


def plain(fn, *a):
    """fn(*a) with every poll cache off (YTA_GTA6_NOCACHE=1) and cold - today's answer"""
    os.environ["YTA_GTA6_NOCACHE"] = "1"
    try:
        cold()
        return fn(*a)
    finally:
        os.environ.pop("YTA_GTA6_NOCACHE", None)
        cold()


def timed(fn, *a):
    t = time.perf_counter()
    v = fn(*a)
    return v, time.perf_counter() - t


def same_as_plain(what):
    """the cached answers now (the caches warm from before the change) == the plain answers of the same files; then warm again on
    them (the next change meets full caches)"""
    cached = answers()
    ref = plain(answers)
    diff = [k for k in ref if ref[k] != cached.get(k)]
    ok(not diff, f"{what}: the cached answers are the plain ones" + (f" - differ: {diff}" if diff else ""))
    answers()
    return cached, ref


def swap_same_size(raw):
    """the flamingo moment re-described with the SAME number of bytes (no word the flamingo shot asks for left)"""
    out = raw.replace("pink flamingo by the canal", "grey heron at the old dock").replace('"flamingo"', '"pelicans"').replace('"canal"', '"docks"')
    assert len(out.encode("utf-8")) == len(raw.encode("utf-8")) and out != raw
    return out


try:
    # ------------------------------------------------------------------------------------------------ 0. statcache
    section("0. studio.statcache: sig / racy / cp, Memo (one computation per key)")
    p0 = os.path.join(TMP, "sig.txt")
    open(p0, "w").write("abc")
    s0 = SCC.sig(p0)
    ok(s0 and s0[1] == 3 and SCC.sig(os.path.join(TMP, "nope")) is None and SCC.racy(s0) and not SCC.racy(None),
       f"sig = (mtime_ns, size, id), None for a missing file; a file written now is racy ({s0})")
    os.utime(p0, (time.time() - 60, time.time() - 60))
    fut = time.time() + 3600
    os.utime(os.path.join(TMP, "sig.txt"), (fut, fut))
    ok(not SCC.racy(SCC.sig(p0)), "a time in the future is no recent change (a rewrite now would carry the time of now)")
    x = {"a": [1, {"b": 2}], "t": (1, [2]), "s": {3}, "f": frozenset({4})}
    y = SCC.cp(x)
    y["a"][1]["b"] = 9; y["t"][1].append(3); y["s"].add(5)
    ok(x == {"a": [1, {"b": 2}], "t": (1, [2]), "s": {3}, "f": frozenset({4})} and y["f"] is x["f"],
       "cp: dicts / lists / tuples / sets new all the way down, immutable leaves shared")
    m = SCC.Memo(4)
    calls, got = [], []

    def slow():
        calls.append(1); time.sleep(0.3); return {"v": len(calls)}
    ths = [threading.Thread(target=lambda: got.append(m.get("k", slow))) for _ in range(8)]
    [t.start() for t in ths]; [t.join() for t in ths]
    ok(len(calls) == 1 and len(got) == 8 and all(g is got[0] for g in got) and len(m) == 1,
       f"8 threads ask for one key at once: ONE computation, all get its value ({len(calls)} call(s))")
    calls.clear(); got.clear()
    ths = [threading.Thread(target=lambda: got.append(m.get("k2", slow, keep=lambda: False))) for _ in range(8)]
    [t.start() for t in ths]; [t.join() for t in ths]
    ok(len(calls) == 1 and len(got) == 8 and len(m) == 1, f"a value not kept (keep false) is still handed to the waiters, never kept "
                                                          f"({len(calls)} call(s), {len(m)} kept)")
    errs = []

    def boom():
        time.sleep(0.1); raise ValueError("boom")

    def ask():
        try:
            m.get("k3", boom)
        except ValueError:
            errs.append(1)
    ths = [threading.Thread(target=ask) for _ in range(4)]
    [t.start() for t in ths]; [t.join(10) for t in ths]
    ok(len(errs) == 4 and not any(t.is_alive() for t in ths) and len(m) == 1, "a computation that raises: never kept, nobody waits forever")
    box = []
    th = threading.Thread(target=lambda: box.append(m.get("r", lambda: m.get("r", lambda: m.get("r2", lambda: 7)))), daemon=True)
    th.start(); th.join(10)
    ok(box == [7] and not th.is_alive(), "the thread working a key out never waits on itself - and asks the same Memo for "
                                         "another key from there (no lock held while it works)")
    for k in range(6):
        m.get(("lru", k), lambda: k)
    ok(len(m) == 4, "the newest `cap` values kept")

    # ------------------------------------------------------------------------------------------------ 1. the plain answers
    section("1. the cached answers are exactly the plain ones (YTA_GTA6_NOCACHE=1)")
    sl0 = G._shot_rows(True, False)["rows"]
    ok(240 <= len(sl0) <= 260 and len(SIDS) == 10, f"the synthetic library: {len(sl0)} moments in the shot list, {len(SIDS)} GTA scripts "
                                                   f"of 30 cues (+ a Short, another niche's script, one without ## SHOTS)")
    REF = plain(answers)
    cold()
    C1 = answers()
    C2 = answers()
    diff1 = [k for k in REF if REF[k] != C1.get(k)]
    diff2 = [k for k in REF if REF[k] != C2.get(k)]
    ok(not diff1 and not diff2, f"cold and warm: every answer equals the plain one ({diff1 or diff2 or 'none differ'})")
    sug = [c.get("suggest") for sid in SIDS for c in REF["cc"][sid][1] if c.get("suggest")]
    ok(len(sug) >= 10 and REF["cv"]["script"] == SIDS[-1] and len(REF["ideas"]) >= 15 and any(REF["fit"]),
       f"...and they hold real work: {len(sug)} suggestions, the checklist on the newest script, {len(REF['ideas'])} ideas")
    ok(REF["ai"].get("script") == SIDS[-1] and REF["cap5"][SIDS[0]]["game"] == "gta5"
       and isinstance(REF["cap"]["1122-noshots"], str) and isinstance(REF["cap"]["1122-nosuchone"], str),
       f"the AI fill's block, the GTA 5 rehearsal list, a script without ## SHOTS / no such script: the same refusal (due: {REF['due']})")

    # ------------------------------------------------------------------------------------------------ 2. speed
    section("2. a repeated poll is at least 10x faster than the first")
    os.environ["YTA_GTA6_NOCACHE"] = "1"
    try:
        tp = []
        for _ in range(2):
            cold()
            tp.append(timed(poll)[1])
    finally:
        os.environ.pop("YTA_GTA6_NOCACHE", None)
    tc = []
    for _ in range(3):                                              # (the first poll after a cold start: the median of 3 starts)
        cold()
        p1, t1_ = timed(poll)
        tc.append(t1_)
    t_cold = sorted(tc)[1]
    tw = [timed(poll)[1] for _ in range(7)]                         # (a repeated poll: the best of 7 - a busy PC's spikes left out)
    t_warm = min(tw)
    print(f"  poll (the chain of /api/gta6 + /api/livehunt): plain {min(tp) * 1000:.0f} ms | cached: first {t_cold * 1000:.0f} ms, "
          f"repeated {t_warm * 1000:.1f} ms (median {sorted(tw)[3] * 1000:.1f} ms) = {t_cold / t_warm:.0f}x / {min(tp) / t_warm:.0f}x "
          f"the plain path", flush=True)
    ok(t_cold / t_warm >= 10, f"the repeated poll is {t_cold / t_warm:.0f}x faster than the first ({t_warm * 1000:.1f} vs {t_cold * 1000:.0f} ms)")
    ok(timed(poll)[0] == p1, "...and answers the same")
    tr = min(timed(rank)[1] for _ in range(3))
    print(f"  + the hunter's own ranking of 20 live titles against those ideas (per row, every round): {tr * 1000:.1f} ms", flush=True)
    _a, t_ans = timed(answers)
    print(f"  everything of section 1, warm: {t_ans * 1000:.0f} ms", flush=True)

    # ------------------------------------------------------------------------------------------------ 3. copies
    section("3. callers get copies")
    G.shot_list(True, False)[0]["d"] = "CHANGED"
    G.shot_list(True, False)[1]["tags"].append("CHANGED")
    G.gameplay_list()[0]["name"] = "CHANGED"
    (G.gameplay_list()[1].get("creator") or {})["channel"] = "CHANGED"
    (G.moments_for("a police chase at night in vice city", 3) or [{}])[0]["score"] = -1
    (G.shots("the GTA VI logo", 3) or [{}])[0]["d"] = "CHANGED"
    md1 = open(SC.D("scripts", SIDS[0], "script.md"), encoding="utf-8").read()
    G.cue_check(md1)[1][0]["on"] = "CHANGED"
    G.cue_check(md1)[0]["sources"]["pack"] = -5
    cx = G.capture(SIDS[0], write_files=False)
    cx["cues"][0]["what"] = "CHANGED"; cx["cues"][0]["lines"].clear(); cx["generic"].clear()
    G.cap_state(SIDS[0])["x"] = 1
    GF.view()["script"] = "CHANGED"
    # (capture_view's answer and the ideas stay the SAME object for every caller while nothing changes - as before: their callers
    #  only read them; tools/gta6_cues_selftest.py checks capture_view's `is`)
    ok(G.capture_view() is G.capture_view() and LM.ideas("gta6") is LM.ideas("gta6"),
       "capture_view() and the ideas: the same object again while nothing changed (as before)")
    C3 = answers()
    d3 = [k for k in REF if REF[k] != C3.get(k)]
    ok(not d3, f"changing what a caller got never changes the next answer ({d3 or 'none differ'})")

    # ------------------------------------------------------------------------------------------------ 4. changes show on the next poll
    section("4. a change shows on the next poll")
    sp = SC.D("scripts", SIDS[-1], "script.md")
    md_old = open(sp, encoding="utf-8").read()
    pid = next(i for i in PACK_IDS if i.startswith("trailer2:") and not PACK_D[i].startswith("Title")
               and list(PACK_D.values()).count(PACK_D[i]) == 1)
    md_new = md_old.replace("\n## BEATS", f"\n31 | SAYS: Look at this one | ON SCREEN: {PACK_D[pid]} | SOURCE: capture\n## BEATS")
    md_new = md_new.replace("\n## SHOTS", " Look at this one.\n## SHOTS", 1)
    with open(sp, "w", encoding="utf-8") as fh:
        fh.write(md_new)
    C4, R4 = same_as_plain("a script edited (a sentence + a capture row an official moment shows)")
    ok(C4["cap"][SIDS[-1]] != C1["cap"][SIDS[-1]] and len(C4["cap"][SIDS[-1]]["cues"]) == len(C1["cap"][SIDS[-1]]["cues"]) + 1
       and C4["cv"] != C1["cv"] and C4["ideas"] != C1["ideas"],
       "...its capture list, the page's checklist and the clip memory's ideas show it at once (the ideas were kept 10 minutes)")
    age_all()
    same_as_plain("...the same after the files aged (the caches keep them now)")

    # a tags.json: the flamingo moment of the member's own recording
    tp_ = os.path.join(G.GP_D, "1120-a1b2c3", "tags.json")
    sug_of = lambda A: [c.get("suggest") for c in A["cap"][SIDS[0]]["cues"] if c["what"] == "a pink flamingo by the canal"]
    ok(sug_of(C4) == ["gp_1120-a1b2c3:0.00"], f"(before: script 1's flamingo shot is suggested the member's own moment {sug_of(C4)})")
    tg = json.load(open(tp_, encoding="utf-8"))
    tg["shots"][0]["d"] = "Lucia feeding a grey heron near the old docks at dawn"
    tg["shots"][0]["tags"] = ["heron", "docks"]
    jw(tp_, tg)
    C5, _r = same_as_plain("a gameplay tags.json changed (the moment re-described)")
    ok(sug_of(C5) != sug_of(C4) and C5["sl"] != C4["sl"], f"...the suggestion changed with it ({sug_of(C4)} -> {sug_of(C5)})")

    # shots.json: the official moment suggested for the new row of the last script, re-described
    sug_last = lambda A: [c.get("suggest") for c in A["cap"][SIDS[-1]]["cues"] if c["what"] == PACK_D[pid]]
    cur = (sug_last(C5) or [None])[0]
    ok(cur and not cur.startswith("gp_"), f"(before: the new row is suggested an official moment: {cur})")
    S = json.load(open(G.SHOTS_P, encoding="utf-8"))
    vn = str(cur).split(":")[0]
    for s in (S["videos"].get(vn) or {}).get("shots") or []:
        if f"{vn}:{float(s['a']):.2f}" == cur:
            s["d"], s["tags"] = "Close-up of a ringing phone on a kitchen table", ["phone", "kitchen"]
            s.pop("place", None); s.pop("who", None)
    jw(G.SHOTS_P, S)
    C6, _r = same_as_plain("shots.json changed (that official moment re-described)")
    ok(sug_last(C6) != [cur] and C6["sl"] != C5["sl"], f"...its suggestion moved ({cur} -> {sug_last(C6)})")

    # the pack videos on this PC + the age refusals
    os.remove(os.path.join(G.MEDIA_D, "trailer1.mp4"))
    C7, _r = same_as_plain("a pack video removed from this PC")
    shown = lambda A: (A["mf"], A["cc"])
    ok(C7["sl_local_older"] != C6["sl_local_older"] and shown(C7) != shown(C6), "...the local shot list and the moments a script can show changed")
    for f in os.listdir(G.MEDIA_D):
        os.remove(os.path.join(G.MEDIA_D, f))
    C8, _r = same_as_plain("no pack video on this PC (the writer is offered all but the age-refused)")
    st_ = json.load(open(G.STATE_P, encoding="utf-8"))
    st_["download"]["failed"] = {"extended": "age", "trailer2": "age_login"}
    jw(G.STATE_P, st_)
    C9, _r = same_as_plain("a second age refusal recorded in state.json")
    ok(shown(C8) != shown(C7) and shown(C9) != shown(C8), "...each one changed the moments offered")
    for name in PACK:
        if name != "extended":
            open(os.path.join(G.MEDIA_D, name + ".mp4"), "wb").close()

    # a script removed / added
    keep_d = os.path.join(TMP, "removed_script")
    shutil.move(SC.D("scripts", SIDS[-1]), keep_d)
    C10, _r = same_as_plain("the newest script removed")
    ok(C10["cv"]["script"] == SIDS[-2] and not any(i["ref"] == SIDS[-1] for i in C10["ideas"]) and isinstance(C10["cap"][SIDS[-1]], str),
       "...the checklist moved to the next one, the ideas lost it, its capture list is refused")
    md_n, caps_n = script_md(77)
    put_script("1122-newone", md_n, caps_n, "a brand-new GTA script", NOW, "gta6:tips")
    C11, _r = same_as_plain("a new script added")
    ok(C11["cv"]["script"] == "1122-newone" and any(i["ref"] == "1122-newone" for i in C11["ideas"]),
       "...the checklist shows it and the ideas hold it on the next poll")
    shutil.rmtree(SC.D("scripts", "1122-newone"))
    shutil.move(keep_d, SC.D("scripts", SIDS[-1]))

    # the member's switch
    jw(GC.consent_p(), {"on": False, "t": NOW - 60, "notice": "x", "via": "page"})
    GC._MC.update(k=None, v=None)
    C12, _r = same_as_plain("the member's switch turned off")
    ok(C12["cv"]["consent"] is False and C12["cap"][SIDS[0]] != C11["cap"][SIDS[0]],
       "...the other creator's clip is no longer counted as recorded (unused), the checklist says it")
    jw(GC.consent_p(), {"on": True, "t": NOW - 30, "notice": "x", "via": "page"})

    # a fill's take: never in the free matching - no new suggestion, the shot list's token stays
    age_all()
    answers()
    tok0 = G._shot_rows(True, False)["tok"]
    n_cc = len(G._CC)
    gp("1122-e5f6a7", {"name": "Claude's 2nd pick", "file": "clip.mp4", "added": NOW, "seconds": 20.0, "cue": "cue09", "script": SIDS[2],
                       "creator": {"via": "find", "fill": True, "channel": "Chan E", "checked": True, "t": 3}},
       [{"a": 0.0, "b": 5.0, "d": "Lucia feeding a pink flamingo by the canal", "tags": ["flamingo"]}])
    t0 = time.perf_counter()
    C13 = answers()
    t13 = time.perf_counter() - t0
    ok(G._shot_rows(True, False)["tok"] == tok0 and len(G._CC) == n_cc, f"a fill's take (cue-bound, never free matching): the shot list's "
                                                                        f"token stays, no cue_check worked out again ({t13 * 1000:.0f} ms)")
    same_as_plain("...and every answer is still the plain one (its shot is counted as recorded)")

    # the racy rule: a same-size rewrite in the same clock tick
    age_all()
    answers()
    tg = json.load(open(tp_, encoding="utf-8"))
    tg["shots"][0]["d"], tg["shots"][0]["tags"] = FLAMINGO, ["flamingo", "canal", "lucia"]

    def rewrite_same():
        """A (the flamingo, written now) read by a poll, then B: the same file, the same size, the same time"""
        jw(tp_, tg)
        mt = os.stat(tp_).st_mtime_ns
        a_ = answers()
        raw = swap_same_size(open(tp_, encoding="utf-8").read())
        with open(tp_, "w", encoding="utf-8") as fh:
            fh.write(raw)
        os.utime(tp_, ns=(mt, mt))
        return a_
    CA = rewrite_same()
    CB, RB = same_as_plain("a tags.json rewritten in place with the same size and the same time (the racy rule: it changed < 3 s ago)")
    ok(sug_of(CA) == ["gp_1120-a1b2c3:0.00"] and sug_of(CB) != sug_of(CA), f"...the suggestion followed the rewrite ({sug_of(CA)} -> {sug_of(CB)})")
    keep_r = SCC.RACY_S                                                # the control: without the racy rule the same rewrite IS missed
    SCC.RACY_S = 0.0
    try:
        rewrite_same()
        stale = answers()
        fresh = plain(answers)
        ok(stale["cap"][SIDS[0]] != fresh["cap"][SIDS[0]], "the control: with RACY_S = 0 the same rewrite keeps the old answer - the stat "
                                                          "signature alone cannot see it, the racy rule does")
    finally:
        SCC.RACY_S = keep_r
        cold()

    # ------------------------------------------------------------------------------------------------ 5. threads
    section("5. 8 polls at once from a cold start")
    age_all()
    REF5 = plain(answers)
    cold()
    res, errs5 = [None] * 8, []
    bar = threading.Barrier(8)

    def worker(k):
        try:
            bar.wait()
            res[k] = answers()
        except Exception as e:                                     # noqa: BLE001
            errs5.append(f"{type(e).__name__}: {e}\n{traceback.format_exc()}")
    t0 = time.perf_counter()
    ths = [threading.Thread(target=worker, args=(k,)) for k in range(8)]
    [t.start() for t in ths]; [t.join(300) for t in ths]
    t5 = time.perf_counter() - t0
    bad5 = [k for k, r_ in enumerate(res) if r_ is None or any(REF5[x] != r_.get(x) for x in REF5)]
    ok(not errs5 and not bad5, f"8 threads: no error, every answer the plain one ({t5:.1f} s for all 8; {errs5[:1] or bad5 or 'ok'})")

    # ------------------------------------------------------------------------------------------------ 6. the page's routes
    section("6. the page's routes (Flask test client): answered, timed")
    from flask import Flask
    from app import gta6_api as GA, livehunt_api as LHA, livewatch_api as LWA
    fa = Flask("g6pollspeed")
    for bp in (GA.bp, LHA.bp, LWA.bp):
        fa.register_blueprint(bp)
    cl = fa.test_client()
    h = LH.hunter()
    with h.lock:
        for k, t in enumerate(TITLES):
            h.rows[f"gtastreamer{k:02d}"] = dict(LH._new_row(), live=True, title=t, category="Grand Theft Auto VI", since=NOW - 900,
                                                 checked=time.time(), start_seen=True)
    urls = ["/api/gta6", "/api/livehunt?ctx=gta6", "/api/live?ctx=gta6&m=6"]

    def hit(u):
        t = time.perf_counter()
        r = cl.get(u)
        return r, time.perf_counter() - t
    os.environ["YTA_GTA6_NOCACHE"] = "1"
    try:
        cold()
        tpl = {u: hit(u)[1] for u in urls}
    finally:
        os.environ.pop("YTA_GTA6_NOCACHE", None)
    cold()
    first = {u: hit(u) for u in urls}
    again = {u: min((hit(u) for _ in range(3)), key=lambda x: x[1]) for u in urls}
    for u in urls:
        print(f"  GET {u}: plain {tpl[u] * 1000:.0f} ms | first {first[u][1] * 1000:.0f} ms | again {again[u][1] * 1000:.0f} ms", flush=True)
    j6 = again["/api/gta6"][0].get_json() or {}
    jh = again["/api/livehunt?ctx=gta6"][0].get_json() or {}
    ok(all(first[u][0].status_code == 200 and again[u][0].status_code == 200 for u in urls)
       and json.loads(json.dumps(G.capture_view())) == j6.get("capture")
       and len(jh.get("rows") or []) + len(jh.get("other") or []) == len(TITLES) and len(jh.get("rows") or []) >= 15,
       f"every route answers 200 - /api/gta6's checklist is capture_view()'s, the hunter ranks every live title "
       f"({len(jh.get('rows') or [])} ranked, {len(jh.get('other') or [])} folded)")
    ok(again["/api/gta6"][1] < 2.0 and again["/api/livehunt?ctx=gta6"][1] < 2.0 and again["/api/live?ctx=gta6&m=6"][1] < 2.0,
       "a repeated poll of each route answers in well under 2 s here")
    ok(not KICKS or all(a[0] in SIDS for a, _k in KICKS), f"the page's view only decided a fill (nothing started here: {len(KICKS)} kick(s))")

    # ------------------------------------------------------------------------------------------------ 7. the work takes what the key read
    section("7. a capture list is worked out from exactly what its key was read from (review 2026-11-22)")
    noop = lambda *a, **k: None
    cap = lambda sid: _strip(G.capture(sid, None, False))
    real_read = JIO.read_json

    def write(p, text):
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(text)

    def during_work(action):
        """the next capture list worked out (a cache miss) runs action() after its key was read and before its work - a save / a
        Turn off landing while a cold capture runs (on a member's PC: that work's length)"""
        real, fired = G._CAPC.get, []

        def spy(key, fn, keep=None):
            def fn2():
                if not fired:
                    fired.append(1)
                    action()
                return fn()
            return real(key, fn2, keep=keep)
        G._CAPC.get = spy                                           # (an attribute of the cache object: the poll caches stay on)
        return fired

    def no_spy():
        G._CAPC.__dict__.pop("get", None)

    def nrm(p):
        return os.path.normcase(os.path.abspath(str(p)))

    def rm(p):
        try:
            os.remove(p)
        except OSError:
            pass

    # a. the script's text A keyed, B saved before the work, B on disk, then A again
    age_all()
    sid7 = SIDS[2]
    p7 = SC.D("scripts", sid7, "script.md")
    A7 = open(p7, encoding="utf-8").read()
    B7 = A7.replace("\n## BEATS", "\n31 | SAYS: Watch the old bridge | ON SCREEN: a red helicopter landing on the old bridge | "
                                  "SOURCE: capture\n## BEATS").replace("\n## SHOTS", " Watch the old bridge now.\n## SHOTS", 1)
    write(p7, B7)
    refB = plain(cap, sid7)
    write(p7, A7)
    refA = plain(cap, sid7)
    ok(len(refB["cues"]) == len(refA["cues"]) + 1, f"(text B has one more shot to record: {len(refA['cues'])} -> {len(refB['cues'])} cues)")
    cold()
    fired = during_work(lambda: write(p7, B7))
    try:
        r1 = cap(sid7)
    finally:
        no_spy()
    r2 = cap(sid7)
    write(p7, A7)
    r3 = cap(sid7)
    ok(fired and r1 == refA and r2 == refB and r3 == refA,
       f"a save landing between the key (text A) and the work: that poll lists A's shots, the next B's, and A's again once A is back "
       f"(the list worked out from B was kept under A's key) - cues {len(r1['cues'])} / {len(r2['cues'])} / {len(r3['cues'])}")

    # b. the script's Turn off (the page's POST) while a cold capture runs, then its Turn on: the same consent mode as the key's again
    sid0 = SIDS[0]
    cue5 = lambda A: next(((c["recorded"], c["unused"]) for c in A["cues"] if c["cue"] == "cue05"), None)
    age_all()
    refOn = plain(cap, sid0)
    cold()
    fired = during_work(lambda: GC.consent(sid0, False, via="page", say=noop))
    try:
        r1 = cap(sid0)
    finally:
        no_spy()
    m_off = GC.script_mode(sid0)
    GC.consent(sid0, True, via="page", say=noop)                   # (= the notice's OK on the page)
    r2 = cap(sid0)
    ref2 = plain(cap, sid0)
    ok(fired and m_off is None and GC.script_mode(sid0) == "member" and r1 == refOn and r2 == ref2 == refOn
       and cue5(r2) == (["1121-b2c3d4"], []),
       f"the script's Turn off landing while its list is worked out, then Turn on: the creator clip is counted as recorded again "
       f"like the plain answer (cue05 {cue5(r2)}; plain {cue5(ref2)}; the mode the key was made of: 'member')")
    rm(G._cap_p(sid0))                                              # (the library as it was: no choice recorded on script 1)

    # c. one refused read of the format file (antivirus / a backup holding it past jsonio's retries)
    sidf = SIDS[0]                                                  # (gta6:secrets)
    fpath = nrm(os.path.join(G.FORMATS_D, "secrets.json"))
    age_all()
    refF = plain(cap, sidf)
    refused = []

    def refuse_once(p, default=None, strict=False):
        if not refused and nrm(p) == fpath:
            refused.append(1)
            return default
        return real_read(p, default, strict)
    cold()
    JIO.read_json = refuse_once
    try:
        r1 = cap(sidf)
    finally:
        JIO.read_json = real_read
    r2 = cap(sidf)
    how = lambda A: [len(c["how"]) for c in A["cues"]][:3]
    ok(refused and how(r1) != how(refF) and r2 == refF,
       f"a refused read of the format file: that poll lacks its capture tips (as the plain path), the next poll has them again - "
       f"never kept (how-lines {how(r1)} -> {how(r2)}, plain {how(refF)})")

    # d. a cold capture list reads its script, its meta.json and its format file once each (the work takes the key's)
    import builtins
    cnt = {}

    def counting_read(p, default=None, strict=False):
        cnt[nrm(p)] = cnt.get(nrm(p), 0) + 1
        return real_read(p, default, strict)

    def counting_open(p, *a, **k):
        cnt[nrm(p)] = cnt.get(nrm(p), 0) + 1
        return builtins.open(p, *a, **k)
    cold()
    JIO.read_json, G.open = counting_read, counting_open
    try:
        cap(sidf)
    finally:
        JIO.read_json = real_read
        del G.open
    reads = [cnt.get(nrm(SC.D("scripts", sidf, x)), 0) for x in ("script.md", "meta.json")] + [cnt.get(fpath, 0)]
    ok(reads == [1, 1, 1], f"a cold capture list reads its script.md, meta.json and format file once each ({reads})")

    # ------------------------------------------------------------------------------------------------ 8. own clips from the poll caches
    section("8. 150 more recordings, the member's switch never chosen: no meta.json read per poll (review 2026-11-22)")
    gpd = nrm(G.GP_D)

    def reads_of(fn, test):
        """fn() -> (its value, how many studio.jsonio reads of a path test() picks it made)"""
        n = [0]

        def rd(p, default=None, strict=False):
            if test(nrm(p)):
                n[0] += 1
            return real_read(p, default, strict)
        JIO.read_json = rd
        try:
            return fn(), n[0]
        finally:
            JIO.read_json = real_read

    def best(u, k=5):
        return min(hit(u)[1] for _ in range(k))
    for k in range(150):                                            # (the member's own takes, cue-bound, not tagged yet)
        gp(f"1123-{k:06x}", {"name": f"my take {k}", "file": "clip.mp4", "added": NOW - 30000 + k, "seconds": 30.0,
                             "cue": f"cue{k % 30 + 1:02d}", "script": SIDS[k % 10]}, [])
    rm(GC.consent_p())
    GC._MC.update(k=None, v=None)
    age_all()
    # (what own_clips feeds, against the plain answer - the whole of answers() takes a minute on the plain path at this size: every
    #  cue re-reads every recording there, the member's own bug)
    own8 = lambda: {"own": GC.own_clips(), "modes": [GC.script_mode(s) for s in SIDS], "cap": cap(SIDS[0]), "cv": G.capture_view(),
                    "again": (GC.own_record(False) or {}).get("again")}
    C8 = own8()
    R8 = plain(own8)
    ok(C8 == R8, f"{len(G.gameplay_list())} recordings, the switch never chosen: the own clips, every script's consent mode, script 1's "
                 f"list and the page's checklist are the plain ones" + ("" if C8 == R8 else f" - differ: {[k for k in R8 if R8[k] != C8[k]]}"))
    ok(GC.member_consent()["on"] is None and C8["modes"] == ["own"] * len(SIDS) and [g["id"] for g in C8["own"]] == ["1121-b2c3d4"]
       and cue5(C8["cap"]) == (["1121-b2c3d4"], []),
       f"(the consent mode of every script: the clip pasted with the member's own OK, counted on its shot - {C8['modes'][:2]}...)")
    is_meta = lambda q: q.startswith(gpd) and q.endswith("meta.json")
    rounds = lambda: (poll(), cl.get("/api/livehunt?ctx=gta6"), cl.get("/api/livehunt?ctx=clip"), cl.get("/api/gta6"))
    for _ in range(2):
        rounds()
    _v, n8 = reads_of(rounds, is_meta)
    ok(n8 == 0, f"a warm round of the page's polls (/api/gta6, /api/livehunt gta6 + clip) reads none of the {len(G.gameplay_list())} "
                f"meta.json files ({n8} reads)")
    t_never = best("/api/livehunt?ctx=gta6")
    jw(GC.consent_p(), {"on": True, "t": NOW - 20, "notice": "x", "notice_key": "gta6.ai.notice", "notice_lang": "en", "via": "page"})
    GC._MC.update(k=None, v=None)
    age_all()
    for _ in range(2):
        rounds()
    t_on = best("/api/livehunt?ctx=gta6")
    print(f"  warm GET /api/livehunt?ctx=gta6 with {len(G.gameplay_list())} recordings: switch never chosen {t_never * 1000:.0f} ms | "
          f"switch on {t_on * 1000:.0f} ms", flush=True)
    ok(t_never <= 2 * t_on + 0.05, f"...the switch never chosen costs about what the switch on costs ({t_never * 1000:.0f} vs "
                                   f"{t_on * 1000:.0f} ms)")
    rm(GC.consent_p())
    GC._MC.update(k=None, v=None)

    # ------------------------------------------------------------------------------------------------ 9. state.json once a view
    section("9. /api/gta6 reads state.json once for every recording's tag job (review 2026-11-22)")
    stp = nrm(G.STATE_P)
    asked, real_alive = [], G._alive
    G._alive = lambda pid: (asked.append(pid), False)[1]           # (every other process is gone here - no tasklist)

    def tag_all(extra=()):
        S9 = json.load(open(G.STATE_P, encoding="utf-8"))
        ids = [g["id"] for g in G.gameplay_list()]
        for i, gid in enumerate(ids):
            S9.setdefault("tag_" + gid, {"status": "done", "n": 2, "t": NOW - 900 + i})
        for gid, j in extra:
            S9["tag_" + gid] = j
        jw(G.STATE_P, S9)
        age_all()
        return ids

    def view9():
        for _ in range(2):
            cl.get("/api/gta6")
        asked.clear()
        r, n = reads_of(lambda: cl.get("/api/gta6"), lambda q: q == stp)
        return r.get_json() or {}, n, list(asked)
    try:
        ids9 = [g["id"] for g in G.gameplay_list()]
        now9 = time.time()
        ids9 = tag_all([(ids9[0], {"status": "running", "pid": 4242, "t": now9}),          # (a tag job of a process that is gone ...
                        (ids9[1], {"status": "running", "pid": 4242, "t": now9}),          #  ... and another of the same process)
                        (ids9[2], {"status": "running", "pid": 4343, "t": now9 - 4 * 3600}),   # (silent for 4 h: stopped, not asked)
                        (ids9[3], {"status": "running", "pid": os.getpid(), "t": now9})])  # (this process: running)
        j9, n9, ask9 = view9()
        want = {gid: G.job("tag_" + gid) for gid in ids9}
        got = {g["id"]: g.get("job") for g in j9.get("gameplay") or []}
        ok(got == want and [got[i].get("status") for i in ids9[:4]] == ["stopped", "stopped", "stopped", "running"],
           f"every recording's tag job on the page is G.job()'s ({len(got)} recordings; a gone process / silent 4 h: stopped)")
        ok(ask9 == [4242], f"...the gone process asked ONCE for its 2 jobs, the 4-h-silent one never ({ask9})")
        _t9 = best("/api/gta6", 3)
        for k in range(100):
            gp(f"1124-{k:06x}", {"name": f"another take {k}", "file": "clip.mp4", "added": NOW - 40000 + k, "seconds": 30.0}, [])
        tag_all()
        j9b, n9b, _a = view9()
        _t9b = best("/api/gta6", 3)
        print(f"  warm GET /api/gta6: {len(ids9)} recordings with a tag job {_t9 * 1000:.0f} ms ({n9} state.json reads) | "
              f"{len(j9b.get('gameplay') or [])} recordings {_t9b * 1000:.0f} ms ({n9b} reads)", flush=True)
        ok(n9 == n9b and n9 <= 15 and len(j9b.get("gameplay") or []) == len(ids9) + 100,
           f"...state.json reads per view: {n9} with {len(ids9)} recordings, {n9b} with {len(ids9) + 100} - they do not grow with them")
    finally:
        G._alive = real_alive
    h.stop_ev.set()
    ok(not NET, f"no network ({NET[:3]})")
except Exception:                                                   # noqa: BLE001
    BAD.append("crashed: " + traceback.format_exc())
    print(traceback.format_exc())
finally:
    G.ROOT, G.SHOTS_P, G.MEDIA_D, G.CAT_D, G.GP_D, G.STATE_P = KEEP["root"], KEEP["shots"], KEEP["media"], KEEP["cat"], KEEP["gp"], KEEP["state"]
    G.NEWS_P, G.HEAT_P, G.EXTRA_P, G.WATCH_P, G.NOTES_P, G._bg = KEEP["news"], KEEP["heat"], KEEP["extra"], KEEP["watch"], KEEP["notes"], KEEP["bg"]
    G._yt_blocked = KEEP["blk"]
    GC.ROOT, GC.FIND_D, LB.LAB_D, LW.PROJ, GF.kick = KEEP["croot"], KEEP["find"], KEEP["lab"], KEEP["proj"], KEEP["kick"]
    G.poll_cache_clear()
    shutil.rmtree(TMP, ignore_errors=True)

if BAD:
    print(f"\n{len(BAD)} FAILED of {N[0]} checks:")
    for b in BAD:
        print(" -", b[:600])
    sys.exit(1)
print(f"\nALL OK ({N[0]} checks)")
