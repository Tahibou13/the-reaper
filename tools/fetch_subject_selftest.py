"""Member report 2026-11-10 (a member: "My videos mostly show random footage over the voice-over"): the SUBJECT-AND-QUERIES fixes of
studio/fetch.py, studio/plan_gemini.py, studio/plan_agents.py, studio/subjectpool.py and studio/rushes.py - offline: no YouTube, no
Gemini, a fake search / download / picture check around the REAL shot code (studio.fetch._do_shot), temp .env / .lanes / projects.
Only part 11 uses this PC's picture-check model on the reproduced clips - skipped when those third-party clips are not here.

  .venv\\Scripts\\python.exe tools\\fetch_subject_selftest.py      -> "ALL OK (N checks)" or the failed checks (exit 1)

 1. the planner's topic rewrite (plan_gemini.unlock_queries) keeps a place the line SAYS and the video's setting ("Abilene" of
    "Stargate Abilene"), still takes the subject's own word out where it is not said, never swaps a search for a must_show clause
    that names nothing ("Gas turbines wind farms feeding campus"), prints every rewrite; test 7's case stays as it was
 2. a split piece searches WHOLE names (_span_names: "Snowball Earth", never the bare 'Earth'; "Texas and Pacific", never
    'Texas' 'Pacific') + its parent's visual noun, and its must_show is never a bare name (the parent's, marked ms_parent)
 3. the planner prompts' vague-line rule (Gemini's PROMPT and the planner agents' house rules) + finish's subject-films line;
    footage round 3, gap 32: both planners' rule for a line no camera filmed (an extinct animal; a deep-time place searched as it
    is today), and finish's mark (plan_gemini.plan_nofilm) - only the shark sample's megalodon lines (said, or named by the
    must_show), fossil searches first, an image shot between two videos; the Ediacaran sample's deep-time lines marked with their
    searches kept ('Long before dinosaurs' never); Stargate and a commentary plan never; a living animal's line naming dinosaurs as
    a time reference, a place named after one, a namesake (Mastodon, Chrome's T-Rex game, The Dodo), an animal the planner's own
    must_show / searches never name ("banks are dinosaurs"), the Permian's oil fields and a period's rocks: never marked
 4. fetch's title test on whole names (title_relevant names=: 'Pacific' / 'Earth' alone are no evidence; a place's core is - the
    state of "South Florida", "Palm Beach" of "Palm Beach County", as written)
 5. the place test (subjectpool.place_reason, fetch._line_places): another town / lake / county / state / a namesake town refused
    on a line that names a place - the reproduction's Sam Rayburn Lake, Amarillo, Austin, Houston, Baird's depot, Abilene Kansas,
    the Frontier site in Shackelford County, a Kansas wind farm, Crimea x2; the 15 clips the line check passed: none refused; the
    fix-up review's Learjet cases: a namesake only in another state than the plan's ("Austin, TX" kept for Austin), no place from
    a search's bag of words (NTSB) nor from "Federal", a town the voice-over says carries its state, no whole name gluing the
    subject's word to another ('Florida Learjet'); footage round 3, gap 7 (a)-(d) on the shot loop's places (North Texas for
    West Texas, "Austin Downtown", a bare Amarillo, "Abilene Kansas drone 4K")
 6. the subject title filter keeps the line's own thing and its own channel (Oracle's Abilene film for the Oracle line), and the
    line's own channel goes first (The White House's upload before a re-upload)
 7. the budget: at most VIDEO_TRIES of one video for a shot, each search's share (QUERY_RESERVE for every later one, never less
    than its own: a redo's 6 searches), the hits a search could not try come back after the last search (from the run's memory)
 8. the picture check passes a clip on must_show + the first 2 searches (gate.wanted - the must_show alone refused 17 of the
    Learjet video's 84 used clips); the closest refused clip stands in only when its search names the line's own thing - and
    its title the line's place (footage round 3, gap 2(a)); a namesake in a hit's search snippet or in the downloaded video's
    description (gap 2(c): "another place (description)", the next video); the C2 shark case (gap 12): another species / an
    unsaid "X vs Y" dropped before any try, "Hammerhead school Galapagos 4K" kept without 'shark', both planner paths; gap 32:
    an extinct animal's line searches only its fossil / reconstruction searches (the game upload never tried), never takes the
    closest refused clip nor a pool photo that does not name the animal, and a title naming the animal passes the subject filter
    without the subject's word; a deep-time line alone keeps its closest clip
 9. a topic explainer's line naming one of its members gets the pool photo that names it (Dickinsonia) instead of nothing - only
    when its picture clearly shows the line too (fetch.POOL_NAMED: footage round 3, gap 5 - a 0.056 disc went in by its title),
    and never by a word of the line's own places (a Cyclomedusa disc described 'White Sea, Russia' on a Dickinsonia line) -
    unless the line names only places (Mistaken Point, Lake Superior: their own photos)
10. the named subject's own films: when they run (licence: never for a Creative-Commons-only plan), which hits are taken and why,
    the pre-step end to end (search -> rushes download -> pool/subject_films.json, a 2nd run: no search), the take picked for a
    shot about the subject (cut on this PC, checked, a refused take -> the next one), its credits in sources.json, the claims
    (a take once, never two shots in a row from one film), a film that came down below 720p gives no take, the off switches keep
    the films an earlier run left in pool/ off the shots, a redo frees a film shot's whole take; a broadcaster's / its show's
    title on another channel is never a subject film (footage round 3, gap 10: a re-upload); the subject's own words pass the
    title rules (gap 11: a "Roblox" subject's films name the game), "hosted by" / "[CC]" never; a film refused for its mark is
    retired in pool/subject_films.json - a new process never offers it, a run loaded before reads it again, the pre-step's rewrite
    keeps every refusal and never downloads a retired film (gap 22); footage round 3, gap 14 (the C2 shark case): a subject holding
    a common word takes only titles holding its whole phrase ("Great White Shark": never "Tiger Shark ..."; a ship's "SS" is no
    part of it), news / TV channels go first only for a subject with a place / an owner / a news event (subjectpool.news_event -
    fetch never loads plan_gemini), no films when the voice-over never says the subject as a name ("Coca-Cola", "McDonald's" are
    names; another script: cannot tell, on), the Gemini planner's cut subject ("Great White") films by its whole answer (plan
    "subject_full") - its owners and the shots about it too - without touching plan "subject" or any search's licence, and
    FILM_REFUSE face / caption refusals of a film's takes retire it - across shots and fetch processes, never as a search ban; a
    redo shot's own old take never blocks its film for itself (gap 21: Claims.reserve_take mine=); an extinct animal's line never
    takes a subject film's take (gap 32, critic C2-32(i)) - a deep-time line alone does
11. reproduced clips (research/qa/footage_1110/fixtures, pinned by md5: skipped when absent, a FAIL when changed): the microbial-mat
    piece (Ediacaran shot 10) passes, the Crimea cliffs pass the picture check and the place test refuses them; the redo's 3D
    render (Stargate shot 8): its scores, for the record
The last line says ALL OK only when nothing was skipped ("OK (N checks) - K SKIPPED: ...").
"""
import contextlib, io, json, os, re, shutil, subprocess, sys, tempfile, time
__import__("os").environ.setdefault("YTA_NO_COMMUNITYLIB", "1")   # (the community library is ON since 2026-11-26: this test never asks the real index)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
for k in ("YTA_PROXY", "YTA_PROXIES", "YTA_LANES_DIRECT", "YTA_MAX_LANES", "YTA_LANES_COOKIES", "YTA_FETCH_LANES", "http_proxy",
          "HTTP_PROXY", "https_proxy", "HTTPS_PROXY", "YTA_NO_SUBJECT_FILMS", "YTA_FETCH_MEMORY"):
    os.environ.pop(k, None)                                     # the member's own settings never leak into the dry run
os.environ["YTA_NO_POOL"] = "1"                                 # (no Wikipedia here: the pool is given by hand in part 9)
os.environ["YTA_SOURCING_QUEUE"] = "0"
TMP = tempfile.mkdtemp(prefix="fetch_subject_selftest_")
N, BAD, SKIP = [0], [], []
QA = os.path.join(ROOT, "research", "qa", "footage_1110")      # (the reproduction's files, pinned by md5 in fixtures/manifest.json)


def pinned(rel):
    """a reproduced file (path relative to research/qa/footage_1110) -> its path: None when it is not on this PC (skipped); a FAIL when
    it is there but not the file these checks were written on (its md5 in fixtures/manifest.json)"""
    import hashlib
    p = os.path.join(QA, rel)
    if not os.path.isfile(p):
        return None
    try:
        pin = json.load(open(os.path.join(QA, "fixtures", "manifest.json"), encoding="utf-8"))["files"].get(rel)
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


def ok(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what)
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)


def check(what, fn):
    """fn() -> bool; an error is a FAIL with its message (the old code lacks the new functions: a FAIL, never a crash)"""
    try:
        cond, why = bool(fn()), ""
    except Exception as e:                                       # noqa: BLE001 - a selftest reports every error as a FAIL
        cond, why = False, f"  ({e.__class__.__name__}: {str(e)[:120]})"
    ok(cond, what + why)


from studio import netproxy, progress, fetch as F, gate as G, subjectpool as SP, plan_gemini as PG, plan_agents as PA  # noqa: E402
from studio import rushes as RU                                                                                     # noqa: E402

netproxy.ENV_FILE = os.path.join(TMP, ".env")
netproxy.LANE_DIR = os.path.join(TMP, ".lanes")
os.makedirs(netproxy.LANE_DIR)
open(netproxy.ENV_FILE, "w").write("")
progress.ROOT = TMP
F.COOKIES_TXT = os.path.join(TMP, "cookies.txt")
F.SEARCH_GAP_S = 0.01

SG = ("Two hours west of Fort Worth, the ranch land of West Texas runs flat to the horizon. This is Abilene, a city of about one "
      "hundred and twenty-five thousand people. It was founded in 1881, when the railroad arrived, and the town grew up along the "
      "old Texas and Pacific tracks, shipping cattle to the east. For more than a century, not much changed. Then the bulldozers "
      "came. On the edge of town, eight colossal structures now rise from the red dirt. This is the first site of the Stargate "
      "project, a five hundred billion dollar plan announced at the White House in January 2025. Here, OpenAI will train its next "
      "artificial intelligence models, on machines run by Oracle. Each building is packed with tens of thousands of Nvidia chips, "
      "and every one of them needs power. At full size, the campus could draw more than a gigawatt of electricity, as much as "
      "roughly seven hundred and fifty thousand homes. Gas turbines, wind farms and the Texas grid will have to feed it, day and "
      "night.")
ED = ("Long before dinosaurs, before fish, before anything with a backbone, the sea floor was home to creatures so strange that "
      "scientists still argue about what they were. Around six hundred and fifty million years ago, the planet was locked in "
      "Snowball Earth, a deep freeze that covered the globe in ice almost to the equator. When the ice finally melted, the oceans "
      "changed chemically. Oxygen built up in the deep water, and for the first time, life could grow large. What appeared next is "
      "called the Ediacaran biota. Charnia looked like a feather planted in the mud, rising from a holdfast on the sea floor. "
      "Dickinsonia was a flat oval of ribbed segments, some over a metre long, that seems to have crawled slowly over microbial "
      "mats, feeding as it went. In 2018, researchers found cholesterol molecules in a Dickinsonia fossil from the cliffs of the "
      "White Sea in Russia, proof that it was an animal. On the coast of Newfoundland, at Mistaken Point, thousands of these "
      "organisms still lie exactly where volcanic ash buried them. They were among the first animals on Earth. And then, almost "
      "all of them vanished.")


def W(text, step=0.4):
    return [{"w": w, "s": round(i * step, 2), "e": round(i * step + step * 0.8, 2)} for i, w in enumerate(text.split())]


def starts_of(words):
    """the sentence start times of these words"""
    return [w["s"] for i, w in enumerate(words) if i == 0 or words[i - 1]["w"].endswith((".", "!", "?"))]


def at(words, needle):
    """the start time of the sentence that holds `needle`"""
    st = starts_of(words)
    i = next(k for k in range(len(words)) if " ".join(x["w"] for x in words[k:k + len(needle.split())]) == needle)
    return max(s for s in st if s <= words[i]["s"])


SGW, EDW = W(SG), W(ED)


def sg_shots():
    """the reproduction's planner part (plan_parts/c1.json of zz-fl-stargate) on these words"""
    rows = [("Two hours", "Flat West Texas ranch land to the horizon", "video",
             ["West Texas ranch land drone", "Fort Worth Abilene Texas prairie drone", "Texas prairie ranch footage"]),
            ("This is Abilene,", "Abilene, Texas seen from above", "video",
             ["Abilene Texas drone footage", "Abilene Texas downtown aerial", "small Texas city drone footage"]),
            ("It was founded", "Texas and Pacific Railway tracks in old Abilene", "image",
             ["Texas and Pacific Railway Abilene", "Abilene Texas and Pacific depot", "historic Texas railroad photo"]),
            ("For more than", "Historic downtown Abilene street", "video",
             ["Abilene Texas historic downtown", "Abilene Texas old buildings footage", "small town Texas main street"]),
            ("Then the bulldozers", "Stargate Abilene buildings under construction", "video",
             ["Stargate Abilene construction drone", "Stargate Abilene data center buildings", "data center construction site drone"]),
            ("This is the first", "Stargate project announced at the White House", "video",
             ["Stargate project White House announcement", "Stargate project announcement January 2025", "White House exterior footage"]),
            ("Here, OpenAI will", "OpenAI and Oracle servers at Stargate Abilene", "video",
             ["Stargate Abilene OpenAI Oracle", "Oracle OpenAI data center Abilene", "data center server racks footage"]),
            ("Each building is", "Racks of Nvidia chips inside a Stargate building", "image",
             ["Stargate Abilene Nvidia chips", "Nvidia GB200 server rack", "Nvidia data center rack"]),
            ("At full size,", "The Stargate Abilene campus and its power lines", "video",
             ["Stargate Abilene campus aerial", "Stargate Abilene power substation drone", "high voltage substation drone"]),
            ("Gas turbines, wind", "Gas turbines and wind farms feeding the campus", "video",
             ["Stargate Abilene gas turbines", "West Texas wind farm drone", "wind turbines drone footage"])]
    return [{"id": i + 1, "start": at(SGW, a), "kind": k, "must_show": ms, "queries": list(qs), "overlays": []}
            for i, (a, ms, k, qs) in enumerate(rows)]


try:
    # ============================================================ 1. the planner's topic rewrite
    print("1. the topic rewrite keeps the line's own place and the video's setting")
    sh = sg_shots()
    logs = []
    check("unlock_queries runs on the Stargate part", lambda: PG.unlock_queries(sh, SGW, "Stargate Abilene", logs.append) >= 1)
    q = {s["id"]: s["queries"] for s in sh}
    check("a line that SAYS Abilene keeps it: 'Abilene Texas drone footage' (was 'Texas drone footage': Sam Rayburn Lake, Austin)",
          lambda: q[2][0] == "Abilene Texas drone footage")
    check("the setting stays on a line that does not say it: 'Abilene Texas historic downtown' (was 'Texas historic downtown': "
          "Amarillo)", lambda: q[4][0] == "Abilene Texas historic downtown")
    check("...and on the Texas and Pacific line: 'Texas and Pacific Railway Abilene' (was the Baird depot's 'Texas and Pacific "
          "Railway')", lambda: q[3][0] == "Texas and Pacific Railway Abilene")
    check("the subject's own word still leaves a line that does not say it: 'Stargate Abilene gas turbines' -> 'Abilene gas "
          "turbines' (was the must_show clause 'Gas turbines wind farms feeding campus': nothing found)",
          lambda: q[10][0] == "Abilene gas turbines" and "Gas turbines wind farms feeding campus" not in q[10])
    check("a shot whose must_show names Stargate is left as planned", lambda: q[5][0] == "Stargate Abilene construction drone")
    check("every rewrite printed before -> after", lambda: any("->" in x and "Abilene gas turbines" in x for x in logs))
    vague = [{"id": 1, "start": 0.0, "kind": "video", "must_show": "Eight colossal structures rise from the red dirt",
              "queries": ["Stargate construction site", "Stargate construction drone"]},
             {"id": 2, "start": 99.0, "kind": "video", "must_show": "x", "queries": ["Stargate Abilene"]}]
    PG.unlock_queries(vague, W("On the edge of town, eight colossal structures now rise from the red dirt."), "Stargate Abilene",
                      lambda m: None)
    check("a must_show clause that names nothing never replaces the planner's search ('construction site' stays; was "
          "'Eight colossal structures rise red dirt')", lambda: vague[0]["queries"][0] == "construction site")
    t7 = [{"id": 1, "start": 0.0, "kind": "video", "must_show": "Sharp Corporation solar factory",
           "queries": ["Perovskite solar Sharp Corporation factory", "Perovskite solar Toin University"]}]
    PG.unlock_queries(t7, W("The company built its first plant in Japan."), "Perovskite solar", lambda m: None)
    check("test 7 as before: 'Perovskite solar Sharp Corporation factory' -> 'Sharp Corporation factory'",
          lambda: t7[0]["queries"][0] == "Sharp Corporation factory")
    check("...and a named must_show still takes a short rest's place ('Toin University' -> the must_show clause)",
          lambda: t7[0]["queries"][1] == "Sharp Corporation solar factory")

    # ============================================================ 2. split pieces: whole names, never a bare name as must_show
    print("2. split pieces search whole names")
    W8 = W("Stay with me. The Strait of Gibraltar links the Atlantic Ocean and the Mediterranean Sea. Think of it like a motorway.")
    check("the old test-8 piece search stays 'Strait Gibraltar Atlantic Ocean' (no sentence starts)",
          lambda: PG._span_query(W8, 0, 99) == "Strait Gibraltar Atlantic Ocean")
    snow = W("Around six hundred and fifty million years ago, the planet was locked in Snowball Earth, a deep freeze that covered the "
             "globe in ice almost to the equator. When the ice finally melted, the oceans changed chemically.")
    t_earth = next(w["s"] for w in snow if w["w"] == "Earth,")
    check("a name the piece's edge cuts is taken whole: 'Snowball Earth' over a piece starting on 'Earth'",
          lambda: PG._span_names(snow, t_earth, 99) [:1] == ["Snowball Earth"])
    tp = W("It was founded in 1881, when the railroad arrived, and the town grew up along the old Texas and Pacific tracks, shipping "
           "cattle to the east. For more than a century, not much changed.")
    check("'Texas and Pacific' is ONE name (never 'Texas' + 'Pacific')", lambda: PG._span_names(tp, 0, 99)[:1] == ["Texas and Pacific"])
    check("a must_show's visual noun: 'tracks', 'globe', 'fossil beds'",
          lambda: (PG._visual_noun("Texas and Pacific Railway tracks in old Abilene"), PG._visual_noun("Snowball Earth: the whole "
                   "globe frozen in ice"), PG._visual_noun("Mistaken Point fossil beds on the Newfoundland coast")) == ("tracks", "globe", "fossil beds"))
    PD = os.path.join(TMP, "plans")
    os.makedirs(PD)
    here = os.getcwd()

    def finish_on(slug, words, shots, subject, old=None):
        os.chdir(PD)
        try:
            pd = os.path.join("projects", slug)
            os.makedirs(pd, exist_ok=True)
            json.dump({"duration": words[-1]["e"] + 0.5, "words": words}, open(os.path.join(pd, "words.json"), "w", encoding="utf-8"))
            json.dump({"slug": slug, "status": "running", "options": {}}, open(os.path.join(pd, "job.json"), "w", encoding="utf-8"))
            if old is not None:                                 # (a decision already in plan.json: "commentary": true)
                json.dump(old, open(os.path.join(pd, "plan.json"), "w", encoding="utf-8"))
            lines = []
            with contextlib.redirect_stdout(io.StringIO()):
                P = PG.prepare(slug, None, subject, log=lines.append)
                plan = PG.finish(slug, P, shots, log=lines.append, detail=True)
            return plan, lines
        finally:
            os.chdir(here)
    sp, _ = finish_on("snow", snow, [{"start": 0.0, "kind": "video", "must_show": "Snowball Earth: the whole globe frozen in ice",
                                      "queries": ["Snowball Earth frozen globe animation", "Snowball Earth ice covered planet",
                                                  "glacier ice sheet aerial footage"]},
                                     {"start": next(s for s in starts_of(snow) if s > 0), "kind": "video",
                                      "must_show": "Ice melting into the ocean", "queries": ["glacier ice melting into sea"]}], "")
    piece = next((s for s in sp["shots"] if abs(s["start"] - t_earth) < 0.01), {})
    check("the piece starting on 'Earth': its parent's must_show (was the bare 'Earth'), marked ms_parent",
          lambda: piece.get("must_show") == "Snowball Earth: the whole globe frozen in ice" and piece.get("ms_parent") is True)
    check("...and no bare 'Earth' search (the parent's searches hold 'Snowball Earth': they rotate)",
          lambda: "Earth" not in piece.get("queries", []) and piece.get("queries", [""])[0] == "Snowball Earth ice covered planet")
    tpp, _ = finish_on("tp", tp, [{"start": 0.0, "kind": "video", "must_show": "Texas and Pacific Railway tracks in old Abilene",
                                   "queries": ["Abilene Texas 1881 railroad", "historic Texas railroad photo"]},
                                  {"start": next(s for s in starts_of(tp) if s > 0), "kind": "video", "must_show": "Old downtown",
                                   "queries": ["Abilene historic downtown"]}], "")
    p2 = next((s for s in tpp["shots"] if 0 < s["start"] < starts_of(tp)[1]), {})
    check("a piece that says a NEW name searches it whole + the parent's noun: 'Texas and Pacific tracks' (was 'Texas Pacific'; "
          "1881 makes it an archive video: + the decade's archival words)",
          lambda: p2.get("queries", [""])[0].startswith("Texas and Pacific tracks"))
    check("...and its must_show is that name with its noun, never a bare name", lambda: p2.get("must_show") == "Texas and Pacific tracks")

    # ============================================================ 3. the planner prompts + finish's subject-films line
    print("3. the planner prompts and finish's line")
    check("Gemini's prompt: a vague line searches the place / site / thing it is about",
          lambda: "names nothing you can film" in PG.PROMPT and "never its abstract words" in PG.PROMPT)
    check("the planner agents' house rules say it too", lambda: "A vague line" in PA.HOUSE and "never its abstract words" in PA.HOUSE)
    _, ln = finish_on("nh", W("The Nordhavn 41 crossed the Atlantic in nine days. Nordhavn built it in Dana Point."),
                      [{"start": 0.0, "kind": "video", "must_show": "Nordhavn 41 at sea", "queries": ["Nordhavn 41 at sea drone"]}],
                      "Nordhavn 41")
    check("a named subject: finish says the footage fetch gets its own films first (and how to turn it off)",
          lambda: any(x.startswith("[plan] named subject: the footage fetch downloads its own films first") and
                      '"subject_films": false' in x for x in ln))
    # footage round 3, gap 32 (the C2 shark case: "megalodon" searches found only namesakes, games and today's sharks - the line
    # went miss -> an empty redo shot -> card): a line no camera filmed is planned up front - both planners' rule, and finish marks it
    check("gap 32: Gemini's prompt and the planner agents' house rules say a line about an extinct animal gets its fossils / a "
          "museum reconstruction / a drawing - never a search for the living animal; a deep-time line about a place still there "
          "searches it as it is today (never its drawings: the code keeps such a line's searches)",
          lambda: all("never a search for the living animal" in t and "megalodon tooth fossil" in t and "as it is today" in t
                      for t in (PG.PROMPT, PA.HOUSE)))
    NFW = W("Off the coast of South Africa, a great white breaches. It strikes a seal from below. Twenty million years ago the "
            "megalodon ruled these seas. Its teeth were as long as a human hand. Today a great white patrols the same water.")
    nfs = [{"start": 0.0, "kind": "video", "must_show": "Great white breaching off South Africa",
            "queries": ["great white shark breaching South Africa"]},
           {"start": at(NFW, "Twenty million years"), "kind": "video", "must_show": "The giant megalodon in a prehistoric sea",
            "queries": ["megalodon shark swimming ocean", "giant prehistoric shark"]},
           {"start": at(NFW, "Its teeth were"), "kind": "video", "must_show": "Megalodon tooth next to a human hand",
            "queries": ["megalodon tooth size comparison", "shark tooth closeup"]},
           {"start": at(NFW, "Today a great"), "kind": "video", "must_show": "Great white patrolling the water",
            "queries": ["great white shark swimming"]}]
    pnf, lnf = finish_on("nf_shark", NFW, [dict(s) for s in nfs], "Great White Shark")
    bnf = {s["start"]: s for s in pnf["shots"]}
    m2, m3 = bnf.get(nfs[1]["start"], {}), bnf.get(nfs[2]["start"], {})
    check(f"gap 32: finish marks only the megalodon lines - the one that says it and the one whose must_show names it ('Its teeth "
          f"were as long as a human hand') - each an AI-image candidate ({[s.get('nofilm') for s in pnf['shots']]})",
          lambda: [s["start"] for s in pnf["shots"] if s.get("nofilm")] == [nfs[1]["start"], nfs[2]["start"]]
          and m2.get("nofilm") == m3.get("nofilm") == "an extinct animal (megalodon)" and m2.get("ai") is True and m3.get("ai") is True
          and m2.get("nofilm_name") == m3.get("nofilm_name") == "megalodon" and any("no camera filmed" in x for x in lnf))
    check(f"...the line with only living searches gets its fossil / reconstruction searches first ({m2.get('queries')}); the one "
          f"with a 'tooth' search keeps its own ({m3.get('queries')})",
          lambda: m2.get("queries", [""])[:2] == ["Megalodon fossil", "Megalodon fossil museum reconstruction"]
          and "megalodon tooth size comparison" in m3.get("queries", []) and not any("fossil" in q for q in m3.get("queries", [])))
    check(f"...an image shot only between two video shots - never two non-video shots in a row "
          f"({[s['kind'] for s in pnf['shots']]})", lambda: [s["kind"] for s in pnf["shots"]] == ["video", "image", "video", "video"])
    psg, _ = finish_on("nf_sg", SGW, sg_shots(), "Stargate Abilene")
    check("gap 32: the Stargate plan has no line no camera filmed - nothing marked there (the shark plan's megalodon lines were)",
          lambda: not any(s.get("nofilm") or s.get("nofilm_name") for s in psg["shots"]) and m2.get("nofilm") and m3.get("nofilm"))
    EDQ = W(ED, 0.25)                                           # (short enough that no line is split: one shot per line)
    eds = [("Long before", "Strange Ediacaran creatures on the ancient sea floor", ["Ediacaran biota sea floor reconstruction"]),
           ("Around six hundred", "Snowball Earth: the whole globe frozen in ice",
            ["Snowball Earth frozen globe animation", "Snowball Earth ice covered planet"]),
           ("When the ice", "Ice melting into the ocean", ["Snowball Earth ice melting ocean"]),
           ("Oxygen built up", "Oxygen bubbles rising through deep ocean water", ["oxygen bubbles deep ocean footage"]),
           ("What appeared next", "Ediacaran biota fossils on a rock surface", ["Ediacaran biota fossils footage"]),
           ("Charnia looked like", "Charnia, the feather-shaped Ediacaran fossil", ["Charnia Ediacaran frond"]),
           ("Dickinsonia was a", "Dickinsonia, the ribbed oval Ediacaran fossil", ["Dickinsonia Ediacaran biota reconstruction"]),
           ("In 2018, researchers", "Dickinsonia fossil from the White Sea cliffs, Russia", ["Dickinsonia fossil White Sea Russia"]),
           ("On the coast", "Mistaken Point fossil beds on the Newfoundland coast", ["Mistaken Point Newfoundland fossils"]),
           ("They were among", "Ediacaran biota, among Earth's first animals", ["Ediacaran biota first animals reconstruction"])]
    ped, _ = finish_on("nf_ed", EDQ, [{"start": at(EDQ, a), "kind": "video", "must_show": ms, "queries": list(q)}
                                      for a, ms, q in eds], "Ediacaran biota")
    bed = {s["start"]: s for s in ped["shots"]}
    sn, ea = bed.get(at(EDQ, "Around six hundred"), {}), bed.get(at(EDQ, "What appeared next"), {})
    check(f"gap 32, the Ediacaran sample: its deep-time lines are marked ('six hundred and fifty million years ago', 'the Ediacaran "
          f"biota') and nothing else - never 'Long before dinosaurs' (it only compares) ({[(s['start'], s.get('nofilm')) for s in ped['shots'] if s.get('nofilm')]})",
          lambda: [s["start"] for s in ped["shots"] if s.get("nofilm")] == [sn.get("start"), ea.get("start")]
          and sn.get("nofilm") == "deep time (six hundred and fifty million years ago)" and ea.get("nofilm") == "deep time (ediacaran)")
    check(f"...deep time keeps its searches and its kind, no animal named ({sn.get('queries')}, {ea.get('queries')}) - marked "
          f"as such, an AI-image candidate", lambda: sn.get("queries") == eds[1][2] and ea.get("queries") == eds[4][2]
          and sn.get("kind") == ea.get("kind") == "video" and not sn.get("nofilm_name") and not ea.get("nofilm_name")
          and sn.get("nofilm") and sn.get("ai") is True and ea.get("ai") is True)
    pcm, _ = finish_on("nf_com", NFW, [dict(s) for s in nfs], "Great White Shark", old={"commentary": True, "shots": []})
    check("gap 32: a commentary video never (a film's megalodon IS filmed): the same shots unmarked there (marked above)",
          lambda: pcm.get("commentary") is True and not any(s.get("nofilm") for s in pcm["shots"])
          and sum(1 for s in pnf["shots"] if s.get("nofilm")) == 2)
    # (the code review of batches 7+8: an animal the line names only as a time reference / comparison, a place named after it, a
    # namesake, one the planner's own reading never names, and the Permian's oil / a period's rocks lost their searches, subject
    # films and redo to a "Dinosaur fossil" / deep-time mark)
    nf_neg = [("Sharks survived the asteroid that wiped out the dinosaurs.", "Great white shark gliding through blue water",
               ["great white shark swimming ocean", "shark underwater 4k"]),
              ("Sharks outlived the dinosaurs and four mass extinctions.", "Great white shark gliding through blue water",
               ["great white shark swimming underwater 4k"]),
              ("Crocodiles have barely changed since the age of the dinosaurs.", "A Nile crocodile basking", ["nile crocodile basking"]),
              ("Birds are the last living dinosaurs.", "A flock of birds in flight", ["birds flock flying"]),
              ("Chickens are the closest living relatives of the T. rex.", "Chickens in a farmyard", ["chickens farmyard"]),
              ("Dinosaur Provincial Park in Alberta is a UNESCO site.", "Dinosaur Provincial Park badlands",
               ["Dinosaur Provincial Park Alberta drone"]),
              ("Millions of users moved to Mastodon after the Twitter takeover.", "Mastodon app on a phone screen",
               ["Mastodon social network app"]),
              ("T-Rex is the name of Chrome's offline dinosaur game.", "Chrome dinosaur game on a laptop", ["Chrome dinosaur game"]),
              ("The Dodo app was downloaded a million times.", "The Dodo app on a phone", ["The Dodo app"]),
              ("Big banks are dinosaurs in the age of fintech.", "A bank headquarters downtown", ["bank headquarters skyscraper"]),
              ("Drilling in the Permian slowed this year.", "Oil pumpjacks in West Texas", ["Permian Basin oil pumpjacks drone"]),
              ("The Permian's oil output keeps growing.", "Oil field at sunset", ["Permian Basin oil field"]),
              ("Hikers explore the Jurassic limestone of the gorge.", "Hikers in a limestone gorge", ["limestone gorge hikers"])]
    got_nf = []
    for line_, ms_, qs_ in nf_neg:
        sh_ = [{"id": 1, "start": 0.0, "kind": "video", "must_show": ms_, "queries": list(qs_)}]
        got_nf.append((line_, PG.plan_nofilm(sh_, W(line_), log=lambda m: None), sh_[0]))
    check(f"gap 32: never marked - a living animal's line naming dinosaurs as a time reference ('Sharks survived the asteroid that "
          f"wiped out the dinosaurs' under great-white searches keeps its searches and kind), a place named after one, a namesake "
          f"(Mastodon, Chrome's T-Rex, The Dodo), an animal the planner never names ('banks are dinosaurs'), the Permian's oil, "
          f"a period's limestone {[(l_[:30], sh_.get('nofilm')) for l_, ids_, sh_ in got_nf if ids_ or sh_.get('nofilm')]}",
          lambda: all(not ids_ and not sh_.get("nofilm") and not sh_.get("nofilm_name") and sh_["kind"] == "video"
                      and sh_["queries"] == next(q for l2, _, q in nf_neg if l2 == l_) for l_, ids_, sh_ in got_nf))
    # ...while the planner who names the extinct animal keeps the mark (the C2 megalodon line: "megalodon shark ocean" -> fossils)
    sh_ = [{"id": 1, "start": 0.0, "kind": "video", "must_show": "A huge shark in a prehistoric sea", "queries": ["megalodon shark ocean"]}]
    ids_ = PG.plan_nofilm(sh_, W("Twenty million years ago the megalodon ruled these seas."), log=lambda m: None)
    check(f"...the megalodon line whose searches name it stays marked ({sh_[0].get('nofilm')}, {sh_[0].get('queries')})",
          lambda: ids_ == [1] and sh_[0].get("nofilm_name") == "megalodon"
          and sh_[0]["queries"][:2] == ["Megalodon fossil", "Megalodon fossil museum reconstruction"])

    # ============================================================ 4. whole names in the title test
    print("4. fetch's title test on whole names")
    check("'Pacific' of 'Texas and Pacific' is no evidence: Union Pacific refused for 'Texas and Pacific tracks'",
          lambda: F.title_relevant("Texas and Pacific", "Union Pacific Megatrain Roars Through Abilene, TX", ["Texas and Pacific"]) is False)
    check("'Earth' of 'Snowball Earth': 'How Volcanoes Froze the Earth' refused, 'A Snowball Earth: How The Ice Age...' kept",
          lambda: F.title_relevant("Snowball Earth frozen globe animation", "How Volcanoes Froze the Earth (Twice)", ["Snowball Earth"]) is False
          and F.title_relevant("Snowball Earth frozen globe animation", "A Snowball Earth: How The Ice Age Nearly Wiped Out All Of Life",
                               ["Snowball Earth"]))
    # (the fix-up review 2026-11-11: 'Florida' for "South Florida" refused the delivered Learjet video's Fort Myers storm - used on
    # 2 shots - and 'Palm Beach' for "Palm Beach County" the crash film; a place's core counts as it, as written)
    check("a place name's core counts as it: the state of 'South Florida' / 'West Texas', 'Palm Beach' of 'Palm Beach County'",
          lambda: F.title_relevant("South Florida thunderstorm footage", "Time Lapse Lightning Storm Fort Myers Florida 8/20/15",
                                   ["South Florida"])
          and F.title_relevant("Palm Beach County Florida road aerial",
                               "Witness Eduin Cruz shares video of fatal Learjet 60 crash in Palm Beach", ["Palm Beach County"])
          and F.title_relevant("West Texas wind farm drone", "'Turbine graveyards' sprawled across Texas", ["West Texas"])
          and F.title_relevant("West Texas wind farm drone", "West Texas Wind Turbine Farm - A Drone View", ["West Texas"]))
    check("...as written, never its words in another order ('FREE DRONE STOCK FOOTAGE Beach Palm trees'); a name that is no part "
          "of a place keeps the whole-name rule ('The Gulf Of America' for 'Gulf of Mexico')",
          lambda: not F.title_relevant("Palm Beach County Florida road aerial", "FREE DRONE STOCK FOOTAGE Beach Palm trees",
                                       ["Palm Beach County"])
          and not F.title_relevant("over Gulf of Mexico", "Donald Trump And Claudia Sheinbaum's Beef About The Gulf Of America",
                                   ["Gulf of Mexico"]))
    check("the initials count as the whole name ('T and P', 'T&P' for Texas and Pacific)",
          lambda: SP.has_name("Serene Drone Flight Over Abilene's Historic T and P Railroad Depot", "Texas and Pacific")
          and SP.has_name("T&P Documentary: The Fallen Star Of Texas", "Texas and Pacific"))
    check("no names given: the old one-word test exactly ('Wild Pacific' for 'Pacific')", lambda: F.title_relevant("Pacific", "Wild Pacific"))

    # ============================================================ 5. the place test
    print("5. another place refused on a line that names a place")
    os.chdir(TMP)
    os.makedirs(os.path.join("projects", "pl_sg"), exist_ok=True)
    os.makedirs(os.path.join("projects", "pl_ed"), exist_ok=True)

    class _Cx:
        pass

    def names_cx(slug, words, shots, subject):
        os.makedirs(os.path.join("projects", slug), exist_ok=True)
        cx = _Cx()
        cx.root, cx.com, cx.slug = os.path.join("projects", slug), False, slug
        cx.subj_word = SP.subject_word(subject)                     # (as fetch._setup sets it before _names_setup)
        cx.plan = {"subject": subject, "shots": shots}
        json.dump({"duration": words[-1]["e"] + 0.5, "words": words}, open(os.path.join(cx.root, "words.json"), "w", encoding="utf-8"))
        for a, b in zip(shots, shots[1:]):
            a["end"] = b["start"]
        shots[-1]["end"] = words[-1]["e"] + 0.5
        getattr(F, "_names_setup", lambda c: None)(cx)           # (the old code has none: its checks below FAIL)
        return cx
    sgs = sg_shots()
    cxs = names_cx("pl_sg", SGW, sgs, "Stargate Abilene")
    eds = [{"id": 11, "start": at(EDW, "In 2018, researchers"), "must_show": "Dickinsonia fossil from the White Sea cliffs, Russia",
            "queries": ["Dickinsonia fossil White Sea Russia"]},
           {"id": 13, "start": at(EDW, "On the coast"), "must_show": "Mistaken Point fossil beds on the Newfoundland coast",
            "queries": ["Mistaken Point Newfoundland fossils"]},
           {"id": 14, "start": at(EDW, "They were among"), "must_show": "Ediacaran biota, among Earth's first animals", "queries": ["x"]}]
    cxe = names_cx("pl_ed", EDW, eds, "Ediacaran biota")
    by = {s["id"]: s for s in sgs}

    def why(cx, shot, title):
        return SP.place_reason(title, F._line_places(cx, shot), cx.vsaid, getattr(cx, "vpaired", None))
    check("the setting: 'abilene' of 'Stargate Abilene' (said on its own as a place)", lambda: cxs.setting == {"abilene"})
    REFUSE = [(2, "Stunning 4K Drone Tour of Sam Rayburn Lake | East Texas Aerial Views + Facts 4K"), (2, "Austin, Texas | 4K Drone Footage"),
              (2, "Houston, Texas from Above | Stunning 4K Cinematic Drone Film"),
              (4, "Exploring Amarillo, Texas: Route 66 Historic Downtown, Art Deco Courthouse & Mirror Building"),
              (3, "File:Baird Texas and Pacific Depot.jpg Depot in Baird, Texas"),
              (3, "Riding on the Historic Smoky Valley Railroad ||| Abilene, Kansas"),
              (5, "Frontier Data Center Construction Update (4K) | Massive AI Campus in Shackelford County, T"),
              (10, "Windmills Wind Farms Kansas Sunset I70 Highway Travel 4K BROLL")]
    for sid, t in REFUSE:
        check(f"shot {sid}: refused '{t[:62]}'", lambda sid=sid, t=t: bool(why(cxs, by[sid], t)))
    for t in ("Wonderful white cliff in Crimea in a sunny summer day. Shot. Aerial for unusual shaped mountain and",
              "Crimea White Cliffs Stock Video"):
        check(f"the White Sea line: refused '{t[:50]}'", lambda t=t: bool(why(cxe, eds[0], t)))
    KEEP = [(1, "Drone footage of my off grid land in West Texas"), (9, "stargate project Abilene tx"),
            (6, "What is Stargate? President Trump announces $500 billion investment in AI Infrastructure project"),
            (4, "A Walking Tour of Abilene's Historic Downtown in west-central Texas"),
            (3, "File:Locomotive 653 Arriving at Depot, Texas and Pacific Railway Company"),
            (2, "Abilene, TX 4K drone footage: Kirby Lake 8-7-24"), (2, "Downtown Abilene After Rain | Cinematic Drone Flight"),
            (10, "West Texas Wind Turbine Farm - A Drone View"), (5, "Stargate project Abilene, texas")]
    for sid, t in KEEP:
        check(f"shot {sid}: kept '{t[:62]}'", lambda sid=sid, t=t: why(cxs, by[sid], t) is None)
    for s, t in ((eds[0], "Arctic Circle Ice Diving, White Sea, Russia"), (eds[0], "Dickinsonia: How did it move?"),
                 (eds[1], "Land & Sea: Mistaken Point mystique"), (eds[2], "Windmills Wind Farms Kansas Sunset")):
        check(f"Ediacaran shot {s['id']}: kept '{t[:50]}' (its own place / a line naming no place)", lambda s=s, t=t: why(cxe, s, t) is None)
    # footage round 3, gap 7 through fetch._line_places (the places the shot loop hands the rule): (a) another part of the line's
    # state, (b) a town before a TOWN_AFTER word, (c) a bare town of the line's own state, (d) the namesake with no comma
    check("gap 7 on the shot loop's places: shot 1 (West Texas) refuses 'North Texas ranch land drone 4K', shot 2 'Austin Downtown & "
          "Texas Capitol' and 'Amarillo Drone Footage 4K', shot 3 the namesake 'Abilene Kansas drone 4K' - shot 1 keeps 'West Texas "
          "and North Texas storms', shot 10 (Texas only) 'North Texas wind farm', shot 2 'Abilene to Kansas City road trip'",
          lambda: "North Texas" in (why(cxs, by[1], "North Texas ranch land drone 4K") or "")
          and "Austin" in (why(cxs, by[2], "Austin Downtown & Texas Capitol") or "")
          and "Amarillo" in (why(cxs, by[2], "Amarillo Drone Footage 4K") or "")
          and "namesake" in (why(cxs, by[3], "Abilene Kansas drone 4K") or "")
          and why(cxs, by[1], "West Texas and North Texas storms") is None and why(cxs, by[10], "North Texas wind farm") is None
          and why(cxs, by[2], "Abilene to Kansas City road trip") is None)
    # the fix-up review 2026-11-11 (the Learjet videos): a namesake needs the state the voice-over / the plan puts the town in; a
    # search's bag of words makes no place; Distrito Federal's English name is no place in "Federal Aviation"; a town the
    # voice-over says carries its state; a name gluing the subject's word to another is no whole name
    LJ = W("Start with a Sunday morning in Austin. The jet left Austin and landed in North Eleuthera. The NTSB opened an "
           "investigation the same day. The Florida Learjet 60 crash killed five people. FAA investigators came too.")
    ljs = [{"id": 1, "start": 0.0, "kind": "video", "must_show": "Austin Texas morning skyline aerial",
            "queries": ["Austin Texas morning aerial"]},
           {"id": 2, "start": at(LJ, "The jet left"), "kind": "video", "must_show": "North Eleuthera, Bahamas from the air",
            "queries": ["North Eleuthera Bahamas aerial footage"]},
           {"id": 3, "start": at(LJ, "The NTSB opened"), "kind": "video", "must_show": "NTSB investigators at the crash site",
            "queries": ["NTSB Florida investigation", "NTSB investigators crash scene"]},
           {"id": 4, "start": at(LJ, "The Florida Learjet"), "kind": "video", "must_show": "the Learjet 60 crash site",
            "queries": ["Learjet 60 crash investigation Florida"]}]
    cxl = names_cx("pl_lj", LJ, [dict(s) for s in ljs], "Learjet 60")
    for t in ("Twilight in Austin, Texas", "Austin, TX", "New Years Eve (Sunset) Drone Flight 2018-2019 Austin, Texas"):
        check(f"'a Sunday morning in Austin' (Texas never said; its must_show / search say it): kept '{t}' (was: a namesake)",
              lambda t=t: why(cxl, cxl.plan["shots"][0], t) is None)
    check("...a namesake in another state is still refused ('Austin, Minnesota': the plan puts Austin in Texas)",
          lambda: "namesake" in (why(cxl, cxl.plan["shots"][0], "Sunrise over Austin, Minnesota") or ""))
    check("a search's bag of words makes no place ('NTSB Florida investigation': NTSB's lines refused Missouri, Boise ...) - a "
          "must_show's 'Austin Texas morning skyline aerial' still does",
          lambda: "ntsb" not in cxl.vplaces and not F._line_places(cxl, cxl.plan["shots"][2]) and "austin" in cxl.vplaces)
    check("'FAA: Federal Aviation Administration ...' names no place (Distrito Federal's English name)",
          lambda: "federal" not in SP.title_places("FAA: Federal Aviation Administration investigators at the crash site")[1])
    check("a name gluing the subject's word to another ('the Florida Learjet 60 crash') is no whole name: the crash film is kept",
          lambda: "Florida Learjet" not in cxl.multi and any(r["name"] == "Florida Learjet" for r in cxl.vruns)
          and F.title_relevant("Learjet 60 crash investigation Florida",
                               "New Video Shows Learjet 60 Disintegrating on Impact Near West Palm Beach", cxl.multi))
    cxl2 = names_cx("pl_lj2", LJ, [dict(s) for s in ljs[1:]], "Learjet 60")     # (no must_show names Austin: no place here)
    check("a line that says Austin (no place of the plan) keeps 'Take-Off Austin, TX KAUS night': a town the voice-over says "
          "carries its state", lambda: "austin" not in cxl2.vplaces and why(cxl2, cxl2.plan["shots"][0], "Take-Off Austin, TX KAUS night") is None)
    os.chdir(ROOT)

    # ============================================================ 6-9. the real shot code with a fake search / download / picture check
    print("6-9. the shot loop (fakes around studio.fetch._do_shot)")
    os.chdir(TMP)
    CFG = {"hits": {}, "refuse": {}, "score": {}, "tries": [], "searched": [], "desc": {}}
    DUMMY = set()
    TITLES = {}                                                 # (a hit's title: the download's info carries it, as yt-dlp's does)

    def fake_search(q, limit=8, cc=True, own_login=None):
        CFG["searched"].append(q)
        TITLES.update({h["id"]: h.get("title") for h in CFG["hits"].get(q, [])})
        return [dict(h) for h in CFG["hits"].get(q, [])]

    def fake_dl(vid, dest, start, dur, total=0, tell=None):
        CFG["tries"].append((vid, round(start, 1)))
        r = CFG["refuse"].get(vid)
        if r:
            n = sum(1 for v, _ in CFG["tries"] if v == vid)
            kind = r(n) if callable(r) else r
            if kind in ("held", "burst"):                       # (yt-dlp unit 2 round 2: the shot loop's HeldBack branch)
                e_ = F.HeldBack("Requested format is not available (YouTube offered 1 video format, max 360p)")
                e_.burst = kind == "burst"
                raise e_
            if kind == "cut":
                raise F.Refused("cut", cuts={"events": 1, "longest": 3.0, "after": 2.0, "have": dur})
            raise F.Refused("face", at=0.5)
        open(dest, "wb").write(b"\0" * 5000)
        DUMMY.add(os.path.abspath(dest))
        # (footage round 3, gap 2: the closest clip's place test reads the video's title, gap 2(c) its full description)
        return {"title": TITLES.get(vid) or vid, "uploader": "x", "license": None, "description": CFG["desc"].get(vid)}

    real_probe = F._probe
    F._probe = lambda p: (1920, 1080, 60.0) if os.path.abspath(p) in DUMMY else real_probe(p)
    F._yt_search, F.yt_download = fake_search, fake_dl
    F._lookup = lambda vid: {"id": vid, "formats": []}
    F.clean_offset = lambda path, need, have: 0.0
    F.has_qr = lambda p: False
    HEAD = {"fn": lambda p: False}
    F.has_talking_head = lambda p: HEAD["fn"](p)
    F.wiki_image = lambda q, dest, subject=None, line="", refuse=None: None
    F.openverse_image = lambda q, dest, min_w=900, exclude=None, subject=None, line="", refuse=None: None
    F.web_image = lambda *a, **k: None
    F.web_screenshot = lambda *a, **k: None
    F.STOCK_DIR = os.path.join(TMP, "nostock")
    os.makedirs(F.STOCK_DIR)

    def last_vid(path):
        return next((v for v, _ in reversed(CFG["tries"])), "")

    def fake_score(path, texts):
        tab = CFG["score"]
        if callable(tab):
            return tab(last_vid(path), [t.lower() for t in texts])
        return tab.get(last_vid(path), 0.5)
    G.score, G.warm, G.prefetch = fake_score, (lambda: None), (lambda path, extra=None: None)
    G.clip_emb, G.score_emb = (lambda path: None), (lambda emb, texts: None)
    G.slide_prob = lambda path, ws=None, lt="": None
    G.slide_reason = lambda path, lt="": None
    G.file_reason = lambda path: None
    G.overlay_reason = lambda path, lt="": CFG.get("ovl", {}).get(os.path.basename(path))
    G.slide_ban = lambda *a, **k: None

    def project(slug, words, shots, subject, **plan_keys):
        pd = os.path.join("projects", slug)
        shutil.rmtree(pd, ignore_errors=True)
        os.makedirs(pd)
        json.dump({"duration": words[-1]["e"] + 0.5, "words": words}, open(os.path.join(pd, "words.json"), "w", encoding="utf-8"))
        json.dump({"subject": subject, "photo_every": 0, "commentary": False, "shots": shots, **plan_keys},
                  open(os.path.join(pd, "plan.json"), "w", encoding="utf-8"))
        return pd

    def run_shot(slug, sid, **cfg):
        """F._setup + F._do_shot for one shot -> (its entry, the console lines)"""
        CFG.update({"desc": {}, **cfg}); CFG["tries"].clear(); CFG["searched"].clear()   # (desc: the videos' full descriptions)
        F._NOHD.clear()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            cx = F._setup(slug)
            si = next(i for i, s in enumerate(cx.plan["shots"]) if s["id"] == sid)
            e = F._do_shot(cx, si, cx.plan["shots"][si], F._Rt())
        return e, out.getvalue().splitlines(), cx

    H = lambda vid, title, ch="Someone", d=400: {"id": vid, "title": title, "channel": ch, "duration": d}
    # 6a: Oracle's own film for the Oracle line (the subject filter dropped it: "no 'stargate' in title")
    sgp = sg_shots()
    project("e2e_sg", SGW, sgp, "Stargate Abilene", any_license=True, topic=True)
    q7 = [H("GGaI-smIJgs", "OpenAI, Oracle Won't Expand Flagship AI Data Center in Texas", "Bloomberg Television", 128),
          H("GhIJs4zbH0o", "Inside OpenAI's Stargate Megafactory with Sam Altman | The Circuit", "Bloomberg Originals", 500),
          H("rvlUd7GOCnc", "Why Is a West Texas Town Paying for OpenAI's Stargate?", "THE CONCRETE WHY", 500),
          H("j5ymFPuQDuE", "OpenAI executives pivot on expanding Stargate to put capacity in other locations", "CNBC Television", 152),
          H("WkkgqXrg-Xg", "Building the Future of AI Infrastructure with Oracle: Abilene, TX", "Oracle", 77)]
    e7, l7, _ = run_shot("e2e_sg", 7, hits={"Stargate Abilene OpenAI Oracle": q7}, refuse={},
                         score=lambda vid, ts: 0.9 if vid == "WkkgqXrg-Xg" else 0.0)
    check("the Oracle line: Oracle's own Abilene film is kept by the subject filter (it names Oracle, its channel is Oracle) and "
          "taken", lambda: (e7 or {}).get("id") == "WkkgqXrg-Xg")
    check("...on its first try: the line's own channel goes first", lambda: CFG["tries"][:1] and CFG["tries"][0][0] == "WkkgqXrg-Xg")
    # (yt-dlp unit 2 round 2) the shot loop's HeldBack branch: an isolated verdict = the video's own (_NOHD, no try spent) + the old
    # yt-dlp's mark on the stand-in (B5); a burst = the connection's reason, never the videos'; a verdict met earlier this run (_NOHD)
    # costs no try and marks the stand-in too
    from studio import ytdeps as YDp
    keep_old = YDp.why_old
    YDp.why_old = lambda fresh=False: "yt-dlp 2026.8.19 is older than the studio's tested 2026.10.26"
    try:
        F._HELDV.clear()
        eh, _, _ = run_shot("e2e_sg", 7, hits={"Stargate Abilene OpenAI Oracle": q7}, refuse={h["id"]: "held" for h in q7},
                            score=lambda vid, ts: 0.9)
        check("(yt-dlp round 2) HeldBack in the shot loop: each video's own verdict (_NOHD), the stand-in carries the old yt-dlp's "
              "mark (B5)", lambda: (eh or {}).get("yt_skipped") == F.OLD_SKIP and all(h["id"] in F._NOHD for h in q7))
        F._HELDV.clear()
        eb, _, _ = run_shot("e2e_sg", 7, hits={"Stargate Abilene OpenAI Oracle": q7}, refuse={h["id"]: "burst" for h in q7},
                            score=lambda vid, ts: 0.9)
        check("(yt-dlp round 2) a burst's HeldBack: the connection's reason on the stand-in, never the videos' verdict",
              lambda: (eb or {}).get("yt_skipped") == F.FMT_SKIP and not any(h["id"] in F._NOHD for h in q7))
        CFG.update({"desc": {}, "hits": {"Stargate Abilene OpenAI Oracle": q7}, "refuse": {}, "score": (lambda vid, ts: 0.9)})
        CFG["tries"].clear(); CFG["searched"].clear()
        with contextlib.redirect_stdout(io.StringIO()):
            cxp = F._setup("e2e_sg")                  # (the run's setup clears the held-back sets - seeded after it)
            F._NOHD.clear()
            F._NOHD.update({h["id"]: "Requested format is not available (YouTube offered 1 video format, max 360p)" for h in q7})
            F._HELDV.clear()
            F._HELDV.update(h["id"] for h in q7)
            sip = next(i for i, s in enumerate(cxp.plan["shots"]) if s["id"] == 7)
            ep = F._do_shot(cxp, sip, cxp.plan["shots"][sip], F._Rt())
        check("(yt-dlp round 2) a held-back verdict met earlier this run (_NOHD): no try, the stand-in marked too (B5)",
              lambda: not CFG["tries"] and (ep or {}).get("yt_skipped") == F.OLD_SKIP)
    finally:
        YDp.why_old = keep_old
        F._NOHD.clear()
        F._HELDV.clear()
    # 6b: The White House's own upload before The Daily Guardian's re-upload
    q6 = [H("jWgUB8CV6uE", "Donald Trump Stargate: President Trump with Sam Altman and Other Tech CEOs announced $500B Venture",
            "The Daily Guardian", 500),
          H("0uNqvYfXnFQ", "What is Stargate? President Trump announces $500 billion investment in AI Infrastructure project",
            "FOX 29 Philadelphia", 500),
          H("X5gMiDnYEds", "President Trump Gives Remarks Regarding U.S. Infrastructure Investment", "The White House", 500)]
    e6, l6, _ = run_shot("e2e_sg", 6, hits={"Stargate project White House announcement": q6}, score={})
    check("the announcement line: The White House's own upload (its channel, not its title, says White House) is kept and tried "
          "first", lambda: CFG["tries"][:1] and CFG["tries"][0][0] == "X5gMiDnYEds" and (e6 or {}).get("id") == "X5gMiDnYEds")
    # 7a: at most VIDEO_TRIES of one video (5 went to one ranch film)
    q1 = [H("aGuoWU2QtPE", "West Texas Ranch Drone Highlight Footage", "DeVos Media Productions", 400),
          H("xXmC0soFaPM", "Drone footage of my off grid land in West Texas", "Off Grid with Rashad", 421)]
    e1, l1, _ = run_shot("e2e_sg", 1, hits={"West Texas ranch land drone": q1},
                         refuse={"aGuoWU2QtPE": lambda n: "cut" if n == 3 else "face"}, score={})
    check(f"one video gets at most {getattr(F, 'VIDEO_TRIES', 3)} tries for a shot (a cut's next take used to add a 4th / 5th), "
          f"then the next video",
          lambda: sum(1 for v, _ in CFG["tries"] if v == "aGuoWU2QtPE") == F.VIDEO_TRIES and (e1 or {}).get("id") == "xXmC0soFaPM")
    # 7b: each search's share: the gas-turbine line's 8 tries all went to search 1, "West Texas wind farm drone" never ran
    q10a = [H(f"plant{i}aaaaa", f"Gas turbine plant {i} at work", "Some channel", 400) for i in range(4)]
    q10b = [H("lBKd5DRPCDg", "West Texas Wind Turbine Farm - A Drone View", "Yellow Rose Drones", 91)]
    sg10 = sg_shots()
    # (all three name the line's own Texas: a search naming nothing of the line keeps no share of the named ones' tries since
    # round 2 - tools/review_redo_budget_selftest.py part 4)
    sg10[9]["queries"] = ["Abilene gas turbines", "West Texas wind farm drone", "Texas wind turbines drone footage"]
    project("e2e_sg10", SGW, sg10, "Stargate Abilene", any_license=True, topic=True)
    e10, l10, _ = run_shot("e2e_sg10", 10, hits={"Abilene gas turbines": q10a, "West Texas wind farm drone": q10b},
                           refuse={f"plant{i}aaaaa": "face" for i in range(4)}, score={})
    n_q1 = sum(1 for v, _ in CFG["tries"] if v.startswith("plant"))
    check(f"search 1 keeps {getattr(F, 'QUERY_RESERVE', 2)} tries for each later search: {n_q1} tries on it (was 8), then 'West Texas wind farm "
          f"drone' runs and its Texas wind farm is taken", lambda: n_q1 == F.MAX_TRIES - 2 * F.QUERY_RESERVE
          and "West Texas wind farm drone" in CFG["searched"] and (e10 or {}).get("id") == "lBKd5DRPCDg")
    q3x = [H("kv1aaaaaaaa", "Gas turbine plant A", "Uni", 400), H("kv2aaaaaaaa", "Gas turbine plant B", "Uni", 400),
           H("kv3aaaaaaaa", "Gas turbine plant C", "Uni", 400)]
    e10b, l10b, _ = run_shot("e2e_sg10", 10, hits={"Abilene gas turbines": q3x, "West Texas wind farm drone": q3x[:1],
                                                   "Texas wind turbines drone footage": q3x[:1]},
                             refuse={"kv1aaaaaaaa": "face", "kv2aaaaaaaa": "face"}, score={})
    check("a search's hits it had no share for come back after the last search (from the run's memory, no new search): the 3rd "
          "video of search 1 is still taken", lambda: (e10b or {}).get("id") == "kv3aaaaaaaa"
          and CFG["searched"].count("Abilene gas turbines") == 1 and any("its share of the tries is used" in x for x in l10b))
    # 7c: a redo's 6 searches (the reviewer's own first, review.redo keeps 6): the caps came out -2 / 0 / 2 / 4 / 6 / 8 - the
    # reviewer's searches got no try and the old planner searches took all 8 (the fix-up review 2026-11-11)
    six = ["Abilene downtown aerial redo", "Abilene historic downtown street", "Abilene Texas historic downtown",
           "Abilene Texas old buildings footage", "Abilene small town main street", "Abilene historic downtown b-roll"]
    sg6 = sg_shots()
    sg6[3]["queries"] = list(six)
    project("e2e_sg6", SGW, sg6, "Stargate Abilene", any_license=True, topic=True)
    hits6 = {q: [H(f"q{k}v{j}xxxxxxx", f"Abilene downtown film {k}{j}", "Some channel", 400) for j in range(2)] for k, q in enumerate(six)}
    e6r, l6r, _ = run_shot("e2e_sg6", 4, hits=hits6, refuse={h["id"]: "face" for hs in hits6.values() for h in hs}, score={})
    per6 = [sum(1 for v, _ in CFG["tries"] if v.startswith(f"q{k}v")) for k in range(6)]
    exp6 = [F.QUERY_RESERVE] * min(6, F.MAX_TRIES // F.QUERY_RESERVE)
    exp6 += [0] * (6 - len(exp6))
    check(f"a redo's 6 searches: each of the first ones gets its own {F.QUERY_RESERVE} tries, in the reviewer's order ({per6}; "
          f"the caps were -2 / 0 / 2 ...: 0 tries for the first two)", lambda: per6 == exp6
          and [v for v, _ in CFG["tries"]][:1] == ["q0v0xxxxxxx"] and not any("is used (0/" in x for x in l6r))
    # 8: the picture check passes a clip on must_show + the first 2 searches (gate.wanted), never on the must_show alone - the
    #    fix-up review 2026-11-11 measured that on the delivered Learjet video: 17 of its 84 used search clips fell under
    #    MIN_MATCH (4 the line check had passed: 'Airplane Cruising ... over the Gulf of Mexico' 0.667 -> 0.0037 on 'Gulf Mexico'),
    #    and the 3D render this check was written for (0.41 -> 0.0017) scores what a passed shock-wave clip does (0.4433 ->
    #    0.0017): no threshold on the must_show score tells them apart - the line check does
    sg8 = sg_shots()
    sg8[7]["kind"] = "video"
    sg8[7]["queries"] = ["Nvidia GB200 rack data center", "Nvidia data center rack"]
    project("e2e_sg8", SGW, sg8, "Stargate Abilene", any_license=True)
    render = lambda vid, ts: max([0.41 if "nvidia gb200 rack data center" in t else 0.0017 for t in ts] or [0.0])
    e8, l8, _ = run_shot("e2e_sg8", 8, hits={"Nvidia GB200 rack data center": [H("F6trWXZiZHg", "NVIDIA GPU servers - DGX, HGX, "
                                                                                "EGX, MGX - all you need to know", "Scan Business", 295)]},
                         refuse={}, score=render)
    check("the picture check passes a clip on the shot's must_show + its first 2 searches: 0.41 on 'Nvidia GB200 rack data "
          "center' takes it though 'Racks of Nvidia chips inside a Stargate building' alone gives 0.0017 (the must_show alone "
          "refused 17 of the Learjet video's 84 used clips)", lambda: (e8 or {}).get("id") == "F6trWXZiZHg"
          and not (e8 or {}).get("weak_match") and (e8 or {}).get("match") == 0.41)
    # 8b: the closest refused clip stands in only when its search names the line's own thing (a real run's Corpus Christi)
    sg2 = sg_shots()
    sg2[1]["queries"] = ["small Texas city drone footage"]
    project("e2e_sg2", SGW, sg2, "Stargate Abilene", any_license=True, topic=True)
    # (a title that names no town: the gazetteer's towns refuse "Aerial Corpus Christi ..." by its name before any try since round
    # 2 - tools/place_towns_selftest.py - and this check is about the refused clip's stand-in, not the place test)
    cc_hit = [H("axmABEIHrMY", "Aerial view of a small coastal city in Texas // Drone", "Some drone channel", 500)]
    e2c, l2c, _ = run_shot("e2e_sg2", 2, hits={"small Texas city drone footage": cc_hit}, refuse={}, score=lambda vid, ts: 0.003)
    check("'This is Abilene, a city ...': a refused clip (0.003) from the generic 'small Texas city drone footage' (one word said "
          "over the line: 'city') no longer stands in", lambda: (e2c or {}).get("id") != "axmABEIHrMY"
          and any("names nothing said over this line" in x for x in l2c))
    sg2[1]["queries"] = ["Abilene Texas downtown aerial"]
    project("e2e_sg2", SGW, sg2, "Stargate Abilene", any_license=True, topic=True)
    e2d, l2d, _ = run_shot("e2e_sg2", 2, hits={"Abilene Texas downtown aerial": [H("K75_quv5Gjk", "Downtown Abilene After Rain | "
                                                                                   "Cinematic Drone Flight", "Red Dirt Drones", 273)]},
                           refuse={}, score=lambda vid, ts: 0.003)
    if os.environ.get("SELFTEST_DEBUG"):
        print("\n".join(l2d[-20:]))
    check("...one from a search that names the line's own place ('Abilene ...') still does, flagged as before",
          lambda: (e2d or {}).get("id") == "K75_quv5Gjk" and (e2d or {}).get("weak_match"))
    # footage round 3, gap 2(a): the closest refused clip's TITLE must name the line's place - its picture was refused, its search
    # ('Abilene Texas downtown aerial') names Abilene, but "Historic Old West Town in Texas 4K" passes the title place rule (Texas
    # is said) and may show any Texas town (Old Abilene Town in Kansas was titled "Texas")
    e2w, l2w, _ = run_shot("e2e_sg2", 2, hits={"Abilene Texas downtown aerial": [H("oldwestAAAA", "Historic Old West Town in Texas 4K",
                                                                                   "Some drone channel", 300)]},
                           refuse={}, score=lambda vid, ts: 0.003)
    check("gap 2(a): 'Historic Old West Town in Texas 4K' (0.003) from the Abilene search is downloaded but never the closest clip "
          "for 'This is Abilene': its title names no Abilene",
          lambda: "oldwestAAAA" in [v for v, _ in CFG["tries"]] and (e2w or {}).get("id") != "oldwestAAAA"
          and any("does not name" in x and "cannot vouch for the place" in x for x in l2w))
    # (the round 3 review: the place test BEFORE the closest-clip slot - a later clip matching better (0.004) whose title names no
    # Abilene evicted 'Downtown Abilene After Rain' (0.003) and the shot ended with no clip)
    e2v, l2v, _ = run_shot("e2e_sg2", 2, hits={"Abilene Texas downtown aerial": [
        H("K75_quv5Gjk", "Downtown Abilene After Rain | Cinematic Drone Flight", "Red Dirt Drones", 273),
        H("oldwestAAAA", "Historic Old West Town in Texas 4K", "Some drone channel", 300)]},
        refuse={}, score=lambda vid, ts: 0.004 if vid == "oldwestAAAA" else 0.003)
    check("gap 2(a): a later, better-matching refused clip that cannot vouch for the place (0.004 'Historic Old West Town in Texas "
          "4K') never takes the closest-clip slot from the place-named one: 'Downtown Abilene After Rain' (0.003) is used",
          lambda: {v for v, _ in CFG["tries"]} == {"K75_quv5Gjk", "oldwestAAAA"} and (e2v or {}).get("id") == "K75_quv5Gjk"
          and (e2v or {}).get("weak_match") and any("never the closest clip" in x for x in l2v))
    # (the round 3 review: only the line's OWN places vouch - never the video's setting (Abilene: every Stargate line's place) - and
    # a state's direction part is a local place: lines naming no town, or only West Texas, kept their right closest clips before)
    sg1a = sg_shots()
    sg1a[7]["kind"] = "video"
    sg1a[7]["queries"] = ["Nvidia GB200 rack data center"]
    sg1a[0]["queries"] = ["West Texas ranch land drone"]
    project("e2e_sg1a", SGW, sg1a, "Stargate Abilene", any_license=True, topic=True)
    e8a, l8a, cx8a = run_shot("e2e_sg1a", 8, hits={"Nvidia GB200 rack data center": [H("nvAAAAAAAAA", "NVIDIA GPU servers - DGX, HGX, "
                                                                                     "EGX, MGX - all you need to know", "Scan Business", 295)]},
                              refuse={}, score=lambda vid, ts: 0.003)
    e1a, l1a, _ = run_shot("e2e_sg1a", 1, hits={"West Texas ranch land drone": [H("wtxAAAAAAAA", "West Texas Ranch Land Drone 4K",
                                                                                  "Some drone channel", 300)]},
                           refuse={}, score=lambda vid, ts: 0.003)
    check("gap 2(a): Stargate shot 8 (Nvidia chips: no place of its own, the setting Abilene) still uses its 0.003 'NVIDIA GPU "
          "servers ...' closest clip; shot 1 (Fort Worth / West Texas) its 0.003 'West Texas Ranch Land Drone 4K'",
          lambda: "abilene" in cx8a.setting and (e8a or {}).get("id") == "nvAAAAAAAAA" and (e8a or {}).get("weak_match")
          and (e1a or {}).get("id") == "wtxAAAAAAAA" and (e1a or {}).get("weak_match"))
    # gap 2(c): the namesake on the DESCRIPTION - the search's free snippet (before any try) and the video's own description after
    # the download (a title can say Texas over Abilene, Kansas)
    snip = [dict(H("ksnipAAAAAA", "Historic Downtown Abilene 4K", "Old West Films", 300),
                 description="Old Abilene Town, Kansas - a walk through the old west, home of Wild Bill Hickok"),
            dict(H("K75_quv5Gjk", "Downtown Abilene After Rain | Cinematic Drone Flight", "Red Dirt Drones", 273), description="")]
    e2s, l2s, _ = run_shot("e2e_sg2", 2, hits={"Abilene Texas downtown aerial": snip}, refuse={}, score=lambda vid, ts: 0.9)
    check("gap 2(c): a hit whose search snippet says 'Old Abilene Town, Kansas' is dropped before any try ('another place "
          "(description)' in the search line, its own key) - the next one is taken",
          lambda: "ksnipAAAAAA" not in [v for v, _ in CFG["tries"]] and (e2s or {}).get("id") == "K75_quv5Gjk"
          and any("1 another place (description)" in x for x in l2s))
    dl2 = [H("kdescAAAAAA", "Downtown Abilene Drone 4K", "Some drone channel", 300),
           H("K75_quv5Gjk", "Downtown Abilene After Rain | Cinematic Drone Flight", "Red Dirt Drones", 273)]
    e2n, l2n, _ = run_shot("e2e_sg2", 2, hits={"Abilene Texas downtown aerial": dl2}, refuse={},
                           score=lambda vid, ts: 0.004 if vid == "kdescAAAAAA" else 0.003,
                           desc={"kdescAAAAAA": "Filmed in Abilene, Kansas - the old cow town on the Smoky Hill River."})
    rows2n = [json.loads(x) for x in open(os.path.join("projects", "e2e_sg2", "rejected.jsonl"), encoding="utf-8")] \
        if os.path.exists(os.path.join("projects", "e2e_sg2", "rejected.jsonl")) else []
    check("gap 2(c): a download whose own description names Abilene, Kansas goes to the next video at once (tried once, never the "
          "closest clip though it matched best: 0.004 > 0.003), logged as 'another place (description)'",
          lambda: [v for v, _ in CFG["tries"]].count("kdescAAAAAA") == 1 and (e2n or {}).get("id") == "K75_quv5Gjk"
          and any("another place (description)" in x and "next video" in x for x in l2n)
          and any(r.get("source", "").startswith("kdescAAAAAA@") and "(description)" in r.get("reason", "") for r in rows2n))
    # gap 2(c): the refused video is skipped for THIS shot only (desc_bad), never through _NOHD, and the search memory keeps the
    # snippet (the round 3 review: one search above - each of these held with its line deleted)
    check("gap 2(c): the description verdict never reaches _NOHD (another shot may be about that very place)",
          lambda: "kdescAAAAAA" not in F._NOHD)
    sgx = sg_shots()
    sgx[1]["queries"] = ["Abilene Texas downtown aerial", "Abilene downtown drone footage"]
    project("e2e_sgx", SGW, sgx, "Stargate Abilene", any_license=True, topic=True)
    exn, lxn, _ = run_shot("e2e_sgx", 2, hits={"Abilene Texas downtown aerial": [H("kdescAAAAAA", "Downtown Abilene Drone 4K",
                                                                                   "Some drone channel", 300)],
                                              "Abilene downtown drone footage": dl2}, refuse={},
                           score=lambda vid, ts: 0.9 if vid == "K75_quv5Gjk" else 0.004,
                           desc={"kdescAAAAAA": "Filmed in Abilene, Kansas - the old cow town on the Smoky Hill River."})
    check("gap 2(c): the shot's 2nd search never downloads the refused video again (desc_bad)",
          lambda: [v for v, _ in CFG["tries"]].count("kdescAAAAAA") == 1 and (exn or {}).get("id") == "K75_quv5Gjk")
    fk = F._Found(True, "x")
    fk.put(("q", True), [{"id": "a", "title": "t", "description": "Old Abilene Town, Kansas"}])
    check("gap 2(c): the run's search memory keeps a hit's description snippet (_Found.KEEP)",
          lambda: (fk.get(("q", True)) or [{}])[0].get("description") == "Old Abilene Town, Kansas")
    # footage round 3, gap 12 (the C2 shark case): the line's species - another species / an unsaid "X vs Y" refused before any try,
    # a title naming the line's species without 'shark' kept by the subject filter - on both planner paths
    SHW = W("Off the coast of South Africa, the ocean explodes. When a great white breaches, it strikes a Cape fur seal from below. "
            "Around the Galapagos Islands, scalloped hammerheads gather in schools of hundreds. The tiger shark, with its striped "
            "back, eats almost anything.")
    # (no must_show says "great white shark", nor the voice-over: on the Gemini path plan "subject_full" is then the only place the
    # head word comes from - the round 3 review: with the must_shows' phrase this check passed with that read deleted)
    shk = [{"id": 1, "start": 0.0, "kind": "video", "must_show": "Great white breaching off South Africa",
            "queries": ["great white shark breaching South Africa"]},
           {"id": 2, "start": at(SHW, "When a great"), "kind": "video", "must_show": "Great white breaching to catch a seal",
            "queries": ["great white shark breaching South Africa"]},
           {"id": 3, "start": at(SHW, "Around the Galapagos"), "kind": "video", "must_show": "a hammerhead school",
            "queries": ["hammerhead shark school Galapagos"]},
           {"id": 4, "start": at(SHW, "The tiger shark,"), "kind": "video", "must_show": "Tiger shark with a striped back",
            "queries": ["tiger shark swimming"]}]
    q2s = [H("tigerAAAAAA", "Tiger Shark Attack Caught on Camera"), H("tigerBBBBBB", "Tiger Shark Breaching in South Africa"),
           H("megaCCCCCCC", "Megalodon vs Great White Shark"), H("breachDDDDD", "Massive Great White Breach | Seal Island")]
    for slug, subj, extra in (("e2e_sp", "Great White Shark", {}), ("e2e_spg", "Great White", {"subject_full": "Great White Shark"})):
        project(slug, SHW, [dict(s) for s in shk], subj, any_license=True, **extra)
        es, ls, _ = run_shot(slug, 2, hits={"great white shark breaching South Africa": q2s}, refuse={}, score=lambda vid, ts: 0.9)
        rows = [json.loads(x) for x in open(os.path.join("projects", slug, "rejected.jsonl"), encoding="utf-8")] \
            if os.path.exists(os.path.join("projects", slug, "rejected.jsonl")) else []
        check(f"gap 12, subject '{subj}': the great-white breach line tries only 'Massive Great White Breach | Seal Island' - 'Tiger "
              f"Shark Attack' is off-topic ('shark' alone), 'Tiger Shark Breaching in South Africa' and 'Megalodon vs Great White "
              f"Shark' another species (megalodon: SPECIES_UNFILMED, the round 3 review) - dropped before any try, logged",
              lambda es=es, ls=ls, rows=rows: [v for v, _ in CFG["tries"]] == ["breachDDDDD"] and (es or {}).get("id") == "breachDDDDD"
              and any("1 off-topic title" in x and "2 another species" in x for x in ls)
              and {r["source"] for r in rows if r["reason"].startswith(("another species", "another animal"))}
              == {"Tiger Shark Breaching in South Africa", "Megalodon vs Great White Shark"})
        if subj != "Great White Shark":                         # (the cut subject's word is 'great': no subject filter on a
            continue                                            # hammerhead search - nothing to show there)
        # (a title naming no capitalised word said over the line: 'Galapagos' would pass the filter as one of the shot's names)
        eh, lh, _ = run_shot(slug, 3, hits={"hammerhead shark school Galapagos": [H("hammerEEEEE", "Scalloped Hammerheads Schooling 4K")]},
                             refuse={}, score=lambda vid, ts: 0.9)
        check(f"gap 12, subject '{subj}': 'Scalloped Hammerheads Schooling 4K' (no 'shark' in it) passes the subject filter on the "
              f"line 'scalloped hammerheads gather' (must_show 'a hammerhead school') and is taken (it was dropped: no 'shark' in "
              f"title)", lambda eh=eh, lh=lh: (eh or {}).get("id") == "hammerEEEEE" and not any("in title" in x for x in lh))
    # (the same Gemini plan WITHOUT "subject_full": no head word anywhere - the rule is off; the read is what turns it on)
    project("e2e_spn", SHW, [dict(s) for s in shk], "Great White", any_license=True)
    _, _, cxn = run_shot("e2e_spn", 2, hits={}, refuse={}, score=lambda vid, ts: 0.9)
    check("gap 12: the Gemini planner's 'Great White' without plan subject_full on these words: no head, no species (so the 2 checks "
          "above stand on subject_full)", lambda: cxn.sp_head == "" and cxn.vspecies == {})
    # footage round 3, gap 32 (the C2 shark case: "megalodon" found namesakes, games and today's sharks): a line no camera filmed,
    # as plan_gemini.plan_nofilm marks it - only its fossil / reconstruction searches run, never the closest refused clip
    nfp = [{"id": 1, "start": 0.0, "kind": "video", "must_show": "Great white breaching off South Africa",
            "queries": ["great white shark breaching South Africa"]},
           {"id": 2, "start": at(NFW, "Twenty million years"), "kind": "video", "must_show": "The giant megalodon in a prehistoric sea",
            "queries": ["megalodon shark swimming", "Megalodon fossil", "megalodon tooth fossil museum"],
            "nofilm": "an extinct animal (megalodon)", "nofilm_name": "megalodon", "ai": True},
           {"id": 3, "start": at(NFW, "Its teeth were"), "kind": "video", "must_show": "x y", "queries": ["x"]}]
    project("e2e_nf", NFW, nfp, "Great White Shark", any_license=True)
    enf, lnf6, _ = run_shot("e2e_nf", 2, hits={"megalodon shark swimming": [H("megagameAAA", "Megalodon in Hungry Shark World")],
                                                "Megalodon fossil": [H("fossilBBBBB", "Megalodon tooth fossil hunt")],
                                                "megalodon tooth fossil museum": [H("fossilCCCCC", "Megalodon jaw at the museum")]},
                            refuse={}, score=lambda vid, ts: 0.006)
    check(f"gap 32: an extinct animal's line searches only its fossil / reconstruction searches - 'megalodon shark swimming' is "
          f"skipped and said, the game upload never tried ({CFG['searched']}, {sorted({v for v, _ in CFG['tries']})})",
          lambda: CFG["searched"] and set(CFG["searched"]) == {"Megalodon fossil", "megalodon tooth fossil museum"}
          and not any(v == "megagameAAA" for v, _ in CFG["tries"]) and {v for v, _ in CFG["tries"]} == {"fossilBBBBB", "fossilCCCCC"}
          and any("'megalodon shark swimming' skipped" in x for x in lnf6))
    check("...its clips the picture check refused (match 0.006) never stand in as 'the closest clip': no clip, said why (it went "
          "in, 'flagged for the line check')",
          lambda: (enf or {}).get("platform") == "none" and not any("using the closest clip" in x for x in lnf6)
          and any("is not used - no film of this line exists" in x for x in lnf6))
    # ...and a title naming the extinct animal passes the subject filter without the subject's word (a place video's ichthyosaur
    # line: "no 'jurassic' in title" dropped the fossil dig, then a game's ichthyosaur was the next search's)
    JCW = W("The cliffs of Dorset glow at sunset. Two hundred million years ago, ichthyosaurs hunted in a warm sea here. Today "
            "walkers comb the beach for their bones.")
    jcs = [{"id": 1, "start": 0.0, "kind": "video", "must_show": "Dorset cliffs at sunset", "queries": ["Dorset cliffs sunset"]},
           {"id": 2, "start": at(JCW, "Two hundred million"), "kind": "video", "must_show": "An ichthyosaur in a warm sea",
            "queries": ["Jurassic Coast ichthyosaur fossil", "ichthyosaur swimming ocean"],
            "nofilm": "an extinct animal (ichthyosaur)", "nofilm_name": "ichthyosaur", "ai": True},
           {"id": 3, "start": at(JCW, "Today walkers comb"), "kind": "video", "must_show": "x y", "queries": ["x"]}]
    project("e2e_nfj", JCW, jcs, "Jurassic Coast", any_license=True)
    enj, lnj, _ = run_shot("e2e_nfj", 2, hits={"Jurassic Coast ichthyosaur fossil": [H("ichfossil01", "Ichthyosaur skeleton fossil dig 4K")],
                                               "ichthyosaur swimming ocean": [H("ichgame0001", "Ichthyosaur Swimming Animation")]},
                           refuse={}, score=lambda vid, ts: 0.9)
    check(f"gap 32: 'Ichthyosaur skeleton fossil dig 4K' (no 'jurassic' in it) passes the subject filter on the ichthyosaur line and is "
          f"taken - the living search never runs ({(enj or {}).get('id')}, {CFG['searched']})",
          lambda: (enj or {}).get("id") == "ichfossil01" and CFG["searched"] == ["Jurassic Coast ichthyosaur fossil"]
          and not any("no 'jurassic' in title" in x for x in lnj))
    # ...a deep-time line alone (no extinct animal) keeps the closest clip: "Six million years ago, the Colorado River began cutting
    # the Grand Canyon" is the canyon filmed today (the code review of batches 7+8: every deep-time line lost it)
    GCW = W("The Grand Canyon is a mile deep. Six million years ago, the Colorado River began cutting the Grand Canyon. Today "
            "rafters run its rapids.")
    gcs = [{"id": 1, "start": 0.0, "kind": "video", "must_show": "x y", "queries": ["x"]},
           {"id": 2, "start": at(GCW, "Six million years"), "kind": "video", "must_show": "The Colorado River in the Grand Canyon",
            "queries": ["Grand Canyon Colorado River aerial"], "nofilm": "deep time (six million years ago)", "ai": True},
           {"id": 3, "start": at(GCW, "Today rafters run"), "kind": "video", "must_show": "x y", "queries": ["x"]}]
    project("e2e_gc", GCW, gcs, "Grand Canyon", any_license=True)
    egc, lgc, _ = run_shot("e2e_gc", 2, refuse={}, score=lambda vid, ts: 0.006,
                           hits={"Grand Canyon Colorado River aerial": [H("gcriver0001", "Grand Canyon Colorado River aerial 4K")]})
    check(f"...a deep-time line alone keeps its searches and the closest clip ('Six million years ago, the Colorado River began "
          f"cutting the Grand Canyon': {(egc or {}).get('id')})",
          lambda: (egc or {}).get("id") == "gcriver0001" and any("using the closest clip" in x for x in lgc)
          and not any("no film of this line exists" in x for x in lgc))
    # ...and the subject pool holds the LIVING subject: an extinct animal's image shot asks it before the Commons fossil search -
    # only a photo that names the animal (a great white at 0.05 was the megalodon line's picture); the empty / weak fallback too
    nfi = [dict(nfp[0]), {**nfp[1], "kind": "image"}, dict(nfp[2])]
    project("e2e_nfp", NFW, nfi, "Great White Shark", any_license=True)
    os.makedirs(os.path.join("projects", "e2e_nfp", "pool_photos"), exist_ok=True)
    from PIL import Image as _Im
    for slug_ in ("e2e_nfp", "e2e_nf"):
        os.makedirs(os.path.join("projects", slug_, "pool_photos"), exist_ok=True)
        _Im.new("RGB", (64, 48), (40, 80, 120)).save(os.path.join("projects", slug_, "pool_photos", "gw1.jpg"))
    gw_photos = [{"file": "gw1.jpg", "title": "File:Great white shark South Africa.jpg", "desc": "Carcharodon carcharias", "url": "u6"}]
    real_pool_score, real_pool_setup, real_wiki = SP.Pool.score, F._pool_setup, F.wiki_image
    WK = []

    def wiki_fossil(q, dest, subject=None, line="", refuse=None):
        WK.append((q, line))
        _Im.new("RGB", (64, 48), (150, 140, 120)).save(dest)
        return {"title": "File:Megalodon tooth fossil.jpg", "url": "https://commons.example/meg_tooth.jpg", "license": "CC BY-SA 4.0",
                "author": "A. Collector"}

    def pool_setup_gw(cx):
        real_pool_setup(cx)
        cx.pool = SP.Pool(cx.slug, gw_photos)
    SP.Pool.score = lambda self, texts: {"gw1.jpg": 0.05}
    F._pool_setup, F.wiki_image = pool_setup_gw, wiki_fossil
    try:
        enp, lnp, _ = run_shot("e2e_nfp", 2, hits={}, refuse={}, score={})
        F.wiki_image = lambda q, dest, subject=None, line="", refuse=None: None
        enpv, lnpv, _ = run_shot("e2e_nf", 2, hits={"Megalodon fossil": [H("fossilBBBBB", "Megalodon tooth fossil hunt")]},
                                 refuse={}, score=lambda vid, ts: 0.006)
    finally:
        SP.Pool.score, F._pool_setup, F.wiki_image = real_pool_score, real_pool_setup, real_wiki
    check(f"gap 32: an extinct animal's image shot never takes the pool's great white photo (match 0.05) - the Commons fossil "
          f"photo ({(enp or {}).get('title')}), its line marked as about drawings ({[q for q, l_ in WK if l_.endswith(F.NOFILM_PIC)][:1]})",
          lambda: (enp or {}).get("title") == "File:Megalodon tooth fossil.jpg" and not (enp or {}).get("pool")
          and WK and all(l_.endswith(F.NOFILM_PIC) for _, l_ in WK))
    check(f"...and a video shot whose fossil clips the picture check refused ends with no pool photo either (the weak-clip "
          f"fallback: {(enpv or {}).get('pool') or (enpv or {}).get('platform')})",
          lambda: not (enpv or {}).get("pool") and (enpv or {}).get("platform") == "none")
    ed = [{"id": 9, "start": at(EDW, "Dickinsonia was a"), "kind": "video", "must_show": "Dickinsonia, the ribbed oval Ediacaran fossil",
           "queries": ["Dickinsonia fossil ribbed segments", "microbial mat underwater footage"]},
          {"id": 10, "start": next(w["s"] for w in EDW if w["w"] == "that" and w["s"] > at(EDW, "Dickinsonia was a")),
           "kind": "video", "must_show": "Dickinsonia, the ribbed oval Ediacaran fossil", "ms_parent": True,
           "queries": ["microbial mat underwater footage", "Dickinsonia fossil ribbed segments"]},
          {"id": 11, "start": at(EDW, "In 2018, researchers"), "kind": "video", "must_show": "x y", "queries": ["x"]}]
    project("e2e_ed", EDW, ed, "Ediacaran biota", any_license=True, topic=True)
    mats = lambda vid, ts: max([0.75 if "microbial mat" in t else 0.0 for t in ts] or [0.0])
    e10p, _, _ = run_shot("e2e_ed", 10, hits={"microbial mat underwater footage": [H("nS_1FnPtwJk", "Lau Basin - SRoF 2012 - Q322 "
                                                                                     "Microbial mats", "NOAAPMEL", 400)]},
                          refuse={}, score=mats)
    check("a split piece with its parent's must_show (ms_parent) keeps the old wording: the microbial-mat clip still passes",
          lambda: (e10p or {}).get("id") == "nS_1FnPtwJk")
    # 9: the pool on a topic explainer's member line
    pool_dir = os.path.join("projects", "e2e_ed", "pool_photos")
    os.makedirs(pool_dir, exist_ok=True)
    from PIL import Image
    for f in ("p01.jpg", "p02.jpg"):
        Image.new("RGB", (64, 48), (90, 90, 90)).save(os.path.join(pool_dir, f))
    photos = [{"file": "p01.jpg", "title": "File:DickinsoniaCostata.jpg", "desc": "Dickinsonia costata fossil", "url": "u1"},
              {"file": "p02.jpg", "title": "File:Charnia Spun.jpg", "desc": "Charnia", "url": "u2"}]
    SP.Pool.score = lambda self, texts: {"p01.jpg": 0.99, "p02.jpg": 0.995}
    real_setup = F._pool_setup

    def pool_setup(cx):
        real_setup(cx)
        cx.pool = SP.Pool(cx.slug, photos)
    F._pool_setup = pool_setup
    e9, l9, _ = run_shot("e2e_ed", 9, hits={}, refuse={}, score={})
    F._pool_setup = real_setup
    check("'Dickinsonia was a flat oval ...' (a line that does not say 'Ediacaran'): the pool photo that names Dickinsonia (was "
          "NOTHING FOUND - and never the Charnia photo that scores higher)", lambda: (e9 or {}).get("pool") == "p01.jpg")
    # footage round 3, gap 5: the pool picked by the title over a weak picture - a photo eligible only because its title / description
    # names the line's thing still needs a picture that clearly shows the line (fetch.POOL_NAMED); the review refused Ediacaran shot
    # 11's Cyclomedusa disc at 0.056
    SP.Pool.score = lambda self, texts: {"p01.jpg": 0.056, "p02.jpg": 0.995}
    F._pool_setup = pool_setup
    e9w, l9w, _ = run_shot("e2e_ed", 9, hits={}, refuse={}, score={})
    F._pool_setup = real_setup
    check(f"gap 5: the same line when the Dickinsonia photo's picture matches it weakly (0.056): not taken for its title alone - no "
          f"pool photo (the picture check's bar for such a photo: POOL_NAMED {getattr(F, 'POOL_NAMED', '-')})",
          lambda: not (e9w or {}).get("pool") and F.POOL_NAMED >= F.POOL_SURE)
    # ...and the line's own PLACE words never make a photo eligible: Ediacaran shot 11 ("a Dickinsonia fossil from the cliffs of the
    # White Sea in Russia") made a Cyclomedusa disc described '... White Sea, Russia' eligible (the eligibility words were
    # ['dickinsonia', 'white', 'russia']) - with the Dickinsonia photo on shot 9, MIN_GAP shots away, it took the disc
    ed11 = [dict(ed[0]), dict(ed[1]),
            {"id": 11, "start": at(EDW, "In 2018, researchers"), "kind": "video",
             "must_show": "Dickinsonia fossil from the White Sea cliffs, Russia",
             "queries": ["Dickinsonia fossil White Sea Russia", "White Sea cliffs Russia"]},
            {"id": 12, "start": at(EDW, "On the coast"), "kind": "video", "must_show": "x y", "queries": ["x"]}]
    project("e2e_ed11", EDW, ed11, "Ediacaran biota", any_license=True, topic=True)
    os.makedirs(os.path.join("projects", "e2e_ed11", "pool_photos"), exist_ok=True)
    for f in ("p01.jpg", "p03.jpg"):
        Image.new("RGB", (64, 48), (90, 90, 90)).save(os.path.join("projects", "e2e_ed11", "pool_photos", f))
    photos11 = [photos[0], {"file": "p03.jpg", "title": "File:Cyclomedusa.jpg", "desc": "Ediacaran disc fossil, White Sea, Russia",
                            "url": "u3"}]
    SP.Pool.score = lambda self, texts: {"p01.jpg": 0.99, "p03.jpg": 0.9}

    def pool_setup11(cx):
        real_setup(cx)
        cx.pool = SP.Pool(cx.slug, photos11)
        cx.pool.claim(0, "p01.jpg")                              # (shot 9 shows it: MIN_GAP keeps it off shot 11)
    F._pool_setup = pool_setup11
    e11, l11, cx11 = run_shot("e2e_ed11", 11, hits={}, refuse={}, score={})
    F._pool_setup = real_setup
    check(f"...a Cyclomedusa photo described 'Ediacaran disc fossil, White Sea, Russia' is never eligible on the Dickinsonia line "
          f"through the line's places (White Sea, Russia) - only a photo naming Dickinsonia is ({(e11 or {}).get('pool')})",
          lambda: (e11 or {}).get("pool") != "p03.jpg" and "white sea" in {p.lower() for p in F._line_places(cx11, ed11[2])})
    # ...but a line that names ONLY places keeps them (the fix-up review 2026-11-12: the place filter left no name at all - "On the
    # coast of Newfoundland, at Mistaken Point" lost its own Mistaken Point photo at 0.9; a topic whose members ARE places, "Lake
    # Superior" of the Great Lakes, the same) - still at POOL_NAMED
    ed12 = [dict(ed[0]), dict(ed11[2]),
            {"id": 12, "start": at(EDW, "On the coast"), "kind": "video",
             "must_show": "fossil fronds on the rock at Mistaken Point, Newfoundland", "queries": ["Mistaken Point fossils Newfoundland"]},
            {"id": 13, "start": at(EDW, "They were among"), "kind": "video", "must_show": "x y", "queries": ["x"]}]
    project("e2e_ed12", EDW, ed12, "Ediacaran biota", any_license=True, topic=True)
    GLW = W("The Great Lakes hold a fifth of the fresh water on the planet. The biggest is Lake Superior, deep and cold. Its "
            "waves can top nine metres in a storm.")
    gl = [{"id": 1, "start": 0.0, "kind": "video", "must_show": "the five lakes from space", "queries": ["satellite view lakes"]},
          {"id": 2, "start": at(GLW, "The biggest is"), "kind": "video", "must_show": "Lake Superior shoreline, deep and cold",
           "queries": ["Lake Superior shoreline"]},
          {"id": 3, "start": at(GLW, "Its waves can"), "kind": "video", "must_show": "x y", "queries": ["x"]}]
    project("e2e_gl", GLW, gl, "Great Lakes", any_license=True, topic=True)
    for slug, f in (("e2e_ed12", "p04.jpg"), ("e2e_gl", "p05.jpg")):
        os.makedirs(os.path.join("projects", slug, "pool_photos"), exist_ok=True)
        Image.new("RGB", (64, 48), (90, 90, 90)).save(os.path.join("projects", slug, "pool_photos", f))
    placep = {"e2e_ed12": [{"file": "p04.jpg", "title": "File:Mistaken Point fossils.jpg",
                            "desc": "Ediacaran fronds, Mistaken Point Ecological Reserve, Newfoundland", "url": "u4"}],
              "e2e_gl": [{"file": "p05.jpg", "title": "File:Lake Superior shoreline at Marquette.jpg",
                          "desc": "Lake Superior shoreline near Marquette, Michigan", "url": "u5"}]}
    SP.Pool.score = lambda self, texts: {"p04.jpg": 0.9, "p05.jpg": 0.9}

    def pool_setup_pl(cx):
        real_setup(cx)
        cx.pool = SP.Pool(cx.slug, placep[cx.slug])
    F._pool_setup = pool_setup_pl
    try:
        e12, _, cx12 = run_shot("e2e_ed12", 12, hits={}, refuse={}, score={})
        eg2, _, cxg2 = run_shot("e2e_gl", 2, hits={}, refuse={}, score={})
    finally:
        F._pool_setup = real_setup
    check(f"...a line that names only places keeps them: 'at Mistaken Point, Newfoundland' gets its 'Mistaken Point fossils' photo "
          f"({(e12 or {}).get('pool')}), 'The biggest is Lake Superior' (a member that IS a place) its Lake Superior photo "
          f"({(eg2 or {}).get('pool')})",
          lambda: (e12 or {}).get("pool") == "p04.jpg" and (eg2 or {}).get("pool") == "p05.jpg"
          and F._line_places(cx12, ed12[2]) and F._line_places(cxg2, gl[1]))

    # ============================================================ 10. the named subject's own films
    print("10. the named subject's own films first")
    check("off for a Creative-Commons-only plan (the licence rule): it says why",
          lambda: "Creative Commons" in (F._films_off("x", {"subject": "Stargate Abilene", "any_license": False, "shots": []}) or ""))
    check("off with no named subject / for a commentary video / a top list / an archive video / plan subject_films false",
          lambda: all(F._films_off("x", p) for p in (
              {"subject": "sleep habits", "any_license": True}, {"subject": "Doctor Doom", "any_license": True, "commentary": True},
              {"subject": "Arksen 85", "any_license": True, "list": [{"name": "x"}]}, {"subject": "Titanic", "any_license": True, "archive": True},
              {"subject": "Stargate Abilene", "any_license": True, "subject_films": False})))
    check("on for a named subject with every licence", lambda: F._films_off("x", {"subject": "Stargate Abilene", "any_license": True}) is None)
    runs = getattr(SP, "name_runs", lambda w: [])(SGW)           # (the old code has none: the checks below FAIL)
    hits = [("Stargate Abilene", H("-Lq8vl1xf8s", 'Visiting "Stargate," the Data Center in Abilene', "City of Granbury", 454)),
            ("Stargate Abilene", H("oyRJfRhVE1U", "Political leaders and investors tour Abilene's Stargate Project", "KTXS News", 167)),
            ("Stargate Abilene", H("GhIJs4zbH0o", "Inside OpenAI's Stargate Megafactory with Sam Altman | The Circuit", "Bloomberg Originals", 2532)),
            ("Stargate Abilene", H("5t7_4NcOV-w", "Inside America's $100 Billion STARGATE AI Data Center", "Rewired States", 1052)),
            ("Stargate Abilene", H("k0IDT38ePD8", "stargate project Abilene tx", "BCAI", 113)),
            ("Stargate Abilene", H("tJ-wM17rq64", "Stargate data center project in Abilene, TX", "Whitney Tilson", 17)),
            ("Stargate Abilene OpenAI", H("dnzxcYl4xYI", "The Texas Town at the forefront of OpenAI's Stargate Project", "OpenAI", 159)),
            ("Stargate Abilene OpenAI", H("6QoMzZ8FdTA", "Life Near OpenAI's Stargate Project", "OpenAI", 187)),
            ("Stargate Abilene OpenAI", H("ihnqxynwtYk", "OpenAI Academy Abilene: Teaching AI literacy in the home of the first Stargate "
                                          "data center", "OpenAI", 99)),
            ("Stargate Abilene OpenAI", H("rvlUd7GOCnc", "Why Is a West Texas Town Paying for OpenAI's Stargate?", "THE CONCRETE WHY", 643)),
            ("Stargate Abilene Oracle", H("WkkgqXrg-Xg", "Building the Future of AI Infrastructure with Oracle: Abilene, TX", "Oracle", 77))]
    try:
        ch = F._choose_films(hits, "Stargate Abilene", "stargate", runs)
    except Exception as e:                                       # noqa: BLE001 - (the old code has none: a FAIL, not a crash)
        ch = []
        ok(False, f"the subject films' choice ({e.__class__.__name__}: {str(e)[:80]})")
    ids = [f["id"] for f in ch]
    check("the owners' films first - OpenAI's (2 of 3: one channel's quota) and Oracle's own Abilene film - then a local news film",
          lambda: ids[:3] == ["ihnqxynwtYk", "dnzxcYl4xYI", "WkkgqXrg-Xg"] and "oyRJfRhVE1U" in ids and len(ids) <= F.FILMS_MAX)
    check("never a 42-min / 17-min / 17-s film, another channel's title naming half the subject ('Why Is a West Texas Town Paying "
          "for OpenAI's Stargate?'), a 3rd film of one channel",
          lambda: ids and not set(ids) & {"GhIJs4zbH0o", "tJ-wM17rq64", "rvlUd7GOCnc", "5t7_4NcOV-w", "6QoMzZ8FdTA"})
    check("each film says why it was taken", lambda: all(f.get("why") for f in ch) and "Oracle" in ch[2]["why"])
    # footage round 3, gap 10: a broadcaster's / its show's title on someone else's channel is a re-upload - never one of the
    # subject's films (its logo on every take); the broadcaster's own upload of it stays a candidate
    reup = ("Stargate Abilene", H("natgeoREUP1", "Stargate Abilene | National Geographic", "AI Clips", 300))
    natown = ("Stargate Abilene", H("natgeoOWN01", "Stargate Abilene | National Geographic", "National Geographic", 300))
    try:
        chr_ = [f["id"] for f in F._choose_films([reup, natown], "Stargate Abilene", "stargate", runs)]
    except Exception as e:                                       # noqa: BLE001
        chr_ = [f"error {e.__class__.__name__}"]
    check(f"a 'Stargate Abilene | National Geographic' upload of another channel ('AI Clips') is no subject film - National "
          f"Geographic's own upload is ({chr_})", lambda: "natgeoREUP1" not in chr_ and "natgeoOWN01" in chr_)
    # footage round 3, gap 11: the subject's own words pass the new title rules, as on the shots (a "Roblox" subject's films name
    # the game: GAMES refused every one of them with an empty line) - "hosted by" / "[CC]" still refuse a film it does not say
    rob = [("Roblox", H("robloxHQ001", "Inside Roblox HQ - company tour", "Roblox", 300)),
           ("Roblox", H("robloxSUE01", "Roblox sued by Texas attorney general over child safety", "KXAN News", 200)),
           ("Stargate Abilene", H("sgHOSTED001", "Stargate Abilene groundbreaking hosted by OpenAI", "OpenAI", 300)),
           ("Stargate Abilene", H("sgSUBS00001", "Stargate Abilene tornado damage [CC]", "Abilene Aerials", 300))]
    try:
        chb = [f["id"] for f in F._choose_films(rob[:2], "Roblox", "roblox", [])]
        chs = [f["id"] for f in F._choose_films(rob[2:], "Stargate Abilene", "stargate", runs)]
    except Exception as e:                                       # noqa: BLE001
        chb = chs = [f"error {e.__class__.__name__}"]
    check(f"a 'Roblox' subject's films that name the game are subject films ({chb}) - a 'hosted by' / '[CC]' title of the "
          f"Stargate subject is not ({chs})", lambda: set(chb) == {"robloxHQ001", "robloxSUE01"} and chs == [])
    # the pre-step end to end: fake search, a fake rushes download that lands real (synthetic) films, real fetch code after it
    RU.ROOT = TMP
    fslug = "e2e_films"
    fshots = sg_shots()
    for s in fshots:
        s["kind"] = "video"
    project(fslug, SGW, fshots, "Stargate Abilene", any_license=True, any_license_by="named subject")
    CFG["hits"] = {"Stargate Abilene": [h for q, h in hits if q == "Stargate Abilene"],
                   "Stargate Abilene White House": [], "Stargate Abilene OpenAI": [h for q, h in hits if q == "Stargate Abilene OpenAI"],
                   "Stargate Abilene Oracle": [h for q, h in hits if q == "Stargate Abilene Oracle"]}
    CFG["searched"].clear()
    DL = []

    def film_file(path, color, secs=30):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c={color}:size=1280x720:rate=30", "-t", str(secs),
                        "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", path], check=True)

    def fake_download(slug, specs, height=1080, audio=False):
        pool = os.path.join("projects", slug, "pool")
        os.makedirs(pool, exist_ok=True)
        reg = {}
        for spec in specs:
            vid, name = spec.split(":", 1)
            DL.append(vid)
            film_file(os.path.join(pool, name + ".mp4"), "0x336699" if "Wkk" in vid else "0x996633")
            reg[name] = {"id": vid, "title": vid, "channel": "c", "url": "u", **({"license": "Creative Commons Attribution license "
                                                                                         "(reuse allowed)"} if vid == "oyRJfRhVE1U" else {})}
        json.dump(reg, open(os.path.join(pool, "films.json"), "w"))
    real_download = RU.download
    RU.download = fake_download
    say = []
    try:
        got = F.subject_films(fslug, say=say.append)
    except Exception as e:                                       # noqa: BLE001 - (the old code has none)
        got = []
        ok(False, f"the subject films' pre-step ({e.__class__.__name__}: {str(e)[:80]})")
    check("the pre-step searches the subject and its owners named with it in the plan (White House, OpenAI, Oracle)",
          lambda: CFG["searched"][:4] == ["Stargate Abilene", "Stargate Abilene White House", "Stargate Abilene OpenAI",
                                          "Stargate Abilene Oracle"])
    check("...says why it runs and the licence (standard uploads, credited; options.license 'cc' turns it off)",
          lambda: any("every licence" in x and "options.license" in x and "credited" in x for x in say))
    check("...says each film it took and why",
          lambda: ids and sum(1 for x in say if x.startswith("[fetch] subject films: taking")) == len(ids))
    check("...downloads them with studio.rushes into pool/ and keeps the answer in pool/subject_films.json (with each film's licence)",
          lambda: DL == ids and len(got) == len(ids) and json.load(open(os.path.join("projects", fslug, "pool", F.FILMS_FILE)))["films"]
          and any((f.get("license") or "").startswith("Creative Commons") for f in got))
    CFG["searched"].clear(); DL.clear()
    check("a 2nd run (a resume, a redo) searches nothing and downloads nothing",
          lambda: len(F.subject_films(fslug, say=lambda m: None)) == len(ids) > 0 and not CFG["searched"] and not DL)
    # the takes: two takes of Oracle's film (a blue one that scores high, its 2nd take with a face), one of KTXS
    cat = os.path.join("projects", fslug, "pool", "cat")
    os.makedirs(cat, exist_ok=True)
    TK = {}

    def takes_of(slug, name, min_len=3.2):
        ts = TK.setdefault(name, [])
        if not ts:
            for a, e in ((1.0, 12.0), (14.0, 26.0)):
                th = []
                for j in range(2):
                    p = os.path.join(cat, f"t_{name}_{a}_{e}_{j}.jpg")
                    Image.new("RGB", (240, 135), (40, 80, 160)).save(p)
                    th.append(p)
                ts.append({"film": name, "a": a, "e": e, "th": th, "face": 0, "luma": 90, "dup": 0.0})
        return ts
    RU._film_takes = takes_of
    oracle = "sf_WkkgqXrg-Xg"

    def pics(key, ims, texts):                                   # gate.score_pics_cached: Oracle's 2nd take first, its 1st next
        name = key[1]
        if name == oracle:
            return [0.6, 0.7, 0.9, 0.95]
        return [0.02] * len(ims)
    G.score_pics_cached = pics
    G.score = lambda path, texts: 0.8
    faces = {"n": 0}

    def head(p):                                                 # the first take cut has a talking head
        faces["n"] += 1
        return faces["n"] == 1
    HEAD["fn"] = head
    CFG["hits"] = {}
    e5, l5, cx5 = run_shot(fslug, 5)
    check("a shot about the subject gets a take of its own films before its own search (no YouTube search made)",
          lambda: (e5 or {}).get("film") == oracle and not CFG["searched"] and (e5 or {}).get("query") == "subject films")
    check("...its best take was refused for a talking head: the next take is cut and used", lambda: (e5 or {}).get("take") == [1.0, 12.0]
          and any("talking head" in x and "the next take" in x for x in l5))
    check("...cut on this PC inside its take, a real clip", lambda: 1.0 <= e5["from"] < e5["to"] <= 12.0 and os.path.getsize(
          os.path.join("projects", fslug, e5["file"])) > 1000 and real_probe(os.path.join("projects", fslug, e5["file"]))[1] == 720)
    check("...credited: the film's YouTube id, title, channel, url and why it was taken in sources.json's entry",
          lambda: e5["id"] == "WkkgqXrg-Xg" and e5["platform"] == "youtube" and e5["url"].endswith("WkkgqXrg-Xg") and e5.get("film_why"))
    check("the same take is never used twice", lambda: cx5.claims.reserve_take("6", "WkkgqXrg-Xg", 1.0, 12.0, fshots[5]["start"]) is None
          and (e5 or {}).get("film"))
    check("...and the film never on the next shot (FILM_GAP_S)",
          lambda: cx5.claims.reserve_take("6", "WkkgqXrg-Xg", 14.0, 26.0, fshots[4]["start"] + 3.0) is None)
    check("...while another take of it can go to a shot further on",
          lambda: cx5.claims.reserve_take("9", "WkkgqXrg-Xg", 14.0, 26.0, fshots[4]["start"] + 30.0) is not None)
    HEAD["fn"] = lambda p: False
    # footage round 3, gap 32 + critic C2-32(i): an extinct animal's line (plan "nofilm_name") never takes a take of the subject's
    # films - on the C2 shark sample that was a living great white for the megalodon line, and an EMPTY redo shot took any line's
    # take. A deep-time line alone does: it is often about something filmed today (the Ediacaran biota's fossil films, the Dorset
    # cliffs - the code review of batches 7+8: every deep-time line lost them)
    fpn = os.path.join("projects", fslug, "plan.json")
    pn0 = open(fpn, encoding="utf-8").read()

    def run_marked(**mark):
        pln = json.loads(pn0)
        for s in pln["shots"]:
            if s["id"] == 5:
                s.update(mark)
        json.dump(pln, open(fpn, "w", encoding="utf-8"))
        try:
            return run_shot(fslug, 5)
        finally:
            open(fpn, "w", encoding="utf-8").write(pn0)
    e5n, l5n, _ = run_marked(nofilm="an extinct animal (megalodon)", nofilm_name="megalodon")
    check("gap 32: the same shot marked as an extinct animal's line gets no take of the subject's films (it got Oracle's above)",
          lambda: (e5 or {}).get("film") and not (e5n or {}).get("film")
          and not any(x.startswith("[fetch] shot 5") and "subject film" in x for x in l5n))
    e5d, _, _ = run_marked(nofilm="deep time (twenty million years ago)")
    check(f"...a deep-time line alone still gets its take of the subject's films ({(e5d or {}).get('film')})",
          lambda: (e5d or {}).get("film") == (e5 or {}).get("film"))
    e1f, _, _ = run_shot(fslug, 1, hits={"West Texas ranch land drone": q1}, refuse={})
    check("a shot NOT about the subject (the ranch land line) searches as before - no subject film", lambda: not (e1f or {}).get("film"))
    # a film YouTube gave this PC in SD only gives no take (member report 2026-11-10, the end-to-end run: City of Granbury's
    # Stargate film came down at 360p and its takes were offered to the shots - fetch's clips are landscape 720p+)
    sdname = "sf_sdfilm0000a"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x669933:size=640x360:rate=30", "-t", "20",
                    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                    os.path.join("projects", fslug, "pool", sdname + ".mp4")], check=True)
    stf = os.path.join("projects", fslug, "pool", getattr(F, "FILMS_FILE", "subject_films.json"))
    st = json.load(open(stf, encoding="utf-8")) if os.path.exists(stf) else {"subject": "Stargate Abilene", "films": []}
    st["films"].append({"id": "sdfilm0000a", "title": "Visiting Stargate in SD", "channel": "City of Somewhere", "duration": 20,
                        "rank": 1, "why": "an official / local channel", "name": sdname})
    json.dump(st, open(stf, "w", encoding="utf-8"))
    sdout = io.StringIO()
    with contextlib.redirect_stdout(sdout):
        cxsd = F._setup(fslug)
    sdnames = [f["name"] for f in getattr(cxsd, "films", None) or []]
    check("a film that came down below 720p gives no take, and the log says why (the HD films still do)",
          lambda: sdname not in sdnames and oracle in sdnames
          and any(sdname in x and "640x360" in x for x in sdout.getvalue().splitlines()))
    # the off switches also keep the films an EARLIER run left in pool/ off the shots (the fix-up review 2026-11-11: a CC-only plan
    # still cut Oracle's standard-licence film while its log said "subject films: off")
    fpp = os.path.join("projects", fslug, "plan.json")
    plan0 = json.load(open(fpp, encoding="utf-8"))
    for what, change, env in (('plan.json "subject_films": false', {"subject_films": False}, None),
                              ("a Creative-Commons-only plan (options.license \"cc\")", {"any_license": False}, None),
                              ("YTA_NO_SUBJECT_FILMS=1", {}, "1"), ("an archive video", {"archive": True}, None)):
        json.dump({**plan0, **change}, open(fpp, "w", encoding="utf-8"))
        if env:
            os.environ["YTA_NO_SUBJECT_FILMS"] = env
        try:
            offout = io.StringIO()
            with contextlib.redirect_stdout(offout):
                cxo = F._setup(fslug)
                so = next(i for i, s in enumerate(cxo.plan["shots"]) if s["id"] == 5)
                pick = F._film_pick(cxo, so, "5", cxo.plan["shots"][so], lambda m: None)
            check(f"{what}: the films in pool/ give no take (cx.films empty, shot 5 gets no film) and the log says so",
                  lambda: not cxo.films and pick is None and any("subject films: off" in x and "not used" in x
                                                                  for x in offout.getvalue().splitlines()))
        finally:
            os.environ.pop("YTA_NO_SUBJECT_FILMS", None)
    json.dump(plan0, open(fpp, "w", encoding="utf-8"))
    cxo.films, cxo.any_lic = [{"id": "WkkgqXrg-Xg", "takes": []}], False
    check("...and _film_pick itself never gives a Creative-Commons-only run a film",
          lambda: F._film_pick(cxo, so, "5", cxo.plan["shots"][so], lambda m: None) is None)
    # a redo that gives a subject-film shot a new clip frees the film's WHOLE take (Claims holds the take, not the cut: forget() was
    # given the cut's from-to and the take stayed used - it kept counting toward FILM_USES, the fix-up review 2026-11-11)
    reg9 = {"9": {"platform": "youtube", "id": "WkkgqXrg-Xg", "from": 80.0, "to": 86.0, "film": "sf_WkkgqXrg-Xg",
                  "take": [78.0, 90.0], "file": "media/shot_9.mp4"},
            "5": {"platform": "youtube", "id": "WkkgqXrg-Xg", "from": 40.0, "to": 46.0, "film": "sf_WkkgqXrg-Xg",
                  "take": [39.8, 46.9], "file": "media/shot_5.mp4"}}
    cx9 = _Cx()
    cx9.claims, cx9.prev = F.Claims(reg9, {"9": 70.0, "5": 30.0}), {"9": (reg9["9"], "keep.mp4", None)}
    F._redo_end(cx9, "9", {"platform": "youtube", "id": "NEWCLIP0009", "from": 1.0, "to": 7.0}, 70.0, lambda m: None)
    check("a redo's new clip on a subject-film shot frees that film's whole take and its timeline second",
          lambda: cx9.claims.used.get("WkkgqXrg-Xg") == [(39.8, 46.9)] and cx9.claims.at.get("WkkgqXrg-Xg") == [30.0])
    # footage round 3, gap 21: a redo shot's OWN old take (seeded from sources.json, held until a new clip wins) blocked every take of
    # its film for itself - FILM_GAP_S against its own timeline second, 0 s away - so a take the review refused for one take's
    # presenter / captions never gave way to the film's other takes. reserve_take(mine=) leaves it out of the count / gap test for
    # that shot only; the old take stays held, and other shots still see it
    cl21, mine5, t21 = F.Claims({"5": reg9["5"]}, {"5": 30.0}), ((39.8, 46.9), 30.0), []
    # (shot 5's NEW reservation is given back before the shot-6 probe: only its OLD take's committed second, 30.0, may refuse shot 6
    # there - else the new one refused it by itself, and a reserve_take that dropped the old second from the shared claims passed)
    check("a redo shot's own old take never blocks another take of its film for that shot (Claims.reserve_take mine=) - the old "
          "take itself stays held, another shot 3 s away is still refused by the old take alone, and without mine= the old rule holds",
          lambda: t21.append(cl21.reserve_take("5", "WkkgqXrg-Xg", 14.0, 26.0, 30.0, mine=mine5)) or t21[-1] is not None
          and cl21.reserve_take("5", "WkkgqXrg-Xg", 40.0, 46.0, 30.0, mine=mine5) is None
          and (cl21.release(t21[-1]) or True)
          and cl21.reserve_take("6", "WkkgqXrg-Xg", 60.0, 70.0, 33.0) is None
          and F.Claims({"5": reg9["5"]}, {"5": 30.0}).reserve_take("5", "WkkgqXrg-Xg", 14.0, 26.0, 30.0) is None)
    # footage round 3, gap 22: a film refused for its MARK is retired in pool/subject_films.json - f["bad"] lived in one process, so
    # every resume / redo / redo-again offered the logo'd film again and spent a cut on it
    LOGO = "another channel's logo / watermark burnt in (corner at 20,10 90x20 of 640 px, strokes 0.20)"
    with contextlib.redirect_stdout(io.StringIO()):
        cxA = F._setup(fslug)                                    # (a run loaded BEFORE the retire: a fetch running beside it)
    tries0 = F.FILM_TRIES
    F.FILM_TRIES = 1                                             # (only the best take - Oracle's - is cut for shot 9)
    try:
        e9r, l9r, _ = run_shot(fslug, 9, ovl={"shot_9.mp4": LOGO})
    finally:
        F.FILM_TRIES, CFG["ovl"] = tries0, {}
    orc = next((f for f in json.load(open(stf, encoding="utf-8"))["films"] if f["id"] == "WkkgqXrg-Xg"), {})
    check(f"a subject film whose cut shows another channel's logo is retired in pool/subject_films.json ('bad' = the reason, "
          f"by fetch) - was kept in this process only ({str(orc.get('bad'))[:60]})",
          lambda: str(orc.get("bad") or "").startswith("another channel's logo") and orc.get("bad_by") == "fetch"
          and any("its other takes are left out" in x for x in l9r))
    outB = io.StringIO()
    with contextlib.redirect_stdout(outB):
        cxB = F._setup(fslug)                                    # (a new process: a resume, a redo)
    check("...a new fetch process never offers it again: no take of it, the log says why, and a search hit of the same upload is "
          "left for the run too (Claims 'overlay')",
          lambda: oracle not in [f["name"] for f in cxB.films] and cxB.films
          and any(oracle in x and "left out" in x and "subject_films.json" in x for x in outB.getvalue().splitlines())
          and cxB.claims.bad("WkkgqXrg-Xg") == "overlay")
    sA = next(i for i, s in enumerate(cxA.plan["shots"]) if s["id"] == 5)
    saidA = []
    with contextlib.redirect_stdout(io.StringIO()):
        pickA = F._film_pick(cxA, sA, "5", cxA.plan["shots"][sA], saidA.append)
    check(f"...a run loaded before the retire reads it again when the file changes (a review redo beside a running fetch): shot 5 "
          f"gets another film's take, none of Oracle's ({(pickA or {}).get('film')})",
          lambda: (pickA or {}).get("film") not in (None, oracle) and not any(oracle in x for x in saidA))
    # ...and the pre-step's whole-file rewrite (a film the last run could not get, downloaded again) keeps every refusal - one a
    # review redo wrote DURING the minutes-long download too - and never downloads a retired film again
    st2 = json.load(open(stf, encoding="utf-8"))
    st2["tries"] = 1
    json.dump(st2, open(stf, "w", encoding="utf-8"))
    for n in (oracle, "sf_oyRJfRhVE1U"):
        os.remove(os.path.join("projects", fslug, "pool", n + ".mp4"))
    DL.clear()

    def download_meanwhile(slug, specs, height=1080, audio=False):
        F.film_note(os.path.join("projects", slug), "dnzxcYl4xYI", "the review refused shot 7: a video essay", by="review")
        fake_download(slug, specs, height, audio)
    RU.download = download_meanwhile
    try:
        F.subject_films(fslug, say=lambda m: None)
    except Exception as e:                                       # noqa: BLE001 - (the old code: a FAIL below)
        print(f"  (subject_films: {e.__class__.__name__}: {str(e)[:80]})")
    st3 = {f["id"]: f for f in json.load(open(stf, encoding="utf-8"))["films"]}
    check(f"...the pre-step's rewrite keeps the refusals: Oracle's (fetch) and one a review wrote during its download (by review) - "
          f"and only the film that is not retired is downloaded again ({DL})",
          lambda: DL == ["oyRJfRhVE1U"] and st3["WkkgqXrg-Xg"].get("bad_by") == "fetch"
          and st3["dnzxcYl4xYI"].get("bad_by") == "review")
    # film_note's count (gap 14(d) calls it, a later batch): one take's caption / face refusal is counted, FILM_REFUSE of them retire
    froot = os.path.join("projects", fslug)
    try:
        n1 = F.film_note(froot, "oyRJfRhVE1U", "talking head", kind="face")
        n2 = F.film_note(froot, "oyRJfRhVE1U", "burnt-in captions / text bar (3 of 5 frames)", kind="caption")
        k4 = next(f for f in json.load(open(stf, encoding="utf-8"))["films"] if f["id"] == "oyRJfRhVE1U")
    except Exception as e:                                       # noqa: BLE001 - (the old code has none: a FAIL)
        n1 = n2 = f"error {e.__class__.__name__}"
        k4 = {}
    check(f"film_note counts one take's caption / face refusals and retires the film at FILM_REFUSE ({n2})",
          lambda: n1 is None and str(n2).startswith("2 takes refused (1 face, 1 caption)")
          and k4.get("refused") == {"face": 1, "caption": 1} and k4.get("bad_by") == "fetch")

    # ---- footage round 3, gap 14: the subject films depended on the planner's path (the C2 shark case). The Gemini planner cut
    # "Great White Shark" to "Great White" (both common words: no film); the planner agents' "Great White Shark" took any "shark"
    # title, news / TV channels first - a scratch run took 4 films, 2 right; any capital letter made a named subject
    pf = lambda s: json.load(open(os.path.join("projects", s, "plan.json"), encoding="utf-8"))
    shark = [("Great White Shark", H("gwbreach001", "Great White Shark Breaching in Slow Motion 4K", "Shark Lab", 300)),
             ("Great White Shark", H("tigerfeed01", "Tiger Shark Feeding Frenzy", "Ocean Films", 300)),
             ("Great White Shark", H("gwseals0001", "Great white sharks hunt seals off South Africa", "KTXS News", 200)),
             ("Great White Shark", H("wralattack1", "Shark attack survivor speaks", "WRAL News", 200)),
             ("Great White Shark", H("megavsgw001", "Megalodon vs Great White", "Nature TV", 300))]
    try:
        chk = [f["id"] for f in F._choose_films(shark, "Great White Shark", "shark", [], local=False)]
        chl = [f["id"] for f in F._choose_films(shark, "Great White Shark", "shark", [], local=True)]
    except Exception as e:                                       # noqa: BLE001 - (the old code: a FAIL)
        chk = chl = [f"error {e.__class__.__name__}"]
    check(f"gap 14(b)+(c): 'Great White Shark' takes only titles holding its whole phrase - the breach film, then the seal hunt "
          f"(KTXS News: not first, the subject has no place / owner / news event) - never 'Tiger Shark Feeding Frenzy', 'Shark "
          f"attack survivor speaks', 'Megalodon vs Great White' ({chk})", lambda: chk == ["gwbreach001", "gwseals0001"])
    check(f"...a subject with a place / an owner / a news event keeps its news / official channel's film first ({chl})",
          lambda: chl == ["gwseals0001", "gwbreach001"])
    # (a ship's "SS" / "MV" is a 2-letter COMMON word: it made the whole-phrase rule and became part of it - "Diving the Edmund
    # Fitzgerald wreck" was refused for "SS Edmund Fitzgerald" and for the Gemini planner's cut "SS Edmund", the fix-up review)
    ship = [("SS Edmund Fitzgerald", H("edfinal0001", "Edmund Fitzgerald: The Final Voyage (wreck footage)", "Lakes Films", 600)),
            ("SS Edmund Fitzgerald", H("eddiving001", "Diving the Edmund Fitzgerald wreck", "Deep Divers", 500)),
            ("SS Edmund Fitzgerald", H("edlaunch001", "SS Edmund Fitzgerald launch 1958", "Ship Archive", 300))]
    try:
        shp = {s: [f["id"] for f in F._choose_films(ship, s, "edmund", [], local=False)] for s in ("SS Edmund Fitzgerald", "SS Edmund")}
    except Exception as e:                                       # noqa: BLE001
        shp = {"SS Edmund Fitzgerald": [f"error {e.__class__.__name__}"]}
    check(f"gap 14(b): a ship's 'SS' is never part of the whole phrase - 'SS Edmund Fitzgerald' (and the cut 'SS Edmund') keep the "
          f"titles that leave it out ({shp})",
          lambda: all(set(v) == {"edfinal0001", "eddiving001", "edlaunch001"} for v in shp.values()) and len(shp) == 2)
    SHARK_LO = "a great white shark breaches off South Africa. It hunts seals in the bay, then it breaches again."
    SHARK_UP = "The Great White Shark hunts seals off South Africa. It breaches in the bay, then it breaches again."
    project("vo_lo", W(SHARK_LO), [], "Great White Shark", any_license=True)
    project("vo_up", W(SHARK_UP), [], "Great White Shark", any_license=True)
    project("vo_ip", W("We bought an iPhone today and the new iPhone is fast."), [], "iPhone 17", any_license=True)
    try:
        offs = {s: F._films_off(s, pf(s)) for s in ("vo_lo", "vo_up", "vo_ip")}
    except Exception as e:                                       # noqa: BLE001
        offs = {"vo_lo": None, "vo_up": f"error {e.__class__.__name__}", "vo_ip": "error"}
    # (footage round 3, batch 12 - the blind test day's shark 5: "The great white shark is ..." in lower case switched the films off
    # and the Nat Geo film that won the other arm's shot never loaded. A subject holding a common word keeps its films: gap 14(b)'s
    # whole-phrase title rule narrows them. The off switch stays for a subject with no common word: "Mako" said only in lower case)
    project("vo_mako", W("a mako hunts off South Africa. The mako is fast, and a mako breaches again."), [], "Mako",
            any_license=True)
    try:
        offm = F._films_off("vo_mako", pf("vo_mako"))
    except Exception as e:                                       # noqa: BLE001
        offm = f"error {e.__class__.__name__}"
    check(f"gap 14(a), batch 12: a voice-over that says 'a great white shark' only in lower case keeps the films of 'Great White "
          f"Shark' (a common word: the whole-phrase title rule narrows them) ({offs['vo_lo']}) - a subject with no common word said "
          f"only in lower case ('a mako hunts'): still off ({offm})",
          lambda: offs["vo_lo"] is None and "never says 'Mako' as a name" in (offm or ""))
    check("...'The Great White Shark hunts ...' (capitalised mid-sentence) and 'iPhone' (a capital after its first letter): on",
          lambda: offs["vo_up"] is None and offs["vo_ip"] is None)
    # (the test day's own sample: its voice-over, plan subject 'Great White Shark', the subject search's real hits)
    SHARK_TD = ("The great white shark is the largest predatory fish in the sea, growing up to 6 metres long. Off Seal Island in "
                "South Africa's False Bay, great whites leap clear of the water. When a great white breaches, it strikes a Cape for a "
                "seal from below at full speed. It hunts the seals at dawn, when the low light hides its dark back from above. A "
                "dorsal fin cutting the surface is often the only sign that one is near.")
    project("td_shark5", W(SHARK_TD), [], "Great White Shark", any_license=True)
    td5 = [("Great White Shark", H("3DkEePjRP04", "Orca Grandmother Defeats Great White Shark with One Blow | Queens",
                                   "National Geographic", 101)),
           ("Great White Shark", H("tigerfeed01", "Tiger Shark Feeding Frenzy", "Ocean Films", 300))]
    try:
        off5 = F._films_off("td_shark5", pf("td_shark5"))
        ch5 = [f["id"] for f in F._choose_films(td5, F._film_subject("td_shark5", pf("td_shark5")), "shark",
                                                SP.name_runs(W(SHARK_TD)), local=False)]
    except Exception as e:                                       # noqa: BLE001
        off5, ch5 = f"error {e.__class__.__name__}", []
    check(f"batch 12, the test day's shark 5 ('The great white shark is ...' in lower case): the films are on ({off5}) - National "
          f"Geographic's 'Orca Grandmother Defeats Great White Shark with One Blow | Queens' is a film, 'Tiger Shark Feeding Frenzy' "
          f"is not ({ch5})", lambda: off5 is None and ch5 == ["3DkEePjRP04"])
    # (the fix-up review 2026-11-12: a hyphenated / possessive name is ONE words.json token - "Coca-Cola" was never in {coca, cola}
    # and the brand lost its own films; a voice-over in another script never says the subject's words in Latin letters: None, on)
    project("vo_coke", W("Today Coca-Cola sells two billion drinks a day, and Coca-Cola is everywhere."), [], "Coca-Cola",
            any_license=True)
    project("vo_mcd", W("We ate at McDonald's today and McDonald's was busy."), [], "McDonalds", any_license=True)
    project("vo_ar", W("برج خليفة هو أطول "
                       "مبنى في العالم"), [], "Burj Khalifa", any_license=True)
    try:
        offs2 = {s: F._films_off(s, pf(s)) for s in ("vo_coke", "vo_mcd", "vo_ar")}
        vn2 = {s: F._vo_named(s, pf(s)["subject"]) for s in ("vo_coke", "vo_mcd", "vo_ar")}
    except Exception as e:                                       # noqa: BLE001
        offs2, vn2 = {"vo_coke": f"error {e.__class__.__name__}"}, {}
    check(f"...'Today Coca-Cola sells ...' / 'at McDonald's today' (one hyphenated / possessive token): a name, the films on; an "
          f"Arabic voice-over about 'Burj Khalifa': cannot tell (None), on as before ({offs2}, {vn2})",
          lambda: all(v is None for v in offs2.values()) and len(offs2) == 3
          and vn2 == {"vo_coke": True, "vo_mcd": True, "vo_ar": None})
    project("vo_full", W(SHARK_UP), [], "Great White", any_license=True, subject_full="Great White Shark")
    project("vo_full_lo", W(SHARK_LO), [], "Great White", any_license=True, subject_full="Great White Shark")
    check("gap 14(e): the Gemini planner's cut subject 'Great White' films by its whole answer (plan 'subject_full': 'Great White "
          "Shark') when the voice-over says it as a name - in lower case too (batch 12: its whole phrase narrows the films)",
          lambda: F._film_subject("vo_full", pf("vo_full")) == "Great White Shark" and F._films_off("vo_full", pf("vo_full")) is None
          and F._film_subject("vo_full_lo", pf("vo_full_lo")) == "Great White Shark"
          and F._films_off("vo_full_lo", pf("vo_full_lo")) is None)
    # the pre-step end to end on the Gemini planner's plan: the whole answer searched, only titles holding it, news not first
    shs = [{"id": 1, "start": 0.0, "kind": "video", "must_show": "a great white shark hunting seals", "queries": ["great white shark hunting seals"]},
           {"id": 2, "start": 3.2, "kind": "video", "must_show": "a shark breaching the surface", "queries": ["shark breaching slow motion"]},
           {"id": 3, "start": 6.0, "kind": "video", "must_show": "the bay", "queries": ["South Africa bay"]}]
    project("e2e_shark", W(SHARK_UP), shs, "Great White", any_license=True, any_license_by="named subject",
            subject_full="Great White Shark")
    CFG["hits"] = {"Great White Shark": [h for _, h in shark]}
    CFG["searched"].clear(); DL.clear()
    RU.download = fake_download
    say = []
    try:
        gotS = F.subject_films("e2e_shark", say=say.append)
    except Exception as e:                                       # noqa: BLE001
        gotS = []
        print(f"  (subject_films: {e.__class__.__name__}: {str(e)[:80]})")
    stS = json.load(open(os.path.join("projects", "e2e_shark", "pool", F.FILMS_FILE), encoding="utf-8")) if os.path.exists(
        os.path.join("projects", "e2e_shark", "pool", F.FILMS_FILE)) else {}
    check(f"...the pre-step on that plan searches 'Great White Shark' and takes the two films holding the whole phrase "
          f"({CFG['searched']} -> {[f['id'] for f in gotS]}); the log says why no news / TV channel goes first",
          lambda: CFG["searched"] == ["Great White Shark"] and [f["id"] for f in gotS] == ["gwbreach001", "gwseals0001"]
          and stS.get("subject") == "Great White Shark" and any("No owner, place or news event" in x for x in say))
    with contextlib.redirect_stdout(io.StringIO()):
        cxS = F._setup("e2e_shark")
        try:                                                     # (the real picker on shot 2 - it names 'shark', never 'great':
            pickS = F._film_pick(cxS, 1, "2", cxS.plan["shots"][1], lambda m: None)   # _film_pick must pass cx.film_word)
        except Exception as e:                                   # noqa: BLE001 - (the old code: a FAIL below, never a crash)
            pickS = {"title": f"error {e.__class__.__name__}: {str(e)[:60]}"}
    check(f"...the run cuts them for the shots about 'shark' (cx.film_word): shot 2 ('a shark breaching the surface') gets the "
          f"breach film's take ({(pickS or {}).get('title')}), while plan 'subject', cx.subj_word and the licence of each search stay "
          f"the plan's ('shark breaching slow motion' still searches Creative Commons only - Papa Tahibou TALL's call)",
          lambda: len(cxS.films) == 2 and cxS.film_word == "shark" and cxS.subj_word == "great" and pf("e2e_shark")["subject"] == "Great White"
          and cxS.ccq("shark breaching slow motion") is True and F._about_subject(cxS, shs[1], cxS.film_word)
          and str((pickS or {}).get("title") or "").startswith("Great White Shark Breaching"))
    # (the films' owners come from the films' subject too: the cut "Great White" made "Tiger Shark" / "Shark Week" owners - 2 more
    # searches and news / TV channels first again, the C2 shark case gap 14(c) set out to stop - the fix-up review 2026-11-12)
    SHARK_OWN = ("The Great White Shark hunts seals off South Africa. Shark Week films it every summer, and a Tiger Shark waits "
                 "nearby in the bay.")
    sho = [{"id": 1, "start": 0.0, "kind": "video", "must_show": "a great white shark hunting seals",
            "queries": ["great white shark hunting seals", "great white shark Shark Week"]},
           {"id": 2, "start": 3.6, "kind": "video", "must_show": "Shark Week filming", "queries": ["Shark Week great white shark"]},
           {"id": 3, "start": 6.4, "kind": "video", "must_show": "a tiger shark", "queries": ["Tiger Shark great white shark"]}]
    project("e2e_shark_own", W(SHARK_OWN), sho, "Great White", any_license=True, any_license_by="named subject",
            subject_full="Great White Shark")
    CFG["searched"].clear(); DL.clear()
    sayO = []
    try:
        F.subject_films("e2e_shark_own", say=sayO.append)
        runsO = SP.name_runs(W(SHARK_OWN))
        ownO = F._film_owners(pf("e2e_shark_own"), runsO, set(), "shark")     # (plan "subject" - the 4-argument call still works)
    except Exception as e:                                       # noqa: BLE001
        ownO = [f"error {e.__class__.__name__}: {str(e)[:60]}"]
    check(f"...its owners come from the films' subject 'Great White Shark': 'Shark Week' / 'Tiger Shark' are none - one search, "
          f"no news / TV channel first ({CFG['searched']}; by the cut plan subject they were: {ownO})",
          lambda: CFG["searched"] == ["Great White Shark"] and any("No owner, place or news event" in x for x in sayO)
          and set(ownO) == {"Shark Week", "Tiger Shark"})
    LJ = W("A Learjet 60 crashed near the airport on Sunday. The crash killed two pilots, days after another crash.")
    MS_SG = " | ".join(x["must_show"] for x in sg_shots())          # (the plan's words say which names are places)
    check("gap 14(c): a news event keeps its news films first (the news test now lives in subjectpool - plan_gemini re-exports it)",
          lambda: F._films_local("Learjet 60", LJ, SP.name_runs(LJ), []).startswith("a news event")
          and F._films_local("Great White Shark", W(SHARK_UP), SP.name_runs(W(SHARK_UP)), []) == ""
          and F._films_local("Stargate Abilene", SGW, SP.name_runs(SGW), [], MS_SG, MS_SG) == "its setting: abilene"
          and SP.news_event is PG.news_event)
    rp = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); import studio.fetch as F; "
                         "w = [{'w': x, 's': i * 0.4} for i, x in enumerate('A jet crashed on Sunday. The crash killed two.'.split())]; "
                         "print(bool(F._films_local('Learjet 60', w, [], [])), 'studio.plan_gemini' in sys.modules)", ROOT],
                        capture_output=True, text=True, cwd=ROOT, timeout=180)
    check(f"...asked by fetch in a fresh process, which never loads plan_gemini (it imports google.genai at load) "
          f"({(rp.stdout.strip().splitlines() or ['-'])[-1]})", lambda: (rp.stdout.strip().splitlines() or [""])[-1] == "True False")
    # (d): FILM_REFUSE caption / face refusals of one film's takes retire it - counted in pool/subject_films.json, across shots and
    # fetch processes (a QA film refused 9 times for faces and captions stayed in use)
    dslug = "e2e_films14d"
    project(dslug, SGW, [dict(s, kind="video") for s in sg_shots()], "Stargate Abilene", any_license=True)
    dpool = os.path.join("projects", dslug, "pool")
    os.makedirs(dpool, exist_ok=True)
    film_file(os.path.join(dpool, "sf_facefilm001.mp4"), "0x669999")

    def films14d():
        json.dump({"v": 1, "subject": "Stargate Abilene", "searched": ["Stargate Abilene"], "tries": 1,
                   "films": [{"id": "facefilm001", "name": "sf_facefilm001", "title": "Stargate Abilene site tour",
                              "channel": "Abilene Aerials", "duration": 30, "rank": 2, "why": "its title names the whole subject"}]},
                  open(os.path.join(dpool, F.FILMS_FILE), "w", encoding="utf-8"))
    dfilm = lambda: dict(next(f for f in json.load(open(os.path.join(dpool, F.FILMS_FILE), encoding="utf-8"))["films"]
                              if f["id"] == "facefilm001"))
    films14d()
    tries0 = F.FILM_TRIES
    HEAD["fn"] = lambda p: True                                  # (every take cut shows a talking head)
    try:
        F.FILM_TRIES = 1
        _, l14a, _ = run_shot(dslug, 5)
        r1 = dfilm()
        _, l14b, cx14b = run_shot(dslug, 9)                      # (a new F._setup: another fetch process)
        r2 = dfilm()
    finally:
        F.FILM_TRIES = tries0
        HEAD["fn"] = lambda p: False
    check(f"gap 14(d): a subject film's take refused for a talking head is counted in pool/subject_films.json ({r1.get('refused')}), "
          f"the next one - in another fetch process - retires the film ({str(r2.get('bad'))[:50]})",
          lambda: not r1.get("bad") and r1.get("refused") == {"face": 1} and str(r2.get("bad") or "").startswith("2 takes refused (2 face)")
          and any("its other takes are left out" in x for x in l14b))
    films14d()                                                   # (listed afresh: no refusal yet)
    nface = [0]

    def face_once(p):                                            # the first take cut shows a face, the 2nd none (its captions)
        nface[0] += 1
        return nface[0] == 1
    HEAD["fn"] = face_once
    CFG["ovl"] = {"shot_5.mp4": "burnt-in captions / text bar (3 of 5 frames)"}
    try:
        _, l14c, _ = run_shot(dslug, 5)
    finally:
        CFG["ovl"] = {}
        HEAD["fn"] = lambda p: False
    r3 = dfilm()
    outD = io.StringIO()
    with contextlib.redirect_stdout(outD):
        cxD = F._setup(dslug)
    check(f"...one shot whose two takes are refused, one for a face and one for captions: retired at once ({str(r3.get('bad'))[:60]}) "
          f"- a new process leaves it out and says why",
          lambda: str(r3.get("bad") or "").startswith("2 takes refused (1 face, 1 caption)") and r3.get("bad_by") == "fetch"
          and not cxD.films and any("sf_facefilm001" in x and "left out" in x for x in outD.getvalue().splitlines()))
    # (a count retirement retires the film's TAKES only: a search hit of the same upload keeps the search's own rules - a face:
    # another moment - never Claims 'overlay' for the run, as the logo'd film above; the fix-up review 2026-11-12: two talking-head
    # takes banned an owner's aerial moments on every shot, logged as "a burnt-in logo")
    check(f"...a film retired by that count is NOT banned as a search hit (Claims 'overlay') - neither in the run that retired it "
          f"({cx14b.claims.bad('facefilm001')}) nor in a new process ({cxD.claims.bad('facefilm001')})",
          lambda: cx14b.claims.bad("facefilm001") is None and cxD.claims.bad("facefilm001") is None
          and str(r2.get("bad") or "").startswith("2 takes refused"))
    # ---- footage round 3, batch 12 (the blind test day's abilene 3): FILM_REFUSE counted refusals, not takes - CLS3GLrI6xE (Big
    # Country Aerial Imagery, 'Stargate project Abilene, texas') was retired after its ONE caption take 387.7-568.4 was cut on shot
    # 1 and again on shot 8, its clean takes with it. Now the refused take is banned for the video at once and the film retired on
    # 2 DIFFERENT takes; the ranked candidates after FILMS_MAX are kept and refill the pool; the subject search's hits are logged
    cslug = "td_abilene3"
    project(cslug, SGW, [dict(s, kind="video") for s in sg_shots()], "Stargate Abilene", any_license=True)
    cpool = os.path.join("projects", cslug, "pool")
    os.makedirs(cpool, exist_ok=True)
    film_file(os.path.join(cpool, "sf_CLS3GLrI6xE.mp4"), "0x669933")
    cls3 = {"id": "CLS3GLrI6xE", "name": "sf_CLS3GLrI6xE", "title": "Stargate project Abilene, texas",
            "channel": "Big Country Aerial Imagery", "duration": 569, "rank": 2, "why": "its title names the whole subject"}
    json.dump({"v": 1, "subject": "Stargate Abilene", "searched": ["Stargate Abilene"], "tries": 1, "films": [dict(cls3)]},
              open(os.path.join(cpool, F.FILMS_FILE), "w", encoding="utf-8"))
    croot = os.path.join("projects", cslug)
    cfilm = lambda: dict(next(f for f in json.load(open(os.path.join(cpool, F.FILMS_FILE), encoding="utf-8"))["films"]
                              if f["id"] == "CLS3GLrI6xE"))
    try:
        c1 = F.film_note(croot, "CLS3GLrI6xE", "burnt-in captions / text bar (2 of 5 frames)", "caption", take=(387.7, 568.4))
        c2 = F.film_note(croot, "CLS3GLrI6xE", "burnt-in captions / text bar (2 of 5 frames)", "caption", take=(387.7, 568.4))
        k1 = cfilm()
        c3 = F.film_note(croot, "CLS3GLrI6xE", "talking head", "face", take=(10.0, 40.0))
        k2 = cfilm()
    except Exception as e:                                       # noqa: BLE001 - (the old code: no take= - a FAIL)
        c1 = c2 = c3 = f"error {e.__class__.__name__}: {str(e)[:60]}"
        k1 = k2 = {}
    check(f"batch 12 (abilene 3): CLS3GLrI6xE's caption take 387.7-568.4 refused on shot 1 and again on shot 8 is ONE take - the "
          f"take is banned, the film stays ({c2}; {k1.get('bad_takes')}); a 2nd DIFFERENT take refused retires it, the log text "
          f"counts takes and refusals apart ({str(c3)[:70]})",
          lambda: c1 is None and c2 is None and not k1.get("bad") and k1.get("bad_takes") == [[387.7, 568.4]]
          and str(c3).startswith("2 takes refused (2 caption, 1 face; 3 refusals)") and k2.get("bad_by") == "fetch")
    # ...and _film_pick: a take refused for captions on one shot is never cut again on a later shot (another process too)
    json.dump({"v": 1, "subject": "Stargate Abilene", "searched": ["Stargate Abilene"], "tries": 1, "films": [dict(cls3)]},
              open(os.path.join(cpool, F.FILMS_FILE), "w", encoding="utf-8"))
    tries0 = F.FILM_TRIES
    capt = {"n": 0}

    def cap_first(p):                                            # the first take cut carries captions, every other one is clean
        capt["n"] += 1
        return "burnt-in captions / text bar (2 of 5 frames)" if capt["n"] == 1 else None
    real_ovl = G.overlay_reason
    G.overlay_reason = lambda path, lt="", **k: cap_first(path) if "shot_" in os.path.basename(path) else None
    try:
        F.FILM_TRIES = 1
        p1, lc1, _ = run_shot(cslug, 5)
        k3 = cfilm()
        p2, lc2, _ = run_shot(cslug, 9)                          # (a new F._setup: another fetch process)
    finally:
        F.FILM_TRIES = tries0
        G.overlay_reason = real_ovl
    tk1 = [x for x in lc1 if "subject film sf_CLS3GLrI6xE (Big Country Aerial Imagery): take" in x]
    tk2 = [x for x in lc2 if "subject film sf_CLS3GLrI6xE (Big Country Aerial Imagery): take" in x]
    span = lambda ls: ls[0].split("take ")[1].split(" @")[0] if ls else "-"
    check(f"...shot 5 refuses CLS3GLrI6xE's first take for captions ({span(tk1)}) - banned for the video in "
          f"pool/subject_films.json ({k3.get('bad_takes')}); shot 9, in another fetch process, never cuts it again: it takes the "
          f"film's other take ({span(tk2)}), the film is not retired",
          lambda: tk1 and tk2 and span(tk1) != span(tk2) and (p1 or {}).get("film") != "sf_CLS3GLrI6xE"
          and (p2 or {}).get("film") == "sf_CLS3GLrI6xE" and not k3.get("bad") and len(k3.get("bad_takes") or []) == 1)
    # (b) the ranked candidates after FILMS_MAX are kept (the B1 arm's subject search order: CLS3GLrI6xE before k0IDT38ePD8)
    ab_hits = [("Stargate Abilene", H("-Lq8vl1xf8s", 'Visiting "Stargate," the Data Center in Abilene', "City of Granbury", 454)),
               ("Stargate Abilene", H("oyRJfRhVE1U", "Political leaders and investors tour Abilene's Stargate Project", "KTXS News",
                                      167)),
               ("Stargate Abilene", H("CLS3GLrI6xE", "Stargate project Abilene, texas", "Big Country Aerial Imagery", 569)),
               ("Stargate Abilene", H("t20TdGue_OQ", "Shackelford County selected for new Stargate AI data center, possible "
                                                     "expansion for Abilene", "BigCountryHomepage", 62)),
               ("Stargate Abilene", H("ihnqxynwtYk", "OpenAI Academy Abilene: Teaching AI literacy in the home of the first Stargate "
                                                     "data center", "OpenAI", 99)),
               ("Stargate Abilene", H("k0IDT38ePD8", "stargate project Abilene tx", "BCAI", 113))]
    try:
        spare = []
        took = [f["id"] for f in F._choose_films(ab_hits, "Stargate Abilene", "stargate", [], True, spare=spare)]
    except Exception as e:                                       # noqa: BLE001 - (the old code: no spare= - a FAIL)
        took, spare = [f"error {e.__class__.__name__}"], []
    check(f"batch 12: _choose_films keeps the ranked candidates after FILMS_MAX - the B1 arm's 5 films ({took}) and BCAI's "
          f"'stargate project Abilene tx' as the next ({[f.get('id') for f in spare]})",
          lambda: took == ["-Lq8vl1xf8s", "oyRJfRhVE1U", "CLS3GLrI6xE", "t20TdGue_OQ", "ihnqxynwtYk"]
          and [f.get("id") for f in spare] == ["k0IDT38ePD8"])
    # (c) the B1 arm's redo: 4 of its 5 films retired / never downloaded, 1 usable - the next ranked one is downloaded, no search
    rslug = "td_abilene3r"
    project(rslug, SGW, [dict(s, kind="video") for s in sg_shots()], "Stargate Abilene", any_license=True)
    rpool = os.path.join("projects", rslug, "pool")
    os.makedirs(rpool, exist_ok=True)
    bads = {"oyRJfRhVE1U": "2 takes refused (2 caption) - the last: burnt-in captions / text bar (5 of 5 frames)",
            "CLS3GLrI6xE": "2 takes refused (2 caption) - the last: burnt-in captions / text bar (2 of 5 frames)",
            "t20TdGue_OQ": "another channel's logo / watermark burnt in (corner at 500,0 59x14 of 640 px, strokes 0.12)"}
    rows = []
    for k, (q_, h) in enumerate(ab_hits):
        f = {"id": h["id"], "name": "sf_" + h["id"], "title": h["title"], "channel": h["channel"], "duration": h["duration"],
             "rank": 1 if k < 2 else 2, "why": "its title names the whole subject", "q": q_}
        if h["id"] in bads:
            f.update(bad=bads[h["id"]], bad_by="fetch")
        rows.append(f)
    for f in rows[:5]:
        if f["id"] != "-Lq8vl1xf8s":
            open(os.path.join(rpool, f["name"] + ".mp4"), "wb").write(b"\0" * 64)
    # (batch 13, the code review of batch 12: the B1 pool HAS sf_-Lq8vl1xf8s.mp4 - 640x360, rushes' SD fallback; _films_setup always
    # leaves it out, and the refill counted it as usable: never fired on the real pool)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x996633:size=640x360:rate=30", "-t", "2", "-c:v",
                    "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", os.path.join(rpool, "sf_-Lq8vl1xf8s.mp4")], check=True)
    json.dump({"v": 1, "subject": "Stargate Abilene", "searched": ["Stargate Abilene", "Stargate Abilene White House"],
               "tries": 2, "films": rows[:5], "spare": rows[5:]}, open(os.path.join(rpool, F.FILMS_FILE), "w", encoding="utf-8"))
    CFG["searched"].clear(); DL.clear()
    RU.download = fake_download
    sayR = []
    try:
        gotR = F.subject_films(rslug, say=sayR.append)
    except Exception as e:                                       # noqa: BLE001
        gotR = []
        print(f"  (subject_films: {e.__class__.__name__}: {str(e)[:80]})")
    stR = json.load(open(os.path.join(rpool, F.FILMS_FILE), encoding="utf-8"))
    check(f"...the B1 arm's redo (1 usable film of 5: OpenAI Academy - the SD film on disk is no usable one, batch 13) takes the "
          f"next ranked film from the kept list - BCAI's 'stargate project Abilene tx' downloaded ({DL}), no new search "
          f"({CFG['searched']}), moved from 'spare' to 'films'",
          lambda: DL == ["k0IDT38ePD8"] and not CFG["searched"] and any(f.get("id") == "k0IDT38ePD8" for f in gotR)
          and any(f["id"] == "k0IDT38ePD8" for f in stR["films"]) and not stR.get("spare")
          and any("taking the next ranked one" in x for x in sayR))
    # (d) the subject-film search's hits go to searches.json "subject_films" (query, position, id) - kept by the shot loop's save
    lslug = "td_abilene3s"
    project(lslug, SGW, [dict(s, kind="video") for s in sg_shots()], "Stargate Abilene", any_license=True)
    CFG["hits"] = {"Stargate Abilene": [h for _, h in ab_hits]}
    CFG["searched"].clear(); DL.clear()
    try:
        F.subject_films(lslug, say=lambda m: None)
        fnd = F._Found(True, "Stargate Abilene", os.path.join("projects", lslug, "searches.json"))
        fnd.put(("Stargate Abilene construction workers", False), [H("5t7_4NcOV-w", "x")])
        fnd.save()
        sj = json.load(open(os.path.join("projects", lslug, "searches.json"), encoding="utf-8"))
    except Exception as e:                                       # noqa: BLE001
        sj = {}
        print(f"  (searches.json: {e.__class__.__name__}: {str(e)[:80]})")
    sf = {e_["q"]: e_ for e_ in sj.get("subject_films") or []}
    check(f"...the subject-film search's hits are in searches.json 'subject_films' - query, position, id ("
          f"{[(h['pos'], h['id']) for h in (sf.get('Stargate Abilene') or {}).get('hits', [])][:6]}) - and the shot loop's save "
          f"keeps them beside its own searches", lambda: [(h["pos"], h["id"]) for h in sf["Stargate Abilene"]["hits"]]
          == [(k, h["id"]) for k, (_, h) in enumerate(ab_hits)] and any(s_.get("q") == "Stargate Abilene construction workers"
                                                                        for s_ in sj.get("searches") or []))
    RU.download = real_download

    # ============================================================ 11. the reproduced clips (third-party: never shipped - skipped when absent)
    # (research/qa/footage_1110/fixtures: the samples' files as these checks were written on them, pinned by md5 - the live
    # projects/zz-fl-* were remade by a later run: a check on them would judge other clips; a pinned file that changed = a FAIL)
    print("11. the reproduced clips (the md5-pinned fixtures; skipped when they are not on this PC)")
    os.chdir(ROOT)
    import importlib
    importlib.reload(G)                                          # (the real picture check again)
    render8, mats10, crimea12 = (pinned(f"fixtures/projects/{p}") for p in ("zz-fl-stargate/media/shot_8.mp4",
                                                                           "zz-fl-ediacaran/media/shot_10.mp4",
                                                                           "zz-fl-ediacaran/media/shot_12.mp4"))
    model = None if not (render8 and mats10 and crimea12) else G._load()
    if not model:
        SKIP.append("11 (the reproduced clips / the picture-check model are not on this PC)")
        print("  skip  the reproduced clips / the picture-check model are not on this PC")
    else:
        s8 = {"must_show": "Racks of Nvidia chips inside a Stargate building",
              "queries": ["Stargate Abilene Nvidia GB200 racks", "Nvidia GB200 rack data center"]}
        s10 = {"must_show": "Dickinsonia, the ribbed oval Ediacaran fossil", "ms_parent": True,
               "queries": ["Dickinsonia Ediacaran biota reconstruction", "microbial mat underwater footage"]}
        s12 = {"must_show": "White Sea Russia", "queries": ["Dickinsonia fossil White Sea Russia", "White Sea cliffs Russia"]}
        b10 = G.score(mats10, G.wanted(s10))
        ok(b10 >= G.MIN_MATCH, f"Ediacaran shot 10 (microbial mats, a piece with its parent's must_show) passes ({b10:.4f})")
        a12 = G.score(crimea12, G.wanted(s12))
        os.chdir(TMP)                                            # (names_cx writes its words.json under the temp projects/)
        try:
            cxw = names_cx("pl_ed12", EDW, [{"id": 12, "start": at(EDW, "In 2018, researchers"), "kind": "video", **s12}],
                           "Ediacaran biota")
            r12 = why(cxw, cxw.plan["shots"][0], "Crimea White Cliffs Stock Video")
        except Exception as e:                                   # noqa: BLE001 - (the old code: a FAIL below, never a crash)
            r12 = None
            print(f"  (the place test failed: {e.__class__.__name__}: {str(e)[:100]})")
        finally:
            os.chdir(ROOT)
        ok(a12 >= G.MIN_MATCH and bool(r12), f"Ediacaran shot 12 ('Crimea White Cliffs Stock Video' for the White Sea): the picture "
                                             f"check passes it ({a12:.4f} on 'White Sea cliffs Russia') - the place test refuses "
                                             f"its title ({r12})")
        a8, b8 = G.score(render8, G.wanted(s8)), G.score(render8, G.wanted({"must_show": s8["must_show"]}))
        print(f"  info Stargate shot 8 (the redo's 3D render of GPU boards): {a8:.4f} on must_show + searches, {b8:.4f} on the "
              f"must_show alone - a passed shock-wave clip of the Learjet video scores the same: the line check judges it")
finally:
    os.chdir(ROOT)
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{len(BAD)} FAILED ({N[0]} checks)" if BAD else
      f"\nOK ({N[0]} checks) - {len(SKIP)} SKIPPED: {'; '.join(SKIP)}" if SKIP else f"\nALL OK ({N[0]} checks)")
sys.exit(1 if BAD else 0)
