"""A fresh chat for each video and each upload (2026-11-28, the token audit's S3 - item 2 of the token savers handoff): every Claude
call re-reads the whole chat, so the next video and a video's upload cost much less in a NEW chat - everything they need is in the
files (job.json, the rules, the upload kit). Fully offline: a temp projects/ folder (app.status PROJ), a stand-in Claude Code
folder (CLAUDE_CONFIG_DIR - never this PC's own chats), the update rule and the renderer check stubbed in this process only.

  .venv\\Scripts\\python.exe tools\\fresh_chat_selftest.py      -> "ALL OK (N checks)" or the first failed check

1 app.status done: ONE "FRESH CHAT:" line, before done's own line (<slug> done join) - the NEXT STEP question (2026-11-30) comes
  after both: the upload ("post my video <title>") in a NEW chat, much less of the member's Claude plan; the waiting requests
  counted ("N more videos wait" + "continue with the next video in my queue") - a running / done / another PC's request never; a
  video made for the other PC (Team mode: posted there) names only the next video; a batch queue goes on here; no token words
  (the ledger's own rule: done prints no token line); no line for a 60-second sample (never posted), for a video Channel
  Autopilot asked for (its ready card speaks), where nobody reads done's lines (YTA_NO_SUGGEST=1: the Editor window's render)
  or for a member who turned suggestions off (python -m studio.suggest off - NEXT STEP's own guard; a scratch project too)
2 the batch queue (its skill): the fresh chat said ONCE at the queue's start, never again between videos - its tip: "stop after
  this video" in this chat first, then the new chat (never two chats on one queue); "stop after this video" = finish the one in
  progress, start no other, name the next; a request still running from an earlier chat: asked once whether that chat is
  closed - it comes first, else nothing starts; an [Autopilot] row: studio.autopilot todo first - the video Claude's night
  shift is making is left to it; done's line is a tip, never a stop; the stop before the usage limit names a NEW
  chat; main's own step 2 words stay (nothing asked between videos - not the effort either: the brain decides it)
3 the upload: done's FRESH CHAT line is its one word (NEXT STEP's Post it, picked in that chat, posts there - no second word);
  the youtube-post skill keeps main's own words (2026-12-02 review: no second line - room there goes to its licence line first)
4 What's new: one entry, among the features (above every Fix), in plain words - "stop after this video" before a queue moves
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, io, json, os, shutil, sys, tempfile, time  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ["YTA_NO_AUTOPILOT"] = "1"
with contextlib.suppress(Exception):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
TMP = tempfile.mkdtemp(prefix="fresh_chat_selftest_")
os.environ["CLAUDE_CONFIG_DIR"] = os.path.join(TMP, "claude_home")   # (Claude Code's own folder: a stand-in - never this PC's chats)
os.environ["YTA_SUGGEST_PROJECTS"] = os.path.join(TMP, "projects")  # (done's NEXT STEP block, 2026-11-30: its ledger in the temp
#                                                                    projects/ - never this studio's own projects/.suggest.json)
N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}", flush=True)


def out_of(fn, *a):
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        try:
            fn(*a)
        except SystemExit as e:
            if e.code not in (None, 0):
                print(f"EXIT: {e.code}")
    return b.getvalue()


def read(*p):
    return open(os.path.join(ROOT, *p), encoding="utf-8").read().replace("\r\n", "\n")


from app import status as STA                                     # noqa: E402
import yta_license as YL                                          # noqa: E402
from studio import renderer as RR                                 # noqa: E402

PROJ = os.path.join(TMP, "projects")
os.makedirs(PROJ)
STA.PROJ = PROJ


def project(slug, title, status="running", runner="claude", **kw):
    d = os.path.join(PROJ, slug)
    os.makedirs(d, exist_ok=True)
    j = {"id": slug, "slug": slug, "title": title, "created": time.time(), "status": status,
         "options": {"style": "documentary", "accent": "#F5A524", "captions": False, "runner": runner}, "stages": {}}
    j.update(kw)
    json.dump(j, open(os.path.join(d, "job.json"), "w", encoding="utf-8"))
    return d


keep_us, keep_rr = YL.update_stop, RR.ensure
YL.update_stop = lambda *a, **k: None
RR.ensure = lambda *a, **k: {"state": "ok", "line": ""}
try:
    # ================================================================ 1. app.status done
    print("1. app.status done: ONE FRESH CHAT line - the upload and the next video in a NEW chat")
    project("fc_one", "Why Ships Sink")
    out_of(STA.main, ["start", "fc_one"])
    o1 = out_of(STA.main, ["done", "fc_one", "fc_one/out/fc_one.mp4"])
    ls1 = [x for x in o1.splitlines() if x.strip()]
    fc1 = [x for x in ls1 if x.startswith("FRESH CHAT:")]
    own1 = ls1.index("fc_one done join") if "fc_one done join" in ls1 else -1
    nx1 = next((i for i, x in enumerate(ls1) if x.startswith("NEXT STEP")), None)
    ok(len(fc1) == 1 and own1 > ls1.index(fc1[0]) and (nx1 is None or nx1 > own1),
       f"done prints ONE FRESH CHAT line, before its own line ('fc_one done join'); the NEXT STEP question after both "
       f"({'printed' if nx1 is not None else 'none here'}) ({fc1})")
    o1 = chr(10).join(ls1[:nx1]) if nx1 is not None else o1     # (done's own lines: the suggestion's words are not done's)
    f1 = fc1[0] if fc1 else ""
    ok('"post my video Why Ships Sink"' in f1 and "NEW chat" in f1 and "Claude plan" in f1 and "one line" in f1
       and "re-reads" in f1 and "batch queue goes on here" in f1,
       "the line: say it in one line - the upload ('post my video <title>') in a NEW chat uses much less of their Claude plan "
       "(every step re-reads the whole chat); a batch queue goes on here")
    ok("more video" not in f1 and "continue with the next video in my queue" not in f1,
       "nothing else waits: no queue words in it")
    ok(not any(x in o1 for x in ("tokens", "CHAT (", "LEDGER")) and len(f1) <= 360,
       f"no token words in done's output (the ledger's own rule: done prints no token line), the line short ({len(f1)} characters)")
    TW = {"title": "Made for the other PC", "team": {"role": "worker", "home_label": "Main PC"}}
    ok(STA.fresh_chat_line("fc_one", TW) == "",
       "a video made for the other PC (Team mode: it is posted there) and nothing waiting: no line")
    project("fc_two", "Volcanoes", status="running")
    project("fc_w1", "Waiting one", status="waiting")
    project("fc_w2", "Waiting two", status="waiting")
    project("fc_wd", "Done before", status="done")
    project("fc_ws", "Sent away", status="sent")
    project("fc_wp", "A page video", status="waiting", runner="pipeline")
    out_of(STA.main, ["start", "fc_two"])
    o2 = out_of(STA.main, ["done", "fc_two", "fc_two/out/fc_two.mp4"])
    f2 = next((x for x in o2.splitlines() if x.startswith("FRESH CHAT:")), "")
    ok("2 more videos wait" in f2 and '"continue with the next video in my queue"' in f2 and '"post my video Volcanoes"' in f2,
       f"two requests wait for the chat: '2 more videos wait' + 'continue with the next video in my queue' ({f2[:160]}...)")
    ok(sum(1 for x in o2.splitlines() if x.startswith("FRESH CHAT:")) == 1,
       "...and still ONE line (a done, a sent and a page request are never counted)")
    fw = STA.fresh_chat_line("fc_other", TW)
    ok(fw.startswith("FRESH CHAT: tell the member in one line - the next video (2 more videos wait:") and "post my video" not in fw
       and " uses much less of their Claude plan in a NEW chat" in fw,
       f"a video made for the other PC with requests waiting: only the next video, never its upload here ({fw[:120]}...)")
    j2 = json.load(open(os.path.join(PROJ, "fc_two", "job.json"), encoding="utf-8"))
    ok(j2.get("status") == "done" and j2.get("video") == "fc_two/out/fc_two.mp4", "done itself unchanged: the request is done, its video")
    OPT = {"style": "documentary", "accent": "#F5A524", "captions": False, "runner": "claude"}
    ok(STA.fresh_chat_line("fc_s", {"title": "A sample", "options": dict(OPT, sample=60)}) == ""
       and STA.fresh_chat_line("fc_a", {"title": "An Autopilot video", "options": dict(OPT, autopilot=True)}) == ""
       and STA.fresh_chat_line("fc_n", {"title": "A normal video", "options": dict(OPT)}).startswith("FRESH CHAT:"),
       "a 60-second sample (a sample is never posted: its own NEXT STEP question offers the full video) and a video Channel "
       "Autopilot asked for (its ready card speaks): no line, with requests waiting too - a normal video keeps its line")
    project("fc_smp", "Ships sample", options=dict(OPT, sample=60))
    out_of(STA.main, ["start", "fc_smp"])
    o_s = out_of(STA.main, ["done", "fc_smp", "fc_smp/out/fc_smp.mp4"])
    ok("fc_smp done join" in o_s.splitlines() and "FRESH CHAT" not in o_s and "post my video" not in o_s,
       "a sample's done from end to end: done as before, no FRESH CHAT line - never 'post my video <the sample>'")
    project("fc_ed", "Rendered by the Editor window")
    out_of(STA.main, ["start", "fc_ed"])
    os.environ["YTA_NO_SUGGEST"] = "1"                        # (app/editor_render.py runs done with it: nobody reads that log)
    try:
        o_ed = out_of(STA.main, ["done", "fc_ed", "fc_ed/out/fc_ed.mp4"])
    finally:
        os.environ.pop("YTA_NO_SUGGEST", None)
    ok("fc_ed done join" in o_ed.splitlines() and "FRESH CHAT" not in o_ed and "NEXT STEP" not in o_ed,
       "done where nobody reads its lines (YTA_NO_SUGGEST=1, the Editor window's own render): no FRESH CHAT line, like the NEXT "
       "STEP question - the video is done as before")
    from studio import suggest as SG                          # noqa: E402 - (the temp projects/ ledger: YTA_SUGGEST_PROJECTS)
    out_of(SG.main, ["off"])                                  # (python -m studio.suggest off - the member wants no suggestions)
    try:
        off_l = STA.fresh_chat_line("fc_n", {"title": "A normal video", "options": dict(OPT)})
        project("fc_off", "Suggestions off")
        out_of(STA.main, ["start", "fc_off"])
        o_off = out_of(STA.main, ["done", "fc_off", "fc_off/out/fc_off.mp4"])
    finally:
        out_of(SG.main, ["on"])
    ok(off_l == "" and "fc_off done join" in o_off.splitlines() and "FRESH CHAT" not in o_off and "NEXT STEP" not in o_off
       and STA.fresh_chat_line("fc_n", {"title": "A normal video", "options": dict(OPT)}).startswith("FRESH CHAT:")
       and STA.fresh_chat_line("_scratch", {"title": "A scratch", "options": dict(OPT)}) == "",
       "suggestions turned off (python -m studio.suggest off): no FRESH CHAT line, like the NEXT STEP question - the video is done "
       "as before; back on: the line again; the tool's own scratch project never gets one")
    # ================================================================ 2. the batch queue
    print("2. the batch queue: the fresh chat said ONCE at its start - never a stop between videos")
    bq = read(".claude", "skills", "batch-queue", "SKILL.md")
    s3 = next((x for x in bq.splitlines() if x.startswith("3. **A fresh chat for each video**")), "")
    ok(s3 and "say it ONCE, in one line, at the start of the queue" in s3 and "continue with the next video in my queue" in s3
       and "never again between videos" in s3 and "re-reads the whole chat" in s3
       and "when you are at the PC, say 'stop after this video' here, then in a new chat say: continue with the next video in my "
           "queue" in s3 and "when one is done" not in s3,
       "the skill's step 3: a fresh chat for each video - said once at the queue's start (why: every step re-reads the chat), "
       "never again between videos; the tip: 'stop after this video' here FIRST, then the new chat (this chat starts the next one "
       "at once - never two chats on one queue)")
    s2 = next((x for x in bq.splitlines() if x.startswith("2. Ask NOTHING between videos")), "")
    s5 = next((x for x in bq.splitlines() if x.startswith("5. If the Claude usage limit is close")), "")
    ok("FRESH CHAT line is the member's tip, never a stop" in s2 and "in a NEW chat" in s5
       and s2.startswith("2. Ask NOTHING between videos (not the effort either: with no choice saved, the brain decides it by itself "
                         "- never asked"),
       "step 2: done's FRESH CHAT line never stops the queue (main's own words stay: nothing asked between videos, not the effort "
       "either - the brain decides it); step 5: the stop before the usage limit names a NEW chat")
    ok('unless the member said "stop after this video": then finish the one in progress (its `app.status done`), start no other, '
       'and name the next one' in s2 and s2.index("stop after this video") > s2.index("then start the next one immediately"),
       "step 2: their 'stop after this video' = the one in progress is finished (app.status done), no other starts, the next one "
       "is named (their new chat makes it)")
    s1 = next((x for x in bq.splitlines() if x.startswith("1. `python -m app.status list`")), "")
    ok("A request still `running` from an earlier chat" in s1 and "ask the member ONCE whether that chat is closed" in s1
       and "it comes first, carried on from its step (`python -m app.status check <slug>`" in s1
       and "start nothing here (never two chats on one queue)" in s1 and '"stop after this video" there' in s1
       and "ask ONCE, at the start of the queue" not in bq
       and "An `[Autopilot]` row, waiting or running: `python -m studio.autopilot todo` first, before that question" in s1
       and "leave that row to the night shift and never carry it on here" in s1
       and "night shift first only on the member's yes" in s1 and s1.index("studio.autopilot todo") > s1.index("is closed")
       and "\"Claude's night shift is making it\" for that title" in s1
       and "Claude's night shift is making it (since" in read("studio", "autopilot.py"),
       "step 1: a request still running from an earlier chat (the usage limit, a closed chat) - asked once whether that chat is "
       "closed: it comes first, carried on from its step; else nothing starts here ('stop after this video' there first) - never "
       "skipped, never made by two chats; an [Autopilot] row (waiting or running) - studio.autopilot todo first, before that "
       "question: the video Claude's night shift is making is left to it (todo's own words), never carried on by a 2nd Claude")
    # ================================================================ 3. the upload
    print("3. the upload: done's FRESH CHAT line is its one word - the youtube-post skill keeps main's own words")
    yp = read(".claude", "skills", "youtube-post", "SKILL.md")
    body = yp[yp.index("\n---", 3) + 4:]
    ok("(NEXT STEP's Post it, picked here, posts here - no second word about it). A batch queue goes on here." in f1
       and "NEXT STEP" not in fw,
       "done's line names the upload once for this video: NEXT STEP's 'Post it on YouTube for me', picked in this chat, posts here "
       "- no second word about a fresh chat (a video made for the other PC: no upload words)")
    ok("NEW chat" not in yp and "fresh chat" not in yp.lower()
       and "(app/static/videopost.js -> app/videopost_api.py -> studio/videopost.py)" in yp and "moved here 2026-11-22" in yp
       and "walked end to end on a real 21-minute upload on 2026-11-20" in yp
       and "the builder PC's real test, 2026-11-21: its checks found about 40 wrong shots" in yp,
       "youtube-post: no second fresh-chat line (done's said it once) - its own words as main has them (the box's file chain, its "
       "dates: room in this skill goes to its licence line first)")
    ok(len(body) <= 19_000 and len(yp) < 19_900,
       f"youtube-post stays inside KEEP ({len(body):,} of 19,000 characters of its body) and under the compaction cut "
       f"({len(yp):,} < 19,900)")
    # ================================================================ 4. What's new
    print("4. What's new: one entry for the fresh chat, among the features, in plain words")
    wn = json.loads(read("library", "whatsnew.json"))
    ids = [e.get("id") for e in wn]
    fix = next((i for i, e in enumerate(wn) if str(e.get("title", "")).startswith(("Fix:", "Fixes:"))), len(wn))
    e4 = next((e for e in wn if e.get("id") == "2026-11-28-fresh-chat"), {})
    t4 = json.dumps(e4, ensure_ascii=False)
    ok(e4 and ids.count(e4["id"]) == 1 and ids.index(e4["id"]) < fix and e4.get("try") and len(e4.get("items") or []) >= 2
       and "new chat" in t4.lower() and "continue with the next video in my queue" in t4 and "stop after this video" in t4
       and not any(x in t4 for x in (".py", "app.status", "studio.", "FRESH CHAT", "--")),
       "What's new: 2026-11-28-fresh-chat once, above every Fix, with its items and a try line - plain words, no command")
finally:
    YL.update_stop, RR.ensure = keep_us, keep_rr
    shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)")
