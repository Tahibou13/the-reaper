"""EARS selftest - the optional listening layer of the sound pass (studio/ears.py + its hooks in studio/sounddesign.py).

  .venv\\Scripts\\python.exe tools\\ears_selftest.py              -> part A always; part B too when ears is installed here
  .venv\\Scripts\\python.exe tools\\ears_selftest.py --no-real    -> part A only (no earshot process, ~1 min)
  .venv\\Scripts\\python.exe tools\\ears_selftest.py --dev <studio folder with projects/reaper_v35_promo + its full library>
                                                                 -> part B also listens to that real project (owner PC)
  prints "ALL OK (N checks)" or the first failed check. Everything is written to a temp folder (the shipped library is only read;
  PEAKS.json is never rewritten).

Part A - WITHOUT a real earshot process: YTA_NO_EARS=1 and a missing .venv_ears give exactly the code before ears (studio/
sounddesign.py at 74891f4, loaded from git when it is there): the same INDEX.json entry + printed lines, the same check output, the
same ffmpeg mix command, no stems; YTA_EARS_LISTEN=1 without ears only adds one line. Then the pieces that need no model: the foley
words (whole words only), the two fetch phrasings and the keep / weak / set-aside bands, status on half-finished installs (weights
without their config files = NOT ready), the setup guards (macOS < 14, Intel Mac, Python < 3.12: stop before any download), a venv
without pip repaired, a set-aside download kept in library/sfx_web/_rejected with its scores and heard again by the next fetch (stub
gate), one gate for a multi-sound fetch, the warm model freed while another YouTube job holds the lock.
Part B - WITH ears (real earshot): a right description scores keep and a wrong one is set aside (best of two phrasings), the repeat
is a cache hit with no process, a bad file does not end the worker, the gate starts no process before a download, a wrong download
is set aside and heard again by the next fetch (still aside for the same request, back in the library for one it fits), a foley
request is not checked, a busy ears lock = one line and no wait. apply --ears on a small synthetic project: every cue heard on the
effects stem, ears.md is a neutral report, no stem left behind, check shows one note (never a WARN), measure carries the summary, a
repeat listen is answered from ears.json, YTA_NO_EARS=1 / a changed cues.json / a new mix hide it; --stems keeps the stems; a video
over 20 min writes no stem; a 330 s video is heard in windows and a window that does not answer leaves the others heard. With --dev:
the same on reaper_v35_promo."""
import contextlib, importlib.util, io, json, os, re, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
for k in ("YTA_NO_EARS", "YTA_EARS_LISTEN", "YTA_EARS_THREADS"):
    os.environ.pop(k, None)                                         # the member's own switches never leak into the test
TMP = tempfile.mkdtemp(prefix="ears_selftest_")
N = [0]
A = sys.argv[1:]
DEV = A[A.index("--dev") + 1] if "--dev" in A and len(A) > A.index("--dev") + 1 else None
OLD_REV = "74891f4"


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")


def has_ears(text):
    """an ears line in printed output (never "appears" / "years")"""
    return any(x in text for x in ("ears (", "ears:", "[sound] ears", "ears report"))


def run(fn, *a, **kw):
    """(result, printed text) of one call"""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = fn(*a, **kw)
    return r, buf.getvalue()


def raises(fn, *a, **kw):
    """the SystemExit text of a call (None when it did not stop)"""
    try:
        run(fn, *a, **kw)
    except SystemExit as e:
        return str(e)
    return None


from studio import ears                                              # noqa: E402
from studio import sounddesign as sd                                 # noqa: E402

LIB = os.path.join(ROOT, "library", "sfx")
EXPL = os.path.join(LIB, "explosion-kenney-explosionCrunch_000.wav")
ROAR = os.path.join(LIB, "crowd-football-goal-roar-01.wav")
WHOOSH = os.path.join(LIB, "whoosh-cc0-fast-01.wav") if os.path.exists(os.path.join(LIB, "whoosh-cc0-fast-01.wav")) else \
    os.path.join(LIB, sorted(f for f in os.listdir(LIB) if f.startswith("whoosh-cc0"))[0])
POP = os.path.join(LIB, sorted(f for f in os.listdir(LIB) if f.startswith("pop-cc0"))[0])
REAL = dict(VENV=ears.VENV, HOME=ears.HOME, CACHE=ears.CACHE)


def setup_mod(m, root, web):
    """point a sounddesign module at the temp world (globals are read at call time); PEAKS.json is never written"""
    m.ROOT, m.SFX, m.WEB = root, LIB, web
    m.LOCAL = m.MUSIC = os.path.join(TMP, "none")
    m._save_peaks = lambda: None
    m._PK.clear()


def make_project(root, slug="eartest", dur=12.0, cues=None):
    """a short video (black + quiet pink noise as the 'voice') and a cues.json on shipped library sounds"""
    p = os.path.join(root, "projects", slug)
    os.makedirs(os.path.join(p, "sound"), exist_ok=True)
    os.makedirs(os.path.join(p, "out"), exist_ok=True)
    v = os.path.join(p, "out", "video.mp4")
    if not os.path.exists(v):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black:s=320x180:d={dur}:r=25", "-f", "lavfi", "-i",
                        f"anoisesrc=c=pink:a=0.02:d={dur}:r=48000:seed=7", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", v], check=True)
    cues = cues or [{"t": 2.0, "file": os.path.basename(EXPL), "vol": 0.5, "why": "test hit", "until": "full"},
                    {"t": 5.0, "file": os.path.basename(WHOOSH), "vol": 0.45, "why": "test whoosh", "until": "full"},
                    {"t": 8.0, "file": os.path.basename(POP), "vol": 0.45, "why": "test pop", "until": "full"},
                    {"t": 10.5, "file": os.path.basename(ROAR), "vol": 0.4, "why": "test crowd", "until": "full", "align": "start"}]
    json.dump({"v": 2, "cues": cues}, open(os.path.join(p, "sound", "cues.json"), "w", encoding="utf-8"), indent=1)
    json.dump([10000.0], open(os.path.join(p, "sound", "cuts.json"), "w"))     # no picture cut inside the video
    return slug, v


MIXES = []
_run = subprocess.run


def _rec_run(args, *a, **kw):
    """subprocess.run that records every ffmpeg mix command of the code before ears (the filter graph IS the mix: ffmpeg's threaded
    filters are not bit-reproducible run to run - the same code + input differed by 0.1 LU - so the commands are compared, not the
    audio). That code runs its one command, which can hang near the end on ffmpeg 7+ (why the current code mixes from a graph
    file there): stopped after 90 s and run again, 3 times at most"""
    if isinstance(args, list) and "-filter_complex" in args:
        MIXES.append(list(args))
        for _ in range(3):
            try:
                return _run(args, *a, timeout=90, **kw)
            except subprocess.TimeoutExpired:
                pass
        raise SystemExit("FAILED: the old code's ffmpeg mix hung 3 times (ffmpeg 7+)")
    return _run(args, *a, **kw)


_mix0 = sd._mix


def _rec_mix(full, *a, **kw):
    """the current code's mix: records the ONE command it builds (the same as the code before ears built), then mixes it the way
    this ffmpeg needs (one command on 5 / 6, the graph file on 7+ - the same audio)"""
    MIXES.append(list(full))
    return _mix0(full, *a, **kw)


def mix_cmd(fn, root, *a, **kw):
    """(result, printed text, the mix command with the temp root replaced) of one apply"""
    MIXES.clear()
    subprocess.run, sd._mix = _rec_run, _rec_mix
    try:
        r, out = run(fn, *a, **kw)
    finally:
        subprocess.run, sd._mix = _run, _mix0
    return r, out.replace(root, "<root>"), [[x.replace(root, "<root>") for x in m] for m in MIXES]


def load_old():
    """studio/sounddesign.py as it was before ears (git), or None"""
    try:
        src = subprocess.run(["git", "-C", ROOT, "show", f"{OLD_REV}:studio/sounddesign.py"], capture_output=True, text=True, encoding="utf-8")
    except OSError:
        return None
    if src.returncode or "def apply" not in src.stdout:
        return None
    d = os.path.join(TMP, "old", "studio")
    os.makedirs(d, exist_ok=True)
    f = os.path.join(d, "sounddesign_old.py")
    open(f, "w", encoding="utf-8").write(src.stdout)
    spec = importlib.util.spec_from_file_location("sounddesign_old", f)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def stems_in(root, slug):
    return sorted(f for f in os.listdir(os.path.join(root, "projects", slug, "sound")) if f.endswith(".wav") and "stem" in f)


class StubGate:
    """a FetchGate stand-in with a fixed verdict (part A: no earshot process)"""
    def __init__(self, decision, z=1.2, what="crowd cheering"):
        self.decision, self.z, self.what, self.asked, self.closed, self.parked, self.prepared = decision, z, what, [], 0, 0, 0

    def ask(self, what):
        self.asked.append(what)
        self.what = what
        return self

    def check(self, path):
        q = ears.fetch_queries(self.what)
        return {"decision": self.decision, "z": self.z, "zs": {q[0]: self.z, q[1]: self.z - 0.1}, "verdict": "no match", "query": q[0],
                "like": "an explosion (z +4.0)"}

    def prepare(self):
        self.prepared += 1

    def park(self):
        self.parked += 1

    def close(self):
        self.closed += 1


# ================================================================== part A: without a real earshot process
print("part A - without ears")
os.environ["YTA_NO_EARS"] = "1"
ok(not ears.available(), "YTA_NO_EARS=1: available() is False")
ok(sd._ears_gate() is None, "YTA_NO_EARS=1: fetch gets no gate (the old fetch path)")
w = ears.Worker(wait=0)
ok(w.call("match", path=EXPL, query="an explosion") is None and "switched off" in (w.err or ""), "YTA_NO_EARS=1: a Worker answers None, says why")
w.close()
r, out = run(sd.listen, "nothing")
ok(r is None and "switched off" in out, "YTA_NO_EARS=1: listen returns None and says it is switched off")
ok(sd._ears_brief_note() == "", "YTA_NO_EARS=1: the sound designer's brief gets no ears line")
os.environ.pop("YTA_NO_EARS")
ears.VENV = os.path.join(TMP, "no_venv")
ok(not ears.available(refresh=True), "no .venv_ears: available() is False")
ok(sd._ears_gate() is None and sd._ears_brief_note() == "", "no .venv_ears: fetch gets no gate, the brief no ears line")
r, out = run(sd.listen, "nothing")
ok(r is None and "not installed" in out, "no .venv_ears: listen says it is optional and not installed")

old = load_old()
if old is None:
    print("  (git has no", OLD_REV, "- the old-vs-new comparisons are skipped)")
for name, m in (("new", sd), ("old", old)):
    if m is None:
        continue
    root = os.path.join(TMP, f"root_{name}")
    setup_mod(m, root, os.path.join(TMP, f"web_{name}"))
    make_project(root)
res = {}
for name, m in (("new", sd), ("old", old)):
    if m is None:
        continue
    raw = os.path.join(TMP, f"raw_{name}.wav")
    shutil.copy(EXPL, raw)
    r, out = run(m._save_web, "web-test-a.wav", "Explosion test", "https://example.invalid/x", "test", "test licence", raw)
    idx = json.load(open(os.path.join(m.WEB, "INDEX.json"), encoding="utf-8"))
    r2, out2 = run(m.check, "eartest")
    r3, out3, cmd = mix_cmd(m.apply, m.ROOT, "eartest", os.path.join(m.ROOT, "projects", "eartest", "out", "video.mp4"))
    res[name] = dict(save=(r, out, idx), check=(r2, out2), apply=(r3, re.sub(r"-?\d+\.\d LUFS", "<lufs>", out3), cmd),
                     stems=stems_in(m.ROOT, "eartest"))
n = res["new"]
ok(n["save"][0] == "web-test-a.wav" and "ears" not in n["save"][2]["web-test-a.wav"], "no ears: _save_web keeps the download, no \"ears\" key")
ok(not n["stems"] and not has_ears(n["apply"][1]), "no ears: apply writes no stems and prints no ears line")
ok(not has_ears(n["check"][1]), "no ears: check prints no ears line")
if old is not None:
    o = res["old"]
    ok(n["save"][2] == o["save"][2] and n["save"][1] == o["save"][1], "no ears: _save_web's INDEX entry + printed line = the code before ears")
    ok(n["check"] == o["check"], "no ears: check's result + output = the code before ears")
    ok(n["apply"][1] == o["apply"][1], "no ears: apply's printed lines = the code before ears (LUFS value aside)")
    ok(n["apply"][2] == o["apply"][2] and len(n["apply"][2]) == 1, "no ears: apply's ffmpeg mix command (inputs, filter graph, outputs) = the code before ears")
os.environ["YTA_EARS_LISTEN"] = "1"
r, out, cmd = mix_cmd(sd.apply, sd.ROOT, "eartest", os.path.join(sd.ROOT, "projects", "eartest", "out", "video.mp4"))
os.environ.pop("YTA_EARS_LISTEN")
ok("not installed or switched off" in out and cmd == n["apply"][2] and not stems_in(sd.ROOT, "eartest"),
   "YTA_EARS_LISTEN=1 without ears: one line, the same mix, no stems")
# a report left from an earlier install never shows once ears is gone
p = sd.SD("eartest", "ears.json")
json.dump({"v": sd.EARS_V, "cues_sha": sd._cues_sha("eartest"), "final": os.path.relpath(os.path.join(sd.ROOT, "projects", "eartest", "out", "video_sd.mp4"), sd.ROOT),
           "final_sig": sd._fsig(os.path.join(sd.ROOT, "projects", "eartest", "out", "video_sd.mp4")), "summary": "x", "when": "now"}, open(p, "w"))
r, out = run(sd.check, "eartest")
ok(not has_ears(out) and sd._ears_report("eartest") is None, "no ears: an old ears.json is ignored by check")
os.remove(p)

FOLEY_ON = ["door knock", "mouse click", "keyboard typing", "finger snap", "glass breaking", "button press", "footsteps on gravel", "notification ding"]
FOLEY_OFF = ["dingo howl", "typhoon wind", "tapir call", "steppe wind storm", "ticket machine", "popular crowd cheer", "keyhole wind", "wolf growl"]
ok(all(ears.FOLEY.search(x) for x in FOLEY_ON) and not any(ears.FOLEY.search(x) for x in FOLEY_OFF),
   "foley words match whole words only (dingo / typhoon / steppe / ticket / keyhole are checked by ear)")
ok(ears.fetch_queries("heartbeat") == ["a heartbeat", "the sound of a heartbeat"] and ears.fetch_queries("owl hoot")[0] == "an owl hoot",
   "a download is heard against two phrasings: 'a <what>' and 'the sound of a <what>'")
ok([ears.judge({"z": z}) for z in (2.3, 2.5, 2.9)] == ["reject", "weak", "keep"] and ears.judge({"z": 5, "peak_dbfs": -80}) == "reject",
   f"bands on the best phrasing: < {ears.REJECT_Z} set aside, < {ears.KEEP_Z} weak, else keep; near-silent set aside")

# status / available on half-finished installs (a temp venv + cache, nothing real touched)
fake_v, fake_h = os.path.join(TMP, "fake_venv"), os.path.join(TMP, "fake_home")
ears.VENV, ears.HOME = fake_v, fake_h
r, out = run(ears.status)
ok("not installed (optional)" in out and "ears setup" in out and "uses:" not in out, "status, nothing installed: 'not installed (optional)' + how to install")
os.makedirs(os.path.dirname(ears.venv_python()), exist_ok=True)
open(ears.venv_python(), "w").close()
sp = os.path.join(fake_v, "Lib", "site-packages") if os.name == "nt" else os.path.join(fake_v, "lib", "python3.12", "site-packages")
for d in ("earshot-0.4.0.dist-info", "torch-2.14.1+cpu.dist-info"):
    os.makedirs(os.path.join(sp, d), exist_ok=True)
snaps = {}
for name, (d, weights, files) in ears.MODELS.items():
    snaps[name] = os.path.join(fake_h, "hf", d, "snapshots", "abc")
    os.makedirs(snaps[name], exist_ok=True)
    open(os.path.join(snaps[name], weights[0]), "w").close()             # the weights only (an interrupted download)
r, out = run(ears.status)
ok(not ears.available(refresh=True) and "INCOMPLETE" in out and "config.json" in out and "tokenizer.json" in out and "fix:" in out
   and "ears setup" in out and "uses:" not in out, "status: weights without config / tokenizer files = INCOMPLETE, says what is missing + how to fix")
for name, (d, weights, files) in ears.MODELS.items():
    for f in files:
        open(os.path.join(snaps[name], f), "w").close()
r, out = run(ears.status)
ok(ears.available(refresh=True) and "READY" in out and "uses:" in out, "status: every pinned file there = READY (+ what the sound pass does)")
os.environ["YTA_NO_EARS"] = "1"
r, out = run(ears.status)
ok("switched off" in out and "uses:" not in out, "status with YTA_NO_EARS=1: installed, switched off - no 'uses' line")
os.environ.pop("YTA_NO_EARS")
shutil.rmtree(os.path.join(sp, "earshot-0.4.0.dist-info"))
r, out = run(ears.status)
ok(not ears.available(refresh=True) and "INCOMPLETE" in out and "earshot" in out.split("missing:")[1], "status: a venv without earshot = INCOMPLETE")

# setup guards: stop before anything is downloaded
import platform as _pf                                               # noqa: E402
real_plat, real_mach, real_macver, real_pyver = sys.platform, _pf.machine, _pf.mac_ver, ears._pyver
try:
    sys.platform, _pf.machine, _pf.mac_ver = "darwin", (lambda: "arm64"), (lambda: ("13.6.1", ("", "", ""), "arm64"))
    e = raises(ears.setup)
    ok(e and "macOS 14" in e and "Nothing was downloaded" in e, "setup on an Apple Silicon Mac with macOS 13 stops at once (torch 2.14.1 needs macOS 14)")
    _pf.machine = lambda: "x86_64"
    e = raises(ears.setup)
    ok(e and "Intel Macs" in e, "setup on an Intel Mac stops at once")
finally:
    sys.platform, _pf.machine, _pf.mac_ver = real_plat, real_mach, real_macver
ears._pyver = lambda exe: "3.11"
e = raises(ears.setup, log=lambda *x: None)
ears._pyver = real_pyver
ok(e and "3.12" in e and "nothing was downloaded" in e and not os.path.exists(os.path.join(fake_h, "ready.json")),
   "setup with Python 3.11 stops before any download (the pinned libraries need 3.12+)")

# a venv whose pip never arrived (setup stopped while it was made) is repaired by running setup again
ears.VENV = os.path.join(TMP, "nopip_venv")
base = getattr(sys, "_base_executable", None) or sys.executable
subprocess.run([base, "-m", "venv", "--without-pip", ears.VENV], check=True)
ok(not ears._has_pip(), "(a venv made with --without-pip has no pip, like an interrupted setup)")
steps = []


def _fake_run(args, what, env=None, hint=""):
    steps.append(what)
    if subprocess.run(args).returncode:
        raise SystemExit(f"step failed: {what}")


r, out = run(ears._ensure_venv, base, real_pyver(base), print, _fake_run)
ok(ears._has_pip() and "no pip" in out, f"setup again: the venv gets pip back ({'ensurepip' if not steps else steps[-1]})")
ears.VENV, ears.HOME = REAL["VENV"], REAL["HOME"]
ears.available(refresh=True)

# set aside, not deleted (stub gate): the file + its scores in library/sfx_web/_rejected, heard again by the next fetch
setup_mod(sd, os.path.join(TMP, "root_new"), os.path.join(TMP, "web_aside"))
g = StubGate("reject", 1.1, "crowd cheering")
raw = os.path.join(TMP, "raw_aside.wav"); shutil.copy(EXPL, raw)
r, out = run(sd._save_web, "web-test-aside.wav", "Crowd cheering (really an explosion)", "https://example.invalid/a", "test", "test", raw, gate=g)
aside = os.path.join(sd.WEB, sd.ASIDE, "web-test-aside.wav")
rj = sd._j(os.path.join(sd.WEB, sd.ASIDE, "REJECTED.json"), {})
ok(r is None and os.path.exists(aside) and not os.path.exists(os.path.join(sd.WEB, "web-test-aside.wav")) and "web-test-aside.wav" not in sd._web_index()
   and rj.get("web-test-aside.wav", {}).get("ears", {}).get("zs") and rj["web-test-aside.wav"]["request"] == "crowd cheering" and "set aside" in out,
   "a clearly wrong download is set aside (kept in library/sfx_web/_rejected with both scores + the request), not used, not deleted")
r, out = run(sd._recheck, "web-test-aside.wav", StubGate("reject", 1.0, "crowd cheering"))
ok(r == "aside" and os.path.exists(aside) and "still does not sound like" in out, "the next fetch hears it again instead of downloading it: still wrong -> stays aside")
r, out = run(sd._recheck, "web-test-aside.wav", StubGate("keep", 3.4, "explosion"))
e = sd._web_index().get("web-test-aside.wav") or {}
ok(r == "kept" and os.path.exists(os.path.join(sd.WEB, "web-test-aside.wav")) and not os.path.exists(aside) and e.get("ears", {}).get("decision") == "keep"
   and e.get("title") == "Crowd cheering (really an explosion)" and "web-test-aside.wav" not in sd._j(os.path.join(sd.WEB, sd.ASIDE, "REJECTED.json"), {}),
   "heard again for a request it fits -> back in library/sfx_web + INDEX.json with its source and score (nothing remembered as bad)")
ok(sd._recheck("web-test-aside.wav", None) is None, "without ears the set-aside folder is never read (the fetch as before)")

# one gate for a multi-sound fetch command
calls, g = [], StubGate("keep")
real_fetch, real_gate = sd._fetch, sd._ears_gate
sd._fetch = lambda what, n, yt, gate: calls.append((what, gate.what if gate else None)) or [what + ".wav"]
sd._ears_gate = lambda: g
got = sd.fetch(["wolf growl", "jet flyby"], 1)
ok(got == ["wolf growl.wav", "jet flyby.wav"] and calls == [("wolf growl", "wolf growl"), ("jet flyby", "jet flyby")] and g.closed == 1,
   "fetch \"wolf growl\" \"jet flyby\": one gate (one ears process) for both requests, closed once")
calls.clear()
sd._ears_gate = lambda: None
ok(sd.fetch("wolf growl", 2) == ["wolf growl.wav"] and calls == [("wolf growl", None)], "a single request without ears: _fetch as before (no gate)")
sd._fetch, sd._ears_gate = real_fetch, real_gate

# another YouTube job holds the PC's YouTube lock: the warm model is freed before the wait
from studio import ytlock                                            # noqa: E402
real_lock = ytlock.LOCK
try:
    ytlock.LOCK = os.path.join(TMP, "yt.lock")
    g = StubGate("keep")
    open(ytlock.LOCK, "w").write("999999")
    sd._yt_park(g)
    open(ytlock.LOCK, "w").write(str(os.getpid()))
    sd._yt_park(g)
    os.remove(ytlock.LOCK)
    sd._yt_park(g)
    ok(g.parked == 1, "the warm ears model is freed only when ANOTHER process holds the YouTube lock")
finally:
    ytlock.LOCK = real_lock

# ================================================================== part B: with ears (real earshot)
if "--no-real" in A or not ears.available(refresh=True):
    if "--no-real" not in A:
        print("part B skipped: ears is not installed here (python -m studio.sounddesign ears setup)")
    shutil.rmtree(TMP, ignore_errors=True)
    print(f"ALL OK ({N[0]} checks)")
    sys.exit()

print("part B - with ears (real earshot; the first check loads the model, ~40-90 s)")
ears._C.clear()
ears.CACHE = os.path.join(TMP, "scores.json")                        # a fresh score cache: the first calls are real
t0 = time.time()
with ears.Worker(wait=120) as w:
    right = ears.match(EXPL, ears.fetch_queries("explosion"), worker=w)
    t_first = time.time() - t0
    ok(right and right["z"] >= ears.KEEP_Z and ears.judge(right) == "keep" and not right["cached"] and len(right["zs"]) == 2,
       f"real: an explosion file vs 'explosion' (two phrasings {right and right['zs']}) -> keep ({t_first:.0f} s)")
    wrong = ears.match(EXPL, ears.fetch_queries("crowd cheering"), worker=w)
    ok(wrong and wrong["z"] < ears.REJECT_Z and ears.judge(wrong) == "reject", f"real: the same file vs 'crowd cheering': best z {wrong and wrong['z']:+.2f} -> set aside")
    bad = w.call("match", path=os.path.join(TMP, "missing.wav"), query=["a sound"])
    ok(bad is None and w.last_error and w.p is not None, f"real: a missing file is an error answer, the worker carries on ({(w.last_error or '')[:50]})")
    roar = ears.match(ROAR, ears.fetch_queries("crowd cheering"), worker=w)
    ok(roar and roar["z"] >= ears.REJECT_Z, f"real: a goal roar vs 'crowd cheering': best z {roar and roar['z']:+.2f} -> kept (the worker still answers)")
t1 = time.time()
again = ears.match(EXPL, ears.fetch_queries("explosion"))           # no worker given: a cache hit must not start one
ok(again and again["cached"] and again["z"] == right["z"] and time.time() - t1 < 0.5, f"real: the repeat is a cache hit ({(time.time() - t1) * 1000:.0f} ms, no process)")

web = os.path.join(TMP, "web_gate")
setup_mod(sd, os.path.join(TMP, "root_new"), web)
g = ears.FetchGate().ask("crowd cheering")
ok(g.w is None, "real: a fetch gate starts no earshot process before a download")
g.prepare()
ok(g.w is not None and g.w.p is not None, "real: prepare() (right before a download) starts it - the model loads while the file downloads")
raw = os.path.join(TMP, "raw_wrong.wav"); shutil.copy(EXPL, raw)
r, out = run(sd._save_web, "web-test-wrong.wav", "Crowd cheering (test: really an explosion)", "https://example.invalid/w", "test", "test", raw, gate=g)
ok(r is None and os.path.exists(os.path.join(web, sd.ASIDE, "web-test-wrong.wav")) and "web-test-wrong.wav" not in sd._web_index() and "set aside" in out,
   "real: a wrong download is set aside (library/sfx_web/_rejected, not in INDEX.json, says why)")
r, out = run(sd._recheck, "web-test-wrong.wav", g)
ok(r == "aside", "real: the next fetch for the same request hears it again (no download) - still aside")
raw = os.path.join(TMP, "raw_right.wav"); shutil.copy(ROAR, raw)
r, out = run(sd._save_web, "web-test-right.wav", "Crowd cheering (test)", "https://example.invalid/r", "test", "test", raw, gate=g)
e = sd._web_index().get("web-test-right.wav", {}).get("ears") or {}
ok(r == "web-test-right.wav" and e.get("decision") in ("keep", "weak") and e.get("zs") and "ears:" in out,
   f"real: a right download is kept with both scores in INDEX.json (best z {e.get('z')}, {e.get('decision')})")
r, out = run(sd._recheck, "web-test-wrong.wav", g.ask("explosion"))
ok(r == "kept" and "web-test-wrong.wav" in sd._web_index(), "real: heard again for a request it fits ('explosion') -> back in the library")
g.ask("door knock")
raw = os.path.join(TMP, "raw_knock.wav"); shutil.copy(EXPL, raw)
r, out = run(sd._save_web, "web-test-knock.wav", "Door knock (test)", "https://example.invalid/k", "test", "test", raw, gate=g)
ok(r == "web-test-knock.wav" and "skipped" in (sd._web_index()["web-test-knock.wav"].get("ears") or {}), "real: a foley request (door knock) is not checked, only noted")
t1 = time.time()
g.close()
ok(time.time() - t1 < 15, f"real: closing the gate ends the process ({time.time() - t1:.1f} s)")

# a busy ears lock (another ears job): one line, no wait, nothing checked
flag = os.path.join(TMP, "held.flag")
holder = subprocess.Popen([sys.executable, "-c", "import sys, time; sys.path.insert(0, sys.argv[1]); from studio import ears; "
                           "l = ears._Lock('.ears.lock'); assert l.acquire(30); open(sys.argv[2], 'w').close(); time.sleep(120)", ROOT, flag])
try:
    for _ in range(120):
        if os.path.exists(flag):
            break
        time.sleep(0.25)
    lines = []
    g = ears.FetchGate(log=lines.append).ask("crowd cheering")
    t1 = time.time()
    g.prepare()
    raw = os.path.join(TMP, "raw_busy.wav"); shutil.copy(ROAR, raw)
    r1, out1 = run(sd._save_web, "web-test-busy1.wav", "busy 1", "https://example.invalid/b1", "test", "test", raw, gate=g)
    shutil.copy(ROAR, raw)
    r2, out2 = run(sd._save_web, "web-test-busy2.wav", "busy 2", "https://example.invalid/b2", "test", "test", raw, gate=g)
    dt = time.time() - t1
    g.close()
    ok(r1 and r2 and dt < 10 and len(lines) == 1 and "another ears job" in lines[0] and "not checked" not in out1 + out2
       and "another ears job" in str(sd._web_index()["web-test-busy1.wav"].get("ears")),
       f"real: a busy ears lock = one plain line, no wait ({dt:.1f} s for 2 downloads), both kept unchecked")
    w = ears.Worker(wait=0)
    t1 = time.time()
    ok(w.call("ping") is None and w.call("ping") is None and w.busy and time.time() - t1 < 2, "real: a Worker remembers a busy lock - the next call never waits again")
    w.close()
finally:
    holder.kill()
    holder.wait()

# listen: a REPORT on the effects stem
root = os.path.join(TMP, "root_new")
setup_mod(sd, root, os.path.join(TMP, "web_new"))
slug, vid = make_project(root)
t1 = time.time()
out_v, out = run(sd.apply, slug, vid, ears=True)
rep = sd._j(sd.SD(slug, "ears.json"))
md = open(sd.SD(slug, "ears.md"), encoding="utf-8").read() if os.path.exists(sd.SD(slug, "ears.md")) else ""
ok(rep and md and not stems_in(root, slug), f"real: apply --ears writes sound/ears.json + ears.md and leaves no stem behind ({time.time() - t1:.0f} s)")
ok(rep["stats"]["n_heard"] == 4 and len(rep.get("none", [])) + len(rep.get("off", [])) + len(rep.get("unheard", [])) == 0 and rep["all_heard"]
   and "All 4 cues were heard" in md, f"real: every cue of the synthetic project is heard on the effects stem ({rep['summary']})")
ok(not re.search(r"buried|Nothing to fix|fix them", md, re.I) and "does not judge the mix" in md, "real: ears.md is a neutral report (no 'buried', no to-do wording)")
r, out = run(sd.check, slug)
ok("ears report" in out and "WARN: ears" not in out and "WARN" not in "".join(x for x in out.splitlines() if "ears" in x),
   "real: check shows ONE note line, never a WARN")
r, out = run(sd.listen, slug)
ok(r and "unchanged since the last listen" in out, "real: a second listen on the same mix is answered from ears.json (no process)")
os.environ["YTA_NO_EARS"] = "1"
r, out = run(sd.check, slug)
os.environ.pop("YTA_NO_EARS")
ok(not has_ears(out), "real: YTA_NO_EARS=1 hides the report in check")
r, out = run(sd.apply, slug, vid, stems=True, ears=True)
R, out2 = run(sd.measure, slug, None, False)
ok(stems_in(root, slug) == ["stem_fx.wav", "stem_voice.wav"] and "ears:" in out and "ears" in R,
   "real: apply --stems --ears keeps the --stems files (listen used stem_fx.wav) and measure carries the ears summary")
with open(sd.SD(slug, "cues.json"), "a", encoding="utf-8") as f:
    f.write(" ")
r, out = run(sd.check, slug)
ok(not has_ears(out), "real: a changed cues.json hides the old report")
r, out = run(sd.apply, slug, vid, ears=True)
ok(sd._ears_report(slug) is not None, "real: (a fresh report for the changed cues.json)")
time.sleep(1.1)
r, out = run(sd.apply, slug, vid)                                    # a new mix without ears: the report is out of date
r, out = run(sd.check, slug)
ok(not has_ears(out) and sd._ears_report(slug) is None, "real: after a new mix the old report is not shown")
for f in stems_in(root, slug):
    os.remove(sd.SD(slug, f))
real_max = ears.MAX_LISTEN_S
ears.MAX_LISTEN_S = 10                                               # a 12 s video counts as "too long" here (= a 21-min video)
try:
    r, out = run(sd.apply, slug, vid, ears=True)
finally:
    ears.MAX_LISTEN_S = real_max
ok("no listening report" in out and "no stem written" in out and not stems_in(root, slug) and "listening to" not in out,
   "real: a video over the listen limit: one line, NO stem written, no listen")

# a 330 s video: heard in windows; a window that does not answer leaves the others heard
cues330 = [{"t": t, "file": os.path.basename(f), "vol": 0.5, "why": f"test {t}", "until": "full"}
           for t, f in ((10.0, EXPL), (100.0, POP), (250.0, EXPL), (320.0, POP), (345.0, EXPL))]
slug2, vid2 = make_project(root, "eartest_long", dur=330.0, cues=cues330)
t1 = time.time()
r, out = run(sd.apply, slug2, vid2, ears=True)
rep = sd._j(sd.SD(slug2, "ears.json"))
ok(rep and rep["windows"] == 2 and rep["stats"]["n_heard"] == 4 and rep.get("unheard") == [345.0] and "after the end" in json.dumps(rep["cues"][-1]),
   f"real: a 330 s video is heard in 2 windows - 4 cues heard, the one after the end listed as not listened to ({time.time() - t1:.0f} s)")
real_sync, k = ears.cuesync, [0]


def slow_first(path, cues, start=None, end=None, worker=None, timeout=None, total=None):
    k[0] += 1
    return real_sync(path, cues, start, end, worker=worker, timeout=0.5 if k[0] == 1 else timeout, total=total)


ears.cuesync = slow_first
os.remove(sd.SD(slug2, "ears.json"))
try:
    r, out = run(sd.apply, slug2, vid2, ears=True)
finally:
    ears.cuesync = real_sync
rep = sd._j(sd.SD(slug2, "ears.json"))
md = open(sd.SD(slug2, "ears.md"), encoding="utf-8").read()
ok(rep and rep["failed_windows"] and rep["stats"]["n_heard"] == 2 and sorted(rep.get("unheard", [])) == [10.0, 100.0, 345.0]
   and "not listened to" in rep["summary"] and "All " not in md and "no answer within" in md,
   "real: the first window does not answer -> the second is still heard (fresh process), its cues kept; the report says which were not heard")

if DEV:
    src = os.path.join(DEV, "projects", "reaper_v35_promo")
    if not os.path.exists(os.path.join(src, "out", "promo2.mp4")):
        print(f"  (--dev: {src} has no out/promo2.mp4 - skipped)")
    else:
        p = os.path.join(root, "projects", "reaper_v35_promo")
        shutil.copytree(os.path.join(src, "sound"), os.path.join(p, "sound"))
        os.makedirs(os.path.join(p, "out"))
        shutil.copy(os.path.join(src, "out", "promo2.mp4"), os.path.join(p, "out", "promo2.mp4"))
        for f in ("voice.mp3", "words.json"):
            if os.path.exists(os.path.join(src, f)):
                shutil.copy(os.path.join(src, f), os.path.join(p, f))
        for f in ("ears.json", "ears.md", "stem_fx.wav", "stem_voice.wav", "stem_music.wav"):
            if os.path.exists(os.path.join(p, "sound", f)):
                os.remove(os.path.join(p, "sound", f))
        sd.SFX, sd.MUSIC = os.path.join(DEV, "library", "sfx"), os.path.join(DEV, "library", "music_web")
        sd._PK.clear()
        t1 = time.time()
        out_v, out = run(sd.apply, "reaper_v35_promo", os.path.join(p, "out", "promo2.mp4"), ears=True)
        print("  " + "\n  ".join(x for x in out.splitlines() if "[sound]" in x))
        rep = sd._j(os.path.join(p, "sound", "ears.json"))
        ok(rep and os.path.exists(os.path.join(p, "sound", "ears.md")), f"real (--dev): reaper_v35_promo mixed + heard ({time.time() - t1:.0f} s, listen {rep and rep['seconds']} s)")
        ok(rep["stats"]["n_heard"] == len(rep["cues"]) == 17, f"real (--dev): every one of the 17 cues listened to: {rep['summary']}")
        keep = os.path.join(ROOT, "projects", "_ears_selftest_promo")
        shutil.rmtree(keep, ignore_errors=True)
        os.makedirs(keep, exist_ok=True)
        for f in ("ears.json", "ears.md"):
            shutil.copy(os.path.join(p, "sound", f), os.path.join(keep, f))
        print(f"  (the report is kept in {os.path.relpath(keep, ROOT)} - projects/ is git-ignored)")

shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)")
