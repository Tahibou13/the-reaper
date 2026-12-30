"""Sound effects that fit the topic's mood (studio/sounddesign.py _feel / _sfx_mood / _swap_file, used by merge, check, the briefs, the
gap filler and auto) - dry run: no agent, no YouTube, no render, no download. Every project lives in a temp folder and the library is a
copy of the shipped free CC0 pack. Every line in the fixtures is a made-up placeholder.

  .venv\\Scripts\\python.exe tools\\sound_feel_selftest.py        -> "ALL OK (N checks)" or the first failed check

What it checks (2026-11-08: on a jet crash video in which nine people died, `merge` swapped a repeated swoosh-cc0-soft-01.wav for
swoosh-cc0-sword-01.wav twice - the file closest in length - and the crash video before it got the same):
1. the FEEL of a sound by its name: harsh (sword, blade, chop, slash, punch, swing, stick, cartoon, boing ...), calm (soft, light,
   low, long, medium ...), plain (the rest); whole words only (joystick, flow), a fetched sound's video id never read, a harsh word
   wins (impactPunch_medium);
2. the topic's mood from the music bed's topic (_topic): deaths / a disaster or a serious topic = sad; a GTA guide or a convoy story
   not; a "serious" one only when its words run all through the script - max(2, 2 per 1,000 words), the tragedy rule's scaling
   (2026-11-08 review: two passing words in a 4,695-word car history - "World War II", "crash test" - made it sad; a biography's
   two "died", "the crash of 2008" twice, "price war" twice too) - the bed's own pick unchanged; the member's rules asking for
   comedic / cartoon / fight sounds win ("no cartoon sounds" and music words do not) - this request's own rules only: a general
   line of the member's remembered taste (studio.taste, a temp one) never does (2026-11-23);
3. merge on a SAD topic: two ranges both use swoosh-cc0-soft-01.wav within 30 s -> a CALM file of its kind (a whoosh / swoosh),
   never a sword / chop / swing / stick / punch / cartoon one; every calm one in use -> the repeat is KEPT (marked, said) and check
   warns instead of a FIX; a plain repeat gets a calm one first; a harsh repeat never another harsh one;
4. merge on a NEUTRAL topic keeps working: a soft repeat -> another calm one (never harsher, on any topic), a plain one -> the one
   closest in length as before, a harsh one (a sword fight) -> another harsh one first, a category with one other file -> it, a
   category with no other file -> dropped as before;
5. check reports a sword / punch file on a sad topic (a WARN with the topic's why, --part too) - never on a neutral one;
6. the briefs (one designer, a range designer) and the gap filler's task carry the SOUND MOOD line and the library marks the harsh
   files "NOT on this topic" on a sad topic - nothing of it on a neutral one; RULES names the combat sounds;
7. auto (no agent) on a sad topic never picks a harsh file; on a neutral one its pool is unchanged;
8. a long neutral video with two passing words, and a sad one whose member asks for cartoon / fight sounds: no SOUND MOOD in the
   brief, no marks, no check WARN, merge swaps a sword fight's repeat for another harsh one, auto keeps its harsh whooshes."""
import contextlib, io, json, os, re, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
for k in ("YTA_NO_EARS", "YTA_EARS_LISTEN", "YTA_NO_AUTO_SFX"):
    os.environ.pop(k, None)
os.environ["YTA_NO_EARS"] = "1"                                    # the optional listening layer stays out of this test
TMP = tempfile.mkdtemp(prefix="sound_feel_selftest_")
PROJ = os.path.join(TMP, "projects"); os.makedirs(PROJ)
os.environ["YTA_AUTOPILOT_DIR"] = os.path.join(TMP, "autopilot")
os.environ["YTA_TASTE_DIR"] = os.path.join(TMP, "taste")          # (2026-11-23) member_rules hears the member's taste (studio.taste):
os.environ.pop("YTA_TASTE", None)                                  # a temp one - never this PC's own lines

from studio import sounddesign as SDN                              # noqa: E402
LIB = os.path.join(ROOT, "library", "sfx")
SFX = os.path.join(TMP, "sfx")                                     # the free CC0 pack only (+ the shipped index files)
os.makedirs(SFX)
for f in os.listdir(LIB):
    if f in ("INDEX.json", "INDEX_META.json") or (f.endswith(".wav") and SDN.family(f) == "cc0"):
        shutil.copy(os.path.join(LIB, f), os.path.join(SFX, f))
SDN.P = lambda slug, *a: os.path.join(PROJ, SDN._proj(slug), *a)
SDN.SFX, SDN.WEB, SDN.LOCAL, SDN.MUSIC = SFX, os.path.join(TMP, "sfx_web"), os.path.join(TMP, "sfx_local"), os.path.join(TMP, "music_web")
for d in (SDN.WEB, SDN.LOCAL, SDN.MUSIC):
    os.makedirs(d, exist_ok=True)


def _no_download(*a, **k):
    raise RuntimeError("no download in the selftest")


SDN.music = _no_download                                           # no bed is ever downloaded here
N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")


def out_of(fn, *a, **k):
    """(result, stdout) of a call"""
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        r = fn(*a, **k)
    return r, b.getvalue()


def w(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(d, open(p, "w", encoding="utf-8"), indent=1)


SAD = ("A small jet fell from its cruising height in just over a minute. Everyone on board died. The crash site was spread over a "
       "wide field. The victims were a family and two pilots. Investigators have not named a cause of the accident yet. ") * 3
CALMTXT = ("The frigate left port at dawn and the crew watched the grey water for any sign of a periscope while the captain checked "
           "the charts again because the convoy needed every escort it could get that winter. ") * 4
GTA = ("Here is what most players get wrong in their first hour of GTA 6 on PlayStation 5. Chapter 1, the basics: Rockstar gives you "
       "a wanted level, and if you crash a car or get killed you respawn at the hospital. Chapter 2, the map: the open world of "
       "Leonida has side missions, loot and NPCs everywhere. Chapter 3, multiplayer. Gamers who explore get the best gameplay.")
CRIME = "The cartel ran a crime network across the border. The murder rate doubled, and the war on drugs began."
FILL = ("The car company grew from a small workshop into a factory that built engines, doors and frames for every model in the "
        "range, and its designers kept changing the shape of the hood and the lights every few years. ")


def long_text(n, inserts):
    """a made-up neutral script of exactly n words with the phrases spread through it"""
    base = (FILL * (n // len(FILL.split()) + 1)).split()[:n - sum(len(p.split()) for p in inserts)]
    step, out = len(base) // (len(inserts) + 1), []
    for k, p in enumerate(inserts):
        out += base[k * step:(k + 1) * step] + p.split()
    return " ".join(out + base[len(inserts) * step:])


CAR = long_text(4695, ["after World War II the plant", "a crash test showed"])          # the review's car history
BIO = long_text(4000, ["his father died young", "he died in 1950"])
MKT = long_text(3500, ["the crash of 2008", "after the crash of 2008"])
BIZ = long_text(3000, ["a price war began", "the price war ended"])
WAR6, WAR5 = (long_text(3000, ["the war went on"] * k) for k in (6, 5))                  # 3,000 words: the sad mood needs 6
CARTOON = "Cartoon sound effects welcome: a boing on every pop."
meta = SDN._lib()[1]
WH = [f for f in sorted(os.listdir(SFX)) if f.endswith(".wav") and SDN._cat(f, meta) in SDN.WHOOSH_KIND]
CALM_WH = [f for f in WH if SDN._feel(f)[0] == "calm"]
SOFT, SWORD, SWING = "swoosh-cc0-soft-01.wav", "swoosh-cc0-sword-01.wav", "swoosh-cc0-swing-01.wav"
FAST2, QUICK = "whoosh-cc0-fast-02.wav", "whoosh-cc0-quick-01.wav"
harsh = lambda f: SDN._feel(f)[0] == "harsh"


def words_of(text, total):
    ws = text.split()
    step = (total - 2.0) / len(ws)
    return [{"w": x, "s": round(0.5 + i * step, 2), "e": round(0.5 + i * step + min(0.3, step * 0.8), 2)} for i, x in enumerate(ws)]


def project(slug, text, total=60.0, shot=6.0):
    w(os.path.join(PROJ, slug, "words.json"), {"words": words_of(text, total)})
    w(os.path.join(PROJ, slug, "plan.json"), {"shots": [{"id": i + 1, "start": round(i * shot, 2), "kind": "video", "must_show": "the scene"}
                                                        for i in range(int(total // shot))]})
    w(SDN.SD(slug, "ranges.json"), {"v": 1, "total": total, "engine": "long-form", "family": "cc0", "music": None, "guard_s": 2.5,
                                    "margin_s": 10.0, "ranges": [{"id": "r1", "a": 0.0, "b": total / 2},
                                                                 {"id": "r2", "a": total / 2, "b": total, "cut": True}]})


def merged(slug, text, r1c, r2c):
    """a 60-s video in two ranges -> (merge's result, its printout, the merged cues)"""
    project(slug, text)
    w(SDN.SD(slug, "cues.r1.json"), {"v": 2, "range": "r1", "cues": r1c})
    w(SDN.SD(slug, "cues.r2.json"), {"v": 2, "range": "r2", "cues": r2c})
    r, txt = out_of(SDN.merge, slug)
    return r, txt, json.load(open(SDN.SD(slug, "cues.json"), encoding="utf-8"))["cues"]


cue = lambda t, f, why="cut": {"t": t, "file": f, "vol": 0.25, "why": why}
at = lambda C, t: next((c for c in C if abs(c["t"] - t) < 0.01), None)
REP = [cue(20.0, SOFT)], [cue(35.0, SOFT, "the same soft swoosh 15 s later")]          # two ranges, one soft swoosh each
# every calm whoosh / swoosh in use within 30 s of the repeat at 35 s (moments 3.5 s apart: nothing is thinned)
FULL = ([cue(8.0, "whoosh-cc0-deep-01.wav"), cue(11.5, "whoosh-cc0-light-01.wav"), cue(15.0, "whoosh-cc0-long-01.wav"), cue(20.0, SOFT),
         cue(23.5, "whoosh-cc0-low-01.wav")],
        [cue(35.0, SOFT, "the repeat"), cue(40.0, "whoosh-cc0-medium-01.wav"), cue(44.0, "whoosh-cc0-medium-02.wav")])

# ------------------------------------------------------------------ 1. the feel of a sound, by its name
print("1. the feel of a sound by its name")
ok([SDN._feel(f) for f in (SWORD, SWING, "whoosh-cc0-chop-01.wav", "whoosh-cc0-stick-01.wav", "impact-cc0-punch-01.wav",
                           "impact-cc0-cartoon-01.wav", "pop-cc0-cartoon-01.wav", "pop-muaaz-boing.wav", "blade-kenney-knifeSlice.wav")]
   == [("harsh", "sword"), ("harsh", "swing"), ("harsh", "chop"), ("harsh", "stick"), ("harsh", "punch"), ("harsh", "cartoon"),
       ("harsh", "cartoon"), ("harsh", "boing"), ("harsh", "blade")],
   "harsh = combat / comedic: sword, swing, chop, stick, punch, cartoon, boing, a blade (knife slice)")
ok([SDN._feel(f)[0] for f in (SOFT, "whoosh-cc0-light-01.wav", "whoosh-cc0-low-01.wav", "whoosh-cc0-long-01.wav", "whoosh-cc0-medium-01.wav",
                              "bodyfall-kenney-impactSoft_heavy_000.wav")] == ["calm"] * 6,
   "calm = soft / light / low / long / medium (impactSoft_heavy too)")
ok([SDN._feel(f)[0] for f in ("whoosh-cc0-fast-01.wav", "swoosh-cc0-double-01.wav", QUICK, "whoosh-1.wav", "money-1.wav")] == ["plain"] * 5,
   "plain = the rest (fast, double, quick, a core whoosh, money)")
ok(SDN._feel("punch-kenney-impactPunch_medium_000.wav") == ("harsh", "punch") and SDN._feel("whoosh-joystick-01.wav")[0] == "plain"
   and SDN._feel("swoosh-flow-01.wav")[0] == "plain" and SDN._feel("web-yt-soft-wind-Sword-abcde.wav") == ("calm", "soft"),
   "a harsh word wins (impactPunch_medium); whole words only (joystick, flow); a fetched sound's video id ('Sword-abcde') is never read")
ok(sorted(f for f in WH if harsh(f)) == [SWING, SWORD, "whoosh-cc0-chop-01.wav", "whoosh-cc0-stick-01.wav"]
   and SOFT in CALM_WH and len(CALM_WH) == 7, f"the shipped CC0 whooshes / swooshes: 4 harsh, {len(CALM_WH)} calm ({', '.join(CALM_WH)})")

# ------------------------------------------------------------------ 2. the topic's mood
print("2. the topic's mood (the music bed's topic)")
sad, why = SDN._sfx_mood(SAD)
ok(sad and "deaths" in why and SDN._sfx_mood(words_of(SAD, 60))[0], f"a crash in which everyone died = sad ({why}) - from the text or the word list")
ok(SDN._sfx_mood(CRIME)[0] and not SDN._sfx_mood(CALMTXT)[0] and not SDN._sfx_mood(GTA)[0] and not SDN._sfx_mood([])[0],
   "a crime story is sad / serious; a convoy story, a GTA guide (its crash / killed are gameplay) and no words are not")
sad, why = SDN._sfx_mood(CAR)
ok(len(CAR.split()) == 4695 and SDN._topic(CAR)[0] == "serious" and SDN._bed_mood(CAR)[0] == "dark tense" and not sad
   and "only 2 such words in 4,695" in why and "needs 10+" in why,
   f"a 4,695-word car history with one 'World War II' and one 'crash test': NOT sad for its effects ({why}) - the bed's pick unchanged")
ok(not any(SDN._sfx_mood(t)[0] for t in (BIO, MKT, BIZ)) and all(SDN._topic(t)[0] == "serious" for t in (BIO, MKT, BIZ)),
   "  ... nor a biography with two 'died', a markets video's 'the crash of 2008' twice, a 'price war' twice")
ok(SDN._sfx_mood(WAR6)[0] and not SDN._sfx_mood(WAR5)[0] and SDN._sfx_mood(words_of(WAR6, 900))[0],
   "a war told all through 3,000 words (6 times) is sad, 5 times is not: max(2, 2 per 1,000 words) - the tragedy rule's scaling")
ok(not SDN._sfx_mood(SAD, CARTOON)[0] and "their rules win" in SDN._sfx_mood(SAD, CARTOON)[1]
   and not SDN._sfx_mood(SAD, "Don't use cartoon sounds, but punches are fine on the fight scenes.")[0]
   and SDN._sfx_mood(SAD, "No cartoon sounds. Never anything funny in the sfx.")[0] and SDN._sfx_mood(SAD, "Upbeat funny music.")[0]
   and SDN._sfx_mood(SAD, "Funny captions, please.")[0] and SDN._sfx_mood(SAD, "")[0] and SDN._sfx_mood(SAD, None)[0],
   "the member's rules asking for cartoon / fight sounds win (not sad); 'no cartoon sounds', music words, captions, no rules: still sad")
from studio import taste as TS                                     # noqa: E402 - (2026-11-23, the judge's fix 2) the member's
TS.add("funny cartoon boing sounds on the jokes", "sound", all_=True)   # remembered taste is no rule of THIS request: a general
w(SDN.P("sad-taste", "job.json"), {"slug": "sad-taste", "status": "running", "options": {}})   # line never lifts the guard
w(SDN.P("sad-taste-rules", "job.json"), {"slug": "sad-taste-rules", "status": "running", "options": {"rules": CARTOON}})
rt, rr = SDN.member_rules("sad-taste"), SDN.member_rules("sad-taste-rules")
(sad_t, why_t), (sad_r, why_r) = SDN._sfx_mood(SAD, rt), SDN._sfx_mood(SAD, rr)
ok("funny cartoon boing sounds on the jokes" in rt and rt.startswith(TS.HEAD) and sad_t and "rules" not in why_t
   and rr == CARTOON and not sad_r and "their rules win" in why_r,
   f"a crash + a general taste 'funny cartoon boing sounds on the jokes': still sad - calm sounds only ({why_t}); the request's own "
   f"rules asking for cartoon sounds still win (the taste line, about the same sounds, stays out of them)")
shutil.rmtree(os.environ["YTA_TASTE_DIR"], ignore_errors=True)    # (the sections below: no taste)

# ------------------------------------------------------------------ 3. merge on a sad topic
print("3. merge on a SAD topic")
project("sad-soft", SAD)
c35 = REP[1][0]
old = SDN._swap_pool(c35, [REP[0][0], c35], meta, 35.0)[0]           # the closest in length of its own category = the old pick
ok(old == SWORD, f"the fixture shows the bug: the old pick for the repeated soft swoosh (closest in length) is {old}")
r, txt, C = merged("sad-soft", SAD, *REP)
p = at(C, 35.0)
ok(p and SDN._feel(p["file"])[0] == "calm" and SDN._cat(p["file"], meta) in SDN.WHOOSH_KIND and p["file"] != SOFT and "swapped for" in txt
   and not any(harsh(c["file"]) for c in C) and r is True,
   f"two ranges both use {SOFT}: the repeat becomes a CALM file of its kind ({p and p['file']}), never a sword / chop file; check clean")
ok("sound mood: a sad / serious topic" in txt, "  ... and merge says the topic's mood")
r, txt, C = merged("sad-full", SAD, *FULL)
p = at(C, 35.0)
ok(p and p["file"] == SOFT and p.get("repeat") == SOFT and "KEPT as a repeat" in txt and "never on this sad / serious topic" in txt
   and not any(harsh(c["file"]) for c in C) and "1 repeat(s) kept" in txt,
   "every calm whoosh / swoosh in use: the soft repeat is KEPT (marked, said) - a repeat is better than a sword on a tragedy")
ck = [x for x in txt.split("\n") if "35.00s" in x and "(< 30 s)" in x]                 # check's line (not merge's own note)
ok(r is True and ck and all(x.strip().startswith("WARN:") and "kept by merge" in x for x in ck),
   "  ... check warns on that repeat (kept by merge), never a FIX: merge's check is clean")
r, txt, C = merged("sad-plain", SAD, [cue(20.0, FAST2)], [cue(35.0, FAST2)])
p = at(C, 35.0)
ok(p and SDN._feel(p["file"])[0] == "calm" and p["file"] != QUICK,
   f"a plain repeat ({FAST2}) on a sad topic gets a calm one first ({p and p['file']}) - not the plain {QUICK} closest in length")
r, txt, C = merged("sad-sword", SAD, [cue(20.0, SWORD)], [cue(35.0, SWORD)])
p = at(C, 35.0)
ok(p and not harsh(p["file"]) and "harsh / combat / comedic sound(s) on a sad / serious topic" in txt and "20.00s " + SWORD in txt,
   f"a sword repeat on a sad topic never gets another harsh one ({p and p['file']}); check reports the designer's sword at 20 s")

# ------------------------------------------------------------------ 4. merge on a neutral topic
print("4. merge on a NEUTRAL topic keeps working")
r, txt, C = merged("plain-soft", CALMTXT, *REP)
p = at(C, 35.0)
ok(p and SDN._feel(p["file"])[0] == "calm" and SDN._cat(p["file"], meta) in SDN.WHOOSH_KIND and p["file"] != SOFT and r is True
   and "sound mood" not in txt, f"a soft repeat on a neutral topic: another calm one too ({p and p['file']}) - never a harsher sword")
r, txt, C = merged("plain-fast", CALMTXT, [cue(20.0, FAST2)], [cue(35.0, FAST2)])
ok(at(C, 35.0) and at(C, 35.0)["file"] == QUICK, f"a plain repeat ({FAST2}): the plain one closest in length, as before ({QUICK})")
r, txt, C = merged("plain-sword", CALMTXT, [cue(20.0, SWORD, "sword fight")], [cue(35.0, SWORD, "sword fight")])
ok(at(C, 35.0) and at(C, 35.0)["file"] == SWING and "harsh / combat" not in txt,
   f"a sword repeat on a neutral topic (a sword fight): another harsh one first ({SWING}); no warning there")
r, txt, C = merged("plain-full", CALMTXT, *FULL)
ok(at(C, 35.0) and at(C, 35.0).get("repeat") == SOFT and "KEPT as a repeat" in txt and "harsher than its calm feel" in txt and r is True,
   "every calm one in use on a neutral topic: the soft repeat is kept too (a soft swoosh never becomes a harsher one)")
r, txt, C = merged("plain-page", CALMTXT, [cue(20.0, "paper-cc0-page-01.wav", "page")], [cue(35.0, "paper-cc0-page-01.wav", "page")])
ok(at(C, 35.0) and at(C, 35.0)["file"] == "paper-cc0-page-02.wav", "a category with one other file (paper): swapped for it, as before")
r, txt, C = merged("plain-typing", CALMTXT, [cue(20.0, "typing-cc0-keys-01.wav", "typing")], [cue(35.0, "typing-cc0-keys-01.wav", "typing")])
ok(not at(C, 35.0) and at(C, 20.0) and "no other typing file of family cc0 - dropped" in txt, "a category with no other file (typing): dropped, as before")

# ------------------------------------------------------------------ 5. check on a sad topic
print("5. check reports a sword file on a sad topic")
HARSHC = {"v": 2, "cues": [cue(10.0, SWORD), cue(25.0, "impact-cc0-punch-01.wav", "a hit"), cue(40.0, SOFT)]}
w(SDN.SD("sad-soft", "cues.json"), HARSHC)
r, txt = out_of(SDN.check, "sad-soft")
line = next((x for x in txt.split("\n") if "harsh / combat / comedic" in x), "")
ok(r is True and line.strip().startswith("WARN: 2 harsh") and SWORD + " (sword)" in line and "(punch)" in line and "deaths" in line
   and SOFT not in line, "check: a WARN naming the sword and the punch on a sad topic with its why (the soft swoosh is fine)")
w(SDN.SD("plain-soft", "cues.json"), HARSHC)
r, txt = out_of(SDN.check, "plain-soft")
ok(r is True and "harsh / combat" not in txt, "  ... the same cues on a neutral topic: nothing to report")
w(SDN.SD("sad-soft", "cues.r1.json"), {"v": 2, "range": "r1", "cues": [cue(10.0, SWORD)]})
r, txt = out_of(SDN.check, "sad-soft", part="r1")
ok("harsh / combat / comedic" in txt and SWORD in txt, "  ... check --part r1 (a range designer's own check) reports it too")

# ------------------------------------------------------------------ 6. the briefs and the gap filler
print("6. the briefs and the gap filler on a sad topic")
for s_, t_ in (("brief-sad", SAD), ("brief-plain", CALMTXT)):
    project(s_, t_)
    out_of(SDN.brief, s_, None, sfx=True, ranges=1)
B = open(SDN.SD("brief-sad", "brief.md"), encoding="utf-8").read()
Bn = open(SDN.SD("brief-plain", "brief.md"), encoding="utf-8").read()
ok("SOUND MOOD: a sad / serious topic" in B and f"{SWORD} (0.23s, NOT on this topic)" in B and f"{SOFT} (0.24s)" in B
   and "whoosh-cc0-chop-01.wav (0.49s, NOT on this topic)" in B, "the one-designer brief: the SOUND MOOD line + the harsh files marked NOT on this topic")
ok("SOUND MOOD" not in Bn and "NOT on this topic" not in Bn and f"{SWORD} (0.23s)" in Bn, "  ... a neutral video's brief has neither")
Rr = {"total": 60.0, "engine": "long-form", "family": "cc0", "music": None, "guard_s": 2.5, "margin_s": 10.0,   # (brief --ranges 1
      "ranges": [{"id": "r1", "a": 0.0, "b": 30.0}, {"id": "r2", "a": 30.0, "b": 60.0, "cut": True}]}             # cleared ranges.json)
Wd = SDN._words("brief-sad")
t1 = SDN._range_text("brief-sad", Rr["ranges"][0], Rr, Wd, [], [], [], "")
dec = t1.split("## Decided for the whole video")[1].split("\n## ")[0]
ok("- SOUND MOOD: a sad / serious topic" in dec and "NOT on this topic" in t1, "a range designer's brief: the SOUND MOOD in 'Decided for the whole video' + the marks")
t1n = SDN._range_text("brief-plain", Rr["ranges"][0], Rr, SDN._words("brief-plain"), [], [], [], "")
ok("SOUND MOOD" not in t1n and "NOT on this topic" not in t1n, "  ... a neutral video's range brief has neither")
for s_ in ("brief-sad", "brief-plain"):
    w(SDN.SD(s_, "cues.json"), {"v": 2, "cues": [cue(6.0, SOFT)]})
    out_of(SDN.gaps, s_, sfx=True)
G, Gn = (open(SDN.SD(s_, "gaps.md"), encoding="utf-8").read() for s_ in ("brief-sad", "brief-plain"))
ok("SOUND MOOD: a sad / serious topic" in G and "sword" in G.split("SOUND MOOD")[1] and "SOUND MOOD" not in Gn,
   "the gap filler's task (gaps.md) carries the SOUND MOOD on a sad topic only")
ok(re.search(r"Serious topics .*combat sounds \(a sword / blade / chop", SDN.RULES, re.S), "RULES: serious topics get no comedic, cartoon or combat sounds")

# ------------------------------------------------------------------ 7. auto (no agent)
print("7. auto on a sad topic")
for s_, t_ in (("auto-sad", SAD), ("auto-plain", CALMTXT)):
    project(s_, t_, shot=3.0)                                      # a cut every 3 s: the whooshes go round the whole pool
    out_of(SDN.auto, s_, None, apply_=False)
A, An = (json.load(open(SDN.SD(s_, "cues.json"), encoding="utf-8"))["cues"] for s_ in ("auto-sad", "auto-plain"))
wa = [c["file"] for c in A if SDN._cat(c["file"], meta) in SDN.WHOOSH_KIND]
ok(len(wa) >= 8 and not any(harsh(c["file"]) for c in A), f"auto on a sad topic: {len(wa)} whooshes on the cuts, not one harsh file")
ok(any(harsh(c["file"]) for c in An), "  ... on a neutral topic its pool is unchanged (the harsh ones are still in the rotation)")

# ------------------------------------------------------------------ 8. two passing words / the member's rules: no sad mood
print("8. a long neutral video with two passing words, and a sad one whose member asks for cartoon / fight sounds")
for s_, t_ in (("brief-car", CAR), ("brief-rules", SAD)):
    project(s_, t_)
open(os.path.join(PROJ, "brief-rules", "rules.txt"), "w", encoding="utf-8").write(CARTOON)
for s_ in ("brief-car", "brief-rules"):
    out_of(SDN.brief, s_, None, sfx=True, ranges=1)
Bc, Br = (open(SDN.SD(s_, "brief.md"), encoding="utf-8").read() for s_ in ("brief-car", "brief-rules"))
ok(all("SOUND MOOD" not in b and "NOT on this topic" not in b and f"{SWORD} (0.23s)" in b for b in (Bc, Br)) and CARTOON in Br,
   "the briefs: no SOUND MOOD and no 'NOT on this topic' marks (the car history; the crash whose rules ask for cartoon sounds - "
   "those rules are in its brief)")
t1r = SDN._range_text("brief-rules", Rr["ranges"][0], Rr, SDN._words("brief-rules"), [], [], [], CARTOON)
ok("SOUND MOOD" not in t1r and "NOT on this topic" not in t1r, "  ... a range designer's brief with those rules neither")
for s_ in ("brief-car", "brief-rules"):
    w(SDN.SD(s_, "cues.json"), HARSHC)
ck = [out_of(SDN.check, s_) for s_ in ("brief-car", "brief-rules")]
ok(all(r is True and "harsh / combat" not in txt for r, txt in ck), "check: no harsh-sound WARN on either (a sword, a punch are fine there)")
out_of(SDN.gaps, "brief-rules", sfx=True)
ok("SOUND MOOD" not in open(SDN.SD("brief-rules", "gaps.md"), encoding="utf-8").read(), "the gap filler's task: no SOUND MOOD either")
FIGHT = "Punch and sword sounds on the fight scenes, please."
project("rules-sword", SAD)
open(os.path.join(PROJ, "rules-sword", "rules.txt"), "w", encoding="utf-8").write(FIGHT)
r, txt, C = merged("rules-sword", SAD, [cue(20.0, SWORD, "sword fight")], [cue(35.0, SWORD, "sword fight")])
ok(at(C, 35.0) and at(C, 35.0)["file"] == SWING and "harsh / combat" not in txt and "sound mood" not in txt,
   f"merge on a sad topic whose rules ask for fight sounds: a sword repeat gets another harsh one, as on a neutral topic ({SWING})")
project("auto-rules", SAD, shot=3.0)
open(os.path.join(PROJ, "auto-rules", "rules.txt"), "w", encoding="utf-8").write(CARTOON)
out_of(SDN.auto, "auto-rules", None, apply_=False)
Ar = json.load(open(SDN.SD("auto-rules", "cues.json"), encoding="utf-8"))["cues"]
ok(any(harsh(c["file"]) for c in Ar), "auto on that sad topic with those rules: the harsh whooshes stay in its rotation (their rules win)")

shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)")
