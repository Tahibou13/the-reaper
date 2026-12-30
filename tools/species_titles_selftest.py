"""Footage round 3, gap 12 (bug mwb42qmv, the C2 shark case - a member's shark documentary): SPECIES IN TITLES. fetch's title test
took one shared word ('shark') and whole names came only from capitalised voice-over words, so "Tiger Shark Attack Caught on
Camera" and "Megalodon vs Great White Shark" passed a great-white line, while "Hammerhead school Galapagos 4K" was dropped by the
subject filter (no 'shark' in its title). Now the line's lower-case species phrase is a whole name (studio/subjectpool.py
species_head / video_species / line_species / title_species / species_named / species_reason, read by studio/fetch.py
_names_setup, _line_species, title_relevant, the hit rules and the subject filter). Offline: no network, no model - a made-up
10-line shark script (no member text) through the REAL fetch._names_setup / _line_species.

  .venv\\Scripts\\python.exe tools\\species_titles_selftest.py [--sp=<a copy of studio/subjectpool.py>]
      (--sp: the species rule from that file instead of studio/subjectpool.py - the old one FAILS these checks)

 1. the animal of a video (species_head): the subject's head noun, the Gemini planner's cut "Great White" through plan
    "subject_full" or the voice-over / must_show phrase; nothing for a subject that is no animal, nor for a team named after one
 2. fetch's setup on the shark script: the video's species, each line's species - lower case, said or in its must_show, named
    without the head word too ("a great white breaches", "scalloped hammerheads", "a hammerhead school")
 3. a great-white line: 16 titles of another species / an animal 'vs' the line does not say refused, 20 right ones kept (a
    word before 'Shark' is a species only when it is a known one - the head's sibling table or the video's own species: "Drone
    Captures Shark", "Paddleboarder Shark Encounter", "Best Shark Moments" name none)
 4. the other lines: hammerhead, tiger, megalodon, orca - and a line that names no species (the rule is off for it)
 5. fetch's title test (title_relevant species=): the species phrase is a whole name; the subject filter's species_named
 6. no species rule where there is no animal: the Stargate / Ediacaran samples, a commentary video, a team's video
 7. the sibling table next to SPECIES_HEADS (gap 29's prompt names later - critic H: one table)
"""
import importlib.util, json, os, re, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
N, BAD = [0], []


def ok(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what)
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)


def check(what, fn):
    """fn() -> bool; an error is a FAIL with its message (the old code lacks the species functions: a FAIL, never a crash)"""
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
    print(f"[species rule from {SPP}]")
else:
    from studio import subjectpool as SP                         # noqa: E402
from studio import fetch as F                                    # noqa: E402

# a made-up shark script (the C2 addendum's how-to-test list: a great white breaching off South Africa, cage diving, hunting seals
# with "breaches", a tiger shark, a hammerhead school, a whale shark feeding, megalodon, a dorsal fin, a broadcaster, "Jaws") -
# every species in lower case, as a voice-over says them
SHT = ("Off the coast of South Africa, the ocean explodes. When a great white breaches, it strikes a Cape fur seal from below at full "
       "speed. Divers watch from steel cages as the sharks circle the boat. The tiger shark, with its striped back, eats almost "
       "anything it finds. Around the Galapagos Islands, scalloped hammerheads gather in schools of hundreds. The whale shark, the "
       "biggest fish of all, feeds by filtering plankton. Millions of years ago, the extinct megalodon was more than twice the size "
       "of today's great white. A dorsal fin cuts the surface and the seals scatter. BBC's Blue Planet II filmed something new: a "
       "pair of orcas has been hunting great whites off Gansbaai. Since Jaws, people have feared these animals, but sharks kill "
       "fewer than ten people a year.")
# (id, the shot's first words, must_show, searches) - a planner's plan of it (shot 5's must_show in lower case, no 'shark')
SHS = [(1, "Off the coast", "Great white shark breaching off South Africa", ["great white shark breaching South Africa"]),
       (2, "When a great", "Great white shark breaching to catch a seal",
        ["great white shark breaching South Africa", "great white shark seal attack"]),
       (3, "Divers watch from", "Cage divers watching great white sharks circle", ["great white shark cage diving"]),
       (4, "The tiger shark,", "Tiger shark with a striped back swimming", ["tiger shark swimming"]),
       (5, "Around the Galapagos", "a hammerhead school", ["hammerhead shark school Galapagos"]),
       (6, "The whale shark,", "Whale shark filter feeding on plankton", ["whale shark feeding plankton"]),
       (7, "Millions of years", "Megalodon jaw next to a great white shark", ["megalodon shark size comparison"]),
       (8, "A dorsal fin", "A shark dorsal fin cutting the water surface", ["shark dorsal fin water surface"]),
       (9, "BBC's Blue Planet", "Orcas hunting great white sharks off Gansbaai", ["orcas hunting great white sharks Gansbaai"]),
       (10, "Since Jaws, people", "A great white shark swimming past the camera", ["great white shark swimming"])]
# (shot 7: "the extinct megalodon" is a species without its head - SPECIES_UNFILMED, the round 3 review)
SH_SPECIES = {1: {"great white"}, 2: {"great white"}, 3: {"great white"}, 4: {"tiger"}, 5: {"hammerhead"}, 6: {"whale"},
              7: {"great white", "megalodon"}, 8: set(), 9: {"great white"}, 10: {"great white"}}
# the Gemini planner's plan of it whose must_shows never say "great white shark" (the voice-over never does either: "a great white
# breaches", "great whites off Gansbaai") - plan "subject_full" is then the only place the head word comes from (the round 3 review:
# every 'Gemini planner' check passed with that read deleted, the must_shows' "great white shark" stood in for it)
SHS_GM = [(i, f, re.sub(r"(?i)\b(great white) shark(s?)\b", r"\1\2", ms), q) for i, f, ms, q in SHS]
# the two samples of section C (round 1's plans, tools/place_towns_selftest.py): no animal - the rule never runs there
SGT = ("Two hours west of Fort Worth, the ranch land of West Texas runs flat to the horizon. This is Abilene, a city of about 125,000 "
       "people. It was founded in 1881 when the railroad arrived, and the town grew up along the old Texas and Pacific tracks, "
       "shipping cattle to the east. West Texas offered cheap land, and the Texas and Pacific Railway in 1881 brought the cattle "
       "trade. Then the bulldozers came.")
SGS = [(1, "Two hours west", "Flat West Texas ranch land to the horizon", ["West Texas ranch land drone"]),
       (2, "This is Abilene,", "Abilene, Texas seen from above", ["Abilene Texas drone footage"]),
       (3, "It was founded", "Texas and Pacific Railway tracks in old Abilene", ["Texas and Pacific Railway Abilene"]),
       (4, "West Texas offered", "Cattle in West Texas", ["West Texas cattle ranch"]),
       (5, "Then the bulldozers", "Stargate Abilene buildings under construction", ["Stargate Abilene construction drone"])]
EDT = ("Long before dinosaurs, before fish, before anything with a backbone, the sea floor was home to creatures so strange that "
       "scientists still argue about what they were. Dickinsonia was a flat oval of ribbed segments. On the coast of Newfoundland, at "
       "Mistaken Point, thousands of these organisms still lie where volcanic ash buried them.")
EDS = [(1, "Long before dinosaurs,", "Strange Ediacaran creatures on the ancient sea floor", ["Ediacaran biota sea floor"]),
       (2, "Dickinsonia was a", "Dickinsonia, the ribbed oval Ediacaran fossil", ["Dickinsonia fossil"]),
       (3, "On the coast", "Mistaken Point fossil beds on the Newfoundland coast", ["Mistaken Point Newfoundland fossils"])]


def W(text, step=0.4):
    return [{"w": w, "s": round(i * step, 2), "e": round(i * step + step * 0.8, 2)} for i, w in enumerate(text.split())]


def at(words, needle):
    ws = needle.split()
    return next(words[k]["s"] for k in range(len(words)) if [x["w"] for x in words[k:k + len(ws)]] == ws)


class _Cx:
    pass


def synth(tmp, slug, text, rows, subject, com=False, **plan_keys):
    """a fetch context with fetch's own setup (_names_setup) on these words / shots (as fetch._setup sets subj_word before it)"""
    words = W(text)
    root = os.path.join(tmp, slug)
    os.makedirs(root, exist_ok=True)
    json.dump({"duration": words[-1]["e"] + 0.5, "words": words}, open(os.path.join(root, "words.json"), "w", encoding="utf-8"))
    shots = [{"id": i, "start": at(words, first), "kind": "video", "must_show": ms, "queries": list(q)} for i, first, ms, q in rows]
    for a, b in zip(shots, shots[1:]):
        a["end"] = b["start"]
    shots[-1]["end"] = words[-1]["e"] + 0.5
    cx = _Cx()
    cx.root, cx.com, cx.slug = root, com, slug
    cx.subj_word = SP.subject_word(subject)
    cx.plan = {"subject": subject, "shots": shots, **plan_keys}
    F._names_setup(cx)
    return cx


def shot_of(cx, sid):
    return next(s for s in cx.plan["shots"] if s["id"] == sid)


def lsp(cx, sid):
    """the line's species as fetch reads them -> (head, {key: raw}, the video's, the line's words)"""
    sp, lt = F._line_species(cx, shot_of(cx, sid))
    return cx.sp_head, sp, cx.vspecies, lt


def why(cx, sid, title):
    head, sp, vsp, lt = lsp(cx, sid)
    return SP.species_reason(title, head, sp, vsp, lt)


def names(sp):
    return {" ".join(r) for r in (sp or {}).values()}


TMP = tempfile.mkdtemp(prefix="species_titles_selftest_")
try:
    # ============================================================ 1. the animal of a video
    print("1. the animal of a video (subjectpool.species_head)")
    check("the subject's head noun: 'Great White Shark' -> shark, 'Sharks of the Galapagos' -> shark, 'Killer Whale' -> whale",
          lambda: SP.species_head("Great White Shark") == "shark" and SP.species_head("Sharks of the Galapagos") == "shark"
          and SP.species_head("Killer Whale") == "whale")
    check("the Gemini planner's cut 'Great White' (no head word): the head of the voice-over's / must_shows' 'great white "
          "shark(s)' phrase -> shark",
          lambda: SP.species_head("Great White") == "" and SP.species_head("Great White", [SHT, "Great white shark breaching"]) == "shark")
    check("no animal: Stargate Abilene, Ediacaran biota, Learjet 60, Tiger Woods, Red Bull, Shark Tank -> '' (the rule is off)",
          lambda: all(SP.species_head(s, [SHT]) == "" for s in ("Stargate Abilene", "Ediacaran biota", "Learjet 60", "Tiger Woods",
                                                               "Red Bull", "Shark Tank")))
    check("a brand / a person named with an animal's words, with their own voice-overs: 'Dodge Viper' + 'The Dodge Viper was built "
          "to scare. Like a real viper, it bit careless drivers' -> '' (one lower-case viper, one capitalised: the round 3 review), "
          "'Tiger Woods' + 'A Tiger Woods eagle on the 13th' -> '' (the cut subject's words never said in lower case)",
          lambda: SP.species_head("Dodge Viper", ["The Dodge Viper was built to scare. Like a real viper, it bit careless drivers."]) == ""
          and SP.species_head("Tiger Woods", ["A Tiger Woods eagle on the 13th"]) == ""
          and SP.species_head("Great White", ["When a great white breaches, it strikes", "Great white shark breaching"]) == "shark")
    check("a team named after an animal ('San Jose Sharks': the voice-over never says 'shark' in lower case) -> ''",
          lambda: SP.species_head("San Jose Sharks", ["The San Jose Sharks beat the Kings again. The Sharks are back."]) == ""
          and SP.species_head("San Jose Sharks", [SHT]) == "shark")

    # ============================================================ 2. fetch's setup: the video's and each line's species
    print("2. fetch's setup on the shark script (fetch._names_setup / _line_species)")
    cxs = {}
    for key, subj, extra, rows in (("agents", "Great White Shark", {}, SHS),
                                   ("gemini", "Great White", {"subject_full": "Great White Shark"}, SHS_GM),
                                   ("old", "Great White", {}, SHS), ("nofull", "Great White", {}, SHS_GM)):
        try:
            cxs[key] = synth(TMP, f"sp_{key}", SHT, rows, subj, **extra)
        except Exception as e:                                   # noqa: BLE001 - (the old code: the checks below FAIL)
            cxs[key] = None
            print(f"  (setup '{subj}' failed: {e.__class__.__name__}: {str(e)[:100]})")
    sh = cxs["agents"]
    check("the video's species (voice-over + must_shows + subject): great white, tiger, whale ('scalloped hammerheads' / 'a "
          "hammerhead school' name no 'shark' phrase - the head's sibling table knows them alone)",
          lambda: sh.sp_head == "shark" and names(sh.vspecies) == {"great white", "tiger", "whale"})
    for k in ("gemini", "old"):
        check(f"the same with the Gemini planner's subject 'Great White' ({'plan subject_full - its must_shows never say great white shark' if k == 'gemini' else 'no subject_full: the must_shows'})",
              lambda k=k: cxs[k].sp_head == "shark" and names(cxs[k].vspecies) == {"great white", "tiger", "whale"}
              and cxs[k].subj_word == "great")
    check("...and without plan subject_full on those must_shows: no head (the read is what turns the rule on there)",
          lambda: cxs["nofull"].sp_head == "" and cxs["nofull"].vspecies == {})
    for sid, want in SH_SPECIES.items():
        r = next(x for x in SHS if x[0] == sid)
        check(f"shot {sid} ('{r[1]} ...', must_show '{r[2][:40]}'): {sorted(want) or 'no species'}",
              lambda sid=sid, want=want: names(lsp(sh, sid)[1]) == want)
    check("a split piece's parent's must_show (ms_parent) names no species of the piece's own",
          lambda: names(F._line_species(sh, dict(shot_of(sh, 8), must_show="Tiger shark close up", ms_parent=True))[0]) == set()
          and names(F._line_species(sh, dict(shot_of(sh, 8), must_show="Tiger shark close up"))[0]) == {"tiger"})

    # ============================================================ 3. a great-white line: refused / kept
    print("3. the great-white breach line ('When a great white breaches, it strikes a Cape fur seal ...')")
    REFUSED = ["Tiger Shark Attack Caught on Camera", "Bull Shark Feeding Frenzy", "Mako Shark Jump", "Hammerhead Shark Close Encounter",
               "Nurse Shark Sleeping on the Reef", "Basking Shark Feeding in Cornwall", "Lemon Shark Pups in the Mangroves",
               "Blacktip Reef Shark Swimming", "Oceanic Whitetip Shark Encounter", "Galapagos Shark Diving",
               "Megalodon vs Great White Shark", "Great White vs Orca | Who Would Win?", "Great White and Tiger Shark Together",
               "Hammerheads at Cocos Island", "Mako Jump 4K", "Great Hammerhead Shark Hunting Stingrays",
               # (the round 3 review: megalodon without 'vs' - SPECIES_UNFILMED; Greenland, a country AND a shark; a sand tiger)
               "Megalodon Shark Caught on Camera", "Greenland Shark: the Oldest Vertebrate", "Sand Tiger Shark Feeding"]
    KEPT = ["Massive Great White Breach | Seal Island", "White Shark Breach 4K", "Seal Island, South Africa - White Sharks Hunting",
            "Huge Shark Jumps Out of Water", "Shark vs Seal", "Great White Shark vs Seal", "Discovery Shark Week Promo",
            "Killer Shark Attack", "Tiger Beach Bahamas Sharks", "Great White Shark Breaching in Slow Motion",
            "Shark Cage Diving: Expectations vs Reality", "Air Jaws: Great Whites of South Africa", "Shark Week 2024 | Best Breaches",
            "Surfer Shark Encounter Caught on Drone", "Kayak Shark Encounter", "Best Shark Moments of 2024", "Jaws Shark Attack Scene",
            "Drone Captures Shark Hunting Seal", "Paddleboarder Shark Encounter", "Flying Sharks of South Africa"]
    for t in REFUSED:
        check(f"refused '{t}'", lambda t=t: (why(sh, 2, t) or "").startswith(("another species", "another animal")))
    for t in KEPT:
        check(f"kept '{t}'", lambda t=t: lsp(sh, 2)[1] and why(sh, 2, t) is None)
    check("the reasons name it: 'another species: 'tiger shark' (the line names great white shark)', the vs side ('megalodon')",
          lambda: why(sh, 2, REFUSED[0]) == "another species: 'tiger shark' (the line names great white shark)"
          and "'megalodon" in why(sh, 2, "Megalodon vs Great White Shark") and "another animal" in why(sh, 2, REFUSED[11]))

    # ============================================================ 4. the other lines
    print("4. the other lines")
    for sid, kept, refused in (
            (5, ["Hammerhead school Galapagos 4K", "Scalloped Hammerheads Cocos Island", "Great Hammerhead Shark", "Sharks of the Galapagos"],
             ["Great White Shark Attack", "Whale Shark at Darwin Arch", "Galapagos Shark Feeding Frenzy"]),
            (4, ["Tiger Shark Attack Caught on Camera", "Tiger Sharks of Tiger Beach"], ["Great White Shark vs Seal", "Bull Shark Feeding Frenzy"]),
            (7, ["Megalodon vs Great White Shark", "MEGALODON: The Monster Shark Lives"], ["Tiger Shark Size Comparison"]),
            (9, ["Orcas Hunting Great White Sharks", "Orca vs Great White", "Killer Whale vs Great White Shark",
                 "Killer Whales vs Great Whites", "Great White Shark vs Killer Whale"],
             ["Tiger Shark vs Orca", "Mako Shark Jump", "Megalodon vs Great White Shark"])):
        check(f"shot {sid}: kept {kept}, refused {refused}",
              lambda sid=sid, kept=kept, refused=refused: all(why(sh, sid, t) is None for t in kept)
              and all(why(sh, sid, t) for t in refused))
    check("shot 8 ('A dorsal fin cuts the surface ...') names no species: the rule is off for it (a tiger shark title kept)",
          lambda: lsp(sh, 8)[1] == {} and why(sh, 8, "Tiger Shark Attack Caught on Camera") is None)

    # ============================================================ 5. fetch's title test and subject filter
    print("5. fetch's title test (title_relevant species=) and the subject filter (species_named)")
    q = "great white shark breaching South Africa"
    spk = lambda sid: (sh.sp_head, lsp(sh, sid)[1], sh.vspecies)
    check("'Tiger Shark Attack Caught on Camera' shares only 'shark' with a great-white search: no evidence (it was)",
          lambda: F.title_relevant(q, "Tiger Shark Attack Caught on Camera", None, spk(2)) is False
          and F.title_relevant(q, "Tiger Shark Attack Caught on Camera") is True)
    check("'White Shark Breach 4K' (the line's species, without 'great') and 'Shark Breach Slow Motion' (no species named: the picture "
          "check decides) pass; 'Great Barrier Reef 4K' ('great' of 'great white' alone) does not",
          lambda: F.title_relevant(q, "White Shark Breach 4K", None, spk(2)) and F.title_relevant(q, "Shark Breach Slow Motion", None, spk(2))
          and F.title_relevant(q, "Great Barrier Reef 4K", None, spk(2)) is False)
    check("the whale-shark line: 'Humpback Whale Breach' is no evidence ('whale' of 'whale shark'), 'Whale Shark Feeding Frenzy' is",
          lambda: F.title_relevant("whale shark feeding plankton", "Humpback Whale Breach", None, spk(6)) is False
          and F.title_relevant("whale shark feeding plankton", "Whale Shark Feeding Frenzy", None, spk(6)))
    check("the subject filter's species_named: 'Hammerhead school Galapagos 4K' names the hammerhead line's species, 'Massive Great "
          "White Breach | Seal Island' the breach line's; 'Discovery Shark Week Promo' names none",
          lambda: SP.species_named("Hammerhead school Galapagos 4K", "shark", lsp(sh, 5)[1])
          and SP.species_named("Massive Great White Breach | Seal Island", "shark", lsp(sh, 2)[1])
          and not SP.species_named("Discovery Shark Week Promo", "shark", lsp(sh, 2)[1]))

    # ============================================================ 6. no species rule without an animal
    print("6. no species rule where the video has no animal")
    sg = ed = com = team = None
    try:
        sg = synth(TMP, "sp_sg", SGT, SGS, "Stargate Abilene")
        ed = synth(TMP, "sp_ed", EDT, EDS, "Ediacaran biota")
        com = synth(TMP, "sp_com", SHT, SHS, "Great White Shark", com=True)
        team = synth(TMP, "sp_team", "The San Jose Sharks beat the Kings again. The Sharks are back in the playoffs.",
                     [(1, "The San Jose", "San Jose Sharks players celebrating", ["San Jose Sharks highlights"])], "San Jose Sharks")
    except Exception as e:                                       # noqa: BLE001
        print(f"  (setup failed: {e.__class__.__name__}: {str(e)[:100]})")
    for name, cx in (("the Stargate sample ('West Texas offered cheap land', 'the Texas and Pacific Railway in 1881')", sg),
                     ("the Ediacaran sample", ed), ("a commentary video of the shark script", com), ("a hockey team's video", team)):
        check(f"{name}: no head, no species on any line, no title refused for one",
              lambda cx=cx: cx.sp_head == "" and cx.vspecies == {} and all(F._line_species(cx, s) == ({}, "") for s in cx.plan["shots"])
              and all(F.title_relevant(s["queries"][0], "Tiger Shark Attack " + s["queries"][0], None, None) for s in cx.plan["shots"]))

    # ============================================================ 7. the sibling table (critic H)
    print("7. the sibling table next to SPECIES_HEADS (gap 29 later: its prompt names)")
    check("SPECIES_SIBLINGS['shark']: great white, tiger, hammerhead, whale, mako ... (never megalodon - gap 32: unfilmable); every "
          "head of it is in SPECIES_HEADS",
          lambda: {"great white", "tiger", "hammerhead", "whale", "mako"} <= set(SP.SPECIES_SIBLINGS["shark"])
          and "megalodon" not in SP.SPECIES_SIBLINGS["shark"] and set(SP.SPECIES_SIBLINGS) <= SP.SPECIES_HEADS)
    check("...megalodon in its own table (SPECIES_UNFILMED: a species a title names, never a picture prompt); one name per "
          "species ('ragged tooth' is the sand tiger: out)",
          lambda: "megalodon" in SP.SPECIES_UNFILMED["shark"] and "ragged tooth" not in SP.SPECIES_SIBLINGS["shark"])

    # ============================================================ 8. the round 3 review's cases
    print("8. the round 3 review: known species only on the voice-over side too, one animal under two names, a sand tiger")
    # (an ordinary sentence and a must_show of a crowd - 'some' / 'multiple' / 'tagged' / 'hooked' were read as species and every
    # great-white / tiger title of their lines was refused)
    sho = sxw = None
    try:
        sho = synth(TMP, "sp_open", SHT + " Some sharks never stop swimming. Scientists have tagged sharks across the Atlantic. Hooked "
                    "sharks are often released alive.",
                    [r if r[0] != 8 else (8, r[1], "Multiple sharks circling near the surface", r[3]) for r in SHS], "Great White Shark")
        sxw = synth(TMP, "sp_whale", "Baleen whales filter krill from the water. Toothed whales hunt fish and squid.",
                    [(1, "Baleen whales filter", "Baleen whales filter feeding on krill", ["baleen whale feeding krill"]),
                     (2, "Toothed whales hunt", "Toothed whales hunting", ["toothed whale hunting"])], "Humpback Whale")
    except Exception as e:                                       # noqa: BLE001
        print(f"  (setup failed: {e.__class__.__name__}: {str(e)[:100]})")
    check("'Some sharks never stop swimming.', 'have tagged sharks', 'Hooked sharks' and a must_show 'Multiple sharks circling' leave "
          "the video's species great white / tiger / whale - the dorsal-fin line names none",
          lambda: names(sho.vspecies) == {"great white", "tiger", "whale"} and lsp(sho, 8)[1] == {}
          and all(names(lsp(sho, k)[1]) == names(lsp(sh, k)[1]) for k in (2, 4, 10)))
    for sid, t in ((8, "Great White Shark Dorsal Fin Cutting the Surface"), (2, "Multiple Great White Sharks Feeding on Whale Carcass"),
                   (2, "Some of the Biggest Great Whites Ever Filmed"), (2, "Tagged Great White Shark Tracked Across the Atlantic"),
                   (4, "Some Tiger Sharks Eat Anything"), (4, "Tiger Shark Hooked and Released")):
        check(f"...shot {sid} keeps '{t}'", lambda sid=sid, t=t: why(sho, sid, t) is None)
    check("a whale video (no sibling table): 'Baleen whales filter krill' names no species - 'Humpback Whale Lunge Feeding on Krill' "
          "and 'Blue Whale Feeding on Krill' kept; 'Toothed whales hunt' keeps 'Humpback Whale Song'",
          lambda: sxw.sp_head == "whale" and lsp(sxw, 1)[1] == {} and lsp(sxw, 2)[1] == {}
          and why(sxw, 1, "Humpback Whale Lunge Feeding on Krill") is None and why(sxw, 1, "Blue Whale Feeding on Krill") is None
          and why(sxw, 2, "Humpback Whale Song") is None)
    # (killer whale = orca on both sides of a 'vs')
    check("'killer whale' is an orca: the orca line keeps 'Killer Whale vs Great White Shark'; a line saying 'killer whales' keeps "
          "'Orca vs Great White Shark'; the breach line still refuses 'Killer Whale vs Great White Shark' and 'Blue Whale vs Great White'",
          lambda: why(sh, 9, "Killer Whale vs Great White Shark") is None
          and SP.species_reason("Orca vs Great White Shark", "shark", {frozenset({"white"}): ("great", "white")}, sh.vspecies,
                                "two killer whales hunting a great white") is None
          and "('orca')" in (why(sh, 2, "Killer Whale vs Great White Shark") or "")
          and "('blue whale')" in (why(sh, 2, "Blue Whale vs Great White") or ""))
    check("a sand tiger is no tiger shark: the tiger line refuses 'Sand Tiger Shark Feeding' and 'Sand Tigers of North Carolina' "
          "('sand tiger shark'), keeps 'Tiger Shark Attack' and 'Tiger Shark Striped Back 4K'; the hammerhead line keeps "
          "'Scalloped Hammerhead Shark'",
          lambda: "'sand tiger shark'" in (why(sh, 4, "Sand Tiger Shark Feeding") or "")
          and "'sand tiger shark'" in (why(sh, 4, "Sand Tigers of North Carolina") or "")
          and why(sh, 4, "Tiger Shark Attack") is None and why(sh, 4, "Tiger Shark Striped Back 4K") is None
          and why(sh, 5, "Scalloped Hammerhead Shark") is None)
    check("'Greenland' is a country AND a shark: a Greenland-shark title names a species on the great-white line",
          lambda: "'greenland shark'" in (why(sh, 2, "Greenland Shark: the Oldest Vertebrate") or ""))
    # (one animal under two names, through fetch's setup: cx.vsp_alias - SP.species_aliases)
    HNT = ("The Asian giant hornet, nicknamed the murder hornet, is the world's largest hornet. In 2019, the first murder hornets "
           "were found in Washington State. Beekeepers fear them.")
    hn = None
    try:
        hn = synth(TMP, "sp_hornet", HNT, [(1, "The Asian giant", "Asian giant hornet close up", ["asian giant hornet"]),
                                           (2, "In 2019, the", "Murder hornets found in Washington State", ["murder hornet washington"])],
                   "Asian Giant Hornet")
    except Exception as e:                                       # noqa: BLE001
        print(f"  (setup failed: {e.__class__.__name__}: {str(e)[:100]})")
    check("'The Asian giant hornet, nicknamed the murder hornet': one animal - the murder-hornet line keeps 'Asian Giant Hornet Found "
          "in Washington State' (it was 'another species')",
          lambda: hn.sp_head == "hornet" and frozenset({"murder"}) in hn.vsp_alias.get(frozenset({"asian"}), ())
          and why(hn, 2, "Asian Giant Hornet Found in Washington State") is None
          and SP.species_reason("Asian Giant Hornet Found in Washington State", "hornet",
                                SP.line_species("hornet", "the first murder hornets were found", "", hn.vspecies), hn.vspecies,
                                "the first murder hornets were found"))
    GZ = "The grizzly bear is a North American brown bear. Each summer, the grizzly bears gather at the falls to catch salmon."
    gsp = SP.video_species("bear", [GZ], "Grizzly Bear")
    gl = "Each summer, the grizzly bears gather at the falls to catch salmon."
    check("'The grizzly bear is a North American brown bear': the grizzly line keeps 'Brown Bears Catching Salmon at Brooks Falls'; "
          "two species of one sentence with no 'is a' / 'nicknamed' / ', or' between them stay two (the great-white line refuses "
          "'Tiger Shark Attack')",
          lambda: SP.species_reason("Brown Bears Catching Salmon at Brooks Falls", "bear",
                                    SP.line_species("bear", gl, "", gsp, SP.species_aliases("bear", [GZ])), gsp, gl) is None
          and SP.species_aliases("shark", ["Is it a great white shark or a tiger shark?",
                                           "The tiger shark is a bigger fish than the great white shark."]) == {}
          and (why(sh, 2, "Tiger Shark Attack") or "").startswith("another species"))
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{len(BAD)} FAILED ({N[0]} checks)" if BAD else f"\nALL OK ({N[0]} checks)")
sys.exit(1 if BAD else 0)
