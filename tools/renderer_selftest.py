"""The renderer repairs itself (studio/renderer.py) - the owner's channel-workflow test, item 6, and the video-time study, item 2
(2026-11-23): an EMPTY node_modules failed every render and nothing said so; the render request failed its check AFTER the voice-over.

Every check uses a FAKE root (a temp folder with copies of package.json + package-lock.json and an empty / missing node_modules),
a fake home (the headless Chrome's cache) and a stubbed npm / node that only record their call and write a few fake files - never
this folder's or the live studio's node_modules: YTA_NO_RENDERER_REPAIR=1 keeps the tool's own folder out of reach, and every
repair this test starts is refused outside its temp folder (or with a real npm).
  1. the checks: empty / missing / half-deleted / whole node_modules, the headless Chrome, a junction (a builder's worktree)
  2. preflight starts the repair in the background (a RENDERER warning, never an error): npm ci --no-audit --no-fund in the fake
     root, never npm install; one repair at a time; the Chrome step (browser ensure) when only the Chrome is missing
  3. a junction / symlink node_modules is NEVER repaired: one line, npm never called, the folder it points to untouched
  4. a failing npm -> the one-line why + the one command (no internet, the antivirus' HTTPS scan + its --use-system-ca retry, npm
     missing, a full disk, files held, files the system refuses - a Mac / Windows -, no lock file and the git command that puts it
     back, another install writing node_modules); the headless Chrome's step with ITS reasons and command (no internet, the
     antivirus + its own --use-system-ca retry, a download that hangs: Google's server + browser ensure, never npm's words); no
     folder of this PC in a line (an OSError's repr() too); never a retry loop; a render still running from a half-deleted
     node_modules is let end before npm ci empties it
  5. the page pipeline: the request's start check (preflight) starts the repair BEFORE the voice-over; s_render WAITS ("waiting:
     installing the renderer") and renders after it; pipeline() ends done, never error; a failed repair stops it with the line
  6. Autopilot: a new video's start check starts the repair (stage script, before the voice-over); the render step waits, then
     requests the render; never an error while it installs; a failure stops the run with the one line, no second try
  7. app.open, app.status start, the studio's watch (no retry of a failure, even one older than RETRY_S), GET /api/version's
     renderer state, the page bar's keys in the 7 languages, the console command, a Mac's npm (the same command), a linked git
     worktree's own folder (never repaired by itself, by hand it is)
  8. the review's round (2026-11-27): the renders npx really starts are seen (Windows / a Mac shim, npx's --prefix line), an npm
     install at work is let end, a cut-off npm ci and a missing .bin shim are no OK, a stale failure gives way, the Chrome-only
     words, the OS lock across a "sleep", the launcher's repair outside the caller's tree, --wait's cap, retry now, npm's folder
     on PATH, the console render's gate - and the Stickman / Viet Documentary / 3D Doc renders' (the Chrome alone never stops a
     3D Doc) -, the server / app.open order, the texts in 7 languages
   python tools/renderer_selftest.py      -> "ALL OK (N checks)" or the failed checks"""
import os, sys, json, shutil, subprocess, tempfile, threading, time, types, contextlib, io

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ["YTA_NO_RENDERER_REPAIR"] = "1"                 # the tool's OWN folder is never repaired from this test
os.environ["YTA_NO_AUTOPILOT"] = "1"                       # no Autopilot loop when app.server is imported
TMP = tempfile.mkdtemp(prefix="rr_selftest_")
os.environ["YTA_AUTOPILOT_DIR"] = os.path.join(TMP, "autopilot")
WIN = os.name == "nt"

from studio import renderer as RR                           # noqa: E402

N = {"ok": 0, "bad": 0}
FAILED = []


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    if not cond:
        FAILED.append(what)
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)
    return cond


def until(cond, s=30.0, step=0.15):
    t0 = time.time()
    while time.time() - t0 < s:
        v = cond()
        if v:
            return v
        time.sleep(step)
    return cond()


def norm(p):
    return os.path.normcase(os.path.abspath(p))


# ------------------------------------------------------------------ the guards: a repair outside the temp folder never runs
_REAL_SPAWN, _REAL_RUN = RR._spawn, RR._run


def _guard(root, tool):
    if not norm(root).startswith(norm(TMP)) or not (tool and norm(tool).startswith(norm(TMP))):
        raise SystemExit(f"FAILED (guard): a repair was about to run outside the test's temp folder ({root}) or with a real "
                         f"npm / node ({tool}) - stopped")


def _spawn_guarded(root, home, why):
    _guard(root, RR.NPM)
    _guard(root, RR.NODE)
    return _REAL_SPAWN(root, home, why)


def _run_guarded(args, cwd, env, timeout, say):
    _guard(cwd, args[0])
    return _REAL_RUN(args, cwd, env, timeout, say)


RR._spawn, RR._run = _spawn_guarded, _run_guarded
_REAL_NPM_BUSY = RR._npm_busy                               # (another npm install on this PC never holds a test repair: section 8
RR._npm_busy = lambda say: False                            #  tries the real one on made-up process lines)

# ------------------------------------------------------------------ the stub npm / node (they record every call)
BIN = os.path.join(TMP, "bin")
os.makedirs(BIN)
CALLS, MODE = os.path.join(BIN, "calls.jsonl"), os.path.join(BIN, "mode.json")
STUB = r'''
import json, os, shutil, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
tool, args = sys.argv[1], sys.argv[2:]
try:
    mode = json.load(open(os.path.join(HERE, "mode.json"), encoding="utf-8"))
except Exception:
    mode = {}
home = os.environ.get("USERPROFILE" if os.name == "nt" else "HOME", "")
rec = {"tool": tool, "args": args, "cwd": os.getcwd(), "node_options": os.environ.get("NODE_OPTIONS", ""), "home": home,
       "t": time.time()}
with open(os.path.join(HERE, "calls.jsonl"), "a", encoding="utf-8") as f:
    f.write(json.dumps(rec) + "\n")

def is_link(p):
    j = getattr(os.path, "isjunction", None)
    return os.path.islink(p) or bool(j and j(p))

def install(cwd):
    nm = os.path.join(cwd, "node_modules")
    if is_link(nm):                                    # (never through a link - even if a bug ever called this stub there)
        print("STUB REFUSED: node_modules is a link"); sys.exit(97)
    lock = json.load(open(os.path.join(cwd, "package-lock.json"), encoding="utf-8"))
    ent = lock["packages"]["node_modules/hyperframes"]
    shutil.rmtree(nm, ignore_errors=True)            # (npm ci empties node_modules first)
    hf = os.path.join(nm, "hyperframes")
    for rel in ("package.json", "dist/cli.js", "bin/hyperframes.mjs"):
        p = os.path.join(hf, *rel.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").write(json.dumps({"name": "hyperframes", "version": ent["version"]}) if rel == "package.json" else "// stub")
    for d in ent.get("dependencies") or {}:
        p = os.path.join(nm, *d.split("/"), "package.json")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").write("{}")
    os.makedirs(os.path.join(nm, ".bin"), exist_ok=True)   # (npm links the bin shims, then writes its hidden lock file LAST)
    for b in (("hyperframes", "hyperframes.cmd") if os.name == "nt" else ("hyperframes",)):
        open(os.path.join(nm, ".bin", b), "w").write("# shim")
    open(os.path.join(nm, ".package-lock.json"), "w").write("{}")

ERR = {
 "net": ["npm error code ENOTFOUND", "npm error syscall getaddrinfo", "npm error errno ENOTFOUND",
         "npm error network request to https://registry.npmjs.org/hyperframes failed, reason: getaddrinfo ENOTFOUND registry.npmjs.org",
         "npm error network This is a problem related to network connectivity."],
 "cert": ["npm error code UNABLE_TO_GET_ISSUER_CERT_LOCALLY", "npm error errno UNABLE_TO_GET_ISSUER_CERT_LOCALLY",
          "npm error request to https://registry.npmjs.org/hyperframes failed, reason: unable to get local issuer certificate"],
 "disk": ["npm error code ENOSPC", "npm error syscall write", "npm error errno -28",
          "npm error nospc ENOSPC: no space left on device, write"],
 "busy": ["npm error code EPERM", "npm error syscall unlink", "npm error errno -4048",
          "npm error [Error: EPERM: operation not permitted, unlink '" + os.path.join(os.getcwd(), "node_modules", "@img",
          "sharp-win32-x64", "lib", "sharp-win32-x64.node") + "']"],
 "eacces": ["npm error code EACCES", "npm error syscall mkdir", "npm error path " + os.path.join(os.getcwd(), "node_modules", "hyperframes"),
            "npm error errno -13", "npm error Error: EACCES: permission denied, mkdir '" + os.path.join(os.getcwd(), "node_modules",
            "hyperframes") + "'", "npm error The operation was rejected by your operating system."],
 "eperm_mkdir": ["npm error code EPERM", "npm error syscall mkdir", "npm error path " + os.path.join(os.getcwd(), "node_modules", "@img"),
                 "npm error errno -4048", "npm error Error: EPERM: operation not permitted, mkdir '" + os.path.join(os.getcwd(),
                 "node_modules", "@img") + "'"],
 "weird": ["npm error code ELIFECYCLE", "npm error Something odd happened in " + os.path.join(os.path.expanduser("~"), "x")],
}
CHROME_ERR = {                                       # `browser ensure`'s own words (its download comes from Google's server)
 "chrome_fail": "the archive could not be unpacked",
 "net": "getaddrinfo ENOTFOUND storage.googleapis.com",
 "cert": "unable to get local issuer certificate",
}
if tool == "npm":
    if args[:1] != ["ci"]:
        print("npm stub: only npm ci may be called, got", args); sys.exit(9)
    time.sleep(float(mode.get("delay") or 0))
    m = mode.get("npm", "ok")
    if m == "ok" or (m == "cert_then_ok" and "--use-system-ca" in rec["node_options"]):
        install(os.getcwd()); print("added 187 packages in 2s"); sys.exit(0)
    for l in ERR.get("cert" if m == "cert_then_ok" else m, ERR["weird"]):
        print(l)
    print("npm error A complete log of this run can be found in: " + os.path.join(os.path.expanduser("~"), "AppData", "npm-cache",
          "_logs", "debug-0.log"))
    sys.exit(1)
if tool == "node":
    if "--use-system-ca" in args and "-e" in args:
        sys.exit(0 if mode.get("system_ca", True) else 9)
    if args[1:3] == ["browser", "ensure"]:
        m = mode.get("node", "ok")
        if m == "hang":                                  # (a download that never ends: the repair's timeout stops it)
            time.sleep(float(mode.get("hang_s") or 120)); sys.exit(0)
        if m in CHROME_ERR or (m == "cert_then_ok" and "--use-system-ca" not in rec["node_options"]):
            print("Failed to download chrome-headless-shell 152.0.7928.2: " + CHROME_ERR.get(m, CHROME_ERR["cert"]))
            if m in ("cert", "cert_then_ok"):
                print("  code: 'UNABLE_TO_GET_ISSUER_CERT_LOCALLY'")
            print()
            print("Point hyperframes at an already-installed Chrome/Chromium instead:")
            print('  export HYPERFRAMES_BROWSER_PATH="C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"')
            print("Then re-run your command. Any Chrome build works for the screenshot capture path.")
            sys.exit(1)
        p = os.path.join(home, ".cache", "hyperframes", "chrome", "chrome-headless-shell", "win64-152.0.7928.2",
                         "chrome-headless-shell-win64", "chrome-headless-shell.exe")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").write("stub")
        print("chrome-headless-shell 152.0.7928.2 is ready"); sys.exit(0)
    print("node stub: unexpected", args); sys.exit(9)
'''
open(os.path.join(BIN, "stub.py"), "w", encoding="utf-8").write(STUB)


def wrapper(name):
    if WIN:
        p = os.path.join(BIN, name + ".cmd")
        open(p, "w", encoding="utf-8").write(f'@"{sys.executable}" "{os.path.join(BIN, "stub.py")}" {name} %*\r\n@exit /b %ERRORLEVEL%\r\n')
    else:
        p = os.path.join(BIN, name)
        open(p, "w", encoding="utf-8").write(f'#!/bin/sh\nexec "{sys.executable}" "{os.path.join(BIN, "stub.py")}" {name} "$@"\n')
        os.chmod(p, 0o755)
    return p


NPM_STUB, NODE_STUB = wrapper("npm"), wrapper("node")
RR.NPM, RR.NODE = NPM_STUB, NODE_STUB


def mode(**m):
    json.dump(m, open(MODE, "w", encoding="utf-8"))


def calls(root=None, tool=None):
    try:
        rows = [json.loads(l) for l in open(CALLS, encoding="utf-8") if l.strip()]
    except OSError:
        rows = []
    return [r for r in rows if (root is None or norm(r["cwd"]) == norm(root)) and (tool is None or r["tool"] == tool)]


# ------------------------------------------------------------------ fake roots and homes
LOCK = json.load(open(os.path.join(ROOT, "package-lock.json"), encoding="utf-8"))
HF = LOCK["packages"]["node_modules/hyperframes"]
DEPS = sorted(HF.get("dependencies") or {})
LINKS = []                                                  # junctions / symlinks made here (unlinked before the temp folder goes)


def home(name, chrome=True):
    h = os.path.join(TMP, "homes", name)
    os.makedirs(h, exist_ok=True)
    if chrome:
        p = os.path.join(h, ".cache", "hyperframes", "chrome", "chrome-headless-shell", "win64-152.0.7928.2",
                         "chrome-headless-shell-win64", "chrome-headless-shell.exe")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").write("x")
    return h


def install_fake(root):
    nm = os.path.join(root, "node_modules")
    for rel in RR.HF_FILES:
        p = os.path.join(nm, "hyperframes", rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").write(json.dumps({"name": "hyperframes", "version": HF["version"]}) if rel == "package.json" else "{}")
    for d in DEPS:
        p = os.path.join(nm, *d.split("/"), "package.json")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").write("{}")
    for b in RR.HF_BINS:                                    # (npm's .bin shims: what `npx --prefix ROOT hyperframes` runs)
        p = os.path.join(nm, ".bin", b)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").write("# shim")
    open(os.path.join(nm, RR.NPM_DONE), "w").write("{}")   # (npm's hidden lock file: a whole install writes it last)


def fake_root(name, nm="empty", lock=True):
    r = os.path.join(TMP, "roots", name)
    os.makedirs(r)
    shutil.copy(os.path.join(ROOT, "package.json"), r)
    if lock:
        shutil.copy(os.path.join(ROOT, "package-lock.json"), r)
    if nm == "empty":
        os.makedirs(os.path.join(r, "node_modules"))
    elif nm == "whole":
        install_fake(r)
    return r


def link(at, target):
    """a directory junction (Windows - what the builder's worktrees have) / a symlink (Mac / Linux)"""
    if WIN:
        subprocess.run(["cmd", "/c", "mklink", "/J", at, target], capture_output=True, check=True)
    else:
        os.symlink(target, at, target_is_directory=True)
    LINKS.append(at)
    return at


def use(root, h):
    RR.ROOT, RR.HOME = root, h


def settle(root, s=90.0):
    """this root's background repair has ended"""
    return until(lambda: RR.status(root)["state"] != "running", s)


HOME_OK, HOME_NOCHROME = home("with_chrome"), home("no_chrome", chrome=False)
REAL_ROOTS = {norm(ROOT), norm(os.path.join(os.path.expanduser("~"), "Documents", "AutoBRoll"))}
OWN_DIR = os.path.isdir(os.path.join(ROOT, ".renderer"))   # (a real repair of this folder made it before: it stays as it was)
print(f"fake roots, homes and the stub npm / node under {TMP}")

try:
    # ================================================================ 1. the checks
    print("1. the checks")
    e1, m1, w1 = fake_root("empty"), fake_root("missing", nm="none"), fake_root("whole", nm="whole")
    ok(not RR.hf_ok(e1) and RR.missing(e1, HOME_OK) == ["hyperframes"], "an EMPTY node_modules = HyperFrames missing (the owner's PC)")
    ok(not RR.hf_ok(m1) and RR.missing(m1, HOME_OK) == ["hyperframes"], "no node_modules at all = HyperFrames missing")
    ok(RR.hf_ok(w1) and RR.missing(w1, HOME_OK) == [] and RR.status(w1, HOME_OK)["state"] == "ok"
       and HF["version"] in RR.status(w1, HOME_OK)["line"], f"a whole one = OK, the lock file's version named ({RR.status(w1, HOME_OK)['line']})")
    h1 = fake_root("half", nm="whole")
    shutil.rmtree(os.path.join(h1, "node_modules", "puppeteer-core"))
    ok(not RR.hf_ok(h1), "a half-deleted node_modules (one of HyperFrames' own dependencies gone) = missing too")
    ok(RR.missing(w1, HOME_NOCHROME) == ["chrome"] and "headless Chrome" in RR.status(w1, HOME_NOCHROME)["line"],
       "no headless Chrome in the home's cache = the Chrome missing")
    ok(RR.status(e1, HOME_OK)["state"] == "missing" and not calls(e1), "status() only reads: nothing started")
    tgt = os.path.join(TMP, "link_target_whole")
    install_fake(tgt)
    l1 = fake_root("linked_ok", nm="none")
    link(os.path.join(l1, "node_modules"), os.path.join(tgt, "node_modules"))
    ok(RR.is_link(os.path.join(l1, "node_modules")) and RR.link_problem(l1) == "node_modules",
       "a junction node_modules is seen as a link (a reparse point)" if WIN else "a symlink node_modules is seen as a link")
    ok(RR.status(l1, HOME_OK)["state"] == "ok", "a link to a WORKING renderer = OK (a builder's worktree renders)")
    ok(not RR.is_link(os.path.join(e1, "node_modules")) and not RR.link_problem(e1), "a plain folder is no link (members)")

    # ================================================================ 2. preflight starts the repair in the background
    print("2. preflight starts the repair (npm ci from the lock file, in the background)")
    from studio import preflight as PF
    keep = {k: getattr(PF, k) for k in ("python_problem", "torch_problem", "gpu_problem", "gpu_leftovers")}
    PF.python_problem, PF.torch_problem = (lambda *a, **k: ([], [])), (lambda *a, **k: None)
    PF.gpu_problem, PF.gpu_leftovers = (lambda *a, **k: None), (lambda *a, **k: None)
    p2 = fake_root("preflight")
    use(p2, HOME_OK)
    mode(npm="ok", delay=2.5)
    real_ensure, seen_rr = RR.ensure, []

    def ensure_rec(*a, **k):                                # (what preflight's renderer check got, and how long it took)
        t0_ = time.time()
        st_ = real_ensure(*a, **k)
        seen_rr.append((st_["state"], time.time() - t0_))
        return st_
    RR.ensure = ensure_rec
    try:
        e, w = PF.run()
    finally:
        RR.ensure = real_ensure
        for k, v in keep.items():
            setattr(PF, k, v)
    rl = [x for x in w if x.startswith("RENDERER:")]
    ok(len(rl) == 1 and ("installing the renderer (" + RR.ABOUT + ")") in rl[0] and RR.CMD in rl[0] and not any("RENDERER" in x for x in e)
       and not any("HyperFrames is not installed" in x for x in e),
       f"preflight: an empty node_modules = ONE warning 'installing the renderer ({RR.ABOUT})', not an error ({(rl or ['-'])[0][:110]}...)")
    ok(len(seen_rr) == 1 and seen_rr[0][0] == "running" and seen_rr[0][1] < 2.5,
       f"the repair runs in the background: preflight's renderer check started it and went on at once ({seen_rr})")
    ok(until(lambda: calls(p2, "npm"), 20), "the stub npm was called in the fake root")
    c = calls(p2, "npm")
    ok(bool(c) and c[0]["args"] == ["ci", "--no-audit", "--no-fund"], f"the exact repair command: npm ci --no-audit --no-fund ({c[:1] and c[0]['args']})")
    ok(not any(x["args"][:1] in (["install"], ["i"], ["update"]) for x in calls()), "never a plain npm install / update")
    for _ in range(3):
        RR.ensure(p2, why="again", retry=True)              # a 2nd, 3rd check while it runs: never a 2nd repair
        PF.renderer_lines(p2)
    ok(settle(p2) and RR.status(p2)["state"] == "ok", "it ends by itself: the renderer is back (state ok)")
    ok(len(calls(p2, "npm")) == 1, f"one repair at a time: npm ran once for 4 checks ({len(calls(p2, 'npm'))})")
    st2 = RR._read(RR._paths(p2)[0])
    ok(st2.get("state") == "done" and not os.path.exists(RR._paths(p2)[1]) and "npm ci" in open(RR._paths(p2)[2], encoding="utf-8").read(),
       "its state says done, its lock is gone, its log has the npm ci lines (.renderer/)")
    ok(PF.renderer_lines(p2) == ([], []), "preflight after it: nothing to say")
    # only the Chrome missing: the Chrome step alone (node_modules never touched)
    c2 = fake_root("chrome_only", nm="whole")
    hc = home("chrome_later", chrome=False)
    use(c2, hc)
    mode(npm="ok")
    marker = os.path.join(c2, "node_modules", "hyperframes", "dist", "cli.js")
    mt = os.path.getmtime(marker)
    st = RR.ensure(c2, hc, why="test", retry=True)
    ok(st["state"] == "running" and st["what"] == ["chrome"], "only the headless Chrome missing: a repair for the Chrome alone")
    ok(settle(c2) and RR.status(c2, hc)["state"] == "ok" and RR.chrome_ok(hc), "the Chrome is back (hyperframes browser ensure)")
    nc = calls(c2, "node")
    ok(not calls(c2, "npm") and any(x["args"][1:3] == ["browser", "ensure"] and norm(x["home"]) == norm(hc) for x in nc)
       and os.path.getmtime(marker) == mt, "node hyperframes.mjs browser ensure ran (into that home), npm never - node_modules untouched")

    # ================================================================ 3. a junction is never repaired
    print("3. a junction / symlink node_modules is never repaired")
    tgt3 = os.path.join(TMP, "link_target_empty", "node_modules")
    os.makedirs(tgt3)
    open(os.path.join(tgt3, "keep.txt"), "w").write("the folder the link points to (the live studio's renderer on a builder PC)")
    j3 = fake_root("junction", nm="none")
    link(os.path.join(j3, "node_modules"), tgt3)
    use(j3, HOME_OK)
    mode(npm="ok")
    n0 = len(calls())
    st = RR.ensure(j3, why="test", retry=True)
    ok(st["state"] == "link" and "never repaired through a link" in st["line"] and "\n" not in st["line"],
       f"its check: ONE line, never repaired through a link ({st['line'][:120]}...)")
    ok(RR.start(j3, why="test") is False, "start() refuses it")
    with contextlib.redirect_stdout(io.StringIO()):
        st = RR.repair(j3, why="by hand")
    ok(st["state"] == "link", "a repair by hand refuses it too")
    e3, w3 = PF.renderer_lines(j3)
    ok(len(e3) == 1 and "link" in e3[0] and not w3, "preflight: the one line under ERRORS (its renderer is truly missing)")
    with contextlib.redirect_stdout(io.StringIO()):
        wl = RR.wait(j3, poll=0.2)
    ok(bool(wl) and "link" in wl, "a render's wait returns that line at once")
    time.sleep(1.0)
    ok(len(calls()) == n0, "npm / node were NEVER called for it")
    ok(os.path.isfile(os.path.join(tgt3, "keep.txt")) and RR.is_link(os.path.join(j3, "node_modules")),
       "the folder it points to is untouched (its file still there), the link itself too")
    k3 = fake_root("inner_link", nm="empty")
    tgt3b = os.path.join(TMP, "inner_target")
    os.makedirs(tgt3b)
    link(os.path.join(k3, "node_modules", "hyperframes"), tgt3b)
    ok(RR.link_problem(k3) == "node_modules/hyperframes" and RR.ensure(k3, why="test", retry=True)["state"] == "link"
       and not calls(k3), "node_modules/hyperframes as a link (an npm link'd copy): never repaired either")

    # ================================================================ 4. a failing npm -> the one-line why + the command
    print("4. a failing repair: the one-line why with the one command - never a loop")
    HOMEDIR = os.path.expanduser("~")

    def private_ok(ln, *roots):
        """no folder of this PC in the line - as written, as an OSError's repr() writes it (doubled backslashes), with slashes"""
        low = (ln or "").lower()
        return not any(f.lower() in low for p in (HOMEDIR,) + roots for f in {p, p.replace("\\", "\\\\"), p.replace("\\", "/")})

    def failing(name, nmode, code, words, cmd=RR.CMD, bad=(), **extra):
        r = fake_root(name)
        use(r, HOME_OK)
        mode(npm=nmode, **extra)
        with contextlib.redirect_stdout(io.StringIO()):
            st = RR.repair(r, why="test")
        ln = st.get("line") or ""
        ok(st["state"] == "failed" and st.get("code") == code and all(w in ln for w in words) and cmd in ln and "\n" not in ln
           and st.get("cmd") == cmd and not any(b in ln for b in bad) and private_ok(ln, r),
           f"{name}: {ln}")
        return r, st

    rn, _ = failing("no_internet", "net", "net", ["no internet", "registry.npmjs.org"])
    failing("antivirus", "cert", "cert", ["secure connection", "antivirus", "Avast"], system_ca=False)
    ok(len(calls(os.path.join(TMP, "roots", "antivirus"), "npm")) == 1, "  (a Node.js without --use-system-ca: one try, then the line)")
    rd, _ = failing("disk_full", "disk", "disk", ["the disk is full", "1.5 GB"])
    if WIN:                                                 # (a Windows EPERM while npm deletes a file = held; a Mac's = "perm")
        rb, stb = failing("files_held", "busy", "busy", ["refused the renderer's files", "EPERM", "close it"])
    else:
        rb, stb = failing("files_held", "busy", "perm", ["refused", "EPERM"], cmd=RR.CHOWN_CMD, bad=("close it",))
    ok("<tool folder>" in stb["line"], "  the folder in npm's error is written <tool folder> (no user name in the line)")
    failing("odd_error", "weird", "other", ["npm stopped", "Something odd happened"])
    # files the SYSTEM refuses are no file a render holds (2026-11-23 review): EACCES / EPERM -> their own reason and fix, never
    # "close it (or restart the PC)" - a node_modules a `sudo npm` made root's on a Mac, Windows' Controlled folder access
    failing("eacces", "eacces", "perm", ["refused", "EACCES"], cmd=RR._why("perm")[2], bad=("close it", "restart the PC"))
    if WIN:
        failing("eperm_mkdir", "eperm_mkdir", "perm", ["Windows refused", "Controlled folder access", "EPERM"],
                bad=("close it", "restart the PC"))
    T_EACCES = ("npm error code EACCES\nnpm error syscall mkdir\nnpm error path /Users/member/AutoBRoll/node_modules/hyperframes\n"
                "npm error errno -13\nnpm error Error: EACCES: permission denied, mkdir '/Users/member/AutoBRoll/node_modules/hyperframes'")
    T_UNLINK = ("npm error code EPERM\nnpm error syscall unlink\nnpm error errno -4048\n"
                "npm error Error: EPERM: operation not permitted, unlink 'node_modules/@img/sharp/lib/sharp.node'")
    T_EBUSY = "npm error code EBUSY\nnpm error syscall rmdir\nnpm error Error: EBUSY: resource busy or locked, rmdir 'node_modules/x'"
    win_codes = [RR.classify(t_)[0] for t_ in (T_EACCES, T_UNLINK, T_EBUSY)]
    saved_win = RR.WIN
    RR.WIN = False                                         # (a Mac's words only - pure calls, never a repair with it flipped)
    try:
        mac_codes = [RR.classify(t_)[0] for t_ in (T_EACCES, T_UNLINK, T_EBUSY)]
        mac_line, mac_cmd = RR.fail_line("perm", RR.classify(T_EACCES)[1]), RR._why("perm")[2]
    finally:
        RR.WIN = saved_win
    ok(mac_codes == ["perm", "perm", "busy"] and mac_cmd == RR.CHOWN_CMD and RR.CHOWN_CMD in mac_line and "close it" not in mac_line
       and "sudo npm" in mac_line, f"a Mac: EACCES / EPERM = files of another user (a `sudo npm`) - {mac_line}")
    ok(win_codes == (["perm", "busy", "busy"] if WIN else ["perm", "perm", "busy"]),
       f"  EBUSY stays 'held'; a Windows EPERM while npm deletes a file too (a render holds it): {win_codes}")
    # an OSError's own text (repr() doubles the backslashes) never carries this PC's folders either (2026-11-23 review)
    eo = PermissionError(13, "Access is denied", os.path.join(rb, ".renderer", "repair.log"))
    ok(private_ok(RR._scrub(eo, rb), rb) and private_ok(RR._scrub(str(eo).replace("\\\\", "/"), rb), rb)
       and not private_ok(str(eo), rb), f"_scrub: an OSError's repr() form and the slash form too ({RR._scrub(eo, rb)})")
    so = fake_root("start_oserror")
    use(so, HOME_OK)

    def spawn_refused(root_, home_, why_):
        raise PermissionError(13, "Access is denied", os.path.join(root_, ".renderer", "repair.log"))
    RR._spawn = spawn_refused
    try:
        started = RR.start(so, why="test")
    finally:
        RR._spawn = _spawn_guarded
    st = RR.status(so)
    ok(started is False and st["state"] == "failed" and st.get("code") == "start" and "Access is denied (repair.log)" in st["line"]
       and private_ok(st["line"], so) and "\\\\" not in st["line"],
       f"the repair could not start (an OSError): its words + the file's name, never its folder ({st['line']})")
    co = fake_root("catchall_oserror")
    use(co, HOME_OK)
    real_which = RR._which_npm

    def which_refused():
        raise PermissionError(13, "Access is denied", os.path.join(HOMEDIR, "AppData", "Roaming", "npm"))
    RR._which_npm = which_refused
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            st = RR.repair(co, why="test")
    finally:
        RR._which_npm = real_which
    ok(st["state"] == "failed" and "Access is denied (npm)" in st["line"] and private_ok(st["line"], co) and not calls(co),
       f"  ...and an OSError inside the repair (its catch-all): {st['line']}")
    # the antivirus' HTTPS scan, with a Node.js that reads the PC's own certificates: once more with them -> repaired
    av = fake_root("antivirus_retry")
    use(av, HOME_OK)
    mode(npm="cert_then_ok", system_ca=True)
    with contextlib.redirect_stdout(io.StringIO()):
        st = RR.repair(av, why="test")
    cv = calls(av, "npm")
    ok(st["state"] == "ok" and len(cv) == 2 and "--use-system-ca" not in cv[0]["node_options"] and "--use-system-ca" in cv[1]["node_options"],
       "an antivirus' HTTPS scan (Avast): the same npm ci once more with this PC's own certificates (--use-system-ca) - repaired")
    # npm missing
    nm4 = fake_root("npm_missing")
    use(nm4, HOME_OK)
    RR.NPM = os.path.join(BIN, "no_such_npm.cmd" if WIN else "no_such_npm")
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            st = RR.repair(nm4, why="test")
    finally:
        RR.NPM = NPM_STUB
    ok(st["state"] == "failed" and st["code"] == "npm" and "npm is missing" in st["line"] and RR.NODE_INSTALL in st["line"],
       f"npm missing: {st['line']}")
    # a full disk seen BEFORE npm runs: node_modules is never emptied for an install that cannot fit
    df = fake_root("disk_before", nm="none")
    open(os.path.join(df, "keep.txt"), "w").write("x")
    use(df, HOME_OK)
    mode(npm="ok")
    need = RR.NEED_GB
    RR.NEED_GB = 1e9
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            st = RR.repair(df, why="test")
    finally:
        RR.NEED_GB = need
    ok(st["state"] == "failed" and st["code"] == "disk" and "GB free" in st["line"] and not calls(df),
       "too little free space: said before npm runs (npm never called)")
    # no lock file: npm ci cannot install from it
    nl = fake_root("no_lock", lock=False)
    use(nl, HOME_OK)
    with contextlib.redirect_stdout(io.StringIO()):
        st = RR.repair(nl, why="test")
    ok(st["state"] == "failed" and st["code"] == "lock" and "lacks a file npm ci installs from (package-lock.json)" in st["line"]
       and RR.LOCK_CMD in st["line"] and st.get("cmd") == RR.LOCK_CMD and "autoupdate" not in st["line"] and not calls(nl),
       f"no package-lock.json: said with the git command that puts it back (the update never does), never a plain npm install "
       f"instead ({st['line'].split('could not be installed: ', 1)[-1]})")
    # another install writing node_modules right now (setup's npm install, npm ci by hand): never a 2nd npm beside it
    qs = RR.QUIET_S, RR.QUIET_MAX
    RR.QUIET_S, RR.QUIET_MAX = 1.5, 6.0
    try:
        oi = fake_root("other_install")
        use(oi, HOME_OK)
        mode(npm="ok")

        def writer():                                       # an install at work: the renderer's files appear over ~3 s
            for d in DEPS:
                p_ = os.path.join(oi, "node_modules", *d.split("/"), "package.json")
                os.makedirs(os.path.dirname(p_), exist_ok=True)
                open(p_, "w").write("{}")
                time.sleep(0.15)
            install_fake(oi)
        tw = threading.Thread(target=writer)
        tw.start()
        time.sleep(0.4)
        with contextlib.redirect_stdout(io.StringIO()) as so:
            st = RR.repair(oi, why="test")
        tw.join()
        ok(st["state"] == "ok" and not calls(oi, "npm") and "its end is waited for" in so.getvalue(),
           "another install writing node_modules right now: its end is waited for - it put HyperFrames back, npm never ran beside it")
        oi2 = fake_root("other_install_forever")
        use(oi2, HOME_OK)
        halt = threading.Event()

        def toucher():
            while not halt.is_set():
                open(os.path.join(oi2, "node_modules", "busy.txt"), "w").write(str(time.time()))
                time.sleep(0.3)
        tt = threading.Thread(target=toucher)
        tt.start()
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                st = RR.repair(oi2, why="test")
        finally:
            halt.set()
            tt.join()
        ok(st["state"] == "failed" and st["code"] == "install" and "another install" in st["line"] and RR.CMD in st["line"]
           and not calls(oi2), f"...one that never stops writing: {st['line']}")
    finally:
        RR.QUIET_S, RR.QUIET_MAX = qs
    # a half-deleted node_modules that a render still runs from: npm ci (it empties the folder) waits for that render's end
    hr = fake_root("half_render", nm="whole")
    shutil.rmtree(os.path.join(hr, "node_modules", "puppeteer-core"))
    node = shutil.which("node")
    if not node:
        print("  skip  no node on this PC's PATH: the running-render wait is not tried here")
    else:
        use(hr, HOME_OK)
        mode(npm="ok")
        rp, qs = RR.RENDER_POLL, RR.QUIET_S
        RR.RENDER_POLL, RR.QUIET_S = 1, 0                  # (this fake folder was just written: no install-at-work wait here)
        cli = os.path.join(hr, "node_modules", "hyperframes", "dist", "cli.js")
        pr = subprocess.Popen([node, "-e", "setTimeout(() => {}, 300000)", cli, "render", "-o", "part.mp4"],   # (a render that
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)                         #  ends when told)
        said, res = [], []
        rt = threading.Thread(target=lambda: res.append(RR.repair(hr, why="test", say=said.append)), daemon=True)
        try:
            seen_run = until(lambda: RR.renders_running(hr), 60, 0.5)
            if seen_run:
                rt.start()
            waits = bool(seen_run) and until(lambda: any("a render still runs from this node_modules" in s_ for s_ in said), 90, 0.3)
            held = waits and not calls(hr, "npm") and rt.is_alive()
            time.sleep(2 if held else 0)
            held = held and not calls(hr, "npm") and rt.is_alive()          # (still holding a few seconds later)
        finally:
            pr.kill()
            pr.wait(30)
            t_end = time.time()
            if rt.is_alive() or seen_run:
                rt.join(180)
            RR.RENDER_POLL, RR.QUIET_S = rp, qs
        c = calls(hr, "npm")
        ok(seen_run == 1 and held and res and res[0]["state"] == "ok" and len(c) == 1 and c[0]["t"] >= t_end - 1.0,
           f"a half-deleted node_modules a render still runs from: npm ci WAITS while that render runs (it empties the folder), "
           f"then runs once it ended (seen {seen_run}, held {held}, {res and res[0]['state']}, npm {len(c)})")
        ok(RR.renders_running(e1) == 0, "  (a render from another folder never holds a repair here)")
    # the Chrome download fails
    cf = fake_root("chrome_fails", nm="whole")
    hcf = home("chrome_fails", chrome=False)
    use(cf, hcf)
    mode(npm="ok", node="chrome_fail")
    with contextlib.redirect_stdout(io.StringIO()):
        st = RR.repair(cf, hcf, why="test")
    ok(st["state"] == "failed" and st["code"] == "chrome" and RR.CHROME_CMD in st["line"] and st.get("cmd") == RR.CHROME_CMD
       and "the archive could not be unpacked" in st["line"] and "re-run your command" not in st["line"],
       f"the Chrome's download fails: {st['line']}")
    # the Chrome step's OWN reasons (2026-11-23 review): `browser ensure` downloads it from Google's server - never npm's words,
    # registry.npmjs.org or npm ci (npm ci never brings the Chrome), on the line, status()'s and the page's command

    def chrome_failing(name, nmode, code, words, **extra):
        r = fake_root(name, nm="whole")
        h = home(name, chrome=False)
        use(r, h)
        mode(npm="ok", node=nmode, **extra)
        with contextlib.redirect_stdout(io.StringIO()):
            st_ = RR.repair(r, h, why="test")
        ln = st_.get("line") or ""
        ok(st_["state"] == "failed" and st_.get("code") == code and all(w in ln for w in words) and RR.CHROME_CMD in ln
           and st_.get("cmd") == RR.CHROME_CMD and RR.public(r, h).get("cmd") == RR.CHROME_CMD and "registry.npmjs.org" not in ln
           and "npm ci" not in ln and "npm did not" not in ln and "\n" not in ln and private_ok(ln, r) and not calls(r, "npm"),
           f"the Chrome step, {name}: {ln}")
        return r, h, st_

    chrome_failing("chrome_no_internet", "net", "net", ["no internet", "headless Chrome", "Google's server", RR.CHROME_HOST])
    rc_, hc_, _ = chrome_failing("chrome_antivirus", "cert", "cert", ["secure connection", "Google's server", "antivirus"],
                                 system_ca=False)
    ok(len([x for x in calls(rc_, "node") if x["args"][1:3] == ["browser", "ensure"]]) == 1,
       "  (a Node.js without --use-system-ca: one try, then the line)")
    bt = RR.BROWSER_TIMEOUT
    RR.BROWSER_TIMEOUT = 4
    t_h = time.time()
    try:
        rh_, _h, _ = chrome_failing("chrome_hangs", "hang", "timeout", ["headless Chrome", "did not finish"], hang_s=90)
    finally:
        RR.BROWSER_TIMEOUT = bt
    ok(time.time() - t_h < 60, f"  (a download that hangs is stopped at its timeout: {time.time() - t_h:.0f} s)")
    ca2 = fake_root("chrome_antivirus_retry", nm="whole")
    hca2 = home("chrome_antivirus_retry", chrome=False)
    use(ca2, hca2)
    mode(npm="ok", node="cert_then_ok", system_ca=True)
    with contextlib.redirect_stdout(io.StringIO()):
        st = RR.repair(ca2, hca2, why="test")
    be = [x for x in calls(ca2, "node") if x["args"][1:3] == ["browser", "ensure"]]
    ok(st["state"] == "ok" and RR.chrome_ok(hca2) and len(be) == 2 and "--use-system-ca" not in be[0]["node_options"]
       and "--use-system-ca" in be[1]["node_options"],
       "the Chrome's download behind an antivirus' HTTPS scan: browser ensure once more with this PC's own certificates - repaired")
    # an antivirus PC with BOTH missing (the review's case): npm ci rescued with --use-system-ca, the Chrome then downloads with it
    both = fake_root("both_antivirus")
    hb = home("both_antivirus", chrome=False)
    use(both, hb)
    mode(npm="cert_then_ok", node="cert_then_ok", system_ca=True)
    with contextlib.redirect_stdout(io.StringIO()):
        st = RR.repair(both, hb, why="test")
    nb = calls(both, "npm")
    be = [x for x in calls(both, "node") if x["args"][1:3] == ["browser", "ensure"]]
    ok(st["state"] == "ok" and len(nb) == 2 and "--use-system-ca" in nb[1]["node_options"] and len(be) == 1
       and "--use-system-ca" in be[0]["node_options"],
       f"both missing behind an antivirus: npm ci rescued with --use-system-ca, the Chrome downloaded with it at once ({st['line'][:60]})")
    # never a loop: the studio's own check never tries a failure again; a point of need only after RETRY_S, once. (Its own failure,
    # made right here: the earlier ones are minutes old on a loaded PC - past RETRY_S already.)
    rn = fake_root("no_internet_loop")
    use(rn, HOME_OK)
    mode(npm="net")
    with contextlib.redirect_stdout(io.StringIO()):
        RR.repair(rn, why="test")
    mode(npm="ok")
    n0 = len(calls(rn, "npm"))
    for _ in range(3):
        RR.ensure(rn, why="studio")
    ok(RR.status(rn)["state"] == "failed" and len(calls(rn, "npm")) == n0, "the studio's own check never tries a failed repair again")
    RR.ensure(rn, why="render", retry=True)
    time.sleep(0.5)
    ok(RR.status(rn)["state"] == "failed" and len(calls(rn, "npm")) == n0, f"a point of need right after it (< {RR.RETRY_S} s): no new try")
    with contextlib.redirect_stdout(io.StringIO()):
        wl = RR.wait(rn, poll=0.2)
    ok(bool(wl) and "no internet" in wl and len(calls(rn, "npm")) == n0, "a render's wait on a fresh failure: the line at once, no new try")
    sp = RR._paths(rn)[0]
    s = RR._read(sp)
    s["ended"] = time.time() - RR.RETRY_S - 5
    json.dump(s, open(sp, "w", encoding="utf-8"))
    st = RR.ensure(rn, why="new video", retry=True)
    ok(st["state"] == "running" and settle(rn) and RR.status(rn)["state"] == "ok" and len(calls(rn, "npm")) == n0 + 1,
       f"{RR.RETRY_S} s later a new video tries it once more (the internet is back: repaired)")

    # ================================================================ 5. the page pipeline
    print("5. the page pipeline: the start check before the voice-over, the render waits, never an error")
    from app import jobs
    PROJ = os.path.join(TMP, "projects")
    os.makedirs(PROJ)
    jobs.PROJ = PROJ
    NPX = []

    class FakeRender:                                       # npx hyperframes render: records the call, writes the part
        def __init__(self, args, cwd=None, **kw):
            NPX.append({"args": list(args), "t": time.time(), "state": RR.status()["state"]})
            out = args[args.index("-o") + 1]
            os.makedirs(os.path.dirname(out), exist_ok=True)
            open(out, "wb").write(b"\0" * 64)
            self.pid, self.returncode = 0, 0

        def poll(self):
            return 0

    shim = types.SimpleNamespace(**{k: getattr(subprocess, k) for k in dir(subprocess) if not k.startswith("__")})
    shim.Popen = FakeRender
    real_sub, real_voice_stop, real_pf_run, real_s_voice = jobs.subprocess, jobs._voice_stop, PF.run, jobs.s_voice
    jobs.subprocess, jobs._voice_stop = shim, (lambda *a, **k: None)
    PF.run = lambda: PF.renderer_lines()                    # (the request's start check = preflight; here only its renderer part)

    def job(slug, pending=("render",)):
        j = {"id": slug[-8:], "slug": slug, "title": "Renderer test", "created": time.time(), "status": "queued", "stage": "upload",
             "options": {"runner": "page", "auto_approve": True}, "parts": 1,
             "stages": {k: {"label": l, "status": "pending" if k in pending else "done", "pct": 0, "detail": ""} for k, l in jobs.STAGES}}
        os.makedirs(os.path.join(PROJ, f"{slug}_p1", "hf"), exist_ok=True)
        os.makedirs(os.path.join(PROJ, slug), exist_ok=True)
        jobs.JOBS[j["id"]] = j
        jobs.RT[j["id"]] = {"review": threading.Event()}
        return j

    try:
        r5 = fake_root("pipeline")
        use(r5, HOME_OK)
        mode(npm="ok", delay=3.0)
        j = job("rr-render-0001")
        seen = []
        th_ = threading.Thread(target=lambda: seen.append(jobs.s_render(j) or "returned"), daemon=True)
        th_.start()
        ok(until(lambda: j["stages"]["render"].get("detail") == RR.WAITING, 15),
           f"s_render: the render WAITS - its detail says \"{RR.WAITING}\"")
        ok(j["status"] != "error" and not NPX, "no render ran while the renderer is being installed, the job is not in error")
        th_.join(60)
        ok(seen == ["returned"] and len(NPX) == 1 and NPX[0]["state"] == "ok", "then it renders by itself once the renderer is back")
        ok(os.path.isfile(os.path.join(PROJ, "rr-render-0001_p1", "out", "part.mp4")) and j["stages"]["render"]["pct"] == 100,
           "the part is rendered, the stage at 100 %")
        lg = open(os.path.join(PROJ, "rr-render-0001", "job.log"), encoding="utf-8").read()
        ok("waiting: installing the renderer" in lg and "the renderer is back" in lg, "job.log says it waited and went on")
        # pipeline(): the start check starts the repair BEFORE the voice-over; the job ends done, never error
        r5b = fake_root("pipeline_full")
        use(r5b, HOME_OK)
        mode(npm="ok", delay=2.0)
        at_voice = []

        def voice(jj):
            at_voice.append((RR.status(r5b)["state"], time.time()))
        jobs.s_voice = voice
        j2 = job("rr-pipe-00002", pending=("upload", "render"))
        NPX.clear()
        jobs.pipeline(j2)
        ok(at_voice and at_voice[0][0] == "running",
           "the request's start check (before the voice-over) started the repair: it runs WHILE the voice-over is made")
        ok(j2["status"] == "done" and not j2.get("error") and len(NPX) == 1 and NPX[0]["state"] == "ok",
           f"pipeline(): the render waited, then rendered - the job is DONE, never error ({j2['status']}: {j2.get('error')})")
        ok(len(calls(r5b, "npm")) == 1, "one repair for the whole job (its start check and its render step)")
        # a failed repair stops the job with its one line
        r5c = fake_root("pipeline_fails")
        use(r5c, HOME_OK)
        mode(npm="net", delay=1.0)
        j3 = job("rr-pipe-00003")
        NPX.clear()
        jobs.pipeline(j3)
        ok(j3["status"] == "error" and "no internet" in (j3.get("error") or "") and RR.CMD in j3["error"] and "\n" not in j3["error"]
           and not NPX, f"a failed repair stops the job with ITS line, nothing rendered ({(j3.get('error') or '')[:100]}...)")
        ok(len(calls(r5c, "npm")) == 1, "one try - its start check's - never a loop")
    finally:
        jobs.subprocess, jobs._voice_stop, PF.run, jobs.s_voice = real_sub, real_voice_stop, real_pf_run, real_s_voice

    # ================================================================ 6. Autopilot
    print("6. Autopilot: the start check, the render step waits, a failure stops the run")
    from studio import autopilot as AP, scripter as SC
    AP.PROJ = PROJ
    os.makedirs(AP.RUNS, exist_ok=True)
    AP._w(AP.STATE, {"channel": {"name": "Test channel", "cid": "UC" + "r" * 22}, "style": "documentary", "voice": "v1",
                     "render": "page", "kind": "long", "on": True})
    r6 = fake_root("autopilot_start")
    use(r6, HOME_OK)
    mode(npm="ok", delay=1.5)
    st6 = AP.state()
    r = AP._new_run(st6, {"subject": "Why superyachts cross oceans in winter"}, {"rows": []}, [])
    ok(r["stage"] == "script" and RR.status(r6)["state"] == "running",
       "a new video's start check: the repair starts with the run (stage script - long before its voice-over)")
    ok(any("installed in the background now" in (l.get("msg") if isinstance(l, dict) else str(l)) for l in (r.get("log") or [])),
       "the run's log says so")
    settle(r6)
    TOV = []
    real_tov = SC.to_video

    def to_video(sid, style, title=None):
        TOV.append({"sid": sid, "style": style, "t": time.time(), "state": RR.status()["state"]})
        slug = "rr-ap-%04d" % len(TOV)
        return {"id": "ap%06d" % len(TOV), "slug": slug, "title": title, "options": {"style": style}, "status": "waiting",
                "stage": "upload", "created": time.time(),
                "stages": {k: {"label": l, "status": "pending", "pct": 0, "detail": ""} for k, l in jobs.STAGES}}
    SC.to_video = to_video
    try:
        def run_at_render(rid):
            rr = {"id": rid, "created": time.time(), "day": AP._today(), "stage": "render", "idea": {"subject": "x"},
                  "style": "documentary", "voice": "v1", "render": "page", "kind": "long", "sid": "fake-sid",
                  "kit": {"title": "Why superyachts cross oceans"}, "sfx": True}
            return AP.run_put(rr)

        r6b = fake_root("autopilot_render")
        use(r6b, HOME_OK)
        mode(npm="ok", delay=3.0)
        run = run_at_render("11230001-rr-wait")
        run = AP._step(run, False, in_server=False)
        ok(run["stage"] == "render" and run.get("detail") == RR.WAITING and not run.get("slug") and not TOV,
           f"the render step WAITS: \"{run.get('detail')}\" - no render requested yet, never an error")
        run = AP._step(run, False, in_server=False)
        ok(run["stage"] == "render" and not TOV, "the next step while it installs: still waiting")
        settle(r6b)
        run = AP._step(run, False, in_server=False)
        ok(run["stage"] == "render" and run.get("slug") and len(TOV) == 1 and TOV[0]["state"] == "ok" and "renderer_wait" not in run,
           "once the renderer is back the same step requests the render by itself")
        ok(not any(x.get("stage") == "error" for x in AP.runs()), "no run went to error")
        ok(len(calls(r6b, "npm")) == 1, "one repair")
        # a failure while it waits: the run stops with the one line, no second try
        r6c = fake_root("autopilot_fails")
        use(r6c, HOME_OK)
        mode(npm="net", delay=1.0)
        TOV.clear()
        run = run_at_render("11230002-rr-fail")
        run = AP._step(run, False, in_server=False)
        ok(run["stage"] == "render" and run.get("detail") == RR.WAITING, "it waits for the repair first")
        settle(r6c)
        run = AP._step(run, False, in_server=False)
        ok(run["stage"] == "error" and "no internet" in (run.get("error") or "") and RR.CMD in run["error"] and not TOV,
           f"the repair failed: the run stops with its one line ({(run.get('error') or '')[:90]}...)")
        ok(len(calls(r6c, "npm")) == 1, "never a second try by itself")
        # a page render that is the Claude console's (render claude): never held here
        TOV.clear()
        r6d = fake_root("autopilot_console")
        use(r6d, HOME_OK)
        run = run_at_render("11230003-rr-console")
        run["render"] = "claude"
        AP.run_put(run)
        run = AP._step(run, False, in_server=False)
        ok(run.get("slug") and len(TOV) == 1, "a video the Claude console renders is never held by Autopilot (the console checks it)")
        # Autopilot's own dry-run world (YTA_AUTOPILOT_DIR: its selftests) on the tool's OWN folder: never a renderer check there
        TOV.clear()
        use(ROOT, None)
        n0 = len(calls())
        run = AP._step(run_at_render("11230004-rr-dryrun"), False, in_server=False)
        ok(AP._renderer() is None and run["stage"] == "render" and run.get("slug") and len(TOV) == 1 and len(calls()) == n0
           and not RR._lock_live(ROOT), "Autopilot's dry-run world on the tool's own folder: the render step never checks nor "
                                        "repairs the real renderer (its own selftests run on this PC's real folder)")
    finally:
        SC.to_video = real_tov

    # ================================================================ 7. app.open, app.status start, the studio, the page
    print("7. app.open, app.status start, the studio's watch, the page")
    from app import open as AO
    r7 = fake_root("app_open")
    use(r7, HOME_OK)
    mode(npm="ok", delay=1.0)
    ln = AO.renderer_line()
    ok(bool(ln) and "installing the renderer" in ln and RR.status(r7)["state"] == "running", f"app.open: the repair starts, one line ({ln[:80]}...)")
    settle(r7)
    ok(AO.renderer_line() is None, "app.open with the renderer there: nothing to say")
    from app import status as ST
    r7b = fake_root("status_start")
    use(r7b, HOME_OK)
    mode(npm="ok", delay=1.0)
    ST.PROJ = PROJ
    os.makedirs(os.path.join(PROJ, "rr-console-0001"))
    json.dump({"id": "rr-console-0001", "slug": "rr-console-0001", "title": "Console", "status": "waiting", "stage": "upload",
               "created": time.time(), "options": {"runner": "claude"}}, open(os.path.join(PROJ, "rr-console-0001", "job.json"), "w"))
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            ST.main(["start", "rr-console-0001"])
    except SystemExit as e:
        print(f"  (app.status start stopped: {e})")
    out = buf.getvalue()
    ok("installing the renderer" in out and RR.status(r7b)["state"] == "running",
       "app.status start (the console's start of a video, before its voice-over): the repair starts, the line is printed")
    ok(out.strip().splitlines()[-1].startswith("rr-console-0001 running"), "...and the start itself goes on as before")
    settle(r7b)
    from app import server as SV
    r7c = fake_root("studio_watch")
    use(r7c, HOME_OK)
    mode(npm="net", delay=0.5)
    with contextlib.redirect_stdout(io.StringIO()):
        w0 = SV._renderer_watch(once=True)
    ok(w0 == "running", "the studio's own check (its start, then every minute): a missing renderer is repaired in the background")
    cl = SV.app.test_client()
    v = cl.get("/api/version").get_json()
    ok((v.get("renderer") or {}).get("state") == "running", "GET /api/version: renderer running (the page's amber bar)")
    settle(r7c)
    v = cl.get("/api/version").get_json()
    rv = v.get("renderer") or {}
    ok(rv.get("state") == "failed" and rv.get("code") == "net" and rv.get("cmd") == RR.CMD,
       f"...then failed, with its code and the command (the red bar): {rv}")
    sp7 = RR._paths(r7c)[0]                                 # (that failure made older than RETRY_S: a point of need WOULD try it
    s7 = RR._read(sp7)                                      #  again now - the watch never may; 2026-11-23 review: a fresh failure
    s7["ended"] = time.time() - RR.RETRY_S - 5              #  passed this check even with the watch's retry on)
    json.dump(s7, open(sp7, "w", encoding="utf-8"))
    with contextlib.redirect_stdout(io.StringIO()):
        ws = [SV._renderer_watch(once=True) for _ in range(3)]
    began = RR._lock_live(r7c) or RR.status(r7c)["state"] == "running"   # (a repair it started is "running" at once: its state
    time.sleep(1.5)                                                       #  is written before its process starts)
    ok(ws == ["failed"] * 3 and not began and RR.status(r7c)["state"] == "failed" and len(calls(r7c, "npm")) == 1,
       f"the studio's watch never tries a failure again, even one older than {RR.RETRY_S} s (no loop): {ws}")
    st = RR.ensure(r7c, why="render", retry=True)
    ok(st["state"] == "running" and settle(r7c) and len(calls(r7c, "npm")) == 2,
       "  (the control: a point of need does try that same failure once more)")
    use(w1, HOME_OK)
    ok((cl.get("/api/version").get_json().get("renderer") or {}).get("state") == "ok", "a whole renderer: state ok (no bar)")
    rj = open(os.path.join(ROOT, "app", "static", "restart.js"), encoding="utf-8").read()
    keys = sorted(set(__import__("re").findall(r'"(renderer\.[a-z_.]+)"', rj)))
    langs = {c: json.load(open(os.path.join(ROOT, "app", "static", "i18n", c + ".json"), encoding="utf-8"))
             for c in ("en", "de", "es", "pt-BR", "fr", "nl", "ar")}
    ok(len(keys) == 15 and all(k in d for d in langs.values() for k in keys) and "renderRR(v.renderer)" in rj
       and all(("renderer.why." + c) in keys for c in RR.WHY if c != "other"),
       f"the page's renderer bar (restart.js): its {len(keys)} keys are in all 7 languages")
    ok(all(all(p in d["renderer.failed_html"] for p in ("{why}", "{cmd}", "<code>")) for d in langs.values()),
       "  each language keeps {why}, {cmd} and the <code> around the command")
    # the console command
    r7d = fake_root("console_cmd")
    mode(npm="ok")
    a = ["--root", r7d, "--home", HOME_OK, "--npm", NPM_STUB, "--node", NODE_STUB]
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    p = subprocess.run([sys.executable, "-m", "studio.renderer", "status"] + a, cwd=ROOT, capture_output=True, text=True, env=env, timeout=120)
    ok(p.returncode == 1 and "missing" in p.stdout and not calls(r7d), f"python -m studio.renderer status: one line, exit 1, starts nothing ({p.stdout.strip()[:70]})")
    p = subprocess.run([sys.executable, "-m", "studio.renderer", "repair", "--wait"] + a, cwd=ROOT, capture_output=True, text=True,
                       env=env, timeout=180)
    ok(p.returncode == 0 and "RENDERER: OK" in p.stdout and len(calls(r7d, "npm")) == 1,
       f"python -m studio.renderer repair --wait: it repairs, then says OK (exit {p.returncode}: {p.stdout.strip().splitlines()[-1:]})")
    # a Mac: npm the same
    saved = RR.WIN, RR.NPM, RR.shutil.which
    asked = []
    RR.WIN, RR.NPM = False, None
    RR.shutil.which = lambda n, *a_, **k_: (asked.append(n) or ("/usr/local/bin/npm" if n == "npm" else None))
    try:
        mac = RR._which_npm()
    finally:
        RR.WIN, RR.NPM, RR.shutil.which = saved
    ok(mac == "/usr/local/bin/npm" and "npm.cmd" not in asked and RR.CMD == "npm ci --no-audit --no-fund",
       "a Mac: plain npm (never npm.cmd), the same npm ci --no-audit --no-fund")
    # a linked git worktree's own folder (its .git is a FILE - a builder PC's) is never repaired by itself, even without
    # YTA_NO_RENDERER_REPAIR: a suite run there (preflight, app.status start, app.open) would start a real npm ci that outlives it
    # (2026-11-23 review). By hand (python -m studio.renderer repair) it is.
    wt = fake_root("git_worktree")
    open(os.path.join(wt, ".git"), "w").write("gitdir: " + os.path.join(TMP, "main", ".git", "worktrees", "wt") + "\n")
    saved_code, saved_env = RR.CODE, os.environ.pop("YTA_NO_RENDERER_REPAIR", None)
    RR.CODE = wt                                           # (this fake root plays the tool's own folder - only it is touched here)
    use(wt, HOME_OK)
    mode(npm="ok")
    spawned = []
    try:
        st = RR.ensure(wt, why="test", retry=True)
        e_wt, w_wt = PF.renderer_lines(wt)
        ok(st["state"] == "off" and "git worktree" in st["line"] and "repair --wait" in st["line"] and RR.start(wt, why="test") is False
           and not RR._lock_live(wt) and not os.path.exists(RR._paths(wt)[0]) and len(e_wt) == 1 and not w_wt,
           f"a git worktree's own folder, YTA_NO_RENDERER_REPAIR unset: never repaired by itself ({st['line']})")
        RR._spawn = lambda root_, home_, why_: spawned.append(root_) or types.SimpleNamespace(pid=os.getpid())
        RR.BY_HAND = True
        ok(RR.status(wt)["state"] == "missing" and RR.start(wt, why="by hand") is True and spawned == [wt],
           "  ...by hand (python -m studio.renderer repair) it is")
    finally:
        RR.BY_HAND, RR._spawn, RR.CODE = False, _spawn_guarded, saved_code
        RR._drop_lock(wt)
        if saved_env is not None:
            os.environ["YTA_NO_RENDERER_REPAIR"] = saved_env
    ok(not calls(wt), "  (npm never ran there)")
    if os.path.isfile(os.path.join(ROOT, ".git")):          # (run from a worktree: its own folder, the real check - a pure call)
        saved_env = os.environ.pop("YTA_NO_RENDERER_REPAIR", None)
        try:
            off_ = RR._off(ROOT)
        finally:
            if saved_env is not None:
                os.environ["YTA_NO_RENDERER_REPAIR"] = saved_env
        ok(off_ == "worktree", f"this worktree itself: never repaired by itself, even without YTA_NO_RENDERER_REPAIR ({off_!r})")
    # ================================================================ 8. the review's round (2026-11-27)
    print("8. the review's round: real renders seen, the console's render waits, honest words, the repair's edges")
    import inspect
    # a. the renders npx really starts (every studio render is `npx --prefix ROOT hyperframes render`) are seen - the MUST
    rr8 = os.path.join(TMP, "roots", "Café render")
    oth = os.path.join(TMP, "roots", "another_tool")
    if WIN:
        lines8 = [f'"C:\\Program Files\\nodejs\\node.exe"  "{rr8}\\node_modules\\.bin\\\\..\\hyperframes\\bin\\hyperframes.mjs" render -o x.mp4',
                  f'"C:\\Program Files\\nodejs\\node.exe" "C:\\Program Files\\nodejs\\node_modules\\npm\\bin\\npx-cli.js" --prefix "{rr8}" hyperframes render',
                  f'node {rr8}\\node_modules\\hyperframes\\bin\\hyperframes.mjs render',
                  f'"C:\\Program Files\\nodejs\\node.exe" "{rr8.upper()}\\NODE_MODULES\\.BIN\\\\..\\HYPERFRAMES\\BIN\\HYPERFRAMES.MJS" render',
                  f'node "{oth}\\node_modules\\.bin\\\\..\\hyperframes\\bin\\hyperframes.mjs" render',
                  'node C:\\tools\\server.js']
        want8 = 4
    else:
        lines8 = [f'node {rr8}/node_modules/.bin/hyperframes render -o x.mp4',
                  f'node /usr/local/lib/node_modules/npm/bin/npx-cli.js --prefix {rr8} hyperframes render',
                  f'node {rr8}/node_modules/hyperframes/bin/hyperframes.mjs render',
                  f'node {oth}/node_modules/.bin/hyperframes render',
                  'node /usr/local/lib/server.js']
        want8 = 3
    n8 = RR.count_renders(lines8, rr8)
    ok(n8 == want8, f"the renders npx really starts are seen: the bin shim, npx's --prefix line, the direct path"
                    + (" (any case)" if WIN else "") + f" - another folder's and other node processes are not ({n8} of {want8})")
    ok("encoding=\"utf-8\"" in inspect.getsource(RR._node_lines) and "OutputEncoding" in inspect.getsource(RR._node_lines),
       "  the process list is read as UTF-8 (an accented tool folder's renders are seen too)")
    npm8 = ['"C:\\Program Files\\nodejs\\node.exe" "C:\\Program Files\\nodejs\\node_modules\\npm\\bin\\npm-cli.js" ci --no-audit --no-fund',
            "node /opt/homebrew/bin/npm install", "node /opt/homebrew/bin/npm run build",
            '"C:\\Program Files\\nodejs\\node.exe" "C:\\Program Files\\nodejs\\node_modules\\npm\\bin\\npx-cli.js" --prefix C:\\x hyperframes render',
            "node npm-cli.js i"]
    ok(RR.count_npm_installs(npm8) == 3, f"an npm install at work is seen (npm ci / install / i), npm run and npx are not ({RR.count_npm_installs(npm8)})")
    saved8 = RR._node_lines, RR.QUIET_MAX
    said8 = []
    try:
        RR._node_lines, RR.QUIET_MAX = (lambda: npm8[:1]), 0.5
        busy8 = _REAL_NPM_BUSY(said8.append)
        RR._node_lines = lambda: npm8[2:4]
        free8 = _REAL_NPM_BUSY(said8.append)
    finally:
        RR._node_lines, RR.QUIET_MAX = saved8
    ok(busy8 is True and free8 is False and any("another npm install" in s_ for s_ in said8),
       "another npm install (npm ci by hand from the red bar) is let end before the repair's npm ci - it never races it")
    # b. a cut-off install is no OK: npm's .bin shim, and node_modules/.package-lock.json after an npm ci that failed half way
    c8 = fake_root("cut_off", nm="whole")
    os.remove(os.path.join(c8, "node_modules", ".bin", RR.HF_BINS[0]))
    ok(not RR.hf_ok(c8) and RR.missing(c8, HOME_OK) == ["hyperframes"], "no .bin shim (what npx runs) = HyperFrames missing")
    c9 = fake_root("cut_npm", nm="whole")
    os.remove(os.path.join(c9, "node_modules", RR.NPM_DONE))
    ok(RR.status(c9, HOME_OK)["state"] == "ok", "  a whole node_modules without npm's hidden lock file and no failed repair: still OK")
    os.makedirs(RR._sdir(c9), exist_ok=True)
    open(RR._pending(c9), "w").close()                      # (npm ci began - its marker - and never ended whole)
    RR._write_state(c9, state="failed", code="timeout", part="", step="npm ci", err="", ended=time.time(), line="")
    st9 = RR.status(c9, HOME_OK)
    ok(st9["state"] == "failed" and st9.get("code") == "timeout" and st9.get("cmd") == RR.CMD,
       f"an npm ci cut off after HyperFrames' own files landed (its timeout): failed, never OK over its own failure ({st9['state']})")
    open(os.path.join(c9, "node_modules", RR.NPM_DONE), "w").write("{}")
    ok(RR.status(c9, HOME_OK)["state"] == "ok", "  ...and OK once an npm ci finished (npm wrote its hidden lock file)")
    c10 = fake_root("cut_restart", nm="whole")              # (the review: the next start() overwrote repair.json's step -> 'nothing
    os.remove(os.path.join(c10, "node_modules", RR.NPM_DONE))   # to repair'; the marker survives it)
    os.makedirs(RR._sdir(c10), exist_ok=True)
    open(RR._pending(c10), "w").close()
    RR._write_state(c10, state="running", step="starting", pid=0, started=time.time(), why="test", what=[])
    use(c10, HOME_OK)
    mode(npm="ok")
    ok(RR.missing(c10, HOME_OK) == ["hyperframes"], "  a cut install stays missing after the next start wrote its own state (the marker)")
    with contextlib.redirect_stdout(io.StringIO()):
        st10 = RR.repair(c10, HOME_OK, why="test")
    ok(st10["state"] == "ok" and len(calls(c10, "npm")) == 1 and not os.path.exists(RR._pending(c10)),
       "  ...so the next repair really runs npm ci once, and its whole end removes the marker")
    v9 = RR.status(c9, HOME_OK)["line"]
    json.dump({"name": "hyperframes", "version": "0.0.1"}, open(os.path.join(c9, "node_modules", "hyperframes", "package.json"), "w"))
    ok("HyperFrames 0.0.1 (the lock file pins " + HF["version"] + ")" in RR.status(c9, HOME_OK)["line"] and HF["version"] in v9,
       f"the OK line names the INSTALLED HyperFrames, and the pin when they differ ({RR.status(c9, HOME_OK)['line'][:90]})")
    # c. a died repair: its own part's command
    d8 = fake_root("died_npm")
    RR._write_state(d8, state="running", step="npm ci", started=time.time() - 300, what=["hyperframes"])
    st8 = RR.status(d8, HOME_OK)
    ok(st8["state"] == "failed" and st8.get("code") == "died" and st8.get("cmd") == RR.CMD, f"a repair that died (a shutdown): failed, npm ci ({st8['state']})")
    d9 = fake_root("died_chrome", nm="whole")
    hd9 = home("died_chrome", chrome=False)
    RR._write_state(d9, state="running", step="the headless Chrome", started=time.time() - 300, what=["chrome"])
    st8 = RR.status(d9, hd9)
    ok(st8["state"] == "failed" and st8.get("code") == "died" and st8.get("cmd") == RR.CHROME_CMD and RR.CMD not in st8["line"],
       f"  ...in its Chrome step: browser ensure, never npm ci ({st8.get('cmd')})")
    # d. the running line names what it puts back - the Chrome alone comes from Google's server, never npm ci
    def fresh_lock(root_):
        os.makedirs(RR._sdir(root_), exist_ok=True)
        json.dump({"pid": os.getpid(), "t": time.time()}, open(RR._paths(root_)[1], "w"))
    e8 = fake_root("running_chrome", nm="whole")
    he8 = home("running_chrome", chrome=False)
    RR._write_state(e8, state="running", step="the headless Chrome", started=time.time(), what=["chrome"])
    fresh_lock(e8)
    st8 = RR.status(e8, he8)
    ok(st8["state"] == "running" and RR.CHROME_CMD in st8["line"] and "Google's server" in st8["line"] and "npm ci" not in st8["line"]
       and "studio.render_parts" in st8["line"], f"a Chrome-only repair's line: Google's server + browser ensure, never npm ci ({st8['line'][:110]}...)")
    e9 = fake_root("running_hf")
    RR._write_state(e9, state="running", step="npm ci", started=time.time(), what=["hyperframes"])
    fresh_lock(e9)
    st9 = RR.status(e9, HOME_OK)
    ok(st9["state"] == "running" and RR.CMD in st9["line"] and RR.ABOUT in st9["line"], "  HyperFrames' repair: the lock file + npm ci, 'a few minutes'")
    # e. wait()'s timeout line names what is missing, and it counts the time it really waited (never the wall clock)
    w8 = RR.wait(e8, he8, timeout=0.5, poll=0.2)
    ok(bool(w8) and "did not finish" in w8 and RR.CHROME_CMD in w8 and RR.CMD not in w8, f"wait()'s timeout line for the Chrome: browser ensure ({w8})")
    src8 = inspect.getsource(RR.wait)
    ok("waited += poll" in src8 and "time.time() - t0" not in src8, "  wait() counts the polls it waited: a PC that sleeps meanwhile never uses up its 30 min")
    for r_ in (e8, e9):
        RR._drop_lock(r_)
    # f. the OS lock: held for the repair's whole life - a heartbeat older than LOCK_MAX (a PC that slept) is still live
    h8 = fake_root("os_lock")
    os.makedirs(RR._sdir(h8), exist_ok=True)
    holder = subprocess.Popen([sys.executable, "-c", "import sys, time; sys.path.insert(0, sys.argv[2]); from studio import renderer as RR; "
                               "fd = RR._hold(sys.argv[1]); print('HELD' if fd is not None else 'NO', flush=True); time.sleep(120)", h8, ROOT],
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, cwd=ROOT)
    try:
        first = holder.stdout.readline().strip()
        json.dump({"pid": 999999, "t": time.time() - 3 * 3600, "held": 1}, open(RR._paths(h8)[1], "w"))
        old = time.time() - 3 * 3600
        os.utime(RR._paths(h8)[1], (old, old))
        live = RR._lock_live(h8)
    finally:
        holder.kill()
        holder.wait(30)
    gone = until(lambda: not RR._lock_live(h8), 10, 0.2)
    ok(first == "HELD" and live and gone, f"the repair's OS lock: a heartbeat 3 h old (a PC that slept) is still a live repair, "
                                          f"and gone the moment its process ends ({first}, live {live}, gone {gone})")
    json.dump({"pid": os.getpid(), "t": time.time()}, open(RR._paths(h8)[1], "w"))
    t10 = time.time() - 600
    os.utime(RR._paths(h8)[1], (t10, t10))
    old_live = RR._lock_live(h8)
    t3h = time.time() - 3 * 3600
    os.utime(RR._paths(h8)[1], (t3h, t3h))
    ok(old_live and not RR._lock_live(h8), "  a lock without an OS lock (an older repair's): its pid under LOCK_MAX, as before")
    RR._drop_lock(h8)
    # g. the launcher: the repair is no process of the caller's tree (a console call stopped meanwhile never takes it along)
    def parents():
        try:
            if WIN:
                o_ = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command",
                                     "Get-CimInstance Win32_Process | ForEach-Object { \"$($_.ProcessId) $($_.ParentProcessId)\" }"],
                                    capture_output=True, text=True, timeout=90)
            else:
                o_ = subprocess.run(["ps", "-A", "-o", "pid=,ppid="], capture_output=True, text=True, timeout=60)
        except (OSError, subprocess.SubprocessError):
            return {}
        out_ = {}
        for ln_ in o_.stdout.splitlines():
            p_ = ln_.split()
            if len(p_) == 2 and p_[0].isdigit() and p_[1].isdigit():
                out_[int(p_[0])] = int(p_[1])
        return out_
    l8 = fake_root("launcher")
    use(l8, HOME_OK)
    mode(npm="ok", delay=8.0)
    started8 = RR.start(l8, why="test")
    held8 = until(lambda: RR._read(RR._paths(l8)[1]).get("held"), 30, 0.3)
    rpid = int(RR._read(RR._paths(l8)[1]).get("pid") or 0)
    pm = parents()
    chain, p_ = [], rpid
    while p_ in pm and len(chain) < 8:
        p_ = pm[p_]
        chain.append(p_)
    ok(started8 and held8 and rpid > 0 and bool(pm) and os.getpid() not in chain,
       f"the repair starts through a launcher that exits at once: it is no process of the caller's tree (repair {rpid}, its parents {chain[:3]})")
    settle(l8)
    ok(RR.status(l8, HOME_OK)["state"] == "ok" and not os.path.exists(RR._paths(l8)[1]), "  ...and it repairs as before, its lock gone after")
    # h. `repair --wait` answers inside Claude's 2-minute call - "still installing", the repair goes on by itself
    m8 = fake_root("by_hand_cap")
    use(m8, HOME_OK)
    mode(npm="ok", delay=6.0)
    saved_wb = RR.WAIT_BY_HAND
    RR.WAIT_BY_HAND = 1
    buf8 = io.StringIO()
    t0_ = time.time()
    try:
        with contextlib.redirect_stdout(buf8):
            rc8 = RR.main(["repair", "--wait", "--root", m8])
    finally:
        RR.WAIT_BY_HAND, RR.BY_HAND = saved_wb, False
    took8 = time.time() - t0_
    ok(rc8 == 0 and "still installing" in buf8.getvalue() and took8 < 30 and RR.status(m8, HOME_OK)["state"] == "running",
       f"repair --wait answers within its cap ('still installing', exit 0, {took8:.0f} s) while the repair goes on")
    ok(settle(m8) and RR.status(m8, HOME_OK)["state"] == "ok", "  ...and the repair ends by itself")
    # i. the member's own Try again: a failed repair is tried at once (never held back by RETRY_S)
    n8b = fake_root("retry_now")
    use(n8b, HOME_OK)
    mode(npm="net")
    with contextlib.redirect_stdout(io.StringIO()):
        RR.repair(n8b, why="test")
    k0 = len(calls(n8b, "npm"))
    RR.ensure(n8b, why="render", retry=True)
    held_back = len(calls(n8b, "npm")) == k0 and RR.status(n8b)["state"] == "failed"
    mode(npm="ok")
    st8 = RR.ensure(n8b, why="try again", retry="now")
    ok(held_back and st8["state"] == "running" and settle(n8b) and RR.status(n8b)["state"] == "ok" and len(calls(n8b, "npm")) == k0 + 1,
       "retry='now' (Autopilot's Try again): a fresh failure is tried at once - a point of need still waits RETRY_S")
    asrc = inspect.getsource(__import__("studio.autopilot", fromlist=["x"])._retry)
    ok('RR.ensure(why=f"autopilot retry {rid}", retry="now")' in asrc, "  Autopilot's Try again of a RENDERER failure asks for it")
    # j. a stored failure whose cause is gone gives way (the watch then starts what is left) - never a loop
    g8 = fake_root("lock_back", lock=False)
    use(g8, HOME_OK)
    mode(npm="ok")
    with contextlib.redirect_stdout(io.StringIO()):
        RR.repair(g8, why="test")
    was8 = RR.status(g8)["state"]
    shutil.copy(os.path.join(ROOT, "package-lock.json"), g8)
    ok(was8 == "failed" and RR.status(g8)["state"] == "missing", f"a deleted lock file put back: the red bar's failure gives way ({was8} -> missing)")
    with contextlib.redirect_stdout(io.StringIO()):
        SV._renderer_watch(once=True)
    ok(settle(g8) and RR.status(g8)["state"] == "ok", "  ...and the studio's watch repairs it by itself")
    g9 = fake_root("npm_back")
    use(g9, HOME_OK)
    RR.NPM = os.path.join(BIN, "no_such_npm.cmd" if WIN else "no_such_npm")
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            RR.repair(g9, why="test")
        was9 = RR.status(g9)["state"]
    finally:
        RR.NPM = NPM_STUB
    ok(was9 == "failed" and RR.status(g9)["state"] == "missing", f"Node.js installed after an 'npm is missing' failure: it gives way ({was9} -> missing)")
    saved_node = RR.NODE                                    # (the review: npm found but node gone - npm's own "'node' is not recognized")
    RR._write_state(g9, state="failed", code="npm", part="", err="'node' is not recognized", ended=time.time(), line="")
    RR.NODE = os.path.join(BIN, "no_such_node.cmd" if WIN else "no_such_node")
    try:
        st_nn = RR.status(g9)["state"]
    finally:
        RR.NODE = saved_node
    ok(st_nn == "failed", f"  npm there but node gone: the failure stands (no repair every minute) ({st_nn})")
    g10 = fake_root("hand_npm_ci")
    hg10 = home("hand_npm_ci", chrome=False)
    use(g10, hg10)
    mode(npm="net")
    with contextlib.redirect_stdout(io.StringIO()):
        RR.repair(g10, hg10, why="test")
    was10 = RR.status(g10, hg10)
    install_fake(g10)                                       # (the member ran the bar's npm ci by hand: HyperFrames is back)
    now10 = RR.status(g10, hg10)
    ok(was10["state"] == "failed" and was10.get("code") == "net" and now10["state"] == "missing" and now10["what"] == ["chrome"],
       f"HyperFrames repaired by hand while the Chrome is left: no stale 'no internet ... npm ci' - the Chrome's step is next ({now10['state']})")
    g11 = fake_root("net_stands")
    use(g11, HOME_OK)
    mode(npm="net")
    with contextlib.redirect_stdout(io.StringIO()):
        RR.repair(g11, HOME_OK, why="test")
    k11 = len(calls(g11, "npm"))
    with contextlib.redirect_stdout(io.StringIO()):
        SV._renderer_watch(once=True)
    st10 = RR.status(g11, HOME_OK)
    ok(st10["state"] == "failed" and st10.get("code") == "net" and len(calls(g11, "npm")) == k11,
       "  a failure whose cause is still there stands - the watch never tries it again (no internet: no loop)")
    mode(npm="ok")
    # k. npm found only in Node.js' usual folder: its folder goes on this process' PATH (the renders start npx by name)
    fake_node = os.path.join(TMP, "node_dir")
    os.makedirs(fake_node, exist_ok=True)
    saved_k = RR.NPM, RR._which_npm, os.environ.get("PATH", "")
    try:
        RR.NPM = None
        RR._which_npm = lambda: os.path.join(fake_node, "npm.cmd" if WIN else "npm")
        RR._npm_on_path()
        RR._npm_on_path()
        path_k = os.environ.get("PATH", "")
    finally:
        RR.NPM, RR._which_npm = saved_k[0], saved_k[1]
        os.environ["PATH"] = saved_k[2]
    ok(path_k.startswith(fake_node + os.pathsep) and path_k.count(fake_node) == 1,
       "Node.js installed after the studio started: npm's folder goes on the studio's PATH, once")
    # l. the free-space check names its drive; enough space says nothing
    need8 = RR.NEED_GB
    try:
        RR.NEED_GB = 1e9
        lo8 = RR._low_disk(g10, hg10, ["hyperframes", "chrome"])
        RR.NEED_GB = 0
        hi8 = RR._low_disk(g10, hg10, ["hyperframes", "chrome"])
    finally:
        RR.NEED_GB = need8
    ok(lo8.endswith("GB free") or " GB free on the drive of " in lo8, f"too little space: '<n> GB free' (+ which drive) - {lo8}")
    ok(hi8 == "", "  enough space: nothing")
    # m. the console's render (studio.render_parts) waits for the repair - and is a point of need
    from studio import render_parts as RP
    saved_m = RR.status, RR.wait
    seen_m = []
    try:
        RR.status = lambda *a_, **k_: {"state": "ok"}
        RR.wait = lambda *a_, **k_: seen_m.append(k_.get("why")) or None
        g_ok = RP.renderer_gate("rr-console-0002")
        RR.status = lambda *a_, **k_: {"state": "off"}
        g_off = RP.renderer_gate("rr-console-0002")
        RR.status = lambda *a_, **k_: {"state": "running"}
        g_run = RP.renderer_gate("rr-console-0002")
        RR.wait = lambda *a_, **k_: "RENDERER: the renderer could not be installed: no internet - x"
        RR.status = lambda *a_, **k_: {"state": "failed"}
        g_bad = RP.renderer_gate("rr-console-0002")
    finally:
        RR.status, RR.wait = saved_m
    ok(g_ok is None and g_off is None and g_run is None and seen_m == ["render_parts rr-console-0002"] and str(g_bad).startswith("RENDERER:"),
       "the console's render (render_parts): ok / off go on at once; a running repair is waited for; a failed one stops it with its line")
    rsrc = inspect.getsource(RP._run)
    ok(0 < rsrc.find("renderer_gate(slug)") < rsrc.find("sweep_tmp(shared=True)") and "_cards_ok(" in rsrc[:rsrc.find("renderer_gate(slug)")],
       "  ...before any HyperFrames call of the run (after the card gate, before the temp sweep and the renders)")
    # m2. (the review's round 2) the long videos Claude renders with a builder of their own wait the same way: a Stickman video
    #     (studio.stickman render - also Autopilot's stickman looks), a Viet Documentary (studio.hookdoc) and a 3D Doc (studio.doc3d)
    #     rendered at once while the renderer was put back (they failed, or ran an unpinned npx download), though the bar said a long
    #     video from Claude waits. A 3D Doc needs node_modules (puppeteer-core), not the renderer's headless Chrome (capture.js renders
    #     with an installed Chrome / Edge): the Chrome alone never stops it
    from studio import stickman as STK, hookdoc as HK
    import studio.doc3d as D3
    sp_ = os.path.abspath(os.path.join(PROJ, "rr-stick-0001"))
    os.makedirs(sp_, exist_ok=True)
    with open(os.path.join(sp_, "scene.json"), "w", encoding="utf-8") as f_:
        json.dump({"aspect": "16:9", "beats": []}, f_)
    bad_m2 = "RENDERER: the renderer could not be installed: no internet - x"
    chr_m2 = "RENDERER: the renderer could not be installed: its headless Chrome could not be downloaded (x) - y"
    long_m2, built_m2 = [], []

    def via(state, fn, line=None, what=None):
        """fn() with the renderer's state stubbed - a running repair's wait says its waiting line, as RR.wait does -> (what it
        returned / "STOP: " + its SystemExit / the exception's name, its output, the waits it asked for)"""
        seen_ = []
        RR.status = lambda *a_, **k_: {"state": state, "what": what or []}

        def wait_(*a_, **k_):
            seen_.append(k_.get("why"))
            if state == "running":
                k_["say"](RR.WAITING)
            return line
        RR.wait = wait_
        buf_ = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf_):
                res_ = fn()
        except SystemExit as e_:
            res_ = "STOP: " + str(e_)
        except Exception as e_:                             # noqa: BLE001 - it went on past the check (a test project has no page)
            res_ = type(e_).__name__
        return res_, buf_.getvalue(), seen_

    def d3_build(slug):
        built_m2.append(slug)
        raise LookupError("built")                          # (it reached its build: enough)
    saved_m2 = RR.status, RR.wait, STK.render_long, HK.P, D3.build
    try:
        STK.render_long = lambda pdir, **k_: long_m2.append(pdir) or True
        HK.P = lambda slug, *a_: os.path.join(PROJ, slug, *a_)   # (never the real projects folder)
        D3.build = d3_build
        s_ok, s_run = via("ok", lambda: STK.render(sp_)), via("running", lambda: STK.render(sp_), None, ["hyperframes"])
        s_bad = via("failed", lambda: STK.render(sp_), bad_m2, ["hyperframes"])
        h_bad = via("failed", lambda: HK.render("rr-hookdoc-0001"), bad_m2, ["hyperframes"])
        h_none = not os.path.exists(os.path.join(PROJ, "rr-hookdoc-0001"))
        h_run = via("running", lambda: HK.render("rr-hookdoc-0001"), None, ["hyperframes"])
        d_bad = via("failed", lambda: D3.render("rr-doc3d-0001"), bad_m2, ["hyperframes", "chrome"])
        d_none = not built_m2
        d_chr = via("failed", lambda: D3.render("rr-doc3d-0001"), chr_m2, ["chrome"])
        d_run = via("running", lambda: D3.render("rr-doc3d-0001"), chr_m2, ["chrome"])
        d_ok = via("ok", lambda: D3.render("rr-doc3d-0001"))
    finally:
        RR.status, RR.wait, STK.render_long, HK.P, D3.build = saved_m2
    w_m2 = RR.WAITING
    ok(s_ok[0] is True and not s_ok[2] and s_run[0] is True and s_run[2] == ["stickman rr-stick-0001"] and "[stickman] " + w_m2 in s_run[1]
       and s_bad[0] is False and s_bad[2] == ["stickman rr-stick-0001"] and "render STOPPED: " + bad_m2 in s_bad[1] and long_m2 == [sp_, sp_],
       f"a long Stickman video (studio.stickman render): ok goes on at once; a running repair is waited for (its waiting line), then "
       f"it renders; a failed one stops it with its line - before the build and the 16:9 hand-off ({s_ok[0]}, {s_run[0]}, {s_bad[0]})")
    ok(h_bad[0] == "STOP: [hookdoc] render STOPPED: " + bad_m2 and h_none and h_run[0] == "FileNotFoundError"
       and "[hookdoc] " + w_m2 in h_run[1] and h_bad[2] == h_run[2] == ["hookdoc rr-hookdoc-0001"],
       f"a Viet Documentary (studio.hookdoc render): a failed repair stops it with its line before any part (nothing written); a "
       f"running one is waited for (its waiting line), then it goes on ({h_bad[0][:50]}, {h_run[0]})")
    ok(d_bad[0] == "STOP: [doc3d] render STOPPED: " + bad_m2 and d_none and d_bad[2] == ["doc3d rr-doc3d-0001"]
       and d_chr[0] == "LookupError" and not d_chr[2] and d_run[0] == "LookupError" and d_run[2] == ["doc3d rr-doc3d-0001"]
       and "[doc3d] " + w_m2 in d_run[1] and d_ok[0] == "LookupError" and not d_ok[2] and built_m2 == ["rr-doc3d-0001"] * 3,
       f"a 3D Doc (studio.doc3d render): a failed repair of node_modules stops it with its line before its build; its headless "
       f"Chrome alone never does (capture.js renders with an installed Chrome / Edge): a failed one is not waited for, a running one "
       f"is and its failure lets it go on; ok goes on at once ({d_bad[0][:50]}, {d_chr[0]}, {d_run[0]}, {d_ok[0]})")
    # n. the studio's start / app.open order (the hand-resolved conflicts) and the words members read
    svs = open(os.path.join(ROOT, "app", "server.py"), encoding="utf-8").read()
    mn = svs.find('if __name__ == "__main__":')
    ok(SV.RENDERER_EVERY == 60 and mn > 0 and svs.find("threading.Thread(target=_renderer_watch", mn) > mn,
       "the studio starts its renderer watch at its start (then every 60 s)")
    aos = inspect.getsource(AO.main)
    ok(0 < aos.find("renderer_line()") < aos.find('if "--restart" in sys.argv'), "app.open checks the renderer before a restart / start")
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    wn = wn if isinstance(wn, list) else (wn.get("entries") or wn.get("items") or [])
    ent8 = next((e_ for e_ in wn if isinstance(e_, dict) and e_.get("id") == "2026-11-27-renderer-repair"), {})
    txt8 = json.dumps(ent8, ensure_ascii=False)
    ok(ent8 and "a few minutes" in txt8 and "about a minute" not in txt8 and "about 1 min" not in txt8 and "Autopilot" in txt8,
       "What's new: 'a few minutes', and it names what waits")
    ok(all("1 min" not in d["renderer.installing_html"] and "1 Min" not in d["renderer.installing_html"] for d in langs.values())
       and all(d.get("renderer.why.start") and "package.json" in d["renderer.why.lock"] for d in langs.values())
       and 'case "start": return t("renderer.why.start")' in rj,
       "the bar in 7 languages: 'a few minutes', the lock reason names both files, the 'could not start' reason has its own words")
    sk8 = open(os.path.join(ROOT, ".claude", "skills", "pc-setup", "SKILL.md"), encoding="utf-8").read()
    ok("a few minutes" in sk8 and "still installing" in sk8 and "studio.render_parts" in sk8, "the pc-setup skill: 'a few minutes', --wait's cap, what waits")
    # o. the 48-hour update rule: never a repair its own process would be refused at (a pure call, nothing started)
    import yta_license as YL
    saved_o, env_o = YL.update_stop, os.environ.pop("YTA_NO_RENDERER_REPAIR", None)
    try:
        YL.update_stop = lambda *a_, **k_: "UPDATE NEEDED"
        off_o = RR._off(ROOT)
        saved_code = RR.CODE
        RR.CODE = g10
        try:
            off_fake = RR._off(g10)
        finally:
            RR.CODE = saved_code
    finally:
        YL.update_stop = saved_o
        if env_o is not None:
            os.environ["YTA_NO_RENDERER_REPAIR"] = env_o
    ok(off_o in ("update", "worktree") and off_fake == "", f"the update rule stops this copy: 'off: update' on the real folder only ({off_o!r}, a stand-in {off_fake!r})")
    # p. the heartbeat moves while a repair runs
    b8 = fake_root("heartbeat")
    use(b8, HOME_OK)
    mode(npm="ok", delay=2.5)
    saved_b = RR.BEAT
    RR.BEAT = 0.3
    res8 = []
    tb = threading.Thread(target=lambda: res8.append(RR.repair(b8, why="test", say=lambda m: None)), daemon=True)
    tb.start()
    try:
        until(lambda: os.path.exists(RR._paths(b8)[1]), 10, 0.05)
        time.sleep(0.6)
        m1 = os.path.getmtime(RR._paths(b8)[1]) if os.path.exists(RR._paths(b8)[1]) else 0
        time.sleep(1.2)
        m2 = os.path.getmtime(RR._paths(b8)[1]) if os.path.exists(RR._paths(b8)[1]) else 0
    finally:
        tb.join(60)
        RR.BEAT = saved_b
    ok(m1 and m2 > m1 and res8 and res8[0]["state"] == "ok", f"the running repair's heartbeat moves its lock's time (+{m2 - m1:.1f} s)")
    # the tool's own folder (this worktree, or the live studio) is never repaired from a test run
    use(ROOT, None)
    st = RR.ensure(ROOT, why="test", retry=True)
    ok(st["state"] in ("ok", "link", "off") and not RR._lock_live(ROOT) and os.path.isdir(os.path.join(ROOT, ".renderer")) == OWN_DIR
       and (st["state"] != "off" or "YTA_NO_RENDERER_REPAIR" in st["line"]),
       f"the tool's own folder: never repaired from a test ({st['state']}: {st['line'][:90]})")
    bad = [x for x in calls() if norm(x["cwd"]) in REAL_ROOTS]
    ok(not bad, "no stub call ever ran in this folder or the live studio's" + (f" - {[(b['tool'], b['args']) for b in bad]}" if bad else ""))
finally:
    RR.ROOT, RR.HOME = ROOT, None
    for root_dir in [os.path.join(TMP, "roots", d) for d in (os.listdir(os.path.join(TMP, "roots")) if os.path.isdir(os.path.join(TMP, "roots")) else [])]:
        until(lambda: not RR._lock_live(root_dir), 30)       # (every background repair of the test has ended)
    for l in reversed(LINKS):                               # the links first (a junction is removed as a link, never its target)
        try:
            os.rmdir(l) if WIN else os.unlink(l)
        except OSError as e:
            print(f"  note: could not remove the link {l}: {e}")
    if not any(os.path.lexists(l) for l in LINKS):
        shutil.rmtree(TMP, ignore_errors=True)
    else:
        print(f"  note: {TMP} kept (a link is still there)")

print()
if FAILED:
    print(f"FAILED {len(FAILED)} of {N['ok'] + N['bad']} checks:")
    for f in FAILED:
        print("  - " + f)
    sys.exit(1)
print(f"ALL OK ({N['ok']} checks)")
