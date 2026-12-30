"""My short styles dry run (Shorts Studio: save a competitor's format once, reuse it with one click) - no YouTube, no voice, no render:
every file goes to a temp folder (projects/ + user_styles/), the reference short / our short are 3 s ffmpeg test clips. Every name,
link, channel and sentence in the fixture is MADE UP (placeholders) - never a member's request or a competitor's words.

  .venv\\Scripts\\python.exe tools\\shortstyle_selftest.py        -> "ALL OK (N checks)" or the first failed check

What it walks through: save-style from a finished competitor request (the format kept, NONE of the competitor's words outside the
private ref/, poster + preview from OUR short, the request linked), save-style again = the same style refreshed (no duplicate card),
--update keeps the poster's real source, save-style refusals, the style never in the Style catalog / Head Cast / Podcast Reaper clip
styles / Stickman looks / Autopilot's long-form styles but in GET /api/shorts/styles + Autopilot's Shorts formats, POST /api/shorts
with short_style and no upload (the recipe copied into the request), the SAVED STYLE block of `show` (ONE word target, the same in
`new` / script.txt), `length` from the style (the member's own number wins), apply-style (falsy keys too, target, style.json, uses),
the competitor form's save option (default name, unticked, an old page that sends no field), `add` repeating the save reminder and
`done` saving a forgotten format by itself (or saying loudly that it could not), save-style --update from a request made FROM the
style (the format kept), rename (a backslash in the name) / delete through the API (the requests + Autopilot that use it named),
a deleted style: requests in progress finish on their copy, the others get clear errors with the style's NAME, My videos shows the
current names, a stickman-engine style on a Stickman Studio request, old competitor requests unchanged, `studio.shorts auto` keeping
the style's length. Autopilot's style:<id> Shorts runs (and the pause after a delete) are covered in tools/autopilot_selftest.py."""
import contextlib, io, json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="shortstyle_selftest_")
os.environ["YTA_AUTOPILOT_DIR"] = os.path.join(TMP, "autopilot")
os.environ["YTA_NO_AUTOPILOT"] = "1"                   # no background loop when app.server is imported
PROJ = os.path.join(TMP, "projects"); os.makedirs(PROJ)

from app import jobs, reqtool as R                     # noqa: E402
from studio import clipper, user_styles as U           # noqa: E402
jobs.PROJ = R.PROJ = clipper.PROJ = PROJ
U.DIR = os.path.join(TMP, "user_styles"); os.makedirs(U.DIR)
from studio.stickman import themes as T                # noqa: E402
T._ROOT = TMP                                          # cloned stickman looks are read from TMP/user_styles too
from app import short_saved as SV, shorts_req as SR    # noqa: E402

N = [0]
KEEP_GOING = os.environ.get("SS_ALL") == "1"           # SS_ALL=1: report every failed check instead of stopping at the first
FAILED = []


def ok(cond, what):
    N[0] += 1
    if not cond:
        if KEEP_GOING:
            FAILED.append(what); print(f"  FAIL {what}"); return
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")


def out_of(fn, *a):
    """stdout of a console verb (SystemExit -> its message appended)"""
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        try:
            fn(*a)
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


def clip(p, secs=3, color="0x2266aa"):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c={color}:s=360x640:d={secs}", "-f", "lavfi",
                    "-i", f"sine=frequency=440:duration={secs}", "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", p],
                   check=True, capture_output=True)


def words(text):
    return [{"w": x, "s": round(i * 0.3, 2), "e": round(i * 0.3 + 0.25, 2)} for i, x in enumerate(text.split())]


# ------------------------------------------------------------------ the fixture: a finished competitor request (all placeholders)
THEIRS = ["Placeholder hook line one for the selftest only.", "Placeholder turn line two for the selftest only.",
          "Placeholder payoff line three for the selftest only.", "Placeholder question line four for the selftest?"]
REF = "https://www.youtube.com/shorts/xxxxxxxxxxx"
SLUG = "ss-selftest-0001"
SUB = SLUG + "_1"
STAGES = {k: {"label": l, "status": "done", "pct": 100, "detail": ""} for k, l in SR.FORMATS["competitor"][1]}
w(os.path.join(PROJ, SLUG, "job.json"), {"id": "00000000", "slug": SLUG, "title": "the same format for my nature channel",
                                         "created": 1700000000.0, "kind": "shorts", "status": "done", "stage": "check",
                                         "options": {"idea": "the same format for my nature channel", "script": "", "links": [],
                                                     "angle": "", "seconds": 30, "count": 1, "language": "English", "voice": "auto", "notes": "",
                                                     "ref_link": REF, "rules": "max 1 animation every 8 s",
                                                     "format": "competitor", "format_name": "My competitor's format",
                                                     "style_name": "My competitor's format", "runner": "claude"},
                                         "files": [], "stages": STAGES, "videos": [SUB + "/out/short_sd.mp4"], "video": SUB + "/out/short_sd.mp4"})
rev = ["# Reverse: Example title", "",
       "Competitor: Example_channel - 1M views - https://www.youtube.com/watch?v=xxxxxxxxxxx (PRIVATE reference: never use their footage, voice, "
       "text or edit; ref/competitor.mp4 stays on this PC)", "", "## Their edit rhythm (1 cuts in 26 s = a new shot every 12.8 s)", "Cuts at: 24.0", "",
       "## Their story structure (91 words, 5.1 words/s, 18.1 s)", "Rewrite in OUR words ...", "",
       f"-   0.2-  3.0 s  **HOOK**: {THEIRS[0]}", f"-   3.1-  5.6 s  **TURN**: {THEIRS[1]}", f"-  13.0- 16.2 s  **PAYOFF**: {THEIRS[2]}",
       f"-  16.3- 18.1 s  **QUESTION (comment bait)**: {THEIRS[3]}", "", "## Writing rules", "- Same beat order."]
w(os.path.join(PROJ, SUB, "reverse.md"), "\n".join(rev) + "\n")
WORDS = words("A small goat walked onto this cliff edge. Then the wind picked up again, hard. Brave, or lost? What happened next?")
w(os.path.join(PROJ, SUB, "words.json"), {"duration": WORDS[-1]["e"], "words": WORDS})
w(os.path.join(PROJ, SUB, "shorts.json"), {"format": "commentary", "topic": "a goat on a windy cliff", "caption": "bounce", "layout": "full",
                                           "music": "src/their_track.mp3", "watermark": None, "drop": "lifts", "emph": ["goat"], "loop": False,
                                           "end_pad": 0.4, "cut_fx": "whoosh", "grade": "crisp", "pre": "crop=1080:1200:0:300,",
                                           "shots": [{"at": 0, "src": "src/c1.mp4", "in": 41.0}, {"at": "Then", "src": "src/c1.mp4", "in": 3.0}],
                                           "devices": [{"type": "ring", "at": "goat", "dur": 1.4, "x": 400, "y": 1815},
                                                       {"type": "freeze", "at": "Brave,", "dur": 1.0}]})
w(os.path.join(PROJ, SUB, "sound", "cues.json"), {"v": 2, "cues": [{"t": 3.0, "file": "whoosh-a.wav"}, {"t": 4.5, "file": "riser-b.wav"}]})
w(os.path.join(PROJ, SUB, "sound", "cuts.json"), [3.0])
w(os.path.join(PROJ, SUB, "soundreap", "sound_map.json"), {"video": "competitor.mp4", "duration": 26.0, "cuts": [24.0],
                                                            "events": [{"t": 1.0, "kind": "whoosh", "on_cut": False}, {"t": 24.0, "kind": "impact", "on_cut": True}],
                                                            "music": {"tempo": 96, "db_under_voice": -18}})
clip(os.path.join(PROJ, SUB, "out", "short_sd.mp4"), 7, "0x2a7a3a")             # OUR short
clip(os.path.join(PROJ, SUB, "ref", "competitor.mp4"), 3, "0xaa2222")           # their reference (private)
w(os.path.join(PROJ, SUB, "ref", "competitor.info.json"), {"title": "Example title", "uploader": "Example_channel",
                                                            "channel_url": "https://www.youtube.com/channel/UCxxxxxxxxxxxxxxxxxxxxxx"})

print("save-style")
txt = out_of(SR.main, ["save-style", SLUG, "--notes", "Hook = the animal in danger in frame 1, the outcome withheld."])
ok("[style] saved \"Nature format\"" in txt and "Tell the member" in txt, f"save-style saves it under the default name from the idea ({txt.splitlines()[0][:70]})")
SID = "nature_format"
D = os.path.join(U.DIR, SID)
ok(all(os.path.isfile(os.path.join(D, f)) for f in ("request.json", "shortstyle.json", "STYLE.md", "sound_map.json", "poster.jpg", "preview.mp4")),
   "user_styles/<id>/ has request.json, shortstyle.json, STYLE.md, sound_map.json, poster.jpg, preview.mp4")
req = jr(D, "request.json")
rec = jr(D, "shortstyle.json")
ok(req["format"] == "shortstyle" and req["status"] == "ready" and req["shortstyle"]["engine"] == "commentary" and req.get("preview_src") == "own",
   "request.json: format shortstyle, ready, engine commentary, the poster is from OUR short")
ok([b["tag"] for b in rec["structure"]["beats"]] == ["HOOK", "TURN", "PAYOFF", "QUESTION"] and rec["structure"]["ending"] == "question"
   and rec["pace"]["wps_theirs"] == 5.1 and rec["rhythm"]["shot_s_theirs"] == 12.8, "the beat map (tags + timing), pace, rhythm and ending are kept")
ok(rec["recipe"]["caption"] == "bounce" and rec["recipe"]["loop"] is False and rec["recipe"]["watermark"] is None and rec["recipe"]["music"] == "auto"
   and "pre" not in rec["recipe"] and "drop" not in rec["recipe"] and "shots" not in rec["recipe"],
   "the look keys are kept (falsy ones too); their music track becomes our own bed; topic-bound keys (pre, drop, shots) are not")
ok({(d["type"], d["beat"]) for d in rec["devices"]} == {("ring", "HOOK"), ("freeze", "QUESTION")}, f"device kinds + the beat they sit on: {rec['devices']}")
ok(rec["sound"]["map"] == "sound_map.json" and rec["sound"]["kinds"] == {"whoosh": 1, "riser": 1} and rec["sound"]["theirs_per_10s"] == 0.8,
   "the sound pattern: our cue kinds + their density from sound_map.json (timing only)")
ok(rec["length"]["seconds"] == 26 and rec["notes"].startswith("Hook = the animal"), "the length (their short's 26 s) and Claude's format notes")
blob = "".join(open(os.path.join(D, f), encoding="utf-8").read() for f in ("request.json", "shortstyle.json", "STYLE.md", "sound_map.json"))
ok(not any(s_ in blob or s_[:30] in blob for s_ in THEIRS), "NONE of the competitor's sentences outside the private ref/ folder")
ok(os.path.isfile(os.path.join(D, "ref", "reverse.md")) and os.path.isfile(os.path.join(D, "ref", "reference.mp4")) and
   THEIRS[0] in open(os.path.join(D, "ref", "reverse.md"), encoding="utf-8").read(), "their reverse.md + reference video stay private in ref/")
ok(not any(f.endswith((".wav", ".mp3", ".m4a")) for f in os.listdir(D)), "never their audio (no voice / music / sfx files)")
j = jr(PROJ, SLUG, "job.json")
ok(j["options"]["saved_style"] == SID and j["options"]["saved_style_name"] == "Nature format", "the request is linked (My videos offers the style again)")
ok("EXIT" in out_of(SR.main, ["save-style", "no-such-request"]), "save-style on a missing request refuses")
ok("--update" in out_of(SR.main, ["show", SLUG]), "show on the saved request says it is saved (+ how to refresh it)")
txt = out_of(SR.main, ["save-style", SLUG, "--no-media"])
ok("already saved as \"Nature format\"" in txt and sorted(os.listdir(U.DIR)) == [SID] and jr(PROJ, SLUG, "job.json")["options"]["saved_style"] == SID,
   "save-style AGAIN on a saved request refreshes the same style (no duplicate card, the request keeps pointing at it)")
out_of(SR.main, ["save-style", SLUG, "--name", "nature FORMAT", "--no-media"])
ok(sorted(os.listdir(U.DIR)) == [SID], "the same name again (any case) refreshes it too")
txt = out_of(SR.main, ["save-style", SLUG, "--update", SID, "--name", "Nature rescue", "--no-media"])
rec2 = jr(D, "shortstyle.json")
ok(SV._read(SID)["name"] == "Nature rescue" and rec2["notes"].startswith("Hook = the animal") and len(os.listdir(U.DIR)) == 1,
   "--update refreshes the same style (new name, Claude's notes kept, no second style)")
rq_ = jr(D, "request.json"); rq_["preview_src"] = "reference"; w(os.path.join(D, "request.json"), rq_)   # a poster cut from THEIR short
out_of(SR.main, ["save-style", SLUG, "--update", SID, "--no-media"])
ok(SV._read(SID)["preview_src"] == "reference", "--update --no-media keeps a reference-frame poster labelled 'reference' (never relabelled ours)")
out_of(SR.main, ["save-style", SLUG, "--update", SID])
ok(SV._read(SID)["preview_src"] == "own" and os.path.isfile(os.path.join(D, "poster.jpg")), "a new poster cut from OUR short -> 'own' again")
ok(SV.guess_name("the same format, but about Roman history facts") == "Roman History Facts format" and SV.guess_name("") == "My short style",
   "default names from the idea")
j0 = jr(PROJ, SLUG, "job.json")
txt = out_of(SR.main, ["save-style", SLUG, "--name", "Second one", "--no-media", "--update", "nope"])
ok("no saved short style 'nope'" in txt, "--update of a style that does not exist refuses")
txt = out_of(SR.main, ["save-style", SLUG, "--name", "Second one", "--no-media"])
ok("NEXT: write the format notes" in txt and os.path.isdir(os.path.join(U.DIR, "second_one")), "another --name = a separate style; saved without notes -> it asks for them")
p2 = os.path.join(U.DIR, "second_one", "STYLE.md")
open(p2, "w", encoding="utf-8").write(open(p2, encoding="utf-8").read().split("## Format notes (Claude)")[0]
                                      + "## Format notes (Claude)\nTwo-option question at the end, freeze on the turn.\n")
ok(SV.get("second_one")[1]["notes"].startswith("Two-option question") and "format notes: Two-option question" in out_of(SR.main, ["style", "second_one"]),
   "notes Claude writes into STYLE.md by hand reach the SAVED STYLE block")
out_of(SR.main, ["delete-style", "second_one"])
w(os.path.join(PROJ, SLUG, "job.json"), j0)                # the request stays linked to the first style
ok(not os.path.exists(os.path.join(U.DIR, "second_one")), "delete-style (console) removes it")

print("other catalogs never list it")
from studio import styles as S, clipstyles as CS, headcast_styles as HS   # noqa: E402
ok(SID not in [e["id"] for e in U.entries()], "not in the Style catalog entries (studio.user_styles.entries)")
ok(SID not in [s["id"] for s in S.available()], "not in studio.styles.available()")
ok(SID not in [c["id"] for c in CS.available()], "not in the Podcast Reaper clip styles")
ok(SID not in [p.get("id") for p in HS.user_presets(ready_only=False)], "not in the Head Cast styles")
ok(SID not in T.user_themes() and T.load_user(SID) is None, "not a Stickman look")
from studio import autopilot as AP                     # noqa: E402
ok(SID not in [s["id"] for s in AP.styles()], "not in Autopilot's long-form style list")
from app import short_saved as _SV                     # noqa: E402  (the shipped pack's short styles - Instagram styles ig_* - are listed too)
ok(["style:" + SID] == [s["id"] for s in AP.short_styles() if not _SV.is_pack(s["id"].split(":", 1)[-1])], "in Autopilot's Shorts formats as style:<id>")
ok("is a saved SHORT style" in out_of(__import__("app.reaper", fromlist=["main"]).main, ["show", SID]),
   "app.reaper refuses it (a saved short style, not a Video Reaper request)")

print("page API")
from app import server                                 # noqa: E402
c = server.app.test_client()
H = {"Origin": "http://localhost"}
st_ = c.get("/api/shorts/styles").get_json()
st_["styles"] = [x for x in st_["styles"] if not x.get("pack")]   # the shipped pack's short styles (Instagram styles) are listed too
ok([x["id"] for x in st_["styles"]] == [SID] and st_["styles"][0]["poster"].startswith(f"/user_styles/{SID}/poster.jpg")
   and st_["styles"][0]["seconds"] == 26 and st_["styles"][0]["engine_name"], "GET /api/shorts/styles: the card (name, engine, length, poster)")
ok(c.get(f"/user_styles/{SID}/poster.jpg").status_code == 200 and c.get(f"/user_styles/{SID}/ref/reference.mp4").status_code == 404,
   "the poster is served; the private reference never is")
ok(SID not in [x["id"] for x in c.get("/api/clipstyles").get_json()], "GET /api/clipstyles does not list it")
ok(SID not in json.dumps(c.get("/api/headcast/styles").get_json()), "GET /api/headcast/styles does not list it")
lk = c.get("/api/stickman/looks")
ok(lk.status_code == 404 or SID not in [x["id"] for x in lk.get_json()["mine"]], "GET /api/stickman/looks does not list it")
ok(SID not in [s["id"] for s in c.get("/api/styles").get_json()["styles"]], "GET /api/styles (the catalog page) does not list it")
rp = [r for r in c.get("/api/reaper").get_json() if r["id"] == SID]
ok(rp and rp[0]["format"] == "shortstyle", "GET /api/reaper lists it with format shortstyle (the Reaper tab's 'Use this style' opens Shorts Studio)")
res = c.post("/api/shorts", data={"format": "competitor", "short_style": SID, "idea": "a fox cub stuck in a garden fence", "seconds": "auto",
                                  "voice": "auto", "language": "English", "count": "1"}, headers=H)
ok(res.status_code == 200, f"POST /api/shorts with short_style and NO upload succeeds ({res.status_code} {res.get_json().get('error', '')})")
nj = res.get_json()
NS = nj["slug"]
o = nj["options"]
ok(o["short_style"] == SID and o["short_style_name"] == "Nature rescue" and o["style_name"] == "My style · Nature rescue" and o["format"] == "competitor"
   and o["engine"] == "commentary" and o["ref_link"] is None and "save_style" not in o, "the request: competitor + short_style, the pill 'My style · <name>'")
ok(nj["order"] == [k for k, _ in SR.STYLE_STAGES] and not os.path.exists(os.path.join(PROJ, NS, "ref")), "its stages skip the breakdown; no ref/ folder")
cp = jr(PROJ, NS, "style.json") if os.path.isfile(os.path.join(PROJ, NS, "style.json")) else {}
ok(cp.get("id") == SID and cp.get("name") == "Nature rescue" and len((cp.get("structure") or {}).get("beats") or []) == 4
   and os.path.isfile(os.path.join(PROJ, NS, "style_sound_map.json")), "the recipe is COPIED into the request when it is sent (style.json + its sound map)")
res = c.post("/api/shorts", data={"format": "competitor", "short_style": SID, "idea": "a heron that fishes with bread", "voice": "auto"}, headers=H)
NS2 = res.get_json()["slug"]                           # a second request: its copy is removed below (a request from before copies existed)
res = c.post("/api/shorts", data={"format": "competitor", "short_style": SID, "idea": "", "voice": "auto"}, headers=H)
ok(res.status_code == 400 and "topic" in res.get_json()["error"], "a saved style still needs the topic")
res = c.post("/api/shorts", data={"format": "competitor", "short_style": "gone_style", "idea": "x", "voice": "auto"}, headers=H)
ok(res.status_code == 400 and "not on this PC any more" in res.get_json()["error"], "an unknown / deleted style -> a clear 400")
res = c.post("/api/shorts", data={"format": "competitor", "idea": "x", "voice": "auto"}, headers=H)
ok(res.status_code == 400 and "competitor's short" in res.get_json()["error"], "a competitor request without a style still needs the reference")
res = c.post("/api/shorts", data={"format": "competitor", "idea": "the same format, but about Roman history facts", "voice": "auto",
                                  "ref_link": "https://www.youtube.com/shorts/abcdefghijk", "save_style": "1"}, headers=H)
ok(res.status_code == 200 and res.get_json()["options"]["save_style"] == "Roman History Facts format", "ticked 'Save this format' + no name -> the default name")
LS = res.get_json()["slug"]
ok([x["name"] for x in c.get("/api/shorts/styles").get_json()["learning"]] == ["Roman History Facts format"], "it shows as a 'being learned' card")
res = c.post("/api/shorts", data={"format": "competitor", "idea": "x", "voice": "auto", "ref_link": "https://www.youtube.com/shorts/abcdefghijk",
                                  "save_style": "1", "save_style_name": "My Roman one"}, headers=H)
MS = res.get_json()["slug"]
ok(res.get_json()["options"]["save_style"] == "My Roman one", "a typed name is kept")
res = c.post("/api/shorts", data={"format": "competitor", "idea": "x", "voice": "auto", "ref_link": "https://www.youtube.com/shorts/abcdefghijk",
                                  "save_style": ""}, headers=H)
US = res.get_json()["slug"]
ok(res.get_json()["options"]["save_style"] == "", "unticked (the page sends save_style='') -> save_style empty (Claude does not save it)")
res = c.post("/api/shorts", data={"format": "competitor", "idea": "foxes in the snow", "voice": "auto", "ref_link": "https://www.youtube.com/shorts/abcdefghijk"},
             headers=H)
ok(res.get_json()["options"]["save_style"] == "Foxes Snow format", "an old page that sends NO save_style field -> on by default (not 'unticked')")
shutil.rmtree(os.path.join(PROJ, res.get_json()["slug"]), ignore_errors=True)
res = c.post("/api/shorts", data={"format": "commentary", "idea": "crazy rescues", "voice": "auto", "short_style": SID}, headers=H)
ok(res.status_code == 200 and "short_style" not in res.get_json()["options"], "other formats ignore a stray short_style")

print("console: show / length / apply-style")
txt = out_of(SR.main, ["show", NS])
ok("SAVED SHORT STYLE \"Nature rescue\"" in txt and "Do NOT re-run `studio.shorts reverse`" in txt and "HOOK" in txt
   and f"python -m studio.shorts auto {NS}" in txt and "VOICE-OVER" in txt, "show prints the SAVED STYLE block (recipe, no reverse, the engine command)")
ok(not any(s_[:30] in txt for s_ in THEIRS), "the block carries none of their words")
WT = SV.word_target(SV.get(SID)[1], 26)
ok(WT and f"-> about {WT[0]} words at {WT[2]} w/s (the voice stops at 70 %" in txt and txt.count(" words at ") == 1,
   f"ONE word target in the block: the voice share (70 %) at the first short's pace ({WT and WT[0]} words)")
ok("SAVE THIS FORMAT: the member ticked" in out_of(SR.main, ["show", LS]) and "UNticked" in out_of(SR.main, ["show", US]),
   "competitor requests: the save reminder (ticked) / do-not-save (unticked)")
txt = out_of(SR.main, ["length", NS])
lj = jr(PROJ, NS, "length.json")
ok(lj["seconds"] == 26 and lj["short_style"] == SID and "Nature rescue" in lj["source"], f"length = the style's length, no re-measuring ({txt.strip()[:70]})")
nj_ = jr(PROJ, NS, "job.json"); nj_["options"]["seconds"] = 40
w(os.path.join(PROJ, NS, "job.json"), nj_)
out_of(SR.main, ["length", NS])
ok(jr(PROJ, NS, "length.json")["seconds"] == 40, "the member's own number wins over the style's length")
nj_["options"]["seconds"] = "auto"; w(os.path.join(PROJ, NS, "job.json"), nj_)
from studio import shorts as SH                        # noqa: E402
SH.new(NS + "_1", "commentary", "fox cub")
txt = out_of(SR.main, ["apply-style", NS + "_1"])
sj = jr(PROJ, NS + "_1", "shorts.json")
ok(sj["caption"] == "bounce" and sj["layout"] == "full" and sj["loop"] is False and sj["cut_fx"] == "whoosh" and sj["target_s"] == 26
   and sj["_style"]["id"] == SID and "Nature rescue" in sj["target_from"], "apply-style writes the look (falsy keys too) + the target into shorts.json")
ok(sj["target_from"].count("your saved style") == 1, "the length source names the style once (never 'your saved style ...: your saved style ...')")
ok(f"about {WT[0]} words at {WT[2]} w/s" in SH.target_line(NS + "_1") and f"about {WT[0]} words" in open(os.path.join(PROJ, NS + "_1", "script.txt"), encoding="utf-8").read(),
   "`new` / script.txt give the SAME word target as the block (not the format's default pace)")
ok(os.path.isfile(os.path.join(PROJ, NS + "_1", "style.json")) and SV._read(SID)["shortstyle"]["uses"] == 1, "style.json beside the short; uses counted")
# studio.shorts auto keeps the style's length (never the topic's find length) and applies the recipe
SH.find = lambda *a, **k: [{"url": "https://www.youtube.com/watch?v=aaaaaaaaaaa", "score": 5, "title": "fox cub rescued raw footage", "duration": 30,
                            "view_count": 2_000_000, "channel": "Raw Wild", "duration_string": "0:30"}]
SH.niche_length = lambda rows, fmt="fact", query="": {"seconds": 55, "n": 3, "min": 50, "max": 60, "skipped": 0, "samples": []}
SH.source = lambda sub, specs, *a, **k: w(os.path.join(PROJ, sub, "sources.json"), {"c1": {"url": specs[0][3:], "file": "src/c1.mp4"}})
SH.source_post = lambda *a, **k: None
SH.describe = lambda sub, *a, **k: []
w(os.path.join(PROJ, NS, "find.json"), {"query": "a fox cub stuck in a garden fence", "window": "month", "rows": SH.find("")})
txt = out_of(SH.auto, NS)
sj = jr(PROJ, NS + "_1", "shorts.json")
ok(sj["target_s"] == 26 and sj["caption"] == "bounce" and sj["_style"]["id"] == SID, f"studio.shorts auto applies the style + keeps ITS length (not the topic's 55 s)")

print("add / done: a ticked 'Save this format' never lapses")
LSUB = LS + "_1"
w(os.path.join(PROJ, LSUB, "format.json"), {"v": 1, "voiced": True, "duration": 20.0, "words": 60, "wps": 3.0, "vo_s": 19.5, "cuts": 4, "shot_s": 4.0,
                                            "beats": [{"tag": "HOOK", "a": 0, "b": 2.5, "words": 8}, {"tag": "TURN", "a": 2.6, "b": 11, "words": 26},
                                                      {"tag": "PAYOFF", "a": 11.1, "b": 19.5, "words": 26}], "ref_url": None})
w(os.path.join(PROJ, LSUB, "shorts.json"), {"format": "commentary", "caption": "box", "shots": [{"at": 0, "src": "src/c1.mp4"}], "devices": []})
w(os.path.join(PROJ, LSUB, "words.json"), {"words": words("Placeholder narration of our own short about the test topic, with ten words or more.")})
clip(os.path.join(PROJ, LSUB, "out", "short_sd.mp4"), 3, "0x445566")
out_of(SR.main, ["start", LS])
txt = out_of(SR.main, ["add", LS, f"{LSUB}/out/short_sd.mp4"])
ok("SAVE THIS FORMAT: the member ticked" in txt and "BEFORE `done`" in txt and f"save-style {LS}" in txt,
   "`add` on a competitor request with the box ticked prints the SAVE THIS FORMAT reminder again")
txt = out_of(SR.main, ["done", LS])
oL = jr(PROJ, LS, "job.json")["options"]
ok("`done` saved it now" in txt and oL.get("saved_style") == "roman_history_facts_format" and SV._read("roman_history_facts_format")
   and "Roman History Facts format" in [x["name"] for x in c.get("/api/shorts/styles").get_json()["styles"]],
   "`done` without save-style saves the ticked format by itself (and says to add the notes)")
ok(LS not in [x["slug"] for x in SV.learning()], "its 'being learned' card turns into the saved style")
out_of(SR.main, ["start", MS])
txt = out_of(SR.main, ["done", MS])
ln_ = [x for x in SV.learning() if x["slug"] == MS]
ok("SAVE THIS FORMAT FAILED" in txt and f"save-style {MS}" in txt and ln_ and ln_[0]["status"] == "not_saved",
   "a save that cannot work (no short) is printed loudly and stays on the page as 'not saved yet'")
ok(jobs.view(jr(PROJ, MS, "job.json")).get("format_not_saved") is True, "My videos: the finished request says 'Format not saved yet - ask Claude: save-style'")
out_of(SR.main, ["start", US])
txt = out_of(SR.main, ["done", US])
ok("SAVE THIS FORMAT" not in txt and not jr(PROJ, US, "job.json")["options"].get("saved_style"), "unticked: `done` saves nothing")
shutil.rmtree(os.path.join(U.DIR, "roman_history_facts_format"))

print("save-style --update from a short made FROM the style")
w(os.path.join(PROJ, NS + "_1", "words.json"), {"words": words("Placeholder narration of the second short in this style, fifteen words long for the test.")})
clip(os.path.join(PROJ, NS + "_1", "out", "short_sd.mp4"), 4, "0x775533")
ok("--update" in out_of(SR.main, ["save-style", NS]), "save-style on a from-style request refuses (and names --update)")
txt = out_of(SR.main, ["save-style", NS, "--update", SID, "--no-media"])
r3 = jr(D, "shortstyle.json")
ok([b["tag"] for b in r3["structure"]["beats"]] == ["HOOK", "TURN", "PAYOFF", "QUESTION"] and r3["pace"]["wps_theirs"] == 5.1
   and r3["pace"]["words_theirs"] == 91 and r3["rhythm"]["shot_s_theirs"] == 12.8 and r3["structure"]["vo_end_pct"] == 0.7,
   f"the beat map, their pace and rhythm are KEPT ({txt.strip().splitlines()[-2][:60] if txt.strip() else ''})")
ok(r3["source"]["ref_url"] == REF and r3["source"]["request"] == SLUG and r3["source"]["refreshed_from"]["request"] == NS and r3["sound"]["map"] == "sound_map.json"
   and r3["length"]["seconds"] == 26 and not str(r3["length"]["source"]).startswith("your saved style"),
   "the source, the sound map and the measured length stay; the refresh is noted")
ok(r3["notes"].startswith("Hook = the animal") and r3["pace"]["words_ours"] == 15 and SV._read(SID)["shortstyle"]["from_slug"] == SLUG,
   "Claude's notes kept; OUR pace comes from the new short; the style still comes from its competitor request")
ok(not jr(PROJ, NS, "job.json")["options"].get("saved_style"), "the from-style request is not relabelled 'saved as'")
bl = out_of(SR.main, ["style", SID])
ok("structure (share of the runtime" in bl and bl.count("your saved style") <= 1, "the SAVED STYLE block still has the beat map, the length said once")

print("rename / delete")
res = c.post(f"/api/shorts/styles/{SID}/rename", json={"name": "Fox \\d rescue"}, headers=H)
md = open(os.path.join(D, "STYLE.md"), encoding="utf-8").read()
ok(res.status_code == 200 and md.splitlines()[0] == "# My short style: Fox \\d rescue" and "Hook = the animal" in md,
   "a backslash in the new name: no 500, STYLE.md renamed and Claude's notes kept")
res = c.post(f"/api/shorts/styles/{SID}/rename", json={"name": "Fox \\g<0> x"}, headers=H)
ok(res.status_code == 200 and open(os.path.join(D, "STYLE.md"), encoding="utf-8").read().splitlines()[0] == "# My short style: Fox \\g<0> x",
   "a regex group reference in the name stays literal")
res = c.post(f"/api/shorts/styles/{SID}/rename", json={"name": "  Animal   rescue  "}, headers=H)
ok(res.status_code == 200 and SV._read(SID)["name"] == "Animal rescue" and "# My short style: Animal rescue" in open(os.path.join(D, "STYLE.md"), encoding="utf-8").read(),
   "POST rename (spaces tidied; request.json, shortstyle.json, STYLE.md)")
ok(c.post(f"/api/shorts/styles/{SID}/rename", json={"name": ""}, headers=H).status_code == 400, "an empty name is refused")
ok(c.post("/api/shorts/styles/../rename", json={"name": "x"}, headers=H).status_code in (400, 404, 405), "a bad id is refused")
vo = jobs.view(jr(PROJ, SLUG, "job.json"))["options"]
vn = jobs.view(jr(PROJ, NS, "job.json"))["options"]
ok(vo["saved_style_name"] == "Animal rescue" and vn["style_name"] == "My style · Animal rescue" and not vo.get("saved_style_gone"),
   "My videos shows the CURRENT name (the source request's note, the requests made from it)")
os.makedirs(os.path.join(U.DIR, "longform_x")); w(os.path.join(U.DIR, "longform_x", "request.json"), {"id": "longform_x", "name": "LF", "status": "ready"})
ok(c.delete("/api/shorts/styles/longform_x", headers=H).status_code == 404 and os.path.isdir(os.path.join(U.DIR, "longform_x")),
   "DELETE never removes another kind of style")
ok(c.delete(f"/api/shorts/styles/{SID}", headers={"Origin": "https://evil.example"}).status_code == 403 and os.path.isdir(D),
   "DELETE from another web site is refused")
AP._save_state(dict(AP.state(), kind="shorts", short_format="style:" + SID, channel={"link": "https://youtube.com/@x", "cid": "UCx"}))
u = c.get(f"/api/shorts/styles/{SID}/users").get_json()
ok(NS in [x["slug"] for x in u["requests"]] and u["autopilot"] is True, "GET .../users names the shorts still being made in it and the Autopilot that uses it")
os.remove(os.path.join(PROJ, NS2, "style.json"))       # NS2 = a request sent before requests kept a copy
res = c.delete(f"/api/shorts/styles/{SID}", headers=H)
ok(res.status_code == 200 and not os.path.exists(D) and [x for x in c.get("/api/shorts/styles").get_json()["styles"] if not x.get("pack")] == [] and NS in [x["slug"] for x in res.get_json()["users"]["requests"]],
   "DELETE removes user_styles/<id>/ (and says who used it)")
AP._save_state({k: v for k, v in AP.state().items() if k not in ("kind", "short_format", "channel")})
txt = out_of(SR.main, ["show", NS])
ok("SAVED SHORT STYLE \"Animal rescue\"" in txt and "kept its own copy" in txt and "not on this PC any more" not in txt and "HOOK" in txt,
   "a short still being made in the deleted style: show replays the copy kept with the request")
ok("EXIT" not in out_of(SR.main, ["length", NS]) and jr(PROJ, NS, "length.json")["seconds"] == 26, "length works from the copy")
txt = out_of(SR.main, ["apply-style", NS + "_1"])
ok("EXIT" not in txt and "the copy kept with the request" in txt and jr(PROJ, NS + "_1", "shorts.json")["caption"] == "bounce", "apply-style works from the copy")
txt = out_of(SR.main, ["show", NS2])
ok("Your saved short style 'Animal rescue' is not on this PC any more" in txt and "never guess" in txt and SID not in txt.split("SAVED SHORT STYLE:")[1][:90],
   "a request with no copy: a clear error block with the style's NAME, not its id")
ok("'Animal rescue' is not on this PC any more" in out_of(SR.main, ["length", NS2]), "length: the same clear error")
ok("not on this PC any more" in out_of(SR.main, ["apply-style", NS2 + "_1"]), "apply-style: the same clear error")
ok(c.post("/api/shorts", data={"format": "competitor", "short_style": SID, "idea": "x", "voice": "auto"}, headers=H).status_code == 400,
   "POST with the deleted style -> 400")
vo = jobs.view(jr(PROJ, SLUG, "job.json"))["options"]
ok(vo.get("saved_style_gone") is True, "My videos: the source request says the style was deleted (no 'Make another short' button)")
ok([s for s in AP.short_styles() if not _SV.is_pack(s["id"].split(":", 1)[-1])] == [], "Autopilot no longer offers it")
AP.voice_ok = lambda v: True
def _no_net(link, cb=None):
    raise SystemExit("would read the channel")
AP._read_channel = _no_net
try:
    AP.setup("https://youtube.com/@x", None, "clone:me", 1, "page", kind="shorts", short_format="style:" + SID)
    ok(False, "setup with a deleted style")
except SystemExit as e:
    ok("not on this PC any more" in str(e), f"Autopilot setup refuses a deleted style in plain words ({str(e)[:60]})")

print("a stickman-engine style on a Stickman Studio request (Autopilot)")
sd = os.path.join(U.DIR, "stick_look")
w(os.path.join(sd, "request.json"), {"id": "stick_look", "name": "Stick look", "status": "ready", "format": "shortstyle", "shortstyle": {"engine": "stickman"}})
w(os.path.join(sd, "shortstyle.json"), {"v": 1, "id": "stick_look", "name": "Stick look", "engine": "stickman", "voiced": True,
                                        "length": {"seconds": 30, "source": "measured"}, "scene": {"theme": "classic", "captions": {"style": "big"}},
                                        "structure": {"beats": [{"tag": "HOOK", "a": 0, "b": 0.2, "words": 10}], "ending": "payoff"}})
STK = "stk-selftest-0002"
w(os.path.join(PROJ, STK, "job.json"), {"id": "00000002", "slug": STK, "title": "stickman test", "created": 1700000002.0, "kind": "stickman",
                                        "status": "waiting", "stage": "request", "options": {"aspect": "9:16", "look": "classic", "voice": "auto",
                                                                                               "short_style": "stick_look", "short_style_name": "Stick look"},
                                        "files": [], "stages": {"request": {"label": "Request", "status": "done"}, "render": {"label": "Render", "status": "pending"}}})
txt = out_of(SR.main, ["apply-style", STK])
ok("EXIT" not in txt and jr(PROJ, STK, "style_scene.json")["theme"] == "classic", "apply-style <slug> on a Stickman Studio request works (its own project)")
from app import stickman_req as KQ                     # noqa: E402
txt = out_of(KQ.main, ["show", STK])
ok("SAVED SHORT STYLE \"Stick look\"" in txt and f"apply-style {STK} " in txt and f"apply-style {STK}_1" not in txt and f"stickman_req done {STK}" in txt,
   "app.stickman_req show prints the SAVED STYLE block with the request's own project path")

print("old requests unchanged")
OLD = "old-competitor-1a2b"
w(os.path.join(PROJ, OLD, "job.json"), {"id": "1a2b0000", "slug": OLD, "title": "old", "created": 1.0, "kind": "shorts", "status": "waiting",
                                        "stage": "request", "options": {"format": "competitor", "idea": "x", "ref_link": "https://youtu.be/abcdefghijk",
                                                                        "seconds": 30, "voice": "auto"}, "files": [], "stages": STAGES})
txt = out_of(SR.main, ["show", OLD])
ok("older request (before saved short styles)" in txt and "SAVED SHORT STYLE" not in txt, "an old competitor request: the old flow + an optional save hint")
out_of(SR.main, ["length", OLD])
ok(jr(PROJ, OLD, "length.json")["seconds"] == 30, "its length works as before (the member's number)")
txt = out_of(SR.main, ["done", OLD])
ok("SAVE THIS FORMAT" not in txt, "`done` on an old competitor request (no save option) saves nothing")
if FAILED:
    raise SystemExit(f"{len(FAILED)} FAILED of {N[0]} checks:\n  " + "\n  ".join(FAILED))
print(f"ALL OK ({N[0]} checks)")
shutil.rmtree(TMP, ignore_errors=True)
