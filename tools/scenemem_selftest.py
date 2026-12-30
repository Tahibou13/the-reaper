"""RI3 M1 - the local scene memory (studio/scenemem.py): the switch (the member's off and an unreadable switch file always win), the
baseline + later state per video under a private key, the diff (kept / replaced / removed; a failed draw, a shot gone and a stale
note never counted; a single done all kept), the sweep EXACTLY ONCE (a stop between its two writes too), canary words / numbers /
places / slugs / days / the plan's nonce never on disk, M1a's v1 ledger migrated (closed, never counted; kept while a key cannot be
made), off = nothing read or written, the told line once (threads too), damaged files set aside never overwritten, a malformed
entry never stops the sweep, pruning, the caps, forget. Everything in a temp folder (YTA_SCENEMEM_DIR) with a fixed test salt -
never this PC's own memory or salt; no render, no network.

  .venv\\Scripts\\python.exe tools\\scenemem_selftest.py      -> "ALL OK (N checks)"
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, hashlib, io, json, os, re, shutil, sys, tempfile, threading, time

TMP = tempfile.mkdtemp(prefix="scenemem_selftest_")
MEM = os.path.join(TMP, "mem")
ENV0 = {k: os.environ.get(k) for k in ("YTA_SCENEMEM_DIR", "YTA_SCENEMEM", "YTA_APP_RUNS_PIPELINE", "YTA_SMARTLIB_DIR",
                                  "YTA_AUTOPILOT_DIR")}
os.environ["YTA_SCENEMEM_DIR"] = MEM
os.environ["YTA_SMARTLIB_DIR"] = os.path.join(TMP, "smart")   # (M1-2a: the niches a member named - never this PC's)
os.environ["YTA_AUTOPILOT_DIR"] = os.path.join(TMP, "autopilot")   # (M1-2a: an Autopilot run's files - never this PC's)
os.environ.pop("YTA_SCENEMEM", None)
os.environ.pop("YTA_APP_RUNS_PIPELINE", None)
from studio import scenemem as SM, scenes as SC, jsonio, flags, bugreport  # noqa: E402
PROJ0, SM.PROJ = SM.PROJ, os.path.join(TMP, "projects")   # (forget removes the projects' frozen planner lines: this test's own only)
SM.SHARE_UNLOCKED = False                # (the memory's own tests run with SHARING locked: tools/shapeshare_selftest.py tests sharing and
#                                           pins the shipped switch)

SALT0 = SC._salt
SC._salt = lambda: "0123456789abcdef0123456789abcdef"   # (a fixed test salt: this PC's own salt.txt is never read or made)
N = {"ok": 0, "bad": 0}
S1, S2, S3, S4 = ("number|stat|centre|count|still|footage", "number|stat|split|pop|pan|stage", "quote|quote|band|wipe|still|footage",
                  "number|gauge|centre|rise|still|stage")
SCN = {"type": "reaper_scene"}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


def proj(name, shots, drawn, nonce, dur=200.0, extra=None):
    d = os.path.join(TMP, "projects", name)
    os.makedirs(d, exist_ok=True)
    json.dump(dict({"shots": shots, "plan_nonce": nonce}, **(extra or {})), open(os.path.join(d, "plan.json"), "w", encoding="utf-8"))
    json.dump({"v": 1, "nonce": nonce, "shots": drawn}, open(os.path.join(d, SC.DRAWN), "w", encoding="utf-8"))
    json.dump({"words": [{"w": w, "s": i * 0.4} for i, w in enumerate((extra or {}).get("say", "").split())], "duration": dur},
              open(os.path.join(d, "words.json"), "w", encoding="utf-8"))
    return d


def job(name, **kw):
    return dict({"options": {}, "video": f"projects/{name}/out/{name}.mp4"}, **kw)


def quiet(fn, *a):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a)


def memhash():
    h = hashlib.sha256()
    for r, _, fs in sorted(os.walk(MEM)) if os.path.isdir(MEM) else []:
        for f in sorted(fs):
            h.update(f.encode())
            h.update(open(os.path.join(r, f), "rb").read())
    return h.hexdigest()


def rd(name):
    p = os.path.join(MEM, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def wr(name, obj):
    os.makedirs(MEM, exist_ok=True)
    with open(os.path.join(MEM, name), "w", encoding="utf-8") as fh:
        fh.write(obj if isinstance(obj, str) else json.dumps(obj))


try:
    print("1. the switch: the member's off and an unreadable switch file always win; else the environment; else on by default")
    os.environ["YTA_SCENEMEM"] = "0"
    e0 = SM.on()
    os.environ["YTA_SCENEMEM"] = "yes"
    e1 = SM.on()
    os.environ.pop("YTA_SCENEMEM", None)
    d0 = SM.on()
    quiet(SM.main, ["off"])
    s0 = SM.on()
    os.environ["YTA_SCENEMEM"] = "1"
    s0e = SM.on()
    os.environ.pop("YTA_SCENEMEM", None)
    quiet(SM.main, ["on"])
    s1 = SM.on()
    wr(SM.STATE, "{not json")
    os.environ["YTA_SCENEMEM"] = "1"
    bad = SM.on()
    os.environ.pop("YTA_SCENEMEM", None)
    os.remove(os.path.join(MEM, SM.STATE))
    ok(e0 is False and e1 is True and d0 is True and s0 is False and s0e is False and s1 is True and bad is False
       and flags.SCENEMEM_DEFAULT is True,
       f"YTA_SCENEMEM=0 off / yes on; no switch file: on (the owner's decision 1); `scenemem off` stays off even with "
       f"YTA_SCENEMEM=1; an unreadable switch file: OFF (fail closed) ({[e0, e1, d0, s0, s0e, s1, bad]})")

    print("2. a video's baseline, its later state, the diff and the sweep - exactly once")
    N1 = "1" * 16
    shots1 = [{"id": i, "template": dict(SCN)} for i in range(1, 8)]
    drawn1 = {"1": {"kind": "numbers", "shape": S1}, "2": {"kind": "numbers", "shape": S1}, "3": {"kind": "numbers", "shape": S2},
              "4": {"kind": "numbers", "shape": S2}, "5": {"kind": "quotes", "shape": S3}, "7": {"kind": "numbers", "shape": S4}}
    d1 = proj("_v1", shots1, drawn1, N1)                   # (6: its draw failed - no baseline shot)
    ra = SC.ledger_done("_v1", job("_v1"), root=d1)
    va = list(rd(SM.PENDING).get("videos", {}).values())
    shots1b = [{"id": 1}, {"id": 2, "template": {"type": "ab_x"}}, {"id": 3, "template": dict(SCN)}, {"id": 4, "template": dict(SCN)},
               {"id": 6, "template": dict(SCN)}, {"id": 7}]
    proj("_v1", shots1b, {"3": {"kind": "numbers", "shape": S4}, "4": {"kind": "numbers", "shape": S2},
                          "7": {"kind": "numbers", "shape": S4}}, N1)   # (7: a STALE note - the plan holds no scene there any more)
    rb = SC.ledger_done("_v1", job("_v1"), root=d1)
    n0 = SM.sweep()
    t25 = time.time() + 25 * 3600
    n1 = SM.sweep(now=t25)
    c1 = SM.counts()
    n2 = SM.sweep(now=t25 + 3600)
    c2 = SM.counts()
    rc = SC.ledger_done("_v1", job("_v1"), root=d1)
    cells = c1["weeks"].get(SM._week(t25), {})
    ok(ra == "" and len(va) == 1 and sorted(va[0]["base"]) == ["1", "2", "3", "4", "5", "7"] and va[0]["cur"] is None
       and set(va[0]) == {"t", "topic", "base", "cur"} and rb == ""
       and n0 == 0 and n1 == 1 and n2 == 0 and c1 == c2 and rc == "already counted"
       and cells == {f"other|numbers|{S1}": {"kept": 0, "replaced": 1, "removed": 1},
                     f"other|numbers|{S2}": {"kept": 1, "replaced": 1, "removed": 0},
                     f"other|numbers|{S4}": {"kept": 0, "replaced": 0, "removed": 1}}
       and not rd(SM.PENDING).get("videos"),
       f"the first done is the BASELINE (a failed draw is none); a later done: scene removed = removed (also under a stale note), a "
       f"shipped animation in its place or another shape = replaced, the same shape = kept, a shot gone from the plan = not counted; "
       f"finalized once after 24 h idle, a second sweep and a late done change nothing ({cells})")

    print("3. a stop between the sweep's two writes; a single done")
    N2 = "2" * 16
    d2 = proj("_v2", [{"id": 1, "template": dict(SCN)}, {"id": 2, "template": dict(SCN)}],
              {"1": {"kind": "quotes", "shape": S3}, "2": {"kind": "quotes", "shape": S3}}, N2)
    r2 = SC.ledger_done("_v2", job("_v2"), root=d2)
    w0 = jsonio.write_json

    def w_stop(p, obj, *a, **k):
        if os.path.basename(p) == SM.PENDING:
            raise OSError("a stop (test)")
        return w0(p, obj, *a, **k)
    jsonio.write_json = w_stop
    try:
        n_stop = SM.sweep(now=t25 + 7200)
    finally:
        jsonio.write_json = w0
    c3 = SM.counts()
    left = len(rd(SM.PENDING).get("videos", {}))
    n3 = SM.sweep(now=t25 + 7300)
    c4 = SM.counts()
    k1 = (c3["weeks"].get(SM._week(t25 + 7200)) or {}).get(f"other|quotes|{S3}", {}).get("kept")
    ok(r2 == "" and n_stop == 0 and left == 1 and n3 == 1 and c3 == c4 and k1 == 2 and not rd(SM.PENDING).get("videos"),
       f"a stop after the counts' write (the sweep never raises into a done): the next sweep finds the video's tombstone and only "
       f"drops it - counted once; a video with one done counts as kept (both its scenes) ({k1})")

    print("4. canary: never a word, number, place, title, slug, day or the plan's nonce on disk")
    N3 = "3" * 16
    d3 = proj("_canary_halcyon", [{"id": 7, "template": dict(SCN)}], {"7": {"kind": "numbers", "shape": S1}}, N3,
              extra={"subject": "Halcyon 8.45 Bahamas Nordhavn", "say": "the Halcyon sold for 8.45 million off the Bahamas"})
    rx = SC.ledger_done("_canary_halcyon", job("_canary_halcyon", title="Halcyon 8.45"), root=d3)
    SM.sweep(now=t25 + 9000)
    blob = "".join(open(os.path.join(r, f), encoding="utf-8", errors="replace").read() for r, _, fs in os.walk(MEM) for f in fs)
    ok(rx == "" and blob and not any(w in blob for w in ("Halcyon", "8.45", "Bahamas", "Nordhavn", "_canary", "halcyon", N1, N2, N3))
       and not re.search(r"\d{4}-\d{2}-\d{2}", blob),
       "the memory's files hold no word, number, place, title, slug, day or plan nonce - private keys, enums, weeks and integers")

    print("5. M1a's v1 ledger: closed, never counted, removed - kept while no key can be made")
    N4, N5 = "4" * 16, "5" * 16
    v1 = (json.dumps({"v": 1, "nonce": N4, "day": "2026-11-24", "topic": "other", "scenes": [{"kind": "numbers", "shape": S1}]})
          + "\n{broken\n" + json.dumps({"v": 1, "nonce": N5, "day": "2026-11-24", "topic": "other", "scenes": []}) + "\n")
    wr(SM.OLD_LEDGER, v1)
    keep_salt = SC._salt
    SC._salt = lambda: "no-salt"
    try:
        SM.sweep()
        kept_nosalt = os.path.exists(os.path.join(MEM, SM.OLD_LEDGER))
    finally:
        SC._salt = keep_salt
    before = SM.counts()["weeks"]
    SM.sweep()
    after = SM.counts()
    d4 = proj("_v4", [{"id": 1, "template": dict(SCN)}], {"1": {"kind": "numbers", "shape": S1}}, N4)
    r4 = SC.ledger_done("_v4", job("_v4"), root=d4)
    ok(kept_nosalt and not os.path.exists(os.path.join(MEM, SM.OLD_LEDGER)) and after["weeks"] == before
       and SM._key(N4) in after["closed"] and SM._key(N5) in after["closed"] and r4 == "already counted",
       "the v1 ledger (a nonce in clear, a day, a sequence): kept while no private key can be made; then its videos closed under "
       "their keys, never counted, the file gone; a later done of one: already counted")

    print("6. off: nothing read, written or counted - the told line never")
    os.environ["YTA_SCENEMEM"] = "0"
    h0, cb = memhash(), SM.counts()
    N6 = "6" * 16
    d6 = proj("_v6", [{"id": 1, "template": dict(SCN)}], {}, N6)
    os.remove(os.path.join(d6, SC.DRAWN))
    SC.drawn_write(d6 + "_p1", [1], [{"id": 1, "kind": "numbers", "shape": S1}], N6)
    r6 = SC.ledger_done("_v6", job("_v6"), root=d6)
    n6 = SM.sweep(now=t25 + 99999)
    t6 = SM.done_line({})
    h1 = memhash()
    os.environ.pop("YTA_SCENEMEM", None)
    ok(h0 == h1 and r6 == "memory off" and n6 == 0 and t6 == "" and not os.path.exists(os.path.join(d6, SC.DRAWN))
       and cb == {"v": 2, "weeks": {}, "closed": {}},
       "off: the memory's folder untouched, no scenes_drawn.json, no record, no sweep, no told line, nothing read back")

    print("7. the told line: once - never for an Autopilot video or an app's run; eight dones at once tell once")
    st0 = rd(SM.STATE)
    st0.pop("told", None)
    wr(SM.STATE, st0)
    ta = SM.done_line({"options": {"autopilot": True}})
    os.environ["YTA_APP_RUNS_PIPELINE"] = "1"
    tb = SM.done_line({})
    os.environ.pop("YTA_APP_RUNS_PIPELINE", None)
    told = []
    ths = [threading.Thread(target=lambda: told.append(SM.done_line({}))) for _ in range(8)]
    for th in ths:
        th.start()
    for th in ths:
        th.join()
    ok(ta == "" and tb == "" and told.count(SM.TELL) == 1 and told.count("") == 7 and rd(SM.STATE).get("told") is True
       and SM.done_line({}) == "",
       f"the member is told once (its mark in the switch file) - never through an Autopilot video or an app's run; eight dones at "
       f"once: one line ({told.count(SM.TELL)})")

    print("8. damaged files are set aside, never overwritten blind; a malformed entry never stops the sweep; pruning; the cap")
    wr(SM.COUNTS, "{garbage counts")
    wr(SM.PENDING, "{garbage pending")
    N7 = "7" * 16
    d7 = proj("_v7", [{"id": 1, "template": dict(SCN)}], {"1": {"kind": "numbers", "shape": S1}}, N7)
    r7 = SC.ledger_done("_v7", job("_v7"), root=d7)
    n7 = SM.sweep()
    bad_p = open(os.path.join(MEM, SM.PENDING + ".bad"), encoding="utf-8").read() if os.path.exists(os.path.join(MEM, SM.PENDING + ".bad")) else ""
    bad_c = open(os.path.join(MEM, SM.COUNTS + ".bad"), encoding="utf-8").read() if os.path.exists(os.path.join(MEM, SM.COUNTS + ".bad")) else ""
    ok(r7 == "" and n7 == 0 and bad_p == "{garbage pending" and bad_c == "{garbage counts"
       and list(rd(SM.PENDING).get("videos", {})) == [SM._key(N7)],
       "a damaged pending / counts file is set aside as .bad (its bytes kept) and the memory goes on - never overwritten blind")
    pd8 = rd(SM.PENDING)
    pd8["videos"]["a" * 16] = {"t": "abc", "topic": "other", "base": {"1": ["numbers", S1]}, "cur": None}
    pd8["videos"]["b" * 16] = {"t": 0, "topic": "other", "base": ["bad"], "cur": None}
    wr(SM.PENDING, pd8)
    n8 = SM.sweep(now=t25 + 20000)
    ok(n8 == 1 and SM._key(N7) in SM.counts()["closed"],
       "a malformed pending entry (a time that is no number, a baseline that is no map) is dropped alone - the sweep finalizes the rest")
    old = time.time() - 40 * 7 * 86400
    wk_old, wk_older = SM._week(old), SM._week(time.time() - 70 * 7 * 86400)
    c9 = rd(SM.COUNTS)
    c9["weeks"][wk_old] = {f"other|numbers|{S1}": {"kept": 1, "replaced": 0, "removed": 0}}
    c9["weeks"]["2026-W00"] = {f"other|numbers|{S1}": {"kept": 1, "replaced": 0, "removed": 0}}
    c9["closed"]["c" * 16] = wk_older
    wr(SM.COUNTS, c9)
    SM.sweep()
    c10 = rd(SM.COUNTS)
    ok(wk_old not in c10.get("weeks", {}) and "2026-W00" not in c10.get("weeks", {}) and "c" * 16 not in c10.get("closed", {}),
       "pruning is written even when nothing is due: weeks past 26 and tombstones past 52 go; a week that does not exist (W00) too")
    keep_max = SM.MAX_PENDING
    SM.MAX_PENDING = 0
    try:
        N8 = "8" * 16
        d8 = proj("_v8", [{"id": 1, "template": dict(SCN)}], {"1": {"kind": "numbers", "shape": S1}}, N8)
        r8 = SC.ledger_done("_v8", job("_v8"), root=d8)
    finally:
        SM.MAX_PENDING = keep_max
    ok(r8.startswith("the memory is full"), f"a full memory records no new video ({r8})")

    print("9. a done and a sweep at once")
    N9 = "9" * 16
    d9 = proj("_v9", [{"id": 1, "template": dict(SCN)}], {"1": {"kind": "numbers", "shape": S2}}, N9)
    errs, res9 = [], []

    def a9():
        try:
            res9.append(SC.ledger_done("_v9", job("_v9"), root=d9))
        except Exception as e:                           # noqa: BLE001
            errs.append(repr(e))

    def b9():
        try:
            SM.sweep()
        except Exception as e:                           # noqa: BLE001
            errs.append(repr(e))
    ths = [threading.Thread(target=f) for f in (a9, b9, b9)]
    for th in ths:
        th.start()
    for th in ths:
        th.join()
    ok(not errs and res9 == [""] and SM._key(N9) in rd(SM.PENDING).get("videos", {}),
       f"a done and two sweeps at once: no error, the video waits to be counted ({errs[:1]})")

    print("10. after_done: a done with no scene touches nothing; the member is told with the first video the memory records")
    shutil.rmtree(MEM, ignore_errors=True)
    calls = []
    keep_s = SC._salt
    SC._salt = lambda: calls.append(1) or "0123456789abcdef0123456789abcdef"
    try:
        dA = proj("_vA", [{"id": 1}, {"id": 2, "template": {"type": "ab_x"}}], {}, "a" * 16)
        os.remove(os.path.join(dA, SC.DRAWN))
        la = SM.after_done("_vA", job("_vA"), root=dA)
        absent, n_salt = not os.path.exists(MEM), len(calls)
        dB = proj("_vB", [{"id": 1, "template": dict(SCN)}], {"1": {"kind": "numbers", "shape": S1}}, "b" * 16)
        os.environ["YTA_SCENEMEM"] = "0"                 # (M1-1d) off: nothing - no folder, no salt read, no line
        try:
            l_off = SM.after_done("_vB", job("_vB"), root=dB)
        finally:
            os.environ.pop("YTA_SCENEMEM", None)
        off_ok = l_off == [] and not os.path.exists(MEM) and len(calls) == 0
        wr(SM.STATE, "{not json")                        # an unreadable switch file: off (fail closed) - nothing written, nothing spent
        h0 = memhash()
        l_bad = SM.after_done("_vB", job("_vB"), root=dB)
        bad_ok = l_bad == [] and memhash() == h0 and len(calls) == 0
        shutil.rmtree(MEM, ignore_errors=True)
        r_nz = SM.record(json.load(open(os.path.join(dB, "plan.json"), encoding="utf-8")),
                         json.load(open(os.path.join(dB, SC.DRAWN), encoding="utf-8")), "zz")   # no plan nonce: no key, no salt read
        nz_ok = r_nz != "" and SM._key("zz") is None and len(calls) == 0 and not os.path.exists(MEM)
        dC = proj("_vC", [{"id": 1, "template": dict(SCN)}], {"1": {"kind": "numbers", "shape": S2}}, "c" * 16)
        r_c = SC.ledger_done("_vC", job("_vC"), root=dC) # (a video recorded with no told line yet: pending.json now exists)
        dX = proj("_vX", [{"id": 1, "template": dict(SCN)}], {}, "d" * 16)   # (its scene planned, never drawn: "x")
        l_x = SM.after_done("_vX", job("_vX"), root=dX)
        x_ok = (r_c == "" and l_x == [] and not rd(SM.STATE).get("told")
                and SM._key("d" * 16) not in rd(SM.PENDING).get("videos", {}))
        lsm = SM.after_done("_vB", job("_vB", options={"autopilot": True}), root=dB)
        lb = SM.after_done("_vB", job("_vB"), root=dB)
        lb2 = SM.after_done("_vB", job("_vB"), root=dB)
        proj("_vB", [{"id": 1}], {}, "b" * 16)           # (its scene removed: no scene drawn now, the video waits)
        lb3 = SM.after_done("_vB", job("_vB"), root=dB)
        cur3 = (rd(SM.PENDING).get("videos", {}).get(SM._key("b" * 16)) or {}).get("cur")
    finally:
        SC._salt = keep_s
    ok(la == [] and absent and n_salt == 0 and lsm == [] and lb == [SM.TELL] and lb2 == [],
       f"a done with no scene: no folder, no salt read, no line; an Autopilot video records nothing and tells nothing; the first video "
       f"the memory records tells the member once ({[la, absent, n_salt, lsm, lb[:1] and 'TELL', lb2]})")
    ok(off_ok and bad_ok and nz_ok, f"off, an unreadable switch file, no plan nonce: nothing written, the salt never read, no line "
                                    f"({[off_ok, bad_ok, nz_ok, r_nz]})")
    ok(x_ok, f"a video planned but not drawn while another waits: not recorded, no line, the told line not spent ({[r_c, l_x]})")
    ok(lb3 == [] and cur3 == {"1": ["n"]}, f"a waiting video whose scene was removed: its later state is still noted ({[lb3, cur3]})")

    print("11. a hand-edited counts file never feeds anything; forget; the bug report never takes the folder; status")
    dmg = {"weeks": {"2026-W48": {"other|numbers|Halcyon 8.45": {"kept": 9, "replaced": 0, "removed": 0},
                                  f"other|numbers|{S1}": {"kept": -1, "replaced": 0, "removed": 0},
                                  f"other|numbers|{S2}": {"kept": 3, "replaced": 1, "removed": 0},
                                  f"cars|numbers|{S2}": {"kept": True, "replaced": 0, "removed": 0},
                                  f"other|numbers|{S4}": {"kept": "3", "replaced": 0, "removed": 0}},
                     "2026-W99": {f"other|numbers|{S2}": {"kept": 1, "replaced": 0, "removed": 0}},
                     "٢٠٢٦-W48": {f"other|numbers|{S2}": {"kept": 1, "replaced": 0, "removed": 0}}},
           "closed": {"zz": "2026-W48", "a" * 16: "2026-W48", "b" * 16: "soon"}}
    cl = SM.clean_counts(dmg)
    ok(cl == {"v": 2, "weeks": {"2026-W48": {f"other|numbers|{S2}": {"kept": 3, "replaced": 1, "removed": 0}}},
              "closed": {"a" * 16: "2026-W48"}},
       f"a counts file read back: only cells from their own lists with three integers, real ISO weeks (no W99, no non-ASCII digits), "
       f"tombstones of their own form ({cl})")
    wr("x.tmp", "left")
    fz11 = os.path.join(TMP, "projects", "_fz11", SM.LINE_FILE)   # (a video's frozen planner lines - in this test's own projects)
    os.makedirs(os.path.dirname(fz11), exist_ok=True)
    with open(fz11, "w", encoding="utf-8") as fh:
        fh.write('{"v": 1, "lines": []}')
    quiet(SM.main, ["forget"])
    ok(not os.path.exists(fz11) and SM.PROJ == os.path.join(TMP, "projects"),
       "forget: the frozen planner lines go from THIS test's projects folder - this PC's real projects are never touched")
    ok(not any(os.path.exists(os.path.join(MEM, f)) for f in (SM.PENDING, SM.COUNTS, SM.PENDING + ".bad", SM.COUNTS + ".bad", "x.tmp"))
       and rd(SM.STATE).get("told") is True and any(d.rstrip("/") == "library/scenemem" for d in bugreport.NEVER_DIRS),
       "forget: what was recorded goes (set-aside and temp files too; the switch stays); the bug report never takes library/scenemem")
    st = quiet(SM.status)
    os.environ["YTA_SCENEMEM"] = "weird value"
    st2 = quiet(SM.status)
    os.environ.pop("YTA_SCENEMEM", None)
    ok(isinstance(st, list) and st and st[0].startswith("scene memory: ON") and "weird" not in "".join(st2),
       f"status in plain lines, never echoing the environment's text ({st[:1]}, {st2[:1]})")
    print("12. the topic: the niche the member named, as one enum - never its words, never a channel's name (M1-2a)")
    shutil.rmtree(MEM, ignore_errors=True)
    from studio import smartlib as SL12, topics as TP12
    SL12.set_niche(["t9v"], "Nordhavn trawlers")         # (a past video the member named - in this test's own smart folder)
    tps = []
    for i, (sl12, opts, want) in enumerate((("_t0", {"niche": "Nordhavn trawlers"}, "ships"),
                                             ("_t1", {"niche": "Zorblax Halcyon Quentin"}, "other"), ("_t2", {}, "other"),
                                             ("_t3", {"channel": "Plane crash stories"}, "other"),
                                             ("_t4", {"niche": "superyacht billionaire toys"}, "other"), ("t9v", {}, "ships"))):
        nc12 = f"{i + 1:x}" * 16
        d12 = proj(sl12, [{"id": 1, "template": dict(SCN)}], {"1": {"kind": "numbers", "shape": S1}}, nc12)
        r12 = SC.ledger_done(sl12, job(sl12, options=opts), root=d12)
        tps.append((r12, (rd(SM.PENDING).get("videos", {}).get(SM._key(nc12)) or {}).get("topic"), want))
    calls12, keep12 = [], SM.topic_for
    SM.topic_for = lambda *a: calls12.append(1) or keep12(*a)
    try:
        r12b = SC.ledger_done("_t0", job("_t0", options={"niche": "Nordhavn trawlers"}), root=os.path.join(TMP, "projects", "_t0"))
    finally:
        SM.topic_for = keep12
    ok(all(r == "" and t == w for r, t, w in tps) and r12b == "" and calls12 == [],
       f"each video's topic: the niche the member named - its request's or a past video's - as one enum; a channel's name is never "
       f"read; the niche read at the video's first done only ({tps}, {calls12})")
    SM.sweep(now=time.time() + 2 * SM.IDLE_S)
    cells12 = [c for w in (rd(SM.COUNTS).get("weeks") or {}).values() for c in w]
    raw = "".join(open(os.path.join(r, f), encoding="utf-8", errors="replace").read() for r, _, fs in os.walk(MEM) for f in fs).lower()
    leak12 = [w for w in ("nordhavn", "trawler", "zorblax", "halcyon", "quentin", "plane", "crash", "stories", "superyacht",
                          "billionaire", "toys", "t9v") if w in raw]
    ok(any(c.startswith("ships|") for c in cells12) and not leak12 and SM.clean_counts(rd(SM.COUNTS)) == rd(SM.COUNTS),
       f"counted: a ships cell - and the niche's words are on disk nowhere, waiting or counted ({leak12})")
    ok(SM.topic_for("_none", None) == "other" and SM.topic_for("_none", {"options": "junk"}) == "other"
       and SM.topic_for("_none", {"options": {"niche": ["x"]}}) in TP12.KEYS
       and SM.topic_for("_none", {"options": {"autopilot": "r1", "niche": "Nordhavn trawlers"}}) == "other",
       "a job of no form: a topic or other, never raises; an Autopilot job: other (its channel's files never read)")
except Exception as e:                                       # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the selftest itself: {type(e).__name__}: {e}")
finally:
    SC._salt = SALT0
    SM.PROJ = PROJ0
    for k, v in ENV0.items():
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{'ALL OK' if not N['bad'] else 'FAILED: ' + str(N['bad']) + ' of ' + str(N['ok'] + N['bad'])} ({N['ok'] + N['bad']} checks)")
sys.exit(1 if N["bad"] else 0)
