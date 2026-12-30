"""Claim check self-test: studio/scripter.py's `claimcheck` - what a script's story says that no researcher's notes line holds.
2026-11-22, the members' workflow tested end to end on a real channel (Autopilot -> 3 researchers -> the background writer): the
writer had STORY COLOUR IS FACT TOO in its prompt and still wrote "asleep in a hotel" (the owners: 04:30 in a hotel room, a glass of
wine and a scotch), "years later" (weeks), "ten months later" (less than a year), "a storm pushed them" and "dinner on the hook".
No network, no claude, nothing written outside a temp folder (YTA_SCRIPT_LAB = its own script_lab).

  .venv\\Scripts\\python.exe tools\\script_claim_selftest.py     -> "ALL OK (N checks)" or the first failed check

1. _claim_numbers: digits ("1,800", "16.5", "17:00") and English number words ("eighteen hundred", "forty-seven", "fourteen hundred
   and seventy", "sixteen and a half", "the fifteenth"); "nine thirty" = 9 and 30; on the NOTES side a clock time also stands for
   its 12-hour hour ("1700" -> 5, "04:30" -> 4 and 30).
2. _claim_durations: "ten months", "16.5 h", "sixteen and a half hours", "a year" = 1, "years later" (no number) - and on the notes
   side their shorthand and a word or two between ("about 30 min later", "about 700 main-engine hours"); "thirty minutes later" is
   a number, never "minutes later".
3. claimcheck on a request with researchers' facts: the night's five inventions are each flagged beside the notes line closest to
   them; numbers, clock times, durations and scenes the notes DO hold are not; a scene word counts only in a notes line about the
   same moment ("slept late" before they left never holds "asleep in a hotel"); the UNVERIFIED list never holds anything; the
   request's own words (topic / notes) do; a name the notes never mention is a hint line (a plural "Nordhavns" meets "Nordhavn").
4. requests/<rid>.claims.md is written; claim_line / claim_msg; no researchers' notes -> None ("nothing to check against").
5. save: prints the one line (with `claimcheck <sid>` when it found any) and keeps meta claim_check; never stops the save; a request
   with no research prints nothing.
6. `claimcheck <answer.md | sid>` on the command line: exit 0, the sentences; a file that is not <rid>.answer.md -> a plain reason.
7. The writer is told: the research step's printed steps, STORY_RULE, the module docstring and the Script Reaper skill (2d).
8. The review (2026-11-22, B): a year / date / GPH is no clock time; 'a hundred and fifty'; both parts of a compound duration; the
   brief's wrong value, an Autopilot pick's topic and Autopilot's brief hold nothing; one rule wording (CLAIM_RULE); a list
   position is no claim; 'drinking'; the closest line is none with nothing in common; German decimals / no names hint / 'I'm';
   lang=English / en is checked as English; a tweak leans on its parent's research, a similar (a new topic) never; the save is
   quiet for the text the writer already checked.
The fixture is a made-up story (B15) with the shape of the real night that started the check.
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, io, os, socket, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="yta_claim_selftest_")
LAB = os.path.join(TMP, "script_lab")
os.environ["YTA_SCRIPT_LAB"] = LAB                                     # before studio.scripter is imported: every request lives here
os.environ["YTA_AUTOPILOT_DIR"] = os.path.join(TMP, "autopilot")
os.environ["YTA_NO_AUTOPILOT"] = "1"


def _no_net(*a, **k):
    raise RuntimeError("a network call in the claim selftest")


socket.socket.connect = _no_net
socket.socket.connect_ex = _no_net
socket.create_connection = _no_net
socket.getaddrinfo = _no_net

from studio import scripter as SC                                      # noqa: E402

N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")


def cli(*args):
    env = dict(os.environ, YTA_SCRIPT_LAB=LAB, PYTHONIOENCODING="utf-8")
    p = subprocess.run([sys.executable, "-m", "studio.scripter", *args], cwd=ROOT, env=env, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=120)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


FACTS = """# Research 1/3
Owners and boat | Tom and Elena, Selene 49 "Sea Wren"; owned "one year and one day" before the loss | https://example.org/log
Trip before the loss | about 1,800 NM on the three-month voyage; about 700 main-engine hours | https://example.org/log
Mon 14-Sep plan | slept late, planned to skip Port Hale and run overnight; left Gull Point mid-afternoon | https://example.org/log
Grounding | about 1700, 14 Sep 2015, at roughly 5 knots, onto a submerged breakwater south of Marrow Island | https://example.org/log
Water comes in | the owners saw water About 1900 in the aft bilge; manual 1800 GPH pump seal burst about 30 min later | https://example.org/log
Leaving the boat | about 0300 the tow crew asked them to leave; hotel about 04:30 | https://example.org/log
The sinking | on the bottom in 30 feet of water about 16.5 h after the impact | https://example.org/log
Dinner | the night before they had dinner at the marina restaurant with friends | https://example.org/log
New boat | June 2016: their own Selene 53, Sea Wren II | https://example.org/log

WRONG IN THE BRIEF:
- "forty knots" -> roughly 5 knots (the log)
- the breakwater is marked on the charts, not "uncharted"

UNVERIFIED:
- a storm hit the anchorage that night (one forum post, no first-hand account)
"""
STORY = """By five o'clock the next morning, her owners would be asleep in a hotel.
A storm in the area pushed them north.
Ten months after the island, they had a new Selene.
Years later, they would still wonder about the pump.
Seven hours earlier they had been going to dinner on the hook.
She ran eighteen hundred miles on that voyage, and the engine had seven hundred hours.
At seven o'clock, they saw water. About thirty minutes later, the seal burst.
At four thirty they reached a hotel.
She went down in thirty feet of water, sixteen and a half hours after the impact.
They had dinner at the marina restaurant the night before.
On board were forty-two guests.
That night Bernie came aboard to help.
They said Selenes are heavy boats, and they drank champagne at the launch."""
# (B15: a made-up story - invented owners, boat, place and date - with the shape of the real night that started the check)


def answer(narr):
    return (f"# Sea Wren\nTITLES: a | b | c\nTHUMBNAIL: \"SANK\" | x | y | z\nLENGTH: 1 min, {len(narr.split())} words\n"
            f"## SCRIPT\n{narr}\n## BEATS\n0:00 | hook | loop | the jetty\n## SOURCES TO CHECK\n- [ ] the jetty | http://x\n"
            f"## DESCRIPTION\nx\n## TAGS\nboat\n")


def request(notes="", facts=FACTS, topic="A Selene 49 hit a hidden breakwater", **args):
    """a write request this console took, with one researcher's facts file"""
    r = SC.new("write", catalog="cat-claims", minutes="1", topic=topic, notes=notes, **args)
    SC.take(r["id"])
    SC.set_status(r["id"], "running", "Claude is writing", writer={"how": "console", "pid": os.getpid()})
    if facts is not None:
        open(SC.D("requests", f"{r['id']}.research_1.md"), "w", encoding="utf-8").write("YOUR SHARE: the night\nHOW: x\n")
        open(SC.D("requests", f"{r['id']}.facts_1.md"), "w", encoding="utf-8").write(facts)
    return r["id"]


def main():
    print("1. numbers")
    n = SC._claim_numbers
    ok({1800, 47, 1470} <= set(n("eighteen hundred, forty-seven, fourteen hundred and seventy")), "number words: 1800, 47, 1470")
    ok(16.5 in n("sixteen and a half hours") and 15 in n("the fifteenth of August") and {9, 30} <= set(n("at nine thirty")),
       "'sixteen and a half' = 16.5, 'the fifteenth' = 15, 'nine thirty' = 9 and 30")
    ok({1800, 16.5} <= set(n("about 1,800 NM, 16.5 h")) and 5 not in n("at 1700") and 5 in n("at 1700", times=True)
       and {4, 30} <= set(n("hotel about 04:30", times=True)), "digits; a clock time stands for its hour on the notes side only")
    print("2. durations")
    d = SC._claim_durations
    ok(d("ten months after the river") == {(10, "month")} and d("Years later, they") == {(None, "year")}
       and d("sixteen and a half hours") == {(16.5, "hour")} and (1, "year") in d("a year on"), "ten months / years later / 16.5 h / a year")
    ok(d("About thirty minutes later") == {(30, "minute")}, "'thirty minutes later' is a number, never 'minutes later'")
    ok((30, "minute") in d("seal burst about 30 min later", gap=2) and (700, "hour") in d("about 700 main-engine hours", gap=2)
       and (16.5, "hour") in d("about 16.5 h after", gap=2) and (700, "hour") not in d("about 700 main-engine hours"),
       "the notes' shorthand + a word or two between the number and its unit (notes side only)")

    print("3. claimcheck")
    rid = request()
    pa = SC.D("requests", f"{rid}.answer.md")
    open(pa, "w", encoding="utf-8").write(answer(STORY))
    res = SC.claimcheck(rid, pa)
    rows = {r["sentence"]: r for r in res["rows"]}
    flagged = lambda frag: next((r for s, r in rows.items() if frag in s), None)
    ok(flagged("asleep in a hotel") and '"asleep"' in flagged("asleep in a hotel")["missing"],
       "'asleep in a hotel': flagged ('slept late' that morning is another moment)")
    ok(flagged("A storm") and "hotel" not in str(flagged("A storm")["missing"]), "'a storm pushed them': flagged - the UNVERIFIED storm never counts")
    ok(flagged("Ten months") and "10 months" in flagged("Ten months")["missing"], "'ten months after': flagged (the notes: June 2016)")
    ok(flagged("Years later") and '"years later"' in flagged("Years later")["missing"], "'years later': flagged ('one year and one day' is not years)")
    ok(flagged("Seven hours earlier") and '"dinner"' in flagged("Seven hours earlier")["missing"]
       and "7 hours" in flagged("Seven hours earlier")["missing"], "'seven hours earlier ... dinner on the hook': both flagged")
    ok(not flagged("eighteen hundred miles") and not flagged("At seven o'clock") and not flagged("four thirty")
       and not flagged("sixteen and a half"), "1,800 / 700 hours / 1900 = seven o'clock / 30 min / 04:30 / 16.5 h: none flagged")
    ok(not flagged("marina restaurant"), "a scene the notes hold in a line about the same moment: not flagged")
    ok(flagged("forty-two guests") and "forty two" in flagged("forty-two guests")["missing"], "a number no notes line has: flagged")
    ok(not flagged("champagne") or "champagne" in str(flagged("champagne")["missing"]), "(the champagne line is judged in 3b)")
    best = flagged("asleep in a hotel")["best"]
    ok(best and "hotel about 04:30" in best[1], "each flagged sentence comes with the notes line closest to it (the 04:30 hotel line)")
    ok("Bernie" in res["names"] and "Selenes" not in res["names"] and "Selene" not in res["names"],
       "a name the notes never mention is a hint; 'Selenes' meets 'Selene'")
    print("3b. the request's own words hold a claim")
    rid2 = request(notes="They drank champagne at the launch of Sea Wren II.")
    res2 = SC.claimcheck(rid2, text=answer(STORY))
    ok(not any("champagne" in r["sentence"] for r in res2["rows"]) and any("champagne" in r["sentence"] for r in res["rows"]),
       "the creator's notes hold the champagne: not flagged there, flagged without them")

    print("4. the file and the lines")
    body = open(res["path"], encoding="utf-8").read()
    ok(res["path"].endswith(f"{rid}.claims.md") and "NOT IN THE NOTES" in body and "closest notes line" in body and "Bernie" in body,
       "requests/<rid>.claims.md holds every flagged sentence, its notes line and the names")
    ok(SC.claim_line(res).startswith(f"CLAIM CHECK: {len(res['rows'])} sentences") and "closest notes line" in SC.claim_msg(res),
       "claim_line / claim_msg")
    clean = SC.claimcheck(rid, text=answer("At seven o'clock, they saw water. She went down in thirty feet of water."))
    ok(clean["rows"] == [] and SC.claim_line(clean).startswith("claim check OK"), "a script the notes hold: claim check OK")
    rid0 = request(facts=None)
    ok(SC.claimcheck(rid0, text=answer(STORY)) is None and "nothing to check against" in SC.claim_line(None),
       "no researchers' notes: None, 'nothing to check against'")

    print("5. save")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        sid = SC.save(rid, pa)
    out = buf.getvalue()
    meta = SC._j(SC.D("scripts", sid, "meta.json"))
    ok("CLAIM CHECK:" in out and f"claimcheck {sid}" in out, "save prints the one line with `claimcheck <sid>`")
    ok((meta.get("claim_check") or {}).get("flagged") == len(res["rows"]) and "Bernie" in meta["claim_check"]["names"],
       "meta.json keeps claim_check {flagged, sentences, names}")
    ok(SC._j(SC.D("requests", rid + ".json"))["status"] == "done", "the save itself goes through (advisory, never a refusal)")
    p0 = os.path.join(TMP, "plain.md")
    open(p0, "w", encoding="utf-8").write(answer(STORY))
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        SC.save(rid0, p0)
    ok("claim check" not in buf.getvalue().lower(), "a request nobody researched: save prints no claim line")

    print("6. the command line")
    rid3 = request()
    p3 = SC.D("requests", f"{rid3}.answer.md")
    open(p3, "w", encoding="utf-8").write(answer(STORY))
    code, out = cli("claimcheck", p3)
    ok(code == 0 and "CLAIM CHECK:" in out and "asleep" in out and "closest notes line" in out, "claimcheck <answer.md>: exit 0 + the sentences")
    code, out = cli("claimcheck", sid)
    ok(code == 0 and "CLAIM CHECK:" in out, "claimcheck <sid>: the saved script against its request's notes")
    code, out = cli("claimcheck", p0)
    ok(code != 0 and "nothing to check against" in out, "a file that is not <rid>.answer.md: a plain reason")

    print("7. the writer is told")
    rid4 = request()
    code, out = cli("research", rid4)
    ok("claimcheck" in out and out.index("storycheck") < out.index("claimcheck") < out.index(" save "),
       "the research step's printed steps: storycheck, then claimcheck, then save")
    ok("claimcheck" in SC.STORY_RULE and "CLAIM CHECK" in SC.STORY_RULE, "STORY_RULE (the writer's RESEARCH NOTES block) names it")
    ok("claimcheck <answer.md | sid>" in (SC.__doc__ or ""), "the module docstring lists claimcheck")
    from tools._docs import docs_section            # CLAUDE.md + the .claude/skills (this section: the script-reaper skill)
    sec = docs_section("## Script Reaper")
    ok("claimcheck" in sec and "2d." in sec and sec.index("2c.") < sec.index("2d."), "the Script Reaper skill: step 2d after the story check")
    print("8. the review's fixes (2026-11-22, B)")
    ok(not ({20, 8, 16} & set(n("June 2016: their own boat", times=True))) and not ({20, 15, 8} & set(n("14 Sep 2015", times=True)))
       and not ({18, 6} & set(n("manual 1800 GPH pump", times=True))) and 5 in n("about 1700", times=True)
       and 3 in n("0300 hrs", times=True), "B2 a year, a date or a pump's 1800 GPH is never a clock time; 'about 1700' / '0300 hrs' are")
    ok(150 in n("a hundred and fifty") and 50 not in n("a hundred and fifty") and (100, "year") in d("a hundred years later"),
       "B6 'a hundred and fifty' = 150, 'a hundred years' = 100")
    ok(d("two years and six months later") == {(2, "year"), (6, "month")} and d("1,800, 47 hours") == {(47, "hour")},
       "B5 both parts of 'two years and six months'; a comma ends a number")
    res5 = SC.claimcheck(request(), text=answer("They hit the breakwater at forty knots. They hit it at roughly five knots."))
    ok(any("forty knots" in r["sentence"] for r in res5["rows"]), "B1 the brief's wrong value (a WRONG IN THE BRIEF line's left side) holds nothing")
    pick = ("Claude's own pick for this channel, researched from its numbers: \"The Selene That Sank\" (why: hits at 42x and 17x the "
            "channel's usual)")
    res6 = SC.claimcheck(request(topic=pick), text=answer(STORY))
    ok(any("forty-two" in r["sentence"] for r in res6["rows"]), "B1 an Autopilot pick's machine topic (42x) holds nothing")
    brief = ("CHANNEL AUTOPILOT - this video is for the member's channel Ocean Test. Title words this channel's viewers click: "
             "sank, storm. Packaging: usual CTR 4.2 %, 42 guests.")
    res7 = SC.claimcheck(request(notes=brief), text=answer(STORY))
    ok(any("forty-two" in r["sentence"] for r in res7["rows"]), "B1 Autopilot's brief in the notes holds nothing (_own_words)")
    ok(SC.CLAIM_RULE in SC.STORY_RULE and SC.CLAIM_RULE[1:] in SC.claim_msg(res) and SC.CLAIM_RULE[1:] in body
       and "never cut a true line" in SC.CLAIM_RULE, "B3 one wording (CLAIM_RULE) in STORY_RULE, claim_msg and claims.md")
    code, out = cli("research", request())
    ok(SC.CLAIM_RULE in out.replace("\n", " "), "B3 ... and in the research step's printout for the background writer")
    res8 = SC.claimcheck(request(), text=answer("Number thirteen. No. 14 is the pump. The captain had been drinking before the crash."))
    rows8 = {r["sentence"][:12]: r for r in res8["rows"]}
    ok("Number thirt" not in rows8 and "No. 14 is th" not in rows8, f"B8 a list position ('Number thirteen.', 'No. 14') is no claim ({list(rows8)})")
    ok(any("drinking" in r["sentence"] for r in res8["rows"]), "B10 'had been drinking' is a scene word")
    res10 = SC.claimcheck(request(), text=answer("Zebra quartz 99 jumped."))
    ok(res10["rows"] and res10["rows"][0]["best"] is None, "B7 a flagged sentence with no word in common: 'closest notes line: none'")
    rid11 = request(lang="German")
    res11 = SC.claimcheck(rid11, text=answer("Der Kapitän sah 16,5 Stunden lang Wasser. Das Boot war schwer."))
    ok(not any("16,5" in r["sentence"] for r in res11["rows"]) and not res11["names"] and SC.claim_line(res11).startswith("claim check (German"),
       "B9 / B11 German: '16,5' = 16.5 (in the notes), no names hint, the OK line says digits and names only")
    for lg in ("English", "en"):                                 # (the review: an English lang= is English - its scene words count;
        rid_e = request(lang=lg)                                 #  meta.lang keeps "English": the free voice and the card tag read it)
        res_e = SC.claimcheck(rid_e, text=answer(STORY))
        miss_e = {m for r in res_e["rows"] for m in r["missing"]}
        clean_e = SC.claimcheck(rid_e, text=answer("At seven o'clock, they saw water. She went down in thirty feet of water."))
        ok(res_e["lang"] is None and '"asleep"' in miss_e and '"storm"' in miss_e and SC.claim_line(clean_e).startswith("claim check OK")
           and SC._script_lang("write", {"lang": lg}) == "English",
           f"B9 / B11 lang={lg}: checked as English - 'asleep' and 'storm' flagged, the clean text's line starts 'claim check OK'")
    ok("I'm" not in SC.claimcheck(request(), text=answer("Then I'm told the pump failed. Bernie came."))["names"], "B9 'I'm' is no name")
    rid12 = SC.new("tweak", script=sid, notes="shorter")["id"]
    res12 = SC.claimcheck(rid12, text=answer(STORY))
    ok(res12 is not None and any("asleep" in r["sentence"] for r in res12["rows"]), "B12 a tweak leans on its parent's research")
    rid14 = SC.new("similar", script=sid, notes="another boat that sank")["id"]   # (the review: a similar is a NEW topic)
    ok(SC.claimcheck(rid14, text=answer(STORY)) is None, "B12 a similar of a researched script never leans on its parent's research: None")
    SC.take(rid14)
    SC.set_status(rid14, "running", "Claude is writing", writer={"how": "console", "pid": os.getpid()})
    p14 = SC.D("requests", f"{rid14}.answer.md")
    open(p14, "w", encoding="utf-8").write(answer(STORY))
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        SC.save(rid14, p14)
    ok("claim check" not in buf.getvalue().lower() and SC._j(SC.D("requests", rid14 + ".json"))["status"] == "done",
       "B12 ... and its save prints no claim line")
    rid13 = request()
    p13 = SC.D("requests", f"{rid13}.answer.md")
    open(p13, "w", encoding="utf-8").write(answer(STORY))
    cli("claimcheck", p13)                                       # the writer's own check, on this very text
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        SC.save(rid13, p13)
    ok("kept after the writer's own check" in buf.getvalue() and "CLAIM CHECK:" not in buf.getvalue(),
       "B13 the same text the writer checked: the save's line is quiet ('kept after the writer's own check')")
    print(f"ALL OK ({N[0]} checks)")


if __name__ == "__main__":
    main()
