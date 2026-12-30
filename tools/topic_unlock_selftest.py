"""Footage round 3, batch 10 (gap 33 - a live run 2026-11-13, the Panama Canal): the topic-explainer call (plan_gemini.topic_share,
prepare) and its search rewrite (plan_gemini.unlock_queries). The script said "Panama" in 6 of 46 sentences (13 %) and "the canal"
in 10 more, so it became a topic explainer and "Panama" left 22 searches: "Panama Canal locks ship lifted" -> "locks ship lifted",
"Panama Canal yellow fever sanitation" -> "Canal yellow fever sanitation", "SS Ancon 1914 Panama Canal" -> "SS Ancon 1914 Canal",
and ANOTHER name broke: "Panama City bridge ship drone" -> "City bridge ship drone".
Offline: inline voice-overs (W()), a temp projects/ for prepare(); the real Panama words.json + planner part of that run when they
are on this PC (SKIPPED otherwise).

  .venv\\Scripts\\python.exe tools\\topic_unlock_selftest.py      -> "ALL OK (N checks)" or the failed checks (exit 1)

 1. a sentence that says the subject back by its head counts (subjectpool.says_head through topic_share): "The canal finally
    opened", "the canal was run", "the canal's biggest problem", "across the canal.", "Building the canal moved more earth", "the
    canal and its locks" - never "the canal zone", "a canal", "the Suez Canal", "the Canal Zone", "the canal of Suez", "the
    canal-building years", "the solar cells / panel / supply chain", "the solar and wind farms", "the solar powered homes",
    "the marine life", "the Marine Corps"
 2. the Panama Canal (inline): its share is over TOPIC_SHARE, prepare() calls it no topic explainer, so the merge's rewrite never
    runs - the 3 bad rewrites and "City bridge ship drone" never happen
 3. a REAL topic explainer's rewrite: a line that says the subject back keeps it ("SS Ancon 1914 Panama Canal"), "a canal pilot"
    does not; a subject word inside another name stays ("Panama City", "Isthmus of Panama", "Gulf of Panama", "Colon Panama City",
    "Suez Canal") while the glued whole phrase still goes
 4. as before: test 7 (Perovskite solar: "Sharp Corporation factory", the must_show for a short rest, "the solar cells" never
    count), a one-word subject glued onto another name, a real topic explainer's prompt (the planner agents' split reads prepare's), Stargate Abilene's whole rewrite (the
    setting kept), Mercury Marine (26 %: no topic explainer, "the marine life" never counts)
 5. the real Panama run (words.json + plan_parts/c1.json of zz-eff-panama): share >= TOPIC_SHARE, no topic explainer; forced
    through the rewrite anyway, "SS Ancon 1914 Panama Canal" and "Panama City bridge ship drone" stay
 6. the review of gap 33 (each check failed on batch 10's first commit): a split piece ending "...the marine" (next: "life of the
    lake") says no Mercury Marine; no head for "Isle of Man" / "Bay of Pigs" / "Formula One" / "Iron Man" ("the man who" is no
    subject: an exoskeleton explainer stays one); a comparative explainer stays a topic explainer - "the bridge" after the Tacoma
    Narrows Bridge is Tacoma's (Golden Gate Bridge, Silicon Valley Bank, Spanish flu, Roswell incident), "the river" of the
    Colorado River still counts; "said that solar would", "proof that solar could scale" say no "the"; "the Canal of the
    Pharaohs", "the Bridge of the Americas", "the dam at Glen Canyon" are other ones
"""
import contextlib, copy, io, json, os, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
TMP = tempfile.mkdtemp(prefix="topic_unlock_selftest_")
REAL = os.path.join(os.path.expanduser("~"), "Documents", "ewc_efftest", "projects", "zz-eff-panama")   # (read only)
N, BAD, SKIP = [0], [], []


def ok(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what)
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)


def check(what, fn):
    """fn() -> bool; an error is a FAIL with its message (never a crash)"""
    try:
        cond, why = bool(fn()), ""
    except Exception as e:                                       # noqa: BLE001 - a selftest reports every error as a FAIL
        cond, why = False, f"  ({e.__class__.__name__}: {str(e)[:120]})"
    ok(cond, what + why)


from studio import plan_gemini as PG  # noqa: E402


def W(text, step=0.4):
    return [{"w": w, "s": round(i * step, 2), "e": round(i * step + step * 0.8, 2)} for i, w in enumerate(text.split())]


def starts_of(words):
    return [w["s"] for i, w in enumerate(words) if i == 0 or words[i - 1]["w"].endswith((".", "!", "?"))]


def at(words, needle):
    """the start time of the sentence that holds `needle`"""
    st = starts_of(words)
    i = next(k for k in range(len(words)) if " ".join(x["w"] for x in words[k:k + len(needle.split())]) == needle)
    return max(s for s in st if s <= words[i]["s"])


def shots_on(words, rows):
    """planner shots: (needle of the sentence it starts on, must_show, queries)"""
    return [{"id": i + 1, "start": at(words, a), "kind": "video", "must_show": ms, "queries": list(qs), "overlays": []}
            for i, (a, ms, qs) in enumerate(rows)]


def share1(subject, text):
    """topic_share of one sentence: 1.0 = it says the subject"""
    return PG.topic_share(subject, [{"text": text}])


def prepare_on(slug, words, subject):
    """plan_gemini.prepare on a temp project (the merge's own topic call) -> its dict"""
    here = os.getcwd()
    os.chdir(TMP)
    try:
        pd = os.path.join("projects", slug)
        os.makedirs(pd, exist_ok=True)
        json.dump({"duration": words[-1]["e"] + 0.5, "words": words}, open(os.path.join(pd, "words.json"), "w", encoding="utf-8"))
        json.dump({"slug": slug, "status": "running", "options": {}}, open(os.path.join(pd, "job.json"), "w", encoding="utf-8"))
        with contextlib.redirect_stdout(io.StringIO()):
            return PG.prepare(slug, None, subject, log=lambda *a: None)
    finally:
        os.chdir(here)


def merge_rewrite(P, shots, words, subject):
    """what the merge (plan_gemini.finish) does with the topic call: the rewrite only for a topic explainer -> its log lines"""
    lines = []
    if P.get("topic"):
        PG.unlock_queries(shots, words, subject, lines.append)
    return lines


# ---------------------------------------------------------------- the voice-overs
PAN = ("Every year, more than 10,000 ships cut across a narrow strip of land in Central America. "
       "That shortcut is the Panama Canal, and it saves a container ship about 8,000 nautical miles. "
       "The idea is old. "
       "Instead of digging down to sea level, the engineers would lift the ships up and over the land. "
       "Ships climb from the ocean to the lake through giant water steps called locks. "
       "Before any of that could work, the mosquitoes had to be beaten. "
       "Doctor William Gorgas drained swamps, and yellow fever disappeared from the canal zone. "
       "The canal finally opened on August 15, 1914, when the cargo ship SS Ancon made the first official crossing. "
       "For most of the 20th century the canal was run by the United States. "
       "But water has become the canal's biggest problem. "
       "In the drought of 2023, the canal had to cut the number of ships allowed through each day. "
       "More than a century after it opened, the canal still carries about 5% of all the world's sea trade. "
       "The canal is not a straight line from ocean to ocean. "
       "Right after Miraflores, ships pass under the Bridge of the Americas, which connects the two halves of the continent across "
       "the canal. "
       "Each crossing has a price. "
       "The toll depends on the size of the ship and what it carries. "
       "Their descendants still live in Panama City and Colon. "
       "The forests that feed Gatun Lake are now protected. "
       "Scientists have studied howler monkeys, sloths and toucans on Barro Colorado Island. "
       "Every few minutes, another ship enters the locks.")
PANW = W(PAN)
PAN_ROWS = [("Every year,", "Ships crossing the Panama Canal", ["Panama Canal ships transit drone footage"]),
            ("That shortcut", "Container ship in the Panama Canal", ["Panama Canal container ship transit footage"]),
            ("The idea is old.", "Old map of Central America", ["Central America old map"]),
            ("Instead of digging", "Ships lifted up and over the land",
             ["Panama Canal locks ship lifted", "Panama Canal locks aerial footage", "ship in lock chamber footage"]),
            ("Ships climb from", "Ship climbing through canal locks", ["Gatun Locks ship transit footage"]),
            ("Before any of", "Mosquitoes over a swamp", ["mosquito swamp tropical footage"]),
            ("Doctor William Gorgas", "Doctor William Gorgas",
             ["William Gorgas", "William C. Gorgas Panama Canal Zone", "Panama Canal yellow fever sanitation"]),
            ("The canal finally", "SS Ancon first official crossing 1914",
             ["SS Ancon 1914 Panama Canal", "SS Ancon ship", "Panama Canal opening 1914"]),
            ("For most of", "Panama Canal Zone under US control", ["Panama Canal Zone United States archive"]),
            ("But water has", "Gatun Lake with a ship passing", ["Gatun Lake Panama Canal ship"]),
            ("In the drought", "Low water level in Gatun Lake", ["Panama Canal drought 2023 Gatun Lake low water"]),
            ("More than a century", "Cargo ships carrying world sea trade", ["Panama Canal cargo ships world trade footage"]),
            ("The canal is not", "Map of the Panama Canal route", ["Panama Canal route map animation"]),
            ("Right after Miraflores,", "Ship under the Bridge of the Americas",
             ["Bridge of the Americas ship passing", "Bridge of the Americas Panama Canal drone", "Panama City bridge ship drone"]),
            ("Each crossing has", "Toll booth", ["container ship toll"]),
            ("The toll depends", "Largest container ships", ["large container ship drone footage"]),
            ("Their descendants still", "Panama City old town", ["Casco Viejo Panama City old town footage"]),
            ("The forests that", "Protected forests feeding Gatun Lake", ["Gatun Lake rainforest drone"]),
            ("Scientists have studied", "Barro Colorado Island", ["Barro Colorado Island"]),
            ("Every few minutes,", "Ship entering the locks", ["Panama Canal ship entering locks night"])]

PER = ("Perovskite could change how we make power. "
       "The first practical silicon cell came out of a lab in New Jersey. "
       "For decades the solar cells were far too expensive for homes. "
       "Then the Sharp Corporation built its first factory in Japan. "
       "The company made the solar panels for lighthouses and satellites. "
       "Prices fell when Chinese factories scaled up the solar supply chain. "
       "Today the solar industry installs hundreds of gigawatts every year. "
       "But the cells sitting on your roof are close to their limit. "
       "Researchers at Toin University found a new crystal in a paper about dyes. "
       "It soaked up light like nothing before it.")
PERW = W(PER)

SG = ("Two hours west of Fort Worth, the ranch land of West Texas runs flat to the horizon. This is Abilene, a city of about one "
      "hundred and twenty-five thousand people. It was founded in 1881, when the railroad arrived, and the town grew up along the "
      "old Texas and Pacific tracks, shipping cattle to the east. For more than a century, not much changed. Then the bulldozers "
      "came. On the edge of town, eight colossal structures now rise from the red dirt. This is the first site of the Stargate "
      "project, a five hundred billion dollar plan announced at the White House in January 2025. Here, OpenAI will train its next "
      "artificial intelligence models, on machines run by Oracle. Each building is packed with tens of thousands of Nvidia chips, "
      "and every one of them needs power. At full size, the campus could draw more than a gigawatt of electricity, as much as "
      "roughly seven hundred and fifty thousand homes. Gas turbines, wind farms and the Texas grid will have to feed it, day and "
      "night.")
SGW = W(SG)
SG_ROWS = [("Two hours", "Flat West Texas ranch land to the horizon",
            ["West Texas ranch land drone", "Fort Worth Abilene Texas prairie drone", "Texas prairie ranch footage"]),
           ("This is Abilene,", "Abilene, Texas seen from above",
            ["Abilene Texas drone footage", "Abilene Texas downtown aerial", "small Texas city drone footage"]),
           ("It was founded", "Texas and Pacific Railway tracks in old Abilene",
            ["Texas and Pacific Railway Abilene", "Abilene Texas and Pacific depot", "historic Texas railroad photo"]),
           ("For more than", "Historic downtown Abilene street",
            ["Abilene Texas historic downtown", "Abilene Texas old buildings footage", "small town Texas main street"]),
           ("Then the bulldozers", "Stargate Abilene buildings under construction",
            ["Stargate Abilene construction drone", "Stargate Abilene data center buildings", "data center construction site drone"]),
           ("This is the first", "Stargate project announced at the White House",
            ["Stargate project White House announcement", "Stargate project announcement January 2025", "White House exterior footage"]),
           ("Here, OpenAI will", "OpenAI and Oracle servers at Stargate Abilene",
            ["Stargate Abilene OpenAI Oracle", "Oracle OpenAI data center Abilene", "data center server racks footage"]),
           ("Each building is", "Racks of Nvidia chips inside a Stargate building",
            ["Stargate Abilene Nvidia chips", "Nvidia GB200 server rack", "Nvidia data center rack"]),
           ("At full size,", "The Stargate Abilene campus and its power lines",
            ["Stargate Abilene campus aerial", "Stargate Abilene power substation drone", "high voltage substation drone"]),
           ("Gas turbines, wind", "Gas turbines and wind farms feeding the campus",
            ["Stargate Abilene gas turbines", "West Texas wind farm drone", "wind turbines drone footage"])]
# the Stargate part's searches after the rewrite, as footage round 3 made them before gap 33 (member report 2026-11-10's fix)
SG_AFTER = {1: ["West Texas ranch land drone", "Fort Worth Abilene Texas prairie drone", "Texas prairie ranch footage"],
            2: ["Abilene Texas drone footage", "Abilene Texas downtown aerial", "small Texas city drone footage"],
            3: ["Texas and Pacific Railway Abilene", "Abilene Texas and Pacific depot", "historic Texas railroad photo"],
            4: ["Abilene Texas historic downtown", "Abilene Texas old buildings footage", "small town Texas main street"],
            5: ["Stargate Abilene construction drone", "Stargate Abilene data center buildings", "data center construction site drone"],
            6: ["Stargate project White House announcement", "Stargate project announcement January 2025",
                "White House exterior footage"],
            7: ["Stargate Abilene OpenAI Oracle", "Oracle OpenAI data center Abilene", "data center server racks footage"],
            8: ["Stargate Abilene Nvidia chips", "Nvidia GB200 server rack", "Nvidia data center rack"],
            9: ["Stargate Abilene campus aerial", "Stargate Abilene power substation drone", "high voltage substation drone"],
            10: ["Abilene gas turbines", "West Texas wind farm drone", "wind turbines drone footage"]}

MM = ("Mercury Marine builds outboard engines in Fond du Lac, Wisconsin. "
      "Lake Winnebago is where the company tests them. "
      "The marine life of the lake has changed a lot since then. "
      "Mercury started with a small two-stroke engine before the war. "
      "Carl Kiekhaefer bought a failed factory and fixed its motors. "
      "During the war the plant built chainsaws and engines for the army. "
      "After it, Mercury raced its outboards for days without stopping. "
      "The marine industry copied every trick it found. "
      "Fishermen across the Midwest wanted the new motors. "
      "Today the biggest Mercury engine makes six hundred horsepower. "
      "Dealers sell them in more than forty countries. "
      "Boat makers fit them at the factory. "
      "Electric motors are the next fight. "
      "The marine trade shows are full of them. "
      "Nobody knows who will win.")
MMW = W(MM)

# the review of gap 33: comparative explainers told around one named instance (each was a topic explainer before gap 33; its
# first commit made them subject-locked: "the bridge / the bank / the flu / the incident" of the OTHER ones counted)
GG = ("Every bridge is a fight against wind. In 1940 the Tacoma Narrows Bridge twisted itself apart in a light breeze. "
      "The bridge had been open for only four months. Engineers had made the deck too thin and too flexible. "
      "Film of the collapse is still shown to every engineering student. The lesson changed how suspension bridges are built. "
      "The Golden Gate Bridge was stiffened in the 1950s with new bracing under its deck. Today wind tunnels test every new design. "
      "In Japan, the Akashi Kaikyo Bridge has the longest central span in the world. The bridge is built to survive earthquakes. "
      "Its towers hold pendulums that swing against the wind. In Denmark, the Great Belt Bridge uses the same trick. "
      "Some bridges fail for other reasons. In 2018 the Morandi Bridge in Genoa collapsed after decades of corrosion. "
      "Forty three people died. The bridge was inspected only weeks before. In 2024 a container ship hit the Francis Scott Key "
      "Bridge in Baltimore. The bridge fell into the river in seconds. Six workers on the deck were killed. "
      "Ships today are far bigger than the ones the old bridges were designed for. Engineers now add concrete islands to protect "
      "the piers. Bridges are the quiet heroes of every city. Most of us cross one without a thought.")
SVB = ("Banks do not keep your money in a vault. They lend it out and buy bonds with it. "
       "That works as long as everyone does not want their money back at the same time. "
       "In 2008 Lehman Brothers collapsed and nearly took the world economy with it. The bank had borrowed thirty dollars for "
       "every dollar it owned. After that, rules got stricter for the biggest banks. Smaller banks lobbied to be left out. "
       "In March 2023 Silicon Valley Bank failed in less than two days. The bank had bought long term bonds when rates were near "
       "zero. When rates rose, those bonds lost value. Depositors pulled forty two billion dollars in a single day. "
       "Two days later Signature Bank in New York was closed. In May First Republic followed. "
       "In Switzerland, Credit Suisse had been losing money for years. The bank was forced into a sale to UBS in a single weekend. "
       "Governments stepped in to protect depositors. Critics said they had rescued the rich again. "
       "The lesson is old. A bank is only as strong as the trust of the people who keep money in it. "
       "Social media made that trust disappear faster than ever before.")
FLU = ("Every pandemic ends, but never the way people expect. In 1918 a new flu spread around the world in months. "
       "Soldiers in crowded camps carried it to every front of the war. The Spanish flu killed at least fifty million people. "
       "Unlike the flu we know, it killed healthy young adults. Doctors had no vaccines and no antibiotics. "
       "Cities that closed schools and churches early had fewer deaths. St. Louis acted fast. Philadelphia held a parade. "
       "By 1920 it had faded. The virus did not vanish. Its descendants became the seasonal flu we still catch today. "
       "In 1957 the Asian flu killed more than a million people. In 1968 the Hong Kong flu killed another million. "
       "In 2009 a new swine flu spread from Mexico. It turned out milder than feared. "
       "Then in 2020 came COVID. Like the flu of 1918, it moved faster than governments could. "
       "Vaccines arrived in less than a year, a record. But the virus kept changing. "
       "Today COVID behaves more like the flu. It comes back every winter, and most people barely notice. "
       "Scientists say the next pandemic is a question of when, not if.")
UFO = ("For eighty years, people have seen things in the sky they could not explain. "
       "In 1947 a rancher found strange debris near Roswell, New Mexico. The army said it was a flying disc, then a weather balloon. "
       "The Roswell incident became the most famous UFO story in the world. It was really a secret balloon to spy on Soviet bomb "
       "tests. In 1952 radar picked up objects over Washington. Jets were sent up. They found nothing. "
       "In 1980 American airmen in England reported lights in Rendlesham Forest. The incident is still called Britain's Roswell. "
       "In 2004 Navy pilots off San Diego chased a white object shaped like a tic tac. The incident was filmed by a jet's camera. "
       "The video was leaked in 2017. The Pentagon later confirmed it was real. "
       "Congress held hearings in 2023. A former intelligence officer said the government had recovered alien craft. "
       "He offered no proof. The Pentagon's own office found no evidence of alien technology. "
       "Most sightings turn out to be balloons, drones, satellites or birds. A few remain unexplained. "
       "That is not the same as aliens. But it keeps people looking up.")
RIVER = ("The Colorado River supplies water to forty million people. It starts as snow in the Rocky Mountains. "
         "For thousands of years the river ran wild to the Gulf of California. Then came the dams. Hoover Dam was finished in 1936. "
         "Behind it, Lake Mead became the largest reservoir in the country. Upstream, Glen Canyon Dam created Lake Powell in 1963. "
         "The dam was fought by environmentalists for decades. They still call the drowned canyon the place no one knew. "
         "Downstream, farms in the Imperial Valley drink most of the river. The All-American Canal carries water across the desert. "
         "Cities like Phoenix and Las Vegas grew in the middle of nowhere. Las Vegas gets almost all its water from Lake Mead. "
         "In 2022 the lake fell to its lowest level since it was filled. Sunken boats appeared on the shore. "
         "If Lake Powell drops below the minimum power pool, the dam at Glen Canyon stops making electricity. "
         "The states signed the Colorado River Compact in 1922. The deal divided more water than the river actually carries. "
         "Arizona, California and Nevada now argue over every drop. Mexico gets what is left. "
         "In most years the river no longer reaches the sea. The delta that once fed jaguars is now cracked mud. "
         "Some farmers are paid to leave their fields dry. Others drill deeper wells. "
         "Nobody knows what the next twenty years will bring.")
# an exoskeleton explainer that names Iron Man in 2 of its 20 sentences: "Hugh Herr is the man who" made it 15 % (the head "man")
IRON = ("Exoskeletons used to be science fiction. In the films, Iron Man flies in a suit of armour. "
        "Real suits are much less glamorous. The first powered exoskeleton was built by General Electric in the 1960s. "
        "It was called Hardiman and weighed more than half a ton. It never took a single step on its own. "
        "Today soldiers test suits that carry heavy packs. Factory workers wear them to lift car parts. "
        "Hugh Herr is the man who lost both legs on a mountain. He built his own legs at MIT. Now he climbs again with them. "
        "Hospitals use powered suits to help people walk after a stroke. Batteries are still the biggest problem. "
        "A suit that runs all day is still years away. Engineers call it the Iron Man problem. "
        "Motors need power, and power is heavy. Some teams use soft suits made of fabric. They pull on cables like muscles. "
        "Prices are falling every year. One day an exoskeleton may cost less than a car.")


try:
    # ============================================================ 1. the subject said back by its head
    print("1. a sentence that says the subject back by its head counts (topic_share)")
    for txt, why in [("The canal finally opened on August 15, 1914.", "an -ly word after it"),
                     ("For most of the 20th century the canal was run by the United States.", "a verb (was)"),
                     ("But water has become the canal's biggest problem.", "a possessive"),
                     ("Ships pass under the bridge, which connects the two halves of the continent across the canal.", "a full stop"),
                     ("More than a century after it opened, the canal still carries about 5% of all sea trade.", "still"),
                     ("Building the canal moved more earth than any project before it.", "an -ed verb + a small word"),
                     ("The engineers widened the canal and its locks.", "and + its"),
                     ("Halliburton swam the canal in 1928 and paid 36 cents.", "in")]:
        check(f"'{txt[:60]}' says the Panama Canal ({why})", lambda t=txt: share1("Panama Canal", t) == 1.0)
    for subj, txt, why in [("Panama Canal", "Yellow fever disappeared from the canal zone.", "it describes 'zone'"),
                           ("Panama Canal", "He wanted a canal at sea level.", "a canal, not the canal"),
                           ("Panama Canal", "Every ship must have a canal pilot on board.", "a canal pilot"),
                           ("Panama Canal", "Lesseps had built the Suez Canal.", "another name"),
                           ("Panama Canal", "The Canal Zone was American until 1979.", "a capitalised head inside a name"),
                           ("Panama Canal", "Lesseps never forgot the canal of Suez.", "of + a capital: another name"),
                           ("Panama Canal", "The canal-building years were hard.", "a hyphen compound"),
                           ("Perovskite solar", "For decades the solar cells were far too expensive.", "the solar cells"),
                           ("Perovskite solar", "They fixed the solar panel on the roof.", "the solar panel"),
                           ("Perovskite solar", "Prices fell with the solar supply chain.", "the solar supply chain"),
                           ("Perovskite solar", "Money poured into the solar and wind farms.", "solar and wind farms"),
                           ("Perovskite solar", "Engineers built the solar powered homes.", "solar powered homes"),
                           ("Mercury Marine", "The marine life of the lake has changed.", "the marine life"),
                           ("Mercury Marine", "He joined the Marine Corps in 1942.", "the Marine Corps")]:
        check(f"'{txt[:60]}' does not say {subj} ({why})", lambda s=subj, t=txt: share1(s, t) == 0.0)

    # ============================================================ 2. the Panama Canal: no topic explainer
    print("2. the Panama Canal (inline): no topic explainer, no bad rewrite")
    ps = PG.sentences(PANW)
    check(f"the script says 'Panama' in {sum('panama' in s['text'].lower() for s in ps)} of {len(ps)} sentences (under "
          f"{PG.TOPIC_SHARE:.0%}) - with 'the canal ...' its share is over TOPIC_SHARE (was "
          f"{sum('panama' in s['text'].lower() for s in ps) / len(ps):.0%}: a topic explainer)",
          lambda: PG.topic_share("Panama Canal", ps) >= PG.TOPIC_SHARE)
    P = prepare_on("pan", PANW, "Panama Canal")
    check("prepare() (the merge's call): no topic explainer, Gemini's SUBJECT lock (no TOPIC lock)",
          lambda: P["topic"] is False and "TOPIC: the video is about" not in P["prompt"])
    sh = shots_on(PANW, PAN_ROWS)
    logs = merge_rewrite(P, sh, PANW, "Panama Canal")
    q = {s["id"]: s["queries"] for s in sh}
    check("'Panama Canal locks ship lifted' stays (was 'locks ship lifted')", lambda: q[4][0] == "Panama Canal locks ship lifted")
    check("'Panama Canal yellow fever sanitation' stays (was 'Canal yellow fever sanitation')",
          lambda: "Panama Canal yellow fever sanitation" in q[7])
    check("'SS Ancon 1914 Panama Canal' stays (was 'SS Ancon 1914 Canal')", lambda: q[8][0] == "SS Ancon 1914 Panama Canal")
    check("'Panama City bridge ship drone' stays (was 'City bridge ship drone')", lambda: "Panama City bridge ship drone" in q[14])
    check("...and no search of the video was rewritten", lambda: not logs and all(s["queries"] == list(r[2]) for s, r in
                                                                                 zip(sh, PAN_ROWS)))

    # ============================================================ 3. a real topic explainer's rewrite
    print("3. a real topic explainer's rewrite: the subject said back, other names whole")
    sh = shots_on(PANW, PAN_ROWS)
    PG.unlock_queries(sh, PANW, "Panama Canal", lambda m: None)              # (as if a topic explainer)
    q = {s["id"]: s["queries"] for s in sh}
    check("a line that says 'The canal finally opened' keeps 'SS Ancon 1914 Panama Canal' and 'Panama Canal opening 1914'",
          lambda: q[8] == ["SS Ancon 1914 Panama Canal", "SS Ancon ship", "Panama Canal opening 1914"])
    check("'... across the canal.' keeps 'Bridge of the Americas Panama Canal drone'",
          lambda: q[14] == PAN_ROWS[13][2])
    check("a line that says nothing of it still loses it: 'Panama Canal locks ship lifted' -> 'locks ship lifted'",
          lambda: q[4][0] == "locks ship lifted")
    pilot = [{"id": 1, "start": 0.0, "kind": "video", "must_show": "x", "queries": ["Panama Canal ship pilot boarding"]}]
    PG.unlock_queries(pilot, W("Every ship must have a canal pilot on board."), "Panama Canal", lambda m: None)
    check("'a canal pilot' does not say the canal back: 'Panama' still leaves ('Canal ship pilot boarding', as before)",
          lambda: pilot[0]["queries"] == ["Canal ship pilot boarding"])
    anchor = [{"id": 1, "start": 0.0, "kind": "video", "must_show": "Ships at anchor",
               "queries": ["Panama Canal ships waiting anchor queue", "Panama Canal ships anchored Colon Panama City",
                           "Panama City bridge ship drone", "Isthmus of Panama aerial footage", "Gulf of Panama ships at anchor",
                           "Chagres River Panama footage"]}]
    logs = []
    PG.unlock_queries(anchor, W("Hundreds of vessels waited at anchor off both coasts."), "Panama Canal", logs.append)
    qa = anchor[0]["queries"]
    check("'Panama City bridge ship drone' stays whole in a real topic explainer (was 'City bridge ship drone')",
          lambda: "Panama City bridge ship drone" in qa)
    check("'Isthmus of Panama aerial footage' / 'Gulf of Panama ships at anchor' stay (was 'Isthmus of aerial footage' / 'Gulf "
          "of ships at anchor')", lambda: "Isthmus of Panama aerial footage" in qa and "Gulf of Panama ships at anchor" in qa)
    check("'Chagres River Panama footage' stays (was 'Chagres River footage')", lambda: "Chagres River Panama footage" in qa)
    check("the glued whole phrase still goes, the other name stays: 'Panama Canal ships anchored Colon Panama City' -> 'ships "
          "anchored Colon Panama City' (was 'ships anchored Colon City')", lambda: "ships anchored Colon Panama City" in qa)
    check("...and 'Panama Canal ships waiting anchor queue' -> 'ships waiting anchor queue' (as before), printed",
          lambda: qa[0] == "ships waiting anchor queue" and any("->" in x for x in logs))
    les = [{"id": 1, "start": 0.0, "kind": "image", "must_show": "Ferdinand de Lesseps portrait",
            "queries": ["Ferdinand de Lesseps Suez Canal", "French Panama Canal 1881"]}]
    PG.unlock_queries(les, W("The first real attempt came from France in 1881, led by Ferdinand de Lesseps."), "Panama Canal",
                      lambda m: None)
    check("'Ferdinand de Lesseps Suez Canal' keeps 'Canal' on a line that never says it (was 'Ferdinand de Lesseps Suez')",
          lambda: les[0]["queries"][0] == "Ferdinand de Lesseps Suez Canal")
    check("...while 'French Panama Canal 1881' still loses the glued phrase",
          lambda: "French Panama Canal 1881" not in les[0]["queries"])

    # ============================================================ 4. as before
    print("4. as before: test 7, a topic explainer's prompt, Stargate Abilene, Mercury Marine")
    t7 = [{"id": 1, "start": 0.0, "kind": "video", "must_show": "Sharp Corporation solar factory",
           "queries": ["Perovskite solar Sharp Corporation factory", "Perovskite solar Toin University"]}]
    PG.unlock_queries(t7, W("The company built its first plant in Japan."), "Perovskite solar", lambda m: None)
    check("test 7: 'Perovskite solar Sharp Corporation factory' -> 'Sharp Corporation factory'",
          lambda: t7[0]["queries"][0] == "Sharp Corporation factory")
    check("...and a named must_show takes a short rest's place ('Toin University' -> 'Sharp Corporation solar factory')",
          lambda: t7[0]["queries"][1] == "Sharp Corporation solar factory")
    one = [{"id": 1, "start": 0.0, "kind": "video", "must_show": "x", "queries": ["Perovskite Oxford PV factory line"]}]
    PG.unlock_queries(one, W("The company built its first plant in Germany."), "Perovskite", lambda m: None)
    check("a one-word subject glued onto another name still goes: 'Perovskite Oxford PV factory line' -> 'Oxford PV factory "
          "line' (a one-word subject is its whole phrase, never part of another name)",
          lambda: one[0]["queries"] == ["Oxford PV factory line"])
    t7b = [{"id": 1, "start": 0.0, "kind": "video", "must_show": "x", "queries": ["Perovskite solar Sharp Corporation factory"]}]
    PG.unlock_queries(t7b, W("For decades the solar cells were far too expensive for homes."), "Perovskite solar", lambda m: None)
    check("a line that says 'the solar cells' is no line about Perovskite solar: 'Perovskite' still leaves its search",
          lambda: t7b[0]["queries"] == ["solar Sharp Corporation factory"])
    pe = PG.sentences(PERW)
    check("a Perovskite script with 'the solar cells / panels / supply chain / industry': its share is the 'perovskite' "
          "sentences alone (1 in 10)", lambda: abs(PG.topic_share("Perovskite solar", pe) - 0.1) < 1e-9)
    P = prepare_on("per", PERW, "Perovskite solar")
    check("...a topic explainer: prepare() gives the TOPIC lock (the planner agents' split prompt is prepare's)",
          lambda: P["topic"] is True and "TOPIC: the video is about" in P["prompt"] and "SUBJECT LOCK" not in P["prompt"])
    sg = shots_on(SGW, SG_ROWS)
    sgl = []
    PG.unlock_queries(sg, SGW, "Stargate Abilene", sgl.append)
    check("Stargate Abilene: every search of its part as before (the setting 'Abilene' kept, 'Stargate Abilene gas turbines' "
          "-> 'Abilene gas turbines')", lambda: {s["id"]: s["queries"] for s in sg} == SG_AFTER)
    check("...its share as before (no 'the abilene'): a topic explainer", lambda: PG.topic_share("Stargate Abilene", PG.sentences(SGW))
          == sum("stargate" in s["text"].lower() for s in PG.sentences(SGW)) / len(PG.sentences(SGW)) < PG.TOPIC_SHARE)
    mm = PG.sentences(MMW)
    check(f"Mercury Marine: 'the marine life / industry / trade shows' never count - its share stays "
          f"{sum('mercury' in s['text'].lower() for s in mm)}/{len(mm)}, over TOPIC_SHARE (no topic explainer)",
          lambda: PG.topic_share("Mercury Marine", mm) == sum("mercury" in s["text"].lower() for s in mm) / len(mm)
          >= PG.TOPIC_SHARE)
    P = prepare_on("mm", MMW, "Mercury Marine")
    check("...prepare(): no topic explainer", lambda: P["topic"] is False)

    # ============================================================ 5. the real Panama run
    print("5. the real Panama Canal run (zz-eff-panama)")
    wf, cf = os.path.join(REAL, "words.json"), os.path.join(REAL, "plan_parts", "c1.json")
    if not (os.path.isfile(wf) and os.path.isfile(cf)):
        SKIP.append("the real Panama run")
        print(f"  SKIPPED the real Panama run ({REAL} is not on this PC)")
    else:
        rw = json.load(open(wf, encoding="utf-8"))["words"]
        rs = PG.sentences(rw)
        check(f"its share is over TOPIC_SHARE ('Panama' alone: {sum('panama' in s['text'].lower() for s in rs)} of {len(rs)} "
              f"sentences)", lambda: PG.topic_share("Panama Canal", rs) >= PG.TOPIC_SHARE)
        P = prepare_on("realpan", rw, "Panama Canal")
        raw = json.load(open(cf, encoding="utf-8"))["shots"]
        for i, s in enumerate(raw):
            s["id"] = i + 1
        real = copy.deepcopy(raw)
        logs = merge_rewrite(P, real, rw, "Panama Canal")
        check("prepare(): no topic explainer - the merge rewrites none of its searches (the live run: 22 shots)",
              lambda: P["topic"] is False and not logs and [s["queries"] for s in real] == [s["queries"] for s in raw])
        forced = copy.deepcopy(raw)
        PG.unlock_queries(forced, rw, "Panama Canal", lambda m: None)
        fq = [q for s in forced for q in s["queries"]]
        check("forced through the rewrite anyway: 'SS Ancon 1914 Panama Canal' and 'Panama City bridge ship drone' stay",
              lambda: "SS Ancon 1914 Panama Canal" in fq and "Panama City bridge ship drone" in fq
              and "City bridge ship drone" not in fq and "SS Ancon 1914 Canal" not in fq)

    # ============================================================ 6. the review of gap 33
    print("6. the review of gap 33: split pieces, heads that stand for anything, comparative explainers, 'that', X of the Y")

    def unlock1(subject, line, queries, must_show="x", cut=None):
        """unlock_queries over one line (cut: the word a split piece after it starts on) -> the first shot's searches"""
        w = W(line)
        sh = [{"id": 1, "start": 0.0, "kind": "video", "must_show": must_show, "queries": list(queries)}]
        if cut:
            sh.append({"id": 2, "start": next(x["s"] for x in w if x["w"] == cut), "kind": "video", "must_show": "x",
                       "queries": ["lake shore footage"]})
        PG.unlock_queries(sh, w, subject, lambda m: None)
        return sh[0]["queries"]

    ML, MQ = "Anglers fear for the marine life of the lake every summer.", ["Mercury Marine lake fish underwater"]
    check("a split piece ending '...the marine' (the next starts 'life of the lake') says no Mercury Marine: its glued search is "
          "rewritten as on the whole line, 'Mercury' out (was kept whole)",
          lambda: unlock1("Mercury Marine", ML, MQ, cut="life") == unlock1("Mercury Marine", ML, MQ)
          and not any("Mercury" in x for x in unlock1("Mercury Marine", ML, MQ, cut="life")))
    check("...a piece ending '...the canal' (the next starts 'was run by') still says it back: its search stays",
          lambda: unlock1("Panama Canal", "For most of the century the canal was run by the United States.",
                          ["Panama Canal Zone United States archive"], cut="was") == ["Panama Canal Zone United States archive"])
    for subj, txt in [("Isle of Man", "He was the man who won the first race."),
                      ("Bay of Pigs", "Farmers said the pigs were starving."),
                      ("Statue of Liberty", "They fought for the liberty of every citizen."),
                      ("Formula One", "She was the one who changed everything."),
                      ("Air Force One", "This one is different.")]:
        check(f"'{txt}' does not say {subj} (no head: X of Y's head is X, a number or a person stands for anything)",
              lambda s=subj, t=txt: share1(s, t) == 0.0)
    ir = PG.sentences(W(IRON))
    check(f"an exoskeleton explainer that names Iron Man in 2 of its {len(ir)} sentences stays a topic explainer ('Hugh Herr is the "
          f"man who' is no Iron Man - was 15 %)", lambda: PG.topic_share("Iron Man", ir) < PG.TOPIC_SHARE)
    check("...and 'Iron Man Hugh Herr bionic legs MIT' over that line loses 'Iron' (was kept whole: Iron Man film footage)",
          lambda: "Iron" not in " ".join(unlock1("Iron Man", "Hugh Herr is the man who lost both legs on a mountain.",
                                                 ["Iron Man Hugh Herr bionic legs MIT"])))
    for subj, txt, was, said in [("Golden Gate Bridge", GG, "17 %", "the bridge"), ("Silicon Valley Bank", SVB, "20 %", "the bank"),
                                 ("Spanish flu", FLU, "17 %", "the flu"), ("Roswell incident", UFO, "18 %", "the incident")]:
        check(f"a comparative explainer about {subj} stays a topic explainer (was {was}: '{said}' of the OTHER ones counted)",
              lambda s=subj, t=txt: PG.topic_share(s, PG.sentences(W(t))) < PG.TOPIC_SHARE)
    P = prepare_on("gg", W(GG), "Golden Gate Bridge")
    check("...prepare() on the bridge explainer: the TOPIC lock (was the SUBJECT LOCK - 60 % of its searches carry the subject)",
          lambda: P["topic"] is True and "TOPIC: the video is about" in P["prompt"])
    check("'Lesseps had built the Suez Canal.' + 'The canal was his pride.': Suez's canal, no Panama Canal",
          lambda: PG.topic_share("Panama Canal", [{"text": "Lesseps had built the Suez Canal."},
                                                  {"text": "The canal was his pride."}]) == 0.0)
    check("...'He wanted a canal in Panama.' in between makes it the Panama Canal's again (2 of 3)",
          lambda: abs(PG.topic_share("Panama Canal", [{"text": "Lesseps had built the Suez Canal."},
                                                      {"text": "He wanted a canal in Panama."},
                                                      {"text": "The canal was his pride."}]) - 2 / 3) < 1e-9)
    rv = PG.sentences(W(RIVER))
    check("a Colorado River script: 'the river' is still the Colorado's (over TOPIC_SHARE), 'the dam' after Glen Canyon Dam is no "
          "Hoover Dam (under it)", lambda: PG.topic_share("Colorado River", rv) >= PG.TOPIC_SHARE > PG.topic_share("Hoover Dam", rv))
    mor = W("In 2018 the Morandi Bridge in Genoa collapsed after decades of corrosion. The bridge was inspected only weeks before.")
    msh = [{"id": 1, "start": 0.0, "kind": "video", "must_show": "x", "queries": ["Morandi Bridge Genoa collapse"]},
           {"id": 2, "start": at(mor, "The bridge was"), "kind": "video", "must_show": "x",
            "queries": ["Golden Gate Bridge inspection crew"]}]
    PG.unlock_queries(msh, mor, "Golden Gate Bridge", lambda m: None)
    check("...a Golden Gate Bridge topic explainer's line after the Morandi Bridge ('The bridge was inspected') loses 'Golden Gate' "
          "(was kept whole)", lambda: not any("Golden Gate" in x for s in msh for x in s["queries"]))
    for subj, txt in [("Perovskite solar", "For decades, people said that solar would never compete with coal."),
                      ("Perovskite solar", "It shows that solar is still getting better."),
                      ("Panama Papers", "Experts said that papers like these are rare.")]:
        check(f"'{txt}' does not say {subj} ('that' after a verb starts a clause)", lambda s=subj, t=txt: share1(s, t) == 0.0)
    for txt in ["That canal was the work of a century.", "Ships still queue for that canal every day."]:
        check(f"'{txt}' says the Panama Canal ('that' at a sentence's start / after a preposition)",
              lambda t=txt: share1("Panama Canal", t) == 1.0)
    check("test 7 over 'proof that solar could scale': 'Perovskite' still leaves its searches (was kept whole)",
          lambda: unlock1("Perovskite solar", "By 2007 Sharp was the biggest maker in the world, proof that solar could scale.",
                          ["Perovskite solar Sharp Corporation factory", "Perovskite solar Toin University"],
                          "Sharp Corporation solar factory") == ["solar Sharp Corporation factory", "solar Toin University"])
    for subj, txt in [("Golden Gate Bridge", "Ships pass under the Bridge of the Americas."),
                      ("Panama Canal", "Egypt once dug the Canal of the Pharaohs."),
                      ("Hoover Dam", "Engineers studied the Dam of the Three Gorges first."),
                      ("Hoover Dam", "If the lake drops, the dam at Glen Canyon stops making power.")]:
        check(f"'{txt}' does not say {subj} (another one: of the + a capital, at + a capital)",
              lambda s=subj, t=txt: share1(s, t) == 0.0)
    check("...'Ships cross the canal in December.' still does (a month is no other place)",
          lambda: share1("Panama Canal", "Ships cross the canal in December.") == 1.0)
    check("a Suez Canal topic explainer's line on 'the Canal of the Pharaohs' loses 'Suez' (was kept whole: modern Suez footage for "
          "an ancient canal)", lambda: unlock1("Suez Canal", "Egyptians had dug the Canal of the Pharaohs two thousand years earlier.",
                                               ["Suez Canal ancient Egypt pharaoh relief"]) == ["Canal ancient Egypt pharaoh relief"])
finally:
    shutil.rmtree(TMP, ignore_errors=True)

if SKIP:
    print(f"\n{'OK' if not BAD else f'{len(BAD)} of {N[0]} checks FAILED'} ({N[0]} checks) - {len(SKIP)} SKIPPED: {', '.join(SKIP)}")
else:
    print(f"\n{'ALL OK' if not BAD else f'{len(BAD)} of {N[0]} checks FAILED'} ({N[0]} checks)")
sys.exit(1 if BAD else 0)
