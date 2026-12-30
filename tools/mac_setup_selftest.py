"""Mac setup on macOS 26.0-26.2 (a member's Mac, 2026-11-09, macOS 26.1): Homebrew's Python 3.12 is built for macOS 26.3+ and its XML
module does not load there (Symbol not found: _XML_SetAllocTrackerActivationThreshold), so pip died on "invalid literal for int()"
and setup.sh stopped at step 2/5; the member's way out, a .venv on Python 3.11, then lost the render doctor, Clipper 5-8 and the
Archive Desk packs without a word. Checks (no network, nothing installed):
- studio.preflight's Python check: 3.11 = an ERROR naming what breaks and the fix (the other checks are skipped on it), 3.13 = a
  warning, an XML module that does not load = a warning with the missing symbol;
- studio/preflight.py and what it loads first stay readable by Python 3.11 - else that check could never run there;
- setup.sh's step 2, run for real in bash with stand-ins for brew, uv, sw_vers and the Pythons (this PC's Python 3.12 under them,
  its XML module blocked or its version made 3.11): a .venv that works stays; a broken / 3.11 / pip-less one is moved aside
  (git-ignored) only once a working Python 3.12 is found; uv's Python 3.12 when Homebrew's does not work; nothing touched and a
  plain message when no Python 3.12 works (offline).
   python tools/mac_setup_selftest.py [--setup <setup.sh>] [--preflight <preflight.py>]   (other copies, e.g. the old ones from git)"""
import ast, glob, importlib.util, io, os, shutil, subprocess, sys, tempfile, tokenize, types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


def _arg(name, default):
    a = sys.argv[1:]
    return os.path.abspath(a[a.index(name) + 1]) if name in a and a.index(name) + 1 < len(a) else default


SETUP = _arg("--setup", os.path.join(ROOT, "setup.sh"))
PREFLIGHT = _arg("--preflight", os.path.join(ROOT, "studio", "preflight.py"))
DLOPEN = ("dlopen(/opt/homebrew/Cellar/python@3.12/3.12.16/Frameworks/Python.framework/Versions/3.12/lib/python3.12/lib-dynload/"
          "pyexpat.cpython-312-darwin.so, 0x0002): Symbol not found: _XML_SetAllocTrackerActivationThreshold\n"
          "  Referenced from: <5A3F> /opt/homebrew/Cellar/python@3.12/3.12.16/.../pyexpat.cpython-312-darwin.so\n"
          "  Expected in:     <8C21> /usr/lib/libexpat.1.dylib")


class NoExpat:
    """import pyexpat fails the member's way (a meta path finder: also where pyexpat is built in)"""
    def find_spec(self, name, path=None, target=None):
        if name == "pyexpat":
            raise ImportError(DLOPEN)
        return None


def no_expat():
    saved = sys.modules.pop("pyexpat", None)
    f = NoExpat()
    sys.meta_path.insert(0, f)

    def undo():
        sys.meta_path.remove(f)
        if saved is not None:
            sys.modules["pyexpat"] = saved
    return undo


def fake_sys(PF, **over):
    """preflight's own sys with some values changed (its Mac wording / a 3.11 interpreter on any PC) -> the undo"""
    real = PF.sys
    PF.sys = types.SimpleNamespace(**{**vars(sys), **over})
    return lambda: setattr(PF, "sys", real)


print("preflight: the Python the tool runs on")
if os.path.normcase(PREFLIGHT) == os.path.normcase(os.path.join(ROOT, "studio", "preflight.py")):
    from studio import preflight as PF                              # noqa: E402
else:                                                               # (another copy, e.g. git show HEAD:studio/preflight.py)
    _spec = importlib.util.spec_from_file_location("preflight_under_test", PREFLIGHT)
    PF = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(PF)
pp = getattr(PF, "python_problem", None)
ok(callable(pp), "studio.preflight checks the Python it runs on (python_problem)")
FIX = "setup.ps1" if os.name == "nt" else "bash setup.sh"
if callable(pp):
    e, w = pp((3, 12, 16))
    ok(e == [] and w == [], "Python 3.12.16 with a working XML module: nothing to say")
    e, w = pp((3, 11, 9))
    head = e[0][:70] if e else "nothing"
    ok(len(e) == 1 and not w and e[0].startswith("PYTHON 3.11.9: the tool needs Python 3.12"), f"3.11.9: an ERROR ({head}...)")
    ok(bool(e) and all(k in e[0] for k in ("render doctor", "Clipper 5, 6, 7 and 8", "Archive Desk", "[source_gone]")),
       "  it names what does not load on 3.11 (the render doctor, the Clipper 5-8 looks, the Archive Desk packs)")
    ok(bool(e) and FIX in e[0], f"  and the fix on this OS ({FIX})")
    e, w = pp((3, 13, 1))
    ok(e == [] and len(w) == 1 and "tested on Python 3.12" in w[0], "3.13.1: a warning, never an error")
    undo = no_expat()
    try:
        e, w = pp((3, 12, 16))
        ok(e == [] and len(w) == 1 and "XML MODULE BROKEN (Symbol not found: _XML_SetAllocTrackerActivationThreshold)" in w[0],
           "the XML module fails the member's way: a warning with the missing symbol")
        back = fake_sys(PF, platform="darwin")
        try:
            e, w = pp((3, 12, 16))
        finally:
            back()
        ok(len(w) == 1 and "invalid literal for int()" in w[0] and "26.3" in w[0] and "bash setup.sh" in w[0],
           "  on a Mac it says why pip dies and both fixes (macOS 26.3+, bash setup.sh)")
        e, w = pp((3, 11, 9))
        ok(len(e) == 1 and len(w) == 1, "3.11 AND a broken XML module: both said")
    finally:
        undo()
    if sys.version_info[:2] == (3, 12):
        ok(pp() == ([], []), f"this PC's own Python ({sys.version.split()[0]}, no argument): nothing to say")

    print("preflight.run(): the Python check comes first")
    calls = []
    keep = {k: getattr(PF, k) for k in ("torch_problem", "gpu_problem", "gpu_leftovers")}
    try:
        for k in keep:                                              # (no PyTorch load in this test: each one only says it ran)
            setattr(PF, k, lambda *a, _k=k, **kw: calls.append(_k))
        back = fake_sys(PF, version_info=(3, 11, 9, "final", 0))
        try:
            e, w = PF.run()
        finally:
            back()
        ok(any(x.startswith("PYTHON 3.11.9") for x in e), "on Python 3.11 it is listed under ERRORS (the page refuses jobs until the setup ran)")
        ok(not calls, "  and the other checks are skipped there (it never loads PyTorch on that Python)")
        undo = no_expat()
        try:
            try:
                e, w = PF.run()
            except Exception as x:                                  # noqa: BLE001
                e, w = [f"run() raised {type(x).__name__}: {x}"], []
        finally:
            undo()
        ok(any("XML MODULE BROKEN" in x for x in w) and not any("XML MODULE" in x for x in e),
           "a broken XML module: listed under WARNINGS, never ERRORS (the videos still render)" + (f" - {e[:1]}" if e else ""))
        ok("torch_problem" in calls, "  and the other checks still run")
        if sys.version_info[:2] == (3, 12):
            e, w = PF.run()
            ok(not any(x.startswith("PYTHON") for x in e + w), "this PC: no PYTHON line")
    finally:
        for k, f in keep.items():
            setattr(PF, k, f)


print("Python 3.11 can read studio/preflight.py and what it loads first (else its Python check could never run there)")


def pep701(src):
    """lines with an f-string only Python 3.12+ reads (PEP 701): 3.11 refused a backslash, a '#' or the enclosing f-string's quote
    inside a {...} expression. (On all 332 of the tool's .py files, 2026-11-10, it finds exactly the 4 files and lines a real
    Python 3.11 parser refuses: archive_desk/theme.py, clipper5.py, clipper8.py, renderdoctor.py.)"""
    lines = src.split("\n")
    starts = [0]
    for line in lines:
        starts.append(starts[-1] + len(line) + 1)
    at = lambda ln, col: starts[ln - 1] + col                                     # tokenize: (line, character column)
    atb = lambda ln, col: starts[ln - 1] + len(lines[ln - 1].encode("utf-8")[:col].decode("utf-8", "replace"))   # ast: byte column
    toks = list(tokenize.generate_tokens(io.StringIO(src).readline))
    spans, opened = [], []                                       # every f-string: (start, end, its quote)
    for t in toks:
        if t.type == tokenize.FSTRING_START:
            opened.append((at(*t.start), t.string.lstrip("rRfFbBuU")))
        elif t.type == tokenize.FSTRING_END and opened:
            s, q = opened.pop()
            spans.append((s, at(*t.end), q))
    notes = [at(*t.start) for t in toks if t.type == tokenize.COMMENT]
    ops = [(at(*t.start), t.string) for t in toks if t.type == tokenize.OP]
    bad = set()
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.FormattedValue):
            v = n.value
            a, b = atb(v.lineno, v.col_offset), atb(v.end_lineno, v.end_col_offset)
            lb = max((p for p, s in ops if p < a and s == "{"), default=a)                       # the field's own '{'
            rb = min((p for p, s in ops if p >= b and s in ("!", ":", "=", "}")), default=b)     # its '!', ':', '=' or '}'
            text = src[lb + 1:rb]
            if "\\" in text or any(lb < c < rb for c in notes) or any(q in text for s, e, q in spans if s < a < e):
                bad.add(v.lineno)
    return sorted(bad)


def py311_lines(src, name):
    """the lines Python 3.11 cannot read ([] = it reads the file)"""
    if sys.version_info[:2] <= (3, 11):                          # (an old Python here: just compile it)
        try:
            compile(src, name, "exec")
            return []
        except SyntaxError as x:
            return [x.lineno or 0]
    return pep701(src)


if sys.version_info[:2] >= (3, 12):
    READS = ['x = f"{a!r}"', "x = f\"{a['k']}\"", 'x = f"""{a["k"]}"""', 'x = f"{a:{w}}"', 'x = rf"{a}\\d+"', 'x = f"{a}\\n"',
             'x = f"{a=}"', "x = f\"{f'{a}'}\"", 'x = f"{ {1: 2}[1] }"', "x = f\"{'#'}\"", 'x = (f"{a}" "b\\n" f\'{c["k"]}\')']
    REFUSES = ['x = f"{a["k"]}"', r'''x = f"{'\n'.join(b)}"''', 'x = f"{f"{a}"}"', 'x = f"{a # note\n}"',
               # the 4 lines the real Python 3.11 refused (archive_desk/theme.py:140, clipper5.py:660, clipper8.py:207, renderdoctor.py:284)
               r'''x = "".join(f'<p>{re.sub(r"(?<!\[)\[([^\[\]]+)\](?!\])", r"<a>\1</a>", _mk(r, n))}</p>' for r in rs)''',
               r'''x = f'<span id="{i}_v"{"" if num else " style=\"display:none\""}>0</span>' ''',
               r'''ic = f'<span id="{i}_ic">{ico(K, icon, int(size * .8), 'var(--ac)', 2.2)}</span>' ''',
               r'''f.write(f"file '{_proj(f'{slug}_p{p['k']}', 'out', 'part.mp4').replace(os.sep, '/')}'\n")''']
    wrong = [s for s in READS if pep701(s)] + [s for s in REFUSES if not pep701(s)]
    ok(not wrong, f"the scan: {len(READS)} f-strings 3.11 reads pass, {len(REFUSES)} it refused are found" + (f" - WRONG on {wrong}" if wrong else ""))
for p in (PREFLIGHT, os.path.join(ROOT, "yta_license.py"), os.path.join(ROOT, "studio", "__init__.py")):
    bad = py311_lines(open(p, encoding="utf-8").read(), p)
    name = os.path.relpath(p, ROOT).replace(os.sep, "/") if os.path.normcase(p).startswith(os.path.normcase(ROOT)) else p
    ok(not bad, f"{name}: no 3.12-only f-string" + (f" (lines {bad})" if bad else ""))


print("setup.sh step 2/5, run in bash (stand-ins: brew, uv, sw_vers; the Pythons = this PC's Python, XML blocked / made 3.11)")


def _bash():
    """Git Bash on Windows (never WSL's bash.exe: another file system), else bash"""
    if os.name != "nt":
        return shutil.which("bash")
    c = [os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "Git", "bin", "bash.exe")]
    g = shutil.which("git")
    if g:
        c.append(os.path.join(os.path.dirname(os.path.dirname(g)), "bin", "bash.exe"))
    w = shutil.which("bash")
    if w and "system32" not in w.lower() and "windowsapps" not in w.lower():
        c.append(w)
    return next((x for x in c if os.path.isfile(x)), None)


def _posix(p):
    """a path as bash writes it (Git Bash: C:\\x -> /c/x)"""
    p = os.path.abspath(p).replace("\\", "/")
    return "/" + p[0].lower() + p[2:] if os.name == "nt" and p[1:2] == ":" else p


def _w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.chmod(path, 0o755)


# a Python: "-m venv" and "-m pip" are acted out (a broken one fails the member's way: ensurepip / int('')), only "-c" reaches the
# real Python - with pyexpat blocked (broken) or sys.version_info made 3.11 (py311) by a sitecustomize on PYTHONPATH
PYSTUB = """#!/usr/bin/env bash
FLAV={flav}; SELF="$0"
if [ "$1 $2" = "-m venv" ]; then
  mkdir -p "$3/bin"; cp "$SELF" "$3/bin/python"; echo "home = $(dirname "$SELF")" > "$3/pyvenv.cfg"
  [ "$FLAV" = broken ] && {{ echo "Error: Command '[...ensurepip...]' returned non-zero exit status 1." >&2; exit 1; }}
  exit 0
fi
if [ "$1 $2" = "-m pip" ]; then
  [ "$FLAV" = nopip ] && {{ echo "No module named pip" >&2; exit 1; }}
  if [ "$3" = install ]; then
    [ "$FLAV" = broken ] && {{ echo "ValueError: invalid literal for int() with base 10: ''" >&2; exit 2; }}
    echo "pip install ${{*:4}} | $SELF" >> "$CALLS"
  fi
  exit 0
fi
[ "$1" = "-c" ] || {{ echo "python stand-in: only -c reaches the real Python ($*)" >&2; exit 9; }}
case "$FLAV" in
  broken) export PYTHONPATH="{noexpat}" ;;
  py311) export PYTHONPATH="{py311}" ;;
  *) unset PYTHONPATH ;;
esac
exec "{real}" "$@"
"""
BREW = """#!/usr/bin/env bash
echo "brew $*" >> "$CALLS"
case "$1 $2" in
  "--prefix python@3.12") echo "$SB/brewpy" ;;
  "install uv") cp "$SB/uv.stub" "$SB/bin/uv"; chmod +x "$SB/bin/uv" ;;
esac
exit 0
"""
UV = """#!/usr/bin/env bash
echo "uv $* | cwd $(pwd) | env ${VIRTUAL_ENV-unset} ${CONDA_PREFIX-unset} | bin ${UV_PYTHON_INSTALL_BIN-unset}" >> "$CALLS"
case "$UVMODE:$*" in
  ok:"python install 3.12"|old:"python install 3.12") exit 0 ;;
  ok:"python find --managed-python 3.12"|ok:"python find 3.12"|old:"python find 3.12") echo "$SB/uvpy/bin/python3.12" ;;
  old:"python find --managed-python 3.12") echo "error: unexpected argument '--managed-python' found" >&2; exit 2 ;;
  offline:"python install 3.12") echo "error: Failed to download cpython-3.12 (no internet)" >&2; exit 1 ;;
  offline:*) echo "error: No interpreter found for Python 3.12 in managed installations" >&2; exit 2 ;;
  *) echo "uv stand-in: unexpected call $UVMODE:$*" >&2; exit 3 ;;
esac
"""

BASH = _bash()
TMP = tempfile.mkdtemp(prefix="mac_setup_selftest_")
try:
    src = open(SETUP, "rb").read().decode("utf-8").replace("\r\n", "\n")
    a, b = src.find('echo "== 2/5'), src.find('echo "== 3/5')
    ok(a >= 0 and b > a, "setup.sh has its step 2/5 (the Python environment)")
    if not BASH:
        print("  skip: no bash on this PC (Git for Windows brings one)")
    elif a >= 0 and b > a:
        BLOCK = os.path.join(TMP, "step2.sh")
        _w(BLOCK, src[a:b])
        SH = os.path.join(TMP, "shadow")
        _w(os.path.join(SH, "noexpat", "sitecustomize.py"),
           "import sys\n\n\nclass _NoExpat:\n    def find_spec(self, name, path=None, target=None):\n"
           f"        if name == 'pyexpat':\n            raise ImportError({DLOPEN!r})\n        return None\n\n\n"
           "sys.meta_path.insert(0, _NoExpat())\n")
        _w(os.path.join(SH, "py311", "sitecustomize.py"), "import sys\nsys.version_info = (3, 11, 9, 'final', 0)\n")
        PYARGS = {"real": _posix(sys.executable), "noexpat": os.path.join(SH, "noexpat").replace("\\", "/"),
                  "py311": os.path.join(SH, "py311").replace("\\", "/")}

        def scenario(name, brew="good", venv=None, uv="ok", uv_on_path=False):
            """one run of step 2 in its own folder: brew = Homebrew's Python (good | broken), venv = the .venv already there
            (None | good | broken | py311 | nopip), uv = ok | offline | old (no --managed-python)"""
            sb = os.path.join(TMP, name)
            proj = os.path.join(sb, "proj")
            os.makedirs(os.path.join(sb, "bin"))
            _w(os.path.join(sb, "brewpy", "bin", "python3.12"), PYSTUB.format(flav=brew, **PYARGS))
            _w(os.path.join(sb, "uvpy", "bin", "python3.12"), PYSTUB.format(flav="good", **PYARGS))
            _w(os.path.join(sb, "bin", "brew"), BREW)
            _w(os.path.join(sb, "bin", "sw_vers"), "#!/usr/bin/env bash\necho 26.1\n")
            _w(os.path.join(sb, "uv.stub"), UV)
            if uv_on_path:
                _w(os.path.join(sb, "bin", "uv"), UV)
            if venv:
                _w(os.path.join(proj, ".venv", "bin", "python"), PYSTUB.format(flav=venv, **PYARGS))
                _w(os.path.join(proj, ".venv", "pyvenv.cfg"), f"home = old-{venv}\n")
            _w(os.path.join(proj, "requirements.txt"), "requests\n")
            calls = os.path.join(sb, "calls.log")
            open(calls, "w").close()
            env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONHOME")}
            env.update(SB=_posix(sb), CALLS=_posix(calls), UVMODE=uv, VIRTUAL_ENV=_posix(os.path.join(proj, ".venv")),
                       CONDA_PREFIX="/opt/miniconda3")            # (as if Claude ran the setup from an active venv / conda)
            try:
                r = subprocess.run([BASH, "-c", 'export PATH="$SB/bin:/usr/bin:/bin"; set -e; source "$1"', "setup-step2",
                                    _posix(BLOCK)], cwd=proj, env=env, capture_output=True, text=True, errors="replace", timeout=180)
                rc, out = r.returncode, (r.stdout or "") + (r.stderr or "")
            except subprocess.TimeoutExpired:
                rc, out = -1, "(timed out)"
            cfg = lambda d: open(os.path.join(d, "pyvenv.cfg"), encoding="utf-8").read() if os.path.isfile(os.path.join(d, "pyvenv.cfg")) else ""
            olds = sorted(glob.glob(os.path.join(proj, ".venv.old-*")))
            gi = lambda d: os.path.isfile(os.path.join(d, ".gitignore")) and open(os.path.join(d, ".gitignore")).read().strip() == "*"
            log = open(calls, encoding="utf-8", errors="replace").read()
            return types.SimpleNamespace(rc=rc, out=out, calls=log, home=cfg(os.path.join(proj, ".venv")), olds=olds,
                                         old_cfg=[cfg(o) for o in olds], old_ignored=[gi(o) for o in olds],
                                         uv=[x for x in log.splitlines() if x.startswith("uv ")])

        def show(r):
            return f" [exit {r.rc}: {' | '.join(r.out.strip().splitlines()[-2:])[:160]}]" if r.rc else ""

        r = scenario("brew_ok")
        ok(r.rc == 0 and "/brewpy/bin" in r.home and "pip install -r requirements.txt" in r.calls and not r.uv,
           "Homebrew's Python 3.12 works: .venv on it, the packages installed, uv never asked" + show(r))
        r = scenario("brew_broken", brew="broken")
        ok(r.rc == 0 and "/uvpy/bin" in r.home and "pip install -r requirements.txt" in r.calls,
           "Homebrew's XML module does not load (macOS 26.1): .venv on uv's Python 3.12, the packages installed" + show(r))
        ok("does not work on macOS 26.1 (Symbol not found: _XML_SetAllocTrackerActivationThreshold)" in r.out,
           "  the setup says why, with the missing symbol")
        ok("brew install uv" in r.calls and any("python install 3.12" in x and "| bin 0" in x for x in r.uv),
           "  uv comes from Homebrew; its Python goes in without a python3.12 link in ~/.local/bin")
        finds = [x for x in r.uv if "python find" in x]
        ok(bool(finds) and all("| cwd / |" in x and "| env unset unset |" in x for x in finds),
           "  uv looks for its Python outside the tool's folder with no venv / conda active (never a .venv's Python)")
        r = scenario("broken_venv", brew="broken", venv="broken")
        ok(r.rc == 0 and len(r.olds) == 1 and "old-broken" in "".join(r.old_cfg) and "/uvpy/bin" in r.home,
           "a .venv whose XML module does not load: moved aside, a new one on uv's Python 3.12" + show(r))
        ok(r.old_ignored == [True] and "moved to .venv.old-" in r.out,
           "  the old one is git-ignored (a '*' .gitignore in it) and the setup says where it went")
        r = scenario("venv_311", venv="py311")
        ok(r.rc == 0 and len(r.olds) == 1 and "old-py311" in "".join(r.old_cfg) and "/brewpy/bin" in r.home and not r.uv,
           "a hand-made 3.11 .venv: moved aside, a new one on Homebrew's Python 3.12" + show(r))
        r = scenario("venv_no_pip", venv="nopip")
        ok(r.rc == 0 and len(r.olds) == 1 and "/brewpy/bin" in r.home, "a .venv without pip: moved aside, a new one" + show(r))
        r = scenario("venv_kept", venv="good")
        ok(r.rc == 0 and "old-good" in r.home and not r.olds and "pip install -r requirements.txt" in r.calls and not r.uv,
           "a .venv that works: kept as it is (its packages updated in it)" + show(r))
        r = scenario("venv_kept_brew_broken", brew="broken", venv="good")
        ok(r.rc == 0 and "old-good" in r.home and not r.olds and not r.uv and "does not work" not in r.out,
           "the member's own working 3.12 .venv (pyenv) while Homebrew's Python is broken: kept, uv never asked" + show(r))
        r = scenario("offline", brew="broken", venv="py311", uv="offline")
        ok(r.rc != 0 and "old-py311" in r.home and not r.olds and "pip install" not in r.calls,
           "no working Python 3.12 at all (offline): setup stops with the old .venv untouched (never left without one)")
        ok("nothing was changed" in r.out and "internet" in r.out and "update macOS" in r.out,
           "  with a plain message: the internet, or update macOS, then run it again")
        r = scenario("old_uv", brew="broken", uv="old", uv_on_path=True)
        ok(r.rc == 0 and "/uvpy/bin" in r.home and "brew install uv" not in r.calls,
           "an older uv already installed (no --managed-python): its Python 3.12 is still found" + show(r))
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{N['ok']} ok, {N['bad']} failed")
sys.exit(1 if N["bad"] else 0)
