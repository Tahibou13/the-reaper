"""Graphics card encoders for clip cutting (2026-11-11 - member report: a Radeon RX 9000 PC cut every clip on the processor, the
card at 1-2 % in Task Manager). studio/enc.py tries NVIDIA NVENC, AMD AMF and Intel Quick Sync - each with its own test (the exact
args of its real jobs), its own entry in the probe cache and NVENC's rule "a real job failed -> redo on libx264, re-test once, mark
it off if the re-test fails" - and fetch, render_parts / shorts (HyperFrames --gpu), threed (THREED_VENC + capture.js) and config
(VIDEO_ENCODER / ENCODER_FLAGS) follow its choice.
OVERHEAT SHIP A (2026-11-12 - two members: a much hotter PC, and a Windows PC with 3-4 blue screens; the prime suspect was 11-11's
untested AMD / Intel encoding of every cut, take, render part and 3D capture): NVENC alone by default; AMF / Quick Sync only when
YTA_HWENC names them AND a passed soak test is kept for this PC's current driver (tools/gpu_setup.py soak); NVENC failing = the
processor, never an Intel chip by itself; a card that fails inside a render is switched off; the PC switches are read from .env first
at every step; python -m app.status pc reads the crash codes.

   .venv\\Scripts\\python.exe tools\\enc_hw_selftest.py     -> "ALL OK (N checks)", else the failed checks (exit 1)
   ENC_HW_SELFTEST_MAIN=<folder>     the same checks on main's copies of the files Ship A changed, put in <folder> at their repo
                                     paths (studio/enc.py, studio/netproxy.py, studio/fetch.py, studio/render_parts.py,
                                     studio/shorts.py, studio/gate.py, studio/transcribe.py, studio/preflight.py, app/status.py,
                                     tools/gpu_setup.py): every Ship A check FAILS there
   ENC_HW_SELFTEST_ENC=<an enc.py>   the same checks on that copy of studio/enc.py only (the one from before AMD / Intel: they fail)
   ENC_HW_SELFTEST_NO_REAL=1         skip part 3 (the real Quick Sync encodes and the real soak round)

1. A FAKE FFMPEG (studio.enc's subprocess swapped - every PC answers the same): the default (NVENC only: an AMD / Intel PC cuts and
   renders on the processor, its card never tested), the opt-in (honoured only with a kept soak pass for THIS driver; a failed or
   an older-driver soak = not used, said once with the command), an AMD PC / an Intel PC opted in, NVIDIA + Intel (NVENC failing or
   stuck = the PROCESSOR, never Quick Sync unless opted in), no card encoder at all, a busy AMF, a real AMF job that fails, a card
   that HANGS on real jobs, the switches (also from .env: read live, .env beats the environment, the set ones printed with where),
   fetch's fallbacks for each encoder's args, a card that fails INSIDE a render (render_parts + shorts: switched off, the next
   part without --gpu), the render's --gpu for an opted-in AMD card next to an unsoaked Intel chip, gpu_setup check's line, threed's
   encoder and capture.js, config's encoder. The review of 2026-11-12: NVENC's busy error in a render re-tested like a cut (stays
   on), a part naming Quick Sync never switches off NVENC, no --gpu while HyperFrames would give a switched-off card the part again
   or fall to an unsoaked card (Quick Sync next to an AMD card), NVENC tested fresh before each --gpu render.
2. THE SOAK TEST'S VERDICT with a fake ffmpeg (pass -> the opt-in in .env; a decode short, an ffmpeg error, a stuck cut, a driver
   reset -> FAILED, nothing turned on; a PC dying in it -> the 'did not finish' FAIL kept before round 1; a blue screen / driver
   reset in the last 7 days -> NOT RUN unless --force; YTA_NO_NVENC named in a pass), its cut = fetch's exact cut, its render
   part = HyperFrames' --gpu args; app.status pc's
   reading of the crash codes (fake event logs: graphics, power / heat, RAM, disk, none, a Mac) + the studio's own records (a
   footage run matched on event 6008's last sign of life, not the next start-up's record stamp), and its
   read-only check on this PC; What's new, CLAUDE.md and the gpu skill.
3. REAL, this PC's own FFmpeg: YTA_HWENC=amf,qsv soaked (what an opted-in PC without NVIDIA tries) -> AMF's or Quick Sync's real
   test (the owner's PC: no AMD, so Quick Sync), then fetch's own local cut and trim on a 1080p test clip, capture.js's segments,
   AMF's own "not here" answer, and ONE real soak round on that card. SKIPPED (with the reason) when this PC has neither.
Everything happens in a temp folder (never projects/, the PC's own probe cache, .env or .hwenc_soak.json)."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, importlib, importlib.util, inspect, io, json, os, re, shutil, subprocess, sys, tempfile, time, types

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import studio                                                      # noqa: E402
import app                                                         # noqa: E402,F401

TMP = tempfile.mkdtemp(prefix="enc_hw_selftest_")
CODE = os.environ.get("ENC_HW_SELFTEST_ENC", "").strip()
MAIN = os.environ.get("ENC_HW_SELFTEST_MAIN", "").strip()
N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)
    return bool(cond)


def check(what, fn):
    """ok(fn(), what) - an exception (an enc.py without the new API) is a FAIL, never a crash"""
    try:
        return ok(bool(fn()), what)
    except Exception as e:                                         # noqa: BLE001
        return ok(False, f"{what} ({type(e).__name__}: {str(e)[:120]})")


def _swap(rel, path):
    """the module at repo path `rel` loaded from `path` instead (main's copy) - before anything imports it (a package's
    __init__.py: its submodules still come from this repo)"""
    pkg_dir = os.path.dirname(os.path.join(ROOT, *rel.split("/")))
    mod = (os.path.dirname(rel) if rel.endswith("/__init__.py") else rel[:-3]).replace("/", ".")
    spec = importlib.util.spec_from_file_location(mod, path, submodule_search_locations=[pkg_dir] if rel.endswith(
        "/__init__.py") else None)
    m = importlib.util.module_from_spec(spec)
    sys.modules[mod] = m
    pkg, _, leaf = mod.rpartition(".")
    setattr(importlib.import_module(pkg), leaf, m)
    spec.loader.exec_module(m)
    return m


SWAP = ("studio/netproxy.py", "studio/enc.py", "studio/fetch.py", "studio/render_parts.py", "studio/shorts.py", "studio/gate.py",
        "studio/transcribe.py", "studio/preflight.py", "studio/textfx.py", "studio/stickman/__init__.py", "app/status.py")


def SRC(rel):
    """a text file of the repo - main's copy when ENC_HW_SELFTEST_MAIN holds one (CLAUDE.md, the gpu skill, What's new)"""
    p = os.path.join(MAIN, *rel.split("/")) if MAIN else ""
    return open(p if p and os.path.exists(p) else os.path.join(ROOT, *rel.split("/")), encoding="utf-8").read()
if MAIN:
    for rel in SWAP:
        p = os.path.join(MAIN, *rel.split("/"))
        if os.path.exists(p):
            _swap(rel, p)
    print(f"(main's copies from {MAIN})")
if CODE:                                                           # an older copy of enc.py, installed as studio.enc
    _swap("studio/enc.py", CODE)
from studio import enc as ENC                                      # noqa: E402
from studio import netproxy as NP                                  # noqa: E402
REAL_CACHE = os.path.join(tempfile.gettempdir(), "yta_gpu_probe.json")
CACHE = ENC._CACHE = os.path.join(TMP, "yta_gpu_probe.json")      # never the PC's own probe cache (a running studio reads it)
REAL_ENV, REAL_SOAK = os.path.join(ROOT, ".env"), os.path.join(ROOT, ".hwenc_soak.json")
NP.ENV_FILE = os.path.join(TMP, ".env")                            # never the member's .env (the switches and the opt-in live there)
SOAKF = ENC.SOAK = os.path.join(TMP, ".hwenc_soak.json")           # never this PC's own soak tests


def _stat(p):
    try:
        return os.path.getmtime(p), os.path.getsize(p)
    except OSError:
        return None


REAL_BEFORE = {p: _stat(p) for p in (REAL_CACHE, REAL_ENV, REAL_SOAK)}
from studio import fetch as F, render_parts as RP, shorts as SH, threed as T   # noqa: E402

CODECS = {"nvenc": "h264_nvenc", "amf": "h264_amf", "qsv": "h264_qsv"}
SWITCHES = ("YTA_HWENC", "YTA_NO_NVENC", "YTA_NO_HWDEC", "YTA_GATE_DEVICE", "YTA_TRANSCRIBE_DEVICE", "YTA_RENDER_WORKERS",
            "YTA_NO_SUBJECT_FILMS")
# what ffmpeg prints: AMF's "never" is this PC's own answer (FFmpeg 9.0.2, no AMD card, 2026-11-11); the others are the lines
# FFmpeg's sources print for that case (NVENC: no NVIDIA driver / CUDA_ERROR_NO_DEVICE; Quick Sync: oneVPL finds no Intel GPU)
ERR = {
    "nvenc": {"never": b"[h264_nvenc @ 0000021f] Cannot load nvcuda.dll\n[vost#0:0/h264_nvenc @ 0000021f] Error while opening "
                       b"encoder - maybe incorrect parameters such as bit_rate, rate, width or height.\n",
              "nodev": b"[h264_nvenc @ 0000021f] dl_fn->cuda_dl->cuInit(0) failed -> CUDA_ERROR_NO_DEVICE: no CUDA-capable device "
                       b"is detected\n"},
    "amf": {"never": b"[AMF @ 00000185df604480] DLL amfrt64.dll failed to open\n[h264_amf @ 00000185df5daac0] Failed to create  "
                     b"hardware device context (AMF) : Unknown error occurred\n[vost#0:0/h264_amf @ 00000185e13c4880] [enc:h264_amf "
                     b"@ 00000185df5bda80] Error while opening encoder - maybe incorrect parameters such as bit_rate, rate, width "
                     b"or height.\n",
            "nodev": b"[AMF @ 000001] AMF failed to initialise on D3D11: 1.\n[h264_amf @ 000001] Failed to create  hardware device "
                     b"context (AMF) : Generic error\n",
            "other": b"[h264_amf @ 000001] Init() failed with error 7\n"},
    "qsv": {"never": b"[h264_qsv @ 000001] Error creating a MFX session: -9.\n[vost#0:0/h264_qsv @ 000002] Error while opening "
                     b"encoder - maybe incorrect parameters such as bit_rate, rate, width or height.\n"},
}


class PC:
    """a fake ffmpeg for studio.enc (its `subprocess` swapped for this): the card encoders this PC has - "ok", "never", "nodev",
    "other" (an unknown error), "busy" (the first test times out, then it works), "timeout" (every test) - and its real jobs
    (jobs[name] = "fail": a real job on that encoder fails, its libx264 redo works; "hang": it gives no answer - runs past its time
    limit, or fails as "NO LIMIT" when it got none). calls = (test / job, encoder) of each run, limits = the timeout= of each"""
    TimeoutExpired, CalledProcessError = subprocess.TimeoutExpired, subprocess.CalledProcessError
    CompletedProcess, PIPE, STDOUT, DEVNULL = subprocess.CompletedProcess, subprocess.PIPE, subprocess.STDOUT, subprocess.DEVNULL

    def __init__(self, nvenc="never", amf="never", qsv="never", jobs=None):
        self.state = {"nvenc": nvenc, "amf": amf, "qsv": qsv}
        self.jobs = dict(jobs or {})
        self.calls, self.cmds, self.limits = [], [], []

    def run(self, cmd, **kw):
        cmd = [str(c) for c in cmd]
        name = next((n for n, c in CODECS.items() if c in cmd), "x264")
        kind = "test" if "lavfi" in cmd else "job"
        self.calls.append((kind, name))
        self.cmds.append(cmd)
        self.limits.append(kw.get("timeout"))
        if name == "x264":
            return subprocess.CompletedProcess(cmd, 0, b"", b"")
        if kind == "job" and self.jobs.get(name) == "hang":
            if kw.get("timeout") is None:                          # (a real one would wait forever)
                return subprocess.CompletedProcess(cmd, 1, b"", b"NO LIMIT")
            raise subprocess.TimeoutExpired(cmd, kw["timeout"])
        st = self.state[name] if kind == "test" else ("fail" if self.jobs.get(name) == "fail" else "ok")
        if st == "busy":
            self.state[name] = "ok"
            raise subprocess.TimeoutExpired(cmd, kw.get("timeout"))
        if st == "timeout":
            raise subprocess.TimeoutExpired(cmd, kw.get("timeout"))
        if st == "ok":
            return subprocess.CompletedProcess(cmd, 0, b"", b"")
        err = ERR[name].get(st, b"[" + CODECS[name].encode() + b" @ 000001] Error submitting video frame to the encoder\n")
        return subprocess.CompletedProcess(cmd, 1, b"", err)

    def tests(self):
        return [n for k, n in self.calls if k == "test"]


def soak_rec(ok_=True, drv=None, **kw):
    """a kept soak test: a pass on THIS PC's driver by default"""
    return dict({"ok": ok_, "drv": ENC.driver_id() if drv is None else drv, "when": "2026-11-12 18:00", "minutes": 5.0,
                 "rounds": 12, "cuts": 36, "renders": 12, "why": "" if ok_ else "round 3: a cut failed", "qsv_here": False,
                 "amf_here": False}, **kw)


def fresh(pc=None, keep_cache=False, dotenv=None, soak=None, **env):
    """a new process on that PC: nothing tested in memory, the env switches as given, the probe cache emptied (keep_cache: kept),
    this test's .env = dotenv's lines, its soak file = soak ({name: record or True})"""
    for k in SWITCHES:
        os.environ.pop(k, None)
    os.environ.update(env)
    with open(NP.ENV_FILE, "w", encoding="utf-8") as fh:
        fh.write("".join(f"{k}={v}\n" for k, v in (dotenv or {}).items()))
    with open(SOAKF, "w", encoding="utf-8") as fh:
        json.dump({n: (soak_rec() if r is True else r) for n, r in (soak or {}).items()}, fh)
    if not keep_cache and os.path.exists(CACHE):
        os.remove(CACHE)
    ENC._ok, ENC._dec = None, None
    getattr(ENC, "_HW", {}).clear()
    getattr(ENC, "_UNSOAKED", set()).clear()
    ENC._RETEST.clear()
    ENC._SAID[:] = []
    if pc is not None:
        ENC.subprocess = pc
    return pc


def opt(*names, **more):
    """the opt-in the soak test writes: YTA_HWENC=nvenc,<names> in .env + a kept soak pass for each (this driver)"""
    return dict(dotenv={"YTA_HWENC": ",".join(("nvenc",) + names)}, soak={n: soak_rec(**more) for n in names})


def cache():
    try:
        with open(CACHE) as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def flags():
    """(render_parts --gpu, shorts --gpu, threed's segment encoder, fetch's clip args)"""
    return RP._gpu_flag(), SH.hf_enc_args(), T._venc(), F._clip_v()


def fetch_cmd(args, dest="out.mp4"):
    """the command fetch's _fast_cut builds around the encoder args (ffmpeg reading the window from the stream URL)"""
    return (["ffmpeg", "-y", "-v", "error", "-rw_timeout", "15000000", "-ss", "61.00", "-t", "7.50", "-i", "https://example.invalid/vp",
             "-an"] + list(args) + ["-pix_fmt", "yuv420p", "-movflags", "+faststart", dest])


def said(fn):
    """(fn()'s answer, what it printed on stdout + stderr)"""
    o, e = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(o), contextlib.redirect_stderr(e):
        r = fn()
    return r, o.getvalue() + e.getvalue()


GPU = ["--gpu"]
real_subprocess = subprocess
saved_env = {k: os.environ.get(k) for k in SWITCHES}
gs_spec = importlib.util.spec_from_file_location("gpu_setup_st", os.path.join(MAIN if MAIN and os.path.exists(os.path.join(
    MAIN, "tools", "gpu_setup.py")) else ROOT, "tools", "gpu_setup.py"))
GS = importlib.util.module_from_spec(gs_spec)
gs_spec.loader.exec_module(GS)
real_adapters = GS._adapters
try:
    print("1. a fake ffmpeg: which card encoder each PC gets")
    print(" the default since 2026-11-12 (overheat Ship A): NVENC only - AMD / Intel off until their soak test passed")
    pc = fresh(PC(amf="ok"))
    check("nothing set: order() = ['nvenc'] (the pre-11-11 order; 11-11 tried nvenc, amf, qsv)", lambda: ENC.order() == ["nvenc"])
    check("an AMD PC, nothing set: the processor (libx264), no --gpu, threed x264 - AMF never tested, only NVENC's test ran",
          lambda: ENC.hw() is None and flags() == ([], [], "x264", F.X264_QUICK) and pc.tests() == ["nvenc"] and "amf" not in cache())
    pc = fresh(PC(qsv="ok"))
    check("an Intel PC, nothing set: the processor, Quick Sync never tested", lambda: ENC.hw() is None and pc.tests() == ["nvenc"]
          and flags() == ([], [], "x264", F.X264_QUICK))
    print(" an AMD PC opted in (the member's Radeon: YTA_HWENC=nvenc,amf from its soak test, the pass kept for this driver)")
    pc = fresh(PC(amf="ok"), **opt("amf"))
    check("hw() = amf, its args = AMF's, codec h264_amf, NVENC off", lambda: ENC.hw() == "amf" and ENC.v() == ENC.AMF and
          ENC.hw_args("amf") == ENC.AMF and ENC.codec() == "h264_amf" and ENC.nvenc() is False)
    check("tests run: NVENC once (never: final at once), AMF once - Quick Sync never tested (not opted in)",
          lambda: pc.tests() == ["nvenc", "amf"])
    check("AMF's test = its real jobs' exact args on a tiny lavfi picture",
          lambda: any(c[c.index("-c:v"):c.index("-c:v") + len(ENC.AMF)] == ENC.AMF and "lavfi" in c for c in pc.cmds))
    c = cache()
    check("the cache: nvenc never, amf ok, no qsv entry; this PC's boot + ffmpeg ids", lambda: c["nvenc"]["ok"] is False and
          c["nvenc"]["why"] == "never" and c["amf"]["ok"] is True and "qsv" not in c and c["boot"] == ENC._boot_id()
          and c["ffmpeg"] == ENC.ffmpeg_id())
    check("fetch cuts on AMF, render_parts + shorts pass --gpu (its soak found no Intel chip), threed encodes its segments on amf",
          lambda: flags() == (GPU, GPU, "amf", ENC.AMF))
    pc = fresh(PC(amf="ok"), keep_cache=True, **opt("amf"))
    check("the next process: AMF from the cache, no test run", lambda: ENC.hw() == "amf" and pc.calls == [])

    print(" an Intel PC opted in (YTA_HWENC=nvenc,qsv + a kept Quick Sync soak pass)")
    pc = fresh(PC(qsv="ok"), **opt("qsv"))
    check("hw() = qsv, its args = QSV's (nv12 in), codec h264_qsv", lambda: ENC.hw() == "qsv" and ENC.v() == ENC.QSV and
          ENC.codec() == "h264_qsv" and ENC.QSV[-2:] == ["-pix_fmt", "nv12"])
    check("each tested once in order: nvenc, qsv (AMF never: not opted in)", lambda: pc.tests() == ["nvenc", "qsv"])
    check("Quick Sync's test = its real jobs' exact args too", lambda: any(
        c[c.index("-c:v"):c.index("-c:v") + len(ENC.QSV)] == ENC.QSV and "lavfi" in c for c in pc.cmds))
    c = cache()
    check("the cache: nvenc never, qsv ok, no amf entry", lambda: c["nvenc"]["why"] == "never" and c["qsv"]["ok"] is True
          and "amf" not in c)
    check("--gpu for the final render, threed on qsv, fetch on QSV", lambda: flags() == (GPU, GPU, "qsv", ENC.QSV))

    print(" NVIDIA + Intel (this PC's own kind: an RTX laptop with Intel graphics)")
    pc = fresh(PC(nvenc="ok", qsv="ok"))
    check("hw() = nvenc with the same NVENC args as before (p4, vbr, cq 19)", lambda: ENC.hw() == "nvenc" and ENC.nvenc() is True
          and ENC.v() == ["-c:v", "h264_nvenc", "-preset", "p4", "-rc", "vbr", "-cq", "19", "-b:v", "0", "-pix_fmt", "yuv420p"])
    check("only NVENC tested, nothing about AMD / Intel in the cache", lambda: pc.tests() == ["nvenc"] and "amf" not in cache()
          and "qsv" not in cache())
    check("--gpu, threed nvenc, fetch NVENC", lambda: flags() == (GPU, GPU, "nvenc", ENC.NV))

    print(" no card encoder at all")
    pc = fresh(PC())
    check("hw() None: libx264 (fetch: veryfast crf 18), no --gpu, threed x264", lambda: ENC.hw() is None and ENC.v() == ENC.X264
          and ENC.codec() == "libx264" and flags() == ([], [], "x264", F.X264_QUICK))
    check("one test, NVENC's (a 'not here' answer is final at once; AMD / Intel are not tested unless opted in)",
          lambda: pc.tests() == ["nvenc"])
    pc = fresh(PC(), keep_cache=True)
    check("the next process: no test at all (cached for the boot)", lambda: ENC.hw() is None and pc.calls == [])
    _drv = ENC.driver_id
    try:
        ENC.driver_id = lambda: "nvEncodeAPI64.dll:1000:1761000000"           # the old NVIDIA driver: NVENC "never" cached above?
        pc = fresh(PC())
        ENC.hw()
        pc = fresh(PC(nvenc="ok"), keep_cache=True)
        check("same driver, next process: NVENC stays off from the cache (no test)", lambda: ENC.hw() is None and pc.calls == [])
        ENC.driver_id = lambda: "nvEncodeAPI64.dll:2000:1762000000"           # the member updated the driver - NO restart
        pc = fresh(PC(nvenc="ok"), keep_cache=True)
        check("a NEW card driver without a restart: tested again at once -> NVENC (before: off until the next boot)",
              lambda: ENC.hw() == "nvenc" and pc.tests() == ["nvenc"] and cache().get("drv") == "nvEncodeAPI64.dll:2000:1762000000")
    finally:
        ENC.driver_id = _drv
    check("driver_id on this PC: the encode libraries present ('' off Windows / without a card driver)",
          lambda: isinstance(ENC.driver_id(), str) and (sys.platform == "win32" or ENC.driver_id() == ""))
    check("driver_id also names Intel's Quick Sync runtime (libmfxhw64.dll): an Intel driver update changes it, so a Quick Sync "
          "soak pass is voided by it", lambda: "libmfxhw64.dll" in ENC._DRV_LIBS and "nvEncodeAPI64.dll" in ENC._DRV_LIBS
          and "amfrt64.dll" in ENC._DRV_LIBS)
    pc = fresh(PC(amf="nodev"), **opt("amf"))
    check("an AMD driver but no AMD card answering: 'nodev' (re-tested after 1 h, no retry)",
          lambda: ENC.hw() is None and cache()["amf"]["why"] == "nodev" and pc.tests().count("amf") == 1)

    print(" the opt-in: honoured only with a kept soak pass for THIS driver (overheat Ship A)")
    cmd_q = ENC.soak_cmd("qsv") if hasattr(ENC, "soak_cmd") else "soak qsv"
    pc = fresh(PC(nvenc="ok", qsv="ok"), YTA_HWENC="qsv")
    r, out = said(lambda: (ENC.hw(), ENC.hw()))
    check("YTA_HWENC=qsv with no soak test on NVIDIA + Intel: Quick Sync NOT used (the processor), never tested, said ONCE with the "
          "command to run the test", lambda: r == (None, None) and pc.tests() == [] and out.count("[enc] YTA_HWENC names Intel "
                                                                                                   "Quick Sync") == 1
          and "no soak test has passed" in out and "tools\\gpu_setup.py soak qsv" in out.replace("/", "\\").replace(
              ".venv\\bin\\python", "x"))
    pc = fresh(PC(qsv="ok"), dotenv={"YTA_HWENC": "nvenc,qsv"}, soak={"qsv": soak_rec(False)})
    r, out = said(ENC.hw)
    check("a kept soak FAIL: not used, and said why (its soak test failed: round 3: a cut failed)",
          lambda: r is None and "qsv" not in pc.tests() and "its soak test failed (round 3: a cut failed)" in out)
    pc = fresh(PC(qsv="ok"), dotenv={"YTA_HWENC": "nvenc,qsv"}, soak={"qsv": soak_rec(drv="libmfxhw64.dll:1:1700000000")})
    r, out = said(ENC.hw)
    check("a pass on ANOTHER driver (the driver changed since): not used until the test passes again",
          lambda: r is None and "qsv" not in pc.tests() and "passed on an older graphics driver" in out)
    pc = fresh(PC(qsv="ok"), dotenv={"YTA_HWENC": "nvenc,qsv"}, soak={"qsv": True})
    check("...the same with a pass on THIS driver: Quick Sync, nothing said", lambda: said(ENC.hw) == ("qsv", "")
          and ENC.soaked("qsv") and ENC.soaked("nvenc"))

    print(" NVENC failing falls to the PROCESSOR, never to Quick Sync by itself (S2 - an NVIDIA laptop with an Intel chip)")
    pc = fresh(PC(nvenc="nodev", qsv="ok"))
    check("NVENC's test fails (the NVIDIA card switched off): the processor - Quick Sync never tested",
          lambda: ENC.hw() is None and pc.tests() == ["nvenc"])
    pc = fresh(PC(nvenc="ok", qsv="ok", jobs={"nvenc": "hang"}))
    out = io.StringIO()
    cmd = fetch_cmd(ENC.v())

    def job():
        with contextlib.redirect_stdout(out):
            return ENC.run(cmd, capture_output=True)
    check("NVENC stuck on a real job: the job redone on libx264, NVENC off - and the PROCESSOR from now on (11-11: Intel Quick Sync "
          "took over), Quick Sync never tested", lambda: ENC.hw() == "nvenc" and job().returncode == 0 and ENC.nvenc() is False
          and ENC.hw() is None and "qsv" not in pc.tests()
          and "NVIDIA NVENC gave no answer for 195 s (stuck): cutting on the CPU (libx264) from now on" in out.getvalue())
    pc = fresh(PC(nvenc="ok", qsv="ok", jobs={"nvenc": "fail"}))
    check("NVENC picked", lambda: ENC.hw() == "nvenc")
    pc.state["nvenc"] = "nodev"
    out = io.StringIO()
    cmd = fetch_cmd(ENC.v())
    check("an NVENC cut fails and its re-test too: the processor, never Quick Sync", lambda: job().returncode == 0
          and ENC.hw() is None and "qsv" not in pc.tests() and "cutting on the CPU (libx264)" in out.getvalue())
    pc = fresh(PC(nvenc="ok", qsv="ok", jobs={"nvenc": "hang"}), **opt("qsv"))
    out = io.StringIO()
    cmd = fetch_cmd(ENC.v())
    check("...opted in to Quick Sync (nvenc,qsv + its soak pass): NVENC stuck -> Quick Sync takes over (and says so)",
          lambda: ENC.hw() == "nvenc" and job().returncode == 0 and ENC.nvenc() is False and ENC.hw() == "qsv"
          and "NVIDIA NVENC gave no answer for 195 s (stuck): cutting on Intel Quick Sync from now on" in out.getvalue())

    print(" a busy AMF (opted in)")
    pc = fresh(PC(amf="busy"), **opt("amf"))
    t0 = time.time()
    check("its first test times out, the retry passes: AMF", lambda: ENC.hw() == "amf" and pc.tests().count("amf") == 2)
    pc = fresh(PC(amf="timeout"), **opt("amf"))
    check("every test times out: the processor, cached as a timeout (not 'never')", lambda: ENC.hw() is None
          and cache()["amf"]["why"] == "timeout" and pc.tests().count("amf") == 2)
    pc = fresh(PC(amf="ok"), keep_cache=True, **opt("amf"))
    check("...the next process within 10 min: not tested again", lambda: ENC.hw() is None and "amf" not in pc.tests())
    if "amf" in cache():
        d = cache()
        d["amf"]["t"] -= 700
        with open(CACHE, "w") as fh:
            json.dump(d, fh)
    pc = fresh(PC(amf="ok"), keep_cache=True, **opt("amf"))
    check("...after 10 min: tested again (the card is free now: AMF)", lambda: ENC.hw() == "amf" and pc.tests() == ["amf"])
    pc = fresh(PC(amf="other"), **opt("amf"))
    check("an unknown AMF error: retried once, then 'other'", lambda: ENC.hw() is None and cache()["amf"]["why"] == "other"
          and pc.tests().count("amf") == 2)
    print(f"       (the retries waited {time.time() - t0:.1f} s, 1.5 s each, as on a real PC)")

    print(" a real AMF job fails (opted in)")
    pc = fresh(PC(amf="ok"), **opt("amf"))
    check("AMF picked", lambda: ENC.hw() == "amf")
    pc.state["amf"], pc.jobs["amf"] = "nodev", "fail"                # the card is gone (a driver reset, switched off)
    pc.calls[:], pc.cmds[:] = [], []
    out = io.StringIO()
    cmd = fetch_cmd(ENC.v()) if hasattr(ENC, "AMF") else []
    check("ENC.run: the AMF job failed, the same command on libx264 worked", lambda: job().returncode == 0
          and pc.calls[:2] == [("job", "amf"), ("job", "x264")] and pc.cmds[1] == ENC.cpu_cmd(cmd))
    check("...AMF re-tested once, failed: off here and in the cache; Quick Sync NOT tested (not opted in) -> the processor",
          lambda: pc.calls[2:] == [("test", "amf")] and cache()["amf"]["ok"] is False
          and cache()["amf"]["why"] == "nodev" and ENC.hw() is None and ENC.v() == ENC.X264)
    check("...and it is said once, in plain words", lambda: out.getvalue().count("AMD AMF stopped working on this PC: cutting on "
                                                                                  "the CPU (libx264)") == 1)
    pc = fresh(PC(amf="ok", qsv="ok"), **opt("amf", "qsv"))
    check("AMD + Intel, both opted in: AMF first", lambda: ENC.hw() == "amf")
    pc.state["amf"], pc.jobs["amf"] = "never", "fail"
    out = io.StringIO()
    cmd = fetch_cmd(ENC.v()) if hasattr(ENC, "AMF") else []
    check("...its job fails and its re-test too: Intel Quick Sync takes over (opted in), and says so",
          lambda: job().returncode == 0 and ENC.hw() == "qsv" and "cutting on Intel Quick Sync from now on" in out.getvalue())
    pc = fresh(PC(amf="ok"), **opt("amf"))
    check("AMF picked again", lambda: ENC.hw() == "amf")
    pc.jobs["amf"] = "fail"                                          # this job fails for its own reasons, the card is fine
    pc.calls[:] = []
    out = io.StringIO()
    cmd = fetch_cmd(ENC.v()) if hasattr(ENC, "AMF") else []
    check("a job that fails for its own reasons: the re-test passes, AMF stays on",
          lambda: job().returncode == 0 and pc.tests() == ["amf"] and ENC.hw() == "amf" and out.getvalue() == "")
    pc.calls[:] = []
    check("...a second failure within 5 min: redone on libx264, no second re-test",
          lambda: job().returncode == 0 and pc.tests() == [] and ENC.hw() == "amf")

    print(" a card encoder that hangs on real jobs (a stuck driver; its tiny test still passes - 2026-11-11 review)")
    check("the time limit of a card job whose caller gave none: 2 min + 10 s per second of its -t values (none without one)",
          lambda: ENC._limit(fetch_cmd(ENC.QSV)) == 195.0 and ENC._limit(["ffmpeg", "-i", "a", "-c:v", "x", "o"]) is None
          and ENC._limit(["-ss", "1", "-t", "2.0", "-i", "a", "-ss", "5", "-t", "3", "-i", "a"]) == 170.0)
    pc = fresh(PC(qsv="ok", jobs={"qsv": "hang"}), **opt("qsv"))
    check("Quick Sync picked", lambda: ENC.hw() == "qsv")
    pc.calls[:], pc.limits[:], pc.cmds[:] = [], [], []
    out = io.StringIO()
    cmd = fetch_cmd(ENC.v()) if hasattr(ENC, "QSV") else []
    check("ENC.run with no limit of its own (the rushes pool, clean_cuts ...): the card job gets 195 s for its 7.5 s, runs past it, "
          "and is redone on libx264 with the caller's own limit (none)", lambda: job().returncode == 0
          and pc.calls == [("job", "qsv"), ("job", "x264")] and pc.limits == [195.0, None] and pc.cmds[1] == ENC.cpu_cmd(cmd))
    check("...Quick Sync off at once, WITHOUT a re-test (the stuck driver would pass it), cached as a timeout, said once",
          lambda: ENC.hw() is None and not ENC.on("qsv") and pc.tests() == [] and cache()["qsv"]["why"] == "timeout"
          and out.getvalue().count("Intel Quick Sync gave no answer for 195 s (stuck): cutting on the CPU (libx264) from now on") == 1)
    pc.calls[:] = []
    check("a cut made before that (a queued job still holding Quick Sync's args): straight to libx264, no wait on the card",
          lambda: job().returncode == 0 and pc.calls == [("job", "x264")])
    pc = fresh(PC(qsv="ok"), keep_cache=True, **opt("qsv"))
    check("...the next process within 10 min: not tried (the cached timeout), no test", lambda: ENC.hw() is None and pc.calls == [])

    def two_cuts(pc, **kw):
        """fetch's local cut of two windows on that PC -> (each cut's [(job, encoder, limit)], what fetch said, the error)"""
        fresh(pc, **kw)
        F._CPU_SLOW[:] = []
        said_, runs, err = [], [], None
        real_say = F.netproxy.say
        F.netproxy.say = lambda m, *a, **k: said_.append(m)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                ENC.hw()
                for k in range(2):
                    pc.calls[:], pc.limits[:], pc.cmds[:] = [], [], []
                    F._local_cut_("in.mp4", f"out{k}.mp4", 2.0, 7.5, 30, 1080)
                    runs.append([(kd, n, lim, F.X264_QUICK[-1] in c) for (kd, n), lim, c in zip(pc.calls, pc.limits, pc.cmds)])
        except Exception as e:                                     # noqa: BLE001
            err = e
        finally:
            F.netproxy.say = real_say
            F._CPU_SLOW[:] = []
        return runs, said_, err
    b = F.cut_budget(7.5, 30, 1080)
    runs, said_, err = two_cuts(PC(qsv="ok", jobs={"qsv": "hang"}), **opt("qsv"))
    check(f"fetch's local cut on a stuck Quick Sync: killed at the cut's budget ({b} s), cut on libx264 at once, no LocalCutError; "
          "the next clip straight on the CPU (x264 veryfast) - was: every clip waited the full limit, then failed",
          lambda: err is None and runs == [[("job", "qsv", b, False), ("job", "x264", b, False)],
                                           [("job", "x264", F.LOCAL_CUT_MAX, True)]])
    check("...and never 'a busy or slow processor' (it was the card)", lambda: not any("not the internet" in s for s in said_))

    print(" the switches")
    pc = fresh(PC(nvenc="ok", amf="ok", qsv="ok"), YTA_NO_NVENC="1")
    check("YTA_NO_NVENC=1: the processor (no card encoder at all), not one test run",
          lambda: ENC.hw() is None and ENC.nvenc() is False and ENC.v() == ENC.X264 and flags() == ([], [], "x264", F.X264_QUICK)
          and pc.calls == [])
    pc = fresh(PC(nvenc="ok", amf="ok", qsv="ok"), YTA_NO_NVENC="1", YTA_HWENC="qsv", soak={"qsv": True})
    check("YTA_NO_NVENC=1 beats YTA_HWENC=qsv", lambda: ENC.hw() is None and pc.calls == [])
    pc = fresh(PC(nvenc="ok", qsv="ok"), YTA_HWENC="qsv", soak={"qsv": True})
    check("YTA_HWENC=qsv (soaked) on NVIDIA + Intel: Quick Sync, NVENC never tested (nvenc() False)",
          lambda: ENC.hw() == "qsv" and ENC.nvenc() is False and pc.tests() == ["qsv"])
    pc = fresh(PC(nvenc="ok", qsv="ok"), YTA_HWENC="cpu")
    check("YTA_HWENC=cpu: the processor, no test", lambda: ENC.hw() is None and pc.calls == [])
    pc = fresh(PC(amf="ok", qsv="ok"), YTA_HWENC="qsv,amf", soak={"qsv": True, "amf": True})
    check("YTA_HWENC=qsv,amf (both soaked) on AMD + Intel: that order (Quick Sync)", lambda: ENC.hw() == "qsv"
          and pc.tests() == ["qsv"])
    pc = fresh(PC(amf="ok", qsv="ok"), YTA_HWENC="amf, qsv", soak={"qsv": True, "amf": True})
    check("YTA_HWENC=amf, qsv: AMF", lambda: ENC.hw() == "amf" and pc.tests() == ["amf"])
    pc = fresh(PC(amf="ok"), YTA_HWENC="nvenc")
    check("YTA_HWENC=nvenc on an AMD PC: only NVENC tried -> the processor", lambda: ENC.hw() is None and pc.tests() == ["nvenc"])

    print(" the switches from .env, read at every step (S6: they were environment-only, frozen by a studio restart)")
    pc = fresh(PC(nvenc="ok"), dotenv={"YTA_NO_NVENC": "1"})
    check("YTA_NO_NVENC=1 as a .env line (no environment variable): the processor, no test", lambda: ENC.hw() is None
          and pc.calls == [])
    with open(NP.ENV_FILE, "w") as fh:
        fh.write("YTA_NO_NVENC=0\n")
    check("...the line changed to 0 in the SAME process (no restart): NVENC again (0 / false / no / off = not set)",
          lambda: ENC.order() == ["nvenc"] and ENC.hw() == "nvenc")
    pc = fresh(PC(nvenc="ok"), dotenv={"YTA_HWENC": "nvenc"}, YTA_HWENC="cpu")
    check(".env beats the environment: YTA_HWENC=cpu as a Windows variable, nvenc in .env -> NVENC", lambda: ENC.hw() == "nvenc")
    pc = fresh(PC(nvenc="ok", qsv="ok"), dotenv={"YTA_HWENC": "qsv"}, soak={"qsv": True})
    check("YTA_HWENC=qsv in .env (soaked) on NVIDIA + Intel: Quick Sync, NVENC never tested", lambda: ENC.hw() == "qsv"
          and pc.tests() == ["qsv"])
    pc = fresh(PC(nvenc="ok"), dotenv={"YTA_NO_HWDEC": "1"})
    check("YTA_NO_HWDEC=1 in .env: decoding on the processor, NVDEC never tested", lambda: ENC.hwdec() == [] and pc.calls == [])
    fresh(PC(nvenc="ok"), dotenv={"YTA_RENDER_WORKERS": "3"})
    check("YTA_RENDER_WORKERS=3 in .env: 3 Chrome workers a part", lambda: RP._workers(1) == 3 and RP._workers(3) == 3)
    with open(NP.ENV_FILE, "w") as fh:
        fh.write("YTA_RENDER_WORKERS=7\n")
    check("...changed to 7 while the studio runs: 7 at the next part", lambda: RP._workers(1) == 7)

    def doctor(gb=32.0):
        """the doctor's count on a PC with `gb` GB of RAM (since 2026-11-18, bug mwlc0gxd: under render_parts.LOW_RAM_GB the
        doctor gets LOW_RAM_WORKERS - with the real RAM reader this check failed on every PC under 12 GB)"""
        keep = dict(RP._RAM)
        RP._RAM["gb"] = gb
        RP.DOCTOR_WORKERS.append(2)
        try:
            return RP._workers(1)
        finally:
            RP.DOCTOR_WORKERS.pop()
            RP._RAM.clear()
            RP._RAM.update(keep)
    check("...the render doctor's own half (fewer workers after lost frames) beats the .env line", lambda: doctor() == 2
          and RP._workers(1) == 7)
    check("...on a PC under 12 GB of RAM the doctor's re-render keeps the low-memory count (1 Chrome worker)",
          lambda: doctor(7.5) == RP.LOW_RAM_WORKERS == 1 and RP._workers(1) == 7)
    fresh(None, dotenv={"YTA_NO_SUBJECT_FILMS": "1"})
    check("YTA_NO_SUBJECT_FILMS=1 in .env: no subject films for the plan", lambda: F._films_off("zz_encst", {"subject": ""})
          == "YTA_NO_SUBJECT_FILMS is set")

    def gate_device():
        """gate._device() with a CUDA PyTorch that has room (a fake one: the real import takes seconds)"""
        from studio import gate as G, torchguard
        old = (sys.modules.get("torch"), torchguard.before_torch, G._free_vram)
        sys.modules["torch"] = types.SimpleNamespace(cuda=types.SimpleNamespace(is_available=lambda: True,
                                                                                mem_get_info=lambda: (8e9, 8e9)))
        torchguard.before_torch, G._free_vram = (lambda *a, **k: None), (lambda: 8e9)
        try:
            return G._device()
        finally:
            torchguard.before_torch, G._free_vram = old[1], old[2]
            if old[0] is None:
                sys.modules.pop("torch", None)
            else:
                sys.modules["torch"] = old[0]
    fresh(None, dotenv={"YTA_GATE_DEVICE": "cpu"})
    check("YTA_GATE_DEVICE=cpu in .env: the picture checks on the processor (a CUDA card with room there)",
          lambda: gate_device() == "cpu")
    fresh(None)
    check("...without it: cuda (the same fake card)", lambda: gate_device() == "cuda")

    def tr_device():
        from studio import transcribe as TR
        old = (TR._cuda_ok, TR._ct2_type)
        TR._cuda_ok, TR._ct2_type = (lambda: True), (lambda: "float16")
        try:
            return TR._device()
        finally:
            TR._cuda_ok, TR._ct2_type = old
    fresh(None, dotenv={"YTA_TRANSCRIBE_DEVICE": "cpu"})
    check("YTA_TRANSCRIBE_DEVICE=cpu in .env: transcription on the processor (int8)", lambda: tr_device() == ("cpu", "int8"))
    fresh(None, dotenv={"YTA_GATE_DEVICE": "cpu", "YTA_HWENC": "nvenc"}, YTA_NO_NVENC="1", YTA_HWENC="cpu")
    check("the set switches with where: YTA_HWENC=nvenc (.env; the environment's cpu ignored), YTA_NO_NVENC=1 (environment), "
          "YTA_GATE_DEVICE=cpu (.env)", lambda: ENC.switches_line() == "YTA_HWENC=nvenc (.env; the environment's YTA_HWENC=cpu is "
                                                                     "ignored), YTA_NO_NVENC=1 (environment), YTA_GATE_DEVICE=cpu (.env)")
    from studio import preflight as PF
    check("preflight: a SWITCHES SET warning names them (a forgotten line keeps a path off)",
          lambda: (PF.switches_set() or "").startswith("SWITCHES SET: YTA_HWENC=nvenc (.env") and "YTA_GATE_DEVICE=cpu" in
          PF.switches_set())
    fresh(None)
    check("...none set: no warning; gpu_setup check prints a 'Switches set' line and the kept soak tests",
          lambda: PF.switches_set() is None and ENC.switches_line() == "none" and "Switches set" in inspect.getsource(GS.check)
          and "soak_lines()" in inspect.getsource(GS.check))

    print(" fetch's fallbacks, for each card encoder's args")
    for name in ("nvenc", "amf", "qsv"):
        def held_ok(name=name):
            cmd = fetch_cmd(ENC.hw_args(name))
            i = cmd.index("-c:v")
            want = cmd[:i] + ENC.X264 + cmd[i + len(ENC.hw_args(name)):]
            return ENC.held(cmd) == (name, i) and ENC.cpu_cmd(cmd) == want and ENC.held(want) == (None, -1)
        check(f"{name}: held() finds its block, cpu_cmd() swaps exactly it for libx264", held_ok)

    class Popen:
        """fetch._watch's ffmpeg: a command on a card encoder answers as Popen.mode says - "encfail" (its encoder fails, its error
        line names it, as FFmpeg's do), "refused" (HTTP 403 before any encoder: no encoder named), "stuck" (no frame until the
        limit); libx264 always works"""
        seen, mode = [], "encfail"

        def __init__(self, cmd, **kw):
            Popen.seen.append(list(cmd))
            self.returncode = None
            card = next((c for c in CODECS.values() if c in cmd), None)
            self.m = Popen.mode if card else "ok"
            self.stdout = io.BytesIO(b"" if self.m in ("stuck", "refused") else b"frame=12\nprogress=continue\n")
            self.stderr = io.BytesIO({"encfail": b"[vost#0:0/" + (card or "").encode() + b" @ 01] Error while opening encoder\n",
                                      "refused": b"[https @ 01] HTTP error 403 Forbidden\nError opening input: Server returned 403 "
                                                 b"Forbidden (access denied)\n"}.get(self.m, b""))

        def wait(self, timeout=None):
            if self.m == "stuck" and self.returncode is None and timeout is not None:
                raise subprocess.TimeoutExpired("ffmpeg", timeout)
            if self.returncode is None:
                self.returncode = 0 if self.m == "ok" else 1
            return self.returncode

        def kill(self):
            self.returncode = 1
    real_fsub = F.subprocess
    F.subprocess = types.SimpleNamespace(Popen=Popen, PIPE=subprocess.PIPE, STDOUT=subprocess.STDOUT,
                                         TimeoutExpired=subprocess.TimeoutExpired)

    def watch(mode, name):
        """fetch._watch of fetch's stream-cut command on card encoder `name` -> (its answer, the ffmpeg runs it made)"""
        Popen.seen[:], Popen.mode = [], mode
        with contextlib.redirect_stdout(io.StringIO()):
            return F._watch(fetch_cmd(ENC.hw_args(name)), 30), list(Popen.seen)
    try:
        for name in ("nvenc", "amf", "qsv"):
            def watch_ok(name=name):
                (rc, *_), seen = watch("encfail", name)
                cmd = fetch_cmd(ENC.hw_args(name))
                second = seen[1] if len(seen) > 1 else []
                return (rc == 0 and len(seen) == 2 and second[:1] + second[4:] == ENC.cpu_cmd(cmd)
                        and second[1:4] == ["-nostats", "-progress", "pipe:1"])
            check(f"fetch._watch ({name}'s encoder fails on the stream cut, its error names it): the same command once more on "
                  "libx264", watch_ok)
        check("a refused stream (HTTP 403 - the error names no encoder): never asked twice, no libx264 redo (was: 2 requests)",
              lambda: (lambda r: r[0][0] != 0 and len(r[1]) == 1)(watch("refused", "qsv")))
        pc = fresh(PC(qsv="ok"), **opt("qsv"))
        check("Quick Sync picked", lambda: ENC.hw() == "qsv")
        pc.state["qsv"], pc.calls[:] = "never", []
        check("its encoder fails on a stream cut, the libx264 redo works: Quick Sync tested again (like ENC.run), failed -> off",
              lambda: watch("encfail", "qsv")[0][0] == 0 and pc.tests() == ["qsv"] and not ENC.on("qsv") and ENC.hw() is None)
        pc = fresh(PC(qsv="ok"), **opt("qsv"))
        check("Quick Sync picked", lambda: ENC.hw() == "qsv")
        pc.calls[:] = []
        check("a stream cut killed at the limit with no frame, the card's test passes: the stream's verdict as before (timed out, "
              "0 frames -> TooSlow), one run, Quick Sync stays on", lambda: (lambda r: r[0][2] is True and r[0][4] == 0
                                                                                   and len(r[1]) == 1)(watch("stuck", "qsv"))
              and pc.tests() == ["qsv"] and ENC.hw() == "qsv")
        pc = fresh(PC(qsv="ok"), **opt("qsv"))
        check("Quick Sync picked", lambda: ENC.hw() == "qsv")
        pc.state["qsv"], pc.calls[:] = "timeout", []
        check("...the card's test fails too (stuck): Quick Sync off, the cut redone on libx264 with a new limit (not TooSlow)",
              lambda: (lambda r: r[0][0] == 0 and r[0][2] is False and len(r[1]) == 2 and ENC.held(r[1][1])[0] is None)
              (watch("stuck", "qsv")) and not ENC.on("qsv"))
        check("...the next stream cut of a command still holding Quick Sync's args: no test, straight to libx264 when it stalls",
              lambda: (lambda r: r[0][0] == 0 and len(r[1]) == 2)(watch("stuck", "qsv")) and pc.tests().count("qsv") == 1)
    finally:
        F.subprocess = real_fsub

    def budget(pc, want_args, want_timeout, **kw):
        fresh(pc, **kw)
        rec = []
        real_run = ENC.run
        ENC.run = lambda cmd, **kw: (rec.append((list(cmd), kw.get("timeout"))), subprocess.CompletedProcess(cmd, 0, b"", b""))[1]
        try:
            F._CPU_SLOW[:] = []
            F._local_cut_("in.mp4", "out.mp4", 2.0, 7.5, 30, 1080)
        finally:
            ENC.run = real_run
        i = rec[0][0].index("-c:v") if rec else 0
        budget.last = rec[0][0] if rec else []
        return len(rec) == 1 and rec[0][0][i:i + len(want_args)] == want_args and rec[0][1] == want_timeout
    for name, kw in (("amf", {"amf": "ok"}), ("qsv", {"qsv": "ok"})):
        check(f"the local cut on {name} (opted in): the card's args under the cut's time budget, as NVENC",
              lambda name=name, kw=kw: budget(PC(**kw), ENC.hw_args(name), F.cut_budget(7.5, 30, 1080), **opt(name)))
    check("the local cut without a card: x264 veryfast, no time budget (LOCAL_CUT_MAX)",
          lambda: budget(PC(), F.X264_QUICK, F.LOCAL_CUT_MAX))

    print(" threed + config")
    src = open(os.path.join(ROOT, "studio", "threed", "capture.js"), encoding="utf-8").read()
    m = re.search(r"const VENC = \{(.*?)\n\s*\};", src, re.S)
    table = {k: re.findall(r'"([^"]*)"', v) for k, v in re.findall(r"(\w+): \[([^\]]*)\]", m.group(1))} if m else {}

    def same_opts(name):
        mine, theirs = table.get(name, []), ENC.hw_args(name)
        opts = lambda a: [x for x in a if x.startswith("-") and not x.lstrip("-").isdigit()]
        return mine[:2] == theirs[:2] and set(opts(mine)) <= set(opts(theirs))
    check("capture.js: an args list for nvenc / amf / qsv / x264, picked by THREED_VENC",
          lambda: set(table) == {"nvenc", "amf", "qsv", "x264"} and "VENC[process.env.THREED_VENC] || VENC.x264" in src)
    check("capture.js's AMF / Quick Sync segments use only options enc's own test ran (the same encoder, values aside)",
          lambda: same_opts("amf") and same_opts("qsv"))
    check("capture.js: a segment encoder that takes no frame (or does not exit after the last one) for 60 s is killed - the capture "
          "fails and threed renders with HyperFrames (was: it waited forever)", lambda: 'encWait(enc.stdin, "drain"' in src
          and 'encWait(enc, "close"' in src and "enc.kill()" in src and "60000" in src and 'enc.stdin.on("error"' in src)

    print(" the final render (HyperFrames --gpu)")
    LOGS = {"browser": "Failed: Browser was not found at the configured executablePath (C:\\nonexistent\\chrome-headless-shell.exe)\n",
            "card": "Failed: Streaming encoder exited before frame 0 was written: FFmpeg exited with code 1\nffmpeg stderr (tail):\n"
                    "[h264_qsv @ 000001] Error submitting video frame to the encoder\n",
            "nvcard": "Failed: Streaming encoder exited before frame 0 was written: FFmpeg exited with code 1\nffmpeg stderr (tail):\n"
                      "[h264_nvenc @ 000001] OpenEncodeSessionEx failed: out of memory (10)\n",
            "stuck": "FFmpeg exited with code 1\nFFmpeg stopped after 600000 ms without consuming a frame.\n"}
    check("render_parts.gpu_failed: the card's own error (named) and a stuck encoder (HyperFrames' words) yes, a browser failure no",
          lambda: RP.gpu_failed(LOGS["card"]) and RP.gpu_failed(LOGS["stuck"]) and not RP.gpu_failed(LOGS["browser"])
          and not RP.gpu_failed("") and not RP.gpu_failed("[INFO] streaming-encode gate {...}\n   GPU: encoder GPU + browser GPU"))

    def renders(text):
        """render_parts._render of a scratch part whose renderer always fails, logging `text` -> [--gpu?] of each renderer run"""
        from studio import procprio, ffmix as FM, vendor
        runs = []

        def fake(cmd, **kw):
            runs.append("--gpu" in cmd)
            kw["stdout"].write(text)
            return 1
        saved = (procprio.run, FM.hf_premix, vendor.localize, RP.ROOT)
        procprio.run, FM.hf_premix, vendor.localize, RP.ROOT = fake, (lambda *a, **k: None), (lambda *a, **k: None), TMP
        try:
            os.makedirs(os.path.join(TMP, "projects", "encst_p1", "hf"), exist_ok=True)
            with contextlib.redirect_stdout(renders.out):
                RP._render("encst", 1, workers=1)
        finally:
            procprio.run, FM.hf_premix, vendor.localize, RP.ROOT = saved
        return runs
    renders.out = io.StringIO()
    fresh(PC(qsv="ok"), **opt("qsv"))
    check("render_parts on an opted-in Intel PC, the browser failed: ONE render (--gpu) - _run's own retry takes it from there - and "
          "the card stays on", lambda: renders(LOGS["browser"]) == [True] and ENC.on("qsv") and ENC.hw() == "qsv")
    renders.out = io.StringIO()
    check("...the card's encoder failed: the same render again without --gpu (as before)", lambda: renders(LOGS["card"]) == [True, False])
    check("...AND Quick Sync SWITCHED OFF (S4: was only that part redone): off here and in the shared cache ('render', tested again "
          "after 1 h), said once in plain words", lambda: not ENC.on("qsv") and cache()["qsv"]["why"] == "render"
          and renders.out.getvalue().count("[enc] Intel Quick Sync failed inside a render: switched off - clip cuts and renders use "
                                           "the processor (libx264) from now on") == 1)
    check("...the next part: ONE render without --gpu (the card is not given the same work again), the clips cut on the processor",
          lambda: renders(LOGS["browser"]) == [False] and RP._gpu_flag() == [] and F._clip_v() == F.X264_QUICK)
    check("...another process within the hour: Quick Sync not tried (the cached 'render' entry), no test",
          lambda: (fresh(PC(qsv="ok"), keep_cache=True, **opt("qsv")), ENC.hw())[1] is None and ENC.subprocess.calls == [])
    fresh(PC(qsv="ok"), **opt("qsv"))
    check("...the encoder stuck (HyperFrames stopped it, no encoder named): the same render without --gpu, and the card --gpu was "
          "given for switched off", lambda: renders(LOGS["stuck"]) == [True, False] and not ENC.on("qsv"))
    pc = fresh(PC(nvenc="ok"))
    renders.out = io.StringIO()
    # (overheat Ship A review, 2026-11-12: NVENC's "OpenEncodeSessionEx failed: out of memory (10)" = the GeForce session cap /
    # full VRAM, transient - it switched NVENC off for 1 h with no re-test, every NVIDIA PC's cuts + renders on the processor)
    check("an NVIDIA PC whose NVENC fails inside a render with its BUSY error: that part again on the processor, NVENC re-tested "
          "once like a failed cut - it answers, so it STAYS ON (the cuts on NVENC, the next part --gpu), nothing said",
          lambda: renders(LOGS["nvcard"]) == [True, False] and ENC.on("nvenc") and ENC.hw() == "nvenc" and ENC.v() == ENC.hw_args("nvenc")
          and RP._gpu_flag() == GPU and cache()["nvenc"]["ok"] is True and "failed inside a render" not in renders.out.getvalue()
          and pc.tests().count("nvenc") >= 3)
    pc = fresh(PC(nvenc="ok"))
    renders.out = io.StringIO()
    check("...the same error and NVENC's re-test fails too (the card is gone): switched off like a failed cut (its test's own "
          "reason, not 'render'), the next part and the cuts on the processor",
          lambda: (lambda r: r[0] is True and "NVIDIA NVENC stopped working on this PC" in r[1])
          (said(lambda: (ENC.hw(), pc.state.update(nvenc="other"), RP.card_off(LOGS["nvcard"]))[2]))
          and ENC.nvenc() is False and RP._gpu_flag() == [] and cache()["nvenc"]["why"] == "other")
    fresh(PC(nvenc="ok"))
    renders.out = io.StringIO()
    check("...NVENC STUCK inside a render (HyperFrames' words, no re-test: a stuck driver passes the tiny test): switched off, "
          "said once", lambda: renders(LOGS["stuck"]) == [True, False] and ENC.nvenc() is False and RP._gpu_flag() == []
          and cache()["nvenc"]["why"] == "render" and "NVIDIA NVENC failed inside a render" in renders.out.getvalue())
    pc = fresh(PC(nvenc="ok", qsv="ok"), **opt("qsv"))
    check("NVIDIA + Intel opted in (nvenc,qsv): a part whose log names Quick Sync (HyperFrames fell to it) switches off Quick Sync "
          "only - never the working NVENC it never used", lambda: (ENC.hw(), RP.card_off(LOGS["card"]))[1] is True
          and ENC.on("nvenc") and not ENC.on("qsv") and ENC.hw() == "nvenc")

    print(" --gpu after a card was switched off (HyperFrames tests NVENC, Quick Sync, AMF ITSELF, in that order - review 2026-11-12)")
    fresh(PC(nvenc="ok", qsv="ok"), **opt("qsv"))
    check("NVIDIA + Intel opted in, NVENC stuck in a render and switched off: the cuts move to Quick Sync, but the next part gets NO "
          "--gpu (HyperFrames would test NVENC first and its 1-frame test passes on a stuck driver)",
          lambda: (ENC.hw(), RP.card_off(LOGS["stuck"]))[1] is True and not ENC.on("nvenc") and ENC.hw() == "qsv"
          and RP._gpu_flag() == [] and SH.hf_enc_args() == [])
    fresh(PC(qsv="ok", amf="ok"), dotenv={"YTA_HWENC": "nvenc,qsv,amf"}, soak={"qsv": soak_rec(amf_here=True),
                                                                              "amf": soak_rec(qsv_here=True)})
    check("Intel + AMD both opted in: Quick Sync fails a render -> the cuts on AMF, and NO --gpu (HyperFrames would give the "
          "switched-off Quick Sync the part again before AMF)", lambda: (ENC.hw() == "qsv", RP._gpu_flag() == GPU,
                                                                         RP.card_off(LOGS["card"]))[:2] == (True, True)
          and ENC.hw() == "amf" and RP._gpu_flag() == [] and SH.hf_enc_args() == [])
    check("...another process within the hour: still no --gpu (the cached 'render' entry)",
          lambda: (fresh(PC(qsv="ok", amf="ok"), keep_cache=True, dotenv={"YTA_HWENC": "nvenc,qsv,amf"},
                         soak={"qsv": soak_rec(amf_here=True), "amf": soak_rec(qsv_here=True)}), ENC.hw())[1] == "amf"
          and RP._gpu_flag() == [])
    pc = fresh(PC(nvenc="ok", qsv="ok"))
    check("an NVIDIA laptop with an Intel chip (nothing set): NVENC tested FRESH before --gpu - the cached 'ok' is not enough (NVENC "
          "gone since: HyperFrames would encode the part on the unsoaked Intel chip) -> that render on the processor, the cuts "
          "still on NVENC (no switch-off), said plainly; NVENC answering again = --gpu again (each render tests it once more)",
          lambda: (ENC.hw(), pc.state.update(nvenc="other"))[0] == "nvenc"
          and (lambda r: r[0] == [] and "did not answer its test just now" in r[1])(said(RP._gpu_flag))
          and said(SH.hf_enc_args)[0] == [] and ENC.hw() == "nvenc" and ENC.on("nvenc") and "qsv" not in pc.tests()
          and (pc.state.update(nvenc="ok"), RP._gpu_flag())[1] == GPU)
    check("render_parts.card_off: a browser failure switches nothing off (False)", lambda: (fresh(PC(nvenc="ok")), ENC.hw(),
                                                                                            RP.card_off(LOGS["browser"]))[2] is False
          and ENC.on("nvenc"))

    def short_render(log):
        """studio.shorts.render of a scratch short whose --gpu render fails with `log` -> [--gpu?] of each HyperFrames run"""
        from studio import vendor
        runs, base = [], os.path.join(TMP, "shorts")

        def fake_run(cmd, **kw):
            runs.append("--gpu" in cmd)
            if "--gpu" in cmd:
                return subprocess.CompletedProcess(cmd, 1, log, "")
            open(cmd[cmd.index("-o") + 1], "wb").write(b"x")
            return subprocess.CompletedProcess(cmd, 0, "", "")
        saved = (SH.P, SH.jl, SH.run, SH.progress, SH.subprocess, SH._dur, vendor.localize)
        SH.P = lambda slug, *a: os.path.join(base, slug, *a)
        SH.jl = lambda p: {"fps": 30, "total": 5.0}
        SH.run = lambda *a, **k: None
        SH.progress = types.SimpleNamespace(set=lambda *a, **k: None)
        SH.subprocess = types.SimpleNamespace(run=fake_run, CompletedProcess=subprocess.CompletedProcess)
        SH._dur = lambda p: 5.0
        vendor.localize = lambda *a, **k: None
        try:
            with contextlib.redirect_stdout(short_render.out):
                SH.render("encst_short", workers=2)
        finally:
            SH.P, SH.jl, SH.run, SH.progress, SH.subprocess, SH._dur, vendor.localize = saved
        return runs
    short_render.out = io.StringIO()
    fresh(PC(amf="ok"), **opt("amf"))
    check("shorts.render on an opted-in AMD PC, the card fails in the render: the short again without --gpu (as before)",
          lambda: short_render(LOGS["card"].replace("h264_qsv", "h264_amf")) == [True, False])
    check("...AND AMF SWITCHED OFF (S4): the next short gets no --gpu, the clips cut on the processor, said once",
          lambda: not ENC.on("amf") and SH.hf_enc_args() == [] and F._clip_v() == F.X264_QUICK
          and short_render.out.getvalue().count("AMD AMF failed inside a render: switched off") == 1)
    def other_render(mod, call):
        """a stickman / text-effect HyperFrames render whose --gpu run fails with the card's log -> [--gpu?] of each run"""
        from studio import vendor, ffmix as FM
        runs = []

        def fake_run(cmd, **kw):
            runs.append("--gpu" in cmd)
            return subprocess.CompletedProcess(cmd, 1, LOGS["card"], "")
        saved = (mod.subprocess, vendor.localize, FM.hf_premix)
        mod.subprocess = types.SimpleNamespace(run=fake_run, CompletedProcess=subprocess.CompletedProcess)
        vendor.localize, FM.hf_premix = (lambda *a, **k: None), (lambda *a, **k: None)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                try:
                    call()
                except SystemExit:                                 # (textfx stops on a failed render)
                    pass
        finally:
            mod.subprocess, vendor.localize, FM.hf_premix = saved
        return runs
    from studio import stickman as STK, textfx as TFX
    os.makedirs(os.path.join(TMP, "stk_hf"), exist_ok=True)
    fresh(PC(qsv="ok"), **opt("qsv"))
    check("a stickman render whose card fails: Quick Sync switched off too (its next render and the cuts on the processor)",
          lambda: other_render(STK, lambda: STK._hf_render(os.path.join(TMP, "stk_hf"), os.path.join(TMP, "stk.mp4"))) == [True]
          and not ENC.on("qsv") and SH.hf_enc_args() == [])
    fresh(PC(qsv="ok"), **opt("qsv"))
    check("a text-effect (textfx) render whose card fails: Quick Sync switched off too",
          lambda: other_render(TFX, lambda: TFX.render(os.path.join(TMP, "stk_hf"), os.path.join(TMP, "tfx", "o.mp4"))) == [True]
          and not ENC.on("qsv"))

    print(" --gpu for an opted-in AMD card (HyperFrames tests Quick Sync BEFORE AMF itself)")
    fresh(PC(amf="ok", qsv="ok"), **opt("amf", qsv_here=True))
    check("AMF opted in, its soak found a Quick Sync chip too (not opted in): the cuts on AMF, NO --gpu for the render (HyperFrames "
          "would encode on the untested Intel chip)", lambda: ENC.hw() == "amf" and RP._gpu_flag() == [] and SH.hf_enc_args() == []
          and "qsv" not in ENC.subprocess.tests())
    fresh(PC(amf="ok", qsv="ok"), dotenv={"YTA_HWENC": "nvenc,amf,qsv"}, soak={"amf": soak_rec(qsv_here=True), "qsv": True})
    check("...Quick Sync opted in too: --gpu", lambda: ENC.hw() == "amf" and RP._gpu_flag() == GPU and SH.hf_enc_args() == GPU)
    # (overheat Ship A review, 2026-11-12: only the AMF case was guarded - a busy Quick Sync misses HyperFrames' 2-s test (4 of 9
    # renders on 11-11) and the part fell to the never-soaked AMD card, the prime-suspect workload)
    fresh(PC(amf="ok", qsv="ok"), **opt("qsv", amf_here=True))
    check("Quick Sync opted in, its soak found an AMD card too (not opted in): the cuts on Quick Sync, NO --gpu (HyperFrames falls "
          "to the unsoaked AMD card when Quick Sync misses its 2 s)", lambda: ENC.hw() == "qsv" and RP._gpu_flag() == []
          and SH.hf_enc_args() == [] and "amf" not in ENC.subprocess.tests())
    fresh(PC(qsv="ok"), **opt("qsv", amf_here=False))
    check("...its soak found no AMD card: --gpu; a Quick Sync record from before this rule (no amf_here): no --gpu (the safe side)",
          lambda: RP._gpu_flag() == GPU and SH.hf_enc_args() == GPU
          and (fresh(PC(qsv="ok"), dotenv={"YTA_HWENC": "nvenc,qsv"}, soak={"qsv": {k: v for k, v in soak_rec().items()
                                                                                    if k != "amf_here"}}), RP._gpu_flag())[1] == [])
    fresh(PC(amf="ok", qsv="ok"), dotenv={"YTA_HWENC": "nvenc,qsv,amf"}, soak={"qsv": soak_rec(amf_here=True), "amf": True})
    check("...AMF opted in too: --gpu", lambda: ENC.hw() == "qsv" and RP._gpu_flag() == GPU and SH.hf_enc_args() == GPU)

    GS._adapters = lambda: [("Intel(R) Iris(R) Xe Graphics", "PCI\\VEN_8086&DEV_46A6"), ("AMD Radeon RX 7600", "PCI\\VEN_1002&DEV_7480")]
    venc = lambda pc, **kw: (fresh(pc, **kw), said(lambda: GS.video_encoding(None))[0])[1]
    check("gpu_setup check on an Intel PC, not opted in: the processor - and the soak test that turns the card on",
          lambda: (lambda v: v[0] is None and "use the processor (libx264)" in v[1] and "soak test" in v[1]
                   and "gpu_setup.py soak" in v[1].replace("\\", "/"))(venc(PC(qsv="ok"))))
    check("...YTA_HWENC=qsv without a soak pass: says so, with the command",
          lambda: (lambda v: v[0] is None and "no passed soak test" in v[1] and "soak qsv" in v[1])(venc(PC(qsv="ok"), YTA_HWENC="qsv")))
    check("...opted in: the clip cuts for sure, the final render only TRIES the card (HyperFrames' own 2-second test)",
          lambda: (lambda v: v[0] == "qsv" and "clip cuts use the Intel(R) Iris(R) Xe Graphics (Intel Quick Sync)" in v[1]
                   and "soak test" in v[1] and "2-second test" in v[1] and "the final render's encode use " not in v[1])
          (venc(PC(qsv="ok"), **opt("qsv"))))
    check("...AMD opted in next to an unsoaked Intel chip: the render's encode on the processor, and why",
          lambda: (lambda v: v[0] == "amf" and "the final render's encode uses the processor" in v[1] and "Intel chip" in v[1])
          (venc(PC(amf="ok", qsv="ok"), **opt("amf", qsv_here=True))))
    check("...Intel opted in next to an unsoaked AMD card: the render's encode on the processor, and why (review 2026-11-12)",
          lambda: (lambda v: v[0] == "qsv" and "the final render's encode uses the processor" in v[1] and "falls to the AMD card"
                   in v[1] and "soak amf" in v[1])(venc(PC(amf="ok", qsv="ok"), **opt("qsv", amf_here=True))))
    check("...NVIDIA: clip cuts and the final render's encode on NVENC, as before", lambda: venc(PC(nvenc="ok"))[1]
          == "clip cuts and the final render's encode use the graphics card (NVIDIA NVENC)")
    GS._adapters = real_adapters
    os.environ.setdefault("GEMINI_API_KEY", "selftest")             # (config exits without one; the key is never used here)

    def config_on(pc, **env):
        """config imported afresh in a new 'process' on that PC"""
        fresh(pc, **env)
        with contextlib.redirect_stdout(io.StringIO()):
            sys.modules.pop("config", None)
            import config
        return config
    check("config on an opted-in AMD PC: VIDEO_ENCODER h264_amf, its flags = AMF's exact tested args (no -b:v)",
          lambda: (lambda c: c.VIDEO_ENCODER == "h264_amf" and ["-c:v", c.VIDEO_ENCODER, *c.ENCODER_FLAGS[c.VIDEO_ENCODER]] == ENC.AMF)
          (config_on(PC(amf="ok"), **opt("amf"))))
    check("config on an opted-in Intel PC: h264_qsv with QSV's exact args; NVENC / libx264 flags as before",
          lambda: (lambda c: c.VIDEO_ENCODER == "h264_qsv" and ["-c:v", "h264_qsv", *c.ENCODER_FLAGS["h264_qsv"]] == ENC.QSV
                   and c.ENCODER_FLAGS["h264_nvenc"] == ["-pix_fmt", "yuv420p"]
                   and c.ENCODER_FLAGS["libx264"] == ["-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p"])
          (config_on(PC(qsv="ok"), **opt("qsv"))))
    check("config on an Intel PC NOT opted in: libx264", lambda: config_on(PC(qsv="ok")).VIDEO_ENCODER == "libx264")
    check("config on an NVIDIA PC: h264_nvenc as before; with YTA_NO_NVENC=1: libx264",
          lambda: config_on(PC(nvenc="ok")).VIDEO_ENCODER == "h264_nvenc"
          and config_on(PC(nvenc="ok"), YTA_NO_NVENC="1").VIDEO_ENCODER == "libx264")
    sys.modules.pop("config", None)

    # ------------------------------------------------------------------ 2. the soak test's verdict, app.status pc, the docs
    print("2. the soak test (tools/gpu_setup.py soak) with a fake ffmpeg")

    class SoakPC(PC):
        """the soak's ffmpeg / ffprobe: mode "ok", "short" (the render part decodes 1650 of its 1800 frames), "error" (the 2nd cut
        exits 1, its error naming the encoder), "hang" (a cut gives no answer), "badtest" (the card's own test fails); resets =
        what the driver-reset counter answers, call by call"""
        def __init__(self, mode="ok", resets=(0, 0, 0, 0)):
            super().__init__(qsv="never" if mode == "badtest" else "ok", amf="ok")
            self.mode, self.resets, self.jobcmds = mode, list(resets), []

        def run(self, cmd, **kw):
            cmd = [str(c) for c in cmd]
            exe = os.path.basename(cmd[0]).lower()
            if "ffprobe" in exe:
                rend = os.path.basename(cmd[-1]).startswith("render")
                n = (1650 if self.mode == "short" else 1800) if rend else 225
                return subprocess.CompletedProcess(cmd, 0, json.dumps({"streams": [{"nb_read_frames": str(n)}]}).encode(), b"")
            if "testsrc2=size=1920x1080:rate=30" in cmd:            # the source clip (libx264, the processor)
                return subprocess.CompletedProcess(cmd, 0, b"", b"")
            if "lavfi" in cmd:                                     # the card's own test
                return super().run(cmd, **kw)
            self.jobcmds.append(cmd)
            if not hasattr(self, "mid"):                           # the kept record WHILE the soak runs (before any verdict)
                self.mid = json.loads(json.dumps(ENC._soaks()))
            if self.mode == "died":                                # the PC blue-screens in round 1: the process is gone
                raise _Died()
            if self.mode == "error" and cmd[-1].endswith("cut1.mp4"):
                return subprocess.CompletedProcess(cmd, 1, b"", b"[h264_qsv @ 000001] Error submitting video frame to the encoder\n")
            if self.mode == "hang" and cmd[-1].endswith("cut2.mp4"):
                raise subprocess.TimeoutExpired(cmd, kw.get("timeout"))
            return subprocess.CompletedProcess(cmd, 0, b"", b"")

    class _Died(BaseException):
        """the soak's process killed mid-round (a blue screen / hard reset): its verdict at the end is never written"""

    def soak(mode="ok", resets=(0, 0), name="qsv", crashes=(0, 0), force=None, before=None, **fr):
        """GS.soak(name, 0 min = one round) on a fake PC -> (passed, the verdict line, this test's .env, the kept record, the PC).
        crashes = what the read-only 7-day check answers (blue screens, driver resets); before = a soak file to start from;
        fr = fresh()'s switches (YTA_NO_NVENC ...)"""
        pc = fresh(SoakPC(mode), soak=before, **fr)
        seq = list(resets)
        GS._driver_resets = lambda since: seq.pop(0) if len(seq) > 1 else seq[0]
        GS._crash_signs = lambda since: tuple(crashes)
        try:
            kw = {} if force is None else {"force": force}
            passed, line = GS.soak(name, 0, say=lambda *a: None, **kw)
        except _Died:
            passed, line = None, "(died)"
        finally:
            GS._driver_resets, GS._crash_signs = real_resets, real_signs
        return passed, line, open(NP.ENV_FILE, encoding="utf-8").read(), ENC.soak_record(name), pc
    real_resets = getattr(GS, "_driver_resets", None)
    real_signs = getattr(GS, "_crash_signs", None)
    r = {}
    check("PASS: one round = 3 cuts at once + 1 render part, every file decodes in full, no error, no driver reset -> 'SOAK PASSED', "
          "YTA_HWENC=nvenc,qsv written to .env, the pass kept for THIS driver",
          lambda: (r.setdefault("ok", soak()), r["ok"][0] is True and r["ok"][1].startswith("SOAK PASSED - Intel Quick Sync: 1 round ")
                   and r["ok"][2] == "YTA_HWENC=nvenc,qsv\n" and r["ok"][3]["ok"] is True
                   and r["ok"][3]["drv"] == ENC.driver_id() and (r["ok"][3]["rounds"], r["ok"][3]["cuts"], r["ok"][3]["renders"])
                   == (1, 3, 1))[1])
    check("...the 4 jobs ran on Quick Sync: 3 cuts with fetch's exact args + 1 render part with HyperFrames' --gpu args",
          lambda: len(r["ok"][4].jobcmds) == 4 and sum("-stream_loop" in c for c in r["ok"][4].jobcmds) == 1
          and all(ENC.held(c)[0] == "qsv" for c in r["ok"][4].jobcmds if "-stream_loop" not in c)
          and any(c[c.index("-c:v"):c.index("-c:v") + len(GS.SOAK_RENDER_ARGS["qsv"])] == GS.SOAK_RENDER_ARGS["qsv"]
                  for c in r["ok"][4].jobcmds))
    check("...and the opt-in is honoured from then on: order() = nvenc, qsv", lambda: (os.environ.pop("YTA_HWENC", None),
                                                                                         ENC.order())[1] == ["nvenc", "qsv"])
    for mode, resets, want in (("short", (0, 0), "decodes only 1650 of its 1800 frames"),
                               ("error", (0, 0), "a cut failed - ffmpeg error (exit 1): [h264_qsv @ 000001] Error submitting"),
                               ("hang", (0, 0), "a cut failed - no answer within 195 s (stuck)"),
                               ("ok", (0, 1), "the graphics driver reset 1 time(s) during the test (Windows event 4101"),
                               ("badtest", (0, 0), "the card's own test fails before the soak")):
        check(f"FAIL ({mode}{', a driver reset' if resets[1] else ''}): 'SOAK FAILED - ... {want[:60]}', NOTHING turned on (no .env "
              "line), the fail kept (a later YTA_HWENC=qsv is not used)",
              lambda mode=mode, resets=resets, want=want: (lambda s: s[0] is False and s[1].startswith("SOAK FAILED - Intel Quick "
                                                                                                      "Sync") and want in s[1]
                                                           and s[2] == "" and s[3]["ok"] is False and want in s[3]["why"]
                                                           and not ENC.soaked("qsv"))(soak(mode, resets)))
    check("an AMD soak notes whether this PC has Quick Sync too (the renderer would pick it before AMF)",
          lambda: (lambda s: s[0] is True and s[3].get("qsv_here") is True and s[2] == "YTA_HWENC=nvenc,amf\n")(soak(name="amf")))
    check("soak nvenc / a Mac: refused in plain words, nothing kept", lambda: GS.soak("nvenc", 0)[0] is False
          and "NVENC needs no soak test" in GS.soak("nvenc", 0)[1])
    # (overheat Ship A review, 2026-11-12) the review's findings on the soak itself
    check("a Quick Sync soak notes whether this PC has an AMD card too (the renderer falls to AMF when Quick Sync misses its 2 s)",
          lambda: (lambda s: s[0] is True and s[3].get("amf_here") is True)(soak()))
    check("the PC dies IN the soak (a blue screen in round 1): a FAIL 'it did not finish' was kept BEFORE the first round - it survives "
          "the reboot, voids the earlier pass (order() skips Quick Sync though .env names it) and enc says why",
          lambda: (lambda s: s[0] is None and s[3]["ok"] is False and "did not finish" in s[3]["why"] and "app.status pc" in s[3]["why"]
                   and s[4].mid.get("qsv", {}).get("ok") is False and not ENC.soaked("qsv")
                   and (lambda o: o[0] == ["nvenc"] and "its soak test failed (it did not finish" in o[1])
                   (said(lambda: (ENC._UNSOAKED.clear(), ENC.order())[1])))
          (soak("died", before={"qsv": True}, dotenv={"YTA_HWENC": "nvenc,qsv"})))
    check("...a soak that finishes replaces that record with its verdict (a pass: soaked again)",
          lambda: (lambda s: s[0] is True and s[4].mid["qsv"]["ok"] is False and s[3]["ok"] is True and ENC.soaked("qsv"))(soak()))
    check("a PC with a blue screen / driver reset in the last 7 days: 'SOAK NOT RUN' - nothing tested, kept or turned on, the PC "
          "check first and --force named", lambda: all((lambda s: s[0] is False and s[1].startswith("SOAK NOT RUN - Intel Quick Sync")
                                                        and want in s[1] and "app.status pc" in s[1] and "--force" in s[1]
                                                        and s[2] == "" and s[3] == {} and s[4].calls == [])(soak(crashes=c))
                                                       for c, want in (((2, 0), "2 blue screen(s)"),
                                                                       ((0, 1), "1 graphics driver reset(s)"))))
    check("...--force runs it anyway (after the PC check found the cause): SOAK PASSED",
          lambda: (lambda s: s[0] is True and s[1].startswith("SOAK PASSED"))(soak(crashes=(2, 0), force=True)))
    check("a pass with YTA_NO_NVENC set (it keeps every card encoder off): the verdict names it - never 'from the next step'",
          lambda: all((lambda s: s[0] is True and "BUT YTA_NO_NVENC is set (" + where + ")" in s[1] and "from the next step" not in s[1]
                       and s[2].startswith("YTA_NO_NVENC=1\n" if where == ".env" else "YTA_HWENC="))(soak(**fr))
                      for where, fr in ((".env", {"dotenv": {"YTA_NO_NVENC": "1"}}), ("environment", {"YTA_NO_NVENC": "1"}))))

    def fetch_cut_args():
        """the command fetch's own local cut builds on Quick Sync (recorded, not run)"""
        budget(PC(qsv="ok"), ENC.QSV, F.cut_budget(7.5, 30, 1080), **opt("qsv"))
        return budget.last
    check("the soak's cut = fetch's local cut, argument for argument (only the ffmpeg path resolved)",
          lambda: GS.soak_cut_cmd(ENC, "qsv", "in.mp4", "out.mp4", 2.0, 7.5)[1:] == fetch_cut_args()[1:])
    cli = open(os.path.join(ROOT, "node_modules", "hyperframes", "dist", "cli.js"), encoding="utf-8", errors="replace").read() \
        if os.path.exists(os.path.join(ROOT, "node_modules", "hyperframes", "dist", "cli.js")) else ""
    check("the soak's render part = HyperFrames' --gpu encode at 'standard' (preset medium, quality 18): -global_quality / "
          "-b_strategy 0 on Quick Sync, -rc cqp -qp_i -qp_p on AMF, -bf 0 (its cli.js)",
          lambda: not cli or ('standard: { preset: "medium", quality: 18' in cli and '"-global_quality"' in cli
                              and 'args.push("-b_strategy", "0")' in cli and '"-rc", "cqp", "-qp_i", String(quality)' in cli
                              and GS.SOAK_RENDER_ARGS["qsv"][-4:] == ["-bf", "0", "-b_strategy", "0"]
                              and GS.SOAK_RENDER_ARGS["amf"][2:8] == ["-rc", "cqp", "-qp_i", "18", "-qp_p", "18"]))

    print(" python -m app.status pc (S7): the reading of the crash codes, the studio's own records")
    from app import status as AS
    PROJ0 = AS.PROJ
    AS.PROJ = os.path.join(TMP, "projects")
    now = time.time()
    os.makedirs(os.path.join(AS.PROJ, "zz_encst_pc"), exist_ok=True)
    with open(os.path.join(AS.PROJ, "zz_encst_pc", "fetch_run.json"), "w") as fh:
        json.dump({"pid": 999999, "started": now - 3600, "beat": now - 1800, "doing": "shot 12 of 40"}, fh)
    # the real ordering (overheat Ship A review, 2026-11-12 - this PC's own crash of 11-07: down after 21:21, its blue-screen and
    # Kernel-Power 41 records stamped 21:35): Windows writes those records at the NEXT start-up, 15 min after the run's last beat
    # here; event 6008 of that start-up keeps the PC's last sign of life (10 s after the beat)
    fmt = lambda x: time.strftime("%Y-%m-%d %H:%M", time.localtime(x))
    t_crash, t_alive = fmt(now - 900), fmt(now - 1790)
    alive_hm = t_alive[11:] if t_alive[:10] == t_crash[:10] else t_alive
    WIN = {"gpus": [{"name": "AMD Radeon RX 7600", "drv": "32.0.12011.1036", "date": "2026-10-01"}], "cpu": "AMD Ryzen 5 7600",
           "ram_gb": 32, "maker": "Micro-Star", "model": "MS-7D75", "laptop": False,
           "bsod": [{"t": t_crash, "code": "0x00000119 (0x0000000000000002, 0xffffffffc000000d, 0xffff, 0x0)"}],
           "alive": [{"t": t_crash, "alive": t_alive}, {"t": "2026-11-10 09:00", "alive": "2026-11-10 08:40"}],
           "kp41": [{"t": t_crash, "code": "281"}, {"t": "2026-11-10 09:00", "code": "0"}], "tdr_n": 2,
           "tdr": [{"t": "2026-11-11 21:00", "src": "Display"}], "lke_n": 1,
           "lke": [{"t": "2026-11-11 21:00", "data": ["0", "5", "LiveKernelEvent", "Not available", "0", "141", "ffffc0"]}],
           "whea": 0, "lowmem": 0, "updates": [{"id": "KB5132688", "date": "2026-11-11"}]}
    pcl = {}

    def pc_text(d, **fr):
        fresh(None, **fr)
        pcl["t"] = "\n".join(AS.pc_lines(dict(d)))
        return pcl["t"]
    check("a Radeon PC with a 0x119 blue screen: its card + driver, the code by name, the Kernel-Power 41 restarts, the driver resets, "
          "the LiveKernelEvent", lambda: all(x in pc_text(WIN, dotenv={"YTA_GATE_DEVICE": "cpu"}) for x in (
              "GRAPHICS: AMD Radeon RX 7600 (driver 32.0.12011.1036", "BLUE SCREENS (last 7 days): 1 - " + t_crash +
              " 0x119 VIDEO_SCHEDULER_INTERNAL_ERROR", "UNCLEAN RESTARTS (Kernel-Power 41): 2", "no bugcheck (power / heat shutoff",
              "GRAPHICS DRIVER RESETS (event 4101): 2", "LiveKernelEvents: 1 - 2026-11-11 21:00 141")))
    check("...READING: the graphics driver (keep AMD / Intel encoding off, a clean driver install), a power / heat shutoff, the "
          "driver resets", lambda: "READING: 0x119 VIDEO_SCHEDULER_INTERNAL_ERROR points to the graphics driver" in pcl["t"]
          and "clean install" in pcl["t"] and "READING: a restart with no bugcheck" in pcl["t"]
          and "READING: the graphics driver stopped responding and recovered" in pcl["t"])
    check("...the studio's own records: the encoder tests this boot, AMD / Intel encoding off (the default), the switches set "
          "(.env), the last footage run CUT OFF (no end, its process gone) and that it was running at the blue screen",
          lambda: all(x in pcl["t"] for x in ("STUDIO ENCODER TESTS (this boot):", "AMD / INTEL VIDEO ENCODING: off (the default "
                                                                                    "since 2026-11-12)",
                                              "SWITCHES SET: YTA_GATE_DEVICE=cpu (.env)",
                                              "LAST FOOTAGE RUN: projects/zz_encst_pc/fetch_run.json", "CUT OFF - no end written",
                                              f"AT THE BLUE SCREEN OF {t_crash} (the PC's last sign of life: {alive_hm}): the "
                                              "footage step of zz_encst_pc was running")))
    beat_hm = fmt(now - 1800)[11:] if fmt(now - 1800)[:10] == t_crash[:10] else fmt(now - 1800)
    check("...the blue-screen record is written at the NEXT start-up, 15 min after the run's last beat: matched on event 6008's last "
          "sign of life, never on the record's own stamp (that said 'no footage step was running' - review 2026-11-12)",
          lambda: "no footage step" not in pc_text(WIN).split(f"AT THE BLUE SCREEN OF {t_crash}")[1].split(chr(10))[0]
          and "was running" in pcl["t"].split(f"AT THE BLUE SCREEN OF {t_crash}")[1].split(chr(10))[0])
    check("...no 6008 for it (only the record's stamp): the run cut off before the record is still named - 'most likely the crash "
          "cut it off'", lambda: f"AT THE BLUE SCREEN OF {t_crash}: the footage step of zz_encst_pc stopped at {beat_hm} with no end "
          "written, before Windows logged this restart (it logs a crash at the next start-up) - most likely the crash cut it off"
          in pc_text(dict(WIN, alive=[])))
    with open(os.path.join(AS.PROJ, "zz_encst_pc", "fetch_run.json"), "w") as fh:
        json.dump({"pid": 999999, "started": now - 3600, "beat": now - 2400, "ended": now - 2400, "how": "done",
                   "doing": "done"}, fh)
    check("...a run that ENDED before the crash: 'no footage step of the studio was running' (with or without the 6008)",
          lambda: f"AT THE BLUE SCREEN OF {t_crash} (the PC's last sign of life: {alive_hm}): no footage step of the studio was "
          "running" in pc_text(WIN) and f"AT THE BLUE SCREEN OF {t_crash}: no footage step of the studio was running"
          in pc_text(dict(WIN, alive=[])))
    with open(os.path.join(AS.PROJ, "zz_encst_pc", "fetch_run.json"), "w") as fh:
        json.dump({"pid": 999999, "started": now - 3600, "beat": now - 1800, "doing": "shot 12 of 40"}, fh)
    check("...opted in + soaked: AMD / INTEL VIDEO ENCODING: ON, and the soak test's line",
          lambda: "AMD / INTEL VIDEO ENCODING: ON - AMD AMF" in pc_text(WIN, **opt("amf")) and "SOAK TEST AMD AMF: passed" in pcl["t"])
    # (review 2026-11-12: the line was built from YTA_HWENC + soaked() and said ON while order() - what the cuts use - was [])
    check("...soaked and named, but YTA_NO_NVENC set / 'cpu' before it: OFF, and why (as the cuts really run: order())",
          lambda: all((lambda t: "AMD / INTEL VIDEO ENCODING: ON" not in t and "AMD / INTEL VIDEO ENCODING: off (the default since "
                       "2026-11-12) - YTA_HWENC names Intel Quick Sync but it is not used: " + why in t)(pc_text(WIN, **fr))
                      for fr, why in (({"dotenv": {"YTA_HWENC": "nvenc,qsv", "YTA_NO_NVENC": "1"}, "soak": {"qsv": True}},
                                       "YTA_NO_NVENC is set"),
                                      ({"dotenv": {"YTA_HWENC": "cpu,qsv"}, "soak": {"qsv": True}}, "'cpu' comes before it"),
                                      ({"dotenv": {"YTA_HWENC": "nvenc,qsv"}}, "without a passed soak test"))))
    for codes, want in ((["0x00000124 (0x0)"], "points to the processor, its power or its heat"),
                        (["0x00000050 (0x1)"], "points to the memory (RAM)"), (["0x000000ef (0x1)"], "points to the disk"),
                        (["0x0000010d (0x4)"], "Reliability Monitor")):
        check(f"a {codes[0][:10]} blue screen: '{want}'", lambda codes=codes, want=want: want in pc_text(
            dict(WIN, bsod=[{"t": "2026-11-10 10:00", "code": c} for c in codes], kp41=[], tdr_n=0, tdr=[], lke=[], lke_n=0)))
    check("WHEA reports + low-memory warnings: their own READING lines", lambda: "READING: 3 hardware error report(s) (WHEA)" in
          pc_text(dict(WIN, whea=3, lowmem=2)) and "READING: Windows ran out of memory 2 time(s)" in pcl["t"])
    check("no crash at all: 'not a fault' - the cooler steps (one video at a time, subject films off, --jobs 1, YTA_RENDER_WORKERS=3 "
          "in .env)", lambda: "READING: no blue screen, no unclean restart, no driver reset" in pc_text(
              dict(WIN, bsod=[], kp41=[], tdr_n=0, tdr=[], lke=[], lke_n=0)) and "YTA_RENDER_WORKERS=3 in .env" in pcl["t"])
    check("a Mac: its chip + RAM, no event log, its panic reports, never the card encoders",
          lambda: all(x in pc_text({"mac": True, "cpu": "Apple M4", "ram_gb": 16, "panics": []}) for x in (
              "MAC: Apple M4, 16 GB RAM", "PANIC REPORTS (last 7 days): 0", "never uses the graphics-card video encoders",
              "Low Power Mode")))
    check("the PowerShell it runs only READS (Get-CimInstance / Get-WinEvent / Get-HotFix - no Set- / Remove- / New- / Clear- / "
          "wevtutil cl / Out-File)", lambda: all(x in AS._PC_PS for x in ("Get-WinEvent", "Get-CimInstance", "Get-HotFix"))
          and not any(x in AS._PC_PS for x in ("Set-", "Remove-", "New-", "Clear-", "wevtutil", "Out-File", "Stop-", "Restart-")))
    if os.name == "nt":
        t0 = time.time()
        real = AS._pc_windows() if hasattr(AS, "_pc_windows") else {"error": "no _pc_windows"}
        check(f"REAL, this PC (read-only, {time.time() - t0:.1f} s): its graphics cards, CPU and RAM read, the event log answered",
              lambda: not real.get("error") and real.get("gpus") and real.get("cpu") and real.get("ram_gb")
              and isinstance(real.get("bsod"), list) and isinstance(real.get("updates"), list))
        check(f"...event 6008's last sign of life read from its binary SYSTEMTIME, before its own start-up stamp "
              f"({len(real.get('alive') or [])} unexpected shutdown(s) in 7 days here)",
              lambda: "Id=6008" in AS._PC_PS and isinstance(real.get("alive"), list)
              and all(a["alive"] <= a["t"] and len(a["alive"]) == 16 for a in real["alive"]))
        fresh(None)
        check("...app.status pc's lines on it: GRAPHICS, BLUE SCREENS, the studio's records and at least one READING line",
              lambda: (lambda t: all(x in t for x in ("GRAPHICS: ", "BLUE SCREENS (last 7 days): ", "SWITCHES SET: none",
                                                      "READING: ")))("\n".join(AS.pc_lines(real))))
    AS.PROJ = PROJ0

    print(" What's new, CLAUDE.md, the gpu skill")
    wn = json.loads(SRC("library/whatsnew.json"))
    ids = [e["id"] for e in wn]
    i = ids.index("2026-11-12-hw-encode-safe") if "2026-11-12-hw-encode-safe" in ids else -1
    e = wn[i] if i >= 0 else {}
    feats = [j for j, x in enumerate(wn[:max(i, 0)]) if not str(x.get("title", "")).startswith(("Fix:", "Fixes:"))]
    tx = json.dumps(e)
    check("What's new: a plain-words Fix entry below the feature entries, among the fixes (Papa Tahibou TALL's order rule), no duplicate id",
          lambda: e["title"].startswith("Fix:") and feats and all(str(x["title"]).startswith(("Fix:", "Fixes:"))
                                                                  for x in wn[max(feats) + 1:i]) and len(set(ids)) == len(ids)
          and e["items"] and e["try"])
    check("...it says: AMD and Intel no longer encode by default, NVIDIA unchanged, the exact soak commands to turn it back on, a "
          "card failing in a render is switched off, the switches work from .env, 'run the PC check'",
          lambda: all(x in tx for x in ("AMD", "Intel", "NVIDIA graphics cards are unchanged", "soak amf", "soak qsv",
                                        "switched off", ".env", "PC check", "blue screen")))
    cl, sk = SRC("CLAUDE.md"), SRC(".claude/skills/gpu/SKILL.md")
    check("CLAUDE.md core line: 'PC hot / loud / blue screen' -> python -m app.status pc (then the gpu skill)",
          lambda: "**PC hot / loud / blue screen**" in cl and "`python -m app.status pc`" in cl)
    check("the gpu skill: AMD / Intel off by default + the soak test (never on a PC that blue-screened), app.status pc, the switches "
          "from .env", lambda: all(x in sk for x in ("OFF by default since 2026-11-12", "gpu_setup.py soak amf", "app.status pc",
                                                     "NEVER on a PC that blue-screened", "work from .env since 2026-11-12")))
    check("review 2026-11-12: What's new promises only what holds (an NVIDIA failure = the processor for the CLIP CUTS; a busy "
          "NVIDIA card keeps working; the soak not after a blue screen); the gpu skill: SOAK NOT RUN / --force, the 'did not "
          "finish' fail, Quick Sync next to an AMD card, HyperFrames' own pick on NVIDIA PCs",
          lambda: "your processor takes over the clip cuts, never the Intel chip" in tx and "tested once more and keeps working" in tx
          and "run the PC check first (the test will not start after a recent blue screen)" in tx
          and all(x in sk for x in ("`SOAK NOT RUN` exit 2", "--force", "it did not finish", "Quick Sync next to an AMD card",
                                    "the studio tests NVENC fresh before each `--gpu` render", "tested once more like a failed cut")))

    check("the probe cache, .env and .hwenc_soak.json stayed in this test's folder (the PC's own untouched)",
          lambda: ENC._CACHE == CACHE and os.path.dirname(CACHE) == TMP and NP.ENV_FILE.startswith(TMP)
          and all(_stat(p) == REAL_BEFORE[p] for p in (REAL_CACHE, REAL_ENV, REAL_SOAK)))

    # ------------------------------------------------------------------ 3. real AMD / Intel encodes on this PC
    print("3. REAL: this PC's own ffmpeg - YTA_HWENC=amf,qsv, both soaked (what an opted-in PC without NVIDIA tries)")
    ENC.subprocess = real_subprocess
    if os.environ.get("ENC_HW_SELFTEST_NO_REAL"):
        print("  SKIPPED (ENC_HW_SELFTEST_NO_REAL=1)")
    else:
        fresh(None, dotenv={"YTA_HWENC": "amf,qsv"}, soak={"amf": True, "qsv": True})
        h = None
        try:
            h = ENC.hw()
        except Exception as e:                                     # noqa: BLE001
            ok(False, f"YTA_HWENC=amf,qsv: hw() ({type(e).__name__}: {e})")
        if hasattr(ENC, "hw") and h not in ("amf", "qsv"):
            print(f"  SKIPPED: this PC has neither AMD AMF nor Intel Quick Sync, or this enc.py never tried them (their tests: "
                  f"{cache().get('amf', {}).get('why')}, {cache().get('qsv', {}).get('why')})")
        elif h in ("amf", "qsv"):
            name, codec = ENC.NAMES[h], CODECS[h]
            ok(cache().get(h, {}).get("ok") is True, f"YTA_HWENC=amf,qsv: {name}'s real test passed (cached in this test's folder)")

            def ff(*a):
                return subprocess.run(["ffmpeg", "-y", "-hide_banner", "-v", "error", *a], capture_output=True, text=True)

            def info(p):
                o = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                                    "stream=codec_name,pix_fmt,nb_read_frames:stream_tags=encoder:format=duration",
                                    "-of", "json", p], capture_output=True, text=True).stdout
                d = json.loads(o or "{}")
                s = (d.get("streams") or [{}])[0]
                return {"codec": s.get("codec_name"), "pix": s.get("pix_fmt"), "frames": int(s.get("nb_read_frames") or 0),
                        "enc": (s.get("tags") or {}).get("encoder", ""),
                        "dur": float((d.get("format") or {}).get("duration") or 0)}
            clip = os.path.join(TMP, "src.mp4")
            r = ff("-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=30", "-t", "8", "-pix_fmt", "yuv420p", "-c:v", "libx264",
                   "-preset", "ultrafast", clip)
            ok(r.returncode == 0, "a 1080p30 test clip (libx264)")
            cut = os.path.join(TMP, "cut.mp4")
            t0 = time.time()
            check(f"fetch's own local cut (4 s from 1.5 s) runs on {name}", lambda: F._local_cut(clip, cut, 1.5, 4.0, 30, 1080) is None
                  and os.path.exists(cut))
            dt = time.time() - t0
            i = info(cut) if os.path.exists(cut) else {}
            ok(i.get("codec") == "h264" and i.get("pix") == "yuv420p" and codec in i.get("enc", "") and i.get("frames") == 120
               and abs(i.get("dur", 0) - 4.0) < 0.05, f"...it decodes: h264 yuv420p by {codec}, {i.get('frames')} frames, "
                                                      f"{i.get('dur', 0):.3f} s (want 120 / 4.0; the cut took {dt:.1f} s)")
            check(f"fetch's trim (no -pix_fmt after the args: the encoder's own) to 2 s: 60 frames, {codec}",
                  lambda: F.trim(cut, 0.5, 2.0) is None and (lambda j: j["frames"] == 60 and codec in j["enc"]
                                                             and abs(j["dur"] - 2.0) < 0.05)(info(cut)))
            segs, errs = [], []
            for k in range(2):                                     # capture.js's segment encode: full-range frames -> TV range
                seg = os.path.join(TMP, f"seg{k}.mp4")
                r = ff("-f", "lavfi", "-i", f"testsrc2=size=1280x720:rate=30,hue=h={k * 90},format=yuvj420p", "-frames:v", "45",
                       "-vf", "scale=out_range=tv,format=yuv420p", *table.get(h, ["-c:v", "missing"]), "-pix_fmt", "yuv420p",
                       "-color_range", "tv", "-r", "30", seg)
                segs.append(seg if r.returncode == 0 else None)
                errs.append(r.stderr.strip()[-160:])
            ok(all(segs) and all(codec in info(s)["enc"] for s in segs),
               f"capture.js's {name} args encode a segment (its exact ffmpeg line, on {codec})" + ("" if all(segs) else f": {errs}"))
            lst = os.path.join(TMP, "segments.txt")
            with open(lst, "w") as fh:
                fh.write("".join(f"file '{os.path.basename(s)}'\n" for s in segs if s))
            joined = os.path.join(TMP, "joined.mp4")
            r = ff("-f", "concat", "-safe", "0", "-i", lst, "-c:v", "copy", "-movflags", "+faststart", joined)
            j = info(joined) if r.returncode == 0 else {}
            ok(all(segs) and j.get("frames") == 90 and abs(j.get("dur", 0) - 3.0) < 0.05,
               f"...2 segments of 45 frames joined without re-encoding (threed's join) -> {j.get('frames')} frames, "
               f"{j.get('dur', 0):.3f} s")
            if h != "amf":                                         # AMF answered "not here" on its way to Quick Sync
                err = []
                got = ENC._probe(ENC._TESTS["amf"], tries=1, err=err)
                ok(not got[0] and got[1] == cache().get("amf", {}).get("why") and got[1] in ("never", "nodev"),
                   f"this PC's own AMF answer: '{got[1]}', as cached ({(err[0] if err else '').strip().splitlines()[0][:70]}...)")
            fresh(None)
            t0, rs = time.time(), {}
            check(f"ONE REAL soak round on {name} (3 cuts at once + a 60 s 1080p render part, every file decoded in full, the driver "
                  "reset counter read-only): SOAK PASSED, the opt-in written to this test's .env",
                  lambda: (rs.setdefault("r", GS.soak(h, 0, say=lambda *a: None, force=True)), rs["r"][0] is True
                           and open(NP.ENV_FILE, encoding="utf-8").read() == f"YTA_HWENC=nvenc,{h}\n" and ENC.soaked(h))[1])
            print(f"       ({time.time() - t0:.1f} s: {(rs.get('r') or ('', ''))[1][:150]})")
            check("the driver-reset counter answers on Windows (read-only wevtutil): a number",
                  lambda: os.name != "nt" or isinstance(GS._driver_resets(time.time() - 86400), int))
finally:
    ENC.subprocess = real_subprocess
    GS._adapters = real_adapters
    for k, v in saved_env.items():
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v
    shutil.rmtree(TMP, ignore_errors=True)

print()
if N["bad"]:
    print(f"FAILED: {N['bad']} of {N['ok'] + N['bad']} checks")
    sys.exit(1)
print(f"ALL OK ({N['ok']} checks)")
