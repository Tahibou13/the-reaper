"""studio/gtakit.py (2026-11-08, research/gta_anim_study_1108/REPORT.md): what every GTA style template shares -
  1. HOLD: an overlay that stays on through the next cuts ("auto" = over the following plain footage shots, N = at most N more cuts;
     out 0.4 s after the last cut it spans with a 0.15 s fade; never into a card, another template or another render part; the shots
     it spans keep their own footage),
  2. WORDS: the voice-over's word times for every pack (said / when / times; gta_countdown's own helpers now read them and give the
     same answers as before),
  3. GAME TAGS: hf_build's "game_tags" layer - a pill on every shot whose picture is not GTA 6, never on a full-screen card.
  5. WHO GETS A HOLD (2026-11-15, bug mwelel3h): gtakit.takes_hold - the templates the tool ships (also behind a wrapper or as a
     member's copy), fn.hold_span, a template that calls K.hold (K a global, a local import or the packs' `K = _k()`); a member's own
     numeric `hold` (its seconds on screen) never.
  6. BEHIND A WRAPPER (2026-11-15 review): an Animation Builder pick / a borrowed template / a recorder is judged by the template it
     wraps - a builder style's pick of a member's own chapter card is drawn with its numeric hold, its versus card keeps its names.
  7. THE CHECK (2026-11-16, R2 step 4): `python -m app.reaper check <id>` warns on a reaped template's own numeric `hold` (a reserved
     name: `life` / `hold_s`) - never a refusal; no line for one drawn for a Hold or a NICHE MATCH copy of gta_reveal_cards.
The last parts build real small pages (hf_build, ffmpeg test clips) and a 2-part render split (studio.slice). No network.
   python tools/gta_hold_selftest.py"""
import contextlib, io, json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


from studio import gtakit as K                                     # noqa: E402
from studio import motion as M                                      # noqa: E402


def S(i, a, b, kind="video", **kw):
    return dict(id=i, start=float(a), end=float(b), kind=kind, **kw)


def R(*ids, **over):
    out = {str(i): {"platform": "youtube", "file": f"media/shot_{i}.mp4", "kind": "video"} for i in ids}
    for k, v in over.items():
        out[k.lstrip("_")] = v
    return out


# ================================================================================================ 1. HOLD rules
print("hold - which cuts an overlay stays on through:")
shots = [S(1, 0, 3, template={"type": "x"}), S(2, 3, 5), S(3, 5, 8), S(4, 8, 11, "card"), S(5, 11, 13)]
reg = R(1, 2, 3, 5)
h = K.span(shots, 0, "auto", reg, 0.0)
ok(h and h.cuts == [3.0, 5.0] and h.ids == [2, 3], f'"auto": through every plain footage shot after it, up to the card ({h})')
ok(abs(h.out - 5.4) < 1e-6 and abs(h.end - 5.55) < 1e-6, f"  out 0.4 s after the last cut it spans (5.0 -> {h.out:.2f}), gone 0.15 s later ({h.end:.2f})")
ok(abs(h.own - 3.05) < 1e-6 and h.cut == 3.0 and abs(h.foot - 3.0) < 1e-6,
   f"  .own = the old dur ({h.own:.2f}), .cut = its own cut ({h.cut}), .foot = its own shot's layers: exactly to the cut ({h.foot:.2f})")
h1 = K.span(shots, 0, 1, reg, 0.0)
ok(h1.cuts == [3.0] and abs(h1.end - 3.55) < 1e-6, f"N = 1: one more cut, out 0.4 s into the next shot ({h1})")
ok(K.span(shots, 0, 5, reg, 0.0).cuts == [3.0, 5.0], "N larger than the run: still stops at the card")
for v in (0, None, False, "off", "no", ""):
    ok(not K.span(shots, 0, v, reg, 0.0) and K.span(shots, 0, v, reg, 0.0).own == 3.05, f"hold {v!r}: not held (the old dur)")
ok(bool(K.span(shots, 0, True, reg, 0.0)) and K.span(shots, 0, "2", reg, 0.0).n == 2, 'true = "auto", "2" = 2')
t = [S(1, 0, 3, template={"type": "x"}), S(2, 3, 5, template={"type": "y"}), S(3, 5, 8)]
ok(not K.span(t, 0, "auto", R(1, 2, 3), 0.0), "the next shot has its own template: no hold")
t = [S(1, 0, 3, template={"type": "x"}), S(2, 3, 5), S(3, 5, 8)]
ok(K.span(t, 0, "auto", R(1, 3), 0.0).n == 0, "the next shot has no footage (it builds as a card): no hold")
ok(K.span(t, 0, "auto", R(1, 2, 3, _2={"platform": "web", "file": "media/shot_2.png", "kind": "image"}), 0.0).n == 0,
   "the next shot is a web page (a framed card): no hold")
ok(K.span(t, 0, "auto", R(1, 2, 3, _2={"platform": "web-image", "file": "media/shot_2.jpg", "kind": "image", "portrait": True}), 0.0).n == 0,
   "the next shot is a portrait picture (an inset card on its blurred copy): no hold")
t2 = [S(1, 0, 3, template={"type": "x"}), S(2, 3, 5, overlays=[{"type": "lower_third", "text": "x"}]), S(3, 5, 8)]
ok(K.span(t2, 0, "auto", R(1, 2, 3), 0.0).n == 0, "the next shot has overlays of its own: no hold")
t3 = [S(1, 0, 3, template={"type": "x"}), S(2, 3, 5, overlays=[{"type": "icon", "file": "a.png"}]), S(3, 5, 8)]
ok(K.span(t3, 0, "auto", R(1, 2, 3), 0.0).n == 2, "  (an auto sticker does not stop it)")
ok(K.span(t, 0, "auto", R(1, 2, 3), 0.0).n == 2 and abs(K.span(t, 0, "auto", R(1, 2, 3), 0.0).end - 5.55) < 1e-6,
   "the run ends with the page (a render part's last shot): out 0.4 s after its last cut")
ok(not K.span(t, 2, "auto", R(1, 2, 3), 6.0), "a template on the page's LAST shot: nothing after it on this page - no hold")
short = [S(1, 0, 3, template={"type": "x"}), S(2, 3, 3.3), S(3, 3.3, 6, template={"type": "y"})]
hs = K.span(short, 0, "auto", R(1, 2, 3), 0.0)
ok(hs.n == 1 and abs(hs.end - 3.3) < 1e-6, f"a held shot shorter than 0.55 s: gone by the next cut, never over it ({hs.end:.2f})")
ok(K.span(shots, 0, "auto", reg, 0.0, most=4.0).cuts == [3.0], "most (a template's hold_max): no cut whose exit would pass it")
ok(abs(K.span(shots, 0, "auto", reg, 0.0, after=1.1).end - 6.25) < 1e-6, "after (a template's hold_after, e.g. 1.1 s): its own exit delay")
hd = K.hold("auto", 2.0, 3.05)
ok(not hd and abs(hd.cut - 5.0) < 1e-6 and abs(hd.own - 3.05) < 1e-6 and abs(hd.foot - 3.05) < 1e-6,
   "a direct call (a demo: hold='auto', no plan) = not held, own = foot = dur")
hdm = K.Hold.demo(1.0, [3.0, 5.0], limit=8)
ok(hdm and abs(hdm.end - 5.55) < 1e-6 and abs(hdm.own - 2.05) < 1e-6, f"Hold.demo for a demo reel ({hdm})")


class _C:
    def __init__(self):
        self.js = []


c = _C(); K.exit(c, "#e1", K.Hold(0, 3.0, [3.0, 5.0], 5.55), 0.0, 5.55)
ok('tl.to("#e1",{opacity:0,duration:0.15,ease:"power1.in"},5.400)' in c.js[0] and 'tl.set("#e1",{opacity:0},5.540)' in c.js[0],
   "exit() held: a 0.15 s fade from 5.40 s")
c = _C(); K.exit(c, "#e1", K.hold("auto", 0.0, 3.05), 0.0, 3.05)
ok(c.js == ['tl.set("#e1",{opacity:0},3.000);'], "exit() not held: off at its cut, exactly the old tl.set (t0 + dur - 0.05)")
c = _C(); K.until_cut(c, "#e1 .foot", K.Hold(0, 3.0, [3.0], 3.55)); K.until_cut(c, "#e2 .foot", K.hold("auto", 0, 3.05))
ok(c.js == ['tl.set("#e1 .foot",{opacity:0},3.000);'], "until_cut(): its shot's own layers off at its cut when held, nothing otherwise")
els = ['<div id="m1" class="clip tpl" data-start="0.000" data-duration="5.550"><div class="f"><video id="v1" class="clip" data-start="0.000" '
       'data-duration="5.550" data-media-start="0.3" src="media/mm3_shot_1.mp4"></video></div><video id="v2" src="media/mm4_shot_1.mp4"></video>'
       '<video id="v3" class="clip" data-start="0" data-duration="5.5" data-hold="keep" src="media/mm5_shot_1.mp4"></video>'
       '<video id="v4" class="clip" data-start="0" data-duration="5.5" src="media/mm6_other_2.mp4"></video></div>']
fixed, extra = K.keep_own(els, 0, "media/shot_1.mp4", K.Hold(0, 3.0, [3.0, 5.0], 5.55))
ok('id="v1" class="clip" data-start="0.000" data-duration="3.000"' in els[0], "safety net: a timed copy of its own clip stops at its cut")
ok(extra == ['tl.set("#v2",{opacity:0},3.000);'] and len(fixed) == 2, f"  an untimed copy with an id is hidden at the cut ({fixed})")
ok('data-hold="keep" src="media/mm5_shot_1.mp4"' in els[0] and 'data-duration="5.5" data-hold' in els[0] and "mm6_other_2" in els[0]
   and 'data-duration="5.5" src="media/mm6_other_2' in els[0], '  data-hold="keep" and other files are left alone')
ok(K.keep_own(list(els), 0, "media/shot_1.mp4", K.hold("auto", 0, 3.05)) == ([], []), "  not held: nothing to do")

# ================================================================================================ 2. WORDS
print("words - one reader for every pack:")
TMPW = tempfile.mkdtemp(prefix="gk_words_")
os.makedirs(os.path.join(TMPW, "hf"))
WS = [("In", 10.0), ("GTA", 10.3), ("5", 10.5), ("the", 10.8), ("police", 11.0), ("had", 11.4), ("five", 11.6), ("stars", 11.9),
      ("now", 12.4), ("a", 12.6), ("sixth", 12.8), ("star", 13.1), ("and", 13.5), ("witnesses", 13.8), ("call", 14.2), ("Rockstar's", 14.6),
      ("cops", 15.0), ("Change", 16.0), ("clothes", 16.3), ("fast", 16.7)]
json.dump({"duration": 18.0, "words": [{"w": w, "s": s, "e": s + 0.25} for w, s in WS]}, open(os.path.join(TMPW, "words.json"), "w"))
ctx = type("X", (), {"hf": os.path.join(TMPW, "hf")})()
sw = K.said(ctx, 11.0, 2.0)
ok([w for w, *_ in sw] == ["police", "had", "five", "stars", "now", "a", "sixth"], f"said(): the words in [t0 - 0.06, t0 + dur - 0.12) ({len(sw)})")
ok(K.when(ctx, "witness", 10.0, 6.0) == 13.8, "when(): a plural / longer form ('witnesses' for 'witness')")
ok(K.when(ctx, "6", 10.0, 6.0) == 12.8 and K.when(ctx, "6th", 10.0, 6.0) == 12.8, "  a number written either way ('6' / '6th' = 'sixth')")
ok(K.when(ctx, "5", 10.0, 6.0) == 10.5 and K.when(ctx, "five", 10.0, 6.0) == 10.5, "  '5' and 'five' are the same word (the first said)")
ok(K.when(ctx, "five", 10.0, 6.0, after=10.6) == 11.6, "  after=: the first time after it")
ok(K.when(ctx, "change clothes", 10.0, 8.0) == 16.0 and K.when(ctx, "the clothes", 10.0, 8.0) == 16.3, "  a row = its first content words")
ok(K.when(ctx, "rockstar", 10.0, 6.0) == 14.6, "  Rockstar's = Rockstar")
ok(K.when(ctx, "helicopter", 10.0, 8.0) is None and K.when(ctx, "clothes", 10.0, 3.0) is None, "  not said in the window: None")
tm = K.times(ctx, ["police", "stars", "helicopter", "cops"], 10.0, 6.0)
ok(tm[0] == 11.0 and tm[1] == 11.9 and tm[3] == 15.0 and 11.9 < tm[2] < 15.0, f"times(): each step on its word, a missing one spread ({tm})")
tm2 = K.times(ctx, ["stars", "star"], 10.0, 6.0)
ok(tm2[1] - tm2[0] >= 0.26 - 1e-9, f"  never closer than the gap ({tm2})")
ok(K.times(ctx, ["police"], 10.0, 6.0, lead=0.2) == [10.8], "  lead= starts that much before its word")
ok(K.said(type("X", (), {"hf": os.path.join(TMPW, "nope", "hf")})(), 0, 9) == [], "no words.json (a demo): []")
# gta_countdown's own helpers give exactly the old answers (the old code, copied from before the move)
GC = sys.modules[M.gta_countdown_caption.__module__]


def old_said(ctx, t0, dur):
    wd = json.load(open(os.path.join(os.path.dirname(os.path.abspath(ctx.hf)), "words.json"), encoding="utf-8"))
    out = []
    for w in wd.get("words") or []:
        s = float(w["s"])
        if t0 - 0.06 <= s < t0 + dur - 0.12 and str(w.get("w", "")).strip():
            out.append((str(w["w"]).strip(), s, float(w.get("e", s + 0.3))))
    return out


def old_when(words, text, after):
    keys = [GC._norm(x) for x in str(text).split()]
    keys = [k for k in keys if k and k not in GC.STOP][:2] or [k for k in keys if k][:1]
    for w, s, _e in words:
        if s > after + 0.05 and GC._norm(w) in keys:
            return s
    return None


same = all(GC._said(ctx, a, d) == old_said(ctx, a, d) for a, d in ((10.0, 3.0), (11.95, 2.2), (0, 30), (16.2, 1.0)))
ok(same, "gta_countdown _said (now gtakit.said) = the old reader")
rows = ["the police", "five stars", "a sixth star", "witness", "Change clothes", "helicopter", "fast"]
allw = old_said(ctx, 0, 30)
same = all(GC._when(allw, r, a) == old_when(allw, r, a) for r in rows for a in (0, 10.6, 12.0, 15.5))
ok(same, "gta_countdown _when (now gtakit.first_said) = the old row matcher, exactly (no number / plural loosening there)")
ev = GC._even("one two three", 2.0, 4.0)
ok([w for w, *_ in ev] == ["one", "two", "three"] and all(abs(a[1] - b) < 1e-9 for a, b in zip(ev, (2.15, 2.42, 2.69))),
   f"gta_countdown _even (gtakit.even) unchanged ({[round(x[1], 2) for x in ev]})")
shutil.rmtree(TMPW, ignore_errors=True)

# ================================================================================================ 3. GAME TAGS (the decisions)
print("game tags - which game a shot shows:")
G = lambda shot, e: K.game_of(shot, e)
pack = {"platform": "youtube", "file": "media/shot_1.mp4", "kind": "video", "channel": "Rockstar Games", "title": "Grand Theft Auto VI Trailer 1",
        "query": "gta6 pack: lucia", "gta6": "trailer1:6.53"}
g = G({}, pack)
ok(g and g["game"] == "GTA 6" and g["six"], f"the official GTA 6 pack: GTA 6 (no tag by default) - {g and g['why']}")
v = {"platform": "youtube", "file": "media/shot_2.mp4", "kind": "video", "channel": "Rockstar Games",
     "title": "Grand Theft Auto V: The Official Trailer", "query": "Grand Theft Auto V official trailer police chase"}
g = G({}, v)
ok(g and (g["game"], g["credit"], g["six"]) == ("GTA 5", "ROCKSTAR GAMES", False), f"a fetched GTA V trailer from Rockstar: GTA 5 · ROCKSTAR GAMES ({g})")
g = G({}, dict(v, title="Official Trailer", channel="PlayStation"))
ok(g and (g["game"], g["credit"]) == ("GTA 5", "") and g["why"] == "its query", "  its title says nothing: its query decides; not Rockstar's channel: no credit")
g = G({}, dict(v, title="Grand Theft Auto VI Trailer 2"))
ok(g and g["game"] == "GTA 6", "  titled GTA VI: GTA 6 whatever was searched (the title is what the clip is)")
g = G({}, dict(v, title="GTA 5 vs GTA 6", query="GTA 6 rain official trailer"))
ok(g and g["game"] == "GTA 6", "  a title naming both games: the query decides")
ok(G({}, dict(v, title="Red Dead Redemption 2: Official Trailer #3", query="rdr2 official trailer"))["game"] == "RDR2", "  RDR2")
ok(G({}, dict(v, title="Grand Theft Auto: San Andreas - The Definitive Edition"))["game"] == "SAN ANDREAS · 2004", "  SAN ANDREAS · 2004")
ok(G({}, dict(v, title="GTA Online: Agents of Sabotage Trailer"))["game"] == "GTA ONLINE", "  GTA ONLINE")
ok(G({"queries": ["Grand Theft Auto V official trailer heist"]}, dict(v, title="clip", query="hand-cut"))["game"] == "GTA 5",
   "  a hand-cut film: the shot's own searches")
own = {"platform": "own", "file": "media/shot_3.mp4", "kind": "video", "channel": "own gameplay", "gta6": "gp_1119-abcdef:12.00"}
g = G({}, own)
ok(g and (g["game"], g["credit"], g["six"]) == ("GTA 6", "YOUR GAMEPLAY", True), "the member's own gameplay (no game value): GTA 6")
g = G({}, dict(own, game="gta5"))
ok(g and (g["game"], g["credit"]) == ("GTA 5", "YOUR GAMEPLAY"), "  its game value 'gta5': GTA 5 · YOUR GAMEPLAY")
from studio import gta6 as G6                                       # noqa: E402
GP = tempfile.mkdtemp(prefix="gk_gp_")
os.makedirs(os.path.join(GP, "1119-abcdef"))
json.dump({"name": "my sa run", "file": "clip.mp4", "game": "sa"}, open(os.path.join(GP, "1119-abcdef", "meta.json"), "w"))
_gp, G6.GP_D = G6.GP_D, GP
try:
    g = G({}, own)
    ok(g and (g["game"], g["credit"]) == ("SAN ANDREAS · 2004", "YOUR GAMEPLAY"), "  its recording's meta game 'sa' (gameplay add --game sa)")
finally:
    G6.GP_D = _gp
    shutil.rmtree(GP, ignore_errors=True)
g = G({"fan": {"name": "Leonida Mapping Project", "what": "FAN MAP"}}, dict(v, title="map"))
ok(g and (g["game"], g["credit"], g["what"]) == ("FAN PROJECT", "LEONIDA MAPPING PROJECT · NOT ROCKSTAR", "FAN MAP"), f"a fan project ({g and g['credit']})")
ok(G({"fan": True}, v)["credit"] == "NOT ROCKSTAR", '  "fan": true')
g = G({}, {"platform": "web-image", "file": "media/shot_4.jpg", "kind": "image", "title": "GTA VI Mapping Project - full Leonida map", "url": "x"})
ok(g and (g["game"], g["credit"], g["what"]) == ("FAN PROJECT", "NOT ROCKSTAR", "FAN MAP"),
   f"  a fan map that came in without its 'fan' key (a 'Mapping Project' picture): labelled all the same ({g})")
ok(G({}, dict(pack, query="gta6 pack: an airboat (a fan boat) speeds through the swamp"))["game"] == "GTA 6",
   "  (a fan boat on the official footage is no fan project)")
rec = {"platform": "template", "file": "media/rec1.mp4", "kind": "video", "query": "template", "recreation": True}
g = G({}, rec)
ok(g and (g["game"], g["credit"]) == ("RECREATION", "NOT REAL GAMEPLAY") and G({}, dict(rec, recreation=None)) is None,
   'a drawn recreation clip ("recreation": true): RECREATION · NOT REAL GAMEPLAY; an ordinary template backdrop: none')
ok(K.frame_of("gta_reveal_recreate")["kind"] == K.CARD, "  (gta_reveal_recreate draws its own chips over it: no second label then)")
ok(G({}, {"platform": "web", "file": "media/shot_4.png", "kind": "image", "title": "GTA 5 news"}) is None, "a web page screenshot: no tag")
ok(G({}, {"platform": "library", "file": "media/shot_4.mp4", "kind": "video", "title": "city"}) is None, "stock: no tag")
ok(G({}, {"platform": "youtube", "file": "media/shot_4.mp4", "kind": "video", "title": "Take-Two earnings call", "query": "Take-Two GTA 6 delay news report"}) is None
   and G({}, {"platform": "youtube", "file": "media/shot_4.mp4", "kind": "video", "title": "x", "query": "GTA 5 sales record news"}) is None,
   "a real-world news clip (a news word in its query, as gta6.place reads it): no game tag, even about GTA 5")
ok(G({}, {"platform": "youtube", "file": "media/shot_4.mp4", "kind": "video", "title": "Miami drone 4K", "query": "miami beach drone"}) is None,
   "real-world footage: no tag")
ok(G({}, {"file": None, "kind": "card"}) is None, "no footage (a card): no tag")
ok(G({"game_tag": False}, v) is None and G({"game_tag": "rdr2"}, {})["game"] == "RDR2"
   and G({"game_tag": {"game": "GTA 5", "credit": "ROCKSTAR GAMES", "what": "60 FPS"}}, {})["what"] == "60 FPS",
   'a shot\'s own "game_tag" wins (false / "rdr2" / a dict)')
old_era = {"Grand Theft Auto (1997) - Intro": "GTA · 1997", "GTA London 1961 - Intro": "GTA LONDON · 1999",
           "Grand Theft Auto: London 1969 trailer": "GTA LONDON · 1999", "Grand Theft Auto Advance - Trailer": "GTA ADVANCE · 2004",
           "Grand Theft Auto: The Trilogy - The Definitive Edition Trailer": "THE TRILOGY · 2021", "GTA 2 - Intro": "GTA 2 · 1999",
           "Grand Theft Auto: San Andreas - The Definitive Edition": "SAN ANDREAS · 2004"}
got = {t: (G({}, dict(v, title=t, query=t)) or {}).get("game") for t in old_era}
ok(got == old_era, f"the 2D era, the handhelds and the 2021 remaster are named too (Saga Rewind's credits come from the tags): {got}")
ok(G({}, dict(v, title="Grand Theft Auto VI Trailer 1", query="GTA 6 1997 vibes"))["game"] == "GTA 6"
   and K.label_of("The Trilogy of heists in Vice City") is None and K._game_key("london") == "GTA LONDON · 1999",
   "  (GTA 6 stays GTA 6; a 'trilogy' that is no GTA title names nothing; a shot's game_tag 'london' works)")
print("game tags - which plans, which shots:")
ok(K.tags_cfg({"style": "gta_countdown", "theme": "gta_countdown"}) == {"corner": "tr", "six": False}, "on by default in a GTA style")
ok(all(K.tags_cfg({"style": s, "theme": s}) for s in ("gamehype", "gta_countdown", "gta_atlas", "gta_guide", "gta_reveal", "gta_doc", "gta_recap",
                                                       "gta_briefing")),
   "  all 8 GTA styles (Game Hype + the 7 packs)")
ok(K.tags_cfg({"style": "deepdive", "theme": "deepdive"}) is None, "off in every other style (Deep Dive)")
ok(K.tags_cfg({"style": "gta_doc", "game_tags": False}) is None and K.tags_cfg({"style": "deepdive", "game_tags": True}),
   '  "game_tags": false turns it off, true turns it on anywhere')
ok(K.tags_cfg({"style": "gta_doc", "game_tags": {"corner": "tl", "six": True}}) == {"corner": "tl", "six": True}, '  {"corner", "six"}')
f = K.frame_of
ok(f("gta_countdown_quote")["kind"] == K.CARD and f("gh_chapter")["kind"] == K.CARD and f("gta_recap_title")["kind"] == K.CARD,
   "full-screen cards (quote, chapter, title card): no tag")
ok(f("gta_countdown_caption")["kind"] == K.OVER and f("gh_stamp")["kind"] == K.OVER and f("gta_countdown_ring")["kind"] == K.OVER,
   "overlays on the footage (caption, stamp, rings): tagged")
ok(f("gta_recap_source")["kind"] == K.LABEL and f("gta_recap_caption", {"credit": "Grand Theft Auto V 2013"})["kind"] == K.LABEL
   and f("gta_recap_caption", {})["kind"] == K.OVER and f("gta_countdown_versus")["kind"] == K.LABEL,
   "a template that names the game itself (recap credit, the versus pills): no second label")
ok(f("gta_recap_timeline", {"mode": "strip"}) == {"kind": K.OVER, "until": None, "corner": None, "top": 126}
   and f("gta_recap_timeline", {})["kind"] == K.CARD, "the recap's running strip: tagged under the strip; its full timeline: a card")
ok(f("gta_guide_progress")["corner"] == "tl", "gta_guide_progress sits top-right: the tag goes top-left")
ok(f("gta_guide_wanted", {"card": True}) == {"kind": K.OVER, "until": None, "corner": "tl", "top": None}
   and f("gta_guide_wanted", {"side": "left"})["corner"] is None and f("gta_guide_phone", {})["corner"] == "tl"
   and f("gta_guide_flow", {"pos": "centre"})["kind"] == K.OVER and f("gta_guide_meter", {"pos": "chip"})["corner"] == "tl"
   and f("gta_guide_meter", {})["corner"] is None and f("gta_countdown_deck", {"mode": "line"})["kind"] == K.OVER
   and f("gta_countdown_deck", {})["kind"] == K.CARD and f("gta_atlas_radar")["kind"] == K.CARD and f("gta_reveal_cards")["kind"] == K.CARD,
   "the 2026-11-08 devices: the table says what they declare themselves (drawn on the footage = tagged; top-left beside a HUD / phone)")
ok(f("mystyle_gta_countdown_list")["kind"] == K.OVER and f("zz_quote_card")["kind"] == K.CARD and f("zz_sparkle")["kind"] == K.OVER,
   "a member's wrapped copy keeps its catalog answer; an unknown name: a card name = card, else overlay")
ok(f("gta_reveal_screen", {}) == {"kind": K.PICTURE, "until": None, "corner": "tl", "top": None}
   and f("gta_reveal_screen", {"device": "phone"})["corner"] is None and f("gta_reveal_screen", {"tag": "", "label": ""})["corner"] is None,
   "the TV screen's 'AS AIRED' tag sits top-right: the game tag goes top-left (a phone's tag is lower; no tag: it stays)")
from studio import motion as M                                     # noqa: E402
TMPF = tempfile.mkdtemp(prefix="gk_frame_")


def declared_by(name, **kw):
    c = M.Ctx(os.path.join(TMPF, f"{name}{len(os.listdir(TMPF))}", "hf"), theme="gta_doc" if "doc" in name else "gamehype")
    K.begin(c)
    with contextlib.redirect_stdout(io.StringIO()):
        getattr(M, name)(c, 1.0, 3.05, **kw)
    return K.declared(c, name, kw)


ok(declared_by("gta_doc_stamp")["corner"] == "tl" and declared_by("gta_doc_stamp", text="DENIED")["corner"] == "tl"
   and declared_by("gta_doc_stamp", text="CONFIRMED", sub="ROCKSTAR NEWSWIRE")["corner"] == "tl"
   and declared_by("gta_doc_stamp", x=400, y=800)["corner"] is None,
   "gta_doc_stamp at its default spot (top right) sends the game tag top-left; down at the bottom-left it stays")
ok(declared_by("gh_stamp", kind="confirmed", sub="ROCKSTAR NEWSWIRE")["corner"] == "tl" and declared_by("gh_stamp", kind="gone")["corner"] == "tl"
   and declared_by("gh_stamp", kind="rumour", x=500, y=820)["corner"] is None and declared_by("gh_stamp", kind="leak", x=1440, y=620)["corner"] is None,
   "gh_stamp too (its measured, turned box reaches the tag's corner at the default spot: the tag goes top-left)")
shutil.rmtree(TMPF, ignore_errors=True)
TB = K.TAG_ZONES
ok(K.tag_corner((1500, 60, 1800, 200)) == "tl" and K.tag_corner((100, 60, 400, 200)) is None and K.tag_corner((0, 0, 1920, 100)) is None
   and K.tag_corner((1200, 400, 1800, 600)) is None and TB["tr"][0] == 1920 - 96 - K.TAG_W,
   "tag_corner: top-right taken -> tl; top-left taken / both / neither -> stays")
cfg = {"corner": "tr", "six": False}
sh = S(7, 10, 14)
ok(K.tag_for(sh, v, None, cfg)["t0"] == 10.0 and K.tag_for(sh, v, None, cfg)["dur"] == 4.0, "a plain shot: from its first frame to its cut")
ok(K.tag_for(sh, v, f("gta_countdown_quote"), cfg) is None, "  under a full-screen card: none")
ok(K.tag_for(sh, v, {"kind": K.CARD, "until": 12.5, "corner": None, "top": None}, cfg)["t0"] == 12.5, "  a card that uncovers the footage at 12.5 s: from then")
ok(K.tag_for(sh, v, None, cfg, since=11.2)["t0"] == 11.2, "  a held card of an earlier shot covers it until 11.2 s: from then")
ok(K.tag_for(sh, pack, None, cfg) is None and K.tag_for(sh, pack, None, {"corner": "tr", "six": True})["six"], "  GTA 6: none (six=True: the accent pill)")
ok(K.tag_for(sh, v, None, None) is None, "  game_tags off: none")

# ================================================================================================ 4. REAL PAGES
print("a real Sunset Countdown page (hf_build): holds, the shots under them, game tags:")
from studio import hf_build                                         # noqa: E402
from studio import slice as SL                                      # noqa: E402
SLUG = "_gta_hold_test"
hd = os.path.join(ROOT, "projects", SLUG)


def _t_meter(ctx, t0, dur, title="METER", hold="auto", bg=None, corner=""):
    """a test overlay that holds the way the contract says: its own footage copy for h.foot, its panel for the whole dur;
    corner = it sits in the tag's corner itself and moves the tag there (frame(ctx, "overlay", corner=...))"""
    h = K.hold(hold, t0, dur)
    if corner:
        K.frame(ctx, K.OVER, corner=corner)
    eid = ctx.uid("tkm")
    foot = (f'<div class="tkf" style="position:absolute;inset:0;background:#000"><video id="{ctx.uid("tkv")}" class="clip" data-start="{t0:.3f}" '
            f'data-duration="{h.foot:.3f}" data-track-index="11" data-media-start="0.3" data-volume="0" muted playsinline src="{ctx.media(bg)}" '
            f'style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover"></video></div>') if bg else ""
    ctx.clip(f'{foot}<div class="tkp" style="position:absolute;left:640px;top:140px;width:640px;height:150px;border-radius:12px;'
             f'background:rgba(11,22,64,.85);color:#fff;font:900 64px Mont;display:flex;align-items:center;justify-content:center">{title}</div>',
             t0, dur, 12, eid=eid)
    K.until_cut(ctx, f"#{eid} .tkf", h)
    ctx.js.append(f'tl.fromTo("#{eid} .tkp",{{opacity:0,y:-24}},{{opacity:1,y:0,duration:.2,ease:"power3.out"}},{t0:.3f});')
    K.exit(ctx, f"#{eid}", h, t0, dur)
    _CALLS.append((t0, dur, h))


def _t_bad(ctx, t0, dur, hold=2, bg=None):
    """a test overlay that forgets the rule: its own footage copy for the whole held dur"""
    h = K.hold(hold, t0, dur)
    eid = ctx.uid("tkb")
    ctx.clip(f'<div class="tbf"><video id="{ctx.uid("tbv")}" class="clip" data-start="{t0:.3f}" data-duration="{dur:.3f}" data-track-index="11" '
             f'data-media-start="0.3" data-volume="0" muted playsinline src="{ctx.media(bg)}"></video></div><b>BAD</b>', t0, dur, 12, eid=eid)
    K.exit(ctx, f"#{eid}", h, t0, dur)
    _CALLS.append((t0, dur, h))


def _t_card(ctx, t0, dur, hold="auto"):
    """a held full-screen card (declares itself a card): no game tag over it on the shots it spans"""
    h = K.hold(hold, t0, dur)
    K.frame(ctx, "card")
    eid = ctx.clip('<div style="position:absolute;inset:0;background:#0B1640"></div>', t0, dur, 12)
    K.exit(ctx, f"#{eid}", h, t0, dur)
    _CALLS.append((t0, dur, h))


_CALLS = []
M._gkt_meter, M._gkt_bad, M._gkt_card = _t_meter, _t_bad, _t_card
ROCK = {"channel": "Rockstar Games", "title": "Grand Theft Auto V: The Official Trailer", "query": "Grand Theft Auto V official trailer"}


def ff(*a):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)


def setup(shots_, sources, total=15.6):
    json.dump({"subject": "GTA 6 vs GTA 5", "motion": True, "theme": "gta_countdown", "style": "gta_countdown", "cuts_only": True,
               "burns": 0, "wipes": 0, "glitch": False, "icons": False, "money_rain": False, "captions": False, "shots": shots_},
              open(os.path.join(hd, "plan.json"), "w", encoding="utf-8"))
    json.dump(sources, open(os.path.join(hd, "sources.json"), "w", encoding="utf-8"))
    json.dump({"duration": total - 0.4, "audio": os.path.join(hd, "voice.wav"), "words": [{"w": w, "s": s, "e": s + 0.3} for w, s in (
        ("In", 0.2), ("GTA", 0.5), ("5", 0.8), ("the", 3.2), ("cops", 3.5), ("came", 5.3), ("fast", 5.6), ("now", 7.4), ("quote", 8.0),
        ("then", 10.0), ("finally", 12.0), ("the", 12.4), ("police", 12.8), ("left", 13.3))]},
              open(os.path.join(hd, "words.json"), "w", encoding="utf-8"))


def built(slug=SLUG):
    pr = os.path.join(ROOT, "projects", slug)
    shutil.rmtree(os.path.join(pr, "hf"), ignore_errors=True)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        hf_build.build(slug)
    return open(os.path.join(pr, "hf", "index.html"), encoding="utf-8").read(), out.getvalue()


def tags(page):
    """[(start, dur, text)] of the game tags on a page"""
    return [(float(a), float(d), re.sub(r"<[^>]+>", " ", body).split()) for a, d, body in
            re.findall(r'data-start="([\d.]+)" data-duration="([\d.]+)"[^>]*><div class="rcp-gt[^"]*"[^>]*>(.*?)</div></div>', page)]


def clip_of(page, sid):
    m = re.search(r'<video id="s' + str(sid) + r'" class="clip media" data-start="([\d.]+)" data-duration="([\d.]+)"', page)
    return (float(m.group(1)), float(m.group(2))) if m else None


try:
    shutil.rmtree(hd, ignore_errors=True)
    os.makedirs(os.path.join(hd, "media"))
    ff("-f", "lavfi", "-t", "16", "-i", "anullsrc=r=48000:cl=mono", os.path.join(hd, "voice.wav"))
    for i in range(1, 8):
        ff("-f", "lavfi", "-t", "6", "-i", f"testsrc2=s=1920x1080:r=30", "-vf", f"hue=h={i * 50}", "-c:v", "libx264", "-preset", "ultrafast",
           "-pix_fmt", "yuv420p", os.path.join(hd, "media", f"shot_{i}.mp4"))
    base = lambda i, **kw: {"platform": "youtube", "file": f"media/shot_{i}.mp4", "kind": "video", "from": 0, "to": 6, **kw}
    PLAN = [S(1, 0, 3, template={"type": "_gkt_meter", "title": "HEAT", "on_cut": True}), S(2, 3, 5), S(3, 5, 7),
            S(4, 7, 9.5, template={"type": "gta_countdown_quote", "quote": "We wanted it to feel real", "who": "A developer"}),
            S(5, 9.5, 11.5, "card", card={"text": "Three days later"}),   # (a plan card: since 2026-11-23 a no-footage
            #                                                               footage shot is held, never a card - channel-test item 7)
            S(6, 11.5, 15.6, template={"type": "gta_countdown_caption", "hl": "police"})]
    for s_ in PLAN:
        s_.update(queries=["x"], must_show="x", overlays=[])
        s_.pop("end")
    SRC = {"1": base(1, **ROCK), "2": base(2, channel="Rockstar Games", title="Grand Theft Auto VI Trailer 1", query="gta6 pack: x", gta6="trailer1:3.00"),
           "3": base(3, channel="", title="clip", query="Grand Theft Auto V official trailer police"),
           "4": base(4, **ROCK), "5": {"platform": "none", "file": None, "kind": "card"}, "6": base(6, **ROCK)}
    setup(PLAN, SRC)
    page, log = built()
    a, d, h = _CALLS[-1]
    ok(h and h.ids == [2, 3] and abs(a) < 1e-9 and abs(d - 5.55) < 1e-6,
       f'the held overlay ("auto") gets dur 5.55 s = through the cuts at 3.0 + 5.0 s, out 0.4 s after the last ({d:.2f}, {h})')
    m = re.search(r'<div id="(tkm\d+)" class="clip tpl[^"]*" data-start="([\d.]+)" data-duration="([\d.]+)"', page)
    ok(m and float(m.group(2)) == 0.0 and abs(float(m.group(3)) - 5.55) < 0.002, f"  on the page: 0 s for 5.55 s ({m and m.group(3)})")
    ok(f'tl.to("#{m.group(1)}",{{opacity:0,duration:0.15,ease:"power1.in"}},5.400)' in page, "  its exit: a 0.15 s fade from 5.40 s")
    ok(re.search(r'<video id="tkv\d+" class="clip" data-start="0.000" data-duration="3.000"', page) is not None
       and f'tl.set("#{m.group(1)} .tkf",{{opacity:0}},3.000)' in page and "WARNING" not in log,
       "  its own shot's footage copy ends exactly at its cut (h.foot + until_cut: no warning)")
    ok(clip_of(page, 2) == (2.58, 2.42) and clip_of(page, 3) == (4.58, 2.42),          # (the renderer's clip starts 0.42 s early, hidden)
       f"the shots it spans keep their own footage, timed as always ({clip_of(page, 2)}, {clip_of(page, 3)})")
    ok(re.search(r'<video id="s2" [^>]*src="media/s2\.mp4"', page) is not None and re.search(r'<video id="s3" [^>]*src="media/s3\.mp4"', page),
       "  (their own clips, not the held template's copy)")
    ok("stays on through 2 cuts (over shots 2, 3), out at 5.40 s" in log, "  the build log says so")
    q = re.search(r'<div id="gcq\d+" class="clip tpl[^"]*" data-start="([\d.]+)" data-duration="([\d.]+)"', page)
    ok(q and float(q.group(1)) == 7.0 and abs(float(q.group(2)) - 2.55) < 0.002, "a template with no hold param: the old dur (shot + 0.05 s)")
    tg = tags(page)
    got = {round(x[0], 2): " ".join(x[2]) for x in tg}
    ok(got.get(0.0) == "GTA 5 · ROCKSTAR GAMES", f"game tag on the GTA 5 shot under the held overlay: {got.get(0.0)!r}")
    ok(got.get(5.0) == "GTA 5" and any(abs(x[0] - 5.0) < 1e-6 and abs(x[1] - 2.0) < 1e-6 for x in tg),
       "  on a shot the overlay is held over (its own game: GTA 5, its query), first frame to its cut")
    ok(3.0 not in got, "  none on the GTA 6 pack shot")
    ok(7.0 not in got and 9.5 not in got, "  none on the full-screen quote card, none on the card shot (no footage)")
    ok(got.get(11.5) == "GTA 5 · ROCKSTAR GAMES", "  on the shot under the caption (an overlay template)")
    ok(len(tg) == 3 and "game tags on 3 shots: GTA 5 x3" in log, f"  3 tags in all ({len(tg)}), the log counts them")
    ok(".rcp-gt{" in page and "--k:rgba(11,22,64,0.8);--a:#FF7A45" in page and "z-index:40" in page,
       "  its CSS is on the page (borrowed from Saga Rewind), in Sunset Countdown's own ink + sunset accent")

    print("the safety net, a held card, part boundaries, old plans:")
    PLAN2 = json.loads(json.dumps(PLAN)); PLAN2[0]["template"] = {"type": "_gkt_bad", "on_cut": True}
    setup(PLAN2, SRC)
    page, log = built()
    ok(re.search(r'<video id="tbv\d+" class="clip" data-start="0.000" data-duration="3.000"', page) is not None and "WARNING shot 1" in log,
       "a held template that keeps its own footage past its cut: stopped at the cut + a WARNING")
    ok(clip_of(page, 3) == (4.58, 2.42), "  (its default hold=2 spans 2 cuts; the shots under it still play their own clips)")
    _t_meter.hold_after = 1.1
    setup(PLAN, SRC)
    page, log = built()
    del _t_meter.hold_after
    ok(abs(_CALLS[-1][1] - 6.25) < 1e-6, f"a template's own hold_after (1.1 s, e.g. an entry card): out 1.1 s after the last cut ({_CALLS[-1][1]:.2f})")
    PLAN3 = json.loads(json.dumps(PLAN)); PLAN3[0]["template"] = {"type": "_gkt_card", "on_cut": True}
    setup(PLAN3, SRC)
    page, log = built()
    got = {round(x[0], 2): x for x in tags(page)}
    ok(0.0 not in got and 5.0 not in got and 5.55 in got and abs(got[5.55][1] - 1.45) < 1e-6,
       f"a held full-screen card: no tag on its shot, the spanned shot's tag only after it ({sorted(got)})")
    PLANC = json.loads(json.dumps(PLAN)); PLANC[0]["template"]["corner"] = "tl"
    setup(PLANC, SRC)
    page, log = built()
    lefts = re.findall(r'data-start="([\d.]+)" data-duration="[\d.]+"[^>]*><div class="rcp-gt[^"]*" style="left:96px', page)
    ok(lefts == ["0.000", "5.000"], f"a held overlay that moves the tag (corner tl): its shot's tag AND the tags of the shots under it move ({lefts})")
    PLAN4 = json.loads(json.dumps(PLAN)); PLAN4[0]["template"] = {"type": "gta_countdown_ring", "rings": [[900, 500, 90, "SIGN", "sun"]],
                                                                  "hold": 2}
    setup(PLAN4, SRC)
    page, log = built()
    r_ = re.search(r'<div id="gcr\d+" class="clip tpl[^"]*" data-start="([\d.]+)" data-duration="([\d.]+)"', page)
    ok(r_ and abs(float(r_.group(2)) - 3.05) < 0.002 and "stays on through" not in log,
       'a plan\'s "hold" on a template that has no hold param: dropped, the old dur')
    PLAN5 = [S(1, 0, 5, template={"type": "gta_countdown_entry", "n": 5, "title": "the police remember", "of": 10}), S(2, 5, 7), S(3, 7, 9.6)]
    for s_ in PLAN5:
        s_.update(queries=["x"], must_show="x", overlays=[]); s_.pop("end")
    setup(PLAN5, {str(i): base(i, **ROCK) for i in (1, 2, 3)}, total=9.6)
    page, log = built()
    got = {round(x[0], 2): x for x in tags(page)}
    ok(4.25 in got and abs(got[4.25][1] - 0.75) < 1e-6 and 5.0 in got,
       f"an entry card over GTA 5 footage: its tag only once the tint has wiped off (frame(ctx, 'card', until=...)): {sorted(got)}")

    # ---- a render split into 2 parts right inside the held run: part 1 must stop the overlay at its own end
    setup(PLAN, SRC)
    for k in (1, 2):
        pp = os.path.join(ROOT, "projects", f"{SLUG}_p{k}")
        if os.path.isdir(pp):
            SL._remove_part(pp)
    with contextlib.redirect_stdout(io.StringIO()):
        SL.slice_project(SLUG, 2, cuts=[0.0, 5.0, 15.6])
    _CALLS.clear()
    p1, log1 = built(f"{SLUG}_p1")
    a, d, h = _CALLS[-1]
    ok(h and h.ids == [2] and abs(d - 3.55) < 1e-6, f"part 1 ends at 5.0 s inside the run: the hold stops at its own part ({d:.2f} s, {h})")
    p2, log2 = built(f"{SLUG}_p2")
    ok(not re.search(r'id="tkm\d+"', p2) and len(_CALLS) == 1, "  part 2 has no trace of it (no template call, no element)")
    t2 = tags(p2)
    ok(any(abs(x[0]) < 1e-6 and " ".join(x[2]) == "GTA 5" for x in t2), "  part 2's first shot (GTA 5) gets its own tag from its first frame")
    ok(clip_of(p2, 3) == (0.0, 2.0), f"  and its own footage ({clip_of(p2, 3)})")
    for k in (1, 2):
        SL._remove_part(os.path.join(ROOT, "projects", f"{SLUG}_p{k}"))

    # ---- old plans: nothing new appears when nothing asks for it
    setup(PLAN4[:1] + [dict(x) for x in PLAN[1:3]], {k: SRC[k] for k in ("1", "2", "3")}, total=7.4)
    PL = json.load(open(os.path.join(hd, "plan.json"), encoding="utf-8")); PL["game_tags"] = False
    json.dump(PL, open(os.path.join(hd, "plan.json"), "w", encoding="utf-8"))
    page_off, log_off = built()
    ok("rcp-gt" not in page_off and ".rcp-gt{" not in page_off and "game tags" not in log_off,
       'a GTA plan with "game_tags": false: no tag, no borrowed CSS (the page as before)')
    PL["style"], PL["theme"] = "deepdive", "deepdive"; PL.pop("game_tags")
    PL["shots"][0].pop("template")
    json.dump(PL, open(os.path.join(hd, "plan.json"), "w", encoding="utf-8"))
    page_dd, log_dd = built()
    ok("rcp-gt" not in page_dd and "stays on through" not in log_dd, "a non-GTA style (Deep Dive) with GTA 5 footage: no tag (game_tags off)")
    # gta_countdown's caption run-on is the old rule (gtakit.run_on, strict=False): the old code, copied from before the move
    def old_run_on(ctx, t0, dur):
        root = os.path.dirname(os.path.abspath(ctx.hf))
        shots_ = sorted((json.load(open(os.path.join(root, "plan.json"), encoding="utf-8")) or {}).get("shots") or [], key=lambda x: float(x.get("start") or 0))
        reg_ = json.load(open(os.path.join(root, "sources.json"), encoding="utf-8")) or {}
        starts = [0.0] + [float(x.get("start") or 0) for x in shots_[1:]]
        k = next((i for i, a in enumerate(starts) if abs(a - t0) < 0.03), None)
        if k is None or (k + 1 < len(starts) and abs(starts[k + 1] - (t0 + dur - 0.05)) > 0.06):
            return dur
        end = t0 + dur
        for j in range(k + 1, len(shots_)):
            x = shots_[j]
            if x.get("template") or x.get("kind") not in ("video", "image") or not (reg_.get(str(x.get("id"))) or {}).get("file"):
                break
            if j + 1 < len(starts):
                end = starts[j + 1] + 0.05
            else:
                wd = json.load(open(os.path.join(root, "words.json"), encoding="utf-8")) or {}
                end = max(end, float(wd.get("duration") or 0) + 0.4 + 0.05)
        return end - t0
    RO = [S(1, 0, 3, template={"type": "gta_countdown_caption"}), S(2, 3, 5), S(3, 5, 7, overlays=[{"type": "stat", "value": 3}]),
          S(4, 7, 9, kind="image"), S(5, 9, 11, template={"type": "x"}), S(6, 11, 13), S(7, 13, 15.6)]
    for s_ in RO:
        s_.pop("end")
    setup(RO, dict({str(i): base(i) for i in (1, 2, 3, 6, 7)}, **{"4": {"platform": "web", "file": "media/shot_4.png", "kind": "image"}}))
    cx = type("X", (), {"hf": os.path.join(hd, "hf")})()
    pairs = [(0.0, 3.05), (11.0, 2.05), (13.0, 2.65), (5.0, 2.05), (1.0, 2.05), (3.0, 2.05)]
    ok(all(abs(GC._run_on(cx, a, d) - old_run_on(cx, a, d)) < 1e-9 for a, d in pairs),
       f"gta_countdown's caption run-on: the old answers ({[round(GC._run_on(cx, a, d), 2) for a, d in pairs]})")
    ok(abs(GC._run_on(cx, 0.0, 3.05) - 9.05) < 1e-9, "  (it still runs on over the web card and the shot with overlays - hold stops there)")
except Exception as e:                                               # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the page builds: {type(e).__name__}: {e}")
finally:
    for k in (1, 2):
        pp = os.path.join(ROOT, "projects", f"{SLUG}_p{k}")
        if os.path.isdir(pp):
            SL._remove_part(pp)
    shutil.rmtree(hd, ignore_errors=True)
    for n in ("_gkt_meter", "_gkt_bad", "_gkt_card"):
        if hasattr(M, n):
            delattr(M, n)

# ================================================================================================ 5. a member's own `hold` (bug mwelel3h)
# 2026-11-15: a member style's chapter card (ctx, t0, dur, num=1, title="", bg=None, hold=2.0) - `hold` = its seconds on screen - got a
# gtakit.Hold because of its parameter's NAME, and `hold + 1.4` stopped every part that held one (TypeError). Now a Hold goes only to a
# template the tool ships (also behind a wrapper / as a member's copy of one), one that opts in (fn.hold_span) or one that calls the
# gtakit API on it (K.hold): any other `hold` reaches the template as the plan / its default gives it, with the old dur.
print("a member's own `hold` (its seconds on screen) is never a Hold (2026-11-15, bug mwelel3h):")
import functools, inspect, types                                     # noqa: E402
from studio import user_styles as US, stillmotion as SM              # noqa: E402
TH = getattr(K, "takes_hold", None)
ok(TH is not None, "gtakit.takes_hold(fn) decides who gets a Hold")
TH = TH or (lambda fn: "hold" in inspect.signature(fn).parameters)   # (before the fix: the parameter's name alone)
UCALLS = []
UNS = {"CALLS": UCALLS, "K": K, "CFG": type("CFG", (), {"hold": 1.0})(), "__name__": "user_style_zzhold"}
exec(compile('''
def zzhold_chapter(ctx, t0, dur, num=1, title="", bg=None, hold=2.0):
    """a member's chapter card: hold = its seconds on screen"""
    if bg and dur > hold + 1.4:
        pass
    CALLS.append(("chapter", round(t0, 3), round(dur, 3), hold))
    ctx.clip('<div class="zzhc">CHAPTER</div>', t0, dur, 12)


def zzhold_card(ctx, t0, dur, title="", hold_s=2.0):
    """the member's own workaround: hold renamed hold_s"""
    CALLS.append(("card", round(t0, 3), round(dur, 3), hold_s + 0.0))
    ctx.clip('<div class="zzhs">CARD</div>', t0, dur, 12)


def zzhold_own(ctx, t0, dur, title="", hold="auto"):
    """a member template drawn to the hold contract: it calls the gtakit API on its hold"""
    h = K.hold(hold, t0, dur)
    CALLS.append(("own", round(t0, 3), round(dur, 3), h))
    eid = ctx.clip('<div class="zzho">HELD</div>', t0, dur, 12)
    K.exit(ctx, "#" + eid, h, t0, dur)


def zzhold_cfg(ctx, t0, dur, hold=2.0):
    """reads a .hold that is not gtakit's"""
    CALLS.append(("cfg", hold, CFG.hold))


def zzhold_span(ctx, t0, dur, hold=2.0):
    """opts in itself"""
    CALLS.append(("span", hold))


zzhold_span.hold_span = True
''', os.path.join(ROOT, "user_styles", "zzhold", "theme.py"), "exec"), UNS)
ok(not TH(UNS["zzhold_chapter"]), "takes_hold: a member template's own numeric hold (user_styles/<id>/theme.py) - no Hold")
ok(TH(UNS["zzhold_own"]) and not TH(UNS["zzhold_cfg"]),
   "  one that calls K.hold(hold, ...) on it gets one; reading the .hold of anything else is not that")
ok(TH(UNS["zzhold_span"]) and "hold_span" in US.CATALOG_ATTRS,
   "  fn.hold_span = True opts a member template in (and a copy / Animation Builder wrapper takes hold_span from its catalog template)")
# 2026-11-15 review: no shipped hold template keeps gtakit in a module global - every GTA pack reaches it through its own helper
# (`K = _k()`, a function-local import inside _k), gta_doc / gh_stamp import it inside the template - so a member's copy of such a body
# (NICHE MATCH "replacing a body": unlinked, no _catalog_fn) lost its Hold. The handoff's rule: 'hold' read off gtakit, however it came.
KNS = {"CALLS": UCALLS, "__name__": "user_style_zzkid"}
exec(compile('''
def _k():
    """the packs' own helper (gta_atlas / briefing / countdown / guide / reveal)"""
    from studio import gtakit as K
    return K


def zzkid_meter(ctx, t0, dur, title="", hold="auto"):
    """a member's copy of a pack template, its body replaced: K = _k()"""
    K = _k()
    h = K.hold(hold, t0, dur)
    CALLS.append(("kid", round(t0, 3), round(dur, 3), h))
    eid = ctx.clip('<div class="zzkid">METER</div>', t0, dur, 12)
    K.exit(ctx, "#" + eid, h, t0, dur)


def zzkid_local(ctx, t0, dur, title="", hold="auto"):
    """... gtakit imported inside the template (gta_doc / gh_stamp)"""
    from studio import gtakit as K
    h = K.hold(hold, t0, dur)
    CALLS.append(("local", round(t0, 3), round(dur, 3), h))
''', os.path.join(ROOT, "user_styles", "zzkid", "theme.py"), "exec"), KNS)
ok(TH(KNS["zzkid_meter"]) and TH(KNS["zzkid_local"]) and not TH(UNS["zzhold_cfg"]) and not TH(UNS["zzhold_chapter"]),
   "  a member's copy of a pack body that reaches gtakit the packs' way (K = _k(), a local import) gets one too; CFG.hold still not")
HOLD14 = ("gta_briefing_caption", "gta_briefing_checklist", "gta_briefing_chapter", "gta_briefing_map", "gta_briefing_phone", "gta_guide_wanted",
          "gta_guide_meter", "gta_guide_phone", "gta_guide_flow", "gta_countdown_cta", "gta_reveal_cards", "teal_dossier_date",
          "teal_dossier_lower", "gh_stamp")
HOMES = tuple(os.path.normcase(os.path.join(ROOT, d)) + os.sep for d in ("studio", os.path.join("library", "style_pack")))


def _home(fn):
    try:
        return os.path.normcase(os.path.abspath(inspect.getsourcefile(inspect.unwrap(fn)) or ""))
    except TypeError:
        return ""


ships = sorted(n for n in dir(M) if not n.startswith("_") and inspect.isfunction(getattr(M, n, None))
               and "hold" in inspect.signature(getattr(M, n)).parameters and _home(getattr(M, n)).startswith(HOMES))
ok(set(HOLD14) <= set(ships) and all(TH(getattr(M, n)) for n in ships),
   f"every built-in template with a hold parameter still gets a Hold ({len(ships)}, the 14 GTA / Teal Dossier / gh_stamp ones among them)")
CARDS = M.gta_reveal_cards


@functools.wraps(CARDS)
def _rec(*a, **k):
    return CARDS(*a, **k)


ok(TH(_rec) and "hold" in inspect.signature(_rec).parameters,
   "a functools.wraps wrapper of gta_reveal_cards (Animation Builder's recorder, the Reaper preview's _rec): a Hold")
try:
    from studio import animbuilder_rt as RT
    abw = RT._wrap("zzab", {"w": "zzab_cards", "fn": "gta_reveal_cards", "mod": "studio.motion", "key": "gta_reveal:gta_reveal_cards",
                            "style_name": "Reveal Radar"}, CARDS)
except Exception as e:                                               # noqa: BLE001
    print("     ", type(e).__name__, e)
    abw = None
ok(abw is not None and "hold" in inspect.signature(abw).parameters and TH(abw), "an Animation Builder wrapper of gta_reveal_cards: a Hold")
FNS = {"_m": lambda: M, "__name__": "user_style_zzcopy"}
exec(compile('''
def zzcopy_gta_reveal_cards(ctx, t0, dur, cards=(), hold=0):
    """catalog gta_reveal_cards, in this style"""
    return _m().gta_reveal_cards(ctx, t0, dur, cards=cards, hold=hold)
''', os.path.join(ROOT, "user_styles", "zzcopy", "theme.py"), "exec"), FNS)
M.zzcopy_gta_reveal_cards = FNS["zzcopy_gta_reveal_cards"]
US._link_catalog(M, types.SimpleNamespace(ID="zzcopy", TEMPLATES=[FNS["zzcopy_gta_reveal_cards"]]))
ok(getattr(M.zzcopy_gta_reveal_cards, "_catalog_fn", None) is CARDS and TH(M.zzcopy_gta_reveal_cards),
   "a member's NICHE MATCH copy of gta_reveal_cards (a user_styles theme.py; user_styles links it: _catalog_fn): a Hold")
CARDS.hold_span = False
try:
    ok(not TH(CARDS), "fn.hold_span = False wins over everything (a template that turns it off)")
finally:
    del CARDS.hold_span
HD5 = os.path.join(ROOT, "projects", "_gta_hold_member")


def setup5(shots_, total=7.4):
    for s_ in shots_:
        s_.update(queries=["x"], must_show="x", overlays=[])
        s_.pop("end")
    json.dump({"subject": "A member style", "motion": True, "theme": "gta_countdown", "style": "gta_countdown", "cuts_only": True,
               "burns": 0, "wipes": 0, "glitch": False, "icons": False, "money_rain": False, "captions": False, "game_tags": False,
               "shots": shots_}, open(os.path.join(HD5, "plan.json"), "w", encoding="utf-8"))
    json.dump({str(i): {"platform": "youtube", "file": f"media/shot_{i}.mp4", "kind": "video", "from": 0, "to": 6} for i in (1, 2, 3)},
              open(os.path.join(HD5, "sources.json"), "w", encoding="utf-8"))
    json.dump({"duration": total - 0.4, "audio": os.path.join(HD5, "voice.wav"),
               "words": [{"w": "chapter", "s": 0.4, "e": 0.8}, {"w": "then", "s": 3.4, "e": 3.7}, {"w": "after", "s": 5.4, "e": 5.8}]},
              open(os.path.join(HD5, "words.json"), "w", encoding="utf-8"))


def built5():
    try:
        return built("_gta_hold_member")
    except Exception as e:                                           # noqa: BLE001 - the old rule: TypeError, the part stopped
        return "", f"{type(e).__name__}: {e}"


ADDED = ("zzhold_chapter", "zzhold_card", "zzhold_own", "zzcopy_gta_reveal_cards", "zzkid_meter")
try:
    for n in ADDED[:3]:
        setattr(M, n, UNS[n])
    M.zzkid_meter = KNS["zzkid_meter"]
    shutil.rmtree(HD5, ignore_errors=True)
    os.makedirs(os.path.join(HD5, "media"))
    ff("-f", "lavfi", "-t", "8", "-i", "anullsrc=r=48000:cl=mono", os.path.join(HD5, "voice.wav"))
    for i in (1, 2, 3):
        ff("-f", "lavfi", "-t", "6", "-i", "testsrc2=s=1920x1080:r=30", "-vf", f"hue=h={i * 70}", "-c:v", "libx264", "-preset", "ultrafast",
           "-pix_fmt", "yuv420p", os.path.join(HD5, "media", f"shot_{i}.mp4"))
    setup5([S(1, 0, 3, template={"type": "zzhold_chapter", "num": 1, "title": "One", "on_cut": True}), S(2, 3, 5), S(3, 5, 7.4)])
    page5, log5 = built5()
    m5 = re.search(r'<div id="\w+" class="clip tpl[^"]*" data-start="([\d.]+)" data-duration="([\d.]+)"[^>]*><div class="zzhc">', page5)
    ok(UCALLS[-1:] == [("chapter", 0.0, 3.05, 2.0)] and m5 and abs(float(m5.group(2)) - 3.05) < 0.002 and "stays on through" not in log5,
       f"the member's chapter card builds: it receives hold 2.0 (its default) and keeps its dur 3.05 s ({UCALLS[-1:]}; {log5[-160:] if not page5 else 'built'})")
    setup5([S(1, 0, 3, template={"type": "zzhold_chapter", "num": 1, "title": "One", "hold": 3, "on_cut": True}), S(2, 3, 5), S(3, 5, 7.4)])
    page5, log5 = built5()
    ok(UCALLS[-1:] == [("chapter", 0.0, 3.05, 3)] and "stays on through" not in log5,
       f"  a plan's own \"hold\": 3 reaches it as written - never \"through 3 cuts\" ({UCALLS[-1:]})")
    setup5([S(1, 0, 3, template={"type": "zzhold_card", "title": "One", "hold_s": 1.5, "on_cut": True}), S(2, 3, 5), S(3, 5, 7.4)])
    page5, log5 = built5()
    ok(UCALLS[-1:] == [("card", 0.0, 3.05, 1.5)] and "zzhs" in page5, "  the member's own workaround (hold renamed hold_s) keeps working")
    setup5([S(1, 0, 3, template={"type": "zzhold_own", "title": "One", "on_cut": True}), S(2, 3, 5), S(3, 5, 7.4)])
    page5, log5 = built5()
    h5 = UCALLS[-1][3] if UCALLS and UCALLS[-1][0] == "own" else None
    ok(isinstance(h5, K.Hold) and h5.ids == [2, 3] and abs(UCALLS[-1][2] - 5.55) < 1e-6 and "stays on through 2 cuts" in log5,
       f"  a member template drawn to the contract (K.hold) is still held through the next cuts ({h5})")
    setup5([S(1, 0, 3, template={"type": "zzkid_meter", "title": "One", "on_cut": True}), S(2, 3, 5), S(3, 5, 7.4)])
    page5, log5 = built5()
    hk = UCALLS[-1][3] if UCALLS and UCALLS[-1][0] == "kid" else None
    ok(isinstance(hk, K.Hold) and hk.ids == [2, 3] and abs(UCALLS[-1][2] - 5.55) < 1e-6 and "zzkid_meter stays on through 2 cuts" in log5,
       f"  ...and a copy whose body reaches gtakit through `K = _k()` stays on through the next cuts again ({hk}; dur "
       f"{UCALLS[-1][2] if UCALLS else '?'})")
    ireg = {"1": {"platform": "youtube", "file": "media/shot_1.mp4", "kind": "video"},
            "2": {"platform": "web-image", "file": "media/p2.jpg", "kind": "image"}, "3": {"platform": "web-image", "file": "media/p3.jpg", "kind": "image"}}
    ish = [S(1, 0, 3, template={"type": "zzhold_chapter", "num": 1}), S(2, 3, 5, kind="image"), S(3, 5, 7, kind="image")]
    ht = SM.held_text(ish, ireg, {"motion": True})
    ish[0]["template"] = {"type": "zzhold_own"}
    ht2 = SM.held_text(ish, ireg, {"motion": True})
    ok(ht == {} and sorted(ht2) == [1, 2], f"the still-move picker counts the same templates as held (a numeric hold: none {ht}; K.hold: {ht2})")
    ish[0]["template"] = {"type": "zzkid_meter"}
    ht3 = SM.held_text(ish, ireg, {"motion": True})
    ok(sorted(ht3) == [1, 2], f"  ...a copy that reaches gtakit through `K = _k()` too ({ht3})")
finally:
    shutil.rmtree(HD5, ignore_errors=True)
    for n in ADDED:
        if hasattr(M, n):
            delattr(M, n)

# ================================================================================================ 6. behind a wrapper (2026-11-15 review)
# 2026-11-15 review: shipped / takes_hold judged the WRAPPER - Animation Builder's (studio/animbuilder_rt.py), a reaped style's borrowed
# one (studio/reapborrow.py), the Save check's recorder (studio/animbuilder.py) - all in studio/, so ANY template behind one counted as
# shipped: an Animation Builder pick of a member's OWN chapter card (hold = its seconds on screen) still got a Hold (TypeError - the card
# skipped, the next shot marked held) and its versus card's names a / b were drawn as two shot files. The template it wraps decides now.
print("behind a wrapper, the template it wraps decides (2026-11-15 review):")
import tempfile                                                      # noqa: E402
from PIL import Image                                                # noqa: E402
from studio import animbuilder_rt as RT, reapborrow as RB, plan_gemini as PG   # noqa: E402
MEM6 = '''"""ZZ Hold Mem - a MADE-UP member style (tools/gta_hold_selftest.py, in a temp folder only)."""
ID = "zzholdmem"
THEME = {"accent": "#FFCC00", "hl_h": "100%",
         "css": ".zzmv{position:absolute;top:40%;color:#fff}.zzmc{position:absolute;top:20%;color:#fc0}"}


def zzholdmem_versus(ctx, t0, dur, a="", b=""):
    """a versus card: a and b are the two rivals' NAMES"""
    ctx.clip(f'<div class="zzmv">{a} VS {b}</div>', t0, dur, 12)


def zzholdmem_chapter(ctx, t0, dur, num=1, title="", bg=None, hold=2.0):
    """a chapter card: hold = its seconds on screen (the shape of bug mwelel3h)"""
    if dur > hold + 1.4:
        dur = hold + 1.4
    ctx.clip(f'<div class="zzmc">CHAPTER {num}: {title}</div>', t0, dur, 12)


TEMPLATES = [zzholdmem_versus, zzholdmem_chapter]
'''
TMP6, US_DIR0 = tempfile.mkdtemp(prefix="gtahold_"), US.DIR
HD6 = os.path.join(ROOT, "projects", "_gta_hold_abwrap")
AB6 = ("ab_zzhold_versus", "ab_zzhold_chapter")


def abpick(fn, w, mod="user:zzholdmem", style="zzholdmem", key=None):
    """an Animation Builder pick record (the shape animtext.pick_record saves)"""
    return {"key": key or f"{style}:{fn}", "fn": fn, "style": style, "style_name": "ZZ Hold Mem", "mod": mod, "bundle": [style],
            "inline": style, "w": w, "label": w, "keep": False, "keep_name": False, "layout": "over", "kind": "labels", "from": "style",
            "sample": {}, "line": "", "doc": "", "sig": []}


try:
    US.DIR = os.path.join(TMP6, "user_styles")                     # (a temp user_styles: the member style the picks come from)
    os.makedirs(os.path.join(US.DIR, "zzholdmem"))
    with open(os.path.join(US.DIR, "zzholdmem", "theme.py"), "w", encoding="utf-8") as fh:
        fh.write(MEM6)
    mem = RT._load_style("zzholdmem")
    picks6 = [abpick("zzholdmem_versus", AB6[0]), abpick("zzholdmem_chapter", AB6[1])]
    RT.theme("ab_zzhold", picks6, {"preset": "original", "accent": "#FFCC00"})
    wv, wc = RT.templates("ab_zzhold", picks6)
    ok(mem is not None and not K.shipped(wv) and not TH(wc) and getattr(wc, "__wrapped__", None) is mem.zzholdmem_chapter
       and "hold" in inspect.signature(wc).parameters,
       "an Animation Builder pick of a member's OWN template (mod user:<id>) is no template the tool ships: no Hold for its numeric "
       "hold (the wrapper wraps its source - __wrapped__ - its signature unchanged)")
    gcards = abpick("gta_reveal_cards", "zzrb_cards", mod="studio.motion", style="gta_reveal", key="gta_reveal:gta_reveal_cards")
    rbc = RB.template("zzrb", {"picks": [abpick("zzholdmem_chapter", "zzrb_chapter")]}, "zzrb_chapter")
    rbg = RB.template("zzrb", {"picks": [gcards]}, "zzrb_cards")
    ok(bool(getattr(rbc, "_reap_borrowed", None)) and not TH(rbc) and TH(rbg),
       "a reaped style's borrowed wrapper (studio/reapborrow.py): the member's chapter card no Hold, gta_reveal_cards still a Hold")
    SPY = {"functools": functools}
    exec(compile('''
def spy(f):
    @functools.wraps(f)
    def g(ctx, t0, dur, *a, **kw):
        return f(ctx, t0, dur, *a, **kw)
    return g
''', os.path.join(ROOT, "studio", "animbuilder.py"), "exec"), SPY)
    ok(not TH(SPY["spy"](mem.zzholdmem_chapter)) and TH(SPY["spy"](CARDS)) and not TH(SPY["spy"](wc)),
       "a recorder defined in studio/ (the Save check's: functools.wraps) is judged by what it records - also around a builder wrapper")
    for f_ in (wv, wc):
        setattr(M, f_.__name__, f_)
    notes6 = []
    tp6, _ = PG.check_template({"type": AB6[0], "a": "GIANT SQUID", "b": "COLOSSAL SQUID"}, {"id": "ab_zzhold", "user": True}, 3.0,
                               lambda kind, m: notes6.append(m), None, set(AB6))
    ok(tp6 == {"type": AB6[0], "a": "GIANT SQUID", "b": "COLOSSAL SQUID"} and not notes6,
       f"plan time: the builder's versus card keeps the member's a / b (names, never pictures) ({tp6}; {notes6})")
    shutil.rmtree(HD6, ignore_errors=True)
    os.makedirs(os.path.join(HD6, "media"))
    ff("-f", "lavfi", "-t", "13", "-i", "anullsrc=r=48000:cl=mono", os.path.join(HD6, "voice.wav"))
    for i in (1, 2, 3, 4):
        Image.new("RGB", (640, 360), (40 * i, 90, 140)).save(os.path.join(HD6, "media", f"shot_{i}.jpg"), quality=80)
    sh6 = [S(1, 0, 3), S(2, 3, 6, template={"type": AB6[0], "a": "GIANT SQUID", "b": "COLOSSAL SQUID", "on_cut": True}),
           S(3, 6, 9, template={"type": AB6[1], "num": 2, "title": "THE DEEP", "on_cut": True}), S(4, 9, 12)]
    for s_ in sh6:
        s_.update(kind="image", queries=["x"], must_show="x", overlays=[])
        s_.pop("end")
    json.dump({"subject": "A builder style", "motion": True, "theme": "gta_countdown", "style": "gta_countdown", "cuts_only": True,
               "burns": 0, "wipes": 0, "glitch": False, "icons": False, "money_rain": False, "captions": False, "game_tags": False,
               "shots": sh6}, open(os.path.join(HD6, "plan.json"), "w", encoding="utf-8"))
    json.dump({str(i): {"platform": "web-image", "file": f"media/shot_{i}.jpg", "kind": "image", "title": f"still {i}"} for i in (1, 2, 3, 4)},
              open(os.path.join(HD6, "sources.json"), "w", encoding="utf-8"))
    json.dump({"duration": 12.0, "audio": os.path.join(HD6, "voice.wav"),
               "words": [{"w": "the", "s": 0.4, "e": 0.7}, {"w": "squid", "s": 3.4, "e": 3.8}, {"w": "deep", "s": 6.4, "e": 6.8}]},
              open(os.path.join(HD6, "words.json"), "w", encoding="utf-8"))
    try:
        page6, log6 = built("_gta_hold_abwrap")
    except Exception as e:                                           # noqa: BLE001
        page6, log6 = "", f"BUILD STOPPED {type(e).__name__}: {e}"
    ok("GIANT SQUID VS COLOSSAL SQUID" in page6 and "not found" not in log6,
       "an Animation Builder style's versus card (the member's own, a / b = names) draws the names - never two shot files "
       f"({re.findall(r'class=.zzmv[^>]*>([^<]*)<', page6)[:1]})")
    ok("CHAPTER 2: THE DEEP" in page6 and "TypeError" not in log6 and "stays on through" not in log6,
       "...its chapter card with a numeric hold is drawn (no Hold: no TypeError, nothing held over the next shot) "
       f"({[x for x in log6.splitlines() if 'chapter' in x.lower() or 'animbuilder' in x][:2]})")
finally:
    US.DIR = US_DIR0
    for n in AB6:
        if hasattr(M, n):
            delattr(M, n)
    RT._SPECS.pop("ab_zzhold", None)
    US._LOADED.pop("zzholdmem", None)
    sys.modules.pop("user_style_zzholdmem", None)
    shutil.rmtree(HD6, ignore_errors=True)
    shutil.rmtree(TMP6, ignore_errors=True)

# ================================================================================================ 7. app.reaper check warns (2026-11-16)
# R2 step 4 (bug mwelel3h): `hold` is a reserved parameter name - the renderer's word for staying on through the next cuts (a
# gtakit.Hold for a template drawn for one). Since section 5 a reaped template that takes a number of its own there (its seconds on
# screen) is drawn with that number, but nothing told the reaping Claude the name is reserved: `python -m app.reaper check <id>` now
# warns (`life` or `hold_s`) - never a refusal, check() and done are unchanged. No line for a template drawn for a Hold (fn.hold_span,
# K.hold), for a NICHE MATCH copy of gta_reveal_cards (its hold=0 IS the Hold: judged linked, as studio.motion links it) or for the
# renamed ones.
print("app.reaper check warns on a member template's own numeric `hold` (2026-11-16, R2 step 4):")
MEM7 = '''"""ZZ Warn Hold - a MADE-UP member style (tools/gta_hold_selftest.py, in a temp folder only)."""
ID = "zzwarnhold"
THEME = {"accent": "#FFCC00", "hl_h": "100%", "css": ""}


def _m():
    from studio import motion as M
    return M


def zzwarnhold_chapter(ctx, t0, dur, num=1, title="", bg=None, hold=2.0):
    """a chapter card: hold = its seconds on screen (the shape of bug mwelel3h)"""
    return None


def zzwarnhold_count(ctx, t0, dur, value=0, hold=3):
    """a counter: hold = 3 s of its own"""
    return None


def zzwarnhold_card(ctx, t0, dur, title="", hold_s=2.0):
    """the member's own workaround: hold_s"""
    return None


def zzwarnhold_life(ctx, t0, dur, title="", life=2.5):
    """the skill's name for its seconds on screen"""
    return None


def zzwarnhold_meter(ctx, t0, dur, title="", hold=1):
    """drawn to the hold contract: it calls gtakit on its hold"""
    from studio import gtakit as K
    return K.hold(hold, t0, dur)


def zzwarnhold_stamp(ctx, t0, dur, text="", hold=0):
    """opts in itself"""
    return None


zzwarnhold_stamp.hold_span = True


def zzwarnhold_gta_reveal_cards(ctx, t0, dur, cards=(), hold=0):
    """catalog gta_reveal_cards, in this style"""
    return _m().gta_reveal_cards(ctx, t0, dur, cards=cards, hold=hold)


TEMPLATES = [zzwarnhold_chapter, zzwarnhold_count, zzwarnhold_card, zzwarnhold_life, zzwarnhold_meter, zzwarnhold_stamp,
             zzwarnhold_gta_reveal_cards]
STYLE = {"name": "ZZ Warn Hold", "niche": "test", "tagline": "a test", "description": "a test", "templates": ["Chapter"], "plan": {},
         "shot_len": "3-5",
         "planner": "x - zzwarnhold_chapter, zzwarnhold_count, zzwarnhold_card, zzwarnhold_life, zzwarnhold_meter, zzwarnhold_stamp, zzwarnhold_gta_reveal_cards"}


def demo(hf):
    return None
'''
TMP7, SID7 = tempfile.mkdtemp(prefix="gtahold7_"), "zzwarnhold"
try:
    from app import reaper as RP
    US.DIR = os.path.join(TMP7, "user_styles")                     # (a temp user_styles: the reaped style check reads)
    os.makedirs(os.path.join(US.DIR, SID7))
    with open(os.path.join(US.DIR, SID7, "theme.py"), "w", encoding="utf-8") as fh:
        fh.write(MEM7)
    with open(os.path.join(US.DIR, SID7, "request.json"), "w", encoding="utf-8") as fh:
        json.dump({"id": SID7, "name": "ZZ Warn Hold", "niche": "test", "notes": "", "files": [], "status": "running", "stage": "build",
                   "pct": 60, "detail": "", "created": 1.0}, fh)
    r7 = US.read(SID7)
    TW = getattr(RP, "template_warnings", None)
    w7 = [w for w in (TW(r7) if TW else []) if "`hold`" in w]
    named7 = sorted({re.match(r"\w+", w).group(0) for w in w7})
    ok(TW is not None and named7 == ["zzwarnhold_chapter", "zzwarnhold_count"] and all("`life`" in w and "`hold_s`" in w for w in w7),
       f"app.reaper template_warnings: a reaped template's own numeric hold (a chapter card's hold=2.0, a counter's hold=3) is named "
       f"with `life` / `hold_s` - never one drawn for a Hold (hold_span, K.hold), a NICHE MATCH copy of gta_reveal_cards (hold=0) or "
       f"hold_s / life ({named7}; {w7[:1]})")
    ok(RP.check(r7, need_preview=False) == [], "  never a refusal: check() finds nothing (done never waits on a warning)")
    out7 = io.StringIO()
    with contextlib.redirect_stdout(out7):
        try:
            RP.main(["check", SID7])
        except SystemExit:
            pass
    lines7 = [x for x in out7.getvalue().splitlines() if x.startswith("WARNING: ")]
    ok(sorted(re.match(r"WARNING: (\w+)", x).group(1) for x in lines7) == ["zzwarnhold_chapter", "zzwarnhold_count"]
       and all("`life`" in x for x in lines7) and "precision protocol:" in out7.getvalue(),
       f"  `python -m app.reaper check <id>` prints them as WARNING lines, the precision protocol after them ({lines7[:1]})")
    # (2026-11-16, the review of fd9c5e9: show's printed flow ends with `done`, never `check` - a reap that passed done at once never
    # saw them) done prints the same lines and still finishes the style (its own checks pass here: stand-ins)
    out7d, cp7 = io.StringIO(), (RP.check, RP.precision)
    RP.check, RP.precision = (lambda r, need_preview=True: []), (lambda r: [])
    try:
        with contextlib.redirect_stdout(out7d):
            try:
                RP.main(["done", SID7])
            except SystemExit:
                pass
    finally:
        RP.check, RP.precision = cp7
    lines7d = [x for x in out7d.getvalue().splitlines() if x.startswith("WARNING: ")]
    SK7 = open(os.path.join(ROOT, ".claude", "skills", "video-reaper", "SKILL.md"), encoding="utf-8").read()
    ok(sorted(re.match(r"WARNING: (\w+)", x).group(1) for x in lines7d) == ["zzwarnhold_chapter", "zzwarnhold_count"]
       and US.read(SID7)["status"] == "ready" and "`check <id>` (and `done <id>`) warns" in SK7,
       f"  `python -m app.reaper done <id>` prints the same WARNING lines (show's flow ends with done, never check) and still "
       f"finishes the style - never a refusal; the skill says so ({lines7d[:1]})")
    ok("`hold` is reserved" in SK7 and "`life` or `hold_s`" in SK7 and "warns on a numeric `hold`" in SK7,
       "the video-reaper skill's build rules: `hold` is reserved - a template's own seconds on screen are `life` or `hold_s` (check warns)")
except Exception as e:                                               # noqa: BLE001
    ok(False, f"app.reaper check's hold warning: {type(e).__name__}: {e}")
finally:
    US.DIR = US_DIR0
    US._LOADED.pop(SID7, None)
    sys.modules.pop(f"user_style_{SID7}", None)
    shutil.rmtree(TMP7, ignore_errors=True)

print(f"\n{N['ok']} ok, {N['bad']} failed")
sys.exit(1 if N["bad"] else 0)
