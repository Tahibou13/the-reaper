"""offline checks of studio.subjectpool (the subject's own photos, found once per video) and fetch's archive / subject-word rules,
and the place gazetteer's towns (library/maps/geo/towns15000.json - tools/place_towns_selftest.py has the full place checks).
No network, no picture-check model: Pool.score is replaced by fixed matches, Wikipedia / Commons by fixed answers.

  python tools/subjectpool_selftest.py [--sp=<a copy of studio/subjectpool.py>]   (--sp: that file instead of the real one)
"""
import importlib.util, json, os, shutil, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); os.chdir(ROOT)
_SPP = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--sp=")), "")
if _SPP:
    import studio
    _spec = importlib.util.spec_from_file_location("studio.subjectpool", _SPP)
    _m = importlib.util.module_from_spec(_spec)
    _m.__file__ = os.path.join(ROOT, "studio", "subjectpool.py")      # (its data: the real library/)
    sys.modules["studio.subjectpool"] = _m
    studio.subjectpool = _m
    _spec.loader.exec_module(_m)
    _m.__file__ = os.path.join(ROOT, "studio", "subjectpool.py")
from studio import subjectpool as SP, review as RV

N, BAD = 0, 0


def ok(c, what):
    global N, BAD
    N += 1
    if not c:
        BAD += 1
    print(("  ok  " if c else "FAIL ") + what)


# the subject's distinctive word
ok(SP.subject_word("Great Molasses") == "molasses", "'Great Molasses' -> 'molasses' (with 'great' fetch dropped 6 of 8 real hits)")
ok(SP.subject_word("USS Iowa") == "iowa" and SP.subject_word("Titanic") == "titanic" and SP.subject_word("Nordhavn") == "nordhavn",
   "USS Iowa -> iowa, Titanic, Nordhavn as they are")
ok(SP.subject_word("Great War") == "great" and SP.subject_word("") == "", "all-common words: the first one; none: ''")

# the era from the years said
W = lambda *ws: [{"w": w} for w in ws]
ok(SP.era(W("On", "January", "15,", "1919,", "in", "1915", "and", "1925.")) == "archive", "years 1915-1925 -> archive")
ok(SP.era(W("In", "1919", "and", "again", "in", "2023,")) == "modern", "a year after 1960 -> modern")
ok(SP.era(W(*("1944 1944 1945 1947 1949 1951 1953 1954 1957 1957".split()))) == "archive",
   "a 1944-1957 story (test 10: B-29 -> Tu-4 -> Sputnik) is archive - 1950s newsreels are black-and-white too")
ok(SP.era(W("no", "year", "here")) == "modern", "no year said -> modern")
ok(SP.era(W("1919"), {"archive": False}) == "modern" and SP.era(W("2020"), {"archive": True}) == "archive",
   "plan.json 'archive' true / false decides")
ok(SP.years(W("1919,", "1919.", "1925")) == [1919, 1925], "years: each once, in order")

# a search hit must name the subject, not just share one word
aw = ["great", "molasses", "flood"]
ok(not SP._names_it("file:heisey glass (1776 kalonyal molasses bottle) (1906-1909).jpg", aw, "molasses", ["1919"]),
   "'molasses' alone (a 1906 glass molasses bottle) is not the Molasses Flood")
ok(SP._names_it("file:molasses flood historical marker.jpg", aw, "molasses", ["1919"]), "'Molasses Flood' in the title: kept")
ok(SP._names_it("file:molassesdisaster.jpg boston, 1919 molasses tank", aw, "molasses", ["1919"]),
   "the subject word + a year said: kept")

# the subject's Wikipedia article must name it (2026-11-04 test 12: "Savic C-Series", an Australian electric motorcycle with no
# article, became the search's top hit "List of Saved by the Bell episodes" - an article's own images skip the photo check)
nw = SP.name_words
ok(nw("Savic C-Series") == ["savic"], f"'Savic C-Series' -> its brand ('C-Series' is a version): {nw('Savic C-Series')}")
ok(nw("Boeing B-29 Superfortress") == ["boeing", "b29", "superfortress"] and nw("Tu-4") == ["tu4"]
   and nw("B" + chr(0x2011) + "29 bomber") == ["b29"], "a model code is one word (b29, tu4, any hyphen); 'bomber' is a kind")
ok(nw("Great Molasses Flood") == ["molasses"] and nw("Sputnik 1") == ["sputnik"]
   and nw("Francisco Franco") == ["francisco", "franco"] and nw("Mercury Marine") == ["mercury", "marine"],
   "real names: molasses / sputnik / francisco + franco / mercury + marine")
ok(nw("Octopus yacht") == ["octopus"] and nw("Arctic P yacht") == ["arctic", "p"] and nw("Savic's C-Series") == ["savic"],
   "a list entry's kind is no name, a letter of its own is ('Arctic P'), a possessive 's' is not")
ok(nw("Great War") == ["great", "war"] and nw("") == [], "all common words: all of them; none: []")

NS, SAVIC = SP.names_subject, "Savic C-Series"
ok(not NS(SAVIC, "List of Saved by the Bell episodes", "The following is a list of episodes for the NBC teen sitcom Saved by "
          "the Bell. The series premiered on August 20, 1989."), "Savic: 'List of Saved by the Bell episodes' refused")
ok(not NS(SAVIC, "Saved (TV series)", "Saved is an American medical drama television series."), "Savic: the sound-alike 'Saved' refused")
ok(not NS(SAVIC, "Airbus A220", "The Airbus A220 is a family of airliners first built by Bombardier as the C-Series."),
   "Savic: 'C-Series' alone refused")
ok(not NS(SAVIC, "2026 World Series", "The 2026 World Series was the championship series of Major League Baseball."),
   "Savic: 'Series' alone refused")
ok(NS(SAVIC, "Savic Motorcycles", "Savic Motorcycles is an Australian maker of electric motorcycles."), "Savic: its own article kept")
REAL = [("Sputnik 1", "Sputnik 1", "Sputnik 1 was the first artificial Earth satellite."),
        ("Great Molasses Flood", "Great Molasses Flood", "The Great Molasses Flood, also known as the Boston Molasses Disaster, "
                                                         "was a disaster in Boston in 1919."),
        ("Francisco Franco", "Francisco Franco", "Francisco Franco Bahamonde was a Spanish general who ruled Spain from 1939."),
        ("Boeing B-29 Superfortress", "Boeing B-29 Superfortress", "The Boeing B-29 Superfortress is an American heavy bomber."),
        ("Mercury Marine", "Mercury Marine", "Mercury Marine is a marine engine maker in Fond du Lac, Wisconsin.")]
for subj, title, lead in REAL + [("Great Molasses", *REAL[1][1:]), ("B-29 bomber", *REAL[3][1:]),
                                 ("Octopus yacht", "Octopus (yacht)", "Octopus is a 126-metre megayacht built for Paul Allen."),
                                 ("Concorde crash", "Air France Flight 4590", "Air France Flight 4590 was a charter flight. In 2000 "
                                                                              "the Concorde flying it crashed after take-off.")]:
    ok(NS(subj, title, lead), f"'{subj}' -> '{title}' kept" + (" (its lead names it)" if subj == "Concorde crash" else ""))
ok(not NS("Sputnik 1", "Sputnik 2", "Sputnik 2 was the second spacecraft in orbit, a month after Sputnik 1."),
   "'Sputnik 2' is not 'Sputnik 1' (another number in its title, though its lead says Sputnik 1)")
ok(not NS("Boeing B-29 Superfortress", "Boeing B-50 Superfortress", "The B-50 is a revision of the Boeing B-29 Superfortress."),
   "'B-50' is not 'B-29'")
ok(not NS("Francisco Franco", "Francisco Pizarro", "Francisco Pizarro was a Spanish conquistador."), "one name of two: refused")
ok(not NS("Octopus yacht", "Octopus", "An octopus is a soft-bodied, eight-limbed mollusc."), "'Octopus yacht': the animal refused")
ok(not NS("Arctic P yacht", "Victoria Island (Russia)", "Victoria Island is a small Arctic island of the Russian Federation.")
   and not NS("Arctic P yacht", "Svyataya Anna", "Svyataya Anna was the ship of a 1912 Russian Arctic expedition."),
   "'Arctic P yacht' (test 6): an Arctic island refused, another Arctic ship too (no 'P')")
ok(not NS("Yersin yacht", "List of motor yachts by length", "This list of motor yachts by length includes the Yersin yacht."),
   "a list is never the subject's article")

# the article pick: the first of the top hits that names the subject (Wikipedia / Commons faked: no network)
CALLS = []


def fake(hits, leads=None, disamb=(), commons=(), images=(), cats=(), descs=None):
    """SP._get's stand-in: the Wikipedia search answers `hits`, the leads request `leads` (None = it failed), a Commons search
    `commons` (File: titles, 1600 x 1000 each), the article's own images `images`, its Commons category `cats`, each picture's
    description `descs` ({File: title: text})"""
    def get(url, params, timeout=25):
        CALLS.append((url, dict(params)))
        if url == SP.WIKI and params.get("list") == "search":
            return {"query": {"search": [{"title": t} for t in hits]}}
        if url == SP.WIKI and "extracts" in str(params.get("prop")):
            return {} if leads is None else {"query": {"pages": {
                str(-i): {"title": t, "extract": leads.get(t, ""), **({"pageprops": {"disambiguation": ""}} if t in disamb else {})}
                for i, t in enumerate(params["titles"].split("|"))}}}
        if url == SP.WIKI and params.get("prop") == "images":
            return {"query": {"pages": {"1": {"images": [{"title": t} for t in images]}}}}
        if url == SP.COMMONS and params.get("list") == "categorymembers":
            return {"query": {"categorymembers": [{"title": t} for t in cats]}}
        if url == SP.COMMONS and params.get("list") == "search":
            return {"query": {"search": [{"title": t} for t in commons]}}
        if url == SP.COMMONS and params.get("prop") == "imageinfo":
            return {"query": {"pages": {str(i): {"title": t, "imageinfo": [{"width": 1600, "height": 1000, "mime": "image/jpeg",
                                                                            "url": f"https://upload.invalid/{i}.jpg",
                                                                            "extmetadata": {"ImageDescription": {
                                                                                "value": (descs or {}).get(t, "")}}}]}
                                        for i, t in enumerate(params["titles"].split("|"))}}}
        return {}
    return get


TOP5 = ["List of Saved by the Bell episodes", "Saved (TV series)", "The Chronicles of Narnia (film series)",
        "Strictly Come Dancing series 24", "2026 World Series"]                  # Wikipedia's real top 5 for "Savic C-Series"
LEADS = {"List of Saved by the Bell episodes": "The following is a list of episodes for the NBC teen sitcom Saved by the Bell.",
         "Saved (TV series)": "Saved is an American medical drama television series.",
         "2026 World Series": "The 2026 World Series was the championship series of Major League Baseball.",
         "Savic Motorcycles": "Savic Motorcycles is an Australian maker of electric motorcycles."}
_real_get, _real_http = SP._get, SP.requests.get
SP.requests.get = lambda *a, **k: (_ for _ in ()).throw(AssertionError("a network call in the selftest"))
try:
    said = []
    SP._get = fake(TOP5, LEADS)
    ok(SP._article(SAVIC, log=said.append) is None and len(said) == 1 and "List of Saved by the Bell episodes" in said[0]
       and CALLS[0][1].get("srlimit") == SP.ARTICLE_HITS, f"Savic: none of the top {SP.ARTICLE_HITS} names it -> no article: {said}")
    SP._get = fake(TOP5[:2] + ["Savic Motorcycles"] + TOP5[2:4], LEADS)
    ok(SP._article(SAVIC, log=said.append) == "Savic Motorcycles", "Savic: the first hit that names it (3rd), not the top hit")
    for subj, title, lead in REAL:
        SP._get = fake([title, "Sputnik 2", "Molasses"], {title: lead})
        ok(SP._article(subj, log=said.append) == title, f"'{subj}': the top hit '{title}' kept")
    SP._get = fake(["Mercury", "Mercury Marine"], {"Mercury": "Mercury most commonly refers to: Mercury Marine, a maker of marine "
                                                             "engines; Mercury (planet)", "Mercury Marine": REAL[4][2]}, disamb={"Mercury"})
    ok(SP._article("Mercury Marine", log=said.append) == "Mercury Marine", "a disambiguation page is skipped (its list names it)")
    SP._get = fake(["Sputnik 1"], None)
    ok(SP._article("Sputnik 1", log=said.append) == "Sputnik 1", "the leads request failed: a title that names it still counts")
    SP._get = fake(["Air France Flight 4590"], None)
    ok(SP._article("Concorde crash", log=said.append) is None, "... but no lead read = no lead match (refused, never guessed)")
    SP._get = fake([], None)
    ok(SP._article(SAVIC, log=said.append) is None, "no internet / no hit: no article")

    # the whole pool on the test 12 subject: no image of the wrong article asked for, the Commons search on the name decides
    CALLS.clear()
    SP._get = fake(TOP5, LEADS, commons=["File:Savic C-Series electric motorcycle.jpg", "File:Saved by the Bell cast 1990.jpg"])
    SP.requests.get = lambda url, **k: type("R", (), {"status_code": 200, "headers": {"content-type": "image/jpeg"},
                                                      "content": b"\xff\xd8 not a real jpeg"})()
    tmp, said = tempfile.mkdtemp(prefix="subjectpool_selftest_"), []
    os.chdir(tmp)
    try:
        ph = SP.build("t12", SAVIC, log=said.append)
        pj = json.load(open(os.path.join("projects", "t12", "pool_photos", "pool.json"), encoding="utf-8"))
    finally:
        os.chdir(ROOT)
        shutil.rmtree(tmp, ignore_errors=True)
    asked = [p for u, p in CALLS if p.get("prop") == "images" or p.get("list") == "categorymembers"]
    ok(not asked and [p["srsearch"] for u, p in CALLS if u == SP.COMMONS and p.get("list") == "search"] == [SAVIC],
       "Savic pool: no image / category of 'List of Saved by the Bell episodes' asked for; Commons searched on 'Savic C-Series'")
    ok([p["title"] for p in ph] == ["File:Savic C-Series electric motorcycle.jpg"] and pj.get("article") is None
       and any("1 photo(s) of 'Savic C-Series'" in m for m in said),
       f"Savic pool: the Savic photo kept, the Saved by the Bell one not; pool.json article None: {said[-1:]}")

    # footage round 3, gap 31: the photos of the subject's OWN article / category skipped every name check (from_art) - the
    # builder's real test of fix B put a cumulus cloud from 'SS Edmund Fitzgerald' (a portal / navbox picture) in the pool. They
    # now need one distinctive word of the article's title, the subject word or a year said (_names_art) - lighter than a search
    # hit's 2-word rule on purpose: 'BostonMolassesDisaster.jpg' names one title word and is the Molasses Flood's lead photo
    def pool_titles(slug, subject, years=()):
        tmp = tempfile.mkdtemp(prefix="subjectpool_selftest_")
        os.chdir(tmp)
        try:
            return [p["title"] for p in SP.build(slug, subject, log=lambda m: None, years=years)]
        except Exception as e:                   # noqa: BLE001 - (an old module: a FAIL, never a crash)
            return [f"error {e.__class__.__name__}: {str(e)[:80]}"]
        finally:
            os.chdir(ROOT)
            shutil.rmtree(tmp, ignore_errors=True)
    CLOUD, USACE, BELL = "File:Cumulus clouds in fair weather.jpeg", "File:Edmund Fitzgerald-USACE.jpg", "File:Ships Bell 2.JPG"
    SKETCH = "File:Edmond Fitzgerald relative position of wreck.jpg"            # (a category member: 'Edmond', one title word)
    SP._get = fake(["SS Edmund Fitzgerald"], {"SS Edmund Fitzgerald": "SS Edmund Fitzgerald was an American Great Lakes freighter "
                                                                      "that sank in a Lake Superior storm in 1975."},
                   images=[CLOUD, USACE, BELL], cats=[SKETCH],
                   descs={CLOUD: "Cumulus clouds in fair weather.", BELL: "The bell of the SS Edmund Fitzgerald"})
    got = pool_titles("t31", "Edmund Fitzgerald")
    ok(got == [USACE, BELL, SKETCH], f"'SS Edmund Fitzgerald' article photos: the portal's cumulus cloud dropped (was kept: no name "
                                     f"check), the freighter, its bell (named in its description) and the category's wreck sketch "
                                     f"('Edmond' - one title word) kept: {got}")
    MOL = "File:BostonMolassesDisaster.jpg"
    SP._get = fake(["Great Molasses Flood"], {"Great Molasses Flood": REAL[1][2]}, images=[MOL],
                   descs={MOL: "Aftermath of the disaster: a tank of molasses ruptured in the North End"})
    got = pool_titles("t31m", "Great Molasses Flood")
    ok(got == [MOL], f"...the Molasses Flood's lead photo (one title word, no year) is KEPT - a search hit's 2-word rule would drop "
                     f"it, and 3 more of its 5: {got}")
    PORT = "File:Port Vauban et citadelle d'Antibes depuis le Fort carré.jpg"
    SP._get = fake(["Octopus (yacht)"], {"Octopus (yacht)": "Octopus is a 126-metre megayacht built for Paul Allen."},
                   images=[PORT, "File:Octopus yacht Antibes.jpg"])
    got = pool_titles("t31o", "Octopus yacht")
    ok(got == ["File:Octopus yacht Antibes.jpg"], f"...'Octopus (yacht)': its harbour view of Antibes dropped ('yacht', a kind "
                                                  f"word, never names it alone): {got}")
finally:
    SP._get, SP.requests.get = _real_get, _real_http

# what a photo must show: the shot's words without the subject's name (a marker with the name written on it matched every line)
txt = SP.shot_texts({"must_show": "Winter thermometer showing freezing weather",
                     "queries": ["Great Molasses winter weather footage", "x"]}, "Great Molasses")
ok(txt and all("molasses" not in t.lower() and "great" not in t.lower().split() for t in txt), f"subject name left out: {txt}")
# 2026-11-16 (bug mwf3kh6m): a French voice-over's must_show is French (its title card) - the picture check cannot read it. The
# planner's English caption (must_show_en) goes first; a non-English video's shot without one drops the must_show for its searches;
# an English video as before


def _st(*a):
    try:
        return SP.shot_texts(*a)
    except TypeError as e:                       # (a subjectpool before this fix: no language argument)
        return f"TypeError: {e}"


_fr = {"must_show": "Fenêtre allumée d'une maison la nuit", "must_show_en": "Lit window of a quiet house at night",
       "queries": ["lit window at night house footage", "quiet house at night exterior", "village street at night"]}
_fr0 = {k: v for k, v in _fr.items() if k != "must_show_en"}
_en = {"must_show": "Winter thermometer showing freezing weather", "queries": ["Great Molasses winter weather footage", "x"]}
ok(_st(_fr, "", "fr") == ["Lit window of a quiet house at night", "lit window at night house"],
   f"a French video: the English caption must_show_en first, then the first search - never the French must_show ({_st(_fr, '', 'fr')})")
ok(_st(_fr0, "", "fr") == ["lit window at night house", "quiet house at night exterior"] and _st(_fr0, "", "ja") == _st(_fr0, "", "fr"),
   f"...a shot of a French plan made before must_show_en: its searches, the must_show dropped (any language but English) "
   f"({_st(_fr0, '', 'fr')})")
ok(_st(_en, "Great Molasses", "en") == txt and _st(_en, "Great Molasses", None) == txt,
   f"...an English video as before: must_show + the first search ({_st(_en, 'Great Molasses', 'en')}); a language not read (None) too")
# (the review of F2, 2026-11-16: studio.vlang's '' is "not English, a language it has no words for" - an old Russian or Polish
# words.json - never English: its must_show is in that language too)
ok(_st(_en, "Great Molasses", "") == _st(_en, "Great Molasses", "ja") != txt,
   f"...a video in a language vlang has no words for (''): its searches, as any non-English video ({_st(_en, 'Great Molasses', '')})")


# the pool: best match first, at most MAX_USES a photo, MIN_GAP shots apart, a floor
class FakePool(SP.Pool):
    def __init__(self, scores):
        self.dir, self.photos, self.used, self._emb = ".", [{"file": f} for f in scores], {}, {}
        import threading
        self.lock = threading.Lock()
        self._s = scores

    def score(self, texts):
        return dict(self._s)


p = FakePool({"a.jpg": 0.9, "b.jpg": 0.5, "c.jpg": 0.005})
ok(p.pick(0, ["x"])[0]["file"] == "a.jpg", "the best match first")
ok(p.pick(2, ["x"])[0]["file"] == "b.jpg", "a.jpg used 2 shots before (MIN_GAP 4): the next best")
ok(p.pick(10, ["x"])[0]["file"] == "a.jpg", "a.jpg again 10 shots later (2nd use)")
ok(p.pick(20, ["x"])[0]["file"] == "b.jpg", "a.jpg used MAX_USES times: never a 3rd")
ok(p.pick(30, ["x"], floor=0.01) is None, "b.jpg used twice, c.jpg under the floor: nothing")
ok(p.pick(40, ["x"], floor=0.0)[0]["file"] == "c.jpg", "floor 0: the weak one")
q = FakePool({"a.jpg": 0.9})
ok(q.pick(0, ["x"], peek=True) and q.used == {}, "peek claims nothing")
q.claim(5, "a.jpg")
ok(q.pick(3, ["x"]) is None and q.pick(9, ["x"])[0]["file"] == "a.jpg", "an earlier run's photo still counts (claim)")
q.give_back(9, "a.jpg")
ok(q.used["a.jpg"] == [5], "give_back frees the use")
e = FakePool({"a.jpg": 0.9, "b.jpg": 0.5, "c.jpg": 0.005})
ok(e.pick(0, ["x"], floor=0.01, exclude={"a.jpg"})[0]["file"] == "b.jpg" and "a.jpg" not in e.used
   and e.pick(10, ["x"], floor=0.01, exclude={"a.jpg", "b.jpg"}) is None,
   "exclude (fetch: a photo a search put on another shot already): the next best over the floor, none when only those are left")

# the redo's search words for an archive video: period film, never drone / 4k / stock
s = {"kind": "video", "queries": ["Great Molasses court lawsuits hearing stock footage 4k", "vintage courtroom judge"]}
new = RV.requery(dict(s), archive=True)
ok(new and all(not any(w in q for w in ("drone", "4k", "stock", "b-roll")) for q in new)
   and all(any(w in q for w in ("archival", "newsreel", "historical", "vintage")) for q in new), f"archive redo: {new}")
new = RV.requery(dict(s))
ok(any(any(w in q for w in ("drone", "4k", "b-roll", "no copyright")) for q in new), "a modern video keeps the stock words")


# the place gazetteer's towns (member report 2026-11-10: "White Cliffs of Dover | England" was kept for the White Sea and a
# Pflugerville street for Abilene - the gazetteer knew no town and no England)
def _places(t, k):
    try:
        return SP.title_places(t)[k]
    except Exception as e:                       # noqa: BLE001 - (an old module without the parts: a FAIL, never a crash)
        return e


loc, reg = (lambda t: _places(t, 0)), (lambda t: _places(t, 1))
PF = "A Charming Texas Small Town | Exploring Downtown Pflugerville in 4K"
ok(loc(PF) == {"pflugerville"}, f"a town of the town file in a title naming its own state: {PF!r} -> pflugerville")
ok(loc("White Cliffs of Dover | England | Drone Footage | 4K DJI") == {"dover"}
   and "england" in reg("White Cliffs of Dover | England"), "'White Cliffs of Dover | England': Dover, and England as a region")
ok(loc("Pflugerville, Texas") == {"pflugerville"} and loc("Dover England") == {"dover"} and loc("Athens Greece") == {"athens"},
   "a town right before one of its regions: 'Pflugerville, Texas', 'Dover England', 'Athens Greece'")
ok(loc("Orange sunset over Texas") == set() and loc("Spring Texas 4K - Bluebonnet Trails") == set()
   and loc("Orange, Texas refinery") == {"orange"} and loc("Paris Hilton in Texas") == set()
   and loc("Driving through a Texas city at night") == set(),
   "no town: an everyday word ('Orange sunset', 'Spring Texas 4K' - 'Orange, Texas' is one), a name glued to the next "
   "capitalised word ('Paris Hilton'), 'a Texas city'")
ok("england" not in reg("Ocean Waves Beach Drone Footage || New England"), "New England is no England")


def _t(fn):
    try:
        return bool(fn())
    except Exception as e:                       # noqa: BLE001 - (an old module without the parts: a FAIL, never a crash)
        print(f"      ({e.__class__.__name__}: {str(e)[:100]})")
        return False


# footage round 3, gap 7 (b) / (c) / (d): the pieces under place_reason (tools/place_towns_selftest.py runs them on the samples' lines)
ok(_t(lambda: loc("Austin Downtown & Texas Capitol") == {"austin"} and loc("Houston Skyline at night, Texas") == {"houston"}
      and loc("Houston Rockets in Texas") == set() and loc("Austin Powers in Texas") == set()),
   "gap 7(b): a town before a TOWN_AFTER word ('Austin Downtown', 'Houston Skyline') is the town; 'Houston Rockets', 'Austin "
   "Powers' stay glued names")
ok(_t(lambda: SP.title_places("Amarillo Drone Footage 4K", ("US.TX",))[0] == {"amarillo"} and loc("Amarillo Drone Footage 4K") == set()
      and SP.title_places("Denver skyline 4K", ("US.TX",))[0] == set()
      and SP.title_places("Spring sunrise 4K", ("US.TX",))[0] == set()),
   "gap 7(c): a bare town counts only for the line's own states (home=): 'Amarillo Drone Footage 4K' with Texas, never Denver, "
   "never an everyday word ('Spring')")
ok(_t(lambda: SP.town_states(["abilene"], ["visit old abilene town abilene kansas"]) == {"abilene": {"kansas"}}
      and SP.town_states(["abilene"], ["Abilene, Texas"]) == {"abilene": {"texas"}}),
   "gap 7(d): town_states never swallows the next mention ('old abilene town abilene kansas' -> kansas; _namesake reads "
   "'#abilene #kansas' so)")
ok(_t(lambda: SP.namesake_reason("Old Abilene Town, Kansas", ["Abilene"], {"abilene", "texas"}, {"abilene": {"texas"}})
      and SP.namesake_reason("Abilene Kansas drone 4K", ["Abilene"], {"abilene", "texas"}, {"abilene": {"texas"}})
      and not SP.namesake_reason("Abilene to Kansas City road trip", ["Abilene"], {"abilene", "texas"}, {"abilene": {"texas"}})
      and not SP.namesake_reason("Driving from Wichita Kansas to Abilene Texas", ["Abilene"], {"abilene", "texas"},
                                 {"abilene": {"texas"}})
      and not SP.namesake_reason("Abilene Kansas City road trip", ["Abilene"], {"abilene", "texas"}, {"abilene": {"texas"}})
      and not SP.namesake_reason("Abilene Kansas drone 4K", ["Abilene"], {"abilene", "texas"}, {})),
   "gap 7(d) / gap 2(b-c): namesake_reason (g4's lp=['Abilene'], said={'abilene','texas'}, paired={'abilene':{'texas'}}): 'Old "
   "Abilene Town, Kansas', 'Abilene Kansas drone 4K' refused; the Kansas City road trips ('to', and the town right before "
   "'Kansas City'), the Wichita-to-Abilene drive, a town no text pairs with a state: never")
_NS = (["Abilene"], {"abilene", "texas"}, {"abilene": {"texas"}})
ok(_t(lambda: SP.namesake_reason("Abilene, Kansas: End of the Texas Cattle Trail", *_NS)
      and SP.namesake_reason("Old Abilene Town in Abilene, Kansas - where the cattle drives from Texas ended on the Chisholm "
                             "Trail.", *_NS)
      and not SP.namesake_reason("Abilene, TX vs Abilene, KS", *_NS)
      and not SP.namesake_reason("Abilene Texas vs Abilene Kansas", *_NS)),
   "gap 7(d), the round 3 review: only an ADJACENT 'Abilene Texas' / 'Abilene, TX' exempts a text - 'Abilene, Kansas: End of the "
   "Texas Cattle Trail' and the Chisholm Trail description (a Texas named elsewhere) are refused")
ok(_t(lambda: SP.title_places("Hereford cattle grazing 4K", ("US.TX",))[0] == set()
      and SP.title_places("Mesquite tree silhouette at sunset", ("US.TX",))[0] == set()
      and SP.title_places("Amarillo at sunset", ("US.TX",))[0] == set()
      and SP.title_places("Amarillo Drone Footage 4K", ("US.TX",))[0] == {"amarillo"}),
   "gap 7(c), the round 3 review: a bare home-state town never names the lower-case noun after it ('Hereford cattle', 'Mesquite "
   "tree' - 'Amarillo at sunset' goes with them, HEAD never read it either); 'Amarillo Drone ...' still a town")

# footage round 3, gap 12: the species parse (tools/species_titles_selftest.py runs it on a whole shark script through fetch)
ok(_t(lambda: [k for _, k in SP.species_in("a massive great white shark", "shark")] == [frozenset({"white"})]
      and [r for r, _ in SP.species_in("Tiger Beach Bahamas Sharks", "shark", title=True)] == [()]
      and [r for r, _ in SP.species_in("Discovery Shark Week Promo", "shark", title=True)] == [()]
      and [k for _, k in SP.species_in("Blacktip Reef Shark", "shark", title=True)] == [frozenset({"reef"})]),
   "gap 12: species_in - 'a massive great white shark' -> {white}; 'Tiger Beach Bahamas Sharks' (a place) and 'Discovery Shark "
   "Week' (a broadcaster: a parse stop, never a refusal) name none; a title keeps one modifier word ('Blacktip Reef' -> reef)")
ok(_t(lambda: SP.line_species("shark", "Around the islands, scalloped hammerheads gather in schools.", "a hammerhead school", {})
      == {frozenset({"hammerhead"}): ("hammerhead",)}
      and SP.line_species("shark", "When a great white breaches", "", {frozenset({"white"}): ("great", "white")})
      == {frozenset({"white"}): ("great", "white")}
      and SP.line_species("", "the tiger shark", "", {}) == {}),
   "gap 12: line_species - a lower-case species named without its head ('scalloped hammerheads', 'a great white breaches'); no "
   "head: nothing")
ok(_t(lambda: SP._sp_match(frozenset({"white"}), frozenset({"white"})) and SP._sp_match(frozenset({"hammerhead"}),
                                                                                       frozenset({"scalloped", "hammerhead"}))
      and not SP._sp_match(frozenset({"tiger"}), frozenset({"white"}))),
   "gap 12: one species by its key words ('white shark' = 'great white', 'hammerhead' = 'scalloped hammerhead', never tiger)")
ok(_t(lambda: not SP._sp_match(frozenset({"tiger"}), frozenset({"sand", "tiger"}))
      and SP._sp_match(frozenset({"sand", "tiger"}), frozenset({"sand", "tiger"}))
      and set(SP.title_species("Sand Tiger Shark Feeding", "shark", {})) == {frozenset({"sand", "tiger"})}
      and [k for _, k in SP.species_in("Greenland Shark: the Oldest Vertebrate", "shark", title=True)] == [frozenset({"greenland"})]),
   "gap 12, the round 3 review: a sand tiger is no tiger (_SP_OWN; the title's whole 2-word name wins over its cut 'tiger'); "
   "'Greenland' is a country AND a shark (a sibling's own word is never stripped as a place)")
ok(_t(lambda: SP.video_species("shark", ["Some sharks never stop swimming.", "Multiple sharks circling", "the tiger shark"]) ==
      {frozenset({"tiger"}): ("tiger",)}
      and SP.video_species("shark", ["the port jackson shark"], "Port Jackson Shark") == {frozenset({"port", "jackson"}): ("port", "jackson")}
      and SP.video_species("whale", ["Baleen whales filter krill", "the humpback whale"]) == {frozenset({"humpback"}): ("humpback",)}),
   "gap 12, the round 3 review: video_species keeps known species only on a head with a sibling table ('some', 'multiple' "
   "never; the subject's own phrase always) - and never a count / group word on any head ('baleen')")
ok(_t(lambda: SP.species_aliases("hornet", ["The Asian giant hornet, nicknamed the murder hornet, is huge."]) ==
      {frozenset({"asian"}): {frozenset({"murder"})}, frozenset({"murder"}): {frozenset({"asian"})}}
      and SP.species_aliases("shark", ["Is it a great white shark or a tiger shark?"]) == {}
      and SP.line_species("hornet", "the first murder hornets", "", {frozenset({"asian"}): ("asian", "giant"),
                                                                    frozenset({"murder"}): ("murder",)},
                          {frozenset({"murder"}): {frozenset({"asian"})}}) ==
      {frozenset({"murder"}): ("murder",), frozenset({"asian"}): ("asian", "giant")}),
   "gap 12, the round 3 review: species_aliases - 'X, nicknamed the Y' is one animal (never 'X or a Y?'); line_species adds "
   "the other name of the line's species")
_gz, _tf = dict(SP._GZ), getattr(SP, "TOWN_FILE", None)
try:                                             # a PC without the town file: no towns, the rest of the place test as before
    SP._GZ.clear()
    SP.TOWN_FILE = "no_such_town_file.json"
    import contextlib, io
    _said = io.StringIO()
    with contextlib.redirect_stdout(_said):
        _pf = loc(PF)
    ok(_pf == set() and "texas" in reg(PF) and loc("Exploring Amarillo, Texas downtown") == {"amarillo"},
       "no town file: no towns of it ('Town, State' still found as before)")
    ok("[places] the town file library/maps/geo/no_such_town_file.json is missing" in _said.getvalue()
       and _said.getvalue().count("[places]") == 1, "...and it says so, once (never silent: the code review 2026-11-11)")
finally:
    SP._GZ.clear()
    SP._GZ.update(_gz)
    if _tf is not None:
        SP.TOWN_FILE = _tf

print(f"\n{'ALL OK' if not BAD else f'{BAD} of {N} checks FAILED'} ({N} checks)")
sys.exit(1 if BAD else 0)
