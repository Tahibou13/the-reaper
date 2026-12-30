# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL. Proprietary software; see LICENSE.
"""The Editor + the Niche window open by themselves when Claude starts (app/autostart.py, the hook in .claude/settings.json,
app/static/appwin.js, GET /api/windows, the Editor's Settings tick, the Start menu entries of app/shortcut.py - 2026-12-01). Its own
folders only (a temp projects/, a temp Start menu, a temp desktop) - never this PC's projects, settings or network, and NO real
window: every studio start and every window launch goes through the code's own stand-ins (AO=, browser=, launch=, fallback=), the
hook's line runs a fake python, the pages' script runs in node on a stand-in page.

    .venv\\Scripts\\python.exe tools\\autostart_selftest.py      -> "ALL OK (N checks)" or every failed check, then "N FAILED"

  1. the files: the licence lines, CRLF
  2. the setting: on by default, off / on / status (the console), its file in projects/
  3. who opens nothing: the setting off, a cloud session, a claude -p run, the studio's night run, no desktop (SSH, Linux without a
     display, a Windows service)
  4. the 10-minute rule: one run in 10 minutes, a lock that a dead run left, 8 sessions started at once -> ONE run
  5. the studio's side: beats / byes / app windows / another PC's page / old pages; .windows.json
  6. the run with a faked studio and faked windows: what is open is never opened twice (an app window counts, a tab only without
     Edge / Chrome), the studio started the app.open way (never a restart) and waited for, an old studio, no answer, a young studio
     waits for the windows that were open before it only when one said so since this PC started - and NOTHING on stdout / stderr
  7. the module as a process: `python -m app.autostart` prints nothing, exits 0
 7b. an Editor window open already: python -m app.editor open <slug> and the studio's Editor tab point it at the video (no second
     window; --new, a tab only, no Edge / Chrome, an older studio); the desktop icon / Start menu entry always opens one
  8. the hook: valid JSON, every old key byte for byte, no "shell" key, the line's guards - run in bash (a fake python), and in
     PowerShell exactly as Claude Code runs it on a PC without Git Bash
  9. the Start menu entries (a temp folder) + the niche kind of app/shortcut.py
 10. appwin.js in node: the beat, the bye, the retry, app=1 only in an app window (full screen keeps what it was), the pin tip
     once on Windows (none on macOS: an app window's Dock icon is the browser's)
 11. the pages, the language lines (all 7 files), the API (Flask's test client), the docs, What's new"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, io, json, os, re, shutil, socket, subprocess, sys, tempfile, threading, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)
N = {"ok": 0, "bad": 0}
TMP = tempfile.mkdtemp(prefix="autostart_selftest_")
PROJ = os.path.join(TMP, "projects")
LANGS = ("en", "de", "es", "pt-BR", "fr", "nl", "ar")
NOTICE = "The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL. Proprietary software; see LICENSE."
REAL = [os.path.join(ROOT, "projects", n) for n in (".autostart.json", ".autostart_run.json", ".autostart.log", ".windows.json")]
REAL_BEFORE = {p: os.path.exists(p) for p in REAL}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)
    return bool(cond)


def read(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as fh:
        return fh.read()


def raw(*p):
    with open(os.path.join(ROOT, *p), "rb") as fh:
        return fh.read()


# ---------------------------------------------------------------- before the modules load: their folders are this test's, the network is off
os.environ["YTA_AUTOSTART_PROJECTS"] = PROJ
os.environ["YTA_SHORTCUT_PROJECTS"] = os.path.join(TMP, "sc_state")
for _k, _sub in (("YTA_SCRIPT_LAB", "lab"), ("YTA_USER_STYLES", "user_styles"), ("YTA_AUTOPILOT_DIR", "autopilot"),
                 ("YTA_ANIMBUILDER_DIR", "animbuilder"), ("YTA_VIDEOPOST_DIR", "videopost"), ("YTA_LIVE_MEMORY_DIR", "live"),
                 ("YTA_SMARTLIB_DIR", "smart"), ("YTA_TEAM_HOME", "team"), ("YTA_TASTE_DIR", "taste"), ("YTA_SCENEMEM_DIR", "scenemem")):
    os.environ[_k] = os.path.join(TMP, _sub)
os.environ["YTA_NO_AUTOPILOT"] = "1"
os.environ["YTA_CLOUDKEYS_ENV"] = os.path.join(TMP, "cloud.env")
_real_connect = socket.socket.connect


def _no_net(*a, **k):
    raise OSError("network is off in this selftest")


socket.socket.connect = socket.socket.connect_ex = _no_net

from app import autostart as AS                               # noqa: E402

DESK = os.environ.get("YTA_DESKTOP")


class Clock:
    """a stand-in for time.sleep: it only counts"""

    def __init__(self):
        self.naps = []

    def __call__(self, s):
        self.naps.append(round(float(s), 1))


class FakeAO:
    """app.open as the run sees it: running / start / _http - no studio is ever started, no port is ever opened"""
    WAITING = "waiting"
    PORT = 8765

    def __init__(self, up=True, start=True, answers=None, up_after=None):
        self.up, self.start_ans, self.answers, self.calls = up, start, list(answers or []), []
        self.up_after = up_after                          # running() turns True after this many more asks (a studio that starts slowly)

    def running(self, port=None):
        self.calls.append("running")
        if not self.up and self.up_after is not None:
            self.up_after -= 1
            if self.up_after < 0:
                self.up = True
        return self.up

    def start(self, port=None):
        self.calls.append("start")
        if self.start_ans is True:
            self.up = True
        return self.start_ans

    def _http(self, path, data=None, port=None, timeout=5):
        self.calls.append(("http", path, data))
        return self.answers.pop(0) if len(self.answers) > 1 else (self.answers[0] if self.answers else (0, {}))


def ans(editor=0, niche=0, apps=None, up=500.0):
    apps = apps if apps is not None else {"editor": editor, "nicheapp": niche}
    return 200, {"open": {"editor": editor, "nicheapp": niche}, "apps": apps, "up": up, "alive": AS.ALIVE_S}


def fresh():
    shutil.rmtree(PROJ, ignore_errors=True)
    os.makedirs(PROJ)
    with AS._WLOCK:
        for w in AS._PAGES:
            AS._PAGES[w].clear()
        AS._SEEN_AT.clear()


def captured(fn, *a, **k):
    """fn(*a, **k) -> (its value, what it wrote on stdout, on stderr)"""
    o, e = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(o), contextlib.redirect_stderr(e):
        v = fn(*a, **k)
    return v, o.getvalue(), e.getvalue()


def git_bash():
    """Windows: Git Bash's bash.exe (never WSL's System32\\bash.exe) | None; elsewhere: sh"""
    if os.name != "nt":
        return shutil.which("bash") or shutil.which("sh")
    c = [os.environ.get("CLAUDE_CODE_GIT_BASH_PATH") or ""]
    g = shutil.which("git")
    if g:
        base = os.path.dirname(os.path.dirname(g))                     # ...\Git\cmd\git.exe -> ...\Git
        c += [os.path.join(base, "bin", "bash.exe"), os.path.join(base, "usr", "bin", "bash.exe")]
    c += [os.path.expandvars(r"%ProgramFiles%\Git\bin\bash.exe"), os.path.expandvars(r"%LocalAppData%\Programs\Git\bin\bash.exe")]
    return next((p for p in c if p and os.path.isfile(p) and "system32" not in p.lower()), None)


try:
    # ================================================================================================ 1. the files
    print("1. the files")
    ME, PY, JS = read("tools", "autostart_selftest.py"), read("app", "autostart.py"), read("app", "static", "appwin.js")
    ok(PY.splitlines()[0].startswith("# " + NOTICE) and ME.splitlines()[0].startswith("# " + NOTICE) and JS.splitlines()[0].startswith("// " + NOTICE),
       "the licence notice is line 1 of app/autostart.py, app/static/appwin.js and this test")
    LIC = re.compile(r'"""\r?\nimport os as _yo, sys as _ys; [^\n]*\n(?:#[^\n]*\n)?from yta_license import require as _yta_require; _yta_require\(\)')
    ok(all(LIC.search(s) for s in (PY, ME)), "app/autostart.py and this test run the licence check right after their docstring (a run the gate stops opens nothing)")
    for rel in (("app", "autostart.py"), ("app", "static", "appwin.js"), ("tools", "autostart_selftest.py"), ("app", "shortcut.py"),
                ("app", "editor_api.py"), ("app", "server.py"), ("app", "static", "editor.html"), ("app", "static", "editor.js"),
                ("app", "static", "nicheapp.html"), ("library", "whatsnew.json"), (".claude", "skills", "editor-window", "SKILL.md"),
                ("app", "editor.py"), ("app", "static", "tabs.js"), ("app", "static", "nicheapp.js")):
        b = raw(*rel)
        ok(b.count(b"\n") == b.count(b"\r\n") > 0, f"{'/'.join(rel)}: CRLF line ends only (this checkout's)")
    sj = raw(".claude", "settings.json")
    ok(sj.count(b"\n") == sj.count(b"\r\n") > 0 and not sj.endswith(b"\n"), ".claude/settings.json: CRLF, no line end after its last brace (as it was)")

    # ================================================================================================ 2. the setting
    print("2. the setting")
    fresh()
    ok(AS.PROJ == PROJ and AS.is_on() is True and not os.path.exists(os.path.join(PROJ, AS.SETTING)), "ON by default (no file yet)")
    v, out, err = captured(AS.main, ["off"])
    st = json.load(open(os.path.join(PROJ, AS.SETTING), encoding="utf-8"))
    ok(v == 0 and AS.is_on() is False and st.get("on") is False and "no longer open by themselves" in out and "app.autostart on" in out and not err,
       f"off: saved in projects/{AS.SETTING}, said in one plain line with the way back")
    v2, out2, _ = captured(AS.main, ["status"])
    ok(v2 == 0 and "OFF" in out2 and "app.autostart on" in out2 and "none yet" in out2, "status: OFF, how to bring it back, no run yet")
    v3, out3, _ = captured(AS.main, ["on"])
    ok(v3 == 0 and AS.is_on() is True and "open by themselves again" in out3 and "app.autostart off" in out3, "on: back on, and how to stop it")
    v4, out4, _ = captured(AS.main, ["sometimes"])
    v5, out5, _ = captured(AS.main, ["--help"])
    ok(v4 == 2 and v5 == 0 and "python -m app.autostart off" in out4 and out5 == out4, "a word it does not know: its how-to (exit 2); --help: the same (exit 0)")
    open(os.path.join(PROJ, AS.SETTING), "w").write("{broken")
    ok(AS.is_on() is True, "a broken setting file reads as the default (ON) - never a crash")

    # ================================================================================================ 3. who opens nothing
    print("3. who opens nothing")
    fresh()
    real_session = AS._win_session
    try:
        AS._win_session = lambda: 1
        ok(AS.why_not({}, "win32") == "" and AS.why_not({}, "darwin") == "" and AS.why_not({"DISPLAY": ":0"}, "linux") == "",
           "a member at the screen (Windows, macOS, Linux with a display): it may open")
        ok(AS.why_not({"CLAUDE_CODE_REMOTE": "true"}, "win32") == "remote" and AS.why_not({"CLAUDE_CODE_REMOTE": "TRUE "}, "darwin") == "remote"
           and AS.why_not({"CLAUDE_CODE_REMOTE": "false"}, "win32") == "", "a cloud / remote session (CLAUDE_CODE_REMOTE=true): nothing")
        ok(AS.why_not({"CLAUDE_CODE_ENTRYPOINT": "sdk-cli"}, "win32") == "print"
           and all(AS.why_not({"CLAUDE_CODE_ENTRYPOINT": e}, "win32") == "" for e in ("cli", "claude-desktop", "claude-vscode", "sdk-ts")),
           "a claude -p run (entrypoint sdk-cli): nothing - the terminal, the desktop app, VS Code and the SDK's hosts do open")
        ok(AS.why_not({"YTA_NIGHT_RUN": "ab12"}, "win32") == "night", "the studio's own night run (YTA_NIGHT_RUN): nothing - nobody at the screen")
        ok(AS.why_not({"SSH_CONNECTION": "1.2.3.4 5 6.7.8.9 22"}, "darwin") == "no_desktop" and AS.why_not({"SSH_TTY": "/dev/pts/1"}, "win32") == "no_desktop"
           and AS.why_not({}, "linux") == "no_desktop" and AS.why_not({"WAYLAND_DISPLAY": "wayland-0"}, "linux") == "",
           "no desktop: an SSH session, Linux without a display")
        AS._win_session = lambda: 0
        ok(AS.why_not({}, "win32") == "no_desktop", "a Windows service (session 0): nothing")
        AS._win_session = lambda: None
        ok(AS.why_not({}, "win32") == "", "a Windows session that cannot be read: a desktop (the usual case)")
        AS.set_on(False)
        ok(AS.why_not({}, "darwin") == "off", "the setting off: nothing (it is asked first)")
        AS.set_on(True)
    finally:
        AS._win_session = real_session

    # ================================================================================================ 4. the 10-minute rule
    print("4. the 10-minute rule")
    fresh()
    T0 = 1_900_000_000.0
    ok(AS.claim(T0) == "" and AS.claim(T0 + 5) == "debounce" and AS.claim(T0 + AS.DEBOUNCE_S - 1) == "debounce" and AS.claim(T0 + AS.DEBOUNCE_S + 1) == "",
       "one run in 10 minutes: the first takes its turn, one 5 s or 9 min 59 s later does not, one after 10 minutes does")
    fresh()
    ok(AS.claim(T0) == "" and AS.claim(T0 - 3) == "debounce" and AS.claim(T0 - AS.DEBOUNCE_S - 60) == "",
       "a record a moment ahead of the clock still counts; one far ahead (the clock was set back) never blocks for good")
    lock = os.path.join(PROJ, AS.LOCK)
    open(lock, "w").close()
    ok(AS.claim(T0 + 5000) == "busy" and os.path.exists(lock), "another run takes its turn this very moment (its lock): this one opens nothing")
    os.utime(lock, (time.time() - 3600, time.time() - 3600))
    ok(AS.claim(T0 + 5000) == "" and not os.path.exists(lock), "a lock left by a run that died (older than a minute) is taken away - the run goes on")
    fresh()
    got, gate = [], threading.Barrier(8)

    def racer():
        gate.wait()
        got.append(AS.claim(T0))

    ths = [threading.Thread(target=racer) for _ in range(8)]
    for th in ths:
        th.start()
    for th in ths:
        th.join(30)
    ok(len(got) == 8 and got.count("") == 1 and all(g in ("", "busy", "debounce") for g in got),
       f"8 sessions started at the same moment: ONE run takes its turn ({sorted(got)})")
    fresh()
    open(os.path.join(PROJ, AS.RUN), "w").write("not json")
    nb = time.time()
    ok(AS.claim(nb) == "debounce" and AS.claim(nb + AS.DEBOUNCE_S + 5) == "", "a broken run record counts from its time on disk: it blocks 10 minutes at most, never for good")

    # ================================================================================================ 5. the studio's side: GET /api/windows
    print("5. the studio's side")
    fresh()
    a1 = AS.windows("editor", None, "abcd1234", app=True, up=12.34, now=T0)
    a2 = AS.windows("nicheapp", None, "tab00001", app=False, now=T0 + 1)
    ok(a1["open"] == {"editor": 1, "nicheapp": 0} and a1["apps"] == {"editor": 1, "nicheapp": 0} and a1["up"] == 12.3 and a1["alive"] == AS.ALIVE_S
       and a2["open"] == {"editor": 1, "nicheapp": 1} and a2["apps"] == {"editor": 1, "nicheapp": 0},
       "a beat: that page is open - in an app window of its own (app) or not (a tab, the Browser pane)")
    seen = json.load(open(os.path.join(PROJ, AS.SEEN), encoding="utf-8"))
    ok(seen == {"editor": T0, "nicheapp": T0 + 1}, f"projects/{AS.SEEN}: when each window last said it was open")
    AS.windows("editor", None, "abcd1234", app=True, now=T0 + 5)
    ok(json.load(open(os.path.join(PROJ, AS.SEEN), encoding="utf-8"))["editor"] == T0, "... written at most once a window every 20 s")
    bad = [AS.windows("editor", None, p, app=True, now=T0 + 6)["open"]["editor"] for p in ("../x", "A" * 20, "ab", None, 7, "abc/1234")]
    other = AS.windows("editor", None, "zzzz9999", app=True, here=False, now=T0 + 6)
    ok(bad == [1] * 6 and other["open"]["editor"] == 1 and AS.windows("nope", None, "abcd9999", now=T0 + 6)["open"] == {"editor": 1, "nicheapp": 1},
       "a page id that is no id, a window that is no window, a page of ANOTHER device: never counted")
    ok(AS.windows(None, "editor", "abcd1234", now=T0 + 7)["open"]["editor"] == 0, "a bye: that page closed - at once, no wait")
    AS.windows("editor", None, "page0001", app=True, now=T0)
    ok(AS.windows(now=T0 + AS.ALIVE_S - 1)["apps"]["editor"] == 1 and AS.windows(now=T0 + AS.ALIVE_S + 1)["apps"]["editor"] == 0,
       f"a page that stopped saying so (closed with no bye: a crash) counts {AS.ALIVE_S} s, then no more")
    AS.windows(now=T0 + 3 * AS.ALIVE_S)
    ok(not AS._PAGES["editor"] and not AS._PAGES["nicheapp"], "old pages are forgotten (the list never grows)")
    for i in range(40):
        AS.windows("editor", None, f"pg{i:06d}", now=T0 + i)
    ok(len(AS._PAGES["editor"]) == 32 and "pg000039" in AS._PAGES["editor"] and "pg000000" not in AS._PAGES["editor"], "at most 32 pages a window: the oldest beat goes")

    # ================================================================================================ 6. the run, faked studio + faked windows
    print("6. the run (a faked studio, faked windows)")
    from app import editor as E                                # noqa: E402
    from app import nicheapp as NA                             # noqa: E402
    EDGE = ("Microsoft Edge", [r"C:\Edge\msedge.exe"])
    launched, tabs = [], []
    ENV = {"DISPLAY": ":0"}                                    # (a member at the screen - on Linux too)

    def go(ao, browser=lambda: EDGE, env=None, now=None, boot=None, clock=None):
        """one run with stand-ins -> (its word, the launches, the tabs, stdout, stderr)"""
        del launched[:], tabs[:]
        clock = clock or Clock()
        v, out, err = captured(AS.run, env=ENV if env is None else env, now=now, AO=ao, browser=browser, launch=launched.append,
                               fallback=tabs.append, sleep=clock, boot=boot)
        return v, list(launched), list(tabs), out, err

    real_session = AS._win_session
    AS._win_session = lambda: 1
    try:
        ED_URL, NA_URL = E.window_url(None, 8765), NA.window_url(None, 8765)
        fresh()
        ao = FakeAO(answers=[ans()])
        v, ln, tb, out, err = go(ao)
        ok(v == "opened" and ln == [EDGE[1] + [f"--app={ED_URL}"], EDGE[1] + [f"--app={NA_URL}"]] and not tb and "start" not in ao.calls
           and ("http", "/api/windows", None) in ao.calls,
           "nothing open: the Editor window, then the Niche window, each in an app window of its own (Edge --app=) - the studio was running: not started")
        ok(not out and not err, "... and NOTHING on stdout / stderr")
        rec = json.load(open(os.path.join(PROJ, AS.RUN), encoding="utf-8"))
        log = open(os.path.join(PROJ, AS.LOG), encoding="utf-8").read()
        ok(rec.get("did") == "opened" and rec.get("opened") == ["editor", "nicheapp"] and "Editor window open" in log and "Niche window open" in log,
           f"what it did is in projects/{AS.RUN} and projects/{AS.LOG}")
        ok(isinstance(rec.get("at"), (int, float)) and abs(rec["at"] - time.time()) < 60, "... with the time its turn was taken (the 10-minute rule counts from there)")
        v, ln, tb, out, err = go(FakeAO(answers=[ans()]))
        ok(v == "debounce" and not ln and not tb and not out and not err,
           f"a second session less than 10 minutes later: nothing opens (the 10-minute rule) ({v}, {ln}, {tb})")
        real_read = AS._read
        AS._read = lambda name: None                           # (a read refused for a moment: another program holds the file)
        try:
            v2, ln2, *_ = go(FakeAO(answers=[ans()]))
            AS._done("open", "", (), at=12345.0)
        finally:
            AS._read = real_read
        ok(v2 == "debounce" and not ln2 and json.load(open(os.path.join(PROJ, AS.RUN), encoding="utf-8")).get("at") == 12345.0,
           "a run record that cannot be read at that moment still counts (its time on disk) - and a run's own record is written whole, never losing its time")
        fresh()
        v, ln, *_ = go(FakeAO(answers=[ans(editor=1, apps={"editor": 1, "nicheapp": 0})]))
        ok(v == "opened" and ln == [EDGE[1] + [f"--app={NA_URL}"]], "the Editor window is open already: only the Niche window opens")

        class MacE:                                            # app.editor as the run sees it, on a Mac with Chrome (its own words for the rest)
            asked = []
            window_url, _own_window, _launch = staticmethod(E.window_url), staticmethod(E._own_window), staticmethod(lambda c: None)

            @staticmethod
            def app_browser(background=False):
                MacE.asked.append(background)
                return "Google Chrome", E._mac_open("Google Chrome", background)

        fresh()
        mac_ln = []
        v, out, err = captured(AS.run, env=ENV, AO=FakeAO(answers=[ans()]), E=MacE, launch=mac_ln.append, fallback=tabs.append, sleep=Clock())
        ok(v == "opened" and MacE.asked == [True] and mac_ln == [["open", "-g", "-na", "Google Chrome", "--args", f"--app={u}"] for u in (ED_URL, NA_URL)]
           and not out and not err,
           "macOS: the windows that open when Claude starts open in the BACKGROUND (open -g -na <browser> --args --app=<url>) - Chrome / Edge "
           "is not brought to the front, the member's chat keeps the keyboard")
        ok(E._mac_open("Google Chrome") == ["open", "-na", "Google Chrome", "--args"] and E._mac_open("Microsoft Edge", True) == ["open", "-g", "-na", "Microsoft Edge", "--args"]
           and "browser = browser or (lambda: E.app_browser(background=True))" in PY,
           "... only there: a window the member asks for (app.editor open, the desktop icon) still comes to the front (open -na)")
        fresh()
        ao = FakeAO(answers=[ans(editor=2, niche=1)])
        v, ln, tb, *_ = go(ao)
        ok(v == "open" and not ln and not tb and json.load(open(os.path.join(PROJ, AS.RUN), encoding="utf-8"))["did"] == "open",
           "both open already: nothing opens (never a second window)")
        fresh()
        v, ln, tb, *_ = go(FakeAO(answers=[ans(editor=1, niche=1, apps={"editor": 0, "nicheapp": 1})]))
        ok(v == "opened" and ln == [EDGE[1] + [f"--app={ED_URL}"]],
           "the Editor only in a browser tab or Claude's Browser pane (not its own window): the Editor window opens - the Niche window is open")
        fresh()
        v, ln, tb, *_ = go(FakeAO(answers=[ans(editor=1, niche=0, apps={"editor": 0, "nicheapp": 0})]), browser=lambda: None)
        ok(v == "opened" and not ln and tb == [NA_URL], "no Edge / Chrome on this PC: a tab counts as the window - only the Niche window opens, in the default browser")
        fresh()
        ao = FakeAO(answers=[(404, {})])
        v, ln, tb, out, err = go(ao)
        log = open(os.path.join(PROJ, AS.LOG), encoding="utf-8").read()
        ok(v == "old_studio" and not ln and not tb and "app.open --restart" in log and not out and not err and "start" not in ao.calls,
           "a studio with code from before GET /api/windows: nothing opens (it cannot say what is open) - the log says: restart it; never restarted here")
        fresh()
        v, ln, tb, *_ = go(FakeAO(answers=[(0, {})]))
        ok(v == "no_answer" and not ln and not tb, "the studio does not answer: nothing opens")
        # the studio is started the way app.open starts it - never a restart, never a second studio
        fresh()
        ao = FakeAO(up=False, start=True, answers=[ans(up=500)])
        v, ln, *_ = go(ao)
        ok(v == "opened" and ao.calls.count("start") == 1 and len(ln) == 2 and not any(isinstance(c, tuple) and c[1] == "/api/restart" for c in ao.calls),
           "the studio is not running: started ONCE through app.open's own start (no --restart), then the windows")
        fresh()
        ao, clk = FakeAO(up=False, start=FakeAO.WAITING, answers=[ans(up=500)], up_after=3), Clock()
        v, ln, *_ = go(ao, clock=clk)
        ok(v == "opened" and ao.calls.count("start") == 1 and clk.naps == [5, 5, 5] and len(ln) == 2,
           f"a studio that waits for the GPU install: waited for (every 5 s), then the windows - started once ({clk.naps})")
        fresh()
        ao, clk = FakeAO(up=False, start=FakeAO.WAITING, answers=[ans()]), Clock()
        v, ln, tb, *_ = go(ao, clock=clk)
        ok(v == "slow_studio" and ao.calls.count("start") == 1 and sum(clk.naps) == AS.START_WAIT_S and not ln and not tb,
           f"... still not up after {AS.START_WAIT_S} s more: nothing opens (no window on a page that is not there), never a second start")
        fresh()
        ao = FakeAO(up=False, start=False)
        v, ln, tb, *_ = go(ao)
        ok(v == "no_studio" and ao.calls.count("start") == 1 and not ln and not tb and not any(isinstance(c, tuple) for c in ao.calls),
           "the studio did not start: nothing opens (studio_server.log says why)")
        # a young studio: the windows that were open before it get GRACE_S to say so - only when one said so since this PC started
        fresh()
        now = time.time()
        json.dump({"editor": now - 30}, open(os.path.join(PROJ, AS.SEEN), "w"))
        ao, clk = FakeAO(answers=[ans(up=10), ans(editor=1, up=AS.GRACE_S + 1)]), Clock()
        v, ln, *_ = go(ao, boot=now - 3600, clock=clk)
        ok(v == "opened" and clk.naps == [AS.GRACE_S - 10] and ln == [EDGE[1] + [f"--app={NA_URL}"]]
           and sum(1 for c in ao.calls if isinstance(c, tuple)) == 2,
           f"a studio 10 s old, and a window said it was open since this PC started: it waits {AS.GRACE_S - 10} s, asks again - the Editor said so: only the Niche window opens")
        fresh()
        json.dump({"editor": now - 7200}, open(os.path.join(PROJ, AS.SEEN), "w"))
        ao, clk = FakeAO(answers=[ans(up=4)]), Clock()
        v, ln, *_ = go(ao, boot=now - 3600, clock=clk)
        ok(v == "opened" and not clk.naps and len(ln) == 2, "a young studio, and no window said so since this PC started (a fresh boot): no wait - both open at once")
        fresh()
        json.dump({"editor": now - 7200}, open(os.path.join(PROJ, AS.SEEN), "w"))
        AS_booted = AS.booted
        AS.booted = lambda: None
        try:
            ok(AS.said_since_boot() is True and AS.said_since_boot(now - 3600) is False, "this PC's start time unknown: the careful way (the wait)")
        finally:
            AS.booted = AS_booted
        b = AS.booted()
        ok(b is None or (0 < b < time.time()), f"this PC's start time is read (or unknown): {b and time.strftime('%Y-%m-%d %H:%M', time.localtime(b))}")
        # who opens nothing - no studio asked, no turn taken
        for env, word in (({"CLAUDE_CODE_REMOTE": "true"}, "remote"), ({"YTA_NIGHT_RUN": "x"}, "night"), ({"CLAUDE_CODE_ENTRYPOINT": "sdk-cli"}, "print"),
                          ({"SSH_CONNECTION": "a b c d"}, "no_desktop")):
            fresh()
            ao = FakeAO(answers=[ans()])
            v, ln, tb, out, err = go(ao, env=env)
            ok(v == word and not ao.calls and not ln and not tb and not os.path.exists(os.path.join(PROJ, AS.RUN)) and not out and not err,
               f"{word}: the studio is never asked, no turn is taken, nothing opens, nothing is printed")
        fresh()
        AS.set_on(False)
        ao = FakeAO(answers=[ans()])
        v, ln, *_ = go(ao)
        ok(v == "off" and not ao.calls and not ln, "the setting off: nothing")
        AS.set_on(True)
        # the hook's quiet run: whatever is printed (app.open's start says it waits) goes to the log, an error too
        fresh()
        real_run = AS.run
        keep_out, keep_err = sys.stdout, sys.stderr

        def noisy(**k):
            AS.claim()                                         # (as the real run: its turn first, then the studio says it waits ...)
            print("The studio waits for the GPU install ...")
            sys.stderr.write("a warning\n")
            raise RuntimeError("boom")

        AS.run = noisy
        try:
            v, out, err = captured(AS.main, [])
        finally:
            AS.run = real_run
        log = open(os.path.join(PROJ, AS.LOG), encoding="utf-8").read()
        rec = json.load(open(os.path.join(PROJ, AS.RUN), encoding="utf-8")) if os.path.exists(os.path.join(PROJ, AS.RUN)) else {}
        ok(v == 0 and out == "" and err == "" and "The studio waits for the GPU install" in log and "a warning" in log and "stopped: RuntimeError: boom" in log
           and rec.get("why") == "error" and sys.stdout is keep_out and sys.stderr is keep_err,
           "the hook's run (no argument): NOTHING on stdout / stderr - its prints and an error go to the log; exit 0; the streams are given back")
    finally:
        AS._win_session = real_session
    v, out, _ = captured(AS.main, ["status"])
    ok(v == 0 and "Last run:" in out and "stopped on an error" in out, "status names the last run and what it did")

    # ================================================================================================ 7. the module as a process
    print("7. the module as a process (it opens nothing: the setting off / a cloud session, and a fresh 10-minute stamp as a second lock)")
    PY_EXE = sys.executable
    for name, setting, extra in (("the setting off", False, {}), ("a cloud session", True, {"CLAUDE_CODE_REMOTE": "true"})):
        pdir = os.path.join(TMP, "proc_" + str(setting))
        os.makedirs(pdir, exist_ok=True)
        json.dump({"on": setting}, open(os.path.join(pdir, AS.SETTING), "w"))
        json.dump({"at": time.time(), "did": "started"}, open(os.path.join(pdir, AS.RUN), "w"))
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CODE_REMOTE"}
        env.update(YTA_AUTOSTART_PROJECTS=pdir, PYTHONIOENCODING="utf-8", **extra)
        try:
            r = subprocess.run([PY_EXE, "-m", "app.autostart"], cwd=ROOT, env=env, capture_output=True, timeout=180, stdin=subprocess.DEVNULL,
                               creationflags=0x08000000 if os.name == "nt" else 0)
            lg = open(os.path.join(pdir, AS.LOG), encoding="utf-8").read() if os.path.exists(os.path.join(pdir, AS.LOG)) else ""
            want = AS.WHY["off"] if not setting else AS.WHY["remote"]
            ok(r.returncode == 0 and r.stdout == b"" and r.stderr == b"" and want in lg,
               f"python -m app.autostart ({name}): exit 0, NOTHING on stdout / stderr, its reason in the log "
               f"({r.returncode}, {r.stdout[:80]!r}, {r.stderr[:120]!r})")
        except (OSError, subprocess.SubprocessError) as e:
            ok(False, f"python -m app.autostart ({name}) ran ({type(e).__name__})")

    # ================================================================================================ 7b. an Editor window open already
    print("7b. an Editor window open already: app.editor open and the Editor tab show the video in it - no second window")
    ed_keep = E.PROJ
    E.PROJ = os.path.join(TMP, "ed_proj")                      # (open_window checks the request exists: this test's own folder)
    os.makedirs(os.path.join(E.PROJ, "my-video-1"), exist_ok=True)
    open(os.path.join(E.PROJ, "my-video-1", "job.json"), "w").write("{}")
    try:
        said, ln = [], []
        PROJ_OK = (200, {"projects": []})

        def opn(answers, slug="my-video-1", browser=lambda: EDGE, **k):
            """python -m app.editor open <slug> with a faked studio -> (exit code, the studio's asks)"""
            del said[:], ln[:]
            ao = FakeAO(answers=answers)
            v = E.open_window(slug, say=said.append, AO=ao, browser=browser, launch=ln.append, fallback=ln.append, **k)
            return v, [c for c in ao.calls if isinstance(c, tuple)]

        ED1 = EDGE[1] + ["--app=http://localhost:8765/editor#my-video-1"]
        v, hc = opn([PROJ_OK, ans(editor=1, apps={"editor": 1, "nicheapp": 0}), (200, {"seq": 7})])
        ok(v == 0 and not ln and hc[1:] == [("http", "/api/windows", None), ("http", "/api/editor/show", {"slug": "my-video-1"})]
           and "open already - it switches to my-video-1" in said[-1] and "--new" in said[-1],
           "python -m app.editor open <slug> with the Editor window open (the one Claude's start opened): NO second window - that window "
           "is asked to show the video (POST /api/editor/show), and the line says so")
        v, hc = opn([PROJ_OK, ans(editor=1, apps={"editor": 1, "nicheapp": 0})], new=True)
        ok(v == 0 and ln == [ED1] and not any(c[1] == "/api/windows" for c in hc), "--new: a window of its own all the same (the member does not see the open one)")
        v, hc = opn([PROJ_OK, ans(editor=1, apps={"editor": 0, "nicheapp": 0})])
        ok(v == 0 and ln == [ED1] and not any(c[1] == "/api/editor/show" for c in hc),
           "the Editor only in a browser tab / Claude's Browser pane (Edge is here): its own window opens, as when Claude starts")
        v, hc = opn([PROJ_OK, ans(editor=1, apps={"editor": 0, "nicheapp": 0}), (200, {"seq": 8})], browser=lambda: None)
        ok(v == 0 and not ln and hc[-1] == ("http", "/api/editor/show", {"slug": "my-video-1"}), "no Edge / Chrome: the open tab counts - it shows the video, no new tab")
        v, hc = opn([PROJ_OK, ans(editor=1, apps={"editor": 1, "nicheapp": 0}), (404, {})])
        ok(v == 0 and ln == [ED1], "a studio from before the show route (404): a window of its own, as before")
        v, hc = opn([PROJ_OK, ans(editor=2, apps={"editor": 2, "nicheapp": 0})], slug=None)
        ok(v == 0 and not ln and not any(c[1] == "/api/editor/show" for c in hc) and said[-1].startswith("The Editor window is open already: no second window"),
           "open with no video named while a window is open: nothing to show, no second window")
        v, hc = opn([PROJ_OK, (0, {})])
        ok(v == 0 and ln == [ED1], "the studio does not say what is open: a window of its own, as before")
        v, hc = opn([PROJ_OK, ans(editor=1, apps={"editor": 1, "nicheapp": 0})], pane=True)
        ok(v == 0 and not ln and said[-1].startswith("PANE: ") and not any(c[1] == "/api/windows" for c in hc), "--pane: only the PANE line, as before")
        # the running studio's side (the Editor tab, the Niche window's Open the Editor: POST /api/editor/open) - its own record of the beats
        ran, seq0 = [], E.shown()["seq"]
        both = lambda: {"open": {"editor": 1, "nicheapp": 0}, "apps": {"editor": 1, "nicheapp": 0}}       # noqa: E731
        w1 = E.window_here("my-video-1", 8765, browser=lambda: EDGE, launch=ran.append, windows=both)
        sh = E.shown()
        w2 = E.window_here(None, 8765, browser=lambda: EDGE, launch=ran.append, windows=both)
        w3 = E.window_here(None, 8765, browser=lambda: EDGE, launch=ran.append, windows=lambda: {"open": {"editor": 1}, "apps": {"editor": 0}})
        w4 = E.window_here(None, 8765, browser=lambda: None, launch=ran.append, windows=both)
        ok(w1 == "shown" and sh["slug"] == "my-video-1" and sh["seq"] > seq0 and sh["age"] is not None and sh["age"] < 5 and w2 == "shown"
           and E.shown()["seq"] == sh["seq"] and w3 is True and ran == [EDGE[1] + ["--app=http://localhost:8765/editor"]] and w4 is False,
           "the studio's Editor tab with an Editor window open: no second window - it shows the video named (none named: nothing asked); only "
           "a tab open: its own window; no Edge / Chrome: the page's own tab, as before")
        n1, n2 = E.show("my-video-1"), E.show("my-video-1")
        ok(sh["seq"] < n1 < n2 == E.shown()["seq"], "each request gets a bigger number - the same video asked twice too (a page takes each new number once)")
    finally:
        E.PROJ = ed_keep

    # ================================================================================================ 8. the hook
    print("8. the hook (.claude/settings.json)")
    stxt = sj.decode("utf-8")
    try:
        S = json.loads(stxt)
    except ValueError as e:
        S = {}
        ok(False, f".claude/settings.json is valid JSON ({e})")
    ok(set(S) == {"permissions", "hooks"} and stxt == json.dumps(S, indent=1).replace("\n", "\r\n"),
       "valid JSON, two keys (permissions, hooks), written the way it always was (json indent 1, CRLF)")
    old = json.dumps({"permissions": S.get("permissions")}, indent=1).replace("\n", "\r\n")
    allow = (S.get("permissions") or {}).get("allow") or []
    ok(stxt.startswith(old[:-len("\r\n}")] + ",\r\n \"hooks\": {") and allow[:2] == ["Bash(git pull:*)", "Bash(git fetch:*)"] and allow[-1] == "Read(**)"
       and len(allow) == len(set(allow)) == 146,
       f"every old key byte for byte: the permissions block is untouched, the hooks block comes after it ({len(allow)} allow rules)")
    hk = ((S.get("hooks") or {}).get("SessionStart") or [{}])
    h0 = (hk[0].get("hooks") or [{}])[0] if hk and isinstance(hk[0], dict) else {}
    ok(len(S.get("hooks", {})) == 1 and len(hk) == 1 and hk[0].get("matcher") == "startup" and len(hk[0].get("hooks") or []) == 1
       and h0.get("type") == "command" and h0.get("async") is True and h0.get("timeout") == 30,
       "SessionStart, matcher startup (a NEW session only - not resume / clear / compact), a command hook: async, timeout 30")
    ok(set(h0) == {"type", "async", "timeout", "command"} and "shell" not in h0,
       "NO \"shell\" key: Claude Code runs the line in Git Bash where it finds Git Bash, in PowerShell where it does not - with "
       "\"shell\": \"bash\" it refuses the hook there (a red 'hook failed' at every new session on a PC without Git Bash)")
    cmd = h0.get("command") or ""
    ok(cmd == AS.HOOK and "\n" not in cmd, "its command is app/autostart.py's HOOK, one line")
    ok(cmd.startswith("$(exit 0); eval '") and cmd.endswith("; exit 0'") and cmd.count("'") == 2
       and '[ "$CLAUDE_CODE_REMOTE" = true ] && exit 0;' in cmd and 'cd "$CLAUDE_PROJECT_DIR" 2>/dev/null || exit 0;' in cmd
       and cmd.index(".venv/Scripts/python.exe") < cmd.index(".venv/bin/python") and '[ -x "$p" ]' in cmd
       and '"$p" -m app.autostart </dev/null >/dev/null 2>&1 &' in cmd and "${CLAUDE_PROJECT_DIR}" not in cmd,
       "the line's guards: a cloud session = exit 0, the project folder quoted (a path with spaces), Windows' python then macOS', none = "
       "nothing, the module in the background with no output, exit 0 always; PowerShell leaves at its first statement")
    # run the line itself: a fake python (a shell script that writes down how it was called) - no real python, no window
    fake = os.path.join(TMP, "a project folder")
    os.makedirs(os.path.join(fake, ".venv", "bin"), exist_ok=True)
    with open(os.path.join(fake, ".venv", "bin", "python"), "w", newline="\n") as fh:
        fh.write('#!/bin/sh\nsleep 1\necho "$*|$(pwd)" > ran.txt\n')
    os.chmod(os.path.join(fake, ".venv", "bin", "python"), 0o755)
    empty = os.path.join(TMP, "a worktree")
    os.makedirs(empty, exist_ok=True)
    BASH = git_bash()
    if not BASH:
        print("  --   skipped: no Git Bash / sh here (the line is checked as text above)")
    else:
        def sh(proj, **extra):
            env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_CODE_REMOTE",)}
            env.update(CLAUDE_PROJECT_DIR=proj, **extra)
            t0 = time.time()
            r = subprocess.run([BASH, "-c", cmd], env=env, capture_output=True, timeout=60, stdin=subprocess.DEVNULL,
                               creationflags=0x08000000 if os.name == "nt" else 0)
            return r, time.time() - t0

        ran = os.path.join(fake, "ran.txt")
        r, took = sh(fake)
        for _ in range(40):
            if os.path.exists(ran):
                break
            time.sleep(0.25)
        txt = open(ran, encoding="utf-8").read().strip() if os.path.exists(ran) else ""
        ok(r.returncode == 0 and r.stdout == b"" and r.stderr == b"" and took < 5 and txt.startswith("-m app.autostart|") and txt.endswith("a project folder"),
           f"bash: the module runs in the project folder (a path with spaces) in the background - the line itself returns at once ({took:.1f} s), says nothing, exit 0 ({txt!r})")
        if os.path.exists(ran):
            os.remove(ran)
        r, _t = sh(fake, CLAUDE_CODE_REMOTE="true")
        time.sleep(2)
        ok(r.returncode == 0 and r.stdout == b"" and r.stderr == b"" and not os.path.exists(ran), "bash, a cloud session: nothing runs, exit 0, no word")
        r, _t = sh(empty)
        ok(r.returncode == 0 and r.stdout == b"" and r.stderr == b"", "bash, a folder with no .venv (a worktree, a PC not set up): nothing, exit 0, no word")
        r, _t = sh(os.path.join(TMP, "no such folder"))
        ok(r.returncode == 0 and r.stdout == b"" and r.stderr == b"", "bash, a project folder that is not there: nothing, exit 0, no word")
    # PowerShell, the way Claude Code runs a hook with no "shell" where it finds no Git Bash (checked in Claude Code 2.1.330): pwsh
    # first, else Windows PowerShell; -NoProfile -NonInteractive -ExecutionPolicy Bypass -Command <the line> + its own exit-code line
    PSS = [p for p in dict.fromkeys(shutil.which(n) for n in ("pwsh", "powershell")) if p] if os.name == "nt" else []
    if not PSS:
        print("  --   skipped: no PowerShell here")
    os.makedirs(os.path.join(fake, ".venv", "Scripts"), exist_ok=True)
    open(os.path.join(fake, ".venv", "Scripts", "python.exe"), "w").close()     # (Windows' own path: there, but nothing runs it)
    for PS in PSS:
        env = dict(os.environ, CLAUDE_PROJECT_DIR=fake)
        line = cmd + "\n; if (-not $?) { if ($LASTEXITCODE -eq 2) { exit 2 } }"
        t0 = time.time()
        r = subprocess.run([PS, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", line], env=env, capture_output=True,
                           timeout=120, stdin=subprocess.DEVNULL, creationflags=0x08000000)
        took = time.time() - t0
        time.sleep(1.5)
        ok(r.returncode == 0 and r.stdout == b"" and r.stderr == b"" and not os.path.exists(os.path.join(fake, "ran.txt")),
           f"{os.path.basename(PS)}, as Claude Code calls it on a PC without Git Bash (its flags + its exit-code line): exit 0, no word, "
           f"nothing runs ({r.returncode}, {took:.1f} s, {r.stderr[:100]!r})")

    # ================================================================================================ 9. the Start menu entries + the niche kind
    print("9. the Start menu entries (a temp folder) and the niche kind")
    from app import shortcut as SC                              # noqa: E402
    sm, desk = os.path.join(TMP, "Start Menu", "Programs"), os.path.join(TMP, "desk")
    os.makedirs(sm, exist_ok=True)
    os.makedirs(desk, exist_ok=True)
    env_keep = {k: os.environ.get(k) for k in ("YTA_STARTMENU", "YTA_DESKTOP")}
    sc_keep = (SC.PROJ, SC.STATE)
    os.environ["YTA_STARTMENU"], os.environ["YTA_DESKTOP"] = sm, desk
    SC.PROJ, SC.STATE = os.path.join(TMP, "sc_state"), os.path.join(TMP, "sc_state", ".shortcuts.json")
    made = []

    def fake_make(path, kind):
        made.append((os.path.basename(path), kind))
        open(path, "w").close()

    try:
        stray = os.path.join(sm, "Another App" + SC.EXT)
        open(stray, "w").close()
        ps = SC.menu(True, make=fake_make)
        ok(ps == [os.path.join(sm, "The Reaper - Editor" + SC.EXT), os.path.join(sm, "The Reaper - Niche" + SC.EXT)] and all(os.path.isfile(p) for p in ps)
           and made == [("The Reaper - Editor" + SC.EXT, "editor"), ("The Reaper - Niche" + SC.EXT, "niche")]
           and SC.on("editor", "menu") and SC.on("niche", "menu") and not SC.on("editor") and not SC.on("studio", "menu"),
           "menu: \"The Reaper - Editor\" and \"The Reaper - Niche\" in the member's own Start menu folder - the desktop untouched")
        stt = SC._state()
        ok(stt.get("menu:editor", {}).get("path") == ps[0] and stt.get("menu:niche", {}).get("path") == ps[1] and "editor" not in stt,
           "remembered under their own names in projects/.shortcuts.json (the desktop icon's record stays its own)")
        txt = "\n".join(SC.status_text())
        ok("The Reaper - Niche: in the Start menu" in txt and "right-click it there -> More -> Pin to taskbar" in txt and "The Reaper - Editor: not on the desktop" in txt,
           "status: the Start menu entries, and how to pin them (Windows 10 / 11 keep Pin to taskbar under More)")
        SC._save(dict(SC._state(), **{"menu:niche": {"path": stray, "at": 1}}))          # a record that points at someone else's file
        n = SC.menu(False)
        ok(n == 2 and not any(os.path.exists(p) for p in ps) and os.path.isfile(stray) and not SC.on("editor", "menu") and SC.menu(False) == 0,
           "menu remove: both entries go - only the tool's own, by their own names (another app's file stays, a record never deletes it)")
        p3 = SC.add("niche", make=fake_make)
        ok(p3 == os.path.join(desk, "The Reaper - Niche" + SC.EXT) and SC.on("niche") and SC.remove("niche") == 1 and not SC.on("niche"),
           "the new niche kind: its desktop icon too (add / remove)")
        os.environ["YTA_STARTMENU"] = os.path.join(TMP, "no such start menu")
        try:
            SC.menu(True, make=fake_make)
            code = None
        except SC.Err as e:
            code = e.code
        ok(code == "no_menu", f"no Start menu folder: said why, nothing made ({code})")
        os.environ["YTA_STARTMENU"] = sm
        try:
            captured(SC.main, ["menu", "sideways"])
            bad_exit = False
        except SystemExit:
            bad_exit = True
        ok(bad_exit, "menu with a word it does not know: its how-to, nothing made")

        class FN:
            calls = []

            @classmethod
            def open_window(cls, step, say=print):
                cls.calls.append(step)
                say("Niche window open")
                return 0

        class FE:
            calls = []

            @classmethod
            def open_window(cls, slug, say=print, **k):
                cls.calls.append(("editor", slug, k))
                return 0

        class FA:
            @staticmethod
            def running():
                return True

        lines = []
        rc = SC.run("niche", say=lines.append, E=FE, AO=FA, N=FN, sleep=lambda s: None)
        ok(rc == 0 and FN.calls == [None] and not FE.calls and "The Reaper - Niche" in lines[0],
           "run niche (what the entry runs): the Niche window opens through app.nicheapp's own open (the studio started first when needed)")
        rc2 = SC.run("editor", say=lines.append, E=FE, AO=FA, N=FN, sleep=lambda s: None)
        ok(rc2 == 0 and FE.calls == [("editor", None, {"new": True})],
           "run editor (the desktop icon, the Start menu entry): ALWAYS a window in front (new=True) - a click there wants one, and an Editor "
           "window that is open already may sit behind other windows (nothing can bring it forward)")
        SC_PY = read("app", "shortcut.py")
        ok('"niche": {"name": "The Reaper - Niche", "ico": "reaper.ico", "what": "the Niche window"}' in SC_PY and 'MENU = ("editor", "niche")' in SC_PY
           and "FOLDERID_Programs" in SC_PY and os.path.isfile(os.path.join(ROOT, "app", "static", "px", "reaper.ico"))
           and "os.system" not in SC_PY and "shell=True" not in SC_PY,
           "the entries: the member's own Start Menu\\Programs (the shell's FOLDERID_Programs), the Niche one with the Reaper's icon - no shell line")
        if os.name == "nt":                                    # ONE real .lnk, made by Windows' own shortcut object, in the TEMP Start menu
            v, out, err = captured(SC.main, ["menu"])
            lnks = sorted(f for f in os.listdir(sm) if f.startswith("The Reaper - "))
            ok(v == 0 and lnks == ["The Reaper - Editor.lnk", "The Reaper - Niche.lnk"] and all(os.path.getsize(os.path.join(sm, f)) > 0 for f in lnks)
               and "-> More -> Pin to taskbar (or type The Reaper in Start and choose Pin to taskbar)" in out,
               f"python -m app.shortcut menu: two real shortcut files (in this test's own folder), and how to pin them, More included ({lnks})")
            v, out, err = captured(SC.main, ["menu", "remove"])
            ok(v == 0 and not any(f.startswith("The Reaper - ") for f in os.listdir(sm)) and os.path.isfile(stray), "python -m app.shortcut menu remove: both gone, the other app's file stays")
    finally:
        SC.PROJ, SC.STATE = sc_keep
        for k, v0 in env_keep.items():
            if v0 is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v0

    # ================================================================================================ 10. appwin.js in node
    print("10. appwin.js on a stand-in page (node)")
    NODE = shutil.which("node")
    if not NODE:
        print("  --   skipped: node is not installed")
    else:
        node_js = r'''
const fs = require("fs"), path = require("path"), vm = require("vm");
const ROOT = process.argv[2], out = [], check = (good, what) => out.push([!!good, what]);
const i18n = require(path.join(ROOT, "app/static/i18n.js"));
const en = JSON.parse(fs.readFileSync(path.join(ROOT, "app/static/i18n/en.json"), "utf8"));
const core = i18n.create("en", en, null), SRC = fs.readFileSync(path.join(ROOT, "app/static/appwin.js"), "utf8");
const tick = async (n = 6) => { for (let i = 0; i < n; i++) await new Promise(r => setImmediate(r)); };
class El {
  constructor(tag) { this.tagName = String(tag).toUpperCase(); this.children = []; this.parentNode = null; this.attrs = {}; this.on = {}; this.textContent = ""; this.className = ""; this.id = ""; }
  setAttribute(k, v) { this.attrs[k] = String(v); }
  addEventListener(type, fn) { (this.on[type] = this.on[type] || []).push(fn); }
  appendChild(c) { c.parentNode = this; this.children.push(c); return c; }
  insertBefore(c, ref) { c.parentNode = this; const i = ref ? this.children.indexOf(ref) : -1; if (i < 0) this.children.push(c); else this.children.splice(i, 0, c); return c; }
  get nextSibling() { const p = this.parentNode; if (!p) return null; return p.children[p.children.indexOf(this) + 1] || null; }
  get firstChild() { return this.children[0] || null; }
  remove() { if (this.parentNode) this.parentNode.children = this.parentNode.children.filter(x => x !== this); this.parentNode = null; }
  click() { for (const fn of this.on.click || []) fn({ target: this }); }
}
function world(pathname, o) {
  o = o || {};
  const fetches = [], timers = [], store = Object.assign({}, o.store || {}), winOn = {}, docOn = {};
  const head = new El("head"), body = new El("body"), bar = new El("div"), mb = new El("div");
  bar.className = "bar"; mb.id = "mbBar"; body.appendChild(bar); body.appendChild(mb);
  const all = () => { const r = [], walk = e => { r.push(e); e.children.forEach(walk); }; walk(head); walk(body); return r; };
  const W = {
    location: { pathname }, console,
    navigator: o.navigator || { platform: "Win32" },
    localStorage: { getItem: k => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = String(v); } },
    _mode: o.mode || (o.app ? "standalone" : "browser"),     // (the window's display mode now: standalone / browser / fullscreen ...)
    matchMedia: o.noMedia ? undefined : (q => { if (o.throws) throw new Error("no"); return { matches: (String(q).match(/display-mode:\s*([a-z-]+)/) || [])[1] === W._mode }; }),
    fetch: (url, opt) => { fetches.push({ url: String(url), opt: opt || {} }); if (o.offline) return Promise.reject(new TypeError("Failed to fetch")); return Promise.resolve({ ok: true, status: 200, json: async () => ({}) }); },
    setTimeout: (fn, ms) => { timers.push({ fn, ms }); return timers.length; }, clearTimeout: () => {},
    addEventListener: (type, fn) => { (winOn[type] = winOn[type] || []).push(fn); },
    document: { hidden: false, head, body, createElement: tag => new El(tag), querySelector: sel => (sel === ".bar" ? bar : null),
                getElementById: id => all().find(e => e.id === id) || null, addEventListener: (type, fn) => { (docOn[type] = docOn[type] || []).push(fn); } },
    t: core.t, Date: { now: () => W._now }, _now: 1000000, Math, JSON, String, Object, Promise, TypeError, Error,
  };
  W.window = W;
  vm.createContext(W);
  vm.runInContext(SRC, W);
  return { W, fetches, timers, store, winOn, docOn, head, body, bar, tip: () => all().find(e => e.id === "pinTip") || null };
}
(async () => {
  try {
    // ---- the Editor in an app window of its own, on Windows
    let w = world("/editor", { app: true });
    await tick();
    const f0 = w.fetches[0] || { url: "", opt: {} }, id = (f0.url.match(/&id=([a-z0-9]+)/) || [])[1];
    check(w.fetches.length === 1 && /^\/api\/windows\?beat=editor&id=[a-z0-9]{8}&app=1$/.test(f0.url) && f0.opt.cache === "no-store",
          "the Editor window says at once that it is open: GET /api/windows?beat=editor&id=<its own>&app=1 (an app window of its own) " + f0.url);
    check(w.timers.length === 1 && w.timers[0].ms === 30000, "... and again every 30 s (the studio answered)");
    await w.timers[0].fn(); await tick();
    check(w.fetches.length === 2 && w.fetches[1].url === f0.url, "the next beat: the same window, the same page id");
    const tp = w.tip();
    check(!!tp && tp.parentNode === w.body && w.bar.nextSibling === tp && tp.attrs.role === "note" && tp.children[0].textContent === en["appwin.pin_win"]
          && tp.children[1].textContent === en["appwin.pin_ok"] && w.head.children.some(c => c.tagName === "STYLE" && c.textContent.includes(".pintip{")),
          "the pin tip, ONCE, as a strip right under the top bar: \"" + en["appwin.pin_win"] + "\" + " + en["appwin.pin_ok"]);
    tp.children[1].click();
    check(!w.tip() && w.store.yta_pintip_editor === "1", "Got it: the tip goes, and this browser remembers it (yta_pintip_editor)");
    const n1 = w.fetches.length;
    w.W._now += 2000; for (const fn of w.docOn.visibilitychange || []) fn();
    await tick();
    check(w.fetches.length === n1, "shown again a moment later: no extra beat (at most one every 10 s that way)");
    w.W._now += 20000; for (const fn of w.docOn.visibilitychange || []) fn();
    await tick();
    check(w.fetches.length === n1 + 1 && w.fetches[n1].url === f0.url, "shown again after a while: it says so at once");
    for (const fn of w.winOn.pagehide || []) fn({});
    const lastF = w.fetches[w.fetches.length - 1];
    check(lastF.url === "/api/windows?bye=editor&id=" + id && lastF.opt.keepalive === true && lastF.opt.cache === "no-store",
          "the window closes: GET /api/windows?bye=editor&id=<the same page> (keepalive: it leaves with the page)");
    check(w.W.AppWin && Object.isFrozen(w.W.AppWin) && w.W.AppWin.win === "editor" && w.W.AppWin.id === id, "window.AppWin (frozen): which window, its page id");
    // ---- the next time: no tip, the beat still goes
    w = world("/editor", { app: true, store: { yta_pintip_editor: "1" } });
    await tick();
    check(!w.tip() && w.fetches.length === 1 && /beat=editor/.test(w.fetches[0].url), "the next time it opens: no tip any more - the beat still goes");
    // ---- the Niche window in a browser tab (or Claude's Browser pane): no app=1, no tip
    w = world("/nicheapp", { app: false });
    await tick();
    check(w.fetches.length === 1 && /^\/api\/windows\?beat=nicheapp&id=[a-z0-9]{8}$/.test(w.fetches[0].url) && !w.tip(),
          "the Niche window in a tab / the Browser pane: beat=nicheapp WITHOUT app=1, and no pin tip (its icon is the browser's)");
    // ---- the Niche window on a Mac: no tip (an app window's Dock icon is Chrome's / Edge's own: Keep in Dock would keep the browser)
    w = world("/nicheapp", { app: true, navigator: { platform: "MacIntel" } });
    await tick();
    check(!w.tip() && /app=1$/.test(w.fetches[0].url) && !("appwin.pin_mac" in en),
          "on a Mac: NO pin tip (its Dock icon is the browser's - the Mac way is the desktop icon dragged into the Dock); the beat still says app=1");
    w = world("/nicheapp", { app: true, navigator: { userAgentData: { platform: "macOS" }, platform: "" } });
    await tick();
    check(!w.tip(), "... also told by navigator.userAgentData");
    // ---- full screen (F11, the macOS green button, a video's own full-screen button): display-mode fullscreen, whatever the window is
    w = world("/editor", { app: true, store: { yta_pintip_editor: "1" } });
    await tick();
    const next = async () => { await w.timers[w.timers.length - 1].fn(); await tick(); return w.fetches[w.fetches.length - 1].url; };
    w.W._mode = "fullscreen";
    const fsApp = await next();
    w.W._mode = "standalone";
    const backApp = await next();
    w.W._mode = "browser";                                   // (moved into a browser tab - an installed app's "Open in Chrome")
    const tabNow = await next();
    w.W._mode = "fullscreen";
    const tabFs = await next();
    check(/&app=1$/.test(fsApp) && /&app=1$/.test(backApp) && !/app=1/.test(tabNow) && !/app=1/.test(tabFs),
          "full screen: an app window still says app=1 (Claude's next start opens no second one meanwhile) - a browser tab in full screen does not");
    w = world("/editor", { mode: "fullscreen" });
    await tick();
    check(!/app=1/.test(w.fetches[0].url) && !w.tip(), "a page that starts in full screen: counted as a tab until it says otherwise, no tip");
    // ---- the studio does not answer: again within seconds
    w = world("/editor", { app: true, offline: true });
    await tick();
    check(w.timers.length === 1 && w.timers[0].ms === 5000, "the studio does not answer (off, restarting): the next beat in 5 s - it hears the window as soon as it is back");
    // ---- no matchMedia / one that throws: a tab, no tip, no crash; another page: nothing at all
    w = world("/editor", { throws: true });
    await tick();
    check(w.fetches.length === 1 && !/app=1/.test(w.fetches[0].url) && !w.tip(), "a browser that cannot tell its display mode: counted as a tab, no tip, no error");
    w = world("/editor", { noMedia: true });
    await tick();
    check(w.fetches.length === 1 && !w.tip(), "... no matchMedia at all: the same");
    w = world("/ideation", { app: true });
    await tick();
    check(w.fetches.length === 0 && !w.tip() && !w.W.AppWin, "any other page of the studio: nothing (no beat, no tip)");
  } catch (e) { check(false, "the script ran to the end (" + String((e && e.stack) || e).slice(0, 400) + ")"); }
  process.stdout.write("\n" + JSON.stringify(out) + "\n");
  process.exit(0);
})();
'''
        jsf = os.path.join(TMP, "appwin_run.js")
        open(jsf, "w", encoding="utf-8").write(node_js)
        try:
            r = subprocess.run([NODE, jsf, ROOT], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120,
                               creationflags=0x08000000 if os.name == "nt" else 0)
            res = json.loads((r.stdout.strip().splitlines() or ["[]"])[-1])
            for good, what in res:
                ok(good, what)
            ok(len(res) >= 15, f"the node checks ran ({len(res)}; {r.stderr.strip()[:200]})")
        except (OSError, subprocess.SubprocessError, ValueError) as e:
            ok(False, f"node ran the page's script ({type(e).__name__}: {e})")

    # ================================================================================================ 11. the pages, languages, API, docs, What's new
    print("11. the pages, the language lines, the API, the docs, What's new")
    EH, EJ, NH = read("app", "static", "editor.html"), read("app", "static", "editor.js"), read("app", "static", "nicheapp.html")
    TAG = '<script src="/static/appwin.js" defer></script>'
    for name, html in (("editor.html", EH), ("nicheapp.html", NH)):
        head = html[:html.index("</head>")]
        scripts = re.findall(r'<script[^>]*src="([^"]+)"', head)
        ok(scripts[:3] == ["/static/i18n.js", "/static/focus.js", "/static/appwin.js"] and html.count("appwin.js") == 1 and TAG in head,
           f"{name}: appwin.js in its <head>, deferred, right after i18n.js + focus.js (its body scripts unchanged)")
    at = EH.find('<div id="setAuto" hidden>')
    sa = EH[at:EH.index("</div>", at)] if at >= 0 else ""
    dr = EH.find('<div class="drawer setdr" id="setDr"')
    ok('data-i18n="ed.set.auto_title"' in sa and '<input type="checkbox" id="autoCk" />' in sa and 'data-i18n="ed.set.auto_label">Open this window and the Niche window</span>' in sa
       and 'id="autoErr"' in sa and 0 < dr < EH.index('id="setSc"') < at,
       "the Editor's Settings: a tick \"Open this window and the Niche window\" under When Claude starts (hidden until the studio says this PC "
       "can) - no promise of where they open")
    ok('api("/api/editor/autostart")' in EJ and 'api("/api/editor/autostart", { on: want })' in EJ and "{ scLoad(); autoLoad(); }" in EJ
       and 't("ed.set.auto_err")' in EJ, "editor.js: Settings reads the setting when it opens, a tick saves it (POST with the page's header), a refusal is said")
    D = {c: json.loads(read("app", "static", "i18n", c + ".json")) for c in LANGS}
    KEYS = ("ed.set.auto_title", "ed.set.auto_label", "ed.set.auto_err", "appwin.pin_win", "appwin.pin_ok", "appwin.editor_open")
    ok(all(k in D[c] and D[c][k].strip() for c in LANGS for k in KEYS) and not any("appwin.pin_mac" in D[c] for c in LANGS),
       "the 6 texts are in all 7 language files (no Mac pin tip any more: an app window's Dock icon is the browser's)")
    ok(all(D[c][k] != D["en"][k] for c in LANGS[1:] for k in KEYS) and all("Claude" in D[c][k] for c in LANGS for k in ("ed.set.auto_title", "ed.set.auto_err"))
       and not any(w in D[c]["ed.set.auto_label"] for c in LANGS for w in ("Claude", "neben", "côté", "junto", "naast", "lado", "بجانب"))
       and all("Editor" in D[c]["appwin.editor_open"] for c in LANGS)
       and all("→" in D[c]["appwin.pin_win"] for c in LANGS[:-1]) and "\u200f←\u200f" in D["ar"]["appwin.pin_win"],
       "... translated in the 6 other languages (Claude and the Editor keep their names; the tick promises no place next to Claude; the "
       "arrows as each language writes them, Arabic right to left)")
    for c in LANGS:
        b = raw("app", "static", "i18n", c + ".json")
        ind = b"  " if c == "de" else b" "
        ok(b.count(b"\n") == b.count(b"\r\n") and all(b.count(b"\r\n" + ind + json.dumps(k).encode() + b": ") == 1 for k in KEYS),
           f"{c}.json: CRLF, each new key ONE whole line with the file's own indent")
    ok(re.search(r'\bt\("appwin\.pin_win"\)|"appwin\.pin_win"', JS) and 't("appwin.pin_ok")' in JS, "appwin.js asks for its texts with t()")
    # the API, through Flask's test client (no port opened)
    from app import server, jobs                               # noqa: E402
    jobs.PROJ = PROJ
    C = server.app.test_client()
    BASE = "http://localhost:8765"
    SAME = {"Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "cors", "Sec-Fetch-Dest": "empty"}
    XIMG = {"Sec-Fetch-Site": "cross-site", "Sec-Fetch-Mode": "no-cors", "Sec-Fetch-Dest": "image"}
    PAGE = {**SAME, "X-Studio": "1", "Origin": BASE}

    def get(u, h=SAME, **kw):
        r = C.get(u, headers=h, base_url=BASE, **kw)
        try:
            return r.status_code, r.get_json(silent=True), r.headers.get("Cache-Control", "")
        finally:
            r.close()

    def post(u, body, h=PAGE):
        r = C.post(u, data=json.dumps(body), headers={**h, "Content-Type": "application/json"}, base_url=BASE)
        try:
            return r.status_code, r.get_json(silent=True)
        finally:
            r.close()

    fresh()
    c1, j1, cc = get("/api/windows?beat=editor&id=abcd1234&app=1")
    c2, j2, _ = get("/api/windows?beat=nicheapp&id=efgh5678")
    c3, j3, _ = get("/api/windows")
    ok(c1 == 200 and j1["open"]["editor"] == 1 and j1["apps"]["editor"] == 1 and c2 == 200 and j2["open"]["nicheapp"] == 1 and j2["apps"]["nicheapp"] == 0
       and c3 == 200 and j3["open"] == {"editor": 1, "nicheapp": 1} and isinstance(j3["up"], (int, float)) and j3["up"] >= 0 and cc == "no-store",
       "GET /api/windows: a beat from the Editor (app window) and one from the Niche window (a tab) - the answer says what is open, how long the studio runs, never cached")
    c4, j4, _ = get("/api/windows?bye=editor&id=abcd1234")
    c5, _j5, _ = get("/api/windows?beat=editor&id=zzzz0000&app=1", h=XIMG)
    c6, j6, _ = get("/api/windows?beat=editor&id=yyyy1111&app=1", environ_base={"REMOTE_ADDR": "192.168.1.20"})
    ok(c4 == 200 and j4["open"]["editor"] == 0 and c5 == 403 and c6 == 200 and j6["open"]["editor"] == 0,
       "a bye takes that page away; another web site's <img> is refused (403); a page of another device is never counted")
    s0 = get("/api/editor/autostart")
    p_off = post("/api/editor/autostart", {"on": False})
    s1 = get("/api/editor/autostart")
    p_on = post("/api/editor/autostart", {"on": True})
    p_bad = post("/api/editor/autostart", {"on": "yes"})[0], post("/api/editor/autostart", {"on": False}, h={**SAME, "Origin": BASE})[0]
    ok(s0[0] == 200 and s0[1] == {"can": AS.can(), "on": True} and s0[2] == "no-store" and p_off == (200, {"on": False}) and s1[1]["on"] is False
       and json.load(open(os.path.join(PROJ, AS.SETTING), encoding="utf-8"))["on"] is True and p_on == (200, {"on": True}) and p_bad == (400, 403),
       "GET / POST /api/editor/autostart: the Settings tick reads and writes the same setting as python -m app.autostart; never without the page's header")
    # an open Editor window shows a video: python -m app.editor open <slug> posts it (a script on this PC: JSON, no page header), the
    # page looks (GET); the studio's Editor tab with a window open: no second one, the page says so
    SCRIPT = {}                                                 # (app.open's own call: no Origin, no Sec-Fetch-*, no X-Studio)
    p_show = post("/api/editor/show", {"slug": "my-video-2"}, h=SCRIPT)
    g_show = get("/api/editor/show")
    r_txt = C.post("/api/editor/show", data='{"slug": "my-video-2"}', headers={"Content-Type": "text/plain"}, base_url=BASE)
    st_txt = r_txt.status_code
    r_txt.close()
    bad_show = (post("/api/editor/show", {"slug": "../x"}, h=SCRIPT)[0], post("/api/editor/show", {"slug": "my-video-2"}, h={"Origin": "http://evil.example"})[0],
                post("/api/editor/show", {"slug": "my-video-2"}, h={"Sec-Fetch-Site": "cross-site"})[0], st_txt)
    r_far = C.post("/api/editor/show", data='{"slug": "my-video-2"}', headers={"Content-Type": "application/json"}, base_url=BASE,
                   environ_base={"REMOTE_ADDR": "192.168.1.20"})
    st_far = r_far.status_code
    r_far.close()
    ok(p_show[0] == 200 and isinstance(p_show[1].get("seq"), int) and g_show[0] == 200 and g_show[1]["slug"] == "my-video-2" and g_show[1]["seq"] == p_show[1]["seq"]
       and isinstance(g_show[1]["age"], (int, float)) and g_show[2] == "no-store" and bad_show == (404, 403, 403, 403) and st_far == 403
       and E.shown()["seq"] == p_show[1]["seq"],
       "POST /api/editor/show (app.editor open <slug>: a script on this PC) -> its number; GET /api/editor/show = what an open window "
       f"should show, never cached; a bad name, another site, a form post, another device: refused {bad_show + (st_far,)}")
    real_here = E.window_here
    E.window_here = lambda slug=None, port=8765, **k: "shown"
    try:
        p_already = post("/api/editor/open", {})
    finally:
        E.window_here = real_here
    ok(p_already == (200, {"window": True, "already": True}), "POST /api/editor/open with an Editor window open: {window: true, already: true} - no second window, the page says so")
    TJ, NJ = read("app", "static", "tabs.js"), read("app", "static", "nicheapp.js")
    ok("else if (there && window.say) say(t(\"appwin.editor_open\"));" in TJ and "there = own && j.already === true" in TJ
       and 'else if (r.data.already === true) say(t("appwin.editor_open"));' in NJ
       and "setInterval(() => {" in EJ and "    showLook();\n  }, POLL_MS);" in EJ and "route().catch(() => showNew()).then(showLook);" in EJ
       and 'api("/api/editor/show")' in EJ and "if (!SH.want || busyHere()) return;" in EJ,
       "the Editor tab and the Niche window's Open the Editor say the window is open already; editor.js looks for a video to show at "
       "every tick and at its start (tools/editor_selftest.py plays it in node)")
    eps = {r.endpoint for r in server.app.url_map.iter_rules() if set(r.methods) - {"GET", "HEAD", "OPTIONS"}}
    ok("editor.autostart_set" in eps and "editor.autostart_set" in server.OPEN and "editor.autostart_set" not in server.WORK
       and "editor.show_set" in eps and "editor.show_set" in server.OPEN and "editor.show_set" not in server.WORK
       and not any(r.rule == "/api/windows" and set(r.methods) - {"GET", "HEAD", "OPTIONS"} for r in server.app.url_map.iter_rules()),
       "the tick's POST and the show POST are OPEN (a setting, which video a window shows: never new work); /api/windows is a GET only")
    # the docs + What's new
    sk = read(".claude", "skills", "editor-window", "SKILL.md").replace("\r\n", "\n")
    size = len(sk.encode("utf-16-le")) // 2 + sk.count("\n")
    low = " ".join(sk.split())
    ok(size < 6000 and "opens by itself with the Niche window when Claude starts" in low and "`python -m app.autostart off` - `on`: back, `status`: its last run" in low
       and '\\"stop opening the windows when Claude starts\\"' in sk.split("\n---", 1)[0] and "Start menu (to pin): `menu`" in low
       and "one open already shows the video instead (not seen: `--new`)" in low,
       f"the editor-window skill ({size:,} characters, under 6,000): the windows open by themselves; \"stop opening the windows when Claude "
       "starts\" = python -m app.autostart off (on, status); app.editor open shows the video in an open window (--new); the Start menu")
    ok("to a member who said yes to the window (an EDITOR line)" in low and "No yes, no EDITOR line: no wait, no mention, even if it is open." in low,
       "... and the old rule stays: no yes to the window, no EDITOR line = no wait for the Render, no mention - the window opening by itself is no yes")
    NAPY, EPY = read("app", "nicheapp.py"), " ".join(read("app", "editor.py").split())
    ok("python -m app.autostart off" in NAPY and "python -m app.shortcut menu" in NAPY and "python -m app.autostart off" in EPY
       and "python -m app.editor open [<slug>] [--pane] [--new]" in EPY and "no second one - that window shows <slug>" in EPY,
       "app.nicheapp's and app.editor's how-to say it too (app.editor open: an open window shows the video, --new)")
    SCPY = read("app", "shortcut.py")
    ok(not any("Options -> Keep in Dock" in s for s in (SCPY, JS, PY)) and "next to the Trash" in SCPY and "next to the Trash" in PY
       and "next to the Trash" in str(SC.WHY.get("menu_os")),
       "macOS: nowhere 'Options -> Keep in Dock' as the way (it would keep Chrome / Edge) - the desktop icon dragged into the Dock, next to the Trash")
    wn = json.loads(read("library", "whatsnew.json"))
    i = next((k for k, x in enumerate(wn) if x["id"] == "2026-12-01-windows-open"), None)
    v6 = next((k for k, x in enumerate(wn) if x["id"] == "2026-11-27-v6-update"), None)
    fix0 = next((k for k, x in enumerate(wn) if x["title"].lower().startswith("fix")), len(wn))
    e = wn[i] if i is not None else {}
    ok(i is not None and v6 is not None and i == v6 + 1 and i < fix0 and list(e) == ["id", "date", "title", "items", "try"] and len(e["items"]) >= 3
       and all(isinstance(x, str) and x for x in e["items"]) and e["try"] and "stop opening the windows when Claude starts" in " ".join(e["items"])
       and "Pin to taskbar" in " ".join(e["items"]) and not any(ch in json.dumps(e, ensure_ascii=False) for ch in "—–‘’“”"),
       "What's new: ONE entry on top of the features (right after the major releases), its shape as its neighbours', plain punctuation - the windows, the pin tip, the off switch")
    wtxt = " ".join(e.get("items") or []) + " " + str(e.get("try"))
    ok("next to Claude" not in wtxt and "next to it" not in wtxt and "Keep in Dock" not in wtxt and "next to the Trash" in wtxt
       and "the window that is open switches to it" in wtxt,
       "... it promises no place next to Claude, gives the Mac way that works (the desktop icon into the Dock), and says an open Editor window switches to the video")
    wraw = raw("library", "whatsnew.json").decode("utf-8")
    ok(wraw == json.dumps(wn, indent=1, ensure_ascii=False).replace("\n", "\r\n") + "\r\n", "library/whatsnew.json written back as it always is (json indent 1, CRLF)")
finally:
    socket.socket.connect = socket.socket.connect_ex = _real_connect
    shutil.rmtree(TMP, ignore_errors=True)

ok(all(os.path.exists(p) == REAL_BEFORE[p] for p in REAL), "nothing was written to this PC's own projects/ (setting, run, log, windows)")
print(f"\n{'ALL OK' if not N['bad'] else str(N['bad']) + ' FAILED'} ({N['ok'] + N['bad']} checks)")
sys.exit(1 if N["bad"] else 0)
