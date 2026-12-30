"""studio/tplsync.py: a shot's template goes on screen ON the word it shows (its number, its country, its name), not on the shot's
first frame - a member's Deep Dive video showed its figures seconds before / after the narrator said them (2026-11-07) - and the
shot's own footage carries on under a template that starts later (no jump back to the clip's first frame); a map's pins / a list's
items said after their shot's end keep it on screen until the last one is seen, or are named (2026-11-23, bug mwq3d8sq).
   python tools/tplsync_selftest.py      (no network; its page parts build small pages with ffmpeg test clips - the War Tech map's
                                         Blue Marble render stubbed)"""
import contextlib, io, json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import tplsync as TS                                    # noqa: E402

N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


def W(*pairs):
    """words from (text, start) pairs"""
    return [{"w": w, "s": float(s), "e": float(s) + 0.3} for w, s in pairs]


SHOT = {"start": 10.0, "end": 18.0}
SAY = W(("In", 10.0), ("2019", 10.4), ("the", 11.0), ("mine", 11.3), ("earned", 13.0), ("2.5", 14.2), ("billion", 14.5),
        ("dollars", 14.9))


def at(tpl, words=SAY, shot=SHOT):
    return TS.start({**shot, "template": tpl}, words)


print("numbers:")
t, why = at({"type": "glass_stat", "value": 2500000000, "label": "export revenue"})
ok(t == 13.95 and "2.5" in why, f"a stat panel goes on its number (2.5 billion said at 14.2 s -> starts at {t}, {why})")
t, _ = at({"type": "gold_counter", "value": "2.5B", "prefix": "$"})
ok(t == 13.95, f"'2.5B' written as text: the same word ({t})")
t, _ = at({"type": "stat_type", "value": "2.5", "unit": "BILLION DOLLARS"})
ok(t == 13.95, f"2.5 + a unit 'BILLION DOLLARS': the same word ({t})")
t, _ = at({"type": "gold_counter", "value": 2500000000}, W(("2.5", 11.0), ("percent", 11.3), ("then", 12.0), ("2.5", 15.0),
                                                            ("billion", 15.3)))
ok(t == 14.75, f"'2.5 percent' earlier in the shot does not count for 2.5 billion ({t})")
t, why = at({"type": "glass_stat", "value": 2500000000}, W(("2.5", 10.3), ("billion", 10.6), ("in", 11.0), ("sales", 11.2)))
ok(t == 10.0 and why == "", "a number said in the first 0.8 s: the template stays on the cut")
t, _ = at({"type": "glass_stat", "value": 2500000000}, W(("and", 10.5), ("then", 12.0), ("2.5", 17.6), ("billion", 17.8)))
ok(t == 15.8, f"a number said at the end of the shot: as late as 2.2 s on screen allows ({t})")
t, why = at({"type": "glass_stat", "value": 740000, "label": "copper mine"})
ok(t == 10.0 and why == "", "a number never said in the shot: on the cut (its label word does not move it)")
t, _ = at({"type": "big_percent", "value": 45, "caption": "of the world's cobalt"},
          W(("today", 10.0), ("about", 12.5), ("forty-five", 12.8), ("percent", 13.2)))
ok(t == 12.55, f"a spelled-out 'forty-five percent' ({t})")
t, _ = at({"type": "stat_type", "value": 250000, "unit": "tonnes"},
          W(("about", 11.0), ("two", 12.0), ("hundred", 12.2), ("and", 12.4), ("fifty", 12.5), ("thousand", 12.8), ("tonnes", 13.1)))
ok(t == 11.75, f"'two hundred and fifty thousand' = 250000 ({t})")
t, _ = at({"type": "corner_tag", "text": "OPERATING SINCE 2017", "pos": "tr"},
          W(("in", 10.0), ("2018", 12.0), ("it", 13.0), ("opened", 14.0), ("in", 14.5), ("2017", 15.0)))
ok(t == 14.75, f"a year only on the same year (2018 said first, 2017 later: {t})")
t, _ = at({"type": "big_percent", "value": 7, "caption": "of the world's cobalt"},
          W(("Congo", 10.0), ("holds", 11.0), ("most", 12.0), ("cobalt", 13.5)))
ok(t == 13.25, f"a number under 10 never anchors - its caption's word does ('cobalt': {t})")

print("names:")
t, why = at({"type": "country_map", "country": "Indonesia", "tint": "native"},
            W(("Then", 10.0), ("the", 11.0), ("ore", 11.5), ("goes", 12.0), ("to", 12.5), ("Indonesia's", 13.0), ("smelters", 13.5)))
ok(t == 12.75 and "Indonesia" in why, f"a country map on its country ('Indonesia's' at 13.0 -> {t})")
t, _ = at({"type": "pill_label", "text": "JAPANESE CASH INVESTMENT"},
          W(("After", 10.0), ("that", 10.5), ("money", 12.0), ("from", 13.6), ("Japan", 14.0), ("arrived", 14.4)))
ok(t == 13.75, f"a label on its first content word ('Japan' for JAPANESE: {t})")
t, _ = at({"type": "pill_label", "text": "THE BIG MOVE"}, W(("then", 10.0), ("the", 12.0), ("big", 13.0), ("move", 14.0)))
ok(t == 13.75, f"common words never anchor, the rest does ('move': {t})")
t, _ = at({"type": "callout_label", "text": "Grasberg mine", "at_word": "pit"},
          W(("the", 10.0), ("Grasberg", 11.0), ("open", 13.0), ("pit", 13.4), ("is", 13.8)))
ok(t == 13.15, f"'at_word' pins it ('pit' at 13.4 -> {t})")

print("on the cut:")
for typ in ("chapter_line", "serif_title", "item_card", "gta_countdown_entry", "gh_chapter", "intro", "teaser_strip", "data_stage"):
    t, _ = at({"type": typ, "title": "2.5 billion", "value": 2500000000})
    ok(t == 10.0, f"{typ} (the shot itself) stays on the cut")
for typ in ("gta_countdown_deck", "gta_atlas_radar", "gta_reveal_recreate", "gta_guide_wanted"):     # (2026-11-08)
    t, _ = at({"type": typ, "title": "2.5 billion", "value": 2500000000, "state": "search", "label": "mine"})
    ok(t == 10.0, f"{typ} (the whole shot / on the cut, its steps on their words inside it) stays on the cut")
GW = W(("the", 10.0), ("cops", 11.0), ("search", 12.0), ("the", 12.6), ("gameplay", 13.0), ("recreation", 13.5), ("street", 14.0))
t, _ = at({"type": "gta_guide_meter", "title": "Street rep", "label": "RECREATION · NOT REAL GAMEPLAY"}, GW)
ok(t == 13.75, f"a drawn HUD's honesty label never anchors it (not 'gameplay' / 'recreation'): its title does ('street': {t})")
t, _ = at({"type": "gta_guide_phone", "label": "Recreation - not real gameplay"}, GW)
ok(t == 10.0, f"  a label that is only the honesty text: on the cut ({t})")
NW = W(("the", 10.0), ("NTSB", 12.0), ("shows", 12.5), ("the", 13.0), ("final", 13.4), ("approach", 13.8))
t, why = at({"type": "ft_note", "text": "NTSB recreation of the final approach"}, NW)
t2, _ = at({"type": "ft_note", "text": "NTSB animation of the final approach"}, NW)
ok(t == 11.75 and t2 == 11.75 and "NTSB" in why,
   f"  only the honesty phrase is left out: a documentary note that mentions a recreation still starts on its word ('NTSB': {t}, {why})")
t, _ = at({"type": "gta_guide_meter", "title": "Heat", "label": "RECREATION · NOT REAL GAMEPLAY · BASED ON TRAILER 2"},
          W(("the", 10.0), ("trailer", 12.0), ("heat", 13.0)))
ok(t == 11.75, f"  a chip with more words after the honesty phrase: those words still count ('trailer': {t})")
t, _ = at({"type": "glass_stat", "value": 2500000000, "on_cut": True})
ok(t == 10.0, '"on_cut": true stays on the cut')
t, _ = at({"type": "glass_stat", "value": 2500000000}, shot={**SHOT, "kind": "card"})
t2, _ = at({"type": "glass_stat", "value": 2500000000}, shot={**SHOT, "kind": "video"})
ok(t == 10.0 and t2 == 13.95, f"a plan card (no footage of its own: the template IS its picture) stays on the cut ({t}); over footage "
                              f"it goes on its word ({t2}) - tools/hikka_empty_selftest.py")
t, _ = at({"type": "glass_stat", "value": 2500000000}, shot={"start": 10.0, "end": 12.8})
ok(t == 10.0, "a shot under 3 s long stays on the cut")
os.environ["YTA_TPL_ON_CUT"] = "1"
t, _ = at({"type": "glass_stat", "value": 2500000000})
os.environ.pop("YTA_TPL_ON_CUT")
ok(t == 10.0, "YTA_TPL_ON_CUT=1: the old timing")
ok(at({}) == (10.0, ""), "no template: the shot's start")

print("the shot's own footage carries on:")
els = ['<div id="m3" class="clip tpl" data-start="13.950" data-duration="4.1" data-track-index="13"><b>0</b></div>',
       '<video id="bg4" class="clip full" data-start="13.950" data-duration="4.100" data-track-index="4" data-media-start="0.0" '
       'data-volume="0" muted playsinline src="media/mm4_shot_12.mp4"></video>',
       '<div id="m5" class="clip" data-start="13.950" data-duration="4.1"><video class="clip" data-start="14.200" data-duration="3" '
       'data-media-start="0.3" src="media/mm5_shot_12.mp4"></video></div>',
       '<div id="m6" class="clip" data-start="13.950" data-duration="4.1"><video class="inner" src="media/mm6_shot_12.mp4"></video></div>',
       '<video id="bg7" class="clip full" data-start="13.950" data-duration="4.1" data-media-start="0.0" src="media/mm7_other_9.mp4"></video>']
before = list(els)
n = TS.carry_footage(els, 1, "media/shot_12.mp4", 9.6)
ms = [re.findall(r'data-media-start="([\d.]+)"', e) for e in els]
ok(n == 3, f"3 clips of the shot's own file moved ({n})")
ok(ms[1] == ["4.650"], f"its background starts on the frame the shot shows at 13.95 s: 0.3 + (13.95 - 9.6) = 4.65 ({ms[1]})")
ok(ms[2] == ["4.900"], f"a video inside a card: from its own start ({ms[2]})")
ok(ms[3] == ["4.650"], f"a video with no start of its own: its card's start ({ms[3]})")
ok(els[4] == before[4] and els[0] == before[0], "another file's clip and the text are not touched")
ok(TS.carry_footage(els, 0, None, 9.6) == 0, "no file (a card): nothing to carry")

# 2026-11-15 (bug mwdmfoyt): a member's French video drew a stack TETE / THORAX / ABDOMEN / PATTES at 249.10 s, 3.9 s before 'tete'
# was said (its words were in a "lines" list, which was never read), its statement cards on shots with no footage came 2.4-3.0 s
# early, the planners never asked for a template's at_word (and the plan's checks dropped it from every template but a member's
# own), and 22 of 30 templates stayed on the cut with nothing in the build log
print("a list template lands on its first spoken item (the shot-46 case):")
S46 = {"start": 249.10, "end": 256.6, "kind": "video"}
FR = W(("Regardez", 249.3), ("son", 249.9), ("corps", 250.2), ("il", 250.9), ("se", 251.1), ("divise", 251.4), ("en", 251.9),
       ("trois", 252.1), ("parties", 252.5), ("la", 252.8), ("tête", 253.0), ("le", 253.5), ("thorax", 253.8), ("et", 254.4),
       ("l'abdomen", 254.6), ("puis", 255.4), ("six", 255.7), ("pattes", 256.0))
ITEMS = ["TÊTE", "THORAX", "ABDOMEN", "PATTES"]
t, why = at({"type": "zzr_stack", "lines": ITEMS}, FR, S46)
ok(t == 252.75 and "tête" in why, f"the stack's words in a \"lines\" list: on 'tête' (253.00 - 0.25 = 252.75), not on the cut 249.10 ({t}, {why})")
t, _ = at({"type": "zzr_stack", "text": " / ".join(ITEMS)}, FR, S46)
t2, _ = at({"type": "zzr_stack", "lines": ITEMS, "at_word": "tête"}, FR, S46)
ok(t == 252.75 and t2 == 252.75, f"  the same words under \"text\", or the plan's at_word: the same moment ({t}, {t2})")
got = [(k, at({"type": "zzr_stack", k: v}, FR, S46)[0]) for k, v in (
    ("items", [{"text": x} for x in ITEMS]), ("items", [{"label": x} for x in ITEMS]), ("rows", [[x, i] for i, x in enumerate(ITEMS, 1)]),
    ("words", ITEMS), ("points", [[300 + 200 * i, 500, x] for i, x in enumerate(ITEMS)]), ("pills", ITEMS))]
ok({t for _, t in got} == {252.75}, f"  items (a dict item's text / label), rows, words, points and pills the same way ({got})")
t, _ = at({"type": "zzr_stack", "title": "LE CORPS", "lines": ITEMS}, FR, S46)
ok(t == 249.95, f"  its own title ('corps', said at 250.2 s, before its first item) counts too: on whichever is said first - "
                f"each line still on its word (line_times) ({t})")      # (2026-11-15 review: its items outranked it - TOP SPEED /
#                                                                         BYPASS RATIO came on seconds after the narrator said them)
t, _ = at({"type": "zzr_list_panel", "lines": ITEMS}, FR, S46)
ok(t == 249.10, f"  a list that IS the shot (an on-the-cut name) stays on the cut ({t})")

print("the build log's line for a template that stays on the cut of a long shot with nothing to land on:")
cn = getattr(TS, "cut_note", None)
note = lambda tp, shot=S46, words=FR, **k: cn({**shot, "template": tp}, words, **k) if cn else None
n1 = note({"type": "zzr_stack", "lines": ["COPPER", "GOLD"]})
ok(bool(n1) and "stays on the cut" in n1 and "at_word" in n1 and "copper" in n1.lower(),
   f"no at_word and none of its words said in a 7.5 s shot: it says so ({n1})")
ok(TS.place({**S46, "template": {"type": "zzr_stack", "lines": ["COPPER", "GOLD"]}}, FR) == (249.1, "", ""),
   "  place() is unchanged: on the cut, no at_word note (the miss is only about a plan's own at_word)")
n2 = note({"type": "glass_stat", "value": 740000}, SHOT, SAY)
ok(bool(n2) and "number" in n2, f"  a number it shows that is not said: said too ({n2})")
quiet = {"a 3.5 s shot": note({"type": "zzr_stack", "lines": ["COPPER"]}, {"start": 10.0, "end": 13.5}),
         "a plan's at_word": note({"type": "zzr_stack", "lines": ["COPPER"], "at_word": "copper"}),
         "an on-the-cut name": note({"type": "chapter_line", "title": "COPPER"}),
         "on_cut": note({"type": "zzr_stack", "lines": ["COPPER"], "on_cut": True}),
         "a card shot": note({"type": "zzr_stack", "lines": ["COPPER"]}, {**S46, "kind": "card"}),
         "a template on its word": note({"type": "zzr_stack", "lines": ITEMS})}
ok(cn is not None and not any(quiet.values()), f"  none for {', '.join(quiet)} ({[k for k, v in quiet.items() if v]})")

print("a template's at_word / on_cut survive the plan's checks (every branch):")
from studio import plan_gemini as PG, plan_agents as PA, styles as S   # noqa: E402
msgs = []
nt = lambda kind, m: msgs.append(m)
dd, nv = S.get("deepdive"), S.get("navalpower")
b_, _ = PG.check_template({"type": "glass_stat", "value": 2500000000, "label": "a year", "at_word": "billion", "on_cut": False}, dd, 10.0, nt)
d_, _ = PG.check_template({"type": "ft_bignum", "value": 45000, "text": "TONS", "at_word": "forty-five"}, nv, 10.0, nt)
sh_st = {"id": "zzr_shared", "user": True, "plan": {}, "theme": "navalpower", "planner": "- ft_bignum for a big number"}
s_, _ = PG.check_template({"type": "ft_bignum", "value": 45000, "text": "TONS", "at_word": "forty-five", "on_cut": True}, sh_st, 10.0, nt,
                          None, set())
ok((b_ or {}).get("at_word") == "billion" and (b_ or {}).get("on_cut") is False,
   f"a built-in template (Deep Dive's glass_stat) keeps its at_word / on_cut ({b_})")
ok((d_ or {}).get("at_word") == "forty-five", f"a built-in style's own device (Naval Power's ft_bignum) keeps its at_word ({d_})")
ok((s_ or {}).get("at_word") == "forty-five" and (s_ or {}).get("on_cut") is True,
   f"a shared template (a member style's notes naming a studio template) keeps them, and still builds ({s_}; {msgs[-1:]})")
msgs.clear()
p_, _ = PG.check_template({"type": "glass_stat", "value": 1944, "at_word": "<the word it starts on>"}, dd, 10.0, nt)
y_, _ = PG.check_template({"type": "glass_stat", "value": 1944, "at_word": 1944}, dd, 10.0, nt)
ok(p_ is not None and "at_word" not in p_ and any("at_word" in m for m in msgs) and (y_ or {}).get("at_word") == "1944",
   f"  a copied \"<placeholder>\" at_word is left out (the template stays, said); one written as a number becomes a word ({p_}; {y_})")

print("a card shot whose template's word comes late starts 0.4 s before it (the graphics merge):")
CD = os.path.join(ROOT, "projects", "_tplsync_cards")
try:
    from PIL import Image
    shutil.rmtree(CD, ignore_errors=True)
    os.makedirs(os.path.join(CD, "media"))
    for sid_, secs in ((53, 10), (63, 6)):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-t", str(secs), "-i", "testsrc2=s=320x180:r=30", "-c:v",
                        "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", os.path.join(CD, "media", f"shot_{sid_}.mp4")], check=True)
    for sid_ in (73, 85):
        Image.new("RGB", (320, 180), (90, 60, 30)).save(os.path.join(CD, "media", f"shot_{sid_}.jpg"))
    STMT = lambda text, aw=None: {"type": "type_statement", "text": text, **({"at_word": aw} if aw else {})}
    CSH = [{"id": 53, "start": 246.0, "kind": "video"},                                             # (6.6 s with the move: Naval
           #                                                                                         Power's longest shot is 7 s)
           {"id": 54, "start": 249.1, "kind": "video", "template": STMT("LA TÊTE", "tête")},       # nothing found: a card
           {"id": 55, "start": 256.6, "kind": "video"},
           {"id": 63, "start": 262.0, "kind": "video"},                                             # a 6 s clip: too short to run on
           {"id": 64, "start": 267.1, "kind": "card", "template": STMT("LE SIGNAL", "signal")},
           {"id": 65, "start": 273.0, "kind": "video"},
           {"id": 73, "start": 278.0, "kind": "image"},                                             # a still runs on as far as the
           #                                                                                         style's longest shot (6.1 s)
           {"id": 74, "start": 280.0, "kind": "video", "template": STMT("LE CUIVRE")},              # (no at_word: its own word)
           {"id": 75, "start": 290.0, "kind": "video"},
           {"id": 76, "start": 296.0, "kind": "card", "template": STMT("L'ARGENT", "argent")},      # its word 1.0 s in: on its cut
           {"id": 85, "start": 300.0, "kind": "image"},
           {"id": 86, "start": 305.0, "kind": "card", "template": STMT("LA MINE", "mine")},         # 5 s: the style's 4 s minimum
           {"id": 87, "start": 310.0, "kind": "video"}]
    for s_ in CSH:
        s_.setdefault("overlays", [])
    CREG = {"53": {"platform": "youtube", "file": "media/shot_53.mp4", "kind": "video", "from": 0, "to": 10},
            "54": {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0},
            "63": {"platform": "youtube", "file": "media/shot_63.mp4", "kind": "video", "from": 0, "to": 6},
            "73": {"platform": "web-image", "file": "media/shot_73.jpg", "kind": "image"},
            "74": {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0},
            "85": {"platform": "web-image", "file": "media/shot_85.jpg", "kind": "image"}}
    CW = FR + W(("le", 267.5), ("signal", 270.0), ("du", 281.0), ("cuivre", 284.5), ("et", 296.3), ("argent", 297.0), ("la", 306.0),
                ("mine", 308.5), ("fin", 312.0))
    nxt = lambda i: CSH[i + 1]["start"] if i + 1 < len(CSH) else 315.4
    CGM = {"shots": {str(s_["id"]): [s_["start"], nxt(i)] for i, s_ in enumerate(CSH)}, "parts": [{"k": 1, "ids": [s_["id"] for s_ in CSH]}]}
    cplan = {"style": "navalpower", "shots": json.loads(json.dumps(CSH))}
    lines = PA._gapply(cplan, CGM, {1: []}, nv, set(), CW, 315.0, reg=CREG, pdir=CD)
    st_ = {s_["id"]: s_["start"] for s_ in cplan["shots"]}
    ok(st_[54] == 252.6 and st_[53] == 246.0 and any("shot 54" in x and "252.60" in x for x in lines),
       f"a card (nothing found) whose at_word 'tête' is said 3.9 s after its cut starts 0.4 s before it (252.60); the shot before runs "
       f"on - its 10 s clip covers it ({st_[54]}; {[x for x in lines if 'shot 54' in x][:1]})")
    ok(st_[74] == 284.1, f"  a card whose own word ('cuivre', no at_word) comes late, after a still: 0.4 s before it ({st_[74]})")
    ok(st_[86] == 306.0, f"  never shorter than the style's minimum (4 s): as close to its word as that allows ({st_[86]})")
    ok(st_[64] == 267.1 and any("shot 64" in x for x in lines),
       f"  the shot before's clip (6 s) cannot run on: it stays on its cut, and says why ({[x for x in lines if 'shot 64' in x][:1]})")
    ok(st_[76] == 296.0 and [s_["start"] for s_ in cplan["shots"] if s_["id"] not in (54, 74, 86)]
       == [s_["start"] for s_ in CSH if s_["id"] not in (54, 74, 86)],
       "  a word 1.0 s after the cut, and every other shot: as they were (never a gap: the shot before runs to the card's new start)")
    # 2026-11-15 review (group 2): graphics-merge runs while the footage downloads - a template shot the fetch had not reached yet
    # was no card then, and the merge said nothing about it (the render's slice times it again: say so, and which ones come late)
    fplan = {"style": "navalpower", "shots": json.loads(json.dumps(CSH))}
    flines = PA._gapply(fplan, CGM, {1: []}, nv, set(), CW, 315.0, reg={k: v for k, v in CREG.items() if k not in ("54", "74")}, pdir=CD)
    fl = next((x for x in flines if "still being fetched" in x), "")
    ok(fl and "2 shots" in fl and "54" in fl and "74" in fl and "slice" in fl
       and {s_["id"]: s_["start"] for s_ in fplan["shots"]}[54] == 249.1,
       f"  two template shots the fetch has not reached yet (no sources.json row): they keep their cut, and the merge says how many "
       f"and which come late on their word - the render's slice times them again ({fl or flines[-2:]})")
    again = json.loads(json.dumps(cplan))
    rows2 = {1: [{"id": 54, "overlays": [{"type": "tag", "at": 0.5, "text": "TÊTE"}]},
                 {"id": 53, "overlays": [{"type": "tag", "at": 1.0, "text": "CORPS"}]}]}
    lines2 = PA._gapply(again, CGM, rows2, nv, set(), CW, 315.0, reg=CREG, pdir=CD)
    by2 = {s_["id"]: s_ for s_ in again["shots"]}
    ok(by2[54]["start"] == 252.6 and by2[54]["overlays"] and by2[53]["overlays"] and not any("left out" in x for x in lines2),
       f"graphics-merge again: the same starts, and the agents' rows for the card and the shot before still apply ({lines2[:2]})")
    ss = sorted(again["shots"], key=lambda x: x["start"])            # a graphics split made AFTER the move (its windows: the new starts)
    CGM2 = {"shots": {str(x["id"]): [x["start"], ss[i + 1]["start"] if i + 1 < len(ss) else 315.4] for i, x in enumerate(ss)},
            "parts": CGM["parts"]}
    lines2b = PA._gapply(again, CGM2, {1: [{"id": 54, "overlays": []}, {"id": 53, "overlays": []}]}, nv, set(), CW, 315.0, reg=CREG, pdir=CD)
    ok(by2[54]["start"] == 252.6 and by2[54]["overlays"] == [] and by2[53]["overlays"] == [] and not any("left out" in x for x in lines2b),
       f"  a graphics split made after the move: its rows apply too, the card stays on its word ({lines2b[:2]})")
    lines3 = PA._gapply(again, CGM, {1: [{"id": 54, "template": None}]}, nv, set(), CW, 315.0, reg=CREG, pdir=CD)
    ok({s_["id"]: s_["start"] for s_ in again["shots"]}[54] == 249.1 and "start_was" not in by2[54],
       f"  its template removed: the card is back on its cut ({[x for x in lines3 if 'shot 54' in x][:1]})")
except Exception as e:                                              # noqa: BLE001
    ok(False, f"the late card shots: {type(e).__name__}: {e}")
finally:
    shutil.rmtree(CD, ignore_errors=True)

print("a real Deep Dive page (hf_build):")
TMP = os.path.join(ROOT, "projects", "_tplsync_test")    # hf_build reads template assets repo-relative: a real project


def ff(*a):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)


try:
    from studio import hf_build
    hd = TMP
    shutil.rmtree(hd, ignore_errors=True)
    os.makedirs(os.path.join(hd, "media"), exist_ok=True)
    wav = os.path.join(hd, "voice.wav")
    ff("-f", "lavfi", "-t", "14", "-i", "anullsrc=r=48000:cl=mono", wav)
    for sid in (1, 2):
        ff("-f", "lavfi", "-t", "12", "-i", "testsrc2=s=1920x1080:r=30", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
           os.path.join(hd, "media", f"shot_{sid}.mp4"))
    words = W(("Grasberg", 0.2), ("sits", 0.8), ("high", 1.2), ("in", 1.6), ("the", 1.8), ("mountains", 2.0), ("and", 3.0),
              ("last", 3.5), ("year", 3.9), ("it", 4.3), ("made", 4.6), ("2.5", 5.0), ("billion", 5.3), ("dollars", 5.7),
              ("for", 6.4), ("its", 6.8), ("owners", 7.0), ("Then", 9.2), ("came", 9.6), ("Indonesia", 10.4), ("itself", 11.0))
    json.dump({"duration": 13.6, "audio": wav, "words": words}, open(os.path.join(hd, "words.json"), "w", encoding="utf-8"))

    def plan(on_cut=False):
        json.dump({"subject": "Grasberg mine", "motion": True, "theme": "deepdive", "style": "deepdive", "cuts_only": True,
                   "burns": 0, "wipes": 0, "glitch": False, "icons": False, "captions": False,
                   "shots": [{"id": 1, "start": 0.0, "kind": "video", "queries": ["Grasberg mine aerial"], "must_show": "the mine",
                              "overlays": [], "template": {"type": "glass_stat", "value": 2500000000, "prefix": "$",
                                                           "label": "a year", **({"on_cut": True} if on_cut else {})}},
                             {"id": 2, "start": 9.0, "kind": "video", "queries": ["Indonesia"], "must_show": "x", "overlays": [],
                              "template": {"type": "pill_label", "text": "COPPER GIANT"}}]},   # (its words are never said)
                  open(os.path.join(hd, "plan.json"), "w", encoding="utf-8"))
    json.dump({str(i): {"platform": "youtube", "id": f"x{i}", "title": "t", "file": f"media/shot_{i}.mp4", "from": 0, "to": 12,
                        "kind": "video"} for i in (1, 2)}, open(os.path.join(hd, "sources.json"), "w", encoding="utf-8"))

    def built():
        out = io.StringIO()
        if os.path.isdir(os.path.join(hd, "hf")):
            shutil.rmtree(os.path.join(hd, "hf"))
        os.chdir(ROOT)
        try:
            with contextlib.redirect_stdout(out):
                hf_build.build("_tplsync_test")
        finally:
            os.chdir(ROOT)
        return open(os.path.join(hd, "hf", "index.html"), encoding="utf-8").read(), out.getvalue()

    plan()
    page, log = built()
    panel = re.search(r'<div id="\w+" class="clip tpl[^"]*" data-start="([\d.]+)"[^>]*><div class="ddglass">', page)
    bg = re.search(r'<video id="bg\d+" class="clip full" data-start="([\d.]+)"[^>]*data-media-start="([\d.]+)"[^>]*'
                   r'src="media/mm\d+_shot_1\.mp4"', page)
    ok(panel and float(panel.group(1)) == 4.75, f"the glass panel starts on '2.5' (5.0 s - 0.25): {panel and panel.group(1)}")
    ok(bg and float(bg.group(1)) == 4.75 and abs(float(bg.group(2)) - 5.05) < 0.002,
       f"its blurred footage starts there on the frame the shot shows (0.3 + 4.75 = 5.05): {bg and bg.groups()}")
    ok("glass_stat on '2.5' at 5.00 s" in log, "the build log says where it went")
    ok(re.search(r"\[build\] shot 2: pill_label stays on the cut \(9\.00 s[^\n]*at_word", log),
       "...and why a template stays on the cut of a 5 s shot (none of its words is said there): "
       + next((x for x in log.splitlines() if "shot 2: pill_label" in x), "(no line)"))
    plan(on_cut=True)
    page, log = built()
    panel = re.search(r'<div id="\w+" class="clip tpl[^"]*" data-start="([\d.]+)"[^>]*><div class="ddglass">', page)
    bg = re.search(r'<video id="bg\d+" class="clip full" data-start="([\d.]+)"[^>]*data-media-start="([\d.]+)"[^>]*'
                   r'src="media/mm\d+_shot_1\.mp4"', page)
    ok(panel and float(panel.group(1)) == 0.0 and bg and float(bg.group(2)) == 0.0,
       f'"on_cut": exactly as before (panel at {panel and panel.group(1)}, its footage from {bg and bg.group(2)})')
except Exception as e:
    ok(False, f"the Deep Dive page build: {type(e).__name__}: {e}")
finally:
    shutil.rmtree(TMP, ignore_errors=True)


def zz_member_list(ctx, t0, dur, items, times=None):
    """a member's own list template (user_styles/<id>/theme.py): its `times` = seconds after its start"""
    eid = ctx.clip("".join(f'<b class="zzm{k}">{x}</b>' for k, x in enumerate(items)), t0, dur, 12)
    for k in range(len(items)):
        a = t0 + (times[k] if times and k < len(times) else 0.3 * k)
        ctx.js.append(f'tl.fromTo("#{eid} .zzm{k}",{{opacity:0}},{{opacity:1,duration:0.2}},{a:.3f});')


# 2026-11-15 (bug mwdmfoyt, the rest): the stack's lines came in at the template's own pace from its start (one start time for the
# whole list), the French words "plus" / "tout" anchored shots 77 and 109 (the timing's common words were English only), and
# "l'abdomen" never matched ABDOMEN; the counters showed "2,243" in a French video
print("each line of a list template on its own word (tplsync.line_times - hf_build passes it as times=):")
import inspect                                                      # noqa: E402
from studio import motion as M                                      # noqa: E402
lt, tkey = getattr(TS, "line_times", None), getattr(TS, "times_key", None)
D46 = round(256.6 - 252.75 + 0.05, 2)                               # (hf_build's dur: the rest of its shot + 0.05 s)
if lt and tkey:
    tms, unsaid = lt({"lines": ITEMS}, FR, 252.75, D46, "lines")
    ok(tms == [252.75, 253.55, 254.35, 255.75] and unsaid == [],
       f"the shot-46 stack: TÊTE / THORAX / ABDOMEN / PATTES each 0.25 s before its word, never before the template ({tms})")
    tms2, _ = lt({"lines": ["TETE", "THORAX", "L'ABDOMEN", "PATTES"]}, FR, 252.75, D46, "lines")
    ok(tms2 == tms, f"  'TETE' without its accent, L'ABDOMEN / ABDOMEN for the spoken \"l'abdomen\": the same words ({tms2})")
    tms3, _ = lt({"lines": ITEMS}, FR, 249.10, round(256.6 - 249.10 + 0.05, 2), "lines")
    ok(tms3 == tms, f"  a template on the cut (a card shot: never a bare stage) - its lines still come on their words ({tms3})")
    tms4, unsaid4 = lt({"lines": ITEMS + ["ANTENNES"]}, FR, 249.10, 7.55, "lines")
    ok(tms4 is None and unsaid4 == ["ANTENNES"], f"  a line whose word is never said while it is on screen: no times, and it is "
                                                 f"named ({unsaid4})")
    tms5, _ = lt({"items": [{"text": "Head", "at_word": "tête"}, {"text": "Chest", "at_word": "thorax"}]}, FR, 249.10, 7.55, "items")
    tms6, _ = lt({"rows": [["THORAX", 3], ["PATTES", 6]]}, FR, 249.10, 7.55, "rows")
    ok(tms5 == [252.75, 253.55] and tms6 == [253.55, 255.75],
       f"  an item's own at_word (the list overlay's way), a [label, value] row's label ({tms5}, {tms6})")
    YRS = W(("en", 10.0), ("1901", 11.0), ("puis", 12.0), ("en", 12.6), ("1902", 13.0), ("enfin", 14.0))
    tms7, _ = lt({"points": [[1901, "LA REINE"], [1902, "LE ROI"]]}, YRS, 10.0, 7.0, "points")
    tms8, un8 = lt({"points": [[640, 300, "LA REINE"], [900, 300, "LE ROI"]]}, YRS, 10.0, 7.0, "points")
    ok(tms7 == [10.75, 12.75] and tms8 is None and len(un8) == 2,
       f"  a [year, label] point whose words are not said: on its year ({tms7}); an [x, y, label] pin's place is no number ({un8})")
    nt = TS._name_toks({"items": [["media:12", "TETE"], [os.path.join("C:/u/projects/zz-shot-media", "media", "shot_3.jpg"), "THORAX"],
                                  ["https://example.org/photo", "PATTES"]]})
    ok(nt == ["tete", "thorax", "pattes"], f"  a picture's path / media:<id> / link in a row is no word it shows ({nt})")
    LS = {k: ["A", "B"] for k in ("lines", "items", "points", "rows", "tags", "stops", "regions", "text")}
    takes = {n: tkey(inspect.signature(getattr(M, n)).parameters, LS, getattr(M, n))
             for n in ("red_label", "ft_note", "ft_define", "ft_timeline", "gh_legend", "gh_spot", "grid_board", "list_panel",
                       "gta_guide_tags", "gta_guide_road", "gta_atlas_zones", "karaoke", "pill_label")}
    want = {"red_label": "lines", "ft_note": "lines", "ft_define": "lines", "ft_timeline": "points", "gh_legend": "items",
            "gh_spot": "items", "grid_board": "items", "list_panel": "items", "gta_guide_tags": None, "gta_guide_road": None,
            "gta_atlas_zones": None, "karaoke": None, "pill_label": None}
    ok(takes == want, "who gets times=: a template that takes `times` and a list (lines / items / points / ...) - never GTA's relative "
                      "tag times, the Atlas's x N multiplier or karaoke's word times ("
                      + str({k: v for k, v in takes.items() if v != want[k]} or "all as wanted") + ")")
    marked = lambda ctx, t0, dur, items, times=None: None          # noqa: E731
    marked.line_times = True
    rl = M.red_label
    rl.line_times = False
    try:
        got = (tkey(inspect.signature(zz_member_list).parameters, LS, zz_member_list),
               tkey(inspect.signature(marked).parameters, LS, marked), tkey(inspect.signature(rl).parameters, LS, rl))
    finally:
        del rl.line_times
    ok(got == (None, "items", None), "  a member's own list template with a `times` of its own: never given one - its plan's `times` "
                                     f"as written (the rule of a Hold); fn.line_times = True / False decides ({got})")
    fills = getattr(TS, "fills_times", lambda *a: None)
    got = {n: fills(inspect.signature(f).parameters, f) for n, f in (
        ("red_label", M.red_label), ("ft_timeline", M.ft_timeline), ("gta_guide_tags", M.gta_guide_tags),
        ("gta_atlas_zones", M.gta_atlas_zones), ("karaoke", M.karaoke), ("member", zz_member_list), ("marked", marked))}
    ok(got == {"red_label": True, "ft_timeline": True, "gta_guide_tags": False, "gta_atlas_zones": False, "karaoke": False,
               "member": False, "marked": True},
       f"  whose `times` hf_build fills (a plan's dropped, even on a 1-line list) and whose stays the plan's ({got})")
else:
    ok(False, "tplsync.line_times / times_key: missing")

print("  the shipped list templates show each line at its own time:")
HFT = tempfile.mkdtemp(prefix="tplsync_times_")
try:
    from PIL import Image
    pic = os.path.join(HFT, "pic.jpg")
    Image.new("RGB", (320, 180), (90, 60, 30)).save(pic)
    TT = [12.345, 13.579, 15.135]

    def js_of(fn, *a, **k):
        ctx = M.Ctx(HFT)
        getattr(M, fn)(ctx, 10.0, 8.0, *a, **k)
        return "\n".join(ctx.js)
    L3 = ["TÊTE", "THORAX", "PATTES"]
    for fn, a, k in (("red_label", (L3,), {}), ("ft_note", (L3,), {}), ("ft_define", ("INSECTE", L3), {}),
                     ("ft_timeline", ([[1901, "TÊTE"], [1902, "THORAX"], [1903, "PATTES"]],), {}),
                     ("gh_legend", ([["*", x, "line"] for x in L3],), {}), ("gh_spot", ([[x, "sub"] for x in L3],), {}),
                     ("grid_board", ([[pic, x] for x in L3],), {}), ("list_panel", ("CORPS", L3), {})):
        try:
            with_t, plain = js_of(fn, *a, times=TT, **k), js_of(fn, *a, **k)
            none_t = js_of(fn, *a, times=None, **k)
            ok(all(f"{t:.3f})" in with_t for t in TT) and not any(f"{t:.3f})" in plain for t in TT) and none_t == plain,
               f"{fn}: each line at its time ({TT}); without times (or times=None) its own pace as before")
        except Exception as e:                                      # noqa: BLE001
            ok(False, f"{fn} with times: {type(e).__name__}: {e}")
finally:
    shutil.rmtree(HFT, ignore_errors=True)

print("the video's own common words never anchor a template; elisions and accents match (step 6):")
FRS = W(("Il", 10.0), ("y", 10.2), ("en", 10.4), ("a", 10.6), ("plus", 10.9), ("que", 11.2), ("tout", 11.6), ("le", 12.0),
        ("reste", 12.3), ("du", 13.2), ("cuivre", 13.5), ("chilien", 14.0))
FRD = W(*[(w, 1.0 + i * 0.3) for i, w in enumerate("le la les de des et est un une dans pour qui que sur au".split())]) + FRS


def fr_at(tpl, words=FRS, **k):
    try:
        return TS.start({**SHOT, "template": tpl}, words, **k)
    except TypeError:                                               # (the code before the fix: no lang)
        return None


t1 = fr_at({"type": "zzr_tag", "text": "PLUS DE CUIVRE"}, lang="fr")
t2 = fr_at({"type": "zzr_tag", "text": "TOUT"}, lang="fr")
ok(t1 and t1[0] == 13.25 and t2 == (10.0, ""), f"French: 'plus' (shot 77) and 'tout' (shot 109) never anchor - PLUS DE CUIVRE on "
                                              f"'cuivre' ({t1}), TOUT alone stays on the cut ({t2})")
t3 = fr_at({"type": "zzr_tag", "text": "PLUS DE CUIVRE"}, FRD)
ok(t3 and t3[0] == 13.25, f"  the video's language read from its words when the caller does not say it ({t3})")
t4 = at({"type": "zzr_tag", "text": "PLUS SIZE"}, W(("the", 10.0), ("plus", 12.0), ("size", 12.4), ("models", 13.0), ("now", 13.5)))
ok(t4[0] == 11.75, f"  an English video as before: 'plus' is a word of its own there ({t4})")
t5, t6 = at({"type": "zzr_tag", "text": "ABDOMEN"}, FR, S46), at({"type": "zzr_tag", "text": "TETE"}, FR, S46)
ok(t5[0] == 254.35 and t6[0] == 252.75, f"  ABDOMEN on the spoken \"l'abdomen\" ({t5[0]}), TETE without its accent on 'tête' ({t6[0]})")

print("a French page (hf_build): the stack's lines each on its word, the page in French, its counter in French:")
TMPF = os.path.join(ROOT, "projects", "_tplsync_fr")
try:
    from PIL import Image
    from studio import hf_build
    shutil.rmtree(TMPF, ignore_errors=True)
    os.makedirs(os.path.join(TMPF, "media"))
    wav = os.path.join(TMPF, "voice.wav")
    ff("-f", "lavfi", "-t", "17", "-i", "anullsrc=r=48000:cl=mono", wav)
    for sid in (1, 2, 3):
        Image.new("RGB", (640, 360), (40, 60, 90)).save(os.path.join(TMPF, "media", f"shot_{sid}.jpg"))
    FRB = W(("Regardez", 0.2), ("bien", 0.6), ("le", 0.9), ("corps", 1.1), ("il", 1.5), ("a", 1.7), ("la", 2.0), ("tête", 2.2),
            ("le", 2.7), ("thorax", 2.9), ("et", 3.5), ("l'abdomen", 3.7), ("puis", 4.6), ("six", 4.9), ("pattes", 5.2), ("qui", 5.8),
            ("sont", 6.0), ("dans", 6.3), ("la", 6.6), ("même", 6.8), ("famille", 7.1), ("on", 8.2), ("en", 8.5), ("compte", 8.7),
            ("plus", 9.0), ("de", 9.3), ("2243", 9.6), ("espèces", 10.2), ("dans", 10.8), ("le", 11.0), ("monde", 11.2),
            ("et", 11.8), ("elles", 12.0), ("sont", 12.3), ("toutes", 12.6), ("différentes", 13.0), ("les", 13.4),
            ("fourmis", 13.7), ("les", 14.1), ("abeilles", 14.4), ("et", 14.9), ("les", 15.0), ("guêpes", 15.2))
    json.dump({"duration": 15.8, "audio": wav, "words": FRB}, open(os.path.join(TMPF, "words.json"), "w", encoding="utf-8"))
    json.dump({"subject": "les insectes", "motion": True, "theme": "deepdive", "style": "deepdive", "cuts_only": True, "burns": 0,
               "wipes": 0, "glitch": False, "icons": False, "captions": False,
               "shots": [{"id": 1, "start": 0.0, "kind": "image", "queries": ["insect"], "must_show": "x", "overlays": [],
                          "template": {"type": "red_label", "lines": ITEMS, "times": [99.0, 99.5, 99.75, 99.9]}},
                         {"id": 2, "start": 8.0, "kind": "image", "queries": ["insects"], "must_show": "x", "overlays": [],
                          "template": {"type": "glass_stat", "value": 2243, "label": "ESPÈCES"}},
                         {"id": 3, "start": 13.3, "kind": "image", "queries": ["ants"], "must_show": "x", "overlays": [],
                          "template": {"type": "zz_member_list", "items": ["FOURMIS", "ABEILLES"], "times": [0.4, 0.9]}}]},
              open(os.path.join(TMPF, "plan.json"), "w", encoding="utf-8"))
    json.dump({str(i): {"platform": "web-image", "file": f"media/shot_{i}.jpg", "kind": "image"} for i in (1, 2, 3)},
              open(os.path.join(TMPF, "sources.json"), "w", encoding="utf-8"))
    out = io.StringIO()
    os.chdir(ROOT)
    M.zz_member_list = zz_member_list                               # (a member's own template, as user_styles registers one)
    try:
        with contextlib.redirect_stdout(out):
            hf_build.build("_tplsync_fr")
    finally:
        os.chdir(ROOT)
        del M.zz_member_list
    page, log = open(os.path.join(TMPF, "hf", "index.html"), encoding="utf-8").read(), out.getvalue()
    ks = {int(k): float(t) for k, t in re.findall(r'\.k(\d)",\{opacity:0\},\{opacity:1,duration:0\.05\},([\d.]+)\)', page)}
    said = {1: 2.9, 2: 3.7, 3: 5.2}                                 # thorax, l'abdomen, pattes
    ok(len(ks) == 4 and all(said[k] - 0.3 <= ks[k] <= said[k] for k in said) and "99.000" not in page,
       f"red_label's lines: THORAX / ABDOMEN / PATTES each typed on its word (said {list(said.values())}) - the plan's own "
       f"\"times\" (99 s) never reach it: {ks}")
    ok(re.search(r"\[build\] shot 1: red_label - its 4 lines each on its word", log) is not None,
       "  the build log says so: " + next((x for x in log.splitlines() if "shot 1: red_label - its" in x), "(no line)"))
    ok('<html lang="fr">' in page, 'the page says its language: <html lang="fr">')
    ok('toLocaleString("fr-FR"' in page and "en-US" not in page,
       "glass_stat's counter writes 2 243 the French way (toLocaleString(\"fr-FR\"), no en-US left on the page)")
    zm = {int(k): float(t) for k, t in re.findall(r'\.zzm(\d)",\{opacity:0\},\{opacity:1,duration:0\.2\},([\d.]+)\)', page)}
    ok(zm == {0: 13.7, 1: 14.2} and "shot 3: zz_member_list - its" not in log,
       f"a member's own list template keeps its plan's `times` (seconds after its start: 13.3 + 0.4 / 0.9) - never the video's clock ({zm})")
except Exception as e:                                              # noqa: BLE001
    ok(False, f"the French page build: {type(e).__name__}: {e}")
finally:
    shutil.rmtree(TMPF, ignore_errors=True)


# 2026-11-15 review (R4, group 1): the planner's at_word on a template that IS the shot / one the style lands on the cut moved it;
# graphics-merge timed the card shots while the footage still downloaded; a late card let the previous list entry's footage run
# over the next one; a list's items outranked its heading; a word two lines share put the next line on early; a moved card left its
# overlays behind
def zzr_deck_plan(ctx, t0, dur, headline_text=""):
    """a member's own template whose name only looks like an on-the-cut one ('deck')"""
    ctx.clip(f"<b>{headline_text}</b>", t0, dur, 10)


def zzr_stat(ctx, t0, dur, text=""):
    """a reaped style's own stat card (its timing: the style's "lands")"""
    ctx.clip(f"<b>{text}</b>", t0, dur, 10)


print("the planner's at_word never moves a template that IS the shot, nor one the style lands on the cut / after a delay:")
from studio import user_styles as US                                # noqa: E402
UT = set(US.template_names())
SAY7 = W(("Number", 10.0), ("seven.", 10.4), ("The", 10.8), ("Ferrari", 11.05), ("F40", 11.6), ("was", 12.2), ("built", 12.6),
         ("in", 13.0), ("1987", 13.3), ("and", 14.0), ("it", 14.5), ("flew", 15.0))
note7 = lambda kind, m: msgs.append(m)                             # noqa: E731 - (nt is a list of words by now)
msgs.clear()
ic, _ = PG.check_template({"type": "item_card", "caption": "Ferrari F40", "rank": 7, "at_word": "Ferrari"}, S.get("insolite"), 10.0,
                          note7)
t_ic = TS.place({"start": 10.0, "end": 16.0, "kind": "image", "template": ic}, SAY7)[0] if ic else None
ok(ic is not None and "at_word" not in ic and t_ic == 10.0 and any("item_card" in m and "Ferrari" in m for m in msgs),
   f"Top List's item_card with the planner's at_word 'Ferrari': it IS the shot - the at_word is left out (and said), the card comes "
   f"on with its cut, never 0.8 s into it ({ic}; {t_ic}; {msgs[-1:]})")
got = {}
for sid_, tpl in (("insolite", {"type": "teaser_strip", "imgs": "items", "at_word": "Ferrari"}),
                  ("gamehype", {"type": "gh_pip", "label": "TRAILER", "at_word": "trailer"}),
                  ("gta_countdown", {"type": "gta_countdown_entry", "n": 5, "title": "VICE CITY", "at_word": "Vice"})):
    r_, _ = PG.check_template(json.loads(json.dumps(tpl)), S.get(sid_), 10.0, note7, None, UT)
    got[tpl["type"]] = None if r_ is None else r_.get("at_word", "-")
ok(got == {"teaser_strip": "-", "gh_pip": "-", "gta_countdown_entry": "-"},
   f"  the teaser strip, Game Hype's picture-in-picture and a GTA countdown entry the same ({got})")
M.zzr_deck_plan, M.zzr_stat = zzr_deck_plan, zzr_stat              # (a member's own templates, as user_styles registers them)
try:
    zst = {"id": "zzr", "user": True, "plan": {}, "planner": "zzr_deck_plan / zzr_stat"}
    own, _ = PG.check_template({"type": "zzr_deck_plan", "headline_text": "DECK 18", "at_word": "eighteen"}, zst, 10.0, note7, None,
                               {"zzr_deck_plan", "zzr_stat"})
    ok((own or {}).get("at_word") == "eighteen",
       f"  a member's own template whose name only looks like one ('deck') keeps its at_word - its plan's word wins (2026-11-10) ({own})")
    SAYA = W(("In", 20.0), ("the", 20.3), ("end", 20.6), ("the", 21.4), ("team", 21.8), ("moved", 22.3), ("to", 22.8),
             ("Austin", 23.15), ("Texas", 23.7), ("for", 24.4), ("good", 24.8), ("now", 25.6))
    res = {}
    for how in ("cut", 0.4, "word"):
        st_l = {**zst, "plan": {"lands": {"zzr_stat": how}}}
        tpl_l = {"type": "zzr_stat", "text": "AUSTIN", "at_word": "Austin", **({"on_cut": True} if how == "word" else {})}
        tp_l, _ = PG.check_template(tpl_l, st_l, 20.0, note7, None, {"zzr_stat"})   # ("word": the planner marked it on_cut)
        res[how] = (sorted(k for k in (tp_l or {}) if k in ("at_word", "on_cut")),
                    TS.place({"start": 20.0, "end": 27.0, "kind": "video", "template": tp_l}, SAYA, footage=True,
                             lands=st_l["plan"]["lands"])[0] if tp_l else None)
    ok(res == {"cut": ([], 20.0), 0.4: ([], 20.4), "word": (["at_word"], 22.9)},
       f"  a reaped style's \"lands\" \"cut\" / 0.4 s keeps its measured timing (the at_word left out: 20.00 / 20.40, not 22.90 on "
       f"'Austin'); \"word\" keeps the at_word and drops a planner's on_cut ({res})")
    hand, _ = PG.check_template({"type": "zzr_stat", "text": "AUSTIN", "at_word": "Austin"}, {**zst, "plan": {"lands": "cut"}}, 20.0,
                                note7, None, {"zzr_stat"}, hand_ok=True)
    M.zzr_click = lambda ctx, t0, dur, at_word="", text="": None   # (one that takes at_word itself: GTA's click lands on it)
    click, _ = PG.check_template({"type": "zzr_click", "text": "LIKE", "at_word": "like"}, {**zst, "plan": {"lands": "cut"}}, 20.0,
                                 note7, None, {"zzr_click"})
    ok((hand or {}).get("at_word") == "Austin" and (click or {}).get("at_word") == "like",
       f"  a hand edit's at_word stays (the render's rule: a shot's own at_word wins), and so does one a template takes itself "
       f"({hand}; {click})")
finally:
    del M.zzr_deck_plan, M.zzr_stat
    M.__dict__.pop("zzr_click", None)

print("a late card shot: never across a list entry / a chapter, never past the next sentence or the style's longest shot:")
IMG = lambda i: {"platform": "web-image", "file": f"media/shot_{i}.jpg", "kind": "image"}
NONE = {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0}
FB = lambda text, aw: {"type": "fact_box", "text": text, "at_word": aw}


def cards(shots, words, reg, sid, T, plan=None):
    """the graphics merge's late-card step on a copy -> ({id: start}, its lines)"""
    order, out = json.loads(json.dumps(shots)), []
    PA._card_words(order, words, reg, None, S.get(sid), T, plan or {}, out.append)
    return {s_["id"]: s_["start"] for s_ in order}, out


TL = W(("Number", 24.48), ("six.", 24.9), ("At", 25.6), ("number", 25.8), ("six,", 26.1), ("we", 26.4), ("have", 26.6), ("the", 26.8),
       ("Lamborghini", 27.0), ("Miura.", 27.6), ("It", 28.6), ("was", 28.9), ("fast.", 29.2))
a3, l3 = cards([{"id": 1, "start": 21.5, "kind": "image", "entry": "Ferrari Testarossa"},
                {"id": 2, "start": 24.48, "kind": "image", "entry": "Lamborghini Miura", "template": FB("LAMBORGHINI MIURA", "Miura")},
                {"id": 3, "start": 30.0, "kind": "image", "entry": "Lamborghini Miura"}], TL, {"1": IMG(1), "2": NONE, "3": IMG(3)},
               "insolite", 31.0, {"list": [{"t": 24.48, "name": "Lamborghini Miura"}]})
ok(a3[2] == 24.48 and any("shot 2 " in x and "entry" in x for x in l3),
   f"Top List: entry 6's card ('Miura' 3.1 s in) stays on its cut - entry 7's Ferrari never runs over 'Number six.' ({a3}; {l3[:1]})")
SW = W(("This", 23.0), ("car", 23.3), ("was", 23.6), ("fast.", 23.9), ("Its", 24.6), ("engine", 24.9), ("was", 25.3), ("a", 25.5),
       ("V12", 25.7), ("from", 26.3), ("Bologna.", 26.6))
b3, lb = cards([{"id": 11, "start": 21.5, "kind": "image"}, {"id": 12, "start": 23.0, "kind": "image", "template": FB("V12 ENGINE", "V12")},
                {"id": 13, "start": 28.0, "kind": "image"}], SW, {"11": IMG(11), "12": NONE, "13": IMG(13)}, "insolite", 29.0)
ok(b3[12] == 24.6 and any("sentence" in x for x in lb),
   f"  one entry: it starts with the sentence its word is in ('Its engine...' at 24.60 s), never later - not 25.30 s ({b3}; {lb[:1]})")
SM = W(("Its", 23.0), ("engine", 23.4), ("was", 23.9), ("built", 24.4), ("by", 24.9), ("hand", 25.3), ("in", 25.7), ("Sant'Agata", 26.0),
       ("Bolognese", 26.5), ("Italy", 27.3))
c3, lc = cards([{"id": 21, "start": 20.0, "kind": "image"},
                {"id": 22, "start": 23.0, "kind": "image", "template": FB("SANT'AGATA BOLOGNESE", "Bolognese")},
                {"id": 23, "start": 29.0, "kind": "image"}], SM, {"21": IMG(21), "22": NONE, "23": IMG(23)}, "insolite", 30.0)
ok(c3[22] == 24.0 and any("longest shot" in x for x in lc),
   f"  the shot before never runs longer than the style's longest shot (Top List: 4 s - 24.00, not 26.10) ({c3}; {lc[:1]})")
d3, ld = cards([{"id": 31, "start": 20.0, "kind": "image"},
                {"id": 32, "start": 23.0, "kind": "image", "template": {"type": "zzr_chapter_card", "title": "SANT'AGATA",
                                                                         "at_word": "Bolognese"}},
                {"id": 33, "start": 29.0, "kind": "image"}], SM, {"31": IMG(31), "32": NONE, "33": IMG(33)}, "insolite", 30.0)
ok(d3[32] == 23.0 and any("shot 32 " in x and "chapter" in x for x in ld),
   f"  a chapter card stays on its cut: the chapter before never runs into it ({d3}; {ld[:1]})")
e3, le = cards([{"id": 41, "start": 20.0, "kind": "image"},
                {"id": 42, "start": 24.0, "start_was": 3.0, "kind": "image", "template": FB("SANT'AGATA BOLOGNESE", "Bolognese")},
                {"id": 43, "start": 29.0, "kind": "image"}], SM, {"41": IMG(41), "42": NONE, "43": IMG(43)}, "insolite", 30.0)
ok(e3[42] == 24.0, f"  a \"start_was\" that is not between the shot before's start and its own (a re-timed voice-over) is never "
                   f"its cut: it stays ({e3})")

print("the render times the card shots again from the final footage, right before it slices (graphics-merge ran while it downloaded):")
from studio import slice as SL                                      # noqa: E402
SLC = "_tplsync_slice"
SD = os.path.join(ROOT, "projects", SLC)
try:
    os.chdir(ROOT)                                                  # (studio.slice reads projects/<slug> from here)
    shutil.rmtree(SD, ignore_errors=True)
    os.makedirs(os.path.join(SD, "media"))
    ff("-f", "lavfi", "-t", "10", "-i", "testsrc2=s=320x180:r=30", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
       os.path.join(SD, "media", "shot_53.mp4"))
    ff("-f", "lavfi", "-t", "260", "-i", "anullsrc=r=8000:cl=mono", os.path.join(SD, "voice.wav"))   # (as long as its words: a 3 s voice
    #                                                     for 259 s of words is refused by studio.slice since 2026-11-16, bug mwj48xrg)
    json.dump({"duration": 259.0, "audio": os.path.join(SD, "voice.wav"), "words": FR + W(("fin", 258.0))},
              open(os.path.join(SD, "words.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump({"style": "navalpower", "shots": [
        {"id": 53, "start": 246.0, "kind": "video", "queries": ["q"], "must_show": "x", "overlays": []},
        {"id": 54, "start": 249.1, "kind": "video", "queries": ["q"], "must_show": "x", "overlays": [],
         "template": {"type": "type_statement", "text": "LA TÊTE", "at_word": "tête"}},
        {"id": 55, "start": 256.6, "kind": "video", "queries": ["q"], "must_show": "x", "overlays": []}]},
        open(os.path.join(SD, "plan.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)   # (as graphics-merge left it: no
    json.dump({"53": {"platform": "youtube", "file": "media/shot_53.mp4", "kind": "video", "from": 0, "to": 10},   # row for 54 then)
               "54": {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0}},          # the fetch's end: nothing found
              open(os.path.join(SD, "sources.json"), "w", encoding="utf-8"))
    starts = lambda p: {s_["id"]: s_["start"] for s_ in json.load(open(os.path.join(p, "plan.json"), encoding="utf-8"))["shots"]}
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        SL.slice_project(SLC, 1, [0.0, 259.4])                      # explicit cuts (the assembly line's parts): never moved
    s1 = starts(SD)
    with contextlib.redirect_stdout(out):
        SL.slice_project(SLC, 1)                                    # a fresh split: render_parts, Fast export, the page's build
    s2, p1, log_s = starts(SD), starts(SD + "_p1"), out.getvalue()
    ok(s1[54] == 249.1 and s2[54] == 252.6 and p1[54] == 252.6 and "[slice] shot 54 (a card): starts at 252.60" in log_s,
       f"a shot whose search ended in 'nothing found' after graphics-merge: the slice starts it 0.4 s before 'tête' (252.60) in plan.json "
       f"and its part, and says so; explicit cuts (the assembly line's parts) never move it ({s1[54]} -> {s2[54]}, part {p1[54]}; "
       + next((x for x in log_s.splitlines() if "shot 54" in x), "(no line)") + ")")
except Exception as e:                                              # noqa: BLE001
    ok(False, f"the slice's card timing: {type(e).__name__}: {e}")
finally:
    os.chdir(ROOT)
    if os.path.isdir(SD + "_p1"):
        with contextlib.suppress(Exception):
            SL._remove_part(os.path.join("projects", SLC + "_p1"))
    shutil.rmtree(SD, ignore_errors=True)

# 2026-11-15 review (group 2): the sound brief is made "as soon as the timing is final" - before render_parts' slice, which moved the
# card only then: its template's sound stayed on the old cut, 3.5 s before the card came on screen
print("the sound brief, made before the render, times the card shots from the final footage first (its moments are the render's):")
from studio import sounddesign as SDN                               # noqa: E402
SBS = "_tplsync_brief"
SBD = os.path.join(ROOT, "projects", SBS)
try:
    os.chdir(ROOT)
    shutil.rmtree(SBD, ignore_errors=True)
    os.makedirs(os.path.join(SBD, "media"))
    ff("-f", "lavfi", "-t", "10", "-i", "testsrc2=s=320x180:r=30", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
       os.path.join(SBD, "media", "shot_53.mp4"))
    json.dump({"duration": 259.0, "words": FR + W(("fin", 258.0))}, open(os.path.join(SBD, "words.json"), "w", encoding="utf-8"),
              ensure_ascii=False)
    BPLAN = {"style": "navalpower", "shots": [
        {"id": 53, "start": 246.0, "kind": "video", "queries": ["q"], "must_show": "x", "overlays": []},
        {"id": 54, "start": 249.1, "kind": "video", "queries": ["q"], "must_show": "x", "overlays": [],
         "template": {"type": "type_statement", "text": "LA TÊTE", "at_word": "tête"}},
        {"id": 55, "start": 256.6, "kind": "video", "queries": ["q"], "must_show": "x", "overlays": []}]}
    json.dump({"53": {"platform": "youtube", "file": "media/shot_53.mp4", "kind": "video", "from": 0, "to": 10},
               "54": {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0}},
              open(os.path.join(SBD, "sources.json"), "w", encoding="utf-8"))
    bstart = lambda: {s_["id"]: s_["start"] for s_ in json.load(open(os.path.join(SBD, "plan.json"), encoding="utf-8"))["shots"]}
    blogs = []
    for asm in (False, True):                                       # (the assembly line's parts keep their cuts: never moved there)
        json.dump(BPLAN, open(os.path.join(SBD, "plan.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        if asm:
            os.makedirs(os.path.join(SBD, "assembly"), exist_ok=True)
            json.dump({"parts": {}}, open(os.path.join(SBD, "assembly", "state.json"), "w", encoding="utf-8"))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            SDN.brief(SBS, quiet=True)
        btxt = open(os.path.join(SBD, "sound", "brief.md"), encoding="utf-8").read()
        blogs.append((bstart()[54], "[sound] shot 54 (a card): starts at 252.60" in out.getvalue(),
                      bool(re.search(r"252\.75s?\b[^\n]*type_statement", btxt)), bool(re.search(r"249\.25s?\b[^\n]*type_statement", btxt))))
    ok(blogs[0] == (252.6, True, True, False) and blogs[1][:2] == (249.1, False),
       f"a brief before the render starts the 'nothing found' card 0.4 s before 'tête' in plan.json first (and says so): its template's "
       f"moment is 252.75 s, where the render puts it - on the assembly line (explicit cuts) nothing moves ({blogs})")
except Exception as e:                                              # noqa: BLE001
    ok(False, f"the sound brief's card timing: {type(e).__name__}: {e}")
finally:
    os.chdir(ROOT)
    shutil.rmtree(SBD, ignore_errors=True)

print("a re-timed voice-over (studio.retime) moves a card's own cut (start_was) with its start:")
import types                                                        # noqa: E402
from studio import retime as RT                                     # noqa: E402
RTS = "_tplsync_retime"
RD = os.path.join(ROOT, "projects", RTS)
old_tr = sys.modules.get("studio.transcribe")
try:
    shutil.rmtree(RD, ignore_errors=True)
    os.makedirs(RD)
    OLDW = W(*[(w, 1.0 + 0.5 * i) for i, w in enumerate("the ship sails at dawn and the crew waits for the signal from the "
                                                         "harbour master before the long voyage north begins today".split())])
    NEWW = [{**w, "s": round(w["s"] + 2.0, 2), "e": round(w["e"] + 2.0, 2)} for w in OLDW]
    json.dump({"duration": 14.0, "words": OLDW}, open(os.path.join(RD, "words.json"), "w", encoding="utf-8"))
    json.dump({"shots": [{"id": 1, "start": 1.0, "kind": "video"}, {"id": 2, "start": 7.0, "start_was": 5.0, "kind": "card"},
                         {"id": 3, "start": 10.0, "kind": "video"}]}, open(os.path.join(RD, "plan.json"), "w", encoding="utf-8"))
    open(os.path.join(RD, "voice.mp3"), "wb").close()
    take = os.path.join(RD, "new_take.mp3")
    open(take, "wb").close()
    fake = types.ModuleType("studio.transcribe")                   # (no WhisperX here: the new take's words, written as it does)
    fake.transcribe = lambda audio, slug: json.dump({"duration": 16.0, "words": NEWW},
                                                    open(os.path.join("projects", slug, "words.json"), "w", encoding="utf-8"))
    sys.modules["studio.transcribe"] = fake
    os.chdir(ROOT)
    with contextlib.redirect_stdout(io.StringIO()):
        RT.retime(RTS, take)
    rp = {s_["id"]: s_ for s_ in json.load(open(os.path.join(RD, "plan.json"), encoding="utf-8"))["shots"]}
    ok(rp[2]["start"] == 9.0 and rp[2].get("start_was") == 7.0,
       f"the card's start and its own cut both follow the new take (+2 s: 9.0 / 7.0) - a stale cut put it back seconds off ({rp[2]})")
except Exception as e:                                              # noqa: BLE001
    ok(False, f"the re-time: {type(e).__name__}: {e}")
finally:
    if old_tr is None:
        sys.modules.pop("studio.transcribe", None)
    else:
        sys.modules["studio.transcribe"] = old_tr
    os.chdir(ROOT)
    shutil.rmtree(RD, ignore_errors=True)

print("a late card never leaves its overlays, or a number it shows, behind its new start:")
DW = W(("Elon", 5.5), ("said", 5.9), ("it", 6.2), ("took", 6.5), ("thirty", 7.0), ("years", 7.4), ("and", 7.9), ("then", 8.2),
       ("demolish", 8.6), ("it", 9.1), ("in", 9.4), ("a", 9.6), ("day", 9.8), ("with", 10.4), ("the", 10.6), ("wall", 11.0), ("down", 11.5),
       ("next", 14.2))
ST6 = {"type": "type_statement", "text": "DEMOLISHED", "at_word": "demolish"}
LT6 = lambda aw: {"type": "lower_third", "at": 0.5, "at_word": aw, "kicker": "THE WALL", "text": "Down in a day", "dur": 1.1}


def card6(tpl, ovs):
    return cards([{"id": 1, "start": 0.0, "kind": "image"}, {"id": 2, "start": 5.0, "kind": "card", "template": tpl, "overlays": ovs},
                  {"id": 3, "start": 14.0, "kind": "image"}], DW, {"1": IMG(1), "3": IMG(3)}, "deepdive", 16.0)


g0, _ = card6(ST6, [])
g1, l61 = card6(ST6, [LT6("Elon")])
g2, _ = card6(ST6, [LT6("wall")])
g3, _ = card6(ST6, [{"type": "stat", "value": 30, "at": 2.3, "at_word": "day", "label": "YEARS", "dur": 0.9}])
g4, _ = card6({**ST6, "value": 30}, [])
ok(g0[2] == 8.2 and g1[2] == 5.0 and any("lower_third" in x and "Elon" in x for x in l61) and g2[2] == 8.2,
   f"a lower third on 'Elon' (0.5 s after the cut) keeps the card on its cut, and says why; one on a word after the card's own "
   f"word lets it move (8.20) ({g0[2]}, {g1[2]}, {g2[2]}; {l61[:1]})")
ok(g3[2] == 7.0 and g4[2] == 7.0,
   f"  a stat overlay's / the template's own number ('thirty', 7.0 s) stays inside the shot: the card starts on it, not at 8.20 "
   f"({g3[2]}, {g4[2]})")
sh6 = [{"id": 1, "start": 0.0, "kind": "image", "overlays": []},
       {"id": 2, "start": 5.0, "kind": "card", "queries": ["q"], "must_show": "x", "overlays": []},
       {"id": 3, "start": 14.0, "kind": "image", "overlays": []}]
gm6 = {"shots": {"1": [0.0, 5.0], "2": [5.0, 14.0], "3": [14.0, 16.4]}, "parts": [{"k": 1, "ids": [1, 2, 3]}]}
row6 = {1: [{"id": 2, "template": {"type": "type_statement", "text": "DEMOLISHED", "value": 30, "at_word": "demolish"},
             "overlays": [{"type": "stat", "value": 30, "at": 4.8, "at_word": "day", "label": "YEARS", "dur": 0.9},
                          {"type": "lower_third", "at": 6.0, "at_word": "wall", "kicker": "THE WALL", "text": "Down in a day",
                           "dur": 1.1}]}]}
p6 = {"style": "deepdive", "shots": json.loads(json.dumps(sh6))}
seen6 = []
for _ in range(2):                                                  # graphics-merge, then graphics-merge again on the same rows
    PA._gapply(p6, gm6, {1: json.loads(json.dumps(row6[1]))}, S.get("deepdive"), set(), DW, 16.0, reg={"1": IMG(1), "3": IMG(3)})
    c6 = next(s_ for s_ in p6["shots"] if s_["id"] == 2)
    seen6.append((c6["start"], len(c6.get("overlays") or []), (c6.get("template") or {}).get("value")))
ok(seen6 == [(7.0, 2, 30), (7.0, 2, 30)],
   f"  graphics-merge again on the same rows keeps the stat overlay and the template - their number is still said in the shot "
   f"({seen6})")

print("a list template's heading (title / term) competes with its items - it comes on with whichever is said first:")
SB = W(("Top", 50.4), ("speed", 50.7), ("is", 51.2), ("where", 51.6), ("it", 52.0), ("gets", 52.3), ("wild", 52.7), ("the", 53.6),
       ("Bugatti", 54.0), ("hits", 54.5), ("490", 55.0), ("and", 55.6), ("the", 55.9), ("Koenigsegg", 56.2), ("480", 56.9))
FD = W(("The", 50.0), ("bypass", 50.8), ("ratio", 51.2), ("tells", 51.6), ("you", 52.0), ("how", 52.3), ("much", 52.6), ("of", 53.0),
       ("the", 53.2), ("flow", 53.5), ("is", 54.0), ("pushed", 54.4), ("around", 56.0), ("the", 56.4), ("engine", 56.6))
GB = W(("The", 80.0), ("map", 80.5), ("size", 80.8), ("is", 81.2), ("huge", 81.6), ("Los", 82.66), ("Santos", 83.0), ("was", 83.5),
       ("81", 84.0), ("but", 84.6), ("Leonida", 85.0), ("is", 85.6), ("bigger", 86.0))
S50, S80 = {"start": 50.0, "end": 58.0, "kind": "video"}, {"start": 80.0, "end": 88.0, "kind": "video"}
hd = (at({"type": "spec_bars", "title": "TOP SPEED", "rows": [["BUGATTI", 490], ["KOENIGSEGG", 480]]}, SB, S50)[0],
      at({"type": "ft_define", "term": "BYPASS RATIO", "lines": ["GOES AROUND THE CORE", "NOT THROUGH IT"]}, FD, S50)[0],
      at({"type": "gh_bars", "title": "MAP SIZE", "rows": [["LOS SANTOS", 81], ["LEONIDA", 150]]}, GB, S80)[0])
ok(hd == (50.0, 50.0, 80.0), f"TOP SPEED / Flight Test's BYPASS RATIO term / Game Hype's MAP SIZE said right after the cut: on the cut, "
                             f"never on their first item seconds later (53.75 / 55.75 / 82.41) ({hd})")
h4 = at({"type": "zzr_stack", "title": "SIX PATTES", "lines": ["TÊTE", "THORAX"]}, FR, S46)[0]
ok(h4 == 252.75, f"  a heading said after the first item: on that item ('tête', 252.75) ({h4})")

print("each line of a list on its own word - never on a word the line before shares with it:")
BH = W(("A", 100.0), ("black", 100.3), ("hole", 100.6), ("swallows", 101.0), ("everything,", 101.6), ("a", 104.9), ("white", 105.2),
       ("hole", 105.6), ("would", 106.0), ("spit", 106.4), ("everything", 106.8), ("out,", 107.4), ("and", 108.0), ("a", 108.3),
       ("wormhole", 108.8), ("bends", 109.4), ("space.", 109.9))
TX = W(("Income", 30.0), ("tax", 30.4), ("hits", 30.8), ("wages,", 31.1), ("sales", 33.0), ("tax", 33.4), ("hits", 33.8),
       ("shopping", 34.1), ("and", 35.0), ("property", 35.4), ("tax", 35.9), ("hits", 36.2), ("homes.", 36.5))
HL = W(("A", 60.0), ("black", 60.3), ("hole", 60.6), ("is", 61.0), ("dense", 61.4), ("and", 62.0), ("every", 62.4), ("hole", 63.0),
       ("in", 63.4), ("space", 63.6), ("is", 64.0), ("dark.", 64.3))
tb = TS.line_times({"items": [["Black hole", "eats light"], ["White hole", "spits it out"], ["Wormhole", "a shortcut"]]}, BH, 100.0,
                   11.0, "items", lang="en")
tt = TS.line_times({"lines": ["INCOME TAX", "SALES TAX", "PROPERTY TAX"]}, TX, 30.0, 8.0, "lines", lang="en")
th = TS.line_times({"lines": ["BLACK HOLE", "HOLE"]}, HL, 60.0, 6.0, "lines", lang="en")
ok(tb == ([100.05, 104.95, 108.55], []) and tt == ([30.0, 32.75, 35.15], []),
   f"gh_spot BLACK HOLE / WHITE HOLE / WORMHOLE and red_label INCOME / SALES / PROPERTY TAX: each line on its own word, never on the "
   f"'hole' / 'tax' of the line before ({tb}, {tt})")
ok(th == ([60.05, 62.75], []), f"  a line with no word of its own: past the words the line before was said with ({th})")


# 2026-11-15 review (R4, group 2): neither planner prompt showed a style's measured "lands", so TPL_WORD's at_word / on_cut undid them
# (only the plan's checks put them back), and an at_word moved a style's base footage template into its shot; a member's own list
# template never learned how to show each line on its word
def zzt_title(ctx, t0, dur, text=""):
    """a reaped style's title"""
    ctx.clip(f"<b>{text}</b>", t0, dur, 10)


def zzt_stamp(ctx, t0, dur, text=""):
    """a reaped style's stamp"""
    ctx.clip(f"<i>{text}</i>", t0, dur, 10)


def zzt_chapter(ctx, t0, dur, title=""):
    """a reaped style's chapter opener"""
    ctx.clip(f"<h1>{title}</h1>", t0, dur, 10)


def zzt_shot(ctx, t0, dur, bg=None, trans="cut", tv=True, credit=""):
    """a footage / photo shot full frame: the style's old-TV frame"""
    ctx.clip('<div class="tv"></div>', t0, dur, 9)


def zzt_stack(ctx, t0, dur, lines):
    """a reaped style's stack: its lines one after another, at its own pace"""
    eid = ctx.clip("".join(f'<b class="zzs{k}">{x}</b>' for k, x in enumerate(lines)), t0, dur, 12)
    for k in range(len(lines)):
        ctx.js.append(f'tl.fromTo("#{eid} .zzs{k}",{{opacity:0}},{{opacity:1,duration:0.2}},{t0 + 0.3 * k:.3f});')


ZT = {"id": "zzt", "name": "ZZT", "niche": "test", "user": True, "theme": "documentary", "shot_len": "4-8",
      "plan": {"lands": {"title": "word", "stamp": "cut", "chapter": 0.4}},
      "planner": ('STYLE: ZZT\n- On EVERY footage / photo shot: {"type":"zzt_shot","trans":"dissolve"}\n'
                  '- Headline words: {"type":"zzt_title","text":"<3 WORDS>"}\n- A rubber mark: {"type":"zzt_stamp","text":"<1 WORD>"}\n'
                  '- A part opener: {"type":"zzt_chapter","title":"<2 WORDS>"}\n- Bullet lines: {"type":"zzt_stack","lines":["<A>","<B>"]}\n')}
ZTN = ("zzt_title", "zzt_stamp", "zzt_chapter", "zzt_shot", "zzt_stack")
print("the planners see the style's own timing - its \"lands\" and its own footage shot - and the at_word rule defers to it:")
S_GET, PREP = S.get, os.path.join(ROOT, "projects", "_tplsync_prep")
for n_ in ZTN:
    setattr(M, n_, globals()[n_])
try:
    S.get = lambda sid, _g=S_GET: ZT if sid == "zzt" else _g(sid)
    WANT_T = ('zzt_stamp on the cut - no "at_word"', 'zzt_chapter 0.4 s after the cut - no "at_word", no "on_cut"',
              'zzt_title on its word - an "at_word", never "on_cut"', 'zzt_shot (its own footage shot) on the cut - no "at_word"')
    blk = PA._style_block(ZT, "x", 1, 1)
    ok("STYLE TIMING" in blk and all(w_ in blk for w_ in WANT_T) and "STYLE TIMING" in PA.TPL_WORD,
       f"the graphics agents' / the counter mapping's STYLE block names each template's measured timing and its own footage shot, and "
       f"the at_word rule says that line wins ({[w_ for w_ in WANT_T if w_ not in blk]}; "
       f"{next((x for x in blk.split(chr(10)) if 'STYLE TIMING' in x), '(no line)')[:160]})")
    shutil.rmtree(PREP, ignore_errors=True)
    os.makedirs(PREP)
    json.dump({"duration": 20.5, "words": W(*[(w_, 0.5 * i) for i, w_ in enumerate(
        ("The mine sits high in the mountains and last year it made more money than any other mine in the world. " * 2).split())])},
        open(os.path.join(PREP, "words.json"), "w", encoding="utf-8"))
    os.chdir(ROOT)
    gp_t = PG.prepare("_tplsync_prep", "zzt", "the mine", log=lambda *a: None)["prompt"]
    ok("STYLE TIMING" in gp_t and all(w_ in gp_t for w_ in WANT_T) and 'Every template has "at_word"' in gp_t,
       f"  Gemini's prompt too (the plan of every Autopilot video, and the planner agents' brief): the at_word rule and the style's timing "
       f"({[w_ for w_ in WANT_T if w_ not in gp_t]}; at_word rule {'in' if 'Every template has' in gp_t else 'NOT in'} it)")
    msgs.clear()
    bs_, _ = PG.check_template({"type": "zzt_shot", "trans": "dissolve", "at_word": "Austin"}, ZT, 20.0, note7, None, set(ZTN))
    t_bs = TS.place({"start": 20.0, "end": 27.0, "kind": "video", "template": bs_}, SAYA, footage=True,
                    lands=ZT["plan"]["lands"])[0] if bs_ else None
    bw_, _ = PG.check_template({"type": "zzt_shot", "trans": "dissolve", "at_word": "Austin"}, {**ZT, "plan": {"lands": {"shot": "word"}}},
                               20.0, note7, None, set(ZTN))
    ok(bs_ is not None and "at_word" not in bs_ and t_bs == 20.0 and any("zzt_shot" in m and "footage shot" in m for m in msgs)
       and (bw_ or {}).get("at_word") == "Austin",
       f"the style's base footage template with a planner's at_word: left out (and said) - it comes on with its cut, never on "
       f"'Austin' mid-shot; one the style lands on its word keeps it ({bs_}, {t_bs}; {bw_}; {msgs[-1:]})")
    say_t, got_t = [], {}
    for typ, extra in (("zzt_title", {"text": "AUSTIN TEXAS", "at_word": "Austin", "on_cut": True}),
                       ("zzt_stamp", {"text": "MOVED", "at_word": "moved"}), ("zzt_chapter", {"title": "THE MOVE", "on_cut": True})):
        s_t = {"id": 1, "start": 20.0, "kind": "video", "overlays": []}
        PA._gfx_row(s_t, {"template": {"type": typ, **extra}}, ZT, set(ZTN), None, SAYA, 27.0, say_t.append)
        got_t[typ] = TS.place({**s_t, "end": 27.0}, SAYA, footage=True, lands=ZT["plan"]["lands"])[0] if s_t.get("template") else None
    ok(got_t == {"zzt_title": 22.9, "zzt_stamp": 20.0, "zzt_chapter": 20.4},
       f"  the graphics merge: a title the style lands on its word keeps its word (its planner's on_cut out), its stamp stays on the cut "
       f"(the at_word out), its chapter 0.4 s after it (the on_cut out) - the reaped channel's measured timing ({got_t})")
except Exception as e:                                              # noqa: BLE001
    ok(False, f"the style's timing in the prompts: {type(e).__name__}: {e}")
finally:
    S.get = S_GET
    os.chdir(ROOT)
    shutil.rmtree(PREP, ignore_errors=True)

print("a member's own list template that cannot show each line on its word: the check and the build log say how (times + line_times):")
lh = getattr(TS, "list_hint", None)
mk = lambda ctx, t0, dur, items, times=None: None                  # noqa: E731
mk.line_times = True
hints = {n_: (lh(f_) if lh else None) for n_, f_ in (("zzt_stack", zzt_stack), ("zz_member_list", zz_member_list), ("marked", mk),
                                                     ("red_label", M.red_label), ("zzt_title", zzt_title))}
ok(lh is not None and "times=None" in (hints["zzt_stack"] or "") and "zzt_stack.line_times = True" in (hints["zzt_stack"] or "")
   and "zz_member_list.line_times = True" in (hints["zz_member_list"] or "") and "times=None" not in (hints["zz_member_list"] or "")
   and not hints["marked"] and not hints["red_label"] and not hints["zzt_title"],
   f"list_hint: a stack that takes no `times` - take times=None, line k at times[k], set line_times; one with a `times` of its own - "
   f"mark it when they are the video's clock; one marked, one the tool ships, one with no list: nothing ({hints})")
TMPH = os.path.join(ROOT, "projects", "_tplsync_hint")
try:
    from PIL import Image
    from studio import hf_build
    shutil.rmtree(TMPH, ignore_errors=True)
    os.makedirs(os.path.join(TMPH, "media"))
    ff("-f", "lavfi", "-t", "9", "-i", "anullsrc=r=48000:cl=mono", os.path.join(TMPH, "voice.wav"))
    Image.new("RGB", (640, 360), (40, 60, 90)).save(os.path.join(TMPH, "media", "shot_1.jpg"))
    json.dump({"duration": 8.0, "audio": os.path.join(TMPH, "voice.wav"),
               "words": W(("Regardez", 0.2), ("le", 0.6), ("corps", 0.9), ("la", 1.6), ("tête", 2.0), ("le", 2.6), ("thorax", 3.0),
                          ("et", 3.6), ("l'abdomen", 4.0), ("puis", 5.0), ("six", 5.4), ("pattes", 5.8), ("voilà", 6.8))},
              open(os.path.join(TMPH, "words.json"), "w", encoding="utf-8"))
    json.dump({"subject": "les insectes", "motion": True, "theme": "deepdive", "style": "deepdive", "cuts_only": True, "burns": 0,
               "wipes": 0, "glitch": False, "icons": False, "captions": False,
               "shots": [{"id": 1, "start": 0.0, "kind": "image", "queries": ["insect"], "must_show": "x", "overlays": [],
                          "template": {"type": "zzt_stack", "lines": ["TÊTE", "THORAX", "ABDOMEN", "PATTES"]}}]},
              open(os.path.join(TMPH, "plan.json"), "w", encoding="utf-8"))
    json.dump({"1": {"platform": "web-image", "file": "media/shot_1.jpg", "kind": "image"}},
              open(os.path.join(TMPH, "sources.json"), "w", encoding="utf-8"))
    out = io.StringIO()
    os.chdir(ROOT)
    with contextlib.redirect_stdout(out):
        hf_build.build("_tplsync_hint")
    hl = next((x for x in out.getvalue().splitlines() if "shot 1: zzt_stack" in x and "own pace" in x), "")
    ok("1.75" in hl and "5.55" in hl and "zzt_stack.line_times = True" in hl,
       f"the build log: the stack keeps its own pace although its lines are said at their own moments - it names them and how its "
       f"theme.py follows them ({hl or '(no line)'})")
except Exception as e:                                              # noqa: BLE001
    ok(False, f"the list template's build-log line: {type(e).__name__}: {e}")
finally:
    os.chdir(ROOT)
    for n_ in ZTN:
        M.__dict__.pop(n_, None)
    shutil.rmtree(TMPH, ignore_errors=True)

# 2026-11-16 (R4's follow-up, the Video Reaper's check): list_hint's line was only in the build log, so a reaping Claude learned it
# after a member's video. `python -m app.reaper check <id>` now prints it for each of the style's list templates that cannot show
# each line on its word (a stack with no `times`, one whose own `times` is not marked) - a WARNING, never a refusal; none for one
# marked line_times, one with no list, or a NICHE MATCH copy of a list template the tool ships (list_panel: the renderer fills it)
print("app.reaper check names a reaped list template that cannot show each line on its word (tplsync.list_hint, 2026-11-16):")
MEMW = '''"""ZZ Warn List - a MADE-UP member style (tools/tplsync_selftest.py, in a temp folder only)."""
ID = "zzwarnlist"
THEME = {"accent": "#FFCC00", "hl_h": "100%", "css": ""}


def _m():
    from studio import motion as M
    return M


def zzwarnlist_stack(ctx, t0, dur, lines=()):
    """a stack: its lines one after another, at its own pace"""
    return None


def zzwarnlist_steps(ctx, t0, dur, items=(), times=None):
    """steps: its own times = seconds after its start"""
    return None


def zzwarnlist_marked(ctx, t0, dur, items=(), times=None):
    """drawn for the video's clock"""
    return None


zzwarnlist_marked.line_times = True


def zzwarnlist_title(ctx, t0, dur, text=""):
    """no list"""
    return None


def zzwarnlist_list_panel(ctx, t0, dur, kicker="", items=(), times=None):
    """catalog list_panel, in this style"""
    return _m().list_panel(ctx, t0, dur, kicker, items, times=times)


TEMPLATES = [zzwarnlist_stack, zzwarnlist_steps, zzwarnlist_marked, zzwarnlist_title, zzwarnlist_list_panel]
STYLE = {"name": "ZZ Warn List", "niche": "test", "tagline": "a test", "description": "a test", "templates": ["Stack"], "plan": {},
         "shot_len": "3-5", "planner": "x - zzwarnlist_stack, zzwarnlist_steps, zzwarnlist_marked, zzwarnlist_title, zzwarnlist_list_panel"}


def demo(hf):
    return None
'''
TMPW, SIDW, US_DIRW = tempfile.mkdtemp(prefix="tplsync_check_"), "zzwarnlist", US.DIR
try:
    from app import reaper as RP
    US.DIR = os.path.join(TMPW, "user_styles")                     # (a temp user_styles: the reaped style check reads)
    os.makedirs(os.path.join(US.DIR, SIDW))
    with open(os.path.join(US.DIR, SIDW, "theme.py"), "w", encoding="utf-8") as fh:
        fh.write(MEMW)
    with open(os.path.join(US.DIR, SIDW, "request.json"), "w", encoding="utf-8") as fh:
        json.dump({"id": SIDW, "name": "ZZ Warn List", "niche": "test", "notes": "", "files": [], "status": "running", "stage": "build",
                   "pct": 60, "detail": "", "created": 1.0}, fh)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            RP.main(["check", SIDW])
        except SystemExit:
            pass
    wl = {re.match(r"WARNING: (\w+)", x).group(1): x for x in out.getvalue().splitlines() if re.match(r"WARNING: \w", x)}
    ok(sorted(wl) == ["zzwarnlist_stack", "zzwarnlist_steps"] and "times=None" in wl["zzwarnlist_stack"]
       and "zzwarnlist_stack.line_times = True" in wl["zzwarnlist_stack"] and "times=None" not in wl["zzwarnlist_steps"]
       and "zzwarnlist_steps.line_times = True" in wl["zzwarnlist_steps"] and "precision protocol:" in out.getvalue(),
       f"`python -m app.reaper check <id>`: a WARNING line (list_hint's) for the stack with no `times` and the one whose own `times` "
       f"is not marked - none for the marked one, the title or a NICHE MATCH copy of list_panel ({sorted(wl)}; "
       f"{str(wl.get('zzwarnlist_stack'))[:150]})")
    ok(RP.check(US.read(SIDW), need_preview=False) == [], "  never a refusal: check() finds nothing (done never waits on a warning)")
    outd, dmsg = io.StringIO(), ""                                  # (2026-11-16, the review of fd9c5e9: show's printed flow ends with
    with contextlib.redirect_stdout(outd):                          # `done`, never `check`)
        try:
            RP.main(["done", SIDW])
        except SystemExit as e:
            dmsg = str(e.code)
    wd = sorted(re.match(r"WARNING: (\w+)", x).group(1) for x in outd.getvalue().splitlines() if re.match(r"WARNING: \w", x))
    ok(wd == ["zzwarnlist_stack", "zzwarnlist_steps"] and "not ready" in dmsg and "preview.mp4" in dmsg
       and US.read(SIDW)["status"] == "running",
       f"  `python -m app.reaper done <id>` prints the same WARNING lines - also when it refuses for its own reason (no preview "
       f"here), never for them ({wd}; {dmsg[:60]!r})")
    SKW = open(os.path.join(ROOT, ".claude", "skills", "video-reaper", "SKILL.md"), encoding="utf-8").read()
    B4 = SKW[SKW.find("\n4. **Build**"):SKW.find("\n5. **Preview")]
    ok(all(w in B4 for w in ("NAME_KEYS", "`lines` / `items` / `words` / `rows` / `points` / `pills`", "`times=None`", "line_times = True",
                             '"at_word": "<the word it shows>"', '"on_cut": true', ".pic_fill = {", '"media:<id>"',
                             "a list without its line times")),
       "the video-reaper skill's build step: the names the renderer reads (words, numbers, the list keys), a list's `times` + "
       "line_times, every planner example's at_word (on_cut for one that IS the shot), pic_fill instead of a \"media:<id>\" ask, and "
       "that check warns")
except Exception as e:                                              # noqa: BLE001
    ok(False, f"app.reaper check's list line: {type(e).__name__}: {e}")
finally:
    US.DIR = US_DIRW
    US._LOADED.pop(SIDW, None)
    sys.modules.pop(f"user_style_{SIDW}", None)
    shutil.rmtree(TMPW, ignore_errors=True)

# 2026-11-16 (the branch's final check): the build log's cut note named the style's BASE FOOTAGE template on every footage shot of
# 4 s or more - Apex Tier's apex_tier_clip, Footy Prime's fn_footage, a reaped <id>_shot: one line a shot buried the real notes, and
# its "an at_word in the plan puts it on its word" broke the rule the plan's checks and the STYLE TIMING line follow (the style's
# own footage shot stays on the cut, no at_word)
print("the build log never asks the style's own footage shot (its base footage template) for an at_word:")
TMPB = os.path.join(ROOT, "projects", "_tplsync_base")
M.zzt_shot = zzt_shot                                               # (the reaped style ZT of the STYLE TIMING checks above)
S.get = lambda sid, _g=S_GET: ZT if sid == "zzt" else _g(sid)
try:
    from studio import hf_build
    shutil.rmtree(TMPB, ignore_errors=True)
    os.makedirs(os.path.join(TMPB, "media"))
    ff("-f", "lavfi", "-t", "12", "-i", "anullsrc=r=48000:cl=mono", os.path.join(TMPB, "voice.wav"))
    for sid in (1, 2):
        ff("-f", "lavfi", "-t", "8", "-i", "testsrc2=s=320x180:r=30", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
           os.path.join(TMPB, "media", f"shot_{sid}.mp4"))
    json.dump({"duration": 11.6, "audio": os.path.join(TMPB, "voice.wav"),
               "words": W(("Grasberg", 0.2), ("sits", 0.8), ("high", 1.2), ("in", 1.6), ("the", 1.8), ("mountains", 2.0), ("and", 3.0),
                          ("last", 3.5), ("year", 3.9), ("it", 4.3), ("made", 4.6), ("money", 5.0), ("then", 6.4), ("the", 6.8),
                          ("army", 7.4), ("came", 8.0), ("to", 8.6), ("Indonesia", 9.0), ("itself", 9.8))},
              open(os.path.join(TMPB, "words.json"), "w", encoding="utf-8"))
    json.dump({str(i): {"platform": "youtube", "id": f"x{i}", "title": "t", "file": f"media/shot_{i}.mp4", "from": 0, "to": 8,
                        "kind": "video"} for i in (1, 2)}, open(os.path.join(TMPB, "sources.json"), "w", encoding="utf-8"))

    def base_log(sid_, base_, lands=None):
        """[shot 1's, shot 2's] "stays on the cut" line in the build log of two 6 s footage shots in style sid_: its base footage
        template, then a pill label whose words are never said ("" = none; hf/ is kept between builds: its clips normalised once)"""
        json.dump({"subject": "Grasberg mine", "motion": True, "theme": S.get(sid_)["theme"], "style": sid_, "cuts_only": True,
                   "burns": 0, "wipes": 0, "glitch": False, "icons": False, "captions": False, **({"lands": lands} if lands else {}),
                   "shots": [{"id": 1, "start": 0.0, "kind": "video", "queries": ["q"], "must_show": "x", "overlays": [],
                              "template": {"type": base_}},
                             {"id": 2, "start": 6.0, "kind": "video", "queries": ["q"], "must_show": "x", "overlays": [],
                              "template": {"type": "pill_label", "text": "COPPER GIANT"}}]},
                  open(os.path.join(TMPB, "plan.json"), "w", encoding="utf-8"))
        out = io.StringIO()
        os.chdir(ROOT)
        try:
            with contextlib.redirect_stdout(out):
                hf_build.build("_tplsync_base")
        finally:
            os.chdir(ROOT)
        lg = out.getvalue().splitlines()
        return [next((x for x in lg if re.search(rf"\[build\] shot {n}: \w+ stays on the cut", x)), "") for n in (1, 2)]
    got = {b_: base_log(s_, b_) for s_, b_ in (("apex_tier", "apex_tier_clip"), ("footy_prime", "fn_footage"), ("zzt", "zzt_shot"))}
    seen = {k: v[0] or v[1][:70] or "(no pill_label line)" for k, v in got.items()}
    ok(all(not a_ and "pill_label" in b_ and "copper" in b_ for a_, b_ in got.values()),
       f"two 6 s footage shots: Apex Tier's apex_tier_clip, Footy Prime's fn_footage and a reaped zzt_shot (each style's own footage "
       f"shot: on the cut, no at_word) get no \"stays on the cut\" line - a pill label whose words are never said still does ({seen})")
    lw = base_log("zzt", "zzt_shot", {"shot": "word"})
    ok("zzt_shot" in lw[0] and "at_word" in lw[0] and "pill_label" in lw[1],
       f"  one the style lands on its word (\"lands\" {{\"shot\": \"word\"}}: the plan's checks keep its at_word) still gets its line "
       f"({lw[0][:110] or '(no line)'})")
except Exception as e:                                              # noqa: BLE001
    ok(False, f"the base footage template's build-log line: {type(e).__name__}: {e}")
finally:
    S.get = S_GET
    os.chdir(ROOT)
    M.__dict__.pop("zzt_shot", None)
    shutil.rmtree(TMPB, ignore_errors=True)

# 2026-11-23 (bug mwq3d8sq, an 8-min War Tech video): its map ended on 'Bahrain' while JORDAN / QATAR / KUWAIT / UAE / OMAN were said
# over the next shot - the pins' "at" came after the map's shot ended, drawn after it was gone - and a FOUR JOBS list box stayed
# empty (its items were said after its dur); nothing in the build log said so
print("a map's pins and a list's items said after their shot's end stay on until the last one is seen, or are named (hf_build):")
from studio import gtakit as GK                                     # noqa: E402
from studio import geomap as GEO                                    # noqa: E402
TMPM = os.path.join(ROOT, "projects", "_tplsync_maplist")
GEO_RENDER = GEO.render
SH = [{"id": 1, "start": 0.0, "end": 4.0, "kind": "video"}, {"id": 2, "start": 4.0, "end": 9.0, "kind": "video"},
      {"id": 3, "start": 9.0, "end": 12.0, "kind": "video", "template": {"type": "wt_stat"}},
      {"id": 4, "start": 12.0, "end": 15.0, "kind": "video"}]
RG = {str(i): {"file": f"media/shot_{i}.mp4", "kind": "video"} for i in (1, 2, 3, 4)}
PINS = [[50.5, 26.0, "bh", "BAHRAIN", "", 0.3], [36.0, 31.0, "jo", "JORDAN", "", 3.0], [51.2, 25.3, "qa", "QATAR", "", 3.6],
        [47.9, 29.3, "kw", "KUWAIT", "", 4.2], [54.3, 24.4, "ae", "UAE", "", 4.9], [58.4, 23.6, "om", "OMAN", "", 5.7]]
r3 = lambda xs: [(a, round(b, 3)) for a, b in xs]                  # noqa: E731
try:
    hu = GK.hold_until(SH, 0, 7.95, RG, 1.25)
    ok(hu and hu.cuts == [4.0] and hu.ids == [2] and abs(hu.end - 7.95) < 1e-9 and abs(hu.foot - 2.75) < 1e-9,
       f"gtakit.hold_until: over the plain shot 2, out at 7.95 s - mid-shot, where its last item has been seen; its own shot's layers "
       f"to its cut ({hu!r})")
    hu = GK.hold_until(SH, 0, 11.0, RG, 1.25)
    ok(hu and hu.ids == [2] and abs(hu.end - 9.0) < 1e-9, f"  never over shot 3 (a template of its own): out at the cut into it ({hu!r})")
    ok(not GK.hold_until(SH, 0, 4.03, RG, 1.25) and not GK.hold_until(SH, 1, 11.0, RG, 4.0),
       "  falsy when its own shot reaches the moment, or the shot after it is no plain one")
    hu = GK.hold_until(SH, 0, 7.95, RG, 1.25, most=5.0)
    ok(hu and abs(hu.end - 6.25) < 1e-9, f"  fn.hold_max caps it (5 s from its start: {hu!r})")
    ok(r3(TS.items_at(M.wt_map, {"pins": PINS[:2]}, 1.25)) == [("BAHRAIN", 1.55), ("JORDAN", 4.25)]
       and r3(TS.items_at(M.dp_wire, {"lines": [["PEARL HARBOR", 0.4], ["NOT A DRILL", 1.9]]}, 10.0)) == [("PEARL HARBOR", 10.4),
                                                                                                         ("NOT A DRILL", 11.9)]
       and r3(TS.items_at(M.rm_chapter, {"lines": [["THE ATTACK", 0.5]], "words": [["DEC", 1.0]]}, 2.0)) == [("THE ATTACK", 2.5),
                                                                                                             ("DEC", 3.0)]
       and r3(TS.items_at(M.fn_letter, {"lines": [["Dear sir", 0.6]]}, 5.0)) == [("Dear sir", 5.6)],
       "tplsync.items_at: wt_map's pins, Dispatch's wire lines, Red Map's chapter lines / date words, Footy Narrative's letter "
       "lines (each on its own \"at\" after its start)")
    ok(TS.items_at(M.glass_stat, {"value": 5}, 1.0) == [] and TS.items_at(M.wt_map, {"pins": [[1, 2, "x"]]}, 0.0) == [],
       "  [] for a template that declares none, and for a pin it cannot read (never a failed build)")
    WMP = inspect.signature(M.wt_map).parameters
    ok(r3(TS.late(M.wt_map, {"pins": PINS}, WMP, [], 1.25, 2.8)) == [("JORDAN", 4.25), ("QATAR", 4.85), ("KUWAIT", 5.45),
                                                                    ("UAE", 6.15), ("OMAN", 6.95)]
       and TS.late(M.wt_map, {"pins": PINS[:1]}, WMP, [], 1.25, 2.8) == [],
       "tplsync.late: the 5 pins after the map's end (4.05 s) - none when every pin lands in time")
    from studio import hf_build as HB
    why = [HB._no_hold(SH, j, RG) for j in (2, 4, 1)]
    ok(why[0] == "shot 3 after it has a template of its own" and why[1].startswith("its page ends there") and "hold_max" in why[2],
       f"  the WARNING's reason: the shot the longest hold stops at, the page's end, a hold_max ({why})")
except Exception as e:                                              # noqa: BLE001
    ok(False, f"hold_until / items_at / late: {type(e).__name__}: {e}")


def _map_stub(key, names, center=None, span=None, tint="native", dim=0.30, w=1920, h=1080, others=None):
    """the map's layers without the 21600 px Blue Marble: a small dark base, an empty lit layer and the real projection"""
    from PIL import Image
    d = os.path.join(TMPM, "mapstub")
    os.makedirs(d, exist_ok=True)
    out = {k: os.path.join(d, f"{key}_{k}{x}") for k, x in (("base", ".jpg"), ("lit", ".png"), ("meta", ".json"))}
    Image.new("RGB", (192, 108), (4, 10, 24)).save(out["base"])
    Image.new("RGBA", (192, 108), (0, 0, 0, 0)).save(out["lit"])
    json.dump(dict(GEO.meta_for(center, span, w, h), names=names, center=list(center), span=span), open(out["meta"], "w"))
    return out


def _ml_clip(page, inner):
    """(id, on, off) of the template clip whose first child is <div class="inner">"""
    m = re.search(r'<div id="(\w+)" class="clip tpl [^"]*" data-start="([\d.]+)" data-duration="([\d.]+)"[^>]*><div class="%s">' % inner,
                  page)
    return (m.group(1), float(m.group(2)), round(float(m.group(2)) + float(m.group(3)), 3)) if m else (None, 0.0, 0.0)


def _ml_lands(page, eid, sels):
    """when each selector's entrance (its fromTo) starts"""
    got = [re.search(r'tl\.fromTo\("#%s %s",\{[^}]*\},\{[^}]*\},([\d.]+)\)' % (eid, re.escape(x)), page) for x in sels]
    return [float(g.group(1)) if g else None for g in got]


try:
    from studio import hf_build
    GEO.render = _map_stub
    shutil.rmtree(TMPM, ignore_errors=True)
    os.makedirs(os.path.join(TMPM, "media"))
    ff("-f", "lavfi", "-t", "21", "-i", "anullsrc=r=48000:cl=mono", os.path.join(TMPM, "voice.wav"))
    for sid in range(1, 6):
        ff("-f", "lavfi", "-t", "9", "-i", "testsrc2=s=320x180:r=30", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
           os.path.join(TMPM, "media", f"shot_{sid}.mp4"))
    json.dump({"duration": 20.6, "audio": os.path.join(TMPM, "voice.wav"),
               "words": W(("US", 0.2), ("forces", 0.5), ("sit", 0.9), ("in", 1.2), ("Bahrain.", 1.5), ("And", 4.0), ("in", 4.2),
                          ("Jordan,", 4.5), ("Qatar,", 5.1), ("Kuwait,", 5.7), ("the", 6.2), ("UAE", 6.4), ("and", 6.9), ("Oman.", 7.2),
                          ("Each", 8.0), ("base", 8.3), ("matters.", 8.6), ("It", 9.0), ("has", 9.1), ("four", 9.3), ("jobs.", 9.6),
                          ("Every", 10.2), ("system", 10.6), ("does", 11.0), ("them", 11.4), ("in", 11.8), ("order.", 12.1),
                          ("Detect,", 13.6), ("track,", 14.4), ("intercept,", 15.1), ("assess.", 16.0), ("That", 17.2), ("is", 17.5),
                          ("the", 17.7), ("chain.", 18.0))}, open(os.path.join(TMPM, "words.json"), "w", encoding="utf-8"))
    json.dump({str(i): {"platform": "youtube", "id": f"x{i}", "title": "t", "file": f"media/shot_{i}.mp4", "from": 0, "to": 9,
                        "kind": "video"} for i in range(1, 6)}, open(os.path.join(TMPM, "sources.json"), "w", encoding="utf-8"))
    WMAP = {"type": "wt_map", "lit": ["Bahrain", "Jordan", "Qatar", "Kuwait", "United Arab Emirates", "Oman"], "center": [48, 27],
            "span": 30, "routes": [], "pins": PINS, "label": "US BASES", "at_word": "Bahrain"}
    JOBS = [{"text": t, "at": None, "at_word": t.lower()} for t in ("DETECT", "TRACK", "INTERCEPT", "ASSESS")]
    FOUR = {"type": "list", "at": 0.3, "at_word": "four", "kicker": "FOUR JOBS", "dur": 3.2, "items": JOBS}

    def V(i, start, **kw):
        return {"id": i, "start": start, "kind": "video", "queries": ["q"], "must_show": "x", "overlays": [], **kw}

    def ml_build(shots):
        """(page, build log) of a War Tech page with these shots (hf/ kept between builds: its clips normalised once)"""
        json.dump({"subject": "US bases", "motion": True, "theme": "wartech", "style": "wartech", "cuts_only": True, "burns": 0,
                   "wipes": 0, "glitch": False, "icons": False, "money_rain": False, "captions": False, "shots": shots},
                  open(os.path.join(TMPM, "plan.json"), "w", encoding="utf-8"))
        out = io.StringIO()
        os.chdir(ROOT)
        try:
            with contextlib.redirect_stdout(out):
                hf_build.build("_tplsync_maplist")
        finally:
            os.chdir(ROOT)
        return open(os.path.join(TMPM, "hf", "index.html"), encoding="utf-8").read(), out.getvalue()

    # A - the member's video: the map's shot ends after 'Bahrain', the next one is plain city footage; the list box's items are said
    #     4 s after it came in
    page, log = ml_build([V(1, 0.0, template=WMAP), V(2, 4.0), V(3, 9.0, overlays=[FOUR]), V(4, 17.0)])
    eid, a, b = _ml_clip(page, "wmap")
    pins = _ml_lands(page, eid, [f".p{k} .oct" for k in range(6)])
    ok(a == 1.25 and b == 7.95 and all(x is not None and x < b - getattr(TS, "GONE", 0.3) for x in pins),
       f"the map stays on over shot 2 until OMAN has been on screen 1 s (on {a}-{b} s, was 1.25-4.05): every pin shows ({pins})")
    ok(re.search(r"\[build\] shot 1: wt_map - JORDAN \(4\.25 s\), QATAR \(4\.85 s\), KUWAIT \(5\.45 s\), UAE \(6\.15 s\), OMAN "
                 r"\(6\.95 s\) come after its shot ends \(4\.05 s\): it stays on", log) and "wt_map stays on through 1 cut (over shot 2)" in log,
       "  the build log says why and over which shot: " + next((x for x in log.splitlines() if "shot 1: wt_map -" in x), "(no line)"))
    eid, a, b = _ml_clip(page, "ls3")
    its = _ml_lands(page, eid, [f".r{q}" for q in range(4)])
    ok(a == 9.05 and b == 17.0 and its == [13.6, 14.4, 15.1, 16.0],
       f"the FOUR JOBS box stays on to its last item + 1 s, inside its shot (on {a}-{b} s, was 9.05-12.80): no empty box ({its})")
    ok("WARNING" not in log, "  and nothing is left out: no WARNING")
    # B - it cannot stay on: the shot after the map has its own template; the list's last item is said 0.1 s before its shot ends
    page, log = ml_build([V(1, 0.0, template=WMAP), V(2, 4.0, template={"type": "wt_stat", "value": 5, "label": "BASES"}),
                          V(3, 9.0, overlays=[FOUR]), V(4, 16.1)])
    eid, a, b = _ml_clip(page, "wmap")
    wl = next((x for x in log.splitlines() if "WARNING shot 1: wt_map" in x), "")
    ok(b == 4.05 and "JORDAN (4.25 s)" in wl and "OMAN (6.95 s)" in wl and "shot 2 after it has a template of its own" in wl
       and "never seen" in wl, f"the next shot has its own template: the map ends at its cut as before ({b} s) and a WARNING names "
                               f"the pins that never show: {wl.strip()}")
    eid, a, b = _ml_clip(page, "ls3")
    wl = next((x for x in log.splitlines() if "WARNING shot 3: its list overlay" in x), "")
    ok(b == 16.1 and "ASSESS (16.00 s)" in wl and "TRACK" not in wl and "its shot ends there" in wl,
       f"  the box stays on to its shot's end ({b} s); its last item, said 0.1 s before the cut, is named: {wl.strip()}")
    # C - a pin 30 s on (a plan's mistake) is never held for; a list TEMPLATE whose lines are said over the next plain shot stays on
    #     over it, each line on its word (they kept the template's own pace before: not said while it was on screen)
    far = dict(WMAP, pins=[PINS[0], [58.4, 23.6, "om", "OMAN", "", 30.0]])
    page, log = ml_build([V(1, 0.0, template=far), V(2, 4.0), V(3, 9.0, template={"type": "list_panel", "kicker": "FOUR JOBS",
                                                                                  "items": ["DETECT", "TRACK", "INTERCEPT", "ASSESS"]}),
                          V(4, 13.0), V(5, 17.0)])
    eid, a, b = _ml_clip(page, "wmap")
    wl = next((x for x in log.splitlines() if "WARNING shot 1: wt_map" in x), "")
    ok(b == 4.05 and "OMAN (31.25 s)" in wl and "8 s or more after its shot ends" in wl and "[build] shot 1: wt_map - " not in log,
       f"a pin 30 s after its start: the map is not held for it ({a}-{b} s) and it is named: {wl.strip()}")
    eid, a, b = _ml_clip(page, "ls3")
    its = _ml_lands(page, eid, [f".r{q}" for q in range(4)])
    ok(a == 9.0 and b == 16.75 and its == [13.35, 14.15, 14.85, 15.75] and "its 4 items each on its word" in log
       and "list_panel stays on through 1 cut (over shot 4)" in log,
       f"a list template's lines said over the next plain shot: it stays on over it ({a}-{b} s), each line on its word ({its})")
    # D - (the War Tech review, 2026-11-24) a list template drawn for a Hold (a `hold` parameter - the Reaper kit's lists) that the
    #     plan did not hold fades out by itself: never held on for its late lines (they landed after it was gone); named instead
    def held_list(ctx, t0, dur, kicker, items, times=None, hold=None):
        return M.list_panel(ctx, t0, dur, kicker, items, times=times)
    held_list.hold_span = True
    held_list.line_times = True                           # (it times its lines on their words, as the shipped lists do)
    M.held_list = held_list
    try:
        page, log = ml_build([V(1, 0.0, template=far), V(2, 4.0), V(3, 9.0, template={"type": "held_list", "kicker": "FOUR JOBS",
                                                                                      "items": ["DETECT", "TRACK", "INTERCEPT",
                                                                                                "ASSESS"]}),
                              V(4, 13.0), V(5, 17.0)])
    finally:
        del M.held_list
    wl = next((x for x in log.splitlines() if "WARNING shot 3: held_list" in x), "")
    ok("held_list stays on through" not in log and "its own hold keeps it to that" in wl and "never seen" in wl,
       f"a list drawn for a Hold the plan did not hold: never held on for its late lines - a WARNING names them: {wl.strip()[:160]}")
except Exception as e:                                              # noqa: BLE001
    ok(False, f"the map / list page builds: {type(e).__name__}: {e}")
finally:
    GEO.render = GEO_RENDER
    os.chdir(ROOT)
    shutil.rmtree(TMPM, ignore_errors=True)

print(f"\n{N['ok']} ok, {N['bad']} failed")
sys.exit(1 if N["bad"] else 0)
