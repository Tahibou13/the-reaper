"""Security report 1, M-03 - the macOS / Linux part (2026-11-22): .env holds the member's keys and the proxy password, so on a Mac
or Linux it stays owner-only (0600). Its three writers (studio/gemkeys.py, studio/cloudkeys.py, studio/netproxy.py) created their
temp file 0600 and then copied the OLD .env's mode back onto it (shutil.copymode): a 0644 .env stayed readable by every account of
the Mac for good. setup.sh created it 0644. Windows is unchanged: there the folder's ACL decides (a builder item). A dry run on a
temp .env (dummy keys, a made-up proxy) and a temp state folder - never this PC's .env, no network.

  .venv\\Scripts\\python.exe tools\\env_owner_only_selftest.py      -> "ALL OK (N checks)" or every failed check (exit 1)

1 each writer (a Gemini key, a RunPod key, a proxy - what the page's boxes save) on a 0644 .env: the old mode is never copied onto
  its temp file, every other line stays, no temp file is left; macOS / Linux: .env ends 0600, also after the in-place write (when
  os.replace is refused)
2 Windows: the same writes make no chmod (behaviour unchanged); the in-place write's macOS / Linux branch is acted out on the three
  low-level writers only (os.name "posix", chmod recorded, os.kill blocked) - so this PC checks the Mac's code path too
3 setup.sh: a new .env gets chmod 600 right after cp .env.example .env; that step, run in bash in a fresh folder, creates it
  (macOS / Linux: 0600) and leaves an existing .env as it is"""
import contextlib, os, re, shutil, stat, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="env_owner_only_selftest_")
for _k in list(os.environ):
    if _k.startswith("GEMINI_API_KEY") or _k in ("YTA_PROXY", "YTA_PROXIES", "RUNPOD_API_KEY", "VAST_API_KEY"):
        os.environ.pop(_k)                                       # the member's own keys / proxies never leak into the dry run
ENV = os.path.join(TMP, ".env")
os.environ.update(YTA_GEMKEYS_ENV=ENV, YTA_CLOUDKEYS_ENV=ENV, YTA_GEMKEYS_DIR=os.path.join(TMP, "gemkeys_state"))
POSIX = os.name != "nt"
N, BAD = [0], []


def ok(cond, what):
    N[0] += 1
    if cond:
        print(f"  ok    {what}", flush=True)
    else:
        BAD.append(what)
        print(f"  FAIL  {what}", flush=True)


def chk(what, fn):
    """ok() on fn() - an error is a FAIL with its message"""
    try:
        cond, why = bool(fn()), ""
    except Exception as e:                                       # noqa: BLE001 - a selftest reports every error as a FAIL
        cond, why = False, f"  ({e.__class__.__name__}: {str(e)[:160]})"
    ok(cond, what + why)


from studio import gemkeys, cloudkeys, netproxy                  # noqa: E402

gemkeys.ENV_FILE = cloudkeys.ENV_FILE = netproxy.ENV_FILE = ENV
netproxy.LANE_DIR = os.path.join(TMP, ".lanes")
BASE = b"# my settings\r\nPEXELS_API_KEY=fake-pexels-key-000000\r\nYTA_MAX_LANES=3\r\n"
GK = "AIzaFAKEenvMode" + "c3" * 12 + "z"                         # the shape of a Gemini key, not a key
RP = "rpa_FAKEenvModeTestKey0123456789"
PX = "http://alice:fakeEnvModePassw0rd@10.0.0.7:8007"
CM, CH = [], []
_copymode, _replace, _chmod, _kill, _name = shutil.copymode, os.replace, os.chmod, getattr(os, "kill", None), os.name


def copymode(src, dst, *a, **k):                                 # recorded, then done as before (the code under test decides)
    CM.append((os.path.basename(str(src)), os.path.basename(str(dst))))
    return _copymode(src, dst, *a, **k)


shutil.copymode = copymode


def fresh_env():
    """a .env as `cp .env.example .env` left it: 0644 on macOS / Linux"""
    with open(ENV, "wb") as f:
        f.write(BASE)
    os.chmod(ENV, 0o644)


def mode():
    return stat.S_IMODE(os.stat(ENV).st_mode)


def refuse(src, dst):
    """os.replace refused for .env (Windows holds it open; on a Mac: a folder the member cannot write into) -> the in-place write"""
    if os.path.abspath(dst) == os.path.abspath(ENV):
        raise PermissionError(13, "held open (selftest)")
    return _replace(src, dst)


def leftovers():
    return [n for n in os.listdir(TMP) if n.startswith(".env.")]


WRITERS = [("studio/gemkeys.py (a Gemini key - the page's Gemini keys box)", lambda: gemkeys.add(GK), f"GEMINI_API_KEY={GK}",
            gemkeys._env_write),
           ("studio/cloudkeys.py (a RunPod key - the page's Cloud render keys box)", lambda: cloudkeys.save("runpod", RP),
            f"RUNPOD_API_KEY={RP}", cloudkeys._env_write),
           ("studio/netproxy.py (a download proxy - the page's Download proxies box)", lambda: netproxy.save(PX), f"YTA_PROXY={PX}",
            netproxy._write)]

print("1. each writer on a 0644 .env" + ("" if POSIX else " (Windows: the modes themselves are checked on macOS / Linux)"))
for name, write, line, low in WRITERS:
    fresh_env()
    CM.clear(); CH.clear()
    os.chmod = lambda p, m, *a, **k: (CH.append((os.path.abspath(str(p)), m)), _chmod(p, m, *a, **k))[1]
    try:
        chk(f"{name}: it writes the key", lambda: (write(), True)[1])
    finally:
        os.chmod = _chmod
    data = open(ENV, "rb").read()
    ok(line.encode() in data and all(x in data for x in BASE.split(b"\r\n") if x), f"   ...the key's line is in .env, every other line too")
    ok(not CM, f"   ...the old .env's mode is never copied onto its temp file (shutil.copymode {CM})")
    ok(not leftovers(), f"   ...no temp file left ({leftovers()})")
    if POSIX:
        ok(mode() == 0o600, f"   ...macOS / Linux: .env ends owner-only 0600 (it was 0644): {oct(mode())}")
        fresh_env()
        os.replace = refuse
        try:
            chk("   ...os.replace refused (the in-place write): it still writes the key", lambda: (write(), True)[1])
        finally:
            os.replace = _replace
        ok(line.encode() in open(ENV, "rb").read() and mode() == 0o600, f"   ...and .env ends 0600 there too: {oct(mode())}")
    else:
        ok(not [c for c in CH if c[0] == os.path.abspath(ENV)], "   ...Windows: no chmod on .env (behaviour unchanged - its ACL decides)")

if not POSIX:
    print("2. the in-place write's macOS / Linux branch, acted out on this PC (the three low-level writers only)")
    for name, write, line, low in WRITERS:
        fresh_env()
        CH.clear()
        data = BASE + line.encode() + b"\r\n"

        def blocked(*a, **k):
            raise RuntimeError("os.kill is blocked while os.name is acted out (on Windows it would end that process)")
        os.replace, os.chmod, os.name = refuse, (lambda p, m, *a, **k: CH.append((os.path.abspath(str(p)), m))), "posix"
        if _kill:
            os.kill = blocked
        try:
            chk(f"{name.split(' (')[0]}: os.replace refused -> written in place", lambda: (low(data), True)[1])
        finally:
            os.replace, os.chmod, os.name = _replace, _chmod, _name
            if _kill:
                os.kill = _kill
        ok(open(ENV, "rb").read() == data and (os.path.abspath(ENV), 0o600) in CH,
           f"   ...on macOS / Linux that .env is then made owner-only: chmod 0600 ({[oct(m) for _, m in CH]})")
        ok(not leftovers(), "   ...no temp file left")

print("3. setup.sh: a new .env is owner-only")


def _bash():
    """Git Bash on Windows (never WSL's bash.exe: another file system), else bash"""
    if POSIX:
        return shutil.which("bash")
    c = [os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "Git", "bin", "bash.exe")]
    g = shutil.which("git")
    if g:
        c.append(os.path.join(os.path.dirname(os.path.dirname(g)), "bin", "bash.exe"))
    return next((x for x in c if os.path.isfile(x)), None)


def _posix(p):
    """a path as bash writes it (Git Bash: C:\\x -> /c/x)"""
    p = os.path.abspath(p).replace("\\", "/")
    return "/" + p[0].lower() + p[2:] if not POSIX and p[1:2] == ":" else p


src = open(os.path.join(ROOT, "setup.sh"), "rb").read().decode("utf-8").replace("\r\n", "\n")
a, b = src.find('echo "== 4/5'), src.find('echo "== Licence check"')
block = src[a:b] if 0 <= a < b else ""
made = next((ln for ln in block.splitlines() if "cp .env.example .env" in ln), "")
ok(bool(re.search(r"\[ -f \.env \] \|\| \{ cp \.env\.example \.env\s*(?:;|&&)\s*chmod 600 \.env\s*[;&]", made)),
   "setup.sh step 4/5: chmod 600 .env right after cp .env.example .env (only when it creates it)")
BASH = _bash()
if not BASH or not block:
    print("  skip: no bash on this PC (Git for Windows brings one)" if block else "  skip: no step 4/5 found")
else:
    step = os.path.join(TMP, "config_step.sh")
    with open(step, "w", encoding="utf-8", newline="\n") as f:
        f.write(block)
    d = os.path.join(TMP, "fresh_install")
    os.makedirs(d)
    with open(os.path.join(d, ".env.example"), "w", encoding="utf-8", newline="\n") as f:
        f.write("GEMINI_API_KEY=your_gemini_key_here\n")
    os.chmod(os.path.join(d, ".env.example"), 0o644)
    r = subprocess.run([BASH, "-e", _posix(step)], cwd=d, capture_output=True, text=True, timeout=120)
    envp = os.path.join(d, ".env")
    ok(r.returncode == 0 and os.path.isfile(envp) and "Created .env" in r.stdout
       and open(envp, encoding="utf-8").read() == "GEMINI_API_KEY=your_gemini_key_here\n",
       "that step, run in bash in a fresh folder: it creates .env from .env.example" + (f" (rc {r.returncode}: {r.stderr[-200:]})"
                                                                                        if r.returncode else ""))
    if POSIX:
        m_ = stat.S_IMODE(os.stat(envp).st_mode)
        ok(m_ == 0o600, f"...owner-only 0600: {oct(m_)}")
    with open(envp, "w", encoding="utf-8", newline="\n") as f:
        f.write("MINE=1\n")
    r = subprocess.run([BASH, "-e", _posix(step)], cwd=d, capture_output=True, text=True, timeout=120)
    ok(r.returncode == 0 and open(envp, encoding="utf-8").read() == "MINE=1\n" and "Created .env" not in r.stdout,
       "...run again: the existing .env is left as it is")

shutil.copymode = _copymode
shutil.rmtree(TMP, ignore_errors=True)
print(f"\n{'ALL OK' if not BAD else 'FAILED ' + str(len(BAD)) + ' of'} ({N[0]} checks)")
sys.exit(1 if BAD else 0)
