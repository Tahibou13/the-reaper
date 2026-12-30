"""CHANNEL ANALYZER, THEN REAP (V5, 2026-11-15; yta-admin handoff 2026-11-15-channel-analyzer-then-reap.md). Papa Tahibou TALL: "the tool first
analyses the channel - how the edits are made, the script, the format, the pacing, everything - and once it is done, the second button
unlocks". studio/chananalyze.py runs step 1 (pick -> own -> fetch -> their scripts -> analyze -> study -> the Channel report, then their
sound + script format) on its own; app.reaper start / set / show refuse step 2 until the report exists; nothing is downloaded or
analysed twice.

  .venv\\Scripts\\python.exe tools\\channel_analyzer_selftest.py     -> "ALL OK (N checks)" or the first failed check
  CHAN_ALL=1 ... channel_analyzer_selftest.py                      -> every failed check, then "FAILED: x of N"

No network, never the PC's own data: a temp user_styles (YTA_USER_STYLES - its spawned runner reads it too), script_lab
(YTA_SCRIPT_LAB), Niche Finder cache + block file, YouTube lock / download marks; the YouTube reads are fakes that COUNT their calls
(the channel list, the whole-video download, the transcripts, the yt-dlp session that must never open), the picture model is off
(YTA_NO_GATE) or a stand-in, Demucs and headless Claude are fakes. One tiny ffmpeg video (2 min, 320x180) is the channel's videos.

1. states + the unlock: state_of over new / analyzing / stopped / analyzed / reaping / done / error (a failed download = stopped);
   start / set exit 1 with ANALYZE FIRST + app.reaper analyze <id>; show gated stops before the precision flow; analysed: the
   CHANNEL ANALYZER block (from analysis.done) before it; controls: a request without "analysis" starts as before, a stickman one with
   it is never gated; list's suffixes and order
2. step 1 on a video link: the plan in order, the bar; the video sent downloaded ONCE whole (its page read in the same session: the
   chapters); its windows CUT from it (0 yt-dlp sessions), the other picks already here; one transcript read per video; REPORT.json /
   REPORT.md with every field; the page's view
3. no double work: a 2nd run makes 0 downloads / 0 transcript reads / 0 Claude calls and says already here / analysed / studied; the
   step-2 commands make 0 calls; pick refused (--again allowed: a control), fetch --full refused
4. the script format: one Script Reaper request tagged analyzer with videos= (its prompt reads no channel list, no YouTube), held off
   the formats list / the Script Reaper page until Save; Save releases it; one Claude call in all; no captions = no_captions
5. drawn routing: an upload measured drawn by its sample (the runner's own lock is no other run) -> REPORT look drawn; a channel
   measured drawn: no shot study, the DRAWN CHANNEL block before the precision flow, `drawn` ends the gate and keeps the report; a
   footage channel: studied, no drawn block (a control)
6. the server: POST /api/reaper analyze=1 (a channel; a video link = its channel, n 3; another site's link; an upload; a stickman
   format refused), /analyze never twice, the reuse of the open request (H16), the old request's opt-in, /analysis, /format, the
   image route; the stop reasons (a block until, not retryable codes); a dead runner restarts at most twice; a real detached spawn
7. the page: the one path (#rgo after the options, #rreap / #rsavefmt disabled), anEst = nominal_minutes, logical CSS + tokens,
   no confirm / alert / prompt, every new key in 7 languages, Channel Analyzer stays English
8. the docs: the video-reaper skill (inside what a compaction keeps), the script-reaper skill (+ its formats.md), CLAUDE.md, What's new on top
9. the review round of bb3d0cb (3 lenses): the run token (a REAL detached runner of a whole step 1 reaches ANALYZED - on Windows
   its .venv launcher's pid is not the runner's); a pick YouTube refuses twice is left out (the report counts what was studied,
   show prints no fetch / analyze next lines, a plain fetch / analyze that would redo work refuses, a swap lets them run and the
   report is written again); the format request made before the sound pass, nothing written to request.json after the report
   (step 2's write is never reverted), a runner that died after the report finished by the studio's start; Write it again with
   its catalogue gone; --here --again keeps start()'s refusals; two starts at once spawn one runner; one key per link (another
   site's link too), windows another request holds are linked; a lane rest with a free lane never waits an hour; a Shorts format
   reads the Shorts list cached at the analysis at any age; the same channel posted with other choices (409 + again=1, the
   console's --n); an old request opted in only when it starts; NICHE MATCH never; Remove; the card's step-2 error, drawn route,
   overrun minutes, live waits; the page's fixes (static); every YouTube read inside the lock + a lane after a block check
10. every pick on this PC already (the verify of 38b097a: linked windows left request.json "files" [] - step 1 stopped at study,
   every time): all linked -> ANALYZED, "files" = every pick's windows, study / sheets 2 / start work; a re-pick's new video linked
   (the others here) -> in "files" and studied; a control: some linked + the video sent cut (RC.fetch's own sync); sync_files
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, glob, io, json, os, re, shutil, subprocess, sys, tempfile, time

TMP = tempfile.mkdtemp(prefix="chan_analyzer_")
os.environ.update(YTA_NO_GATE="1", YTA_NO_YT_LOCK="1", YTA_SCRIPT_LAB=os.path.join(TMP, "script_lab"), YTA_NO_AUTOPILOT="1",
                  YTA_AUTOPILOT_DIR=os.path.join(TMP, "autopilot"), YTA_USER_STYLES=os.path.join(TMP, "user_styles"),
                  YTA_NO_ANALYZER_RESUME="1")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
os.makedirs(os.environ["YTA_USER_STYLES"], exist_ok=True)
import numpy as np                                                      # noqa: E402
from studio import user_styles as U                                     # noqa: E402
from studio import reapchannel as RC                                    # noqa: E402
from studio import chananalyze as CA                                    # noqa: E402
from studio import scripter as SC                                       # noqa: E402
from studio import nichefinder as NF                                    # noqa: E402
from studio import linkdl, ytlock, headless, soundreap                  # noqa: E402
from app import reaper as R                                             # noqa: E402

assert U.DIR == os.environ["YTA_USER_STYLES"] and SC.LAB == os.environ["YTA_SCRIPT_LAB"]
NF.CACHE = os.path.join(TMP, "nf_cache"); os.makedirs(os.path.join(NF.CACHE, "channels"), exist_ok=True)
NF.BLOCK_FILE = os.path.join(NF.CACHE, "blocked.json")
ytlock.DL_DIR = os.path.join(TMP, "yt_dl"); ytlock.LOCK = os.path.join(TMP, "yt.lock"); ytlock.QUEUE = os.path.join(TMP, "yt.queue")
N, FAILED = [0], []
ALL = os.environ.get("CHAN_ALL") == "1"


def ok(cond, what):
    N[0] += 1
    if callable(cond):
        try:
            cond = cond()
        except Exception as e:                                          # noqa: BLE001
            what, cond = f"{what} [{type(e).__name__}: {str(e)[:120]}]", False
    if not cond:
        if ALL:
            FAILED.append(what); print(f"  FAIL {what}", flush=True); return False
        os.chdir(ROOT); shutil.rmtree(TMP, ignore_errors=True)
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}", flush=True)
    return True


def out_of(fn, *a, **k):
    """(exit code, stdout) of a call - a SystemExit message is printed into the output"""
    b, code = io.StringIO(), 0
    with contextlib.redirect_stdout(b):
        try:
            rv = fn(*a, **k)
            code = rv if isinstance(rv, int) else 0
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else 1
            if not isinstance(e.code, int) and e.code:
                print(e.code)
    return code, b.getvalue()


def run(*a):
    return out_of(R.main, list(a))


def rj(sid, rel="request.json"):
    p = os.path.join(U.DIR, sid, *rel.split("/"))
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def put(sid, rel, obj):
    p = os.path.join(U.DIR, sid, *rel.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(obj, open(p, "w", encoding="utf-8"), indent=1)


def req(sid, **kw):
    os.makedirs(os.path.join(U.DIR, sid, "research"), exist_ok=True)
    r = dict({"id": sid, "name": sid.replace("_", " ").title(), "niche": "history", "notes": "", "files": [], "status": "waiting",
              "stage": "waiting", "pct": 0, "detail": "Waiting for Claude", "created": time.time()}, **kw)
    put(sid, "request.json", r)
    return r


# ------------------------------------------------------------------ the fixture: one 2-min video = every video of the channel
VID = os.path.join(TMP, "whole.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=320x180:r=12:d=24", "-f", "lavfi", "-i", "smptebars=s=320x180:r=12:d=24",
                "-f", "lavfi", "-i", "color=c=0x203040:s=320x180:r=12:d=24", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=12:d=24",
                "-f", "lavfi", "-i", "rgbtestsrc=s=320x180:r=12:d=24", "-f", "lavfi", "-i", "sine=f=440:d=120",
                "-filter_complex", "[0:v][1:v][2:v][3:v][4:v]concat=n=5:v=1:a=0[v]", "-map", "[v]", "-map", "5:a", "-c:v", "libx264",
                "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", VID], check=True)
CLIP = os.path.join(TMP, "clip.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "20", "-i", VID, "-t", "8", "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", CLIP], check=True)
NOW = time.time()
SEED, B, C, D_ = "seedVID0001", "bestVID0002", "nextVID0003", "lastVID0004"
CHAN = {"id": "UCanalyzerchan000000000", "name": "Archive Tales", "url": "https://www.youtube.com/channel/UCanalyzerchan000000000", "subs": 120000,
        "videos": [{"id": SEED, "title": "The lost city under the sea", "views": 300000, "dur": 120, "ts": NOW - 60 * 86400},
                   {"id": B, "title": "Why Rome burned for six days", "views": 900000, "dur": 600, "ts": NOW - 90 * 86400},
                   {"id": C, "title": "The pharaoh nobody remembers", "views": 700000, "dur": 540, "ts": NOW - 120 * 86400},
                   {"id": D_, "title": "A short history of salt", "views": 60000, "dur": 480, "ts": NOW - 150 * 86400}], "shorts": []}
CALLS = {"channel": 0, "download": [], "transcript": [], "session": 0, "yt_sources": 0, "claude": 0, "sound": 0, "spawn": []}
json.dump(CHAN, open(os.path.join(NF.CACHE, "channels", CHAN["id"] + ".json"), "w"))


def fake_channel(url, fresh=False, **k):
    CALLS["channel"] += 1
    return json.loads(json.dumps(CHAN))


def fake_metrics(c, max_age_months=12, **k):
    return {"kind": "long", "median_views": 200000, "median_short_views": 0, "rpm": {"label": "History"}}


def fake_download(url, out, progress=None, max_h=1080, max_s=6 * 3600, vet=None, **k):
    CALLS["download"].append((url, max_h))
    info = {"title": "The lost city under the sea", "duration": 120, "upload_date": "20260915", "description": "a video",
            "chapters": [{"start_time": 0, "title": "Intro"}, {"start_time": 40, "title": "The dive"}, {"start_time": 80, "title": "The end"}],
            "tags": ["history"], "categories": ["Education"], "width": 1280, "height": 720, "fps": 30, "view_count": 300000}
    if vet:
        vet(info)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    shutil.copy(VID, out)
    return {"title": info["title"], "duration": 120, "uploader": "Archive Tales", "url": url, "id": SEED, "site": "Youtube", "mb": 1.0}


WORDS = {SEED: 240, B: 180, C: 150, D_: 120}
CALLS.update(checks=0, checks_seen=0, lock_bad=[], session_fail=0)


def yt_guard(what):
    """(critic of V5, lens 1 #9) a YouTube read must happen INSIDE the YouTube lock (its depth counts with YTA_NO_YT_LOCK=1 too),
    inside one download lane, and after a block check since the previous read - else recorded (never raised: the code under test
    would catch it)"""
    from studio import netproxy
    if ytlock._depth_get() <= 0:
        CALLS["lock_bad"].append(f"{what}: outside the YouTube lock")
    if netproxy._cur() is None:
        CALLS["lock_bad"].append(f"{what}: outside a download lane")
    if CALLS["checks"] <= CALLS["checks_seen"]:
        CALLS["lock_bad"].append(f"{what}: no block check before it")
    CALLS["checks_seen"] = CALLS["checks"]


def fake_sc_fetch(url, with_channel=True, _seed=False):
    vid = SC._vid(url)
    out = SC.D("sources", vid)
    if os.path.exists(os.path.join(out, "transcript.txt")) and (not with_channel or os.path.exists(os.path.join(out, "channel.json"))):
        return out
    if not _seed:
        yt_guard(f"transcript {vid}")
    CALLS["transcript"].append(vid)
    os.makedirs(out, exist_ok=True)
    n = WORDS.get(vid, 0)
    open(os.path.join(out, "transcript.txt"), "w", encoding="utf-8").write(" ".join(f"word{i}" for i in range(n)))
    json.dump({"id": vid, "title": f"title {vid}", "channel": "Archive Tales", "channel_url": CHAN["url"], "duration": 120 if vid == SEED else 600,
               "view_count": 1000, "upload_date": "20260915", "description": "", "chapters": []}, open(os.path.join(out, "meta.json"), "w"))
    open(os.path.join(out, "sub.en.vtt"), "w").write("WEBVTT\n")
    return out


def fake_session(*a, **k):
    CALLS["session"] += 1
    raise RuntimeError("a yt-dlp session opened (a YouTube call)")


def failing_session(*a, **k):
    """a pick YouTube will not give this PC (not dead, not a block): the session opens under the lock, then the format is refused"""
    yt_guard("fetch session")
    CALLS["session_fail"] += 1
    raise RuntimeError("ERROR: [youtube] lastVID0004: Requested format is not available")


def fake_yt_sources(*a, **k):
    CALLS["yt_sources"] += 1
    raise RuntimeError("a YouTube read of the Script Reaper")


CAT = {"name": "Archive Dive Format", "niche": "history", "length_min": 12, "words_per_minute": 150,
       "hook": {"type": "cold open on the mystery", "mechanics": "x", "template": "What if [PLACE] was never lost?"},
       "structure": [{"beat": "Cold open", "share_pct": 10}, {"beat": "The search", "share_pct": 60}, {"beat": "The reveal", "share_pct": 30}],
       "voice": {"tone": "calm, curious"}, "cta": "one story-tied line", "topic_ideas": [{"title": "The sunken library", "why": "x"}]}


def fake_claude(prompt, **k):
    CALLS["claude"] += 1
    CALLS["prompt"] = prompt
    return "```json\n" + json.dumps(CAT) + "\n```"


def fake_sound(src, out=None):
    CALLS["sound"] += 1
    os.makedirs(os.path.join(out, "stems", "htdemucs"), exist_ok=True)
    open(os.path.join(out, "voice.wav"), "wb").write(b"0")
    m = {"video": os.path.basename(src), "duration": 60.0, "cuts": [1.0, 5.0],
         "events": [{"t": 1.0, "kind": "whoosh", "on_cut": True}, {"t": 5.0, "kind": "hit", "on_cut": True}, {"t": 9.0, "kind": "whoosh", "on_cut": False}],
         "music": {"tempo": 120, "db_under_voice": -14.0}}
    json.dump(m, open(os.path.join(out, "sound_map.json"), "w"))
    return m


class FakeP:
    def __init__(self, pid):
        self.pid = pid


def fake_spawn(args, log, cwd, env):
    CALLS["spawn"].append(list(args))
    return FakeP(os.getpid())


REAL = {"spawn": CA._spawn, "download": linkdl.download}
CALLS.update(ytdlp=0, page=0)
import yt_dlp                                                           # noqa: E402  the safety net: ANY live YouTube call fails loudly


class _NoYouTube:
    def __init__(self, *a, **k):
        CALLS["ytdlp"] += 1
        raise RuntimeError("a yt-dlp session (a live YouTube call) in the selftest")


def _no_page(*a, **k):
    CALLS["page"] += 1
    raise RuntimeError("a YouTube page read in the selftest")


yt_dlp.YoutubeDL = _NoYouTube
_REAL_CHECK = NF._check_block


def _counted_check(*a, **k):
    CALLS["checks"] += 1
    return _REAL_CHECK(*a, **k)


NF._check_block = _counted_check
NF._page = NF._flat = _no_page
NF.fetch_channel, NF.metrics = fake_channel, fake_metrics
NF._vcache = lambda vid: {}
NF.video_info = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("a watch page read"))
linkdl.download = fake_download
RC._session = fake_session
SC.fetch = fake_sc_fetch
SC._yt_sources = fake_yt_sources
soundreap.analyse = fake_sound
CA._sound_model_here = lambda: True
headless.available = lambda ask=True: True
headless.run = fake_claude
CA._spawn = fake_spawn
CA.QUEUE_POLL_S = 0.2


def counts():
    return (len(CALLS["download"]), len(CALLS["transcript"]), CALLS["session"], CALLS["claude"], CALLS["channel"], CALLS["yt_sources"])


def window_refs(sid, n, vid, dur):
    """pre-placed windows of a pick (fetched by an earlier run): the plan's exact windows, short files"""
    wins = RC._windows(dur, RC._spec_of(RC.sampling(3), n), RC.sampling(3)["cap"])
    refs = []
    for k, (a, b) in enumerate(wins, 1):
        f = f"refs/v{n}_w{k}.mp4"
        os.makedirs(os.path.join(U.DIR, sid, "refs"), exist_ok=True)
        shutil.copy(CLIP, os.path.join(U.DIR, sid, *f.split("/")))
        refs.append({"file": f, "w": f"w{k}", "a": a, "b": b, "asked": [a, b], "dur": 8.0, "mb": 0.2})
    return {"n": n, "id": vid, "title": vid, "refs": refs, "meta": {"duration": dur, "chapters": [{"t": 0, "title": "a"}, {"t": 120, "title": "b"},
                                                                                                    {"t": 300, "title": "c"}]}, "fetched_by": "byte ranges"}


def analyzer_req(sid, url, n=3, kind=None, prior=True, **kw):
    """a V5 page request: channel + analysis new; prior = the other picks' windows fetched by an earlier run (only the video sent
    is new)"""
    r = req(sid, channel={"url": url, "n": n, "kind": kind}, analysis={"v": 1, "state": "new", "created": time.time(), "auto_name": True},
            name="Channel style", **kw)
    if prior:
        put(sid, "channel.json", {"id": sid, "kind": "long", "n": n, "picks": [window_refs(sid, 2, B, 600), window_refs(sid, 3, C, 540)]})
    return r


# ============================================================================================ 1. states + the unlock
def s1():
    print("1. the states and the unlock")
    req("zz_st", channel={"url": "https://www.youtube.com/@x", "n": 3, "kind": None}, analysis={"v": 1, "state": "new"})
    r = rj("zz_st")
    ok(CA.state_of(r) == "new" and CA.state_of(dict(r, analysis=None)) is None, "no analysis = None (today's flow); state new")
    ok(CA.state_of(dict(r, analysis={"state": "analyzing", "pid": os.getpid(), "started": time.time()})) == "analyzing",
       "analyzing with a live pid")
    ok(CA.state_of(dict(r, analysis={"state": "analyzing", "pid": 999999, "started": time.time()})) == "stopped",
       "analyzing with a dead pid and no lock = stopped")
    ok(CA.state_of(dict(r, analysis={"state": "analyzing", "pid": os.getpid(), "started": time.time() - 7 * 3600})) == "stopped",
       "a pid older than 6 h is a reused one: stopped")
    ok(CA.state_of(dict(r, analysis={"state": "analyzed"})) == "analyzed" and CA.state_of(dict(r, status="running", analysis={"state": "analyzed"})) == "reaping"
       and CA.state_of(dict(r, status="ready", analysis={"state": "analyzed"})) == "done"
       and CA.state_of(dict(r, status="error", analysis={"state": "analyzed"})) == "error",
       "analyzed / reaping (status running only) / done / a step-2 error")
    ok(CA.state_of(dict(r, status="error", stage="download", analysis={"state": "new"})) == "stopped",
       "a failed download before the report = step 1 stopped (never the step-2 error that would open the gate)")
    c_, o_ = run("start", "zz_st")
    ok(c_ == 1 and "ANALYZE FIRST" in o_ and "python -m app.reaper analyze zz_st" in o_ and rj("zz_st")["status"] == "waiting",
       "start of a request with no report: exit 1, ANALYZE FIRST + app.reaper analyze <id>, nothing changed")
    c_, o_ = run("set", "zz_st", "analyse", "10", "x")
    ok(c_ == 1 and "ANALYZE FIRST" in o_, "set: refused the same way")
    _, o_ = run("show", "zz_st")
    ok("ANALYZE FIRST" in o_ and "PRECISION PROTOCOL" not in o_ and "[plan]" in o_ and "CHANNEL REQUEST" not in o_,
       "show of a gated request: ANALYZE FIRST + its [plan], then stops (no precision flow, no CHANNEL REQUEST next lines)")
    rr = rj("zz_st"); rr["analysis"].update(state="analyzing", pid=os.getpid(), started=time.time(), plan=CA.CHANNEL_PLAN, done=["pick"],
                                             step="own"); put("zz_st", "request.json", rr)
    c_, o_ = run("start", "zz_st")
    ok(c_ == 1 and "still running" in o_ and "step 2 of 7" in o_ and "never a 2nd analysis" in o_, "running: step k of n, wait - never a 2nd analysis")
    rr["analysis"].update(state="stopped", pid=None, error_code="no_videos", error="no usable long video on this channel", error_step="pick")
    put("zz_st", "request.json", rr)
    _, o_ = run("start", "zz_st")
    ok("cannot help" in o_ and "another channel" in o_ and "in a loop" in o_, "a no_videos stop: ask for another channel, never a loop")
    req("zz_legacy", channel={"url": "https://www.youtube.com/@legacy", "n": 3, "kind": None})
    c_, o_ = run("start", "zz_legacy")
    ok(c_ == 0 and rj("zz_legacy")["status"] == "running" and "ANALYZE" not in o_, "a request made before V5 (no analysis) starts as before (a control)")
    _, o_ = run("show", "zz_legacy")
    ok("ANALYZE FIRST" not in o_ and "CHANNEL ANALYZER" not in o_ and "PRECISION PROTOCOL" in o_, "...and its show has no analyzer text (a control)")
    req("zz_stick", format="stickman", stickman={"aspect": "16:9"}, analysis={"v": 1, "state": "new"})
    ok(CA.gate(rj("zz_stick")) is None, "a stickman look with an analysis key is never gated (its own studio)")
    rows = [dict(rj("zz_st"), analysis={"state": "new"}), dict(rj("zz_st"), id="x", analysis={"state": "analyzed"})]
    ok(CA.list_suffix(rows[0]).strip().startswith("[Channel Analyzer: ANALYZE FIRST") and "ANALYZED - research/REPORT.md" in CA.list_suffix(rows[1]),
       "list suffixes: ANALYZE FIRST / ANALYZED")
    rr["analysis"].update(state="new", error=None, error_code=None); put("zz_st", "request.json", rr)
    rl = rj("zz_legacy"); rl["status"] = "waiting"; put("zz_legacy", "request.json", rl)
    _, o_ = run("list")
    ok(o_.index("zz_legacy") < o_.index("zz_st"), "list: a waiting request Claude can reap comes before one still in step 1")


# ============================================================================================ 2. step 1 on a video link
SID = "zz_chan"


def s2():
    print("2. step 1 on a video link: own once, the windows cut, one transcript a video, the report")
    analyzer_req(SID, f"https://www.youtube.com/watch?v={SEED}")
    c0 = counts()
    t0 = time.time()
    code, out = out_of(CA.run, SID)
    print(f"     (step 1 ran in {time.time() - t0:.0f} s)", flush=True)
    r = rj(SID)
    a = r.get("analysis") or {}
    ok(code == 0 and a.get("state") == "analyzed" and CA.state_of(r) == "analyzed", f"the run ends ANALYZED (exit {code}) {out[-300:]!r}")
    ok(a.get("plan") == ["pick", "own", "fetch", "scripts", "analyze", "study", "report"] and a.get("done") == a.get("plan"),
       f"the plan in order, every step done {a.get('done')}")
    ok(CA.progress(r) == (100, 0) and r.get("detail", "").startswith("Channel analyzed - your report is ready"), "the bar at 100 %, the detail line")
    ok(len(CALLS["download"]) - c0[0] == 1 and CALLS["download"][-1][0].endswith(SEED) and CALLS["download"][-1][1] == 1080,
       "the video sent is downloaded ONCE, whole, at <= 1080p as before V5 (own: zoom / sheets measure type sizes on it)")
    ch = RC._cj(SID)
    v1 = next(p for p in ch["picks"] if p["id"] == SEED)
    ok(v1.get("fetched_by") == "cut from the whole video on this PC" and len(v1.get("refs") or []) == 2
       and all(os.path.exists(os.path.join(U.DIR, SID, x["file"])) for x in v1["refs"]),
       "its windows are CUT from that file (fetched_by), 2 windows on disk")
    ok([c_["title"] for c_ in (v1.get("meta") or {}).get("chapters") or []] == ["Intro", "The dive", "The end"]
       and (r.get("sent_video") or {}).get("info", {}).get("duration") == 120,
       "the cut windows' meta comes from the page the download read (chapters, length - no 2nd read)")
    ok(CALLS["session"] == c0[2] == 0, "no yt-dlp session ever opened (the other picks were here already)")
    ok(sorted(CALLS["transcript"][c0[1]:]) == sorted([SEED, B, C]), f"one transcript read per picked video {CALLS['transcript'][c0[1]:]}")
    ok(CALLS["channel"] - c0[4] == 1, "the channel list read once (the Niche Finder's, a fake)")
    rep = rj(SID, "research/REPORT.json") or {}
    ok(all(k in rep for k in ("source", "look", "edit", "pacing", "script", "graphics", "copy", "needs", "sheets", "warnings", "sig")),
       f"REPORT.json has every field {sorted(rep)}")
    ok(rep["source"]["n"] == 3 and rep["source"]["picks"][0]["seed"] and rep["source"]["picks"][0]["url"] == f"https://www.youtube.com/watch?v={SEED}",
       "...the source: 3 videos, the one sent first, a link built from its id")
    ok(rep["edit"]["transitions"] and rep["edit"]["camera"] and rep["pacing"]["median"] and (rep["pacing"]["chapters"] or {}).get("videos") == 3,
       "...the edit (transitions, camera) and the pacing (shot length, chapters of 3 videos) are measured numbers")
    ok((rep["edit"]["sound"] or {}).get("per_min") == 3.0 and rep["edit"]["sound"]["bpm"] == 120 and rep["edit"]["sound"]["db_under"] == 14.0
       and "14 dB under the voice" in open(os.path.join(U.DIR, SID, "research", "REPORT.md"), encoding="utf-8").read(),
       "...the sound map (after ANALYZED, then the report again); the music 14 dB UNDER the voice (never '-14 dB under')")
    ra = r.get("analysis") or {}
    pa = CA._post(SID)
    ok("script" not in ra and "sound" not in ra and (pa.get("script") or {}).get("rid") and (pa.get("sound") or {}).get("state") == "done"
       and pa.get("finished") and not pa.get("pid"),
       "after the report nothing goes into request.json: their sound + script format live in research/analyzer.json (finished)")
    ok(rep["needs"][0] == "brand" and rep["needs"][-1] == "recordings" and {"k": "never"} in rep["copy"], "...needs: brand first, recordings last; never copied")
    ok((rep["script"]["measured"] or {}).get("captions") == 3 and rep["look"]["type"] == "off", "...captions of 3 videos; the look not measured (no model)")
    md = open(os.path.join(U.DIR, SID, "research", "REPORT.md"), encoding="utf-8").read()
    ok(all(h in md for h in ("# Channel report", "## In short (tell the member this)", "## How they edit", "## Pacing", "## Script format",
                             "## Graphics they bring back", "## What we'll copy", "## What needs your files (all optional)", "## The videos studied",
                             "## Contact sheets")) and "never their logo, name, music or footage" in md, "REPORT.md: every section, the never-copied line")
    lines = CA.chat_lines(rep)
    ok(1 <= len(lines) <= 8 and lines[-1].startswith("Next: press Reap this style") and all(x in md for x in lines),
       "the CHAT lines = REPORT.md's In short (one generator), <= 8")
    snd = os.path.join(U.DIR, SID, "research", "sound")
    ok(not glob.glob(os.path.join(snd, "*", "*.wav")) and not glob.glob(os.path.join(snd, "*", "stems")) and len(glob.glob(os.path.join(snd, "*", "sound_map.json"))) == 2,
       "sound: only sound_map.json stays (the wavs + stems deleted), 2 videos")
    v = CA.view(SID)
    ok(v and v["state"] == "analyzed" and v["can_reap"] and v["cmd"] == f"reap my style {SID}" and v["report"] and v["steps"][0]["state"] == "done"
       and set(v) >= {"id", "name", "state", "kind", "steps", "pct", "eta_min", "detail", "error", "error_step", "running", "report", "script",
                      "look", "can_reap", "reap_why", "cmd", "status", "pct_reap", "stage", "format", "preview"},
       "view(): the page's JSON shape, Reap this style unlocked")
    ok(r.get("name") == "Archive Tales style", "the auto name: the channel's own name after the pick (the id stays)")


# ============================================================================================ 3. no double work
def s3():
    print("3. no double work: a 2nd run, the step-2 commands, the refusals")
    c0 = counts()
    code, out = out_of(CA.run, SID)
    ok(code == 0 and counts()[:4] == c0[:4], f"a 2nd run: 0 downloads, 0 transcripts, 0 sessions, 0 Claude calls {counts()} vs {c0}")
    ok(all(x in out for x in ("[pick] already picked", "already here whole", "[fetch] already here", "[scripts] already read",
                              "already analysed", "already studied")), "...and it says so for every step")
    c1 = counts()
    for cmd in (["start", SID], ["show", SID], ["own", SID], ["study", SID]):
        run(*cmd)
    out_of(RC.main, ["fetch", SID])
    out_of(RC.main, ["analyze", SID])
    ok(counts()[:3] == c1[:3], "step 2's start / show / own / study + reapchannel fetch / analyze: 0 downloads, 0 calls")
    rr = rj(SID); rr["status"] = "waiting"; put(SID, "request.json", rr)
    c_, o_ = out_of(RC.main, ["pick", SID])
    ok(c_ != 0 and "was picked and analysed by the Channel Analyzer" in o_ and "--again" in o_ and counts()[4] == c1[4],
       "reapchannel pick of an analysed request: refused before any Niche Finder call")
    c_, o_ = out_of(RC.main, ["fetch", SID, "--full"])
    ok(c_ != 0 and "--full / --windows / --cap would delete its windows" in o_, "fetch --full: refused")
    c_, o_ = out_of(RC.main, ["analyze", SID, "--force"])
    ok(c_ != 0 and "redoes the whole analysis" in o_, "analyze --force: refused")
    sv = json.dumps(RC._cj(SID))
    c_, o_ = out_of(RC.main, ["pick", SID, "--again"])
    ok(c_ == 0 and counts()[4] == c1[4] + 1, "pick --again: allowed on purpose (a control)")
    RC._save_cj(SID, json.loads(sv))


# ============================================================================================ 4. the script format
def s4():
    print("4. their script format: held, saved, one Claude call")
    rid = (CA._post(SID).get("script") or {}).get("rid")
    q = json.load(open(SC.D("requests", f"{rid}.json"), encoding="utf-8")) if rid else {}
    ok(q.get("analyzer") == SID and q.get("kind") == "catalog" and q["args"].get("url", "").endswith(SEED) and q["args"].get("videos") == f"{B},{C}",
       f"one Script Reaper catalogue request tagged analyzer, videos= = the other picks {q.get('args')}")
    ok(CALLS["claude"] == 1 and CALLS["yt_sources"] == 0 and "OTHER VIDEOS FROM THE SAME CHANNEL" in CALLS.get("prompt", ""),
       "ONE Claude call; its prompt read the cached scripts only (0 YouTube reads)")
    cid = (q.get("result") or {}).get("catalog")
    cat = json.load(open(SC.D("catalogs", cid, "catalog.json"), encoding="utf-8")) if cid else {}
    ok(cat.get("held_by") == SID and not any(c_["id"] == cid for c_ in SC.catalogs()), "catalog.json held_by the style: off the formats list")
    from app import server
    cl = server.app.test_client()
    j = cl.get("/api/scripts").get_json() or {}
    ok(not any(c_.get("id") == cid for c_ in j.get("catalogs") or []) and not any(x.get("analyzer") for x in j.get("requests") or []),
       "GET /api/scripts: neither the held format nor its request")
    ok(CA.view(SID)["script"]["state"] == "written", "the card's script state: written (Save unlocks)")
    res = cl.post(f"/api/reapchannel/{SID}/format", headers={"Origin": "http://localhost"})
    jj = res.get_json() or {}
    cat2 = json.load(open(SC.D("catalogs", cid, "catalog.json"), encoding="utf-8"))
    ok(res.status_code == 200 and jj.get("cid") == cid and jj.get("name") == "Archive Dive Format" and "held_by" not in cat2
       and any(c_["id"] == cid for c_ in SC.catalogs()) and CA.view(SID)["script"]["state"] == "saved",
       "POST /format: Save their script format - released, listed, state saved")
    out_of(CA.run, SID)
    ok(CALLS["claude"] == 1 and (CA._post(SID).get("script") or {}).get("rid") == rid, "a rerun reuses the request: still ONE Claude call")
    sid = "zz_nocap"
    analyzer_req(sid, f"https://www.youtube.com/watch?v={SEED}", prior=True)
    sv = dict(WORDS)
    WORDS.update({SEED: 0, B: 0, C: 0})
    for v_ in (SEED, B, C):
        shutil.rmtree(SC.D("sources", v_), ignore_errors=True)
    out_of(CA.run, sid)
    WORDS.update(sv)
    ok(CA.script_state(rj(sid))[0] == "no_captions" and CALLS["claude"] == 1, "no captions on their videos: no_captions, no Claude call")
    cu = "https://www.youtube.com/channel/UCshortschan00000000000"         # a Shorts format's length rule: the cache, never the Shorts tab
    SC.channel_shorts_from_cache(cu, [{"id": "shortAAAA01", "title": "a", "views": 900000, "s": 41}, {"id": "shortAAAA02", "title": "b",
                                                                                                      "views": 1000, "s": 30}])
    c_ = SC.channel_short_outliers(cu)
    SC.channel_shorts_from_cache("https://www.youtube.com/channel/UCnoshorts0000000000000", [])
    e_ = SC.channel_short_outliers("https://www.youtube.com/channel/UCnoshorts0000000000000")
    ok(c_["outliers"][0]["id"] == "shortAAAA01" and c_["outliers"][0]["s"] == 41 and e_.get("outliers") == [] and CALLS["ytdlp"] == 0,
       "a Shorts format: the channel's Shorts pre-seeded from the Niche Finder cache (an empty list too) - 0 YouTube calls")
    for v_ in (SEED, B, C):                                              # (the other sections read the real scripts again)
        shutil.rmtree(SC.D("sources", v_), ignore_errors=True)
    for v_ in (SEED, B, C):
        fake_sc_fetch(f"https://www.youtube.com/watch?v={v_}", with_channel=False, _seed=True)


# ============================================================================================ 5. drawn routing
def stand_in(cartoon):
    def f(res, F, cache=None, tag="analyze"):
        n, ng, nf = len(F), len(RC.GRAPHIC_P), len(RC.FOOTAGE_P)
        PR = np.full((n, ng + nf), 0.001)
        PR[:, ng] = 0.5
        return np.zeros((n, 8), "float32"), PR, np.full(n, 0.01), np.full(n, cartoon)
    return f


def s5():
    print("5. drawn routing: measured, honoured, never a 2nd download")
    sid = "zz_up_drawn"
    os.makedirs(os.path.join(U.DIR, sid, "ref"), exist_ok=True)
    shutil.copy(CLIP, os.path.join(U.DIR, sid, "ref", "my_video.mp4"))
    req(sid, files=["ref/my_video.mp4"], analysis={"v": 1, "state": "new", "created": time.time()})
    sv = (RC._siglip_probs, RC._model_off, RC._gpu_busy)
    RC._siglip_probs, RC._model_off, RC._gpu_busy = stand_in(0.85), (lambda: ""), (lambda: False)
    try:
        code, out = out_of(CA.run, sid)
    finally:
        RC._siglip_probs, RC._model_off, RC._gpu_busy = sv
    d = rj(sid, "research/drawn.json") or {}
    rep = rj(sid, "research/REPORT.json") or {}
    ok(code == 0 and (rj(sid)["analysis"]["plan"] == ["study", "report"]) and d.get("verdict") == "drawn" and d.get("by") == "sample",
       f"an upload: study + report; its sample measured drawn under the runner's own lock (stand-in .85) {d.get('verdict')}")
    ok(rep["look"]["type"] == "drawn" and rep["look"]["route"] == "stickman" and rep["graphics"] is None
       and not any(x["k"] == "graphics" for x in rep["copy"]) and CA.script_state(rj(sid))[0] == "upload",
       "REPORT look drawn -> stickman; an upload's graphics are not measured (never 'no graphic comes back'); script: upload")
    sid = "zz_ch_drawn"
    analyzer_req(sid, f"https://www.youtube.com/watch?v={SEED}")
    put(sid, "research/drawn.json", {"verdict": "drawn", "share": 0.82, "mean": 0.73, "three": 0.04, "by": "analyze",
                                       "per_video": {"1": {"share": 0.8, "mean": 0.7}, "2": {"share": 0.85, "mean": 0.75}, "3": {"share": 0.81, "mean": 0.7}}})
    code, out = out_of(CA.run, sid)
    a = rj(sid)["analysis"]
    ok(code == 0 and "study" not in a["plan"] and not os.path.isdir(os.path.join(U.DIR, sid, "research", "study")),
       f"a channel measured drawn: no shot study in step 1 (the drawn look is its path) {a['plan']}")
    ok(rj(sid, "research/REPORT.json")["look"]["route"] == "stickman" and rj(sid).get("format") is None,
       "REPORT route stickman, the request format unchanged by the analyzer (a control)")
    _, o_ = run("show", sid)
    ok("CHANNEL ANALYZER - analyzed" in o_ and "study (dropped: measured drawn" in o_ and o_.index("CHANNEL ANALYZER") < o_.index("DRAWN CHANNEL")
       < o_.index("PRECISION PROTOCOL"), "show: CHANNEL ANALYZER (study dropped: drawn) -> DRAWN CHANNEL -> the precision flow")
    c0 = counts()
    c_, o_ = run("drawn", sid)
    ok(c_ == 0 and rj(sid).get("format") == "stickman" and os.path.exists(os.path.join(U.DIR, sid, "research", "REPORT.json"))
       and CA.gate(rj(sid)) is None and counts()[:3] == c0[:3], "app.reaper drawn: a stickman look, REPORT + windows kept, no gate, 0 calls")
    c_, o_ = run("start", sid)
    ok(c_ == 0 and rj(sid)["status"] == "running", "...and start works")
    _, o_ = run("show", SID)
    ok("CHANNEL ANALYZER - analyzed" in o_ and "DRAWN CHANNEL" not in o_ and os.path.isdir(os.path.join(U.DIR, SID, "research", "study")),
       "a footage channel (not measured): studied, no drawn block (a control)")


# ============================================================================================ 6. the server + the runner's life
def s6():
    print("6. the server: analyze=1, never twice, reuse, the opt-in, the stop reasons, a real spawn")
    from app import server
    cl = server.app.test_client()
    H = {"Origin": "http://localhost"}
    del CALLS["spawn"][:]
    c0 = counts()
    res = cl.post("/api/reaper", data={"analyze": "1", "channel": "https://www.youtube.com/@newchan", "n": "4", "name": ""}, headers=H)
    j = res.get_json() or {}
    r = rj(j.get("id") or "-") or {}
    ok(res.status_code == 200 and (r.get("analysis") or {}).get("state") == "analyzing" and r["channel"]["n"] == 4 and len(CALLS["spawn"]) == 1
       and CALLS["spawn"][0][-3:] == ["analyze", j["id"], "--here"] and counts()[:2] == c0[:2] and r.get("status") == "waiting",
       f"POST /api/reaper analyze=1 (a channel): analyzing, spawned once, no download in the server {CALLS['spawn']}")
    ok(r.get("name") == "newchan style" and r["analysis"].get("auto_name"), "an empty name: the @handle's (the channel's own after the pick)")
    res2 = cl.post("/api/reaper", data={"analyze": "1", "channel": "https://www.youtube.com/@newchan", "n": "4"}, headers=H)
    ok(res2.status_code == 200 and (res2.get_json() or {}).get("id") == j["id"] and len(CALLS["spawn"]) == 1,
       "the same channel again: the same request (its card), never a 2nd spawn")
    res3 = cl.post(f"/api/reapchannel/{j['id']}/analyze", headers=H, json={})
    ok(res3.status_code == 200 and len(CALLS["spawn"]) == 1 and (res3.get_json() or {}).get("state") == "analyzing", "/analyze while running: no 2nd spawn")
    v = cl.get(f"/api/reapchannel/{j['id']}/analysis").get_json() or {}
    ok(v.get("state") == "analyzing" and not v.get("can_reap") and v.get("reap_why") == "running", "/analysis: running, Reap this style locked")
    lst = cl.get("/api/reaper").get_json() or []
    ok(any(x["id"] == j["id"] and x.get("astate") == "analyzing" for x in lst) and any(x["id"] == SID and x.get("astate") == "analyzed" for x in lst),
       "/api/reaper carries astate for the cards")
    res = cl.post("/api/reaper", data={"analyze": "1", "link": f"https://www.youtube.com/watch?v=abcdefghijk", "name": "One video"}, headers=H)
    r = rj((res.get_json() or {}).get("id") or "-") or {}
    ok(res.status_code == 200 and r.get("channel", {}).get("url", "").endswith("abcdefghijk") and r["channel"]["n"] == 3 and not r.get("url")
       and len(CALLS["download"]) == c0[0], "a YouTube video link = its channel, n 3; never a whole download in the server")
    linkdl_dl = U.download_ref
    U.download_ref = lambda sid, url=None: True
    try:
        res = cl.post("/api/reaper", data={"analyze": "1", "link": "https://www.tiktok.com/@a/video/123", "name": "Tik"}, headers=H)
    finally:
        U.download_ref = linkdl_dl
    r = rj((res.get_json() or {}).get("id") or "-") or {}
    ok(res.status_code == 200 and r.get("status") == "downloading" and r.get("url", "").startswith("https://www.tiktok.com") and CA.kind_of(r) == "link"
       and CA.plan_of(r) == ["download", "study", "report"], "another site's link: today's download path + the analysis (download, study, report)")
    res = cl.post("/api/reaper", data={"analyze": "1", "video": (open(CLIP, "rb"), "mine.mp4")}, headers=H, content_type="multipart/form-data")
    r = rj((res.get_json() or {}).get("id") or "-") or {}
    ok(res.status_code == 200 and CA.kind_of(r) == "upload" and CA.plan_of(r) == ["study", "report"] and r.get("name") == "mine style",
       "an upload: the upload plan")
    res = cl.post("/api/reaper", data={"analyze": "1", "channel": "https://www.youtube.com/@x", "format": "stickman"}, headers=H)
    ok(res.status_code == 400 and "catalog styles" in (res.get_json() or {}).get("error", ""), "format=stickman + analyze: 400")
    # the console: the same flow
    n0 = len(CALLS["spawn"])
    c_, o_ = out_of(CA.cli, ["analyze", "https://www.youtube.com/@newchan", "--niche", "ancient history"])
    ok(c_ == 0 and "using the request already made for this link" in o_ and len(CALLS["spawn"]) == n0 and rj(j["id"])["niche"] == "ancient history",
       "the console: analyze <link> of a channel being analyzed reuses its request (never a 2nd spawn); --niche is saved")
    req("zz_done_style", status="ready", stage="done", pct=100, name="Done style", channel={"url": "https://www.youtube.com/@donechan", "n": 3, "kind": "long"})
    c_, o_ = out_of(CA.cli, ["analyze", "https://www.youtube.com/@donechan"])
    nid = re.search(r"new Video Reaper request (\S+)", o_)
    ok(c_ == 0 and nid and nid.group(1) != "zz_done_style" and rj("zz_done_style")["status"] == "ready" and len(CALLS["spawn"]) == n0 + 1,
       "a FINISHED style of that channel stays as it is: analyze <link> makes a new request (never a dead end)")
    c_, o_ = out_of(CA.cli, ["analyze", "https://www.tiktok.com/@a/video/1"])
    ok(c_ == 2 and "YouTube" in o_, "the console's analyze takes YouTube links / ids (another site: the Video Reaper tab) - exit 2")
    t0 = time.time()
    c_, o_ = out_of(CA.cli, ["report", SID, "--wait"])
    ok(c_ == 0 and "CHAT:" in o_ and f"#reap:{SID}" in o_ and "REPORT.md" in o_ and time.time() - t0 < 10,
       "report <id> --wait of an analysed request: its CHAT lines + REPORT.md + the page link at once (exit 0)")
    rs = rj("zz_st"); rs["analysis"].update(state="stopped", error="[fetch] paused: only 3.1 GB free on this disk", error_code="disk",
                                            error_step="fetch", pid=None); put("zz_st", "request.json", rs)
    c_, o_ = out_of(CA.cli, ["report", "zz_st"])
    ok(c_ == 1 and "it stopped at fetch" in o_ and "python -m app.reaper analyze zz_st carries on" in o_, "report of a stopped request: exit 1, "
                                                                                                          "why + the command that carries on")
    c_, o_ = out_of(CA.cli, ["save-format", SID])
    ok(c_ == 0 and "Archive Dive Format" in o_, "save-format <id>: the format is in the member's Script Reaper formats")
    c_, o_ = run("analyze", SID)
    ok(c_ == 0 and "CHAT:" in o_, "python -m app.reaper analyze <analysed id>: prints its report (no new run)")
    # the opt-in of an old request (its card's Analyze first) - an old one-video YouTube link request becomes its channel request
    os.makedirs(os.path.join(U.DIR, "zz_old_link", "ref"), exist_ok=True)
    shutil.copy(VID, os.path.join(U.DIR, "zz_old_link", "ref", "ref.mp4"))
    req("zz_old_link", url=f"https://www.youtube.com/watch?v={SEED}", files=["ref/ref.mp4"], source={"url": f"https://www.youtube.com/watch?v={SEED}", "duration": 120})
    lst = cl.get("/api/reaper").get_json() or []
    ok(next(x for x in lst if x["id"] == "zz_old_link").get("can_analyze"), "an old waiting request: its card offers Analyze first (recommended)")
    n0 = len(CALLS["spawn"])
    res = cl.post("/api/reapchannel/zz_old_link/analyze", headers=H, json={})
    r = rj("zz_old_link")
    ok(res.status_code == 200 and r["channel"]["url"].endswith(SEED) and r["analysis"]["state"] == "analyzing" and len(CALLS["spawn"]) == n0 + 1,
       "POST /analyze opts it in: the channel request of its video, step 1 started")
    put("zz_old_link", "channel.json", {"id": "zz_old_link", "kind": "long", "n": 3,
                                       "picks": [dict(window_refs("zz_old_link", 2, B, 600)), dict(window_refs("zz_old_link", 3, C, 540))]})
    r["analysis"]["state"] = "new"; r["analysis"]["pid"] = None; put("zz_old_link", "request.json", r)
    c1 = counts()
    out_of(CA.run, "zz_old_link")
    v1 = next(p for p in RC._cj("zz_old_link")["picks"] if p["id"] == SEED)
    ok(v1.get("fetched_by") == "cut from the whole video on this PC" and counts()[0] == c1[0] and counts()[2] == 0,
       "...its windows are cut from its ref/ref.mp4: 0 downloads, 0 sessions")
    rl = rj("zz_legacy"); rl["status"] = "running"; put("zz_legacy", "request.json", rl)
    ok(cl.post("/api/reapchannel/zz_legacy/analyze", headers=H, json={}).status_code == 409 and "analysis" not in rj("zz_legacy"),
       "a request being reaped (running): no opt-in, nothing written")
    # the image route
    sh = os.path.join(U.DIR, SID, "research", "v1", "w1_sheet_01.jpg")
    ok(cl.get(f"/api/reapchannel/{SID}/img/v1/w1_sheet_01.jpg").status_code == (200 if os.path.exists(sh) else 404)
       and os.path.exists(sh), "the image route serves a window's contact sheet")
    ok(cl.get(f"/api/reapchannel/{SID}/img/../request.json").status_code == 404 and cl.get(f"/api/reapchannel/{SID}/img/x/../../a.jpg").status_code == 404,
       "...and refuses ../")
    # the stop reasons: a block (until), not retryable codes, a dead runner
    sid = "zz_block"
    analyzer_req(sid, "https://www.youtube.com/@blocked")
    json.dump({"at": time.time(), "why": "Sign in to confirm you're not a bot", "pid": 1}, open(NF.BLOCK_FILE, "w"))
    try:
        e_ = None
        try:
            CA.start(sid)
        except CA.CAError as ex:
            e_ = ex
        v = CA.view(sid)
        ok(e_ is not None and e_.code == "blocked" and v["error_code"] == "blocked" and v["until"] and not v["retry"],
           "a YouTube block: start refused (blocked), the card says until when, Analyze again waits")
        up = "zz_up_block"
        os.makedirs(os.path.join(U.DIR, up, "ref"), exist_ok=True)
        shutil.copy(CLIP, os.path.join(U.DIR, up, "ref", "a.mp4"))
        req(up, files=["ref/a.mp4"], analysis={"v": 1, "state": "new"})
        n0 = len(CALLS["spawn"])
        ok(CA.start(up)["state"] == "analyzing" and len(CALLS["spawn"]) == n0 + 1, "...an upload is local: it starts during a block")
    finally:
        os.remove(NF.BLOCK_FILE)
    rr = rj(sid); rr["analysis"].update(state="stopped", error_code="not_found", error="Could not find that channel", until=None)
    put(sid, "request.json", rr)
    ok(not CA.view(sid)["retry"] and "cannot help" in CA.gate(rj(sid)), "not_found: not retryable (the page asks for another channel)")
    sid = "zz_dead"
    analyzer_req(sid, "https://www.youtube.com/@dead")
    rr = rj(sid); rr["analysis"].update(state="analyzing", pid=999999, started=time.time(), resumes=0); put(sid, "request.json", rr)
    ok(CA.view(sid)["state"] == "stopped" and "restarted while it ran" in CA.gate(rj(sid)), "a runner that died: stopped, says the PC restarted")
    os.environ.pop("YTA_NO_ANALYZER_RESUME", None)
    try:
        n0 = len(CALLS["spawn"])
        got = CA.resume_dead()
        rr = rj(sid); rr["analysis"].update(state="analyzing", pid=999999); put(sid, "request.json", rr)
        CA.resume_dead()
        rr = rj(sid); rr["analysis"].update(state="analyzing", pid=999999); put(sid, "request.json", rr)
        CA.resume_dead()
    finally:
        os.environ["YTA_NO_ANALYZER_RESUME"] = "1"
    ok(sid in got and sum(1 for c_ in CALLS["spawn"][n0:] if sid in c_) == 2 and rj(sid)["analysis"]["resumes"] == 2,
       "the studio's start restarts a dead runner by itself - at most twice")
    # one REAL detached spawn of a WHOLE step 1 (the Windows detach - its .venv launcher's pid is not the runner's -, cwd, env, the -m
    # path, the log under research/): an upload (study + report, no YouTube), Demucs off (YTA_NO_SOUNDREAP, inherited)
    sid = "zz_spawn"
    os.makedirs(os.path.join(U.DIR, sid, "ref"), exist_ok=True)
    shutil.copy(CLIP, os.path.join(U.DIR, sid, "ref", "sent.mp4"))
    req(sid, files=["ref/sent.mp4"], analysis={"v": 1, "state": "new", "created": time.time()})
    CA._spawn = REAL["spawn"]
    os.environ["YTA_NO_SOUNDREAP"] = "1"
    try:
        v0 = CA.start(sid)
    finally:
        CA._spawn = fake_spawn
        os.environ.pop("YTA_NO_SOUNDREAP", None)                         # (the runner has its own copy of the environment)
    t0 = time.time()
    while time.time() - t0 < 150 and (CA.state_of(rj(sid)) == "analyzing" or CA._post_alive(CA._post(sid))
                                      or not CA._post(sid).get("finished")):
        time.sleep(1)
    log = os.path.join(U.DIR, sid, "research", "analyzer.log")
    lg = open(log, encoding="utf-8", errors="replace").read() if os.path.exists(log) else "no log"
    ok(v0["state"] == "analyzing" and (rj(sid).get("analysis") or {}).get("state") == "analyzed"
       and os.path.exists(os.path.join(U.DIR, sid, "research", "REPORT.json")) and "already runs" not in lg and "ANALYZED" in lg,
       f"a REAL detached runner of a whole step 1 ran it to ANALYZED (the run token: never 'already runs' for its own launcher's pid) "
       f"({time.time() - t0:.0f} s) {lg[-400:]!r}")
    a_ = rj(sid)["analysis"]
    ok(a_.get("run") and a_.get("done") == ["study", "report"] and (CA._post(sid).get("sound") or {}).get("why") == "switched off for this run",
       "...its run token kept, the steps done, its sound off for this run (no Demucs in a selftest)")


# ============================================================================================ 7. the page
def s7():
    print("7. the page: one path, the estimate, the rules")
    idx = open(os.path.join(ROOT, "app", "static", "index.html"), encoding="utf-8").read()
    i_r = idx.find('<div id="pReap"')
    sec = idx[i_r:idx.find('<div id="pPod"')]
    ok(sec.find('id="rnotes"') < sec.find('class="effbox"') < sec.find('class="rulesbox"') < sec.find('id="rgo"')
       and sec.find('class="rperfect"') < sec.find('id="rgo"') and 'data-i18n="idx.reap.an.go"' in sec,
       "#rgo = Analyze the channel, after the options (rnotes -> effort -> rules) and the How-to card")
    ok(re.search(r'id="rreap"[^>]*disabled', sec) and re.search(r'id="rsavefmt"[^>]*disabled', sec) and 'id="rlink"' not in sec and 'id="rone"' not in sec,
       "#rreap / #rsavefmt disabled in the markup; no one-video slider box any more")
    js = idx[idx.find("/* ---------------- video reaper (V5"):idx.find("/* ---------------- podcast reaper")]
    ok("/analysis\"" in js and "fd.append(\"analyze\",\"1\")" in js and 'EffortPick.add(fd,"reaper")' in js and idx.count("EffortPick.chip(") == 2,
       "the card polls /analysis; Analyze posts analyze=1 + the effort; one effort chip per list (2 in the page)")
    ok(not re.search(r"\b(confirm|alert|prompt)\(", re.sub(r"/\*.*?\*/", "", js, flags=re.S)), "no confirm() / alert() / prompt()")
    css = idx[idx.find("/* V5 Channel Analyzer"):idx.find("/* end V5 Channel Analyzer */")]
    ok(css and not re.search(r"(?<![\w-])(left|right)\s*:", css) and not re.search(r"(margin|padding|border)-(left|right)", css),
       "the new CSS: logical properties only (Arabic mirrors)")
    cols = re.findall(r"#[0-9a-fA-F]{3,8}\b", re.sub(r"var\(--[\w-]+,#[0-9a-fA-F]{3,8}\)", "", css))
    ok(not cols, f"...every colour a token with its classic fallback {cols[:4]}")
    ok("RGOOD(" in js and "/^#[0-9a-fA-F]{6}$/" in js and "https://www.youtube.com/watch?v=${q.id}" in js and "/^[\\w-]{11}$/" in js,
       "swatches are validated hex data; video links built from a validated 11-char id")
    ok('if(h.startsWith("reap:")){page("reap");return rsel(' in idx and 'else if(h.startsWith("reap:")){page("reap");rsel(' in idx
       and 'history.replaceState(null,"",RSEL?"#reap:"' in js, "#reap:<id> opens that card (a link, a reload) and stays in the address")
    ok('!["new","analyzing","stopped"].includes(r.astate)' in idx, "the Clipping Farm's train list: no reap command during step 1")
    node = shutil.which("node")
    if node:
        src = (re.search(r"(?m)^const rhe=[^\n]*", js).group(0).split("   //")[0] + "\n"
               + re.search(r"(?ms)^function rEst\(.*?\n.*?\}\n", js).group(0)
               + re.search(r"(?ms)^function anEst\(.*?\n  return [^\n]*\n", js).group(0)) + "\nlet RGPU=false;\n"
        cases = [(n, k, v) for n in (2, 3, 4, 5, 6, 7, 8, 10, 13, 15, 30) for k in ("long", "short") for v in (False, True)]
        prog = src + "console.log(JSON.stringify(" + json.dumps(cases) + ".map(c=>anEst(c[0],c[1],c[2]))));"
        got = json.loads(subprocess.run([node, "-e", prog], capture_output=True, text=True, timeout=60).stdout or "[]")
        want = [CA.nominal_minutes(n, k, v) for n, k, v in cases]
        ok(got == want, f"anEst (the page) = chananalyze.nominal_minutes for {len(cases)} cases {[(c, g, w) for c, g, w in zip(cases, got, want) if g != w][:3]}")
    else:
        ok(True, "anEst = nominal_minutes: no node on this PC - skipped")
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from app import i18n as I
    langs = {lg: json.load(open(os.path.join(ROOT, "app", "static", "i18n", f"{lg}.json"), encoding="utf-8")) for lg in I.CODES}
    new = [k for k in langs["en"] if k.startswith(("idx.reap.an.", "idx.reap.rep.", "idx.reap.st.", "idx.reap.step.", "idx.reap.look.",
                                                     "idx.reap.copy.", "idx.reap.need.", "idx.reap.dev."))]
    ok(len(new) >= 120 and all(all(str(langs[lg].get(k) or "").strip() for k in new) for lg in langs),
       f"every new key ({len(new)}) in all 7 language files, none empty")
    ok("Channel Analyzer" in I.KEEP_EN and all("Channel Analyzer" in langs[lg][k] for lg in langs for k in new if "Channel Analyzer" in langs["en"][k]),
       "'Channel Analyzer' in KEEP_EN and verbatim in every language")
    ok(not any(k.startswith("idx.reap.sfx.") or k.startswith("idx.reap.base.") for k in langs["en"])
       and len([k for k in langs["en"] if k.startswith("idx.reap.dev.")]) <= 4, "the measured labels are data: no per-label keys")


# ============================================================================================ 8. the docs
def s8():
    print("8. the docs")
    sk = open(os.path.join(ROOT, ".claude", "skills", "video-reaper", "SKILL.md"), encoding="utf-8").read()
    fm = sk.split("---")[1]
    body = sk[sk.find("---", 3) + 3:]
    i = body.find("**Channel Analyzer, then Reap")
    ok("analyze this channel" in fm and "<" not in fm and ">" not in fm and "DRAWN CHANNEL" in fm, "the skill's description: the trigger, no < >")
    ok(0 < i and body.find('When the user says **"reap my style"**', i) < 19000 and body.find("\n4. ") < 19000,
       f"the Channel Analyzer paragraph and step 4 stay inside what a compaction keeps ({body.find(chr(10) + '4. ')})")
    ok(all(x in body[i:i + 2500] for x in ("python -m app.reaper analyze <link", "report <id> --wait", "ANALYZE FIRST", "never `studio.reapchannel pick",
                                           "`app.reaper own` again", "--again", "keeps the steps below")),
       "...the one path, analyze / report --wait, ANALYZE FIRST, never pick / fetch / analyze / own again")
    ok("1b. **Channel request** (a Channel Analyzer request: done in step 1 - skip to 2;" in body and "(1-30, default 1)" not in body,
       "step 1b skips for an analyzed request; the old slider sentence is gone")
    ok(not re.search(r"(?m)^[1-6]\. ", body[i:body.find("\n1. ")]) and body.count("- **Faster** =") == 1, "no new numbered line before step 1")
    srd = os.path.join(ROOT, ".claude", "skills", "script-reaper")      # (2026-11-22: the held format's rules moved to its formats.md,
    sr = open(os.path.join(srd, "SKILL.md"), encoding="utf-8").read()  # the skill names that file for an "analyzer" request)
    sf = open(os.path.join(srd, "formats.md"), encoding="utf-8").read() if os.path.isfile(os.path.join(srd, "formats.md")) else ""
    ok(all(x in sr + "\n" + sf for x in ("**A format the Video Reaper's Channel Analyzer wrote**", "held_by", "save-format"))
       and "formats.md" in sr and '"analyzer"' in sr,
       "the script-reaper skill: the held format (its rules in formats.md, which the skill names for an \"analyzer\" request)")
    cm = open(os.path.join(ROOT, "CLAUDE.md"), encoding="utf-8").read()
    ok('| video-reaper | Video Reaper: "analyze this channel", "reap my style"' in cm and len(cm.encode("utf-16-le")) // 2 + cm.count("\n") <= 39000,
       "CLAUDE.md: the row, still <= 39,000 characters")
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    v5_ = next((j for j, e in enumerate(wn) if e.get("id") == "2026-11-16-v5"), -1)   # (2026-11-17: a newer MAJOR release - Smart
    top = wn[v5_] if v5_ >= 0 else {}                                                  # finder's unlock - may sit above V5: only
    tx = json.dumps(top, ensure_ascii=False)                                           # such entries, no Fix / V5.1 point entry)
    ok(v5_ >= 0 and all(not str(e.get("title", "")).startswith(("Fix:", "Fixes:", "V5.1")) for e in wn[:v5_])
       and top["id"] == "2026-11-16-v5" and top["title"].startswith("V5:") and top.get("try") and len(top["items"]) >= 4   # (V5 release:
       and not any(x in tx for x in (".py", "studio.", "/api/")) and "analysed" not in tx and "type the command it shows" in tx   # the
       and all(w in tx for w in ("Channel Analyzer", "Analyze the channel", "Reap this style", "Save their script format")),   # one entry)
       "What's new: the V5 entry on top (only a newer major release above it) names the Channel Analyzer, plain words, one "
       "spelling, Reap this style = the command for Claude, a try line")
    ids = [e["id"] for e in wn]                             # (main's order since 2026-11-16: V5, today's photo-moves and the other entries
    ok(0 < ids.index("cloud-render-unlocked") and ids.index("2026-11-13-home-tab") == ids.index("cloud-render-unlocked") + 1,   # of the
       "...the Cloud render unlock + HOME right under each other, below V5")                                          # day, then that pair)
    fx = next((e for e in wn if e.get("id") == "2026-11-16-channel-analyzer-fixes"), {})
    tf = json.dumps(fx, ensure_ascii=False)
    ok(fx and ids.index("2026-11-16-photo-moves") < ids.index(fx["id"]) < ids.index("cloud-render-unlocked")
       and not fx["title"].startswith(("Fix:", "Fixes:")) and fx.get("try") and len(fx["items"]) >= 4
       and not any(x in tf for x in (".py", "studio.", "/api/", "python -m", "dev_", "MIXED", "look_footage")),
       "What's new: ONE entry for the live test's analyzer fixes, under today's other entries (V5 + photo-moves stay on top), plain words")
    rd = R.__doc__
    ok("python -m app.reaper analyze <link" in rd and "python -m app.reaper report <id>" in rd and "save-format <id>" in rd, "app.reaper's docstring")


# ============================================================================================ 9. the review round (3 lenses of bb3d0cb)
def s9():
    print("9. the review round: tokens, a pick that failed, a runner that died after the report, the guards, the page's fixes")
    from app import server
    from studio import netproxy
    cl = server.app.test_client()
    H = {"Origin": "http://localhost"}
    # -- the run token (lens 3 #1): the runner start() spawned is told by YTA_ANALYZER_RUN, its .venv launcher's pid is "me" too
    os.environ[CA.RUN_ENV] = "tok123"
    try:
        ok(CA._mine({"run": "tok123", "pid": 999999}) and not CA._mine({"run": "other", "pid": 999999}) and CA._mine({"pid": os.getppid()}),
           "the run token marks the spawned runner; the parent pid (Windows' .venv launcher) is this run too")
    finally:
        os.environ.pop(CA.RUN_ENV, None)
    # -- a pick that fails twice in step 1 is left out (lens 1 #1): no 'next: fetch' in step 2, plain fetch / analyze refuse redo
    sid = "zz_failpick"
    analyzer_req(sid, "https://www.youtube.com/@failpick", prior=False)
    put(sid, "channel.json", {"id": sid, "kind": "long", "n": 3, "channel": {"id": "UCfailpick00000000000000", "name": "Fail Pick"},
                              "picks": [dict(window_refs(sid, 1, B, 600), dur=600), dict(window_refs(sid, 2, C, 540), dur=540),
                                        {"n": 3, "id": D_, "title": "A short history of salt", "dur": 480, "url": f"https://www.youtube.com/watch?v={D_}"}]})
    rr = rj(sid); rr["analysis"]["picked_for"] = [3, None]; put(sid, "request.json", rr)
    RC._session, f0 = failing_session, CALLS["session_fail"]
    try:
        code, out = out_of(CA.run, sid)
    finally:
        RC._session = fake_session
    ch = RC._cj(sid)
    p3 = next(p for p in ch["picks"] if p["n"] == 3)
    rep = rj(sid, "research/REPORT.json") or {}
    ok(code == 0 and CALLS["session_fail"] - f0 == 2 and str(p3.get("dead") or "").startswith("could not be fetched in step 1")
       and rep["source"]["n"] == 2 and rep["source"]["asked"] == 3 and len(rep["source"]["left_out"]) == 1,
       f"a pick YouTube refused twice: tried once more, then left out - the report counts the 2 studied of 3 asked {out[-200:]!r}")
    ok("2 of their best videos (1 more could not be downloaded)" in " ".join(CA.chat_lines(rep)), "...and its CHAT line says so")
    _, o_ = run("show", sid)
    ok("next: python -m studio.reapchannel fetch" not in o_ and "[plan]" not in o_.split("CHANNEL REQUEST")[-1] and "left out" in o_,
       "show of an analysed request: no [plan] / 'next: fetch -> analyze' lines (lens 1 #1), the left-out video named")
    p3.pop("dead"); RC._save_cj(sid, ch)                                  # (as if step 1 had not left it out: a plain fetch would download)
    s0 = CALLS["session_fail"] + CALLS["session"]
    c_, o_ = out_of(RC.main, ["fetch", sid])
    ok(c_ != 0 and "not on this PC" in o_ and "--again" in o_ and CALLS["session_fail"] + CALLS["session"] == s0,
       "a plain fetch of an analysed request that would download: refused before any YouTube call (--again on purpose)")
    st = rj(sid, "research/channel_style.json"); st["sig"] = {"v": 0}; put(sid, "research/channel_style.json", st)
    c_, o_ = out_of(RC.main, ["analyze", sid])
    ok(c_ != 0 and "a new analysis replaces the devices" in o_, "a plain analyze that would redo the analysis: refused (--again on purpose)")
    p3["dead"] = "could not be fetched in step 1: x"; ch.setdefault("swaps", []).append({"n": 2, "at": time.time() + 5}); RC._save_cj(sid, ch)
    made0 = (rj(sid, "research/REPORT.json") or {}).get("made")
    time.sleep(0.2)
    c_, o_ = out_of(RC.main, ["fetch", sid])
    made1 = (rj(sid, "research/REPORT.json") or {}).get("made")
    ok(c_ == 0 and "written again" in o_ and made1 != made0,
       f"after a swap a plain fetch runs (the precision protocol's one-look rule) and the Channel report is written again (lens 3 #11) "
       f"{c_} {made0} {made1} {o_[-200:]!r}")
    _, o_ = run("show", sid)
    ok("next (after the swap)" in o_ and "except after a `swap`" in o_, "show: the swap's next line; the analyzer block names the swap exception")
    # -- the runner died AFTER the report (lens 1 #2 / lens 2 #7): the format request is made before the sound pass; resume finishes it
    sid = "zz_postdie"
    analyzer_req(sid, f"https://www.youtube.com/watch?v={SEED}")
    seen = {}
    real_sound = soundreap.analyse

    def sound_probe(src, out=None):
        seen.setdefault("rid", (CA._post(sid).get("script") or {}).get("rid"))
        seen.setdefault("view", CA.view(sid))
        rq = U.read(sid); rq.update(status="running", stage="breakdown", pct=40); U.write(rq)   # step 2 starts DURING the sound pass
        return real_sound(src, out)
    soundreap.analyse = sound_probe
    try:
        code, out = out_of(CA.run, sid)
    finally:
        soundreap.analyse = real_sound
    v_ = seen.get("view") or {}
    ok(code == 0 and seen.get("rid") and v_.get("can_reap") and v_["sound"]["state"] == "measuring" and v_["script"]["state"] == "preparing",
       f"their script format's request exists BEFORE the sound pass; meanwhile the card says sound measuring, format preparing "
       f"{seen.get('rid')} {(v_.get('sound'), (v_.get('script') or {}).get('state'))}")
    ok(rj(sid)["status"] == "running" and rj(sid)["pct"] == 40,
       "step 2's request.json write during the post steps is never reverted (lens 3 #10: the analyzer writes research/analyzer.json)")
    rq = rj(sid); rq.update(status="waiting", stage="waiting", pct=0); put(sid, "request.json", rq)
    CA._post_upd(sid, pid=999999, finished=None, sound={"state": "running", "at": time.time()}, script={}, resumes=0)
    v_ = CA.view(sid)
    ok(v_["sound"] == {"state": "off", "why": "interrupted"} and v_["script"]["state"] == "none" and v_["can_format"],
       "a runner that died after the report: sound 'interrupted', script format 'none' + Write it offered (live, before any resume)")
    os.environ.pop("YTA_NO_ANALYZER_RESUME", None)
    n0 = len(CALLS["spawn"])
    try:
        got = CA.resume_dead()
    finally:
        os.environ["YTA_NO_ANALYZER_RESUME"] = "1"
    sp = [c_ for c_ in CALLS["spawn"][n0:] if sid in c_]
    ok(sid in got and sp and sp[0][-5:] == ["analyze", sid, "--here", "--only", "format"] and CA._post(sid)["sound"]["why"] == "interrupted",
       f"the studio's start finishes it: the sound pass marked interrupted, `analyze <id> --here --only format` spawned {sp}")
    c1 = CALLS["claude"]
    code, out = out_of(CA.run, sid, only="format")
    ok(code == 0 and CA.script_state(rj(sid))[0] == "written" and CALLS["claude"] == c1 + 1, "...and that runner writes it: written (one Claude call)")
    # -- Write it again when the catalogue is gone (lens 3 #9): a NEW request, never a silent no-op
    q = CA.script_state(rj(sid))[1]
    shutil.rmtree(SC.D("catalogs", q["result"]["catalog"]), ignore_errors=True)
    ok(CA.script_state(rj(sid))[0] == "failed", "a done request whose catalogue was removed: failed")
    CA._run_format(sid, again=True)
    ok((CA._post(sid).get("script") or {}).get("rid") != q["id"] and CA.script_state(rj(sid))[0] == "written",
       "...Write it again makes a new request (written again)")
    # -- `analyze <id> --here --again` keeps start()'s refusals (lens 1 #3)
    for st_, word in (("ready", "finished"), ("running", "running")):
        sid = f"zz_here_{st_}"
        analyzer_req(sid, "https://www.youtube.com/@herechan")
        rq = rj(sid); rq["status"] = st_; rq["analysis"].update(state="analyzed", picked_for=[3, None]); put(sid, "request.json", rq)
        before = json.dumps(rj(sid)["analysis"], sort_keys=True)
        c_, o_ = out_of(CA.cli, ["analyze", sid, "--here", "--again"])
        ok(c_ == 2 and f"({word})" in o_ and json.dumps(rj(sid)["analysis"], sort_keys=True) == before,
           f"analyze <id> --here --again on a {'finished style' if st_ == 'ready' else 'style being reaped'}: refused, nothing written")
    other = subprocess.Popen([getattr(sys, "_base_executable", None) or sys.executable, "-c", "import time; time.sleep(90)"])   # alive,
    #                                                                     neither this process nor its parent
    sid = "zz_here_busy"
    analyzer_req(sid, "https://www.youtube.com/@busychan")
    json.dump({"pid": other.pid, "what": "python -m studio.reapchannel fetch", "started": time.time()}, open(RC._lock_path(sid), "w"))
    c_, o_ = out_of(CA.cli, ["analyze", sid, "--here"])
    ok(c_ == 2 and "(busy)" in o_, f"...and another live run's .fetch.lock: refused (busy) {o_[-160:]!r}")
    os.remove(RC._lock_path(sid))
    # -- two clicks at once start ONE runner (lens 1 #4): "analyzing" + the token are written BEFORE the spawn
    sid = "zz_twice"
    analyzer_req(sid, "https://www.youtube.com/@twicechan")
    rq = rj(sid); rq["analysis"].update(state="stopped", error_code="failed", error="x"); put(sid, "request.json", rq)
    inside = {}

    def slow_spawn(args, log, cwd, env):
        if sid in args:
            inside.setdefault("a", (U.read(sid).get("analysis") or {}).copy())
            inside.setdefault("tok", env.get(CA.RUN_ENV))
        time.sleep(0.6)
        return fake_spawn(args, log, cwd, env)
    import threading
    CA._spawn, n0 = slow_spawn, len(CALLS["spawn"])
    try:
        th_ = [threading.Thread(target=lambda: CA.start(sid)) for _ in range(2)]
        [t.start() for t in th_]; [t.join() for t in th_]
    finally:
        CA._spawn = fake_spawn
    ok(sum(1 for c_ in CALLS["spawn"][n0:] if sid in c_) == 1, "two starts at once: ONE runner spawned (the start lock + .analyzer.start)")
    ok(inside["a"].get("state") == "analyzing" and inside["a"].get("run") == inside["tok"] and inside["a"].get("starting"),
       "...the state 'analyzing' and its run token are on disk before the spawn")
    # -- one key per thing a link names (lens 1 #5)
    K_ = CA.link_key
    ok(K_("@HandleX") == K_("https://www.youtube.com/@handlex/videos") == K_("youtube.com/@HandleX") == "c:@handlex"
       and K_("https://youtu.be/abcdefghijk?si=x") == K_("https://www.youtube.com/watch?v=abcdefghijk&t=30s") == "v:abcdefghijk"
       and K_("https://www.youtube.com/channel/UCabcdefghijklmnopqrstuv/featured") == K_("UCabcdefghijklmnopqrstuv") == "c:UCabcdefghijklmnopqrstuv"
       and K_("https://www.tiktok.com/@a/video/123?is_from_webapp=1") == K_("https://tiktok.com/@a/video/123/"),
       "link_key: @handle / its /videos link / no scheme alike, youtu.be = watch?v=, another site without its query")
    res = cl.post("/api/reaper", data={"analyze": "1", "channel": "https://www.youtube.com/@HandleX", "n": "3"}, headers=H)
    j1 = res.get_json() or {}
    res = cl.post("/api/reaper", data={"analyze": "1", "channel": "youtube.com/@handlex/videos", "n": "3"}, headers=H)
    ok((res.get_json() or {}).get("id") == j1.get("id") and (res.get_json() or {}).get("reused"), "the same channel written another way: the same request")
    dl = []
    real_dl = U.download_ref
    U.download_ref = lambda s_, url=None: dl.append(s_) or True
    try:
        r1 = cl.post("/api/reaper", data={"analyze": "1", "link": "https://www.tiktok.com/@zz/video/777?lang=en"}, headers=H).get_json() or {}
        r2 = cl.post("/api/reaper", data={"analyze": "1", "link": "https://www.tiktok.com/@zz/video/777"}, headers=H).get_json() or {}
    finally:
        U.download_ref = real_dl
    time.sleep(0.3)
    ok(r1.get("id") and r1.get("id") == r2.get("id") and r2.get("reused") and dl.count(r1["id"]) <= 1,
       "another site's link pasted twice: the same request, never a 2nd download")
    sid = "zz_notfound"
    analyzer_req(sid, "https://www.youtube.com/@nosuchchan", prior=False)
    rq = rj(sid); rq["analysis"].update(state="stopped", error_code="not_found", error="Could not find that channel"); put(sid, "request.json", rq)
    e_ = None
    try:
        CA.start(sid)
    except CA.CAError as ex:
        e_ = ex
    ok(e_ is not None and e_.code == "cannot_help", "start() of a 'not found' stop: refused (cannot_help) - re-pasting it never reruns its lookups")
    sid = "zz_borrow"                                                     # the windows another request holds: linked, never fetched
    analyzer_req(sid, "https://www.youtube.com/@archivetales", prior=False)
    src_ch = RC._cj(SID)
    put(sid, "channel.json", {"id": sid, "kind": "long", "n": 3, "picks": [{k_: p[k_] for k_ in ("n", "id", "title", "dur", "url") if k_ in p}
                                                                         for p in src_ch["picks"]]})
    s0 = CALLS["session"]
    code, out = out_of(CA._s_fetch, sid)
    bch = RC._cj(sid)
    ok(all(re.match(r"from zz_\w+ on this PC \(no download\)", str(p.get("fetched_by") or "")) for p in bch["picks"]) and CALLS["session"] == s0
       and all(os.path.exists(os.path.join(U.DIR, sid, x["file"])) for p in bch["picks"] for x in p["refs"]) and "already here" in out,
       f"a pick whose windows another request on this PC holds: linked from it, 0 YouTube calls {out[-200:]!r}")
    # -- a rest of ONE proxy lane while another lane is free never makes the card wait an hour (lens 1 #6)
    real_alt = NF._alt
    try:
        json.dump({"lanes": {"lane-a": {"at": time.time(), "n": 1}}}, open(NF.BLOCK_FILE, "w"))
        NF._alt = lambda b, skip=None, down_ok=False: {"id": "lane-b", "proxy": "http://x"}
        u1 = CA._block_until()
        NF._alt = lambda b, skip=None, down_ok=False: None
        u2 = CA._block_until()
        json.dump({"at": time.time() - 600}, open(NF.BLOCK_FILE, "w"))
        u3 = CA._block_until()
    finally:
        NF._alt = real_alt
        os.remove(NF.BLOCK_FILE)
    ok(u1 is None and u2 and u2 > time.time() + 3000 and u3 and abs(u3 - (time.time() + 3000)) < 60,
       "a lane rest with another lane free: no 'until' (Analyze again at once); every lane resting / the PC-wide rest: its end")
    # -- a Shorts format written days later reads the Shorts list cached at the analysis (lens 1 #7 / lens 3 #8)
    probe = SC._analyzer_cache(lambda r: getattr(SC._CACHED, "any_age", None))
    ok(getattr(SC.build_prompt, "__wrapped__", None) is not None and probe({"analyzer": "x"}) is True and probe({}) is False
       and not getattr(SC._CACHED, "any_age", False),
       "build_prompt of a Channel Analyzer catalogue: the channel's cached Shorts list at any age (then back)")
    cu = "https://www.youtube.com/channel/UColdshorts0000000000000"
    SC.channel_shorts_from_cache(cu, [{"id": "shortOLD001", "title": "a", "views": 5000, "s": 33}])
    pth = SC.D("sources", "channels", SC._slug("channel/UColdshorts0000000000000", 60) + ".json")
    c_ = json.load(open(pth, encoding="utf-8")); c_["t"] = time.time() - 5 * 86400; json.dump(c_, open(pth, "w"))
    SC._CACHED.any_age = True
    try:
        got = SC.channel_short_outliers(cu)
    finally:
        SC._CACHED.any_age = False
    ok(got["outliers"][0]["id"] == "shortOLD001" and CALLS["ytdlp"] == 0, "...a 5-day-old cache: read, 0 YouTube calls")
    # -- the same channel posted again with other choices (lens 2 #2 / lens 3 #2)
    sid = "zz_againchan"
    analyzer_req(sid, "https://www.youtube.com/@againchan", prior=False)
    rq = rj(sid); rq["analysis"].update(state="analyzed", picked_for=[3, None], finished=time.time()); put(sid, "request.json", rq)
    res = cl.post("/api/reaper", data={"analyze": "1", "channel": "@againchan", "n": "3"}, headers=H)
    ok(res.status_code == 200 and (res.get_json() or {}).get("analyzed") and rj(sid)["analysis"]["state"] == "analyzed",
       "the same channel, the same choices: its report opens (analyzed=true), nothing runs")
    n0 = len(CALLS["spawn"])
    res = cl.post("/api/reaper", data={"analyze": "1", "channel": "@againchan", "n": "10", "kind": "short", "niche": "deep sea",
                                       "notes": "keep the red labels"}, headers=H)
    jj = res.get_json() or {}
    ok(res.status_code == 409 and jj.get("code") == "analyzed_other" and jj.get("n") == 3 and len(CALLS["spawn"]) == n0
       and rj(sid)["channel"]["n"] == 3, "...another number / kind: 409 analyzed_other + what it was analysed with (the page asks first)")
    res = cl.post("/api/reaper", data={"analyze": "1", "channel": "@againchan", "n": "10", "kind": "short", "niche": "deep sea",
                                       "notes": "keep the red labels", "rules": "no captions", "again": "1"}, headers=H)
    r_ = rj(sid)
    ok(res.status_code == 200 and r_["channel"]["n"] == 10 and r_["channel"]["kind"] == "short" and r_["niche"] == "deep sea"
       and "keep the red labels" in r_["notes"] and r_["options"]["rules"] == "no captions" and r_["analysis"]["state"] == "analyzing"
       and len(CALLS["spawn"]) == n0 + 1 and "--again" in CALLS["spawn"][-1],
       "...the member's yes (again=1): the new choices, niche, notes and rules go on it, analysed again")
    rq = rj(sid); rq["analysis"].update(state="analyzed", pid=None); put(sid, "request.json", rq)
    n0 = len(CALLS["spawn"])
    c_, o_ = out_of(CA.cli, ["analyze", "@againchan", "--n", "5"])
    ok(c_ == 0 and "analysing it again with 5" in o_ and rj(sid)["channel"]["n"] == 5 and len(CALLS["spawn"]) == n0 + 1,
       "the console: analyze <link> --n 5 on an analysed request analyses it again (never the old report with the new n written)")
    # -- an old request's Analyze first is opted in only when it starts (lens 2 #3); NICHE MATCH never (lens 2 #9 / lens 3 #4)
    sid = "zz_old_busy"
    req(sid, channel={"url": "https://www.youtube.com/@oldbusy", "n": 3, "kind": None})
    json.dump({"pid": other.pid, "what": "python -m studio.reapchannel fetch", "started": time.time()}, open(RC._lock_path(sid), "w"))
    lst = cl.get("/api/reaper").get_json() or []
    ok(not next(x for x in lst if x["id"] == sid).get("can_analyze"), "an old request with a live console fetch: no Analyze first while it runs")
    os.remove(RC._lock_path(sid))
    other.kill()
    real_free = RC._free_gb
    RC._free_gb = lambda: 1.0
    try:
        res = cl.post(f"/api/reapchannel/{sid}/analyze", headers=H, json={})
    finally:
        RC._free_gb = real_free
    ok(res.status_code == 409 and (res.get_json() or {}).get("code") == "disk" and "analysis" not in rj(sid),
       "...its Analyze first refused (a full disk): the request is left exactly as it was (no dead 'Not analyzed yet' card)")
    nm = req("zz_nichematch", base_style="deepdive", niche_refs=["https://www.youtube.com/@nichechan"], for_request="a-slug",
             channel={"url": "https://www.youtube.com/@nichechan", "n": 3, "kind": None})
    ok(not CA.opt_in_ok(rj("zz_nichematch")) and CA.open_request("https://www.youtube.com/@nichechan") is None,
       "a NICHE MATCH request is never offered Analyze first, never reused by the analyzer (its own flow)")
    # -- Remove a stopped analysis (lens 2 #4)
    res = cl.delete("/api/reapchannel/zz_notfound", headers=H)
    ok(res.status_code == 200 and not os.path.exists(os.path.join(U.DIR, "zz_notfound")), "DELETE /api/reapchannel/<id>: a stopped analysis removed")
    ok(cl.delete(f"/api/reapchannel/{SID}", headers=H).status_code == 409 and os.path.exists(os.path.join(U.DIR, SID)),
       "...an analysed one is never removed (409)")
    # -- the card: a step-2 error says why (lens 2 #6); a drawn-switched request reaps in its studio (lens 3 #5); Write it again on a
    #    card being reaped (lens 2 #14); the sheets line only for a video the member sent (lens 3 #6)
    sid = "zz_reaperr"
    analyzer_req(sid, "https://www.youtube.com/@errchan")
    rq = rj(sid); rq.update(status="error", error="The preview render failed: part 3 timed out"); rq["analysis"].update(state="analyzed")
    put(sid, "request.json", rq)
    v_ = CA.view(sid)
    ok(v_["state"] == "error" and "part 3 timed out" in (v_.get("reap_error") or "") and v_["can_reap"], "a step-2 error: its reason on the card")
    rq = rj("zz_ch_drawn"); rq["status"] = "waiting"; put("zz_ch_drawn", "request.json", rq)   # (s5 started it: back to waiting)
    v_ = CA.view("zz_ch_drawn")
    ok(v_["can_reap"] and v_["route"] == "stickman" and v_["reap_why"] is None, "a request switched to its drawn look: Reap this style (in Stickman Studio)")
    rq = rj("zz_postdie"); rq.update(status="running"); put("zz_postdie", "request.json", rq)
    CA._post_upd("zz_postdie", script={}, pid=999999, finished=None, sound={"state": "running"})
    n0 = len(CALLS["spawn"])
    CA.start("zz_postdie", only="format")
    ok(len(CALLS["spawn"]) == n0 + 1 and CALLS["spawn"][-1][-2:] == ["--only", "format"] and CA.sound_state("zz_postdie").get("why") == "interrupted",
       "Write it again on a card being reaped: started; the sound pass its dead runner left says interrupted (never 'measuring')")
    ok("sheets zz_failpick 2" not in CA.show_block(rj("zz_failpick")) and f"sheets {SID} 2" in CA.show_block(rj(SID)),
       "show: 'the member's own video still needs sheets' only when a video was sent")
    # -- progress: an overrunning step's minutes grow; the YouTube-queue note only while another job holds it (lens 2 #12)
    rr = {"id": "x", "analysis": {"state": "analyzing", "plan": ["study", "report"], "done": [], "step": "study", "w": {"study": 60, "report": 5},
                                  "step_started": time.time() - 13 * 60}}
    ok(CA.progress(rr)[1] >= 3, f"a step running 13 min against a 1-min estimate: more than a minute left ({CA.progress(rr)})")
    ok(CA._live_wait({"wait": "the YouTube queue: x", "pid": os.getpid()}) is None, "the YouTube-queue note goes once no other job holds the lock")
    # -- the page (lens 2 #1, #2, #4, #5, #8, #10, #11, #13, #15)
    idx = open(os.path.join(ROOT, "app", "static", "index.html"), encoding="utf-8").read()
    js = idx[idx.find("/* ---------------- video reaper (V5"):idx.find("/* ---------------- podcast reaper")]
    ok('dn.innerHTML="";dn.dataset.id=""' in js and "dn.dataset.id!==v.id" in js, "#rfDone is cleared in rsel() and rebuilt for another card")
    ok('j.code==="analyzed_other"' in js and "await ask(t(\"idx.reap.an.again_q\"" in js and "j.reused" in js and 'fd.append("again","1")' in js,
       "the same channel again: asked through ask.js, again=1 on yes; a reused card is said")
    ok("RL.find(r=>r.astate===\"analyzing\")" in js and "if(w){rsel(w.id);return;}" not in js and 'id="rfRemove"' in idx
       and 'method:"DELETE"' in js, "the tab opens a running / fresh analysis only, the list renders anyway; Remove on a stopped card")
    ok('id="rconsole" hidden' in idx and '$("#rcmdCopy").disabled=!v.can_reap' in js, "the console box: this card's command, Copy only once it unlocks")
    ok('"blocked_over"' in js and "RCODE" in js and "rsay(j)" in js and not re.search(r"say\(j\.error\)", js), "an expired rest + the refusal codes in the member's language")
    ok("rsw(" in js and "len_wpm_s" in js and "overlay_n" in js and "music_loud" in js and "measured_of" in js, "report nits: hex, seconds, overlays, loud music, N of M")
    ok('role="button" tabindex="0"' in js and "event.key==='Enter'" in js, "analysis cards in My styles: keyboard reachable")
    ok("ranalyze(RSEL,null,e.currentTarget)" in js and "btn.disabled=true" in js, "Analyze again / Write it: the button waits for the answer (one click = one start)")
    en = json.load(open(os.path.join(ROOT, "app", "static", "i18n", "en.json"), encoding="utf-8"))
    ok("open Options" in en["idx.reap.perfect.s1"], "the How-to guide says where the slider is now (under Options)")
    ok(not CALLS["lock_bad"], f"every YouTube read of the selftest was inside the YouTube lock + a lane, after a block check {CALLS['lock_bad'][:3]}")


# ============================================================================================ 10. every pick on this PC already (2026-11-16)
def s10():
    print("10. the windows another request on this PC holds: step 1 reaches ANALYZED and request.json \"files\" follows (the verify of 38b097a)")
    src = RC._cj(SID) or {}
    base = [{k_: p[k_] for k_ in ("n", "id", "title", "dur", "url") if k_ in p} for p in src.get("picks") or [] if not p.get("dead")]
    ok([p.get("id") for p in base] == [SEED, B, C] and all(p.get("dur") for p in base), f"(the fixture: {SID}'s 3 picks, their lengths)")

    def refs_of(sid_):
        return [x["file"] for p in (RC._cj(sid_) or {}).get("picks") or [] for x in p.get("refs") or []]

    def picked(sid_, picks):
        put(sid_, "channel.json", {"id": sid_, "kind": "long", "n": 3, "channel": src.get("channel"), "picks": picks})
        rq_ = rj(sid_); rq_["analysis"]["picked_for"] = [3, None]; put(sid_, "request.json", rq_)
    # (a) the channel's @handle pasted after one of its videos was analysed here: EVERY pick is held by another request
    sid = "zz_borrow_all"
    analyzer_req(sid, "https://www.youtube.com/@archivetales", prior=False)
    picked(sid, [dict(p) for p in base])
    c0 = counts()
    code, out = out_of(CA.run, sid)
    r, ch = rj(sid), RC._cj(sid) or {}
    ok(code == 0 and (r.get("analysis") or {}).get("state") == "analyzed" and CA.state_of(r) == "analyzed",
       f"every pick linked from another request on this PC: step 1 reaches ANALYZED (exit {code}) {out[-300:]!r}")
    ok(all(re.match(r"from zz_\w+ on this PC \(no download\)", str(p.get("fetched_by") or "")) for p in ch.get("picks") or [])
       and "[fetch] already here: 3 video(s)" in out and counts()[0] == c0[0] and counts()[2] == c0[2] and counts()[4] == c0[4],
       "...all 3 linked: 0 downloads, 0 yt-dlp sessions, 0 channel reads")
    want = refs_of(sid)
    ok(want and r.get("files") == want and all(os.path.exists(os.path.join(U.DIR, sid, *f.split("/"))) for f in want),
       f"request.json \"files\" lists every pick's windows in pick order, as a fetch leaves it {r.get('files')}")
    ok(all(os.path.isdir(os.path.join(U.DIR, sid, "research", "study", f"v{n}_w1")) for n in (1, 2, 3))
       and ((rj(sid, "research/REPORT.json") or {}).get("source") or {}).get("n") == 3, "...the shot study covers the 3 videos, the report counts 3")
    c_, o_ = run("study", sid)
    ok(c_ == 0 and "already studied" in o_ and "a channel request" not in o_, f"app.reaper study <id> works on it (already studied) {o_[-200:]!r}")
    c_, o_ = run("sheets", sid, "2")
    ok(c_ == 0 and "refs/v1_w1.mp4" in (rj(sid, "research/sheets.json") or {}) and os.path.exists(os.path.join(U.DIR, sid, "research", "sheet_01.jpg")),
       f"app.reaper sheets <id> 2 works from disk (its first window) {o_[-200:]!r}")
    c_, o_ = run("start", sid)
    ok(c_ == 0 and rj(sid)["status"] == "running" and "ANALYZE FIRST" not in o_, "...and step 2 starts (Reap this style)")
    rq = rj(sid); rq.update(status="waiting", stage="waiting", pct=0); put(sid, "request.json", rq)
    # (b) a re-pick (--again / another --n) whose NEW video another request holds, the other picks' windows here already
    sid = "zz_borrow_new"
    analyzer_req(sid, "https://www.youtube.com/@archivetales", prior=False)
    picked(sid, [dict(window_refs(sid, p["n"], p["id"], p["dur"]), **{k_: p[k_] for k_ in ("title", "url", "dur") if k_ in p}) for p in base[:2]]
           + [dict(base[2])])
    rq = rj(sid); rq["files"] = refs_of(sid); put(sid, "request.json", rq)         # (as the re-pick's own sync left it: v1 + v2)
    code, out = out_of(CA.run, sid)
    r, ch = rj(sid), RC._cj(sid) or {}
    ok(code == 0 and str((ch.get("picks") or [{}] * 3)[2].get("fetched_by") or "").startswith("from zz_") and r.get("files") == refs_of(sid)
       and any(f.startswith("refs/v3_") for f in r.get("files") or []),
       f"a re-pick whose new video another request holds (the others here already): linked, and \"files\" lists it too {r.get('files')}")
    ok(os.path.isdir(os.path.join(U.DIR, sid, "research", "study", "v3_w1")), "...so the shot study covers it (never 2 of the 3 videos in silence)")
    # (c) a control: some linked, the rest made here (the video sent downloaded whole, its windows CUT) - RC.fetch runs, its own sync
    sid = "zz_borrow_some"
    analyzer_req(sid, f"https://www.youtube.com/watch?v={SEED}", prior=False)
    picked(sid, [dict(base[0], seed=True)] + [dict(p) for p in base[1:]])
    c0 = counts()
    code, out = out_of(CA.run, sid)
    r, ch = rj(sid), RC._cj(sid) or {}
    pk = ch.get("picks") or [{}] * 3
    ok(code == 0 and (r.get("analysis") or {}).get("state") == "analyzed" and pk[0].get("fetched_by") == "cut from the whole video on this PC"
       and all(str(p.get("fetched_by") or "").startswith("from zz_") for p in pk[1:]) and counts()[0] == c0[0] + 1 and counts()[2] == c0[2],
       f"some picks linked, the video sent downloaded once whole and its windows cut (RC.fetch ran): ANALYZED {out[-200:]!r}")
    ok(r.get("files") == ["ref/ref.mp4"] + refs_of(sid), f"...\"files\": the video sent first, then every pick's windows {r.get('files')}")
    c_, o_ = run("sheets", sid, "2")
    ok(c_ == 0 and "ref/ref.mp4" in (rj(sid, "research/sheets.json") or {}), f"...sheets <id> 2: the whole video sent, from disk {o_[-160:]!r}")
    before = rj(sid)["files"]
    ok(lambda: RC.sync_files(sid, {}) is None and RC.sync_files(sid) == before and rj(sid)["files"] == before,
       "reapchannel.sync_files (fetch's and the analyzer's one sync): a channel.json that cannot be read never empties \"files\"; "
       "a 2nd sync changes nothing")


# ============================================================================================ 11. the V5 live test (Gaming Docs, 2026-11-16)
def s11():
    print("11. the fixes of the V5 live test (a gaming documentary channel, 5 videos)")
    now = time.time()
    v = lambda t, x, days=30: {"id": "liveVID0001", "title": t, "views": 1000, "dur": 600, "ts": now - days * 86400, "x": x}
    ok(RC._skip_reason(v("Goodbye, GTA 5...", 6.8, days=2), "long", 600, now) is None,
       "pick: a 2-day-old video already at x6.8 the channel median is kept (above the bar, whatever its age)")
    ok(RC._skip_reason(v("Goodbye, GTA 5...", 0.3, days=2), "long", 600, now) == "still growing (< 4 days)",
       "...one at x0.3 is still growing (below the bar)")
    for t in ("CRAZY GTA 6 Launch Trailer Details You (Probably) MISSED", "GTA 6 Trailer 2 Breakdown", "Everything We Know About the GTA 6 Trailer",
              "The GTA 6 Trailer Explained", "GTA 6 Trailer Analysis: 50 Things", "I Reacted to the GTA 6 Teaser", "Every Detail in the Announcement"):
        ok(RC._skip_reason(v(t, 3.0), "long", 600, now) is None, f"pick keeps the channel's own edit about a trailer: {t!r}")
    for t in ("Grand Theft Auto VI Trailer 2", "GTA 6 Official Teaser", "Big Channel Update + Q&A", "Coming Soon", "The Announcement Trailer"):
        ok(RC._skip_reason(v(t, 3.0), "long", 600, now) == "trailer / announcement", f"pick drops a trailer / announcement itself: {t!r}")
    # the estimates: ONE answer for step 1 (the analyzer's first line, pick's / fetch's [plan], the card) + MB at the channel's own rate
    sid = "zz_est"
    analyzer_req(sid, f"https://www.youtube.com/watch?v={SEED}", n=3)
    ch = RC._cj(sid)
    ch["picks"].insert(0, {"n": 1, "id": SEED, "title": "The lost city under the sea", "seed": True, "dur": 600, "refs": []})
    for p in ch["picks"]:
        p["fetched_by"] = "byte ranges"
    put(sid, "channel.json", ch)
    r = rj(sid); r["analysis"] = dict(r["analysis"], state="analyzing", plan=["pick", "own", "fetch", "scripts", "analyze", "study", "report"],
                                      done=["pick"], step="own", step_started=time.time())
    put(sid, "request.json", r)
    rate, how = RC.byte_rate(sid, ch)
    ok(how == "measured on its windows" and abs(rate - 0.2 / 8.0) < 0.002, f"byte_rate: measured on the windows already here {rate, how}")
    st = CA.step1(sid)
    e = RC.estimate(sid, ch)
    line = RC.plan_line(e, RC._step1(sid))
    ok(st["own"] and st["min"] == CA.eta_min(sid) and f"about {st['min']} min left, ~{st['mb']} MB" in line and f"about {e['total_min']} min (" not in line
       and f"about {st['min']} min on this PC, ~{st['mb']} MB" in CA.plan_words(rj(sid)),
       f"one estimate: pick's [plan] line and the analyzer's line say step 1's minutes + MB ({st}) - {line[-160:]!r}")
    ok(st["mb"] >= int(CA._own_mb(rj(sid), 600)), "...its MB include the video sent, downloaded whole before `own`")
    for x in ("ref/ref.mp4",):
        os.makedirs(os.path.join(U.DIR, sid, "ref"), exist_ok=True)
        open(os.path.join(U.DIR, sid, x), "wb").write(b"0" * (60 * 2 ** 20))
    r = rj(sid); r["sent_video"] = {"id": SEED, "file": "ref/ref.mp4", "duration": 300, "info": {"duration": 300, "height": 1080, "fps": 60}}
    put(sid, "request.json", r)
    ch2 = dict(ch, picks=[dict(p, refs=[]) for p in ch["picks"]])
    rate, how = RC.byte_rate(sid, ch2)
    ok(how == "measured on the video you sent" and abs(rate - 0.2 * RC.EST_720_OF_1080) < 0.002,
       f"...no window yet: measured on the video sent whole (60 MB / 300 s at 1080p -> 720p) {rate, how}")
    ok("up to ~3x" in RC.plan_line(dict(e, mb_how=None)) and "up to ~3x" not in RC.plan_line(e), "a guessed MB says so (60 fps: up to ~3x)")
    # the console: our OWN pause between two YouTube calls is no "other YouTube job"; one date per video
    gap, env0 = ytlock.GAP, os.environ.pop("YTA_NO_YT_LOCK", None)
    ytlock.GAP = 1
    try:
        with ytlock.YtLock():
            pass
        b_ = io.StringIO()
        with contextlib.redirect_stdout(b_):
            with ytlock.YtLock():
                pass
        time.sleep(1.5)
        ok("another YouTube job" not in b_.getvalue(), f"our own pause between two YouTube calls says nothing ({b_.getvalue()!r})")
        open(ytlock.LOCK, "w").write("1")                   # (pid 1: never this process - another job's lock, stale or not)
        ok(not ytlock._own_gap(), "...a lock another process holds is no own pause")
        os.remove(ytlock.LOCK)
    finally:
        ytlock.GAP = gap
        if env0 is not None:
            os.environ["YTA_NO_YT_LOCK"] = env0
    ts = time.mktime((2026, 10, 24, 12, 0, 0, 0, 0, -1))
    ok(RC._date(ts, approx=True) == "~2026-10" and RC._date(ts) == "2026-10-24" and RC._row({"id": "a", "ts": ts, "ts_approx": True}, 1, "long", {})["date"]
       == "~2026-10", "a date the channel list only knows roughly prints as its month (fetch prints the real day) - never two days")
    pf = R.precision_flow(rj(SID))
    ok(CA.state_of(rj(SID)) in ("analyzed", "reaping", "error", "done") and "DONE BY THE CHANNEL ANALYZER" in pf and f"pick {SID} --n 3" not in pf
       and f"own {SID}" not in pf and "ONE LOOK:" in pf,
       "show's PRECISION PROTOCOL of an analysed request: step 1 done by the analyzer - never pick / own again (its ONE LOOK rule kept)")
    ok("pick zz_plain --n 3" in R.precision_flow({"id": "zz_plain", "status": "waiting"}), "...a request without the analyzer keeps the pick line")
    # (the verify of 2026-11-16: the rewrite also ran for an analysed upload / another site's link - its step 1 then said the channel's
    # videos were picked + fetched and lost "ask ONCE for 2 more videos": the analyzer read that ONE video, nothing was picked)
    for sid_, kw, plan in (("zz_up_done", {}, CA.UPLOAD_PLAN), ("zz_tik_done", {"url": "https://www.tiktok.com/@zz/video/123"}, CA.LINK_PLAN)):
        for eff, base in (("full", R.PRECISION_FLOW), ("fast", R.PRECISION_FLOW_FAST)):
            put(sid_, "request.json", dict(req(sid_, **kw), options={"effort": eff},
                                           analysis={"state": "analyzed", "plan": list(plan), "done": list(plan)}))
            pf_, k_ = R.precision_flow(rj(sid_)), CA.kind_of(rj(sid_))
            ok(CA.state_of(rj(sid_)) == "analyzed" and k_ == ("link" if kw else "upload") and pf_ == base.format(id=sid_)
               and "An uploaded file: ask ONCE for 2 more videos" in pf_ and "DONE BY THE CHANNEL ANALYZER" not in pf_,
               f"...an analysed {k_} ({eff}) keeps the protocol byte for byte - its ask ONCE for 2 more videos (no picks: one video read)")


for s in (s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11):
    s()
ok(CALLS["ytdlp"] == 0 and CALLS["page"] == 0 and CALLS["session"] == 0 and CALLS["yt_sources"] == 0,
   f"the whole selftest: 0 live YouTube calls (yt-dlp {CALLS['ytdlp']}, pages {CALLS['page']})")
os.chdir(ROOT)
shutil.rmtree(TMP, ignore_errors=True)
if FAILED:
    print(f"\nFAILED: {len(FAILED)} of {N[0]}")
    for f in FAILED:
        print(f"  - {f}")
    sys.exit(1)
print(f"\nALL OK ({N[0]} checks)")
