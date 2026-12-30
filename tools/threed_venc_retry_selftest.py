"""3D shorts' fast render when the graphics card's encoder fails IN the capture (2026-11-11 review of the AMD / Intel encoders):
studio.threed render() marks that card off for studio.enc (no re-test - its tiny test can pass while the 1080x1920 capture fails)
and captures ONCE more on the processor (x264) before the HyperFrames fallback; a capture that fails for another reason (a page
error) goes to HyperFrames as before, with no second capture. Also: build.py's processor redo when the card's encoder fails.
    .venv\\Scripts\\python.exe tools\\threed_venc_retry_selftest.py      -> "ALL OK (N checks)" or the failed checks (exit 1)
Everything faked (capture.js workers, the sound, the mix, HyperFrames, ffmpeg); the probe cache lives in a temp folder."""
import io, contextlib, json, os, shutil, subprocess, sys, tempfile, types
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="threedvenc_")
from studio import enc as ENC, threed as T, vendor as V
ENC._CACHE = os.path.join(TMP, "yta_gpu_probe.json")              # never the PC's own probe cache

N, BAD = [0], []


def ok(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what); print("FAIL", what)


class FakeP:
    """a capture.js worker: writes its segment (or not) and says what the real one would"""
    def __init__(self, args, env, plan):
        self.seg, self.venc = args[-1], env.get("THREED_VENC")
        out, self.returncode = plan(self.venc)
        if self.returncode == 0:
            open(self.seg, "wb").write(b"x" * 2000)
        self._out = out

    def communicate(self):
        return self._out, None


def run(plan, venc0):
    pdir = os.path.join(TMP, "p"); shutil.rmtree(pdir, ignore_errors=True); os.makedirs(pdir)
    calls = {"popen": [], "hf": 0}
    keep = (T.build, T._sound, T._mix_and_encode, T._venc, T.subprocess.Popen, T.subprocess.run, V.localize)
    def popen(args, **k):
        p = FakeP(args, k["env"], plan); calls["popen"].append(p.venc); return p
    def fake_run(args, **k):
        calls["hf"] += any("hyperframes" in str(a) for a in args)    # (only the HyperFrames renderer counts)
        return types.SimpleNamespace(returncode=1, stdout="", stderr="")
    try:
        T.build = lambda pdir: (os.path.join(pdir, "hf"), 2.0)
        T._sound = lambda *a, **k: "mix.wav"
        T._mix_and_encode = lambda hf, frames, fps, dur, mp4, segs, pre: (open(mp4, "wb").write(b"v") > 0, "")
        T._venc = lambda: venc0
        T.subprocess.Popen, T.subprocess.run = popen, fake_run
        V.localize = lambda hf: None
        sys.modules["studio.ffmix"] = types.SimpleNamespace(hf_premix=lambda *a, **k: None)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            try:
                r = T.render(pdir, workers=2)
            except Exception as e:                                # noqa: BLE001 - the HyperFrames fallback's own end (faked)
                r = f"{type(e).__name__}"
        return r, calls, buf.getvalue()
    finally:
        T.build, T._sound, T._mix_and_encode, T._venc, T.subprocess.Popen, T.subprocess.run, V.localize = keep


try:
    ENC._HW["qsv"] = True                                         # Quick Sync passed its test in this process
    stuck = lambda v: (("[capture] segment encoder (qsv) stuck: no frame taken for 60 s", 1) if v == "qsv" else ("[capture] done 60 frames", 0))
    r, c, out = run(stuck, "qsv")
    ok(r is True and c["popen"] == ["qsv", "qsv", "x264", "x264"] and c["hf"] == 0,
       f"a card encoder stuck in the capture: one more capture on the processor, the fast render finishes ({r}, {c})")
    ok(ENC._HW.get("qsv") is False and (json.load(open(ENC._CACHE)) or {}).get("qsv", {}).get("ok") is False
       and "capturing again on the processor (x264)" in out and "failed in a 3D short's capture (stuck)" in out,
       "...that card is OFF for enc (in this process and the shared cache, no re-test), said once")
    ENC._HW["qsv"] = True
    exited = lambda v: (("[capture] segment encoder (qsv) exited (code 1) while taking frames: Error", 1) if v == "qsv" else ("done", 0))
    r2, c2, _ = run(exited, "qsv")
    ok(r2 is True and c2["popen"][-2:] == ["x264", "x264"], "an encoder that EXITED in the capture: the same processor redo")
    ENC._HW["qsv"] = True
    page = lambda v: ("[capture] page errors: TypeError: scene is undefined", 1)
    r3, c3, out3 = run(page, "qsv")
    ok(c3["popen"] == ["qsv", "qsv"] and c3["hf"] >= 1 and ENC._HW.get("qsv") is True and "falling back to the HyperFrames" in out3,
       f"a capture failing for another reason (a page error): straight to HyperFrames, no 2nd capture, the card kept ({c3})")
    x_stuck = lambda v: ("[capture] segment encoder (x264) stuck: no frame taken for 60 s", 1)
    r4, c4, _ = run(x_stuck, "x264")
    ok(c4["popen"] == ["x264", "x264"] and c4["hf"] >= 1, f"on the processor already: no second capture, HyperFrames ({c4})")

    # build.py: the card's encoder fails twice -> once more on libx264, enc hears it
    from studio import build as B
    seen = []
    def frun(cmd, **k):
        seen.append(cmd[cmd.index("-c:v") + 1])
        return types.SimpleNamespace(returncode=0 if cmd[cmd.index("-c:v") + 1] == "libx264" else 1)
    src = open(os.path.join(ROOT, "studio", "build.py"), encoding="utf-8").read()
    ok('cmd[i:j] = ["-c:v", "libx264", *ENCODER_FLAGS["libx264"]]' in src and "_E._failed(name)" in src,
       "build.py: a card encoder that fails both tries -> once more on libx264, and enc's cached 'works' is tested again")
finally:
    shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)" if not BAD else f"{len(BAD)} FAILED of {N[0]}")
sys.exit(1 if BAD else 0)
