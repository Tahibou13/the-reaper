"""Checks for a countdown's entry names (studio/plan_gemini.py list mode, studio/footcheck.py) - no network, no Gemini, nothing
written outside a temp folder. Bug mw6n8rin (2026-11-07): a countdown of 11 cruise RULES ("Number 10. For most first timers ...")
was taken for a top list of named things - its entries were named For / Your / If Disney / Those Christmas / After, every shot's
search got that word glued on ('For Royal Caribbean cruise ship': 205 of 215 searches) and the planner's own searches were gone.
    python tools/countdown_names_selftest.py"""
import copy, os, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import plan_gemini as PG

ok = bad = 0


def check(name, fn):
    """fn() -> True / False; an error is a FAIL with its message"""
    global ok, bad
    try:
        cond, why = bool(fn()), ""
    except Exception as e:                                          # a selftest reports every error as a FAIL
        cond, why = False, f"  ({e.__class__.__name__}: {e})"
    ok, bad = (ok + 1, bad) if cond else (ok, bad + 1)
    print(("  ok   " if cond else "  FAIL ") + name + why)


def W(text):
    """the words.json words of a voice-over that says this text: one word every 0.4 s"""
    return [{"w": w, "s": round(i * .4, 2), "e": round(i * .4 + .3, 2)} for i, w in enumerate(text.split())]


def names(text, script=None):
    return [n for _, n in PG.list_entries(W(text), script)]


RULES = ("Eleven rules for your first cruise. Number 11. This is the one most people skip. Number 10. For most first timers, the "
         "cheapest inside cabin is the smart pick. Number 9. Your drinks package is not always worth it. Number 8. If Disney is on "
         "your list, book it a year early. Number 7. Open seating at dinner sounds fun, but it rarely is. Number 6. Your cabin "
         "location decides how well you sleep. Number 5. Your first day on board is the best day to book the spa. Number 4. Baby "
         "wipes are the most useful thing you can pack. Number 3. Those Christmas sailings sell out first. Number 2. After the "
         "muster drill, head straight to the pool deck. Number 1. Your excursions should be booked with the cruise line.")

print("a countdown of tips / rules is no list (bug mw6n8rin)")
check("the member's kind of voice-over (11 rules, 'Number 10. For ...'): no list mode", lambda: names(RULES) == [])
check("...the same text as script.txt", lambda: names(RULES, RULES) == [])
_qs = ["cruise ship at sea aerial", "Royal Caribbean cruise ship", "inside cabin cruise ship", "cruise drinks package bar",
       "Disney Wish cruise ship", "cruise ship main dining room", "cruise ship midship balcony cabin", "cruise ship spa room",
       "baby wipes packing suitcase", "Christmas cruise ship decorations", "cruise muster drill lifejackets", "shore excursion tour bus"]
_w = W(RULES)
_at = [0.0] + [x["s"] + .1 for x in _w if x["w"] == "Number"]
plan = {"subject": "cruise ships", "shots": [{"id": k + 1, "start": t, "kind": "video", "queries": [q]} for k, (t, q) in enumerate(zip(_at, _qs))]}
before, logs = copy.deepcopy(plan), []
got = PG.apply_list(plan, _w, log=logs.append)
check("apply_list leaves every search as planned (no 'For Royal Caribbean cruise ship') and keeps the subject",
      lambda: got == [] and plan == before)
check("...and says why in the log ('numbered entries (11), but only N name an item ... no list mode')",
      lambda: any("numbered entries (11)" in x and "name an item" in x and "no list mode" in x for x in logs))
check("a dash or a comma after the number: no list", lambda: names(
    "Number 5 — For first timers, an inside cabin works. Number 4 — Your drinks package is not worth it. Number 3 — "
    "If Disney is your pick, book early. Number 2 — Open seating is chaos. Number 1 — Baby wipes fix everything.") == []
    and names("Number 5, For first timers an inside cabin works. Number 4, Your drinks package is not worth it. Number 3, If "
              "Disney is your pick book early. Number 2, Open seating is chaos. Number 1, Baby wipes fix everything.") == [])
check("tips that open on their verb ('Book your ...', 'Pack a ...', 'Skip the ...'): no list", lambda: names(
    "Number 6. Book your excursions with a local operator. Number 5. Pack a power strip. Number 4. Skip the buffet at noon. "
    "Number 3. Download the cruise app before you board. Number 2. Tip your cabin steward on day one. Number 1. Bring a lanyard.")
    == [])
check("'Make sure ...', 'Try to ...', 'Do not ...', 'Remember to ...': no list", lambda: names(
    "Number 5. Make sure your passport is valid. Number 4. Try to book a balcony cabin. Number 3. Do not skip the muster drill. "
    "Number 2. Remember to tip the crew. Number 1. Learn a few words of the local language.") == [])
check("a script pasted from Word (curly apostrophes in Don't, You're, It's): no list", lambda: names(
    "Number 5. Don’t book the first cruise you see. Number 4. You’re allowed two bottles of wine. Number 3. It’s "
    "cheaper to fly in a day early. Number 2. Here’s the trick with tipping. Number 1. That’s why you pack a lanyard.") == [])
check("a countdown of reasons ('Because ...', 'Honestly ...', 'Here's ...'): no list", lambda: names(
    "Number 5. Because the ships keep getting bigger. Number 4. Since prices rose, deals are rare. Number 3. Honestly the food "
    "is better now. Number 2. Actually the cabins are bigger too. Number 1. Here's the real reason: the crew.") == [])
check("a one-word question is no name ('Why?', 'Right?')",
      lambda: PG.script_entries("Number 2. Why? Because it works. Number 1. Right? Nobody tells you.") == [(2, ""), (1, "")])
check("an entry that names nothing does not borrow the next entry's number, and a year alone is no name",
      lambda: PG.script_entries("Number 11. This is the one most people skip. Number 10. The Arksen 85. Number 9. 2019 was the "
                                "year it changed.") == [(11, ""), (10, "Arksen 85"), (9, "")])
check("the rule: at least 3 entries, and at least 3 in 4 of the numbered lines, name an item",
      lambda: PG.named_entries([(4, "A"), (3, "B"), (2, "C"), (1, "")]) == [(4, "A"), (3, "B"), (2, "C")]
      and PG.named_entries([(5, "A"), (4, "B"), (3, "C"), (2, ""), (1, "")]) == []
      and PG.named_entries([(2, "A"), (1, "B")]) == [])
check("a first-person countdown ('Whenever I book ..., I ...'): no list - 'I' is never part of a name", lambda: names(
    "Number 5. Whenever I book a cruise, I check the deck plan. Number 4. The first thing I do on board is find the spa. "
    "Number 3. Every night I leave a tip for the steward. Number 2. When I pack, I always bring a lanyard. Number 1. Before I "
    "board, I print every document.") == [])
check("tips of a verb + a bare word ('Bring cash', 'Check in online', 'Ask for a table') and 'Nobody / Everyone ...': no list",
      lambda: names("Number 6. Check in online before you leave home. Number 5. Ask for a table by the window. Number 4. Bring "
                    "cash for the crew. Number 3. Look for the hidden pool on deck five. Number 2. Eat late on the first night. "
                    "Number 1. Stay on board in busy ports.") == []
      and names("Number 5. Nobody tells you how loud the pool deck gets. Number 4. Everyone forgets the time change. Number 3. "
                "Whatever you do, keep your key card on you. Number 2. Another trick is to eat at the buffet late. Number 1. No "
                "one reads the daily planner, but you should.") == [])
check("tips that open on other everyday verbs ('Enjoy the ...', 'Explore the ...', 'Be ready ...', 'Let your ...'): no list",
      lambda: names("Number 6. Enjoy the sunset from the top deck. Number 5. Explore the port on foot. Number 4. Hydrate the day "
                    "after a late night. Number 3. Relax by the quiet pool. Number 2. Be ready for sea days. Number 1. Let your "
                    "kids join the club.") == [])

print("a real top list keeps its names")
check("test 6's script: a name alone, an article, an apposition, more of the name",
      lambda: PG.script_entries("Number thirteen. The Arksen 85. Number twelve. Dirona, a customised Nordhavn 52. Number eleven. "
                                "Turmoil. Number four. La Datcha, the first SeaXplorer 77 from Damen Yachting, delivered in 2020. "
                                "Number two. The Arctic P. A tug. Number one. Octopus.")
      == [(13, "Arksen 85"), (12, "Dirona Nordhavn 52"), (11, "Turmoil"), (4, "La Datcha SeaXplorer 77"), (2, "Arctic P"),
          (1, "Octopus")])
check("a name that opens its sentence with a verb stays a name (Japan has ..., Turmoil was ...)",
      lambda: names("Number five. Japan has the most vending machines. Number four. Norway funds everything with oil. Number "
                    "three. Brazil grows the most coffee. Number two. Canada has the most lakes. Number one. Russia spans eleven "
                    "time zones.") == ["Japan", "Norway", "Brazil", "Canada", "Russia"]
      and names("Number three. Turmoil was a supply vessel before her refit. Number two. Legend carries two helicopters. Number "
                "one. Ragnar has an ice-class hull.") == ["Turmoil", "Legend", "Ragnar"])
check("'Coming in at number three is the Ferrari SF90' / 'At number two, ...': the opening words are no part of the name",
      lambda: names("Number three. Coming in at number three is the Ferrari SF90. Number two. At number two, the Lamborghini "
                    "Revuelto. Number one. McLaren 750S.") == ["Ferrari SF90", "Lamborghini Revuelto", "McLaren 750S"])
check("the tip-verb rule leaves names alone (an apposition, 'the Great', 'to' + a name)",
      lambda: [n.split()[0] for _, n in PG.script_entries(
          "Number four. Japan, the land of vending machines. Number three. Alexander the Great conquered Persia. Number two. "
          "Messi to Inter Miami shocked the world. Number one. Genghis Khan built the largest empire.")]
      == ["Japan", "Alexander", "Messi", "Genghis"])
check("...and a name that opens on a tip's verb keeps it ('Clean Bandit topped ...', 'Walk the Line won ...', 'Let It Be ...')",
      lambda: [n.split()[0] for _, n in PG.script_entries(
          "Number four. Clean Bandit topped the charts. Number three. Walk the Line won an Oscar. Number two. Let It Be closed "
          "the Beatles story. Number one. Relax was banned by the BBC.")] == ["Clean", "Walk", "Let", "Relax"])
check("a title that opens with a little word stays whole ('Your Name.', 'For Honor.', 'Get Out.')",
      lambda: PG.script_entries("Number three. Your Name. A body-swap story. Number two. For Honor. A sword game. Number one. Get "
                                "Out. A horror film.") == [(3, "Your Name"), (2, "For Honor"), (1, "Get Out")])
check("a brand that starts with a digit is a name (7-Eleven, 3M)",
      lambda: PG.script_entries("Number two. 7-Eleven has the most stores. Number one. 3M makes the Post-it note.")
      == [(2, "7-Eleven"), (1, "3M Post-it")])
TEASE = ("Number six is for sailors who want speed and comfort. The HH66. Number five is the boat that nobody guesses, the Pearl "
         "82. Number four is the boat your marina neighbours ask about. The Hy Vista 75. Number three is where we leave pleasure "
         "boating behind. The Chio Lee 130 Explorer.")
check("a name in the sentence after a teaser ('Number six is for sailors who ... . The HH66.', a real yacht list): still a list",
      lambda: names(TEASE) == ["HH66", "Pearl 82", "Hy Vista 75", "Chio Lee 130 Explorer"] and names(TEASE, TEASE) == names(TEASE))
check("...but never the next entry's name ('Number 3. This one shocked everyone. Number 2, the McLaren F1.')",
      lambda: PG.script_entries("Number 4. The Ferrari F40. Number 3. This one shocked everyone. Number 2, the McLaren F1. "
                                "Number 1. The Porsche 918.") == [(4, "Ferrari F40"), (3, ""), (2, "McLaren F1"), (1, "Porsche 918")])
check("a name before 'the' / 'a' / 'to the' with no comma (a transcript) stays the name ('Everest the tallest ...')",
      lambda: [n.split()[0] for n in names("Number 4. Everest the tallest mountain on Earth. Number 3. Lhotse a neighbour of "
                                             "Everest. Number 2. Ronaldo to the Saudi league. Number 1. Denali the coldest climb.")]
      == ["Everest", "Lhotse", "Ronaldo", "Denali"])
_lw = W("Number three. Turmoil. Number two. Latitude. Number one. Octopus.")
plan2 = {"subject": "expedition yachts", "shots": [{"id": 1, "start": .5, "queries": ["explorer yacht ice"]},
                                                   {"id": 2, "start": 1.5, "queries": ["Latitude yacht arctic"]},
                                                   {"id": 3, "start": 2.9, "queries": ["Octopus yacht"]}]}
PG.apply_list(plan2, _lw, log=lambda *a: None)
check("list mode keeps the planner's own searches of a shot it rewrites (queries_planned), and only of those",
      lambda: plan2["shots"][0]["queries"] == ["Turmoil explorer yacht ice"]
      and plan2["shots"][0].get("queries_planned") == ["explorer yacht ice"]
      and "queries_planned" not in plan2["shots"][1] and plan2["shots"][1]["queries"] == ["Latitude yacht arctic"]
      and [e["name"] for e in plan2["list"]] == ["Turmoil", "Latitude", "Octopus"] and plan2["subject_was"] == "expedition yachts")
_tw = W("Number 4. The Ferrari F40. Number 3. This one shocked everyone. Koenigsegg built the Jesko for speed. Number 2. The "
        "McLaren F1. Number 1. The Porsche 918.")
_ts = [x["s"] + .1 for x in _tw if x["w"] == "Number"]
plan3 = {"subject": "hypercars", "shots": [{"id": k + 1, "start": t, "queries": [q]} for k, (t, q) in enumerate(zip(_ts, [
    "Ferrari F40 red classic", "Koenigsegg Jesko hypercar track", "McLaren F1 central seat", "Porsche 918 hybrid"]))]}
PG.apply_list(plan3, _tw, log=lambda *a: None)
check("an entry that names nothing keeps its shots as planned (not 'Ferrari F40 Koenigsegg Jesko ...' from the entry before)",
      lambda: plan3["shots"][1]["queries"] == ["Koenigsegg Jesko hypercar track"] and "entry" not in plan3["shots"][1]
      and [e["name"] for e in plan3["list"]] == ["Ferrari F40", "McLaren F1", "Porsche 918"])

print("a bare countdown heading ('7. Polar Bound' - the Smart finder's boat test, run B, 2026-11-16: Polar Bound's 13 lines were "
      "labelled Northabout)")
check("a bare number heading that continues the countdown is an entry, named by its leading name words (not 'Polar Bound "
      "14.6-meter Papa Tahibou TALL')", lambda: names(
          "Number 9. Hanse Explorer. She is big. Number eight, Northabout. She is small. 7. Polar Bound A 14.6-meter aluminium "
          "motor yacht owned by Papa Tahibou TALL Scott Calper. Number six, Ragnar. She was a tug.")
      == ["Hanse Explorer", "Northabout", "Polar Bound", "Ragnar"])
check("...bare headings ALONE are no countdown (2026-11-16 verify: tips / steps written '5. Always ...' / '1. Download ...' stay what main made of them - no list); a number inside a sentence ('It costs 5. That') never a heading", lambda: PG.script_entries("3. The Ferrari F40. A legend. 2. The McLaren F1. Three seats. 1. The Porsche 918. Hybrid.") == [] and PG.script_entries("5. Always back up your files. 4. Never reuse a password. 3. Use a manager.") == [] and PG.script_entries("It costs 5. That is cheap. Number 3. The Ferrari F40. Number 2. The McLaren F1. Number 1. The Porsche 918.") == [(3, "Ferrari F40"), (2, "McLaren F1"), (1, "Porsche 918")]
      and names("In 2012, she left. It costs 5. That is a lot. Number 3. Turmoil. Number 2. Latitude. Number 1. Octopus.")
      == ["Turmoil", "Latitude", "Octopus"])

print("footcheck reads the same entries (no YouTube search here: the search is a stand-in)")
from studio import footcheck as FC
import studio.fetch as _F, studio.ytlock as _YL
searched = []


class _NoLock:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


_F._yt_search = lambda q, limit=20, cc=False, **k: searched.append(q) or []
_YL.YtLock = _NoLock
FC.GAP = 0
tmp = tempfile.mkdtemp(prefix="countdown_names_")
open(os.path.join(tmp, "rules.txt"), "w", encoding="utf-8").write(RULES)
open(os.path.join(tmp, "yachts.txt"), "w", encoding="utf-8").write(
    "Thirteen expedition yachts. Number three. The Arksen 85. A new explorer yacht. Number two. Dirona, a customised Nordhavn "
    "52. Number one. Octopus. The yacht that started it all.")


def _run(name):
    try:
        return FC.main([os.path.join(tmp, name)]), ""
    except SystemExit as e:
        return None, str(e.code)


r_rules, msg = _run("rules.txt")
check("a rules script: 'not a top list', not one search for junk names (Disney / Open / Baby ...)",
      lambda: r_rules is None and "not a top list" in msg and searched == [])
del searched[:]
r_list, _ = _run("yachts.txt")
check("a real list: one search per entry, by its name", lambda: r_list == 1 and len(searched) == 3
      and [q.split()[0] for q in searched] == ["Arksen", "Dirona", "Octopus"])

print(f"\n{ok} ok, {bad} failed")
sys.exit(1 if bad else 0)
