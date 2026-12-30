"""3D Doc Studio (BETA) dry run - no YouTube, no voice, no render: every file goes to a temp folder (projects/ + user_styles/), the
"reference" is a 12 s ffmpeg test clip and every name / link / sentence in the fixture is MADE UP (placeholders) - never a member's
request or a channel's words.

  .venv\\Scripts\\python.exe tools\\doc3d_selftest.py        -> "ALL OK (N checks)" or the first failed check (DOC3D_ALL=1: every one)

What it walks through: the tab's API (GET /api/flags doc3d, GET /api/doc3d/looks = the built-in looks with their preview reels + the
member's reaped looks with their status, POST /api/doc3d = job.json kind "doc3d" with the look / length / voice / rules, its
refusals, the flag switched off), the request desk (app.doc3d_req list / show = RULES + VOICE-OVER + the BUILD block with the exact
commands for the free voice, the member's recording and a cloned voice, the Sound effects choice (the SOUND block: With / Without),
Papa Tahibou TALL's build-around-the-limits + confident-report lines, start / set / add / done /
error), a "Clone a 3D channel's style" request (POST /api/reaper format doc3d: an upload, a channel link), studio.doc3dclone windows /
features / scaffold / preview + app.reaper show / check / done on it (placeholders, the reference channel's name and a missing preview
refused), the reaped look applied by `studio.doc3d build` (theme look under the doc's own keys, a set template + "add", people
defaults, the 2D layer's colours + fonts, extras.js loaded before engine.js), a doc without "theme" built exactly as before, the cctv
overlay + the new icons, extras.js parses, and the older tabs untouched (a Stickman Studio request, a stickman look request in
app.reaper). Member report 2026-11-11 (a sand-table war-map look): typed tags (pill / stamp "anim": "type", the look's casefile
"pill_anim" / "stamp_anim" / "type_cps"; one still typing when it fades is named in the build log), a pill's sub-line ink ("sub_ink",
pills over the picture only - a board's pills keep its ink; the default's outline), the "piece" + "trail" items - their 3D checked in
ONE headless-Chrome run of the built page (capture.js eval, no frames written: a trail drawn halfway, lying on the terrain / water, a
blast over its "at" leaving it there and fading, the tokens, a typed tag holding its box). Run tools/autopilot_selftest.py +
tools/shortstyle_selftest.py too (the other request desks)."""
import contextlib, io, json, math, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="doc3d_selftest_")
os.environ["YTA_AUTOPILOT_DIR"] = os.path.join(TMP, "autopilot")
os.environ["YTA_NO_AUTOPILOT"] = "1"                   # no background loop when app.server is imported
os.environ.pop("YTA_DOC3D", None)
PROJ = os.path.join(TMP, "projects"); os.makedirs(PROJ)

from app import jobs, reqtool as R                     # noqa: E402
from studio import clipper, user_styles as U           # noqa: E402
import studio.doc3d as D                               # noqa: E402
jobs.PROJ = R.PROJ = clipper.PROJ = D.PROJ = PROJ
U.DIR = os.path.join(TMP, "user_styles"); os.makedirs(U.DIR)
from studio.doc3d import looks as LK, casefile as CF  # noqa: E402
from app import doc3d_req as DQ                        # noqa: E402

N = [0]
KEEP_GOING = os.environ.get("DOC3D_ALL") == "1"
FAILED = []


def ok(cond, what):
    N[0] += 1
    if not cond:
        if KEEP_GOING:
            FAILED.append(what); print(f"  FAIL {what}"); return
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")


def out_of(fn, *a):
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        try:
            fn(*a)
        except SystemExit as e:
            if e.code not in (None, 0):
                print(f"EXIT: {e.code}")
    return b.getvalue()


def jr(*a):
    return json.load(open(os.path.join(*a), encoding="utf-8"))


def clip(p, secs=12, audio=True):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc2=s=640x360:d={secs}:r=24"]
    if audio:
        cmd += ["-f", "lavfi", "-i", f"sine=frequency=330:duration={secs}", "-shortest", "-c:a", "aac"]
    subprocess.run(cmd + ["-c:v", "libx264", "-pix_fmt", "yuv420p", p], check=True, capture_output=True)


print("page API")
from app import server                                 # noqa: E402
c = server.app.test_client()
ok(c.get("/api/flags").get_json().get("doc3d") is True, "GET /api/flags says doc3d (BETA on by default)")
L = c.get("/api/doc3d/looks").get_json()
ids = [x["id"] for x in L["looks"]]
ok(ids[:2] == ["casefile", "diorama"] and all(x["preview"] and x["poster"] for x in L["looks"][:2]),
   "GET /api/doc3d/looks: Case File + Miniature History with their preview reels")
for x in L["looks"][:2]:
    ok(os.path.exists(os.path.join(ROOT, "app", x["preview"].lstrip("/"))), f"{x['preview']} is in app/static/styles")
ok(L["mine"] == [] and [x["id"] for x in L["lengths"]] == list(DQ.LENGTHS), "no reaped look yet; the lengths")
ok(c.post("/api/doc3d", data={"idea": "x"}).status_code == 400, "POST /api/doc3d without a look: 400")
ok(c.post("/api/doc3d", data={"look": "nope", "idea": "x"}).status_code == 400, "an unknown look: 400")
ok(c.post("/api/doc3d", data={"look": "casefile"}).status_code == 400, "no idea, script or recording: 400")
r = c.post("/api/doc3d", data={"look": "casefile", "idea": "A made-up heist in 1970 (placeholder)", "voice": "auto", "language": "English",
                               "length": "test", "rules": "No captions.", "title": "Placeholder heist"})
j = r.get_json()
ok(r.status_code == 200 and j.get("kind") == "doc3d" and j["slug"].startswith("placeholder-heist"), "POST /api/doc3d -> a doc3d request")
SLUG = j["slug"]
jj = jr(PROJ, SLUG, "job.json")
o = jj["options"]
ok(jj["status"] == "waiting" and o["look"] == "casefile" and o["look_name"] == "Case File" and o["length"] == "test" and o["rules"] == "No captions."
   and o["aspect"] == "16:9" and o["sfx"] is True, "job.json: look, length, rules, 16:9 (a page without the Sound effects choice = with)")
ok(list(jj["stages"]) == [k for k, _ in DQ.STAGES], "its stages: " + " ".join(k for k, _ in DQ.STAGES))

print("request desk")
txt = out_of(DQ.main, ["list"])
ok(SLUG in txt and "look=casefile" in txt, "app.doc3d_req list")
txt = out_of(DQ.main, ["show", SLUG])
ok("MEMBER RULES" in txt and "No captions." in txt, "show: the member's RULES")
ok(f"python -m studio.doc3d voice {SLUG} --voice en-GB-RyanNeural" in txt, "show: the look's free voice for auto (English)")
ok(f"python -m studio.doc3d render {SLUG} --workers 2" in txt and f"python -m studio.doc3d preview {SLUG}" in txt
   and f"python -m studio.doc3d sheet {SLUG}" in txt and f"python -m app.doc3d_req done {SLUG}" in txt, "show: the BUILD block (preview, render --workers 2, sheet, done)")
ok("a 60 s test first" in txt and "LOOK RULES (casefile)" in txt and "research/doc3d/samples/dbcooper_1971" in txt and "sounddesign" in txt,
   "show: the length, the look's rules + sample, the sound pass")
ok("SOUND: WITH sound effects" in txt and f"sounddesign brief {SLUG} projects/{SLUG}/out/video.mp4" in txt and "60-second" in txt,
   "show: the SOUND block (With: the agent pass, the estimate of a 60 s test)")
ok("BUILD AROUND THE LIMITS" in txt and "never a tight face" in txt and "SHORT, CONFIDENT report" in txt and "never a list of weak points" in txt,
   "show: Papa Tahibou TALL's rule - build around the limits, a short confident report, never a list of weak points")
r = c.post("/api/doc3d", data={"look": "diorama", "script": "A placeholder script. One idea per sentence.", "voice": "fr-FR-HenriNeural",
                               "language": "French", "length": "long", "sfx": "off"})
S2 = r.get_json()["slug"]
ok(open(os.path.join(PROJ, S2, "script.txt"), encoding="utf-8").read().startswith("A placeholder script"), "a pasted script -> script.txt")
txt = out_of(DQ.main, ["show", S2])
ok("--voice fr-FR-HenriNeural" in txt and "never swap" in txt and "THEIR script" in txt, "show: the member's own voice choice, their script")
ok("SOUND: WITHOUT sound effects" in txt and "8. NO sound effects" in txt and f"sounddesign auto {S2} projects/{S2}/out/video.mp4 --no-sfx" in txt
   and f"sounddesign brief {S2}" not in txt, "sfx=off (Without sound effects) -> no agents: one `auto --no-sfx` final (voice + the ambient bed, -14 LUFS)")
ok(jr(PROJ, S2, "job.json")["options"]["sfx"] is False, "options.sfx false saved")
au = os.path.join(TMP, "own.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=frequency=220:duration=3", au], check=True)
r = c.post("/api/doc3d", data={"look": "casefile", "voice": "own", "audio": (open(au, "rb"), "own.wav")}, content_type="multipart/form-data")
S3 = r.get_json()["slug"]
txt = out_of(DQ.main, ["show", S3])
ok(f"--audio projects/{S3}/audio/own_voice.wav" in txt and "UPLOADED their own recording" in txt, "own recording: --audio + the VOICE-OVER block")
out_of(DQ.main, ["start", SLUG])
out_of(DQ.main, ["set", SLUG, "build", "40", "sets written"])
jj = jr(PROJ, SLUG, "job.json")
ok(jj["status"] == "running" and jj["stage"] == "build" and jj["stages"]["voice"]["status"] == "done", "start / set move the stages")
vid = os.path.join(PROJ, SLUG, "out", "video.mp4"); clip(vid, 2)
shutil.copy(vid, os.path.join(PROJ, SLUG, "out", "video_sd.mp4"))
out_of(DQ.main, ["done", SLUG])
jj = jr(PROJ, SLUG, "job.json")
ok(jj["status"] == "done" and jj["videos"] == [f"{SLUG}/out/video_sd.mp4"], "done collects out/*.mp4 (the _sd copy preferred)")
out_of(DQ.main, ["error", S3, "placeholder", "error"])
ok(jr(PROJ, S3, "job.json")["status"] == "error", "error")

print("flag off")
os.environ["YTA_DOC3D"] = "0"
ok(c.get("/api/doc3d/looks").status_code == 404 and c.post("/api/doc3d", data={"look": "casefile", "idea": "x"}).status_code == 400
   and c.get("/api/flags").get_json()["doc3d"] is False, "YTA_DOC3D=0: no looks, no new request, the flag says false")
ok("doc3d" in out_of(DQ.main, ["list"]) or S2 in out_of(DQ.main, ["list"]), "old doc3d requests still load with the flag off")
os.environ.pop("YTA_DOC3D")

print("clone a 3D channel's style (Video Reaper format doc3d)")
ref = os.path.join(TMP, "reference.mp4"); clip(ref, 12)
r = c.post("/api/reaper", data={"name": "Placeholder Night", "niche": "3D documentaries", "format": "doc3d", "video": (open(ref, "rb"), "reference.mp4")},
           content_type="multipart/form-data")
rq = r.get_json()
SID = rq["id"]
ok(rq["format"] == "doc3d" and rq["doc3d"] == {"aspect": "16:9"} and rq["files"] == ["ref/reference.mp4"], "an upload -> a doc3d request (16:9)")
r = c.post("/api/reaper", data={"name": "Placeholder Channel Look", "format": "doc3d", "n": "3", "channel": "https://www.youtube.com/@placeholderchannel"})
rc = r.get_json()
ok(rc["format"] == "doc3d" and rc["channel"]["n"] == 3 and rc["channel"]["kind"] == "long", "a channel (slider 3) -> doc3d, its top 3 long videos")
from app import reaper as RP                           # noqa: E402
txt = out_of(RP.main, ["show", SID])
ok("3D DOCUMENTARY LOOK REQUEST" in txt and f"python -m studio.doc3dclone features {SID}" in txt and "Never the reference" in txt,
   "app.reaper show prints the 3D look flow")
L = c.get("/api/doc3d/looks").get_json()
ok({x["id"] for x in L["mine"]} >= {SID, rc["id"]} and all(not x["ready"] for x in L["mine"]), "My 3D styles: the requests with their progress")
from studio import doc3dclone as DC                    # noqa: E402
out_of(DC.windows, SID, ref)
ok(len(DC.refs(SID)) == 1 and os.path.basename(DC.refs(SID)[0]) == "v1_w1.mp4", "windows --from a local file (a 12 s clip = one window), no download")
txt = out_of(DC.features, SID)
m = jr(U.path(SID, "research", "doc3dfeatures.json"))
ok("EXIT" not in txt and os.path.exists(U.path(SID, "research", "DOC3D_NOTES.md")) and os.path.exists(U.path(SID, "research", "sheet_v1_w1.jpg"))
   and os.path.isdir(U.path(SID, "research", "study_v1_w1")), "features: sheets, the shot study, DOC3D_NOTES.md")
ok(all(k in m for k in ("luma", "contrast", "sat", "shadow_tint", "practical", "vignette", "sharp", "shot_s", "cuts", "dissolves", "moves", "devices",
                       "palette", "nearest_look")), "features measures light / grade / dof / camera / pacing / palette / devices")
out_of(DC.scaffold, SID)
th = LK.load_user(SID)
ok(th and th["based_on"] in LK.BUILTIN and th["look"].get("meter") and th["sets"] and th["pacing"]["shot_s"] == m["shot_s"],
   "scaffold: theme.json DOC3D from the nearest look + the measurement (loads)")
ok("already exists" in out_of(DC.scaffold, SID), "scaffold never overwrites")
probs = RP.check(U.read(SID))
ok(any("placeholder" in p for p in probs) and any("preview.mp4" in p for p in probs), "app.reaper check: placeholders + the missing preview")
d = json.load(open(U.path(SID, "theme.json"), encoding="utf-8"))
d["DOC3D"].update(tagline="Placeholder Channel cold rooms", accept="cold rooms, screens glow")
rr = U.read(SID); rr["source"] = {"uploader": "Placeholder Channel"}; U.write(rr)
json.dump(d, open(U.path(SID, "theme.json"), "w", encoding="utf-8"))
out_of(DC.preview, SID, ref)
ok(os.path.exists(U.path(SID, "preview.mp4")) and os.path.exists(U.path(SID, "poster.jpg")), "preview --from <sample> -> preview.mp4 + poster.jpg")
ok(any("reference channel" in p for p in RP.check(U.read(SID))), "the reference channel's name in the tagline is refused")
d["DOC3D"]["tagline"] = "Cold night rooms lit by screens"
json.dump(d, open(U.path(SID, "theme.json"), "w", encoding="utf-8"))
txt = out_of(RP.main, ["done", SID])
ok(U.read(SID)["status"] == "ready" and "Your 3D look is in 3D Doc Studio" in txt, "app.reaper done -> ready, 'Your 3D look is in 3D Doc Studio'")
L = c.get("/api/doc3d/looks").get_json()
mine = {x["id"]: x for x in L["mine"]}
ok(mine[SID]["ready"] and mine[SID]["preview"] == f"/user_styles/{SID}/preview.mp4", "GET /api/doc3d/looks: the ready look with its preview")
ok(c.get(f"/user_styles/{SID}/preview.mp4").status_code == 200 and c.get(f"/user_styles/{SID}/ref/reference.mp4").status_code == 404,
   "its preview is served; the private reference never is")
ok(SID not in [e["id"] for e in U.entries()], "a 3D look never shows in the Style catalog")
r = c.post("/api/doc3d", data={"look": SID, "idea": "placeholder", "voice": "auto"})
S4 = r.get_json()["slug"]
txt = out_of(DQ.main, ["show", S4])
ok("reaped)" in txt and f"user_styles/{SID}/theme.json" in txt and "LOOK RULES" in txt, "a request in the reaped look: show names it + its rules")

print("the look applied by build")
d["DOC3D"].update(look={"preset": "casefile", "grade": {"sat": .61, "shadows": "#0b1724"}, "bloom": {"strength": .4}},
                  casefile={"accent": "#3dff5a", "board": ["#0b100d", "#050806", "#000000"], "stamp": "plain", "highlight": "255,45,60"},
                  fonts={"mono": "SpaceMono-700.ttf"}, people={"colors": {"jacket": "#1b1f25"}, "hands": "relaxed"},
                  camera={"drift": .007}, voice={"voice": "en-US-GuyNeural", "rate": "-3%"},
                  sets={"lab": {"type": "room", "size": [8, 6, 3], "night": True, "floor": "#333a40", "wall": "#4a525a", "items": [{"id": "desk", "kind": "table"}]}})
json.dump(d, open(U.path(SID, "theme.json"), "w", encoding="utf-8"))
SL = "doc3d-theme-test"
os.makedirs(os.path.join(PROJ, SL))
doc = {"title": "placeholder", "theme": SID, "music": False, "duration": 6, "look": {"grade": {"sat": .7}},
       "sets": {"a": {"like": "lab", "add": [{"id": "crt", "kind": "monitor", "on": "desk", "at": [0, 0]},
                                             {"id": "p", "kind": "person", "outfit": "shirt", "h": 1.78, "at": [0, 1], "colors": {"pants": "#222222"}}]}},
       "shots": [{"t": 0, "set": "a", "cam": {"from": {"pos": [0, 1.6, 4], "look": [0, 1, 0]}}}],
       "texts": [{"t": 1, "until": 3, "type": "cctv", "cam": "CAM 2", "clock": "23:58:41", "date": "01-01-90"},
                 {"t": 3, "until": 5, "type": "board", "nodes": [{"id": "a", "icon": "computer", "x": .3, "y": .5}, {"id": "b", "icon": "server", "x": .7, "y": .5}]}]}
json.dump(doc, open(os.path.join(PROJ, SL, "doc.json"), "w", encoding="utf-8"))
out_of(D.build, SL)
hd = jr(PROJ, SL, "hf", "doc.json")
pre = LK.json.loads(LK.json.dumps(D.LOOK_PRESETS["casefile"]))
ok(hd["look"]["grade"]["sat"] == .7 and hd["look"]["grade"]["shadows"] == "#0b1724" and hd["look"]["exposure"] == pre["exposure"]
   and hd["look"]["bloom"]["strength"] == .4 and hd["look"]["drift"] == .007, "theme look under the doc's own (doc sat .7 wins, theme shadows, preset exposure, camera drift)")
st = hd["sets"]["a"]
ok(st["type"] == "room" and [i["id"] for i in st["items"]] == ["desk", "crt", "p"], "a set {\"like\": template, \"add\": [...]} = the template + the added items")
pp = st["items"][2]
ok(pp["colors"] == {"jacket": "#1b1f25", "pants": "#222222"} and pp["hands"] == "relaxed", "people defaults (the doc's own colours win)")
page = open(os.path.join(PROJ, SL, "hf", "index.html"), encoding="utf-8").read()
ok("#3dff5a" in page and "#3ee86a" not in page and "'Look Mono'" in page and "fonts/SpaceMono-700.ttf" in page and "255,45,60" in page,
   "the 2D layer in the look's colours + font (accent, highlighter, Look Mono)")
ok(".sb .sd{display:none}" in page, "the plain stamp")
ok(page.index('import("./extras.js")') < page.index('import("./engine.js")') and os.path.exists(os.path.join(PROJ, SL, "hf", "extras.js")),
   "extras.js is copied and loaded before engine.js")
ok('data-clock="86321.000"' in hd["texts"][0]["html"] and "CAM 2" in hd["texts"][0]["html"] and hd["texts"][0]["fadeIn"] == .001,
   "the cctv overlay: a running clock from 23:58:41, the cam label, a hard cut in")
ok("<path" in CF.icon("computer") and CF.ICON["server"] != CF.ICON["doc"], "the new icons (computer, server, lock, virus, globe)")
doc2 = dict(doc); doc2.pop("theme"); doc2["sets"] = {"a": {"type": "room", "size": [8, 6, 3], "night": True, "items": []}}
SL2 = "doc3d-no-theme"; os.makedirs(os.path.join(PROJ, SL2))
json.dump(doc2, open(os.path.join(PROJ, SL2, "doc.json"), "w", encoding="utf-8"))
out_of(D.build, SL2)
hd2 = jr(PROJ, SL2, "hf", "doc.json")
page2 = open(os.path.join(PROJ, SL2, "hf", "index.html"), encoding="utf-8").read()
ok(hd2["look"] == {"grade": {"sat": .7}} and "#3ee86a" in page2 and "Look Mono" not in page2, "a doc without \"theme\" builds exactly as before")
doc3 = dict(doc, theme="nope")
json.dump(doc3, open(os.path.join(PROJ, SL2, "doc.json"), "w", encoding="utf-8"))
ok("no such 3D look" in out_of(D.build, SL2), "an unknown theme stops with a clear message")
doc4 = dict(doc); doc4["sets"] = {"a": {"like": "nope"}}
json.dump(doc4, open(os.path.join(PROJ, SL2, "doc.json"), "w", encoding="utf-8"))
ok("has no such set template" in out_of(D.build, SL2), "an unknown set template stops with a clear message")
ex = os.path.join(TMP, "extras.mjs"); shutil.copy(os.path.join(ROOT, "studio", "doc3d", "extras.js"), ex)
nd = subprocess.run(["node", "--check", ex], capture_output=True, text=True)
src = open(ex, encoding="utf-8").read()
ok(nd.returncode == 0 and "Object.assign(KIT, { monitor, rack, videowall, keyboard, cctvcam, piece, trail })" in src, "extras.js parses and registers its items")

print("round 3 (2026-10-26)")
import numpy as _np                                    # noqa: E402
from PIL import Image as _Im, ImageFilter as _If       # noqa: E402
_r = _np.random.default_rng(3)
_big = _np.asarray(_Im.fromarray((_r.random((520, 900, 3)) * 255).astype(_np.uint8)).filter(_If.GaussianBlur(3))).astype(_np.float32)
_big = (_big - _big.min()) / (_big.max() - _big.min()) * 255


def _crop(x, y, s=1.0, w=640, h=360):
    w2, h2 = int(w / s), int(h / s); cx, cy = x + w // 2, y + h // 2
    return _np.asarray(_Im.fromarray(_big[cy - h2 // 2:cy - h2 // 2 + h2, cx - w2 // 2:cx - w2 // 2 + w2].astype(_np.uint8)).resize((w, h), _Im.BILINEAR)).astype(_np.float32)


_A = _crop(130, 80)
_mv = {k: DC._move(_A, B)[3] for k, B in {"still": _crop(130, 80), "pan6": _crop(136, 80), "pan24": _crop(154, 80), "tilt": _crop(130, 92),
                                          "push": _crop(130, 80, 1.05), "pull": _crop(130, 80, .95)}.items()}
ok(_mv == {"still": "still", "pan6": "pan", "pan24": "pan", "tilt": "pan", "push": "push", "pull": "pull"},
   f"camera moves: a pure shift is a pan, a zoom a push / pull, no move still ({_mv})")
ok(DC.daylight({"luma": .34, "vignette": .29}) and not DC.daylight({"luma": .19, "vignette": .83}), "a sunlit reference is told from a night one")
rq = U.new_request("Placeholder Day", "3D documentaries", "", []); rq.update(format="doc3d", doc3d={"aspect": "16:9"}); U.write(rq)
mday = dict(m, luma=.34, vignette=.29, nearest_look="casefile", daylight=True)
os.makedirs(U.path(rq["id"], "research"), exist_ok=True)
json.dump(mday, open(U.path(rq["id"], "research", "doc3dfeatures.json"), "w", encoding="utf-8"))
txt = out_of(DC.scaffold, rq["id"])
thd = LK.load_user(rq["id"])
ok(thd and set(thd["sets"]) == {"sun_room", "street_day", "hero"} and thd["sets"]["sun_room"].get("sun") and thd["sets"]["street_day"].get("sun")
   and "DAYLIGHT" in txt, "scaffold of a daylight reference: sun_room (sun through the window) + a dry golden-hour street, no night sets")
ok("DAYLIGHT reference" in DC.DAYNOTE and "forests" in DC.DAYNOTE, "DOC3D_NOTES warns what a daylight reference needs (and what the kit cannot build yet)")
txt = out_of(DQ.main, ["show", S4])
ok("--voice en-US-GuyNeural --rate -3%" in txt, "the BUILD block passes the look's voice AND its pace (--rate)")
SL5 = "doc3d-voice-test"
out_of(D.new, SL5)
dv = jr(PROJ, SL5, "doc.json")
ok("voice" not in dv, "doc3d new writes no voice (it overrode the look's voice + pace)")
ok(D.voice_spec({"theme": SID}) == {"voice": "en-US-GuyNeural", "rate": "-3%"}
   and D.voice_spec({"theme": SID, "voice": {"voice": D.DEFAULT_VOICE, "rate": D.DEFAULT_RATE}}) == {"voice": "en-US-GuyNeural", "rate": "-3%"}
   and D.voice_spec({"theme": SID, "voice": {"voice": "en-GB-SoniaNeural"}}) == {"voice": "en-GB-SoniaNeural"},
   "voice: the look's voice + rate; an old skeleton never overrides it; a doc's own choice wins")
ok({"vzion", "shortary", "blackfiles"} <= RP._creator_names(U.read(SID)), "the done check knows the 3D reference channels' names")
SL6 = "doc3d-order-test"; os.makedirs(os.path.join(PROJ, SL6))
json.dump([{"w": "A", "s": .5, "e": .7}, {"w": "door", "s": 1.0, "e": 1.3}, {"w": "a", "s": 3.0, "e": 3.1}, {"w": "hospital", "s": 3.2, "e": 3.6}],
          open(os.path.join(PROJ, SL6, "words.json"), "w"))
json.dump({"title": "order", "music": False, "duration": 5, "sets": {"a": {"type": "studio", "items": []}, "b": {"type": "studio", "items": []}},
           "shots": [{"t": 0, "set": "a"}, {"t": "@door", "set": "a"}, {"t": "@a-0.1", "set": "b"}], "texts": []},
          open(os.path.join(PROJ, SL6, "doc.json"), "w"))
txt = out_of(D.build, SL6)
ok("WARNING shot 2" in txt and "BEFORE shot 1" in txt and '"@a#2-0.1"' in txt, "an @word that lands before the shot it follows warns (suggests @word#2)")
for f in ("sets.js", "acting.js", "props.js", "kit.js", "clutter.js", "cars.js", "interior.js", "engine.js"):
    cp = os.path.join(TMP, "chk_" + f.replace(".js", ".mjs")); shutil.copy(os.path.join(ROOT, "studio", "doc3d", f), cp)
    ok(subprocess.run(["node", "--check", cp], capture_output=True).returncode == 0, f"{f} parses")
sj = open(os.path.join(ROOT, "studio", "doc3d", "sets.js"), encoding="utf-8").read()
ok("function fader(o)" in sj and 'a.do === "jump"' in sj and "fader(o)(s)" in sj, "show / hide fade every object; the \"jump\" act")
pj = open(os.path.join(ROOT, "studio", "doc3d", "props.js"), encoding="utf-8").read()
ok("computeTangents" in pj and "HAIR_CLAMP" in pj, "hair: real tangents + a clamped, NaN-free light (no glowing squares from behind)")
cj = open(os.path.join(ROOT, "studio", "threed", "capture.js"), encoding="utf-8").read()
ok("scale=out_range=tv" in cj and '"-crf", "19"' in cj and '"12M"' in cj, "deliverables: limited-range yuv420p, crf 19, capped at 12 Mb/s")
sd = open(os.path.join(ROOT, "studio", "sounddesign.py"), encoding="utf-8").read()
ok("_mix(args, parts, spans, slug)" in sd and "MIX_STALL_S" in sd and "def _graph_first" in sd,
   "sound pass: main's watched mixer (graph file on ffmpeg 7+, a mix whose output stops moving is stopped and tried the other way)")
import inspect                                          # noqa: E402
from studio import threed as TD, ffmix as FM           # noqa: E402
snd = inspect.getsource(TD._sound)
ok("anullsrc=r=48000:cl=stereo" in snd and "apad" not in re.sub(r"#.*", "", snd) and "FM.mix(" in snd and "never fall through to a silent video" in snd
   and "_sound(hf, dur, tmp)" in inspect.getsource(TD._mix_and_encode) and "_mix_and_encode(hf, frames, fps, dur, mp4, segs)" in inspect.getsource(D.render),
   "the 3D render's own mix (3D shorts + 3D documentaries, one path): its length from a silent source (no apad), the safe ffmix mix "
   "(graph file + watchdog), never a silent video")
a1, a2 = os.path.join(TMP, "s1.wav"), os.path.join(TMP, "s2.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=440:d=1.5", a1], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=660:d=2", a2], check=True)
mhf = os.path.join(TMP, "mixpage"); os.makedirs(mhf)
for f_ in (a1, a2):
    shutil.copy(f_, mhf)
open(os.path.join(mhf, "index.html"), "w", encoding="utf-8").write(           # the page shape doc3d.build / threed.build write
    '<audio class="clip" data-start="0" data-duration="1.500" data-track-index="2" src="s1.wav" data-volume="1"></audio>'
    '<audio class="clip" data-start="2" data-duration="2.000" data-track-index="3" src="s2.wav" data-volume="0.500"></audio>')
lens, sums = [], set()
for k in range(3):
    mt = os.path.join(TMP, f"mix{k}")
    with contextlib.redirect_stdout(io.StringIO()):
        ms_, li_, tp_, er_ = TD._sound(mhf, 10.0, mt)
    lens.append(TD._frames(os.path.join(mt, "raw.wav")) if not er_ else -1)
    sums.add(open(os.path.join(mt, "raw.wav"), "rb").read() if not er_ else b"")
ok(lens == [480000] * 3 and len(sums) == 1, f"that mix ends exactly at the video length, the same every run ({lens} samples, 10 s = 480000)")
fine = []
for d4 in (10.0004, 9.9996):                                                   # a hand-set scene.json "duration" finer than 1 ms
    mt = os.path.join(TMP, "mixfine"); shutil.rmtree(mt, ignore_errors=True)
    b_ = io.StringIO()
    with contextlib.redirect_stdout(b_):
        ms_, li_, tp_, er_ = TD._sound(mhf, d4, mt)
    fine.append((er_, TD._frames(os.path.join(mt, "raw.wav")) if not er_ else -1, "came out short" in b_.getvalue()))
ok(all(not e and n == 480000 and not s for e, n, s in fine),
   f"a scene duration finer than 1 ms (10.0004 / 9.9996 s): cut at the millisecond and measured against that same length "
   f"({[n for _, n, _ in fine]} samples) - never called 'came out short' (that failed the fast 3D render)")
_rw = FM.run_watched
try:
    for fake, want_err in (((1, "", True), "got stuck"), ((1, "", False), "audio mix failed (ffmpeg exit 1)")):
        FM.run_watched = lambda *a, _f=fake, **k: _f
        mt = os.path.join(TMP, "mixfail"); shutil.rmtree(mt, ignore_errors=True)
        with contextlib.redirect_stdout(io.StringIO()):
            r_ = TD._sound(mhf, 10.0, mt)
            mp_ = os.path.join(TMP, "never.mp4")
            ok_, er2 = TD._mix_and_encode(mhf, TMP, 30, 10.0, mp_, None, r_)
        ok(r_[0] is None and want_err in r_[3] and not os.path.exists(os.path.join(mt, "raw.wav")) and not ok_ and er2 == r_[3]
           and not os.path.exists(mp_), f"a mix that {'gets stuck both ways' if fake[2] else 'fails without a word'}: an error "
           f"('{r_[3][:60]}'), no raw.wav left, and no video at all - never a silent one")
finally:
    FM.run_watched = _rw
_fr = TD._frames
try:
    TD._frames = lambda p: 1000
    mt = os.path.join(TMP, "mixshort"); shutil.rmtree(mt, ignore_errors=True)
    b_ = io.StringIO()
    with contextlib.redirect_stdout(b_):
        r_ = TD._sound(mhf, 10.0, mt)
    ok(r_[0] is None and "came out short" in r_[3] and b_.getvalue().count("came out short") == 2 and not os.path.exists(os.path.join(mt, "raw.wav")),
       "a mix that comes out short is mixed again the other way, then an error - never a cut soundtrack")
finally:
    TD._frames = _fr

print("older tabs untouched")
STK = "stk-selftest-0001"
os.makedirs(os.path.join(PROJ, STK))
json.dump({"id": "00000001", "slug": STK, "title": "stickman test", "created": 1700000001.0, "kind": "stickman", "status": "waiting", "stage": "request",
           "options": {"aspect": "16:9", "look": "classic", "voice": "auto", "format": "explainer"}, "files": [],
           "stages": {"request": {"label": "Request", "status": "done"}, "render": {"label": "Render", "status": "pending"}}},
          open(os.path.join(PROJ, STK, "job.json"), "w", encoding="utf-8"))
from app import stickman_req as KQ                     # noqa: E402
txt = out_of(KQ.main, ["show", STK])
ok("BUILD (stickman" in txt and "studio.doc3d" not in txt, "a Stickman Studio request shows its own BUILD block")
ok(SLUG not in out_of(KQ.main, ["list"]) and STK not in out_of(DQ.main, ["list"]), "each desk lists only its own kind")
rs = U.new_request("Placeholder Stick", "stickman", "", []); rs.update(format="stickman", stickman={"aspect": "16:9"}); U.write(rs)
txt = out_of(RP.main, ["show", rs["id"]])
ok("STICKMAN LOOK REQUEST" in txt and "3D DOCUMENTARY LOOK" not in txt, "a stickman look request in app.reaper is unchanged")
html = open(os.path.join(ROOT, "app", "static", "index.html"), encoding="utf-8").read()
ok('id="pDoc3d"' in html and "data-doc3d" in html and 'trainInit("dtrain",{format:"doc3d"' in html and "/api/doc3d" in html
   and 'doc3d:"make my 3D documentary"' in html, "the page: the 3D Doc Studio tab, its train card, its command")

print("ship review fixes (2026-10-26)")
import inspect, time, zipfile                          # noqa: E402
import studio.transcribe as TRX                        # noqa: E402
_wx_calls, _wx_real = [], TRX.words
TRX.words = lambda a, name=None: (_wx_calls.append(a), {"audio": a, "duration": 1.2, "words": [{"w": "Hello", "s": .1, "e": .5},
                                                                                              {"w": "Kuper.", "s": .6, "e": 1.2}]})[1]
SA = "doc3d-own-audio"; os.makedirs(os.path.join(PROJ, SA))
json.dump([{"w": "estimated", "s": 0, "e": 1}], open(os.path.join(PROJ, SA, "words.json"), "w"))
open(os.path.join(PROJ, SA, "words.PROVISIONAL"), "w").write("estimated\n")
open(os.path.join(PROJ, SA, "script.txt"), "w", encoding="utf-8").write("# the member's spelling\nHello Cooper.\n")
txt = out_of(D.main, ["voice", SA, "--audio", au])
TRX.words = _wx_real
wj = jr(PROJ, SA, "words.json")
sr = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=sample_rate", "-of", "csv=p=0", os.path.join(PROJ, SA, "voice.mp3")],
                    capture_output=True, text=True).stdout.strip()
ok("EXIT" not in txt and _wx_calls == [os.path.join(PROJ, SA, "voice.mp3")] and sr == "48000" and os.path.exists(os.path.join(PROJ, SA, "voice.wav")),
   "voice --audio (Upload my audio): WhisperX hears voice.mp3 (48 kHz) - the old call passed only the slug and crashed")
ok(isinstance(wj, list) and [w["w"] for w in wj] == ["Hello", "Cooper."] and not os.path.exists(os.path.join(PROJ, SA, "words.PROVISIONAL")),
   "the stale estimated words.json + words.PROVISIONAL are replaced; the plain word list, spelled like their script")
ok('"studio.transcribe", slug]' not in inspect.getsource(D), "no `studio.transcribe <slug>` call with one argument left")
import studio.voices as VOX                            # noqa: E402
_sv, _sv_real = {}, VOX.shorts_voice


def _fake_sv(text, voice, out_path, rate=None, speed=None, language=None, max_pause=.35, **k):
    _sv.update(voice=voice, language=language); open(out_path, "wb").write(b"ID3")
    return {"words": [{"w": "Bonjour.", "s": .1, "e": .5}], "duration": .6, "wps": 2.0, "label": "test voice"}


VOX.shorts_voice = _fake_sv
SL7 = "doc3d-clone-lang"; os.makedirs(os.path.join(PROJ, SL7))
open(os.path.join(PROJ, SL7, "script.txt"), "w", encoding="utf-8").write("Bonjour.\n")
json.dump({"slug": SL7, "kind": "doc3d", "status": "done", "options": {"language": "French", "voice": "clone:test01"}, "stages": {}},
          open(os.path.join(PROJ, SL7, "job.json"), "w", encoding="utf-8"))
out_of(D.main, ["voice", SL7, "--voice", "clone:test01"])
ok(_sv == {"voice": "clone:test01", "language": "French"}, "a cloned voice reads the request's language (French), not its own English model")
out_of(D.main, ["voice", SL7, "--voice", "clone:test01", "--language", "Spanish"])
ok(_sv.get("language") == "Spanish", "voice --language wins")
VOX.shorts_voice = _sv_real
j2 = jr(PROJ, S2, "job.json"); v0 = j2["options"]["voice"]; j2["options"]["voice"] = "clone:test01"
json.dump(j2, open(os.path.join(PROJ, S2, "job.json"), "w", encoding="utf-8"))
ok(f"python -m studio.doc3d voice {S2} --voice clone:test01 --language French" in DQ.build_block(S2),
   "BUILD block: a cloned voice on a French request gets --language French")
j2["options"]["voice"] = v0; json.dump(j2, open(os.path.join(PROJ, S2, "job.json"), "w", encoding="utf-8"))
txt = out_of(DQ.main, ["show", S3])
ok("THEIR RECORDING sets it" in txt and "never cut it" in txt, "BUILD block: an uploaded recording sets the length (no 60 s test cut)")
KS = KQ.new_request("placeholder stickman", {"aspect": "16:9", "look": "classic", "voice": "auto", "format": "explainer"})
KS = KS["slug"] if isinstance(KS, dict) else KS
from app import status as STA                         # noqa: E402
STA.PROJ = PROJ
txt = out_of(STA.main, ["list"])
ok(f"doc3d request -> python -m app.doc3d_req show {S2}" in txt and f"stickman request -> python -m app.stickman_req show {KS}" in txt
   and f"studio.voices voiceover {S2}" not in txt and f"studio.voices voiceover {KS}" not in txt,
   "app.status list sends 3D documentary + stickman requests to their own desk (never the catalog b-roll process)")
txt = out_of(STA.main, ["show", S2])
ok("NOT A CATALOG VIDEO" in txt and f"python -m app.doc3d_req show {S2}" in txt, "app.status show points a 3D documentary to app.doc3d_req")
stamp = os.path.join(TMP, "w2_done.txt")
wsrc = ("import sys, time\nfor i in range(1, 401):\n    sys.stderr.write(f'[render {k}/2] {{i}}/400 frames, 5 ms each ' + 'x' * 30 + chr(10))\n"
        "    sys.stderr.flush()\n{tail}\n")
w1, w2 = os.path.join(TMP, "w1.py"), os.path.join(TMP, "w2.py")
open(w1, "w").write(wsrc.format(k=1, tail="time.sleep(3)"))
open(w2, "w").write(wsrc.format(k=2, tail=f"open({stamp!r}, 'w').write(str(time.time()))"))
b = io.StringIO()
with contextlib.redirect_stdout(b):
    logs, rcs = D._run_capture([[sys.executable, w1], [sys.executable, w2]], 800, S2)
t_end = time.time()
t2 = float(open(stamp).read()) if os.path.exists(stamp) else t_end
ok(rcs == [0, 0] and t_end - t2 > 2.0 and logs[1].count(" frames,") == 400,
   f"the 2nd capture worker never waits on a full pipe for the 1st ({t_end - t2:.1f} s before the 1st ended; it stalled until then)")
pg = b.getvalue()
jr2 = jr(PROJ, S2, "job.json")["stages"]["render"]
ok("[progress] render 49%" in pg and "[progress] render 99%" in pg and pg.count("[progress] render") <= 52 and jr2["pct"] == 99
   and jr2["status"] == "running", "the render prints [progress] render NN% every 2 % and moves the page's render bar")
ok('shutil.rmtree(os.path.join(out, "_mix")' in inspect.getsource(D.render), "render clears out/_mix first (an interrupted render's raw mix is never reused)")
lw, mw = os.path.join(TMP, "long.wav"), os.path.join(TMP, "long_m.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anoisesrc=d=12:c=pink:a=0.05", "-f", "lavfi", "-i", "sine=f=220:d=12",
                "-filter_complex", "[0:a][1:a]amix=inputs=2,aformat=channel_layouts=stereo", "-ar", "48000", "-c:a", "pcm_s24le", lw], check=True)
_mx = TD._MASTER_NP_MAX_S; TD._MASTER_NP_MAX_S = 5
li, tp = TD._master(lw, mw)
TD._MASTER_NP_MAX_S = _mx
ok(li is not None and abs(li + 14) <= 1.0 and tp is not None and tp <= -1.0 and _mx >= 240,
   f"a mix over {_mx} s (a 3D documentary) is mastered by two-pass ffmpeg loudnorm, flat memory ({li} LUFS, {tp} dBTP)")
from studio import addons as AD                        # noqa: E402
AD.OUT = os.path.join(TMP, "addons_out"); AD._author = lambda: "member"; AD.antivirus = lambda path: (False, True, "skipped in the selftest")
sd = os.path.join(U.DIR, "addon_refs_test"); os.makedirs(os.path.join(sd, "refs", "spare"))
open(os.path.join(sd, "theme.py"), "w").write("THEME = {}\nSTYLE = {}\n")
shutil.copy(vid, os.path.join(sd, "refs", "v1_w1.mp4")); shutil.copy(vid, os.path.join(sd, "refs", "spare", "v9_w1.mp4"))
with contextlib.redirect_stdout(io.StringIO()):
    pk = AD.export_style("addon_refs_test")
names = zipfile.ZipFile(pk).namelist()
ok("theme.py" in names and not any(n.startswith("refs/") for n in names), "a style add-on export leaves out refs/ (the reference channel's windows)")
with contextlib.redirect_stdout(io.StringIO()):
    bad = AD._pack({"id": "addon_refs_bad", "name": "x", "kind": "style", "version": "1.0", "author": "member"},
                   {"theme.py": b"THEME = {}\nSTYLE = {}\n", "refs/v1_w1.mp4": open(vid, "rb").read()})
ok(any("refs/v1_w1.mp4" in x for x in AD.scan(bad)["block"]), "the add-on scan blocks a style package that carries refs/")
ide = open(os.path.join(ROOT, "app", "static", "ideation.html"), encoding="utf-8").read()
ok('data-f="doc3d" href="/#doc3d" data-doc3d' in ide and 'data-f="stick" href="/#stick" data-v35' in ide and "/api/flags" in ide,
   "the Ideation tab bar has 3D Doc Studio + Stickman Studio (shown by /api/flags)")
ok('if(m==="up"&&$("#dLen").value==="test")$("#dLen").value="auto"' in html, "the page: Upload my audio switches the length off the 60 s test")
from tools._docs import docs_file, docs_text        # noqa: E402  CLAUDE.md + the .claude/skills (the credit line: the 3d-documentary skill)
cm = docs_file("make-video")                         # the review stop rule (Speed rules) lives in the make-video skill
ok("(3D documentaries: fix what you can in the 2 rounds and deliver - no weak-points list" in cm and "sound/CREDITS.txt (a CC BY sound or music bed)" in docs_text(),
   "the make-video skill: the review stop rule's 3D exception + the docs: the CC BY credit line")

print("typed tags, the sub-line ink, piece + trail (member report 2026-11-11: a sand-table war-map look)")
ok(CF.html({"type": "pill", "t": 2.0, "text": "UNIDENTIFIED", "color": "red", "x": .5, "y": .42, "size": 1.25, "sub": "The press called him"}, 1920, 1080)
   == '<div class="pl pl-red a-pop" data-at="2.000" data-anim="pop" data-dur="0.450" style="left:50.000%;top:42.000%;font-size:42.5px">UNIDENTIFIED</div>'
      '<div class="ps a-rise" data-at="2.250" data-anim="rise" data-dur="0.500" style="left:50.000%;top:48.500%">The press called him</div>'
   and CF.html({"type": "stamp", "t": 1.0, "text": "Nov 24, 1971", "sub": "Portland, Oregon"}, 1920, 1080)
   == '<div class="sb a-fade" data-at="1.000" data-anim="fade" data-dur="0.500"><span class="sd"></span><div><div class="s1">Nov 24, 1971</div>'
      '<div class="s2">Portland, Oregon</div></div></div>', "a pill / stamp without \"anim\" is the same HTML as before (it pops / fades)")
tp = CF.html({"type": "pill", "t": 2.0, "text": "ROUTE NORTH", "color": "white", "x": .5, "y": .5, "sub": "First wave", "anim": "type"}, 1920, 1080)
ok('<div class="pl pl-white a-fade" data-at="2.000" data-anim="fade" data-dur="0.100"' in tp and "a-pop" not in tp
   and '<span class="a-type" data-at="2.100" data-anim="type" data-dur="0.100" data-cps=28.0 data-keep=1>ROUTE NORTH</span>' in tp,
   "pill \"anim\": \"type\": the box in .1 s with no scale pop, then its text types in (28 letters a second, the rest holding its place)")
ok(f'<div class="ps" style="left:50.000%;top:55.200%"><span class="a-type" data-at="{2.1 + 11 / 28 + .05:.3f}" data-anim="type"' in tp and "a-rise" not in tp,
   "... its sub-line types in after the text")
st = CF.html({"type": "stamp", "t": 1.0, "text": "JUNE 6", "sub": "SECTOR 4", "anim": "type", "cps": 20}, 1920, 1080)
ok('<div class="sb a-fade" data-at="1.000" data-anim="fade" data-dur="0.100">' in st and 'data-at="1.100" data-anim="type" data-dur="0.100" data-cps=20.0 data-keep=1>JUNE 6<' in st
   and f'data-at="{1.1 + 6 / 20 + .05:.3f}" data-anim="type" data-dur="0.100" data-cps=20.0 data-keep=1>SECTOR 4<' in st,
   "stamp \"anim\": \"type\" + its own \"cps\": the date types in, then the place")
cn = CF.html({"type": "pill", "t": 3.0, "count": 45, "label": "YEARS", "anim": "type"}, 1920, 1080)
ok('data-at="3.100" data-anim="count"' in cn and "data-keep=1>YEARS</span>" in cn, "a typed count pill: the number counts from .1 s, its label types")
x1, x2 = {"type": "pill", "t": 1, "anim": "type"}, {"type": "stamp", "t": 1}
CF.defaults(x1); CF.defaults(x2)
ok(x1["fadeIn"] == .1 and x2["fadeIn"] == .3, "a typed tag's layer is there in .1 s (the others still fade in over .3 s)")
b = io.StringIO()
with contextlib.redirect_stdout(b):
    h = CF.html({"type": "pill", "t": 1, "text": "X", "anim": "typed"}, 1920, 1080)
ok("a-pop" in h and '"anim": "typed" is not one of pop | type' in b.getvalue(), "an unknown \"anim\" is named in the build log and the pill pops")
LONG = {"type": "pill", "t": 3.6, "until": 5.1, "fadeOut": .4, "text": "THE LONGEST UNSOLVED HIJACKING IN AVIATION HISTORY", "color": "red",
        "sub": "Flight 305, Portland to Seattle", "anim": "type"}                # (review 2026-11-11: it faded out at "...IN AVIA", no sub-line)
fit = [out_of(CF.html, dict(LONG, **k), 1920, 1080) for k in ({}, {"until": 8.0})]
fst = out_of(CF.html, {"type": "stamp", "t": 1.0, "until": 2.0, "text": "NOVEMBER 24, 1971", "sub": "PORTLAND, OREGON", "anim": "type"}, 1920, 1080)
ok("WARNING pill 'THE LONGEST UNSOLVED HIJACKING': types in for 3.0 s but is on screen 1.1 s before it fades" in fit[0] and fit[1] == ""
   and "WARNING stamp 'NOVEMBER 24, 1971': types in for 1.3 s but is on screen 0.5 s" in fst,
   "a typed pill / stamp still typing when it starts to fade out is named in the build log (one that fits: nothing)")
ct = getattr(LK, "contrast", lambda a, b: 0)                           # (an older looks.py has none: a FAIL, not a crash)
ok(ct("#000", "#fff") == 21 and ct("#b9cdbf", "#efe4c8") < 1.5 and ct("#2a251d", "#efe4c8") > 7,
   "the sub-line's old light ink on a cream ground is ~1.3:1 (invisible), a dark sub_ink ~12:1")
ok(".ps{" in CF.CSS and "text-shadow:0 0 1px #000,0 0 1px #000" in CF.CSS.split(".ps{")[1].split("}")[0],
   "the default sub-line has a thin dark outline (it reads on light sand / a cream board; on a dark shot it shows nothing new)")
ok(LK.themed_css(".ps{color:#b9cdbf}", {"palette": {"sub_ink": "#e0e0e0"}}).endswith("\n.tx-pill .ps{color:#e0e0e0}"),
   "a light sub_ink only sets the colour (it keeps the dark outline), of a pill over the picture only")
LID = "placeholder_sandtable"
os.makedirs(os.path.dirname(U.path(LID, "theme.json")), exist_ok=True)
json.dump({"DOC3D": {"name": "Placeholder sand table", "casefile": {"white": "#efe4c8", "pill_anim": "type", "stamp_anim": "type", "type_cps": 24,
                                                                     "sub_ink": "#2a251d"}}}, open(U.path(LID, "theme.json"), "w", encoding="utf-8"))
SL8 = "doc3d-tags-pieces"; os.makedirs(os.path.join(PROJ, SL8))
PIECES = [{"id": "jet", "kind": "piece", "shape": "jet", "len": .6, "at": [-4.5, 1.2, -1.0]}, {"id": "prop", "kind": "piece", "shape": "prop", "at": [-4.0, 2.5]},
          {"id": "car", "kind": "piece", "shape": "car", "at": [-3.0, 3.0]}, {"id": "tank", "kind": "piece", "shape": "tank", "color": "#b8352d", "at": [4.5, 3.0]},
          {"id": "marker", "kind": "piece", "shape": "marker", "at": [4.6, -.4]}, {"id": "chute", "kind": "piece", "shape": "chute", "len": .6, "at": [-3.5, 1.5, -2.5], "seed": 4},
          {"id": "ship", "kind": "piece", "shape": "ship", "at": [5.0, 1.0]}]
ROUTE = [[-4.5, -1.0], [-1.0, 2.6], [2.0, 2.4], [1.6, -1.8], [4.6, -2.2]]            # over a hill, across the bay (water) and through the trees
json.dump({"title": "placeholder", "theme": LID, "music": False, "duration": 9,
           "sets": {"table": {"type": "diorama", "size": [12, 8], "thick": 1.2, "water": {"level": 0},
                              "land": [[[-6, -4], [6, -4], [6, 4], [1.6, 4], [1.2, 1.4], [-.4, .6], [-2.2, 1.2], [-2.6, 4], [-6, 4]]],
                              "terrain": {"height": .3, "rough": .12, "seed": 5, "hills": [{"at": [-2.6, -1.6], "r": 1.6, "h": .8}]},
                              "scatter": [{"kind": "tree", "n": 40, "area": [.6, -3.0, 3.2, -.6], "seed": 8, "scale": 1.5}],
                              "items": PIECES + [{"id": "route", "kind": "trail", "points": ROUTE, "color": "#c8312c"},           # no "at": still on the ground
                                                 {"id": "zone", "kind": "trail", "points": [[.4, -3.2], [3.4, -3.2], [3.4, -.5], [.4, -.5]], "closed": True,
                                                  "at": [0, 0, 0], "width": .06}],
                              "damage": [{"at": [0, 0], "r": .5, "t": 6.0}],   # both trails' "at" (no pieces, no trees): review 2026-11-11
                              "acts": [{"target": "route", "do": "draw", "t": 1.0, "until": 3.0}, {"target": "zone", "do": "draw", "t": 3.0, "until": 4.5},
                                       {"target": "jet", "do": "move", "path": ROUTE, "t": 1.0, "until": 3.0}, {"target": "zone", "do": "hide", "t": 6.5, "dur": 1.0}]}},
           "shots": [{"t": 0, "set": "table", "cam": {"from": {"target": [0, 0, 0], "dist": 12, "elev": 45, "az": 0}}}],
           "texts": [{"t": 5.0, "until": 8.0, "type": "pill", "text": "ROUTE NORTH", "color": "white", "x": .5, "y": .5, "sub": "First wave"},
                     {"t": 5.0, "until": 8.0, "type": "pill", "text": "HOLD", "color": "green", "x": .5, "y": .2, "anim": "pop"},
                     {"t": .2, "until": 4.0, "type": "stamp", "text": "June 6", "sub": "Sector 4"},
                     {"t": 8.0, "until": 9.0, "type": "board", "pills": [{"text": "1,200 MEN", "color": "white", "x": .5, "y": .5, "sub": "Landed"}]}]},
          open(os.path.join(PROJ, SL8, "doc.json"), "w", encoding="utf-8"))
o8 = out_of(D.build, SL8)
hd8 = jr(PROJ, SL8, "hf", "doc.json"); tx8 = hd8["texts"]
ok([t.get("anim") for t in tx8[:3]] == ["type", "pop", "type"] and tx8[3]["pills"][0].get("anim") == "type" and tx8[0].get("cps") == 24
   and tx8[0]["fadeIn"] == .1 and "data-cps=24.0 data-keep=1>ROUTE NORTH" in tx8[0]["html"],
   "the look's casefile pill_anim / stamp_anim / type_cps type every tag (a board's pills too); a tag's own \"anim\": \"pop\" wins")
pg8 = open(os.path.join(PROJ, SL8, "hf", "index.html"), encoding="utf-8").read()
ok("\n.tx-pill .ps{color:#2a251d;text-shadow:0 0 2px rgba(255,255,255" in pg8 and "\n.ps{color:#2a251d" not in pg8 and "#efe4c8" in pg8,
   "sub_ink: a pill's sub-line over the picture in the look's dark ink (a light halo) - not a board's pills (dark on the dark board)")
ok("WARNING pill '1,200 MEN': types in for" in o8 and o8.count("types in for") == 1,
   "the build names the board's typed pill that cannot type out before the board fades (the other typed tags fit)")
EV = ("(() => { const S = window.__doc3d.SETS.table, G = S.ground, V3 = S.scene.position.constructor, o = {tr: {}, pc: {}};"
      " for (const id of ['route', 'zone']) { const g = S.items[id], m = g.children[0], pa = m.geometry.attributes.position, ix = m.geometry.index; let worst = 0;"
      "  m.updateWorldMatrix(true, false); for (let i = 0; i < (pa ? pa.count : 0); i++) { const w = new V3(pa.getX(i), pa.getY(i), pa.getZ(i)).applyMatrix4(m.matrixWorld);"
      "  worst = Math.max(worst, Math.abs(w.y - G.heightAt(w.x, w.z) - .03)); }"
      "  o.tr[id] = {verts: pa ? pa.count : 0, drawn: m.geometry.drawRange.count, total: ix ? ix.count : 0, worst, layers: m.layers.mask, order: m.renderOrder,"
      "  normals: !!m.geometry.attributes.normal, gy: g.position.y, blast: S.damage.some(d => d.o === g), op: m.material.opacity}; }"
      " for (const id of ['jet', 'prop', 'car', 'tank', 'marker', 'chute', 'ship']) { const g = S.items[id]; let meshes = 0, flat = true; const lines = [];"
      "  g.traverse(c => { if (c.isMesh) { meshes++; for (const mt of [].concat(c.material)) flat = flat && mt.flatShading; }"
      "  if (c.isLine) { const a = c.geometry.attributes.position; lines.push([Math.hypot(a.getX(0), a.getZ(0)), a.getY(0)]); } });"
      "  o.pc[id] = {meshes, flat, lines, p: [g.position.x, g.position.y, g.position.z], ry: g.rotation.y}; }"
      " const box = document.querySelector('.tx-pill .pl.a-fade'), sp = box && box.querySelector('.a-type'), pop = document.querySelector('.tx-pill .pl.a-pop'),"
      "  ps = document.querySelector('.tx-pill .ps'), bps = document.querySelector('.tx-board .ps'), rest = sp && sp.lastElementChild;"
      " o.box = box && {op: +getComputedStyle(box).opacity, tf: getComputedStyle(box).transform, w: box.getBoundingClientRect().width,"
      "  typed: sp.firstChild && sp.firstChild.nodeType === 3 ? sp.firstChild.textContent : '', rest: rest ? rest.textContent : '',"
      "  hidden: rest ? getComputedStyle(rest).visibility : ''};"
      " o.pop = pop && getComputedStyle(pop).transform; o.ps = ps && getComputedStyle(ps).color; o.bps = bps && getComputedStyle(bps).color; return o; })()")
EVT = [.9, 1.5, 1.52, 2.0, 5.05, 5.3, 7.0]
r8 = subprocess.run(["node", os.path.join(ROOT, "studio", "threed", "capture.js"), os.path.join(PROJ, SL8, "hf"), os.path.join(TMP, "ev8"), "eval",
                     ",".join(map(str, EVT)), EV], capture_output=True, text=True, env=D._capture_env(hd8), timeout=600)
E8 = {float(l.split(" ", 2)[1]): json.loads(l.split(" ", 2)[2]) for l in r8.stdout.splitlines() if l.startswith("eval ")}
ok(r8.returncode == 0 and sorted(E8) == EVT, "the built page loads in headless Chrome and answers at every time" + ("" if r8.returncode == 0 else ": " + r8.stderr[-600:]))
if sorted(E8) == EVT:                                                 # (DOC3D_ALL=1 on a page that did not load: the checks above say so)
    rt = [E8[t]["tr"]["route"] for t in (.9, 2.0, 7.0)]                    # its draw act runs 1.0 -> 3.0 s
    half = int(rt[1]["total"] * .5 / 6) * 6
    ok(rt[0]["drawn"] == 0 and rt[1]["drawn"] == half and rt[2]["drawn"] == rt[2]["total"] > 0 and E8[2.0]["tr"]["zone"]["drawn"] == 0
       and E8[7.0]["tr"]["zone"]["drawn"] == E8[7.0]["tr"]["zone"]["total"] > 0,
       f"trail + act \"draw\": nothing before it, half at its middle ({rt[1]['drawn']} of {rt[1]['total']} indices), whole after it")
    ok(all(E8[7.0]["tr"][k]["worst"] < .005 for k in ("route", "zone")) and E8[7.0]["tr"]["route"]["gy"] > .1,
       f"a trail lies on the terrain (and the water's surface) at its lift everywhere, also without \"at\" (worst "
       f"{max(E8[7.0]['tr'][k]['worst'] for k in ('route', 'zone')):.4f} m off) - never over the trees' crowns or under the water")
    ok(all(E8[7.0]["tr"][k]["layers"] == 2 and E8[7.0]["tr"][k]["order"] == 5 and E8[7.0]["tr"][k]["normals"] for k in ("route", "zone")),
       "a trail: layer 1 (out of the AO + depth-of-field depth passes), drawn after water, with normals")
    ok(not any(E8[t]["tr"][k]["blast"] for t in EVT for k in ("route", "zone")) and E8[5.3]["tr"]["zone"]["op"] == 1 and 0 < E8[7.0]["tr"]["zone"]["op"] < 1,
       f"a blast over a trail's \"at\" (6.0 s) leaves it lying on the ground in its colour (the checks above at 7.0 s), and a \"hide\" after it "
       f"still fades it ({E8[7.0]['tr']['zone']['op']:.2f} half way; it tipped out of the table and vanished in one frame)")
    pc = E8[7.0]["pc"]
    ok(all(pc[k]["meshes"] >= 2 and pc[k]["flat"] for k in ("jet", "prop", "car", "tank", "marker", "chute")) and pc["ship"]["meshes"] == 2,
       "piece: jet / prop / car / tank / marker / chute build as flat-shaded tokens (an unknown shape: a marker)")
    CL = .6
    ok(len(pc["chute"]["lines"]) == 4 and all(abs(r - CL * .5 * math.sin(math.pi * .42)) < 1e-3 and abs(y - (CL * .9 + CL * .5 * math.cos(math.pi * .42))) < 1e-3
                                              for r, y in pc["chute"]["lines"]), "the chute's lines start at its canopy's rim (they hung in the air under it)")
    ok('piece "shape": "ship"' in r8.stderr, "an unknown piece shape is named in the scene warnings")
    p0, pa_, pb_, p1 = (E8[t]["pc"]["jet"]["p"] for t in (.9, 1.5, 1.52, 2.0))       # 1.5 -> 1.52 s: on the path's first (straight) leg
    dx, dz = pb_[0] - pa_[0], pb_[2] - pa_[2]; ry = E8[1.5]["pc"]["jet"]["ry"]
    ok(math.hypot(p1[0] - p0[0], p1[2] - p0[2]) > 1 and (dx * math.sin(ry) + dz * math.cos(ry)) / max(1e-9, math.hypot(dx, dz)) > .95 and abs(p1[1] - 1.2) < 1e-6,
       "a piece with a \"move\" act flies its path nose first (+z) at the height it was placed at")
    bx = [E8[t]["box"] for t in (5.05, 5.3, 7.0)]
    ok(0 < bx[0]["op"] < 1 and bx[0]["typed"] == "" and bx[1]["typed"] == "ROUT" and bx[1]["rest"] == "E NORTH" and bx[1]["hidden"] == "hidden"
       and bx[2]["typed"] == "ROUTE NORTH" and abs(bx[0]["w"] - bx[2]["w"]) < .5 and all(b_["tf"].startswith("matrix(1, 0, 0, 1,") for b_ in bx),
       f"a typed tag in the page: the box comes first at its full width, then 'ROUT' + 'E NORTH' hidden, then the whole text - never scaled ({bx[1]['typed']!r})")
    ok(not E8[5.05]["pop"].startswith("matrix(1, 0, 0, 1,") and E8[7.0]["ps"] == "rgb(42, 37, 29)" and E8[7.0]["bps"] == "rgb(185, 205, 191)",
       "the tag with its own \"anim\": \"pop\" still pops; a pill's sub-line has the look's sub_ink, a board pill's keeps the board's light ink")

print("a .glb in a project subfolder (2026-11-15, report mwdw5fcr: the page asked for assets/models/x/model.glb, got a 404 and crashed)")


def tiny_glb(path, size=1.0):
    """a valid one-triangle .glb (glTF 2.0 binary) - `size` makes two of them different files"""
    import struct
    pos = struct.pack("<9f", 0, 0, 0, size, 0, 0, 0, size, 0)
    gj = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}],
          "meshes": [{"primitives": [{"attributes": {"POSITION": 0}}]}], "buffers": [{"byteLength": len(pos)}],
          "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": len(pos)}],
          "accessors": [{"bufferView": 0, "componentType": 5126, "count": 3, "type": "VEC3", "min": [0, 0, 0], "max": [size, size, 0]}]}
    js = json.dumps(gj).encode(); js += b" " * (-len(js) % 4)
    body = struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(pos), b"BIN\0") + pos
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "wb").write(struct.pack("<4sII", b"glTF", 2, 12 + len(body)) + body)


SLM = "doc3d-models"
tiny_glb(os.path.join(PROJ, SLM, "models", "a", "model.glb"), 1.0)
tiny_glb(os.path.join(PROJ, SLM, "models", "b", "model.glb"), 2.0)            # the same file name, another folder, other bytes
MODELS = [{"id": "m1", "kind": "model", "file": "models/a/model.glb", "at": [-1, 0]},
          {"id": "m2", "kind": "model", "file": "models/b/model.glb", "at": [1, 0]},
          {"id": "m0", "kind": "model", "file": "library/3d/human/human.glb", "at": [0, -1], "scale": .2}]   # (the tool folder's)
docm = {"title": "placeholder", "music": False, "duration": 3,
        "sets": {"s": {"type": "room", "size": [8, 6, 3], "items": MODELS}},
        "shots": [{"t": 0, "set": "s", "cam": {"from": {"pos": [0, 1.6, 5], "look": [0, .5, 0]}}}]}
json.dump(docm, open(os.path.join(PROJ, SLM, "doc.json"), "w", encoding="utf-8"))
om = out_of(D.build, SLM)
hm = jr(PROJ, SLM, "hf", "doc.json")
files = {i["id"]: i.get("file") or "" for i in hm["sets"]["s"]["items"]}
copied = {k: os.path.join(PROJ, SLM, "hf", "assets", *f.split("/")) for k, f in files.items()}
srcs = {"m1": os.path.join(PROJ, SLM, "models", "a", "model.glb"), "m2": os.path.join(PROJ, SLM, "models", "b", "model.glb"),
        "m0": os.path.join(ROOT, "library", "3d", "human", "human.glb")}
ok("EXIT" not in om and all(os.path.isfile(copied[k]) for k in files),
   f"hf/doc.json names each model's copy in hf/assets - the copy is there (a subfolder's, the tool folder's) {files} {om[-200:]!r}")
ok(len(set(files.values())) == 3 and all(os.path.isfile(copied[k]) and open(copied[k], "rb").read() == open(srcs[k], "rb").read() for k in files),
   "two models named model.glb in different subfolders stay two files, each with its own bytes")
ok(all(not os.path.isabs(f) and ".." not in f.split("/") for f in files.values()), f"...and every name stays inside hf/assets {files}")
if os.path.isfile(copied["m2"]):
    os.remove(copied["m2"])                                                  # a model whose file the page cannot load (a 404)
EVM = ("(() => { const S = window.__doc3d.SETS.s, o = {}; for (const id of ['m0', 'm1', 'm2']) { const g = S.items[id]; let n = 0;"
       " if (g) g.traverse(c => { if (c.isMesh) n++; }); o[id] = g ? {meshes: n, kids: g.children.length} : null; } return o; })()")
rm = subprocess.run(["node", os.path.join(ROOT, "studio", "threed", "capture.js"), os.path.join(PROJ, SLM, "hf"), os.path.join(TMP, "evm"), "eval",
                     "0.5", EVM], capture_output=True, text=True, encoding="utf-8", errors="replace", env=D._capture_env(hm), timeout=600)
EM = {float(l.split(" ", 2)[1]): json.loads(l.split(" ", 2)[2]) for l in rm.stdout.splitlines() if l.startswith("eval ")}.get(.5) or {}
ok(rm.returncode == 0 and (EM.get("m1") or {}).get("meshes") == 1 and (EM.get("m0") or {}).get("meshes", 0) >= 1,
   f"the page loads the subfolder's model and the tool folder's ({EM}) " + ("" if rm.returncode == 0 else rm.stderr[-500:]))
ok(EM.get("m2") == {"meshes": 0, "kids": 0} and f'model "{files["m2"]}" did not load' in rm.stderr,
   "a model the page cannot load: a warning naming it and an empty group - the page goes on (it threw \"reading 'scene'\")")
docx = json.loads(json.dumps(docm)); docx["sets"]["s"]["items"].append({"id": "m3", "kind": "model", "file": "models/c/missing.glb"})
json.dump(docx, open(os.path.join(PROJ, SLM, "doc.json"), "w", encoding="utf-8"))
ox = out_of(D.build, SLM)
ok("[doc3d] model file not found: models/c/missing.glb (looked in the project folder and the tool folder)" in ox,
   f"a model in neither the project nor the tool folder stops the build with its name (it was left out silently) {ox[-160:]!r}")

print("a model file the build itself puts in hf/assets (2026-11-15 review: \"human.glb\", the mannequin the build copies there, rendered "
      "before the model fix above and then stopped the build with \"model file not found\")")
SLH = "doc3d-own-models"
OWN = {"h1": ("human.glb", ("human", "human.glb")), "h2": ("human2.glb", ("human", "human2.glb")),
       "p1": ("people/suit_m.glb", ("people", "suit_m.glb"))}                 # (no person in this doc wears suit_m)
os.makedirs(os.path.join(PROJ, SLH), exist_ok=True)
json.dump({"title": "placeholder", "music": False, "duration": 3,
           "sets": {"s": {"type": "room", "size": [8, 6, 3], "items": [{"id": k, "kind": "model", "file": f, "at": [i - 1, 0]}
                                                                    for i, (k, (f, _)) in enumerate(OWN.items())]}},
           "shots": [{"t": 0, "set": "s", "cam": {"from": {"pos": [0, 1.6, 5], "look": [0, .5, 0]}}}]},
          open(os.path.join(PROJ, SLH, "doc.json"), "w", encoding="utf-8"))
HP = os.path.join(PROJ, SLH, "hf", "doc.json")


def built_files(slug):
    o = out_of(D.build, slug)
    return o, ({i["id"]: i.get("file") for i in jr(HP)["sets"]["s"]["items"]} if os.path.isfile(HP) else {})


def same_size(a, b):
    return os.path.isfile(a) and os.path.isfile(b) and os.path.getsize(a) == os.path.getsize(b)


oh, fh = built_files(SLH)
ok("EXIT" not in oh and fh == {k: f for k, (f, _) in OWN.items()}
   and all(same_size(os.path.join(PROJ, SLH, "hf", "assets", *f.split("/")), os.path.join(ROOT, "library", "3d", *lib)) for f, lib in OWN.values()),
   f"\"human.glb\", \"human2.glb\" and \"people/<look>.glb\" build under that name, with the library's file in hf/assets - never "
   f"\"model file not found\" {fh} {oh[-200:]!r}")
tiny_glb(os.path.join(PROJ, SLH, "human.glb"), 3.0)                           # the project's OWN human.glb
oh, fh = built_files(SLH)
mine = os.path.join(PROJ, SLH, "hf", "assets", fh.get("h1") or "-")
ok("EXIT" not in oh and (fh.get("h1") or "").endswith("_human.glb") and os.path.isfile(mine)
   and open(mine, "rb").read() == open(os.path.join(PROJ, SLH, "human.glb"), "rb").read()
   and same_size(os.path.join(PROJ, SLH, "hf", "assets", "human.glb"), os.path.join(ROOT, "library", "3d", "human", "human.glb")),
   f"...a project's own human.glb still wins, as its own copy - the mannequin in hf/assets stays the mannequin {fh}")
if FAILED:
    raise SystemExit(f"{len(FAILED)} FAILED of {N[0]} checks:\n  " + "\n  ".join(FAILED))
print(f"ALL OK ({N[0]} checks)")
shutil.rmtree(TMP, ignore_errors=True)
