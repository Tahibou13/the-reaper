"""The music bed reads the TOPIC (studio/sounddesign.py _topic / _bed_mood / _pick_music, used by `auto` and the split brief) - pure
Python, no network, no audio: the library is a temp INDEX.json with the real pieces' feels (empty placeholder files), the download
is a stub, the SFX parts of the split brief are stubbed.

  .venv\\Scripts\\python.exe tools\\music_mood_selftest.py        -> "ALL OK (N checks)" or the failed checks (exit 1)

What it checks (2026-11-07: "Master Disorder" - Dark, Grooving, Intense - was picked for a jet crash in which nine people died, and
the same file for a calm GTA guide):
1. the topic, word by word: deaths / a crash / a disaster = tragedy (counted per 1,000 words: a long life story's two deaths are
   none); a GTA guide's "kill" / "dead" / "crash" are gameplay (a guide); "skill", "warehouse", "winter", "diesel" never read as
   kill / war / win / dies; a market crash is serious, never a tragedy;
2. a tragedy gets a somber / mysterious / dark-ambient bed ("Dark, Mysterious, Somber"), NEVER a grooving / bouncy / upbeat / bright
   feel - also when that is all the library has: then NO bed, said; the one download tried keeps the same filter; why is printed;
3. the calm guide gets a calm bed, never the dark grooving one;
4. member rules still win: a named mood picks by THEIR words (no topic filter), "no music" = no bed, rules about music with no mood =
   no automatic bed (the console picks);
5. the split brief (_ranges): the same pick for every designer; an older pick with a forbidden feel ("Master Disorder" for the crash)
   is not kept on a re-brief; the console's own --music pick is (with a warning); the one-designer brief names the mood;
6. the older moods for other topics stay (money -> upbeat bright, a plain story -> mystery curious, sport -> driving sport);
7. (2026-11-23, Reaper Intelligence Phase 1) the member's remembered taste (studio.taste, a temp one): its sound lines join the
   rules only when the rules say nothing about the music (the rules' mood always wins), its mood then picks the bed by their words,
   a "no music" taste = no bed, a sub-project hears its request's taste; the taste off or a broken taste file = the rules as written.
   The judge's fix 2: a sound-effects line joins only when the rules name no sound effects (rules asking for whooshes / pops /
   effects keep them: auto's no_whoosh / no_pop / no_sfx never fire), the taste's mood is never read as the rules' (_rules_music:
   the request's own rules) and goes through the topic's filter: "always upbeat happy music" never beds a crash (somber), "calm
   piano music" still does - and with rules about the sound effects only ("No whooshes. No pops.") too, in the split brief and in
   auto; "calm piano music" is no "no music" there (the "no music" checks read whole words: \bno - "pia-no music" set no bed).
"""
import contextlib, io, json, os, re, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import sounddesign as SD                               # noqa: E402

N, BAD = [0], []


def ok(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what)
        print("FAIL", what)


def out_of(fn, *a, **k):
    """(result, stdout) of a call"""
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        r = fn(*a, **k)
    return r, b.getvalue()


TMP = tempfile.mkdtemp(prefix="music_mood_selftest_")
os.environ["YTA_TASTE_DIR"] = os.path.join(TMP, "taste")          # (2026-11-23) member_rules hears the member's taste (studio.taste):
os.environ.pop("YTA_TASTE", None)                                  # a temp, empty one - never this PC's own lines
PROJ = os.path.join(TMP, "projects")
SD.MUSIC = os.path.join(TMP, "music_web")
SD.P = lambda slug, *a: os.path.join(PROJ, SD._proj(slug), *a)
DOWN = []                                                          # every download asked for: (mood, n, avoid) - never a real one
SD.music = lambda mood, n=3, avoid=None: DOWN.append((mood, n, avoid)) or []
REAL = {   # the feels of the pieces on the owner's PC (library/music_web/INDEX.json, 2026-11-08)
    "Master Disorder.mp3": ("Dark, Grooving, Intense", "00:03:57"), "SCP-x6x.mp3": ("Dark, Mysterious, Somber", "00:03:30"),
    "SCP-x7x.mp3": ("Dark, Mysterious", "00:02:42"), "Volatile Reaction.mp3": ("Action, Aggressive, Dark, Intense", "00:02:45"),
    "Feral Angel Waltz .mp3": ("Grooving, Intense, Somber", "00:05:32"), "Division.mp3": ("Dark, Driving, Intense", "00:01:06"),
    "Pleasant Porridge.mp3": ("Calming, Grooving, Relaxed", "00:02:51"), "Lobby Time.mp3": ("Calming, Grooving, Relaxed", "00:03:13"),
    "Got Funk.mp3": ("Bouncy, Bright, Driving, Grooving", "00:04:41"), "Merry Go - Distressed.mp3": ("Bouncy, Bright, Humorous", "00:02:00"),
    "Realizer.mp3": ("Grooving, Bright, Driving", "00:05:10"), "Stay the Course.mp3": ("Suspenseful, Dark, Calming", "00:04:32"),
    "The Path of the Goblin King.mp3": ("Mysterious, Relaxed", "00:03:26"), "Strength of the Titans.mp3": ("Epic, Driving, Action", "00:01:02"),
    "Mining by Moonlight.mp3": ("Bouncy, Bright, Grooving, Relaxed", "00:03:24")}


def library(names):
    """the temp music library: these pieces only (an INDEX.json + empty files - the pick reads the feels and that the file is there)"""
    shutil.rmtree(SD.MUSIC, ignore_errors=True)
    os.makedirs(SD.MUSIC)
    idx = {}
    for f in names:
        open(os.path.join(SD.MUSIC, f), "wb").close()
        idx[f] = {"title": f[:-4].strip(), "feel": REAL[f][0], "length": REAL[f][1], "credit": "test"}
    json.dump(idx, open(os.path.join(SD.MUSIC, "INDEX.json"), "w", encoding="utf-8"), indent=1)


def feel(f):
    return REAL.get(f or "", ("", ""))[0]


NEVER = re.compile(r"grooving|bouncy|upbeat|bright", re.I)
CRASH = ("A little over one minute. That is how long it took a Learjet 60 to fall from 35,000 feet. Nine people were on board. "
         "All nine died. The crash site was spread over four miles. The victims were a family on a trip and two pilots. "
         "The NTSB has not named a cause of the accident. ") * 3
GTA = ("Here is the thing most players will get wrong in their first hour of GTA 6. Chapter 1, the basics. The game launches on "
       "November 19th on PlayStation 5. Chapter 2, the story. Lucia and Jason rob stores, and if you crash a car or get killed you "
       "respawn at the hospital. Dead drops unlock new missions. Chapter 3, the map. Rockstar splits Leonida into six areas. "
       "Chapter 4, how it plays: skill trees, warehouses and a wanted level. Chapter 7, your day one plan. The game rewards players "
       "who explore. Players who kill everyone get the police on them.")
library(REAL)

# ---------------------------------------------------------------- 1. the topic
print("1. the topic, word by word")
ok(SD._topic(CRASH)[0] == "tragedy", f"a crash in which nine people died = tragedy ({SD._topic(CRASH)[1]})")
ok(SD._topic(GTA)[0] == "guide" and "gameplay" in SD._topic(GTA)[1],
   f"a GTA guide (kill / dead / crash in the game) = a guide, its violence gameplay ({SD._topic(GTA)[1]})")
ok(SD._topic("He learned a new skill in the warehouse that winter, then drove the diesel truck home.")[0] == "",
   "'skill', 'warehouse', 'winter', 'diesel' are no kill / war / win / dies (the old pick read them so)")
ok(SD._topic("The war killed millions. Soldiers died in the mud of the Somme, and the dead were never found.")[0] == "tragedy"
   and SD._topic("The cartel ran a crime network across the border. The murder rate doubled, and the war on drugs began.")[0] == "serious",
   "a war's deaths = tragedy; a crime story without deaths = serious")
ok(SD._topic("The stock market crash wiped out billions. After the crash, banks failed.")[0] == "serious",
   "a market crash (no deaths) is serious, never a tragedy")
SAD = "His grandfather died in a car crash. An accident at work, his coach said; the coach died years later in another accident."
LIFE = "Michael grew up in London and trained every day at the academy. " * 300 + SAD
ok(SD._topic(SAD)[0] == "tragedy" and SD._topic(LIFE)[0] != "tragedy",
   f"counted per 1,000 words: those deaths ARE the story of a short ({SD._topic(SAD)[0]}), not of a 3,300-word life story "
   f"({SD._topic(LIFE)[0]})")
CARS = ("The first car bodies were built by hand from ash wood and steel. By 1930 the steel bodies of these cars were stamped in one "
        "piece, and the bodies of the luxury models were still finished by coachbuilders. Celestial bodies, governing bodies and "
        "student bodies have nothing to do with it. ") * 4
ok(SD._topic(CARS)[0] != "tragedy" and not SD.DEATHW.search(CARS.lower()),
   f"'bodies' alone is no death word: car / steel / celestial / governing / student bodies are no tragedy (2026-11-08 review; "
   f"{SD._topic(CARS)})")
FOUND = ("Divers recovered the bodies of the nine passengers two days later. The bodies were identified by the coroner. "
         "Their families held a funeral on Friday.")
ok(len(SD.DEATHW.findall(FOUND.lower())) >= 3 and SD._topic(FOUND)[0] == "tragedy",
   f"  ... but bodies recovered / identified / of the passengers still are ({SD.DEATHW.findall(FOUND.lower())}, "
   f"{SD._topic(FOUND)[0]})")

# ---------------------------------------------------------------- 2. a tragedy's bed
print("2. a tragedy: somber, never grooving / bouncy / upbeat / bright")
mood, why, avoid = SD._bed_mood(CRASH.lower())
ok(mood == "somber mysterious dark" and all(re.search(rf"\b{x}\b", avoid) for x in ("grooving", "bouncy", "upbeat", "bright")),
   f"the mood: '{mood}', and the feels it never gets")
f, txt = out_of(SD._pick_music, mood, 1418, avoid, why)
ok(f == "SCP-x6x.mp3" and "SCP-x6x.mp3 (Dark, Mysterious, Somber)" in txt and "deaths" in txt,
   f"the crash gets SCP-x6x (Dark, Mysterious, Somber) - never Master Disorder - and says why ({txt.strip()[:150]})")
library([x for x in REAL if not x.startswith("SCP")])
f, txt = out_of(SD._pick_music, mood, 1418, avoid, why)
ok(f and not NEVER.search(feel(f)) and f not in ("Master Disorder.mp3", "Feral Angel Waltz .mp3"),
   f"  ... without the SCP pieces: another dark / mysterious one ({f}: {feel(f)}), never a grooving one")
library(["Master Disorder.mp3", "Got Funk.mp3", "Realizer.mp3", "Merry Go - Distressed.mp3", "Feral Angel Waltz .mp3"])
DOWN.clear()
f, txt = out_of(SD._pick_music, mood, 1418, avoid, why)
ok(f is None and "NO bed" in txt and "never gets" in txt, f"only grooving / bright pieces on this PC: NO bed, and it says so ({txt.strip()[:160]})")
ok(DOWN and DOWN[0][0] == mood and DOWN[0][2] == avoid, "  ... after ONE download try of the somber mood with the same feel filter")
library([])
f, txt = out_of(SD._pick_music, mood, 1418, avoid, why)
ok(f is None and "NO bed" in txt, "an empty library (and no download): NO bed - never 'any piece'")
library(REAL)

# ---------------------------------------------------------------- 3. the calm guide
print("3. a calm guide")
mood, why, avoid = SD._bed_mood(GTA.lower())
f, txt = out_of(SD._pick_music, mood, 1622, avoid, why)
ok(mood == "calm relaxed curious" and f in ("Pleasant Porridge.mp3", "Lobby Time.mp3") and "guide" in txt,
   f"the GTA guide gets a calm bed ({f}: {feel(f)}), never Master Disorder / Volatile Reaction")

# ---------------------------------------------------------------- 4. member rules win
print("4. the member's rules win")
rm = SD._rules_music("Background music: bouncy and bright only - nothing dark or tense.")
mood, why, avoid = SD._bed_mood(CRASH.lower(), rm)
f, txt = out_of(SD._pick_music, mood, 1418, avoid, why)
ok(rm == "bouncy bright" and mood == rm and avoid is None and f and NEVER.search(feel(f)) and "the member's rules" in txt,
   f"a named mood ('{rm}') picks by THEIR words, even on the crash ({f}: {feel(f)})")
ok(SD._rules_music("Grooving, calming music please.") == "grooving calming", "  ... the library's own feel words are understood in rules")
mood, why, avoid = SD._bed_mood(CRASH.lower(), "upbeat happy")
f, txt = out_of(SD._pick_music, mood, 1418, avoid, why)
ok(f is None and "NO bed" in txt and "member's rules" in txt,
   "  ... a named mood no piece here has (and no download): NO bed, said - never an arbitrary piece against their words")
ok(SD._bed_mood(CRASH.lower(), "", None)[0] == "somber mysterious dark", "  ... rules that name no mood: the topic decides auto's bed")
ok(SD._bed_mood(CRASH.lower(), None, {"mood": "funky"})[0] == "funky", "  ... a stream clip style's own bed mood stays its own")


# ---------------------------------------------------------------- 5. the split brief
print("5. the split brief (_ranges)")
SD._pick_family = lambda *a, **k: "cc0"                            # (the SFX side is not this test's: no library sounds measured)
SD._range_text = lambda *a, **k: ""


def words_of(text, step=0.45):
    out, t = [], 0.3
    for w in text.split():
        out.append({"w": w, "s": round(t, 2), "e": round(t + 0.3, 2)}); t += step
    return out


def ranges(slug, text, rules="", music_=None, old=None):
    os.makedirs(SD.SD(slug), exist_ok=True)
    if old is not None:
        json.dump(old, open(SD.SD(slug, "ranges.json"), "w", encoding="utf-8"))
    W = words_of(text)
    R, txt = out_of(SD._ranges, slug, 2, W[-1]["e"] + 1, "long-form", W, [], [], [], rules, None, music_)
    return R, txt


LONG_CRASH, LONG_GTA = CRASH * 6, GTA * 4
R, txt = ranges("crash", LONG_CRASH)
ok((R.get("music") or {}).get("file") == "SCP-x6x.mp3" and R["music"]["mood"] == "somber mysterious dark" and "SCP-x6x" in txt,
   "ONE somber bed for every designer of the crash video, said")
R, txt = ranges("crash", LONG_CRASH, old=dict(R, music={"file": "Master Disorder.mp3", "db": -23, "from": 0, "to": 600, "mood": "dark tense"}))
ok(R["music"]["file"] == "SCP-x6x.mp3", "a re-brief never keeps an older 'Master Disorder' pick for the crash (a feel this topic never gets)")
R, txt = ranges("crash", LONG_CRASH, music_="Master Disorder.mp3")
ok(R["music"]["file"] == "Master Disorder.mp3" and R["music"].get("by") == "console" and "WARNING" in txt,
   "the console's own --music pick stays - with a warning about its feel")
R, txt = ranges("crash", LONG_CRASH, old=R)
ok(R["music"]["file"] == "Master Disorder.mp3" and "console's own pick" in txt, "  ... and a later automatic re-brief keeps that hand pick")
R, txt = ranges("crash_nomusic", LONG_CRASH, rules="No music (sound effects only).")
ok(R.get("music") is None, "the member's 'No music' rule: no bed (Papa Tahibou TALL's rule on the Learjet video)")
R, txt = ranges("crash_happy", LONG_CRASH, rules="Background music: upbeat and bright only.")
ok(R["music"] and NEVER.search(feel(R["music"]["file"])) and R["music"]["mood"] == "upbeat bright", "a named mood in the rules wins there too")
R, txt = ranges("crash_quiet", LONG_CRASH, rules="Keep the background music quiet.")
ok(R.get("music") is None and "WARNING" in txt, "rules about the music with no mood: no automatic bed, the console is told to pick")
R, txt = ranges("gta", LONG_GTA, old={"music": {"file": "Master Disorder.mp3", "mood": "dark tense"}})
ok(R["music"]["file"] in ("Pleasant Porridge.mp3", "Lobby Time.mp3"), f"the GTA guide's re-brief: a calm bed ({R['music']['file']}), "
                                                                       "not the earlier dark one")
library(["Master Disorder.mp3", "Got Funk.mp3"])
R, txt = ranges("crash_none", LONG_CRASH)
ok(R.get("music") is None and "NO bed" in txt, "no fitting piece on this PC: the designers get no bed, and it says so")
library(REAL)
# the one-designer brief tells the designer the topic's mood (it runs the music command itself)
SD.items = lambda slug, video=None: ([], [], "long-form")
SD.timeline = lambda slug, video=None: ([], [])
SD.catalog = lambda *a, **k: ""
SD.ranges_for = lambda *a, **k: 1
os.makedirs(SD.P("one"), exist_ok=True)
json.dump({"words": words_of(CRASH)}, open(SD.P("one", "words.json"), "w", encoding="utf-8"))
out_of(SD.brief, "one", None, quiet=False, sfx=True, ranges=1)
b = open(SD.SD("one", "brief.md"), encoding="utf-8").read()
ok('music "somber mysterious dark"' in b and "never grooving" in b, "the one-designer brief names this video's mood and its never-list")

# ---------------------------------------------------------------- 5b. an older bed without "by" (2026-11-08 review, F5)
print("5b. a bed picked before the 'by' mark stays unless its feel is forbidden; an automatic one follows the topic")
FRIGATE = "The frigate left port that winter with the convoy. The crew watched the ice for days. " * 40
R, txt = ranges("frigate_old", FRIGATE, old={"music": {"file": "Got Funk.mp3", "db": -23, "from": 0, "to": 300, "mood": "upbeat bright"}})
ok(R["music"]["file"] == "Got Funk.mp3" and "kept from the earlier brief" in txt and "by" not in R["music"],
   "an older brief's bed (a console --music pick then: 'mood', no 'by') is kept - its feel is not forbidden for this topic")
R, txt = ranges("frigate_auto", FRIGATE, old={"music": {"file": "Got Funk.mp3", "db": -23, "from": 0, "to": 300, "mood": "upbeat bright",
                                                         "by": "auto"}})
ok(R["music"]["file"] != "Got Funk.mp3" and R["music"]["by"] == "auto" and R["music"]["mood"] == "mystery curious",
   f"an automatic pick of another topic decision is picked again ({R['music']['file']}), marked by: auto")
R, txt = ranges("crash_old", LONG_CRASH, old={"music": {"file": "Master Disorder.mp3", "db": -23, "from": 0, "to": 300, "mood": "x"}})
ok(R["music"]["file"] != "Master Disorder.mp3", "...an older bed whose feel this topic forbids still goes (Master Disorder, the crash)")

# ---------------------------------------------------------------- 5c. sports tragedies are no video game (F1), guide words (F3)
print("5c. a sports tragedy is no game; 'how to' / 'chapter' / 'tips' alone make no guide")
CHAPE = ("On the 28th of November 2016, LaMia Flight 2933 crashed in the mountains near Medellin. On board were the Chapecoense "
         "players, flying to the biggest game in the club's history, the final of the Copa Sudamericana. Seventy-one people died. "
         "Nineteen of the players were killed. The players had won every game on the way; their games had made the town proud. The "
         "club was given the trophy, and the trophy was carried through the stadium. The final game was never played, and every "
         "game since has begun with a minute of silence.")
KOBE = ("On January 26, 2020, a helicopter carrying Kobe Bryant crashed into the hills of Calabasas. All nine died, his daughter "
        "Gianna among them. He had played twenty seasons and thousands of games for one team. The players, the game, the team: "
        "every game that week began in silence, and players wrote his number on their shoes.")
HILLS = ("At Hillsborough in 1989, ninety-seven fans died in a crush on the terraces before the game. The players left the pitch and "
         "the game was abandoned. The players, the game, the families: the victims were finally cleared.")
for name, text, want in (("Chapecoense", CHAPE, "tragedy"), ("Kobe Bryant", KOBE, "serious"), ("Hillsborough", HILLS, "serious")):
    k_, why_ = SD._topic(text)
    mood_, w2, av_ = SD._bed_mood(text.lower())
    f_, _ = out_of(SD._pick_music, mood_, 600, av_, w2)
    ok(k_ == want and av_ and re.search(r"\bgrooving\b", av_) and f_ and not NEVER.search(feel(f_))
       and (want != "tragedy" or not re.search(r"driving|action", feel(f_), re.I)),
       f"{name}: '{k_}' ({why_}) - its bed {f_} ({feel(f_)}), never a grooving / bright one (before: read as a video game: "
       f"'action' / 'driving sport', no filter)")
ok(SD._topic(GTA)[0] == "guide", "the GTA guide is still a game's guide (gta, playstation, respawn, rockstar)")
BEAR = "The bear attacked the camp at night and killed a hiker. The others ran for the trees and fought it off with fire."
mood_, why_, av_ = SD._bed_mood(BEAR.lower())
ok(SD._topic(BEAR)[0] == "action" and av_ == SD.LIGHT and "people die in it" in why_,
   f"an action story where someone dies keeps its tense bed but never a light one ({why_})")
SURV = ("They had to work out how to find water, how to stay warm and how to signal the helicopters. On the fourth night a bear came "
        "into the camp. They survived nine days in the forest before the rescue.")
MYST = ("Chapter one. The lighthouse keepers vanished in December. Chapter two. The logbook. Chapter four. What the searchers found on "
        "the rocks.")
WING = "The tips of the wings had cracked, and the tips of the rotor blades too; the tips were sent to the lab."
ok(SD._topic(SURV)[0] == "action" and SD._topic(MYST)[0] != "guide" and SD._topic(WING)[0] != "guide",
   f"'how to' x3 (a survival story: {SD._topic(SURV)[0]}), 'Chapter one / two / four' ({SD._topic(MYST)[0] or 'plain'}) and "
   f"'the tips of the wings' ({SD._topic(WING)[0] or 'plain'}) are no guide")
GUIDE = ("This is the beginners guide to sourdough. Step by step: how to feed the starter, how to fold the dough, how to bake it. "
         "Chapter one, the starter. Chapter two, the dough. Tips for the oven.")
ok(SD._topic(GUIDE)[0] == "guide", "a real guide (guide, beginners, step by step) still is one - its chapters / how to / tips count then")

# ---------------------------------------------------------------- 5d. no bed fits and nothing to place: the voice is still mastered
print("5d. auto: no sound placed and no bed fits - the voice is mastered, never 'no usable cues' (F4)")
keep_auto = {k: getattr(SD, k) for k in ("brief", "_words", "member_rules", "sfx_on", "engine_sfx", "check", "apply", "_has_music",
                                         "_raw_clip")}
APPLIED = []
try:
    os.makedirs(SD.SD("nobed"), exist_ok=True)
    vid = os.path.join(TMP, "nobed.mp4"); open(vid, "wb").write(b"x")
    library(["Got Funk.mp3", "Realizer.mp3"])                   # only pieces the crash may never get
    SD.brief = lambda slug, video=None, quiet=False, **k: ([], {}, "long-form", [], 120.0)
    SD._words = lambda slug: words_of(CRASH)
    SD.member_rules = lambda slug: "No whooshes. No pops."
    SD.sfx_on = lambda slug: True
    SD.engine_sfx = lambda slug, video: (0, "")
    SD.check = lambda slug: None
    SD._has_music = lambda slug, info: False
    SD._raw_clip = lambda slug: False
    SD.apply = lambda slug, video, **k: APPLIED.append(k) or "mixed"
    r_, txt = out_of(SD.auto, "nobed", vid)
    ok(r_ == "mixed" and APPLIED == [{"no_sfx": True}] and "no sound placed, no bed fits" in txt and "NO bed" in txt,
       f"apply runs with nothing to place (no_sfx): the voice is mastered to -14 LUFS ({APPLIED}, {txt.strip()[-90:]})")
finally:
    for k_, v_ in keep_auto.items():
        setattr(SD, k_, v_)
    library(REAL)

# ---------------------------------------------------------------- 6. other topics keep their mood
print("6. other topics")
ok(SD._mood("meet bob he saved money every day for ten years") == "upbeat bright"
   and SD._mood("so the city decided to build a new bridge across the river") == "mystery curious"
   and SD._mood("the striker hit the penalty past the keeper") == "driving sport"
   and SD._mood("the wolf attacked the runner") == "tense action suspense", "money / a plain story / sport / danger: the older moods")
ok(SD._mood("the frigate left port that winter with the convoy") == "mystery curious", "  ... 'winter' is no 'win' (a plain story)")

# ---------------------------------------------------------------- 7. the member's taste (Reaper Intelligence Phase 1, 2026-11-23)
print("7. the member's remembered taste: its sound lines only when the rules say nothing about the music")
from studio import taste as TS                                     # noqa: E402


def tjob(slug, rules=""):
    os.makedirs(SD.P(slug), exist_ok=True)
    json.dump({"slug": slug, "status": "running", "options": {"rules": rules} if rules else {}},
              open(SD.P(slug, "job.json"), "w", encoding="utf-8"))
    with contextlib.suppress(OSError):
        os.remove(SD.P(slug, TS.SNAP))


TS.add("calm piano music under my voice", "sound", all_=True)
TS.add("fewer animations", "graphics", all_=True)                  # (no sound line: never in the sound brief)
tjob("t_quiet", "No whooshes. No pops.")
r7 = SD.member_rules("t_quiet")
ok(r7.startswith("No whooshes. No pops.\n" + TS.HEAD) and "calm piano music" in r7 and "fewer animations" not in r7,
   "rules that say nothing about the music: the taste's sound lines follow them (its header first), never the other lines")
ok(SD._rules_music(r7) is None and SD._moods(r7) == (None, "calm piano"),
   f"...and its mood words are the taste's, never read as the rules' (_rules_music reads the request's own rules alone: only they "
   f"lift a topic's guard) ({SD._moods(r7)!r})")
rm7, tm7 = SD._moods(r7)
mood, why, avoid = SD._bed_mood(CRASH.lower(), rm7, taste_mood=tm7)
f, txt = out_of(SD._pick_music, mood, 1418, avoid, why)
ok(mood == "calm piano" and avoid and "remembered taste" in why and f and re.search(r"calm", feel(f), re.I) and not NEVER.search(feel(f)),
   f"the taste's mood picks the bed when the rules name none - a calm one, even on the crash (the topic allows calm), through the "
   f"topic's filter ({f}: {feel(f)})")
R, txt = ranges("t_quiet", LONG_CRASH, rules=r7)
ok((R.get("music") or {}).get("mood") == "calm piano" and re.search(r"calm", feel(R["music"].get("file")), re.I),
   f"(judge fix 2) rules 'No whooshes. No pops.' + the taste 'calm piano music': the split brief's bed is still the piano one "
   f"({(R.get('music') or {}).get('file')})")
tjob("t_happy", "Background music: bouncy and bright only - nothing dark or tense.")
r7b = SD.member_rules("t_happy")
ok(r7b == "Background music: bouncy and bright only - nothing dark or tense." and SD._rules_music(r7b) == "bouncy bright",
   "rules that talk about the music: the taste's sound lines never join them - the rules' mood wins")
tjob("t_plain")
ok(SD.member_rules("t_plain") == TS.block("t_plain", "sound", root=SD.P("t_plain")) and SD.member_rules("t_plain").startswith(TS.HEAD),
   "no rules at all: the taste's sound block alone")
TS.add("no music in my videos", "sound", all_=True)
tjob("t_nomusic", "No pops.")
r7c = SD.member_rules("t_nomusic")
R, txt = ranges("t_nomusic", LONG_CRASH, rules=r7c)
ok("no music in my videos" in r7c and R.get("music") is None, "a 'no music' taste meets the 'no music' check as a rule does: no bed")
os.makedirs(SD.P("t_nomusic_2"), exist_ok=True)
ok("no music in my videos" in SD.member_rules("t_nomusic_2"), "a sub-project (<request>_N) hears its page request's taste")
os.environ["YTA_TASTE"] = "0"
try:
    tjob("t_off", "No whooshes.")
    ok(SD.member_rules("t_off") == "No whooshes." and not os.path.exists(SD.P("t_off", TS.SNAP)),
       "the taste off (YTA_TASTE=0): the rules as written, nothing read or written")
finally:
    os.environ.pop("YTA_TASTE", None)
open(os.path.join(TMP, "taste", "taste.json"), "w").write("{broken")
tjob("t_broken", "No whooshes.")
ok(SD.member_rules("t_broken") == "No whooshes.", "a broken taste file: the rules as written - never a stop")

# (2026-11-23, the judge's fix 2) a general taste line is never read as THIS request's rules: a sound-effects line joins only when
# the rules name no sound effects (as a music line only when they say nothing about the music), and only the request's own rules
# lift a topic's guard - "upbeat" never beds a tragedy, "calm piano" still does


def auto_reads(rules):
    """auto's own reads of the rules (studio/sounddesign.py auto: no_sfx / no_whoosh / no_pop), on member_rules lower-cased"""
    r = rules.lower()
    return (bool(re.search(r"(?<![a-z])no (sound effects|sfx|sounds?)\b", r)),
            bool(re.search(r"(?<![a-z])no whoosh|(?<![a-z])no transition sound", r)),
            bool(re.search(r"(?<![a-z])no pops?|(?<![a-z])no clicks?", r)))


def fresh_taste(*lines):
    shutil.rmtree(os.path.join(TMP, "taste"), ignore_errors=True)
    return [TS.add(t, "sound", all_=True)[0] for t in lines]


def skipped(slug):
    """the sound brief's lines left out for this request's rules (the snapshot's "read" - done names them)"""
    sn = json.load(open(SD.P(slug, TS.SNAP), encoding="utf-8"))
    return ((sn.get("read") or {}).get("sound") or {}).get("skip") or {}


wh, = fresh_taste("no whoosh sounds and no pops in my videos")
tjob("t_whoosh", "Big whooshes on every transition and a pop on every fact.")
rw = SD.member_rules("t_whoosh")
ok(rw == "Big whooshes on every transition and a pop on every fact." and auto_reads(rw) == (False, False, False)
   and "sound effects" in skipped("t_whoosh").get(wh["id"], ""),
   f"rules that ask for whooshes + pops + the taste 'no whoosh sounds and no pops': the rules as written - auto keeps their whooshes "
   f"and pops; the line left out is noted ({skipped('t_whoosh')})")
fresh_taste("no sound effects in my videos")
tjob("t_sfxon", "Sound effects on every cut please.")
rs = SD.member_rules("t_sfxon")
ok(rs == "Sound effects on every cut please." and auto_reads(rs) == (False, False, False),
   "rules 'Sound effects on every cut please.' + the taste 'no sound effects': never no_sfx")
fresh_taste("no whooshes in my videos")
tjob("t_musiconly", "No music.")
rmo = SD.member_rules("t_musiconly")
ok("no whooshes in my videos" in rmo and auto_reads(rmo)[1] and SD._rules_music(rmo) == "",
   "rules about the music only + a taste about the sound effects: the taste line joins (the rules name no sound effects)")
# (2026-11-24, Papi's review) a line the rules cover in part keeps its free clauses; never the verb 'sound'; the effect nouns
fresh_taste("calm piano music, no whooshes")
tjob("t_mixed", "Whooshes on every cut.")
rmx = SD.member_rules("t_mixed")
ok("calm piano music" in rmx and "no whooshes" not in rmx.lower() and not auto_reads(rmx)[1],
   f"the taste 'calm piano music, no whooshes' + rules with whooshes: the piano joins, the whooshes stay the rules' ({rmx!r})")
fresh_taste("No music or sound effects in my videos")
tjob("t_soundverb", "Make it sound professional.")
rsv = SD.member_rules("t_soundverb")
ok("No music or sound effects in my videos" in rsv and re.search(r"(?<![a-z])no (background )?music", rsv.lower()),
   f"rules 'Make it sound professional.' (the verb) + the taste 'no music or sound effects': the line joins - no music bed ({rsv!r})")
ok(SD._taste_topics("Make it sound professional.") == set() and SD._taste_topics("Make every number pop on screen.") == set()
   and SD._taste_topics("Big impact hits and a riser into every reveal") == {"sfx"} and SD._taste_topics("a boom on every number") == {"sfx"}
   and SD._taste_topics("no pops please") == {"sfx"} and SD._taste_topics("pop sounds on the facts") == {"sfx"},
   "sound-effects talk: never the verb 'sound' or 'pop on screen'; impact / riser / boom, 'no pops', 'pop sounds' are")
src_sd = open(os.path.join(ROOT, "studio", "sounddesign.py"), encoding="utf-8").read()
ok(not re.search(r'r"\\bno ', src_sd) and auto_reads("_no whoosh_ and __no pops__") == (False, True, True),
   "every no-rule reads '_no whoosh_' (a member's markdown) as main did - (?<![a-z])no, never \\bno")
fresh_taste("always upbeat happy music in my videos")
tjob("t_upbeat")
ru = SD.member_rules("t_upbeat")
rmu, tmu = SD._moods(ru)
mood, why, avoid = SD._bed_mood(CRASH.lower(), rmu, taste_mood=tmu)
R, txt = ranges("t_upbeat", LONG_CRASH, rules=ru)
ok("upbeat happy" in ru and (rmu, tmu) == (None, "upbeat happy") and mood == "somber mysterious dark" and "set aside" in why
   and SD._bed_mood(CRASH.lower(), SD._rules_music(ru))[0] == "somber mysterious dark"
   and (R.get("music") or {}).get("mood") == "somber mysterious dark" and not NEVER.search(feel(R["music"].get("file"))),
   f"a crash + the taste 'always upbeat happy music': the topic's somber bed, the taste's mood set aside - only the request's own "
   f"rules lift the guard ({why[:120]})")
fresh_taste("calm piano music")
tjob("t_piano")
rp = SD.member_rules("t_piano")
R, txt = ranges("t_piano", LONG_CRASH, rules=rp)
ok((R.get("music") or {}).get("mood") == "calm piano" and re.search(r"calm", feel(R["music"].get("file")), re.I)
   and not NEVER.search(feel(R["music"].get("file"))),
   f"a crash + the taste 'calm piano music': the piano bed still (the topic allows calm) - never a grooving / bright piece "
   f"({R['music'].get('file') if R.get('music') else None})")
R, txt = ranges("crash_piano_rule", LONG_CRASH, rules="Calm piano music under my voice.")
ok((R.get("music") or {}).get("mood") == "calm piano" and "the member's rules ask for 'calm piano'" in txt,
   "'piano music' is no 'no music' (\\bno: the bed's 'no music' check read 'pia-no music' as one and set no bed)")
# auto (no agent) the same way: its "no music" check, then the bed - the rules' own words, and the taste's through the topic
keep_auto = {k: getattr(SD, k) for k in ("brief", "_words", "member_rules", "sfx_on", "engine_sfx", "check", "apply", "_has_music",
                                         "_raw_clip")}
try:
    SD.brief = lambda slug, video=None, quiet=False, **k: ([], {}, "long-form", [], 120.0)
    SD._words = lambda slug: words_of(CRASH)
    SD.sfx_on = lambda slug: True
    SD.engine_sfx = lambda slug, video: (0, "")
    SD.check = lambda slug: None
    SD._has_music = lambda slug, info: False
    SD._raw_clip = lambda slug: False
    SD.apply = lambda slug, video, **k: "mixed"
    beds = {}
    for slug_, rules_, taste_ in (("a_piano_rule", "Calm piano music under my voice.", None), ("a_piano_taste", "No whooshes.", "calm piano music"),
                                  ("a_upbeat_taste", "No whooshes.", "always upbeat happy music in my videos")):
        fresh_taste(*([taste_] if taste_ else []))
        tjob(slug_, rules_)                                        # (member_rules itself: the real one - the rules + the taste)
        os.makedirs(SD.SD(slug_), exist_ok=True)
        out_of(SD.auto, slug_, None, apply_=False)
        beds[slug_] = (json.load(open(SD.SD(slug_, "cues.json"), encoding="utf-8")).get("music") or {}).get("mood")
    ok(beds == {"a_piano_rule": "calm piano", "a_piano_taste": "calm piano", "a_upbeat_taste": "somber mysterious dark"},
       f"auto on the crash: rules 'Calm piano music' = the piano bed (never read as 'no music'); rules 'No whooshes.' + the taste "
       f"'calm piano music' = the piano bed; + the taste 'always upbeat happy music' = the topic's somber bed ({beds})")
finally:
    for k_, v_ in keep_auto.items():
        setattr(SD, k_, v_)

shutil.rmtree(TMP, ignore_errors=True)
print(f"\n{'ALL OK' if not BAD else f'{len(BAD)} FAILED'} ({N[0]} checks)")
sys.exit(1 if BAD else 0)
