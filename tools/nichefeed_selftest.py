"""Selftest: My feeds' refresh after a read that failed (studio/nichefeed.py refresh / refresh_bg / resting, app/feeds_api.py's Refresh
button) - the Link 'later' list of 2026-11-23: a feed whose read failed was never read again in that studio process (its Refresh did
nothing: refresh_bg skipped every section with an entry in _RUN), and a read that failed outside refresh_bg (Autopilot's bell) left
a "reading 5%" entry for good. No network, no YouTube: fakes in a temp folder (this PC's own feeds are never read or written).

    .venv\\Scripts\\python.exe tools\\nichefeed_selftest.py      -> "ALL OK (N checks)"

  FAIL      a read that fails - an error, or a SystemExit (a channel YouTube cannot find) - leaves its words, never "reading 5%";
            a new read never shows an older one's words; a read that works clears them
  REFRESH   the member's Refresh (force) reads a failed feed again at once; the page's daily refresh only after ERR_RETRY_S; a
            refresh that runs (or waits its turn) is never started twice
  BG        refresh_bg's thread: a failed read (a SystemExit too) writes its words; a YouTube block stops the rest, each with its
            words - never a "waiting" entry left behind
  API       the page's Refresh button (POST /api/feeds/<sid>/refresh) after a failed read: the feed is read again
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import os, shutil, sys, tempfile, threading, time  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
TMP = tempfile.mkdtemp(prefix="yta_nichefeed_")
os.environ.update(YTA_NO_AUTOPILOT="1", YTA_NO_YT_LOCK="1", YTA_AUTOPILOT_DIR=os.path.join(TMP, "autopilot"),
                  YTA_VIDEOPOST_DIR=os.path.join(TMP, "videopost"))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import nichefeed as NFD, nichefinder as NF  # noqa: E402

NFD.D = os.path.join(TMP, "nichefeed")                 # (My feeds of this test - never this PC's)
NFD.FEEDS, NFD.SAVED = os.path.join(NFD.D, "feeds.json"), os.path.join(NFD.D, "saved.json")
NF.CACHE = os.path.join(TMP, "nichefinder_cache")      # (_df / _chan_median read the Niche Finder cache: this test's empty one)
os.makedirs(NFD.D)
N = [0, 0]


def ok(cond, what):
    N[0 if cond else 1] += 1
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)


def section(name):
    print(f"\n[{name}]", flush=True)


# ------------------------------------------------------------------ fakes: the YouTube side of a refresh (_seeds, _session)
MODE, CALLS = {}, []                                    # MODE: sid -> "error" | "gone" | "blocked" (else the read works)
GATE = {}                                               # sid -> a threading.Event the read waits for (a refresh "running")


class Jar:
    def save(self, **k):
        pass


class Sess:                                             # (the route a refresh reads off its session: no lane failed - the dead
    yta_fails = []                                      # lane fallback's own checks: tools/feed_lanes_selftest.py)


def fake_seeds(sec, prev):
    CALLS.append(sec["id"])
    if sec["id"] in GATE:
        GATE[sec["id"]].wait(10)
    m = MODE.get(sec["id"])
    if m == "error":
        raise RuntimeError("the proxy lane is dead")
    if m == "gone":
        raise SystemExit("Could not find that channel - check the link (deleted, renamed or mistyped)")
    if m == "blocked":
        raise NF.YtBlocked("YouTube is blocking this PC - wait ~60 min before the next check")
    return [], {"id": sec["cid"], "videos": []}, 1


NFD._seeds = fake_seeds
NFD._session = lambda sec, say=None: (Sess(), Jar())


def sec_(sid, name):
    return {"id": sid, "name": name, "seed": f"https://www.youtube.com/@{sid}", "cid": "UC" + sid[0] * 22, "channel": name, "kind": "both",
            "words": [], "leads": [], "channels": [], "lane": 0, "created": time.time(), "refreshed": 0, "hidden": [], "hidden_ch": []}


def reset():
    NFD._w(NFD.FEEDS, [sec_("aa", "Feed A"), sec_("bb", "Feed B"), sec_("cc", "Feed C")])
    for f in os.listdir(NFD.D):
        if f.startswith("feed_"):
            os.remove(os.path.join(NFD.D, f))
    NFD._RUN.clear(); MODE.clear(); CALLS.clear(); GATE.clear()


def wait_bg(sids, limit=10):
    """until no section of sids has a running / waiting entry (the background thread is done)"""
    t0 = time.time()
    while time.time() - t0 < limit:
        if not any(s in NFD._RUN and not NFD._RUN[s].get("error") for s in sids):
            return True
        time.sleep(.02)
    return False


def refreshed(sid):
    return bool(NFD.section(sid).get("refreshed"))


# ================================================================== FAIL
def test_fail():
    section("FAIL")
    reset()
    MODE["aa"] = "error"
    try:
        NFD.refresh("aa", force=True, cb=lambda m: None)   # (the Autopilot loop's bell calls it directly, not through refresh_bg)
        raised = False
    except RuntimeError:
        raised = True
    e = dict(NFD._RUN.get("aa") or {})
    ok(raised and e.get("error") == "the proxy lane is dead" and "pct" not in e and e.get("at"),
       f"a read that fails: its words stay - never a 'reading 5%' entry left behind (the page's bar ran forever) ({e})")
    MODE["bb"] = "gone"
    try:
        NFD.refresh("bb", force=True, cb=lambda m: None)
        gone = None
    except SystemExit as x:
        gone = str(x)
    e = dict(NFD._RUN.get("bb") or {})
    ok(gone and "Could not find that channel" in (e.get("error") or "") and "pct" not in e,
       f"a channel YouTube cannot find (nichefinder raises SystemExit): the same - its words, never 'reading' ({e})")
    ok(NFD.resting("aa", time.time()) and not NFD.resting("aa", time.time() + NFD.ERR_RETRY_S + 1) and not NFD.resting("cc"),
       f"resting: a failed read rests {NFD.ERR_RETRY_S // 60} min for the automatic refreshes; a section never read does not")
    MODE.clear()
    seen = []
    GATE["aa"] = threading.Event()
    t = threading.Thread(target=lambda: NFD.refresh("aa", force=True, cb=lambda m: None), daemon=True)
    t.start()
    time.sleep(.2)
    seen.append(dict(NFD._RUN.get("aa") or {}))
    GATE["aa"].set()
    t.join(10)
    ok(seen[0] and not seen[0].get("error") and seen[0].get("pct") == 5 and "aa" not in NFD._RUN and refreshed("aa"),
       f"a new read of it: never the older read's words over it while it runs; once it works, they are gone ({seen[0]})")


# ================================================================== REFRESH
def test_refresh():
    section("REFRESH")
    reset()
    MODE["aa"] = "error"
    ok(NFD.refresh_bg(["aa"], force=True) == ["aa"] and wait_bg(["aa"]) and NFD._RUN["aa"].get("error"),
       "a new section's first read fails: its words are on the page")
    MODE.clear()
    CALLS.clear()
    todo = NFD.refresh_bg(["aa"], force=True)          # the member's Refresh (POST /api/feeds/<sid>/refresh)
    ok(todo == ["aa"] and wait_bg(["aa"]) and CALLS == ["aa"] and "aa" not in NFD._RUN and refreshed("aa"),
       f"the member's Refresh reads it again at once - and it works now (before: refresh_bg skipped it, the Refresh did nothing) ({todo})")
    reset()
    MODE["aa"] = "error"
    NFD.refresh_bg(["aa"], force=True)
    wait_bg(["aa"])
    MODE.clear()
    CALLS.clear()
    ok(NFD.refresh_bg(["aa", "bb"]) == ["bb"] and wait_bg(["bb"]) and CALLS == ["bb"],
       "the page's daily refresh (not forced): the failed one rests - never read again on every page load; the others are read")
    NFD._RUN["aa"]["at"] = time.time() - NFD.ERR_RETRY_S - 1
    CALLS.clear()
    ok(NFD.refresh_bg(["aa"]) == ["aa"] and wait_bg(["aa"]) and CALLS == ["aa"] and "aa" not in NFD._RUN,
       f"...after {NFD.ERR_RETRY_S // 60} min the daily refresh reads it again by itself")
    reset()
    GATE["cc"] = threading.Event()
    first = NFD.refresh_bg(["cc"], force=True)
    time.sleep(.2)
    again = NFD.refresh_bg(["cc"], force=True)
    GATE["cc"].set()
    wait_bg(["cc"])
    ok(first == ["cc"] and again == [] and CALLS == ["cc"], f"a refresh that runs is never started twice - not even by a Refresh ({again})")


# ================================================================== BG
def test_bg():
    section("BG")
    reset()
    MODE["aa"] = "gone"
    ok(NFD.refresh_bg(["aa", "bb"], force=True) == ["aa", "bb"] and wait_bg(["aa", "bb"])
       and "Could not find" in (NFD._RUN.get("aa") or {}).get("error", "") and "bb" not in NFD._RUN and refreshed("bb"),
       "a SystemExit in the background thread (a channel YouTube cannot find): its words, and the next section is still read")
    reset()
    MODE["aa"] = "blocked"
    NFD.refresh_bg(["aa", "bb", "cc"], force=True)
    wait_bg(["aa", "bb", "cc"])
    rs = {s: dict(NFD._RUN.get(s) or {}) for s in ("aa", "bb", "cc")}
    ok(CALLS == ["aa"] and all("YouTube is blocking" in (r.get("error") or "") and "pct" not in r for r in rs.values()),
       f"a YouTube block: the rest are not read now - each says why, never a 'waiting' entry left for good ({rs})")
    MODE.clear()
    CALLS.clear()
    ok(NFD.refresh_bg(["bb"], force=True) == ["bb"] and wait_bg(["bb"]) and CALLS == ["bb"], "...and the member's Refresh reads them later")
    reset()
    NFD._w(NFD.FEEDS, [dict(sec_("aa", "Feed A"), refreshed=time.time())])   # (read meanwhile: under STALE old)
    ok(NFD.refresh_bg(["aa"]) == ["aa"] and wait_bg(["aa"], 3) and "aa" not in NFD._RUN and not CALLS,
       "the daily refresh of a section read meanwhile: nothing to read - and no 'waiting' entry left behind")


# ================================================================== API
def test_api():
    section("API")
    reset()
    from flask import Flask
    from app import feeds_api as FA
    fa = Flask("nichefeed_selftest")
    fa.register_blueprint(FA.bp)
    c = fa.test_client()
    MODE["aa"] = "error"
    NFD.refresh_bg(["aa"], force=True)
    wait_bg(["aa"])
    j = c.get("/api/feeds?auto=0").get_json() or {}
    run = next((s.get("run") for s in j.get("sections") or [] if s["id"] == "aa"), None)
    ok(run and run.get("error") == "the proxy lane is dead", f"the page shows the failed read's words under its section ({run})")
    MODE.clear()
    CALLS.clear()
    r = c.post("/api/feeds/aa/refresh")
    wait_bg(["aa"])
    j = c.get("/api/feeds?auto=0").get_json() or {}
    run = next((s.get("run") for s in j.get("sections") or [] if s["id"] == "aa"), "missing")
    ok(r.status_code == 200 and CALLS == ["aa"] and run is None and refreshed("aa"),
       f"its Refresh button (POST /api/feeds/aa/refresh): read again, the error gone ({r.status_code}, {CALLS}, {run})")


def main():
    try:
        for fn in (test_fail, test_refresh, test_bg, test_api):
            try:
                fn()
            except Exception as e:                     # noqa: BLE001
                import traceback
                traceback.print_exc()
                ok(False, f"{fn.__name__} crashed: {type(e).__name__}: {e}")
    finally:
        for g in GATE.values():
            g.set()
        shutil.rmtree(TMP, ignore_errors=True)
    print(f"\n{'ALL OK' if not N[1] else 'FAILED'} ({N[0]} checks{'' if not N[1] else f', {N[1]} failed'})")
    return 1 if N[1] else 0


if __name__ == "__main__":
    from studio.progress import live_output
    live_output()
    sys.exit(main())
