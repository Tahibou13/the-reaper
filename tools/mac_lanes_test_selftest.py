"""Proxy lanes' ride marks and lane locks on a Mac (bug mw6auskb, 2026-11-07: tools/fetch_lanes_selftest.py stopped at 19b on every
Mac). A Mac has no /proc, so a cheap studio.netproxy._pstart call is None there and only cheap=False asks `ps`: the mark a job
writes while it rides a proxy lane unlocked (_unlocked) held None, and riders() read it cheap too - a mark left by a killed job
whose pid another program got was kept for 2 h (the footage fetch's lane waited 10 min before each YouTube call). Offline, a few
seconds, nothing written outside a temp folder:

  .venv\\Scripts\\python.exe tools\\mac_lanes_test_selftest.py      -> "ALL OK (N checks)" or the first failed check

_pstart's own code runs as on a Mac (os.name "posix", no /proc, `ps -o lstart=` answered the way Apple's ps answers it: in the
language and time zone of the process that runs it), under the real _unlocked / riders / _me / _take / holder:
A. one language: a riding job's mark holds its start time, a live rider's mark is kept, a killed job's mark whose pid another
   program got is dropped, an older version's mark (no start time) is kept while its pid runs.
B. other languages and time zones: ps is asked in the C locale and UTC, so a job started from an Italian Terminal and a job with
   no language set (or in another zone) read the same text for one process - a live rider's mark is never dropped as "pid reused".
C. a lane LOCK: a live holder whose heartbeat is late (a Mac that slept) keeps its lane when the reader runs in another language.
D. this PC for real (on a Mac: the real ps): two processes in other languages and time zones read one start time."""
import builtins, contextlib, datetime, glob, inspect, json, os, shutil, subprocess, sys, tempfile, textwrap, threading, time, types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}", flush=True)


from studio import netproxy as NP

TMP = tempfile.mkdtemp(prefix="mac_lanes_selftest_")
NP.LANE_DIR = os.path.join(TMP, ".lanes")
NP.ENV_FILE = os.path.join(TMP, ".env")                                # (never the member's own saved proxies)
LANE = {"id": "px-x", "n": 2, "label": "alice:***@127.0.0.1:9101", "proxy": "http://alice:x@127.0.0.1:9101", "locked": True}
NP._first_lane = lambda: LANE                                          # the first saved proxy's lane: the one a job rides unlocked
REAL_PSTART, PSTART_SRC = NP._pstart, textwrap.dedent(inspect.getsource(NP._pstart))
ME = os.getpid()
KEYS = ("LC_ALL", "LC_TIME", "LANG", "TZ")                             # what decides the language and time zone of ps's answer
IT_ROME = {"LANG": "it_IT.UTF-8", "TZ": "Europe/Rome"}                 # a studio started from an Italian Terminal
PLAIN = {}                                                             # a console job: no language set, the Mac's own zone
ALL_NY = {"LANG": "en_US.UTF-8", "LC_ALL": "it_IT.UTF-8", "TZ": "America/New_York"}   # LC_ALL beats LANG; another zone

# ------------------------------------------------------------------ `ps` on a Mac, stood in
STARTS = {ME: time.time() - 3600}      # pid -> when it started, as the kernel knows it (a pid another program got: another time)
ZONES = {"UTC0": 0, "UTC": 0, ":UTC": 0, "Etc/UTC": 0, "GMT0": 0, "Europe/Rome": 1, "America/New_York": -5, "Asia/Tokyo": 9}
SYSTEM_ZONE = "Europe/Rome"            # the Mac's own zone (System Settings): a process with no TZ
PS = []                                # every ps call: (its arguments, the environment it ran with)
NAMES = {"C": ("Sun Mon Tue Wed Thu Fri Sat".split(), "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()),
         "it": ("dom lun mar mer gio ven sab".split(), "gen feb mar apr mag giu lug ago set ott nov dic".split())}


def fake_ps(args, **kw):
    """`ps -o lstart= -p <pid>` as Apple's ps answers it (adv_cmds ps.c: setlocale(LC_ALL, ""); print.c lstarted():
    strftime("%c", localtime(start))): the start time in the language (LC_ALL, else LC_TIME, else LANG) and the time zone (TZ,
    else the Mac's own) of the environment it runs in - env=, else this process's own"""
    env = kw["env"] if kw.get("env") is not None else dict(os.environ)
    PS.append((list(args), env))
    pid = int(args[-1])
    if pid not in STARTS:
        return types.SimpleNamespace(stdout="", stderr="", returncode=1)
    lang = (env.get("LC_ALL") or env.get("LC_TIME") or env.get("LANG") or "C")[:2]
    days, months = NAMES.get(lang, NAMES["C"])
    t = datetime.datetime.fromtimestamp(STARTS[pid], datetime.timezone.utc) + datetime.timedelta(hours=ZONES[env.get("TZ") or SYSTEM_ZONE])
    d, m = days[(t.weekday() + 1) % 7], months[t.month - 1]
    s = f"{d} {t.day} {m} {t:%H:%M:%S} {t.year}" if lang in NAMES and lang != "C" else f"{d} {m} {t.day:2d} {t:%H:%M:%S} {t.year}"
    return types.SimpleNamespace(stdout=s + "\n", stderr="", returncode=0)


class MacOs:
    """the os module as Python on a Mac has it: os.name "posix" (everything else is this PC's own os)"""
    name = "posix"

    def __getattr__(self, k):
        return getattr(os, k)


def mac_open(path, *a, **k):
    if str(path).startswith("/proc/"):
        raise FileNotFoundError(2, "No such file or directory (a Mac has no /proc)", str(path))
    return builtins.open(path, *a, **k)


def mac_import(name, *a, **k):
    return types.SimpleNamespace(run=fake_ps) if name == "subprocess" else builtins.__import__(name, *a, **k)


def mac_pstart():
    """studio/netproxy.py's own _pstart, run as on a Mac"""
    g = {"os": MacOs(), "_K32": [], "__builtins__": {**builtins.__dict__, "open": mac_open, "__import__": mac_import}}
    exec(PSTART_SRC, g)
    return g["_pstart"]


@contextlib.contextmanager
def proc_env(**kv):
    """the language / time zone settings of 'another process' while the block runs (a key not given = not set): os.environ is
    what a process hands the ps it runs"""
    old = {k: os.environ.get(k) for k in KEYS}

    def put(vals):
        for k in KEYS:
            if vals.get(k) is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = vals[k]
    put(kv)
    try:
        yield
    finally:
        put(old)


def marks():
    return glob.glob(os.path.join(NP.LANE_DIR, "ride_*.json"))


def save(path, d):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(d, fh)


def ride(env, what="a link download"):
    """a job riding the first proxy's lane unlocked (the real _unlocked), started with these settings -> (its mark, stop())"""
    got, ready, stop = {}, threading.Event(), threading.Event()

    def job():
        try:
            with NP._unlocked(what):
                for f in marks()[:1]:
                    with open(f, encoding="utf-8") as fh:
                        got["mark"] = json.load(fh)
                ready.set()
                stop.wait(30)
        finally:
            ready.set()
    with proc_env(**env):
        th = threading.Thread(target=job, daemon=True)
        th.start()
        ready.wait(10)

    def end():
        stop.set()
        th.join(10)
    return got.get("mark") or {}, end


try:
    # ================================================================ A. one language: the member's bug
    print("A. a ride mark on a Mac (one language): it holds its job's start time, and a killed job's mark is dropped")
    mac = mac_pstart()
    ok(mac(ME) is None and not PS, "a cheap _pstart call is None on a Mac (no /proc) and runs no ps: a start time needs cheap=False")
    NP._pstart = mac
    NP._ME.clear()
    mark, end = ride(PLAIN)
    ok(mark.get("started") is not None and mark.get("started") == NP._me() and mark.get("lane") == "px-x",
       f"a riding job's mark holds its start time ({mark.get('started')!r}) - the one its lane locks hold (_me)")
    with proc_env(**PLAIN):
        live = NP.riders("px-x")
    ok(live == ["a link download"] and marks(), "another job keeps the LIVE rider's mark (one job per IP)")
    end()
    ok(not marks(), "the ride ended: its mark is gone")
    dead = os.path.join(NP.LANE_DIR, f"ride_{ME}_1.json")              # (our live pid, another thread id: "another job")
    save(dead, mark)                                                   # the same job killed (Force Quit, a crash): its mark stays
    STARTS[ME] += 5000                                                 # ...and its pid now belongs to ANOTHER program
    try:
        with proc_env(**PLAIN):
            left = NP.riders("px-x")
    finally:
        STARTS[ME] -= 5000
    ok(left == [] and not os.path.exists(dead),
       "the job killed, its pid taken by another program: the mark is dropped (no 10-min wait before each call for 2 h)")
    save(dead, {"pid": ME, "started": None, "lane": "px-x", "what": "an older version's download", "since": time.time()})
    ok(NP.riders("px-x") == ["an older version's download"], "a mark from before this fix (no start time) is kept while its pid runs")
    os.remove(dead)

    # ================================================================ B. other languages and time zones
    print("B. ps is asked in the C locale and UTC: every process reads the same start time for one process")
    PS.clear()
    seen = {}
    for tag, env in (("Italian, Rome time", IT_ROME), ("no language, the Mac's zone", PLAIN), ("LC_ALL Italian, New York", ALL_NY)):
        with proc_env(**env):
            seen[tag] = mac(ME, cheap=False)
            kept = {k: os.environ.get(k) for k in KEYS} == {k: env.get(k) for k in KEYS}
        ok(PS and PS[-1][0] == ["ps", "-o", "lstart=", "-p", str(ME)] and seen[tag] and kept,
           f"{tag}: cheap=False asks `ps -o lstart= -p <pid>` ({seen[tag]!r}); this process keeps its own language and zone")
    ok(len(set(seen.values())) == 1, "the same text from all three: " + " / ".join(f"{k}: {v!r}" for k, v in seen.items()))
    ok(mac(424242, cheap=False) is None, "ps has no answer (that process is gone): None - a mark or a lock is then kept as before")
    NP._ME.clear()
    mark, end = ride(IT_ROME)                                          # a link download in a studio started in Italian
    with proc_env(**PLAIN):                                            # a footage fetch's lane worker: no language set
        live = NP.riders("px-x")
    ok(live == ["a link download"] and marks(),
       "a LIVE rider started in Italian (Rome time) is kept by a job with no language set: never two jobs on one IP")
    end()
    save(dead, mark)
    STARTS[ME] += 5000
    try:
        with proc_env(**ALL_NY):
            left = NP.riders("px-x")
    finally:
        STARTS[ME] -= 5000
    ok(left == [] and not os.path.exists(dead), "...killed, its pid another program's: dropped, read in any language")

    # ================================================================ C. a lane lock
    print("C. a lane LOCK on a Mac: a live holder whose heartbeat is late keeps its lane, whatever language the reader runs in")
    NP._ME.clear()
    with proc_env(**IT_ROME):                                          # the holder: a footage fetch started from an Italian Terminal
        took = NP._take(LANE, "a footage fetch (test)")
    try:
        os.utime(NP._lock("px-x"), (time.time() - NP.STALE_S - 60,) * 2)   # its last heartbeat 6 min ago: the Mac slept
        with proc_env(**PLAIN):
            h = NP.holder("px-x")
        ok(took and h is not None and h.get("pid") == ME,
           "a late heartbeat, the reader in another language and zone: the live holder keeps its lane")
        STARTS[ME] += 5000
        try:
            with proc_env(**PLAIN):
                h = NP.holder("px-x")
        finally:
            STARTS[ME] -= 5000
        ok(h is None, "...and once its pid belongs to another program, the lane is free")
    finally:
        NP._free("px-x")

    # ================================================================ D. this PC for real
    print(f"D. this PC for real ({sys.platform}; on a Mac: the real ps): two processes in other languages and zones read one start time")
    NP._pstart = REAL_PSTART
    child = textwrap.dedent("""
        import ast, os, sys
        src = open(sys.argv[1], encoding="utf-8").read()
        fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "_pstart")
        g = {"os": os, "_K32": []}
        exec(ast.get_source_segment(src, fn), g)                       # studio/netproxy.py's own _pstart, nothing else imported
        print(repr(g["_pstart"](int(sys.argv[2]), cheap=False)))
    """)
    base = {k: v for k, v in os.environ.items() if k not in KEYS}
    outs = []
    for env in ({**IT_ROME, "LC_ALL": "it_IT.UTF-8", "TZ": "America/New_York"}, {"TZ": "Asia/Tokyo"}):
        r = subprocess.run([sys.executable, "-I", "-c", child, os.path.abspath(NP.__file__), str(ME)],
                           env={**base, **env}, capture_output=True, text=True, timeout=60)
        outs.append(r.stdout.strip() if r.returncode == 0 else f"(failed: {r.stderr.strip()[-300:]})")
    ok(outs[0] == outs[1] and outs[0].startswith(("'", '"')),
       f"this process's start time read in Italian (New York time) and with no language (Tokyo time): {outs[0]} / {outs[1]}")
finally:
    NP._pstart = REAL_PSTART
    NP._ME.clear()
    os.chdir(ROOT)
    shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)")
