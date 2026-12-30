"""Setup fixes (2026-11-07): Claude runs the setup and the member only types I AGREE in accept-license.txt (setup.ps1 / setup.sh open
it and wait), the Microsoft Visual C++ Redistributable is installed and PyTorch must LOAD (a member's Windows 11 PC without it: no
torch, "SigLIP unavailable", while preflight said "no blocking problems"), and a cut download of the word-timing model is deleted and
downloaded again instead of a quiet "word alignment skipped". No network.
   python tools/setup_checks_selftest.py"""
import os, re, shutil, subprocess, sys, tempfile, types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


print("preflight: PyTorch must load")
from studio import preflight as PF                                 # noqa: E402
ok(PF.torch_problem() is None, "on this PC torch loads: no problem")
_run = subprocess.run
try:
    PF._TORCH_OK = False
    PF.subprocess.run = lambda *a, **k: types.SimpleNamespace(returncode=1, stdout="", stderr=(
        "Traceback...\nOSError: [WinError 126] The specified module could not be found. Error loading "
        "\"...\\torch\\lib\\c10.dll\" or one of its dependencies."))
    m = PF.torch_problem()
    if os.name == "nt":
        ok(m and "Visual C++ Redistributable" in m and "Microsoft.VCRedist.2015+.x64" in m, f"a DLL that does not load: the Visual C++ fix ({(m or '')[:90]}...)")
    PF._TORCH_OK = False
    PF.subprocess.run = lambda *a, **k: types.SimpleNamespace(returncode=1, stdout="", stderr="ModuleNotFoundError: No module named 'torch'")
    m = PF.torch_problem()
    ok(m and "reinstall" in m and "No module named 'torch'" in m, "torch missing: reinstall the requirements")

    def _slow(*a, **k):
        raise subprocess.TimeoutExpired("python", 240)
    PF._TORCH_OK = False
    PF.subprocess.run = _slow
    ok(PF.torch_problem() is None, "a check too slow to judge (antivirus scanning the first import) is no verdict")
    PF._TORCH_OK = False
    PF.subprocess.run = lambda *a, **k: types.SimpleNamespace(returncode=1, stdout="", stderr="OSError: [WinError 126] c10.dll")
    e, w = PF.run()
    ok(any("PyTorch does not load" in x for x in e), "studio.preflight lists it under ERRORS (never 'no blocking problems' again)")
finally:
    PF.subprocess.run = _run
    PF._TORCH_OK = False

print("the word-timing model: a cut download is deleted and downloaded again")
import torch                                                        # noqa: E402
from studio import transcribe as TR                                 # noqa: E402
import whisperx                                                     # noqa: E402
hub0 = torch.hub.get_dir()
TMP = tempfile.mkdtemp(prefix="hub_")
try:
    torch.hub.set_dir(TMP)
    ck = os.path.join(TMP, "checkpoints")
    os.makedirs(ck)
    bad = os.path.join(ck, "wav2vec2_fairseq_base_ls960_asr_ls960.pth")
    open(bad, "wb").write(b"half a download")
    open(os.path.join(ck, "tmpab12cd"), "wb").write(b"x")
    os.utime(os.path.join(ck, "tmpab12cd"), (1, 1))                 # a dead download's temp file (old)
    open(os.path.join(ck, "tmpLIVE"), "wb").write(b"x")             # another download running right now
    calls = []
    _lam = whisperx.load_align_model

    def flaky(language_code=None, device=None, **k):
        calls.append(language_code)
        if len(calls) == 1:
            raise RuntimeError("PytorchStreamReader failed reading zip archive: failed finding central directory")
        return ("model", {"language": language_code})
    whisperx.load_align_model = flaky
    m = TR.load_align("en", "cpu")
    ok(m == ("model", {"language": "en"}) and len(calls) == 2, "it fails once (a cut download), then loads after a clean retry")
    ok(not os.path.exists(bad) and not os.path.exists(os.path.join(ck, "tmpab12cd")), "  the half-downloaded file and its temp file were deleted")
    ok(os.path.exists(os.path.join(ck, "tmpLIVE")), "  a temp file of a download still running is left alone")

    def dead(language_code=None, device=None, **k):
        raise RuntimeError("HTTP Error 503")
    whisperx.load_align_model = dead
    try:
        TR.load_align("en", "cpu")
        ok(False, "a download that keeps failing raises")
    except RuntimeError as e:
        ok("internet" in str(e) and "run it again" in str(e), f"  still failing: plain words for the member ({str(e)[:70]}...)")
    src = open(os.path.join(ROOT, "studio", "shorts.py"), encoding="utf-8").read()
    ok("load_align(res[\"language\"], device)" in src and "whisperx.load_align_model(language_code=res[\"language\"]" not in src,
       "studio.shorts (the commentary shorts' source transcripts) uses it")
    ok("load_align(r[\"language\"], dev)" in open(os.path.join(ROOT, "studio", "streamclips.py"), encoding="utf-8").read(),
       "the stream clipper uses it")
finally:
    whisperx.load_align_model = _lam
    torch.hub.set_dir(hub0)
    shutil.rmtree(TMP, ignore_errors=True)

print("the setup scripts")
ps = open(os.path.join(ROOT, "setup.ps1"), encoding="utf-8").read()
ok("param([string]$License" in ps and "-License" in ps, "setup.ps1 takes the licence from Claude (-License)")
ok("accept-license.txt" in ps and "notepad.exe" in ps and "IsInputRedirected" in ps and "TotalMinutes -gt 10" in ps,
   "setup.ps1 run by Claude: opens accept-license.txt in Notepad and waits (10 min) for the member's I AGREE")
ok("Microsoft.VCRedist.2015+.x64" in ps and "msvcp140.dll" in ps and 'import torch' in ps, "setup.ps1 installs the Visual C++ runtime and checks that torch loads")
if os.name == "nt":
    r = subprocess.run(["powershell", "-NoProfile", "-Command",
                        "$e=$null;[void][System.Management.Automation.Language.Parser]::ParseFile('%s',[ref]$null,[ref]$e);$e.Count" % os.path.join(ROOT, "setup.ps1")],
                       capture_output=True, text=True)
    ok(r.stdout.strip() == "0", "setup.ps1 parses")
sh = open(os.path.join(ROOT, "setup.sh"), encoding="utf-8").read()
ok("--license" in sh and "accept-license.txt" in sh and "open -e" in sh and "[ -t 0 ]" in sh, "setup.sh: the same on a Mac (TextEdit, --license)")
bash = shutil.which("bash")
if bash:
    tmp = os.path.join(tempfile.gettempdir(), "setup_lf_check.sh")
    open(tmp, "w", encoding="utf-8", newline="\n").write(sh.replace("\r\n", "\n"))
    ok(subprocess.run([bash, "-n", tmp], capture_output=True).returncode == 0, "setup.sh parses")
    os.remove(tmp)
ok("accept-license.txt" in open(os.path.join(ROOT, ".gitignore"), encoding="utf-8").read(), "accept-license.txt is git-ignored")
from tools._docs import docs_file                    # noqa: E402  the setup steps: the pc-setup skill
md = docs_file("pc-setup")
ok("Never type I AGREE yourself" in md and "-License" in md, "the pc-setup skill: Claude runs the setup, only the member accepts the licence")

print(f"\n{N['ok']} ok, {N['bad']} failed")
sys.exit(1 if N["bad"] else 0)
