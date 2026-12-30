"""AI images in some B-roll (beta) self-test (studio/aibroll.py + app/aibroll_api.py + the request form's option) - with NO network call
(every socket connect / name lookup raises) and nothing written outside a temp folder (its own fake projects, removed at the end).

  .venv\\Scripts\\python.exe tools\\aibroll_selftest.py     -> "ALL OK (N checks)" or the first failed check
  AB_ALL=1 ... report every failed check instead of stopping at the first

1. picking: a line about the past / the inside of a body / deep space / the future / a hypothetical is taken; never a named real
   person (a full name, a title + name, a role like CEO / president), never a brand (Tesla, a lower-case "apple" is fine), never
   real evidence (news, a filmed event, a recent year, a number), never a card / graphic template / screenshot / name card / too short a shot,
   never the channel talking; few ~10 % / some ~25 %, spread over the video, NEVER two in a row (also with the planner's "ai": true
   on neighbours); "ai": false is never taken; a shot with a picture stays picked. Footage round 3, gap 32: a line no camera filmed
   (a megalodon, trilobites, "twenty million years ago") is a 'past' cue; plan_gemini.plan_nofilm's mark ("ai": true) is picked -
   inside the level (a script of many marked lines still gets ~10 % on few), never a bare "extinct" / "died out" / period name.
   Bug mwmdsbce (1b, + its review): a reaped style / a style pack wraps every footage shot in its OWN FOOTAGE SHOT template - only
   that one (plan_agents.base_templates: the reaper's "On EVERY footage / photo shot") is footage, its words read like the line's;
   every other template is refused whatever its media slot: the test style's framed plate / dark inset / name tag / map / title /
   pair / push-in / hand plan, and the packs' pages, posts, name cards, documents, framed evidence, stats, charts and GTA frames
   (plausible words, cue lines); the 6 packs' base shots are taken; the 12 catalog styles' templates are refused as before (the
   plans above pick exactly what they picked before the fix); a reaped-style project gets picks + prompts. (2026-11-22 review F1)
   Red Protocol's 4:3 archive shot - its planner's own {"type":"red_protocol_footage","fit":"contain"} - is refused like a dated
   record, by judge and by apply. (2026-11-23 review) each reason a shot takes no AI picture has its own plain words (plain_no).
2. prompts: 16:9 first, the style's look (photoreal / illustrated, its grade), the no text / logos / real faces / watermark line, the
   people rule, the script line itself never in a prompt (privacy); prompts.json + a numbered prompts.txt.
3. a fake project: add (a square and a 3:2 picture -> 1920x1080, said how it fitted) -> media/ai_shot_<id>.jpg, sources.json + plan.json
   use it, the real clip kept; the credit in CREDITS.md (the member's own lines untouched) and in the page pipeline's credits; apply is
   idempotent and puts the picture back after a footage replace; clear / skip put the real footage back; refused: not a picked shot,
   not a picture, a GIF; drop-all matching (01_..., shot12, the rest in order); studio.slice puts the pictures into the parts.
   (2026-11-23 review) match_drop: a picture without a number never goes in order past a shot that takes no AI picture now or is
   skipped (each answered in plain words); a skipped shot's number / shotNN, and a second picture named for one shot, are answered
   - never passed on; in order as before when no such shot comes before a waiting one.
   3b (bug mwmdsbce review): a base shot's source line on an AI picture is the AI credit (hf_build -> frame_credit: a real page
   build - never the plan's "NASA"); a device put on a picked shot after the pick (a social post) -> apply keeps its real clip,
   the picture stays, status says why, no credit line, add refuses it (in plain words - 2026-11-22 review F4), Skip never deletes
   it; a re-plan's card stays a card; footage again -> it is back. (F8) add --via chatgpt: the credit (and the frame's) says ChatGPT.
   (2026-11-23 review) a hold that is no graphic - the 4:3 archive shot, "ai": false - is refused in words true for it; a picked
   shot without a picture that the plan makes a post is "off" (never "waiting"), counted in the console / app.status show; a held
   picture whose file vanished skips like any row; a held row is counted apart ("1 with a picture kept but NOT in the video", the
   console's row label "held") - never as "waiting".
4. old requests: no options.ai_broll = off - no block in app.status show, pick refuses, apply touches nothing, the page panel hides;
   the plan's nofilm mark ("ai": true, gap 32) never turns AI images on by itself.
5. the page: the Style catalog upload saves options.ai_broll (few / some / anything else = 0, no field = 0), the API (info, pick,
   upload one / drop all, skip / unskip, clear, bad slugs), the form box + panel wiring in index.html, the i18n keys in 7 languages;
   (F4) a held picture: GET carries it, skip is refused, clear deletes it, and its row (the page's own code in node) has its own
   badge and line, Remove the picture, no Skip and no drop zone - the summary counts it. (2026-11-23 review) after Remove the
   picture its row is "off" - its badge and note, no prompt, Copy / Open Arena, Skip or drop zone; drop all never puts a picture
   without a number in order past it (each answered); footage again -> waiting; the held note is one sentence true for every hold,
   in the 7 languages. The reproduction (picks 3, 7, 11; shot 7 a card after the pick; three pictures without a number): none lands
   on a shot it was not made for, numbered each lands on its own; a skipped shot the same (its number answered, never passed on);
   a skipped shot the plan makes a card stays "skipped"; the drop-all zone only while a row can take a picture (node).
6. docs: What's new on top (plain words, beta, "coming soon"), the member guide, CLAUDE.md's section (Claude never logs in)."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, io, json, os, shutil, socket, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="yta_aibroll_selftest_")
os.environ["YTA_AUTOPILOT_DIR"] = os.path.join(TMP, "autopilot")
os.environ["YTA_NO_AUTOPILOT"] = "1"                   # no background loop when app.server is imported
PROJ = os.path.join(TMP, "projects"); os.makedirs(PROJ)


def _no_net(*a, **k):
    raise RuntimeError("a network call in the aibroll selftest")


socket.socket.connect = _no_net                        # nothing here may reach the internet (Arena above all)
socket.socket.connect_ex = _no_net
socket.create_connection = _no_net
socket.getaddrinfo = _no_net

from PIL import Image                                  # noqa: E402
from studio import aibroll as AB                       # noqa: E402
AB.PROJ = PROJ

N, FAILED = [0], []
KEEP_GOING = os.environ.get("AB_ALL") == "1"


def ok(cond, what):
    N[0] += 1
    if not cond:
        if KEEP_GOING:
            FAILED.append(what); print(f"  FAIL {what}"); return False
        shutil.rmtree(TMP, ignore_errors=True)
        raise SystemExit(f"FAILED: {what}")
    return True


def shot(i, must, kind="video", dur=5.0, **kw):
    return {"id": i, "start": (i - 1) * dur, "end": i * dur, "kind": kind, "must_show": must, "queries": [must], "overlays": [], **kw}


def never(s, line=""):
    return AB.judge(s, line)[2]


# ------------------------------------------------------------------ 1. picking
print("1. picking")
GOOD = [("medieval village at dawn, smoke from chimneys", "In the 13th century, villages like this had no clocks at all."),
        ("white blood cells attacking a virus inside the bloodstream", "Your immune system sends cells to destroy the virus."),
        ("a black hole bending the light of stars", "Nothing escapes a black hole."),
        ("a futuristic city in the year 2100", "By 2100, cities could look completely different."),
        ("woolly mammoths crossing ice age tundra", "Twenty thousand years ago, mammoths roamed here."),
        ("an abstract maze of glowing paths", "Imagine your memory as a maze of doors."),
        ("the ocean rising over a coastal town", "What if the ice caps melted overnight?"),
        ("a cross-section of a volcano with its magma chamber", "Deep underground, the rock melts."),
        ("ancient Egypt, workers hauling stone blocks", "Thousands of years ago, the stones were dragged by hand.")]
for m, l in GOOD:
    sc, why, nv = AB.judge(shot(2, m), l)
    ok(nv is None and sc >= 2 and why, f"suits an AI image: {m} ({why}, {nv})")
BAD = [("Elon Musk on stage", "Elon Musk said the rocket would fly.", "person"),
       ("Julius Caesar crossing the Rubicon", "In 49 BC, Caesar crossed the river.", "full name in the past"),
       ("King Henry at his court", "King Henry ruled for decades in the 16th century.", "a title + name"),
       ("the company's CEO walking into the office", "The CEO knew it was over.", "a role (CEO)"),
       ("the president at a podium", "The president spoke for an hour.", "a role (president)"),
       ("a portrait of the inventor", "He had a strange face.", "portrait"),
       ("Tesla factory", "Tesla built the plant.", "brand"),
       ("a glowing Apple logo", "Apple changed everything.", "brand + logo"),
       ("McDonald's restaurant at night", "Imagine the first restaurant.", "brand with an AI cue"),
       ("news footage of the protest", "Reporters filmed the protest.", "news"),
       ("the city skyline in 2019", "In 2019 the city changed.", "a recent year"),
       ("stock chart going up", "Shares rose 40 percent.", "a number / chart"),
       ("a dollar bill", "It costs $1.07 per passenger.", "money"),
       ("CVS store front", "CVS made 402 billion.", "an acronym brand"),
       ("Bering Sea waves", "The Bering Sea is cold.", "a named place without an AI cue"),
       ("subscribe button", "Imagine if you subscribed.", "the channel talking")]
for m, l, w in BAD:
    ok(never(shot(2, m), l), f"never an AI image: {w} ({m})")
ok(not AB.judge(shot(2, "a red apple on a table"), "Imagine an apple falling.")[2], "a lower-case 'apple' is a fruit, not the brand")
ok(never(shot(2, "medieval castle", kind="card")), "never a card")
ok(never(shot(2, "medieval castle", template={"type": "globe"})), "never a template shot")
ok(never(shot(2, "medieval castle", kind="screenshot")), "never a screenshot")
ok(never(shot(2, "medieval castle", layout="inset")), "never an inset (a framed document / web page)")
ok(never(shot(2, "medieval castle", overlays=[{"type": "lower_third", "text": "x"}])), "never a shot with a name card")
ok(never({**shot(2, "medieval castle"), "end": 2.5}), "never a shot too short for a still")
ok(never(shot(2, "medieval village", ai=False), "In the 13th century."), "the planner's ai: false is never taken")
ok(AB.judge(shot(2, "a quiet street", ai=True), "")[2] is None and AB.judge(shot(2, "a quiet street", ai=True), "")[0] > 0,
   "the planner's ai: true is taken without a cue")
ok(never(shot(2, "Elon Musk", ai=True)), "the planner's ai: true never overrides a real person")
ok(AB.names("In 1347 the Black Death swept through Europe.") == ([], ["Europe"]) and AB.names("Elon Musk said it.")[0] == ["Elon Musk"],
   "names: generic capitals (Black Death) are not a name, a full name is")
# footage round 3, gap 32 (the C2 shark sample's megalodon line - its searches found only namesakes, games and today's sharks): a line
# no camera filmed is a 'past' cue in its own words, and the plan's own mark (plan_gemini.plan_nofilm: "ai": true) is taken first
for m, l in (("a megalodon hunting a whale", "Twenty million years ago the megalodon ruled these seas."),
             ("trilobites on the sea floor", "Trilobites crawled here long before the fish."),
             ("warm shallow seas over the continent", "Twenty million years ago, these seas were warmer.")):
    sc, why, nv = AB.judge(shot(2, m), l)
    ok(nv is None and "past" in why, f"gap 32: a line no camera filmed is a 'past' cue: {m} ({why}, {nv})")
# (...never a bare "extinct" / "died out" / period name: 'past' overrides the named-thing / evidence / real-subject refusals - an
# extinct volcano, a nearly extinct tiger, the Permian's oil fields and Cretaceous chalk cliffs are all filmed - the code review)
for m, l, subj in (("Kilimanjaro summit crater aerial", "Kilimanjaro is an extinct volcano.", ""),
                   ("a wild tiger in the grass", "Wild tigers could go extinct within our lifetime.", "tiger"),
                   ("a village square", "The old custom died out in the village.", ""),
                   ("oil field pumpjacks", "Drilling in the Permian slowed this year as prices fell.", ""),
                   ("chalk cliffs over the sea", "These Cretaceous chalk cliffs rise above the sea.", "")):
    sc, why, nv = AB.judge(shot(2, m), l, subj)
    ok("past" not in why and sc == 0, f"gap 32: no 'past' cue for a filmed line: {l} ({sc}, {why}, {nv})")
sc, why, nv = AB.judge(shot(2, "fossils on a rock", nofilm="deep time (ediacaran)"), "What appeared next is called the Ediacaran biota.")
ok("past" in why and nv is None, f"...while the plan's own narrow mark (nofilm) still says 'past' ({why})")

FILL = ["a calm river", "ocean waves", "a field of wheat", "rain on a window", "a forest path", "a desert road", "city traffic", "a harbour"]
shots = []
for i in range(1, 41):                                 # 40 shots: every 3rd suits an AI image, the rest are plain real footage
    if i % 3 == 0:
        shots.append(shot(i, GOOD[i % len(GOOD)][0]))
    elif i in (10, 11, 13):                            # neighbours the planner marked (10 + 11 = two in a row)
        shots.append(shot(i, "a quiet street", ai=True))
    else:
        shots.append(shot(i, FILL[i % len(FILL)]))
lines = {s["id"]: next((l for m, l in GOOD if m == s["must_show"]), "") for s in shots}
lf = lambda s: lines[s["id"]]
few, some = AB.choose(shots, "few", lf), AB.choose(shots, "some", lf)
ok(len(few) == 4 and len(some) == 10, f"few = ~10 % (4 of 40: {len(few)}), some = ~25 % (10 of 40: {len(some)})")
for name, got in (("few", few), ("some", some)):
    idx = [i for i, _s, _w in got]
    ok(all(b - a >= 2 for a, b in zip(idx, idx[1:])), f"{name}: never two in a row ({idx})")
    ok(all(AB.judge(shots[i], lf(shots[i]))[2] is None for i in idx), f"{name}: only shots that suit one")
ok({9, 10} & {i for i, *_ in some} and not ({9, 10} <= {i for i, *_ in some}), "the planner's ai: true neighbours: one of them, never both")
q = [i for i, *_ in few]
ok(q[0] < 14 and q[-1] >= 26, f"few is spread over the whole video, not bunched at the start ({q})")
ok(AB.choose(shots, 0, lf) == [] and AB.choose(shots, "off", lf) == [] and AB.choose(shots, "lots", lf) == [], "off / unknown level = nothing")
keep = AB.choose(shots, "few", lf, keep=["2"])
ok(1 in [i for i, *_ in keep], "a shot that already has a picture stays picked")
ok(AB.choose([shot(1, "Elon Musk"), shot(2, "Tesla factory")], "some") == [], "a video of only real people / brands: nothing picked")
# (gap 32, as above: the plan's own mark on a line no camera filmed)
MEGL = "Twenty million years ago the megalodon ruled these seas."
NFS = [shot(i, FILL[i % len(FILL)]) for i in range(1, 21)]
NFS[9] = shot(10, "the megalodon hunting a whale")
NFW = [{"w": w, "s": round(NFS[9]["start"] + 0.2 + k * 0.4, 2)} for k, w in enumerate(MEGL.split())]
try:
    from studio import plan_gemini as PG               # (the plan's mark: finish runs it on every plan)
    NFIDS = PG.plan_nofilm(NFS, NFW, log=lambda m: None)
except Exception as e:                                 # noqa: BLE001 - the old code has no plan_nofilm: a FAIL, never a crash
    NFIDS = f"error {type(e).__name__}"
nlf = lambda s: MEGL if s["id"] == 10 else ""
ok(NFIDS == [10] and NFS[9].get("ai") is True and "past" in AB.judge(NFS[9], MEGL)[1]
   and [i for i, *_ in AB.choose(NFS, "few", nlf)] == [9],
   f"gap 32: plan_nofilm marks the megalodon line \"ai\": true ({NFIDS}) - judged 'past', picked when AI images are on")
# (...a preference INSIDE the member's level, never a pick past it: a dinosaur script marks most of its lines - 6 of 24 on "few")
DINO = [shot(i, "a dinosaur walking on a plain", nofilm="an extinct animal (dinosaur)", nofilm_name="dinosaur", ai=True)
        if i % 4 else shot(i, FILL[i % len(FILL)]) for i in range(1, 25)]
dlf = lambda s: "The dinosaur walked across the plain." if s.get("nofilm") else ""
dfew, dsome = AB.choose(DINO, "few", dlf), AB.choose(DINO, "some", dlf)
ok(len(dfew) == 2 and len(dsome) == 6 and all(DINO[i].get("nofilm") for i, *_ in dfew + dsome)
   and len(AB.choose([dict(s, nofilm=None) if s.get("nofilm") else s for s in DINO], "few", dlf)) > len(dfew),
   f"gap 32: 18 marked lines of 24 - 'few' picks {len(dfew)} (~10 %), 'some' {len(dsome)} (~25 %), the marked lines first; a "
   f"planner's own \"ai\": true without the mark still overrides the level")

# bug mwmdsbce (2026-11-21, + its review): a REAPED style - and the style packs with a base shot - puts its OWN FOOTAGE SHOT template
# on EVERY footage shot (a reaped <id>_shot, Deep Wild's deep_wild_footage ...): each one was refused as a "card / template" shot
# and pick found nothing, not even a shot the planner marked "ai": true. Only that template is footage (plan_agents.base_templates,
# the classifier of the graphics quota and hf_build: the reaper's base wording) - never one that merely draws the shot's own
# picture: a page, a post, a name card, a document, framed evidence (the review: 85 pack templates passed by their media slot, 42
# of them GTA frames); the 12 catalog styles' templates stay refused - their picks unchanged
print("1b. a reaped style's own footage shot (bug mwmdsbce)")
ok([i for i, *_ in few] == [9, 12, 20, 32] and [i for i, *_ in some] == [2, 5, 9, 12, 17, 20, 26, 29, 32, 38]
   and [i for i, *_ in keep] == [1, 9, 12, 20] and [i for i, *_ in dfew] == [0, 12] and [i for i, *_ in dsome] == [0, 4, 8, 12, 16, 20],
   "the plans above pick exactly what they picked before the fix (pinned)")
from studio import motion as M, user_styles as U, styles as S        # noqa: E402
RSID = "zzab_reel"                                      # a reaped style of the test's own (never a member's), in the temp folder
RTHEME = '''
THEME = {"accent": "#C8A24A", "css": ""}
def zzab_reel_shot(ctx, t0, dur, bg=None, trans="cut", tv=False, credit=""):
    """a footage / photo shot full frame"""
def zzab_reel_plate(ctx, t0, dur, src=None, credit="", tilt=-2):
    """the clip on a framed plate"""
def zzab_reel_inset(ctx, t0, dur, img=None, glow=0.4):
    """the photo inset on a dark stage"""
def zzab_reel_tag(ctx, t0, dur, src=None, name="", role=""):
    """the clip with a name tag"""
def zzab_reel_map(ctx, t0, dur, center, span, route=()):
    """light minimal map: center [lon, lat], span (degrees wide)"""
def zzab_reel_title(ctx, t0, dur, text, kicker=None):
    """big words of the narrator on a black page"""
def zzab_reel_pair(ctx, t0, dur, img_a, img_b, bg=None):
    """two photos side by side over the footage"""
def zzab_reel_push(ctx, t0, dur, src=None):
    """a push-in from the shot before into this one"""
zzab_reel_push.pic_fill = {"src": "before"}
def zzab_reel_recreate(ctx, t0, dur, what, src=None):
    """a recreation clip made by hand first"""
zzab_reel_recreate.hand_only = True
TEMPLATES = [zzab_reel_shot, zzab_reel_plate, zzab_reel_inset, zzab_reel_tag, zzab_reel_map, zzab_reel_title, zzab_reel_pair,
             zzab_reel_push, zzab_reel_recreate]
STYLE = {"name": "ZZAB Reel", "niche": "test", "formats": ["long"], "shot_len": "3-5", "plan": {"burns": 0},
 "planner": "STYLE: ZZAB REEL (test)\\n"
            '- On EVERY footage / photo shot: {{"type":"zzab_reel_shot","trans":"cut","tv":true,"credit":"<SOURCE>"}} - the old-TV '
            'frame, dissolves ("trans":"dissolve")\\n'
            '- {{"type":"zzab_reel_plate","credit":"<SOURCE>"}} evidence, framed; {{"type":"zzab_reel_inset"}} a photo on a dark stage; '
            '{{"type":"zzab_reel_tag","name":"<NAME>","role":"<ROLE>"}} a person named on their first appearance\\n'
            '- {{"type":"zzab_reel_map","center":[lon,lat],"span":<deg>}} where it went; {{"type":"zzab_reel_title","text":"<WORDS>"}} '
            'the turn line; {{"type":"zzab_reel_pair","img_a":"<photo>","img_b":"<photo>"}} two things compared\\n'
            '- {{"type":"zzab_reel_push"}} into a new place; {{"type":"zzab_reel_recreate","what":"<the scene>"}} a recreation\\n'}
'''
saved_us = U.DIR
U.DIR = os.path.join(TMP, "user_styles")                # (until the end of 1b: styles.get finds the test style - and never a member's)
os.makedirs(os.path.join(U.DIR, RSID))
open(os.path.join(U.DIR, RSID, "theme.py"), "w", encoding="utf-8").write(RTHEME)
json.dump({"id": RSID, "name": "ZZAB Reel", "niche": "test", "status": "ready", "created": 1, "files": []},
          open(os.path.join(U.DIR, RSID, "request.json"), "w", encoding="utf-8"))
with contextlib.redirect_stdout(io.StringIO()):
    U.register(M)
BF = getattr(AB, "base_footage", None) or (lambda sid: set())      # (the code before the review has none: a FAIL, never a crash)
BASE_R = BF(RSID)
ok(BASE_R == {"zzab_reel_shot"}, f"the test style's own footage shot is its base shot - the reaper's 'On EVERY footage / photo shot' "
   f"(plan_agents.base_templates) - and only it ({sorted(BASE_R)})")
CUE = GOOD[2]                                           # ("a black hole bending the light of stars", "Nothing escapes a black hole.")
FRAME = "its template is not the style's own footage shot"


def tj(tp, base, **kw):
    """judge a shot with this template on the cue line, the video's style's base footage templates = base"""
    try:
        return AB.judge(shot(2, CUE[0], template=tp, **kw), CUE[1], "", base)
    except TypeError:                                   # (the old judge takes no base: a FAIL, never a crash)
        return 0, [], "no base"


W1 = {"type": "zzab_reel_shot", "trans": "dissolve", "tv": True, "credit": "<SOURCE>"}
sc, why, nv = tj(W1, BASE_R)
ok(nv is None and why == ["space"] and sc == 2, f"its base shot on a cue line is judged like a plain footage shot ({sc}, {why}, {nv})")
ok(tj(W1, BASE_R, ai=True, must_show="a quiet street", queries=["a quiet street"]) == (3, ["space"], None)
   and AB.judge(shot(2, "a quiet street", ai=True, template=W1), "", "", BASE_R)[:2] == (1, ["planner"]),
   "the planner's \"ai\": true on its base shot is taken (it was refused as a template)")
REF = [{"type": "zzab_reel_plate", "credit": "<SOURCE>"}, {"type": "zzab_reel_inset"},
       {"type": "zzab_reel_tag", "name": "<NAME>", "role": "<ROLE>"}, {"type": "zzab_reel_map", "center": [12, 41], "span": 8},
       {"type": "zzab_reel_title", "text": "what if"}, {"type": "zzab_reel_pair", "img_a": "media:3", "img_b": "media:4"},
       {"type": "zzab_reel_push"}, {"type": "zzab_reel_recreate", "what": "a black hole"}, {"type": "zzab_reel_nope"},
       {"type": ""}, {"credit": "x"}]
bad = [tp.get("type") for tp in REF if not str(tj(tp, BASE_R)[2] or "").startswith(FRAME)]
ok(not bad, f"every other template of the style is refused on a cue line, whatever its media slot: a framed plate / a dark inset "
   f"(evidence, framed), a name tag (a person card - a <NAME> too), a map, a title page, two photos, a push-in from the shot "
   f"before, a hand plan, an unknown type ({bad})")
ok(str(tj(W1, set())[2] or "").startswith(FRAME), "its base shot without the style's base set (another style's video, none): "
   "refused as any template")
ok(tj(W1, BASE_R, kind="card")[2] and tj(W1, BASE_R, layout="inset")[2] and tj(W1, BASE_R, ai=False)[2] == "the planner said no"
   and tj(W1, BASE_R, overlays=[{"type": "lower_third", "text": "x"}])[2],
   "its base shot still never: a card, an inset (a framed document / web page), \"ai\": false, a name card on it")
DWB = BF("deep_wild")
ok(tj({"type": "deep_wild_footage", "label": "ELON MUSK"}, DWB)[2] and tj({"type": "deep_wild_footage", "label": "TESLA"}, DWB)[2]
   and tj({"type": "deep_wild_footage", "label": "<PLACE>"}, DWB)[2] is None and tj({"type": "deep_wild_footage"}, DWB)[2] is None,
   "the words a base shot prints read like the line's: a real person's name, a brand - never (a <placeholder> is no word)")
TDB = BF("teal_dossier")
ARCH = "its frame dresses it as dated archive footage"
ok(str(tj({"type": "teal_dossier_footage", "mode": "archive", "year": "1969"}, TDB)[2] or "").startswith(ARCH)
   and str(tj({"type": "teal_dossier_footage", "mode": "archive", "year": "<YYYY>"}, TDB)[2] or "").startswith(ARCH)
   and str(tj({"type": "teal_dossier_footage", "mode": "grade", "year": 1969}, TDB)[2] or "").startswith(ARCH)
   and str(tj({"type": "zzab_reel_shot", "date": "12 MAY 1961"}, BASE_R)[2] or "").startswith(ARCH)
   and tj({"type": "teal_dossier_footage", "mode": "grade", "year": "<YYYY>"}, TDB)[2] is None
   and tj({"type": "teal_dossier_footage", "mode": "faded"}, TDB)[2] is None,
   "a base shot dressed as a dated record never: Teal Dossier's archive mode (greyscale, a year stamp), any real year / date stamp - "
   "an AI picture there reads as real archive footage; its grade / faded looks and a <placeholder> year stay footage")
# the review's list: real pack templates that draw the shot's own picture - pages, posts, name cards, documents, framed evidence, a
# stat, a chart, GTA frames - with plausible words on a cue line: each one refused by the frame rule, and ONLY by it (judged with
# itself as the base, the same shot passes: its words name no one - the media-slot rule took them all)
PACK_NO = {
    "red_protocol": [{"type": "red_protocol_page", "site": "The Verge", "headline": "what a black hole does to light"},
                     {"type": "red_protocol_page3d", "site": "The Verge", "headline": "black holes, explained"},
                     {"type": "red_protocol_doc", "title": "a survey of the sky", "subtitle": "Technical report"},
                     {"type": "red_protocol_post", "handle": "@sama", "text": "black holes are wild"},
                     {"type": "red_protocol_name_tag", "name": "Sam", "role": "OpenAI CEO"}],
    "teal_dossier": [{"type": "teal_dossier_social", "handle": "@sama", "text": "black holes are wild"},
                     {"type": "teal_dossier_stage_doc", "title": "the survey"},
                     {"type": "teal_dossier_quote", "lines": ["nothing escapes it"], "source": "the speaker"},
                     {"type": "teal_dossier_stage_cards", "imgs": ["media:3", "media:4"], "names": ["the first", "the second"]},
                     {"type": "teal_dossier_stage_cutout", "imgs": ["media:3", "media:4"]}],
    "wartech": [{"type": "wt_person", "img": "media:3", "name": "the astronomer", "title": "the first to see it"},
                {"type": "wt_hero", "img": "media:3", "headline": "the telescope"}],
    "redmap": [{"type": "rm_document", "img": "media:3", "size": [1200, 1600], "cams": [], "marks": []},
               {"type": "rm_archive", "img": "media:3", "name": "the observatory", "sub": "where it was seen"},
               {"type": "rm_targets", "img": "media:3", "size": [1920, 1080], "targets": [], "rings_at": [], "x_at": [], "names": [],
                "count": 3, "count_label": "stars", "count_at": 1.0}],
    "parallax_archive": [{"type": "parallax_archive_prop", "src": "media:3"}],
    "apex_tier": [{"type": "apex_tier_framed", "credit": "Natural History Museum"},
                  {"type": "apex_tier_source", "text": "a star that collapsed on itself", "title": "abstract"},
                  {"type": "apex_tier_size_chart", "subject_name": "a black hole"}],
    "dispatch": [{"type": "dp_kinetic", "words": [["nothing", 0.2], ["escapes", 0.5]]}],
    "footy_prime": [{"type": "fn_quote", "bg": "media:3", "words": [["nothing", 0.2], ["escapes", 0.5]]}],
    "deep_wild": [{"type": "deep_wild_stat", "value": 40, "unit": "billion", "sub": "times the sun"},
                  {"type": "deep_wild_inset", "credit": "a real photo"}],
    "gta_guide": [{"type": "gta_guide_card", "label": "the screenshot"}],
    "gta_reveal": [{"type": "gta_reveal_source", "outlet": "the newswire", "headline": "a black hole on the map"}],
    "gta_atlas": [{"type": "gta_atlas_scan"}, {"type": "gta_atlas_radar"}]}
PACK_YES = {"apex_tier": {"type": "apex_tier_clip", "credit": "NASA / JPL-Caltech"}, "deep_wild": {"type": "deep_wild_footage"},
            "footy_prime": {"type": "fn_footage"}, "parallax_archive": {"type": "parallax_archive_layers"},
            "red_protocol": {"type": "red_protocol_footage", "scan": True}, "teal_dossier": {"type": "teal_dossier_footage"}}
PB = {sid: BF(sid) for sid in set(PACK_NO) | set(PACK_YES)}
bad = [tp["type"] for sid, tps in PACK_NO.items() for tp in tps if not str(tj(tp, PB[sid])[2] or "").startswith(FRAME)]
luck = [tp["type"] for sid, tps in PACK_NO.items() for tp in tps if tj(tp, {tp["type"]})[2] is not None]
ok(not bad and not luck and sum(map(len, PACK_NO.values())) == 27,
   f"the packs' pages, posts, name cards, documents, framed evidence, a stat, a chart and GTA frames are refused in their own style's "
   f"video on a cue line - by the frame rule alone (refused: {bad}; refused by their words: {luck})")
yes = {sid: tj(tp, PB[sid]) for sid, tp in PACK_YES.items()}
ok(all(PACK_YES[sid]["type"] in PB[sid] and r_[2] is None and "space" in r_[1] for sid, r_ in yes.items()),
   f"the 6 packs' base shots are footage in their own style's video: Apex Tier, Deep Wild, Footy Prime, Parallax Archive, Red "
   f"Protocol, Teal Dossier ({ {sid: r_[2] for sid, r_ in yes.items()} })")
# (2026-11-22 review F1) Red Protocol's planner puts its red_protocol_footage on a shot ONLY to mark 4:3 archive footage (its plain
# shots carry no template): the planner's OWN example, read from its notes, on a cue line is a dated record like Teal Dossier's
# archive mode - judge refuses it (and _apply holds a picture there: 3b); the same base shot without that framing stays footage
import re                                               # noqa: E402
RPN = (S.get("red_protocol") or {}).get("planner") or ""
RPA = next((json.loads("{" + m_ + "}") for m_ in re.findall(r'\{\{("type":"red_protocol_footage"[^{}]*)\}\}', RPN)), {})
rpa_ = tj(RPA, PB["red_protocol"]) if RPA else (0, [], None)
ok(RPA == {"type": "red_protocol_footage", "fit": "contain"} and "only for 4:3 archive" in RPN and str(rpa_[2] or "").startswith(ARCH)
   and tj(dict(RPA, fit="cover"), PB["red_protocol"])[2] is None and str(tj(dict(RPA, fit=" Contain "), PB["red_protocol"])[2] or "")
   .startswith(ARCH), f"Red Protocol's 4:3 archive shot - its planner's own {RPA} - is refused on a cue line as dated archive footage "
   f"({rpa_[2]!r}); its plain framing (fit cover) stays footage")
# (2026-11-23 review) the words add's refusal and a held picture's refused Skip give the member (the page shows them as they are):
# one sentence for each reason a shot takes no AI picture, true for it - a 4:3 archive shot or "ai": false is no graphic -, never a
# template id (plain_no)
PLN = getattr(AB, "plain_no", None) or (lambda no: str(no))          # (the code before the review has none: a FAIL, never a crash)
WHY = {"ai false": tj(W1, BASE_R, ai=False)[2], "card": tj(W1, BASE_R, kind="card")[2], "inset": tj(W1, BASE_R, layout="inset")[2],
       "template": tj({"type": "zzab_reel_plate"}, BASE_R)[2], "name card": tj(W1, BASE_R, overlays=[{"type": "lower_third"}])[2],
       "archive": rpa_[2]}
PW = {k: PLN(v) for k, v in WHY.items()}
ok(all(WHY.values()) and PLN("") not in PW.values() and len(set(PW.values())) == 5 and PW["card"] == PW["inset"]
   and not any(x in v for v in PW.values() for x in ("zzab", "red_protocol", "template", "planner"))
   and "graphic" in PW["template"] and not any("graphic" in PW[k] for k in ("ai false", "name card", "archive"))
   and "archive" in PW["archive"] and "real footage only" in PW["ai false"] and "name card" in PW["name card"],
   f"each reason a shot takes no AI picture has its own plain words, true for it - an archive shot or \"ai\": false is no graphic, "
   f"never a template id ({PW})")
CAT_T = ("film_card", "ft_inset", "stat_type", "polaroid", "chapter_word", "item_card", "cl_panel", "gh_pip", "hd_clip", "photo_pair",
         "glass_stat", "gold_counter", "year_scrub")
CATB = {x["id"]: BF(x["id"]) for x in S.STYLES}
ok(len(CATB) == 12 and not any(CATB.values()) and all(str(tj({"type": t}, set())[2] or "").startswith(FRAME) for t in CAT_T),
   "the 12 catalog styles have no base footage template: their own templates stay refused (Movie's film_card on every shot, "
   "Flight Test's ft_inset, a stat on blurred footage ...) - their picks are unchanged")
# a reaped-style video: EVERY footage shot in its base shot, no clip fetched yet, two shots the planner marked "ai": true, cue lines
# every 3rd shot - and on cue lines too: a map, two title pages, a card, two framed plates, a dark inset and a name tag
RW = {"type": "zzab_reel_shot", "trans": "cut", "tv": True, "credit": "<SOURCE>"}
EV = {4: {"type": "zzab_reel_plate", "credit": "<SOURCE>"}, 10: {"type": "zzab_reel_inset"},
      14: {"type": "zzab_reel_tag", "name": "<NAME>", "role": "<ROLE>"}, 26: {"type": "zzab_reel_plate", "credit": "<SOURCE>"}}
RS, RL = [], {}
for i in range(1, 31):
    g = GOOD[i % len(GOOD)]
    if i in (5, 20):
        RS.append(shot(i, g[0], template={"type": "zzab_reel_map", "center": [-30, 50], "span": 20})); RL[i] = g[1]
    elif i in (12, 27):
        RS.append(shot(i, g[0], template={"type": "zzab_reel_title", "text": "WHAT IF"})); RL[i] = g[1]
    elif i == 16:
        RS.append(shot(i, g[0], kind="card", template={"type": "zzab_reel_title", "text": "PART TWO"})); RL[i] = g[1]
    elif i in EV:
        RS.append(shot(i, g[0], template=dict(EV[i]))); RL[i] = g[1]
    elif i % 3 == 0:
        RS.append(shot(i, g[0], template=dict(RW))); RL[i] = g[1]
    else:
        RS.append(shot(i, FILL[i % len(FILL)], template=dict(RW), **({"ai": True} if i in (8, 22) else {}))); RL[i] = ""
rlf = lambda s: RL[s["id"]]
try:
    rfew, rsome = AB.choose(RS, "few", rlf, base=BASE_R), AB.choose(RS, "some", rlf, base=BASE_R)
except TypeError:                                       # (the old choose takes no base: a FAIL, never a crash)
    rfew = rsome = []
for name, got in (("few", rfew), ("some", rsome)):
    idx = [i for i, _s, _w in got]
    ok(idx and all(RS[i]["template"]["type"] == "zzab_reel_shot" and RS[i]["kind"] == "video" for i in idx) and {7, 21} <= set(idx)
       and all(b - a >= 2 for a, b in zip(idx, idx[1:])),
       f"a reaped-style plan ({name}): its base shots are picked - the planner's \"ai\": true ones first - never the map, a title "
       f"page, the card, a framed plate, the inset or the name tag, never two in a row ({idx})")
ok(len(rfew) == 3 and len(rsome) == 7, f"... ~10 % / ~25 % of its 29 footage shots: few {len(rfew)} (3), some {len(rsome)} (7)")
RSLUG = "_aibtest_reel_" + str(os.getpid())
RD = os.path.join(PROJ, RSLUG)
os.makedirs(RD)
rwords = {"audio": "voice.mp3", "duration": 150.0, "words": []}
for s in RS:
    for k, w in enumerate((RL[s["id"]] or "and the light kept moving").split()):
        rwords["words"].append({"w": w, "s": round(s["start"] + 0.2 + k * 0.3, 2), "e": round(s["start"] + 0.4 + k * 0.3, 2)})
for n, d in (("plan.json", {"subject": "", "style": RSID, "shots": RS}), ("words.json", rwords),
             ("job.json", {"id": "r", "slug": RSLUG, "title": "Reel", "created": 1, "status": "waiting",
                           "options": {"style": RSID, "ai_broll": "some"}})):
    json.dump(d, open(os.path.join(RD, n), "w", encoding="utf-8"), indent=1)
rst = AB.pick(RSLUG)                                   # (no sources.json: no clip fetched yet)
rpj = json.load(open(os.path.join(RD, "ai_broll", "prompts.json"), encoding="utf-8"))
rby = {str(s["id"]): s for s in RS}
ok(len(rst["picked"]) == 7 and len(rpj) == 7 and all(rby[p["id"]]["template"]["type"] == "zzab_reel_shot" for p in rst["picked"])
   and {"8", "22"} <= {p["id"] for p in rst["picked"]} and all(r["prompt"].startswith("16:9") and r["prompt"].endswith(AB.NO_EXTRA)
                                                                for r in rpj),
   f"pick on a reaped-style project (every footage shot in its base shot, no clip yet): 7 base shots + their prompts - it found "
   f"none before ({[p['id'] for p in rst['picked']]})")
U.DIR = saved_us

# ------------------------------------------------------------------ 2. prompts
print("2. prompts")
for style, want in (("documentary", "photorealistic"), ("comiclore", "comic-book"), ("sant_senior", "chalk"), (None, "photorealistic")):
    p = AB.build_prompt(shot(3, "a medieval village at dawn"), "In the 13th century the secret village hid.", style)
    ok(p.startswith("16:9") and want in p and p.endswith(AB.NO_EXTRA), f"prompt for style {style}: 16:9 first, {want}, the closing rule")
ok(AB.NO_EXTRA == "No text, no logos, no real people's faces, no watermark.", "the closing rule says no text, logos, real faces, watermark")
p = AB.build_prompt(shot(3, "medieval village footage at dawn"), "My secret plan for the channel is here.", "documentary")
ok("secret plan" not in p and "footage" not in p and "Medieval village at dawn." in p, "the script line never goes in a prompt; search words dropped")
ok("warm golden light" in p, "the style's grade is in the prompt (Documentary: warm golden light)")
p = AB.build_prompt(shot(3, "Roman soldiers marching at dusk"), "", "documentary")
ok("small anonymous figures, seen from behind or far away" in p, "people in a scene: only as small anonymous figures")
ok("anonymous" not in AB.build_prompt(shot(3, "a black hole"), "", None), "no people rule where there are no people")
ok(AB.build_prompt(shot(3, "x", ai_prompt="a glowing neuron firing"), "", None).count("A glowing neuron firing.") == 1,
   "a shot's ai_prompt (Claude's sharper words) replaces the scene")

# ------------------------------------------------------------------ 3. a fake project
print("3. a fake project")
SLUG = "_aibtest_" + str(os.getpid())
D = os.path.join(PROJ, SLUG)
os.makedirs(os.path.join(D, "media"))
plan_shots = [shot(i, FILL[i % len(FILL)]) for i in range(1, 21)]
for i in (4, 9, 15):
    plan_shots[i - 1] = shot(i, GOOD[i % len(GOOD)][0])
plan_shots[9] = shot(10, "Elon Musk at a launch")            # a real person - never
plan = {"subject": "", "style": "documentary", "shots": plan_shots}
words = {"audio": "voice.mp3", "duration": 100.0, "words": []}
for s in plan_shots:
    txt = next((l for m, l in GOOD if m == s["must_show"]), "and then the water kept moving")
    for k, w in enumerate(txt.split()):
        words["words"].append({"w": w, "s": round(s["start"] + 0.2 + k * 0.3, 2), "e": round(s["start"] + 0.4 + k * 0.3, 2)})
reg = {str(s["id"]): {"platform": "youtube", "id": f"vid{s['id']}", "title": f"Clip {s['id']}", "channel": "Some CC channel",
                      "url": f"https://www.youtube.com/watch?v=vid{s['id']}", "license": "cc", "file": f"media/shot_{s['id']}.mp4",
                      "from": 1, "to": 6, "kind": "video"} for s in plan_shots}
job = {"id": "x", "slug": SLUG, "title": "Test", "created": 1, "status": "waiting", "options": {"style": "documentary", "ai_broll": "some"}}
for n, d in (("plan.json", plan), ("words.json", words), ("sources.json", reg), ("job.json", job)):
    json.dump(d, open(os.path.join(D, n), "w", encoding="utf-8"), indent=1)
for s in plan_shots:
    open(os.path.join(D, "media", f"shot_{s['id']}.mp4"), "wb").write(b"0")
open(os.path.join(D, "CREDITS.md"), "w", encoding="utf-8").write("# Credits\n\n## Footage (YouTube)\n- Clip 1 - Some CC channel\n")
REG0 = json.load(open(os.path.join(D, "sources.json"), encoding="utf-8"))

st = AB.pick(SLUG)
ids = [p["id"] for p in st["picked"]]
ok(st["level"] == "some" and ids and "10" not in ids and set(ids) <= {"4", "9", "15"}, f"pick: the AI-suited shots only, never the real person ({ids})")
ok(ids == ["4", "9", "15"], f"... exactly the picks it made before the reaped-style fix (bug mwmdsbce: pinned) ({ids})")
ok([p["n"] for p in st["picked"]] == list(range(1, len(ids) + 1)), "the picks are numbered 1, 2, 3 in timeline order")
pj = json.load(open(os.path.join(D, "ai_broll", "prompts.json"), encoding="utf-8"))
pt = open(os.path.join(D, "ai_broll", "prompts.txt"), encoding="utf-8").read()
ok(len(pj) == len(ids) and all(r["prompt"].startswith("16:9") for r in pj) and "01  (shot" in pt and "arena.ai" in pt,
   "prompts.json + a numbered prompts.txt (01, 02 ...) with the Arena link")
ok(all(r["line"] for r in pj), "each pick carries its line of script (for the page, not the prompt)")
S1, S2 = ids[0], ids[1]


def picture(path, w, h, fmt="JPEG"):
    Image.new("RGB", (w, h), (40, 90, 160)).save(path, fmt)
    return path


sq = picture(os.path.join(TMP, "square.png"), 1024, 1024, "PNG")
r = AB.add(SLUG, S1, sq, model="gpt-image-1")
with Image.open(os.path.join(D, *r["file"].split("/"))) as im:
    size1 = im.size
ok(r["file"].startswith(f"media/ai_shot_{S1}_") and size1 == (1920, 1080) and r["fit"] == "blur", "a square picture -> 1920x1080 on a blurred copy of itself (and it says so)")
wide = picture(os.path.join(TMP, "02_flux-1.1-pro_wide.jpg"), 1536, 1024)
r2 = AB.add(SLUG, S2, wide)
with Image.open(os.path.join(D, *r2["file"].split("/"))) as im:
    size2 = im.size
ok(r2["fit"] == "trim" and size2 == (1920, 1080), "a 3:2 picture is trimmed to 1920x1080")
reg = json.load(open(os.path.join(D, "sources.json"), encoding="utf-8"))
pl = json.load(open(os.path.join(D, "plan.json"), encoding="utf-8"))
e = reg[S1]
ok(e["kind"] == "image" and e["file"] == r["file"] and e["ai"] and e["title"] == "AI image (Arena, gpt-image-1), made by the channel",
   "the picture is the shot's media now, credited 'AI image (Arena, <model>), made by the channel'")
ok(reg[S2]["model"] == "flux-1.1-pro", "the model is read from the file name when Arena's name has it")
ok(next(s for s in pl["shots"] if str(s["id"]) == S1)["kind"] == "image", "the plan shot becomes an image shot (the style's photo treatment)")
stt = AB.load_state(SLUG)
ok(stt["real"][S1] == REG0[S1] and stt["kind_was"][S1] == "video", "the real clip and the old kind are kept to put back")
ok(all(reg[k] == REG0[k] for k in REG0 if k not in (S1, S2)), "every other shot's footage is untouched")
cr = open(os.path.join(D, "CREDITS.md"), encoding="utf-8").read()
ok(cr.startswith("# Credits\n\n## Footage (YouTube)\n- Clip 1") and "## AI images (beta)" in cr
   and f"- Shot {S1}: AI image (Arena, gpt-image-1), made by the channel" in cr, "CREDITS.md: the AI lines in their own block, the rest untouched")
before = open(os.path.join(D, "sources.json"), encoding="utf-8").read()
AB.apply(SLUG); AB.apply(SLUG)
ok(open(os.path.join(D, "sources.json"), encoding="utf-8").read() == before
   and open(os.path.join(D, "CREDITS.md"), encoding="utf-8").read() == cr, "apply is idempotent (sources.json and CREDITS.md stay the same)")
reg = json.load(open(os.path.join(D, "sources.json"), encoding="utf-8"))
reg[S1] = {**REG0[S1], "id": "replaced", "title": "A newer clip"}       # a footage replace / fill rewrote the shot
json.dump(reg, open(os.path.join(D, "sources.json"), "w", encoding="utf-8"))
AB.apply(SLUG)
reg = json.load(open(os.path.join(D, "sources.json"), encoding="utf-8"))
ok(reg[S1]["ai"] and AB.load_state(SLUG)["real"][S1]["id"] == "replaced", "after a footage replace the picture comes back (the new clip kept as the real one)")

from app import jobs                                   # noqa: E402
jobs.PROJ = PROJ
jobs.credits({"slug": SLUG, "id": "x"})
cmd = open(os.path.join(D, "CREDITS.md"), encoding="utf-8").read()
ok("made by the channel" in cmd, "the page pipeline's credits list the AI pictures too")
open(os.path.join(D, "CREDITS.md"), "w", encoding="utf-8").write(cr)

with contextlib.redirect_stdout(io.StringIO()):
    rc_bad = AB.main(["add", SLUG, "10", sq])
ok(rc_bad == 1, "add refuses a shot that is not an AI image shot (the real person)")
gif = os.path.join(TMP, "anim.gif"); Image.new("RGB", (800, 450)).save(gif, "GIF")
for what, src in (("a GIF", gif), ("not a picture", b"hello, not a picture" * 20), ("too small", open(picture(os.path.join(TMP, "tiny.jpg"), 100, 60), "rb").read())):
    try:
        AB.add(SLUG, ids[-1], src); got = "added"
    except AB.AiError as e:
        got = str(e)
    ok(got != "added" and "Traceback" not in got, f"add refuses {what}: {got[:70]}")
ok(AB.clear(SLUG, S2) is True and not os.path.exists(os.path.join(D, *r2["file"].split("/"))), "clear removes the picture")
reg = json.load(open(os.path.join(D, "sources.json"), encoding="utf-8"))
pl = json.load(open(os.path.join(D, "plan.json"), encoding="utf-8"))
ok(reg[S2] == REG0[S2] and next(s for s in pl["shots"] if str(s["id"]) == S2)["kind"] == "video", "clear puts the real footage and the kind back")
ok(f"Shot {S2}:" not in open(os.path.join(D, "CREDITS.md"), encoding="utf-8").read(), "clear takes its credit line out")
AB.clear(SLUG, S2, skip=True)
s_ = AB.status(SLUG)
ok({r["id"]: r["state"] for r in s_["picked"]}[S2] == "skipped" and s_["done"] == 1, "skip = keep real footage (it stops waiting)")
AB.unskip(SLUG, S2)
ok({r["id"]: r["state"] for r in AB.status(SLUG)["picked"]}[S2] == "waiting", "unskip = waiting for a picture again")
pk = [{"n": 1, "id": "4"}, {"n": 2, "id": "9"}, {"n": 3, "id": "15"}]
ok(AB.match_files(["02_a.png", "01-b.webp", "03 c.jpg"], pk) == {"02_a.png": "9", "01-b.webp": "4", "03 c.jpg": "15"}, "drop all: by the prompt number")
ok(AB.match_files(["shot15.jpg", "zz.jpg", "aa.jpg"], pk) == {"shot15.jpg": "15", "aa.jpg": "4", "zz.jpg": "9"}, "drop all: shotNN, then the rest in name order")
ok(AB.match_files(["x.jpg", "y.jpg"], pk, have=["4"]) == {"x.jpg": "9", "y.jpg": "15"}, "drop all: in order to the shots still without a picture")
ok(AB.match_files(["a.jpg", "b.jpg", "c.jpg", "d.jpg"], pk).get("d.jpg") is None, "drop all: more pictures than shots - the extra one is left out")
# (2026-11-23 review, defect 1) the page's drop all - match_drop over status' rows: prompts.txt lists every pick, so a picture
# without a number never goes in order past a shot that takes no AI picture now ("off") or is skipped - each is answered in plain
# words; a numbered one still goes to its own shot; a skipped shot's number or shotNN is answered - never passed on - and so is a
# second picture named for one shot; a gap after every waiting shot, a picture or a held one keep the in-order match


def drow(n, sid, state):
    held = state == "held"
    return {"n": n, "id": sid, "state": "waiting" if held else state, "file": "media/ai.jpg" if held or state == "picture" else None,
            "held": "a post now" if held or state == "off" else ""}


MD = getattr(AB, "match_drop", None) or (lambda names, rows: ({}, {}))    # (the code before the review has none: a FAIL, never a crash)
ABC = ["arena_a.png", "arena_b.png", "arena_c.png"]
OFF7 = [drow(1, "3", "waiting"), drow(2, "7", "off"), drow(3, "11", "waiting")]
p_, w_ = MD(ABC, OFF7)
ok(p_ == {} and sorted(w_) == ABC and all("(01_, 02_ ...)" in v and "shot 7 takes no AI picture now, so the order is not clear" in v
                                          for v in w_.values()),
   f"drop all: pictures without a number never go in order past a shot that takes no AI picture now - each is answered "
   f"({w_.get('arena_b.png')!r})")
p_, w_ = MD(["03_c.png", "01_a.png", "02_b.png"], OFF7)
ok(p_ == {"01_a.png": "3", "02_b.png": "7", "03_c.png": "11"} and not w_,
   f"...numbered ones still go each to its own shot (add() refuses the one that takes none now, in plain words) ({p_})")
SK7 = [drow(1, "3", "waiting"), drow(2, "7", "skipped"), drow(3, "11", "waiting")]
SKW = "Shot 7 keeps its real footage (skipped) - press Use an AI image after all on its row first."
p_, w_ = MD(["02_cells.png", "shot7.jpg", "01_a.png"], SK7)
p2_, w2_ = MD(ABC, SK7)
ok(p_ == {"01_a.png": "3"} and w_ == {"02_cells.png": SKW, "shot7.jpg": SKW} and p2_ == {} and len(w2_) == 3
   and all("shot 7 keeps its real footage (skipped), so the order is not clear" in v for v in w2_.values()),
   f"...a skipped shot (already on main): its number and its shotNN are answered - never passed on (main gave 02_cells.png to shot "
   f"3) - and pictures without a number are answered too ({w_.get('02_cells.png')!r})")
p_, w_ = MD(["03_x.png", "shot11.png", "a.png"], [drow(1, "3", "waiting"), drow(2, "7", "waiting"), drow(3, "11", "skipped")])
ok(p_ == {"a.png": "3"} and all("Shot 11 keeps its real footage (skipped)" in w_.get(k, "") for k in ("03_x.png", "shot11.png")),
   f"...a second picture named for a skipped shot after every waiting one is never passed on in order either ({p_}, {w_})")
p_, w_ = MD(["01_a.png", "01_b.png", "x.png"], [drow(1, "3", "waiting"), drow(2, "7", "waiting")])
ok(p_ == {"01_a.png": "3", "x.png": "7"} and "Another picture you dropped goes to shot 3" in w_.get("01_b.png", ""),
   f"...a second picture with the same prompt number goes to no other shot ({p_}, {w_.get('01_b.png')!r})")
p_, w_ = MD(["shot11.png", "01_shot11_v2.png"], [drow(1, "3", "waiting"), drow(2, "7", "waiting"), drow(3, "11", "waiting")])
ok(p_ == {"shot11.png": "11"} and "Another picture you dropped goes to shot 11" in w_.get("01_shot11_v2.png", ""),
   f"...a picture whose first named shot (shot11) is taken never moves on to its prompt number's shot 3 (2026-11-24 review) "
   f"({p_}, {w_.get('01_shot11_v2.png')!r})")
p_, w_ = MD(["b.png", "a.png", "c.png"], [drow(1, "3", "waiting"), drow(2, "7", "waiting"), drow(3, "11", "off")])
p2_, w2_ = MD(["x.png"], [drow(1, "3", "picture"), drow(2, "7", "held"), drow(3, "11", "waiting")])
ok(p_ == {"a.png": "3", "b.png": "7"} and not w_ and p2_ == {"x.png": "11"} and not w2_,
   f"...in order as before when no such shot comes before a waiting one (one after them; a picture or a held one: no gap) "
   f"({p_}, {p2_})")
st2 = AB.pick(SLUG)
ok(S1 in [p["id"] for p in st2["picked"]] and os.path.isfile(os.path.join(D, *r["file"].split("/"))), "pick again keeps the shot that has a picture")
r3 = AB.add(SLUG, S1, wide)
ok(r3["file"] != r["file"] and not os.path.exists(os.path.join(D, *r["file"].split("/"))) and os.path.isfile(os.path.join(D, *r3["file"].split("/"))),
   "a new picture for the same shot: a new file, the old one removed")
# (2026-11-22 review F8) the credit names where the picture was made - the frame's own source line too (frame_credit reads the
# entry): add --via chatgpt; the page's drops and add without --via are Arena's, as before
with contextlib.redirect_stdout(io.StringIO()):
    rc_gpt = AB.main(["add", SLUG, S2, sq, "--via", "chatgpt"])
reg = json.load(open(os.path.join(D, "sources.json"), encoding="utf-8"))
cr8 = open(os.path.join(D, "CREDITS.md"), encoding="utf-8").read()
fc8 = {"credit": "NASA / JPL-Caltech"}
AB.frame_credit(fc8, {"credit": None}, reg[S2])
GPT = "AI image (ChatGPT, GPT image), made by the channel"
ok(rc_gpt == 0 and reg[S2]["title"] == GPT and "ChatGPT" in reg[S2]["license"] and AB.load_state(SLUG)["files"][S2]["via"] == "chatgpt"
   and f"- Shot {S2}: {GPT}" in cr8 and fc8["credit"] == GPT and reg[S1]["title"].startswith("AI image (Arena"),
   f"add --via chatgpt: credited '{GPT}' in sources.json, CREDITS.md and the frame's source line - the Arena picture keeps its own")
try:
    AB.add(SLUG, S2, sq, via="midjourney"); got = "added"
except AB.AiError as e:
    got = str(e)
ok(AB.credit("gpt-image-1", "chatgpt") == "AI image (ChatGPT, gpt-image-1), made by the channel"
   and AB.credit("flux-1.1-pro") == "AI image (Arena, flux-1.1-pro), made by the channel" and AB.credit() == "AI image (Arena), made by the channel"
   and AB.credit("", None) == "AI image (Arena), made by the channel" and "arena or chatgpt" in got and reg == json.load(open(os.path.join(D, "sources.json"), encoding="utf-8")),
   f"the credit: ChatGPT's model when named, Arena's as before (an old picture without 'via' too); another --via is refused: {got[:80]}")
AB.clear(SLUG, S2)                                      # (the checks below expect shot S2 without a picture, as before)

# studio.slice: the pictures go into the parts (every render path slices first)
from studio import slice as SL                         # noqa: E402
ff = shutil.which("ffmpeg")
if ff:
    aud = os.path.join(D, "voice.mp3")
    subprocess.run([ff, "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "100", "-c:a", "libmp3lame", aud], check=True)
    w = json.load(open(os.path.join(D, "words.json"), encoding="utf-8")); w["audio"] = aud
    json.dump(w, open(os.path.join(D, "words.json"), "w", encoding="utf-8"))
    reg = json.load(open(os.path.join(D, "sources.json"), encoding="utf-8")); reg[S1] = REG0[S1]   # as if a fill overwrote it again
    json.dump(reg, open(os.path.join(D, "sources.json"), "w", encoding="utf-8"))
    cwd = os.getcwd(); os.chdir(TMP)
    try:
        with contextlib.redirect_stdout(io.StringIO()) as out:
            SL.slice_project(SLUG, 2)
    finally:
        os.chdir(cwd)
    parts = {}
    for k in (1, 2):
        parts.update(json.load(open(os.path.join(PROJ, f"{SLUG}_p{k}", "sources.json"), encoding="utf-8")))
    ok(parts[S1].get("ai") and "AI images (beta)" in out.getvalue(), "studio.slice puts the picture into the render parts (and says so)")
else:
    print("  (no ffmpeg: the slice check is skipped)")
ok("aibroll.apply(slug)" in open(os.path.join(ROOT, "studio", "slice.py"), encoding="utf-8").read(), "studio.slice calls aibroll.apply before every render")

# ------------------------------------------------------------------ 3b. an AI picture in a style's frame (bug mwmdsbce review)
# the base shots the fix opens print a source line (Apex Tier's apex_tier_clip: credit = "where the footage / picture comes from";
# every reaped base shot takes a credit): on an AI picture it is the AI credit - hf_build, from the same sources.json entry as the
# picture, never the plan's "NASA / JPL-Caltech" - and a device the plan puts on a picked shot AFTER the pick (the graphics pass, the
# counter mapping, a review card) never gets the picture: apply checks the never-rules again
print("3b. an AI picture in a style's frame: its source line, a device put on it later (bug mwmdsbce review)")
import inspect, re, wave                                # noqa: E402
FC = getattr(AB, "frame_credit", None) or (lambda tp, params, entry: [])   # (the code before the review has none: a FAIL, never a crash)
EAI = AB._entry("1", {"file": "media/ai_shot_1_1.jpg", "model": "gpt-image-1"})
CRD = "AI image (Arena, gpt-image-1), made by the channel"
t1, t2, t3 = {"credit": "NASA / JPL-Caltech", "push": 1.05}, {"credit": "NASA / JPL-Caltech"}, {}
k1 = FC(t1, inspect.signature(M.apex_tier_clip).parameters, EAI)
k2 = FC(t2, inspect.signature(M.apex_tier_clip).parameters, REG0["2"])
k3 = FC(t3, inspect.signature(M.teal_dossier_quote).parameters, dict(EAI, title=""))
ok(k1 == ["credit"] and t1 == {"credit": CRD, "push": 1.05} and k2 == [] and t2 == {"credit": "NASA / JPL-Caltech"}
   and k3 == ["source"] and t3 == {"source": ""},
   f"frame_credit: on an AI picture a template's credit / source line is the picture's own credit (none: empty) - never the plan's "
   f"'NASA'; real footage keeps the plan's credit ({t1}, {t2}, {t3})")
CSLUG = "_aibtest_frame_" + str(os.getpid())            # a real page build: Apex Tier, shot 1 an AI picture, shot 2 a real photo
CDIR = os.path.join(PROJ, CSLUG)
os.makedirs(os.path.join(CDIR, "media"))
picture(os.path.join(CDIR, "media", "ai_shot_1_1.jpg"), 1920, 1080)
picture(os.path.join(CDIR, "media", "shot_2.jpg"), 1920, 1080)
with wave.open(os.path.join(CDIR, "voice.wav"), "w") as w_:
    w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(16000); w_.writeframes(b"\0\0" * 16000 * 10)
CPLAN = {"subject": "", "style": "apex_tier", "theme": "apex_tier", "motion": True, "cuts_only": True, "burns": 0, "wipes": 0,
         "glitch": False, "icons": False, "money_rain": False, "captions": False,
         "shots": [shot(1, "a black hole bending the light of stars", kind="image",
                        template={"type": "apex_tier_clip", "credit": "NASA / JPL-Caltech"}),
                   shot(2, "a spiral galaxy", kind="image", template={"type": "apex_tier_clip", "credit": "ESO / M. Kornmesser"})]}
CREG = {"1": EAI, "2": {"platform": "web", "kind": "image", "file": "media/shot_2.jpg", "title": "A spiral galaxy", "channel": "ESO",
                        "url": "https://www.eso.org/public/images/", "license": "cc-by"}}
CWORDS = {"duration": 10.0, "audio": os.path.join(CDIR, "voice.wav"),
          "words": [{"w": "nothing", "s": 0.4, "e": 0.8}, {"w": "escapes", "s": 0.9, "e": 1.3}, {"w": "galaxy", "s": 5.4, "e": 5.8}]}
for n, d_ in (("plan.json", CPLAN), ("sources.json", CREG), ("words.json", CWORDS)):
    json.dump(d_, open(os.path.join(CDIR, n), "w", encoding="utf-8"), indent=1)
from studio import hf_build as HB                       # noqa: E402
cwd = os.getcwd(); os.chdir(TMP)
try:
    with contextlib.redirect_stdout(io.StringIO()) as hout:
        try:
            HB.build(CSLUG)
        except Exception as e:                          # noqa: BLE001 - said in the check, never a crash
            print(f"BUILD STOPPED {type(e).__name__}: {e}")
finally:
    os.chdir(cwd)
hlog = hout.getvalue()
cpage = open(os.path.join(CDIR, "hf", "index.html"), encoding="utf-8").read() if os.path.isfile(os.path.join(CDIR, "hf", "index.html")) else ""
ok("BUILD STOPPED" not in hlog and CRD in cpage and "NASA" not in cpage and "ESO / M. Kornmesser" in cpage
   and "apex_tier_clip's credit is the AI picture's own" in hlog,
   f"a page build: Apex Tier's base shot on an AI picture draws the AI credit, never the plan's 'NASA / JPL-Caltech' - the real "
   f"photo's frame keeps its own (ESO) - and the build log says so ({(re.findall(r'BUILD STOPPED.*', hlog) or ['built'])[0][:160]})")
# a picked Red Protocol base shot, then the plan changes it: a re-plan makes it a card, the graphics pass a social post
PSLUG = "_aibtest_red_" + str(os.getpid())
PDR = os.path.join(PROJ, PSLUG)
os.makedirs(os.path.join(PDR, "media"))
RFT = {"type": "red_protocol_footage"}
PSH = [shot(i, FILL[i % len(FILL)], template=dict(RFT)) for i in range(1, 13)]
for i in (3, 7, 11):
    PSH[i - 1] = shot(i, GOOD[i % len(GOOD)][0], template=dict(RFT))
pwords = {"audio": "voice.mp3", "duration": 60.0, "words": []}
for s in PSH:
    for k, w in enumerate(next((l for m, l in GOOD if m == s["must_show"]), "and then the water kept moving").split()):
        pwords["words"].append({"w": w, "s": round(s["start"] + 0.2 + k * 0.3, 2), "e": round(s["start"] + 0.4 + k * 0.3, 2)})
PREG = {str(s["id"]): {"platform": "youtube", "id": f"r{s['id']}", "title": f"Clip {s['id']}", "channel": "Some CC channel",
                       "url": f"https://www.youtube.com/watch?v=r{s['id']}", "license": "cc", "file": f"media/shot_{s['id']}.mp4",
                       "from": 1, "to": 6, "kind": "video"} for s in PSH}
for n, d_ in (("plan.json", {"subject": "", "style": "red_protocol", "theme": "red_protocol", "shots": PSH}), ("words.json", pwords),
              ("sources.json", PREG), ("job.json", {"id": "p", "slug": PSLUG, "title": "Red", "created": 1, "status": "waiting",
                                                    "options": {"style": "red_protocol", "ai_broll": "some"}})):
    json.dump(d_, open(os.path.join(PDR, n), "w", encoding="utf-8"), indent=1)
for s in PSH:
    open(os.path.join(PDR, "media", f"shot_{s['id']}.mp4"), "wb").write(b"0")
pids = [p["id"] for p in AB.pick(PSLUG)["picked"]]
ok(pids == ["3", "7", "11"], f"pick on a Red Protocol video: its base shots with a cue line ({pids})")
P1 = pids[0] if pids else "3"
rj = lambda n: json.load(open(os.path.join(PDR, n), encoding="utf-8"))
pshot = lambda pl: next(s for s in pl["shots"] if str(s["id"]) == P1)


def replan(sid=None, **kw):
    """the plan changes shot sid (P1) after the pick (a re-plan / the graphics pass / a review card), then the next render's apply"""
    pl = rj("plan.json")
    (next(s for s in pl["shots"] if str(s["id"]) == sid) if sid else pshot(pl)).update(kw)
    json.dump(pl, open(os.path.join(PDR, "plan.json"), "w", encoding="utf-8"), indent=1)
    AB.apply(PSLUG)


pa = AB.add(PSLUG, P1, sq, model="gpt-image-1")
ok(rj("sources.json")[P1].get("ai") and pshot(rj("plan.json"))["kind"] == "image", "the picture is in its base shot")
replan(kind="card")
ok(pshot(rj("plan.json"))["kind"] == "card" and rj("sources.json")[P1] == PREG[P1],
   "a re-plan made it a card: it stays a card (never the footage kind the picture replaced) and its real clip is back")
replan(kind="video")
ok(rj("sources.json")[P1].get("ai") and pshot(rj("plan.json"))["kind"] == "image", "... footage again: the picture is back in")
replan(template={"type": "red_protocol_post", "handle": "@sama", "text": "black holes are wild"})
pst_ = AB.status(PSLUG)
prow = {r_["id"]: r_ for r_ in pst_["picked"]}.get(P1, {})
pcr = open(os.path.join(PDR, "CREDITS.md"), encoding="utf-8").read() if os.path.isfile(os.path.join(PDR, "CREDITS.md")) else ""
ok(rj("sources.json")[P1] == PREG[P1] and pshot(rj("plan.json"))["kind"] == "video"
   and os.path.isfile(os.path.join(PDR, *pa["file"].split("/"))) and P1 in AB.load_state(PSLUG)["files"],
   "the graphics pass put a social post on it: apply keeps its real clip and kind (sources.json, plan.json) - the picture stays")
ok(prow.get("state") == "waiting" and "red_protocol_post" in prow.get("held", "") and P1 in pst_.get("held", {})
   and pst_["done"] == 0 and not pst_["credits"] and f"Shot {P1}:" not in pcr,
   f"... status says why ({prow.get('held')!r}) - and no AI credit line for a picture that is not in the video")
with contextlib.redirect_stdout(io.StringIO()) as sout:
    AB.main(["status", PSLUG])
ok("no AI picture there" in sout.getvalue() and "red_protocol_post" in sout.getvalue()
   and "NOT in the video" in AB.status_block(rj("job.json")),
   "the console status and app.status show say it too: " + next((x.strip() for x in sout.getvalue().splitlines()
                                                                 if "no AI picture there" in x), "(no line)")[:160])
# (2026-11-23 review, defect 2 - already on main) the held row is counted apart, never as "waiting" (its state stays "waiting" for
# the page, which branches on r.held + r.file): 1 held + 2 waiting said "3 waiting - 1 pictures NOT in the video" and a "waiting"
# console row for a shot add() refuses
sblk_ = AB.status_block(rj("job.json"))
hl_ = next((x for x in sout.getvalue().splitlines() if x.strip().startswith(f"01  shot {P1:>4}")), "")
ok((pst_["waiting"], pst_.get("kept"), pst_["done"]) == (2, 1, 0) and prow.get("state") == "waiting"
   and "3 shots picked: 0 with a picture, 2 waiting, 1 with a picture kept but NOT in the video" in sblk_
   and "2 waiting, 0 skipped, 1 with a picture kept but NOT in the video (held)" in sout.getvalue()
   and " held " in hl_ and " waiting " not in hl_ and f"held - shot {P1}:" in sout.getvalue(),
   f"a held row is counted apart, never 'waiting' - app.status show, the console and its row label 'held' ("
   f"{sblk_.splitlines()[0].split(' - ', 1)[-1][:110]!r} / {hl_.strip()[:60]!r})")
try:
    AB.add(PSLUG, P1, wide); got = "added"
except AB.AiError as e:
    got = str(e)
ok("takes no AI picture now" in got and "a graphic in the video now" in got and "red_protocol" not in got and "template" not in got
   and rj("sources.json")[P1] == PREG[P1],
   f"add refuses a picture for it while it is a social post - in plain words, never the template's id (review F4): {got[:130]}")
try:
    AB.clear(PSLUG, P1, skip=True); got = "skipped"
except AB.AiError as e:
    got = str(e)
st_ = AB.load_state(PSLUG)
ok("keeps its real footage already" in got and P1 in st_["files"] and P1 not in st_["skipped"]
   and os.path.isfile(os.path.join(PDR, *st_["files"][P1]["file"].split("/"))),
   f"Skip never deletes a held picture (review F4: the panel showed Skip on it, and Skip deleted it) - refused, the picture kept: "
   f"{got[:120]}")
replan(template=dict(RFT))
pcr = open(os.path.join(PDR, "CREDITS.md"), encoding="utf-8").read() if os.path.isfile(os.path.join(PDR, "CREDITS.md")) else ""
ok(rj("sources.json")[P1].get("ai") and pshot(rj("plan.json"))["kind"] == "image" and not AB.load_state(PSLUG)["held"]
   and f"- Shot {P1}: {CRD}" in pcr, "its base shot again: the picture is back in, credited")
# (2026-11-22 review F1) the plan makes it Red Protocol's 4:3 archive shot - the planner's own example: _apply keeps its real clip and
# kind, the picture is held for when the shot is plain footage again, no credit line for it
replan(template=dict(RPA))
pst_ = AB.status(PSLUG)
pcr = open(os.path.join(PDR, "CREDITS.md"), encoding="utf-8").read() if os.path.isfile(os.path.join(PDR, "CREDITS.md")) else ""
ok(bool(RPA) and rj("sources.json")[P1] == PREG[P1] and pshot(rj("plan.json"))["kind"] == "video"
   and P1 in AB.load_state(PSLUG)["files"] and str(pst_["held"].get(P1) or "").startswith(ARCH) and pst_["done"] == 0
   and f"Shot {P1}:" not in pcr, f"the plan made it Red Protocol's 4:3 archive shot ({RPA}): apply keeps its real clip and kind, the "
   f"picture is held - status says why ({pst_['held'].get(P1)!r})")


def refusals(sid=None):
    """(add's refusal, a Skip's refusal) for shot sid (P1) as it is now - 'done' when not refused"""
    out = []
    for fn in (lambda: AB.add(PSLUG, sid or P1, wide), lambda: AB.clear(PSLUG, sid or P1, skip=True)):
        try:
            fn(); out.append("done")
        except AB.AiError as e:
            out.append(str(e))
    return out


# (2026-11-23 review) the words for that hold are true for it: add's refusal and Skip's say a dated archive record, never "a
# graphic" (the page's note is one sentence true for every hold: 5. reads it in the 7 languages, and draws this row)
ga_, gs_ = refusals()
st_ = AB.load_state(PSLUG)
AROW = dict({r_["id"]: r_ for r_ in pst_["picked"]}.get(P1, {}), url=f"/media/{PSLUG}/{st_['files'].get(P1, {}).get('file')}?v=1")
ok("takes no AI picture now - it is dressed as dated archive footage now" in ga_ and "keeps its real footage already - it is dressed "
   "as dated archive footage now" in gs_ and "graphic" not in ga_ + gs_ and P1 in st_["files"] and P1 not in st_["skipped"]
   and os.path.isfile(os.path.join(PDR, *st_["files"][P1]["file"].split("/"))),
   f"its refusals say why in words true for it - a dated archive record, never 'a graphic' (the picture kept): add {ga_[:120]!r} / "
   f"skip {gs_[:120]!r}")
replan(template=dict(RFT))
ok(rj("sources.json")[P1].get("ai") and pshot(rj("plan.json"))["kind"] == "image" and not AB.load_state(PSLUG)["held"],
   "...plain footage again: the picture is back in")
# ... "ai": false set after the pick is another hold that is no graphic
replan(ai=False)
pst_ = AB.status(PSLUG)
ga_, gs_ = refusals()
ok(pst_["held"].get(P1) == "the planner said no" and rj("sources.json")[P1] == PREG[P1] and P1 in AB.load_state(PSLUG)["files"]
   and "takes no AI picture now - the video's plan marks it for real footage only" in ga_ and "real footage only" in gs_
   and not any(x in ga_ + gs_ for x in ("graphic", "planner")),
   f"\"ai\": false set after the pick: the picture is held, and its refusals say so - no graphic, no 'planner': add {ga_[:110]!r} / "
   f"skip {gs_[:110]!r}")
replan(ai=None)
ok(rj("sources.json")[P1].get("ai") and not AB.load_state(PSLUG)["held"], "...the mark taken off: the picture is back in")
# (2026-11-23 review) a picked shot that never had a picture, then the plan makes it a graphic: it takes no AI picture now - no open
# "waiting" row (the page drew its prompt, Copy / Open Arena, Skip and a drop zone that add() refused) but "off" with its reason,
# counted on its own in the console and app.status show; plain footage again -> a waiting row
P2 = pids[1] if len(pids) > 1 else "7"
replan(P2, template={"type": "red_protocol_post", "handle": "@sama", "text": "black holes are wild"})
pst_ = AB.status(PSLUG)
orw = {r_["id"]: r_ for r_ in pst_["picked"]}.get(P2, {})
with contextlib.redirect_stdout(io.StringIO()) as sout:
    AB.main(["status", PSLUG])
sblk = AB.status_block(rj("job.json"))
ok(orw.get("state") == "off" and "red_protocol_post" in orw.get("held", "") and not orw.get("file") and pst_.get("off") == 1
   and (pst_["done"], pst_["waiting"]) == (1, 1) and P2 not in pst_["held"] and f"off - shot {P2}:" in sout.getvalue()
   and "1 taking no AI picture now (off)" in sout.getvalue() and "1 taking no AI picture now (none added)" in sblk,
   f"a picked shot without a picture the plan made a social post: 'off' with its reason, never 'waiting' - status "
   f"{orw.get('state')!r} {orw.get('held', '')[:60]!r}, the console and app.status show count it")
replan(P2, template=dict(RFT))
pst_ = AB.status(PSLUG)
ok({r_["id"]: r_ for r_ in pst_["picked"]}.get(P2, {}).get("state") == "waiting" and not pst_.get("off"),
   "...plain footage again: a waiting row (its prompt and drop zone)")
# (2026-11-23 review) a held picture whose file vanished: Skip works as on any row - it was refused (the held entry outlived its
# file) while status already drew no held row for it; with no picture the row takes no AI picture now ('off')
replan(template={"type": "red_protocol_post", "handle": "@sama", "text": "black holes are wild"})
vf_ = AB.load_state(PSLUG)["files"].get(P1, {}).get("file") or "?"
held_ = P1 in AB.load_state(PSLUG)["held"] and os.path.isfile(os.path.join(PDR, *vf_.split("/")))
os.remove(os.path.join(PDR, *vf_.split("/")))
vrow = {r_["id"]: r_ for r_ in AB.status(PSLUG)["picked"]}.get(P1, {})
_ga, gs_ = refusals()
st_ = AB.load_state(PSLUG)
ok(held_ and gs_ == "done" and P1 in st_["skipped"] and P1 not in st_["files"] and vrow.get("state") == "off" and not vrow.get("file")
   and P1 not in AB.status(PSLUG)["held"],
   f"a held picture whose file vanished: Skip is not refused ({gs_[:100]!r}) - skipped, its stale entry gone; its row was 'off' "
   f"({vrow.get('state')!r})")
AB.unskip(PSLUG, P1)
replan(template=dict(RFT))
vrow = {r_["id"]: r_ for r_ in AB.status(PSLUG)["picked"]}.get(P1, {})
AB.add(PSLUG, P1, sq, model="gpt-image-1")
ok(vrow.get("state") == "waiting" and not vrow.get("held") and rj("sources.json")[P1].get("ai"),
   "...plain footage again: a waiting row, and a new picture goes in")

# ------------------------------------------------------------------ 4. old requests
print("4. old requests")
OLD = "_aibtest_old_" + str(os.getpid())
OD = os.path.join(PROJ, OLD); os.makedirs(OD)
json.dump({**plan}, open(os.path.join(OD, "plan.json"), "w", encoding="utf-8"))
json.dump(REG0, open(os.path.join(OD, "sources.json"), "w", encoding="utf-8"))
json.dump({"id": "old1", "slug": OLD, "title": "Old", "created": 1, "status": "waiting", "options": {"style": "documentary"}}, open(os.path.join(OD, "job.json"), "w", encoding="utf-8"))
src0 = open(os.path.join(OD, "sources.json"), encoding="utf-8").read()
ok(AB.job_level(OLD) == 0 and AB.level_of(None) == 0 and AB.level_of(0) == 0 and AB.level_of("few") == "few", "no options.ai_broll = off")
ok(AB.status_block({"slug": OLD, "options": {}}) == "" and AB.status_block({"slug": OLD, "options": {"ai_broll": 0}}) == "",
   "app.status show prints no AI block for an old / Off request")
ok("AI IMAGES IN B-ROLL (beta): ON" in AB.status_block(job) and "never logs in to Arena" in AB.status_block(job), "... and the block (Claude never logs in) when on")
try:
    AB.pick(OLD); got = "picked"
except AB.AiError as e:
    got = str(e)
ok("off" in got, "pick refuses a request with AI images off (unless --level is given)")
ok(NFS[9].get("ai") is True and AB.choose(NFS, AB.job_level(OLD), nlf) == [],
   "gap 32: the plan's nofilm mark (\"ai\": true on the megalodon line) never turns AI images on by itself - an old / Off request "
   "picks nothing (the member's choice: the 'altered or synthetic content' label)")
ok(AB.apply(OLD) == 0 and open(os.path.join(OD, "sources.json"), encoding="utf-8").read() == src0 and not os.path.exists(os.path.join(OD, "ai_broll")),
   "apply on an old project touches nothing")
with contextlib.redirect_stdout(io.StringIO()):
    AB.main(["pick", OLD, "--level", "few"])
ok(AB.job_level(OLD) == "few", "pick --level few turns it on and saves it on the request")

# ------------------------------------------------------------------ 5. the page
print("5. the page")
from app import server                                 # noqa: E402
c = server.app.test_client()
H = {"Origin": "http://localhost"}
aud = os.path.join(TMP, "v.mp3")
open(aud, "wb").write(b"ID3" + b"\0" * 2000)
made = []
for val, want in (("few", "few"), ("some", "some"), ("0", 0), ("lots", 0), (None, 0)):
    d = {"style": "documentary", "title": f"ab {val}"}
    if val is not None:
        d["ai_broll"] = val
    d["audio"] = (open(aud, "rb"), "v.mp3")
    res = c.post("/api/upload", data=d, headers=H, content_type="multipart/form-data")
    d["audio"][0].close()
    j = res.get_json() or {}
    made.append(j.get("slug"))
    saved = json.load(open(os.path.join(PROJ, j["slug"], "job.json"), encoding="utf-8"))["options"].get("ai_broll") if j.get("slug") else "?"
    ok(res.status_code == 200 and saved == want, f"Style catalog upload ai_broll={val} -> options.ai_broll {want!r} (got {saved!r})")
g = c.get(f"/api/aibroll?slug={SLUG}").get_json()
ok(g["level"] == "some" and g["picked"] and any(r.get("url", "") and r["url"].startswith(f"/media/{SLUG}/media/ai_shot_") for r in g["picked"])
   and g["arena"] == "https://arena.ai", "GET /api/aibroll: the picks, each picture's url, the Arena link")
for bad in ("../x", "", "nope_" + SLUG, "..\\..\\Windows"):
    ok(c.get(f"/api/aibroll?slug={bad}").status_code == 400, f"GET /api/aibroll refuses the slug {bad!r}")
ok(c.post("/api/aibroll/clear", json={"slug": SLUG, "shot": S1}, headers={"Origin": "https://evil.example"}).status_code == 403,
   "a POST from another web site is refused")
w2 = ids[-1]
buf = io.BytesIO(); Image.new("RGB", (1792, 1024), (200, 100, 50)).save(buf, "PNG"); buf.seek(0)
res = c.post("/api/aibroll/upload", data={"slug": SLUG, "shot": w2, "file": (buf, "pic.png")}, headers=H, content_type="multipart/form-data")
jr = res.get_json()
ok(res.status_code == 200 and jr["results"][0].get("shot") == w2 and not jr["results"][0].get("error"), "upload one picture onto its shot")
ok(AB.load_state(SLUG)["files"][w2].get("via") == "arena"
   and json.load(open(os.path.join(D, "sources.json"), encoding="utf-8"))[w2]["title"].startswith("AI image (Arena"),
   "a picture dropped on the page is Arena's (review F8: its credit says Arena)")
AB.clear(SLUG, S1); AB.clear(SLUG, w2)
files = []
for name in ("02_second.jpg", "01_first.jpg"):
    b = io.BytesIO(); Image.new("RGB", (1920, 1080), (10, 10, 10)).save(b, "JPEG"); b.seek(0); files.append((b, name))
res = c.post("/api/aibroll/upload", data={"slug": SLUG, "file": files}, headers=H, content_type="multipart/form-data")
jr = res.get_json()
byname = {x["name"]: x.get("n") for x in jr["results"]}
ok(byname == {"02_second.jpg": 2, "01_first.jpg": 1}, f"drop all on the page: matched by number ({byname})")
res = c.post("/api/aibroll/upload", data={"slug": SLUG, "file": (io.BytesIO(b"GIF89a" + b"\0" * 300), "x.gif")}, headers=H,
             content_type="multipart/form-data")
ok(res.status_code == 200 and res.get_json()["results"][0].get("error"), "upload refuses a GIF in plain words")
ok(c.post("/api/aibroll/upload", data={"slug": SLUG}, headers=H, content_type="multipart/form-data").status_code == 400, "upload with no file = 400")
r_ = c.post("/api/aibroll/skip", json={"slug": SLUG, "shot": S2}, headers=H).get_json()
ok({x["id"]: x["state"] for x in r_["picked"]}[S2] == "skipped", "POST skip")
r_ = c.post("/api/aibroll/skip", json={"slug": SLUG, "shot": S2, "undo": True}, headers=H).get_json()
ok({x["id"]: x["state"] for x in r_["picked"]}[S2] != "skipped", "POST skip undo")
r_ = c.post("/api/aibroll/clear", json={"slug": SLUG, "shot": S1}, headers=H).get_json()
ok({x["id"]: x["state"] for x in r_["picked"]}[S1] == "waiting", "POST clear")
# (2026-11-22 review F4) the Red Protocol video's picked shot becomes a social post again: its picture is held - the panel's row says
# so (r.held + its picture's url), Skip is refused and keeps it, Remove the picture (clear) deletes it
replan(template={"type": "red_protocol_post", "handle": "@sama", "text": "black holes are wild"})
hf_ = AB.load_state(PSLUG)["files"].get(P1, {}).get("file") or "?"
g = c.get(f"/api/aibroll?slug={PSLUG}").get_json()
hrow = {x["id"]: x for x in g.get("picked") or []}.get(P1, {})
r_ = c.post("/api/aibroll/skip", json={"slug": PSLUG, "shot": P1}, headers=H)
ok(hrow.get("held") and hrow.get("url") and hrow.get("file") == hf_ and r_.status_code == 400
   and "keeps its real footage already" in (r_.get_json() or {}).get("error", "") and os.path.isfile(os.path.join(PDR, *hf_.split("/")))
   and P1 not in AB.load_state(PSLUG)["skipped"],
   f"a held picture on the page: GET gives its reason and its picture's url; POST skip is refused (400) and keeps it "
   f"({(r_.get_json() or {}).get('error', '')[:90]!r})")
r_ = c.post("/api/aibroll/clear", json={"slug": PSLUG, "shot": P1}, headers=H)
ok(r_.status_code == 200 and P1 not in AB.load_state(PSLUG)["files"] and not os.path.exists(os.path.join(PDR, *hf_.split("/")))
   and rj("sources.json")[P1] == PREG[P1], "...Remove the picture (POST clear) deletes it, the real clip stays")
# (2026-11-23 review) the row after Remove: the shot is still a social post, so it takes no AI picture now - it came back as an open
# "waiting" row (the waiting badge, the Arena prompt, Copy / Open Arena, Skip and a drop zone add() refused); now "off" with its
# reason (its row is drawn in node below); drop all in order passes it by; plain footage again -> a waiting row
g = r_.get_json() or {}
OROW = {x["id"]: x for x in g.get("picked") or []}.get(P1, {})
ok(OROW.get("state") == "off" and "red_protocol_post" in OROW.get("held", "") and not OROW.get("file") and not OROW.get("url")
   and (g.get("off"), g.get("waiting"), g.get("done")) == (1, 2, 0),
   f"after Remove the picture on a held shot: its row is 'off' with its reason - never 'waiting' ({OROW.get('state')!r}, "
   f"{OROW.get('held', '')[:60]!r}; off / waiting / done {(g.get('off'), g.get('waiting'), g.get('done'))})")
def drop(names):
    """the page's drop all on the Red Protocol video: pictures named names -> {name: (its shot, its error)}"""
    fs = []
    for name in names:
        b = io.BytesIO(); Image.new("RGB", (1920, 1080), (30, 30, 30)).save(b, "JPEG"); b.seek(0); fs.append((b, name))
    jr = c.post("/api/aibroll/upload", data={"slug": PSLUG, "file": fs}, headers=H, content_type="multipart/form-data").get_json() or {}
    return {x["name"]: (x.get("shot"), x.get("error")) for x in jr.get("results") or []}


P3 = pids[2] if len(pids) > 2 else "11"
pics = lambda: {k: v.get("orig") for k, v in AB.load_state(PSLUG)["files"].items()}
# (2026-11-23 review, defect 1) shot P1 takes no AI picture now and comes before the waiting shots: pictures without a number are
# never put in order past it - prompts.txt still lists it, so a picture made for it would land on the next shot's line with no
# error (21b403b did that): each is answered in plain words, none lands
byname = drop(["b_second.jpg", "a_first.jpg"])
ok(set(byname) == {"a_first.jpg", "b_second.jpg"} and not pics()
   and all(sh is None and f"shot {P1} takes no AI picture now, so the order is not clear" in (er or "") for sh, er in byname.values()),
   f"drop all, pictures without a number, a shot that takes no AI picture now before the waiting ones: none lands, each is "
   f"answered ({byname.get('a_first.jpg')})")
AB.clear(PSLUG, P2); AB.clear(PSLUG, P3)
replan(template=dict(RFT))
g = c.get(f"/api/aibroll?slug={PSLUG}").get_json() or {}
BROW = {x["id"]: x for x in g.get("picked") or []}.get(P1, {})
ok(BROW.get("state") == "waiting" and not BROW.get("held") and not g.get("off"),
   "...its base shot again: a waiting row (its prompt, Copy / Open Arena, Skip and drop zone back)")
# (2026-11-23 review, defect 1 - its reproduction) picks 3, 7 and 11; after the pick the plan makes shot 7 a card. prompts.txt,
# handed out at the pick, still lists 01 shot 3, 02 shot 7, 03 shot 11, and the member drops three pictures without a number, one
# made for each prompt: none may land on a shot it was not made for (21b403b put arena_b, made for shot 7, on shot 11 as 'added');
# named with their numbers, each lands on its own shot - shot 7's refused in plain words
replan(P2, kind="card")
pt_ = open(os.path.join(PDR, "ai_broll", "prompts.txt"), encoding="utf-8").read()
byname = drop(["arena_a.png", "arena_b.png", "arena_c.png"])
ok(pids == ["3", "7", "11"] and all(f"{n_:02d}  (shot {s_}," in pt_ for n_, s_ in ((1, P1), (2, P2), (3, P3))) and len(byname) == 3
   and not pics() and all(sh is None and f"shot {P2} takes no AI picture now" in (er or "") for sh, er in byname.values()),
   f"the reproduction - picks {pids}, shot {P2} a card after the pick, three pictures without a number: none lands on a shot it was "
   f"not made for, each is answered ({byname.get('arena_b.png')})")
byname = drop(["03_mammoths.png", "01_city.png", "02_cells.png"])
ok(byname.get("01_city.png") == (P1, None) and byname.get("03_mammoths.png") == (P3, None)
   and (byname.get("02_cells.png") or ("", ""))[0] == P2
   and f"Shot {P2} takes no AI picture now" in ((byname.get("02_cells.png") or ("", ""))[1] or "")
   and pics() == {P1: "01_city.png", P3: "03_mammoths.png"},
   f"...named with their numbers: each picture on its own shot - shot {P2}'s refused in plain words ({byname.get('02_cells.png')})")
# (the same lines, already on main) a skipped shot: clear(skip) never rewrites prompts.txt either - pictures without a number are
# answered the same way, and a picture named for the skipped shot (its number or shotNN) is answered, never passed on (main matched
# 02_cells.png in order as if it had no number: onto shot 3)
AB.clear(PSLUG, P1); AB.clear(PSLUG, P3)
replan(P2, kind="video")
AB.clear(PSLUG, P2, skip=True)
byname = drop(["arena_a.png", "arena_b.png", "arena_c.png"])
bn2 = drop(["02_cells.png", f"shot{P2}.png"])
SKWP = f"Shot {P2} keeps its real footage (skipped) - press Use an AI image after all on its row first."
ok(len(byname) == 3 and all(sh is None and f"shot {P2} keeps its real footage (skipped), so the order is not clear" in (er or "")
                            for sh, er in byname.values())
   and bn2 == {"02_cells.png": (None, SKWP), f"shot{P2}.png": (None, SKWP)} and not pics() and P2 in AB.load_state(PSLUG)["skipped"],
   f"...a skipped shot (already on main): pictures without a number answered, its number and its shotNN answered - never passed "
   f"on, it stays skipped ({bn2.get('02_cells.png')})")
byname = drop(["01_city.png", "03_mammoths.png"])
ok(byname == {"01_city.png": (P1, None), "03_mammoths.png": (P3, None)} and pics() == {P1: "01_city.png", P3: "03_mammoths.png"},
   "...named with their numbers, the other shots' pictures land on their own shots")
# (2026-11-23 review, defect 6) the plan makes the skipped shot a card: its row stays 'skipped' (Use an AI image after all - drawn in
# node below) - never 'off' with off_note's "its prompt comes back here"; after Use an AI image after all it is 'off' (the card),
# plain footage again: waiting
replan(P2, kind="card")
SROW = {x["id"]: x for x in (c.get(f"/api/aibroll?slug={PSLUG}").get_json() or {}).get("picked") or []}.get(P2, {})
AB.unskip(PSLUG, P2)
st1_ = {x["id"]: x["state"] for x in AB.status(PSLUG)["picked"]}.get(P2)
replan(P2, kind="video")
st2_ = {x["id"]: x["state"] for x in AB.status(PSLUG)["picked"]}.get(P2)
ok(SROW.get("state") == "skipped" and not SROW.get("file") and (st1_, st2_) == ("off", "waiting"),
   f"a skipped shot the plan makes a card stays 'skipped' - never off's 'its prompt comes back' ({SROW.get('state')!r}); after Use an "
   f"AI image after all: {st1_!r}, plain footage again: {st2_!r}")
# ... and a shot that takes no AI picture now AFTER every waiting one keeps the in-order match
AB.clear(PSLUG, P1); AB.clear(PSLUG, P3)
replan(P3, kind="card")
byname = drop(["b_second.jpg", "a_first.jpg", "c_third.jpg"])
ok(byname == {"a_first.jpg": (P1, None), "b_second.jpg": (P2, None), "c_third.jpg": (None, "no shot left for this picture")}
   and pics() == {P1: "a_first.jpg", P2: "b_second.jpg"},
   f"...a shot that takes none now AFTER every waiting one: pictures without a number go in order as before ({byname})")
AB.clear(PSLUG, P1); AB.clear(PSLUG, P2)
replan(P3, kind="video")
NEW = made[0]
os.makedirs(os.path.join(PROJ, NEW), exist_ok=True)
json.dump(plan, open(os.path.join(PROJ, NEW, "plan.json"), "w", encoding="utf-8"))
json.dump(words, open(os.path.join(PROJ, NEW, "words.json"), "w", encoding="utf-8"))
g = c.get(f"/api/aibroll?slug={NEW}").get_json()
ok(g["plan"] and not g["shots"], "a planned request with nothing picked: the page offers 'Choose the shots now'")
g = c.post("/api/aibroll/pick", json={"slug": NEW}, headers=H).get_json()
ok(g.get("picked") and g["level"] == "few", "POST pick picks the shots of a planned request")
idx = open(os.path.join(ROOT, "app", "static", "index.html"), encoding="utf-8").read()
js = open(os.path.join(ROOT, "app", "static", "aibroll.js"), encoding="utf-8").read()
ok('<div class="aibox" data-k="cat"></div>' in idx and 'AiBroll.add(fd,"cat")' in idx and '<script src="/static/aibroll.js"></script>' in idx
   and '<div id="dAi"></div>' in idx and 'AiBroll.show($("#dAi"),j)' in idx, "index.html: the form box, the field sent, the panel slot")
ok("j.kind" not in js or "job.kind" in js, "the panel hides on another desk's request (podcast, shorts ...)")
EN = json.load(open(os.path.join(ROOT, "app", "static", "i18n", "en.json"), encoding="utf-8"))
import re as _re                                        # noqa: E402
used = set(_re.findall(r"""\bth?\(\s*["'](aibroll\.[a-z0-9_.]+)["']""", js))
ok(used and used <= set(EN), f"every aibroll.* key the page uses is in en.json ({len(used)} keys)")
for lang in ("de", "es", "pt-BR", "fr", "nl", "ar"):
    L = json.load(open(os.path.join(ROOT, "app", "static", "i18n", f"{lang}.json"), encoding="utf-8"))
    ok(all(k in L and L[k] for k in EN if k.startswith("aibroll.")), f"{lang}.json has every aibroll.* key")
# (2026-11-23 review) the held picture's note is one sentence true for every hold - its shot keeps its real footage now -, never "a
# graphic" (a 4:3 archive shot, "ai": false are none), and so is the "off" row's own note - in the 7 languages
GRAPHIC = {"en": ("graphic",), "de": ("grafik",), "es": ("gráfico",), "pt-BR": ("gráfico",), "fr": ("graphique",), "nl": ("graphic",),
           "ar": ("رسم", "جرافيك")}
gbad = []
for lang, words_ in GRAPHIC.items():
    L = json.load(open(os.path.join(ROOT, "app", "static", "i18n", f"{lang}.json"), encoding="utf-8"))
    gbad += [f"{lang} {k}" for k in ("aibroll.held_note", "aibroll.off_note") if not L.get(k) or any(w in L[k].lower() for w in words_)]
ok(not gbad and EN.get("aibroll.held_note") == "This shot keeps its real footage now, so it takes no AI picture. Your picture is kept "
   "and goes back in if that changes." and EN.get("aibroll.off_note", "").startswith("This shot keeps its real footage now, so it "
                                                                                     "takes no AI picture.") and EN.get("aibroll.state.off"),
   f"the held note and the 'off' row's note: one sentence true for every hold (an archive shot too), no 'graphic' in any of the 7 "
   f"languages ({gbad})")
# (2026-11-22 review F4) the panel's row of a HELD picture (r.held: the plan changed its shot after the pick), the page's own code run
# in node: its own badge and line, Remove the picture - never Skip, no drop zone, no prompt; a waiting row and a picture's row as
# before; the summary counts the held picture as added
ok({"aibroll.state.held", "aibroll.held_note", "aibroll.state.off", "aibroll.off_note"} <= used and "const held=isHeld(r)" in js
   and "off=isOff(r)" in js,
   "the panel's row branches on r.held and on an 'off' row, each with its own badge and line (keys in the 7 languages: the checks "
   "above)")
NODE = shutil.which("node")
if NODE:
    def _part(src, a, b):
        i = src.index(a)
        return src[i:src.index(b, i)]
    rows_js = ("const t=(k,p)=>k+(p?JSON.stringify(p):'');const I18N={clock:x=>String(x)};\n" + _part(js, "const esc=", "\n") + "\n"
               + "const S={};const st=s=>S[s]||(S[s]={open:true});\n"
               + _part(js, "const isHeld=", "function body(") + _part(js, "function body(slug)", "function summary(d)")
               + _part(js, "function summary(d)", "function paint(") +
               "const A='https://arena.ai';\n"
               "const HR={id:'3',n:1,start:10,line:'a line',prompt:'the prompt',state:'waiting',held:'a post now',file:'media/ai_shot_3_1.jpg',"
               "url:'/media/s/media/ai_shot_3_1.jpg?v=1'};\n"
               "const WR={id:'4',n:2,start:20,line:'b',prompt:'p2',state:'waiting',held:'',file:null,url:null};\n"
               "const PR={id:'5',n:3,start:30,line:'c',prompt:'p3',state:'picture',held:'',file:'media/ai_shot_5_1.jpg',"
               "url:'/media/s/media/ai_shot_5_1.jpg?v=1'};\n"
               "const OR={id:'6',n:4,start:40,line:'d',prompt:'p4',state:'off',held:'a post now',file:null,url:null};\n"
               "const SR={id:'8',n:5,start:50,line:'e',prompt:'p5',state:'skipped',held:'',file:null,url:null};\n"
               # (2026-11-23 review) the API's own rows: after Remove the picture on the held post, its base shot again, an archive
               # hold, a skipped shot the plan made a card
               + "const X=" + json.dumps({"o": OROW, "b": BROW, "a": AROW, "s": SROW}) + ";\n"
               # (2026-11-23 review, defect 5) the panel's own body(): is the drop-all zone (data-drop="") drawn for these rows?
               "const zone=rs=>{S.z={data:{plan:true,shots:12,picked:rs,arena:A}};return body('z').includes('data-drop=\"\"');};\n"
               "console.log(JSON.stringify({h:rowHtml('s',HR,A),w:rowHtml('s',WR,A),p:rowHtml('s',PR,A),o:rowHtml('s',OR,A),"
               "x:Object.fromEntries(Object.entries(X).map(([k,r])=>[k,rowHtml('s',r,A)])),n:summary({picked:[HR,WR,PR],done:1}),"
               "n2:summary({picked:[HR,WR,PR,OR],done:1}),n0:summary({picked:[OR],done:0}),"
               "z:{o:zone([OR]),k:zone([OR,SR]),h:zone([HR,OR,SR]),w:zone([OR,WR]),p:zone([PR,OR]),x:zone([X.o,X.s])}}));\n")
    hjs = os.path.join(TMP, "aibroll_rows_test.js")
    with open(hjs, "w", encoding="utf-8") as f_:
        f_.write(rows_js)
    pr_ = subprocess.run([NODE, hjs], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    try:
        out_ = json.loads(pr_.stdout)
    except ValueError:
        out_ = {}
    h_, w_, p_ = out_.get("h", ""), out_.get("w", ""), out_.get("p", "")
    ok(all(x in h_ for x in ("aibroll.state.held", "aibroll.held_note", 'data-act="clear"', "aix-st held", "<img"))
       and not any(x in h_ for x in ('data-act="skip"', "data-drop", 'class="aix-p"', "aibroll.state.waiting", "aibroll.copy")),
       f"a held picture's row: 'not in the video now', the note, Remove the picture - no Skip, no drop zone, no prompt "
       f"({pr_.stderr.strip()[-160:] or 'node ran'})")
    ok(all(x in w_ for x in ('data-act="skip"', 'data-drop="4"', "aibroll.state.waiting", 'class="aix-p"')) and "held_note" not in w_
       and all(x in p_ for x in ('data-act="clear"', 'data-drop="5"', "aibroll.drop_replace")) and "held_note" not in p_,
       "...a waiting row (Skip, its drop zone, its prompt) and a picture's row (Remove, drop another) as before")
    ok(out_.get("n") == 'aibroll.count{"done":2,"all":3}', f"the summary counts a held picture as added ({out_.get('n')})")
    # (2026-11-23 review) a shot that takes no AI picture now and has none: its badge and its note - no prompt, Copy / Open Arena,
    # Skip, Remove or drop zone (the API's own row after Remove the picture too); its base shot again: a waiting row; an archive
    # hold: the held row with its one note; the summary does not count an 'off' row as one to add
    xo_ = out_.get("x") or {}
    OFFNO = ("data-act", "data-drop", 'class="aix-p"', "https://arena.ai", "aibroll.copy", "aibroll.state.waiting", "aibroll.no_picture",
             "<img")
    ok(all(all(x in r_ for x in ("aibroll.state.off", "aibroll.off_note", "aix-st off")) and not any(x in r_ for x in OFFNO)
           for r_ in (out_.get("o", ""), xo_.get("o", ""))),
       "an 'off' row - a synthetic one and the API's own after Remove the picture: 'no AI picture now' + its note, no prompt, no Copy "
       f"/ Open Arena, no Skip / Remove, no drop zone ({xo_.get('o', '')[-160:]!r})")
    ok(all(x in xo_.get("b", "") for x in ('data-act="skip"', f'data-drop="{P1}"', 'class="aix-p"', "aibroll.state.waiting", "arena.ai"))
       and "off_note" not in xo_.get("b", "")
       and all(x in xo_.get("a", "") for x in ("aibroll.state.held", "aibroll.held_note", 'data-act="clear"', "<img"))
       and not any(x in xo_.get("a", "") for x in ('data-act="skip"', "data-drop", 'class="aix-p"', "off_note")),
       "...the same shot as its base shot again: a waiting row (Skip, its drop zone, its prompt); an archive hold: the held row and "
       "its one note")
    ok(out_.get("n2") == 'aibroll.count{"done":2,"all":3}' and out_.get("n0") == "",
       f"the summary leaves out a shot that takes no AI picture now and has none ({out_.get('n2')!r}, {out_.get('n0')!r})")
    # (2026-11-23 review, defect 5) the drop-all zone only while some row has its own drop zone (a waiting row or a picture's) -
    # every row off, skipped or holding its picture: no zone (a drop there only got refusals); (defect 6) the API's skipped shot
    # that the plan made a card: the skipped row - Use an AI image after all, never off's note
    z_ = out_.get("z") or {}
    ok(z_ == {"o": False, "k": False, "h": False, "w": True, "p": True, "x": False},
       f"the drop-all zone is drawn only while a row can take a picture - a waiting row or a picture's, never when every row takes "
       f"none now, is skipped or holds its picture (the API's own rows too) ({z_})")
    ok(all(x in xo_.get("s", "") for x in ('data-act="unskip"', "aibroll.state.skipped"))
       and not any(x in xo_.get("s", "") for x in ("off_note", "aibroll.state.off", "data-drop", 'class="aix-p"')),
       f"a skipped shot the plan made a card: the API's row is the skipped one (Use an AI image after all) - never off's note "
       f"({xo_.get('s', '')[-120:]!r})")
else:
    print("  (no node on this PC: the held row's own render was not run - the source checks above were)")

# ------------------------------------------------------------------ 6. docs
print("6. docs")
wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
fix_ = min([i for i, e in enumerate(wn) if str(e.get("title", "")).startswith(("Fix:", "Fixes:"))] or [len(wn)])
top = next((e for e in wn[:fix_] if e["title"] == "New (beta): AI images in your B-roll"), {})     # among the features on top (above every Fix - the rule the other selftests use; newer features sit above it)
ok(top and top.get("try") and len(top["items"]) >= 3
   and "coming soon" in json.dumps(top).lower() and "beta" in json.dumps(top).lower()
   and not any(x in json.dumps(top) for x in (".py", ".json", ".txt", "studio.", "aibroll")), "What's new: among the features on top (above every Fix), plain words, beta, coming soon, no file names")
ok(len({e["id"] for e in wn}) == len(wn), "What's new: no duplicate id")
G = open(os.path.join(ROOT, "library", "guides", "ai_broll.md"), encoding="utf-8").read()
ok(all(w in G for w in ("Arena", "beta", "altered or synthetic", "made public", "real footage", "01_")), "the member guide: Arena, beta, the label, privacy, never waits, the numbering")
from tools._docs import docs_section, docs_text      # noqa: E402  CLAUDE.md + the .claude/skills (this section: the ai-images skill)
cm = docs_text()                                     # reading order: the skills as the core's table lists them (thumbnails, ai-images)
sec = docs_section("## AI images in B-roll")
ok("never logs in to Arena, never accepts its terms" in sec and "studio.aibroll pick" in sec and "make them public" in sec
   and 0 <= cm.find("## Thumbnails") < cm.find("## AI images in B-roll"), "the docs: the section next to Thumbnails (Claude never logs in, the privacy line)")

shutil.rmtree(TMP, ignore_errors=True)
if FAILED:
    raise SystemExit(f"FAILED {len(FAILED)} of {N[0]} checks: " + " | ".join(FAILED))
print(f"ALL OK ({N[0]} checks)")
