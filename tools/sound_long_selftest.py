"""Long videos and the sound pass - dry run (no YouTube, no agent, no render): every file goes to a temp folder, the "renders" are
short ffmpeg test clips (a tone with pauses on a colour) and the sounds are copies of the shipped library in a folder whose name
holds every character a filter graph treats specially (' [ ] , ; + spaces and an accent). The shipped library is only read.

  .venv\\Scripts\\python.exe tools\\sound_long_selftest.py        -> "ALL OK (N checks)" or the first failed check

What it checks (two long-video bugs, 2026-10-25):
1. THE MIX of a video with too many sounds for one command line (Windows stops at 32,767 characters; an 18-min video has ~170
   sounds, a 31-min one ~530): the graph comes from sound/mix_graph.txt, every sound is opened inside it and the effects are added
   up in sub-mixes that never sound at the same time - the SAME mix as the one-command mix (voice / effects / music stems and the
   final sample-identical): with the voice file as the duck key and without it (the speech-gated soundtrack), "until" cut / seconds
   / full, peak / start alignment, layered sounds, a file name with ' [ ] , ;, a music bed with a stop + a lift; --stems; "Without
   sound effects" (no cues); EARS' effects stem; the ffmpeg 5 / 6 option (-filter_complex_script) and the retry with the other
   spelling; adelay's own sample count; where the sub-mixes split; a sound whose file starts before 0 s. The yardstick = the one
   command, forced (on ffmpeg 7+ it can hang near the end: tried up to 3 times).
   WHICH WAY (review fix 2026-10-25): ffmpeg 7+ hangs on the one command (9.0.2: 4 runs of 4 on a 20-s project), so every mix
   there goes through the graph file; ffmpeg 5 / 6 keep the one command; a stuck mix (its output time frozen for MIX_STALL_S) is
   stopped and mixed again the other way, a graph-file failure falls back to one command, a real one-command error stops as
   before; the watchdog on real ffmpeg processes (a frozen one is stopped, a slow one that moves is not). A master over -1 dBTP
   (a dense 31-min mix came out at +1.1) gets the gain + limiter pass at -2 dBFS; a normal one is left as it was.
2. A FAKE 600-SOUND MIX (a ~35-min video's worth): its command line stays far under the Windows limit (the old one-input-per-sound
   command would not) and ffmpeg really mixes it to -14 LUFS.
3. THE BRIEF of a 25-min video: no line over 1,400 characters (Claude Code's Read tool cuts a line at 2,000 - the word times used to
   be ONE ~40 KB line, so the sound agent saw only the first minutes), every word time present (one line per sentence), the
   "read it all, in parts" note on top with the exact parts (each under the Read tool's 25,000 tokens, estimated on the safe side:
   word-time and library lines are 2-15x denser than the rest, so "N lines at a time" never fits all) and where the word times
   are; "long" = over ~20k tokens or 1,900 lines (one test for brief.md and gaps.md); gaps.md the same; a short video's brief
   has no note."""
import contextlib, io, json, os, re, shutil, subprocess, sys, tempfile, time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
for k in ("YTA_NO_EARS", "YTA_EARS_LISTEN"):
    os.environ.pop(k, None)
TMP = tempfile.mkdtemp(prefix="sound_long_selftest_")
PROJ = os.path.join(TMP, "projects"); os.makedirs(PROJ)

from studio import sounddesign as SDN, ears as EARS                  # noqa: E402
LIB = os.path.join(ROOT, "library", "sfx")
WEIRD = os.path.join(TMP, "sfx lib é, [x]; it's")                 # the sounds' folder: every graph-special character + an accent
shutil.copytree(LIB, WEIRD, ignore=shutil.ignore_patterns("PEAKS.json", "*.md", "*.txt"))   # PEAKS.json is measured anew in TMP
SDN.P = lambda slug, *a: os.path.join(PROJ, SDN._proj(slug), *a)
SDN.SFX, SDN.WEB, SDN.LOCAL, SDN.MUSIC = WEIRD, os.path.join(TMP, "sfx_web"), os.path.join(TMP, "sfx_local"), os.path.join(TMP, "music_web")
for d in (SDN.WEB, SDN.LOCAL, SDN.MUSIC):
    os.makedirs(d, exist_ok=True)
WIN_MAX = 32767                                                    # CreateProcess: the longest Windows command line

N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")


def out_of(fn, *a, **k):
    """stdout of a call (SystemExit -> its message appended)"""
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


VOICE = "aevalsrc=exprs=0.35*sin(2*PI*220*t)*lt(mod(t\\,2)\\,1.4):s=48000:d={d}"     # a 'voice': 1.4 s on, 0.6 s off


def render(slug, secs, voice_file=True):
    """a test render (a colour + the tone voice) + its words (3 per 2 s) + voice.mp3 (the duck key) when asked"""
    p = os.path.join(PROJ, slug)
    os.makedirs(os.path.join(p, "out"), exist_ok=True)
    v = os.path.join(p, "out", "video.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x224466:s=320x180:d=%d:r=25" % secs, "-f", "lavfi", "-i",
                    VOICE.format(d=secs), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", v], check=True)
    if voice_file:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", VOICE.format(d=secs), "-c:a", "libmp3lame", os.path.join(p, "voice.mp3")], check=True)
    W, k = [], 0
    for b in range(0, secs - 1, 2):
        for j, x in enumerate(("we", "sail", "north.")):
            W.append({"w": x, "s": round(b + 0.05 + 0.45 * j, 2), "e": round(b + 0.45 + 0.45 * j, 2)}); k += 1
    w(os.path.join(p, "words.json"), {"words": W})
    return v


def dec(p):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vn", "-af", "pan=stereo|c0=c0|c1=c1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype("float64")


def same(a, b):
    """(max |a - b| over the common length, residual vs signal in dB) of two decoded files"""
    import numpy as np
    x, y = dec(a), dec(b)
    n = min(len(x), len(y))
    d = x[:n] - y[:n]
    rel = 20 * np.log10((np.sqrt(np.mean(d ** 2)) + 1e-30) / (np.sqrt(np.mean(x[:n] ** 2)) + 1e-30))
    return float(np.abs(d).max()), float(rel), len(x), len(y)


MIXES, _run_mix = [], SDN._run_mix


def rec(args, *a, **k):
    """SDN._run_mix that records every ffmpeg MIX command (as built, before the progress options); a FORCED way (SDN.MIX_PATH: no
    other way is tried) that gets stuck raises RuntimeError, so a yardstick run can be tried again"""
    MIXES.append(list(args))
    rc, err, stuck = _run_mix(args, *a, **k)
    if stuck and SDN.MIX_PATH:
        raise RuntimeError(f"the ffmpeg mix ({SDN.MIX_PATH}) got stuck")
    return rc, err, stuck


def apply_rec(*a, **k):
    """(printed text, the mix commands) of one apply"""
    MIXES.clear()
    SDN._run_mix = rec
    try:
        txt = out_of(SDN.apply, *a, **k)
    finally:
        SDN._run_mix = _run_mix
    return txt, [list(m) for m in MIXES]


def one_cmd(*a, **k):
    """apply forced onto the ONE command (one -i per sound, the graph inline) = the yardstick the graph file must equal. On ffmpeg
    7+ that command can hang near the end (why apply mixes from the graph file there): stopped after 30 s without output and
    tried again, 3 times at most -> (printed text, mix commands, tries) or None (stuck every time)"""
    SDN.MIX_PATH, SDN.MIX_STALL_S = "one", 30
    try:
        for n in range(1, 4):
            try:
                return apply_rec(*a, **k) + (n,)
            except RuntimeError:
                pass
        return None
    finally:
        SDN.MIX_PATH, SDN.MIX_STALL_S = None, 120


def keep_stems(slug, tag):
    out = {}
    for n in ("voice", "fx", "music"):
        p = SDN.SD(slug, f"stem_{n}.wav")
        if os.path.exists(p):
            out[n] = os.path.join(TMP, f"{tag}_stem_{n}.wav"); os.replace(p, out[n])
    return out


def lib(prefix, k=0):
    fs = sorted(f for f in os.listdir(WEIRD) if f.startswith(prefix) and f.endswith(".wav"))
    return fs[k % len(fs)]


# ------------------------------------------------------------------ 1. the long-video mix = the one-command mix
print("the mix: one command vs the graph file (every sound opened inside it)")
ODD = "it's [odd], name; test.wav"                                 # a library file name with ' [ ] , ;
shutil.copy(os.path.join(WEIRD, lib("pop-cc0")), os.path.join(WEIRD, ODD))
bed = os.path.join(SDN.MUSIC, "Test Bed.mp3")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=frequency=330:sample_rate=48000:duration=30", "-f", "lavfi", "-i",
                "sine=frequency=495:sample_rate=48000:duration=30", "-filter_complex", "[0:a][1:a]amix=inputs=2,volume=0.6,tremolo=f=2:d=0.5[a]",
                "-map", "[a]", "-c:a", "libmp3lame", bed], check=True)
CUES = [{"t": 0.6, "file": lib("whoosh-cc0"), "vol": 0.3, "why": "whoosh"},
        {"t": 1.6, "file": lib("impact-cc0"), "vol": 0.5, "why": "hit", "until": 2.3},
        {"t": 6.4, "file": lib("riser-cc0"), "vol": 0.3, "why": "riser", "until": "full"},
        {"t": 4.3, "file": lib("pop-cc0", 1), "vol": 0.25, "why": "pop (until the cut)"},
        {"t": 5.0, "file": lib("crowd-football"), "vol": 0.2, "why": "a bed from its start", "align": "start"},
        {"t": 7.3, "file": ODD, "vol": 0.3, "why": "an odd file name"},
        {"t": 8.8, "file": lib("ding-cc0"), "vol": 0.3, "why": "ding"},
        {"t": 10.2, "file": lib("whoosh-cc0", 1), "vol": 0.3, "why": "whoosh", "until": "full"},
        {"t": 10.25, "file": lib("impact-cc0", 1), "vol": 0.4, "why": "layer"},
        {"t": 12.6, "file": lib("click-cc0"), "vol": 0.2, "why": "click"},
        {"t": 14.0, "file": lib("swoosh-cc0"), "vol": 0.3, "why": "swoosh"},
        {"t": 16.4, "file": lib("impact-cc0", 2), "vol": 0.45, "why": "last hit", "until": 18.0}]
MUS = {"file": "Test Bed.mp3", "db": -22, "from": 0, "to": 20, "stops": [[9.0, 1.2]], "lifts": [14.0], "tail": True}
CUTS = [2.0, 6.0, 9.5, 13.0, 16.5]
res, CAP = {}, []
for slug, voice_file in (("long-eq-voice", True), ("long-eq-gate", False)):
    v = render(slug, 20, voice_file)
    w(SDN.SD(slug, "cues.json"), {"v": 2, "cues": CUES, "music": MUS})
    w(SDN.SD(slug, "cuts.json"), CUTS)
    key = "the voice file as the duck key" if voice_file else "no voice file: the speech-gated soundtrack as the duck key"
    one = one_cmd(slug, v, os.path.join(TMP, f"{slug}_one.mp4"), stems=True)     # the yardstick: the one command
    ok(one is not None, f"{key}: the one-command yardstick mixed ({one[2] if one else 3} tr{'y' if one and one[2] == 1 else 'ies'}: "
       "on ffmpeg 7+ it can hang near the end)")
    a_txt, a_cmd, _ = one
    a_st = keep_stems(slug, f"{slug}_one")
    SDN.CMD_MAX, cm0, real_mix = 50, SDN.CMD_MAX, SDN._mix         # force the long-video path on this 12-sound mix
    SDN._mix = lambda *a: (CAP.append(a), real_mix(*a))[1]          # (+ keep what apply hands the mix, for the routing checks)
    try:
        b_txt, b_cmd = apply_rec(slug, v, os.path.join(TMP, f"{slug}_long.mp4"), stems=True)
    finally:
        SDN.CMD_MAX, SDN._mix = cm0, real_mix
    b_st = keep_stems(slug, f"{slug}_long")
    res[slug] = (a_txt, a_cmd, a_st, b_txt, b_cmd, b_st)
    graph = open(SDN.SD(slug, "mix_graph.txt"), encoding="utf-8").read()
    ok(len(a_cmd) == 1 and "-filter_complex" in a_cmd[0] and a_cmd[0].count("-i") == len(CUES) + 3,
       f"{key}: the one command (ffmpeg 5 / 6's normal mix): one -i per sound, the graph inline")
    ok(len(b_cmd) == 1 and "mix_graph.txt" in b_txt and b_cmd[0].count("-i") == 3 and graph.count("amovie=") == len(CUES)
       and not any(c in b_cmd[0] for c in [os.path.join(WEIRD, x["file"]) for x in CUES]) and SDN._ff_file(os.path.join(WEIRD, ODD)) in graph,
       f"{key}: the graph file (a long video, or any mix on ffmpeg 7+) - sound/mix_graph.txt, {len(CUES)} sounds opened inside it "
       "(the folder / file names with ' [ ] , ; escaped), 3 inputs on the command line")
    for n in ("voice", "fx", "music"):
        mx, rel, la, lb = same(a_st[n], b_st[n])
        ok(mx == 0.0 and abs(la - lb) <= 48000 * 0.2, f"  ... {n} stem sample-identical (max diff {mx}, {la} / {lb} samples)")
    mx, rel, la, lb = same(os.path.join(TMP, f"{slug}_one.mp4"), os.path.join(TMP, f"{slug}_long.mp4"))
    l1, l2 = SDN._lufs(os.path.join(TMP, f"{slug}_one.mp4")), SDN._lufs(os.path.join(TMP, f"{slug}_long.mp4"))
    ok(la == lb and abs(l1 - l2) <= 0.1 and abs(l2 + 14) <= 0.6 and rel < -60,
       f"  ... the final: same length ({la} samples), {l1} / {l2} LUFS, null test {rel:.0f} dB (max diff {mx:.2g})")

# which way a mix goes, and a mix that gets stuck or fails (no real ffmpeg run: a stand-in _run_mix answers)
full, parts, spans, slug_ = CAP[0]
real_major, real_run_mix, ANS, RAN = SDN._ff_major, SDN._run_mix, [], []
SDN._run_mix = lambda args, *a, **k: (RAN.append(args), ANS.pop(0) if ANS else (0, "", False))[1]


def route(major, answers=(), cmd_max=30000):
    RAN.clear(); ANS[:] = list(answers)
    SDN._ff_major, SDN.CMD_MAX = (lambda: major), cmd_max
    try:
        t = out_of(SDN._mix, full, parts, spans, slug_)
    finally:
        SDN._ff_major, SDN.CMD_MAX = real_major, 30000
    return t, ["one" if r is full else ("graph:" + ("script" if "-filter_complex_script" in r else "new")) for r in RAN]


try:
    r6, r7, r9, r0 = route(6), route(7), route(9), route(0)
    ok(r6[1] == ["one"] and r7[1] == r9[1] == r0[1] == ["graph:new"] and not any("too long" in r[0] for r in (r6, r7, r9, r0)),
       "a normal-size mix: one command on ffmpeg 5 / 6, the graph file on ffmpeg 7+ and git builds (quietly)")
    t, ran = route(6, cmd_max=50)
    ok(ran == ["graph:script"] and "too long for Windows" in t, "too long for one command line: the graph file on any ffmpeg (and it says why)")
    STUCK = (1, "", True)
    t, ran = route(6, [STUCK])
    ok(ran == ["one", "graph:script"] and "stopped moving" in t and "EXIT" not in t,
       "ffmpeg 5 / 6: a one-command mix that gets stuck is stopped and mixed again from the graph file")
    t, ran = route(9, [STUCK])
    ok(ran == ["graph:new", "one"] and "EXIT" not in t, "ffmpeg 7+: a graph-file mix that gets stuck is mixed again as one command")
    t, ran = route(9, [STUCK], cmd_max=50)
    ok(ran == ["graph:new", "graph:new"] and "EXIT" not in t, "too long for one command: a stuck mix is run from the graph file once more")
    t, ran = route(9, [STUCK, STUCK])
    ok(len(ran) == 2 and "EXIT: mix failed: ffmpeg got stuck" in t, "stuck twice: apply stops with 'mix failed: ffmpeg got stuck' (Autopilot retries)")
    t, ran = route(9, [(1, "[AVFilterGraph] No such filter: 'amovie'", False)])
    ok(ran == ["graph:new", "one"] and "EXIT" not in t, "an ffmpeg without amovie: the graph-file mix fails -> one command")
    t, ran = route(6, [(1, "Error opening input file x.wav", False)])
    ok(ran == ["one"] and "EXIT: mix failed: Error opening input file" in t, "a real error of the one command: stops at once with ffmpeg's message (as before)")
    SDN.MIX_PATH = "one"
    t, ran = route(9, [STUCK])
    ok(ran == ["one"] and "got stuck" in t, "a forced way (MIX_PATH, the selftests' yardstick) is never swapped for the other")
finally:
    SDN._run_mix, SDN.MIX_PATH = real_run_mix, None

# the watchdog on real ffmpeg processes: one that never moves is stopped (after the opening allowance of its sounds); a slow one
# that moves is not
SDN.MIX_STALL_S, SDN.MIX_OPEN_S, SDN.MIX_POLL_S = 3, 0.5, 0.5
try:
    t0 = time.time()
    rc, err, stuck = SDN._run_mix(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                                   "-af", "arealtime=speed=0.0005,atrim=start=0.5", "-t", "5", "-f", "null", "-"], 6)
    t_stuck = time.time() - t0
    t0 = time.time()
    rc2, err2, stuck2 = SDN._run_mix(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-af", "arealtime",
                                     "-t", "7", "-f", "null", "-"])
    t_slow = time.time() - t0
finally:
    SDN.MIX_STALL_S, SDN.MIX_OPEN_S, SDN.MIX_POLL_S = 120, 1.0, 2
ok(stuck and rc != 0 and 5.5 <= t_stuck < 20 and not stuck2 and rc2 == 0 and t_slow > 6,
   f"the watchdog: an ffmpeg that never moves is stopped after {t_stuck:.0f} s (3 s + 0.5 s for each of its 6 sounds to open); "
   f"a slow mix that moves runs its {t_slow:.0f} s to the end (stall limit 3 s)")

# the master's true peak (review fix): a mix that comes out over -1 dBTP gets the gain + limiter pass at -2 dBFS
slug = "long-eq-voice"
v = os.path.join(PROJ, slug, "out", "video.mp4")
w(SDN.SD(slug, "cues.json"), {"v": 2, "cues": CUES, "music": MUS})
real_lufs, PASS, real_sp = SDN._lufs, [], subprocess.run
FIRST = []


def hot_lufs(p, tp=False):
    """the first measurement after the mix says +0.5 dBTP (a dense long mix measured +1.1); every other one is real"""
    r = real_lufs(p, tp)
    if tp and not FIRST:
        FIRST.append(r)
        return r[0], 0.5
    return r


def rec_pass(args, *a, **k):
    if isinstance(args, list) and "-af" in args and "alimiter" in " ".join(args):
        PASS.append(args[args.index("-af") + 1])
    return real_sp(args, *a, **k)


subprocess.run = rec_pass
try:
    apply_rec(slug, v, os.path.join(TMP, "normal_tp.mp4"))
finally:
    subprocess.run = real_sp
lu_n, pass_n = SDN._lufs(os.path.join(TMP, "normal_tp.mp4"), tp=True), list(PASS)
SDN._lufs, subprocess.run, PASS[:] = hot_lufs, rec_pass, []
try:
    t_tp, _ = apply_rec(slug, v, os.path.join(TMP, "hot_tp.mp4"))
finally:
    SDN._lufs, subprocess.run = real_lufs, real_sp
lu_tp = SDN._lufs(os.path.join(TMP, "hot_tp.mp4"), tp=True)
ok(not pass_n and lu_n[1] is not None and lu_n[1] <= -1.0 and len(PASS) == 1 and "alimiter=limit=0.79" in PASS[0] and lu_tp[1] is not None
   and lu_tp[1] <= -1.0 and abs(lu_tp[0] + 14) <= 0.6,
   f"a master over -1 dBTP gets the limiter pass at -2 dBFS (now {lu_tp[0]} LUFS, {lu_tp[1]} dBTP); a normal one ({lu_n[1]} dBTP) is left as it was")

# --stems / no effects / EARS / the ffmpeg 5-6 spelling, on the long path
slug = "long-eq-voice"
v = os.path.join(PROJ, slug, "out", "video.mp4")
SDN.CMD_MAX = 50
try:
    w(SDN.SD(slug, "cues.json"), {"v": 2, "cues": [], "music": MUS})       # "Without sound effects": the voice + the bed, nothing placed
    t_ns, c_ns = apply_rec(slug, v, os.path.join(TMP, "nosfx_long.mp4"), no_sfx=True)
    SDN.CMD_MAX = 30000
    ok(one_cmd(slug, v, os.path.join(TMP, "nosfx_one.mp4"), no_sfx=True) is not None, "Without sound effects: the one-command yardstick mixed")
    SDN.CMD_MAX = 50
    mx, rel, la, lb = same(os.path.join(TMP, "nosfx_one.mp4"), os.path.join(TMP, "nosfx_long.mp4"))
    ok("no sound effects placed" in t_ns and len(c_ns) == 1 and "amovie" not in open(SDN.SD(slug, "mix_graph.txt"), encoding="utf-8").read()
       and la == lb and rel < -60 and abs(SDN._lufs(os.path.join(TMP, "nosfx_long.mp4")) + 14) <= 0.6,
       f"Without sound effects (no cues) on the graph-file path: the same voice + bed master (null test {rel:.0f} dB)")
    w(SDN.SD(slug, "cues.json"), {"v": 2, "cues": CUES, "music": MUS})
    HEARD, real_av, real_listen = [], EARS.available, SDN.listen
    EARS.available = lambda *a, **k: True
    SDN.listen = lambda s, out, stem=None, **k: HEARD.append((stem, os.path.isfile(stem or ""), os.path.getsize(stem) if stem and os.path.isfile(stem) else 0))
    try:
        t_e, c_e = apply_rec(slug, v, os.path.join(TMP, "ears_long.mp4"), ears=True)
    finally:
        EARS.available, SDN.listen = real_av, real_listen
    ok(len(HEARD) == 1 and HEARD[0][1] and HEARD[0][2] > 100000 and not os.path.exists(SDN.SD(slug, SDN.EARS_STEM)) and "mix_graph.txt" in t_e,
       "EARS (apply --ears) on the long path: the effects stem is written for the listen and removed after")
    SDN._ff_major, real_major = (lambda: 6), SDN._ff_major
    try:
        t_6, c_6 = apply_rec(slug, v, os.path.join(TMP, "ff6_long.mp4"))
    finally:
        SDN._ff_major = real_major
    major = real_major()
    if major == 0 or major >= 8:                                   # an ffmpeg without -filter_complex_script: the retry
        ok(len(c_6) == 2 and "-filter_complex_script" in c_6[0] and "-/filter_complex" in c_6[1] and os.path.isfile(os.path.join(TMP, "ff6_long.mp4")),
           f"ffmpeg 5 / 6 spelling (-filter_complex_script) first; this ffmpeg {major or 'git'} refuses it -> the retry with -/filter_complex mixes it")
    else:
        ok("-filter_complex_script" in c_6[0] and os.path.isfile(os.path.join(TMP, "ff6_long.mp4")),
           f"ffmpeg 5 / 6 spelling (-filter_complex_script): this ffmpeg {major} takes it")
    ok(("-/filter_complex" if (major == 0 or major >= 7) else "-filter_complex_script") in res[slug][4][0],
       f"the option the installed ffmpeg ({major or 'a git build'}) understands is picked first")
    PRE = lib("whoosh-cc0", 1)                                     # a whoosh lined up by its peak at 0.3 s: the file starts before 0 s
    pk = SDN.peak_info(os.path.join(WEIRD, PRE))["peak"]
    w(SDN.SD(slug, "cues.json"), {"v": 2, "cues": [{"t": 0.3, "file": PRE, "vol": 0.5, "why": "hook whoosh", "until": "full"},
                                                   {"t": 9.2, "file": lib("impact-cc0"), "vol": 0.5, "why": "hit"}]})
    t_p, c_p = apply_rec(slug, v, os.path.join(TMP, "prezero_long.mp4"), stems=True)
    st_p = keep_stems(slug, "prezero_long")
    SDN.CMD_MAX = 30000                                            # the yardstick: the one-command mix (on ffmpeg 7+ it can hang on
    r1 = one_cmd(slug, v, os.path.join(TMP, "prezero_one.mp4"), stems=True)   # exactly this kind of sound - then it is tried again)
    one, tries = (keep_stems(slug, "prezero_one"), r1[2]) if r1 else (None, 3)
    SDN.CMD_MAX = 50
    y = dec(st_p["fx"]).mean(1)
    if one:
        mx, rel, la, lb = same(one["fx"], st_p["fx"])
        ok(pk > 0.35 and "mix_graph.txt" in t_p and abs(y[:480]).max() > 1e-4 and mx == 0.0,
           f"a sound whose file starts before 0 s (peak {pk:.2f} s in, lined up on 0.3 s): starts at 0 s, effects stem sample-identical "
           f"to the one-command mix ({tries} tr{'y' if tries == 1 else 'ies'}: the one-command mix can hang on ffmpeg 7+ with such a sound)")
    else:
        ok(pk > 0.35 and "mix_graph.txt" in t_p and abs(y[:480]).max() > 1e-4,
           f"a sound whose file starts before 0 s: the long path starts it at 0 s (the one-command yardstick hung {tries} times - ffmpeg 7+)")
finally:
    SDN.CMD_MAX = 30000
ok(SDN._ff_file("C:\\a b\\it's [x], y; z.wav" if os.sep == "\\" else "/a b/it's [x], y; z.wav").count("\\'") == 5
   and "\\[" in SDN._ff_file("/x/[a].wav") and "\\," in SDN._ff_file("/x/a,b.wav") and "\\;" in SDN._ff_file("/x/a;b.wav"),
   "graph escaping: ' [ ] , ; escaped for the graph, the value quoted for the option")
got = {}
for ms in (1536, 44767, 1234567):                                  # 44767 ms: adelay's float math lands 1 sample before ms x 48
    raw = subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "aevalsrc=exprs=if(eq(n\\,0)\\,1\\,0):s=48000:d=0.01", "-af", f"adelay={ms}",
                          "-f", "f32le", "-"], capture_output=True).stdout
    got[ms] = int(np.argmax(np.frombuffer(raw, np.float32) > 0.5))
ok(all(got[ms] == SDN._adelay_samples(ms) for ms in got) and got[44767] == 44767 * 48 - 1,
   f"a sub-mix delays its sounds in samples exactly as adelay=<ms> does ({got})")
sp = [(0.0, 0.0, None, os.path.join(WEIRD, lib("click-cc0"))), (0.1, 0.0, 5.0, os.path.join(WEIRD, lib("riser-cc0"))),
      (2.0, 0.0, None, os.path.join(WEIRD, lib("click-cc0"))), (30.0, 0.0, None, os.path.join(WEIRD, lib("click-cc0"))),
      (31.0, 0.0, None, os.path.join(WEIRD, lib("click-cc0"))), (60.0, 0.0, None, os.path.join(WEIRD, lib("click-cc0")))]
ok(SDN._mix_groups(sp, 2) == [[1, 2, 3], [4, 5], [6]] and SDN._mix_groups(sp, 1) == [[1, 2, 3], [4], [5], [6]],
   "sub-mixes end only where every sound so far has stopped before the next one starts (never two sub-mixes at once)")

# ------------------------------------------------------------------ 2. a fake 600-sound mix (a ~35-min video's worth)
print("a 600-sound mix")
slug = "long-600"
v = render(slug, 36)
pool = sorted(f for f in os.listdir(WEIRD) if f.endswith(".wav") and re.match(r"(whoosh|swoosh|pop|click|ding|impact|riser|thud|punch)-", f))
C6 = [{"t": round(0.3 + k * 0.058, 3), "file": pool[k % len(pool)], "vol": 0.15, "why": f"fake {k}",
       **({"until": "full"} if k % 7 == 0 else {"until": round(0.3 + k * 0.058 + 0.4, 3)} if k % 3 == 0 else {})} for k in range(600)]
w(SDN.SD(slug, "cues.json"), {"v": 2, "cues": C6})
w(SDN.SD(slug, "cuts.json"), [6.0, 12.0, 18.0, 24.0, 30.0])
FULL, real_long = [], SDN._long_cmd
SDN._long_cmd = lambda args, *a, **k: (FULL.append(list(args)), real_long(args, *a, **k))[1]
try:
    t0 = time.time()
    t6, c6 = apply_rec(slug, v, os.path.join(TMP, "six_hundred.mp4"))
    secs = time.time() - t0
finally:
    SDN._long_cmd = real_long
old_len, new_len = len(subprocess.list2cmdline(FULL[0])) if FULL else 0, len(subprocess.list2cmdline(c6[0])) if c6 else 0
ok(old_len > WIN_MAX and 0 < new_len < 4000 and c6[0].count("-i") == 2,
   f"600 sounds: the one-input-per-sound command would be {old_len:,} characters (over Windows' {WIN_MAX:,}); the real one is {new_len:,}")
lu = SDN._lufs(os.path.join(TMP, "six_hundred.mp4"))
ok(open(SDN.SD(slug, "mix_graph.txt"), encoding="utf-8").read().count("amovie=") == 600 and "600 cues" in t6 and lu is not None and abs(lu + 14) <= 0.6
   and abs(SDN._dur(os.path.join(TMP, "six_hundred.mp4")) - SDN._dur(v)) < 0.2,
   f"  ... and ffmpeg really mixes all 600 ({lu} LUFS, same length, {secs:.0f} s for a 36 s video)")

# ------------------------------------------------------------------ 3. the brief of a 25-min video: short lines, every word time
print("the brief of a 25-min video")
slug = "long-brief"
VOC = ("the frigate left port at dawn and the crew watched the grey water for any sign of a periscope while the captain "
       "checked the charts again because the convoy needed every escort it could get that winter").split()
W, t, k = [], 0.3, 0
while t < 25 * 60:
    n = 6 + (k * 7) % 15                                          # sentences of 6-20 words
    for j in range(n):
        x = VOC[(k + j) % len(VOC)] + ("." if j == n - 1 else "," if j == 4 else "")
        W.append({"w": x, "s": round(t, 2), "e": round(t + 0.3, 2)}); t += 0.42
    t += 0.5; k += 1
w(os.path.join(PROJ, slug, "words.json"), {"words": W})
shots = [{"id": i + 1, "start": round(i * 4.6, 2), "kind": "video", "must_show": f"the convoy at sea, scene {i + 1}",
          "overlays": ([{"type": "stat", "text": f"{i * 3} ships", "at_word": "convoy"}] if i % 4 == 0 else [])} for i in range(int(25 * 60 / 4.6))]
w(os.path.join(PROJ, slug, "plan.json"), {"shots": shots})
w(os.path.join(PROJ, slug, "rules.txt"), "No cartoon sounds. " + " ".join(f"rule{i} keep the whoosh soft on scene {i}," for i in range(120)))
w(os.path.join(SDN.WEB, "INDEX.json"), {f"web-sound-{i:03d}.wav": {"dur": 2.0, "title": f"a fetched sound number {i} for the test"} for i in range(150)})
txt = out_of(SDN.brief, slug, None, sfx=True)
B = open(SDN.SD(slug, "brief.md"), encoding="utf-8").read()
L = B.split("\n")
ok(max(len(x) for x in L) <= SDN.LINE_MAX < 1500, f"brief.md: {len(L)} lines, {len(B) // 1024} KB, the longest line {max(len(x) for x in L)} characters (max {SDN.LINE_MAX})")
sec = B.split("## Word times")[1].split("\n## ")[0].split("\n")[1:]
toks = " ".join(x for x in sec if x.strip()).split()
ok(toks == [f"{x['w']}@{x['s']:.2f}" for x in W] and len([x for x in sec if x.strip()]) == len(SDN._sentences(W)),
   f"every word time is there, in order ({len(W)} words, one line per sentence = {len(SDN._sentences(W))} lines)")
ok("This brief is LONG" in "\n".join(L[:3]) and "offset / limit" in "\n".join(L[:3]) and "25-minute video" in "\n".join(L[:3]),
   "a long brief says on top: read ALL of it, in parts with offset / limit")
P_ = SDN._read_parts(B)
ok(P_ and SDN._parts_txt(P_) in L[1] and P_[0][0] == 1 and P_[-1][1] == len(L) and all(b + 1 == c for (_, b), (c, _) in zip(P_, P_[1:]))
   and all(SDN._tokens(L[a - 1:b]) <= SDN.READ_TOKENS for a, b in P_),
   f"... it lists the parts ({SDN._parts_txt(P_)}): back to back, every line, each under {SDN.READ_TOKENS:,} tokens (estimated on the "
   "safe side - a fixed '400 lines at a time' was over the Read tool's 25,000 on the word times)")
wl = re.search(r"the word times are lines (\d+)-(\d+)", L[1])
ok(wl and L[int(wl.group(1)) - 1].startswith("## Word times") and L[int(wl.group(2))].startswith("## "),
   f"... and where the word times are (lines {wl.group(1) if wl else '?'}-{wl.group(2) if wl else '?'})")
ok(len(SDN._read_parts("\n".join(["x" * 1000] * 300))) >= 8 and SDN._read_parts("\n".join(["a short line"] * 500)) == []
   and SDN._read_parts("\n".join(["a"] * 2500)) == [(1, 1900), (1901, 2500)]
   and SDN._with_parts("head\n" + "\n".join(["e" * 100] * 600), lambda p: "LONG " + SDN._parts_txt(p)).split("\n")[1].startswith("LONG 1-"),
   "long = over ~20k tokens (a 2-min brief with a big library is: ~1,000-character lines) or over 1,900 lines; a short file gets no note")
rl = B.split("## The member's rules (they win)")[1].split("\n## ")[0]
ok(re.sub(r"\s+", " ", rl).strip() == re.sub(r"\s+", " ", open(os.path.join(PROJ, slug, "rules.txt"), encoding="utf-8").read()).strip(),
   "a 4,000-character rules line is wrapped, not cut (every word kept)")
pc = [x for x in L if x.startswith("Picture cuts")]
ok(pc and len(re.findall(r"\d+\.\d+|\d+", B.split("Picture cuts")[1].split("\nMusic:")[0].split(":", 1)[1])) == len(shots) - 1,
   f"the {len(shots) - 1} picture cuts are all listed, over several short lines")
cat = B.split("## The sound library")[1]
IDX, META = json.load(open(os.path.join(WEIRD, "INDEX.json"), encoding="utf-8")), json.load(open(os.path.join(WEIRD, "INDEX_META.json"), encoding="utf-8"))
listed = [f for c in IDX for f in IDX[c] if os.path.exists(os.path.join(WEIRD, f)) and (META.get(f, {}).get("lufs") or -20) > -45]
ok(listed and all(f in cat for f in listed) and all(f"web-sound-{i:03d}.wav" in cat for i in range(150)) and sum(x.startswith("    ") for x in cat.split("\n")) >= 3,
   f"the library list keeps every file ({len(listed)} sounds + 150 fetched ones; the big categories over several lines)")
w(SDN.SD(slug, "cues.json"), {"v": 2, "cues": [{"t": 5.0, "file": lib("whoosh-cc0"), "vol": 0.3, "why": "x"}]})
out_of(SDN.gaps, slug, sfx=True)
G = open(SDN.SD(slug, "gaps.md"), encoding="utf-8").read()
ok(max(len(x) for x in G.split("\n")) <= SDN.LINE_MAX and "it is long: read ALL of it" in G and SDN._parts_txt(P_) in G,
   "gaps.md: short lines, and it tells the gap filler the brief is long + the same parts")
out_of(SDN.brief, "long-eq-voice", None, sfx=True)
S_ = open(SDN.SD("long-eq-voice", "brief.md"), encoding="utf-8").read()
ok("This brief is LONG" not in S_ and max(len(x) for x in S_.split("\n")) <= SDN.LINE_MAX, "a 20 s video's brief: no 'long' note, short lines too")

# ------------------------------------------------------------------ the mix's audio libraries (bug report 2026-10-30)
req = open(os.path.join(ROOT, "requirements.txt"), encoding="utf-8").read()
ok(all(re.search(rf"(?m)^{p}\b", req) for p in ("soundfile", "librosa")), "requirements.txt lists soundfile + librosa (apply needs them)")
_al = SDN.AUDIO_LIBS; SDN.AUDIO_LIBS = dict(_al, no_such_mod_xyz="no-such-pkg")
try:
    SDN.main(["apply", "long-eq-voice", os.path.join(TMP, "none.mp4")]); msg = ""
except SystemExit as e:
    msg = str(e)
finally:
    SDN.AUDIO_LIBS = _al
ok(msg.count("\n") == 0 and "no-such-pkg" in msg and f"\"{sys.executable}\" -m pip install no-such-pkg" in msg and "soundfile" not in msg,
   "apply with a missing audio library: one line with the exact .venv pip command, before any work")

# ------------------------------------------------------------------ What's new
wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
ids = [e["id"] for e in wn]
fx = wn[ids.index("2026-10-25-long-sound-fix")] if "2026-10-25-long-sound-fix" in ids else {}
ok(fx and fx["title"].startswith("Fix:") and fx["items"] and fx["try"] and ids.index(fx["id"]) > max(ids.index(i) for i in ("2026-10-25-sfx-choice", "2026-10-25-ears"))
   and "Also fixed" not in json.dumps(wn[0]) and not any(x in json.dumps(fx) for x in (".py", "amovie", "LUFS", "WinError")),
   "What's new: a plain-words Fix entry, below the feature entries (the sfx-choice entry no longer repeats it)")

shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)")
