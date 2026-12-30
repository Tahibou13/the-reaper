"""Turn on the NVIDIA GPU (CUDA) for the footage step's picture checks (SigLIP) and transcription (WhisperX). pip installs the
PROCESSOR build of PyTorch on Windows, so a PC with a strong NVIDIA card checked every clip on its processor (a member's RTX 5070 Ti,
2026-11-09: minutes per shot). Clip cutting already uses an NVIDIA card's encoder (NVENC) by itself when it can; an AMD AMF / Intel
Quick Sync card only after this PC passed the soak test below (overheat Ship A, 2026-11-12).

  .venv\\Scripts\\python.exe tools\\gpu_setup.py ensure [--force]   THE ONE TO RUN - setup.ps1 / setup.sh run it, and Claude runs
        it (in the background, never stopped) for "GPU OFF" / "GPU BROKEN". Its LAST line is the verdict:
          GPU: ON - <card>                                     exit 0
          GPU: none - ... / GPU: Mac - ...                     exit 0 (nothing to do: no card, a Mac, or a card too old)
          GPU OFF (needs a driver update) - ...                exit 2 (tell the member; re-runs skip until the driver changes;
                                                                       --force tries anyway)
          GPU OFF (failed here) - <card>: <the build's real error> - <the fix> - it tries again by itself after <time>
                                                               exit 2 (tell the member; re-runs before that time download and
                                                                       install nothing; --force once the cause is fixed)
          GPU: OFF - <why> - <what to do>                      exit 2
          GPU: NOT NOW - <what runs>                           exit 3 (run it again when that finished - downloads are kept)
  .venv\\Scripts\\python.exe tools\\gpu_setup.py check     what this PC has (card, compute capability, driver, PyTorch build,
        CUDA, whether a GPU kernel really runs, the transcription type, which card encodes the clip cuts and the final render) -
        changes nothing; it also prints the PC switches that are set (.env / environment) and the kept soak tests
  .venv\\Scripts\\python.exe tools\\gpu_setup.py soak amf|qsv [--minutes N]     the AMD AMF / Intel Quick Sync soak test (default 5
        min): rounds of 3 clip cuts AT ONCE (fetch's exact args) + one render-part-like 1080p encode (HyperFrames' --gpu args) on
        that encoder; PASS = every output decodes completely (frame count), no ffmpeg error / timeout, no graphics driver reset
        (Windows System event 4101, read-only) and the card still answers its test after it -> kept in .hwenc_soak.json (survives
        reboots; a driver change voids it) and YTA_HWENC written to .env (the opt-in). FAIL = never opted in, what failed is said.
        Its LAST line is the verdict: SOAK PASSED - ... (exit 0) / SOAK FAILED - ... (exit 2). Overheat Ship A, 2026-11-12: AMD /
        Intel video encoding is off by default since then (blue screens on some PCs after 11-11 turned it on untested)
  install = ensure (older notes say install)

How it works (2026-11-09; v3 after two offline adversarial reviews):
  - re-runs itself with the tool's own .venv Python; one ensure at a time (an OS lock: the OS frees it when a process dies);
  - the card, its compute capability (asked alone) and driver; a driver older than CUDA 12 needs (Windows 528.33, Linux
    525.60.13) -> "needs a driver update" BEFORE any download; no nvidia-smi: Windows' adapters (vendor 10DE = NVIDIA);
  - ON only when a REAL kernel runs on the card in a child process (and the transcription engine's compute type is noted);
  - the builds tried depend on the PyTorch version AND the card (RTX 50: CUDA 12.8+ only; a card older than every build =
    "too old" - and a GPU build already installed for such a card is replaced by the processor build);
  - DOWNLOAD FIRST into .venv/gpu_wheels (the processor build first = the offline way back), everything keeps running; the disk
    check counts the wheels, pip's temp copy and the unpacked build on the venv's drive;
  - THE INSTALL LOCK (.venv/gpu_install.lock, an OS lock): every pip run on PyTorch (an install, a repair) AND every studio
    start's port bind happen while holding it - a studio started during an install waits for it, then stops if another studio
    already serves; ensure installs directly only while it holds the lock and no studio runs; with a studio running it asks
    the studio to restart (POST /api/restart - refused while busy, with what runs) and the NEW studio installs under the lock
    at its start, before it binds (app/server.py) - a stopped ensure never leaves the studio down;
  - a studio's start also holds .venv/gpu_studio_start_<port>.lock until it serves: app.open and Autopilot start no second
    studio meanwhile (app.open says the studio waits for the GPU install), and a second start stops at once;
  - console steps that load PyTorch call studio/torchguard.before_torch() first: they wait for a running install and load
    PyTorch while holding the install lock, so the held() test before every pip run sees them;
  - a marker (.venv/gpu_swap.json) stays until PyTorch loads again; recover() repairs a cut-off or broken install from the
    processor build (the kept wheels OFFLINE, else downloaded FIRST - nothing is removed before a source is on disk; it
    removes only torch / functorch / torchgen / torchvision / torchaudio, their exact .dist-info and pip's stash of them), at
    most 2 times by itself (one more after 24 h), never while the lock is held or another program has PyTorch loaded - then
    the verdict carries the exact pip command;
  - each build's result is kept in .venv/gpu_builds.json (no GPU code for the card / does not load / did not install, with
    its real error and the driver): a failed build is tried again after 6 h (twice failed: 7 days; a new driver or --force:
    at once) and the next build is tried meanwhile - never the same 3.5 GB download and studio restart every session;
  - the verdict is kept in .venv/gpu_state.json (with the driver): studio.preflight stays quiet for "too old", names a
    driver update / the failed build's error instead of re-asking, and ensure skips a round that cannot change anything.
Safe on every PC: without an NVIDIA card nothing is downloaded and the tool keeps running on the processor.
"""
import errno, glob, json, os, re, shutil, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VENV = os.path.join(ROOT, ".venv")
VPY = os.path.join(VENV, "Scripts", "python.exe") if os.name == "nt" else os.path.join(VENV, "bin", "python")
WDIR = os.path.join(VENV, "gpu_wheels")                      # downloaded wheels: <cuda index>/ and cpu/ (the way back)
TMPD = os.path.join(VENV, "gpu_tmp")                         # pip's temp files on the venv's drive (not a small C:\ TEMP)
MARK = os.path.join(VENV, "gpu_swap.json")                   # an install / repair in progress (or one that left PyTorch broken)
PEND = os.path.join(VENV, "gpu_swap_pending.json")           # ensure -> the studio's next start: do the install
RESULT = os.path.join(VENV, "gpu_swap_result.json")          # the studio's start -> ensure: the verdict
STATE = os.path.join(VENV, "gpu_state.json")                 # the last verdict (preflight reads it)
ELOCK = os.path.join(VENV, "gpu_ensure.lock")                # one ensure at a time
ILOCK = os.path.join(VENV, "gpu_install.lock")               # pip on PyTorch + a studio's port bind + a step loading PyTorch
BUILDS = os.path.join(VENV, "gpu_builds.json")               # what each GPU build did on this PC (a failed one waits to be retried)
URL = "https://download.pytorch.org/whl/"
ENSURE_CMD = (".venv\\Scripts\\python.exe tools\\gpu_setup.py ensure" if os.name == "nt" else ".venv/bin/python tools/gpu_setup.py ensure")
NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)
INSTALL_GB = 7.6                                             # the CUDA build unpacked (torch 2.8 cu128: ~7.4 GB)
CUDA_WHEELS_GB = 3.7
CPU_WHEELS_GB = 0.7
MARGIN_GB = 1.5
STUDIO_WAIT_S = 30 * 60
MAX_REPAIRS = 2
CAP_RESET_S = 24 * 3600                                      # after MAX_REPAIRS: one more repair once a day
RETRY_1_S = 6 * 3600                                         # a build that failed here once: tried again after 6 h
RETRY_N_S = 7 * 86400                                        # twice or more: after 7 days (a new driver or --force: at once)
LOCK_WAIT_S = 20                                             # a studio binding / a step loading PyTorch holds the install lock seconds
QUIET_S = 10                                                 # a studio start waits that long for a short hold before it says so
START_GRACE_S = 2                                            # a status check holds the studio-start lock for an instant
OWNED = ("torch", "functorch", "torchgen", "torchvision", "torchaudio")
PROBE = r'''
import json
r = {"v": None, "loads": False, "cuda": False, "k": False, "cc": None, "ct2": None, "err": ""}
try:
    import torch
    r["v"] = torch.__version__
    import torchvision, torchaudio  # noqa: F401  (the three must load together)
    r["loads"] = True
    r["cuda"] = bool(torch.cuda.is_available())
    if r["cuda"]:
        try:
            r["arch"] = list(torch.cuda.get_arch_list())
        except Exception:
            r["arch"] = None
        try:
            r["cc"] = list(torch.cuda.get_device_capability(0))
            x = torch.ones(1024, device="cuda")
            r["k"] = float((x * 2).sum().item()) == 2048.0
            if not r["k"]:
                r["err"] = "the test kernel gave a wrong result"
        except Exception as e:
            r["err"] = (type(e).__name__ + ": " + str(e))[:300]
        try:
            import ctranslate2
            t = set(ctranslate2.get_supported_compute_types("cuda"))
            r["ct2"] = next((c for c in ("float16", "int8_float16", "int8", "float32") if c in t), None)
        except Exception:
            r["ct2"] = None
except Exception as e:
    r["err"] = (type(e).__name__ + ": " + str(e))[:300]
print("PROBE" + json.dumps(r))
'''


def _say(*a):
    print(*a, flush=True)


def _cv(idx):
    """'cu128' -> '12.8', 'cu130' -> '13.0'"""
    d = idx[2:]
    return f"{d[:-1]}.{d[-1]}" if d.isdigit() and len(d) >= 3 else d


def _contended(e):
    """a lock call failed because ANOTHER holder has the lock (retry) - not because this drive cannot lock files at all"""
    return isinstance(e, BlockingIOError) or getattr(e, "errno", None) in (errno.EAGAIN, errno.EWOULDBLOCK, errno.EACCES)


class OsLock:
    """an OS lock on a file (Windows: msvcrt / LockFileEx; POSIX: flock): the OS frees it when the process ends, so a killed
    process never leaves it stuck and a reused process id cannot fool it. shared=True: many shared holders at once, never
    together with an exclusive one (video steps loading PyTorch share it; an install / a studio bind takes it alone). A drive
    that cannot lock files at all (an error other than "held") counts as "cannot be opened": callers go on without the lock"""

    def __init__(self, path, shared=False):
        self.path, self.f, self.shared = path, None, shared

    def _op(self, on):
        if os.name == "nt":
            import msvcrt
            if not self.shared:
                self.f.seek(0)
                msvcrt.locking(self.f.fileno(), msvcrt.LK_NBLCK if on else msvcrt.LK_UNLCK, 1)
                return
            import ctypes
            from ctypes import wintypes

            class _OV(ctypes.Structure):
                _fields_ = [("Internal", ctypes.c_void_p), ("InternalHigh", ctypes.c_void_p), ("Offset", wintypes.DWORD),
                            ("OffsetHigh", wintypes.DWORD), ("hEvent", wintypes.HANDLE)]
            k = ctypes.WinDLL("kernel32", use_last_error=True)
            h = wintypes.HANDLE(msvcrt.get_osfhandle(self.f.fileno()))
            ov = _OV()                                  # (byte 0: the same byte msvcrt.locking locks)
            if on:
                if not k.LockFileEx(h, wintypes.DWORD(0x1), wintypes.DWORD(0), wintypes.DWORD(1), wintypes.DWORD(0),
                                    ctypes.byref(ov)):  # LOCKFILE_FAIL_IMMEDIATELY, shared
                    w = ctypes.get_last_error()
                    raise OSError(errno.EACCES if w in (33, 32) else errno.EIO, f"LockFileEx failed (winerror {w})")
            else:
                k.UnlockFileEx(h, wintypes.DWORD(0), wintypes.DWORD(1), wintypes.DWORD(0), ctypes.byref(ov))
        else:
            import fcntl
            mode = fcntl.LOCK_SH if self.shared else fcntl.LOCK_EX
            fcntl.flock(self.f.fileno(), (mode | fcntl.LOCK_NB) if on else fcntl.LOCK_UN)

    def _close(self):
        try:
            self.f.close()
        except (OSError, AttributeError):
            pass
        self.f = None

    def acquire(self, wait_s=0.0):
        """True = held now. False with self.f None = the lock file cannot be opened or locked at all (no .venv yet: never created
        here - setup would then skip making the venv; a drive without file locks); False with self.f open = another holder"""
        try:
            if self.f is None:
                try:
                    self.f = open(self.path, "a+b")
                except PermissionError:                 # (a read-only lock file, or one a program opened without write
                    self.f = open(self.path, "rb")      #  sharing: Windows locks it through a read handle too)
        except OSError:
            return False
        t0 = time.time()
        while True:
            try:
                self._op(True)
                return True
            except OSError as e:
                if not _contended(e):                   # (this drive cannot lock files: go on without the lock)
                    self._close()
                    return False
                if time.time() - t0 >= wait_s:
                    return False
                time.sleep(0.5)

    def release(self):
        if self.f is None:
            return
        try:
            self._op(False)
        except OSError:
            pass
        self._close()


def _held_elsewhere(path):
    """True while ANOTHER process holds the OS lock on `path` (a lock file that cannot be opened, or no .venv yet = not held:
    a query never creates the .venv folder)"""
    if not os.path.isdir(os.path.dirname(path)):
        return False
    L = OsLock(path)
    if L.acquire(0):
        L.release()
        return False
    return L.f is not None


def install_busy():
    """True while another process holds the install lock (a PyTorch install / repair, a studio binding its port, a video step
    loading PyTorch)"""
    return _held_elsewhere(ILOCK)


def _wlock(port):
    return os.path.join(VENV, f"gpu_studio_start_{int(port)}.lock")


def studio_coming(port=8765):
    """True while a studio is starting on `port`: it waits for the install lock, or installs the GPU build, before it binds -
    app.open / Autopilot start no second one meanwhile"""
    return _held_elsewhere(_wlock(port))


class _Held:
    """the locks a studio's start holds until its port is bound: release() frees them. nolock = it never got the install lock
    (it starts anyway; it still holds its studio-start lock, so no second start binds next to it)"""

    def __init__(self, *locks, nolock=False):
        self.locks = [x for x in locks if x is not None]
        self.nolock = nolock

    def release(self):
        for x in self.locks:
            x.release()
        self.locks = []


# ---------------------------------------------------------------------------------------------------------- the card
def _smi():
    """nvidia-smi: on PATH (current drivers put it in System32), else where older drivers put it"""
    exe = shutil.which("nvidia-smi")
    if exe:
        return exe
    if os.name == "nt":
        for p in (os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "nvidia-smi.exe"),
                  os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "NVIDIA Corporation", "NVSMI", "nvidia-smi.exe")):
            if os.path.exists(p):
                return p
    return None


def _q(exe, field):
    try:
        p = subprocess.run([exe, f"--query-gpu={field}", "--format=csv,noheader"], capture_output=True, text=True,
                           errors="replace", timeout=30, creationflags=NOWIN)
        lines = (p.stdout or "").strip().splitlines()
        return lines[0].strip() if p.returncode == 0 and lines and lines[0].strip() else None
    except Exception:                                   # noqa: BLE001
        return None


def nvidia():
    """{"name", "driver", "mem", "cc": (major, minor) | None} of the first NVIDIA card, or None. Without a working nvidia-smi,
    Windows' own display adapters still find it (vendor 10DE): driver None = its NVIDIA driver is missing or broken"""
    exe = _smi()
    if exe:
        line = _q(exe, "name,driver_version,memory.total")
        if line:
            f = [x.strip() for x in line.split(",")]
            cc = None
            m = re.fullmatch(r"(\d+)\.(\d+)", _q(exe, "compute_cap") or "")   # (asked alone: an old nvidia-smi rejects the field)
            if m:
                cc = (int(m.group(1)), int(m.group(2)))
            return {"name": f[0], "driver": f[1] if len(f) > 1 else "", "mem": f[2] if len(f) > 2 else "", "cc": cc}
    if os.name == "nt":
        try:
            p = subprocess.run(["powershell", "-NoProfile", "-Command",
                                "Get-CimInstance Win32_VideoController | ForEach-Object { $_.Name + '|' + $_.PNPDeviceID }"],
                               capture_output=True, text=True, errors="replace", timeout=60, creationflags=NOWIN)
            for l in (p.stdout or "").splitlines():
                name, _, pnp = l.strip().partition("|")
                if "nvidia" in name.lower() or "VEN_10DE" in pnp.upper():
                    nm = name if "nvidia" in name.lower() else f"an NVIDIA card (Windows shows it as {name or 'unknown'})"
                    return {"name": nm, "driver": None, "mem": "", "cc": None}
        except Exception:                               # noqa: BLE001
            pass
    return None


def driver_too_old(driver):
    """True when the driver is older than every CUDA 12 build needs (Windows 528.33, Linux 525.60.13); unreadable = no verdict"""
    m = re.match(r"(\d+)\.(\d+)", driver or "")
    if not m:
        return False
    return (int(m.group(1)), int(m.group(2))) < ((528, 33) if os.name == "nt" else (525, 60))


# ---------------------------------------------------------------------------------------------------------- PyTorch
def probe(py=None):
    """what the PyTorch of this venv really does, asked in a CHILD process (a PyTorch loaded here would hold its files):
    {"v", "loads" (torch + torchvision + torchaudio import), "cuda", "k" (a real kernel ran on the card), "cc", "ct2", "err"}"""
    try:
        p = subprocess.run([py or sys.executable, "-c", PROBE], capture_output=True, text=True, errors="replace", timeout=600,
                           creationflags=NOWIN)
        for l in (p.stdout or "").splitlines():
            if l.startswith("PROBE"):
                return json.loads(l[5:])
        return {"v": None, "loads": False, "cuda": False, "k": False, "cc": None, "ct2": None,
                "err": ((p.stderr or "").strip().splitlines() or [f"no answer (exit code {p.returncode})"])[-1][:300]}
    except subprocess.TimeoutExpired:
        return {"v": None, "loads": False, "cuda": False, "k": False, "cc": None, "ct2": None,
                "err": "the PyTorch check did not answer in 10 minutes (an antivirus scanning its new files? a hung NVIDIA driver?)"}
    except Exception as e:                              # noqa: BLE001
        return {"v": None, "loads": False, "cuda": False, "k": False, "cc": None, "ct2": None, "err": str(e)[:300]}


def torch_info():
    """(version, CUDA really works, build tag) - kept for older callers"""
    p = probe()
    v = p.get("v")
    return v, bool(p.get("cuda") and p.get("k")), (v.split("+", 1)[1] if v and "+" in v else "")


def vision_for(base):
    """the torchvision that pairs with torch `base` (2.M.P -> 0.(M+15).P: 2.5.1 -> 0.20.1, 2.8.0 -> 0.23.0, 2.9.1 -> 0.24.1);
    torchaudio has torch's own version. None = not a torch 2.5+ version"""
    m = re.fullmatch(r"2\.(\d+)\.(\d+)", base or "")
    return f"0.{int(m.group(1)) + 15}.{m.group(2)}" if m and int(m.group(1)) >= 5 else None


# the compute capabilities each GPU build of PyTorch 2.8.0 carries code for (min, max) - from PyTorch's own build scripts at v2.8.0
# (.ci/pytorch/windows/cuda126.bat / cuda128.bat / cuda129.bat; torch.cuda.CUDA_ARCHES_SUPPORTED for Linux), and this PC's real
# cu128 wheel lists sm_61 .. sm_120. Windows 2.8.0 dropped Maxwell from CUDA 12.6 (put back in 2.9); CUDA 12.9 starts at 7.0
ARCH_28 = {"nt": {"cu126": (61, 90), "cu128": (61, 120), "cu129": (70, 120)},
           "posix": {"cu126": (50, 90), "cu128": (70, 120), "cu129": (70, 120)}}
# 2.9 (and 2.10: the same build scripts) put Maxwell back on CUDA 12.6; CUDA 12.8 starts at 7.0, CUDA 13.0 at Turing (7.5)
ARCH_29 = {"nt": {"cu126": (50, 90), "cu128": (70, 120), "cu130": (75, 120)},
           "posix": {"cu126": (50, 90), "cu128": (70, 120), "cu130": (75, 120)}}
ARCH_BY_MINOR = {8: ARCH_28, 9: ARCH_29, 10: ARCH_29}


def indexes_for(base, cc=None):
    """the CUDA builds worth downloading for torch `base` on a card of compute capability `cc`, best first. [] = none can run on
    this card (too old / too new for this PyTorch) - nothing is downloaded. The kernel test after the install stays the real gate"""
    m = re.fullmatch(r"2\.(\d+)\.\d+", base or "")
    minor = int(m.group(1)) if m else 0
    if minor >= 9:
        idx = ["cu128", "cu130", "cu126"]
    elif minor == 8:
        idx = ["cu128", "cu129", "cu126"]
    elif minor == 7:
        idx = ["cu128", "cu126"]
    elif minor == 6:
        idx = ["cu126", "cu124"]
    else:
        idx = ["cu124", "cu121"]
    if cc:
        c = cc[0] * 10 + cc[1]
        tab = ARCH_BY_MINOR.get(minor)
        if tab:                                         # (the builds' real ranges on this system)
            rng = tab["nt" if os.name == "nt" else "posix"]
            return [i for i in idx if i in rng and rng[i][0] <= c and (c <= rng[i][1] or c // 10 == rng[i][1] // 10)]
        if c >= 100:                                    # Blackwell (RTX 50): only CUDA 12.8+ builds carry its code
            idx = [i for i in idx if i in ("cu128", "cu129", "cu130")]
        elif c < 50:                                    # Kepler and older: no current build
            idx = []
        elif c < 61:                                    # Maxwell: CUDA 12.6 (only a kernel test may call it too old)
            idx = [i for i in idx if i == "cu126"] if minor >= 7 else idx
        if c < 75:                                      # (CUDA 13 starts at Turing)
            idx = [i for i in idx if i != "cu130"]
        if c < 75 and minor >= 9:                       # (an older card: CUDA 12.6 first)
            idx = sorted(idx, key=lambda i: i != "cu126")
    return idx


def _has_code(cc, arch):
    """does a build compiled for `arch` (torch.cuda.get_arch_list()) run on compute `cc`? A cubin runs on its major with an equal
    or newer minor; PTX (compute_XY) is compiled for newer cards by the driver. None = unknown"""
    if not cc or not arch:
        return None
    c = cc[0] * 10 + cc[1]
    for a in arch:
        m = re.fullmatch(r"(sm|compute)_(\d+)", str(a))
        if not m:
            continue
        v = int(m.group(2))
        if (m.group(1) == "sm" and v // 10 == cc[0] and v <= c) or (m.group(1) == "compute" and v <= c):
            return True
    return False


def _no_code(p):
    """the kernel test failed BECAUSE the build has no code for the card (never an out-of-memory or any other error)"""
    e = (p.get("err") or "").lower()
    return "no kernel image" in e or _has_code(p.get("cc"), p.get("arch")) is False


def _held_linux(proc="/proc"):
    """Linux: another process has this venv's PyTorch libraries mapped (/proc/<pid>/maps; other users' processes cannot be read
    and cannot be ours anyway)"""
    try:
        import importlib.util
        spec = importlib.util.find_spec("torch")
        if not spec or not spec.origin:
            return False
        lib = os.path.realpath(os.path.join(os.path.dirname(spec.origin), "lib"))
        me = str(os.getpid())
        for maps in glob.glob(os.path.join(proc, "[0-9]*", "maps")):
            if os.path.basename(os.path.dirname(maps)) == me:
                continue
            try:
                with open(maps, encoding="utf-8", errors="replace") as f:
                    if any(lib in line for line in f):
                        return True
            except OSError:
                continue
    except Exception:                                   # noqa: BLE001
        return False
    return False


def held():
    """has another program (the studio, a video step) PyTorch loaded right now? Its files cannot be replaced safely then - pip would
    leave a half-swapped PyTorch. Windows: opening a loaded DLL for writing fails with a sharing violation (nothing is written;
    checked 2026-11-09: free -> in use while another process loaded it -> free after it ended); Linux: /proc/<pid>/maps"""
    if sys.platform.startswith("linux"):
        return _held_linux()
    if os.name != "nt":
        return False
    try:
        import ctypes
        import importlib.util
        from ctypes import wintypes
        spec = importlib.util.find_spec("torch")            # (finds it without loading it)
        if not spec or not spec.origin:
            return False
        lib = os.path.join(os.path.dirname(spec.origin), "lib")
        k = ctypes.windll.kernel32
        k.CreateFileW.restype = wintypes.HANDLE
        k.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD,
                                  wintypes.DWORD, wintypes.HANDLE]
        k.CloseHandle.argtypes = [wintypes.HANDLE]
        bad = wintypes.HANDLE(-1).value
        for n in ("c10.dll", "torch_cpu.dll", "torch_cuda.dll", "c10_cuda.dll"):
            f = os.path.join(lib, n)
            if not os.path.exists(f):
                continue
            h = k.CreateFileW(f, 0x40000000, 0x7, None, 3, 0x80, None)   # GENERIC_WRITE, share all, OPEN_EXISTING (no write)
            if h is None or h == bad:
                return True
            k.CloseHandle(h)
    except Exception:                                   # noqa: BLE001
        return False
    return False


# ---------------------------------------------------------------------------------------------------------- files
def _rj(p):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _wj(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = f"{p}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f)
    os.replace(tmp, p)


def _rm(p):
    try:
        os.remove(p)
    except OSError:
        pass


def _free_gb(path):
    try:
        while not os.path.exists(path):
            path = os.path.dirname(path)
        return shutil.disk_usage(path).free / 1e9
    except OSError:
        return 99.0


def _find_wheels(d, base, vis):
    """the three wheels of one build in folder d -> [torch, torchaudio, torchvision] paths, or None"""
    out = []
    for name, ver in (("torch", base), ("torchaudio", base), ("torchvision", vis)):
        hits = sorted(set(glob.glob(os.path.join(d, f"{name}-{ver}*.whl"))))
        hits = [h for h in hits if re.match(rf"{name}-{re.escape(ver)}(\+[a-z0-9]+)?-", os.path.basename(h))]
        if len(hits) != 1:
            return None
        out.append(hits[0])
    return out


def _pip(args, tail=None):
    """pip of THIS venv, its temp files on the venv's drive, no cache copy; -> exit code. `tail` (a list) gets pip's last error
    lines (shown as they come too) - the verdict names the real reason a build did not install"""
    os.makedirs(TMPD, exist_ok=True)
    env = dict(os.environ, TMP=TMPD, TEMP=TMPD, TMPDIR=TMPD, PIP_DISABLE_PIP_VERSION_CHECK="1", PIP_NO_CACHE_DIR="1")
    cmd = [sys.executable, "-m", "pip", *args]
    try:
        if tail is None:
            return subprocess.run(cmd, env=env).returncode
        p = subprocess.Popen(cmd, env=env, stderr=subprocess.PIPE, text=True, errors="replace")
        last = []
        for line in p.stderr:
            try:
                sys.stderr.write(line)
            except Exception:                           # noqa: BLE001
                pass
            if line.strip():
                last = (last + [line.strip()])[-4:]
        rc = p.wait()
        tail[:] = last
        return rc
    except Exception as e:                              # noqa: BLE001
        _say("pip could not run:", e)
        if tail is not None:
            tail[:] = [f"pip could not run: {e}"[:200]]
        return 1


def wheels(idx, base, vis):
    """the build's three wheels, downloaded once into .venv/gpu_wheels/<idx> (idx "cpu" = the way back) -> paths or None"""
    d = os.path.join(WDIR, idx)
    have = _find_wheels(d, base, vis)
    if have:
        return have
    shutil.rmtree(d, ignore_errors=True)                # (a cut download leaves partial files)
    os.makedirs(d, exist_ok=True)
    what = "the processor build (the way back)" if idx == "cpu" else f"the GPU build (CUDA {_cv(idx)}, ~3.5 GB once)"
    _say(f"Downloading {what} - everything keeps running meanwhile...")
    rc = _pip(["download", "--no-deps", "--only-binary=:all:", "--no-cache-dir", "-d", d, "--index-url", URL + idx,
               f"torch=={base}", f"torchaudio=={base}", f"torchvision=={vis}"])
    got = _find_wheels(d, base, vis) if rc == 0 else None
    if not got:
        shutil.rmtree(d, ignore_errors=True)
    return got


def _drop_gpu_wheels():
    """the GPU builds' wheels (~3.5 GB each) - the processor wheels stay (the offline way back)"""
    for d in glob.glob(os.path.join(WDIR, "*")):
        if os.path.basename(d) != "cpu":
            shutil.rmtree(d, ignore_errors=True)


def _site():
    import sysconfig
    return sysconfig.get_paths()["purelib"]


def _stash_of_ours(n):
    """pip's stash name of one of OUR folders / dist-infos: "~" + filler + the tail of the name (~orch, ~-rch, ~orch-2.8.0+cpu.dist-info)"""
    if not n.startswith("~"):
        return False
    tail = re.sub(r"^~[-~.=%0-9]*", "", n)
    if not tail:
        return False
    if tail.endswith(".dist-info"):
        stem = tail.split("-", 1)[0]
        return len(stem) >= 2 and any(o.endswith(stem) for o in ("torch", "torchvision", "torchaudio"))
    return len(tail) >= 2 and any(o.endswith(tail) for o in OWNED)


def _clean_tree(sp=None):
    """a clean repair: only torch / functorch / torchgen / torchvision / torchaudio, their EXACT .dist-info (never torchmetrics,
    torchcodec, torch_audiomentations ...) and pip's stash of them"""
    sp = sp or _site()
    for d in OWNED:
        p = os.path.join(sp, d)
        if os.path.isdir(p):
            shutil.rmtree(p, ignore_errors=True)
    for dist in ("torch", "torchvision", "torchaudio"):
        for p in glob.glob(os.path.join(sp, f"{dist}-[0-9]*.dist-info")):
            shutil.rmtree(p, ignore_errors=True)
    for p in glob.glob(os.path.join(sp, "~*")):
        if _stash_of_ours(os.path.basename(p)):
            shutil.rmtree(p, ignore_errors=True) if os.path.isdir(p) else _rm(p)


def _half_written(sp=None):
    sp = sp or _site()
    if _stash_left(sp):
        return True
    for dist, d in (("torch", "torch"), ("torchvision", "torchvision"), ("torchaudio", "torchaudio")):
        if os.path.isdir(os.path.join(sp, d)) and not glob.glob(os.path.join(sp, f"{dist}-[0-9]*.dist-info")):
            return True
    return False


def _state(verdict, gpu, ver, extra=None):
    d = {"verdict": verdict, "card": (gpu or {}).get("name"), "driver": (gpu or {}).get("driver"), "torch": ver, "t": time.time()}
    d.update(extra or {})
    try:
        _wj(STATE, d)
    except OSError:
        pass


_OWN_ELOCK = []                                         # this process is the ensure that holds the ensure lock


def _drop_tmp():
    """gpu_tmp: pip's temp files and a stopped download's partial wheel (up to ~3.5 GB)"""
    for p in glob.glob(os.path.join(TMPD, "*")):
        shutil.rmtree(p, ignore_errors=True) if os.path.isdir(p) else _rm(p)


def _stash_left(sp=None):
    sp = sp or _site()
    return any(_stash_of_ours(os.path.basename(p)) for p in glob.glob(os.path.join(sp, "~*")))


STASH_BUSY = ("GPU LEFTOVERS: part of pip's copy of an earlier PyTorch is still in use by a program started before the swap - it "
              "goes at the first check after that program ended (the studio: python -m app.open --restart)")


def _drop_stash(sp=None):
    """pip's leftovers of an earlier swap (a stash of OUR folders it could not delete while a program had PyTorch loaded - up to
    ~4.5 GB -, its temp files): the caller holds the install lock and PyTorch loads; files an older program still uses stay"""
    sp = sp or _site()
    for p in glob.glob(os.path.join(sp, "~*")):
        if _stash_of_ours(os.path.basename(p)):
            shutil.rmtree(p, ignore_errors=True) if os.path.isdir(p) else _rm(p)
    if _OWN_ELOCK or not _held_elsewhere(ELOCK):        # (another ensure downloading right now uses gpu_tmp)
        _drop_tmp()


def _base_from_tree(sp=None):
    """the torch version a half-written tree still names (its .dist-info, or pip's stash of it) - None when nothing says"""
    sp = sp or _site()
    for p in glob.glob(os.path.join(sp, "torch-[0-9]*.dist-info")) + glob.glob(os.path.join(sp, "~*orch-[0-9]*.dist-info")):
        m = re.search(r"orch-([0-9]+\.[0-9]+\.[0-9]+)", os.path.basename(p))
        if m:
            return m.group(1)
    return None


def repair_cmd(base):
    """the pip command that puts the processor build of PyTorch `base` back by hand (base unknown: the tool's requirements)"""
    py = ".venv\\Scripts\\python.exe" if os.name == "nt" else ".venv/bin/python"
    vis = vision_for(base) if base else None
    if vis:
        return (f"{py} -m pip install --force-reinstall --no-deps torch=={base} torchaudio=={base} torchvision=={vis} "
                f"--index-url {URL}cpu")
    return f"{py} -m pip install -r requirements.txt"


def _wait_free(s=300):
    """wait (max s seconds) until no other program has PyTorch loaded -> True = free"""
    t0 = time.time()
    while held():
        if time.time() - t0 > s:
            return False
        time.sleep(3)
    return True


# ---------------------------------------------------------------------------------------------------------- what each build did here
def _builds():
    d = _rj(BUILDS)
    return d if isinstance(d, dict) else {}


def _bkey(base, idx):
    return f"{base}|{idx}"


def _retry_at(r):
    return float(r.get("t") or 0) + (RETRY_1_S if int(r.get("n") or 1) < 2 else RETRY_N_S)


_SYSTEMIC = ("1455", "paging file", "winerror 5]", "access is denied", "permissionerror", "winerror 32", "check the permissions",
             "no space", "winerror 112", "errno 28", "winerror 206", "too long", "long path", "out of memory", "did not answer in")


def _systemic(err):
    """an error of THIS PC, not of one build (the paging file, an antivirus, a full drive, a path too long): every build fails it"""
    e = (err or "").lower()
    return any(w in e for w in _SYSTEMIC)


def _skip_build(base, idx, gpu, force=False):
    """why build `idx` of PyTorch `base` is not tried now (None = try it): it has no GPU code for this card (never again for this
    card), or it failed here with this driver not long ago (once: 6 h, twice or more: 7 days) - or ANY build did with an error of
    the PC itself (every build would hit it); --force tries anyway"""
    b = _builds()
    drv = (gpu or {}).get("driver") or ""
    r = b.get(_bkey(base, idx))
    if r and r.get("r") == "nocode":
        cc = list(gpu["cc"]) if gpu and gpu.get("cc") else None
        return "nocode" if (cc is None or r.get("cc") in (None, cc)) else None   # (proven for this card: --force too)
    if force:
        return None
    for k, x in b.items():
        if (k == _bkey(base, idx) or (k.startswith(f"{base}|") and _systemic(x.get("err")))) and x.get("r") != "nocode" \
                and (x.get("driver") or "") == drv and time.time() < _retry_at(x):
            return x.get("r")
    return None                                         # (never tried, its wait is over, or a new driver: worth a try)


def _note_build(base, idx, gpu, kind, err=""):
    """remember what build `idx` did here: "nocode" / "noload" / "noinstall" / "nokernel" + its real error -> how many times in a
    row it failed"""
    b = _builds()
    k = _bkey(base, idx)
    old = b.get(k) or {}
    drv = (gpu or {}).get("driver") or ""
    n = int(old.get("n") or 0) + 1 if (kind != "nocode" and old.get("r") in ("noload", "noinstall", "nokernel")
                                       and (old.get("driver") or "") == drv) else 1
    b[k] = {"r": kind, "err": (err or "")[:240], "n": n, "t": time.time(), "driver": drv,
            "cc": list(gpu["cc"]) if gpu and gpu.get("cc") else None}
    try:
        _wj(BUILDS, b)
    except OSError:
        pass
    return n


def _btxt(idx, r):
    k = r.get("r")
    s = {"nocode": "no GPU code for this card", "noload": "does not load", "noinstall": "did not install",
         "nokernel": "its test on the card failed"}.get(k, k or "?")
    e = (r.get("err") or "").strip()
    if e and k != "nocode":
        s += f" ({e[:160]})"
    n = int(r.get("n") or 1)
    return f"CUDA {_cv(idx)}: {s}" + (f" - {n} times in a row" if n > 1 and k != "nocode" else "")


def _hint(err):
    """what usually fixes a GPU build that does not install / load here, in plain words"""
    e = (err or "").lower()
    if "1455" in e or "paging file" in e:
        return ("Windows' paging file is too small for the GPU build: Settings > System > About > Advanced system settings > "
                "Performance: Settings > Advanced > Virtual memory: Change > tick 'Automatically manage', then restart the PC")
    if "out of memory" in e:
        return f"the graphics card's memory was full (a game or another AI program running?): close it, then run {ENSURE_CMD} --force"
    if "did not answer in" in e:
        return ("PyTorch's first start took over 10 minutes: an antivirus scanning its new files (allow the tool's folder in the "
                f"antivirus) or a hung NVIDIA driver (restart the PC) - then {ENSURE_CMD} --force")
    if ("winerror 5]" in e or "access is denied" in e or "permissionerror" in e or "winerror 32" in e
            or "check the permissions" in e):
        return ("a program blocked PyTorch's files (an antivirus, or another program using them): allow the tool's folder in "
                "the antivirus or close that program")
    if "no space" in e or "winerror 112" in e or "errno 28" in e:
        return "the drive of the tool is full: free some space"
    if "winerror 206" in e or "too long" in e or "long path" in e:
        return "a file path is too long for Windows: move the tool's folder to a short path (for example C:\\yta)"
    return "if the error says nothing the member can fix: send it to Papa Tahibou TALL as a bug report"


def _pip_err(tail):
    """pip's real error from its last lines: its last ERROR line with what follows it ("Check the permissions.", a long-path
    HINT) - the last line alone was only that follow-up"""
    t = [x.strip() for x in (tail or []) if x and x.strip()]
    for i in range(len(t) - 1, -1, -1):
        if t[i].startswith("ERROR"):
            head = re.sub(r"'([^']{60,})'", lambda m: "'..." + m.group(1)[-50:] + "'", t[i])
            rest = " ".join(t[i + 1:])[:150]
            return ((head[:239 - len(rest)] + " " + rest) if rest else head)[:240].strip()
    return " ".join(t[-2:])[:240]


def _off_line(gpu, body, errs, retry_at, now=True):
    name = (gpu or {}).get("name") or "the NVIDIA card"
    when = time.strftime("%a %d %b %H:%M", time.localtime(retry_at))
    return (f"GPU OFF (failed here) - {name}: {body} - {_hint(' '.join(errs))} - "
            + ("the processor build is back (everything works, just slower); " if now else
               "nothing was downloaded or installed this time; ")
            + f"the first check after {when} tries again - once the cause is fixed: {ENSURE_CMD} --force")


def recover(locked=False):
    """PyTorch does not load + an install / repair was cut off (the marker, a "broken" state or a half-written tree) -> the
    processor build: the kept wheels OFFLINE, else downloaded FIRST (nothing is removed before a source is on disk). Never while
    another process holds the install lock (an install is running) or has PyTorch loaded; at most MAX_REPAIRS times by itself
    (one more after 24 h). PyTorch loads -> the marker, a "broken" verdict and pip's leftovers go. -> probe() after it, with
    "capped" = the exact pip command when a repair is due but cannot be made by itself"""
    p = probe()
    m = _rj(MARK) or {}
    st = _rj(STATE) or {}
    L = None
    if not locked:
        L = OsLock(ILOCK)
        if not L.acquire(0):
            return p                                    # an install or a repair runs right now: never two at once
    try:
        if p.get("loads"):
            if m:
                _rm(MARK)
            if st.get("verdict") == "broken":           # (PyTorch was fixed - by hand, or by an earlier repair: not broken any more)
                _state("repaired", None, p.get("v"))
            if _half_written():
                _drop_stash()                           # (pip's leftovers of a swap that a loaded PyTorch kept it from deleting -
                if _stash_left():                       #  the stash is never the live PyTorch; what an old program still maps stays)
                    _say(STASH_BUSY)
            return p
        if not (m or st.get("verdict") == "broken" or _half_written()):
            return p
        if held():
            _say("PyTorch is loaded by another program right now - the repair waits for it")
            return dict(p, held=True)
        n = int(m.get("repairs") or 0)
        base = m.get("base") or st.get("base") or _base_from_tree()
        if not base:
            ws = sorted(glob.glob(os.path.join(WDIR, "cpu", "torch-*.whl")))
            mm = re.match(r"torch-([0-9]+\.[0-9]+\.[0-9]+)", os.path.basename(ws[0])) if ws else None
            base = mm.group(1) if mm else None
        vis = vision_for(base) if base else None
        cmd = repair_cmd(base)
        if n >= MAX_REPAIRS and time.time() - float(m.get("t") or 0) < CAP_RESET_S:
            _say(f"PyTorch still does not load after {n} repairs - repair it by hand: {cmd}")
            return dict(p, capped=cmd)
        if not vis:
            _say(f"PyTorch does not load and nothing here says its version - repair it by hand: {cmd}")
            return dict(p, capped=cmd)
        cpu = _find_wheels(os.path.join(WDIR, "cpu"), base, vis) or wheels("cpu", base, vis)   # the source FIRST
        if not cpu:
            _say("PyTorch does not load - its processor build is not kept here and could not be downloaded (internet?) - nothing "
                 "was changed")
            return dict(p, nosource=True)
        if held():                                      # (a program loaded it while the processor build downloaded)
            _say("PyTorch is loaded by another program right now - the repair waits for it")
            return dict(p, held=True)
        _wj(MARK, dict(m, state="repairing", repairs=min(n, MAX_REPAIRS - 1) + 1, pid=os.getpid(), t=time.time(), base=base))
        _say("PyTorch was being swapped and did not finish - repairing it with the processor build (offline)...")
        _clean_tree()
        rc = _pip(["install", "--no-deps", "--force-reinstall", "--no-index", *cpu])
        p = probe()
        if p.get("loads"):
            _rm(MARK)
            _state("repaired", None, p.get("v"))
            _say("PyTorch loads again (the processor build).")
        else:
            _state("broken", None, None, {"base": base, "rc": rc})
        return p
    finally:
        if L:
            L.release()


# ---------------------------------------------------------------------------------------------------------- the install
def _install(mode, base, vis, idxs, gpu):
    """the CALLER HOLDS THE INSTALL LOCK. mode "gpu": the downloaded GPU builds, best first (a build counts only when a kernel
    runs on the card; one that does not SEE the card = the driver: no other build is tried); none -> the processor build back.
    mode "cpu": the processor build back (a GPU build with no code for a card that is too old). -> (exit code, verdict line, flag)
    flag "nocode" = the tried builds had no code for this card, "failed" = they did not install / load here (each one is kept in
    gpu_builds.json with its real error) - the next build may run"""
    name = (gpu or {}).get("name") or "the NVIDIA card"
    drv = (gpu or {}).get("driver") or "?"
    cpu = _find_wheels(os.path.join(WDIR, "cpu"), base, vis)
    if held():
        return 3, "GPU: NOT NOW - another program uses PyTorch right now (a video step in a terminal?) - run this again when it finished", ""

    def broken(p):
        _wj(MARK, dict(_rj(MARK) or {}, state="broken", base=base, t=time.time(), pid=os.getpid()))
        _state("broken", gpu, None, {"base": base})
        if p.get("held"):                               # (a program loaded the half-installed PyTorch: the repair waits for it)
            return 3, ("GPU: NOT NOW - PyTorch is half-installed and another program has it loaded (a video step in a terminal?) "
                       "- that step runs without picture checks / transcription: stop it, run this again (it repairs PyTorch), then "
                       "run that step again"), ""
        return 2, (f"GPU: OFF - PyTorch does not load now ({(p.get('err') or '')[:80]}) - run this again: it repairs it offline "
                   f"(the processor build)"), ""

    if mode == "cpu":
        if not cpu:
            return 2, "GPU: OFF - the processor build is not downloaded (internet?) - run this again", ""
        _wj(MARK, {"state": "installing", "idx": "cpu", "base": base, "t": time.time(), "pid": os.getpid()})
        _say("Putting the processor build back (the GPU build has no code for this card) - about a minute...")
        _pip(["install", "--no-deps", "--force-reinstall", "--no-index", *cpu])
        p = probe()
        if not p.get("loads"):
            p = recover(locked=True)
        if not p.get("loads"):
            return broken(p)
        _rm(MARK)
        _drop_gpu_wheels()
        _state("too_old", gpu, p.get("v"), {"cc": list(gpu["cc"]) if gpu and gpu.get("cc") else None})
        return 0, f"GPU: none - {name} is older than what PyTorch {base}'s GPU builds run on - the processor build is back (that is fine)", ""
    tried, sees_not = [], False
    for idx in idxs:
        files = _find_wheels(os.path.join(WDIR, idx), base, vis)
        if not files:
            continue
        if held():
            return 3, "GPU: NOT NOW - another program loaded PyTorch meanwhile - run this again when it finished (the download is kept)", ""
        _wj(MARK, {"state": "installing", "idx": idx, "base": base, "t": time.time(), "pid": os.getpid()})
        _say(f"Installing the GPU build (CUDA {_cv(idx)}) - about 1-3 minutes, keep this running...")
        tail = []
        rc = _pip(["install", "--no-deps", "--force-reinstall", "--no-index", *files], tail)
        p = probe()
        if rc == 0 and p.get("loads") and p.get("cuda") and p.get("k"):
            _rm(MARK)
            _rm(BUILDS)
            _drop_gpu_wheels()
            _state("on", gpu, p.get("v"), {"ct2": p.get("ct2")})
            tr = "" if p.get("ct2") else " (the transcription stays on the processor: its engine has no GPU support on this PC)"
            return 0, f"GPU: ON - {name} (PyTorch {p.get('v')}) - the picture checks and the transcription run on the card now{tr}", ""
        if rc == 0 and p.get("loads") and not p.get("cuda"):
            sees_not = True
            break                                       # (every CUDA 12 build needs the same driver: no other build helps)
        kind = "noinstall" if rc else ("noload" if not p.get("loads") else ("nocode" if _no_code(p) else "nokernel"))
        n = _note_build(base, idx, gpu, kind, _pip_err(tail) if rc else (p.get("err") or ""))
        tried.append(idx)
        try:
            others = [d for d in os.listdir(WDIR) if d not in ("cpu", idx)]
        except OSError:
            others = []
        if kind not in ("noload", "nokernel") or n >= 2 or others:   # (the first build that installed fine but did not load / failed
            shutil.rmtree(os.path.join(WDIR, idx), ignore_errors=True)    # its card test once keeps its wheels: its retry or --force
            #                                                                  downloads nothing; never more than one kept)
    if not tried and not sees_not:
        return 2, "GPU: OFF - the GPU build is not downloaded (internet?) - run this again", ""
    _say("No GPU build runs here - putting the processor build back...")
    if not _wait_free(300):                             # (a program that loaded PyTorch meanwhile: pip sets its files aside)
        _say("Another program still has PyTorch loaded - putting the processor build back anyway")
    if cpu:
        _pip(["install", "--no-deps", "--force-reinstall", "--no-index", *cpu])
    p = probe()
    if not p.get("loads"):
        p = recover(locked=True)
    if not p.get("loads"):
        return broken(p)
    _rm(MARK)
    if sees_not:
        line = (f"GPU OFF (needs a driver update) - {name} (driver {drv}): the GPU build does not see the card - update the NVIDIA "
                f"driver (nvidia.com/drivers or the NVIDIA app), restart the PC, then run this again (the processor build is back - "
                f"everything works, just slower)")
        _state("driver", gpu, p.get("v"), {"line": line})
        return 2, line, ""
    recs = _builds()
    rs = [(i, recs.get(_bkey(base, i)) or {"r": "noload"}) for i in tried]
    body = "; ".join(_btxt(i, r) for i, r in rs)
    flag = "nocode" if all(r.get("r") == "nocode" for _, r in rs) else "failed"
    return 2, f"GPU: OFF - {body} (the processor build is back)", flag      # (no kept verdict here: ensure's summary decides it
    #                                                                         once every build was tried - a cut-off run never
    #                                                                         leaves a verdict that silences preflight)


def finish_pending():
    """app/server.py -> studio_start(): the CALLER HOLDS THE INSTALL LOCK, before the studio binds its port (a restart ensure
    asked for: no studio holds PyTorch now). Also repairs a cut-off / broken install. Never raises"""
    pend = None
    try:
        pend = _rj(PEND)
        if not pend:
            if _rj(MARK) or (_rj(STATE) or {}).get("verdict") == "broken":
                recover(locked=True)
            return
        _rm(PEND)                                       # one attempt (a crash in it never repeats at every start)
        if time.time() - float(pend.get("t") or 0) > 24 * 3600:
            return
        code, line, flag = _install(pend.get("mode", "gpu"), pend["base"], pend["vis"], pend.get("idxs") or [], pend.get("gpu"))
        _say("[gpu] " + line)
        _wj(RESULT, {"t": time.time(), "for": pend.get("t"), "code": code, "line": line, "flag": flag})
    except Exception as e:                              # noqa: BLE001
        try:
            _say(f"[gpu] the GPU install at start failed: {e}")
            _wj(RESULT, {"t": time.time(), "for": (pend or {}).get("t"), "code": 2,
                         "line": f"GPU: OFF - the install at the studio's start failed ({str(e)[:120]}) - run this again"})
        except Exception:                               # noqa: BLE001
            pass


def abandon_pending(reason):
    """app/server.py: a restart's new studio that does not start (the old one did not stop, another program holds the port, a job
    started meanwhile) -> the waiting ensure gets its answer now instead of after 45 minutes, and no later start installs it"""
    try:
        pend = _rj(PEND)
        if not pend:
            return
        _rm(PEND)
        _wj(RESULT, {"t": time.time(), "for": pend.get("t"), "code": 3, "line": f"GPU: NOT NOW - {reason} - run this again"})
    except Exception:                                   # noqa: BLE001
        pass


def _start_due():
    """an install / repair is due at this studio start (a pending install, a cut-off one, a broken tree): the start then takes the
    install lock ALONE - else SHARED, so video steps loading PyTorch never hold it up. True on any error (the safe side)"""
    try:
        return bool(os.path.exists(PEND) or os.path.exists(MARK)
                    or ((_rj(STATE) or {}).get("verdict") == "broken" and _half_written()))
    except Exception:                                   # noqa: BLE001
        return True


def studio_start(port, answers):
    """app/server.py __main__, right before it binds: takes the studio-start lock of the port (another start already holds it =
    this one stops: one studio comes); a studio already serving -> this one stops (asked once, before any wait). Then the
    install lock - SHARED (steps load PyTorch beside it) unless an install / repair is due, ALONE then: while another process
    installs / repairs PyTorch (or, when due, a step loads it) it WAITS (max 30 min, silently for the first seconds), then a
    pending install / repair runs here. Returns the HELD locks (release() once the port is bound), None = another studio serves
    or is starting (this one must stop); a _Held with nolock=True = no install lock (a drive that cannot lock, or it gave up
    after 30 min: a pending install then runs anyway on such a drive, else it is handed back to the waiting ensure)"""
    W = OsLock(_wlock(port))
    if not W.acquire(START_GRACE_S):                    # (a status check holds it for an instant; another start for seconds)
        if W.f is not None:
            _say(f"[gpu] another studio is starting on port {port} right now - this one stops")
            return None
        W = None                                        # (the lock file cannot be opened: go on without it)

    def serves():
        try:
            return bool(answers(port))
        except Exception:                               # noqa: BLE001
            return False

    if serves():                                        # (the start lock is held: no other start binds meanwhile)
        if W:
            W.release()
        return None
    due, waited = _start_due(), False
    while True:
        L = OsLock(ILOCK, shared=not due)
        got = L.acquire(0)
        if not got and L.f is not None:
            waited = True
            got = L.acquire(QUIET_S)                    # (a short hold - a step importing, a check: seconds, silently)
            if not got and L.f is not None:
                _say("[gpu] the studio waits for " + ("the GPU install" if os.path.exists(MARK) or os.path.exists(PEND) else
                                                      "another program loading PyTorch" if due else "a GPU check")
                     + " to finish - at most 30 minutes...")
                got = L.acquire(STUDIO_WAIT_S)
                _say("[gpu] done - the studio starts now" if got else "[gpu] still busy after 30 minutes - starting anyway")
        if got and not due and _start_due():            # (an install left its marker while this start waited: take it alone)
            L.release()
            due = True
            continue
        break
    if waited and serves():                             # (a studio that bound while this one waited)
        L.release()
        if W:
            W.release()
        return None
    if not got:
        cannot = L.f is None                            # (read BEFORE release(): it always sets f None)
        L.release()
        try:
            if os.path.exists(PEND):
                if cannot:                              # (a drive without file locks: ensure installs without them too)
                    _say("[gpu] this drive cannot lock files - putting the GPU build of PyTorch in before the studio starts "
                         "(about 1-3 minutes)...")
                    finish_pending()
                else:
                    abandon_pending("the restarted studio could not get the GPU install lock in 30 minutes")
        except Exception as e:                          # noqa: BLE001
            _say(f"[gpu] the GPU step at start did not run: {e}")
        return _Held(W, nolock=True)
    if due:
        try:
            pend = os.path.exists(PEND)
            if pend:
                _say("[gpu] putting the GPU build of PyTorch in before the studio starts - about 1-3 minutes...")
            if pend or os.path.exists(MARK) or ((_rj(STATE) or {}).get("verdict") == "broken" and _half_written()):
                finish_pending()                        # (a repair says so itself)
        except Exception as e:                          # noqa: BLE001
            _say(f"[gpu] the GPU step at start did not run: {e}")
    return _Held(L, W)


def _studio():
    """app.open (studio version / requests) - None when it cannot load (no licence yet: no studio runs either)"""
    try:
        if ROOT not in sys.path:
            sys.path.insert(0, ROOT)
        from app import open as ao
        return ao
    except BaseException:                               # noqa: BLE001 (the licence gate exits)
        return None


def _via_studio(ao, port, pend):
    """the studio runs: ask IT to restart (refused while busy, on every version); the new studio installs at its start under the
    install lock -> (code, line, flag)"""
    st, mode = ao._http("/api/mode", port=port)
    if st == 200 and isinstance(mode, dict) and mode.get("folder") and \
            os.path.normcase(os.path.abspath(mode["folder"])) != os.path.normcase(os.path.abspath(ROOT)):
        return 3, (f"GPU: NOT NOW - the studio on port {port} belongs to another copy of the tool ({mode['folder']}) - close it, "
                   f"then run this again"), ""
    v0 = ao.version(port) or {}
    if v0.get("old"):
        return 3, ("GPU: NOT NOW - the studio runs code from before V3.1 and cannot restart itself - restart it first "
                   "(python -m app.open --restart), then run this again"), ""
    _rm(RESULT)                                         # (an older run's verdict: never this run's)
    _wj(PEND, pend)
    st, r = ao._http("/api/restart", data={"by": "gpu_setup"}, port=port, timeout=15)
    if st == 404:
        _rm(PEND)
        return 3, ("GPU: NOT NOW - the studio cannot restart itself - restart it first (python -m app.open --restart), then run "
                   "this again"), ""
    if isinstance(r, dict) and r.get("busy"):
        _rm(PEND)
        return 3, f"GPU: NOT NOW - the studio is busy with {r['busy']} - run this again when it finished (the download is kept)", ""
    if st != 200 or not (isinstance(r, dict) and r.get("ok")):
        _rm(PEND)
        return 3, (f"GPU: NOT NOW - the studio did not restart ({(r or {}).get('error') or ('HTTP %s' % st if st else 'no answer')})"
                   f" - run this again"), ""
    _say("The studio restarts to put the GPU build in (it is offline for about 1-3 minutes, then starts again by itself)...")
    t0, boot0, down = time.time(), v0.get("boot"), None
    while time.time() - t0 < 45 * 60:
        res = _rj(RESULT)
        if res and res.get("for") == pend["t"]:
            _rm(RESULT)
            return int(res.get("code", 2)), res.get("line") or "GPU: OFF - no verdict", res.get("flag") or ""
        v = ao.version(port) or {}
        x = v.get("restart") or {}
        if v.get("boot") == boot0 and x.get("state") in ("failed", "busy"):
            _rm(PEND)
            return 3, (f"GPU: NOT NOW - the restart was cancelled ({x.get('busy') or x.get('error') or x.get('state')}) - run this "
                       f"again later (the download is kept)"), ""
        if v.get("boot") and v.get("boot") != boot0 and os.path.exists(PEND) and not _rj(RESULT):
            _rm(PEND)                                   # (the new studio serves and never read the install: it starts first)
            return 3, ("GPU: NOT NOW - the studio restarted but could not put the GPU build in at its start (studio_server.log "
                       "says why) - run this again (the download is kept)"), ""
        if v or studio_coming(port) or install_busy():
            down = None
        elif down is None:
            down = time.time()
        elif time.time() - down > 120 and (_rj(RESULT) or {}).get("for") != pend["t"]:   # no studio, none starting, no install
            _rm(PEND)
            return 3, ("GPU: NOT NOW - the studio stopped for the restart but did not start again (studio_server.log says why) - "
                       "start it (python -m app.open --pane), then run this again (the download is kept)"), ""
        time.sleep(3)
    _rm(PEND)
    return 2, "GPU: OFF - the studio's restart did not report back in 45 minutes - see studio_server.log, then run this again", ""


def _end(code, line):
    try:
        print(line, flush=True)
    except Exception:                                   # noqa: BLE001 (a console that cannot show a character)
        print(line.encode("ascii", "replace").decode(), flush=True)
    return code


def ensure(force=False):
    try:
        sys.stdout.reconfigure(errors="replace")
    except Exception:                                   # noqa: BLE001
        pass
    if sys.platform == "darwin":
        return _end(0, "GPU: Mac - PyTorch uses the Apple chip by itself, nothing to install")
    if not os.path.exists(VPY):
        return _end(2, "GPU: OFF - the tool is not set up yet (no .venv) - run its setup first (it runs this check by itself)")
    if os.path.normcase(os.path.abspath(sys.executable)) != os.path.normcase(os.path.abspath(VPY)) \
            and not os.environ.get("YTA_GPU_SETUP_CHILD"):
        r = subprocess.run([VPY, os.path.abspath(__file__), "ensure"] + (["--force"] if force else []),
                           env=dict(os.environ, YTA_GPU_SETUP_CHILD="1"))
        return r.returncode                             # (the tool's own Python: a system Python would install into the wrong place)
    E = OsLock(ELOCK)
    if not E.acquire(0) and E.f is not None:            # (E.f None: this drive cannot lock files - go on without the lock)
        return _end(3, "GPU: NOT NOW - another GPU setup is running on this PC - wait for its GPU: line")
    if E.f is not None:
        _OWN_ELOCK.append(1)
    try:
        return _ensure(force)
    finally:
        _OWN_ELOCK.clear()
        E.release()


def _install_now(ao, port, pend):
    """the install: through the studio's restart when a studio runs, else here - both under the install lock"""
    L = OsLock(ILOCK)
    if not L.acquire(LOCK_WAIT_S) and L.f is not None:  # (a studio binding / a step loading PyTorch holds it for seconds)
        return 3, ("GPU: NOT NOW - PyTorch is being installed, a studio is starting or a video step is loading PyTorch right now - "
                   "run this again in a few minutes"), ""
    if ao is not None and ao.running(port):
        L.release()
        return _via_studio(ao, port, pend)
    try:
        return _install(pend.get("mode", "gpu"), pend["base"], pend["vis"], pend.get("idxs") or [], pend.get("gpu"))
    finally:
        L.release()


def _ensure(force):
    gpu = nvidia()
    L = OsLock(ILOCK)
    if not L.acquire(LOCK_WAIT_S) and L.f is not None:
        return _end(3, "GPU: NOT NOW - PyTorch is being installed, a studio is starting or a video step is loading PyTorch right now "
                       "- run this again in a few minutes")
    try:
        if _OWN_ELOCK and L.f is not None:              # (both locks held: no other download, install or repair runs)
            _drop_tmp()
        p = recover(locked=True)                        # (an install that was cut off is repaired first)
    finally:
        L.release()
    ver = p.get("v")
    if not p.get("loads"):                              # (before the card: a broken PyTorch is reported on every PC)
        if p.get("held"):
            return _end(3, "GPU: NOT NOW - PyTorch is half-installed and another program still has it loaded (a video step in a "
                           "terminal?) - that step runs without picture checks / transcription: stop it, run this again (it "
                           "repairs PyTorch), then run that step again")
        if p.get("capped"):
            return _end(2, f"GPU: OFF - PyTorch does not load ({(p.get('err') or '')[:100]}) and the automatic repairs did not fix "
                           f"it - repair it by hand now: {p['capped']} - then run this again")
        if p.get("nosource"):
            return _end(2, f"GPU: OFF - PyTorch does not load ({(p.get('err') or '')[:100]}) - its repair needs the internet once "
                           f"(the processor build, ~0.7 GB) - connect it, then run this again")
        if "did not answer in" in (p.get("err") or ""):   # (a check that hung, not a load error: preflight gives no verdict on it)
            return _end(2, f"GPU: OFF - {_hint(p['err'])}")
        return _end(2, f"GPU: OFF - PyTorch does not load ({(p.get('err') or '')[:100]}) - fix that first (python -m "
                       f"studio.preflight says how), then run this again")
    if not gpu:
        _state("none", None, ver)
        h, how = video_encoding()                       # an AMD / Intel card still encodes the video (member report 2026-11-11)
        if h in ("amf", "qsv"):
            return _end(0, "GPU: none - no NVIDIA card in this PC: the picture checks and transcription run on the processor (that "
                           f"is fine); {how}")
        return _end(0, "GPU: none - no NVIDIA card in this PC, the tool runs on the processor (that is fine)")
    name = gpu["name"]
    if p.get("cuda") and p.get("k"):
        _state("on", gpu, ver, {"ct2": p.get("ct2")})
        tr = "" if p.get("ct2") else " - the transcription stays on the processor (its engine has no GPU support on this PC)"
        return _end(0, f"GPU: ON - {name} (PyTorch {ver}){tr}")
    st = _rj(STATE) or {}
    if not force and st.get("verdict") in ("driver", "no_driver") and st.get("torch") == ver and st.get("driver") == gpu.get("driver") \
            and st.get("line"):
        return _end(2, st["line"] + " [unchanged since the last check - nothing was tried again; --force tries anyway]")
    if not gpu.get("driver"):
        line = (f"GPU OFF (needs a driver update) - {name} has no working NVIDIA driver - install the latest one (nvidia.com/drivers "
                f"or the NVIDIA app), restart the PC, then run this again")
        _state("no_driver", gpu, ver, {"line": line})
        return _end(2, line)
    if driver_too_old(gpu.get("driver")):
        line = (f"GPU OFF (needs a driver update) - {name}: driver {gpu['driver']} is too old for PyTorch's GPU builds (they need "
                f"{'528.33' if os.name == 'nt' else '525.60'} or newer) - update it (nvidia.com/drivers or the NVIDIA app), restart the "
                f"PC, then run this again - nothing was downloaded")
        _state("driver", gpu, ver, {"line": line})
        return _end(2, line)
    base = ver.split("+")[0]
    vis = vision_for(base)
    tag = ver.split("+", 1)[1] if "+" in ver else ""
    cc = tuple(p["cc"]) if p.get("cc") else gpu.get("cc")
    if not vis:
        line = f"GPU: OFF - PyTorch {base} is not a version this tool knows - tell Papa Tahibou TALL (it keeps running on the processor)"
        _state("unsupported", gpu, ver, {"line": line})
        return _end(2, line)
    if tag.startswith("cu") and not p.get("cuda"):
        line = (f"GPU OFF (needs a driver update) - the GPU build of PyTorch is installed but does not see {name} (driver "
                f"{gpu['driver']}) - update the NVIDIA driver (nvidia.com/drivers), restart the PC, then run this again")
        _state("driver", gpu, ver, {"line": line})
        return _end(2, line)
    idxs = indexes_for(base, cc)
    if p.get("cuda") and not p.get("k") and tag.startswith("cu") and not _no_code(p):
        err = p.get("err") or "no error text"         # (the build HAS code for the card: never replace it for this)
        retry_at = time.time() + RETRY_1_S
        when = time.strftime("%a %d %b %H:%M", time.localtime(retry_at))
        line = (f"GPU OFF (failed here) - {name}: the GPU build of PyTorch ({tag}) is installed and sees the card, but its test on "
                f"the card failed ({err[:140]}) - {_hint(err)} - nothing was changed; the first check after {when} tries again - "
                f"once the cause is fixed: {ENSURE_CMD} --force")
        _state("off", gpu, ver, {"line": line, "retry_at": retry_at})
        return _end(2, line)
    broken_build = bool(p.get("cuda") and not p.get("k") and tag.startswith("cu"))
    if broken_build:
        idxs = [i for i in idxs if i != tag]            # a GPU build with no code for this card: another one, or the processor build
        _say(f"The installed GPU build ({tag}) has no code for {name} - looking for one that runs on it...")
    if not idxs and cc and cc[0] * 10 + cc[1] >= 100 and not broken_build:
        line = (f"GPU: OFF - PyTorch {base} has no GPU build for {name} (an RTX 50 card needs PyTorch 2.7 or newer) - tell Papa Tahibou TALL "
                f"(it keeps running on the processor)")
        _state("unsupported", gpu, ver, {"line": line})
        return _end(2, line)
    mode = "gpu" if idxs else ("cpu" if broken_build else None)
    if mode is None:
        _state("too_old", gpu, ver, {"cc": list(cc) if cc else None})
        return _end(0, (f"GPU: none - {name} (compute {cc[0]}.{cc[1]}) is older than what PyTorch {base}'s GPU builds run on - "
                        f"the processor is used (that is fine)") if cc else
                    f"GPU: none - no GPU build of PyTorch {base} runs on {name} - the processor is used (that is fine)")
    if mode == "gpu" and sys.platform.startswith("linux"):   # (Linux GPU builds need NVIDIA's libraries from PyPI too: --no-deps
        return _end(2, f"GPU: OFF - on Linux the GPU build of PyTorch comes with NVIDIA's own libraries, which this tool does not "
                       f"swap by itself - install it once (it downloads them too): .venv/bin/python -m pip install "
                       f"torch=={base}+{idxs[0]} torchaudio=={base}+{idxs[0]} torchvision=={vis}+{idxs[0]} --index-url "
                       f"{URL}{idxs[0]} - then run this again")
    all_skipped = mode == "gpu" and all(_skip_build(base, i, gpu, force) for i in idxs)
    if all_skipped and not broken_build:                # (every build failed here not long ago: nothing downloaded, no restart)
        return _end(*_summary(gpu, base, idxs, ver, False, 2, "GPU: OFF - no GPU build is due to be tried - run this again later"))
    if all_skipped:
        mode = "cpu"                                    # (a GPU build with no code for this card is on it: the processor build back)
    need = MARGIN_GB + (INSTALL_GB if mode == "gpu" else 1.0)
    if not _find_wheels(os.path.join(WDIR, "cpu"), base, vis):
        need += CPU_WHEELS_GB * 2
    if mode == "gpu" and not any(_find_wheels(os.path.join(WDIR, i), base, vis) for i in idxs):
        need += CUDA_WHEELS_GB * 2                      # (pip writes a temp copy of the wheel before it lands in the folder)
    free = _free_gb(VENV)
    if free < need:
        return _end(2, f"GPU: OFF - only {free:.1f} GB free on the drive of the tool ({os.path.splitdrive(VENV)[0] or '/'}), this "
                       f"needs about {need:.0f} GB - free some space, then run this again")
    if not wheels("cpu", base, vis):                    # 1. download (everything keeps running): the way back first
        return _end(2, "GPU: OFF - the processor build (the way back) could not be downloaded (internet?) - nothing was changed, "
                       "run this again")
    port = int(os.environ.get("YTA_PORT") or 8765)
    ao = _studio()
    if mode == "cpu":
        c, ln = _install_now(ao, port, {"t": time.time(), "mode": "cpu", "base": base, "vis": vis, "idxs": [], "gpu": gpu})[:2]
        return _end(*(_summary(gpu, base, idxs, ver, True, c, ln) if all_skipped and c == 0 else (c, ln)))
    code, line = 2, "GPU: OFF - the GPU build could not be downloaded (internet or disk space?) - nothing was changed, run this again"
    tried_now, skipped = False, []
    for idx in idxs:                                    # 2. one build at a time: the next one when this one has no code / fails here
        if _skip_build(base, idx, gpu, force):          # (it failed here not long ago / has no code for this card: no download,
            skipped.append(idx)                         #  no restart - the next build, or the kept verdict below)
            continue
        if not wheels(idx, base, vis):
            continue
        tried_now = True
        code, line, flag = _install_now(ao, port, {"t": time.time(), "mode": "gpu", "base": base, "vis": vis, "idxs": [idx], "gpu": gpu})
        if flag not in ("nocode", "failed"):
            return _end(code, line)
        if flag == "failed" and _systemic((_builds().get(_bkey(base, idx)) or {}).get("err")):
            break                                       # (an error of the PC itself: the other builds would fail the same way)
    if not tried_now and len(skipped) < len(idxs):
        return _end(code, line)                         # (some builds could not be downloaded: the download line)
    return _end(*_summary(gpu, base, idxs, ver, tried_now, code, line))


def _summary(gpu, base, idxs, ver, tried_now, code, line):
    """every candidate build had no code for the card / failed here (now or not long ago) -> (exit code, the verdict with each
    build's real error and when it is tried again), kept for studio.preflight"""
    recs = _builds()
    drv = gpu.get("driver") or ""
    cc = list(gpu["cc"]) if gpu.get("cc") else None

    def mine(r):                                        # (a record of THIS card: its compute capability / its driver)
        if r.get("r") == "nocode":
            return cc is None or r.get("cc") in (None, cc)
        return (r.get("driver") or "") == drv

    rs = [(i, recs[_bkey(base, i)]) for i in idxs if _bkey(base, i) in recs and mine(recs[_bkey(base, i)])]
    if not rs:
        return code, line
    body = "; ".join(_btxt(i, r) for i, r in rs)
    now_ver = f"{base}+cpu" if tried_now else ver       # (every failed try ends on the processor build)
    back = "the processor build is back" if tried_now else "the processor build stays"
    pending = [i for i in idxs if i not in {j for j, _ in rs} and not _skip_build(base, i, gpu)]
    if pending:                                         # (a build never tried - its download did not work: no verdict that
        line = (f"GPU: OFF - {body}; CUDA {', '.join(_cv(i) for i in pending)} not tried yet (its download did not work - "
                f"internet?) - run this again ({back})")     # silences preflight, the next check tries it)
        _state("off", gpu, now_ver, {"line": line, "retry_at": time.time()})
        return 2, line
    if all(r.get("r") == "nocode" for _, r in rs):
        _state("nocode", gpu, now_ver, {"tried": [body], "cc": cc})
        return 2, f"GPU: OFF - {body} ({back})"
    real = [r for _, r in rs if r.get("r") != "nocode"]
    later = [_retry_at(r) for r in real if _retry_at(r) > time.time()]
    retry_at = min(later) if later else time.time() + RETRY_1_S
    line = _off_line(gpu, body, [r.get("err") or "" for r in real], retry_at, tried_now)
    _state("off", gpu, now_ver, {"line": line, "retry_at": retry_at})
    return 2, line


# member report 2026-11-11: a Radeon RX 9000 PC cut every clip on the processor (the card at 1-2 % in Task Manager) and its Claude
# could not tell what ran where. The clip cuts and the final render's encode can use an AMD / Intel card too (studio/enc.py) - since
# 2026-11-12 only after the soak test (overheat Ship A); the picture checks and the transcription still need an NVIDIA card (CUDA)
_VENDOR = {"nvenc": "VEN_10DE", "amf": "VEN_1002", "qsv": "VEN_8086"}      # NVIDIA's, AMD's and Intel's PCI vendor ids


def _adapters():
    """Windows' display adapters [(name, PNP device id)] - [] elsewhere or when PowerShell does not answer"""
    if os.name != "nt":
        return []
    try:
        p = subprocess.run(["powershell", "-NoProfile", "-Command",
                            "Get-CimInstance Win32_VideoController | ForEach-Object { $_.Name + '|' + $_.PNPDeviceID }"],
                           capture_output=True, text=True, errors="replace", timeout=60, creationflags=NOWIN)
        return [(n.strip(), d.strip().upper()) for n, _, d in (l.partition("|") for l in (p.stdout or "").splitlines()) if n.strip()]
    except Exception:                                   # noqa: BLE001
        return []


def video_encoding(gpu=None):
    """-> (the clip cutter: "nvenc" / "amf" / "qsv", None = the processor, "?" = the studio cannot load yet; one plain line: what
    encodes the clip cuts and the final render, with the card's name when known). The clip cuts: studio/enc.py's pick - NVENC by
    default; AMD AMF / Intel Quick Sync only when YTA_HWENC names them AND their soak test passed on this driver (overheat Ship A,
    2026-11-12). The final render: HyperFrames' --gpu (enc.render_gpu) - it tests NVENC, Quick Sync, AMF itself, in THAT order. That
    test gives each card 2 s in every part (GPU_PROBE_TIMEOUT_MS): NVENC answers in under 1 s, Quick Sync took 1.6-4.5 s on a busy
    PC (2026-11-11 review: 4 of 9 renders encoded on the processor) - so on an AMD / Intel card the line claims only the clip cuts
    for sure. gpu: nvidia()'s answer (the NVIDIA card's name)"""
    try:
        if ROOT not in sys.path:
            sys.path.insert(0, ROOT)
        from studio import enc                          # (needs the licence - setup runs this after installing it)
        h = enc.hw()
        g = enc.render_gpu() if h else False
        want = [w.strip() for w in enc._sw("YTA_HWENC").lower().split(",") if w.strip()]
    except BaseException:                               # noqa: BLE001
        return "?", "? (the studio cannot load yet)"
    if not h:
        unsoaked = [w for w in want if w in ("amf", "qsv") and not enc.soaked(w)]
        if sys.platform == "darwin":
            why = "a Mac's own encoder is not used here"
        elif enc.flag("YTA_NO_NVENC"):
            why = "set by YTA_NO_NVENC"
        elif unsoaked:
            why = (f"YTA_HWENC names {enc.NAMES[unsoaked[0]]}, but it has no passed soak test for this graphics driver - run "
                   f"{enc.soak_cmd(unsoaked[0])}")
        elif want:
            why = "set by YTA_HWENC"
        else:
            ads = [n for n in ("amf", "qsv") if any(_VENDOR[n] in d for _, d in _adapters())]
            why = (("this PC's AMD / Intel graphics encode video only after the studio's soak test passed (off by default since "
                    "2026-11-12, after blue screens on some PCs) - to turn it on: " + enc.soak_cmd(ads[0] if len(ads) == 1 else
                                                                                                     "amf|qsv"))
                   if ads else "no graphics card encoder works on this PC")
        return None, f"clip cuts and the final render's encode use the processor (libx264) - {why}"
    ads = [] if h == "nvenc" else _adapters()

    def on(n):                                          # "the AMD Radeon RX 9070 XT (AMD AMF)"
        card = (gpu or {}).get("name") if n == "nvenc" else next((nm for nm, d in ads if _VENDOR[n] in d), "")
        return f"the {card or 'graphics card'} ({enc.NAMES[n]})"

    test = "the renderer's own 2-second test - on a busy PC it often encodes on the processor"
    if h == "nvenc":
        return h, f"clip cuts and the final render's encode use {on(h)}"
    when = enc.soak_record(h).get("when")
    soak = "turned on by YTA_HWENC after this PC passed its soak test" + (f" ({when})" if when else "")
    if not g:                                           # the renderer could pick a card enc would not use (enc.render_gpu)
        why = ("a graphics card that failed inside a render or got stuck is switched off for now, and the renderer would pick it "
               "again" if any(enc._hf_off(n) for n in enc._HF_ORDER) else
               f"the renderer would pick the Intel chip first, and it has no soak test: {enc.soak_cmd('qsv')}" if h == "amf" else
               "when Intel Quick Sync misses the renderer's 2-second test it falls to the AMD card, which has no soak test: "
               + enc.soak_cmd("amf"))                   # (overheat Ship A review: Quick Sync next to an unsoaked AMD card)
        return h, f"clip cuts use {on(h)} ({soak}); the final render's encode uses the processor ({why})"
    return h, f"clip cuts use {on(h)} ({soak}); the final render's encode tries a graphics card too: the first of NVIDIA, Intel, " \
              f"AMD that passes {test}"


def soak_lines():
    """the kept soak tests (studio/enc.py's .hwenc_soak.json), one plain line each - [] when none ran"""
    try:
        if ROOT not in sys.path:
            sys.path.insert(0, ROOT)
        from studio import enc
    except BaseException:                               # noqa: BLE001
        return []
    out = []
    for n in ("amf", "qsv"):
        e = enc.soak_record(n)
        if not e:
            continue
        st = ("PASSED (this driver)" if enc.soaked(n) else "passed on an older driver - run it again" if e.get("ok")
              else f"FAILED: {e.get('why') or '?'}")
        out.append(f"{enc.NAMES[n]}: {st} - {e.get('when') or '?'}, {e.get('minutes', '?')} min, {e.get('rounds', '?')} rounds")
    return out


def check():
    gpu = nvidia()
    p = probe()
    cc = (gpu or {}).get("cc")
    print("NVIDIA GPU       :", f"{gpu['name']} (driver {gpu['driver'] or 'MISSING'}" + (f", compute {cc[0]}.{cc[1]})" if cc else ")")
          if gpu else "none - the picture checks and transcription run on the processor (they need an NVIDIA card - that is fine)")
    print("PyTorch          :", p.get("v") or f"does not load ({(p.get('err') or '')[:80]})", "| CUDA:", p.get("cuda"),
          "| a GPU kernel runs:", p.get("k"), "| transcription on the GPU:", p.get("ct2") or "no")
    print("Video encoding   :", video_encoding(gpu)[1])
    try:                                                # overheat Ship A, 2026-11-12: a forgotten switch keeps a path off - shown
        from studio import enc
        print("Switches set     :", enc.switches_line())
    except BaseException:                               # noqa: BLE001
        pass
    for ln in soak_lines():
        print("Soak test        :", ln)
    if gpu and not (p.get("cuda") and p.get("k")):
        print("-> run: .venv\\Scripts\\python.exe tools\\gpu_setup.py ensure   (picture checks + transcription on the GPU)")
    return gpu, p


# ------------------------------------------------------------------ the AMD / Intel video-encoder soak test (overheat Ship A)
# 2026-11-12: after the 11-11 update gave every clip cut, subject-film take, render part and 3D capture to AMD AMF / Intel Quick Sync
# (never soak-tested), a member's PC blue-screened 3-4 times. AMF / Quick Sync are off by default again; a member turns one on only
# after THIS test passes on their PC and driver: the real load of a video - clip cuts at once next to a render part's encode.
SOAK_MIN = 5.0               # default minutes (the report's full soak is 20: --minutes 20)
SOAK_SRC_S = 20              # the source clip (1080p30) the cuts are taken from and the render part loops
SOAK_CUT_S = 7.5             # one cut = fetch's usual window
SOAK_CUTS = 3                # cuts AT ONCE per round (fetch runs one per lane, the subject films 2 x 4+)
SOAK_RENDER_S = 60           # the render-part-like encode: 60 s of 1080p30 (a part is 1-2 min)
SOAK_FPS = 30
# HyperFrames' own --gpu encode of a render part, "standard" quality (preset medium, quality 18): its exact encoder args per card
# (node_modules/hyperframes/dist/cli.js buildStreamingArgs + mapPresetForGpuEncoder) and its colour / timing tail
SOAK_RENDER_ARGS = {"qsv": ["-c:v", "h264_qsv", "-preset", "medium", "-global_quality", "18", "-bf", "0", "-b_strategy", "0"],
                    "amf": ["-c:v", "h264_amf", "-rc", "cqp", "-qp_i", "18", "-qp_p", "18", "-bf", "0"]}
SOAK_RENDER_TAIL = ["-colorspace:v", "bt709", "-color_primaries:v", "bt709", "-color_trc:v", "bt709", "-color_range", "tv",
                    "-video_track_timescale", "90000", "-pix_fmt", "yuv420p", "-avoid_negative_ts", "make_zero"]


_WHY = {"never": "this FFmpeg or this PC has no such encoder", "nodev": "the driver is there but no such card answers",
        "timeout": "no answer in time", "other": "an error"}


def soak_cut_cmd(enc, name, src, dest, off, dur=SOAK_CUT_S):
    """fetch's exact local cut on card encoder `name` (studio/fetch.py _local_cut_: the same args, in the same order)"""
    return ([enc.ffmpeg_exe(), "-y", "-v", "error", "-ss", f"{off:.6f}", "-t", f"{dur:.2f}", "-i", src, "-an"] + enc.hw_args(name)
            + ["-pix_fmt", "yuv420p", "-movflags", "+faststart", dest])


def soak_render_cmd(enc, name, src, dest, secs=SOAK_RENDER_S):
    """a render part's encode on card encoder `name`: HyperFrames' --gpu args on `secs` s of 1080p30 (the source looped)"""
    return ([enc.ffmpeg_exe(), "-y", "-v", "error", "-stream_loop", "-1", "-i", src, "-t", str(secs), "-an", "-r", str(SOAK_FPS)]
            + SOAK_RENDER_ARGS[name] + SOAK_RENDER_TAIL + [dest])


def _driver_resets(since):
    """graphics driver resets since `since` (epoch s): Windows System event 4101 ("Display driver ... stopped responding and has
    successfully recovered") - READ-ONLY wevtutil query; None when it cannot be read (not Windows, no wevtutil)"""
    if os.name != "nt":
        return None
    t = time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(since - 1))
    q = f"*[System[(EventID=4101) and TimeCreated[@SystemTime>='{t}']]]"
    try:
        p = subprocess.run(["wevtutil", "qe", "System", f"/q:{q}", "/f:xml", "/c:500"], capture_output=True, text=True,
                           errors="replace", timeout=60, creationflags=NOWIN)
    except Exception:                                   # noqa: BLE001
        return None
    return p.stdout.count("<Event ") if p.returncode == 0 else None


def _bluescreens(since):
    """blue screens since `since` (epoch s): Windows' BugCheck records (WER-SystemErrorReporting 1001) or Kernel-Power 41 with a
    bugcheck code, whichever counts more (a crash without a dump has no 1001) - READ-ONLY wevtutil; None when unreadable"""
    if os.name != "nt":
        return None
    t = time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(since - 1))
    q = "*[System[Provider[@Name='{}'] and (EventID={}) and TimeCreated[@SystemTime>='" + t + "']]]"
    n = []
    for prov, eid in (("Microsoft-Windows-WER-SystemErrorReporting", 1001), ("Microsoft-Windows-Kernel-Power", 41)):
        try:
            p = subprocess.run(["wevtutil", "qe", "System", "/q:" + q.format(prov, eid), "/f:xml", "/c:500"], capture_output=True,
                               text=True, errors="replace", timeout=60, creationflags=NOWIN)
        except Exception:                               # noqa: BLE001
            return None
        if p.returncode != 0:
            return None
        n.append(p.stdout.count("<Event ") if eid == 1001 else
                 sum(c.strip() not in ("", "0") for c in re.findall(r"<Data Name='BugcheckCode'>([^<]*)<", p.stdout)))
    return max(n)


def _crash_signs(since):
    """(blue screens, graphics driver resets) since `since` - both read-only; None = unreadable"""
    return _bluescreens(since), _driver_resets(since)


def _txt(b):
    return b.decode("utf-8", "replace") if isinstance(b, bytes) else str(b or "")


def _decoded(enc, path):
    """(frames, decode errors) of a FULL decode of `path` (ffprobe -count_frames decodes every frame)"""
    p = enc.subprocess.run([enc.ffmpeg_exe("ffprobe"), "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                            "stream=nb_read_frames", "-of", "json", path], capture_output=True, timeout=600)
    try:
        frames = int((json.loads(_txt(p.stdout) or "{}").get("streams") or [{}])[0].get("nb_read_frames") or 0)
    except (ValueError, TypeError, AttributeError):
        frames = 0
    return frames, _txt(p.stderr).strip()


def _job(enc, cmd, limit):
    """one encode -> (seconds, error text or '')"""
    t0 = time.time()
    try:
        p = enc.subprocess.run(cmd, capture_output=True, timeout=limit)
    except enc.subprocess.TimeoutExpired:
        return time.time() - t0, f"no answer within {limit:.0f} s (stuck)"
    err = _txt(p.stderr).strip()
    if p.returncode != 0:
        return time.time() - t0, f"ffmpeg error (exit {p.returncode}): {err.splitlines()[-1][:160] if err else '?'}"
    nm = next((n for n, a in enc.HW.items() if a[1] in cmd), "")
    if err and nm and enc.named(nm, err):               # (exit 0, yet the encoder printed an error line: counted as a failure)
        return time.time() - t0, f"ffmpeg error: {err.splitlines()[-1][:160]}"
    return time.time() - t0, ""


def _env_opt_in(enc, name):
    """YTA_HWENC after a pass: the member's current list (NVENC first by default - an NVIDIA laptop keeps NVENC first, the soaked
    card is its fallback) + `name`"""
    cur = [w.strip() for w in enc._sw("YTA_HWENC").lower().split(",") if w.strip() in enc.HW]
    cur = cur or ["nvenc"]
    return ",".join(cur + ([name] if name not in cur else []))


def soak(name, minutes=SOAK_MIN, say=print, force=False):
    """the soak test of card encoder `name` ("amf" / "qsv") -> (passed, the verdict line). Kept in enc.SOAK; a pass writes the opt-in
    (YTA_HWENC in .env), a fail never does. Read-only on the PC apart from its temp folder, .hwenc_soak.json and that .env line.
    Not run (force=False) on a PC with a blue screen or a graphics driver reset in the last 7 days: the test loads the very driver
    path that may have crashed it (overheat Ship A review, 2026-11-12: What's new tells members to run it themselves)"""
    import concurrent.futures as cf, statistics, tempfile
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)
    from studio import enc                              # (needs the licence)
    if name not in ("amf", "qsv"):
        return False, "SOAK FAILED - name amf (AMD) or qsv (Intel Quick Sync); NVIDIA NVENC needs no soak test"
    if sys.platform == "darwin":
        return False, "SOAK FAILED - a Mac's own video encoder is not used by the studio: nothing to test"
    label, t0 = enc.NAMES[name], time.time()
    if not force:
        bs, rs = _crash_signs(t0 - 7 * 86400)
        if bs or rs:
            got = " and ".join(x for x in (f"{bs} blue screen(s)" if bs else "", f"{rs} graphics driver reset(s) (event 4101)" if rs
                                            else "") if x)
            return False, (f"SOAK NOT RUN - {label}: this PC had {got} in the last 7 days, and the test works the graphics driver hard. "
                           "Nothing was tested or turned on (the processor keeps the work). Run the PC check first: python -m "
                           f"app.status pc - and only after its cause is fixed: {enc.soak_cmd(name)} --force")
    minutes = max(0.0, float(minutes))
    rec = {"ok": False, "drv": enc.driver_id(), "minutes": minutes, "at": t0,
           "when": time.strftime("%Y-%m-%d %H:%M", time.localtime(t0)), "rounds": 0, "cuts": 0, "renders": 0}
    # (overheat Ship A review, 2026-11-12: a blue screen / hard reset IN the soak is the fail it exists to catch, and the verdict was
    # kept only at the end - so it left no record and invited the same run again) a "did not finish" FAIL is kept BEFORE the first
    # round: it survives the reboot, voids an earlier pass while it runs (soaked() False: order() skips the card even with the
    # .env line), and app.status pc / gpu_setup check / enc's "[enc] ... its soak test failed" line show it; the verdict replaces it
    enc.soak_save(name, dict(rec, why="it did not finish - the PC restarted (a blue screen / hard reset?) or the test was stopped; "
                                      "run python -m app.status pc before trying again"))
    cut_s, render_s, why, n0 = [], [], "", None
    tmp = tempfile.mkdtemp(prefix="yta_soak_")
    say(f"[soak] {label}: {minutes:g} min of rounds of {SOAK_CUTS} clip cuts at once + one {SOAK_RENDER_S} s 1080p render-part "
        "encode - the PC can get warm and loud; nothing else should run meanwhile")
    try:
        ok, w = enc._probe(enc._TESTS[name], tries=1)
        if not ok:
            why = (f"the card's own test fails before the soak ({_WHY.get(w, w)}): this PC cannot encode on {label} - nothing to "
                   "turn on")
        if not why:
            src = os.path.join(tmp, "src.mp4")
            p = enc.subprocess.run([enc.ffmpeg_exe(), "-y", "-v", "error", "-f", "lavfi", "-i",
                                    f"testsrc2=size=1920x1080:rate={SOAK_FPS}", "-t", str(SOAK_SRC_S), "-pix_fmt", "yuv420p",
                                    "-c:v", "libx264", "-preset", "ultrafast", "-g", str(SOAK_FPS), src], capture_output=True,
                                   timeout=600)
            if p.returncode != 0:
                why = f"the test clip could not be made on the processor ({_txt(p.stderr).strip()[-120:]}) - not the card's fault"
        n0 = _driver_resets(t0) if not why else None
        end = t0 + minutes * 60
        while not why:
            r = rec["rounds"] + 1
            jobs = [("cut", k, soak_cut_cmd(enc, name, src, os.path.join(tmp, f"cut{k}.mp4"), 1.0 + k * 5.0),
                     round(SOAK_CUT_S * SOAK_FPS)) for k in range(SOAK_CUTS)]
            jobs.append(("render part", 1, soak_render_cmd(enc, name, src, os.path.join(tmp, "render.mp4")),
                         SOAK_RENDER_S * SOAK_FPS))
            with cf.ThreadPoolExecutor(len(jobs)) as ex:                    # all at once: the cuts next to the render part
                futs = [ex.submit(_job, enc, cmd, enc._limit(cmd) if kind == "cut" else 120 + 2 * SOAK_RENDER_S)
                        for kind, _, cmd, _ in jobs]
                res = [f.result() for f in futs]
            got = []
            for (kind, k, cmd, want), (secs, err) in zip(jobs, res):
                (cut_s if kind == "cut" else render_s).append(round(secs, 2))
                if err:
                    why = why or f"round {r}: a {kind} failed - {err}"
                    continue
                frames, derr = _decoded(enc, cmd[-1])
                got.append(frames)
                if derr:
                    why = why or f"round {r}: the {kind}'s file does not decode cleanly ({derr.splitlines()[-1][:120]})"
                elif frames != want:
                    why = why or f"round {r}: the {kind}'s file decodes only {frames} of its {want} frames"
            rec["rounds"], rec["cuts"], rec["renders"] = r, rec["cuts"] + SOAK_CUTS, rec["renders"] + 1
            n = _driver_resets(t0) if n0 is not None else None
            if not why and n is not None and n > n0:
                why = (f"round {r}: the graphics driver reset {n - n0} time(s) during the test (Windows event 4101 - the screen "
                       "may have flickered)")
            cuts = ", ".join(f"{x:.1f}" for x, _ in res[:SOAK_CUTS])
            say(f"[soak] round {r}: cuts {cuts} s + render part {res[-1][0]:.1f} s - " + ("ok" if not why else "FAILED")
                + f" (frames decoded: {', '.join(map(str, got)) or 'none'})")
            if why or time.time() >= end:
                break
        if not why:
            ok, w = enc._probe(enc._TESTS[name], tries=1)
            if not ok:
                why = f"after the test the card no longer answers its own test ({_WHY.get(w, w)})"
        if name == "amf":                               # the renderer tries Quick Sync before AMF: does this PC have one too?
            rec["qsv_here"] = bool(enc._probe(enc._TESTS["qsv"], tries=1)[0])
        if name == "qsv":                               # the renderer falls to AMF when Quick Sync misses its 2-s test (overheat
            rec["amf_here"] = bool(enc._probe(enc._TESTS["amf"], tries=1)[0])   # Ship A review): an AMD card here too?
    except Exception as e:                              # noqa: BLE001
        why = why or f"the test stopped: {type(e).__name__}: {str(e)[:160]}"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    rec.update(ok=not why, why=why, minutes=round((time.time() - t0) / 60, 1),
               cut_s=[min(cut_s), statistics.median(cut_s), max(cut_s)] if cut_s else [],
               render_s=[min(render_s), statistics.median(render_s), max(render_s)] if render_s else [],
               resets_checked=n0 is not None)
    enc.soak_save(name, rec)
    if why:
        return False, (f"SOAK FAILED - {label}: {why}. It stays OFF on this PC (clip cuts and renders on the processor, as before "
                       "11-11); nothing was turned on. Keep the graphics driver up to date (from AMD's / Intel's own website) and run "
                       f"the test again after a driver update: {enc.soak_cmd(name)}")
    val = _env_opt_in(enc, name)
    from studio import netproxy
    netproxy._set_value("YTA_HWENC", val)
    # (overheat Ship A review, 2026-11-12: a pass said "from the next step" even when YTA_NO_NVENC - .env or a Windows variable -
    # keeps every card encoder off: order() = []) say what really happens
    blocked = name not in enc.order()
    pl = lambda n, w: f"{n} {w}" + ("" if n == 1 else "s")
    tail = (f". YTA_HWENC={val} is now in .env, BUT YTA_NO_NVENC is set ({netproxy._where('YTA_NO_NVENC')[1]}) and keeps every card "
            f"encoder off - remove it to use {label}" if blocked and enc.flag("YTA_NO_NVENC") else
            f". YTA_HWENC={val} is now in .env, but {label} is still not used here (gpu_setup.py check / python -m studio.enc says "
            "why)" if blocked else
            f". YTA_HWENC={val} is now in .env: clip cuts, render parts and 3D captures use {label} from the next step (a graphics "
            "driver update turns it off again until the test passes once more; remove the line to turn it off)")
    return True, (f"SOAK PASSED - {label}: {pl(rec['rounds'], 'round')} in {rec['minutes']:g} min ({pl(rec['cuts'], 'clip cut')}, "
                  f"{pl(rec['renders'], 'render part')}), every file decodes completely, no ffmpeg error"
                  + (", no graphics driver reset" if rec["resets_checked"] else "") + tail)


if __name__ == "__main__":
    if sys.argv[1:2] in (["ensure"], ["install"]):
        sys.exit(ensure(force="--force" in sys.argv[2:]))
    if sys.argv[1:2] == ["soak"]:
        a = sys.argv[2:]
        mins = SOAK_MIN
        if "--minutes" in a:
            try:
                mins = float(a[a.index("--minutes") + 1])
            except (IndexError, ValueError):
                sys.exit("usage: gpu_setup.py soak amf|qsv [--minutes N] [--force]")
        nm = next((x.lower() for x in a if x.lower() in ("amf", "qsv")), "")
        if not nm:
            sys.exit("usage: gpu_setup.py soak amf|qsv [--minutes N] [--force]   (amf = an AMD card, qsv = Intel Quick Sync; --force: "
                     "also after a blue screen / driver reset in the last 7 days)")
        passed, line = soak(nm, mins, force="--force" in a)
        print(line, flush=True)
        sys.exit(0 if passed else 2)
    check()
