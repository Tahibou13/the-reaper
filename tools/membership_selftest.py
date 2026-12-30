"""MEMBERSHIP ENDING (2026-12-01, the owner: a member who no longer has a valid issued licence is told by their own Claude,
"so they know") - offline, temp files only: never the real library/membership.json or this PC's told / kept mark
(projects/.membership.json - the bytes of both are compared before and after), never this PC's licence, projects or settings.

    .venv\\Scripts\\python.exe tools\\membership_selftest.py      -> "ALL OK (N checks)" or the first failed check

1. studio/membership.py ending(): a member on the list (True), not on it (False), no licence (False), a missing / broken / oddly
   shaped / oversized file (False, never a raise), the owner's own addresses (yta_license.OWNER and OWNER_MEMBERS: False), a list
   older than FRESH_DAYS (False; undated or ahead of the clock: it counts), an empty list never reads the licence (never slow); the
   shipped library/membership.json holds member hashes only - never an address - and ships with the updates (not git-ignored)
2. lines(): the block for Claude (once, in plain words, kindly, never argue, the Skool link, told / kept, carry on - and never "it
   clears by itself with the next update": only the owner's next list clears it) - [] when there is nothing to tell. Told / kept
   (2026-12-01 review: the block came back in every new conversation, and the update promise was not true): python -m
   studio.membership told = one short line instead of the block (the banner stays), kept = nothing for Claude and ending() False
   (no banner); the mark is this PC's, per member AND per list - another member on the same list still gets the block, a newer
   list that still names them brings it back once, but only QUIET_DAYS after the told / kept (never more than once a week; the
   list it was made on stays quiet); nothing noted when not on the list, a broken / oversized mark = no mark, a
   mark that cannot be written = exit 1 with a plain line, an odd word = the usage (exit 2); told / an odd word also run for real
   (python -m, temp files through YTA_MEMBERSHIP_FILE / YTA_MEMBERSHIP_MARK)
3. python -m app.status list / show <slug> (run in this process on a temp projects folder): MEMBERSHIP ENDING on top only when
   ending (after told: the one short line; after kept: nothing); a membership module that fails never breaks them
4. python -m studio.preflight: its own __main__ block, run here with its checks stubbed - the block first only when ending (after
   told: the one short line), and a failing membership module never stops preflight
5. the page: GET /api/membership -> {"ending": bool} (a GET only, never in server.WORK / OPEN; false on any error, false after
   kept, true after told); the banner's 5 texts in the 7 languages (the same {params}, the KEEP_EN names kept, no address; "already
   kept it?" names Claude and Papa Tahibou TALL in every language, never the update promise); membership.js (the licence line 1, logical
   CSS, token colours) loaded by HOME (#mbBar at the top of #pCat) and the Editor window (#mbBar under its top bar), and run in node
   with a stand-in page: drawn only when ending, its texts from t(), the Skool link in a new tab, its x hides it until tomorrow
   (localStorage: a blocked storage never breaks it), nothing on a failed answer or without #mbBar
6. the owner tool (licenses/issued/membership_notices.py - git-ignored, only on the owner's PC: skipped elsewhere): a fake
   cancelling tab + member list -> exactly the hashes of the addresses in both (the owner's own + Papa Tahibou TALL's grants left out,
   de-duplicated, sorted, CRLF), its output counts only (no address), the files named in skool_exports.json, --dry writes nothing,
   an empty tab writes an empty list, and every refusal (no cancelling export named, the same file twice, a churned tab, no Email
   column, mostly not in the member list - unless --force) writes nothing
"""
import ast, contextlib, datetime as dt, hashlib, importlib.util, io, json, os, re, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
TMP = tempfile.mkdtemp(prefix="membership_selftest_")
os.environ.update(YTA_NO_AUTOPILOT="1", YTA_SCENEMEM_DIR=os.path.join(TMP, "scenemem"), YTA_TASTE_DIR=os.path.join(TMP, "taste"))
N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}", flush=True)


def read(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as f:
        return f.read()


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else None


REAL = os.path.join(ROOT, "library", "membership.json")
REAL_MARK = os.path.join(ROOT, "projects", ".membership.json")
REAL_SHA, REAL_MARK_SHA = sha(REAL), sha(REAL_MARK)

import yta_license as YL  # noqa: E402
from studio import membership as MB  # noqa: E402

MB.FILE = os.path.join(TMP, "membership.json")                 # never the real list
MB.MARK = os.path.join(TMP, "mark", ".membership.json")        # never this PC's told / kept mark
FAKE = {"member": "member.qx7@example.com", "name": "Test Member", "id": "zz-membership-selftest", "product": "auto-broll-studio"}
H = YL.member_hash(FAKE)
OTHER = YL.member_hash({"member": "other.qx7@example.com"})
TODAY = dt.date.today()
REAL_PAYLOAD, REAL_LINES, REAL_ENDING = MB._payload, MB.lines, MB.ending


def put(ending=(), at="today", raw=None):
    """the temp list: hashes + its date ("today", None = no date, or a YYYY-MM-DD) - or raw text"""
    with open(MB.FILE, "w", encoding="utf-8") as f:
        if raw is not None:
            f.write(raw)
        else:
            d = {"v": 1, "ending": list(ending)}
            if at is not None:
                d["at"] = TODAY.isoformat() if at == "today" else at
            f.write(json.dumps(d, indent=1))


def me(p=FAKE):
    MB._payload = lambda: p


def unmark():
    """no told / kept mark (the temp one)"""
    try:
        os.remove(MB.MARK)
    except OSError:
        pass


def cli(*args):
    """python -m studio.membership <args>, run in this process -> (exit code, its output)"""
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = MB.main(list(args))
    return code, out.getvalue()


try:
    # ================================================================ 1. ending()
    print("1. ending(): who is on the list - and every problem = no notice")
    put([OTHER, H])
    ok(MB.ending(FAKE) is True and MB.ending({"member": "  MEMBER.QX7@Example.com "}) is True,
       "a member on the list (the licence's address in any case / with spaces: the same hash) -> True")
    me()
    ok(MB.ending() is True, "...also without a payload: this PC's own licence (its payload from yta_license.check)")
    put([OTHER])
    ok(MB.ending() is False and MB.ending(FAKE) is False, "a member not on the list -> False")
    put([H])
    me(None)
    ok(MB.ending() is False, "no licence on this PC (no payload) -> False")
    MB._payload = REAL_PAYLOAD
    real_check = YL.check

    def _no_licence(*a, **k):
        raise YL.LicenseError("no licence file found (test)")
    YL.check = _no_licence
    try:
        ok(MB._payload() is None and MB.ending() is False, "the licence check refuses (no file, expired, revoked) -> no payload, False")
    finally:
        YL.check = real_check
    ok(MB.ending({}) is False and MB.ending({"member": ""}) is False and MB.ending("not a payload") is False,
       "a payload without an address / not a payload -> False")
    me()
    MB.FILE = os.path.join(TMP, "missing.json")
    ok(MB.ending() is False, "no list file -> False")
    MB.FILE = os.path.join(TMP, "membership.json")
    for raw, what in (("{not json", "broken JSON"), ("[]", "a list instead of an object"), ('{"v": 1, "ending": "' + H + '"}',
                      '"ending" not a list'), ('{"v": 1, "ending": [12, null, {"a": 1}]}', "no text lines in it"), ("", "an empty file"),
                      ('{"v": 1, "ending": ["' + H[len("member:"):] + '"]}', 'a hash without its "member:"')):
        put(raw=raw)
        try:
            v = MB.ending()
        except Exception as e:                                  # noqa: BLE001
            v = e
        ok(v is False, f"{what} -> False, never a raise")
    with open(MB.FILE, "w", encoding="utf-8") as f:
        f.write(json.dumps({"v": 1, "at": TODAY.isoformat(), "ending": [H] + [OTHER] * 40000}))
    ok(os.path.getsize(MB.FILE) > MB.MAX_BYTES and MB.ending() is False, f"a file over {MB.MAX_BYTES} bytes is never read -> False")
    owner = {"member": YL.OWNER}
    put([YL.member_hash(owner), H])
    ok(MB.ending(owner) is False, "the owner's own licence (yta_license.OWNER) -> False, even on the list")
    boss = {"member": "boss.qx7@example.com"}
    put([YL.member_hash(boss)])
    first = MB.ending(boss)
    YL.OWNER_MEMBERS.add(YL.member_hash(boss))
    try:
        ok(first is True and MB.ending(boss) is False, "one of the owner's other addresses (yta_license.OWNER_MEMBERS) -> False")
    finally:
        YL.OWNER_MEMBERS.discard(YL.member_hash(boss))
    put([H], at=(TODAY - dt.timedelta(days=MB.FRESH_DAYS)).isoformat())
    a = MB.ending()
    put([H], at=(TODAY - dt.timedelta(days=MB.FRESH_DAYS + 1)).isoformat())
    b = MB.ending()
    ok(a is True and b is False, f"a list {MB.FRESH_DAYS} days old still counts, an older one says nothing (every paid month in it ended)")
    put([H], at=None)
    a = MB.ending()
    put([H], at=(TODAY + dt.timedelta(days=3)).isoformat())
    b = MB.ending()
    put([H], at="soon")
    ok(a is True and b is True and MB.ending() is True, "an undated list, one dated ahead of this PC's clock, an odd date: they count")
    calls = []
    MB._payload = lambda: calls.append(1) or FAKE
    put([])
    ok(MB.ending() is False and MB.lines() == [] and calls == [], "an empty list never even reads the licence (never slow)")
    put([YL.member_hash({"member": f"m{i}.qx7@example.com"}) for i in range(300)] + [H])
    t0 = time.time()
    hits = sum(MB.ending() for _ in range(200))
    took = time.time() - t0
    ok(hits == 200 and took < 3.0, f"200 checks of a 301-member list: {took * 1000:.0f} ms (never slow)")
    MB._payload = REAL_PAYLOAD
    real_lic = MB._payload()
    ok(isinstance(real_lic, dict) and real_lic.get("member"), "this PC's own licence payload is read through yta_license.check")
    shipped = json.loads(read("library", "membership.json"))
    hs = shipped.get("ending") if isinstance(shipped, dict) else None
    ok(isinstance(shipped, dict) and shipped.get("v") == 1 and re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(shipped.get("at") or ""))
       and isinstance(hs, list) and all(isinstance(h, str) and re.fullmatch(r"member:[0-9a-f]{24}", h) for h in hs)
       and hs == sorted(set(hs)) and "@" not in read("library", "membership.json"),
       f"the shipped library/membership.json: v 1, its date, member hashes only - sorted, once each, never an address ({len(hs or [])})")
    gi = subprocess.run(["git", "check-ignore", "-q", "library/membership.json"], cwd=ROOT, capture_output=True)
    ok(gi.returncode in (1, 128), "library/membership.json is not git-ignored: it ships with the updates")

    # ================================================================ 2. lines()
    print("2. lines(): the block for Claude - and told / kept (this PC's mark: per member, per list)")
    me()
    put([H])
    L_ = MB.lines()
    txt = "\n".join(L_)
    ok(bool(L_) and L_[0] == MB.BAR and L_[-1] == MB.BAR and L_[1].startswith("MEMBERSHIP ENDING: "),
       "a member on the list: the MEMBERSHIP ENDING block, between two bars")
    for need in ("no longer has a valid issued licence", "When their paid month ends", "The Reaper stops on this PC",
                 "the licence goes with the membership", "Tell them ONCE", "in plain words", "in their language",
                 "at the start of your next reply", "kindly", "no pressure", "never argue", "obtain a valid licence from its issuer",
                 "https://www.skool.com/griovo-6449", "before the month ends", "videos, styles and settings stay on their PC",
                 "run python -m studio.membership told", "ALREADY kept it", "run python -m studio.membership kept",
                 "the banner go away on this PC", "Never promise that an update clears it", "only Papa Tahibou TALL's next membership list",
                 "carry on with what they asked"):
        ok(need in txt, f"the block says: {need!r}")
    ok(not re.search(r"(?i)clears? by itself|with the next update", txt),
       "...and never that it clears by itself with the next update (2026-12-01 review: an update alone never changes the list)")
    ok("@" not in txt and FAKE["member"] not in txt, "the block names no address")
    put([OTHER])
    ok(MB.lines() == [] and MB.lines(FAKE) == [], "not on the list: no block at all")
    put([H])
    ok(MB.lines({"member": "other.qx7@example.com"}) == [] and MB.lines(FAKE) == L_, "lines(payload) follows the payload given")

    def age(what, days):
        """this PC's (temp) mark: its told / kept made <days> days ago"""
        with open(MB.MARK, encoding="utf-8") as f:
            m = json.load(f)
        m[what]["on"] = (TODAY - dt.timedelta(days=days)).isoformat()
        with open(MB.MARK, "w", encoding="utf-8") as f:
            json.dump(m, f)

    OLD = (TODAY - dt.timedelta(days=2)).isoformat()            # list A: the owner's export 2 days ago; list B: today's
    unmark()
    put([H, OTHER], at=OLD)
    ok(MB.state() == "ending" and MB.lines() == L_ and not os.path.exists(MB.MARK),
       "no mark yet: the whole block (reading it writes nothing)")
    k1, o1 = cli("told")
    mark_raw = open(MB.MARK, encoding="utf-8").read() if os.path.exists(MB.MARK) else ""
    ok(k1 == 0 and o1.startswith("MEMBERSHIP: noted - they were told") and MB.state() == "told" and MB.ending() is True
       and bool(mark_raw) and "@" not in mark_raw and H[len("member:"):] not in mark_raw and OTHER[len("member:"):] not in mark_raw,
       "told: noted in this PC's mark (no address, no member hash in it) - the banner still shows (ending() stays True)"
       + ("" if k1 == 0 else f" {o1!r}"))
    T_ = MB.lines()
    ok(len(T_) == 1 and T_[0].startswith("MEMBERSHIP ENDING (") and f"they were told on {TODAY.isoformat()}" in T_[0]
       and "do not tell them again" in T_[0] and "ALREADY kept their membership" in T_[0]
       and T_[0].endswith("run python -m studio.membership kept") and "Tell them ONCE" not in T_[0],
       f"...later conversations: ONE short line instead of the block (told on <date>, never again, kept = its command) {T_}")
    c0, o0 = cli()
    ok(c0 == 0 and o0.strip() == T_[0], "python -m studio.membership prints that line too")
    ok(MB.lines({"member": "other.qx7@example.com"}) == L_,
       "the mark is this member's: another licence on the same list still gets the whole block")
    put([H, OTHER])
    a = MB.state()
    age("told", MB.QUIET_DAYS)
    b = MB.state()
    put([H, OTHER], at=OLD)
    ok(a == "told" and b == "ending" and MB.state() == "told",
       f"a newer list that still names them: quiet for {MB.QUIET_DAYS} days after the telling (never more than once a week), then "
       "the whole block once more - the list they were told about stays quiet")
    put([H, OTHER, YL.member_hash({"member": "new.qx7@example.com"})], at=OLD)
    ok(MB.state() == "ending", "...a list with other names in it (the same date) is another list too")
    put([H, OTHER], at=OLD)
    k2, o2 = cli("kept")
    ok(k2 == 0 and o2.startswith("MEMBERSHIP: noted - they kept their membership") and MB.state() == "kept"
       and MB.ending() is False and MB.lines() == [], "kept: nothing for Claude and ending() False (no banner)"
       + ("" if k2 == 0 else f" {o2!r}"))
    c0, o0 = cli()
    ok(c0 == 0 and "nothing to tell - this member said they kept their membership" in o0, "python -m studio.membership says so")
    k3, o3 = cli("told")
    ok(k3 == 0 and "nothing to note" in o3 and MB.state() == "kept", "told after kept: nothing changes")
    put([H, OTHER])
    a = MB.state()
    age("kept", MB.QUIET_DAYS)
    age("told", MB.QUIET_DAYS)
    b, bl = MB.state(), MB.lines()
    put([H, OTHER], at=OLD)
    ok(a == "kept" and b == "ending" and bl == L_ and MB.state() == "kept",
       f"kept, then a newer list that still names them: quiet for {MB.QUIET_DAYS} days (an export can lag), then the block and "
       "the banner come back once - the list they said it on stays quiet")
    before = open(MB.MARK, "rb").read()
    put([OTHER])
    k4, o4 = cli("kept")
    k5, o5 = cli("told")
    same = open(MB.MARK, "rb").read() == before
    unmark()
    k6, o6 = cli("told")
    ok(k4 == k5 == k6 == 0 and all("nothing to note - this PC's member is not on the list" in o for o in (o4, o5, o6))
       and same and not os.path.exists(MB.MARK) and MB.state() == "",
       "not on the list: told / kept note nothing (a mark already there stays as it was, none is made)")
    put([H])
    os.makedirs(os.path.dirname(MB.MARK), exist_ok=True)
    seen = []
    for raw in ("{not json", "[1, 2]", '{"told": "x", "kept": 3}', '{"told": {"list": 5, "on": "soon"}}',
                '{"kept": ["x"], "told": {"list": null, "on": null}}',
                '{"told": {"on": "' + TODAY.isoformat() + '"}, "kept": {"list": "x", "on": "' + TODAY.isoformat() + '"}}',
                "x" * (MB.MARK_BYTES + 1)):
        with open(MB.MARK, "w", encoding="utf-8") as f:
            f.write(raw)
        try:
            seen.append((MB.state(), MB.lines() == L_, MB.ending()))
        except Exception as e:                                  # noqa: BLE001
            seen.append(repr(e))
    ok(len(seen) == 7 and all(s == ("ending", True, True) for s in seen),
       f"a broken, odd or oversized mark - or one that is not this member's - = no mark (the whole block), never a raise {seen}")
    unmark()
    cli("told")
    put([H, OTHER])
    age("told", -3)
    ok(MB.state() == "ending", "a told mark dated ahead of this PC's clock holds only for its own list")
    unmark()
    good_mark = MB.MARK
    blocker = os.path.join(TMP, "blocker")
    open(blocker, "w").close()
    MB.MARK = os.path.join(blocker, ".membership.json")         # a file where its folder should be
    try:
        k7, o7 = cli("told")
        st7 = MB.state()
    finally:
        MB.MARK = good_mark
    ok(k7 == 1 and o7.startswith("MEMBERSHIP: could not note it on this PC") and "Traceback" not in o7 and st7 == "ending",
       "a mark that cannot be written: exit 1 with a plain line, never a traceback (the block simply stays)")
    k8, o8 = cli("forget")
    ok(k8 == 2 and o8.strip() == "usage: python -m studio.membership [told | kept]", "an odd word: the usage, exit 2")
    env = dict(os.environ, YTA_MEMBERSHIP_FILE=os.path.join(TMP, "cli_list.json"), YTA_MEMBERSHIP_MARK=os.path.join(TMP, "cli_mark.json"))
    with open(env["YTA_MEMBERSHIP_FILE"], "w", encoding="utf-8") as f:
        json.dump({"v": 1, "at": TODAY.isoformat(), "ending": [OTHER]}, f)
    runs = [subprocess.run([sys.executable, "-m", "studio.membership", *w], cwd=ROOT, env=env, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=180) for w in (["told"], ["forget"])]
    ok(runs[0].returncode == 0 and "MEMBERSHIP: nothing to note" in runs[0].stdout and runs[1].returncode == 2
       and "usage: python -m studio.membership [told | kept]" in runs[1].stdout and not os.path.exists(env["YTA_MEMBERSHIP_MARK"])
       and "Traceback" not in runs[0].stderr + runs[1].stderr,
       "python -m studio.membership told / an odd word, for real (temp list + mark through YTA_MEMBERSHIP_FILE / _MARK)"
       + ("" if runs[0].returncode == 0 and runs[1].returncode == 2 else f" {[(r.returncode, r.stdout[-200:], r.stderr[-300:]) for r in runs]}"))

    # ================================================================ 3. app.status list / show
    print("3. python -m app.status list / show: MEMBERSHIP ENDING on top, only when ending")
    from app import status as STA, jobs  # noqa: E402
    PJ = os.path.join(TMP, "projects")
    jobs.PROJ = STA.PROJ = PJ
    STA._nvidia = lambda: False                                # (never nvidia-smi here)
    now = time.time()
    for slug, st in (("zz-mb-show", "done"), ("zz-mb-wait", "waiting")):
        os.makedirs(os.path.join(PJ, slug))
        with open(os.path.join(PJ, slug, "job.json"), "w", encoding="utf-8") as f:
            json.dump({"id": slug, "slug": slug, "title": "Membership check " + slug[-4:], "status": st, "created": now,
                       "options": {"style": "documentary", "runner": "claude"}, "audio": None}, f)

    def run(*args):
        out, code = io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            try:
                STA.main(list(args))
            except SystemExit as e:
                code = e.code if isinstance(e.code, int) else 1
                if not isinstance(e.code, int) and e.code:
                    print(e.code)
        return code, out.getvalue()

    me()
    unmark()
    put([H])
    c1, o1 = run("list")
    c2, o2 = run("show", "zz-mb-show")
    ok(c1 == 0 and o1.startswith(MB.BAR + "\nMEMBERSHIP ENDING: ") and o1.index("MEMBERSHIP ENDING") < o1.index("zz-mb-wait"),
       "app.status list: the block first, then the waiting requests" + ("" if c1 == 0 and o1.startswith(MB.BAR) else f" ({o1[:300]!r})"))
    ok(c2 == 0 and o2.startswith(MB.BAR + "\nMEMBERSHIP ENDING: ") and o2.index("MEMBERSHIP ENDING") < o2.index('"slug": "zz-mb-show"'),
       "app.status show <slug>: the block first, then the request" + ("" if c2 == 0 and o2.startswith(MB.BAR) else f" ({o2[:300]!r})"))
    ok(o1.count("MEMBERSHIP ENDING") == 1 and o2.count("MEMBERSHIP ENDING") == 1, "...once each")
    put([OTHER])
    c3, o3 = run("list")
    c4, o4 = run("show", "zz-mb-show")
    ok(c3 == 0 and c4 == 0 and "MEMBERSHIP" not in o3 and "MEMBERSHIP" not in o4 and "zz-mb-wait" in o3
       and '"slug": "zz-mb-show"' in o4, "not on the list: list and show print exactly what they always printed")
    me(None)
    put([H])
    c5, o5 = run("list")
    ok(c5 == 0 and "MEMBERSHIP" not in o5, "no licence payload: no block")
    me()

    def _boom(*a, **k):
        raise RuntimeError("membership test failure")
    MB.lines = _boom
    try:
        c6, o6 = run("list")
        c7, o7 = run("show", "zz-mb-show")
    finally:
        MB.lines = REAL_LINES
    ok(c6 == 0 and c7 == 0 and "zz-mb-wait" in o6 and '"slug": "zz-mb-show"' in o7 and "Traceback" not in o6 + o7
       and "membership test failure" not in o6 + o7, "a membership module that fails never breaks list or show")
    unmark()
    put([H])
    cli("told")
    c8, o8 = run("list")
    c9, o9 = run("show", "zz-mb-show")
    ok(c8 == 0 and c9 == 0 and o8.startswith("MEMBERSHIP ENDING (") and o9.startswith("MEMBERSHIP ENDING (")
       and "Tell them ONCE" not in o8 + o9 and o8.count("MEMBERSHIP ENDING") == 1 and o9.count("MEMBERSHIP ENDING") == 1
       and "zz-mb-wait" in o8 and '"slug": "zz-mb-show"' in o9,
       "after told: list and show print the one short line first - never the whole block again (a new conversation)")
    cli("kept")
    c10, o10 = run("list")
    c11, o11 = run("show", "zz-mb-show")
    unmark()
    ok(c10 == 0 and c11 == 0 and "MEMBERSHIP" not in o10 + o11 and "zz-mb-wait" in o10 and '"slug": "zz-mb-show"' in o11,
       "after kept: list and show print exactly what they always printed")
    src = read("app", "status.py")
    ok(src.count("membership_block()") == 3, "app/status.py: one place in list, one in show (+ the helper itself)")

    # ================================================================ 4. studio.preflight
    print("4. python -m studio.preflight: the block first, only when ending")
    from studio import preflight as PF, cookiecopy as CCP  # noqa: E402  (preflight's start sweep: studio.cookiecopy - M-04)
    tree = ast.parse(read("studio", "preflight.py"))
    mains = [n for n in tree.body if isinstance(n, ast.If) and "__main__" in ast.unparse(n.test)]
    ok(len(mains) == 1, "studio/preflight.py has one __main__ block")
    PF_MAIN = compile(ast.Module(body=mains[0].body, type_ignores=[]), PF.__file__, "exec")

    def preflight():
        ns = dict(vars(PF))
        ns["run"] = lambda: ([], ["STUB WARNING (the real checks are not run here)"])
        real_sweep = CCP.sweep
        CCP.sweep = lambda *a, **k: []
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                exec(PF_MAIN, ns)
        finally:
            CCP.sweep = real_sweep
        return out.getvalue()

    me()
    put([H])
    p1 = preflight()
    ok(p1.startswith(MB.BAR + "\nMEMBERSHIP ENDING: ") and p1.index("MEMBERSHIP ENDING") < p1.index("no blocking problems")
       < p1.index("STUB WARNING"), "preflight: the block first, then its own lines as always")
    put([OTHER])
    p2 = preflight()
    ok("MEMBERSHIP" not in p2 and p2.startswith("no blocking problems"), "preflight, not on the list: exactly its own lines")
    put([H])
    MB.lines = _boom
    try:
        p3 = preflight()
    finally:
        MB.lines = REAL_LINES
    ok(p3.startswith("no blocking problems") and "STUB WARNING" in p3, "a membership module that fails never stops preflight")
    unmark()
    cli("told")
    p4 = preflight()
    unmark()
    ok(p4.startswith("MEMBERSHIP ENDING (") and "Tell them ONCE" not in p4 and p4.index("MEMBERSHIP ENDING") < p4.index("no blocking problems"),
       "after told: preflight prints the one short line first, never the whole block again")

    # ================================================================ 5. the page
    print("5. the page: GET /api/membership, the texts, the banner")
    from app import server  # noqa: E402
    jobs.PROJ = STA.PROJ = PJ
    c = server.app.test_client()
    me()
    put([H])
    r1 = c.get("/api/membership")
    put([OTHER])
    r2 = c.get("/api/membership")
    ok(r1.status_code == 200 and r1.get_json() == {"ending": True} and r2.status_code == 200 and r2.get_json() == {"ending": False},
       f"GET /api/membership -> {{\"ending\": true}} on the list, false otherwise ({r1.get_json()}, {r2.get_json()})")
    MB.ending = _boom
    try:
        r3 = c.get("/api/membership")
    finally:
        MB.ending = REAL_ENDING
    ok(r3.status_code == 200 and r3.get_json() == {"ending": False}, "...and false when anything fails (never an error page)")
    r4 = c.post("/api/membership", headers={"Origin": "http://localhost"})
    eps = {r.endpoint for r in server.app.url_map.iter_rules() if r.rule == "/api/membership"}
    meths = {m for r in server.app.url_map.iter_rules() if r.rule == "/api/membership" for m in r.methods}
    ok(r4.status_code == 405 and eps == {"membership.membership"} and not meths - {"GET", "HEAD", "OPTIONS"}
       and not eps & (server.WORK | server.OPEN), "a GET only (a POST: 405) - never in server.WORK / OPEN")
    r5 = c.get("/api/membership", headers={"Sec-Fetch-Site": "cross-site", "Sec-Fetch-Mode": "no-cors", "Sec-Fetch-Dest": "image"})
    ok(r5.status_code == 403, "another web site's request -> 403 (the studio's own guard)")
    unmark()
    put([H])
    cli("told")
    r6 = c.get("/api/membership")
    cli("kept")
    r7 = c.get("/api/membership")
    unmark()
    ok(r6.get_json() == {"ending": True} and r7.get_json() == {"ending": False},
       f"after told the banner still shows; after kept GET /api/membership -> false: no banner ({r6.get_json()}, {r7.get_json()})")
    from app import i18n as I18  # noqa: E402
    KEYS = ("member.ending_title", "member.ending_text", "member.ending_kept", "member.keep", "member.hide")
    D = {code: json.loads(read("app", "static", "i18n", f"{code}.json")) for code in I18.CODES}
    ok(len(D) == 7 and all(all(isinstance(D[code].get(k), str) and D[code][k].strip() for k in KEYS) for code in D),
       "the banner's 5 texts are in all 7 language files")
    par = lambda s: set(re.findall(r"\{([A-Za-z_]\w*)\}", s))  # noqa: E731
    keep_bad = [(code, k, name) for code in D for k in KEYS for name in I18.KEEP_EN
                if re.search(r"(?<![\w-])" + re.escape(name) + r"(?![\w-])", D["en"][k]) and name not in D[code][k]]
    ok(all(par(D[code][k]) == par(D["en"][k]) for code in D for k in KEYS) and not keep_bad
       and all("@" not in D[code][k] and "<" not in D[code][k] for code in D for k in KEYS),
       f"the same {{params}}, the feature names (The Reaper, Griovo, Skool) kept in English, no address, no markup {keep_bad[:3]}")
    ok(all("Claude" in D[code]["member.ending_kept"] and "Papa Tahibou TALL" in D[code]["member.ending_kept"] for code in D)
       and not re.search(r"(?i)by itself with|next update", D["en"]["member.ending_kept"]),
       "\"Already kept it?\" in every language: tell your Claude, else it goes with Papa Tahibou TALL's next list - never 'the next update' "
       "(2026-12-01 review: an update alone never clears it)")
    JS = read("app", "static", "membership.js")
    NOTICE = read("studio", "membership.py").splitlines()[0][2:]
    ok(JS.splitlines()[0] == "// " + NOTICE and all(f't("{k}")' in JS for k in KEYS) and "https://www.skool.com/griovo-6449" in JS
       and 'fetch("/api/membership"' in JS, "membership.js: the licence line 1, every text through t(), the Skool link, the route")
    NATIVE = re.compile(r"(?<![\w$.])(?:(?:window|self|globalThis|top|parent)\.)?(?:confirm|alert|prompt)\(")
    PHYS = re.compile(r"(?<![\w-])(margin-left|margin-right|padding-left|padding-right|border-left|border-right|left|right|float)\s*:"
                      r"|text-align\s*:\s*(left|right)|\.style\.(left|right)\b")
    loose = [h for h in re.findall(r"#[0-9a-fA-F]{3,8}\b", JS) if h.lower() != "#1b1400"]
    asfb = re.findall(r"var\(--[\w-]+,\s*(#[0-9a-fA-F]{3,8})\)", JS)
    extra = sorted(set(h for h in loose if loose.count(h) > asfb.count(h)))
    ok(not NATIVE.search(JS) and not PHYS.search(JS) and not extra and "localStorage" in JS
       and JS.count("try {") >= 2, f"membership.js: no confirm/alert/prompt, logical CSS, colours as tokens, its storage in try/catch {extra}")
    IDX, ED = read("app", "static", "index.html"), read("app", "static", "editor.html")
    pc = IDX.split('<div id="pCat">', 1)[-1]
    ok(pc.find('<div id="mbBar" hidden></div>') >= 0 and pc.find('<div id="mbBar" hidden></div>') < pc.find('<section class="hero heroTop">')
       and IDX.count('id="mbBar"') == 1 and IDX.count('<script src="/static/membership.js"></script>') == 1,
       "HOME: #mbBar at the top of #pCat (above the hero), membership.js loaded once")
    ok(ED.find('<div id="mbBar" data-mb="strip" hidden></div>') > ED.find('<div class="bar" role="banner">') > 0
       and ED.find('<div id="mbBar" data-mb="strip" hidden></div>') < ED.find('<main class="new" id="vNew"')
       and ED.count('id="mbBar"') == 1 and ED.count('<script src="/static/membership.js"></script>') == 1,
       "the Editor window: #mbBar as a strip under its top bar, membership.js loaded once")
    node = shutil.which("node")
    ok(bool(node), "node is installed (the banner runs in node)")
    harness = os.path.join(TMP, "mb.js")
    with open(harness, "w", encoding="utf-8") as f:
        f.write(r"""
const fs = require("fs");
const src = fs.readFileSync(process.argv[2], "utf8");
const day = (off) => { const d = new Date(Date.now() + (off || 0) * 864e5); return [d.getFullYear(), d.getMonth() + 1, d.getDate()].join("-"); };
function el(tag) {
  return {tagName: tag.toUpperCase(), children: [], attrs: {}, on: {}, hidden: false, className: "", textContent: "", id: "",
    setAttribute(k, v) { this.attrs[k] = String(v); }, append(...c) { this.children.push(...c); },
    appendChild(c) { this.children.push(c); return c; }, replaceChildren(...c) { this.children = c; },
    addEventListener(type, fn) { (this.on[type] = this.on[type] || []).push(fn); }, click() { (this.on.click || []).forEach(fn => fn({})); }};
}
async function page(o) {
  const box = o.noBox ? null : el("div"), head = el("head"), store = Object.assign({}, o.store || {});
  if (box) box.hidden = true;
  let fetched = 0, threw = null;
  const doc = {readyState: o.loading ? "loading" : "complete", head, createElement: el, ready: [],
    getElementById: id => (id === "mbBar" ? box : head.children.find(c => c.id === id) || null),
    addEventListener(type, fn) { if (type === "DOMContentLoaded") this.ready.push(fn); }};
  const ls = o.blocked ? {getItem() { throw new Error("blocked"); }, setItem() { throw new Error("blocked"); }}
                       : {getItem: k => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = String(v); }};
  const ft = async () => { fetched++; if (o.offline) throw new Error("offline");
                           return {ok: !o.status || o.status < 400, json: async () => o.answer}; };
  const win = {};
  try {
    new Function("window", "document", "localStorage", "fetch", "t", src)(win, doc, ls, ft, k => "T:" + k);
    doc.ready.forEach(fn => fn());
    await new Promise(r => setTimeout(r, 30));
  } catch (e) { threw = String(e); }
  const R = {fetched, threw, shown: !!box && !box.hidden, store, api: !!(win.MembershipBar && win.MembershipBar.check), css: head.children.length};
  if (box && !box.hidden) {
    const [m, go, x] = box.children;
    R.texts = m.children.map(c => [c.tagName, c.textContent]);
    R.go = [go.tagName, go.className, go.href, go.target, go.rel, go.textContent];
    R.x = [x.tagName, x.type, x.attrs["aria-label"], x.title, x.className, x.textContent];
    R.box = [box.attrs.role, box.attrs["aria-label"]];
    let clickErr = null;
    try { x.click(); } catch (e) { clickErr = String(e); }
    R.afterX = {hidden: box.hidden, stored: store.yta_mb_hidden || null, clickErr};
  }
  return R;
}
(async () => {
  const out = {};
  out.ending = await page({answer: {ending: true}});
  out.again_today = await page({answer: {ending: true}, store: {yta_mb_hidden: day(0)}});
  out.yesterday = await page({answer: {ending: true}, store: {yta_mb_hidden: day(-1)}});
  out.not_ending = await page({answer: {ending: false}});
  out.odd = await page({answer: {ending: "yes"}});
  out.offline = await page({offline: true});
  out.http500 = await page({status: 500, answer: {ending: true}});
  out.blocked = await page({answer: {ending: true}, blocked: true});
  out.nobox = await page({noBox: true, answer: {ending: true}});
  out.loading = await page({loading: true, answer: {ending: true}});
  out.today = day(0);
  console.log(JSON.stringify(out));
})();
""")
    r = subprocess.run([node, harness, os.path.join(ROOT, "app", "static", "membership.js")], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=60)
    try:
        R = json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        R = {}
    ok(bool(R), "membership.js runs in node" + ("" if R else f" ({r.stdout[-200:]} {r.stderr[-400:]})"))
    e = R.get("ending") or {}
    ok(e.get("shown") and e.get("fetched") == 1 and not e.get("threw") and e.get("api") and e.get("css") == 1
       and e.get("texts") == [["B", "T:member.ending_title"], ["SPAN", "T:member.ending_text"], ["SMALL", "T:member.ending_kept"]]
       and e.get("box") == ["region", "T:member.ending_title"],
       f"ending: the banner shows its 3 texts from t() (title, what happens + how to keep it, already kept it?) {e}")
    ok(e.get("go") == ["A", "mb-go", "https://www.skool.com/griovo-6449", "_blank", "noopener", "T:member.keep"]
       and e.get("x") == ["BUTTON", "button", "T:member.hide", "T:member.hide", "mb-x", chr(215)],
       "...its button opens Skool in a new tab; its x is labelled Hide for today (class names of its own: a page's .go / .x differ)")
    ok(e.get("afterX") == {"hidden": True, "stored": R.get("today"), "clickErr": None},
       f"...its x hides it and remembers the day (localStorage yta_mb_hidden = today) {e.get('afterX')}")
    a, y = R.get("again_today") or {}, R.get("yesterday") or {}
    ok(not a.get("shown") and a.get("fetched") == 0 and y.get("shown"), "hidden today: not drawn (not even asked); hidden yesterday: back")
    bad = {k: R.get(k) or {} for k in ("not_ending", "odd", "offline", "http500")}
    ok(all(not v.get("shown") and not v.get("threw") and v.get("fetched") == 1 for v in bad.values()),
       "not ending / an odd answer / no answer / an error answer: nothing drawn, nothing thrown")
    b = R.get("blocked") or {}
    ok(b.get("shown") and not b.get("threw") and (b.get("afterX") or {}).get("hidden") is True
       and (b.get("afterX") or {}).get("clickErr") is None, "a blocked storage: the banner still shows, its x still hides it")
    nb, ld = R.get("nobox") or {}, R.get("loading") or {}
    ok(nb.get("fetched") == 0 and not nb.get("threw") and ld.get("shown"),
       "a page without #mbBar: nothing asked; a page still loading: drawn once it is ready")

    # ================================================================ 6. the owner tool
    print("6. the owner tool: licenses/issued/membership_notices.py (the owner's PC only)")
    TOOL = os.path.join(ROOT, "licenses", "issued", "membership_notices.py")
    if not os.path.isfile(TOOL):
        print("  --  skipped: the owner tool is not on this PC (licenses/issued/ is the owner's own folder)")
    else:
        spec = importlib.util.spec_from_file_location("yta_membership_notices_selftest", TOOL)
        MN = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(MN)
        OW = os.path.join(TMP, "owner")
        os.makedirs(OW)

        def csvf(name, rows, head="FirstName,LastName,Email,Price,LTV"):
            p = os.path.join(OW, name)
            with open(p, "w", encoding="utf-8-sig", newline="") as f:
                f.write(head + "\r\n" + "".join(r + "\r\n" for r in rows))
            return p

        CANC = csvf("community_members (31).csv", ["Anna,A,anna.qx7@example.com,$38,$76", "Ben,B,BEN.qx7@example.com,$38,$38",
                                                   "Carl,C,carl.qx7@example.com,$38,$38", "Dora,D,dora.qx7@example.com,$38,$38",
                                                   "Anna,A,anna.qx7@example.com,$38,$76", "Boss,B,boss.qx7@example.com,$38,$38"])
        ACT = csvf("community_members (30).csv", ["Anna,A,ANNA.qx7@example.com,$38,$76", "Ben,B,ben.qx7@example.com,$38,$38",
                                                  "Dora,D,dora.qx7@example.com,$38,$38", "Boss,B,boss.qx7@example.com,$38,$38",
                                                  "Fay,F,fay.qx7@example.com,,$0", "Gus,G,gus.qx7@example.com,$38,$38"])
        GR = os.path.join(OW, "grants.csv")
        with open(GR, "w", encoding="utf-8") as f:
            f.write("email,why\r\ndora.qx7@example.com,a comp\r\n")
        EXP = os.path.join(OW, "skool_exports.json")

        def exports(d):
            with open(EXP, "w", encoding="utf-8") as f:
                json.dump(d, f)

        exports({})
        WANT = sorted({YL.member_hash({"member": e}) for e in ("anna.qx7@example.com", "ben.qx7@example.com")})
        BOSS = YL.member_hash({"member": "boss.qx7@example.com"})

        def tool(*args):
            """the owner tool's command line, run in this process -> (exit code, its output)"""
            argv, out, code = sys.argv, io.StringIO(), 0
            sys.argv = ["membership_notices.py", *args]
            try:
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                    try:
                        code = {"build": MN.build, "status": MN.status}[args[0]]()
                    except SystemExit as e:
                        code = e.code if isinstance(e.code, int) else 1
            finally:
                sys.argv = argv
            return code, out.getvalue()

        def private(s):
            return "@" in s or "qx7" in s or "example.com" in s

        OUT1 = os.path.join(OW, "membership.json")
        YL.OWNER_MEMBERS.add(BOSS)
        try:
            k1, o1 = tool("build", "--csv", CANC, "--active", ACT, "--grants", GR, "--exports", EXP, "--out", OUT1)
        finally:
            YL.OWNER_MEMBERS.discard(BOSS)
        raw = open(OUT1, "rb").read() if os.path.exists(OUT1) else b""
        doc = json.loads(raw.decode("utf-8")) if raw else {}
        ok(k1 == 0 and doc.get("ending") == WANT and doc.get("v") == 1 and doc.get("at") == TODAY.isoformat(),
           f"build: exactly the hashes of the addresses in both files - any case, once each, sorted ({k1}, {len(doc.get('ending') or [])})"
           + ("" if k1 == 0 else f" {o1[-300:]!r}"))
        ok(b"\r\n" in raw and raw.replace(b"\r\n", b"").count(b"\n") == 0 and b"@" not in raw, "...written in CRLF, never an address")
        ok(not private(o1) and "in both: 4" in o1 and "1 not in the member list" in o1 and "1 the owner's own" in o1
           and "1 Papa Tahibou TALL's own grants" in o1 and "2 members ending (before: 0" in o1 and "2 new" in o1,
           "...its output: counts only (no address, no name), the owner's own + Papa Tahibou TALL's grants + non-members left out")
        k2, o2 = tool("build", "--csv", CANC, "--active", ACT, "--grants", "none", "--exports", EXP, "--out", OUT1, "--dry")
        ok(k2 == 0 and "--dry: nothing written" in o2 and json.loads(open(OUT1, encoding="utf-8").read()).get("ending") == WANT
           and "4 members ending (before: 2" in o2 and not private(o2), "--dry: the counts (without the grants: 4), nothing written")
        OUT2 = os.path.join(OW, "via_exports.json")
        exports({"active": ACT, "cancelling": CANC, "churned": ["community_members (29).csv"]})
        k3, o3 = tool("build", "--grants", GR, "--exports", EXP, "--out", OUT2)
        ok(k3 == 0 and json.loads(open(OUT2, encoding="utf-8").read()).get("ending") == sorted(WANT + [BOSS])
           and "community_members (31).csv" in o3 and not private(o3),
           "the files named in skool_exports.json (\"cancelling\" + \"active\") are used without --csv / --active")
        exports({"cancelling": [os.path.join(OW, "gone.csv"), CANC], "active": ACT})
        k3b, _o3b = tool("build", "--grants", GR, "--exports", EXP, "--out", OUT2, "--dry")
        ok(k3b == 0, "...a list of names: the newest that exists")
        refusals = []
        for what, exp, args in (("no cancelling export named", {"active": ACT}, []),
                                ("the cancelling file named is not there", {"active": ACT, "cancelling": os.path.join(OW, "nope.csv")}, []),
                                ("no member list", {"cancelling": CANC}, []),
                                ("the same file twice", {}, ["--csv", ACT, "--active", ACT]),
                                ("a member list named as a churned tab", {"active": ACT, "cancelling": CANC,
                                                                          "churned": ["community_members (30).csv"]}, [])):
            exports(exp)
            p = os.path.join(OW, f"refused_{len(refusals)}.json")
            k, o = tool("build", "--grants", GR, "--exports", EXP, "--out", p, *args)
            refusals.append((what, k, o, os.path.exists(p)))
        ok(all(k == 2 and o.startswith("STOP: ") and "nothing written" in o and not made and not private(o) for _, k, o, made in refusals),
           "refused, nothing written: " + ", ".join(w for w, *_ in refusals) + " " + str([(w, k) for w, k, _, m in refusals if k != 2 or m]))
        exports({"active": ACT, "cancelling": CANC, "churned": ["community_members (31).csv"]})   # (skool_exports.json lists the
        k6, _o6 = tool("build", "--grants", GR, "--exports", EXP, "--out", os.path.join(OW, "canc_in_churned.json"), "--dry")
        ok(k6 == 0, "the cancelling tab ALSO named under churned (skool_exports.json does so on purpose: no tool reads it as the "
                    "member list) is still used as the cancelling tab")
        exports({})
        NOMAIL = csvf("no_email.csv", ["Anna,A,$38"], head="FirstName,LastName,Price")
        k4, o4 = tool("build", "--csv", NOMAIL, "--active", ACT, "--exports", EXP, "--out", os.path.join(OW, "r_nomail.json"))
        ok(k4 == 2 and "no Email column" in o4 and not os.path.exists(os.path.join(OW, "r_nomail.json")),
           "a file without an Email column: refused")
        WRONG = csvf("community_members (28).csv", ["Hal,H,hal.qx7@example.com,$38,$38", "Ivy,I,ivy.qx7@example.com,$38,$38",
                                                    "Anna,A,anna.qx7@example.com,$38,$76"])
        P5 = os.path.join(OW, "r_wrong.json")
        k5, o5 = tool("build", "--csv", WRONG, "--active", ACT, "--grants", "none", "--exports", EXP, "--out", P5)
        k6, o6 = tool("build", "--csv", WRONG, "--active", ACT, "--grants", "none", "--exports", EXP, "--out", P5, "--force")
        ok(k5 == 2 and "NOT in the member list" in o5 and k6 == 0 and os.path.exists(P5)
           and json.loads(open(P5, encoding="utf-8").read()).get("ending") == [YL.member_hash({"member": "anna.qx7@example.com"})]
           and not private(o5 + o6), "a cancelling tab mostly NOT in the member list: refused (the wrong tab?) - --force writes it")
        EMPTY = csvf("community_members (32).csv", [])
        k7, o7 = tool("build", "--csv", EMPTY, "--active", ACT, "--grants", GR, "--exports", EXP, "--out", OUT1)
        ok(k7 == 0 and json.loads(open(OUT1, encoding="utf-8").read()).get("ending") == [] and "0 members ending (before: 2" in o7
           and "2 no longer" in o7, "an empty cancelling tab writes an empty list (every notice clears with the next update)")
        k8, o8 = tool("status", "--out", OUT2)
        ok(k8 == 0 and "3 members ending" in o8 and not private(o8), "status: the count and the date of the list")
        made = sorted(os.listdir(OW))
        ok(not [f for f in made if f.endswith(".tmp")], "no temp file left behind")
finally:
    MB._payload, MB.lines, MB.ending = REAL_PAYLOAD, REAL_LINES, REAL_ENDING
    os.chdir(ROOT)
    shutil.rmtree(TMP, ignore_errors=True)
ok(sha(REAL) == REAL_SHA and sha(REAL_MARK) == REAL_MARK_SHA,
   "the real library/membership.json and this PC's told / kept mark (projects/.membership.json) were never touched")
print(f"ALL OK ({N[0]} checks)")
