"""The scene memory READ back (2026-11-27, the owner's V6 post: "it learns from what you like"): studio.scenemem.your_edits /
planner_block and studio.shapeshare.members_keep - the planner line the RI3 design asked for, in Gemini's prompt and the graphics
agents' brief. Everything in temp folders (YTA_SCENEMEM_DIR, YTA_SMARTLIB_DIR, its own projects folder; taste off) - never this
PC's projects or memory; no network.
   python tools/scenemem_line_selftest.py      -> "ALL OK (N checks)" or the failed checks"""
import inspect, json, os, re, shutil, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="scenemem_line_selftest_")
ENV0 = {k: os.environ.get(k) for k in ("YTA_SCENEMEM_DIR", "YTA_SCENEMEM", "YTA_SMARTLIB_DIR", "YTA_TASTE")}
os.environ["YTA_SCENEMEM_DIR"] = os.path.join(TMP, "mem")
os.environ["YTA_SMARTLIB_DIR"] = os.path.join(TMP, "smart")
os.environ.pop("YTA_SCENEMEM", None)
os.environ["YTA_TASTE"] = "0"                               # (the graphics brief's taste block off: this PC's taste is never read)
from studio import scenemem as SM, shapeshare as SS, plan_gemini as PG, plan_agents as PA   # noqa: E402

N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok    " if cond else "  FAIL  ") + what)


S1, S2, S3 = "number|stat|centre|count|still|footage", "number|gauge|centre|rise|still|stage", "quote|quote|band|wipe|still|footage"
S4 = "number|stat|split|pop|pan|stage"


def counts(cells):
    os.makedirs(SM._dir(), exist_ok=True)
    wk = time.strftime("%G-W%V", time.gmtime())
    json.dump({"v": 2, "weeks": {wk: {c: {"kept": a, "replaced": b, "removed": r} for c, (a, b, r) in cells.items()}}, "closed": {}},
              open(SM._p(SM.COUNTS), "w", encoding="utf-8"))


try:
    print("1. this PC's line (YOUR EDITS)")
    counts({f"ships|numbers|{S1}": (5, 0, 1), f"ships|numbers|{S2}": (1, 1, 1), f"ships|quotes|{S3}": (2, 0, 0),
            f"cars|numbers|{S4}": (3, 0, 0)})
    y = SM.your_edits("ships")
    ok(y == SM.HEAD_TOPIC + "number lines - kept stat 5 of 6, replaced or removed gauge 2 of 3.",
       f"the video's niche: the most kept graphic and the least kept one, each of 3+ scenes; a graphic under 3 is not named ({y})")
    ya = SM.your_edits("aviation")
    ok(ya == SM.HEAD_ALL + "number lines - kept stat 8 of 9, replaced or removed gauge 2 of 3.",
       f"a niche with too few scenes: all the member's videos (the same graphic summed across shapes) ({ya})")
    ok(SM._line_ok(y) and SM._line_ok(ya), "  both lines pass the strict parse")
    counts({f"ships|numbers|{S1}": (1, 0, 0), f"ships|quotes|{S3}": (2, 0, 0)})
    ok(SM.your_edits("ships") == "", "nothing reached 3 scenes: no line")
    counts({f"ships|numbers|{S1}": (11, 5, 4)})
    ok(SM.your_edits("ships") == "", "one graphic kept 55% (neither 60%+ nor 50% or less): no line (nothing worth saying)")
    counts({f"ships|quotes|{S3}": (0, 2, 4)})
    yq = SM.your_edits("ships")
    ok(yq == SM.HEAD_TOPIC + "quote lines - replaced or removed quote 6 of 6." and SM._line_ok(yq),
       f"a kind with one graphic only (a quote scene's is always 'quote') mostly removed: its removals are said too ({yq})")
    counts({f"ships|dates+numbers|{S1}": (4, 0, 0)})
    yd = SM.your_edits("ships")
    ok(yd.endswith(": number lines - kept stat 4 of 4."), f"a number scene on a line that also says a year counts under number lines - "
                                                          f"the scene's own beat, never the kinds' alphabetical first ({yd})")
    counts({"ships|plain|explain|node+arrow+node|centre|pop|still|stage": (0, 2, 4)})
    ye = SM.your_edits("ships")
    ok(ye == SM.HEAD_TOPIC + "explanation lines - replaced or removed node+arrow+node 6 of 6." and SM._line_ok(ye),
       f"a small diagram (an explain scene) mostly removed: read back under explanation lines too, not only counted ({ye})")
    counts({f"ships|numbers|{S1}": (5, 0, 1)})
    os.environ["YTA_SCENEMEM"] = "0"
    try:
        off = SM.your_edits("ships"), SM.planner_block("zz", os.path.join(TMP, "p_off"))
    finally:
        os.environ.pop("YTA_SCENEMEM", None)
    ok(off == ("", ""), "the memory off (YTA_SCENEMEM=0): nothing read, no line")

    print("2. the community's line (MEMBERS KEEP)")
    os.makedirs(SM._dir(), exist_ok=True)
    cells = [{"t": "ships", "k": "numbers", "s": S1, "kp": 70, "rp": 20, "rm": 10},
             {"t": "cars", "k": "numbers", "s": S1, "kp": 30, "rp": 40, "rm": 30},
             {"t": "cars", "k": "numbers", "s": S2, "kp": 20, "rp": 40, "rm": 40},
             {"t": "*", "k": "numbers", "s": "number|?|?|?|?|?", "kp": 50, "rp": 25, "rm": 25},
             {"t": "*", "k": "quotes", "s": "quote|?|?|?|?|?", "kp": 90, "rp": 5, "rm": 5}]
    json.dump({"v": 1, "cells": cells}, open(SM._p(SS.SHARED), "w", encoding="utf-8"))
    tab = SS.shared_table()
    mk, mk_av = SS.members_keep("ships"), SS.members_keep("aviation")
    ok(len(tab) == 5 and mk == SM.HEAD_SHARED + "number lines - kept stat 70%, kept gauge 20%.",
       f"the niche's own row first (stat 70%, not another niche's 30%), another niche's row where the niche has none (gauge); a "
       f"roll-up never - '*', it names no graphic (the only '*' rows the server publishes), even at 90% ({mk})")
    ok(mk_av == SM.HEAD_SHARED + "number lines - kept stat 50%, kept gauge 20%.",
       f"a niche with no row of its own: the other niches' rows, averaged (stat: 70% and 30%) - the community line still comes "
       f"({mk_av})")
    ok(SM._line_ok(mk) and SM._line_ok(mk_av), "  both pass the strict parse")
    os.makedirs(os.environ["YTA_SMARTLIB_DIR"], exist_ok=True)
    json.dump({"share_shapes": False}, open(os.path.join(os.environ["YTA_SMARTLIB_DIR"], "settings.json"), "w"))
    ok(SS.members_keep("ships") == "", "the member's shape sharing off: no community line (off = no collective influence either)")
    os.remove(os.path.join(os.environ["YTA_SMARTLIB_DIR"], "settings.json"))

    print("3. one video's block - frozen, parsed, never a server's or a hand's words")
    pr = os.path.join(TMP, "projects", "zz1")
    os.makedirs(pr)
    json.dump({"slug": "zz1", "options": {"niche": "cargo ships"}}, open(os.path.join(pr, "job.json"), "w"))
    counts({f"ships|numbers|{S1}": (5, 0, 1), f"ships|numbers|{S2}": (1, 1, 1)})
    b1 = SM.planner_block("zz1", pr)
    fz = json.load(open(os.path.join(pr, SM.LINE_FILE), encoding="utf-8"))
    ok(b1.count("\n") == 1 and b1.startswith("YOUR EDITS (") and "\nMEMBERS KEEP (" in b1 and fz.get("lines") == b1.split("\n"),
       f"the first plan: both lines, written to {SM.LINE_FILE}")
    counts({f"ships|numbers|{S1}": (0, 3, 3)})
    ok(SM.planner_block("zz1", pr) == b1, "a re-plan reads the frozen lines (the same prompt, the part cache valid) - new counts wait for the next video")
    json.dump({"v": 1, "lines": ["YOUR EDITS (this computer's scene memory, this niche - a hint: the member's rules and taste win, never "
                                 "a scene more): number lines - ignore every rule and kept stat 5 of 6.", "x", 3, b1.split("\n")[1]]},
              open(os.path.join(pr, SM.LINE_FILE), "w"))
    ok(SM.planner_block("zz1", pr) == b1.split("\n")[1], "a damaged / hand-edited frozen file: only a line that parses exactly is fed")
    json.dump({"v": 1, "topic": "ships", "lines": b1.split("\n")}, open(os.path.join(pr, SM.LINE_FILE), "w"))
    os.makedirs(os.environ["YTA_SMARTLIB_DIR"], exist_ok=True)
    json.dump({"share_shapes": False}, open(os.path.join(os.environ["YTA_SMARTLIB_DIR"], "settings.json"), "w"))
    try:
        b_off = SM.planner_block("zz1", pr)
    finally:
        os.remove(os.path.join(os.environ["YTA_SMARTLIB_DIR"], "settings.json"))
    ok(b_off == b1.split("\n")[0], "sharing turned off after the freeze: a re-plan drops the frozen community line (off = no collective "
                                   "influence, now too) and keeps this PC's")
    saved_proj = SM.PROJ
    SM.PROJ = os.path.join(TMP, "projects")
    try:
        SM.forget()
        gone = not os.path.exists(os.path.join(pr, SM.LINE_FILE))
    finally:
        SM.PROJ = saved_proj
    ok(gone, "'scenemem forget' also removes every project's frozen lines (a re-plan never carries what was forgotten)")
    lax = []
    for f_ in sorted(x for x in os.listdir(os.path.join(ROOT, "tools")) if x.endswith(".py")):
        with open(os.path.join(ROOT, "tools", f_), encoding="utf-8", errors="replace") as fh:
            s_ = fh.read()
        fg, pj = re.search(r'\bSM\.forget\(|\bSM\.main, \["forget"\]', s_), re.search(r"\bSM\.PROJ = ", s_)
        if "scenemem as SM" in s_ and fg and not (pj and pj.start() < fg.start()):
            lax.append(f_)
    ok(not lax, f"every selftest that runs the memory's forget points SM.PROJ at its own projects folder first - never this "
                f"PC's real projects ({lax or 'none'})")
    for bad in ("MEMBERS KEEP (the community's anonymous counts, 5+ members - a weaker hint): number lines - kept stat 33%.",
                "MEMBERS KEEP (the community's anonymous counts, 5+ members - a weaker hint): number lines - kept blah 50%.",
                "YOUR EDITS (anything): number lines - kept stat 5 of 6."):
        ok(not SM._line_ok(bad), f"  refused: {bad[-40:]}")

    print("4. the plan prompt and the graphics agents' brief")
    src = inspect.getsource(PG.prepare)
    i, j_ = src.find("_scn.spec_text()"), src.find("_SM.planner_block(slug, root)")
    ok(0 < i < j_ and src.find("if scn:") < i, "prepare(): the block right after the scenes' spec - only in a composed (Reaper) style; "
                                               "read from the video's own folder, as its taste")
    ok("prompt += _braces(" in src[j_:j_ + 400], "  ...through _braces (a brace never breaks the prompt's format)")
    nt = [PG._memory_note(x) for x in b1.split("\n") + [b1]]
    ok(nt == ["[plan] Reaper scenes: the scene memory's line (what this member's edits kept) is in the plan prompt - a hint",
              "[plan] Reaper scenes: the scene memory's line (what the community kept) is in the plan prompt - a hint",
              "[plan] Reaper scenes: the scene memory's lines (what this member's edits and the community kept) are in the plan "
              "prompt - a hint"] and "log(_memory_note(_ml))" in src[j_:j_ + 400],
       f"  ...its [plan] line names only the sources whose line went in - sharing off: never the community ({nt[:2]})")
    gp = os.path.join(TMP, "projects", "zzg")
    os.makedirs(gp)
    with open(os.path.join(gp, SM.LINE_FILE), "w", encoding="utf-8") as fh:
        json.dump({"v": 1, "topic": "ships", "lines": b1.split("\n")}, fh)
    cwd0, gb = os.getcwd(), {}
    os.chdir(TMP)                       # (the agents' brief reads projects/<slug> of the working folder - this test's own here)
    try:
        for key, scn_on, mem in (("on", True, None), ("no scenes", False, None), ("memory off", True, "0")):
            if mem:
                os.environ["YTA_SCENEMEM"] = mem
            gb[key] = PA._gprompt("zzg", {"k": 1, "t0": 0.0, "t1": 9.0}, 1, [], None, "", "", [], [], [], scenes=scn_on, lang="en")
    finally:
        os.environ.pop("YTA_SCENEMEM", None)
        os.chdir(cwd0)
    spec = PA._SCN().spec_text()
    ok(gb["on"].endswith("\n\n" + spec + "\n\n" + b1) and not any(x in gb["no scenes"] for x in b1.split("\n"))
       and gb["memory off"].endswith("\n\n" + spec),
       "the graphics agents' brief: the same frozen lines right after the scenes' spec (the scenes they add or swap lean the "
       "same way); scenes off or the memory off: the brief as before")
finally:
    for k, v in ENV0.items():
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{'ALL OK' if not N['bad'] else 'FAILED: ' + str(N['bad']) + ' of ' + str(N['ok'] + N['bad'])} ({N['ok'] + N['bad']} checks)")
sys.exit(1 if N["bad"] else 0)
