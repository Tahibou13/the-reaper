"""With / without sound effects dry run (the member's choice on every request form) - no YouTube, no agent, no render: every file goes
to a temp folder (projects/, script_lab/, autopilot/, a music folder); the "renders" are short ffmpeg test clips (tones on a colour), so
the only real work is the final mix + its loudness measurement. Every name and line in the fixtures is a made-up placeholder.

  .venv\\Scripts\\python.exe tools\\sfxchoice_selftest.py        -> "ALL OK (N checks)" or the first failed check

What it walks through: the estimate (studio.sounddesign.estimate: short videos timed on agent runs, long ones a rough guess, unknown / assumed length, several clips /
Autopilot page renders) and GET /api/sound/estimate; every request form's POST saving options.sfx (Style catalog, Clipping Farm
podcast + stream, Shorts Studio, Stickman Studio, 3D Doc Studio, Head Cast Studio, the Script Reaper's "Make the video" - long + short
scripts -, a page from before the choice = with); old requests = with sound effects (no key); sfx_on() walking from <request>_N / <request>:<clip>
/ target.json; the build env (YTA_NO_AUTO_SFX for "without", never for old requests); every console `show` printing the right SOUND
block (with / without, the old-request line, Crew Colors' raw exception, stickman's build step); brief / gaps refusing an agent task on
a "without" request (and --sfx overriding it); the no-sfx final (`auto --no-sfx`) on three fixtures: a render that already has music,
a long-form render without music (the one rule-based bed), a 3D documentary (its own ambient bed, no extra bed) and a raw-sound
stream clip (no pass) - the _sd.mp4 measured at -14 LUFS;
a "with" request with nothing to mix still stops as before; a REAL podcast clip build (a Clipper style + a shorts device): Without = no
engine / device sound at all, old / With exactly as today; a long video's mix whose command line is too long for Windows (the
graph from a file, bit-identical); Autopilot: setup / the CLI flag, the run carrying the choice, its request
marked, the sound stage adding --no-sfx and saying so, `todo`; the pages carrying the choice; What's new."""
import contextlib, io, json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="sfxchoice_selftest_")
os.environ["YTA_AUTOPILOT_DIR"] = os.path.join(TMP, "autopilot")
os.environ["YTA_NO_AUTOPILOT"] = "1"                   # no background loop when app.server is imported
os.environ.pop("YTA_NO_AUTO_SFX", None)
PROJ = os.path.join(TMP, "projects"); os.makedirs(PROJ)

from app import jobs, reqtool as R, status as STA, podcast as PC          # noqa: E402
from studio import clipper, sounddesign as SDN, scripter as SC              # noqa: E402
jobs.PROJ = R.PROJ = clipper.PROJ = STA.PROJ = PC.PROJ = PROJ
SDN.P = lambda slug, *a: os.path.join(PROJ, SDN._proj(slug), *a)           # sounddesign reads / writes the temp projects
SDN.MUSIC = os.path.join(TMP, "music_web"); os.makedirs(SDN.MUSIC)
SDN.music = lambda *a, **k: []                         # never a download
SC.LAB = os.path.join(TMP, "script_lab")
SC.ROOT = TMP                                          # the Script Reaper writes projects/<slug>/script.txt under its ROOT

N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")


def out_of(fn, *a, **k):
    """stdout of a console verb (SystemExit -> its message appended)"""
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        try:
            fn(*a, **k)
        except SystemExit as e:
            if e.code not in (None, 0):
                print(f"EXIT: {e.code}")
    return b.getvalue()


def w(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if isinstance(d, (dict, list)):
        json.dump(d, open(p, "w", encoding="utf-8"), indent=1)
    else:
        open(p, "w", encoding="utf-8").write(d)


def jr(*a):
    return json.load(open(os.path.join(*a), encoding="utf-8"))


def media(p, secs, music=False, video=True, size="360x640"):
    """a test 'render': a tone as the voice (+ a quieter chord as the render's own music)"""
    os.makedirs(os.path.dirname(p), exist_ok=True)
    a = ["-f", "lavfi", "-i", f"sine=frequency=220:sample_rate=48000:duration={secs}"]
    if music:
        a += ["-f", "lavfi", "-i", f"sine=frequency=660:sample_rate=48000:duration={secs}"]
    v = ["-f", "lavfi", "-i", f"color=c=0x224466:s={size}:d={secs}"] if video else []
    fl = ["-filter_complex", "[0:a]volume=0.5[v0];[1:a]volume=0.08[m0];[v0][m0]amix=inputs=2:normalize=0[a]", "-map", "[a]"] if music else ["-map", "0:a"]
    vi = (2 if music else 1)
    cmd = ["ffmpeg", "-v", "error", "-y"] + a + v + fl + ((["-map", f"{vi}:v", "-c:v", "libx264", "-pix_fmt", "yuv420p"] if video else [])
                                                         + ["-c:a", "aac" if p.endswith(".mp4") else "libmp3lame", "-shortest", p])
    subprocess.run(cmd, check=True, capture_output=True)


def words(text, step=0.4):
    return [{"w": x, "s": round(0.1 + i * step, 2), "e": round(0.1 + i * step + 0.3, 2)} for i, x in enumerate(text.split())]


def job(slug, kind=None, sfx="absent", **extra):
    o = {"runner": "claude"}
    if sfx != "absent":
        o["sfx"] = sfx
    o.update(extra.pop("options", {}))
    j = {"id": "id" + slug[-6:], "slug": slug, "title": slug, "created": 1700000000.0, "status": "waiting", "stage": "upload",
         "options": o, "stages": {"upload": {"label": "Upload", "status": "done", "pct": 100, "detail": ""}}}
    if kind:
        j["kind"] = kind
    j.update(extra)
    w(os.path.join(PROJ, slug, "job.json"), j)
    return j


# ------------------------------------------------------------------ 1. the estimate (short videos timed on real agent runs, long ones a rough guess)
print("estimate")
e = SDN.estimate("short", 30)
ok(e["agent"] and e["known"] and (e["about"], e["min"], e["max"]) == (3, 1, 6) and "real AI sound-design agent (Claude)" in e["text"]
   and "this 30-second short" in e["text"] and "part of it runs while" in e["text"] and not e["rough"],
   f"a 30 s short: about 3 min (usually 1-6, the timed agent runs), the real-agent wording ({e['text'][:60]}...)")
# Since 2026-10-31 a video over 6 min is sound-designed by 3 agents at once (one time range each, `brief` + `merge`): the wait is
# one range's share of the per-minute work + a fixed start + the gap filler's pass = 3 + 1.1 x min / 3 + 0.1 x min (was 2.5 + 1.1 x
# min with ONE designer: 14 min for 10 min, 25 for 20) - still a rough guess until a long run is timed.
e = SDN.estimate("long", 600)
ok((e["about"], e["min"], e["max"]) == (8, 3, 15) and "10-minute video" in e["text"] and e["rough"] and "rough guess" in e["text"]
   and "3 real AI sound-design agents" in e["text"],
   "a 10-minute video: about 8 min (usually 3-15) with 3 designers at once, and it says it is a rough guess (no long run timed)")
e = SDN.estimate("long", 1200)
ok((e["about"], e["min"], e["max"]) == (12, 5, 24), "a 20-minute video: about 12 min (usually 5-24)")
ok((SDN.estimate("long", 300)["about"], SDN.estimate("long", 300)["max"]) == (8, 15) and "A real AI sound-design agent" in SDN.estimate("long", 300)["text"],
   "a 5-minute video (under 6 min): one designer, 2.5 + 1.1 x min as before")
e = SDN.estimate("long")
ok(not e["known"] and e["about"] is None and "3 min + about half a minute per minute" in e["text"] and "rough guess" in e["text"],
   "length unknown yet: the per-minute rate, marked as a rough guess")
e = SDN.estimate("short")
ok(not e["known"] and e["about"] == 3 and "a typical 30-second short" in e["text"] and "this 30" not in e["text"],
   "a short with no length yet: 'a typical 30-second short' (never stated as this short's length)")
e = SDN.estimate("clip", 45, 6, 3)
ok(e["about"] == 7 and "6 clips" in e["text"] and "3 agents at a time" in e["text"], f"6 clips, 3 style agents side by side: about {e['about']} min in all")
e = SDN.estimate("short", 45, 2, 1, guess=True)
ok(not e["known"] and "these 2 shorts (about 45 s each)" in e["text"], "guess=True (a length the page only assumes): 'about 45 s each', known false")
e = SDN.estimate("short", "45,45,600")
ok(e["about"] == SDN._mins(sum(SDN._per_video(s)[0] for s in (45, 45, 600))) and "3 videos" in e["text"], "one length per video (Head Cast: shorts + the long video)")
ok(not any("often less" in SDN.estimate(*a)["text"] for a in (("short", 30), ("long", 600), ("long",), ("clip", 45, 4, 2))),
   "no 'often less' any more (the overlap with the render is said once: 'part of it runs while ... renders')")
e = SDN.estimate("page", 600)
ok(not e["agent"] and "real AI" not in e["text"] and "rules" in e["text"] and "no Claude usage" in e["text"] and "10-minute video" in e["text"],
   "an Autopilot page render: the studio's rules, no agent / no Claude usage, the time scales with the video's length")
ok("-14 LUFS" in e["without"] and "music" in e["without"] and "same time" in e["without"] and "ready sooner" not in e["without"],
   "  ... its Without line: voice + music, -14 LUFS, about the same time (never 'faster' / 'less Claude usage')")
e = SDN.estimate("long", 600)
ok("-14 LUFS" in e["without"] and "ready sooner" in e["without"], "the agent Without line: voice + music, -14 LUFS, ready sooner")
ok(SDN.estimate("nonsense", "x", "y")["kind"] == "long", "bad input never crashes (unknown kind = long)")
ok(all(SDN.estimate(k, v)["kind"] == k for k, v in (("long", "inf"), ("short", "1e309"), ("long", "nan"), ("clip", "-5"), ("page", "inf"))),
   "an infinite / NaN / negative length never crashes (it is ignored)")

from app import server                                 # noqa: E402
c = server.app.test_client()
H = {"Origin": "http://localhost"}
r_ = c.get("/api/sound/estimate?kind=long&seconds=600")
ok(r_.status_code == 200 and r_.get_json() == SDN.estimate("long", "600"), "GET /api/sound/estimate = the same numbers")
ok(c.get("/api/sound/estimate?kind=clip&seconds=45&count=6&parallel=3").get_json()["about"] == 7, "GET /api/sound/estimate with count + parallel")
ok(c.get("/api/sound/estimate?kind=long&seconds=inf").status_code == 200, "GET /api/sound/estimate?seconds=inf: 200, not a crash")
ok(c.get("/api/sound/estimate?kind=short&seconds=45&count=2&guess=1").get_json()["known"] is False, "GET ... &guess=1 = an assumed length")

# ------------------------------------------------------------------ 2. every request form saves options.sfx (absent = with)
print("request forms")
AUD = os.path.join(TMP, "voice.mp3"); media(AUD, 3, video=False)
VID = os.path.join(TMP, "raw.mp4"); media(VID, 3)


def post(url, data, files=()):
    d = dict(data)
    for k, p in files:
        d[k] = (open(p, "rb"), os.path.basename(p))
    res = c.post(url, data=d, headers=H, content_type="multipart/form-data")
    for k, _ in files:
        d[k][0].close()
    return res


SL = {}
for sfx in ("off", "on", None):
    tag = sfx or "old"
    d = {"style": "documentary", "title": f"cat {tag}"}
    if sfx:
        d["sfx"] = sfx
    res = post("/api/upload", d, [("audio", AUD)])
    ok(res.status_code == 200 and res.get_json()["options"]["sfx"] is (sfx != "off"), f"Style catalog upload, sfx={tag} -> options.sfx {sfx != 'off'}")
    SL["cat_" + tag] = res.get_json()["slug"]
res = post("/api/shorts", {"format": "3d", "idea": "a placeholder idea", "voice": "auto", "sfx": "off"})
ok(res.status_code == 200 and res.get_json()["options"]["sfx"] is False, "Shorts Studio: Without -> options.sfx false")
SL["shorts_off"] = res.get_json()["slug"]
res = post("/api/shorts", {"format": "3d", "idea": "a placeholder idea", "voice": "auto"})
ok(res.get_json()["options"]["sfx"] is True, "Shorts Studio from a page without the choice -> with (true)")
SL["shorts_on"] = res.get_json()["slug"]
res = post("/api/stickman", {"aspect": "9:16", "look": "classic", "idea": "a placeholder idea", "voice": "auto", "sfx": "off"})
ok(res.status_code == 200 and res.get_json()["options"]["sfx"] is False, "Stickman Studio: Without -> options.sfx false")
SL["stick_off"] = res.get_json()["slug"]
res = post("/api/stickman", {"aspect": "16:9", "look": "classic", "idea": "a placeholder idea", "voice": "auto", "sfx": "on"})
ok(res.get_json()["options"]["sfx"] is True, "Stickman Studio: With -> options.sfx true")
SL["stick_on"] = res.get_json()["slug"]
res = post("/api/doc3d", {"look": "casefile", "idea": "a placeholder idea", "voice": "auto", "length": "test", "sfx": "off"})
ok(res.status_code == 200 and res.get_json()["options"]["sfx"] is False, "3D Doc Studio: Without -> options.sfx false")
SL["doc3d_off"] = res.get_json()["slug"]
res = post("/api/doc3d", {"look": "casefile", "idea": "a placeholder idea", "voice": "auto", "length": "long", "sfx": "on"})
ok(res.get_json()["options"]["sfx"] is True, "3D Doc Studio: With -> options.sfx true")
SL["doc3d_on"] = res.get_json()["slug"]
res = post("/api/doc3d", {"look": "casefile", "idea": "a placeholder idea", "voice": "auto"})
ok(res.get_json()["options"]["sfx"] is True, "3D Doc Studio from a page without the choice -> with")
res = post("/api/headcast", {"style": "hormozi", "output": "both", "shorts": "2", "sfx": "off"}, [("video", VID)])
ok(res.status_code == 200 and res.get_json()["options"]["sfx"] is False, "Head Cast Studio: Without -> options.sfx false")
SL["head_off"] = res.get_json()["slug"]
res = post("/api/podcast", {"clip_styles": "pop", "shorts": "2", "per_style": "2", "intro": "on", "sfx": "off"}, [("video", VID)])
ok(res.status_code == 200 and res.get_json()["options"]["sfx"] is False, "Clipping Farm podcast: Without -> options.sfx false")
SL["pod_off"] = res.get_json()["slug"]
res = post("/api/podcast", {"clip_styles": "pop", "shorts": "2", "per_style": "2"}, [("video", VID)])
ok(res.get_json()["options"]["sfx"] is True, "Clipping Farm podcast from an old page -> with")
SL["pod_on"] = res.get_json()["slug"]
res = c.post("/api/podcast", data={"source_type": "stream", "stream_type": "irl", "clip_styles": ["stream_crew", "stream_talk"], "per_style": "2",
                                   "sfx": "off", "video": (open(VID, "rb"), "stream.mp4")}, headers=H, content_type="multipart/form-data")
ok(res.status_code == 200 and res.get_json()["options"]["sfx"] is False and res.get_json()["options"]["source_type"] == "stream",
   "Clipping Farm stream: Without -> options.sfx false")
SL["stream_off"] = res.get_json()["slug"]
for k in ("cat_off", "cat_old", "head_off", "pod_off", "stream_off", "doc3d_off", "doc3d_on"):
    ok(jr(PROJ, SL[k], "job.json")["options"]["sfx"] is (not k.endswith("_off")), f"{k}: job.json on disk carries the choice")

# the Script Reaper's "Make the video" (JSON): a long script and a short (3D -> Shorts Studio; stickman -> Stickman Studio)
os.makedirs(SC.D("scripts", "s1"), exist_ok=True)
w(SC.D("scripts", "s1", "meta.json"), {"title": "A placeholder script", "words": 120})
w(SC.D("scripts", "s1", "script.md"), "# A placeholder script\n## SCRIPT\nPlaceholder words for the selftest only.\n")
shutil.copy(AUD, SC.D("scripts", "s1", "voice.mp3"))
w(SC.D("scripts", "s1", "voice.words.json"), {"duration": 3.0, "words": []})
ok(c.get("/api/scripts/script/s1").get_json()["meta"].get("voice_seconds") == 3.0, "GET a script: voice_seconds for the page's estimate")
res = c.post("/api/scripts/script/s1/video", json={"style": "documentary", "sfx": False}, headers=H)
ok(res.status_code == 200 and jr(PROJ, res.get_json()["slug"], "job.json")["options"]["sfx"] is False, "Script Reaper long script: sfx false -> options.sfx false")
res = c.post("/api/scripts/script/s1/video", json={"style": "documentary"}, headers=H)
ok(jr(PROJ, res.get_json()["slug"], "job.json")["options"]["sfx"] is True, "Script Reaper: no sfx in the JSON (an old page) -> with")
os.makedirs(SC.D("scripts", "s2"), exist_ok=True)
w(SC.D("scripts", "s2", "meta.json"), {"title": "A placeholder short", "words": 60, "short": True, "engine": "threed", "seconds": 25, "format": "3d"})
w(SC.D("scripts", "s2", "script.md"), "# A placeholder short\n## SCRIPT\nPlaceholder words for the selftest only.\n")
res = c.post("/api/scripts/script/s2/video", json={"style": "documentary", "sfx": False}, headers=H)
s2 = res.get_json()["slug"]
ok(jr(PROJ, s2, "job.json")["options"]["sfx"] is False and jr(PROJ, s2, "target.json")["sfx"] is False,
   "Script Reaper 3D short -> a Shorts Studio request: options.sfx + target.json sfx false")
w(SC.D("scripts", "s2", "meta.json"), {"title": "A placeholder stick short", "words": 60, "short": True, "engine": "stickman", "seconds": 25, "format": "stickman"})
s3 = SC.to_video("s2", "documentary", sfx=False)["slug"]
ok(jr(PROJ, s3, "job.json")["options"]["sfx"] is False and jr(PROJ, s3, "job.json")["kind"] == "stickman", "Script Reaper stickman short -> Stickman Studio request, sfx false")
ok("--no-sfx" in open(os.path.join(ROOT, "studio", "scripter.py"), encoding="utf-8").read().split('elif cmd == "to-video"')[1][:300],
   "console: scripter to-video ... --no-sfx")

# ------------------------------------------------------------------ 3. old requests = with; sfx_on walks to the request; the build env
print("old requests + the build env")
OLD = "old-request-0001"
job(OLD)                                               # a request from before the choice: no options.sfx
ok(SDN.sfx_on(OLD) and R.sfx_on(jr(PROJ, OLD, "job.json")), "an old request (no key) = with sound effects")
ok("YTA_NO_AUTO_SFX" not in jobs.env(jr(PROJ, OLD, "job.json")) and "YTA_NO_AUTO_SFX" not in jobs.env({"options": {}}),
   "old requests build exactly as before (no YTA_NO_AUTO_SFX added)")
ok(jobs.env(jr(PROJ, SL["cat_off"], "job.json")).get("YTA_NO_AUTO_SFX") == "1" and "YTA_NO_AUTO_SFX" not in jobs.env(jr(PROJ, SL["cat_on"], "job.json")),
   "Without -> the page pipeline builds with YTA_NO_AUTO_SFX=1; With -> unchanged")
ok(jobs.sfx_off({"options": {"sfx": "off"}}) and not jobs.sfx_off({"options": {"sfx": True}}) and not jobs.sfx_off({}), "jobs.sfx_off reads the stored values")
ok(not SDN.sfx_on(SL["shorts_off"] + "_1") and SDN.sfx_on(SL["shorts_on"] + "_2"), "a Shorts Studio sub-project <request>_N reads its request's choice")
ok(not SDN.sfx_on(SL["head_off"] + "_long"), "a Head Cast <request>_long reads its request's choice")
ok(not SDN.sfx_on(SL["doc3d_off"]) and SDN.sfx_on(SL["doc3d_on"]), "a 3D documentary (the request IS the project) reads its own choice")
ok(not SDN.sfx_on(SL["pod_off"] + ":c2") and SDN.sfx_on(SL["pod_on"] + ":c1"), "a podcast clip <request>:<clip> reads its request's choice")
w(os.path.join(PROJ, "plain-short-0001", "target.json"), {"seconds": 30, "sfx": False})
ok(not SDN.sfx_on("plain-short-0001"), "a plain Shorts project: target.json \"sfx\": false")
w(os.path.join(PROJ, "plain-short-0002", "target.json"), {"seconds": 30})
ok(SDN.sfx_on("plain-short-0002") and SDN.sfx_on("no-such-project"), "no choice anywhere = with")
job("parent-0001", sfx=False); job("parent-0001_x", sfx=True)
ok(SDN.sfx_on("parent-0001_x"), "a project with its own job.json never takes its name-parent's choice")

# ------------------------------------------------------------------ 4. every console `show` prints the right SOUND block
print("show: the SOUND block")
txt = out_of(STA.main, ["show", SL["cat_off"]])
ok("SOUND: WITHOUT sound effects" in txt and f"auto {SL['cat_off']} projects/{SL['cat_off']}/out/<the final video>.mp4 --no-sfx" in txt
   and "YTA_NO_AUTO_SFX=1" in txt and "NO `sounddesign brief`" in txt, "app.status show (Without): no agents, the auto --no-sfx final")
txt = out_of(STA.main, ["show", SL["cat_on"]])
ok("SOUND: WITH sound effects" in txt and "brief" in txt and "GAP FILLER" in txt and "real AI sound-design agent" in txt and "an old request" not in txt,
   "app.status show (With): the agent pass + what the page told the member")
txt = out_of(STA.main, ["show", OLD])
ok("SOUND: WITH sound effects" in txt and "an old request" in txt, "an old request's show: WITH (the default), says it is an old request")
from app import shorts_req as SR, stickman_req as SQ, headcast as HC   # noqa: E402
txt = out_of(SR.main, ["show", SL["shorts_off"]])
ok("SOUND: WITHOUT" in txt and f"auto {SL['shorts_off']}_N projects/{SL['shorts_off']}_N/out/short.mp4 --no-sfx" in txt, "app.shorts_req show (Without)")
ok("SOUND: WITH sound effects" in out_of(SR.main, ["show", SL["shorts_on"]]), "app.shorts_req show (With)")
txt = out_of(SQ.main, ["show", SL["stick_off"]])
ok("SOUND: WITHOUT" in txt and f"auto {SL['stick_off']} projects/{SL['stick_off']}/out/short.mp4 --no-sfx" in txt
   and "6. NO sound effects" in txt and "no \"sfx\" cues" in txt, "app.stickman_req show (Without): SOUND block + the BUILD block's step 6")
txt = out_of(SQ.main, ["show", SL["stick_on"]])
ok("SOUND: WITH" in txt and "6. sound pass" in txt and "out/video.mp4" in txt, "app.stickman_req show (With, 16:9): the normal sound pass")
from app import doc3d_req as DQ                        # noqa: E402
txt = out_of(DQ.main, ["show", SL["doc3d_off"]])
ok("SOUND: WITHOUT" in txt and f"auto {SL['doc3d_off']} projects/{SL['doc3d_off']}/out/video.mp4 --no-sfx" in txt
   and "8. NO sound effects" in txt and f"sounddesign brief {SL['doc3d_off']}" not in txt,
   "app.doc3d_req show (Without): the SOUND block + the BUILD block's step 8 = one auto --no-sfx, no brief")
txt = out_of(DQ.main, ["show", SL["doc3d_on"]])
ok("SOUND: WITH sound effects" in txt and f"sounddesign brief {SL['doc3d_on']} projects/{SL['doc3d_on']}/out/video.mp4" in txt
   and "10-minute video" in txt and "8. sound pass (WITH" in txt,
   "app.doc3d_req show (With, 8-12 min): the agent pass + the page's estimate for a 10-minute video")
_t_test, _t_long = R._sound_targets(jr(PROJ, SL["doc3d_off"], "job.json")), R._sound_targets(jr(PROJ, SL["doc3d_on"], "job.json"))
ok(_t_test[1:4] == (f"projects/{SL['doc3d_off']}/out/video.mp4", "long", 60) and _t_long[3] == 600,
   "  ... its estimate: the 60 s test = 60 s, 8-12 min = a 10-minute video (out/video.mp4)")
txt = out_of(HC.main, ["show", SL["head_off"]])
ok("SOUND: WITHOUT" in txt and f"{SL['head_off']}_N / {SL['head_off']}_long" in txt, "app.headcast show (Without): every sub-project")
txt = out_of(PC.main, ["show", SL["pod_off"]])
ok("SOUND: WITHOUT" in txt and f"auto {SL['pod_off']}:<clip id> projects/{SL['pod_off']}/out/<clip id>.mp4 --no-sfx" in txt, "app.podcast show (Without): per clip")
txt = out_of(PC.main, ["show", SL["pod_on"]])
ok("SOUND: WITH sound effects" in txt and "about" in txt, "app.podcast show (With)")
ok("2 clips in this request: brief EVERY finished one first, then ONE message with all their designers" in txt
   and "ONE message with all their GAP FILLERs" in txt,
   "...its 2 clips' designers start together, then their gap fillers (2026-11-29 review: never one clip's after another's)")
_many = {k_: R.sound_block(dict(j_, slug="x")) for k_, j_ in (
    ("shorts3", {"kind": "shorts", "options": {"sfx": True, "count": 3}}), ("shorts1", {"kind": "shorts", "options": {"sfx": True}}),
    ("head2", {"kind": "headcast", "options": {"sfx": True, "output": "both", "shorts": 2}}),
    ("head1", {"kind": "headcast", "options": {"sfx": True, "output": "long"}}), ("long", {"options": {"sfx": True}, "audio_seconds": 200}))}
ok("3 shorts in this request" in _many["shorts3"] and "3 videos in this request" in _many["head2"]
   and not any("in this request:" in _many[k_] for k_ in ("shorts1", "head1", "long")),
   "...Shorts Studio (3 shorts) and Head Cast (its shorts + the long one) say it too; one short / one video: no such line")
txt = out_of(PC.main, ["show", SL["stream_off"]])
ok("SOUND: WITHOUT" in txt and "Crew Colors (stream_crew) clips keep their exception" in txt and "RAW stream sound" in txt and "--no-sfx" in txt.split("RAW stream sound")[1],
   "app.podcast show (stream, Without): Crew Colors keeps its raw exception, the other styles the no-sfx final")

# ------------------------------------------------------------------ 5. brief / gaps on a "without" request
print("brief / gaps")
A = "sfx-music-0001"                                   # a 9:16 stickman render that already has music (scene.json "music")
TEXT = "Meet Bob he saved money every day for ten years and then one morning the bank called him with news"
WA = words(TEXT)
job(A, "stickman", sfx=False, options={"aspect": "9:16"})
w(os.path.join(PROJ, A, "words.json"), {"duration": 8.0, "words": WA})
w(os.path.join(PROJ, A, "scene.json"), {"aspect": "9:16", "music": "own_bed.mp3", "voice": {"text": TEXT},
                                       "beats": [{"t": "@Meet", "set": "street", "items": []}, {"t": "@money", "set": "bank", "items": []},
                                                 {"t": "@bank", "set": "bank", "items": [{"type": "text", "text": "10 years", "t": "@ten"}]}]})
media(os.path.join(PROJ, A, "out", "short.mp4"), 8, music=True)
txt = out_of(SDN.brief, A)
ok("chose NO sound effects" in txt and f"auto {A} projects/{A}/out/short.mp4 --no-sfx" in txt and not os.path.exists(os.path.join(PROJ, A, "sound", "brief.md")),
   "brief on a Without request: the one command, no agent task written")
txt = out_of(SDN.gaps, A)
ok("chose NO sound effects" in txt and not os.path.exists(os.path.join(PROJ, A, "sound", "gaps.md")), "gaps on a Without request: no gap-filler task")
out_of(SDN.brief, A, sfx=True)
ok(os.path.isfile(os.path.join(PROJ, A, "sound", "brief.md")), "brief --sfx (the member changed their mind) writes the agent task")
os.remove(os.path.join(PROJ, A, "sound", "brief.md"))
O2 = "sfx-old-0001"                                    # the same render on an old request: the agent task as always
shutil.copytree(os.path.join(PROJ, A), os.path.join(PROJ, O2), ignore=shutil.ignore_patterns("sound"))
job(O2, "stickman", options={"aspect": "9:16"})
txt = out_of(SDN.brief, O2)
ok(os.path.isfile(os.path.join(PROJ, O2, "sound", "brief.md")) and 'start ONE agent, subagent_type "sound-designer" (Sonnet without '
   'CLAUDE.md' in txt and "NOT in the background (run_in_background: false" in txt,
   "brief on an old request: the agent task, as before (in the foreground since 2026-11-28: it comes back in that turn)")
ok(SDN.SEVERAL not in txt and not SDN.several(O2), "...a video of its own: no 'several videos' line")
MANY = "sfx-many-0001"                                 # a Shorts Studio request of 3 shorts: the same render as its short <request>_1
job(MANY, "shorts", options={"count": 3})
shutil.copytree(os.path.join(PROJ, O2), os.path.join(PROJ, MANY + "_1"), ignore=shutil.ignore_patterns("sound", "job.json"))
txt = out_of(SDN.brief, MANY + "_1")
ok(os.path.isfile(os.path.join(PROJ, MANY + "_1", "sound", "brief.md")) and txt.count(SDN.SEVERAL) == 1
   and txt.find(SDN.SEVERAL) > txt.find("start ONE agent"),
   "brief on one short of a 3-short request: after its launch line, every short's brief first, then ONE message with all their "
   "designers, then their gap fillers (2026-11-29 review: one short's designer + gap filler after another's waited 3x as long)")
ok(SDN.SEVERAL in out_of(SDN.gaps, MANY + "_1"), "...gaps says it too (all their GAP FILLERs in ONE message)")
w(os.path.join(PROJ, "sfx-pods-0001", "clips.json"), {"shorts": [{"id": "pop_1"}, {"id": "pop_2"}]})
w(os.path.join(PROJ, "sfx-pod1-0001", "clips.json"), {"shorts": [{"id": "pop_1"}]})
job("sfx-head-0001", "headcast", options={"output": "long"})
ok(SDN.several("sfx-pods-0001:pop_2") and not SDN.several("sfx-pod1-0001:pop_1") and not SDN.several("sfx-head-0001_long")
   and not SDN.several("sfx-nojob-0001_2") and SDN.videos_of({"kind": "headcast", "options": {"output": "both", "shorts": 2}}) == 3,
   "...a podcast clip of 2 is one of several, the only clip / Head Cast's only (long) video / a project without a request are not")
txt = out_of(SDN.brief, "sfx-pods-0001")
ok("is a podcast with 2 clips" in txt and txt.count("`brief sfx-pods-0001:pop_") == 2 and SDN.SEVERAL in txt,
   "brief on the whole 2-clip episode: one brief per clip, then all their designers in ONE message")
w(os.path.join(PROJ, O2, "sound", "cues.json"), {"v": 2, "cues": []})
ok("no usable cues" in out_of(SDN.apply, O2, os.path.join(PROJ, O2, "out", "short.mp4")),
   "a WITH request with nothing to mix still stops with 'no usable cues' (unchanged)")

# ------------------------------------------------------------------ 6. the no-sfx final at -14 LUFS (3 fixtures)
print("the no-sfx final (measured)")
txt = out_of(SDN.auto, A, os.path.join(PROJ, A, "out", "short.mp4"))      # the member's choice is read from job.json (no flag)
sd = os.path.join(PROJ, A, "out", "short_sd.mp4")
cj = jr(PROJ, A, "sound", "cues.json")
ok(os.path.isfile(sd) and cj["cues"] == [] and not cj.get("music") and cj["auto"].get("no_sfx"),
   f"render WITH its own music: no effects, no extra bed -> short_sd.mp4 ({txt.strip().splitlines()[-1][:90]})")
lu = SDN._lufs(sd)
ok(lu is not None and abs(lu + 14) <= 0.6, f"  ... mastered at -14 LUFS (measured {lu})")
ok(abs(SDN._dur(sd) - SDN._dur(os.path.join(PROJ, A, "out", "short.mp4"))) < 0.2 and subprocess.run(
    ["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=codec_name", "-of", "csv=p=0", sd], capture_output=True, text=True).stdout.strip() == "h264",
   "  ... same length, the picture copied untouched")

D3 = "sfx-doc3d-0001"                                  # a 3D documentary (studio.doc3d): voice + its own ambient bed in the render
TD = "In the autumn of 1970 a placeholder clerk counted the money twice . Then the lights went out in the whole building at once"
job(D3, "doc3d", sfx=False, options={"look": "casefile", "length": "test"})
w(os.path.join(PROJ, D3, "words.json"), {"duration": 10.0, "words": words(TD, 0.42)})
w(os.path.join(PROJ, D3, "doc.json"), {"theme": "casefile", "shots": [{"t": "@In", "set": "office"}, {"t": "@Then", "set": "office"}]})
w(os.path.join(PROJ, D3, "hf", "doc.json"), {"music": "ambient", "shots": [{"t": 0, "set": "office"}, {"t": 4.3, "set": "office", "in": {"type": "dissolve", "dur": 1}}],
                                            "texts": [{"t": 1.0, "until": 3.5, "type": "stamp", "text": "AUTUMN 1970"}]})
media(os.path.join(PROJ, D3, "voice.mp3"), 10, video=False)
media(os.path.join(PROJ, D3, "out", "video.mp4"), 10, music=True, size="640x360")
txt = out_of(SDN.brief, D3)
ok("chose NO sound effects" in txt and f"auto {D3} projects/{D3}/out/video.mp4 --no-sfx" in txt, "brief on a Without 3D documentary: the one command")
ok(SDN.items(D3)[2] == "doc3d" and SDN._has_music(D3), "  ... the doc3d timeline is read (engine doc3d, the render already has its bed)")
txt = out_of(SDN.auto, D3, os.path.join(PROJ, D3, "out", "video.mp4"))
sd = os.path.join(PROJ, D3, "out", "video_sd.mp4")
cj = jr(PROJ, D3, "sound", "cues.json")
ok(os.path.isfile(sd) and cj["cues"] == [] and not cj.get("music") and cj["auto"].get("no_sfx"),
   "3D documentary Without: no effects, no extra bed (its own ambient bed stays) -> out/video_sd.mp4")
lu = SDN._lufs(sd)
ok(lu is not None and abs(lu + 14) <= 0.6, f"  ... mastered at -14 LUFS (measured {lu})")

B = "sfx-long-0001"                                    # a long-form render with NO music: the one rule-based bed
TB = ("So the city decided to build a new bridge across the river . But nobody knew how expensive it would become . "
      "Then the engineers found a crack in the old stones . Here is what happened next in the story of the bridge")
WB = words(TB, 0.45)
job(B, sfx=False)
w(os.path.join(PROJ, B, "words.json"), {"duration": 13.0, "words": WB})
w(os.path.join(PROJ, B, "plan.json"), {"shots": [{"id": 1, "start": 0, "kind": "video", "must_show": "the city"},
                                                {"id": 2, "start": 4.2, "kind": "video", "must_show": "the bridge",
                                                 "overlays": [{"type": "stat", "text": "1890", "at_word": "engineers"}]},
                                                {"id": 3, "start": 8.4, "kind": "photo", "must_show": "the crack"}]})
media(os.path.join(PROJ, B, "voice.mp3"), 13, video=False)
media(os.path.join(PROJ, B, "out", B + ".mp4"), 13, size="640x360")
media(os.path.join(SDN.MUSIC, "test_bed.mp3"), 20, video=False)
w(os.path.join(SDN.MUSIC, "INDEX.json"), {"test_bed.mp3": {"title": "Test Bed", "feel": "mystery curious upbeat bright dark tense", "length": "0:00:20",
                                                          "credit": "\"Test Bed\" placeholder credit line"}})
txt = out_of(SDN.auto, B, os.path.join(PROJ, B, "out", B + ".mp4"))
sd = os.path.join(PROJ, B, "out", B + "_sd.mp4")
cj = jr(PROJ, B, "sound", "cues.json")
ok(os.path.isfile(sd) and cj["cues"] == [] and (cj.get("music") or {}).get("file") == "test_bed.mp3",
   "long-form render WITHOUT music: no effects + the ONE rule-based bed (today's bed rule)")
lu = SDN._lufs(sd)
ok(lu is not None and abs(lu + 14) <= 0.6, f"  ... mastered at -14 LUFS (measured {lu})")
ok(os.path.isfile(os.path.join(PROJ, B, "sound", "CREDITS.txt")), "  ... the bed's credit line in sound/CREDITS.txt")
ok("WITHOUT sound effects (the member's choice)" in txt and "no sound effects placed" in txt, "  ... and it says so in plain words")
LISTENED, real_listen = [], SDN.listen                 # EARS (optional): a Without final has nothing to listen to
SDN.listen = lambda *a, **k: LISTENED.append(a)
os.environ["YTA_EARS_LISTEN"] = "1"
try:
    txt = out_of(SDN.auto, B, os.path.join(PROJ, B, "out", B + ".mp4"))
    txt2 = out_of(SDN.apply, B, os.path.join(PROJ, B, "out", B + ".mp4"), ears=True)
finally:
    os.environ.pop("YTA_EARS_LISTEN", None); SDN.listen = real_listen
ok(not LISTENED and "no listening report" in txt and "no listening report" in txt2 and os.path.isfile(sd)
   and not os.path.exists(os.path.join(PROJ, B, "sound", SDN.EARS_STEM)),
   "EARS: `auto --no-sfx` / apply on a Without final never listens (YTA_EARS_LISTEN=1 or --ears) and writes no stem")

C = "sfx-stream-0001"                                  # a Crew Colors stream clip: raw sound, no pass at all
job(C, "podcast", sfx=False, options={"source_type": "stream", "clip_styles": ["stream_crew"]})
w(os.path.join(PROJ, C, "clips.json"), {"shorts": [{"id": "c1", "segments": [[0, 3]], "style": "stream_crew"}]})
w(os.path.join(PROJ, C, "hf_c1", "clip.json"), {"engine": "stream", "sound": "raw", "pieces": [[0, 3]]})
media(os.path.join(PROJ, C, "out", "c1.mp4"), 3)
txt = out_of(SDN.auto, C + ":c1", os.path.join(PROJ, C, "out", "c1.mp4"), no_sfx=True)
ok("RAW-sound stream clip" in txt and not os.path.exists(os.path.join(PROJ, C, "out", "c1_sd.mp4")), "a raw-sound stream clip: no pass even with --no-sfx")
ok("RAW-sound" in out_of(SDN.apply, C + ":c1", os.path.join(PROJ, C, "out", "c1.mp4"), no_sfx=True), "  ... apply refuses it as before")
ok("RAW-sound" in out_of(SDN.brief, C + ":c1"), "  ... brief keeps the raw exception first")
ok("isfx = sfx_on(slug)" in open(os.path.join(ROOT, "studio", "clipper.py"), encoding="utf-8").read(),
   "the podcast's 16:9 intro (no sound pass of its own) drops its whoosh / impact only when the member chose Without")
ok("The 16:9 intro: built without its whooshes" in out_of(PC.main, ["show", SL["pod_off"]]), "  ... and its show says so")

D_ = "sfx-flag-0001"                                   # an OLD request + the explicit flag (the console's override)
shutil.copytree(os.path.join(PROJ, A), os.path.join(PROJ, D_), ignore=shutil.ignore_patterns("sound", "*_sd.mp4"))
job(D_, "stickman", options={"aspect": "9:16"})
txt = out_of(SDN.main, ["auto", D_, os.path.join(PROJ, D_, "out", "short.mp4"), "--no-sfx"])
ok(os.path.isfile(os.path.join(PROJ, D_, "out", "short_sd.mp4")) and jr(PROJ, D_, "sound", "cues.json")["cues"] == [] and "EXIT" not in txt,
   "command line `auto <slug> <video> --no-sfx` on any project (an old request too)")
ok("chose NO sound effects" not in out_of(SDN.main, ["gaps", A, "--sfx"]), "command line `gaps <slug> --sfx` = the member changed their mind")
ok("Extra time for this 10-minute video" in out_of(SDN.main, ["estimate", "long", "600"]), "command line `estimate long 600`")

E_ = "sfx-cmdline-0001"                                # WITH effects on a long video: a command line too long for Windows (WinError 206)
shutil.copytree(os.path.join(PROJ, B), os.path.join(PROJ, E_), ignore=shutil.ignore_patterns("sound", "*_sd.mp4"))
job(E_)
os.replace(os.path.join(PROJ, E_, "out", B + ".mp4"), os.path.join(PROJ, E_, "out", "v.mp4"))
LIB = [f for f in sorted(os.listdir(SDN.SFX)) if f.endswith(".wav") and SDN.sfx_path(f)][:2]
w(os.path.join(PROJ, E_, "sound", "cues.json"), {"v": 2, "cues": [{"t": 1.0 + 2.5 * k, "file": LIB[k % 2], "vol": 0.3, "why": "test"} for k in range(5)]})
EV = os.path.join(PROJ, E_, "out", "v.mp4")
SDN.apply(E_, EV, out=os.path.join(PROJ, E_, "out", "normal.mp4"))
CM0, SDN.CMD_MAX = SDN.CMD_MAX, 50                    # force the short-command path on this small mix
txt = out_of(SDN.apply, E_, EV, os.path.join(PROJ, E_, "out", "short.mp4"))
SDN.CMD_MAX = CM0
import numpy as _np                                    # noqa: E402
a_, b_ = SDN._decode(os.path.join(PROJ, E_, "out", "normal.mp4"), 48000), SDN._decode(os.path.join(PROJ, E_, "out", "short.mp4"), 48000)
ok("too long for Windows" in txt and open(os.path.join(PROJ, E_, "sound", "mix_graph.txt"), encoding="utf-8").read().count("amovie=") == 5
   and len(a_) == len(b_) and float(_np.abs(a_ - b_).max()) == 0.0,
   "a mix too long for one Windows command line: graph from a file, every sound opened inside it - bit-identical "
   "(tools/sound_long_selftest.py: 600 sounds, stems, EARS, the brief)")

# ------------------------------------------------------------------ 6b. a REAL podcast clip build: Without = no engine / device sound at all
print("podcast clip build (Clipper style + shorts devices)")
from studio import shorts as SH_                       # noqa: E402
PK = "sfx-clipbuild-0001"
media(os.path.join(PROJ, PK, "podcast.mp4"), 14, size="640x360")
TP = ("Money talk . I made my first million at seventeen . Then my biggest month was fourteen thousand dollars . "
      "Most people never get there because they quit too soon")
w(os.path.join(PROJ, PK, "words.json"), {"duration": 14.0, "words": words(TP, 0.45)})
w(os.path.join(PROJ, PK, "faces.json"), {"cuts": [], "samples": []})
w(os.path.join(PROJ, PK, "info.json"), {"w": 640, "h": 360, "fps": 30.0, "duration": 14.0})
CLIP = {"id": "k1", "style": "clipper4", "title": "First *million* at **17**", "segments": [[0.0, 12.5]], "emph": ["million"],
        "fx": [{"type": "glass_counter", "a": 2.0, "b": 4.0, "to": 17, "label": "years old", "over": True},   # a Clipper-style device
               {"type": "broll", "a": 5.0, "b": 6.5, "src": os.path.join(PROJ, PK, "podcast.mp4"), "start": 1.0},   # the b-roll whoosh
               {"type": "emoji", "a": 8.0, "b": 9.5, "emoji": "💰", "x": 540, "y": 600}]}          # a shorts device (shortstyles)
w(os.path.join(PROJ, PK, "clips.json"), {"style": "clipper4", "music": None, "shorts": [CLIP]})
os.environ["YTA_NO_AUTO_SFX"] = "1"                    # how the page / the console build for the sound pass


def built_sfx(sfx_choice, music=None):
    job(PK, "podcast", sfx=sfx_choice, options={"clip_styles": ["clipper4"]})
    cj_ = jr(PROJ, PK, "clips.json"); cj_["shorts"][0]["music"] = music; w(os.path.join(PROJ, PK, "clips.json"), cj_)
    MIX, real_mix = [], SH_.mix_audio
    SH_.mix_audio = lambda *a, **k: MIX.append(list(a[8] or []))   # the sounds handed to the music mix (no real mix needed)
    try:
        out_of(clipper.build, PK, ["k1"])
    finally:
        SH_.mix_audio = real_mix
    html = open(os.path.join(PROJ, PK, "hf_k1", "index.html"), encoding="utf-8").read()
    return html.count('src="sfx/'), MIX


os.environ.pop("YTA_NO_AUTO_SFX", None)                # a plain build (no sound pass): the engine's own sounds as always
n_old, _ = built_sfx("absent")
n_with, _ = built_sfx(True)
n_off, _ = built_sfx(False)
ok(n_old >= 2 and n_with == n_old, f"an old / With clip keeps its engine + device sounds exactly as today ({n_old} sounds)")
ok(n_off == 0, "a Without clip: no <audio src=\"sfx/...\"> at all (start / b-roll whooshes, Clipper-style + shorts devices' sounds)")
_, mix_off = built_sfx(False, music="gen")
_, mix_on = built_sfx(True, music="gen")
ok(mix_off == [[]] and mix_on and len(mix_on[0]) >= 2, "  ... and with a music bed: the Without mix gets no sound (sfx_mix empty), With keeps them")
os.environ["YTA_NO_AUTO_SFX"] = "1"                    # built FOR the sound pass (page / console): the designer places every sound -
n_sp, _ = built_sfx(True)                              # the devices' pops too (review 2026-11-01: they made apply refuse the clip)
_, mix_sp = built_sfx(True, music="gen")
ok(n_sp == 0 and mix_sp == [[]], "built for the sound pass (YTA_NO_AUTO_SFX=1) a With clip has none of the engine's sounds - devices' pops "
   "included - so the designed layer never doubles them and apply never refuses it")
os.environ.pop("YTA_NO_AUTO_SFX", None)
ok("isfx = sfx_on(slug)" in open(os.path.join(ROOT, "studio", "streamclips.py"), encoding="utf-8").read(),
   "stream clips: Without drops the auto sounds, the clip's \"sfx\" fx and the payoff boom too (old / With requests unchanged)")

# ------------------------------------------------------------------ 7. Autopilot: setup flag, the run, its request, the sound stage
print("Autopilot")
from studio import autopilot as AP                     # noqa: E402
from studio import aptrack as APT                      # noqa: E402
APT.gate = lambda *a, **k: []                          # a real video may be downloading on this PC right now: the setup below reads no
AP.PROJ = PROJ                                         # YouTube anyway (its channel read is faked), so the download guard stays out of it
AP._read_channel = lambda link, cb=None: ({"name": "Placeholder Channel", "subs": 100, "handle": "@placeholder"}, "UC" + "a" * 22)
AP.voice_ok = lambda v: True
AP.my_voices = lambda: [{"id": "clone:me", "name": "Me"}]
AP.styles = lambda: [{"id": "documentary", "name": "Documentary", "niche": "history", "page": True, "mine": False}]
AP._seed_track = lambda c: None
AP._ensure_feed = lambda link, cid: ""
st, _ = AP.setup("https://youtube.com/@placeholder", "documentary", "clone:me", 1, "page", sfx=False)
ok(AP.state()["sfx"] is False, "setup(..., sfx=False): state.json sfx false")
st, _ = AP.setup("https://youtube.com/@placeholder", "documentary", "clone:me", 1, "page")
ok(AP.state()["sfx"] is True, "setup without the choice (an old page / console): with sound effects")
txt = out_of(AP.main, ["setup", "https://youtube.com/@placeholder", "--style", "documentary", "--voice", "clone:me", "--no-sfx"])
ok(AP.state()["sfx"] is False and "WITHOUT sound effects" in txt, "console: setup ... --no-sfx (and it says so)")
CAP = {}
REAL_SETUP, REAL_TICK, REAL_VIEW = AP.setup, AP.tick, AP.view
AP.setup = lambda *a, **k: (CAP.update(k) or {}, "")
AP.tick = lambda *a, **k: None
AP.view = lambda: {"state": {}}
c.post("/api/autopilot/setup", json={"link": "x", "style": "documentary", "voice": "clone:me", "sfx": False}, headers=H)
ok(CAP.get("sfx") is False, "POST /api/autopilot/setup passes sfx false")
CAP.clear(); c.post("/api/autopilot/setup", json={"link": "x", "style": "documentary", "voice": "clone:me"}, headers=H)
ok(CAP.get("sfx") is True, "POST /api/autopilot/setup from an old page = with")
AP.setup, AP.tick, AP.view = REAL_SETUP, REAL_TICK, REAL_VIEW
AP._brief = lambda *a, **k: "placeholder brief"
AP._minutes = lambda *a, **k: 10
s_ = AP.state(); s_["sfx"] = False; AP._save_state(s_)
run = AP._new_run(AP.state(), {"key": "k1", "subject": "A placeholder subject", "angle": None}, {"rows": []}, [])
ok(run["sfx"] is False, "a new run carries the member's choice")
j1 = {"id": "jx1", "slug": "ap-long-0001", "options": {"style": "documentary"}}
AP._mark_sfx(run, j1)
ok(j1["options"]["sfx"] is False, "its request (job.json) gets options.sfx false")
os.makedirs(os.path.join(PROJ, "ap-short-0001"), exist_ok=True)
AP._mark_sfx(run, {"slug": "ap-short-0001"})
ok(jr(PROJ, "ap-short-0001", "target.json")["sfx"] is False and not SDN.sfx_on("ap-short-0001"), "a plain Shorts project gets target.json sfx false")
j2 = {"id": "jx2", "slug": "ap-old-0001", "options": {}}
AP._mark_sfx({"id": "old"}, j2)
ok("sfx" not in j2["options"], "a run from before the choice changes nothing")
CMD = []
real_run = subprocess.run
subprocess.run = lambda args, **kw: (CMD.append(args), open(os.path.splitext(args[5])[0] + "_sd.mp4", "wb").write(b"sd"),
                                     subprocess.CompletedProcess(args, 0))[-1]
try:
    vid = os.path.join(PROJ, "ap-long-0001", "out", "x.mp4"); os.makedirs(os.path.dirname(vid), exist_ok=True); open(vid, "wb").write(b"raw")
    AP.sound_pass("ap-long-0001", vid, no_sfx=True)
    AP.sound_pass("ap-long-0001", vid)
finally:
    subprocess.run = real_run
ok(CMD[0][1:] == ["-m", "studio.sounddesign", "auto", "ap-long-0001", vid, "--no-sfx"] and CMD[1][1:] == ["-m", "studio.sounddesign", "auto", "ap-long-0001", vid],
   "the sound stage runs `auto <slug> <video> --no-sfx` for Without, the exact old command for With")
CALLS = []
AP.sound_pass = lambda slug, video, **k: (CALLS.append(k), os.path.splitext(video)[0] + "_sd.mp4")[-1]
os.remove(os.path.splitext(vid)[0] + "_sd.mp4")
rr = AP.run_put({"id": "ap-test-sound", "stage": "sound", "slug": "ap-long-0001", "video_raw": "ap-long-0001/out/x.mp4", "sfx": False,
                 "idea": {"subject": "x"}, "created": 0, "day": "2000-01-01"})
rr = AP._sound_step(rr)
for t in list(AP._THREADS.values()):
    t.join(5)
ok(CALLS == [{"no_sfx": True}] and "no sound effects" in rr["detail"], "the sound step passes no_sfx and its card says 'no sound effects'")
open(os.path.splitext(vid)[0] + "_sd.mp4", "wb").write(b"sd")
rr = AP._sound_step(AP.run_get("ap-test-sound"))
ok(rr["stage"] == "ready" and rr["video"].endswith("x_sd.mp4") and "no sound effects - your choice" in json.dumps(rr.get("log")),
   "Without: ready with the _sd.mp4, the log says 'no sound effects - your choice'")
AP.run_put({"id": "ap-test-todo", "stage": "render", "render": "claude", "slug": "ap-long-0001", "job_id": "jx1", "sfx": False, "kind": "long",
            "style": "documentary", "idea": {"subject": "x"}, "created": 0, "day": "2000-01-01"})
ok(any(t["run"] == "ap-test-todo" and "NO SOUND EFFECTS" in t["how"] and "--no-sfx" in t["how"] for t in AP.todo()), "`todo` says NO SOUND EFFECTS + the command")
ok("--no-sfx" in AP.__doc__, "the Autopilot docstring lists --no-sfx")

# ------------------------------------------------------------------ 8. the pages + What's new
print("pages + What's new")
idx = c.get("/").get_data(as_text=True)
ok(idx.count('class="sfxbox"') == 7 and all(f'data-k="{k}"' in idx for k in ("cat", "podcast", "stream", "shorts", "stickman", "doc3d", "headcast")),
   "index.html: the choice on all 7 request forms (3D Doc Studio too)")
ok(all(f'SfxPick.add(fd,"{k}")' in idx for k in ("cat", "podcast", "stream", "shorts", "stickman", "doc3d", "headcast")) and "/static/sfxpick.js" in idx,
   "every form posts it (SfxPick.add) and loads the shared widget")
ok('SfxPick.set("doc3d",{kind:"long"' in idx and "SfxPick.duration(f).then(s=>{if(dafile===f)" in idx and "TODO(sfxchoice)" not in idx,
   "3D Doc Studio: the estimate follows the recording / the script / the length picked (a 60 s test = 60 s)")
js = c.get("/static/sfxpick.js")
jt = js.get_data(as_text=True)
EN = json.load(open(os.path.join(ROOT, "app", "static", "i18n", "en.json"), encoding="utf-8"))   # the page's texts (interface languages)
says = lambda k, text: f'"{k}"' in jt and EN.get(k) == text          # sfxpick.js shows en.json[k] and that is this English text
ok(js.status_code == 200 and "/api/sound/estimate" in jt and says("sfxpick.with", "With sound effects")
   and says("sfxpick.without", "Without sound effects") and says("sfxpick.recommended", "recommended"),
   "sfxpick.js: With (recommended) / Without + the live estimate")
ok("localStorage.setItem" not in jt and "studio's own rules" in EN.get("sfxpick.w_rules", "") and '"sfxpick.w_rules"' in jt and "noagent" in jt
   and "&guess=1" in jt and says("sfxpick.without_sub_agent", "Voice + music only - faster"),
   "sfxpick.js: every load starts on With (a Without is never carried over), page renders / intro-only say the studio's rules, assumed lengths go as guess")
ok('$("#sLenAuto").addEventListener("change",ssum)' in idx and "ssum();clearTimeout(sestD)" in idx, "Shorts Studio: the Length slider and its auto tick update the estimate")
ok('noagent:true,note:t("idx.pod.sfx_intro_only")' in idx and EN.get("idx.pod.sfx_intro_only", "").startswith("Only the intro this time")
   and "SR.sel.length?srSnd.length:1" in idx,
   "Clipping Farm: 0 clips = no agent promised for the intro; stream with nothing ticked = the clip counter")
from studio import stickman as STK, styles as STY      # noqa: E402
ok("--no-sfx" in STK.__doc__ and "--no-sfx" in open(os.path.join(ROOT, "studio", "styles.py"), encoding="utf-8").read(),
   "the stickman docstring + its catalog planner name the Without final too")
sc_ = open(os.path.join(ROOT, "app", "static", "scripts.html"), encoding="utf-8").read()
ok('data-k="scripts"' in sc_ and 'sfx:SfxPick.value("scripts")' in sc_, "Script Reaper: the choice in 'Make the video', sent as JSON")
ap_ = open(os.path.join(ROOT, "app", "static", "autopilot.html"), encoding="utf-8").read()
ok('data-k="ap"' in ap_ and 'sfx:SfxPick.value("ap")' in ap_ and 'SfxPick.pick("ap"' in ap_, "Autopilot setup: the choice, sent + prefilled from the saved state")
wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
_ids = [e.get("id") for e in wn]                     # a feature entry: above every Fix entry (newer features may sit above it)
_fix = min([i for i, e in enumerate(wn) if str(e.get("title", "")).startswith(("Fix:", "Fixes:"))] or [len(wn)])
_top = [e for e in wn[:_fix] if e.get("id") == "2026-10-25-sfx-choice"]
ok(bool(_top) and _top[0]["date"] == "2026-10-25" and _top[0]["items"] and _top[0]["try"]
   and not any(x in json.dumps(_top[0]) for x in (".py", "options.sfx", "LUFS)\"")), "What's new: the entry among the features on top, plain words")
ok(len({e["id"] for e in wn}) == len(wn), "What's new: no duplicate id")
from tools._docs import docs_file, docs_text        # noqa: E402  CLAUDE.md + the .claude/skills (the section + the agent: the sound-design skill)
cl = open(os.path.join(ROOT, "CLAUDE.md"), encoding="utf-8").read()   # the core keeps the section's pointer line (always loaded)
dt = docs_text()                                     # the desks' own sound steps live in their skills
ok("## Sound effects: With or Without" in docs_file("sound-design") and "Sound effects: With or Without" in cl
   and "unless the member chose \"Without sound effects\"" in dt and dt.count("--no-sfx") >= 10,
   "the sound-design skill: the section, CLAUDE.md: its pointer + the docs: the SOUND DESIGN AGENT rule's exception and every "
   "section's sound step")

shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)")
