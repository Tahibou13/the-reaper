"""A voice-over WAV whose header lies (2026-11-16, bug mwj48xrg - a verified member, macOS arm64, on V5): the member's uploaded WAV
(pcm_s16le, 24 kHz, mono) said 96000 bytes a second in its fmt header; its sound is 48000 (its block size, 2, was right). Decoding
it from its start was right, but ffmpeg's INPUT seek (-ss before -i: studio/slice.py's cut of each render part) trusted the header,
so every part's voice came from twice its time: parts 2-7 rendered with the wrong words under their pictures (the final QC passed
them), parts 8-13 got an empty voice slice and HyperFrames failed on them twice (audio_processing_failed, FFmpeg exit 183).
This PC's ffmpeg (9.0.2) seeks that same file right (measured): it drops a byte rate that is not the rate x the block size. So the
member's file is cut here on a stand-in for the member's older ffmpeg - an input seek in a PCM WAV lands at t x (the header's byte
rate) / (the sound's), block-aligned: libavformat's ff_pcm_read_seek read the header's - and a 2nd file whose block size agrees with
its wrong byte rate (96000 + 4 bytes for 16-bit mono) is cut on this PC's own ffmpeg, whose input seek lands at twice the time on it.
  1. THE HELPER (studio/voicecheck.py): a WAV whose header is not its sound is found - the byte rate, the block size, a missing /
     endless / too long data size (soundfile read 0 s of one) - and made clean once: the very same samples (checked), the original
     kept as <name>.orig.wav (or a name given: a podcast's); a clean WAV, an MP3 and an M4A are never touched.
  2. EVERY ARRIVAL calls it: the page's upload (app/jobs.py new_job), the desks' own recording (app/reqtool.py: Shorts Studio,
     Stickman, 3D Doc - a Head Cast video is never touched), a podcast upload (app/podcast.py: its original is original_podcast.wav,
     never podcast.*, which the stream scan picks), a new take (studio/retime.py), the console's `python -m studio.transcribe` for a
     file in the video's project folder (a file anywhere else is never changed), a Viet Documentary's narration (studio/hookdoc.py).
     The Script Reaper / Autopilot uploads are decoded from their start into a new MP3: the same MP3 as from the clean file (no call
     needed there).
  3. THE CUT (studio/slice.py): a WAV is cut by decoding, never by its header: a voice-over never made clean gives parts at 0 / 13 /
     26 s with exactly the clean file's samples - on the member's ffmpeg (before: from 0 / 26 / 52 s, the last one empty) and on
     this PC's own with the 2nd file; a clean WAV's slices are byte for byte the input seek's (measured on 30 one-minute parts of a
     30-min voice-over: +0 to 4 s in all at 24 kHz mono, +14 s at 48 kHz stereo), an MP3's and an M4A's are cut as before; each
     part's words.json names its piece (voice_cut).
  4. NEVER A SILENT WRONG-VOICE PART: a part whose voice slice is empty, far shorter than the part or another moment of the
     voice-over is refused in plain words BEFORE HyperFrames - studio.slice (any seek that lands elsewhere too), render_parts
     (STOPPED, nothing built), its build shared by Fast export and Cloud render (Fast export's card says why), the page's build
     (`python -m studio.slice`: the reason on the card), and the slices an earlier split cut before they render again:
     render_parts --only, Cloud render's reused parts (built again before anything is rented), the page pipeline's render (Resume
     cuts them again); a voice-over that cannot be read is never called "another moment". The final QC (render_parts.join_and_qc)
     compares each part's voice slice with the voice-over at its time: parts cut before the fix (their voice from twice their time)
     are caught - STOPPED, nothing joined - right parts join as before.
  5. THE REVIEW (2026-11-17): a kept original is never made clean itself (`--fix` over a folder's *.wav); a Viet Documentary's
     narration that could not be made clean (held open) is cut by decoding; "free up disk space" clears a finished video's kept
     originals (only next to their clean copy) and a re-time keeps no 2nd copy of one; the voice a part's RENDER played (its page's
     copy, kept by hf_build when the page is built again - a Fast export / Cloud build) is checked by render_parts --only and the
     final QC; the page's join (s_join) checks it too; a resumed assembly line renders its parts rendered before the fix again and
     ends a refused join on STOPPED, never DONE.
   .venv\\Scripts\\python.exe tools\\voice_header_selftest.py     -> "ALL OK (N checks)", else the failed checks (exit 1)
Everything happens in a temp folder (never projects/): the voice-overs are made here (python wave + a patched header, ffmpeg for
the MP3 / M4A, tiny 64x36 render parts); no network, no models, no render."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, glob, io, json, math, os, runpy, shutil, socket, struct, subprocess, sys, tempfile, time, warnings, wave

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
TMP = tempfile.mkdtemp(prefix="voice_header_selftest_")
PJ = os.path.join(TMP, "projects")
os.makedirs(PJ)
os.environ["YTA_APP_RUNS_PIPELINE"] = "0"                          # app.jobs: a request waits for the console (nothing runs here)
os.environ["YTA_SCRIPT_LAB"] = os.path.join(TMP, "script_lab")     # (before studio.scripter is imported: its scripts live here)
os.environ["YTA_AUTOPILOT_DIR"] = os.path.join(TMP, "autopilot")
os.environ["YTA_NO_AUTOPILOT"] = "1"
tempfile.tempdir = TMP                                             # the upload route's temp copy lands here too


def _no_net(*a, **k):
    raise RuntimeError("a network call in the voice header selftest")


socket.socket.connect = _no_net
socket.socket.connect_ex = _no_net
socket.create_connection = _no_net

import numpy as np                                                 # noqa: E402
N = {"ok": 0, "bad": 0}
real_run = subprocess.run


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)


try:
    from studio import voicecheck as VC                            # the helper (2026-11-16)
except ImportError as e:                                           # (the code before the fix: every check needing it fails)
    VC = None
    print(f"  (no studio.voicecheck: {e})")

SR = 24000


def speech(sec, seed):
    """a voice-over-like sound (int16): noise bursts at random levels with pauses, never twice the same - a slice from another
    moment never matches by chance"""
    rng = np.random.default_rng(seed)
    n = int(sec * SR)
    env = np.zeros(n, np.float32)
    i = 0
    while i < n:
        b, p = int(rng.uniform(0.12, 0.6) * SR), int(rng.uniform(0.05, 0.45) * SR)
        env[i:i + b] = rng.uniform(0.25, 1.0)
        i += b + p
    return (np.clip(rng.standard_normal(n).astype(np.float32) * 0.2 * env, -1, 1) * 32767).astype("<i2")


def write_wav(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes())
    return path


def patched(src, dst, **kw):
    """a copy of a WAV whose header was written wrong: byte_rate, block_align, data_size"""
    b = bytearray(open(src, "rb").read())
    f, d = b.index(b"fmt ") + 8, b.index(b"data") + 4
    for k, (off, fm) in {"byte_rate": (f + 8, "<I"), "block_align": (f + 12, "<H"), "data_size": (d, "<I")}.items():
        if k in kw:
            struct.pack_into(fm, b, off, kw[k])
    with open(dst, "wb") as fh:
        fh.write(bytes(b))
    return dst


def ff(*a):
    real_run(["ffmpeg", "-y", "-v", "error", *a], check=True)


def pcm(path, *seek):
    """the decoded samples of a file (s16le at its own rate / channels); seek = ffmpeg options before its -i"""
    return real_run(["ffmpeg", "-v", "error", *seek, "-i", path, "-map", "0:a:0", "-f", "s16le", "-"], capture_output=True).stdout


def header(path):
    """(the header's byte rate, the header's block size, the sound's real byte rate, its real block size) of a PCM WAV - this test's
    own reading - else None"""
    try:
        with open(path, "rb") as fh:
            b = fh.read(4096)
        i = b.index(b"fmt ") + 8
    except (OSError, ValueError):
        return None
    if b[:4] != b"RIFF" or b[8:12] != b"WAVE":
        return None
    _tag, ch, rate, br, ba, bits = struct.unpack_from("<HHIIHH", b, i)
    return br, ba, rate * ch * bits // 8, ch * bits // 8


def clean_header(path):
    h = header(path)
    return bool(h) and h[0] == h[2] and h[1] == h[3]


MISLAND = {}                                                       # a file -> how far ANY seek in it lands (x its time): section 4


def old_ffmpeg(cmd, *a, **k):
    """subprocess.run as on the member's ffmpeg: an INPUT seek (-ss before its -i) in a PCM WAV whose header's byte rate is not its
    sound's lands at t x header / sound (block-aligned, the data read there labelled t); MISLAND: any seek in that file lands at
    t x its factor (a broken seek in any format). Every other call is this PC's real ffmpeg."""
    if isinstance(cmd, (list, tuple)) and cmd and os.path.splitext(os.path.basename(str(cmd[0])))[0].lower() == "ffmpeg":
        cmd, ss = list(cmd), None
        for i, x in enumerate(list(cmd[:-1])):
            if x == "-ss":
                ss = i + 1
            elif x == "-i":
                src, h = cmd[i + 1], None
                if ss is not None and os.path.abspath(src) in MISLAND:
                    cmd[ss] = f"{float(cmd[ss]) * MISLAND[os.path.abspath(src)]:.6f}"
                elif ss is not None:
                    h = header(src)
                if h and h[0] != h[2]:
                    cmd[ss] = f"{math.ceil(float(cmd[ss]) * h[0] / h[1]) * h[1] / h[2]:.6f}"
                ss = None
    return real_run(cmd, *a, **k)


def folder(name):
    d = os.path.join(TMP, name)
    os.makedirs(d, exist_ok=True)
    return d


def copy_to(d, name, src):
    p = os.path.join(folder(d), name)
    shutil.copyfile(src, p)
    return p


def only(d):
    return sorted(os.listdir(d))


V0 = speech(40, 7)
CLEAN = write_wav(os.path.join(TMP, "clean.wav"), V0)
BAD = patched(CLEAN, os.path.join(TMP, "bad.wav"), byte_rate=96000)  # the member's file: 96000 in its header, 48000 in its sound
MP3 = os.path.join(TMP, "clean.mp3"); ff("-i", CLEAN, "-c:a", "libmp3lame", "-b:a", "128k", MP3)
M4A = os.path.join(TMP, "clean.m4a"); ff("-i", CLEAN, "-c:a", "aac", "-b:a", "128k", M4A)
REF = pcm(CLEAN)
ok(len(REF) == 2 * 40 * SR and pcm(BAD) == REF and header(BAD) == (96000, 2, 48000, 2),
   "the fixtures: a 40 s voice-over (24 kHz mono) and a copy with the member's header (byte rate 96000, block 2) decode to the same "
   "samples from their start")
BAD2 = patched(CLEAN, os.path.join(TMP, "bad2.wav"), byte_rate=96000, block_align=4)   # its block size agrees with its wrong byte rate
AT13 = REF[2 * 13 * SR:2 * 14 * SR]
ok(pcm(BAD2) == REF and pcm(BAD2, "-ss", "13")[:2 * SR] == REF[2 * 26 * SR:2 * 27 * SR] and pcm(BAD2, "-ss", "13")[:2 * SR] != AT13,
   "  ... and a copy whose block size agrees with that byte rate (96000, 4): the same samples from its start, but THIS PC's own "
   "ffmpeg seeks it to twice the time (-ss 13 before -i plays from 26 s)")

# ============================================================================================== 1. the helper
print("1. the helper (studio/voicecheck.py): a WAV whose header is not its sound is found and made clean once - the same samples, "
      "the original kept:", flush=True)
try:
    why = VC.problem(BAD)
    ok(VC.problem(CLEAN) is None and bool(why) and "96000" in why and "48000" in why,
       f"the member's header is found, a clean WAV's is not: {why}")
    v1 = copy_to("h1", "voice.wav", BAD)
    said = []
    got = VC.make_clean(v1, say=said.append)
    orig = os.path.join(TMP, "h1", "voice.orig.wav")
    ok(got == v1 and clean_header(v1) and VC.problem(v1) is None, "made clean under its own name (voice.wav): its header says 48000")
    ok(os.path.isfile(orig) and open(orig, "rb").read() == open(BAD, "rb").read(), "the original is kept as voice.orig.wav, byte for byte")
    ok(pcm(v1) == REF, "the very same samples: voice.wav decodes exactly as the original (and the clean file)")
    ok(len(said) == 1 and "voice.orig.wav" in said[0] and "96000" in said[0], f"one plain line says what was done: {said[:1]}")
    mt = os.path.getmtime(v1)
    ok(VC.make_clean(v1, say=said.append) == v1 and os.path.getmtime(v1) == mt and len(said) == 1 and only(folder("h1")) ==
       ["voice.orig.wav", "voice.wav"], "a 2nd look at the clean file changes nothing (no 2nd copy, no line)")
    v2 = copy_to("h1b", "podcast.wav", BAD)
    VC.make_clean(v2, say=lambda m: None, orig="original_podcast.wav")
    ok(only(folder("h1b")) == ["original_podcast.wav", "podcast.wav"] and clean_header(v2) and pcm(v2) == REF
       and open(os.path.join(TMP, "h1b", "original_podcast.wav"), "rb").read() == open(BAD, "rb").read(),
       "orig=: the original is kept under the name given (a podcast's original_podcast.wav: never a podcast.* the scans glob)")
except Exception as e:                                             # noqa: BLE001
    ok(False, f"the helper on the member's WAV: {type(e).__name__}: {e}")
try:
    import soundfile as sf
except Exception:                                                  # noqa: BLE001
    sf = None
for what, kw in (("no data size (0 - a recorder that never finished its header: soundfile read 0 s of it)", {"data_size": 0}),
                 ("data size 0xFFFFFFFF (a streamed recording)", {"data_size": 0xFFFFFFFF}),
                 ("a data size past the end of the file (cut short)", {"data_size": 3 * 2 * 40 * SR}),
                 ("a wrong block size (4 bytes for 16-bit mono)", {"block_align": 4}),
                 ("a byte rate and a block size that agree with each other, not with the sound (96000, 4: this PC's ffmpeg seeks it to "
                  "twice the time)", {"byte_rate": 96000, "block_align": 4})):
    try:
        p = copy_to(f"h_{len(os.listdir(TMP))}", "voice.wav", patched(CLEAN, os.path.join(TMP, "lie.wav"), **kw))
        found = VC.problem(p)
        VC.make_clean(p, say=lambda m: None)
        dur = sf.info(p).duration if sf else 40.0
        ok(bool(found) and VC.problem(p) is None and pcm(p) == REF and abs(dur - 40) < 1e-3 and os.path.isfile(p[:-4] + ".orig.wav"),
           f"{what}: found ({found}) and made clean - the same samples, soundfile reads {dur:.1f} s")
    except Exception as e:                                         # noqa: BLE001
        ok(False, f"{what}: {type(e).__name__}: {e}")
for what, src in (("a clean WAV", CLEAN), ("an MP3", MP3), ("an M4A", M4A)):
    try:
        p = copy_to(f"keep_{os.path.splitext(src)[1][1:]}", "voice" + os.path.splitext(src)[1], src)
        b0, m0, said = open(p, "rb").read(), os.path.getmtime(p), []
        r = VC.make_clean(p, say=said.append)
        ok(r == p and VC.problem(p) is None and open(p, "rb").read() == b0 and os.path.getmtime(p) == m0 and not said
           and only(os.path.dirname(p)) == [os.path.basename(p)], f"{what}: never touched (no copy, no .orig, nothing said)")
    except Exception as e:                                         # noqa: BLE001
        ok(False, f"{what}: {type(e).__name__}: {e}")

# ============================================================================================== 2. every arrival
print("2. every arrival of a voice-over calls it:", flush=True)


def arrived(path, what, orig=None):
    """the member's WAV arrived at `path`: clean, its original kept next to it (as <name>.orig<ext> or `orig`), the same samples"""
    o = os.path.join(os.path.dirname(path), orig or os.path.splitext(os.path.basename(path))[0] + ".orig" + os.path.splitext(path)[1])
    good = os.path.isfile(path) and clean_header(path) and os.path.isfile(o) and open(o, "rb").read() == open(BAD, "rb").read() \
        and pcm(path) == REF
    ok(good, f"{what}: {os.path.relpath(path, TMP)} is clean, its original kept as {os.path.basename(o)}, the same samples")


try:
    from app import jobs
    jobs.PROJ = PJ
    with contextlib.redirect_stdout(io.StringIO()):
        j = jobs.new_job("Header test", "My voice.wav", open(BAD, "rb").read(), {"accent": "#F5A524", "captions": False, "format": "long",
                                                                                 "voice": "", "rules": [], "sfx": True})
    arrived(os.path.join(jobs.pdir(j), "voice.wav"), "the page's upload (app/jobs.py new_job)")
    ok(abs(float(j.get("audio_seconds") or 0) - 40) < 0.01, f"  ... its length is read from the clean file: {j.get('audio_seconds')} s")
except Exception as e:                                             # noqa: BLE001
    ok(False, f"the page's upload: {type(e).__name__}: {e}")
try:
    from app import reqtool as R, shorts_req as SRQ, stickman_req as SQ, doc3d_req as DQ, headcast as HC
    R.PROJ = PJ
    own = {"voice": "own", "own_audio": "audio/own_voice.wav"}
    put = lambda src: (lambda p: shutil.copyfile(src, p))         # noqa: E731 - werkzeug's save(path)
    for what, mk in (("Shorts Studio's own voice-over (app/reqtool.py)",
                      lambda: SRQ.new_request("fact", "own", dict(own), [("audio/own_voice.wav", put(BAD))])),
                     ("Stickman Studio's", lambda: SQ.new_request("own", dict(own, aspect="9:16", look="classic"),
                                                                  [("audio/own_voice.wav", put(BAD))])),
                     ("3D Doc Studio's", lambda: DQ.new_request("own", dict(own, look="casefile", length="test"),
                                                                [("audio/own_voice.wav", put(BAD))]))):
        j = mk()
        arrived(os.path.join(PJ, j["slug"], "audio", "own_voice.wav"), what)
    vid = os.path.join(TMP, "talk.mp4")
    ff("-f", "lavfi", "-i", "testsrc=size=64x36:rate=30:duration=2", "-f", "lavfi", "-i", "sine=d=2", "-c:v", "libx264", "-preset",
       "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", vid)
    j = HC.new_request("talk", "talk.mp4", put(vid), {"style": "gadzhi"})
    raw = os.path.join(PJ, j["slug"], "raw.mp4")
    ok(open(raw, "rb").read() == open(vid, "rb").read() and not [f for f in os.listdir(os.path.dirname(raw)) if ".orig" in f],
       "a Head Cast talking-head video (its voice inside an MP4): never touched")
except Exception as e:                                             # noqa: BLE001
    ok(False, f"the desks' own voice-over: {type(e).__name__}: {e}")
try:
    from app import podcast as PC
    PC.PROJ = PJ
    j = PC.new_request("Pod", "episode.wav", lambda p: shutil.copyfile(BAD, p), {"intro": True, "shorts": 1})
    arrived(os.path.join(PJ, j["slug"], "podcast.wav"), "a podcast upload (app/podcast.py)", orig="original_podcast.wav")
    from studio import clipper as CL, streamclips as STC
    keep_cl = CL.PROJ
    CL.PROJ = PJ
    try:
        scan = STC._src_for_scan(j["slug"])
    finally:
        CL.PROJ = keep_cl
    ok(os.path.basename(scan[0]) == "podcast.wav" and [os.path.basename(f) for f in glob.glob(os.path.join(PJ, j["slug"], "podcast.*"))]
       == ["podcast.wav"], f"  ... the stream scan (studio/streamclips.py) reads the clean podcast.wav - the original is no podcast.* ({scan})")
except Exception as e:                                             # noqa: BLE001
    ok(False, f"a podcast upload: {type(e).__name__}: {e}")
WORDS = [{"w": f"w{i}", "s": round(i * 0.5, 2), "e": round(i * 0.5 + 0.3, 2)} for i in range(79)]
try:
    from studio import retime as RT
    import studio.transcribe as TR
    slug = "_vhst_retime"
    pr = os.path.join(PJ, slug)
    os.makedirs(pr)
    shutil.copyfile(MP3, os.path.join(pr, "voice.mp3"))            # the old take
    json.dump({"audio": os.path.join(pr, "voice.mp3"), "duration": 39.6, "words": WORDS}, open(os.path.join(pr, "words.json"), "w"))
    json.dump({"shots": [{"id": 1, "kind": "video", "start": 0.0}, {"id": 2, "kind": "video", "start": 20.0}]},
              open(os.path.join(pr, "plan.json"), "w"))
    seen, keep_tr = {}, TR.transcribe

    def fake_transcribe(audio, s):                                 # (WhisperX never runs here: the take's words are the same)
        seen.update(audio=audio, clean=clean_header(audio), same=pcm(audio) == REF,
                    orig=os.path.isfile(os.path.join(os.path.dirname(audio), "voice.orig.wav")))
        json.dump({"audio": os.path.abspath(audio), "duration": 39.6, "words": WORDS},
                  open(os.path.join("projects", s, "words.json"), "w"))
        return os.path.join("projects", s, "words.json")
    TR.transcribe = fake_transcribe
    os.chdir(TMP)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            RT.retime(slug, copy_to("take2", "new take.wav", BAD))
    finally:
        TR.transcribe = keep_tr
        os.chdir(ROOT)
    ok(seen.get("clean") and seen.get("orig") and seen.get("same") and os.path.basename(seen.get("audio", "")) == "voice.wav",
       f"a new take (studio/retime.py): voice.wav is made clean (voice.orig.wav kept) BEFORE it is transcribed ({seen})")
except Exception as e:                                             # noqa: BLE001
    ok(False, f"a new take: {type(e).__name__}: {e}")
def run_main(mod, *argv, cwd=None):
    """`python -m <mod> <argv>` in this process (cwd: TMP) -> what it printed"""
    keep_argv, buf = sys.argv, io.StringIO()
    sys.argv = [os.path.join(ROOT, *mod.split(".")) + ".py", *argv]
    os.chdir(cwd or TMP)
    try:
        with contextlib.redirect_stdout(buf), warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)          # (the module is imported above: runpy says so)
            runpy.run_module(mod, run_name="__main__")
    finally:
        sys.argv = keep_argv
        os.chdir(ROOT)
    return buf.getvalue()


try:
    slug = "_vhst_console"
    os.makedirs(os.path.join(PJ, slug))
    json.dump({"audio": "x", "duration": 39.6, "words": WORDS}, open(os.path.join(PJ, slug, "words.json"), "w"))   # (transcribed before)
    p = copy_to(os.path.join("projects", slug), "voice.wav", BAD)
    run_main("studio.transcribe", p, slug)
    arrived(p, "the console's `python -m studio.transcribe <audio> <slug>` - a file in the video's project folder")
    p = copy_to("console", "my take.wav", BAD)                      # (2026-11-17 review: the member's own file, e.g. on their Desktop)
    said = run_main("studio.transcribe", p, slug)
    ok(open(p, "rb").read() == open(BAD, "rb").read() and only(folder("console")) == ["my take.wav"] and "left as it is" in said,
       f"  ... a file anywhere else on the PC (the member's Desktop, a synced folder) is never changed - no copy, no .orig next to it, "
       f"one line says so: {said.strip()[:200]}")
except Exception as e:                                             # noqa: BLE001
    ok(False, f"the console's transcribe: {type(e).__name__}: {e}")
try:
    from studio import hookdoc as HD
    keep_root = HD.ROOT
    HD.ROOT = TMP
    slug = "_vhst_hookdoc"
    vo = copy_to(os.path.join("projects", slug, "in"), "vo.wav", BAD)
    json.dump({"vo": "in/vo.wav", "edit": [["vo", 0.0, 4.0], ["vo", 20.0, 24.0]], "shots": []},
              open(os.path.join(PJ, slug, "edit.json"), "w"))
    try:
        subprocess.run = old_ffmpeg
        with contextlib.redirect_stdout(io.StringIO()):
            HD.Project(slug).master(os.path.join(TMP, "hookdoc_master.mp3"))
    finally:
        subprocess.run = real_run
        HD.ROOT = keep_root
    arrived(vo, "a Viet Documentary's narration (studio/hookdoc.py: its pieces are cut from it)")
except Exception as e:                                             # noqa: BLE001
    ok(False, f"a Viet Documentary's narration: {type(e).__name__}: {e}")
try:
    from flask import Flask
    from studio import scripter as SC
    from app import scripts_api as SA
    fl = Flask(__name__)
    fl.register_blueprint(SA.bp)
    C, mp3s = fl.test_client(), []
    for sid, src in (("vhbad", BAD), ("vhclean", CLEAN)):
        os.makedirs(SC.D("scripts", sid), exist_ok=True)
        with open(src, "rb") as fh:
            r = C.post(f"/api/scripts/script/{sid}/upload", data={"audio": (fh, "my voice.wav")}, content_type="multipart/form-data")
        mp3s.append(open(SC.D("scripts", sid, "voice.mp3"), "rb").read() if r.status_code == 200 else b"")
    ok(mp3s[0] and mp3s[0] == mp3s[1], "the Script Reaper upload (and Autopilot's own voice-over, the same conversion) decodes the file from "
       "its start into a new MP3: byte for byte the MP3 of the clean file - nothing left to make clean")
except Exception as e:                                             # noqa: BLE001
    ok(False, f"the Script Reaper upload: {type(e).__name__}: {e}")

# ============================================================================================== 3. the cut
print("3. the cut (studio/slice.py): a WAV is cut by decoding - right whatever its header says:", flush=True)
from studio import slice as SL                                     # noqa: E402
STARTS = [0.0, 6.5, 13.0, 19.5, 26.0, 33.0]
CUTS = [0.0, 13.0, 26.0, 40.0]                                     # parts at 0 / 13 / 26 s: past the middle = past the end at 2x


def project(slug, voice_src, starts=STARTS, name="voice.wav", total=40.0):
    pr = os.path.join(PJ, slug)
    shutil.rmtree(pr, ignore_errors=True)
    os.makedirs(os.path.join(pr, "media"))
    v = os.path.join(pr, name)
    shutil.copyfile(voice_src, v)
    json.dump({"shots": [{"id": i + 1, "kind": "video", "start": s} for i, s in enumerate(starts)]}, open(os.path.join(pr, "plan.json"), "w"))
    json.dump({str(i + 1): {"file": f"media/shot_{i + 1}.mp4", "kind": "video"} for i in range(len(starts))},
              open(os.path.join(pr, "sources.json"), "w"))
    json.dump({"audio": v, "duration": round(total - 0.4, 3), "words": WORDS}, open(os.path.join(pr, "words.json"), "w"))
    return pr


def cut(slug, cuts=CUTS, member=True):
    """studio.slice's cut of the project (on the member's ffmpeg) -> its parts' voice slices"""
    os.chdir(TMP)
    subprocess.run = old_ffmpeg if member else real_run
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            SL.slice_project(slug, len(cuts) - 1, list(cuts))
    finally:
        subprocess.run = real_run
        os.chdir(ROOT)
    return [os.path.join(PJ, f"{slug}_p{k}", "voice_part.mp3") for k in range(1, len(cuts))]


def old_cut(src, cuts=CUTS, tag="ref"):
    """the slices the input seek makes with this PC's ffmpeg (slice.py's cut before the fix)"""
    out = []
    for k, (t0, t1) in enumerate(zip(cuts, cuts[1:]), 1):
        out.append(os.path.join(TMP, f"{tag}_{k}.mp3"))
        ff("-ss", f"{t0:.3f}", "-t", f"{t1 - t0:.3f}", "-i", src, "-c:a", "libmp3lame", "-b:a", "160k", out[-1])
    return out


try:
    project("_vhst_clean", CLEAN)
    project("_vhst_bad", BAD)
    good = cut("_vhst_clean")
    try:
        badp = cut("_vhst_bad")
    except Exception as e:                                         # noqa: BLE001 - (refused: its slices are compared below)
        print(f"    ({type(e).__name__}: {e})")
        badp = [os.path.join(PJ, f"_vhst_bad_p{k}", "voice_part.mp3") for k in (1, 2, 3)]
    same = [os.path.isfile(a) and len(pcm(a)) > 0 and pcm(a) == pcm(b) for a, b in zip(badp, good)]
    ok(all(same), f"the member's WAV never made clean, cut on the member's ffmpeg: the parts at 0 / 13 / 26 s hold exactly the clean "
       f"file's samples ({same} - they came from 0 / 26 / 52 s, the last one empty)")
    project("_vhst_bad2", BAD2)
    try:
        bad2 = cut("_vhst_bad2", member=False)                     # (no stand-in: this PC's own ffmpeg)
    except Exception as e:                                         # noqa: BLE001 - (refused: its slices are compared below)
        print(f"    ({type(e).__name__}: {e})")
        bad2 = [os.path.join(PJ, f"_vhst_bad2_p{k}", "voice_part.mp3") for k in (1, 2, 3)]
    same2 = [os.path.isfile(a) and len(pcm(a)) > 0 and pcm(a) == pcm(b) for a, b in zip(bad2, good)]
    ok(all(same2), f"the 2nd file (byte rate 96000, block 4) never made clean, cut on THIS PC's own ffmpeg: the parts at 0 / 13 / 26 s "
       f"hold exactly the clean file's samples ({same2} - an input seek took them from 0 / 26 / 52 s)")
    ref = old_cut(CLEAN)
    ok(all(open(a, "rb").read() == open(b, "rb").read() for a, b in zip(good, ref)),
       "a clean WAV: its slices are byte for byte what the input seek made before (the decoding cut, measured on 30 one-minute "
       "parts of a 30-min voice-over: +0 to 4 s in all at 24 kHz mono, +14 s at 48 kHz stereo)")
    vc = [(json.load(open(os.path.join(PJ, f"_vhst_clean_p{k}", "words.json"), encoding="utf-8")) or {}).get("voice_cut") for k in (1, 2, 3)]
    ok(vc == [[0.0, 13.0], [13.0, 26.0], [26.0, 40.0]], f"each part's words.json names the piece of the voice-over it holds: voice_cut {vc}")
except Exception as e:                                             # noqa: BLE001
    ok(False, f"the cut of a WAV: {type(e).__name__}: {e}")
for what, src in (("an MP3", MP3), ("an M4A", M4A)):
    try:
        ext = os.path.splitext(src)[1]
        project(f"_vhst{ext[1:]}", src, name="voice" + ext)
        got = cut(f"_vhst{ext[1:]}", member=False)
        ref = old_cut(src, tag=ext[1:])
        ok(all(open(a, "rb").read() == open(b, "rb").read() for a, b in zip(got, ref)) and not os.path.exists(
            os.path.join(PJ, f"_vhst{ext[1:]}", "voice.orig" + ext)), f"{what}: cut exactly as before (the same slices, nothing made clean)")
    except Exception as e:                                         # noqa: BLE001
        ok(False, f"{what}: {type(e).__name__}: {e}")

# ============================================================================================== 4. never a silent wrong-voice part
print("4. a part whose voice slice is empty, short or another moment is refused before HyperFrames; the final QC compares them:",
      flush=True)
SHORT = write_wav(os.path.join(TMP, "short.wav"), V0[:20 * SR])   # the voice-over FILE holds 20 s, its words go to 39.6 s
try:
    project("_vhst_short", SHORT)
    try:
        cut("_vhst_short", member=False)
        ok(False, "a voice-over file shorter than its words: refused (it was cut: parts 2-3 got a short / an empty voice slice)")
    except Exception as e:                                         # noqa: BLE001
        m = str(e)
        ok(type(e).__name__ == "VoiceSliceError" and "part 2" in m and "part 3" in m and "nothing was rendered" in m and "20.0 s" in m,
           f"studio.slice refuses a part with an empty / far too short voice slice, in plain words: {m}")
except Exception as e:                                             # noqa: BLE001
    ok(False, f"the short voice-over: {type(e).__name__}: {e}")
from studio import render_parts as RP, progress as PRG, renderdoctor as RD   # noqa: E402
try:
    calls = []
    keep = (RP.ROOT, RP._build_each, RP._render, RP.sweep_tmp, RP.join_and_qc, PRG.set)
    RP.ROOT = TMP
    RP._build_each = lambda *a, **k: calls.append(("BUILT", 0, ""))
    RP._render = lambda slug, k, *a, **kw: calls.append(("RENDERED", k, "")) or (k, False, 0.0)
    RP.sweep_tmp = lambda *a, **k: (0, 0)
    RP.join_and_qc = lambda *a, **k: calls.append(("JOINED", 0, "")) or True
    PRG.set = lambda s, step, pct, detail="", quiet=False: calls.append((step, int(pct), detail))
    os.chdir(TMP)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            r = RP.run("_vhst_short", parts=3)
    finally:
        RP.ROOT, RP._build_each, RP._render, RP.sweep_tmp, RP.join_and_qc, PRG.set = keep
        os.chdir(ROOT)
    lg = open(os.path.join(PJ, "_vhst_short", "render.log"), encoding="utf-8").read()
    ok(r is False and "STOPPED" in lg and "part 3" in lg and not [c for c in calls if c[0] in ("BUILT", "RENDERED", "JOINED")],
       f"render_parts: STOPPED before any build or render - render.log: {lg.strip()[-260:]}")
    ok(any(c[0] == "build" and c[2].startswith("STOPPED") for c in calls), f"  ... and the progress card says so: "
       f"{next((c for c in calls if c[2].startswith('STOPPED')), None)}")
except Exception as e:                                             # noqa: BLE001
    ok(False, f"render_parts on the short voice-over: {type(e).__name__}: {e}")
try:
    built = []
    keep = (RP.ROOT, RP._build_each)
    RP.ROOT, RP._build_each = TMP, (lambda *a, **k: built.append(a))
    os.chdir(TMP)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            RP.build_parts("_vhst_short", 3, report=False)
        ok(False, "the build Fast export and Cloud render share (render_parts.build_parts): refused")
    except Exception as e:                                         # noqa: BLE001
        ok(type(e).__name__ == "VoiceSliceError" and not built, f"the build Fast export and Cloud render share (render_parts.build_parts) "
           f"refuses before any page is built: {type(e).__name__}")
    finally:
        RP.ROOT, RP._build_each = keep
        os.chdir(ROOT)
    src_fx = open(os.path.join(ROOT, "studio", "fastexport.py"), encoding="utf-8").read()
    src_cl = open(os.path.join(ROOT, "studio", "cloud.py"), encoding="utf-8").read()
    ok("RP.build_parts(slug, parts" in src_fx and "RP.build_parts(slug, parts" in src_cl, "  (Fast export's and Cloud render's build is it)")   # (cloud.py passes videos= since 2026-11-18)
except Exception as e:                                             # noqa: BLE001
    ok(False, f"the shared build: {type(e).__name__}: {e}")
try:
    from studio import fastexport as FE
    built, keep = [], (FE.ROOT, FE.PROJ, FE.readiness, RP.ROOT, RP._build_each)
    FE.ROOT, FE.PROJ, RP.ROOT = TMP, PJ, TMP
    FE.readiness = lambda slug, force=False, auto_sound=False: (True, [], {})   # (an edit that is ready: its voice-over refuses it)
    RP._build_each = lambda *a, **k: built.append(a)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            FE.run("_vhst_short", parts=3, quiet=True)
        ok(False, "Fast export: refused before any page is built")
    except Exception as e:                                         # noqa: BLE001
        st = json.load(open(os.path.join(PJ, "_vhst_short", "out", "fast", "state.json"), encoding="utf-8"))
        ok(isinstance(e, FE.FastExportError) and "part 3" in str(e) and not built and st.get("state") == "error"
           and "part 3" in str(st.get("error")), f"Fast export: refused before any page is built, its card says why: {str(st.get('error'))[:160]}")
    finally:
        FE.ROOT, FE.PROJ, FE.readiness, RP.ROOT, RP._build_each = keep
        os.chdir(ROOT)
except Exception as e:                                             # noqa: BLE001
    ok(False, f"Fast export: {type(e).__name__}: {e}")
try:
    from studio import cloud as CLD
    built, keep = [], (CLD.PROJ, RP.ROOT, RP._build_each, PRG.set)
    CLD.PROJ, RP.ROOT, PRG.set = PJ, TMP, (lambda *a, **k: None)
    RP._build_each = lambda *a, **k: built.append(a)
    os.chdir(TMP)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            CLD.Run("_vhst_short").build()                         # (no earlier cloud run: it builds)
        ok(False, "Cloud render: refused before anything is rented")
    except Exception as e:                                         # noqa: BLE001
        ok(isinstance(e, CLD.Refused) and "part 1 (0.0-40.0 s) gets 20.0 s of voice for 40.0 s" in str(e)   # (its 6 shots: 1 part)
           and "nothing was rendered" in str(e) and not built,
           f"Cloud render: refused before any page is built or anything is rented (Refused - its card says \"Not started: ...\"): "
           f"{type(e).__name__}: {str(e)[:150]}")
    finally:
        CLD.PROJ, RP.ROOT, RP._build_each, PRG.set = keep
        os.chdir(ROOT)
except Exception as e:                                             # noqa: BLE001
    ok(False, f"Cloud render: {type(e).__name__}: {e}")
try:
    env = dict(os.environ, PYTHONPATH=ROOT, PYTHONIOENCODING="utf-8")
    r = real_run([sys.executable, "-m", "studio.slice", "_vhst_short", "3"], cwd=TMP, capture_output=True, text=True, errors="replace", env=env)
    stop = next((x for x in r.stdout.splitlines() if x.startswith("[slice] STOPPED:")), "")
    ok(r.returncode != 0 and "part 3" in stop and "Traceback" not in r.stderr,
       f"the page's build (python -m studio.slice): exit {r.returncode}, one plain line: {stop[:220]}")
    from app import jobs
    jobs.PROJ = PJ
    keep = (jobs.run_proc, jobs.PART_CLIPS)
    ran = []

    def fake_run_proc(j, args, cwd=None, poll=None, interval=3.0, filt=None, step=None):
        if "studio.slice" in args:                                 # the real one, on the temp projects folder
            p = real_run(args, cwd=TMP, capture_output=True, text=True, errors="replace", env=env)
            for x in p.stdout.splitlines():
                if filt is None or filt(x):
                    jobs.log(j, x[:300])
            return p.returncode
        ran.append(args)
        return 0
    jobs.run_proc, jobs.PART_CLIPS = fake_run_proc, 2              # 6 shots -> 3 parts
    j = {"id": "vhst0001", "slug": "_vhst_short", "title": "t", "status": "running", "stage": "build", "options": {},
         "stages": {k: {"label": l, "status": "pending", "pct": 0, "detail": ""} for k, l in jobs.STAGES}}
    try:
        jobs.s_build(j)
        ok(False, "the page's build stage (app/jobs.py s_build): stops with the reason")
    except Exception as e:                                         # noqa: BLE001
        ok(isinstance(e, RuntimeError) and "part 3" in str(e) and not any("studio.hf_build" in a for a in ran),   # (no text cards:
           f"the page's build stage stops with the reason on the card "   # its fill step runs first - no page is built)
           f"(no scene built): {str(e)[:200]}")
    finally:
        jobs.run_proc, jobs.PART_CLIPS = keep
except Exception as e:                                             # noqa: BLE001
    ok(False, f"the page's build: {type(e).__name__}: {e}")
try:
    project("_vhst_misland", MP3, name="voice.mp3")
    MISLAND[os.path.abspath(os.path.join(PJ, "_vhst_misland", "voice.mp3"))] = 2.0
    try:
        cut("_vhst_misland")
        ok(False, "any seek that lands elsewhere (here: an MP3 whose seeks land at twice their time): refused before HyperFrames")
    except Exception as e:                                         # noqa: BLE001
        m = str(e)
        ok(type(e).__name__ == "VoiceSliceError" and "part 2" in m and "another moment" in m and "part 1 " not in m,
           f"any seek that lands elsewhere (an MP3 whose seeks land at twice their time) is refused - the right part 1 is not named: {m[:260]}")
except Exception as e:                                             # noqa: BLE001
    ok(False, f"a seek that lands elsewhere: {type(e).__name__}: {e}")

QCUTS = [0.0, 8.0, 16.0, 40.0]                                     # parts 2 and 3 cut from 16 / 32 s: a wrong one and a short one
QSTARTS = [0.0, 4.0, 8.0, 12.0, 16.0, 28.0]


def rendered(slug):
    """each part 'rendered' as HyperFrames does: its frames (64x36) with its voice slice under them"""
    for k in range(1, len(QCUTS)):
        pk = os.path.join(PJ, f"{slug}_p{k}")
        d = float(json.load(open(os.path.join(pk, "words.json"), encoding="utf-8"))["duration"]) + 0.4
        os.makedirs(os.path.join(pk, "out"), exist_ok=True)
        ff("-f", "lavfi", "-i", "testsrc=size=64x36:rate=30", "-i", os.path.join(pk, "voice_part.mp3"), "-filter_complex",
           f"[1:a]apad=whole_dur={d:.3f},atrim=0:{d:.3f}[a]", "-map", "0:v", "-map", "[a]", "-frames:v", str(math.ceil(d * 30 - 1e-6)),
           "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", os.path.join(pk, "out", "part.mp4"))


def qc(slug):
    calls, keep = [], (PRG.set, RD.fix, RD.summary, RP.ROOT)
    PRG.set = lambda s, step, pct, detail="", quiet=False: calls.append((step, int(pct), detail))
    RD.fix = lambda s, rounds=2: {"issues": [], "counts": {}}
    RD.summary = lambda rep: "[doctor] (stand-in)"
    RP.ROOT = TMP
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            r = RP.join_and_qc(slug, 3, None)
    finally:
        PRG.set, RD.fix, RD.summary, RP.ROOT = keep
    lg = open(os.path.join(PJ, slug, "render.log"), encoding="utf-8").read() if os.path.isfile(os.path.join(PJ, slug, "render.log")) else ""
    return r, lg, calls


try:
    project("_vhst_qc_ok", CLEAN, QSTARTS)
    cut("_vhst_qc_ok", QCUTS, member=False)
    rendered("_vhst_qc_ok")
    r, lg, calls = qc("_vhst_qc_ok")
    end = [c for c in calls if c[0] == "qc"][-1:] or [("-", 0, "")]
    ok(r is True and " JOINED " in lg and end[0][:2] == ("qc", 100), f"right voice slices: joined and clean as before ({end[0]})")
    project("_vhst_qc_bad", CLEAN, QSTARTS)
    cut("_vhst_qc_bad", QCUTS, member=False)
    for k, t0, t1 in ((2, 8.0, 16.0), (3, 16.0, 40.0)):            # cut before the fix on the member's ffmpeg: from twice their time
        pk = os.path.join(PJ, f"_vhst_qc_bad_p{k}")
        ff("-ss", f"{2 * t0:.3f}", "-t", f"{t1 - t0:.3f}", "-i", CLEAN, "-c:a", "libmp3lame", "-b:a", "160k", os.path.join(pk, "voice_part.mp3"))
    for k in (1, 2, 3):                                            # (parts sliced before the fix: no voice_cut - found from their plan)
        wp = os.path.join(PJ, f"_vhst_qc_bad_p{k}", "words.json")
        w = json.load(open(wp, encoding="utf-8"))
        w.pop("voice_cut", None)
        json.dump(w, open(wp, "w", encoding="utf-8"))
    rendered("_vhst_qc_bad")
    r, lg, calls = qc("_vhst_qc_bad")
    stop = next((x for x in lg.splitlines() if "STOPPED" in x), "")
    ok(r is False and "part 2" in stop and "part 3" in stop and "part 1 " not in stop and " JOINED " not in lg
       and not os.path.exists(os.path.join(PJ, "_vhst_qc_bad", "out", "_vhst_qc_bad.mp4")),
       f"parts cut before the fix (their voice from twice their time: one wrong, one short): the final QC stops, nothing joined: {stop[:300]}")
    end = [c for c in calls if c[0] == "qc"][-1:] or [("-", 0, "")]
    ok(end[0][1] < 100 and end[0][2].startswith("STOPPED"), f"  ... the progress card says STOPPED: {end[0]}")
except Exception as e:                                             # noqa: BLE001
    ok(False, f"the final QC: {type(e).__name__}: {e}")

# the slices an earlier split cut, rendered again WITHOUT a new split: checked before HyperFrames / before anything is rented
OS = "_vhst_only"                                                  # its part 2 (8-16 s) holds 16-24 s: cut before the fix
try:
    project(OS, CLEAN, QSTARTS)
    cut(OS, QCUTS, member=False)
    ff("-ss", "16.000", "-t", "8.000", "-i", CLEAN, "-c:a", "libmp3lame", "-b:a", "160k", os.path.join(PJ, f"{OS}_p2", "voice_part.mp3"))
    calls = []
    keep = (RP.ROOT, RP._refresh_parts, RP._render, RP.sweep_tmp, RP.join_and_qc, PRG.set)
    RP.ROOT, RP._refresh_parts, RP.sweep_tmp = TMP, (lambda *a, **k: True), (lambda *a, **k: (0, 0))
    RP._render = lambda slug, k, *a, **kw: calls.append(("RENDERED", k, "")) or (k, True, 0.0)
    RP.join_and_qc = lambda *a, **k: calls.append(("JOINED", 0, "")) or True
    PRG.set = lambda s, step, pct, detail="", quiet=False: calls.append((step, int(pct), detail))
    os.chdir(TMP)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            r = RP.run(OS, only=[3])
    finally:
        RP.ROOT, RP._refresh_parts, RP._render, RP.sweep_tmp, RP.join_and_qc, PRG.set = keep
        os.chdir(ROOT)
    lg = open(os.path.join(PJ, OS, "render.log"), encoding="utf-8").read() if os.path.isfile(os.path.join(PJ, OS, "render.log")) else ""
    stop = next((x for x in lg.splitlines() if "STOPPED" in x), "")
    ok(r is False and "part 2" in stop and "another moment" in stop and "nothing was rendered" in stop and "part 1 " not in stop
       and not [c for c in calls if c[0] in ("RENDERED", "JOINED")] and any(c[2].startswith("STOPPED") for c in calls),
       f"render_parts --only 3 next to a part 2 that holds another moment (its words.json names its piece): STOPPED before "
       f"HyperFrames, nothing rendered: {stop[:240]}")
except Exception as e:                                             # noqa: BLE001
    ok(False, f"render_parts --only: {type(e).__name__}: {e}")
try:
    from studio import cloud as CLD, cloudpack as CPK
    built, said = [], []
    keep = (CLD.PROJ, RP.ROOT, CLD._build, CPK.pack, CLD.say, PRG.set, os.environ.pop("YTA_CLOUD_TEST_PREBUILT", None))
    CLD.PROJ, RP.ROOT = PJ, TMP
    CPK.pack = lambda s, n: {"parts": {k: {"sig": f"s{k}", "frames": 240, "bytes": 1000} for k in (1, 2, 3)}, "bytes": 3000, "unique": ["x"]}
    CLD._build = lambda s, n, videos=None: built.append(s) or 3   # (build() passes videos= since the CPU box round 2)
    CLD.say = lambda *a: said.append(" ".join(str(x) for x in a))
    PRG.set = lambda *a, **k: None
    try:
        CLD._put(CLD.run_path(OS), {"inputs": CLD.inputs_sig(OS), "parts_n": 3,       # a cloud run built + packed these parts before
                                    "parts": {str(k): {"sig": f"s{k}", "state": "packed"} for k in (1, 2, 3)}})
        CLD.Run(OS).build()
        wrong = list(built)
        ff("-ss", "8.000", "-t", "8.000", "-i", CLEAN, "-c:a", "libmp3lame", "-b:a", "160k", os.path.join(PJ, f"{OS}_p2", "voice_part.mp3"))
        CLD.Run(OS).build()                                        # (its part 2 cut right now)
    finally:
        CLD.PROJ, RP.ROOT, CLD._build, CPK.pack, CLD.say, PRG.set = keep[:6]
        if keep[6] is not None:
            os.environ["YTA_CLOUD_TEST_PREBUILT"] = keep[6]
    ok(wrong == [OS] and built == [OS] and any("voice is not right" in x and "part 2" in x for x in said)
       and any("no rebuild" in x for x in said), f"Cloud render: built parts whose part 2 holds another moment are built again BEFORE "
       f"anything is rented (right ones are reused as before): {[x[:120] for x in said if 'voice' in x or 'rebuild' in x]}")
except Exception as e:                                             # noqa: BLE001
    ok(False, f"Cloud render's reused parts: {type(e).__name__}: {e}")
try:
    from app import jobs
    from studio import vendor as VD
    jobs.PROJ = PJ
    ff("-ss", "16.000", "-t", "8.000", "-i", CLEAN, "-c:a", "libmp3lame", "-b:a", "160k", os.path.join(PJ, f"{OS}_p2", "voice_part.mp3"))

    class HyperFramesNext(Exception):
        pass

    def no_hf(hf):
        raise HyperFramesNext("the part's HyperFrames render starts next")
    keep = (RP.ROOT, VD.localize)
    RP.ROOT, VD.localize = TMP, no_hf
    j = {"id": "vhst0002", "slug": OS, "title": "t", "status": "running", "stage": "render", "options": {}, "parts": 3,
         "stages": {k: {"label": l, "status": "done" if k in ("build",) else "pending", "pct": 0, "detail": ""} for k, l in jobs.STAGES}}
    try:
        jobs.s_render(j)
        ok(False, "the page pipeline's render (app/jobs.py s_render) of a job resumed after the fix: stops with the reason")
    except Exception as e:                                         # noqa: BLE001
        ok(isinstance(e, RuntimeError) and "part 2" in str(e) and "press Resume" in str(e) and j["stages"]["build"]["status"] == "pending",
           f"the page pipeline's render (app/jobs.py s_render) of a job resumed at its render: stops BEFORE HyperFrames with the reason, "
           f"its build goes back to pending (Resume cuts the parts again): {type(e).__name__}: {str(e)[:160]}")
    finally:
        RP.ROOT, VD.localize = keep
except Exception as e:                                             # noqa: BLE001
    ok(False, f"the page pipeline's render: {type(e).__name__}: {e}")
try:
    junk = os.path.join(TMP, "junk.wav")
    with open(junk, "wb") as fh:
        fh.write(b"not a sound file " * 200)
    got = VC.part_problems(junk, [(2, 13.0, 26.0, os.path.join(PJ, "_vhst_clean_p2", "voice_part.mp3"))])
    ok(not got, f"a voice-over that cannot be read: a right 13 s slice is never called another moment (nothing to compare) ({got})")
except Exception as e:                                             # noqa: BLE001
    ok(False, f"a voice-over that cannot be read: {type(e).__name__}: {e}")

# ============================================================================================== 5. the review's fixes (2026-11-17)
print("5. the review (2026-11-17): kept originals, the narration's fallback, free up disk space, the voice a RENDER played, the "
      "page's join, the assembly line's resume:", flush=True)
try:
    h1 = folder("h1")                                              # (section 1: voice.wav made clean, voice.orig.wav = the member's file)
    o = os.path.join(h1, "voice.orig.wav")
    said = run_main("studio.voicecheck", os.path.join(h1, "voice.wav"), o, "--fix")
    ok(only(h1) == ["voice.orig.wav", "voice.wav"] and open(o, "rb").read() == open(BAD, "rb").read() and "left as it is" in said,
       f"`python -m studio.voicecheck <folder>/*.wav --fix` leaves the kept original as it is (no voice.orig.orig.wav): {only(h1)}")
    p = os.path.join(folder("h1b"), "original_podcast.wav")
    b0 = open(p, "rb").read()
    ok(VC.make_clean(p, say=lambda m: None) == p and open(p, "rb").read() == b0 and only(folder("h1b")) == ["original_podcast.wav",
       "podcast.wav"], "  ... and make_clean never touches one (a podcast's original_podcast.wav)")
    names = {"voice.orig.wav": "voice.wav", "voice.orig-2.wav": "voice.wav", "my take.orig.wav": "my take.wav",
             "original_podcast-3.wav": "podcast.wav", "own_voice.orig.mp3": "own_voice.mp3"}
    ok(all(VC.kept_original(n) and os.path.basename(VC.clean_sibling(os.path.join(TMP, n))) == c for n, c in names.items())
       and not any(VC.kept_original(n) for n in ("voice.wav", "podcast.wav", "original.wav", "voice.original.wav", "orig.wav")),
       "  (kept_original / clean_sibling read make_clean's own names only)")
except Exception as e:                                             # noqa: BLE001
    ok(False, f"a kept original: {type(e).__name__}: {e}")
try:
    from studio import hookdoc as HD
    E = {"edit": [["vo", 2.0, 8.0], ["vo", 12.0, 18.0]], "shots": []}
    for s, src in (("_vhst_hd_clean", CLEAN), ("_vhst_hd_held", BAD2)):   # (BAD2: this PC's own ffmpeg seeks it to twice the time)
        copy_to(os.path.join("projects", s, "in"), "vo.wav", src)
        json.dump(dict(E, vo="in/vo.wav"), open(os.path.join(PJ, s, "edit.json"), "w"))
    keep = (HD.ROOT, VC._move, VC.problem)

    def held(a, b, tries=6):                                       # (Windows: another program holds the file - WinError 32)
        raise PermissionError(32, "the file is used by another process (test)")
    got = {}
    try:
        HD.ROOT = TMP
        for tag, s in (("clean", "_vhst_hd_clean"), ("held", "_vhst_hd_held"), ("seek", "_vhst_hd_held")):
            VC._move = held if tag == "held" else keep[1]          # seek: as before the fix (the header never looked at)
            VC.problem = (lambda p: None) if tag == "seek" else keep[2]
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                HD.Project(s).master(os.path.join(TMP, f"hd_{tag}.mp3"))
            got[tag] = (VC._envelope(os.path.join(TMP, f"hd_{tag}.mp3"))[0], buf.getvalue())
    finally:
        HD.ROOT, VC._move, VC.problem = keep
    m_held, m_seek = (VC._follows(got[t][0], got["clean"][0], 0) for t in ("held", "seek"))
    vo = os.path.join(PJ, "_vhst_hd_held", "in", "vo.wav")
    ok(open(vo, "rb").read() == open(BAD2, "rb").read() and m_held is not None and m_held > 0.9
       and "cut by decoding instead" in got["held"][1], f"a Viet Documentary's narration that could not be made clean (held open by "
       f"another program): its pieces are cut by decoding - the master track follows the clean file's ({m_held}), the line says so: "
       f"{got['held'][1].strip()[:170]}")
    ok(m_seek is not None and m_seek < 0.6, f"  ... (the same narration cut by the seek its header steers, as before the fix: {m_seek} "
       "- other moments)")
except Exception as e:                                             # noqa: BLE001
    ok(False, f"a Viet Documentary's narration that could not be made clean: {type(e).__name__}: {e}")
try:
    import importlib.util
    spec = importlib.util.spec_from_file_location("free_space_vhst", os.path.join(ROOT, "tools", "free_space.py"))
    FS = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(FS)
    d = folder(os.path.join("projects", "_vhst_freed"))
    for rel in ("voice.wav", "voice.orig.wav", "voice.orig-2.wav", "podcast.wav", "original_podcast.wav", "audio/own_voice.wav",
                "audio/own_voice.orig.wav", "in/vo.wav", "in/vo.orig.wav", "in/interview.orig.wav", "script.txt", "out/_vhst_freed.mp4",
                "in/take.wav", "in/take.orig.wav", "words.json", "words.orig.json", "words.json.orig", "script.orig.txt"):
        p = os.path.join(d, *rel.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        if rel.endswith(".wav"):                                   # make_clean's originals: the member's header; clean copies (and a
            shutil.copyfile(BAD if (".orig" in rel or "original_" in rel) and "take" not in rel else CLEAN, p)   # take.orig.wav of
        else:                                                      # the member's own, a correct header): clean
            open(p, "w", encoding="utf-8").write('{"words": []}' if ".json" in rel else "text")
    got = sorted(os.path.relpath(p, d).replace(os.sep, "/") for p in FS.plan(d, time.time()))
    ok(got == ["audio/own_voice.orig.wav", "in/vo.orig.wav", "original_podcast.wav", "voice.orig-2.wav", "voice.orig.wav"],
       f"free up disk space (tools/free_space.py) clears a finished video's kept originals - in its folder, audio/ and in/, only next to "
       f"their clean copy, which stays; never a words.orig.json / words.json.orig / script.orig.txt or a member's own *.orig.wav with "
       f"a correct header: {got}")
    slug = "_vhst_retime2"
    pr = os.path.join(PJ, slug)
    os.makedirs(pr)
    shutil.copyfile(CLEAN, os.path.join(pr, "voice.wav"))          # an old take made clean when it arrived, its original next to it
    shutil.copyfile(BAD, os.path.join(pr, "voice.orig.wav"))
    json.dump({"audio": os.path.join(pr, "voice.wav"), "duration": 39.6, "words": WORDS}, open(os.path.join(pr, "words.json"), "w"))
    json.dump({"shots": [{"id": 1, "kind": "video", "start": 0.0}, {"id": 2, "kind": "video", "start": 20.0}]},
              open(os.path.join(pr, "plan.json"), "w"))
    TR.transcribe = fake_transcribe
    os.chdir(TMP)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            RT.retime(slug, copy_to("take3", "take three.wav", BAD))
    finally:
        TR.transcribe = keep_tr
        os.chdir(ROOT)
    bk = os.path.join(pr, "_old_take")
    ok(only(bk) == ["plan.json", "voice.wav", "words.json"] and "voice.orig.wav" in only(pr) and clean_header(os.path.join(pr, "voice.wav"))
       and open(os.path.join(pr, "voice.orig.wav"), "rb").read() == open(BAD, "rb").read(), f"a re-time keeps the old take without a "
       f"2nd copy of its original ({only(bk)}); the new take's own original is the one next to voice.wav")
except Exception as e:                                             # noqa: BLE001
    ok(False, f"free up disk space / a re-time: {type(e).__name__}: {e}")


def pages(slug, wrong, at=None):
    """each part of `slug` as rendered: its page's voice copy (hf/audio/voice.mp3, what HyperFrames plays) and out/part.mp4 - the
    parts in `wrong` rendered before the fix on the member's ffmpeg (their copy from twice their time); at = (page, render) times"""
    for k, t0, t1 in zip((1, 2, 3), QCUTS, QCUTS[1:]):
        pk = os.path.join(PJ, f"{slug}_p{k}")
        os.makedirs(os.path.join(pk, "hf", "audio"), exist_ok=True)
        os.makedirs(os.path.join(pk, "out"), exist_ok=True)
        page = os.path.join(pk, "hf", "audio", "voice.mp3")
        if k in wrong:
            ff("-ss", f"{2 * t0:.3f}", "-t", f"{t1 - t0:.3f}", "-i", CLEAN, "-c:a", "libmp3lame", "-b:a", "160k", page)
        else:
            shutil.copyfile(os.path.join(pk, "voice_part.mp3"), page)
        open(os.path.join(pk, "out", "part.mp4"), "wb").write(b"a render")
        if at:
            os.utime(page, (at[0], at[0]))
            os.utime(os.path.join(pk, "out", "part.mp4"), (at[1], at[1]))


FX = "_vhst_fx"
try:
    project(FX, CLEAN, QSTARTS)
    cut(FX, QCUTS, member=False)                                   # its slices: right
    now = time.time()
    pages(FX, wrong=(2,), at=(now - 100, now - 50))                # its part 2 rendered before the fix (from 16 s)
    kept = []
    for k in (1, 2, 3):                                            # a Fast export / Cloud build after the update: every page built
        pk = os.path.join(PJ, f"{FX}_p{k}")                       # again from the parts' slices, as studio/hf_build.py does
        kept.append(VC.keep_played(pk, os.path.join(pk, "voice_part.mp3")))
        shutil.copy(os.path.join(pk, "voice_part.mp3"), os.path.join(pk, "hf", "audio", "voice.mp3"))
    keep_root, RP.ROOT = RP.ROOT, TMP
    try:
        only3 = RP.voice_problems(FX, 3, "nothing was rendered", rebuilt=[3]) or ""
        joined = RP.voice_problems(FX, 3) or ""
        open(os.path.join(PJ, f"{FX}_p2", "out", "part.mp4"), "wb").write(b"rendered again")   # (part 2 rendered again, right)
        again = RP.voice_problems(FX, 3)
    finally:
        RP.ROOT = keep_root
    ok(kept[0] is None and kept[2] is None and bool(kept[1]) and os.path.basename(kept[1]) == "part.played.mp3",
       "a page built again with another voice keeps the voice its render played (out/part.played.mp3) - only there: the other "
       "parts' pages got the same slice back")
    ok("part 2's render" in only3 and "another moment" in only3 and "part 1 " not in only3 and "part 3" not in only3
       and "part 2's render" in joined, f"render_parts --only 3 (and the final QC) after it: part 2's render holds another moment of "
       f"the voice-over while its slice is right now - STOPPED before HyperFrames, never joined: {only3[:230]}")
    src_hb = open(os.path.join(ROOT, "studio", "hf_build.py"), encoding="utf-8").read()
    ok(again is None and 0 < src_hb.find('_VC.keep_played(root, wd["audio"])') < src_hb.find('shutil.copy(wd["audio"], os.path.join('
       'hf, "audio", voice_name))'), f"  ... a new render of part 2 voids the kept copy - all right again ({again}); studio/hf_build.py "
       "keeps the copy right before it puts the new slice into the page")
except Exception as e:                                             # noqa: BLE001
    ok(False, f"the voice a render played: {type(e).__name__}: {e}")
try:
    from app import jobs
    jobs.PROJ = PJ
    keep_root, RP.ROOT = RP.ROOT, TMP
    j = {"id": "vhst0003", "slug": OS, "title": "t", "status": "running", "stage": "join", "options": {}, "parts": 3,
         "stages": {k: {"label": l, "status": "done" if k in ("build", "render") else "pending", "pct": 0, "detail": ""}
                    for k, l in jobs.STAGES}}
    try:
        jobs.s_join(j)
        ok(False, "the page pipeline's join (app/jobs.py s_join) of a job resumed at its Finish stage: stops with the reason")
    except Exception as e:                                         # noqa: BLE001
        ok(isinstance(e, RuntimeError) and "part 2" in str(e) and "nothing was joined" in str(e) and "press Resume" in str(e)
           and j["stages"]["build"]["status"] == j["stages"]["render"]["status"] == "pending"
           and not os.path.exists(os.path.join(PJ, OS, "out", f"{OS}.mp4")), f"the page pipeline's join (app/jobs.py s_join) of a job "
           f"resumed at its Finish stage with parts rendered before the fix: stops, nothing joined, Resume builds them again: "
           f"{type(e).__name__}: {str(e)[:160]}")
    finally:
        RP.ROOT = keep_root
except Exception as e:                                             # noqa: BLE001
    ok(False, f"the page pipeline's join: {type(e).__name__}: {e}")
AS = "_vhst_asm"
try:
    from studio import assembly as A
    project(AS, CLEAN, QSTARTS)
    cut(AS, QCUTS, member=False)
    pages(AS, wrong=(2, 3))                                        # parts 2 and 3 rendered before the fix (their voice from 16 / 32 s)
    for k in (2, 3):                                               # (their slices then: the same wrong pieces)
        shutil.copyfile(os.path.join(PJ, f"{AS}_p{k}", "hf", "audio", "voice.mp3"), os.path.join(PJ, f"{AS}_p{k}", "voice_part.mp3"))
    os.makedirs(os.path.join(PJ, AS, "assembly"))
    json.dump({"parts": 3, "cuts": QCUTS, "state": {str(k): {"state": "rendered"} for k in (1, 2, 3)}, "started": time.time() - 600},
              open(os.path.join(PJ, AS, "assembly", "state.json"), "w"))
    joins, again, JOIN = [], [], {"ok": True}
    keep = (A.ROOT, A.POLL, RP.ROOT, RP.sweep_tmp, RP.auto_jobs, RP.join_and_qc, os.environ.get("YTA_HEADLESS"))

    def line_run():
        os.chdir(TMP)
        L = A.Line(AS)
        L.sound_brief = lambda: None

        def render(k, retry=True):                                 # (as the line's own: its page built again from its slice, rendered)
            pk = os.path.join(PJ, f"{AS}_p{k}")
            shutil.copyfile(os.path.join(pk, "voice_part.mp3"), os.path.join(pk, "hf", "audio", "voice.mp3"))
            open(os.path.join(pk, "out", "part.mp4"), "wb").write(b"a new render")
            again.append(k)
            L.set(k, "rendered")
        L._render = render
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            r = L.run()
        return r, buf.getvalue()
    try:
        A.ROOT, A.POLL, RP.ROOT = TMP, 0.05, TMP
        RP.sweep_tmp, RP.auto_jobs = (lambda shared=False, part=None: (0, 0)), (lambda: 1)
        RP.join_and_qc = lambda slug, parts, plan=None, doctor=True: joins.append(parts) or JOIN["ok"]
        os.environ["YTA_HEADLESS"] = "0"
        r1, log1 = line_run()
        first = sorted(again)
        del again[:]
        JOIN["ok"] = False                                         # (2nd run: the join refuses - a part's voice, another creator's clip)
        r2, log2 = line_run()
    finally:
        A.ROOT, A.POLL, RP.ROOT, RP.sweep_tmp, RP.auto_jobs, RP.join_and_qc = keep[:6]
        if keep[6] is None:
            os.environ.pop("YTA_HEADLESS", None)
        else:
            os.environ["YTA_HEADLESS"] = keep[6]
        os.chdir(ROOT)
    said = [x for x in log1.splitlines() if "its render's voice" in x]
    ok(r1 is True and first == [2, 3] and len(said) == 2 and "part 2:" in said[0] and "part 3:" in said[1] and joins[:1] == [3]
       and "DONE in" in log1, f"the assembly line resumed after the update: its parts 2-3 rendered before the fix go back to FINAL and "
       f"render again (part 1, right, is kept), then the join: {[x.split('  ', 1)[-1][:150] for x in said]}")
    last = [x for x in log2.splitlines() if x.startswith("[assembly]")][-1:] or [""]
    ok(r2 is False and not again and "STOPPED at the join" in last[0] and "DONE in" not in log2,
       f"  ... resumed again with every part right: nothing renders again; a join that refuses ends the line on STOPPED, never on "
       f"DONE: {last[0].split('  ', 1)[-1][:160]}")
except Exception as e:                                             # noqa: BLE001
    ok(False, f"the assembly line's resume: {type(e).__name__}: {e}")

shutil.rmtree(TMP, ignore_errors=True)
print(f"\n{'ALL OK' if not N['bad'] else str(N['bad']) + ' FAILED'} ({N['ok'] + N['bad']} checks)")
sys.exit(1 if N["bad"] else 0)
