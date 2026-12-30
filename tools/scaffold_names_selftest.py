"""Video Reaper: a style's name never becomes code in its theme.py (security report 1, H-05, 2026-11-22).

app/reaper.py scaffold() filled its theme.py template with SCAFFOLD.replace("__NAME__", r["name"]).replace("__NICHE__", ...) - the
name as it was, in 5 places: the module docstring, STYLE "name" / "niche", the planner text and demo()'s title. The name is often a
channel's own display name (the Channel Analyzer: f"{channel} style"[:40], the Niche Finder's Clone this style), so a channel named
'"+str(print(1))+"' put code in theme.py that ran on every import of studio.motion (every studio start, plan, build, render), and
a plain " or a trailing backslash gave a theme.py that never loaded. seed_theme() (NICHE MATCH) put the name in its docstring the
same way. Both now pass the name and the niche through app.reaper._theme_text first (scaffold_hc's rule: runs of backslashes + white
space -> one space, " -> ', and control characters dropped); and `app.reaper check` (+ done's first step) reads theme.py with ast and
refuses one whose STYLE name / niche is code - without loading it.

  .venv\\Scripts\\python.exe tools\\scaffold_names_selftest.py     -> "ALL OK (N checks)" or the first failed check
  SCN_ALL=1 ...                                                  report every failed check instead of stopping at the first

Everything happens in a temp user_styles folder (YTA_USER_STYLES): the real user_styles/ is never read or written. The payloads only
print a marker (what the old code ran is shown, nothing else); no network.
  1. scaffold: a request named '"+str(print(1))+"', 'a\"\"\"b', one ending in a backslash, one with a newline + 'import os', the
     report's 40-character name ('"+str(print("INJECTED-AT-IMPORT"))+" st'), control characters, a non-Latin name (+ hostile
     niches): every theme.py compiles; ast shows STYLE["name"] / ["niche"] as plain texts = the cleaned words, and the docstring,
     the planner's first line and demo()'s title hold them too; it loads (the studio's own loader) and nothing prints; check()
     passes it
  2. a normal name gives the very file the old code gave (byte for byte), with a niche and without one
  3. a theme.py written the OLD way from a crafted name: check() refuses it (STYLE["name"] is code) and never runs it, done's
     warnings step does not load it, `python -m app.reaper check <id>` prints the refusal and its payload never runs
  4. seed_theme (NICHE MATCH): a hostile name / niche -> a theme.py that compiles, plain-text STYLE name / niche, the docstring holds
     the cleaned name, nothing prints on load; a normal name is written as it is"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import ast, contextlib, io, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp(prefix="yta_scaffold_names_selftest_")
US_DIR = os.path.join(TMP, "user_styles")
os.makedirs(US_DIR)
os.environ["YTA_USER_STYLES"] = US_DIR                                 # before studio.user_styles is imported: every style lives here
os.environ["YTA_NO_AUTOPILOT"] = "1"
sys.path.insert(0, ROOT)
from studio import user_styles as U                                    # noqa: E402
from app import reaper as R                                            # noqa: E402

KEEP_GOING = os.environ.get("SCN_ALL") == "1"
N, FAILED = [0], []
PROBE40 = ('"+str(print("INJECTED-AT-IMPORT"))+"' + " style")[:40]    # the report's probe: the Channel Analyzer's 40-character cut


def ok(cond, what):
    N[0] += 1
    if not cond:
        if KEEP_GOING:
            FAILED.append(what); print(f"  FAIL {what}"); return False
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")
    return True


def clean(s):
    """the words theme.py may hold (the rule, written out here on its own): control characters dropped - white space ones become a
    space -, runs of backslashes and white space -> one space, " -> ', no space at either end"""
    s = "".join((" " if c.isspace() else "") if (c < " " or c == "\x7f") else c for c in s or "")
    return re.sub(r"[\\\s]+", " ", s).replace('"', "'").strip()


@contextlib.contextmanager
def quiet():
    """everything printed inside, kept: (stdout + stderr text) in the list it yields"""
    out = io.StringIO()
    box = []
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        try:
            yield box
        finally:
            box.append(out.getvalue())


def style_dict(tree):
    """the top-level STYLE = {...} of a theme.py: {key: its ast node}"""
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Dict) and any(
                isinstance(t, ast.Name) and t.id == "STYLE" for t in node.targets):
            return {k.value: v for k, v in zip(node.value.keys, node.value.values) if isinstance(k, ast.Constant)}
    return {}


def text_of(node):
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


def demo_title(tree, sid):
    """demo()'s call of <id>_title(ctx, t, 4.0, <title>, ...): its title argument node"""
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == "demo":
            for c in ast.walk(node):
                if isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id == f"{sid}_title" and len(c.args) >= 4:
                    return c.args[3]
    return None


def load(sid):
    """the studio's own loader (user_styles._load = an import of theme.py): (module or None, what it printed, the error or "")"""
    with quiet() as box:
        try:
            mod, err = U._load(sid), ""
        except Exception as e:                                         # noqa: BLE001
            mod, err = None, f"{type(e).__name__}: {e}"
    return mod, box[0], err


def old_scaffold(sid, name, niche):
    """what scaffold() wrote before the fix (its replace chain, as it was)"""
    return R.SCAFFOLD.replace("__ID__", sid).replace("__NAME__", name).replace("__NICHE__", niche or name)


try:
    print("1. scaffold: a hostile name never leaves theme.py's strings")
    CASES = [('"+str(print(1))+"', ""),                                 # the report's shape: code between two strings
             ('a"""b', 'n"""iche'),                                     # closes the docstring
             ("back\\", "niche ends\\"),                                # a backslash before the closing quote
             ("x\nimport os", "y\r\nimport sys"),                       # a new line, then code
             (PROBE40, ""),                                             # the probe's 40 characters (the analyzer's cut)
             ("ctl\x00\x07\x1b[31m\x7fname\ttab\x1c", "nul\x00niche"),  # control characters (a NUL never compiles)
             ("Тайны истории · 歴史の謎", "تاريخ و أسرار")]               # not Latin: kept as it is
    for name, niche in CASES:
        r = U.new_request(name, niche, "", [])
        sid = r["id"]
        with quiet() as box:
            R.scaffold(U.read(sid))
        f = U.path(sid, "theme.py")
        src = open(f, encoding="utf-8").read()
        want_name, want_niche = clean(r["name"]) or sid, clean(r["niche"]) or clean(r["name"]) or sid
        try:
            compile(src, f, "exec")
            tree, err = ast.parse(src), ""
        except (SyntaxError, ValueError) as e:
            tree, err = None, f"{type(e).__name__}: {e}"
        ok(tree is not None, f"{name!a}: theme.py compiles" + (f" - {err}" if err else ""))
        if tree is None:
            continue
        st = style_dict(tree)
        got = (text_of(st.get("name")), text_of(st.get("niche")))
        ok(got == (want_name, want_niche), f"{name!a}: STYLE name / niche are plain texts = the cleaned words {(want_name, want_niche)!a}"
           + ("" if got == (want_name, want_niche) else f" - got {[ast.dump(st.get(k)) if st.get(k) is not None else None for k in ('name', 'niche')]!a}"))
        doc = ast.get_docstring(tree) or ""
        ok(doc.startswith(f"{want_name} - a Video Reaper style (user_styles/{sid}/theme.py"), f"{name!a}: the docstring starts with the name, whole")
        pl = text_of(st.get("planner")) or ""
        ok(pl.startswith(f"STYLE: {want_name}\n- Shots"), f"{name!a}: the planner text's first line holds the name, whole")
        dt = demo_title(tree, sid)
        ok(text_of(dt) == want_name, f"{name!a}: demo()'s title is the name as a plain text" + ("" if text_of(dt) == want_name else f" - {ast.dump(dt) if dt else None!a}"))
        mod, said, err = load(sid)
        ok(mod is not None and not err and not said and mod.STYLE["name"] == want_name,
           f"{name!a}: it loads with the studio's own loader and prints nothing" + ("" if mod is not None and not err and not said else f" - printed {said[:120]!a} {err[:160]!a}"))
        with quiet() as box:
            probs = R.check(U.read(sid), need_preview=False)
        ok(probs == [] and not box[0], f"{name!a}: check() passes it" + ("" if probs == [] and not box[0] else f" - {probs[:2]!a} {box[0][:120]!a}"))

    print("2. a normal name: the very file the old code wrote")
    for name, niche in (("Lemmino style", "history mysteries"), ("Plain channel style", "")):
        r = U.new_request(name, niche, "", [])
        with quiet():
            R.scaffold(U.read(r["id"]))
        new = open(U.path(r["id"], "theme.py"), encoding="utf-8").read()
        ok(new == old_scaffold(r["id"], r["name"], r["niche"]), f"{name!r} (niche {niche!r}): theme.py is byte for byte what the old scaffold wrote")

    print("3. a theme.py written the OLD way from a crafted name: refused, never run")
    marker = "H05-RAN"
    ran = lambda text: re.search(rf"^{marker}\s*$", text, re.M) is not None    # the payload's own line (the refusal QUOTES the code)
    r = U.new_request("old way", "", "", [])
    OLD = r["id"]
    bad = old_scaffold(OLD, f'"+str(print("{marker}"))+"', "")
    open(U.path(OLD, "theme.py"), "w", encoding="utf-8").write(bad)
    try:
        compile(bad, "old", "exec")
        compiles = True
    except (SyntaxError, ValueError):
        compiles = False
    ok(re.search(r'"name": ""\+str\(print\("H05-RAN"\)\)\+""', bad) is not None and compiles,
       "(the old way: the name is code that compiles - what a crafted channel name gave)")
    with quiet() as box:                                               # (done's order: its WARNING lines first, then check -
        w = R.template_warnings(U.read(OLD))                           # a module loaded once is cached: it would not run twice)
    ok(w == [] and not ran(box[0]), "done's first step (its WARNING lines) does not load it")
    with quiet() as box:
        probs = R.check(U.read(OLD), need_preview=False)
    ok(len(probs) >= 1 and all("is code, not a plain text" in p for p in probs) and any("STYLE['name']" in p for p in probs)
       and not ran(box[0]), f"check() refuses it - STYLE['name'] is code - and never loads it (nothing ran) {probs[:1]!a}")
    env = dict(os.environ, YTA_USER_STYLES=US_DIR, YTA_NO_AUTOPILOT="1", PYTHONIOENCODING="utf-8")
    p = subprocess.run([sys.executable, "-m", "app.reaper", "check", OLD], cwd=ROOT, env=env, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=300)
    out = (p.stdout or "") + (p.stderr or "")
    good = p.returncode == 0 and "is code, not a plain text" in out and not ran(out)
    ok(good, f"python -m app.reaper check {OLD}: prints the refusal, the payload never runs (exit {p.returncode})" + ("" if good else f" - {out[-400:]!a}"))
    shutil.rmtree(os.path.join(US_DIR, OLD), ignore_errors=True)      # (studio.motion, imported below, would load it)

    print("4. seed_theme (NICHE MATCH): the name in its docstring and STYLE")
    st = {"name": "Selftest catalog", "planner": "", "templates": [], "plan": {}, "description": "made up", "formats": ["long"],
          "shot_len": "4-6"}
    for name, niche, plain in (('a"""b "+str(print(2))+" c\\', 'n"+str(print(3))+"\x00\n', False),
                               ("My niche copy", "history mysteries", True)):
        r = U.new_request("seed " + ("plain" if plain else "bad"), "x", "", [])
        r = dict(U.read(r["id"]), name=name, niche=niche, base_style="selftest_no_such_base")
        sid = r["id"]
        with quiet():
            R.seed_theme(r, st)
        f = U.path(sid, "theme.py")
        src = open(f, encoding="utf-8").read()
        try:
            compile(src, f, "exec")
            tree, err = ast.parse(src), ""
        except (SyntaxError, ValueError) as e:
            tree, err = None, f"{type(e).__name__}: {e}"
        ok(tree is not None, f"seed {name!a}: theme.py compiles" + (f" - {err}" if err else ""))
        if tree is None:
            continue
        stl = style_dict(tree)
        want = (clean(name) or sid, clean(niche))
        ok((text_of(stl.get("name")), text_of(stl.get("niche"))) == want, f"seed {name!a}: STYLE name / niche are the cleaned words {want!a}")
        ok((ast.get_docstring(tree) or "").startswith(f"{want[0]} - a Video Reaper style tuned"), f"seed {name!a}: the docstring holds the name, whole")
        if plain:
            ok(want == (name, niche) and f'"""{name} - a Video Reaper style tuned' in src, "seed: a normal name and niche are written as they are")
        mod, said, err = load(sid)
        ok(mod is not None and not err and marker not in said and not re.search(r"^[23]$", said, re.M),
           f"seed {name!a}: it loads and nothing of the name runs" + ("" if mod is not None and not err else f" - {err[:160]!a}"))
finally:
    shutil.rmtree(TMP, ignore_errors=True)

if FAILED:
    raise SystemExit(f"{len(FAILED)} FAILED:\n  " + "\n  ".join(FAILED))
print(f"ALL OK ({N[0]} checks)")
