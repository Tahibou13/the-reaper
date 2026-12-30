"""Console tools never stop on a title the console cannot show (2026-11-16, bug mwjt1kab).

    .venv\\Scripts\\python.exe tools\\console_output_selftest.py          -> "ALL OK (N checks)" or the failed checks
    .venv\\Scripts\\python.exe tools\\console_output_selftest.py --module <a copy of studio/nichefinder.py>
                                                                      part 2 only, on that copy (the code before this fix fails it)

The report (a member's Windows PC): `python -m studio.nichefinder saturation "<niche>"` in Claude's console died with
UnicodeEncodeError while it printed the packaging ideas at the very end - an outlier title with a fire emoji - after the scoring
had finished, so the run ended in a traceback instead of its verdict. Claude's console is a pipe, and Python writes a pipe in the
PC's ANSI code page (cp1252 on most PCs) with errors="strict": nichefinder's _log() is a plain print() and its __main__ never turned
on progress.live_output() (line-buffered stdout with errors="replace": what the console cannot show prints as "?"; stderr keeps
Python's own errors="backslashreplace", so an error's text stays readable as \\u escapes - 2026-11-16 review).

1. The guard (reads the code): every `if __name__ == "__main__":` block of studio/**.py and app/**.py - the subpackages too, and a
   package's __main__.py (python -m studio.stickman), whose top-level code is its block (2026-11-16 review: the guard read only
   studio/*.py and app/*.py and said ALL OK while python -m studio.stickman / threed / doc3d / talkfx never called it) - calls
   progress.live_output() - itself, or through a function of its own module that it calls (a shared main()) - or is on ALLOW below
   with a one-line reason (stdout another program reads byte for byte, fixed text only, a file this builder never changes). A stale
   ALLOW entry fails too.
2. `python -m studio.nichefinder saturation "deep sea creatures"` as on that PC, on a cp1252 console (PYTHONIOENCODING=cp1252,
   PYTHONUTF8=0): studio/nichefinder.py is copied into a temp folder (its ROOT = that folder, so its library/ - the cache and the
   result - is the temp one). A first run with YouTube swapped for fake rows (8 channels, one outlier title ends with a fire emoji)
   fills the cache like a check made earlier today; then the member's run (the module's own __main__) reads only that cache - 0
   YouTube calls - and prints its verdict, criteria and packaging ideas: the idea that names the emoji title prints "?" for the
   emoji, the run ends normally (exit 0, its last line) and result.json keeps the full title.
3. More entry points run for real (python -m) on a cp1252 console with a title it cannot show: studio.studiocsv on a member's
   YouTube Studio export, studio.autopilot status (a channel name; YTA_AUTOPILOT_DIR = a temp folder), app.i18n (its language
   list names Arabic).
4. (2026-11-16 review) The package entry points the skills tell Claude to run, for real on a cp1252 console: python -m
   studio.stickman check (an on-screen title with an emoji its layout check shrinks; a plain scene in a folder named in Arabic),
   studio.threed build (the member's channel name with an emoji, from job.json, on a sign), studio.doc3d build (a 2D pill with an
   arrow cp1252 has not), studio.talkfx lint (a beat's value in Russian) and studio.threed.models search (a temp copy; Sketchfab's
   answer - a model named with an emoji - is made here). Each project is a temp folder passed as its path: nothing in projects/.
5. (2026-11-16 review) The Clipping Farm's style agents edit their own shorts with `python -m studio.clipper short <slug> <id> >
   x.json`, an edit, `short <slug> <id> x.json`: on a cp1252 console the round trip keeps every character in clips.json (an emoji,
   Russian, "Cafe" with its accent) - before, live_output() made the dump print "?" and the merge saved it - and the merge reads
   what PowerShell's `>` writes too (a UTF-8 BOM, UTF-16).
6. (2026-11-16 review) stderr after live_output(): an emoji prints as its \\U escape there (stdout: "?"), and python -m
   studio.mapping timeline <project> <a clip in a folder named in Russian> stops with the path readable as \\u escapes.
No network (in part 2 yt_dlp / requests cannot even be imported; parts 1 and 3 read files only; the children of parts 4-6 cannot
open a socket, and part 4's urlopen answers in the child), nothing written into the repo (temp folders only). Never start the
children with python -I / -E: those ignore PYTHONIOENCODING.
"""
import ast, contextlib, glob, io, json, os, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
CONSOLE = {"PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"}   # the member's console: a pipe in the PC's ANSI code page, strict
FIRE = "\U0001F525"
PHRASE = "deep sea creatures"
OUTLIER = "Deep sea creatures of the Mariana Trench " + FIRE   # the outlier the packaging idea names (the report: a fire emoji)
SHOWN = OUTLIER.replace(FIRE, "?")                             # what a cp1252 console shows of it

# __main__ blocks that need no live_output(): "path" (its only block) or "path#k" (its k-th block) -> why, in one line
ALLOW = {
    "app/server.py#1": "an environment tweak before the imports - prints nothing (the studio's start, block 2, calls it)",
    "studio/autoupdate.py": "the main PC's file, never changed by this builder (its _log() lines already survive any character)",
    "studio/bugreport.py": "the main PC's file, never changed by this builder (its main() already sets errors=\"replace\" on stdout)",
    "studio/voice_worker.py": "machine-read stdout: '@@ ' + one JSON object per line that studio.voices parses (inside .venv_voice)",
    "studio/ears_worker.py": "machine-read stdout: one ASCII JSON line per answer to studio.ears (.venv_ears, python -I: no studio)",
    "studio/procprio.py": "prints process ids and priority class names only",
    "studio/cvsafe.py": "ASCII only by design (the face model's path is printed ascii-encoded, the rest is True / False)",
    "studio/vendor.py": "prints a render page's GSAP links: its .html file names and fixed words (no folder)",
    "studio/joblock.py": "prints project slugs (a-z 0-9 by construction), process ids and its fixed job words",
    "studio/ytlock.py": "prints the YouTube lock's process id and its queue tickets' file names (digits)",
    "studio/headcast.py": "prints its own help only (the Head Cast desk is app.headcast, which calls it)",
}   # (a full path is free text too: the tool runs in folders with non-English letters - a tool that prints one calls it)
N, FAILED = [0], []


def ok(cond, what, detail=""):
    N[0] += 1
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)
    if not cond:
        FAILED.append(what)
        if detail.strip():
            print("         " + "\n         ".join(detail.strip().splitlines()[-25:]), flush=True)


# ------------------------------------------------------------------ 1. the guard
def _is_main(test):
    return isinstance(test, ast.Compare) and ast.unparse(test).replace("'", '"') == '__name__ == "__main__"'


def _calls(node):
    return {(c.func.id if isinstance(c.func, ast.Name) else c.func.attr if isinstance(c.func, ast.Attribute) else "")
            for c in ast.walk(node) if isinstance(c, ast.Call)}


def main_blocks(rel):
    """[(k, line, calls live_output?, first call)] of the file's top-level __main__ blocks (k = 1, 2 ... in file order); a block
    counts when it calls live_output() itself or through the module's own functions it calls (main() -> live_output()).
    A package's __main__.py (python -m studio.stickman) runs top to bottom: its top-level code - not its defs - is its one block."""
    tree = ast.parse(open(os.path.join(ROOT, rel), encoding="utf-8").read())
    funcs = {n.name: n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    blocks = [n for n in tree.body if isinstance(n, ast.If) and _is_main(n.test)]
    if os.path.basename(rel) == "__main__.py":             # 2026-11-16 (review): these entry points had no `if __name__` block
        top = [n for n in tree.body if not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
        blocks = [ast.If(test=ast.Constant(True), body=top, orelse=[], lineno=top[0].lineno)] if top else []
    out = []
    for k, b in enumerate(blocks, 1):
        seen, todo, hit = set(), [b], False
        while todo and not hit:
            cs = _calls(todo.pop())
            hit = "live_output" in cs
            for c in cs:
                if c in funcs and c not in seen:
                    seen.add(c); todo.append(funcs[c])
        first = next((sorted(_calls(s)) for s in b.body if _calls(s)), [])
        out.append((k, b.lineno, hit, first))
    return out


PKG_ENTRY = ("studio/stickman/__main__.py", "studio/threed/__main__.py", "studio/threed/models.py", "studio/doc3d/__main__.py",
             "studio/talkfx/__main__.py")      # the package entry points the skills run (stickman, 3d-shorts, 3d-documentary, facecam)


def guard():
    print("1. the guard: every __main__ block of studio/**.py and app/**.py (a package's __main__.py: its top-level code) turns on "
          "progress.live_output() or is on ALLOW with its reason")
    files = sorted(os.path.relpath(p, ROOT).replace("\\", "/") for p in glob.glob(os.path.join(ROOT, "studio", "**", "*.py"), recursive=True)
                   + glob.glob(os.path.join(ROOT, "app", "**", "*.py"), recursive=True))   # 2026-11-16 (review): subpackages too
    bad, stale, keys, n_b, n_live, n_allow, n_f = [], [], set(), 0, 0, 0, 0
    for rel in files:
        bs = main_blocks(rel)
        n_f += bool(bs)
        for k, line, hit, _ in bs:
            key = rel if len(bs) == 1 else f"{rel}#{k}"
            keys.add(key); n_b += 1
            if hit:
                n_live += 1
                if key in ALLOW:
                    stale.append(f"{key}: calls live_output() now - drop it from ALLOW")
            elif (ALLOW.get(key) or "").strip():
                n_allow += 1
            else:
                mod = rel[:-3].replace("/", ".").replace(".__main__", "").replace(".__init__", "")
                bad.append(f"{rel}:{line} (python -m {mod})")
    stale += [f"{k}: no such __main__ block" for k in ALLOW if k not in keys]
    ok(not bad, f"{n_b} __main__ blocks in {n_f} files: {n_live} turn on live_output(), {n_allow} on ALLOW"
       + (f" - {len(bad)} do neither (add `from studio.progress import live_output` + `live_output()` first thing, or an ALLOW line "
          f"with its reason):\n" + "\n".join(bad) if bad else ""))
    ok(not stale, "ALLOW names only blocks that exist and do not call it" + ("" if not stale else ":\n" + "\n".join(stale)))
    sub = sorted({k.split("#")[0] for k in keys if k.count("/") > 1})
    ok(set(PKG_ENTRY) <= set(sub), f"it reads the subpackages' entry points too ({len(sub)} files: python -m studio.stickman, "
       f"studio.threed, studio.threed.models, studio.doc3d, studio.talkfx ...)"
       + ("" if set(PKG_ENTRY) <= set(sub) else f" - it never read: {', '.join(sorted(set(PKG_ENTRY) - set(sub)))}"))
    nf = main_blocks("studio/nichefinder.py")
    ok(len(nf) == 1 and nf[0][3] == ["live_output"], f"the bug's own entry point: studio.nichefinder's __main__ calls live_output() "
       f"before anything else (its first call: {nf[0][3] if nf else None})")


# ------------------------------------------------------------------ 2. the member's saturation run (a child process)
def fake_youtube(now):
    """8 format channels of 50 uploads each (~15-25k views); channel 3's 5th upload is the outlier (400k views) titled OUTLIER"""
    topics = ["glowing jellyfish", "giant squid", "anglerfish", "vampire squid", "gulper eel", "sea spider", "dumbo octopus",
              "frilled shark", "barreleye fish", "goblin shark"]
    chans = {}
    for i in range(1, 9):
        cid = f"UCdeepSeaFake{i:02d}".ljust(24, "x")
        vids = []
        for k in range(50):
            vid = f"ds{i:02d}{k:02d}".ljust(11, "x")
            top = (i, k) == (3, 4)
            vids.append({"id": vid, "title": OUTLIER if top else f"Deep sea creatures: the {topics[(i + k) % len(topics)]} ({k + 1})",
                         "view_count": 400_000 if top else 15_000 + (k * 397 + i * 911) % 10_000, "duration": 600 + k,
                         "timestamp": int(now - (2 + 9 * k) * 86400), "channel_id": cid, "channel": f"Abyss Channel {i}",
                         "url": f"https://www.youtube.com/watch?v={vid}"})
        chans[cid] = {"name": f"Abyss Channel {i}", "subs": 40_000 + 15_000 * i, "videos": vids}
    return chans


def child_nichefinder(module, events_p, *args):
    """the member's console: a warm-up run with fake YouTube rows fills the copy's cache, then `python -m studio.nichefinder <args>`
    = the copy run as __main__ (its ROOT = the temp folder), reading that cache only"""
    import importlib.util, runpy, traceback
    ev = {"enc": sys.stdout.encoding, "errors": sys.stdout.errors, "warm": None, "crash": None, "errors_after": None}
    sys.modules["yt_dlp"] = None                           # no request can leave this PC: importing them fails at once
    sys.modules["requests"] = None
    import studio                                          # noqa: F401  (the licence: the parent passed it, a child reads the verdict)
    try:
        sp = importlib.util.spec_from_file_location("nichefinder_warmup", module)
        W = importlib.util.module_from_spec(sp); sp.loader.exec_module(W)
        yt = fake_youtube(time.time())

        def flat(url, n):                                  # yt-dlp's flat answers: a channel's upload list, else a search
            for cid, c in yt.items():
                if url.startswith(f"https://www.youtube.com/channel/{cid}/"):
                    return {"channel": c["name"], "channel_follower_count": c["subs"],
                            "entries": [dict(v) for v in c["videos"]] if url.endswith("/videos") else []}
            if "faceless niche" in url or "niche reveal" in url:
                return {"entries": [{"id": f"calmocean{j:02d}", "title": "Calm ocean sounds for sleep", "view_count": 5_000,
                                     "duration": 3600, "timestamp": int(time.time() - 40 * 86400), "channel": "Calm Ocean"}
                                    for j in range(3)]}
            return {"entries": [dict(v) for c in yt.values() for v in c["videos"][:4]][:n]}
        W._flat = flat
        with contextlib.redirect_stdout(io.StringIO()):
            W.saturation(PHRASE)
        cache = os.path.join(W.LIB, "cache")
        ev["warm"] = {d: len(os.listdir(os.path.join(cache, d))) for d in ("search", "light") if os.path.isdir(os.path.join(cache, d))}
        shutil.rmtree(os.path.join(W.LIB, "saturation"), ignore_errors=True)   # the cache keeps the data, never this verdict
        sys.argv = [module, *args]
        runpy.run_path(module, run_name="__main__")
    except BaseException as e:                             # noqa: BLE001 - SystemExit too: the parent reads what went wrong
        if not (isinstance(e, SystemExit) and e.code in (None, 0)):
            traceback.print_exc()
            ev["crash"] = f"{type(e).__name__}: {e}"
    finally:
        try:
            sys.stdout.flush()
        except Exception:                                  # noqa: BLE001
            pass
        ev["errors_after"] = sys.stdout.errors
        with open(events_p, "w", encoding="utf-8") as f:
            json.dump(ev, f, ensure_ascii=False)
    sys.exit(1 if ev["crash"] else 0)


def saturation_run(src):
    print(f"2. python -m studio.nichefinder saturation \"{PHRASE}\" on a cp1252 console: an outlier title with an emoji ({src})")
    tmp = tempfile.mkdtemp(prefix="yta_console_nf_")
    try:
        mod = os.path.join(tmp, "studio", "nichefinder.py")     # the copy's ROOT = tmp: its library/nichefinder is tmp's
        os.makedirs(os.path.dirname(mod)); shutil.copy(src, mod)
        ev_p = os.path.join(tmp, "events.json")
        env = {k: v for k, v in os.environ.items() if k not in CONSOLE}
        env.update(CONSOLE, YTA_NO_YT_LOCK="1")                # (nothing to lock: no request leaves the PC)
        p = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), "--child", "nichefinder", mod, ev_p, "saturation", PHRASE],
                           env=env, cwd=tmp, capture_output=True, timeout=900)
        out, err = p.stdout.decode("cp1252", "replace"), p.stderr.decode("cp1252", "replace")
        ev = json.load(open(ev_p, encoding="utf-8")) if os.path.exists(ev_p) else {}
        ok(ev.get("enc") == "cp1252" and ev.get("errors") == "strict", f"the child's console is cp1252, strict ({ev.get('enc')}, "
           f"{ev.get('errors')}) as on the member's PC - not this PC's own default", err)
        ok(bool(ev.get("warm")) and min(ev["warm"].values() or [0]) >= 1, f"the warm-up filled the copy's cache with the fake rows "
           f"(files: {ev.get('warm')})", err)
        ok(p.returncode == 0 and not ev.get("crash"), f"the saturation run finishes (exit {p.returncode}) - before this fix it died "
           f"with UnicodeEncodeError at its packaging ideas" + (f" ({ev.get('crash')[:120]})" if ev.get("crash") else ""), out + err)
        idea = next((ln for ln in out.splitlines() if ln.startswith("  idea ") and f'"{SHOWN}"' in ln), None)
        ok(idea is not None, "the packaging idea names the outlier with \"?\" in place of the emoji: " + (idea or "(no such line)").strip()[:150],
           out)
        last = out.strip().splitlines()[-1] if out.strip() else ""
        ok(last.startswith("[saturation] 0 YouTube calls (0 failed)"), f"the run ends with its own last line, and it asked YouTube "
           f"nothing: {last[:110]}", out + err)
        res = [os.path.join(dp, f) for dp, _, fs in os.walk(os.path.join(tmp, "library", "nichefinder", "saturation")) for f in fs
               if f == "result.json"]
        r = json.load(open(res[0], encoding="utf-8")) if res else {}
        ok(any(OUTLIER in (i.get("text") or "") for i in r.get("ideas") or []) and r.get("verdict") not in (None, "NO DATA", "INCOMPLETE"),
           f"result.json keeps the full title (only the console shows \"?\"), verdict {r.get('verdict')} {r.get('score')}/100")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ------------------------------------------------------------------ 3. more entry points, run for real
def run_m(module, *args, extra=None):
    """`python -m <module> <args>` from the repo on a cp1252 console -> (exit code, its console text, its stderr)"""
    env = {k: v for k, v in os.environ.items() if k not in CONSOLE}
    env.update(CONSOLE, **(extra or {}))
    p = subprocess.run([sys.executable, "-B", "-m", module, *args], env=env, cwd=ROOT, capture_output=True, timeout=600)
    return p.returncode, p.stdout.decode("cp1252", "replace"), p.stderr.decode("cp1252", "replace")


def more_entry_points():
    print("3. more entry points, run for real on a cp1252 console with a title it cannot show")
    tmp = tempfile.mkdtemp(prefix="yta_console_more_")
    try:
        csv_p = os.path.join(tmp, "Table data.csv")            # a member's own YouTube Studio export (its titles carry emoji)
        with open(csv_p, "w", encoding="utf-8-sig", newline="") as f:
            f.write("Content,Video title,Video publish time,Duration,Views,Watch time (hours),Subscribers,Impressions,"
                    "Impressions click-through rate (%)\r\n"
                    "Total,,,,12000,300,40,150000,4.1\r\n"
                    f"dSeaFire001,{OUTLIER},\"Oct 1, 2026\",612,9000,210,30,100000,4.5\r\n"
                    "dSeaPlain02,Giant squid caught on camera,\"Sep 20, 2026\",540,3000,90,10,50000,3.5\r\n")
        code, out, err = run_m("studio.studiocsv", csv_p)
        ok(code == 0 and "Traceback" not in err and f"'title': '{SHOWN}'" in out, f"python -m studio.studiocsv <a Studio export>: "
           f"its rows print, the emoji title as \"?\" (exit {code})", out + err)
        ap = os.path.join(tmp, "autopilot"); os.makedirs(ap)
        cid = "UCdeepSeaFake01".ljust(24, "x")
        with open(os.path.join(ap, "state.json"), "w", encoding="utf-8") as f:
            json.dump({"channel": {"name": "Abyss Facts " + FIRE, "cid": cid, "url": f"https://www.youtube.com/channel/{cid}"},
                       "mode": "tracker", "tracking": False}, f, ensure_ascii=False)
        code, out, err = run_m("studio.autopilot", "status", extra={"YTA_AUTOPILOT_DIR": ap})
        ok(code == 0 and "Traceback" not in err and "channel Abyss Facts ? (" in out and "TRACKER ONLY" in out,
           f"python -m studio.autopilot status: the channel's name with \"?\" for its emoji, then the rest (exit {code})", out + err)
        code, out, err = run_m("app.i18n")
        ok(code == 0 and "Traceback" not in err and "ar (???????)" in out and "Deutsch" in out,
           f"python -m app.i18n: its help lists every language, Arabic's name as \"?\" (exit {code})", out + err)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ------------------------------------------------------------------ 4.-6. the 2026-11-16 review
ARABIC = "\u0645\u0633\u062a\u0646\u062f\u0627\u062a"       # "Documents" in Arabic: a member's OneDrive folder (studio/cvsafe.py's bug)
RUSSIAN = "\u043e\u0434\u0438\u043d \u043c\u0438\u043b\u043b\u0438\u043e\u043d"   # "one million"
OLEG = "\u041e\u043b\u0435\u0433"                           # a Windows user name in Russian
SF_NAME = "Old barrel " + FIRE + " game-ready"             # a Sketchfab model's name, by OLEG
NONET = ("import socket\n"                                  # the children's sitecustomize.py (on PYTHONPATH): no socket opens
         "def _no(*a, **k):\n    raise OSError('console_output_selftest: no network in this test')\n"
         "socket.socket.connect = _no\nsocket.socket.connect_ex = _no\nsocket.create_connection = _no\nsocket.getaddrinfo = _no\n")


def cp(s, errors="replace"):
    """what a cp1252 console shows of s (stdout after live_output(): "replace"; stderr: "backslashreplace")"""
    return s.encode("cp1252", errors).decode("cp1252")


def _wj(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


def _nonet(tmp):
    """the children's extra env: PYTHONPATH = a folder whose sitecustomize.py blocks every socket, no automatic sound effects"""
    d = os.path.join(tmp, "_nonet")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "sitecustomize.py"), "w", encoding="utf-8") as f:
        f.write(NONET)
    return {"PYTHONPATH": d, "YTA_NO_AUTO_SFX": "1"}


def child_models(copy, events_p, *args):
    """`python -m studio.threed.models <args>` = a temp copy of studio/threed/models.py run as __main__ (its REPO = the temp folder:
    its library/3d holds a small Poly Haven catalog, so it asks Poly Haven nothing); Sketchfab's search is answered here - one model
    named with an emoji, by OLEG - and any other request fails at once"""
    import runpy, traceback, urllib.request
    ev = {"crash": None, "urls": []}

    def fake_urlopen(req, timeout=None, **k):
        url = getattr(req, "full_url", str(req))
        ev["urls"].append(url.split("?")[0])
        if url.startswith("https://api.sketchfab.com/v3/search"):
            rows = [{"uid": "f" * 32, "name": SF_NAME, "user": {"displayName": OLEG}, "likeCount": 120, "faceCount": 4000,
                     "animationCount": 0, "viewerUrl": ""}] if "license=cc0&" in url else []
            return io.BytesIO(json.dumps({"results": rows}).encode())
        raise OSError("console_output_selftest: no request leaves this PC")
    urllib.request.urlopen = fake_urlopen
    import studio                                          # noqa: F401  (the licence: the parent passed it - the copy's require() finds it)
    try:
        sys.argv = [copy, *args]
        runpy.run_path(copy, run_name="__main__")
    except BaseException as e:                             # noqa: BLE001 - SystemExit too: the parent reads what went wrong
        if not (isinstance(e, SystemExit) and e.code in (None, 0)):
            traceback.print_exc()
            ev["crash"] = f"{type(e).__name__}: {e}"
    finally:
        try:
            sys.stdout.flush()
        except Exception:                                  # noqa: BLE001
            pass
        with open(events_p, "w", encoding="utf-8") as f:
            json.dump(ev, f, ensure_ascii=False)
    sys.exit(1 if ev["crash"] else 0)


def package_entry_points():
    print("4. the package entry points the skills run (python -m studio.stickman / threed / threed.models / doc3d / talkfx), for real "
          "on a cp1252 console")
    tmp = tempfile.mkdtemp(prefix="yta_console_pkg_")
    try:
        net = _nonet(tmp)
        title = "THE RICHEST MAN ON EARTH " + FIRE              # an on-screen title the layout check shrinks: its WARNING quotes it
        st = os.path.join(tmp, "stick_emoji")
        _wj(os.path.join(st, "scene.json"), {"duration": 4, "beats": [{"t": 0, "set": "street", "items": [
            {"type": "text", "text": title, "x": 540, "y": 420, "size": 140}]}]})
        code, out, err = run_m("studio.stickman", "check", st, extra=net)
        ok(code == 0 and "Traceback" not in err and f"WARNING beat 0 '{cp(title)}'" in out and f"-> {os.path.join(st, 'hf')}" in out,
           f"python -m studio.stickman check <a title with an emoji>: its WARNING shows \"?\", the page is built (exit {code})", out + err)
        sp = os.path.join(tmp, ARABIC, "stick_plain")           # every build prints its page's path: a folder named in Arabic
        _wj(os.path.join(sp, "scene.json"), {"duration": 4, "beats": [{"t": 0, "set": "street", "items": [
            {"type": "text", "text": "90%", "x": 540, "y": 420, "size": 140}]}]})
        code, out, err = run_m("studio.stickman", "check", sp, extra=net)
        ok(code == 0 and "Traceback" not in err and f"-> {cp(os.path.join(sp, 'hf'))}" in out
           and os.path.isfile(os.path.join(sp, "hf", "index.html")),
           f"python -m studio.stickman check <a project in a folder named in Arabic>: its path prints with \"?\", the page is built "
           f"(exit {code})", out + err)
        td = os.path.join(tmp, "threed_emoji")                  # the member's channel name (job.json: the page's field) on a sign
        _wj(os.path.join(td, "job.json"), {"options": {"channel": "Abyss Facts " + FIRE}})
        _wj(os.path.join(td, "scene.json"), {"duration": 6, "actors": [{"id": "board", "model": "proc:sign", "sub": "@mychannel", "x": 0,
            "z": 0, "show": 4.6}], "cams": [{"t": 0, "pos": [0, 1.6, 7], "look": {"actor": "board", "y": 1}, "fov": 40}]})
        code, out, err = run_m("studio.threed", "build", td, extra=net)
        ok(code == 0 and "Traceback" not in err and 'placeholder "@mychannel" -> "Abyss Facts ?"' in out
           and f"-> {os.path.join(td, 'hf')}" in out,
           f"python -m studio.threed build <a channel name with an emoji>: its sign line shows \"?\", the page is built (exit {code})",
           out + err)
        pill = "Flight 305 \u2192 Seattle"                     # a 2D pill that types in for longer than it stays: its WARNING quotes it
        dd = os.path.join(tmp, "flight305")
        _wj(os.path.join(dd, "doc.json"), {"title": "Flight 305", "duration": 6, "music": False, "sets": {},
            "shots": [{"t": 0, "set": "black"}], "texts": [{"type": "pill", "t": 1.0, "until": 1.5, "anim": "type", "text": pill}]})
        code, out, err = run_m("studio.doc3d", "build", dd, extra=net)     # a folder as the slug: projects/<it> = that folder
        ok(code == 0 and "Traceback" not in err and f"WARNING pill '{cp(pill)}'" in out and f"[doc3d] built {os.path.join(dd, 'hf')}" in out,
           f"python -m studio.doc3d build <a pill with an arrow>: its WARNING shows \"?\", the page is built (exit {code})", out + err)
        tf = os.path.join(tmp, "head_ru")                       # the lint echoes a beat's own value: a number written in Russian
        _wj(os.path.join(tf, "facecam.json"), {"aspect": "9:16", "beats": [{"type": "talkfx", "fx": "glass-graph", "at": "growth",
                                                                            "dur": 2.5, "to": RUSSIAN}]})
        code, out, err = run_m("studio.talkfx", "lint", tf, extra=net)
        ok(code == 0 and "Traceback" not in err and f"to='{cp(RUSSIAN)}'" in out and "1 talkfx beat(s), 1 problem(s)" in out,
           f"python -m studio.talkfx lint <a value in Russian>: its problem line shows \"?\", the lint ends (exit {code})", out + err)
        mod = os.path.join(tmp, "models", "studio", "threed", "models.py")   # the copy's REPO = tmp/models: its own library/3d
        os.makedirs(os.path.dirname(mod))
        shutil.copy(os.path.join(ROOT, "studio", "threed", "models.py"), mod)
        _wj(os.path.join(tmp, "models", "library", "3d", ".polyhaven_models.json"),
            {f"plank_{i:02d}": {"name": f"Wooden plank {i}", "tags": ["wood", "plank"], "categories": ["props"]} for i in range(30)})
        ev_p = os.path.join(tmp, "models_events.json")
        env = {k: v for k, v in os.environ.items() if k not in CONSOLE and k != "SKETCHFAB_TOKEN"}
        env.update(CONSOLE, **net, SKETCHFAB_TOKEN="console-selftest-not-a-token")    # (never sent: the child answers Sketchfab itself)
        p = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), "--child", "models", mod, ev_p, "search", "old", "barrel"],
                           env=env, cwd=tmp, capture_output=True, timeout=600)
        out, err = p.stdout.decode("cp1252", "replace"), p.stderr.decode("cp1252", "replace")
        ev = json.load(open(ev_p, encoding="utf-8")) if os.path.exists(ev_p) else {}
        ok(p.returncode == 0 and not ev.get("crash") and cp(SF_NAME) in out and f"Sketchfab (CC0) by {cp(OLEG)}" in out,
           f"python -m studio.threed.models search old barrel: the Sketchfab model named with an emoji prints with \"?\" (exit "
           f"{p.returncode}; asked only {sorted(set(ev.get('urls') or []))})", out + err)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def clipper_round_trip():
    print("5. the Clipping Farm's style agents: `python -m studio.clipper short <slug> <id> > x.json`, an edit, `short <slug> <id> "
          "x.json` on a cp1252 console")
    tmp = tempfile.mkdtemp(prefix="yta_console_clip_")
    try:
        env = {k: v for k, v in os.environ.items() if k not in CONSOLE}
        env.update(CONSOLE, **_nonet(tmp))
        pj = os.path.join(tmp, "zz")                            # a folder as the slug: projects/<it> = this temp folder
        cj = os.path.join(pj, "clips.json")
        shorts = [{"id": "c1", "title": "He quit live on air " + FIRE, "segments": [[12.0, 41.5]], "emph": ["quit"],
                   "fx": [{"type": "emoji", "a": 14.0, "b": 15.2, "char": "\U0001F62C", "x": 820, "y": 700, "in": "slam"}]},
                  {"id": "c2", "title": "\u041f\u043e\u0447\u0435\u043c\u0443 \u043e\u043d \u0443\u0448\u0451\u043b", "segments": [[50.0, 80.5]],
                   "emph": ["\u0443\u0448\u0451\u043b"], "fx": []},
                  {"id": "c3", "title": "Caf\u00e9 owner *quits* live", "segments": [[90.0, 120.5]], "emph": ["caf\u00e9"], "fx": []}]
        _wj(cj, {"style": "pop", "shorts": shorts})            # the main agent wrote it (Claude's Write tool: UTF-8)

        def short(*a, stdout=subprocess.PIPE):
            return subprocess.run([sys.executable, "-B", "-m", "studio.clipper", "short", pj, *a], env=env, cwd=ROOT, stdout=stdout,
                                  stderr=subprocess.PIPE, timeout=600)

        def saved(sid):
            return next((s for s in json.load(open(cj, encoding="utf-8"))["shorts"] if s["id"] == sid), None)
        for s, new_end, what in ((shorts[0], 40.9, "an emoji in its title and an emoji fx"), (shorts[1], 79.9, "its title in Russian"),
                                 (shorts[2], 119.9, "\"Cafe\" with its accent: cp1252 has it, UTF-8 reads it differently")):
            x = os.path.join(tmp, f"x_{s['id']}.json")
            with open(x, "wb") as fh:                           # `> x.json`: the child's stdout IS the file
                r1 = short(s["id"], stdout=fh)
            xb = open(x, "rb").read()
            with open(x, "wb") as fh:                           # the agent's edit: the segment ends 0.6 s earlier
                fh.write(xb.replace(json.dumps(s["segments"][0][1]).encode(), json.dumps(new_end).encode()))
            r2 = short(s["id"], x)
            want, got = dict(s, segments=[[s["segments"][0][0], new_end]]), saved(s["id"])
            ok(r1.returncode == 0 and r2.returncode == 0 and got == want, f"short {s['id']} ({what}): the edit is saved, every character "
               f"kept (dump exit {r1.returncode}, x.json {'ASCII' if xb.isascii() else 'NOT ASCII'}, merge exit {r2.returncode}; title "
               f"now {json.dumps((got or {}).get('title'))})", (r1.stderr + r2.stderr).decode("cp1252", "replace"))
        for enc in ("utf-8-sig", "utf-16"):                     # PowerShell's `>`: UTF-8 with a BOM (this PC), UTF-16 (PowerShell 5.1)
            want = dict(saved("c1") or shorts[0], title=f"He quit live on air {FIRE} ({enc})")
            x = os.path.join(tmp, f"x_ps_{enc}.json")
            with open(x, "w", encoding=enc) as f:
                json.dump(want, f, indent=1, ensure_ascii=False)
            r = short("c1", x)
            ok(r.returncode == 0 and saved("c1") == want, f"the merge reads a file PowerShell's `>` wrote ({enc}, a BOM first): exit "
               f"{r.returncode}", r.stderr.decode("cp1252", "replace"))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def stderr_escapes():
    print("6. stderr after live_output(): what the console cannot show prints as its \\u escape there (stdout: \"?\")")
    tmp = tempfile.mkdtemp(prefix="yta_console_err_")
    try:
        net = _nonet(tmp)
        env = {k: v for k, v in os.environ.items() if k not in CONSOLE}
        env.update(CONSOLE, **net)
        code = (f"import sys; sys.path.insert(0, {ROOT!r}); from studio.progress import live_output; live_output(); "
                "print('out ' + chr(0x1F525)); print('err ' + chr(0x1F525), file=sys.stderr); "
                "print('modes', sys.stdout.errors, sys.stderr.errors, sys.stdout.line_buffering, sys.stderr.line_buffering)")
        p = subprocess.run([sys.executable, "-B", "-c", code], env=env, cwd=tmp, capture_output=True, timeout=300)
        out, err = p.stdout.decode("cp1252", "replace"), p.stderr.decode("cp1252", "replace")
        ok(p.returncode == 0 and "out ?" in out and "err \\U0001f525" in err and "modes replace backslashreplace True True" in out,
           f"live_output(): an emoji prints \"?\" on stdout and \\U0001f525 on stderr, both line-buffered "
           f"({' | '.join(out.strip().splitlines()[-1:] + err.strip().splitlines()[-1:])})", out + err)
        proj = os.path.join(tmp, "demo")
        os.makedirs(proj)
        clip = os.path.join(tmp, OLEG, "clip.mp4")              # a clip in a folder named in Russian, not there
        code, out, err = run_m("studio.mapping", "timeline", proj, clip, extra=net)
        ok(code == 1 and "Traceback" not in err and f"no such file: {cp(clip, 'backslashreplace')}" in err,
           f"python -m studio.mapping timeline <project> <a clip in a folder named in Russian>: it stops with the path readable as "
           f"\\u escapes (exit {code}): {err.strip()[-90:]}", out + err)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    from studio import progress                            # the licence check, once (its children only read the verdict)
    progress.live_output()                                 # this test's own lines never crash a cp1252 console either
    if "--module" in sys.argv:
        saturation_run(os.path.abspath(sys.argv[sys.argv.index("--module") + 1]))
    else:
        guard()
        saturation_run(os.path.join(ROOT, "studio", "nichefinder.py"))
        more_entry_points()
        package_entry_points()
        clipper_round_trip()
        stderr_escapes()
    if FAILED:
        raise SystemExit(f"{len(FAILED)} FAILED of {N[0]} checks:\n  " + "\n  ".join(f[:160] for f in FAILED))
    print(f"ALL OK ({N[0]} checks)")


if __name__ == "__main__":
    if sys.argv[1:3] == ["--child", "nichefinder"]:
        child_nichefinder(*sys.argv[3:])
    elif sys.argv[1:3] == ["--child", "models"]:
        child_models(*sys.argv[3:])
    else:
        main()
