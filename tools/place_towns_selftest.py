"""Member report 2026-11-10, after the first fix (a member: "even after the redo several shots stay wrong"): the place rule
(studio/subjectpool.place_reason, as studio/fetch.py's title filter calls it) knew no town and no England - "White Cliffs of Dover |
England" was kept for the White Sea (the Ediacaran sample's shot 12) and "A Charming Texas Small Town | Exploring Downtown
Pflugerville in 4K" for Abilene (the Stargate sample's shot 4). Now it reads library/maps/geo/towns15000.json (every town of 15,000+
people, GeoNames cities15000, CC BY 4.0) and knows England / Scotland / Wales / Northern Ireland. Offline: no network, no model.

  .venv\\Scripts\\python.exe tools\\place_towns_selftest.py [--sp=<a copy of studio/subjectpool.py>]
      (--sp: the place rule from that file instead of studio/subjectpool.py - the old one FAILS these checks)

 1. the town file: there, small, its fields, credited in library/fonts/LICENSES.md; what the gazetteer knows from it
 2. the two samples' lines (their voice-over's words on even timings, round 1's must_shows and searches): which shots name
    which place - as measured on the real words, unchanged by the towns
 3. the measured misses refused on those lines: the Pflugerville street (Stargate 4), Dover / England (Ediacaran 12), and the
    other towns the search hits named for "This is Abilene" (Dallas, Austin, Corpus Christi, McKinney); a namesake town named
    with its other state ("Downtown Austin | Minnesota"); footage round 3, gap 7: (a) North / East / Central Texas for a West
    Texas line, (b) a town before a TOWN_AFTER word ("Austin Downtown & Texas Capitol"), (c) a bare town of the line's own state
    ("Amarillo Drone Footage 4K"), (d) the namesake built once with gap 2(b) ("Abilene Kansas drone 4K", "Old Abilene Town,
    Kansas") and gap 2(c)'s description test (namesake_reason) - each with the titles that part must keep (g4's road trip /
    comparison / "Abilene Christian University vs Oklahoma State" cases)
 4. never refused: words that are also towns (Mobile, Reading, Nice, Bath, Split, Orange, Spring, Sunset), a name glued to the
    next capitalised word (Paris Hilton, Victoria's Secret, Austin Powers), "a Texas city", New England, a title that also names
    the line's own place, a town the voice-over says, a line that names no place, a commentary video
 5. the samples as round 1's run left them (research/qa/footage_1110/fixtures/places_r2, pinned by md5: skipped when absent, a FAIL
    when changed): every shot's places, the two round-1 picks refused, no hit naming the line's own place refused (but a namesake)
The last line says ALL OK only when nothing was skipped ("OK (N checks) - K SKIPPED: ...").
"""
import hashlib, importlib.util, json, os, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
N, BAD, SKIP = [0], [], []
QA = os.path.join(ROOT, "research", "qa", "footage_1110")
FIX = "fixtures/places_r2"


def ok(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what)
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)


def check(what, fn):
    """fn() -> bool; an error is a FAIL with its message (the old place rule lacks the new parts: a FAIL, never a crash)"""
    try:
        cond, why = bool(fn()), ""
    except Exception as e:                                       # noqa: BLE001 - a selftest reports every error as a FAIL
        cond, why = False, f"  ({e.__class__.__name__}: {str(e)[:120]})"
    ok(cond, what + why)


import studio  # noqa: E402
SPP = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--sp=")), "")
if SPP:                                                          # (the old rule from a copy: fetch's calls reach it too)
    _spec = importlib.util.spec_from_file_location("studio.subjectpool", SPP)
    SP = importlib.util.module_from_spec(_spec)
    SP.__file__ = os.path.join(ROOT, "studio", "subjectpool.py")   # (its data: the real library/maps/geo)
    sys.modules["studio.subjectpool"] = SP
    studio.subjectpool = SP
    _spec.loader.exec_module(SP)
    SP.__file__ = os.path.join(ROOT, "studio", "subjectpool.py")
    print(f"[place rule from {SPP}]")
else:
    from studio import subjectpool as SP                         # noqa: E402
try:
    from studio import fetch as F                                # noqa: E402 - (_names_setup / _line_places: the shot's places)
except Exception as e:                                           # noqa: BLE001 - (fetch.py half-edited: those checks FAIL)
    F = None
    print(f"  (studio.fetch did not import: {e.__class__.__name__}: {str(e)[:120]})")

SGT = ("Two hours west of Fort Worth, the ranch land of West Texas runs flat to the horizon. This is Abilene, a city of about 125,000 "
       "people. It was founded in 1881 when the railroad arrived, and the town grew up along the old Texas and Pacific tracks, "
       "shipping cattle to the east. For more than a century, not much changed. Then the bulldozers came. On the edge of town, eight "
       "colossal structures now rise from the red dirt. This is the first site of the Stargate project, a $500 billion plan "
       "announced at the White House in January 2025. Here, OpenAI will train its next artificial intelligence models, on machines "
       "run by Oracle. Each building is packed with tens of thousands of Nvidia chips, and every one of them needs power. At full "
       "size, the campus could draw more than a gigawatt of electricity, as much as roughly 750,000 homes. Gas turbines, wind farms "
       "and the Texas grid will have to feed it, day and night.")
EDT = ("Long before dinosaurs, before fish, before anything with a backbone, the sea floor was home to creatures so strange that "
       "scientists still argue about what they were. Around 650 million years ago, the planet was locked in Snowball Earth, a deep "
       "freeze that covered the globe in ice almost to the equator. When the ice finally melted, the oceans changed chemically. "
       "Oxygen built up in the deep water, and for the first time, life could grow large. What appeared next is called the "
       "Ediacaran biota. Charnia looked like a feather planted in the mud, rising from a hold fast on the seafloor. Dickinsonia was "
       "a flat oval of ribbed segments, some over a metre long, that seems to have crawled slowly over microbial mats, feeding as it "
       "went. In 2018, researchers found cholesterol molecules in a Dickinsonia fossil from the cliffs of the White Sea in Russia, "
       "proof that it was an animal. On the coast of Newfoundland, at Mistaken Point, thousands of these organisms still lie exactly "
       "where volcanic ash buried them. They were among the first animals on Earth. And then, almost all of them vanished.")
# (id, the shot's first words, must_show, searches) - round 1's plans of the two samples
SGS = [(1, "Two hours west", "Flat West Texas ranch land to the horizon",
        ["West Texas ranch land drone", "Fort Worth Abilene Texas prairie drone", "Texas prairie ranch footage"]),
       (2, "This is Abilene,", "Abilene, Texas seen from above",
        ["Abilene Texas b-roll", "Abilene Texas downtown aerial drone footage", "small Texas city stock footage 4k"]),
       (3, "It was founded", "Texas and Pacific Railway tracks in old Abilene",
        ["Abilene Texas and Pacific Railway history", "Abilene Texas 1881 railroad", "historic Texas railroad photo"]),
       (4, "For more than", "Historic downtown Abilene street",
        ["Abilene Texas historic downtown", "Abilene Texas old downtown street", "small town Texas main street stock footage 4k"]),
       (5, "Then the bulldozers", "Stargate Abilene buildings under construction",
        ["Stargate Abilene construction drone", "Stargate Abilene data center buildings", "data center construction site drone"]),
       (6, "This is the first", "Stargate project announced at the White House",
        ["Stargate project White House announcement", "Stargate project announcement January 2025", "White House exterior footage"]),
       (7, "Here, OpenAI will", "OpenAI and Oracle servers at Stargate Abilene",
        ["Stargate Abilene OpenAI Oracle b-roll", "Oracle OpenAI data center Abilene drone footage",
         "data center server racks stock footage 4k"]),
       (8, "Each building is", "Racks of Nvidia chips inside a Stargate building",
        ["Stargate Abilene Nvidia GB200 racks", "Nvidia GB200 rack data center", "Nvidia data center rack"]),
       (9, "At full size,", "The Stargate Abilene campus and its power lines",
        ["Stargate Abilene campus aerial", "Stargate Abilene power substation drone", "high voltage substation drone"]),
       (10, "Gas turbines, wind", "Gas turbines and wind farms feeding the campus",
        ["Abilene gas turbines power plant", "West Texas wind farm", "Texas power grid transmission lines"])]
EDS = [(1, "Long before dinosaurs,", "Strange Ediacaran creatures on the ancient sea floor", ["Ediacaran biota sea floor reconstruction"]),
       (2, "floor was home", "Strange Ediacaran creatures on the ancient sea floor", ["Ediacaran biota creatures animation"]),
       (3, "Around 650 million", "Snowball Earth: the whole globe frozen in ice", ["Snowball Earth frozen globe animation"]),
       (4, "Earth, a deep", "Snowball Earth: the whole globe frozen in ice", ["Snowball Earth ice covered planet"]),
       (5, "When the ice", "Ice melting into the ocean", ["Snowball Earth ice melting ocean"]),
       (6, "Oxygen built up", "Oxygen bubbles rising through deep ocean water", ["oxygen bubbles deep ocean footage"]),
       (7, "What appeared next", "Ediacaran biota fossils on a rock surface", ["Ediacaran biota fossils footage"]),
       (8, "Charnia looked like", "Charnia, the feather-shaped Ediacaran fossil", ["Charnia Ediacaran frond"]),
       (9, "Dickinsonia was a", "Dickinsonia, the ribbed oval Ediacaran fossil", ["Dickinsonia Ediacaran biota reconstruction"]),
       (10, "that seems to", "Dickinsonia, the ribbed oval Ediacaran fossil", ["microbial mat underwater footage"]),
       (11, "In 2018, researchers", "Dickinsonia fossil from the White Sea cliffs, Russia",
        ["Dickinsonia fossil White Sea Russia", "White Sea cliffs Russia footage", "scientist laboratory analysis footage"]),
       (12, "fossil from the cliffs", "Dickinsonia fossil from the White Sea cliffs, Russia",
        ["White Sea cliffs Russia footage", "scientist laboratory analysis footage", "Dickinsonia fossil White Sea Russia"]),
       (13, "On the coast", "Mistaken Point fossil beds on the Newfoundland coast", ["Mistaken Point Newfoundland fossils"]),
       (14, "They were among", "Ediacaran biota, among Earth's first animals", ["Ediacaran biota first animals reconstruction"])]
# which shots name which place: fetch._line_places on round 1's plans (both samples, measured on this PC's real words)
SG_PLACES = {1: {"Fort Worth", "West Texas", "Texas", "Abilene"}, 2: {"Abilene", "Texas"}, 3: {"Abilene", "Texas"},
             **{k: {"Abilene"} for k in range(4, 10)}, 10: {"Texas", "Abilene"}}
ED_PLACES = {**{k: set() for k in range(1, 15)}, 11: {"White Sea", "Russia"}, 12: {"White Sea", "Russia"},
             13: {"Newfoundland", "Mistaken Point"}}


def W(text, step=0.4):
    return [{"w": w, "s": round(i * step, 2), "e": round(i * step + step * 0.8, 2)} for i, w in enumerate(text.split())]


def at(words, needle):
    ws = needle.split()
    return next(words[k]["s"] for k in range(len(words)) if [x["w"] for x in words[k:k + len(ws)]] == ws)


class _Cx:
    pass


def names_cx(root, words, shots, subject, com=False):
    """a fetch context with fetch's own place setup (_names_setup) on these words / shots; root: a folder that holds words.json"""
    cx = _Cx()
    cx.root, cx.com, cx.slug = root, com, os.path.basename(root)
    cx.subj_word = SP.subject_word(subject)
    cx.plan = {"subject": subject, "shots": shots}
    for a, b in zip(shots, shots[1:]):
        a["end"] = b["start"]
    shots[-1]["end"] = words[-1]["e"] + 0.5
    try:
        F._names_setup(cx)
    except Exception as e:                                       # noqa: BLE001 - (--sp= a copy older than footage round 3, gap 12:
        ok(False, f"fetch._names_setup runs on this subjectpool ({e.__class__.__name__}: {str(e)[:100]})")   # fetch reads its
        raise SystemExit                                         # species functions - the place checks need the setup: a FAIL)
    return cx


def synth(tmp, slug, text, rows, subject, com=False):
    words = W(text)
    os.makedirs(os.path.join(tmp, slug), exist_ok=True)
    json.dump({"duration": words[-1]["e"] + 0.5, "words": words},
              open(os.path.join(tmp, slug, "words.json"), "w", encoding="utf-8"))
    shots = [{"id": i, "start": at(words, first), "kind": "video", "must_show": ms, "queries": list(q)} for i, first, ms, q in rows]
    return names_cx(os.path.join(tmp, slug), words, shots, subject, com)


def why(cx, sid, title):
    shot = next(s for s in cx.plan["shots"] if s["id"] == sid)
    lp = F._line_places(cx, shot)
    return SP.place_reason(title, lp, getattr(cx, "vsaid", ()), getattr(cx, "vpaired", None)) if lp else None


def pinned(rel):
    """a reproduced file (relative to research/qa/footage_1110) -> its path; None when absent (skipped) or changed (a FAIL)"""
    p = os.path.join(QA, rel)
    if not os.path.isfile(p):
        return None
    try:
        pin = json.load(open(os.path.join(QA, FIX, "manifest.json"), encoding="utf-8"))["files"].get(rel)
    except (OSError, ValueError, KeyError):
        pin = None
    h = hashlib.md5()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    if pin != h.hexdigest():
        ok(False, f"{rel} is the pinned file the checks were written on (md5 {h.hexdigest()} - pinned {pin})")
        return None
    return p


TMP = tempfile.mkdtemp(prefix="place_towns_selftest_")
try:
    # ============================================================ 1. the town file
    print("1. the town file (library/maps/geo/towns15000.json) and what the gazetteer knows from it")
    tf = os.path.join(ROOT, "library", "maps", "geo", "towns15000.json")
    check("the file is there and small (under 1 MB)", lambda: os.path.getsize(tf) < 1_000_000)
    doc = {}
    try:
        doc = json.load(open(tf, encoding="utf-8"))
    except (OSError, ValueError):
        pass
    check("its fields: admin1 / towns / everyday, the CC BY 4.0 GeoNames licence",
          lambda: doc["admin1"]["US.TX"] == "Texas" and doc["admin1"]["GB.ENG"] == "England" and "pflugerville" in
          doc["towns"]["US.TX"].split("|") and "spring" in doc["everyday"].split("|") and "GeoNames" in doc["license"]
          and "CC BY 4.0" in doc["license"])
    lic = open(os.path.join(ROOT, "library", "fonts", "LICENSES.md"), encoding="utf-8").read()
    check("credited in library/fonts/LICENSES.md (# Maps): GeoNames, CC BY 4.0",
          lambda: any("geo/towns15000.json" in x and "GeoNames" in x and "CC BY 4.0" in x
                      for x in lic.split("# Maps", 1)[1].splitlines()))
    g = SP.gazetteer()
    check("towns: Pflugerville is in Texas, Dover in England (and Delaware, New Hampshire, New Jersey), Abilene in Texas",
          lambda: g["towns"]["pflugerville"] == {"US.TX"} and {"GB.ENG", "US.DE"} <= g["towns"]["dover"]
          and "US.TX" in g["towns"]["abilene"])
    check("regions: England, Scotland, Wales, Northern Ireland (the UK's own nations)",
          lambda: {"england", "scotland", "wales", "northern ireland"} <= g["names"])
    check("'everyday' town names (count only written 'Town, Region'): mobile, reading, nice, bath, split, orange, spring, sunset - "
          "never dover, paris, victoria, austin, pflugerville",
          lambda: {"mobile", "reading", "nice", "bath", "split", "orange", "spring", "sunset"} <= g["everyday"]
          and not ({"dover", "paris", "victoria", "austin", "pflugerville"} & g["everyday"]))

    if F is None:
        ok(False, "studio.fetch imports (sections 2-5 need its _names_setup / _line_places)")
        raise SystemExit
    # ============================================================ 2. which shots name which place
    print("2. the two samples' lines: which shots name which place (round 1's plans)")
    sg = synth(TMP, "pt_sg", SGT, SGS, "Stargate Abilene")
    ed = synth(TMP, "pt_ed", EDT, EDS, "Ediacaran biota")
    for cx, want, name in ((sg, SG_PLACES, "Stargate"), (ed, ED_PLACES, "Ediacaran")):
        got = {s["id"]: set(F._line_places(cx, s)) for s in cx.plan["shots"]}
        bad = {k: sorted(v) for k, v in got.items() if v != want[k]}
        check(f"{name}: every shot's places as measured ({'; '.join(f'{k}: {sorted(v)}' for k, v in want.items() if v)})"
              + (f" - differs: {bad}" if bad else ""), lambda bad=bad: not bad)

    # ============================================================ 3. the measured misses refused
    print("3. the measured misses refused on those lines")
    for cx, sid, title, part in (
            (sg, 4, "A Charming Texas Small Town | Exploring Downtown Pflugerville in 4K", "Pflugerville"),
            (ed, 12, "White Cliffs of Dover | England | Drone Footage | 4K DJI", "Dover"),
            (ed, 11, "White Cliffs of Dover | England | Drone Footage | 4K DJI", "Dover"),
            (sg, 2, "4K Aerial Stock Footage of US 75 South in Dallas Texas", "Dallas"),
            (sg, 2, "3 Hours Flying Over Austin 4K | Aerial Views of the Texas Capital’s Iconic Sights | Cinematic Music", "Austin"),
            (sg, 2, "Aerial Corpus Christi: A coastal city in Texas // Cinematic 4K Drone Footage", "Corpus Christi"),
            (sg, 2, "Texas Big Cities by drone |Houston | San Antonio | Austin | Dallas | - aerial views", "Houston"),
            (sg, 4, "Slow Motion Exploring Historic Downtown McKinney, Texas in 4K | Aerial Drone Tour", "Mckinney"),
            (sg, 4, "Stock footage 4K Drone Aerial footage Downtown Austin Texas Sunny Day Urban environment", "Austin")):
        check(f"{'Stargate' if cx is sg else 'Ediacaran'} shot {sid}: refused '{title[:66]}' (another place: {part})",
              lambda cx=cx, sid=sid, title=title, part=part: part in (why(cx, sid, title) or ""))
    check("Ediacaran 12: 'DOVER | The White Cliffs of England | United Kingdom' refused (Dover; before: only for the UK)",
          lambda: "Dover" in (why(ed, 12, "DOVER | The White Cliffs of England | United Kingdom") or ""))
    check("England alone is another place for the White Sea ('Chalk cliffs and the sea, England')",
          lambda: "England" in (why(ed, 12, "Chalk cliffs and the sea, England") or ""))
    lj = synth(TMP, "pt_lj", "Start with a Sunday morning in Austin. The jet left Austin at dawn.",
               [(1, "Start with", "Austin Texas morning skyline aerial", ["Austin Texas morning aerial"])], "Learjet 60")
    check("a namesake town named with its other state, no comma: 'Downtown Austin | Minnesota drone' for Austin (Texas)",
          lambda: "namesake" in (why(lj, 1, "Downtown Austin | Minnesota drone") or ""))
    # footage round 3, gap 7 (a)-(d): each refusal below passed the round-2 rule; each check also names the titles the same part
    # must keep (no false refusals - the map's section 4 list)
    for sid, title, part in ((1, "North Texas ranch land drone 4K", "North Texas"), (1, "East Texas pine forest drone", "East Texas"),
                             (1, "Central Texas hill country", "Central Texas")):
        check(f"gap 7(a): Stargate shot 1 (West Texas): refused '{title}' ({part} is another part of Texas; 'north texas' counted as "
              f"said because 'texas' is)", lambda sid=sid, title=title, part=part: part in (why(sg, sid, title) or ""))
    check("gap 7(a) keeps: shot 1 'West Texas sunrise', 'West Texas and North Texas storms' (the line's own part too), 'Fort Worth, "
          "North Texas skyline' (a local place of the line), the west-central Abilene tour (has_name / the Abilene guard), 'Western "
          "Texas ranch land drone 4K' (_DIRGROUP alone: west = western); shot 10 (the whole state only) 'North Texas wind farm' - "
          "while shot 1 refuses 'North Texas ranch land drone 4K'; a 'West-Central Texas' line keeps Central Texas (a side shared), "
          "refuses East Texas",
          lambda: why(sg, 1, "North Texas ranch land drone 4K")
          and all(why(sg, 1, t) is None for t in ("West Texas sunrise", "West Texas and North Texas storms", "Fort Worth, North Texas skyline",
                                                    "A Walking Tour of Abilene's Historic Downtown in west-central Texas",
                                                    "Western Texas ranch land drone 4K"))
          and why(sg, 10, "North Texas wind farm") is None
          and SP.place_reason("Central Texas hill country", ["West-Central Texas"], {"west-central texas", "texas"}) is None
          and "East Texas" in (SP.place_reason("East Texas pine forest", ["West-Central Texas"], {"west-central texas", "texas"}) or ""))
    for sid, title, part in ((2, "Austin Downtown & Texas Capitol", "Austin"), (2, "Houston Skyline at night, Texas", "Houston")):
        check(f"gap 7(b): Stargate shot {sid}: refused '{title}' ({part} before a TOWN_AFTER word is the town, not a glued name)",
              lambda sid=sid, title=title, part=part: part in (why(sg, sid, title) or ""))
    check("gap 7(b) keeps the glued names: 'Houston Rockets highlights', 'Dallas Cowboys win', 'Austin Powers in Texas', 'Tyler Perry "
          "interview', 'Bryan Adams live', 'Fort Worth Stockyards drone' - while 'Austin Downtown & Texas Capitol' is refused",
          lambda: why(sg, 2, "Austin Downtown & Texas Capitol")
          and all(why(sg, 2, t) is None for t in ("Houston Rockets highlights", "Dallas Cowboys win", "Austin Powers in Texas",
                                                    "Tyler Perry interview", "Bryan Adams live", "Fort Worth Stockyards drone")))
    for sid, title, part in ((2, "Amarillo Drone Footage 4K", "Amarillo"), (2, "Lubbock 4K", "Lubbock"), (2, "Austin skyline 4K", "Austin"),
                             (2, "Midland Odessa drone", "Odessa"), (4, "Downtown Waco walking tour", "Waco"),
                             (4, "Historic Main Street San Angelo", "San Angelo")):
        check(f"gap 7(c): Stargate shot {sid}: refused the bare town '{title}' ({part}: a town of the line's own state, Texas)",
              lambda sid=sid, title=title, part=part: part in (why(sg, sid, title) or ""))
    check("gap 7(c) keeps: a title that also names the line's town ('Abilene from above | Lubbock next', 'Abilene Christian "
          "University, Texas'), a bare town of another state ('Denver skyline 4K': no evidence either way), the White Sea line's "
          "titles (no US / CA / AU state: no home towns) - title_places reads a bare town only with home=",
          lambda: all(why(sg, 2, t) is None for t in ("Abilene from above | Lubbock next", "Abilene Christian University, Texas",
                                                        "Denver skyline 4K"))
          and why(ed, 12, "Arctic Circle Ice Diving, White Sea, Russia") is None
          and SP.title_places("Amarillo Drone Footage 4K", ("US.TX",))[0] == {"amarillo"}
          and SP.title_places("Amarillo Drone Footage 4K")[0] == set())
    check("gap 7(c) keeps a Texas town's name describing the lower-case noun after it (the round 3 review): shot 1 (the West Texas "
          "ranch land) 'Hereford cattle grazing 4K', 'Black Angus and Hereford cattle drone', 'Mesquite tree silhouette at sunset', "
          "'Sherman tank restoration 4K' - while 'Amarillo Drone Footage 4K' is refused",
          lambda: "Amarillo" in (why(sg, 1, "Amarillo Drone Footage 4K") or "")
          and all(why(sg, 1, t) is None for t in ("Hereford cattle grazing 4K", "Black Angus and Hereford cattle drone",
                                                    "Mesquite tree silhouette at sunset", "Sherman tank restoration 4K")))
    for title in ("Abilene Kansas downtown", "Old Abilene Town, Kansas", "Old Abilene Town, Kansas - a walk through the old west",
                  "Abilene Kansas drone 4K", "Visit Old Abilene Town #abilene #kansas",
                  # (the round 3 review: a Texas named elsewhere in the title never exempts it - only "Abilene Texas" / "Abilene, TX")
                  "Abilene, Kansas: End of the Texas Cattle Trail", "Chisholm Trail - from Texas to Abilene, Kansas",
                  "Abilene, KS | Texas longhorn cattle drive reenactment"):
        check(f"gap 7(d) = gap 2(b): Stargate shot 2 (Abilene, Texas): refused the namesake '{title}'",
              lambda title=title: "namesake" in (why(sg, 2, title) or ""))
    check("gap 7(d) keeps (g4's cases): 'Abilene Christian University vs Oklahoma State' (its known false refusal - kept here), "
          "'Abilene to Kansas City road trip', 'Abilene Kansas City road trip' (the Kansas City guard), 'Driving from Wichita Kansas "
          "to Abilene Texas', 'Abilene Texas vs Abilene Kansas', 'Abilene, Texas vs Abilene, Kansas', 'Abilene, TX vs Abilene, KS', "
          "'ABILENE IN 4K' - while 'Abilene Kansas drone 4K' is refused",
          lambda: why(sg, 2, "Abilene Kansas drone 4K")
          and all(why(sg, 2, t) is None for t in ("Abilene Christian University vs Oklahoma State", "Abilene to Kansas City road trip",
                                                    "Abilene Kansas City road trip",
                                                    "Driving from Wichita Kansas to Abilene Texas", "Abilene Texas vs Abilene Kansas",
                                                    "Abilene, Texas vs Abilene, Kansas", "Abilene, TX vs Abilene, KS", "ABILENE IN 4K")))
    sh1, sh2 = (next(s for s in sg.plan["shots"] if s["id"] == k) for k in (1, 2))
    check("gap 2(c)'s description test is the same namesake rule alone (subjectpool.namesake_reason): a description 'Old Abilene "
          "Town, Kansas - home of Eisenhower' refused on shot 2; a town no text pairs with a state (Fort Worth, shot 1) never a "
          "namesake; a line naming no place: nothing",
          lambda: "namesake" in (SP.namesake_reason("A walk through Old Abilene Town, Kansas - home of Eisenhower. Subscribe!",
                                                    F._line_places(sg, sh2), sg.vsaid, sg.vpaired) or "")
          and SP.namesake_reason("Fort Worth, Kansas drone footage", F._line_places(sg, sh1), sg.vsaid, sg.vpaired) is None
          and SP.namesake_reason("Abilene, Kansas", [], sg.vsaid, sg.vpaired) is None
          and SP.namesake_reason("Shot in Abilene, Texas. Music: Kansas - Dust in the Wind", F._line_places(sg, sh2), sg.vsaid,
                                 sg.vpaired) is None)
    check("gap 2(c), the round 3 review: the typical Abilene, KS description names Texas elsewhere (the cattle drives from Texas) - "
          "still refused; only an adjacent 'Abilene, Texas' exempts it",
          lambda: "namesake" in (SP.namesake_reason("Old Abilene Town in Abilene, Kansas - where the cattle drives from Texas ended on "
                                                    "the Chisholm Trail.", F._line_places(sg, sh2), sg.vsaid, sg.vpaired) or ""))

    # ============================================================ 4. never refused
    print("4. never refused (no false refusals)")
    keep = [(sg, 4, t) for t in (
        "Mobile home tour in Texas", "Reading the Texas Tribune at dawn", "Nice drone shot of a Texas ranch",
        "Bath time on a Texas ranch", "Split screen: Texas then and now", "Orange sunset over Texas",
        "Spring Texas 4K - Bluebonnet Trails and Golden Light of Spring Awakening - Piano Music",
        "Paris Hilton in Texas", "Victoria's Secret store opening in Texas", "Victoria Beckham visits Texas", "Austin Powers in Texas",
        "Abilene, Texas! Drive with me through a Texas city!", "Pflugerville to Abilene: a Texas road trip",
        "A Walking Tour of Abilene's Historic Downtown in west-central Texas", "Downtown Abilene After Rain | Cinematic Drone Flight")]
    keep += [(sg, 1, "Fort Worth Stockyards, Texas drone"), (sg, 1, "Drone footage of my off grid land in West Texas"),
             (ed, 12, "Arctic Circle Ice Diving, White Sea, Russia"), (ed, 12, "Ocean Waves Beach Drone Footage || New England"),
             (ed, 13, "Land & Sea: Mistaken Point mystique"), (ed, 3, "White Cliffs of Dover | England | Drone Footage | 4K DJI"),
             (ed, 14, "DOVER | The White Cliffs of England | United Kingdom")]
    for cx, sid, t in keep:
        check(f"{'Stargate' if cx is sg else 'Ediacaran'} shot {sid}: kept '{t[:70]}'", lambda cx=cx, sid=sid, t=t: why(cx, sid, t) is None)
    check("words that are also towns are no town without 'Town, Region': Mobile, Reading, Nice, Bath, Split, Orange, Spring, "
          "Sunset - with it they are ('Mobile, Alabama', 'Nice, France', 'Split, Croatia', 'Spring, Texas')",
          lambda: all(not SP.title_places(t)[0] for t in ("Mobile home tour in Alabama", "Reading the news in England",
                                                         "Nice view of France", "Bath time in England", "Split screen Croatia",
                                                         "Orange sunset over Texas", "Beautiful Florida Sunset, all in the same sky"))
          and all(SP.title_places(t)[0] == {w} for t, w in (("Mobile, Alabama downtown", "mobile"), ("Nice, France", "nice"),
                                                           ("Split, Croatia old town", "split"), ("Spring, Texas homes", "spring"))))
    check("New England is no England; the White Cliffs of Dover with England are",
          lambda: "england" not in SP.title_places("Ocean Waves Beach Drone Footage || New England")[1]
          and "england" in SP.title_places("White Cliffs of Dover | England")[1])
    com = synth(TMP, "pt_com", SGT, SGS, "Stargate Abilene", com=True)
    check("a commentary video is never touched: no line places, the Pflugerville title kept",
          lambda: not any(F._line_places(com, s) for s in com.plan["shots"])
          and why(com, 4, "A Charming Texas Small Town | Exploring Downtown Pflugerville in 4K") is None)

    # ============================================================ 5. the samples as round 1's run left them (pinned)
    print("5. the samples as round 1's run left them (research/qa/footage_1110/fixtures/places_r2; skipped when absent)")
    real = {}
    for slug in ("zz-fl-stargate", "zz-fl-ediacaran"):
        ps = {f: pinned(f"{FIX}/{slug}/{f}") for f in ("plan.json", "words.json", "searches.json", "sources.json")}
        if not all(ps.values()):
            continue
        rd = os.path.join(TMP, "real", slug)
        os.makedirs(rd, exist_ok=True)
        shutil.copy2(ps["words.json"], os.path.join(rd, "words.json"))
        plan = json.load(open(ps["plan.json"], encoding="utf-8"))
        words = json.load(open(ps["words.json"], encoding="utf-8"))["words"]
        real[slug] = (names_cx(rd, words, plan["shots"], plan.get("subject") or ""),
                      json.load(open(ps["searches.json"], encoding="utf-8")).get("searches") or [],
                      json.load(open(ps["sources.json"], encoding="utf-8")))
    if len(real) < 2:
        why5 = "a pinned file changed (the FAIL above)" if BAD else "round 1's sample files are not on this PC"
        SKIP.append(f"5 ({why5})")
        print(f"  skip  {why5}")
    else:
        for slug, want in (("zz-fl-stargate", SG_PLACES), ("zz-fl-ediacaran", ED_PLACES)):
            cx = real[slug][0]
            got = {s["id"]: set(F._line_places(cx, s)) for s in cx.plan["shots"]}
            bad = {k: sorted(v) for k, v in got.items() if v != want.get(k)}
            check(f"{slug}: every shot's places on the real words / plan" + (f" - differs: {bad}" if bad else ""),
                  lambda bad=bad: not bad)
        for slug, sid, part in (("zz-fl-stargate", 4, "Pflugerville"), ("zz-fl-ediacaran", 12, "Dover")):
            cx, _, src = real[slug]
            t = str((src.get(str(sid)) or {}).get("title") or "")
            check(f"{slug} shot {sid}: round 1's pick '{t[:60]}' is refused (another place: {part})",
                  lambda cx=cx, sid=sid, t=t, part=part: part in (why(cx, sid, t) or ""))
        n = refused = 0
        wrong = []
        for slug, (cx, searches, _) in real.items():
            byq = {}
            for s in cx.plan["shots"]:
                for q in s.get("queries") or []:
                    byq.setdefault(q, []).append(s)
            for srch in searches:
                for s in byq.get(srch.get("q"), []):
                    lp = F._line_places(cx, s)
                    for h in srch.get("hits") or []:
                        n += 1
                        t = str(h.get("title") or "")
                        r = SP.place_reason(t, lp, cx.vsaid, cx.vpaired) if lp else None
                        refused += bool(r)
                        if r and "namesake" not in r and any(SP.has_name(t, p) for p in lp if p.lower() not in g["names"]):
                            wrong.append(f"{slug} {s['id']}: '{t[:50]}' ({r[:60]})")
        print(f"  info {n} hits x shots judged on the two samples' searches, {refused} refused as another place")
        check("no hit that names the line's own town / site is refused (but a namesake town; its state alone excuses no other town: "
              "'Bruni, TX' for Abilene)" + (f": {wrong[:3]}" if wrong else ""), lambda: n > 0 and not wrong)
except SystemExit:
    pass
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{len(BAD)} FAILED ({N[0]} checks)" if BAD else
      f"\nOK ({N[0]} checks) - {len(SKIP)} SKIPPED: {'; '.join(SKIP)}" if SKIP else f"\nALL OK ({N[0]} checks)")
sys.exit(1 if BAD else 0)
