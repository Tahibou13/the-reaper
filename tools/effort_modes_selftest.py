"""Effort modes - "Full effort (recommended)" vs "Faster" (2026-11-12, after a member's post about reaping; Papa Tahibou TALL: "go but it should
ask the user fast and recommand the one we used") - a dry run, fully offline: tiny ffmpeg clips in a temp projects/ folder, a temp
user_styles/ folder, no agent, no fetch, no render, no network.

  .venv\\Scripts\\python.exe tools\\effort_modes_selftest.py                 -> "ALL OK (N checks)" or the first failed check
  .venv\\Scripts\\python.exe tools\\effort_modes_selftest.py --write-golden  -> writes the golden copies that are MISSING into
                                                                          tools/effort_modes_golden/ (never one that exists)

FULL = byte-for-byte today's process. The golden copies were written from cf98115 (origin/main BEFORE the effort modes) with
--write-golden, before any edit, and every run compares the Full path with them. Footage round 3 rewrote review_flow.json the
same way from its own tip BEFORE the effort modes (93a38e2): its only change is the empty redo shot's searches (batch 2: a shot
with no footage searches its own words, no stock-suffixed fallbacks) - the other three were identical:
  prompts.json      every review prompt variant (the console's / the headless agents' / commentary / archive / no subject /
                    an assembly part's folder) - rewritten from its own tip on 2026-12-02 (the token savers, item 3's
                    follow-up: the reviewers' RULES reject a picture repeated inside another clip's frame - one clause at
                    the end of their "Also reject" list): the variants that carry RULES gained it, nothing else changed
  review_flow.json  a 12-shot fixture: split's batches -> the agents' rows -> merge's misses.json -> redo's targets and their
                    searches -> redo_after's marks + the 2nd look's ids -> the 2nd look's batches (console + assembly line) -
                    rewritten from its own tip on 2026-11-28 (the token savers, item 4 = the audit's S9: one reviewer per 40 shots
                    on every round, Full too - it took 2 at least): round 1's 10 shots and the 2nd look's 6 are ONE batch each
                    (console and assembly line), so every miss names batch b1; nothing else in it changed
  sound.json        the sound range split for 4-6-8-10-15 min (ranges_for, the page's estimate text, the SOUND block) - its
                    sound_block rewritten from its own tip on 2026-11-28 (the token savers, item 3: the designers and the GAP
                    FILLER start NOT in the background - all back in one turn): nothing else in it changed; again on
                    2026-11-28 (item 6: the SOUND block names the designers' project agent, sound-designer - Sonnet without
                    CLAUDE.md): nothing else in it changed
  reaper.json       PRECISION_FLOW, the shot study's video list (a 5-video channel request, single references of 4 / 6.7 / 12 min)
                    - its precision_flow rewritten from its own tip on 2026-11-14 (the reaper style-match work): the protocol gained
                    one look (reapchannel swap), names in [brackets], the member's own video in full (sheets + INVENTORY, `own`),
                    the catalog search + borrow before a one-off, the second look (AUDIT.md) and the step-6 member message; the
                    study list is unchanged. Rewritten again from its own tip on 2026-11-15 (borrow + member slots): step 3 names
                    `app.reaper borrow <id> --find` / `borrow <id> <key> --as <id>_<what>` and the SLOTS a logo / photo / map
                    device takes (app.reaper slots) - nothing else in it changed. Rewritten again on 2026-11-15 (review 3, the
                    reaper gate's prose readers replaced): step 1's ONE LOOK is BREAKDOWN.md's "## Looks" lines ("vN: same look" /
                    "vN: other look - <what differs>" / "vN: kept - <why ...>"), step 2's words on screen go in "double quotes" and
                    only a "?" of doubt (one that does not end a word) is refused - nothing else in it changed. Rewritten again on
                    2026-11-15 from bb92fc5 (review 3's check: "does not end a word" alone refused WAIT...? or 40%? with no rule the
                    member's Claude could read, and a bare "vN: same look" is refused for a video CHANNEL_STYLE.md measured as
                    different): step 1 adds that such a video needs "vN: same look - <why, 4+ words>" (or other look / kept), step 2
                    says the doubt rule in one clause - a "?" right after a letter, a digit, ) ] ! or the closing quote of "words on
                    screen" is a question; any other "?" is doubt ("?", "dur ?", "(?)", "#?", "…?", "40%?"), the same words as
                    the '?' refusals - nothing else in it changed
Then FASTER (only what Papa Tahibou TALL's decision changes: round 1's "near", the redo keeping near soft misses, the 2nd look in one batch with
Full's prompt - after a redo, after fixes by hand, on the assembly line -, the Reaper's 2-video study / one compare / OFF never
accepted nor removed), studio.effort (value / of / for_project / for_style / the EFFORT blocks / the CLI / the ledger + `report`), the
save APIs through Flask's test client (absent / full / fast / junk), the page (effortpick.js, the two boxes, the keys in 7 language
files), NICHE MATCH (always Full; from-style copies the rules), the skills / CLAUDE.md / What's new.
2026-11-15 review 2: every Faster text of the Reaper (compare's FASTER line, the reap's EFFORT block, studio.effort's usage text,
the video-reaper skill's Faster bullet) says step 6's ONE plain line - the graphics kept CLOSE get a second compare on Full effort -
and never that the CLOSE devices are named to the member. No golden copy holds those texts (reaper.json is the Full PRECISION_FLOW
and the study list), so none was rewritten; those checks fail on 3393dd8."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, copy, glob, io, json, os, re, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
GOLD = os.path.join(ROOT, "tools", "effort_modes_golden")
WRITE = "--write-golden" in sys.argv
TMP = tempfile.mkdtemp(prefix="effort_modes_selftest_")
os.environ["YTA_AUTOPILOT_DIR"] = os.path.join(TMP, "autopilot")
os.environ["YTA_NO_AUTOPILOT"] = "1"                   # no background loop when app.server is imported
N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}", flush=True)


def out_of(fn, *a, **k):
    """stdout of a call (SystemExit -> its message appended as 'EXIT: ...')"""
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        try:
            fn(*a, **k)
        except SystemExit as e:
            if e.code not in (None, 0):
                print(f"EXIT: {e.code}")
    return b.getvalue()


def gold(name, data):
    """--write-golden: write tools/effort_modes_golden/<name> when it is missing (never over one); else -> the golden data"""
    p = os.path.join(GOLD, name)
    if WRITE:
        if os.path.exists(p):
            print(f"  --  {name} exists - kept as it is (golden copies are never rewritten)")
        else:
            os.makedirs(GOLD, exist_ok=True)
            with open(p, "w", encoding="utf-8", newline="\n") as fh:
                json.dump(data, fh, indent=1, ensure_ascii=False, sort_keys=True)
                fh.write("\n")
            print(f"  ++  {name} written ({os.path.getsize(p):,} bytes)")
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def same(name, now, what):
    """the Full path's data == its golden copy (the json round trip on both sides: tuples = lists, int keys = str)"""
    want = gold(name, now)
    got = json.loads(json.dumps(now, sort_keys=True, ensure_ascii=False))
    if got != want:
        for k in sorted(set(want) | set(got)) if isinstance(want, dict) and isinstance(got, dict) else []:
            if want.get(k) != got.get(k):
                print(f"  DIFF {name} [{k}]:\n    golden {json.dumps(want.get(k), ensure_ascii=False)[:900]}\n"
                      f"    now    {json.dumps(got.get(k), ensure_ascii=False)[:900]}")
    ok(got == want, what)


from PIL import Image                                                    # noqa: E402
from studio import review as RV, gate as G, sounddesign as SDN, user_styles as U, assembly as AS   # noqa: E402
from app import reaper as RP, reqtool as RQ                              # noqa: E402

G.warm = lambda: None
G.score = lambda path, texts: 0.5                                        # (fetch's own "match" scores the fixture's clips)
BASE = os.path.join(TMP, "base.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=160x90:rate=10", "-t", "8", "-c:v", "libx264",
                "-preset", "ultrafast", "-pix_fmt", "yuv420p", BASE], check=True)
os.makedirs(os.path.join(TMP, "projects"))
os.chdir(TMP)                                                            # studio.review works in projects/<slug> of the folder it runs in
U.DIR = os.path.join(TMP, "user_styles")


# ------------------------------------------------------------------ the fixture: a 12-shot b-roll video and the agents' answers
def yt(i, vid, title="USS Iowa battleship at sea", match=None):
    return {"platform": "youtube", "id": vid, "title": title, "file": f"media/shot_{i}.mp4", "from": 10.0, "to": 16.0, "kind": "video",
            "query": "USS Iowa battleship", "match": match if match is not None else round(0.005 + i * 0.003, 4), "channel": f"chan{i}"}


def project(slug, options=None):
    """projects/<slug>: plan / sources / words / job.json - 12 shots: 9 a plan card, 11 no footage, 12 a hand-cut (rushes) pick"""
    d = os.path.join(TMP, "projects", slug)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(os.path.join(d, "media"))
    shots = [{"id": i, "kind": "video", "start": (i - 1) * 5.0, "must_show": f"the USS Iowa, line {i}",
              "queries": ["USS Iowa battleship b-roll", "Iowa class battleship at sea", "battleship 16 inch guns"]} for i in range(1, 13)]
    shots[8]["kind"] = "card"
    reg = {str(i): yt(i, f"vid{i:02d}") for i in range(1, 13) if i not in (9, 11)}
    reg["11"] = {"platform": "none", "kind": "card", "query": "USS Iowa battleship"}
    reg["12"] = {"platform": "pool", "pool_src": "iowa_film", "query": "hand-cut", "file": "media/shot_12.mp4", "from": 3.0, "to": 8.0,
                 "kind": "video", "title": "iowa_film"}
    json.dump({"subject": "USS Iowa", "shots": shots}, open(os.path.join(d, "plan.json"), "w", encoding="utf-8"))
    json.dump(reg, open(os.path.join(d, "sources.json"), "w", encoding="utf-8"))
    words = [{"w": f"word{i}", "s": round(i * 0.5, 2), "e": round(i * 0.5 + 0.4, 2)} for i in range(120)]
    json.dump({"duration": 60.0, "words": words}, open(os.path.join(d, "words.json"), "w", encoding="utf-8"))
    job = {"id": slug, "slug": slug, "title": "The USS Iowa", "status": "running", "created": 1.0, "audio_seconds": 60.0,
           "options": dict({"style": "documentary", "style_name": "Documentary", "runner": "claude", "sfx": True}, **(options or {}))}
    json.dump(job, open(os.path.join(d, "job.json"), "w", encoding="utf-8"))
    for e in reg.values():
        if e.get("file"):
            shutil.copy(BASE, os.path.join(d, e["file"]))
    return d


# the agents' rows (round 1): every kind of miss Faster has to tell apart. "near" = the named subject IS on screen, only the moment /
# part / angle is off - only Faster's prompt asks for it, but a row may carry it anywhere (an agent that writes it unasked on Full)
ROWS = {1: {"ok": True},
        2: {"ok": False, "severity": "hard", "problem": "a presenter talking to the camera", "fix": "the Iowa at sea",
            "queries": ["USS Iowa at sea"]},
        3: {"ok": False, "severity": "soft", "near": True, "problem": "the Iowa at sea, not its 16-inch guns firing",
            "fix": "the Iowa's 16-inch guns firing", "queries": ["USS Iowa 16 inch guns firing"]},
        4: {"ok": False, "severity": "soft", "problem": "a generic warship, not the Iowa", "fix": "the USS Iowa",
            "queries": ["USS Iowa battleship"]},
        5: {"ok": False, "near": True, "problem": "the Iowa, but the line names its bow", "fix": "the Iowa's bow",
            "queries": ["USS Iowa bow"]},                                   # (no severity: _row makes it soft - Faster never keeps it)
        6: {"ok": False, "severity": "soft", "near": True, "problem": "the Iowa with a channel logo in the corner",
            "fix": "a clean shot of the Iowa", "queries": ["USS Iowa battleship clean"]},
        7: {"ok": False, "severity": "soft", "near": "true", "problem": "a similar battleship, not the Iowa", "fix": "the USS Iowa",
            "queries": ["USS Iowa hull number 61"]},
        8: {"ok": False, "severity": "hard", "near": True, "problem": "another ship: the USS Missouri", "fix": "the USS Iowa",
            "queries": ["USS Iowa BB-61"]},
        10: {"ok": False, "severity": "soft", "near": True, "problem": "the Iowa's deck, the line names its engine room",
             "fix": "the Iowa's engine room", "queries": ["USS Iowa engine room"]},
        12: {"ok": False, "severity": "soft", "near": True, "problem": "the Iowa film, not the moment the line names",
             "fix": "the Iowa firing", "queries": ["USS Iowa firing"]}}


def answer(slug, rows=None):
    """every batch's result file from ROWS (the console's agents) - rows: another answer set (a shot it leaves out is ok)"""
    rv = RV._rv(os.path.join("projects", slug))
    for f in sorted(glob.glob(os.path.join(rv, "b*.json"))):
        if re.fullmatch(r"b\d+\.json", os.path.basename(f)):
            ids = sorted(int(k) for k in json.load(open(f, encoding="utf-8")))
            json.dump([dict((rows or ROWS).get(i, {"ok": True}), id=i) for i in ids], open(f[:-5] + ".result.json", "w", encoding="utf-8"))


def batches(slug):
    rv = RV._rv(os.path.join("projects", slug))
    return {os.path.basename(f)[:-5]: sorted(int(k) for k in json.load(open(f, encoding="utf-8")))
            for f in sorted(glob.glob(os.path.join(rv, "b*.json"))) if re.fullmatch(r"b\d+\.json", os.path.basename(f))}


def bare_misses(slug):
    keep = ("id", "ok", "severity", "problem", "fix", "queries", "route", "batch", "round", "redone", "near")
    return [{k: m[k] for k in keep if k in m} for m in json.load(open(os.path.join("projects", slug, "review", "misses.json"), encoding="utf-8"))]


def fake_fetch(slug, targets, new_ids, kept_ids=(), card_ids=(), same_ids=()):
    """what studio.fetch leaves for a redo: new clips / kept old ones / a card / the same clip back (every one stamped)"""
    sp = os.path.join("projects", slug, "sources.json")
    reg = json.load(open(sp, encoding="utf-8"))
    t = time.time()
    for i in targets:
        e = reg.get(str(i)) or {}
        if i in new_ids:
            reg[str(i)] = dict(yt(i, f"new{i:02d}", title=f"USS Iowa new clip {i}"), redo_at=t)
        elif i in kept_ids:
            reg[str(i)] = dict(e, kept="nothing better found", redo_at=t)
        elif i in card_ids:
            reg[str(i)] = {"platform": "none", "kind": "card", "query": "USS Iowa battleship", "redo_at": t}
        elif i in same_ids:
            reg[str(i)] = dict(e, redo_at=t)
    json.dump(reg, open(sp, "w", encoding="utf-8"))


NEW, KEPT, CARD, SAME = (2, 4, 6, 7, 8, 10), (3,), (11,), (5,)
LAST = {}


def review_flow(slug):
    """round 1 -> merge -> redo (plan only) -> the fake fetch -> redo_after -> the 2nd look's split: what each step decided"""
    out = {}
    RV.split(slug)
    out["split"] = batches(slug)
    answer(slug)
    out["merge_print"] = re.sub(r"\s+", " ", out_of(RV.merge, slug)).strip()[:400]
    out["misses"] = bare_misses(slug)
    txt = out_of(RV.redo, slug, None, False)
    plan = json.load(open(os.path.join("projects", slug, "plan.json"), encoding="utf-8"))
    by = {s["id"]: s for s in plan["shots"]}
    out["redo_targets"] = [int(x) for x in re.search(r"python -m studio\.fetch \S+ ([\d,]+)", txt).group(1).split(",")]
    out["redo_plan"] = {str(i): {"miss": by[i].get("miss"), "queries": by[i].get("queries"), "avoid": by[i].get("avoid")}
                        for i in out["redo_targets"]}
    tg = out["redo_targets"]
    before = RV.redo_before(slug, tg)
    fake_fetch(slug, tg, [i for i in NEW if i in tg], [i for i in KEPT if i in tg], [i for i in CARD if i in tg], [i for i in SAME if i in tg])
    chk, RV._redo_check = RV._redo_check, (lambda *a, **k: {})           # (the redo's own check is its own selftest's)
    try:
        txt = out_of(RV.redo_after, slug, tg, before, 0)
    finally:
        RV._redo_check = chk
    LAST[slug] = txt                                                     # (its whole print, for the Faster checks - not golden)
    m = re.search(r"2nd and last look at the new clips: python -m studio\.review split \S+ ([\d,]+)", txt)
    out["look2_ids"] = [int(x) for x in m.group(1).split(",")] if m else []
    out["look2_line"] = re.sub(r"\s+", " ", m.group(0)) if m else ""
    out["marks"] = {str(r["id"]): r.get("redone") for r in bare_misses(slug) if r.get("redone")}
    out["redone"] = json.load(open(os.path.join("projects", slug, "review", "redone.json"), encoding="utf-8"))["ids"]
    RV.split(slug, out["look2_ids"])
    out["look2_split"] = batches(slug)
    return out


def assembly_look2(slug, new):
    """the assembly line's 2nd look of part 1 (Line.look2 on a line object built by hand: no fetch, no render) -> its batches"""
    L = AS.Line.__new__(AS.Line)
    L.slug, L.dir, L.t0, L.parts, L.cuts = slug, os.path.join("projects", slug, "assembly"), time.time(), 1, [0.0, 99.0]
    os.makedirs(L.dir, exist_ok=True)
    L.st = {1: {"state": "redone", "new": list(new)}}
    L.asked, L.open, L.headless = {}, {}, False
    try:
        out_of(L.look2, 1)
        return batches(slug), L.st[1]["state"]
    finally:
        RV.SUB = ""


# ================================================================== 1. FULL = today's process (the golden copies)
print("1. Full effort = today's process, byte for byte (golden copies from cf98115; review_flow from round 3's 93a38e2)")
SHEETS = ["C:/x/projects/demo/review/b1_1.jpg", "C:/x/projects/demo/review/b1_2.jpg"]
PLANS = {"subject": {"subject": "USS Iowa", "shots": []}, "nosubject": {"subject": "the topic", "shots": []},
         "archive": {"subject": "Great Molasses", "archive": True, "shots": []}, "work": {"subject": "Doctor Doom", "shots": []}}


def prompts():
    out = {}
    for name, pl in PLANS.items():
        com = name == "work"
        out[f"console_{name}"] = RV._prompt("demo", pl, "b1", [1, 2, 3], SHEETS, com)
        out[f"headless_{name}"] = RV._prompt("demo", pl, "b1", [1, 2, 3], SHEETS, com, headless=True)
    RV.SUB = "p3"
    try:
        out["console_part"] = RV._prompt("demo", PLANS["subject"], "b2", [7, 9], SHEETS, False)
    finally:
        RV.SUB = ""
    return out


P_FULL = prompts()
same("prompts.json", P_FULL, f"every review prompt variant ({len(P_FULL)}: console / headless x subject / none / archive / commentary, "
                             f"an assembly part) = the golden copy")

project("zz_full")
F_FULL = review_flow("zz_full")
asm = {}
project("zz_full_asm")
asm["batches"], asm["state"] = assembly_look2("zz_full_asm", F_FULL["look2_ids"])
F_FULL["assembly_look2"] = asm
same("review_flow.json", F_FULL, "the 12-shot fixture on Full: split / merge / redo targets + searches / redo_after marks / the 2nd "
                                 "look's ids and batches (console + assembly line) = the golden copy")
ok(len(F_FULL["split"]) == 1 and len(F_FULL["look2_split"]) == 1 and len(asm["batches"]) == 1,
   "Full's round 1 (10 shots) and its 2nd look of 6 = ONE batch each, one agent (console and assembly line) - one reviewer per 40 "
   "shots since 2026-11-28 (the token audit's S9: it took 2 at least)")
ok(all("near" not in m for m in F_FULL["misses"]) and "near" not in json.dumps(P_FULL),
   "Full: no prompt asks for 'near', and merge writes no 'near' into misses.json (an agent's unasked one is left out)")

SND = {"ranges": {str(s): SDN.ranges_for("long", s) for s in (240, 360, 480, 600, 900)},
       "ranges_single": {str(s): SDN.ranges_for("long", s, single=True) for s in (240, 360, 480, 600, 900)},
       "estimate": {str(s): SDN.estimate("long", s)["text"] for s in (240, 360, 480, 600, 900)},
       "sound_block": {str(s): RQ.sound_block({"slug": "zz", "options": {"sfx": True}, "audio_seconds": s}) for s in (240, 600, 900)}}
same("sound.json", SND, "the sound split for 4-6-8-10-15 min (1 / 1 / 3 / 3 / 3 designers), the page's estimate and the SOUND block = "
                        "the golden copy")


def study_fixture():
    """a 5-video channel request (3 windows each) + single references of 4, 6.7 and 12 min -> {request: its study list}"""
    reqs = {"zz_channel": [f"refs/v{v}_w{w}.mp4" for v in range(1, 6) for w in range(1, 4)],
            "zz_one240": ["ref/ref.mp4"], "zz_one400": ["ref/ref.mp4"], "zz_one720": ["ref/ref.mp4"]}
    lens = {"zz_one240": 240.0, "zz_one400": 400.0, "zz_one720": 720.0}
    out = {}
    dur = RP._dur
    RP._dur = lambda f: next((v for k, v in lens.items() if os.sep + k + os.sep in f), 60.0)
    try:
        for sid, files in reqs.items():
            r = {"id": sid, "name": sid, "niche": "test", "notes": "", "files": files, "status": "running", "created": 1.0}
            for f in files:
                os.makedirs(os.path.dirname(U.path(sid, f)), exist_ok=True)
                open(U.path(sid, f), "wb").close()
            json.dump(r, open(U.path(sid, "request.json"), "w", encoding="utf-8"))
            out[sid] = [[n, os.path.relpath(v, U.path(sid)).replace("\\", "/"), at, ln] for n, v, at, ln in RP._study_refs(r)]
    finally:
        RP._dur = dur
    return out


REAP = {"precision_flow": RP.PRECISION_FLOW.format(id="zz_reap"), "study": study_fixture()}
same("reaper.json", REAP, "PRECISION_FLOW and the shot study's video list (a channel request: its top 3 videos' first 2 windows; one "
                          "reference: whole up to 8 min, else 3 windows) = the golden copy")
ok(len(REAP["study"]["zz_channel"]) == 6 and [x[0] for x in REAP["study"]["zz_one720"]] == ["ref_open", "ref_mid", "ref_end"],
   "...the golden study list is today's: 3 videos x 2 windows; a 12-min reference in 3 windows")

if WRITE:
    print(f"golden copies in {GOLD}")
    os.chdir(ROOT)                                                       # (Windows never removes the folder a process stands in)
    shutil.rmtree(TMP, ignore_errors=True)
    print(f"ALL OK ({N[0]} checks) - golden copies only")
    sys.exit(0)

# ================================================================== 2. studio.effort: the value, where it is read, who has the choice
print("2. studio.effort: the value, where it is read, who has the choice")
from studio import effort as EF                                         # noqa: E402
ok(all(EF.value(v) == "fast" for v in ("fast", "Faster", " LOW ", "lite", "light", "quick")) and
   all(EF.value(v) == "full" for v in (None, "", "full", "FULL", "turbo", 0, "1", "fastest!")),
   "value(): fast / faster / low / lite / light / quick (any case) = fast; None, '', full, junk = full")
ok(EF.saved({}) is None and EF.saved({"options": {}}) is None and EF.saved({"options": {"effort": ""}}) is None
   and EF.saved({"options": {"effort": "fast"}}) == "fast" and EF.saved({"effort": "Faster"}) == "fast"
   and EF.saved({"options": {"effort": "junk"}}) == "full" and EF.of({}) == "full",
   "saved(): no key = no choice (None - a video's brain decides, never asked; a reap asks once); options.effort, a top-level effort "
   "too; of() = Full without one")
NM = {"id": "zz_niche", "base_style": "deepdive", "niche_refs": ["https://youtu.be/x"], "for_request": "a-slug", "options": {"effort": "fast"}}
ok(EF.is_niche(NM) and EF.of(NM) == "full" and EF.for_style(NM) == "full", "a NICHE MATCH reap is ALWAYS Full, whatever it says")
project("zz_parent", {"effort": "fast"})
os.makedirs(os.path.join("projects", "zz_parent_p3"), exist_ok=True)
project("zz_parent_2", {"effort": "full"})
os.makedirs(os.path.join("projects", "zz_parent_long"), exist_ok=True)
ok(EF.for_project("zz_parent") == "fast" and EF.for_project("zz_parent_p3") == "fast" and EF.for_project("zz_parent_long") == "fast"
   and EF.for_project("zz_parent_2") == "full" and EF.for_project("zz_nothing_here") == "full",
   "for_project(): the project's OWN job.json first; a render part / sub-project without one reads its parent's (a hand-made x_2 "
   "with its own never takes x's); nothing to read = full")
J = lambda **o: {"slug": "s", "options": dict({"style": "documentary", "runner": "claude"}, **o)}
ok(EF.video_scope(J()) and EF.video_scope(J(effort="fast")) and not EF.video_scope(J(autopilot=True))
   and not EF.video_scope(J(script_id="abc")) and not EF.video_scope(J(runner="page")) and not EF.video_scope(dict(J(), kind="podcast"))
   and not EF.video_scope(J(style="stickman_classic")) and not EF.video_scope(dict(J(), kind="headcast")),
   "video_scope(): Style catalog requests (and ones made in chat) have the choice; Autopilot, the Script Reaper, page renders and "
   "the other desks not yet (= Full, no EFFORT block)")
R0 = {"id": "r", "niche": "space", "files": []}
ok(EF.reap_scope(R0) and EF.reap_scope(dict(R0, format="short")) and EF.reap_scope(NM)
   and not EF.reap_scope(dict(R0, niche="GTA 6")) and not EF.reap_scope(dict(R0, format="short", niche="Podcast clips"))
   and not EF.reap_scope(dict(R0, format="headcast")) and not EF.reap_scope(dict(R0, stickman={"aspect": "9:16"}))
   and not EF.reap_scope(dict(R0, doc3d={"aspect": "16:9"})) and not EF.reap_scope(dict(R0, anim_builder=True))
   and not EF.reap_scope(dict(R0, pack=True)) and EF.reap_scope(dict(R0, niche="GTA 6", options={"effort": "fast"})),
   "reap_scope(): catalog / clip styles (Video Reaper tab, chat, NICHE MATCH) have it; Head Cast / stickman / 3D looks, Animation "
   "Builder, the GTA 6 Farm's and the Podcast Reaper card's reaps not yet - unless a choice was saved")
from app.reqtool import DEFAULT_RULES                                   # noqa: E402
ok(EF.exact_rule("No captions.\nShow exact footage of what is said on every line.") and EF.exact_rule("Genau das zeigen, was gesagt wird")
   and EF.exact_rule("des images précises") and not EF.exact_rule(DEFAULT_RULES) and not EF.exact_rule("No captions. Max 1 graphic every 8 s.")
   and not EF.exact_rule(""),
   "exact_rule(): the member's own words asking for exact footage (any of the 7 languages' words); the page's old pre-filled default "
   "is no rule of theirs")

# ================================================================== 3. FASTER on a b-roll video
print("3. Faster on a b-roll video: near soft misses kept, every other miss redone, the 2nd look in ONE batch")
P_FAST = {k: RV._prompt("demo", PLANS[k.split("_", 1)[1]] if k != "console_part" else PLANS["subject"], "b1" if k != "console_part" else "b2",
                        [1, 2, 3] if k != "console_part" else [7, 9], SHEETS, k.endswith("work"), headless=k.startswith("headless"), fast=True)
          for k in P_FULL if k != "console_part"}
ok(all(RV.NEAR_LINE in v and '"near": true (that soft case only' in v for v in P_FAST.values())
   and all(P_FAST[k].replace(RV.NEAR_LINE + "\n", "").replace(RV._NEAR_OUT[1], RV._NEAR_OUT[0]) == P_FULL[k] for k in P_FAST),
   "Faster's prompts = Full's + ONE field (the near line and its key in the answer) - nothing else differs, every variant")
ok(RV.headless_out(P_FAST["console_subject"]) != RV.OUT_HEADLESS and '"near"' in RV.headless_out(P_FAST["console_subject"])
   and RV.headless_out(P_FULL["console_subject"]) == RV.OUT_HEADLESS,
   "the assembly line's own headless run keeps Faster's near field; a Full prompt gets today's answer block")
project("zz_fast", {"effort": "fast"})
F_FAST = review_flow("zz_fast")
ok(F_FAST["split"] == F_FULL["split"], "round 1: the same shots in the same batches, the same reviewers as Full (no lighter first look)")
b1 = open(os.path.join("projects", "zz_fast", "review", "b1.prompt.md"), encoding="utf-8").read() if os.path.exists(
    os.path.join("projects", "zz_fast", "review", "b1.prompt.md")) else ""
nm = {m["id"]: m for m in F_FAST["misses"]}
ok(sorted(i for i, m in nm.items() if m.get("near")) == [3, 6, 7, 10, 12],
   "merge keeps near ONLY on a miss the agent itself called soft (3, 6, 7, 10, 12) - never on the row without a severity (5), a "
   "hard one (8), an ok one")
ok([{k: v for k, v in m.items() if k != "near"} for m in F_FAST["misses"]] == F_FULL["misses"],
   "...and every misses.json row is Full's otherwise (severity, problem, searches, route)")
ok(F_FAST["redo_targets"] == [i for i in F_FULL["redo_targets"] if i not in (3, 10)],
   f"redo: Full's targets minus the near soft misses 3 and 10 ({F_FAST['redo_targets']}) - 6 (a logo), 7 (a similar ship), 5 (no "
   f"severity), 8 (hard, near ignored) are redone as on Full; 12 is a hand-cut shot (rushes) either way")
ok(all(F_FAST["redo_plan"][str(i)] == F_FULL["redo_plan"][str(i)] for i in F_FAST["redo_targets"]),
   "...each redone shot gets exactly Full's searches, avoid list and hard / soft mark")
nj = json.load(open(os.path.join("projects", "zz_fast", "review", "near.json"), encoding="utf-8"))
ok(nj["ids"] == [3, 10] and [r["id"] for r in nj["rows"]] == [3, 10] and EF.near_ids("zz_fast") == [3, 10],
   "review/near.json lists the kept near shots (3, 10) with their problem - studio.effort reads them")
l2 = next((x for x in LAST["zz_fast"].splitlines() if "2nd and last look" in x), "")
ok(F_FAST["look2_ids"] == [i for i in F_FULL["look2_ids"] if i not in (3, 10)] and "--agents 1 -> ONE agent (Faster)" in l2
   and "--agents" not in next((x for x in LAST["zz_full"].splitlines() if "2nd and last look" in x), ""),
   f"the 2nd look: every changed shot, Full's rule ({F_FAST['look2_ids']}), printed with --agents 1 (Full's line: today's)")
ok(len(F_FAST["look2_split"]) == 1 and F_FAST["look2_split"]["b1"] == sorted(F_FAST["look2_ids"]),
   "...in ONE batch, one agent (Full the same since 2026-11-28: one reviewer per 40 shots)")
rv_f = RV._rv(os.path.join("projects", "zz_fast"))                      # (b1 above = the 2nd look's prompt: review_flow's last split)
pl_f = json.load(open(os.path.join("projects", "zz_fast", "plan.json"), encoding="utf-8"))
sh_f = [os.path.abspath(os.path.join(rv_f, f"b1_{j}.jpg")) for j in range(1, len(glob.glob(os.path.join(rv_f, "b1_*.jpg"))) + 1)]
ok(b1 and RV.NEAR_LINE not in b1 and b1 == RV._prompt("zz_fast", pl_f, "b1", sorted(F_FAST["look2_ids"]), sh_f, False),
   "...and the 2nd look asks no 'near' (nothing is redone after it - the stop rule): its prompt is Full's, byte for byte")
ok(F_FAST["marks"] == {k: v for k, v in F_FULL["marks"].items() if k not in ("3", "10")},
   "redo_after marks every redone shot as on Full; the near ones are never marked (a switch to Full can still redo them)")
ok(RV.hard_misses("zz_fast") == RV.hard_misses("zz_full"), "hardmiss / cards take the same shots on both (Faster never touches them)")
o_ = out_of(RV.redo, "zz_fast", [3], False)
ok(EF.near_ids("zz_fast") == [10] and "python -m studio.fetch zz_fast 3" in o_,
   "a near shot named for a redo (the member wants it exact) is redone and leaves review/near.json")
# review 2, finding 1: a back-to-back repeat of the RIGHT subject reads as near to a reviewer (soft: HARD does not list repeats), but
# RULES rejects "the same clip twice in a row" - Faster's backstop redoes it, as Full does; a real near row stays near. 2026-12-02
# (item 3's follow-up): the same for RULES' picture already shown on another row, repeated inside this clip's frame (3, 8, 10, 12,
# 13, 14, 15 - in the words a reviewer uses for it; 13-16 borrow shot 1's source row); 16, the same angle, is a real near row
NR = lambda i, p, f="the Iowa's 16-inch guns firing": {"id": i, "ok": False, "severity": "soft", "near": True, "route": "redo",
                                                       "problem": p, "fix": f}
reg_f = json.load(open(os.path.join("projects", "zz_fast", "sources.json"), encoding="utf-8"))
reg_x = dict(reg_f, **{str(i): reg_f["1"] for i in (13, 14, 15, 16)})
rows_rep = {1: NR(1, "the Iowa at sea, not its 16-inch guns firing"), 2: NR(2, "the same clip as shot 3, twice in a row"),
            4: NR(4, "the Iowa again: a repeat of shot 3's footage"), 5: NR(5, "the Iowa's deck", "not the duplicated clip of shot 4"),
            6: NR(6, "the named ship, but not the bridge the line names", "the Iowa's bridge"),
            7: NR(7, "the right crash site, not the report", "the crash report"),
            8: NR(8, "the same photo as shot 2, shown again inside this clip's frame"),
            10: NR(10, "a picture already shown on another row, inside this clip's frame"),
            12: NR(12, "the Iowa's deck", "a picture of its guns not already seen in the video"),
            3: NR(3, "the same Iowa photo as shot 2, zoomed in"),
            13: NR(13, "the photo from row 5 reappears inside this clip's frame"),
            14: NR(14, "reuses the picture of shot 4 with a slow zoom"),
            15: NR(15, "the Iowa's deck", "a picture of its guns not used before in the video"),
            16: NR(16, "the right ship, the same angle for 8 s, not the bow the line names", "the Iowa from the bow")}
nj0 = open(os.path.join("projects", "zz_fast", "review", "near.json"), encoding="utf-8").read()
with contextlib.redirect_stdout(io.StringIO()):
    tg_rep, keep_rep = RV._near_split("zz_fast", os.path.join("projects", "zz_fast"), rows_rep, sorted(rows_rep), reg_x)
open(os.path.join("projects", "zz_fast", "review", "near.json"), "w", encoding="utf-8").write(nj0)   # (the flow's list back)
ok(tg_rep == [2, 3, 4, 5, 8, 10, 12, 13, 14, 15] and keep_rep == [1, 6, 7, 16] and RV.NEAR_LINE in P_FAST["console_subject"]
   and "the same clip as the shot before / after, or a picture already shown on another row" in RV.NEAR_LINE
   and RV.NEAR_LINE not in json.dumps(P_FULL),
   "a soft near row whose words name a repeat ('the same clip as shot 3, twice in a row', 'a repeat', 'duplicated', 'the same "
   "photo as shot 2', 'a picture already shown on another row', a fix 'not already seen', 'the same Iowa photo', 'reappears', "
   "'reuses', a fix 'not used before') is redone by _near_split, as on Full; 'the named ship, but not the bridge' / 'the right "
   "crash site, not the report' / 'the right ship, the same angle' stay near; Faster's near line says a repeat - "
   "the same clip, a picture already shown on another row - is never near (Full's prompts unchanged)")
# review 2, findings 2 + 3: every near list is pruned of the shots a redo fetches (a switch to Full + the plain redo, an assembly
# part's list too); a shot fixed by hand since leaves near_ids; a Faster redo that keeps EVERY miss as near still writes the ledger
project("zz_fast_sw", {"effort": "fast"})
out_of(RV.split, "zz_fast_sw")
answer("zz_fast_sw")
out_of(RV.merge, "zz_fast_sw")
out_of(RV.redo, "zz_fast_sw", None, False)
SWD = os.path.join("projects", "zz_fast_sw")
sp_sw = os.path.join(SWD, "sources.json")
reg_sw = json.load(open(sp_sw, encoding="utf-8"))
near_before = EF.near_ids("zz_fast_sw")
json.dump(dict(reg_sw, **{"10": dict(reg_sw["10"], id="byhand10", **{"from": 2.0, "to": 7.0})}), open(sp_sw, "w", encoding="utf-8"))
near_hand = EF.near_ids("zz_fast_sw")
json.dump(reg_sw, open(sp_sw, "w", encoding="utf-8"))
ok(near_before == [3, 10] and near_hand == [3] and EF.near_ids("zz_fast_sw") == [3, 10],
   "near_ids: a near shot whose clip changed since (fixed by hand / rushes / fill: another video or window than its row's 'seen') "
   "is no longer 'close, not exact'; the others stay")
os.makedirs(os.path.join(SWD, "review", "p1"), exist_ok=True)                 # (an assembly part's list of the same shots)
json.dump({"ids": [3, 10], "rows": [{"id": 3}, {"id": 10}]}, open(os.path.join(SWD, "review", "p1", "near.json"), "w", encoding="utf-8"))
out_of(EF.main, ["zz_fast_sw", "full"])
o_ = out_of(RV.redo, "zz_fast_sw", None, False)
ok(EF.for_project("zz_fast_sw") == "full" and re.search(r"python -m studio\.fetch zz_fast_sw \S*\b3\b", o_)
   and re.search(r"python -m studio\.fetch zz_fast_sw \S*\b10\b", o_) and EF.near_ids("zz_fast_sw") == []
   and EF.near_line("zz_fast_sw") == "",
   "a switch to Full + the plain redo merge printed: the near shots are redone and leave review/near.json AND review/p1/near.json "
   "- the final report no longer calls them 'close, not exact'")
json.dump({"ids": [7]}, open(os.path.join(SWD, "review", "p1", "near.json"), "w", encoding="utf-8"))
json.dump({"ids": [8]}, open(os.path.join(SWD, "review", "near.json"), "w", encoding="utf-8"))
out_of(RV.split, "zz_fast_sw")
ok(not os.path.exists(os.path.join(SWD, "review", "near.json")) and not os.path.exists(os.path.join(SWD, "review", "p1", "near.json")),
   "a new full review round at the root drops the assembly parts' near lists too (review/p<K>/near.json)")
project("zz_fast_alln", {"effort": "fast"})
ALD = os.path.join("projects", "zz_fast_alln")
reg_a = json.load(open(os.path.join(ALD, "sources.json"), encoding="utf-8"))
reg_a["11"] = yt(11, "vid11")                                            # (footage on every shot: no "no footage" miss to redo)
json.dump(reg_a, open(os.path.join(ALD, "sources.json"), "w", encoding="utf-8"))
shutil.copy(BASE, os.path.join(ALD, "media", "shot_11.mp4"))
out_of(RV.split, "zz_fast_alln")
answer("zz_fast_alln", {3: ROWS[3], 10: ROWS[10]})
out_of(RV.merge, "zz_fast_alln")
o_ = out_of(RV.redo, "zz_fast_alln", None, False)
T_a = EF.totals("zz_fast_alln")
ok("no shot to redo" in o_ and EF.near_ids("zz_fast_alln") == [3, 10]
   and T_a["steps"]["redo"] == {"agents": 0, "minutes": 0, "runs": 0, "near": 2}
   and any(x.split()[:4] == ["redo", "2", "near", "kept"] for x in EF.ledger_lines("zz_fast_alln")),
   "a Faster redo that keeps EVERY miss as near (no redo runs) still counts them in the ledger: steps.redo near 2, no run, no "
   "minutes - studio.effort report's 'redo near'")
project("zz_fast_exact", {"effort": "fast", "rules": "No captions.\nShow exact footage of what is said on every line."})
F_EX = review_flow("zz_fast_exact")
ok(F_EX["redo_targets"] == F_FULL["redo_targets"] and not EF.near_ids("zz_fast_exact"),
   "the member's rules ask for exact footage: Faster redoes the near misses too (= Full's targets, no near.json)")
asm = {}
project("zz_fast_asm", {"effort": "fast"})
asm["batches"], asm["state"] = assembly_look2("zz_fast_asm", F_FULL["look2_ids"])
ok(len(asm["batches"]) == 1 and asm["batches"]["b1"] == sorted(F_FULL["look2_ids"]) and asm["state"] == "look2",
   "the assembly line on Faster: a part's 2nd look of 6 changed shots = ONE batch (Full the same since 2026-11-28 - the golden copy)")
L_ = {s: AS.Line.__new__(AS.Line) for s in ("zz_fast_asm", "zz_full_asm")}
for s, ln in L_.items():
    ln.slug = s
ok("effort FASTER" in (L_["zz_fast_asm"].effort_note() or "") and L_["zz_full_asm"].effort_note() is None,
   "the assembly line's start log says Faster runs (Full: no extra line - today's log)")
RV.split("zz_fast")
ok(not os.path.exists(os.path.join("projects", "zz_fast", "review", "near.json")),
   "a new full review round drops the round before's near list (its own redo writes a new one)")
# a 2nd look after fixes by hand / rushes / fill and NO redo (merge's line: "then the 2nd and last look at every shot that changed")
for sl, eff in (("zz_hand_full", "full"), ("zz_hand_fast", "fast")):
    project(sl, {"effort": eff})
    out_of(RV.split, sl)
    answer(sl)
    out_of(RV.merge, sl)
    out_of(RV.split, sl, [2, 4, 6, 7, 8, 10])
ph = open(os.path.join("projects", "zz_hand_fast", "review", "b1.prompt.md"), encoding="utf-8").read()
ok(batches("zz_hand_full") == {"b1": [2, 4, 6, 7, 8, 10]} and batches("zz_hand_fast") == {"b1": [2, 4, 6, 7, 8, 10]}
   and RV.NEAR_LINE not in ph,
   "a 2nd look after fixes by hand (no redo): ONE batch on Faster, no 'near' asked - and on Full (one reviewer per 40 shots, "
   "2026-11-28)")
project("zz_fast_part", {"effort": "fast"})
RV.SUB = "p1"                                                            # (an assembly part's folder: review/p1)
try:
    out_of(RV.split, "zz_fast_part", [1, 2, 3, 4, 5, 6], None, True)
    bp = batches("zz_fast_part")
    pp = open(os.path.join(RV._rv(os.path.join("projects", "zz_fast_part")), "b1.prompt.md"), encoding="utf-8").read()
finally:
    RV.SUB = ""
ok(len(bp) == 1 and RV.NEAR_LINE in pp, "an assembly part's first look (its ids, no full round in its folder yet) is round 1: Full's "
                                        "batches (ONE for 6 shots since 2026-11-28), and Faster asks 'near' there")
SND_FAST = {str(s): RQ.sound_block({"slug": "zz", "options": {"sfx": True, "effort": "fast"}, "audio_seconds": s}) for s in (240, 600, 900)}
ok(SND_FAST == SND["sound_block"] and all(SDN.ranges_for("long", s) == SND["ranges"][str(s)] for s in (240, 360, 480, 600, 900)),
   "sound: the SOUND block and the range split are Full's on Faster (3 range designers over 6 min - one would be slower)")

# ================================================================== 4. the ledger
print("4. the ledger: what each effort costs, measured (projects/<slug>/effort.json)")
L_full = json.load(open(os.path.join("projects", "zz_full", "effort.json"), encoding="utf-8"))
L_fast = json.load(open(os.path.join("projects", "zz_fast", "effort.json"), encoding="utf-8"))
steps = lambda L: [(e["step"], e.get("do")) for e in L["events"]]
ok(L_full["effort"] == "full" and L_fast["effort"] == "fast" and ("review", "split") in steps(L_full) and ("review", "merge") in steps(L_full)
   and ("redo", "start") in steps(L_full) and ("redo", "done") in steps(L_full) and ("look2", "split") in steps(L_full),
   "every step that starts agents writes its event, on Full too (and Full's golden copies above were checked with the ledger on)")
T_full, T_fast = EF.totals("zz_full"), EF.totals("zz_fast")
ok(T_full["steps"]["review"]["agents"] == 1 and T_full["steps"]["look2"]["agents"] == 1 and T_fast["steps"]["look2"]["agents"] >= 1
   and T_fast["steps"]["redo"]["near"] == 2 and T_fast["steps"]["redo"]["shots"] >= 7 and T_full["steps"]["redo"]["shots"] == 9,
   "totals(): agent runs per step (review 1 / 2nd look 1 on Full - one reviewer per 40 shots since 2026-11-28, they were 2 / 2; "
   "the 2nd look 1 on Faster), redo shots, near kept")
ok(any("LEDGER" in x and "FAST" in x for x in EF.ledger_lines("zz_fast")) and any(x.strip().startswith("look2") for x in EF.ledger_lines("zz_fast")),
   "ledger_lines(): the totals in a few console lines")
ok(T_full["steps"]["review"].get("misses") == len(F_FULL["misses"]) and T_full["span"] >= 0,
   "totals(): a merge's misses counted once (its last merge), the ledger's span on the clock")
o_ = out_of(EF.main, ["report", "zz_full", "zz_fast"])
row = lambda lab: next((x.split() for x in o_.splitlines() if x.startswith(lab + " ")), [])
ok("EFFORT REPORT" in o_ and row("effort")[-2:] == ["FULL", "FAST"] and row("look2 agents")[-2:] == ["1", "1"]
   and row("redo near")[-2:] == ["-", "2"] and row("clock, ledger span (min)") and row("near shots kept now"),
   "python -m studio.effort report <full> <fast>: the two ledgers side by side (the 2nd look's agents 1 vs 1 now, the near shots kept "
   "at the redo) - Papa Tahibou TALL's 2-video test")
ok("EXIT" in out_of(EF.main, ["report"]) and "EXIT" in out_of(EF.main, ["report", "zz_no_such_project"]),
   "report: usage without a slug; an unknown project refuses")
EF.ledger("zz_no_such_project", "review", do="split", agents=3)
open(os.path.join("projects", "zz_fast", "effort.json"), "w").write("{broken")
EF.ledger("zz_fast", "review", do="split", agents=1)
ok(not os.path.exists(os.path.join("projects", "zz_no_such_project")) and EF.totals("zz_fast")["steps"]["review"]["agents"] == 1,
   "a write never raises: no project = nothing written; a broken ledger starts again")

# ================================================================== 5. FASTER on the Video Reaper
print("5. Faster on the Video Reaper: the study of 2 videos, the Faster protocol, nothing removed")


def with_effort(sid, effort):
    """request.json with this saved choice (None = no choice: the key goes)"""
    r = json.load(open(U.path(sid, "request.json"), encoding="utf-8"))
    o = dict(r.get("options") or {})
    o.pop("effort", None)
    if effort:
        o["effort"] = effort
    if o:
        r["options"] = o
    else:
        r.pop("options", None)
    json.dump(r, open(U.path(sid, "request.json"), "w", encoding="utf-8"))
    return r


def study_now():
    lens = {"zz_one240": 240.0, "zz_one400": 400.0, "zz_one720": 720.0}
    dur, out = RP._dur, {}
    RP._dur = lambda f: next((v for k, v in lens.items() if os.sep + k + os.sep in f), 60.0)
    try:
        for sid in ("zz_channel", "zz_one240", "zz_one400", "zz_one720"):
            r = json.load(open(U.path(sid, "request.json"), encoding="utf-8"))
            out[sid] = [[n, os.path.relpath(v, U.path(sid)).replace("\\", "/"), at, ln] for n, v, at, ln in RP._study_refs(r)]
    finally:
        RP._dur = dur
    return out


for sid in ("zz_channel", "zz_one240", "zz_one400", "zz_one720"):
    with_effort(sid, "full")
ok(json.loads(json.dumps(study_now())) == REAP["study"], "a saved Full = the golden study list (3 videos; 8 min whole; 3 windows)")
for sid in ("zz_channel", "zz_one240", "zz_one400", "zz_one720"):
    with_effort(sid, "fast")
SF = study_now()
ok([x[0] for x in SF["zz_channel"]] == ["v1_w1", "v1_w2", "v2_w1", "v2_w2"] and [x[0] for x in SF["zz_one240"]] == ["ref"]
   and [x[0] for x in SF["zz_one400"]] == ["ref_open", "ref_mid"] and [x[0] for x in SF["zz_one720"]] == ["ref_open", "ref_mid"],
   "Faster's study: the top 2 videos' first 2 windows; one reference whole up to 5 min, else its opening + middle (never the ending)")
ok(SF["zz_one720"] == REAP["study"]["zz_one720"][:2], "...the same opening + middle windows as Full's (offsets, lengths)")
rq = json.load(open(U.path("zz_one720", "request.json"), encoding="utf-8"))
ff = RP.precision_flow(rq)
ok(ff.startswith("PRECISION PROTOCOL - FASTER") and "pick zz_one720 --n 3" in ff and "top 2 videos" in ff and "name:start:dur:10" in ff
   and "NEVER remove a device" in ff and "CLOSE - <what still" in ff and "NEVER lighter on Faster" in ff and "{" in ff and "}" in ff,
   "PRECISION_FLOW on Faster: 3 videos analysed, 2 studied, 4 fps unless an entrance spans 2 frames or fewer, ONE compare round, a "
   "device still OFF = CLOSE - why (never removed), the never-lighter list, the devices.json layout")
ok('BREAKDOWN.md\'s "## Looks" gives ONE line per studied video' in ff and '"vN: kept - <why it stays although its look differs>"' in ff
   and 'words on screen in "double quotes"' in ff and 'No "?" of doubt' in ff and "in quotes. No" not in ff,
   "(2026-11-15 review 3) PRECISION_FLOW on Faster: one look = BREAKDOWN.md's \"## Looks\" lines (one per studied video, the 3 forms), "
   "words on screen in \"double quotes\", only a '?' of doubt is refused - the same words as Full's")
with_effort("zz_one720", None)
ok(RP.precision_flow(json.load(open(U.path("zz_one720", "request.json"), encoding="utf-8"))) == RP.PRECISION_FLOW.format(id="zz_one720")
   and RP.PRECISION_FLOW.format(id="zz_reap") == REAP["precision_flow"],
   "no choice / Full: today's PRECISION_FLOW, byte for byte (the golden copy)")
nmr = dict(json.load(open(U.path("zz_channel", "request.json"), encoding="utf-8")), base_style="deepdive", niche_refs=["https://youtu.be/x"])
ok(len(RP._study_refs(nmr)) == 6 and RP.precision_flow(nmr) == RP.PRECISION_FLOW.format(id="zz_channel"),
   "a NICHE MATCH reap saved as Faster still studies 3 videos with Full's protocol")
rc = json.load(open(U.path("zz_channel", "request.json"), encoding="utf-8"))
os.makedirs(U.path("zz_channel", "research"), exist_ok=True)
rowq = "| 1 | 0.0 | 2.0 | cut | 3 | ? | ? | ? | ? |"
rowf = "| 1 | 0.0 | 2.0 | cut | 3 | footage - a road, pan | - | - | - |"
open(U.path("zz_channel", "research", "SHOTLIST.md"), "w", encoding="utf-8").write(
    "# SHOT LIST\n\n" + "".join(f"## {n} (1 shots)\n\n{rowf}\n\n" for n in ("v1_w1", "v1_w2", "v2_w1", "v2_w2")) + f"## v3_w1 (1 shots)\n\n{rowq}\n")
pf = [x for x in RP.precision(rc) if "SHOTLIST" in x]
ok(not pf, "Faster: a '?' row of a 3rd video studied before the switch never blocks done; one-line plain-footage rows pass")
open(U.path("zz_channel", "research", "SHOTLIST.md"), "a", encoding="utf-8").write(f"\n## v2_w2b\n\n## v1_w1 (again)\n\n{rowq}\n")
ok(any("still '?'" in x for x in RP.precision(rc)), "...a '?' in a studied reference still does")
with_effort("zz_channel", "full")
ok(any("still '?'" in x for x in RP.precision(json.load(open(U.path("zz_channel", "request.json"), encoding="utf-8")))),
   "Full: every '?' row counts, as today")
# compare: one round on Faster (its print), today's on Full
cd = "zz_cmp"
os.makedirs(U.path(cd, "ref"), exist_ok=True)
shutil.copy(BASE, U.path(cd, "ref", "ref.mp4")); shutil.copy(BASE, U.path(cd, "preview.mp4"))
os.makedirs(U.path(cd, "research"), exist_ok=True)
json.dump({"devices": [{"name": "title pop", "template": "zz_cmp_title", "ref": "ref@2.0", "seen": ["ref@2.0", "ref@5.0"], "ours": 2.0,
                        "dur": 0.4}]}, open(U.path(cd, "research", "devices.json"), "w", encoding="utf-8"))
rcm = {"id": cd, "name": cd, "niche": "test", "files": ["ref/ref.mp4"], "status": "running", "created": 1.0}
json.dump(rcm, open(U.path(cd, "request.json"), "w", encoding="utf-8"))
o_full = out_of(RP.compare, rcm)
o_fast = out_of(RP.compare, dict(rcm, options={"effort": "fast"}))
ok("compare_01.jpg" in o_full and "FASTER" not in o_full and "FASTER: ONE compare round" in o_fast and "compare_01.jpg = title pop" in o_fast
   and "never removed" in o_fast, "compare: Full prints today's lines; Faster adds the one-round rule and which page shows which device")
ok("named to the member" not in o_fast and "second compare on Full effort" in o_fast and "never a list" in o_fast,
   "(2026-11-15 review 2) compare's Faster line - the last word before the member message - never has the CLOSE devices named to "
   "the member: ONE plain line that the graphics kept CLOSE get a second compare on Full effort (step 6)")
# done's MATCH.md check on Faster: a device still OFF after the one round is never accepted (nor removed): CLOSE - why lets it pass
tp = U.path(cd, "theme.py")
open(tp, "w", encoding="utf-8").write("def zz_cmp_title(ctx, t0, dur, **p):\n    return None\n\n\nTEMPLATES = [zz_cmp_title]\n")
old_t = time.time() - 120                                                # (older than the compare: the compare counts)
for f in (tp, U.path(cd, "preview.mp4"), U.path(cd, "research", "devices.json")):
    os.utime(f, (old_t, old_t))
rcf = dict(rcm, options={"effort": "fast"})
mp_ = U.path(cd, "research", "MATCH.md")
open(mp_, "w", encoding="utf-8").write("title pop: OFF - the pop is slower\n")
off_ = [x for x in RP.precision(rcf) if "MATCH.md" in x]
open(mp_, "w", encoding="utf-8").write("title pop: CLOSE - the pop is 2 frames slower, the font's closest free match\n")
close_ = [x for x in RP.precision(rcf) if "MATCH.md" in x]
ok(any("is OFF" in x for x in off_) and not close_ and RP._fast(rcf),
   "Faster: done still refuses a device OFF after the one compare round; 'CLOSE - why' passes - the device stays in theme.py")

# ================================================================== 6. the EFFORT blocks + the CLI
print("6. the EFFORT blocks (app.status show / app.reaper show) and python -m studio.effort")
from app import status as STA                                           # noqa: E402
STA.PROJ = os.path.join(TMP, "projects")
o_ = out_of(STA.main, ["show", "zz_fast"])
ok("EFFORT: FASTER" in o_ and '"near"' in o_ and "ONE batch, one agent" in o_ and "everything else as on Full" in o_ and "LEDGER" in o_,
   "app.status show, a Faster request: which one runs + its 3 changes, what stays, the ledger's totals")
eb_ = o_[o_.index("EFFORT: FASTER"):].split("=" * 72)[0].rstrip("\n").split("\n")
ok(len(eb_[0]) > 200 and all(x.startswith(("  Near shots", "  The member's RULES", "  NICHE MATCH", "  LEDGER", "    ")) for x in eb_[1:]),
   "...the choice in ONE line (DECISIONS E: no question, which one runs and what it changes); the lines after it are this "
   "request's facts (the ledger)")
ok(o_.index("SOUND: WITH") < o_.index("EFFORT: FASTER"), "...right after the SOUND block")
project("zz_ask")
o_ = out_of(STA.main, ["show", "zz_ask"])
eb_ask = o_[o_.index("EFFORT:"):].split("=" * 72)[0] if "EFFORT:" in o_ else ""
ok("EFFORT: FULL - decided by itself (the member never chose" in eb_ask and "ASK THE MEMBER" not in o_ and EF.ASK not in o_
   and "NOT CHOSEN" not in o_ and "python -m studio.effort zz_ask full|fast" in eb_ask and "Never ask the member" in eb_ask,
   "no choice saved (chat / before this update): the brain decides by itself (2026-12-01, the owner's yes) - Full while nothing "
   "slowed the video, never a question; the member's own words still win (the command is in the block)")
project("zz_full_shown", {"effort": "full"})
o_ = out_of(STA.main, ["show", "zz_full_shown"])
ok("EFFORT: FULL - the member chose" in o_ and "ASK" not in o_.split("EFFORT:")[1], "a saved Full: one line, no question")
project("zz_ap", {"autopilot": True})
ok("EFFORT" not in out_of(STA.main, ["show", "zz_ap"]), "an Autopilot request: no EFFORT block yet (Full)")
o_ = out_of(EF.main, ["zz_ask", "fast"])
ok(EF.for_project("zz_ask") == "fast" and "FAST saved" in o_ and "EFFORT: FASTER" in o_, "studio.effort <slug> fast saves it and prints the block")
o_ = out_of(EF.main, ["show", "zz_ask"])
ok("EFFORT: FASTER" in o_ and "ASK THE MEMBER" not in o_, "...and it is never asked again")
project("zz_switch", {"effort": "fast"})
os.makedirs(os.path.join("projects", "zz_switch", "review"), exist_ok=True)
json.dump({"ids": [3, 10]}, open(os.path.join("projects", "zz_switch", "review", "near.json"), "w"))
o_ = out_of(STA.main, ["done", "zz_switch", "zz_switch/out/zz_switch.mp4"])
ok("FASTER: 2 shot(s) kept close, not exact" in o_ and "3, 10" in o_,
   "app.status done names the near shots for the final report (one plain line: close, not exact)")
o_ = out_of(EF.main, ["set", "zz_switch", "full"])
ok(EF.for_project("zz_switch") == "full" and "python -m studio.review redo zz_switch 3,10 --detach" in o_,
   "a switch Faster -> Full after the redo prints the redo of the near shots (then their 2nd look)")
ok("EXIT" in out_of(EF.main, ["zz_ap", "fast"]) and EF.saved(json.load(open(os.path.join("projects", "zz_ap", "job.json")))) is None,
   "set refuses a request that has no choice yet (Autopilot)")
ok("EXIT" in out_of(EF.main, ["zz_ask", "turbo"]) and "EXIT" in out_of(EF.main, ["zz_nothing_at_all"]), "a bad value / an unknown request: usage")
PK = os.path.join(ROOT, "library", "style_pack", "apex_tier", "request.json")
pk0 = open(PK, "rb").read() if os.path.exists(PK) else None
ok(pk0 is None or ("EXIT" in out_of(EF.main, ["apex_tier", "fast"]) and open(PK, "rb").read() == pk0),
   "a built-in style pack is no request of the member's: set refuses and never writes under library/")
rr = {"id": "zz_reapask", "name": "zz", "niche": "space", "notes": "", "files": [], "status": "waiting", "created": 1.0}
os.makedirs(U.path("zz_reapask"), exist_ok=True)
json.dump(rr, open(U.path("zz_reapask", "request.json"), "w", encoding="utf-8"))
ok("ASK THE MEMBER" in EF.reap_block(rr) and "python -m studio.effort zz_reapask full|fast" in EF.reap_block(rr),
   "a reap without a choice: ASK THE MEMBER once")
o_ = out_of(EF.main, ["zz_reapask", "fast"])
rr2 = json.load(open(U.path("zz_reapask", "request.json"), encoding="utf-8"))
ok(EF.saved(rr2) == "fast" and "EFFORT: FASTER" in EF.reap_block(rr2), "studio.effort <reaper id> fast saves request.json options.effort")
eb2 = EF.reap_block(rr2)
ok("which devices are CLOSE" not in eb2 and "second compare on Full effort" in eb2 and "never a list" in eb2 and "never" in eb2
   and "named to the member" not in (EF.__doc__ or "") and "second compare on Full effort" in (EF.__doc__ or ""),
   "(2026-11-15 review 2) the reap's Faster EFFORT block and python -m studio.effort's usage text: one plain line that the graphics "
   "kept CLOSE get a second compare on Full effort - never which devices are CLOSE (step 6)")
o_ = out_of(RP.main, ["show", "zz_reapask"])
ok("PRECISION PROTOCOL - FASTER" in o_ and "EFFORT: FASTER" in o_ and o_.index("PRECISION PROTOCOL") < o_.index("EFFORT: FASTER"),
   "app.reaper show, a Faster reap: the Faster protocol, then its EFFORT block")
os.makedirs(U.path("zz_reapfull"), exist_ok=True)
json.dump(dict(rr, id="zz_reapfull", options={"effort": "full"}), open(U.path("zz_reapfull", "request.json"), "w", encoding="utf-8"))
o_s, o_sf = out_of(RP.main, ["start", "zz_reapask"]), out_of(RP.main, ["start", "zz_reapfull"])
ok("(Faster: the top 2 videos studied shot by shot, one compare round - no device is ever removed.)" in o_s
   and "PRECISION PROTOCOL: every shot" in o_sf and "Faster" not in o_sf,
   "app.reaper start: a Faster reap's line names its lighter study; a Full one prints today's line")
ok(EF.reap_block(dict(rr, niche="GTA 6")) == "" and EF.reap_block(dict(rr, format="headcast")) == "" and "EFFORT: FULL" in EF.reap_block(NM),
   "app.reaper show: no block for the GTA 6 Farm's / a Head Cast look (later); a NICHE MATCH reap: always Full")
ok(EF.block(rr2) == EF.reap_block(rr2) and EF.block(J(effort="fast"), "s") == EF.video_block("s", J(effort="fast")),
   "block(): a request.json -> the reap block, a job.json -> the video block")

# ================================================================== 7. the save APIs (Flask's test client - never the real studio)
print("7. the save APIs: /api/upload and /api/reaper store the choice (absent / full / fast / junk)")
from app import server, jobs                                            # noqa: E402
jobs.PROJ = os.path.join(TMP, "projects")
c = server.app.test_client()
H = {"Origin": "http://localhost"}
AUD = os.path.join(TMP, "v.mp3")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-t", "2", "-i", "anullsrc=r=44100:cl=mono", AUD], check=True)
for val, want in ((None, None), ("full", "full"), ("fast", "fast"), ("Faster", "fast"), ("turbo", "full"), ("", None)):
    d = {"style": "documentary", "title": f"effort {val}", "audio": (open(AUD, "rb"), "v.mp3")}
    if val is not None:
        d["effort"] = val
    res = c.post("/api/upload", data=d, headers=H, content_type="multipart/form-data")
    d["audio"][0].close()
    jj = res.get_json() or {}
    saved_ = json.load(open(os.path.join(TMP, "projects", jj["slug"], "job.json"), encoding="utf-8"))["options"].get("effort") if jj.get("slug") else "?"
    ok(res.status_code == 200 and saved_ == want, f"POST /api/upload effort={val!r} -> options.effort {want!r} (got {saved_!r})")
for val, want in ((None, None), ("full", "full"), ("fast", "fast"), ("junk", "full")):
    d = {"name": f"Reap {val}", "niche": "space", "rules": "No captions.", "video": (open(BASE, "rb"), "ref.mp4")}
    if val is not None:
        d["effort"] = val
    res = c.post("/api/reaper", data=d, headers=H, content_type="multipart/form-data")
    d["video"][0].close()
    jj = res.get_json() or {}
    o2 = (json.load(open(U.path(jj["id"], "request.json"), encoding="utf-8")).get("options") or {}) if jj.get("id") else {}
    ok(res.status_code == 200 and o2.get("effort") == want and o2.get("rules") == "No captions.",
       f"POST /api/reaper effort={val!r} -> options.effort {want!r}, the rules kept (got {o2.get('effort')!r})")

# ================================================================== 8. the page
print("8. the page: one visible two-choice box per form, Full pre-selected, keys in 7 languages")
SRC = os.path.join(ROOT, "app", "static")
js = open(os.path.join(SRC, "effortpick.js"), encoding="utf-8").read()
html = open(os.path.join(SRC, "index.html"), encoding="utf-8").read()
code = re.sub(r"/\*.*?\*/", "", js, flags=re.S)
ok('v: prev ? prev.v : "full"' in js and "localStorage" not in code and "sessionStorage" not in code
   and not re.search(r"\b(confirm|alert|prompt)\(", code),
   "effortpick.js: Full at every load (never stored), no confirm() / alert() / prompt()")
ok(not re.search(r"(?<![\w-])(left|right)\s*:", code) and not re.search(r"(margin|padding|border)-(left|right)", code)
   and "border-inline-start" in code and "text-align:start" in code and "margin-inline-start" in code,
   "...logical CSS only (Arabic mirrors by itself)")
cols = re.findall(r"#[0-9a-fA-F]{3,8}\b", re.sub(r"var\(--[\w-]+,#[0-9a-fA-F]{3,8}\)", "", code))
ok(not cols and "var(--acc,#ffd23f)" in code and "var(--panel,#10131b)" in code,
   "...every colour a token with its Classic fallback (the Night look follows); the accent is yellow (Sound: cyan, Rules: lime)")
keys = sorted(set(re.findall(r"""\bth?\(\s*["']([\w.]+)["']""", code)))
ok(keys == sorted(f"effpick.{k}" for k in ("title", "hint", "recommended", "video.full", "video.full_sub", "video.fast",
                                            "video.fast_sub", "reap.full", "reap.full_sub", "reap.fast", "reap.fast_sub",
                                            "reap.note", "chip")),
   f"...literal keys only, a set per form (video / reap) and its own chip key ({len(keys)})")
lang = {lg: json.load(open(os.path.join(SRC, "i18n", f"{lg}.json"), encoding="utf-8")) for lg in ("en", "de", "es", "pt-BR", "fr", "nl", "ar")}
ok(all(all(str(lang[lg].get(k) or "").strip() for k in keys) for lg in lang), "every key in all 7 language files, none empty")
en = lang["en"]
ok("a few shots may show the right subject at a slightly different moment" in en["effpick.video.fast_sub"]
   and "uses less of your Claude plan" in en["effpick.video.fast_sub"] and "Fewer checking agents" in en["effpick.video.fast_sub"]
   and "Studies 2 of the videos instead of 3 and compares once" in en["effpick.reap.fast_sub"]
   and "close instead of exact" in en["effpick.reap.fast_sub"] and "slider" in en["effpick.reap.note"]
   and not re.search(r"\d+\s*(min|minutes|%)", " ".join(en[k] for k in keys)),
   "the words say what Faster gives up (video / reap), the reap box tells the slider from the effort, no minute numbers yet")
cat = html[html.index('<div class="aibox" data-k="cat"></div>'):html.index('id="go"')]
rea = html[html.index('id="rnotes"'):html.index('id="rgo"')]
ok('<div class="effbox" data-k="cat" data-kind="video" data-focus="effort"></div>' in cat and cat.index("effbox") < cat.index("rulesbox")
   and '<div class="effbox" data-k="reaper" data-kind="reap"></div>' in rea and rea.index("effbox") < rea.index("rulesbox"),
   "index.html: the box on the Style catalog form and on the Video Reaper form, near the send button (above the folded rules box)")
ok('EffortPick.add(fd,"cat")' in html and 'EffortPick.add(fd,"reaper")' in html and '<script src="/static/effortpick.js"></script>' in html
   and html.count("EffortPick.chip(") == 2 and 'if (b && b.kind === "video" && !b.set) return;' in code and "b.set = true;" in code,
   "...both send buttons post the choice - HOME's video box only once the member clicked one (2026-12-01 review: Full shown and "
   "never clicked = no choice saved, the brain decides; the reap box always posts); the script is loaded; a 'Faster' chip on My "
   "videos and on My styles")
g = c.get("/static/effortpick.js")
ok(g.status_code == 200 and b"EffortPick" in g.data and b'data-kind="reap"' in c.get("/").data, "the studio serves the script and the page with the boxes")

# ================================================================== 9. the skills, CLAUDE.md, What's new
print("9. the skills, CLAUDE.md, What's new")
rd = lambda *p: open(os.path.join(ROOT, *p), encoding="utf-8").read()
mv, vr, sd, core = rd(".claude", "skills", "make-video", "SKILL.md"), rd(".claude", "skills", "video-reaper", "SKILL.md"), \
    rd(".claude", "skills", "sound-design", "SKILL.md"), rd("CLAUDE.md")
bq_ = os.path.join(ROOT, ".claude", "skills", "batch-queue", "SKILL.md")   # 2026-11-15: the Batch queue is a skill of its own
bq_ = rd(bq_) if os.path.isfile(bq_) else ""
ok("## Effort: Full vs Faster" in mv and "When the member never chose, the brain decides; Claude never overrides it" in mv
   and EF.ASK.strip('"') not in mv and "studio.effort <slug> full|fast" in mv and "Never lighter on Faster" in mv
   and "the brain decides it by itself - never asked" in bq_ and "ask ONCE, at the start of the queue" not in bq_ and "(Faster: a near one" in mv,
   "make-video: its Effort section (the 2 modes, the brain's rule when the member never chose - no question any more, the floors), "
   "the line-check note; the batch-queue skill: the effort is no question at the queue's start either (2026-12-01)")
fv_ = next((x for x in mv.splitlines() if x.startswith("- **Faster** =")), "")
# (2026-12-02 review) ...and a Faster the BRAIN decided by itself (studio/brain.py came to main after this item was built): its
# EFFORT block, the ONE [brain] line the step that records it prints and the assembly line's start note - the last two still named
# the one-batch 2nd look as Faster's own change. A footage run cut short = Faster by itself (brain_selftest has the rule: here
# only the words)
project("zz_brain_fast")
open(os.path.join("projects", "zz_brain_fast", "fetch_times.jsonl"), "w", encoding="utf-8").write(json.dumps(
    {"what": "fetch", "started": 1000.0, "ended": 1900.0, "active": 600, "n": 12, "how": "stopped by hand (Ctrl+C)"}) + "\n")
from studio import brain as BR_                                         # noqa: E402
bb_, said_ = EF.video_block("zz_brain_fast", EF.project_job("zz_brain_fast")), []   # (the block only reads: nothing recorded yet)
BR_.effort("zz_brain_fast", record=True, say=said_.append)              # a step starts: the decision recorded, said once
L_["zz_brain_fast"] = AS.Line.__new__(AS.Line)
L_["zz_brain_fast"].slug = "zz_brain_fast"
an_ = [L_[s].effort_note() or "" for s in ("zz_fast_asm", "zz_brain_fast")]
ok("(3) the 2nd look covers every changed shot in ONE batch - one agent - as on Full since 2026-11-28" in fv_
   and "Full too since 2026-11-28" in EF.video_block("zz_fast", {"options": {"effort": "fast"}})
   and "EFFORT: FASTER - decided by itself" in bb_ and "Full too since 2026-11-28" in bb_
   and len(said_) == 1 and "Faster effort from here, by itself" in said_[0] and "as on Full since 2026-11-28" in said_[0]
   and "changed shots in ONE batch" not in said_[0]
   and "the member's choice" in an_[0] and "by itself" in an_[1] and all("ONE batch (as on Full since 2026-11-28)" in x for x in an_),
   "(2026-11-29 review) make-video's Faster bullet and the EFFORT: FASTER line say the 2nd look is the same on Full since "
   "2026-11-28 (one reviewer per 40 shots on every round, the token audit's S9) - no Faster-only claim left there; (2026-12-02 "
   "review) nor where the brain turned Faster by itself: its EFFORT block, its [brain] line and the assembly line's start note "
   f"({(said_ or ['-'])[0][-150:]!r})")
ok("## Effort: Full vs Faster - the Video Reaper" in vr and "never removed" in vr and "ALWAYS runs Full" in vr and "(Faster - only when the member chose it" in vr,
   "video-reaper: its Effort section + the Faster note next to 'never skip a step to be fast'")
fb_ = vr[vr.find("- **Faster** ="):][:vr[vr.find("- **Faster** ="):].find("\n")]
ok(fb_ and "named to the member" not in fb_ and "second compare on Full effort" in fb_ and "never a list" in fb_,
   "(2026-11-15 review 2) video-reaper's Faster bullet says step 6's one plain line - never the CLOSE devices named to the member")
ok("keeps this same sound pass" in sd, "sound-design: one line - Faster keeps the same sound pass")
ok("Its EFFORT block (Full effort / Faster" in core, "CLAUDE.md: one short line in 'Catalog page + Claude console' step 1")
wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
_ids = [e["id"] for e in wn]                     # newer feature entries may sit above it (2026-11-13: HOME) - never below a Fix
_fix = min([i for i, e in enumerate(wn) if str(e.get("title", "")).startswith(("Fix:", "Fixes:"))] or [len(wn)])
_e = wn[_ids.index("2026-11-12-effort-modes")] if "2026-11-12-effort-modes" in _ids else {}
ok(_e and _ids.index(_e["id"]) < _fix and "Full effort (recommended)" in " ".join(_e["items"])
   and _e["try"].startswith("Send a request with Faster on a video where speed matters more than every shot being perfect")
   and not any(x in json.dumps(_e) for x in (".py", "studio.", "/api/", "options.")),
   "What's new: the entry among the features on top (above every Fix), plain words (the two choices, Full recommended, what Faster "
   "gives up), its try line")

os.chdir(ROOT)                                                           # (Windows never removes the folder a process stands in)
shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)")
