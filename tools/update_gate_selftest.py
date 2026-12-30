"""The 48-hour update rule (2026-11-15, Papa Tahibou TALL: "if the updates are paused they can't use the tool anymore in 48h"): yta_license's
update gate (floors, evidence, online, warning, arming + the kill switch, exemptions, time, tampering), its command line, the
studio's hook / bar / watch, the other starters (app.status start, Autopilot, page jobs, the console check), the scheduler of
studio/autoupdate.py and the check-in's new fields. No network, no real scheduler, never this PC's ~/.yta_license or licence:
throwaway git repositories in a temp folder, the internet / updater / check-in service faked by injection.

  .venv\\Scripts\\python.exe tools\\update_gate_selftest.py      -> "N ok, 0 failed"
(The repair of a member's own edits - studio/autoupdate.py run - is checked in tools/template_word_selftest.py.)"""
import contextlib, io, json, os, re, shutil, stat, subprocess, sys, tempfile, time
import urllib.request

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import yta_license as L                                             # noqa: E402

N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)


def _rm(p):
    def force(fn, path, *_):
        try:
            os.chmod(path, stat.S_IWRITE)
            fn(path)
        except OSError:
            pass
    shutil.rmtree(p, **({"onexc": force} if sys.version_info >= (3, 12) else {"onerror": force}))


TMP = tempfile.mkdtemp(prefix="update_gate_")
GENV = {"GIT_CONFIG_GLOBAL": os.path.join(TMP, "gitconfig"), "GIT_CONFIG_NOSYSTEM": "1"}
GOLD = {k: os.environ.get(k) for k in GENV}
open(GENV["GIT_CONFIG_GLOBAL"], "w").close()
os.environ.update(GENV)
SAVE = {k: getattr(L, k) for k in ("MACHINE_CACHE", "DEVICE_STATE", "DEVICES", "OFFICIAL_URL", "_login", "_checkin_later",
                                   "_spawn_decision", "KEY_FILE", "ROOT_FILE", "CHECK_BUDGET_S", "update_warned", "_g", "PASS_DIR")}
L.MACHINE_CACHE, L.DEVICE_STATE, L.DEVICES = (os.path.join(TMP, x) for x in ("machine.json", "state.json", "devices.json"))
L.PASS_DIR = os.path.join(TMP, "pass")                             # (the passes this process and its checks make: never the checkout's)
CHECKINS_LATER = []
L._login, L._checkin_later = (lambda: ""), (lambda: CHECKINS_LATER.append(1))
SPAWNS = []
L._spawn_decision = lambda root: (SPAWNS.append(root), True)[1]
_real_open = urllib.request.urlopen
urllib.request.urlopen = lambda *a, **k: (_ for _ in ()).throw(OSError("no network in this selftest"))
H, D = 3600, 86400
REAL0 = time.time()
P = {"member": "jane@mail.com", "id": "lic1", "name": "Jane"}
MH, DEV = L.member_hash(P), L.device_code()
SIM = {"now": REAL0}
CALLS = []
N_REPO = [0]


def g(cwd, *a, env=None):
    r = subprocess.run(["git", "-c", "user.name=selftest", "-c", "user.email=selftest@example.invalid", *a], cwd=cwd,
                       capture_output=True, text=True, env=dict(os.environ, **(env or {})))
    if r.returncode:
        raise RuntimeError(f"git {' '.join(a)}: {r.stderr.strip()}")
    return r.stdout


def put(root, rel, text):
    path = os.path.join(root, *rel.split("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


class S:
    pass


def official(up):
    forms = {up, up.replace("\\", "/"), up[:-4], up[:-4].replace("\\", "/")}
    return re.compile("^(" + "|".join(re.escape(f) for f in sorted(forms, key=len, reverse=True)) + r")(\.git)?/?$", re.I)


def repo(fetch=True, v2_date=None, fetch_env=None):
    """up (bare) / dev / member: the member at v1, upstream at v2 (dated v2_date), fetched by the member (TRACK = v2) or not"""
    N_REPO[0] += 1
    base = os.path.join(TMP, f"r{N_REPO[0]}")
    s = S()
    s.up, s.dev, s.mem = (os.path.join(base, x) for x in ("up.git", "dev", "member"))
    g(TMP, "init", "-q", "--bare", "-b", "main", s.up)
    g(TMP, "init", "-q", "-b", "main", s.dev)
    put(s.dev, ".gitignore", "/.autoupdate/\n")
    put(s.dev, "a.py", "A = 1\n")
    old = {"GIT_COMMITTER_DATE": f"@{int(REAL0 - 30 * D)} +0000", "GIT_AUTHOR_DATE": f"@{int(REAL0 - 30 * D)} +0000"}
    g(s.dev, "add", "-A"); g(s.dev, "commit", "-q", "-m", "v1", env=old); g(s.dev, "remote", "add", "origin", s.up)
    g(s.dev, "push", "-q", "origin", "main")
    g(TMP, "clone", "-q", s.up, s.mem)
    s.v1 = g(s.mem, "rev-parse", "HEAD").strip()
    put(s.dev, "a.py", "A = 2\n")
    e = {"GIT_COMMITTER_DATE": f"@{int(v2_date)} +0000", "GIT_AUTHOR_DATE": f"@{int(v2_date)} +0000"} if v2_date else None
    g(s.dev, "commit", "-q", "-am", "v2", env=e); g(s.dev, "push", "-q", "origin", "main")
    s.v2 = g(s.dev, "rev-parse", "HEAD").strip()
    if fetch:
        g(s.mem, "fetch", "-q", "origin", env=fetch_env)
    L.OFFICIAL_URL = official(s.up)
    for f in (L.MACHINE_CACHE, L.DEVICE_STATE):
        if os.path.exists(f):
            os.remove(f)
    L._upd_put(MH, L._root_id(s.mem), lic_seen={"lic1": REAL0 - 30 * D})   # (a member for a month - the new-licence grace is its own case)
    return s


@contextlib.contextmanager
def no_ls():
    """GitHub's own answer to this copy (the gate's ls-remote) fails, like the internet: the local test remote would always answer"""
    real = L._g
    L._g = lambda root, *a, **k: subprocess.CompletedProcess(a, 128, "", "fatal: unable to access: Could not resolve host") \
        if a and a[0] == "ls-remote" else real(root, *a, **k)
    try:
        yield
    finally:
        L._g = real


def state(**kw):
    """the check-in service's last answer as this PC keeps it (.yta-device.json): times are this PC's real clock"""
    st = {"member": MH, "device": DEV, "last_answer": REAL0, "last_ok": REAL0, "skew": 0.0, "wnow": REAL0 * 1000, "wnow_at": REAL0}
    if kw.pop("armed", True):
        st.update(gate="on", gate_at=REAL0, gate_seen=REAL0 - D)
    st.update(kw)
    st = {k: v for k, v in st.items() if v is not None}
    json.dump(st, open(L.DEVICE_STATE, "w"))


def wfloor(sha, due_h):
    """a Worker floor whose 48 h end due_h hours from REAL0 (negative = already passed)"""
    return {"floor": {"sha": sha, "due": (REAL0 + due_h * H) * 1000}, "floor_at": REAL0}


def failing(kind="edits", fetch_ok=True, gh=True, reason=None, files=None):
    """the updater, faked: one failed attempt at the simulated time (the record + the status file as autoupdate writes them)"""
    def run(root, by, wait):
        CALLS.append((by, round(wait)))
        ks = dict(L._rec_read(root).get("kind_since") or {})
        ks.setdefault(kind, SIM["now"])
        L._rec_write(root, last_try=SIM["now"], last_try_by=by, last_try_ok=False, fetch_ok=fetch_ok, kind=kind, kind_since=ks,
                     github_answered=gh, **({"last_fetch_ok": SIM["now"]} if fetch_ok else {}))
        st = L._au_status(root)
        st.update(last_result="refused", reason=reason or kind, files=files or [], blocked_since=st.get("blocked_since") or SIM["now"],
                  skipped_runs=int(st.get("skipped_runs") or 0) + 1, v=2)
        os.makedirs(os.path.join(root, ".autoupdate"), exist_ok=True)
        json.dump(st, open(os.path.join(root, ".autoupdate", "status.json"), "w"))
        return "done"
    return run


UP = lambda urls: {n: (True, b'{"ok": true}') for n in urls}                          # noqa: E731
DOWN = lambda urls: {n: (False, None) for n in urls}                                  # noqa: E731
ONLY = lambda name: (lambda urls: {n: (n == name, b"" if n == name else None) for n in urls})   # noqa: E731
NOQ = lambda p: None                                                                  # noqa: E731


def gate(s, h=0.0, upd=None, probe=UP, qc=NOQ, network=True, attempt=True, p=None, **kw):
    SIM["now"] = REAL0 + h * H
    return L.update_gate(p or P, root=s.mem, now=SIM["now"], network=network, attempt=attempt,
                         run_updater=upd or failing(), probe=probe, quick_checkin=qc, **kw)


def warned(s, hours_ago):
    L._rec_write(s.mem, warned_at=REAL0 - hours_ago * H, warned_by="check")


def brief(gq):
    return {k: gq.get(k) for k in ("state", "rule", "why_not", "tele", "reason", "online", "switch") if gq.get(k) is not None}


try:
    print("(d1) the floor")
    s = repo()
    state(**wfloor("ab" * 20, -2))
    warned(s, 30)
    L._rec_write(s.mem, last_fetch_ok=REAL0 - H)
    with no_ls():
        gq = gate(s, upd=failing(kind="network", fetch_ok=False, gh=False))
    ok(gq["state"] == "stopped" and gq["rule"] == "floor", f"the service's floor (not downloaded here: GitHub unreachable), due, a failed update, "
                                                          f"warned a day before, online: stopped {brief(gq)}")
    s = repo()
    state(**wfloor(s.v2, -2))
    gq = gate(s)
    ok(gq["state"] == "paused" and gq.get("why_not") == "not warned" and gq.get("stop_at") and abs(gq["stop_at"] - (REAL0 + 24 * H)) < 120,
       f"the same, never warned: paused, it stops 24 h from now {brief(gq)}")
    g(s.mem, "checkout", "-q", "-b", "side"); put(s.mem, "side.txt", "x\n"); g(s.mem, "add", "-A"); g(s.mem, "commit", "-q", "-m", "side")
    side = g(s.mem, "rev-parse", "HEAD").strip()
    g(s.mem, "checkout", "-q", "main")
    state(**wfloor(side, -2))
    L._rec_write(s.mem, fetch_ok=True, last_try=REAL0, last_try_ok=True, last_fetch_ok=REAL0)
    gq = gate(s, attempt=False)
    ok(gq["state"] != "stopped" and gq.get("tele") == "badfloor", f"a floor GitHub's main does not hold (right after a fetch): ignored {brief(gq)}")
    s = repo()
    state(soon=[[s.v2, (REAL0 + 20 * H) * 1000]], floor=None, floor_at=REAL0)
    warned(s, 30)
    gq = gate(s, attempt=False)
    ok(gq["state"] == "paused" and gq.get("stop_at") and abs(gq["stop_at"] - (REAL0 + 20 * H)) < 120,
       f"a newer update pushed 28 h ago, due in 20 h: paused, the stop date is its due ({brief(gq)}, stop_at {gq.get('stop_at')})")
    s = repo(fetch=True)                                       # the local floor: no answer from the service for 7 days
    state(armed=True, floor_at=REAL0 - 8 * D)
    gq = gate(s, h=47.98, upd=failing(fetch_ok=True))
    ok(gq["state"] == "paused" and gq.get("rule") is None, f"local floor: fetched 47h59m ago - not due yet, paused (known for a day) {brief(gq)}")
    warned(s, 0)
    gq = gate(s, h=48.2, upd=failing(fetch_ok=True))
    ok(gq["state"] == "stopped" and gq["rule"] == "floor" and gq.get("floor_src") == "local",
       f"local floor: fetched 48h12m ago (the last try 13 min before: retried), the update failed, warned: stopped {brief(gq)}")
    s = repo(fetch=True, v2_date=REAL0 - 5 * D)
    state(armed=True, floor_at=REAL0 - 8 * D)
    gq = gate(s, h=1, upd=failing(fetch_ok=True))
    ok(gq["state"] in ("ok", "paused") and gq.get("rule") is None,
       f"old commit dates pushed late (dated 5 days ago, fetched 1 h ago): not due {brief(gq)}")
    os.remove(os.path.join(s.mem, ".git", "logs", "refs", "remotes", "origin", "main"))
    warned(s, 30)
    gq = gate(s, h=1, upd=failing(fetch_ok=True))
    ok(gq["state"] == "stopped" and gq.get("floor_src") == "local",
       f"its reflog deleted: the commit dates decide (72 h) - the 5-day-old update it lacks stops it {brief(gq)}")

    print("(d2) a stop needs a failed update after the rule became due")
    s = repo()
    state(**wfloor(s.v2, -2))
    warned(s, 30)
    gq = gate(s, network=False)
    ok(gq["state"] == "paused" and gq.get("why_not") == "no attempt yet" and gq.get("need_net"),
       f"due, no update tried since: the local decision waits (paused, a network decision is asked) {brief(gq)}")
    CALLS.clear()
    gq = gate(s)
    ok(gq["state"] == "stopped" and CALLS and CALLS[0][0] == "check" and 0 < CALLS[0][1] <= 70,
       f"the network decision runs the update first (waited, at most 70 s), it fails: stopped {brief(gq)} {CALLS}")
    gq2 = gate(s, network=False)
    ok(gq2["state"] == "stopped", f"...and the local decision keeps that stop for the same HEAD / main / floor ({gq2['state']})")
    L._STOP_CACHE.clear()
    ok(L.update_stop(P, root=s.mem) and "paused since" in L.update_stop(P, root=s.mem), "update_stop (files only) says it too")
    t0 = time.time()
    r = L._run_updater(s.mem, "check", 5)
    rec = L._rec_read(s.mem)
    ok(r == "done" and rec.get("last_try_ok") is False and "missing" in str(rec.get("err")) and rec.get("last_try") >= t0 - 1,
       f"no studio/autoupdate.py at all: the gate records the failed attempt itself ({rec.get('err')})")
    put(s.mem, "studio/autoupdate.py", "import sys\nsys.exit(1)\n")
    t0 = time.time()
    r = L._run_updater(s.mem, "check", 90)                     # (90 s: a PC short of memory took over 30 s to start that Python -
    rec = L._rec_read(s.mem)                                   #  "running", nothing recorded yet, a FAIL that named only the old error)
    ok(r == "done" and "exit 1" in str(rec.get("err")) and rec.get("last_try") >= t0 - 1,
       f"an updater that exits 1 and writes nothing: recorded ({r}: {rec.get('err')})")
    put(s.mem, "studio/autoupdate.py", "import sys\nsys.exit(3)\n")
    before = L._rec_read(s.mem).get("last_try")
    r = L._run_updater(s.mem, "check", 30)
    ok(r == "busy" and L._rec_read(s.mem).get("last_try") == before, "exit 3 (another update runs): nothing recorded, it waits for that one")
    os.remove(os.path.join(s.mem, "studio", "autoupdate.py"))
    s = repo()
    state(**wfloor(s.v2, -2))
    warned(s, 30)
    SIM["now"] = REAL0
    gq = L.update_gate(P, root=s.mem, now=REAL0, run_updater=L._run_updater, probe=UP, quick_checkin=NOQ)
    ok(gq["state"] == "stopped", f"a deleted studio/autoupdate.py is no free pass: stopped {brief(gq)}")

    s2 = repo()                                                    # (2026-11-15 verify: the floor is a "soon" main that became due
    a0 = REAL0 - 240                                               #  after the service's last answer, 4 min ago - no check-in since)
    sv1 = {"floor": {"sha": s2.v1, "due": (REAL0 - 3 * D) * 1000}, "floor_at": a0, "last_answer": a0, "last_ok": a0,
           "wnow": a0 * 1000, "wnow_at": a0, "gate_at": a0}
    state(**sv1, soon=[[s2.v2, (REAL0 - 60) * 1000]])
    warned(s2, 30)
    gq = gate(s2)
    gl = gate(s2, network=False)
    L._STOP_CACHE.clear()
    us = L.update_stop(P, root=s2.mem)
    ok(gq["state"] == "stopped" and gq.get("floor") == s2.v2 and gq.get("floor_src") == "worker" and gl["state"] == "stopped"
       and us and "paused since" in us,
       f"a stop whose floor is a 'soon' main due since the service's last answer: the check, the studio's look and update_stop (the "
       f"console desks, app.status start, Autopilot) all say stopped ({brief(gq)}, local {gl['state']}, update_stop {bool(us)})")
    state(**dict(sv1, floor={"sha": s2.v2, "due": (REAL0 - 60) * 1000}, floor_at=REAL0), soon=[])
    L._STOP_CACHE.clear()
    us2 = L.update_stop(P, root=s2.mem)
    state(**sv1, soon=[])
    L._STOP_CACHE.clear()
    us3 = L.update_stop(P, root=s2.mem)
    ok(us2 and us3 is None, f"...the service's next answer naming it the floor keeps that stop; a main the service no longer names "
                            f"(neither its floor nor 'soon') never stops a console desk ({bool(us2)}, {us3})")

    print("(d3) a fully offline PC is never stopped")
    s = repo()
    state(**wfloor(s.v2, -2), last_answer=REAL0 - 2 * D)
    warned(s, 30)
    with no_ls():
        gq = gate(s, upd=failing(kind="network", fetch_ok=False, gh=False), probe=DOWN)
    ok(gq["state"] == "paused" and gq.get("why_not") == "offline", f"rule 1, nothing answers: paused {brief(gq)}")
    s = repo(fetch=False)
    state(armed=True, last_answer=REAL0 - 3 * D)
    warned(s, 0)
    with no_ls():
        gq = gate(s, h=49, upd=failing(kind="network", fetch_ok=False, gh=False), probe=DOWN)
        ok(gq["state"] == "paused" and gq.get("why_not") == "offline" and gq.get("rule") == "fetch",
           f"rule 2 (no download for 49 h), nothing answers: paused {brief(gq)}")
        gq = gate(s, h=49.3, upd=failing(kind="network", fetch_ok=False, gh=False), probe=ONLY("youtube"))
    ok(gq["state"] == "stopped" and gq["rule"] == "fetch" and gq.get("online") == "youtube",
       f"...only YouTube answers: online - stopped {brief(gq)}")

    print("(d4) which failures count")

    def rule2(kind, gh=False, probe=UP, ks_days=0.0, canary=None, lic_new=False, h=49):
        s = repo(fetch=False)
        state(armed=True, last_answer=REAL0 - 3 * D)
        warned(s, 0)
        if canary is not None:
            L._rec_write(s.mem, canary={"at": REAL0 + h * H, "ok": canary})
        if ks_days:
            L._rec_write(s.mem, kind_since={kind: REAL0 + h * H - ks_days * D})
        pl = dict(P, issued=time.strftime("%Y-%m-%d", time.localtime(REAL0 + h * H - 10 * H))) if lic_new else None
        with no_ls():
            return gate(s, h=h, upd=failing(kind=kind, fetch_ok=False, gh=gh), probe=probe, p=pl)
    gq = rule2("notfound", gh=True, canary=True)
    ok(gq["state"] == "stopped", f"404 / no access, GitHub's organisation answers 200: counts {brief(gq)}")
    gq = rule2("server", gh=True, canary=False)
    ok(gq["state"] == "paused" and gq.get("why_not") == "grace", f"a 404 while GitHub itself is broken (canary not 200 = 'server'): never {brief(gq)}")
    gq = rule2("network", probe=ONLY("worker"))
    ok(gq["state"] == "stopped", f"GitHub unreachable while the check-in service answers: counts {brief(gq)}")
    for k in ("server", "slow"):
        gq = rule2(k, gh=k == "server")
        ok(gq["state"] == "paused", f"{k}: never counts {brief(gq)}")
    for k, short, long_ in (("tls", 3, 8), ("ownership", 3, 8), ("locked", 2, 3.2)):
        a, b = rule2(k, ks_days=short), rule2(k, ks_days=long_)
        ok(a["state"] == "paused" and b["state"] == "stopped", f"{k}: only after its grace ({short} days: {a['state']}, {long_} days: {b['state']})")
    gq = rule2("notfound", gh=True, canary=True, lic_new=True)
    ok(gq["state"] == "paused", f"a new licence (issued 10 h ago, its signed date) whose GitHub access lags: no stop {brief(gq)}")

    print("(d5) a day of warning first")
    s = repo()
    state(**wfloor(s.v2, -2))
    gq = gate(s)
    line = L.update_line(gq)
    ok(gq["state"] == "paused" and line.startswith("UPDATES PAUSED") and "Without the update it stops starting new work on" in line,
       f"never warned: paused, and the line names the day it would stop ({line[:110]}...)")
    L.update_warned("check", root=s.mem, payload=P)
    w1 = L._rec_read(s.mem).get("warned_at")
    L.update_warned("page", root=s.mem, payload=P)
    ok(w1 and L._rec_read(s.mem).get("warned_at") == w1 and L._rec_read(s.mem).get("warned_by") == "check"
       and L._upd_get(MH, L._root_id(s.mem)).get("warned_at"), "the warning is stamped once per pause - in the git record and this PC's marks")
    s = repo()
    state(**wfloor(s.v2, -2), wa=30 * H, wa_at=REAL0)
    gq = gate(s)
    ok(gq["state"] == "stopped", f"local stamps gone, the service says it warned 30 h ago: stopped {brief(gq)}")
    s = repo()
    state(**wfloor(s.v2, -2))
    warned(s, 23)
    gq = gate(s)
    ok(gq["state"] == "paused" and gq.get("why_not") == "not warned", f"warned 23 h ago: not yet {brief(gq)}")
    for src in ("check", "page", "autopilot"):
        s = repo()
        L.update_warned(src, root=s.mem, payload=P)
        ok(L._rec_read(s.mem).get("warned_by") == src, f"a warning from {src} is stamped")

    print("(d6) arming and the owner's switch")

    def due_stop(**st):
        s = repo()
        state(**dict(wfloor(s.v2, -2), **st))
        warned(s, 30)
        return s
    s = due_stop(armed=False)
    gq = gate(s)
    ok(gq["state"] == "warn" and gq["tele"] == "wouldstop", f"the service never sent a switch (before its update): warn only {brief(gq)}")
    s = due_stop(gate="off", gate_at=REAL0, gate_seen=REAL0)
    gq = gate(s)
    ok(gq["state"] == "off", f"switch off: no stop {brief(gq)}")
    s = due_stop(gate="warn", gate_at=REAL0, gate_seen=REAL0)
    ok(gate(s)["state"] == "warn", "switch warn: bars and lines only")
    s = due_stop(gate="off", gate_at=REAL0 - 80 * H, gate_seen=REAL0 - 90 * H)
    gq = gate(s)
    ok(gq["state"] == "stopped", f"an 'off' older than 72 h turns back on {brief(gq)}")
    s = due_stop(breaker=20)
    ok(gate(s)["state"] == "warn", "the breaker (many PCs with access errors): warn only")
    s = due_stop(gate="on", gate_at=REAL0 - 3 * H, gate_seen=REAL0 - D)

    def qc_off(pl):
        st = L._state()
        st.update(gate="off", gate_at=SIM["now"])                   # (answered at the simulated time: the real clock is minutes
        #                                                              on by L3.12 - a switch dated over 5 min ahead counts as none)
        L._save_state(st)
    gq = gate(s, qc=qc_off)
    ok(gq["state"] == "off", f"right before a stop the switch is asked again - the owner turned it off: no stop {brief(gq)}")
    s = repo()
    json.dump(dict(member=L.member_hash({"member": "other@mail.com"}), device=DEV, gate="on", gate_at=REAL0, gate_seen=REAL0,
                   **wfloor(s.v2, -2)), open(L.DEVICE_STATE, "w"))
    warned(s, 30)
    ok(gate(s)["state"] != "stopped", "a state copied from another licence counts as none")
    st = {}
    L._gate_answer(st, {"id": 1, "verdict": "ok"}, REAL0)
    ok("gate" not in st and "gate_seen" not in st, "an answer of a service before the rule (no gate field): no switch, the PC stays unarmed")
    s = repo()
    json.dump({"member": MH, "device": DEV}, open(L.DEVICE_STATE, "w"))
    L._upd_put(MH, L._root_id(s.mem), first=REAL0 - 8 * D)
    warned(s, 0)
    gq = gate(s, h=49, upd=failing(kind="network", fetch_ok=False, gh=False), probe=ONLY("github"))
    ok(gq["state"] == "warn" and gq.get("armed") is False, f"no answer from the service for 8 days while GitHub answers (a network that blocks it): "
                                                          f"never armed - the off switch could never reach it {brief(gq)}")
    s = repo()
    json.dump({"member": MH, "device": DEV}, open(L.DEVICE_STATE, "w"))
    warned(s, 0)
    L._rec_write(s.mem, canary={"at": REAL0 + 49 * H, "ok": True})
    gq = gate(s, h=49, upd=failing(kind="auth", fetch_ok=False, gh=True), probe=ONLY("github"))
    ok(gq["state"] == "warn" and gq.get("armed") is False, f"never reached the service + GitHub refuses it (canary 200): still not armed {brief(gq)}")
    s = repo()
    state(**wfloor(s.v2, -2))
    warned(s, 30)
    gate(s, attempt=False)                                     # (a network decision: the seen switch goes into the git record too)
    os.remove(L.DEVICE_STATE)
    os.remove(L.MACHINE_CACHE)
    L._upd_put(MH, L._root_id(s.mem), lic_seen={})
    with no_ls():
        gq = gate(s, probe=ONLY("github"), upd=failing(kind="network", fetch_ok=False, gh=False))
    ok(L._rec_read(s.mem).get("gate_seen") and gq.get("armed") is True, f"the switch seen once stays in the git record: deleting .yta-device.json "
                                                                        f"and machine.json never un-arms the copy {brief(gq)}")

    print("(d7) never stopped: the owner, his addresses, copies that never had git")
    calls = []
    real_g = L._g
    L._g = lambda *a, **k: (calls.append(a), real_g(*a, **k))[1]
    alt = "owner-second-address@example.invalid"     # made up: the owner's real other addresses never appear in the tool's files
    alt_h = L.member_hash({"member": alt})
    L.OWNER_MEMBERS.add(alt_h)                         # stands in for one of the shipped hashes for this check only
    try:
        s = repo()
        r1 = L.update_gate({"member": "member@example.invalid", "id": "o"}, root=s.mem, run_updater=failing(), probe=UP, quick_checkin=NOQ)
        r2 = L.update_gate({"member": alt, "id": "b"}, root=s.mem, run_updater=failing(), probe=UP, quick_checkin=NOQ)
        nog = os.path.join(TMP, "zipcopy")
        os.makedirs(nog, exist_ok=True)
        r3 = L.update_gate(P, root=nog, run_updater=failing(), probe=UP, quick_checkin=NOQ)
        ok(r1["state"] == "exempt" and r2["state"] == "exempt" and r3["state"] == "nogit" and not calls,
           f"owner licence / Papa Tahibou TALL's other address (hash only) / a never-git copy: exempt, no git call ({r1['state']}, {r2['state']}, {r3['state']}, {len(calls)} calls)")
    finally:
        L._g = real_g
        L.OWNER_MEMBERS.discard(alt_h)
    ok(L.OWNER_MEMBERS and all(re.fullmatch(r"member:[0-9a-f]{24}", x) for x in L.OWNER_MEMBERS) and alt_h not in L.OWNER_MEMBERS,
       "OWNER_MEMBERS ships hashes only")
    s = repo()
    state(armed=True, last_answer=REAL0 - 2 * D)
    L.update_gate(P, root=s.mem, run_updater=failing(), probe=UP, quick_checkin=NOQ)     # (this copy had git)
    shutil.move(os.path.join(s.mem, ".git"), os.path.join(s.mem, "_git_moved"))
    L._upd_put(MH, L._root_id(s.mem), nogit_since=REAL0 - 49 * H, warned_at=REAL0 - 30 * H)
    gq = gate(s)
    ok(gq["state"] == "stopped" and gq["rule"] == "nogit" and "lost its git connection" in L.update_needed_line(gq),
       f"it had git, .git went 49 h ago: stopped (the hint: connect me to GitHub step 5) {brief(gq)}")
    gqn = gate(s, probe=DOWN, qc=NOQ)
    ok(gqn["state"] != "stopped", f"...offline: never {gqn['state']}")
    nog2 = os.path.join(TMP, "zipcopy2")
    os.makedirs(nog2, exist_ok=True)
    state(armed=True, ng=50 * H, ng_at=REAL0)
    L._upd_put(MH, L._root_id(nog2), warned_at=REAL0 - 30 * H)
    gq = L.update_gate(P, root=nog2, now=REAL0, run_updater=failing(), probe=UP, quick_checkin=NOQ)
    ok(gq["state"] == "stopped", f"a never-git copy the owner's NOGIT switch names (ng 50 h): stopped {brief(gq)}")
    real_f = L._facts
    L._facts = lambda *a, **k: 1 / 0
    try:
        gq = L._gate_safe(P, root=repo().mem, run_updater=failing(), probe=UP, quick_checkin=NOQ)
    finally:
        L._facts = real_f
    ok(gq["state"] == "unknown" and gq["tele"] == "err", f"a bug in the rule: unknown, never a stop ({gq})")

    print("(d8) the clock")
    s = repo()
    state(**wfloor(s.v2, -2))
    warned(s, 30)
    gq = gate(s, h=-72)
    ok(gq["state"] == "stopped", f"the clock set back 3 days: git's own times + the service's clock still decide - stopped {brief(gq)}")
    s = repo()
    state(**wfloor(s.v2, -6), skew=3 * H)
    warned(s, 30)
    gq = gate(s)
    ok(gq["state"] == "stopped" and gq.get("clock") and "clock" in json.dumps(L.update_line(dict(gq, state="paused"))),
       f"the clock 3 h off: a note, no exemption {brief(gq)}")

    print("(d9) tampering")
    s = repo()
    state(**wfloor(s.v2, -2))
    warned(s, 30)
    g(s.mem, "replace", "--graft", "HEAD", s.v2)
    gq = gate(s)
    ok(gq["state"] == "stopped", f"git replace --graft (fakes the update's ancestry): still behind {brief(gq)}")
    g(s.mem, "replace", "-d", s.v1)
    put(s.mem, ".git/info/grafts", f"{s.v1} {s.v2}\n")
    gq = gate(s)
    ok(gq["state"] == "stopped", f".git/info/grafts: still behind {brief(gq)}")
    os.remove(os.path.join(s.mem, ".git", "info", "grafts"))
    other = repo(fetch=False)
    L.OFFICIAL_URL = official(s.up)
    os.environ["GIT_DIR"], os.environ["GIT_INDEX_FILE"] = os.path.join(other.dev, ".git"), "x.index"
    try:
        state(**wfloor(s.v2, -2))
        gq = gate(s)
    finally:
        os.environ.pop("GIT_DIR", None), os.environ.pop("GIT_INDEX_FILE", None)
    ok(gq["state"] == "stopped", f"GIT_DIR / GIT_INDEX_FILE pointing elsewhere: ignored {brief(gq)}")
    s = repo()
    state(armed=True, floor_at=REAL0 - 8 * D, last_answer=REAL0 - 3 * D)
    g(TMP, "clone", "-q", "--bare", s.up, s.up[:-4] + "_copy.git")
    g(s.mem, "remote", "set-url", "origin", s.up[:-4] + "_copy.git")
    warned(s, 0)
    gq = gate(s, h=49, upd=failing(kind="noremote", fetch_ok=False, gh=False))
    ok(gq["state"] == "stopped" and gq.get("reason") == "noremote", f"the remote set to a copy: 'noremote' counts as a failed download {brief(gq)}")
    s = repo()
    state(armed=True, floor_at=REAL0 - 8 * D, last_answer=REAL0 - 3 * D)
    g(TMP, "clone", "-q", "--bare", s.up, s.up[:-4] + "_m.git")
    g(s.mem, "config", f"url.{s.up[:-4]}_m.git.insteadOf", s.up)
    warned(s, 0)
    gq = gate(s, h=49, upd=failing(kind="noremote", fetch_ok=False, gh=False))
    ok(gq["state"] == "stopped" and gq.get("reason") == "noremote", f"a url.insteadOf redirect: seen (get-url) {brief(gq)}")
    s = repo(fetch=False)
    state(armed=True, last_answer=REAL0 - 3 * D)
    fh = os.path.join(s.mem, ".git", "FETCH_HEAD")
    open(fh, "w").write("junk\n")
    os.utime(fh, (REAL0 + 48.9 * H, REAL0 + 48.9 * H))
    warned(s, 0)
    gq = gate(s, h=49, upd=failing(kind="network", fetch_ok=False, gh=False))
    ok(gq["state"] == "stopped" and gq["rule"] == "fetch", f"FETCH_HEAD touched with junk: no download {brief(gq)}")
    s = repo()
    os.makedirs(os.path.join(s.mem, ".git", "yta-update.json"))
    state(**wfloor(s.v2, -2))
    gq = L._gate_safe(P, root=s.mem, run_updater=lambda r, b, w: "done", probe=UP, quick_checkin=NOQ)
    ok(L._rec_read(s.mem) == {} and gq["state"] in ("paused", "warn", "running"), f"a folder where the record should be: read as empty, no crash, no free pass ({gq['state']})")

    print("(d10) the command line")
    SAVED_W = L.update_warned
    L.update_warned = lambda *a, **k: None                          # (never this checkout's own git record)

    def cli(argv, gq):
        seen = []

        def fake(p, **kw):
            seen.append(kw)
            return gq(p, **kw) if callable(gq) else dict(gq)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = L.main(argv, gate=fake)
        return rc, out.getvalue(), seen
    STOP = {"state": "stopped", "rule": "floor", "since": REAL0 - 3 * D, "reason": "conflict", "files": ["studio/x.py"]}
    rc, out, seen = cli(["check"], STOP)
    ok(rc == 5 and out.startswith("UPDATE NEEDED - Your studio needs its latest update (paused since ") and "LICENSE OK" not in out
       and "your own changes to studio/x.py block it" in out, f"stopped: exit 5, UPDATE NEEDED, no LICENSE OK ({out.strip()[:120]}...)")
    rc, out, _ = cli(["check"], {"state": "running", "last_ok": REAL0 - 3 * D})
    ok(rc == 5 and out.startswith("UPDATE RUNNING"), f"an update running that would stop it: exit 5 (UPDATE RUNNING) {out.strip()[:80]}")
    rc, out, _ = cli(["check"], {"state": "paused", "last_ok": REAL0 - D, "reason": "conflict", "files": ["a.py"], "bg": True})
    lines = out.strip().splitlines()
    ok(rc == 0 and len(lines) == 2 and lines[0].startswith("LICENSE OK") and lines[1].startswith("UPDATES PAUSED")
       and "updating itself in the background" in lines[1], f"an early update in the background: LICENSE OK + ONE paused line, exit 0 ({lines[-1][:90]})")
    rc, out, _ = cli(["check"], {"state": "ok"})
    ok(rc == 0 and len(out.strip().splitlines()) == 1 and out.startswith("LICENSE OK"), "fine: LICENSE OK only, nothing else")
    rc, out, seen = cli(["check", "--no-update"], {"state": "ok"})
    ok(seen and seen[0].get("attempt") is False and seen[0].get("network") is True, f"--no-update: decided without starting an update ({seen})")
    calls2 = []
    real_call = L.subprocess.call
    L.subprocess.call = lambda args, **k: (calls2.append(args), 0)[1]
    try:
        rc, out, _ = cli(["check"], {"state": "ok", "updated": {"n": "12", "files": ["library/fonts/LICENSES.md"], "backup": "20261116-010203"}})
    finally:
        L.subprocess.call = real_call
    ok(rc == 0 and out.startswith("UPDATED - 12 new change(s), your edits to library/fonts/LICENSES.md kept (a copy: .autoupdate/backup/20261116-010203)")
       and "python -m studio.whatsnew" in out and calls2 and "--after-update" in calls2[0],
       f"updated: the UPDATED line, then the check again by the new code ({out.strip()[:100]}...)")
    n0 = []
    for argv in (["renew"], ["device"], ["checkin", "--quiet"]):
        with contextlib.redirect_stdout(io.StringIO()):
            L.main(argv, gate=lambda p, **kw: (n0.append(argv), {"state": "stopped"})[1])
    ok(not n0, f"renew / device / checkin never run the rule ({n0})")
    kf, rf = os.path.join(TMP, "k.key"), os.path.join(TMP, "k.root")
    L.KEY_FILE, L.ROOT_FILE = kf, rf
    code = open(SAVE["KEY_FILE"], encoding="utf-8").read().strip() if os.path.exists(SAVE["KEY_FILE"]) else ""
    if code:
        rc, out, _ = cli(["install", code, "--no-update"], STOP)
        ok(rc == 5 and os.path.exists(kf) and out.startswith("LICENSE INSTALLED") and "UPDATE NEEDED" in out,
           f"install while stopped: the licence is saved, exit 5 ({out.strip()[:90]}...)")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            L.main(["gate", "--json"])
        d = json.loads(out.getvalue().strip().splitlines()[-1])
        ok(isinstance(d, dict) and "state" in d, f"gate --json prints the decision ({d})")
    else:
        print("  --  no licence file in this checkout: install / gate --json skipped")
    L.KEY_FILE, L.ROOT_FILE = SAVE["KEY_FILE"], SAVE["ROOT_FILE"]
    s = repo()
    state(**wfloor(s.v2, -2))
    warned(s, 30)
    put(s.mem, "studio/autoupdate.py", f"import os, time\nopen(os.path.join({s.mem!r}, 'sleeper.pid'), 'w').write(str(os.getpid()))\ntime.sleep(300)\n")
    L.CHECK_BUDGET_S = 15
    t0 = time.time()
    try:
        rc, out, _ = cli(["check"], lambda p, **kw: L.update_gate(P, root=s.mem, probe=UP, quick_checkin=NOQ, **kw))
    finally:
        L.CHECK_BUDGET_S = SAVE["CHECK_BUDGET_S"]
        try:
            pid = int(open(os.path.join(s.mem, "sleeper.pid")).read())
            subprocess.run(["taskkill", "/F", "/PID", str(pid)] if os.name == "nt" else ["kill", "-9", str(pid)], capture_output=True)
        except (OSError, ValueError):
            pass
    took = time.time() - t0
    ok(took < 15 + 10 and rc == 5 and out.startswith("UPDATE RUNNING"), f"an updater that hangs: check still answers within its budget ({took:.0f} s, exit {rc}: {out.strip()[:60]})")
    L.update_warned = SAVED_W

    print("(d11) the studio server")
    from app import server as SV, jobs as J
    eps = {r.endpoint for r in SV.app.url_map.iter_rules() if set(r.methods) - {"GET", "HEAD", "OPTIONS"}}
    ok(eps and not (SV.WORK & SV.OPEN) and eps == SV.WORK | SV.OPEN,
       f"every POST / DELETE route is in exactly one of WORK ({len(SV.WORK)}) / OPEN ({len(SV.OPEN)}) - {len(eps)} routes"
       + (f" - missing: {sorted(eps - SV.WORK - SV.OPEN)}" if eps - SV.WORK - SV.OPEN else ""))
    ok([f.__name__ for f in SV.app.before_request_funcs[None]][:3] == ["_this_pc_only", "_update_gate", "_count_in"],
       "the hook runs after the same-PC check and before the request count")
    c = SV.app.test_client()
    J.UPDATE["g"] = {"state": "stopped", "since": REAL0 - 3 * D, "reason": "conflict", "files": ["studio/x.py"]}
    SV._UPD["head"] = SV._git_head()
    r = c.post("/api/upload", data={})
    d = r.get_json() or {}
    ok(r.status_code == 423 and "Your studio needs its latest update" in str(d.get("error")) and d.get("update", {}).get("state") == "stopped"
       and d.get("state", {}).get("refused") is True, f"stopped: new work (a new video) is refused - 423 with the reason ({r.status_code}, {str(d.get('error'))[:60]})")
    opens = [("/api/restart", {}), ("/api/bug/preview", {}), ("/api/settings", []), ("/api/premiere", {}), ("/api/cloud/stop", {}),
             ("/api/jobs/nope/cancel", {})]
    codes = [c.post(u, json=b).status_code for u, b in opens]
    ok(423 not in codes, f"...but never Restart, the bug report, the settings, Premiere, stopping a cloud render, cancel ({codes})")
    ok(c.get("/api/jobs").status_code != 423, "...and a GET never")
    SV._UPD["head"] = "0" * 40
    ok(c.post("/api/upload", data={}).status_code != 423, "HEAD moved since the decision (it updated): never refused on the old decision")
    SV._UPD["head"] = SV._git_head()
    J.UPDATE["g"] = None
    ok(c.post("/api/upload", data={}).status_code != 423, "no decision (unknown): never refused")
    J.UPDATE["g"] = {"state": "paused", "last_ok": REAL0 - D, "since": REAL0 - D, "stop_at": REAL0 + D, "reason": "conflict", "files": ["a.py"]}
    stamps = []
    import yta_license as YLm
    real_w = YLm.update_warned
    YLm.update_warned = lambda by, *a, **k: stamps.append(by)
    try:
        v = c.get("/api/version?bar=1").get_json()
        v2 = c.get("/api/version").get_json()
        got = list(stamps)
        rs = c.post("/api/update/seen", json={})
    finally:
        YLm.update_warned = real_w
    ok(v.get("update", {}).get("state") == "paused" and v["update"].get("stop_at") and got == [] and v2.get("update")
       and rs.status_code == 200 and stamps == ["page"],
       f"/api/version carries the bar's state and never stamps the warning (any web page can load a GET); the page's POST "
       f"/api/update/seen does: {v.get('update')} {stamps}")
    rs = c.post("/api/update/seen", json={}, headers={"Origin": "https://evil.example", "Sec-Fetch-Site": "cross-site"})
    ok(rs.status_code == 403, f"...and another web site's POST is refused ({rs.status_code})")
    runs = []

    class _R:
        def __init__(self, out, rc=0):
            self.stdout, self.returncode = out, rc
    real_run = SV.subprocess.run
    SV.subprocess.run = lambda cmd, **k: (runs.append(cmd), _R('{"state": "paused", "since": 1}\n'))[1]
    try:
        gq = SV._update_refresh(net=False)
        good = J.UPDATE["g"]
        SV.subprocess.run = lambda cmd, **k: (runs.append(cmd), _R("Traceback...\n", 1))[1]
        SV._update_refresh(net=True)
        kept = J.UPDATE["g"]
    finally:
        SV.subprocess.run = real_run
    ok(gq and good.get("state") == "paused" and kept == good and "gate" in runs[0] and "--json" in runs[0] and "--network" not in runs[0]
       and "--network" in runs[1], "the watch asks `yta_license.py gate --json` (the code on disk); a failed answer keeps the last one")
    refreshed = []
    real_ref, real_busy = SV._update_refresh, SV._busy_now
    SV._update_refresh = lambda net=False, busy=False: refreshed.append((net, busy)) or None
    try:
        J.UPDATE["g"] = {"state": "ok"}
        SV._UPD.update(head=SV._git_head(), local_at=time.time(), net_at=time.time(), early_at=0)
        SV._busy_now = lambda: "the video X"
        did1 = SV._update_tick()
        SV._busy_now = lambda: None
        did2 = SV._update_tick()
        J.UPDATE["g"] = {"state": "stopped", "since": 1}
        SV._UPD.update(net_at=0)
        SV._busy_now = lambda: "the video X"
        did3 = SV._update_tick()
    finally:
        SV._update_refresh, SV._busy_now = real_ref, real_busy
    ok(did1 is None and did2 == "early" and did3 == "net" and refreshed == [(True, False), (True, True)],
       f"the early look waits while the studio is busy; a stopped copy is asked again every 30 min ({did1}, {did2}, {did3}, {refreshed})")

    print("(d12) the other ways to start work")
    from app import status as STS
    proj = os.path.join(TMP, "projects")
    os.makedirs(os.path.join(proj, "vid1"), exist_ok=True)
    json.dump({"id": "vid1", "slug": "vid1", "status": "waiting", "stage": "upload", "options": {"runner": "claude"}, "created": 1},
              open(os.path.join(proj, "vid1", "job.json"), "w"))
    real_proj, real_stop = STS.PROJ, YLm.update_stop
    STS.PROJ, YLm.update_stop = proj, (lambda *a, **k: "Your studio needs its latest update (paused since 2026-11-11). Tell Claude: update - your own changes are kept.")
    err = io.StringIO()
    code = None
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            STS.main(["start", "vid1"])
    except SystemExit as e:
        code = e.code
    finally:
        STS.PROJ, YLm.update_stop = real_proj, real_stop
    ok(code == 5 and "UPDATE NEEDED" in err.getvalue() and json.load(open(os.path.join(proj, "vid1", "job.json")))["status"] == "waiting",
       f"app.status start while stopped: exit 5, the request stays waiting ({code})")
    from studio import autopilot as AP
    J.UPDATE["g"] = {"state": "stopped", "since": REAL0 - 3 * D}
    stamps = []
    YLm.update_warned = lambda by, *a, **k: stamps.append(by)
    try:
        lp = AP._licence_problem()
        nts = [n for n in AP.notices() if n["id"].startswith("notice-update-")]
    finally:
        YLm.update_warned = real_w
    ok(lp and lp.startswith("update: Your studio needs its latest update"), f"Autopilot makes nothing while stopped ({lp[:60] if lp else lp})")
    ok(nts and "latest update" in nts[0]["title"] and stamps == ["autopilot"], f"...and its bell says so (the warning is stamped): {nts[:1]}")
    real_lp, real_proj2 = J.licence_problem, J.PROJ
    J.licence_problem, J.PROJ = (lambda confirm=True: None), proj
    jb = {"id": "vid1", "slug": "vid1", "status": "queued", "stage": "upload", "options": {}, "stages": {k: {"status": "waiting"} for k, _ in J.STAGES}}
    J.RT.setdefault("vid1", {})
    try:
        J.pipeline(jb)
    finally:
        J.licence_problem, J.PROJ = real_lp, real_proj2
    jl = os.path.join(proj, "vid1", "job.log")
    ok(jb["status"] == "interrupted" and os.path.exists(jl) and "[update]" in open(jl, encoding="utf-8").read(),
       f"a page job while stopped: left 'interrupted' (it resumes after the update), its log says why ({jb['status']})")
    J.UPDATE["g"] = None
    tok = L._pass_new("selftest")
    old_tok = os.environ.get("_YTA_UPD_JOB")
    os.environ["_YTA_UPD_JOB"] = tok
    try:
        envj = J.env()
    finally:
        os.environ.pop("_YTA_UPD_JOB") if old_tok is None else os.environ.__setitem__("_YTA_UPD_JOB", old_tok)
    ok(envj.get("_YTA_UPD_JOB") == tok and L._pass_ok(tok) and not L._pass_ok("1") and not L._pass_ok("0" * 32),
       "a step of an admitted job carries the studio's pass (a random token in .autoupdate/pass/), never a value anyone could type")

    def console(argv, env=None, stopped=True, top=True):
        real_argv, real_stop2 = getattr(sys, "orig_argv", None), L.update_stop
        sys.orig_argv = [sys.executable] + argv
        L.update_stop = (lambda *a, **k: "Your studio needs its latest update (paused since 2026-11-11). Tell Claude: update - your own changes are "
                         "kept.") if stopped else (lambda *a, **k: None)
        old = {k: os.environ.get(k) for k in ("_YTA_LICENSE_OK", "_YTA_UPD_JOB")}
        os.environ.pop("_YTA_LICENSE_OK", None)
        os.environ.pop("_YTA_UPD_JOB", None)
        os.environ.update(env or {})
        try:
            with contextlib.redirect_stderr(io.StringIO()):
                L._console_update_check(P, top)
            return 0, os.environ.get("_YTA_UPD_JOB")
        except SystemExit as e:
            return e.code, None
        finally:
            sys.orig_argv, L.update_stop = real_argv, real_stop2
            for k, v in old.items():
                os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
    good = L._pass_new("a desk admitted before the stop")
    st_py = os.path.join(L.ROOT, "tools", "zz_any_selftest.py")
    r = [console(["-m", "studio.render_parts", "x"])[0], console(["-m", "studio.bugreport", "list"])[0], console(["-m", "app.reaper", "show", "x"])[0],
         console(["-m", "studio.render_parts", "x"], {"_YTA_UPD_JOB": good})[0], console(["-X", "utf8", "-m", "studio.fetch", "y"])[0],
         console(["-m", "studio.autoupdate", "run"])[0]]
    ok(r == [5, 0, 0, 0, 5, 0], f"the console: a desk (python -m studio.render_parts) exit 5; the bug report, a `show`, the update itself and the "
                                f"step of work admitted before the stop (its pass) run ({r})")
    r = [console(["-m", "studio.render_parts", "x"], {"_YTA_UPD_JOB": "1"})[0], console(["-c", "import studio"])[0],
         console(["tools/x.py"])[0], console(["-m", "cProfile", "-o", "x.prof", "-m", "studio.render_parts", "x"])[0],
         console(["-m", "pdb", os.path.join("studio", "render_parts.py")])[0],
         console(["-m", "studio.render_parts"], {"_YTA_LICENSE_OK": "1"}, top=False)[0]]
    ok(r == [5, 5, 5, 5, 5, 5], f"...a typed _YTA_UPD_JOB, python -c, a script, a profiler / debugger wrapper and _YTA_LICENSE_OK=1 without a pass are "
                                f"refused while stopped (2026-11-15 review) ({r})")
    rc, tok = console([st_py])
    rc2, tok2 = console(["-m", "app.status", "start", "x"], {"_YTA_UPD_JOB": tok or ""}, top=False)
    ok(rc == 0 and L._pass_ok(tok) and rc2 == 0, f"a selftest (tools/*selftest*.py) always runs - and its child steps pass on its pass ({rc}, {rc2})")
    rc, tok = console(["-m", "studio.render_parts", "x"], stopped=False)
    ok(rc == 0 and L._pass_ok(tok), "a desk admitted while not stopped gets a pass for its own child steps (they finish if a stop comes meanwhile)")
    old_p = os.path.join(L.PASS_DIR, good)
    os.utime(old_p, (time.time() - L.PASS_TTL_S - 60,) * 2)
    ok(not L._pass_ok(good) and console(["-m", "studio.render_parts", "x"], {"_YTA_UPD_JOB": good})[0] == 5,
       "a pass older than 48 h no longer counts (a copied one runs out)")
    os.environ["_YTA_UPD_JOB"] = L._pass_new("x")
    try:
        L._STOP_CACHE.clear()
        passed = L.update_stop(P, root=TMP)
    finally:
        os.environ.pop("_YTA_UPD_JOB", None)
    ok(passed is None, "update_stop (app.status start, Autopilot) lets a step with a valid pass finish")

    print("(b7) the page's update bar in headless Chrome (a stand-in studio on 127.0.0.1)")
    import glob, shutil as _sh, threading
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    STATIC = os.path.join(ROOT, "app", "static")
    UG = {"update": {"state": "ok"}, "asked": [], "seen": 0}
    PAGE = ('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            '<script src="/static/i18n.js"></script></head><body style="margin:0">'
            '<header style="position:sticky;top:0;background:#222;color:#fff">studio</header><main style="height:2000px">x</main>'
            '<iframe id="fr" src="/framed" style="width:300px;height:200px"></iframe>'
            '<script src="/static/restart.js"></script></body></html>')

    class Stub(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *a):
            pass

        def _send(self, code, body, ctype):
            b = body if isinstance(body, bytes) else body.encode("utf-8")
            self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(b)))
            self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(b)

        def do_GET(self):
            path, _, q = self.path.partition("?")
            if path in ("/", "/framed"):
                return self._send(200, PAGE.replace('<iframe id="fr" src="/framed" style="width:300px;height:200px"></iframe>', "")
                                  if path == "/framed" else PAGE, "text/html; charset=utf-8")
            if path == "/set":
                UG["update"] = json.loads(urllib.parse.unquote(q))
                return self._send(200, "{}", "application/json")
            if path == "/api/version":
                UG["asked"].append(q)
                return self._send(200, json.dumps({"boot": "b1", "stale": False, "loaded": "x", "on_disk": "x", "update": UG["update"]}),
                                  "application/json")
            if path == "/api/settings":
                return self._send(200, json.dumps({"lang": None, "look": "night"}), "application/json")
            if path.startswith("/static/"):
                f = os.path.normpath(os.path.join(STATIC, *path[len("/static/"):].split("/")))
                if f.startswith(STATIC) and os.path.isfile(f):
                    ct = {".js": "application/javascript", ".css": "text/css", ".json": "application/json"}.get(os.path.splitext(f)[1],
                                                                                                                "application/octet-stream")
                    with open(f, "rb") as fh:
                        return self._send(200, fh.read(), ct)
            return self._send(404, "{}", "application/json")

        def do_POST(self):
            n = int(self.headers.get("Content-Length") or 0)
            if n:
                self.rfile.read(n)
            if self.path == "/api/update/seen":
                UG["seen"] += 1
                return self._send(200, "{}", "application/json")
            return self._send(404, "{}", "application/json")
    import urllib.parse
    BJS = r"""
"use strict";
const [, , PUP, EXE, BASE, PROFILE] = process.argv, out = [];
const res = (good, what, detail) => out.push([!!good, what, detail === undefined ? "" : JSON.stringify(detail)]);
const finish = code => { console.log(JSON.stringify(out)); process.exit(code); };
setTimeout(() => { res(false, "the browser checks finished within 150 s"); finish(1); }, 150000).unref();
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const puppeteer = require(PUP);
  const browser = await puppeteer.launch({executablePath: EXE, headless: true, pipe: true, userDataDir: PROFILE,
    args: ["--no-first-run", "--disable-gpu", "--disable-extensions", "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1"]});
  const errors = [];
  const page = await browser.newPage();
  page.on("pageerror", e => errors.push(String((e && e.message) || e)));
  page.on("dialog", d => { errors.push("a browser dialog: " + d.type()); d.dismiss().catch(() => {}); });
  const set = async u => { await page.goto(`${BASE}/set?${encodeURIComponent(JSON.stringify(u))}`); };
  const load = async (lang) => { await page.goto(`${BASE}/?lang=${lang || "en"}`, {waitUntil: "load"}); await sleep(900); };
  const bar = () => page.evaluate(() => {
    const b = document.getElementById("ugBar"), w = document.getElementById("stBars"), fr = document.getElementById("fr");
    const fd = fr && fr.contentDocument;
    return { shown: !!b && !b.hidden && getComputedStyle(b).display !== "none", cls: b ? b.className : null, text: b ? b.innerText : "",
             x: !!(b && b.querySelector("#ugX")), first: !!(w && w.firstElementChild === b), sticky: w ? getComputedStyle(w).position : null,
             framed: !!(fd && fd.getElementById("ugBar")), dir: document.documentElement.dir,
             headerTop: (document.querySelector("body>header") || {}).style ? document.querySelector("body>header").style.top : "" };
  });
  const day = 1794700000, now = Date.now() / 1000;
  await set({state: "paused", last_ok: day, since: day, stop_at: now + 86400, reason: "conflict", files: ["studio/x.py"], clock: false});
  await load();
  let b = await bar();
  res(b.shown && b.cls === "amber" && /hasn't updated since/.test(b.text) && /tell Claude: update/.test(b.text) &&
      /Your own changes to studio\/x\.py block it\./.test(b.text) && /stops starting new work on/.test(b.text) && b.x,
      "paused: the yellow bar - since when, tell Claude: update, why, the day it would stop, a hide button", b.text);
  res(b.first && b.sticky === "sticky" && b.headerTop !== "", "the bars sit in one sticky wrapper, the update bar first; the sticky header moves under them", b);
  res(!b.framed, "a framed page never draws its own update bar", b.framed);
  await page.click("#ugX"); await sleep(200);
  res(!(await bar()).shown, "the yellow bar's x hides it");
  await load();
  res(!(await bar()).shown, "...for the rest of this session (a reload keeps it hidden)");
  await set({state: "stopped", since: day, reason: "edits", files: ["library/fonts/LICENSES.md"], clock: true});
  await load();
  b = await bar();
  res(b.shown && b.cls === "red" && /needs its latest update/.test(b.text) && /New videos, downloads and reaps wait/.test(b.text) &&
      /clock is off/.test(b.text) && !b.x, "stopped: the red bar - why, what still works, the clock note - and NO hide button", b.text);
  await set({state: "stopped", since: day, reason: "network", files: [], clock: false});
  await load("ar");
  b = await bar();
  res(b.shown && b.dir === "rtl" && /Claude/.test(b.text) && /GitHub/.test(b.text) && !/Your studio/.test(b.text),
      "in Arabic (right to left): the bar's own words", b.text);
  await set({state: "ok"});
  await load();
  res(!(await bar()).shown, "updated again (ok): no bar");
  res(!errors.length, "no page error, no browser dialog", errors);
  await browser.close();
  finish(0);
})().catch(e => { res(false, "the browser checks ran", String(e && e.stack || e)); finish(1); });
"""
    node = shutil.which("node")
    _ch = os.path.join(os.path.expanduser("~"), ".cache", "hyperframes", "chrome", "chrome-headless-shell")
    exe = (glob.glob(os.path.join(_ch, "*", "*", "chrome-headless-shell.exe")) + glob.glob(os.path.join(_ch, "*", "*", "chrome-headless-shell")) + [None])[0]
    pup = os.path.join(ROOT, "node_modules", "puppeteer-core")
    if not (exe and os.path.isdir(pup) and node):
        print("  skip  the studio's headless Chrome or node_modules/puppeteer-core is not on this PC (the HyperFrames setup installs both)")
    else:
        srv = ThreadingHTTPServer(("127.0.0.1", 0), Stub)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        hf = os.path.join(TMP, "ug_harness.js")
        open(hf, "w", encoding="utf-8").write(BJS)
        try:
            r = subprocess.run([node, hf, pup, exe, f"http://127.0.0.1:{srv.server_address[1]}", os.path.join(TMP, "chrome")],
                               capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=200)
            try:
                rows = json.loads(r.stdout.strip().splitlines()[-1])
            except (ValueError, IndexError):
                rows = [[False, "the browser checks ran", (r.stdout.strip()[-400:] + " | " + r.stderr.strip()[-600:])]]
        finally:
            srv.shutdown(); srv.server_close()
        for good, what, detail in rows:
            ok(good, what if good else f"{what} -> {detail}")
        ok(UG["seen"] >= 1 and not any("bar=1" in q for q in UG["asked"]),
           f"the page tells the studio it showed the bar with a POST (the day of warning counts from it), never a GET ({UG['seen']} POSTs)")

    print("(e) the schedule")
    from studio import autoupdate as AU
    ps = AU._win_task_ps(r"C:\Users\O'Neil\studio\.venv\Scripts\pythonw.exe", r"C:\Users\O'Neil\studio\studio\autoupdate.py", r"C:\Users\O'Neil\studio", 7, 41)
    ok(all(x in ps for x in ("-StartWhenAvailable", "-AllowStartIfOnBatteries", "-DontStopIfGoingOnBatteries", "-MultipleInstances IgnoreNew",
                             "-ExecutionTimeLimit (New-TimeSpan -Hours 6)", "-Force", "AddHours(7).AddMinutes(41)", "AddHours(19).AddMinutes(41)",
                             "run --by task"))
       and ps.count("-Daily") == 2 and "O''Neil" in ps and "O'Neil" not in ps.replace("O''Neil", ""),
       "Windows: catches up after sleep, on battery, 6 h (a run's worst case: 2 + 2 h of git, 1 h of pip), two daily times, re-registered "
       "with -Force; a ' in a path is doubled")
    OLD = json.dumps({"StartWhenAvailable": False, "DisallowStartIfOnBatteries": True, "StopIfGoingOnBatteries": True,
                      "ExecutionTimeLimit": "PT72H", "Triggers": 1, "Execute": "pythonw.exe", "Arguments": '"C:\\s\\studio\\autoupdate.py" run'})
    NEW = json.dumps({"StartWhenAvailable": True, "DisallowStartIfOnBatteries": False, "StopIfGoingOnBatteries": False,
                      "ExecutionTimeLimit": "PT6H", "Triggers": 2, "Execute": "pythonw.exe", "Arguments": '"C:\\s\\studio\\autoupdate.py" run --by task'})
    ok(AU._task_settings_ok(OLD) is False and AU._task_settings_ok(NEW) is True and AU._task_settings_ok(NEW.replace("PT6H", "PT3H")) is False,
       "the settings check: the old 12-hourly task is old (and a 3-hour limit), the new one fine")
    if os.name == "nt":
        me = os.path.abspath(AU.__file__)
        saved_au = {k: getattr(AU, k) for k in ("_ps", "ROOT", "LOG")}
        sr = os.path.join(TMP, "sched")
        os.makedirs(sr, exist_ok=True)
        AU.ROOT, AU.LOG = sr, os.path.join(sr, "autoupdate.log")
        seen_ps = []

        def fake_ps(answer):
            def run(cmd, timeout=60):
                seen_ps.append(cmd)
                out = answer if cmd.startswith("$t = Get-ScheduledTask") else ""
                return subprocess.CompletedProcess(cmd, 0, out, "")
            return run
        try:
            AU._ps = fake_ps(OLD.replace("C:\\\\s\\\\studio\\\\autoupdate.py", me.replace("\\", "\\\\")))
            r1 = AU._fix_schedule()
            n1 = len(seen_ps)
            r1b = AU._fix_schedule()
            AU._ps = fake_ps("null")
            seen_ps.clear()
            r2 = AU._fix_schedule(force=True)
            AU._ps = fake_ps(OLD)
            seen_ps.clear()
            r3 = AU._fix_schedule(force=True)
            old_me = OLD.replace("C:\\\\s\\\\studio\\\\autoupdate.py", me.replace("\\", "\\\\"))

            def fail_ps(cmd, timeout=60):
                seen_ps.append(cmd)
                if cmd.startswith("$t = Get-ScheduledTask"):
                    return subprocess.CompletedProcess(cmd, 0, old_me, "")
                return subprocess.CompletedProcess(cmd, 1, "", "Access is denied.")
            AU._ps = fail_ps
            seen_ps.clear()
            r4 = AU._fix_schedule(force=True)
            chk = (AU._status().get("sched") or {}).get("checked")
            n4 = len(seen_ps)
            r5 = AU._fix_schedule()
            n5 = len(seen_ps)
        finally:
            for k, v in saved_au.items():
                setattr(AU, k, v)
        ok(r1 == "fixed" and n1 == 2, f"an existing old task is re-registered once ({r1}, {n1} PowerShell calls)")
        ok(r1b is None and r2 is None and r3 is None,
           f"...the same day: nothing; no task at all: never installed; another copy's task: left alone ({r1b}, {r2}, {r3})")
        import datetime as _dt
        ok(r4 == "failed" and chk == _dt.date.today().isoformat() and r5 is None and n5 == n4,
           f"L3.11 a re-registration that fails (a task made from an elevated console): tried again tomorrow - never at every run "
           f"({r4}, {chk}, {n4} -> {n5} PowerShell calls)")
    import plistlib
    pd = AU._plist_dict(py="/Users/a&b/py", me="/Users/a&b/studio/autoupdate.py", hh=3, mm=7)
    raw = plistlib.dumps(pd)
    back = plistlib.loads(raw)
    ok(back["StartCalendarInterval"] == [{"Hour": 3, "Minute": 7}, {"Hour": 15, "Minute": 7}] and back["RunAtLoad"] is True
       and "/opt/homebrew/bin" in back["EnvironmentVariables"]["PATH"] and b"a&amp;b" in raw and back["ProgramArguments"][-2:] == ["--by", "task"],
       "Mac: two calendar times (launchd runs a missed one on wake), at load, a PATH; & escaped by plistlib")
    lc = []
    real_sub = AU.subprocess.run
    AU.subprocess.run = lambda *a, **k: (lc.append(a), subprocess.CompletedProcess(a, 0, "", ""))[1]
    old_x = os.environ.get("XPC_SERVICE_NAME")
    try:
        os.environ["XPC_SERVICE_NAME"] = AU.LABEL
        inside = AU._launchctl_reload()
        n_in = len(lc)
        os.environ["XPC_SERVICE_NAME"] = "com.apple.Terminal"
        outside = AU._launchctl_reload()
    finally:
        AU.subprocess.run = real_sub
        os.environ.pop("XPC_SERVICE_NAME", None) if old_x is None else os.environ.__setitem__("XPC_SERVICE_NAME", old_x)
    ok(inside is False and n_in == 0 and outside is True and len(lc) == 2, "Mac: never launchctl from inside the agent (it would end its own run)")

    print("(f) the licence line + the check-in")
    s = repo()
    L._rec_write(s.mem, gate={"state": "warned", "at": time.time(), "reason": "conflict", "stop_at": REAL0 + D})
    os.makedirs(os.path.join(s.mem, ".autoupdate"), exist_ok=True)
    json.dump({"files": ["library/fonts/LICENSES.md", "bad name;rm -rf", "a/b.py", "c.js", "d.md"]}, open(os.path.join(s.mem, ".autoupdate", "status.json"), "w"))
    real_root = L.ROOT
    L.ROOT = s.mem
    sent, answer = {}, {"id": 1794000000000, "verdict": "ok", "every": 14400, "gate": "warn", "now": time.time() * 1000 - 5000,
                        "floor": {"sha": "cd" * 20, "due": REAL0 * 1000}, "soon": [["ef" * 20, REAL0 * 1000 + 9e6], ["bad", 1]],
                        "wa": 3600, "ng": "x", "breaker": 17}

    class _Resp(io.BytesIO):
        def __enter__(self): return self
        def __exit__(self, *a): return False
    kf = os.path.join(TMP, "ci.key")
    open(kf, "w").write("abc.def")
    L.KEY_FILE = kf
    json.dump({"url": L.SERVICE_URL, "app": "k"}, open(L.DEVICES, "w"))
    if os.path.exists(L.DEVICE_STATE):
        os.remove(L.DEVICE_STATE)
    urllib.request.urlopen = lambda req, timeout=0, context=None: (sent.update(json.loads(req.data)), _Resp(json.dumps(answer).encode()))[1]
    try:
        L.checkin(P)
        st = L._state()
    finally:
        urllib.request.urlopen = lambda *a, **k: (_ for _ in ()).throw(OSError("no network in this selftest"))
        L.ROOT, L.KEY_FILE = real_root, SAVE["KEY_FILE"]
    import hmac, hashlib
    sig = hmac.new(hashlib.sha256(b"yta-checkin|abc.def").digest(), f"{MH}|{DEV}|lic1".encode(), "sha256").hexdigest()[:40]
    ok(sent.get("g") == 1 and re.fullmatch(r"[0-9a-f]{12}", sent.get("commit") or "") and sent.get("upd") == "warned" and sent.get("ur") == "conflict"
       and sent.get("uf") == ["library/fonts/LICENSES.md", "a/b.py", "c.js"] and sent.get("ut") == int(REAL0 + D) and sent.get("sig") == sig
       and sent.get("v") == 2, f"the check-in carries g, the commit, the last decision, its reason, 3 safe file names, the stop time; same "
                               f"signature, v 2 ({ {k: sent.get(k) for k in ('g', 'commit', 'upd', 'ur', 'uf', 'ut')} })")
    ok(sent.get("ub") == s.v1[:12] and st.get("wa_base") == s.v1[:12],
       f"...and ub, the official commit HEAD is built on - the service's day of warning belongs to it ({sent.get('ub')}, {st.get('wa_base')})")
    ok(st.get("gate") == "warn" and st.get("gate_seen") and abs(st.get("skew", 99) - 5) < 3 and st.get("floor", {}).get("sha") == "cd" * 20
       and st.get("soon") == [["ef" * 20, REAL0 * 1000 + 9e6]] and st.get("wa") == 3600 and "ng" not in st and st.get("breaker") == 17,
       "the answer's switch, clock, floor, newer updates (a bad one dropped), warning and breaker are kept; a bad value ignored")
    ok(L._mark(MH).get("gate") == "warn" and L._mark(MH).get("gate_seen"), "...the switch also outside the repo (this PC's marks)")
    os.remove(L.DEVICE_STATE)
    L._mark(MH, gate=None, gate_at=None, gate_seen=None)
    json.dump({"url": "http://127.0.0.1:9", "app": "k"}, open(L.DEVICES, "w"))
    L.ROOT, L.KEY_FILE = s.mem, kf
    urllib.request.urlopen = lambda req, timeout=0, context=None: _Resp(json.dumps(dict(answer, gate="off")).encode())
    try:
        L.checkin(P)
        st2 = L._state()
    finally:
        urllib.request.urlopen = lambda *a, **k: (_ for _ in ()).throw(OSError("no network in this selftest"))
        L.ROOT, L.KEY_FILE = real_root, SAVE["KEY_FILE"]
        os.remove(L.DEVICES)
    ok("gate" not in st2 and "floor" not in st2 and "wa" not in st2 and not L._mark(MH).get("gate"),
       "a devices.json url other than Papa Tahibou TALL's service: its switch, floor and warning are never taken (a stand-in could say off)")
    lb_real = L._gate_tele(P, root=L.ROOT).get("lb")
    blob = subprocess.run(["git", "-c", "core.autocrlf=true", "-C", L.ROOT, "hash-object", "--path", "yta_license.py", "yta_license.py"],
                          capture_output=True, text=True).stdout.strip()
    ok(lb_real and blob.startswith(lb_real), f"lb = git's own id of the yta_license.py on disk ({lb_real} / {blob[:12]})")
    ok(L._gate_tele(P, root=os.path.join(TMP, "zipcopy3")).get("commit") == "nogit", "a copy without git reports commit 'nogit'")
    json.dump({"member": MH, "device": DEV, "verdict": "stop", "why": L.LEGACY_WHY + ": it needs its latest update", "t_try": REAL0,
               "last_try": time.strftime("%Y-%m-%d")}, open(L.DEVICE_STATE, "w"))
    asked = []
    real_ci = L.checkin
    L.checkin = lambda *a, **k: (asked.append(1), L._LAST.update(answered=True, cid=1, verdict="ok", why=""), 1)[2]
    try:
        L._CLAIMED.clear()
        L.device_gate(P)
        legacy = "runs"
    except L.LicenseError as e:
        legacy = str(e)
    finally:
        L.checkin = real_ci
    ok(legacy == "runs" and asked, f"a cached 'too old' stop (sent to clients without the rule): this client asks again at once and runs ({legacy})")
    print("(g) the three reviews (2026-11-15): one check per finding")

    def okrun(root, by, wait):                                 # an update that works (nothing new: up to date)
        L._rec_write(root, last_try=SIM["now"], last_try_by=by, last_try_ok=True, fetch_ok=True, last_fetch_ok=SIM["now"], kind=None,
                     kind_since={}, streak_since=None)
        return "done"

    # L1.2: the skew counted once - a clock 2 days behind, Papa Tahibou TALL pushed 1 h ago, the member's edit conflicts
    TRUE = REAL0 + 2 * D
    s = repo(fetch=True, v2_date=TRUE - H)
    state(skew=-2 * D, wnow=TRUE * 1000, wnow_at=REAL0, floor=None, floor_at=REAL0, soon=[[s.v2, (TRUE - H + 48 * H) * 1000]])
    upd = failing(kind="conflict", fetch_ok=True, reason="conflict", files=["studio/x.py"])
    g1, g2, g3 = gate(s, h=0, upd=upd), gate(s, h=0.05, upd=upd), gate(s, h=24.5, upd=upd)
    warned(s, -24.5)                                           # (the member saw that pause's line then)
    g4, g5 = gate(s, h=47.6, upd=upd), gate(s, h=48.7, upd=upd)
    ok(g1["state"] != "stopped" and g2["state"] != "stopped" and g3["state"] == "paused" and g4["state"] == "paused"
       and g4.get("why_not") == "not warned" and abs((g4.get("stop_at") or 0) - (REAL0 + 48.5 * H)) < 120 and g5["state"] == "stopped",
       f"L1.2 a clock 2 days behind, Papa Tahibou TALL pushed 1 h ago: nothing at once (the bug stopped it 3 min after its warning), the pause a day "
       f"before it is due, its full day of warning, then the stop ({g1['state']}, {g2['state']}, {g3['state']}, {brief(g4)}, {g5['state']})")
    TRUE = REAL0 + 10 * H
    s = repo(fetch=True, v2_date=TRUE - 40 * H)
    state(skew=-10 * H, wnow=TRUE * 1000, wnow_at=REAL0, floor=None, floor_at=REAL0, soon=[[s.v2, (TRUE + 8 * H) * 1000]])
    g1 = gate(s, h=0, upd=upd)
    L.update_warned("check", root=s.mem, payload=P)
    g2, g3 = gate(s, h=8.5, upd=upd), gate(s, h=24.6, upd=upd)
    ok(g1["state"] == "paused" and g2["state"] == "paused" and g2.get("why_not") == "not warned" and g2.get("stop_at")
       and g2["stop_at"] >= REAL0 + 23.9 * H and g3["state"] == "stopped",
       f"L1.2 a clock 10 h behind (a wrong time zone): the full day of warning, the stop date in this PC's own clock ({brief(g2)})")
    # L3.4: a tip commit dated 3 days ahead never skips the day of warning
    s = repo(fetch=True, v2_date=REAL0 + 3 * D)
    state(**wfloor(s.v2, -2))
    L._rec_write(s.mem, warned_at=REAL0 - H, warned_by="check")
    gq = gate(s, upd=failing(kind="conflict", fetch_ok=True, reason="conflict"))
    ok(gq["state"] == "paused" and gq.get("why_not") == "not warned" and gq["now_eff"] < REAL0 + H,
       f"L3.4 a commit dated 3 days ahead: the clock does not jump, warned 1 h ago = not yet ({brief(gq)})")

    # L1.3: a warning from an earlier pause never counts for the next one
    s = repo(fetch=True)
    rid = L._root_id(s.mem)
    L._upd_put(MH, rid, warned_at=REAL0 - 10 * D, warned_base="ab" * 20)
    state(**wfloor(s.v2, -2))
    gq = gate(s, upd=failing(kind="conflict", fetch_ok=True, reason="conflict"))
    ok(gq["state"] == "paused" and gq.get("why_not") == "not warned", f"L1.3 a warning stamped on an older update (its base) is not this pause's {brief(gq)}")
    s = repo(fetch=True)
    rid = L._root_id(s.mem)
    L._upd_put(MH, rid, warned_at=REAL0 - 10 * D)
    L._rec_write(s.mem, last_ok=REAL0 - 5 * D, last_try_ok=True, fetch_ok=True)
    state(**wfloor(s.v2, -2))
    gq = gate(s, upd=failing(kind="conflict", fetch_ok=True, reason="conflict"))
    ok(gq["state"] == "paused" and gq.get("why_not") == "not warned",
       f"L1.3 ...a warning without a commit noted, older than the last update the updater wrote down: gone too {brief(gq)}")
    s = repo(fetch=False)
    rid = L._root_id(s.mem)
    state(armed=True)
    L._rec_write(s.mem, warned_at=REAL0 - 5 * H, warned_by="check")
    L._upd_put(MH, rid, warned_at=REAL0 - 5 * H)
    gq = gate(s, upd=okrun)
    ok(gq["state"] == "ok" and not L._rec_read(s.mem).get("warned_at") and not L._upd_get(MH, rid).get("warned_at"),
       f"L1.3 an ok decision ends the pause: its warning stamps go (git record + this PC's marks) {brief(gq)}")
    s = repo(fetch=False)
    state(armed=True, wa=5 * H, wa_at=REAL0, wa_base=s.v1[:12])
    L._rec_write(s.mem, warned_at=REAL0 - 5 * H, last_fetch_ok=REAL0, fetch_ok=True, gate={"state": "warned", "at": REAL0})
    gq = gate(s, network=False)
    ok(gq["state"] == "ok" and "wa" not in L._state() and L._rec_read(s.mem).get("gate", {}).get("state") == "ok",
       f"L1.3 ...a decision without the network too: the service's start this PC kept goes, and the next check-in reports ok (the "
       f"service ends it as well) {brief(gq)}")
    s = repo()
    state(**wfloor(s.v2, -2), wa=30 * H, wa_at=REAL0, wa_base="cd" * 6)
    gq = gate(s)
    ok(gq["state"] == "paused" and gq.get("why_not") == "not warned", f"L1.3 the service's warning for another base: not this copy's {brief(gq)}")
    s = repo()
    state(**wfloor(s.v2, -2), wa=30 * H, wa_at=REAL0, wa_base=s.v1[:12])
    gq = gate(s)
    ok(gq["state"] == "stopped", f"L1.3 ...for this base: it counts (a deleted local stamp never resets it) {brief(gq)}")

    # L1.4: a fetch that worked hours ago is no proof of the internet now
    s = repo(fetch=True)
    state(**wfloor(s.v2, -6), last_answer=REAL0 - 3 * H)
    warned(s, 30)
    failing(kind="conflict", fetch_ok=True, reason="conflict", files=["studio/x.py"])(s.mem, "task", 0)
    L._rec_write(s.mem, last_try=REAL0 - 3 * H, last_fetch_ok=REAL0 - 3 * H)
    with no_ls():
        gq = gate(s, attempt=False, probe=DOWN)
    ok(gq["state"] == "paused" and gq.get("why_not") == "offline",
       f"L1.4 the fetch worked 3 h ago, the PC is fully offline now, check --no-update: never stopped {brief(gq)}")
    s = repo(fetch=False)
    state(armed=True, last_answer=REAL0 - 3 * D)
    L._rec_write(s.mem, canary={"at": REAL0 - 2 * D, "ok": True})
    warned(s, 30)
    failing(kind="notfound", fetch_ok=False, gh=True)(s.mem, "task", 0)
    L._rec_write(s.mem, last_try=REAL0 - H)
    with no_ls():
        gq = gate(s, h=49, attempt=False, probe=DOWN)
    ok(gq["state"] == "paused" and gq.get("why_not") == "offline", f"L1.4 ...an access error the day before, offline now: never stopped {brief(gq)}")

    # L1.7: a floor GitHub's main does not hold - never downloaded here - after a fetch that worked
    s = repo(fetch=True, v2_date=REAL0 - H)
    state(**wfloor("ab" * 20, -2), soon=[[s.v2, (REAL0 - H + 48 * H) * 1000]])
    warned(s, 30)
    gq = gate(s, upd=failing(kind="conflict", fetch_ok=True, reason="conflict"))
    ok(gq["state"] != "stopped" and gq.get("tele") == "badfloor", f"L1.7 a floor that is on no fetched main (a rewritten tip): ignored {brief(gq)}")

    # L1.10: a bug in the rule never leaves an old stop behind; the console's decision never updates
    s = repo()
    state(**wfloor(s.v2, -2))
    warned(s, 30)
    ok(gate(s)["state"] == "stopped", "L1.10 (a stop decided)")
    real_f = L._facts
    L._facts = lambda *a, **k: 1 / 0
    try:
        L._gate_safe(P, root=s.mem, run_updater=failing(), probe=UP, quick_checkin=NOQ)
    finally:
        L._facts = real_f
    L._STOP_CACHE.clear()
    ok(L._rec_read(s.mem).get("decided", {}).get("state") == "unknown" and L.update_stop(P, root=s.mem) is None,
       "L1.10 a bug in the rule: the decision on disk becomes unknown - no console desk keeps obeying the old stop")
    seen_cmd = []
    real_popen = L.subprocess.Popen
    L.subprocess.Popen = lambda args, **k: seen_cmd.append(args)
    try:
        SAVE["_spawn_decision"](s.mem)
    finally:
        L.subprocess.Popen = real_popen
    ok(seen_cmd and "gate" in seen_cmd[0] and "--network" in seen_cmd[0] and "--attempt" not in seen_cmd[0],
       f"L1.10 the console's own network decision never runs an update under a running desk ({seen_cmd[0][2:] if seen_cmd else None})")

    # L2.2: git merge -s ours (the floor "in", the old licence code kept) stops like a missing update
    base = os.path.join(TMP, "ours")
    up_, dev_, mem_ = (os.path.join(base, x) for x in ("up.git", "dev", "member"))
    g(TMP, "init", "-q", "--bare", "-b", "main", up_)
    g(TMP, "init", "-q", "-b", "main", dev_)
    put(dev_, ".gitignore", "/.autoupdate/\n")
    put(dev_, "yta_license.py", "CHECK = 1\n")
    old = {"GIT_COMMITTER_DATE": f"@{int(REAL0 - 30 * D)} +0000", "GIT_AUTHOR_DATE": f"@{int(REAL0 - 30 * D)} +0000"}
    g(dev_, "add", "-A"); g(dev_, "commit", "-q", "-m", "v1", env=old); g(dev_, "remote", "add", "origin", up_); g(dev_, "push", "-q", "origin", "main")
    g(TMP, "clone", "-q", up_, mem_)
    put(dev_, "yta_license.py", "CHECK = 2  # the new check-in\n")
    g(dev_, "commit", "-q", "-am", "v2"); g(dev_, "push", "-q", "origin", "main")
    v2o = g(dev_, "rev-parse", "HEAD").strip()
    g(mem_, "fetch", "-q", "origin")
    g(mem_, "merge", "-q", "-s", "ours", "--no-edit", "origin/main")
    so = S()
    so.mem, so.up = mem_, up_
    L.OFFICIAL_URL = official(up_)
    for f in (L.MACHINE_CACHE, L.DEVICE_STATE):
        if os.path.exists(f):
            os.remove(f)
    state(**wfloor(v2o, -2))
    warned(so, 30)
    gq = gate(so, upd=okrun)
    ok(gq["state"] == "stopped" and gq.get("reason") == "protected" and g(mem_, "merge-base", "--is-ancestor", v2o, "HEAD") == "",
       f"L2.2 git merge -s ours: HEAD 'holds' the floor, its licence file is the old one - stopped like a missing update {brief(gq)}")
    g(mem_, "reset", "-q", "--hard", "origin/main")
    put(mem_, "notes.txt", "mine\n"); g(mem_, "add", "notes.txt"); g(mem_, "commit", "-q", "-m", "my notes")
    gq = gate(so, upd=okrun)
    ok(gq["state"] != "stopped" and gq.get("reason") != "protected", f"L2.2 ...a commit of one's own that leaves the licence files alone: fine {brief(gq)}")

    # L2.3: every kind has a bound, measured from the start of the whole failure streak
    for k, days, want in (("server", 2, "paused"), ("server", 4, "stopped"), ("slow", 6, "paused"), ("slow", 8, "stopped")):
        gq = rule2(k, gh=k == "server", ks_days=days)
        ok(gq["state"] == want, f"L2.3 {k} for {days} days: {gq['state']} (a bounded grace: {L.GRACE_H[k]} h)")
    s = repo(fetch=False)
    state(armed=True, last_answer=REAL0 - 3 * D)
    warned(s, 0)
    L._rec_write(s.mem, kind_since={"tls": REAL0 + 49 * H - H}, streak_since=REAL0 + 49 * H - 8 * D)
    with no_ls():
        gq = gate(s, h=49, upd=failing(kind="tls", fetch_ok=False, gh=False))
    ok(gq["state"] == "stopped", f"L2.3 tls since 1 h, but the update has failed for 8 days (other kinds before): the grace is the streak's {brief(gq)}")
    ge = L._genv()
    ok(ge.get("GIT_HTTP_LOW_SPEED_LIMIT") == "1000" and ge.get("GIT_HTTP_LOW_SPEED_TIME") == "300" and ge.get("GIT_LITERAL_PATHSPECS") == "1",
       "L2.3 / L2.17 git runs with the low-speed limits as variables (they beat any http.<url>.lowSpeed* config key) and literal paths")

    # L2.4: an update lock held for ever is no update
    s = repo()
    state(**wfloor(s.v2, -2))
    warned(s, 30)
    gq = gate(s, upd=lambda r, b, w: "busy")
    ok(gq["state"] == "running", f"L2.4 another update holds the lock: UPDATE RUNNING ({gq['state']})")
    L._rec_write(s.mem, busy_since=REAL0 - 7 * H)
    gq = gate(s, h=0.3, upd=lambda r, b, w: "busy")
    ok(gq["state"] == "stopped" and L._rec_read(s.mem).get("kind") == "other",
       f"L2.4 ...for 7 hours (longer than any real update): a failed attempt - the stop applies {brief(gq)}")

    # L2.6: a new licence is new by its signed issue date only
    gq = rule2("notfound", gh=True, canary=True, lic_new=False)
    s2 = rule2("notfound", gh=True, canary=True, lic_new=True)
    ok(gq["state"] == "stopped" and s2["state"] == "paused",
       f"L2.6 machine.json deleted (repo() starts without it): an old licence is not new; one issued 10 h ago is ({gq['state']}, {s2['state']})")

    # L2.7: holds in a row count after 2 hours
    ok(L._counts("held", {"held": REAL0 - H}, REAL0, "worker", False, streak=REAL0 - 9 * D) is False
       and L._counts("held", {"held": REAL0 - 3 * H}, REAL0, "worker", False) is True,
       "L2.7 Claude's hold: an hour of holds never counts (whatever the streak), 3 h of holds in a row do")

    # L2.8: a commit of one's own on top never lifts a stop
    s = repo()
    state(**wfloor(s.v2, -2))
    warned(s, 30)
    gq = gate(s)
    g(s.mem, "commit", "-q", "--allow-empty", "-m", "x")
    gl = gate(s, network=False)
    L._STOP_CACHE.clear()
    msg = L.update_stop(P, root=s.mem)
    from app import server as SV2, jobs as J2
    real_root = J2.ROOT
    J2.ROOT = s.mem
    try:
        SV2._UPD.pop("lift", None)
        lifted = SV2._lifted(g(s.mem, "rev-parse", "HEAD").strip(), dict(gq, track_ref="refs/remotes/origin/main"))
        s3 = repo()
        state(**wfloor(s3.v2, -2))
        warned(s3, 30)
        gq3 = gate(s3)
        g(s3.mem, "merge", "-q", "--ff-only", "origin/main")
        J2.ROOT = s3.mem
        lifted3 = SV2._lifted(g(s3.mem, "rev-parse", "HEAD").strip(), dict(gq3, track_ref="refs/remotes/origin/main"))
    finally:
        J2.ROOT = real_root
    ok(gq["state"] == "stopped" and gl["state"] == "stopped" and msg and lifted is False and lifted3 is True,
       f"L2.8 git commit --allow-empty after a stop: the local decision, the console and the studio stay stopped; a real update lifts it "
       f"({gl['state']}, {bool(msg)}, {lifted}, {lifted3})")

    # L2.9: a hand-made switch
    json.dump({"member": MH, "device": DEV, "gate": "off", "gate_at": 4e9, "gate_seen": REAL0 - 30 * D, "breaker": 1, "every": 1e12},
              open(L.DEVICE_STATE, "w"))
    ok(L._load(MH, DEV)[0] == {}, "L2.9 a state with its switch dated 2096: counts as none")
    F9 = {"st": {}, "mk": {"gate": "off", "gate_at": 4e9}, "tl": REAL0, "now_eff": REAL0}
    F9b = {"st": {"breaker": 3, "gate": "on", "gate_at": REAL0 - 80 * H}, "mk": {}, "tl": REAL0, "now_eff": REAL0}
    ok(L._switch(F9, True) == "on" and L._switch(F9b, True) == "on", "L2.9 ...an 'off' dated in the future, a breaker older than 72 h: on")
    json.dump({"member": MH, "device": DEV, "every": 1e12, "t_try": REAL0 - 8 * D, "last_try": "2026-01-01"}, open(L.DEVICE_STATE, "w"))
    CHECKINS_LATER.clear()
    L._CLAIMED.clear()
    try:
        L.device_gate(P)
    except L.LicenseError:
        pass
    ok(CHECKINS_LATER, "L2.9 ...and every = 1e12 is bounded to 7 days: the check-in still goes out")

    # L2.13: only a download the updater wrote down counts for rule 2
    s = repo(fetch=False)
    state(armed=True, last_answer=REAL0 - 3 * D)
    warned(s, 30)
    tip = g(s.mem, "rev-parse", "refs/remotes/origin/main").strip()
    fh = os.path.join(s.mem, ".git", "FETCH_HEAD")
    open(fh, "w").write(f"{tip}\t\tbranch 'main' of {s.up}\n")
    os.utime(fh, (REAL0, REAL0))
    with no_ls():
        gq = gate(s, upd=failing(kind="network", fetch_ok=False, gh=False))
    ok(gq["state"] == "stopped" and gq["rule"] == "fetch",
       f"L2.13 a FETCH_HEAD written by hand (the right line, touched now): no download - and with none written down, from the newest "
       f"official commit's age {brief(gq)}")

    # L2.14: a URL git would read as an option is never the members' GitHub; the gate's ls-remote names the remote
    ok(not SAVE["OFFICIAL_URL"].match("--upload-pack=calc.exe;x@github.com:example-owner/example-project")
       and not SAVE["OFFICIAL_URL"].match("-oProxyCommand=x@github.com:example-owner/example-project")
       and SAVE["OFFICIAL_URL"].match("https://x-access-token:ghp_1@github.com/example-owner/example-project.git")
       and SAVE["OFFICIAL_URL"].match("git@github.com:example-owner/example-project.git"),
       "L2.14 an option-shaped user part (--upload-pack=..., -oProxyCommand=...) never matches; a token or git@ still does")
    s = repo()
    state(**wfloor(s.v2, -2))
    calls = []
    real_g2 = L._g
    L._g = lambda root, *a, **k: (calls.append(a), real_g2(root, *a, **k))[1]
    try:
        gate(s, upd=failing(kind="network", fetch_ok=False, gh=False))
    finally:
        L._g = real_g2
    lsr = [a for a in calls if a and a[0] == "ls-remote"]
    ok(lsr and lsr[0][1] == "origin", f"L2.14 the gate asks GitHub through the remote's name, never a URL on the command line ({lsr[:1]})")

    # L3.3: Claude's hand update clears the bar at once
    s = repo(fetch=True)
    state(armed=True)
    os.makedirs(os.path.join(s.mem, ".autoupdate"), exist_ok=True)
    json.dump({"last_result": "refused", "skipped_runs": 2, "reason": "conflict", "files": ["a.py"], "head": s.v1, "track": s.v2,
               "blocked_since": REAL0 - D, "v": 2}, open(os.path.join(s.mem, ".autoupdate", "status.json"), "w"))
    L._rec_write(s.mem, last_fetch_ok=REAL0, fetch_ok=True, last_try_ok=False, last_try=REAL0)
    g_before = gate(s, network=False)
    g(s.mem, "commit", "-q", "--allow-empty", "-m", "mine")
    g_empty = gate(s, network=False)
    g(s.mem, "reset", "-q", "--hard", s.v1)
    g(s.mem, "merge", "-q", "--ff-only", "origin/main")
    g_after = gate(s, network=False)
    ok(g_before["state"] == "paused" and g_empty["state"] == "paused" and g_after["state"] == "ok",
       f"L3.3 the updater's pause: kept for a commit of one's own on top, gone at once after a hand update ({g_before['state']}, "
       f"{g_empty['state']}, {g_after['state']})")

    # L3.8: a stash or a checkout is no update
    s = repo(fetch=False)
    hl = os.path.join(s.mem, ".git", "logs", "HEAD")
    z = "0" * 40
    open(hl, "w").write(f"{z} {s.v1} a <a@b> {int(REAL0 - 10 * D)} +0000\tclone: from x\n"
                        f"{s.v1} {s.v1} a <a@b> {int(REAL0 - H)} +0000\treset: moving to HEAD\n"
                        f"{s.v1} {s.v1} a <a@b> {int(REAL0 - H)} +0000\tcheckout: moving from main to main\n")
    F8 = L._facts(P, s.mem, REAL0, MH, DEV, L._root_id(s.mem), False)
    ok(abs((F8["last_ok"] or 0) - (REAL0 - 10 * D)) < 5, f"L3.8 'not updated since' counts pulls / merges / the clone - never a stash or a checkout")

    # L3.12: a copy without git asks the switch again right before a stop
    s = repo()
    state(armed=True, last_answer=REAL0 - 2 * D)
    L.update_gate(P, root=s.mem, run_updater=failing(), probe=UP, quick_checkin=NOQ)
    shutil.move(os.path.join(s.mem, ".git"), os.path.join(s.mem, "_git_moved"))
    L._upd_put(MH, L._root_id(s.mem), nogit_since=REAL0 - 49 * H, warned_at=REAL0 - 30 * H)
    state(armed=True, last_answer=REAL0 - 2 * D, gate_at=REAL0 - 3 * H)
    gq = gate(s, qc=qc_off)
    ok(gq["state"] == "off", f"L3.12 a copy whose .git went: right before its stop the switch is asked again - off: no stop {brief(gq)}")

    # L3.13: Claude's check never starts an update in the background; check --no-update never waits on GitHub
    s = repo(fetch=False)
    state(armed=True)
    L._rec_write(s.mem, last_fetch_ok=REAL0 - 30 * H, fetch_ok=True, last_try=REAL0 - 30 * H, last_try_ok=True)
    runs = []
    rec_run = lambda r, b, w: (runs.append((b, w)), "done")[1]
    gate(s, upd=rec_run, by="check")
    n_check = len(runs)
    gate(s, upd=rec_run, by="studio")
    ok(n_check == 0 and runs and runs[-1] == ("studio", 0),
       f"L3.13 a copy not updated for 30 h: Claude's check starts nothing in the background (files would change under its work), the "
       f"idle studio does ({runs})")
    s = repo()
    state(**wfloor(s.v2, -2))
    calls = []
    L._g = lambda root, *a, **k: (calls.append(a), real_g2(root, *a, **k))[1]
    try:
        L._rec_write(s.mem, fetch_ok=False, last_try=REAL0, last_try_ok=False, kind="network")
        gate(s, attempt=False)
    finally:
        L._g = real_g2
    ok(not [a for a in calls if a and a[0] == "ls-remote"], "L3.13 check --no-update (start_app): no ls-remote - it never waits a minute on GitHub")
except Exception as e:                                              # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the selftest itself: {type(e).__name__}: {e}")
finally:
    for k, v in SAVE.items():
        setattr(L, k, v)
    urllib.request.urlopen = _real_open
    for k, v in GOLD.items():
        os.environ.pop(k) if v is None else os.environ.__setitem__(k, v)
    try:
        from app import jobs as _J
        _J.UPDATE["g"] = None
    except Exception:                                               # noqa: BLE001
        pass
    _rm(TMP)

print(f"\n{N['ok']} ok, {N['bad']} failed")
sys.exit(1 if N["bad"] else 0)
