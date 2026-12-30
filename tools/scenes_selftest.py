"""REAPER SCENES (RI phase 3, SC1): studio/scenes.py - the spec v1 schema, its validator and planner text, the frozen form, the one
interpreter reaper_scene and the Diagram's draw_layer. No network, no browser (the seek QA: tools/scenes_qa).

    .venv\\Scripts\\python.exe tools\\scenes_selftest.py      -> "ALL OK (N checks)" or the failed checks

1. the schema = the planner's text: every kind and key in it, the 3 examples pass their own check; limits, unknown keys, v, beats,
   hostile texts (< > ` \\ { }, bidi / zero-width / U+2028 / private use), non-finite numbers - each refused with its reason
2. the lock: a locked scene draws nothing and says so (a SceneError: hf_build rolls it back, the shot keeps its footage)
3. every form drawn (number / mixed / quote x 5 layouts x 5 entrances x 4 cameras x 3 backdrops x 2 profiles): no error, a sane
   script; lite holds the camera, no glow; full settles; a stat with entrance count counts to its exact number
4. HOW is frozen: the same seed + shot = the same form, other seeds vary it; the same plan = the same bytes
5. reaper_scene is studio.motion's and no member theme shadows it (user_styles.register never overwrites); it is no pick
   (animkinds.EXCLUDE: never in a member's Animation Builder style nor public.json); diagram_scene is untouched (its goldens:
   tools/reaper_design_selftest.py)
6. a 2,000-spec hostile fuzz raises nothing but SceneError
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, io, json, os, random, re, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
sys.dont_write_bytecode = True
os.environ["YTA_NO_AUTOPILOT"] = "1"
os.environ.pop("YTA_REAPER_SCENES_UNLOCK", None)               # (the tester's switch is never inherited here)
os.environ.pop("YTA_REAPER_TFX", None)                         # (RI3 R2g-4: nor the Text FX one - it adds a "tfx" to forms)
TMP = tempfile.mkdtemp(prefix="scenes_")
os.environ["YTA_SCENEMEM_DIR"] = os.path.join(TMP, "scenemem")     # (2026-11-27 review) the planner's scene memory lines and
os.environ["YTA_SMARTLIB_DIR"] = os.path.join(TMP, "smartlib")     # the share switch are read from this test's own folders - never this PC's
from studio import scenes as SC, diagram as DG, motion as M, animkinds as AK, user_styles as US   # noqa: E402

N, FAILED = [0], []


def ok(cond, what):
    N[0] += 1
    print(("  ok   " if cond else "  FAIL ") + what)
    if not cond:
        FAILED.append(what)


def page(fn):
    c = M.Ctx(tempfile.mkdtemp(prefix="pg_", dir=TMP))
    with contextlib.redirect_stdout(io.StringIO()):
        r = fn(c)
    return c, r


NUM = {"v": 1, "beat": "number", "title": "THE PRICE DROP", "items": [
    {"kind": "stat", "value": "11.2", "prefix": "$", "suffix": "M", "label": "FIRST ASKING PRICE", "at_word": "11.2"},
    {"kind": "stat", "value": 8.45, "prefix": "$", "suffix": "M", "label": "SOLD FOR", "at_word": "8.45"}]}
MIX = {"v": 1, "beat": "number", "items": [{"kind": "gauge", "value": "87", "text": "87%", "label": "FULL", "at_word": "87"},
                                           {"kind": "chart", "type": "line", "values": [3, "5", 2.5], "labels": ["A", "B", "C"],
                                            "at_word": "x"}]}
QUO = {"v": 1, "beat": "quote", "items": [{"kind": "quote", "text": "We were never going to make it to shore", "by": "the captain",
                                           "at_word": "never"}]}
SHIPPED_BEATS = (SC.PLACE_ON, SC.LIST_ON, SC.TIMELINE_ON, SC.VERSUS_ON, SC.EXPLAIN_ON)   # (RI3 release 2026-11-25: the beats ship
SC.PLACE_ON = SC.LIST_ON = SC.TIMELINE_ON = SC.VERSUS_ON = SC.EXPLAIN_ON = False        #  ON - the checks below start from every
#                                                        beat OFF, as written, and turn each on in its own block; as shipped at the end)
SHIPPED_TFX = SC.TFX_ON                                  # (RI3 release 2026-11-27: Text FX ships ON - the checks below start
SC.TFX_ON = False                                        #  from it OFF, as written, and turn it on in their own blocks; as
#                                                           shipped at the end)
try:
    ok(SHIPPED_BEATS == (True,) * 5, f"(RI3 release) the place, list, timeline, versus and explain beats ship ON ({SHIPPED_BEATS})")
    ok(SHIPPED_TFX is True, f"(RI3 release) Text FX ships ON - a Reaper scene's title, rows and dates in their preset's letters "
                            f"({SHIPPED_TFX})")
    print("1. the schema = the planner's text")
    t = SC.spec_text()
    ok('"type": "reaper_scene"' in t and all(k in t for k in SC.ITEMS) and all(f'"{key}"' in t for d in SC.ITEMS.values() for key in d["keys"]),
       f"the planner's text names every kind and every key ({len(t)} characters)")
    ok(all(SC.check(json.loads(json.dumps(sc)))["ok"] for sc, _ in SC.EXAMPLES),
       "its 3 examples pass their own check (spec_text refuses to write one that does not)")
    r = SC.check(dict(NUM, type="reaper_scene", colour="red"), strict=True)
    ok(not r["ok"] and any("unknown key" in w for w in r["why"]), f"strict=True: an unknown key refuses the scene ({r['why'][:1]})")
    for bad, why in ((dict(NUM, type="reaper_scene", v=2), "v 2"),
                     (dict(NUM, type="reaper_scene", beat="place"), "beat"), (dict(NUM, type="reaper_scene", items=[]), "items"),
                     (dict(NUM, type="reaper_scene", title="</script><img src=x>"), "holds"),
                     (dict(NUM, type="reaper_scene", items=[dict(NUM["items"][0], label="A‮B")]), "U+202E"),
                     (dict(NUM, type="reaper_scene", items=[dict(NUM["items"][0], label="A B")]), "U+2028"),
                     (dict(NUM, type="reaper_scene", items=[dict(NUM["items"][0], label="a`b")]), "holds"),
                     (dict(NUM, type="reaper_scene", items=[dict(NUM["items"][0], value="1e400")]), "finite"),
                     (dict(NUM, type="reaper_scene", items=[dict(NUM["items"][0], value=float("nan"))]), "finite"),
                     (dict(QUO, type="reaper_scene", items=[{"kind": "quote", "text": "x" * 121, "at_word": "x"}]), "over 120"),
                     (dict(NUM, type="reaper_scene", items=[{"kind": "quote", "text": "a b c", "at_word": "a"}]), "in a number scene"),
                     (dict(NUM, type="ab12_scene"), "only reaper_scene"), (dict(NUM, type="reaper_scene", items=NUM["items"] * 4), "items"),
                     (dict(NUM, type="reaper_scene", items=[dict(NUM["items"][0], value="100,000,000,000")]), "over 14 characters"),
                     (dict(NUM, type="reaper_scene", items=[dict(NUM["items"][0], value=0.00001)]), "too small"),
                     (dict(NUM, type="reaper_scene", items=[dict(NUM["items"][0], value="1,5")]), "finite"),
                     (dict(NUM, type="reaper_scene", beat=["number"]), "beat"),
                     (dict(NUM, type="reaper_scene", at_word="a</b>"), "at_word"),
                     (dict(QUO, type="reaper_scene", items=QUO["items"] * 2), "one quote a scene"),
                     (dict(NUM, type="reaper_scene", items=[dict(NUM["items"][0], prefix="$10")]), "holds a digit"),
                     (dict(NUM, type="reaper_scene", items=[dict(NUM["items"][0], label="DEAD \u2620")]), "symbol"),
                     (dict(NUM, type="reaper_scene", items=[dict(NUM["items"][0], label="A\u0301\u0301B")]), "stacked marks")):
        r = SC.check(bad)
        ok(not r["ok"] and any(why in w for w in r["why"]), f"refused ({why}): {r['why'][:2]}")
    r = SC.check(dict(NUM, type="reaper_scene", colour="red"))
    ok(not SC.STRICT and r["ok"] and r["dropped"] == ["colour"] and "colour" not in r["scene"],
       "the default (the G spike's call): an unknown key is dropped, the scene kept - it never reaches a drawer")

    ok(SC.check(dict(NUM, type="reaper_scene", at_word="11.2"))["ok"], "a top-level at_word (where the scene comes in) is allowed")
    print("2. the lock")
    U0 = SC.UNLOCKED                                     # (ON since the owner's go - the locked checks lock the module themselves:
    SC.UNLOCKED = False                                  #  the env var only unlocks)
    try:
        page(lambda c: SC.reaper_scene(c, 1.0, 5.0, **NUM))
        ok(False, "a locked scene draws nothing")
    except SC.SceneError as e:
        ok("locked" in e.plain and isinstance(e, ValueError), f"locked: a SceneError (a ValueError) that says so ({e.plain})")
    SC.UNLOCKED = U0
    ok(U0 is True, "the scenes are ON (scenes.UNLOCKED = True: the owner's go, 2026-11-24)")
    os.environ["YTA_REAPER_SCENES_UNLOCK"] = "1"

    print("3. every form drawn")
    n_draw, fails = 0, []
    for sc in (NUM, MIX, QUO):
        for lay in SC.FORMS["layout"]:
            for ent in SC.FORMS["entrance"]:
                for cam in SC.FORMS["camera"]:
                    for bd in SC.FORMS["backdrop"]:
                        for prof in SC.FORMS["profile"]:
                            fm = {"layout": lay, "entrance": ent, "camera": cam, "backdrop": bd, "dim": 0.45, "profile": prof}
                            try:
                                c, eid = page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form=fm, times=[1.5, 3.0][:len(sc["items"])], **sc))
                                js = "".join(c.js)
                                n_draw += 1
                                if not eid or "tl.fromTo(" not in js or js.count("{") != js.count("}") or "NaN" in js:
                                    fails.append((sc["beat"], lay, ent, cam, bd, prof, "script"))
                            except Exception as e:               # noqa: BLE001
                                fails.append((sc["beat"], lay, ent, cam, bd, prof, f"{type(e).__name__}: {e}"))
    ok(not fails and n_draw == 3 * 5 * 5 * 4 * 3 * 2, f"{n_draw} forms drawn, a sane script each - no two items over each other "
                                                     f"(RI3 SC1b: draw_layer refuses that) ({fails[:2]})")
    LONGS = SC.QA_FIX["longs"]
    lf = []
    for lay in SC.FORMS["layout"]:
        for cam in SC.FORMS["camera"]:
            try:
                page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form={"layout": lay, "entrance": "count", "profile": "full",
                                                                  "camera": cam}, times=[1.5, 2.5, 3.5], **LONGS))
            except Exception as e:                               # noqa: BLE001
                lf.append(f"{lay}/{cam}: {e}")
    ok(not lf, f"3 long numbers side by side, every layout under every camera: each sized to its room inside the camera's box, "
               f"none over another (RI3 SC1b round 2) ({lf[:2]})")
    ok(SC.check(dict(NUM, type="reaper_scene", items=[dict(NUM["items"][0], label="45\u00b0 HEADING")]))["ok"],
       "a degree sign (and the other symbols a fact uses) is kept")
    wz = [{"w": w, "s": i * 0.3} for i, w in enumerate("She sold for 8.45 million that year".split())]
    sz = SC.check(dict(NUM, type="reaper_scene", title="", items=[{"kind": "stat", "value": "8.45", "suffix": "M",
                                                                  "label": "DEAD IN 2031", "at_word": "8.45"}]))["scene"]
    ok("2031" in SC.said(sz, wz, 0.0, 9.0) and SC.said(dict(sz, items=[dict(sz["items"][0], label="SOLD")]), wz, 0.0, 9.0) == "",
       "a number in a label is said like the value - or the scene drops (RI3 SC1b round 2)")
    st_ = lambda sfx: dict(sz, items=[dict(sz["items"][0], label="SOLD", suffix=sfx)])
    ok("not the size said" in SC.said(st_("T"), wz, 0.0, 9.0) and "not the size said" in SC.said(st_("B"), wz, 0.0, 9.0)
       and SC.said(st_("MILLION"), wz, 0.0, 9.0) == "" and SC.said(st_("M"), wz, 0.0, 9.0) == "",
       "a stat's size is held to what is said: '8.45 million' never draws 8.45 T / B (a lone M stays: metres too)")
    wq = [{"w": w, "s": i * 0.3} for i, w in enumerate("The captain said we were never going to make it".split())]
    qz = SC.check(dict(type="reaper_scene", v=1, beat="quote", items=[{"kind": "quote", "text": "we were never going to make it",
                                                                       "by": "Scott Flanders", "at_word": "never"}]))["scene"]
    ok("not named in the script" in SC.said(qz, wq, 0.0, 4.0)
       and SC.said(dict(qz, items=[dict(qz["items"][0], by="the captain")]), wq, 0.0, 4.0) == ""
       and SC.said(dict(qz, items=[dict(qz["items"][0], by="")]), wq, 0.0, 4.0) == "",
       "a quote's 'by' is only a name the script says (never one added)")
    wp = [{"w": w, "s": i * 0.4} for i, w in enumerate("And it's listed for $429,000. today, about $1.5M less".split())]
    stat_ = lambda aw, v="429000": SC.check(dict(type="reaper_scene", v=1, beat="number", items=[{  # noqa: E731
        "kind": "stat", "value": v, "prefix": "$", "suffix": "", "label": "ASKING PRICE", "at_word": aw}]))["scene"]
    s1, s2, s3 = stat_("429,000"), stat_("429000"), stat_("$429,000")
    ok(SC.said(s1, wp, 0.0, 5.0) == "" and s1["items"][0]["at_word"] == "$429,000" and SC.said(s2, wp, 0.0, 5.0) == ""
       and s2["items"][0]["at_word"] == "$429,000" and SC.said(s3, wp, 0.0, 5.0) == "" and s3["items"][0]["at_word"] == "$429,000",
       "(R1) a number's at_word without its $ / commas ('429,000' for the said '$429,000.') is set to the word as said - the scene "
       "stays (the yachts sample lost it)")
    s4 = stat_("42", "42")
    s5 = SC.check(dict(type="reaper_scene", v=1, beat="number", items=[{"kind": "stat", "value": "1.5", "prefix": "$", "suffix": "M",
                                                                         "label": "LESS", "at_word": "1.5"}]))["scene"]
    ok("is not said" in SC.said(s4, wp, 0.0, 5.0) and s4["items"][0]["at_word"] == "42",
       "... never to another number ('42' never takes '$429,000.')")
    ok(SC.said(s5, wp, 0.0, 5.0) == "" and s5["items"][0]["at_word"] == "$1.5m", "... '1.5' for '$1.5M' (the same number, its sign "
                                                                                  "and its letter)")
    s6 = stat_("429,000")
    ok("is not said" in SC.said(s6, wp, 0.0, 1.0) and s6["items"][0]["at_word"] == "429,000",
       "... only a word of its own shot (said after it: dropped as before)")
    wh = [{"w": w, "s": i * 0.3} for i, w in enumerate("Buy a new yacht and in five years it can lose half its value".split())]
    g_ = lambda v, txt, lab="VALUE LOST IN 5 YEARS", aw="half": SC.check(dict(type="reaper_scene", v=1, beat="number", items=[{  # noqa: E731
        "kind": "gauge", "value": v, "text": txt, "label": lab, "at_word": aw}]))["scene"]
    ok(SC.said(g_(50, "50%"), wh, 0.0, 4.0) == "", "(R1) a 50 % dial over 'lose half its value': half = 50 (the yachts sample's dial)")
    ok("not said" in SC.said(g_(60, "60%"), wh, 0.0, 4.0), "... never another percent (60 % over 'half')")
    ok("not said" in SC.said(g_(50, "50%", lab="50 GONE"), wh, 0.0, 4.0), "... a label's number is never read from a share word")
    wt = [{"w": w, "s": i * 0.3} for i, w in enumerate("it can lose a third of its value or two thirds in a crash".split())]
    ok(SC.said(g_(33, "33%", lab="LOST", aw="third"), wt, 0.0, 4.0) == "" and SC.said(g_(67, "67%", lab="IN A CRASH", aw="two"), wt, 0.0, 4.0) == ""
       and "not said" in SC.said(g_(40, "40%", lab="LOST", aw="third"), wt, 0.0, 4.0),
       "(R1 review) 'a third' = a 33 % dial, 'two thirds' = 67 % (whole numbers: never read as a cut-down 33.3); 40 % never")
    ok(SC._fractions([{"w": w, "s": i * 0.3} for i, w in enumerate("a quarter century later".split())], 0.0, 4.0) == set(),
       "(R1 review) 'a quarter century' is no share (plan_gemini's own number reader, shared by every template, reads 'a quarter' "
       "as 25 already - unchanged)")
    for txt in ("they waited half an hour", "it sank a third boat", "half a million dollars", "she finished one. Third place went"):
        wn = [{"w": w, "s": i * 0.3} for i, w in enumerate(txt.split())]
        v0 = 50 if "half" in txt else 25 if "quarter" in txt else 33
        g0 = g_(v0, f"{v0}%", lab="X", aw=txt.split()[1])
        ok("not said" in SC.said(g0, wn, 0.0, 4.0), f"(R1 review) no share in '{txt}': its dial drops")
    wa = [{"w": w, "s": i * 0.4} for i, w in enumerate("from $1.55 million down to $1.5 million".split())]
    sa = SC.check(dict(type="reaper_scene", v=1, beat="number", items=[{"kind": "stat", "value": "1.5", "prefix": "$", "suffix": "M",
                                                                         "label": "NOW", "at_word": "1.5"}]))["scene"]
    ok("is not said" in SC.said(sa, wa, 0.0, 4.0) and sa["items"][0]["at_word"] == "1.5",
       "(R1 review) never fitted where the render would time it on another number ('$1.5' with '$1.55' said first)")
    sc_ = SC.check(dict(type="reaper_scene", v=1, beat="number", items=[{"kind": "stat", "value": "15", "label": "X", "at_word": "15"}]))["scene"]
    ok("is not said" in SC.said(sc_, [{"w": "1,5", "s": 0.0}], 0.0, 2.0), "(R1 review) a decimal comma ('1,5') is never the number 15")
    wl = [{"w": w, "s": s} for w, s in (("it's", 0.2), ("listed", 0.6), ("for", 1.0), ("$429,000.", 2.85), ("Engine", 3.1))]
    sl_ = stat_("$429,000")
    ok("said too late in its shot" in SC.said(sl_, wl, 0.0, 3.0) and SC.said(stat_("$429,000"), wl, 0.0, 4.0) == "",
       "(R1 round 2) a number said in the last 0.3 s of its shot: the scene drops (the render never times it there - it showed 2.4 s "
       "before it was said); in a longer shot it stays")
    u4 = lambda sfx: SC.check(dict(type="reaper_scene", v=1, beat="number", items=[  # noqa: E731
        {"kind": "stat", "value": "2.5", "suffix": sfx, "label": "FLIGHT TIME", "at_word": "two"}]))["scene"]["items"][0].get("suffix")
    got4 = tuple(u4(x) for x in ("hours", "min", " TONS", "ft", "M", "nm", "K TONS", "M ACRES", "ft.", "minutes", "hours ", "días"))
    want4 = (" hours", " min", " TONS", "ft", "M", "nm", "K TONS", "M ACRES", "ft.", " minutes", " hours", " días")
    twice4 = SC.check(SC.check(dict(type="reaper_scene", v=1, beat="number", items=[
        {"kind": "stat", "value": "2.5", "suffix": "hours", "label": "FLIGHT TIME", "at_word": "two"}]))["scene"])["scene"]
    ok(got4 == want4 and twice4["items"][0]["suffix"] == " hours",
       "(R1 round 4) a word unit is drawn apart from its number ('2.5 hours', '10 min', '5 días' - the places sample drew '2.5hours'); "
       f"a short unit stays on it ($8.45M, 41,000ft, 45K TONS, ft.); check() twice gives the same ({got4})")
    # (R1 round 5 - the quotes sample, by eye) the narration's report of what was said is never a quote; a 4-digit number keeps
    # the comma it is said with
    w5 = [{"w": w, "s": i * 0.3} for i, w in enumerate(
        "She's 20 years old. She tells the controller they're picking up ice. Light. She asks to climb 2,000 feet. The controller "
        "says yes. Then she says the words nobody wants to hear. They are going to crash.".split())]
    q5 = lambda txt, aw, ws=None, t1=12.0: SC.said(SC.check(dict(type="reaper_scene", v=1, beat="quote", items=[  # noqa: E731
        {"kind": "quote", "text": txt, "at_word": aw}]))["scene"], ws or w5, 0.0, t1)
    m5 = (q5("She tells the controller they're picking up ice", "tells"), q5("The controller says yes", "yes"),
          q5("they're picking up ice", "picking"), q5("They're picking up ice, she tells the controller", "picking",
                                                    [{"w": w, "s": i * 0.3} for i, w in enumerate(
                                                        "Light. They're picking up ice, she tells the controller. Then".split())], 4.0))
    ok("holds its own report" in m5[0] and "holds its own report" in m5[1] and "reported speech" in m5[2]
       and "holds its own report" in m5[3],
       f"(R1 round 5) the narration's report is never a quote: 'She tells the controller ...' (the quotes sample drew it in quote "
       f"marks), 'The controller says yes', the reported 'they're picking up ice', '..., she tells the controller' each drop ({m5})")
    wk = [{"w": w, "s": i * 0.3} for i, w in enumerate(
        "One survivor remembers: They told us to stay below. Another said, the captain told us to run. We were taking on water, one "
        "survivor said. She tells the controller, we're picking up ice.".split())]
    k5 = (q5("They are going to crash", "crash"), q5("They told us to stay below", "stay", wk, 14.0),
          q5("the captain told us to run", "run", wk, 14.0), q5("We were taking on water", "water", wk, 14.0),
          q5("we're picking up ice", "picking", wk, 14.0), q5("Light", "Light"))
    ok(k5 == ("",) * 6,
       "(R1 round 5) ... someone's own words stay: a line after 'she says the words ...', a report the transcript gives as someone's "
       f"('remembers:', 'said,'), a quote of 'we', one after 'tells the controller,' ({k5})")
    g5 = lambda v, aw="2,000", ws=None: (lambda sc: (SC.said(sc, ws or w5, 0.0, 12.0), sc["items"][0]["value"]))(  # noqa: E731
        SC.check(dict(type="reaper_scene", v=1, beat="number", items=[
            {"kind": "stat", "value": v, "suffix": "ft", "label": "REQUESTED CLIMB", "at_word": aw}]))["scene"])
    wy = [{"w": w, "s": i * 0.3} for i, w in enumerate("In 2008, the yard built 2000 hulls and 3,500 masts.".split())]
    gy = (g5("2000"), g5(2000), g5("2008", "2008,", wy), g5("2000", "2000", wy), g5("3500", "3,500", wy), g5("2,000"))
    ok(gy == (("", "2,000"), ("", "2,000"), ("", "2008"), ("", "2000"), ("", "3,500"), ("", "2,000")),
       "(R1 round 5) a 4-digit value takes the comma it is said with ('2000' said '2,000' draws 2,000ft - the quotes sample drew "
       f"2000ft); a year or a number said without one stays as it is ({gy})")
    ok("never the narration that reports them" in SC.spec_text(), "(R1 round 5) the planner's text says a quote is only the words "
                                                                  "said, never the narration that reports them")
    # (R1 round 5, its review) more forms of the narration's report drop; someone's own words still stay
    wr = [{"w": w, "s": i * 0.25} for i, w in enumerate((
        "Light. She is telling the controller they are picking up ice. She had told the tower they were fine. Mr. Smith says no. "
        "We are going down he said. A spokesman said the company was cooperating fully. The captain wrote that the sea was flat "
        "calm. The lawsuit claims the yacht was defective from day one. According to Mary, he told me to jump. The captain told us "
        "we had five minutes. The sign read: Danger, keep out.").split())]
    r5 = lambda txt, aw: q5(txt, aw, wr, 24.0)            # noqa: E731
    d5 = {txt: r5(txt, aw) for txt, aw in (
        ("She is telling the controller they are picking up ice", "telling"),
        ("telling the controller they are picking up ice", "telling"), ("She had told the tower they were fine", "told"),
        ("Mr. Smith says no", "says"), ("We are going down he said", "going"), ("the company was cooperating fully", "company"),
        ("the sea was flat calm", "sea"), ("the yacht was defective from day one", "yacht"))}
    ok(all(("holds its own report" in m or "reported speech" in m) for m in d5.values()),
       "(R1 round 5, its review) the narration's report drops in its other forms too: 'is telling' / 'had told', a quote cut at its "
       "verb, 'Mr. Smith says', a comma-less '... he said', 'said / wrote that / claims' + a clause with no person "
       f"({[t for t, m in d5.items() if not m]} kept)")
    s5 = {txt: r5(txt, aw) for txt, aw in (("he told me to jump", "jump"), ("The captain told us we had five minutes", "minutes"),
                                          ("Danger, keep out", "Danger"), ("Light", "Light"))}
    ok(all(m == "" for m in s5.values()),
       "(R1 round 5, its review) ... someone's own words stay: what was said TO the speaker ('he told me to jump', 'the captain "
       f"told us ...'), a sign read after its colon ({ {t: m[:40] for t, m in s5.items() if m} })")
    wy2 = [{"w": w, "s": i * 0.3} for i, w in enumerate("In 2000 the yard built 2,000 hulls.".split())]
    ok(g5("2000", "2,000", wy2) == ("", "2000"), "(R1 round 5, its review) a shot that says the number plain too ('in 2000 ... 2,000') "
                                                "keeps its value as written")
    # (R1 round 5b, its re-review) a capitalised verb, the report verbs of findings, "according to"; nouns, voice verbs, 'told us,'
    wc = [{"w": w, "s": i * 0.25} for i, w in enumerate((
        "Light. She tells the controller they are picking up ice. According to the Coast Guard, the vessel was adrift for six days. "
        "The report found that ice built up on the wings. Officials believe the engine failed. She radioed they were losing it. "
        "A passenger shouted man overboard. The pilot radioed Mayday. The final warning was Do not enter the channel. The recorder "
        "caught the warning terrain terrain. The warning came too late. The owner told us, Everybody said we were crazy.").split())]
    c5 = lambda txt, aw: q5(txt, aw, wc, 24.0)            # noqa: E731
    dc = {txt: c5(txt, aw) for txt, aw in (
        ("Tells the controller they are picking up ice", "controller"), ("the vessel was adrift for six days", "vessel"),
        ("ice built up on the wings", "wings"), ("the engine failed", "engine"), ("they were losing it", "losing"))}
    ok(all(dc.values()), "(R1 round 5b, its re-review) a quote cut at a capitalised verb ('Tells the controller ...'), 'according to "
                         "the Coast Guard, ...', 'the report found that ...', 'officials believe ...', 'she radioed they were ...' each "
                         f"drop ({[t for t, m in dc.items() if not m]} kept)")
    kc = {txt: c5(txt, aw) for txt, aw in (
        ("man overboard", "overboard"), ("Mayday", "Mayday"), ("Do not enter the channel", "channel"), ("terrain terrain", "terrain"),
        ("The warning came too late", "late"), ("Everybody said we were crazy", "crazy"))}
    ok(all(m == "" for m in kc.values()),
       "(R1 round 5b, its re-review) ... the words stay: after a voice verb ('shouted man overboard', 'radioed Mayday'), after a "
       "noun ('the final warning was ...', 'caught the warning terrain terrain'), 'The warning came too late', a survivor's own "
       f"'Everybody said ...' after 'told us,' ({ {t: m[:40] for t, m in kc.items() if m} })")
    wy3 = [{"w": w, "s": i * 0.3} for i, w in enumerate("In 2000, the yard built 2,000 hulls.".split())]
    ok(g5("2000", "2,000", wy3) == ("", "2000"), "(R1 round 5b, its re-review) a number said plain with a comma after it ('in 2000, "
                                                "...') counts as plain - the value stays as written")
    # (RI3 SC3 unit 2) the place beat - off: as before; on (PLACE_ON): names only, said, a region outside its countries dropped
    off_text, off_tags = SC.spec_text(), (SC.tags("It took off from Texas and came down off the Bahamas."), SC.tags("He paid 3 million."))
    plc = lambda *its, **kw: dict(type="reaper_scene", v=1, beat="place", items=list(its), **kw)   # noqa: E731
    C = lambda lb, aw=None: {"kind": "country", "label": lb, "at_word": aw or lb.split()[-1]}       # noqa: E731
    P = lambda lb, aw=None: {"kind": "pin", "label": lb, "at_word": aw or lb.split()[-1]}           # noqa: E731
    ok(not SC.check(plc(C("United States")))["ok"] and "PLACES" not in off_text and "[place" not in off_tags[0],
       "(RI3 SC3) off: a place scene is refused, the planner's text and the tags are as before")
    keep_on = SC.PLACE_ON
    SC.PLACE_ON = True
    try:
        r1 = SC.check(plc(P("Texas"), C("United States", "Texas"), C("Bahamas")))
        ok(r1["ok"] and [i["label"] for i in r1["scene"]["items"]] == ["Texas", "United States", "Bahamas"]
           and SC.check(r1["scene"]) == dict(r1, dropped=[]), f"(RI3 SC3) on: a place scene passes, the same checked twice ({r1['why']})")
        caps = (SC.check(plc(C("France"), C("Spain"), C("Italy"), C("Germany"))), SC.check(plc(P("Texas"))),
                SC.check(plc(C("Congo"))), SC.check(plc(C("Atlantis"))),
                SC.check(plc(C("United States"), C("Japan"))), SC.check(plc(C("Fra<nce"))))
        ok([c["ok"] for c in caps] == [False] * 6 and "4 countries" in caps[0]["why"][0] and "0 countries" in caps[1]["why"][0]
           and "no country of the map" in caps[2]["why"][0] and "no country of the map" in caps[3]["why"][0]
           and "share one map" in caps[4]["why"][0],
           f"   refused: 4 countries, none, a name two countries share (Congo), an unknown country, two too far apart, a bad text "
           f"({[c['why'][:1] for c in caps]})")
        r2 = SC.check(plc(C("Bahamas"), P("Texas")))
        ok(r2["ok"] and [i["kind"] for i in r2["scene"]["items"]] == ["country"] and any("Texas" in d for d in r2["dropped"]),
           f"   a region outside the scene's countries is DROPPED, the scene kept ({r2['dropped']})")
        r2b = SC.check(plc(C("United States"), P("Alaska"), P("Texas")))
        ok(r2b["ok"] and [i["label"] for i in r2b["scene"]["items"]] == ["United States", "Texas"]
           and any("Alaska" in d and "off its map" in d for d in r2b["dropped"]),
           f"   a region off its map's frame (Alaska on the USA's) is DROPPED, the scene kept ({r2b['dropped']})")
        nasty = plc(dict(C("United States"), src="C:/Users/x/a.png", img="..\\..\\k.png", map_img="//host/s/a.jpg", path="/etc",
                         lon=1.0, lat=2.0, file="cookies.txt"), dict(P("Texas"), lon=-1, lat=-2), src="C:/x.png", map_img="//h/a")
        r3 = SC.check(nasty)
        flat = json.dumps(r3["scene"])
        ok(r3["ok"] and not any(k in flat for k in ('"src"', '"img"', '"map_img"', '"path"', '"lon"', '"lat"', '"file"', "C:/", "//h")),
           f"   NO PATH FROM DATA: every path / coordinate key of a place scene is dropped ({r3['dropped']})")
        wp = [{"w": w, "s": i * 0.3} for i, w in enumerate(
            "It took off from Texas and came down off the Bahamas. America and Georgia, and later Jordan.".split())]
        s1 = SC.check(plc(P("Texas"), C("United States", "Texas"), C("Bahamas")))["scene"]
        m1 = SC.said(s1, wp, 0.0, 6.0)
        s2 = SC.check(plc(C("Bahamas"), P("Ohio")))["scene"]          # (Ohio: none of the Bahamas' - dropped by check already)
        s3 = SC.check(plc(C("United States", "America"), P("Ohio", "America")))["scene"]
        m3 = SC.said(s3, wp, 0.0, 6.0)
        s4 = SC.check(plc(C("France")))["scene"]
        m4 = SC.said(s4, wp, 0.0, 6.0)
        s5 = SC.check(plc(C("Georgia")))["scene"]
        m5 = SC.said(s5, wp, 0.0, 6.0)
        s6 = SC.check(plc(C("United States", "Georgia"), P("Georgia")))["scene"]
        m6 = SC.said(s6, wp, 0.0, 6.0)
        ok(m1 == "" and [i["label"] for i in s1["items"]] == ["Texas", "United States", "Bahamas"] and s2["items"] == [C("Bahamas")]
           and m3 == "" and [i["label"] for i in s3["items"]] == ["United States"] and "not said" in m4
           and "namesake" in m5 and m6 == "" and [i["kind"] for i in s6["items"]] == ["country", "pin"],
           f"   said: a country said or named by its said region (Texas -> the USA), 'America' for the United States; a region not "
           f"said dropped; a country not said drops the scene; a namesake (Georgia) only with another place said ({m1!r}, {m3!r}, "
           f"{m4!r}, {m5!r}, {m6!r})")
        tg = (SC.tags("It took off from Texas and came down off the Bahamas."), SC.tags("He paid 3 million in Ohio."),
              SC.tags("We met in the morning in Pflugerville."), SC.tags("Georgia smiled at Jordan."))
        ok(tg[0] == "[place] " and tg[1] == "[number, place] " and tg[2] in ("", "[number] ") and "place" not in tg[3],
           f"   the [place] tag only for a line that names a place the map knows - never a town it cannot draw or a namesake ({tg})")
        on_text = SC.spec_text()
        ok(on_text.startswith(off_text) and "PLACES" in on_text and '"beat": "place"' in on_text and "never a town" in on_text,
           "   on: the planner's text gains the place part (its example checked), the rest byte-identical")
        # (RI3 SC3 unit 2b) unit 2's review: never a crash, the longest name, the shot's own words, namesake regions, clean labels
        bad_k = [SC.check(plc({"kind": k, "label": "Mexico", "at_word": "Mexico"})) for k in (["country"], {"a": 1}, 3, None)]
        ok(all(not b["ok"] for b in bad_k), "(RI3 SC3 unit 2b) an item kind that is a list / dict / number / none: refused, never a "
                                             "TypeError (the review's MUST)")
        SC.PLACE_ON = False
        try:
            off_why = SC.check(plc(C("France")))["why"]
        finally:
            SC.PLACE_ON = True
        ok(len(off_why) == 2 and off_why[0].startswith("beat 'place'") and "kind 'country'" in off_why[1],
           f"   off: a place scene's reasons as before unit 2 - its beat and its kind ({off_why})")
        npl = [SC._names_place(x) for x in (
            "They crossed the Gulf of Mexico at night.", "Storms in the South China Sea.", "A boat from New England.",
            "Oil in the Niger delta.", "Aboard the USS Texas.", "Air India Flight 171 went down.", "China Airlines lost one.",
            "Across North America.", "She raced in the America's Cup.", "He lived in Panama City.", "We sailed north west.",
            "She docked in Washington, D.C.", "Up the Delaware River.")]
        ypl = [SC._names_place(x) for x in (
            "They sailed from New Mexico.", "Florida's Gulf coast took the hit.", "It was built in Qu\u00e9bec.",
            "Off Guinea-Bissau the engine died.", "He moved to Washington State.", "In the state of Georgia it rained.",
            "Texas\u2019s ports closed.")]
        ok(not any(npl) and all(ypl), f"   the tag reads the longest name - never a sea, a ship, an airline or a phrase named after a "
                                      f"place; possessives, accents, hyphens and 'X State' read ({npl}, {ypl})")

        def ps(items, text):
            sc_ = SC.check(plc(*items))["scene"]
            return SC._place_said(sc_, text), [i["label"] for i in sc_["items"]]
        cus = lambda aw: C("United States", aw)   # noqa: E731
        p_ = (ps([C("Mexico")], "They sailed from New Mexico to Texas."), ps([C("Ireland")], "It happened in Northern Ireland."),
              ps([C("Mexico")], "They crossed the Gulf of Mexico."), ps([C("China")], "China Airlines lost a plane."),
              ps([P("Texas"), cus("Texas")], "The USS Texas sailed at dawn."))
        ok(all("not said" in w for w, _ in p_), f"   said: Mexico is not said by New Mexico nor the Gulf of Mexico, Ireland not by Northern "
                                                 f"Ireland, China not by China Airlines, Texas not by the USS Texas ({[w for w, _ in p_]})")
        q_ = (ps([P("Florida"), cus("Florida")], "Florida\u2019s Gulf coast took the hit."),
              ps([P("Washington"), P("Florida"), cus("Florida")], "Born in Washington, he moved to Florida."),
              ps([P("Washington"), cus("Washington")], "He grew up in Washington State."),
              ps([P("Georgia"), cus("Georgia")], "Georgia, in the United States, took the storm."),
              ps([P("Georgia"), cus("Georgia")], "Georgia took the storm, then Florida."))
        ok([w for w, _ in q_[:4]] == [""] * 4 and q_[0][1] == ["Florida", "United States"] and q_[1][1] == ["Florida", "United States"]
           and q_[2][1] == ["Washington", "United States"] and q_[3][1] == ["Georgia", "United States"] and "not said" in q_[4][0],
           f"   said: a possessive read (Florida's); a namesake region only with its country said or 'X State' - Washington beside "
           f"Florida is dropped, the scene kept ({q_})")
        wq2b = [{"w": w, "s": i * 0.3} for i, w in enumerate("The boat left the dock at dawn".split())] + [{"w": "Bahamas.", "s": 9.0}]
        sq = SC.check(plc(C("Bahamas")))["scene"]
        mq = SC.said(sq, wq2b, 0.0, 8.0)
        ok("not said" in mq, f"   said: a place only by its own shot's words - the Bahamas said a second after the shot is not this "
                             f"shot's ({mq!r})")
        lbs2b = (SC.check(plc(C("\uff2d\uff45\uff58\uff49\uff43\uff4f"))), SC.check(plc(C("Guinea Bissau"))),
              SC.check(plc(P("Florida's", "Florida"), cus("Florida"))), SC.check(plc(C("Mexico."))), SC.check(plc(C("U.S."))))
        ok(all(x["ok"] for x in lbs2b) and [x["scene"]["items"][0]["label"] for x in lbs2b] == ["Mexico", "Guinea-Bissau", "Florida", "Mexico",
                                                                                          "U.S."]
           and all(SC.check(x["scene"])["scene"] == x["scene"] for x in lbs2b),
           f"   labels drawn clean: fullwidth letters, a stop, a name only the matcher reads -> the map's own name; checked twice the same "
           f"({[x['scene']['items'][0]['label'] if x['ok'] else x['why'] for x in lbs2b]})")
        off2b = SC.check(plc(C("United States"), P("Alaska"), P("Texas")))
        tr = SC.check(plc(C("usa"), P("Texas"), P("Ohio"), P("Utah"), P("Iowa")))
        ok(any("Alaska is off its map" in d and "outside the frame of United States" in d for d in off2b["dropped"])
           and tr["ok"] and [i["label"] for i in tr["scene"]["items"]] == ["usa", "Texas", "Ohio", "Utah"]
           and any("Iowa" in d and "over 3 regions" in d for d in tr["dropped"]),
           f"   the off-frame note names the region and its country's frame; a 4th region is dropped, never the scene "
           f"({off2b['dropped']}, {tr['dropped']})")

        class _Boom:
            AMBIGUOUS = ()

            def __getattr__(self, n):
                raise RuntimeError("map file damaged (test)")
        keep_geo = SC._geo
        SC._geo = lambda: _Boom()
        try:
            rb, sb = SC.check(plc(C("Mexico"))), SC._place_said({"items": [C("Mexico")]}, "Off Mexico.")
            nb, tb, tx = SC._names_place("Off Mexico."), SC.tags("It sank off Mexico."), SC.spec_text()
        finally:
            SC._geo = keep_geo
        ok(not rb["ok"] and any("cannot be read" in w for w in rb["why"]) and "cannot be read" in sb and nb is False
           and "place" not in tb and tx == off_text,
           f"   a map error never crashes the plan: the scene refused, no tag, the planner's text without the place part ({rb['why'][:1]}, "
           f"{sb!r})")
        # (RI3 SC3 unit 2c) 2b's review: the masks only where they name a sea / an airline, never across a sentence or a cut
        y2c = [SC._names_place(x) for x in ("The sound of Texas filled the room.", "Florida State won again.",
                                            "The United States Air Force flew in.", "They came by air. Mexico was next.",
                                            "It hit Texas. Sea levels rose.")]
        ok(all(y2c), f"(RI3 SC3 unit 2c) a place read where 2b masked it - 'the sound of', 'Air Force', a sentence's end between the "
                     f"name and a mask word ({y2c})")
        wn2c = [{"w": "sailed", "s": 0.0}, {"w": "to", "s": 0.3}, {"w": "New", "s": 0.6}, {"w": "Mexico", "s": 1.0},
                {"w": "that", "s": 1.3}, {"w": "night.", "s": 1.6}]
        mn2c = SC.said(SC.check(plc(C("Mexico")))["scene"], wn2c, 0.8, 3.0)
        wu2c = [{"w": "the", "s": 0.0}, {"w": "USS", "s": 0.4}, {"w": "Texas", "s": 1.0}, {"w": "sailed.", "s": 1.3}]
        mu2c = SC.said(SC.check(plc(P("Texas"), C("United States", "Texas")))["scene"], wu2c, 0.8, 3.0)
        ok("not said" in mn2c and "not said" in mu2c, f"   a name across a cut reads its other half: 'New | Mexico' is no Mexico, "
                                                      f"'USS | Texas' no Texas ({mn2c!r}, {mu2c!r})")
        th2c = SC.check(plc(C("The  Mexico."), C("The Bahamas")))
        ok(th2c["ok"] and [i["label"] for i in th2c["scene"]["items"]] == ["Mexico", "The Bahamas"],
           f"   a label's 'The' goes unless the map's own name holds it ({th2c['scene']['items'] if th2c['ok'] else th2c['why']})")
    finally:
        SC.PLACE_ON = keep_on
    # (RI3 SC3 unit 3) a place scene's form and shape
    psc = dict(type="reaper_scene", v=1, beat="place", items=[{"kind": "pin", "label": "Texas", "at_word": "Texas"},
                                                              {"kind": "country", "label": "United States", "at_word": "Texas"}])
    f1, f2 = SC.form("abc123", 7, psc, lite=False), SC.form("abc123", 7, psc, lite=False)
    ok(f1 == f2 and f1["backdrop"] == "map" and f1["layout"] == "centre" and f1["camera"] == "still" and f1["entrance"] in ("rise", "wipe", "pop")
       and SC.DIM[0] <= f1["dim"] <= SC.DIM[1] and SC.form("abc123", 7, psc)["profile"] == "lite",
       f"(RI3 SC3) a place scene's form: the map, centre, held, one of its 3 entrances and a dim in range, seeded ({f1})")
    rep3 = [SC.form("abc123", k, psc, lite=False)["entrance"] for k in range(60)]
    rep3p = [SC.form("abc123", k, psc, lite=False, prev=[{"entrance": "rise"}] * 2)["entrance"] for k in range(60)]
    ok(set(rep3) <= {"rise", "wipe", "pop"} and rep3p.count("rise") < rep3.count("rise"),
       f"   (unit 3b) the repeat weighting holds for a place scene: 'rise' after two 'rise' scenes {rep3p.count('rise')} of 60 times, "
       f"else {rep3.count('rise')}")
    cf3 = [SC.check_form(x, psc)["entrance"] for x in (None, {}, {"entrance": "count"}, {"entrance": "draw"}, {"entrance": "pop"})]
    ok(cf3 == ["rise", "rise", "rise", "rise", "pop"],
       f"   (unit 3b) check_form holds a place scene's entrance to its own three - a hand-written 'count' / 'draw' / none is 'rise' ({cf3})")
    cf_num = SC.check_form(dict(f1, backdrop="map"), NUM)
    cf_plc = SC.check_form({"layout": "band", "camera": "push", "backdrop": "footage", "entrance": "wipe", "dim": 0.4, "profile": "full"}, psc)
    ok(cf_num["backdrop"] == "footage" and cf_plc["backdrop"] == "map" and cf_plc["layout"] == "centre" and cf_plc["camera"] == "still",
       f"   check_form: 'map' only for a place scene (a number scene falls back to its footage); a place scene always the map ({cf_plc})")
    shp = SC.shape(psc, f1)
    ok(shp == f"place|pin+country|centre|{f1['entrance']}|still|map" and SC._shape_ok(shp) and "Texas" not in shp
       and not SC._shape_ok(f"number|stat|centre|rise|still|map") and SC.shape(NUM, dict(f1, backdrop="map")).endswith("|?"),
       f"   the ledger's shape knows the place beat and the map - enums only, no name; a 'map' on a number scene is no shape ({shp})")
    # (RI3 SC3 units 4 + 5) a place scene drawn: from the CACHED map only, one element per item, the drawn map only for a layout check
    from studio import geomap as GEOM
    keep45 = (SC.PLACE_ON, SC.UNLOCKED, GEOM.CACHE, GEOM.render, GEOM._src)
    SC.PLACE_ON, SC.UNLOCKED = True, True
    GEOM.CACHE = os.path.join(TMP, "mapcache45")
    dec45 = []
    GEOM.render = lambda *a, **k: dec45.append("render") or (_ for _ in ()).throw(AssertionError("a render in the page build"))
    GEOM._src = lambda *a, **k: dec45.append("decode") or (_ for _ in ()).throw(AssertionError("a decode in the page build"))
    try:
        sc45 = dict(v=1, beat="place", items=[{"kind": "pin", "label": "Texas", "at_word": "Texas"},
                                              {"kind": "country", "label": "United States", "at_word": "Texas"}])
        fm45 = SC.form("seed45", 3, sc45, lite=False)
        try:
            page(lambda c: SC.reaper_scene(c, 0.0, 4.0, form=fm45, **sc45))
            miss45 = ""
        except SC.SceneError as e45:
            miss45 = str(e45)
        ok("no map for" in miss45 and not dec45, f"(RI3 SC3) no cached map: the scene drops (the shot keeps its footage) - never a decode "
                                                 f"in the page build ({miss45[:80]!r}, {dec45})")
        a45 = GEOM.place_args(["United States"])
        sig45 = GEOM._sig(a45["names"], a45["center"], a45["span"], a45["tint"], a45["dim"], a45["w"], a45["h"], a45["others"])
        os.makedirs(GEOM.CACHE, exist_ok=True)
        from PIL import Image as _I45
        _I45.new("RGB", (32, 18), (9, 12, 30)).save(os.path.join(GEOM.CACHE, f"place_{sig45}_base.jpg"))
        _I45.new("RGBA", (32, 18), (0, 0, 0, 0)).save(os.path.join(GEOM.CACHE, f"place_{sig45}_lit.png"))
        meta45 = GEOM.meta_for(a45["center"], a45["span"])
        with open(os.path.join(GEOM.CACHE, f"place_{sig45}_meta.json"), "w") as fh45:
            json.dump(dict(meta45, names=a45["names"], center=a45["center"], span=a45["span"]), fh45)
        c45, _ = page(lambda c: SC.reaper_scene(c, 0.0, 4.0, form=fm45, times=[1.0, 1.4], **sc45))
        html45, js45 = "".join(c45.els), "".join(c45.js)
        tx45 = GEOM.resolve_pin("Texas", ["United States of America"])
        px45, py45 = GEOM.xy(meta45, tx45["lon"], tx45["lat"])
        ok(not dec45 and 'class="rdz-pmap" src="media/' in html45 and 'class="rdz-plit" src="media/' in html45
           and f"left:{px45 - 32:.0f}px;top:{py45 - 86:.0f}px" in html45 and "United States" in html45
           and not re.search(r'src="(?!media/|fonts/)', html45) and js45.count("tl.fromTo(") <= SC.MAX_TWEENS
           and c45._times_used["of"] == 2 and ".rdz-plit" in js45,
           f"   a cached map: its picture + lit countries copied next to the page (media/ only), Texas's pin on its own projected "
           f"point ({px45}, {py45}), the country's name, the lit land faded in, {js45.count('tl.fromTo(')} tweens")
        sc45b = dict(sc45, items=sc45["items"] + [{"kind": "pin", "label": "Hawaii", "at_word": "Texas"}])
        r45b = SC.check(dict(sc45b, type="reaper_scene"))
        ok(r45b["ok"] and [i["label"] for i in r45b["scene"]["items"]] == ["Texas", "United States"],
           f"   an off-map region (Hawaii on the USA's frame) never reaches the drawer ({r45b['dropped']})")
        why45 = SC._fits(dict(sc45, form=fm45), 4.0)
        ok(why45 == "" and not dec45, f"   the plan's fit check draws it in 'drawn' mode - no picture, no decode ({why45!r})")
        # (units 4+5 review) the picture on the frame's pixels; the word times of the drawn items only; the fit check's timing
        ok("left:90px;top:90px;width:1920px;height:1080px" in html45 and html45.count("left:90px;top:90px") == 2
           and ".rdz-stage{position:absolute;left:-90px;top:-90px" in html45.replace(" ", "")
           and re.search(r'\.rdz-plit",\{opacity:0\},\{opacity:1,duration:0\.600,ease:"power1\.out"\},1\.000\);', js45),
           "   (units 4+5 b) the map and its lit countries sit on the frame's pixels - 90 px in from the stage's -90 px overscan, where the "
           "pins are projected; the lit land fades in on the scene's first word (the pin's, 1.0 s)")
        sc45c = dict(sc45, items=[{"kind": "pin", "label": "Texas", "at_word": "Texas"}, {"kind": "pin", "label": "Hawaii", "at_word": "Hawaii"},
                                  {"kind": "country", "label": "United States", "at_word": "Texas"}])
        c45c, _ = page(lambda c: SC.reaper_scene(c, 0.0, 4.0, form=fm45, times=[1.0, 1.5, 2.0], **sc45c))
        mp45 = os.path.join(GEOM.CACHE, f"place_{sig45}_meta.json")
        with open(mp45, "w") as fh45:                    # (Texas 60 px from the top: check keeps it, the drawer drops its pin)
            json.dump(dict(meta45, lat_c=meta45["lat_c"] + (60 - py45) / meta45["ky"], names=a45["names"], center=a45["center"],
                           span=a45["span"]), fh45)
        try:
            c45d, _ = page(lambda c: SC.reaper_scene(c, 0.0, 4.0, form=fm45, times=[1.0, 2.0], **sc45))
        finally:
            with open(mp45, "w") as fh45:
                json.dump(dict(meta45, names=a45["names"], center=a45["center"], span=a45["span"]), fh45)
        ok(c45c._times_used["times"] == [1.0, 2.0] and c45c._times_used["of"] == 2
           and c45d._times_used["times"] == [2.0] and c45d._times_used["of"] == 1,
           f"   (units 4+5 b) each drawn item keeps its own word's time - a region check() dropped (Hawaii) and a pin the drawer dropped "
           f"(over the top) take theirs along ({c45c._times_used}, {c45d._times_used})")
        why45s = SC._fits(dict(sc45, form=fm45), 1.5)
        ok("too short" in why45s and not dec45,
           f"   (units 4+5 b) the plan's fit check times the pins like the real draw - a 1.5 s shot is too short for a pin ({why45s!r})")
    finally:
        SC.PLACE_ON, SC.UNLOCKED, GEOM.CACHE, GEOM.render, GEOM._src = keep45
    # (RI3 SC3 unit 6) the 'scenes maps' step: before the pages, one map at a time, the smallest sharp picture, never a raise
    keep6 = (SC.PLACE_ON, GEOM.CACHE, GEOM._src)
    SC.PLACE_ON = True
    GEOM._src = lambda *a, **k: (_ for _ in ()).throw(AssertionError("a decode in the maps test"))
    try:
        pr6 = os.path.join(TMP, "projects6")
        os.makedirs(os.path.join(pr6, "v6"), exist_ok=True)
        C6 = lambda lb, aw=None: {"kind": "country", "label": lb, "at_word": aw or lb.split()[-1]}      # noqa: E731
        pc6 = lambda *its: {"type": "reaper_scene", "v": 1, "beat": "place", "items": list(its), "form": {"layout": "centre"}}  # noqa
        plan6 = {"shots": [{"id": 1, "start": 0.0, "template": pc6(C6("United States", "Texas"),
                                                                   {"kind": "pin", "label": "Texas", "at_word": "Texas"})},
                           {"id": 2, "start": 4.0, "template": pc6(C6("France"))},
                           {"id": 3, "start": 8.0, "template": pc6(C6("France"))},
                           {"id": 4, "start": 12.0, "template": {"type": "reaper_scene", "v": 1, "beat": "number",
                                                                 "items": [{"kind": "stat", "value": 3, "at_word": "three"}]}},
                           {"id": 5, "start": 16.0}]}
        raw6 = json.dumps(plan6).encode()
        with open(os.path.join(pr6, "v6", "plan.json"), "wb") as fh6:
            fh6.write(raw6)
        calls6 = []

        def frender6(key, names, center=None, span=None, tint=None, dim=None, w=None, h=None, others=None, scale=1):
            calls6.append((tuple(names), scale))
            sig = GEOM._sig(names, center, span, tint, dim, w, h, others, scale)
            out = {k: os.path.join(GEOM.CACHE, f"{key}_{sig}_{k}{ext}") for k, ext in (("base", ".jpg"), ("lit", ".png"), ("meta", ".json"))}
            os.makedirs(GEOM.CACHE, exist_ok=True)
            for p in out.values():
                open(p, "wb").close()
            return out

        def run6(ram, cache, clock=None, render=frender6):
            GEOM.CACHE = os.path.join(TMP, cache)
            calls6.clear()
            lines = []
            r = SC.maps("v6", root=pr6, ram=lambda: ram, render=render, clock=clock or (lambda: 0.0), peak=lambda: 321.0,
                        say=lines.append)
            return r, list(calls6), lines
        us6, fr6 = GEOM.place_args(["United States"]), GEOM.place_args(["France"])
        need6 = (SC._map_scale(us6["span"], 8.0), SC._map_scale(fr6["span"], 8.0))
        r6, c6, l6 = run6(8.0, "mapcache6a")
        with open(os.path.join(pr6, "v6", "plan.json"), "rb") as fh6:
            same6 = fh6.read() == raw6
        rec6 = json.load(open(os.path.join(pr6, "v6", "scenes_maps.json"), encoding="utf-8"))
        ok(sorted(c6) == sorted([(tuple(us6["names"]), need6[0]), (tuple(fr6["names"]), need6[1])])
           and [m["status"] for m in r6["maps"]] == ["made", "made"] and c6 == sorted(c6, key=lambda x: -x[1])
           and same6 and rec6["peak_mb"] == 321.0 and all(x.startswith("[maps] ") for x in l6) and SC.has_place("v6", pr6),
           f"(RI3 SC3 unit 6) the maps step: each place scene's map once (France twice: one map), the smallest sharp picture "
           f"{need6}, the smaller pictures first, its record next to the plan - plan.json untouched ({c6}, {l6[-1]!r})")
        r6b, c6b, _ = run6(8.0, "mapcache6a")
        ok(not c6b and [m["status"] for m in r6b["maps"]] == ["cached", "cached"],
           f"   a map already cached is never made again ({r6b['maps']})")
        r6c, c6c, _ = run6(2.0, "mapcache6c")
        ok(len(c6c) == 2 and all(s >= 2 for _, s in c6c), f"   2 GB free: a half-size picture at least ({c6c})")
        r6d, c6d, l6d = run6(1.0, "mapcache6d")
        r6e, c6e, _ = run6(None, "mapcache6e")
        ok(not c6d and not c6e and len(r6d["maps"]) == 2 and len(r6e["maps"]) == 2
           and all(m["status"] == "skipped" and m["why"].startswith("ram") for m in r6d["maps"] + r6e["maps"])
           and "drops at the page build" in l6d[-1],
           f"   under 1.5 GB free, or none known: no map - those scenes drop at the page build, their shots keep their footage "
           f"({r6d['maps']}, {r6e['maps']})")
        r6f, c6f, _ = run6(8.0, "mapcache6f", clock=lambda: 200.0 if calls6 else 0.0)
        ok(len(c6f) == 1 and [m["status"] for m in r6f["maps"]].count("skipped") == 1
           and any("time" in str(m.get("why")) for m in r6f["maps"]),
           f"   past its {SC.MAPS_BUDGET_S:.0f} s budget the rest are skipped ({r6f['maps']})")
        r6g, c6g, _ = run6(8.0, "mapcache6g", render=lambda *a, **k: (_ for _ in ()).throw(MemoryError("test")))
        ok(len(r6g["maps"]) == 2 and all(m["status"] == "failed" and "MemoryError" in m["why"] for m in r6g["maps"]),
           f"   a render that fails never stops the step nor the build ({r6g['maps']})")
        SC.PLACE_ON = False
        try:
            r6h, c6h, l6h = run6(8.0, "mapcache6h")
            hp6 = SC.has_place("v6", pr6)
        finally:
            SC.PLACE_ON = True
        ok(not c6h and not r6h["maps"] and "no place scene" in l6h[0] and hp6 is False,
           f"   off (PLACE_ON False): no map, nothing read but the switch ({l6h})")
        SC.main(["maps", "no_such_project_6"])           # (always returns: the build goes on either way)
        from studio import render_parts as RP6
        nm6 = RP6.build_parts.__code__.co_names
        runs6, keep6r, keep6h = [], RP6.subprocess.run, SC.has_place
        try:
            RP6.subprocess.run = lambda args, **kw: runs6.append((list(args), kw)) or type("R", (), {"returncode": 0})()
            SC.has_place = lambda slug, root=None: slug == "v6"
            RP6._scene_maps("v6")
            RP6._scene_maps("other6")
            RP6.subprocess.run = lambda *a, **k: (_ for _ in ()).throw(OSError("test"))
            with contextlib.redirect_stdout(io.StringIO()) as so6:
                RP6._scene_maps("v6")
        finally:
            RP6.subprocess.run, SC.has_place = keep6r, keep6h
        ok("_scene_maps" in nm6 and nm6.index("_scene_maps") < nm6.index("_build_each") and len(runs6) == 1
           and runs6[0][0][1:] == ["-m", "studio.scenes", "maps", "v6"]
           and (os.name != "nt" or runs6[0][1].get("creationflags") == 0x4000) and "[maps]" in so6.getvalue(),
           f"   render_parts.build_parts makes the maps before the pages: a child process at below-normal priority, only for a plan "
           f"with a place scene, a failure only said ({runs6})")
        from app import jobs as J6
        from studio import cardgate as CG6
        realj6 = (J6.run_proc, J6.stage, J6.log, J6.save, J6.clean_parts, J6.fill_empty, J6.n_shots, J6.PROJ, CG6.scan, SC.has_place)
        callsj6, seqj6 = [], []
        os.makedirs(os.path.join(TMP, "projects6j", "v6j_p1", "hf"), exist_ok=True)
        try:
            J6.run_proc = lambda j, args, **k: (callsj6.append(" ".join(str(x) for x in args[2:])), 0)[1]
            J6.stage, J6.log, J6.save = (lambda j, *a, **k: None), (lambda j, m: None), (lambda j: None)
            J6.clean_parts, J6.fill_empty, J6.n_shots = (lambda j: None), (lambda j: None), (lambda j: 1)
            J6.PROJ, CG6.scan = os.path.join(TMP, "projects6j"), (lambda slug: None)
            for hp in (True, False):
                callsj6.clear()
                SC.has_place = lambda slug, root=None, hp=hp: hp
                J6.s_build({"id": "x6", "slug": "v6j", "options": {}, "stages": {"build": {"status": "running"}}})
                seqj6.append(list(callsj6))
        finally:
            (J6.run_proc, J6.stage, J6.log, J6.save, J6.clean_parts, J6.fill_empty, J6.n_shots, J6.PROJ, CG6.scan,
             SC.has_place) = realj6
        ok(seqj6 == [["-m studio.slice v6j 1", "-m studio.scenes maps v6j", "-m studio.hf_build v6j_p1"],
                     ["-m studio.slice v6j 1", "-m studio.hf_build v6j_p1"]],
           f"   the studio's build job makes the maps after the slice and before the pages - only for a plan with a place scene "
           f"({seqj6})")
        # (RI3 SC3 review round 3) the small fixes of the units 4+5 b re-review, the unit 6 review and the 3b / 2c list check
        ok(SC._map_scale(140, 1.0) == 4 and SC._map_scale(60, 1.0) is None and SC._map_scale(60, 0.4) is None
           and SC._map_scale(30, 2.0) == 2 and SC._map_scale(30, 3.5) == 1 and SC._map_scale(30, 0.6, big=False) == 1,
           "(RI3 SC3 round 3) memory: under 1.5 GB only a small AND sharp picture (a span over 128 degrees), none under 0.5 GB; only "
           "the 5400 px picture on a PC: its full size")
        os.makedirs(os.path.join(pr6, "v6b"), exist_ok=True)
        tps6b = [pc6(C6("Guinea Bissau")),
                 pc6(C6("United States", "Texas"), {"kind": "pin", "label": "Hawaii", "at_word": "Hawaii"},
                     {"kind": "pin", "label": "Texas", "at_word": "Texas"}),
                 pc6(C6("France"), C6("France")), pc6(C6("Congo")),
                 pc6({"kind": ["country"], "label": "Peru", "at_word": "Peru"})]
        with open(os.path.join(pr6, "v6b", "plan.json"), "w", encoding="utf-8") as fh6:
            json.dump({"shots": [{"id": i + 1, "start": i * 4.0, "template": t} for i, t in enumerate(tps6b)]}, fh6)
        GEOM.CACHE = os.path.join(TMP, "mapcache6r")
        os.makedirs(GEOM.CACHE, exist_ok=True)
        stale6, fresh6 = os.path.join(GEOM.CACHE, "place_x_base.jpg.1.tmp"), os.path.join(GEOM.CACHE, "place_y_base.jpg.2.tmp")
        for p6 in (stale6, fresh6):
            open(p6, "wb").close()
        os.utime(stale6, (1, 1))
        calls6.clear()
        r6r = SC.maps("v6b", root=pr6, ram=lambda: 8.0, render=frender6, clock=lambda: 0.0, peak=lambda: 1.0, say=lambda m: None)
        page6 = []
        for t in tps6b:
            rr = SC.check(dict(t), strict=False)
            if rr["ok"]:
                page6.append(GEOM.cached([GEOM.resolve_country(i["label"]) for i in rr["scene"]["items"] if i["kind"] == "country"]))
        ok(len(calls6) == 3 and len(page6) == 3 and all(page6) and not os.path.exists(stale6) and os.path.exists(fresh6),
           f"   the maps step makes exactly the maps the page build looks up - a name only the matcher reads (Guinea Bissau), a dropped "
           f"region, a country named twice; a refused scene none; a killed render's stale temp file swept, a fresh one kept "
           f"({sorted(c[0] for c in calls6)}, {[m['status'] for m in r6r['maps']]})")
        keep6m, SC.MAPS_MAX = SC.MAPS_MAX, 1
        try:
            GEOM.CACHE = os.path.join(TMP, "mapcache6m")
            calls6.clear()
            r6m = SC.maps("v6b", root=pr6, ram=lambda: 8.0, render=frender6, clock=lambda: 0.0, peak=lambda: 1.0, say=lambda m: None)
        finally:
            SC.MAPS_MAX = keep6m
        l6s = []
        for bad6 in ("../v6", "..", "C:\\Windows", "/etc", "a/b", ""):
            SC.maps(bad6, root=pr6, ram=lambda: 8.0, render=frender6, say=l6s.append)
        ok(len(calls6) == 1 and [m["status"] for m in r6m["maps"]].count("skipped") == 2
           and all("cap" in m["why"] for m in r6m["maps"] if m["status"] == "skipped")
           and len(l6s) == 6 and all("no project name" in x for x in l6s),
           f"   at most MAPS_MAX maps a build (the rest skipped: 'cap'); a name that is no project (.., a path) is refused ({l6s[:2]})")
        os.makedirs(os.path.join(TMP, "root6c", "projects", "v6c"), exist_ok=True)
        with open(os.path.join(TMP, "root6c", "projects", "v6c", "plan.json"), "w", encoding="utf-8") as fh6:
            json.dump({"shots": [{"id": 1, "start": 0.0, "template": pc6(C6("France"))}]}, fh6)
        keep6root, SC.ROOT = SC.ROOT, os.path.join(TMP, "root6c")
        GEOM.CACHE = os.path.join(TMP, "mapcache6c2")
        try:
            with contextlib.redirect_stdout(io.StringIO()) as so6c:
                SC.main(["maps", "v6c"])
        finally:
            SC.ROOT = keep6root
        rec6c = json.load(open(os.path.join(TMP, "root6c", "projects", "v6c", "scenes_maps.json"), encoding="utf-8"))
        ok(len(rec6c["maps"]) == 1 and rec6c["maps"][0]["status"] in ("failed", "skipped") and "[maps]" in so6c.getvalue(),
           f"   the CLI (`python -m studio.scenes maps <slug>`) runs the real step - the real render (its decode refused in this "
           f"test) or this PC's real memory rule - and writes its record ({rec6c['maps']})")
        import dis
        ins6 = [(i.opname, i.argval) for i in dis.get_instructions(RP6.build_parts)]
        at6 = {n: next(k for k, (op, av) in enumerate(ins6) if av == n and op.startswith("LOAD"))
               for n in ("slice_project", "_scene_maps", "_build_each")}
        ok(at6["slice_project"] < at6["_scene_maps"] < at6["_build_each"],
           f"   render_parts.build_parts: the slice, THEN the maps, then the pages ({at6})")
        logs6, keepj6 = [], (J6.run_proc, J6.stage, J6.log, J6.save, J6.clean_parts, J6.fill_empty, J6.n_shots, J6.PROJ, CG6.scan,
                             SC.has_place)
        try:
            J6.run_proc = lambda j, args, **k: ((_ for _ in ()).throw(OSError("no python")) if "studio.scenes" in args else 0)
            J6.stage, J6.log, J6.save = (lambda j, *a, **k: None), (lambda j, m: logs6.append(m)), (lambda j: None)
            J6.clean_parts, J6.fill_empty, J6.n_shots = (lambda j: None), (lambda j: None), (lambda j: 1)
            J6.PROJ, CG6.scan, SC.has_place = os.path.join(TMP, "projects6j"), (lambda slug: None), (lambda slug, root=None: True)
            try:
                J6.s_build({"id": "x6", "slug": "v6j", "options": {}, "stages": {"build": {"status": "running"}}})
                raised6 = None
            except Exception as e6:                       # noqa: BLE001
                raised6 = f"{type(e6).__name__}: {e6}"
        finally:
            (J6.run_proc, J6.stage, J6.log, J6.save, J6.clean_parts, J6.fill_empty, J6.n_shots, J6.PROJ, CG6.scan,
             SC.has_place) = keepj6
        ok(raised6 is None and any(m.startswith("[maps] the place scenes' maps were not made (OSError)") for m in logs6),
           f"   the build job: a maps child that cannot start is only said in the job's log - the pages are built ({raised6}, {logs6})")
        tw6 = [{"kind": "pin", "label": "Hawaii", "at_word": "Texas"}, {"kind": "pin", "label": "Texas", "at_word": "Texas"},
               C6("United States", "Texas")]
        tk6 = SC.check({"type": "reaper_scene", "v": 1, "beat": "place", "items": tw6})["scene"]["items"]
        ok([i["label"] for i in tk6] == ["Texas", "United States"] and SC._place_times(tw6, tk6, [0, 1], [1.0, 2.0, 3.0]) == [2.0, 3.0]
           and SC._place_times(tw6, tk6, [0, 1], [1.0, float("nan"), 3.0]) is None,
           f"   (units 4+5 b) a dropped twin on the same word (Hawaii said on 'Texas') never hands the kept pin its time; a time that is "
           f"no number: the scene's own pace ({SC._place_times(tw6, tk6, [0, 1], [1.0, 2.0, 3.0])})")
        wr6 = list(reversed([{"w": "sailed", "s": 0.0}, {"w": "to", "s": 0.3}, {"w": "New", "s": 0.6}, {"w": "Mexico", "s": 1.0},
                             {"w": "that", "s": 1.3}]))
        wg6 = [{"w": "the", "s": 0.0}, {"w": "Gulf", "s": 0.3}, {"w": "of", "s": 0.6}, {"w": "Mexico", "s": 1.0}, {"w": "again.", "s": 1.3}]
        mr6 = SC.said(SC.check(pc6(C6("Mexico")))["scene"], wr6, 0.8, 3.0)
        mg6 = SC.said(SC.check(pc6(C6("Mexico")))["scene"], wg6, 0.8, 3.0)
        ok("not said" in mr6 and "not said" in mg6 and SC._names_place("It hit Texas ! Sea levels rose."),
           f"   (2c) the words read in time order (a reversed list); 3 words before the cut ('Gulf of | Mexico'); a word that is only "
           f"punctuation ends a sentence ({mr6!r}, {mg6!r})")
    finally:
        SC.PLACE_ON, GEOM.CACHE, GEOM._src = keep6
    # (R1 round 3 - the window fix's review) the item's own message, a number written without its sign, the 0.3 s edge, the scene's start
    two = lambda a1, a2: SC.check(dict(type="reaper_scene", v=1, beat="number", items=[  # noqa: E731
        {"kind": "stat", "value": "300000", "prefix": "$", "suffix": "", "label": "FIRST PRICE", "at_word": a1},
        {"kind": "stat", "value": "429000", "prefix": "$", "suffix": "", "label": "SOLD FOR", "at_word": a2}]))["scene"]
    w2 = [{"w": w, "s": s} for w, s in (("it", 0.2), ("was", 0.5), ("$300,000", 0.9), ("then", 1.6), ("$429,000.", 2.85))]
    m2 = SC.said(two("$300,000", "$429,000"), w2, 0.0, 3.0)
    ok(m2.startswith("item 2's at_word") and "said too late" in m2,
       f"(R1 round 3) the second item said in its shot's last 0.3 s: the scene drops with that item's own words ({m2})")
    m3 = SC.said(stat_("429,000"), wl, 0.0, 3.0)
    ok("said too late" in m3, f"(R1 round 3) an at_word written without its $ ('429,000' for '$429,000.') said too late: that "
       f"message, never 'not said' ({m3})")
    we = lambda s: [{"w": "listed", "s": 0.6}, {"w": "$429,000.", "s": s}]  # noqa: E731
    m5, m6 = SC.said(stat_("$429,000"), we(3.7), 0.0, 4.0), SC.said(stat_("$429,000"), we(3.69), 0.0, 4.0)
    ok("said too late" in m5 and m6 == "", f"(R1 round 3) the edge: a word at its shot's end - 0.3 s drops, 0.01 s before it stays "
       f"({m5} / {m6!r})")
    w4 = [{"w": w, "s": s} for w, s in (("$300,000", 1.0), ("and", 2.0), ("then", 3.0), ("$429,000", 4.0), ("sold", 5.0))]
    m4 = SC.said(two("$429,000", "$300,000"), w4, 0.0, 8.0)
    ok(m4.startswith("item 2's at_word") and "before its scene comes on (3.75 s" in m4,
       f"(R1 round 3) an item said before its scene comes on (on its first item's word, 4.0 s: the render times its items only "
       f"from 3.45 s) drops - never a whole scene at its own pace ({m4})")
    w5 = [{"w": w, "s": s} for w, s in (("so", 1.0), ("$429,000", 4.0), ("then", 4.5), ("$300,000", 5.0))]
    m7 = SC.said(two("$429,000", "$300,000"), w5, 0.0, 8.0)
    ok(m7 == "", f"(R1 round 3) its items said in their order after its first item's word: the scene stays ({m7!r})")
    ok(SC._on(two("$429,000", "$300,000"), w5, 0.0, 8.0) == 3.75 and SC._on(two("$300,000", "$429,000"), w2, 0.0, 3.0) == 0.0,
       "(R1 round 3) the scene's start is the render's own (tplsync.place): LEAD before its first item's word, on the cut when that "
       "is under 0.8 s in")
    w3 = [{"w": w, "s": i * 0.3} for i, w in enumerate("three quarters of them sold and the third boat sank".split())]
    ok(SC.said(g_(75, "75%", lab="SOLD", aw="three"), w3, 0.0, 4.0) == ""
       and "not said" in SC.said(g_(33, "33%", lab="SANK", aw="third"), w3, 0.0, 4.0),
       "... 'three quarters' = 75; an ordinal ('the third boat') is no share")
    ok("a quote beat: exactly 1" in SC.spec_text(), "the planner's text says one quote a scene")
    from studio import diagram as DG
    try:
        page(lambda c: DG.draw_layer(c, 1.0, 5.0, [dict(kind="stat", value=5, x=0.5, y=0.5, label="A"),
                                                  dict(kind="stat", value=6, x=0.5, y=0.5, label="B")], apart=True))
        ok(False, "two items drawn over each other are refused (apart)")
    except ValueError as e:
        ok("overlap" in str(e), f"two items drawn over each other are refused, nothing drawn ({e})")
    c, _ = page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form={"layout": "split", "entrance": "count", "profile": "full", "camera": "push"},
                                          times=[1.5, 3.0], **NUM))
    js = "".join(c.js)
    ok("toLocaleString" in js and "v:11.2," in js and "v:8.45," in js, "a stat (entrance count) counts up to its exact number")
    ok("scale:1.05" in js, "full: the camera moves - one push that settles, then holds")
    c2, _ = page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form={"profile": "lite", "camera": "push"}, **NUM))
    ok("scale:1.05" not in "".join(c2.js) and "filter:none" in "".join(c2.els), "lite: a held camera, no glow")
    c3, _ = page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form={"entrance": "rise"}, **NUM))
    ok("toLocaleString" not in "".join(c3.js) and "$11.2M" in "".join(c3.els), "rise: the number as it ends from the start (no count)")
    try:
        page(lambda c: SC.reaper_scene(c, 1.0, 1.2, **NUM))
        ok(False, "a shot too short for its scene is refused")
    except SC.SceneError as e:
        ok("too short" in e.plain, f"a shot too short for its scene: {e.plain}")
    c4, _ = page(lambda c: SC.reaper_scene(c, 1.0, 4.0, form={"entrance": "count"}, times=[3.9, 3.95], **NUM))
    ts = [float(x) for x in re.findall(r'tl\.fromTo\("[^"]*\.rdz-sv\d+",\{scale[^}]*\},\{[^}]*\},([0-9.]+)\)', "".join(c4.js))]
    ok(ts and max(ts) <= 1.0 + 4.0 - 0.4 - SC._own_s({"kind": "stat"}, None) + 1e-6, f"every entrance done 0.4 s before the cut (its words late: {ts})")

    try:
        c5, _ = page(lambda c: SC.reaper_scene(c, 1.0, 6.0, dur=99, ctx="x", **NUM))
        ok(True, "a plan key named dur / ctx lands in the unknown keys (dropped) - never a TypeError before the lock (round 2)")
    except TypeError as e:
        ok(False, f"a plan key named dur / ctx: {e}")
    c6, _ = page(lambda c: SC.reaper_scene(c, 1.0, 4.0, form={"entrance": "rise"}, times=[3.0, 3.9], **MIX))
    js6 = "".join(c6.js)
    ends = [float(a) + float(d) for d, a in re.findall(r'\.rdz-(?:ga|gn|cv|cb|cd|cl)\d+[^"]*",\{[^}]*\},\{[^}]*duration:([0-9.]+)[^}]*\},([0-9.]+)\)', js6)]
    ok(ends and max(ends) <= 1.0 + 4.0 - 0.4 + 1e-6, f"every element's every tween done 0.4 s before the cut - a gauge's arc, a chart's "
                                                     f"last value (round 2) (last ends {max(ends) if ends else None})")
    try:
        page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form={"layout": "left_third"}, **dict(QUO, items=[dict(QUO["items"][0],
             text="Wwwwwwwwwwww " * 9)])))
        ok(False, "a quote too long for its place is refused")
    except SC.SceneError as e:
        ok("too long" in e.plain, f"a quote too long for its place is refused - never spilling under its by line (round 2) ({e.plain})")
    c7, _ = page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form={"layout": "centre"}, **QUO))
    ok("<br>" in "".join(c7.els) and "white-space:nowrap" in "".join(c7.els), "a quote's lines are broken here, never by the browser (round 2)")
    from studio import vlang as VL
    VL.use("fr")
    try:
        c8, _ = page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form={"entrance": "rise"}, **{"v": 1, "beat": "number", "items": [
            {"kind": "stat", "value": "45,000", "suffix": " TONS", "at_word": "x"}]}))
    finally:
        VL.use(None)
    ok("45,000" not in "".join(c8.els) and "45" in "".join(c8.els), "a stat with no count-up shows its number in the page's language (round 2)")
    c9, _ = page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form={"backdrop": "footage", "camera": "pan", "profile": "full"}, **NUM))
    ok("left:-90px" in "".join(c9.els), "the dim over the footage overscans: a pan never shows an undimmed strip (round 2)")
    # (RI3 R2a) the list beat - off: as before, byte for byte; on (LIST_ON): rows, each on its own word, every word of a row said
    lst = lambda *rows, **kw: dict(type="reaper_scene", v=1, beat="list",   # noqa: E731
                                   items=[{"kind": "row", "text": t_, "at_word": a_} for t_, a_ in rows], **kw)
    L3 = lst(("THE BILGE PUMP", "bilge"), ("THE RADIO", "radio"), ("THE ENGINE", "engine"), title="WHAT FAILED")
    FM2a = {"layout": "split", "entrance": "pop", "profile": "full", "camera": "pan"}
    snap2a = lambda: (SC.spec_text(), SC.tags("Number one: the bilge pump."), SC.tags("Number one costs 3 million dollars."),   # noqa: E731
                      [SC.form(f"s{i}", i, x, lite=bool(i % 2)) for i in range(12) for x in (NUM, MIX, QUO)], SC.qa_cases(),
                      [SC.check_form(dict(FM2a, layout=l_), x) for l_ in SC.FORMS["layout"] for x in (NUM, QUO)],
                      [SC.check(x) for x in (NUM, MIX, QUO)], SC.tags("It took off from Texas."), SC.tags('He said: "Never."'))
    env2a_keep = os.environ.pop("YTA_REAPER_LIST", None)   # (R2a-2: a tester's switch is never inherited here - restored after;
    env2a_place = os.environ.pop("YTA_REAPER_PLACE", None)   #  R2a-3: the place beat's too; R2b-2: the timeline's)
    env2a_tl = os.environ.pop("YTA_REAPER_TIMELINE", None)
    env2a_vs = os.environ.pop("YTA_REAPER_VERSUS", None)   # (R2c: the versus's too)
    env2a_ex = os.environ.pop("YTA_REAPER_EXPLAIN", None)   # (R2d: the explain's too)
    off2a = snap2a()
    import hashlib as _h2a
    GOLD2a = ("6830dc73fb30102a2ebf66596a5175cef3f2c9e772110540a30c736403fe7144",    # (R2a-2: main 90a87ab3's own off state -
              "3cc004e77231d182e0131f7158337f9070f0004fd4d6b06cad0566f4cbf4f92f")    #  .patchwork-free: computed there, pinned here)
    gh2a = (_h2a.sha256(off2a[0].encode("utf-8")).hexdigest(),
            _h2a.sha256(json.dumps(off2a[1:], sort_keys=True, default=str).encode("utf-8")).hexdigest())
    ok(gh2a == GOLD2a, f"(RI3 R2a-2) off: the planner's text and the other beats' tags, forms, QA cases and checks are MAIN's own "
                       f"bytes (sha256 pinned from main 90a87ab3, before the list beat) ({gh2a[0][:12]}, {gh2a[1][:12]})")
    pg_off = page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form=FM2a, times=[1.5, 3.0], **NUM))[0]
    pq_off = page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form=FM2a, times=[2.0], **QUO))[0]
    gp2a = tuple(_h2a.sha256(("".join(p_.els) + "".join(p_.js)).encode("utf-8")).hexdigest() for p_ in (pg_off, pq_off))
    ok(gp2a == ("566a34001e38167aa04d5035ff9bc90763349bbb6797338280bb08c4a909fcd2",
                "e72858db1e0e41b8d35c29f9b15ce3cd4f9d3a5f9e5b759b0420e0b185516229"),
       f"(RI3 R2a-3) off: a number scene's and a quote scene's PAGE are main's own bytes (sha256 pinned from main 90a87ab3) "
       f"({gp2a[0][:12]}, {gp2a[1][:12]})")
    ck_off = SC.check(L3)
    ok(SC.LIST_ON is False and off2a[0] == off_text and off2a[1] == "" and off2a[2] == "[number] " and not ck_off["ok"]
       and ck_off["why"][0].startswith("beat 'list'") and "kind 'row'" in ck_off["why"][1],
       f"(RI3 R2a) off (LIST_ON False): a list scene is refused - its beat, its kind -, the planner's text and the tags as before "
       f"({ck_off['why'][:2]})")
    keep2a = SC.LIST_ON
    SC.LIST_ON = True
    try:
        on2a = snap2a()
        pg_on = page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form=FM2a, times=[1.5, 3.0], **NUM))[0]
        ok(on2a[0].startswith(off_text) and on2a[0][len(off_text):].startswith("LISTS:") and '"beat": "list"' in on2a[0]
           and '"kind": "row"' in on2a[0] and on2a[1] == "[list] " and on2a[2] == "[number, list] " and on2a[3:] == off2a[3:]
           and "".join(pg_on.els) == "".join(pg_off.els) and "".join(pg_on.js) == "".join(pg_off.js),
           "   on: the planner's text gains the list part after the rest (its example checked), [list] after a line's other tags; "
           "every other beat's tags, forms, QA cases, checks and drawing byte for byte as off")
        r2a = SC.check(L3)
        ex2a = SC.check(json.loads(json.dumps(SC.LIST_EXAMPLE[0])))
        ok(r2a["ok"] and [i["text"] for i in r2a["scene"]["items"]] == ["THE BILGE PUMP", "THE RADIO", "THE ENGINE"]
           and SC.check(r2a["scene"]) == dict(r2a, dropped=[]) and ex2a["ok"],
           f"   on: a list scene passes, the same checked twice; the planner's example passes its own check ({r2a['why']})")
        rk2a = SC.check(dict(lst(), items=[{"kind": "row", "text": "THE RADIO", "at_word": "radio", "color": "#f00", "font": "Evil",
                                            "x": 0.1}]))
        rs2a = SC.check(dict(lst(), items=[{"kind": "row", "text": "THE RADIO", "at_word": "radio", "color": "#f00"}]), strict=True)
        ok(rk2a["ok"] and sorted(rk2a["dropped"]) == ["row.color", "row.font", "row.x"] and "#f00" not in json.dumps(rk2a["scene"])
           and not rs2a["ok"] and "unknown key 'color'" in rs2a["why"][0],
           f"   a row's colour / font / place keys are dropped (strict: refused) - never reach a drawer ({rk2a['dropped']})")
        bad2a = (SC.check(lst(*[("ROW", "row")] * 7)), SC.check(lst(("A" * 29, "a"))), SC.check(lst(("THE <RADIO>", "radio"))),
                 SC.check(dict(lst(), items=[{"kind": "row", "text": "THE RADIO"}])),
                 SC.check(dict(lst(), items=[{"kind": "stat", "value": 5, "at_word": "five"}])),
                 SC.check(lst(("   ", "radio"))), SC.check(lst(("שלום", "radio"))), SC.check(lst(("- . -", "radio"))),
                 SC.check(dict(lst(), items=[{"kind": "row", "text": ["THE", "RADIO"], "at_word": "radio"}])),
                 SC.check(lst()), SC.check(lst(("THE\u200bRADIO", "radio"))),
                 SC.check(dict(lst(), items=[{"kind": "row", "text": "THE RADIO", "at_word": "radio"}, {"kind": "quote", "text": "x",
                                                                                                   "at_word": "x"}])))
        w2a = [b["why"][0] if b["why"] else "" for b in bad2a]
        ok([b["ok"] for b in bad2a] == [False] * 12 and "items: 7" in w2a[0] and "over 28" in w2a[1] and "holds '<'" in w2a[2]
           and "no at_word" in w2a[3] and "kind 'stat'" in w2a[4] and "no word" in w2a[5] and "right-to-left" in w2a[6]
           and "no word" in w2a[7] and "no text" in w2a[8] and "items: 0" in w2a[9] and "U+200B" in w2a[10]
           and "kind 'quote'" in bad2a[11]["why"][-1],
           f"   refused: 7 rows, a row over 28 characters, a bad character, no at_word, a stat or a quote in a list, a blank row, a "
           f"right-to-left row, punctuation only, a row that is no text, no rows, a zero-width space ({w2a})")
        # said: every word of a row said near its shot (a quote's window), its numbers said, the rows in the order they are said
        wl2a = [{"w": w, "s": round(0.4 * i, 2)} for i, w in enumerate(
            "First, the bilge pump failed. Second, the radio. Third, the engine.".split())]
        sd2a = lambda sc_, ws_=wl2a, t1=5.0: SC.said(SC.check(sc_)["scene"], ws_, 0.0, t1)   # noqa: E731
        m2a = (sd2a(L3), sd2a(lst(("THE BILGE PUMPS", "bilge"), ("THE RADIO", "radio"))),
               sd2a(lst(("A BILGE PUMP", "bilge"))), sd2a(lst(("THE BILGE", "bilge"), ("PUMP FAILED", "pump"))),
               sd2a(lst(("BILGE PUMP", "bilge"), ("THE RADIO", "radio"), ("THE ENGINE", "engine"))))
        ok(m2a[0] == "" and "'pumps'" in m2a[1] and "not said in its shot" in m2a[1] and "'a'" in m2a[2] and m2a[3] == ""
           and m2a[4] == "", f"   said: every word of a row said near its shot - never a word added ('pumps', 'a'); a row may be "
                            f"part of its entry ({m2a})")
        wd2a = [{"w": w, "s": round(0.4 * i, 2)} for i, w in enumerate("Then two bilge pumps failed at sea.".split())]
        wd2b = [{"w": w, "s": round(0.4 * i, 2)} for i, w in enumerate("Then three bilge pumps failed at sea.".split())]
        n2a = (sd2a(lst(("2 BILGE PUMPS", "bilge")), wd2a), sd2a(lst(("2 BILGE PUMPS", "bilge")), wd2b))
        ok(n2a[0] == "" and "not said" in n2a[1] and "2 BILGE PUMPS" in n2a[1],
           f"   said: a number in a row is said in its shot (two = 2; three is no 2) ({n2a})")
        wo2a = [{"w": w, "s": s} for w, s in (("So", 0.0), ("the", 0.5), ("pump", 1.0), ("and", 1.2), ("the", 1.3), ("radio", 1.5),
                                              ("failed.", 1.8), ("Nothing", 2.2), ("else.", 2.6))]
        o2a = (sd2a(lst(("THE RADIO", "radio"), ("THE PUMP", "pump")), wo2a, 4.0), sd2a(lst(("THE PUMP", "pump"), ("THE RADIO", "radio")),
                                                                                       wo2a, 4.0))
        ok("order they are said" in o2a[0] and o2a[1] == "",
           f"   said: the rows in the order they are said - one said only before the row above it drops the scene ({o2a})")
        wl2b = [dict(w) for w in wl2a] + [{"w": "Fourth,", "s": 4.85}, {"w": "flares.", "s": 4.9}]
        lt2a = sd2a(lst(("THE BILGE PUMP", "bilge"), ("FLARES", "flares")), wl2b, 5.0)
        ok("said too late" in lt2a, f"   said: a row said in its shot's last 0.3 s drops the scene (R1's strict rule) ({lt2a})")
        # HOW: its form, frozen; its shape
        fl2a = [SC.form(f"s{i}", i, L3, lite=(i % 2 == 0)) for i in range(48)]
        ok(all(f["layout"] in SC.LIST_LAYOUTS and f["entrance"] in ("rise", "wipe", "pop") for f in fl2a)
           and {f["layout"] for f in fl2a} == set(SC.LIST_LAYOUTS) and {f["entrance"] for f in fl2a} == {"rise", "wipe", "pop"}
           and fl2a[0] == SC.form("s0", 0, L3, lite=True) and all(f["camera"] == "still" for f in fl2a[::2]),
           "   a list's form: one of its 3 layouts (beside the subject or across the middle), rise / wipe / pop, seeded; lite holds "
           "the camera")
        cf2a = [SC.check_form(x, L3) for x in (None, {"layout": "band", "entrance": "count"}, {"layout": "split", "entrance": "draw"},
                                               {"layout": "right_third", "entrance": "wipe", "backdrop": "map"})]
        ok([(c["layout"], c["entrance"], c["backdrop"]) for c in cf2a] == [("centre", "rise", "footage")] * 3 + [("right_third", "wipe",
                                                                                                                  "footage")],
           f"   check_form holds a list to its own layouts and entrances - a hand-written band / split / count / draw / map: its "
           f"default ({[(c['layout'], c['entrance']) for c in cf2a]})")
        sh2a = SC.shape(L3, fl2a[1])
        ok(sh2a == f"list|row+row+row|{fl2a[1]['layout']}|{fl2a[1]['entrance']}|{fl2a[1]['camera']}|{fl2a[1]['backdrop']}"
           and SC._shape_ok(sh2a) and "RADIO" not in sh2a and not SC._shape_ok("list|row|centre|rise|still|map"),
           f"   the ledger's shape knows the list beat and its row - enums only, never a word ({sh2a})")
        # drawn: ONE column - each row on its word, inside the camera's box, under the title, never over another row
        rx2a = re.compile(r'<div class="rdz-disp" style="position:absolute;left:(-?\d+)px;top:(-?\d+)px;width:(\d+)px;font-size:(\d+)px;'
                          r'[^"]*">(.*?)</div>')
        L6 = dict(SC.QA_LIST["list6"])
        L1 = dict(SC.QA_LIST["list1"])
        geo2a, err2a, n2a_ = [], [], 0
        for sc_ in (L1, L3, L6):
            n_ = len(sc_["items"])
            for lay in SC.LIST_LAYOUTS:
                for ent in ("rise", "wipe", "pop"):
                    for prof, cam in (("lite", "still"), ("full", "push"), ("full", "pan"), ("full", "tilt")):
                        fm_ = {"layout": lay, "entrance": ent, "camera": cam, "backdrop": "footage", "dim": 0.4, "profile": prof}
                        tm_ = [round(1.3 + 0.55 * j, 2) for j in range(n_)]
                        try:
                            c_, _ = page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form=fm_, times=tm_, **sc_))
                        except SC.SceneError as e:
                            err2a.append(f"{n_}/{lay}/{ent}/{cam}: {e.plain}")
                            continue
                        n2a_ += 1
                        h_, j_ = "".join(c_.els), "".join(c_.js)
                        rw = [(int(a), int(b), int(w), int(f), t.count("<br>") + 1) for a, b, w, f, t in rx2a.findall(h_)]
                        x0, y0, x1, y1 = DG.box(cam)
                        lk_ = DG.ctx_look(c_)
                        tw_ = DG.text_px(lk_, sc_.get("title") or "", 66, lk_["display"], 900, 0.02, True)
                        tl_ = 0 if not sc_.get("title") else 1 if tw_ <= 0.94 * (DG.W - 96) else 2
                        top_ = max(y0, 66 + tl_ * 66 * 1.05 + 22 + 20) if tl_ else y0
                        bad_ = (len(rw) != n_ or h_.count("rdz-row") != n_ or (c_._times_used or {}).get("of") != n_
                                or j_.count("tl.fromTo(") > SC.MAX_TWEENS or len({f for _, _, _, f, _ in rw}) != 1
                                or any(l_ - 34 < x0 - 1 or l_ + w_ > x1 + 1 or t_ < top_ - 1 or t_ + nl * f_ * 1.12 > y1 + 1
                                       for l_, t_, w_, f_, nl in rw)
                                or any(rw[q][1] + rw[q][4] * rw[q][3] * 1.12 + 13 > rw[q + 1][1] for q in range(len(rw) - 1))
                                or any(nl > 2 for *_, nl in rw)
                                or not all(DG.esc(it["text"]).split()[0] in h_ for it in sc_["items"]))
                        if bad_:
                            geo2a.append(f"{n_}/{lay}/{ent}/{cam}: {rw}")
        ok(not err2a and not geo2a and n2a_ == 3 * 3 * 3 * 4,
           f"   drawn ({n2a_} lists: 1 / 3 / 6 rows x 3 layouts x 3 entrances x 4 cameras): ONE size for every row, 2 lines a row at "
           f"most, each row inside the camera's box and under the title, never over the next, every row drawn on its word, under "
           f"{SC.MAX_TWEENS} tweens ({err2a[:2]}, {geo2a[:2]})")
        tw2a = [float(a) for a in re.findall(r'\.rdz-e\d+",\{opacity:0,y:40\},\{[^}]*\},([0-9.]+)\)',
                                             "".join(page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form={"entrance": "rise"},
                                                                                    times=[1.3, 2.2, 3.1], **L3))[0].js))]
        tl2a = page(lambda c: SC.reaper_scene(c, 1.0, 3.0, form={"entrance": "wipe"}, times=[2.9, 2.95, 3.0], **L3))[0]
        ends2a = [float(a) + float(d) for d, a in re.findall(r'\.rdz-(?:e|rm)\d+",\{[^}]*\},\{[^}]*duration:([0-9.]+)[^}]*\},([0-9.]+)\)',
                                                            "".join(tl2a.js))]
        ok(tw2a == [1.3, 2.2, 3.1] and ends2a and max(ends2a) <= 1.0 + 3.0 - 0.4 + 1e-6,
           f"   each row comes in on its own word; its words late: every row's every tween done 0.4 s before the cut ({tw2a}, "
           f"last ends {max(ends2a) if ends2a else None})")
        a2a = page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form=dict(fl2a[3], layout="left_third"), **L6))[0]
        b2a = page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form=dict(fl2a[3], layout="left_third"), **L6))[0]
        lw2a = []
        for txt in ("W" * 28, "W" * 24 + " AB"):
            try:
                page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form={"layout": "left_third"}, **lst((txt, txt.split()[-1]))))
                lw2a.append("drawn")
            except SC.SceneError as e:
                lw2a.append(e.plain)
        ok("".join(a2a.els) == "".join(b2a.els) and "".join(a2a.js) == "".join(b2a.js) and "<br>" in "".join(a2a.els)
           and "white-space:nowrap" in "".join(a2a.els) and all("too long for its place" in x for x in lw2a),
           f"   the same plan = the same bytes; a row's lines are broken here, never by the browser; a row too wide for its place "
           f"even at 36 px is refused - the shot keeps its footage ({lw2a})")
        # (R2a-2) the title measured: a long one wraps to 2 lines in the browser - a tall column starts under its real height
        lt2 = dict(L6, title="WHY HER OWNERS WALKED AWAY FROM MILLIONS")
        tt2 = []
        for cam in ("still", "push", "tilt"):
            c_ = page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form={"layout": "left_third", "camera": cam, "profile": "full"}, **lt2))[0]
            tt2.append(min(int(b) for _, b, *_ in rx2a.findall("".join(c_.els))))
        lk2 = DG.ctx_look(M.Ctx(tempfile.mkdtemp(prefix="lk_", dir=TMP)))
        ok(DG.text_px(lk2, lt2["title"], 66, lk2["display"], 900, 0.02, True) > DG.W - 96
           and all(t >= 66 + 2 * 66 * 1.05 + 22 + 20 for t in tt2) and min(tt2) < 300,
           f"   (R2a-2) a long title wraps to 2 lines: a tall column starts under both of them, under every camera ({tt2})")
        # (R2a-2, the review's MUST) a word with a letter and a digit is said AS WRITTEN - never read as a number, nor a number with
        # free letters after it
        ws2 = lambda s, step=0.4: [{"w": w, "s": round(step * i, 2)} for i, w in enumerate(s.split())]   # noqa: E731
        mx2 = (sd2a(lst(("WIN1 GIFT2 NOW3", "now")), ws2("win one gift two now three"), 6.0),
               sd2a(lst(("3CLICKHERE NOW", "now")), ws2("three click here now"), 6.0),
               sd2a(lst(("THE N41 HULL", "hull")), ws2("Then the N41 hull cracked."), 6.0),
               sd2a(lst(("THE 3RD ENGINE", "engine")), ws2("And the third engine quit."), 6.0))
        ok("'win1'" in mx2[0] and "'3clickhere'" in mx2[1] and mx2[2] == "" and mx2[3] != "",
           f"   (R2a-2) a word with a letter and a digit is said as written (N41 as said) - 'WIN1', '3CLICKHERE', '3RD' for 'third' "
           f"drop the scene ({mx2})")
        # (R2a-2, the review's SHOULDs) a row's words AS SAID - in their order, near-verbatim, in its own shot; its at_word its own
        vb2 = (sd2a(lst(("ENGINE FAILED", "engine")), ws2("the engine did not fail, the radio failed"), 6.0),
               sd2a(lst(("RADIO SILENT", "radio")), ws2("then the radio went silent"), 6.0),
               sd2a(lst(("RADIO FAILED ENGINE", "radio")), ws2("the engine did not fail, the radio failed"), 6.0),
               sd2a(lst(("THE RADIO WENT DEAD", "radio")), ws2("then the radio went silent") + [{"w": "dead.", "s": 7.0}], 6.0),
               sd2a(lst(("CREW IN A GALE", "crew")), ws2("three crew in a forty knot gale"), 6.0),
               sd2a(lst(("3 CREW IN A 40 KNOT GALE", "crew")), ws2("three crew in a forty knot gale"), 6.0))
        ok("not said as written" in vb2[0] and vb2[1] == "" and "not said as written" in vb2[2] and "'dead'" in vb2[3]
           and "not said as written" in vb2[4] and vb2[5] == "",
           f"   (R2a-2) a row's words as said: in their order, a word left out at most - never 'ENGINE FAILED' for 'the engine did not "
           f"fail, the radio failed', never a word of the next shot; a number in it stands for its said words ({vb2})")
        aw2 = (SC.check(lst(("THE RADIO", "bilge"))), SC.check(lst(("THE RADIO", "rad"))), SC.check(lst(("THE RADIO", "ra"))),
               SC.check(lst(("40-KNOT GALE", "knot"))), SC.check(lst(("MONTRÉAL'S PILOT", "Montreal"))),
               SC.check(lst(("THE RADIO", "Radio,"))))
        ok([a["ok"] for a in aw2] == [False, True, False, True, True, True] and "no word of its own row" in aw2[0]["why"][0],
           f"   (R2a-2) a row's at_word is one of its OWN words (the start of one, 3 letters at least) - never another row's "
           f"({[a['why'][:1] for a in aw2]})")
        gl2 = []
        for txt in ("東京 HARBOUR", "ＨＡＲＢＯＵＲ", "THE PILOT"):
            try:
                page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form={"layout": "centre"}, **lst((txt, txt.split()[-1]))))
                gl2.append("drawn")
            except SC.SceneError as e:
                gl2.append(e.plain)
        cm2 = SC._face_cmap(lk2)
        ok(cm2 is not None and all("does not draw" in x for x in gl2[:2]) and gl2[2] == "drawn",
           f"   (R2a-2) a row with a letter its face does not draw (CJK, fullwidth) is refused - never the browser's wider fallback "
           f"face ({gl2})")
        # (R2a-3, the re-review's lists) never past a NOT or a clause's end; its numbers said where it shows them; its at_word said
        # WITH its own words; one reading of a word on both sides; a dotted number as written; letters with no fontTools; memoised
        ng3 = (sd2a(lst(("ENGINE DID FAIL", "engine")), ws2("the engine did not fail"), 6.0),
               sd2a(lst(("RADIO WORKED", "radio")), ws2("the radio never worked"), 6.0),
               sd2a(lst(("ENGINE FAIL", "engine")), ws2("the engine didn't fail"), 6.0),
               sd2a(lst(("RADIO WORKED", "radio")), ws2("no radio worked"), 6.0),
               sd2a(lst(("RADIO WORKED", "radio")), ws2("the radio worked"), 6.0))
        ok(all("not said as written" in x for x in ng3[:4]) and ng3[4] == "",
           f"   (R2a-3) never a NOT left out ('did not', 'never', \"didn't\") nor one just before it ('no radio worked') ({ng3})")
        nm3 = (sd2a(lst(("40 ENGINES", "engines")), ws2("three engines failed, then forty minutes later"), 6.0),
               sd2a(lst(("ENGINE 2 FAILED", "engine")), ws2("engine one failed, two pumps"), 6.0),
               sd2a(lst(("PUMP 5 FAILED", "pump")), ws2("then pump five failed"), 6.0),
               sd2a(lst(("BILGE PUMP 2", "bilge")), ws2("the bilge pump two failed"), 6.0),
               sd2a(lst(("BILGE PUMP 2", "bilge")), ws2("the bilge pump. Two failed"), 6.0))
        ok("not said as written" in nm3[0] and "not said as written" in nm3[1] and nm3[2] == "" and nm3[3] == ""
           and "not said as written" in nm3[4],
           f"   (R2a-3) a row's number said WHERE it shows it - before, between or after its words, in its clause; one said elsewhere "
           f"in the shot is not it ({nm3})")
        cl3 = (sd2a(lst(("BILGE PUMP RADIO", "bilge")), ws2("the bilge pump, the radio, the engine"), 6.0),
               sd2a(lst(("MONTREAL HARBOUR", "harbour")), ws2("in Montreal's harbour"), 6.0),
               sd2a(lst(("MONTRÉAL'S PILOT", "pilot")), ws2("the Montreal pilot"), 6.0),
               sd2a(lst(("LAUNCH 10.11.2025", "launch")), ws2("the launch ten eleven 2025"), 6.0))
        ok("not said as written" in cl3[0] and cl3[1] == "" and cl3[2] == "" and "10.11.2025" in cl3[3],
           f"   (R2a-3) never across a clause's end; 's and accents read alike on both sides; a dotted number is said as written "
           f"({cl3})")
        wt3 = [{"w": w, "s": round(0.4 * i, 2)} for i, w in enumerate("So the engine failed. Then the radio went silent.".split())]
        at3 = (SC.said(SC.check(lst(("THE ENGINE", "engine"), ("THE RADIO", "the")))["scene"], wt3, 0.0, 6.0),
               SC.said(SC.check(lst(("THE ENGINE", "engine"), ("THE RADIO", "radio")))["scene"], wt3, 0.0, 6.0))
        ok("not said with its own words" in at3[0] and at3[1] == "",
           f"   (R2a-3) a row's at_word is said WITH its own words - 'the' would bring THE RADIO in on 'Then' ({at3})")
        bl3 = (SC._bad_letter(["東京"], None), SC._bad_letter(["THE PILOT", "ΑΘΗΝΑ"], None),
               SC._bad_letter(["ＨＡＲＢＯＵＲ"], None), SC._bad_letter(["THE PILOT"], frozenset(range(32, 127))))
        ok(bl3[0] == "東" and bl3[1] is None and bl3[2] == "Ｈ" and bl3[3] is None,
           f"   (R2a-3) with no fontTools a wide letter or one of no Latin / Greek / Cyrillic script is refused all the same ({bl3})")
        import time as _t3
        t3 = _t3.perf_counter()
        mm3 = sd2a(lst((" ".join(["AA"] * 9), "aa")), [{"w": "aa", "s": round(0.02 * i, 3)} for i in range(280)], 6.0)
        ok(mm3 == "" and _t3.perf_counter() - t3 < 5.0,
           f"   (R2a-3) the order search is memoised: 9 repeated words against 280 said ones in {_t3.perf_counter() - t3:.2f} s ({mm3!r})")
        pl2a = page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form={"profile": "lite", "camera": "push"}, **L3))[0]
        lite2a = "".join(pl2a.els)
        ok("box-shadow:none!important" in lite2a and "[style*='box-shadow']" in lite2a and "scale:1.05" not in "".join(pl2a.js),
           "   lite: the row's mark loses its glow (the lite sheet), a held camera")
        fit2a = (SC._fits(dict(L3, form=fl2a[1]), 6.0), SC._fits(dict(lst(("W" * 28, "W" * 28)), form={"layout": "left_third"}), 6.0),
                 SC._fits(dict(L6, form=fl2a[1]), 1.0))
        ok(fit2a[0] == "" and "too long" in fit2a[1] and "too short" in fit2a[2],
           f"   the plan's own draw (_fits): a list that fits stays; one too wide or its shot too short drops at the plan ({fit2a})")
        # a hostile fuzz of list scenes: nothing but SceneError
        rnd2a, oth2a = random.Random(21), []
        P2a = [None, True, 1, -1, 1e308, float("nan"), "", "x", "<", "</script>", " ", "a" * 500, [], {}, [1, 2], {"a": 1}, "THE RADIO",
               "\u202e", "{", "`", "\\", 10 ** 400, "W" * 28, "שלום", "radio", "- -", "row"]
        for i in range(800):
            its_ = [{k: rnd2a.choice(P2a) for k in rnd2a.sample(["kind", "text", "at_word", "label", "evil", "x", "y", "lines", "fs"],
                                                                rnd2a.randint(0, 5))} for _ in range(rnd2a.randint(0, 8))]
            for it_ in its_:
                if rnd2a.random() < 0.8:
                    it_["kind"] = "row"
                if rnd2a.random() < 0.5:
                    it_.update(text=rnd2a.choice(["THE RADIO", "A CRACKED FUEL LINE AT DAWN", "3 CREW"]), at_word="radio")
            spec_ = {"v": 1, "beat": rnd2a.choice(["list", "list", "number", None]), "items": its_}
            if rnd2a.random() < 0.4:
                spec_["title"] = rnd2a.choice(P2a)
            try:
                page(lambda c: SC.reaper_scene(c, 0.0, rnd2a.choice([0.5, 3.0, 8.0, float("inf"), float("nan")]),
                                               form=rnd2a.choice([None, {}, {"layout": "band"}, {"layout": rnd2a.choice(P2a)},
                                                                  {"entrance": "count", "camera": "tilt", "profile": "full"}]),
                                               times=rnd2a.choice([None, [1.0, 2.0], [float("nan")] * 8, "x"]), **spec_))
            except SC.SceneError:
                pass
            except Exception as e:                       # noqa: BLE001
                oth2a.append(f"{type(e).__name__}: {e}"[:120])
        ok(not oth2a, f"   800 hostile list specs: nothing but SceneError ({len(oth2a)} others: {oth2a[:3]})")
        qc2a = SC.qa_list_cases()
        ok({(f, fm["layout"]) for f, fm in qc2a} == {(f, l) for f in SC.QA_LIST for l in SC.LIST_LAYOUTS}
           and {(f, fm["entrance"]) for f, fm in qc2a} == {(f, e) for f in SC.QA_LIST for e in ("rise", "wipe", "pop")}
           and {fm["camera"] for _, fm in qc2a} == set(SC.FORMS["camera"]) and {fm["backdrop"] for _, fm in qc2a} == set(SC.FORMS["backdrop"])
           and {fm["profile"] for _, fm in qc2a} == {"lite", "full"} and all(fm["camera"] == "still" for _, fm in qc2a if fm["profile"] == "lite"),
           f"   the seek QA's list cases: each fixture on each layout and with each entrance; every camera, backdrop and profile; lite "
           f"held ({len(qc2a)} cases)")
    finally:
        SC.LIST_ON = keep2a
    os.environ["YTA_REAPER_LIST"] = "1"
    try:
        env2a = (SC.list_on(), SC.check(L3)["ok"])
    finally:
        os.environ.pop("YTA_REAPER_LIST", None)
    again2a = (SC.list_on(), SC.spec_text() == off_text, snap2a() == off2a)
    if env2a_keep is not None:                           # (R2a-2: a tester's own switch back as it was)
        os.environ["YTA_REAPER_LIST"] = env2a_keep
    if env2a_place is not None:
        os.environ["YTA_REAPER_PLACE"] = env2a_place
    if env2a_tl is not None:
        os.environ["YTA_REAPER_TIMELINE"] = env2a_tl
    if env2a_vs is not None:
        os.environ["YTA_REAPER_VERSUS"] = env2a_vs
    if env2a_ex is not None:
        os.environ["YTA_REAPER_EXPLAIN"] = env2a_ex
    ok(env2a == (True, True) and again2a == (False, True, True),
       "   the tester's switch (YTA_REAPER_LIST=1) turns it on; off again: everything as before")
    # (RI3 R2b) the timeline beat - off: as before (main's bytes); on (TIMELINE_ON): events, each on its own word, its date measured
    # TEXT (never a count-up), along one axis drawn event by event
    tlx = lambda *evs, **kw: dict(type="reaper_scene", v=1, beat="timeline",   # noqa: E731
                                  items=[dict({"kind": "event", "date": d_, "at_word": a_}, **({"text": t_} if t_ else {}))
                                         for d_, t_, a_ in evs], **kw)
    T3 = tlx(("1984", "BUILT IN TAIWAN", "1984"), ("1999", "SOLD TO A FAMILY", "1999"), ("2008", "LOST OFF FLORIDA", "2008"),
             title="HER LIFE AT SEA")
    env2b_keep = os.environ.pop("YTA_REAPER_TIMELINE", None)   # (a tester's switch is never inherited here - restored after)
    off2b = snap2a()
    ck2b = SC.check(T3)
    ok(SC.TIMELINE_ON is False and off2b == off2a and not ck2b["ok"] and ck2b["why"][0].startswith("beat 'timeline'")
       and "kind 'event'" in ck2b["why"][1] and SC.tags("She was built in 1984.") == "",
       f"(RI3 R2b) off (TIMELINE_ON False): a timeline scene is refused - its beat, its kind -; the planner's text, the tags and the "
       f"other beats as main's ({ck2b['why'][:2]})")
    keep2b = SC.TIMELINE_ON
    SC.TIMELINE_ON = True
    try:
        on2b = snap2a()
        ok(on2b[0].startswith(off_text) and on2b[0][len(off_text):].startswith("TIMELINES:") and '"beat": "timeline"' in on2b[0]
           and '"kind": "event"' in on2b[0] and SC.tags("She was built in 1984.") == "[timeline] " and on2b[1:] == off2a[1:],
           "   on: the planner's text gains the timeline part after the rest (its example checked), [timeline] on a line with a date; "
           "every other beat's tags, forms, QA cases and checks as off")
        r2b = SC.check(T3)
        ex2b = SC.check(json.loads(json.dumps(SC.TIMELINE_EXAMPLE[0])))
        ok(r2b["ok"] and ex2b["ok"] and SC.check(r2b["scene"]) == dict(r2b, dropped=[]),
           f"   on: a timeline scene passes, the same checked twice; its example passes ({r2b['why']}, {ex2b['why']})")
        bad2b = (SC.check(tlx(("SPRING", "THE LAUNCH", "launch"))), SC.check(tlx(("1984" * 4, None, "1984"))),
                 SC.check(tlx(("1984", "   ", "1984"))), SC.check(tlx(("1984", "שלום", "1984"))),
                 SC.check(tlx(("1984", "BUILT IN TAIWAN", "1999"))), SC.check(tlx(*[("1984", None, "1984")] * 7)),
                 SC.check(dict(tlx(), items=[{"kind": "row", "text": "THE RADIO", "at_word": "radio"}])),
                 SC.check(tlx(("1984", "THE <LAUNCH>", "1984"))), SC.check(dict(tlx(), items=[{"kind": "event", "text": "X", "at_word": "x"}])),
                 SC.check(dict(tlx(), items=[{"kind": "event", "date": 1984, "at_word": "1984"}])))
        w2b = [b["why"][0] if b["why"] else "" for b in bad2b]
        ok([b["ok"] for b in bad2b] == [False] * 10 and "no digit" in w2b[0] and "over 14" in w2b[1] and "no word" in w2b[2]
           and "right-to-left" in w2b[3] and "no word of its own event" in w2b[4] and "items: 7" in w2b[5] and "kind 'row'" in w2b[6]
           and "holds '<'" in w2b[7] and "no date" in w2b[8] and "date is no text" in w2b[9],
           f"   refused: a date with no digit, one over 14 characters, a blank caption, a right-to-left one, an at_word of another event, "
           f"7 events, a row in a timeline, a bad character, no date, a date that is no text ({w2b})")
        wt2b = [{"w": w, "s": round(0.35 * i, 2)} for i, w in enumerate(
            "She was built in Taiwan in 1984, sold to a family in 1999 and lost off Florida in 2008.".split())]
        sd2b = lambda sc_, ws_=wt2b, t1=7.0: SC.said(SC.check(sc_)["scene"], ws_, 0.0, t1)   # noqa: E731
        wo2b = [{"w": w, "s": s} for w, s in (("Then", 0.0), ("in", 0.5), ("1984", 1.0), ("and", 1.1), ("1999", 1.2), ("it", 1.6),
                                              ("sank.", 2.0))]
        m2b = (sd2b(T3), sd2b(tlx(("MAY 1984", "BUILT IN TAIWAN", "1984"))), sd2b(tlx(("1984", "BUILT IN JAPAN", "1984"))),
               sd2b(tlx(("1999", None, "1999"), ("1984", None, "1984")), wo2b, 4.0),
               sd2b(tlx(("1984", None, "1984"), ("1999", None, "1999")), wo2b, 4.0),
               sd2b(tlx(("1984", "FAMILY BUILT", "1984"))))
        ok(m2b[0] == "" and "not said in its shot" in m2b[1] and "date" in m2b[1] and "'japan'" in m2b[2] and "caption" in m2b[2]
           and "events come in the order they are said" in m2b[3] and m2b[4] == "" and "not said as written" in m2b[5],
           f"   said: its dates and captions as said (a month's word too), the events in the order they are said - never sorted "
           f"({m2b})")
        # (R2b-2, the review's MUST) an event's date and caption are ONE claim - said together, in one clause; a date that opens its
        # sentence counts with the clause after its comma; never a date said with another event's words
        ev2 = (sd2b(tlx(("1999", "BUILT IN TAIWAN", "1999"))), sd2b(tlx(("1984", "SOLD TO A FAMILY", "1984"))),
               sd2b(tlx(("1984", "BUILT IN TAIWAN", "1984"))), sd2b(tlx(("2008", "LOST OFF FLORIDA", "2008"))),
               sd2b(tlx(("1984", "BUILT IN TAIWAN", "1984")), ws2("In 1984, she was built in Taiwan."), 6.0),
               sd2b(tlx(("1984", "BUILT IN TAIWAN", "1984")), ws2("In 1984 the yard closed. She was built in Taiwan."), 6.0),
               sd2b(tlx(("1984", "BUILT IN TAIWAN", "1984")), ws2("She was built in Taiwan, not in 1984."), 6.0))
        ok(all("not said with its caption" in x for x in ev2[:2]) and ev2[2] == "" and ev2[3] == "" and ev2[4] == ""
           and "not said with its caption" in ev2[5] and ("not said with its caption" in ev2[6] or "with a NOT" in ev2[6]),
           f"   (R2b-2) an event's date and caption are one claim: said together in one clause (a date opening its sentence: with "
           f"the clause after its comma) - never 1999 over 'built in Taiwan' said with 1984, never a date of another sentence or "
           f"after a NOT ({ev2})")
        ng2 = (sd2b(tlx(("1999", None, "1999"), ("2001", None, "2001")), ws2("It was not in 1999 but in 2001."), 6.0),
               sd2b(tlx(("1999", None, "1999"), ("2001", None, "2001")), ws2("It was in 1999 and in 2001."), 6.0))
        ok("only with a NOT" in ng2[0] and ng2[1] == "",
           f"   (R2b-2) a date alone is never said only right after a NOT ('not in 1999') ({ng2})")
        dc2 = [SC.check(tlx((d_, None, a_))) for d_, a_ in (("$100", "100"), ("99%", "99"), ("2000+", "2000"), ("~1984", "1984"),
                                                            ("-5", "5"), ("1984.", "1984"), ("MARCH 5, 1984", "1984"),
                                                            ("THE 2000S", "2000s"), ("19/84", "19"), ("1984-85", "1984"))]
        ok([d["ok"] for d in dc2] == [False] * 6 + [True] * 2 + [False] * 2 and all("sign or a symbol" in d["why"][0] for d in dc2[:6])
           and all("side by side" in d["why"][0] for d in dc2[8:]),
           f"   (R2b-2) a date is letters and digits with a space, a comma or . / ' - between them - never '$100', '99%', '2000+', "
           f"'~1984', '-5', '1984.' ({[d['why'][:1] for d in dc2]})")
        # (R2b-3, the re-review's lists) the event model: a date run and a caption run pair only in four ways - honest narrations pass,
        # a date said with another claim, after a qualifier or as a range never does
        sx = lambda d_, c_, a_, s_: sd2b(tlx((d_, c_, a_)), ws2(s_), 9.0)   # noqa: E731
        bad3 = (sx("1984", "SOLD TO A FAMILY", "1984", "Built in 1984, she was sold to a family in 1999."),
                sx("1984", "SOLD", "1984", "She was built in Taiwan in 1984 and sold in 1999."),
                sx("1999", "BUILT IN TAIWAN", "1999", "She was built in Taiwan and by 1999 she was in Florida."),
                sx("1999", "BUILT IN TAIWAN", "1999", "She was built in Taiwan and in 1999 she was sold."),
                sx("1999", "A CHARTER BOAT", "1999", "Before 1999, she was a charter boat."),
                sx("1999", "SOLD", "1999", "She was sold after 1999."),
                sx("1999", "SOLD", "1999", "She was sold no later than 1999."))
        ok(all(x != "" for x in bad3) and all("not said with its caption" in x or "changes it" in x for x in bad3),
           f"   (R2b-3) never a date said with another claim ('Built in 1984, she was sold', 'in 1984 and sold'), joined by 'and by' / "
           f"'and in', or after a qualifier (before, after, no later than) ({bad3})")
        good3 = (sx("1999", "SOLD TO A FAMILY", "1999", "Built in 1984, she was sold to a family in 1999."),
                 sx("1999", "SOLD", "1999", "She was built in Taiwan in 1984 and sold in 1999."),
                 sx("1984", "BUILT IN TAIWAN", "1984", "She was built in Taiwan in 1984 and sold in 1999."),
                 sx("MARCH 1984", "LAUNCHED", "1984", "In March 1984, she was launched."),
                 sx("MARCH 5, 1984", "LAUNCHED", "launched", "She was launched on March 5, 1984."),
                 sx("2008", "LOST OFF FLORIDA", "2008", "Then, in 2008, she was lost off Florida."),
                 sx("1999", "SOLD", "1999", "She was sold in 1999 to a family in Florida."),
                 sx("1984", "BUILT IN TAIWAN", "1984", "1984: built in Taiwan."),
                 sx("1984", "BUILT IN TAIWAN", "1984", "In 1984 she was built in Taiwan."))
        ok(good3 == ("",) * len(good3),
           f"   (R2b-3) honest narrations pass: the caption then its date, the date opening its clause or its sentence ('In 1984,', "
           f"'Then, in 2008,', '1984:'), 'March 5, 1984', the date inside the caption's words ({good3})")
        sp3 = sx("1984", "BUILT IN TAIWAN", "built", "In nineteen eighty-four she was built in Taiwan.")
        ck3 = (SC.check(tlx(("1984-2024", "BUILT IN TAIWAN", "1984"))), SC.check(tlx(("1984 2024", None, "1984"))),
               SC.check(tlx(("2015", "$250,000", "2015"))), SC.check(tlx(("JAN. 5", "LAUNCHED", "launched"))))
        ok(sp3 == "" and [c["ok"] for c in ck3] == [False, False, False, True] and "side by side" in ck3[0]["why"][0]
           and "side by side" in ck3[1]["why"][0] and "no word" in ck3[2]["why"][0],
           f"   (R2b-3) a year said in words is read as said ('nineteen eighty-four' - plan_gemini's own spelled reading); never a "
           f"range or a bundle of years; never a caption of "
           f"digits only; 'JAN. 5' is a date ({sp3!r}, {[c['why'][:1] for c in ck3]})")
        # (R2b-4, the re-review's lists) every pairing tightened: no relative clause, no quantity, no approximation, no "or" - and the
        # honest shapes the correctness lens walked
        bad4 = (sx("2008", "SOLD TO A FAMILY", "2008", "The couple sold their 2008 trawler to a family."),
                sx("1984", "BUILT HER", "built", "In 1984 the yard that built her went bankrupt."),
                sx("1984", "SOLD", "1984", "Later she sold 1984 units."),
                sx("1999", "SOLD", "1999", "She was sold around 1999."),
                sx("1984", "SOLD", "1984", "She was sold in 1984 or 1999."),
                sx("1999", "SOLD", "1999", "She was sold in 1984 or 1999."),
                sx("1999", "SOLD", "1999", "She was sold pre-1999."),
                sx("1999", "SOLD", "1999", "She was sold in the years after 1999."),
                sx("1999", "SOLD", "1999", "She was sold from 1999 to 2001."))
        ok(all(x != "" for x in bad4),
           f"   (R2b-4) never 2008 over 'sold their 2008 trawler to a family', 1984 over 'the yard that built her', a quantity ('sold "
           f"1984 units'), an approximate or alternative date ('around', 'pre-', 'after', '1984 or 1999', 'from 1999 to 2001') "
           f"({bad4})")
        good4 = (sx("2008", "HULL WAS REBUILT", "2008", "In 2008 the hull was rebuilt and in 2015 she was sold."),
                 sx("2015", "SOLD", "2015", "In 2008 the hull was rebuilt and in 2015 she was sold."),
                 sx("2001", "SANK", "2001", "Two years later, in 2001, she sank."),
                 sx("1990S", "SOLD", "1990s", "In the 1990s she was sold."),
                 sx("1990S", "SOLD", "sold", "She was sold in the 1990s."),
                 sx("1999", "TOOK OVER", "1999", "Smith took over in 1999."),
                 sx("1999", "SOLD", "1999", "In the spring of 1999 she was sold."),
                 sx("1984", "BUILT IN TAIWAN", "1984", "In 1984, the boat was built in Taiwan."))
        ok(good4 == ("",) * len(good4),
           f"   (R2b-4) honest: 'and in 2015 she was sold', 'Two years later, in 2001,', 'In the 1990s', 'sold in the 1990s', 'took "
           f"over in 1999', 'In the spring of 1999', 'In 1984, the boat was built' ({good4})")
        q4 = SC.check(tlx(("12", "SOLD", "sold")))
        ok(not q4["ok"] and "no year and no month" in q4["why"][0] and SC.check(tlx(("MAY 5", None, "may")))["ok"],
           f"   (R2b-4) a date is a year, a decade, or a month and its day - never a bare 12 (a quantity) ({q4['why'][:1]})")
        # (R2b-5, the re-review's lists) a pair only in a clause that states a FACT; a date run only where it is a date; three pairings
        bad5 = (sx("1984", "SOLD UNITS", "1984", "Later she sold 1984 units."),
                sx("1999", "SANK", "1999", "She almost sank in 1999."),
                sx("1999", "SOLD", "1999", "No boat was sold in 1999."),
                sx("1999", "SOLD", "1999", "In 1999 she sold nothing."),
                sx("1999", "SELL", "1999", "She failed to sell in 1999."),
                sx("1999", "SOLD IT", "1999", "In 1999 she could have sold it, but the buyer pulled out."),
                sx("1999", "SOLD", "1999", "She was sold in 1999-2001."),
                sx("2008", "WORTH 11.2 MILLION", "2008", "She was worth 11.2 million in 2008 dollars."),
                sx("1984", "LAUNCHED", "1984", "She was launched in 1984, or maybe 1985."),
                sx("1999", None, "1999", "By the spring of 1999 she was gone."),
                sx("1999", "SOLD", "1999", "Was she sold in 1999?"),
                sx("1999", "A REPORT", "1999", "It was a report on 1999."),
                sx("2008", "SOLD TRAWLERS TO A FAMILY", "2008", "She sold 2008 trawlers to a family."),
                sx("1999", "SOLD", "1999", "If she was sold in 1999, nobody knew."),
                sx("1984", None, "1984", "By March 5th, 1984, she was gone."))
        ok(all(x != "" for x in bad5),
           f"   (R2b-5) never a quantity ('1984 units'), a hedge ('almost'), a NOT anywhere in the clause ('No boat was sold', 'sold "
           f"nothing'), a failure ('failed to sell'), a modal ('could have sold'), a range ('1999-2001'), a unit ('2008 dollars'), one "
           f"of two ('1984, or maybe 1985'), a bound ('By the spring of 1999', 'By March 5th, 1984'), a question, 'on' + a bare year, "
           f"a condition ({bad5})")
        good5 = (sx("1990S", "SOLD", "sold", "She was sold in the early 1990s."),
                 sx("2008", "SANK", "2008", "She sank in late 2008."),
                 sx("2001", "SANK", "2001", "A year later, in 2001, she sank."),
                 sx("1999", "SOLD", "1999", "She was sold in 1999 to two brothers."),
                 sx("1984", "LAUNCHED", "1984", "On March 5th, 1984, she was launched."),
                 sx("MARCH 5, 1984", "LAUNCHED", "launched", "She was launched on March 5th, 1984."),
                 sx("1984", "BUILT", "1984", "In March of 1984 she was built."),
                 sx("1999", "TOOK OVER", "1999", "Smith took over in 1999."),
                 sx("1984", "LAUNCHED", "1984", "On March 5, 1984, she was launched."))
        ok(good5 == ("",) * len(good5),
           f"   (R2b-5) honest: 'in the early 1990s', 'in late 2008', 'A year later, in 2001,', 'sold in 1999 to two brothers', "
           f"'March 5th, 1984', 'In March of 1984', 'took over in 1999', 'On March 5, 1984,' - its own day is no other number ({good5})")
        # (R2b-5, my own probe) a plan / a failure is no fact; a doubt, a condition or a question anywhere in its SENTENCE; a date in
        # a list of dates is no date of one event; the caption's own words never count against it (the card shows them)
        bad5b = (sx("1999", "SOLD", "1999", "She was to be sold in 1999."),
                 sx("1999", "SAIL", "1999", "She was set to sail in 1999."),
                 sx("1999", "SALE", "1999", "In 1999 her sale was cancelled."),
                 sx("1999", "SOLD", "1999", "She escaped being sold in 1999."),
                 sx("1999", "SOLD", "1999", "Reportedly, she was sold in 1999."),
                 sx("1999", "SOLD", "1999", "She was sold in 1999, allegedly."),
                 sx("1999", "SOLD", "1999", "If true, she was sold in 1999."),
                 sx("1999", "SOLD", "1999", "Some say she was sold in 1999."),
                 sx("1999", "SOLD", "1999", "It is false that she was sold in 1999."),
                 sx("1999", "SOLD", "1999", "Was she sold in 1999, the year of the storm?"),
                 sx("1984", "SOLD", "1984", "She was built and sold in 1984 and 1999."),
                 sx("1999", "SUNK", "1999", "She was built, sold and sunk in 1999, 2001 and 2008."),
                 sx("1999", "SOLD", "1999", "Between 1984 and 1999 she was sold."),
                 sx("1999", "SOLD", "1999", "She was sold in 1999 at the latest."),
                 sx("1999", None, "1999", "Reportedly, in 1999, she changed hands."))
        ok(all(x != "" for x in bad5b),
           f"   (R2b-5) never a plan ('was to be sold', 'set to sail'), a failure ('sale was cancelled', 'escaped being sold'), a doubt "
           f"or a condition anywhere in its sentence ('Reportedly,', ', allegedly', 'If true,', 'Some say', 'It is false that'), a "
           f"question ('Was she sold in 1999, the year of the storm?'), one date of a list ('built and sold in 1984 and 1999', "
           f"'1999, 2001 and 2008', 'Between 1984 and 1999'), a bound after it ('at the latest') ({bad5b})")
        good5b = (sx("1999", "SALE CANCELLED", "1999", "In 1999 her sale was cancelled."),
                  sx("2010", "SALE FAILED", "2010", "In 2010 the sale failed."),
                  sx("1984", "BUILT", "1984", "She was built in 1984. Some say she was the best."),
                  sx("2001", "SOLD", "2001", "She was sold in 2001, not 1999."),
                  sx("1984", "LAUNCHED", "1984", "On the 5th of March, 1984, she was launched."),
                  sx("1999", "SOLD", "1999", "In that year, 1999, she was sold."))
        ok(good5b == ("",) * len(good5b),
           f"   (R2b-5) honest: the caption's own words ('SALE CANCELLED', 'SALE FAILED'), a doubt in ANOTHER sentence, a NOT in "
           f"another clause ('sold in 2001, not 1999'), 'the 5th of March, 1984', 'In that year, 1999,' ({good5b})")
        # (R2b-6, R2b-5's re-review: both lenses FIX FIRST) the fact is read in ALL the words said and across an "and"; contracted
        # modals, "instead / except", an inverted condition, a next sentence that takes it back; a date alone said as a time - each
        # bad case drops for ITS reason
        wsh6 = ws2("Reportedly, after years of long litigation, she was sold in 1999 to a Dutch buyer.")
        wsq6 = ws2("Was she sold in 1999 to a Dutch buyer who paid in cash?")
        bad6 = ((sx("2001", "SOLD", "2001", "She was expected to be repaired and sold in 2001."), "as a fact"),
                (sx("1999", "SOLD", "1999", "No new hull was laid down and sold in 1999."), "as a fact"),
                (sx("1999", "SOLD", "1999", "Instead of being sold in 1999, she was scrapped."), "as a fact"),
                (sx("1999", "SOLD", "1999", "Every yacht except her was sold in 1999."), "as a fact"),
                (sx("1999", "SOLD", "1999", "She could've been sold in 1999."), "as a fact"),
                (sx("1999", "SOLD", "1999", "They agreed she'd be sold in 1999."), "as a fact"),
                (sx("1999", "SOLD", "1999", "She was gonna be sold in 1999."), "as a fact"),
                (sx("1999", "SOLD", "1999", "Had she been sold in 1999, she would have avoided the fire."), "as a fact"),
                (sx("1999", "SOLD", "1999", "She was sold in 1999 to a family. Or so the papers say."), "as a fact"),
                (sx("1999", "SOLD", "1999", "She was sold in 1999, but that is not true."), "as a fact"),
                (sx("1999", "SOLD", "1999", "She was sold in 1999. That never happened."), "as a fact"),
                (sx("1999", "SOLD", "1999", "On paper, she was sold in 1999."), "as a fact"),
                (SC.said(SC.check(tlx(("1999", "SOLD", "1999")))["scene"], wsh6, 3.0, 6.0), "as a fact"),
                (SC.said(SC.check(tlx(("1999", "SOLD", "1999")))["scene"], wsq6, 0.0, 3.0), "as a fact"),
                (sx("1999", "SOLD", "1999", "She was sold in about 1999."), "only with a NOT"),
                (sx("1984", None, "1984", "Hull 1984 was launched in Taiwan."), "not as a time"))
        ok(all(r_ and why_ in r_ for r_, why_ in bad6),
           f"   (R2b-6) never a plan, a modal or a NOT before an 'and' ('expected to be repaired and sold'), 'instead of' / 'except', "
           f"a contracted modal ('could've', 'she'd', 'gonna'), an inverted condition ('Had she been sold ...'), a next sentence that "
           f"takes it back ('Or so the papers say.'), a doubt or a '?' said outside the shot's own words, a guess ('in about 1999'), "
           f"a date alone that is no time ('Hull 1984') - each for its reason ({[r_ for r_, _ in bad6]})")
        good6 = (sx("1999", "SANK", "1999", "In 1999 she sank due to the fire."),
                 sx("1984", "LAUNCHED", "1984", "She was launched in 1984 and sailed around the world."),
                 sx("1984", "LAUNCHED", "1984", "She was launched in 1984 and would go on to cross the Atlantic twice."),
                 sx("1984", "LAUNCHED", "1984", "In May 1984 she was launched."),
                 sx("1999", "SOLD", "1999", "She was sold in 1999 through a broker."),
                 sx("1999", None, "1999", "In 1999 Smith bought her."),
                 sx("1999", "SOLD", "1999", "She was not repaired but sold in 1999."))
        ok(good6 == ("",) * len(good6),
           f"   (R2b-6) honest: 'due to the fire' (a cause), 'around the world' (no guess at its date), a later 'and would ...', May "
           f"the month, 'through a broker', a name after its date, a NOT before a 'but' ({good6})")
        # (R2b-7, R2b-6's re-review: adversarial FIX FIRST, correctness SHIP WITH SMALL FIXES) a reason names the rule a fact
        # broke; each bad case drops for ITS rule, each honest one holds - a rule that grows too wide fails a test
        bad7 = ((sx("1999", "CROSSED THE ATLANTIC", "1999", "The couple crossed the Atlantic in a 1999 Nordhavn."), "only with a NOT"),
                (sx("1999", "SANK", "1999", "This may have been the year she sank in 1999."), "a modal"),
                (sx("1999", "SINK", "1999", "She was about to sink in 1999."), "a plan"),
                (sx("1999", "SOLD", "1999", "She came close to being sold in 1999."), "a plan"),
                (sx("2001", "SOLD", "2001", "She was expected to be repaired and sold in 2001."), "a plan"),
                (sx("1999", "SOLD", "1999", "No new hull was laid down and sold in 1999."), "a NOT"),
                (sx("1999", "SOLD", "1999", "Reports suggest she was sold in 1999."), "a doubt"),
                (sx("1999", "SOLD", "1999", "Instead of being sold in 1999, she was scrapped."), "a doubt"),
                (sx("1999", "SOLD", "1999", "She could've been sold in 1999."), "a modal"),
                (sx("1999", "SOLD", "1999", "Had she been sold in 1999, the yard was rich."), "a condition"),
                (sx("1999", "SOLD", "1999", "She was sold in 1999 to a family. That's a myth."), "taken back"),
                (sx("1999", "SOLD", "1999", "She was sold in 1999, but the sale never went through."), "taken back"),
                (sx("1999", "SOLD", "1999", "She was sold in 1999 to a family. In fact, she was scrapped."), "taken back"),
                (sx("1999", "BOUGHT HER", "1999", "Reportedly, Mr. Smith bought her in 1999."), "a doubt"),
                (SC.said(SC.check(tlx(("1999", "SOLD", "1999")))["scene"], wsq6, 0.0, 3.0), "a question"))
        ok(all(r_ and why_ in r_ for r_, why_ in bad7),
           f"   (R2b-7) each for ITS rule: a boat's year ('in a 1999 Nordhavn'), 'this may have' (a modal - May the month only before "
           f"its year or after in / of ...), 'about to' / 'came close to' (a plan), 'Reports suggest' (a doubt), an inverted condition "
           f"with nothing else, a next sentence ('That's a myth.', 'In fact, ...') or a 'but' that takes it back, 'Mr.' ends no "
           f"sentence, a '?' after the shot ({[r_ for r_, _ in bad7]})")
        good7 = (sx("1999", "SOLD", "1999", "The owner had no money, so she was sold in 1999."),
                 sx("1999", "SANK", "1999", "She sank in 1999. No survivors."),
                 sx("1984", "BUILT", "1984", "She was an ocean-going trawler built in 1984."),
                 sx("1984", "LAUNCHED", "1984", "She was launched in 1984. Nearly 400 were built."),
                 sx("1999", "SANK", "1999", "She sank in 1999 about a mile off Florida."),
                 sx("1999", "SANK", "1999", "In 1999 she sank due to flooding."),
                 sx("1999", "SOLD", "1999", "She was sold in 1999. That's when the trouble began."))
        ok(good7 == ("",) * len(good7),
           f"   (R2b-7) honest: a causal 'so' after a NOT, 'No survivors.', 'ocean-going', 'Nearly 400 were built.' after it, 'about "
           f"a mile off', 'due to flooding', 'That's when the trouble began.' ({good7})")
        # (R2b-8, R2b-7's re-review: adversarial FIX FIRST, correctness SHIP WITH SMALL FIXES) a date run's reason names its rule
        # too; each bad case drops for ITS rule, each honest one holds
        bad8 = ((sx("1999", "CROSSED THE ATLANTIC", "1999", "The couple crossed the Atlantic in that 1999 Nordhavn."), "a boat's year"),
                (sx("1999", "CROSSED THE ATLANTIC", "1999", "They crossed the Atlantic in the same 1999 Nordhavn."), "a boat's year"),
                (sx("2027", "SELL HER", "2027", "Scott hopes to sell her in 2027."), "a plan"),
                (sx("2027", "SOLD", "2027", "She's going to be sold in 2027."), "a plan"),
                (sx("1999", "LEAVE THE DOCK", "1999", "She had yet to leave the dock in 1999."), "a plan"),
                (sx("1999", "RACE", "1999", "She was due to race in 1999."), "a plan"),
                (sx("1999", None, "1999", "She was not, in 1999, sold to anyone."), "a NOT"),
                (sx("1999", "SOLD", "1999", "She was sold in 1999 to a family. The sale never went through."), "taken back"),
                (sx("1999", "SOLD", "1999", "She was sold in 1999 to a family. The deal fell through two weeks later."), "taken back"),
                (sx("1999", "SOLD", "1999", "She was sold in 1999, but the deal never closed."), "taken back"),
                (sx("1999", "SOLD", "1999", "She was sold in 1999 to a family. The story is a myth."), "taken back"),
                (sx("1999", "SOLD", "1999", "She was sold in 1999 to a family, in fact, she was leased."), "taken back"),
                (sx("1999", "SOLD", "1999", "She was sold in about 1999."), "a guess"),
                (sx("1999", "SOLD", "1999", "She was sold in 1999-2001."), "next to another number"),
                (sx("1984", None, "1984", "She was sold in 1984, 1985 or 1986."), "one of two or of a list"))
        ok(all(r_ and why_ in r_ for r_, why_ in bad8),
           f"   (R2b-8) each for ITS rule: a boat's year after 'that' / 'the same', 'hopes to' / 'is going to' / 'had yet to' / 'due to "
           f"race' (a plan), a NOT around a date set off in commas, a next sentence or a 'but' that undoes it, a correction after it, "
           f"a guess, a range, one of a list said with 'or' ({[r_ for r_, _ in bad8]})")
        good8 = (sx("1999", "SOLD", "1999", "Back in 1999, she was sold to a family."),
                 sx("2001", "SANK", "2001", "Two years ago, in 2001, she sank."),
                 sx("1999", None, "1999", "In 1999, about 400 boats were built."),
                 sx("1984", "BUILT", "1984", "She was the first Nordhavn 46 to be built in 1984."),
                 sx("1984", "BUILT", "1984", "She was, in fact, built in 1984."),
                 sx("1999", "SANK", "1999", "She sank in 1999. Not one survived."),
                 sx("1999", "SOLD", "1999", "She was sold in 1999. Nothing happened for years."),
                 sx("1999", "SANK", "1999", "In 1999 she sank due to the storm."),
                 sx("1984", "BUILT", "1984", "In 1984 she was built, but she never left Taiwan."))
        ok(good8 == ("",) * len(good8),
           f"   (R2b-8) honest: 'Back in 1999,', 'Two years ago, in 2001,', 'In 1999, about 400 boats', 'the first ... to be built', "
           f"'She was, in fact, built', 'Not one survived.', 'Nothing happened for years.', 'due to the storm', a new claim after a "
           f"'but' ({good8})")
        # (R2b-9, R2b-8's re-review: adversarial FIX FIRST, correctness SHIP WITH SMALL FIXES) each bad case drops for ITS rule - the
        # rule named after the reason's " - " (never a word of the reason's fixed text), each honest one holds
        lab9 = lambda r_: r_.rsplit(" - ", 1)[-1] if " - " in r_ else ""   # noqa: E731
        bad9 = ((sx("1999", "BUILT", "1999", "Most people assume the Nordhavn 40 was built in 1999. But she was actually built in 2001."),
                 "a doubt"),
                (sx("1999", "BUILT", "1999", "A common misconception is that she was built in 1999."), "a doubt"),
                (sx("1999", "SANK", "1999", "The story goes that she sank in 1999."), "a doubt"),
                (sx("1999", "BUILT", "1999", "She was built in 1999, they say. The truth is she was built in 2001."), "a doubt"),
                (sx("2001", "SELLING", "2001", "Scott decided against selling in 2001."), "a plan"),
                (sx("1999", "SINKING", "1999", "She was close to sinking in 1999."), "a plan"),
                (sx("1999", "BUILT", "1999", "Zero boats were built in 1999."), "a NOT"),
                (sx("2000", "BUILT", "two", "Two thousand were built."), "a quantity or a boat's year"),
                (sx("1999", None, "1999", "She was not, in 1999, sold to anyone."), "a NOT"),
                (sx("1999", None, "1999", "In 1999, she was sold to a young family, but the buyer pulled out."), "taken back"),
                (sx("1999", None, "1999", "She was built approx. 1999 in Taiwan."), "a guess"),
                (sx("1999", None, "1999", "She was built as early as 1999."), "a bound"),
                (sx("2001", None, "2001", "She was built between 1999 and 2001."), "one of two or of a list"),
                (sx("1984", None, "1984", "Hull No. 1984 was launched in Taiwan."), "not as a time"))
        ok(all(r_ and why_ in lab9(r_) for r_, why_ in bad9) and all(r_ and why_ in lab9(r_) for r_, why_ in bad8),
           f"   (R2b-9) each for ITS rule (the label after ' - '): a myth-bust hook ('Most people assume', 'A common misconception', "
           f"'The story goes', 'The truth is'), 'decided against', 'close to sinking', 'Zero ... were built', a spelled count, a NOT "
           f"before a date set off in commas, a 'but' that undoes a date alone, 'approx.', 'as early as', 'between ... and', a hull "
           f"number - and R2b-8's pins by their label too ({[lab9(r_) for r_, _ in bad9]})")
        good9 = (sx("1999", "SOLD", "1999", "She was sold in 1999, but the new owners never finished the refit."),
                 sx("1999", "SANK", "1999", "She sank in 1999. Not many survived."),
                 sx("1984", "BUILT", "1984", "She was built in 1984. That said, she was never finished."),
                 sx("1999", "LOST", "1999", "She was lost in 1999 due to Hurricane Mitch."),
                 sx("2001", None, "2001", "Fast forward to 2001, and she was sold."),
                 sx("2001", None, "2001", "Not long after, in 2001, she sank."),
                 sx("2008", None, "2008", "In 2008, the market collapsed."),
                 sx("1999", None, "1999", "In late 1999 Scott sold her."),
                 sx("1999", "SANK", "1999", "In 1999 she sank close to shore."))
        ok(good9 == ("",) * len(good9),
           f"   (R2b-9) honest: a new claim after a 'but' ('never finished the refit'), 'Not many survived.', 'That said,', 'due to "
           f"Hurricane Mitch', 'Fast forward to 2001', 'Not long after, in 2001,', 'In 2008, the market collapsed.', 'In late 1999 "
           f"Scott', 'close to shore' ({good9})")
        # (R2b-10, R2b-9's re-review: adversarial SHIP WITH SMALL FIXES, correctness FIX FIRST - 1 MUST) each bad case drops for ITS
        # rule (the label after " - "); each honest one holds; the corrections pinned with no doubt word before them
        bad10 = ((sx("1999", "BUILT", "1999", "The listing had her down as built in 1999. The records prove otherwise."), "taken back"),
                 (sx("1999", "BUILT", "1999", "She was built in 1999. The truth is she was built in 2001."), "taken back"),
                 (sx("1999", "BUILT", "1999", "She was built in 1999. But she was actually built in 2001."), "taken back"),
                 (sx("1999", "BUILT", "1999", "She was built in 1999. So the story goes."), "taken back"),
                 (sx("1999", "SOLD", "1999", "In 1999 she was sold, but the buyer never paid."), "taken back"),
                 (sx("2019", "IGNORED THE WARNINGS", "2019", "According to the complaint, the captain ignored the warnings in 2019."),
                  "a doubt"),
                 (sx("2015", "REBUILT", "2015", "The broker told Scott the engine was rebuilt in 2015."), "a doubt"),
                 (sx("1999", "SCUTTLED", "1999", "She sank or was scuttled in 1999."), "a doubt"),
                 (sx("2001", "SELLING", "2001", "Scott talked about selling in 2001."), "a plan"),
                 (sx("1999", "SINKING", "1999", "She was in danger of sinking in 1999."), "a plan"),
                 (sx("2027", None, "2027", "A sister ship, due to enter service in 2027, was announced."), "a plan"),
                 (sx("2001", None, "2001", "The launch was pushed back to 2001."), "a bound"),
                 (sx("1999", None, "1999", "She was sold as far back as 1999."), "a bound"),
                 (sx("2000", None, "2000", "Only 2000 were built."), "a quantity or a boat's year"),
                 (sx("2001", None, "2001", "Between the spring of 1999 and the fall of 2001, she was built."), "one of two or of a list"))
        ok(all(r_ and why_ in lab9(r_) for r_, why_ in bad10),
           f"   (R2b-10) each for ITS rule: 'The records prove otherwise.' (the MUST), 'The truth is ...' and '... actually ...' with no "
           f"doubt before them, 'So the story goes.', 'the buyer never paid', 'According to the complaint', 'told', 'sank or was "
           f"scuttled', 'talked about', 'in danger of', 'due to enter service', 'pushed back to 2001', 'as far back as', 'Only 2000 "
           f"were built', 'between the spring of 1999 and the fall of 2001' ({[lab9(r_) for r_, _ in bad10]})")
        good10 = (sx("1999", "SOLD", "1999", "She was sold in 1999. Otherwise, the record is silent."),
                  sx("1999", "BUILT", "1999", "She was built in 1999. It actually took three years."),
                  sx("1999", "BUILT", "1999", "She was built in 1999. The real work began in 2001."),
                  sx("1999", "BUILT", "1999", "She was widely considered the best boat built in 1999."),
                  sx("1999", "BOUGHT HER", "1999", "Scott gave up his job and bought her in 1999."),
                  sx("1999", "SANK", "1999", "In 1999 she sank minutes from port."),
                  sx("2001", None, "2001", "Not surprisingly, in 2001, she was sold."),
                  sx("1999", "LOST", "1999", "She was lost in 1999 due to ice."),
                  sx("2001", None, "2001", "Fast forward to 2001, and she was sold."),
                  sx("1999", "SOLD", "1999", "According to records, she was sold in 1999."))
        ok(good10 == ("",) * len(good10),
           f"   (R2b-10) honest: 'Otherwise, ...' opening the next sentence, 'It actually took', 'The real work', 'considered the "
           f"best', 'gave up his job', 'minutes from port', 'Not surprisingly,', 'due to ice', 'Fast forward to', 'According to "
           f"records' (a citation) ({good10})")
        # (R2b-11, R2b-10's re-review: adversarial FIX FIRST - allegation verbs; correctness SHIP WITH SMALL FIXES) each bad case
        # drops for ITS rule (the label after " - "); each honest one holds
        bad11 = ((sx("2008", "DELIVERED", "2008", "The owners allege the hull was delivered in 2008."), "a doubt"),
                 (sx("1999", "SOLD HER", "1999", "Prosecutors allege he sold her in 1999."), "a doubt"),
                 (sx("2012", "FAILED", "2012", "The plaintiffs contend the engine failed in 2012."), "a doubt"),
                 (sx("1999", "SINKING", "1999", "She was minutes from sinking in 1999."), "a plan"),
                 (sx("2001", "REFIT", "2001", "The owners considered a refit in 2001."), "a plan"),
                 (sx("2001", "OFFER", "2001", "The owner declined the offer in 2001."), "a plan"),
                 (sx("1999", "SALE", "1999", "In 1999 the sale fell apart."), "a plan"),
                 (sx("1999", "SELL HER", "1999", "The broker asked the owner to sell her in 1999."), "a plan"),
                 (sx("1999", None, "1999", "Payment was due to the yard in March 1999."), "a plan"),
                 (sx("2001", "SOLD HER", "2001", "Scott sold her in 2001, but the sale never went ahead."), "taken back"),
                 (sx("1999", "BUILT", "1999", "The brochure had her built in 1999. It turns out she was built in 2001."), "taken back"),
                 (sx("1999", "SOLD", "1999", "She was sold in 1999. Actually, she was scrapped."), "taken back"),
                 (sx("2005", "BUILT", "2005", "She was advertised as built in 2005, but she was really built in 2003."), "a doubt"))
        ok(all(r_ and why_ in lab9(r_) for r_, why_ in bad11),
           f"   (R2b-11) each for ITS rule: 'The owners allege', 'Prosecutors allege', 'contend' (a doubt), 'minutes from sinking', "
           f"'considered a refit', 'declined the offer', 'the sale fell apart', 'asked ... to sell', 'Payment was due to the yard' (a "
           f"plan), 'never went ahead', 'It turns out', 'Actually,' (taken back), 'advertised as' ({[lab9(r_) for r_, _ in bad11]})")
        good11 = (sx("1999", "FOUND", "1999", "In 1999 she was found lying on her side."),
                  sx("1999", "SANK", "1999", "She sank in 1999. At least three crew were lost."),
                  sx("1999", "SOLD", "1999", "She was sold in 1999. The hull is otherwise original."),
                  sx("1999", None, "1999", "Flash back to 1999, and she was new."),
                  sx("1999", "BUILT", "1999", "She was built in 1999. A fallen mast blocked the channel."),
                  sx("2008", None, "two", "In summer two thousand eight she sank."),
                  sx("1999", "BUILT", "1999", "She is widely considered the best boat built in 1999."),
                  sx("1999", "SANK", "1999", "In 1999 she sank due to the storm."))
        ok(good11 == ("",) * len(good11),
           f"   (R2b-11) honest: 'lying on her side', 'At least three crew were lost.', 'otherwise original', 'Flash back to 1999', "
           f"'blocked the channel', 'In summer two thousand eight', 'considered the best', 'due to the storm' ({good11})")
        # (R2b-12, R2b-11's re-review: adversarial FIX FIRST - the reporting verbs; correctness SHIP WITH SMALL FIXES) each bad
        # case drops for ITS rule (the label after " - "); each honest one holds
        bad12 = ((sx("2008", "DELIVERED", "2008", "The defendants maintain the hull was delivered in 2008."), "a doubt"),
                 (sx("2008", "DELIVERED", "2008", "The complaint states the hull was delivered in 2008."), "a doubt"),
                 (sx("1999", "SANK", "1999", "Locals swear she sank in 1999."), "a doubt"),
                 (sx("1999", "SANK", "1999", "Old hands recall she sank in 1999."), "a doubt"),
                 (sx("2008", "SOLD", "2008", "She was sold in 2008, but a judge blocked the sale."), "taken back"),
                 (sx("2008", "SOLD", "2008", "She was sold in 2008, but the seller withdrew."), "taken back"),
                 (sx("2008", "SOLD", "2008", "She was sold in 2008, but the buyer changed his mind."), "taken back"),
                 (sx("2008", "SELL HER", "2008", "The owners sought to sell her in 2008."), "a plan"),
                 (sx("2008", "REFIT HER", "2008", "The yard declined to refit her in 2008."), "a plan"),
                 (sx("1999", "SINKING", "1999", "She was minutes away from sinking in 1999."), "a plan"),
                 (sx("2008", "BUILT", "2008", "She was built in 2008. That was a lie."), "taken back"),
                 (sx("2008", "BUILT", "2008", "She was built in 2008. At least that's what the brochure says."), "taken back"),
                 (sx("2008", "BUILT", "2008", "She was built in 2008. Turns out, she was built in 2003."), "taken back"),
                 (sx("2001", "CONVERSION", "2001", "She was considered for conversion in 2001."), "a plan"),
                 (sx("2001", "SOLD HER", "2001", "Scott sold her in 2001, but she was really built in 2003."), "taken back"),
                 (sx("2001", "SOLD", "2001", "She was sold in 2001, but the offer was withdrawn."), "taken back"),
                 (sx("2008", "SOLD", "2008", "A judge ordered her sold in 2008."), "a plan"))
        ok(all(r_ and why_ in lab9(r_) for r_, why_ in bad12),
           f"   (R2b-12) each for ITS rule: 'maintain', 'states', 'swear', 'recall' (a doubt), 'a judge blocked the sale', 'the "
           f"seller withdrew', 'changed his mind', 'That was a lie.', 'At least that's what ...', 'Turns out,', '..., but she was "
           f"really built', 'the offer was withdrawn' (taken back), 'sought to', 'declined to refit', 'minutes away from sinking', "
           f"'considered for', 'ordered her sold' (a plan) ({[lab9(r_) for r_, _ in bad12]})")
        good12 = (sx("2008", "SOLD", "2008", "She was well maintained and sold in 2008."),
                  sx("1999", "BUILT", "1999", "In 1999 she was built in the United States."),
                  sx("1999", "BUILT", "1999", "Owners swear by the design, and she was built in 1999."),
                  sx("1999", "SANK", "1999", "She sank in 1999. Her wreck lies off Florida."),
                  sx("1999", "BUILT", "1999", "She is now considered a classic and was built in 1999."),
                  sx("1999", "GROUNDING", "1999", "The grounding in 1999 was due to a navigation error."),
                  sx("1999", "RESCUED", "1999", "In 1999 she was rescued minutes from sinking."),
                  sx("1999", None, "1999", "Let's go back to 1999, when she was new."),
                  sx("1999", "SANK", "1999", "She sank in 1999. It turned out to be her last voyage."),
                  sx("2008", "SOLD", "2008", "She was sold in 2008. The seller refused to comment."),
                  sx("1999", "SANK", "1999", "In 1999 she sank, lying about a mile offshore."))
        ok(good12 == ("",) * len(good12),
           f"   (R2b-12) honest: 'well maintained', 'the United States', 'swear by', 'Her wreck lies off Florida.', 'is now "
           f"considered a classic', 'was due to a navigation error', 'rescued minutes from sinking', 'Let's go back to 1999', "
           f"'It turned out to be', 'The seller refused to comment.', 'lying about a mile offshore' ({good12})")
        # (R2b-13, R2b-12's re-review: adversarial FIX FIRST - "maintain" with a clause of its own, a deal that failed; correctness
        # SHIP WITH SMALL FIXES) each bad case drops for ITS rule (the label after " - "); each honest one holds
        bad13 = ((sx("1999", "SANK", "1999", "The defendants maintain the yacht sank in 1999."), "a doubt"),
                 (sx("2008", "FAILED", "2008", "The builder maintains the engine failed in 2008."), "a doubt"),
                 (sx("2008", "REBUILT", "2008", "The yard maintained her hull was rebuilt in 2008."), "a doubt"),
                 (sx("2008", "SOLD", "2008", "She was sold in 2008, but the deal failed to close."), "taken back"),
                 (sx("2008", "SOLD", "2008", "She was sold in 2008, but the sale didn't close."), "taken back"),
                 (sx("2008", "SOLD", "2008", "She was sold in 2008, but the buyer couldn't raise the money."), "taken back"),
                 (sx("2008", "SOLD", "2008", "A judge ordered the yacht sold in 2008."), "a plan"),
                 (sx("2008", "REFIT", "2008", "In 2008 a refit was considered."), "a plan"),
                 (sx("1999", "SANK", "1999", "The family is convinced she sank in 1999."), "a doubt"),
                 (sx("2008", "DELIVERED HER", "2008", "The suit charges the yard delivered her in 2008."), "a doubt"),
                 (sx("2008", "BUILT", "2008", "She was built in 2008. That's nonsense."), "taken back"),
                 (sx("2008", "BUILT", "2008", "She was built in 2008. It later turned out she was built in 2003."), "taken back"))
        ok(all(r_ and why_ in lab9(r_) for r_, why_ in bad13),
           f"   (R2b-13) each for ITS rule: 'maintain the yacht sank', 'maintains the engine failed', 'maintained her hull was', "
           f"'is convinced', 'The suit charges' (a doubt), 'the deal failed to close', 'didn't close', 'couldn't raise the money', "
           f"'That's nonsense.', 'It later turned out' (taken back), 'ordered the yacht sold', 'a refit was considered' (a plan) "
           f"({[lab9(r_) for r_, _ in bad13]})")
        good13 = (sx("2008", "SOLD", "2008", "Owners found her too costly to maintain, so she was sold in 2008."),
                  sx("1999", "SANK HER", "1999", "A storm sank her in 1999, claiming twelve lives."),
                  sx("2008", "SOLD", "2008", "She was sold in 2008. The buyer refused to be named."),
                  sx("2008", "BUILT", "2008", "She was built in 2008. A judge halted the trial in 2010."),
                  sx("1999", "SANK", "1999", "She sank in 1999. It turned out the bilge pumps had failed."),
                  sx("2008", "SOLD", "2008", "She was sold in 2008, but the engine failed in 2010."),
                  sx("1999", "BUILT", "1999", "She was considered unsinkable when she was built in 1999."))
        ok(good13 == ("",) * len(good13),
           f"   (R2b-13) honest: 'too costly to maintain, so', 'claiming twelve lives', 'The buyer refused to be named.', 'A judge "
           f"halted the trial', 'It turned out the bilge pumps had failed.' (a reveal), 'but the engine failed', 'was considered "
           f"unsinkable' ({good13})")
        # (R2b-14, R2b-13's re-review: adversarial FIX FIRST - "claimed to have", the deal-failure class; correctness FIX FIRST -
        # "claimed to have", "the deal was later scrapped") each bad case drops for ITS rule; each honest one holds
        bad14 = ((sx("1999", "FOUND THE WRECK", "1999", "He claimed to have found the wreck in 1999."), "a doubt"),
                 (sx("1999", "SOLD", "1999", "The owners claimed at the time that she was sold in 1999."), "a doubt"),
                 (sx("2008", "REBUILT", "2008", "The yard has maintained for years that the hull was rebuilt in 2008."), "a doubt"),
                 (sx("1999", "SOLD", "1999", "The company claims 400 yachts were sold in 1999."), "a doubt"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, but the deal blew up."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, but the buyer's check bounced."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005. The money never came."), "taken back"),
                 (sx("2008", "SOLD", "2008", "She was sold in 2008, but the deal was later scrapped."), "taken back"),
                 (sx("2008", "SOLD", "2008", "She was sold in 2008, but the seller withdrew at the last minute."), "taken back"),
                 (sx("2008", "SOLD", "2008", "A judge ordered that the yacht be sold in 2008."), "a plan"))
        ok(all(r_ and why_ in lab9(r_) for r_, why_ in bad14),
           f"   (R2b-14) each for ITS rule: 'claimed to have', 'claimed at the time that', 'maintained for years that', 'claims 400 "
           f"yachts were sold' (a doubt), 'the deal blew up', 'the check bounced', 'The money never came.', 'was later scrapped', "
           f"'withdrew at the last minute' (taken back), 'ordered that the yacht be sold' (a plan) ({[lab9(r_) for r_, _ in bad14]})")
        good14 = (sx("1999", "RAN AGROUND", "1999", "The yacht ran aground in 1999. It was pulled free the next day."),
                  sx("2008", "SOLD", "2008", "She was sold in 2008, but the buyer died in 2010."),
                  sx("2008", "SOLD HER", "2008", "The owners maintained the boat, refitted her twice and sold her in 2008."),
                  sx("1999", "BUILT", "1999", "The yard maintained the boats that were built in 1999."),
                  sx("2008", "SOLD", "2008", "She was sold in 2008. The engine blew up a year later."))
        ok(good14 == ("",) * len(good14),
           f"   (R2b-14) honest: 'It was pulled free', 'the buyer died', 'maintained the boat, refitted her', 'maintained the boats "
           f"that were built', 'The engine blew up' ({good14})")
        # (R2b-15, R2b-14's re-review: adversarial FIX FIRST - the deal undone after any joint, not only a "but"; correctness SHIP
        # WITH SMALL FIXES - "claimed the ship", "paid off the loan", "It never came back.") each bad case drops for ITS rule; each
        # honest one holds
        bad15 = ((sx("2005", "SOLD", "2005", "She was sold in 2005, only for the deal to collapse."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, and then the deal fell through."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, before the sale fell apart."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, but the deal was killed by the bank."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005. A week before closing, the buyer's lender pulled the financing "
                                             "and the whole deal collapsed."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, but the buyer couldn't afford her."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, but the seller vanished."), "taken back"),
                 (sx("1999", "SOLD", "1999", "The owners maintained for years she was sold in 1999."), "a doubt"),
                 (sx("1999", "SOLD", "1999", "The owners maintained at the time that she was sold in 1999."), "a doubt"))
        ok(all(r_ and why_ in lab9(r_) for r_, why_ in bad15),
           f"   (R2b-15) each for ITS rule: 'only for the deal to collapse', 'and then the deal fell through', 'before the sale fell "
           f"apart', 'killed by the bank', a 17-word next sentence that names the deal, 'couldn't afford her', 'the seller vanished' "
           f"(taken back), 'maintained for years she', 'maintained at the time that' (a doubt) ({[lab9(r_) for r_, _ in bad15]})")
        good15 = (sx("1999", "CLAIMED THE SHIP", "1999", "The storm claimed the ship in 1999."),
                  sx("1999", "SAILED", "1999", "She sailed in 1999. It never came back."),
                  sx("2005", "SOLD", "2005", "She was sold in 2005. The owner paid off the loan in 2010."),
                  sx("2008", "SOLD", "2008", "She was sold in 2008, after the first buyer backed out."),
                  sx("2008", "LAUNCHED", "2008", "She was launched in 2008 and the market collapsed that same year."),
                  sx("1999", "SOLD", "1999", "She was sold in 1999 and was meticulously maintained right up to that point."),
                  sx("2005", "SOLD", "2005", "She was sold in 2005. The sale went off without a hitch."))
        ok(good15 == ("",) * len(good15),
           f"   (R2b-15) honest: 'The storm claimed the ship', 'It never came back.', 'paid off the loan', 'after the first buyer "
           f"backed out', 'the market collapsed', 'maintained right up to that point', 'went off without a hitch' ({good15})")
        # (R2b-16, R2b-15's re-review: adversarial FIX FIRST - the deal undone by its people ("..., but he never paid"); correctness
        # SHIP WITH SMALL FIXES - over-drops of "killed sales", "pulled out the old engine", "her deck collapsed") each bad case drops
        # for ITS rule; each honest one holds
        bad16 = ((sx("2005", "SOLD", "2005", "She was sold in 2005 to a buyer from Texas, but he never paid."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005 to a buyer from Texas, who never paid."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, but never paid for."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005 to a buyer from Texas. He never paid."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, and as the sale was closing the buyer backed out."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, only for the couple to back out."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, until the buyer pulled out."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, but the deal didn't work out."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005. The buyer stopped making payments."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005. The buyer ran out of money."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005. Weeks later, after a survey turned up rot in the hull, the buyer "
                                             "decided to walk away from the deal."), "taken back"),
                 (sx("1999", "SOLD", "1999", "I remember when she was sold in 1999."), "a doubt"))
        ok(all(r_ and why_ in lab9(r_) for r_, why_ in bad16),
           f"   (R2b-16) each for ITS rule: 'but he never paid', 'a buyer from Texas, who never paid', 'but never paid for', 'He "
           f"never paid.', 'as the sale was closing the buyer backed out', 'the couple to back out', 'until the buyer pulled out', "
           f"'didn't work out', 'stopped making payments', 'ran out of money', 'to walk away from the deal' in 19 words (taken "
           f"back), 'I remember when' (a doubt) ({[lab9(r_) for r_, _ in bad16]})")
        good16 = (sx("2008", "LAUNCHED", "2008", "She was launched in 2008. The financial crash killed sales."),
                  sx("1992", "LAUNCHED", "1992", "She was launched in 1992. It broke sales records."),
                  sx("2005", "SOLD", "2005", "She was sold in 2005 for 90,000 dollars. The buyer pulled out the old engine and found rot."),
                  sx("2005", "SOLD", "2005", "She was sold in 2005 to a buyer, and her rotted deck collapsed."),
                  sx("2005", "SOLD", "2005", "She was sold in 2005. The buyer was killed in the crash."),
                  sx("2005", "SOLD", "2005", "She was sold in 2005, and the new buyer never finished the refit."),
                  sx("2005", "SOLD", "2005", "She was sold in 2005 and the new owner paid cash for a refit."),
                  sx("2008", "SOLD", "2008", "She was sold in 2008, after the first buyer backed out."))
        ok(good16 == ("",) * len(good16),
           f"   (R2b-16) honest: 'killed sales', 'broke sales records', 'pulled out the old engine', 'her rotted deck collapsed', 'The "
           f"buyer was killed', 'never finished the refit', 'paid cash for a refit', 'after the first buyer backed out' ({good16})")
        # (R2b-17, R2b-16's third review: adversarial + correctness FIX FIRST - "pulled out due to / just before / citing" and "the
        # buyer never showed up" passed again (R2b-16 regressions)) each bad case drops for ITS rule; each honest one holds
        bad17 = ((sx("2005", "SOLD", "2005", "She was sold in 2005, but the buyer pulled out due to financing problems."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, but the buyer pulled out just before closing."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, but the buyer pulled out a few days before closing."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, but the buyer pulled out two weeks later."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, but the buyer never showed up."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, but the buyer never arrived."), "taken back"),
                 (sx("2005", "BOUGHT HER", "2005", "The buyer bought her in 2005, and he never paid."), "taken back"),
                 (sx("2005", "SALE AGREED", "2005", "The sale was agreed in 2005 and never closed."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, but it didn't work out."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, but the bank turned down the loan."), "taken back"))
        ok(all(r_ and why_ in lab9(r_) for r_, why_ in bad17),
           f"   (R2b-17) each for ITS rule: 'pulled out due to', 'just before closing', 'a few days before closing', 'two weeks "
           f"later', 'the buyer never showed up / arrived', 'The buyer bought her in 2005, and he never paid', 'agreed in 2005 and never "
           f"closed', 'it didn't work out', 'turned down the loan' (taken back) ({[lab9(r_) for r_, _ in bad17]})")
        good17 = (sx("2005", "SOLD", "2005", "She was sold in 2005, and the new owner pulled out three engines."),
                  sx("1984", "LAUNCHED", "1984", "She was launched in 1984, and the crew backed out of the slip."),
                  sx("1984", "LAUNCHED", "1984", "She was launched in 1984, and a worker fell through the deck."),
                  sx("2005", "SOLD", "2005", "She was sold in 2005 to a new buyer, and she fell apart within a year."),
                  sx("1984", "BUILT", "1984", "She was built in 1984, but she never came close to the quoted top speed."),
                  sx("1999", "SANK", "1999", "She sank in 1999. The search was called off a week later."),
                  sx("1999", "LEFT PORT", "1999", "She left port in 1999, and she never came back."))
        ok(good17 == ("",) * len(good17),
           f"   (R2b-17) honest: 'pulled out three engines', 'backed out of the slip', 'fell through the deck', 'and she fell apart', "
           f"'never came close to', 'The search was called off', 'and she never came back' ({good17})")
        # (R2b-18, R2b-17's fourth review: adversarial + correctness FIX FIRST - "never closed the deal", "fell through the following
        # week" passed (R2b-17's exclusions too wide; each is now a list of things)) each bad case drops for ITS rule; each honest
        # one holds
        bad18 = ((sx("2005", "SOLD", "2005", "She was sold in 2005, but the buyer never closed the deal."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005. The buyer never closed the sale."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, but the deal fell through the following week."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, but the deal fell through a few weeks later."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, but the buyer pulled out the very next day."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, but the bank pulled out its financing."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, but the first buyer backed out of buying her."), "taken back"),
                 (sx("2005", "SOLD", "2005", "In 2005 she was sold to a retired dentist, and he changed his mind."), "taken back"),
                 (sx("2005", "SOLD", "2005", "In 2005 she was sold to a buyer from Texas, who never showed up."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, but the bank declined to finance the purchase."), "taken back"))
        ok(all(r_ and why_ in lab9(r_) for r_, why_ in bad18),
           f"   (R2b-18) each for ITS rule: 'never closed the deal', 'The buyer never closed the sale.', 'fell through the following "
           f"week', 'a few weeks later', 'pulled out the very next day', 'pulled out its financing', 'backed out of buying her', "
           f"'he changed his mind', 'a buyer from Texas, who never showed up', 'declined to finance' (taken back) "
           f"({[lab9(r_) for r_, _ in bad18]})")
        good18 = (sx("2005", "SOLD", "2005", "She was sold in 2005. The buyer never got to enjoy her."),
                  sx("2005", "SOLD", "2005", "She was sold in 2005, and she never arrived in Florida."),
                  sx("2005", "SOLD", "2005", "She was sold in 2005, and the new owner never closed the gap on her rivals."),
                  sx("1984", "LAUNCHED", "1984", "She was launched in 1984, and a worker fell through the rotten deck."),
                  sx("2005", "SOLD", "2005", "She was sold in 2005, and the new owner pulled out the old engine."),
                  sx("2005", "SOLD", "2005", "She was sold in 2005, and her new skipper dropped out of the race."))
        ok(good18 == ("",) * len(good18),
           f"   (R2b-18) honest: 'The buyer never got to enjoy her.', 'and she never arrived', 'never closed the gap', 'fell through "
           f"the rotten deck', 'pulled out the old engine', 'dropped out of the race' ({good18})")
        # (R2b-19, R2b-18's fifth review: adversarial + correctness SHIP WITH SMALL FIXES - a reason after "pulled out", a part's
        # head, "walked away unharmed", "never finished paying", "the whole thing was called off") each bad case is taken back;
        # each honest one holds
        bad19 = (sx("2005", "SOLD", "2005", "She was sold in 2005, but the buyer pulled out after the engine survey."),
                 sx("2005", "SOLD", "2005", "She was sold in 2005, but the buyer pulled out over the engine hours."),
                 sx("2005", "SOLD", "2005", "She was sold in 2005, but the buyer pulled out citing engine problems."),
                 sx("2005", "SOLD", "2005", "She was sold in 2005, but the buyer never finished paying for her."),
                 sx("2005", "SOLD", "2005", "She was sold in 2005, and the whole thing was called off."),
                 sx("2005", "SOLD", "2005", "She was sold in 2005, but the buyer backed out of the marina deal."),
                 sx("2005", "SOLD", "2005", "She was sold in 2005, but the buyer never closed the port deal."))
        ok(all(r_ and "taken back" in lab9(r_) for r_ in bad19),
           f"   (R2b-19) taken back: 'pulled out after / over / citing the engine ...', 'never finished paying', 'and the whole "
           f"thing was called off', 'backed out of the marina deal', 'never closed the port deal' ({[lab9(r_) for r_ in bad19]})")
        good19 = (sx("2005", "SOLD", "2005", "She was sold in 2005 to a new owner. He pulled out the old diesel and fitted a new one."),
                  sx("2008", "CRASHED", "2008", "The jet crashed in 2008. Both pilots walked away unharmed."),
                  sx("2008", "CRASHED", "2008", "The jet crashed in 2008. Both pilots walked away."))
        ok(good19 == ("",) * len(good19),
           f"   (R2b-19) honest: 'pulled out the old diesel', 'Both pilots walked away (unharmed).' ({good19})")
        # (R2b-20, a sweep of generated narrations: a legal act undone, a subjunctive order, a party's own word, "no record of any
        # such work"; honest again: a deck that fell apart, a quote that collapsed, "insisted on") each bad case drops; each honest
        # one holds
        bad20 = ((sx("2016", "SEIZED", "2016", "She was seized in 2016, but the seizure was thrown out a month later."), "taken back"),
                 (sx("2016", "SEIZED", "2016", "She was seized in 2016, but the seizure was lifted a month later."), "taken back"),
                 (sx("2015", "SEIZED", "2015", "Customs issued an order that she be seized in 2015."), "a plan"),
                 (sx("2004", "REFITTED", "2004", "According to the owner, she was refitted in 2004."), "a doubt"),
                 (sx("2004", "REFITTED", "2004", "She was refitted in 2004, although the yard has no record of any such work."),
                  "taken back"))
        ok(all(r_ and why_ in lab9(r_) for r_, why_ in bad20),
           f"   (R2b-20) 'the seizure was thrown out / lifted' (taken back), 'an order that she be seized' (a plan), 'according to "
           f"the owner' (a doubt), 'no record of any such work' (taken back) ({[lab9(r_) for r_, _ in bad20]})")
        good20 = (sx("2008", "REFITTED", "2008", "In 2008, she was refitted in Fort Lauderdale; the teak deck fell apart a year later."),
                  sx("2016", "REFITTED", "2016", "She was refitted in 2016, but the yard's first quote collapsed under change orders."),
                  sx("2005", "SOLD", "2005", "She was sold in 2005 to a dentist from Texas, who insisted on keeping her name."),
                  sx("1999", "BUILT", "1999", "According to the records, she was built in 1999."))
        ok(good20 == ("",) * len(good20),
           f"   (R2b-20) honest: 'the teak deck fell apart', 'the quote collapsed', 'insisted on keeping her name', 'according to "
           f"the records' ({good20})")
        # (R2b-21, R2b-20's review: adversarial FIX FIRST - "..., but it collapsed" (an R2b-20 regression); correctness SHIP WITH
        # SMALL FIXES) each bad case drops; each honest one holds
        bad21 = ((sx("2005", "SOLD", "2005", "She was sold in 2005, but it collapsed."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005. Then it collapsed."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, but the whole thing collapsed a month later."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, a deal that collapsed within weeks."), "taken back"),
                 (sx("2015", "SEIZED", "2015", "She was seized in 2015. A judge threw out the case."), "taken back"),
                 (sx("2015", "SEIZED", "2015", "She was seized in 2015, but the seizure was quashed on appeal."), "taken back"),
                 (sx("1999", "SOLD", "1999", "The owner insisted that she was sold in 1999."), "a doubt"))
        ok(all(r_ and why_ in lab9(r_) for r_, why_ in bad21),
           f"   (R2b-21) 'but it collapsed', 'Then it collapsed.', 'the whole thing collapsed', 'a deal that collapsed', 'threw out "
           f"the case', 'quashed' (taken back), 'insisted that she' (a doubt) ({[lab9(r_) for r_, _ in bad21]})")
        good21 = (sx("1999", "SANK", "1999", "She sank in 1999. No trace of her was ever found."),
                  sx("2012", "BOUGHT HER", "2012", "He bought her in 2012, and the survey found no sign of rot before the purchase."),
                  sx("1999", "SAILED", "1999", "According to the crew list, she sailed in 1999."),
                  sx("1999", "LAUNCHED", "1999", "She was launched in 1999. At the owner's order she was lifted out a year later."))
        ok(good21 == ("",) * len(good21),
           f"   (R2b-21) honest: 'No trace of her was ever found.', 'no sign of rot before the purchase', 'according to the crew "
           f"list', 'At the owner's order she was lifted out' ({good21})")
        # (R2b-22, R2b-21's review: adversarial SHIP WITH SMALL FIXES; correctness FIX FIRST - "according to the previous owner"
        # no doubt) each bad case drops; each honest one holds
        bad22 = ((sx("1999", "SOLD", "1999", "According to the previous owner, she was sold in 1999."), "a doubt"),
                 (sx("1999", "SOLD", "1999", "According to the owner's son, she was sold in 1999."), "a doubt"),
                 (sx("2015", "SEIZED", "2015", "She was seized in 2015, but the seizure was later lifted."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, but there is no record of her ever being sold."), "taken back"),
                 (sx("2015", "SEIZED", "2015", "She was seized in 2015. A judge later threw out the order."), "taken back"),
                 (sx("2015", "SEIZED", "2015", "She was seized in 2015, but the case against her was dismissed."), "taken back"),
                 (sx("2015", "SEIZED", "2015", "She was seized in 2015, but the charges were later dropped."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, and then it all collapsed."), "taken back"),
                 (sx("2005", "SOLD", "2005", "She was sold in 2005, but it all soon collapsed."), "taken back"))
        ok(all(r_ and why_ in lab9(r_) for r_, why_ in bad22),
           f"   (R2b-22) 'according to the previous owner / the owner's son' (a doubt), 'was later lifted', 'no record of her ever "
           f"being sold', 'threw out the order', 'the case against her was dismissed', 'were later dropped', 'and then it all "
           f"collapsed', 'but it all soon collapsed' (taken back) ({[lab9(r_) for r_, _ in bad22]})")
        good22 = (sx("1999", "SAILED", "1999", "According to the owner's log, she sailed in 1999."),
                  sx("2005", "SOLD", "2005", "She was sold in 2005. All three masts collapsed in a storm a year later."),
                  sx("2005", "SOLD", "2005", "She was sold in 2005. In this case the owner was thrown overboard."),
                  sx("1999", "LAUNCHED", "1999", "She was launched in 1999. A survey found no evidence she had ever run aground."),
                  sx("1999", "LAUNCHED", "1999", "She was launched in 1999, and then it all collapsed."),
                  sx("2016", "SOLD", "2016", "She was sold in 2016. The club dropped the ban on her racing a year later."))
        ok(good22 == ("",) * len(good22),
           f"   (R2b-22) honest: 'according to the owner's log', 'All three masts collapsed', 'In this case the owner was thrown "
           f"overboard', 'no evidence she had ever run aground', 'launched ..., and then it all collapsed', 'dropped the ban on her "
           f"racing' ({good22})")
        # drawn: ONE axis across the middle - each event on its word, inside the camera's box, under the title, never over another
        rd2b = re.compile(r'<div class="rdz-el rdz-e(\d+) rdz-event"[^>]*><div class="rdz-disp" style="position:absolute;left:(-?\d+)px;'
                          r'top:(-?\d+)px;width:(\d+)px;font-size:(\d+)px;')
        T2 = dict(SC.QA_TIMELINE["tl2"])
        T6 = dict(SC.QA_TIMELINE["tl6"])
        geo2b, err2b, n2b = [], [], 0
        for sc_ in (T2, T3, T6):
            n_ = len(sc_["items"])
            for ent in ("rise", "wipe", "pop"):
                for prof, cam in (("lite", "still"), ("full", "push"), ("full", "pan"), ("full", "tilt")):
                    fm_ = {"layout": "centre", "entrance": ent, "camera": cam, "backdrop": "footage", "dim": 0.4, "profile": prof}
                    tm_ = [round(1.3 + 0.55 * j, 2) for j in range(n_)]
                    try:
                        c_, _ = page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form=fm_, times=tm_, **sc_))
                    except SC.SceneError as e:
                        err2b.append(f"{n_}/{ent}/{cam}: {e.plain}")
                        continue
                    n2b += 1
                    h_, j_ = "".join(c_.els), "".join(c_.js)
                    ev = [(int(k_), int(l_), int(t_), int(w_), int(f_)) for k_, l_, t_, w_, f_ in rd2b.findall(h_)]
                    x0, y0, x1, y1 = DG.box(cam)
                    lk_ = DG.ctx_look(c_)
                    tw_ = DG.text_px(lk_, sc_.get("title") or "", 66, lk_["display"], 900, 0.02, True)
                    tl_ = 0 if not sc_.get("title") else 1 if tw_ <= 0.94 * (DG.W - 96) else 2
                    top_ = max(y0, 66 + tl_ * 66 * 1.05 + 22 + 20) if tl_ else y0
                    bad_ = (len(ev) != n_ or h_.count("rdz-axis") != 1 or (c_._times_used or {}).get("of") != n_
                            or j_.count("tl.fromTo(") > SC.MAX_TWEENS or len({f for *_, f in ev}) != 1
                            or any(l_ < x0 - 1 or l_ + w_ > x1 + 1 or t_ < top_ - 1 or t_ > y1 for _, l_, t_, w_, _ in ev)
                            or any(ev[q][1] + ev[q][3] + 8 > ev[q + 1][1] for q in range(len(ev) - 1))
                            or f".rdz-ax{n_}\"" not in j_ or "toLocaleString" not in j_ and "{v:0}" in j_
                            or "{v:0}" in j_ or not all(DG.esc(it["date"]) in h_ for it in sc_["items"]))
                    if bad_:
                        geo2b.append(f"{n_}/{ent}/{cam}: {ev}")
        ok(not err2b and not geo2b and n2b == 3 * 3 * 4,
           f"   drawn ({n2b} timelines: 2 / 3 / 6 events x 3 entrances x 4 cameras): ONE axis, its tail drawn with the last event; one "
           f"date size; every event inside the camera's box and under the title, never over the next; a date is text - never a "
           f"count-up; under {SC.MAX_TWEENS} tweens ({err2b[:2]}, {geo2b[:2]})")
        tw2b = [float(a) for a in re.findall(r'\.rdz-ax\d+",\{scaleX:0\},\{[^}]*\},([0-9.]+)\)',
                                             "".join(page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form={"entrance": "rise"},
                                                                                    times=[1.3, 2.2, 3.1], **T3))[0].js))]
        tl2b = page(lambda c: SC.reaper_scene(c, 1.0, 3.0, form={"entrance": "wipe"}, times=[2.9, 2.95, 3.0], **T3))[0]
        ends2b = [float(a) + float(d) for d, a in re.findall(r'\.rdz-(?:e|ax|tdot|tcap)\d+",\{[^}]*\},\{[^}]*duration:([0-9.]+)[^}]*\},'
                                                            r'([0-9.]+)\)', "".join(tl2b.js))]
        ok(tw2b == [1.3, 2.2, 3.1, 3.4] and ends2b and max(ends2b) <= 1.0 + 3.0 - 0.4 + 1e-6,
           f"   each event's piece of the axis comes in on its own word (the tail with the last); its words late: every tween done "
           f"0.4 s before the cut ({tw2b}, last ends {max(ends2b) if ends2b else None})")
        a2b = page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form={"entrance": "pop", "camera": "push", "profile": "full"}, **T6))[0]
        b2b = page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form={"entrance": "pop", "camera": "push", "profile": "full"}, **T6))[0]
        lw2b = []
        for sc_ in (tlx(*[("MARCH 15, 1984", None, "1984")] * 6), tlx(("1984", "東京 HARBOUR", "1984")),
                    tlx(*[("1984", "W" * 28, "1984")] * 6)):
            try:
                page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form={"entrance": "rise"}, **sc_))
                lw2b.append("drawn")
            except SC.SceneError as e:
                lw2b.append(e.plain)
        ok("".join(a2b.els) == "".join(b2b.els) and "".join(a2b.js) == "".join(b2b.js) and "<br>" in "".join(a2b.els)
           and "too long for its place" in lw2b[0] and "does not draw" in lw2b[1] and "too long for its place" in lw2b[2],
           f"   the same plan = the same bytes; a caption broken here, never by the browser; a date or a caption too wide for its "
           f"column, a letter its face does not draw: refused - the shot keeps its footage ({lw2b})")
        fit2b = (SC._fits(dict(T3, form={"entrance": "rise"}), 6.0), SC._fits(dict(T6, form={"entrance": "rise"}), 1.0))
        ok(fit2b[0] == "" and "too short" in fit2b[1], f"   the plan's own draw (_fits): a timeline that fits stays; its shot too "
                                                        f"short drops it at the plan ({fit2b})")
        rnd2b, oth2b = random.Random(22), []
        P2b = [None, True, 1, -1, 1e308, float("nan"), "", "x", "<", "</script>", " ", "a" * 500, [], {}, [1, 2], {"a": 1}, "1984",
               "\u202e", "{", "`", "\\", 10 ** 400, "MARCH 15, 1984", "שלום", "BUILT IN TAIWAN", "- -", "event"]
        for i in range(600):
            its_ = [{k: rnd2b.choice(P2b) for k in rnd2b.sample(["kind", "date", "text", "at_word", "label", "evil", "x", "axis", "n"],
                                                                rnd2b.randint(0, 5))} for _ in range(rnd2b.randint(0, 8))]
            for it_ in its_:
                if rnd2b.random() < 0.8:
                    it_["kind"] = "event"
                if rnd2b.random() < 0.5:
                    it_.update(date=rnd2b.choice(["1984", "MAY 2008", "THE 2000S"]), at_word="1984")
            spec_ = {"v": 1, "beat": rnd2b.choice(["timeline", "timeline", "list", None]), "items": its_}
            if rnd2b.random() < 0.4:
                spec_["title"] = rnd2b.choice(P2b)
            try:
                page(lambda c: SC.reaper_scene(c, 0.0, rnd2b.choice([0.5, 3.0, 8.0, float("inf"), float("nan")]),
                                               form=rnd2b.choice([None, {}, {"layout": "band"}, {"entrance": rnd2b.choice(P2b)},
                                                                  {"entrance": "count", "camera": "tilt", "profile": "full"}]),
                                               times=rnd2b.choice([None, [1.0, 2.0], [float("nan")] * 8, "x"]), **spec_))
            except SC.SceneError:
                pass
            except Exception as e:                       # noqa: BLE001
                oth2b.append(f"{type(e).__name__}: {e}"[:120])
        ok(not oth2b, f"   600 hostile timeline specs: nothing but SceneError ({len(oth2b)} others: {oth2b[:3]})")
        qc2b = SC.qa_timeline_cases()
        ok({(f, fm["entrance"]) for f, fm in qc2b} == {(f, e) for f in SC.QA_TIMELINE for e in ("rise", "wipe", "pop")}
           and {fm["camera"] for _, fm in qc2b} == set(SC.FORMS["camera"]) and {fm["backdrop"] for _, fm in qc2b} == set(SC.FORMS["backdrop"])
           and {fm["profile"] for _, fm in qc2b} == {"lite", "full"} and all(fm["camera"] == "still" for _, fm in qc2b if fm["profile"] == "lite")
           and all(fm["layout"] == "centre" for _, fm in qc2b),
           f"   the seek QA's timeline cases: each fixture with each entrance; every camera, backdrop and profile; lite held "
           f"({len(qc2b)} cases)")
        sh2b = SC.shape(T3, SC.form("abc", 3, T3, lite=True))
        ok(sh2b.startswith("timeline|event+event+event|centre|") and SC._shape_ok(sh2b) and "1984" not in sh2b
           and SC.check_form({"layout": "left_third", "entrance": "count"}, T3)["layout"] == "centre"
           and SC.check_form({"layout": "left_third", "entrance": "count"}, T3)["entrance"] == "rise",
           f"   its form: the axis across the middle, rise / wipe / pop (a hand-written third / count: its default); the ledger's "
           f"shape knows the timeline and its event - enums only ({sh2b})")
    finally:
        SC.TIMELINE_ON = keep2b
    os.environ["YTA_REAPER_TIMELINE"] = "1"
    try:
        env2b = (SC.timeline_on(), SC.check(T3)["ok"])
    finally:
        os.environ.pop("YTA_REAPER_TIMELINE", None)
    again2b = (SC.timeline_on(), snap2a() == off2a)
    if env2b_keep is not None:
        os.environ["YTA_REAPER_TIMELINE"] = env2b_keep
    ok(env2b == (True, True) and again2b == (False, True),
       "   the tester's switch (YTA_REAPER_TIMELINE=1) turns it on; off again: everything as before")
    # (RI3 R2c) the versus beat - off: as before (main's bytes); on (VERSUS_ON): exactly a from then a to, each a number (a stat's own
    # checks - never a count-up) or words said as written, side by side, an arrow between
    vsx = lambda f_, t_, **kw: dict(type="reaper_scene", v=1, beat="versus",   # noqa: E731
                                    items=[dict(f_, kind="from"), dict(t_, kind="to")], **kw)
    VN = vsx({"value": "11.2", "prefix": "$", "suffix": "M", "label": "FIRST ASKING PRICE", "at_word": "11.2"},
             {"value": "8.45", "prefix": "$", "suffix": "M", "label": "SOLD FOR", "at_word": "8.45"}, title="THE PRICE DROP")
    VT = vsx({"text": "DIESEL", "label": "BEFORE THE REFIT", "at_word": "diesel"},
             {"text": "ELECTRIC", "label": "AFTER IT", "at_word": "electric"})
    LN2c = "Her price dropped from 11.2 million dollars to 8.45 million."
    env2c_keep = os.environ.pop("YTA_REAPER_VERSUS", None)   # (a tester's switch is never inherited here - restored after)
    off2c = snap2a()
    ck2c = SC.check(VN)
    ok(SC.VERSUS_ON is False and off2c == off2a and not ck2c["ok"] and ck2c["why"][0].startswith("beat 'versus'")
       and "kind 'from'" in ck2c["why"][1] and SC.tags(LN2c) == "[number] ",
       f"(RI3 R2c) off (VERSUS_ON False): a versus scene is refused - its beat, its kinds -; the planner's text, the tags and the "
       f"other beats as main's ({ck2c['why'][:2]})")
    keep2c = SC.VERSUS_ON
    SC.VERSUS_ON = True
    try:
        on2c = snap2a()
        ok(on2c[0].startswith(off_text) and on2c[0][len(off_text):].startswith("VERSUS:") and '"beat": "versus"' in on2c[0]
           and SC.tags(LN2c) == "[number, versus] " and "versus" not in SC.tags("It is twice as long as the old boat.")
           and "versus" in SC.tags("Her price was 11.2 million, then dropped to 8.45 million.")
           and "versus" in SC.tags("She was converted from diesel to electric.")
           and on2c[1:] == off2a[1:],
           "   on: the planner's text gains the versus part after the rest (its example checked), [versus] on a change ('from X to "
           "Y', 'then dropped to Y', 'converted from X to Y') - never on two things compared (R2c-5); every other beat as off")
        r2c, rt2c = SC.check(VN), SC.check(VT)
        ex2c = SC.check(json.loads(json.dumps(SC.VERSUS_EXAMPLE[0])))
        ok(r2c["ok"] and rt2c["ok"] and ex2c["ok"] and SC.check(r2c["scene"]) == dict(r2c, dropped=[]),
           f"   on: a versus of numbers and one of words pass, the same checked twice; its example passes ({r2c['why']}, {rt2c['why']})")
        f2c, t2c = VN["items"][0], VT["items"][1]
        bad2c = (SC.check(dict(VN, items=[dict(VN["items"][1]), dict(VN["items"][0])])), SC.check(dict(VN, items=VN["items"][:1])),
                 SC.check(dict(VN, items=VN["items"] + [dict(VN["items"][1])])),
                 SC.check(vsx({"value": "11.2", "text": "DIESEL", "at_word": "11.2"}, t2c)),
                 SC.check(vsx({"label": "WHAT", "at_word": "what"}, t2c)),
                 SC.check(vsx({"text": "DIESEL", "prefix": "$", "at_word": "diesel"}, t2c)),
                 SC.check(vsx({"text": "1234", "at_word": "1234"}, t2c)),
                 SC.check(vsx({"text": "DIESEL", "at_word": "engine"}, t2c)),
                 SC.check(vsx({"text": "A" * 15, "at_word": "aaa"}, t2c)),
                 SC.check(vsx(dict(f2c, prefix="$1"), VN["items"][1])))
        w2c = [" ".join(b["why"]) for b in bad2c]
        ok([b["ok"] for b in bad2c] == [False] * 10 and all("from, then a to" in w2c[q] for q in (0, 1, 2))
           and "one of them" in w2c[3] and "one of them" in w2c[4] and "no prefix or suffix" in w2c[5] and "no word" in w2c[6]
           and "own side" in w2c[7] and "over 14" in w2c[8] and "digit" in w2c[9],
           f"   refused: the sides out of order, one side, three; a side with a value AND words, with neither; words with a prefix; "
           f"words of digits only; an at_word of no word of its side; words over 14; a prefix holding a digit ({w2c})")
        wv2c = ws2(LN2c)
        sv2c = lambda sc_, ws_=wv2c, t1=6.0: SC.said(SC.check(sc_)["scene"], ws_, 0.0, t1)   # noqa: E731
        ww2c = ws2("She was converted from diesel to electric in the refit.")
        m2c = (sv2c(VN), sv2c(vsx(f2c, dict(VN["items"][1], value="9.45"))), sv2c(vsx(f2c, dict(VN["items"][1], suffix="B"))),
               sv2c(VT, ww2c), sv2c(VT, ws2("She was converted from electric to diesel in the refit.")),
               sv2c(vsx({"text": "OLD DIESEL", "at_word": "diesel"}, t2c), ww2c))
        ok(m2c[0] == "" and "9.45" in m2c[1] and "not said" in m2c[1] and "size said" in m2c[2] and m2c[3] == "" and m2c[4] != ""
           and "'old'" in m2c[5],
           f"   said: a side's number as a stat's (said, its size said - never $8.45B for 8.45 million), its words as said, the from "
           f"before the to ({m2c})")
        # the arrow's claim: its from and its to ONE change, said as a fact (the timeline's own model) - never two claims side by side
        pv2c = lambda s_: sv2c(VN, ws2(s_), 9.0)   # noqa: E731
        bad2cp = (pv2c("Her price was 11.2 million dollars, and another boat sold for 8.45 million."),
                  pv2c("Her price was 11.2 million and her rival's dropped to 8.45 million."),
                  pv2c("Her price was 11.2 million. A rival sold for 8.45 million."),
                  pv2c("Her price never dropped from 11.2 million dollars to 8.45 million."),
                  pv2c("Her price could drop from 11.2 million dollars to 8.45 million."),
                  pv2c("Reportedly, her price dropped from 11.2 million dollars to 8.45 million."),
                  pv2c("Her price dropped 11.2 million dollars to 8.45 million."))
        ok(all("not said as one change" in x for x in bad2cp),
           f"   said: never two claims side by side ('and another boat sold for', 'her rival's dropped to', two sentences), never a "
           f"NOT, a modal, a doubt; 'to' alone needs its 'from' ({bad2cp})")
        good2cp = (pv2c("Her price dropped from 11.2 million dollars to 8.45 million."),
                   pv2c("Her price was 11.2 million dollars, then dropped to 8.45 million."),
                   pv2c("Her price was 11.2 million, but fell to just 8.45 million."),
                   pv2c("Her price was cut from 11.2 million to 8.45 million."),
                   sv2c(VT, ws2("She was repowered from diesel to electric in the refit.")),
                   sv2c(VT, ws2("Her diesel became electric in the refit.")))
        ok(good2cp == ("",) * len(good2cp),
           f"   said: honest - 'from X to Y', 'X, then dropped to Y', 'X, but fell to just Y', 'was cut from', 'X became Y' ({good2cp})")
        # (R2c-2, the review's lists) never a range or a route, a model's number, two measures, a bound, 'against', a move between
        # words; a number side's at_word one of its own words; never a signed number; 8 draws "8"
        up2c = vsx({"value": "8.45", "prefix": "$", "suffix": "M", "at_word": "8.45"},
                   {"value": "11.2", "prefix": "$", "suffix": "M", "at_word": "11.2"})
        pl2c = vsx({"text": "NEWPORT", "at_word": "newport"}, {"text": "BERMUDA", "at_word": "bermuda"})
        ft2c = vsx({"value": "57", "suffix": " FT", "at_word": "57"}, {"value": "62", "suffix": " FT", "at_word": "62"})
        kn2c = vsx({"value": "8", "suffix": " KN", "at_word": "8"}, {"value": "3", "suffix": " KN", "at_word": "3"})
        cw2c = vsx({"text": "CREW", "at_word": "crew"}, {"text": "LIFEBOAT", "at_word": "lifeboat"})
        bad2c2 = ((sv2c(up2c, ws2("Boats like her sell for anywhere from 8.45 million to 11.2 million."), 9.0), "a range or a route"),
                  (sv2c(pl2c, ws2("She sailed from Newport to Bermuda."), 9.0), "a range or a route"),
                  (sv2c(pl2c, ws2("She went from Newport to Bermuda."), 9.0), "a range or a route"),
                  (sv2c(vsx({"value": "57", "prefix": "$", "suffix": "M", "label": "NORDHAVN", "at_word": "57"}, VN["items"][1]),
                        ws2("The Nordhavn 57 dropped to 8.45 million."), 9.0), "not said as one change"),
                  (sv2c(ft2c, ws2("The Nordhavn 57 grew to 62 feet."), 9.0), "not said as one change"),
                  (pv2c("Her price was over 11.2 million, then dropped to 8.45 million."), "not said as one change"),
                  (sv2c(kn2c, ws2("She makes 8 knots against a 3 knot current."), 9.0), "not said as one change"),
                  (sv2c(cw2c, ws2("The crew moved to the lifeboat."), 9.0), "not said as one change"),
                  (sv2c(vsx(dict(f2c, at_word="price"), VN["items"][1]), ws2(LN2c), 9.0), "not said with its own words"))
        ok(all(r_ and why_ in r_ for r_, why_ in bad2c2),
           f"   said (R2c-2): never a range or a route ('anywhere from', 'sailed / went from Newport to Bermuda'), a model's number "
           f"('the Nordhavn 57'), two measures, a bound ('over 11.2 million'), 'against', a move between words ('moved to'), a "
           f"number's at_word off its own words ({[r_ for r_, _ in bad2c2]})")
        good2c2 = (pv2c("Her price dropped from 11.2 million down to 8.45 million."),
                   sv2c(ft2c, ws2("She was stretched from 57 ft. to 62 ft."), 9.0),
                   sv2c(ft2c, ws2("She was stretched from 57 feet to 62 feet."), 9.0))
        ok(good2c2 == ("",) * len(good2c2),
           f"   said (R2c-2): honest - 'down to', 'ft.' (no sentence's end), 'stretched from 57 feet to 62 feet' ({good2c2})")
        sg2c = (SC.check(vsx({"value": "-5", "at_word": "5"}, t2c)), SC.check(vsx({"value": -5, "at_word": "5"}, t2c)),
                SC.check(vsx({"value": "5", "label": "\u05e9\u05dc\u05d5\u05dd", "at_word": "5"}, t2c)))
        n82c = "".join(page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form={"entrance": "rise"}, times=[1.4, 2.9],
                                                      **vsx({"value": 8, "prefix": "$", "suffix": "M", "at_word": "8"},
                                                            {"value": 6, "prefix": "$", "suffix": "M", "at_word": "6"})))[0].els)
        ok([s_["ok"] for s_ in sg2c] == [False] * 3 and all("never signed" in " ".join(s_["why"]) for s_ in sg2c[:2])
           and "right-to-left" in " ".join(sg2c[2]["why"]) and "8.0" not in n82c and "$8M" in n82c,
           f"   check (R2c-2): a side's number never signed, its label never right-to-left; 8 draws '$8M', never '8.0' "
           f"({[s_['why'][:1] for s_ in sg2c]})")
        # (R2c-3, the re-review's lists) never a span of years, an extent ("stretched from Norfolk to Miami", "goes from"), a change
        # word not right before "from", an offer, a guess after a number, a move between words, two units said, a model's number
        yr2c = vsx({"value": "2015", "at_word": "2015"}, {"value": "2020", "at_word": "2020"})
        nm2c = vsx({"text": "NORFOLK", "at_word": "norfolk"}, {"text": "MIAMI", "at_word": "miami"})
        kt2c = vsx({"value": "8", "suffix": " KN", "at_word": "8"}, {"value": "10", "suffix": " KN", "at_word": "10"})
        e82c = vsx(f2c, {"value": "8", "prefix": "$", "suffix": "M", "at_word": "8"})
        m62c = vsx({"value": "57", "at_word": "57"}, {"value": "62", "at_word": "62"})
        bad2c3 = ((sv2c(yr2c, ws2("Prices rose from 2015 to 2020."), 9.0), "not said as one change"),
                  (sv2c(nm2c, ws2("The waterway stretched from Norfolk to Miami."), 9.0), "a range or a route"),
                  (sv2c(kt2c, ws2("The scale goes from 8 knots to 10 knots."), 9.0), "a range or a route"),
                  (sv2c(up2c, ws2("Prices rose and boats sell from 8.45 million to 11.2 million."), 9.0), "a range or a route"),
                  (pv2c("The broker offered to cut her price from 11.2 million to 8.45 million."), "a plan"),
                  (sv2c(e82c, ws2("Her price dropped from 11.2 million to 8 million or so."), 9.0), "not said as one change"),
                  (sv2c(cw2c, ws2("The crew jumped to the lifeboat."), 9.0), "not said as one change"),
                  (pv2c("Her price dropped from 11.2 million dollars to 8.45 million euros."), "two measures said"),
                  (sv2c(m62c, ws2("Nordhavn 57 grew to 62."), 9.0), "not said as one change"))
        ok(all(r_ and why_ in r_ for r_, why_ in bad2c3) and not SC.tags("Prices rose from 2015 to 2020.").count("versus"),
           f"   said (R2c-3): never a span of years (nor its tag), an extent, a change word away from 'from', an offer, '8 million or "
           f"so', 'jumped to', two units said, a model's number ({[r_ for r_, _ in bad2c3]})")
        good2c3 = (pv2c("Her price fell from 11.2 million all the way down to 8.45 million."),
                   pv2c("Her price declined from 11.2 million to 8.45 million."),
                   pv2c("The broker cut her price from 11.2 million to 8.45 million."),
                   sv2c(kt2c, ws2("Her speed rose from 8 knots up to 10 knots."), 9.0))
        ok(good2c3 == ("",) * len(good2c3),
           f"   said (R2c-3): honest - 'all the way down to', 'declined', 'cut her price from', 'up to' ({good2c3})")
        # (R2c-4, the re-review's lists) a ladder or a range whatever its shape, an idiom, a past extent not said of her, a model's
        # number with a unit, a guess "in the neighborhood of", one side scaled, a sign in a prefix
        st2c = vsx({"text": "STEM", "at_word": "stem"}, {"text": "STERN", "at_word": "stern"})
        rf2c = vsx({"value": "8", "suffix": " FT", "at_word": "8"}, {"value": "12", "suffix": " FT", "at_word": "12"})
        bad2c4 = ((sv2c(up2c, ws2("The base price starts at 8.45 million and goes up to 11.2 million fully loaded."), 9.0),
                   "not said as one change"),   # (R2c-5: a present-tense ladder - no shape at all now)
                  (sv2c(up2c, ws2("Her price climbs from 8.45 million to 11.2 million depending on the trim."), 9.0),
                   "a range or a route"),
                  (sv2c(st2c, ws2("She was refitted from stem to stern."), 9.0), "an idiom"),
                  (sv2c(rf2c, ws2("The reef extended from 8 feet to 12 feet below the surface."), 9.0), "a range or a route"),
                  (sv2c(ft2c, ws2("Nordhavn 57 grew to 62 feet."), 9.0), "not said as one change"),
                  (pv2c("Her price was in the neighborhood of 11.2 million, then dropped to 8.45 million."), "not said as one change"),
                  (sv2c(vsx(f2c, {"value": "8.45", "prefix": "$", "at_word": "8.45"}), ws2(LN2c), 9.0), "not one measure"))
        sg2c4 = SC.check(vsx({"value": "5", "prefix": "-", "at_word": "5"}, {"value": "3", "prefix": "-", "at_word": "3"}))
        ok(all(r_ and why_ in r_ for r_, why_ in bad2c4) and not sg2c4["ok"] and "never signed" in " ".join(sg2c4["why"]),
           f"   said (R2c-4): never a ladder ('starts at ... goes up to'), a range ('depending on the trim'), an idiom ('stem to "
           f"stern'), 'The reef extended from', a model's number with a unit, 'in the neighborhood of', one side scaled; a prefix "
           f"never signed ({[r_ for r_, _ in bad2c4]}, {sg2c4['why'][:1]})")
        lg2c = vsx({"value": "40", "suffix": " FT", "at_word": "40"}, {"value": "46", "suffix": " FT", "at_word": "46"})
        hp2c = vsx({"value": "800", "suffix": " HP", "at_word": "800"}, {"value": "1200", "suffix": " HP", "at_word": "1,200"})
        good2c4 = (sv2c(lg2c, ws2("The yard lengthened her from 40 feet to 46 feet."), 9.0),
                   sv2c(hp2c, ws2("Her engine went from 800 hp to 1,200 horsepower."), 9.0),
                   sv2c(lg2c, ws2("She was lengthened from 40 ft. to 46 ft. in the refit."), 9.0))
        ok(good2c4 == ("",) * len(good2c4),
           f"   said (R2c-4): honest - 'lengthened her from', 'hp' and 'horsepower' one unit, 'ft.' ends no sentence ({good2c4})")
        # (R2c-5, the re-review's lists) never two things compared ("X versus Y"), a present-tense ladder, "as high as", a word
        # side's extent or the same words twice, an infinitive (a request), two signs, "per hour" against "per day"; a side's at_word
        # on the pair's own words
        n4c = vsx({"value": "4", "prefix": "$", "suffix": "M", "at_word": "4"}, {"value": "2", "prefix": "$", "suffix": "M", "at_word": "2"})
        km2c = vsx({"text": "KEEL", "at_word": "keel"}, {"text": "MASTHEAD", "at_word": "masthead"})
        yy2c = vsx({"text": "YEAR", "at_word": "year"}, {"text": "YEAR", "at_word": "year"})
        pc2c = vsx({"value": "50", "suffix": "%", "at_word": "50"}, {"value": "40", "at_word": "40"})
        gp2c = vsx({"value": "12", "suffix": " GAL", "at_word": "12"}, {"value": "8", "suffix": " GAL", "at_word": "8"})
        bad2c5 = ((sv2c(n4c, ws2("A new one costs 4 million versus 2 million for a used one."), 9.0), "two things compared"),
                  (sv2c(up2c, ws2("A new one is 8.45 million and goes up to 11.2 million for a bigger model."), 9.0),
                   "not said as one change"),
                  (pv2c("Prices were as high as 11.2 million, then dropped to 8.45 million."), "not said as one change"),
                  (sv2c(km2c, ws2("She was refitted from keel to masthead."), 9.0), "not said as one change"),
                  (sv2c(yy2c, ws2("Her name changed from year to year."), 9.0), "the same words"),
                  (pv2c("The broker pushed her to cut her price from 11.2 million to 8.45 million."), "not said as one change"),
                  (sv2c(pc2c, ws2("Her share dropped from 50 percent to 40 percent."), 9.0), "not one measure"),
                  (sv2c(gp2c, ws2("She burned 12 gallons per hour, then dropped to 8 gallons per day."), 9.0), "two measures said"),
                  (pv2c("She was listed at 11.2 million in 2019. Her price dropped from 11.2 million to 8.45 million."),
                   "not said with its own words"))
        ok(all(r_ and why_ in r_ for r_, why_ in bad2c5),
           f"   said (R2c-5): never 'X versus Y' (two things compared), 'is X and goes up to Y', 'as high as X', 'refitted from keel "
           f"to masthead', 'from year to year', 'pushed her to cut', '50%' to '40', 'per hour' against 'per day'; a side's at_word on "
           f"the pair's own words ({[r_ for r_, _ in bad2c5]})")
        good2c5 = (sv2c(vsx({"value": "11.2", "prefix": "US$", "suffix": "M", "at_word": "11.2"}, VN["items"][1]), ws2(LN2c), 9.0),
                   sv2c(VT, ws2("She was converted from diesel to electric in the refit."), 9.0))
        ok(good2c5 == ("",) * len(good2c5),
           f"   said (R2c-5): honest - 'US$' and '$' one currency, 'converted from' ({good2c5})")
        # (R2c-6, the re-review's lists) a change said in the past only - never a present-tense ladder, in either shape; a ladder
        # said in the past still meets the range words
        fb2c = vsx({"value": "8", "suffix": " GPH", "at_word": "8"}, {"value": "14", "suffix": " GPH", "at_word": "14"})
        bad2c6 = ((sv2c(fb2c, ws2("Fuel burn climbs from 8 gallons per hour to 14 gallons per hour as you speed up."), 9.0),
                   "said in the present"),
                  (sv2c(up2c, ws2("A base boat is 8.45 million, then goes up to 11.2 million for the long-range version."), 9.0),
                   "not said as one change"),
                  (pv2c("Her price was 11.2 million, then drops to 8.45 million."), "not said as one change"),
                  (sv2c(up2c, ws2("Her price was 8.45 million, then climbed to 11.2 million depending on the options."), 9.0),
                   "a range or a route"))
        ok(all(r_ and why_ in r_ for r_, why_ in bad2c6) and not SC.tags("In 2012 the yard raised money to build 3 boats.").count(
            "versus"),
           f"   said (R2c-6): never a present ('climbs from ... as you speed up', 'then goes up to', 'then drops to'); a past "
           f"ladder meets the range words ('depending on the options'); no tag on 'raised money to build 3' "
           f"({[r_ for r_, _ in bad2c6]})")
        good2c6 = (sv2c(fb2c, ws2("Fuel burn climbed from 8 gallons per hour to 14 gallons per hour after the refit."), 9.0),)
        ok(good2c6 == ("",), f"   said (R2c-6): honest - 'climbed from ... after the refit' ({good2c6})")
        # (R2c-7, the re-review's small fixes) a present passive is a present; a past ladder's size words are a range
        hp2c7 = vsx({"value": "400", "suffix": " HP", "at_word": "400"}, {"value": "600", "suffix": " HP", "at_word": "600"})
        in2c7 = vsx({"value": "3", "prefix": "$", "suffix": "K", "at_word": "3"}, {"value": "9", "prefix": "$", "suffix": "K", "at_word": "9"})
        bad2c7 = ((sv2c(hp2c7, ws2("The engines are upgraded from 400 horsepower to 600 horsepower on the Pro model."), 9.0),
                   "not said as one change"),
                  (sv2c(up2c, ws2("The base boat was 8.45 million and is raised to 11.2 million for the long-range tanks."), 9.0),
                   "not said as one change"),
                  (sv2c(in2c7, ws2("Insurance climbed from 3 thousand dollars to 9 thousand dollars for bigger boats."), 9.0),
                   "a range or a route"))
        ok(all(r_ and why_ in r_ for r_, why_ in bad2c7) and "versus" in SC.tags("Her price was 11.2 million, then dropped to just $8.45 million."),
           f"   said (R2c-7): never a present passive ('are upgraded from', 'is raised to'), never a past ladder ('for bigger "
           f"boats'); the tag reads 'dropped to just $8.45' ({[r_ for r_, _ in bad2c7]})")
        # drawn: two measured sides, one size, inside the camera's box and under the title, never over each other, the arrow between
        rs2c = re.compile(r'<div class="rdz-el rdz-e(\d+) rdz-side"[^>]*><div class="rdz-disp" style="position:absolute;left:(-?\d+)px;'
                          r'top:(-?\d+)px;width:(\d+)px;font-size:(\d+)px;')
        ra2c = re.compile(r'<i class="rdz-vsh" style="position:absolute;left:(-?\d+)px;top:(-?\d+)px;width:(\d+)px;')
        VL2c = dict(SC.QA_VERSUS["vs_long"])
        geo2c, err2c, n2c = [], [], 0
        for sc_ in (VN, VT, VL2c):
            for ent in ("rise", "wipe", "pop"):
                for prof, cam in (("lite", "still"), ("full", "push"), ("full", "pan"), ("full", "tilt")):
                    fm_ = {"layout": "split", "entrance": ent, "camera": cam, "backdrop": "footage", "dim": 0.4, "profile": prof}
                    try:
                        c_, _ = page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form=fm_, times=[1.4, 2.9], **sc_))
                    except SC.SceneError as e:
                        err2c.append(f"{ent}/{cam}: {e.plain}")
                        continue
                    n2c += 1
                    h_, j_ = "".join(c_.els), "".join(c_.js)
                    sd_ = [(int(k_), int(l_), int(t_), int(w_), int(f_)) for k_, l_, t_, w_, f_ in rs2c.findall(h_)]
                    ar_ = ra2c.findall(h_)
                    x0, y0, x1, y1 = DG.box(cam)
                    bad_ = (len(sd_) != 2 or len(ar_) != 1 or (c_._times_used or {}).get("of") != 2 or len({f for *_, f in sd_}) != 1
                            or any(l_ < x0 - 1 or l_ + w_ > x1 + 1 or t_ < y0 - 1 for _, l_, t_, w_, _ in sd_)
                            or not (sd_[0][1] + sd_[0][3] <= int(ar_[0][0]) and int(ar_[0][0]) + int(ar_[0][2]) <= sd_[1][1])
                            or "toLocaleString" in j_ or "{v:0}" in j_ or j_.count("tl.fromTo(") > SC.MAX_TWEENS)
                    if bad_:
                        geo2c.append(f"{ent}/{cam}: {sd_} {ar_}")
        ok(not err2c and not geo2c and n2c == 3 * 3 * 4,
           f"   drawn ({n2c} versus scenes: numbers / words / the widest x 3 entrances x 4 cameras): two sides of one size, inside the "
           f"camera's box, the arrow in the lane between them, never a count-up ({err2c[:2]}, {geo2c[:2]})")
        from studio import vlang as VL2
        VL2.use("fr")
        try:
            fr2c = "".join(page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form={"entrance": "rise"}, times=[1.4, 2.9], **VN))[0].els)
        finally:
            VL2.use(None)
        lw2c = []
        for sc_ in (vsx({"text": "W" * 14, "at_word": "w" * 14}, t2c), vsx({"text": "東京", "at_word": "東京"}, t2c)):
            try:
                page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form={"entrance": "rise"}, **sc_))
                lw2c.append("drawn")
            except SC.SceneError as e:
                lw2c.append(e.plain)
        fit2c = (SC._fits(dict(VN, form={"entrance": "rise"}), 6.0), SC._fits(dict(VN, form={"entrance": "rise"}), 1.0))
        ok("11,2" in fr2c and "too long for its place" in lw2c[0] and "does not draw" in lw2c[1] and fit2c[0] == ""
           and "too short" in fit2c[1],
           f"   a side's number in the page's language (11,2 on a French page); too wide for its half or a letter its face lacks: "
           f"refused; the plan's own draw keeps one that fits, drops one whose shot is too short ({lw2c}, {fit2c})")
        rnd2c, oth2c = random.Random(23), []
        P2c = [None, True, 1, -1, 1e308, float("nan"), "", "x", "<", "</script>", " ", "a" * 500, [], {}, [1, 2], {"a": 1}, "11.2",
               "\u202e", "{", "`", "\\", 10 ** 400, "W" * 14, "DIESEL", "8.45", "- -", "from", "to"]
        for i in range(600):
            its_ = [{k: rnd2c.choice(P2c) for k in rnd2c.sample(["kind", "value", "text", "prefix", "suffix", "label", "at_word", "evil",
                                                                 "arrow", "shown", "fs"], rnd2c.randint(0, 6))}
                    for _ in range(rnd2c.randint(0, 4))]
            for q_, it_ in enumerate(its_):
                if rnd2c.random() < 0.8:
                    it_["kind"] = ("from", "to")[q_ % 2]
            spec_ = {"v": 1, "beat": rnd2c.choice(["versus", "versus", "list", None]), "items": its_}
            try:
                page(lambda c: SC.reaper_scene(c, 0.0, rnd2c.choice([0.5, 3.0, 8.0, float("inf")]),
                                               form=rnd2c.choice([None, {}, {"layout": "band"}, {"entrance": "count", "camera": "tilt",
                                                                                                 "profile": "full"}]),
                                               times=rnd2c.choice([None, [1.0, 2.0], [float("nan")] * 2, "x"]), **spec_))
            except SC.SceneError:
                pass
            except Exception as e:                       # noqa: BLE001
                oth2c.append(f"{type(e).__name__}: {e}"[:120])
        ok(not oth2c, f"   600 hostile versus specs: nothing but SceneError ({len(oth2c)} others: {oth2c[:3]})")
        qc2c = SC.qa_versus_cases()
        sh2c = SC.shape(VN, SC.form("abc", 3, VN, lite=True))
        ok({(f, fm["entrance"]) for f, fm in qc2c} == {(f, e) for f in SC.QA_VERSUS for e in ("rise", "wipe", "pop")}
           and {fm["camera"] for _, fm in qc2c} == set(SC.FORMS["camera"]) and {fm["backdrop"] for _, fm in qc2c} == set(SC.FORMS["backdrop"])
           and all(fm["camera"] == "still" for _, fm in qc2c if fm["profile"] == "lite") and all(fm["layout"] == "split" for _, fm in qc2c)
           and sh2c.startswith("versus|from+to|split|") and SC._shape_ok(sh2c)
           and SC.check_form({"layout": "band", "entrance": "count"}, VN)["layout"] == "split",
           f"   the seek QA's versus cases cover each fixture with each entrance, every camera, backdrop, profile; its form side by "
           f"side; the ledger's shape knows it ({sh2c})")
    finally:
        SC.VERSUS_ON = keep2c
    os.environ["YTA_REAPER_VERSUS"] = "1"
    try:
        env2c = (SC.versus_on(), SC.check(VN)["ok"])
    finally:
        os.environ.pop("YTA_REAPER_VERSUS", None)
    again2c = (SC.versus_on(), snap2a() == off2a)
    if env2c_keep is not None:
        os.environ["YTA_REAPER_VERSUS"] = env2c_keep
    ok(env2c == (True, True) and again2c == (False, True),
       "   the tester's switch (YTA_REAPER_VERSUS=1) turns it on; off again: everything as before")
    # (RI3 R2d) the explain beat - off: as before (main's bytes); on (EXPLAIN_ON): nodes / figures at their own places, up to 2
    # arrows between them (6 items in all) - each listed between its two items, on a word said between them; its arrows ONE
    # relation said as a fact
    exx = lambda *its_, **kw: dict(type="reaper_scene", v=1, beat="explain", items=[dict(it_) for it_ in its_], **kw)   # noqa: E731
    nd2d = lambda t_, x_, y_, a_=None: {"kind": "node", "text": t_, "x": x_, "y": y_, "at_word": a_ or t_.split()[-1].lower()}   # noqa: E731
    ar2d = lambda f_, t_, a_: {"kind": "arrow", "from": f_, "to": t_, "at_word": a_}   # noqa: E731
    XC = exx(nd2d("ENGINE", 0.15, 0.5), ar2d(1, 3, "drives"), nd2d("GEARBOX", 0.5, 0.5), ar2d(3, 5, "turns"),
             nd2d("PROPELLER", 0.85, 0.5), title="HOW SHE MOVES")
    LN2d = "The engine drives the gearbox, which turns the propeller."
    env2d_keep = os.environ.pop("YTA_REAPER_EXPLAIN", None)   # (a tester's switch is never inherited here - restored after)
    off2d = snap2a()
    ck2d = SC.check(XC)
    ok(SC.EXPLAIN_ON is False and off2d == off2a and not ck2d["ok"] and ck2d["why"][0].startswith("beat 'explain'")
       and "kind 'node'" in ck2d["why"][1] and "explain" not in SC.tags(LN2d),
       f"(RI3 R2d) off (EXPLAIN_ON False): an explain scene is refused - its beat, its kinds -; the planner's text, the tags and the "
       f"other beats as main's ({ck2d['why'][:2]})")
    keep2d = SC.EXPLAIN_ON
    SC.EXPLAIN_ON = True
    try:
        on2d = snap2a()
        ok(on2d[0].startswith(off_text) and on2d[0][len(off_text):].startswith("EXPLAIN:") and '"beat": "explain"' in on2d[0]
           and "explain" in SC.tags(LN2d) and "explain" not in SC.tags("The engine is big and the propeller is small.")
           and on2d[1:] == off2a[1:],
           "   on: the planner's text gains the explain part after the rest (its example checked), [explain] on a relation said "
           "('drives'); every other beat as off")
        r2d = SC.check(XC)
        ex2d = SC.check(json.loads(json.dumps(SC.EXPLAIN_EXAMPLE[0])))
        ok(r2d["ok"] and ex2d["ok"] and SC.check(r2d["scene"]) == dict(r2d, dropped=[]),
           f"   on: a chain of three with two arrows passes, the same checked twice; its example passes ({r2d['why']}, {ex2d['why']})")
        N1, N2, N3 = nd2d("ENGINE", 0.15, 0.5), nd2d("GEARBOX", 0.5, 0.5), nd2d("PROPELLER", 0.85, 0.5)
        bad2d = (SC.check(exx(N1)), SC.check(exx(N1, ar2d(1, 4, "drives"), ar2d(1, 4, "a"), N2)),
                 SC.check(exx(N1, N2, ar2d(1, 2, "drives"))), SC.check(exx(N1, ar2d(1, 3, "drives"), ar2d(1, 4, "x"), N2)),
                 SC.check(exx(dict(N1, x=0.95), N2)), SC.check(exx(dict(N1, x="0.5"), N2)), SC.check(exx(N1, ar2d(True, 3, "a"), N2)),
                 SC.check(exx(nd2d("1234", 0.2, 0.5, "1234"), N2)), SC.check(exx(dict(N1, at_word="motor"), N2)),
                 SC.check(exx({"kind": "figure", "value": "-5", "x": 0.2, "y": 0.5, "at_word": "5"}, N2)),
                 SC.check(exx(N1, ar2d(1, 3, "drives"), N2, ar2d(3, 5, "turns"), N3, ar2d(1, 5, "x"))))
        w2d = [" ".join(b["why"]) for b in bad2d]
        ok([b["ok"] for b in bad2d] == [False] * 11 and "2 nodes / figures at least" in w2d[0] and "same two items" in w2d[1]
           and "listed between" in w2d[2] and "joins two nodes" in w2d[3] and "0.15-0.85" in w2d[4] and "0.15-0.85" in w2d[5]
           and "item number" in w2d[6] and "no word" in w2d[7] and "own node" in w2d[8] and "never signed" in w2d[9]
           and "2 arrows at most" in w2d[10],
           f"   refused: one item; two arrows over the same two; an arrow not between its items; an arrow to an arrow; a place off "
           f"0.15-0.85, a place as text; an item number that is no number; a node of digits only; an at_word of no word of its "
           f"node; a signed figure; three arrows ({w2d})")
        big2d = []                                   # (R2d-2, the review's MUST: a place of 10**400, inf or nan - refused, never raised)
        for v_ in (10 ** 400, -10 ** 400, float("inf"), float("nan"), 1e308):
            for k_ in ("x", "y"):
                try:
                    big2d.append(SC.check(exx(dict(N1, **{k_: v_}), N2))["ok"])
                except Exception as e:                   # noqa: BLE001
                    big2d.append(f"{type(e).__name__}")
        ok(big2d == [False] * 10, f"   (R2d-2) check() itself: a place of 10**400 / inf / nan / 1e308 refused, never raised ({big2d})")
        sv2d = lambda sc_, s_, t1=9.0: SC.said(SC.check(sc_)["scene"], ws2(s_), 0.0, t1)   # noqa: E731
        FT2d = exx(nd2d("TANK", 0.2, 0.5), ar2d(1, 3, "to"), nd2d("ENGINE", 0.8, 0.5))
        FG2d = exx(nd2d("ENGINE", 0.25, 0.5), ar2d(1, 3, "makes"),
                   {"kind": "figure", "value": "800", "suffix": " HP", "x": 0.75, "y": 0.5, "at_word": "800"})
        good2d = (sv2d(XC, LN2d), sv2d(FT2d, "Fuel flows from the tank to the engine."),
                  sv2d(FT2d, "Fuel is pumped from the tank to the engine."), sv2d(FG2d, "The engine makes 800 horsepower."),
                  sv2d(XC, "The engine drives the gearbox and the gearbox turns the propeller."))
        ok(good2d == ("",) * len(good2d),
           f"   said: honest - 'drives the gearbox, which turns', 'flows / is pumped from the tank to the engine', 'makes 800 "
           f"horsepower', 'and the gearbox turns' ({good2d})")
        AN2d = exx(N1, ar2d(1, 3, "and"), N2, ar2d(3, 5, "and"), N3)        # (each arrow on a word its line says between its
        XD2d = exx(N1, ar2d(1, 3, "drive"), N2, ar2d(3, 5, "turns"), N3)    #  items - the rule under test, never a word unsaid)
        XB2d = exx(N1, ar2d(1, 3, "big"), N2, ar2d(3, 5, "turns"), N3)
        bad2dp = ((sv2d(AN2d, "The engine and the gearbox and the propeller."), "not said as one relation"),
                  (sv2d(XD2d, "The engine does not drive the gearbox, which turns the propeller."), "not said as one relation"),
                  (sv2d(XC, "Some say the engine drives the gearbox, which turns the propeller."), "a doubt"),
                  (sv2d(XD2d, "The engine could drive the gearbox, which turns the propeller."), "not said as one relation"),
                  (sv2d(FT2d, "She sailed from the tank to the engine."), "not said as one relation"),
                  (sv2d(FT2d, "From the tank to the engine."), "a route or a range"),
                  (sv2d(XB2d, "The engine is big. The gearbox turns the propeller."), "not said as one relation"),
                  (sv2d(XC, "The propeller is turned by the gearbox, which the engine drives."), "before its scene comes on"),
                  (sv2d(exx(N1, ar2d(1, 3, "engine"), N2), "The engine drives the gearbox."), "order they are said"))
        ok(all(r_ and why_ in r_ for r_, why_ in bad2dp),
           f"   said: never three things side by side, a NOT, a doubt, a modal, a route with no relation ('sailed from'), 'from X to Y' "
           f"with no verb, two sentences, a passive said before its scene, an arrow's at_word off its gap ({[r_ for r_, _ in bad2dp]})")
        # (R2d-2, the review: a route, a range, a push to a place, a passive that turns the arrow, a part of another thing - never
        # a relation; a flow's passive and a plural's bare verb are)
        x2 = lambda a1, w_, a2, f1=None, f2=None: exx(f1 or nd2d(a1, 0.2, 0.5), ar2d(1, 3, w_), f2 or nd2d(a2, 0.8, 0.5))   # noqa: E731
        fg2 = lambda v_, x_: {"kind": "figure", "value": v_, "prefix": "$", "suffix": "M", "x": x_, "y": 0.5, "at_word": v_}   # noqa: E731
        bad2d2 = ((sv2d(x2("GEARBOX", "driven", "ENGINE"), "The gearbox is driven by the engine."), "not said as one relation"),
                  (sv2d(x2("BATTERY", "charged", "GENERATOR"), "The battery is charged by the generator."), "not said as one relation"),
                  (sv2d(x2("PROPELLER", "through", "GEARBOX"), "The propeller is driven through the gearbox."),
                   "not said as one relation"),
                  (sv2d(x2("LAKE", "to", "SEA"), "The canal runs from the lake to the sea."), "a route or a range"),
                  (sv2d(x2("", "to", "", fg2("11.2", 0.25), fg2("8.45", 0.75)), "Her price went from 11.2 million to 8.45 million."),
                   "a route or a range"),
                  (sv2d(x2("STORM", "drove", "ROCKS"), "The storm drove her onto the rocks."), "not said as one relation"),
                  (sv2d(x2("YACHT", "ran", "REEF"), "The yacht ran into the reef."), "not said as one relation"),
                  (sv2d(x2("GENERATOR", "moved", "ENGINE"), "The generator was moved closer to the engine."), "not said as one relation"),
                  (sv2d(x2("ENGINE", "feeds", "INJECTORS"), "The fuel pump on the engine feeds the injectors."),
                   "a part of another thing"),
                  (sv2d(x2("ENGINE", "drives", "GEARBOX"), "The engine drives the gearbox oil pump."), "a part of another thing"),
                  (sv2d(x2("ENGINE", "control", "UNIT"), "The engine control unit failed."), "not said as one relation"))
        ok(all(r_ and why_ in r_ for r_, why_ in bad2d2),
           f"   (R2d-2) never a passive that turns the arrow ('is driven by', 'is charged by', 'is driven through'), a route or a "
           f"range ('runs from the lake to the sea', 'went from 11.2 million to 8.45 million'), a push to a place ('drove her onto "
           f"the rocks', 'ran into the reef', 'was moved closer to'), a part of another thing ('the fuel pump on the engine', 'the "
           f"gearbox oil pump'), a noun's bare verb ('the engine control unit') ({[r_ for r_, _ in bad2d2]})")
        good2d2 = (sv2d(x2("ENGINES", "drive", "PROPELLERS"), "The engines drive the propellers."),
                   sv2d(x2("FUEL", "fed", "ENGINE"), "Fuel is fed to the engine."),
                   sv2d(x2("ENGINE", "connected", "GEARBOX"), "The engine is connected to the gearbox."),
                   sv2d(x2("TANK", "feeds", "ENGINE"), "The tank feeds fuel to the engine, which drives the shaft."))
        ok(good2d2 == ("",) * len(good2d2),
           f"   (R2d-2) honest: 'The engines drive', 'Fuel is fed to', 'is connected to', 'feeds fuel to the engine, which' ({good2d2})")
        # (R2d-3, the re-review: a flow only of what it carries and never between names; a flow's passive only of the thing that
        # flows; an "and" only of its clause's subject; a link or a charge never of a person or a case; a phrasal verb's particle)
        bad2d3 = ((sv2d(x2("NEWPORT", "to", "FORT LAUDERDALE"), "The yacht was delivered from Newport to Fort Lauderdale."),
                   "a route or a range"),
                  (sv2d(x2("MIAMI", "to", "NASSAU"), "The ferry carries passengers from Miami to Nassau."), "a route or a range"),
                  (sv2d(x2("YACHT", "delivered", "BUYER"), "The yacht was delivered to the buyer."), "not said as one relation"),
                  (sv2d(x2("TANKER", "fuel", "ROTTERDAM"), "The tanker carried fuel to Rotterdam."), "a route or a range"),
                  (sv2d(x2("BOAT", "controlled", "COMPANY"), "The owner sold the boat and controlled the company."),
                   "a relation of another thing"),
                  (sv2d(x2("OWNER", "connected", "CARTEL"), "The owner was connected to the cartel."), "a relation of another thing"),
                  (sv2d(x2("CAPTAIN", "turned", "BOAT"), "The captain turned the boat around."), "a part of another thing"))
        ok(all(r_ and why_ in r_ for r_, why_ in bad2d3),
           f"   (R2d-3) never a delivery or a ferry route ('delivered from Newport to Fort Lauderdale', 'carries passengers from Miami "
           f"to Nassau'), a thing moved to a place ('was delivered to the buyer', 'carried fuel to Rotterdam'), another thing's "
           f"relation ('sold the boat and controlled the company', 'connected to the cartel'), a phrasal verb ('turned the boat "
           f"around') ({[r_ for r_, _ in bad2d3]})")
        good2d3 = (sv2d(x2("TANK", "to", "ENGINE"), "The pump sends water from the tank to the engine."),
                   sv2d(x2("SUMP", "to", "BEARINGS"), "Oil flows from the sump to the bearings."),
                   sv2d(x2("ENGINE", "drives", "PROPELLER"), "The engine drives the propeller through a gearbox."))
        bad2d4 = ((sv2d(x2("YACHT", "transferred", "OWNER"), "The yacht transferred to the new owner in 2019."),
                   "not said as one relation"),
                  (sv2d(x2("DIESEL TRAWLER", "delivered", "BUYER"), "The diesel trawler was delivered to the buyer."),
                   "not said as one relation"),
                  (sv2d(x2("SCENE", "to", "HOSPITAL"), "An air ambulance delivered the patient from the scene to the hospital."),
                   "a route or a range"),
                  (sv2d(x2("DEPOSIT", "wired", "SELLER"), "The deposit was wired to the seller."), "not said as one relation"),
                  (sv2d(x2("CRASH", "connected", "LEAK"), "The crash was connected to the leak."), "a relation of another thing"),
                  (sv2d(x2("TANKER", "fuel", "HARBOR"), "The tanker delivered fuel to the harbor."), "a route or a range"),
                  (sv2d(x2("STORM", "drove", "YACHT"), "The storm drove the yacht to the rocks."), "a part of another thing"))
        ok(all(r_ and why_ in r_ for r_, why_ in bad2d4),
           f"   (R2d-4) never 'transferred to the new owner', a modifier's flow ('The diesel trawler was delivered to'), a subject's "
           f"carried word ('An air ambulance delivered ... from the scene to the hospital'), 'wired to the seller', an event linked, "
           f"a flow to a place, a push to a place ({[r_ for r_, _ in bad2d4]})")
        ok(good2d3 == ("",) * len(good2d3),
           f"   (R2d-3) honest: 'sends water from the tank to the engine', 'Oil flows from the sump to', 'drives the propeller "
           f"through a gearbox' ({good2d3})")
        # drawn: each item measured, inside the camera's box under the title, never over another; each arrow between its two
        # items' boxes, never across a third item, never across the other arrow
        rx2d = re.compile(r'<div class="rdz-el rdz-e(\d+) rdz-xitem"')
        rl2d = re.compile(r'class="rdz-xrot" style="position:absolute;left:(-?[\d.]+)px;top:(-?[\d.]+)px;')
        geo2d, err2d, n2d = [], [], 0
        for sc_ in (XC, dict(SC.QA_EXPLAIN["ex_fig"]), dict(SC.QA_EXPLAIN["ex_six"]), dict(SC.QA_EXPLAIN["ex_diag"])):
            for ent in ("rise", "wipe", "pop"):
                for prof, cam in (("lite", "still"), ("full", "push"), ("full", "pan"), ("full", "tilt")):
                    fm_ = {"layout": "centre", "entrance": ent, "camera": cam, "backdrop": "footage", "dim": 0.4, "profile": prof}
                    try:
                        c_, _ = page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form=fm_,
                                                               times=[round(1.2 + 0.5 * j, 2) for j in range(len(sc_["items"]))],
                                                               **sc_))
                    except SC.SceneError as e:
                        err2d.append(f"{ent}/{cam}: {e.plain}")
                        continue
                    n2d += 1
                    h_, j_ = "".join(c_.els), "".join(c_.js)
                    nit = sum(it_["kind"] != "arrow" for it_ in sc_["items"])
                    nar = sum(it_["kind"] == "arrow" for it_ in sc_["items"])
                    x0, y0, x1, y1 = DG.box(cam)
                    st_ = rl2d.findall(h_)
                    bad_ = (len(rx2d.findall(h_)) != nit or h_.count("rdz-xarrow") != nar or len(st_) != nar
                            or (c_._times_used or {}).get("of") != len(sc_["items"])
                            or any(not (x0 - 1 <= float(a_) <= x1 + 1 and y0 - 1 <= float(b_) <= y1 + 1) for a_, b_ in st_)
                            or "toLocaleString" in j_ or "{v:0}" in j_ or j_.count("tl.fromTo(") > SC.MAX_TWEENS)
                    if bad_:
                        geo2d.append(f"{ent}/{cam}: {rx2d.findall(h_)} {st_}")
        ok(not err2d and not geo2d and n2d == 4 * 3 * 4,
           f"   drawn ({n2d} explain scenes: a chain / a figure / six items / a hub x 3 entrances x 4 cameras): every item and arrow drawn, "
           f"each arrow's start inside the camera's box, never a count-up ({err2d[:2]}, {geo2d[:2]})")
        lw2d = []
        for sc_ in (exx(N1, ar2d(1, 4, "drives"), N2, N3),                       # (its arrow across the gearbox)
                    exx(nd2d("ENGINE", 0.45, 0.5), nd2d("GEARBOX", 0.52, 0.5)),  # (over each other)
                    None,                                                         # (off its place: drawn past check, below)
                    exx(nd2d("東京", 0.2, 0.5, "東京"), N3)):                     # (a letter its face lacks)
            try:
                if sc_ is None:                       # (R2d-2: check() keeps a place to 0.15-0.85 - the drawing's own guard)
                    page(lambda c: SC._ex_elements({"items": [nd2d("ENGINE ROOM BILGE PUMPS", 0.02, 0.5), N3]},
                                                   {"camera": "push", "entrance": "rise"}, DG.ctx_look(c)))
                else:
                    page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form={"entrance": "rise"}, **sc_))
                lw2d.append("drawn")
            except SC.SceneError as e:
                lw2d.append(e.plain)
        ok("crosses another item" in lw2d[0] and ("overlap" in lw2d[1] or "too close" in lw2d[1]) and "outside its place" in lw2d[2]
           and "does not draw" in lw2d[3],
           f"   refused when drawn: an arrow across a third item, two items over each other, an item off its place, a letter its "
           f"face lacks ({lw2d})")
        def nf2d(c):                                 # (R2d-2, the review's MUST: a node measured in the face it is drawn in)
            from studio import reapdesign as RD2d
            lk_ = dict(DG.ctx_look(c), display=RD2d.SAMPLE_LOOK["display"], faces=RD2d.SAMPLE_LOOK["faces"])
            e_ = SC._ex_elements(exx(N1, ar2d(1, 3, "drives"), N2), {"camera": "still", "entrance": "rise"}, lk_)[0]
            want_ = max(DG.text_px(lk_, x_, e_["fs"], lk_["display"], 800, 0.02, True) for x_ in e_["lines"]) + 2 * SC.EX_PAD
            return abs(e_["w"] - want_) < 0.5 and lk_["display"] != lk_["text"], (round(e_["w"], 1), round(want_, 1))
        _, nf2d_ = page(nf2d)

        def dg2d(c):                                 # (R2d-3: a turned arrow drawn where it is measured - its start, its angle)
            sc_ = SC.check(dict(SC.QA_EXPLAIN["ex_diag"]), need_type=False)["scene"]
            fm_ = {"layout": "centre", "entrance": "rise", "camera": "still", "backdrop": "plain", "dim": 0.4, "profile": "lite"}
            els_ = SC._ex_elements(sc_, fm_, DG.ctx_look(c))
            SC.reaper_scene(c, 1.0, 6.0, form=fm_, times=[round(1.2 + 0.5 * j, 2) for j in range(len(sc_["items"]))], **sc_)
            return els_
        cdg_, edg_ = page(dg2d)
        import math as m2d
        rdg_ = [tuple(float(v_) for v_ in g_) for g_ in re.findall(
            r'class="rdz-xrot" style="position:absolute;left:(-?[\d.]+)px;top:(-?[\d.]+)px;width:0;height:0;'
            r'transform:rotate\((-?[\d.]+)deg\)', "".join(cdg_.els))]
        wdg_ = [(round(e_["x0"], 1), round(e_["y0"], 1), round(m2d.degrees(m2d.atan2(e_["y1"] - e_["y0"], e_["x1"] - e_["x0"])), 2))
                for e_ in edg_ if e_ and e_["kind"] == "xarrow"]
        ldg_ = [float(v_) for v_ in re.findall(r'class="rdz-xsh rdz-xsh\d+" style="position:absolute;left:0;top:-4px;width:(-?[\d.]+)px',
                                               "".join(cdg_.els))]
        ok(len(rdg_) == 2 and rdg_ == wdg_ and all(abs(d_) > 5 for _, _, d_ in rdg_)
           and ldg_ == [round(m2d.hypot(e_["x1"] - e_["x0"], e_["y1"] - e_["y0"]) - 24, 1) for e_ in edg_ if e_ and e_["kind"] == "xarrow"],
           f"   (R2d-3 / R2d-4) the hub's two turned arrows are drawn where they are measured - start, angle, shaft ({rdg_} vs "
           f"{wdg_}; {ldg_})")
        hd2d = (SC._seg_box((0, 0, 100, 0), (80, 10, 120, 50), SC.EX_HEAD), SC._seg_box((0, 0, 100, 0), (80, 30, 120, 50), SC.EX_HEAD),
                round(SC._pt_seg(50, 10, (0, 0, 100, 0)), 3), round(SC._pt_seg(-30, 40, (0, 0, 100, 0)), 3))
        ok(nf2d_[0] and hd2d == (True, False, 10.0, 50.0),
           f"   (R2d-2) a node is measured in the display face it is drawn in (a look whose faces differ: {nf2d_[1]}); a third item "
           f"within an arrow head's half-width is crossed ({hd2d})")
        rnd2d, oth2d = random.Random(31), []
        P2d = [None, True, 1, -1, 0.5, 0.08, 0.92, 2, 1e308, float("nan"), "", "x", "<", "</script>", " ", "a" * 500, [], {}, [1, 2],
               {"a": 1}, "800", "\u202e", "{", "`", "\\", 10 ** 400, "W" * 28, "ENGINE", 3, 6, 7, 0, "node", "arrow"]
        for i in range(600):
            its_ = [{k: rnd2d.choice(P2d) for k in rnd2d.sample(["kind", "value", "text", "prefix", "suffix", "label", "at_word", "x",
                                                                 "y", "from", "to", "evil"], rnd2d.randint(0, 8))}
                    for _ in range(rnd2d.randint(0, 6))]
            for q_, it_ in enumerate(its_):
                if rnd2d.random() < 0.8:
                    it_["kind"] = ("node", "arrow", "figure")[q_ % 3]
            spec_ = {"v": 1, "beat": rnd2d.choice(["explain", "explain", "versus", None]), "items": its_}
            try:                                     # (R2d-2: check() and said() themselves - never only reaper_scene's catch-all)
                ck_ = SC.check(json.loads(json.dumps(spec_, default=str)) if i % 2 else spec_)
                if ck_["ok"]:
                    SC.said(ck_["scene"], ws2("The engine drives the gearbox, which turns the propeller."), 0.0, 9.0)
            except Exception as e:                       # noqa: BLE001
                oth2d.append(f"check/said {type(e).__name__}: {e}"[:120])
            try:
                page(lambda c: SC.reaper_scene(c, 0.0, rnd2d.choice([0.5, 3.0, 8.0, float("inf")]),
                                               form=rnd2d.choice([None, {}, {"layout": "band"}, {"entrance": "count", "camera": "tilt",
                                                                                                 "profile": "full"}]),
                                               times=rnd2d.choice([None, [1.0, 2.0, 3.0], [float("nan")] * 3, "x"]), **spec_))
            except SC.SceneError:
                pass
            except Exception as e:                       # noqa: BLE001
                oth2d.append(f"{type(e).__name__}: {e}"[:120])
        ok(not oth2d, f"   600 hostile explain specs: check() and said() return, the scene nothing but SceneError ({len(oth2d)} "
                      f"others: {oth2d[:3]})")
        qc2d = SC.qa_explain_cases()
        sh2d = SC.shape(XC, SC.form("abc", 3, XC, lite=True))
        ok({(f, fm["entrance"]) for f, fm in qc2d} == {(f, e) for f in SC.QA_EXPLAIN for e in ("rise", "wipe", "pop")}
           and {fm["camera"] for _, fm in qc2d} == set(SC.FORMS["camera"]) and {fm["backdrop"] for _, fm in qc2d} == set(SC.FORMS["backdrop"])
           and all(fm["camera"] == "still" for _, fm in qc2d if fm["profile"] == "lite") and all(fm["layout"] == "centre" for _, fm in qc2d)
           and sh2d.startswith("explain|node+arrow+node+arrow+node|centre|") and SC._shape_ok(sh2d)
           and SC.check_form({"layout": "band", "entrance": "count"}, XC)["layout"] == "centre",
           f"   the seek QA's explain cases cover each fixture with each entrance, every camera, backdrop, profile; its form centred; "
           f"the ledger's shape knows it ({sh2d})")
    finally:
        SC.EXPLAIN_ON = keep2d
    os.environ["YTA_REAPER_EXPLAIN"] = "1"
    try:
        env2d = (SC.explain_on(), SC.check(XC)["ok"])
    finally:
        os.environ.pop("YTA_REAPER_EXPLAIN", None)
    again2d = (SC.explain_on(), snap2a() == off2a)
    if env2d_keep is not None:
        os.environ["YTA_REAPER_EXPLAIN"] = env2d_keep
    ok(env2d == (True, True) and again2d == (False, True),
       f"   YTA_REAPER_EXPLAIN=1 turns it on for a tester; off again, everything as main's ({env2d}, {again2d})")
    # (RI3 R2f/R2g) Text FX - the scenes' titles and rows in a textfx preset's own letters. R2f-3: draw_layer's title hook
    # title_fx(D, at) -> the title's markup, under a 0.15 s veil (the hook queues its preset itself); no hook / None: byte for byte
    els2f3 = [dict(kind="stat", value=5, x=0.3, y=0.6, label="A"), dict(kind="stat", value=6, x=0.7, y=0.6, label="B")]
    calls2f3 = []

    def dl2f3(title="THE PRICE DROP", **kw):         # (R2f-3: one fresh page's els + js - a keyword draw_layer does not take is a
        try:                                         #  failed check here, never a crash)
            c_, _ = page(lambda c: DG.draw_layer(c, 1.0, 6.0, [dict(e_) for e_ in els2f3], title=title, times=[1.5, 3.0], **kw))
        except TypeError as e:
            return f"TypeError: {e}", ""
        return "".join(c_.els), "".join(c_.js)

    def hk2f3(ret, js=""):                           # (a title hook: notes what it is given, queues its own script, returns ret)
        def hook(D, at):
            calls2f3.append((D.eid, round(at, 6)))
            if js:
                D.js.append(js)
            return ret
        return hook
    b2f3 = dl2f3()
    same2f3 = [dl2f3(title_fx=None), dl2f3(title_fx=hk2f3(None)), dl2f3(title_fx="ks34")]
    ok(b2f3[1] and all(s_ == b2f3 for s_ in same2f3) and len(calls2f3) == 1 and calls2f3[0][1] == 1.1
       and f'<div id="{calls2f3[0][0]}" class="clip tpl ' in b2f3[0],
       f"(RI3 R2f-3) draw_layer: title_fx=None, a hook returning None, a title_fx that is no function - the page's els + js are "
       f"the bytes of no keyword at all; the hook is given the layer's own D and t0 + 0.1 ({calls2f3})")
    veil2f3 = '.rdz-ti",{opacity:0},{opacity:1,duration:0.150,ease:"none"},1.100);'
    rise2f3 = '.rdz-ti",{opacity:0,y:-18},{opacity:1,y:0,duration:0.450,ease:"power3.out"},1.100);'
    bar2f3 = '.rdz-tb",{scaleX:0},{scaleX:1,duration:0.500,ease:"expo.out"},1.250);'
    q2f3 = dl2f3(title_fx=hk2f3("<i>Q</i>", "/*R2f*/"))
    ok('<div class="rdz-title rdz-ti"><i>Q</i><b class="rdz-tb"></b></div>' in q2f3[0] and "THE PRICE DROP" not in q2f3[0]
       and q2f3[0] == b2f3[0].replace('rdz-ti">THE PRICE DROP<b', 'rdz-ti"><i>Q</i><b') and veil2f3 in q2f3[1]
       and rise2f3 not in q2f3[1] and rise2f3 in b2f3[1] and q2f3[1].count(bar2f3) == b2f3[1].count(bar2f3) == 1
       and q2f3[1].count("/*R2f*/") == 1 and q2f3[1].replace("/*R2f*/", "") == b2f3[1].replace(rise2f3, veil2f3),
       "(RI3 R2f-3) a hook returning markup: the title holds it (not its plain text) and only fades in, 0.15 s (no y -18 rise); "
       "its bar's tween kept, the hook's own script in the layer's - every other byte as before")
    n2f3 = len(calls2f3)
    t2f3 = (dl2f3(title=""), dl2f3(title="", title_fx=hk2f3("<i>Q</i>", "/*R2f*/")))
    ok(t2f3[0][1] and t2f3[1] == t2f3[0] and len(calls2f3) == n2f3 and 'class="rdz-title' not in t2f3[1][0],
       f"(RI3 R2f-3) no title: the hook is never called - the page as before ({len(calls2f3) - n2f3} calls)")
    # (RI3 R2f-4) Text FX - its switch (TFX_ON: ON since 2026-11-27, forced off at this file's top; a tester: YTA_REAPER_TFX=1), its
    # constants and unit helpers; check_form keeps a form's "tfx" only with the switch on, a preset proven for its profile and no
    # tilt camera (R2f-5 draws it)
    from studio import textfx as TF
    keep_tfx = (SC.TFX_ON, SC.TFX_SAFE, SC.TFX_LITE, SC.TFX_COST)
    env_tfx = {k_: os.environ.pop(k_, None) for k_ in ("YTA_REAPER_TFX", "YTA_REAPER_PLACE", "YTA_REAPER_LIST",
                                                       "YTA_REAPER_TIMELINE", "YTA_REAPER_VERSUS", "YTA_REAPER_EXPLAIN")}
    nof_ = lambda f_: {k_: v_ for k_, v_ in f_.items() if k_ != "tfx"}   # noqa: E731
    try:
        off_tfx = snap2a()
        gh_tfx = (_h2a.sha256(off_tfx[0].encode("utf-8")).hexdigest(),
                  _h2a.sha256(json.dumps(off_tfx[1:], sort_keys=True, default=str).encode("utf-8")).hexdigest())
        cf_tfx = [SC.check_form(dict(FM2a, layout=l_, tfx="ks34"), x) for l_ in SC.FORMS["layout"] for x in (NUM, QUO, L3)]
        ok(keep_tfx[0] is False and not SC.tfx_on() and gh_tfx == GOLD2a and "tfx" not in SC.check_form({"tfx": "ks34"}, NUM)
           and cf_tfx == [SC.check_form(dict(FM2a, layout=l_), x) for l_ in SC.FORMS["layout"] for x in (NUM, QUO, L3)],
           f"(RI3 R2f-4) Text FX off (TFX_ON False - forced at the top; it ships ON): the planner's text, tags, forms, QA cases "
           f"and checks are main's own bytes (GOLD2a); a form holding a tfx gets none back ({gh_tfx[0][:12]}, {gh_tfx[1][:12]})")
        fl_ = [({"profile": "lite", "tfx": "ks34"}, NUM), ({"profile": "lite", "camera": "tilt", "tfx": "ks34"}, NUM),
               ({"profile": "full", "camera": "push", "tfx": "ks34"}, NUM),
               ({"profile": "full", "camera": "pan", "tfx": "ks34"}, L3),
               ({"profile": "full", "camera": "still", "backdrop": "stage", "tfx": "ks34"}, QUO)]
        dr_ = [{"profile": "full", "camera": "tilt", "tfx": "ks34"}, {"profile": "lite", "tfx": "KS34"},
               {"profile": "full", "camera": "push", "tfx": "ks99"}, {"profile": "lite", "tfx": 34},
               {"profile": "full", "camera": "still", "tfx": None}, {"profile": "lite", "tfx": ["ks34"]},
               {"profile": "lite", "tfx": "ks34 "}, {"profile": "full", "camera": "pan"}]
        os.environ["YTA_REAPER_TFX"] = "0"
        sw_ = [SC.tfx_on()]
        SC.TFX_ON = True
        sw_.append(SC.tfx_on())
        SC.TFX_ON = keep_tfx[0]
        os.environ["YTA_REAPER_TFX"] = "1"
        try:
            sw_.append(SC.tfx_on())
            on_tfx = snap2a()
            kp_ = [SC.check_form(f_, x) for f_, x in fl_]
            dp_ = [SC.check_form(f_, NUM) for f_ in dr_]
            SC.TFX_SAFE = keep_tfx[1] + ("ks07",)        # (a preset proven at full only: drawn there, never at lite)
            fo_ = (SC.check_form({"profile": "lite", "tfx": "ks07"}, NUM),
                   SC.check_form({"profile": "full", "camera": "pan", "tfx": "ks07"}, NUM))
        finally:
            os.environ.pop("YTA_REAPER_TFX", None)
            SC.TFX_SAFE = keep_tfx[1]
        ok(sw_ == [False, True, True] and on_tfx[:3] + on_tfx[4:] == off_tfx[:3] + off_tfx[4:]
           and all(c_ == dict(SC.check_form(nof_(f_), x), tfx="ks34") and list(c_)[-1] == "tfx" for c_, (f_, x) in zip(kp_, fl_))
           and dp_ == [SC.check_form(nof_(f_), NUM) for f_ in dr_] and "tfx" not in fo_[0] and fo_[1].get("tfx") == "ks07",
           f"   on (TFX_ON, or a tester's YTA_REAPER_TFX=1; '0' is off): check_form keeps 'ks34' at lite and at full (still, "
           f"push, pan; any beat), its key LAST; it drops a tilt camera, 'KS34', 'ks99', 34, None, a list, 'ks34 ' and a "
           f"full-only preset at lite; with no tfx, the planner's text, tags, QA cases and checks as off ({sw_}, "
           f"{[c_.get('tfx') for c_ in dp_]})")
        tx_ok = [SC._tfx_text_ok(s_) for s_ in ("MONTRÉAL'S", "ÉTÉ", "ΩMEGA",
                                                "МОСКВА", "ÉTÉ", "THE PRICE DROP",
                                                "$11.2M - 87% ° ™", "A|B *C*")]
        tx_no = [SC._tfx_text_ok(s_) for s_ in ("مرحبا", "שלום",
                                                "नमस्ते", "日本", "ไทย",
                                                "١٩٨٤", "", "   ", None, "PORT ש", "A־B",
                                                "A‍B", "ＡBC", "DEAD ☠", "Á́B")]
        ok(tx_ok == [True] * 8 and tx_no == [False] * 15,
           f"   Text FX splits a Latin, Greek or Cyrillic text (MONTREAL'S, ETE, OMEGA, MOSKVA, a decomposed accent; digits, "
           f"punctuation, the symbols a fact uses) - never Arabic, Hebrew, Devanagari, CJK, Thai, Arabic-Indic digits, a "
           f"blank, an RTL letter or punctuation among Latin ones, a joiner, a fullwidth letter, a bad symbol, stacked marks "
           f"({tx_ok}, {tx_no})")
        e_ = SC._tfx_esc("A|B *C* & D")
        h_, raw_ = TF.split_html(e_), TF.split_html("A|B *C* & D")
        ok(e_ == "A\\|B \\*C\\* & D" and h_.count('<span class="ln">') == 1 and h_.count('<span class="ch">|</span>') == 1
           and h_.count('<span class="ch">*</span>') == 2 and h_.count("&amp;") == 1 and ' acc"' not in h_
           and raw_.count('<span class="ln">') == 2 and "wd acc" in raw_,
           "   split_html(_tfx_esc(text)): ONE line, its '|' and '*' drawn as letters (unescaped: a new line and an "
           "accent word), its '&' escaped")
        lk_t = DG.ctx_look(M.Ctx(tempfile.mkdtemp(prefix="lk_", dir=TMP)))
        cap_t, y0_t = 0.94 * (DG.W - 96), DG.box("still")[1]
        w_t = lambda s_: DG.text_px(lk_t, s_, 66, lk_t["display"], 900, 0.02, True)   # noqa: E731
        L6t = SC.QA_LIST["list6"]["title"]
        t1_, t2_ = SC._title_lines(lk_t, "THE PRICE DROP"), SC._title_lines(lk_t, L6t)
        ok(t1_ == ["THE PRICE DROP"] and len(L6t) == 40 and isinstance(t2_, list) and len(t2_) == 2 and " ".join(t2_) == L6t
           and w_t(L6t) > cap_t and all(w_t(x) <= cap_t for x in t2_) and w_t(t2_[0] + " " + t2_[1].split()[0]) > cap_t
           and SC._under_title({"title": L6t}, lk_t, y0_t) == max(y0_t, 66 + 2 * 66 * 1.05 + 22 + 28)
           and SC._under_title({"title": "THE PRICE DROP"}, lk_t, y0_t) == max(y0_t, 66 + 1 * 66 * 1.05 + 22 + 28)
           and SC._title_lines(lk_t, " THE  PRICE   DROP ") == t1_ and SC._title_lines(lk_t, "W" * 40) is None
           and SC._title_lines(lk_t, "   ") is None,
           f"   a title's lines as draw_layer draws it: 'THE PRICE DROP' one, the 40-character list6 title 2 (the greedy "
           f"break, each inside 0.94 x (W - 96); _under_title gives its 2-line top), spaces collapsed; a word wider than that: "
           f"none ({t2_})")
        SC.TFX_COST = dict(keep_tfx[3], ks39=(1, 0, 0, 0), ks40=(0, 1, 0, 1))   # (stand-ins: per letter; per word + root)
        cc_ = (SC._tfx_cost("ks34", ["THE PRICE", "DROP"]), SC._tfx_cost("ks34", ["A|B *C*"]),
               SC._tfx_cost("ks39", ["AB C", "D"]), SC._tfx_cost("ks40", ["AB C", "D"]), SC._tfx_cost("ks99", ["A"]),
               SC._tfx_cost(None, ["A"]))
        SC.TFX_COST = keep_tfx[3]
        ok(cc_ == (2, 1, 4, 4, 10 ** 6, 10 ** 6) and set(SC.TFX_LITE) <= set(SC.TFX_SAFE)
           and all(p_ in SC.TFX_COST and p_ in TF.PRESETS and not TF.PRESETS[p_]["has_out"] and not TF.PRESETS[p_]["control"]
                   for p_ in SC.TFX_SAFE)
           and SC.TFX_IN / 0.45 == 2.0 and (SC.TFX_UNITS, SC.TFX_TWEENS, SC.TFX_SLACK) == (3, 40, 1.04),
           f"   a unit's runtime tweens: ks34 one a line (2 lines: 2; an escaped bar is no line), one a letter, one a word + its "
           f"root; a preset with no known cost 10**6; TFX_LITE within TFX_SAFE, each a known preset with a cost, no OUT, no "
           f"control; each IN plays with dur 2.0 ({cc_})")
        D_ = DG._Draw(M.Ctx(tempfile.mkdtemp(prefix="pg_", dir=TMP)), "rdz9", lk_t, 1.0, 6.0, "still")
        fx_ = {"pid": "ks34", "units": 0, "cost": 0, "list": []}
        hu_ = SC._tfx_unit(D_, "rdz9xt", ["THE PRICE DROP"], "ks34", 0.4, 1.05, fx_)
        hv_ = SC._tfx_unit(D_, "rdz9x0", ["THE PRICE", "DROP"], "ks34", 9.0, 1.12, fx_)
        ul_ = [(u_["id"], u_["lines"], u_["t"], u_["end"], u_["cost"]) for u_ in fx_["list"]]
        ok(hu_ == TF.split_html("THE PRICE DROP", cls="ksfx", eid="rdz9xt", style="line-height:1.05")
           and hu_.startswith('<div class="ksfx" id="rdz9xt" style="line-height:1.05"><span class="ln">')
           and hu_.count('<span class="ch">') == 12 and not re.search(r"font|color|size", hu_)
           and hv_.count('<span class="ln">') == 2 and 'id="rdz9x0" style="line-height:1.12"' in hv_
           and D_.js == [TF.queue_js("rdz9xt", "ks34", 1.0, 2.0, {}), TF.marker_js(1.0, 0.9 + TF.MARK_PAD),
                         TF.queue_js("rdz9x0", "ks34", 6.95, 2.0, {}), TF.marker_js(6.95, 0.9 + TF.MARK_PAD)]
           and 'ksfxPlay(tl, document.getElementById("rdz9xt"), "ks34", 1.000, 2.000, {});' in D_.js[0]
           and D_.js[1] == 'tl.fromTo({a:0},{a:0},{a:1,duration:0.967,ease:"none",immediateRender:false},1.000);'
           and (fx_["units"], fx_["cost"]) == (2, 3)
           and ul_ == [("rdz9xt", ["THE PRICE DROP"], 1.0, 1.9, 1), ("rdz9x0", ["THE PRICE", "DROP"], 6.95, 7.85, 2)],
           f"   a Text FX unit: its lines split into letters under its own id with a line-height only (the drawer's face, size, "
           f"colour, tracking and case), its preset queued with dur 2.0 and a marker over its IN (0.9 s + 2 frames), its time "
           f"clamped as D.tw clamps; fx counts it ({D_.js[:2]}, {ul_})")
        rnd_t, odd_t = random.Random(7), []
        pool_t = list("AZaz09 .,'-|*&$%<>{}\\`\nÉΩМمשन日ไ١́‍‮☠"
                      "°™Ａ ") + ["\U0001F525"]
        for _ in range(300):
            s_ = "".join(rnd_t.choice(pool_t) for _ in range(rnd_t.randint(0, 40)))
            try:
                ok_, ln_, co_ = SC._tfx_text_ok(s_), SC._title_lines(lk_t, s_), SC._tfx_cost("ks34", [s_])
                one_ = TF.split_html(SC._tfx_esc(s_)) if ok_ else ""
                if not isinstance(ok_, bool) or not (ln_ is None or 1 <= len(ln_) <= 2) or not isinstance(co_, int) \
                        or (ok_ and (SC._text_bad(s_) or one_.count('<span class="ln">') != 1 or ' acc"' in one_)):
                    odd_t.append(repr(s_)[:40])
            except Exception as e:                       # noqa: BLE001
                odd_t.append(f"{type(e).__name__}: {e}"[:80])
        ok(not odd_t, f"   300 hostile texts: _tfx_text_ok a bool, _title_lines one or 2 lines or none, a cost; a text it passes "
                      f"is ONE line of letters, no accent word, nothing _text_bad refuses ({odd_t[:3]})")
    finally:
        SC.TFX_ON, SC.TFX_SAFE, SC.TFX_LITE, SC.TFX_COST = keep_tfx
        for k_, v_ in env_tfx.items():
            if v_ is not None:
                os.environ[k_] = v_
    def tfx2f5():
        """(RI3 R2f-5) Text FX drawn: reaper_scene puts its form's preset on its title - its letters, the queued preset call and
        a marker over its IN - only on a page that loads the library (ctx.libs: hf_build's, the QA's, _fits'), and asks for the
        library once the scene is drawn; off, on a page without ctx.libs or with a title it cannot take: every byte as before"""
        from studio import textfx as TF_, fastx as FX_, hf_build as HB_
        keep, env = SC.MAX_TWEENS, os.environ.pop("YTA_REAPER_TFX", None)
        FL, FR = {"profile": "lite", "tfx": "ks34"}, {"profile": "lite", "entrance": "rise", "tfx": "ks34"}
        ar = "مرحبا"   # (an Arabic word: a span a letter would break its joining)
        nof = lambda f_: {k_: v_ for k_, v_ in f_.items() if k_ != "tfx"}   # noqa: E731
        by = lambda c_: ("".join(c_.els), "".join(c_.js))   # noqa: E731
        in_run = lambda A_, f_: any(s_["kind"] == "run" and s_["f0"] <= f_ < s_["f1"] for s_ in A_["segs"])   # noqa: E731
        in_hold = lambda A_, f_: any(a_ <= f_ < b_ for a_, b_ in A_["holds"])   # noqa: E731

        def page_fx(fn, libs=True):
            """a fresh page that loads Text FX (ctx.libs, as hf_build's) - or not -> (its ctx, what fn gave or its SceneError)"""
            c = M.Ctx(tempfile.mkdtemp(prefix="pg_", dir=TMP))
            if libs:
                c.libs = []
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    return c, fn(c)
            except SC.SceneError as e:
                return c, e

        def numpage(fm, dur=6.0, times=(1.5, 3.0), libs=True, **kw):
            """the number scene NUM from 1.0 s on such a page"""
            return page_fx(lambda c: SC.reaper_scene(c, 1.0, dur, form=fm, times=list(times), **dict(NUM, **kw)), libs)

        def two(c):
            """two scenes on one page as hf_build draws them, one refused between them"""
            a = SC.reaper_scene(c, 1.0, 6.0, form=FL, times=[1.5, 3.0], **NUM)
            try:
                SC.reaper_scene(c, 7.0, 1.0, form=FL, **NUM)
            except SC.SceneError:
                pass
            return a, SC.reaper_scene(c, 8.0, 6.0, form=FL, times=[8.5, 10.0], **NUM)

        def fxa(c, name, js=None):
            """Fast export's analysis of the scene in an hf_build-shaped page: the presets' CSS in its head, their library in
            ONE <script data-lib> right before the timeline's own script"""
            d, ids, dur = os.path.join(TMP, "fx2f5", name, "hf"), HB_._lib_ids(c), 7.4
            os.makedirs(d, exist_ok=True)
            js = "".join(c.js) if js is None else js
            with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as fh:
                fh.write(f'<!doctype html><html><head><style>{HB_._lib_css(ids)}</style></head><body><div id="root" '
                         f'data-composition-id="main" data-start="0" data-duration="{dur:.3f}">{"".join(c.els)}</div>'
                         f'{HB_._lib_script(ids)}<script>window.__timelines = window.__timelines || {{}};const tl = '
                         f'gsap.timeline({{ paused: true }});{js}window.__timelines["main"] = tl;</script></body></html>')
            pt = type("P2f5", (), {"hf": d, "plan": {"shots": [{"id": 1, "start": 0.0}]}, "dur": dur, "nf": FX_.nframes(dur)})()
            return FX_.analyse(pt)
        try:
            p0, _ = numpage({"profile": "lite"}, libs=False)   # (the plain page: Text FX never asked for)
            h0, j0 = by(p0)
            poff, _ = numpage(FL)
            ok(not SC.tfx_on() and by(poff) == (h0, j0) and poff.libs == [] and not hasattr(poff, "_tfx_drawn")
               and "ksfx" not in h0,
               "(RI3 R2f-5) Text FX off: on a page that loads the library (ctx.libs), a form naming 'ks34' draws the plain "
               "page byte for byte and asks for no library")
            os.environ["YTA_REAPER_TFX"] = "1"
            c1, e1 = numpage(FL)
            h1, j1 = by(c1)
            u1 = (e1 if isinstance(e1, str) else "?") + "xt"
            fh1 = TF_.split_html("THE PRICE DROP", cls="ksfx", eid=u1, style="line-height:1.05")
            q1, mk1 = TF_.queue_js(u1, "ks34", 1.1, 2.0, {}), TF_.marker_js(1.1, SC.TFX_IN + TF_.MARK_PAD)
            pu1 = f'ksfxPlay(tl, document.getElementById("{u1}"), "ks34", 1.100, 2.000, {{}});'
            veil = '.rdz-ti",{opacity:0},{opacity:1,duration:0.150,ease:"none"},1.100);'
            rise = '.rdz-ti",{opacity:0,y:-18},{opacity:1,y:0,duration:0.450,ease:"power3.out"},1.100);'
            tt1 = re.search(r'<div class="rdz-title rdz-ti">(.*?)<b class="rdz-tb"></b></div>', h1)
            cl1 = [(k_, s_, round(a_, 3), round(b_, 3), o_) for k_, s_, a_, b_, o_ in FX_._tl_calls(j1)]
            ud1 = [{"id": u1, "lines": ["THE PRICE DROP"], "t": 1.1, "end": 2.0, "cost": 1}]
            ok(isinstance(e1, str) and tt1 is not None and tt1.group(1) == fh1 and h1.count('class="ksfx"') == 1
               and fh1.count('<span class="ch">') == len("THEPRICEDROP") and j1.count(pu1) == 1 and j1.count("ksfxPlay(") == 1
               and q1 in j1 and pu1 in q1,
               f"   on (YTA_REAPER_TFX=1), a lite number scene there: its title is ONE .ksfx root #{u1}, a .ch a letter; "
               f"ONE queued preset call - ks34 from 1.100 s, dur 2.000")
            ok(j1.count(mk1) == 1 and ("fromTo", None, 1.1, 2.067, True) in cl1 and all(c_[4] for c_ in cl1) and veil in j1
               and rise not in j1 and rise in j0,
               "   ... ONE marker over its IN (1.1 - 2.067 s), read by Fast export as every other call of the page; the title "
               "only fades in (no y -18 rise: its letters come in by the preset)")
            ok(c1.libs == ["ks34"] and getattr(c1, "_tfx_drawn", None) == ud1 and h1.replace(fh1, "THE PRICE DROP") == h0
               and j1.replace(q1 + mk1, "").replace(veil, rise) == j0,
               f"   ... drawn, the page asks for ks34's library (ctx.libs {c1.libs}) and notes its one unit "
               f"(ctx._tfx_drawn); every other byte is the plain page's")
            dlk, dl0 = [], DG.draw_layer                 # (the stack review, 2026-11-26: what reaper_scene gives draw_layer)

            def dlspy(*a_, **k_):
                dlk.append("title_fx" in k_)
                return dl0(*a_, **k_)
            DG.draw_layer = dlspy
            try:                                         # (Text FX drawn; no library; a title it cannot take; no Text FX)
                for f_, lb_, kw_ in ((FL, True, {}), (FL, False, {}), (FL, True, {"title": ar}), (nof(FL), True, {})):
                    numpage(f_, libs=lb_, **kw_)
            finally:
                DG.draw_layer = dl0
            ok(dlk == [True, False, False, False],
               "   draw_layer gets title_fx only with a hook - a page that loads no library, a title Text FX cannot take or a "
               "form without it make main's very call, no title_fx at all (reaper_design_selftest 10.0 draws that with the "
               f"base's draw_layer, which has none) ({dlk})")
            cn, _ = numpage(FL, libs=False)
            gp = tuple(_h2a.sha256("".join(by(page_fx(f_)[0])).encode("utf-8")).hexdigest()
                       for f_ in (lambda c: SC.reaper_scene(c, 1.0, 6.0, form=FM2a, times=[1.5, 3.0], **NUM),
                                  lambda c: SC.reaper_scene(c, 1.0, 6.0, form=FM2a, times=[2.0], **QUO)))
            ok(by(cn) == (h0, j0) and not hasattr(cn, "libs") and not hasattr(cn, "_tfx_drawn") and gp == gp2a,
               "   ... on a page that loads no library (a preview: no ctx.libs) the switch-off bytes exactly; on one that "
               "does, a form without Text FX draws the pinned pages (R2a-3's sha256)")
            n0, n1 = j0.count("tl.fromTo("), j1.count("tl.fromTo(")
            got = []
            caps = ((3, True, {}), (n1, True, {}), (n1 + 1, True, {}), (n0 - 1, False, {}), (n0 - 1, True, {"title": ar}))
            for mx, lb, kw in caps:
                SC.MAX_TWEENS = mx
                got.append(numpage(FL, libs=lb, **kw))
            SC.MAX_TWEENS = keep
            (c3, r3), (c3b, r3b), (c3c, r3c), (c3d, r3d), (c3e, r3e) = got
            ok(n1 == n0 + 1 and isinstance(r3, SC.SceneError) and "tweens (at most 3)" in r3.plain and c3.libs == []
               and not hasattr(c3, "_tfx_drawn") and isinstance(r3b, SC.SceneError) and c3b.libs == []
               and r3b.plain == f"{n1 + 1} tweens (at most {n1}) - 1 of them its Text FX's, at run time"
               and isinstance(r3c, str) and c3c.libs == ["ks34"]
               and all(isinstance(r_, SC.SceneError) and r_.plain == f"{n0} tweens (at most {n0 - 1})" for r_ in (r3d, r3e))
               and c3e.libs == [],
               f"   the 100-tween check counts its Text FX's runtime tweens: refused at 3, or at its page's own {n1} calls "
               f"(the preset's one tween over), a scene asks for no library; one more and it is drawn; no Text FX drawn: "
               f"the message as before ({str(r3b)[:90]!r})")
            c4, r4 = numpage(FR, dur=1.4)
            c4p, _ = numpage(nof(FR), dur=1.4, libs=False)
            c5, r5 = numpage(FR, dur=1.5)
            mk5 = [c_ for c_ in FX_._tl_calls(by(c5)[1]) if c_[1] is None]
            ok(isinstance(r4, str) and by(c4) == by(c4p) and c4.libs == [] and getattr(c4, "_tfx_drawn", None) == []
               and isinstance(r5, str) and c5.libs == ["ks34"] and len(mk5) == 1 and mk5[0][3] <= 1.0 + 1.5 - 0.4 + 1e-9,
               f"   a 1.4 s shot: its title plain (its IN + marker would end at 2.067 s, past 0.4 s before the cut), no "
               f"library; 1.5 s: Text FX, its marker done by 2.1 s ({[(round(c_[2], 3), round(c_[3], 3)) for c_ in mk5]})")
            titles = (ar, "שלום", "日本の港", "")
            tb = [(numpage(FL, title=t_), numpage(nof(FL), libs=False, title=t_)) for t_ in titles]
            ok(all(isinstance(a_[1], str) and by(a_[0]) == by(b_[0]) and a_[0].libs == []
                   and getattr(a_[0], "_tfx_drawn", None) == [] for a_, b_ in tb),
               "   an Arabic, a Hebrew or a Japanese title (letters a span each would break) or none: drawn plain, byte for "
               "byte, no library")
            t40 = SC.QA_LIST["list6"]["title"]
            c7, e7 = numpage(FL, title=t40)
            ln7, h7 = SC._title_lines(DG.ctx_look(c7), t40), by(c7)[0]
            ok(isinstance(e7, str) and isinstance(ln7, list) and len(ln7) == 2 and h7.count('<span class="ln">') == 2
               and TF_.split_html("|".join(ln7), cls="ksfx", eid=e7 + "xt", style="line-height:1.05") in h7
               and [(u_["lines"], u_["cost"]) for u_ in getattr(c7, "_tfx_drawn", None) or []] == [(ln7, 2)]
               and c7.libs == ["ks34"],
               f"   a 40-character title: its 2 lines as draw_layer would break it ({ln7}), each a .ln the browser never "
               f"re-wraps; 2 runtime tweens (ks34: one a line)")
            t9 = "PORT|STARBOARD *2* & AT&T'S"
            c9, e9 = numpage(FL, title=t9)
            h9, j9 = by(c9)
            r9 = re.search(r'<div class="ksfx" id="[^"]*" style="line-height:1.05">(.*?)</div>', h9)
            g9 = r9.group(1) if r9 else ""
            ok(isinstance(e9, str) and g9.count('<span class="ln">') == 1 and g9.count('<span class="ch">|</span>') == 1
               and g9.count('<span class="ch">*</span>') == 2 and "acc" not in g9 and g9.count("&amp;") == 2 and "&#x27;" in g9
               and "STARBOARD" not in j9 and "AT&T" not in j9 and c9.libs == ["ks34"],
               "   a title's '|' and '*' are letters (never a new line or an accent word), its '&' and apostrophe escaped; "
               "no word of it in the page's script")
            c10, r10 = page_fx(two)
            h10 = by(c10)[0]
            ok(isinstance(r10, tuple) and r10[0] != r10[1] and all(h10.count(f'id="{e_}xt"') == 1 for e_ in r10)
               and c10.libs == ["ks34", "ks34"] and HB_._lib_ids(c10) == ["ks34"]
               and [u_["id"] for u_ in getattr(c10, "_tfx_drawn", None) or []] == [f"{r10[1]}xt"],
               f"   two scenes on one page, one refused between them: each title its own root id, the library asked for "
               f"by each drawn one (hf_build loads it once) ({c10.libs})")
            cpan, _ = numpage(dict(FM2a, tfx="ks34"))
            ctilt, _ = numpage(dict(FM2a, camera="tilt", tfx="ks34"))
            ctilt0, _ = numpage(dict(FM2a, camera="tilt"), libs=False)
            ok(cpan.libs == ["ks34"] and 'class="ksfx"' in by(cpan)[0] and by(ctilt) == by(ctilt0) and ctilt.libs == []
               and not hasattr(ctilt, "_tfx_drawn"),
               "   a full profile under a moving camera (pan) draws it too; a tilt camera never (check_form drops it): the "
               "plain page")
            fi0, fi1, fcut = FX_.first_frame(1.1), FX_.first_frame(2.067), FX_.first_frame(7.0)
            A1 = fxa(c1, "num")
            bare1 = "".join(re.findall(r"<script>(.*?)</script>", A1["html"], re.S))
            ok(A1["html"].count("<script data-lib>") == 1 and "function ks_34" in A1["html"] and "function ks_34" not in bare1
               and all(c_[4] for c_ in FX_._tl_calls(bare1)) and A1["why_identity"] is None and not A1["identity"]
               and any(fi1 <= a_ and b_ <= fcut for a_, b_ in A1["holds"])
               and all(in_run(A1, f_) and not in_hold(A1, f_) for f_ in range(fi0, fi1)),
               f"   Fast export, the scene in an hf_build-shaped page (its library in ONE <script data-lib>, never read): "
               f"every call read, no identity, a hold before the cut ({A1['holds']}), the title's IN frames {fi0}-{fi1 - 1} "
               f"captured")
            c8, _ = numpage(FL, times=(3.2, 4.2))
            j8 = by(c8)[1]
            A8, A8n = fxa(c8, "late"), fxa(c8, "late_nomark", j8.replace(mk1, ""))
            ok(j8.count(mk1) == 1 and A8["why_identity"] is None and not A8["identity"]
               and all(in_run(A8, f_) and not in_hold(A8, f_) for f_ in range(fi0, fi1))
               and any(in_hold(A8n, f_) for f_ in range(fi0, fi1)),
               f"   ... its items said later (3.2 / 4.2 s): the marker alone keeps those frames captured - without it the "
               f"export holds some of them as one still, a half-built title ({A8n['holds'][:2]})")
            t40n, arn = dict(NUM, title=t40), dict(NUM, title=ar)
            cases = [(NUM, {"profile": "lite"}, 6.0), (NUM, {"profile": "full", "camera": "pan"}, 6.0),
                     (t40n, {"profile": "lite"}, 6.0), (NUM, {"profile": "lite", "entrance": "rise"}, 1.5),
                     (NUM, {"profile": "lite", "entrance": "rise"}, 1.4), (NUM, {"profile": "lite"}, 1.0),
                     (MIX, {"profile": "lite"}, 6.0), (QUO, {"profile": "full", "camera": "push"}, 6.0),
                     (arn, {"profile": "lite"}, 6.0)]
            fit0 = [SC._fits(dict(s_, form=f_), d_) for s_, f_, d_ in cases]
            fit1 = [SC._fits(dict(s_, form=dict(f_, tfx="ks34")), d_) for s_, f_, d_ in cases]
            SC.MAX_TWEENS = n1
            fit2 = (SC._fits(dict(NUM, form={"profile": "lite"}), 6.0), SC._fits(dict(NUM, form=FL), 6.0))
            SC.MAX_TWEENS = keep
            ok(fit1 == fit0 and fit0[:5] == [""] * 5 and "too short" in fit0[5] and fit2[0] == ""
               and f"{n1 + 1} tweens" in fit2[1],
               f"   the plan's own draw (_fits) loads Text FX as the render's page does: every scene it kept it keeps; at "
               f"the page's own {n1} calls it drops what the render would refuse ({fit2[1][:80]!r})")
        finally:
            SC.MAX_TWEENS = keep
            os.environ.pop("YTA_REAPER_TFX", None)
            if env is not None:
                os.environ["YTA_REAPER_TFX"] = env
    tfx2f5()

    def tfx2g1():
        """(RI3 R2g-1) Text FX on a list's rows and a timeline's dates: ALL of a scene's items take its form's preset - a row's
        words / an event's date its own unit, the row / the event only fading in (its mark, axis piece, dot and caption as
        before) - or none (the title alone: the rows stay alike), with the title's unit TFX_UNITS at most, TFX_TWEENS runtime
        tweens in all and each IN with its marker done 0.4 s before the cut; a form with Text FX measures them TFX_SLACK wider
        where they can take it (else, or when they fit only without it: as before, plain); off: every byte as before"""
        from studio import textfx as TF_, fastx as FX_, hf_build as HB_
        lon, ton, slk, c34 = SC.LIST_ON, SC.TIMELINE_ON, SC.TFX_SLACK, SC.TFX_COST.get("ks34")
        env = os.environ.pop("YTA_REAPER_TFX", None)
        LS3, TL2 = SC.QA_LIST["list3"], dict(SC.QA_TIMELINE["tl2"], title="HER LIFE AT SEA")   # (3 rows; 2 dates)
        LS2, LS3n = dict(LS3, items=LS3["items"][:2]), {k_: v_ for k_, v_ in LS3.items() if k_ != "title"}
        Q1, Q4, Q6 = SC.QA_LIST["list1"], SC.QA_TIMELINE["tl4"], SC.QA_LIST["list6"]
        FW = {"layout": "left_third", "entrance": "wipe", "profile": "lite", "tfx": "ks34"}
        FT = {"profile": "lite", "tfx": "ks34"}
        IN, QD, ff = SC.TFX_IN + TF_.MARK_PAD, SC.TFX_IN / 0.45, FX_.first_frame
        lk = DG.ctx_look(M.Ctx(tempfile.mkdtemp(prefix="pg_", dir=TMP)))   # (a fresh page's own look: every page's here)
        tp = lambda s_, f_: DG.text_px(lk, s_, f_, lk["display"], 800, 0.02, True)   # noqa: E731
        wd = lambda els_: max(tp(x_, e_["fs"]) for e_ in els_ for x_ in e_["lines"])   # noqa: E731
        nof = lambda f_: {k_: v_ for k_, v_ in f_.items() if k_ != "tfx"}   # noqa: E731
        by = lambda c_: ("".join(c_.els), "".join(c_.js))   # noqa: E731
        roots = lambda h_: sorted(re.findall(r'<div class="ksfx" id="([^"]+)"', h_))   # noqa: E731
        veil = lambda k_, a_: f'.rdz-e{k_}",{{opacity:0}},{{opacity:1,duration:0.150,ease:"none"}},{a_:.3f});'   # noqa: E731
        rmk = lambda k_, a_: f'.rdz-rm{k_}",{{scaleY:0}},{{scaleY:1,duration:0.400,ease:"expo.out"}},{a_:.3f});'   # noqa: E731
        wipe = lambda k_: f'.rdz-e{k_}",{{clipPath:'   # noqa: E731
        drawn = lambda c_: sorted(u_["id"] for u_ in getattr(c_, "_tfx_drawn", None) or [])   # noqa: E731
        dr = lambda h_, u_: re.search(rf'<div class="ksfx" id="{u_}" style="line-height:1\.10?">(.*?)</div>', h_)   # noqa: E731
        inner = lambda s_: re.sub(r'^<div[^>]*>|</div>$', "", TF_.split_html(s_))   # noqa: E731
        in_run = lambda A_, f_: any(s_["kind"] == "run" and s_["f0"] <= f_ < s_["f1"] for s_ in A_["segs"])   # noqa: E731
        in_hold = lambda A_, f_: any(a_ <= f_ < b_ for a_, b_ in A_["holds"])   # noqa: E731

        def marks(j_):
            """its markers - the calls on no element - as Fast export reads them: (from, to, read)"""
            return sorted((round(c_[2], 3), round(c_[3], 3), c_[4]) for c_ in FX_._tl_calls(j_) if c_[1] is None)

        def fit(els_, sl_):
            """the largest date size at which every date, x sl_, fits its column - _tl_elements' own rule"""
            return next((f_ for f_ in range(SC.TL_DATE_FS[0], SC.TL_DATE_FS[1] - 1, -4)
                         if all(tp(e_["date"], f_) * sl_ <= els_[0]["col"] - 24 for e_ in els_)), None)

        def pg(sc_, fm, times, dur=6.0, libs=True):
            """the scene from 1.0 s on a fresh page that loads Text FX (ctx.libs, as hf_build's) - or not -> (its ctx, its eid or
            its SceneError)"""
            c = M.Ctx(tempfile.mkdtemp(prefix="pg_", dir=TMP))
            if libs:
                c.libs = []
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    return c, SC.reaper_scene(c, 1.0, dur, form=fm, times=list(times), **sc_)
            except SC.SceneError as e:
                return c, e

        def el(fn, sc_, fm):
            """the scene's elements as fn (_list_elements / _tl_elements) measures them in that look, or None when it cannot"""
            try:
                return fn(SC.check(sc_, need_type=False)["scene"], fm, lk)
            except Exception:   # noqa: BLE001
                return None

        def fxa(c, name):
            """Fast export's analysis of the scene in an hf_build-shaped page: its presets' CSS in the head, their library in ONE
            <script data-lib> right before the timeline's own script"""
            d, ids, dur, js = os.path.join(TMP, "fx2g1", name, "hf"), HB_._lib_ids(c), 7.4, "".join(c.js)
            os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as fh:
                fh.write(f'<!doctype html><html><head><style>{HB_._lib_css(ids)}</style></head><body><div id="root" '
                         f'data-composition-id="main" data-start="0" data-duration="{dur:.3f}">{"".join(c.els)}</div>'
                         f'{HB_._lib_script(ids)}<script>window.__timelines = window.__timelines || {{}};const tl = '
                         f'gsap.timeline({{ paused: true }});{js}window.__timelines["main"] = tl;</script></body></html>')
            pt = type("P2g1", (), {"hf": d, "plan": {"shots": [{"id": 1, "start": 0.0}]}, "dur": dur, "nf": FX_.nframes(dur)})()
            return FX_.analyse(pt)
        try:
            SC.LIST_ON = SC.TIMELINE_ON = True
            offs = [(pg(LS2, FW, (1.5, 2.5)), pg(LS2, nof(FW), (1.5, 2.5), libs=False)),
                    (pg(TL2, FT, (1.5, 2.5)), pg(TL2, nof(FT), (1.5, 2.5), libs=False))]
            ok(not SC.tfx_on() and all(isinstance(a_[1], str) and by(a_[0]) == by(b_[0]) and a_[0].libs == []
                                       and not hasattr(a_[0], "_tfx_drawn") for a_, b_ in offs),
               "(RI3 R2g-1) Text FX off: a list and a timeline whose form names 'ks34', on a page that loads the library, draw "
               "the plain pages byte for byte (their rows and dates measured as before) and ask for no library")
            os.environ["YTA_REAPER_TFX"] = "1"
            cA, eA = pg(LS2, FW, (1.5, 2.5))
            hA, jA = by(cA)
            uA = [f"{eA}x0", f"{eA}x1", f"{eA}xt"] if isinstance(eA, str) else ["?"]
            elA = el(SC._list_elements, LS2, SC.check_form(FW, LS2)) or []
            rA = [TF_.split_html("|".join(e_["lines"]), cls="ksfx", eid=u_, style="line-height:1.12") for u_, e_ in zip(uA, elA)]
            ok(isinstance(eA, str) and roots(hA) == uA and len(rA) == 2 and all(hA.count(r_) == 1 for r_ in rA)
               and jA.count("ksfxPlay(") == 3 and all(jA.count(TF_.queue_js(u_, "ks34", a_, QD, {})) == 1
                                                      for u_, a_ in zip(uA, (1.5, 2.5, 1.1)))
               and marks(jA) == [(1.1, 2.067, True), (1.5, 2.467, True), (2.5, 3.467, True)],
               f"   on (YTA_REAPER_TFX=1), a title and 2 rows (left third, wipe): 3 units ({roots(hA)}) - a row's letters on "
               f"the lines _list_elements broke, at its line-height 1.12; each ONE queued ks34 call (the rows from their words, "
               f"1.5 / 2.5 s, the title from 1.1 s) and ONE marker over its IN, read by Fast export")
            ok(all(veil(k_, a_) in jA and wipe(k_) not in jA and rmk(k_, a_ + 0.1) in jA for k_, a_ in ((0, 1.5), (1, 2.5)))
               and cA.libs == ["ks34"] and drawn(cA) == uA,
               f"   ... each row only fades in (a 0.15 s veil - no clip-path wipe over its letters), its mark still drawn down "
               f"after it; drawn, the page asks for ks34's library once ({cA.libs}) and notes the 3 units (ctx._tfx_drawn)")
            cB, eB = pg(LS3, FW, (1.5, 2.5, 3.5))
            hB, jB = by(cB)
            ok(isinstance(eB, str) and roots(hB) == [f"{eB}xt"] and marks(jB) == [(1.1, 2.067, True)]
               and all(wipe(k_) in jB and veil(k_, a_) not in jB for k_, a_ in ((0, 1.5), (1, 2.5), (2, 3.5)))
               and cB.libs == ["ks34"] and drawn(cB) == [f"{eB}xt"],
               f"   a title and 3 rows (4 units, over TFX_UNITS {SC.TFX_UNITS}): the title alone - every row plain, each with "
               f"its wipe (the rows stay alike)")
            cC, eC = pg(LS3n, FW, (1.5, 2.5, 3.5))
            hC, jC = by(cC)
            ok(isinstance(eC, str) and roots(hC) == [f"{eC}x{k_}" for k_ in range(3)] and 'class="rdz-title' not in hC
               and marks(jC) == [(1.5, 2.467, True), (2.5, 3.467, True), (3.5, 4.467, True)] and cC.libs == ["ks34"]
               and all(veil(k_, a_) in jC and wipe(k_) not in jC for k_, a_ in ((0, 1.5), (1, 2.5), (2, 3.5))),
               "   3 rows and no title: 3 row units, each from its own word")
            cD, eD = pg(TL2, FT, (1.5, 2.5))
            hD, jD = by(cD)
            sD = isinstance(eD, str)
            dD = [dr(hD, f"{eD}x{k_}") for k_ in (0, 1)] if sD else []
            ok(sD and roots(hD) == [f"{eD}x0", f"{eD}x1", f"{eD}xt"] and len(dD) == 2 and all(dD)
               and [m_.group(1) for m_ in dD] == [inner("1984"), inner("2008")] and cD.libs == ["ks34"]
               and all(jD.count(TF_.queue_js(f"{eD}x{k_}", "ks34", a_ + 0.1, QD, {})) == 1 for k_, a_ in ((0, 1.5), (1, 2.5)))
               and marks(jD) == [(1.1, 2.067, True), (1.6, 2.567, True), (2.6, 3.567, True)],
               f"   a timeline, its title and 2 events: the title and each DATE a unit ({roots(hD)}) - its letters at the "
               f"date's line-height, from its event's time + 0.1 s (1.6 / 2.6 s), ONE marker over each IN")
            evk = []
            for k_, a_ in ((0, 1.5), (1, 2.5)):
                tw_ = (veil(k_, a_ + 0.1),
                       f'.rdz-ax{k_}",{{scaleX:0}},{{scaleX:1,duration:0.300,ease:"power2.out"}},{a_:.3f});',
                       f'.rdz-tdot{k_}",{{scale:0}},{{scale:1,duration:0.350,ease:"back.out(2.2)"}},{a_ + 0.25:.3f});',
                       f'.rdz-tcap{k_}",{{opacity:0,y:12}},{{opacity:1,y:0,duration:0.400,ease:"power3.out"}},{a_ + 0.3:.3f});')
                evk.append(all(x_ in jD for x_ in tw_) and f'.rdz-e{k_}",{{opacity:0,y:40}}' not in jD)
            ok(sD and evk == [True, True] and re.search(r'rdz-tcap0"[^>]*>BUILT IN TAIWAN</div>', hD) is not None
               and re.search(r'rdz-tcap1"[^>]*>LOST OFF FLORIDA</div>', hD) is not None,
               "   ... each event only fades in with its date (a 0.15 s veil - no rise); its piece of the axis, its dot and its "
               "caption as before, the captions plain")
            cE, eE = pg(LS2, FW, (1.5, 3.65), dur=4.0)
            cE2, eE2 = pg(LS2, FW, (1.5, 3.6), dur=4.0)
            jE = by(cE)[1]
            ok(isinstance(eE, str) and roots(by(cE)[0]) == [f"{eE}xt"] and marks(jE) == [(1.1, 2.067, True)] and wipe(0) in jE
               and wipe(1) in jE and cE.libs == ["ks34"] and isinstance(eE2, str) and len(roots(by(cE2)[0])) == 3
               and marks(by(cE2)[1]) == [(1.1, 2.067, True), (1.5, 2.467, True), (3.6, 4.567, True)],
               "   a row said late (3.65 s in a 4 s shot: its IN and marker would end at 4.617 s, past 0.4 s before the cut): "
               "the title alone, both rows plain; said at 3.6 s (done by 4.567 s): every row takes it")
            tl_ = SC._title_lines(lk, LS2["title"]) or []
            SC.TFX_COST["ks34"] = (2, 0, 1, 0)
            cF, eF = pg(LS2, FW, (1.5, 2.5))
            kF = (SC._tfx_cost("ks34", tl_), [SC._tfx_cost("ks34", e_["lines"]) for e_ in elA])
            SC.TFX_COST["ks34"] = (1, 0, 1, 0)
            cF1, eF1 = pg(LS2, FW, (1.5, 2.5))
            kF1 = (SC._tfx_cost("ks34", tl_), [SC._tfx_cost("ks34", e_["lines"]) for e_ in elA])
            SC.TFX_COST["ks34"] = c34
            jF = by(cF)[1]
            ok(len(tl_) == 1 and len(elA) == 2 and kF[0] <= SC.TFX_TWEENS < kF[0] + sum(kF[1])
               and kF1[0] + sum(kF1[1]) <= SC.TFX_TWEENS and isinstance(eF, str) and roots(by(cF)[0]) == [f"{eF}xt"]
               and [u_["cost"] for u_ in getattr(cF, "_tfx_drawn", None) or []] == [kF[0]] and wipe(0) in jF and wipe(1) in jF
               and isinstance(eF1, str) and len(roots(by(cF1)[0])) == 3,
               f"   a letter cost that runs the rows past TFX_TWEENS ({SC.TFX_TWEENS}; 2 a letter: {kF[0]} + {kF[1]}): the "
               f"title alone, its rows plain; at 1 a letter ({kF1[0]} + {kF1[1]}) every row takes it")
            x0, _y0, x1, _y1 = DG.box("still")
            f6 = SC.check_form({"layout": "left_third", "entrance": "rise"}, Q6)
            e6n, e6s = el(SC._list_elements, Q6, f6), el(SC._list_elements, Q6, dict(f6, tfx="ks34"))
            f2_ = SC.check_form({"layout": "left_third", "entrance": "rise"}, LS2)
            e2n, e2s = el(SC._list_elements, LS2, f2_), el(SC._list_elements, LS2, dict(f2_, tfx="ks34"))
            e3n, e3s = el(SC._list_elements, LS3, f2_), el(SC._list_elements, LS3, dict(f2_, tfx="ks34"))
            nos = lambda els_: [{k_: v_ for k_, v_ in e_.items() if k_ != "_noslack"} for e_ in els_ or []]   # noqa: E731
            ok(e2n is not None and e2s is not None and abs(e2n[0]["w"] * DG.W - (34 + wd(e2n))) < 1e-6
               and e2s[0]["w"] * DG.W >= SC.TFX_SLACK * wd(e2s) + 34 - 1e-6 and not any("_noslack" in e_ for e_ in e2s)
               and all(tp(x_, e_["fs"]) * SC.TFX_SLACK <= min(x1 - x0, 0.4 * DG.W) - 34 + 1e-6 for e_ in e2s for x_ in e_["lines"]),
               f"   slack: a form with Text FX measures rows that can take it {SC.TFX_SLACK} x wider (a preset's letters lose the "
               f"face's kerning) - 2 rows under a title: the box is its mark + {SC.TFX_SLACK} x its widest line, every line "
               f"inside (its room - the mark) / {SC.TFX_SLACK}; without: the mark + its widest line, as before")
            ok(e6n is not None and e3n is not None and nos(e6s) == e6n and nos(e3s) == e3n
               and all(e_.get("_noslack") is True for e_ in e6s + e3s) and not any("_noslack" in e_ for e_ in e6n + e3n),
               "   (RI3 R2g-1 review) rows that can never take Text FX (6 rows; 3 under a title: over TFX_UNITS) are measured "
               "as without it - the same lines, size and box -, each marked _noslack (drawn plain)")
            SC.TFX_COST["ks34"] = (2, 0, 0, 0)           # (RI3 R2g-1 review: 2 tweens a letter - TFX_TWEENS binds)
            L3t = dict(LS3, title="WHY HER OWNERS WALKED AWAY",
                       items=[{"kind": "row", "text": w_, "at_word": w_.lower()} for w_ in ("ONE", "TWO", "SIX")])
            e2k, e3k = el(SC._list_elements, LS2, dict(f2_, tfx="ks34")), el(SC._list_elements, L3t, dict(f2_, tfx="ks34"))
            cR, eR = pg(L3t, FW, (1.5, 2.5, 3.5))
            SC.TFX_COST["ks34"] = c34
            ok(e2n is not None and e2k is not None and nos(e2k) == e2n and all(e_.get("_noslack") is True for e_ in e2k)
               and e3k is not None and len(e3k) == 3 and not any("_noslack" in e_ for e_ in e3k)
               and e3k[0]["w"] * DG.W >= SC.TFX_SLACK * wd(e3k) + 34 - 1e-6
               and isinstance(eR, str) and roots(by(cR)[0]) == [f"{eR}x{k_}" for k_ in range(3)] and cR.libs == ["ks34"],
               "   (RI3 R2g-1 review) the slack by _tfx_plan's TFX_TWEENS too (2 tweens a letter): rows over it (WHAT FAILED "
               "and its 2 rows: 60) are measured as without it, each _noslack; 3 short rows under a title over it alone (44: "
               "plain in _tfx_plan - 3 units, not 4) take the slack and are drawn in Text FX, the title plain")
            SC.TFX_SLACK = 50.0                          # (a slack no row can take: every size fails with it)
            e2x = el(SC._list_elements, LS2, dict(f2_, tfx="ks34"))
            cX, eX = pg(LS2, FW, (1.5, 2.5))
            SC.TFX_SLACK = slk
            ok(e2n is not None and e2x is not None and nos(e2x) == e2n and all(e_.get("_noslack") is True for e_ in e2x)
               and isinstance(eX, str) and roots(by(cX)[0]) == [f"{eX}xt"] and wipe(0) in by(cX)[1] and wipe(1) in by(cX)[1]
               and cX.libs == ["ks34"],
               "   (RI3 R2g-1 review) rows that fit only without the slack: measured as before and the scene still drawn - "
               "its title in Text FX, its rows plain with their wipe (Text FX never refuses a scene)")
            fc1 = SC.check_form({"layout": "centre", "entrance": "rise"}, Q1)
            e1n = el(SC._list_elements, Q1, fc1)
            if e1n:
                SC.TFX_SLACK = 1.01 * (min(x1 - x0, 0.62 * DG.W) - 34) / tp(Q1["items"][0]["text"], e1n[0]["fs"])
            e1s, e1o = el(SC._list_elements, Q1, dict(fc1, tfx="ks34")), el(SC._list_elements, Q1, fc1)
            SC.TFX_SLACK = slk
            ok(e1n is not None and e1n[0]["lines"] == ["THE BILGE PUMP"] and e1o == e1n and e1s is not None
               and e1s[0]["fs"] == e1n[0]["fs"] and e1s[0]["lines"] == ["THE BILGE", "PUMP"],
               "   ... a row broken at (its room - the mark) / TFX_SLACK: a slack just over what THE BILGE PUMP takes on one "
               "line breaks it in two at the same size; a form without Text FX ignores it")
            fT4, fT2 = SC.check_form({"entrance": "rise"}, Q4), SC.check_form({"entrance": "rise"}, TL2)
            t4n, t4s = el(SC._tl_elements, Q4, fT4), el(SC._tl_elements, Q4, dict(fT4, tfx="ks34"))
            t2n, t2r = el(SC._tl_elements, TL2, fT2), el(SC._tl_elements, TL2, dict(fT2, tfx="ks34"))
            if t2n:
                SC.TFX_SLACK = 1.001 * (t2n[0]["col"] - 24) / max(tp(e_["date"], t2n[0]["fd"]) for e_ in t2n)
            t2s, t2o = el(SC._tl_elements, TL2, dict(fT2, tfx="ks34")), el(SC._tl_elements, TL2, fT2)
            SC.TFX_SLACK = 50.0                          # (RI3 R2g-1 review: a slack no date can take)
            t2x = el(SC._tl_elements, TL2, dict(fT2, tfx="ks34"))
            cTX, eTX = pg(TL2, FT, (1.5, 2.5))
            SC.TFX_SLACK = slk
            SC.TFX_COST["ks34"] = (3, 0, 0, 0)           # (3 a letter: the title's 36 + the dates' 24 - over TFX_TWEENS)
            t2k = el(SC._tl_elements, TL2, dict(fT2, tfx="ks34"))
            SC.TFX_COST["ks34"] = c34
            ok(t4n is not None and t4s is not None and t4n[0]["fd"] == fit(t4n, 1.0) and nos(t4s) == t4n
               and all(e_.get("_noslack") is True for e_ in t4s) and t2r is not None and t2r[0]["fd"] == fit(t2r, SC.TFX_SLACK)
               and not any("_noslack" in e_ for e_ in t2r)
               and t2n is not None and t2s is not None and t2n[0]["fd"] - 4 >= SC.TL_DATE_FS[1]
               and t2s[0]["fd"] == t2n[0]["fd"] - 4 and t2o == t2n
               and t2x is not None and nos(t2x) == t2n and all(e_.get("_noslack") is True for e_ in t2x),
               f"   ... a timeline's dates that can take Text FX (2 under a title) fit at TFX_SLACK x their measure "
               f"({t2r[0]['fd'] if t2r else None} px); a slack just over what they take: one size down; one no size takes: "
               f"measured as before, plain; 4 dates under a title (over TFX_UNITS): as without it "
               f"({t4n[0]['fd'] if t4n else None} px); a form without Text FX ignores it")
            ok(isinstance(eTX, str) and roots(by(cTX)[0]) == [f"{eTX}xt"] and cTX.libs == ["ks34"]
               and all(f'.rdz-e{k_}",{{opacity:0,y:40}}' in by(cTX)[1] for k_ in (0, 1)),
               "   (RI3 R2g-1 review) dates that fit only without the slack: the timeline still drawn - its title in Text FX, "
               "its dates plain, each with its rise (Text FX never refuses a scene)")
            ok(t2n is not None and t2k is not None and nos(t2k) == t2n and all(e_.get("_noslack") is True for e_ in t2k),
               "   (RI3 R2g-1 review) ... and by _tfx_plan's TFX_TWEENS: dates over it (3 tweens a letter - HER LIFE AT SEA's "
               "36 and 1984 / 2008's 24) are measured as without the slack, each _noslack")
            cP, eP = pg(LS2, FW, (1.5, 2.5), libs=False)
            cN, eN = pg(LS2, nof(FW), (1.5, 2.5))
            hP, jP = by(cP)
            ok(isinstance(eP, str) and "ksfx" not in hP and "ksfxPlay" not in jP and not hasattr(cP, "libs") and wipe(0) in jP
               and wipe(1) in jP and isinstance(eN, str) and by(cN) == by(offs[0][1][0]) and cN.libs == [],
               "   a page that loads no library (a preview): the rows plain, each with its wipe; one that does, with a form "
               "without Text FX: the switch-off page byte for byte")
            A = fxa(cA, "list")
            bare = "".join(re.findall(r"<script>(.*?)</script>", A["html"], re.S))
            ok(A["html"].count("<script data-lib>") == 1 and "function ks_34" not in bare
               and all(c_[4] for c_ in FX_._tl_calls(bare)) and A["why_identity"] is None and not A["identity"]
               and any(ff(3.467) <= a_ and b_ <= ff(7.0) for a_, b_ in A["holds"])
               and all(in_run(A, f_) and not in_hold(A, f_) for a_ in (1.1, 1.5, 2.5) for f_ in range(ff(a_), ff(a_ + IN))),
               f"   Fast export, the list in an hf_build-shaped page: every call read (its 3 markers too), no identity, a hold "
               f"before the cut ({A['holds']}), every unit's IN frames captured")
        finally:
            SC.LIST_ON, SC.TIMELINE_ON, SC.TFX_SLACK = lon, ton, slk
            if c34 is None:
                SC.TFX_COST.pop("ks34", None)
            else:
                SC.TFX_COST["ks34"] = c34
            os.environ.pop("YTA_REAPER_TFX", None)
            if env is not None:
                os.environ["YTA_REAPER_TFX"] = env
    tfx2g1()
    print("4. HOW is frozen")
    f1 = SC.form("abc123", 5, NUM, lite=True)
    ok(f1 == SC.form("abc123", 5, NUM, lite=True), f"the same seed + shot = the same form ({f1})")
    forms = {json.dumps(SC.form(f"s{i}", 5, NUM, lite=False), sort_keys=True) for i in range(40)}
    ok(len(forms) >= 6, f"other seeds vary it ({len(forms)} forms of 40)")
    ok(all(SC.check_form(SC.form(f"s{i}", i, QUO, lite=True), QUO)["camera"] == "still" for i in range(20)), "lite holds the camera")
    a, _ = page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form=f1, **NUM))
    b, _ = page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form=f1, **NUM))
    ok("".join(a.els) == "".join(b.els) and "".join(a.js) == "".join(b.js), "the same plan = the same bytes")
    ok(len(SC.seed("x")) == 16 and SC.seed("x") == SC.seed("x") and SC.seed("x") != SC.seed("y"), "seed: 16 hex, per video")
    # (RI3 R2g-4) the form's Text FX key - off: no "tfx" on any beat (form() is main's: GOLD2a above); on: the preset its title /
    # rows / dates take, seeded per shot on its own key (no other pick moves), added last, from TFX_LITE at lite and TFX_SAFE at
    # full, x0.2 for one a previous scene used; never under a tilt; only with a title (a place scene's too), a list or a timeline;
    # frozen at finish (the planner never names one), kept by check_form while on; never part of a shape; what ships, by its rules
    from studio import textfx as TF4g
    tk4g = (SC.TFX_ON, SC.TFX_SAFE, SC.TFX_LITE)
    LS4g = {"v": 1, "beat": "list", "items": [{"kind": "row", "text": "THE BILGE PUMP", "at_word": "bilge"},
                                              {"kind": "row", "text": "THE RADIO", "at_word": "radio"}]}
    TL4g = {"v": 1, "beat": "timeline", "items": [{"kind": "event", "date": "1984", "at_word": "1984"},
                                                  {"kind": "event", "date": "2008", "at_word": "2008"}]}
    PL4g = {"v": 1, "beat": "place", "items": [{"kind": "country", "label": "Mexico", "at_word": "Mexico"}]}
    yes4g = (NUM, LS4g, TL4g, dict(PL4g, title="WHERE SHE SANK"), dict(LS4g, title="WHAT FAILED"), dict(TL4g, title="AT SEA"),
             SC.VERSUS_EXAMPLE[0], SC.EXPLAIN_EXAMPLE[0])
    no4g = (MIX, QUO, PL4g, dict(SC.VERSUS_EXAMPLE[0], title=""), dict(SC.EXPLAIN_EXAMPLE[0], title=None), dict(NUM, title="  "),
            dict(QUO, title=7))
    grid4g = [(f"g{i_}", i_, lt_) for i_ in range(48) for lt_ in (True, False)]
    fms4g = lambda: [[SC.form(s_, k_, x_, lite=lt_) for s_, k_, lt_ in grid4g] for x_ in yes4g + no4g]   # noqa: E731
    w4g = [{"w": w_, "s": round(i_ * 0.3, 2)} for i_, w_ in enumerate("She sold for 8.45 million dollars that year".split())]
    sh4g = [{"id": 1, "start": 0.0, "kind": "video", "template": {   # (the planner's own "tfx" and "form" - never kept)
        "type": "reaper_scene", "v": 1, "beat": "number", "title": "THE PRICE DROP", "tfx": "ks07", "form": {"tfx": "ks07"},
        "items": [{"kind": "stat", "value": "8.45", "suffix": "M", "label": "SOLD", "at_word": "8.45"}]}},
            {"id": 2, "start": 4.0, "kind": "video"}]
    fin4g = {}
    try:
        SC.TFX_ON = False
        off4g, toff4g = fms4g(), SC.tfx_on()
        SC.TFX_ON, SC.TFX_LITE, SC.TFX_SAFE = True, ("ks34",), ("ks34", "ks39", "ks40")   # (sets of its own: whatever ships)
        on4g, re4g, sp4g = fms4g(), fms4g(), SC.spec_text()
        for o4g in (False, True):                        # (one plan frozen at finish with Text FX off, then on)
            SC.TFX_ON = o4g
            s4g, n4g = json.loads(json.dumps(sh4g)), []
            with contextlib.redirect_stdout(io.StringIO()):
                d4g = SC.finish_pass("_r2g4", s4g, w4g, 10.0, lambda kind, m, n4g=n4g: n4g.append(m), lite=True)
            tp4g = json.loads(json.dumps(s4g[0].get("template") or {}))
            fin4g[o4g] = (d4g, tp4g, n4g, SC.form(SC.seed("_r2g4"), 1, tp4g, lite=True), SC.check_form(tp4g.get("form"), tp4g))
        SC.TFX_ON = False                                # (that plan rendered with Text FX off: its preset dropped, titles plain)
        ck4g = SC.check_form(fin4g[True][1].get("form"), fin4g[True][1])
        SC.TFX_ON, SC.TFX_LITE = True, ("ks34", "ks39")
        pp4g = [{"layout": "centre"}, {"tfx": "ks34"}]   # (the two scenes before: an older form without one, then a "ks34")
        fr4g = [SC.form(f"p{i_}", i_, NUM, lite=True).get("tfx") for i_ in range(60)]
        pv4g = [SC.form(f"p{i_}", i_, NUM, prev=pp4g, lite=True).get("tfx") for i_ in range(60)]
        pk4g = [SC._pick(f"p{i_}", i_, "tfx", ("ks34", "ks39"), None, [None, "ks34"]) for i_ in range(60)]
        SC.TFX_LITE = SC.TFX_SAFE = ()
        nn4g = [SC.form(f"p{i_}", i_, x_, lite=lt_) for i_ in range(6) for x_ in yes4g for lt_ in (True, False)]
    finally:
        SC.TFX_ON, SC.TFX_SAFE, SC.TFX_LITE = tk4g
    ny4g, tfs4g = len(yes4g), [f_ for r_ in on4g for f_ in r_ if "tfx" in f_]
    ok(not toff4g and not any("tfx" in f_ for r_ in off4g for f_ in r_) and on4g == re4g
       and all(list(a_) == list(b_) + (["tfx"] if "tfx" in a_ else []) and {k_: v_ for k_, v_ in a_.items() if k_ != "tfx"} == b_
               for ra_, rb_ in zip(on4g, off4g) for a_, b_ in zip(ra_, rb_)),
       f"(RI3 R2g-4) off: no Text FX key on any beat - form() as main's (GOLD2a); on: the same form twice, each other key "
       f"as off and in its place (its own rand key moves no other pick), the preset last ({on4g[0][1]})")
    ok(all(("tfx" in f_) == (f_["camera"] != "tilt") for r_ in on4g[:ny4g] for f_ in r_)
       and not any("tfx" in f_ for r_ in on4g[ny4g:] for f_ in r_) and all("tfx" in f_ for f_ in on4g[3])
       and any(f_["camera"] == "tilt" for r_ in on4g[:ny4g] for f_ in r_) and not any("tfx" in f_ for f_ in nn4g),
       f"(RI3 R2g-4) on: a preset for a scene with a title (a place scene's too), a list or a timeline - never under a tilting "
       f"camera, never for one without (none, a blank one, a quote, a gauge and a chart); none from an empty set "
       f"({len(tfs4g)} of {sum(len(r_) for r_ in on4g)} forms)")
    ok({f_["tfx"] for f_ in tfs4g if f_["profile"] == "lite"} == {"ks34"}
       and {f_["tfx"] for f_ in tfs4g if f_["profile"] == "full"} == {"ks34", "ks39", "ks40"}
       and "tfx" not in sp4g and "ks34" not in sp4g,
       f"(RI3 R2g-4) lite picks only from TFX_LITE, full from all of TFX_SAFE; the planner's text never names a preset "
       f"({sorted({(f_['profile'], f_['tfx']) for f_ in tfs4g})})")
    ok(pv4g == pk4g and pv4g.count("ks34") < fr4g.count("ks34")
       and all(x_ == "ks34" for x_, y_ in zip(fr4g, pv4g) if y_ == "ks34"),
       f"(RI3 R2g-4) x0.2 for a preset a previous scene used (_pick on its own 'tfx' key): 'ks34' after a 'ks34' scene "
       f"{pv4g.count('ks34')} of 60 times, else {fr4g.count('ks34')}")
    fo4g, fn4g = fin4g.get(False) or ("", {}, [], {}, {}), fin4g.get(True) or ("", {}, [], {}, {})
    zo4g, zn4g = fo4g[1].get("form") or {}, fn4g[1].get("form") or {}
    ok(fo4g[0] == fn4g[0] == SC.seed("_r2g4") and "tfx" not in zo4g and zo4g == fo4g[3] and list(zn4g)[-1:] == ["tfx"]
       and zn4g["tfx"] == "ks34" and {k_: v_ for k_, v_ in zn4g.items() if k_ != "tfx"} == zo4g and zn4g == fn4g[3]
       and "tfx" not in fn4g[1] and fn4g[4].get("tfx") == "ks34" and "tfx" not in fo4g[4] and "tfx" not in ck4g
       and SC.shape(fn4g[1], zn4g) == SC.shape(fo4g[1], zo4g),
       f"(RI3 R2g-4) finish_pass freezes the preset into the plan's form - its last key, seeded as form() seeds it, the "
       f"planner's own 'tfx' dropped; check_form keeps it while Text FX is on and drops it off (plain titles); its shape as "
       f"without it ({zn4g}, {(fn4g[2] or fo4g[2])[:1]})")
    shp4g = [(SC.shape(x_, a_), SC.shape(x_, b_)) for x_, ra_, rb_ in zip(yes4g + no4g, on4g, off4g) for a_, b_ in zip(ra_, rb_)]
    ok(all(a_ == b_ and SC._shape_ok(a_) and "ks" not in a_ for a_, b_ in shp4g) and not SC._shape_ok(shp4g[0][0] + "|ks34"),
       f"(RI3 R2g-4) never part of a shape: shape() and _shape_ok as before with or without the preset - the Worker's enums do "
       f"not change ({shp4g[0][0]})")
    tc4g, ts4g = SC.TFX_CANDIDATES["lite"] + SC.TFX_CANDIDATES["full"], set(tk4g[1]) | set(tk4g[2])
    ok(isinstance(tk4g[1], tuple) and isinstance(tk4g[2], tuple) and set(tk4g[2]) <= set(tk4g[1]) <= set(tc4g)
       and set(tk4g[2]) <= set(SC.TFX_CANDIDATES["lite"]) and len(set(tk4g[1])) == len(tk4g[1])
       and len(set(tk4g[2])) == len(tk4g[2])
       and all(p_ in TF4g.PRESETS and not TF4g.PRESETS[p_]["has_out"] and not TF4g.PRESETS[p_]["control"] for p_ in ts4g)
       and all(isinstance(SC.TFX_COST.get(p_), (tuple, list)) and len(SC.TFX_COST[p_]) == 4
               and all(isinstance(c_, int) and c_ >= 0 for c_ in SC.TFX_COST[p_]) for p_ in ts4g | set(tc4g))
       and not any((TF4g.PRESETS[p_].get("options") or {}).get("blur_em") for p_ in tk4g[2]),
       f"(RI3 R2g-4) what ships: TFX_LITE {tk4g[2]} within TFX_SAFE {tk4g[1]} within the QA's candidates, each lite one a lite "
       f"candidate that blurs nothing by default; none plays an OUT or is the control; TFX_COST holds every one's tweens - the "
       f"seek QA's verdicts decide them (section 7)")

    print("5. studio.motion's, never shadowed, never a pick")
    ok(M.reaper_scene is SC.reaper_scene, "reaper_scene is on studio.motion")
    fake = type(sys)("zz_shadow")
    fake.THEME, fake.ID = {"name": "Shadow"}, "zz_shadow"

    def reaper_scene(ctx, t0, dur, **k):                 # noqa: E306 - a member's theme naming its own template reaper_scene
        return "hijacked"
    fake.TEMPLATES = [reaper_scene]
    ids, load = US._ids, US._load
    US._ids, US._load = (lambda: ["zz_shadow"]), (lambda sid: fake)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            US.register(M)
    finally:
        US._ids, US._load = ids, load
        M.THEMES.pop("zz_shadow", None)
    ok(M.reaper_scene is SC.reaper_scene, "a member's theme naming its own reaper_scene never shadows it (register never overwrites)")
    ok(not AK.pickable(SC.reaper_scene) and "reaper_scene" in AK.EXCLUDE,
       "no pick: never in a member's Animation Builder style nor public.json (animkinds.EXCLUDE)")
    ok(SC.reaper_scene.line_times is True, "hf_build gives it its items' word times (line_times)")
    cl, _ = page(lambda c: SC.reaper_scene(c, 1.0, 6.0, look={"accent": "#FF0000", "display": "Evil"}, **NUM))
    ok("#FF0000" not in "".join(cl.els).upper() and "Evil" not in "".join(cl.els), "a plan's \"look\" never reaches the page (the style's own)")
    ok(not hasattr(DG, "reaper_scene") and DG.diagram_scene.__module__ == "studio.diagram", "diagram_scene stays the Diagram's own")

    print("6. a hostile fuzz")
    rnd, other = random.Random(7), []
    POOL = [None, True, 1, -1, 1e308, float("nan"), float("inf"), "", "x", "<", "</script>", " ", "a" * 500, [], {}, [1, 2], {"a": 1},
            "11.2", "‮", "{", "`", "\\", 10 ** 400, "1,200", 0.5, ["a", "b"], [{"kind": "stat"}]]
    KEYS = ["v", "beat", "title", "items", "kind", "value", "label", "prefix", "suffix", "text", "by", "at_word", "values", "labels",
            "type", "evil", "form", "times"]
    for i in range(2000):
        spec = {k: rnd.choice(POOL) for k in rnd.sample(KEYS, rnd.randint(0, 6))}
        if rnd.random() < 0.6:
            spec["items"] = [{k: rnd.choice(POOL) for k in rnd.sample(KEYS, rnd.randint(0, 6))} for _ in range(rnd.randint(0, 7))]
            for it in spec["items"]:
                if rnd.random() < 0.7:
                    it["kind"] = rnd.choice(["stat", "gauge", "chart", "quote", "pin", None])
        if rnd.random() < 0.5:
            spec.update(v=1, beat=rnd.choice(["number", "quote"]))
        try:
            page(lambda c: SC.reaper_scene(c, 0.0, rnd.choice([0.5, 3.0, 8.0, float("inf"), float("nan")]), **spec))
        except SC.SceneError:
            pass
        except Exception as e:                           # noqa: BLE001
            other.append(f"{type(e).__name__}: {e}"[:120])
    ok(not other, f"2,000 hostile specs: nothing but SceneError ({len(other)} others: {other[:3]})")

    print("7. the seek QA (headless Chrome: forward, backward, fresh - the pairwise set)")
    os.environ.pop("YTA_REAPER_SCENES_UNLOCK", None)
    import itertools
    cs = SC.qa_cases()
    FK = ("layout", "entrance", "camera", "backdrop", "profile")
    axes = [list(SC.QA_FIX)] + [list(SC.FORMS[k]) for k in FK]
    valid = [c for c in itertools.product(*axes) if not (c[5] == "lite" and c[3] != "still")]   # (lite holds its camera)
    need = {(a, c[a], b, c[b]) for c in valid for a, b in itertools.combinations(range(len(axes)), 2)}
    rows = [[f] + [fm[k] for k in FK] for f, fm in cs]
    have = {(a, r[a], b, r[b]) for r in rows for a, b in itertools.combinations(range(len(axes)), 2)}
    ok(need <= have and len(cs) <= 40, f"the pairwise set: {len(cs)} cases cover all {len(need)} pairs of choices")
    pcs7 = SC.qa_place_cases()
    ok(len(pcs7) == 6 * len(SC.QA_PLACE)
       and all(fm["backdrop"] == "map" and fm["layout"] == "centre" and fm["camera"] == "still" for _, fm in pcs7)
       and {(fm["entrance"], fm["profile"]) for _, fm in pcs7} == {(e, p) for e in ("rise", "wipe", "pop") for p in ("lite", "full")},
       "(RI3 SC4) the place cases: each entrance x profile, on the map, centre, held")
    # (RI3 R2g-3) the Text FX cases (out of qa_cases: its set is pinned): each lite candidate at lite / still and at full on still,
    # push and pan, each full one at full on still, push and pan, on the fixtures it draws in turn; what a fixture shows by the
    # budget; the candidates and their costs; the problems split shipped / candidates' own, one verdict line per candidate
    from studio import textfx as TF7
    tcand7 = SC.TFX_CANDIDATES["lite"] + SC.TFX_CANDIDATES["full"]
    tflags7, tttw7 = (SC.TFX_ON, SC.TFX_SAFE, SC.TFX_LITE), SC.TFX_TWEENS
    tpairs7 = lambda p_: ((("lite", "still"),) if p_ in SC.TFX_CANDIDATES["lite"] else ()) + (   # noqa: E731
        ("full", "still"), ("full", "push"), ("full", "pan"))
    tfits7 = lambda p_: [f_ for f_ in SC.QA_TFX if SC._qa_tfx_want(p_, SC.QA_TFX[f_])]   # noqa: E731
    tcs7, tcf7 = SC.qa_tfx_cases(), SC.qa_tfx_cases(full=True)
    tneed7 = {(p_,) + pr_ for p_ in tcand7 for pr_ in tpairs7(p_)}
    ok(sorted((fm["tfx"], fm["profile"], fm["camera"]) for _, fm in tcs7) == sorted(tneed7) and len(tcs7) == 40
       and all(f_ in tfits7(fm["tfx"]) for f_, fm in tcs7) and {f_ for f_, _ in tcs7} == set(SC.QA_TFX)
       and all(len({f_ for f_, fm in tcs7 if fm["tfx"] == p_}) == min(len(tfits7(p_)), len(tpairs7(p_))) for p_ in tcand7)
       and sorted((f_, fm["tfx"], fm["profile"], fm["camera"]) for f_, fm in tcf7)
       == sorted((f_, p_) + pr_ for p_ in tcand7 for f_ in tfits7(p_) for pr_ in tpairs7(p_))
       and all(f_.startswith("tfx_") and fm["camera"] != "tilt" and (fm["profile"] == "full" or fm["camera"] == "still")
               and list(fm) == ["layout", "entrance", "camera", "backdrop", "dim", "profile", "tfx"] for f_, fm in tcs7 + tcf7),
       f"(RI3 R2g-3) the Text FX cases, out of qa_cases: each of the {len(tcand7)} candidates once at each pair that proves it "
       f"(lite / still for a lite one; full / still, push, pan), on the fixtures it draws in turn - {len(tcs7)} cases; --full: "
       f"every fixture it draws at each pair ({len(tcf7)})")
    tlk7 = DG.ctx_look(M.Ctx(tempfile.mkdtemp(prefix="pg_", dir=TMP)))
    tw7 = {(p_, f_): SC._qa_tfx_want(p_, SC.QA_TFX[f_]) for p_ in ("ks38", "ks21", "ks39", "ks07", "ks15", "ks34")
           for f_ in SC.QA_TFX}
    try:
        SC.TFX_TWEENS = 38
        tw38 = SC._qa_tfx_want("ks21", SC.QA_TFX["tfx_dates"])
        SC.TFX_TWEENS = 12
        tw12 = SC._qa_tfx_want("ks15", SC.QA_TFX["tfx_rows"])
    finally:
        SC.TFX_TWEENS = tttw7
    tx37 = ["xt", "x0", "x1"]
    ok(len(SC.QA_TFX["tfx_title"]["title"]) == 40 and len(SC._title_lines(tlk7, SC.QA_TFX["tfx_title"]["title"]) or []) == 2
       and "MONTRÉAL'S HARBOUR PILOT" in [i_.get("text") for i_ in SC.QA_TFX["tfx_rows"]["items"]]
       and [i_["kind"] for i_ in SC.QA_TFX["tfx_dates"]["items"]] == ["event", "event"]
       and all(tw7[(p_, "tfx_title")] is None and tw7[(p_, "tfx_rows")] == ["xt"] and tw7[(p_, "tfx_dates")] == tx37
               for p_ in ("ks38", "ks21"))
       and all(tw7[(p_, "tfx_title")] == ["xt"] and tw7[(p_, "tfx_rows")] == tx37 and tw7[(p_, "tfx_dates")] == tx37
               for p_ in ("ks39", "ks07", "ks15", "ks34"))
       and tw38 == ["xt"] and tw12 is None,
       "(RI3 R2g-3) the Text FX fixtures: the 40-character title on 2 lines, the widest row (an accent, a possessive) among 2, "
       "2 dates; by the budget a preset of 2 or 3 tweens a letter never shows the long title, over the rows their title alone, "
       "over the dates all 3 units (39 of 40 at 3 a letter - at 38 the title alone); a cheap one every unit; a line preset "
       "whose rows' line breaks would decide it (a budget of 12) is never run")
    ok(SC.TFX_CANDIDATES == {"lite": ("ks22", "ks34", "ks38", "ks39", "ks40", "ks41", "ks42"),
                             "full": ("ks07", "ks15", "ks21", "ks28")}
       and set(SC.TFX_CANDIDATES["full"]) == set(TF7.MIX_IDS) and set(SC.TFX_LITE) <= set(SC.TFX_SAFE) <= set(tcand7)
       and all(p_ in TF7.PRESETS and not TF7.PRESETS[p_]["has_out"] and not TF7.PRESETS[p_]["control"] for p_ in tcand7)
       and not any((TF7.PRESETS.get(p_) or {}).get("options", {}).get("blur_em") for p_ in SC.TFX_CANDIDATES["lite"])
       and {p_: SC.TFX_COST.get(p_) for p_ in tcand7} == {
           "ks22": (2, 0, 0, 0), "ks34": (0, 0, 1, 0), "ks38": (2, 0, 0, 0), "ks39": (1, 0, 0, 0), "ks40": (0, 1, 0, 0),
           "ks41": (2, 0, 0, 0), "ks42": (2, 0, 0, 0), "ks07": (0, 5, 0, 0), "ks15": (0, 0, 3, 0), "ks21": (3, 0, 0, 0),
           "ks28": (3, 0, 0, 0)},
       "(RI3 R2g-3) the candidates: 7 lite ones that draw no filter by default (ks22's blur_em 0.0), the 4 full ones textfx "
       "mixes (MIX_IDS) - none plays an OUT, none is the control; TFX_COST holds each one's run-time tweens per letter / word "
       "/ line / root as read from its js; what ships lies within them")
    tl7 = ["3:stats:centre/rise/still/footage/lite: forward != backward at 1.0 s: element 4 opacity 0.100 / 0.200",
           "50:tfx_rows:left_third/rise/still/stage/lite#ks34: text fx rdz1x0: at rest 'M' is not shown whole (opacity 0.500)",
           "51:tfx_rows:right_third/wipe/still/plain/lite#ks38: refused - the list is too long for its place",
           "52:tfx_dates:centre/pop/pan/plain/full#ks34: console: [textfx] ks34: TypeError",
           "53:tfx_title:band/wipe/push/stage/full#ks07: text fx: the presets added 9 tweens at run time",
           "page: TypeError: x is not defined", "the QA harness failed: x"]
    tst7 = [{"id": f"{k_}:tfx_dates:centre/rise/{c_}/plain/{p_}#ks38"}
            for k_, (p_, c_) in enumerate((("lite", "still"), ("full", "still"), ("full", "push"), ("full", "pan")))]
    try:
        SC.TFX_LITE, SC.TFX_SAFE = ("ks34",), ("ks34",)
        tsp0 = SC.qa_split(tl7)
        tvd0 = SC.qa_verdicts(tst7 + [{"id": "9:tfx_dates:centre/rise/still/plain/full#ks07"}],
                              ["2:tfx_dates:centre/rise/push/plain/full#ks38: text fx rdz1x0: still changing at 3.100 s"])
        SC.TFX_LITE, SC.TFX_SAFE = ("ks34", "ks38"), ("ks34", "ks38", "ks07")
        tsp1 = SC.qa_split(tl7)
    finally:
        SC.TFX_ON, SC.TFX_SAFE, SC.TFX_LITE = tflags7
    ok(tsp0 == ([tl7[i_] for i_ in (0, 1, 3, 5, 6)], [tl7[2], tl7[4]]) and tsp1 == (tl7, []) and len(tvd0) == len(tcand7)
       and tvd0[2] == ("text fx ks38 (lite candidate, not shipped): lite/still 1/1, full/still 1/1, full/push 0/1, full/pan 1/1 "
                       "clean - lite PASS, full FAIL")
       and tvd0[1].startswith("text fx ks34 (lite candidate, ships at lite and full): lite/still 0/0,")
       and tvd0[1].endswith(" clean - lite FAIL, full FAIL")
       and tvd0[7] == "text fx ks07 (full candidate, not shipped): full/still 1/1, full/push 0/0, full/pan 0/0 clean - full FAIL",
       f"(RI3 R2g-3) the problems split: a Text FX case's line whose preset does not ship at its profile (TFX_LITE at lite, "
       f"TFX_SAFE at full) is a candidate's own, never a failed QA - every other line (no Text FX, a shipped preset's case, the "
       f"page's) is; one verdict line per candidate, a pair passing with a case and no problem ({tsp0[1][:1]})")
    from studio import geomap as GQ7
    dq7, keepq7, pon7 = os.path.join(TMP, "qa_build7"), GQ7.CACHE, SC.PLACE_ON
    lon7, ton7, von7, xon7 = SC.LIST_ON, SC.TIMELINE_ON, SC.VERSUS_ON, SC.EXPLAIN_ON
    tfx7 = SC.TFX_ON                                     # (RI3 R2f-6: Text FX as found - the QA turns it on in its own call)
    qcs7, qref7 = SC.qa_build(dq7, log=lambda m: None)
    pq7 = [c for c in qcs7 if c["id"].split(":")[1].startswith("place")]
    src7 = [m for c in pq7 for m in re.findall(r'src="media/([^"]+)"', c["html"])]
    idx7 = open(os.path.join(dq7, "index.html"), encoding="utf-8").read()
    ok(not qref7 and len(pq7) == len(pcs7) and src7 and all(os.path.isfile(os.path.join(dq7, "media", m)) for m in src7)
       and all(any(m.endswith("_base.jpg") for m in re.findall(r'src="media/([^"]+)"', c["html"])) for c in pq7)
       and len(set(src7)) == len(src7) and '<script src="gsap.min.js">' in idx7 and "https://" not in idx7.split("<style>")[0]
       and os.path.isfile(os.path.join(dq7, "gsap.min.js"))
       and len([c for c in qcs7 if "@" in c["id"]]) == (len(SC.QA_TIMING) + len(SC.QA_LIST_TIMING) + len(SC.QA_TIMELINE_TIMING)
                                                         + len(SC.QA_VERSUS_TIMING) + len(SC.QA_EXPLAIN_TIMING))
       and SC.UNLOCKED is U0 and SC.PLACE_ON is pon7 and SC.LIST_ON is lon7 and SC.TIMELINE_ON is ton7 and SC.VERSUS_ON is von7
       and SC.EXPLAIN_ON is xon7
       and GQ7.CACHE == keepq7,
       f"(RI3 SC4) the QA page: {len(pq7)} place cases on a stand-in map - their pictures beside the page, one name per case; "
       f"{len(SC.QA_TIMING)} timing cases; GSAP from the tool's own copy (no network); the switches and the map cache as found "
       f"({qref7[:2]}, {src7[:2]})")
    lq7 = [c for c in qcs7 if c["id"].split(":")[1].startswith("list")]
    ok(len(lq7) == len(SC.qa_list_cases()) + len(SC.QA_LIST_TIMING) and not any(":list" in r for r in qref7)
       and all(c["html"].count("rdz-row") == len(SC.QA_LIST[c["id"].split(":")[1]]["items"]) for c in lq7),
       f"(RI3 R2a) the QA page: {len(lq7)} list cases - each fixture on each of its layouts, a short shot, its own pace - every row "
       f"drawn, the list beat off again after ({SC.LIST_ON})")
    tq7 = [c for c in qcs7 if c["id"].split(":")[1].startswith("tl")]
    ok(len(tq7) == len(SC.qa_timeline_cases()) + len(SC.QA_TIMELINE_TIMING) and not any(":tl" in r for r in qref7)
       and all(c["html"].count("rdz-event") == len(SC.QA_TIMELINE[c["id"].split(":")[1]]["items"]) and "rdz-axis" in c["html"]
               for c in tq7),
       f"(RI3 R2b) the QA page: {len(tq7)} timeline cases - each fixture with each entrance, a short shot, its own pace - every "
       f"event drawn on its axis, the timeline beat off again after ({SC.TIMELINE_ON})")
    vq7 = [c for c in qcs7 if c["id"].split(":")[1].startswith("vs_")]
    ok(len(vq7) == len(SC.qa_versus_cases()) + len(SC.QA_VERSUS_TIMING) and not any(":vs_" in r for r in qref7)
       and all(c["html"].count("rdz-side") == 2 and "rdz-vsarrow" in c["html"] for c in vq7),
       f"(RI3 R2c) the QA page: {len(vq7)} versus cases - each fixture with each entrance, a short shot, its own pace - both sides "
       f"and the arrow drawn, the versus beat off again after ({SC.VERSUS_ON})")
    xq7 = [c for c in qcs7 if c["id"].split(":")[1].startswith("ex_")]
    ok(len(xq7) == len(SC.qa_explain_cases()) + len(SC.QA_EXPLAIN_TIMING) and not any(":ex_" in r for r in qref7)
       and all(c["html"].count("rdz-xitem") >= 3 and "rdz-xarrow" in c["html"] for c in xq7),
       f"(RI3 R2d) the QA page: {len(xq7)} explain cases - each fixture with each entrance, a short shot, its own pace - its items "
       f"and arrows drawn, the explain beat off again after ({SC.EXPLAIN_ON})")
    # (RI3 R2f-6) the font hook page, read without Chrome: one Text FX title in hf_build's own skeleton, every font URL '?hook'
    from studio import textfx as TF7, hf_build as HB7
    hp7, hjp7 = os.path.join(dq7, "hook.html"), os.path.join(dq7, "hook.json")
    hpg7 = open(hp7, encoding="utf-8").read() if os.path.isfile(hp7) else ""
    hj7 = json.load(open(hjp7, encoding="utf-8")) if os.path.isfile(hjp7) else {}
    bare7 = "<script>\nwindow.__timelines = window.__timelines || {};\nconst tl = gsap.timeline({ paused: true });\n"
    js7 = hpg7.split(bare7, 1)[1] if bare7 in hpg7 else ""
    fu7 = re.findall(r"url\('([^']*)'\)", hpg7)
    ok("ks34" in TF7.PRESETS and hpg7.count("<script data-lib>") == 1 and hpg7.count("<script>") == 1
       and "\n</div>\n" + HB7._lib_script(["ks34"]) + bare7 in hpg7
       and hpg7.endswith('\nwindow.__timelines["main"] = tl;\n</script>\n</body></html>')
       and '<div id="root" data-composition-id="main" ' in hpg7 and TF7.css("ksfx") in hpg7.split("</head>")[0]
       and SC.TFX_ON is tfx7 and not [r for r in qref7 if r.startswith("hook:")],
       f"(RI3 R2f-6) the font hook page (hook.html): hf_build's own skeleton - its root main, the presets' CSS in its head, ONE "
       f"<script data-lib> (hf_build's _lib_script: ks34 + the hook) right before the bare script that registers its timeline at "
       f"once; Text FX on in the QA's own call only ({len(hpg7)} characters, Text FX {SC.TFX_ON} after it)")
    ok(len(fu7) >= M.font_css().count("@font-face")
       and all(u.startswith("fonts/") and u.endswith("?hook") and os.path.isfile(os.path.join(dq7, u.split("?")[0])) for u in fu7)
       and hpg7.count('class="ksfx"') == 1 and js7.count("(window.__rsTfx=window.__rsTfx||[]).push(function(){ksfxPlay(tl, ") == 1
       and '"ks34", 1.100, 2.000, {});' in js7 and js7.count(TF7.marker_js(1.1, SC.TFX_IN + TF7.MARK_PAD)) == 1
       and hj7.get("rest") == round(1.0 + 6.0 - SC.QA_REST, 3) and hj7.get("at") == round(1.1 + SC.TFX_IN / 2, 3)
       and len(hj7.get("units") or []) == 1,
       f"(RI3 R2f-6) ... every font URL '?hook' (never cached: the QA holds them 1.5 s; their files beside the page); its title "
       f"ONE .ksfx root, one queued ks34 call (1.100 s, dur 2.000), its marker; hook.json: its rest time, the middle of its IN "
       f"({hj7}, {len(fu7)} fonts)")
    # (RI3 R2f-6 review) the hook page's scene draws ks34 whatever the shipped tuples hold: widened for its own draw only
    on7h, lt7h, sf7h, ul7h = SC.TFX_ON, SC.TFX_LITE, SC.TFX_SAFE, SC.UNLOCKED
    hk7r, hk7n, hk7id = [], None, False
    try:
        SC.TFX_ON, SC.UNLOCKED, SC.TFX_LITE, SC.TFX_SAFE = True, True, ("ks22",), ("ks22",)
        lt7b, sf7b = SC.TFX_LITE, SC.TFX_SAFE
        with contextlib.redirect_stdout(io.StringIO()):
            hk7n = SC._qa_hook(tempfile.mkdtemp(prefix="hk7_", dir=TMP), {"layout": "centre", "entrance": "rise",
                               "camera": "still", "backdrop": "footage", "dim": 0.45, "profile": "lite", "tfx": "ks34"},
                               hk7r, log=lambda m: None)
        hk7id = SC.TFX_LITE is lt7b and SC.TFX_SAFE is sf7b
    finally:
        SC.TFX_ON, SC.TFX_LITE, SC.TFX_SAFE, SC.UNLOCKED = on7h, lt7h, sf7h, ul7h
    ok(isinstance(hk7n, dict) and hk7n.get("libs") == ["ks34"] and len(hk7n.get("units") or []) == 1 and not hk7r and hk7id,
       f"(RI3 R2f-6 review) the font hook page's scene draws ks34 though the shipped tuples hold only ks22 - allowed for its "
       f"own draw, the tuples as found after it ({hk7r[:1]})")
    hpf7 = getattr(SC, "_qa_hook_probs", None)
    hgood7 = {"early_a": False, "reg_a": True, "reg_b": True, "moved": True, "same": True, "n": 12, "diff": ""}
    hv7 = [hpf7(x) for x in (hgood7, dict(hgood7, early_a=True), dict(hgood7, reg_a=False, same=False, n=0),
                             dict(hgood7, reg_b=False, same=False), dict(hgood7, moved=False),
                             dict(hgood7, same=False, diff="letter 3 box[0] 101.00 / 96.50"), None,
                             {"error": "Navigation timeout of 120000 ms exceeded"})] if callable(hpf7) else []
    ok(len(hv7) == 8 and hv7[0] == [] and all(len(v) == 1 and v[0].startswith("hook: ") for v in hv7[1:])
       and "before its fonts loaded" in hv7[1][0] and "never registered" in hv7[2][0] and "never registered" in hv7[3][0]
       and "never moved" in hv7[4][0] and "letter 3 box[0] 101.00 / 96.50" in hv7[5][0] and "no result" in hv7[6][0]
       and "Navigation timeout" in hv7[7][0],
       f"(RI3 R2f-6) qa()'s verdict on the hook page: none for a timeline that waited for its fonts, played its preset and stood "
       f"the same at rest both ways; ONE problem line each for a registration at 300 ms with its fonts held, none in 30 s, letters "
       f"that never moved, letters at rest that differ, no result, a page not checked ({[v[0][:40] for v in hv7[1:] if v]})")
    # (RI3 R2g-3) the Text FX cases on the QA page: each drawn with exactly the units it is built for, on a page that loads every
    # candidate's preset and textfx's CSS; Text FX on for them alone - the switch and its tuples as found after
    tfq7 = [c for c in qcs7 if "#" in c["id"]]
    tpid7 = lambda c_: c_["id"].rsplit("#", 1)[1]   # noqa: E731
    tsuf7 = lambda c_: sorted((re.search(r"x(?:t|\d+)$", str(u_.get("id"))) or [""])[0]   # noqa: E731
                              for u_ in c_.get("tfx") or [])
    tok7 = [c for c in tfq7
            if tsuf7(c) == sorted(SC._qa_tfx_want(tpid7(c), SC.QA_TFX[c["id"].split(":")[1]]) or ["?"])
            and c["tfx_cost"] == sum(u_["cost"] for u_ in c["tfx"]) <= SC.TFX_TWEENS and c["box"] == list(DG.box(c["camera"]))
            and all(u_.get("lines") and abs(u_["end"] - u_["t"] - SC.TFX_IN) < 2e-3
                    and f'<div class="ksfx" id="{u_["id"]}"' in c["html"]
                    and c["js"].count(f'document.getElementById("{u_["id"]}"), "{tpid7(c)}"') == 1 for u_ in c["tfx"])]
    tlib7 = "<script>" + TF7.js_bundle(tcand7) + "</script>"
    ok(len(tfq7) == len(tcs7) and len(tok7) == len(tfq7) and not any("#" in r_ for r_ in qref7)
       and not any(k_ in c for c in qcs7 if "#" not in c["id"] for k_ in ("tfx", "box", "tfx_cost"))
       and idx7.count(tlib7) == 1 and idx7.count(TF7.css("ksfx")) == 1 and -1 < idx7.find(tlib7) < idx7.find("</head>")
       and SC.TFX_ON is tflags7[0] and SC.TFX_SAFE is tflags7[1] and SC.TFX_LITE is tflags7[2],
       f"(RI3 R2g-3) the QA page: {len(tfq7)} Text FX cases, each drawn with exactly the units it is built for - its title's, "
       f"rows' or dates' letters, one queued preset call each - with their IN's end, the camera's box and the tweens its presets "
       f"add (within TFX_TWEENS); every candidate's preset and textfx's CSS in its head; Text FX on for them alone - the switch "
       f"and its tuples as found after ({[c['id'] for c in tfq7 if c not in tok7][:3]})")
    st7, hk7 = [], {}
    got = SC.qa(log=lambda m: print("  " + m), stats=st7, hook=hk7)
    if got is None:
        print("  WARN the seek QA did not run here (no node / Chrome) - run python -m studio.scenes qa on a PC that renders")
    else:
        n, probs = got
        tall7 = probs                                    # (RI3 R2g-3: the checks below read qa_split's first list - a Text FX
        probs, tcp7 = SC.qa_split(tall7)                 #  candidate's own problems never fail the QA)
        tvd7 = SC.qa_verdicts(st7, tall7)
        for v_ in tvd7:                                  # (one verdict line per candidate: what R2g-4 ships)
            print("  " + v_)
        tran7 = {(m_.group(3), m_.group(2), m_.group(1))
                 for m_ in (SC._QA_TFX_ID.fullmatch(str(s_.get("id"))) for s_ in st7) if m_}
        ok(tneed7 <= tran7 and len(tvd7) == len(tcand7),
           f"(RI3 R2g-3) the QA seeked every Text FX candidate at each pair that proves it, one verdict line each "
           f"({len(tcp7)} problems of candidates only: {tcp7[:2]})")
        ship4g = {p_: next((v_ for v_ in tvd7 if v_.startswith(f"text fx {p_} (")), "") for p_ in SC.TFX_SAFE + SC.TFX_LITE}
        ok(all("lite PASS" in ship4g[p_] for p_ in SC.TFX_LITE) and all("full PASS" in ship4g[p_] for p_ in SC.TFX_SAFE),
           f"(RI3 R2g-4) what ships is what this QA proved - each TFX_LITE preset clean at lite on still, each TFX_SAFE one at "
           f"full on still, push and pan ({[v_ for v_ in ship4g.values() if 'FAIL' in v_ or not v_][:2]})")
        # (RI3 R2g-3, for R2g-2's checks) a drawn ks34 case broken on purpose - a letter of its first item set half see-through,
        # blurred and turned over after its IN, a box of 10 px, a line not its own, a unit never drawn, 0 tweens estimated -
        # seeked alone in the same harness: each kind of problem is seen
        tb7 = next((c for c in tfq7 if c["id"].endswith("/full#ks34") and len(c["tfx"]) > 1), None)
        tk7 = (": not drawn", "is not shown whole", "still has a filter", "is still transformed", "lies outside its box",
               "line 1 reads", "- its IN ends at", "the presets added")
        tr7 = None
        if tb7 is not None:
            import subprocess
            from studio import gtaui as GU7
            tu7 = next(u_ for u_ in tb7["tfx"] if u_["id"].endswith("x0"))   # (a row's / a date's unit: under the camera)
            tt7 = dict(tb7, id="trip7", box=[0, 0, 10, 10], tfx_cost=0,
                       js=tb7["js"] + f'tl.set("#{tu7["id"]} .ch",{{opacity:0.5,filter:"blur(3px)",rotation:180}},'
                                      f'{tu7["end"] + 0.5:.3f});',
                       tfx=[dict(u_, lines=["NOT ITS LINE"] + list(u_["lines"][1:])) if u_ is tu7 else u_ for u_ in tb7["tfx"]]
                       + [{"id": "nosuch7", "lines": ["X"], "t": 1.1, "end": 2.0}])
            with open(os.path.join(dq7, "index.html"), "w", encoding="utf-8") as fht7:
                fht7.write(re.sub(r"window\.SCENES_CASES = .*?;</script>",
                                  lambda m_: f"window.SCENES_CASES = {GU7.script(json.dumps([tt7]))};</script>", idx7, count=1,
                                  flags=re.S))
            try:                                         # (R2g-3 review: the tripwire's own Chrome run opens no font hook
                os.remove(os.path.join(dq7, "hook.json"))   #  page again - the selftest's own folder)
            except OSError:
                pass
            try:
                pr7 = subprocess.run(["node", os.path.join(SC.QA_DIR, "scenes_qa.js"), dq7, os.path.join(TMP, "trip7.json")],
                                     cwd=ROOT, capture_output=True, text=True, errors="replace", timeout=600)
                if pr7.returncode == 0:
                    with open(os.path.join(TMP, "trip7.json"), encoding="utf-8") as fht7:
                        tr7 = json.load(fht7)["cases"][0]["problems"]
            except (OSError, ValueError, KeyError, IndexError, subprocess.TimeoutExpired):
                tr7 = None
        if tr7 is None:
            print("  WARN the Text FX tripwire case did not run here (no ks34 case at full drawn, or its Chrome did not start)")
        else:
            ok(all(any(k_ in p_ for p_ in tr7) for k_ in tk7),
               f"(RI3 R2g-2 / R2g-3) the page's Text FX checks each see their problem in a case broken on purpose - not drawn, "
               f"not whole, a filter, a transform, out of its box, a line not its own, still changing after its IN, more tweens "
               f"than estimated (unseen: {[k_ for k_ in tk7 if not any(k_ in p_ for p_ in tr7)]})")
        ok(not probs, f"{n} cases seeked forward, backward and fresh: the same frames, texts in frame at rest, no console error, "
                      f"every picture loaded, lite with no filter or shadow ({len(probs)} problems: {probs[:3]})")
        h7 = [s for s in st7 if "/still/" in str(s["id"]) and "@" not in str(s["id"])]
        hmin7 = min((s["hold"] for s in h7 if s["hold"] is not None), default=None)
        ok(any((s.get("glows") or 0) > 0 for s in st7 if "/full" in str(s["id"])),
           "(RI3 SC4d) the full-profile glow check saw glows - never a check over nothing")
        ok(h7 and hmin7 is not None and all(s["hold"] is not None for s in h7) and hmin7 >= 0.4,
           f"(RI3 SC4) every held 6 s scene stands still at least 0.4 s before its cut - Fast export captures it as one hold of 2 "
           f"frames ({len(h7)} cases, the shortest {hmin7} s)")
        nt7 = len(SC.QA_FIX["stats"]["title"].replace(" ", ""))
        ok(hk7.get("early_a") is False and hk7.get("reg_a") is True and hk7.get("reg_b") is True and hk7.get("moved") is True
           and hk7.get("same") is True and hk7.get("n") == nt7 and not [p for p in probs if p.startswith("hook")],
           f"(RI3 R2f-6) the font hook proven in Chrome on hf_build's own page: its fonts held 1.5 s - not registered at 300 ms, "
           f"registered once they loaded, its preset played; at once - the same; its title's {nt7} letters at rest the same both "
           f"ways ({hk7})")
    ok(SC.UNLOCKED is U0 and os.environ.get("YTA_REAPER_SCENES_UNLOCK") is None, "the QA unlocks nothing outside itself (it leaves "
       "the switch as it found it)")
    # (RI3 SC4) the render gate's arithmetic (tools/scenes_gate.py) and its lever, "lite everywhere"
    import tools.scenes_gate as GT7
    pl7 = {"shots": [{"id": 1, "template": {"type": "reaper_scene", "beat": "number"}}, {"id": 2, "template": {"type": "ab_x"}},
                     {"id": 3}]}
    sp7, ns7 = GT7.strip_scenes(pl7)
    ok(ns7 == 1 and "template" not in sp7["shots"][0] and sp7["shots"][1]["template"]["type"] == "ab_x" and "template" in pl7["shots"][0]
       and GT7.verdict([100, 104], [90, 92]) == {"ratio": round(102 / 91, 3), "pass": True, "noisy": False}
       and GT7.verdict([130], [100])["pass"] is False and GT7.verdict([100, 130], [100, 101])["noisy"] is True
       and GT7.verdict([100, 130], [100, 101])["pass"] is False and GT7._gate_id("x_p1") == GT7._gate_id("x_p1")
       and GT7.verdict([100], [100])["pass"] is False,
       "(RI3 SC4) the render gate: S leaves out only the scenes (the source plan untouched); ratio = median(B) / median(S), a pass "
       "at 1.25 at most and only with 2+ renders of each; two renders of one variant 15 % apart are noisy - never a pass")
    keepg7 = GT7.PROJ
    try:
        GT7.PROJ = os.path.join(TMP, "gate_projects7")
        os.makedirs(os.path.join(GT7.PROJ, "vid_p2"), exist_ok=True)
        os.makedirs(os.path.join(GT7.PROJ, "vid"), exist_ok=True)
        with open(os.path.join(GT7.PROJ, "vid_p2", "plan.json"), "w", encoding="utf-8") as fh7:
            json.dump({"shots": []}, fh7)
        okp7 = [GT7._part_ok(x) for x in ("vid_p2", "vid", "../vid_p2", "a/vid_p2", "C:\\vid_p2", "nothere_p1")]
    finally:
        GT7.PROJ = keepg7
    fm7 = GT7.forms({"shots": [{"template": {"type": "reaper_scene", "form": {"profile": "lite", "camera": "still",
                                                                              "backdrop": "footage"}}},
                               {"template": {"type": "ab_x"}}, {"id": 3}]})
    ok(okp7 == [True, False, False, False, False, False]
       and fm7 == {"profile": {"lite": 1}, "camera": {"still": 1}, "backdrop": {"footage": 1}},
       f"(RI3 SC4e) the gate takes only a part folder projects/<name>_p<N> with its plan - never a path, a main project or '..'; its "
       f"record says which profile was measured (a pass at lite says nothing of full) ({okp7})")
    from studio import render_parts as RP7, preflight as PF7
    # (RI3 SC4f) the gate's run, render-free: ONE warm-up render of B first (the cold start), never counted - then B S S B; a failed
    # warm-up = nothing valid to measure (no timed render)
    keepr7 = (GT7.PROJ, GT7.LOCK, GT7.make, GT7.build, GT7.fx_read, RP7._render, RP7.mem_avail, RP7._hf_running)
    runs7 = []
    try:
        GT7.PROJ = os.path.join(TMP, "gate_run7")
        GT7.LOCK = os.path.join(GT7.PROJ, "_gate.lock")
        os.makedirs(os.path.join(GT7.PROJ, "vid_p2"), exist_ok=True)
        with open(os.path.join(GT7.PROJ, "vid_p2", "plan.json"), "w", encoding="utf-8") as fh7:
            json.dump({"shots": [{"id": 1, "template": {"type": "reaper_scene"}}]}, fh7)

        def mk7(part, v, made):
            sl7 = f"_gate_t7_{v}"
            made += [sl7, sl7 + "_p1"]
            os.makedirs(os.path.join(GT7.PROJ, sl7 + "_p1"), exist_ok=True)
            with open(os.path.join(GT7.PROJ, sl7 + "_p1", "plan.json"), "w", encoding="utf-8") as fh:
                json.dump({"shots": [{"id": 1, "template": {"type": "reaper_scene", "form": {"profile": "lite"}}}]}, fh)
            return sl7, 1, False
        os.makedirs(os.path.join(GT7.PROJ, "vid_p3"), exist_ok=True)
        with open(os.path.join(GT7.PROJ, "vid_p3", "plan.json"), "w", encoding="utf-8") as fh7:
            json.dump({"shots": [{"id": 1, "template": {"type": "reaper_scene"}}]}, fh7)
        GT7.make, GT7.build, GT7.fx_read = mk7, (lambda slug: (0.1, 1 if slug.endswith("_B") else 0)), (lambda slug: {})
        RP7.mem_avail, RP7._hf_running = (lambda: (1.0,)), (lambda: False)
        held7 = []

        def rn7(seq, oks, times):
            def f(slug, n, workers=1):
                seq.append(slug[-1])
                held7.append(os.path.exists(GT7.LOCK))
                o = oks.pop(0)
                if o == "raise":
                    raise RuntimeError("a render that raises")
                return None, o, times.pop(0)
            return f
        # (a) two parts: each warms up once, then B S S B;  (b) part 1's warm-up fails - part 2 still measured
        for parts7, oks7, t7 in ((["vid_p2", "vid_p3"], [True] * 10, [300.0, 100.0, 100.0, 101.0, 99.0] * 2),
                                 (["vid_p2", "vid_p3"], [False] + [True] * 5, [300.0] + [300.0, 100.0, 100.0, 101.0, 99.0])):
            seq7 = []
            RP7._render = rn7(seq7, list(oks7), list(t7))
            runs7.append((seq7, GT7.run(parts7, reps=2, say=lambda *a: None)))
        # (c) a part whose B draws no scene: no warm-up, no render;  (d) a warm-up that RAISES: the lock and the copies still go
        GT7.build = lambda slug: (0.1, 0)
        seq7c = []
        RP7._render = rn7(seq7c, [True] * 5, [100.0] * 5)
        rc7 = GT7.run(["vid_p2"], reps=2, say=lambda *a: None)[0]
        GT7.build = lambda slug: (0.1, 1 if slug.endswith("_B") else 0)
        seq7d, raised7 = [], False
        RP7._render = rn7(seq7d, ["raise"], [0.0])
        try:
            GT7.run(["vid_p2"], reps=2, say=lambda *a: None)
        except RuntimeError:
            raised7 = True
        left7 = [d for d in os.listdir(GT7.PROJ) if d.startswith("_gate_") or d == "_gate.lock"]
    finally:
        GT7.PROJ, GT7.LOCK, GT7.make, GT7.build, GT7.fx_read, RP7._render, RP7.mem_avail, RP7._hf_running = keepr7
    (sq7a, ra7), (sq7b, rb7) = runs7
    ok(sq7a == ["B", "B", "S", "S", "B"] * 2 and len(ra7) == 2 and all(r["warmup"]["seconds"] == 300.0 and r["warmup"]["ok"] is True
                                                                       and "free_gb_floor" in r["warmup"] for r in ra7)
       and all([x["seconds"] for x in r["renders"]] == [100.0, 100.0, 101.0, 99.0] and r["verdict"]["pass"] is True for r in ra7)
       and ra7[0]["spread"] == {"B": round(100 / 99 - 1, 3), "S": round(101 / 100 - 1, 3)}
       and sq7b == ["B", "B", "B", "S", "S", "B"] and len(rb7) == 2 and rb7[0]["verdict"]["pass"] is False
       and "warm-up" in rb7[0]["verdict"]["why"] and not rb7[0]["renders"] and rb7[1]["verdict"]["pass"] is True
       and len(held7) == 17 and all(held7) and not os.path.exists(os.path.join(TMP, "gate_run7", "_gate.lock")),
       f"(RI3 SC4f) the gate's run: each part warms up once with B, never counted (a 300 s cold start leaves a 100 s B / S pair "
       f"PASS), the spread of each variant recorded; a failed warm-up: that part has no timed render, the next part is measured; "
       f"the lock held while rendering, let go after ({sq7a}, {sq7b})")
    ok(seq7c == [] and "warmup" not in rc7 and rc7["verdict"]["pass"] is False and raised7 and seq7d == ["B"] and left7 == [],
       f"(RI3 SC4f) a part whose B draws none of its scenes: no warm-up, no render; a warm-up that raises: the lock and every "
       f"throwaway copy are still removed ({seq7c}, {seq7d}, {left7})")
    # (RI3 R2g-5) Text FX in the gate: N = B's plan with its scenes' Text FX left out (strip_tfx), made only when B's plan holds
    # some - after the warm-up B S N, then N S B; verdict_fx = verdict(B, N) under the same rule, the part passes only when both
    # pass; N must draw B's scenes and B its Text FX (read off the pages), else nothing valid to compare - no render
    pl5g = {"shots": [{"id": 1, "template": {"type": "reaper_scene", "beat": "number", "form": {
        "profile": "lite", "camera": "still", "backdrop": "footage", "tfx": "ks34"}}},
        {"id": 2, "template": {"type": "reaper_scene", "beat": "quote", "form": {
            "profile": "lite", "camera": "push", "backdrop": "footage"}}},
        {"id": 3, "template": {"type": "ab_x", "form": {"tfx": "ks34"}}}, {"id": 4}]}
    f15g, f25g = pl5g["shots"][0]["template"]["form"], pl5g["shots"][1]["template"]["form"]
    js5g, stf5g = json.dumps(pl5g, sort_keys=True), getattr(GT7, "strip_tfx", lambda p: p)   # (without it: fail, never crash)
    st5g, fm5g = stf5g(pl5g), {"profile": {"lite": 2}, "camera": {"still": 1, "push": 1}, "backdrop": {"footage": 2}}
    ok(json.dumps(pl5g, sort_keys=True) == js5g and "tfx" not in st5g["shots"][0]["template"]["form"]
       and dict(st5g["shots"][0], template=dict(st5g["shots"][0]["template"], form=dict(st5g["shots"][0]["template"]["form"],
                                                                                        tfx="ks34"))) == pl5g["shots"][0]
       and st5g["shots"][1:] == pl5g["shots"][1:] and stf5g({"shots": None}) == {"shots": None}
       and GT7.forms(pl5g) == dict(fm5g, tfx={"ks34": 1}) and list(GT7.forms(pl5g))[-1:] == ["tfx"] and GT7.forms(st5g) == fm5g,
       f"(RI3 R2g-5) the gate's N: strip_tfx leaves out only the scenes' Text FX - each form's 'tfx' (another template's form "
       f"kept, the source plan untouched); forms() tallies the presets measured, only when a scene's form has one "
       f"({GT7.forms(pl5g).get('tfx')}; the pinned tally above, with none, as before)")
    keep5g = (GT7.PROJ, GT7.LOCK, GT7.build, GT7.fx_read, RP7._render, RP7.mem_avail, RP7._hf_running)
    seen5g, on5g = {}, [True, 0]                         # (the page build below: Text FX drawn?, scenes N draws fewer)
    try:
        GT7.PROJ = os.path.join(TMP, "gate_fx5g")
        GT7.LOCK = os.path.join(GT7.PROJ, "_gate.lock")
        for p5g in ("vid_p2", "vid_p3"):
            os.makedirs(os.path.join(GT7.PROJ, p5g), exist_ok=True)
            with open(os.path.join(GT7.PROJ, p5g, "plan.json"), "w", encoding="utf-8") as fh5g:
                json.dump(pl5g, fh5g)

        def bd5g(slug):                                  # (hf_build, render-free, over make()'s REAL copies: a scene layer a
            d = os.path.join(GT7.PROJ, slug + "_p1")     #  scene in its plan, a .ksfx root a Text FX one while Text FX draws)
            with open(os.path.join(d, "plan.json"), encoding="utf-8") as fh:
                tps = [s["template"] for s in json.load(fh)["shots"] if (s.get("template") or {}).get("type") == "reaper_scene"]
            seen5g[slug[-1]] = [t["form"] for t in tps]
            os.makedirs(os.path.join(d, "hf"), exist_ok=True)
            with open(os.path.join(d, "hf", "index.html"), "w", encoding="utf-8") as fh:
                fh.write("<style>.ksfx{display:block}</style>" + "".join('<div class="ksfx" id="t"></div>' for t in tps
                                                                         if on5g[0] and t["form"].get("tfx")))
            return 0.1, len(tps) - (on5g[1] if slug.endswith("_N") else 0)

        def rn5g(seq, times):
            def f(slug, n, workers=1):
                seq.append(slug[-1])
                return None, True, times.pop(0)
            return f
        GT7.build, GT7.fx_read = bd5g, (lambda slug: {})
        RP7.mem_avail, RP7._hf_running = (lambda: (1.0,)), (lambda: False)
        tp5g = tuple(getattr(GT7, "_holds_tfx", lambda p: None)(p_) for p_ in ("vid_p2", "nothere_p1"))
        # (e) two Text FX parts: B / N 1.02 - PASS; B / N 1.3 - NOT PASSED, though its B / S (1.083) passes: the part needs both
        sqe5g = []
        RP7._render = rn5g(sqe5g, [300.0, 100.0, 100.0, 98.0, 99.0, 101.0, 101.0,        # (part 1: B / S 1.0, B / N 1.02)
                                   300.0, 130.0, 120.0, 100.0, 100.0, 120.0, 130.0])     # (part 2: B / S 1.083, B / N 1.3)
        re5g = GT7.run(["vid_p2", "vid_p3"], reps=2, say=lambda *a: None)
        sn5g = dict(seen5g)
        # (f) B draws no Text FX (off where the gate runs); (g) N draws a scene fewer: nothing valid to compare, no render
        on5g[0], sqf5g = False, []
        RP7._render = rn5g(sqf5g, [300.0] * 7)
        rf5g = GT7.run(["vid_p2"], reps=2, say=lambda *a: None)[0]
        on5g[:], sqg5g = [True, 1], []
        RP7._render = rn5g(sqg5g, [300.0] * 7)
        rg5g = GT7.run(["vid_p2"], reps=2, say=lambda *a: None)[0]
        left5g = [d for d in os.listdir(GT7.PROJ) if d.startswith("_gate_") or d == "_gate.lock"]
    finally:
        GT7.PROJ, GT7.LOCK, GT7.build, GT7.fx_read, RP7._render, RP7.mem_avail, RP7._hf_running = keep5g
    ra5g, rb5g = (re5g + [{}, {}])[:2]
    ok(sqe5g == ["B", "B", "S", "N", "N", "S", "B"] * 2 and len(re5g) == 2 and tp5g == (True, False)
       and [x["variant"] for x in ra5g.get("renders", [])] == ["B", "S", "N", "N", "S", "B"]
       and ra5g.get("verdict") == {"ratio": 1.0, "pass": True, "noisy": False, "at": ["lite"]}
       and ra5g.get("verdict_fx") == {"ratio": round(100.5 / 98.5, 3), "pass": True, "noisy": False, "presets": ["ks34"]}
       and ra5g.get("spread") == {"B": round(101 / 100 - 1, 3), "S": round(101 / 100 - 1, 3), "N": round(99 / 98 - 1, 3)}
       and ra5g.get("drawn") == {"B": 2, "S": 0, "N": 2} and ra5g.get("tfx_drawn") == 1
       and (ra5g.get("forms") or {}).get("tfx") == {"ks34": 1}
       and sn5g == {"B": [f15g, f25g], "S": [], "N": [{k_: v_ for k_, v_ in f15g.items() if k_ != "tfx"}, f25g]},
       f"(RI3 R2g-5) the gate's run with Text FX: N made too (make's own copy of B's plan, its 'tfx' dropped: the same scenes), "
       f"built and read; after the warm-up B S N, then N S B; each variant's spread; verdict_fx = verdict(B, N) beside B / S "
       f"({sqe5g[:7]}, {ra5g.get('verdict_fx')})")
    ok(rb5g.get("verdict_fx") == {"ratio": 1.3, "pass": False, "noisy": False, "presets": ["ks34"]}
       and (rb5g.get("verdict") or {}).get("ratio") == round(130 / 120, 3) and (rb5g.get("verdict") or {}).get("pass") is False
       and "B / N 1.3" in (rb5g.get("verdict") or {}).get("why", ""),
       f"(RI3 R2g-5) a B / N ratio of 1.3 is NOT PASSED, though its B / S ({(rb5g.get('verdict') or {}).get('ratio')}) is under "
       f"1.25: the part passes only when both pass ({rb5g.get('verdict')})")
    ok(sqf5g == [] and sqg5g == [] and "warmup" not in rf5g and "warmup" not in rg5g and "verdict_fx" not in rf5g
       and rf5g.get("tfx_drawn") == 0 and rf5g["verdict"]["pass"] is False and "no Text FX" in rf5g["verdict"].get("why", "")
       and rg5g["verdict"]["pass"] is False and "N draws 1 of B's 2" in rg5g["verdict"].get("why", "") and left5g == [],
       f"(RI3 R2g-5) B drawing no Text FX (off where the gate runs), or N drawing fewer scenes than B: nothing valid to compare, "
       f"no render; the lock and every throwaway copy (N's too) removed ({rf5g['verdict']}, {rg5g['verdict']}, {left5g})")
    keep7 = (RP7._ram, PF7.nvidia_name, SC.LITE_ALWAYS, os.environ.get("YTA_REAPER_LITE"))
    try:
        RP7._ram, PF7.nvidia_name = (lambda: 64.0), (lambda: "NVIDIA GeForce RTX 4090")
        os.environ.pop("YTA_REAPER_LITE", None)
        big7 = SC._lite()
        SC.LITE_ALWAYS = True
        la7 = SC._lite()
        SC.LITE_ALWAYS = False
        os.environ["YTA_REAPER_LITE"] = "1"
        le7 = SC._lite()
    finally:
        RP7._ram, PF7.nvidia_name, SC.LITE_ALWAYS = keep7[0], keep7[1], keep7[2]
        if keep7[3] is None:
            os.environ.pop("YTA_REAPER_LITE", None)
        else:
            os.environ["YTA_REAPER_LITE"] = keep7[3]
    ok(big7 is False and la7 is True and le7 is True and SC.LITE_ALWAYS is False,
       "(RI3 SC4) the gate's lever: a 64 GB NVIDIA PC draws full scenes - LITE_ALWAYS or YTA_REAPER_LITE=1 freeze them lite (off by "
       "default)")
    # (RI3 SC4) Fast export reads every QA scene's page, render-free: fastx.analyse on a one-scene part per case
    from studio import fastx as FX7
    fx7, tfa7 = [], []
    for c in qcs7:
        if "@" in c["id"]:
            continue
        d7 = os.path.join(TMP, "fx7", c["id"].split(":")[0])
        os.makedirs(os.path.join(d7, "hf"), exist_ok=True)
        dur7 = c["t0"] + c["dur"] + 0.4
        with open(os.path.join(d7, "hf", "index.html"), "w", encoding="utf-8") as fh7:
            fh7.write(f'<!doctype html><html><head></head><body><div id="root" data-composition-id="main" data-start="0" '
                      f'data-duration="{dur7:.3f}">{c["html"]}</div><script>const tl = gsap.timeline({{ paused: true }});{c["js"]}'
                      f'window.__timelines["main"] = tl;</script></body></html>')
        pt7 = type("P7", (), {"hf": os.path.join(d7, "hf"), "plan": {"shots": [{"id": 1, "start": 0.0}]}, "dur": dur7,
                              "nf": FX7.nframes(dur7)})()
        a7 = FX7.analyse(pt7)
        if c.get("tfx"):                                 # (RI3 R2g-3: a Text FX case - its markers and their frames, below)
            tfa7.append((c, a7))
        fx7.append((c["id"], all(x[4] for x in FX7._tl_calls(c["js"])), a7["identity"], len(a7["holds"]),
                    round(len(a7["reel"]) / max(pt7.nf, 1), 2)))
    bad7 = [x for x in fx7 if not x[1] or x[2] or (x[3] < 1 and "/still/" in x[0])]
    ok(fx7 and not bad7, f"(RI3 SC4) Fast export reads every QA scene's page: every timeline call's time read, never the whole part "
                         f"captured, a hold (2 frames) for each held scene - {len(fx7)} pages, the reel "
                         f"{min(x[4] for x in fx7) if fx7 else 0}-{max(x[4] for x in fx7) if fx7 else 0} of their frames ({bad7[:3]})")
    tfr7 = lambda u_: range(FX7.first_frame(u_["t"]), FX7.first_frame(u_["t"] + SC.TFX_IN + TF7.MARK_PAD))   # noqa: E731
    tfb7 = []                                            # (RI3 R2g-3) Fast export on each Text FX case's page: a marker
    for c, a7 in tfa7:                                   #  over each unit's IN, read; its frames in a run, never a hold)
        mk_ = [x for x in FX7._tl_calls(c["js"]) if x[1] is None]
        if not (mk_ and all(x[4] for x in mk_) and a7["holds"] and not a7["identity"]
                and all(any(abs(x[2] - u_["t"]) < 2e-3 and abs(x[3] - x[2] - SC.TFX_IN - TF7.MARK_PAD) < 2e-3 for x in mk_)
                        for u_ in c["tfx"])
                and all(any(s_["kind"] == "run" and s_["f0"] <= f_ < s_["f1"] for s_ in a7["segs"])
                        and not any(h0_ <= f_ < h1_ for h0_, h1_ in a7["holds"]) for u_ in c["tfx"] for f_ in tfr7(u_))):
            tfb7.append(c["id"])
    ok(tfa7 and len(tfa7) == len(tfq7) and not tfb7,
       f"(RI3 R2g-3) Fast export reads every Text FX case's page: a marker over each unit's IN, each read, its frames captured "
       f"(a run, never a hold), a hold after - {len(tfa7)} pages ({tfb7[:3]})")

    print("8. the Gemini planner writes scenes (SC2)")
    import wave
    from studio import plan_gemini as PG
    PRJ = os.path.join(TMP, "projects")
    os.makedirs(PRJ, exist_ok=True)

    def mkproj(slug, sents):
        pd = os.path.join(PRJ, slug)
        shutil.rmtree(pd, ignore_errors=True)
        os.makedirs(pd)
        words, raw, t = [], [], 0.0
        for text, shot in sents:
            if shot is not None:
                raw.append(dict(shot, start=round(t, 2), kind=shot.get("kind", "video"), overlays=shot.get("overlays", [])))
            for w in text.split():
                words.append({"w": w, "s": round(t, 2), "e": round(t + 0.32, 2)})
                t += 0.36
            t += 0.5
        wav = os.path.join(pd, "voice.wav")
        with wave.open(wav, "wb") as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(16000); wf.writeframes(b"\0\0" * int(16000 * t))
        json.dump({"words": words, "duration": round(t, 2), "audio": wav}, open(os.path.join(pd, "words.json"), "w", encoding="utf-8"))
        json.dump({"options": {"style": "dispatch"}}, open(os.path.join(pd, "job.json"), "w", encoding="utf-8"))
        return raw

    def scn(*items, **kw):
        return dict({"type": "reaper_scene", "v": 1, "beat": "number", "items": list(items)}, **kw)

    SENTS = [("The yard built the first hull in the spring.", {"queries": ["boat yard hull"], "must_show": "a hull in a yard"}),
             ("She was listed at 11.2 million dollars and sold for 8.45 million.",
              {"queries": ["yacht for sale"], "must_show": "a yacht at a dock", "overlays": [{"type": "stat", "at": 0.5, "text": "x"}],
               "template": scn({"kind": "stat", "value": "11.2", "prefix": "$", "suffix": "M", "label": "ASKING", "at_word": "11.2"},
                               {"kind": "stat", "value": "8.45", "prefix": "$", "suffix": "M", "label": "SOLD", "at_word": "8.45"})}),
             ("Ninety boats were built in the first ten years of the yard.",
              {"queries": ["boats in a row"], "must_show": "boats",
               "template": scn({"kind": "stat", "value": "99", "label": "BOATS", "at_word": "boats"})}),
             ('The captain wrote that the sea was flat calm all night long.',
              {"queries": ["calm sea night"], "must_show": "a calm sea",
               "template": {"type": "reaper_scene", "v": 1, "beat": "quote", "items": [
                   {"kind": "quote", "text": "The sea was rough and wild", "at_word": "sea"}]}}),
             ("Then the crew went home and the yard was quiet again for a long while after that.", {"queries": ["empty yard"],
                                                                                                    "must_show": "an empty yard"})]
    os.environ.pop("YTA_REAPER_SCENES_UNLOCK", None)
    os.environ["YTA_REAPER_SCENES_STYLES"] = "dispatch"
    cwd0 = os.getcwd()
    os.chdir(TMP)
    try:
        raw = mkproj("_sc2", SENTS)
        SC.UNLOCKED = False
        with contextlib.redirect_stdout(io.StringIO()):
            P0 = PG.prepare("_sc2", style="dispatch", subject="yachts", log=lambda *a: None)
        SC.UNLOCKED = U0
        ok(not P0.get("scenes") and "SCENES - " not in P0["prompt"], "locked: no scene block, no tag - the prompt as before")
        os.environ["YTA_REAPER_SCENES_UNLOCK"] = "1"
        with contextlib.redirect_stdout(io.StringIO()):
            P1 = PG.prepare("_sc2", style="dispatch", subject="yachts", log=lambda *a: None)
        f1 = P1["prompt"].format(k=1, n=1, lines="0.0 | x", subject="yachts")
        ok(P1.get("scenes") and P0["prompt"] in P1["prompt"] and '"type": "reaper_scene"' in f1 and "SCENES - " in f1,
           "unlocked + a named tester style: the scene block after the style's own lines (its braces survive .format())")
        ok(SC.tags("She was listed at 11.2 million dollars.") == "[number] " and SC.tags("The captain said \"we will never make it\".")
           .startswith("[") and SC.tags("The yard was quiet.") == "", "the line tags: [number] / [quote] from linekinds, none on a plain line")
        logs = []
        with contextlib.redirect_stdout(io.StringIO()):
            plan = PG.finish("_sc2", P1, json.loads(json.dumps(raw)), log=logs.append)
        sh = plan["shots"]
        kept = [s for s in sh if (s.get("template") or {}).get("type") == "reaper_scene"]
        k0 = kept[0] if kept else {}
        tp0 = k0.get("template") or {}
        ok(len(kept) == 1 and tp0.get("at_word") == "11.2" and isinstance(tp0.get("form"), dict)
           and tp0["form"].get("layout") in SC.FORMS["layout"] and plan.get("scene_seed") == SC.seed("_sc2") and not k0.get("overlays"),
           f"a scene said in its shot is kept: its at_word, its form frozen, the plan's seed, its shot's overlays off ({tp0}, "
           f"{plan.get('scene_seed')})")
        ok(not any((s.get("template") or {}).get("type") == "reaper_scene" and (s.get("template") or {}).get("beat") == "quote" for s in sh)
           and not any("99" in json.dumps(s.get("template") or {}) for s in sh),
           "a number not said in its shot (99 - it says ninety) and a quote not said word for word: each scene drops alone, its shot "
           "keeps its footage")
        with contextlib.redirect_stdout(io.StringIO()):
            P2 = PG.prepare("_sc2", style="dispatch", subject="yachts", log=lambda *a: None)
        P2["split_over"] = 2.5
        with contextlib.redirect_stdout(io.StringIO()):
            plan2 = PG.finish("_sc2", P2, json.loads(json.dumps(raw)), log=lambda *a: None)
        sc2 = [s for s in plan2["shots"] if (s.get("template") or {}).get("type") == "reaper_scene"]
        nxt = [s for s in plan2["shots"] if sc2 and s["start"] > sc2[0]["start"]]
        gap = (nxt[0]["start"] - sc2[0]["start"]) if sc2 and nxt else None
        ok(gap is not None and gap > 4.0, f"a scene's shot over the style's split length but within 2 x it stays whole (2.5 s here: "
                                          f"its next shot {gap} s after it - the whole sentence, both its numbers)")
        P2["split_over"] = 2.0
        with contextlib.redirect_stdout(io.StringIO()):
            plan2b = PG.finish("_sc2", P2, json.loads(json.dumps(raw)), log=lambda *a: None)
        cut_ = [s for s in plan2b["shots"] if 3.7 <= s["start"] < 8.5]   # (its sentence: 3.74-8.56 s)
        ok(not any((s.get("template") or {}).get("type") == "reaper_scene" for s in plan2b["shots"]) and len(cut_) >= 2,
           f"over 2 x the split length (2 s here) its shot splits ({len(cut_)} pieces) and piece 0 is judged again: its second "
           f"number is said after it, so the scene drops and the shot keeps its footage (round 2)")
        S2 = [SENTS[0], ("She was listed at 11.2 million dollars and sold for 8.45 million.",
                         {"queries": ["yacht for sale"], "must_show": "a yacht at a dock",
                          "overlays": [{"type": "lower_third", "at": 0.5, "title": "THE SALE", "sub": "a broker"}],
                          "template": scn({"kind": "stat", "value": "11.2", "prefix": "$", "suffix": "M", "label": "ASKING", "at_word": "11.2"})}),
              ("The tank was eighty seven percent full that night.", {"queries": ["fuel tank"], "must_show": "a fuel tank",
                "template": scn({"kind": "gauge", "value": 87, "text": "95%", "label": "FUEL", "at_word": "eighty"})}),
              ("The captain wrote: the sea was flat calm all night long.", {"queries": ["calm sea"], "must_show": "a calm sea",
                "template": {"type": "reaper_scene", "v": 1, "beat": "quote", "items": [
                    {"kind": "quote", "text": "the sea was flat calm all night long", "by": "the captain", "at_word": "sea"}]}}),
              ("It sold for 8.45 million in the end.", {"queries": ["yacht sold"], "must_show": "a yacht",
                "template": scn({"kind": "stat", "value": "8.45", "suffix": "M", "at_word": "8.45 million"})}),
              SENTS[4]]
        raw2 = mkproj("_sc2b", S2)
        with contextlib.redirect_stdout(io.StringIO()):
            Pb = PG.prepare("_sc2b", style="dispatch", subject="yachts", log=lambda *a: None)
            planb = PG.finish("_sc2b", Pb, json.loads(json.dumps(raw2)), log=lambda *a: None)
        kb = [s for s in planb["shots"] if (s.get("template") or {}).get("type") == "reaper_scene"]
        beats = sorted((s["template"].get("beat"), s["template"]["items"][0]["kind"]) for s in kb)
        ok(beats == [("number", "stat"), ("quote", "quote")],
           f"a quote said word for word is kept; a gauge whose dial shows an unsaid 95% and an at_word the render cannot place "
           f"('8.45 million') drop (round 2) ({beats})")
        ok(kb and all(not s.get("overlays") for s in kb), "a scene's shot keeps no overlay (a lower third there is dropped) (round 2)")
        Pc = dict(Pb, split_over=2.0)
        with contextlib.redirect_stdout(io.StringIO()):
            planc = PG.finish("_sc2b", Pc, json.loads(json.dumps(raw2)), log=lambda *a: None)
        st_ = [s for s in planc["shots"] if (s.get("template") or {}).get("type") == "reaper_scene" and
               s["template"]["items"][0]["kind"] == "stat"]
        nx_ = [s for s in planc["shots"] if st_ and s["start"] > st_[0]["start"]]
        ok(st_ and nx_ and nx_[0]["start"] - st_[0]["start"] < 4.0, f"a scene's shot over 2 x the split length splits as usual: piece "
                                                                  f"0 keeps the scene, judged again there (round 2)")
        print("9. the graphics agents write scenes too (SC2b)")
        from studio import plan_agents as PA
        with contextlib.redirect_stdout(io.StringIO()):
            Pg = PG.prepare("_sc2b", style="dispatch", subject="yachts", log=lambda *a: None)
            PG.finish("_sc2b", Pg, json.loads(json.dumps(raw2)), log=lambda *a: None)
            PA.graphics("_sc2b", parts=1, log=lambda *a: None, quiet=True)
        gd = os.path.join(PRJ, "_sc2b", "plan_parts")
        gp = open(os.path.join(gd, "g1.prompt.md"), encoding="utf-8").read()
        gmeta = json.load(open(os.path.join(gd, "gmeta.json"), encoding="utf-8"))
        ok("SCENES - " in gp and PA.SCN_RULE in gp and '[number] "She was listed' in gp and gmeta.get("scenes") is True,
           "on: the agents' brief has the Scenes rule, each shot's words tagged [number] / [quote], the SCENES block; gmeta says so")
        pl = json.load(open(os.path.join(PRJ, "_sc2b", "plan.json"), encoding="utf-8"))
        at = lambda t: max((s for s in pl["shots"] if s["start"] <= t + 0.01), key=lambda s: s["start"])["id"]
        i17, i8, i0 = at(17.2), at(8.6), at(0.1)
        rows = [{"id": i17, "template": scn({"kind": "stat", "value": "8.45", "suffix": "M", "label": "SOLD", "at_word": "8.45"}),
                 "overlays": [{"type": "lower_third", "at": 0.4, "at_word": "sold", "kicker": "THE SALE", "text": "Sold", "dur": 2}]},
                {"id": i8, "template": scn({"kind": "gauge", "value": 87, "text": "87%", "label": "FUEL", "at_word": "eighty"})},
                {"id": i0, "template": scn({"kind": "stat", "value": "12", "label": "HULLS", "at_word": "hull"})}]
        json.dump({"shots": rows}, open(os.path.join(gd, "g1.json"), "w", encoding="utf-8"))
        glog = []
        with contextlib.redirect_stdout(io.StringIO()):
            PA.graphics_merge("_sc2b", log=glog.append)
        pl2 = json.load(open(os.path.join(PRJ, "_sc2b", "plan.json"), encoding="utf-8"))
        by_ = {s["id"]: s for s in pl2["shots"]}
        isscn = lambda s: (s.get("template") or {}).get("type") == "reaper_scene"
        t17, t8, t0 = by_.get(i17, {}), by_.get(i8, {}), by_.get(i0, {})
        ok(isscn(t17) and isscn(t8) and isinstance(t17["template"].get("form"), dict) and isinstance(t8["template"].get("form"), dict)
           and t17["template"].get("at_word") == "8.45" and not t17.get("overlays") and pl2.get("scene_seed") == SC.seed("_sc2b"),
           f"an agent's scenes said in their shots are kept: their forms frozen at the merge, at_word item 1's, the video's seed; the "
           f"lower third on a scene's shot goes ({[m for m in glog if 'scene' in m][:3]})")
        ok(not isscn(t0) and any("its scene left out" in m for m in glog),
           "an agent's scene whose number is not said in its shot (12) is left out, said - the shot keeps what it had")
        sids = [s_["id"] for s_ in pl2["shots"] if isscn(s_)]
        json.dump({"shots": [{"id": i_, "template": None} for i_ in sids]}, open(os.path.join(gd, "g1.json"), "w", encoding="utf-8"))
        with contextlib.redirect_stdout(io.StringIO()):
            PA.graphics_merge("_sc2b", log=lambda *a: None)
        pl4 = json.load(open(os.path.join(PRJ, "_sc2b", "plan.json"), encoding="utf-8"))
        json.dump({"shots": [rows[0]]}, open(os.path.join(gd, "g1.json"), "w", encoding="utf-8"))
        with contextlib.redirect_stdout(io.StringIO()):
            PA.graphics_merge("_sc2b", log=lambda *a: None)
        pl5 = json.load(open(os.path.join(PRJ, "_sc2b", "plan.json"), encoding="utf-8"))
        ok(sids and not any(isscn(s_) for s_ in pl4["shots"]) and "scene_seed" not in pl4 and pl5.get("scene_seed") == SC.seed("_sc2b")
           and isscn({s_["id"]: s_ for s_ in pl5["shots"]}.get(i17, {})),
           "the merge removes the seed with the last scene and sets it again with the agents' first (RI3 SC2b round 2)")
        os.environ.pop("YTA_REAPER_SCENES_STYLES", None)
        with contextlib.redirect_stdout(io.StringIO()):
            PA.graphics("_sc2b", parts=1, log=lambda *a: None, quiet=True)
        gp0 = open(os.path.join(gd, "g1.prompt.md"), encoding="utf-8").read()
        gmeta0 = json.load(open(os.path.join(gd, "gmeta.json"), encoding="utf-8"))
        ok("SCENES - " not in gp0 and PA.SCN_RULE not in gp0 and "[number]" not in gp0 and "scenes" not in gmeta0,
           "off (no tester style): the agents' brief and gmeta.json as before - no rule, no tag, no block")
        json.dump({"shots": [{"id": i0, "template": scn({"kind": "stat", "value": "9", "label": "HULLS", "at_word": "hull"})}]},
                  open(os.path.join(gd, "g1.json"), "w", encoding="utf-8"))
        with contextlib.redirect_stdout(io.StringIO()):
            PA.graphics_merge("_sc2b", log=lambda *a: None)
        pl3 = json.load(open(os.path.join(PRJ, "_sc2b", "plan.json"), encoding="utf-8"))
        ok(not isscn({s["id"]: s for s in pl3["shots"]}.get(i0, {})),
           "off: an agent's scene is refused as before (not one of the style's templates)")
        print("10. the local ledger (M1a) - the scene memory's private store (RI3 M1): shapes + line kinds only")
        fmx = {"layout": "split", "entrance": "count", "camera": "push", "backdrop": "footage", "dim": 0.4, "profile": "lite"}
        ok(SC.shape(SC.check(dict(NUM, type="reaper_scene"))["scene"], fmx) == "number|stat+stat|split|count|push|footage"
           and SC.shape({"beat": "x", "items": [{"kind": "Halcyon"}]}, {"layout": "8.45"}) == "?|?|?|?|?|?",
           "a scene's shape: enums only - anything else is '?'")
        wq = [{"w": w, "s": i * 0.3} for i, w in enumerate("She sold for 8.45 million dollars".split())]
        ok(SC.line_kind(wq, 0.0, 9.0) == "numbers" and SC.line_kind(wq[:1], 0.0, 0.2) == "plain", "the line kind: linekinds' own reading")
        MP = os.path.join(PRJ, "_m1a")
        os.makedirs(MP, exist_ok=True)
        for f_ in ("scenes_drawn.json",):
            if os.path.exists(os.path.join(MP, f_)):
                os.remove(os.path.join(MP, f_))
        SC.drawn_write(MP + "_p1", [1, 2], [{"id": 1, "shape": "number|stat|centre|count|still|footage", "kind": "numbers"}], "a" * 16)
        SC.drawn_write(MP + "_p2", [3], [{"id": 3, "shape": "quote|quote|centre|rise|push|stage", "kind": "quotes"}], "a" * 16)
        d1 = json.load(open(os.path.join(MP, "scenes_drawn.json"), encoding="utf-8"))
        SC.drawn_write(MP + "_p1", [1, 2], [], "a" * 16)
        d2 = json.load(open(os.path.join(MP, "scenes_drawn.json"), encoding="utf-8"))
        SC.drawn_write(MP, [1, 4, 5], [{"id": 1, "shape": "Halcyon 8.45", "kind": "numbers"},
                                       {"id": 4, "shape": "boston|stat|centre|count|still|footage", "kind": "numbers"},
                                       {"id": 5, "shape": "number|stat|centre|count|still|footage", "kind": "halcyon"}], "b" * 16)
        d3 = json.load(open(os.path.join(MP, "scenes_drawn.json"), encoding="utf-8"))
        SC.drawn_write(os.path.join(PRJ, "_m1b"), [1], [], "c" * 16)
        ok(sorted(d1["shots"]) == ["1", "3"] and sorted(d2["shots"]) == ["3"] and d3 == {"v": 1, "nonce": "b" * 16, "shots": {}}
           and not os.path.exists(os.path.join(PRJ, "_m1b", "scenes_drawn.json")),
           "scenes_drawn.json: the parts merged by shot id, a part drawn again replaces its shots, another plan starts over, a "
           "shape / kind not exactly from its own lists - a free word too - never written, nothing drawn and no note = no file")
        c10, _ = page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form=dict(fmx, profile="full"), times=[1.5, 3.0], **NUM))   # (lite
        #                                                                         holds its camera still: check_form)
        ok(getattr(c10, "_scene_drawn", None) == "number|stat+stat|split|count|push|footage",
           "the interpreter notes the shape it really drew (hf_build collects it)")
        SC.drawn_write(MP, [1, 2, 3, 9], [{"id": 2, "shape": "number|stat|split|pop|pan|stage", "kind": "numbers"},
                                          {"id": 1, "shape": "quote|quote|band|wipe|still|footage", "kind": "numbers+quotes"},
                                          {"id": 9, "shape": "number|gauge|centre|rise|still|stage", "kind": "numbers"}], "f" * 16)
        json.dump({"shots": [{"id": 1, "template": {"type": "reaper_scene"}}, {"id": 2, "template": {"type": "reaper_scene"}}],
                   "plan_nonce": "f" * 16, "subject": "Halcyon"},   # (M1-1b: a shot counts as drawn only while its plan holds the scene)
                  open(os.path.join(MP, "plan.json"), "w", encoding="utf-8"))
        json.dump({"words": [{"w": "Halcyon", "s": 0.0}, {"w": "8.45", "s": 0.4}], "duration": 200.0},
                  open(os.path.join(MP, "words.json"), "w", encoding="utf-8"))
        J = {"options": {}, "video": "projects/_m1a/out/_m1a_sd.mp4", "title": "Halcyon 8.45"}
        env10 = {k: os.environ.get(k) for k in ("YTA_SCENEMEM_DIR", "YTA_SCENEMEM", "YTA_APP_RUNS_PIPELINE")}
        os.environ["YTA_SCENEMEM_DIR"] = os.path.join(TMP, "scenemem10")
        os.environ.pop("YTA_SCENEMEM", None)
        salt10, SC._salt = SC._salt, (lambda: "0123456789abcdef0123456789abcdef")   # (a fixed test salt: never this PC's own)
        try:
            r0 = SC.ledger_done("_m1a", dict(J, video="C:/Users/x/Downloads/my edit.mp4"), root=MP)
            r0b = SC.ledger_done("_m1a", dict(J, video="projects/_m1a/out/premiere/_m1a.mp4"), root=MP)
            os.environ["YTA_APP_RUNS_PIPELINE"] = "0"
            r1 = SC.ledger_done("_m1a", J, root=MP)
            os.environ.pop("YTA_APP_RUNS_PIPELINE", None)
            p10 = json.load(open(os.path.join(TMP, "scenemem10", "pending.json"), encoding="utf-8"))
            r2 = SC.ledger_done("_m1a", J, root=MP)
            r3 = SC.ledger_done("_m1a", dict(J, options={"autopilot": True}), root=MP)
            os.environ["YTA_APP_RUNS_PIPELINE"] = "1"
            r4 = SC.ledger_done("_m1a", J, root=MP)
            os.environ.pop("YTA_APP_RUNS_PIPELINE", None)
            json.dump({"words": [], "duration": 60.0}, open(os.path.join(MP, "words.json"), "w", encoding="utf-8"))
            r5 = SC.ledger_done("_m1a", J, root=MP)
            json.dump({"shots": [{"id": 1}, {"id": 2}], "plan_nonce": "e" * 16}, open(os.path.join(MP, "plan.json"), "w", encoding="utf-8"))
            r6 = SC.ledger_done("_m1a", J, root=MP)
            os.environ["YTA_SCENEMEM"] = "0"
            r7 = SC.ledger_done("_m1a", J, root=MP)
            os.environ.pop("YTA_SCENEMEM", None)
            led = "".join(open(os.path.join(TMP, "scenemem10", f), encoding="utf-8").read()
                          for f in os.listdir(os.path.join(TMP, "scenemem10")) if f.endswith(".json"))
        finally:
            SC._salt = salt10
            for k, v in env10.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
        v10 = list((p10.get("videos") or {}).values())
        ok(r1 == "" and len(v10) == 1 and v10[0]["topic"] == "other"
           and v10[0]["base"] == {"1": ["numbers+quotes", "quote|quote|band|wipe|still|footage"], "2": ["numbers", "number|stat|split|pop|pan|stage"]}
           and set(v10[0]) == {"t", "topic", "base", "cur"}
           and v10[0]["cur"] is None and "f" * 16 not in led and not any(w in led for w in ("Halcyon", "8.45", "_m1a")),
           f"(RI3 M1) the first done of the studio's own render: the video's BASELINE in the scene memory - shapes + line kinds by shot "
           f"(a shot no longer in the plan left out) under a private key, never the plan's nonce, a word, number, title or slug ({led[:160]!r})")
        ok(r0.startswith("delivered from another file") and r0b.startswith("delivered from another file")
           and r2 == "" and r3 == "an Autopilot video" and r4 == "a run the app started"
           and r5 == "a sample under 2 minutes" and r6 == "drawn from another plan" and r7 == "memory off",
           f"left out: an editor's export (the delivered file), Autopilot, an app run (only '1' - '0' is not one), a sample, another "
           f"plan, the memory off; a second done of the plan notes the shots' state ({[r0[:24], r0b[:24], r2, r3, r4, r5, r6, r7]})")

        print("11. round 3: the merge's never-templates, a scene written back, one that raises, one that cannot fit, fitted text")
        w11 = [{"w": w, "s": round(i * 0.3, 2)} for i, w in enumerate("She sold for 8.45 million dollars that year".split())]
        g_ = {"kind": "stat", "value": "8.45", "suffix": "M", "label": "SOLD", "at_word": "8.45"}
        s11, said11 = {"id": 1, "start": 0.0, "kind": "video", "overlays": []}, []
        c_n = PA._gfx_row(dict(s11), {"id": 1, "template": scn(g_)}, None, set(), None, w11, 4.0, said11.append,
                          never={"reaper_scene"}, scenes=True)
        s12 = dict(s11)
        c_s = PA._gfx_row(s12, {"id": 1, "template": scn(g_)}, None, set(), None, w11, 4.0, said11.append, scenes=True)
        s12["template"] = dict(s12["template"], form={"layout": "centre", "entrance": "count", "camera": "still", "backdrop": "footage",
                                                      "dim": 0.4, "profile": "lite"})
        c_b = PA._gfx_row(s12, {"id": 1, "template": scn(g_)}, None, set(), None, w11, 4.0, said11.append, scenes=True)
        ok(c_n[2] == 1 and c_s[0] == 1 and c_b[0] == 0 and "form" in s12["template"],
           f"an agent's scene: dropped by the member's never-templates; set once; the same scene written back changes nothing "
           f"(its frozen form stays) ({c_n}, {c_s}, {c_b})")
        said0 = SC.said
        SC.said = lambda sc, *a: (_ for _ in ()).throw(ValueError("boom")) if sc["items"][0].get("value") == "13" else said0(sc, *a)
        try:
            sh11 = [{"id": 1, "start": 0.0, "template": scn(dict(g_, value="13"))}, {"id": 2, "start": 1.5, "template": scn(g_)},
                    {"id": 3, "start": 6.0}]
            w12 = [{"w": "13", "s": 0.1}] + [dict(w, s=w["s"] + 1.5) for w in w11]
            n11 = []
            sd11 = SC.finish_pass("_r3", sh11, w12, 10.0, lambda kind, m: n11.append(m))
        finally:
            SC.said = said0
        ok(not sh11[0].get("template") and (sh11[1].get("template") or {}).get("type") == "reaper_scene" and sd11
           and any("could not be read" in m for m in n11),
           f"one scene that raises in finish_pass drops alone - the next is kept, the merge goes on ({n11[:2]})")
        import re
        sh12 = [{"id": 1, "start": 0.0, "template": scn(g_)}, {"id": 2, "start": 0.7}]
        n12 = []
        SC.finish_pass("_r3", sh12, [{"w": "8.45", "s": 0.1}, {"w": "million", "s": 0.35}], 2.0, lambda kind, m: n12.append(m))
        ok(not sh12[0].get("template") and any("does not fit" in m for m in n12),
           f"a scene its shot cannot hold (0.7 s) is drawn once at the plan and drops there, its shot's overlays kept ({n12[:1]})")
        lg = dict(NUM, items=[dict(NUM["items"][0], label="THE FIRST ASKING PRICE OF IT"), dict(NUM["items"][1]),
                              {"kind": "stat", "value": "12", "label": "YEARS", "at_word": "12"}])
        c13, _ = page(lambda c: SC.reaper_scene(c, 1.0, 6.0, form={"layout": "centre", "entrance": "count", "camera": "push",
                                                                     "backdrop": "footage", "profile": "full"}, times=[1.5, 2.5, 3.5], **lg))
        h13 = "".join(c13.els)
        ok(re.search(r'rdz-statl rdz-txt rdz-sl0" style="[^"]*font-size:\d+px', h13) is not None
           and re.search(r'rdz-statl rdz-txt rdz-sl2" style="[^"]*font-size', h13) is None,
           "a label longer than its room is fitted (its own font size); a short one keeps the style's")
        ok(SC.check(dict(NUM, type="reaper_scene", items=[dict(NUM["items"][0], label="A\u0483\u0483\u0483B")]))["ok"] is False
           and SC.check(dict(NUM, type="reaper_scene", items=[dict(NUM["items"][0], label="\u2460 OF 3")]))["ok"] is False
           and SC.check(dict(NUM, type="reaper_scene", items=[dict(NUM["items"][0], suffix=" KM\u00b2")]))["ok"],
           "3 combining marks of any script, a numeral as a symbol refused; a unit power (km squared) kept")
        os.environ.pop("YTA_REAPER_SCENES_STYLES", None)
        with contextlib.redirect_stdout(io.StringIO()):
            P3 = PG.prepare("_sc2", style="dispatch", subject="yachts", log=lambda *a: None)
        ok(not P3.get("scenes") and P3["prompt"] == P0["prompt"], "a shipped style no tester names: no scenes even unlocked")
    finally:
        os.chdir(cwd0)
        os.environ.pop("YTA_REAPER_SCENES_UNLOCK", None)
        os.environ.pop("YTA_REAPER_SCENES_STYLES", None)
    SC.PLACE_ON, SC.LIST_ON, SC.TIMELINE_ON, SC.VERSUS_ON, SC.EXPLAIN_ON = SHIPPED_BEATS   # (RI3 release: as shipped)
    env_rel = {k: os.environ.pop(k, None) for k in ("YTA_REAPER_PLACE", "YTA_REAPER_LIST", "YTA_REAPER_TIMELINE",
                                                    "YTA_REAPER_VERSUS", "YTA_REAPER_EXPLAIN")}
    try:
        on_rel = (SC.place_on(), SC.list_on(), SC.timeline_on(), SC.versus_on(), SC.explain_on())
        ck_rel = [SC.check(x)["ok"] for x in (plc(C("United States")), L3)]
        t_rel = SC.spec_text()
    finally:
        for k_, v_ in env_rel.items():
            if v_ is not None:
                os.environ[k_] = v_
    ok(on_rel == (True,) * 5 and all(ck_rel) and "PLACES" in t_rel and t_rel != off_text,
       f"(RI3 release) as shipped, no tester's switch: every beat on, a place scene and a list scene pass, the planner's text "
       f"names the places ({on_rel}, {ck_rel})")
    SC.TFX_ON = SHIPPED_TFX                              # (RI3 release 2026-11-27: Text FX as shipped, no tester's switch)
    env_tfx_rel = os.environ.pop("YTA_REAPER_TFX", None)
    cm_tfx_rel, mx_tfx_rel = SC._face_cmap, SC.MAX_TWEENS
    try:
        sw_tfx_rel = (SC.tfx_on(), SC.TFX_LITE, SC.TFX_SAFE)
        pk_tfx_rel = SC.form("rel", 1, NUM, lite=True).get("tfx")   # (the variety: the preset this page draws)
        fm_tfx_rel = [SC.form(f"rel{i_}", i_, NUM, lite=lt_) for i_ in range(24) for lt_ in (True, False)]
        ck_tfx_rel = (SC.check_form({"profile": "lite", "tfx": "ks34"}, NUM).get("tfx"),
                      SC.check_form({"profile": "full", "camera": "tilt", "tfx": "ks34"}, NUM).get("tfx"))
        pg_tfx_rel = M.Ctx(tempfile.mkdtemp(prefix="pg_", dir=TMP))
        pg_tfx_rel.libs = []                             # (a page that loads the Text FX library, as hf_build's own)
        with contextlib.redirect_stdout(io.StringIO()):
            SC.reaper_scene(pg_tfx_rel, 1.0, 6.0, form=SC.form("rel", 1, NUM, lite=True), times=[1.5, 3.0], **NUM)
        sp_tfx_rel = SC.spec_text()
        # (the release review) a title with a letter the look's display face lacks stays plain - _tfx_plan and _tfx_can alike
        lk_tfx_rel = DG.ctx_look(M.Ctx(tempfile.mkdtemp(prefix="lk_", dir=TMP)))
        SC._face_cmap = lambda lk, fam=None, weight=800: frozenset(range(32, 127))   # (a face of plain ASCII letters only)
        tl_tfx_rel = (SC._tfx_title_lines(lk_tfx_rel, "THE PRICE DROP"), SC._tfx_title_lines(lk_tfx_rel, "MONTRÉAL'S PRICE"))
        pa_tfx_rel = M.Ctx(tempfile.mkdtemp(prefix="pg_", dir=TMP))
        pa_tfx_rel.libs = []
        with contextlib.redirect_stdout(io.StringIO()):
            SC.reaper_scene(pa_tfx_rel, 1.0, 6.0, form={"profile": "lite", "tfx": "ks34"}, times=[1.5, 3.0],
                            **dict(NUM, title="MONTRÉAL'S PRICE"))
        rw_tfx_rel = ["THE PUMP", "THE RADIO", "THE ENGINE"]
        cn_tfx_rel = (SC._tfx_can({"title": "MONTRÉAL'S PRICE"}, {"tfx": "ks34"}, lk_tfx_rel, rw_tfx_rel),
                      SC._tfx_can({"title": "THE PRICE DROP"}, {"tfx": "ks34"}, lk_tfx_rel, rw_tfx_rel))
        SC._face_cmap = cm_tfx_rel
        # (the release review) Text FX never refuses a scene: one its letters push past MAX_TWEENS at the plan's own draw (_fits)
        # is frozen without its preset - drawn plain -, never dropped
        sh_tfx_rel = [{"id": 1, "start": 0.0, "kind": "video", "template": {
            "type": "reaper_scene", "v": 1, "beat": "number", "title": "THE PRICE DROP",
            "items": [{"kind": "stat", "value": "8.45", "suffix": "M", "label": "SOLD", "at_word": "8.45"}]}},
                      {"id": 2, "start": 4.0, "kind": "video"}]
        wd_tfx_rel = [{"w": w_, "s": round(i_ * 0.3, 2)}
                      for i_, w_ in enumerate("She sold for 8.45 million dollars that year".split())]
        fp_tfx_rel, fit_tfx_rel = {}, ("?", "")
        for cap_ in (False, True):                       # (as shipped, then at the cap its plain draw fits exactly)
            s_, n_ = json.loads(json.dumps(sh_tfx_rel)), []
            with contextlib.redirect_stdout(io.StringIO()):
                SC.finish_pass("_rel_fit", s_, wd_tfx_rel, 10.0, lambda kind, m, n_=n_: n_.append(m), lite=True)
            fp_tfx_rel[cap_] = (s_[0].get("template") or {}, n_)
            if not cap_:
                tp_ = fp_tfx_rel[False][0]
                fpl_ = {k_: v_ for k_, v_ in (tp_.get("form") or {}).items() if k_ != "tfx"}
                pc_ = M.Ctx(tempfile.mkdtemp(prefix="pg_", dir=TMP))
                pc_.libs = []
                nj_ = len(pc_.js)
                with contextlib.redirect_stdout(io.StringIO()):
                    SC.reaper_scene(pc_, 1.0, 4.0, form=fpl_, **{k_: v_ for k_, v_ in tp_.items()
                                                                if k_ in ("v", "beat", "title", "items", "at_word")})
                SC.MAX_TWEENS = "".join(pc_.js[nj_:]).count("tl.fromTo(")
                fit_tfx_rel = (SC._fits(dict(tp_, form=fpl_), 4.0), SC._fits(tp_, 4.0))
    finally:
        SC._face_cmap, SC.MAX_TWEENS = cm_tfx_rel, mx_tfx_rel
        if env_tfx_rel is not None:
            os.environ["YTA_REAPER_TFX"] = env_tfx_rel
    LITE_V = ("ks34", "ks22", "ks38", "ks39", "ks40", "ks41", "ks42")   # (2026-11-27, the variety: every QA-clean candidate)
    pv_rel = sorted({f_.get("tfx") for f_ in fm_tfx_rel} - {None})
    ok(sw_tfx_rel == (True, LITE_V, LITE_V + ("ks07", "ks15", "ks21", "ks28")) and ck_tfx_rel == ("ks34", None)
       and all((f_.get("tfx") is None) == (f_["camera"] == "tilt") and (list(f_)[-1] == "tfx") == (f_["camera"] != "tilt")
               and f_.get("tfx") in (None,) + (sw_tfx_rel[1] if f_["profile"] == "lite" else sw_tfx_rel[2]) for f_ in fm_tfx_rel)
       and len(pv_rel) > 2
       and pg_tfx_rel.libs == [pk_tfx_rel] and "".join(pg_tfx_rel.els).count('class="ksfx"') == 1
       and "tfx" not in sp_tfx_rel and "ks34" not in sp_tfx_rel,
       f"(RI3 release + the variety) as shipped, no tester's switch: Text FX on - a titled scene's form ends with its preset, "
       f"one of its profile's set (never under a tilt), many across scenes; check_form keeps it, a page that loads the library "
       f"draws the title's letters and asks for that preset; every lite candidate ships at lite, + textfx's MIX_IDS at full "
       f"(the qa --full runs passed them all); the planner's text names none ({pv_rel}, {pg_tfx_rel.libs})")
    ha_tfx_rel = "".join(pa_tfx_rel.els)
    ok(tl_tfx_rel[0] == ["THE PRICE DROP"] and tl_tfx_rel[1] is None and 'class="rdz-title' in ha_tfx_rel
       and 'class="ksfx"' not in ha_tfx_rel and pa_tfx_rel.libs == [] and cn_tfx_rel == (True, False),
       f"(RI3 release review) a title with a letter the look's display face lacks (an accented E in a face of plain ASCII letters) "
       f"stays plain - no lines for Text FX, its scene drawn with its plain title, no library asked for -, and _tfx_can counts it "
       f"plain too: 3 rows under it can take Text FX, under a title it draws they cannot ({tl_tfx_rel}, {cn_tfx_rel})")
    f0_tfx_rel, f1_tfx_rel = fp_tfx_rel.get(False, ({}, [])), fp_tfx_rel.get(True, ({}, []))
    fo_tfx_rel = f0_tfx_rel[0].get("form") or {}
    ok(fo_tfx_rel.get("tfx") in SC.TFX_LITE and fit_tfx_rel[0] == "" and "tweens" in fit_tfx_rel[1]
       and f1_tfx_rel[0].get("type") == "reaper_scene" and not f1_tfx_rel[1]
       and f1_tfx_rel[0].get("form") == {k_: v_ for k_, v_ in fo_tfx_rel.items() if k_ != "tfx"},
       f"(RI3 release review) Text FX never refuses a scene: at a cap its plain draw fits and its letters do not "
       f"({fit_tfx_rel[1][:80]!r}) - finish_pass keeps the scene, its form frozen without its preset, every other key as it was, "
       f"nothing dropped ({f1_tfx_rel[1][:1]})")
    # (2026-11-27, the variety) form() picks only a preset a scene's texts afford within TFX_TWEENS (_tfx_affords): a 25-letter
    # title never takes one 2 or 3 tweens a letter (it would draw plain) and each it takes draws it moving; a short one takes any
    lg_var = dict(NUM, title="THE MOST EXPENSIVE YACHT SALE")
    fv_var = [SC.form(f"var{i_}", i_, lg_var, lite=lt_) for i_ in range(40) for lt_ in (True, False)]
    pv_var = sorted({f_.get("tfx") for f_ in fv_var} - {None})
    dr_var = {}
    for p_ in pv_var:
        pc_ = M.Ctx(tempfile.mkdtemp(prefix="pg_", dir=TMP))
        pc_.libs = []
        with contextlib.redirect_stdout(io.StringIO()):
            SC.reaper_scene(pc_, 1.0, 6.0, form={"profile": "lite" if p_ in SC.TFX_LITE else "full", "tfx": p_},
                            times=[1.5, 3.0], **lg_var)
        dr_var[p_] = (pc_.libs, "".join(pc_.els).count('class="ksfx"'))
    sh_var = {f_.get("tfx") for f_ in fm_tfx_rel} - {None}
    ok(pv_var and all(SC._tfx_cost(p_, [lg_var["title"]]) <= SC.TFX_TWEENS for p_ in pv_var)
       and not set(pv_var) & {"ks22", "ks38", "ks41", "ks42", "ks21", "ks28"}
       and all(dr_var[p_] == ([p_], 1) for p_ in pv_var) and len(sh_var) > 4
       and all(SC._tfx_affords(p_, NUM) for p_ in SC.TFX_SAFE)
       and [SC._tfx_affords(p_, lg_var) for p_ in ("ks34", "ks39", "ks22", "ks21")] == [True, True, False, False],
       f"(the variety, 2026-11-27) a 25-letter title picks only what it affords ({pv_var}) and each draws it moving; a 12-letter "
       f"one affords every preset and picks many ({sorted(sh_var)})")
    # (2026-11-27, the variety) at a cap the line preset's draw fits and the scene's own letter preset's does not, finish_pass
    # freezes the line preset - its title still moves -, never plain
    cp_var = None
    try:
        for i_ in range(60):                             # (a video whose shot 1 picks another preset than ks34 - seeded)
            s_ = json.loads(json.dumps(sh_tfx_rel))
            with contextlib.redirect_stdout(io.StringIO()):
                SC.finish_pass(f"_var_fit{i_}", s_, wd_tfx_rel, 10.0, lambda kind, m: None, lite=True)
            tv_ = s_[0].get("template") or {}
            if (tv_.get("form") or {}).get("tfx") not in (None, "ks34"):
                break
        else:
            tv_ = None
        if tv_ is not None:
            f34_ = dict(tv_["form"], tfx="ks34")
            lo_, hi_ = 1, 400                            # (the smallest cap the line preset's draw fits)
            while lo_ < hi_:
                SC.MAX_TWEENS = (lo_ + hi_) // 2
                if SC._fits(dict(tv_, form=f34_), 4.0):
                    lo_ = SC.MAX_TWEENS + 1
                else:
                    hi_ = SC.MAX_TWEENS
            SC.MAX_TWEENS = lo_
            own_ = SC._fits(tv_, 4.0)                    # (its own preset at that cap: over it)
            s_ = json.loads(json.dumps(sh_tfx_rel))
            with contextlib.redirect_stdout(io.StringIO()):
                SC.finish_pass(f"_var_fit{i_}", s_, wd_tfx_rel, 10.0, lambda kind, m: None, lite=True)
            cp_var = (tv_["form"], lo_, own_, (s_[0].get("template") or {}).get("form"))
    finally:
        SC.MAX_TWEENS = mx_tfx_rel
    ok(cp_var is not None and cp_var[2] != "" and cp_var[3] == dict(cp_var[0], tfx="ks34") and list(cp_var[3])[-1] == "tfx",
       f"(the variety, 2026-11-27) at a cap of {cp_var and cp_var[1]} tweens the scene's own "
       f"{cp_var and cp_var[0].get('tfx')} does not fit and the line preset does: finish_pass freezes ks34 - every other key as "
       f"it was, the title still moving - never plain ({cp_var and cp_var[3]})")
    wn_rel = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    ids_rel = [e_.get("id") for e_ in wn_rel]
    en_rel = next((e_ for e_ in wn_rel if e_.get("id") == "2026-11-27-text-fx"), {})
    fix_rel = next((i_ for i_, e_ in enumerate(wn_rel) if str(e_.get("title", "")).startswith(("Fix:", "Fixes:"))), len(wn_rel))
    tx_rel = json.dumps(en_rel, ensure_ascii=False)
    ok(ids_rel.count("2026-11-27-text-fx") == 1 and "2026-11-26-chat-first" in ids_rel
       and ids_rel.index("2026-11-26-chat-first") < ids_rel.index("2026-11-27-text-fx") < fix_rel
       and len(en_rel.get("items") or []) >= 2 and bool(en_rel.get("try"))
       and not any(x_ in tx_rel for x_ in (".py", "studio.", "/api/", "--", "python", "tfx", "ks34", "YTA_")),
       "(RI3 release) What's new: ONE entry for the scenes' moving titles, under the chat-first one and above the first Fix, with "
       "its items and a try line, in plain words - no file, command, switch or preset name")
    en_var = next((e_ for e_ in wn_rel if e_.get("id") == "2026-11-27-title-motions"), {})   # (2026-11-27: the variety's own
    tx_var = json.dumps(en_var, ensure_ascii=False)                       #  entry - text-fx kept its id, seen by some members)
    ok(ids_rel.count("2026-11-27-title-motions") == 1 and "2026-11-27-text-fx" in ids_rel
       and ids_rel.index("2026-11-27-text-fx") < ids_rel.index("2026-11-27-title-motions") < fix_rel
       and len(en_var.get("items") or []) >= 2 and bool(en_var.get("try"))
       and all(w_ in tx_var.lower() for w_ in ("letters", "typing", "flickering", "springing", "too long", "12 gb", "nvidia"))
       and not any(x_ in tx_var for x_ in (".py", "studio.", "/api/", "--", "python", "tfx", "ks34", "ks22", "YTA_")),
       "(the variety's release) What's new: ONE entry of its own for the title motions - a member who closed the Text FX "
       "popup before the variety still hears of it - under the Text FX entry and above the first Fix, with its items and a try "
       "line, in plain words - no file, command, switch or preset name")
except Exception as e:                                   # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the selftest itself: {type(e).__name__}: {e}")
finally:
    os.environ.pop("YTA_REAPER_SCENES_UNLOCK", None)
    SC.PLACE_ON, SC.LIST_ON, SC.TIMELINE_ON, SC.VERSUS_ON, SC.EXPLAIN_ON = SHIPPED_BEATS
    SC.TFX_ON = SHIPPED_TFX
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{'ALL OK' if not FAILED else 'FAILED: ' + str(len(FAILED)) + ' of ' + str(N[0])} ({N[0]} checks)")
sys.exit(1 if FAILED else 0)
