"""Bug mwcu345z (a member's true-crime video in their own reaped style, 2026-11-12): the template clips' own sound (bodycam clips, a
911 call) was silent and the music bed stayed at its gap level over them.
  1. hf_build._resolve_paths: a template param naming a file relative to the PROJECT ("pool\\x.mp4") is resolved before the template
     runs (a render part finds the main project's pool/ too); a file found nowhere is said (WARNING), never dropped without a word.
  2. sounddesign._speech_words: a shot whose template plays a sound ("sound": <file>) counts like a clip with no transcript - the
     duck key and the bed's dip follow it.
  3. clean_cuts: an emoji in a clip's title never crashes a cp1252 console.
  4. app/reaper.py's SCAFFOLD: new styles get a _sound helper (an <audio> clip, a WARNING when the file is missing) that compiles.
No network, no render.

  .venv\\Scripts\\python.exe tools\\template_sound_selftest.py   -> "ALL OK (N checks)" or the failed checks
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, io, json, os, shutil, subprocess, sys, tempfile  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from studio import hf_build as HB, sounddesign as SD, clean_cuts as CC  # noqa: E402

N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


SLUG = "zz_template_sound_test"
PD = os.path.join("projects", SLUG)
shutil.rmtree(PD, ignore_errors=True); shutil.rmtree(PD + "_p1", ignore_errors=True); shutil.rmtree(PD + "_cc", ignore_errors=True)
HF = None
try:
    os.makedirs(os.path.join(PD, "pool")); os.makedirs(PD + "_p1")
    open(os.path.join(PD, "pool", "bodycam.mp4"), "wb").write(b"\0" * 100)

    print("1. a template's clip / sound path relative to the project:")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        tp = HB._resolve_paths({"sound": "pool\\bodycam.mp4".replace("\\", os.sep), "src": "pool/bodycam.mp4", "title": "a title",
                                "items": [{"img": "pool/bodycam.mp4", "label": "x"}], "bg": "media:abc"}, PD, 7, "tc_clip")
    ok(os.path.exists(tp["sound"]) and os.path.exists(tp["src"]) and os.path.exists(tp["items"][0]["img"]),
       f"'pool\\\\bodycam.mp4' (relative to the project) is found - the template's own os.path.exists passes ({tp['sound']})")
    ok(tp["title"] == "a title" and tp["bg"] == "media:abc" and not out.getvalue(), "...words and media:<id> untouched, nothing said")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        tp2 = HB._resolve_paths({"sound": "pool/bodycam.mp4"}, PD + "_p1", 8, "tc_clip")
    ok(os.path.exists(tp2["sound"]), "a render part (<slug>_p1) finds the MAIN project's pool/")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        r_src = HB._resolve("pool/bodycam.mp4", PD + "_p1")    # build()'s own key loop (src, bg, img ...) runs before _resolve_paths
        tp3 = HB._resolve_paths({"src": r_src}, PD + "_p1", 10, "tc_clip")
    ok(os.path.exists(r_src) and os.path.exists(tp3["src"]) and not out.getvalue(),
       f"the standard asset keys (src / bg / img ...) find a project-relative clip too, also from a part ({r_src})")
    ok(HB._resolve("library/whatsnew.json", PD).endswith(os.path.join("library", "whatsnew.json"))
       and os.path.exists(HB._resolve("library/whatsnew.json", PD)), "...a repo-relative path resolves as always")
    import inspect
    bsrc = inspect.getsource(HB.build)
    ok(0 <= bsrc.find("_resolve_paths(tp, root, sid, typ)") < bsrc.find("fn(mctx, t_on, d_on, **tp)"),
       "build() resolves a template's project-relative paths right before it runs the template")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        HB._resolve_paths({"sound": "pool/missing_call.mp3"}, PD, 9, "tc_call")
    ok("WARNING shot 9" in out.getvalue() and "missing_call.mp3" in out.getvalue(), "a file found nowhere is said - never silent without a word")

    print("2. the music bed ducks under a template that plays a clip's own sound:")
    json.dump({"words": [{"w": "Hello", "s": 0.0, "e": 0.4}, {"w": "there.", "s": 0.5, "e": 0.9},
                         {"w": "Later.", "s": 20.0, "e": 20.5}], "duration": 21.0}, open(os.path.join(PD, "words.json"), "w"))
    json.dump({"shots": [{"id": 1, "start": 0.0, "kind": "video"},
                         {"id": 2, "start": 5.0, "kind": "video", "template": {"type": "tc_clip", "sound": "pool/bodycam.mp4", "start": 0.3}},
                         {"id": 3, "start": 12.0, "kind": "video", "template": {"type": "tc_title", "title": "x"}},
                         {"id": 4, "start": 15.0, "kind": "video", "template": {"type": "tc_clip", "sound": False}},
                         {"id": 5, "start": 18.0, "kind": "video", "template": {"type": "tc_call", "audio": "pool/call.mp3"}}]},
              open(os.path.join(PD, "plan.json"), "w"))
    win = SD._template_sound_windows(SLUG)
    ok(win == [{"w": "", "s": 5.0, "e": 12.0}, {"w": "", "s": 18.0, "e": 21.5}],
       f"the windows: shot start .. the next shot (the template's 'start' is an in-point, no delay); 'sound': false / a title = none ({win})")
    sw = SD._speech_words(SLUG)
    ok(any(w["s"] == 5.0 and w["e"] == 12.0 and w["w"] == "" for w in sw) and sum(1 for w in sw if w["w"]) == 3,
       "_speech_words (the duck key + the bed's dip) counts them like a clip with no transcript, next to the narration")

    print("3. an emoji in a clip's title on a cp1252 console:")
    raw = io.BytesIO()
    cp = io.TextIOWrapper(raw, encoding="cp1252", errors="strict")
    try:
        with contextlib.redirect_stdout(cp):
            CC._say("   dirty:", (4, 12.0, 1.1, 3.0, "\U0001F525 911 call | bodycam"))
        cp.flush(); crashed = False
    except UnicodeEncodeError:
        crashed = True
    ok(not crashed and b"911 call" in raw.getvalue() and raw.getvalue().count(b"dirty:") == 1,
       f"clean_cuts prints it ('?' for the emoji), once - no UnicodeEncodeError, no half line ({raw.getvalue()!r})")
    RS = os.path.join("projects", SLUG + "_cc"); os.makedirs(RS, exist_ok=True)       # clean_cuts.run ITSELF (its dirty line)
    json.dump({"shots": [{"id": 4, "start": 0.0}]}, open(os.path.join(RS, "plan.json"), "w"))
    json.dump({"4": {"kind": "video", "file": "c.mp4", "title": "\U0001F525 911 call | bodycam"}}, open(os.path.join(RS, "sources.json"), "w"))
    json.dump({"duration": 3.0}, open(os.path.join(RS, "words.json"), "w"))
    saved_cc = {k: getattr(CC, k) for k in ("prefetch", "scores", "bad_times", "drift_times")}
    CC.prefetch = lambda *a, **k: None; CC.scores = lambda *a, **k: [(0.0, 1.0), (2.0, 1.0)]
    CC.bad_times = lambda sc: [1.0]; CC.drift_times = lambda *a, **k: []
    raw2 = io.BytesIO(); cp2 = io.TextIOWrapper(raw2, encoding="cp1252", errors="strict")
    try:
        with contextlib.redirect_stdout(cp2):
            CC.run(SLUG + "_cc")
        cp2.flush(); crashed2 = False
    except UnicodeEncodeError:
        crashed2 = True
    finally:
        for k, v in saved_cc.items():
            setattr(CC, k, v)
        shutil.rmtree(RS, ignore_errors=True)
    ok(not crashed2 and b"   dirty: (4," in raw2.getvalue() and b"911 call" in raw2.getvalue(),
       "clean_cuts.run itself prints a still-dirty clip's emoji title on a cp1252 console")

    print("4. new reaped styles get a working _sound helper:")
    from app import reaper as RP
    src = RP.SCAFFOLD.replace("__ID__", "zz_sndtest").replace("__NAME__", "Sound test").replace("__NICHE__", "test")
    ns = {"__file__": os.path.join(ROOT, "user_styles", "zz_sndtest", "theme.py"), "__name__": "zz_sndtest_theme"}
    try:
        exec(compile(src, "theme.py", "exec"), ns); compiled = True
    except Exception as e:                            # noqa: BLE001
        compiled = False; print("     ", e)
    ok(compiled and "_sound" in ns, "the scaffold compiles and has _sound")

    HF = tempfile.mkdtemp(prefix="yta_sndtest_")

    class _Ctx:                                       # motion.Ctx's shape (a page folder); its media() makes video copies WITHOUT sound
        def __init__(self):
            self.els, self.n, self.hf = [], 0, HF

        def uid(self, p="m"):
            self.n += 1
            return f"{p}{self.n}"

        def media(self, src):
            raise AssertionError("ctx.media strips a video's sound")
    pool = os.path.join(PD, "pool")
    clip, mute, call = os.path.join(pool, "bodycam_snd.mp4"), os.path.join(pool, "mute.mp4"), os.path.join(pool, "call.wav")
    ff = ["ffmpeg", "-y", "-v", "error"]
    subprocess.run(ff + ["-f", "lavfi", "-i", "sine=frequency=440:duration=1", "-f", "lavfi", "-i", "color=c=black:s=64x64:d=1",
                         "-shortest", "-c:v", "libx264", "-c:a", "aac", clip], check=True)
    subprocess.run(ff + ["-f", "lavfi", "-i", "color=c=black:s=64x64:d=1", "-c:v", "libx264", "-an", mute], check=True)
    subprocess.run(ff + ["-f", "lavfi", "-i", "sine=frequency=330:duration=1", call], check=True)
    c = _Ctx()
    out = io.StringIO(); e1 = e2 = e3 = e4 = None
    try:
        with contextlib.redirect_stdout(out):
            e1 = ns["_sound"](c, clip, 5.0, 7.0, start=0.3)
            e2 = ns["_sound"](c, call, 18.0, 3.0)
            e3 = ns["_sound"](c, mute, 12.0, 2.0)
            e4 = ns["_sound"](c, os.path.join(pool, "nope.mp3"), 20.0, 3.0)
        crashed = None
    except AssertionError as e:
        crashed = str(e)
    ok(not crashed, f"a video clip's sound never goes through ctx.media (its copies have NO sound) ({crashed or 'ok'})")
    el1 = c.els[0] if c.els else ""
    src1 = (el1.split('src="')[1].split('"')[0]) if 'src="' in el1 else ""
    has_a = bool(src1) and subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_type",
                                           "-of", "csv=p=0", os.path.join(HF, src1)], capture_output=True, text=True).stdout.strip() == "audio"
    ok(e1 and '<audio id="snd1" class="clip" data-start="5.000" data-duration="7.000"' in el1 and 'data-media-start="0.3"' in el1
       and 'data-volume="1.0"' in el1 and src1.endswith(".m4a") and has_a,
       f"...a video clip: its sound track alone (.m4a) as an <audio> clip of the page at the shot's time, full volume ({src1})")
    ok(e2 and len(c.els) == 2 and c.els[1].split('src="')[1].split('"')[0].endswith(".wav")
       and os.path.exists(os.path.join(HF, c.els[1].split('src="')[1].split('"')[0])), "...a sound file (a 911 call .wav) is copied as it is")
    said = out.getvalue()
    ok(e3 is None and e4 is None and len(c.els) == 2 and "mute.mp4" in said and "nope.mp3" in said and said.count("WARNING") == 2,
       "...a clip with no sound track / a missing file is said (WARNING), never a silent clip without a word")
finally:
    shutil.rmtree(PD, ignore_errors=True); shutil.rmtree(PD + "_p1", ignore_errors=True); shutil.rmtree(PD + "_cc", ignore_errors=True)
    if HF:
        shutil.rmtree(HF, ignore_errors=True)

print(f"\n{'ALL OK' if not N['bad'] else 'FAILED ' + str(N['bad']) + ' of'} ({N['ok'] + N['bad']} checks)")
sys.exit(1 if N["bad"] else 0)
