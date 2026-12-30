"""Selftest: a footage fetch survives an internet outage (studio.fetch: NetDown, _shot, _wait_net, fetch()).

    .venv\\Scripts\\python.exe tools\\fetch_netdown_selftest.py      -> "ALL OK (N checks)"

Test 3 (2026-11-01): a 3 h DNS outage crashed the fetch after 41 of 120 shots (a Commons lookup raised ConnectionError), and while
the internet is down a search that fails ends as "nothing found" - a card saved for good. Now a shot that could not search while
the internet is down is never recorded (NetDown), the run stops at once, fetch() waits for the internet (the page says so) and
goes on from the finished shots; a redo stops as before; a real error with the internet up is raised as before.
Nothing here touches the network: every connection is faked.
"""
import collections, contextlib, io, os, queue, shutil, socket, sys, tempfile, threading, types
__import__("os").environ.setdefault("YTA_NO_COMMUNITYLIB", "1")   # (the community library is ON since 2026-11-26: this test never asks the real index)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ["YTA_SOURCING_QUEUE"] = "0"                  # no PC-wide sourcing ticket for these fake runs
import requests
from studio import fetch as F

N = [0]


def ok(cond, what):
    N[0] += 1
    print(("  ok  " if cond else "FAILED: ") + what)
    if not cond:
        sys.exit(1)


def seq(*vals):
    """a fake _net_ok answering vals in order (the last one forever)"""
    it = list(vals)
    return lambda timeout=5.0: it.pop(0) if len(it) > 1 else it[0]


def quiet(fn, *a, **k):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            return fn(*a, **k), None, out.getvalue()
        except BaseException as e:                      # noqa: BLE001 - SystemExit too
            return None, e, out.getvalue()


def main():
    saved = {k: getattr(F, k) for k in ("_do_shot", "_net_ok", "_fetch_once", "NET_WAIT_S", "NET_WAIT_MAX")}
    real_cc = socket.create_connection
    cwd = os.getcwd()
    d = tempfile.mkdtemp(prefix="yta_netdown_")
    try:
        print("1. _net_ok: one host answering is enough")
        hosts = []

        def cc(addr, timeout=None):
            hosts.append(addr[0])
            if addr[0] == F.NET_HOSTS[0]:
                raise OSError("[Errno 11001] getaddrinfo failed")
            return types.SimpleNamespace(close=lambda: None)
        socket.create_connection = cc
        ok(F._net_ok() is True and hosts == list(F.NET_HOSTS), f"the 1st host fails, the 2nd answers -> online ({hosts})")
        socket.create_connection = lambda addr, timeout=None: (_ for _ in ()).throw(OSError("getaddrinfo failed"))
        ok(F._net_ok() is False, "no host answers -> offline")
        socket.create_connection = real_cc

        print("2. _shot: nothing is recorded because the internet is down")
        card = {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0}
        lib = {"platform": "library", "title": "x.mp4", "kind": "video", "file": "media/shot_5.mp4"}
        yt = {"platform": "youtube", "id": "abc", "kind": "video", "file": "media/shot_5.mp4"}
        shot = {"id": 5, "kind": "video", "queries": ["a"]}
        for res, net, want in ((card, False, "NetDown"), (lib, False, "NetDown"), (card, True, "card"), (yt, False, "yt"), (lib, True, "lib")):
            F._do_shot = lambda cx, si, sh, rt, r=res: dict(r)
            F._net_ok = lambda timeout=5.0, v=net: v
            got, err, _ = quiet(F._shot, None, 0, shot, None)
            ok((isinstance(err, F.NetDown) if want == "NetDown" else (got or {}).get("platform") == {"card": "none", "yt": "youtube", "lib": "library"}[want]),
               f"{res['platform']} result, internet {'up' if net else 'DOWN'} -> {want}")

        def boom(cx, si, sh, rt):
            raise requests.ConnectionError("HTTPSConnectionPool(host='commons.wikimedia.org'): Failed to resolve (getaddrinfo failed)")
        F._do_shot = boom
        F._net_ok = lambda timeout=5.0: False
        _, err, _ = quiet(F._shot, None, 0, shot, None)
        ok(isinstance(err, F.NetDown) and isinstance(err.__cause__, requests.ConnectionError),
           "the test-3 crash (a Commons lookup's ConnectionError, internet down) -> NetDown")
        F._net_ok = lambda timeout=5.0: True
        _, err, _ = quiet(F._shot, None, 0, shot, None)
        ok(isinstance(err, requests.ConnectionError) and not isinstance(err, F.NetDown), "the same error with the internet up -> raised as before")
        F._do_shot = lambda cx, si, sh, rt: (_ for _ in ()).throw(F.LaneRetired("bot checks"))
        _, err, _ = quiet(F._shot, None, 0, shot, None)
        ok(isinstance(err, F.LaneRetired), "a lane that stops is still handled by the lane worker")

        print("3. several lanes: NetDown stops the run at once (every lane is offline)")
        L = object.__new__(F._Lanes)
        L.halt, L.out, L.lk, L.q = threading.Event(), queue.Queue(), threading.Lock(), collections.deque()
        ok(L.failed([0, 0, 0, ""], "5", F.NetDown("x"), "") is True and L.halt.is_set() and L.out.get_nowait()[0] == "error" and not L.q,
           "NetDown on the shot's FIRST try: the run stops (no hand-over to another offline lane)")
        L.halt, L.out = threading.Event(), queue.Queue()
        r, _, _ = quiet(L.failed, [0, 0, 0, ""], "6", RuntimeError("x"), "lane1")
        ok(r is False and len(L.q) == 1 and not L.halt.is_set(), "any other first error: back to the queue as before")

        print("4. fetch(): waits for the internet and goes on from the finished shots")
        os.chdir(d)
        os.makedirs(os.path.join("projects", "netdown-test"))
        F.NET_WAIT_S = 0
        calls = []

        def once(results):
            def f(slug, redo=None, retry=False):           # (retry: --retry-missing, 2026-11-05)
                calls.append(redo)
                r = results.pop(0)
                if isinstance(r, BaseException):
                    raise r
                return r
            return f
        F._fetch_once = once([F.NetDown("shot 42 could not search"), "done"])
        F._net_ok = seq(False, False, True)
        got, err, out = quiet(F.fetch, "netdown-test")
        ok(got == "done" and err is None and len(calls) == 2, f"an outage mid-run: waited, then the run went on and finished ({err})")
        ok("the internet is down" in out and "the internet is back" in out and "goes on by itself" in out, "the console says so in plain words")
        ok(not os.path.exists(os.path.join("projects", "netdown-test", ".fetch.lock")), "the project lock is gone after the run")
        calls.clear()
        F._fetch_once = once([RuntimeError("footage fetch: 3 shot(s) were lost by a stopped lane worker"), "done"])
        F._net_ok = seq(False, True)
        got, err, out = quiet(F.fetch, "netdown-test")
        ok(got == "done" and len(calls) == 2, "any error while the internet is down counts as the outage too")
        calls.clear()
        F._fetch_once = once([ValueError("a real bug"), "done"])
        F._net_ok = lambda timeout=5.0: True
        got, err, out = quiet(F.fetch, "netdown-test")
        ok(isinstance(err, ValueError) and len(calls) == 1 and "internet" not in out, "a real error with the internet up: raised as before, no wait")
        calls.clear()
        F._fetch_once = once([F.NetDown("x"), "done"])
        F._net_ok = lambda timeout=5.0: False
        got, err, out = quiet(F.fetch, "netdown-test", [3, 4])
        ok(isinstance(err, F.NetDown) and len(calls) == 1 and "this redo stopped" in out,
           "a redo stops as before (its finished shots kept, the others got their old clip back) and says to run it again")
        calls.clear()
        F._fetch_once = once([F.NetDown("x"), "done"])
        F.NET_WAIT_MAX = 0
        got, err, out = quiet(F.fetch, "netdown-test")
        ok(isinstance(err, SystemExit) and "the fetch stopped" in str(err) and "goes on from them" in str(err) and len(calls) == 1,
           "an outage longer than NET_WAIT_MAX: stops with a plain message (the next run goes on from the finished shots)")
    finally:
        os.chdir(cwd)
        socket.create_connection = real_cc
        for k, v in saved.items():
            setattr(F, k, v)
        shutil.rmtree(d, ignore_errors=True)
    print(f"ALL OK ({N[0]} checks)")


if __name__ == "__main__":
    main()
