"""Readers of a child program's output never die on a byte they cannot decode (2026-11-15, seen in report mwf3kh6m: a reader
thread died with "UnicodeDecodeError: 'utf-8' codec can't decode byte 0xe9" - a child's French text in cp1252 read as strict UTF-8).

  .venv\\Scripts\\python.exe tools\\child_output_selftest.py      -> "ALL OK (N checks)" or the failed checks

On Windows, subprocess.run(..., capture_output=True, text=True) reads stdout and stderr in two reader threads: a byte the text
codec cannot decode kills that thread ("Exception in thread ... (_readerthread)"), and what it read is lost (None).
1. The files: in the modules of the fetch (fetch, linkdl, ytrange, gate, clean_cuts, enc, photodl), rushes, review redo (review,
   assembly, detach) and render (render_parts, ffmix, renderdoctor, procprio, build, hf_build, final_qc, app/jobs) paths, every
   subprocess call that reads a child's output as text (text=True / encoding= / universal_newlines) also says errors=: a byte it
   cannot decode becomes U+FFFD and the reader goes on.
2. The real readers, run in a child Python whose child programs (ffprobe, ffmpeg, powershell, nvidia-smi) are swapped for a small
   Python program that answers like them, with a line it cannot decode on stderr (and on stdout where the answer holds a path:
   the node command lines of _hf_running): in UTF-8 mode (-X utf8: strict UTF-8 pipes, as on the member's PC) a French line in
   cp1252 ("é" = 0xe9); in this PC's own code page (cp1252 here) UTF-8 Russian / Arabic bytes it cannot map (0x81). Each reader
   returns what the program said, and no reader thread dies. (The review redo's reader sits inside a larger function: part 1.)
No network, no real ffmpeg, nothing written outside a temp folder."""
import ast, json, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATHS = {"fetch": ["studio/fetch.py", "studio/linkdl.py", "studio/ytrange.py", "studio/gate.py", "studio/clean_cuts.py", "studio/enc.py",
                   "studio/photodl.py"],
         "rushes": ["studio/rushes.py"],
         "review redo": ["studio/review.py", "studio/assembly.py", "studio/detach.py"],
         "render": ["studio/render_parts.py", "studio/ffmix.py", "studio/renderdoctor.py", "studio/procprio.py", "studio/build.py",
                    "studio/hf_build.py", "studio/final_qc.py", "app/jobs.py"]}
N, FAILED = [0], []


def ok(cond, what):
    N[0] += 1
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)
    if not cond:
        FAILED.append(what)


def _kw(call, name):
    return next((k.value for k in call.keywords if k.arg == name), None)


def _true(v):
    return isinstance(v, ast.Constant) and v.value is True


def strict_readers(rel):
    """[(line, call)] of the subprocess calls in `rel` that read a child's output as text without errors="""
    src = open(os.path.join(ROOT, rel), encoding="utf-8").read()
    out = []
    for node in ast.walk(ast.parse(src)):
        if not isinstance(node, ast.Call):
            continue
        fn = ast.unparse(node.func)
        if fn.split(".")[-1] not in ("run", "Popen", "check_output", "call", "check_call"):
            continue
        text = _true(_kw(node, "text")) or _kw(node, "encoding") is not None or _true(_kw(node, "universal_newlines"))
        piped = fn.endswith("check_output") or _true(_kw(node, "capture_output")) or any(
            v is not None and "PIPE" in ast.unparse(v) for v in (_kw(node, "stdout"), _kw(node, "stderr")))
        if text and piped and _kw(node, "errors") is None:
            out.append((node.lineno, " ".join((ast.get_source_segment(src, node) or "").split())[:110]))
    return out


print("1. every text reader of a child's output in the fetch / rushes / review redo / render modules says errors=")
for path, mods in PATHS.items():
    bad = [f"{m}:{ln} {seg}" for m in mods for ln, seg in strict_readers(m)]
    ok(not bad, f"{path}: {len(mods)} modules" + ("" if not bad else f" - {len(bad)} strict reader(s):\n         " + "\n         ".join(bad)))

DRIVER = r'''
import contextlib, io, json, os, subprocess, sys, threading
ROOT, MODE, CLIP = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, ROOT)
os.chdir(ROOT)
if MODE == "fr":                                   # a French child writing its pipe in cp1252, read as strict UTF-8
    NOISE = "Avertissement : la vidéo a été coupée à 12,5 s\n".encode("cp1252")
    WHO = "Hélène".encode("cp1252")
else:                                              # UTF-8 Russian / Arabic, read in a code page that cannot map 0x81
    NOISE = "Предупреждение: файл с ошибкой - ملف فيديو\n".encode("utf-8")
    WHO = "Василий".encode("utf-8")
J = {"streams": [{"codec_type": "video", "codec_name": "h264", "pix_fmt": "yuv420p", "width": 1920, "height": 1080, "nb_frames": "300",
                  "r_frame_rate": "30/1", "time_base": "1/15360", "start_time": "0.000000"},
                 {"codec_type": "audio", "codec_name": "aac", "sample_rate": "48000", "channels": 2, "start_time": "0.000000"}],
     "format": {"duration": "12.500000"}}
CODE = ("import sys; sys.stdout.buffer.write(bytes.fromhex(sys.argv[1])); sys.stdout.flush(); "
        "sys.stderr.buffer.write(bytes.fromhex(sys.argv[2])); sys.stderr.flush()")


def answer(prog, a):
    s = " ".join(a)
    if prog == "ffprobe":
        out = (json.dumps(J) if "json" in a else
               "codec_name=h264\npix_fmt=yuv420p\nwidth=1920\nheight=1080\nr_frame_rate=30/1\nduration=12.500000\n" if "default=nw=1" in s else
               "1080,1920\n" if "stream_side_data=rotation" in s else "2\n" if "stream=channels" in s else
               "h264,yuv420p,\n" if "stream=codec_name,pix_fmt" in s else "bt709\n" if "color_transfer" in s else
               "300\n" if "nb_read_packets" in s else "12.500000\n")
        return out.encode(), NOISE
    if prog == "ffmpeg":
        return (b"ffmpeg version 7.1-full_build Copyright (c) 2000-2024 the FFmpeg developers\n" if "-version" in a else b""), NOISE
    if prog == "powershell":                       # node's command lines hold the member's own folder (their name)
        return ((b"node C:\\Users\\" + WHO + b"\\node_modules\\hyperframes\\dist\\cli.js render -o part.mp4\r\n") if "node.exe" in s
                else b"17179869184\r\n"), NOISE
    return b"1024, 4096\n", NOISE                  # nvidia-smi


FAKE, CALLS, DIED = ("ffprobe", "ffmpeg", "powershell", "nvidia-smi"), [], []
_Popen = subprocess.Popen


class FakeChild(_Popen):
    def __init__(self, args, *a, **kw):
        prog = os.path.basename(str(args[0]) if isinstance(args, (list, tuple)) else str(args).split(" ")[0]).lower()
        prog = prog[:-4] if prog.endswith(".exe") else prog
        if prog in FAKE:
            out, err = answer(prog, [str(x) for x in args])
            CALLS.append(prog)
            args = [sys.executable, "-c", CODE, out.hex(), err.hex()]
        super().__init__(args, *a, **kw)


subprocess.Popen = FakeChild
_hook = threading.excepthook                       # a reader thread that dies: noted for its reader, and printed as Python does
threading.excepthook = lambda h: (DIED.append(f"{h.exc_type.__name__}: {str(h.exc_value)[:90]}"), _hook(h))
from studio import fetch, linkdl, gate, rushes, render_parts, ffmix, renderdoctor, hf_build, final_qc   # noqa: E402
from app import jobs                                                                                 # noqa: E402
TESTS = [("fetch: fetch._probe", lambda: fetch._probe(CLIP), (1920, 1080, 12.5)),
         ("fetch: linkdl._probe", lambda: {k: linkdl._probe(CLIP).get(k) for k in ("v", "h", "a")}, {"v": "h264", "h": 1080, "a": "aac"}),
         ("fetch: gate._clip_dur", lambda: gate._clip_dur(CLIP), 12.5),
         ("fetch: gate._free_vram", lambda: gate._free_vram(), 3072 * 2 ** 20),
         ("rushes: rushes._dur", lambda: rushes._dur(CLIP), 12.5),
         ("rushes: rushes.is_vertical", lambda: rushes.is_vertical(CLIP), True),
         ("render: render_parts._probe_part", lambda: {k: render_parts._probe_part(CLIP)[k] for k in ("frames", "vstart", "lead")},
          {"frames": 300, "vstart": 0.0, "lead": 0.0}),
         ("render: render_parts._hf_running (the answer holds a path)", lambda: render_parts._hf_running(), True),
         ("render: render_parts._ram_gb", lambda: round(render_parts._ram_gb(), 2), 17.18),
         ("render: ffmix._probe_len", lambda: ffmix._probe_len(CLIP), 12.5),
         ("render: ffmix._channels", lambda: ffmix._channels(CLIP), 2),
         ("render: ffmix.ff_major", lambda: ffmix.ff_major("ffmpeg"), 7),
         ("render: renderdoctor.probe", lambda: {k: renderdoctor.probe(CLIP)[k] for k in ("codec", "size", "dur")},
          {"codec": "h264", "size": "1920x1080", "dur": 12.5}),
         ("render: hf_build._vdur", lambda: hf_build._vdur(CLIP), 12.5),
         ("render: final_qc.main", lambda: final_qc.main(CLIP) or "printed", "printed"),
         ("render: app.jobs._dur", lambda: jobs._dur(CLIP), 12.5)]
res = {}
for name, fn, want in TESTS:
    d0, c0 = len(DIED), len(CALLS)
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            got = fn()
            got = list(got) if isinstance(got, tuple) else got
        except BaseException as e:                 # noqa: BLE001
            got = f"{type(e).__name__}: {str(e)[:120]}"
    res[name] = {"got": got, "want": list(want) if isinstance(want, tuple) else want, "died": DIED[d0:], "faked": CALLS[c0:]}
print("@@" + json.dumps(res, ensure_ascii=True, default=str))
'''

TMP = tempfile.mkdtemp(prefix="yta_childout_")
drv = os.path.join(TMP, "driver.py")
open(drv, "w", encoding="utf-8").write(DRIVER)
clip = os.path.join(TMP, "clip.mp4")
open(clip, "wb").write(b"not a real video: every program that reads it is faked")
env = {k: v for k, v in os.environ.items() if k not in ("PYTHONUTF8", "PYTHONIOENCODING")}
env.update(PYTHONIOENCODING="utf-8", YTA_NO_AUTOPILOT="1")
for mode, flag, what in (("fr", "utf8", "UTF-8 mode (-X utf8, strict UTF-8 pipes): a French cp1252 line (0xe9)"),
                         ("ru", "utf8=0", "this PC's code page: UTF-8 Russian / Arabic bytes it cannot map (0x81)")):
    print(f"2. the real readers - {what}")
    p = subprocess.run([sys.executable, "-X", flag, drv, ROOT, mode, clip], capture_output=True, env=env, cwd=TMP, timeout=600)
    line = next((ln for ln in p.stdout.decode("utf-8", "replace").splitlines() if ln.startswith("@@")), None)
    if line is None:
        ok(False, f"the readers' run did not finish (exit {p.returncode}): {p.stderr.decode('utf-8', 'replace')[-600:]}")
        continue
    for name, r in json.loads(line[2:]).items():
        good = r["got"] == r["want"] and not r["died"] and r["faked"]
        ok(good, f"{name}: {r['got']!r}" + ("" if good else f" (wanted {r['want']!r}; reader threads that died: {r['died']}; "
                                                               f"programs faked: {r['faked']})"))
    if mode == "fr":
        dead = "Exception in thread" in p.stderr.decode("utf-8", "replace")
        ok(not dead, "no 'Exception in thread ... UnicodeDecodeError' line in the run's own output")
if FAILED:
    raise SystemExit(f"{len(FAILED)} FAILED of {N[0]} checks:\n  " + "\n  ".join(FAILED))
print(f"ALL OK ({N[0]} checks)")
