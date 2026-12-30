"""Checks for 2 devices per licence (yta_license.device_gate + the owner's tools/device_sync.py when it is on this PC) - no
network, no GitHub, no real licence:  python tools/device_selftest.py"""
import datetime as dt, io, json, os, sys, tempfile, time, types
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import yta_license as L

ok = bad = 0


def check(name, cond):
    global ok, bad
    ok, bad = (ok + 1, bad) if cond else (ok, bad + 1)
    print(("  ok   " if cond else "  FAIL ") + name)


def raises(fn):
    try:
        fn()
    except L.LicenseError as e:
        return str(e)
    return None


tmp = tempfile.mkdtemp(prefix="dev_test_")
L.DEVICES, L.DEVICE_STATE = os.path.join(tmp, "devices.json"), os.path.join(tmp, "state.json")
L.MACHINE_CACHE = os.path.join(tmp, "machine.json")         # (never this PC's own ~/.yta_license)
calls = []
L._checkin_later = lambda: calls.append(1)                  # never a real background check-in here (counted)
L._login = lambda: ""                                       # (never this PC's own gh login)
import urllib.request
urllib.request.urlopen = lambda *a, **k: (_ for _ in ()).throw(OSError("no network in this selftest"))
p = {"member": "jane@mail.com", "id": "lic1"}
mh, dev = L.member_hash(p), L.device_code()
put = lambda d: json.dump(d, open(L.DEVICES, "w"))
state = lambda d: (L._CLAIMED.clear(), json.dump(d, open(L.DEVICE_STATE, "w")))[1]


def mark(**kw):
    """this PC's marks for jane's licence (~/.yta_license/machine.json here: a temp file); no arguments = none"""
    c = L._home()
    c["marks"] = {mh: kw} if kw else {}
    json.dump(c, open(L.MACHINE_CACHE, "w"))
rd = lambda: json.load(open(L.DEVICE_STATE))
day = lambda n: (dt.date.today() - dt.timedelta(days=n)).isoformat()
ago = lambda h: time.time() - h * 3600
MS = 1_794_000_000_000                                      # a check-in id of the service (first-seen time in ms)

print("device code")
check("16 hex characters, the same every time", len(dev) == 16 and all(c in "0123456789abcdef" for c in dev) and dev == L.device_code())
check("the member's id is a hash, never the email", mh.startswith("member:") and "jane" not in mh)
real_live = L._machine_id_live
L._machine_id_live = lambda: None                          # the OS id cannot be read (macOS ioreg missing in a background job)
check("a failed read uses the id this PC read before - the same code, never a random one", L.device_code() == dev == L.device_code())
os.remove(L.MACHINE_CACHE)
d1, d2 = L.device_code(), L.device_code()
check("no read and nothing kept: one id made once and kept (every process the same)", d1 == d2 and json.load(open(L.MACHINE_CACHE)).get("made"))
L._machine_id_live = lambda: "real-os-id-1234"
check("the OS id readable again: it wins over a kept / copied one", L._machine_id() == "real-os-id-1234")
L._machine_id_live = real_live
L._machine_id()                                            # (back to this PC's own id for the rest)
dev = L.device_code()

print("off until switched on")
check("no devices.json: no device check", raises(lambda: L.device_gate(p)) is None)
put({"url": "https://x.invalid", "app": "a", "enforce": False, "processed": MS + 99, "members": {}})
state({"posted": MS, "member": mh, "device": dev, "t_try": ago(1)})
check("no switch on: the shipped list stops nobody (even a PC it would refuse)", raises(lambda: L.device_gate(p)) is None)
state({"posted": MS, "member": mh, "device": dev, "t_try": ago(1), "verdict": "stop", "why": "this licence was revoked"})
check("...but a stop the service sent is obeyed whatever devices.json says", raises(lambda: L.device_gate(p)) is not None)
os.remove(L.DEVICES)
check("...also with devices.json deleted", raises(lambda: L.device_gate(p)) is not None)
put({"url": "https://x.invalid", "app": "a", "enforce": False, "processed": 99, "members": {}})
os.remove(L.DEVICE_STATE); calls.clear(); L._CLAIMED.clear()
L.device_gate(p)
check("enforce false: the PC still checks in (the sync learns the real PCs before the switch)", len(calls) == 1)
L._CLAIMED.clear()                                          # (a 2nd process: only the claim saved in the state can stop it)
L.device_gate(p)
check("2 processes starting together: one check-in (the slot is claimed first)", len(calls) == 1)
calls.clear(); L.device_gate(p, background=False)
check("a checked parent's child process never checks in again", not calls)

print("the check-in rhythm")
put({"url": "https://x.invalid", "app": "a", "verdicts": True, "processed": 0, "members": {}})
state({"member": mh, "device": dev, "last_try": ago(5), "last_ok": ago(5)}); calls.clear()
L.device_gate(p)
check("no rhythm from the service yet (an old service): once a day - 5 h after the last one, no check-in", not calls)
state({"member": mh, "device": dev, "last_try": ago(5), "last_ok": ago(5), "every": 4 * 3600}); calls.clear()
L.device_gate(p)
check("the service says every 4 hours: 5 h after the last one, it checks in", len(calls) == 1)
state({"member": mh, "device": dev, "last_try": day(1), "last_ok": day(1)}); calls.clear()
L.device_gate(p)
check("a state written by the old client (dates, not times) is read", len(calls) == 1 and raises(lambda: L.device_gate(p)) is None)

print("the service's verdict (2026-11-09)")
state({"member": mh, "device": dev, "posted": MS, "last_ok": ago(1), "last_try": ago(1), "verdict": "stop",
       "why": "your Griovo licence invalid - your access to the members' GitHub repository was removed"})
e = raises(lambda: L.device_gate(p))
check("stop: the tool does not run - the reason, how to reach Papa Tahibou TALL (email + licence details) and the device code",
      e is not None and "licence invalid" in e and "support@example.invalid" in e and "licence details" in e and dev in e)
check("...a child process too", raises(lambda: L.device_gate(p, background=False)) is not None)
check("...and the running studio's watch (offline=False) too", raises(lambda: L.device_gate(p, offline=False)) is not None)
state({"member": mh, "device": dev, "posted": MS, "last_ok": ago(1), "last_try": ago(1), "verdict": "refused",
       "why": "this licence is already in use on 2 other computers - it checked in from 5 computers since 2026-11-02 (4 Windows PCs, 1 Mac)"})
e = raises(lambda: L.device_gate(p))
check("refused: the facts, then how to move the licence (email + licence details + this device code)",
      e is not None and "5 computers since 2026-11-02" in e and "2 other computers" in e and "support@example.invalid" in e and dev in e)
state({"member": mh, "device": dev, "posted": MS, "last_ok": ago(1), "last_try": ago(1), "verdict": "refused", "why": ""})
e = raises(lambda: L.device_gate(p))
check("refused with no reason sent: the standard sentence", e is not None and "already in use on 2 other computers" in e)
put({"url": "https://x.invalid", "app": "a", "verdicts": True, "processed": MS + 5, "members": {mh: ["aaaa", "bbbb"]}})
state({"member": mh, "device": dev, "posted": MS, "last_ok": ago(1), "last_try": ago(1), "verdict": "ok"})
check("ok from the service wins over the old shipped list", raises(lambda: L.device_gate(p)) is None)

print("the old shipped list (a service before the verdicts)")
state({"member": mh, "device": dev, "posted": MS, "last_ok": ago(1), "last_try": ago(1)})
e = raises(lambda: L.device_gate(p))
check("a 3rd PC the sync SAW and refused is stopped", e is not None and "2 other computers" in e and dev in e)
state({"member": mh, "device": dev, "posted": MS + 99, "last_ok": ago(1), "last_try": ago(1)})
check("a check-in the sync has not seen yet: runs (a sync that never runs locks nobody out)", raises(lambda: L.device_gate(p)) is None)
state({"member": mh, "device": dev, "posted": 3_400_000_000, "last_ok": ago(1), "last_try": ago(1)})
check("a GitHub comment id of the first channel (2026-11-02) is never 'seen by the sync'", raises(lambda: L.device_gate(p)) is None)
put({"url": "https://x.invalid", "app": "a", "verdicts": True, "processed": MS + 5, "members": {mh: [dev]}})
state({"member": mh, "device": dev, "posted": MS, "last_ok": ago(1), "last_try": ago(1)})
check("an approved PC runs", raises(lambda: L.device_gate(p)) is None)

print("offline")
put({"url": "https://x.invalid", "app": "a", "verdicts": True, "processed": 0, "members": {}})
if os.path.exists(L.DEVICE_STATE):
    os.remove(L.DEVICE_STATE)
check("a brand-new PC: runs (its check-in goes out first)", raises(lambda: L.device_gate(p)) is None)
real_ci = L.checkin
L.checkin = lambda *a, **k: None                            # (the quick try right there: no internet)
state({"first_try": day(30), "member": mh, "device": dev})
check("never reached the service in a month (a network that blocks it): never stopped for that", raises(lambda: L.device_gate(p)) is None)
state({"first_try": day(30), "member": mh, "device": dev, "posted": 3_400_000_000, "last_post": day(20)})
check("...nor a PC whose only 'check-in' was a GitHub comment of the first channel", raises(lambda: L.device_gate(p)) is None)
mark(v2_since=ago(24 * 30))
state({"member": mh, "device": dev, "posted": MS, "last_ok": ago(24 * 8), "last_try": ago(1)})
e = raises(lambda: L.device_gate(p))
check("reached the service before, not for 8 days: asked to connect (and how to reach Papa Tahibou TALL)",
      e is not None and "internet" in e and "daviddalyndiaye" in e and dev in e)
state({"member": mh, "device": dev, "posted": MS, "last_post": day(9), "first_try": day(9), "last_try": day(9)})
check("...also a state of the first client (its check-in date)", raises(lambda: L.device_gate(p)) is not None)
mark()
state({"member": mh, "device": dev, "posted": MS, "last_post": day(9), "first_try": day(9), "last_try": day(0)})
check("the UPDATE never starts that clock in the past: a PC whose last check-in was 9 days ago runs on its first start of this "
      "client (7 full days from now)", raises(lambda: L.device_gate(p)) is None and L._mark(mh).get("v2_since"))
mark(v2_since=ago(24 * 30), reached=ago(24 * 8))
if os.path.exists(L.DEVICE_STATE):
    os.remove(L.DEVICE_STATE)
L._CLAIMED.clear()
check("a deleted .yta-device.json does not reset it: the marks outside the repo still say when it last reached the service",
      raises(lambda: L.device_gate(p)) is not None)
mark(v2_since=ago(24 * 30), verdict="stop", why="this licence was revoked", device=dev)
L._CLAIMED.clear()
e = raises(lambda: L.device_gate(p))
check("...nor does it lift a stop: the last stop is kept outside the repo too", e is not None and "revoked" in e)
mark(v2_since=ago(24 * 30))
state({"member": mh, "device": dev, "posted": MS, "last_ok": ago(24 * 8), "last_answer": ago(2), "last_try": ago(1)})
check("the service answered lately, with an error (busy, its plan's limit): not offline - runs", raises(lambda: L.device_gate(p)) is None)
state({"member": mh, "device": dev, "posted": MS, "last_ok": ago(24 * 3), "last_try": ago(1)})
check("3 days without a check-in: runs", raises(lambda: L.device_gate(p)) is None)
check("...the running studio's watch never stops it for that", raises(lambda: L.device_gate(p, offline=False)) is None)
check("...nor a child process (verdicts only - its parent decided at its start)",
      raises(lambda: L.device_gate(p, background=False, offline=False)) is None)
L.checkin = lambda *a, **k: (L._LAST.update(answered=True, cid=MS, verdict="ok", why=""), MS)[1]
state({"member": mh, "device": dev, "posted": MS, "last_ok": ago(24 * 8), "last_try": ago(1)})
check("8 days offline, online again: the quick check-in right there lets it run at once", raises(lambda: L.device_gate(p)) is None)
state({"member": mh, "device": dev, "posted": MS, "last_ok": ago(24 * 8), "last_try": ago(1)})
L.checkin = lambda *a, **k: (L._LAST.update(answered=True, cid=None, verdict=None, why=""), None)[1]
check("...and when the quick try only gets an error answer (the service is busy): reachable, it runs", raises(lambda: L.device_gate(p)) is None)
state({"member": mh, "device": dev, "posted": MS, "last_ok": ago(1), "t_try": ago(2), "verdict": "stop", "why": "this licence was revoked"})
L.checkin = lambda *a, **k: (L._LAST.update(answered=True, cid=MS, verdict="ok", why=""), MS)[1]
check("a stop Papa Tahibou TALL lifted (or a licence he moved here): the next start asks the service at once and runs",
      raises(lambda: L.device_gate(p)) is None)
L.checkin = real_ci
real_save = L._save_state
L._save_state = lambda st: False                            # (a read-only .yta-device.json)
state({"member": mh, "device": dev, "posted": MS, "last_ok": ago(1), "t_try": ago(30)}); calls.clear()
for _ in range(5):
    L.device_gate(p)                                        # (the running studio's watch, once a minute)
L._save_state = real_save
check("a state file that cannot be written: one check-in per process per rhythm, not one a minute", len(calls) == 1)
os.remove(L.DEVICE_STATE)
check("a child process with NO state file never stops (its parent checks in)",
      raises(lambda: L.device_gate(p, background=False)) is None)
state({"posted": MS, "member": "member:someoneelse", "device": "ffff", "first_try": day(30)})
check("a state file copied from another PC / licence counts as no state - top process and child",
      raises(lambda: L.device_gate(p)) is None and raises(lambda: L.device_gate(p, background=False)) is None)
check("the owner's licence is never limited", raises(lambda: L.device_gate({"member": L.OWNER, "id": "o"})) is None)
far = time.time() + 400 * 86400
state({"member": mh, "device": dev, "first_try": far, "last_try": far, "last_ok": far, "verdict": "ok"}); calls.clear()
e = raises(lambda: L.device_gate(p))
check("a hand-edited state with times in the future counts as no state: it checks in at once (and is not 'ok' for ever)",
      e is None and len(calls) == 1 and rd().get("t_try", 0) <= time.time() + 5 and "verdict" not in rd())

st_now = rd() if os.path.exists(L.DEVICE_STATE) else {}
L.device_gate(p)
w = rd()
try:
    max(w.get("last_post") or "", w.get("last_try") or "")   # (the first client's own reading of these keys)
    old_ok = isinstance(w.get("first_try"), str) and isinstance(w.get("last_try"), str)
except TypeError:
    old_ok = False
check("the first client's keys keep their format (ISO dates): going back to the old version never crashes a start", old_ok)

print("the check-in itself")
import urllib.request
kf = os.path.join(tmp, "k.key"); open(kf, "w").write("abc.def")
sent, answer = {}, {}


class _R(io.BytesIO):
    def __enter__(s): return s
    def __exit__(s, *a): return False


_open, L.KEY_FILE, L._login = urllib.request.urlopen, kf, lambda: ""
urllib.request.urlopen = lambda req, timeout=0, context=None: (sent.update(json.loads(req.data)), _R(json.dumps(answer).encode()))[1]
json.dump({"url": "https://w.invalid", "app": "k", "enforce": True}, open(L.DEVICES, "w"))
lic = {"member": "jane@mail.com", "id": "L1", "product": "auto-broll-studio"}
try:
    os.remove(L.DEVICE_STATE)
    answer.update(id=MS, verdict="stop", why="this licence was revoked", every=14400)
    cid = L.checkin(lic)
    s = rd()
    check("the service's answer is kept: its id, the verdict + why, the 4-hour rhythm, the time of the success",
          cid == MS and s["posted"] == MS and s["verdict"] == "stop" and "revoked" in s["why"] and s["every"] == 14400
          and abs(s["last_ok"] - time.time()) < 60 and sent.get("v") == 2)
    check("the 48-hour update rule's fields ride along (g: this client knows the rule, the copy's commit) - same signature fields",
          sent.get("g") == 1 and isinstance(sent.get("commit"), str) and sent["commit"] and set(sent) >= {"member", "device", "licence", "sig"})
    answer.clear(); answer.update(id=MS)
    L.checkin(lic)
    s = rd()
    check("an old service's answer (no verdict, no rhythm): neither is kept", "verdict" not in s and "every" not in s and s["posted"] == MS)
    answer.clear(); answer.update(id=MS, verdict="ok", every=60)
    L.checkin(lic)
    check("a rhythm outside 30 min - 7 days is ignored", "every" not in rd())
    urllib.request.urlopen = lambda req, timeout=0, context=None: (_ for _ in ()).throw(OSError("offline"))
    before = rd()
    cid = L.checkin(lic)
    check("no internet: None, and the last success / verdict stay as they were - the reason kept for `yta_license.py device`",
          cid is None and rd().get("last_ok") == before.get("last_ok") and rd().get("verdict") == before.get("verdict")
          and "offline" in rd().get("last_error", "") and rd().get("last_answer") == before.get("last_answer"))
    import urllib.error
    urllib.request.urlopen = lambda req, timeout=0, context=None: (_ for _ in ()).throw(
        urllib.error.HTTPError("https://w.invalid/checkin", 503, "busy", {}, None))
    L.checkin(lic)
    check("the service answered with an error: it is reachable (last_answer), still no success", abs(rd()["last_answer"] - time.time()) < 60
          and rd().get("last_ok") == before.get("last_ok") and "503" in rd()["last_error"])
    L._login = lambda: "jane-gh"
    urllib.request.urlopen = lambda req, timeout=0, context=None: (sent.update(json.loads(req.data)), _R(json.dumps({"id": MS}).encode()))[1]
    L.checkin(lic)
    L._login = lambda: ""
    L.checkin(lic)
    check("the GitHub login is remembered for a process where gh cannot answer", sent.get("login") == "jane-gh" and "last_error" not in rd())
    s0 = rd()
    json.dump(dict(s0, device="0123456789abcdef"), open(L.DEVICE_STATE, "w"))
    L.checkin(lic)
    check("this PC's code changed with the update: the old code goes along once (the sync moves its approval)",
          sent.get("prev") == "0123456789abcdef" and rd()["device"] == dev)
    sent.clear()
    L.checkin(lic)
    check("...only once", "prev" not in sent and sent.get("device") == dev)
finally:
    urllib.request.urlopen = _open

print("the owner's sync")
sync = None


def _no_github(m):
    """the 48-hour rule's sync reads main's tip on GitHub (_main_tip: gh api, else git ls-remote) - never in this selftest. Set at the
    import AND after every importlib.reload(sync): a reload brings the real _main_tip back (2026-11-16: 8 GitHub reads before)"""
    if m is not None and hasattr(m, "_main_tip"):
        m._main_tip = lambda: None
    return m


for d in (os.path.join(ROOT, "tools"), os.path.join(os.path.dirname(ROOT), "editWithClaude", "tools")):
    if os.path.exists(os.path.join(d, "device_sync.py")):
        sys.path.insert(0, d)
        import device_sync as sync
        _no_github(sync)
        break
if not sync:
    print("  (tools/device_sync.py is owner-only and not on this PC - skipped)")
else:
    repo = tempfile.mkdtemp(prefix="dev_repo_")
    os.makedirs(os.path.join(repo, "licenses"))
    sync.STATE, sync.GH_IDS, sync.LOG = os.path.join(repo, "state.json"), os.path.join(repo, "ids.json"), os.path.join(repo, "log")
    import contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        sync.main(["setup", repo, "--url", "https://w.invalid", "--app", "k"])
    d = json.load(open(sync._path(repo)))
    check("setup: enforce OFF", d["enforce"] is False and d["url"] == "https://w.invalid")
    import hmac, hashlib as _hl
    code = "abc.def"
    good = {"member": "member:" + "c" * 24, "device": "d1", "licence": "L1"}
    good["sig"] = hmac.new(_hl.sha256(("yta-checkin|" + code).encode()).digest(),
                           f"{good['member']}|d1|L1".encode(), "sha256").hexdigest()[:40]
    check("a check-in signed with its licence code is genuine", sync._sig_ok(good, {"L1": code}) is True)
    check("one made up without the licence is caught", sync._sig_ok(dict(good, sig="0" * 40), {"L1": code}) is False)
    check("the tool's real check-in is accepted by the sync (same signature)", sync._sig_ok(sent, {"L1": code}) is True)
    A, B, C = "member:" + "a" * 24, "member:" + "b" * 24, "member:" + "e" * 24
    now = int(time.time() * 1000)
    H = 3600 * 1000
    R = lambda m, dv, first, last=None, login="", v=1, ok_=True, os_="windows": {
        "first": first, "last": last if last is not None else first, "member": m, "device": dv, "licence": "l", "login": login,
        "os": os_, "ip": "", "v": v, "verified": ok_}
    recs = [R(A, "d1", now - 200 * H, now - 1 * H, "jane"), R(A, "d2", now - 190 * H, now - 2 * H, "jane"),
            R(A, "d3", now - 100 * H, now - 3 * H, "bob"), R(B, "e1", now - 90 * H, now - 1 * H, "bob"),
            R(C, "j1", now - 180 * H, os_="mac"), R(C, "j2", now - 179 * H, os_="mac"), R(C, "j3", now - 150 * H, now - 1 * H, os_="mac"),
            R(C, "x9", now - 170 * H, now - 1 * H, ok_=None)]
    sent_v = []
    sync.comments = lambda d: [dict(r) for r in recs]
    sync._licences = lambda: ({"Lx": "x.y"}, {}, {"Lx": "member:" + "f" * 24})
    sync.github_removed = lambda confirm=False, persist=True: {}
    sync._call = lambda d, path, body=None, timeout=60: (sent_v.append(body), {"ok": True, "members": len(body["members"]),
                                                                              "revoked": len(body.get("revoked") or [])})[1]
    run = lambda: sync.run(repo, quiet=True)
    v = run()
    st = json.load(open(sync.STATE))
    check("the first 2 real PCs approved, the 3rd refused - with the facts (how many computers, since when)",
          st["approved"][A] == ["d1", "d2"] and list(v[A]["refused"]) == ["d3"] and "3 computers since" in v[A]["refused"]["d3"]
          and st["approved"][B] == ["e1"] and B not in v)
    check("the old client's one-off codes (the macOS bug) take no slot: the member's real PC is approved",
          st["approved"][C] == ["j3"] and C not in v)
    check("a check-in of a licence not issued on this PC is never counted and never refused", "x9" not in st["approved"][C])
    check("the verdicts were sent to the check-in service", sent_v and sent_v[-1]["members"] == v)
    n = len(sent_v)
    run()
    check("a second sync: nothing changes, nothing sent again", len(sent_v) == n and json.load(open(sync.STATE))["approved"][A] == ["d1", "d2"])
    recs.append(R(A, "d0", now - 300 * H, now - 1 * H, "jane", v=1))
    run()
    st = json.load(open(sync.STATE))
    check("an older PC that turns up later never bumps an approved one (approvals stay)", st["approved"][A] == ["d1", "d2"])
    rvf = os.path.join(repo, "licenses", "revoked.txt")
    open(rvf, "w").write(B + "  # refund\n")
    v = run()
    check("a revoked member (member: line): stop for every PC of the licence", v[B] == {"stop": "this licence was revoked"})
    sync._licences = lambda: ({"licA": "x.y", "Lx": "x.y"}, {}, {"licA": A, "Lx": "member:" + "f" * 24})
    open(rvf, "w").write("licA\n")
    v = run()
    check("a revoked licence id goes to the check-in service (it stops every PC still on it) - never a member stop by itself",
          sent_v[-1]["revoked"] == ["licA"] and "stop" not in v.get(A, {}) and B not in v)
    os.remove(rvf)
    sync.github_removed = lambda confirm=False, persist=True: {C: "your Griovo licence invalid - removed"}
    v = run()
    check("removed from the GitHub repository: stop with that reason", "licence invalid" in v[C]["stop"])
    sync.github_removed = lambda confirm=False, persist=True: None
    v = run()
    check("GitHub cannot be read on the next sync: that stop stays (nothing is guessed)", "licence invalid" in v[C]["stop"])
    sync.github_removed = lambda confirm=False, persist=True: {}
    with contextlib.redirect_stdout(io.StringIO()):
        sync.main(["stop", A, "used on 16 computers", "--force"])
    v = run()
    check("a stop by hand", v[A] == {"stop": "used on 16 computers"})
    with contextlib.redirect_stdout(io.StringIO()):
        sync.main(["unstop", A])
    v = run()
    check("...and taken back", A in v and "refused" in v[A])
    with contextlib.redirect_stdout(io.StringIO()):
        sync.main(["reset", repo, A, "--force"])
    recs.append(R(A, "d9", now + 1000, now + 1000, "jane", v=2))
    v = run()
    st = json.load(open(sync.STATE))
    check("reset: only check-ins after it count (the new PC, not the old ones again)", st["approved"][A] == ["d9"] and A not in v)
    sync._call = lambda d, path, body=None, timeout=60: {"ok": True, "service": "yta licence check-in"}
    recs.append(R(B, "e2", now - 1 * H, now - 1 * H, "", v=2)); recs.append(R(B, "e3", now - 1 * H, now - 1 * H, "", v=2))
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        sync.run(repo)
    check("an old check-in service (no /verdicts): said plainly - NOT SENT", "NOT SENT" in buf.getvalue() and "old version" in buf.getvalue())
    sync._call = lambda d, path, body=None, timeout=60: (sent_v.append(body), {"ok": True, "members": len(body["members"]),
                                                                              "revoked": len(body.get("revoked") or [])})[1]
    sync._licences = lambda: ({}, {}, {})
    n0 = len(sent_v)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        sync.run(repo)
    check("no licence files found (another folder, an empty licenses/issued): NOT SENT - the service keeps its keys and refusals",
          len(sent_v) == n0 and "NOT SENT" in buf.getvalue())
    with contextlib.redirect_stdout(io.StringIO()):
        sync.run(repo, force=True)
    check("...--force sends it anyway", len(sent_v) == n0 + 1)

    def _lic3(lid, exp):
        import base64 as _b64
        body = _b64.urlsafe_b64encode(json.dumps({"member": "w@x.com", "id": lid, "expires": exp, "issued": "2026-11-01"}).encode())
        return body.decode().rstrip("=") + ".sig"
    wave = {f"w{i:02d}": _lic3(f"w{i:02d}", "2026-12-30" if i < 3 else "2026-11-24") for i in range(10)}
    sync._licences = lambda: (dict(wave), {}, {k: "member:" + "f" * 24 for k in wave})
    with contextlib.redirect_stdout(io.StringIO()):
        sync.run(repo)
    real_keys = sync._keys
    sync._keys = lambda c, l, r=(), today=None: real_keys(c, l, r, dt.date(2026, 12, 9))   # (a week after they ended)
    n1 = len(sent_v)
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            sync.run(repo)
    finally:
        sync._keys = real_keys
    check("licences that ended together drop their keys (10 -> 3) but keep their files: the upload still goes (no false hold)",
          len(sent_v) == n1 + 1 and len(sent_v[-1]["keys"]) == 3 and "NOT SENT" not in buf.getvalue())
    sync._licences = lambda: (dict(list(wave.items())[:4]), {}, {k: "member:" + "f" * 24 for k in list(wave)[:4]})
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        sync.run(repo)
    check("...but far fewer licence FILES than the last upload (10 -> 4: a wrong folder) is held", len(sent_v) == n1 + 1
          and "NOT SENT" in buf.getvalue() and "licence file" in buf.getvalue())
    sync._licences = lambda: ({"licA": "x.y", "Lx": "x.y"}, {}, {"licA": A, "Lx": "member:" + "f" * 24})
    with contextlib.redirect_stdout(io.StringIO()):
        sync.run(repo, force=True)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        sync.run(repo, write=False)
    r = buf.getvalue()
    check("report flags a licence used by 2 GitHub accounts", "SHARED" in r and "bob" in r)
    check("report flags one GitHub account for 2 licences", "RESELLER?" in r and "GitHub bob" in r)
    check("...but never 'no GitHub login' as an account", "GitHub ?" not in r and "GitHub  " not in r)
    with contextlib.redirect_stdout(io.StringIO()):
        sync.main(["verdicts", repo, "on"])
    check("verdicts on (the switch the client obeys)", json.load(open(sync._path(repo)))["verdicts"] is True)
    with contextlib.redirect_stdout(io.StringIO()):
        sync.main(["setup", repo, "--url", "https://w2.invalid", "--app", "k2"])
    dj = json.load(open(sync._path(repo)))
    check("setup again (a new address) keeps the switches it had", dj["verdicts"] is True and dj["url"] == "https://w2.invalid")
    good_dj = open(sync._path(repo), encoding="utf-8").read()
    open(sync._path(repo), "w").write("{not json")
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            sync.main(["setup", repo, "--url", "https://w3.invalid", "--app", "k3"])
        guessed = True
    except SystemExit:
        guessed = False
    check("setup on a devices.json it cannot read stops (its switches are never guessed)", not guessed)
    open(sync._path(repo), "w", encoding="utf-8").write(good_dj)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            sync.main(["verdicts", repo])
        noarg = False
    except SystemExit:
        noarg = True
    check("'verdicts' without on|off says how to use it (no crash)", noarg)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            sync.main(["enforce", repo, "on"])
        refused_enf = False
    except SystemExit:
        refused_enf = True
    check("'enforce on' (the first client's 7-day rule) is refused without --force", refused_enf
          and json.load(open(sync._path(repo))).get("enforce") is False)
    dj = json.load(open(sync._path(repo)))
    check("devices.json keeps no member list (nothing depends on a push)", not dj.get("members") and not dj.get("processed"))
    import importlib
    _no_github(importlib.reload(sync))
    sync.STATE, sync.GH_IDS, sync.LOG = os.path.join(repo, "state2.json"), os.path.join(repo, "ids2.json"), os.path.join(repo, "log2")
    import base64 as _b64

    def _lic(member, lid):
        body = _b64.urlsafe_b64encode(json.dumps({"member": member, "id": lid}).encode()).decode().rstrip("=")
        return body + ".sig"
    cj, cb = _lic("jane@mail.com", "LJ"), _lic("bob@mail.com", "LB")
    MJ, MB = sync.mhash("jane@mail.com"), sync.mhash("bob@mail.com")
    sig = lambda code, m, dv, lid: hmac.new(_hl.sha256(("yta-checkin|" + code).encode()).digest(), f"{m}|{dv}|{lid}".encode(),
                                           "sha256").hexdigest()[:40]
    J1, J9, J8 = "a1" * 8, "a9" * 8, "a8" * 8
    raw = [{"member": MJ, "device": J1, "licence": "LJ", "sig": sig(cj, MJ, J1, "LJ"), "first": 1, "last": 2},
           {"member": MJ, "device": J9, "licence": "LB", "sig": sig(cb, MJ, J9, "LB"), "first": 3, "last": 4},
           {"member": MJ, "device": J8, "licence": "XX", "sig": "0" * 40, "first": 5, "last": 6}]
    sync._licences = lambda: ({"LJ": cj, "LB": cb}, {}, {"LJ": MJ, "LB": MB})
    sync._call = lambda d, path, body=None, timeout=60: raw
    with contextlib.redirect_stdout(io.StringIO()):
        got = sync.comments({"url": "x"})
    check("the sync trusts a check-in only when it is signed with THAT member's licence (another genuine licence: left out)",
          [(r["device"], r["verified"]) for r in got] == [(J1, True), (J8, None)])
    bad_raw = raw + [{"member": MJ, "device": "b1" * 8, "licence": ["LJ"], "sig": "0" * 40, "first": 7, "last": 8},
                     {"member": MJ, "device": "b2" * 8, "licence": "LJ", "sig": "\u00e9" * 40, "first": 9, "last": 9},
                     {"member": [MJ], "device": "b3" * 8, "licence": "LJ", "sig": "0" * 40, "first": 9, "last": 9},
                     {"member": MJ, "device": "b4" * 8, "licence": "LJ", "sig": "0" * 40, "first": "x", "last": 9}, "junk", None]
    sync._call = lambda d, path, body=None, timeout=60: bad_raw
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        got3 = sync.comments({"url": "x"})
    check("stored records in another format (a list as licence, a non-ASCII signature, junk) are skipped - the sync never "
          "crashes on them", [r["device"] for r in got3] == [J1, J8] and "BAD" in buf.getvalue() and "FAKE" in buf.getvalue())
    sync._call = lambda d, path, body=None, timeout=60: {"records": raw, "skipped": 3}
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        got2 = sync.comments({"url": "x"})
    check("the v4 list is read, and a list the service had to cut short is said plainly (no unseen PC is freed then)",
          [r["device"] for r in got2] == [J1, J8] and "PARTIAL" in buf.getvalue() and sync.LIST_SKIPPED == 3)
    sync.LIST_SKIPPED = 0
    import urllib.error as _ue
    _blocked = urllib.request.urlopen
    adm = os.path.join(repo, "admin.txt")
    open(adm, "w").write("k")
    import importlib.util as _iu
    _spec = _iu.spec_from_file_location("device_sync_fresh", sync.__file__)
    fresh = _iu.module_from_spec(_spec)
    _spec.loader.exec_module(fresh)                         # (the real _call: this section's sync._call is a stand-in)
    fresh.ADMIN = adm

    def _full(req, timeout=60):
        raise _ue.HTTPError(req.full_url, 503, "Service Unavailable", {},
                            io.BytesIO(b'{"error": "not stored: KV put() limit exceeded for the day."}'))
    urllib.request.urlopen = _full
    try:
        fresh._call({"url": "https://w.invalid"}, "/verdicts", {"members": {}})
        why_ = ""
    except RuntimeError as e:
        why_ = str(e)
    finally:
        urllib.request.urlopen = _blocked
    check("NOT SENT carries the service's own reason (the day's writes used up), not only 'HTTP 503'", "limit exceeded" in why_)
    with contextlib.redirect_stdout(io.StringIO()):
        sync.main(["approve", repo, "jane@mail.com", "0123456789abcdef", "--force"])
    check("approve: exactly the PCs named (a member moved their licence)",
          json.load(open(sync.STATE))["approved"][MJ] == ["0123456789abcdef"])
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            sync.main(["approve", repo, "jane@mail.com", "not-a-code", "--force"])
        bad_ok = False
    except SystemExit:
        bad_ok = True
    check("...a wrong device code is refused", bad_ok)
    n2 = int(time.time() * 1000)
    st2 = json.load(open(sync.STATE))
    st2["approved"][MJ] = ["aaaaaaaaaaaaaaaa", "bbbbbbbbbbbbbbbb"]
    json.dump(st2, open(sync.STATE, "w"))
    sync.comments = lambda d: [{"member": MJ, "device": "aaaaaaaaaaaaaaaa", "first": n2 - 500 * H, "last": n2 - 72 * H},
                               {"member": MJ, "device": "bbbbbbbbbbbbbbbb", "first": n2 - 400 * H, "last": n2 - H}]
    with contextlib.redirect_stdout(io.StringIO()):
        sync.main(["approve", repo, "jane@mail.com", "cccccccccccccccc", "--force"])
    check("approve with one code: the other approved PC used most recently stays (not the one unused for 3 days)",
          json.load(open(sync.STATE))["approved"][MJ] == ["cccccccccccccccc", "bbbbbbbbbbbbbbbb"])
    with contextlib.redirect_stdout(io.StringIO()):
        sync.main(["approve", repo, "jane@mail.com", "dddddddddddddddd", "dddddddddddddddd", "--force"])
    check("approve never saves the same code twice", json.load(open(sync.STATE))["approved"][MJ].count("dddddddddddddddd") == 1)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            sync.main(["approve", repo, "jane@mail.com", "1" * 16, "2" * 16, "3" * 16, "--force"])
        three = False
    except SystemExit:
        three = True
    check("approve with 3 codes is refused (a licence works on 2)", three)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        sync.main(["approve", repo, "jane@mail.com", "e" * 16, "bbbbbbbbbbbbbbbb", "--force"])
    st_h = json.load(open(sync.STATE))
    check("approve of a code that has not checked in yet says so, and remembers when it was approved",
          "NOT CHECKED IN YET" in buf.getvalue() and "e" * 16 in buf.getvalue() and ("e" * 16) in st_h["hand"][MJ])
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            sync.main(["stop", "member@example.invalid", "x", "--force"])
        own = False
    except SystemExit:
        own = True
    check("a stop for one of Papa Tahibou TALL's own addresses is refused (it would never apply)", own)

    # ---- the second review (2026-11-09): revoked old licence ids, moved codes, the keys upload, GitHub's corner cases
    _no_github(importlib.reload(sync))
    sync.STATE, sync.GH_IDS, sync.LOG = os.path.join(repo, "state3.json"), os.path.join(repo, "ids3.json"), os.path.join(repo, "log3")
    now = int(time.time() * 1000)
    R2 = lambda m, dv, lic, v=2, prev="": {"first": now - 100 * H, "last": now - H, "member": m, "device": dv, "licence": lic,
                                           "login": "", "os": "windows", "ip": "", "v": v, "verified": True, "prev": prev}
    recs3 = [R2(A, "a1", "old1"), R2(A, "a2", "new1")]
    sync.comments = lambda d: [dict(r) for r in recs3]
    sync._licences = lambda: ({"old1": "c-old", "new1": "c-new"}, {}, {"old1": A, "new1": A})
    sync.github_removed = lambda confirm=False, persist=True: {}
    up = []
    sync._call = lambda d, path, body=None, timeout=60: (up.append(body), {"ok": True, "members": len(body["members"]),
                                                                          "revoked": len(body.get("revoked") or [])})[1]
    open(rvf, "w").write("old1\n")
    v = sync.run(repo, quiet=True)
    check("a revoked OLD licence id: no member stop, no device verdict - it goes in the upload's revoked list (the service "
          "stops every PC still on it at once) and gets no key; the member's new licence runs",
          A not in v and up and up[-1]["revoked"] == ["old1"] and "old1" not in up[-1]["keys"])
    check("the upload carries each licence's check-in key (sha256 of the code) and its member - never the code itself",
          up and up[-1]["keys"]["new1"] == [_hl.sha256(b"yta-checkin|c-new").hexdigest(), A]
          and "c-new" not in json.dumps(up[-1]))
    os.remove(rvf)
    st3 = json.load(open(sync.STATE))
    st3["approved"][A] = ["a2", "b9"]
    json.dump(st3, open(sync.STATE, "w"))
    recs3[:] = [R2(A, "a2", "new1"), R2(A, "a3", "new1", prev="b9"), dict(R2(A, "b9", "new1"), first=now - 300 * H)]
    v = sync.run(repo, quiet=True)
    check("the old code a PC says it had ('prev') never moves an approval (a copied or synced tool folder sends another PC's code)",
          json.load(open(sync.STATE))["approved"][A] == ["a2", "b9"] and list(v[A]["refused"]) == ["a3"])
    recs3[:] = [R2(A, "a2", "new1"), R2(A, "a3", "new1")]
    v = sync.run(repo, quiet=True)
    check("...an approved code never seen (a typo, or a PC that left 60+ days ago) gives its slot to the PC in use",
          json.load(open(sync.STATE))["approved"][A] == ["a2", "a3"] and "refused" not in v.get(A, {}))
    recs3[:] = [R2(A, "a2", "new1", v=1), dict(R2(A, "z1", "new1", v=1), first=now - 5 * 60 * 1000, last=now - 4 * 60 * 1000)]
    st3 = json.load(open(sync.STATE)); st3["approved"][A] = ["a2"]; json.dump(st3, open(sync.STATE, "w"))
    v = sync.run(repo, quiet=True)
    check("an old client's code seen only within 30 minutes - even a recent one - never takes a slot",
          json.load(open(sync.STATE))["approved"][A] == ["a2"] and A not in v)

    print("the owner's sync: GitHub")
    _no_github(importlib.reload(sync))
    sync.STATE, sync.GH_IDS = os.path.join(repo, "state4.json"), os.path.join(repo, "ids4.json")
    gdir = tempfile.mkdtemp(prefix="dev_gh_")
    sync.ISSUED = gdir
    import csv as _csv
    rows = [("keep@x.com", "keepme", "accepted", "2026-10-20 10:00"), ("gone@x.com", "goneuser", "accepted", "2026-10-20 10:00"),
            ("back@x.com", "backuser", "removed", "2026-10-25 10:00"), ("del@x.com", "deluser", "accepted", "2026-10-20 10:00"),
            ("newname@x.com", "takenname", "accepted", "2026-10-20 10:00")] + \
           [(f"m{i}@x.com", f"member{i}", "accepted", "2026-10-20 10:00") for i in range(60)]
    with open(os.path.join(gdir, "github_members.csv"), "w", newline="", encoding="utf-8") as f:
        w_ = _csv.writer(f); w_.writerow(["email", "username", "status", "updated"]); w_.writerows(rows)
    collab = [("keepme", "1"), ("backuser", "3")] + [(f"member{i}", str(100 + i)) for i in range(60)]
    users = {"goneuser": ("2", "2025-01-01"), "deluser": ("4", "2025-01-01"), "takenname": ("5", "2026-11-01")}
    alive = {"2"}                                           # (account 4 was deleted / suspended by GitHub)

    class _P:
        def __init__(s, out="", rc=0, err=""): s.stdout, s.returncode, s.stderr = out, rc, err
    NF = "gh: Not Found (HTTP 404)"
    hiccup = set()

    def fake_gh(*a):
        q = " ".join(a)
        if "/collaborators" in q:
            return _P("\n".join(f"{u} {n}" for u, n in collab))
        if "/invitations" in q:
            return _P("")
        if a[1].startswith("users/"):
            u = a[1].split("/", 1)[1]
            return _P(f"{users[u][0]}\t{users[u][1]}") if u in users else _P("", 1, NF)
        if a[1].startswith("user/"):
            n_ = a[1].split("/", 1)[1]
            return (_P("", 1, 'Get "https://api.github.com/user/40412": net/http: TLS handshake timeout') if n_ in hiccup
                    else _P("x") if n_ in alive else _P("", 1, NF))
        return _P("", 1)
    sync._gh = fake_gh
    out_ = io.StringIO()
    with contextlib.redirect_stdout(out_):
        g = sync.github_removed()
    gm = {sync.mhash(e) for e in ("gone@x.com",)}
    check("lost access before this tool ever saw the account (looked up by its name): held for Papa Tahibou TALL - not stopped, a REVIEW line",
          not (set(g) & gm) and "goneuser" in out_.getvalue())
    with contextlib.redirect_stdout(io.StringIO()):
        g = sync.github_removed(confirm=True)
    check("...--confirm-github stops it (removed by hand on github.com, the account still exists)", set(g) == gm)
    with contextlib.redirect_stdout(io.StringIO()):
        g = sync.github_removed()
    check("...and the confirmed stop stays on the next syncs", set(g) == gm)
    collab[:] = [x for x in collab if x[0] != "keepme"]
    alive.add("1")
    with contextlib.redirect_stdout(io.StringIO()):
        g = sync.github_removed()
    check("an account this tool saw as a member (its number saved), removed by hand later: stopped by itself",
          set(g) == gm | {sync.mhash("keep@x.com")})
    rows_bom = list(rows)
    with open(os.path.join(gdir, "github_members.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w_ = _csv.writer(f); w_.writerow(["email", "username", "status", "updated"]); w_.writerows(rows_bom)
    with contextlib.redirect_stdout(io.StringIO()):
        g = sync.github_removed()
    check("a members file saved by Excel (UTF-8 with a BOM) is read the same", set(g) == gm | {sync.mhash("keep@x.com")})
    st_ = json.load(open(sync.STATE))
    st_["github_stops"] = {m: "your Griovo licence invalid" for m in g}
    json.dump(st_, open(sync.STATE, "w"))
    hiccup.update({"1", "2"})
    with contextlib.redirect_stdout(io.StringIO()):
        g = sync.github_removed()
    hiccup.clear()
    check("GitHub fails to answer for some accounts (HTTP 502): their stops stay - never lifted by a hiccup",
          set(g) == gm | {sync.mhash("keep@x.com")})
    with contextlib.redirect_stdout(io.StringIO()):
        g = sync.github_removed()
    check("...and stay (not held again) once GitHub answers", set(g) == gm | {sync.mhash("keep@x.com")})
    import subprocess as _sp
    sync._gh = lambda *a: (_ for _ in ()).throw(_sp.TimeoutExpired("gh", 120))
    with contextlib.redirect_stdout(io.StringIO()):
        g3 = sync.github_removed()
    check("gh hangs or is missing: 'GitHub unreadable' (the stops decided before stay) - the sync goes on", g3 is None)
    sync._gh = fake_gh
    check("an account GitHub deleted / suspended is no removal by Papa Tahibou TALL: not stopped, a REVIEW line", "deluser" in out_.getvalue())
    check("a renamed member's old name now taken by a NEWER account: not stopped (not the same account)",
          sync.mhash("newname@x.com") not in g and "takenname" in out_.getvalue())
    check("a row marked removed whose account has access again: not stopped, a REVIEW line",
          sync.mhash("back@x.com") not in g and "backuser" in out_.getvalue())
    with open(os.path.join(gdir, "github_members.csv"), "w", newline="", encoding="utf-8") as f:
        w_ = _csv.writer(f); w_.writerow(["email", "username", "status", "updated"]); w_.writerows(rows[:5])
    with contextlib.redirect_stdout(io.StringIO()):
        g2 = sync.github_removed()
    check("a CSV read while it is being rewritten (far fewer rows): 'unreadable' - no change", g2 is None)
    old_t = time.time() - 900
    os.utime(os.path.join(gdir, "github_members.csv"), (old_t, old_t))
    st_ = json.load(open(sync.STATE)); st_.pop("gh_low", None); json.dump(st_, open(sync.STATE, "w"))
    with contextlib.redirect_stdout(io.StringIO()):
        sync.github_removed()
        g2 = sync.github_removed()
    check("...but a members file that stays smaller (a real clean-up) is taken at the next sync - GitHub stops never freeze",
          g2 is not None and json.load(open(sync.STATE))["gh_rows"] == 5)

    print("the owner's sync: one at a time")
    lk = sync.STATE + ".lock"
    open(lk, "w").write("12345 old")
    with contextlib.redirect_stdout(io.StringIO()):
        sync.main(["stop", "jane@mail.com", "  ", "--force"])
    st4 = json.load(open(sync.STATE))
    check("a lock file left by a sync that died never blocks the next command; a stop with an empty reason gets the default reason",
          st4["stops"][sync.mhash("jane@mail.com")] == "this licence was stopped")
    holder_src = ("import sys, time\nf = open(sys.argv[1], 'a+b')\nf.seek(0)\n"
                  "if sys.platform == 'win32':\n    import msvcrt; msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)\n"
                  "else:\n    import fcntl; fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)\n"
                  "print('held', flush=True)\ntime.sleep(60)\n")
    kid = _sp.Popen([sys.executable, "-c", holder_src, lk], stdout=_sp.PIPE, text=True)
    sync.LOCK_WAIT_S = 2
    try:
        kid.stdout.readline()
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                sync.main(["stop", "jane@mail.com", "while held", "--force"])
            waited = False
        except SystemExit:
            waited = True
    finally:
        kid.kill()
        kid.wait()
    with contextlib.redirect_stdout(io.StringIO()):
        sync.main(["stop", "jane@mail.com", "after", "--force"])
    st4 = json.load(open(sync.STATE))
    check("a running sync's lock holds every other command off; once its process ends (killed, crashed) the next one runs",
          waited and st4["stops"][sync.mhash("jane@mail.com")] == "after")
    sync.LOCK_WAIT_S = 180
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            sync.main(["stop", "jane@mail.con", "a typo"])
        typo = False
    except SystemExit:
        typo = True
    check("a stop for an address no licence was issued to (a typo) changes nothing and says so (--force to stop it anyway)",
          typo and sync.mhash("jane@mail.con") not in json.load(open(sync.STATE)).get("stops", {}))
    st4 = json.load(open(sync.STATE))
    st4.setdefault("github_stops", {})[sync.mhash("jane@mail.com")] = "gh"
    json.dump(st4, open(sync.STATE, "w"))
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        sync.main(["unstop", "jane@mail.com"])
    check("unstop says what still stops the member (its GitHub access ended: --github)", "STILL STOPPED" in buf.getvalue()
          and "--github" in buf.getvalue())
    with contextlib.redirect_stdout(io.StringIO()):
        sync.main(["unstop", "jane@mail.com", "--github"])
    st4 = json.load(open(sync.STATE))
    check("unstop --github: the hand stop goes and the member is never stopped for GitHub", sync.mhash("jane@mail.com")
          not in st4.get("stops", {}) and sync.mhash("jane@mail.com") in st4["github_exempt"])
    v4, _a, _n = sync.decide([], st4, set(), {}, {sync.mhash("jane@mail.com"): "gh"}, int(time.time() * 1000))
    check("...a GitHub stop then never reaches them", sync.mhash("jane@mail.com") not in v4)

    print("the owner's sync: slots")
    now, D = int(time.time() * 1000), 24 * 3600 * 1000
    P = lambda m, dv, first, last, lic="n1", v=2: {"first": first, "last": last, "member": m, "device": dv, "licence": lic,
                                                   "login": "", "os": "windows", "ip": "", "v": v, "verified": True, "prev": ""}
    v, ap, _n = sync.decide([P(A, "old", now - 60 * D, now - 20 * D), P(A, "pc", now - 50 * D, now - D),
                             P(A, "lap", now - 40 * D, now - 2 * H)], {}, set(), {}, {}, now)
    check("first sync: the 2 PCs in use get the slots, not one gone for 20 days (refused if it comes back)",
          ap[A] == ["pc", "lap"] and list(v[A]["refused"]) == ["old"])
    v, ap, _n = sync.decide([P(A, "old", now - 60 * D, now - 20 * D), P(A, "pc", now - 50 * D, now - D),
                             P(A, "new", now - 2 * D, now - H)], {"approved": {A: ["old", "pc"]}}, set(), {}, {}, now)
    check("an approved PC not seen for 14 days (sold, broken) gives its slot to the member's new PC in use",
          ap[A] == ["new", "pc"] and list(v[A]["refused"]) == ["old"])
    v, ap, _n = sync.decide([P(A, "wk", now - 60 * D, now - 5 * D), P(A, "pc", now - 50 * D, now - D),
                             P(A, "new", now - 2 * D, now - H)], {"approved": {A: ["wk", "pc"]}}, set(), {}, {}, now)
    why = (v.get(A, {}).get("refused") or {}).get("new", "")
    check("a PC used weekly keeps its slot; the 3rd PC is refused with facts that add up ('2 other computers' - '3 computers')",
          ap[A] == ["wk", "pc"] and "in use on 2 other computers" in why and "from 3 computers" in why)
    v, ap, _n = sync.decide([P(A, "l2", now - 62 * D, now - H), P(A, "l3", now - D, now - H)], {"approved": {A: ["l1", "l2"]}},
                            set(), {}, {}, now, partial=True)
    check("a check-in list cut short never frees an approved PC's slot (it may only be missing from the list)",
          ap[A] == ["l1", "l2"] and list(v[A]["refused"]) == ["l3"])
    recs6 = [P(A, "f", now - 30 * D, now - H, lic="oldlic"), P(A, "pc", now - 50 * D, now - H), P(A, "lap", now - 20 * D, now - H)]
    st6 = {"approved": {A: ["f", "pc"]}, "revoked_at": {"oldlic": now - D}}
    v, ap, _n = sync.decide(recs6, st6, {"oldlic"}, {}, {}, now)
    check("a PC still on a revoked licence id keeps its slot for 3 days (time to install the new licence)",
          ap[A] == ["f", "pc"] and list(v[A]["refused"]) == ["lap"])
    check("...and no allow list meanwhile (the PC on the revoked id is not 'in use': a new PC is never refused for it)",
          "allow" not in v[A])
    st6["revoked_at"]["oldlic"] = now - 4 * D
    v, ap, _n = sync.decide(recs6, st6, {"oldlic"}, {}, {}, now)
    check("...after that a PC in use on a valid licence takes it - the member's new licence runs on 2",
          ap[A] == ["lap", "pc"] and "refused" not in v.get(A, {}))
    v, ap, _n = sync.decide([P(A, "a", now - 9 * D, now - H), P(A, "b", now - 8 * D, now - 2 * H)], {}, set(), {}, {}, now)
    check("both slots taken by PCs in use: an allow list - any other PC of the licence is refused at its first check-in",
          v[A].get("allow") == ["a", "b"] and "already in use on 2 other computers" in v[A]["why_new"] and "refused" not in v[A])
    check("...until one of the two would turn 14 days unseen (allow_until: then a new PC runs and the next sync gives it the slot)",
          v[A].get("allow_until") == now - 2 * H + 14 * D)
    v, ap, _n = sync.decide([P(A, "a", now - 9 * D, now - H)], {"approved": {A: ["a", "hh"]}, "hand": {A: {"hh": now - 2 * D}}},
                            set(), {}, {}, now)
    v2, ap2, _n = sync.decide([P(A, "a", now - 9 * D, now - H), P(A, "zz", now - D, now - H)],
                              {"approved": {A: ["a", "hh"]}, "hand": {A: {"hh": now - 2 * D}}}, set(), {}, {}, now)
    check("a code Papa Tahibou TALL approved by hand that has not checked in yet keeps its slot (not freed as 'never seen' by the next sync)",
          ap[A] == ["a", "hh"] and ap2[A] == ["a", "hh"] and list(v2[A]["refused"]) == ["zz"])
    v, ap, _n = sync.decide([P(A, "a", now - 40 * D, now - 20 * D), P(A, "b", now - 8 * D, now - 2 * H)],
                            {"approved": {A: ["a", "b"]}}, set(), {}, {}, now)
    check("...no allow list while an approved PC is not in use (a new PC then takes its slot at the next sync)", A not in v)
    v, ap, _n = sync.decide([P(A, f"x{i:02d}", now - (90 - i) * D, now - H) for i in range(40)], {}, set(), {}, {}, now)
    check("a licence with 40 PCs: the 20 seen most recently are listed one by one, the allow list refuses the rest",
          len(v[A]["refused"]) == 20 and v[A]["allow"] == ["x00", "x01"])
    O = sync.mhash(L.OWNER)
    v, ap, _n = sync.decide([P(O, f"o{i}", now - (10 - i) * D, now - H) for i in range(4)], {"stops": {O: "x"}}, {O}, {}, {O: "gh"}, now)
    check("Papa Tahibou TALL's own addresses: never limited, never stopped", O not in v)

    def _lic2(member, lid, exp):
        body = _b64.urlsafe_b64encode(json.dumps({"member": member, "id": lid, "expires": exp, "issued": "2026-11-01"}).encode())
        return body.decode().rstrip("=") + ".sig"
    cds = {"live1": _lic2("a@x.com", "live1", "2026-12-30"), "ended": _lic2("a@x.com", "ended", "2026-10-01"),
           "rev": _lic2("a@x.com", "rev", "2026-12-30")}
    k = sync._keys(cds, {x: A for x in cds}, {"rev"}, dt.date(2026, 11, 9))
    check("keys: only licences still valid - never a revoked one or one that ended (the PC refuses those itself)", sorted(k) == ["live1"])
    open(sync.STATE, "w").write("{broken")
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            sync.main(["unstop", "jane@mail.com"])
        dmg = False
    except SystemExit:
        dmg = True
    check("a damaged state file is never read as empty (nothing decided)", dmg)

if sync is not None and hasattr(sync, "update_report"):
    print("the owner's sync: the 48-hour update rule report")
    sync.LIST_GATE = {"gate": "warn", "breaker": {"n": 2, "cap": 15}, "floor": None}
    t = time.time()
    recs = [{"member": "member:" + "a" * 24, "device": "d1", "upd": "stop", "ur": "conflict", "uf": ["a.py"], "ut": 0, "g": 1, "commit": "abc1234def56", "ng": 0, "v": 2},
            {"member": "member:" + "b" * 24, "device": "d2", "upd": "warned", "ur": "edits", "uf": ["a.py", "b.md"], "ut": int(t + 3600), "g": 1, "commit": "abc1234def56", "ng": 0, "v": 2},
            {"member": "member:" + "c" * 24, "device": "d3", "upd": "wouldstop", "ur": "auth", "uf": [], "ut": 0, "g": 1, "commit": "abc1234def56", "ng": 0, "v": 2},
            {"member": "member:" + "e" * 24, "device": "d4", "upd": "nogit", "ur": "", "uf": [], "ut": 0, "g": 1, "commit": "nogit", "ng": 5, "v": 2},
            {"member": "member:" + "f" * 24, "device": "d5", "upd": "", "ur": "", "uf": [], "ut": 0, "g": 0, "commit": "", "ng": 0, "v": 2}]
    out = io.StringIO()
    import contextlib as _cl
    with _cl.redirect_stdout(out):
        sync.update_report(recs, lambda m: m)
    o = out.getvalue()
    check("the report: STOPPED, STOPS SOON (DM them), WOULD STOP, NO GIT (had git), OLD CLIENT, the files that block most",
          all(x in o for x in ("STOPPED", "STOPS SOON", "WOULD STOP", "NO GIT", "had git before", "OLD CLIENT", "BLOCKING", "a.py (2 PCs)"))
          and "switch warn" in o)

print(f"\n{ok} ok, {bad} failed")
sys.exit(1 if bad else 0)
