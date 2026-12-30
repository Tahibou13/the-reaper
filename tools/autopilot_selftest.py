"""Channel Autopilot dry run (no YouTube, no voice engine, no render): every outside call is mocked, every file goes to a temp folder.

  .venv\\Scripts\\python.exe tools\\autopilot_selftest.py        -> "ALL OK (N checks)" or the first failed check
  .venv\\Scripts\\python.exe tools\\autopilot_selftest.py --serve 8799   then http://127.0.0.1:8799/autopilot = the page on the fake channel

What it walks through: setup rules (no cloned voice / 2 a day without a proxy refused), the tracker (snapshots, +24 h / +7 d, x the
channel median), the catalogue -> script -> voice -> render -> ready loop with the Script Reaper's real save(), the publish kit, the
quota, matching a posted upload by its title, two Autopilot flops -> a new angle, the idea engine skipping covered subjects, the
heavy-jobs wait, the sound pass after a page render (mocked: tries, the raw-render fallback, the
console path, the exact command), the page API (Flask test client), and the live tracker (studio/aptrack.py): an old single-channel
state migrating, a 2nd channel (refused without a proxy, read on proxy lane 2, its own files, one channel a tick), no read while each
sourcing signal is there + the resume after, a block / a failed read, the status dots green / orange / red / grey, switching and
removing a channel, the bell per channel. Last, in its own process (--handoff = a fresh world): the hand-off from a saved script
(Papa Tahibou TALL's report 2026-10-26) - one "process my script requests" round writes the format AND the video's script, the studio's loop
takes a saved script to the render in seconds (no loop step), a console step / save never starts a voice-over, no studio = it is
started, a request left on "running" goes back to the queue, `next` waits for Autopilot's request, a restart resumes the render
and never counts dead jobs as heavy, the tick lock's retry and pid reuse, a paused Autopilot finishes its video, the faceless check
with the views check off, the page's refresh after an error, a format saved while the studio is closed and no idea is checked
yet (the save starts the studio, `next` waits, the same round writes the video's script; no studio to start = said plainly), and
the review of that fix: the step's transcript check reads from the same ideas the making step chooses from (12 measured "unclear"
ideas on top never stall it), `next` never waits after Autopilot is paused / turned off / tracker only, and `status` in tracker-only
mode shows a video the member picked (in the making, its script request, the studio)."""
import os, sys, json, math, shutil, tempfile, threading, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="ap_selftest_")
os.environ["YTA_AUTOPILOT_DIR"] = os.path.join(TMP, "autopilot")
os.environ["YTA_NO_AUTOPILOT"] = "1"                   # no background loop when app.server is imported
os.environ["YTA_NO_YT_LOCK"] = "1"

from studio import autopilot as AP, nichefinder as NF, nichefeed as NFD, scripter as SC   # noqa: E402
from app import jobs                                                                       # noqa: E402

N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")


# ------------------------------------------------------------------ the fake world
NOW = time.time()
CID = "UC" + "a" * 22
COMP = "UC" + "b" * 22
H = 3600
UPLOADS = [  # id, title, dur, age days, views
    ("vid00000001", "The Dark Truth About Deep Sea Mining", 720, 40, 52000),
    ("vid00000002", "How Submarine Cables Actually Work", 660, 33, 18000),
    ("vid00000003", "The Rise and Fall of the Concorde", 900, 26, 95000),
    ("vid00000004", "Why Nobody Builds Airships Anymore", 610, 19, 9000),
    ("vid00000005", "The Rise and Fall of Blockbuster", 840, 12, 61000),
    ("vid00000006", "How Container Ships Actually Work", 700, 6, 11000),
]
CH = {"now": NOW, "videos": [dict(id=i, title=t, dur=d, ts=NOW - a * 86400, views=v) for i, t, d, a, v in UPLOADS]}


def fake_channel(ref=None, fresh=False, deep=False, cb=None):
    return {"id": CID, "name": "Mega Stories", "subs": 12000, "handle": "@megastories", "fetched": CH["now"],
            "videos": [dict(v) for v in CH["videos"]], "shorts": [dict(v) for v in CH.get("shorts", [])], "related": []}


def fake_light(cid, tab="videos", fresh=False, cb=None):    # like nichefinder.light_channel: one tab per call
    if tab == "shorts" and not CH.get("shorts"):
        return None                                     # no Shorts tab (light_channel writes missing_tab and returns None)
    c = fake_channel()
    return dict(c, videos=c["videos"] if tab == "videos" else [], shorts=c["shorts"] if tab == "shorts" else [])


NF.fetch_channel = fake_channel
NF.light_channel = fake_light
NF.resolve = lambda ref, cb=None: CID
NF.video_info = lambda vid, fresh=False, cb=None: {"id": vid, "ts": next((v["ts"] for v in CH["videos"] if v["id"] == vid), None),
                                                   "keywords": ["mega", "story"]}
REAL_CHECK_BLOCK = NF._check_block
NF._check_block = lambda: None
NF.BLOCK_FILE = os.path.join(TMP, "blocked.json")       # a real block on this PC never flips the tests (the dot reads this file)

NFD.D = os.path.join(TMP, "nichefeed"); NFD.FEEDS = os.path.join(NFD.D, "feeds.json"); NFD.SAVED = os.path.join(NFD.D, "saved.json")
NFD._w(NFD.FEEDS, [{"id": "sec1", "name": "Megaprojects", "cid": COMP, "channels": [COMP], "words": [], "kind": "both", "refreshed": NOW}])
WIN = [  # feed items: id, title, xn, vph, secs, channel id
    ("win00000001", "The Rise and Fall of the Hindenburg", 4.2, 900, 840, COMP),
    ("win00000002", "The Dark Truth About Lithium Mines", 3.1, 700, 780, COMP),
    ("win00000003", "How Container Ships Actually Work Explained", 2.6, 650, 700, COMP),   # = an upload we already have
    ("win00000004", "The Rise and Fall of Kodak", 2.2, 400, 900, COMP),
    ("win00000005", "Mega Stories own video", 9.0, 9000, 800, CID),                       # the member's own channel: never an idea
    ("win00000006", "Why the Panama Canal Is Running Dry", 1.4, 300, 650, COMP),
]
NFD._w(os.path.join(NFD.D, "feed_sec1.json"), {"items": [dict(id=i, title=t, xn=x, vph=v, secs=s, cid=c, channel="Rival", prox="close",
                                                                score=x, age_days=3, short=False) for i, t, x, v, s, c in WIN]})
from studio import apthumbs as APT                                                       # noqa: E402
APT_MAYBE = APT.maybe
APT.maybe = lambda *a, **k: None                       # the thumbnail check is tested on its own (section 6c)
SC.LAB = os.path.join(TMP, "script_lab")
SC.auto_ok = lambda: False
HOSTED = set()                                         # video ids whose fake transcript is a creator on camera


def fake_script_fetch(url, with_channel=True):
    vid = url.rsplit("/", 1)[-1]
    d = os.path.join(TMP, "sources", vid); os.makedirs(d, exist_ok=True)
    txt = ("this is my house which i bought and we fixed it, hey guys welcome back, i think we did it " * 30 if vid in HOSTED else
           "in december the train left the station and the crew drove north across the plains for weeks " * 30)
    open(os.path.join(d, "transcript.txt"), "w", encoding="utf-8").write(txt)
    return d


SC.fetch = fake_script_fetch
PROJ = os.path.join(TMP, "projects"); os.makedirs(PROJ)
jobs.PROJ = PROJ; AP.PROJ = PROJ
from app import reqtool as _RQ                                                             # noqa: E402
from studio import clipper as _CL, user_styles as _US                                      # noqa: E402
_RQ.PROJ = _CL.PROJ = PROJ                             # Shorts Studio requests / shorts projects made by the tests stay in TMP too
_US.DIR = os.path.join(TMP, "user_styles"); os.makedirs(_US.DIR)    # the member's saved short styles (style:<id>) live here in the test
VOICES = []
AP.my_voices = lambda: list(VOICES)
LANES = []
import studio.netproxy as NP                                                               # noqa: E402
REAL_LANES, REAL_FIRST = NP.lanes, NP.first             # the real ones: the shared-spare-account check at the end
NP.lanes = lambda every=False: list(LANES)
NP.first = lambda: next((l["proxy"] for l in LANES if l.get("proxy")), "")
NP.LANE_DIR = os.path.join(TMP, "lanes")                 # lane locks of the tests stay in TMP (a real download on this PC never counts)
from studio import ytlock as YTL                                                            # noqa: E402
YTL.LOCK, YTL.QUEUE = os.path.join(TMP, "yt.lock"), os.path.join(TMP, "yt.queue")
YTL.DL_DIR = os.path.join(TMP, "yt.downloads")          # download marks + "the last download ended" of the tests stay in TMP too
REAL_STYLES = AP.styles                                # (the real catalog list: section 1's drawn-style check, 2026-11-15)
AP.styles = lambda: [{"id": "documentary", "name": "Documentary", "niche": "history", "page": True, "mine": False},
                     {"id": "hookdoc", "name": "Viet Documentary", "niche": "mysteries", "page": False, "mine": False}]
ENQ = []
def fake_enqueue(jid):                                 # app.jobs.enqueue: queued + saved (the worker thread is not started here)
    ENQ.append(jid); jobs.JOBS[jid]["status"] = "queued"; jobs.save(jobs.JOBS[jid])


jobs.enqueue = fake_enqueue


def fake_voice(sid, v=None):
    open(SC.D("scripts", sid, "voice.mp3"), "wb").write(b"ID3")
    m = SC._j(SC.D("scripts", sid, "meta.json"), {}); m.update(voice_pick=v, voice_label="AI voice: Me"); SC._w(SC.D("scripts", sid, "meta.json"), m)


SC.voice = fake_voice


def fake_to_video(sid, style, title=None):
    slug = "ap-video-" + sid[:6]
    j = {"id": "j" + sid[:7], "slug": slug, "title": title, "status": "waiting", "stage": "upload", "options": {"style": style, "runner": "claude"},
         "stages": {"render": {"label": "Render video", "status": "pending", "pct": 0, "detail": ""}}}
    os.makedirs(os.path.join(PROJ, slug), exist_ok=True); jobs.save(j)
    return j


SC.to_video = fake_to_video
SOUND = {"calls": [], "fail": None, "go": threading.Event()}
SOUND["go"].set()


def fake_sound_pass(slug, video):                      # studio.sounddesign auto <slug> <video> -> <video>_sd.mp4 (no mixing here)
    SOUND["calls"].append((slug, video))
    SOUND["go"].wait(5)                                # the test holds it here to see a pass "in the making"
    if SOUND["fail"]:
        raise SystemExit(SOUND["fail"])
    out = os.path.splitext(video)[0] + "_sd.mp4"
    open(out, "wb").write(b"sd")
    return out


REAL_SOUND_PASS = AP.sound_pass
AP.sound_pass = fake_sound_pass


# ------------------------------------------------------------------ H. the hand-off from a saved script (its own process: a fresh world)
HCAT = {"name": "Mega Rise", "niche": "megaprojects", "structure": [{"beat": "hook", "share_pct": 100}], "topic_ideas": []}
HSCRIPT = """# The Rise and Fall of the Zeppelin Empire
TITLES: How Zeppelins Ruled the Sky | The 37 Seconds That Ended Zeppelins | Zeppelins: Kings of the Sky, Then Gone
THUMBNAIL: "GONE IN 37s" + a burning airship over a field
LENGTH: 12 min, 1800 words
## SCRIPT
In 1937 the biggest machine that ever flew burned in thirty-seven seconds. This is how an empire of the sky rose and fell.
## BEATS
0:00 | hook | open loop | the fire
## SOURCES TO CHECK
- 37 seconds
## DESCRIPTION
The biggest machine that ever flew burned in 37 seconds.
## TAGS
zeppelin, hindenburg, airship history
"""


def handoff_checks():
    """Papa Tahibou TALL's report 2026-10-26: "when I turned on autopilot and asked claude to process the script request the script was done but
    never processed until I had to ask claude if the autopilot started the vid". The exact flow: a fresh Autopilot, no claude login
    (console mode), page render, the studio running; the member says "process my script requests" ONCE (the CLAUDE.md writer loop:
    next -> answer -> save until "no waiting script requests"). Before the fix the agent saved the format and stopped: the video's own
    script request came ~2 min later and waited for a 2nd round; a saved script then sat up to 2 min before the voice-over and 2 more
    before the render. Run by the main selftest as `autopilot_selftest.py --handoff` (a fresh world in its own process)."""
    import contextlib, io, subprocess
    from app import status as _ST
    print("the hand-off from a saved script (Papa Tahibou TALL's report 2026-10-26)")
    VOICES[:] = [{"id": "clone:me", "name": "Me", "language": "en"}]
    _ST.PROJ = PROJ
    more = ["The Rise and Fall of Pan Am", "Why the Channel Tunnel Almost Failed", "The Truth About the Hoover Dam",
            "How the Golden Gate Bridge Was Built", "Why Nobody Lives in Brasilia", "The Rise and Fall of Detroit's Car Factories",
            "How the Trans-Siberian Railway Was Built", "Why the Three Gorges Dam Is Sinking", "How the Empire State Building Rose in a Year",
            "The Rise and Fall of the Tower of Pisa Builders", "Why the Berlin Airport Took 14 Years", "The Truth About Venice's Flood Gates"]
    NFD._w(os.path.join(NFD.D, "feed_sec1.json"), {"items": [dict(id=i, title=t, xn=x, vph=v, secs=s_, cid=c, channel="Rival", prox="close",
                                                                    score=x, age_days=3, short=False) for i, t, x, v, s_, c in WIN]
                                                   + [dict(id=f"hwin{k:07d}", title=t, xn=2.0 - k * .05, vph=500 - k, secs=700, cid=COMP,
                                                           channel="Rival", prox="close", score=2.0, age_days=3, short=False)
                                                      for k, t in enumerate(more)]})

    def free_day():                                    # today's slot free again (a test makes several videos in one day)
        for x in AP.runs():
            x["day"] = "2000-01-01"; AP.run_put(x)
    VSLOW = [0.5]

    def voice_(sid, v=None):                           # like scripter._voice: voice_status while it speaks, voice.mp3 at the end
        mp = SC.D("scripts", sid, "meta.json")
        m = SC._j(mp, {}) or {}; m["voice_status"] = "0% starting"; SC._w(mp, m)
        time.sleep(VSLOW[0])
        open(SC.D("scripts", sid, "voice.mp3"), "wb").write(b"ID3")
        m = SC._j(mp, {}); m.update(voice_pick=v, voice_label="AI voice: Me"); m.pop("voice_status", None); SC._w(mp, m)

    def to_video_(sid, style, title=None):            # scripter.to_video: a "make my video" request (job.json + the page's memory)
        slug = "hand-" + sid[:8] + f"-{len(jobs.JOBS)}"
        j = {"id": "h" + sid[:7] + str(len(jobs.JOBS)), "slug": slug, "title": title, "status": "waiting", "stage": "upload",
             "options": {"style": style, "runner": "claude"},
             "stages": {k: {"label": l, "status": "pending", "pct": 0, "detail": ""} for k, l in jobs.STAGES}}
        os.makedirs(os.path.join(PROJ, slug), exist_ok=True); jobs.save(j); jobs.JOBS[j["id"]] = j
        return j
    SC.voice, SC.to_video = voice_, to_video_

    def agent(wait_max=20):
        """the CLAUDE.md writer loop ("process my script requests"): `next` (claim + Autopilot's wait) -> answer -> `save`, until
        no waiting script requests -> [(rid, kind, what save printed)]"""
        out = []
        while True:
            r_ = SC.next_request(wait_max=wait_max)
            if not r_:
                return out
            SC.set_status(r_["id"], "running", "Claude is writing", writer={"how": "console", "pid": os.getpid()})
            a_ = SC.D("requests", r_["id"] + ".answer.md")
            open(a_, "w", encoding="utf-8").write(("```json\n" + json.dumps(HCAT) + "\n```") if r_["kind"] == "catalog" else HSCRIPT)
            if r_["kind"] in ("write", "counter"):     # the main tab's research (CLAUDE.md Script Reaper) - save refuses Autopilot's
                open(SC.D("requests", r_["id"] + ".facts_1.md"), "w", encoding="utf-8").write("# Research 1/1\nfact | 1 | https://x\n")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                SC.save(r_["id"], a_)
            out.append((r_["id"], r_["kind"], buf.getvalue()))

    def until(cond, limit, since=None):
        """s from `since` (default: now) until cond() holds, None after `limit` s"""
        t_ = time.time()
        while time.time() - t_ < limit:
            if cond():
                return time.time() - (since or t_)
            time.sleep(.05)
        return None

    # --- the studio runs (its loop: heartbeat, kicks, wake-ups); no full step in this test after the first one (LOOP_EVERY = 1 h)
    AP.setup("https://youtube.com/@megastories", "documentary", "clone:me", 1, "page")
    s = AP.state(); s["last_track"] = time.time(); AP._save_state(s)
    AP.LOOP_EVERY = 3600
    AP.mark_serving(); AP.start_loop()
    until(lambda: AP._LOOP.get("tick") is not None and not AP._LOOP["tick"].is_alive() and AP.state().get("last"), 30)
    s = AP.state()
    ok(s.get("catalog_rid") and "the same \"process my script requests\" round writes both" in s["last"]["msg"] and AP.loop_alive(),
       f"Autopilot ON: the studio's first step asks for the channel's format and says the video's own request follows ({s['last']['msg'][:70]}...)")
    ok(any(v.get("kind") == "faceless" for v in AP.faceless_data().values()), "...and checks the next ideas' scripts in that same step")
    in_studio = AP._in_studio
    AP._in_studio = lambda: False                      # the writer is a Claude tab: ANOTHER process than the studio
    try:
        t0 = time.time()
        saved = agent()
        t_saved = time.time()
    finally:
        AP._in_studio = in_studio
    r = AP.active_run()
    ok([k_ for _, k_, _ in saved] == ["catalog", "write"],
       "ONE \"process my script requests\" round writes the format AND the video's own script (before: the agent stopped after the format)")
    ok("script request" in saved[0][2] and "is waiting now - it is the next one" in saved[0][2],
       "saving the format prints \"Autopilot: your video's script request ... is waiting now - it is the next one\"")
    ok("Autopilot: the script is saved - the voice-over is next" in saved[1][2], "saving the script prints that the studio voices and renders it")
    ok(r and (SC._j(SC.D("requests", r["script_rid"] + ".json")) or {}).get("autopilot") == r["id"],
       "the video's script request is tagged as Autopilot's (its save moves the run on)")
    dt_r = until(lambda: any(j_.get("options", {}).get("autopilot") == r["id"] for j_ in jobs.JOBS.values()) and ENQ, 20, since=t_saved)
    rr = AP.run_get(r["id"])
    ok(dt_r is not None and dt_r < 3 * AP.LOOP_POLL + VSLOW[0] + 3 and rr["stage"] == "render" and rr.get("voice_tries") == 1,
       f"the studio takes it from the save: voice-over started + done -> render handed over {dt_r if dt_r is None else round(dt_r, 1)} s "
       f"after the script was saved (before: 115 s to the voice-over, 120 s more to the render; no loop step needed now)")
    HANDOFF["save_to_render_s"] = dt_r
    ok(any(x[1].startswith("voice-over started") for x in rr["log"]) and any(x[1].startswith("voice-over ready") for x in rr["log"]),
       "the voice-over ran in the studio (its log: started, ready)")
    jm = next(j_ for j_ in jobs.JOBS.values() if j_.get("options", {}).get("autopilot") == r["id"])
    os.makedirs(os.path.join(PROJ, jm["slug"], "out"), exist_ok=True)
    open(os.path.join(PROJ, jm["slug"], "out", "v.mp4"), "wb").write(b"raw")
    t1 = time.time()
    jm.update(status="done", video=jm["slug"] + "/out/v.mp4"); jobs.save(jm)
    AP.wake("render finished")                         # what app.jobs.pipeline does when an Autopilot render ends
    dt_s = until(lambda: (AP.run_get(r["id"]) or {}).get("stage") == "ready", 20, since=t1)
    ok(dt_s is not None and dt_s < 2 * AP.LOOP_POLL + 2 and AP.run_get(r["id"])["video"].endswith("v_sd.mp4"),
       f"render done -> sound pass -> ready card {dt_s if dt_s is None else round(dt_s, 1)} s later (each step wakes the next one)")
    HANDOFF["render_to_ready_s"] = dt_s
    ok("pipeline(j)" in open(os.path.join(ROOT, "app", "jobs.py"), encoding="utf-8").read()
       and "ap.wake(\"render finished\")" in open(os.path.join(ROOT, "app", "jobs.py"), encoding="utf-8").read(),
       "app.jobs wakes Autopilot when one of its renders ends")
    AP.stop_loop()
    ok(not AP._in_studio() and not os.path.exists(AP.LOOP_J) and AP.loop_alive() is None, "the loop stops cleanly (its heartbeat goes with it)")

    # --- the studio is NOT running: the save still moves the run on (files), and says so / starts the studio
    free_day()
    s = AP.state(); s["per_day"] = 1; AP._save_state(s)
    AP.tick(in_server=False)                           # a console step: a new run -> its script request
    r2 = AP.active_run()
    ok(r2 and r2["stage"] == "script" and r2.get("script_rid"), "a console step starts the next video's script request")
    SPAWN = []
    from app import open as AO
    real_ao = (AO.running, AO.spawn, AP._may_start_studio)
    AO.running, AO.spawn, AP._may_start_studio = (lambda port=None: False), (lambda *a, **k: SPAWN.append(1)), (lambda: True)
    try:
        saved = agent()
    finally:
        AO.running, AO.spawn, AP._may_start_studio = real_ao
    r2 = AP.run_get(r2["id"])
    ok([k_ for _, k_, _ in saved] == ["write"] and r2["stage"] == "voice" and "studio starts it" in (r2.get("detail") or ""),
       "no studio running: the save still moves the run to the voice-over at once; the card says the studio starts it")
    ok(SPAWN == [1] and "the studio was not running - it is starting now" in saved[0][2],
       "...and the studio is started (like python -m app.open --pane) so the voice-over and the render happen - said in plain words")
    ok(not [t_ for t_ in threading.enumerate() if t_.name.startswith("autopilot-voice-") and t_.is_alive()] and not r2.get("voice_tries"),
       "a save outside the studio never starts the voice-over itself (it would die with that process)")
    mk0 = AP._kick_mark()
    time.sleep(.05)
    line = AP.tick(in_server=False)                    # `python -m studio.autopilot tick` in the console
    r2 = AP.run_get(r2["id"])
    ok(r2["stage"] == "voice" and not r2.get("voice_tries") and not any(t_.name.startswith("autopilot-voice-") for t_ in threading.enumerate())
       and AP._kick_mark() != mk0,
       f"a console tick never starts (and kills) the voice-over: voice_tries stays 0, it wakes the studio instead ({line[:60]})")
    st_l = AP.status_lines()
    ok(any("studio: NOT running" in x for x in st_l), "status says when the studio is not running (only it voices, renders, mixes)")
    out_k = AP.kick_words(AP.kick("test"))
    ok(any("the studio is NOT running" in x for x in out_k), "`python -m studio.autopilot kick` says it in plain words too")
    r2 = AP.advance(r2, False, True)                   # the studio (once it runs) starts it
    for t_ in list(AP._THREADS.values()):
        t_.join(5)
    r2 = AP.advance(r2, False, True)
    ok(r2["stage"] == "render" and r2.get("voice_tries") == 1, "the studio then makes the voice-over exactly once")

    # --- a request left on "running" (a closed tab, a writer that stopped, a failed save) is never stuck
    AP._fail(AP.run_get(r2["id"]), "test: make room"); free_day()
    AP.tick(in_server=False)
    r3 = AP.active_run()
    rid3 = r3["script_rid"]
    SC.set_status(rid3, "running", "Claude is writing", writer={"how": "console", "pid": os.getpid()})
    r3 = AP.advance(r3, False, False)
    ok(r3["stage"] == "script" and "Claude is writing the script" in r3["detail"] and "process my script" not in r3["detail"],
       "while a writer has it the card says Claude is writing (not \"say process my script requests\")")
    bad = SC.D("requests", rid3 + ".bad.md"); open(bad, "w", encoding="utf-8").write("Here is the catalogue: (forgot the json)")
    rqc = SC.new("catalog", url="https://youtu.be/vid00000003"); SC.set_status(rqc["id"], "running")
    try:
        SC.save(rqc["id"], bad); ok(False, "a catalogue without JSON is refused")
    except SystemExit as e:
        rq_ = SC._j(SC.D("requests", rqc["id"] + ".json"))
        ok("```json block" in str(e) and rq_["status"] == "running" and rq_.get("save_error"),
           "a catalogue answer without its ```json block: a plain-words refusal, the request keeps the reason (fix it, save again)")
    rq3 = SC._j(SC.D("requests", rid3 + ".json")); rq3["updated"] = time.time() - SC.STALE_S - 60; SC._w(SC.D("requests", rid3 + ".json"), rq3)
    r3 = AP.advance(r3, False, False)
    ok((SC._j(SC.D("requests", rid3 + ".json")) or {}).get("status") == "waiting" and "back in the queue" in r3["detail"],
       "no save for 45 min: Autopilot puts its request back in the queue and its card says so (before: stuck on \"running\" forever)")
    ok(SC.next_request(wait_max=1)["id"] == rid3, "...and the next `scripter next` takes it again")
    SC.set_status(rid3, "running", "Sonnet is writing", writer={"how": "auto", "pid": 999999})
    ok(SC.is_stale(SC._j(SC.D("requests", rid3 + ".json"))) and rid3 in SC.recover_stale(),
       "auto mode whose process is gone (a studio stopped during claude -p): back in the queue at once (the studio's start runs this)")
    ok(SC.claim(rid3) and not SC.claim(rid3) and SC.auto(rid3) is None, "one writer per request: a claimed request is never written twice")
    SC.set_status(rid3, "waiting")
    ok(not SC.claimed(rid3), "a request back in the queue can be taken again")
    # an Autopilot request from before the tag (made by an older version) still moves the run on when it is saved
    rq3 = SC._j(SC.D("requests", rid3 + ".json")); rq3.pop("autopilot", None); SC._w(SC.D("requests", rid3 + ".json"), rq3)
    saved = agent()
    ok([x[0] for x in saved] == [rid3] and AP.run_get(r3["id"])["stage"] == "voice", "an untagged older Autopilot request still hands off on save")

    # --- `next` waits for the video's script request Autopilot is about to create (the studio checks the idea first)
    AP._beat()                                         # a studio heartbeat (this process)
    AP._expect(True, "test: the studio checks the next idea first")
    ok(AP.expected() is None, "a run already has its script request: nothing to wait for")
    r3 = AP.run_get(r3["id"]); AP._fail(r3, "test: make room")
    AP._expect(True, "test: the studio checks the next idea first")
    ok(AP.expected() and "checks the next idea" in AP.expected(), "no run yet + a studio running: `next` should wait")
    later = SC.new("write", catalog="builtin:fact", topic="later"); SC.set_status(later["id"], "done")
    threading.Timer(1.5, lambda: SC.set_status(later["id"], "waiting")).start()
    buf = io.StringIO()
    t0 = time.time()
    with contextlib.redirect_stdout(buf):
        got = SC.next_request(wait_max=10)
    ok(got and got["id"] == later["id"] and 1 <= time.time() - t0 < 6 and "waiting for it" in buf.getvalue(),
       f"`next` waits for it (here {time.time() - t0:.1f} s) instead of telling the writer agent there is nothing left")
    SC.set_status(later["id"], "done"); AP._expect(False); os.remove(AP.LOOP_J)
    t0 = time.time()
    ok(SC.next_request(wait_max=10) is None and time.time() - t0 < 1, "nothing expected: `next` answers at once")

    # --- a studio restart while an Autopilot page render ran: resumed, never counted as a heavy job
    free_day()
    AP.tick(in_server=True)
    r4 = AP.active_run()
    if r4 and r4["stage"] == "script":
        agent()
    for _ in range(4):
        r4 = AP.advance(AP.run_get(r4["id"]), False, True)
        for t_ in list(AP._THREADS.values()):
            t_.join(5)
    jp4 = os.path.join(PROJ, r4["slug"], "job.json")
    j4 = jobs.load_json(jp4); j4.update(status="running", stage="render"); jobs.save(j4)
    for k_ in range(3):                                # + 3 requests a closed studio left on "running" / "queued"
        jobs.save({"id": f"old{k_}", "slug": f"old-video-{k_}", "status": "running" if k_ else "queued", "options": {"runner": "page"}, "stages": {}})
    ok(AP.heavy_jobs() >= 4, "before the restart: their job.json files say running / queued")
    jobs.JOBS.clear(); jobs.QUEUE.clear(); ENQ.clear()
    jobs.load_all()
    ok(AP.heavy_jobs() == 0, "the restarted studio counts no heavy job nothing runs (its memory says interrupted)")
    ok(jobs.persist_interrupted() >= 4 and jobs.load_json(jp4)["status"] == "interrupted"
       and all(jobs.load_json(os.path.join(PROJ, f"old-video-{k_}", "job.json"))["status"] == "interrupted" for k_ in range(3)),
       "once it serves, their job.json says interrupted too")
    jobs.sync_disk()
    r4 = AP.advance(AP.run_get(r4["id"]), False, True)
    ok(ENQ == [j4["id"]] and "resumed after a studio restart" in r4["log"][-1][1],
       "the Autopilot render is resumed (before: \"Render video 0%\" forever, never re-enqueued)")
    for k_ in range(3):
        shutil.rmtree(os.path.join(PROJ, f"old-video-{k_}"), ignore_errors=True)

    # --- the console finished a "claude" render: the ready card at once (app.status done)
    r4 = AP.run_get(r4["id"]); r4["render"] = "claude"; AP.run_put(r4)
    j4 = jobs.load_json(jp4); j4.update(status="running", options=dict(j4["options"], runner="claude")); jobs.save(j4); jobs.JOBS[j4["id"]] = j4
    os.makedirs(os.path.join(PROJ, r4["slug"], "out"), exist_ok=True)
    open(os.path.join(PROJ, r4["slug"], "out", "final_sd.mp4"), "wb").write(b"sd")
    jobs.JOBS.pop(j4["id"], None)                      # the console is another process: it reads job.json
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        _ST.main(["done", r4["slug"], f"{r4['slug']}/out/final_sd.mp4"])
    ok(AP.run_get(r4["id"])["stage"] == "ready" and "is ready to download on the Autopilot page" in buf.getvalue(),
       "`app.status done` on an Autopilot video: its ready card at once (before: the next loop step, up to 2 min)")

    # --- the locks: a lock whose process id was given to a newer process is taken over; a live one is not
    holder = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
    try:
        time.sleep(.5)
        open(AP.TICK_LOCK, "w").write(str(holder.pid)); os.utime(AP.TICK_LOCK, (time.time(), time.time()))
        ok(AP.tick(in_server=True) == AP.BUSY, "a live step on this PC holds the tick lock: no second step")
        AP._loop_tick()
        ok(abs(AP._LOOP["next"] - time.time() - AP.LOOP_BUSY_RETRY) < 2, f"the loop tries again {AP.LOOP_BUSY_RETRY} s later (before: 2 min)")
        if AP._proc_started(holder.pid):
            old_t = AP._proc_started(holder.pid) - 120
            os.utime(AP.TICK_LOCK, (old_t, old_t))
            ok(AP.tick(in_server=True) != AP.BUSY, "a lock written BEFORE its pid's process started (Windows reused the id) is taken over")
        else:
            ok(True, "process start times unknown on this system: the lock's 30-min age frees it")
    finally:
        holder.kill(); holder.wait()
        try:
            os.remove(AP.TICK_LOCK)
        except OSError:
            pass

    # --- a paused Autopilot finishes the video in the making; the faceless check runs with the views check off; unclear ideas
    free_day()
    AP.tick(in_server=True)
    r5 = AP.active_run()
    if r5 and r5["stage"] == "script":
        agent()
    r5 = AP.active_run()
    AP.set_on(False)
    VOICES.clear()                                     # the voice list failed to load for a moment
    AP.tick(in_server=True)
    r5b = AP.run_get(r5["id"])
    ok(r5b["stage"] == "voice" and r5b["stage"] != "error" and r5b["detail"] == AP.NEED_VOICE,
       "a voice list that fails for a moment never fails the video in the making: it waits")
    VOICES[:] = [{"id": "clone:me", "name": "Me", "language": "en"}]
    for _ in range(3):
        AP.tick(in_server=True)
        for t_ in list(AP._THREADS.values()):
            t_.join(5)
    ok(AP.run_get(r5["id"])["stage"] in ("render", "sound", "ready"),
       "Autopilot paused: the video in the making still moves on (the page promises it finishes)")
    for x in AP.runs():
        if x["stage"] in AP.ACTIVE:
            AP._fail(x, "test: make room")
    free_day()
    AP.set_on(True); AP.set_tracking(False)
    s = AP.state(); s.pop("paused_reason", None); AP._save_state(s)
    AP._w(AP.FACELESS_J, {})
    CHK = []
    real_chk = AP.check_scripts
    AP.check_scripts = lambda items, limit=AP.SCRIPT_CHECKS_PER_TICK: (CHK.append(len(items)), real_chk(items, limit))[1]
    try:
        line = AP.tick(in_server=True)
    finally:
        AP.check_scripts = real_chk
    ok(CHK and AP.active_run(), f"views check OFF: the faceless check still runs and a new video starts (before: \"checking ... first\" forever) ({line[:60]})")
    fd = {i["key"]: {"kind": "unclear", "at": time.time(), "i": .8, "we": .5} for i in AP.ideas(60)}
    ok(not any(AP._to_check(dict(i, kind="unclear"), fd) for i in AP.ideas(60)), "a measured \"unclear\" idea is not re-read every step")
    k0 = next(iter(fd)); fd[k0] = {"kind": "unclear", "error": "blocked", "at": time.time() - AP.SCRIPT_RECHECK - 60}
    ok(AP._to_check({"key": k0, "kind": "unclear"}, fd), "an \"unclear\" read that FAILED is read again after 6 h (never stuck)")
    html = open(os.path.join(ROOT, "app", "static", "autopilot.html"), encoding="utf-8").read()
    en_ = json.load(open(os.path.join(ROOT, "app", "static", "i18n", "en.json"), encoding="utf-8"))   # the page's texts (interface languages)
    ok("catch(e){err(\"#derr\",t(\"autopilot.err.refresh\"" in html and "poll=setTimeout(load,10000);}}" in html
       and en_["autopilot.err.refresh"].startswith("Could not refresh ({error})"),
       "the page keeps refreshing after a failed request (a studio restart no longer freezes it)")

    # --- the format is saved while the studio is CLOSED and no idea passed the faceless check yet (review 2026-10-26): only the
    #     studio reads the next ideas' transcripts, so the save starts it, `next` waits for it, the same round writes the video's script
    from app import open as AO
    real_fetch = SC.fetch

    def blocked(url, with_channel=True):
        raise RuntimeError("HTTP Error 429: Too Many Requests (test block)")

    def format_again():
        """a fresh format request, asked by the studio's step whose transcript read was blocked (no idea checked faceless), then the
        studio closes (a reboot, the start_app window closed)"""
        for x in AP.runs():
            if x["stage"] in AP.ACTIVE:
                AP._fail(x, "test: make room")
        for q_ in SC.requests("waiting"):              # the failed runs' script requests leave the queue
            SC.set_status(q_["id"], "done")
        free_day()
        s_ = AP.state()
        for k_ in ("catalog", "catalog_rid", "catalog_error", "catalog_failed_at", "catalog_from"):
            s_.pop(k_, None)
        AP._save_state(s_)
        AP._w(AP.FACELESS_J, {}); AP._expect(False)
        SC.fetch = blocked
        try:
            line_ = AP.tick(in_server=True)
        finally:
            SC.fetch = real_fetch
        for p_ in (AP.LOOP_J, AP.EXPECT_J):
            try:
                os.remove(p_)
            except OSError:
                pass
        return line_

    line = format_again()
    fd = AP.faceless_data()
    ok(AP.state().get("catalog_rid") and not AP.active_run() and fd and not any(v.get("kind") == "faceless" for v in fd.values())
       and not AP.loop_alive() and not AP._studio_port(),
       f"the studio's first step asked for the format, its transcript read was blocked, then the studio closed ({line[:60]})")
    SPAWN, UP = [], [False]

    def spawn_(*a, **k):                               # app.open.spawn: the studio comes up ~1.5 s later and takes its first step
        SPAWN.append(1)

        def boot():
            time.sleep(1.5)
            UP[0] = True; AP._beat()
            AP.tick(in_server=True)                    # its full step reads the next ideas' transcripts -> the video's script request
        threading.Thread(target=boot, daemon=True).start()
    real_ap = (AO.running, AO.spawn, AP._may_start_studio, AP._studio_port)
    AO.running, AO.spawn, AP._may_start_studio, AP._studio_port = (lambda port=None: UP[0]), spawn_, (lambda: True), (lambda: UP[0])
    try:
        t0 = time.time()
        saved = agent(wait_max=30)
    finally:
        AO.running, AO.spawn, AP._may_start_studio, AP._studio_port = real_ap
    r6 = AP.active_run()
    ok(SPAWN == [1] and "the studio was not running - it is starting now" in saved[0][2],
       "studio closed + no idea checked yet: saving the format starts the studio (only it reads the next ideas' scripts) and says so "
       "(before: no start, no word about it)")
    ok("`python -m studio.scripter next` waits for it" in saved[0][2],
       "...and tells the writer that `next` waits for the video's own script request while the studio starts (no heartbeat yet)")
    ok([k_ for _, k_, _ in saved] == ["catalog", "write"] and r6 and AP.run_get(r6["id"])["stage"] == "voice",
       f"ONE round still writes the format AND the video's own script ({time.time() - t0:.1f} s; before: `next` stopped at once and "
       "the script request waited for a 2nd \"process my script requests\")")
    try:
        os.remove(AP.LOOP_J)
    except OSError:
        pass

    line = format_again()                              # the same, but the studio cannot be started from here
    t0 = time.time()
    saved = agent(wait_max=30)
    ok([k_ for _, k_, _ in saved] == ["catalog"] and time.time() - t0 < 3 and AP.expected() is None,
       "the studio cannot be started: `next` does not wait for a request nobody makes")
    ok("checking the next ideas' scripts first" in saved[0][2] and "the studio is NOT running" in saved[0][2]
       and "checks the next ideas' scripts" in saved[0][2],
       "...and the save says the studio is NOT running and that only it checks the next ideas' scripts (before: one vague line)")
    ok(any("studio: NOT running" in x for x in AP.status_lines()), "status says it too")

    # --- review of the hand-off fix (2026-10-26), finding 1: the making step chooses over the next 60 ideas, but the step's transcript
    #     check read only the top 12 - 12 measured "unclear" ideas on top (never read again) = "checking the next ideas' scripts first"
    #     forever, no new video, and every "process my script requests" round ended with `next` waiting 5.5 min
    def make_room():
        for x in AP.runs():
            if x["stage"] in AP.ACTIVE:
                AP._fail(x, "test: make room")
        for q_ in SC.requests("waiting"):
            SC.set_status(q_["id"], "done")
        free_day()
    make_room()
    s = AP.state(); s.update(on=True, mode="autopilot"); s.pop("queue", None); s.pop("paused_reason", None); AP._save_state(s)
    extra = ["Sears", "Polaroid", "Enron", "Woolworths", "Toys R Us", "Atari", "Myspace", "Compaq", "Lehman Brothers", "Pullman",
             "Studebaker", "Zenith Radio", "Borders Books", "Circuit City", "Palm Pilot", "Netscape", "Commodore", "Napster",
             "RadioShack", "Kmart"]
    fp_ = os.path.join(NFD.D, "feed_sec1.json")
    feed_ = NFD._j(fp_, {})
    NFD._w(fp_, dict(feed_, items=(feed_.get("items") or []) + [
        dict(id=f"xwin{k:07d}", title=f"The Rise and Fall of {n}", xn=2.4 - k * .03, vph=600 - k, secs=720, cid=COMP, channel="Rival",
             prox="close", score=2.4, age_days=3, short=False) for k, n in enumerate(extra)]))
    AP._w(AP.FACELESS_J, {})                           # nothing read yet ...
    top12 = [i["key"] for i in AP.ideas(60)[:12]]      # ... then the 12 best ideas MEASURED "unclear" (a read with no error: never again)
    AP._w(AP.FACELESS_J, {k_: {"kind": "unclear", "at": time.time() - 3600, "i": .8, "we": .5, "words": 900} for k_ in top12})
    pool = AP.ideas(60)
    ok(len(pool) >= 17 and {i["key"] for i in pool[:12]} == set(top12) and not any(i.get("checked") for i in pool)
       and all(i.get("kind") is None for i in pool[12:]),
       f"test world: {len(pool)} ideas, the 12 best measured \"unclear\", none checked faceless, the rest never read")
    CHK = []
    real_chk = AP.check_scripts
    AP.check_scripts = lambda items, limit=AP.SCRIPT_CHECKS_PER_TICK: (CHK.append([i["id"] for i in items]), real_chk(items, limit))[1]
    try:
        line = AP.tick(in_server=True)
        r7 = AP.active_run()
        fd = AP.faceless_data()
        for _ in range(2):                             # the next steps (the video's own request is there now)
            AP.tick(in_server=True)
    finally:
        AP.check_scripts = real_chk
    ok(CHK and CHK[0] and not set(CHK[0]) & set(top12) and all(fd.get(k_, {}).get("kind") == "faceless" for k_ in CHK[0][:3]),
       "the step reads the next ideas' scripts from the SAME ideas the making step chooses from (here the ones below the 12 "
       "\"unclear\" ones; before: it read nothing, ever)")
    ok(r7 and r7["idea"]["key"] not in top12 and fd.get(r7["idea"]["key"], {}).get("kind") == "faceless"
       and "checking the next ideas' scripts first" not in line,
       f"...and a new video starts in that same step on an idea read faceless (before: \"checking the next ideas' scripts first\" "
       f"forever) ({line[:70]})")
    ok(all(fd[k_]["kind"] == "unclear" and not fd[k_].get("error") for k_ in top12) and not any(
        (x.get("idea") or {}).get("key") in top12 for x in AP.runs()),
       "the \"unclear\" ideas stay skipped: never read again, never made into a video")
    ok(r7 and AP.active_run()["id"] == r7["id"] and AP.expected() is None and len(CHK) == 1,
       "...the next steps keep that one video, read no more transcripts (a checked idea is known) and `next` waits for nothing")

    # --- finding 2: expect.json ("`next` waits for the video's request") stayed after Autopilot was paused / turned off / switched
    #     to tracker only - the making step returned early, so `scripter next` waited 5.5 min for a request nobody makes
    make_room()
    AP._beat()                                         # the studio runs (its heartbeat): `next` would wait while expected() says so
    for how in ("paused", "tracker only"):
        s = AP.state(); s.update(on=True, mode="autopilot"); AP._save_state(s)
        AP._expect(True, "test: the studio checks the next idea first")
        ok(AP.expected(), f"[{how}] Autopilot on + a studio: `next` waits for the video's request (as before)")
        s = AP.state(); s["on"] = False
        if how == "tracker only":
            s["mode"] = "tracker"
        AP._save_state(s)
        ok(AP.expected() is None, f"[{how}] Autopilot {how}: expected() is None at once - no new video, so no request comes "
                                  "(before: still \"waits\" for 5 min)")
        AP.make_step(True)                             # the studio's loop on a kick / a wake
        ok(not os.path.exists(AP.EXPECT_J), f"[{how}] the studio's making step clears expect.json (before: left until it ran out)")
        t0 = time.time()
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            got = SC.next_request(wait_max=10)
        ok(got is None and time.time() - t0 < 2 and "waiting for it" not in buf.getvalue(),
           f"[{how}] `scripter next` answers \"no waiting script requests\" at once ({time.time() - t0:.1f} s; before: 5.5 min of "
           "\"waiting for it\")")
        AP._expect(True, "test: the studio checks the next idea first")
        AP.kick("test")
        ok(not os.path.exists(AP.EXPECT_J), f"[{how}] `python -m studio.autopilot kick` / a save clears it too")
        AP._expect(True, "test: the studio checks the next idea first")
        AP.tick(in_server=True)
        ok(not os.path.exists(AP.EXPECT_J), f"[{how}] ...and so does a full step")
    try:
        os.remove(AP.LOOP_J)
    except OSError:
        pass

    # --- finding 3: `python -m studio.autopilot status` in tracker-only mode stopped at "TRACKER ONLY (no videos made)" and hid a
    #     video the member picked ("Make this video") and where its script request is - the console's "did Autopilot start my video?"
    s = AP.state(); s.update(on=False, mode="tracker"); AP._save_state(s)
    AP._w(AP.FACELESS_J, {})
    key8 = AP.ideas(60)[0]["key"]
    AP.make_idea(key8)
    AP.tick(in_server=True)
    r8 = AP.active_run()
    ok(r8 and r8["stage"] == "script" and r8["idea"]["key"] == key8 and r8.get("script_rid"),
       "tracker only + \"Make this video\": the member's pick is being made (its script request waits)")

    def status_out():
        b_ = io.StringIO()
        with contextlib.redirect_stdout(b_):
            AP.main(["status"])
        return b_.getvalue()
    out8 = status_out()
    ok("TRACKER ONLY" in out8 and f"in the making: {r8['id']} [script]" in out8 and f"{r8['script_rid']} WAITS to be written" in out8
       and "studio: NOT running" in out8 and "no videos made" not in out8,
       "status in tracker-only mode shows the video in the making, its script request (WAITS) and the studio line "
       "(before: only \"TRACKER ONLY (no videos made)\")")
    SC.set_status(r8["script_rid"], "running", "Claude is writing", writer={"how": "console", "pid": os.getpid()})
    ok(f"{r8['script_rid']} is being written" in status_out(), "...and \"being written\" while the writer has it")
    AP._fail(AP.run_get(r8["id"]), "test: done"); SC.set_status(r8["script_rid"], "done")
    out8 = status_out()
    ok("TRACKER ONLY (no videos made)" in out8 and "in the making" not in out8 and "studio:" not in out8,
       "nothing picked / in the making: tracker-only status is the one tracker line, as before")


HANDOFF = {}
if "--handoff" in sys.argv:
    handoff_checks()
    print(f"HANDOFF OK ({N[0]} checks) save->render {HANDOFF.get('save_to_render_s')} s, render->ready {HANDOFF.get('render_to_ready_s')} s")
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(0)

# ------------------------------------------------------------------ 0. the tracker alone (channel link only)
print("tracker only")
try:
    AP.setup_tracker("not a link"); ok(False, "bad link refused")
except SystemExit as e:
    ok("channel link" in str(e), "tracker setup: a bad link is refused in plain words")
st, note = AP.setup_tracker("https://youtube.com/@megastories")
ok(AP.mode() == "tracker" and AP.tracking() and not st.get("on") and not st.get("voice"), "tracker only: no voice, no style, the loop is off, tracking is on")
ok(len(AP.track_data()["videos"]) == 6, "tracker only: the channel read at setup is the first snapshot")
line = AP.tick(in_server=True)
ok("tracker only" in line and not AP.runs() and not AP.state().get("catalog_rid"), f"a tick in tracker mode tracks + learns, makes nothing ({line[:60]})")
try:
    AP.set_on(True); ok(False, "on refused")
except SystemExit as e:
    ok("Full Autopilot" in str(e), "turning the loop on from tracker mode says how (Change settings -> Full Autopilot)")
AP.set_tracking(False)
ok(AP.tick(in_server=True) == "paused", "tracking off: the tick does nothing")
AP.set_tracking(True)
v0 = AP.view()
ok(v0["mode"] == "tracker" and v0["tracking"] and v0["left_today"] == 0 and v0["report"], "view(): mode tracker, the uploads table, no daily quota")
_tr0 = AP.track_data()
AP._w(AP._cf("track.json"), dict(_tr0, subs=4321))
ok(AP.view()["state"]["channel"]["subs"] == 4321 and AP.state()["channel"].get("subs") != 4321,
   "view(): the page's subscriber count is the tracker's newest read, the saved state untouched (2026-11-21: it showed the count read "
   "at setup - \"39 subs\" on a 265-subscriber channel)")
AP._w(AP._cf("track.json"), _tr0)
old_track = AP.state()["last_track"]

# ------------------------------------------------------------------ 1. setup rules
print("setup")
try:
    AP.setup("https://youtube.com/@megastories", "documentary", "clone:me", 1); ok(False, "no voice refused")
except SystemExit as e:
    ok("your own voice" in str(e).lower() or "YOUR voice" in str(e), "setup without a cloned voice is refused in plain words")
VOICES.append({"id": "clone:me", "name": "Me", "language": "en"})
try:
    AP.setup("https://youtube.com/@megastories", "documentary", "clone:me", 2); ok(False, "2/day refused")
except SystemExit as e:
    ok("proxy" in str(e), "2 a day without a proxy lane is refused (says why)")
try:
    AP.setup("https://youtube.com/@megastories", "documentary", "edge:en-US-AndrewNeural", 1); ok(False, "free voice refused")
except SystemExit:
    ok(True, "a free / stock voice is refused")
st, note = AP.setup("https://youtube.com/@megastories", "hookdoc", "clone:me", 1, "page")
ok(st["render"] == "claude", "a style the automatic planner cannot make goes to the Claude console")
_dsd = os.path.join(_US.DIR, "zz_drawn_style"); os.makedirs(os.path.join(_dsd, "research"), exist_ok=True)   # (2026-11-15, the check of
json.dump({"id": "zz_drawn_style", "name": "Paper Empire", "niche": "business", "status": "ready", "created": NOW},   # d1498e0: a member's
          open(os.path.join(_dsd, "request.json"), "w"))                                                           # style measured drawn,
open(os.path.join(_dsd, "theme.py"), "w").write('THEME = {"accent": "#F5A524", "css": ""}\nTEMPLATES = []\nSTYLE = {"name": "Paper Empire", '
                                                '"niche": "business", "planner": "full-frame footage of the exact thing named"}\n')
json.dump({"verdict": "drawn", "share": 0.82, "mean": 0.73, "by": "analyze", "per_video": {"1": {"share": 0.8}, "2": {"share": 0.79}}},
          open(os.path.join(_dsd, "research", "drawn.json"), "w"))                                                 # nobody decided)
_stub_styles, AP.styles = AP.styles, REAL_STYLES
try:
    _dst = next((s_ for s_ in AP.styles() if s_["id"] == "zz_drawn_style"), {})
    st, note = AP.setup("https://youtube.com/@megastories", "zz_drawn_style", "clone:me", 1, "page")
finally:
    AP.styles = _stub_styles
ok(_dst.get("page") is False and st["render"] == "claude" and "comes from a drawn channel" in note and "catalog style" in note,
   "a member's style from a drawn channel nobody decided: page False, setup hands its videos to the Claude console and says why "
   "(never stock footage from the automatic planner - 2026-11-15)")
LANES.append({"proxy": "http://u:p@1.2.3.4:8000", "n": 1})
st, note = AP.setup("https://youtube.com/@megastories", "documentary", "clone:me", 2, "page")
ok(st["per_day"] == 2 and st["on"] and st["channel"]["cid"] == CID, "setup with a proxy lane: 2 a day, ON")
ok("feed" in note.lower(), "setup says where the ideas come from (My feeds)")
ok(len(AP.track_data()["videos"]) == 6, "setup seeds the tracker from the channel it read (0 extra calls)")
ok(AP.mode() == "autopilot" and AP.state().get("last_track") == old_track, "tracker -> Full Autopilot on the same channel keeps its history")

# ------------------------------------------------------------------ 2. tracker
print("tracker")
for k, hours in enumerate((6, 12, 18, 30, 42)):                   # snapshots of a fresh upload every few hours
    CH["now"] = NOW + hours * H
    if k == 0:
        CH["videos"].append(dict(id="vid00000007", title="The Rise and Fall of Nokia", dur=800, ts=NOW + 1 * H, views=0))
    nv = next(v for v in CH["videos"] if v["id"] == "vid00000007")
    nv["views"] = int(1500 * hours)
    AP.track(force=True)
rep = AP.report()
r7 = next(r for r in rep["rows"] if r["id"] == "vid00000007")
ok(r7["v24"] is not None and abs(r7["v24"] - 1500 * 25) < 1500 * 2, f"views at +24 h interpolated from the snapshots ({r7['v24']})")
ok(rep["median"] and rep["median"] > 0, f"channel median of settled uploads ({rep['median']})")
r3 = next(r for r in rep["rows"] if r["id"] == "vid00000003")
ok(r3["verdict"] in ("worked", "outlier"), f"the Concorde video is a hit ({r3['verdict']}, {r3['perf']}x)")
r4 = next(r for r in rep["rows"] if r["id"] == "vid00000004")
ok(r4["verdict"] == "flopped", f"the airship video flopped ({r4['perf']}x)")
ok(AP.views_at([[0, 0], [100, 100]], 50, 100) == (50, True) and AP.views_at([[0, 0], [100, 100]], 50, 60) == (50, False), "views_at interpolates (about when the snapshots are far apart)")
ok(AP.views_at([[0, 0]], 500, 60) == (None, False), "views_at says nothing when no snapshot is near")
ws = AP.niche_winners(CID)
ok(all(w["cid"] != CID for w in ws), "the member's own channel is never a niche winner")
wh = AP.why(r4, rep, ws)
ok({w["k"] for w in wh} == {"topic", "title", "length", "hook", "thumbnail", "timing"}, "why: topic / title / length / hook / thumbnail / timing")
ok(any(w["k"] == "title" and w["good"] is False for w in wh), "why: the flop's title is not a format the winners use")
n = AP.learn(rep, ws)
ok(any(w == "rise" or w == "fall" for w, _, _ in n["pull"]), f"learned words that pull: {n['pull'][:3]}")
ok(os.path.exists(AP.NOTES_MD) and "## Your notes" in open(AP.NOTES_MD, encoding="utf-8").read(), "notes.md written with a Your notes part")
AP.set_member_notes("My viewers love real numbers.")
AP.learn(rep, ws)
ok("real numbers" in open(AP.NOTES_MD, encoding="utf-8").read(), "the member's notes survive a re-learn")

# ------------------------------------------------------------------ 2b. the chart: views over time vs the channel's normal curve
print("chart")
T0 = NOW - 60 * 86400
fake_tr = {"fetched": NOW, "videos": {}}
for k, (scale, short) in enumerate([(1, False), (2, False), (1.5, False), (.5, False), (3, False), (1, True), (4, True)]):
    snaps = [[T0 + k * 3600 + h * 3600, int(scale * 1000 * math.log1p(h))] for h in range(0, 24 * 40, 6)]
    fake_tr["videos"][f"cv{k}"] = {"id": f"cv{k}", "ts": T0 + k * 3600, "ts_exact": True, "dur": 40 if short else 600, "snaps": snaps,
                                   "title": f"curve test {k}"}
cv = AP.curve(fake_tr, False)
ok(cv and cv[0]["h"] == 6 and all(c["n"] == 5 for c in cv), f"normal curve from 5 long uploads ({len(cv)} ages; checks every 6 h -> it starts at 6 h, never guessed earlier)")
ok(all(a["med"] <= b["med"] for a, b in zip(cv, cv[1:])), "the normal curve never goes down (cumulative views)")
c24 = next(c for c in cv if c["h"] == 24)
ok(c24["med"] == round(1.5 * 1000 * math.log1p(24)) and c24["lo"] is not None and c24["lo"] <= c24["med"] <= c24["hi"], "median + the middle half at 24 h")
cs = AP.curve(fake_tr, True)
ok(cs and all(c["n"] == 2 for c in cs), "Shorts get their own normal curve (never mixed with long-form)")
ok(abs(AP._normal_at(cv, 24) - c24["med"]) < 1 and AP._normal_at(cv, 36) > c24["med"] and AP._normal_at([], 5) is None, "normal at any age (log interpolation)")
fake_tr["videos"]["new"] = {"id": "new", "ts": NOW - 24 * 3600, "ts_exact": True, "dur": 600, "title": "a new one",
                            "snaps": [[NOW - 24 * 3600 + h * 3600, 3000 * h // 24] for h in range(0, 25, 3)]}
rp = AP.report(fake_tr, NOW)
rn = next(r for r in rp["rows"] if r["id"] == "new")
n24 = next(c for c in rp["curve"] if c["h"] == 24)["med"]                    # the new upload counts in its channel's normal too
ok(rn["vs_normal"] and abs(rn["vs_normal"] - 3000 / n24) < .02, f"each upload: views now / the normal at its age ({rn['vs_normal']}x)")
ok(rn["pts"][0] == [0.0, 0] and rn["pts"][-1][0] == 24.0, "each upload carries its own points (age in hours, views) for the chart")
ok(len(next(r for r in rp["rows"] if r["id"] == "cv0")["pts"]) == 40, "long histories are thinned to 40 chart points")
ok(rp["curve"] == AP.curve(fake_tr, False) and rp["curve_short"], "report() hands the curves to the page")
ok(AP.curve({"videos": {}}, False) == [] and AP.report({"videos": {}, "fetched": NOW})["rows"] == [], "no uploads: no curve, no crash")

# ------------------------------------------------------------------ 3. ideas
print("ideas")
ids = AP.ideas(10, rep, ws)
subj = [i["subject"] for i in ids]
ok("How Container Ships Actually Work Explained" not in subj, "a subject the channel already covered is skipped")
ok("Mega Stories own video" not in subj, "the member's own video is never an idea")
ok(ids and ids[0]["subject"].startswith("The Rise and Fall"), f"the top idea fits what this audience clicks ({ids[0]['subject']})")

# ------------------------------------------------------------------ 4. the loop: catalogue -> script -> voice -> render -> ready
print("loop")
AP.state(); s = AP.state(); s["last_track"] = time.time(); AP._save_state(s)             # no real-time re-track in the ticks below
line = AP.tick(in_server=True)
s = AP.state()
ok(s.get("catalog_rid") and "format" in line, f"first tick asks the Script Reaper for the channel's format ({line[:80]})")
rq = SC._j(SC.D("requests", s["catalog_rid"] + ".json"))
ok("vid00000003" in rq["args"]["url"], "the format comes from the channel's best upload")
cat = {"name": "Mega Rise", "niche": "megaprojects", "structure": [{"beat": "hook", "share_pct": 100}], "topic_ideas": []}
ans = os.path.join(TMP, "cat.md"); open(ans, "w", encoding="utf-8").write("```json\n" + json.dumps(cat) + "\n```")
SC.set_status(s["catalog_rid"], "running"); SC.save(s["catalog_rid"], ans)
_ocid = ((SC._j(SC.D("requests", rq["id"] + ".json")) or {}).get("result") or {}).get("catalog")   # (the save moved the state on)
ok(rq["args"].get("own") == "1" and ((SC._catalog(_ocid) or {}).get("source") or {}).get("own") is True,
   "...and its catalogue remembers the member's OWN video (source own): never a competitor in its fact-check budget (2026-11-10)")
line = AP.tick(in_server=True)
r = AP.active_run()
ok(r and r["stage"] == "script" and r.get("script_rid"), f"a run starts with a script request ({line[:80]})")
rq = SC._j(SC.D("requests", r["script_rid"] + ".json"))
ok(rq["kind"] == "write" and "never its title" in rq["args"]["topic"] and "PUBLISH KIT" in rq["args"]["notes"], "the script request: subject, not a copy + the kit rules")
ok("real numbers" in rq["args"]["notes"], "the member's notes reach the script")
ok(rq["args"]["minutes"] == str(r["minutes"]) and 10 <= r["minutes"] <= 16, f"length from the channel's hits ({r['minutes']} min)")
md = """# The Rise and Fall of the Zeppelin Empire
TITLES: How Zeppelins Ruled the Sky | The 37 Seconds That Ended Zeppelins | Zeppelins: Kings of the Sky, Then Gone
THUMBNAIL: "GONE IN 37s" + a burning airship over a field
LENGTH: 12 min, 1800 words
## SCRIPT
In 1937 the biggest machine that ever flew burned in thirty-seven seconds. This is how an empire of the sky rose and fell.
## BEATS
0:00 | hook | open loop | the fire
## SOURCES TO CHECK
- 37 seconds
## DESCRIPTION
The biggest machine that ever flew burned in 37 seconds.
0:00 Hook
#history #zeppelin #megaprojects
## TAGS
zeppelin, hindenburg, airship history, """ + ", ".join(f"tag number {k}" for k in range(60))
ans = os.path.join(TMP, "script.md"); open(ans, "w", encoding="utf-8").write(md)
SC.set_status(r["script_rid"], "running"); SC.save(r["script_rid"], ans)
AP.tick(in_server=True)
r = AP.run_get(r["id"])
ok(r["stage"] == "voice" and r["kit"]["title"].startswith("The Rise and Fall"), "script saved -> the kit is read, stage voice")
k = r["kit"]
ok(len(k["variants"]) == 3 and k["thumbnail"] and "37 seconds" in k["description"], "kit: main title + 3 A/B titles + thumbnail + description")
ok(sum(len(t) + 2 for t in k["tags"]) <= 500 and k["tags"][0] == "zeppelin", f"kit: tags kept under 500 characters ({len(k['tags'])} tags)")
ok(r["hook"].startswith("In 1937"), "the hook line is kept for the why-report")
AP.tick(in_server=True)                                         # starts the (fake) voice thread
for t in list(AP._THREADS.values()):
    t.join(5)
AP.tick(in_server=True)
r = AP.run_get(r["id"])
ok(r["stage"] == "render" and r.get("slug") and ENQ, f"voice-over in the member's voice -> render handed to the studio pipeline ({r.get('detail')})")
jp = os.path.join(PROJ, r["slug"], "job.json")
jj = json.load(open(jp, encoding="utf-8"))
ok(jj["options"]["auto_approve"] and jj["options"]["autopilot"] == r["id"] and jj["options"]["runner"] == "autopilot",
   "the render request is auto approved and marked as Autopilot's")
ok(jj["options"].get("sound_pass") and jobs.env(jj).get("YTA_NO_AUTO_SFX") == "1" and "YTA_NO_AUTO_SFX" not in jobs.env({"options": {}}),
   "a page render builds with the automatic sounds off (only Autopilot's requests)")
os.makedirs(os.path.join(PROJ, r["slug"], "out"), exist_ok=True)
open(os.path.join(PROJ, r["slug"], "out", "x.mp4"), "wb").write(b"raw")
jm = jobs.JOBS[jj["id"]]; jm.update(status="done", video=r["slug"] + "/out/x.mp4"); jobs.save(jm)      # what the pipeline does at the end
SOUND["go"].clear()
AP.tick(in_server=True)
r = AP.run_get(r["id"])
ok(r["stage"] == "sound" and r["video_raw"].endswith("x.mp4") and not r.get("video"), "render done -> the sound pass starts (not ready yet)")
ok(AP.active_run() and AP.active_run()["id"] == r["id"] and "sound" in AP.busy(), "the sound pass is the run in the making (a restart waits for it)")
SOUND["go"].set()
for t in list(AP._THREADS.values()):
    t.join(5)
ok(SOUND["calls"] == [(r["slug"], os.path.join(PROJ, r["slug"], "out", "x.mp4"))], "sounddesign auto runs on <slug> + the rendered video")
AP.tick(in_server=True)
r = AP.run_get(r["id"])
ok(r["stage"] == "ready" and r["video"] == r["slug"] + "/out/x_sd.mp4", "sound pass done -> the ready card delivers the _sd.mp4")
line = AP.tick(in_server=True)
ok(AP.active_run() and AP.active_run()["id"] != r["id"], "2 a day: the second video of the day starts")
r2 = AP.active_run()
AP._fail(r2, "test stop"); AP.retry(r2["id"]); AP._fail(AP.run_get(r2["id"]), "test stop again")
s = AP.state()
ok(AP._quota(s)[0] == 1, "a failed video does not use up a slot of the day")
AP._fail(AP._new_run(s, {"key": "x", "subject": "Test failure two", "angle": None}, AP.report(), ws), "test stop")
left, why_ = AP._quota(s)
ok(left == 0 and "failed" in why_, f"2 failures in a day: Autopilot waits for tomorrow ({why_})")
for x in AP.runs():
    if x["stage"] == "error":
        AP.dismiss(x["id"])
LANES.clear()
s["per_day"] = 2; AP._save_state(s)
ok(AP._quota(s)[1] and "proxy" in AP._quota(s)[1], "proxies gone: back to 1 a day, says why")

# ------------------------------------------------------------------ 5. heavy jobs wait
print("heavy jobs")
for k in range(3):
    jobs.save({"id": f"h{k}", "slug": f"heavy-{k}", "status": "running", "stage": "render", "options": {}, "stages": {}})
ok(AP.heavy_jobs() >= 3, "3 running requests = 3 heavy jobs")
rr = {"id": "test-heavy", "stage": "render", "sid": r["sid"], "voice": "clone:me", "style": "documentary", "render": "page", "idea": r["idea"],
      "created": time.time(), "day": "2000-01-01"}
rr = AP.advance(rr, False, True)
ok(rr["stage"] == "render" and not rr.get("slug") and "heavy" in rr["detail"], "a 4th heavy job waits instead of starting")
AP.dismiss("test-heavy")
for k in range(3):
    shutil.rmtree(os.path.join(PROJ, f"heavy-{k}"))

# ------------------------------------------------------------------ 5b. the sound pass: failures, console renders, the real command
print("sound pass")
def sound_run(rid, render="page"):
    slug = "snd-" + rid
    os.makedirs(os.path.join(PROJ, slug, "out"), exist_ok=True)
    open(os.path.join(PROJ, slug, "out", slug + ".mp4"), "wb").write(b"raw")
    j = {"id": "j" + rid, "slug": slug, "status": "done", "video": f"{slug}/out/{slug}.mp4", "options": {"autopilot": rid}, "stages": {}}
    jobs.save(j)
    return AP.run_put({"id": rid, "stage": "render", "sid": r["sid"], "voice": "clone:me", "style": "documentary", "render": render,
                       "idea": r["idea"], "created": time.time(), "day": "2000-01-01", "slug": slug, "job_id": j["id"]})
SOUND["fail"] = "no usable cues in sound/cues.json"; SOUND["calls"].clear()
rs = sound_run("test-sound-fail")
rs = AP.advance(rs, False, False)                      # a console step: the sound pass is the studio's (it would die with the console)
ok(rs["stage"] == "sound" and not SOUND["calls"] and "studio" in rs.get("detail", "") and not rs.get("sound_tries"),
   "a console step never starts the sound pass: the card says the studio starts it")
for _ in range(4):
    rs = AP.advance(rs, False, True)                   # the studio
    for t in list(AP._THREADS.values()):
        t.join(5)
ok(len(SOUND["calls"]) == AP.SOUND_TRIES, f"a failing sound pass is tried {AP.SOUND_TRIES} times, no more")
ok(rs["stage"] == "ready" and rs["video"].endswith("test-sound-fail.mp4") and "cues" in rs.get("sound_error", ""),
   "after that the raw render is delivered and the card says why (never stuck, never an error)")
SOUND["fail"] = None; SOUND["calls"].clear()
rc = AP.advance(sound_run("test-sound-claude", "claude"), False, False)
ok(rc["stage"] == "ready" and not SOUND["calls"], "a Claude-console render goes straight to ready (the console ran its own sound pass)")
rk = sound_run("test-sound-keep")
open(os.path.join(PROJ, rk["slug"], "out", rk["slug"] + "_sd.mp4"), "wb").write(b"sd")
rk = AP.advance(rk, False, False)
ok(rk["stage"] == "ready" and rk["video"].endswith("_sd.mp4") and not SOUND["calls"], "an _sd.mp4 already made after the render is used as it is")
import subprocess                                                                          # noqa: E402
CMD = []
def fake_run(args, **kw):
    CMD.append(args); open(os.path.splitext(args[-1])[0] + "_sd.mp4", "wb").write(b"sd")
    return subprocess.CompletedProcess(args, 0)
real_run, subprocess.run = subprocess.run, fake_run
try:
    vid = os.path.join(PROJ, "snd-test-sound-fail", "out", "snd-test-sound-fail.mp4")
    out = REAL_SOUND_PASS("snd-test-sound-fail", vid)
finally:
    subprocess.run = real_run
ok(CMD and CMD[0][1:] == ["-m", "studio.sounddesign", "auto", "snd-test-sound-fail", vid] and out.endswith("_sd.mp4"),
   "sound_pass runs `python -m studio.sounddesign auto <slug> <video>` and returns the _sd.mp4")
for x in ("test-sound-fail", "test-sound-claude", "test-sound-keep"):
    AP.dismiss(x)

# ------------------------------------------------------------------ 5c. Try again carries on with the project (bug mwgbt1te part 3)
# 2026-11-15: after a failed build, Try again made a brand-new request (a new plan, a new fetch) and left the old project's footage
# behind - in the report a finished --retry-skipped run with 123 shots recovered; the new fetch hit YouTube's bot check (261 of 322
# shots empty). Now a run whose plan is done (its footage too - or, since 2026-12-01, a footage step that stopped part-way) keeps its
# slug / job: its failed stage back to pending, the request "interrupted" (page) / "waiting" (Claude console), and the next step
# resumes it (app.jobs skips the stages that are done; studio.fetch goes on from the shots it found).
print("try again")
TV = []
_to_video0 = SC.to_video
SC.to_video = lambda sid, style, title=None, **kw: (TV.append(sid), _to_video0(sid, style, title))[1]


FETCH_ERR = "Footage search failed (YouTube may be blocking: see log)"     # (app.jobs s_fetch's own words)


def put_found(slug, found):
    """the shots a footage step found so far: shots 1..found with their clip on disk + their rows in sources.json (and two rows that
    count for nothing: a shot that found nothing, a row whose clip is not on disk)"""
    pd_ = os.path.join(PROJ, slug)
    os.makedirs(os.path.join(pd_, "media"), exist_ok=True)
    reg_ = {}
    for i_ in range(1, found + 1):
        if not os.path.isfile(os.path.join(pd_, "media", f"shot_{i_}.mp4")):
            with open(os.path.join(pd_, "media", f"shot_{i_}.mp4"), "wb") as f_:
                f_.write(b"clip")
        reg_[str(i_)] = {"platform": "youtube", "file": f"media/shot_{i_}.mp4"}
    reg_[str(found + 1)] = {"platform": "none"}                         # (nothing found: no clip)
    reg_[str(found + 2)] = {"platform": "youtube", "file": "media/gone.mp4"}   # (its clip is not on disk)
    with open(os.path.join(pd_, "sources.json"), "w", encoding="utf-8") as f_:
        json.dump(reg_, f_)


def failed_run(rid, plan=True, fetch=True, project=True, render="page", done=False, shots=3, found=0, kind=None, jkind=None):
    """a run whose request stopped (as app.jobs.pipeline leaves it): in its build (default), its FOOTAGE step (fetch=False: its plan
    done, its plan.json, `found` of its `shots` shots with their clip on disk), its plan step (plan=False, fetch=False) or after its
    render (done). The build / render ones have no plan.json, as on main (2026-12-02 review: a run whose footage is done carries on
    without one - a Claude-console style like Viet Documentary writes edit.json)"""
    slug = "try-" + rid
    st_ = {k_: {"label": l_, "status": "pending", "pct": 0, "detail": ""} for k_, l_ in jobs.STAGES}
    for k_ in ("upload", "transcribe") + (("plan",) if plan else ()) + (("fetch", "review") if fetch else ()):
        st_[k_]["status"] = "done"
    bad = "join" if done else "build" if fetch else "fetch" if plan else "plan"
    err = {"fetch": FETCH_ERR, "plan": "Planning failed (Gemini unavailable or quota used up - see log)"}.get(bad, "Composition failed for part 4")
    if not done:
        st_[bad].update(status="error", detail=err)
    j_ = {"id": "j" + rid, "slug": slug, "title": "Try", "status": "done" if done else "error", "stage": bad, "stages": st_,
          "options": {"autopilot": rid, "runner": "autopilot" if render == "page" else "claude", "auto_approve": True, "sound_pass": True},
          **({"kind": jkind} if jkind else {})}
    if done:
        for k_ in st_:
            st_[k_]["status"] = "done"
        j_["video"] = f"{slug}/out/{slug}.mp4"
    else:
        j_["error"] = err
    if project:
        jobs.save(j_); jobs.JOBS[j_["id"]] = dict(j_)
        if plan and not fetch and not done:            # its plan step's file (+ one plan card: it needs no footage)
            with open(os.path.join(PROJ, slug, "plan.json"), "w", encoding="utf-8") as f_:
                json.dump({"shots": [{"id": i_, "kind": "clip"} for i_ in range(1, shots + 1)] + [{"id": shots + 1, "kind": "card"}]}, f_)
        if found:                                      # the shots its footage step found before it stopped
            put_found(slug, found)
    return AP.run_put({"id": rid, "stage": "error", "error": f"the render stopped: {err}", "sid": r["sid"],
                       "voice": "clone:me", "style": "documentary", "render": render, "idea": r["idea"], "created": time.time(),
                       "day": "2000-01-01", "slug": slug, "job_id": j_["id"], "video_raw": "old.mp4", "sound_tries": 2,
                       **({"kind": kind} if kind else {})}), j_


ENQ.clear(); TV.clear()
ry, jy = failed_run("test-retry-resume")
AP.retry(ry["id"])
ry = AP.run_get(ry["id"])
jdisk = jobs.load_json(os.path.join(PROJ, ry.get("slug") or "-", "job.json"), {}) or {}
jmem = jobs.JOBS.get(jy["id"]) or {}
ok(ry["stage"] == "render" and ry.get("slug") == "try-test-retry-resume" and ry.get("job_id") == jy["id"] and not ry.get("video_raw")
   and not ry.get("sound_tries") and not os.path.exists(os.path.join(PROJ, "try-test-retry-resume", "plan.json")),
   f"Try again on a run whose plan and footage are done keeps its project: slug + job - with no plan.json too, as before "
   f"({ry.get('slug')}, {ry.get('job_id')})")
ok(jdisk.get("status") == "interrupted" and jdisk.get("stages", {}).get("build", {}).get("status") == "pending" and not jdisk.get("error")
   and all(jdisk.get("stages", {}).get(k_, {}).get("status") == "done" for k_ in ("plan", "fetch", "review"))
   and jmem.get("status") == "interrupted" and jmem.get("stages", {}).get("build", {}).get("status") == "pending",
   f"  its failed stage back to pending, the request 'interrupted' - on disk and in the studio's memory ({jdisk.get('status')} / {jmem.get('status')})")
ry = AP.advance(ry, False, True)
ok(ENQ == [jy["id"]] and not TV and ry["stage"] == "render" and "resumed" in ry["log"][-1][1],
   f"  the next step resumes it (done stages skipped) - no SC.to_video, no new plan or fetch ({ENQ}, {TV}, {ry['log'][-1][1]!r})")
ENQ.clear(); TV.clear()
# 2026-12-01 (the owner's timed Autopilot test): a page render stopped in its FOOTAGE step after 16 of 259 shots and Try again made a
# brand-new project - a new plan (7-10 min with Gemini overloaded, a different plan) and the footage from 0 -, since only a run whose
# plan AND footage were done carried on. Now a done plan is enough: the footage step back to pending, the same request resumed, and
# its fetch step runs studio.fetch again, which goes on from the shots it found
rft_, jft_ = failed_run("test-retry-footage", fetch=False, shots=259, found=16)
AP.retry(rft_["id"])
rft_ = AP.run_get(rft_["id"])
jft_d = jobs.load_json(os.path.join(PROJ, rft_.get("slug") or "-", "job.json"), {}) or {}
jft_m = jobs.JOBS.get(jft_["id"]) or {}
st_ft = jft_d.get("stages") or {}
ok(rft_["stage"] == "render" and rft_.get("slug") == "try-test-retry-footage" and rft_.get("job_id") == jft_["id"]
   and jft_d.get("status") == "interrupted" and not jft_d.get("error") and (st_ft.get("fetch") or {}).get("status") == "pending"
   and all((st_ft.get(k_) or {}).get("status") == "done" for k_ in ("upload", "transcribe", "plan"))
   and jft_m.get("status") == "interrupted" and ((jft_m.get("stages") or {}).get("fetch") or {}).get("status") == "pending",
   f"a run that stopped in its FOOTAGE step (its plan done, 16 of 259 shots found) keeps its project on Try again: the same slug + job, "
   f"its footage step back to pending, the request 'interrupted' - on disk and in the studio's memory (before: a new project, a new "
   f"plan and the footage from 0) ({rft_.get('slug')}, {jft_d.get('status')}, {(st_ft.get('fetch') or {}).get('status')})")
last_ = rft_["log"][-1][1]
ok(last_ == "retry - it carries on with its project try-test-retry-footage: its plan and the 16 shots already found are kept - the "
           "footage search goes on from them" and (rft_.get("resumed") or {}).get("at") == "fetch" and rft_.get("resume") == "retry",
   f"  its log (the card) says what is kept - only the shots with their clip on disk count ({last_!r})")
rft_ = AP.advance(rft_, False, True)
ok(ENQ == [jft_["id"]] and not TV and rft_["stage"] == "render" and rft_["log"][-1][1]
   == "render resumed - Try again carries on with its plan: the footage search goes on from the 16 shots already found",
   f"  the next step resumes that same request - no SC.to_video, no new plan ({ENQ}, {TV}, {rft_['log'][-1][1]!r})")
# ... and the studio's page runner (app.jobs.pipeline, the worker's call) skips the stages that are done - its plan, never planned
# again - and runs the footage step: `python -m studio.fetch <slug>` with no shot list, the plain run that goes on from the shots it
# found (studio.fetch's own resume - tools/fetch_resume_selftest.py)
import studio.preflight as _PF, studio.gta6 as _G6     # noqa: E402
RAN_, CMD_ = [], []
keep_ = (dict(jobs.RUN), jobs.licence_problem, jobs.update_stopped, jobs.study_start, jobs.run_proc)
keep2_ = (_PF.run, _G6.needs_pack, _G6.wants, _G6.is_request)
try:
    jobs.licence_problem = lambda *a, **k: None
    jobs.update_stopped = lambda: False
    jobs.study_start = lambda j: None
    _PF.run = lambda *a, **k: ([], [])
    _G6.needs_pack = _G6.wants = _G6.is_request = lambda *a, **k: False
    jobs.run_proc = lambda j, args, **k: (CMD_.append(list(args)), 0)[1]
    for k_ in jobs.RUN:
        if k_ != "fetch":                              # (every other stage: only that it ran)
            jobs.RUN[k_] = (lambda k_: lambda j: RAN_.append(k_))(k_)
    jobs.JOBS[jft_["id"]]["qc_done"] = True             # (the AI check after the fetch: its own tests)
    jobs.pipeline(jobs.JOBS[jft_["id"]])
finally:
    jobs.RUN.clear(); jobs.RUN.update(keep_[0])
    jobs.licence_problem, jobs.update_stopped, jobs.study_start, jobs.run_proc = keep_[1:]
    _PF.run, _G6.needs_pack, _G6.wants, _G6.is_request = keep2_
jft_p = jobs.load_json(os.path.join(PROJ, "try-test-retry-footage", "job.json"), {}) or {}
ok(RAN_ == ["review", "build", "render", "join"] and [c_[-3:] for c_ in CMD_] == [["-m", "studio.fetch", "try-test-retry-footage"]]
   and jft_p.get("status") == "done" and ((jft_p.get("stages") or {}).get("fetch") or {}).get("status") == "done",
   f"  the studio's page runner then skips the done plan and runs the footage step again: `studio.fetch <slug>`, the plain run that "
   f"goes on from the shots it found ({RAN_}, {[c_[-3:] for c_ in CMD_]}, {jft_p.get('status')})")
ENQ.clear(); TV.clear()                                # (2026-12-02 review) a footage step that stopped before any shot had its clip:
rf0_, jf0_ = failed_run("test-retry-footage0", fetch=False, shots=10)   # the run's line and the step's line both say so - before, the
AP.retry(rf0_["id"])                                   # step's line said it went on "from the shots already found"
rf0_ = AP.advance(AP.run_get(rf0_["id"]), False, True)
lg0_ = [x_[1] for x_ in rf0_["log"][-2:]]
ok(ENQ == [jf0_["id"]] and not TV and rf0_.get("slug") == "try-test-retry-footage0"
   and lg0_ == ["retry - it carries on with its project try-test-retry-footage0: its plan is kept - the footage search starts on it (no "
                "shot had its footage yet)",
                "render resumed - Try again carries on with its plan: the footage search starts on it (no shot had its footage yet)"],
   f"  ... one that stopped before any shot had its clip: carried on too, and both lines on its card say no shot had its footage yet "
   f"({lg0_})")
ENQ.clear(); TV.clear()
rf, jf = failed_run("test-retry-fresh", plan=False, fetch=False)
AP.retry(rf["id"])
rf = AP.run_get(rf["id"])
rg, jg = failed_run("test-retry-gone", fetch=False, project=False)
AP.retry(rg["id"])
rg = AP.run_get(rg["id"])
rn_, jn0_ = failed_run("test-retry-noplan", fetch=False)
os.remove(os.path.join(PROJ, "try-test-retry-noplan", "plan.json"))
AP.retry(rn_["id"])
rn_ = AP.run_get(rn_["id"])
ok(rf["stage"] == "render" and not rf.get("slug") and not rf.get("job_id") and rg["stage"] == "render" and not rg.get("slug")
   and rn_["stage"] == "render" and not rn_.get("slug") and not rn_.get("job_id") and rf["log"][-1][1] == "retry",
   "a run whose PLAN step stopped, whose project is gone, or whose plan.json is gone starts fresh (the next step makes a new request)")
TV.clear(); ENQ.clear()
rsh_, jsh_ = failed_run("test-retry-short", fetch=False, found=2, kind="shorts")                # a Short
rdk_, jdk_ = failed_run("test-retry-desk", fetch=False, found=2, jkind="stickman")            # another desk's request
for x_ in (rsh_, rdk_):
    AP.retry(x_["id"])
rsh_, rdk_ = AP.run_get(rsh_["id"]), AP.run_get(rdk_["id"])
ok(rsh_["stage"] == "render" and not rsh_.get("slug") and not rsh_.get("job_id") and rdk_["stage"] == "render" and not rdk_.get("slug")
   and not rdk_.get("job_id") and (jobs.load_json(os.path.join(PROJ, "try-test-retry-short", "job.json"), {}) or {}).get("status") == "error",
   "a Short, or another desk's request (a Stickman Studio one), that stopped in its footage step: Try again makes a new request as "
   "before - their request is left as it was")
rc_, jc_ = failed_run("test-retry-console", render="claude")
with open(os.path.join(PROJ, "try-test-retry-console", "edit.json"), "w", encoding="utf-8") as f_:   # (2026-12-02 review: a console
    json.dump({"scenes": []}, f_)                      # style like Viet Documentary - studio.hookdoc - writes edit.json, never plan.json;
AP.retry(rc_["id"])                                    # app.status marks its plan + footage steps done as the console goes)
rc_ = AP.run_get(rc_["id"])
jc_d = jobs.load_json(os.path.join(PROJ, rc_.get("slug") or "-", "job.json"), {}) or {}
ok(rc_.get("slug") == "try-test-retry-console" and jc_d.get("status") == "waiting" and (jc_d.get("options") or {}).get("runner") == "claude"
   and jc_d.get("stages", {}).get("build", {}).get("status") == "pending"
   and not os.path.exists(os.path.join(PROJ, "try-test-retry-console", "plan.json"))
   and rc_["log"][-1][1] == "retry - it carries on with its project try-test-retry-console: its plan and footage are kept",
   f"a Claude-console render: kept too, back in the console's queue ('waiting') - its plan + footage done and no plan.json (an "
   f"edit.json: Viet Documentary) as before ({jc_d.get('status')}, {rc_['log'][-1][1]!r})")
import contextlib as _ctl, io as _io                    # noqa: E402
rcf_, jcf_ = failed_run("test-retry-console-footage", render="claude", fetch=False, found=3)
out_ = _io.StringIO()
with _ctl.redirect_stdout(out_):
    AP.main(["retry", rcf_["id"]])                     # (the console's `python -m studio.autopilot retry <run>`)
rcf_ = AP.run_get(rcf_["id"])
jcf_d = jobs.load_json(os.path.join(PROJ, rcf_.get("slug") or "-", "job.json"), {}) or {}
ok(rcf_.get("slug") == "try-test-retry-console-footage" and jcf_d.get("status") == "waiting"
   and ((jcf_d.get("stages") or {}).get("fetch") or {}).get("status") == "pending" and "the 3 shots already found are kept" in rcf_["log"][-1][1]
   and out_.getvalue().strip() == rcf_["log"][-1][1],
   f"  ... one that stopped in its footage step too: back in the console's queue, its footage step to carry on - and the console's "
   f"`retry` prints that line (before: only \"retrying\") ({out_.getvalue().strip()!r})")
rs_, js_ = failed_run("test-retry-sound", done=True)
os.makedirs(os.path.join(PROJ, "try-test-retry-sound", "out"), exist_ok=True)
open(os.path.join(PROJ, js_["video"]), "wb").write(b"raw")          # (its render is on disk)
AP.retry(rs_["id"])
rs_ = AP.run_get(rs_["id"])
js_d = jobs.load_json(os.path.join(PROJ, rs_.get("slug") or "-", "job.json"), {}) or {}
ok(rs_.get("slug") == "try-test-retry-sound" and js_d.get("status") == "done" and js_d.get("video"),
   "a run that failed after its render (the sound pass): its finished render stays - the next step does the sound pass again")
# 2026-11-15 review: a failed sound pass never ends a run in error (the raw render is delivered), so a run whose job.json says done is
# in error almost only because its rendered video is gone (deleted / moved): Try again kept the job "done", the next step went to the
# sound pass and failed on "the rendered video is missing" - every time. Now it renders the video again from its plan + footage
ENQ.clear(); TV.clear()
rv_, jv_ = failed_run("test-retry-novideo", done=True)              # (its render is NOT on disk)
AP.retry(rv_["id"])
rv_ = AP.run_get(rv_["id"])
jv_d = jobs.load_json(os.path.join(PROJ, rv_.get("slug") or "-", "job.json"), {}) or {}
st_v = jv_d.get("stages") or {}
ok(rv_.get("slug") == "try-test-retry-novideo" and rv_.get("job_id") == jv_["id"] and jv_d.get("status") == "interrupted"
   and not jv_d.get("video") and all((st_v.get(k_) or {}).get("status") == "pending" for k_ in ("build", "render", "join"))
   and all((st_v.get(k_) or {}).get("status") == "done" for k_ in ("plan", "fetch", "review")),
   f"a finished render whose video file is gone: Try again renders it again from its plan + footage (build / render / join pending) "
   f"({jv_d.get('status')}, {[(k_, (st_v.get(k_) or {}).get('status')) for k_ in ('build', 'render', 'join')]})")
rv_ = AP.advance(rv_, False, True)
ok(ENQ == [jv_["id"]] and not TV and rv_["stage"] == "render" and not rv_.get("error"),
   f"  the next step re-renders it - never \"the rendered video is missing\" again ({rv_['stage']}, {rv_.get('error')}, {ENQ}, {TV})")
rs_ = AP.advance(rs_, False, False)
ok(rs_["stage"] == "sound" and rs_.get("video_raw") == js_["video"] and "resume" not in rs_,
   f"  (the one whose render is on disk: the next step takes it to the sound pass, no Try again mark left on the run) "
   f"({rs_['stage']}, {rs_.get('resume')})")
ro_, jo_ = failed_run("test-retry-other")
jobs.JOBS.pop(jo_["id"], None)                         # Try again from a console: another process, the studio's memory untouched
AP.retry(ro_["id"])
jobs.JOBS[jo_["id"]] = dict(jo_)                       # ... it still says "error"
ENQ.clear()
ro_ = AP.advance(AP.run_get(ro_["id"]), False, True)
ok(ENQ == [jo_["id"]] and ro_["stage"] == "render", "  a Try again from the console: the studio's step reads the request it resumed on disk (its memory still said error)")
SC.to_video = _to_video0
for x in ("test-retry-resume", "test-retry-fresh", "test-retry-gone", "test-retry-console", "test-retry-sound", "test-retry-other",
          "test-retry-novideo", "test-retry-footage", "test-retry-noplan", "test-retry-short", "test-retry-desk",
          "test-retry-console-footage", "test-retry-footage0"):
    AP.dismiss(x)
    shutil.rmtree(os.path.join(PROJ, "try-" + x), ignore_errors=True)
for x in (jy, jf, jg, jc_, js_, jo_, jv_, jft_, jn0_, jsh_, jdk_, jcf_, jf0_):
    jobs.JOBS.pop(x["id"], None)
ENQ.clear()

# ------------------------------------------------------------------ 5d. Try again starts over when carrying on stops the same way
# 2026-11-15, 2nd review (plan-autopilot, low): Try again kept a plan that stops the build the same way every time (a member
# template that raises on the plan's own values - a TypeError, which R1's safety net does not catch), so every Try again failed
# again; before R3 it made a new plan, which could avoid that template. Now the first Try again still carries on; when the run it
# resumed stops again at the same stage with the same error - or after 2 Try agains that carried on - the next one starts over the
# old way (SC.to_video: a new plan, a new footage search) and the run's log says why
print("try again: starting over")
TV.clear(); ENQ.clear()


def fresh_request(sid, style, title=None, **kw):
    """scripter.to_video: a new request = a new project (its own slug + job), nothing done but the voice-over"""
    TV.append(sid)
    j_ = {"id": f"jfresh{len(TV)}", "slug": f"fresh-{len(TV)}-{sid[:6]}", "title": title, "status": "waiting", "stage": "upload",
          "options": {"style": style}, "stages": {k_: {"label": l_, "status": "done" if k_ in ("upload", "transcribe") else "pending",
                                                       "pct": 0, "detail": ""} for k_, l_ in jobs.STAGES}}
    os.makedirs(os.path.join(PROJ, j_["slug"]), exist_ok=True); jobs.save(j_)
    return j_


SC.to_video = fresh_request


def stop_again(jid, err="Composition failed for part 4", at="build"):
    """the studio ran the request Try again resumed, and it stopped again (its memory + job.json, as app.jobs.pipeline leaves them)"""
    j_ = jobs.JOBS[jid]
    j_.update(status="error", error=err, stage=at)
    j_["stages"][at].update(status="error", detail=err)
    jobs.save(j_)


ra_, ja_ = failed_run("test-retry-again")
AP.retry(ra_["id"])
ra_ = AP.advance(AP.run_get(ra_["id"]), False, True)
ok(ra_.get("slug") == "try-test-retry-again" and ENQ == [ja_["id"]] and not TV,
   f"a first failure still carries on: Try again resumes its project ({ra_.get('slug')}, {ENQ}, {TV})")
stop_again(ja_["id"])                                  # ... and its build stops again, the same way
ra_ = AP.advance(AP.run_get(ra_["id"]), False, True)
ok(ra_["stage"] == "error" and ra_.get("error") == "the render stopped: Composition failed for part 4",
   f"  the resumed build stops again the same way: the card shows the error again ({ra_.get('error')})")
AP.retry(ra_["id"])
ra_ = AP.run_get(ra_["id"])
last_ = ra_["log"][-1][1]
ok(ra_["stage"] == "render" and not ra_.get("slug") and not ra_.get("job_id") and "resume" not in ra_
   and "starts over" in last_ and "same way" in last_,
   f"  the next Try again starts over the old way (no project kept) and the run's log says why ({ra_.get('slug')}, {last_!r})")
ra_ = AP.advance(ra_, False, True)
fresh_ = ra_.get("slug")
ok(TV == [ra_["sid"]] and fresh_ and fresh_ != "try-test-retry-again" and ra_.get("job_id") in ENQ,
   f"  ... and the next step makes a new request (SC.to_video): a new plan, a new footage search ({TV}, {fresh_})")
jn_ = jobs.JOBS[ra_["job_id"]]                         # that new project gets its own Try agains: its first failure carries on
for k_ in ("plan", "fetch", "review"):
    jn_["stages"][k_]["status"] = "done"
stop_again(jn_["id"])
ra_ = AP.advance(AP.run_get(ra_["id"]), False, True)
AP.retry(ra_["id"])
ra2_ = AP.run_get(ra_["id"])
ok(ra_["stage"] == "error" and ra2_.get("slug") == fresh_ and ra2_.get("job_id") == jn_["id"] and len(TV) == 1,
   f"  the new project's own first failure carries on again ({ra2_.get('slug')}, {ra2_['log'][-1][1]!r})")
TV.clear(); ENQ.clear()
rb_, jb_ = failed_run("test-retry-thrice")             # it stops in another way each time: carries on twice, then starts over
for err_, at_ in (("Render failed for part 2", "render"), ("could not join the parts", "join")):
    AP.retry(rb_["id"])
    rb_ = AP.advance(AP.run_get(rb_["id"]), False, True)
    stop_again(jb_["id"], err_, at_)
    rb_ = AP.advance(AP.run_get(rb_["id"]), False, True)
ok(rb_["stage"] == "error" and rb_.get("slug") == "try-test-retry-thrice" and "join" in rb_.get("error", "")
   and ENQ == [jb_["id"]] * 2 and not TV,
   f"a run that stops in another way each time: each Try again carries on ({rb_.get('error')}, {ENQ}, {TV})")
AP.retry(rb_["id"])
rb_ = AP.run_get(rb_["id"])
last_ = rb_["log"][-1][1]
ok(not rb_.get("slug") and not rb_.get("job_id") and "starts over" in last_ and "2 times" in last_,
   f"  ... after 2 Try agains that carried on, the next one starts over (its log says why: {last_!r})")
TV.clear(); ENQ.clear()                                # (2026-12-01) the same rule for a FOOTAGE step that stopped - by its shots
# (2026-12-02 review): app.jobs gives every stopped footage step the same words, so the first version counted ANY 2nd footage stop as
# "the same way" and its Try again threw away the plan and every shot found (200 of 259 in the review's run). Now it stopped the same
# way only when its search found no new shot since that Try again - and a footage Try again that got further counts for nothing toward the 2
rfa_, jfa_ = failed_run("test-retry-footage-again", fetch=False, shots=259, found=16)
AP.retry(rfa_["id"])
rfa_ = AP.advance(AP.run_get(rfa_["id"]), False, True)
ok(rfa_.get("slug") == "try-test-retry-footage-again" and ENQ == [jfa_["id"]] and not TV
   and rfa_.get("resumed") == {"job": jfa_["id"], "n": 0, "at": "fetch", "error": "the render stopped: " + FETCH_ERR, "found": 16},
   f"a footage step that stopped after 16 of 259 shots: its first Try again carries on with its project - its search found shots, so "
   f"it counts for nothing toward the 2 ({rfa_.get('slug')}, {ENQ}, {TV}, {rfa_.get('resumed')})")
put_found("try-test-retry-footage-again", 200)        # ... the resumed search found shots 17-200, then stopped with the same words
stop_again(jfa_["id"], FETCH_ERR, "fetch")
rfa_ = AP.advance(AP.run_get(rfa_["id"]), False, True)
ok(rfa_["stage"] == "error" and rfa_.get("error") == "the render stopped: " + FETCH_ERR,
   f"  the resumed footage step stops again with the same words: the card shows the error again ({rfa_.get('error')})")
ENQ.clear()
AP.retry(rfa_["id"])
rfa_ = AP.advance(AP.run_get(rfa_["id"]), False, True)
lg_ = [x_[1] for x_ in rfa_["log"][-2:]]
ok(rfa_.get("slug") == "try-test-retry-footage-again" and rfa_.get("job_id") == jfa_["id"] and ENQ == [jfa_["id"]] and not TV
   and (rfa_.get("resumed") or {}).get("n") == 0 and (rfa_.get("resumed") or {}).get("found") == 200
   and lg_ == ["retry - it carries on with its project try-test-retry-footage-again: its plan and the 200 shots already found are "
               "kept - the footage search goes on from them",
               "render resumed - Try again carries on with its plan: the footage search goes on from the 200 shots already found"],
   f"  its search had found 184 new shots: the 2nd Try again carries on again, its plan and the 200 shots kept (the first version "
   f"started over here - a new plan and the footage from 0) ({lg_}, {rfa_.get('resumed')})")
stop_again(jfa_["id"], FETCH_ERR, "fetch")             # ... and its footage step stops again, this time without a single new shot
rfa_ = AP.advance(AP.run_get(rfa_["id"]), False, True)
AP.retry(rfa_["id"])
rfa_ = AP.run_get(rfa_["id"])
last_ = rfa_["log"][-1][1]
ok(rfa_["stage"] == "render" and not rfa_.get("slug") and not rfa_.get("job_id") and "resume" not in rfa_ and not TV
   and last_ == ("retry - it starts over with a new plan and new footage: carrying on with its plan stopped again the same way - its "
                 "footage search found no new shot (the render stopped: " + FETCH_ERR + ")"),
   f"  stopped again the same way WITHOUT a new shot: the next Try again starts over the old way (a new request at the next step - "
   f"a new plan, a new footage search) and the run's log says why ({last_!r})")
TV.clear(); ENQ.clear()                                # ... and only its Try agains in a row WITHOUT a new shot count toward the 2:
rfc_, jfc_ = failed_run("test-retry-footage-row", fetch=False, shots=50, found=5)   # 2 stops with no new shot (other words each
LANE_ = "No download lane could reach YouTube: the proxies' saved YouTube logins look stale"   # time), then one after 25 new shots:
seq_ = []                                              # it carries on and its count is 0 again; 3 more without a new shot: it starts over
for found_, err_ in ((None, None), (5, LANE_), (5, FETCH_ERR), (30, FETCH_ERR), (30, LANE_), (30, FETCH_ERR), (30, LANE_)):
    if found_ is not None:                             # (the resumed footage step: the shots its search found, then its stop)
        put_found("try-test-retry-footage-row", found_)
        stop_again(jfc_["id"], err_, "fetch")
        rfc_ = AP.advance(AP.run_get(rfc_["id"]), False, True)
    AP.retry(rfc_["id"])
    rfc_ = AP.run_get(rfc_["id"])
    if rfc_.get("slug") != "try-test-retry-footage-row":
        seq_.append("over")
        break
    seq_.append((rfc_.get("resumed") or {}).get("n"))
    rfc_ = AP.advance(rfc_, False, True)
last_ = rfc_["log"][-1][1]
ok(seq_ == [0, 1, 2, 0, 1, 2, "over"] and "starts over" in last_ and "2 times" in last_ and not TV,
   f"  a footage step's Try agains count toward the 2 only in a row without a new shot - a stop after new shots always carries on "
   f"and counts from 0 again ({seq_}, {last_!r})")
TV.clear(); ENQ.clear()                                # (2026-12-02 review) the Try agains of a footage step count no more once it is
rfb_, jfb_ = failed_run("test-retry-footage-budget", fetch=False, shots=10)   # done (before 2026-12-01 a footage stop made a new
AP.retry(rfb_["id"])                                   # project, its own 2): a footage stop before any shot (it counts: 1), then a
rfb_ = AP.advance(AP.run_get(rfb_["id"]), False, True)   # build stop, then a render stop - in another way each time
n_fb = [(rfb_.get("resumed") or {}).get("n")]
for k_ in ("fetch", "review"):                         # (the studio ran its footage step to the end)
    jobs.JOBS[jfb_["id"]]["stages"][k_]["status"] = "done"
for err_, at_ in (("Composition failed for part 4", "build"), ("Render failed on part 2 (out of memory)", "render")):
    stop_again(jfb_["id"], err_, at_)
    rfb_ = AP.advance(AP.run_get(rfb_["id"]), False, True)
    AP.retry(rfb_["id"])
    rfb_ = AP.advance(AP.run_get(rfb_["id"]), False, True)
    n_fb.append((rfb_.get("resumed") or {}).get("n"))
ok(rfb_.get("slug") == "try-test-retry-footage-budget" and rfb_.get("job_id") == jfb_["id"] and n_fb == [1, 1, 2]
   and ENQ == [jfb_["id"]] * 3 and not TV and "carries on" in rfb_["log"][-2][1],
   f"a footage stop's Try again, then a build stop, then a render stop: each Try again carries on with the project, its plan and all "
   f"its footage (before this review the render stop started over: the footage Try again had used up the 2) ({n_fb}, {ENQ}, {TV})")
stop_again(jfb_["id"], "could not join the parts", "join")   # ... the 2 still hold for the steps after the footage step
rfb_ = AP.advance(AP.run_get(rfb_["id"]), False, True)
AP.retry(rfb_["id"])
rfb_ = AP.run_get(rfb_["id"])
last_ = rfb_["log"][-1][1]
ok(not rfb_.get("slug") and not rfb_.get("job_id") and "starts over" in last_ and "2 times" in last_ and not TV,
   f"  ... and a 3rd stop after its footage step starts over, as before (its log says why: {last_!r})")
# 2026-11-27 review (renderer, round 2): a RENDERER failure is never its plan's, so its Try again never starts over - before, the 2nd
# quick Try again while the repair still failed (the same line again), or the 3rd at the latest (RESUME_MAX), made a new request and
# threw away a project ready to render - and it leaves the plan's own count as it was
RERR = ("the render stopped: RENDERER: the renderer could not be installed: no internet - npm could not reach registry.npmjs.org; "
        "once online, run in the tool folder: npm ci --no-audit --no-fund")
RJ_ = []
for n_ in (0, 1, 2):
    TV.clear(); ENQ.clear()
    rq_, jq_ = failed_run(f"test-retry-renderer{n_}")
    RJ_.append(jq_)
    stop_again(jq_["id"], RERR[len("the render stopped: "):], "render")    # (its job stopped on the renderer, as app.jobs leaves it)
    rs0_ = {"job": jq_["id"], "n": n_, "at": "render", "error": RERR} if n_ else None
    AP.run_put(dict(AP.run_get(rq_["id"]), error=RERR, **({"resumed": rs0_} if n_ else {})))
    AP.retry(rq_["id"])
    rq_ = AP.run_get(rq_["id"])
    last_ = rq_["log"][-1][1]
    ok(rq_["stage"] == "render" and rq_.get("slug") == f"try-test-retry-renderer{n_}" and rq_.get("job_id") == jq_["id"]
       and rq_.get("resumed") == rs0_ and "carries on" in last_ and "starts over" not in last_,
       f"a RENDERER failure after {n_} Try again(s) that carried on (the same line again): Try again keeps its project - never a new "
       f"plan + footage for a renderer problem - and leaves the plan's own count as it was ({rq_.get('resumed')}, {last_!r})")
    rq_ = AP.advance(rq_, False, True)
    ok(ENQ == [jq_["id"]] and not TV and rq_["stage"] == "render", f"  the next step resumes that same request (no SC.to_video: {ENQ}, {TV})")
SC.to_video = _to_video0
for x in ("test-retry-again", "test-retry-thrice", "test-retry-renderer0", "test-retry-renderer1", "test-retry-renderer2",
          "test-retry-footage-again", "test-retry-footage-row", "test-retry-footage-budget"):
    AP.dismiss(x)
    shutil.rmtree(os.path.join(PROJ, "try-" + x), ignore_errors=True)
if fresh_:
    shutil.rmtree(os.path.join(PROJ, fresh_), ignore_errors=True)
for x in (ja_, jb_, jn_, jfa_, jfc_, jfb_, *RJ_):
    jobs.JOBS.pop(x["id"], None)
TV.clear(); ENQ.clear()

# ------------------------------------------------------------------ 6. posted -> tracked; two flops -> a new angle
print("learning")
CH["now"] = NOW + 3 * 86400
CH["videos"].append(dict(id="vid00000008", title="How Zeppelins Ruled the Sky", dur=760, ts=NOW + 1.2 * 86400, views=300))
AP.track(force=True)
tr = AP.track_data()
ok(tr["videos"]["vid00000008"].get("autopilot") == r["id"], "the upload is matched to its Autopilot video by an A/B title")
ok((AP.run_get(r["id"]).get("posted") or {}).get("variant") == "A/B 1", "the run knows which title variant was posted")
fake = AP._new_run(AP.state(), {"key": "win00000002", "subject": "The Dark Truth About Lithium Mines", "angle": None}, AP.report(), ws)
fake.update(stage="ready", kit={"title": "Lithium's Dirty Secret", "variants": []}); AP.run_put(fake)
CH["now"] = NOW + 12 * 86400
CH["videos"].append(dict(id="vid00000009", title="Lithium's Dirty Secret", dur=700, ts=NOW + 2.5 * 86400, views=900))
next(v for v in CH["videos"] if v["id"] == "vid00000008")["views"] = 1200
AP.track(force=True)
rep = AP.report()
ap_rows = [x for x in rep["rows"] if x.get("autopilot")]
ok(len(ap_rows) == 2 and all(x["verdict"] == "flopped" for x in ap_rows), f"two Autopilot uploads tracked, both flopped ({[x['perf'] for x in ap_rows]})")
n = AP.learn(rep, ws)
a = n["angle"]
ok(a.get("name") and a["status"] == "trying a new angle" and "under" in a.get("why", ""), f"two flops in a row -> a new angle ({a.get('name')})")
ok(n["scoreboard"]["autopilot"]["n"] == 2, "scoreboard: Autopilot vs the member's own picks")
ids2 = AP.ideas(10, rep, ws)
ok(all(i["key"] not in ("win00000001", "win00000002") for i in ids2), "ideas already made are not offered again")

# ------------------------------------------------------------------ 6b. the member's YouTube Studio export
print("studio numbers")
import io, zipfile                                                                         # noqa: E402
from studio import studiocsv                                                              # noqa: E402
HDR = ("Content,Video title,Video publish time,Duration,Views,Watch time (hours),Subscribers,Impressions,"
       "Impressions click-through rate (%),Average view duration,Average percentage viewed (%)")
ROWS = [  # id, title, dur, views, impressions, ctr, avd, pct
    ("vid00000001", "The Dark Truth About Deep Sea Mining", 720, 52000, 410000, 6.1, "0:05:10", 43.1),
    ("vid00000002", "How Submarine Cables Actually Work", 660, 18000, 300000, 3.0, "0:04:57", 45.0),
    ("vid00000003", "The Rise and Fall of the Concorde", 900, 95000, 800000, 8.2, "0:07:30", 50.0),
    ("vid00000004", "Why Nobody Builds Airships Anymore", 610, 9000, 150000, 5.0, "0:02:14", 22.0),
    ("vid00000005", "The Rise and Fall of Blockbuster", 840, 61000, 500000, 6.0, "0:06:10", 44.0),
    ("vid00000006", "How Container Ships Actually Work", 700, 11000, 20000, 5.5, "0:04:40", 40.0),
    ("vid00000008", "How Zeppelins Ruled the Sky", 760, 1200, 60000, 2.0, "0:04:49", 38.0),
    ("vid00000009", "Lithium's Dirty Secret", 700, 900, 9000, 5.8, "0:04:47", 41.0),
]
csv_txt = HDR + "\nTotal,,,,247100,9000,1200,2249000,5.4,0:05:20,42.0\n" + "\n".join(
    f'{i},"{t}","Sep 14, 2026",{d},{v},{v * 0.07:.4f},12,{im},{c},{a},{p}' for i, t, d, v, im, c, a, p in ROWS)
zb = io.BytesIO()
with zipfile.ZipFile(zb, "w") as z:
    z.writestr("Chart data.csv", "Date,Views\n2026-10-01,10\n"); z.writestr("Table data.csv", csv_txt); z.writestr("Totals.csv", "Date,Views\n")
pz = studiocsv.parse(zb.getvalue(), "export.zip")
ok(pz["source"] == "zip:Table data.csv" and len(pz["rows"]) == 8 and pz["total"] and pz["total"]["views"] == 247100,
   "studiocsv: the ZIP's Table data.csv, the Total row kept apart, 8 videos")
r1 = pz["rows"][0]
ok(r1["id"] == "vid00000001" and r1["ctr"] == 6.1 and r1["avd"] == 310 and r1["pct"] == 43.1 and r1["impressions"] == 410000,
   "studiocsv: CTR %, AVD m:ss -> seconds, % viewed, impressions")
fr = ("Titre de la vidéo\tVues\tImpressions\tTaux de clics des impressions (%)\tDurée moyenne de visionnage\tPourcentage moyen regardé (%)\n"
      "Total\t250 000\t2 300 000\t5,4\t0:05:20\t42,0\n"
      "The Rise and Fall of Nokia\t63 000\t1 234 567\t4,2\t0:05:33\t41,6\n"
      "Un titre qui n'existe pas sur la chaîne\t10\t100\t1,0\t0:00:30\t10,0\n")
pf = studiocsv.parse(fr)
ok(pf["source"] == "pasted" and pf["rows"][0]["ctr"] == 4.2 and pf["rows"][0]["impressions"] == 1234567 and pf["rows"][0]["pct"] == 41.6,
   "studiocsv: a French table pasted from Studio (tabs, decimal commas, spaces in thousands)")
for bad, what in [("hello\nthis is not a csv", "random text"), (b"PK\x03\x04garbage", "a broken ZIP"),
                  (HDR + "\nTotal,,,,1,1,1,1,1,0:00:01,1\n", "columns but no video rows")]:
    try:
        studiocsv.parse(bad); ok(False, what)
    except SystemExit as e:
        ok("YouTube Studio" in str(e) and "Traceback" not in str(e), f"a bad export ({what}) -> plain words: {str(e)[:70]}...")
zb2 = io.BytesIO()
with zipfile.ZipFile(zb2, "w") as z:
    z.writestr("readme.pdf", "x")
try:
    studiocsv.parse(zb2.getvalue()); ok(False, "zip without table")
except SystemExit as e:
    ok("Table data.csv" in str(e), "a ZIP without the table says what to export")
# real 2026 exports (headers from public export files): look-alike columns, German names, a translated ZIP, looping Shorts
SH = ("Content,Video title,Video publish time,Duration,Engaged views,Average view duration,Average percentage viewed (%),Stayed to watch (%),"
      "Clicks per end screen element shown (%),End screen element clicks,Subscribers gained,Subscribers lost,YouTube Premium views,"
      "YouTube Premium watch time (hours),Views from playlist,Views,Watch time (hours),Subscribers,Impressions,Impressions click-through rate (%)\n"
      "Total,,,,1,0:00:24,81.5,72.61,1,1,1,1,1,1,1,366632,1576.8,448,97850,3.43\n"
      "SS_Whsrltyw,A Short,\"Aug 2, 2026\",35,20000,0:00:26,101.2,75.03,9.9,12,60,11,300,15.49,186,24803,118.5058,49,7430,2.33\n")
rs_ = studiocsv.parse(SH)["rows"][0]
ok(rs_["ctr"] == 2.33 and rs_["watch_h"] == 118.5058 and rs_["subs"] == 49 and rs_["views"] == 24803 and rs_["pct"] == 101.2,
   "a real Shorts export: CTR / watch time / subscribers / views from the right columns (not end screens, Premium, gained, playlists); 101 % viewed kept")
DE = ("Videos,Videotitel,Veröffentlichungszeitpunkt des Videos,Dauer,Aufrufe,Wiedergabezeit (Stunden),Abonnenten,Impressionen,"
      "Klickrate der Impressionen (%),Durchschnittliche Wiedergabedauer,Durchschnittliche Wiedergabedauer in Prozent (%)\n"
      "Gesamt,,,,1000,50.5,3,20000,4.1,0:03:00,40.2\nM1G92FWmdJw,Mein Video,\"Aug 14, 2026\",600,1000,50.5,3,20000,4.1,0:03:00,40.2\n")
zde = io.BytesIO()
with zipfile.ZipFile(zde, "w") as z:
    z.writestr("Diagrammdaten.csv", "Datum,Videos,Videotitel,Aufrufe\n2026-08-14,M1G92FWmdJw,Mein Video,10\n"); z.writestr("Tabellendaten.csv", DE)
pde = studiocsv.parse(zde.getvalue(), "Inhalt 2026-07-16_2026-08-13 Mein Kanal.zip")
rd = pde["rows"][0]
ok(pde["source"] == "zip:Tabellendaten.csv" and rd["id"] == "M1G92FWmdJw" and rd["avd"] == 180 and rd["pct"] == 40.2 and pde["total"],
   "a German ZIP (chart file first): the per-video table by its header, 'Videos' = the id, % viewed vs AVD apart")
ok(pde["period"] == "2026-07-16 to 2026-08-13", "the export's period is read from the ZIP name")
EN26 = "Content,Video title,Video publish time,Duration,Thumbnail impressions,Thumbnail click-through rate (%),Views,Average view duration\nabcdefghijk,T,\"Aug 1, 2026\",60,5000,6.2,300,0:00:40\n"
r26 = studiocsv.parse(EN26)["rows"][0]
ok(r26["impressions"] == 5000 and r26["ctr"] == 6.2, "the 2026 names 'Thumbnail impressions / click-through rate' are read")
try:
    studiocsv.parse("サムネイル,なにか,別の列,もう一つ\n1,2,3,4\n"); ok(False, "unknown language")
except SystemExit as e:
    ok("language" in str(e), "an export in a language it cannot read says so (switch Studio to English) instead of blaming the file")
res = AP.import_studio(zb.getvalue(), "export.zip")
ok(res["matched"] == 8 and not res["missing"], f"import: 8 uploads matched by video id ({res['note'][:60]})")
res2 = AP.import_studio(fr)
ok(res2["matched"] == 1 and res2["unmatched"] == 1 and AP.studio_data()["videos"]["vid00000007"]["ctr"] == 4.2,
   "import: a pasted table without ids is matched by title (and keeps the earlier export)")
ok(len(AP.studio_data()["videos"]) == 9, "two exports merge per video")
try:
    AP.import_studio("Video title\tViews\tImpressions\nNothing like this on the channel\t5\t50\n"); ok(False, "nothing matched")
except SystemExit as e:
    ok("matched" in str(e), "an export of another channel (nothing matches) is refused in plain words")
rep_ = AP.report(); ws_ = AP.niche_winners(CID)
row_of = lambda vid: next(x for x in rep_["rows"] if x["id"] == vid)
w2 = {w["k"]: w for w in AP.why(row_of("vid00000002"), rep_, ws_)}
ok(w2["clicks"]["good"] is False and "title / thumbnail" in w2["clicks"]["text"], f"low CTR -> a title / thumbnail problem ({w2['clicks']['text'][:70]})")
w3 = {w["k"]: w for w in AP.why(row_of("vid00000003"), rep_, ws_)}
ok(w3["clicks"]["good"] is True and w3["retention"]["good"] is True, "high CTR + long retention -> both green")
w4 = {w["k"]: w for w in AP.why(row_of("vid00000004"), rep_, ws_)}
ok(w4["retention"]["good"] is False and "hook / script" in w4["retention"]["text"] and "2:14 of 10:10" in w4["retention"]["text"],
   f"low % viewed -> a hook / script problem ({w4['retention']['text'][:80]})")
w9 = {w["k"]: w for w in AP.why(row_of("vid00000009"), rep_, ws_)}
ok(row_of("vid00000009")["verdict"] == "flopped" and w9.get("reach", {}).get("good") is False, "a flop with normal clicks + retention but few impressions -> reach")
ok([w["k"] for w in AP.why(row_of("vid00000002"), rep_, ws_)][:3] == ["topic", "title", "clicks"], "clicks sits right under the title in the why-list")
small = dict(AP.studio_data()); small["videos"] = dict(small["videos"]); small["videos"]["vid00000006"] = dict(small["videos"]["vid00000006"], impressions=300)
ok(AP.studio_why("vid00000006", row_of("vid00000006"), small)[0]["good"] is None, "under 500 impressions the CTR is not judged")
n_ = AP.learn(rep_, ws_)
so = n_["studio"]["long"]
ok(so["n"] == 9 and abs(so["ctr"] - 5.5) < .01 and "How Zeppelins Ruled the Sky" in so["low_ctr"] and "The Rise and Fall of the Concorde" in so["high_ctr"],
   f"learn(): usual CTR {so['ctr']} %, the least / most clicked uploads")
md_ = open(AP.NOTES_MD, encoding="utf-8").read()
ok("## Your YouTube Studio numbers - videos" in md_ and "Lost viewers early" in md_ and "## Your notes" in md_, "notes.md: a Studio section, the member's notes kept")
AP.set_member_notes("x" * 3000)
b_ = AP._brief(AP.state(), {"subject": "test"}, ws_)
ok("Packaging (the member's YouTube Studio" in b_ and b_.endswith("Titles under 70 characters.") and len(b_) <= 1900,
   "every script's brief gets the packaging + retention lessons, and the PUBLISH KIT rules survive long member notes")
AP.set_member_notes("My viewers love real numbers.")
v_ = AP.view()
ok(v_["studio"]["n"] == 9 and next(x for x in v_["report"] if x["id"] == "vid00000002")["studio"]["ctr"] == 3.0, "view(): the Studio status + each row's numbers")
AP.forget_studio()
ok(AP.view()["studio"] is None and all(w["k"] not in ("clicks", "retention") for w in AP.why(row_of("vid00000002"), rep_, ws_)),
   "without the export: no clicks / retention items, everything else as before")
AP.import_studio(zb.getvalue(), "export.zip")

# ------------------------------------------------------------------ 6c. the thumbnail check (fake thumbnails, a fake claude)
print("thumbnails")
from PIL import Image                                                                      # noqa: E402
import numpy as np                                                                         # noqa: E402
import subprocess                                                                          # noqa: E402


def jpg(kind, seed):                                   # like YouTube's hqdefault: 480x360, the 16:9 picture between black bars
    rng = np.random.default_rng(seed)
    if kind == "pop":                                  # a winner: a bright subject on a dark background, strong colours
        a = np.zeros((270, 480, 3), "uint8"); a[60:210, 150:330] = [255, 200 + seed % 40, 20]; a[:, :90] = [200, 20, 40]
    else:                                              # a flat, grey thumbnail
        a = (120 + rng.integers(-6, 6, (270, 480, 1))).repeat(3, 2).astype("uint8")
    a = np.concatenate([np.zeros((45, 480, 3), "uint8"), a, np.zeros((45, 480, 3), "uint8")])
    b = io.BytesIO(); Image.fromarray(a).save(b, "JPEG", quality=90); return b.getvalue()


class FakeResp:
    def __init__(self, data): self.content, self.ok = data, data is not None


GETS = []
class FakeSess:
    def get(self, url, timeout=None):
        vid = url.split("/vi/")[1].split("/")[0]; GETS.append(vid)
        return FakeResp(None if vid.startswith("privat") else jpg("pop" if vid.startswith("win") else "flat" if vid in ("vid00000004", "vid00000008") else "pop", len(GETS)))


REAL_SESSION = NF._session                              # the real one (the review checks build it once)
NF._session = lambda: FakeSess()
APT.maybe = APT_MAYBE
mp, mf = APT.measure(APT.fetch("win00000001")), APT.measure(APT.fetch("vid00000004"))
ok(mp["contrast"] > 2 * mf["contrast"] and mp["colourful"] > 3 * mf["colourful"] and len(mp["colours"]) == 3, "measure(): contrast + colour + the main colours")
n0 = len(GETS); APT.fetch("win00000001")
ok(len(GETS) == n0, "a thumbnail is fetched once (cached)")
ok(Image.open(APT.fetch("win00000001")).size == (480, 270), "hqdefault's black bars are cropped (480x270, the real picture)")
ok(APT.fetch("privat00001") is None, "a private / removed video has no thumbnail - skipped, no crash")
ups = [{"id": f"vid0000000{k}", "title": f"upload {k}"} for k in (1, 2, 4, 8)] + [{"id": "privat00002", "title": "private"}]
wins = [{"id": f"win0000000{k}", "title": f"winner {k}"} for k in range(1, 5)]
WHICH = [None]
real_which = shutil.which
APT.shutil.which = lambda c: WHICH[0]
msg = APT.maybe(ups, wins, auto=False, bg=False)
b = APT.pending()
ok(b and b["status"] == "waiting" and len(b["uploads"]) == 4 and os.path.exists(b["sheet"]), f"no headless Claude: the batch waits for a Claude tab ({msg})")
pr = open(os.path.join(os.path.dirname(b["sheet"]), "prompt.md"), encoding="utf-8").read()
ok("M4: upload 8" in pr and "W1: winner 1" in pr and b["sheet"] in pr and "```json" in pr, "prompt: the sheet to LOOK at, W / M labels with titles, the JSON layout")
ok(Image.open(b["sheet"]).size[0] == 4 * (APT.TW + 4), "one contact sheet: 4 thumbnails a row, big enough to read their words")
ok(APT.maybe(ups, wins, auto=False, bg=False).startswith("thumbnails wait"), "while a batch waits no second one is made")
ok(APT.why_item("vid00000004")["text"].startswith("measured: contrast") and APT.why_item("vid00000004")["good"] is False,
   "before Claude answers: the measured part (flat + grey vs the winners -> red)")
bb = APT.next_batch()
ok(bb["id"] == b["id"] and APT.get(b["id"])["status"] == "running", "next (a Claude tab): the batch is marked running")
ans = os.path.join(TMP, "thumbs_answer.md")
open(ans, "w", encoding="utf-8").write("here\n```json\n" + json.dumps({"winners": {"text": "2-3 words", "faces": "a shocked face"},
    "uploads": [{"n": "M1", "text": 2, "face": "face", "contrast": 5, "colours": "yellow on black", "subject": 5, "score": 8, "verdict": "matches the winners", "fix": "keep it"},
                {"n": "M3", "text": 11, "face": "none", "contrast": 1, "colours": "grey", "subject": 2, "score": 3, "verdict": "a wall of text", "fix": "3 words max, one big object"},
                {"n": "M9", "score": 9}]}) + "\n```\n")
ok(APT.save(b["id"], ans) == 2 and APT.get(b["id"])["status"] == "done", "save: the JSON answer -> 2 scored (an unknown M9 ignored)")
w4 = APT.why_item("vid00000004")
ok(w4["good"] is False and "3/10" in w4["text"] and "11 words" in w4["text"] and "3 words max" in w4["text"], f"why: score, text, fix ({w4['text'][:70]})")
ok(APT.why_item("vid00000001")["good"] is True, "a thumbnail that matches the winners is green")
ok("Short" in APT.why_item("vid00000001", short=True)["text"], "a Short's thumbnail is not scored (the feed plays the video)")
for badans, what in [("no json here", "no JSON"), ("```json\n{\"uploads\": [{\"n\": \"M77\"}]}\n```", "no matching M")]:
    open(ans, "w", encoding="utf-8").write(badans)
    try:
        APT.save(b["id"], ans); ok(False, what)
    except SystemExit as e:
        ok("Traceback" not in str(e), f"a bad answer ({what}) -> plain words: {str(e)[:60]}")
ok(APT.maybe(ups, wins, auto=False, bg=False) is None, "one automatic check a day")
CALLS = []
os.environ["ANTHROPIC_API_KEY"] = "sk-test-not-real"
def fake_claude(args, **kw):
    cwd, md = kw.get("cwd") or "", []               # md: every CLAUDE.md claude -p would load, from its cwd upwards
    up = os.path.abspath(cwd)
    while up:
        md += [os.path.join(up, "CLAUDE.md")] if os.path.isfile(os.path.join(up, "CLAUDE.md")) else []
        up = "" if os.path.dirname(up) == up else os.path.dirname(up)
    CALLS.append((args, cwd, kw.get("env"), os.path.isfile(os.path.join(cwd, "sheet.jpg")), md))
    out = "```json\n" + json.dumps({"uploads": [{"n": f"M{i + 1}", "score": 6, "text": 1, "face": "character", "contrast": 3, "subject": 4,
                                                  "verdict": "ok", "fix": "bigger subject"} for i in range(4)]}) + "\n```"
    return subprocess.CompletedProcess(args, 0, out, "")
WHICH[0] = "/usr/bin/claude"
real_run = APT.subprocess.run
APT.subprocess.run = fake_claude
try:
    m2 = APT.maybe(ups, wins, auto=True, force=True, bg=False)
finally:
    APT.subprocess.run = real_run
a_, cwd_, _, sheet_, md_ = CALLS[0]
os.environ.pop("ANTHROPIC_API_KEY", None)
ok("ANTHROPIC_API_KEY" not in (CALLS[0][2] or {}), "the headless check never bills an API key from .env (the member's own Claude login)")
ok(m2 == "thumbnail check done" and a_[0] == "/usr/bin/claude" and "--tools" in a_ and a_[a_.index("--tools") + 1] == "Read"
   and sheet_, "auto mode: headless claude with the Read tool only, the batch's sheet next to it")
_in = lambda p, d: os.path.normcase(os.path.abspath(p)).startswith(os.path.normcase(os.path.abspath(d)) + os.sep)   # noqa: E731
ok(cwd_ and not _in(cwd_, APT._dir()) and not _in(cwd_, ROOT) and os.path.join(ROOT, "CLAUDE.md") not in md_
   and not os.path.exists(cwd_),
   "(2026-11-15) ... run from a temp folder outside the studio, not the batch folder (library/autopilot/thumbs/<batch> is inside "
   "it: claude -p loaded the studio's CLAUDE.md, ~10k tokens, with every check) - the folder removed afterwards")
ok(APT.status()["scored"] == 4 and APT.why_item("vid00000002")["text"].startswith("6/10"), "every upload of the batch scored")
WHICH[0] = None
nb = APT.new_batch(ups, wins, force=True)
try:
    APT.run(nb["id"]); ok(False, "no claude")
except SystemExit as e:
    ok("check my thumbnails" in str(e), "no Claude Code on the PC -> plain words, the batch stays for a Claude tab")
for x in APT.batches():
    if x["status"] in ("waiting", "running"):
        x["status"] = "done"; APT._put(x)
APT.shutil.which = real_which
rw = next(x for x in AP.report()["rows"] if x["id"] == "vid00000004")
ok(next(w for w in AP.why(rw, AP.report(), AP.niche_winners(CID)) if w["k"] == "thumbnail")["text"].startswith("6/10"), "the why-list carries the thumbnail verdict")
v_ = AP.view()
ok(v_["thumbs"]["scored"] == 4 and next(x for x in v_["report"] if x["id"] == "vid00000002")["thumb_score"] == 6, "view(): the check's status + each row's score")

# ------------------------------------------------------------------ 7. the page API
print("page API")
from app import server                                                                    # noqa: E402
c = server.app.test_client()
ok(c.get("/autopilot").status_code == 200, "GET /autopilot serves the page")
v = c.get("/api/autopilot").get_json()
ok(v["state"]["channel"]["cid"] == CID and v["report"] and v["runs"], "GET /api/autopilot: state, uploads, runs")
ok(any(row.get("why") for row in v["report"]), "the report rows carry their why")
res = c.post("/api/autopilot/setup", json={"link": "https://youtube.com/@megastories", "style": "documentary", "voice": "clone:me", "per_day": "2"})
ok(res.status_code == 400 and "proxy" in res.get_json()["error"], "POST setup 2/day without a proxy -> 400 in plain words")
dl = c.get(f"/api/autopilot/run/{r['id']}/video")
ok(dl.status_code == 200 and dl.data == b"sd", "Download video on the ready card serves the sound-passed _sd.mp4")
dl.close(); os.remove(os.path.join(PROJ, r["slug"], "out", "x_sd.mp4"))
ok(c.get(f"/api/autopilot/run/{r['id']}/video").status_code == 404, "a missing video file is a 404, never a path outside projects/")
ok(c.post(f"/api/autopilot/run/{r['id']}/posted", json={"link": "nonsense"}).status_code == 400, "posted with a bad link -> 400")
html = open(os.path.join(ROOT, "app", "static", "autopilot.html"), encoding="utf-8").read()
ok("confirm(" not in html and "alert(" not in html and "ask.js" in html, "the page uses ask()/say(), never confirm()/alert()")
ok('name="mode" value="tracker"' in html and "function chart(" in html, "the page has the tracker-only choice and the views chart")
res = c.post("/api/autopilot/studio", data={"file": (io.BytesIO(zb.getvalue()), "export.zip")}, content_type="multipart/form-data")
ok(res.status_code == 200 and res.get_json()["studio"]["n"] >= 8 and "matched" in res.get_json()["studio_result"], "POST /api/autopilot/studio with the ZIP")
res = c.post("/api/autopilot/studio", data={"text": "nonsense"})
ok(res.status_code == 400 and "Advanced mode" in res.get_json()["error"], "a pasted text that is no export -> 400 with how to export")
ok(c.post("/api/autopilot/studio", data={}).status_code == 400, "nothing sent -> 400 in plain words")
ok(c.delete("/api/autopilot/studio").get_json()["studio"] is None, "DELETE /api/autopilot/studio forgets the numbers")
res = c.post("/api/autopilot/thumbs")
ok(res.status_code == 200 and "thumbs_msg" in res.get_json(), f"POST /api/autopilot/thumbs ({res.get_json().get('thumbs_msg')})")
for t in [t for t in threading.enumerate() if t.name == "autopilot-thumbs"]:
    t.join(10)
res = c.post("/api/autopilot/tracking", json={"on": False})
ok(res.status_code == 200 and res.get_json()["tracking"] is False, "POST /api/autopilot/tracking turns the views check off")
c.post("/api/autopilot/tracking", json={"on": True})
# ------------------------------------------------------------------ 8. Shorts on autopilot
print("shorts")
OUTL = {COMP: [("swin0000001", "This Ship Broke the Ocean in Half", 22), ("swin0000002", "The Tallest Bridge Nobody Uses", 31),
               ("swin0000003", "Why This Dam Leaks on Purpose", 27)]}
SCO = []
def fake_outliers(url, n=6, fresh=False):              # scripter.channel_short_outliers (the competitor's Shorts tab)
    cid = url.rstrip("/").split("/")[-1]; SCO.append(cid)
    return {"channel": url, "shorts": 40, "median_views": 10000, "fallback": False,
            "outliers": [{"id": i, "title": t, "views": 90000, "s": s_, "x": 9.0} for i, t, s_ in OUTL.get(cid, [])]}
SC.channel_short_outliers = fake_outliers
CH["shorts"] = [dict(id="short000001", title="This Canal Moves Ships Uphill", views=1000),
                dict(id="short000002", title="The Rise and Fall of a Tiny Island", views=2000),
                dict(id="short000003", title="The Truth About Container Ports", views=50000)]
# the tracker reads the Shorts tab; Shorts only vs Shorts (a track.json from before this update: its Shorts tab never read)
tr0 = AP.track_data(); tr0.pop("read_shorts", None); AP._w(AP.TRACK, tr0)
AP.track(force=True)
tr_ = AP.track_data()
ok(tr_["videos"]["short000003"]["short"] is True and tr_["videos"]["vid00000001"]["short"] is False and tr_.get("shorts_tab"),
   "the tracker reads the Shorts tab too and flags each upload Short / long-form by its tab (Shorts run up to 3 min)")
rp_ = AP.report()
s3 = next(x for x in rp_["rows"] if x["id"] == "short000003")
ok(rp_["median_short"] == 2000 and s3["x"] == 25.0 and s3["verdict"] == "outlier" and rp_["median"] > 10000,
   f"Shorts have their own median ({rp_['median_short']}) - a 50K Short is an outlier among Shorts, the long-form median is untouched")
ok(s3["age_d"] is None and s3["settled"], "Shorts found on the tab's FIRST read existed before: no invented age (first seen != published), counted as settled")
CH["shorts"].insert(0, dict(id="short000004", title="A Brand New Short", views=300))
AP.track(force=True)
s4 = next(x for x in AP.report()["rows"] if x["id"] == "short000004")
ok(s4["age_d"] is not None and s4["verdict"] == "too early", "a Short that appears at the top on a later read IS new (too early to judge)")
# Shorts winners: the competitors' Shorts outliers, never the member's own channel, once a day
n_sw = AP.refresh_shorts_winners(force=True)
ok(n_sw == 3 and SCO == [COMP] and CID not in SCO, "Shorts winners = the competitor's Shorts outliers (never the member's channel)")
ok(AP.refresh_shorts_winners() == 3 and SCO == [COMP], "Shorts winners are read at most once a day")
sw = AP.niche_winners(CID, short=True)
ok([w["id"] for w in sw][:3] == ["swin0000001", "swin0000002", "swin0000003"] and all(w["short"] for w in sw)
   and not any(w["id"].startswith("win") for w in sw), "niche_winners(short=True): only Shorts winners")
ok(not any(w.get("short") for w in AP.niche_winners(CID)), "niche_winners(): only long-form winners")
# setup Shorts
AP._LOOP["stop"].set()                                 # the API tests started the studio's own loop: stop it, or its step and ours
if AP._LOOP.get("t"):                                  # race for the tick lock ("another Autopilot step is running")
    AP._LOOP["t"].join(30)
VOICES[:] = [{"id": "clone:me", "name": "Me", "language": "en"}]
st, _ = AP.setup("https://youtube.com/@megastories", None, "clone:me", 1, "page", kind="shorts", short_format="list")
ok(st["kind"] == "shorts" and st["render"] == "claude" and st["style"] is None and st["short_format"] == "list"
   and not st.get("catalog") and not st.get("angle"), "setup Shorts: no style, always the Claude console, a new format + angle")
for x in AP.runs():
    if x["stage"] in AP.ACTIVE:
        AP._fail(x, "test: make room for the Shorts run")
s_ = AP.state(); s_["last_track"] = time.time(); s_["day_test"] = 1; AP._save_state(s_)
for x in AP.runs():
    if x.get("day") == AP._today():
        x["day"] = "2000-01-01"; AP.run_put(x)
line = AP.tick(in_server=True)
s_ = AP.state()
crq = SC._j(SC.D("requests", s_["catalog_rid"] + ".json"))
ok("youtube.com/shorts/short000003" in crq["args"]["url"], f"the Shorts format is learned from the channel's best SHORT ({line[:60]})")
cat = {"name": "Mega Shorts", "niche": "megaprojects", "short": True, "structure": [{"beat": "hook", "share_pct": 100}], "topic_ideas": []}
open(os.path.join(TMP, "scat.md"), "w", encoding="utf-8").write("```json\n" + json.dumps(cat) + "\n```")
SC.set_status(s_["catalog_rid"], "running"); SC.save(s_["catalog_rid"], os.path.join(TMP, "scat.md"))
line = AP.tick(in_server=True)
rs_ = AP.active_run()
ok(rs_ and rs_["kind"] == "shorts" and rs_["render"] == "claude" and rs_["idea"]["short"], f"a Shorts run starts from a Shorts winner ({line[:70]})")
srq = SC._j(SC.D("requests", rs_["script_rid"] + ".json"))
ok(srq["args"]["seconds"] == "auto" and srq["args"]["format"] == "list" and srq["args"]["ref"].endswith(COMP) and "minutes" not in srq["args"],
   "the Short's script: seconds=auto, length measured from the competitor's Shorts outliers (ref), the chosen format, no minutes")
ok("ONE story-tied call to action" in srq["args"]["notes"] and "3-5 hashtags" in srq["args"]["notes"], "the brief: one story-tied CTA, the vertical kit")
SC.set_status(rs_["script_rid"], "running")
SC.build_prompt(SC._j(SC.D("requests", rs_["script_rid"] + ".json")))         # what `next` / auto mode do before the writer answers
srq = SC._j(SC.D("requests", rs_["script_rid"] + ".json"))
ok(((srq.get("short") or {}).get("length") or {}).get("seconds") in range(20, 35), f"the measured length: {((srq.get('short') or {}).get('length') or {}).get('seconds')} s from the outliers (22 / 27 / 31 s)")
smd = """# This Bridge Was Built Backwards
TITLES: The Bridge Built From Both Ends | Nobody Expected This Bridge | Built Backwards on Purpose
FORMAT: list   ENGINE: shorts fact   LENGTH: 27 s, 80 words, 3.0 w/s
IDEA: a bridge built from both ends that met in the middle
HOOK VARIANTS:
1. * This bridge was built backwards.
## SCRIPT
This bridge was built backwards, on purpose.
Engineers started on both banks at once.
Number three is the strangest.
But the two halves missed by four centimetres.
So they heated one side with fire until it grew.
Comment which bridge you'd trust.
## SHOTS
1 | the bridge | none
## BEATS
hook | 0 %
## CHECK
CHECK: 22/22
## SOURCES TO CHECK
- four centimetres
## DESCRIPTION
Two halves, one gap, and a fire.
#shorts #bridges
## TAGS
bridge, engineering, megaprojects, construction"""
open(os.path.join(TMP, "sscript.md"), "w", encoding="utf-8").write(smd)
TOV = []
def fake_to_short(sid, style, title=None):              # scripter._to_short for a fact / list Short: a plain project, NO job.json
    TOV.append((sid, style)); slug = f"ap-short-{sid[:6]}-{len(TOV)}"     # one project per Short (two Shorts the same hour never share one)
    os.makedirs(os.path.join(PROJ, slug, "out"), exist_ok=True)
    return {"slug": slug}
SC.to_video = fake_to_short                            # before the save: the save itself moves the run on (script -> its project)
SC.save(rs_["script_rid"], os.path.join(TMP, "sscript.md"))
AP.tick(in_server=True)
rs_ = AP.run_get(rs_["id"])
k_ = rs_["kit"]
ok(k_["vertical"] and k_["hashtags"][0] == "#shorts" and 3 <= len(k_["hashtags"]) <= 5 and "#" not in k_["description"],
   f"the vertical kit: {' '.join(k_['hashtags'])} (3-5, #shorts first), the description without its hashtag line")
ok(len(k_["variants"]) == 2 and not k_["thumbnail"] and k_["cover"], "2 title variants, no thumbnail (a cover-frame note)")
lint_ = (SC._j(SC.D("scripts", rs_["sid"], "meta.json")) or {}).get("lint") or {}
ok(not any(f.startswith(("cta", "clean end")) for f in lint_.get("fails", [])),
   "the brief's CTA example (one story-tied ask as the last line) passes the studio's Shorts check")
ok(any("script check" in n for n in k_["notes"]), "the kit names the script check's FAILs (the console fixes them before voicing)")
meta_ = SC._j(SC.D("scripts", rs_["sid"], "meta.json"))
ok(meta_["voice_pick"] == "clone:me" and not os.path.exists(SC.D("scripts", rs_["sid"], "voice.mp3")),
   "no separate voice-over: the Shorts engine speaks it in the member's clone (voice_pick)")
ok(rs_["stage"] == "render" and rs_["slug"].startswith("ap-short-") and rs_.get("job_id") is None and TOV,
   "a fact / list Short becomes a plain shorts project (no job.json) without a crash")
ok(json.load(open(os.path.join(PROJ, rs_["slug"], "autopilot.json")))["run"] == rs_["id"], "the project is marked as Autopilot's (autopilot.json)")
AP.tick(in_server=True)
rs_ = AP.run_get(rs_["id"])
ok(rs_["stage"] == "render" and "make my autopilot videos" in rs_["detail"], "it waits for the Claude console, saying so")
td = AP.todo()
ok(len(td) == 1 and td[0]["kind"] == "shorts" and f"done {rs_['id']}" in td[0]["how"] and "studio.shorts voice" in td[0]["how"],
   "todo(): the console gets the exact steps (voice in the clone, make, sound pass, done)")
try:
    AP.done(rs_["id"], "../../etc/passwd"); ok(False, "outside")
except SystemExit:
    ok(True, "done <run> refuses a file outside projects/")
time.sleep(.01)
open(os.path.join(PROJ, rs_["slug"], "out", "short_sd.mp4"), "wb").write(b"short")
AP.tick(in_server=True)
rs_ = AP.run_get(rs_["id"])
ok(rs_["stage"] == "ready" and rs_["video"] == rs_["slug"] + "/out/short_sd.mp4", "the console's out/short_sd.mp4 -> ready to download")
r3d = AP.run_put({"id": "test-short-3d", "kind": "shorts", "stage": "render", "render": "claude", "sid": rs_["sid"], "voice": "clone:me",
                  "idea": rs_["idea"], "created": time.time(), "day": "2000-01-01", "slug": "ap-3d-x", "job_id": "j3dx"})
jobs.save({"id": "j3dx", "slug": "ap-3d-x", "kind": "shorts", "status": "waiting", "options": {"runner": "claude", "autopilot": "test-short-3d"}, "stages": {}})
r3d = AP.advance(r3d, False, True)
ok(r3d["stage"] == "render", "a Shorts Studio request (3D) waits while its job.json says waiting")
jobs.save({"id": "j3dx", "slug": "ap-3d-x", "kind": "shorts", "status": "done", "video": "ap-3d-x_1/out/short_sd.mp4", "options": {}, "stages": {}})
ok(AP.advance(r3d, False, True)["stage"] == "ready", "... and is ready when the console's `app.shorts_req done` marks it")
AP.dismiss("test-short-3d")
rf = AP.run_put({"id": "test-short-fail", "kind": "shorts", "stage": "error", "sid": rs_["sid"], "voice": "clone:me", "idea": rs_["idea"],
                 "created": time.time(), "day": "2000-01-01"})
ok(AP.retry("test-short-fail")["stage"] == "render", "retrying a failed Short goes back to the hand-off (Shorts never take the voice step)")
AP.dismiss("test-short-fail")
tr0 = AP.track_data(); tr0["videos"]["short000003"]["dur"] = 29; AP._w(AP.TRACK, tr0)      # its watch page gave the length
rw_ = next(x for x in AP.report()["rows"] if x["id"] == "short000003")
wl = {w["k"]: w for w in AP.why(rw_, AP.report(), AP.niche_winners(CID, short=True))}
ok("niche winners 0:27" in wl["length"]["text"] or "0:27" in wl["length"]["text"], f"a Short's length is judged against the Shorts winners ({wl['length']['text'][:60]})")
ok(AP.learn()["kind"] == "shorts", "learning follows the kind Autopilot makes (Shorts)")
vv = c.get("/api/autopilot").get_json()
ok(vv["kind"] == "shorts" and vv["short_formats"]["list"] and vv["median_short"] == 2000, "GET /api/autopilot: kind, the Shorts formats, the Shorts median")
res = c.post("/api/autopilot/setup", json={"link": "https://youtube.com/@megastories", "voice": "clone:me", "kind": "shorts", "short_format": "story"})
ok(res.status_code == 200 and res.get_json()["state"]["short_format"] == "story", "POST setup with kind Shorts (no style needed)")
EN = json.load(open(os.path.join(ROOT, "app", "static", "i18n", "en.json"), encoding="utf-8"))   # the page's texts (interface languages)
ok('name="kind" value="shorts"' in html and 't("autopilot.kit.hashtags")' in html and EN["autopilot.kit.hashtags"] == "Hashtags",
   "the page has the Long-form / Shorts choice and the vertical kit")
# saved short styles (Shorts Studio -> My short styles, app/short_saved.py) as an Autopilot Shorts format "style:<id>"
from app import autopilot_api as _AAPI, short_saved as SSV                                 # noqa: E402
if _AAPI._BG.get("t"):                                 # the setup POST above started a tick in the background: let it finish
    _AAPI._BG["t"].join(30)
sd_ = os.path.join(_US.DIR, "my_rescue"); os.makedirs(sd_)
json.dump({"id": "my_rescue", "name": "My rescue", "niche": "Shorts", "status": "ready", "stage": "done", "pct": 100, "created": time.time(),
           "format": "shortstyle", "shortstyle": {"engine": "commentary", "seconds": 24}}, open(os.path.join(sd_, "request.json"), "w"))
json.dump({"v": 1, "id": "my_rescue", "name": "My rescue", "engine": "commentary", "shorts_format": "commentary", "voiced": True,
           "length": {"seconds": 24, "source": "their channel's outlier shorts"}, "pace": {"wps_theirs": 3.1},
           "structure": {"beats": [{"tag": "HOOK", "a": 0, "b": 0.12, "words": 9}, {"tag": "TURN", "a": 0.12, "b": 0.5, "words": 20},
                                   {"tag": "QUESTION", "a": 0.9, "b": 1, "words": 6}], "hook_s": 2.8, "ending": "question"},
           "recipe": {"format": "commentary", "caption": "bounce", "loop": False, "cut_fx": "whoosh"}}, open(os.path.join(sd_, "shortstyle.json"), "w"))
vv = c.get("/api/autopilot").get_json()
ok([s_["id"] for s_ in vv["short_styles"] if not s_.get("pack")] == ["style:my_rescue"] and "My rescue" in vv["short_styles"][0]["name"]
   and all(s_["name"].startswith("Instagram · ") for s_ in vv["short_styles"] if s_.get("pack")),
   "GET /api/autopilot lists the member's saved short styles first as Shorts formats (style:<id>), then the shipped Instagram ones")
try:
    AP.setup("https://youtube.com/@megastories", None, "clone:me", 1, "page", kind="shorts", short_format="style:gone_one")
    ok(False, "setup with a deleted style")
except SystemExit as e:
    ok("not on this PC any more" in str(e), "setup refuses a saved short style that is gone, in plain words")
st, _ = AP.setup("https://youtube.com/@megastories", None, "clone:me", 1, "page", kind="shorts", short_format="style:my_rescue")
ok(st["short_format"] == "style:my_rescue" and "My rescue" in st["style_name"] and st["render"] == "claude" and not st.get("catalog"),
   "setup Shorts in a saved style: format style:<id>, the console renders, a new format")
for x in AP.runs():
    if x["stage"] in AP.ACTIVE:
        AP._fail(x, "test: make room for the saved-style run")
    if x.get("day") == AP._today():
        x["day"] = "2000-01-01"; AP.run_put(x)
line = AP.tick(in_server=True)
s_ = AP.state()
ok(s_.get("catalog") == "builtin:commentary" and "My rescue" in (s_.get("catalog_from") or ""),
   f"a saved style IS the format: the built-in format of its engine, no catalogue request ({line[:60]})")
rs_ = AP.active_run() or (AP.tick(in_server=True) and AP.active_run())
ok(rs_ and rs_["short_format"] == "style:my_rescue", "a Shorts run starts in the saved style")
srq = SC._j(SC.D("requests", rs_["script_rid"] + ".json"))
ok(srq["args"]["seconds"] == "24" and srq["args"]["format"] == "commentary" and "SAVED SHORT STYLE 'My rescue'" in srq["args"]["notes"]
   and "HOOK 0-12% ~9w" in srq["args"]["notes"] and "ref" not in srq["args"],
   "its script: the style's length (24 s, measured when it was saved), its engine's format, its beat map in the notes")
SC.set_status(rs_["script_rid"], "running")
SC.build_prompt(SC._j(SC.D("requests", rs_["script_rid"] + ".json")))
open(os.path.join(TMP, "sscript2.md"), "w", encoding="utf-8").write(smd.replace("This Bridge Was Built Backwards", "The Bridge That Met Itself"))
SC.save(rs_["script_rid"], os.path.join(TMP, "sscript2.md"))
AP.tick(in_server=True)
rs_ = AP.run_get(rs_["id"])
pj_ = os.path.join(PROJ, rs_.get("slug") or "-")
tj_ = json.load(open(os.path.join(pj_, "target.json"))) if os.path.isfile(os.path.join(pj_, "target.json")) else {}
sj_ = json.load(open(os.path.join(pj_, "shorts.json"), encoding="utf-8")) if os.path.isfile(os.path.join(pj_, "shorts.json")) else {}
ok(rs_["stage"] == "render" and tj_.get("short_style") == "my_rescue" and os.path.isfile(os.path.join(pj_, "style.json"))
   and sj_.get("caption") == "bounce" and sj_.get("loop") is False and sj_.get("target_s") == 24,
   "the plain shorts project carries the style: target.json short_style, style.json, the look + length in shorts.json")
td_ = [t_ for t_ in AP.todo() if t_["run"] == rs_["id"]]
ok(td_ and "IN THE MEMBER'S SAVED SHORT STYLE (my_rescue)" in td_[0]["how"] and "app.shorts_req style my_rescue" in td_[0]["how"]
   and "never re-run `reverse`" in td_[0]["how"], "todo tells the console to follow the saved style's recipe")
jx = {"id": "jstyle", "slug": "ap-style-req", "options": {"runner": "claude"}}
AP._attach_short_style({"kind": "shorts", "short_format": "style:my_rescue"}, jx)
ok(jx["options"]["short_style"] == "my_rescue" and jx["options"]["style_name"] == "My style · My rescue",
   "a Shorts Studio request (3D / commentary) gets options.short_style: `app.shorts_req show` prints the SAVED STYLE block")
ok(((AP.run_get(rs_["id"]) or {}).get("style_copy") or {}).get("id") == "my_rescue"
   and (json.load(open(os.path.join(pj_, "style.json"))) or {}).get("id") == "my_rescue",
   "the run and its project carry their own copy of the recipe (a delete mid-run never breaks them)")
AP.dismiss(rs_["id"])
# the saved style is deleted in Shorts Studio: Autopilot pauses BEFORE a run starts (no idea used up), the page says why
shutil.rmtree(sd_)
for x in AP.runs():
    if x.get("day") == AP._today():
        x["day"] = "2000-01-01"; AP.run_put(x)
n_runs = len(AP.runs())
line = AP.tick(in_server=True); AP.tick(in_server=True); AP.tick(in_server=True)
s_ = AP.state()
ok(len(AP.runs()) == n_runs and not AP.active_run(), f"a deleted saved style starts NO run (no failed runs, no ideas burned) ({line[-70:]})")
ok("'My rescue' is not on this PC any more" in (s_.get("paused_reason") or "") and "Change settings" in s_["paused_reason"]
   and AP.view()["state"].get("paused_reason") == s_["paused_reason"], "paused_reason names the style and what to do; the page shows it")
st, _ = AP.setup("https://youtube.com/@megastories", None, "clone:me", 1, "page", kind="shorts", short_format="story")
ok(not AP.state().get("paused_reason") and not AP.state().get("paused_style"), "picking another Shorts format lifts the pause")
# ------------------------------------------------------------------ 9. the page's job runner on a Mac / Linux too
print("job runner")
jr = {"id": "test-runner", "slug": "test-runner", "status": "running", "stage": "render", "options": {"sound_pass": True}, "stages": {}}
jobs.save(jr); jobs.RT[jr["id"]] = {}
code = jobs.run_proc(jr, [sys.executable, "-c", "import os; print('nosfx', os.environ.get('YTA_NO_AUTO_SFX'))"], interval=0.1)
ok(code == 0 and "nosfx 1" in " ".join(jobs.tail(jr)), "a page job's process starts on this system (Windows-only flags only on Windows) and renders without auto SFX")
if os.name != "nt":
    jr["cancel"] = True
    t0 = time.time()
    try:
        jobs.run_proc(jr, [sys.executable, "-c", "import subprocess, sys, time; subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)']); time.sleep(60)"], interval=0.1)
        ok(False, "a cancelled page job raises Cancelled")
    except jobs.Cancelled:
        ok(time.time() - t0 < 10, "cancel stops a page job on a Mac / Linux (its process group, child included) instead of calling taskkill")
shutil.rmtree(os.path.join(PROJ, "test-runner"), ignore_errors=True)
# ---------------------------------------------------------------- topic filter: feed drift is dropped, other-niche feeds untouched
print("topic filter")
TW = {"castle": 8, "medieval": 12, "fortress": 5, "drawbridge": 3, "cross": 6, "tower": 2, "engine": 2}
ok(not AP.on_topic("Amazing Handmade Passenger and Sleeper Buses Built by Skilled Workers", TW), "an off-niche video (buses next to castles) is not on topic")
ok(not AP.on_topic("MERCEDES JUST DROPPED A BOMBSHELL: NEW ENGINE", TW) and AP.touches_topic("MERCEDES NEW ENGINE", TW),
   "one weak shared word (engine) is skipped as an idea but never hidden from the feed")
ok(AP.on_topic("The Sandcastles That Outlasted a Hurricane", TW), "a core word inside a longer one counts (sandcastles = castle)")
ok(AP.on_topic("Why Most Owners Regret Their Drawbridge", TW), "a core subject (3+ of the channel's titles) is on topic")
ok(AP.on_topic("anything at all", {}), "too few uploads to know the channel's subjects: no filter")
# ---------------------------------------------------------------- faceless check: a host's video never becomes an idea
print("faceless check")
ok(AP.script_kind("this is my cheap house which i bought as a non runner or so we thought we fixed it " * 20)[0] == "host",
   "a creator's own life on camera (my house, which I bought) reads as a host (commentary on camera = facecam: "
   "tools/autopilot_facecam_selftest.py)")
ok(AP.script_kind("in december 2013 a steel bridge was opened at a river crossing in china and its builder drove north " * 20)[0] == "faceless",
   "a narrated script reads as faceless")
ok(AP.video_kind({"id": "zz1", "title": "I BOUGHT A NON RUNNING LUXURY CASTLE"}, {}) == "host", "a first-person title (I bought) is a host without a read")
HOSTED.add("hostvid1")
AP.check_scripts([{"id": "hostvid1", "title": "The castle nobody wanted", "cid": "UChost"}, {"id": "narr1", "title": "The train that crossed", "cid": "UCdoc"}])
fd = AP.faceless_data()
ok(fd.get("hostvid1", {}).get("kind") == "host" and fd.get("narr1", {}).get("kind") == "faceless",
   "check_scripts reads each transcript once and stores host / faceless")
# ---------------------------------------------------------------- own voice-over, the bell, hourly tracking on a proxy
print("own voice-over + bell")
ok(AP.voice_ok("own") and not AP.voice_ok("clone:nobody"), "\"own\" (the member uploads the voice-over) is a valid Autopilot voice")
try:
    AP.setup("https://youtube.com/@megastories", None, "own", 1, "page", kind="shorts")
    ok(False, "own voice-over refused for Shorts")
except SystemExit as e:
    ok("long-form" in str(e), "own voice-over is long-form only (Shorts are spoken by the Shorts engine)")
sid = "own_sid_1"
NL = chr(10)
os.makedirs(SC.D("scripts", sid), exist_ok=True)
open(SC.D("scripts", sid, "script.md"), "w", encoding="utf-8").write("# A title" + NL * 2 + "## SCRIPT" + NL + "The ship left the harbour at dawn." + NL * 2 + "## BEATS" + NL + "- x" + NL)
SC._w(SC.D("scripts", sid, "meta.json"), {})
rr = AP.run_put({"id": "ownrun1", "stage": "voice", "sid": sid, "voice": "own", "style": "documentary", "render": "page", "kind": "long",
                 "kit": {"title": "A title"}, "idea": {"subject": "x"}, "created": time.time(), "log": []})
ok(AP.run_script("ownrun1")[1].startswith("The ship left"), "the card's script download is the narration")
short_wav = os.path.join(TMP, "short.wav"); long_wav = os.path.join(TMP, "long.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=220:d=5", short_wav], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=220:d=25", long_wav], check=True)
try:
    AP.add_voice("ownrun1", short_wav); ok(False, "a 5 s upload is refused")
except SystemExit as e:
    ok("20 seconds" in str(e), "a voice-over under 20 s is refused in plain words")
r2 = AP.add_voice("ownrun1", long_wav)
m2 = SC._j(SC.D("scripts", sid, "meta.json"), {})
ok(r2["stage"] == "render" and os.path.exists(SC.D("scripts", sid, "voice.mp3")) and m2.get("voice_pick") == "own",
   "the member's upload becomes the run's voice.mp3 and the run goes on to render")
# the voice step's two rules, shared with aplink `look` (the 22:58 review, lows 1-2): a recording uploaded on the Script Reaper PAGE is
# made (never spoken over); a voice-over whose progress moved in the last scripter.VOICE_FRESH_S is being spoken (never a 2nd one)
SPOKE, VR = [], []
keep_vh = (SC.voice, AP.heavy_jobs)


def vrun(rid, sid_, voice_, meta_, rec=None, age=None):
    os.makedirs(SC.D("scripts", sid_), exist_ok=True)
    open(SC.D("scripts", sid_, "script.md"), "w", encoding="utf-8").write("# A title" + NL * 2 + "## SCRIPT" + NL + "The ship left." + NL)
    SC._w(SC.D("scripts", sid_, "meta.json"), meta_)
    if rec is not None:
        open(SC.D("scripts", sid_, "voice.mp3"), "wb").write(rec)
    if age:
        os.utime(SC.D("scripts", sid_, "meta.json"), (time.time() - age, time.time() - age))
    VR.append(rid)
    return AP.run_put({"id": rid, "stage": "voice", "sid": sid_, "voice": voice_, "style": "documentary", "render": "page", "kind": "long",
                       "kit": {"title": "A title"}, "idea": {"subject": "x"}, "created": time.time(), "log": [], "voice_tries": 1})


def vstep(r):                                          # one voice step in the studio (in_server: it may start a voice-over)
    r = AP._step(r, auto=False, in_server=True)
    t_ = AP._THREADS.get(r["id"])
    if t_:
        t_.join(10)
    return AP.run_get(r["id"])


SC.voice = lambda sid_, v=None: (SPOKE.append((sid_, v)), fake_voice(sid_, v))[1]
AP.heavy_jobs = lambda: 0
try:
    rec_ = b"MEMBER-RECORDING"
    ra_ = vstep(vrun("vr_own", "vr_own_s", "own", {"voice": "uploaded"}, rec_))
    rb_ = vstep(vrun("vr_clone", "vr_clone_s", "clone:me", {"voice": "uploaded", "voice_label": "AI voice: Me"}, rec_))
    ok(ra_["stage"] == "render" and rb_["stage"] == "render" and not SPOKE
       and all(open(SC.D("scripts", s_, "voice.mp3"), "rb").read() == rec_ for s_ in ("vr_own_s", "vr_clone_s"))
       and any("uploaded on the Script Reaper page" in m_ for _, m_ in ra_["log"]),
       "a recording uploaded on the Script Reaper page (meta voice 'uploaded', voice_pick unchanged): the voice step counts it made - "
       f"an own-voice run no longer waits for an upload on its card, a cloned-voice run never speaks over it ({ra_.get('detail')})")
    rc_ = vstep(vrun("vr_slow", "vr_slow_s", "clone:me", {"voice_status": "40% speaking"}, age=300))
    ok(rc_["stage"] == "voice" and rc_.get("voice_tries") == 1 and not SPOKE and "40% speaking" in (rc_.get("detail") or ""),
       f"a voice-over whose progress moved 5 min ago (another process speaks it): the step waits - one rule with `look` "
       f"(scripter.VOICE_FRESH_S = {SC.VOICE_FRESH_S} s; the step's own 120 s started the voice again) ({rc_.get('detail')})")
    rd_ = vstep(vrun("vr_dead", "vr_dead_s", "clone:me", {"voice_status": "40% speaking"}, age=SC.VOICE_FRESH_S + 60))
    ok(SPOKE == [("vr_dead_s", "clone:me")] and rd_.get("voice_tries") == 2,
       f"...and one whose progress stopped longer ago than that died: the studio speaks it again ({SPOKE})")
finally:
    SC.voice, AP.heavy_jobs = keep_vh
    for rid_ in VR:
        try:
            os.remove(os.path.join(AP.RUNS, rid_ + ".json"))
        except OSError:
            pass
LANES[:] = []
ok(AP.track_every() == AP.TRACK_EVERY, "no proxy: the channel is read every 6 h (the home IP stays safe)")
LANES[:] = [{"n": 1, "proxy": "http://p:1", "label": "p"}]
ok(AP.track_every() == AP.TRACK_FAST, "with a download proxy: the channel is read every hour")
LANES[:] = []
al = AP.alerts()
ok(isinstance(al.get("items"), list) and "unseen" in al, "the bell's alerts answer with items + an unseen count")
AP.alerts_seen()
ok(AP.alerts()["unseen"] == 0, "opening the bell marks every alert read")
# ---------------------------------------------------------------- "Make this video" + 20-min views on a proxy
print("make this video")
LANES[:] = [{"n": 1, "proxy": "http://p:1", "label": "p"}]
busy = AP.active_run() or AP.heavy_jobs()
ok(AP.track_every() == (AP.TRACK_FAST if busy else AP.TRACK_IDLE), "on a proxy: views every 20 min while nothing is made, hourly while a video is")
LANES[:] = []
st0 = AP.state()
saved = {k: st0.get(k) for k in ("style", "voice", "kind")}
s1 = AP.state(); s1.update(style=None, kind="long"); AP._save_state(s1)
try:
    AP.make_idea("whatever"); ok(False, "no style: refused")
except SystemExit as e:
    ok("style" in str(e), "Make this video without a style / voice says what to set up")
s1 = AP.state(); s1.update(style="documentary", voice="own", kind="long"); AP._save_state(s1)
idl = AP.ideas(20)
if idl:
    q = AP.make_idea(idl[0]["key"])
    ok(q[-1] == idl[0]["key"], "the picked idea is queued")
    ok(AP.unqueue(idl[0]["key"]) == [] or idl[0]["key"] not in AP.state().get("queue", []), "Cancel takes it out of the queue")
else:
    ok(True, "no ideas left in this fake channel - queue tested by refusal only")
try:
    AP.make_idea("not-an-idea-key"); ok(False, "unknown idea refused")
except SystemExit as e:
    ok("not in the list" in str(e), "an idea that is gone is refused in plain words")
s1 = AP.state(); s1.update(saved); AP._save_state(s1)
# ---------------------------------------------------------------- two channels, the pause while clips are sourced, the status dot
print("two channels + the sourcing pause + the dot")
import contextlib                                                                          # noqa: E402
from studio import aptrack as APT2                                                         # noqa: E402
AP.set_on(False)                                       # the tracker only from here (no video making in these ticks)
APT2._wpause({})
ok(APT2.sourcing(fresh=True) == [], "nothing is being sourced in the test world (no stray signal)")
CID2 = "UC" + "c" * 22
TWO = [("two00000001", "The Fastest Car Engine Ever Built", 90000), ("two00000002", "Why Car Engines Fail", 3000),
       ("two00000003", "The Supercar That Broke Every Car Record", 5000), ("two00000004", "Car Factory Secrets", 7000),
       ("two00000005", "The Electric Car Battery Problem", 9000), ("two00000006", "Car Engine Swaps Gone Wrong", 4000)]
CH2 = {"videos": [dict(id=i, title=t, dur=600, ts=time.time() - (k + 5) * 86400, views=v) for k, (i, t, v) in enumerate(TWO)]}
CALLS2, BLOCK2 = [], [None]                             # (kind, cid, tab, proxy the call went through)


def ch2_dict():
    return {"id": CID2, "name": "Second Stories", "subs": 3000, "handle": "@secondstories", "fetched": time.time(),
            "videos": [dict(v) for v in CH2["videos"]], "shorts": [], "related": []}


def fake_channel2(ref=None, fresh=False, deep=False, cb=None):
    two = "second" in str(ref) or ref == CID2
    CALLS2.append(("channel", CID2 if two else CID, "", NP.proxy()))
    return ch2_dict() if two else fake_channel(ref)


def fake_light2(cid, tab="videos", fresh=False, cb=None):
    CALLS2.append(("light", cid, tab, NP.proxy()))
    if BLOCK2[0]:
        raise NF._blocked(BLOCK2[0])
    if cid != CID2:
        return fake_light(cid, tab, fresh, cb)
    return None if tab == "shorts" else dict(ch2_dict(), shorts=[])


def fake_info2(vid, fresh=False, cb=None):
    CALLS2.append(("info", CID2 if vid.startswith("two") else CID, "", NP.proxy()))
    return {"id": vid, "ts": next((v["ts"] for v in CH["videos"] + CH2["videos"] if v["id"] == vid), None)}


NF.fetch_channel, NF.light_channel, NF.video_info = fake_channel2, fake_light2, fake_info2
NF.resolve = lambda ref, cb=None: CID2 if "second" in str(ref) else CID
L1 = {"id": "lane1", "n": 1, "proxy": "http://u:p@10.0.0.1:8000", "label": "u:***@10.0.0.1:8000", "cookies": "", "locked": True, "source": "env", "mark": ""}
L2 = dict(L1, id="lane2", n=2, proxy="http://u:p@10.0.0.2:8000", label="u:***@10.0.0.2:8000")
P2 = os.path.join(AP.D, "channels", CID2, "track.json")
reads = lambda cid: sum(1 for k, c_, tab, _ in CALLS2 if k == "light" and c_ == cid and tab == "videos")
via = lambda cid: {px for k, c_, tab, px in CALLS2 if c_ == cid}


def all_due():                                          # both channels overdue, no read in the last minutes
    s = AP.state(); s["last_track"] = 0; AP._save_state(s)
    for p in (AP.TRACK, P2):
        if os.path.exists(p):
            t_ = json.load(open(p, encoding="utf-8")); t_["last_track"] = 0; t_.pop("err_at", None); AP._w(p, t_)
    p_ = APT2.pause_info(); p_.pop("last_read", None); p_.pop("last_try", None); APT2._wpause(p_)
    APT2._SC["t"] = 0


def spaced():                                           # SPACING since the last channel read
    p_ = APT2.pause_info(); p_["last_read"] = p_["last_try"] = time.time() - APT2.SPACING - 1; APT2._wpause(p_)


# 1. an old single-channel state.json migrates silently
tr_before = open(AP.TRACK, encoding="utf-8").read()
ch1 = AP.channels()
ok("channels" not in AP.state() and len(ch1) == 1 and ch1[0]["cid"] == CID and ch1[0]["dir"] == "" and AP._cdir() == AP.D,
   "an old single-channel state.json reads as one channel: same cid, its files where they always were (nothing written on read)")
ok(open(AP.TRACK, encoding="utf-8").read() == tr_before and APT2.status()["channels"][0]["autopilot"], "the migration moves no file")
# 2. no proxy: refused in plain words, before any YouTube call
LANES[:] = []
CALLS2.clear()
try:
    APT2.add_channel("https://youtube.com/@secondstories"); ok(False, "2nd channel without a proxy")
except SystemExit as e:
    ok("needs a download proxy" in str(e) and "home internet isn't read twice as often" in str(e) and "at the top of HOME" in str(e),
       "a 2nd channel without a download proxy is refused with the reason (home internet read twice as often, add one at the top of HOME)")
ok(not CALLS2, "... before any YouTube call")
_pp2, _pt2 = APT2.proxy_pool, APT2.proxy_trouble          # (2026-11-17 verify: a saved proxy that does not work said "at the bottom")
APT2.proxy_pool, APT2.proxy_trouble = (lambda: []), (lambda: "it does not answer")
try:
    APT2.add_channel("https://youtube.com/@secondstories"); ok(False, "2nd channel while the saved proxy does not work")
except SystemExit as e:
    ok("not working right now (it does not answer)" in str(e) and "under Download proxies on the studio page (at the top of HOME)" in str(e)
       and "bottom" not in str(e), f"a 2nd channel while the saved proxy does not work: refused with why, fix it under Download proxies "
                                   f"at the top of HOME - never 'at the bottom of the studio page' ({e})")
finally:
    APT2.proxy_pool, APT2.proxy_trouble = _pp2, _pt2
ok(not CALLS2, "... before any YouTube call (the proxy that does not work too)")
res = c.post("/api/autopilot/channels", json={"link": "https://youtube.com/@secondstories"})
v_ = c.get("/api/autopilot").get_json()
ok(res.status_code == 400 and "download proxy" in res.get_json()["error"] and v_["can_add"] and v_["proxy_count"] == 0
   and "needs a download proxy" in v_["need_proxy_2nd"], "POST /api/autopilot/channels without a proxy -> 400; the page gets the explanation to show")
# 3. with two proxies: added, read on lane 2, its own files
LANES[:] = [L1, L2]
CALLS2.clear()
rec2 = APT2.add_channel("https://youtube.com/@secondstories")
ok(rec2["cid"] == CID2 and rec2["dir"] == f"channels/{CID2}" and len(AP.channels()) == 2 and AP.channels()[0]["cid"] == CID,
   "with a proxy the 2nd channel is added (the Autopilot channel stays first)")
ok(os.path.isfile(P2) and len(json.load(open(P2, encoding="utf-8"))["videos"]) == 6, "its uploads are in channels/<cid>/track.json")
ok(open(AP.TRACK, encoding="utf-8").read() == tr_before, "channel 1's tracker file is untouched")
ok(via(CID2) == {L2["proxy"]}, "the 2nd channel is read through proxy lane 2 ('another proxy line'), never the home internet")
ok(not os.path.exists(os.path.join(NP.LANE_DIR, "lane2.lock")), "its lane is given back after the read")
st2 = APT2.status()
ok(st2["channels"][1]["state"] == "ok" and st2["channels"][1]["color"] == "green" and "Last read 0 min ago" in st2["channels"][1]["tip"],
   "just added = just read: GREEN 'Tracking', 'last read 0 min ago' (the add's read counts)")
CALLS2.clear(); spaced(); APT2.track_step(APT2.Budget())
ok(reads(CID2) == 0, "... and the next loop step does not read it again (its normal gap first, the spacing between channels kept)")
p_ = APT2.pause_info(); p_.pop("last_read", None); p_.pop("last_try", None); APT2._wpause(p_)
t2_ = json.load(open(P2, encoding="utf-8")); lt2 = t2_.pop("last_track"); AP._w(P2, t2_)
ok(APT2.status()["channels"][1]["state"] == "never" and APT2.status()["channels"][1]["color"] == "grey", "a channel not read yet is GREY 'Not read yet'")
t2_["last_track"] = lt2; AP._w(P2, t2_)
for bad, what in [("https://youtube.com/@secondstories", "the same channel"), ("https://youtube.com/@third", "a third channel")]:
    try:
        APT2.add_channel(bad); ok(False, what)
    except SystemExit as e:
        ok("already" in str(e), f"{what} is refused ({str(e)[:50]})")
# 4. each channel has its own report, notes, Studio numbers
with AP.on_channel(CID2):
    AP.set_member_notes("My viewers love fast cars.")
    rep2 = AP.report()
    AP.learn(rep2, [])
    r2 = AP.import_studio(HDR + "\n" + "\n".join(f'{i},"{t}","Sep 14, 2026",600,{v},{v * 0.07:.4f},12,{v * 20},5.0,0:04:00,40.0' for i, t, v in TWO), "two.csv")
    ok({x["id"] for x in rep2["rows"]} == {i for i, _, _ in TWO} and AP.state()["mode"] == "tracker" and AP.state()["channel"]["cid"] == CID2,
       "inside on_channel(): report() = the 2nd channel's uploads only, state() = its tracker view")
    ok("fast cars" in AP._member_notes() and r2["matched"] == 6, "its own notes + its own YouTube Studio export")
ok("fast cars" not in AP._member_notes() and "real numbers" in AP._member_notes(), "'Your notes' stay separate per channel")
ok(not any(x["id"].startswith("two") for x in AP.report()["rows"]) and not any(k.startswith("two") for k in AP.studio_data().get("videos", {})),
   "the Autopilot channel never sees the 2nd channel's uploads or numbers")
ok(all(os.path.isfile(os.path.join(AP.D, "channels", CID2, f)) for f in ("notes.md", "notes.json", "studio.json")), "its files live in channels/<cid>/")
vv2 = c.get(f"/api/autopilot?ch={CID2}").get_json()
ok(vv2["state"]["channel"]["cid"] == CID2 and vv2["mode"] == "tracker" and vv2["selected"] == CID2 and len(vv2["channels"]) == 2
   and {x["id"] for x in vv2["report"]} == {i for i, _, _ in TWO} and "fast cars" in vv2["member_notes"], "GET /api/autopilot?ch=<cid>: that channel's dashboard")
res = c.post(f"/api/autopilot/idea/win00000004/make?ch={CID2}")
ok(res.status_code == 400 and "Make videos for this channel instead" in res.get_json()["error"], "Make this video on the tracked-only channel says how to switch")
# 5 + 6. both due: ONE channel a tick, >= SPACING apart, the 2nd always on its lane
all_due(); CALLS2.clear()
AP.tick(in_server=True)
first = {c_ for k, c_, tab, _ in CALLS2 if k == "light"}
ok(len(first) == 1, f"both channels due: one tick reads ONE channel ({first})")
CALLS2.clear(); AP.tick(in_server=True)
ok(not CALLS2, "the next tick right after reads nothing (>= 5 min between two channel reads)")
spaced(); AP.tick(in_server=True)
second = {c_ for k, c_, tab, _ in CALLS2 if k == "light"}
ok(second and second != first and first | second == {CID, CID2} and via(CID2) <= {L2["proxy"]}, "... then the other channel, on its lane")
s_ = APT2.status()
ok(s_["dot"] == "green" and all(x["state"] == "ok" and x["word"] == "Tracking" for x in s_["channels"]) and "lane 2" in s_["channels"][1]["tip"],
   "both read: GREEN 'Tracking', the tip says when and through which lane")
# 7. sourcing signals: orange, no read, a forced read refused - then resume with one read per channel
JOBS_D = os.path.join(PROJ, "src-job"); os.makedirs(JOBS_D, exist_ok=True)
US_D = os.path.join(_US.DIR, "reapme"); os.makedirs(US_D, exist_ok=True)
dead = subprocess.Popen([sys.executable, "-c", "pass"]); dead.wait()


def lockfile(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(obj if isinstance(obj, str) else json.dumps(obj))


SIGNALS = [
    ("a footage fetch (.fetch.lock)", os.path.join(PROJ, "src-fetch", ".fetch.lock"), {"pid": os.getpid(), "what": "footage fetch (studio.fetch)", "started": time.time()}),
    ("a podcast link download (.download.lock)", os.path.join(PROJ, "src-dl", ".download.lock"), str(os.getpid())),
    ("a page request at its footage step (job.json)", os.path.join(JOBS_D, "job.json"), {"id": "sj", "slug": "src-job", "title": "My video", "status": "running",
                                                                                          "stage": "fetch", "stages": {"fetch": {"status": "running"}}}),
    ("a console shorts source (progress.json footage 40 %)", os.path.join(PROJ, "src-prog", "progress.json"), {"current": "footage", "steps": {"footage": {"pct": 40}}}),
    ("a proxy lane held by 'rushes download (x)'", os.path.join(NP.LANE_DIR, "lane1.lock"), {"pid": os.getpid(), "pstart": NP._me(), "what": "rushes download (x)",
                                                                                            "since": time.time(), "lane": "l1", "token": "t"}),
    ("a Video Reaper reference download", os.path.join(US_D, ".download.lock"), str(os.getpid())),
    ("a Video Reaper channel fetch", os.path.join(US_D, ".fetch.lock"), {"pid": os.getpid(), "what": "python -m studio.reapchannel fetch reapme", "started": time.time()}),
    ("the YouTube lock held by a download (studio.shorts reverse)", YTL.LOCK + ".json", {"pid": os.getpid(), "argv": "studio.shorts reverse x", "since": time.time()}),
]
open(YTL.LOCK, "w").write(str(os.getpid()))
for what, p, obj in SIGNALS:
    lockfile(p, obj)
    all_due(); spaced(); CALLS2.clear()
    s_ = APT2.status()
    ok(s_["dot"] == "orange" and all(x["state"] == "paused" and x["word"] == "Paused" for x in s_["channels"]) and s_["sourcing"]
       and "resumes by itself" in s_["channels"][0]["tip"], f"{what}: ORANGE 'Paused', the tip says what runs and that it resumes by itself")
    line = AP.tick(in_server=True)
    ok(not CALLS2 and "paused" in line, f"{what}: the tick reads nothing ({line[:70]})")
    try:
        AP.track(force=True); ok(False, "forced read while sourcing")
    except APT2.TrackPaused as e:
        ok("Paused while" in str(e) and not CALLS2, f"{what}: even a forced read is refused in plain words")
    os.remove(p)
    APT2._SC["t"] = 0
os.remove(YTL.LOCK)
res = c.post("/api/autopilot/track")
ok(res.status_code == 200 and res.get_json()["started"] is False and "just finished" in res.get_json()["why"],
   "Check views now right after: refused, 'it just finished' + when it resumes (COOLDOWN)")
# what is NOT sourcing: a crashed job (old files), a lookup on a lane, a dead lock, the studio server holding the YouTube lock, Reaper analyze
old_t = time.time() - 2 * 3600
lockfile(os.path.join(JOBS_D, "job.json"), {"status": "running", "stage": "fetch", "stages": {}}); os.utime(os.path.join(JOBS_D, "job.json"), (old_t, old_t))
lockfile(os.path.join(PROJ, "src-prog", "progress.json"), {"current": "footage", "steps": {"footage": {"pct": 40}}})
os.utime(os.path.join(PROJ, "src-prog", "progress.json"), (old_t, old_t))
lockfile(os.path.join(NP.LANE_DIR, "lane1.lock"), {"pid": os.getpid(), "pstart": NP._me(), "what": "Script Reaper sources", "since": time.time(), "token": "t"})
lockfile(os.path.join(PROJ, "src-fetch", ".fetch.lock"), {"pid": dead.pid, "what": "footage fetch", "started": time.time()})
lockfile(os.path.join(US_D, ".fetch.lock"), {"pid": os.getpid(), "what": "python -m studio.reapchannel analyze reapme", "started": time.time()})
open(YTL.LOCK, "w").write(str(os.getpid())); lockfile(YTL.LOCK + ".json", {"pid": os.getpid(), "argv": "app.server --port 8765", "since": time.time()})
ok(APT2.sourcing(fresh=True) == [], "never a pause for: a crashed console job (files 2 h old), a lookup on a lane, a dead lock, the studio itself on the YouTube lock, Reaper analyze")
for p in (os.path.join(NP.LANE_DIR, "lane1.lock"), YTL.LOCK, YTL.LOCK + ".json"):
    os.remove(p)
APT2._SC["t"] = 0
s_ = APT2.status()
ok(s_["dot"] == "orange" and s_["resume_after"] and "just finished" in s_["channels"][0]["tip"], "signals gone: still orange for COOLDOWN, the tip says until when")
APT2.COOLDOWN = 0
all_due(); CALLS2.clear()
AP.tick(in_server=True)
ok(sum(reads(x) for x in (CID, CID2)) == 1 and APT2.Budget().resuming, "resumed by itself: ONE channel read on the first tick after the pause")
AP.tick(in_server=True)
ok(sum(reads(x) for x in (CID, CID2)) == 1, "... nothing on the next tick (no catch-up burst)")
spaced(); AP.tick(in_server=True); spaced(); AP.tick(in_server=True)
ok(reads(CID) == 1 and reads(CID2) == 1, "... then the other one: exactly one read per channel, then each waits for its own gap")
ok(APT2.status()["dot"] == "green", "back to GREEN")
# 8. a YouTube block: red with when it retries; Check views now refused while red
# (a home cookies.txt rides through both lanes - neither has a login of its own - so they rest together and no lane is left: the
# PC-wide block. Set here, not read from this PC: with no cookies.txt each lane reads anonymously and rests alone - GitHub
# issue #14, tools/lane_block_selftest.py section 4 - and this check would depend on the PC it runs on)
AP_HOME = os.path.join(TMP, "ap_section8_cookies.txt")
open(AP_HOME, "w", encoding="utf-8").write("# Netscape HTTP Cookie File\n.youtube.com\tTRUE\t/\tTRUE\t0\tLOGIN_INFO\tfakeAPhome\n")
_home0, NP.home_cookies = NP.home_cookies, (lambda: [AP_HOME])
all_due(); spaced(); BLOCK2[0] = "HTTP 429 (too many requests)"; NF._check_block = REAL_CHECK_BLOCK
line = AP.tick(in_server=True)
s_ = APT2.status()
blk = [x for x in s_["channels"] if x["state"] == "blocked"]
ok(s_["dot"] == "red" and len(blk) == 2 and all(x["word"] == "Blocked" and x["retry_at"] and x["retry_at"] > time.time() + 3000 for x in blk)
   and "tries again at" in blk[0]["tip"] and "this PC" in blk[0]["tip"], f"a blocked read: RED 'Blocked', the tip says it retries by itself ({line[:60]})")
res = c.post("/api/autopilot/track")
ok(res.get_json()["started"] is False and "blocking" in res.get_json()["why"], "Check views now while blocked: refused in plain words")
CALLS2.clear(); spaced(); AP.tick(in_server=True); spaced(); AP.tick(in_server=True)
ok(not CALLS2, "while the block lasts no channel is tried again (not every loop step: the tip's retry time holds)")
BLOCK2[0] = None; os.remove(NF.BLOCK_FILE); NF._check_block = lambda: None
NP.home_cookies = _home0
for p_ in (AP.TRACK, P2):                               # an hour later: each channel's block is over
    t_ = json.load(open(p_, encoding="utf-8")); t_["block"]["until"] = time.time() - 1; AP._w(p_, t_)
all_due(); AP.tick(in_server=True); spaced(); AP.tick(in_server=True)
ok(APT2.status()["dot"] == "green", "the block over: the next reads clear it -> GREEN")
# a failed read that is not a block: red 'Problem'
def fake_fail(cid, tab="videos", fresh=False, cb=None):
    CALLS2.append(("light", cid, tab, NP.proxy()))
    return None
NF.light_channel = fake_fail; all_due(); spaced(); AP.tick(in_server=True)
bad_ = [x for x in APT2.status()["channels"] if x["state"] == "error"]
ok(len(bad_) == 1 and bad_[0]["word"] == "Problem" and bad_[0]["color"] == "red" and "tries again" in bad_[0]["tip"]
   and bad_[0]["retry_at"] > time.time() + 60, "a failed read (not a block): RED 'Problem' with the reason and when it tries again")
CALLS2.clear(); spaced(); AP.tick(in_server=True); spaced(); AP.tick(in_server=True)
ok(reads(bad_[0]["cid"]) == 0, "a failed read waits one normal gap before the next try (never a retry every loop step)")
NF.light_channel = fake_light2; all_due(); AP.tick(in_server=True); spaced(); AP.tick(in_server=True)
# 9. the status API: no YouTube call, the dot states
CALLS2.clear(); g0 = len(GETS)
s_ = c.get("/api/autopilot/status").get_json()
ok(not CALLS2 and len(GETS) == g0 and s_["dot"] == "green" and s_["show"] and len(s_["channels"]) == 2, "GET /api/autopilot/status makes no YouTube call")
c.post(f"/api/autopilot/channels/{CID2}/tracking", json={"on": False})
s_ = APT2.status()
ok(s_["channels"][1]["state"] == "off" and s_["channels"][1]["color"] == "grey" and s_["dot"] == "green", "tracking off on the 2nd: GREY 'Off' (the header shows the worst of the ON ones)")
AP.set_tracking(False)
ok(APT2.status()["show"] is False and APT2.status()["word"] == "Off", "tracking off everywhere: the header dot hides")
AP.set_tracking(True); c.post(f"/api/autopilot/channels/{CID2}/tracking", json={"on": True})
# two channels on ONE proxy: each read half as often
LANES[:] = [L1]
busy = AP.active_run() or AP.heavy_jobs()
ok(AP.track_every() == (AP.TRACK_FAST if busy else AP.TRACK_IDLE) * 2, "two channels on one proxy: each is read half as often (the proxy never more than before)")
# 12. proxies removed: the 2nd channel is grey 'Needs proxy' and never read
LANES[:] = []
all_due(); CALLS2.clear(); AP.tick(in_server=True); spaced(); AP.tick(in_server=True)
s_ = APT2.status()
ok(not via(CID2) and s_["channels"][1]["state"] == "needs_proxy" and s_["channels"][1]["word"] == "Needs proxy", "no proxy any more: the 2nd channel is GREY 'Needs proxy' and never read")
LANES[:] = [L1, L2]
# 13. feed cleaning in the 2nd channel's context never hides what fits channel 1
NFD._w(NFD.FEEDS, NFD.sections() + [{"id": "sec2", "name": "Cars", "cid": "UC" + "d" * 22, "channels": [], "words": [], "kind": "both", "refreshed": time.time()}])
CARS = [("car0000001", "The Car That Ran on Air", "UC" + "d" * 22), ("car0000002", "Why This Car Engine Explodes", "UC" + "d" * 22),
        ("car0000003", "The Fastest Car Nobody Bought", "UC" + "d" * 22), ("car0000004", "Car Brands That Vanished", "UC" + "d" * 22),
        ("car0000005", "The Car Engine Built From Scrap", "UC" + "d" * 22), ("shipgiant01", "Container Ship Giants at Sea", "UC" + "d" * 22),
        ("cutecat0001", "Cute Cat Compilation", "UC" + "d" * 22), ("mine0000001", "My Own Car Video", CID2)]
NFD._w(os.path.join(NFD.D, "feed_sec2.json"), {"items": [dict(id=i, title=t, xn=5.0, vph=500, secs=600, cid=c_, channel="Car rival", prox="close",
                                                             score=5, age_days=1, short=False) for i, t, c_ in CARS]})
with AP.on_channel(CID2):
    w2 = AP.niche_winners(CID2)
ids2 = [x["id"] for x in NFD.feed("sec2")["items"]]
ok("shipgiant01" in ids2 and "cutecat0001" not in ids2, "the 2nd channel's feed cleaning hides only what fits NEITHER channel (a ship video stays for channel 1)")
ok(not any(x["id"] == "mine0000001" for x in w2) and not any(x["id"] == "mine0000001" for x in AP.niche_winners(CID)), "neither of the member's channels is ever a niche winner")
# 14. the bell: each channel's own outliers, labelled with its name
al = AP.alerts()
yours = {i["channel"] for i in al["items"] if i["kind"] == "yours"}
ok({"Mega Stories", "Second Stories"} <= yours and not any(i["kind"] == "niche" and i["id"] == "mine0000001" for i in al["items"]),
   f"the bell: outliers of BOTH channels, each labelled with its name ({sorted(yours)})")
# CLI
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    AP.main(["channels"])
ok("Mega Stories" in buf.getvalue() and "Second Stories" in buf.getvalue() and "[TRACKING]" in buf.getvalue(), "`channels` prints each channel with its state in words")
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    AP.main(["report", "--channel", "@secondstories", "--n", "3"])
AP._CTX.cid = None
ok("Car" in buf.getvalue() and "Rise and Fall" not in buf.getvalue(), "`report --channel @handle` = that channel's uploads")
# 11. switching the Autopilot channel: never during a video in the making; format / angle / queue kept per channel
s_ = AP.state(); s_.update(catalog="builtin:fact", angle={"name": "rise and fall", "status": "working", "tried": {}}, queue=["win00000004"]); AP._save_state(s_)
AP.run_put({"id": "test-making", "stage": "script", "idea": {"subject": "x"}, "created": time.time(), "day": "2000-01-01"})
ok(AP.run_get("test-making")["cid"] == CID, "a new run remembers the channel it is made for")
try:
    APT2.use_channel(CID2); ok(False, "switch during a run")
except SystemExit as e:
    ok("wait until it is ready" in str(e), "switching while a video is being made is refused (wait until it is ready)")
for x in AP.runs():
    if x["stage"] in AP.ACTIVE:
        AP.dismiss(x["id"])
res = c.post(f"/api/autopilot/channels/{CID2}/autopilot")
st_ = AP.state()
ok(res.status_code == 200 and AP.channels()[0]["cid"] == CID2 and st_["channel"]["cid"] == CID2 and not st_.get("catalog") and not st_.get("queue")
   and AP._cdir() == os.path.join(AP.D, "channels", CID2), "switched: the 2nd channel is the Autopilot channel now (its own folder, no format of channel 1)")
with AP.on_channel(CID):
    ok(AP.state()["mode"] == "tracker" and len(AP.report()["rows"]) > 6 and "real numbers" in AP._member_notes(), "channel 1 stays tracked with all its numbers and notes")
st_ = APT2.use_channel(CID)
ok(st_["catalog"] == "builtin:fact" and st_["queue"] == ["win00000004"] and st_["angle"]["name"] == "rise and fall" and AP._cdir() == AP.D,
   "switching back brings channel 1's format, angle and queue back")
AP.setup("https://youtube.com/@secondstories", None, "clone:me", 1, "page", kind="shorts", short_format="story")
ok([x["cid"] for x in AP.channels()] == [CID2, CID] and os.path.isfile(AP.TRACK) and os.path.isfile(P2),
   "Change settings with the 2nd channel's link switches Autopilot to it - channel 1 stays tracked, nothing wiped")
APT2.use_channel(CID); AP.set_on(False)
NEW = "UC" + "e" * 22
st_ = AP.state(); APT2.switch_in(st_, NEW)              # what setup() does with a brand-new channel (not saved here)
ok(st_["channels"][0]["cid"] == NEW and st_["channels"][0]["dir"] == f"channels/{NEW}" and st_["channels"][1]["cid"] == CID2
   and any(x["cid"] == CID and x["dir"] == "" and (x.get("stash") or {}).get("catalog") == "builtin:fact" for x in st_["archived"])
   and "catalog" not in st_ and os.path.isfile(AP.TRACK),
   "a brand-new channel in Change settings: its own folder; the old one archived with its files, format and angle (no file renamed)")
# 10. remove, then add again: the history comes back
n_v = len(json.load(open(P2, encoding="utf-8"))["videos"])
res = c.delete(f"/api/autopilot/channels/{CID2}")
ok(res.status_code == 200 and len(AP.channels()) == 1 and os.path.isfile(P2) and any(x.get("cid") == CID2 for x in AP.state().get("archived", [])),
   "Remove: the 2nd channel is archived, its files stay on this PC")
try:
    APT2.remove_channel(CID); ok(False, "remove the Autopilot channel")
except SystemExit as e:
    ok("Autopilot works for" in str(e), "the Autopilot channel cannot be removed (switch first)")
CH2["videos"].append(dict(id="two00000007", title="Car Paint Secrets", dur=600, ts=time.time() - 3600, views=100))
rec2 = APT2.add_channel("https://youtube.com/@secondstories")
with AP.on_channel(CID2):
    ok(rec2["dir"] == f"channels/{CID2}" and len(AP.track_data()["videos"]) == n_v + 1 and "fast cars" in AP._member_notes(),
       "added again: its history, notes and Studio numbers come back (+ the new upload)")
# ---------------------------------------------------------------- the review fixes (one check or more per finding)
print("tracker review fixes")
LANES[:] = [L1, L2]; APT2.COOLDOWN = 600
NF.light_channel, NF.fetch_channel = fake_light2, fake_channel2


def clear_pause():                                      # no pause, no cooldown, no "last download ended" left by a check
    APT2._wpause({}); APT2._SC["t"] = 0
    try:
        os.remove(os.path.join(YTL.DL_DIR, "last.json"))
    except OSError:
        pass


def snaps(p_):
    return sum(len(v.get("snaps") or []) for v in json.load(open(p_, encoding="utf-8"))["videos"].values())


clear_pause()
# (a) the first channel's folder ("" = library/autopilot itself) comes back: Autopilot on the 2nd -> remove the 1st -> add it again
sn1, notes1 = snaps(AP.TRACK), open(os.path.join(AP.D, "notes.md"), encoding="utf-8").read()
APT2.use_channel(CID2); APT2.remove_channel(CID)
ok(any(x["cid"] == CID and x["dir"] == "" for x in AP.state()["archived"]), "the first channel removed: archived with its folder \"\" (library/autopilot)")
rec1 = APT2.add_channel("https://youtube.com/@megastories")
with AP.on_channel(CID):
    ok(rec1["dir"] == "" and AP._cdir() == AP.D and snaps(AP.TRACK) >= sn1 and "real numbers" in AP._member_notes(),
       "added again: the FIRST channel gets its own history and notes back (library/autopilot itself, never a new empty folder)")
APT2.use_channel(CID)
ok(AP._cdir() == AP.D and AP.channels()[1]["kind"] == "long", "... it is the Autopilot channel again; the 2nd keeps what it posts (long-form)")
# (b) Change settings: the first channel -> a brand-new channel -> the first channel again
NEWC = "UC" + "f" * 22
fc0 = NF.fetch_channel
NF.fetch_channel = lambda ref, fresh=False, deep=False, cb=None: ({"id": NEWC, "name": "New Chan", "subs": 5, "handle": "@newchan",
    "fetched": time.time(), "videos": [], "shorts": [], "related": []} if "newchan" in str(ref) else fc0(ref, fresh, deep, cb))
AP.setup("https://youtube.com/@newchan", None, "clone:me", 1, "page", kind="shorts", short_format="story")
ok(AP.channels()[0]["cid"] == NEWC and AP.channels()[0]["dir"] == f"channels/{NEWC}" and AP._cdir() == os.path.join(AP.D, "channels", NEWC),
   "Change settings with a new channel: its own folder (the first one archived)")
AP.setup("https://youtube.com/@megastories", None, "clone:me", 1, "page", kind="shorts", short_format="story")
ok(AP.channels()[0]["cid"] == CID and AP.channels()[0]["dir"] == "" and AP._cdir() == AP.D and snaps(AP.TRACK) >= sn1
   and open(os.path.join(AP.D, "notes.md"), encoding="utf-8").read().split("## Your notes")[1] == notes1.split("## Your notes")[1],
   "... and back to the first channel: library/autopilot again - its numbers and 'Your notes' are the ones it had")
NF.fetch_channel = fc0; AP.set_on(False)
# (c) Ready to download = the videos made for THIS channel
AP.run_put({"id": "rd-one", "stage": "ready", "idea": {"subject": "one"}, "created": time.time(), "kit": {"title": "One's video"}, "cid": CID})
AP.run_put({"id": "rd-two", "stage": "ready", "idea": {"subject": "two"}, "created": time.time(), "kit": {"title": "Two's video"}, "cid": CID2})
r1_ = {r["id"] for r in c.get("/api/autopilot").get_json()["runs"]}
r2_ = {r["id"] for r in c.get(f"/api/autopilot?ch={CID2}").get_json()["runs"]}
ok("rd-one" in r1_ and "rd-two" not in r1_ and "rd-two" in r2_ and "rd-one" not in r2_,
   "Ready to download lists only the videos made for the channel shown (a switch never moves them to the other one)")
for x in ("rd-one", "rd-two"):
    os.remove(os.path.join(AP.RUNS, x + ".json"))
# (d) the red tip in plain words, never the raw yt-dlp line
AP._w(NF.BLOCK_FILE, {"at": time.time(), "why": "ERROR: [youtube] abc: Sign in to confirm you're not a bot. Use --cookies-from-browser or --cookies"})
t_ = APT2.status()["channels"][0]["tip"]
ok("(a bot check)" in t_ and "ERROR" not in t_ and "cookies-from-browser" not in t_, f"the Blocked tip in plain words ({t_[:60]})")
os.remove(NF.BLOCK_FILE)
# (e) YouTube's cookie-consent page (no blocked.json): red with when it retries - and really not tried again before then


def fake_consent(cid, tab="videos", fresh=False, cb=None):
    CALLS2.append(("light", cid, tab, NP.proxy()))
    raise NF.YtBlocked("YouTube shows its cookie-consent page - export a fresh cookies.txt (see CLAUDE.md); the check stopped there")


NF.light_channel = fake_consent; NF._check_block = REAL_CHECK_BLOCK
all_due(); spaced(); CALLS2.clear(); AP.tick(in_server=True)
cb_ = [x for x in APT2.status()["channels"] if x["state"] == "blocked"]
ok(len(cb_) == 1 and "cookie-consent page" in cb_[0]["tip"] and cb_[0]["retry_at"] > time.time() + 3000 and not os.path.exists(NF.BLOCK_FILE),
   "YouTube's cookie-consent page: RED 'Blocked' in plain words (a fresh cookies.txt), retry in about an hour")
n_ = len(CALLS2)
for _ in range(4):
    spaced(); AP.tick(in_server=True)
ok(not [1 for k, c_, tab, _ in CALLS2[n_:] if c_ == cb_[0]["cid"]], "... and that channel is not tried again every loop step (only after the block's end)")
for p_ in (AP.TRACK, P2):
    t_ = json.load(open(p_, encoding="utf-8")); t_.pop("block", None); AP._w(p_, t_)
NF.light_channel = fake_light2; NF._check_block = lambda: None
# (f) two channels on ONE proxy: a failed read counts for the spacing between two reads on that IP


def fail_one(cid, tab="videos", fresh=False, cb=None):
    if cid != CID:
        return fake_light2(cid, tab, fresh, cb)
    CALLS2.append(("light", cid, tab, NP.proxy()))
    return None


LANES[:] = [L1]; NF.light_channel = fail_one
all_due(); spaced()
t_ = json.load(open(P2, encoding="utf-8")); t_["last_track"] = time.time() - AP.track_every() * 1.2; AP._w(P2, t_)
CALLS2.clear(); AP.tick(in_server=True)
ok(reads(CID) == 1 and reads(CID2) == 0, "two channels on one proxy: the first channel's read fails")
AP.tick(in_server=True)
ok(reads(CID2) == 0, "... the other channel is NOT read at the next step: a failed read counts for the 5 min between two reads on one IP")
spaced(); AP.tick(in_server=True)
ok(reads(CID2) == 1, "... it is read once the spacing has passed")
NF.light_channel = fake_light2; LANES[:] = [L1, L2]; all_due()
t_ = json.load(open(AP.TRACK, encoding="utf-8")); t_.pop("err", None); AP._w(AP.TRACK, t_)
# (g) "Check views now" on the 2nd channel: no proxy / its lane busy -> refused, with the reason (nothing started)
LANES[:] = []; CALLS2.clear()
j_ = c.post(f"/api/autopilot/track?ch={CID2}").get_json()
ok(j_["started"] is False and "download proxy" in j_["why"] and not CALLS2, "Check views now on a 2nd channel with no proxy: refused, says why, nothing read")
LANES[:] = [L1, L2]
LANE2 = os.path.join(NP.LANE_DIR, "lane2.lock")
lockfile(LANE2, {"pid": os.getpid(), "pstart": NP._me(), "what": "Script Reaper sources", "since": time.time(), "lane": "l2", "token": "t"})
j_ = c.post(f"/api/autopilot/track?ch={CID2}").get_json()
ok(j_["started"] is False and "lane 2 is busy" in j_["why"] and "Script Reaper sources" in j_["why"], "... its proxy lane busy: refused, it says which job holds it")
# (m) `notes --path`: the notes.md of the Autopilot channel (or --channel's)
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    AP.main(["notes", "--path"])
ok(buf.getvalue().strip() == os.path.join(AP.D, "notes.md"), "`notes --path` prints the Autopilot channel's notes.md")
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    AP.main(["notes", "--path", "--channel", "@secondstories"])
AP._CTX.cid = None
ok(buf.getvalue().strip() == os.path.join(AP.D, "channels", CID2, "notes.md"), "... with --channel: that channel's own notes.md")
# (n) the shared Niche Finder session is made with the FIRST proxy, even when a lane-2 read creates it
ck0, NF._cookiefile = NF._cookiefile, lambda: None
lf0, NF._login_file = NF._login_file, lambda: None             # (the session reads cookies.txt itself: never this PC's own here)
NF._SESSION[0] = None
with NP.using(L2):
    REAL_SESSION()
ok(NF._SESSION[0].proxies.get("https") == L1["proxy"], "the shared Niche Finder session never keeps lane 2's proxy (lane reads pass their own)")
NF._SESSION[0] = None; NF._cookiefile = ck0; NF._login_file = lf0
# (o) a saved proxy that fails: RED 'Problem' (your proxy is not working: why) - never 'add a proxy'; the header shows it
for l_ in (L1, L2):
    NP._STATE[l_["proxy"]] = ("can't reach the proxy - check the host and the port", time.time())
s_ = APT2.status()
x_ = s_["channels"][1]
ok(x_["state"] == "proxy_down" and x_["color"] == "red" and x_["word"] == "Problem" and "not working right now" in x_["tip"]
   and "can't reach the proxy" in x_["tip"] and s_["dot"] == "red" and s_["head"] == "Tracker problem",
   "a 2nd channel whose proxy fails: RED 'Problem' with the proxy's problem (not 'add a proxy'), the header turns red")
v_ = c.get("/api/autopilot").get_json()
ok(v_["proxy_problem"].startswith("can't reach") and v_["proxy_saved"] == 2 and v_["proxy_count"] == 0, "the page gets the proxy's problem for the add form")
for l_ in (L1, L2):
    NP._STATE.pop(l_["proxy"], None)
# (h) adding a channel: each refusal in its own plain words
APT2.remove_channel(CID2)
try:
    APT2.add_channel("https://youtube.com/@secondstories"); ok(False, "add while its lane is busy")
except SystemExit as e:
    ok(str(e).startswith("Proxy lane 2 is busy right now (Script Reaper sources) - try adding the channel again"), f"lane busy: '{str(e)[:70]}'")
os.remove(LANE2)
YTL._ended('the clip download for "my-video"')
try:
    APT2.add_channel("https://youtube.com/@secondstories"); ok(False, "add during the cooldown")
except SystemExit as e:
    ok(str(e).startswith("Try again after about ") and 'the clip download for "my-video" just finished' in str(e) and "Paused" not in str(e),
       f"right after a download: '{str(e)[:80]}'")
t_ = APT2.status()["channels"][0]["tip"]
ok(t_.startswith("Paused until about ") and 'the clip download for "my-video" just finished' in t_, f"the orange cooldown tip in the past tense ({t_[:70]})")
clear_pause()
BUSY = os.path.join(PROJ, "busy-vid", ".fetch.lock")
lockfile(BUSY, {"pid": os.getpid(), "what": "footage fetch (studio.fetch)", "started": time.time()})
try:
    APT2.add_channel("https://youtube.com/@secondstories"); ok(False, "add while sourcing")
except SystemExit as e:
    ok(str(e).startswith('Try again when it is done: clips are being downloaded for "busy-vid" right now'), f"while sourcing: '{str(e)[:80]}'")
# (i) the page / the bell only look: GET status writes nothing
try:
    os.remove(os.path.join(AP.D, APT2.PAUSE_J))
except OSError:
    pass
APT2._SC["t"] = 0
s_ = c.get("/api/autopilot/status").get_json()
ok(s_["dot"] == "orange" and s_["head"] == "Tracker paused" and not os.path.exists(os.path.join(AP.D, APT2.PAUSE_J)),
   "GET /api/autopilot/status writes nothing ('Tracker paused' for the header)")
# (j) Change settings while clips download: the same channel is saved from its record, a new one waits - nothing read
CALLS2.clear()
AP.setup("https://youtube.com/@megastories", None, "clone:me", 1, "page", kind="shorts", short_format="story")
ok(not [1 for k, *_ in CALLS2 if k == "channel"] and AP.state()["channel"]["cid"] == CID, "Change settings while clips download: nothing read from YouTube (the same channel)")
try:
    AP.setup("https://youtube.com/@brandnewone", None, "clone:me", 1, "page", kind="shorts", short_format="story"); ok(False, "new channel while sourcing")
except SystemExit as e:
    ok("Try again when it is done" in str(e) and not CALLS2, "... a NEW channel waits until the download is done (plain words, nothing read)")
AP.set_on(False); os.remove(BUSY); clear_pause()
# (k) a footage fetch that starts DURING a views check stops the rest of it (re-checked under the YouTube lock before each read)
MID = os.path.join(PROJ, "mid-vid", ".fetch.lock")


def light_then_fetch(cid, tab="videos", fresh=False, cb=None):
    CALLS2.append(("light", cid, tab, NP.proxy()))
    if not os.path.exists(MID):
        lockfile(MID, {"pid": os.getpid(), "what": "footage fetch (studio.fetch)", "started": time.time()})
    c_ = fake_light(cid, tab, fresh, cb) or {"videos": [], "shorts": [], "fetched": time.time()}
    return dict(c_, videos=[{"id": "fresh000001", "title": "A Fresh Upload", "views": 5, "dur": 600, "ts": time.time() - 3600}] + list(c_.get("videos") or []))


NF.light_channel = light_then_fetch; all_due(); spaced(); CALLS2.clear()
line = APT2.track_step(APT2.Budget())
ok(len(CALLS2) == 1 and "Paused while" in (line or ""), f"a fetch that starts during a views check stops its next reads ({len(CALLS2)} read)")
os.remove(MID); NF.light_channel = fake_light2; clear_pause()
# (l) the resume window's one read goes to what is due (an activity that reads nothing hands it back)
yt_ = APT2.Budget.__new__(APT2.Budget); yt_.paused, yt_.resuming, yt_.left = False, True, 1
ok(yt_.take() and not yt_.take(), "resume window: one YouTube read a step")
yt_.give()
ok(yt_.take(), "... a read handed back (the activity was not due) goes to the next one")
FEEDS_RAN = []
th0, fd0, rf0 = AP._thumbs, AP._feeds_due, AP.refresh_feeds_due
AP._thumbs = lambda *a, **k: None
AP._feeds_due = lambda: True
AP.refresh_feeds_due = lambda: FEEDS_RAN.append(1) or "Megaprojects"
APT2._wpause({"ended": time.time()})
s_ = AP.state(); s_["last_track"] = time.time(); AP._save_state(s_)
t_ = json.load(open(AP.TRACK, encoding="utf-8")); t_["last_track"] = time.time(); AP._w(AP.TRACK, t_)
AP.tick(in_server=True)
ok(FEEDS_RAN, "resume window: no thumbnail check due, so the step's one read went to the due feed refresh (never wasted)")
AP._thumbs, AP._feeds_due, AP.refresh_feeds_due = th0, fd0, rf0
clear_pause()
# (l2) the bell's refresh of a feed whose channel YouTube cannot find (nichefinder raises SystemExit there): the step goes on - its
# scripts check and its new video still come (2026-11-23: it ended every step while that feed stayed the oldest)


def _gone_feed():
    raise SystemExit("Could not find that channel - check the link (deleted, renamed or mistyped)")


AP._thumbs, AP._feeds_due, AP.refresh_feeds_due = (lambda *a, **k: None), (lambda: True), _gone_feed
try:
    line_ = AP.tick(in_server=True)
except SystemExit as e:
    line_ = f"the step itself stopped: {e}"
finally:
    AP._thumbs, AP._feeds_due, AP.refresh_feeds_due = th0, fd0, rf0
ok("feeds: Could not find that channel" in line_ and (AP.state().get("last") or {}).get("msg") == line_,
   f"a feed whose channel YouTube cannot find: the bell says why and the step goes on to its end ({line_[:120]})")
clear_pause()
# (p) hookdoc clips (Viet Documentary) and the Head Cast reference: their downloads pause the tracker, and the cooldown follows
import yt_dlp as _YD                                                                       # noqa: E402
from studio import hookdoc as _HD, headcast as _HC                                         # noqa: E402
SEEN_DL = []


class _SpyYDL:                                         # the real hookdoc.clips / headcast.ref run; yt-dlp only says what the tracker sees
    def __init__(self, o=None):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def _spy(self, *a, **k):
        APT2._SC["t"] = 0
        SEEN_DL.append([x["what"] for x in APT2.sourcing(fresh=True)])
        raise RuntimeError("fake download (selftest)")
    extract_info = download = _spy


ydl0, hdr0, hcr0 = _YD.YoutubeDL, _HD.ROOT, _HC.ROOT
_YD.YoutubeDL = _SpyYDL; _HD.ROOT = _HC.ROOT = TMP; LANES[:] = []
os.makedirs(os.path.join(PROJ, "hd-test", "clipwords", "c1"), exist_ok=True)
open(os.path.join(PROJ, "hd-test", "clipwords", "c1", "words.json"), "w", encoding="utf-8").write('{"words": []}')
with contextlib.redirect_stdout(io.StringIO()):
    _HD.clips("hd-test", ["dQw4w9WgXcQ:c1"])
APT2._SC["t"] = 0
g_ = APT2.gate(record=False)
ok(SEEN_DL and any('the clip download for "hd-test"' in w for w in SEEN_DL[-1]) and g_ and g_[0]["kind"] == "cooldown",
   "hookdoc clips: the tracker sees the clip download while it runs, and waits its 10 min after")
clear_pause(); SEEN_DL.clear()
os.makedirs(os.path.join(PROJ, "hc-test"), exist_ok=True)
try:
    with contextlib.redirect_stdout(io.StringIO()):
        _HC.ref("hc-test", "https://www.youtube.com/watch?v=dQw4w9WgXcQ")
except SystemExit:
    pass
ok(SEEN_DL and all(any("Head Cast reference download" in w for w in s) for s in SEEN_DL), "facecam ref (Head Cast reference): the tracker sees its download")
_YD.YoutubeDL, _HD.ROOT, _HC.ROOT = ydl0, hdr0, hcr0; LANES[:] = [L1, L2]; clear_pause()
# (q) a download inside the studio itself on the YouTube lock (Clone this style, a voice from a link) pauses the tracker; a lookup never
env0 = os.environ.pop("YTA_NO_YT_LOCK", None); gap0 = YTL.GAP; YTL.GAP = 0
with YTL.YtLock(what="a voice download from a YouTube link"):
    APT2._SC["t"] = 0
    in_ = [x["what"] for x in APT2.sourcing(fresh=True)]
time.sleep(0.5)
APT2._SC["t"] = 0
g_ = APT2.gate(record=False)
ok(any("voice download" in w for w in in_) and g_ and g_[0]["kind"] == "cooldown" and "voice download" in g_[0]["done"],
   "a download in the studio on the YouTube lock (YtLock(what=...)) pauses the tracker, the cooldown starts when it lets go")
clear_pause()
with YTL.YtLock():
    APT2._SC["t"] = 0
    lk_ = APT2.sourcing(fresh=True)
time.sleep(0.5)
APT2._SC["t"] = 0
ok(not lk_ and not APT2.gate(record=False), "a lookup on the YouTube lock in the studio (the tracker's own reads, My feeds) never pauses it")
if env0 is not None:
    os.environ["YTA_NO_YT_LOCK"] = env0
YTL.GAP = gap0; clear_pause()
# the 2nd channel back (its history), compared as what it POSTS - never the Autopilot setting (Shorts here)
rec2 = APT2.add_channel("https://youtube.com/@secondstories")
with AP.on_channel(None):
    s_ = AP.state(); s_["channels"][1]["kind"] = "shorts"; AP._save_state(s_)
v2_ = c.get(f"/api/autopilot?ch={CID2}").get_json()
ok(AP.state()["kind"] == "shorts" and v2_["kind"] == "long", "a tracked-only channel is compared as what it posts (its uploads: long-form), not as the Autopilot setting")
# the watch / about pages (nichefinder._page) follow the lane: the shared session keeps the proxy it was made with
import types                                                                               # noqa: E402


class RecSess:
    def __init__(self):
        self.kw = []

    def get(self, url, timeout=None, **kw):
        self.kw.append(kw)
        return types.SimpleNamespace(url=url, status_code=200, text="<html></html>", raise_for_status=lambda: None)


rs_, sess0 = RecSess(), NF._session
NF._session = lambda: rs_
NF._page("https://www.youtube.com/watch?v=two00000001")
with NP.using(L2):
    NF._page("https://www.youtube.com/watch?v=two00000002")
NF._session = sess0
ok(rs_.kw[0] == {} and rs_.kw[1].get("proxies", {}).get("https") == L2["proxy"],
   "a watch page read inside a lane goes through THAT lane's proxy (outside a lane: exactly as before)")
YTL._say_who()
who = json.load(open(YTL.LOCK + ".json", encoding="utf-8"))
ok(who["pid"] == os.getpid() and "autopilot_selftest" in who["argv"], "the YouTube lock says which command holds it (research/.yt.lock.json)")
os.remove(YTL.LOCK + ".json")
html = open(os.path.join(ROOT, "app", "static", "autopilot.html"), encoding="utf-8").read()
bell = open(os.path.join(ROOT, "app", "static", "bell.js"), encoding="utf-8").read()
EN = json.load(open(os.path.join(ROOT, "app", "static", "i18n", "en.json"), encoding="utf-8"))
ok('id="chstrip"' in html and '"autopilot.ch.add"' in html and "Track a 2nd channel" in EN["autopilot.ch.add"] and '"autopilot.ch.use"' in html
   and EN["autopilot.ch.use"] == "Make videos for this channel instead" and "/#proxies" in html,
   "the page: channel chips with their dot, + Track a 2nd channel (or the proxy explanation), switch / remove")
ok('"apTrk"' in bell and "/api/autopilot/status" in bell and "c-orange" in bell, "the bell: the tracker's dot next to it (status API, a word + a shape)")
# One spare Google account on two proxies is ALLOWED (Papa Tahibou TALL, 2026-10-26): the 2nd channel is read on its proxy lane with THAT
# lane's own login file - checked in the cookies nichefinder._page really sends, never the other lane's or the home cookies.txt -
# and a blocked read on a lane that shares its login carries netproxy's one hint in the dot's tip (never on a working read, never
# on a lane with its own account). Real netproxy.lanes() on a test .env + fake login files (no real cookie, no YouTube call).
print("one spare account on two proxies (the tracker's lane login + the hint on a blocked read)")
env_np, saved_env = NP.ENV_FILE, {k: os.environ.pop(k, None) for k in ("YTA_PROXY", "YTA_PROXIES", "YTA_LANES_DIRECT", "YTA_MAX_LANES")}
NP.ENV_FILE = os.path.join(TMP, "np_test.env")
os.makedirs(NP.LANE_DIR, exist_ok=True)
SPARE = "# Netscape HTTP Cookie File\n" + "".join(f".youtube.com\tTRUE\t/\tTRUE\t1999999999\t{nm}\tfakeSPARE-{nm}\n"
                                                  for nm in ("SID", "__Secure-3PSID", "LOGIN_INFO"))
LMARK = ".youtube.com\tTRUE\t/\tFALSE\t1999999999\tYTA_TEST_LANE\t{}\n"   # a plain cookie (no login one): which file a request got
for k_, body in (("Lap1", SPARE), ("Lap2", SPARE), ("Lap3", SPARE.replace("fakeSPARE", "fakeOTHER"))):
    open(os.path.join(NP.LANE_DIR, f"cookies_{k_}.txt"), "w", encoding="utf-8").write(body + LMARK.format(k_.lower()))
HOME_CK = os.path.join(TMP, "ap_home_cookies.txt")      # a fake HOME cookies.txt: the shared nichefinder session would load it
open(HOME_CK, "w", encoding="utf-8").write(SPARE.replace("fakeSPARE", "fakeHOME"))
READS, SENT = [], []                                     # SENT = what nichefinder._page really sends: (proxy, {cookie: value})
import requests as _rq                                                                     # noqa: E402


class _Resp:
    status_code, text = 200, ""

    def __init__(self, url):
        self.url = url

    def raise_for_status(self):
        pass


def _light_rec(cid, tab="videos", fresh=False, cb=None):
    READS.append((cid, NP.proxy(), os.path.basename(NP.lane_cookies())))
    NF._page(f"https://www.youtube.com/channel/{cid}/{tab}")      # the tracker's real request path (requests.Session.get is faked)
    if BLOCK2[0]:
        raise NF.YtBlocked(BLOCK2[0])                            # YouTube refused this read (no blocked.json: this channel's own block)
    return fake_light2(cid, tab, fresh, cb)


def _track2(i_c):
    """the dot of the 2nd channel after one forced read ("Check views now"): a block is recorded, never raised here"""
    for p_ in (os.path.join(AP._dir_of(i_c), "track.json"),):
        if os.path.exists(p_):
            t_ = json.load(open(p_, encoding="utf-8")); t_.pop("block", None); t_.pop("err", None); t_.pop("err_at", None); AP._w(p_, t_)
    NP._STATE.clear(); clear_pause(); READS.clear(); SENT.clear()
    try:
        APT2.track_now(CID2)
    except NF.YtBlocked:
        pass
    return next(x for x in APT2.status()["channels"] if x["cid"] == CID2)


_np_saved = (_rq.Session.get, NF._cookiefile, NF._wait)
_lf_saved, NF._login_file = NF._login_file, (lambda: HOME_CK)  # (the shared session's own read of the home login: the made-up one)
_rq.Session.get = lambda self, url, **kw: (SENT.append((((kw.get("proxies") or {}).get("https") or ""),
                                                       {c_.name: c_.value for c_ in self.cookies})), _Resp(url))[1]
NF._cookiefile, NF._wait, NF._SESSION[0] = (lambda: HOME_CK), (lambda: None), None
NF._LSESS.clear()
NF.light_channel = _light_rec
NP.lanes, NP.first = REAL_LANES, REAL_FIRST
C2 = next(c_ for c_ in AP.channels() if c_["cid"] == CID2)
HINT = ("Proxy lane 2 uses the same YouTube login (the same spare Google account) as proxy lane 1. YouTube can block an account it sees "
        "from two places at once")
try:
    open(NP.ENV_FILE, "w", encoding="utf-8").write(f"YTA_PROXY={L1['proxy']}   # login:Lap1\n")
    NP._STATE.clear(); clear_pause(); READS.clear(); SENT.clear()
    with AP.on_channel(CID2):
        AP.track(force=True)
    ok(READS and all(r == (CID2, L1["proxy"], "cookies_Lap1.txt") for r in READS),
       f"one proxy with its own login: the 2nd channel is read on it WITH that login ({READS[:1]})")
    ok(SENT and all(p_ == L1["proxy"] and c_.get("YTA_TEST_LANE") == "lap1" and c_.get("SID") == "fakeSPARE-SID" for p_, c_ in SENT),
       "...nichefinder._page's request really goes through that proxy with that lane's own cookies")
    NP._STATE.clear(); clear_pause(); READS.clear(); SENT.clear()
    AP.track(force=True)                                 # the Autopilot channel's own views check: OUTSIDE every lane (aptrack i == 0)
    ok(NP._cur() is None and READS and all(r == (CID, L1["proxy"], "cookies_Lap1.txt") for r in READS),
       f"the Autopilot channel's own read (outside every lane) goes through proxy 1 WITH proxy 1's own login ({READS[:1]})")
    ok(SENT and all(p_ == L1["proxy"] and c_.get("YTA_TEST_LANE") == "lap1" and not any("fakeHOME" in v for v in c_.values())
                    for p_, c_ in SENT),
       "...nichefinder._page's request carries lane 1's file - never the home cookies.txt through a proxy that has its own login")
    open(NP.ENV_FILE, "w", encoding="utf-8").write(f"YTA_PROXY={L1['proxy']}   # login:Lap1\nYTA_PROXIES={L2['proxy']}   # login:Lap2\n")
    NP._STATE.clear(); clear_pause(); READS.clear(); SENT.clear()
    ok(NP.lanes()[1]["cookies"].endswith("cookies_Lap2.txt") and NP.shared_with(2) == [1] and "login_of" not in NP.lanes()[1],
       "two proxies holding ONE spare account: allowed - lane 2 keeps its own login file (nothing blanked)")
    with AP.on_channel(CID2):
        AP.track(force=True)
    ok(READS and all(r == (CID2, L2["proxy"], "cookies_Lap2.txt") for r in READS),
       f"...the 2nd channel is read on lane 2 WITH lane 2's own login ({READS[:1]})")
    ok(SENT and all(p_ == L2["proxy"] and c_.get("YTA_TEST_LANE") == "lap2" and not any("fakeHOME" in v for v in c_.values())
                    for p_, c_ in SENT),
       "...and the request nichefinder._page sends through proxy 2 carries lane 2's file - never lane 1's, never the home cookies.txt")
    ok(not [f for f in os.listdir(NP.LANE_DIR) if f.startswith("px-") and f.endswith(".lock")], "...its lane given back")
    # the member follows the hint: lane 2 gets ANOTHER spare account (`cookies 2 <file>` rewrites its login file) while the studio
    # runs - the very next read sends the new login (nichefinder's lane session is rebuilt), never the old shared one
    LAP2 = os.path.join(NP.LANE_DIR, "cookies_Lap2.txt")
    lap2_old = open(LAP2, encoding="utf-8").read()
    open(LAP2, "w", encoding="utf-8").write(SPARE.replace("fakeSPARE", "fakeNEW") + LMARK.format("lap2new"))
    NP._STATE.clear(); clear_pause(); READS.clear(); SENT.clear()
    with AP.on_channel(CID2):
        AP.track(force=True)
    ok(NP.shared_with(2) == [] and SENT and all(p_ == L2["proxy"] and c_.get("YTA_TEST_LANE") == "lap2new"
                                                and c_.get("SID") == "fakeNEW-SID" for p_, c_ in SENT),
       "lane 2 given a NEW spare account while the studio runs: the next read sends the new login, never the old shared one")
    open(LAP2, "w", encoding="utf-8").write(lap2_old)
    NP._STATE.clear(); clear_pause(); READS.clear(); SENT.clear()
    with AP.on_channel(CID2):
        AP.track(force=True)
    ok(NP.shared_with(2) == [1] and SENT and all(c_.get("YTA_TEST_LANE") == "lap2" for _, c_ in SENT),
       "...and back to the shared one: that login again (the session follows the lane's login file)")
    BLOCK2[0] = "Sign in to confirm you're not a bot"
    d_ = _track2(C2)
    ok(d_["state"] == "blocked" and "(a bot check)" in d_["tip"] and d_["tip"].count(HINT) == 1
       and "add this login to my proxy lane 2" in d_["tip"],
       "a blocked read on lane 2 (it shares lane 1's account): RED Blocked, and the tip carries the hint once, with the steps")
    BLOCK2[0] = None
    d_ = _track2(C2)
    ok(d_["state"] == "ok" and "same YouTube login" not in d_["tip"], "...a working read on that lane: GREEN, no hint")
    open(NP.ENV_FILE, "w", encoding="utf-8").write(f"YTA_PROXY={L1['proxy']}   # login:Lap1\nYTA_PROXIES={L2['proxy']}   # login:Lap3\n")
    BLOCK2[0] = "Sign in to confirm you're not a bot"
    d_ = _track2(C2)
    ok(d_["state"] == "blocked" and "same YouTube login" not in d_["tip"] and NP.shared_with(2) == [],
       "a blocked read on a lane with its OWN other spare account: RED Blocked, no hint")
    BLOCK2[0] = None
    _track2(C2)
finally:
    BLOCK2[0] = None
    NP.lanes, NP.first = (lambda every=False: list(LANES)), (lambda: next((l["proxy"] for l in LANES if l.get("proxy")), ""))
    NP.ENV_FILE = env_np
    os.environ.update({k: v for k, v in saved_env.items() if v is not None})
    NF.light_channel = fake_light2
    _rq.Session.get, NF._cookiefile, NF._wait = _np_saved
    NF._login_file = _lf_saved
    NF._SESSION[0] = None
    NF._LSESS.clear()
    NP._STATE.clear(); NP._HINTED.clear(); clear_pause()
APT2.COOLDOWN = 600
APT2._wpause({})                                       # --serve shows the two channels as they are now (green), not the test's pause
LANES[:] = [L1, L2]
# ---------------------------------------------------------------- H. the hand-off from a saved script: a fresh world in its own process
hp_ = subprocess.run([sys.executable, os.path.abspath(__file__), "--handoff"], capture_output=True, text=True, encoding="utf-8",
                     errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"), timeout=900)
for l_ in hp_.stdout.splitlines():
    if l_.startswith(("  ok  ", "the hand-off", "HANDOFF", "FAILED")):
        print(l_)
n_h = sum(1 for l_ in hp_.stdout.splitlines() if l_.startswith("  ok  "))
N[0] += n_h
ok(hp_.returncode == 0 and "HANDOFF OK" in hp_.stdout,
   f"the hand-off checks ({n_h}) pass in a fresh world" + ("" if hp_.returncode == 0 else f": {(hp_.stdout + hp_.stderr)[-600:]}"))
# two runs in the making (Retry on an older card while a newer one runs): the one furthest along moves on first, the older on a tie
_runs = AP.runs
AP.runs = lambda: [{"id": "new", "stage": "script", "created": 200}, {"id": "old", "stage": "render", "created": 100}]
ok(AP.active_run()["id"] == "old", "a newer run waiting for its script never holds an older one that is rendering (it sat 6 h)")
AP.runs = lambda: [{"id": "new", "stage": "sound", "created": 200}, {"id": "old", "stage": "voice", "created": 100}]
ok(AP.active_run()["id"] == "new", "the run furthest along moves on first (sound before voice)")
AP.runs = lambda: [{"id": "new", "stage": "render", "created": 200}, {"id": "old", "stage": "render", "created": 100},
                   {"id": "done", "stage": "ready", "created": 300}]
ok(AP.active_run()["id"] == "old", "same stage: the older run first; a ready run is never in the making")
AP.runs = lambda: [{"id": "done", "stage": "ready", "created": 300}]
ok(AP.active_run() is None, "no run in the making -> None")
AP.runs = _runs
print(f"ALL OK ({N[0]} checks)")
if "--serve" in sys.argv:                              # look at the page with this fake channel: http://127.0.0.1:<port>/autopilot
    port = int(sys.argv[sys.argv.index("--serve") + 1]) if len(sys.argv) > sys.argv.index("--serve") + 1 else 8799
    print(f"serving the fake studio on http://127.0.0.1:{port}/autopilot (Ctrl+C stops it; data in {TMP})")
    server.app.run(host="127.0.0.1", port=port, threaded=True)
shutil.rmtree(TMP, ignore_errors=True)
