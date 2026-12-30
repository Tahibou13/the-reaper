"""Other channels' crash / news-event analysis videos are refused by their title (studio/gate.py ANALYSIS in title_reason) + the
planner's news-event hint (studio/plan_gemini.py news_event / finish) - pure Python, no network, no model, a few seconds.

  .venv\\Scripts\\python.exe tools\\essay_titles_selftest.py        -> "ALL OK (N checks)" or the failed checks (exit 1)

What it checks (2026-11-07, the Learjet 60 crash video: with all licences on for its named subject, the footage search took clips from
other creators' crash-analysis videos):
1. the 13 analysis titles of that night are refused - and the 13 more its searches.json still let through (the 2026-11-08 review:
   "Understanding the ...", "Inside the Final Minutes ...", "Everything we know so far", "what the ... tell us", "The Evidence ...",
   "Why ... Matters", "The Deadliest Mistake ...", "N Accidents Compared", "N Cases", "Die Letzten 77 Sekunden ...") -, the real
   news / footage titles still pass (+ a title_flag / course-code look on none of them);
2. the rules' edges: the news forms ("New details emerge", "NTSB releases new details", "could not have", "may have broken apart"),
   a car / truck breakdown, a spotter's teaser question (no verdict asked) vs a question asking for one, "N things" opening a title
   or a new part of it vs a model number ("Learjet 60 details");
3. the existing exception mechanics: a phrase the narration itself says is allowed - and only that phrase (every other one counts);
4. commentary videos (work=True) are untouched: studio.commentary.NOT_WORK decides there, an official teaser that asks a question passes;
5. the older title cases (hype explainers, plain footage) still decide the same;
5b. footage round 3, gap 11: a TV show's / a YouTuber's own production ("(Full Episode)", "Hosted by", "I Survived 24 Hours", "10 BEST"
   opening the title or a part of it), a subtitled upload ("[CC]", "subtitles", "legendado") and a game ("Hungry Shark World") are
   refused for a shark line - never "Swimming With ...", "Best of ...", a model number's "60 best", the plain English a game is
   named after ("A hungry shark circles the cage", "feed and grow", "animal crossing", "stranded deep"); a word the line says is
   allowed;
   commentary videos (work=True) keep them;
6. news_event: a crash told with a recent date / "this week" words is one; a past disaster, a calm named subject, one stray crash are not;
7. the planner's hint: for a named subject (all licences on) that is a news event, finish prints exactly ONE extra line, and the plan
   it writes is identical without it; no hint for a calm subject, a Creative-Commons-only request or an archive video.
"""
import contextlib, io, json, os, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import gate as G                                       # noqa: E402

N, BAD = [0], []


def ok(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what)
        print("FAIL", what)


LINE = ("learjet 60 a learjet 60 crashed in palm beach county, killing all nine people on board. "
        "learjet 60 crash palm beach county learjet 60 wreckage")      # subject + the shot's words + its queries (fetch's line_words)

# ---------------------------------------------------------------- 1. the night's titles
print("1. the Learjet 60 night's titles")
REFUSE = ["Learjet 60 Crash: What Was She Trying to Tell the Captain?",
          "Could Any Pilot Have Saved This Learjet 60?",
          "Lear 60 Florida Crash: It Happened Before...",
          "The Florida Learjet Crash Explained: 60 Seconds From 35,000 Feet (What We Know) - Final Mayday Call",
          "The Last 76 Seconds of the Florida Learjet",
          "Learjet 60 Crash in Florida - Pilot Analysis",
          "Early Analysis: Learjet 60 Crash in Florida",
          "IMPOSSIBLE JOB? Is The Florida Learjet Crash Site TOO Destroyed For The NTSB to Solve?",
          "Palm Beach Learjet: Did It Break Apart Before Impact?",
          "What Brought Down the Palm Beach Learjet? Pilots Break It Down",
          "7 New Details in Disturbing Florida Learjet Crash",
          "Learjet 60: They Blamed the Pilots. The Real Story Is Worse.",
          "Learjet 60 Pilots' Deadly Mistake Was Worse Than We Thought!",
          # the same night's searches.json: analysis titles that still passed (2026-11-08 review)
          "Understanding the Learjet Crash in Palm Beach | Captain Steeeve",
          "Inside the Final Minutes Before the Learjet 60 Crash",
          "Learjet 60 Florida Crash: The Evidence Investigators Are Examining",
          "Learjet 60 Crash: Why Wing Icing Matters",
          "Learjet crash: what the tail pieces tell us #shorts",
          "Learjet 60 Crash: The Deadliest Mistake You Didn't Know About!",
          "Palm Beach LearJet Plane Crash- Everything we know so far",
          "Why Learjet 60 Elevator Broke Mid-Flight, Why It Nosedived",
          "We're Out of Time! Inside the  Florida Learjet Crash",
          "Die Letzten 77 Sekunden vom Florida Learjet 60 vor dem Absturz",
          "10 Learjet Accidents Compared (1999–2026) ✈️",
          "Learjet Accidents: 10 Cases, Models & Investigation Findings",
          "Why Only 4 People Survived The Worst Single Plane Crash In History"]
PASS = ["Learjet 60 crash in Palm Beach County leaves 9 dead",
        "Witness video shows fatal Learjet crash in Palm Beach County",
        "NTSB Media Briefing 1 - Palm Beach County, FL Learjet 60 Airplane Crash",
        "Florida Learjet crash victims identified; Private jet may have broken apart midair, NTSB says",
        "Deadly Learjet Crash in Palm Beach County Displaces Hundreds",
        "9 dead after fiery Learjet 60 crash in Palm Beach County",
        "4K Learjet 60XR HIGH PERFORMANCE TAKE OFF",
        "Learjet 60 N722BD - Takeoff from Naples Airport (December 2024)",
        "Escaping Winter Weather In A Lear Jet 60",
        # news / footage of the same searches that must keep passing next to the new forms
        "FULL URGENT BRIEFING: NTSB Reveals Key Evidence in Palm Beach Learjet 60 Crash Investigation | AP15",
        "Drone Footage Of Learjet Crash Site Shows Crater",
        "See site of Learjet plane crash site in Palm Beach County",
        "Witness Eduin Cruz shares video of fatal Learjet 60 crash in Palm Beach",
        "NTSB: Key plane parts discovered nearly 4 miles from crash site",
        "Inside the cockpit of a Learjet 60 on approach"]
for t in REFUSE:
    why = G.title_reason(t, LINE)
    ok(bool(why) and why.startswith("video essay"), f"refused: '{t}' ({why})")
for t in PASS:
    ok(G.title_reason(t, LINE) is None and G.title_flag(t, LINE) is None, f"kept: '{t}' ({G.title_reason(t, LINE)})")
ok(all(G.title_reason(t, "") for t in REFUSE) and not any(G.title_reason(t, "") for t in PASS),
   "  ... the same with no line text at all")

# ---------------------------------------------------------------- 2. the rules' edges
print("2. news forms pass, analysis forms do not")
for t in ("New details emerge in deadly Learjet crash", "NTSB releases new details on Palm Beach Learjet crash",
          "New details revealed after Learjet 60 crash", "Pilots could not have prevented the crash, NTSB says",
          "Car breakdown on the motorway near Palm Beach", "Truck breakdown blocks I-95 after the crash",
          "Is This The Biggest Container Ship In The World? MSC Irina arriving Rotterdam",
          "Investigators look into what caused the Learjet crash", "Learjet 60 cockpit view landing at Palm Beach",
          "Data analysis dashboard on a laptop stock footage", "Scientist analyzing water samples in a lab",
          "Crowd breaks down the Berlin Wall 1989", "Florida Learjet crash: 9 victims identified",
          "Learjet 60 details and walkaround", "Nordhavn 41 lessons learned on the first crossing",
          "Neon signs of Las Vegas: 100 signs at night", "Learjet 60 startup and taxi - can you hear that sound?",
          "Crosswind landing at Palm Beach: did they make it?", "WOW! Is this the loudest business jet? Learjet 60 takeoff"):
    ok(G.title_reason(t, "a plane crash in florida") is None, f"kept: '{t}' ({G.title_reason(t, 'a plane crash in florida')})")
for t in ("New Details In Florida Learjet Crash", "Learjet 60 Crash: Full Breakdown", "Breaking Down the Learjet 60 Crash",
          "Was the Learjet 60 Crash Preventable?", "Learjet 60 - Is It Safe To Fly?", "5 Things You Missed in the Learjet Crash Video",
          "Analysis: the final minute of the Learjet 60", "What Happened to the Learjet 60 Over Florida?",
          "What Went Wrong on the Learjet 60?", "Pilot Explains the Learjet 60 Crash", "The Final 90 Seconds of Flight 722",
          "Learjet crash: what we know so far", "Why did it fall? Learjet 60 crash", "How Could This Have Happened?",
          "The Real Reason the Learjet 60 Crashed", "GTA 6: 33 New Details From the Launch Trailer",
          "Learjet 60 Crash: The 3 Mistakes That Doomed Flight 722"):
    why = G.title_reason(t, "a plane crash in florida")
    ok(bool(why), f"refused: '{t}' ({why})")

# ---------------------------------------------------------------- 3. the exception mechanics
print("3. a phrase the narration says is allowed - only that one")
ok(G.title_reason("Early Analysis: Learjet 60 Crash in Florida", "the early analysis of the radar data shows a dive") is None,
   "a line that says 'early analysis' keeps 'Early Analysis: ...' (the existing mechanics)")
ok(G.title_reason("The Last 76 Seconds of the Florida Learjet", "nobody knows what happened in the last 76 seconds") is None,
   "  ... 'the last 76 seconds' said: kept")
why = G.title_reason("What Happened? Could Any Pilot Have Saved This Learjet 60?", "here is what happened next")
ok(why == "video essay: 'could any pilot have' in title",
   f"  ... but one excused phrase never excuses another: 'what happened' said, 'could any pilot have' still refuses ({why})")
ok(G.title_reason("Pilot Analysis: Did It Break Apart?", "a pilot analysis") == "video essay: 'did it break apart?' in title",
   "  ... every phrase of the analysis rules counts on its own")

# ---------------------------------------------------------------- 4. commentary videos untouched
print("4. commentary videos: NOT_WORK decides, the analysis rules stay out")
TEASE = "Fantastic Four: First Steps | Is It Doomed? | Official Teaser"
ok(G.title_reason(TEASE, "fantastic four first steps official teaser", work=True, official=True) is None
   and G.title_reason(TEASE, "fantastic four first steps official teaser"),
   "an official teaser asking a question passes in a commentary video, never as plain footage")
ok(G.title_reason("Fantastic Four Trailer Breakdown", "fantastic four trailer", work=True)
   and G.title_reason("Doctor Doom Explained", "doctor doom", work=True), "  ... a fan breakdown / explainer is still refused there")
ok(G.title_reason("Doctor Doom | Fantastic Four: First Steps | Official Trailer", "doctor doom", work=True) is None,
   "  ... and the work's official trailer still passes")

# ---------------------------------------------------------------- 5. older title cases
print("5. older title cases decide the same")
ok(bool(G.title_reason("Japan's New Flexible Solar Sheet Could Replace Solar Panels Forever", "solar film"))
   and bool(G.title_reason("Flexible Solar Film - What's the Catch?", "solar film"))
   and G.title_reason("Sekisui Chemical perovskite film installation", "solar film") is None, "hype explainers refused, plain footage kept")
ok(G.title_reason("Why Did Hitler Let Spain Stay Neutral?", "spain in the war") == "video essay: 'why did' in title"
   and G.title_reason("What Happened to Flight 370?", "the plane vanished") == "video essay: 'what happened to' in title",
   "  ... the older essay rules give the same reason as before")
ok(G.title_reason("Students protest in Paris, May 1968 (archive footage)", "In May 1968 student protests shut down Paris") is None
   and G.title_reason("Boeing 360 test flight", "the battleship went through the lock") is None, "  ... school / 360 cases unchanged")

# ---------------------------------------------------------------- 5b. a TV show / challenge / list, a subtitled upload, a game
print("5b. a TV show's / a YouTuber's own production, a subtitled upload, a game (footage round 3, gap 11 - the shark sample)")
SHARK = ("great white shark when a great white breaches it strikes a seal from below off south africa "
         "great white shark breaching off south africa great white shark breach slow motion")   # (fetch's line_words)
for t, rule in (("Shark Week: Air Jaws (Full Episode)", "TV show"), ("Great White Sharks | Hosted by Someone", "TV show"),
                ("I Survived 24 Hours With Great White Sharks", "TV show"), ("I Spent 7 Days in Shark Infested Waters", "TV show"),
                ("10 BEST Great White Shark Moments", "TV show"), ("Shark Week 2024: 10 Best Breaches", "TV show"),
                ("Great White Shark Breach [CC]", "subtitled"), ("Great white shark breaching (Subtitles)", "subtitled"),
                ("Tubarao branco - legendado", "subtitled"), ("Hungry Shark World - Megalodon", "a game"),
                ("Feed and Grow Fish Megalodon", "a game"), ("Megalodon in Ark: Survival Evolved", "a game"),
                ("Hungry Shark Evolution - Great White", "a game"), ("Animal Crossing: New Horizons sharks", "a game")):
    why = G.title_reason(t, SHARK)
    ok(bool(why) and why.startswith(rule), f"refused: '{t}' ({why})")
# (a game name that is also plain English counts only in its full game form: a hungry shark at the boat, a caterpillar that feeds
# and grows, a wildlife overpass, hikers stranded deep in a canyon are footage)
for t in ("Hungry shark eats tuna off the line 4K", "A hungry shark circles the cage - Gansbaai 4K", "How baby sharks feed and grow",
          "Animal crossing at the Banff wildlife overpass", "Stranded deep-sea anglerfish found on beach",
          "Hikers stranded deep in the Grand Canyon rescued by helicopter"):
    why = G.title_reason(t, SHARK if "hark" in t else "a plane crash in florida")
    ok(why is None, f"kept: '{t}' ({why})")
for t in ("Swimming With Great White Sharks 4K", "Best of Great White Sharks 4K", "Learjet 60 best landing", "Volvo 240 best features",
          "Nova Scotia shark tagging", "Great White Shark Breaching in Slow Motion 4K", "Shark diving: the best day of my life",
          "Neon signs of Las Vegas: 100 signs at night"):
    ok(G.title_reason(t, SHARK if "hark" in t else "a plane crash in florida") is None,
       f"kept: '{t}' ({G.title_reason(t, SHARK if 'hark' in t else 'a plane crash in florida')})")
ok(G.title_reason("Minecraft shark build", "a minecraft shark build") is None
   and G.title_reason("Shark tank episode with subtitles", "the subtitles on screen read") is None,
   "a word the line itself says is allowed (the line-word exemption: a Minecraft line keeps a Minecraft title)")
ok(G.title_reason("Subnautica | Official Trailer [CC]", "subnautica official trailer", work=True) is None
   and G.title_reason("Hungry Shark World | Official Gameplay Trailer (Subtitled)", "hungry shark world", work=True) is None,
   "commentary videos (work=True): an official subtitled trailer / a game's own footage pass")

# ---------------------------------------------------------------- 6. news_event
print("6. news_event")
from studio import plan_gemini as PG                               # noqa: E402


def mk_words(text, t0=0.0, step=0.4):
    out, t = [], t0
    for w in text.split():
        out.append({"w": w, "s": round(t, 2), "e": round(t + 0.3, 2)})
        t += step
    return out


NEWS = ("A little over one minute. That is how long it took a Learjet 60 to fall from 35,000 feet. Moments later the jet hit a road "
        "in Palm Beach County. Nine people were on board. All nine died. Start with a Sunday morning in Austin. It is the 1st of "
        "November, 2026. The crash site was spread over four miles. Days after the crash, the investigators found the tail. "
        "The Learjet 60 had one older accident in its history. The NTSB has not named a cause.")
OLD = ("On March 27, 1977, two Boeing 747s collided on the runway at Tenerife. It is still the deadliest accident in aviation. "
       "The crash killed 583 people. The disaster changed how pilots talk to the tower.")
CALM = ("The Nordhavn 41 is a small trawler built for long passages. This week we take her out of the harbour. Her engine is a "
        "single diesel. The galley sits forward, and the owners cabin is aft. She carries fuel for two thousand miles.")
ok("crash" in PG.news_event(mk_words(NEWS), year=2026), f"a crash told with a Sunday, 2026 and 'days after' is a news event "
                                                         f"({PG.news_event(mk_words(NEWS), year=2026)})")
ok(PG.news_event(NEWS.replace("2026", ""), year=2026) and PG.news_event("A jet crashed on Tuesday. The crash killed nine.", year=2026),
   "  ... also as plain text, and with only 'on Tuesday' for its time")
ok(PG.news_event(mk_words(OLD), year=2026) == "", "a past disaster (March 27, 1977) is not news")
ok(PG.news_event(mk_words(CALM), year=2026) == "", "a calm named subject ('this week', no event words) is not")
ok(PG.news_event("The car crashed this week.", year=2026) == "", "one stray crash word is not")
ok(PG.news_event("Two jets collided and crashed.", year=2026) == "", "event words with no news time are not")

# ---------------------------------------------------------------- 7. the planner's hint (prepare + finish on a temp project)
print("7. the planner's hint")
HINT = ("[plan] news event: get the real event films with studio.rushes (news / witness / official uploads) - the open search mostly "
        "finds other channels' analysis videos")
TMP = tempfile.mkdtemp(prefix="essay_titles_selftest_")
HERE = os.getcwd()
os.chdir(TMP)                                                      # the planner reads / writes projects/<slug> from the tool folder


def plan_of(slug, text, subject, license=None, quiet_news=False):
    """prepare + finish on a temp project -> (plan, log lines)"""
    pd = os.path.join("projects", slug)
    os.makedirs(pd, exist_ok=True)
    words = mk_words(text)
    json.dump({"duration": words[-1]["e"] + 0.5, "words": words}, open(os.path.join(pd, "words.json"), "w", encoding="utf-8"))
    json.dump({"slug": slug, "status": "waiting", "options": {"license": license} if license else {}},
              open(os.path.join(pd, "job.json"), "w", encoding="utf-8"))
    lines = []
    log = lines.append
    real = PG.news_event
    if quiet_news:
        PG.news_event = lambda *a, **k: ""
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            P = PG.prepare(slug, None, subject, log=log)
            sents = P["sents"]
            shots = [{"start": s["s"], "kind": "video", "queries": [f"{subject} {s['text'].split()[2]}"], "must_show": s["text"][:40]}
                     for s in sents[::2]]
            plan = PG.finish(slug, P, shots, log=log)
    finally:
        PG.news_event = real
    return plan, lines


try:
    plan, lines = plan_of("lj_news", NEWS, "Learjet 60")
    ok(plan.get("any_license") and plan.get("any_license_by") == "named subject", "the named subject turns on all licences (as before)")
    ok(lines.count(HINT) == 1, f"a news event: the hint is printed exactly once ({sum('news event' in x for x in lines)} line(s))")
    i = next((k for k, x in enumerate(lines) if "is a named subject" in x), -1)
    ok(i >= 0 and lines[i + 1] == HINT, "  ... right after the named-subject line")
    plan2, lines2 = plan_of("lj_news", NEWS, "Learjet 60", quiet_news=True)
    ok(plan2 == plan and [x for x in lines if x != HINT] == lines2 and HINT not in lines2,
       "  ... and nothing else changes: the same plan.json and the same other lines without it")
    _, lines = plan_of("nh_calm", CALM, "Nordhavn 41")
    ok(any("is a named subject" in x for x in lines) and HINT not in lines, "a calm named subject: all licences, no hint")
    plan, lines = plan_of("lj_cc", NEWS, "Learjet 60", license="cc")
    ok(not plan.get("any_license") and HINT not in lines, "a Creative-Commons-only request: no all-licence search, no hint")
    ARCH = ("On April 14, 1912, the Titanic struck an iceberg. Days after the disaster, the world learned that 1,500 people died. "
            "In 1913 the inquiry blamed the speed. The wreck was found in 1985, and in 1912 the crash of the hull had split it.")
    _, lines = plan_of("ti_arch", ARCH, "Titanic")
    ok(HINT not in lines and PG.news_event(mk_words(ARCH), year=2026), "an archive video (years before 1950) gets no hint, even with "
                                                                        "'days after' and event words")
finally:
    os.chdir(HERE)
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{'ALL OK' if not BAD else f'{len(BAD)} FAILED'} ({N[0]} checks)")
sys.exit(1 if BAD else 0)
