"""COUNTER MAPPING (studio/mapping.py, 2026-11-08): their video -> contact sheets every 2 s with the time on each tile + one timeline
prompt per agent (timeline), their rows + our shots -> one mapping prompt per part of our video (map), the agents' rows -> the graphics
split's g<k>.json (the first pass kept as g<k>.first.json, merged first when it was not) -> plan_agents graphics-merge (merge).
Temp folders only; a tiny test video made with the local ffmpeg; the YouTube download, the captions read and the YouTube lock are
faked (no network, no Gemini, no claude).
  .venv\\Scripts\\python.exe tools\\mapping_selftest.py     -> "ALL OK (N checks)" or the failed checks (exit 1)
"""
import contextlib, io, json, os, shutil, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import mapping as MP, plan_agents as PA, plan_gemini as PG, styles as S, user_styles as U, motion as M

N, BAD = [0], []


def ok(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what); print("FAIL", what)


def quiet(fn, *a, **k):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = fn(*a, **k)
    return r, buf.getvalue()


def rd(p):
    return json.load(open(p, encoding="utf-8"))


AUTO_VTT = """WEBVTT
Kind: captions
Language: en

00:00:00.240 --> 00:00:02.389 align:start position:0%

30<00:00:00.560><c> seconds.</c><00:00:01.439><c> That</c><00:00:01.680><c> is</c><00:00:01.964><c> [music]</c><00:00:02.000><c> long</c>

00:00:02.389 --> 00:00:02.399 align:start position:0%
30 seconds. That is [music] long


00:00:02.399 --> 00:00:05.190 align:start position:0%
30 seconds. That is [music] long
the<00:00:02.960><c> jet</c><00:00:03.280><c> flew</c><00:00:03.600><c> from</c><00:00:04.160><c> Austin.</c>

00:00:05.190 --> 00:00:05.200 align:start position:0%
the jet flew from Austin.

"""
SRT = """1
00:00:01,000 --> 00:00:03,000
Hello there world

2
00:00:24,000 --> 00:00:26,000
The route ran to Eleuthera.
"""
THEME_PY = '''
THEME = {"accent": "#EE1B33", "css": ""}
def zzm_map_label(ctx, t0, dur, text, sub=None):
    """headline label over the picture"""
def zzm_map_routemap(ctx, t0, dur, center, span, route=(), places=(), caption=None):
    """light minimal map: center [lon, lat], span (degrees wide)"""
def zzm_map_timejump(ctx, t0, dur, text, a="", b=""):
    """a time jump on the black grid"""
def zzm_map_split(ctx, t0, dur, label_a, label_b, img_a=None, img_b=None, src=None):
    """two pictures, each with a small tag"""
def zzm_map_numtag(ctx, t0, dur, value, label):
    """a counted number + label"""
TEMPLATES = [zzm_map_label, zzm_map_routemap, zzm_map_timejump, zzm_map_split, zzm_map_numtag]
STYLE = {"name": "ZZM Map", "niche": "test", "formats": ["long"], "shot_len": "3-5", "plan": {"burns": 0},
 "planner": "STYLE: ZZM MAP (test)\\n- On the footage:\\n"
            '  {{"type":"zzm_map_label","text":"<2-4 WORDS>"}} names what is on screen\\n'
            '  {{"type":"zzm_map_numtag","value":<number>,"label":"<UNIT>"}} a number\\n'
            "- Full-screen beats (the template draws its own page):\\n"
            '  {{"type":"zzm_map_routemap","center":[lon,lat],"span":<deg>,"route":[[lon,lat],[lon,lat]]}} where it went\\n'
            '  {{"type":"zzm_map_timejump","text":"<6 MONTHS LATER>","a":"<A>","b":"<B>"}} a jump in time\\n'
            '  {{"type":"zzm_map_split","label_a":"<A>","label_b":"<B>","img_a":"media:<shot id>","img_b":"media:<shot id>"}} two compared\\n'}
'''


class FakeLock:                                       # the YouTube lock, recorded (never research/.yt.lock)
    used = []

    def __init__(self, what=None):
        self.what = what

    def __enter__(self):
        FakeLock.used.append(("lock", self.what)); return self

    def __exit__(self, *a):
        return False


@contextlib.contextmanager
def fake_downloading(what):
    FakeLock.used.append(("downloading", what))
    yield


TMP = tempfile.mkdtemp(prefix="map_selftest_")
saved = dict(dir=U.DIR, pack=U.PACK, root=MP.ROOT)
try:
    # ---- their words: YouTube's rolling automatic captions, a plain .srt
    vt = os.path.join(TMP, "auto.vtt"); open(vt, "w", encoding="utf-8").write(AUTO_VTT)
    sr = os.path.join(TMP, "plain.srt"); open(sr, "w", encoding="utf-8").write(SRT)
    w = MP.vtt_words(vt)
    ok([x for _, x in w] == ["30", "seconds.", "That", "is", "long", "the", "jet", "flew", "from", "Austin."]
       and w[0][0] == 0.24 and w[1][0] == 0.56 and w[-1][0] == 4.16,
       f"auto captions: each word once at its own time, the repeated lines and [music] out ({w})")
    w2 = MP.vtt_words(sr)
    ok([x for _, x in w2][:3] == ["Hello", "there", "world"] and w2[0][0] == 1.0 and abs(w2[1][0] - 1.67) < 0.01
       and w2[3][0] == 24.0, f"a plain .srt: the cue's words spread over its length ({w2[:4]})")
    ok(MP.word_lines(w, 0, 99) == ["0:00 | 30 seconds. That is long the jet flew from Austin."] and MP.word_lines(w, 3, 99) ==
       ["0:03 | flew from Austin."], "their words as 'm:ss | words' lines, only the window's")
    ok(MP.secs("12:34") == 754 and MP.secs("1:02:03") == 3723 and MP.secs("754.5") == 754.5 and MP.secs("start") is None
       and MP.fmt(754.97) == "12:35" and MP.fmt(3723) == "1:02:03" and MP.fmt(9) == "0:09" and MP.fmt1(59.96) == "1:00.0"
       and MP.fmt1(3725.2) == "1:02:05.2" and MP.fmt1(25) == "0:25.0", "times: m:ss / h:mm:ss both ways, a cut as m:ss.s")

    # ---- a test style + a test project
    U.DIR, U.PACK = os.path.join(TMP, "user_styles"), os.path.join(TMP, "pack")
    sd = os.path.join(U.DIR, "zzm_map")
    os.makedirs(os.path.join(sd, "research"))
    open(os.path.join(sd, "theme.py"), "w", encoding="utf-8").write(THEME_PY)
    json.dump({"id": "zzm_map", "name": "ZZM Map", "status": "ready", "created": 1, "files": []}, open(os.path.join(sd, "request.json"), "w"))
    U.register(M)
    st = S.get("zzm_map")
    ok(st and st.get("user"), "the test style loads")
    os.chdir(TMP)
    MP.ROOT = TMP                                       # (script_lab/sources lookups go to the temp folder)
    P = os.path.join("projects", "mv")
    os.makedirs(os.path.join(P, "review"))
    os.makedirs(os.path.join(P, "media"))

    # ---- timeline: a 64 s test video with hard cuts at 25 s and 34 s
    vid = os.path.join(TMP, "their.mp4")
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=10:d=25", "-f", "lavfi", "-i",
                        "color=c=red:s=320x180:r=10:d=9", "-f", "lavfi", "-i", "testsrc=s=320x180:r=10:d=30", "-filter_complex",
                        "[0:v][1:v][2:v]concat=n=3:v=1:a=0[v]", "-map", "[v]", "-c:v", "libx264", "-pix_fmt", "yuv420p", vid],
                       capture_output=True, text=True)
    have_ff = r.returncode == 0 and os.path.exists(vid)
    if not have_ff:
        print("(no ffmpeg here: the timeline's sheets are not checked)")
    else:
        try:
            quiet(MP.timeline, "nope", vid); code = 0
        except SystemExit as e:
            code = e.code
        ok(code and "no project nope" in str(code), "timeline refuses a project that does not exist")
        open(os.path.join(P, "review", "comp_timeline_1.md"), "w").write("old rows of another video")
        comp, out = quiet(MP.timeline, "mv", vid, sr, 3)
        rv = os.path.join(P, "review")
        sheets = sorted(f for f in os.listdir(rv) if f.startswith("comp_") and f.endswith(".jpg"))
        ok(len(comp["parts"]) == 3 and sheets == ["comp_1_01.jpg", "comp_2_01.jpg", "comp_3_01.jpg"]
           and abs(comp["duration"] - 64) < 0.5, f"3 parts of 64 s, one sheet each ({sheets}, {comp['duration']})")
        ok(any(abs(c - 25) < 0.3 for c in comp["cuts"]) and any(abs(c - 34) < 0.3 for c in comp["cuts"]),
           f"the scene cuts at 25 and 34 s ({comp['cuts']})")
        from PIL import Image
        with Image.open(os.path.join(rv, "comp_1_01.jpg")) as im:
            size = im.size
        ok(size[0] == MP.COLS * MP.TILE_W and size[1] > 300, f"a sheet: 6 tiles of 384 px a row ({size})")
        t2 = open(os.path.join(rv, "comp_timeline_2.prompt.md"), encoding="utf-8").read()
        ok(t2.startswith("# Their timeline, part 2 of 3") and "YOUR WINDOW: 0:21-0:42" in t2 and "comp_2_01.jpg - 0:22-0:42" in t2
           and "projects/mv/review/comp_timeline_2.md" in t2 and "m:ss | ~dur | DEVICE KIND |" in t2,
           "a timeline prompt: its window, its sheet with the times it shows, its one output file and row layout")
        ok("0:25.0" in t2.split("## Scene cuts")[1].split("\n")[0] and "0:24 | The route ran to Eleuthera." in t2
           and "Hello there" not in t2, "...the scene cuts and their words of its window only")
        ok(all(k in t2 for k, _ in MP.KINDS) and "-m studio.mapping frame mv" in t2 and "STOP" in t2,
           "...every device kind to look for, the frame command for small text, the STOP block")
        ok(not os.path.exists(os.path.join(rv, "comp_timeline_1.md")) and os.path.exists(os.path.join(rv, "comp_words.json"))
           and rd(os.path.join(rv, "comp.json"))["video"] == os.path.abspath(vid),
           "an agent's rows of another video are removed; comp.json / comp_words.json written")
        ok("ONE message with 3 Agent calls" in out and "comp_timeline_<k>.prompt.md" in out and "studio.mapping map mv" in out
           and 'subagent_type "mapping-part" (Sonnet without CLAUDE.md' in out,
           "timeline prints the launch line")
        open(os.path.join(rv, "comp_timeline_2.md"), "w").write("# rows\n")
        quiet(MP.timeline, "mv", None, sr, 3)
        ok(os.path.exists(os.path.join(rv, "comp_timeline_2.md")), "the same video again: the agents' rows stay")
        fr, _ = quiet(MP.frame, "mv", ["0:30", "12"])
        ok(len(fr) == 2 and all(os.path.exists(f) for f in fr) and fr[0].endswith("comp_f_30.jpg"),
           "frame: full-size frames of their video at m:ss / seconds")

        # ---- a YouTube link: linkdl at 720p under the download mark, the Script Reaper's captions first (all faked)
        from studio import linkdl, ytlock, scripter
        keep = (linkdl.check, linkdl.is_youtube, linkdl.download, ytlock.downloading, ytlock.YtLock, scripter.fetch)
        calls = []

        def fake_download(url, out, progress=None, max_h=1080, max_s=0, **k):
            calls.append((url, out, max_h)); shutil.copy(vid, out)
            return {"title": "Their Video", "uploader": "Their Channel", "duration": 64}

        def fake_fetch(url, with_channel=True):
            d = os.path.join(TMP, "script_lab", "sources", "AbCdEfGhIjK"); os.makedirs(d, exist_ok=True)
            open(os.path.join(d, "sub.en-orig.vtt"), "w", encoding="utf-8").write(AUTO_VTT)
            calls.append(("fetch", with_channel)); return d
        try:
            linkdl.check = lambda u: (u, None)
            linkdl.is_youtube = lambda u: True
            linkdl.download = fake_download
            ytlock.downloading, ytlock.YtLock, scripter.fetch = fake_downloading, FakeLock, fake_fetch
            FakeLock.used.clear()
            c2, _ = quiet(MP.timeline, "mv", "https://www.youtube.com/watch?v=AbCdEfGhIjK", None, 2)
            ok(calls[0][2] == 720 and calls[0][1].endswith(os.path.join("ref", "comp_AbCdEfGhIjK.mp4"))
               and FakeLock.used[0][0] == "downloading" and ("lock", None) in FakeLock.used and ("fetch", False) in calls,
               f"a YouTube url: downloaded at 720p into ref/ under the download mark, its captions read under the YouTube lock ({calls}, "
               f"{FakeLock.used})")
            ok(c2["title"] == "Their Video" and c2["vid"] == "AbCdEfGhIjK" and c2["vtt"].endswith("sub.en-orig.vtt") and len(c2["parts"]) == 2,
               "...comp.json: title, video id, the captions file, its parts")
            calls.clear(); FakeLock.used.clear()
            quiet(MP.timeline, "mv", "https://youtu.be/AbCdEfGhIjK", None, 2)
            ok(not calls and not FakeLock.used, "a second run: the video and the captions are reused (no YouTube call, no lock)")
        finally:
            linkdl.check, linkdl.is_youtube, linkdl.download, ytlock.downloading, ytlock.YtLock, scripter.fetch = keep

    # ---- CUE STUDY (the GTA 6 gameplay section, 2026-11-11): windows, the cue prompt, its rows, the stats, the grammar, the save
    ok(MP.cue_stretches(64) == [(0.0, 64.0)] and len(MP.cue_stretches(584)) == 3 and MP.cue_stretches(584)[-1][1] == 584.0
       and MP.cue_stretches(250) == [(0.0, 250.0)], "cue windows: a short video whole, ~4 min a part (a 4:10 video is one part)")
    lw = MP.cue_stretches(4526)
    ok(len(lw) == 3 and lw[0] == (0.0, 240.0) and abs(lw[1][0] - 2036.7) < 0.1 and all(abs((b - a) - 240) < 0.01 for a, b in lw),
       f"a long video: 3 stretches of 4 min - its hook, ~45 %, ~80 % ({lw})")
    ok(MP.cue_stretches(64, "0:10-0:30, 0:40-1:30") == [(10.0, 30.0), (40.0, 64.0)], "--stretches: m:ss-m:ss, clamped to the video")
    try:
        MP.cue_stretches(64, "0:10-0:12"); code = 0
    except SystemExit as e:
        code = e.code
    ok(code and "not a stretch" in str(code), "a stretch under 5 s is refused")
    if have_ff:
        rv = os.path.join(P, "review")
        open(os.path.join(rv, "comp_timeline_2.md"), "w").write("# their rows\n")
        comp_before = sorted((f, os.path.getmtime(os.path.join(rv, f))) for f in os.listdir(rv) if f.startswith("comp"))
        cm, out = quiet(MP.cues, "mv", vid, sr, "0:00-0:30,0:30-1:04")
        cs = sorted(f for f in os.listdir(rv) if f.startswith("cue_") and f.endswith(".jpg"))
        ok(cs == ["cue_1_01.jpg", "cue_2_01.jpg"] and [(p["a"], p["b"]) for p in cm["parts"]] == [(0.0, 30.0), (30.0, 64.0)]
           and cm["game"] == "gta5", f"cues: its own sheets per window ({cs}, {cm['parts']})")
        c1 = open(os.path.join(rv, "cue_timeline_1.prompt.md"), encoding="utf-8").read()
        c2 = open(os.path.join(rv, "cue_timeline_2.prompt.md"), encoding="utf-8").read()
        ok(c2.startswith("# Cue study, part 2 of 2") and "YOUR WINDOW: 0:30-1:04" in c2 and "cue_2_01.jpg" in c2
           and "projects/mv/review/cue_timeline_2.md" in c2 and "| LINE KIND | their words | ON SCREEN | framing | mode | HUD |" in c2
           and all(k in c2 for k, _ in MP.CUE_KINDS) and "frame mv <m:ss> [<m:ss> ...] --cues" in c2 and "## PATTERNS" in c2
           and "plain gameplay INCLUDED" in c2,
           "a cue prompt: its window, its sheet, its one output file, the row layout, every line kind, the frame command, PATTERNS")
        ok("0:24 | The route ran to Eleuthera." in c1 and "Eleuthera" not in c2 and "GTA 5 gameplay video" in c1,
           "...their words of its window only")
        comp_after = sorted((f, os.path.getmtime(os.path.join(rv, f))) for f in os.listdir(rv) if f.startswith("comp"))
        ok(comp_after == comp_before and any(f == "comp_timeline_2.md" for f, _ in comp_after),
           "the cue study never touches the counter timeline's files (its rows, sheets, comp.json)")
        ok("ONE message with 2 Agent calls" in out and "cuegrammar" in out and 'subagent_type "mapping-part"' in out,
           "cues prints the launch line (the project agent mapping-part, 2026-11-28)")
        open(os.path.join(rv, "cue_timeline_1.md"), "w").write("# rows\n")
        quiet(MP.cues, "mv", None, sr, "0:00-0:30,0:30-1:04")
        ok(os.path.exists(os.path.join(rv, "cue_timeline_1.md")), "the same video + windows again: the agents' rows stay")
        quiet(MP.cues, "mv", None, sr, "0:00-0:20")
        ok(not os.path.exists(os.path.join(rv, "cue_timeline_1.md")), "other windows: the old rows go")
        fr, _ = quiet(MP.frame, "mv", ["0:12"], cues=True)
        ok(fr[0].endswith("cue_f_12.jpg") and os.path.exists(fr[0]), "frame --cues: a full-size frame of the cue video")
    CZ = os.path.join("projects", "cz", "review")
    os.makedirs(CZ)
    open(os.path.join(CZ, "cue_timeline_1.md"), "w", encoding="utf-8").write(
        "# Cue timeline 1: 0:00-4:00\n"
        "m:ss | ~dur | LINE KIND | their words | ON SCREEN | framing | mode | HUD | capture | device over it\n"
        "---|---|---|---|---|---|---|---|---|---\n"
        "0:03 | ~4 s | HOOK | \"25 secret places\" | FILLER: drive along the coast at sunset | aerial / drone | cinematic camera | off | "
        "Rockstar Editor / director mode | title card \"25 SECRETS\"\n"
        "| 0:41 | ~6 s | WHERE | under the pier | wide of the pier -> hidden ladder = the place named | wide / establishing, tracking / "
        "follow | third person | minimap only | live play recording | text label \"PIER | WEST\" |\n"
        "1:02 | ~3 s | where | go at night | pause map, waypoint on the pier | static | pause map | menu / map UI | live play recording | "
        "map pin\n"
        "\n## PATTERNS\n- every WHERE = pause map then the drive-up (2 of 2)\n- hooks are cinematic\n")
    open(os.path.join(CZ, "cue_timeline_2.md"), "w", encoding="utf-8").write(
        "4:10 | ~8 s | PROOF | it works | the car lands on the roof = the jump named | wide | third person | HUD on | live play | none\n"
        "not a row\n"
        "4:20 | ~3 s | PROOF | and again | the car lands again -> a street drive (FILLER) | wide | third person | HUD on | live play | none\n")
    json.dump({"vid": "AbCdEfGhIjK", "channel": "Their Channel", "title": "25 Secret Places"}, open(os.path.join(CZ, "cue.json"), "w"))
    rows_c, pats_c = MP.read_cues("cz")
    ok([r["t"] for r in rows_c] == [3, 41, 62, 250, 260] and [r["kind"] for r in rows_c] == ["HOOK", "WHERE", "WHERE", "PROOF", "PROOF"]
       and rows_c[1]["device"] == 'text label "PIER | WEST"' and rows_c[1]["hud"] == "minimap only"
       and rows_c[0]["words"] == "25 secret places" and rows_c[3]["dur"] == 8.0
       and pats_c == {1: ["every WHERE = pause map then the drive-up (2 of 2)", "hooks are cinematic"]},
       f"cue rows read: header / separator / PATTERNS out, kinds upper-cased, a '|' in the device kept, the patterns per part "
       f"({rows_c}, {pats_c})")
    stc = MP.cue_stats(rows_c)
    ok(list(stc)[0] == "WHERE" and stc["WHERE"]["n"] == 2 and stc["WHERE"]["share"] == 0.4 and stc["HOOK"]["filler"] == 1.0
       and stc["WHERE"]["hud"][0] == "minimap only 50%" and stc["PROOF"]["hud"] == ["on 100%"] and stc["WHERE"]["cuts"] == 1.5,
       f"cue stats per line kind: share, filler, HUD as whole words ('minimap only' is never 'on'), pictures a line ({stc})")
    ok(stc["PROOF"]["filler"] == 0.5 and stc["WHERE"]["filler"] == 0.0,
       "...a row marked FILLER anywhere in ON SCREEN counts as filler ('... (FILLER)'), not only 'FILLER:' at the start")
    FD = os.path.join(TMP, "library", "gta6", "formats")
    os.makedirs(FD)
    json.dump({"name": "Secrets", "promise": "hidden places", "structure": ["hook", "entries"]},
              open(os.path.join(FD, "zz_secrets.json"), "w"), indent=1)
    json.dump({"name": "Tips"}, open(os.path.join(FD, "zz_tips.json"), "w"), indent=1)
    try:
        quiet(MP.cuegrammar, "zz_secrets", ["mv_nocues"]); code = 0
    except SystemExit as e:
        code = e.code
    ok(code and "no cue rows" in str(code), "cuegrammar refuses a video without cue rows")
    try:
        quiet(MP.cuegrammar, "Bad Id", ["cz"]); code = 0
    except SystemExit as e:
        code = e.code
    ok(code and "not a format id" in str(code), "cuegrammar refuses a format id that is no file name")
    stg, out = quiet(MP.cuegrammar, "zz_secrets", ["cz"])
    gd = os.path.join(TMP, "research", "gta_cues", "zz_secrets")
    gp = open(os.path.join(gd, "CUE_GRAMMAR.prompt.md"), encoding="utf-8").read()
    ok(rd(os.path.join(gd, "stats.json"))["rows"] == 5 and "(Secrets)" in gp and "Format promise: hidden places" in gp
       and "- WHERE: 2 lines (40%)" in gp and "every WHERE = pause map" in gp and "AbCdEfGhIjK | 0:41 | 6 s | WHERE |" in gp
       and "research/gta_cues/zz_secrets/cue_grammar.json" in gp and "STOP" in gp and "cuesave zz_secrets" in out,
       "cuegrammar: stats.json + one prompt with the format's promise, the counts, the patterns, every row and the save line")
    gj = os.path.join(gd, "cue_grammar.json")
    json.dump({"format": "zz_secrets", "kinds": [{"kind": "WHERE", "share": 0.5, "shows": "pause map, then the drive-up", "shots": "2",
                                                  "secs": "4-6", "extra": "x"}],
               "rules": ["never a WHERE without the place on screen"], "capture_how": ["hold 6-10 s"], "filler": "a coastal drive"},
              open(gj, "w"))
    quiet(MP.cuesave, "zz_secrets", gj, ["zz_tips"])
    f1, f2 = rd(os.path.join(FD, "zz_secrets.json")), rd(os.path.join(FD, "zz_tips.json"))
    ok(f1["cue_grammar"]["kinds"] == [{"kind": "WHERE", "share": 0.5, "shows": "pause map, then the drive-up", "shots": "2",
                                       "secs": "4-6"}]
       and f1["name"] == "Secrets" and f1["promise"] == "hidden places" and f2["cue_grammar"] == f1["cue_grammar"]
       and f1["cue_grammar"]["rules"] == ["never a WHERE without the place on screen"] and f1["cue_grammar"]["filler"] == "a coastal drive",
       "cuesave: the checked grammar (unknown keys out) into the format's catalogue and the --also formats, the rest of it kept")
    long_rule = "A WHERE line shows the place itself within 1 s, wide with the minimap, then the entrance; " * 4   # ~360 characters
    json.dump({"kinds": [{"kind": "WHERE", "shows": "x " * 200}], "rules": [long_rule, "y " * 600], "capture_how": ["z " * 300],
               "filler": "f " * 250}, open(gj, "w"))
    _, outl = quiet(MP.cuesave, "zz_secrets", gj)
    g2 = rd(os.path.join(FD, "zz_secrets.json"))["cue_grammar"]
    ok(g2["rules"][0] == long_rule.strip() and len(g2["kinds"][0]["shows"]) == 399 and len(g2["capture_how"][0]) == 599
       and len(g2["filler"]) == 499 and g2["rules"][1].endswith(" ...") and len(g2["rules"][1]) <= MP.GRAMMAR_FIELD_MAX + 4
       and "WARNING: cut at" in outl and "rule 2" in outl,
       "cuesave keeps whole rules / lines / filler (no 240-char cut); only a runaway field is cut, at a word, and said")
    json.dump({"kinds": [{"kind": "WHERE"}]}, open(gj, "w"))
    try:
        quiet(MP.cuesave, "zz_secrets", gj); code = 0
    except SystemExit as e:
        code = e.code
    ok(code and "needs" in str(code), "cuesave refuses a line kind without what it shows")
    json.dump({"kinds": [{"kind": "WHERE", "shows": "x"}]}, open(gj, "w"))
    try:
        quiet(MP.cuesave, "nope_fmt", gj); code = 0
    except SystemExit as e:
        code = e.code
    ok(code and "no GTA format nope_fmt" in str(code), "cuesave refuses a format that does not exist")

    # ---- our video: words, a plan in the test style, footage
    words, t, texts = [], 0.0, []
    for i in range(60):
        s = ("The jet flew from Austin to Eleuthera in the Bahamas." if i == 10 else "Six months later the same jet came back." if i == 40
             else f"It climbed to 41,000 feet over the Gulf." if i == 25 else f"Sentence {i} tells the story onward.")
        for x in s.split():
            words.append({"w": x, "s": round(t, 2), "e": round(t + 0.3, 2)}); t += 0.35
        t += 0.4
    json.dump({"duration": round(t, 2), "words": words}, open(os.path.join(P, "words.json"), "w"))
    sents = PG.sentences(words)
    shots = [{"id": i + 1, "start": x["s"] if i else 0.0, "kind": "video", "queries": ["q"], "must_show": "m", "overlays": []}
             for i, x in enumerate(sents)]
    shots[3]["template"] = {"type": "zzm_map_label", "text": "A LABEL"}
    shots[5]["overlays"] = [{"type": "lower_third", "at": 0.5, "at_word": "Sentence", "kicker": "K", "text": "a caption"}]
    json.dump({"style": "zzm_map", "subject": "", "shots": shots}, open(os.path.join(P, "plan.json"), "w"))
    json.dump({"options": {"style": "zzm_map", "rules": "Never show a logo."}}, open(os.path.join(P, "job.json"), "w"))
    open(os.path.join(P, "media", "shot_2.mp4"), "wb").write(b"x")
    src = {str(s["id"]): {"kind": "video", "file": f"media/shot_{s['id']}.mp4", "title": f"Film {s['id']}"} for s in shots}
    src["8"] = {"kind": "card", "file": None, "platform": "none"}
    src.pop("9")
    json.dump(src, open(os.path.join(P, "sources.json"), "w"))
    open(os.path.join(P, "media", "shot_12.mp4"), "wb").write(b"y")
    st12 = os.stat(os.path.join(P, "media", "shot_12.mp4"))
    json.dump([{"id": 12, "ok": False, "severity": "hard", "problem": "a different airplane",
                "seen": ["youtube", "x", 0, 1, "media/shot_12.mp4", [st12.st_size, int(st12.st_mtime)]]}],
              open(os.path.join(P, "review", "misses.json"), "w"))
    json.dump({"title": "Their Video", "channel": "Their Channel", "duration": 600.0}, open(os.path.join(P, "review", "comp.json"), "w"))
    json.dump({"words": [[30.0, "Austin"], [31.0, "Eleuthera"]]}, open(os.path.join(P, "review", "comp_words.json"), "w"))
    for f in os.listdir(os.path.join(P, "review")):
        if f.startswith("comp_timeline_"):
            os.remove(os.path.join(P, "review", f))
    open(os.path.join(P, "review", "comp_timeline_1.md"), "w", encoding="utf-8").write(
        "# Their timeline 1: 0:00-5:00\nstart | ~dur | DEVICE KIND | what it shows | their words then\n---|---|---|---|---\n"
        "0:30 | ~6 s | MAP (route) | red arc Austin -> North Eleuthera | \"their destination is Eleuthera, a small airport\"\n"
        "| 1:10 | ~4.5 s | BIG NUMBER | \"41,000\" top-left | \"it settles at 41,000 ft over the Gulf\" |\n")
    open(os.path.join(P, "review", "comp_timeline_2.md"), "w", encoding="utf-8").write(
        "4:50 | ~5 s | TIME PLATE / TIME JUMP | \"6 MONTHS LATER\" | six months later | a | b\nnot a row\n")
    rows_t = MP.read_timeline("mv")
    ok([r["t"] for r in rows_t] == [30, 70, 290] and rows_t[1]["dur"] == 4.5 and rows_t[1]["kind"] == "BIG NUMBER"
       and rows_t[2]["words"] == "six months later | a | b", f"their rows read: header / separator / other lines out, a table's "
       f"pipes, a '|' in the last cell kept ({rows_t})")

    # ---- map
    try:
        quiet(MP.map_, "nope"); code = 0
    except SystemExit as e:
        code = e.code
    ok(code and "no plan.json" in str(code), "map refuses a project without a plan")
    made, out = quiet(MP.map_, "mv", 3)
    mm = rd(os.path.join(P, "plan_parts", "mapmeta.json"))
    pr = {p["k"]: open(os.path.join(P, "plan_parts", f"map_{p['k']}.prompt.md"), encoding="utf-8").read() for p in mm["parts"]}
    ok(len(mm["parts"]) == 3 and sum(p["shots"] for p in mm["parts"]) == len(shots) and mm["rows"] == 3,
       f"map: our shots in 3 parts by time, every shot in one ({[p['shots'] for p in mm['parts']]})")
    p1, p2 = pr[1], pr[2]
    ok(p1.startswith("# Counter mapping, part 1 of 3") and "projects/mv/plan_parts/map_1.json" in p1 and "STOP" in p1
       and '"Their Video" (Their Channel)' in p1, "a map prompt: its one output file, the STOP block, their video named")
    ok("\n11 | " in p1 and "\n41 | " not in p1 and "## Context only" in p1, "...our shots of its part only (+ 2 neighbours as context)")
    ok("| CARD - no footage |" in p1 and "| not fetched yet |" in p1 and "| WEAK: a different airplane |" in p1
       and "| video: Film 2 |" in p1, "...each shot's footage: its source, CARD, WEAK (the review's miss on the same clip), not fetched")
    tl = p1.split("## THEIR TIMELINE")[1]
    ok("all 3 moments" in tl and "* 0:30 | ~6 s | MAP (route)" in tl and "shot 11 (" in tl and "eleuthera" in tl.lower()
       and "4:50 | TIME PLATE" in tl, "...ALL their moments, '*' = a likely beat of this part with the shot that shares its names")
    ok("* 4:50 |" in pr[3] or "* 4:50 |" in pr[2], "the time jump's beat (six months later) marked in the part that says it")
    ok("Never show a logo." in p1 and PA.GFX_NUM_RULE in p1 and "OUR facts" in p1 and "hedge" in p1 and "No text cards" in p1,
       "...the member's rules, the merge's number rule, our facts / hedges / no text cards")
    ok("zzm_map_routemap(center, span" in p1 and "[pure graphic]" in next(x for x in p1.split("\n") if x.startswith("- zzm_map_routemap("))
       and '"img_a":"media:<shot id>"' in p1 and "## FOOTAGE you can point a picture at" in p1 and "\n2 | video | Film 2" in p1,
       "...the style's templates (the map offered, the split's media lines kept) and the footage a picture may point at")
    ok("FULL-SCREEN template" in p1 and "zzm_map_routemap, zzm_map_split, zzm_map_timejump" in p1,
       "...the full-screen templates for a CARD / WEAK shot")
    # 2026-11-15 review (R4, group 2): the mapping's rows replace the graphics pass's templates, and neither its example nor its rules
    # asked for an at_word - every mapped template came on with its shot, seconds before its word
    mex = json.loads(p1.split("like this (no comments in the file):\n", 1)[1].split("\n", 1)[0])
    ok((mex["shots"][0].get("template") or {}).get("at_word") and 'Every template has "at_word"' in p1
       and "THAT shot's words in the table" in p1,
       f"...and asks every template for its at_word: its example template has one, the rule says so ({mex['shots'][0].get('template')})")
    ok("ONE message with 3 Agent calls" in out and "studio.mapping merge mv" in out and 'subagent_type "mapping-part"' in out,
       "map prints the launch line (the project agent mapping-part: Sonnet without CLAUDE.md, 2026-11-28)")

    # ---- merge
    pd = os.path.join(P, "plan_parts")
    logs = []
    ok(MP.merge("mv", log=logs.append) is None and any("NOT DONE: map_1, map_2, map_3" in x for x in logs),
       "merge before the agents: NOT DONE, nothing written")
    quiet(PA.graphics, "mv", 2)                       # the graphics split + its first pass (not merged yet)
    gm = rd(os.path.join(pd, "gmeta.json"))
    own = {i: p["k"] for p in gm["parts"] for i in p["ids"]}
    first = {1: [{"id": 4, "template": None}, {"id": 5, "template": {"type": "zzm_map_label", "text": "FIRST PASS"}}],
             2: [{"id": 45, "template": {"type": "zzm_map_label", "text": "FIRST TWO"}}]}
    for p in gm["parts"]:
        json.dump({"shots": [r for r in first.get(p["k"], []) if own.get(r["id"]) == p["k"]]}, open(os.path.join(pd, f"g{p['k']}.json"), "w"))
    rows = {1: [{"id": "11", "template": {"type": "zzm_map_routemap", "center": [-87.0, 28.0], "span": 25,
                                          "route": [[-97.7, 30.2], [-76.7, 25.5]]}, "overlays": [], "why": "their 0:30 MAP"},
                {"id": 12, "template": {"type": "zzm_map_split", "label_a": "A", "label_b": "B", "img_a": "media:2", "img_b": "media:9"},
                 "why": "x"},
                {"id": 6, "template": {"type": "zzm_map_label", "text": "media:2"}},
                {"id": 3, "template": None, "why": "crowded"},
                {"id": 11, "template": {"type": "zzm_map_label", "text": "TWICE"}},
                {"id": 999, "template": {"type": "zzm_map_label", "text": "NO SUCH SHOT"}},
                {"id": 7, "template": "not a template"},
                {"id": 13}],
            2: [{"id": 26, "template": {"type": "zzm_map_numtag", "value": 41000, "label": "FEET"}},
                {"id": 27, "template": {"type": "zzm_map_numtag", "value": 52000, "label": "FEET"}}]}
    for k in (1, 2):
        json.dump({"shots": rows[k]}, open(os.path.join(pd, f"map_{k}.json"), "w"))
    logs = []
    ok(MP.merge("mv", log=logs.append) is None and any("NOT DONE: map_3" in x and "--partial" in x for x in logs),
       "a map part missing: NOT DONE, nothing merged")
    ok(not os.path.exists(os.path.join(pd, "g1.first.json")), "...and the first pass untouched")
    logs = []
    plan = MP.merge("mv", partial=True, log=logs.append)
    by = {s["id"]: s for s in plan["shots"]} if plan else {}
    ok(plan is not None and any("not merged yet - merging only those first" in x for x in logs)
       and by[5].get("template", {}).get("text") == "FIRST PASS" and "template" not in by[4],
       "the graphics pass not merged yet: merged first (its rows never lost)")
    ok(rd(os.path.join(pd, "g1.first.json"))["shots"] == [r for r in first[1] if own.get(r["id"]) == 1]
       and [r["id"] for r in rd(os.path.join(pd, f"g{own[11]}.json"))["shots"]][:1] == [11],
       "the first pass kept as g<k>.first.json; g<k>.json = the map rows of that graphics part")
    ok(by[11]["template"]["type"] == "zzm_map_routemap" and by[11].get("overlays") == [] and "template" not in by[3]
       and by[26]["template"]["value"] == 41000, "map rows merged: a template set (its overlays cleared), null = removed")
    own12 = os.path.join(P, "media", "shot_12_img_a.mp4")
    ok(by[12]["template"].get("img_a") == "projects/mv/media/shot_12_img_a.mp4" and os.path.isfile(own12)
       and open(own12, "rb").read() == b"x" and "img_b" not in by[12]["template"]
       and any("img_b 'media:9' left out (that shot has no footage on disk)" in x for x in logs),
       "F4: a media:<shot id> picture (only for a shot whose footage is on disk) becomes shot 12's OWN copy of that file - a later "
       "device / re-cut of shot 2 never crashes or swaps it")
    t_, n_ = MP._media_ok({"type": "compare_panels", "img_a": "media:2", "left": "A"}, src, P, 40, utpl=set())
    ok(t_ == {"type": "compare_panels", "left": "A"} and n_ and "only a member's own template" in n_[0],
       "F5: a template that is not the member's own (a shared style's compare_panels) loses its media picture and survives (its "
       "check dropped it whole)")
    keep_ut = MP._utpl
    try:
        MP._utpl = lambda: set()
        no_ml = MP._media_tpls(st)
    finally:
        MP._utpl = keep_ut
    ok(MP._media_tpls(st) == ["zzm_map_split"] and no_ml == [],
       "F5: the FOOTAGE list / media notes only for a member template that takes img_a / img_b / imgs / src (its raw signature)")
    ok(by[6]["template"] == {"type": "zzm_map_label"} or "text" not in by[6].get("template", {}),
       "a media: reference in a text key is left out")
    ok(any("shot 11 twice" in x for x in logs) and any("shot 999 is not in the graphics split" in x for x in logs)
       and any("shot 7's template is no template object" in x for x in logs) and any("shot 13 changes nothing" in x for x in logs)
       and any("left out - now graphics-merge" in x for x in logs), "rows left out, each said: twice, unknown shot, no template, nothing")
    ok("template" not in by[27] and any("52000" in x or "52,000" in x for x in logs),
       "graphics-merge's own checks apply: a number the shot does not say is dropped")
    ok(any(x.startswith("[graphics] g1 mix:") for x in logs) and any("--partial: map_3 left out" in x for x in logs),
       "...and its device mix per part; --partial names the missing map part")
    # a step after the merge changes a shot (a review card): a new mapping merge never puts the first pass back
    pl = rd(os.path.join(P, "plan.json"))
    next(s for s in pl["shots"] if s["id"] == 5).pop("template")
    json.dump(pl, open(os.path.join(P, "plan.json"), "w"))
    p3 = mm["parts"][2]["ids"]
    json.dump({"shots": [{"id": p3[2], "template": {"type": "zzm_map_timejump", "text": "LATER"}},
                         {"id": 14, "template": {"type": "zzm_map_timejump", "text": "NOT MINE"}}]}, open(os.path.join(pd, "map_3.json"), "w"))
    logs = []
    plan = MP.merge("mv", log=logs.append)
    by = {s["id"]: s for s in plan["shots"]} if plan else {}
    ok(plan is not None and "template" not in by[5] and not any("not merged yet" in x for x in logs)
       and rd(os.path.join(pd, "g1.first.json"))["shots"] == [r for r in first[1] if own.get(r["id"]) == 1],
       "a merged first pass is never applied again (a later step's edit stays); g<k>.first.json kept as it was")
    ok(by[p3[2]]["template"]["text"] == "LATER" and by[14].get("template", {}).get("text") != "NOT MINE"
       and any("map_3: shot 14 is not one of its part's shots" in x for x in logs),
       "a map agent's row for another part's shot is left out (that part's agent maps it)")
    # no graphics split at all: merge makes one
    for f in os.listdir(pd):
        if f.startswith("g"):
            os.remove(os.path.join(pd, f))
    logs = []
    plan = MP.merge("mv", log=logs.append)
    ok(plan is not None and any("no graphics split yet - making one" in x for x in logs) and os.path.exists(os.path.join(pd, "gmeta.json")),
       "no graphics split: merge makes one and merges the rows through it")

    # ---- F2 / F8: `graphics-merge --partial` merged part 1 only; part 2's agent finished later - its first pass is merged ONCE,
    # part 1's is never applied again, and a part that is neither merged nor written stops the merge
    quiet(PA.graphics, "mv", 2)
    gm = rd(os.path.join(pd, "gmeta.json"))
    g1ids, g2ids = gm["parts"][0]["ids"], gm["parts"][1]["ids"]
    touched = {3, 6, 7, 11, 12, 13, 14, 26, 27, 45, p3[2]}
    a1 = next(i for i in g1ids if i not in touched and i != 5)
    a2 = next(i for i in reversed(g2ids) if i not in touched)
    json.dump({"shots": [{"id": a1, "template": {"type": "zzm_map_label", "text": "G1 FIRST"}}]}, open(os.path.join(pd, "g1.json"), "w"))
    logs = []
    ok(PA.graphics_merge("mv", partial=True, log=logs.append) is not None
       and rd(os.path.join(pd, "gmerged.json"))["parts"] == [1], "(graphics-merge --partial: part 1 merged, the mark says [1])")
    pl = rd(os.path.join(P, "plan.json"))
    next(s for s in pl["shots"] if s["id"] == a1).pop("template")      # a later step removes part 1's graphic again
    json.dump(pl, open(os.path.join(P, "plan.json"), "w"))
    logs = []
    ok(MP.merge("mv", log=logs.append) is None and any("g2 is neither merged nor written" in x for x in logs)
       and rd(os.path.join(P, "plan.json")) == pl,
       "a part whose graphics agent is still running (no g2.json, not merged): NOT DONE - its file would overwrite the map rows")
    json.dump({"shots": [{"id": a2, "template": {"type": "zzm_map_label", "text": "PART TWO"}}]}, open(os.path.join(pd, "g2.json"), "w"))
    logs = []
    plan = MP.merge("mv", log=logs.append)
    by = {s["id"]: s for s in plan["shots"]} if plan else {}
    ok(plan is not None and by[a2].get("template", {}).get("text") == "PART TWO"
       and rd(os.path.join(pd, "g2.first.json"))["shots"][0]["template"]["text"] == "PART TWO"
       and any("part(s) g2 is not merged yet - merging only those first" in x for x in logs),
       "the late part's first pass reaches plan.json (kept as g2.first.json) - before: the backup's time said 'merged' and it was lost")
    ok("template" not in by[a1] and rd(os.path.join(pd, "g1.first.json"))["shots"][0]["template"]["text"] == "G1 FIRST",
       "part 1's first pass (already merged) is never applied a second time on top of the later edit")
    ok(rd(os.path.join(pd, "gmerged.json"))["parts"] == [1, 2], "the mark lists both parts now")

    # ---- F10: a shot review cards made a card after the split keeps it; a footage template never goes on a text-card shot
    mmeta = rd(os.path.join(pd, "mapmeta.json"))
    pool_ids = [i for i in gm["parts"][0]["ids"] if i not in touched | {a1, 5}]
    b1, b2 = pool_ids[0], pool_ids[1]
    mk = lambda sid: next(p["k"] for p in mmeta["parts"] if sid in p["ids"])

    def map_rows(rows_by_sid):
        for p in mmeta["parts"]:
            json.dump({"shots": [dict(r, id=sid) for sid, r in rows_by_sid.items() if mk(sid) == p["k"]]},
                      open(os.path.join(pd, f"map_{p['k']}.json"), "w"))
    pl = rd(os.path.join(P, "plan.json"))
    dev = {"type": "zzm_map_timejump", "text": "A DEVICE", "on_cut": True}
    next(s for s in pl["shots"] if s["id"] == b1).update(kind="card", template=dev, overlays=[], no_footage={"kind": "video", "as": "device"})
    json.dump(pl, open(os.path.join(P, "plan.json"), "w"))
    sj = rd(os.path.join(P, "sources.json"))
    sj[str(b1)] = {"platform": "none", "kind": "card", "file": None, "device": "zzm_map_timejump"}
    json.dump(sj, open(os.path.join(P, "sources.json"), "w"))
    map_rows({b1: {"template": {"type": "zzm_map_label", "text": "OVER IT"}}})
    logs = []
    plan = MP.merge("mv", log=logs.append)
    by = {s["id"]: s for s in plan["shots"]} if plan else {}
    ok(plan is not None and by[b1]["template"] == dev and any(f"shot {b1}: its row left out - it is a card now" in x for x in logs),
       "a row for a shot review cards made a device AFTER the split is left out (gmeta 'kinds') - the device stays")
    pl = rd(os.path.join(P, "plan.json"))
    s2_ = next(s for s in pl["shots"] if s["id"] == b2)
    s2_.update(kind="card", card={"type": "statement", "text": "A CARD"}, overlays=[])
    s2_.pop("template", None)
    json.dump(pl, open(os.path.join(P, "plan.json"), "w"))       # (its sources.json entry keeps the clip the review rejected)
    quiet(PA.graphics, "mv", 2)
    gm = rd(os.path.join(pd, "gmeta.json"))
    for p in gm["parts"]:
        json.dump({"shots": []}, open(os.path.join(pd, f"g{p['k']}.json"), "w"))
    map_rows({b2: {"template": {"type": "zzm_map_split", "label_a": "A", "label_b": "B"}}})
    logs = []
    plan = MP.merge("mv", log=logs.append)
    by = {s["id"]: s for s in plan["shots"]} if plan else {}
    ok(plan is not None and gm["kinds"][str(b2)] == "card" and "template" not in by[b2] and by[b2]["card"]["text"] == "A CARD"
       and any(f"shot {b2}: its template zzm_map_split left out - it draws on the shot's own footage" in x for x in logs),
       "a template drawn on the shot's footage never goes on a text-card shot (its only clip is the rejected one)")

    # ---- CLI guards
    for argv, what in (([], "no command"), (["mapp", "mv"], "a typo"), (["timeline"], "no slug"), (["frame", "mv"], "frame without a time")):
        try:
            quiet(MP.main, argv); code = 0
        except SystemExit as e:
            code = e.code
        ok(code not in (0, None), f"the CLI refuses {what}")
finally:
    os.chdir(ROOT)
    U.DIR, U.PACK, MP.ROOT = saved["dir"], saved["pack"], saved["root"]
    shutil.rmtree(TMP, ignore_errors=True)

print(f"ALL OK ({N[0]} checks)" if not BAD else f"{len(BAD)} FAILED of {N[0]}")
sys.exit(1 if BAD else 0)
