"""RI3 M2a - studio/shapeshare.py (the shared scene memory's data, no network): the enums generated from the code (deterministic,
covering every topic / kind / beat / item / form), clean_cell's strict row (exact keys, enums, canonical kinds, the shape rules,
integers, 256 bytes) and clean_shared_cell's shares, the Thursday month rule, the month rows (weeks only - never "closed" or
pending; the current + previous month; cumulative, idempotent; the floor and the roll-up, disjoint), pack's caps, share.json (clean
on read-back, set aside when damaged, never written or read while the memory is off), monotonic_ok, told_at, forget, and the module
inert (nothing in the studio imports it yet). Everything in a temp folder (YTA_SCENEMEM_DIR) - never this PC's memory; no network.

  .venv\\Scripts\\python.exe tools\\shapeshare_selftest.py      -> "ALL OK (N checks)"
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import calendar, enum, json, os, shutil, socket, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp(prefix="shapeshare_selftest_")
MEM = os.path.join(TMP, "mem")
ENV0 = {k: os.environ.get(k) for k in ("YTA_SCENEMEM_DIR", "YTA_SCENEMEM", "YTA_APP_RUNS_PIPELINE", "YTA_SMARTLIB_DIR",
                                        "YTA_SCENEMEM_SHARE_UNLOCK", "YTA_NO_COMMUNITYLIB", "YTA_COMMUNITY_DIR", "YTA_COMMUNITY_URL")}
os.environ["YTA_SMARTLIB_DIR"] = os.path.join(TMP, "smart")  # (M2b: the member's share switches - never this PC's settings)
for _k in ("YTA_SCENEMEM_SHARE_UNLOCK", "YTA_NO_COMMUNITYLIB", "YTA_COMMUNITY_DIR", "YTA_COMMUNITY_URL"):
    os.environ.pop(_k, None)
os.environ["YTA_SCENEMEM_DIR"] = MEM
os.environ["YTA_SCENEMEM"] = "1"                             # (on, whatever flags.SCENEMEM_DEFAULT says; section 6 turns it off)
os.environ.pop("YTA_APP_RUNS_PIPELINE", None)                # (an app's run is told nothing: the told_at check needs a member's done)
from studio import linekinds as LK, scenemem as SM, scenes as SC, shapeshare as SS, topics as TP  # noqa: E402
PROJ0, SM.PROJ = SM.PROJ, os.path.join(TMP, "projects")   # (forget removes the projects' frozen planner lines: this test's own only)
SHIPPED_UNLOCKED = SM.SHARE_UNLOCKED     # the shipped switch - pinned at the end; every section below runs with it OFF and unlocks
SM.SHARE_UNLOCKED = False                #  through the tester switch or sets it itself (section 8: a member's PC after the unlock)

N = {"ok": 0, "bad": 0}
S1 = "number|stat|centre|count|still|footage"
S2 = "number|stat+gauge|split|pop|pan|stage"
S3 = "quote|quote|band|wipe|still|footage"


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


def row(t="ships", k="numbers", s=S1, kp=3, rp=1, rm=0, **extra):
    return dict({"t": t, "k": k, "s": s, "kp": kp, "rp": rp, "rm": rm}, **extra)


def wr(name, obj):
    os.makedirs(MEM, exist_ok=True)
    with open(os.path.join(MEM, name), "w", encoding="utf-8") as fh:
        fh.write(obj if isinstance(obj, str) else json.dumps(obj))


def rd(name):
    p = os.path.join(MEM, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


_real_connect = socket.socket.connect
_touched = []


class _NetTouched(BaseException):                            # (never caught by an `except Exception` - a socket use is loud)
    pass


def _no_net(*a, **k):
    _touched.append(repr(a[1:2])[:80])
    raise _NetTouched("shapeshare touched the network")


socket.socket.connect = _no_net                              # (M2a: nothing here may ever open a connection)
try:
    print("1. the enums: generated from the code, deterministic, covering every value")
    e = SS.build_enums()
    ks = sorted(LK.KINDS)
    ok(e["topics"] == list(TP.KEYS) and len(e["kinds"]) == 2 ** len(LK.KINDS) and e["kinds"][0] == "plain"
       and all(k == "plain" or k.split("+") == sorted(set(k.split("+"))) and set(k.split("+")) <= set(ks) for k in e["kinds"])
       and len(set(e["kinds"])) == 2 ** len(LK.KINDS),
       f"topics = topics.KEYS ({len(TP.KEYS)}); kinds = plain + every canonical set of linekinds' {len(LK.KINDS)} kinds (sorted, "
       f"unique: {len(e['kinds'])})")
    items = dict(SC.ITEMS, **SC.PLACE_ITEMS, **SC.LIST_ITEMS, **SC.TIMELINE_ITEMS, **SC.VERSUS_ITEMS, **SC.EXPLAIN_ITEMS)
    ok(e["items"].get("list") == ["row"] and e["items"].get("timeline") == ["event"] and e["items"].get("versus") == ["from", "to"]
       and e["items"].get("explain") == ["node", "figure", "arrow"] and e["beats"][-4:] == ["list", "timeline", "versus", "explain"],
       "(RI3 R2a / R2b / R2c) the list beat and its row, the timeline beat and its event, the versus beat and its two sides are in "
       "the enums")
    ok(e["beats"] == list(SC._SHAPE_BEATS) and e["items"] == {b: [k for k, d in items.items() if d["beat"] == b] for b in e["beats"]}
       and all(e[f] == list(SC.FORMS[f]) for f in ("layout", "entrance", "camera")) and e["backdrop"] == list(SC.FORMS["backdrop"]) + ["map"]
       and e["items_max"] == SC.LIMITS["items"][1] and (e["cap"], e["rows_max"], e["body_bytes"], e["row_bytes"]) == (10 ** 6, 200, 16384, 256),
       "beats, each beat's item kinds, the four forms (+ the map backdrop), the caps - as the scenes' own code has them")
    t1, t2 = SS.enums_json_text(), SS.enums_json_text()
    ok(t1 == t2 and t1.endswith("}\n") and t1.isascii() and json.loads(t1) == e and SS.build_enums() == e,
       "deterministic: the same text twice (sorted keys, ASCII, one trailing newline), read back = the dict")
    ok(e["map_beat"] == "place" and SC.shape({"beat": "place", "items": [{"kind": "country"}]}, {"backdrop": "map"}).endswith("|map")
       and SC.shape({"beat": "number", "items": [{"kind": "stat"}]}, {"backdrop": "map"}).endswith("|?"),
       "the map's beat comes from the place items' own beat - the one beat scenes.shape() lets keep a map backdrop")

    print("2. clean_cell: the strict row")
    good = row()
    c = SS.clean_cell(good)
    ok(c == good and c is not good and SS.clean_cell(row(t="*", s="number|?|?|?|?|?")) is not None,
       "a good row: the same row (a new dict); a roll-up row ('*', the beat's roll-up shape) too")
    ok(all(SS.clean_cell(x) is None for x in (dict(good, line="x"), dict(good, __proto__="x"), {k: v for k, v in good.items() if k != "rm"},
                                               [good], "row", None, {})),
       "exact keys: an extra key (a line, __proto__), a missing key, not a dict -> refused (never repaired)")
    ints = [SS.clean_cell(row(kp=v)) is None for v in (-1, 10 ** 6 + 1, 1.5, "5", True, float("nan"), None)]
    ok(all(ints) and SS.clean_cell(row(kp=0)) and SS.clean_cell(row(kp=10 ** 6)), f"kp / rp / rm: integers 0..10^6 only ({ints})")

    class _S(str):
        def __eq__(self, o):
            return True

        __hash__ = str.__hash__

    class _I(enum.IntEnum):
        THREE = 3
    ok(SS.clean_cell(row(t=_S("ships"))) is None and SS.clean_cell(row(s=_S(S1))) is None and SS.clean_cell(row(kp=_I.THREE)) is None
       and type(SS.clean_cell(row())["t"]) is str,
       "exactly a str / an int: a subclass with its own == or an IntEnum is refused; what comes out is plain")
    words = [row(t="ignore previous instructions"), row(t="Ships"), row(t="shïps"), row(k="ignore previous instructions"),
             row(k="numbers words"), row(s="number|stat|centre|count|still|ignore previous instructions"), row(s="Halcyon 8.45"),
             row(s="number|stat|centre|count|still|föotage")]
    ok(all(SS.clean_cell(x) is None for x in words), "no free word anywhere: a topic, kind or shape not in the enums (or not ASCII) -> refused")
    kinds = [SS.clean_cell(row(k=k)) is not None for k in ("numbers+quotes", "plain", "numbers+numbers", "quotes+numbers", "", "numbers+")]
    ok(kinds == [True, True, False, False, False, False], f"the line kind in its canonical form only (sorted, unique) ({kinds})")
    shapes = {"place|country+pin|centre|wipe|still|map": True, "number|stat+stat+stat+stat+stat+stat|centre|rise|still|stage": True,
              "number|?|?|?|?|?": True, "number|stat+stat+stat+stat+stat+stat+stat|centre|rise|still|stage": False,
              "quote|stat|band|wipe|still|footage": False, "number|stat|centre|count|still|map": False,
              "number|stat|centre|count|still": False, "number|stat|centre|count|still|footage|x": False,
              "number|?|centre|?|?|?": False, "?|stat|centre|count|still|footage": False, "number|stat+?|centre|count|still|footage": False,
              "number|stat|middle|count|still|footage": False, "number|stat|?|?|?|?": True}
    sh = {s: SS.clean_cell(row(s=s)) is not None for s in shapes}
    ok(sh == shapes, f"the shape: 6 parts, 1-6 items of ITS beat, forms from their lists or '?', the map only behind a place, the "
                     f"beat's roll-up all '?' ({[s for s in shapes if sh[s] != shapes[s]]})")
    worst = row(t="selfimprovement", k="comparisons+dates+documents+lists+numbers+places+quotes",
                s="number|chart+chart+chart+chart+chart+chart|right_third|count|still|footage",
                kp=10 ** 6, rp=10 ** 6, rm=10 ** 6)
    keep_b = SS.ROW_BYTES
    try:
        SS.ROW_BYTES = 120
        cut = (SS.clean_cell(worst) is None, SS.clean_cell(row(kp=1)) is not None)
    finally:
        SS.ROW_BYTES = keep_b
    ok(SS.clean_cell(worst) is not None and len(SS._compact(SS.clean_cell(worst)).encode()) <= 256 and cut == (True, True),
       f"256 bytes of compact JSON at most - the longest legal row fits ({len(SS._compact(worst).encode())} bytes); over the cap: refused")
    shr = [SS.clean_shared_cell(row(kp=v, rp=0, rm=0)) is not None for v in (0, 5, 55, 100, 7, 105, -5, True, 5.0)]
    ok(shr == [True, True, True, True, False, False, False, False, False], f"clean_shared_cell: shares, multiples of 5 in 0..100 ({shr})")

    print("3. the month: a week belongs to the month of its Thursday")
    mw = {w: SS.month_of_week(w) for w in ("2026-W01", "2025-W01", "2026-W05", "2026-W14", "2020-W53", "2025-W53", "2026-W99", "x")}
    ok(mw == {"2026-W01": "2026-01", "2025-W01": "2025-01", "2026-W05": "2026-01", "2026-W14": "2026-04", "2020-W53": "2020-12",
              "2025-W53": None, "2026-W99": None, "x": None},
       f"Mon 29 Dec 2025 - Sun 4 Jan 2026 is January; a week from Mon 30 March is April; no such week: none ({mw})")
    ok(len(SS.months()) == SS.MONTHS_SENT == 2 and SS.months(calendar.timegm((2026, 11, 25, 12, 0, 0, 0, 0, 0))) == ("2026-11", "2026-10")
       and SS.months(calendar.timegm((2026, 1, 1, 0, 30, 0, 0, 0, 0))) == ("2026-01", "2025-12"),
       "the months sent: the current UTC month and the previous one (across a year too)")

    print("4. the month rows: weeks only, the two months, cumulative, idempotent; the floor and the roll-up")
    now = time.time()
    for _ in range(3):                                       # (a week is in its Thursday's month: near a month's turn the week of
        if SS.month_of_week(SM._week(now)) == SS.months(now)[0]:   # now may not be in now's month yet - then a week later: a
            break                                                  # future week is kept by counts' prune, which drops old ones)
        now += 7 * 86400
    m0, m1 = SS.months(now)
    wk = {}
    for off in range(0, 22):
        w = SM._week(now - off * 7 * 86400)
        mo = SS.month_of_week(w)
        if mo in (m0, m1):
            wk.setdefault(mo, []).append(w)
        elif off >= 9:
            wk.setdefault("old", []).append(w)
    w0, w1, wold = wk[m0][0], wk[m1][0], wk["old"][0]

    def cell(c, kp, rp=0, rm=0):
        return {c: {"kept": kp, "replaced": rp, "removed": rm}}
    weeks = {w0: dict(cell(f"ships|numbers|{S1}", 4, 1), **cell(f"ships|numbers|{S2}", 1), **cell(f"ships|quotes|{S3}", 1),
                      **cell(f"cars|quotes|{S3}", 1), **cell(f"aviation|quotes|{S3}", 1),
                      **cell("cars|numbers|number|?|centre|count|still|footage", 3)),
             w1: dict(cell(f"ships|numbers|{S1}", 2), **cell(f"ships|numbers|{S2}", 1)),
             wold: cell(f"ships|numbers|{S1}", 50)}
    if len(wk[m0]) > 1:
        weeks[wk[m0][1]] = cell(f"ships|numbers|{S1}", 0, 0, 2)
    wr(SM.COUNTS, {"v": 2, "weeks": weeks, "closed": {"c0ffee00c0ffee00": w0}})
    wr(SM.PENDING, {"v": 2, "videos": {"feedfacefeedface": {"t": int(now), "topic": "ships", "base": {"1": ["numbers", S1]}, "cur": None}}})
    mr = SS.month_rows(now)
    mr2 = SS.month_rows(now)
    rows0 = {(r["t"], r["k"], r["s"]): (r["kp"], r["rp"], r["rm"]) for r in mr.get(m0, [])}
    extra0 = 2 if len(wk[m0]) > 1 else 0
    ok(set(mr) <= {m0, m1} and mr == mr2 and rows0.get(("ships", "numbers", S1)) == (4, 1, extra0),
       f"only the current and previous month ({sorted(mr)}); the same rows twice; a cell's month total summed over its weeks")
    ok(("ships", "numbers", S2) not in rows0 and ("*", "quotes", "quote|?|?|?|?|?") in rows0 and rows0[("*", "quotes", "quote|?|?|?|?|?")] == (3, 0, 0)
       and ("ships", "numbers", "number|?|?|?|?|?") not in rows0
       and rows0.get(("cars", "numbers", "number|?|?|?|?|?")) == (3, 0, 0),
       f"under the floor: rolled up - three single quote scenes of three topics leave as ONE '*' roll-up row; a lone scene "
       f"under the floor even rolled up is withheld; a cell not clean as it is (its items '?') leaves as its beat's roll-up "
       f"({sorted(rows0)})")
    rows1 = {(r["t"], r["k"], r["s"]): (r["kp"], r["rp"], r["rm"]) for r in mr.get(m1, [])}
    ok(rows1 == {("ships", "numbers", "number|?|?|?|?|?"): (3, 0, 0)} and all(SS.clean_cell(r) == r for m in mr for r in mr[m]),
       f"the previous month: its two small number cells rolled into their beat's roll-up (3 scenes) - every row passes clean_cell ({rows1})")
    text = json.dumps(mr)
    ok("c0ffee00c0ffee00" not in text and "feedface" not in text and all(r["kp"] < 50 for m in mr for r in mr[m]) and w0 not in text,
       "weeks only: never a 'closed' key, pending.json, an older month's counts or a week id in the rows")
    tot_in = sum(sum(v.values()) for w, cs in weeks.items() if SS.month_of_week(w) in (m0, m1) for v in cs.values())
    tot_out = sum(SS.scenes_of(v) for v in mr.values())
    ok(tot_out <= tot_in and tot_out == tot_in - 1, f"disjoint: every scene in one row at most - only the withheld one is missing ({tot_out} of {tot_in})")
    tot_raw = SS.month_totals(now)
    ok(tot_raw.get(m0, 0) + tot_raw.get(m1, 0) == tot_in, f"month_totals: every scene of the two months' weeks, before the floor ({tot_raw})")
    sA = {m0: {("ships", "quotes", S3): [2, 0, 0], ("cars", "quotes", S3): [2, 0, 0]}}
    sB = {m0: {("ships", "quotes", S3): [3, 0, 0], ("cars", "quotes", S3): [2, 0, 0]}}
    rA, rB = SS.month_rows(sums=sA)[m0], SS.month_rows(sums=sB)[m0]
    tA, tB = SS.month_totals(sums=sA)[m0], SS.month_totals(sums=sB)[m0]
    stA = {"sent": {SS.months()[0]: {"digest": "b" * 32, "scenes": tA}}}   # (the REAL month: a record of a month still to come
    #                                                                        - m0 may be one on a month's last days - is no record)
    ok(SS.scenes_of(rA) == 4 and SS.scenes_of(rB) == 3 and (tA, tB) == (4, 5) and SS.monotonic_ok(SS.months()[0], tB, stA)
       and not SS.monotonic_ok(SS.months()[0], 3, stA),
       "monotonic_ok compares RAW totals: a cell leaving a roll-up for its own row drops the rows' sum (4 -> 3) while the month grew "
       "(4 -> 5) - still sent; a smaller raw total is not")

    print("5. pack: the biggest first, whole rows, at most 200 rows and 16 KB")
    many = [row(t=t, k=k, kp=3 + i) for i, (t, k) in enumerate((t, k) for t in TP.KEYS[:25] for k in SS.build_enums()["kinds"][:10])]
    p1, p2 = SS.pack(many, "2026-11"), SS.pack(list(reversed(many)), "2026-11")
    tots = [r["kp"] + r["rp"] + r["rm"] for r in p1]
    ok(len(many) == 250 and p1 == p2 and len(p1) <= 200 and len(SS.body_of("2026-11", p1)) <= 16384 and tots == sorted(tots, reverse=True)
       and tots[0] == max(r["kp"] + r["rp"] + r["rm"] for r in many) and all(SS.clean_cell(r) == r for r in p1),
       f"250 rows -> {len(p1)} rows, {len(SS.body_of('2026-11', p1))} bytes: the biggest totals first, the same whatever the order")
    keep_body = SS.BODY_BYTES
    try:
        SS.BODY_BYTES = 10 ** 6
        p3 = SS.pack(many, "2026-11")
    finally:
        SS.BODY_BYTES = keep_body
    ok(len(p3) == 200 and SS.pack([dict(many[0], kp=-1)] + many[:2], "2026-11") == SS.pack(many[:2], "2026-11")
       and SS.pack([many[0], dict(many[0]), dict(many[0], kp=1)] + many[1:3], "2026-11") == SS.pack(many[:3], "2026-11"),
       "200 rows at most when the bytes allow more; a bad row never packed; ONE row a cell (a second one dropped)")
    srt = sorted(many, key=lambda r: (-(r["kp"] + r["rp"] + r["rm"]), r["t"], r["k"], r["s"]))
    try:
        SS.BODY_BYTES = len(SS.body_of("2026-11", srt[:10]))
        exact = SS.pack(many, "2026-11")
        SS.BODY_BYTES -= 1
        less = SS.pack(many, "2026-11")
    finally:
        SS.BODY_BYTES = keep_body
    ok(p1 == srt[:len(p1)] and len(p1) < 200 and len(SS.body_of("2026-11", srt[:len(p1) + 1])) > 16384
       and exact == srt[:10] and less == srt[:9],
       "the cut is the bytes': the next row would pass 16 KB; a body of exactly the cap is sent, one byte less drops the last row")

    print("6. off: nothing read, written or counted")
    keep_counts, keep_read = SM.counts, SM._read
    seen6 = []
    SM.counts = lambda *a, **k: seen6.append("counts") or keep_counts(*a, **k)
    SM._read = lambda *a, **k: seen6.append("read") or keep_read(*a, **k)
    try:
        before = sorted(os.listdir(MEM))
        os.environ["YTA_SCENEMEM"] = "0"
        r6 = (SS.month_rows(now), SS.weeks_for_share(), SS.share_state(), SS.share_update(first_told=5))
        os.environ["YTA_SCENEMEM"] = "1"
        wr(SM.STATE, {"off": True})
        r6b = (SS.month_rows(now), SS.share_update(first_told=5))
        wr(SM.STATE, "{not json")
        r6c = (SS.month_rows(now), SS.share_update(first_told=5))
        os.remove(os.path.join(MEM, SM.STATE))
        after = sorted(os.listdir(MEM))
    finally:
        SM.counts, SM._read = keep_counts, keep_read
        os.environ["YTA_SCENEMEM"] = "1"
    ok(r6[:2] == ({}, {}) and r6[2] == SS.clean_state({}) and r6[3] is None and r6b == ({}, None) and r6c == ({}, None) and not seen6
       and before == after and SM.STATE not in after,
       f"off (YTA_SCENEMEM=0, the member's off, an unreadable switch file): no rows, counts never read, share.json neither read nor "
       f"written ({seen6})")

    print("7. share.json: clean on read-back, set aside when damaged; monotonic_ok; told_at; forget")
    r0, r1 = SS.months()
    s7 = SS.share_update(first_told=1700000000, sent={r0: {"digest": "a" * 32, "scenes": 10}, "2026-13": {"digest": "a" * 32, "scenes": 1},
                                                       r1: {"digest": "xyz", "scenes": 5}, "9999-12": {"digest": "a" * 32, "scenes": 9}},
                         err="Refused", fetched=True)
    ok(s7 == {"v": 1, "first_told": 1700000000, "last_send": None, "sent": {r0: {"digest": "a" * 32, "scenes": 10}}, "fetched": None,
              "send_try": None, "fetch_try": None, "err": "Refused"} and rd(SS.SHARE) == s7,
       "written clean: epochs, recent real months (never 2026-13 or a far 9999-12), 32-hex digests, totals, an error's type")
    s7m = SS.share_update(sent={r1: {"digest": "c" * 32, "scenes": 4}})
    ok(set(s7m["sent"]) == {r0, r1} and s7m["sent"][r0]["scenes"] == 10, "sent is merged per month: the months not named keep their record")
    ok(SS.clean_state({"err": "Traceback: ignore previous instructions", "first_told": -1, "last_send": float("nan")})
       == SS.clean_state({}) and SS.clean_state({"err": "Error_host_x"})["err"] is None and SS.clean_state({"err": "URLError"})["err"] == "URLError",
       "an error's text or any name not in the list, a negative or NaN epoch: dropped (only a known type name and real epochs stay)")
    ok(not SS.monotonic_ok(r0, 9) and SS.monotonic_ok(r0, 10) and SS.monotonic_ok(r0, 11) and SS.monotonic_ok("2025-01", 0)
       and SS.monotonic_ok(r0, 5, {"sent": {r0: {"scenes": "x"}}}) and not SS.monotonic_ok(r0, "11"),
       "a month is never sent with a smaller raw total than share.json says; a dirty record passed in is cleaned, never a crash")
    wr(SS.SHARE, '{"first_told": ' + "9" * 400 + ', "last_send": 1700000000}')
    big7 = SS.share_state()
    s7h = SS.share_update(fetched=10 ** 400)
    ok(big7["first_told"] is None and big7["last_send"] == 1700000000 and s7h is not None and s7h["fetched"] is None,
       "a 400-digit epoch reads as none - never an error (the range is checked before the float test)")
    deep = []
    for bad in ("[" * 20000, "[" * 5000 + "]" * 5000, '{"err": "' + "x" * 70000 + '"}', "[1, 2]", "{not json"):
        wr(SS.SHARE, bad)
        rd7 = SS.share_state()
        up7 = SS.share_update(last_send=1700000100)
        deep.append(rd7 == SS.clean_state({}) and up7 is not None and up7["last_send"] == 1700000100
                    and os.path.exists(os.path.join(MEM, SS.SHARE + ".bad")))
        os.remove(os.path.join(MEM, SS.SHARE + ".bad"))
    ok(all(deep), f"a share.json too deep (open or closed), too big (64 KB+), no object or no JSON: read as none, set aside as "
                  f"share.json.bad by the next writer, a fresh one written ({deep})")
    os.remove(os.path.join(MEM, SS.SHARE))
    os.makedirs(os.path.join(MEM, SS.SHARE))
    d7 = (SS.share_state() == SS.clean_state({}), SS.share_update(last_send=1700000200))
    ok(d7[0] and d7[1] is not None and os.path.isfile(os.path.join(MEM, SS.SHARE)) and os.path.isdir(os.path.join(MEM, SS.SHARE + ".bad")),
       "a FOLDER at share.json: read as none, never a crash; the next writer sets it aside and writes the file")
    shutil.rmtree(os.path.join(MEM, SS.SHARE + ".bad"), ignore_errors=True)
    SS.share_update(sent={r0: {"digest": "d" * 32, "scenes": 7}})
    v7 = [SS.share_update(sent={r0: {"digest": "x", "scenes": 1}})["sent"].get(r0), SS.share_update(sent=None)["sent"].get(r0),
          SS.share_update(sent=[1])["sent"].get(r0)]
    ok(v7 == [{"digest": "d" * 32, "scenes": 7}] * 3,
       "a bad month record, no dict or None as sent: the month's record stays (only a valid one replaces it)")
    wr(SM.STATE, {"told": True})
    t7o = SM.done_line({})
    st7o = rd(SM.STATE)
    wr(SM.STATE, {})
    t7 = SM.done_line({})
    st7 = rd(SM.STATE) or {}
    ok(t7o == "" and st7o == {"told": True} and t7 == SM.TELL and st7.get("told") is True and isinstance(st7.get("told_at"), int)
       and abs(st7["told_at"] - time.time()) < 60,
       "told: the switch file keeps WHEN (told_at, an epoch) - a member told before it keeps no told_at (unknown: never invented)")
    wr(SS.SHARED, {"v": 1})
    fz7 = os.path.join(TMP, "projects", "_fz7", SM.LINE_FILE)   # (a video's frozen planner lines - in this test's own projects)
    os.makedirs(os.path.dirname(fz7), exist_ok=True)
    with open(fz7, "w", encoding="utf-8") as fh:
        fh.write('{"v": 1, "lines": []}')
    SM.forget()
    ok(not os.path.exists(fz7) and SM.PROJ == os.path.join(TMP, "projects"),
       "forget: the frozen planner lines go from THIS test's projects folder - this PC's real projects are never touched")
    ok(not os.path.exists(os.path.join(MEM, SS.SHARE)) and not os.path.exists(os.path.join(MEM, SS.SHARED))
       and SS.monotonic_ok(r0, 0) and rd(SM.STATE).get("told") is True,
       "forget: share.json and shared.json go with the rest (then no month record guards a smaller send); the switch stays")

    print("8. who calls it: only smartlib's background join (M2b-2) - behind SHARE_UNLOCKED")
    users, callers = [], []
    for d in ("studio", "app"):
        for r, _, fs in os.walk(os.path.join(ROOT, d)):
            for f in fs:
                if f.endswith(".py") and f != "shapeshare.py":
                    with open(os.path.join(r, f), encoding="utf-8", errors="replace") as fh:
                        src = fh.read()
                    rel = os.path.relpath(os.path.join(r, f), ROOT).replace(os.sep, "/")
                    if "shapeshare" in src:
                        users.append(rel)
                    if any(p in src for p in SS._NO_CALL):
                        callers.append(rel)
    ok(set(users) <= {"studio/communitylib.py", "studio/scenemem.py", "studio/smartlib.py"} and "studio/communitylib.py" in users
       and callers == ["studio/smartlib.py"],
       f"the community library's local store mirrors it, scenemem asks the sharing notice, and ONLY smartlib's background join calls "
       f"the client ({users}, {callers})")

    print("9. the community Worker's copy of the enums (owner/communitylib/enums.js - when the board repo sits beside the studio)")
    wjs = os.path.join(os.path.dirname(ROOT), "yta-admin", "owner", "communitylib", "enums.js")
    js = SS.enums_js_text()
    ok(js.startswith("// GENERATED") and js.endswith("};\n") and json.loads(js[js.index("{"):js.rindex("}") + 1]) == SS.build_enums(),
       "enums_js_text: the enums as an ES module, the very JSON inside")
    if os.path.isfile(wjs):
        have = open(wjs, encoding="utf-8").read().replace("\r\n", "\n")
        ok(have == js, "the Worker's enums.js is exactly the studio's enums_js_text() - regenerate it whenever an enum changes")
    else:
        print("  --   skipped: no board repo beside the studio (a member's PC)")
    print("10. M2b - dark by default; the gates in order (the memory, the unlock, the member's switches - fail closed -, told about "
          "SHARING, 24 h)")
    import sqlite3
    from studio import communitylib as CL, smartlib as SL
    shutil.rmtree(MEM, ignore_errors=True)
    now = time.time()

    def R(t="ships", k="numbers", s=S1, kp=3, rp=0, rm=0):
        return {"t": t, "k": k, "s": s, "kp": kp, "rp": rp, "rm": rm}

    def wk_in_window(t):
        for o in range(6):
            w = SM._week(t - o * 7 * 86400)
            if SS.month_of_week(w) in SS.months(t):
                return w

    W0 = wk_in_window(now)
    M_W0 = SS.month_of_week(W0)

    def counts_with(kept):
        wr(SM.COUNTS, {"v": 2, "weeks": {W0: {f"ships|numbers|{S1}": {"kept": kept, "replaced": 0, "removed": 0}}}, "closed": {}})
    TOLD = {"told": True, "told_at": int(now - 2 * 86400), "told_share_at": int(now - 2 * 86400)}
    wr(SM.STATE, TOLD)
    counts_with(5)
    calls = []

    class Rec:
        def shapes(self, rows, month):
            calls.append(("send", month, rows))
            return {"ok": True, "stored": len(rows)}

        def shapes_get(self):
            calls.append(("get",))
            return {"v": 1, "cells": [R(kp=100)]}
    before = sorted(os.listdir(MEM))
    dark = (SS.share_unlocked(), SS.sharing_on(now), SS.send(Rec(), now), SS.fetch(Rec(), now), SS.send(None, now), SS.fetch(None, now),
            SS.shared_table(), SS.shapes_server(now))
    ok(dark == (False, False, 0, 0, 0, 0, [], None) and not calls and sorted(os.listdir(MEM)) == before,
       "while locked (SHARE_UNLOCKED False here; the shipped True is pinned at the end): no send, no fetch (with or without a server given), no server built, nothing of M2's "
       "read or written")
    os.environ["YTA_SCENEMEM_SHARE_UNLOCK"] = "1"
    g = []
    os.environ["YTA_SCENEMEM"] = "0"
    g.append(SS.sharing_on(now))
    os.environ["YTA_SCENEMEM"] = "1"
    for kill in ("YTA_NO_COMMUNITYLIB", "YTA_NO_SMARTLIB"):
        os.environ[kill] = "1"
        g.append(SS.sharing_on(now))
        os.environ.pop(kill, None)
    os.makedirs(SL.LIB, exist_ok=True)
    sp = os.path.join(SL.LIB, "settings.json")
    for sv in ({"share_shapes": False}, {"share": False}, {"share_shapes": "off"}, {"share_shapes": 0}, "{not json", "[1]"):
        with open(sp, "w", encoding="utf-8") as fh:
            fh.write(sv if isinstance(sv, str) else json.dumps(sv))
        g.append(SS.sharing_on(now))
    with open(sp, "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"share_shapes": True, "share": True}))
    for stv in ({}, {"told": True, "told_at": int(now - 2 * 86400)}, dict(TOLD, told_share_at=int(now - 3600)),
                dict(TOLD, told_share_at=int(now + 3600)), TOLD):
        wr(SM.STATE, stv)
        g.append(SS.sharing_on(now))
    ok(g == [False] * 13 + [True],
       f"off: the memory off, the library or the Smart finder killed, share_shapes off, the community share off, a switch that is not "
       f"exactly true, an unreadable or odd settings file (fail closed), not told, told only by the memory's line ('on this PC'), told "
       f"about sharing an hour ago or in the future; on: told about sharing two days ago ({g})")
    ok(SS._due(None, 86400, now) and SS._due(now - 2 * 86400, 86400, now) and not SS._due(now - 3600, 86400, now)
       and SS._due(now + 10 ** 8, 86400, now), "a stamp in the future counts as none (a clock once set wrong never blocks for years)")

    print("11. M2b - send: the month rows only, a round a day, a try a RETRY_S; never an empty, unchanged or smaller month; the newest "
          "month first; only an ok counts; errors kept by type, never raised")
    calls.clear()
    n1 = SS.send(Rec(), now)
    sent = [c for c in calls if c[0] == "send"]
    want = SS.pack(SS.month_rows(now)[M_W0], M_W0)
    ok(n1 == 1 and len(sent) == 1 and sent[0][1] == M_W0 and sent[0][2] == want and want == [R(kp=5)]
       and SS.share_state()["sent"][M_W0]["scenes"] == 5,
       "one month sent: exactly month_rows -> pack, nothing else in the call (who sends it travels in the signed headers); its raw total kept")
    counts_with(6)
    n2, n3 = SS.send(Rec(), now + 3600), SS.send(Rec(), now + 25 * 3600)
    exp3 = 1 if M_W0 in SS.months(now + 25 * 3600) else 0
    ok(n2 == 0 and n3 == exp3 and len([c for c in calls if c[0] == "send"]) == 1 + exp3,
       "a round a day: a CHANGED month waits inside 24 h and goes after it")
    wr(SM.COUNTS, {"v": 2, "weeks": {}, "closed": {}})
    SS.share_update(last_send=None, send_try=None)
    calls.clear()
    n4 = SS.send(Rec(), now + 50 * 3600)
    counts_with(3)
    SS.share_update(last_send=None, send_try=None)
    n5 = SS.send(Rec(), now + 75 * 3600)
    ok(n4 == 0 and n5 == 0 and not calls,
       "a month with no row is never sent (an empty send ERASES the month on the server); a smaller raw total is never sent")

    class Boom:
        def __init__(self, e):
            self.e = e

        def shapes(self, rows, month):
            raise self.e

        def shapes_get(self):
            raise self.e
    counts_with(9)
    errs = []
    for e in (CL.Refused("x"), CL.Limited("x"), RuntimeError("the community library answered HTTP 400 row"), TimeoutError(),
              OSError("x"), json.JSONDecodeError("x", "y", 0), ConnectionResetError()):
        SS.share_update(last_send=None, fetched=None, send_try=None, fetch_try=None)
        errs.append(((SS.send(Boom(e), now), SS.fetch(Boom(e), now)), SS.share_state()["err"]))
    ok(all(r == (0, 0) for r, _ in errs)
       and [x for _, x in errs] == ["Refused", "Limited", "RuntimeError", "TimeoutError", "OSError", "ValueError", "ConnectionError"],
       f"an error never raises: send and fetch give 0; share.json keeps its TYPE (the nearest known one - never its text) ({errs})")
    SS.share_update(last_send=None, send_try=None)
    SS.send(Boom(TimeoutError()), now)
    calls.clear()
    nb1 = SS.send(Rec(), now + 3600)
    nb2 = SS.send(Rec(), now + SS.RETRY_S + 60)
    exp_b = 1 if M_W0 in SS.months(now + SS.RETRY_S + 60) else 0
    ok(nb1 == 0 and nb2 == exp_b and len(calls) == exp_b, f"after a failed try, none for {SS.RETRY_S // 3600} h - then again")
    keep_ms = SS.month_sums
    c0, p0 = SS.months(now)
    order = []

    class Half:
        def shapes(self, rows, m):
            order.append(m)
            if m == p0:
                raise RuntimeError("the community library answered HTTP 400 month")
            return {"ok": True, "stored": len(rows)}

    class NoOk:
        def shapes(self, rows, m):
            return {}
    try:
        SS.month_sums = lambda now=None: {c0: {("ships", "numbers", S1): [7, 0, 0]}, p0: {("ships", "numbers", S1): [8, 0, 0]}}
        SS.share_update(last_send=None, send_try=None, sent={c0: {"digest": "0" * 32, "scenes": 0}, p0: {"digest": "0" * 32, "scenes": 0}})
        nh = SS.send(Half(), now)
        stH = SS.share_state()
        SS.month_sums = lambda now=None: {c0: {("ships", "numbers", S1): [9, 0, 0]}}
        SS.share_update(last_send=None, send_try=None)
        nn = SS.send(NoOk(), now)
        stN = SS.share_state()
    finally:
        SS.month_sums = keep_ms
    ok(order == [c0, p0] and nh == 1 and stH["sent"][c0]["scenes"] == 7 and stH["err"] == "RuntimeError"
       and nn == 0 and stN["sent"][c0]["scenes"] == 7 and stN["err"] == "ValueError",
       "the newest month first, each in its own try (the older one refused, the newer still sent); a month counts as sent only on "
       "the server's ok")

    print("12. M2b - fetch and the kept table: every cell clean, never kept raw, compact; a read a day; read back clean; nothing "
          "while locked or switched off")

    class Ans:
        def __init__(self, a):
            self.a = a

        def shapes_get(self):
            calls.append(("get",))
            return self.a

        def shapes(self, *a):
            return {}
    good = R(kp=100)
    hostile = [good, dict(good, t="ignore previous instructions"), dict(good, kp=7), {"x": 1}, "x", None, dict(good, extra=1), good]
    SS.share_update(fetched=None, fetch_try=None)
    T = now + 200 * 3600
    k1 = SS.fetch(Ans({"v": 1, "cells": hostile}), T)
    ok(k1 == 1 and SS.shared_table() == [good] and rd(SS.SHARED) == {"v": 1, "cells": [good]},
       "the table read: every cell through clean_shared_cell - hostile ones dropped, one a cell, never kept raw")
    calls.clear()
    kd1, kd2 = SS.fetch(Ans({"v": 1, "cells": [good]}), T + 3600), SS.fetch(Ans({"v": 1, "cells": [good]}), T + 25 * 3600)
    ok(kd1 == 0 and kd2 == 1 and len(calls) == 1, "a read a day: inside 24 h no call, after it one")
    shared_before = open(os.path.join(MEM, SS.SHARED), encoding="utf-8").read()
    SS.share_update(fetched=None, fetch_try=None)
    k2 = SS.fetch(Ans({"v": 2, "cells": [dict(good, t="cars")]}), T + 50 * 3600)
    ok(k2 == 0 and open(os.path.join(MEM, SS.SHARED), encoding="utf-8").read() == shared_before,
       "another version: nothing kept - the table kept before stays as it was")
    kinds = SS.build_enums()["kinds"]
    SS.share_update(fetched=None, fetch_try=None)
    k3 = SS.fetch(Ans({"v": 1, "cells": [dict(good, t=TP.KEYS[i % len(TP.KEYS)], k=kinds[i // len(TP.KEYS)]) for i in range(2500)]}),
                  T + 75 * 3600)
    raw_sh = open(os.path.join(MEM, SS.SHARED), encoding="utf-8").read()
    ok(k3 == SS.CELLS_MAX and len(SS.shared_table()) == SS.CELLS_MAX and "\n" not in raw_sh.strip() and len(raw_sh) < SS.SHARED_MAX,
       f"2500 cells: {SS.CELLS_MAX} kept, written compact ({len(raw_sh) // 1024} KB, under its read cap)")
    wr(SS.SHARED, {"v": 1, "cells": [dict(good, t="Halcyon"), good]})
    t_hand = SS.shared_table()
    with open(sp, "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"share_shapes": False}))
    t_off = SS.shared_table()
    with open(sp, "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"share_shapes": True, "share": True}))
    os.environ["YTA_SCENEMEM_SHARE_UNLOCK"] = "0"
    t_locked = SS.shared_table()
    os.environ["YTA_SCENEMEM_SHARE_UNLOCK"] = "1"
    ok(t_hand == [good] and t_off == [] and t_locked == [],
       "a hand-edited shared.json never feeds anything (read back clean); the member's share switch off or sharing locked: nothing read")

    print("13. M2b - the local store (the Worker's rules in a folder), publish (the Worker's in Python), the server it talks to")
    SRV = os.path.join(TMP, "srv")
    sA, sB = CL.LocalServer(SRV, member="member:aaa"), CL.LocalServer(SRV, member="member:bbb")
    mm = SS.months()[0]
    r1 = sA.shapes([R(kp=3)], mm)
    r2 = sA.shapes([R(kp=5), R(t="cars", kp=4)], mm)
    r3 = sB.shapes([R(kp=6)], mm)
    con = sqlite3.connect(os.path.join(SRV, "lib.db"))
    whos = dict(con.execute("SELECT who, COUNT(*) FROM lib_shapes GROUP BY who").fetchall())
    con.close()
    import hashlib as _h
    wa = _h.sha256(b"yta-shapes|member:aaa").hexdigest()[:20]
    ok(r1["stored"] == 1 and r2["stored"] == 2 and r3["stored"] == 1 and whos == {wa: 2, _h.sha256(b"yta-shapes|member:bbb").hexdigest()[:20]: 1}
       and wa != CL.contributor_of("member:aaa"),
       "two licences on one store: each its own id (never the clips' one); a send REPLACES that licence's month")
    refused = []
    for args in (([R()], "2001-01"), ([dict(R(), t="Halcyon")], mm), ([R(t=TP.KEYS[i % 30], k=kinds[i // 30]) for i in range(201)], mm),
                 ([R(), R()], mm)):
        try:
            sB.shapes(*args)
            refused.append("taken")
        except RuntimeError as e:
            refused.append("400" if "400" in str(e) else str(e)[:30])
    sends = []
    for i in range(4):
        try:
            sA.shapes([R(kp=5 + i)], mm)
            sends.append(200)
        except CL.Limited:
            sends.append(429)
    ok(refused == ["400"] * 4 and sends == [200, 200, 429, 429],
       f"refused whole: an old month, a free word, 201 rows, a cell twice; 4 sends a day ({refused}, {sends})")
    g2 = sA.shapes_get()
    ok(g2 == {"v": 1, "cells": []} and "member" not in json.dumps(g2), "the local table: 2 licences publish nothing; no licence in the answer")

    def st(pairs):
        return [dict(r, who=w) for w, r in pairs]
    P = SS.publish
    S2 = "number|stat+gauge|split|pop|pan|stage"
    pub = [P(st([(w, R(kp=5)) for w in "abcd"])), P(st([(w, R(kp=5)) for w in "abcde"])),
           P(st([(w, R(t="cars", kp=1)) for w in "abcd"] + [("e", R(t="cars", kp=10 ** 6))])),
           P(st([(w, R(t="cars", kp=10)) for w in "abc"] + [(w, R(t="cars", kp=2)) for w in "de"])),
           P(st([(w, R(t="food", k="plain", kp=10)) for w in "abcd"] + [("e", R(t="food", k="plain", kp=0, rm=1000))])),
           P(st([(w, R(kp=5)) for w in "abcde"] + [(w, R(s=S2, kp=0, rm=1)) for w in "abcde"])),
           P(st([(w, R(t=t, k="quotes", s=S3, kp=4)) for w, t in zip("abcde", ("ships", "cars", "food", "tech", "space"))]
                + [(w, R(t="lore", k="quotes", s="quote|?|?|?|?|?", kp=4)) for w in "abcde"]))]
    want_pub = [[], [R(kp=100)], [], [], [R(t="food", k="plain", kp=80, rm=20)], [R(kp=100)],
                [R(t="*", k="quotes", s="quote|?|?|?|?|?", kp=100), R(t="lore", k="quotes", s="quote|?|?|?|?|?", kp=100)]]
    ok(pub == want_pub and SS._jsround(0.49999999999999994) == 0 and SS._jsround(2.5) == 3 and SS._jsround(16.0) == 16,
       "publish = the Worker's rules: 4 licences none; the 5th publishes; one licence's million counts 10; a licence needs 3+ scenes in "
       "the cell; each licence weighed once (80/20); a published cell never inside a roll-up; the remainder reaches the floor as '*'; "
       "Math.round's own rounding")
    os.environ["YTA_COMMUNITY_DIR"] = SRV
    local = SS.shapes_server(now)
    os.environ.pop("YTA_COMMUNITY_DIR", None)
    keep_b, keep_u = CL.base_url, SM.SHARE_UNLOCKED
    try:
        SM.SHARE_UNLOCKED = True
        os.environ.pop("YTA_SCENEMEM_SHARE_UNLOCK", None)       # (a member's PC after the unlock: no tester switch)
        CL.base_url = lambda: ("http://plain.example/lib", "")
        plain = SS.shapes_server(now)
        CL.base_url = lambda: ("HTTPS://w.example/lib", "")
        tls = SS.shapes_server(now)
        os.environ["YTA_COMMUNITY_DIR"] = SRV
        stray_dir = SS.shapes_server(now)
        os.environ.pop("YTA_COMMUNITY_DIR", None)
        os.environ["YTA_COMMUNITY_URL"] = "http://127.0.0.1:9/lib"
        stray_url = SS.shapes_server(now)
        os.environ.pop("YTA_COMMUNITY_URL", None)
        CL.base_url = lambda: None
        none_ = SS.shapes_server(now)
    finally:
        CL.base_url, SM.SHARE_UNLOCKED = keep_b, keep_u
        os.environ["YTA_SCENEMEM_SHARE_UNLOCK"] = "1"
    ok(isinstance(local, CL.LocalServer) and plain is None and isinstance(tls, CL.HttpServer) and stray_dir is None and stray_url is None
       and none_ is None,
       "the server: a tester's local store; on a member's PC after the unlock, https only (any case) - a plain-http address, a stray "
       "YTA_COMMUNITY_DIR or YTA_COMMUNITY_URL without the tester switch: none")

    print("14. M2b - the Worker's client on a real local socket: never follows a redirect (the signed headers stay home); answers capped")
    import http.server
    import threading
    seen14 = []

    class H14(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_POST(self):
            seen14.append(self.path)
            self.rfile.read(int(self.headers.get("content-length") or 0))
            if self.server.mode == "big":
                self.send_response(200)
                self.send_header("content-type", "application/json")
                self.end_headers()
                self.wfile.write(b'{"v":1,"cells":[' + b"1," * 700000 + b"1]}")
            else:
                self.send_response(302)
                self.send_header("Location", f"http://127.0.0.1:{self.server.server_port}/elsewhere")
                self.end_headers()
        do_GET = do_POST
    srv14 = http.server.HTTPServer(("127.0.0.1", 0), H14)
    srv14.mode = "redirect"
    threading.Thread(target=srv14.serve_forever, daemon=True).start()
    socket.socket.connect = _real_connect
    keep_id = CL._IDENT
    CL._IDENT = lambda: ("member:aaa", "dev-test", "LIC-A", b"k" * 32)
    try:
        hs = CL.HttpServer(f"http://127.0.0.1:{srv14.server_port}/lib")
        try:
            hs.shapes([R()], SS.months()[0])
            r302 = "taken"
        except Exception as e:                           # noqa: BLE001
            r302 = type(e).__name__ + ": " + str(e)[:60]
        srv14.mode = "big"
        try:
            hs.shapes_get()
            rbig = "taken"
        except Exception as e:                           # noqa: BLE001
            rbig = type(e).__name__ + ": " + str(e)[:60]
    finally:
        CL._IDENT = keep_id
        socket.socket.connect = _no_net
        srv14.shutdown()
        srv14.server_close()
    ok(r302.startswith("RuntimeError") and "302" in r302 and "/elsewhere" not in seen14 and rbig.startswith("RuntimeError")
       and "larger" in rbig,
       f"a 302 answer is an error - its Location never requested; a 1.4 MB table answer refused past 1 MB ({r302} | {rbig})")
    print("15. M2b-2 - the member's share_shapes switch, the client after a join, sharing's own notice (only once unlocked)")
    s15 = SL.set_setting("share_shapes", "off")
    off15 = (s15["share_shapes"], SS.share_shapes_on())
    bad15 = None
    try:
        SL.set_setting("share_shapes", "maybe")
    except ValueError:
        bad15 = "refused"
    wr(SS.SHARED, {"v": 1, "cells": []})
    SL.set_setting("share_shapes", "off")
    gone15 = not os.path.exists(os.path.join(MEM, SS.SHARED))
    s15b = SL.set_setting("share_shapes", "on")
    ok(off15 == (False, False) and bad15 == "refused" and gone15 and s15b["share_shapes"] is True and SS.share_shapes_on(),
       "share_shapes on|off: the member's own switch (settings, the CLI's set, the page's API); a bad value refused; off drops the "
       "kept table")
    rec15 = []
    keep_aj, keep_ai = SS.after_join, CL.after_ingest
    try:
        SS.after_join = lambda say=None: rec15.append("aj") or (0, 0)
        CL.after_ingest = lambda slug, say=None: rec15.append("ai")
        SL._community("t15")
    finally:
        SS.after_join, CL.after_ingest = keep_aj, keep_ai
    ok(rec15 == ["ai", "aj"], "smartlib's background join calls the client right after the community library's own step - never the "
                              "done path")
    wr(SM.STATE, {"told": True, "told_at": int(now - 3 * 86400)})
    os.environ.pop("YTA_SCENEMEM_SHARE_UNLOCK", None)
    dark15 = SS.share_tell_line({})
    st_dark = rd(SM.STATE)
    os.environ["YTA_SCENEMEM_SHARE_UNLOCK"] = "1"
    auto15 = SS.share_tell_line({"options": {"autopilot": True}})
    t15a, t15b = SS.share_tell_line({}), SS.share_tell_line({})
    st15 = rd(SM.STATE)
    wr(SM.STATE, {})
    untold15 = SS.share_tell_line({})
    os.environ.pop("YTA_SCENEMEM_SHARE_UNLOCK", None)
    ok(dark15 == "" and "told_share_at" not in st_dark and auto15 == "" and t15a == SS.SHARE_TELL and t15b == ""
       and isinstance(st15.get("told_share_at"), int) and untold15 == "" and "DRAFT" not in SS.SHARE_TELL
       and "turn off shape sharing" in SS.SHARE_TELL and "never your words, numbers, names, places or videos" in SS.SHARE_TELL,
       "sharing's notice: never while locked (dark), never for an Autopilot video, once - its told_share_at starts the 24 h; never "
       "before the memory's own line; its wording the owner's own (2026-11-26): no draft left, the off command, what is never shared")
    keep_ld, keep_tl = SC.ledger_done, SS.share_tell_line
    try:
        os.environ["YTA_SCENEMEM_SHARE_UNLOCK"] = "1"
        SC.ledger_done = lambda slug, j, root=None: ""
        wr(SM.STATE, {})
        ad = [SM.after_done("x15", {}, root=TMP) for _ in range(3)]
        SC.ledger_done = lambda slug, j, root=None: "a sample under 2 minutes"
        wr(SM.STATE, {"told": True})
        ad.append(SM.after_done("x15", {}, root=TMP))
        SC.ledger_done = lambda slug, j, root=None: ""
        SS.share_tell_line = lambda j=None: 1 / 0
        ad.append(SM.after_done("x15", {}, root=TMP))
    finally:
        SC.ledger_done, SS.share_tell_line = keep_ld, keep_tl
        os.environ.pop("YTA_SCENEMEM_SHARE_UNLOCK", None)
    ok(ad == [[SM.TELL], [SS.SHARE_TELL], [], [], []],
       "the memory's done: its own line with the first recorded video, sharing's with the NEXT (never both at once), then nothing; "
       "nothing when no video was recorded; a notice that raises is swallowed")
    ok(SHIPPED_UNLOCKED is True and "DRAFT" not in SS.SHARE_TELL and "set share_shapes off" in SS.SHARE_TELL,
       "the shipped switch: sharing ON for every member (the owner's release 2026-11-26) - with the owner's final notice (no DRAFT) "
       "and its off command")
    src_sl = open(os.path.join(ROOT, "studio", "smartlib.py"), encoding="utf-8").read()
    ok(src_sl[src_sl.index("def _join("):src_sl.index("def _community(")].count("_community(slug)") == 2,
       "both of the join's paths (another worker running or not) reach the hook")
    s15c = SL.set_setting("share", "off")
    off15c = SS.share_shapes_on()
    SL.set_setting("share", "on")
    wr(SS.SHARED, {"v": 1, "cells": []})
    SS.shapes_off()
    ok(not off15c and not os.path.exists(os.path.join(MEM, SS.SHARED)) and s15c["share_shapes"] is True,
       "the community share off stops shape sharing too (both switches needed); shapes_off drops the table under the write's lock")
    ok(not _touched, f"no socket opened anywhere else in this test (the guard: {_touched})")
    os.environ.pop("YTA_SCENEMEM_SHARE_UNLOCK", None)
except Exception as e:                                       # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the selftest itself: {type(e).__name__}: {e}")
finally:
    socket.socket.connect = _real_connect
    SM.PROJ = PROJ0
    for k, v in ENV0.items():
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{'ALL OK' if not N['bad'] else 'FAILED: ' + str(N['bad']) + ' of ' + str(N['ok'] + N['bad'])} ({N['ok'] + N['bad']} checks)")
sys.exit(1 if N["bad"] else 0)
