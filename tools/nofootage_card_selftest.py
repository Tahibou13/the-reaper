"""A shot the footage search found nothing for never shows its SEARCH WORDS - or any words of its own - as a card (2026-11-16, bug
mwjmxkk5 part 3b; 2026-11-23, the owner's yacht video and channel-test item 7: no card of words at all).

studio.plan_gemini.finish copied a shot's first search into its must_show when the planner wrote no caption (a split piece: the
names said over it + its parent's noun - its own first search), and studio.hf_build drew that must_show as the full-screen card
of a shot that ends with no footage: a GTA 6 video's news line read "Bloomberg report GTA 6 delay". The 11-16 fix drew the
narrator's line instead - and the planner's caption, which was a description of the footage to find ("Wikipedia page for
recreational trawler design", in the owner's video). Since 2026-11-23 a footage shot with no footage is never a card of words
at all: the picture next to it is held, else the card before runs on, else the style's backdrop loop (tools/no_footage_selftest.py).
must_show keeps its meaning for the footage (the picture check, fetch's names and places, the review, GTA 6 place read it). Now:

    .venv\\Scripts\\python.exe tools\\nofootage_card_selftest.py      -> "ALL OK (N checks)" or the failed checks (exit 1)

1. the member's GTA 6 lines (bug mwjmxkk5 part 3's repro: plan_gemini.prepare + finish, every shot 'nothing found',
   hf_build.build): must_show is what it was (the footage checks read it), the copied ones marked "ms_search"; on the page no card,
   and no shot's must_show, search or line
2. a plain non-GTA video: the same
3. a plan made before the fix (no "ms_search"): a must_show that is a search, a split piece's own search, finish's "establishing",
   the planner's caption, a one-word title, a French video - none of them on the page
4. nothing in hf_build can draw a footage description or a line as a card (no_footage_words, line_words, card_words gone)
5. What's new: the 11-16 Fix: entry stays in the Fix block's head run (the next push's own Fix entry may sit above it), plain words
6. a plan made after the fix (finish's "ms_marked"): the same, also after review redo put a caption among its searches
7. a plan made before the fix: after list mode (queries_planned) or a redo (plan_before_redo.json) rewrote its searches
9. a plan made after the fix whose planner wrote every caption (no shot marked): merge's 'no footage' rows + the real review
   redo - no caption on the page, before or after the redo
10. a plan made before the fix with its planners' answer saved beside it (plan_parts/raw.json, Gemini's plan_parts/gemini), and
   a render part of it: no caption on the page
(sections 4 and 8 of the 11-16 suite tested the line's words of a card - gone with the card)
No network, no model: a temp projects folder - this PC's projects are never read or written."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, html, io, json, os, re, shutil, socket, sys, tempfile, wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
except Exception:                                              # noqa: BLE001
    pass
TMP = tempfile.mkdtemp(prefix="yta_nofootage_card_selftest_")
os.environ.update(YTA_GEMKEYS_ENV=os.path.join(TMP, "_none.env"), YTA_GEMKEYS_DIR=os.path.join(TMP, "_gemkeys"))


def _no_net(*a, **k):
    raise RuntimeError("a network call in the no-footage card selftest")


socket.socket.connect = _no_net
from studio import plan_gemini as PG, hf_build as HB, gate as G   # noqa: E402

N, BAD = [0], []


def ok(cond, what, more=""):
    N[0] += 1
    if cond:
        print(f"  ok  {what}")
    else:
        BAD.append(what)
        print(f"FAIL  {what}" + (f"\n      {more}" if more else ""))


NONE = {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0, "searched": 1763300000}


def project(slug, sents, lang=None):
    """projects/<slug> in the temp folder: words.json (a word every 0.36 s, 0.5 s between sentences), a silent voice-over and
    job.json -> (its words, the raw planner shots at their sentences' starts, the duration)"""
    pd = os.path.join(TMP, "projects", slug)
    shutil.rmtree(pd, ignore_errors=True)
    os.makedirs(pd)
    words, raw, t = [], [], 0.0
    for text, shot in sents:
        if shot is not None:
            raw.append(dict(shot, start=round(t, 2), kind=shot.get("kind", "video"), overlays=[]))
        for w in text.split():
            words.append({"w": w, "s": round(t, 2), "e": round(t + 0.32, 2)})
            t += 0.36
        t += 0.5
    dur = round(t, 2)
    wav = os.path.join(pd, "voice.wav")
    with wave.open(wav, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(16000); wf.writeframes(b"\0\0" * int(16000 * dur))
    json.dump(dict({"words": words, "duration": dur, "audio": wav}, **({"language": lang} if lang else {})),
              open(os.path.join(pd, "words.json"), "w", encoding="utf-8"))
    json.dump({"options": {}}, open(os.path.join(pd, "job.json"), "w", encoding="utf-8"))
    return words, raw, dur


def planned(slug, raw, subject):
    """plan_gemini.prepare + finish (the repairs both planners go through) -> plan.json"""
    with contextlib.redirect_stdout(io.StringIO()):
        P = PG.prepare(slug, style=None, subject=subject, log=lambda *a: None)
        PG.finish(slug, P, json.loads(json.dumps(raw)), log=lambda *a: None)
    return json.load(open(os.path.join("projects", slug, "plan.json"), encoding="utf-8"))


def norm(t):
    return re.findall(r"[^\W_]+", str(t or "").lower())


def a_search(text, shot):
    """the words are one of the shot's searches, or all inside one of them"""
    c = set(norm(text))
    return bool(c) and any(c <= set(norm(q)) for q in shot.get("queries") or [])


def ends(plan, dur):
    S = sorted(plan["shots"], key=lambda s: s["start"])
    return {s["id"]: (S[k + 1]["start"] if k + 1 < len(S) else dur + 0.4) for k, s in enumerate(S)}


def built(slug, plan):
    """every shot 'nothing found' (fetch's own entry) -> hf_build.build -> (the page's visible text, the ids of its card elements,
    plan.json the same bytes after the build)"""
    pd = os.path.join("projects", slug)
    json.dump(plan, open(os.path.join(pd, "plan.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    json.dump({str(s["id"]): dict(NONE) for s in plan["shots"]}, open(os.path.join(pd, "sources.json"), "w", encoding="utf-8"))
    before = open(os.path.join(pd, "plan.json"), "rb").read()
    shutil.rmtree(os.path.join(pd, "hf"), ignore_errors=True)
    with contextlib.redirect_stdout(io.StringIO()):
        HB.build(slug)
    page = open(os.path.join(pd, "hf", "index.html"), encoding="utf-8").read()
    body = re.sub(r"<(style|script)\b.*?</\1>", " ", page, flags=re.S | re.I)
    vis = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", body)).split())
    return vis, [int(x) for x in re.findall(r'<div id="s(\d+)" class="clip card"', page)], \
        open(os.path.join(pd, "plan.json"), "rb").read() == before


def no_words(name, slug, plan, words, dur, more=""):
    """the page of a video whose every shot found nothing: no card, and no shot's must_show, search (3+ words) or line (any 4 words
    of it in a row) anywhere on it; plan.json untouched -> the page's visible text"""
    vis, cs, same = built(slug, json.loads(json.dumps(plan)))
    vw, end, leaks = norm(vis), ends(plan, dur), []
    runs = {tuple(vw[i:i + 4]) for i in range(len(vw) - 3)}
    for s in plan["shots"]:
        for t in [s.get("must_show")] + [q for q in list(s.get("queries") or []) + list(s.get("queries_planned") or [])
                                         if len(norm(q)) >= 3]:
            if t and str(t).strip() and re.search(r"(?<!\w)" + re.escape(str(t).strip()) + r"(?!\w)", vis):
                leaks.append((s["id"], t))
        ln = norm(" ".join(w["w"] for w in words if s["start"] - 0.05 <= w["s"] < end[s["id"]]))
        hit = next((" ".join(ln[i:i + 4]) for i in range(len(ln) - 3) if tuple(ln[i:i + 4]) in runs), None)
        if hit:
            leaks.append((s["id"], f"its line: {hit}"))
    ok(not cs and not leaks and same,
       f"{name}: no card on the page, and no shot's must_show, search or line on it; plan.json untouched (cards {cs}, words "
       f"{leaks[:4]}, plan.json {'the same' if same else 'WRITTEN'})" + more)
    return vis


os.chdir(TMP)
try:
    # ------------------------------------------------------------------------------------------------------------------------
    print("1. the member's GTA 6 lines (part 3's repro): finish, every shot 'nothing found', hf_build")
    SL = "_nfc_gta"
    SENTS = [  # (sentence, the raw planner shot that starts on it - None = no new shot) - bug mwjmxkk5 part 3's repro.py
        ("Vice City is back, and it looks unreal.",
         {"queries": ["GTA 6 Vice City skyline", "Vice City trailer aerial", "GTA 6 trailer 2 city"], "must_show": ""}),
        ("Lucia walks out of prison, and nobody is waiting for her.",
         {"queries": ["GTA 6 Lucia prison release", "Lucia trailer 1 prison", "GTA 6 Lucia"]}),                    # no must_show
        ("Jason picks her up outside the gates in a beat up car with no plates on it.",
         {"queries": ["GTA 6 Jason car prison gates", "GTA 6 trailer 1 car", "Leonida road night"],
          "must_show": "A beat-up car outside the prison gates"}),                                               # split in 3
        ("They drive south through Grassrivers past the airboats and the sleeping gators all night long.", None),
        ("By midnight they reach a cheap motel near Port Gellhorn right on the edge of the Keys.", None),
        ("Analysts at Bloomberg reported the delay to next fall last week.",
         {"queries": ["Bloomberg report GTA 6 delay", "GTA 6 delay news", "Take-Two earnings GTA 6"], "must_show": ""}),
        ("In GTA 5, the summit of Mount Gordo was the highest point.",
         {"queries": ["GTA 5 Mount Gordo summit", "GTA V mountain top", "Mount Gordo"],
          "must_show": "Mount Gordo summit view, close-up"}),
        ("Fans have counted more than seven hundred secrets already.",
         {"queries": ["GTA 6 easter eggs secrets", "GTA 6 hidden details", "GTA 6 fan theories"], "must_show": ""}),
        ("Nobody knows how much the whole project really cost.",
         {"queries": ["GTA 6 development budget", "most expensive game ever made", "GTA 6 budget cost"]})]
    words, raw, dur = project(SL, SENTS)
    plan = planned(SL, raw, "GTA 6")
    for s in plan["shots"]:                                        # (the repro's GTA 5 label pill, as a GTA style's plan holds it)
        if abs(s["start"] - raw[4]["start"]) < 0.01:
            s["template"] = {"type": "gta_countdown_caption", "tag": "GTA 5 · MOUNT GORDO", "pos": "top"}
    by = {s["id"]: s for s in plan["shots"]}
    # must_show keeps its meaning for the footage: what finish wrote before the fix (part 3's repro, origin/main), shot for shot
    OLD = {1: "GTA 6 Vice City skyline", 2: "GTA 6 Lucia prison release", 3: "A beat-up car outside the prison gates",
           4: "Grassrivers prison gates", 5: "Port Gellhorn Keys prison gates", 6: "Bloomberg report GTA 6 delay",
           7: "Mount Gordo summit view, close-up", 8: "GTA 6 easter eggs secrets", 9: "GTA 6 development budget"}
    ok({i: s.get("must_show") for i, s in by.items()} == OLD,
       "finish writes the same must_show as before, shot for shot - the footage checks read it (its first search where the "
       "planner wrote none, a split piece's own search)", str({i: s.get("must_show") for i, s in by.items()}))
    ok(all(G.wanted(s)[:1] == [s["must_show"]] for s in by.values()),
       "...the picture check (gate.wanted) still reads it first, as before", str([G.wanted(s) for s in by.values()]))
    copied = {i for i, s in by.items() if a_search(s.get("must_show"), s)}
    ok(copied == {1, 2, 4, 5, 6, 8, 9} and {i for i, s in by.items() if s.get("ms_search")} == copied,
       f"finish marks the shots whose must_show is a search (\"ms_search\": the planner wrote no caption, a split piece's own "
       f"search) - never the planner's own caption ({sorted(copied)}, marked {sorted(i for i, s in by.items() if s.get('ms_search'))})")
    vis = no_words("the GTA 6 video", SL, plan, words, dur)
    ok("Bloomberg report GTA 6 delay" not in vis and "A beat-up car outside the prison gates" not in vis,
       "the news line's copied search and the planner's caption are both off the page (2026-11-23: no caption cards either)")

    # ------------------------------------------------------------------------------------------------------------------------
    print("2. a plain non-GTA video: the same")
    SL2 = "_nfc_iowa"
    SENTS2 = [("The USS Iowa was the fastest battleship ever built.",
               {"queries": ["USS Iowa battleship at sea", "Iowa class battleship", "battleship ocean"], "must_show": ""}),
              ("In 1944, she squeezed through the Panama Canal with only inches to spare.",
               {"queries": ["USS Iowa Panama Canal transit", "Panama Canal locks battleship", "Panama Canal"]}),
              ("Her nine guns could hit a target twenty miles away.",
               {"queries": ["Iowa class 16 inch guns firing", "battleship guns firing", "naval gunfire"],
                "must_show": "Nine sixteen-inch guns firing a broadside"})]
    words2, raw2, dur2 = project(SL2, SENTS2)
    plan2 = planned(SL2, raw2, "USS Iowa")
    ok([s.get("must_show") for s in plan2["shots"]] == ["USS Iowa battleship at sea", "USS Iowa Panama Canal transit",
                                                       "Nine sixteen-inch guns firing a broadside"],
       f"must_show as before ({[s.get('must_show') for s in plan2['shots']]})")
    no_words("the USS Iowa video", SL2, plan2, words2, dur2)

    # ------------------------------------------------------------------------------------------------------------------------
    print("3. a plan made before the fix (no \"ms_search\"): nothing of any shot on the page")
    SL3 = "_nfc_old"
    SENTS3 = [("Vice City is back, and it looks unreal.",
               {"queries": ["GTA 6 footage", "GTA 6 b-roll"], "must_show": "establishing"}),       # finish's opening shot
              ("Jason picks her up outside the gates in a beat up car with no plates on it.",
               {"queries": ["GTA 6 Jason car prison gates", "GTA 6 trailer 1 car"],
                "must_show": "A beat-up car outside the prison gates"}),
              ("By midnight they reach a cheap motel near Port Gellhorn right on the edge of the Keys.",
               {"queries": ["Port Gellhorn Keys prison gates", "GTA 6 trailer 1 car"],                # a split piece's own search
                "must_show": "Port Gellhorn Keys prison gates"}),
              ("Analysts at Bloomberg reported the delay to next fall last week.",
               {"queries": ["Bloomberg report GTA 6 delay", "GTA 6 delay news"], "must_show": "Bloomberg report GTA 6 delay"}),
              ("Nobody knows how much the whole project really cost.",                                # a redo's searches
               {"queries": ["GTA 6 development budget b-roll", "most expensive game ever made drone footage",
                            "GTA 6 budget cost stock footage 4k"], "must_show": "GTA 6 development budget"}),
              ("Then they reach Abilene before dawn.", {"queries": ["Abilene"], "must_show": "Abilene"})]
    words3, raw3, dur3 = project(SL3, SENTS3)
    plan3 = {"subject": "GTA 6", "da": {"accent": "#F5A524", "background": "#0B1220", "text": "#FFFFFF"}, "captions": False,
             "shots": [dict(s, id=k + 1) for k, s in enumerate(raw3)]}
    no_words("a plan made before the fix (a copied search, a split piece's, 'establishing', a caption, a one-word title)", SL3,
             plan3, words3, dur3)
    SL4 = "_nfc_fr"
    SENTS4 = [("La tour Eiffel brille chaque nuit au-dessus de Paris.",
               {"queries": ["Eiffel Tower Paris night", "Paris skyline night"], "must_show": "Eiffel Tower Paris night"}),
              ("Le Louvre accueille des millions de visiteurs chaque année.",
               {"queries": ["Louvre pyramid Paris", "Louvre museum crowd"], "must_show": "Le musée du Louvre et sa pyramide",
                "must_show_en": "The Louvre museum and its pyramid"})]
    words4, raw4, dur4 = project(SL4, SENTS4, lang="fr")
    plan4 = {"subject": "Paris", "da": {"accent": "#F5A524", "background": "#0B1220", "text": "#FFFFFF"}, "captions": False,
             "shots": [dict(s, id=k + 1) for k, s in enumerate(raw4)]}
    vis4 = no_words("a French video", SL4, plan4, words4, dur4)
    ok("The Louvre museum and its pyramid" not in vis4, "  ...nor its English must_show")

    # ------------------------------------------------------------------------------------------------------------------------
    print("4. nothing in hf_build can draw a footage description or a line as a card")
    gone = [n for n in ("no_footage_words", "line_words", "card_words", "ms_search", "planned_captions", "_is_piece") if hasattr(HB, n)]
    ok(not gone, f"no_footage_words, line_words, card_words, ms_search, planned_captions, _is_piece are gone ({gone or 'all gone'})")

    # ------------------------------------------------------------------------------------------------------------------------
    print("5. What's new")
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    is_fix = lambda x: str(x.get("title", "")).startswith(("Fix:", "Fixes:"))

    def wn_ok(wn):
        """the entry's place and words in this What's new list -> (ok, where it sits). (2026-11-16 review 2) in the Fix block's head
        run, above part 1's entry - newer Fix entries may sit above it: the next push's own Fix entry at the head of the Fix block
        must never break this suite (gta6_selftest's rule)"""
        ids = [x.get("id") for x in wn]
        e = next((x for x in wn if x.get("id") == "2026-11-16-search-words-card"), {})
        fix = next((j for j, x in enumerate(wn) if is_fix(x)), -1)
        i = ids.index(e["id"]) if e else -1
        p1 = ids.index("2026-11-16-gta6-whole-picture") if "2026-11-16-gta6-whole-picture" in ids else -1
        txt = json.dumps(e, ensure_ascii=False)
        # (2026-11-17, the rebase on main) V5 stays on top - only a newer major release above it (Smart finder's unlock), never a
        # Fix or a V5.1 point entry: gta6_selftest's _wv5top
        v5 = ids.index("2026-11-16-v5") if "2026-11-16-v5" in ids else -1
        v5top = v5 >= 0 and all(not str(x.get("title", "")).startswith(("Fix:", "Fixes:", "V5.1")) for x in wn[:v5])
        return (bool(e and v5top and str(e.get("title", "")).startswith("Fix:") and 0 <= fix <= i < p1
                     and all(is_fix(x) for x in wn[fix:i + 1]) and len(e.get("items") or []) == 1 and e.get("try")
                     and re.search(r"search", txt) and re.search(r"\bcard\b", txt) and re.search(r"narrator", txt)
                     and not any(x in txt for x in (".py", "studio.", "/api/", "--", "must_show", "ms_search"))),
                f"{e.get('id')} at {i}, the Fix block starts at {fix}")
    good, at = wn_ok(wn)
    ok(good, "What's new: a Fix: entry of its own in the Fix block's head run, above part 1's (newer Fix entries may sit above it; V5 "
       "stays on top - only a newer major release above it): a shot the search found nothing for no longer shows its search words "
       "as a card - the narrator's words - in plain words", at)
    # (2026-11-16 review 2) the next push puts its own Fix entry at the head of the Fix block: that must never break this suite
    nxt = json.loads(json.dumps(wn))
    nxt.insert(next((j for j, x in enumerate(nxt) if is_fix(x)), len(nxt)),
               {"id": "2026-11-17-next-fix", "date": "2026-11-17", "title": "Fix: the next push's own fix", "items": ["It works now."],
                "try": "Nothing to do."})
    good, at = wn_ok(nxt)
    ok(good, "...the next push's own Fix entry at the head of the Fix block never breaks this check", at)

    # ------------------------------------------------------------------------------------------------------------------------
    # (2026-11-16 review of part 3b) 6.-7.: a plan made after the fix trusts finish's marks; a plan made before still finds its
    # copied search after list mode / a redo rewrote its searches - on the page now: none of it
    from studio import review as RV

    def redo_empty(slug, plan, words, dur):
        """review.redo on shots that have no footage: plan_before_redo.json once, then _empty_searches only (its rest = [] -
        review.py), as the redo writes them"""
        bk = os.path.join("projects", slug, "plan_before_redo.json")
        if not os.path.exists(bk):
            json.dump(plan, open(bk, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        end = ends(plan, dur)
        for s in plan["shots"]:
            s["queries"] = list(dict.fromkeys(RV._empty_searches(plan, s, words, end[s["id"]])))[:6] or s["queries"]
        return plan

    def unmarked(plan):
        """the same plan as finish wrote it before the fix (review_cards/refinish.py: only the marks differ)"""
        plan = json.loads(json.dumps(plan))
        plan.pop("ms_marked", None)
        for s in plan["shots"]:
            s.pop("ms_search", None)
        return plan

    print("6. a plan made after the fix: finish's marks; nothing of any shot on the page - a redo too")
    SL6 = "_nfc_new"
    SENTS6 = [("A farmer near Hoxne found almost fifteen thousand gold coins.",
               {"queries": ["Hoxne Hoard coins British Museum", "Roman gold coins hoard"], "must_show": "Hoxne Hoard coins"}),
              ("Archaeologists dated them to the reign of Honorius.",
               {"queries": ["Roman coins archaeologists dating", "Roman emperor Honorius coin"]}),             # no caption
              ("Today the hoard sits in a gallery of the British Museum.",
               {"queries": ["British Museum Roman Britain gallery", "British Museum interior"], "must_show": "British Museum gallery"}),
              ("The record for the lowest toll still belongs to Richard Halliburton, who swam the whole canal.",
               {"queries": ["Richard Halliburton swim Panama Canal", "Richard Halliburton Panama Canal", "Richard Halliburton"]})]
    words6, raw6, dur6 = project(SL6, SENTS6)
    plan6 = planned(SL6, raw6, "Hoxne Hoard")
    by6 = {s["id"]: s for s in plan6["shots"]}
    ok(plan6.get("ms_marked") is True and sorted(by6) == [1, 2, 3, 4]
       and [bool(by6[i].get("ms_search")) for i in (1, 2, 3, 4)] == [False, True, False, True],
       f"finish marks the plan (\"ms_marked\") and every copied search - the planner's captions stay unmarked "
       f"({plan6.get('ms_marked')!r}, {[(i, by6[i].get('must_show'), bool(by6[i].get('ms_search'))) for i in sorted(by6)]})")
    no_words("a plan made after the fix (its captions inside its searches)", SL6, plan6, words6, dur6)
    no_words("...the same plan with no \"ms_marked\"", SL6, {k: v for k, v in plan6.items() if k != "ms_marked"}, words6, dur6)
    plan6r = redo_empty(SL6, json.loads(json.dumps(plan6)), words6, dur6)
    no_words("...after review redo wrote its empty shots' searches (the captions among them)", SL6, plan6r, words6, dur6)

    print("7. a plan made before the fix (no marks): after list mode or a redo rewrote its searches")
    SL7 = "_nfc_list_old"
    SENTS7 = [("Number three. The Arksen 85 can cross any ocean on its own fuel.",
               {"queries": ["Expedition yacht Arksen 85 ocean crossing", "Arksen 85 explorer yacht", "explorer yacht at sea"],
                "must_show": ""}),
              ("Number two. The La Datcha carries a helicopter and two submarines.",
               {"queries": ["Expedition yacht La Datcha helicopter deck", "La Datcha SeaXplorer 77", "yacht helicopter landing"],
                "must_show": ""}),
              ("Number one. The Octopus has its own hospital and a submarine dock.",
               {"queries": ["Expedition yacht Octopus submarine dock", "Octopus superyacht Paul Allen", "superyacht submarine"],
                "must_show": ""})]
    words7, raw7, dur7 = project(SL7, SENTS7)
    plan7 = unmarked(planned(SL7, raw7, "Expedition yachts"))
    by7 = {s["id"]: s for s in plan7["shots"]}
    rew = [i for i, s in by7.items() if s.get("queries_planned") and not a_search(s.get("must_show"), s)]
    ok(plan7.get("list") and rew, f"list mode rewrote the searches its must_show was copied from - the planner's kept as "
                                  f"queries_planned ({[(i, by7[i]['must_show'], by7[i]['queries']) for i in rew]})")
    no_words("a list video made before the fix", SL7, plan7, words7, dur7)
    SL8 = "_nfc_redo_old"
    SENTS8 = [("Lake Tahoe holds enough water to cover all of California.",
               {"queries": ["Lake Tahoe drone footage", "Lake Tahoe aerial b-roll"], "must_show": ""}),
              ("Rents in Miami are on the rise, Bloomberg reported.",
               {"queries": ["Miami rent prices on the rise", "Miami apartment towers stock footage"], "must_show": ""}),
              ("Its ski resorts fill up every single winter.",
               {"queries": ["Lake Tahoe ski resort b-roll", "ski resort snow slopes"], "must_show": ""}),
              ("Thousands of workers drive in from Abilene every single day.",                       # the planner's own caption
               {"queries": ["Stargate Abilene construction site workers", "data center construction crane"],
                "must_show": "Construction workers at the Stargate Abilene site"})]
    words8, raw8, dur8 = project(SL8, SENTS8)
    plan8 = unmarked(planned(SL8, raw8, "Lake Tahoe"))
    plan8 = redo_empty(SL8, plan8, words8, dur8)
    by8 = {s["id"]: s for s in plan8["shots"]}
    cap8 = next((i for i, s in by8.items() if s.get("must_show") == "Construction workers at the Stargate Abilene site"), None)
    ok(cap8 and all(not a_search(s.get("must_show"), s) for i, s in by8.items() if i != cap8) and a_search(by8[cap8]["must_show"],
                                                                                                         by8[cap8]),
       f"review redo of the empty shots replaced their searches - the stock / filler words of the copied ones gone, the planner's "
       f"caption written in as it is ({[(i, by8[i]['must_show'], by8[i]['queries']) for i in sorted(by8)]})")
    no_words("...a plan made before the fix, after its redo", SL8, plan8, words8, dur8)

    # ------------------------------------------------------------------------------------------------------------------------
    # (2026-11-16 review 2) 9.-10.: through the real review flow - a plan made after the fix that has no copied search at all (only
    # "ms_marked" tells it is new), and a plan made before whose planners' answer is saved
    print("9. a plan made after the fix, every caption the planner's (no shot marked): merge's 'no footage' rows + review redo")
    SL9 = "_nfc_new_redo"
    SENTS9 = [("Thousands of construction workers drive in every day from Abilene and the towns around it.",
               {"queries": ["Stargate Abilene construction workers", "Abilene Texas construction workers site"],
                "must_show": "Construction workers at Stargate Abilene site"}),
              ("Eight giant buildings will hold hundreds of thousands of Nvidia chips.",
               {"queries": ["Nvidia GPU data center", "Nvidia chips server rack"],
                "must_show": "Nvidia AI chips inside a data center hall"}),
              ("The halls are cooled by a closed loop of water.",
               {"queries": ["Stargate Abilene data center cooling", "data center closed loop liquid cooling"],
                "must_show": "Stargate Abilene data center halls and water cooling"}),
              ("Next door, B-1 bombers still take off from Dyess Air Force Base.",
               {"queries": ["Dyess Air Force Base B-1 bomber", "B-1B Lancer takeoff footage"],
                "must_show": "B-1 bombers at Dyess Air Force Base"})]
    words9, raw9, dur9 = project(SL9, SENTS9)
    plan9 = planned(SL9, raw9, "Stargate Abilene")
    cap9 = {s["id"]: s.get("must_show") for s in plan9["shots"]}
    ok(plan9.get("ms_marked") is True and sorted(cap9.values()) == sorted(x[1]["must_show"] for x in SENTS9)
       and not any(s.get("ms_search") for s in plan9["shots"]),
       f"finish marks the plan, and no shot: the planner wrote every caption ({plan9.get('ms_marked')!r}, {cap9})")
    no_words("the planner's captions, before the redo", SL9, plan9, words9, dur9)
    os.makedirs(os.path.join("projects", SL9, "review"), exist_ok=True)
    json.dump(sorted(cap9), open(os.path.join("projects", SL9, "review", "nofile.json"), "w", encoding="utf-8"))
    with contextlib.redirect_stdout(io.StringIO()):
        RV.merge(SL9, quiet=True)
        redone9 = RV.redo(SL9, fetch=False)
    plan9r = json.load(open(os.path.join("projects", SL9, "plan.json"), encoding="utf-8"))
    in9 = sorted(s["id"] for s in plan9r["shots"] if a_search(s.get("must_show"), s))
    ok(sorted(redone9 or []) == sorted(cap9) and in9 and plan9r.get("ms_marked") is True
       and {s["id"]: s.get("must_show") for s in plan9r["shots"]} == cap9,
       f"merge's 'no footage' rows -> review redo searched every shot again: the caption itself among the searches of shots {in9}, "
       f"must_show as it was ({[(s['id'], s['queries']) for s in plan9r['shots']]})")
    no_words("...and after the redo", SL9, plan9r, words9, dur9)

    print("10. a plan made before the fix, its planners' answer saved beside it")
    SL10 = "_nfc_old_saved"
    SENTS10 = [("Jaws made the great white the most feared animal on the planet.",
                {"queries": ["Jaws 1975 film poster", "Jaws movie great white"], "must_show": "Jaws (1975) film poster"}),
               ("Scalloped hammerheads gather in schools of hundreds off the Galapagos.",
                {"queries": ["Scalloped hammerhead school Galapagos", "hammerhead shark school"],
                 "must_show": "Scalloped hammerhead school, Galapagos"}),
               ("A great white can leap clean out of the water to catch a seal.",               # no caption: its search copied
                {"queries": ["Great white shark breach seal", "great white breach slow motion"], "must_show": ""}),
               ("Off South Africa the same jump happens every winter morning.",                 # a caption = shot 3's copied search
                {"queries": ["Great white shark breach seal South Africa", "Seal Island False Bay"],
                 "must_show": "Great white shark breach seal"})]
    words10, raw10, dur10 = project(SL10, SENTS10)
    plan10 = unmarked(planned(SL10, raw10, "Great white"))
    by10 = {s["id"]: s for s in plan10["shots"]}
    ok(sorted(by10) == [1, 2, 3, 4] and by10[3].get("must_show") == "Great white shark breach seal"
       and all(a_search(s.get("must_show"), s) for s in by10.values()),
       f"a plan as finish wrote it before the fix: every must_show sits in one of its searches - the planner's captions too "
       f"({[(i, s.get('must_show'), s.get('queries')) for i, s in sorted(by10.items())]})")
    no_words("no answer saved beside it", SL10, plan10, words10, dur10)
    pd10 = os.path.join("projects", SL10)
    os.makedirs(os.path.join(pd10, "plan_parts"), exist_ok=True)
    json.dump({"shots": raw10}, open(os.path.join(pd10, "plan_parts", "raw.json"), "w", encoding="utf-8"))
    no_words("the planners' answer (plan_parts/raw.json) beside it", SL10, plan10, words10, dur10)
    shutil.rmtree(os.path.join(pd10, "plan_parts"))
    os.makedirs(os.path.join(pd10, "plan_parts", "gemini"))
    json.dump(raw10, open(os.path.join(pd10, "plan_parts", "gemini", "0123456789abcdef.json"), "w", encoding="utf-8"))
    no_words("...Gemini's answer (plan_parts/gemini) beside it", SL10, plan10, words10, dur10)
    pd10p = pd10 + "_p1"
    shutil.rmtree(pd10p, ignore_errors=True)
    os.makedirs(pd10p)
    for f in ("words.json", "job.json"):
        shutil.copy(os.path.join(pd10, f), os.path.join(pd10p, f))
    no_words("...a render part of it", SL10 + "_p1", plan10, words10, dur10)
finally:
    os.chdir(ROOT)
    shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)" if not BAD else f"{len(BAD)} FAILED of {N[0]}")
sys.exit(1 if BAD else 0)
