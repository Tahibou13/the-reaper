"""Script Reaper short + the member's OWN voice-over self-test (bug mw8e24cl): a voice-over uploaded for a SHORT script on the
Script Reaper page goes with "Make the video" to every short engine - studio/scripter.py (_own_recording, _to_short) and
studio/shorts.py (_req_own_audio: a plain shorts project's target.json). Before the fix the short was quietly re-voiced with the
free voice for the script's language (Henri for French) or with an older pick. No network, no claude, no studio, nothing written
outside a temp folder (YTA_SCRIPT_LAB = its script_lab, a temp projects folder); the TTS and WhisperX are stubs that only say
which path ran (ffmpeg makes the test recording and the cuts).

  .venv\\Scripts\\python.exe tools\\shorts_own_voice_selftest.py     -> "ALL OK (N checks)" or the first failed check

1. The member's case: a French commentary short (a Shorts Studio request). The page's upload (the real route), then its "Make
   the video" (the real route): voice "own" + own_audio audio/own_voice.mp3 = the upload byte for byte (job.json options + files,
   target.json); `app.shorts_req` VOICE-OVER block + `length` = their recording; `studio.shorts voice <slug>_1` never calls the
   TTS - WhisperX on the recording, its lead silence cut (first word at 0.1 s), words.json source "recording", their script kept
   as script_member.txt (the caption spelling only).
2. 3D (a Shorts Studio request): scene.json "voice": {"audio": ...} in the VOICE-OVER block.
3. Stickman (a Stickman Studio request): voice "own" + the file; the BUILD block's scene.json "voice": {"audio": ...}.
4. Fact (a plain shorts project, no job.json): target.json voice "own" + own_audio + the file; `studio.shorts voice <slug>`
   finds it there and cuts its lead silence the same way.
5. What stays as before: no upload = "auto" (the free French voice, the TTS runs); a clone made AFTER the upload wins, and so
   does a free voice made on the page after it; a clone first and the upload after = the upload; meta "uploaded" with voice.mp3
   gone = "auto" (no crash, nothing copied); a long-form script still sends its voice.mp3 as the video's audio."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, io, json, os, shutil, socket, subprocess, sys, tempfile, types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="yta_shorts_own_voice_selftest_")
LAB = os.path.join(TMP, "script_lab")
PROJ = os.path.join(TMP, "projects"); os.makedirs(PROJ)
os.environ["YTA_SCRIPT_LAB"] = LAB                                     # before studio.scripter is imported: every script lives here
os.environ["YTA_AUTOPILOT_DIR"] = os.path.join(TMP, "autopilot")       # nothing of Channel Autopilot on this PC is read or written
os.environ["YTA_NO_AUTOPILOT"] = "1"
os.environ["YTA_V35"] = "1"                                            # the stickman engine (on by default since V3.5)
os.environ["YTA_APP_RUNS_PIPELINE"] = "0"                              # a long-form request only waits for the console
tempfile.tempdir = TMP                                                 # the upload route's temp copy lands here too


def _no_net(*a, **k):
    raise RuntimeError("a network call in the shorts own-voice selftest")


socket.socket.connect = _no_net                                        # the upload, the requests and the voice step are files only
socket.socket.connect_ex = _no_net
socket.create_connection = _no_net
socket.getaddrinfo = _no_net

from studio import scripter as SC, shorts as S, clipper as CL, progress as PG, shortslint as SL, voices as V   # noqa: E402
import studio.transcribe as TR                                         # noqa: E402
from app import jobs, reqtool as R, shorts_req as SR, stickman_req as SQ, scripts_api as SA   # noqa: E402
SC.ROOT = S.ROOT = PG.ROOT = SL.ROOT = TMP                             # projects/<slug> under the temp folder, for every module
CL.PROJ = jobs.PROJ = R.PROJ = PROJ
jobs.CLAUDE_MODE = True
_run = subprocess.run


def _shim_run(cmd, *a, **k):                                           # `python -m studio.shorts new <slug> ...` (a plain shorts project)
    if isinstance(cmd, list) and cmd[1:4] == ["-m", "studio.shorts", "new"]:   # runs in this process, on the temp projects folder
        with contextlib.redirect_stdout(io.StringIO()):
            S.new(cmd[4], cmd[cmd.index("--format") + 1], cmd[cmd.index("--topic") + 1])
        return subprocess.CompletedProcess(cmd, 0, "", "")
    return _run(cmd, *a, **k)


SC.subprocess = types.SimpleNamespace(**{k: getattr(subprocess, k) for k in dir(subprocess) if not k.startswith("_")})
SC.subprocess.run = _shim_run
CALLS = []


def fake_tts(text, name, out, **k):                                    # studio.voices.shorts_voice (edge-tts / clone / Voicebox)
    CALLS.append(("TTS", name))
    _run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=500:d=3", "-ac", "1", out], check=True)
    ws = [{"w": w, "s": round(0.05 + i * 0.3, 2), "e": round(0.3 + i * 0.3, 2)} for i, w in enumerate(text.split()[:9])]
    return {"words": ws, "duration": 3.0, "engine": f"edge-tts ({name})", "label": f"AI voice: {name}", "speed": 1.0, "wps": 3.0,
            "notes": []}


def fake_speak(text, v, out, **k):                                     # studio.voices.speak: the page's free voice-over of a script
    CALLS.append(("speak", v))
    _run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=600:d=3", "-ac", "1", out], check=True)
    return {"engine": f"edge-tts ({v})", "label": f"AI voice: {v}"}


SCRIPT = ("Pourquoi GTA 6 s'appelle Leonida ? Rockstar a choisi ce nom pour une raison précise. "
          "Mais Leonida, c'est la Floride du jeu. Alors, tu avais deviné ? Dis-le en commentaire.")


def fake_transcribe(wav, slug):                                        # studio.transcribe.transcribe (WhisperX): the words from 0.62 s
    CALLS.append(("WhisperX", os.path.basename(wav)))
    ws = [{"w": w, "s": round(0.62 + i * 0.3, 2), "e": round(0.87 + i * 0.3, 2)} for i, w in enumerate(SCRIPT.split())]
    json.dump({"words": ws, "duration": 9.6}, open(CL.P(slug, "words.json"), "w", encoding="utf-8"), ensure_ascii=False)


V.shorts_voice, V.speak, TR.transcribe = fake_tts, fake_speak, fake_transcribe
N = [0]


def ok(cond, what, more=""):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}" + (f"\n{more}" if more else ""))
    print(f"  ok  {what}")


def make_script(sid, title, fmt, engine, **meta):
    """a saved French short script the way scripter.save() leaves it (format, engine, the measured 30 s target)"""
    d = SC.D("scripts", sid); os.makedirs(d)
    open(os.path.join(d, "script.md"), "w", encoding="utf-8").write(
        f"# {title}\n\nFORMAT: {fmt}\nENGINE: {engine}\n\n## SCRIPT\n{SCRIPT}\n\n## BEATS\n- hook\n")
    m = {"title": title, "kind": "write", "lang": "French", "short": True, "format": fmt, "engine": engine, "seconds": 30,
         "target_words": 81, "length": {"seconds": 30, "measured": True, "source": "the catalogue's typical length"}}
    m.update(meta)
    SC._w(os.path.join(d, "meta.json"), m)
    return d


from flask import Flask                                                # noqa: E402
_fl = Flask(__name__); _fl.register_blueprint(SA.bp); C = _fl.test_client()


def upload(sid):
    """the page's "Upload your own voice-over" (the real route): the member's file -> scripts/<sid>/voice.mp3, meta voice "uploaded" """
    with open(REC, "rb") as f:
        r = C.post(f"/api/scripts/script/{sid}/upload", data={"audio": (f, "my voice.wav")}, content_type="multipart/form-data")
    ok(r.status_code == 200 and os.path.isfile(SC.D("scripts", sid, "voice.mp3")), f"the page's upload of {sid}: 200, voice.mp3 saved",
       str(r.get_json()))
    return SC._j(SC.D("scripts", sid, "meta.json"), {}) or {}


def send(sid):
    """the page's "Make the video" (the real route) -> the slug of the request / project it made"""
    with contextlib.redirect_stdout(io.StringIO()):
        r = C.post(f"/api/scripts/script/{sid}/video", json={"style": "documentary", "sfx": True})
    ok(r.status_code == 200 and (r.get_json() or {}).get("slug"), f"Make the video of {sid}: 200 + its request", str(r.get_json()))
    return r.get_json()["slug"]


def job(slug):
    return CL.jl(CL.P(slug, "job.json"), {}) or {}


def target(slug):
    return CL.jl(CL.P(slug, "target.json"), {}) or {}


def same(a, b):
    return os.path.isfile(a) and os.path.isfile(b) and open(a, "rb").read() == open(b, "rb").read()


def run_voice(slug):
    """what the editing tab runs: studio.shorts voice <slug> -> (the stubs that ran, words.json, the console text)"""
    CALLS.clear(); out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            S.voice(slug)
        except SystemExit as e:
            print("SystemExit:", e)
    return list(CALLS), CL.jl(CL.P(slug, "words.json"), {}) or {}, out.getvalue()


try:
    REC = os.path.join(TMP, "rec.wav")                                 # the member's recording: 0.6 s of silence, then 9 s of "voice"
    _run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-t", "0.6", "-i", "anullsrc=r=44100:cl=mono", "-f", "lavfi", "-i",
          "sine=f=330:d=9:sample_rate=44100", "-filter_complex", "[0][1]concat=n=2:v=0:a=1", "-ac", "1", REC], check=True)

    print("1. the member's case: a French commentary short -> a Shorts Studio request")
    A = "11090249-pourquoi-gta-6-s-appelle-leonida"
    make_script(A, "Pourquoi GTA 6 s'appelle Leonida ?", "commentary", "shorts commentary")
    m = upload(A)
    up = SC.D("scripts", A, "voice.mp3"); up_s = S._dur(up)
    ok(m.get("voice") == "uploaded" and not m.get("voice_pick") and 9.3 < up_s < 9.9,
       "the upload: meta voice 'uploaded' (the page says Ready - your voice), no voice pick, the 9.6 s recording")
    slug = send(A); j = job(slug); o = j.get("options") or {}
    ok(j.get("kind") == "shorts" and o.get("voice") == "own" and o.get("own_audio") == "audio/own_voice.mp3",
       "Make the video: the Shorts Studio request has voice 'own' + own_audio audio/own_voice.mp3 (before: 'auto' = the free voice)",
       f"options.voice={o.get('voice')!r} own_audio={o.get('own_audio')!r}")
    ok(same(CL.P(slug, "audio", "own_voice.mp3"), up) and [f.get("file") for f in j.get("files") or []] == ["audio/own_voice.mp3"],
       "...the recording is in the request byte for byte, listed in job.json files (like a Shorts Studio page upload)")
    t = target(slug)
    ok(t.get("voice") == "own" and t.get("own_audio") == "audio/own_voice.mp3" and t.get("language") == "French"
       and t.get("script_id") == A and o.get("script", "").startswith("Pourquoi GTA 6"),
       "...target.json says voice 'own' + own_audio too; language, script_id and the script (the caption spelling) kept")
    sub = slug + "_1"
    own1 = S._req_own_audio(sub)
    ok(S._req_voice(sub) == "own" and own1 and os.path.normpath(own1) == os.path.normpath(CL.P(slug, "audio", "own_voice.mp3")),
       "studio.shorts: the short <slug>_1 speaks 'own' and finds the request's recording", repr(own1))
    vb = SR.voice_block(slug)
    ok("UPLOADED their own recording" in vb and f"projects/{slug}/audio/own_voice.mp3" in vb,
       "app.shorts_req show: the VOICE-OVER block says the member uploaded their own recording", vb)
    with contextlib.redirect_stdout(io.StringIO()) as lo:
        secs = SR.length(slug)
    ok(abs(float(secs) - round(up_s + 0.4, 1)) < 0.05 and "the member's own recording" in lo.getvalue(),
       "app.shorts_req length: the recording sets the short's length (never the 30 s target)", lo.getvalue())
    os.makedirs(CL.P(sub)); open(CL.P(sub, "script.txt"), "w", encoding="utf-8").write(SCRIPT + "\n")   # what the editing tab makes
    calls, w, log = run_voice(sub)
    ws = w.get("words") or []
    ok(calls == [("WhisperX", "voice16k.wav")], "studio.shorts voice <slug>_1: no AI voice at all - WhisperX on the member's recording",
       f"{calls}\n{log[-2000:]}")
    ok(w.get("source") == "recording" and ws and abs(ws[0]["s"] - 0.1) < 0.005 and abs(float(w.get("trimmed_lead") or 0) - 0.52) < 0.005,
       "...its 0.52 s of lead silence cut: the first word at 0.1 s, words.json source 'recording'", f"{w}\n{log[-2000:]}")
    vo_s = S._dur(CL.P(sub, "voice.mp3"))
    ok(abs(vo_s - (up_s - 0.52)) < 0.2 and abs(float(w.get("duration") or 0) - vo_s) < 0.05,
       "...the short's voice.mp3 = the member's recording minus that silence", f"voice.mp3 {vo_s:.2f} s, upload {up_s:.2f} s")
    ok(not os.path.exists(CL.P(sub, "script.txt")) and os.path.isfile(CL.P(sub, "script_member.txt"))
       and w.get("spelling_from") == "the member's script",
       "...their script kept as script_member.txt: the caption spelling only, never voiced")

    print("2. a 3D short -> a Shorts Studio request (format 3d)")
    B = "11090250-leonida-en-3d"
    make_script(B, "Leonida en 3D", "3d", "threed")
    upload(B); slug = send(B); o = job(slug).get("options") or {}
    ok(o.get("format") == "3d" and o.get("voice") == "own" and o.get("own_audio") == "audio/own_voice.mp3"
       and same(CL.P(slug, "audio", "own_voice.mp3"), SC.D("scripts", B, "voice.mp3")),
       "3D: voice 'own' + the recording in the request", f"options.voice={o.get('voice')!r} own_audio={o.get('own_audio')!r}")
    l3 = next((ln.strip() for ln in SR.voice_block(slug).splitlines() if ln.strip().startswith("3d:")), "")
    ok(f'"voice": {{"audio": "projects/{slug}/audio/own_voice.mp3"' in l3,
       "...the VOICE-OVER block's 3D line: scene.json voice = {audio: the recording}", l3)

    print("3. a stickman short -> a Stickman Studio request")
    ST = "11090251-leonida-stickman"
    make_script(ST, "Leonida stickman", "stickman", "stickman")
    upload(ST); slug = send(ST); j = job(slug); o = j.get("options") or {}
    ok(j.get("kind") == "stickman" and o.get("voice") == "own" and o.get("own_audio") == "audio/own_voice.mp3"
       and same(CL.P(slug, "audio", "own_voice.mp3"), SC.D("scripts", ST, "voice.mp3"))
       and [f.get("file") for f in j.get("files") or []] == ["audio/own_voice.mp3"],
       "stickman: voice 'own' + the recording in the request (job.json files)", f"options.voice={o.get('voice')!r} own_audio={o.get('own_audio')!r}")
    bb = SQ.build_block(slug)
    ok(f'"voice": {{"audio": "projects/{slug}/audio/own_voice.mp3"' in bb and "the member's recording sets it" in bb,
       "...the BUILD block: scene.json voice = {audio: the recording}, the recording sets the length", bb)

    print("4. a fact short -> a plain shorts project (no job.json)")
    F4 = "11090252-fact-leonida"
    make_script(F4, "Fact Leonida own voice", "fact", "shorts fact")
    upload(F4); slug = send(F4); t = target(slug)
    ok(not os.path.exists(CL.P(slug, "job.json")) and t.get("voice") == "own" and t.get("own_audio") == "audio/own_voice.mp3"
       and same(CL.P(slug, "audio", "own_voice.mp3"), SC.D("scripts", F4, "voice.mp3")) and os.path.isfile(CL.P(slug, "shorts.json")),
       "fact: target.json voice 'own' + own_audio, the recording in the project (studio.shorts new ran)",
       f"target.voice={t.get('voice')!r} own_audio={t.get('own_audio')!r}")
    own4 = S._req_own_audio(slug)
    ok(S._req_voice(slug) == "own" and own4 and os.path.normpath(own4) == os.path.normpath(CL.P(slug, "audio", "own_voice.mp3")),
       "studio.shorts finds a plain project's recording in its target.json (no job.json)", repr(own4))
    calls, w, log = run_voice(slug)
    ws = w.get("words") or []
    ok(calls == [("WhisperX", "voice16k.wav")] and w.get("source") == "recording" and ws and abs(ws[0]["s"] - 0.1) < 0.005
       and os.path.isfile(CL.P(slug, "script_member.txt")),
       "studio.shorts voice <slug>: their recording with its lead silence cut (first word at 0.1 s), never an AI voice",
       f"{calls}\n{log[-2000:]}")

    print("5. what stays as before")
    E = "11090253-no-upload"
    make_script(E, "Sans voix", "commentary", "shorts commentary")
    slug = send(E); o = job(slug).get("options") or {}; sub = slug + "_1"
    ok(o.get("voice") == "auto" and "own_audio" not in o and not os.path.exists(CL.P(slug, "audio"))
       and S._req_voice(sub) == "fr-FR-HenriNeural", "no upload: voice 'auto' = the free voice for French (fr-FR-HenriNeural), nothing copied")
    os.makedirs(CL.P(sub)); open(CL.P(sub, "script.txt"), "w", encoding="utf-8").write(SCRIPT + "\n")
    calls, w, log = run_voice(sub)
    ok(calls == [("TTS", "fr-FR-HenriNeural")] and os.path.isfile(CL.P(sub, "script.txt")),
       "...studio.shorts voice speaks the script with that voice (the TTS path as before)", f"{calls}\n{log[-2000:]}")
    ok(w.get("language") == "fr" and (S._voice_opts(sub).get("language") or "").lower().startswith("fr"),
       "...and its words.json says the request's language (2026-11-16, bug mwf3kh6m: a video's language is read from it)",
       f"words.json language={w.get('language')!r}, the request's={S._voice_opts(sub).get('language')!r}")
    F = "11090254-clone-after-upload"
    d = make_script(F, "Clone apres la voix", "commentary", "shorts commentary")
    upload(F)
    m = SC._j(os.path.join(d, "meta.json")); m.update(voice="Chatterbox (clone)", voice_label="AI voice: Ivan", voice_pick="clone:ivan")
    SC._w(os.path.join(d, "meta.json"), m)                             # a cloned voice made AFTER the upload (scripter._voice)
    o = job(send(F)).get("options") or {}
    ok(o.get("voice") == "clone:ivan" and "own_audio" not in o, "a cloned voice made after the upload: the clone (the newest voice-over wins)")
    G = "11090255-clone-then-upload"
    make_script(G, "Clone puis ma voix", "commentary", "shorts commentary", voice="Chatterbox (clone)", voice_label="AI voice: Ivan",
                voice_pick="clone:ivan")
    m = upload(G); o = job(send(G)).get("options") or {}
    ok(m.get("voice") == "uploaded" and m.get("voice_pick") == "clone:ivan" and o.get("voice") == "own"
       and o.get("own_audio") == "audio/own_voice.mp3", "a clone first, then the upload: the upload (before: re-voiced with the older clone)")
    H = "11090256-upload-then-free"
    make_script(H, "Ma voix puis Denise", "commentary", "shorts commentary")
    upload(H)
    with contextlib.redirect_stdout(io.StringIO()):
        SC.voice(H, "fr-FR-DeniseNeural")                             # the page's "Generate" after the upload (edge-tts is a stub)
    m = SC._j(SC.D("scripts", H, "meta.json")); o = job(send(H)).get("options") or {}
    ok(m.get("voice_pick") == "fr-FR-DeniseNeural" and o.get("voice") == "fr-FR-DeniseNeural" and "own_audio" not in o,
       "a free voice made on the page after the upload: that voice")
    I = "11090257-uploaded-no-file"
    make_script(I, "Fact sans fichier", "fact", "shorts fact", voice="uploaded")   # meta still says uploaded, voice.mp3 is gone
    slug = send(I); t = target(slug)
    ok(t.get("voice") == "auto" and "own_audio" not in t and not os.path.exists(CL.P(slug, "audio")),
       "meta 'uploaded' but no voice.mp3 any more: 'auto' as before, no crash, nothing copied")
    LF = "11090258-long-form"
    make_script(LF, "Une longue video", "long", "", short=False)
    upload(LF); slug = send(LF); j = job(slug)
    ok(j.get("audio") == "voice.mp3" and same(CL.P(slug, "voice.mp3"), SC.D("scripts", LF, "voice.mp3"))
       and (j.get("options") or {}).get("voice") == "uploaded" and not os.path.exists(CL.P(slug, "audio")),
       "a long-form script: its uploaded voice.mp3 is the video's audio, as before")
    print(f"ALL OK ({N[0]} checks)")
finally:
    shutil.rmtree(TMP, ignore_errors=True)
