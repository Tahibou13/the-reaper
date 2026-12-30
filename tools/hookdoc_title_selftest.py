"""Selftest: a Viet Documentary clip whose YouTube title the console cannot show is never FAILED (studio/hookdoc.py, report mw6f23x3).

    .venv\\Scripts\\python.exe tools\\hookdoc_title_selftest.py         -> "ALL OK (N checks)" or the first failed check
    .venv\\Scripts\\python.exe tools\\hookdoc_title_selftest.py --module <a copy of hookdoc.py>   the same checks on that copy
                                                                     (the code before this fix fails them)

2026-11-07, a member's Windows PC: Claude's console there is a pipe, and Python writes a pipe in the PC's ANSI code page (cp1252 on
most PCs, cp1256 Arabic, cp1258 Vietnamese). `hookdoc clips` printed each clip's title INSIDE the try that catches download
errors: a title with a character outside that code page (an emoji, a fullwidth colon, CJK brackets, Vietnamese letters) raised
there AFTER the mp4 had downloaded, the clip said "FAILED 'charmap' codec can't encode ..." and got no transcript (no captions, no
sentence to pick), and `hookdoc words` crashed on such a word. Now only the download is inside that try, the title line prints "?"
for what the console cannot show, and hookdoc's __main__ turns on progress.live_output() (as rushes / fetch / linkdl do).

No network, no WhisperX, nothing written into the repo: studio/hookdoc.py is copied into a temp folder (its ROOT = that folder, so
its projects/ is the temp one) and run there in child processes whose console is forced to cp1252 (this PC may default to UTF-8,
which hides the bug - and never start them with python -I / -E: those ignore PYTHONIOENCODING), with a fake yt-dlp (a 1 s clip
made by ffmpeg), fake proxy lanes, a fake download mark (no research/.yt.downloads file) and a fake transcriber.
"""
import contextlib, io, json, os, shutil, subprocess, sys, tempfile, time, types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
CONSOLE = "cp1252:surrogateescape"                         # what Python gives a pipe on a cp1252 Windows PC (Claude's Bash tool)
SLUG = "hd-title-test"
TITLES = {                                                 # video id -> the title the fake yt-dlp gives (None = no title)
    "FWCOLON0001": "Breaking\uff1a scientists finally read the Codex Gigas",              # U+FF1A fullwidth colon (the report)
    "EMOJI000002": "The Voynich manuscript finally decoded \U0001F631",                   # an emoji
    "CJKBRKT0003": "\u300cThe Lost City\u300d full documentary",                          # CJK corner brackets
    "VIETNAM0004": "B\u00ed \u1ea9n Codex Gigas: cu\u1ed1n s\u00e1ch c\u1ee7a qu\u1ef7",     # Vietnamese letters
    "ASCII000005": "Plain ASCII title: the expedition of 1933",                          # always fine
    "CP1252OK006": "Caf\u00e9 \u2013 \u201cthe last witness\u201d speaks\u2026",           # accents, dash, curly quotes, ellipsis: IN cp1252
    "NOTITLE0007": None,                                                                  # yt-dlp gave no title
}
DEAD = "DEADVIDEO08"                                       # its download really fails: FAILED, no mp4, no transcript
SPECS = [f"{v}:c{k + 1}" for k, v in enumerate(TITLES)] + [f"{DEAD}:c{len(TITLES) + 1}"]
GOOD = [s.split(":")[1] for s in SPECS[:-1]]               # c1 .. c7: they download
DEAD_NAME = SPECS[-1].split(":")[1]
TONE = "tone.mp4"                                          # the 1 s clip every fake download copies (made once in the temp folder)
WORDS = [{"w": "Tokyo", "s": 0.0, "e": 0.4}, {"w": "\u6771\u4eac.", "s": 0.4, "e": 0.9}]   # a word outside cp1252 (for `words`)


# ------------------------------------------------------------------ one child process = the member's console
def child(mode, events_p, module, *args):
    """mode main = exactly `python -m studio.hookdoc <args>` (the copy's ROOT = the temp folder); import / stringio = clips(<args>)
    called from Python (no __main__, so no live_output()), stringio with stdout swapped for an io.StringIO (autopilot_selftest (p))"""
    ev = {"enc": sys.stdout.encoding, "errors": sys.stdout.errors, "extract": [], "mark": [], "downloads": [], "transcribed": [],
          "crash": None, "captured": None}
    import studio                                          # the licence check (the parent passed it: a child only reads its verdict)
    mark = [0]

    @contextlib.contextmanager
    def downloading(what):                                 # the download mark, counted (the real one writes research/.yt.downloads)
        mark[0] += 1
        try:
            yield
        finally:
            mark[0] -= 1

    class YoutubeDL:                                       # yt-dlp: a "download" = the 1 s clip copied to the clip's mp4
        def __init__(self, o=None):
            self.o = o or {}

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def extract_info(self, url, *a, **k):
            vid = url.rsplit("=", 1)[1]
            ev["extract"].append(vid); ev["mark"].append(mark[0] > 0)
            if vid == DEAD:
                raise Exception(f"ERROR: [youtube] {vid}: Video unavailable")
            shutil.copy(os.path.join(os.path.dirname(events_p), TONE), self.o["outtmpl"].replace("%(ext)s", "mp4"))
            ev["downloads"].append(vid)
            return {"title": TITLES[vid], "channel": "Test Channel"}

    def transcribe(audio, slug):                           # WhisperX: words.json where the real one writes it (cwd = ROOT)
        ev["transcribed"].append(slug.rsplit("/", 1)[-1] if os.path.exists(audio) else "NO WAV " + slug)
        d = os.path.join("projects", slug); os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "words.json"), "w", encoding="utf-8") as f:
            json.dump({"words": WORDS}, f)
        return os.path.join(d, "words.json")

    fakes = {"yt_dlp": {"YoutubeDL": YoutubeDL},
             "studio.ytlock": {"downloading": downloading},
             "studio.netproxy": {"run_lane": lambda what="a download", wait=None: contextlib.nullcontext(),
                                 "check": lambda: "",      # the download proxy works (or none is set)
                                 "lane_cookies": lambda: "",   # (its lane has no login of its own: a cookies.txt copy per clip)
                                 "apply": lambda o, force_direct=False: o, "explain": lambda e, n=160: str(e)[:n]},
             "studio.transcribe": {"transcribe": transcribe}}
    for name, attrs in fakes.items():
        m = types.ModuleType(name); m.__dict__.update(attrs); sys.modules[name] = m
        if name.startswith("studio."):
            setattr(studio, name.split(".", 1)[1], m)
    sleep = time.sleep
    time.sleep = lambda s: None if s >= 1 else sleep(s)    # no 8 s pause between clips (short retry waits stay)
    try:
        if mode == "main":
            import runpy
            sys.argv = [module, *args]
            runpy.run_path(module, run_name="__main__")
        else:
            import importlib.util
            sp = importlib.util.spec_from_file_location("hookdoc_under_test", module)
            HD = importlib.util.module_from_spec(sp); sp.loader.exec_module(HD)
            if mode == "stringio":
                buf = io.StringIO()
                try:
                    with contextlib.redirect_stdout(buf):
                        HD.clips(args[0], list(args[1:]))
                finally:
                    ev["captured"] = buf.getvalue()
            else:
                HD.clips(args[0], list(args[1:]))
    except BaseException as e:                             # noqa: BLE001 - SystemExit too: the parent reads what went wrong
        if not (isinstance(e, SystemExit) and e.code in (None, 0)):
            import traceback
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


# ------------------------------------------------------------------ the checks
N, RUN = [0], [0]
TMP = MOD = None


def ok(cond, what, detail=""):
    N[0] += 1
    print(("  ok  " if cond else "FAILED: ") + what)
    if not cond:
        if detail.strip():
            print("    " + "\n    ".join(detail.strip().splitlines()[-25:]))
        sys.exit(1)


def run(mode, *args):
    """one child process on a cp1252 console -> (exit code, its console text, its stderr, what it recorded)"""
    RUN[0] += 1
    ev_p = os.path.join(TMP, f"events_{RUN[0]}.json")
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONIOENCODING", "PYTHONUTF8")}
    env["PYTHONIOENCODING"] = CONSOLE
    p = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), "--child", mode, ev_p, MOD, *args],
                       env=env, cwd=TMP, capture_output=True, timeout=600)
    ev = {}
    if os.path.exists(ev_p):
        with open(ev_p, encoding="utf-8") as f:
            ev = json.load(f)
    return p.returncode, p.stdout.decode("cp1252", "replace"), p.stderr.decode("cp1252", "replace"), ev


def main():
    global TMP, MOD
    from studio import progress                            # the licence check, once (its children only read the verdict)
    progress.live_output()                                 # this test's own lines never crash a cp1252 console either
    src = (os.path.abspath(sys.argv[sys.argv.index("--module") + 1]) if "--module" in sys.argv
           else os.path.join(ROOT, "studio", "hookdoc.py"))
    TMP = tempfile.mkdtemp(prefix="yta_hookdoc_title_")
    try:
        MOD = os.path.join(TMP, "studio", "hookdoc.py")    # the copy's ROOT = TMP: its projects/ is TMP/projects
        os.makedirs(os.path.dirname(MOD)); shutil.copy(src, MOD)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=frequency=440:duration=1", "-c:a", "aac",
                        os.path.join(TMP, TONE)], check=True)
        proj = lambda slug, *a: os.path.join(TMP, "projects", slug, *a)
        has_words = lambda slug, n: os.path.exists(proj(slug, "clipwords", n, "words.json"))
        print("testing", src)

        print("1. python -m studio.hookdoc clips on a cp1252 console (Claude's Bash tool on a member's Windows PC)")
        code, out, err, ev = run("main", "clips", SLUG, *SPECS)
        ok(ev.get("enc") == "cp1252", f"the child's console is cp1252 ({ev.get('enc')}, {ev.get('errors')}) as on the member's PC, "
           "not this PC's own default", err)
        ok(code == 0 and not ev.get("crash"), "the clips command finishes (exit 0)", out + err)
        ok(not [n for n in GOOD if f"{n} FAILED" in out], "no clip that downloaded says FAILED (a fullwidth colon, an emoji, CJK "
           "brackets, Vietnamese letters, no title at all)", out)
        ok(ev.get("transcribed") == GOOD and all(has_words(SLUG, n) for n in GOOD),
           "every downloaded clip got its transcript, once (clipwords/<name>/words.json)", out)
        ok("c1 - Breaking? scientists finally read the Codex Gigas" in out and "c6 - " + TITLES["CP1252OK006"] in out,
           "the title line shows ? only for what cp1252 cannot show (accents, dashes, curly quotes print as they are)", out)
        with open(proj(SLUG, "src", "clips.json"), encoding="utf-8") as f:
            reg = json.load(f)
        ok(sorted(reg) == sorted(GOOD) and all(reg[s.split(":")[1]]["title"] == TITLES[s.split(":")[0]] for s in SPECS[:-1]),
           "clips.json registers every downloaded clip with its FULL title (only the console line shows ?)")
        ok(f"{DEAD_NAME} FAILED ERROR: [youtube] {DEAD}: Video unavailable" in out and DEAD_NAME not in reg
           and not os.path.exists(proj(SLUG, "src", DEAD_NAME + ".mp4")) and not has_words(SLUG, DEAD_NAME)
           and DEAD_NAME not in ev.get("transcribed", []), "a download that really fails still says FAILED: no mp4, not registered, "
           "no transcript", out)
        ok(ev.get("extract") == [s.split(":")[0] for s in SPECS] and all(ev.get("mark") or [False]),
           "every download runs inside the download mark (the Autopilot tracker reads no YouTube meanwhile)")
        code, out, err, ev = run("main", "clips", SLUG, *SPECS)
        ok(code == 0 and ev.get("downloads") == [] and ev.get("transcribed") == [] and ev.get("extract") == [DEAD],
           "a 2nd run downloads nothing again and transcribes nothing twice (only the dead video is tried again)", out + err)

        print("2. python -m studio.hookdoc words on a transcript with a word cp1252 cannot show")
        os.makedirs(proj(SLUG, "clipwords", "w1"))
        with open(proj(SLUG, "clipwords", "w1", "words.json"), "w", encoding="utf-8") as f:
            json.dump({"words": WORDS}, f)
        code, out, err, ev = run("main", "words", SLUG, "w1")
        ok(code == 0 and "Tokyo ??." in out, "hookdoc words prints that word as ? (it crashed with UnicodeEncodeError)", out + err)

        print("3. clips() called from Python (no __main__, so no live_output): the title line itself never fails a clip")
        code, out, err, ev = run("import", SLUG + "-import", *SPECS)
        ok(code == 0 and not [n for n in GOOD if f"{n} FAILED" in out] and all(has_words(SLUG + "-import", n) for n in GOOD)
           and "c1 - Breaking? scientists" in out, "a cp1252 stdout: every downloaded clip transcribed, its title line with ?", out + err)
        code, out, err, ev = run("stringio", SLUG + "-stringio", *SPECS)
        cap = ev.get("captured") or ""
        ok(code == 0 and "c1 - " + TITLES["FWCOLON0001"] in cap and f"{DEAD_NAME} FAILED" in cap
           and all(has_words(SLUG + "-stringio", n) for n in GOOD), "stdout = io.StringIO (no encoding, as autopilot_selftest (p)): "
           "full titles, every downloaded clip transcribed, the dead one FAILED", cap + err)
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    print(f"ALL OK ({N[0]} checks)")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--child"]:
        child(*sys.argv[2:])
    else:
        main()
