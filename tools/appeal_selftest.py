# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL. Proprietary software; see LICENSE.
"""Appeal Maker (studio/appeal.py + .claude/skills/appeal-maker/SKILL.md, 2026-11-30 - the owner: "a workflow where the Reaper
shows the timeline and explains why it is monetizable and how much work the edits are"). The Appeal Maker is HONEST by design, and
this is what is checked: an answer the files contradict is caught and blocks everything after it (check / outline / build exit 1), a
supported one passes - and nothing is called supported that the files do not show -, a value that cannot be read is "not
available", the member's free words never become a SAY line, the result never depends on which videos were named last, the outline
stays under 5 minutes with the channel's address in the first 30 seconds, build refuses 4:55 or longer, a stock voice, another
person's cloned voice, a clone whose record does not say it is the member's and any file of the tool's own folders - and this module
writes nothing inside projects/, user_voices/ or user_styles/.

Its own folders only: a temp root (projects/, user_voices/, user_styles/, appeals/) with tiny clips made by ffmpeg - never this PC's
projects, voices, licence or network. The cloned-voice build runs with a stand-in for the voice engine (a tone): the real voice
command (studio.voices say) keeps its own use counter in user_voices/, as for every voice-over - that is not checked here.

  .venv\\Scripts\\python.exe tools\\appeal_selftest.py     -> "ALL OK (N checks)" or every failed check
"""
import contextlib, hashlib, io, json, os, re, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)


from studio import appeal as A                               # noqa: E402

SRC_PY = open(os.path.join(ROOT, "studio", "appeal.py"), encoding="utf-8").read().replace("\r\n", "\n")
SKILL_P = os.path.join(ROOT, ".claude", "skills", "appeal-maker", "SKILL.md")
SKILL = open(SKILL_P, encoding="utf-8").read().replace("\r\n", "\n") if os.path.isfile(SKILL_P) else ""
FF = A._ff("ffmpeg")
TMP = tempfile.mkdtemp(prefix="appeal_selftest_")
T0 = time.time() - 7200                                      # every fake request was made two hours ago
AP = lambda aid, *f: os.path.join(TMP, "appeals", aid, *f)   # noqa: E731


def ff(*args):
    r = subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error", *args], capture_output=True, text=True, errors="replace")
    if r.returncode:
        raise SystemExit("ffmpeg could not make a test clip: " + (r.stderr or "")[-300:])


def clip(path, secs, audio=True, size="320x180", rate=10, src="testsrc2"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    a = ["-f", "lavfi", "-i", f"{src}{':' if '=' in src else '='}s={size}:r={rate}"] + (["-f", "lavfi", "-i", "sine=f=440:r=48000"] if audio else [])
    a += ["-t", str(secs), "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p"] + (["-c:a", "aac", "-b:a", "64k"] if audio else ["-an"])
    ff(*a, path)
    return path


def tone(path, secs, mark=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    ff("-f", "lavfi", "-i", "sine=f=220:r=44100", "-t", str(secs), *(["-metadata", f"comment={mark}", "-metadata", f"title={mark}"] if mark else []), path)
    return path


def wj(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(obj, open(path, "w", encoding="utf-8"), ensure_ascii=False)


def rj(path):
    return json.load(open(path, encoding="utf-8"))


def run(*argv):
    """one console command, in this process -> (exit code, what it printed)"""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        code = A.main([str(x) for x in argv])
    return code, buf.getvalue()


def appeal(*args):
    """a new appeal -> its id"""
    return re.search(r"APPEAL (\d{8}-[0-9a-f]{4})", run("new", *args)[1]).group(1)


def project(slug, voice="", mark=None, style="discovery", style_name="Discovery", runner="claude", script=True, engine=None, **opts):
    """a fake finished video: job / plan / sources / words / script / voice file / the video / one source clip / the log"""
    pd = os.path.join(TMP, "projects", slug)
    wj(os.path.join(pd, "job.json"), {
        "id": slug[:8], "slug": slug, "title": f"Title of {slug}", "created": T0, "status": "done", "stage": "join",
        "options": {"style": style, "style_name": style_name, "voice": voice, "runner": runner, **opts},
        "audio": "voice.mp3", "audio_seconds": 6.0, "video": f"{slug}/out/{slug}.mp4", **({"voice_engine": engine} if engine else {})})
    wj(os.path.join(pd, "plan.json"), {"style": style, "shots": [
        {"id": 1, "start": 0.0, "kind": "video", "overlays": []},
        {"id": 2, "start": 2.5, "kind": "image", "overlays": [{"type": "lower_third"}], "template": {"type": "value_plate"}},
        {"id": 3, "start": 4.5, "kind": "video", "overlays": []}]})
    wj(os.path.join(pd, "sources.json"), {
        "1": {"platform": "youtube", "title": "A source video", "channel": "Chan A", "url": "https://www.youtube.com/watch?v=aaaaaaaaaaa",
              "file": "media/shot_1.mp4", "from": 10.0, "to": 13.0, "kind": "video", "license": None},
        "2": {"platform": "wikimedia", "title": "File:X.jpg", "url": "https://commons.wikimedia.org/wiki/File:X.jpg",
              "file": "media/shot_2.jpg", "from": 0, "to": 0, "kind": "image", "license": "CC BY-SA 4.0"},
        "3": {"platform": "youtube", "title": "Another source", "channel": "Chan B", "url": "https://www.youtube.com/watch?v=bbbbbbbbbbb",
              "file": "media/shot_3.mp4", "from": 5.0, "to": 8.0, "kind": "video", "license": None}})
    wj(os.path.join(pd, "words.json"), {"audio": "voice.mp3", "duration": 6.0, "language": "en",
                                         "words": [{"w": f"w{i}", "s": i * 0.4, "e": i * 0.4 + 0.3} for i in range(15)]})
    if script:
        open(os.path.join(pd, "script.txt"), "w", encoding="utf-8").write(" ".join(f"word{i}" for i in range(20)) + "\n")
    open(os.path.join(pd, "job.log"), "w", encoding="utf-8").write(
        "10:00:00  start\n10:05:00  plan\n10:09:00  footage\n12:00:00  later\n12:03:00  All done.\n")
    tone(os.path.join(pd, "voice.mp3"), 1, mark)
    clip(os.path.join(pd, "out", f"{slug}.mp4"), 6)
    clip(os.path.join(pd, "media", "shot_1.mp4"), 3, audio=False)
    return pd


def voice(vid, name, kind=None, at="2026-11-01T10:00:00Z", **consent):
    wj(os.path.join(TMP, "user_voices", vid, "meta.json"), {
        "id": vid, "name": name, "language": "en", "created": at,
        "consent": {"text": {"own": "This is my own voice"}.get(kind, "This is my voice, or I have the speaker's permission"),
                    **({"kind": kind} if kind else {}), "ticked": True, "by": {"name": "Test Member", "licence": "t"}, "at": at, **consent}})


def snapshot():
    """every file the tool may only READ: its size, time and content"""
    out = {}
    for top in ("projects", "user_voices", "user_styles"):
        for dp, _dn, fn in os.walk(os.path.join(TMP, top)):
            for f in fn:
                p = os.path.join(dp, f)
                st = os.stat(p)
                out[os.path.relpath(p, TMP)] = (st.st_size, st.st_mtime_ns, hashlib.sha1(open(p, "rb").read()).hexdigest())
    return out


try:
    A.set_root(TMP)
    # ---------------------------------------------------------------- the module itself
    print("1. the module: licensed, offline, one writer")
    wn = open(os.path.join(ROOT, "studio", "whatsnew.py"), encoding="utf-8").read().replace("\r\n", "\n").split("\n")
    lic = [ln for ln in wn if ln.startswith(("import os as _yo", "from yta_license import", "# (the licence gate"))]
    mine = SRC_PY.split("\n")
    doc_end = next(i for i, ln in enumerate(mine) if i > 1 and ln.rstrip().endswith('"""'))
    ok(mine[0] == wn[0] and mine[1].startswith('"""'), "studio/appeal.py starts with the tool's licence notice, then its docstring")
    ok(mine[doc_end + 1:doc_end + 4] == lic and len(lic) == 3, "the licence lines every module has come right after the docstring")
    ok(not re.search(r"\b(urllib|requests|socket|httpx|http\.client|webbrowser|ftplib|smtplib|aiohttp)\b", SRC_PY),
       "no network module is imported or named: the facts about YouTube are in the file")
    ok(not re.search(r"factum|enricpedro", (SRC_PY + SKILL).lower()), "the third-party appeal repository is neither named nor linked")
    ok(not re.search(r"\bopen\([^)\n]*,\s*[\"'][wax]", SRC_PY) and SRC_PY.count("JIO.write_text(") == 1,
       "one writer for every text file (_wt: inside appeals/, through a temp file) - no other file is opened for writing")
    ok(A.LIMIT == 295.0 and A.LIMIT < A.YT_LIMIT == 300.0 and A.CARD_S >= 5 and A.URL_BY == 30.0 and A._mmss(294.6) == "4:54",
       "the limits: build stops at 4:55, YouTube's 5 minutes, a card of 5 s or more, the address inside 30 s; 4:54.6 is never shown as 4:55")
    try:
        A._wt(os.path.join(TMP, "projects", "x.txt"), "no")
        wrote = True
    except A.AppealError:
        wrote = False
    ok(not wrote and not os.path.exists(os.path.join(TMP, "projects", "x.txt")), "the writer refuses a path outside appeals/")

    # ---------------------------------------------------------------- the fake studio
    voice("myvoice", "Mine", "own")
    voice("other", "Jane", "permission", speaker="Jane Roe")
    voice("legacy", "Old")
    voice("late", "Late", "own", at="2031-01-01T00:00:00Z")          # saved AFTER every voice-over here was made
    voice("sam", "Sam's voice", "own")
    wj(os.path.join(TMP, "user_styles", "my_style", "request.json"), {"id": "my_style", "name": "My Style", "status": "ready",
                                                                       "url": "https://youtu.be/xxxxxxxxxxx"})
    open(os.path.join(TMP, "user_styles", "my_style", "theme.py"), "w").write("STYLE = {}\n")
    wj(os.path.join(TMP, "user_styles", "shared_look", "request.json"), {"id": "shared_look", "name": "Shared Look", "status": "ready",
                                                                          "shared": True})
    project("stock_shared", voice="en-US-GuyNeural", mark="AI voice: en-US-GuyNeural (edge-tts)")
    own = project("own_own", voice="clone:myvoice", mark="AI voice: Mine", style="my_style", style_name="My Style",
                  rules="Only real footage of the boat named in each line. No stock filler.")
    wj(os.path.join(own, "effort.json"), {"v": 1, "effort": "full", "events": [
        {"step": "review", "do": "split", "at": T0 + 100, "agents": 2, "shots": 3}, {"step": "review", "do": "merge", "at": T0 + 300, "misses": 1},
        {"step": "redo", "do": "start", "at": T0 + 310, "shots": 1}, {"step": "redo", "do": "done", "at": T0 + 500, "new": 1, "kept": 0}]})
    sj = rj(os.path.join(own, "sources.json"))
    sj["3"]["redo_at"] = T0 + 480
    sj["1"]["pick"] = {"film": "f1", "from": 10.0}
    sj["2"] = {"platform": "none", "title": "", "url": "", "file": None, "from": 0, "to": 0, "kind": "image", "redo_at": T0 + 490}   # a redo that found nothing
    wj(os.path.join(own, "sources.json"), sj)
    wj(os.path.join(own, "review", "redone.json"), {"ids": [3], "at": T0 + 500})
    for f in ("rv_0.jpg", "lines_1.jpg"):
        open(os.path.join(own, f), "wb").write(b"jpg")
    wj(os.path.join(own, "sound", "cues.json"), {"v": 2, "cues": [{"t": 1, "file": "a.wav"}, {"t": 2, "file": "b.wav"}], "music": {"file": "m.mp3"}})
    prem = os.path.join(own, "out", "premiere", "own_own_own_own_premiere")
    wj(os.path.join(prem, "manifest.json"), {"built": "2026-11-29 10:00:00", "tracks": {
        "video": [{"name": "V1", "clips": 3}, {"name": "V2", "clips": 1}], "audio": [{"name": "A1 voice", "clips": 1}, {"name": "A2 music", "clips": 1}]}})
    open(os.path.join(prem, "timeline.xml"), "w").write("<xmeml/>")
    clip(os.path.join(prem, "media", "shot_1.mp4"), 2, audio=False)                      # the export's own copy of a source clip
    clip(os.path.join(own, "hf", "media", "s1.mp4"), 2, audio=False)                     # the renderer's copy of a source clip
    wj(os.path.join(own, "out", "capcut", "My Project", "kit.json"), {"state": "done", "name": "My Project", "built": "2026-11-29 11:00:00",
                                                                       "draft_folder": os.path.join(TMP, "no_such_capcut_folder"),
                                                                       "tracks": {"video": [{"name": "V1", "clips": 3}], "audio": []}})
    project("rec_own", voice="", mark=None, style="my_style", style_name="My Style", script=False)
    project("perm_clone", voice="clone:other", mark="AI voice: Jane")
    project("autop", voice="Chatterbox Turbo (cpu) - my voice 'Mine'", mark="AI voice: Mine", runner="autopilot", autopilot="run1",
            script_id="1130-some-script", auto_approve=True)
    wj(os.path.join(TMP, "projects", "bare", "plan.json"), {"note": "a folder with almost nothing"})
    project("leftover", voice="en-US-GuyNeural", mark=None, script=False)       # an AUDIO request: the form's voice picker stayed on a name
    project("unmarked", voice="en-US-GuyNeural", mark=None, script=True)        # a script request, a voice named, no mark anywhere
    project("old_default", voice="", mark=None, script=True)                    # a script + an unmarked voice file (an old default voice)
    project("by_engine", voice="", mark=None, engine="edge-tts en-GB-RyanNeural -4%")   # no mark on the file, the job recorded the engine
    project("swapped", voice="clone:myvoice", mark="AI voice: en-US-AriaNeural (edge-tts)")   # the request says a clone, the file says stock
    project("renamed", voice="clone:mine-0ld1d", mark="AI voice: Mine")         # the request's voice id is gone; another voice has its name
    project("too_early", voice="Chatterbox Turbo (cpu) - my voice 'Late'", mark="AI voice: Late")   # that voice was saved after this file
    project("apostrophe", voice="Chatterbox Turbo (cpu) - my voice 'Sam's voice'", mark="AI voice: Sam's voice")
    project("vb_profile", voice="clone:myvoice", mark="AI voice: Adam (Voicebox)")      # a Voicebox profile, whatever the request names
    project("shared_a", voice="clone:myvoice", mark="AI voice: Mine", style="shared_look", style_name="Shared Look")
    pod = project("pod_link", voice="", mark=None, script=False, source_link="https://www.youtube.com/watch?v=ccccccccccc")
    j = rj(os.path.join(pod, "job.json"))
    j.update(kind="podcast", audio="podcast.mp4")
    wj(os.path.join(pod, "job.json"), j)
    clip(os.path.join(pod, "podcast.mp4"), 2)
    odd = project("odd_shapes", voice="clone:oddvoice", mark="AI voice: Odd")                 # files of a shape no version of the tool wrote
    wj(os.path.join(odd, "job.json"), {"slug": "odd_shapes", "title": ["a", "list"], "created": "yesterday", "status": 7, "options": "none",
                                        "audio": ["voice.mp3"], "video": 12})
    wj(os.path.join(odd, "plan.json"), {"shots": [{"id": [1], "start": "0", "template": "x", "overlays": "y"}, 5, None,
                                                  {"id": 2, "start": 1.0, "kind": ["v"], "overlays": [3, {"type": 4}]}], "style": {"a": 1}})
    wj(os.path.join(odd, "sources.json"), {"1": "text", "2": {"platform": ["youtube"], "url": ["u"], "channel": {"c": 1}, "file": 9,
                                                              "from": "a", "to": None, "license": 3}})
    wj(os.path.join(odd, "words.json"), {"words": "many", "engine": 5})
    wj(os.path.join(odd, "effort.json"), {"events": [1, "x", {"step": ["redo"], "do": None}]})
    wj(os.path.join(odd, "sound", "cues.json"), {"cues": "lots", "music": 0})
    wj(os.path.join(odd, "out", "premiere", "x_premiere", "manifest.json"), {"tracks": {"video": 5, "audio": [{"clips": "many"}]}, "built": 3})
    open(os.path.join(odd, "out", "premiere", "x_premiere", "timeline.xml"), "w").write("<x/>")
    wj(os.path.join(odd, "out", "capcut", "k", "kit.json"), {"state": "done", "tracks": "none", "name": 4, "draft_folder": 9})
    wj(os.path.join(TMP, "user_voices", "oddvoice", "meta.json"), {"id": "oddvoice", "name": "Odd", "consent": "yes", "engines": "none"})
    SNAP = snapshot()

    # ---------------------------------------------------------------- new + answer
    print("2. new: the questions; answer: their words, verbatim, with the time")
    code, out = run("new", "--policy", "reused", "--channel", "youtube.com/@TestChannel")
    X = re.search(r"APPEAL (\d{8}-[0-9a-f]{4})", out).group(1)
    ok(code == 0 and os.path.isfile(AP(X, "appeal.json")), f"new makes an appeal in appeals/<id>/ ({X})")
    ok(all(re.search(rf"^\d+\. {k} - ASK: ", out, re.M) for k in A.KEYS) and len(A.KEYS) >= 11,
       f"it prints every question to ask ({len(A.KEYS)}: {', '.join(A.KEYS)})")
    ok(all(k in A.KEYS for k in ("policy", "deadline", "channel", "topics", "script", "voice", "own_input", "videos", "style", "time",
                                 "changes")), "the owner's eleven questions are all there")
    ok("ONE BY ONE" in out and "never pick one for them" in out and A.NOBODY in out, "it says how to ask: one by one, never an answer picked for them, no promise")
    ok(A.load(X)["channel"] == "https://www.youtube.com/@TestChannel" and A.load(X)["policy"] == "reused", "the channel's address and the policy are saved")
    words = "J'enregistre ma propre voix pour chaque vid\u00e9o - toujours."
    c1, o1 = run("answer", X, "voice", words)
    ok(c1 == 1 and "--means" in o1 and "own-recording" in o1 and "voice" not in A.load(X)["answers"],
       "an answer the check must read is not saved without what it means (the list is printed)")
    c2, o2 = run("answer", X, "voice", words, "--means", "my-own")
    ok(c2 == 1 and "unknown" in o2, "a code that is not on the question's list is refused")
    c3, o3 = run("answer", X, "voice", words, "--means", "own-recording")
    rec = A.load(X)["answers"]["voice"]
    ok(c3 == 0 and rec["text"] == words and re.fullmatch(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d", rec["at"]) and rec["means"] == ["own-recording"],
       "their words are saved exactly as said (accents too), with the time and the reading")
    ok("NEXT QUESTION" in o3, "each saved answer prints the next question to ask")
    ok(run("answer", X, "favourite_colour", "blue")[0] == 1, "a key that is no question is refused")
    ok(run("answer", X, "channel", "https://www.youtube.com/watch?v=dQw4w9WgXcQ")[0] == 1
       and run("answer", X, "channel", "see https://www.notyoutube.com/@fake")[0] == 1
       and run("answer", X, "channel", "https://studio.youtube.com/channel/UCabcdefghijklmnopqrstuv")[0] == 1
       and A.load(X)["channel"] == "https://www.youtube.com/@TestChannel",
       "a video link, another site and a Studio link are no channel address")
    ok(run("answer", X, "own_input", "nothing really", "--means", "none,research")[0] == 1, "'none' cannot be saved together with another code")
    ok(run("answer", X, "deadline", "the 14th", "--date", "14/12/2026")[0] == 1 and run("answer", X, "deadline", "December 14", "--date", "2026-12-14")[0] == 0,
       "the deadline keeps their words; a date is only taken as YYYY-MM-DD")
    run("answer", X, "style", "It is my own unique style", "--means", "own")
    run("answer", X, "script", "I write every script myself", "--means", "self")
    run("answer", X, "policy", "Reused content", "--means", "reused")

    # ---------------------------------------------------------------- facts
    print("3. facts: read from the projects, read only; what cannot be read is 'not available'")
    code, out = run("facts", X, "stock_shared")
    p = rj(AP(X, "facts.json"))["projects"][0]
    ok(code == 0 and os.path.isfile(AP(X, "facts.md")) and "READ ONLY" in out, "facts.json + the plain summary are written in appeals/<id>/")
    ok(p["voice"]["kind"] == "stock" and "en-US-GuyNeural" in p["voice"]["say"], f"a stock voice is read as a stock voice ({p['voice']['say']})")
    ok(p["style"]["own"] is False and p["style"]["origin"] == "catalog", f"a catalog style is read as shared ({p['style']['say']})")
    ok(p["script"]["words"] == 20 and p["script"]["origin"] == "file" and p["edit"]["shots"] == 3 and p["edit"]["graphics"] == 2,
       "the script's length, the shots and the graphics are counted from the files")
    fo = p["edit"]["footage"]
    ok(fo["groups"]["video_sites"] == 2 and fo["groups"]["free_libraries"] == 1 and fo["video_site_channels"] == 2 and fo["free_licence"] == 1
       and fo["avg_clip_seconds"] == 3.0, "footage by kind of source: 2 clips from video sites (2 channels, 3 s each), 1 free-licence picture")
    ok(p["time"]["calendar_hours"] == 2.0 and p["time"]["editor_log_hours"] == 0.2 and p["video"]["seconds"] == 6.0,
       "the hours between the request and the video, and the editor's logged activity, come from the files")
    ok(p["exports"] == {"premiere": [], "capcut": []} and [c["shot"] for c in p["compare"]] == [1],
       "no editable project yet; the one shot whose source clip is on this PC can be shown side by side")
    R = {s: A.read_project(s) for s in ("own_own", "rec_own", "perm_clone", "autop", "bare", "shared_a", "pod_link")}
    o_ = R["own_own"]
    ok(o_["voice"]["kind"] == "own_clone" and "This is my own voice" in o_["voice"]["say"], "the member's own cloned voice is read from its consent record")
    ok(o_["style"]["own"] is True and o_["style"]["origin"] == "own_reference", "a style saved under user_styles/ is the member's own (built from a reference: said so)")
    ok(R["shared_a"]["style"]["own"] is False and R["shared_a"]["style"]["origin"] == "shared",
       "a style that was SHARED with the member sits in user_styles/ too - it is not read as their own")
    ok(o_["review"] == {"sheets": 2, "passes": 1, "redo_rounds": "at least 1", "shots_replaced": 1, "hand_picked": 1},
       f"review rounds and replaced shots are read from the ledger and the sources - a redo that found nothing replaced nothing ({o_['review']})")
    ok(len(o_["exports"]["premiere"]) == 1 and o_["exports"]["premiere"][0]["clips"] == 6 and o_["exports"]["capcut"][0]["name"] == "My Project"
       and o_["exports"]["capcut"][0]["in_capcut"] is False, "the Premiere Pro project and the CapCut kit of the video are found")
    ok(o_["sound"] == {"effects": 2, "music": True} and o_["directions"].startswith("Only real footage"), "sound effects and the request's rules are read")
    ok(R["rec_own"]["voice"]["kind"] == "recording" and R["rec_own"]["script"]["origin"] == "audio" and R["rec_own"]["script"]["spoken_words"] == 15,
       "a request that was an audio file (no script, no mark) is a recording; its words are the voice-over's, not a script's")
    ok(R["perm_clone"]["voice"]["kind"] == "permission_clone" and "Jane Roe" in R["perm_clone"]["voice"]["say"],
       "another person's cloned voice is not read as the member's own")
    ok(R["autop"]["made"] == "autopilot" and R["autop"]["script"]["origin"] == "tool_writer" and R["autop"]["voice"]["kind"] == "own_clone",
       "a video Autopilot ran, its script from the tool's writer, its voice found by its name (one voice has it)")
    b_ = R["bare"]
    ok(b_["voice"]["kind"] == A.NA and b_["edit"]["shots"] == A.NA and b_["style"]["own"] == A.NA and b_["time"]["calendar_hours"] == A.NA
       and b_["script"]["origin"] == A.NA and b_["video"]["file"] == A.NA, "what cannot be read is 'not available' - never a guess")
    kinds = {s: A.read_project(s)["voice"]["kind"] for s in ("leftover", "unmarked", "old_default", "by_engine", "swapped", "pod_link")}
    ok(kinds == {"leftover": "recording", "unmarked": A.NA, "old_default": A.NA, "by_engine": "stock", "swapped": "stock", "pod_link": A.NA},
       f"the voice is read from what the FILES say made it, not from the name left in the request's form: an uploaded voice-over is never "
       f"called a stock voice; a script with an unmarked voice file, or a podcast taken from a link, is never called an upload ({kinds})")
    kinds = {s: A.read_project(s)["voice"]["kind"] for s in ("renamed", "too_early", "apostrophe", "vb_profile")}
    ok(kinds == {"renamed": "clone_unrecorded", "too_early": "clone_unrecorded", "apostrophe": "own_clone", "vb_profile": "voicebox"},
       f"a saved voice counts only when the request's id and the files' name agree and its record is older than the voice file: a deleted "
       f"voice id is never matched by name, a record made later is not that voice, a Voicebox profile is no clone ({kinds})")
    ok(run("facts", X, "no_such_video")[0] == 1 and run("facts", X, "../projects/own_own")[0] == 1 and run("facts", X)[0] == 1,
       "an unknown project, a path instead of a name, no project at all: refused")
    Q = appeal("--channel", "@Accumulate")
    run("facts", Q, "own_own")
    run("facts", Q, "rec_own")
    c, o = run("facts", Q, "OWN_OWN", "own_own", "Rec_Own")
    ok(c == 0 and A.load(Q)["projects"] == ["own_own", "rec_own"], "a project read once stays in the facts; one video is never counted twice (the folder's real name)")
    c1_, o1_ = run("forget", Q, "rec_own")
    c2_, o2_ = run("forget", Q, "rec_own", "That is a test render, it was never published on this channel")
    c3_, o3_ = run("check", Q)
    ok(c1_ == 1 and "REFUSED" in o1_ and c2_ == 0 and A.load(Q)["projects"] == ["own_own"] and "LEFT OUT OF THE FACTS" in o3_
       and "never published on this channel" in o3_, "a project leaves the facts only with the member's own words why it is not a video of the channel - and check names it")
    W = appeal("--channel", "@OddShapes")
    code, out = run("facts", W, "odd_shapes")
    od = rj(AP(W, "facts.json"))["projects"][0] if code == 0 else {}
    run("answer", W, "voice", "My own cloned voice", "--means", "own-clone")
    run("answer", W, "style", "My own", "--means", "own")
    c2, o2 = run("check", W)
    c3, _o3 = run("outline", W)
    ok(code == 0 and "Traceback" not in out + o2 and od.get("voice", {}).get("kind") == "clone_unrecorded" and od["style"]["own"] == A.NA
       and od["time"]["calendar_hours"] == A.NA and od["compare"] == [] and c2 == 0 and c3 == 0
       and "[NOT SHOWN BY THE FILES] voice" in o2 and "[NOT SHOWN BY THE FILES] style" in o2,
       "project files of an unknown shape: read as far as they go, the rest 'not available' - no crash, no guess, nothing 'supported'")
    row, why = A._compare_row(own, {"shots": [{"id": 1, "start": 0.0}, {"id": 9, "start": 20.0}]},
                              {"9": {"platform": "youtube", "file": "media/shot_1.mp4"}}, o_["video"], 9)
    ok(row is None and "after the end of the finished video" in why, "a shot that lies after the end of the video on this PC is not offered side by side")
    code, out = run("videos")
    ok(code == 0 and "own_own" in out and "Title of own_own" in out and "bare" not in out.replace("bare ", ""), "videos lists the finished videos made here (the names facts takes)")

    # ---------------------------------------------------------------- check
    print("4. check: SUPPORTED / NOT SHOWN BY THE FILES / CONTRADICTED - a contradicted answer blocks")
    code, out = run("check", X)
    ok(code == 1 and "[CONTRADICTED] voice" in out and "[CONTRADICTED] style" in out, "\"I record my own voice\" on a stock voice and \"my own style\" on a catalog style are caught: exit 1")
    ok("It must NOT be said, written or shown as true" in out and "nothing makes it true for this video: its voice is a stock text-to-speech voice" in out
       and "never by a new reading" in out and "--means tts" not in out,
       "each contradicted answer comes with what is true and what would make it true - never with a code to save instead")
    ok("[NOT SHOWN BY THE FILES] script" in out and "must show it another way" in out, "\"I write it myself\" on a plain script file: allowed, but the video must show it")
    ok("WEAK POINTS UNDER YOUTUBE'S WORDING" in out and "CHANGE FIRST" in out and "ready-made style" in out and "HONEST READING" in out,
       "the weak points are named as they are, each with what to change first")
    ok(A.NOBODY in out, "no promise of the outcome")
    c5, o5 = run("outline", X)
    ok(c5 == 1 and "REFUSED" in o5 and not os.path.exists(AP(X, "appeal_outline.md")), "no outline is written while an answer is contradicted")
    clip(os.path.join(TMP, "rec", "s1.mp4"), 2)
    clip(os.path.join(TMP, "rec", "s2.mp4"), 2, audio=False)
    c6, o6 = run("build", X, "--screen", os.path.join(TMP, "rec", "s1.mp4"))
    ok(c6 == 1 and "REFUSED" in o6 and not os.path.exists(AP(X, "appeal.mp4")), "no video is built while an answer is contradicted")
    c7, o7 = run("answer", X, "voice", words, "--means", "tts")
    ok(c7 == 1 and "cannot mean something else" in o7 and A.load(X)["answers"]["voice"]["means"] == ["own-recording"],
       "the same words are refused under another code: a verdict is not escaped by a new reading")
    run("answer", X, "voice", "It is a text-to-speech voice", "--means", "tts")
    run("answer", X, "style", "A ready-made style of the tool", "--means", "shared")
    code, out = run("check", X)
    hist = A.load(X)["history"]
    ok(code == 0 and "[SUPPORTED] voice" in out and "[SUPPORTED] style" in out and "CONTRADICTED by the files" not in out
       and "The files back this much: the voice is a generated voice that is not yours" in out,
       "once the member says what is true in new words, the check passes (exit 0) and says how much the files back")
    ok("stock text-to-speech voice" in out.split("WEAK POINTS")[1] and "NOT CONFIRMED" in out, "... and the weak points are still said (a stock voice: no rule confirmed, but no person heard)")
    ok(len(hist) == 2 and hist[0]["text"].startswith("J'enregistre") and hist[0]["key"] == "voice", "a replaced answer stays in the appeal's history")
    Y = appeal()
    run("answer", Y, "channel", "My channel is https://www.youtube.com/channel/UCabcdefghijklmnopqrstuv")
    run("answer", Y, "policy", "It said inauthentic content, I think - I closed the message", "--means", "inauthentic")
    run("facts", Y, "own_own")
    run("answer", Y, "voice", "It is my own voice, cloned from my recording, and I record every intro live in a studio", "--means", "own-clone")
    run("answer", Y, "style", "My own style", "--means", "own")
    run("answer", Y, "script", "I write it myself", "--means", "self")
    run("answer", Y, "time", "About ten hours a video", "--hours", "10")
    run("answer", Y, "review", "I look at every shot and ask for changes", "--means", "corrects")
    code, out = run("check", Y)
    ok(code == 0 and "[SUPPORTED] voice" in out and "[SUPPORTED] style" in out and "The files back this much: the voice is a clone of your own voice" in out
       and "Anything more in their words is theirs alone to stand by" in out,
       "a claim the files back passes: own cloned voice, own style (exit 0) - backed as far as the files go, no further")
    ok("[NOT SHOWN BY THE FILES] time" in out and "BEFORE the request" in out and "[NOT SHOWN BY THE FILES] review" in out and "not who asked" in out,
       "hours and reviews are never 'supported' by the PC's own work: the member shows them")
    P1 = appeal("--channel", "@Perm")
    run("facts", P1, "perm_clone")
    run("answer", P1, "voice", "It is my own cloned voice", "--means", "own-clone")
    code, out = run("check", P1)
    ok(code == 1 and "[CONTRADICTED] voice" in out and "another person" in out, "another person's cloned voice claimed as \"my own voice\": contradicted")
    run("answer", P1, "voice", "My brother Tom narrates every video in person", "--means", "other-person")
    code, out = run("check", P1)
    ok(code == 0 and "The files back this much: the voice is the cloned voice of Jane Roe, saved with their written permission" in out,
       "\"another person speaks\": the files back WHOSE cloned voice it is by its record - whatever name their words give")
    P2 = appeal("--channel", "@Auto")
    run("facts", P2, "autop")
    run("answer", P2, "script", "I write it myself", "--means", "self")
    run("answer", P2, "topics", "I choose every topic", "--means", "self")
    run("answer", P2, "voice", "My own cloned voice", "--means", "own-clone")
    code, out = run("check", P2)
    ok(code == 1 and "[CONTRADICTED] script" in out and "[SUPPORTED] voice" in out and "[NOT SHOWN BY THE FILES] topics" in out
       and "Channel Autopilot" in out.split("WEAK POINTS")[1],
       "\"I write it myself\" on a script from the tool's writer: contradicted; an Autopilot-only video is named as a weak point")
    run("answer", P2, "script", "The tool drafts it and I rewrite it", "--means", "ai-draft")
    code, out = run("check", P2)
    ok(code == 0 and "[NOT SHOWN BY THE FILES] script" in out and "they do not show your rewriting" in out,
       "\"it drafts, I rewrite\": the draft is in the files, the rewriting is not - never called supported")
    P3 = appeal("--channel", "@Mixed")
    run("facts", P3, "stock_shared", "perm_clone")
    run("answer", P3, "voice", "I record my own voice myself on almost every video", "--means", "mixed")
    run("answer", P3, "style", "It differs - my own unique look, I designed it from scratch", "--means", "mixed")
    code, out = run("check", P3)
    ok(code == 0 and "[SUPPORTED]" not in out and "[NOT SHOWN BY THE FILES] voice" in out and "[NOT SHOWN BY THE FILES] style" in out
       and "stock_shared: a stock text-to-speech voice" in out and "perm_clone: the cloned voice of Jane Roe" in out,
       "\"it differs from video to video\" never makes their words supported: each video's line says what the files show")
    P4 = appeal("--channel", "@Rec")
    run("facts", P4, "rec_own")
    run("answer", P4, "voice", "I record every voice-over myself", "--means", "own-recording")
    code, out = run("check", P4)
    ok(code == 0 and "[NOT SHOWN BY THE FILES] voice" in out and "they cannot show whose voice it is" in out and "[SUPPORTED] voice" not in out,
       "an uploaded voice-over never makes \"I record my own voice\" supported: no file can show whose voice it is - the appeal has to")
    P5 = appeal("--channel", "@Shared")
    run("facts", P5, "shared_a")
    run("answer", P5, "style", "It is my own style", "--means", "own")
    code, out = run("check", P5)
    ok(code == 1 and "[CONTRADICTED] style" in out and "shared with you" in out and "ready-made style" in out.split("WEAK POINTS")[1],
       "a style that was shared with the member, claimed as their own: contradicted, and named as a weak point")
    D = appeal("--channel", "@Drop")
    run("facts", D, "stock_shared", "rec_own")
    run("answer", D, "voice", "I record my own voice", "--means", "own-recording")
    c1_ = run("check", D)[0]
    run("facts", D, "rec_own")                                # naming only the video that does not contradict
    c2_, o2_ = run("check", D)
    ok(c1_ == 1 and c2_ == 1 and "stock_shared" in o2_ and A.load(D)["projects"] == ["stock_shared", "rec_own"],
       "the result never depends on which videos were named last: a video that contradicts an answer is not dropped by leaving it out")
    Z = appeal("--channel", "@NoProjects")                    # videos not made in this studio
    run("answer", Z, "voice", "A text-to-speech voice", "--means", "tts")
    run("answer", Z, "rhythm", "One a day, same title pattern", "--means", "daily,same-formula")
    run("answer", Z, "own_input", "Nothing, the tool does it", "--means", "none")
    run("answer", Z, "changes", "Nothing yet", "--means", "none")
    code, out = run("check", Z)
    wk = out.split("WEAK POINTS")[1]
    ok(code == 0 and all(w in wk for w in ("Daily uploads, with a voice that is not a person's and nobody on camera", "one formula", "nothing of your own",
                                           "No video of the channel was read yet", "You changed nothing since the decision")) and "HONEST READING" in wk
       and "[SUPPORTED]" not in out and "against their own interest: nothing to prove" in out,
       "what the member says against their own interest is taken as said (never 'supported' without a file) - and the weak points it shows are named")
    run("answer", Z, "own_input", "I am on camera in every video", "--means", "on-camera")
    wk = run("check", Z)[1].split("WEAK POINTS")[1]
    ok("Daily uploads" not in wk and "you said you appear on camera" in wk and "no person is heard" not in wk,
       "a person who is seen is not called 'no person' (no weak point said more strongly than what was told)")
    run("answer", Z, "voice", "My own voice, I record every video", "--means", "own-recording")
    wk = run("check", Z)[1].split("WEAK POINTS")[1]
    ok("Daily uploads" not in wk and "text-to-speech" not in wk, "... and a person who is heard has no voice weak point (none invented)")
    code, out = run("outline", Z)
    mz = open(AP(Z, "appeal_outline.md"), encoding="utf-8").read() if code == 0 else ""
    ok(code == 0 and "[YOUR WORDS: how you edit and with which tools - name every tool you use, AI tools too]" in mz and "I use an AI-assisted editor" not in mz
       and "[YOUR WORDS - you told me: \"Nothing yet\"]" in mz and "https://www.youtube.com/@NoProjects" in mz,
       "with no project read, the tool claims nothing about how they edit: it is theirs to say, every tool named")

    # ---------------------------------------------------------------- outline + written appeal
    print("5. outline: under 5 minutes, the channel's address in the first 30 seconds, only what is true")
    code, out = run("outline", Y)
    op, wp, dp = AP(Y, "appeal_outline.md"), AP(Y, "written_appeal.md"), AP(Y, "narration_draft.txt")
    md, wr, dr = (open(f, encoding="utf-8").read() if os.path.isfile(f) else "" for f in (op, wp, dp))
    bt = [(int(a), int(b) * 60 + int(c), int(d) * 60 + int(e)) for a, b, c, d, e in re.findall(r"^## Beat (\d+) - (\d+):(\d\d) to (\d+):(\d\d) ", md, re.M)]
    ok(code == 0 and md and wr and dr, "appeal_outline.md, written_appeal.md and narration_draft.txt are written")
    ok(len(bt) >= 8 and bt[0][1] == 0 and all(bt[i][2] == bt[i + 1][1] for i in range(len(bt) - 1)) and bt[-1][2] < 300 and bt[-1][2] < A.LIMIT,
       f"the beats follow each other and add up to {bt[-1][2] // 60}:{bt[-1][2] % 60:02d} - under 5 minutes, under build's 4:55")
    url = "https://www.youtube.com/channel/UCabcdefghijklmnopqrstuv"
    first = md.split("## Beat 3")[0]
    ok(bt[1][2] <= 30 and url in first.split("## Beat 1")[1] and f"This is my channel: {url}" in first, "the channel's address is on screen from 0:00 and said before 0:30")
    ok("I use an AI-assisted editor. For my video - Title of own_own - it built the edit (the shots, the graphics, the sound) from the script and the voice-over."
       in md and "Do not act out editing" in md and "leave no tool out" in md, "it says the AI-assisted editor plainly and forbids a staged editing session")
    say_lines = [ln for ln in md.split("\n") if ln.startswith("- SAY")]
    told = ["It is my own voice, cloned", "record every intro live", "My own style", "I write it myself", "About ten hours", "I look at every shot", "I closed the message"]
    ok(say_lines and not any(t in ln for ln in say_lines for t in told), f"no SAY line carries the member's free words: only sentences written from the files ({len(say_lines)} SAY lines)")
    ok("[YOUR WORDS - you told me: \"It is my own voice, cloned from my recording, and I record every intro live in a studio\" - your files back this much of "
       "it: the voice is a clone of your own voice. Anything more in it is yours alone to stand by]" in md
       and "[YOUR WORDS - you told me: \"I write it myself\" - your files do not show it: say it only as it is true, and show it on screen]" in md
       and "[YOUR WORDS: " in md and "the exact words YouTube Studio shows for the decision (you told me: \"It said inauthentic content, I think" in md,
       "what they said stays their own [YOUR WORDS]: backed as far as the files go, marked when the files do not show it, a gap when not asked yet")
    ok("The edit of my video - Title of own_own - has 3 shots and 2 on-screen graphics." in md
       and "The voice on my video - Title of own_own - is my own voice, cloned" in md and "1 shot was replaced" in md
       and "2 sound effects are placed" in md and "carried these rules for the edit: 'Only real footage of the boat" in md
       and "The look of my video - Title of own_own - is a style saved as my own in my editor, built with my editor from reference videos." in md,
       "the facts it lets them say are the ones read from the project")
    ok("This timeline is my editor's export of that edit for Premiere Pro, made on 2026-11-29: 6 clips on 2 video and 2 audio tracks." in md
       and "real project of that video" not in md and "An export is a VIEW of the real edit" in md,
       "the timeline is said as what it is: the editor's export of that edit, with the day it was made")
    ok(not any(re.search(r"\bI (review|reviewed|checked|chose|picked|replaced|wrote|researched)\b", ln) for ln in say_lines),
       "no fact line claims for the member what the files cannot show - who chose, reviewed or wrote")
    ok("Inauthentic content" in md and "This video answers YouTube's decision about inauthentic content." in md
       and "Premiere Pro project projects/own_own/out/premiere/own_own_own_own_premiere" in md and "--compare own_own:<shot>" in md,
       "it names the policy they answer, the real export and the real source clip to compare")
    ok("Never in this video" in md and "Staged evidence" in md and "left out to look better" in md and "NOT CONFIRMED" in md,
       "the outline ends with what never goes in the video; its advice on who appears is said as advice, not as YouTube's rule")
    ok("NOT CONFIRMED" in wr and "Never paste it into the appeal video's description" in wr and url in wr and "[YOUR WORDS" in wr,
       "the written version: the same material, the form's limits said as not confirmed, never in the description")
    lines_ = [ln for ln in dr.split("\n") if ln.strip()]
    ok(f"This is my channel: {url}." in lines_ and "[YOUR WORDS - you told me: \"I write it myself\" - your files do not show it: say it only as it is true, and show it on screen]" in lines_
       and "SAY" not in dr and all(ln.startswith("[YOUR WORDS") or not ln.startswith("[") for ln in lines_),
       "narration_draft.txt: the fact sentences as plain text, everything the member said or still has to say in its bracket")
    M = appeal("--channel", "@Many")
    run("facts", M, "own_own", "rec_own", "autop", "stock_shared", "shared_a")
    code, out = run("outline", M)
    mm = open(AP(M, "appeal_outline.md"), encoding="utf-8").read() if code == 0 else ""
    ok(code == 0 and "The voice on my video - Title of stock_shared - is a text-to-speech voice." in mm
       and "The script of my video - Title of autop - was drafted with an AI writing tool." in mm
       and "The edit of my video - Title of autop - was started and run by my editor's autopilot." in mm
       and "The voice-over of my video - Title of rec_own - has 15 words." in mm and "The script of my video - Title of rec_own" not in mm
       and "The look of my videos - Title of autop; Title of stock_shared - is a ready-made style of my editor." in mm
       and "is a style that was shared with me." in mm
       and "For my videos - Title of own_own; Title of rec_own; Title of autop; Title of stock_shared; Title of shared_a - it built the edits" in mm
       and "from the voice-over (and the script, where there is one)" in mm,
       "with several videos read, EVERY one is named in the fact lines - the stock voice, the AI-drafted script, the Autopilot run and the "
       "ready-made style are not left out because other videos look better")
    F1 = appeal("--policy", "reused", "--channel", "@FlagOnly")
    run("outline", F1)
    before = open(AP(F1, "appeal_outline.md"), encoding="utf-8").read()
    run("answer", F1, "policy", "The email says reused content", "--means", "reused")
    run("outline", F1)
    after = open(AP(F1, "appeal_outline.md"), encoding="utf-8").read()
    ok("This video answers YouTube's decision" not in before and "SAY (the policy you named): \"This video answers YouTube's decision about reused content.\"" in after,
       "the policy is only said by name once THEY named it (a saved answer) - never from the flag `new` was started with")
    ok(run("how-to-record", Y)[1].count("Beat ") >= 8 and all(w in run("how-to-record")[1] for w in ("Win+Alt+R", "Shift+Cmd+5", "starts no capture")),
       "how-to-record: Xbox Game Bar, macOS, what to show in each beat - the tool starts no capture")

    # ---------------------------------------------------------------- checklist
    print("6. checklist: YouTube's requirements with their sources, and the member's own steps")
    code, cl = run("checklist", Y)
    ok(code == 0 and all(w in cl for w in ("Under 5 minutes [O:A]", "Unlisted", "A NEW upload", "within the first 30 seconds [O:A]",
                                           "no appeal information in the description [O:A]", "not auto-generated [O:A]",
                                           "Do not delete videos first", "YouTube Studio > Earn", "the date YouTube Studio shows next to Start Appeal")),
       "every official requirement is on it, tagged")
    ok("YOU upload" in cl and "YOU copy the video's URL" in cl and "never upload the video and never submit the appeal" in cl,
       "the member uploads and submits - the tool and Claude never do")
    tags = set(re.findall(r"\[([OC]):([A-Z0-9,]+)\]", cl + md + mm + wr + SKILL + run("check", Y)[1] + run("check", X)[1] + run("check", Z)[1] + json.dumps(A.POLICY)))
    used = {c for _k, cs in tags for c in cs.split(",")}
    ok(used and used <= set(A.SRC) and all(A.SRC[c][1] in cl for c in used) and all(k == ("C" if c.startswith("P") else "O") for k, cs in tags for c in cs.split(",")),
       f"every [O] / [C] tag (the skill's too) names a source on the list, with its link ({len(used)} sources used)")
    ok(cl.count("NOT CONFIRMED") >= 5 and "Count nothing yourself" in cl and A.NOBODY in cl and (cl + md + SKILL).count("Show yourself in the video, or provide a voiceover") >= 3
       and not re.search(r"\"how the content was filmed or edited\"", cl + md + SKILL),
       "what could not be confirmed is said so and sent to what Studio shows; the one sentence quoted from YouTube is the verbatim one")
    ok(os.path.isfile(AP(Y, "checklist.md")), "the checklist is saved next to the appeal")

    # ---------------------------------------------------------------- build
    print("7. build: the member's own recordings only - 4:55, a stock voice and a voice that is not theirs are refused")
    s1, s2 = os.path.join(TMP, "rec", "s1.mp4"), os.path.join(TMP, "rec", "s2.mp4")
    long_ = clip(os.path.join(TMP, "rec", "long.mp4"), 300, audio=False, size="160x90", rate=2, src="color=c=gray")
    made = lambda: os.path.exists(AP(Y, "appeal.mp4"))        # noqa: E731
    ok(run("build", Y)[0] == 1 and run("build", Y, "--compare", "own_own:1")[0] == 1, "no recording of their own: refused")
    c, o = run("build", Y, "--screen", s1, long_)
    ok(c == 1 and "4:55" in o and "REFUSED" in o and not made(), "a result of 4:55 or longer is refused before anything is encoded")
    c, o = run("build", Y, "--screen", long_ + "#0-289")
    ok(c == 1 and "4:55" in o and not made(), "exactly 4:55 (a 4:49 part + the 6 s card) is refused too")
    c, o = run("build", Y, "--screen", s1, "--voice", "en-US-GuyNeural")
    ok(c == 1 and "stock text-to-speech voice" in o and not made(), "a stock voice by name is refused")
    c, o = run("build", Y, "--screen", s1, "--voice", tone(os.path.join(TMP, "rec", "edge.mp3"), 2, "AI voice: en-US-GuyNeural (edge-tts)"))
    ok(c == 1 and "generated voice" in o and not made(), "a file made by a stock voice (the tool's own mark on it) is refused")
    c, o = run("build", Y, "--screen", s1, "--voice", "clone:other", "--script", s1, "--approved")
    ok(c == 1 and "Jane Roe" in o and "Only YOUR OWN voice" in o and not made(), "another person's cloned voice is refused, even with their permission")
    c, o = run("build", Y, "--screen", s1, "--voice", "clone:legacy", "--script", s1, "--approved")
    ok(c == 1 and "does not say whose voice" in o and "This is my own voice" in o and not made(), "a clone whose record does not say it is the member's own is refused, with what would make it right")
    ok(run("build", Y, "--screen", s1, "--voice", "clone:nobody", "--script", s1, "--approved")[0] == 1 and not made(), "a clone that is not on this PC is refused")
    gap = os.path.join(TMP, "rec", "gap.txt")
    open(gap, "w", encoding="utf-8").write("This is my channel. [YOUR WORDS: who you are]\n")
    good = os.path.join(TMP, "rec", "script.txt")
    open(good, "w", encoding="utf-8").write("This is my channel. I am the person who runs it. Thank you for reviewing my channel.\n")
    c1_, o1_ = run("build", Y, "--screen", s1, "--voice", "clone:myvoice")
    c2_, o2_ = run("build", Y, "--screen", s1, "--voice", "clone:myvoice", "--script", gap, "--approved")
    c3_, o3_ = run("build", Y, "--screen", s1, "--voice", "clone:myvoice", "--script", good)
    c4_, o4_ = run("build", Y, "--screen", s1, "--voice", "clone:myvoice", "--script", dp, "--approved")
    ok((c1_, c2_, c3_, c4_) == (1, 1, 1, 1) and "script YOU approved" in o1_ and "[YOUR WORDS] brackets" in o2_ and "--approved" in o3_
       and "[YOUR WORDS] brackets" in o4_ and not made(),
       "their own cloned voice only reads a finished script they approved (the draft with its brackets still in it is refused)")
    inside = [os.path.join(own, "media", "shot_1.mp4"), os.path.join(own, "hf", "media", "s1.mp4"), os.path.join(prem, "media", "shot_1.mp4"),
              os.path.join(own, "out", "own_own.mp4"), os.path.join(pod, "podcast.mp4")]
    res = [run("build", Y, "--screen", f) for f in inside]
    ok(all(c == 1 and "REFUSED" in o and "downloaded footage" in o for c, o in res) and not made(),
       "nothing under projects/ is a screen recording: downloaded footage, the renderer's and the export's copies of it, a finished video, a podcast episode")
    c, o = run("build", Y, "--screen", s1, "--voice", os.path.join(pod, "podcast.mp4"))
    ok(c == 1 and "REFUSED" in o and "not a narration of yours" in o and not made(), "... and nothing under projects/ is a narration of theirs")
    c, o = run("build", Y, "--screen", s1, "--voice", tone(os.path.join(TMP, "rec", "long.wav"), 296))
    ok(c == 1 and "4:55" in o and "narration" in o and not made(), "a narration of 4:56 is refused")
    ok(run("build", Y, "--screen", s1, "--compare", "stock_shared:1")[0] == 1 and run("build", Y, "--screen", s1, "--compare", "own_own:2")[0] == 1
       and not made(), "a side-by-side only from a project this appeal read, and only for a shot whose source clip is here")
    ok(not os.path.exists(AP(Y, "work")), "a refused build leaves nothing behind")

    srt = os.path.join(TMP, "rec", "subs.srt")
    open(srt, "w", encoding="utf-8").write("1\n00:00:00,500 --> 00:00:04,000\nThis is my channel.\n\n2\n00:00:06,000 --> 00:00:08,000\nI show how I work.\n")
    c, o = run("build", Y, "--screen", s1, "--compare", "own_own:1", "--screen", s2, "--subs", srt, "--card-seconds", "5")
    vp = AP(Y, "appeal.mp4")
    pr = A._probe(vp) or {}
    bj = rj(AP(Y, "build.json")) if c == 0 else {}
    ok(c == 0 and pr.get("w") == 1920 and pr.get("h") == 1080 and pr.get("vcodec") == "h264" and pr.get("acodec") == "aac",
       "appeal.mp4 is built: 1920x1080, H.264 + AAC" + ("" if c == 0 else f" - {o[-300:]}"))
    ok(bool(pr) and abs(pr["seconds"] - (5 + 2 + 2.05 + 2)) < 0.6 and pr["seconds"] < A.LIMIT, f"its length is the card + the segments ({pr.get('seconds')} s)")
    ok([s["kind"] for s in bj.get("segments", [])] == ["card", "screen", "compare", "screen"], "the opening card first, then the segments in the order they were given")
    ok(bj.get("voice") == {"mode": "live"} and os.path.isfile(AP(Y, "appeal.en.srt")) and "THEY upload" in o and "never do them" in o,
       "their live sound is kept, their subtitles go with it, and the result says who uploads and submits")
    ff("-ss", "1.0", "-i", vp, "-frames:v", "1", os.path.join(TMP, "rec", "card.png"))
    from PIL import Image
    im = Image.open(os.path.join(TMP, "rec", "card.png")).convert("RGB")
    px = im.getpixel((12, 12))
    white = sum(im.crop((0, 440, 1920, 640)).convert("L").histogram()[200:])        # the address, in white, in the middle band
    ok(max(abs(px[i] - (16, 18, 24)[i]) for i in range(3)) < 14 and white > 3000, f"the first seconds are the plain card with the channel's address on it ({white} bright pixels)")

    c, o = run("build", Y, "--screen", s2, "--card-seconds", "5")
    ok(c == 0 and rj(AP(Y, "build.json")).get("voice") == {"mode": "none"} and "NOBODY IS HEARD IN IT" in o,
       "a video in which nobody is heard is said so, not called a live narration")
    c, o = run("build", Y, "--screen", s2, "--voice", tone(os.path.join(TMP, "rec", "mine.wav"), 9), "--card-seconds", "5")
    pr = A._probe(vp) or {}
    bj = rj(AP(Y, "build.json")) if c == 0 else {}
    ok(c == 0 and bj.get("voice") == {"mode": "file"} and abs(pr.get("seconds", 0) - 9) < 0.5 and abs(bj.get("hold_last_seconds", 0) - 2) < 0.2 and pr.get("audio"),
       "their own narration file goes under the pictures; the last picture is held until it ends" + ("" if c == 0 else f" - {o[-300:]}"))
    said = {}

    def fake_say(voice_id, script_path, out_path):               # (the voice engine is not run here: a tone stands in for it)
        said.update(id=voice_id, text=open(script_path, encoding="utf-8").read())
        return tone(out_path, 3)

    real_say, A.clone_say = A.clone_say, fake_say
    try:
        c, o = run("build", Y, "--screen", s2, "--voice", "clone:myvoice", "--script", good, "--approved", "--card-seconds", "5")
    finally:
        A.clone_say = real_say
    aj = A.load(Y)
    ok(c == 0 and said.get("id") == "myvoice" and said.get("text", "").startswith("This is my channel.") and aj.get("script", {}).get("voice") == "clone:myvoice"
       and aj["script"]["sha256"] == hashlib.sha256(open(good, encoding="utf-8").read().encode("utf-8")).hexdigest()
       and os.path.isfile(AP(Y, "narration.txt")),
       "their OWN cloned voice reads the approved script: the approval and the script's fingerprint are on record" + ("" if c == 0 else f" - {o[-300:]}"))
    ok("studio.voices" in SRC_PY and '"say", "clone:" + voice_id' in SRC_PY and "import voices" not in SRC_PY and "from studio import voices" not in SRC_PY,
       "the real path runs the tool's own voice command as it is - the voices module is never imported or changed")
    time.sleep(0.3)
    run("answer", Y, "review", "I only watch the finished video", "--means", "watches")
    o = run("check", Y)[1]
    ok("OUT OF DATE: " in o and "appeal.mp4" in o and "appeal_outline.md" in o, "an outline and a video made before the last answer are named as out of date")
    run("answer", Y, "voice", "I record my voice for each video with my microphone", "--means", "own-recording")
    c, o = run("check", Y)
    ok(c == 1 and not made() and os.path.isfile(AP(Y, "appeal.out-of-date.mp4")) and os.path.isfile(AP(Y, "appeal_outline.out-of-date.md"))
       and not os.path.exists(op) and "renamed .out-of-date" in o,
       "once an answer is contradicted, the outline and the video made before it are set aside (renamed, kept) - nothing made earlier passes for the appeal")

    # ---------------------------------------------------------------- nothing written where it only reads
    print("8. projects/, user_voices/ and user_styles/ are only ever read")
    ok(snapshot() == SNAP, "after every command above: not one file added, changed or touched in projects/, user_voices/, user_styles/")
    extra = sorted(set(os.listdir(TMP)) - {"projects", "user_voices", "user_styles", "appeals", "rec"})
    made_ids = sorted([D, F1, M, P1, P2, P3, P4, P5, Q, W, X, Y, Z])
    ok(not extra and sorted(os.listdir(os.path.join(TMP, "appeals"))) == made_ids, f"everything it wrote is in appeals/<id>/ ({extra or 'nothing else'})")
    code, out = run("show", Y)
    ok(code == 0 and "STILL TO ASK" in out and "NEXT: ask the next question above" in out and "own_input - ASK:" in out,
       "show says where the appeal is, what is still to ask and what is next")
    code, out = run("list")
    ok(code == 0 and all(i in out for i in made_ids) and "https://www.youtube.com/@TestChannel" in out, "list names every appeal on this PC")

    # ---------------------------------------------------------------- the skill
    print("9. the skill: its shape and its hard rules")
    m = re.match(r"---[ \t]*\n(.*?)\n---[ \t]*\n", SKILL, re.S)
    head, body = (m.group(1), SKILL[m.end():]) if m else ("", "")
    as_claude = len(SKILL.encode("utf-16-le")) // 2 + SKILL.count("\n")
    ok(bool(m) and re.search(r"^name: appeal-maker$", head, re.M) is not None and 0 < as_claude < 12000,
       f"the appeal-maker skill opens with its frontmatter and stays under 12,000 characters ({as_claude:,} as Claude Code counts them)")
    desc = (re.search(r'^description: "(.*)"$', head, re.M) or [None, ""])[1].replace('\\"', '"')
    ok(20 <= len(desc) <= 1536 and not re.search(r"[<>]", desc) and all(w in desc for w in (
        "my channel was demonetised", "YouTube rejected my monetisation", "reused content", "inauthentic content", "help me appeal",
        "make my appeal video")), f"its description carries the members' words ({len(desc)} characters, no < or >)")
    lines = body.strip().split("\n")
    ok(lines[0].startswith("# ") and lines[2].startswith("(New 2026-11-30")
       and "core rules in CLAUDE.md still apply" in lines[2],
       "the skill keeps its title first and points to the root project instructions")
    for what, needles in (("no untrue claim (refuse in one line, say what would make it true)", ("**No untrue claim.**", "refuse in one line", "what would make it true")),
                          ("the tool is said plainly", ("AI-assisted editor", "Hiding the tool is dishonest")),
                          ("no staged evidence", ("**No staged evidence.**", "pretend \"manual editing\" session", "stand-in face or voice",
                                                  "stock text-to-speech voice presented as the member", "an export, with the day it was made")),
                          ("nothing hidden, no second channel", ("**Nothing hidden.**", "concealing other channels", "second channel to get around a demonetisation")),
                          ("the files beat the claim", ("CONTRADICTED answer is never said, written or shown", "Never reword an answer or choose a `--means` code",
                                                        "the same words are refused under another code")),
                          ("weak is said as weak", ("**Weak is said as weak.**", "CHANGE FIRST", "Never dress one up")),
                          ("the member submits", ("**The member submits.**", "THEY upload the video (unlisted) and THEY submit the appeal", "Never upload it")),
                          ("no promise", ("Nobody can promise YouTube's decision.", "Never give odds")),
                          ("NOT CONFIRMED = what Studio shows", ("check the date / wording YouTube Studio shows you",))):
        ok(all(n in body for n in needles), f"hard rule: {what}")
    ok(all(f"python -m studio.appeal {c}" in body for c in ("new", "answer", "show", "videos", "facts", "check", "outline", "how-to-record", "build", "checklist"))
       and "`forget <id> <slug>" in body and "--approved` ONLY after the member read that exact script" in body
       and "python -m app.status list" not in body,
       "the steps name every command, and --approved only after the member's own yes")
    ok(not re.search(r"\b(stronger|weaker|better chance|more likely)\b", body + "\n".join(A.checklist_text()) + md),
       "neither the skill nor the texts claim what wins an appeal")
    ok(not re.search(r"(?<!\\)\$\d", body) and body.count("\n## ") == 5 and all(t.startswith("## Appeal Maker - ") for t in re.findall(r"^## .*$", body, re.M)),
       "nothing a Skill call's arguments would replace; five sections, each title its own")
    try:
        r = subprocess.run(["git", "check-ignore", "-q", "--no-index", "--", "appeals/20261130-abcd/appeal.mp4"], cwd=ROOT, capture_output=True, timeout=60)
        r2 = subprocess.run(["git", "check-ignore", "--no-index", "--", ".claude/skills/appeal-maker/SKILL.md", "studio/appeal.py",
                             "tools/appeal_selftest.py"], cwd=ROOT, capture_output=True, timeout=60)      # (exit 1 = none of them is ignored)
        if r.returncode in (0, 1):
            ok(r.returncode == 0 and r2.returncode == 1, "appeals/ is git-ignored (a member's appeal never leaves their PC); the module, the skill and this check ship")
        else:
            print("  --   not a git checkout: the git-ignore check is skipped")
    except (OSError, subprocess.SubprocessError):
        print("  --   no git here: the git-ignore check is skipped")
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{'ALL OK' if not N['bad'] else str(N['bad']) + ' FAILED'} ({N['ok'] + N['bad']} checks)")
sys.exit(1 if N["bad"] else 0)
