"""Shot plan by parallel planner agents (studio/plan_agents.py) + the planner's shared checks (studio/plan_gemini.py prepare / finish):
seams at beats / pauses, the prompts, NOT DONE, merge == make_plan, the seam drop, no "the topic", shot-length limits, a built-in
style's own devices, the lock allow, the headless run, app/jobs.py s_plan's choice and the graphics pass (graphics / graphics-merge:
the plan's own checks strict, spelled-out numbers, the LATEST plan.json, kinds never change, NOT DONE / --partial, while a fetch
runs, progress.note), the subject call's whole answer before its 2-word cut (plan "subject_full": footage round 3, gap 14(e)), a
line no camera filmed (gap 32: the house rule; the merge's finish marks it - plan "nofilm", fossil searches, an image shot), the
member's rules + remembered taste (Reaper Intelligence Phase 1, 2026-11-23: Gemini's prompt ends with them after its .format -
byte for byte without them or with the taste off -, the planner / graphics prompts carry the taste after the rules within its cap,
a never-template dropped by finish and by the graphics merge's new rows, a hand edit kept). A temp taste (YTA_TASTE_DIR), never
this PC's own. No Gemini, no claude, no network.
  .venv\\Scripts\\python.exe tools\\plan_agents_selftest.py        -> "ALL OK (N checks)" or the failed checks (exit 1)
"""
import contextlib, glob, io, json, os, re, shutil, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import plan_gemini as PG, plan_agents as PA, joblock, headless

N, BAD = [0], []


def ok(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what); print("FAIL", what)


TMP = tempfile.mkdtemp(prefix="pa_selftest_")
SLUG = "pa_selftest_ship"                      # never a real project (progress.set only writes real projects/<slug>)
PD = os.path.join(TMP, "projects", SLUG)
os.makedirs(PD)
os.chdir(TMP)
os.environ["YTA_TASTE_DIR"] = os.path.join(TMP, "taste")   # (2026-11-23) the member's taste (studio.taste): a temp, empty one -
os.environ.pop("YTA_TASTE", None)                          # never this PC's own lines in these prompts

LONG = {30: 1.5, 40: 1.5, 81: 1.5, 95: 1.5}   # a long pause before these sentences
SHORT = {39, 80}                               # one-word sentences right before two seams (the seam-drop case)


def mk_words(n=120):
    words, t = [], 0.0
    for i in range(n):
        t += LONG.get(i, 0.3) if i else 0.0
        if i in SHORT:
            ws = ["Wait."]
        elif i == 5:
            ws = "The battleship weighed 45,000 tons loaded.".split()
        elif i == 10:
            ws = "Then the storm came.".split()        # a 1.9 s sentence (the short-shot limits)
        else:
            ws = f"Sentence {i} tells the story onward.".split()
        for w in ws:
            words.append({"w": w, "s": round(t, 2), "e": round(t + 0.35, 2)}); t += 0.4
    return {"duration": round(t, 2), "words": words}


WD = mk_words()
json.dump(WD, open(os.path.join(PD, "words.json"), "w", encoding="utf-8"))
SENTS = PG.sentences(WD["words"]); STARTS = [s["s"] for s in SENTS]; T = WD["duration"]
JOB = {"slug": SLUG, "title": "Test", "status": "waiting",
       "options": {"accent": "#F5A524", "captions": False, "style": "navalpower", "channel": "Barndo Central",
                   "rules": "Never show a logo.\nUse a map for every place.", "runner": "claude"}}
json.dump(JOB, open(os.path.join(PD, "job.json"), "w", encoding="utf-8"))


def script(beats=True, at=(40, 81), paras=None):
    b1, b2 = int(STARTS[at[0]]) + 2, int(STARTS[at[1]]) - 2     # the writer's estimate, a little off the real sentence
    b = (f"0:00 | The hook | open loop | battleship at sea\n{b1 // 60}:{b1 % 60:02d} | The hidden number | "
         f"reveal | stability curve\n{b2 // 60}:{b2 % 60:02d} | The court | proof | court photo\n") if beats else ""
    md = (f"# Why battleships survive\nTITLES: a | b | c\nTHUMBNAIL: \"X\" | y | z | circle: w\nLENGTH: {T / 60:.4f} min, 700 words\n"
          "## SCRIPT\n" + (paras or "The Iowa-class battleship USS Missouri rode out the storm.\n\nShe weighed 45,000 tons.\n\nThe destroyers "
                           "were lighter.\n\nThe Court of Inquiry met at Ulithi.") + f"\n## BEATS\n{b}## SOURCES TO CHECK\n- x\n")
    open(os.path.join(PD, "script.md"), "w", encoding="utf-8").write(md)


def quiet(fn, *a, **k):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = fn(*a, **k)
    return r, buf.getvalue()


def meta():
    return json.load(open(os.path.join(PD, "plan_parts", "meta.json"), encoding="utf-8"))


def prompt(k):
    return open(os.path.join(PD, "plan_parts", f"c{k}.prompt.md"), encoding="utf-8").read()


def raw_for(p, every=2, chapter=False):
    """valid shots for one part: its first sentence, then every 2nd one, never the one-word sentence right before a seam"""
    idx = sorted({i for i in range(p["first"], p["last"] + 1) if (i - p["first"]) % every == 0 and i not in SHORT}
                 | ({5} if p["first"] <= 5 <= p["last"] else set()))
    shots = []
    for n_, i in enumerate(idx):
        s = {"start": STARTS[i] if i else 0.0, "kind": "video", "queries": [f"USS Missouri shot {i}", f"battleship {i} sea", "ocean waves"],
             "must_show": f"Missouri {i}", "overlays": []}
        if i == 5:
            s["overlays"] = [{"type": "stat", "at": 0.5, "at_word": "45,000", "value": 45000, "unit": "", "label": "tons"}]
        if chapter and n_ == 0 and p["k"] > 1:
            s["template"] = {"type": "ft_chapter", "num": 9, "title": "THE HIDDEN NUMBER", "stamp": "1944"}
        shots.append(s)
    return shots


try:
    # ---- part counts
    ok(PA.n_parts(177) == 5 and PA.n_parts(310) == 9 and PA.n_parts(90) == 3 and PA.n_parts(60) == 2 and PA.n_parts(20) == 1
       and PA.n_parts(400) == 11 and PA.n_parts(800) == 12 and PA.n_parts(120, 2) == 2,
       f"parts: ~35 sentences each (10 min ~5), >= 3 from 90, <= 12, --parts wins ({PA.n_parts(177)}, {PA.n_parts(310)}, {PA.n_parts(800)})")

    # ---- seams on the script's beats, snapped to the longest pause
    script(beats=True)
    made, out = quiet(PA.split, SLUG, "USS Missouri", None)
    m = meta()
    ok(m["seams"] == "beats" and [p["first"] for p in m["parts"]] == [0, 40, 81] and len(made) == 3,
       f"seams on the beats, each on the sentence with the long pause ({[p['first'] for p in m['parts']]}, {m['seams']})")
    ok(m["parts"][1]["t0"] == STARTS[40] and m["parts"][0]["t1"] == STARTS[40] and m["parts"][-1]["t1"] == T,
       "parts are back to back: part 2 starts where part 1 ends, the last one ends the video")
    ok(m["subject"] == "USS Missouri" and m["style"] == "navalpower" and m["channel"] == "Barndo Central" and m["min_gap"] == 2.4
       and m["split_over"] == 8.2 and m["shot_len"] == [4.0, 7.0], f"meta.json carries the request + the style's limits ({m['shot_len']})")
    ok("ONE message with 3 Agent calls" in out and "plan_agents merge" in out, "split prints the launch line + the merge command")
    ok('subagent_type "plan-part" (Sonnet without CLAUDE.md' in out and 'model "sonnet"' in out
       and os.path.isfile(os.path.join(ROOT, ".claude", "agents", "plan-part.md")),
       "...it starts each planner as the project agent plan-part (2026-11-28: Sonnet without CLAUDE.md - its prompt is complete; "
       "model sonnet where a session does not list it yet)")
    c1, c2 = prompt(1), prompt(2)
    ok(f"{STARTS[3]:.1f} | Sentence 3" in c1 and f"{STARTS[50]:.1f} | Sentence 50" not in c1 and f"{STARTS[50]:.1f} | Sentence 50" in c2,
       "each prompt lists its own sentences (start | text), not the other parts'")
    ok(f"after: {STARTS[40]:.1f} |" in c1 and f"before: {STARTS[38]:.1f} |" in c2, "2 sentences of context each side, marked as other planners'")
    ok("Never show a logo.\nUse a map for every place." in c1 and "## The member's rules" in c1, "the member's rules, verbatim")
    ok("projects/pa_selftest_ship/plan_parts/c1.json" in c1 and "Edit no other file" in c1 and 'reply with one line: "c1:' in c1,
       "the output contract: one file, nothing else")
    ok("LINE CHECK" in c1 and "Stay on topic" in c1 and "Named subjects first" in c1, "the house rules (CLAUDE.md + the make-video skill) are quoted")
    ok("never a search for the living animal" in c1 and "megalodon tooth fossil" in PA.HOUSE and "as it is today" in c1,
       "footage round 3, gap 32: the house rules say a line about an extinct animal gets its fossils / a museum reconstruction / "
       "a drawing - never a search for the living animal (the C2 shark sample's megalodon line); a deep-time line about a place "
       "still there searches it as it is today")
    ok('{{"' not in c1 and '{"type":"ft_inset"' in c1, "Naval Power's own devices with single braces (no {{\"type\"...}})")
    ok("Shot length 4-7 s" in c1 and "Aim for 4-7 seconds per shot" in c1 and "never two non-video shots in a row" in c1
       and "three non-video" not in c1, "the style's shot length + 'never two non-video' in the rules and the brief")
    ok("SUBJECT LOCK" in c1 and '"USS Missouri"' in c1, "a subject: the SUBJECT LOCK is in the brief")
    ok("beat 2 of 3" in c2 and "The hidden number" in c2 and "beat 2 of 3" not in c1, "a part lists its own beats (global numbers)")
    ok("USS Missouri rode out the storm" in c1 and "## THE SCRIPT" in c1, "the script's paragraphs for the names and numbers")
    ok(f"Your last shot starts at {STARTS[40] - 3.0:.1f} s at the latest" in c1 and "Your part ends the video" in prompt(3),
       "the latest start of a part's last shot (not for the last part)")

    # ---- seams without beats: near a third of the video, on the longest pause
    script(beats=False)
    quiet(PA.split, SLUG, "USS Missouri", None)
    ok(meta()["seams"] == "thirds" and [p["first"] for p in meta()["parts"]] == [0, 40, 81],
       f"no beats: seams near T/3 and 2T/3 on the long pauses ({[p['first'] for p in meta()['parts']]})")
    script(beats=True, at=(30, 95))                    # beats that would make a 65-sentence middle part: even seams win (the wait)
    quiet(PA.split, SLUG, "USS Missouri", None)
    ok(meta()["seams"] != "beats" and [p["first"] for p in meta()["parts"]] == [0, 40, 81],
       f"beats making one part far longer than an even split give way to even seams ({meta()['seams']}, "
       f"{[p['first'] for p in meta()['parts']]})")
    script(beats=True, paras="\n\n".join(" ".join(s["text"] for s in SENTS[i:i + 10]) for i in range(0, len(SENTS), 10)))
    quiet(PA.split, SLUG, "USS Missouri", None)
    c1 = prompt(1)
    ok("## THE SCRIPT" not in c1 and "script's own words" in c1 and "names spelled as your sentences spell them" in c1,
       "a transcript that IS the script's words: no second copy of the script in the prompt")
    ok(c1.startswith("# Shot planner") and "STOP - everything you need is in THIS file" in c1 and "Do NOT open, read or search" in c1,
       "the prompt says first: everything is in this file, open nothing else")
    exl = c1.split("one shot like this (no comments in the file):\n", 1)[1].split("\n", 1)[0]
    exj = json.loads(exl)
    ok(len(exj["queries"]) == 3 and exj["overlays"][0].get("at_word") and exj["template"]["type"] and exj["kind"] == "video",
       "a complete example shot (3 queries, an overlay with at_word, a template) - valid JSON")
    ok("media:<shot id>" in c1 and "another template, or none" in c1, "never media:<shot id>; a template it cannot fill: another one")
    # 2026-11-15 (bug mwdmfoyt): templates came on screen seconds before their word - the planner never asked for a template's at_word
    ok(exj["template"].get("at_word") and 'Every template has "at_word"' in c1 and '"on_cut": true' in c1,
       f"the planner asks for a template's at_word: its example template has one, and the rule says every template has one (its word "
       f"in that shot; on_cut for one that IS the shot) ({exj['template']})")
    ok(c1.count('Every template has "at_word"') == 1,
       f"  ...once: the brief (Gemini's prompt, which asks for it too since 2026-11-15) does not say it a second time "
       f"({c1.count('Every template has')} times)")
    os.remove(os.path.join(PD, "script.md"))
    quiet(PA.split, SLUG, "USS Missouri", 2)
    ok(len(meta()["parts"]) == 2 and "## THE SCRIPT" not in prompt(1), "--parts 2 and no script.md (no script block)")
    from studio import styles as S
    sg = S.get("signal")
    if sg:                                             # the shared Signal style is installed on the owner's PC
        cat = PG._style_catalog(sg)
        ok("Default map: Atlantic (Blue Marble)" in cat and "def atl(lon, lat):" in cat and "HELPERS" in cat,
           "the template list carries whole docstrings + the helpers the notes name (Signal's atl): nothing to look up")

    # ---- NOT DONE: a part missing / bad -> nothing written
    script(beats=True)
    quiet(PA.split, SLUG, "USS Missouri", None)
    m = meta()
    json.dump({"shots": raw_for(m["parts"][0])}, open(os.path.join(PD, "plan_parts", "c1.json"), "w"))
    open(os.path.join(PD, "plan_parts", "c3.json"), "w").write("Here are your shots: none")
    logs = []
    ok(PA.merge(SLUG, log=logs.append) is None and not os.path.exists(os.path.join(PD, "plan.json"))
       and any("NOT DONE: c2, c3 (bad json" in x for x in logs), f"a missing / bad part: NOT DONE, plan.json not written ({logs[-1:]})")

    # ---- merge: seam drop, chapter numbers, the merged plan
    parts = {p["k"]: raw_for(p, chapter=True) for p in m["parts"]}
    parts[1].append({"start": STARTS[39], "kind": "video", "queries": ["a", "b", "c"], "must_show": "x", "overlays": []})   # 1.9 s before the seam
    parts[1].append({"start": STARTS[39] + 0.3, "kind": "video", "queries": ["d", "e", "f"], "must_show": "y", "overlays": []})   # same sentence
    parts[1].append({"start": "12.3 s", "kind": "video", "queries": ["g"], "overlays": []})   # an unusable start: drops itself, not the part
    parts[1].append({"kind": "video", "queries": ["h"], "overlays": []})
    parts[2].append({"start": STARTS[100], "kind": "video", "queries": ["a", "b", "c"], "must_show": "out of range", "overlays": []})
    for k, sh in parts.items():
        json.dump({"shots": sh}, open(os.path.join(PD, "plan_parts", f"c{k}.json"), "w"))
    logs = []
    plan = PA.merge(SLUG, log=logs.append)
    starts = [s["start"] for s in plan["shots"]]
    ok(STARTS[39] not in starts and STARTS[40] in starts and any("before part 2's first shot" in x for x in logs)
       and any("a 2nd shot on the sentence" in x for x in logs),
       "the seam drop: part 1's last shot(s) 1.9 s before part 2 go (a 2nd one on that sentence too), part 2's first shot stays")
    ok(sum("without a usable start" in x for x in logs) == 2 and any(x.startswith("[plan] c1:") and "shots" in x for x in logs),
       "a shot with a start like '12.3 s' / no start drops itself - its part is merged")
    ok(any("outside its part" in x for x in logs) and STARTS[100] not in starts, "a shot planned outside its part is dropped")
    ch = [s["template"]["num"] for s in plan["shots"] if (s.get("template") or {}).get("type") == "ft_chapter"]
    ok(ch == [1, 2], f"chapter cards renumbered in time order ({ch})")
    st5 = [o for s in plan["shots"] for o in s["overlays"] if o["type"] == "stat"]
    ok(st5 and st5[0]["value"] == 45000 and st5[0].get("at_word") == "45,000", "a spoken stat stays, with its at_word")
    ok(plan["subject"] == "USS Missouri" and plan["style"] == "navalpower" and plan["theme"] == "flightred" and plan["watermark"] == "Barndo Central"
       and [s["id"] for s in plan["shots"]] == list(range(1, len(plan["shots"]) + 1)) and plan["shots"][0]["start"] == 0.0,
       "plan.json: subject, style keys, watermark, ids 1..N, first shot at 0")
    ok(os.path.exists(os.path.join(PD, "plan_parts", "raw.json")) and any(x.startswith("[plan] c2:") and "shots" in x for x in logs),
       "raw.json kept + one count line per part")
    # ---- a re-plan: the earlier plan's footage (sources.json) is never kept under new shot ids
    SRC = os.path.join(PD, "sources.json")
    json.dump({"1": {"platform": "youtube", "id": "x", "file": "media/shot_1.mp4"}}, open(SRC, "w"))
    RND = os.path.join(PD, "review", "rounds.json")      # (2026-11-30 review: the footage review's stop rule counts the full rounds
    os.makedirs(os.path.dirname(RND), exist_ok=True)    #  of ONE plan - the rule that sets footage aside starts another's count over)
    json.dump({"plan": [[1, 0.0]], "full": [1.0, 2.0], "asked": []}, open(RND, "w"))
    logs = []
    PA.merge(SLUG, log=logs.append)
    ok(os.path.exists(SRC) and any("the same shots as the plan before" in x for x in logs), "the same plan merged again: its footage stays")
    ok(os.path.exists(RND) and not any("round 1" in x for x in logs), "...and its full review rounds still count (review/rounds.json kept)")
    with open(os.path.join(PD, "plan_parts", "c2.json"), "w") as fh:
        json.dump({"shots": parts[2][:-2] + [parts[2][-1]]}, fh)
    logs = []
    PA.merge(SLUG, log=logs.append)
    aside = [f for f in os.listdir(PD) if f.startswith("sources.before-replan-")]
    ok(not os.path.exists(SRC) and len(aside) == 1 and any("fetches every shot of this plan" in x for x in logs),
       "another plan: sources.json moved aside (sources.before-replan-*), the next fetch fetches every shot")
    ok(not os.path.exists(RND) and any("footage review starts at round 1" in x for x in logs),
       "...and its footage review counts its full rounds from 1 again (the earlier plan's review/rounds.json removed, said)")
    for f in aside:
        os.remove(os.path.join(PD, f))

    # ---- merge == make_plan for the same raw shots
    for k in parts:
        json.dump({"shots": raw_for(m["parts"][k - 1])}, open(os.path.join(PD, "plan_parts", f"c{k}.json"), "w"))
    plan_a = PA.merge(SLUG, log=lambda *a: None)
    raw = json.load(open(os.path.join(PD, "plan_parts", "raw.json"), encoding="utf-8"))["shots"]
    os.remove(os.path.join(PD, "plan.json"))
    saved = PG._client, PG.detect_subject, PG._ask, PG.CHUNK
    prompts = []
    PG._client, PG.detect_subject = (lambda: None), (lambda c, s, log=print: "USS Missouri")
    PG._ask = lambda c, p, log, attempts=14, **kw: (prompts.append(p), [json.loads(json.dumps(x)) for x in raw] if len(prompts) == 1 else [])[1]
    try:
        plan_b = PG.make_plan(SLUG, accent="#F5A524", captions=False, style="navalpower", channel="Barndo Central", log=lambda *a: None)
    finally:
        PG._client, PG.detect_subject, PG._ask, PG.CHUNK = saved
    _qa, _qb = plan_a.pop("quality", None), plan_b.pop("quality", None)   # (Gemini's path knows its parts + models, the agents' not)
    ok(plan_a == plan_b, "merge and make_plan give the SAME plan.json for the same shots (one shared finish())")
    ok(bool(_qa and _qb) and _qa["verdict"] == _qb["verdict"] and _qa["generic"] == _qb["generic"],
       "both planner paths write the plan check (same verdict, same generic share)")
    ok('{"type":"ft_inset"' in prompts[0] and '{{"type"' not in prompts[0], "Gemini's prompt: the style's devices with single braces too")
    ok("subject_full" not in plan_a and "subject_full" not in plan_b, "a subject answer that was not cut: no plan 'subject_full'")

    # ---- footage round 3, gap 14(e): the subject call's whole answer before its 2-word cut ("Great White Shark" -> "Great White",
    # both common words: no subject film) is kept beside the plan for fetch's subject films only - plan "subject" stays the 2 words
    class _Ans:
        text = "Great White Shark\n"

    class _Cl:
        class models:
            @staticmethod
            def generate_content(model=None, contents=None):
                return _Ans()
    PG.SUBJECT_FULL["s"] = ""
    s14 = PG.detect_subject(_Cl(), [{"text": "The Great White Shark hunts seals."}], log=lambda *a: None)
    ok(s14 == "Great White" and PG.SUBJECT_FULL["s"] == "Great White Shark" and PG.clean_subject("Great White Shark") == "Great White",
       f"gap 14(e): Gemini's subject 'Great White Shark' is cut to '{s14}' as before; its whole answer is kept "
       f"(SUBJECT_FULL '{PG.SUBJECT_FULL['s']}')")
    os.remove(os.path.join(PD, "plan.json"))
    prompts = []
    PG._client = lambda: _Cl()
    PG._ask = lambda c, p, log, attempts=14, **kw: (prompts.append(p), [json.loads(json.dumps(x)) for x in raw] if len(prompts) == 1 else [])[1]
    try:
        plan_g = PG.make_plan(SLUG, accent="#F5A524", captions=False, style="navalpower", channel="Barndo Central", log=lambda *a: None)
    finally:
        PG._client, PG.detect_subject, PG._ask, PG.CHUNK = saved
    ok(plan_g["subject"] == "Great White" and plan_g.get("subject_full") == "Great White Shark",
       f"...finish writes it to plan.json 'subject_full' ({plan_g.get('subject_full')}) - plan 'subject' stays '{plan_g['subject']}'")

    # ---- no subject: never "the topic"
    P = PG.prepare(SLUG, "navalpower", "", log=lambda *a: None)
    gp = P["prompt"].format(k=1, n=1, lines="0.0 | x", subject=P["subject"])
    ok(P["subject"] == "" and "SUBJECT LOCK" not in gp and "the topic" not in gp and '""' not in gp and "main subject:" not in gp,
       "no subject: no SUBJECT LOCK, no subject line, no empty quotes in the prompt")
    # 2026-11-15 review (R4, group 2): Gemini's plan - the only plan of an Autopilot video - never asked a template for its at_word
    ok('Every template has "at_word"' in gp and '"on_cut": true' in gp and gp.find("Every template has") > gp.find('"type":"ft_') > 0,
       "Gemini's prompt asks every template for its at_word too (after the style's templates), on_cut for one that IS the shot")
    ok(PG.clean_subject("The topic") == "" and PG.clean_subject("USS Johnston.") == "USS Johnston"
       and PG.clean_subject("Nordhavn yachts") == "Nordhavn", "the subject answer cleaned: 'The topic' = none")
    os.remove(os.path.join(PD, "plan.json"))
    PG._client, PG.detect_subject = (lambda: None), (lambda c, s, log=print: "")
    PG._ask = lambda c, p, log, attempts=14, **kw: ([{"start": 9.0, "kind": "video", "queries": [], "must_show": "a destroyer rolling", "overlays": []},
                                               {"start": STARTS[20], "kind": "video", "queries": ["destroyer storm"], "must_show": "x", "overlays": []}]
                                              if "part 1 of" in p else [])
    try:
        plan_c = PG.make_plan(SLUG, style="navalpower", log=lambda *a: None)
    finally:
        PG._client, PG.detect_subject, PG._ask, PG.CHUNK = saved
    qs = [q for s in plan_c["shots"] for q in s["queries"]]
    ok(plan_c["subject"] == "" and not any("topic" in q or q.strip() in ("footage", "b-roll") or q.startswith(" ") for q in qs),
       f"no subject: plan subject '' and no 'the topic' / bare 'footage' query ({qs[:4]})")
    ok(plan_c["shots"][0]["queries"] == plan_c["shots"][1]["queries"] and "a destroyer rolling" in qs,
       "no subject: the opening shot searches the next shot's words, a shot without queries its must_show")
    quiet(PA.split, SLUG, "none", None)
    ok(meta()["subject"] == "" and "No single subject" in prompt(1) and "SUBJECT LOCK" not in prompt(1), "split --subject none: no subject lock")
    # (2026-11-16, the Smart finder's stage 6: the boat test's merge with --subject none printed "'' is a named subject" - an empty
    # subject is NO subject: there the lines name real things, and every licence stays on for them - said as such)
    pj_ = os.path.join(PD, "plan.json")
    keep_pj = open(pj_, encoding="utf-8").read() if os.path.exists(pj_) else None
    for p_ in meta()["parts"]:
        json.dump({"shots": raw_for(p_)}, open(os.path.join(PD, "plan_parts", f"c{p_['k']}.json"), "w"))
    lg_none = []
    pl_none = PA.merge(SLUG, log=lg_none.append)
    ok(bool(pl_none) and pl_none["subject"] == "" and pl_none.get("any_license_by") == "named lines"
       and not any("is a named subject" in x for x in lg_none) and any("of the lines name a real thing" in x for x in lg_none)
       and not any("its own films first" in x for x in lg_none),
       "merge --subject none: never \"'' is a named subject\" (an empty subject is no subject) - the named lines keep every licence, "
       "said as such, and no subject-films line")
    if keep_pj is not None:
        open(pj_, "w", encoding="utf-8").write(keep_pj)

    # ---- shot-length limits from the style
    L = PG.limits
    ok(L({"shot_len": "2-4"}) == (1.8, 5.0, True) and L({"shot_len": "4-8"}) == (2.4, 8.2, False) and L(None) == (2.4, 8.2, False)
       and L({"shot_len": "1-2.5"}) == (0.9, 5.0, True) and L({"shot_len": "6-10"}) == (2.4, 10.2, False) and L({"shot_len": "x"}) == (2.4, 8.2, False),
       "limits: '2-4' and '4-8' as before, 1-2.5 s keeps short shots, 6-10 s splits past 10.2 s")
    def fin(style, shots):
        P = PG.prepare(SLUG, style, "USS Missouri", log=lambda *a: None)
        lg = []
        return PG.finish(SLUG, P, [json.loads(json.dumps(s)) for s in shots], log=lg.append, detail=True), lg
    three = [{"start": x, "kind": "video", "queries": [f"q{x}"], "overlays": []} for x in (0.0, STARTS[7], STARTS[11])]
    gap = STARTS[11] - STARTS[7]
    inside = lambda pl: [s["start"] for s in pl["shots"] if STARTS[7] < s["start"] < STARTS[11]]
    # footage round 3, gap 32: the agents' merge (finish, shared with Gemini's path) marks a line no camera filmed - here by its
    # must_show alone: its fossil / reconstruction searches first, an image shot between two videos, an AI-image candidate
    nf3 = [{"start": 0.0, "kind": "video", "queries": ["q0"], "overlays": []},
           {"start": STARTS[2], "kind": "video", "must_show": "Megalodon jaw in a museum", "queries": ["megalodon shark ocean"],
            "overlays": []},
           {"start": STARTS[4], "kind": "video", "queries": ["q4"], "overlays": []}]
    pnf_, lg = fin("documentary", nf3)
    nfx = [s for s in pnf_["shots"] if s.get("nofilm")]
    ok(len(nfx) == 1 and nfx[0]["start"] == STARTS[2] and nfx[0].get("nofilm_name") == "megalodon" and nfx[0]["kind"] == "image"
       and nfx[0].get("ai") is True and nfx[0]["queries"][:2] == ["Megalodon fossil", "Megalodon fossil museum reconstruction"]
       and any("no camera filmed" in x for x in lg),
       f"gap 32: the merge's finish marks the megalodon line (plan nofilm / nofilm_name / ai, fossil searches first, an image shot) "
       f"and logs it ({[(s['start'], s.get('nofilm')) for s in nfx]})")
    pd_, _ = fin("documentary", three)
    pn_, lg = fin("navalpower", three)
    ok(8.2 < gap < 10.2 and not inside(pd_) and inside(pn_) and any("cut into" in x for x in lg),
       f"a {gap:.1f} s shot: kept whole in a 6-10 s style, split in a 4-7 s style (logged)")
    g1 = STARTS[11] - STARTS[10]
    near = [{"start": x, "kind": "video", "queries": [f"q{x}"], "overlays": []} for x in (0.0, STARTS[10], STARTS[11])]
    pf_, _ = fin("consumer", near)
    ps_, lg = fin("navalpower", near)
    has = lambda pl: STARTS[11] in [s["start"] for s in pl["shots"]]
    ok(1.8 <= g1 < 2.4 and has(pf_) and not has(ps_) and any("dropped" in x and "min 2.4" in x for x in lg),
       f"a shot {g1:.1f} s after the one before: kept in a 2-4 s style, merged in a 4-7 s one (logged)")

    # ---- a built-in style's own devices: its function's params only; anything else dropped (logged)
    tshots = [{"start": 0.0, "kind": "video", "queries": ["a"], "overlays": [], "template": {
                  "type": "ft_bignum", "value": 45000, "text": "TONS", "t0": 3, "bg": "x", "img": "y", "bogus": 1, "dec": "<number>"}},
              {"start": STARTS[3], "kind": "card", "queries": ["b"], "overlays": [], "template": {"type": "ft_nonexistent", "text": "x"}},
              {"start": STARTS[6], "kind": "image", "queries": ["c"], "overlays": [], "template": {"type": "gh_title", "text": "x"}},
              {"start": STARTS[8], "kind": "image", "queries": ["d"], "overlays": [{"type": "list", "at": 1, "items": [
                  {"text": "a", "at_word": "Sentence"}, {"text": "b"}]}]},
              {"start": STARTS[12], "kind": "video", "queries": "USS Missouri at sea", "must_show": None,
               "overlays": [{"type": "tag", "at": "soon", "text": "x"}, "not an overlay"]}]
    pt, lg = fin("navalpower", tshots)
    odd = next(s for s in pt["shots"] if s["start"] == STARTS[12])
    ok(odd["queries"] == ["USS Missouri at sea"] and odd["overlays"] == [] and odd["must_show"] == "USS Missouri at sea"
       and any("at / dur is not a number" in x for x in lg), f"an agent's odd shot (queries as one string, at 'soon') never crashes ({odd})")
    t1 = pt["shots"][0].get("template")
    ok(t1 == {"type": "ft_bignum", "value": 45000, "text": "TONS"}, f"Naval Power's ft_bignum kept with its own params only ({t1})")
    ok("template" not in pt["shots"][1] and "template" not in pt["shots"][2]
       and any("'ft_nonexistent' dropped" in x for x in lg) and any("'gh_title' dropped" in x for x in lg),
       "an unknown device / another style's device is dropped, and said")
    ok(pt["shots"][1]["kind"] == "video" and any("kind 'card' -> video" in x for x in lg), "a kind change is said")
    items = [o for o in pt["shots"][3]["overlays"] if o["type"] == "list"][0]["items"]
    ok(items == [{"text": "a", "at": None, "at_word": "Sentence"}, {"text": "b", "at": None}], f"list items keep their at_word ({items})")
    ok(PG._style_tpl(S.get("navalpower"), "ft_chapter") and not PG._style_tpl(S.get("navalpower"), "gh_title"),
       "_style_tpl: a built-in style's own device yes, another style's no")
    # ---- a built-in device is kept only when hf_build can draw it (one that raised used to fail the whole render)
    from studio import motion as M_
    nv, mvs, cls = S.get("navalpower"), S.get("movie"), S.get("comiclore")
    cases = [(mvs, {"type": "split_pair", "left": ["media:4", "DUNE 1984"], "right": ["media:9", "DUNE 2021"]}, None, "split_pair of media: lists"),
             (nv, {"type": "ft_polaroids", "imgs": ["media:<shot id>", "media:<shot id>"]}, None, "ft_polaroids of shot ids"),
             (nv, {"type": "ft_bignum", "value": "6,000", "text": "TONS"}, {"type": "ft_bignum", "value": 6000, "text": "TONS"}, "'6,000' -> 6000"),
             (nv, {"type": "ft_stat", "a": 0, "b": 250, "unit": "KNOTS"}, {"type": "ft_stat", "a": "0", "b": 250, "unit": "KNOTS"},
              "ft_stat from 0: '0' (never the footage's file name)"),
             (nv, {"type": "ft_stat", "b": 250}, None, "ft_stat without a"),
             (nv, {"type": "ft_map", "center": [-80, 9], "span": 40, "highlight": ["Soviet Union"]}, None, "ft_map, a country the map lacks"),
             (nv, {"type": "ft_map", "center": [-80, 9], "span": 40, "highlight": ["Panama"]},
              {"type": "ft_map", "center": [-80, 9], "span": 40, "highlight": ["Panama"]}, "ft_map, a known country"),
             (nv, {"type": "ft_chapter", "num": 1, "title": "THE LOCK", "channel": "<CHANNEL NAME>"},
              {"type": "ft_chapter", "num": 1, "title": "THE LOCK", "channel": "Barndo Central"}, "ft_chapter gets the member's channel"),
             (nv, {"type": "ft_kicker", "text": "1914 · PANAMA"}, {"type": "ft_kicker", "text": "1914 · PANAMA"}, "ft_kicker"),
             (nv, {"type": "ft_inset", "kicker": "IOWA · BEAM", "note": ["108 FT 2 IN", "<optional 2nd line>"]}, None,
              "a placeholder inside a list"),
             (cls, {"type": "cl_pair", "img_a": "Loki first appearance panel", "img_b": "x", "caption": "BROTHERS"}, None, "cl_pair of descriptions"),
             (cls, {"type": "cl_rank", "num": 1, "cutout": "thanos_cutout.png", "name": "THANOS"}, None, "cl_rank, a cutout that is not there")]
    for st_, tpl_, want, what in cases:
        dv, why = PG._device(json.loads(json.dumps(tpl_)), st_, "Barndo Central")
        ok(dv == want and (want or why), f"built-in device: {what} -> {'kept' if want else 'dropped'} ({dv or why})")
        if want:
            ok(PG._dry(getattr(M_, want["type"]), st_["theme"], {k: v for k, v in want.items() if k != "type"}) is None,
               f"...and it builds the way hf_build calls it ({what})")
    P_m = PG.prepare(SLUG, "movie", "", log=lambda *a: None)
    lg = []
    pm = PG.finish(SLUG, P_m, [{"start": 0.0, "kind": "video", "queries": ["a"], "overlays": [], "template": cases[0][1]}],
                   channel="Barndo Central", log=lg.append, detail=True)
    ok("template" not in pm["shots"][0] and any("split_pair dropped - its left holds 'media:4'" in x for x in lg),
       "finish(): Movie's split_pair of media: lists is dropped and said (it used to fail the render)")
    P_n = PG.prepare(SLUG, "navalpower", "", log=lambda *a: None)
    pn = PG.finish(SLUG, P_n, [{"start": 0.0, "kind": "video", "queries": ["a"], "overlays": [], "template": {
        "type": "ft_chapter", "num": 1, "title": "THE LOCK", "channel": "<CHANNEL NAME>"}}], channel="Barndo Central", log=lambda *a: None)
    ok(pn["shots"][0].get("template", {}).get("channel") == "Barndo Central", "finish(): ft_chapter carries the request's channel")
    # ---- round 2: a device must also build on a shot that found NOTHING (hf_build fills no footage there, "items" -> [])
    for tpl_, what in (({"type": "ft_polaroids", "captions": ["USS IOWA", "USS MISSOURI"]}, "captions only"),
                       ({"type": "ft_polaroids", "imgs": "items", "captions": ["A"]}, "imgs: items"),
                       ({"type": "ft_polaroids", "imgs": "<the two ships>"}, "a placeholder for its pictures")):
        dv, why = PG._device(json.loads(json.dumps(tpl_)), nv, "Barndo Central")
        ok(dv is None and "no pictures" in (why or ""), f"ft_polaroids without a list of pictures ({what}) is dropped: {why}")
    def ft_fake_card(ctx, t0, dur, text, bg=None):   # draws on its footage; on a card shot (no bg) it raises, like ft_polaroids did
        if not bg:
            raise IndexError("list index out of range")
    M_.ft_fake_card = ft_fake_card
    try:
        dv, why = PG._device({"type": "ft_fake_card", "text": "x"}, nv, "Barndo Central")
    finally:
        del M_.ft_fake_card
    ok(dv is None and "fails on a shot without footage" in (why or ""), f"a device that raises without footage is dropped ({why})")
    dv, why = PG._device({"type": "ft_bignum", "value": 45000, "text": "TONS", "bogus": 1, "bg": "media:12"}, nv, "Barndo Central")
    ok(dv == {"type": "ft_bignum", "value": 45000, "text": "TONS"} and "bogus" in (why or "") and "bg" in (why or ""),
       f"a kept device says which keys it lost ({why})")
    dv, why = PG._device({"type": "ft_chapter", "num": 1, "title": "T", "channel": "<CHANNEL NAME>"}, nv, "Barndo Central")
    ok(dv and dv.get("channel") == "Barndo Central" and why is None, "...a placeholder the request's channel filled is not 'lost'")
    pq, lgq = fin("navalpower", [{"start": 0.0, "kind": "video", "queries": ["a"], "overlays": [], "template": {
        "type": "ft_bignum", "value": 45000, "text": "TONS", "bogus": 1}}])
    ok(pq["shots"][0].get("template") and any("ft_bignum kept - bogus left out" in x for x in lgq), "finish() says it in the log")
    # ---- round 2: every style-pack / private style lists its templates WITH their parameters (the STOP block says so)
    from studio import user_styles as US_
    pack = [e["id"] for e in US_.entries() if not e.get("user") and e["id"] not in {s_["id"] for s_ in S.STYLES}]
    if pack:
        cat = PG._style_catalog(S.get(pack[0]))
        ok("STYLE TEMPLATES" in cat and re.search(r"^- [a-z][a-z0-9_]+\(", cat, re.M), f"a style-pack style ({pack[0]}) lists its templates + parameters")
    ok(PG._style_catalog(S.get("navalpower")) == "", "a built-in style's notes give the JSON: no list there")
    # ---- round 2: at_word as hf_build's word finder needs it; chapter cards numbered on the FINAL shots
    pw, lgw = fin("documentary", [{"start": 0.0, "kind": "video", "queries": ["a"], "overlays": [
        {"type": "lower_third", "at": 1, "text": "x", "at_word": 45000}, {"type": "tag", "at": 2, "text": "y", "at_word": ["x"]},
        {"type": "list", "at": 1, "items": [{"text": "a", "at_word": 7}, {"text": "b", "at_word": ""}]}]}])
    ovw = pw["shots"][0]["overlays"]
    ok(ovw[0].get("at_word") == "45000" and "at_word" not in ovw[1] and ovw[2]["items"] == [{"text": "a", "at": None, "at_word": "7"},
                                                                                            {"text": "b", "at": None}],
       f"an at_word written as a number becomes a word; anything else is left out ({ovw})")
    chs = [{"start": STARTS[k], "kind": "video", "queries": [f"q{k}"], "overlays": [], "template": {"type": "ft_chapter", "num": n, "title": f"C{n}"}}
           for k, n in ((0, 1), (1, 2), (9, 3))]
    chs[0]["start"] = 0.0; chs[1]["start"] = 0.3          # the 2nd snaps onto the 1st's sentence: finish() drops it (chapters 1, 3 left)
    pc, lgc = fin("navalpower", chs)
    nums = [s["template"]["num"] for s in pc["shots"] if (s.get("template") or {}).get("type") == "ft_chapter"]
    ok(nums == list(range(1, len(nums) + 1)) and len(nums) == 2, f"chapter cards numbered after finish()'s drops: no gap ({nums})")

    # ---- the project lock: a film download may run while the planners plan; a fetch never
    sleeper = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])
    try:
        lk = os.path.join(PD, ".fetch.lock")
        json.dump({"pid": sleeper.pid, "what": "rushes download", "started": __import__("time").time()}, open(lk, "w"))
        try:
            joblock.guard_plan(SLUG); blocked = False
        except SystemExit:
            blocked = True
        ok(blocked, "guard_plan without allow still refuses during a rushes download")
        joblock.guard_plan(SLUG, allow=PA.ALLOW)
        r, _ = quiet(PA.split, SLUG, "USS Missouri", None)
        ok(len(r) == 3, "split runs while the video's films download (allow)")
        json.dump({"pid": sleeper.pid, "what": "footage fetch (studio.fetch)", "started": __import__("time").time()}, open(lk, "w"))
        try:
            quiet(PA.split, SLUG, "USS Missouri", None); blocked = False
        except SystemExit:
            blocked = True
        ok(blocked, "...but never while a fetch runs")
        os.remove(lk)
    finally:
        sleeper.kill()

    # ---- the headless run (the studio's own pipeline), claude faked
    steps_seen = []                                     # (the token audit's S15: where the planners' tokens are counted)

    def fake_many(jobs, parallel=3, log=print, fail=(), prose=()):
        steps_seen.append(dict(getattr(headless._CTX, "to", None) or {}))
        mm = meta(); out = {}
        for j_ in jobs:
            k = int(j_["name"][1:])
            out[j_["name"]] = (RuntimeError("claude stopped") if j_["name"] in fail else "Sure! here they are" if j_["name"] in prose
                               else json.dumps({"shots": raw_for(mm["parts"][k - 1])}))
            assert "## HERE: no file tools" in j_["prompt"] and j_["tools"] == "" and not j_.get("cwd")   # never a repo cwd
        return out
    saved_h = headless.run, headless.run_many
    try:
        headless.run = lambda prompt, cwd=None, tools="", model="sonnet", timeout=900, system=None: "Iowa class battleship\n"
        headless.run_many = fake_many
        for f in ("plan.json",):
            if os.path.exists(os.path.join(PD, f)):
                os.remove(os.path.join(PD, f))
        plan_h, _ = quiet(PA.run, SLUG, None, lambda *a: None)
        ok(plan_h and plan_h["subject"] == "Iowa class" and os.path.exists(os.path.join(PD, "plan.json"))
           and all(os.path.exists(os.path.join(PD, "plan_parts", f"c{k}.json")) for k in (1, 2, 3)),
           "run: the subject from one claude call, the parts written for the planners, merged into plan.json")
        ok(steps_seen and steps_seen[0].get("slug") == SLUG and steps_seen[0].get("step") == "plan"
           and getattr(headless._CTX, "to", None) is None,
           "run: the planners' tokens count to step 'plan' of the video's effort.json (headless.counting) - and only while it runs")
        ok(plan_h.get("subject_full") == "Iowa class battleship" and meta().get("subject_full") == "Iowa class battleship",
           f"run: the subject call's whole answer (cut to 'Iowa class') goes to meta.json and plan.json 'subject_full' "
           f"({plan_h.get('subject_full')}) - footage round 3, gap 14(e): fetch's subject films only")
        os.remove(os.path.join(PD, "plan.json"))
        headless.run_many = lambda jobs, parallel=3, log=print: fake_many(jobs, fail=("c2",))
        try:
            quiet(PA.run, SLUG, None, lambda *a: None); code = 0
        except SystemExit as e:
            code = e.code
        ok(code == 1 and not os.path.exists(os.path.join(PD, "plan.json")), "run: a planner that failed -> exit 1, no plan.json")
        headless.run_many = lambda jobs, parallel=3, log=print: fake_many(jobs, prose=("c3",))
        try:
            quiet(PA.run, SLUG, None, lambda *a: None); code = 0
        except SystemExit as e:
            code = e.code
        ok(code == 1, "run: an answer that is not JSON -> exit 1")
        headless.run = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("not logged in"))
        headless.run_many = fake_many
        plan_h2, _ = quiet(PA.run, SLUG, None, lambda *a: None)
        ok(plan_h2["subject"] == "", "run: a failed subject call plans without one (never 'the topic')")
        headless.run = lambda *a, **k: "I'm sorry, I can't tell a single subject from this text.\n"
        sl = []
        ok(PA._subject(PG.sentences(WD["words"]), sl.append) == "" and any("answered with a sentence" in x for x in sl),
           "run: a subject call that answers with a sentence (a refusal) = no subject, never 'I'm sorry'")
    finally:
        headless.run, headless.run_many = saved_h

    # ---- app/jobs.py s_plan: Gemini first (a 10-min video in ~4 min); the Claude planner agents only when Gemini cannot plan it
    from app import jobs as J
    J.PROJ = os.path.join(TMP, "projects")
    calls = []
    def fake_proc(j, args, cwd=None, poll=None, interval=3.0, filt=None, gem_ok=True):
        calls.append(args)
        if any("make_plan" in x for x in args) and not gem_ok:
            return 1
        json.dump({"shots": [{"id": 1, "start": 0.0, "kind": "video", "queries": ["x"], "overlays": []}]},
                  open(os.path.join(PD, "plan.json"), "w"))
        return 0
    saved_j = J.run_proc, headless.available
    try:
        job = {"id": "selftest", "slug": SLUG, "options": {"accent": "#F5A524", "captions": False, "style": "navalpower"},
               "stages": {"plan": {}}}
        for avail, gem_ok, want in ((True, True, ["make_plan"]), (False, True, ["make_plan"]), (True, False, ["make_plan", "plan_agents"]),
                                    (False, False, "raise")):
            os.remove(os.path.join(PD, "plan.json")) if os.path.exists(os.path.join(PD, "plan.json")) else None
            calls.clear(); job["stages"]["plan"] = {}
            headless.available = lambda ask=True, a_=avail: a_
            J.run_proc = lambda j, args, cwd=None, poll=None, interval=3.0, filt=None, g_=gem_ok: fake_proc(j, args, gem_ok=g_)
            try:
                J.s_plan(job); raised = False
            except RuntimeError:
                raised = True
            got = ["plan_agents" if "studio.plan_agents" in c else "make_plan" if any("make_plan" in x for x in c) else "?" for c in calls]
            ok((raised and got == ["make_plan"]) if want == "raise" else (got == want and job["stages"]["plan"].get("detail") == "1 shots"),
               f"s_plan with Gemini {'ok' if gem_ok else 'failing'}, headless claude {'on' if avail else 'off'}: {got}"
               + (" -> 'Planning failed'" if raised else ""))
    finally:
        J.run_proc, headless.available = saved_j

    # ---- the graphics pass: Gemini's plan + Claude's graphics while the footage downloads (plan_agents graphics / graphics-merge)
    ok(PG.check_overlays([{"type": "count", "at": 1, "value": 99}, {"type": "lower_third", "at": 1}], 0.0, lambda: set(),
                         lambda k, m: None, log=lambda *a: None) != []
       and PG.check_overlays([{"type": "count", "at": 1, "value": 99}, {"type": "lower_third", "at": 1}], 0.0, lambda: set(),
                             lambda k, m: None, log=lambda *a: None, strict=True) == [],
       "check_overlays: finish() as before; strict (the graphics pass) drops a count never said and a lower_third without text")
    ws = [{"w": x, "s": i * 0.4} for i, x in enumerate("Fourteen hundred and eighteen men, two hundred and fifty-one meters.".split())]
    ok(not {1418, 251} & PG.spoken_numbers(ws, 0, 99) and {1418, 251} <= PG.spoken_numbers(ws, 0, 99, spelled=True)
       and PG._spelled("in nineteen forty-one at a hundred and forty knots".split()) == {1941, 140}
       and PG._spelled("Eight fifteen-inch guns.".split()) == {8, 15},
       "spelled-out numbers (a voice-over made from a script) count in the graphics pass: 'fourteen hundred and eighteen' = 1418")
    script(beats=True)
    job_was = open(os.path.join(PD, "job.json"), "rb").read()   # (s_plan above saved its own job.json: the request's rules back)
    json.dump(JOB, open(os.path.join(PD, "job.json"), "w", encoding="utf-8"))
    wd_g = json.loads(json.dumps(WD))                  # sentence 20 spells its number out (same word count: same times)
    first20 = next(i for i, w in enumerate(wd_g["words"]) if w["s"] == STARTS[20])
    for i, x in enumerate("Fourteen hundred eighteen men aboard.".split()):
        wd_g["words"][first20 + i]["w"] = x
    json.dump(wd_g, open(os.path.join(PD, "words.json"), "w", encoding="utf-8"))
    for f in ("plan.json", "sources.json"):
        if os.path.exists(os.path.join(PD, f)):
            os.remove(os.path.join(PD, f))
    base = raw_for({"first": 0, "last": len(SENTS) - 1, "k": 1})
    at_s = lambda i: next(s for s in base if abs(s["start"] - (STARTS[i] if i else 0.0)) < 0.01)
    at_s(0)["template"] = {"type": "ft_chapter", "num": 1, "title": "THE START"}
    at_s(12)["template"] = {"type": "ft_kicker", "text": "1944 · PACIFIC"}
    at_s(14)["template"] = {"type": "ft_bignum", "value": 45000, "text": "TONS"}
    at_s(16)["overlays"] = [{"type": "lower_third", "at": 1.0, "at_word": "Sentence", "kicker": "THE SHIP", "text": "USS Missouri"}]
    at_s(18)["overlays"] = [{"type": "tag", "at": 1.0, "text": "storm"}]
    gp, _ = fin("navalpower", base)
    gp["shots"][0]["avoid"] = ["abc"]                 # a key another step wrote: the merge never loses it
    json.dump(gp, open(os.path.join(PD, "plan.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    made, out = quiet(PA.graphics, SLUG, None)
    gm = json.load(open(os.path.join(PD, "plan_parts", "gmeta.json"), encoding="utf-8"))
    ok(len(made) == PA.n_gparts(len(gp["shots"])) >= 2 and sum(p["shots"] for p in gm["parts"]) == len(gp["shots"])
       and PA.n_gparts(120) == 5 and PA.n_gparts(300) == 12 and PA.n_gparts(60, 2) == 2,
       f"graphics: about 22 shots per agent (10 min ~5, at most 12), every shot in one part ({made})")
    ok("ONE message with" in out and "NOT in the background" in out and "run_in_background: false" in out
       and 'subagent_type "graphics-part" (Sonnet without CLAUDE.md' in out and "run_in_background: true" not in out
       and "graphics-merge" in out and "before the sound brief" in out
       and "before render_parts" in out,
       "graphics prints the launch line: the agents in the foreground (2026-11-28: all back in ONE turn while the detached fetch "
       "downloads - a background agent woke the chat once more each), then graphics-merge before the sound brief")
    mv_ = open(os.path.join(ROOT, ".claude", "skills", "make-video", "SKILL.md"), encoding="utf-8").read()
    gl_ = mv_[mv_.find("**Then the GRAPHICS PASS"):][:2500] if "**Then the GRAPHICS PASS" in mv_ else ""
    ok("NOT in the background (`run_in_background: false`" in gl_ and "run_in_background: true" not in gl_,
       "the make-video skill's graphics pass starts its agents NOT in the background (they all come back in one turn)")
    gpr = {p["k"]: open(os.path.join(PD, "plan_parts", f"g{p['k']}.prompt.md"), encoding="utf-8").read() for p in gm["parts"]}
    at_s_plan = lambda i: next(s for s in json.load(open(os.path.join(PD, "plan.json"), encoding="utf-8"))["shots"]
                               if abs(s["start"] - (STARTS[i] if i else 0.0)) < 0.01)
    ids = {i: at_s_plan(i)["id"] for i in (5, 12, 14, 16, 18, 20, 22, 30, 50)}   # (before shot 50 is moved below)
    sid = ids.get
    part_of = lambda i: next(p["k"] for p in gm["parts"] if sid(i) in p["ids"])
    g1 = gpr[1]
    ok(g1.startswith("# Graphics pass, part 1 of") and "STOP - everything you need is in THIS file" in g1 and "Do NOT open" in g1
       and "plan_parts/g1.json" in g1 and "Edit no other file" in g1 and 'reply with one line: "g1:' in g1,
       "each graphics prompt: the STOP block and its one output file")
    ok(f'| "Fourteen hundred eighteen men aboard.' in gpr[part_of(20)] and "| template {\"type\":\"ft_kicker\"" in gpr[part_of(12)]
       and "OVERLAY RULES" in g1 and '{"type":"ft_inset"' in g1 and '{{"' not in g1 and "Never show a logo." in g1,
       "a row per shot with the words spoken over it and its graphics now; the style's devices (single braces), overlay rules, rules")
    ok(all(f"\n{i} |" not in gpr[1] for i in gm["parts"][1]["ids"][2:]) and "## Context only" in g1,
       "a prompt lists its own shots only (2 neighbours as context)")
    ok(any("beat 2 of 3" in t for t in gpr.values()) and sum("beat 2 of 3" in t for t in gpr.values()) == 1,
       "the script's beats in the part where they fall")
    before_bytes = open(os.path.join(PD, "plan.json"), "rb").read()
    json.dump({"shots": []}, open(os.path.join(PD, "plan_parts", "g1.json"), "w"))
    logs = []
    ok(PA.graphics_merge(SLUG, log=logs.append) is None and open(os.path.join(PD, "plan.json"), "rb").read() == before_bytes
       and any("NOT DONE: g2" in x and "--partial" in x for x in logs), f"a missing graphics part: NOT DONE, nothing merged ({logs[-1:]})")
    rows = {sid(20): {"id": sid(20), "template": {"type": "ft_bignum", "value": "1,418", "text": "MEN ABOARD"},
                      "overlays": [{"type": "stat", "at": 0.5, "at_word": "Fourteen", "value": 1418, "label": "men"}]},
            sid(5): {"id": sid(5), "overlays": [{"type": "stat", "at": 0.5, "at_word": "45,000", "value": 45000, "label": "tons",
                                                 "dur": 1.4},   # (placed on its word "45,000", 1.2 s into the 2.7 s shot)
                                                {"type": "count", "at": 2, "value": 99}, {"type": "lower_third", "at": 3}]},
            sid(22): {"id": sid(22), "overlays": [{"type": "tag", "at": 1, "text": "WEIGHT", "at_word": 1944}]},
            sid(14): {"id": sid(14), "template": None},
            sid(12): {"id": sid(12), "template": {"type": "ft_nonexistent", "text": "x"}},
            sid(16): {"id": sid(16), "overlays": [{"type": "stat", "at": 1, "value": 777}]},
            sid(18): {"id": sid(18), "overlays": []},
            sid(30): {"id": sid(30), "kind": "image", "start": 1.0, "queries": ["x"], "must_show": "y",
                      "template": {"type": "ft_chapter", "num": 7, "title": "THE STORM"}},
            sid(50): {"id": sid(50), "overlays": [{"type": "tag", "at": 1, "text": "MOVED"}]}}
    for p in gm["parts"]:
        mine = [r for i, r in rows.items() if i in p["ids"]]
        if p["k"] == 1:
            mine += [{"id": gm["parts"][-1]["ids"][-1], "template": None}, {"id": "abc"}]
        json.dump({"shots": mine}, open(os.path.join(PD, "plan_parts", f"g{p['k']}.json"), "w"))
    latest = json.load(open(os.path.join(PD, "plan.json"), encoding="utf-8"))   # the LATEST plan.json: changed after the split
    moved = next(s for s in latest["shots"] if s["id"] == sid(50)); moved["start"] = round(moved["start"] + 0.5, 3)
    next(s for s in latest["shots"] if s["id"] == sid(22))["miss"] = "soft"
    json.dump(latest, open(os.path.join(PD, "plan.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    pre = open(os.path.join(PD, "plan.json"), "rb").read()
    sleeper = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])
    lk = os.path.join(PD, ".fetch.lock")
    try:
        json.dump({"pid": sleeper.pid, "what": "footage fetch (studio.fetch)", "started": __import__("time").time()}, open(lk, "w"))
        logs = []
        gpl = PA.graphics_merge(SLUG, log=logs.append)
        json.dump({"pid": sleeper.pid, "what": "review fill", "started": __import__("time").time()}, open(lk, "w"))
        try:
            PA.graphics_merge(SLUG, log=lambda *a: None); blocked = False
        except SystemExit:
            blocked = True
        ok(gpl is not None and blocked, "graphics-merge writes while the footage fetch runs (allow) - never under another step's lock")
    finally:
        sleeper.kill()
        if os.path.exists(lk):
            os.remove(lk)
    by = {s["id"]: s for s in gpl["shots"]}
    ok([(s["id"], s["start"], s["kind"], s["queries"], s["must_show"]) for s in gpl["shots"]]
       == [(s["id"], s["start"], s["kind"], s["queries"], s["must_show"]) for s in latest["shots"]],
       "graphics-merge never changes a shot's id, start, kind, queries or must_show (an agent's 'kind' / 'start' ignored)")
    ok(by[sid(20)].get("template") == {"type": "ft_bignum", "value": 1418, "text": "MEN ABOARD"}
       and [o["value"] for o in by[sid(20)]["overlays"] if o["type"] == "stat"] == [1418],
       f"a device through the plan's own checks ('1,418' -> 1418) + a stat the narrator spells out kept ({by[sid(20)]})")
    o5 = by[sid(5)]["overlays"]
    ok([o["type"] for o in o5] == ["stat"] and [o.get("at_word") for o in by[sid(22)]["overlays"]] == ["1944"]
       and any("dropped count 99 (not spoken" in x for x in logs) and any("empty lower_third overlay dropped" in x for x in logs),
       f"overlays checked like a plan's, strict: an unspoken count and a text-less lower_third go, a number at_word as a word ({o5})")
    ok("template" not in by[sid(14)] and by[sid(12)].get("template", {}).get("type") == "ft_kicker"
       and any("'ft_nonexistent' dropped" in x for x in logs),
       "template null removes it; an invalid new template is dropped and the shot keeps the one it had")
    ok(by[sid(16)]["overlays"] and by[sid(16)]["overlays"][0]["type"] == "lower_third" and by[sid(18)]["overlays"] == []
       and any("current ones stay" in x for x in logs), "overlays that all fail: the current ones stay; [] removes them")
    ch = [s["template"]["num"] for s in gpl["shots"] if (s.get("template") or {}).get("type") == "ft_chapter"]
    ok(ch == [1, 2], f"chapter cards numbered on the final shots after the merge ({ch})")
    ok(by[sid(50)]["overlays"] == [] or all(o.get("text") != "MOVED" for o in by[sid(50)]["overlays"]),
       "a row whose shot moved since the split is left out")
    ok(any("rows left out: their shot changed since the split" in x for x in logs) and any("not one of this part's shots" in x for x in logs)
       and any("without a usable id" in x for x in logs), "...and said; another part's id / no id: that row only is left out")
    ok(by[sid(22)].get("miss") == "soft" and gpl["shots"][0].get("avoid") == ["abc"],
       "applied onto the LATEST plan.json: keys other steps wrote meanwhile stay")
    ok(open(os.path.join(PD, "plan_parts", "plan.before_graphics.json"), "rb").read() == pre
       and any(x.startswith("[graphics] g1:") and "templates" in x and "now" in x for x in logs)
       and any("plan.json:" in x and "(before:" in x for x in logs), "the plan before the merge kept; one count line per part + totals")
    after = open(os.path.join(PD, "plan.json"), "rb").read()
    logs = []
    PA.graphics_merge(SLUG, log=logs.append)
    ok(open(os.path.join(PD, "plan.json"), "rb").read() == after and any("nothing to change" in x for x in logs),
       "graphics-merge again = the same plan.json (a step that rewrote it from an older read: merge again)")
    os.remove(os.path.join(PD, "plan_parts", f"g{len(gm['parts'])}.json"))
    logs = []
    ok(PA.graphics_merge(SLUG, log=logs.append) is None and PA.graphics_merge(SLUG, partial=True, log=logs.append) is not None
       and any("--partial:" in x for x in logs), "--partial merges the parts that are done, names the missing one")
    wd_t = json.loads(json.dumps(wd_g))
    for w in wd_t["words"]:
        w["s"] = round(w["s"] * 1.02, 2); w["e"] = round(w["e"] * 1.02, 2)
    json.dump(wd_t, open(os.path.join(PD, "words.json"), "w", encoding="utf-8"))
    logs = []
    ok(PA.graphics_merge(SLUG, partial=True, log=logs.append) is None and any("words.json changed since the graphics split" in x for x in logs),
       "graphics-merge refuses parts made on other timings (a voice-over made again)")
    json.dump(wd_g, open(os.path.join(PD, "words.json"), "w", encoding="utf-8"))
    ins = S.get("insolite")
    vid, img = {"start": 4.0, "kind": "video", "overlays": []}, {"start": 8.0, "kind": "image", "overlays": []}
    say_ = []
    c_v = PA._gfx_row(vid, {"template": {"type": "item_card", "caption": "Thing"}}, ins, set(), None, [], 8.0, say_.append)
    c_i = PA._gfx_row(img, {"template": {"type": "item_card", "caption": "Thing"}}, ins, set(), None, [], 12.0, say_.append)
    ok(c_v[2] == 1 and "template" not in vid and vid["kind"] == "video" and c_i[0] == 1 and img["template"]["type"] == "item_card"
       and any("needs an image shot" in x for x in say_), "an item_card only on an image shot: kinds never change in the graphics pass")
    tw = [{"id": i + 1, "start": float(i * 3), "kind": "image" if i == 4 else "video", "overlays": [],
           **({"transition": "whip"} if i in (3, 6) else {"transition": "smash"} if i == 1 else {})} for i in range(8)]
    tw0 = json.loads(json.dumps(tw))
    gm_w = {"shots": {str(s["id"]): s["start"] for s in tw}, "parts": [{"k": 1, "ids": [s["id"] for s in tw]}]}
    lw = PA._gapply({"shots": tw}, gm_w, {1: [{"id": 5, "template": {"type": "item_card", "caption": "Thing"}}]}, ins, set(), [], 30.0)
    ok([s.get("transition") for s in tw] == [None, "smash", None, "whip", "whip", "whip", "whip", None]
       and any("cuts redone" in x and "2 changed" in x and "1 hand-set kept" in x for x in lw),
       f"the style's whip cuts redone on the final shots (every 3rd, into / out of the new card), a hand-set cut kept, said "
       f"({[s.get('transition') for s in tw]}, {lw[-1:]})")
    lw = PA._gapply({"shots": tw0}, gm_w, {1: [{"id": 5, "overlays": [{"type": "tag", "at": 1, "text": "x"}]}]}, ins, set(), [], 30.0)
    ok([s.get("transition") for s in tw0] == [None, "smash", None, "whip", None, None, "whip", None] and not any("cuts redone" in x for x in lw),
       "...and only when the merge changed a template / point: an overlay-only merge leaves every cut as it was")
    from studio import progress as PR, joblock as JL
    from app import status as ST
    saved_p = PR.ROOT, ST.PROJ
    PR.ROOT, ST.PROJ = TMP, os.path.join(TMP, "projects")
    try:
        os.makedirs(os.path.join(TMP, "projects", "pa_selftest_prog"), exist_ok=True)
        json.dump({"id": "x", "status": "running", "stage": "fetch", "stages": {k: {"label": k, "status": "waiting", "pct": 0}
                                                                          for k in ST.ORDER}},
                  open(os.path.join(TMP, "projects", "pa_selftest_prog", "job.json"), "w"))
        PR.set("pa_selftest_prog", "footage", 40, "12/60 shots", quiet=True)
        PR.note("pa_selftest_prog", "plan", "60 shots, graphics: 40 devices")
        d = PR.load("pa_selftest_prog")
        jj = json.load(open(os.path.join(TMP, "projects", "pa_selftest_prog", "job.json"), encoding="utf-8"))
        ok(d["current"] == "footage" and d["steps"]["footage"]["pct"] == 40 and d["steps"]["plan"]["detail"].endswith("40 devices")
           and jj["stage"] == "fetch" and jj["stages"]["plan"]["detail"].endswith("40 devices"),
           "progress.note: the plan's line gets the graphics count, the bar and the page stay on Footage")
    finally:
        PR.ROOT, ST.PROJ = saved_p
    for argv, what in ((["graphics-merge"], "graphics-merge without a slug"), (["graphics", "pa_no_such_video"], "graphics without a plan")):
        try:
            quiet(PA.main, argv); code = 0
        except SystemExit as e:
            code = e.code
        ok(code not in (0, None), f"the CLI refuses {what}")
    json.dump(WD, open(os.path.join(PD, "words.json"), "w", encoding="utf-8"))
    open(os.path.join(PD, "job.json"), "wb").write(job_was)

    # ---- CLI guards
    for argv, what in ((["splt", SLUG], "a typo"), (["split", SLUG], "split without --subject")):
        try:
            PA.main(argv); code = 0
        except SystemExit as e:
            code = e.code
        ok(code not in (0, None), f"the CLI refuses {what}")
    ok(PA.cli_subject("USS New Jersey") == "USS New Jersey" and PA.cli_subject("McDonald's") == "McDonald's"
       and PA.cli_subject("“Halsey’s Typhoon”") == "Halsey's Typhoon" and PA.cli_subject("none") == "" and PA.cli_subject(None) == "",
       "--subject keeps the console's words (3 words, apostrophes), quotes out, 'none' = none")
    try:
        PA.cli_subject("the five word long subject"); code = 0
    except SystemExit as e:
        code = e.code
    ok(code and "1-4 words" in str(code), "--subject with more than 4 words is refused in plain words")
    quiet(PA.main, ["split", SLUG, "--subject", "USS New Jersey", "--parts", "2"])
    ok(meta()["subject"] == "USS New Jersey" and 'SUBJECT LOCK' in prompt(1) and '"USS New Jersey"' in prompt(1),
       "split --subject \"USS New Jersey\": the whole name (it was cut to 'USS New')")
    quiet(PA.main, ["split", SLUG, "--subject", "--parts", "2"])
    ok(meta()["subject"] == "" and len(meta()["parts"]) == 2, "--subject with its value dropped (PowerShell's empty \"\") = no subject")
    wd_t = json.loads(json.dumps(WD))                  # the same words, voiced again: other times
    for w in wd_t["words"]:
        w["s"] = round(w["s"] * 1.02, 2); w["e"] = round(w["e"] * 1.02, 2)
    wd_t["duration"] = round(WD["duration"] * 1.02, 2)
    json.dump(wd_t, open(os.path.join(PD, "words.json"), "w", encoding="utf-8"))
    for k in (1, 2):
        json.dump({"shots": [{"start": 0.0, "kind": "video", "queries": ["a"]}]}, open(os.path.join(PD, "plan_parts", f"c{k}.json"), "w"))
    logs = []
    ok(PA.merge(SLUG, log=logs.append) is None and any("other timings" in x for x in logs),
       "merge refuses parts planned on the same sentences with other times (a voice-over made again)")
    json.dump(WD, open(os.path.join(PD, "words.json"), "w", encoding="utf-8"))
    wd2 = mk_words(119); json.dump(wd2, open(os.path.join(PD, "words.json"), "w", encoding="utf-8"))
    logs = []
    for k in (1, 2):
        json.dump({"shots": [{"start": 0.0, "kind": "video", "queries": ["a"]}]}, open(os.path.join(PD, "plan_parts", f"c{k}.json"), "w"))
    ok(PA.merge(SLUG, log=logs.append) is None and any("words.json changed" in x for x in logs), "merge refuses parts planned on other words")

    # ---- 2026-11-16 (bug mwf3kh6m): a French voice-over's must_show came out in French and the footage checks (SigLIP, the title
    # rules) read English. On a non-English transcript only, every planner prompt asks for "must_show_en" (the same caption in
    # English) next to must_show (the title card, in the script's language), and the merge keeps it - also on a split piece with its
    # parent's caption. An English transcript's prompts never mention it and an English plan never gets one
    json.dump(WD, open(os.path.join(PD, "words.json"), "w", encoding="utf-8"))
    FR = "pa_selftest_fr"
    FD = os.path.join(TMP, "projects", FR)
    os.makedirs(FD, exist_ok=True)
    fw, t = [], 0.0
    for i in range(36):
        for w in f"La phrase {i} raconte la suite de l'histoire, et le récit avance encore.".split():
            fw.append({"w": w, "s": round(t, 2), "e": round(t + 0.35, 2)}); t += 0.4
        t += 0.3
    fwd = {"duration": round(t, 2), "words": fw, "language": "fr"}
    json.dump(fwd, open(os.path.join(FD, "words.json"), "w", encoding="utf-8"))
    json.dump({"slug": FR, "title": "Test", "status": "waiting", "options": {"accent": "#F5A524", "captions": False}},
              open(os.path.join(FD, "job.json"), "w", encoding="utf-8"))
    quiet(PA.split, FR, "", 2)
    fp1 = open(os.path.join(FD, "plan_parts", "c1.prompt.md"), encoding="utf-8").read()
    fex = json.loads(fp1.split("one shot like this (no comments in the file):\n", 1)[1].split("\n", 1)[0])
    rule = getattr(PG, "MS_EN_RULE", "(no MS_EN_RULE)")
    ok(list(fex)[:4] == ["start", "kind", "must_show", "must_show_en"] and rule in fp1 and fp1.count(rule) == 2,
       f"a French transcript: the planner's example shot has \"must_show_en\" right after must_show, and the rule is in its own "
       f"list and in the brief ({list(fex)[:4]}, the rule {fp1.count(rule)} times)")
    gfr = PG.prepare(FR, None, "", log=lambda *a: None)["prompt"].format(k=1, n=1, lines="0.0 | x", subject="")
    ok(rule in gfr and '"must_show":"<what the viewer should see>","must_show_en":"' in gfr,
       "...Gemini's prompt asks for it too (its JSON shape and its shot rules)")
    quiet(PA.split, SLUG, "USS Missouri", 2)
    gen = PG.prepare(SLUG, "navalpower", "USS Missouri", log=lambda *a: None)["prompt"]
    ok("must_show_en" not in prompt(1) and "must_show_en" not in gen and "must_show_en" not in prompt(2),
       "an English transcript: no planner prompt mentions must_show_en (they are as before)")
    fm = json.load(open(os.path.join(FD, "plan_parts", "meta.json"), encoding="utf-8"))
    fst = [s["s"] for s in PG.sentences(fw)]
    for p in fm["parts"]:
        sh = [{"start": fst[i] if i else 0.0, "kind": "video", "queries": [f"old village street {i} footage", "village at night", "street"],
               "must_show": f"Une rue du vieux village {i}", "must_show_en": f"An old village street {i}", "overlays": []}
              for i in range(p["first"], p["last"] + 1, 2)]
        sh[-1].pop("must_show_en")                     # (one shot without it: a planner that left it out)
        json.dump({"shots": sh}, open(os.path.join(FD, "plan_parts", f"c{p['k']}.json"), "w", encoding="utf-8"))
    fplan = PA.merge(FR, log=lambda *a: None) or {"shots": []}
    fsh = fplan["shots"]
    left = {f"Une rue du vieux village {max(range(p['first'], p['last'] + 1, 2))}" for p in fm["parts"]}
    want = lambda s: None if s["must_show"] in left else "An old village street " + s["must_show"].rsplit(" ", 1)[1]
    bad = [(s["must_show"], s.get("must_show_en")) for s in fsh if s.get("must_show_en") != want(s)]
    pieces = [s for s in fsh if s.get("ms_parent") and s["must_show"] not in left]
    ok(fsh and not bad and pieces and all(s["must_show"].startswith("Une rue") for s in fsh),
       f"...the merge keeps must_show_en beside the French must_show (its title card), on the split pieces with their parent's "
       f"caption too; a shot planned without one stays without ({len(fsh)} shots, {len(pieces)} pieces; wrong: {bad[:3]})")
    P_en = PG.prepare(SLUG, None, "USS Missouri", log=lambda *a: None)
    pe = PG.finish(SLUG, P_en, [{"start": 0.0, "kind": "video", "queries": ["USS Missouri at sea"], "must_show": "USS Missouri at sea",
                                 "must_show_en": "USS Missouri at sea", "overlays": []}], log=lambda *a: None)
    ok(pe["shots"] and not any("must_show_en" in s for s in pe["shots"]),
       "...an English plan never keeps one (a planner that wrote it anyway): its footage is judged exactly as before")
    # (the review of F2, 2026-11-16) finish's own English checks read that caption too, never the French must_show: a French line
    # about a megalodon is a line no camera filmed (plan_nofilm: its fossil searches, an AI-image candidate), a French topic
    # explainer's short search rest takes the caption's clause (unlock_queries - never "Campus de l université de Toin"), a shot
    # planned with no search searches its caption
    at7 = lambda i: fst[i] if i else 0.0
    sh7 = [{"start": at7(0), "kind": "video", "queries": ["old village street footage"], "must_show": "Une rue du vieux village",
            "must_show_en": "An old village street", "overlays": []},
           {"start": at7(3), "kind": "video", "queries": ["megalodon shark hunting whale footage", "great white shark attack seal"],
            "must_show": "Un mégalodon chasse une baleine", "must_show_en": "A megalodon hunting a whale", "overlays": []},
           {"start": at7(6), "kind": "video", "queries": ["ocean waves footage"], "must_show": "La mer", "must_show_en": "The sea",
            "overlays": []},
           {"start": at7(9), "kind": "video", "queries": [], "must_show": "Une fenêtre allumée la nuit",
            "must_show_en": "A lit window at night", "overlays": []}]
    pf = PG.finish(FR, PG.prepare(FR, None, "", log=lambda *a: None), json.loads(json.dumps(sh7)), log=lambda *a: None)
    by7 = {round(s["start"], 2): s for s in pf["shots"]}
    meg, win = by7.get(round(at7(3), 2)) or {}, by7.get(round(at7(9), 2)) or {}
    ok(meg.get("nofilm_name") == "megalodon" and str(meg.get("nofilm") or "").startswith("an extinct animal")
       and meg.get("queries", [""])[0] == "Megalodon fossil" and win.get("queries", [""])[0] == "A lit window at night",
       f"a French plan: 'Un mégalodon chasse une baleine' / 'A megalodon hunting a whale' is a line no camera filmed - its fossil "
       f"searches first, never the living shark (finish read the French must_show: no line marked); a shot planned with no search "
       f"searches its English caption ({meg.get('nofilm_name')}, {meg.get('queries')}, {win.get('queries')})")
    Pt = PG.prepare(FR, None, "Perovskite solar", log=lambda *a: None)
    sh7t = [{"start": at7(0), "kind": "video", "queries": ["Perovskite solar cell close up"], "must_show": "Une cellule pérovskite",
             "must_show_en": "A perovskite solar cell", "overlays": []},
            {"start": at7(3), "kind": "video", "queries": ["Perovskite solar Toin University", "solar cell lab footage"],
             "must_show": "Campus de l'université de Toin et son laboratoire",
             "must_show_en": "Toin University campus and research lab", "overlays": []}]
    ptp = PG.finish(FR, Pt, json.loads(json.dumps(sh7t)), log=lambda *a: None)
    toin = {round(s["start"], 2): s for s in ptp["shots"]}.get(round(at7(3), 2)) or {}
    ok(Pt.get("topic") and toin.get("queries") and any("Toin University" in q for q in toin["queries"])
       and not any(re.search(r"(?i)campus de|universit[ée] de|laboratoire", q) for q in toin["queries"]),
       f"a French topic explainer ('Perovskite solar'): a line that does not say it loses the subject's words from its searches and "
       f"the short rest takes the English caption's clause - never a French one ({toin.get('queries')})")
    # ==== Reaper Intelligence Phase 1 (2026-11-23, "Say it once"): Gemini reads the member's rules + their remembered taste (after its
    # .format), the planner and graphics prompts carry the taste after the rules, a never-template is dropped by finish and by the
    # graphics merge's new rows - a hand edit stays; no rules + no taste (or the taste off) = Gemini's prompt byte for byte as before
    print("Reaper Intelligence Phase 1: the member's rules + taste in every planner prompt")
    from studio import taste as TS                         # noqa: E402
    from app.reqtool import DEFAULT_RULES                  # noqa: E402
    TSNAP, JP_ = os.path.join(PD, TS.SNAP), os.path.join(PD, "job.json")
    RULES_ = JOB["options"]["rules"]


    def job_rules(rules):
        j_ = json.loads(json.dumps(JOB))
        if rules is None:
            j_["options"].pop("rules", None)
        else:
            j_["options"]["rules"] = rules
        json.dump(j_, open(JP_, "w", encoding="utf-8"))


    def gemini_prompts(raw_shots, logs=None, style="navalpower"):
        """make_plan on the stubbed Gemini -> (the prompts it sent, the plan): the snapshot + the part cache cleared first (the taste
        of now, every part asked again)"""
        for p_ in (TSNAP, os.path.join(PD, "plan.json")):
            with contextlib.suppress(OSError):
                os.remove(p_)
        shutil.rmtree(os.path.join(PD, "plan_parts", "gemini"), ignore_errors=True)
        saved_, ps_ = (PG._client, PG.detect_subject, PG._ask), []
        PG._client, PG.detect_subject = (lambda: None), (lambda c, s, log=print: "USS Missouri")
        PG._ask = lambda c, p, log, attempts=14, **kw: (ps_.append(p), [json.loads(json.dumps(x)) for x in raw_shots] if len(ps_) == 1 else [])[1]
        try:
            pl_ = PG.make_plan(SLUG, accent="#F5A524", captions=False, style=style, channel="Barndo Central",
                               log=logs.append if logs is not None else (lambda *a: None))
        finally:
            PG._client, PG.detect_subject, PG._ask = saved_
        return ps_, pl_


    def has_tpl(pl_, name):
        return any((s_.get("template") or {}).get("type") == name for s_ in pl_["shots"])


    RAW_T = raw_for({"first": 0, "last": 29, "k": 1})
    for s_ in RAW_T:
        if s_["start"] == STARTS[5]:                       # "The battleship weighed 45,000 tons loaded."
            s_["template"] = {"type": "ft_bignum", "value": 45000, "text": "TONS", "at_word": "45,000"}
    for p_ in glob.glob(os.path.join(TMP, "taste", "*")):
        os.remove(p_)
    job_rules(None)
    P0 = PG.prepare(SLUG, "navalpower", "USS Missouri", log=lambda *a: None)
    N0 = (len(P0["sents"]) + PG.CHUNK - 1) // PG.CHUNK
    WANT0 = P0["prompt"].format(k=1, n=N0, lines="\n".join(f"{s['s']:.1f} | {s['text']}" for s in P0["sents"][:PG.CHUNK]),
                                subject=P0["subject"])
    p_none, plan_none = gemini_prompts(RAW_T)
    job_rules(DEFAULT_RULES)
    p_def, _ = gemini_prompts(RAW_T)
    ok(p_none[0] == WANT0 and p_def[0] == WANT0 and has_tpl(plan_none, "ft_bignum"),
       "no rules + no taste: Gemini's prompt byte for byte as before (its part cache stays valid); the page's old pre-filled default "
       "box counts as no rules - the same bytes")
    TS.add("big bold numbers on every stat {k} {lines} {subject}", "graphics", all_=True)
    TS.add("slower cuts, let the footage breathe", "pace", all_=True)
    TS.add("calm piano music under the voice", "sound", all_=True)
    TS.add("I hate that big number card", never="ft_bignum", all_=True)
    os.environ["YTA_TASTE"] = "0"
    try:
        job_rules(None)
        p_off, plan_off = gemini_prompts(RAW_T)
    finally:
        os.environ.pop("YTA_TASTE", None)
    ok(p_off[0] == WANT0 and has_tpl(plan_off, "ft_bignum") and not os.path.exists(TSNAP),
       "the taste off (YTA_TASTE=0) with lines remembered: the same bytes, the never-template kept, no snapshot written")
    job_rules(RULES_)
    lg_ = []
    p_t, plan_t = gemini_prompts(RAW_T, lg_)
    TB = TS.block(SLUG, "plan", root=os.path.join("projects", SLUG))
    ok(bool(TB) and p_t[0] == WANT0 + "\n\n" + PG.RULES_HEAD + "\n" + RULES_ + "\n\n" + TB,
       "Gemini's prompt = the brief, then THE MEMBER'S RULES (their words), then THE MEMBER'S TASTE - after the .format()")
    ok(PG.RULES_HEAD == ("THE MEMBER'S RULES (their own words - they beat the style above; the shot rules, the JSON format and never "
                         "inventing a fact still hold):") and "{k} {lines} {subject}" in p_t[0] and "calm piano music" not in p_t[0]
       and "- never the template ft_bignum" in p_t[0] and '- pace: "slower cuts' in p_t[0],
       "the rules' header exactly; braces in the member's words stay as they are; the plan gets the never / pace / graphics lines, "
       "never the sound ones")
    ok(not has_tpl(plan_t, "ft_bignum") and any("its template ft_bignum dropped - the member's taste: never ft_bignum" in x for x in lg_)
       and any("templates the member's taste never wants dropped" in x for x in lg_),
       "finish (Gemini's path - the agents' merge runs the same finish) drops a never-template and says so")
    ok(any("Gemini's prompt ends with the member's rules (2 lines) + their remembered taste (3 lines)" in x for x in lg_)
       and not any("big bold" in x or "Never show a logo" in x for x in lg_),
       "the log says counts only - never the member's words (a bug report carries the logs)")
    p_t2, _ = gemini_prompts(RAW_T)
    ok(p_t2[0] == p_t[0], "the same rules + taste again: the same prompt (a retry hits the part cache)")
    quiet(PA.split, SLUG, "USS Missouri", None)
    c1t = prompt(1)
    ir_, it_ = c1t.find("## The member's rules (they beat the style)"), c1t.find("## The member's taste (after their rules)")
    ok(0 < ir_ < it_ and c1t[it_:].split("\n", 1)[1].startswith(TB) and len(TB) - len(TS.HEAD) - 1 <= TS.CAPS["plan"]
       and c1t.count(TS.HEAD) == 1 and RULES_ in c1t[ir_:it_],
       "the planner agents' prompt: the taste right after the member's rules, once, within the 600-character cap")
    quiet(PA.graphics, SLUG)
    g1t = open(os.path.join(PD, "plan_parts", "g1.prompt.md"), encoding="utf-8").read()
    TG = TS.block(SLUG, "graphics", root=os.path.join("projects", SLUG))
    gr_, gt_ = g1t.find("## The member's rules (they beat the style)"), g1t.find("## The member's taste (after their rules)")
    ok(0 < gr_ < gt_ and g1t[gt_:].split("\n", 1)[1].startswith(TG) and len(TG) - len(TS.HEAD) - 1 <= TS.CAPS["graphics"]
       and "- never the template ft_bignum" in TG and "slower cuts" not in TG and "calm piano" not in TG,
       "the graphics agents' prompt: the taste after the rules (never + graphics lines only), within the 450-character cap")
    from studio import styles as S3_, user_styles as US3_   # noqa: E402  (the graphics round 2's S2 / UT come later in this file)
    nv_, UT = S3_.get("navalpower"), set(US3_.template_names())
    W45 = [{"w": w, "s": round(10 + i * 0.4, 2), "e": round(10.35 + i * 0.4, 2)} for i, w in enumerate("The ship weighed 45,000 tons.".split())]
    s_a, say_a, s_b, say_b = {"id": 9, "start": 10.0, "kind": "video", "overlays": []}, [], {"id": 9, "start": 10.0, "kind": "video", "overlays": []}, []
    row_ = {"template": {"type": "ft_bignum", "value": 45000, "text": "TONS"}}
    c_a = PA._gfx_row(s_a, json.loads(json.dumps(row_)), nv_, UT, None, W45, 60.0, say_a.append, never={"ft_bignum"})
    c_b = PA._gfx_row(s_b, json.loads(json.dumps(row_)), nv_, UT, None, W45, 60.0, say_b.append)
    ok(not s_a.get("template") and c_a[2] == 1 and any("ft_bignum dropped - the member's taste: never ft_bignum" in x for x in say_a)
       and (s_b.get("template") or {}).get("type") == "ft_bignum",
       f"the graphics row check drops an agent's NEW never-row, said ({say_a}) - the same row without the taste is set")
    hand_ = {"type": "ft_bignum", "value": 45000, "text": "TONS", "at_word": "45,000"}
    plan_h = {"style": "navalpower", "shots": [{"id": 1, "start": 0.0, "kind": "video", "queries": ["a"], "overlays": [],
                                                "template": dict(hand_)},
                                               {"id": 2, "start": 5.0, "kind": "video", "queries": ["b"], "overlays": []}]}
    gm_h = {"slug": SLUG, "style": "navalpower", "shots": {"1": [0.0, 5.0], "2": [5.0, 21.0]}, "parts": [{"k": 1, "ids": [1, 2]}]}
    lh_ = PA._gapply(plan_h, gm_h, {1: [{"id": 2, "template": dict(row_["template"])}]}, nv_, UT, W45, 20.0)
    plan_h2 = json.loads(json.dumps(plan_h))
    plan_h2["shots"][1].pop("template", None)
    PA._gapply(plan_h2, dict(gm_h, slug=None), {1: [{"id": 2, "template": dict(row_["template"])}]}, nv_, UT, W45, 20.0)
    ok(plan_h["shots"][0].get("template", {}).get("type") == "ft_bignum" and not plan_h["shots"][1].get("template")
       and any("never ft_bignum" in x for x in lh_) and (plan_h2["shots"][1].get("template") or {}).get("type") == "ft_bignum",
       "the graphics merge: the agent's new never-row is dropped (the merge's gmeta names the video), the member's HAND edit of the "
       "same template stays (the re-check keeps it); without the taste the row is set")
    # (2026-11-23 judge fixes) the planners get a never-row's template name only - the member's words stay in show; the snapshot
    # notes what each reader got (done's TASTE APPLIED reads it)
    rd_ = (json.load(open(TSNAP, encoding="utf-8")).get("read") or {}) if os.path.exists(TSNAP) else {}
    nid_ = next((x["id"] for x in TS.items() if x["never"] == "ft_bignum"), None)
    ok("I hate that big number card" not in p_t[0] and "I hate that big number card" not in c1t and "I hate that big number card" not in g1t
       and "I hate that big number card" in TS.block(SLUG, "show", root=os.path.join("projects", SLUG)),
       "a never-row in Gemini's / the planners' / the graphics agents' prompt names only the template (the member's words: show)")
    ok(nid_ and nid_ in (rd_.get("plan") or {}).get("got", []) and nid_ in (rd_.get("graphics") or {}).get("got", [])
       and nid_ in (rd_.get("never") or {}).get("got", []) and not (rd_.get("never") or {}).get("unknown"),
       f"the snapshot notes what the plan / graphics / never readers got ({sorted(rd_)})")
    # (judge fix 6) no rules + a taste: the prompts' no-rules line gives way to the taste - never "follow the style, its graphics
    # included" right above "fewer animations"; no taste: the bytes as before
    job_rules(None)
    with contextlib.suppress(OSError):
        os.remove(TSNAP)
    quiet(PA.split, SLUG, "USS Missouri", None)
    quiet(PA.graphics, SLUG)
    c1n, g1n = prompt(1), open(os.path.join(PD, "plan_parts", "g1.prompt.md"), encoding="utf-8").read()
    EXC = ("## The member's rules (they beat the style)\n(no rules given - follow the style, its graphics included, except where the "
           "member's taste below asks otherwise)\n\n## The member's taste (after their rules)\n" + TS.HEAD)
    ok(EXC in c1n and EXC in g1n and PA.NO_RULES_TASTE in c1n and "its graphics included)" not in c1n + g1n,
       "no rules + a graphics taste: the planner's and the graphics agent's no-rules line says the taste below wins")
    for p_ in glob.glob(os.path.join(TMP, "taste", "*")):
        os.remove(p_)
    with contextlib.suppress(OSError):
        os.remove(TSNAP)
    quiet(PA.split, SLUG, "USS Missouri", None)
    quiet(PA.graphics, SLUG)
    c1e, g1e = prompt(1), open(os.path.join(PD, "plan_parts", "g1.prompt.md"), encoding="utf-8").read()
    OLD = "## The member's rules (they beat the style)\n(no rules given - follow the style, its graphics included)\n"
    ok(OLD in c1e and OLD in g1e and "except where the member's taste" not in c1e + g1e and TS.HEAD not in c1e + g1e,
       "no rules + no taste: the no-rules line byte for byte as before, no taste block")
    # (judge fix 3) a never-line on the style's BASE footage template (a hand-written taste.json: add refuses it) - finish keeps the
    # plain footage template on every shot, and notes it (done: "not applied ... base footage shot")
    BT = PA.base_templates(S3_.get("teal_dossier"))
    RAW_B = raw_for({"first": 0, "last": 29, "k": 1})
    for n_, s_ in enumerate(RAW_B):
        if n_ % 2 == 0:
            s_["template"] = {"type": "teal_dossier_footage", "mode": "archive", "year": str(1940 + n_), "on_cut": True}
    _, plan_c = gemini_prompts(RAW_B, style="teal_dossier")             # (the control: no taste at all)
    nb0 = sum(1 for s_ in plan_c["shots"] if (s_.get("template") or {}).get("type") == "teal_dossier_footage")
    os.makedirs(os.path.join(TMP, "taste"), exist_ok=True)
    json.dump({"v": 1, "told": "2026-11-23", "undo": [], "items": [
        {"id": "base0001", "text": "I hate that grey archive frame", "area": "graphics", "never": "teal_dossier_footage", "niche": "*",
         "label": "all your long videos", "style": None, "by": "member", "src": "chat", "slug": None, "made": 1.0, "hidden": False}]},
        open(os.path.join(TMP, "taste", "taste.json"), "w", encoding="utf-8"))
    lgb = []
    _, plan_b = gemini_prompts(RAW_B, lgb, style="teal_dossier")
    nb1 = sum(1 for s_ in plan_b["shots"] if (s_.get("template") or {}).get("type") == "teal_dossier_footage")
    rdb = (json.load(open(TSNAP, encoding="utf-8")).get("read") or {}).get("never") or {}
    ok(BT == ["teal_dossier_footage"] and nb0 >= 5 and nb1 == nb0 and not any("dropped - the member's taste" in x for x in lgb)
       and rdb.get("base") == ["base0001"] and rdb.get("got") == [],
       f"a never-line on the style's base footage template: finish keeps it on every shot (no taste {nb0}, with it {nb1}), noted "
       f"as the base")
    td_ = S3_.get("teal_dossier")                           # ...and the graphics merge: an agent's row that puts the style's base
    W40 = [{"w": w_, "s": round(10 + i_ * 0.4, 2), "e": round(10.35 + i_ * 0.4, 2)}   # footage template on a shot stays (the merge
           for i_, w_ in enumerate("In 1940 the archive film shows the old harbour again.".split())]   # leaves it off the never-set)
    plan_bb = {"style": "teal_dossier", "shots": [{"id": 1, "start": 0.0, "kind": "video", "queries": ["a"], "overlays": []},
                                                  {"id": 2, "start": 10.0, "kind": "video", "queries": ["b"], "overlays": []}]}
    gm_bb = {"slug": SLUG, "style": "teal_dossier", "shots": {"1": [0.0, 10.0], "2": [10.0, 21.0]}, "parts": [{"k": 1, "ids": [1, 2]}]}
    row_bb = {"type": "teal_dossier_footage", "mode": "archive", "year": "1940", "on_cut": True}
    lbb = PA._gapply(plan_bb, gm_bb, {1: [{"id": 2, "template": dict(row_bb)}]}, td_, UT, W40, 20.0)
    s_x, say_x = {"id": 2, "start": 10.0, "kind": "video", "overlays": []}, []
    PA._gfx_row(s_x, {"template": dict(row_bb)}, td_, UT, None, W40, 21.0, say_x.append, never={"teal_dossier_footage"})
    ok((plan_bb["shots"][1].get("template") or {}).get("type") == "teal_dossier_footage" and not any("member's taste" in x for x in lbb)
       and not s_x.get("template") and any("the member's taste" in x for x in say_x),
       f"the graphics merge: an agent's row with the style's base footage template stays under a never-line on it (left off the "
       f"never-set; with it in the set the row would go) ({[x for x in lbb if 'g1' in x][:2]})")
    for p_ in glob.glob(os.path.join(TMP, "taste", "*")):
        os.remove(p_)
finally:
    os.chdir(ROOT)
    shutil.rmtree(TMP, ignore_errors=True)

# a caption is the shot's title card when nothing is found: the renderer cuts at 60 characters, so it must end on a whole word
_c = PG.card_text("An American aircraft carrier sailing around the tip of Africa to reach the Pacific")
ok(len(_c) <= PG.CARD_MAX and _c.endswith("tip") and PG.card_text("USS Missouri in the Miraflores Locks") == "USS Missouri in the Miraflores Locks"
   and PG.card_text("") == "", f"a long must_show is cut to whole words for its title card, no dangling 'of the' ({_c!r}); a short one stays")

# ==== the graphics pass, round 2 (review of 2026-11-01): a shared style's templates the way hf_build calls them, the merge's own
# checks on an agent's numbers / placeholders / timing, the prompt's words = what the merge enforces
import urllib.request as _UR
from studio import styles as S2, user_styles as US2, motion as M2
SIG = S2.get("signal")                         # the shared Signal style (git-ignored, this member's only): its checks run where
UT = set(US2.template_names())                 # it is installed
REAL = os.path.join(ROOT, "projects", "why-the-bismarck-couldn-t-st-46bd")


def ct(tpl, st=None, utpl=None):
    msgs = []
    tp, _ = PG.check_template(json.loads(json.dumps(tpl)), st or SIG, 100.0, lambda k, m: msgs.append(m), None,
                              UT if utpl is None else utpl)
    return tp, msgs


_net = []
_urlopen = _UR.urlopen
_UR.urlopen = lambda *a, **k: _net.append(a) or (_ for _ in ()).throw(OSError("no network in the selftest"))
try:
    if SIG:
        real25 = None
        if os.path.exists(os.path.join(REAL, "plan_parts", "c2.json")):
            real25 = next((s["template"] for s in json.load(open(os.path.join(REAL, "plan_parts", "c2.json"), encoding="utf-8"))["shots"]
                           if (s.get("template") or {}).get("type") == "value_plate" and s["template"].get("value") == 320), None)
        tp, m = ct(real25 or {"type": "value_plate", "value": 320, "sub": "mm armor belt"})
        ok(tp == {"type": "value_plate", "value": "320", "sub": "mm armor belt"} and PG._dry(M2.value_plate, "signal", {
            k: v for k, v in tp.items() if k != "type"}) is None and any("as text" in x for x in m),
           f"Signal value_plate 320 (the planner agents' real c2.json): hf_build raised len(int) - kept as '320', it builds ({tp})")
        tp, m = ct({"type": "compare_panels", "img_a": "media:hood", "label_a": "HMS Hood: 3 / 1418", "img_b": "media:bismarck",
                    "label_b": "Bismarck: ~1 / 20", "second_at": 2.5})
        ok(tp is None and any("media:hood" in x for x in m), "Gemini's real compare_panels 'media:hood' (KeyError in every render) dropped")
        tp, m = ct({"type": "big_count", "value": 140, "label": "TOP SPEED", "suffix": " MPH", "dur": 3.5, "t0": 1})
        ok(tp == {"type": "big_count", "value": 140, "label": "TOP SPEED", "suffix": " MPH"} and any("left out" in x for x in m),
           "a shared template's t0 / dur (hf_build passes them: 'got multiple values') left out, the rest as written")
        for tpl_ in ({"type": "highlight_type", "bg": None, "text": "The slow trawler, *built for the horizon.*"},
                     {"type": "twin_boxes", "bg": None, "left": "30 gal/hr at 12 kn", "right": "8 gal/hr at 8 kn", "second_at": 2},
                     {"type": "big_count", "value": 140, "label": "TOP SPEED", "suffix": " MPH"},
                     {"type": "circle_spec", "specs": [["251m", "Length"], ["50,000", "Tons Displacement"]]},
                     {"type": "route_map", "points": [[1100, 420, "Gotenhafen"], [780, 260, "Denmark Strait"]]},
                     {"type": "source_tag", "channel": "US Navy archive"}):
            tp, m = ct(tpl_)
            ok(tp == tpl_ and not m, f"a working shared template stays exactly as written - an explicit bg: null too, no channel ({tpl_['type']})")
        for tpl_, want, what in (({"type": "flag_badge", "country": "Germany"}, "de", "a name"), ({"type": "flag_badge", "country": "GER"}, "de", "GER"),
                                 ({"type": "flag_badge", "country": "UK"}, "gb", "UK"), ({"type": "flag_badge", "country": "JP"}, "jp", "a code")):
            tp, m = ct(tpl_)
            ok(tp and tp["country"] == want, f"flag_badge country {what} -> the flag service's code {want!r} ({tp})")
        tp, m = ct({"type": "flag_badge", "country": "Prussia"})
        ok(tp is None and any("no country code" in x for x in m) and not _net,
           "flag_badge of no known country dropped (its flag URL was a 404 that failed the render) - offline, nothing downloaded")
        tp, m = ct({"type": "gauge_ring", "value": "1,418", "unit": "men", "label": "aboard Hood", "pct": "100%"})
        ok(tp and tp["value"] == 1418 and tp["pct"] == 100, f"gauge_ring value '1,418' (v:1,418 broke the part's script) -> 1418 ({tp})")
        tp, m = ct({"type": "gauge_ring", "value": "about 1,418", "unit": "men", "label": "aboard", "pct": 100})
        ok(tp is None and any("not a number" in x for x in m), "gauge_ring value that is no number dropped")
        tp, m = ct({"type": "big_count", "value": 16, "suffix": '"', "label": "GUNS"})
        ok(tp and '"' not in tp["suffix"], f"big_count's suffix goes inside the page's script: no \" there ({tp})")
        for pts, what in (([[2295, -37, "Gotenhafen"], [1374, -270, "Denmark Strait"]], "atl() pixels off the frame"),
                          ([[18.5, 54.5]], "lon / lat pairs"), ([], "no points"), ([{"x": 1, "y": 2, "label": "a"}], "dicts")):
            tp, m = ct({"type": "route_map", "points": pts})
            ok(tp is None and any("1920x1080" in x for x in m), f"route_map points must be [x, y, label] inside the frame: {what} dropped")
        for tpl_, k, want in (({"type": "timeline_scrub", "start_year": "1939", "end_year": 1941, "label": "L"}, "start_year", 1939),
                              ({"type": "donut_gauge", "pct": "14%", "label": "x"}, "pct", 14),
                              ({"type": "fact_box", "text": 1418}, "text", "1418")):
            tp, m = ct(tpl_)
            ok(tp and tp[k] == want, f"a shared template that raised a TypeError / ValueError: retried as {want!r} ({tp})")
        for tpl_ in ({"type": "kinetic_tag", "text": "<the ship>"}, {"type": "node_graph", "center": "Bismarck", "nodes": ["a", "b"]},
                     {"type": "step_path", "title": "t", "steps": []}, {"type": "big_count", "value": "2,000+", "label": "MEN"}):
            tp, m = ct(tpl_)
            ok(tp is None and m, f"a shared template that would fail the render is dropped: {tpl_['type']} ({m[-1:]})")

        def fake_member(ctx, t0, dur, text):
            return None
        M2.fake_member_tpl = fake_member
        try:
            tp, m = ct({"type": "fake_member_tpl", "text": "<anything>", "dur": 3, "t0": 1, "extra": 5}, utpl={"fake_member_tpl"})
        finally:
            del M2.fake_member_tpl
        ok(tp == {"type": "fake_member_tpl", "text": "<anything>", "extra": 5},
           f"a member's own template (utpl) as written, only the t0 / dur hf_build passes itself left out ({tp})")
        # the merge re-checks every shot's CURRENT template (Gemini's media:hood was never an agent's row)
        sh = [{"id": 1, "start": 0.0, "kind": "video", "overlays": [], "template": {"type": "compare_panels", "img_a": "media:hood",
                                                                                     "label_a": "a", "img_b": "media:b", "label_b": "b"}},
              {"id": 2, "start": 5.0, "kind": "video", "overlays": [], "template": {"type": "value_plate", "value": 320, "sub": "mm"}},
              {"id": 3, "start": 10.0, "kind": "video", "overlays": [], "template": {"type": "highlight_type", "bg": None, "text": "x"}},
              {"id": 4, "start": 15.0, "kind": "image", "overlays": [], "template": {"type": "item_card", "caption": "Thing"}}]
        gm2 = {"shots": {str(s["id"]): s["start"] for s in sh}, "parts": [{"k": 1, "ids": [1, 2, 3, 4]}]}
        lines = PA._gapply({"shots": sh}, gm2, {1: []}, SIG, UT, [], 20.0)
        ok("template" not in sh[0] and sh[1]["template"]["value"] == "320" and sh[2]["template"] == {"type": "highlight_type", "bg": None, "text": "x"}
           and sh[3]["template"] == {"type": "item_card", "caption": "Thing"}
           and any("shot 1 (current template)" in x and "media:hood" in x for x in lines),
           f"graphics-merge re-checks every shot's current template: media:hood dropped and said, 320 -> '320', the rest untouched ({lines})")
        sh2 = json.loads(json.dumps(sh))
        ok(PA._gapply({"shots": sh2}, gm2, {1: []}, None, UT, [], 20.0) is not None and sh2 == sh,
           "...only with a style (st None: check_template would drop every template)")
        # the style catalog: what each template needs, no "media:<shot id>" sentence for any planner
        cat = PG._style_catalog(SIG)
        row = lambda n: next((x for x in cat.split("\n") if x.startswith(f"- {n}(")), "")
        ok("do not use" in row("compare_panels") and "do not use" in row("node_graph") and "do not use" in row("split_grid")
           and "own clip" in row("vertical_grid") and '"items"' in row("teaser_strip") and "needs the shot's footage" in row("value_plate")
           and "pure graphic" in row("fill_gauge") and "0-1920" in row("route_map") and "ISO" in row("flag_badge"),
           "the catalog says what a template needs: pictures nobody can give = do not use, its own clip, items, footage, pure graphic")
        sb = PA._style_block(SIG, "Bismarck", 1, 3)
        P2 = None
        ok("media:<shot id>" not in sb and "media:" in (SIG.get("planner") or ""), "the graphics prompt's style block: no 'media:<shot id>' sentence")
    else:
        print("(Signal is not installed here: its template checks skipped)")
    # 2026-11-15, 2nd review: a member style's notes lose their "media:<...>" asks (no_media_note) - R1's rule cut whole sentences, so
    # a NICHE MATCH copy of Teal Dossier (the pack's planner text with <id>_ names, a member style) lost 5 of its 13 template lines in
    # the graphics prompt and kept JSON tails ('..],"names":[...'). Now each template line stays, only its "media:<...>" pairs go
    _td = (S2.get("teal_dossier") or {}).get("planner") or ""
    _nm = _td
    for _n in dict.fromkeys(re.findall(r'"type"\s*:\s*"([A-Za-z0-9_]+)"', _td)):    # (app.reaper seed_theme's renaming)
        _nm = re.sub(r'("type"\s*:\s*")' + re.escape(_n) + r'"', r"\g<1>teal_dossier_my_niche_" + _n + '"', _nm)
    _sb = PA._style_block({"id": "teal_dossier_my_niche", "name": "Teal Dossier my niche", "user": True, "plan": {}, "planner": _nm},
                          "Copper", 1, 3)
    _types = lambda t: sorted(re.findall(r'"type"\s*:\s*"([A-Za-z0-9_]+)"', t))
    _cut = [ln.strip()[:60] for ln in _sb.split("\n") if re.match(r"\s*(\.\.(?!\.)|[\]},])", ln)
            or re.search(r"[\[{,]\s*,|,\s*[\]}]", re.sub(r",\s*\.\.\.\s*(?=[\]}])", "", ln))]
    _bad = []
    for _ln in _sb.split("\n"):                        # each template example of this style still reads as JSON
        _depth = _at = 0
        for _i, _ch in enumerate(_ln):
            if _ch == "{":
                _at = _i if not _depth else _at
                _depth += 1
            elif _ch == "}" and _depth:
                _depth -= 1
                _o = _ln[_at:_i + 1]
                if not _depth and '"type":"teal_dossier_my_niche_' in _o:
                    try:
                        json.loads(re.sub(r",\s*\.\.\.\s*(?=[\]}])", "", _o))
                    except ValueError:
                        _bad.append(_o[:60])
    _house = {n for n, _l in PG.house_devices()}       # (2026-11-22: every style's notes end with the house devices - the GTA UI end
    #                                                    screen, the owner's yes - once each)
    ok("media:<" in _nm and len(_types(_nm)) >= 10 and [x for x in _types(_sb) if x not in _house] == _types(_nm)
       and all(_types(_sb).count(x) == 1 for x in _house) and "media:<" not in _sb and not _cut and not _bad,
       f"a NICHE MATCH note with media refs (Teal Dossier's): the graphics prompt keeps every template line, without its \"media:<...>\" "
       f"pairs, no JSON fragment ({len(_types(_sb))} of {len(_types(_nm))}; {_cut[:2]} {_bad[:2]})")
    # an agent row's numbers: a template's shown numbers said in that shot (agent rows only - finish() keeps Gemini's own)
    wds = lambda text: [{"w": w, "s": round(10 + i * 0.4, 2), "e": round(10.35 + i * 0.4, 2)} for i, w in enumerate(text.split())]
    W2 = wds("Over two thousand men were aboard. The belt was three hundred and twenty millimeters thick, it cost $7.2 million "
             "and weighed forty-five thousand tons.")
    nv = S2.get("navalpower")
    shot = lambda: {"id": 9, "start": 10.0, "kind": "video", "overlays": []}
    def row_t(tpl, st=None, words=None):
        s, say = shot(), []
        c = PA._gfx_row(s, {"template": tpl}, st or nv, UT, None, W2 if words is None else words, 60.0, say.append)
        return s.get("template"), c, say
    for tpl_, keep, what in (({"type": "ft_bignum", "value": 2200, "text": "MEN ABOARD"}, False, "2200 over 'two thousand'"),
                             ({"type": "ft_bignum", "value": 2000, "text": "MEN ABOARD"}, True, "2000 over 'two thousand'"),
                             ({"type": "ft_bignum", "value": "320", "text": "MM"}, True, "'320' spelled out"),
                             ({"type": "ft_bignum", "value": 7200000, "text": "DOLLARS"}, True, "7200000 over '$7.2 million'"),
                             ({"type": "ft_bignum", "value": 45, "suffix": "K", "text": "TONS"}, True, "45 + suffix K over 'forty-five thousand'"),
                             ({"type": "ft_bignum", "value": 45, "text": "TONS"}, False, "45 without a K over 'forty-five thousand'"),
                             ({"type": "ft_bignum", "value": 9999, "text": "X"}, False, "9999 never said")):
        tp, c, say = row_t(tpl_)
        ok((tp is not None) == keep and (keep or (c[2] == 1 and any("not said in that shot" in x for x in say))),
           f"an agent's template number must be said in its shot: {what} -> {'kept' if keep else 'dropped'} ({say[-1:]})")
    if SIG:
        guns, spring = wds("Eight guns, in four turrets. Hood had just paid for that."), wds("go back to the spring of nineteen forty-one.")
        for tpl_, keep, w_ in (({"type": "donut_gauge", "pct": 100, "label": "8 Main Guns in 4 Turrets"}, False, guns),
                               ({"type": "timeline_scrub", "start_year": 1939, "end_year": 1941, "label": "x"}, True, spring),
                               ({"type": "timeline_scrub", "start_year": 1939, "end_year": 1945, "label": "x"}, False, spring),
                               ({"type": "timeline_scrub", "start_year": 1941, "end_year": 1941, "label": "x"}, True, spring),
                               ({"type": "value_plate", "value": "$7.2M", "sub": "DOLLARS"}, True, W2),
                               ({"type": "circle_spec", "specs": [["320mm", "Belt"], ["2,000", "Men"]]}, True, W2),
                               ({"type": "circle_spec", "specs": [["320mm", "Belt"], ["12.5 in", "Armor"]]}, False, W2)):
            tp, c, say = row_t(tpl_, SIG, w_)
            ok((tp is not None) == keep, f"Signal {json.dumps(tpl_)[:70]}: {'kept' if keep else 'dropped'} ({say[-1:]})")
    fin_t = [{"start": 0.0, "kind": "video", "queries": ["a"], "overlays": [], "template": {"type": "ft_bignum", "value": 9999, "text": "X"}}]
    # (finish() itself keeps Gemini's template numbers: the check is the agents' only - see unsaid_numbers)
    ok(PG.unsaid_numbers({"type": "x", "value": 9999}, lambda: {1}) == ["value 9999 not said in that shot"]
       and PG.unsaid_numbers({"x": 5, "seed": 7, "start_year": 1900}, lambda: set()) == [],
       "unsaid_numbers reads only the shown numbers (value / pct / end_year / specs), never x / y / seed / start_year")
    # an agent's overlays: placeholders out, "at" inside the shot, the later of two overlapping ones out
    s, say = shot(), []
    c = PA._gfx_row(s, {"overlays": [{"type": "lower_third", "at": 0.5, "kicker": "<2-3 words>", "text": "<6 words or fewer>"},
                                     {"type": "lower_third", "at": 1.0, "text": "Two thousand men", "dur": 2.0},
                                     {"type": "tag", "at": 1.5, "text": "OVERLAPS"},
                                     {"type": "tag", "at": 3.0, "text": "AFTER IT", "at_word": "<the word that moment starts on>"},
                                     {"type": "tag", "at": 4.3, "text": "TOO LATE"}]}, nv, UT, None, W2, 15.0, say.append)
    ok([o["text"] for o in s["overlays"]] == ["Two thousand men", "AFTER IT"] and c[3] == 3 and "at_word" not in s["overlays"][1]
       and s["overlays"][0]["dur"] == 1.8 and any("placeholder" in x for x in say) and any("overlaps" in x for x in say)
       and any("less than 0.8 s left" in x for x in say) and any("shortened to 1.8 s" in x for x in say),
       f"an agent's overlays the way hf_build places them: a placeholder text, one starting with < 0.8 s of the shot left and the "
       f"later of two on screen together dropped; the earlier one shortened when 0.8 s of it stay ({say})")
    # round 3 (#18): placed on their at_word like hf_build - never the agent's guessed `at`
    s, say = {"id": 9, "start": 10.0, "kind": "video", "overlays": []}, []
    PA._gfx_row(s, {"overlays": [{"type": "tag", "at": 0.5, "at_word": "Over", "text": "MEN", "dur": 2.8},
                                 {"type": "stat", "at": 1.0, "at_word": "forty-five", "value": 45000, "label": "tons"}]},
                nv, UT, None, W2, 20.0, say.append)
    ok([o["type"] for o in s["overlays"]] == ["tag", "stat"] and not say,
       f"a stat whose word comes late is no overlap of an early tag (by its guessed at 1.0 it was dropped) ({say})")
    s, say = {"id": 9, "start": 10.0, "kind": "video", "overlays": []}, []
    PA._gfx_row(s, {"overlays": [{"type": "tag", "at": 0.75, "at_word": "were", "text": "A", "dur": 1.6},
                                 {"type": "tag", "at": 2.7, "at_word": "aboard", "text": "B", "dur": 1.6}]},
                nv, UT, None, W2, 20.0, say.append)
    ok([o["text"] for o in s["overlays"]] == ["A"] and any("overlaps the tag at 0.75 s on screen" in x for x in say),
       f"two tags whose words are 0.4 s apart overlap on screen although their at values do not: the later one goes ({say})")
    s, say = {"id": 9, "start": 10.0, "kind": "video", "overlays": []}, []
    PA._gfx_row(s, {"overlays": [{"type": "tag", "at": 3.6, "at_word": "zzz", "text": "LATE", "dur": 2.0}]}, nv, UT, None, W2, 14.22,
                say.append)
    ok(s["overlays"] == [] and any("less than 0.8 s left" in x for x in say),
       f"a 4.22 s shot: a tag at 3.6 whose word is not in it (hf_build: 0.57 s - never drawn) is dropped, not kept and counted ({say})")
    s, say = {"id": 9, "start": 10.0, "kind": "video", "overlays": []}, []
    PA._gfx_row(s, {"overlays": [{"type": "tag", "at": 1.0, "at_word": "aboard", "text": "LAST SHOT", "dur": 2.0}]}, nv, UT, None, W2,
                13.0, say.append, stop=12.4)
    ok(s["overlays"] == [] and any("less than 0.8 s left" in x for x in say),
       "the video's last shot: placed against where it ends on screen (stop), not the numbers' window")
    # the prompt: example ids that change nothing, the script's spelling, the style's own overlays, no "(0.5-6)"
    rows_ = [{"id": 7, "t0": 0.0, "t1": 5.0, "said": "Hall, an older Farragot class destroyer", "shot": {"kind": "video"}},
             {"id": 8, "t0": 5.0, "t1": 9.0, "said": "the Battle of the Commandoorski Islands", "shot": {"kind": "video", "template": {"type": "x"}}}]
    part_ = {"k": 1, "t0": 0.0, "t1": 9.0}
    gp_ = PA._gprompt("x", part_, 2, rows_, nv, "Halsey", "", [], [], [], ["Hull, an older Farragut-class destroyer.",
                                                                          "the Battle of the Komandorski Islands"], False)
    ex_ = json.loads(gp_.split("\n")[6])
    ok(all(not isinstance(r["id"], int) for r in ex_["shots"]) and "## THE SCRIPT" in gp_ and "Komandorski" in gp_
       and "names spelled as THE SCRIPT" in gp_ and "at_word\" is still copied from the shot's words" in gp_ and "(0.5-6)" not in gp_
       and "the later one is dropped" in gp_ and "## Your job (the merge cannot check it)" in gp_,
       "graphics prompt: example ids no shot has, THE SCRIPT for names when the words mishear them, the merge's real rules")
    ok((ex_["shots"][0].get("template") or {}).get("at_word") and 'Every template has "at_word"' in gp_ and '"on_cut": true' in gp_,
       f"the graphics prompt asks for a template's at_word too: its example template has one, and the rule says every template has "
       f"one (2026-11-15, bug mwdmfoyt) ({ex_['shots'][0].get('template')})")
    nw_ = next((x for x in gp_.split("\n") if 'no "at_word" yet' in x), "")
    ok("8" in nw_ and "7" not in nw_.split(":")[-1] and "again" in nw_,
       f"  the current templates with no at_word (Gemini's plan) are named, to be written again with their word - \"the current "
       f"graphics stay\" kept them without one (2026-11-15 review) ({nw_ or '(no line)'})")
    gp_own = PA._gprompt("x", part_, 2, rows_, nv, "Halsey", "", [], [], [], ["Hall, an older Farragot class destroyer"], True)
    ok("## THE SCRIPT" not in gp_own and "they are the script's own words" in gp_own, "...no second copy when the words ARE the script")
    for sid_ in ("consumer", "discovery"):
        gpc = PA._gprompt("x", part_, 2, rows_, S2.get(sid_), "x", "", [], [], [])
        tail = gpc[gpc.index("OVERLAY RULES"):]
        ok("the style's OVERLAYS in the STYLE block" in gpc and '{"type":"lower_third"' not in tail and '{"type":"stat"' not in tail,
           f"{sid_}: the style's own overlays are the types, the appended rules only the timing")
    if os.path.exists(os.path.join(ROOT, "projects", "why-halsey-s-battleships-sur-7876", "script.md")):
        H = tempfile.mkdtemp(prefix="pa_selftest_hal_")   # the real Halsey video, on a copy: its transcript mishears USS Hull
        try:
            os.makedirs(os.path.join(H, "projects", "hal"))
            for f in ("words.json", "job.json", "script.md", "plan.json"):
                shutil.copy(os.path.join(ROOT, "projects", "why-halsey-s-battleships-sur-7876", f), os.path.join(H, "projects", "hal"))
            os.chdir(H)
            quiet(PA.graphics, "hal")
            gh = [open(os.path.join("projects", "hal", "plan_parts", f), encoding="utf-8").read()
                  for f in sorted(os.listdir(os.path.join("projects", "hal", "plan_parts"))) if f.endswith(".prompt.md")]
            ok(any("## THE SCRIPT" in g and "Hull" in g.split("## THE SCRIPT")[1] for g in gh) and all("names spelled as THE SCRIPT" in g for g in gh if "## THE SCRIPT" in g),
               "the real Halsey video (transcript 'Hall' / 'Farragot'): its graphics prompts carry THE SCRIPT ('Hull') for the names")
        finally:
            os.chdir(ROOT)
            shutil.rmtree(H, ignore_errors=True)
    # ---- a built-in template's picture keys: a placeholder / "media:<id>" / a missing file left out (the shot's own footage fills it)
    ins2 = S2.get("insolite")
    for tpl_, want in (({"type": "item_card", "caption": "Thing", "img": "<photo of the ship>"}, {"type": "item_card", "caption": "Thing"}),
                       ({"type": "item_card", "caption": "Thing", "img": "media:5"}, {"type": "item_card", "caption": "Thing"}),
                       ({"type": "teaser_strip", "imgs": ["media:7", "media:8"]}, {"type": "teaser_strip", "imgs": "items"}),
                       ({"type": "teaser_strip", "imgs": "items"}, {"type": "teaser_strip", "imgs": "items"})):
        tp, m = ct(tpl_, ins2, set())
        ok(tp == want, f"built-in {tpl_['type']} {json.dumps(tpl_)[40:90]}: its picture from the shot itself ({tp}, {m})")
    # ---- the numbers: never cut down, the count as written, K / M / B, text-like keys as text, spelled-out readings
    def chk(text, ovs):
        w = wds(text); msgs = []
        got = PG.check_overlays(json.loads(json.dumps(ovs)), 10.0, lambda: PG.spoken_numbers(w, 10.0, 99.0, spelled=True),
                                lambda k, m: msgs.append(m), msgs.append, strict=True)
        return got, msgs
    real28 = "...three hundred and twenty millimeters thick, about twelve and a half inches. Every"   # Bismarck shot 28's words
    g, m = chk(real28, [{"type": "stat", "at": 1, "value": 12.5, "unit": "in", "label": "belt armour"},
                        {"type": "stat", "at": 5, "value": 12, "unit": "in", "label": "belt armour"}])
    ok([o["value"] for o in g] == [12.5] and any("dropped stat 12 (the narrator says 12.5" in x for x in m),
       f"a decimal stat said exactly stays the decimal (12.5 - never cut to 12); a 12 there only cuts it down: dropped ({m})")
    g, m = chk("for seven point two million dollars", [{"type": "stat", "at": 1, "value": 7.2, "unit": "M", "label": "dollars"},
                                                       {"type": "count", "at": 4, "value": 2.5, "unit": "M"},
                                                       {"type": "stat", "at": 8, "value": 7, "unit": "M", "label": "dollars"}])
    ok([o["value"] for o in g] == [7.2] and any("dropped count 2.5 (not spoken" in x for x in m)
       and any("dropped stat 7 (the narrator says 7.2" in x for x in m),
       f"...a K / M unit too: 7.2 'M' over 'seven point two million' kept as 7.2, a 7 'M' there dropped (7.2 M was shown as 7M) ({m})")
    g, m = chk("The plant ships 45,000 barrels a day. Fourteen hundred and eighteen men. 92% of them.",
               [{"type": "count", "at": 1, "value": "45,000", "unit": "BARRELS"}, {"type": "count", "at": 4, "value": "1,418", "unit": "MEN"},
                {"type": "count", "at": 7, "value": "92%"}])
    ok([o["value"] for o in g] == ["45,000", "1,418", "92%"], f"a count keeps Discovery's own format as written (count_roll draws it) ({g}, {m})")
    g, m = chk("The ship weighed 45,000 tons. It was two hundred and fifty-one meters long.",
               [{"type": "stat", "at": 1, "value": 45, "unit": "K", "label": "tons"}, {"type": "stat", "at": 5, "value": 251, "unit": "M", "label": "long"},
                {"type": "stat", "at": 9, "value": "45,000", "label": "tons"}])
    ok([o["value"] for o in g] == [45, 251, 45000], f"a K / M / B unit read as thousands / millions too (as an extra match); '45,000' read ({m})")
    g, m = chk("Eight guns.", [{"type": "stat", "at": 1, "value": 8, "unit": None, "label": "guns"}, {"type": "stat", "at": 2, "value": 8},
                               {"type": "fact", "at": 3, "text": 1418}, {"type": "lower_third", "at": 4, "kicker": None, "text": "Eight guns"},
                               {"type": "count", "at": 5, "value": 8, "unit": 5}, {"type": "say", "at": 6, "text": None}])
    ok([(o.get("unit"), o.get("label"), o.get("text"), o.get("kicker")) for o in g]
       == [("", "guns", None, None), (None, "", None, None), (None, None, "1418", None), (None, None, "Eight guns", ""), ("5", None, None, None)],
       f"unit / label / text / kicker as text where hf_build reads them ('$' in None failed the render); a None text = empty, dropped ({g})")
    for text, want, what in (("ten sixteen-inch guns", {10, 16}, "a calibre stays itself (was 1016)"),
                             ("Twelve sixteen-inch guns instead of nine", {9, 12, 16}, "12 + 16-inch"), ("twenty five-inch guns", {5, 20}, "20 + 5-inch"),
                             ("a hundred and twenty-foot wave", {120}, "a scale's continuation still joins"),
                             ("three hundred and twenty-millimeter belt", {320}, "320-millimeter"), ("nineteen forty-one", {1941}, "a year"),
                             ("Fourteen hundred and eighteen men", {1418}, "1418")):
        got_ = PG._spelled(text.split())
        ok(got_ == want, f"_spelled {text!r} -> {sorted(got_)} ({what})")
    for text, want in (("for seven point two million dollars,", 7200000), ("eighteen point one inches", 18.1), ("half a million men", 500000),
                       ("two and a half million", 2500000), ("a million and a half", 1500000), ("On May twenty-fourth, Hood sank.", 24),
                       ("a dozen destroyers", 12), ("three and a half knots", 3.5)):
        got_ = PG._spelled(text.split())
        ok(want in got_, f"_spelled reads {text!r} as {want} too (an added reading: {sorted(got_)})")
    sp72 = PG._spelled("seven point two million".split())
    ok({7, 7.2, 7200000} <= sp72 and 2000000 not in sp72 and 2 not in sp72,
       f"...its whole part stays (the price check matches it), but the digits after 'point' are no run of their own: never 2 / "
       f"2000000 (round 3 verify: 7 'B' over 'one point seven billion' passed) {sorted(sp72, key=str)}")
    ok(12.5 in PG.spoken_numbers(wds("It was 12.5 inches"), 10, 99) and 12 in PG.spoken_numbers(wds("It was 12.5 inches"), 10, 99),
       "a decimal written in digits is also read exactly (12.5 as well as 12)")
    # ---- the merge on a small video of its own: one backup per split, a shot a review fill split keeps its graphics
    G = tempfile.mkdtemp(prefix="pa_selftest_gfx5_")
    try:
        os.makedirs(os.path.join(G, "projects", "gfx5"))
        os.chdir(G)
        wd5 = {"duration": 40.0, "words": [{"w": f"Word{i}." if i % 5 == 4 else f"word{i}", "s": round(i * 0.5, 2), "e": round(i * 0.5 + 0.4, 2)}
                                           for i in range(80)]}
        json.dump(wd5, open(os.path.join("projects", "gfx5", "words.json"), "w"))
        json.dump({"options": {"style": "navalpower"}}, open(os.path.join("projects", "gfx5", "job.json"), "w"))
        p5 = {"style": "navalpower", "shots": [{"id": i + 1, "start": float(i * 4), "kind": "video", "queries": ["q"], "must_show": "m",
                                                "overlays": []} for i in range(10)]}
        json.dump(p5, open(os.path.join("projects", "gfx5", "plan.json"), "w"))
        orig = open(os.path.join("projects", "gfx5", "plan.json"), "rb").read()
        quiet(PA.graphics, "gfx5", 2)
        gm5 = json.load(open(os.path.join("projects", "gfx5", "plan_parts", "gmeta.json"), encoding="utf-8"))
        ok(gm5["shots"]["1"] == [0.0, 4.0] and gm5["shots"]["10"] == [36.0, 41.0], f"gmeta keeps each shot's window, start and end ({gm5['shots']['10']})")
        pp5 = lambda f: os.path.join("projects", "gfx5", "plan_parts", f)
        a1, a2 = gm5["parts"][0]["ids"], gm5["parts"][1]["ids"]
        json.dump({"shots": [{"id": a1[0], "overlays": [{"type": "tag", "at": 1, "text": "ONE"}]},
                             {"id": a1[1], "overlays": [{"type": "tag", "at": 1, "text": "TWO"}]}]}, open(pp5("g1.json"), "w"))
        quiet(PA.graphics_merge, "gfx5", True)
        __import__("time").sleep(0.05)
        json.dump({"shots": [{"id": a2[0], "overlays": [{"type": "tag", "at": 1, "text": "THREE"}]}]}, open(pp5("g2.json"), "w"))
        quiet(PA.graphics_merge, "gfx5")
        p5m = json.load(open(os.path.join("projects", "gfx5", "plan.json"), encoding="utf-8"))
        ok(open(pp5("plan.before_graphics.json"), "rb").read() == orig and sum(len(s["overlays"]) for s in p5m["shots"]) == 3,
           "--partial, then the full merge: plan.before_graphics.json is still the plan before the split's FIRST merge")
        p5f = json.loads(json.dumps(p5m))              # a review fill splits shot a1[0] (0-4 s): same id and start, a new id at 2 s
        p5f["shots"][0]["overlays"] = []
        p5f["shots"].insert(1, {"id": 11, "start": 2.0, "kind": "video", "queries": ["q"], "must_show": "m", "overlays": []})
        json.dump(p5f, open(os.path.join("projects", "gfx5", "plan.json"), "w"))
        lg5 = []
        PA.graphics_merge("gfx5", log=lg5.append)
        p5r = json.load(open(os.path.join("projects", "gfx5", "plan.json"), encoding="utf-8"))
        ok(p5r["shots"][0]["overlays"] == [] and any(f"shot {a1[0]}: its row left out" in x and "ends at 2.0 s now" in x for x in lg5)
           and [o["text"] for o in p5r["shots"][2]["overlays"]] == ["TWO"],
           f"a shot a review fill split (same id and start, a shorter window): its row is left out and said, the others applied ({lg5[:2]})")
        # round 3 (#20): another step's write while the merge renames - compared again right before every rename, never undone
        pj5, bk5 = os.path.abspath(os.path.join("projects", "gfx5", "plan.json")), os.path.abspath(pp5("plan.before_graphics.json"))
        by5 = lambda pl, i: next(s for s in pl["shots"] if s["id"] == i)
        def race(case):
            pl = json.load(open(pj5, encoding="utf-8"))
            by5(pl, a2[0])["overlays"] = []           # something for the merge to write again ("THREE")
            json.dump(pl, open(pj5, "w"), indent=1)
            other = json.loads(json.dumps(pl)); by5(other, a2[1])["queries"] = ["REDO new query"]   # a review redo's edit
            real, hit = os.replace, []
            def put():
                with open(pj5, "w", encoding="utf-8") as fh:
                    json.dump(other, fh, indent=1)
            def rep(src, dst):
                if case == "B" and os.path.abspath(dst) == pj5 and not hit:   # its open handle refuses the merge's rename; it
                    hit.append(1); put()                                       # finishes its write meanwhile
                    raise PermissionError("plan.json is open in another process")
                r = real(src, dst)
                if case == "A" and os.path.abspath(dst) == bk5 and not hit:   # it writes right after the merge's backup
                    hit.append(1); put()
                return r
            os.replace = rep
            try:
                lgr = []
                res = PA.graphics_merge("gfx5", log=lgr.append)
            finally:
                os.replace = real
            fin_ = json.load(open(pj5, encoding="utf-8"))
            return res, fin_, lgr, hit
        res, fin_, lgr, hit = race("B")
        ok(res is not None and hit and by5(fin_, a2[1])["queries"] == ["REDO new query"]
           and [o["text"] for o in by5(fin_, a2[0])["overlays"]] == ["THREE"] and any("changed just now" in x for x in lgr),
           f"#20 (B): another step wrote plan.json while the merge's rename was refused: its edit stays, the merge is redone on it ({lgr[-2:]})")
        os.remove(bk5)                                 # (a backup this split has not made yet: the merge writes it)
        res, fin_, lgr, hit = race("A")
        bkp = json.load(open(bk5, encoding="utf-8"))
        ok(res is not None and hit and by5(fin_, a2[1])["queries"] == ["REDO new query"]
           and [o["text"] for o in by5(fin_, a2[0])["overlays"]] == ["THREE"]
           and by5(bkp, a2[1])["queries"] == ["REDO new query"] and by5(bkp, a2[0])["overlays"] == [],
           "#20 (A): a write right after the backup: compared again, merged onto it, and the backup is the plan this write replaced")
        open(os.path.join("projects", "gfx5", "plan.json"), "w").write('{"shots": [')   # another step caught mid-write
        lg5 = []
        ok(PA.graphics_merge("gfx5", log=lg5.append) is None and any("being written by another step" in x for x in lg5)
           and any("NOT DONE" in x for x in lg5), "a half-written plan.json is read again (no traceback), then NOT DONE")
    finally:
        os.chdir(ROOT)
        shutil.rmtree(G, ignore_errors=True)
    # ---- progress.note: never puts back an older footage % another process wrote meanwhile
    from studio import progress as PR2
    pj = os.path.join(tempfile.mkdtemp(prefix="pa_selftest_prog2_"), "progress.json")
    json.dump({"steps": {"footage": {"pct": 40}}}, open(pj, "w"))
    calls = []
    def edit(d):
        calls.append(1)
        if len(calls) == 1:                            # the fetch writes its 100 % right after note() read the file
            json.dump({"steps": {"footage": {"pct": 100}}, "current": "footage"}, open(pj, "w"))
        d.setdefault("steps", {}).setdefault("plan", {"pct": 0})["detail"] = "graphics: 40 devices"
        return True
    PR2._swap(pj, edit, {"steps": {}})
    dd = json.load(open(pj, encoding="utf-8"))
    ok(dd["steps"]["footage"]["pct"] == 100 and dd["steps"]["plan"]["detail"] == "graphics: 40 devices" and len(calls) == 2,
       f"progress.note's write: another process wrote meanwhile - read again, its 100 % stays, the note added ({dd})")
    # round 3 (#19): the rename refused (the fetch's own load() holds the file) and the fetch writes its 100 % meanwhile: the
    # retry compares again - never the older copy put back; still blocked after every try: the note is dropped, nothing raised
    json.dump({"steps": {"footage": {"pct": 45}}}, open(pj, "w"))
    real_rep, hit = os.replace, []
    def rep(src, dst):
        if os.path.abspath(dst) == os.path.abspath(pj) and not hit:
            hit.append(1)
            with open(pj, "w") as fh:
                json.dump({"steps": {"footage": {"pct": 100}}, "current": "footage"}, fh)
            raise PermissionError("progress.json is open in the fetch")
        return real_rep(src, dst)
    note_ = lambda d: d.setdefault("steps", {}).setdefault("plan", {"pct": 0}).update(detail="graphics: 9 devices") or True
    os.replace = rep
    try:
        PR2._swap(pj, note_, {"steps": {}})
    finally:
        os.replace = real_rep
    dd = json.load(open(pj, encoding="utf-8"))
    ok(hit and dd["steps"]["footage"]["pct"] == 100 and dd["steps"]["plan"]["detail"] == "graphics: 9 devices",
       f"#19 progress.note: a refused rename is retried only after a new compare - the fetch's 100 % written meanwhile stays ({dd})")
    before_ = open(pj, "rb").read()
    os.replace = lambda src, dst: (_ for _ in ()).throw(PermissionError("held")) if os.path.abspath(dst) == os.path.abspath(pj) else real_rep(src, dst)
    try:
        PR2._swap(pj, lambda d: d.update(x=1) or True, {"steps": {}}); raised = False
    except Exception:
        raised = True
    finally:
        os.replace = real_rep
    ok(not raised and open(pj, "rb").read() == before_ and not [f for f in os.listdir(os.path.dirname(pj)) if f.endswith(".tmp")],
       "#19 ...a file that stays blocked: that one note is dropped (nothing raised, no tmp file left, the file as it was)")
    shutil.rmtree(os.path.dirname(pj), ignore_errors=True)

    # ==== round 3 (review of 2026-11-01, 22 findings): numbers exactly as said, templates the way the renderer draws them
    t103 = "it would cost at least eight point eight million dollars."   # the live navy video's shot 103 (546.6 s)
    for o_, keep in (({"type": "stat", "at": 1, "value": 8, "unit": "M", "label": "cost for 11 rounds ($8.8M)"}, False),
                     ({"type": "stat", "at": 1, "value": 8000000, "label": "cost"}, False),
                     ({"type": "count", "at": 1, "value": "8", "unit": "MILLION $"}, False),
                     ({"type": "price", "at": 1, "text": "$8M"}, False),
                     ({"type": "stat", "at": 1, "value": 8.8, "unit": "M", "label": "cost"}, True),
                     ({"type": "stat", "at": 1, "value": 8800000, "label": "cost"}, True),
                     ({"type": "stat", "at": 1, "value": 8800, "unit": "K", "label": "cost"}, True),
                     ({"type": "price", "at": 1, "text": "$8.8M"}, True)):
        g, m = chk(t103, [o_])
        ok(bool(g) == keep and (keep or any("the narrator says 8.8 there" in x for x in m)),
           f"#8 'eight point eight million': {json.dumps(o_)[:70]} -> {'kept' if keep else 'dropped (its whole part only)'} ({m})")
    g, m = chk(t103, [{"type": "stat", "at": 1, "value": 8.8, "unit": "M", "label": "cost"}])
    ok(g and g[0]["value"] == 8.8, f"#8 ...a decimal said exactly stays that decimal on screen (price_plate draws 8.8M) ({g})")
    LIVE = os.path.join(ROOT, "projects", "why-the-us-navy-couldn-t-kee-c8e2")   # (read only: the video in production)
    if os.path.exists(os.path.join(LIVE, "plan_parts", "plan.before_graphics.json")) and os.path.exists(os.path.join(LIVE, "words.json")):
        sl = sorted(json.load(open(os.path.join(LIVE, "plan_parts", "plan.before_graphics.json"), encoding="utf-8"))["shots"],
                    key=lambda s: float(s["start"]))
        wl = json.load(open(os.path.join(LIVE, "words.json"), encoding="utf-8"))["words"]
        i8 = next((i for i, s in enumerate(sl) if any(isinstance(o, dict) and o.get("type") == "stat" and o.get("value") == 8
                                                      and o.get("unit") == "M" for o in s.get("overlays") or [])), None)
        if i8 is not None:
            s8, e8, m8 = sl[i8], (float(sl[i8 + 1]["start"]) if i8 + 1 < len(sl) else 1e9), []
            g8 = PG.check_overlays(json.loads(json.dumps(s8["overlays"])), float(s8["start"]),
                                   lambda: PG.spoken_numbers(wl, float(s8["start"]), e8, spelled=True), lambda k, x: m8.append(x),
                                   m8.append, strict=True)
            ok(not any(o.get("type") == "stat" and o.get("value") == 8 for o in g8) and any("8.8" in x for x in m8),
               f"#8 the live plan's own stat 8 'M' (Gemini, shot at {float(s8['start']):.1f} s) over 'eight point eight million' is "
               f"dropped now - finish() kept it, 8M was drawn ({m8})")
    for text, o_, keep in (("The refit cost half a million dollars.", {"type": "stat", "at": 1, "value": 1, "unit": "M", "label": "x"}, False),
                           ("The refit cost half a million dollars.", {"type": "stat", "at": 1, "value": 500000, "label": "x"}, True),
                           ("It cost a million and a half dollars.", {"type": "stat", "at": 1, "value": 1, "unit": "M", "label": "x"}, False),
                           ("It cost one million and a half dollars.", {"type": "stat", "at": 1, "value": 1, "unit": "M", "label": "x"}, False),
                           ("It cost a million and a half dollars.", {"type": "stat", "at": 1, "value": 1.5, "unit": "M", "label": "x"}, True),
                           ("about one and a half million barrels a day.", {"type": "stat", "at": 1, "value": 1, "unit": "M", "label": "x"}, False),
                           ("well over four and a half thousand.", {"type": "stat", "at": 1, "value": 4, "unit": "K", "label": "x"}, False),
                           ("It cost a million dollars.", {"type": "stat", "at": 1, "value": 1, "unit": "M", "label": "x"}, True),
                           ("A coffee there costs $1.50 now.", {"type": "price", "at": 1, "text": "$1.50"}, True)):
        g, m = chk(text, [o_])
        ok(bool(g) == keep, f"#8 {text!r}: {json.dumps(o_)[:60]} -> {'kept' if keep else 'dropped'} ({m})")
    ok(PG._spelled("half a million".split()) == {500000} and PG._spelled("a million and a half".split()) == {1500000, 1.5}
       and PG._spelled("a quarter of a million".split()) == {250000},
       "#8 'half a million' / 'a quarter of a million' / 'a million and a half' are no 1000000 run any more")
    sp8 = PG.spoken_numbers(wds(t103), 10.0, 99.0, spelled=True)
    ok(PG.unsaid_numbers({"type": "value_plate", "value": "$8M"}, lambda: sp8)
       and PG.unsaid_numbers({"type": "big_count", "value": 8, "prefix": "$", "suffix": "M"}, lambda: sp8)
       and PG.unsaid_numbers({"type": "value_plate", "value": "$8.8M"}, lambda: sp8) == [],
       "#8 a template's '$8M' / big_count 8 + 'M' over 'eight point eight million' only cut it down: dropped ('$8.8M' passes)")
    # round 3 VERIFY (2026-11-01, admin PC): the digits after "point" and each word of a compound number are no number of their own;
    # a price shows only numbers said; "9x18" is two numbers; a built-in gauge_share is a share of 0-100
    for text, o_, keep in (("It cost one point seven billion dollars.", {"type": "stat", "at": 1, "value": 7, "unit": "B", "label": "x"}, False),
                           ("It cost one point seven billion dollars.", {"type": "stat", "at": 1, "value": 1.7, "unit": "B", "label": "x"}, True),
                           ("about two point five million people", {"type": "stat", "at": 1, "value": 5, "unit": "M", "label": "x"}, False),
                           ("about two point five million people", {"type": "stat", "at": 1, "value": 2500000, "label": "x"}, True),
                           ("a hundred and twelve shells", {"type": "stat", "at": 1, "value": 12, "label": "x"}, False),
                           ("a hundred and twelve shells", {"type": "stat", "at": 1, "value": 112, "label": "x"}, True),
                           ("twenty five percent of the crew", {"type": "stat", "at": 1, "value": 20, "unit": "%", "label": "x"}, False),
                           ("twenty five percent of the crew", {"type": "stat", "at": 1, "value": 25, "unit": "%", "label": "x"}, True),
                           ("ten sixteen-inch guns", {"type": "stat", "at": 1, "value": 10, "label": "guns"}, True),
                           ("at one point two ships collided", {"type": "stat", "at": 1, "value": 2, "label": "ships"}, True),
                           ("It used to cost four ninety-nine.", {"type": "price", "at": 1, "text": "$4.99 -> $7.99"}, False),
                           ("It used to cost four ninety-nine.", {"type": "price", "at": 1, "text": "$4.99"}, True),
                           ("That's four hundred twenty-five million dollars.", {"type": "price", "at": 1, "text": "$425M-$900M"}, False)):
        g, m = chk(text, [o_])
        ok(bool(g) == keep, f"r3 verify {text!r}: {json.dumps(o_)[:60]} -> {'kept' if keep else 'dropped'} ({m})")
    sp9 = PG.spoken_numbers(wds("Nine guns, each sixteen inches across"), 10.0, 99.0, spelled=True)
    ok(PG.unsaid_numbers({"type": "value_plate", "value": "9x18-INCH GUNS"}, lambda: sp9)
       and not PG.unsaid_numbers({"type": "value_plate", "value": "9x16-INCH GUNS"}, lambda: sp9)
       and not PG.unsaid_numbers({"type": "value_plate", "value": "LiFePO4"}, lambda: sp9),
       "r3 verify: '9x18-INCH GUNS' (no spaces) reads 9 and 18 - flagged over 'nine guns, each sixteen inches'; LiFePO4 still no number")
    gs = [(PG.check_template({"type": "gauge_share", "title": "x", "value": v}, {"plan": {}}, 1.0, lambda k, x: None)[0] or {}).get("value")
          for v in (112, 45, "45%", " 100 % ", 0, "0%", -5, "lots")]
    ok(gs == [None, 45, 45, 100, 0, 0, None, None],
       f"r3 verify: Car Investigation's gauge_share at 112 % is dropped (it drew past its top); 0-100 kept as a number ('45%' -> 45: "
       f"its float(value) raised on the text), a real 0 % too {gs}")
    spu = PG.spoken_numbers(wds("It cost two hundred million dollars, number one in the fleet."), 10.0, 99.0, spelled=True)
    ok(all(PG.unsaid_numbers({"type": "value_plate", "value": v}, lambda: spu) for v in ("USD300M", "No.3", "Top10"))
       and not PG.unsaid_numbers({"type": "value_plate", "value": "USD200M"}, lambda: spu)
       and not PG.unsaid_numbers({"type": "value_plate", "value": "No.1"}, lambda: spu),
       "r3 verify: a number glued to a prefix (USD300M, No.3, Top10) is read and checked - it passed unchecked; USD200M / No.1 pass")
    ok(PA._LEAD.get("subject") == 0.25 and PA._LEAD.get("say") == 0.3 and PA._LEAD.get("stat") == 0.6,
       "r3 verify: the merge's overlay leads are hf_build's (Discovery's subject 0.25 s, say 0.3 s)")
    bkd = tempfile.mkdtemp(prefix="pa_selftest_bk_")
    try:
        bkf = os.path.join(bkd, "plan.before_graphics.json"); open(bkf, "w").write("{}")
        mk = [True]; PA._drop_bk(bkf, mk)
        ok(not os.path.exists(bkf) and mk == [False], "r3 verify #20: a backup this run wrote but no plan followed is removed (it went stale)")
        open(bkf, "w").write("{}"); PA._drop_bk(bkf, [False])
        ok(os.path.exists(bkf), "...a backup an earlier merge wrote is kept")
    finally:
        shutil.rmtree(bkd, ignore_errors=True)
    ic, ic_m = PG.check_template({"type": "item_card", "img": None, "title": "x"}, {"plan": {}}, 1.0, lambda k, x: None), None
    ok(ic[0] is not None and "img" not in ic[0], "r3 verify: an item_card's img null is left out (hf_build fills only a MISSING img - null crashed)")
    # #13: a price with its K / M / million read as said (its whole part as before: "$4.99" over "four ninety-nine")
    for text, o_ in (("That's roughly four hundred twenty-five million dollars a ship.", {"type": "price", "at": 1, "text": "$425 million"}),
                     ("That's roughly four hundred twenty-five million dollars a ship.", {"type": "price", "at": 1, "text": "$425M"}),
                     ("with about seventy-five million dollars spent.", {"type": "price", "at": 1, "text": "$75 million"}),
                     ("at least eight hundred thousand dollars.", {"type": "price", "at": 1, "text": "$800K"}),
                     ("five hundred million barrels", {"type": "count", "at": 1, "value": "500", "unit": "MILLION BARRELS"}),
                     ("It sells for four ninety-nine.", {"type": "price", "at": 1, "text": "$4.99"}),
                     ("It sells for $4.99 a box.", {"type": "price", "at": 1, "text": "$4.99"}),
                     ("about $1.6 billion in sales", {"type": "price", "at": 1, "text": "$1.6B"}),
                     ("only about $1.07.", {"type": "price", "at": 1, "text": "$1.07"})):
        g, m = chk(text, [o_])
        ok(bool(g), f"#13 {o_.get('text', o_.get('value'))!r} over {text!r} is kept ({m})")
    # #14: no reading of a number nobody says
    for text, v, keep in (("CBS said it would close only a few dozen.", 12, False), ("and several dozen more.", 12, False),
                          ("She carried half a dozen boats.", 12, False), ("She carried half a dozen boats.", 6, True),
                          ("She carried two dozen boats.", 24, True), ("At one point, two million people watched.", 1200000, False),
                          ("At one point, two million people watched.", 2000000, True)):
        g, m = chk(text, [{"type": "stat", "at": 1, "value": v, "label": "x"}])
        ok(bool(g) == keep, f"#14 stat {v} over {text!r} -> {'kept' if keep else 'dropped'} ({m})")
    # #11 / #9 / #17 / #12 / #21: a template's shown numbers - by their size, the readings a narrator says, every number of a text,
    # a clock, only what the template shows (never timeline_scrub's start_year, gauge_ring's pct, digits inside a name)
    for text, tp_, keep in (("Wake up 8 hours later at –35 degrees Celsius.", {"type": "frost_haul_pill", "value": -35, "unit": "°C"}, True),
                            ("Wake up at minus thirty-five degrees.", {"type": "frost_haul_pill", "value": -35, "unit": "°C"}, True),
                            ("About a quarter of what the trawler covers", {"type": "donut_gauge", "pct": 25, "label": "x"}, True),
                            ("a quarter-mile long", {"type": "donut_gauge", "pct": 25, "label": "x"}, False),
                            ("a little over half a knot is left.", {"type": "value_plate", "value": "0.5 KN"}, True),
                            ("about one and three-quarter knots toward the west.", {"type": "value_plate", "value": "1.75 KN"}, True),
                            ("is 1 and 6 tenths of a gallon per mile.", {"type": "big_count", "value": "1.6"}, True),
                            ("go back to the early nineteen eighties.", {"type": "value_plate", "value": "1980s"}, True),
                            ("puts her crew at fifteen to sixteen hundred.", {"type": "value_plate", "value": "1,500-1,600"}, True),
                            ("Nine guns, each sixteen inches across, in three turrets.", {"type": "value_plate", "value": "9 x 18-INCH GUNS"}, False),
                            ("Nine guns, each sixteen inches across, in three turrets.", {"type": "value_plate", "value": "9 x 16-INCH GUNS"}, True),
                            ("at ten thirty-seven that morning", {"type": "value_plate", "value": "10:37"}, True),
                            ("at six in the morning", {"type": "value_plate", "value": "06:00 AM"}, True),
                            ("until 25 past two", {"type": "value_plate", "value": "2:25 AM"}, True),
                            ("until 25 past two", {"type": "value_plate", "value": "2:35 AM"}, False),
                            ("on the fifteenth of August", {"type": "value_plate", "value": "15 AUG 1914"}, False),
                            ("lithium iron phosphate cells", {"type": "value_plate", "value": "LiFePO4"}, True),
                            ("over two thousand", {"type": "value_plate", "value": "OVER 2,200"}, False),
                            ("By nineteen ninety-two, all four were retired", {"type": "timeline_scrub", "start_year": 1982, "end_year": 1992}, True),
                            ("In December, two thousand five, the auditors checked again", {"type": "timeline_scrub", "start_year": 1995, "end_year": 2005}, True),
                            ("In December, two thousand five, the auditors checked again", {"type": "timeline_scrub", "start_year": 1995, "end_year": 2006}, False),
                            ("thirty-two of them", {"type": "gauge_ring", "value": 32, "unit": "x", "label": "x", "pct": 100}, True),
                            ("thirty-two of them", {"type": "donut_gauge", "pct": 100, "label": "x"}, False),
                            ("thirty-two of them", {"type": "red_ledger_bars", "specs": 5}, True),
                            ("thirty-two of them", {"type": "growth_lab_alert", "specs": True}, True)):
        sp_ = PG.spoken_numbers(wds(text), 10.0, 99.0, spelled=True)
        bad_ = PG.unsaid_numbers(tp_, lambda: sp_)
        ok((not bad_) == keep, f"#11/#9/#17/#12/#21 {json.dumps(tp_, ensure_ascii=False)[:60]} over {text!r} -> "
                               f"{'passes' if keep else 'flagged'} ({bad_}, said {sorted(sp_, key=str)})")
    # #21: a row that raises is printed and left out - its shot unchanged, the merge goes on
    _un = PG.unsaid_numbers
    PG.unsaid_numbers = lambda tp, sp: (_ for _ in ()).throw(TypeError("boom")) if (tp or {}).get("type") == "ft_bignum" else _un(tp, sp)
    sh3 = [{"id": 1, "start": 0.0, "kind": "video", "overlays": [], "template": {"type": "ft_kicker", "text": "x"}},
           {"id": 2, "start": 5.0, "kind": "video", "overlays": []}]
    try:
        lines3 = PA._gapply({"shots": sh3}, {"shots": {"1": [0.0, 5.0], "2": [5.0, 21.0]}, "parts": [{"k": 1, "ids": [1, 2]}]},
                            {1: [{"id": 1, "template": {"type": "ft_bignum", "value": 5, "text": "X"}, "overlays": [{"type": "tag", "at": 1, "text": "T"}]},
                                 {"id": 2, "overlays": [{"type": "tag", "at": 1, "text": "OK"}]}]}, nv, UT, [], 20.0)
    finally:
        PG.unsaid_numbers = _un
    ok(sh3[0]["template"] == {"type": "ft_kicker", "text": "x"} and sh3[0]["overlays"] == [] and [o["text"] for o in sh3[1]["overlays"]] == ["OK"]
       and any("raised TypeError" in x for x in lines3) and any("1 rows left out: they raised" in x for x in lines3),
       f"#21 one agent row that raises: printed, its shot keeps what it had, the other rows are merged ({lines3})")
    # #16: the script's own words = every word of the part (one misheard name: THE SCRIPT, with the words it does not have)
    ok(not PA._is_script(["east, now called the Lamae Strait."], ["They sailed east, now called the Le Maire Strait."])
       and PA._is_script(["east, now called the Le Maire Strait."], ["They sailed east, now called the Le Maire Strait."]),
       "#16 _is_script: one word the script does not have ('Lamae' for Le Maire) = not the script's own words (97 % passed it)")
    ok("Words in your shots that THE SCRIPT does not have" in gp_ and "hall, farragot, commandoorski" in gp_
       and "Words in your shots" not in gp_own, "#16 the graphics prompt lists the words THE SCRIPT does not have (misheard names)")
    # #18: the prompt says what the merge does (placed like the renderer: at_word / at at least 0.85 s before the end)
    ok("at least 0.85 s before the shot ends" in gp_ and "minus 0.3" not in gp_ and "(0.5-6)" not in gp_
       and "never on screen together" in gp_, "#18 the graphics prompt: the merge's real overlay rules (the renderer's placement)")
    # #22: no overlay type the merge drops is asked for (Comic Lore's cl_caption / cl_sfx / cl_badge)
    clb = PA._style_block(S2.get("comiclore"), "x", 1, 2)
    ok(not re.search(r'"type"\s*:\s*"cl_(caption|sfx|badge)"', clb) and '"type":"cl_panel"' in clb
       and "cl_badge, cl_caption, cl_sfx are no overlay types the merge keeps" in clb and "lower_third / stat / tag / list" in clb
       and '"type":"price"' in PA._style_block(S2.get("consumer"), "x", 1, 2) and "no overlay types the merge keeps" not in PA._style_block(nv, "x", 1, 2),
       "#22 Comic Lore's graphics prompt: its cl_* overlays (the merge drops every one) left out, the kept types named; other styles as they were")
    ok('"value":<the number as said>' in PG.PROMPT and "8.8 with \"M\"" in PG.PROMPT and "<integer>" not in PG.PROMPT
       and "8.8 with unit \"M\"" in gp_, "#8 the prompts ask for the number exactly as said (8.8 with M), never an integer cut down")
    # #4: a teaser of the item cards' photos only in a video with item cards (finish() and the merge)
    H4 = tempfile.mkdtemp(prefix="pa_selftest_r3_")
    try:
        os.makedirs(os.path.join(H4, "projects", "r3"))
        os.chdir(H4)
        json.dump({"duration": 30.0, "words": [{"w": f"word{i}." if i % 5 == 4 else f"word{i}", "s": i * 0.5, "e": i * 0.5 + 0.4}
                                               for i in range(60)]}, open(os.path.join("projects", "r3", "words.json"), "w"))
        P4 = PG.prepare("r3", "insolite", "x", log=lambda *a: None)
        sh4 = lambda card: [{"start": 0.0, "kind": "video", "queries": ["a"], "overlays": [], "template": {"type": "teaser_strip", "imgs": "items"}},
                            {"start": 7.5, "kind": "image", "queries": ["b"], "overlays": [],
                             **({"template": {"type": "item_card", "caption": "Thing", "rank": 1}} if card else {})},
                            {"start": 15.0, "kind": "video", "queries": ["c"], "overlays": []}]
        lg4 = []
        p4 = PG.finish("r3", P4, sh4(False), log=lg4.append, detail=True)
        p4c = PG.finish("r3", P4, sh4(True), log=lambda *a: None)
        ok("template" not in p4["shots"][0] and any("teaser_strip dropped" in x and "no item card" in x for x in lg4)
           and p4c["shots"][0].get("template") == {"type": "teaser_strip", "imgs": "items"},
           f"#4 finish(): a teaser_strip of the item cards' photos goes in a video without item cards (an empty stage), stays with one ({lg4[-3:]})")
    finally:
        os.chdir(ROOT)
        shutil.rmtree(H4, ignore_errors=True)
    tw4 = [{"id": 1, "start": 0.0, "kind": "video", "overlays": [], "template": {"type": "item_card", "caption": "A"}},
           {"id": 2, "start": 5.0, "kind": "video", "overlays": [], "template": {"type": "teaser_strip", "imgs": "items"}}]
    l4 = PA._gapply({"shots": tw4}, {"shots": {"1": [0.0, 5.0], "2": [5.0, 21.0]}, "parts": [{"k": 1, "ids": [1, 2]}]},
                    {1: [{"id": 1, "template": None}]}, S2.get("insolite"), set(), [], 20.0)
    ok("template" not in tw4[0] and "template" not in tw4[1] and any("teaser_strip dropped" in x for x in l4),
       f"#4 the merge: an agent removed the only item card - the teaser of their photos goes too ({l4})")
    if SIG:
        # #1: a bg / img / src that is no file is left out (the shot's own footage fills it) - it crashed a shot that found nothing
        for tpl_, k in (({"type": "value_plate", "value": "320", "sub": "mm armor belt", "bg": "Bismarck at sea"}, "bg"),
                        ({"type": "big_count", "value": 140, "label": "x", "bg": "footage"}, "bg"),
                        ({"type": "kinetic_tag", "text": "STORM", "bg": "stormy sea"}, "bg"), ({"type": "highlight_type", "text": "x", "bg": 5}, "bg"),
                        ({"type": "title_echo", "title": "x", "bg": ["x"]}, "bg"),
                        ({"type": "photo_card", "caption": "x", "img": "photo of Bismarck"}, "img"),
                        ({"type": "photo_card", "caption": "x", "img": None}, "img"),
                        ({"type": "vertical_grid", "src": "a phone clip"}, "src")):
            tp, m = ct(tpl_)
            fn_ = getattr(M2, tpl_["type"]); prm = {x: y for x, y in (tp or {}).items() if x != "type"}
            nof = PG._dry(fn_, "signal", prm, footage=False) if tp else "dropped"
            ok(tp is not None and k not in tp and any("left out" in x for x in m) and PG._dry(fn_, "signal", prm) is None
               and (nof is None or nof.startswith("no ")),
               f"#1 {json.dumps(tpl_)[:70]}: its {k} left out - builds with footage and without (or is skipped there) ({tp}, {m}, {nof})")
        tp, m = ct({"type": "value_plate", "value": "320", "sub": "x", "bg": "user_styles/signal/poster.jpg"})
        tp2, _ = ct({"type": "timeline_scrub", "start_year": 1990, "end_year": 1992, "label": "x", "img": None, "text": "Retired"})
        ok(tp and tp.get("bg") == "user_styles/signal/poster.jpg" and not m and tp2 and "img" in tp2,
           "#1 ...a bg that is a real file stays; an optional img: null stays (it draws its text instead)")
        # #2 / #15: numbers as text exactly as written (never 1.5e+06 / 123457 on screen)
        for tpl_, k, want in (({"type": "value_plate", "value": 1500000.0, "sub": "tons"}, "value", "1500000"),
                              ({"type": "value_plate", "value": 7100000.0, "sub": "x"}, "value", "7100000"),
                              ({"type": "value_plate", "value": 123456.78, "sub": "tons"}, "value", "123456.78"),
                              ({"type": "value_plate", "value": 12345.67, "sub": "tons"}, "value", "12345.67"),
                              ({"type": "value_stack", "value": 1e6}, "value", "1000000"),
                              ({"type": "circle_spec", "specs": [[2500000.0, "tons"], [251, "m"]]}, "specs", [["2500000", "tons"], ["251", "m"]])):
            tp, m = ct(tpl_)
            ok(tp and tp[k] == want, f"#2/#15 {json.dumps(tpl_)[:60]} -> {want!r} as text, as written ({tp})")
        # #3: a key the template does not take is left out (hf_build drops it too) - never the whole template
        for tpl_, k in (({"type": "kinetic_tag", "text": "RUDDER JAMMED", "at_word": "rudder"}, "at_word"),
                        ({"type": "value_plate", "value": "320", "sub": "x", "label": "y"}, "label"),
                        ({"type": "big_count", "value": 16, "label": "GUNS", "unit": "x"}, "unit"),
                        ({"type": "highlight_type", "text": "x", "at": 1.0}, "at"), ({"type": "donut_gauge", "pct": 40, "label": "x", "kicker": "k"}, "kicker"),
                        ({"type": "kinetic_tag", "text": "x", "junk": "<fill me>"}, "junk")):
            tp, m = ct(tpl_)
            ok(tp and k not in tp and any("not one of its parameters" in x for x in m), f"#3 {json.dumps(tpl_)[:60]}: kept, {k} left out ({m})")
        sh5 = [{"id": 1, "start": 0.0, "kind": "video", "overlays": [], "template": {"type": "kinetic_tag", "text": "RUDDER", "at_word": "rudder"}}]
        PA._gapply({"shots": sh5}, {"shots": {"1": [0.0, 21.0]}, "parts": [{"k": 1, "ids": [1]}]}, {1: []}, SIG, UT, [], 20.0)
        ok(sh5[0].get("template") == {"type": "kinetic_tag", "text": "RUDDER"},
           "#3 the merge's re-check of a CURRENT template with a stray key: the key goes, the template stays")
        # #5: when only all keys together build, each goes back as written while it still builds (display text as written)
        for tpl_, want in (({"type": "pointer", "x": "960", "y": "720", "label": "1,418", "lx": "1150", "ly": "580"},
                            {"type": "pointer", "x": 960, "y": 720, "label": "1,418", "lx": 1150, "ly": 580}),
                           ({"type": "pointer", "x": "960", "y": "720", "label": "007", "lx": "1150", "ly": "580"},
                            {"type": "pointer", "x": 960, "y": 720, "label": "007", "lx": 1150, "ly": 580}),
                           ({"type": "timeline_scrub", "start_year": "1939", "end_year": "1945", "label": "1,000", "text": "1.50"},
                            {"type": "timeline_scrub", "start_year": 1939, "end_year": 1945, "label": "1,000", "text": "1.50"})):
            tp, m = ct(tpl_)
            ok(tp == want, f"#5 {json.dumps(tpl_)[:60]}: only the keys the build needs as numbers ({tp}, {m})")
        # #6: no modern flag for a historical state
        for c_ in ("Nazi Germany", "Third Reich"):
            tp, m = ct({"type": "flag_badge", "country": c_})
            ok(tp is None and any("no country code" in x for x in m), f"#6 flag_badge {c_!r}: dropped (today's German flag was drawn) ({m})")
        cat3 = PG._style_catalog(SIG)
        row3 = lambda n: next((x for x in cat3.split("\n") if x.startswith(f"- {n}(")), "")
        ok("today's national flags only" in row3("flag_badge") and "only in a video with item cards" in row3("teaser_strip")
           and "0-100" in row3("donut_gauge") and "start_year = where its ruler starts" in row3("timeline_scrub"),
           "#4/#6/#9/#10 the catalog says it: today's flags only, a teaser only with item cards, a pct is a share, start_year")
        # #10: a gauge's pct is a share of 0-100 (finish(), the merge's current templates and agent rows all go through _shared)
        for tpl_, keep in (({"type": "donut_gauge", "pct": 112, "label": "16-inch Shells Fired in 48 Hours"}, False),
                           ({"type": "fill_gauge", "title": "x", "pct": "130%"}, False),
                           ({"type": "gauge_ring", "value": 4, "unit": "x", "label": "x", "pct": 140}, False),
                           ({"type": "donut_gauge", "pct": -5, "label": "x"}, False),
                           ({"type": "donut_gauge", "pct": 100, "label": "x"}, True), ({"type": "fill_gauge", "title": "x", "pct": 0}, True),
                           ({"type": "gauge_ring", "value": 1500, "unit": "SAILORS", "label": "x", "pct": 100}, True)):
            tp, m = ct(tpl_)
            ok((tp is not None) == keep and (keep or any("no share of 0-100" in x for x in m)),
               f"#10 {json.dumps(tpl_)[:60]} -> {'kept' if keep else 'dropped'} ({m})")
        # #9: an agent's timeline_scrub over 'By nineteen ninety-two' (start_year not said) is set now
        s9, say9 = {"id": 9, "start": 10.0, "kind": "video", "overlays": []}, []
        PA._gfx_row(s9, {"template": {"type": "timeline_scrub", "start_year": 1982, "end_year": 1992, "label": "All four retired"}},
                    SIG, UT, None, wds("By nineteen ninety-two, all four were retired."), 15.0, say9.append)
        ok((s9.get("template") or {}).get("start_year") == 1982, f"#9 an agent's 1982 -> 1992 timeline over 'By nineteen ninety-two' is kept ({say9})")
    # ---- test 8 follow-ups: a long gap's split pieces search what is SAID over them; 2 heard words for 1 script name
    def _ws(text, t0=0.0):
        return [{"w": x, "s": t0 + i * 0.4, "e": t0 + i * 0.4 + 0.3} for i, x in enumerate(text.split())]
    W8 = _ws("Stay with me. The Strait of Gibraltar links the Atlantic Ocean and the Mediterranean Sea. Think of it like a motorway.")
    q8 = PG._span_query(W8, 0, 99)
    ok(q8.split()[:2] == ["Strait", "Gibraltar"] and "Stay" not in q8 and "Think" not in q8,
       f"split piece search = its spoken names, never sentence starts ({q8!r})")
    q9 = PG._span_query(_ws("So why didn't it? The usual answer is simple. He followed it."), 0, 99)
    ok(q9 == "", f"a piece with no name spoken over it keeps its parent's searches ({q9!r})")
    from studio import transcribe as TR
    sc8 = "Ships unloaded at Algeciras. It is British. Algeciras grew."
    h8 = _ws("Ships unloaded at Al Jazeera's. It is British. Al Jazeera grew.")
    m8, n8 = TR.merge_split_names(h8, sc8)
    ok(n8 == 2 and [w["w"] for w in m8].count("British.") == 1 and sum(w["w"].startswith("Algeciras") for w in m8) == 2,
       f"'Al Jazeera' heard for Algeciras -> merged twice, 'It is' never becomes British ({[w['w'] for w in m8]})")
    hz = _ws("Another sits cloaked above Fort San Cudo and one floats over Sandy Shores.")
    mz, nz = TR.merge_split_names(hz, "Another sits cloaked above Fort Zancudo, and one floats over Sandy Shores.")
    zw = [w for w in mz if w["w"].startswith("Zancudo")]
    ok(nz == 1 and len(zw) == 1 and zw[0]["s"] == hz[5]["s"] and zw[0]["e"] == hz[6]["e"] and not any(w["w"] in ("San", "Cudo") for w in mz),
       f"GTA training video: 'San Cudo' heard for Zancudo (another first letter) -> one word on the heard pair's time ({[w['w'] for w in mz]})")
    mj, _ = TR.merge_split_names(_ws("Read it first, because Jolyne Cranley Evans fell from the cliffs."),
                                 "Read it first, because Jolene Cranley-Evans fell from the cliffs.")
    mg, _ = TR.merge_split_names(_ws("In GTA 5 San Cudo has a base."), "In GTA 5 Zancudo has a base.")
    ok(any(w["w"] == "Cranley-Evans" for w in mj) and any(w["w"] == "Jolene" for w in mj) and any(w["w"] == "Zancudo" for w in mg)
       and [w["w"] for w in mg][:3] == ["In", "GTA", "5"],
       f"...2 heard words for a hyphenated name; a name right after 'GTA 5' - its number untouched ({[w['w'] for w in mj]}, {[w['w'] for w in mg]})")
    me, ne = TR.merge_split_names(_ws("Every single one is real, and it jumps three hundred percent."),
                                  "Everyone is real, and it jumps 300%.")
    ok([w["w"] for w in me][:3] == ["Every", "single", "one"] and "three" in [w["w"] for w in me],
       f"...never a different wording ('every single one' stays), never a heard number ({[w['w'] for w in me]})")
    md_, _ = TR.merge_split_names(_ws("The base hidden in the desert is huge."), "The base—hidden in the desert—is huge.")
    mq_, _ = TR.merge_split_names(_ws("It was quiet then boom."), "It was quiet...then boom.")
    mi_, _ = TR.merge_split_names(_ws("San Cudo è enorme."), "Zancudo è enorme.")
    mr_, _ = TR.merge_split_names(_ws("Это Fort San Cudo в GTA"), "Это Fort Zancudo в GTA")
    ok([w["w"] for w in md_] == "The base hidden in the desert is huge.".split() and "then" in [w["w"] for w in mq_]
       and [w["w"] for w in mi_] == ["Zancudo", "è", "enorme."] and "в" in [w["w"] for w in mr_] and "Zancudo" in [w["w"] for w in mr_],
       f"...an em dash / ellipsis between two words is two words; an Italian / Russian script keeps its short words (è, в) (review) "
       f"({[w['w'] for w in md_]}, {[w['w'] for w in mi_]}, {[w['w'] for w in mr_]})")
    vs_ = [[w["w"] for w in TR.merge_split_names(_ws(h), sc)[0]] for sc, h in (
        ("It went boom!—then the bank exploded.", "It went boom! then the bank exploded."),
        ("The base--hidden in the desert--is huge.", "The base hidden in the desert is huge."),
        ("It was quiet....then boom.", "It was quiet then boom."), ("Zancudo & Sandy Shores", "San Cudo y Sandy Shores"))]
    ok(vs_[0][2:4] == ["boom!", "then"] and vs_[1][1:3] == ["base", "hidden"] and vs_[2][2:4] == ["quiet", "then"] and "y" in vs_[3],
       f"...a dash / dots run next to punctuation, '--', '....' never glue two heard words; a spoken 'y' against a script '&' is never "
       f"dropped (2nd review) ({vs_})")
finally:
    _UR.urlopen = _urlopen

# archive plans: a generic video query gets the decade + "archival footage" (test 10: "soldiers captured" found Ukraine-war POWs)
_aw = [{"w": y} for y in ("1944", "1944", "1945", "1951")]
_as = [{"kind": "video", "queries": ["soldiers captured", "B-29 1944 newsreel", "WW2 diplomacy", "Soviet bomber"]},
       {"kind": "image", "queries": ["Ramp Tramp photo"]}]
ok(PG.anchor_archive(_as, _aw) == 1 and _as[0]["queries"] == ["soldiers captured 1940s archival footage", "B-29 1944 newsreel",
   "WW2 diplomacy", "Soviet bomber"] and _as[1]["queries"] == ["Ramp Tramp photo"],
   "archive anchor: only a video query with no year / era word gets '1940s archival footage' (photos untouched)")
ok(PG.anchor_archive([{"kind": "video", "queries": ["a ship"]}], [{"w": "modern"}]) == 0, "archive anchor: no years said -> nothing")

# the plan check: generic searches / a small model's parts -> "weak" (test 10: 54 % generic, flash-lite parts -> 126 cards)
_g = [{"kind": "video", "start": i * 5.0, "queries": [q]} for i, q in enumerate(
    ["soldiers captured", "plane crash in woods", "bomber over water", "B-29 gun turret", "1944 newsreel", "damaged bomber flying"])]
_q = PG.plan_quality(_g)
ok(_q["verdict"] == "weak" and _q["generic"] > PG.GENERIC_MAX, "plan check: 4 of 6 searches name nothing -> weak")
_s = [{"kind": "video", "start": i * 5.0, "queries": [q]} for i, q in enumerate(
    ["B-29 Superfortress 1944", "Tupolev Tu-4", "Vladivostok harbour", "Sputnik launch", "Korolev", "soldiers marching"])]
ok(PG.plan_quality(_s)["verdict"] == "ok", "plan check: named searches (one generic) -> ok")
ok(PG.plan_quality(_s, ["gemini-3.1-flash-lite"], [0.0])["verdict"] == "weak", "plan check: a part written by a lite model -> weak")
ok(PG.generic_query("plane crash in woods") and not PG.generic_query("B-29 crash") and not PG.generic_query("1944 crash"),
   "generic query = no capital, no digit")

if BAD:
    print(f"{len(BAD)} of {N[0]} checks FAILED")
    sys.exit(1)
print(f"ALL OK ({N[0]} checks)")
