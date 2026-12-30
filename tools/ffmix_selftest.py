"""The safe ffmpeg mix (studio/ffmix.py) in every engine - dry run (no render, no YouTube, no agent): every file goes to a temp
folder, the voices / music / clips are ffmpeg test tones and the sounds are copies of the shipped library (only read).

  .venv\\Scripts\\python.exe tools\\ffmix_selftest.py [--runs 10]      -> "ALL OK (N checks)" or the first failed check

What it checks (2026-10-26: on ffmpeg 7+ a mix with one -i per sound could freeze near the end, a clip input read with -ss / -t
made the output stop at the end of the first clip, and HyperFrames' own mixer came out at other levels than its clips add up to):
1. PER ENGINE, a small fixture through the engine's REAL mix function: shorts.mix_audio (Shorts / Facecam / Head Cast / the
   Clipper styles / podcast + stream clips: a voice, 3 seeked clips, music, 9 sounds), the 3D sound (voice + 12 sounds), the
   long-form stickman mix (voice + music + 14 uses of 9 files) and the sound pass (sounddesign.apply, 9 cues + a music bed):
   - the yardstick = the OLD one command (what ffmpeg 5 / 6 run). With an ffmpeg 5 / 6 on this PC (YTA_FF6=<its folder or
     ffmpeg file>, or node_modules/ffmpeg-static; YTA_FF6=none = never) it runs there; else on this ffmpeg, tried until it gives
     the full length (on ffmpeg 7+ the old command could stop early);
   - the new default on THIS ffmpeg (the graph file on 7+) is sample-identical to it (or a null test under -80 dB) in every one
     of N runs (default 10), never stuck (counted on the watchdog), the same samples every run;
   - the sound pass still goes through the shared code (its old names are ffmix's).
2. A 300-SOUND MIX through shorts.mix_audio: its one command would be over Windows' 32,767 characters; every command really run
   stays far under it and ffmpeg mixes all 300 (in sub-mixes) to the full length.
3. THE WATCHDOG on real ffmpeg processes: a stand-in ffmpeg that keeps running while its progress stops moving (and one that never
   writes an output time) is stopped after the stall limit and the mix is run again the other way (that one finishes, either
   order); a slow mix that moves is never stopped; an engine mix whose first try freezes comes out identical after the retry;
   a mix stuck both ways says so (a line, and an error whose message says "got stuck" - also shorts.mix_audio's); the join /
   2-input mixes (hookdoc master, the stream Demucs joins and "remove music") are watched too.
4. HYPERFRAMES PAGES (hf_premix): a page with a voice, 8 sounds, a clip from inside its file and a clip at volume > 1 gets ONE
   premixed track = the exact sum of its clips (every run the same, never stuck), kept as 16-bit (= ffmpeg's own conversion, bit
   for bit: what HyperFrames decodes it to anyway; half the size of float); the clips stay in the page with data-hidden +
   muted (HyperFrames' compile step AND its browser probe skip them), one premix clip plays; a second call changes nothing; a
   changed clip is premixed again; the Premiere export still reads every layer; a page with one clip is left alone; a Clipper-
   shaped page (9 sounds first, the voice LAST, exactly the page's length - an open-ended pad froze ffmpeg 9 there) finishes
   every run; a premix that would go over full scale has only those peaks held under it (the rest sample for sample, the same
   loudness); a premix that fails leaves no half-written file in the page folder.
5. What's new: a plain-words Fix entry below the feature entries."""
import argparse, contextlib, io, json, os, re, shutil, subprocess, sys, tempfile, time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.pop("YTA_NO_AUTO_SFX", None)
ap = argparse.ArgumentParser()
ap.add_argument("--runs", type=int, default=10)
RUNS = ap.parse_args().runs
TMP = tempfile.mkdtemp(prefix="ffmix_selftest_")

from studio import ffmix as FM                                      # noqa: E402
from studio import shorts as SH, sounddesign as SDN, premiere as PR   # noqa: E402
from studio import threed as T3, stickman as ST                     # noqa: E402

LIB = os.path.join(ROOT, "library", "sfx")
SFX = os.path.join(TMP, "sfx"); os.makedirs(SFX)
WIN_MAX = 32767
N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")


def quiet(fn, *a, **k):
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        r = fn(*a, **k)
    return r, b.getvalue()


def quiet_err(fn, *a, **k):
    """-> (result, the exception or None, what it printed - also when it raised)"""
    b, r, e = io.StringIO(), None, None
    with contextlib.redirect_stdout(b):
        try:
            r = fn(*a, **k)
        except Exception as x:                                         # noqa: BLE001
            e = x
    return r, e, b.getvalue()


def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def dec(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vn", "-f", "f32le", "-ac", "2", "-ar", "48000", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def compare(x, y):
    """(sample-identical, null test dB, max diff, length difference)"""
    n = min(len(x), len(y)); d = x[:n] - y[:n]
    null = 20 * np.log10((np.sqrt(np.mean(d ** 2)) + 1e-30) / (np.sqrt(np.mean(x[:n] ** 2)) + 1e-30)) if n else 0.0
    return bool(len(x) == len(y) and np.array_equal(x, y)), float(null), float(np.abs(d).max()) if n else 0.0, len(y) - len(x)


def lib(prefix, k=0):
    fs = sorted(f for f in os.listdir(LIB) if f.startswith(prefix) and f.endswith(".wav"))
    f = fs[k % len(fs)]
    if not os.path.exists(os.path.join(SFX, f)):
        shutil.copy(os.path.join(LIB, f), os.path.join(SFX, f))
    return os.path.join(SFX, f)


for meta in ("INDEX.json", "INDEX_META.json", "PEAKS.json"):           # the sound pass reads them (a copy: PEAKS.json may be written)
    if os.path.exists(os.path.join(LIB, meta)):
        shutil.copy(os.path.join(LIB, meta), os.path.join(SFX, meta))

# ------------------------------------------------------------------ test media: a voice (mono mp3), music (stereo), a clip video
MEDIA = os.path.join(TMP, "media"); os.makedirs(MEDIA)
VOICE = os.path.join(MEDIA, "voice.mp3")
ff("-f", "lavfi", "-i", "aevalsrc=exprs=0.35*sin(2*PI*220*t)*lt(mod(t\\,2)\\,1.4):s=44100:d=16", "-ac", "1", "-c:a", "libmp3lame", VOICE)
MUSIC = os.path.join(MEDIA, "music bed.mp3")
ff("-f", "lavfi", "-i", "sine=frequency=330:sample_rate=44100:duration=6", "-f", "lavfi", "-i", "sine=frequency=495:sample_rate=44100:duration=6",
   "-filter_complex", "[0:a][1:a]amerge=inputs=2,volume=0.5,tremolo=f=2:d=0.5[a]", "-map", "[a]", "-c:a", "libmp3lame", MUSIC)
CLIP = os.path.join(MEDIA, "clip.mp4")
ff("-f", "lavfi", "-i", "color=c=0x224466:s=160x90:d=30:r=25", "-f", "lavfi", "-i", "sine=frequency=600:sample_rate=48000:duration=30",
   "-f", "lavfi", "-i", "anoisesrc=d=30:c=pink:a=0.05", "-filter_complex", "[1:a][2:a]amerge=inputs=2[a]", "-map", "0:v", "-map", "[a]",
   "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", CLIP)


# ------------------------------------------------------------------ the yardstick ffmpeg (5 / 6 = the old command's own home)
def find_ff6():
    if os.environ.get("YTA_FF6", "").lower() == "none":                # the fallback (no ffmpeg 5 / 6), on purpose
        return None, None
    cands = [os.environ.get("YTA_FF6", "")] + [os.path.join(d, "node_modules", "ffmpeg-static") for d in (ROOT, os.path.expanduser("~"))]
    for c in cands:
        if not c:
            continue
        d = os.path.dirname(c) if os.path.isfile(c) else c
        exe = os.path.join(d, "ffmpeg.exe" if os.name == "nt" else "ffmpeg")
        if os.path.isfile(exe):
            m = re.search(r"version n?(\d+)\.", subprocess.run([exe, "-version"], capture_output=True, text=True).stdout)
            if m and 5 <= int(m.group(1)) <= 6:
                return d, int(m.group(1))
    return None, None


FF6, FF6_V = find_ff6()
PATH0 = os.environ["PATH"]
MAJOR = FM.ff_major()


@contextlib.contextmanager
def old_ffmpeg():
    """the yardstick runs on ffmpeg 5 / 6 when one is here (only its 'ffmpeg' comes first on PATH)"""
    if FF6:
        os.environ["PATH"] = FF6 + os.pathsep + PATH0
    try:
        yield
    finally:
        os.environ["PATH"] = PATH0


LOG = []
_real_rw = FM.run_watched


def counting(args, n=0, *a, **k):
    r = _real_rw(args, n, *a, **k)
    if any(x in args for x in FM.GRAPH_OPTS):                          # a mix (not a clip decoded first)
        LOG.append({"graph": any(x in args for x in ("-/filter_complex", "-filter_complex_script")), "stuck": r[2], "rc": r[0],
                    "len": len(subprocess.list2cmdline(args))})
    return r


FM.run_watched = counting


def yardstick(make, full_len, what):
    """the old one command (FM.WAY = one) on ffmpeg 5 / 6 if here, else on this ffmpeg until it gives the full length (on 7+ it can
    stop early) -> (decoded, tries)"""
    FM.WAY = "one"
    st0 = (FM.STALL_S, SDN.MIX_STALL_S)
    FM.STALL_S = SDN.MIX_STALL_S = 30                                  # on ffmpeg 7+ the old command can hang: no 2-min waits
    try:
        with old_ffmpeg():
            for tries in range(1, 7):
                LOG.clear()
                try:
                    x = make("yard")
                except (FM.MixError, subprocess.CalledProcessError, SystemExit, RuntimeError):
                    continue
                if full_len is None or abs(len(x) - full_len) <= 2:
                    return x, tries
        raise SystemExit(f"FAILED: {what}: the old one command never gave the full length in 6 tries on this ffmpeg {MAJOR}")
    finally:
        FM.WAY = None
        FM.STALL_S, SDN.MIX_STALL_S = st0


def engine(name, make, full_len, detail):
    """yardstick vs N runs of the new default on this ffmpeg"""
    ref, tries = yardstick(make, full_len, name)
    rows, stuck, graph, outs = [], 0, True, []
    for i in range(RUNS):
        LOG.clear()
        x = make(f"r{i}")
        rows.append(compare(ref, x)); outs.append(x)
        stuck += sum(l["stuck"] for l in LOG)
        graph = graph and bool(LOG) and LOG[-1]["graph"]
    same = all(r[0] for r in rows)
    worst = max(r[1] for r in rows)
    steady = all(np.array_equal(outs[0], o) for o in outs[1:])
    where = f"ffmpeg {FF6_V}" if FF6 else f"this ffmpeg ({tries} tr{'y' if tries == 1 else 'ies'})"
    ok((same or worst < -80) and all(r[3] == 0 for r in rows) and stuck == 0 and steady and (graph or not FM.graph_first()),
       f"{name} ({detail}): {'sample-identical' if same else f'null test {worst:.0f} dB'} to the old one command on {where} in "
       f"{RUNS} of {RUNS} runs on ffmpeg {MAJOR or 'git'}{' (graph file)' if graph else ''}, never stuck, the same samples every run")
    return ref


# ------------------------------------------------------------------ 1a. shorts.mix_audio (Shorts / Facecam / Head Cast / clips)
print(f"1. every engine's mix: the old one command vs the new default, {RUNS} runs each (ffmpeg {MAJOR or 'git'} here"
      + (f"; yardstick on ffmpeg {FF6_V})" if FF6 else "; no ffmpeg 5 / 6 here: the yardstick runs on this one)"))
SH_TOTAL = 16.0
SH_SFX = [(lib("riser-cc0"), 0.0, 0.15, 0.3, 2.0), (lib("whoosh-cc0"), 1.9, 0.12), (lib("pop-cc0"), 3.4, 0.2), (lib("impact-cc0"), 5.05, 0.25),
          (lib("whoosh-cc0", 1), 7.4, 0.12), (lib("ding-cc0"), 9.0, 0.2), (lib("click-cc0"), 11.2, 0.2), (lib("swoosh-cc0"), 13.0, 0.12),
          (lib("impact-cc0", 1), 15.6, 0.25)]
SH_CLIPS = [(CLIP, 2.0, 3.0, 2.5, 0.8, 1.0), (CLIP, 10.0, 7.5, 3.0, 0.8, 1.0), (CLIP, 20.0, 12.0, 2.0, 0.8, 1.25)]


def shorts_make(tag, sfx=SH_SFX, clips=SH_CLIPS, total=SH_TOTAL):
    o = os.path.join(TMP, f"sh_{tag}.m4a")
    real_run = SH.run

    def keep_pre(cmd):                                                 # the mix itself (pre.wav), before the loudness + AAC pass
        if "-i" in cmd and cmd[cmd.index("-i") + 1].endswith(".pre.wav"):
            shutil.copy(cmd[cmd.index("-i") + 1], o + ".mix.wav")
        return real_run(cmd)
    SH.run = keep_pre
    try:
        quiet(SH.mix_audio, "ffmix_selftest", o, total, VOICE, MUSIC, -20, 9.0, clips, sfx)
    finally:
        SH.run = real_run
    x = dec(o + ".mix.wav")
    for f in (o, o + ".mix.wav"):
        os.remove(f)
    return x


engine("shorts.mix_audio", shorts_make, int(SH_TOTAL * 48000), "voice + 3 seeked clips + music + 9 sounds")

# ------------------------------------------------------------------ 1b. the 3D sound
HF3 = os.path.join(TMP, "hf3d"); os.makedirs(os.path.join(HF3, "assets"))
shutil.copy(VOICE, os.path.join(HF3, "assets", "voice.mp3"))
tags = ['<audio class="clip" data-start="0" data-duration="16" data-track-index="20" src="assets/voice.mp3" data-volume="1"></audio>']
for i, (pre, t, v) in enumerate([("whoosh-cc0", 0.4, .6), ("impact-cc0", 1.2, .5), ("pop-cc0", 2.25, .4), ("swoosh-cc0", 3.9, .6),
                                 ("riser-cc0", 5.0, .3), ("impact-cc0", 7.7, .7), ("ding-cc0", 9.1, .4), ("whoosh-cc0", 10.6, .6),
                                 ("click-cc0", 12.0, .5), ("thud", 13.3, .5), ("pop-cc0", 14.4, .4), ("impact-cc0", 15.1, .6)]):
    f = lib(pre, i)
    shutil.copy(f, os.path.join(HF3, "assets", os.path.basename(f)))
    tags.append(f'<audio class="clip" data-start="{t:.3f}" data-duration="3" data-track-index="{21 + i % 8}" src="assets/{os.path.basename(f)}" data-volume="{v}"></audio>')
open(os.path.join(HF3, "index.html"), "w", encoding="utf-8").write(
    '<div id="root" data-composition-id="main" data-start="0" data-duration="16">\n' + "\n".join(tags) + "\n</div>")
real_master = T3._master
T3._master = lambda raw, out, **k: (None, None)                       # the mix only (the mastering after it is numpy, unchanged)


def threed_make(tag):
    tmp = os.path.join(TMP, f"3d_{tag}")
    shutil.rmtree(tmp, ignore_errors=True)
    r, _ = quiet(T3._sound, HF3, 16.0, tmp)
    if r[3]:
        raise RuntimeError(r[3])
    x = dec(os.path.join(tmp, "raw.wav")); shutil.rmtree(tmp, ignore_errors=True)
    return x


try:
    REF3 = engine("3D sound", threed_make, 16 * 48000, "voice + 12 sounds")
finally:
    T3._master = real_master

# ------------------------------------------------------------------ 1c. the long-form stickman mix
HFS = os.path.join(TMP, "hfstick"); os.makedirs(os.path.join(HFS, "assets"))
shutil.copy(VOICE, os.path.join(HFS, "assets", "voice.mp3")); shutil.copy(MUSIC, os.path.join(HFS, "assets", "music.mp3"))
AUD = [{"src": "assets/voice.mp3", "t": 0, "dur": 16.0, "vol": 1, "track": 20}, {"src": "assets/music.mp3", "t": 0, "dur": 16.0, "vol": .35, "track": 19}]
files = [lib(p, k) for p, k in (("whoosh-cc0", 0), ("pop-cc0", 0), ("impact-cc0", 0), ("ding-cc0", 0), ("click-cc0", 0), ("swoosh-cc0", 0),
                                ("whoosh-cc0", 1), ("pop-cc0", 1), ("impact-cc0", 2))]
for f in files:
    shutil.copy(f, os.path.join(HFS, "assets", os.path.basename(f)))
for i, t in enumerate([0.3, 1.1, 2.0, 3.3, 4.2, 5.5, 6.1, 7.4, 8.8, 9.9, 11.0, 12.6, 13.7, 15.2]):   # 14 uses of 9 files (asplit)
    AUD.append({"src": "assets/" + os.path.basename(files[i % len(files)]), "t": t, "dur": round(min(3, 16 - t), 2), "vol": .5, "track": 21 + i % 8})


def stick_make(tag):
    o = os.path.join(TMP, f"st_{tag}.wav")
    quiet(ST.mix_audio, HFS, AUD, 16.0, o)
    x = dec(o)
    for f in (o, o + ".filter.txt"):
        if os.path.exists(f):
            os.remove(f)
    return x


engine("long-form stickman mix", stick_make, 16 * 48000, "voice + music + 14 uses of 9 files")

# ------------------------------------------------------------------ 1d. the sound pass (sounddesign.apply): the stems
PROJ = os.path.join(TMP, "projects")
SDN.P = lambda slug, *a: os.path.join(PROJ, SDN._proj(slug), *a)
SDN.SFX, SDN.WEB, SDN.LOCAL, SDN.MUSIC = SFX, os.path.join(TMP, "sfx_web"), os.path.join(TMP, "sfx_local"), MEDIA
for d in (SDN.WEB, SDN.LOCAL):
    os.makedirs(d, exist_ok=True)
slug = "ffmix-sd"
os.makedirs(os.path.join(PROJ, slug, "out")); os.makedirs(os.path.join(PROJ, slug, "sound"))
VID = os.path.join(PROJ, slug, "out", "video.mov")              # PCM sound: the AAC decoders of ffmpeg 6 and 9 end a track differently
ff("-f", "lavfi", "-i", "color=c=0x224466:s=320x180:d=16:r=25", "-i", VOICE, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-shortest", VID)
shutil.copy(VOICE, os.path.join(PROJ, slug, "voice.mp3"))
W = [{"w": x, "s": round(b + 0.05 + 0.45 * j, 2), "e": round(b + 0.45 + 0.45 * j, 2)} for b in range(0, 15, 2) for j, x in enumerate(("we", "sail", "north."))]
json.dump({"words": W}, open(os.path.join(PROJ, slug, "words.json"), "w"))
CUES = [{"t": 0.6, "file": os.path.basename(lib("whoosh-cc0")), "vol": 0.3}, {"t": 1.6, "file": os.path.basename(lib("impact-cc0")), "vol": 0.5, "until": 2.3},
        {"t": 4.3, "file": os.path.basename(lib("pop-cc0", 1)), "vol": 0.25}, {"t": 6.4, "file": os.path.basename(lib("riser-cc0")), "vol": 0.3, "until": "full"},
        {"t": 8.8, "file": os.path.basename(lib("ding-cc0")), "vol": 0.3}, {"t": 10.2, "file": os.path.basename(lib("whoosh-cc0", 1)), "vol": 0.3},
        {"t": 10.25, "file": os.path.basename(lib("impact-cc0", 1)), "vol": 0.4}, {"t": 12.6, "file": os.path.basename(lib("click-cc0")), "vol": 0.2},
        {"t": 14.0, "file": os.path.basename(lib("swoosh-cc0")), "vol": 0.3}]
json.dump({"v": 2, "cues": CUES, "music": {"file": os.path.basename(MUSIC), "db": -22, "stops": [[9.0, 1.2]], "tail": True}},
          open(SDN.SD(slug, "cues.json"), "w"))
json.dump([2.0, 6.0, 9.5, 13.0], open(SDN.SD(slug, "cuts.json"), "w"))


def sd_make(tag):
    path0, sd_stall = SDN.MIX_PATH, SDN.MIX_STALL_S
    SDN.MIX_PATH = "one" if FM.WAY == "one" else None                  # the sound pass's own forced way (its selftests' yardstick)
    try:
        quiet(SDN.apply, slug, VID, os.path.join(TMP, f"sd_{tag}.mp4"), stems=True)
    finally:
        SDN.MIX_PATH, SDN.MIX_STALL_S = path0, sd_stall
    st = [dec(SDN.SD(slug, f"stem_{n}.wav")) for n in ("voice", "fx", "music")]
    os.remove(os.path.join(TMP, f"sd_{tag}.mp4"))
    if len(st[1]) != 16 * 48000:                                       # the effects stem cut short (the old command on ffmpeg 7+ did that)
        raise RuntimeError(f"effects stem {len(st[1])} samples, not {16 * 48000}")
    return np.concatenate(st)


_sd_rm = SDN._run_mix
SDN._run_mix = lambda args, n=0, watch=True: counting(args, n, watch, stall_s=SDN.MIX_STALL_S, open_s=SDN.MIX_OPEN_S, poll_s=SDN.MIX_POLL_S)
try:
    engine("sound pass (sounddesign.apply)", sd_make, None, "9 cues + a music bed: voice / effects / music stems")
finally:
    SDN._run_mix = _sd_rm
ok(SDN._ff_file is FM.ff_file and SDN._adelay_samples is FM.adelay_samples and SDN._out_time is FM.out_time
   and "ffmix.run(" in open(os.path.join(ROOT, "studio", "sounddesign.py"), encoding="utf-8").read(),
   "the sound pass runs on the shared code (studio/ffmix.py): graph file, sounds inside it, sub-mixes, watchdog")

# ------------------------------------------------------------------ 2. a 300-sound mix stays under the Windows limit
print("2. a 300-sound mix")
SFX300 = []
pool = sorted(f for f in os.listdir(LIB) if f.endswith(".wav") and re.match(r"(whoosh|swoosh|pop|click|ding|impact|thud|punch)-", f))
d300 = os.path.join(TMP, "a sound folder with a long name, just like a member's [own] library - 300 files")
os.makedirs(d300)
for k in range(300):
    dst = os.path.join(d300, f"sound number {k:03d} - {pool[k % len(pool)]}")
    shutil.copy(os.path.join(LIB, pool[k % len(pool)]), dst)
    SFX300.append((dst, round(0.1 + k * 0.05, 3), 0.05))
ONE, GRAPH = [], []
real_run, real_tg = FM.run, FM.to_graph
FM.run = lambda one, graph, *a, **k: (ONE.append(one), real_run(one, graph, *a, **k))[1]
FM.to_graph = lambda *a, **k: (lambda r: (GRAPH.append(open(a[2], encoding="utf-8").read()), r)[1])(real_tg(*a, **k))
LOG.clear()
try:
    t0 = time.time()
    x300 = shorts_make("300", sfx=SFX300, clips=[])
    secs = time.time() - t0
finally:
    FM.run, FM.to_graph = real_run, real_tg
one_len = len(subprocess.list2cmdline(ONE[0])) if ONE else 0
ran = [l["len"] for l in LOG]
ok(one_len > WIN_MAX and ran and max(ran) < 4000 and GRAPH and GRAPH[-1].count("amovie=") == 300,
   f"300 sounds: the one command would be {one_len:,} characters (over Windows' {WIN_MAX:,}); the command run is {max(ran or [0]):,} "
   "(every sound opened inside the graph file)")
ok(abs(len(x300) - SH_TOTAL * 48000) <= 2 and GRAPH[-1].count("amix=") >= 3 and np.abs(x300).max() > 0.05,
   f"  ... ffmpeg mixes all 300 to the full {SH_TOTAL:.0f} s ({GRAPH[-1].count('amix=') - 1} sub-mixes, {secs:.0f} s)")

# ------------------------------------------------------------------ 3. the watchdog
print("3. the watchdog")
st0 = (FM.STALL_S, FM.OPEN_S, FM.POLL_S)
FM.STALL_S, FM.OPEN_S, FM.POLL_S = 3, 0.5, 0.5
FROZEN = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-af",
          "asendcmd=c='1.0 arealtime limit 3600\\, arealtime speed 0.000001',arealtime", "-t", "10", "-f", "null", "-"]
SILENT = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-af", "arealtime=speed=0.0005,atrim=start=0.5",
          "-t", "5", "-f", "null", "-"]
OKCMD = lambda o: ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=2", "-c:a", "pcm_s16le", o]
try:
    t0 = time.time(); rc, err, stuck = FM.run_watched(FROZEN); t_f = time.time() - t0
    ok(stuck and rc != 0 and 3.5 <= t_f < 15, f"an ffmpeg that keeps running but whose output stops moving (frozen at ~1 s) is stopped after {t_f:.0f} s (stall limit 3 s)")
    t0 = time.time(); rc, err, stuck = FM.run_watched(SILENT, 4); t_s = time.time() - t0
    ok(stuck and 4.5 <= t_s < 15, f"one that never writes an output time is stopped after {t_s:.0f} s (3 s + 0.5 s for each of its 4 sounds to open)")
    t0 = time.time(); rc, err, stuck = FM.run_watched(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-af", "arealtime",
                                                       "-t", "6", "-f", "null", "-"]); t_m = time.time() - t0
    ok(not stuck and rc == 0 and t_m > 5.5, f"a slow mix that moves runs its {t_m:.0f} s to the end (stall limit 3 s)")
    o1, o2 = os.path.join(TMP, "w1.wav"), os.path.join(TMP, "w2.wav")
    t, out = quiet(FM.run, FROZEN, lambda old: OKCMD(o1), 0, "[test]", major=6)
    ok("stopped moving for 3 s" in out and "mixing again (graph file)" in out and os.path.getsize(o1) > 100000,
       "ffmpeg 5 / 6 order: the one command freezes -> stopped -> mixed again from the graph file, which finishes")
    t, out = quiet(FM.run, OKCMD(o2), lambda old: FROZEN, 0, "[test]", major=9)
    ok("stopped moving" in out and "mixing again (one command)" in out and os.path.getsize(o2) > 100000,
       "ffmpeg 7+ order: the graph file freezes -> stopped -> mixed again as one command, which finishes")
    _, twice, out = quiet_err(FM.run, FROZEN, lambda old: FROZEN, 0, "[test]", major=9)
    ok(isinstance(twice, FM.MixError) and twice.stuck and "got stuck" in str(twice) and "again - stopped, no more tries" in out,
       "stuck both ways: MixError 'ffmpeg got stuck' (never waits forever) and a line says the second try got stuck too")
    pe = FM.failed(twice, "sound mix", "[shorts]")
    ok(isinstance(pe, subprocess.CalledProcessError) and str(pe).startswith("[shorts] sound mix failed: ffmpeg got stuck") and pe.returncode == 1,
       f"an engine that raises CalledProcessError says why in its message (a traceback never shows .stderr): '{str(pe)[:70]}...'")
    real_cnt = FM.run_watched

    def stuck_mix(args, n=0, *a, **k):                                 # every MIX try gets stuck (a clip decoded first runs for real)
        if any(x in args for x in FM.GRAPH_OPTS):
            return 1, "", True
        return real_cnt(args, n, *a, **k)
    FM.run_watched = stuck_mix
    try:
        _, se, out = quiet_err(SH.mix_audio, "ffmix_selftest", os.path.join(TMP, "sh_stuck.m4a"), SH_TOTAL, VOICE, MUSIC, -20, 9.0, SH_CLIPS, SH_SFX)
    finally:
        FM.run_watched = real_cnt
    ok(isinstance(se, subprocess.CalledProcessError) and "got stuck" in str(se) and "no more tries" in out,
       "shorts.mix_audio (Shorts / Facecam / Head Cast / clips) stuck both ways: its error says 'got stuck', not just 'exit status 1'")
    _, we, out = quiet_err(FM.watched, FROZEN, "[test]")
    ok(isinstance(we, FM.MixError) and we.stuck and "again (it got stuck) - stopped, no more tries" in out,
       "a watched join stuck twice says so before it fails")
    first = []

    def freeze_first(args, n=0, *a, **k):                              # the engine's first try freezes, the retry is real
        first.append(1)
        return counting(FROZEN if len(first) == 1 else args, n, *a, **k)
    FM.run_watched = freeze_first
    try:
        x, out = quiet(threed_make, "retry")
    finally:
        FM.run_watched = counting
    ok(len(first) == 2 and compare(REF3, x)[0], "an engine mix (3D) whose first try freezes is stopped and mixed again the other way - "
       "the same sound, sample for sample")
    import inspect
    from studio import hookdoc as HD, streamclips as SC
    dm, hm = inspect.getsource(SC._demucs), inspect.getsource(HD.Project.master)
    ok(FM.watched(OKCMD(o1)) is not None and os.path.getsize(o1) > 100000 and dm.count("FM.watched(") == 2 and "FM.watched(" in hm
       and not re.search(r"run\(\[\"ffmpeg\"[^\]]*\*ins", dm) and "FM.failed(" in hm,
       "the join / 2-input mixes (hookdoc master, the stream Demucs stem joins, stream 'remove music') run watched too")
finally:
    FM.STALL_S, FM.OPEN_S, FM.POLL_S = st0

# ------------------------------------------------------------------ 4. HyperFrames pages: one premixed track
print("4. HyperFrames pages (hf_premix)")
HFP = os.path.join(TMP, "hfpage"); os.makedirs(os.path.join(HFP, "media"))
shutil.copy(VOICE, os.path.join(HFP, "media", "voice.mp3")); shutil.copy(CLIP, os.path.join(HFP, "media", "clip.mp4"))
PT = [("media/voice.mp3", 0.0, 16.0, 0.0, 1.0, ' id="vo"')]
for i, (pre, t, v) in enumerate([("whoosh-cc0", 0.5, .3), ("impact-cc0", 2.2, .4), ("pop-cc0", 4.0, .25), ("ding-cc0", 6.3, .3),
                                 ("click-cc0", 8.0, .3), ("swoosh-cc0", 9.7, .3), ("impact-cc0", 12.4, .4), ("whoosh-cc0", 14.8, 1.7)]):
    f = lib(pre, i); shutil.copy(f, os.path.join(HFP, "media", os.path.basename(f)))
    PT.append(("media/" + os.path.basename(f), t, 1.2, 0.0, v, f' id="sx{i}"' if i % 2 else ""))   # id-less clips too (stickman / 3D)
PT.append(("media/clip.mp4", 10.5, 3.0, 4.25, 0.5, ' id="cl"'))       # a clip from inside its file (data-media-start)


def page(tracks, total=16.0):
    return ('<!doctype html><html><body>\n<div id="root" data-composition-id="main" data-start="0" data-duration="%.3f" data-width="1080" data-height="1920">\n'
            % total + "\n".join(f'  <audio{i} class="clip" data-start="{t:.3f}" data-duration="{d}" data-track-index="{30 + k}" src="{s}"'
                                + (f' data-media-start="{ms}"' if ms else "") + f' data-volume="{v}"></audio>' for k, (s, t, d, ms, v, i) in enumerate(tracks))
            + '\n  <div id="x" class="clip" data-start="0" data-duration="1" data-track-index="1"></div>\n</div>\n</body></html>\n')


def exact_sum(tracks, total=16.0, base=None):
    """the clips added up in numpy (each decoded on its own: from its media start, for its duration, x volume (clamped to 1 like
    HyperFrames), at adelay's sample of round(start * 1000) ms)"""
    y = np.zeros((int(round(total * 48000)), 2))
    for s, t, d, ms, v, _ in tracks:
        p = os.path.join(base or HFP, s)
        up = "pan=stereo|c0=c0|c1=c0," if FM._channels(p) == 1 else "aformat=channel_layouts=stereo,"
        raw = subprocess.run(["ffmpeg", "-v", "error"] + (["-ss", f"{ms:g}", "-t", f"{d:g}"] if ms else []) + ["-i", p, "-map", "0:a:0", "-af",
                              f"aresample=48000,{up}atrim=0:{d:.6f}", "-f", "f32le", "-c:a", "pcm_f32le", "-"], capture_output=True).stdout
        x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64) * min(1.0, v)
        o = FM.adelay_samples(int(round(t * 1000)))
        n = max(0, min(len(x), len(y) - o)); y[o:o + n] += x[:n]
    return y


SRC = page(PT)
open(os.path.join(HFP, "index.html"), "w", encoding="utf-8").write(SRC)
REF = exact_sum(PT)
Q16 = 0.5 / 32768 + 1e-6                                               # the kept premix is 16-bit: within half a step of the exact sum
outs, stuck_n = [], 0
for i in range(RUNS):
    open(os.path.join(HFP, "index.html"), "w", encoding="utf-8").write(SRC)
    LOG.clear()
    pm, txt = quiet(FM.hf_premix, HFP)
    outs.append(dec(pm)); stuck_n += sum(l["stuck"] for l in LOG)
mx = max(float(np.abs(o[:len(REF)] - REF[:len(o)]).max()) for o in outs)
ok(pm and all(len(o) == len(REF) for o in outs) and mx < Q16 and stuck_n == 0 and all(np.array_equal(outs[0], o) for o in outs[1:]),
   f"a page with a voice, 8 sounds and a clip from inside its file: ONE premixed track = the exact sum of its clips (max diff {mx:.2g}: "
   f"under half a 16-bit step) "
   f"in {RUNS} of {RUNS} runs, never stuck, the same samples every run")
import soundfile as sf                                                 # noqa: E402
inf = sf.info(pm)
qf, q_ff, q_my = (os.path.join(TMP, n) for n in ("q_f32.wav", "q_ff16.wav", "q_my16.wav"))
ff("-f", "lavfi", "-i", "aevalsrc=exprs=1.3*sin(2*PI*997*t)*random(0)|0.6*sin(2*PI*1999*t)+0.3*random(1)-0.15:s=48000:d=3", "-c:a", "pcm_f32le", qf)
ff("-i", qf, "-c:a", "pcm_s16le", q_ff)                                   # ffmpeg's own float -> 16-bit (what HyperFrames' decode does)
FM.save16(qf, q_my)
same16 = np.array_equal(sf.read(q_ff, dtype="int16")[0], sf.read(q_my, dtype="int16")[0])
ok(inf.subtype == "PCM_16" and inf.channels == 2 and inf.samplerate == 48000 and same16
   and not [f for f in os.listdir(HFP) if f.startswith(FM.PREMIX + ".")],
   f"the kept premix is 16-bit ({os.path.getsize(pm) / 1e6 / 16 * 60:.1f} MB per minute of page, 23 as float) = the very samples "
   f"ffmpeg's own 16-bit conversion (HyperFrames' decode) gives, bit for bit, clipping included; no float / temp file left beside it")
H = open(os.path.join(HFP, "index.html"), encoding="utf-8").read()
aud = re.findall(r"<audio\b[^>]*>", H)
ok(len(aud) == len(PT) + 1 and sum('data-hidden="yta-premix" muted' in a for a in aud) == len(PT) and H.count("data-yta-premix") == 1
   and H.count(" muted") == len(PT) and not re.search(r'<audio id="yta-premix"[^>]*muted', H)
   and re.search(r'<audio id="yta-premix"[^>]*src="yta_premix.wav"[^>]*data-volume="1"', H) and "sound: 10 audio clips premixed" in txt
   and re.sub(FM.HIDDEN_RE, "", re.sub(r'<audio id="yta-premix"[^>]*></audio>\s*', "", H)) == SRC,
   "the page: every clip kept with data-hidden + muted (HyperFrames' compile step and its browser probe skip those - without "
   "muted the probe added them back: the sound doubled), one premix clip plays; nothing else touched")
tg = PR._tags(os.path.join(HFP, "index.html"))
ok(tg and len(tg) == len(PT) and not any(t[0].endswith(FM.PREMIX) for t in tg) and sorted(round(t[1], 3) for t in tg) == sorted(round(t[1], 3) for t in PT),
   "the Premiere export still reads every layer of the page (the premix clip is skipped)")
st = os.stat(os.path.join(HFP, FM.PREMIX)).st_mtime_ns
again, txt2 = quiet(FM.hf_premix, HFP)
ok(again == pm and open(os.path.join(HFP, "index.html"), encoding="utf-8").read() == H and os.stat(os.path.join(HFP, FM.PREMIX)).st_mtime_ns == st,
   "a second call changes nothing (the same clips: the premix is kept)")
PT2 = list(PT); PT2[3] = PT2[3][:4] + (0.8,) + PT2[3][5:]
CH = H.replace(f'src="{PT[3][0]}" data-volume="{PT[3][4]}"', f'src="{PT[3][0]}" data-volume="0.8"')
open(os.path.join(HFP, "index.html"), "w", encoding="utf-8").write(CH)
pm3, _ = quiet(FM.hf_premix, HFP)
H3 = open(os.path.join(HFP, "index.html"), encoding="utf-8").read()
m3 = float(np.abs(dec(pm3) - exact_sum(PT2)).max())
ok(H3.count("data-yta-premix") == 1 and H3.count('data-hidden="yta-premix" muted') == len(PT) and H3.count('data-hidden="yta-premix" data-hidden') == 0
   and H3.count(" muted") == len(PT) and m3 < Q16 and 'data-volume="0.8" data-hidden="yta-premix" muted' in H3,
   "a page whose clip changed after a premix (an edit + rebuild in place): premixed again from the new clips, no double marks")
one_p = os.path.join(TMP, "hfone"); os.makedirs(os.path.join(one_p, "media")); shutil.copy(VOICE, os.path.join(one_p, "media", "voice.mp3"))
src1 = page(PT[:1]); open(os.path.join(one_p, "index.html"), "w", encoding="utf-8").write(src1)
r1, _ = quiet(FM.hf_premix, one_p)
ok(r1 is None and open(os.path.join(one_p, "index.html"), encoding="utf-8").read() == src1 and not os.path.exists(os.path.join(one_p, FM.PREMIX)),
   "a page with one clip (Shorts / Facecam / Head Cast: one premixed track already) is left as it is")
# a Clipper-shaped page (a real one froze ffmpeg 9.0.2 both ways, 3 runs of 3): 9 sounds FIRST (some at 44.1 kHz), the voice LAST, an
# mp3 exactly the page's length - the amix ended with an open-ended pad cut by atrim: ffmpeg wrote the whole mix and never exited
CP = os.path.join(TMP, "hfclipper"); os.makedirs(os.path.join(CP, "m"))
CT = 41.08
ff("-f", "lavfi", "-i", f"aevalsrc=exprs=0.3*sin(2*PI*220*t)|0.3*sin(2*PI*230*t):s=48000:d={CT}", "-c:a", "libmp3lame", os.path.join(CP, "m", "vo.mp3"))
CPT = []
for i, (t, sr, ln) in enumerate([(4.683, 48000, .429), (12.23, 48000, .204), (17.35, 44100, .615), (23.55, 44100, 1.625), (28.9, 44100, 8.608),
                                 (30.32, 48000, 1.824), (34.28, 48000, .964), (35.87, 48000, 1.28), (0.0, 48000, 1.079)]):
    ff("-f", "lavfi", "-i", f"aevalsrc=exprs=0.5*sin(2*PI*{500 + 60 * i}*t)*exp(-3*t)|0.5*sin(2*PI*{520 + 60 * i}*t)*exp(-3*t):s={sr}:d={ln}",
       os.path.join(CP, "m", f"s{i}.wav"))
    CPT.append((f"m/s{i}.wav", t, 1.2, 0.0, 0.2, f' id="sx{i + 1}"'))
CPT.append(("m/vo.mp3", 0.0, CT, 0.0, 1.0, ' id="vo"'))
CSRC = page(CPT, CT)
CREF = exact_sum(CPT, CT, base=CP)


def clean_cp():
    open(os.path.join(CP, "index.html"), "w", encoding="utf-8").write(CSRC)
    for f in os.listdir(CP):
        if f.startswith("yta_"):
            os.remove(os.path.join(CP, f))


if FM.graph_first():                                                   # the yardstick: the open-ended pad, graph file only, 6-s stall limit
    st0, pad0 = FM.STALL_S, FM.pad_to
    FM.STALL_S, FM.pad_to, FM.WAY = 6, (lambda total, rate=48000: "apad"), "graph"
    froze = 0
    try:
        for i in range(2):
            clean_cp(); LOG.clear()
            quiet_err(FM.hf_premix, CP, "[test]", True)
            froze += any(l["stuck"] for l in LOG)
    finally:
        FM.STALL_S, FM.pad_to, FM.WAY = st0, pad0, None
    print(f"  (yardstick: the old open-ended pad froze on this page in {froze} of 2 tries on ffmpeg {MAJOR or 'git'})")
outs, stuck_n, t0 = [], 0, time.time()
for i in range(RUNS):
    clean_cp(); LOG.clear()
    pc, txt = quiet(FM.hf_premix, CP)
    outs.append(dec(pc) if pc else None); stuck_n += sum(l["stuck"] for l in LOG)
secs = (time.time() - t0) / RUNS
mx = max(float(np.abs(o[:len(CREF)] - CREF[:len(o)]).max()) if o is not None else 9.0 for o in outs)
ok(all(o is not None and len(o) == len(CREF) for o in outs) and stuck_n == 0 and mx < Q16 and all(np.array_equal(outs[0], o) for o in outs[1:]),
   f"a Clipper-shaped page (9 sounds first, the voice last, exactly the page's length): premixed in {RUNS} of {RUNS} runs "
   f"(~{secs:.0f} s each), the watchdog never fired, = the exact sum (max diff {mx:.2g}: under half a 16-bit step), the same samples every run")
real_rw = FM.run_watched


def stuck_after(args, n=0, *a, **k):                                   # the mix runs (a half-written output stays) and then "gets stuck"
    r = real_rw(args, n, *a, **k)
    return (r[0] or 1, r[1], True) if any(x in args for x in FM.GRAPH_OPTS) else r


clean_cp()
FM.run_watched = stuck_after
try:
    rf, ef, tf = quiet_err(FM.hf_premix, CP, "[test]")
finally:
    FM.run_watched = real_rw
ok(rf is None and ef is None and "premix failed" in tf and not [f for f in os.listdir(CP) if f.startswith("yta_")]
   and open(os.path.join(CP, "index.html"), encoding="utf-8").read() == CSRC,
   "a premix that fails (stuck both ways) leaves the page as it was and no half-written premix / graph file in its folder")
shutil.rmtree(CP, ignore_errors=True)

# over full scale: a steady 0.6 tone + a 0.15-s 0.6 hit at 2 s (they add up to 1.2 there) -> only that moment held under full scale
loud = os.path.join(TMP, "hfloud"); os.makedirs(os.path.join(loud, "media"))
ff("-f", "lavfi", "-i", "aevalsrc=exprs=0.6*sin(2*PI*200*t)|0.6*sin(2*PI*200*t):s=48000:d=4", os.path.join(loud, "media", "tone0.wav"))
ff("-f", "lavfi", "-i", "aevalsrc=exprs=0.6*sin(2*PI*200*t)|0.6*sin(2*PI*200*t):s=48000:d=0.15", os.path.join(loud, "media", "tone1.wav"))
LT = [("media/tone0.wav", 0.0, 4.0, 0.0, 1.0, ""), ("media/tone1.wav", 2.0, 0.15, 0.0, 1.0, "")]
open(os.path.join(loud, "index.html"), "w", encoding="utf-8").write(page(LT, 4.0))
pl, tl = quiet(FM.hf_premix, loud)
yl, xl = dec(pl), exact_sum(LT, 4.0, base=loud)
reach = int((FM.HOLD_S + 2 * FM.RAMP_S) * 48000) + 4
far = np.ones(len(xl), bool); far[int(2.0 * 48000) - reach:int(2.15 * 48000) + reach] = False
rms = lambda z: 20 * np.log10(np.sqrt(np.mean(z ** 2)))
whole = 20 * np.log10(np.abs(xl).max() / FM.CEILING)                   # what turning the whole page down would cost
ok(pl and len(yl) == len(xl) and 0.99 < np.abs(yl).max() <= 0.99901 and "held just under it" in tl
   and float(np.abs(yl[far] - xl[far]).max()) < Q16 and abs(rms(yl) - rms(xl)) < 0.25 * whole and np.abs(xl[~far]).max() > 1.1,
   f"two clips that add up over full scale for 0.15 s (peak {np.abs(xl).max():.2f}): only that moment is held under it (peak "
   f"{np.abs(yl).max():.3f}, never clipped); everything else = the exact sum, sample for sample (loudness of these 4 s "
   f"{rms(yl) - rms(xl):+.2f} dB - the whole page turned down: -{whole:.1f} dB, quieter than the parts next to it)")

# ------------------------------------------------------------------ 5. What's new
wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
ids = [e["id"] for e in wn]
fx = wn[ids.index("2026-10-26-mix-freeze-fix")] if "2026-10-26-mix-freeze-fix" in ids else {}
feats = [i for i, e in enumerate(wn[:ids.index(fx["id"])] if fx else []) if not e["title"].startswith("Fix:")]
ok(fx and fx["title"].startswith("Fix:") and fx["items"] and fx["try"] and feats                    # newer Fix entries may sit above it
   and all(e["title"].startswith("Fix:") for e in wn[max(feats) + 1:ids.index(fx["id"])])
   and not any(x in json.dumps(fx) for x in (".py", "amovie", "ffmpeg", "FFmpeg", "LUFS", "-filter", "HyperFrames")) and len(set(ids)) == len(ids),
   "What's new: a plain-words Fix entry below the feature entries, among the fixes")

shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)")
