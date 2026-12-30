"""Never the "other videos exaggerate / claims checked" angle in a script (a member's GTA 6 video, 2026-11-15, before the Nov 19
launch: its narration said "Most GTA 6 videos exaggerate from here on" - and the edit drew it as a full-screen card).

Papa Tahibou TALL's rules (story-first, HYPE FIRST - the script-reaper and gta6-farm skills): the research makes the script RIGHT, it is never
its subject; a counter never mentions or grades another video. The GTA 6 Farm's brief and the Script Reaper's writer prompt now say
it in plain words, `storycheck` names such lines and `save` REFUSES the answer until they are rewritten as story - unless the
creator's own words asked for a fact-check / debunk video.

    .venv\\Scripts\\python.exe tools\\script_angle_selftest.py      -> "ALL OK (N checks)" or the first failed check

1. the lint (studio.scripter.angle_lines): the member's line and its close variants (other videos / creators / channels that
   exaggerate, overhype, lie or get it wrong; "claims checked", "fact vs fiction", "unlike other channels", "no clickbait"; French,
   Spanish, Portuguese, German) are named; the controls pass (the detail most people missed, players who get it wrong, "no
   exaggeration", official news said with hype, the open question, a fan theory, a rumour with who claims it, other videos of
   the series, GTA 5 vs 6)
2. the rule reaches every writer: the writer's prompt of a GTA 6 Farm script (its FACT-CHECK BUDGET block, every script kind) and
   the farm's own brief name it - and neither reads as the creator asking for a fact-check video (factcheck_asked); the GTA 6 idea
   lab's rules name it, and an idea card's opening line with the angle is never handed to the writer
3. save: a GTA 6 Farm script with the member's line is refused (nothing saved, the request keeps "running" with the reason);
   rewritten, it saves; a fact-check video the member asked for in their own words keeps its angle; an A/B answer with the line
   in one variant is refused; storycheck names the line before the save
4. (2026-11-15 review) hype is never the angle: a grade the line itself denies ("- and I'm not exaggerating", "they don't
   exaggerate a single frame", "it isn't an exaggeration", "not gonna lie"), a record ("the most viewed video in 24 hours"),
   "these videos" (Rockstar's own) and "where the real money lies" pass; "they don't just exaggerate - they make things up" and
   the "facts versus rumours" frame are still named
5. (2026-11-15 review) auto mode (the page's auto worker, Channel Autopilot - no writer to fix a refused line): an ANGLE CHECK
   gets ONE rewrite of the lines it names, then the script saves; a rewrite that keeps the angle ends in 'error' as before (never
   a loop)
6. (2026-11-15 review 2) more wordings: "let's fact-check / I'm debunking ...", "ten rumours, debunked", "every claim in this video
   has been fact-checked", "channels got the map size wrong", "what other videos won't tell you", clickbait; German compounds
   ("GTA-6-Videos"), "übertrieben", "die anderen", French "YouTubers" / "ont tort", Spanish without the article, "todos los",
   Portuguese "está errada" and Dutch are named - a German and a Dutch GTA 6 script with the member's line are refused at save;
   each new wording has its honest twin that passes, and hype that denies it passes in every language ("je n'exagère pas", "no
   exagero", "não estou exagerando", "ich übertreibe nicht", "ik overdrijf niet")
7. (2026-11-15 review 2) the idea lab: only the member's own words ask for a fact-check video - a trend idea Claude wrote with the
   angle ("GTA 6 Rumours: Fact or Fiction?", "Every GTA 6 Map Rumour, Checked") is dropped, and a card's title or WHY written by
   Claude never switches the angle check off; the member's own check idea or trend wish that asks for one still does
8. (2026-11-15 review 3) a double negative is no denial ("Other channels can't stop exaggerating", "never fail to exaggerate",
   "won't stop lying to you" - and "können nicht aufhören zu übertreiben", "kunnen niet stoppen met overdrijven") and is refused at
   save; clickbait as a video's own subject ("Clickbait thumbnails get more clicks, but they hurt retention") saves in a YouTube-
   growth script - "clickbait channels will tell you ..." is still refused; a lie in the other languages counts only as what the
   other videos / channels themselves do ("Die anderen Kanäle lügen", "Veel YouTubers liegen") - a story's lie near the word
   "videos" ("Viele Videos zeigen, wie Lucia im Trailer lügt", "las mentiras de Lucía") saves
9. (2026-11-16 review 4) the angle's common siblings are named and refused at save ("Most GTA 6 videos have it all wrong",
   "Contrary to what many videos claim ...", "You've probably seen videos claiming ...", "Hype versus reality", "separate the hype
   from reality", "Ignore the clickbait", "Time to debunk ...", "De meeste video's zitten ernaast", "ont tout faux", "Muchos
   videos dicen que ..., pero es falso", "... behaupten, ... - das stimmt nicht") - each with an honest twin that passes; every
   other niche's own story about influencers, news outlets / channels, websites and articles, and a clickbait explainer's
   "Clickbait thumbnails promise you ..." save (a GTA 6 Farm script, a script about GTA 6, a counter and a script made from one
   still refuse them)
No network, no headless Claude: a temp script lab (YTA_SCRIPT_LAB), this PC's own GTA 6 notes / state never read or written."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, io, json, os, shutil, socket, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="yta_script_angle_selftest_")
os.environ["YTA_SCRIPT_LAB"] = os.path.join(TMP, "script_lab")     # before studio.scripter is imported


def _no_net(*a, **k):
    raise RuntimeError("a network call in the script angle selftest")


socket.socket.connect = _no_net
from studio import scripter as SC, gta6 as G6, headless as _HL    # noqa: E402

_HL.run = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("headless Claude is never asked here"))
SC.auto_ok = lambda: False
G6.NOTES_P, G6.STATE_P = os.path.join(TMP, "notes.md"), os.path.join(TMP, "state.json")
N = [0]


def ok(cond, what, more=""):
    N[0] += 1
    if not cond:
        shutil.rmtree(TMP, ignore_errors=True)
        raise SystemExit(f"FAILED: {what}" + (f"\n{more}" if more else ""))
    print(f"  ok  {what}")


lint = getattr(SC, "angle_lines", lambda md: [])

print("1. the lint names the angle - the member's line and its close variants")
BAD = ["Most GTA 6 videos exaggerate from here on.",
       "From here on, most GTA 6 videos exaggerate.",
       "Most GTA 6 YouTubers exaggerate how big the map is.",
       "Most videos get this part wrong.",
       "Other channels are lying to you about the map size.",
       "A lot of creators overhype every single trailer.",
       "Every other video exaggerates how big Leonida really is.",
       "Most guides get the money method completely wrong.",
       "Exaggerated claims fill most GTA 6 videos right now.",
       "We checked every claim so you don't have to.",
       "Ten claims, checked.",
       "Let's separate the facts from the hype.",
       "Here's what's real and what's not.",
       "Unlike other channels, we only show what Rockstar showed.",
       "No clickbait - just what is in the trailers.",
       "Fact versus fiction: the GTA 6 map.",
       "Most thumbnails lie.",
       "Other channels lie to you about the size of the map.",
       "La plupart des vidéos sur GTA 6 exagèrent à partir d'ici.",
       "La mayoría de los videos de GTA 6 exageran a partir de aquí.",
       "A maioria dos vídeos de GTA 6 exagera daqui em diante.",
       "Die meisten Videos über GTA 6 übertreiben ab hier."]
for s in BAD:
    got = lint(f"# T\n\n## SCRIPT\nRockstar just dropped the trailer. {s} Vice City looks unreal.\n\n## BEATS\n- hook\n")
    ok(len(got) == 1 and got[0].strip() == s.strip(), f"named: {s!r}", str(got))
GOOD = ["Here's the detail most people missed.",
        "Most players will get this wrong in their first hour.",
        "This is, no exaggeration, the biggest map Rockstar has ever made.",
        "Rockstar just confirmed the map is bigger than GTA 5's.",
        "Nobody knows who this is yet - and that's the fun part.",
        "A fan-made trailer fooled millions of fans back in 2020.",
        "Fans online were sure the game would be set in the eighties.",
        "Other videos in this series cover the map region by region.",
        "GTA 5 did a lot wrong that GTA 6 finally gets right.",
        "Most guides skip the swamp - we won't.",
        "An insider claims Vice City has seven hundred interiors.",
        "Some dataminers got the release date wrong back in 2023.",
        "Trailer 2 has more than four hundred million views on YouTube.",
        "Lucia's story is the one everybody gets wrong at first - she is not the villain.",
        "Many videos of the chase went viral, and the cops lie in wait at every corner."]
for s in GOOD:
    got = lint(f"# T\n\n## SCRIPT\n{s}\n")
    ok(not got, f"passes: {s!r}", str(got))

print("2. the rule reaches every writer")
RULE = getattr(SC, "ANGLE_RULE", "")
ok("Most GTA 6 videos exaggerate from here on" in RULE and "claims checked" in RULE and "never its subject" in RULE,
   "scripter.ANGLE_RULE: the member's line, 'claims checked', the research is never the script's subject")
ok("other videos" in G6.HYPE_BRIEF.lower() and "claims checked" in G6.HYPE_BRIEF,
   "the GTA 6 Farm's own brief (every GTA 6 script request's notes) names the angle")
with contextlib.redirect_stdout(io.StringIO()):
    req = G6.write("confirmed", "Vice City, region by region")
a = req["args"]
ok(not SC.factcheck_asked({"topic": a.get("topic"), "notes": a.get("notes")}),
   "...and the farm's notes never read as the creator asking for a fact-check video")
ok(not SC.factcheck_asked({"notes": RULE}) and not SC.factcheck_asked({"notes": SC.STORY_TWEAK}),
   "the rule's own words are no ask either (factcheck_asked)")
with contextlib.redirect_stdout(io.StringIO()):
    pr = open(SC.build_prompt(SC._j(SC.D("requests", req["id"] + ".json"))), encoding="utf-8").read()
ok(RULE and RULE in pr and pr.find(RULE) > pr.find("FACT-CHECK BUDGET"),
   "the writer's prompt of a GTA 6 Farm script carries it, in its FACT-CHECK BUDGET block (every script kind gets that block)")
from studio import gta6lab as LB                                   # noqa: E402  (the idea lab drafts a script's opening line)
ok("'other videos' angle" in LB.RULES and "claims checked" in LB.RULES, "the GTA 6 idea lab's rules name it too")
idea = {"title": "Vice City at night", "idea": "Every night spot the trailers show.", "format": "confirmed",
        "hook": "Most GTA 6 videos exaggerate from here on."}
v = LB._clean(idea, [], need_ev=False)
ok(v and v.get("hook") == "", "an idea card's opening line with the angle is never handed to the writer (its OPENING LINE)")
v = LB._clean(dict(idea, hook="Rockstar just showed Vice City after dark."), [], need_ev=False)
ok(v and v.get("hook") == "Rockstar just showed Vice City after dark.", "...a hype opening line stays")

print("3. save refuses the angle, storycheck names it")
BODY = ("Rockstar just dropped the biggest look yet at Vice City. The skyline glows pink at sunset. Most GTA 6 videos exaggerate from "
        "here on. Lucia walks out of the prison gate in her orange jumpsuit. The beaches are packed and the bridges are busy.")


def answer(body, title="Vice City, Region by Region"):
    return (f"# {title}\nTITLES: A | B | C\nTHUMBNAIL: \"VICE CITY\" | the skyline | a pink sunset | circle: the bridge\nLENGTH: 1 min, "
            f"60 words\n## SCRIPT\n{body}\n\n## SHOTS\n1 | SAYS: Rockstar just dropped the | ON SCREEN: Vice City skyline | SOURCE: "
            f"device skyline card\n\n## BEATS\n0:00 | hook | open loop | skyline\n\n## SOURCES TO CHECK\n- [ ] Vice City | "
            f"https://www.rockstargames.com/VI\n\n## DESCRIPTION\nVice City.\n0:00 Hook\n#gta6\n\n## TAGS\ngta 6, vice city\n")


def save(req, md):
    p = os.path.join(TMP, req["id"] + ".answer.md")
    open(p, "w", encoding="utf-8").write(md)
    SC.set_status(req["id"], "running", "Claude is writing")
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            sid = SC.save(req["id"], p)
        return sid, "", out.getvalue()
    except SystemExit as e:
        return None, str(e), out.getvalue()


n0 = len(SC.scripts())
sid, err, _ = save(req, answer(BODY))
r = SC._j(SC.D("requests", req["id"] + ".json"))
ok(sid is None and "ANGLE CHECK" in err and "Most GTA 6 videos exaggerate from here on" in err,
   f"the GTA 6 script with the member's line is refused, the line named ({err[:160]!r})")
ok(len(SC.scripts()) == n0 and r.get("status") == "running" and "ANGLE CHECK" in str(r.get("save_error")),
   "...nothing is saved, the request keeps 'running' with the reason (the writer fixes the line and saves again)")
fixed = BODY.replace("Most GTA 6 videos exaggerate from here on.", "And from here on, it only gets bigger.")
sid, err, said = save(req, answer(fixed))
ok(sid and not err and len(SC.scripts()) == n0 + 1, f"rewritten as story, it saves ({sid}, {err[:120]})")
with contextlib.redirect_stdout(io.StringIO()):
    fc = SC.new("write", catalog="gta6:confirmed", topic="Fact check: every GTA 6 map rumour, debunked",
                notes=a.get("notes"), minutes="10")
sid, err, _ = save(fc, answer(BODY, "Every GTA 6 Map Rumour, Debunked"))
ok(sid and not err, f"a fact-check video the member asked for in their own words keeps its angle ({err[:120]})")
with contextlib.redirect_stdout(io.StringIO()):
    ab = SC.new("ideas", catalog="gta6:confirmed", angle="the Vice City skyline at night")
abm = ("RECOMMENDED: A - the skyline hook\n=== VARIANT A ===\n" + answer(fixed, "Vice City at Night") +
       "\n=== VARIANT B ===\n" + answer(BODY, "Vice City After Dark") + "\n=== VARIANT C ===\n" + answer(fixed, "The Night Skyline"))
n1 = len(SC.scripts())
sid, err, _ = save(ab, abm)
ok(sid is None and "ANGLE CHECK" in err and "VARIANT B" in err and len(SC.scripts()) == n1,
   f"an A/B answer with the line in one variant is refused, that variant named, nothing saved ({err[:160]!r})")
p = os.path.join(TMP, "check.answer.md")
open(p, "w", encoding="utf-8").write(answer(BODY))
env = dict(os.environ, PYTHONIOENCODING="utf-8")
sc = subprocess.run([sys.executable, "-m", "studio.scripter", "storycheck", p], cwd=ROOT, env=env, capture_output=True, text=True,
                    encoding="utf-8", errors="replace", timeout=300)
ok("ANGLE CHECK" in sc.stdout and "Most GTA 6 videos exaggerate from here on" in sc.stdout,
   "storycheck names the line before the save", (sc.stdout + sc.stderr)[-600:])

print("4. hype is never the angle (2026-11-15 review: these lines were refused - in auto mode the request / Autopilot's video failed)")
HYPE = ["Trailer 1 became the most viewed video in 24 hours - and I'm not exaggerating.",
        "Trailer 2 pulled more views than most music videos, and that is not overstated.",
        "Rockstar says these videos are captured in-engine - they don't exaggerate a single frame.",
        "It isn't an exaggeration to say most creators lost their minds over Trailer 2.",
        "The trailer is the most viewed video in YouTube history, and the hype isn't overblown.",
        "I'm not exaggerating when I say this is the most viewed video Rockstar has ever posted.",
        "It became the most viewed video game trailer in history - and nobody is exaggerating that.",
        "Some creators were in tears when it dropped - I'm not lying.",
        "Most YouTubers lost it when Trailer 2 dropped, not gonna lie.",
        "Most guides never show where the real money lies."]
for s in HYPE:
    got = lint(f"# T\n\n## SCRIPT\nRockstar just dropped it. {s} Vice City looks unreal.\n")
    ok(not got, f"hype, not the angle: {s!r}", str(got))
STILL = ["Most creators don't just exaggerate - they make things up.",
         "Most GTA 6 videos are not just wrong, they are lying to you.",
         "Facts versus rumours: here's what Rockstar has actually shown."]
for s in STILL:
    got = lint(f"# T\n\n## SCRIPT\nRockstar just dropped it. {s} Vice City looks unreal.\n")
    ok(len(got) == 1 and got[0].strip() == s.strip(), f"...still named: {s!r}", str(got))

print("5. auto mode (the page's auto worker, Channel Autopilot): a refused line gets ONE rewrite - never an error on its own")
real_run, calls = _HL.run, []


def writer(*answers):
    """headless Claude's answers in order (the last one again after them)"""
    def run(prompt, *a_, **k_):
        calls.append(prompt)
        return answers[min(len(calls), len(answers)) - 1]
    return run


try:
    with contextlib.redirect_stdout(io.StringIO()):
        aq = G6.write("confirmed", "Vice City after dark")
    _HL.run = writer(answer(BODY, "Vice City After Dark"), answer(fixed, "Vice City After Dark"))
    n2 = len(SC.scripts())
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            sa, ea = SC.auto(aq["id"]), None
    except Exception as e:                                    # noqa: BLE001 - its error is the check
        sa, ea = None, e
    ra = SC._j(SC.D("requests", aq["id"] + ".json"))
    ok(sa and ea is None and ra.get("status") == "done" and len(SC.scripts()) == n2 + 1 and len(calls) == 2,
       f"the writer's answer with the member's line: one rewrite pass, then it saves ({ra.get('status')}: "
       f"{str(ra.get('detail'))[:120]}; {len(calls)} writer call(s))")
    ok("Most GTA 6 videos exaggerate from here on" in calls[-1] and "ONLY" in calls[-1] and "## SCRIPT" in calls[-1],
       "the rewrite pass hands the writer its answer and names the line to rewrite - only that line", calls[-1][:400])
    with contextlib.redirect_stdout(io.StringIO()):
        aq2 = G6.write("confirmed", "Vice City by night")
    calls.clear()
    _HL.run = writer(answer(BODY, "Vice City by Night"))
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            SC.auto(aq2["id"])
        eb = None
    except Exception as e:                                    # noqa: BLE001
        eb = e
    rb = SC._j(SC.D("requests", aq2["id"] + ".json"))
    ok(eb is not None and rb.get("status") == "error" and "ANGLE CHECK" in str(rb.get("detail")) and len(calls) == 2,
       f"a rewrite that keeps the angle: 'error' as before, after exactly one rewrite - never a loop ({rb.get('status')}, "
       f"{len(calls)} writer call(s))")
finally:
    _HL.run = real_run

print("6. (2026-11-15 review 2) more wordings of the angle, and the other script languages")
BAD2 = ["Let's fact-check the biggest GTA 6 rumours.",
        "Today I'm debunking ten GTA 6 rumours.",
        "Let's debunk the biggest GTA 6 myths.",
        "We've debunked twelve GTA 6 rumours.",
        "Ten GTA 6 rumours, debunked.",
        "Every claim in this video has been fact-checked.",
        "Every claim in this video was checked against Rockstar's own posts.",
        "Plenty of channels got the map size wrong.",
        "Most YouTubers got the release date wrong.",
        "Here is what other videos won't tell you.",
        "Clickbait channels will tell you the map is twice the size of Los Santos.",
        "Don't fall for the clickbait.",
        "Die meisten GTA-6-Videos übertreiben ab hier.",
        "Die meisten Videos sind völlig übertrieben.",
        "Die anderen Kanäle lügen.",
        "Die meisten Videos liegen hier falsch.",
        "Die meisten Videos übertreiben nicht nur, sie lügen.",
        "La plupart des YouTubers exagèrent à partir d'ici.",
        "La plupart des videos GTA 6 exagerent.",
        "Les autres chaînes ont tort.",
        "La mayoría de videos de GTA 6 exageran.",
        "Todos los youtubers exageran.",
        "Muchos canales no solo exageran: mienten.",
        "A maioria dos vídeos está errada.",
        "De meeste GTA 6-video's overdrijven vanaf hier.",
        "Veel YouTubers liegen.",
        "Andere kanalen zitten er helemaal naast.",
        "De meeste video's over GTA 6 overdrijven niet alleen, ze liegen."]
for s in BAD2:
    got = lint(f"# T\n\n## SCRIPT\nRockstar just dropped the trailer. {s} Vice City looks unreal.\n\n## BEATS\n- hook\n")
    ok(len(got) == 1 and got[0].strip() == s.strip(), f"named: {s!r}", str(got))
GOOD2 = ["Rockstar debunked that rumour itself in a single tweet.",          # (debunking by someone else is the story)
         "Fans are fact-checking every frame of the trailer.",               # (fans, never the narrator's frame)
         "And the rumours checked out: Vice City is back.",                  # ("checked out" = it came true)
         "Every shot in this video was captured in-engine by Rockstar.",     # (a shot is no claim)
         "Every claim in this video carries a label.",                       # (a fact-check moment: the HYPE CHECK counts it)
         "Most players got the heist timing wrong on their first try.",      # (players are no other videos)
         "Here's what most players don't know about the map.",
         "What other games won't let you do, Vice City does.",
         "Lucia sets the bait, Jason makes the grab.",
         "Clickbait works because curiosity is a gap in what you know.",   # (a video about clickbait itself)
         "Other streamers were lying in wait for the preload.",
         "Most streamers were lying low until Trailer 2 dropped.",
         "La plupart des créateurs ont perdu la tête devant le trailer 2 - et je n'exagère pas.",
         "La plupart des youtubeurs ont veillé toute la nuit, et ce n'est pas exagéré.",
         "Sans exagérer, c'est la plus grande carte que Rockstar ait jamais faite.",
         "Les autres vidéos de cette série couvrent la carte région par région.",
         "La plupart des joueurs vont se tromper lors de leur premier braquage.",
         "La mayoría de los youtubers se volvieron locos con el tráiler 2, y no exagero.",
         "Casi todos los creadores lloraron con el tráiler, sin exagerar.",
         "Todos los videos de esta serie recorren el mapa región por región.",
         "A maioria dos criadores ficou sem palavras com o trailer 2 - e não estou exagerando.",
         "Muitos vídeos do trailer viralizaram em poucas horas.",
         "Die meisten YouTuber waren nach Trailer 2 sprachlos - und das ist nicht übertrieben.",
         "Die meisten YouTuber haben die ganze Nacht durchgemacht, ich übertreibe nicht.",
         "Die meisten Spieler machen das beim ersten Überfall falsch.",
         "Andere Videos dieser Reihe zeigen die Karte Region für Region.",
         "Die meistgesehenen Videos der Woche drehen sich alle um Vice City.",
         "De meeste YouTubers gingen helemaal los op trailer 2, en ik overdrijf niet.",
         "De meeste kanalen lagen helemaal plat van trailer 2, en dat is niet overdreven.",
         "De meeste spelers doen dit fout bij hun eerste overval.",
         "Andere video's in deze serie behandelen de kaart regio voor regio.",
         "De meest bekeken video's van de week gaan allemaal over Vice City."]
for s in GOOD2:
    got = lint(f"# T\n\n## SCRIPT\nRockstar just dropped the trailer. {s} Vice City looks unreal.\n")
    ok(not got, f"passes: {s!r}", str(got))
for lang, line in (("German", "Die meisten GTA-6-Videos übertreiben ab hier."), ("Dutch", "De meeste GTA 6-video's overdrijven vanaf hier.")):
    with contextlib.redirect_stdout(io.StringIO()):
        lq = G6.write("confirmed", "Vice City, region by region", lang=lang)
    n3 = len(SC.scripts())
    sid, err, _ = save(lq, answer(BODY.replace("Most GTA 6 videos exaggerate from here on.", line)))
    ok(sid is None and "ANGLE CHECK" in err and line in err and len(SC.scripts()) == n3,
       f"a {lang} GTA 6 Farm script with the member's line spelled as a {lang} writer spells it is refused at save ({err[:120]!r})")

print("7. (2026-11-15 review 2) the idea lab: only the member's own words ask for a fact-check video")
LB.LAB_D = os.path.join(TMP, "gta6lab")                            # the lab's requests / ideas.json in TMP
EV = [{"ref": "v1", "id": "aaaaaaaaaaa", "title": "GTA 6 Rumours - TRUE or FALSE?", "channel": "Chan A", "views": 1_200_000,
       "when": "week", "fmt": "overanalyze"},
      {"ref": "v2", "id": "bbbbbbbbbbb", "title": "Every GTA 6 Map Leak Explained", "channel": "Chan B", "views": 450_000,
       "when": "week", "fmt": "map"}]


def lab(kind, answer_obj, **kv):
    """an idea lab request (no YouTube: its evidence set by hand), Claude's answer saved -> {title: card id}"""
    rq = LB._new(kind, lang="English", **kv)
    LB._set(rq["id"], evidence=EV, numbers={"q": "GTA 6", "verdict": "proven"}, status="running", by="console")
    p = os.path.join(TMP, rq["id"] + ".lab.answer.md")
    open(p, "w", encoding="utf-8").write("```json\n" + json.dumps(answer_obj) + "\n```\n")
    return {LB.card(i)["versions"][-1]["title"]: i for i in LB.save(rq["id"], p)}


def write_card(iid, title):
    with contextlib.redirect_stdout(io.StringIO()):
        w = LB.write_idea(iid)
    return w, SC.factcheck_asked(w["args"]), save(w, answer(BODY, title))


IDEA = {"idea": "Every night spot the trailers show.", "format": "overanalyze", "hook": "Rockstar just showed it.", "risk": "crowded",
        "evidence": ["v1"], "confidence": "medium"}
cards = lab("trend", {"ideas": [dict(IDEA, title="GTA 6 Rumours: Fact or Fiction?", why="v1 has 1.2M views this week"),
                                dict(IDEA, title="Every GTA 6 Map Rumour, Checked", why="v2 has 450K views", evidence=["v2"]),
                                dict(IDEA, title="Leonida's Wildlife, Region by Region",
                                     why="v1, a 'GTA 6 rumours that came true' style upload, has 1.2M views this week")]})
ok(sorted(cards) == ["Leonida's Wildlife, Region by Region"],
   "a trend idea Claude wrote with the angle ('Fact or Fiction?', 'Every Map Rumour, Checked') never becomes a card (the lab's RULES)",
   str(sorted(cards)))
iid = cards.get("Leonida's Wildlife, Region by Region")
w, asked, (sid, err, _) = write_card(iid, "Leonida's Wildlife") if iid else ({}, None, (None, "", ""))
ok(iid and asked is False and sid is None and "ANGLE CHECK" in err,
   f"a card whose WHY Claude wrote quotes a 'rumours that came true' upload never switches the angle check off (asked={asked}, "
   f"{err[:100]!r})")
cards = lab("check", {"idea": dict(IDEA, title="Vice City at Night: Fact or Fiction?", why="v1 has 1.2M views")},
            text="Vice City at night, every spot")
iid = cards.get("Vice City at Night: Fact or Fiction?")
w, asked, (sid, err, _) = write_card(iid, "Vice City at Night") if iid else ({}, None, (None, "", ""))
ok(iid and asked is False and sid is None and "ANGLE CHECK" in err,
   f"the member's own idea keeps its card, but a title Claude sharpened into 'Fact or Fiction?' is no ask (asked={asked}, {err[:100]!r})")
cards = lab("check", {"idea": dict(IDEA, title="Every GTA 6 Map Rumour, Checked", hook="Ten GTA 6 map rumours, debunked.",
                                   why="v2 has 450K views", evidence=["v2"])},
            text="Fact check: every GTA 6 map rumour, one by one")
iid = cards.get("Every GTA 6 Map Rumour, Checked")
w, asked, (sid, err, _) = write_card(iid, "Every GTA 6 Map Rumour, Checked") if iid else ({}, None, (None, "", ""))
ok(iid and LB.card(iid)["versions"][-1]["hook"] == "Ten GTA 6 map rumours, debunked." and asked is True
   and "Fact check: every GTA 6 map rumour, one by one" in w["args"]["notes"] and sid and not err,
   f"the member's own words asked for a fact-check video: its card keeps its opening line, the request carries their words and its "
   f"script keeps its angle (asked={asked}, {err[:100]!r})")
cards = lab("trend", {"ideas": [dict(IDEA, title="Every GTA 6 Map Rumour, Debunked", why="v2 has 450K views", evidence=["v2"])]},
            angle="debunk the biggest GTA 6 map rumours")
iid = cards.get("Every GTA 6 Map Rumour, Debunked")
w, asked, (sid, err, _) = write_card(iid, "Every GTA 6 Map Rumour, Debunked") if iid else ({}, None, (None, "", ""))
ok(iid and asked is True and sid and not err,
   f"...and so did the member's own wish for trend ideas ('debunk the biggest GTA 6 map rumours'): the card stays, its script keeps "
   f"its angle (asked={asked}, {err[:100]!r})")

print("8. (2026-11-15 review 3) a double negative still accuses; clickbait as the subject saves; a story's lie is no angle")
# (review 2's checker: the hype fix took "not / never / n't + 2 words" out before the grade - "can't stop exaggerating" passed;
# "clickbait thumbnails / titles" refused a YouTube-growth script's honest lines; a lie word up to 60 characters after "videos"
# refused "Viele Videos zeigen, wie Lucia im Trailer lügt")
BAD3 = ["Other channels can't stop exaggerating.",
        "Most GTA 6 videos never stop overhyping every trailer.",
        "These YouTubers won't stop lying to you.",
        "Most creators can't help exaggerating the map size.",
        "Most GTA 6 channels never fail to exaggerate.",
        "Clickbait thumbnails promise you a map twice the size of Los Santos.",
        "Viele Kanäle können nicht aufhören zu übertreiben.",
        "Andere Kanäle lügen dich an.",
        "Die meisten Videos über GTA 6 lügen.",
        "Les autres chaînes vous mentent.",
        "Muchos canales te mienten.",
        "Muitos canais mentem para você.",
        "Veel kanalen kunnen niet stoppen met overdrijven.",
        "Andere kanalen hebben gelogen over de kaart."]
for s in BAD3:
    got = lint(f"# T\n\n## SCRIPT\nRockstar just dropped the trailer. {s} Vice City looks unreal.\n\n## BEATS\n- hook\n")
    ok(len(got) == 1 and got[0].strip() == s.strip(), f"named: {s!r}", str(got))
GOOD3 = ["Clickbait thumbnails get more clicks, but they hurt retention.",
         "Clickbait titles work because curiosity is a powerful emotion.",
         "Clickbait titles promise more than the video delivers.",
         "Rockstar's trailers never stop surprising us - and that is not overstated.",
         "Many videos show how Jason lies to the police.",
         "Viele Videos zeigen, wie Lucia im Trailer lügt.",
         "Die meisten Videos von Rockstar zeigen, wie Jason die Polizei belügt.",
         "Viele Videos zeigen Lucias Lügen.",
         "Muchos videos de Rockstar muestran las mentiras de Lucía.",
         "Muitos vídeos da Rockstar mostram as mentiras de Lucia.",
         "Beaucoup de vidéos de Rockstar parlent des mensonges de Jason.",
         "La plupart des vidéos de Rockstar montrent Lucia qui ment à la police.",
         "Veel video's laten zien hoe Jason tegen de politie liegt.",
         "De meeste video's van Rockstar tonen hoe Lucia loog over de overval."]
for s in GOOD3:
    got = lint(f"# T\n\n## SCRIPT\nRockstar just dropped the trailer. {s} Vice City looks unreal.\n")
    ok(not got, f"passes: {s!r}", str(got))


def saved(rq, line):
    """the real save of `rq` with `line` in its narration -> (saved?, the refusal)"""
    sid_, err_, _ = save(rq, answer(BODY.replace("Most GTA 6 videos exaggerate from here on.", line)))
    return bool(sid_) and not err_, err_


with contextlib.redirect_stdout(io.StringIO()):
    gq = G6.write("confirmed", "Vice City, region by region")
r1 = saved(gq, "Other channels can't stop exaggerating.")
ok(r1[0] is False and "ANGLE CHECK" in r1[1] and "can't stop exaggerating" in r1[1],
   f"save refuses a GTA 6 script with 'Other channels can't stop exaggerating.' - a double negative is no denial ({r1[1][:110]!r})")
with contextlib.redirect_stdout(io.StringIO()):
    nq = SC.new("write", topic="How YouTube thumbnails win clicks", minutes="8")
niche = [saved(nq, s) for s in GOOD3[:3]]
cb = saved(gq, "Clickbait channels will tell you the map is twice the size of Los Santos.")
ok(not SC.factcheck_asked(nq["args"]) and all(x[0] for x in niche) and cb[0] is False and "ANGLE CHECK" in cb[1],
   "a YouTube-growth script whose subject is clickbait saves its honest lines ('Clickbait thumbnails get more clicks, but they hurt "
   "retention', 'Clickbait titles work because...'); a GTA 6 script's 'Clickbait channels will tell you ...' is still refused",
   str(niche + [cb]))
for lang, story, accuse in (("German", "Viele Videos zeigen, wie Lucia im Trailer lügt.", "Die anderen Kanäle lügen."),
                            ("Dutch", "Veel video's laten zien hoe Jason tegen de politie liegt.", "Veel YouTubers liegen.")):
    with contextlib.redirect_stdout(io.StringIO()):
        lq = G6.write("confirmed", "Vice City, region by region", lang=lang)
    st, ac = saved(lq, story), saved(lq, accuse)
    ok(st[0] and ac[0] is False and "ANGLE CHECK" in ac[1],
       f"a {lang} GTA 6 script: a story's lie near 'videos' saves ({story!r}: {st[1][:80]!r}); the channels' own lie is refused "
       f"({accuse!r}: {ac[1][:80]!r})")

print("9. (2026-11-16 review 4) the angle's common siblings; every other niche's own story and a clickbait explainer's lines save")
# (review 3's lens: "Most GTA 6 videos have it all wrong", "Contrary to what many videos claim ...", "Hype versus reality", "Ignore
# the clickbait", "Time to debunk ..." saved a GTA 6 script; an FTX documentary's "Some influencers spread misinformation ..." and a
# clickbait explainer's "Clickbait thumbnails promise you ..." were refused in every niche)
BAD4 = ["Most GTA 6 videos have it all wrong.",
        "Most videos have this completely wrong.",
        "Contrary to what many videos claim, the map is not twice the size of Los Santos.",
        "Despite what most videos say, the map is not twice the size of Los Santos.",
        "You've probably seen videos claiming the map is twice as big.",
        "Some videos claim the map is twice the size of Los Santos - it isn't.",
        "Hype versus reality: here is what Rockstar showed.",
        "Let's separate the hype from reality.",
        "Let's separate rumour from fact.",
        "Ignore the clickbait - here is what Rockstar actually showed.",
        "Forget the clickbait, this is what's really in the trailer.",
        "Skip the clickbait: here is what Rockstar confirmed.",
        "Time to debunk the biggest GTA 6 myths.",
        "De meeste video's zitten ernaast.",
        "La plupart des youtubeurs ont tout faux sur la carte.",
        "Muchos videos dicen que el mapa es el doble de grande, pero es falso.",
        "Viele Videos behaupten, die Karte sei doppelt so groß - das stimmt nicht.",
        "Muitos vídeos dizem que o mapa é duas vezes maior, mas é mentira."]
for s in BAD4:
    got = lint(f"# T\n\n## SCRIPT\nRockstar just dropped the trailer. {s} Vice City looks unreal.\n\n## BEATS\n- hook\n")
    ok(len(got) == 1 and got[0].strip() == s.strip(), f"named: {s!r}", str(got))
got = lint("# T\n\n## SCRIPT\nRockstar just dropped the trailer. Hype vs. reality: the GTA 6 map. Vice City looks unreal.\n")
ok(len(got) == 1 and "reality: the GTA 6 map" in got[0], f"named as one line: 'Hype vs. reality: the GTA 6 map.' ({got})")
got = lint("# GTA 6: Hype vs Reality\nTITLES: A | B | C\n\n## SCRIPT\nRockstar just dropped the trailer. Vice City looks unreal.\n")
ok(got == ["# GTA 6: Hype vs Reality"], f"named: the title '# GTA 6: Hype vs Reality' ({got})")
GOOD4 = ["Most players have it all wrong on their first heist.",
         "Most videos have it all: cars, beaches and neon.",
         "Despite what the trailer shows, Lucia is not the villain.",
         "Contrary to what most fans think, Jason is the driver.",
         "I've seen videos of the chase - it's wild.",
         "Many videos say the trailer is in-engine, and it is.",
         "Some creators say Lucia is the villain - it isn't that simple.",
         "Reality from the rumours? This time they match.",
         "Time to explore the Keys.",
         "Skip the intro and jump to the map.",
         "It's time to bust out the speedboat.",
         "Muchos videos dicen que el mapa es enorme.",
         "Viele Videos behaupten, die Karte sei riesig.",
         "De meeste video's zitten vol met Vice City."]
for s in GOOD4:
    got = lint(f"# T\n\n## SCRIPT\nRockstar just dropped the trailer. {s} Vice City looks unreal.\n")
    ok(not got, f"passes: {s!r}", str(got))
with contextlib.redirect_stdout(io.StringIO()):
    gq4 = G6.write("confirmed", "Vice City, region by region")
    nq4 = G6.write("confirmed", "Vice City, region by region", lang="Dutch")
r4 = [(s, saved(gq4, s)) for s in BAD4[:13]] + [(BAD4[13], saved(nq4, BAD4[13]))]
ok(all(x[0] is False and "ANGLE CHECK" in x[1] for _, x in r4),
   "save refuses a GTA 6 script (English / Dutch) with each of those lines", str([(s, x[1][:60]) for s, x in r4 if x[0] is not False]))


def saved_in(rq, body, line):
    """the real save of `rq` with `body` ({X} = `line`) -> (saved?, the refusal)"""
    sid_, err_, _ = save(rq, answer(body.replace("{X}", line)))
    return bool(sid_) and not err_, err_


with contextlib.redirect_stdout(io.StringIO()):
    ftx = SC.new("write", topic="The FTX collapse: how a crypto empire fell in a week", minutes="12")
    grow = SC.new("write", topic="Why clickbait works - and why it kills your channel", minutes="8")
    ctr = SC.new("counter", url="https://www.youtube.com/watch?v=aaaaaaaaaaa", topic="The FTX collapse", minutes="12")
FTXB = "FTX raised billions in two years. {X} Then the money was gone, almost overnight."
GROWB = "Every creator wants the click. {X} Retention tells the real story."
STORY = ["Some influencers spread misinformation about the exchange right up to the end.",
         "Most crypto influencers lied about being paid to promote it.",
         "Many influencers were paid to hype it up, and most of them never said so.",
         "Many news outlets got the story wrong for the first few hours."]
CB = ["Clickbait thumbnails promise you a payoff the video never delivers.", "Clickbait titles want you to click before you think.",
      "Forget the clickbait: write a title your video can keep."]
sv = [(s, saved_in(ftx, FTXB, s)) for s in STORY] + [(s, saved_in(grow, GROWB, s)) for s in CB]
ok(not any(SC.factcheck_asked(q["args"]) for q in (ftx, grow)) and all(x[0] for _, x in sv),
   "a crypto documentary saves its story about influencers and news outlets; a clickbait explainer saves 'Clickbait thumbnails "
   "promise you ...' and 'Forget the clickbait: ...'", str([(s, x[1][:70]) for s, x in sv if not x[0]]))
still = saved_in(ftx, FTXB, "Most crypto videos exaggerated the collapse.")
gin = saved_in(gq4, BODY.replace("Most GTA 6 videos exaggerate from here on.", "{X}"), "Some influencers spread misinformation about the map.")
cin = saved_in(ctr, FTXB, STORY[1])
ok(still[0] is False and "ANGLE CHECK" in still[1] and gin[0] is False and "ANGLE CHECK" in gin[1]
   and cin[0] is False and "ANGLE CHECK" in cin[1],
   "...other videos still never: 'Most crypto videos exaggerated the collapse' is refused there; a GTA 6 script and a counter "
   "still refuse the influencers' line", str([still[1][:60], gin[1][:60], cin[1][:60]]))
gsid = [x for x in SC.scripts() if (x.get("catalog") or "").startswith("gta6:")]
with contextlib.redirect_stdout(io.StringIO()):
    tw = SC.new("tweak", script=gsid[0]["id"], notes="tighter hook") if gsid else None
tws = saved_in(tw, BODY.replace("Most GTA 6 videos exaggerate from here on.", "{X}"), STORY[0]) if tw else (None, "no GTA script")
ok(tw and tws[0] is False and "ANGLE CHECK" in tws[1],
   f"...and so does a tweak of a GTA 6 script (the script it starts from decides) ({tws[1][:80]!r})")
with contextlib.redirect_stdout(io.StringIO()):
    own6 = SC.new("write", topic="GTA 6: how big is the map really", minutes="10")
o6 = saved_in(own6, BODY.replace("Most GTA 6 videos exaggerate from here on.", "{X}"), STORY[0].replace("the exchange", "the map"))
ok(o6[0] is False and "ANGLE CHECK" in o6[1],
   f"...and a script about GTA 6 in the member's own catalogue (its topic decides) ({o6[1][:80]!r})")
NEWSCH = ["Many websites spread misinformation about the vaccine.", "Some articles exaggerated the death toll at the time.",
          "Most news channels exaggerated the death toll at the time.",
          "La mayoría de los canales de noticias exageraron la cifra de muertos.",
          "Viele Nachrichtenkanäle haben die Zahl der Toten damals übertrieben.",
          "A maioria dos canais de notícias exagerou o número de mortos.",
          "La plupart des chaînes d'info ont exagéré le bilan à l'époque.",
          "Veel nieuwszenders en kanalen overdreven het dodental destijds."]


def lint_core(md):
    """every other script's reading (angle_lines(md, False)); an angle check with one reading only: that one"""
    try:
        return SC.angle_lines(md, False)
    except TypeError:
        return SC.angle_lines(md)


cw = [(s, lint_core(f"# T\n\n## SCRIPT\nThe flood came at night. {s} The town rebuilt.\n"),
       lint(f"# T\n\n## SCRIPT\nThe flood came at night. {s} The town rebuilt.\n")) for s in NEWSCH]
ok(all(not c and w for _, c, w in cw),
   "every other niche reads news outlets / channels, websites and articles as its story in each script language; a GTA 6 "
   "script still names them", str([(s, bool(c), bool(w)) for s, c, w in cw if c or not w]))
p4 = os.path.join(TMP, ftx["id"] + ".answer.md")
open(p4, "w", encoding="utf-8").write(answer(FTXB.replace("{X}", STORY[0])))
sc4 = subprocess.run([sys.executable, "-m", "studio.scripter", "storycheck", p4], cwd=ROOT, env=env, capture_output=True, text=True,
                     encoding="utf-8", errors="replace", timeout=300)
ok(sc4.returncode == 0 and "ANGLE CHECK" not in sc4.stdout and "story check" in sc4.stdout.lower(),
   "storycheck reads the crypto documentary's answer as save does: no ANGLE CHECK", (sc4.stdout + sc4.stderr)[-500:])
shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)")
