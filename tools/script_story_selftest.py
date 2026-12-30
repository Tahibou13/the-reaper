"""Story-first self-test: studio/scripter.py's story check + the writer's rules (Papa Tahibou TALL 2026-11-08: "the script agent is doing way too
much at fact checking ... turning it only into fact check" - the Learjet counter "10 claims checked" next to Captain Harlow's story).
No network, no claude, nothing written outside a temp folder (YTA_SCRIPT_LAB = its own script_lab).

  .venv\\Scripts\\python.exe tools\\script_story_selftest.py     -> "ALL OK (N checks)" or the first failed check

1. audit_voice: fact-check words per 1,000 of the narration only (## SCRIPT) - an audit paragraph is far above AUDIT_MAX, a story
   paragraph near 0; audit_lines lists the worst sentences first; the measured numbers behind AUDIT_MAX are in its comment.
2. factcheck_asked: "make a fact-check video" / "debunk the myths" = the voice IS the video; "less fact checking", "too much fact
   checking", "without the fact-check voice", "the format's fact-check budget" = NOT a request for one; a GTA 6 Farm format is no
   longer exempt (Papa Tahibou TALL 2026-11-10). Review 2026-11-10: a complaint ("fact checks killed retention", "the fact checker are making
   the videos boring", HYPE_RULE's own words) never asks; the member's standing GTA 6 notes, Autopilot's brief and FACTS TO CHECK
   headlines never count; the Farm's own check topics ("Rumour check", "Rumours That Turned Out True", hoaxes...) do.
3. The researchers bring STORY material (scenes, exact quotes, human details) in the same line layout.
4. The writer's prompt: RESEARCH NOTES carry STORY_RULE (the notes make the script right, they are not its subject; unverified =
   left out, one clause only for what viewers surely heard; storycheck before the save) and the old rules; a long-form counter's
   TASK = the same story told better + COUNTER_RULE (never mention their video or grade its claims, every video stands alone);
   the shorts counter never answers the competitor's claims.
5. save: an audit-voice script prints STORY CHECK with the one-step tweak and keeps meta audit_voice; a story script and a
   fact-check video the creator asked for print none.
6. `storycheck <answer.md | sid>`: STORY CHECK + the lines to rewrite / OK / "fine here" for an asked fact-check; always exit 0.
HYPE FIRST (Papa Tahibou TALL 2026-11-10: "the fact checker are making the videos boring ... if the niche have 3 fact check in the video only
use 2/3 ... everyone wanna be hyped not discouraged"):
7. factcheck_moments: "Confirmed." / "Reported." / "That is a rumour." / "every claim ... carries a label" are moments; news verbs,
   "officially", "according to Rockstar", the open question are not (in FR / ES / DE too); other niches' story words never;
   &gt; decoded; a script's narration only; moments_rate per 10 min (words / 150 when no minutes).
8. hype_budget: 1 competitor video with 3 moments in 15 min -> cap 3, hint 2-3; nothing -> HYPE_DEFAULT; theirs 0 -> at most 1;
   a catalogue's source + its channel's cached top uploads (6 at most); a GTA 6 Farm format -> studio.gta6.hype_sample (faked).
   Review 2026-11-10: a counter follows ITS competitor's count (3 in 30 min -> cap 3 for 30 min, the niche's median beside it);
   never the member's own channel (an Autopilot channel / a catalogue saved with source own) - the niche's winners in My feeds
   (faked) or the default. GTA 6 leak lines count ("the 2022 leak showed water physics", "la fuite de 2022").
9. The writer's FACT-CHECK BUDGET block (the rule + the measured numbers + the cap) in write / counter / short / tweak / similar /
   translate prompts, and for an ideas request's 3 A/B TEST SCRIPTS (their save: each variant's hype check + meta).
10. RESEARCH_PROMPT: a RUMOURS list, sources beyond official pages (no "Never a competitor's YouTube video"); a GTA 6 request gets
    a CREATOR SOURCES line from studio.gta6.creator_sources (faked; an error or None never stops it); creators files are never
    requests or research files.
11. A long RUMOURS list survives _facts_parts uncut (any order); RESEARCH NOTES + STORY_RULE + COUNTER_RULE say how rumours /
    official details are used.
12. save + storycheck: a guide-like stamped text -> HYPE CHECK + its moments + the one-step tweak with the cap, meta
    factcheck_moments; a hype script and an asked fact-check video stay quiet; the GTA 6 guide Papa Tahibou TALL recorded (when it is on this PC).
13. Docs: PLAYBOOK sections 1 / 6 / 8 / 10 / 12 / 14 (shorts get section 8's block too), the script-reaper skill's Script Reaper step, the module
    docstring, What's new's Fix entry among the fixes, in plain words."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, inspect, io, json, os, re, socket, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="yta_story_selftest_")
LAB = os.path.join(TMP, "script_lab")
os.environ["YTA_SCRIPT_LAB"] = LAB                                     # before studio.scripter is imported: every request lives here
os.environ["YTA_AUTOPILOT_DIR"] = os.path.join(TMP, "autopilot")
os.environ["YTA_NO_AUTOPILOT"] = "1"


def _no_net(*a, **k):
    raise RuntimeError("a network call in the story selftest")


socket.socket.connect = _no_net
socket.socket.connect_ex = _no_net
socket.create_connection = _no_net
socket.getaddrinfo = _no_net

from studio import scripter as SC                                      # noqa: E402

N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")


def cli(*args):
    env = dict(os.environ, YTA_SCRIPT_LAB=LAB, PYTHONIOENCODING="utf-8")
    p = subprocess.run([sys.executable, "-m", "studio.scripter", *args], cwd=ROOT, env=env, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=120)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


AUDIT = ("Claim one. The agency confirmed that the bolt failed. According to press reports, the inspector said so at the briefing. "
         "We found no primary source for that, and his own words were never published. Verdict: unsupported. Claim two. The record "
         "shows the crane was inspected in March. Press reports say it passed. We could not verify the date. Verdict: only reported. "
         "Claim three. A video says the operator was warned. The agency has not confirmed it, and we found no source that quotes "
         "the warning. Verdict: unverified. Claim four. The crane was eleven years old. That one is on the record.")
STORY = ("On Tuesday the chief inspector held up the bolt, sheared clean through. It had held the crane's jib for eleven years, "
         "through four winters on the harbour wall. Nobody on the quay that morning heard it go. They heard the jib. A sound like a "
         "door slamming in the sky, then forty tonnes of steel folding onto the cargo deck below. So here is the question the "
         "inspectors are chasing now. Did the bolt snap and drop the jib, or did the falling jib snap the bolt? Two different "
         "accidents, and the same broken metal fits both.")


def answer(title, narr):
    return (f"# {title}\nTITLES: a | b | c\nTHUMBNAIL: \"SHEARED\" | one bolt | a crane jib at dusk | circle: the bolt\nLENGTH: 1 min, "
            f"{len(narr.split())} words\n## SCRIPT\n{narr}\n## BEATS\n0:00 | hook | loop | the bolt\n## SOURCES TO CHECK\n- [ ] bolt | "
            f"http://x\n## DESCRIPTION\nx\n## TAGS\ncrane\n")


# HYPE FIRST (Papa Tahibou TALL 2026-11-10: "the fact checker are making the videos boring ... if the niche have 3 fact check in the video only
# use 2/3"). GUIDE = our GTA 6 guide's old voice (labels said as sentences, the "every claim" apparatus): 13 moments in 93 words.
GUIDE = ("Every claim in this video carries a label. Confirmed means Rockstar said it or showed it. Reported means a named outlet "
         "saw it. The map is bigger than anything Rockstar has built. Confirmed. Lucia starts the story in a prison office. Reported. "
         "A second city is coming after launch. Rumour. Online arrives later. That is a rumour. The PC date leaked in August. Treat "
         "it as a rumour. Insiders say the price is eighty dollars. Reportedly, reviews land the day before launch. Rockstar has not "
         "confirmed a PC version. That one is unverified.")
HYPE = ("Rockstar just confirmed the map, and it is the biggest they have ever built. Strauss confirmed the game is done. It's "
        "officially confirmed! According to Rockstar, Vice City is only the start. We don't know who the man in the red cap is yet, "
        "and that is the fun part. Dataminers found a casino in the files, and an insider claims it opens on day one.")   # 1 moment
THREE = ("Rockstar showed the beach at sunset. Reportedly, the map is twice the size of Los Santos. The trailer opens on a highway. "
         "An insider says a second city comes later. Lucia drives a red convertible. Dataminers found an online menu, but that is "
         "still a rumour. The camera flies over the swamp. ") + "The crowd on the beach dances. " * 30                  # 3 moments
STORYFILL = " " + "The camera flies over the swamp at sunset, past airboats and neon motels. " * 30


def cached(vid, text, minutes, title="Rival video", channel="Rival", uploads=None):
    """a YouTube source cached the way `fetch` leaves it (transcript.txt, meta.json with its real length, channel.json) - no network"""
    SC._w(SC.D("sources", vid, "meta.json"), {"title": title, "channel": channel, "duration": int(minutes * 60)})
    open(SC.D("sources", vid, "transcript.txt"), "w", encoding="utf-8").write(text)
    SC._w(SC.D("sources", vid, "channel.json"), {"median_views": 1000, "uploads": uploads or []})


def taken(kind, **args):
    """a request this console took (`next <rid>`): running, a console writer"""
    r = SC.new(kind, **args)
    SC.take(r["id"])
    SC.set_status(r["id"], "running", "Claude is writing", writer={"how": "console", "pid": os.getpid()})
    return SC._j(SC.D("requests", r["id"] + ".json"))


def swap(mod, name, fn):
    """mod.name = fn -> the undo (lane B's studio.gta6 functions are replaced for a check, never called for real)"""
    had, old = hasattr(mod, name), getattr(mod, name, None)
    setattr(mod, name, fn)

    def undo():
        if had:
            setattr(mod, name, old)
        elif hasattr(mod, name):
            delattr(mod, name)
    return undo


def quiet(fn, *a):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        res = fn(*a)
    return res, buf.getvalue()


def hype_first():
    from studio import gta6 as G
    winners = lambda rid=None: [{"id": "g1", "channel": "TGG", "title": "a", "minutes": 10, "moments": 1},       # 1.0 per 10 min
                                {"id": "g2", "channel": "Hollow", "title": "b", "minutes": 20, "moments": 0},    # 0.0
                                {"id": "g3", "channel": "GrandGecko", "title": "c", "minutes": 10, "moments": 3}]  # 3.0 -> median 1.0

    print("7. HYPE FIRST: the fact-check moment detector (Papa Tahibou TALL 2026-11-10)")
    ok(all(hasattr(SC, f) for f in ("factcheck_moments", "moments_rate", "hype_budget", "hype_check", "HYPE_RULE", "HYPE_TWEAK")),
       "scripter has factcheck_moments, moments_rate, hype_budget, hype_check and the one HYPE_RULE wording")
    for t in ("Confirmed.", "Reported.", "That is a rumour.", "Every claim in this video carries a label."):
        ok(SC.factcheck_moments(t) == [t], f"a fact-check moment: {t!r}")
    for t in ("Strauss confirmed the game is done.", "It's officially confirmed!", "According to Rockstar, the map is the biggest yet.",
              "We don't know who he is yet."):
        ok(SC.factcheck_moments(t) == [], f"hype, not a moment: {t!r}")
    for t in ("Mais bon, c'est qu'une rumeur.", "Pour l'instant c'est pas confirmé.", "Hay rumores de un segundo mapa.",
              "Es gibt Gerüchte über eine PC-Version."):
        ok(len(SC.factcheck_moments(t)) == 1, f"other languages count too: {t!r}")
    ok(SC.factcheck_moments("On ne sait pas encore qui il est. No sabemos quién es. Wir wissen noch nicht, wer er ist.") == [],
       "...and the open question is hype in every language")
    ok(SC.factcheck_moments("The fuel leak started at the base of the wing. In Greek myth, Medusa had snakes for hair. He printed "
                            "fake passports. The jury reached a verdict on Friday. She never said a word to anyone.") == [],
       "other niches' story words are no moments (a fuel leak, a myth, fake passports, a jury's verdict, never said a word)")
    for t in ("The 2022 leak showed water physics that blew everyone away.", "Leaked footage from 2022 showed the water physics in the swamp.",
              "The 2022 leak showed a working roof you could climb on the police station.", "A leaker claims you can repair your car at any garage.",
              "Leaked gameplay showed Lucia diving into the water from a pier.", "The leak showed the cop decks on the boats.",
              "La fuite de 2022 a montré Lucia dans un braquage.", "Les fuites de 2022 montraient déjà la ville."):
        ok(SC.factcheck_moments(t) == [t], f"a GTA 6 leak line is a moment, whatever else it names (review 2026-11-10): {t!r}")
    ok(SC.factcheck_moments("Water poured in through a leak in the hull. The bilge pumps could not keep up with the leak. The tanker leaked "
                            "oil for three days. The roof leaked every winter. Il y a une fuite de gaz dans le garage. Les braqueurs "
                            "prennent la fuite en voiture. Le suspect est en fuite.") == [],
       "...a physical leak next to the word (a leak in the hull, leaked oil, a roof that leaked, une fuite de gaz) and 'prendre la fuite' never")
    ok(SC.factcheck_moments("&gt;&gt; Reportedly, yeah. &gt;&gt; Fine.") == [">> Reportedly, yeah."], "a transcript's &gt; &lt; &amp; are decoded")
    md = answer("Hype", HYPE) + "\n## RESEARCH NOTES\nRUMOURS:\n- a second city | an insider | http://x\nUNVERIFIED:\n- a fake map\n"
    ok(len(SC.factcheck_moments(GUIDE)) == 13 and len(SC.factcheck_moments(md)) == 1,
       "a guide in the old stamped voice: 13 moments in 93 words; the hype script: 1 - its narration only (never its notes)")
    ok(SC.moments_rate("Rumour. " + "word " * 1499) == (1, 1.0) and SC.moments_rate("Rumour.", 2) == (1, 5.0),
       "moments_rate -> (moments, per 10 min); the minutes = words / 150 when not given")
    ok(not SC.factcheck_asked({"notes": SC.HYPE_TWEAK.format(cap=3, n=40)}),
       "the one-step hype tweak's own notes never count as a fact-check request")

    print("8. the fact-check budget: the competitors' count, or a little fewer")
    SC._w(SC.D("catalogs", "cat-hype", "catalog.json"), {"name": "GTA Hype", "niche": "gaming", "words_per_minute": 150, "topic_ideas": []})
    cached("Hy3momen_15", THREE, 15, "Their GTA 6 video", "Rival")
    b = SC.hype_budget(catalog="cat-hype", minutes=15, url="https://www.youtube.com/watch?v=Hy3momen_15")
    ok(b["n"] == 1 and b["per10"] == 2.0 and b["cap"] == 3 and b["hint"] == "2-3" and b["source"] == "the competitor's video"
       and b["videos"][0]["moments"] == 3 and b["videos"][0]["minutes"] == 15.0,
       f"1 competitor video with 3 moments in 15 min -> a 15-min script: cap 3, hint 2-3 ({b['per10']} per 10 min)")
    d = SC.hype_budget(catalog="cat-hype", minutes=15)
    ok(d["n"] == 0 and d["per10"] == SC.HYPE_DEFAULT == 1.0 and d["cap"] == 2 and d["hint"] == "1-2" and d["source"] == "the default"
       and d["videos"] == [], "no sample -> the default: 1.0 per 10 min -> cap 2 for 15 min, hint 1-2")
    ok("0.83" in inspect.getsource(SC).split("HYPE_DEFAULT = ", 1)[1][:300], "...HYPE_DEFAULT keeps the measurement it comes from (0.83)")
    cached("Hy0momen_20", "The crowd on the beach dances. " * 40, 20)
    z = SC.hype_budget(catalog="cat-hype", minutes=30, url="https://youtu.be/Hy0momen_20")
    ok(z["per10"] == 0 and z["cap"] == 1 and z["hint"] == "0-1", "theirs 0 -> at most 1 (cap 1, hint 0-1)")
    ups = [{"id": f"HySrcUp_{i:03d}", "title": f"upload {i}", "views": 1000 * (10 - i), "x_median": 10 - i} for i in range(1, 9)]
    SC._w(SC.D("catalogs", "cat-src", "catalog.json"), {"name": "Channel Hype", "niche": "gaming", "topic_ideas": [],
                                                       "source": {"url": "https://www.youtube.com/watch?v=HySrcVid_00", "channel": "TGG"}})
    cached("HySrcVid_00", THREE, 15, "Their source video", "TGG", uploads=ups)
    for u in ups[:7]:
        cached(u["id"], HYPE + STORYFILL[:300], 10, u["title"], "TGG")
    s = SC.hype_budget(catalog="cat-src", minutes=20)
    ok(s["n"] == 7 and [v["id"] for v in s["videos"]] == ["HySrcVid_00"] + [u["id"] for u in ups[:6]]
       and s["source"] == "this format's source channel (TGG)" and s["per10"] == 1.0 and s["cap"] == 2,
       "a catalogue: its source video + its channel's top uploads with a cached transcript (6 at most) -> their median")
    undo = swap(G, "hype_sample", winners)
    try:
        g = SC.hype_budget(catalog="gta6:before_you_play", minutes=30, rid="x")
        ok(g["n"] == 3 and g["per10"] == 1.0 and g["cap"] == 3 and g["hint"] == "2-3" and g["source"] == "the GTA 6 winners",
           "a GTA 6 Farm format: studio.gta6.hype_sample (the measured winners) -> median 1.0 -> cap 3 for 30 min")
        swap(G, "hype_sample", lambda rid=None: (_ for _ in ()).throw(RuntimeError("farm.json broken")))
        e = SC.hype_budget(catalog="gta6:before_you_play", minutes=30)
        ok(e["n"] == 0 and e["source"] == "the default", "...a broken GTA 6 sample never breaks the budget (the default)")
    finally:
        undo()
    # review 2026-11-10: a counter follows ITS competitor's count (Papa Tahibou TALL: "if the niche have 3 fact check in the video only use 2/3"),
    # never the niche's median where that video is one vote of 7 (the Learjet counter: cap 1 against Harlow's 3 in 32 min)
    lups = [{"id": f"HyLeadUp_{i:02d}", "title": f"lead upload {i}", "views": 1000 * (10 - i), "x_median": 10 - i} for i in range(1, 7)]
    SC._w(SC.D("catalogs", "cat-lead", "catalog.json"), {"name": "Crash Story", "niche": "aviation", "topic_ideas": [],
                                                        "source": {"url": "https://youtu.be/HyLeadSrc00", "channel": "Harlow"}})
    calm = "The crowd on the beach dances. " * 40                                                      # 0 moments
    cached("HyLeadSrc00", calm, 20, "Format source", "Harlow", uploads=lups)
    for u in lups:
        cached(u["id"], calm, 20, u["title"], "Harlow")
    cached("HyLead3in30", THREE, 30, "Their crash video", "Harlow")                                   # 3 moments in 30 min
    ld = SC.hype_budget(catalog="cat-lead", minutes=30, url="https://youtu.be/HyLead3in30")
    ok(ld["lead"] and ld["per10"] == 1.0 and ld["cap"] == 3 and ld["hint"] == "2-3" and ld["source"] == "the competitor's video"
       and ld["n"] == 8 and ld["niche_per10"] == 0.0 and ld["niche_source"] == "this format's source channel (Harlow)",
       f"a counter: the competitor's 3 moments in 30 min lead -> a 30-min counter gets cap 3, hint 2-3 (the niche's median "
       f"{ld['niche_per10']} stays beside it)")
    hl = SC.hype_line(dict(ld, found=5, moments=[], minutes=30.0, over=True))
    bb = SC._budget_block(ld, 30)
    ok("(budget 3: the competitor's video uses 1 per 10 min; the rest of the niche 0, measured on 7 more videos)" in hl
       and "MEASURED: the competitor's video (the one this script beats) uses 1 fact-check moment per 10 minutes (Harlow \"Their crash "
       "video\" 30 min: 3) - your cap follows it; the rest of the niche uses 0 per 10 minutes (the median of 7 more videos:" in bb
       and "YOUR CAP for this 30-minute script: at most 3 fact-check moments" in bb, "...the count line and the writer's MEASURED line say so")
    # review 2026-11-10: never the member's OWN channel (Autopilot learns a channel's format from its own best upload)
    from studio import autopilot as AP
    mine, rival = "UCownchannelHypeTest0001", "UCrivalchannelHypeTest01"
    ownups = [{"id": f"HyOwnUp_{i:03d}", "title": f"my upload {i}", "views": 1000, "x_median": 1.0} for i in range(1, 4)]
    for vid in ["HyOwnSrc_00"] + [u["id"] for u in ownups]:
        cached(vid, GUIDE * 3, 2, "my old stamped script", "My Own Channel", uploads=ownups if vid == "HyOwnSrc_00" else None)
        SC._w(SC.D("sources", vid, "meta.json"), dict(SC._j(SC.D("sources", vid, "meta.json")),
                                                     channel_url=f"https://www.youtube.com/channel/{mine}"))
    SC._w(SC.D("catalogs", "cat-own", "catalog.json"), {"name": "My format", "niche": "gaming", "topic_ideas": [],
                                                       "source": {"url": "https://youtu.be/HyOwnSrc_00", "channel": "My Own Channel"}})
    ok(SC.hype_budget(catalog="cat-own", minutes=12)["per10"] > 50, "(without a way to know it is theirs: their own stamped scripts are measured)")
    stp = os.path.join(os.environ["YTA_AUTOPILOT_DIR"], "state.json")
    st0 = open(stp, encoding="utf-8").read() if os.path.isfile(stp) else None                     # (this test's own Autopilot dir)
    SC._w(stp, {"channel": {"cid": mine, "link": f"https://www.youtube.com/channel/{mine}", "name": "My Own Channel"}})
    no_feeds = swap(AP, "niche_winners", lambda n=60, short=False, hide=True: [])                 # (never this PC's own My feeds)
    cached("HyNiche_001", THREE, 15, "A niche winner", "Rival")
    SC._w(SC.D("sources", "HyNiche_001", "meta.json"), dict(SC._j(SC.D("sources", "HyNiche_001", "meta.json")),
                                                           channel_url=f"https://www.youtube.com/channel/{rival}"))
    try:
        o = SC.hype_budget(catalog="cat-own", minutes=12)
        ok(mine in AP.own_cids() and o["n"] == 0 and o["source"] == "the default" and o["cap"] == 1,
           "a format learned from the member's own channel (an Autopilot channel): never measured on it - the default, cap 1 for 12 min")
        undo = swap(AP, "niche_winners", lambda n=60, short=False, hide=True: [{"id": "HyOwnUp_001", "cid": mine},
                                                                             {"id": "HyNiche_001", "cid": rival}, {"id": "NotCached01"}])
        try:
            o2 = SC.hype_budget(catalog="cat-own", minutes=15)
        finally:
            undo()
        ok(o2["n"] == 1 and o2["videos"][0]["id"] == "HyNiche_001" and o2["source"] == "the niche's winners in My feeds"
           and o2["per10"] == 2.0 and o2["cap"] == 3, "...with niche winners cached (My feeds): THEIR count (2 per 10 min -> cap 3 for 15 min)")
    finally:
        if st0 is None:
            os.remove(stp)
        else:
            open(stp, "w", encoding="utf-8").write(st0)
    try:
        SC._w(SC.D("catalogs", "cat-own", "catalog.json"), dict(SC._j(SC.D("catalogs", "cat-own", "catalog.json")),
                                                               source={"url": "https://youtu.be/HyOwnSrc_00", "own": True}))
        ok(SC.hype_budget(catalog="cat-own", minutes=12)["source"] == "the default",
           "...a catalogue saved from the member's own video (source own: Autopilot's own-upload format) is never measured either")
    finally:
        no_feeds()
    cr = taken("catalog", url="https://youtu.be/HyOwnSrc_00", own="1")
    ca = os.path.join(TMP, "own_cat.md")
    open(ca, "w", encoding="utf-8").write("```json\n" + json.dumps({"name": "Own Format", "structure": [{"beat": "hook", "share_pct": 100}]})
                                          + "\n```")
    ocid, _o = quiet(SC.save, cr["id"], ca)
    ok((SC._catalog(ocid) or {}).get("source", {}).get("own") is True, "...a catalogue request with own=1 saves source own")

    print("9. the writer's prompt: the FACT-CHECK BUDGET")
    cached("HyWrSrc_000", THREE, 15, "Format source", "TGG")
    SC._w(SC.D("catalogs", "cat-wr", "catalog.json"), {"name": "Hype Writer", "niche": "gaming", "topic_ideas": [],
                                                      "source": {"url": "https://www.youtube.com/watch?v=HyWrSrc_000", "channel": "TGG"}})
    w = taken("write", catalog="cat-wr", topic="GTA 6's map", minutes="20")
    pw = open(SC.build_prompt(w), encoding="utf-8").read()
    ok("FACT-CHECK BUDGET" in pw and SC.HYPE_RULE in pw and "YOUR CAP for this 20-minute script: at most 4 fact-check moments" in pw
       and "aim for 3-4" in pw and "this format's source video (TGG) use 2 fact-check moments per 10 minutes" in pw,
       "a write request's prompt: the FACT-CHECK BUDGET - the rule, what was measured (2 per 10 min), the cap 4 for 20 min")
    ok(pw.index("FACT-CHECK BUDGET") < pw.index("Answer in this exact layout") and "Notes from the creator: -\n\nAnswer in this exact layout" in pw,
       "...before the answer layout (the notes still sit right above it)")
    c = taken("counter", catalog="cat-hype", url="https://www.youtube.com/watch?v=Hy3momen_15", minutes="15")
    pc = open(SC.build_prompt(c), encoding="utf-8").read()
    ok("YOUR CAP for this 15-minute script: at most 3 fact-check moments" in pc and "aim for 2-3" in pc
       and "the competitor's video (the one this script beats) uses 2 fact-check moments per 10 minutes" in pc,
       "a counter: measured on the competitor's video (3 in 15 min -> 2-3)")
    ab = taken("ideas", catalog="cat-hype", angle="the GTA 6 map in one video", minutes="15")
    pab = open(SC.build_prompt(ab), encoding="utf-8").read()
    ok("3 A/B TEST SCRIPTS" in pab and "EACH OF THE 3 A/B SCRIPTS (HYPE FIRST" in pab and SC.HYPE_RULE in pab
       and "YOUR CAP for this 15-minute script: at most 2 fact-check moments" in pab
       and pab.index("EACH OF THE 3 A/B SCRIPTS") < pab.index("SCRIPT LAYOUT (for the 3 A/B scripts only)"),
       "an ideas request that may answer with 3 A/B TEST SCRIPTS: each gets the FACT-CHECK BUDGET (review 2026-11-10)")
    sh = taken("write", format="fact", topic="The GTA 6 map", seconds="40")
    ps = open(SC.build_prompt(sh), encoding="utf-8").read()
    ok("YOUR CAP for this 40-second short: at most 1 fact-check moment " in ps and "aim for 0-1" in ps
       and ps.index("FACT-CHECK BUDGET") < ps.index(SC.SHORTS_RULES[:40]), "a short's prompt holds it too (40 s: at most 1, aim for 0-1)")
    os.makedirs(SC.D("scripts", "11100000-hype-parent"), exist_ok=True)
    open(SC.D("scripts", "11100000-hype-parent", "script.md"), "w", encoding="utf-8").write(answer("Parent", GUIDE))
    SC._w(SC.D("scripts", "11100000-hype-parent", "meta.json"), {"title": "Parent", "kind": "write", "catalog": "cat-wr", "words": 3000})
    for kind, extra in (("tweak", {"notes": SC.HYPE_TWEAK.format(cap=4, n=13)}), ("similar", {}), ("translate", {"lang": "Spanish"})):
        pk = open(SC.build_prompt(taken(kind, script="11100000-hype-parent", **extra)), encoding="utf-8").read()
        ok("YOUR CAP for this 20-minute script: at most 4 fact-check moments" in pk and "aim for 3-4" in pk,
           f"a {kind} of a script: its catalogue's budget for its length (3,000 words = 20 min -> cap 4)")

    print("10. the researchers: good sources beyond the official pages, a RUMOURS list, the GTA 6 creators")
    rp = SC.RESEARCH_PROMPT
    ok("RUMOURS:" in rp and "- <claim> | <who claims it> | <URL>" in rp and "<R> rumours" in rp
       and rp.index("WRONG IN THE BRIEF:") < rp.index("RUMOURS:") < rp.index("UNVERIFIED:"),
       "RESEARCH_PROMPT: a RUMOURS list between WRONG IN THE BRIEF and UNVERIFIED; the reply line counts the rumours")
    ok("Never a competitor's YouTube video" not in rp and "NHHC" not in rp and SC.HYPE_SOURCES in rp and SC.HYPE_RELATIVES in rp
       and "facecam" in rp and "Never an AI summary as proof" in rp,
       "...its HOW: official first for numbers and dates, then creators' videos (facecam too), press, trackers, insiders; relatives too")
    ok("a forum / social post: a RUMOURS line only when a well-known dataminer, insider or creator" in rp
       and "else UNVERIFIED - never a claim line" in rp and "a forum / social post only ever as a RUMOURS line" not in rp
       and "UNVERIFIED:\n- <a claim nobody credible makes: a random post" in rp,
       "...a random forum / social post is UNVERIFIED (a RUMOURS line only from a named dataminer / insider / creator) - review 2026-11-10")
    ok("But a real person's scene, quote, words or feeling that only a creator claims is UNVERIFIED - never a RUMOURS line" in SC.HYPE_SOURCES
       and SC.HYPE_SOURCES in rp, "...and a real person's scene / quote / feeling only a creator claims stays UNVERIFIED (HYPE_SOURCES)")
    calls = []
    g6 = taken("write", catalog="gta6:before_you_play", topic="Everything before you play", minutes="32",
               notes="GTA 6 FARM format 'Everything Before You Play'. FACTS TO CHECK: - the launch date - the price")
    cs = SC.D("requests", f"{g6['id']}.creators.md")
    open(cs, "w", encoding="utf-8").write("# The top GTA 6 creators' newest videos on this topic\n")
    SC._w(SC.D("requests", f"{g6['id']}.creators.json"), [{"id": "v1", "channel": "TGG", "minutes": 12, "moments": 1}])
    undo = swap(G, "creator_sources", lambda rid, topic: (calls.append((rid, topic)), cs)[1])
    try:
        tx = [open(x["prompt"], encoding="utf-8").read() for x in SC.research(g6["id"])]
        ok(calls == [(g6["id"], "Everything before you play")] and tx and all("CREATOR SOURCES" in t and cs in t and "RUMOURS lines" in t
                                                                            and "facecam" in t for t in tx),
           "a GTA 6 Farm request: studio.gta6.creator_sources(rid, topic) -> a CREATOR SOURCES line for every researcher")
        nt = taken("write", catalog="cat-wr", topic="Another niche", minutes="10")
        tn = [open(x["prompt"], encoding="utf-8").read() for x in SC.research(nt["id"])]
        ok(len(calls) == 1 and all("CREATOR SOURCES" not in t for t in tn), "...never for another catalogue")
        swap(G, "creator_sources", lambda rid, topic: (_ for _ in ()).throw(RuntimeError("YouTube said no")))
        g7 = taken("write", catalog="gta6:map", topic="The map", minutes="16")
        rows7, said = quiet(SC.research, g7["id"])
        ok(rows7 and all("CREATOR SOURCES" not in open(x["prompt"], encoding="utf-8").read() for x in rows7) and "were not read" in said,
           "...an error there never stops the research (one plain line, no CREATOR SOURCES)")
        swap(G, "creator_sources", lambda rid, topic: None)
        g8 = taken("write", catalog="gta6:map", topic="The map again", minutes="16")
        ok(all("CREATOR SOURCES" not in open(x["prompt"], encoding="utf-8").read() for x in SC.research(g8["id"])),
           "...nothing read (None): no CREATOR SOURCES line")
    finally:
        undo()
    SC._w(SC.D("requests", f"{g8['id']}.creators.json"), {"videos": [{"id": "v2"}]})
    ok(all(isinstance(x, dict) and x.get("id") and x.get("kind") for x in SC.requests())
       and not any(".creators" in p for _k, _w_, p in SC.research_files(g6["id"])),
       "requests/<rid>.creators.md / .creators.json are never a request, a research or a facts file")

    print("11. the RUMOURS list reaches the writer whole")
    long_ = "".join(f"claim {i} about the Vice City map | {i} km | https://www.rockstargames.com/c{i}\n" for i in range(400))
    rum = "".join(f"- rumour {i} " + "y" * 280 + f" | dataminer {i} | https://x.com/r{i}\n" for i in range(30))   # a 9 KB list
    fa = os.path.join(TMP, "facts_rumours_first.md")
    open(fa, "w", encoding="utf-8").write("# Research 1/3\n" + long_ + "RUMOURS:\n" + rum + "WRONG IN THE BRIEF:\n- the brief says 2025 "
                                          "-> the date is 2026 | https://g\nUNVERIFIED:\n- an AI summary's price\n")
    body, wrong, cut = SC._facts_parts(fa)
    ok("rumour 0 " in body and "rumour 29 " in body and "an AI summary's price" in body and cut > 0 and "claim 0 about" in body
       and "claim 399 about" not in body and wrong == ["the brief says 2025 -> the date is 2026 | https://g"],
       "a long RUMOURS list stays WHOLE (only claim lines are cut) - in any order: here RUMOURS first, then WRONG, UNVERIFIED")
    fb = os.path.join(TMP, "facts_rumours_mid.md")
    open(fb, "w", encoding="utf-8").write("# Research 1/1\nmap size | twice Los Santos | https://r\nWRONG IN THE BRIEF:\n- the brief "
                                          "says 140 ft -> 135 ft | https://g\nRUMOURS:\n- a second city | an insider | https://x\n- online "
                                          "later | dataminers | https://y\nUNVERIFIED:\n- none\n")
    body2, wrong2, cut2 = SC._facts_parts(fb)
    ok(wrong2 == ["the brief says 140 ft -> 135 ft | https://g"] and cut2 == 0
       and SC.facts_list(body2, "RUMOURS") == ["a second city | an insider | https://x", "online later | dataminers | https://y"]
       and SC.facts_list(body2, "UNVERIFIED") == [], "the brief's mistakes stop at RUMOURS (a rumour is never one of them)")
    open(SC.D("requests", f"{w['id']}.facts_1.md"), "w", encoding="utf-8").write(open(fb, encoding="utf-8").read())
    pr = open(SC.build_prompt(SC._j(SC.D("requests", w["id"] + ".json"))), encoding="utf-8").read()
    rn = pr.split("## RESEARCH NOTES", 1)[1] if "## RESEARCH NOTES" in pr else ""
    top_ = rn.split("### Researcher")[0]
    ok(rn and "A RUMOURS line (claim | who claims it | URL)" in rn and "use it AS a rumour" in rn and "within the FACT-CHECK BUDGET" in rn
       and "the hottest first" in rn and "a second city | an insider | https://x" in rn and "a second city" not in top_
       and "An UNVERIFIED line is never stated as fact" in rn and pr.index("FACT-CHECK BUDGET") < pr.index("## RESEARCH NOTES"),
       "RESEARCH NOTES: RUMOURS lines usable as rumours (who claims it, in the flow) within the budget above, hottest first")
    ok("HYPE FIRST" in SC.STORY_RULE and "FACT-CHECK BUDGET" in SC.STORY_RULE and "A RUMOURS line is used AS a rumour" in SC.STORY_RULE
       and "The open question / theory is hype, not a fact-check" in SC.STORY_RULE and "HYPE CHECK" in SC.STORY_RULE,
       "STORY_RULE: HYPE FIRST + the budget + how RUMOURS lines are used + the open question is hype")
    ok("a detail their video SHOWS from an official source" in SC.COUNTER_RULE and "the maker's own post" in SC.COUNTER_RULE
       and "a real person's scene, quote, number or feeling still only from the RESEARCH NOTES" in SC.COUNTER_RULE
       and "never mention it or its claims" in SC.COUNTER_RULE,
       "COUNTER_RULE: an official detail their video shows may be used once checked; a person's details only from the notes")

    print("12. storycheck + save: HYPE CHECK and the one-step rewrite")
    undo = swap(G, "hype_sample", winners)
    try:
        gr = taken("write", catalog="gta6:before_you_play", topic="Everything before you play", minutes="2")
        ga = SC.D("requests", f"{gr['id']}.answer.md")
        open(ga, "w", encoding="utf-8").write(answer("GTA 6: Everything Before You Play", GUIDE))
        gsid, out = quiet(SC.save, gr["id"], ga)
        gm = SC._j(SC.D("scripts", gsid, "meta.json")) or {}
        ok("fact-check moments: 13 in ~0.6 min (budget 1: the GTA 6 winners use 1 per 10 min, measured on 3 videos)" in out,
           "save prints the count against the budget (the GTA 6 winners)")
        ok("HYPE CHECK: 13 fact-check moments" in out and f"new tweak script={gsid}" in out and SC.HYPE_TWEAK.format(cap=1, n=13) in out
           and "  - Confirmed means Rockstar said it or showed it." in out and "STORY CHECK" in out,
           "a guide in the old voice: HYPE CHECK + its moments + the one-step tweak with the cap (and the story check - no exemption)")
        ok(gm.get("factcheck_moments") == {"n": 13, "cap": 1, "per10": 1.0, "source": "the GTA 6 winners"} and gm.get("request") == gr["id"]
           and SC._j(SC.D("requests", gr["id"] + ".json"))["status"] == "done",
           "meta keeps factcheck_moments {n, cap, per10, source}; a warning, never a refusal: the script is saved")
        hr = taken("write", catalog="gta6:before_you_play", topic="The map", minutes="3")
        ha = os.path.join(TMP, "hype.md")
        open(ha, "w", encoding="utf-8").write(answer("The Map Is Huge", HYPE + STORYFILL))
        _hs, out2 = quiet(SC.save, hr["id"], ha)
        ok("fact-check moments: 1 in ~3 min (budget 1:" in out2 and "HYPE CHECK" not in out2 and "STORY CHECK" not in out2,
           "a hype script within its budget: the count line only")
        fr = taken("write", catalog="gta6:before_you_play", topic="Fact check: 13 viral GTA 6 claims", minutes="2")
        _fs, out3 = quiet(SC.save, fr["id"], ga)
        ok("fact-check moments: 13" in out3 and "HYPE CHECK" not in out3 and "STORY CHECK" not in out3,
           "a fact-check video the creator asked for: no HYPE CHECK (nor STORY CHECK)")
        abr = taken("ideas", catalog="gta6:before_you_play", angle="Everything before you play in one video", minutes="2")
        aba = SC.D("requests", f"{abr['id']}.answer.md")
        open(aba, "w", encoding="utf-8").write("RECOMMENDED: B - the hype one\n=== VARIANT A ===\n" + answer("Variant A", GUIDE)
                                               + "\n=== VARIANT B ===\n" + answer("Variant B", HYPE + STORYFILL)
                                               + "\n=== VARIANT C ===\n" + answer("Variant C", GUIDE))
        absid, out4 = quiet(SC.save, abr["id"], aba)
        am = [SC._j(SC.D("scripts", x, "meta.json")) or {} for x in absid]
        ok(len(absid) == 3 and f"variant A ({absid[0]}): fact-check moments: 13 in ~0.6 min (budget 1:" in out4
           and f"variant B ({absid[1]}): fact-check moments: 1 in ~3 min (budget 1:" in out4 and out4.count("HYPE CHECK: 13 fact-check") == 2
           and f"new tweak script={absid[0]}" in out4 and f"new tweak script={absid[1]}" not in out4
           and [m.get("factcheck_moments", {}).get("n") for m in am] == [13, 1, 13] and all(m.get("request") == abr["id"] for m in am),
           "3 A/B TEST SCRIPTS: each saved variant gets the count, a HYPE CHECK when over (+ its one-step tweak) and meta "
           "factcheck_moments (review 2026-11-10)")
    finally:
        undo()
    code, out = cli("storycheck", gsid)
    ok(code == 0 and "fact-check moments: 13 in ~0.6 min (budget 1:" in out and "HYPE CHECK" in out and f"new tweak script={gsid}" in out
       and "  - Treat it as a rumour." in out, "storycheck <sid>: the count, HYPE CHECK, the moments to cut and the one-step tweak (exit 0)")
    code, out = cli("storycheck", ga)
    ok(code == 0 and "HYPE CHECK" in out and "Cut the lines below to 1 at most" in out and "new tweak" not in out,
       "storycheck <answer.md> before the save: HYPE CHECK + the lines to cut")
    code, out = cli("storycheck", _fs)
    ok(code == 0 and "fine here: the creator asked for a fact-check / debunk video" in out and "HYPE CHECK" not in out,
       "storycheck on the fact-check video the creator asked for: fine here")
    real = os.path.join(ROOT, "script_lab", "scripts", "11051727-gta-6-in-2-weeks-everything-you-", "script.md")
    if os.path.isfile(real):
        code, out = cli("storycheck", real)
        m = re.search(r"fact-check moments: (\d+) in ~(\d+) min \(budget (\d+):", out)
        ok(code == 0 and "HYPE CHECK" in out and m and int(m.group(1)) >= 30 and int(m.group(3)) <= 4,
           f"the GTA 6 guide Papa Tahibou TALL recorded (11-05): HYPE CHECK ({m.group(0) if m else out[:200]})")
    else:
        print("  --  skipped: the GTA 6 guide (script_lab/scripts/11051727-...) is not on this PC")
    doc = SC.__doc__ or ""
    ok("HYPE CHECK" in doc and "RUMOURS" in doc and "creator_sources" in doc and "FACT-CHECK" in doc and "the GTA 6 Farm no" in doc,
       "the module docstring: storycheck's HYPE CHECK + budget, the researchers' RUMOURS and sources, the GTA 6 creators")


def main():
    print("1. audit_voice")
    a_av, a_top = SC.audit_voice(answer("Audit", AUDIT))
    s_av, _s = SC.audit_voice(answer("Story", STORY))
    ok(a_av >= 3 * SC.AUDIT_MAX and s_av < 3, f"an audit paragraph scores far above AUDIT_MAX ({a_av}), a story paragraph near 0 ({s_av})")
    ok(dict(a_top).get("verdict") == 3 and dict(a_top).get("claim") == 4, f"...and names its most used words ({a_top})")
    ok(SC.audit_voice("## SOURCES TO CHECK\n- [ ] claim verdict reported according to\n## SCRIPT\n" + STORY)[0] == s_av
       or SC.audit_voice(answer("Story", STORY) + "\n## RESEARCH NOTES\nclaim | verdict | reported | according to\n")[0] == s_av,
       "only the narration counts (SOURCES TO CHECK / RESEARCH NOTES never do)")
    worst = SC.audit_lines(answer("Audit", AUDIT))
    ok(worst and worst[0][0] >= 2 and all(worst[i][0] >= worst[i + 1][0] for i in range(len(worst) - 1)), "audit_lines: the worst sentences first")
    src = inspect.getsource(SC)
    ok("AUDIT_MAX = 8.0" in src and "32 competitor transcripts" in src and "0-2.7" in src, "AUDIT_MAX keeps the measurement it comes from")

    print("2. factcheck_asked")
    for t, want in (("make a fact-check video of the viral claims", True), ("debunk the 5 myths about it", True),
                    ("10 claims tested", True), ("less fact checking, more story", False),
                    ("the script agent is doing way too much at fact checking", False),
                    ("story first, without the fact-check voice", False), ("the crash, minute by minute", False), ("", False)):
        ok(SC.factcheck_asked({"notes": t}) is want, f"notes {t!r} -> {want}")
    ok(not SC.factcheck_asked({"catalog": "gta6:daily_news"})
       and SC.factcheck_asked({"catalog": "gta6:daily_news", "topic": "Fact check: the GTA 6 map leak"}),
       "a GTA 6 Farm format is NO LONGER exempt (Papa Tahibou TALL 2026-11-10: its labels made the videos boring); a fact-check topic still is")
    ok(not SC.factcheck_asked({"notes": "GTA 6 FARM format. Stay within the format's fact-check budget, the fact-check moments "
                                        "the winners use"}),
       "...'the format's fact-check budget' / 'fact-check moments' name the HYPE FIRST rule - never a request for a fact-check video")
    # review 2026-11-10: a complaint about fact-checks is never an ask (it switched both checks off) - only an ASK's shape counts
    for t in ("fact checks killed retention on my last GTA video - hype first", "Fact checks are boring - keep it hype",
              "My viewers hate fact checks.", "the fact checker are making the videos boring", "fact-check videos are boring",
              "no more fact checks", "my viewers are tired of fact-check videos", "The Myth of Medusa", "Rockstar debunks the delay rumour",
              "GTA 6: From Rumour to Release", "Vice City: Everything Confirmed"):
        ok(not SC.factcheck_asked({"notes": t}), f"a complaint / a story / a news line is no ask: {t!r}")
    for k in ("HYPE_RULE", "HYPE_SOURCES", "HYPE_RELATIVES", "STORY_RULE", "COUNTER_RULE"):
        ok(not SC.factcheck_asked({"notes": getattr(SC, k)}), f"...nor the rule text {k} ('fake / myth', 'unless ... a fact-check video')")
    for t in ("Is This GTA 6 Rumour True? Checked", "Rumour check", "Leak or fake?", "GTA 6 Rumours That Turned Out True",
              "The Biggest GTA 6 Hoaxes of All Time", "Every GTA 6 Map Rumour, Checked", "GTA 6 Fan Theories: Right or Wrong?",
              "10 Years of GTA 6 Predictions, Checked", "GTA 6 myths busted", "Debunking the 10 biggest GTA 6 rumours",
              "The GTA 6 trailer, fact-checked", "Vrai ou faux : les rumeurs GTA 6"):
        ok(SC.factcheck_asked({"topic": t}), f"the Farm's own check topics ask for one (their rumours ARE the subject): {t!r}")
    from studio import gta6 as G
    _notes0 = G.notes
    G.notes = lambda: "- 2026-11-10: fact checks killed retention on my last GTA video - hype first"   # a `gta6 notes --add` lesson
    try:
        gw = G.write("before_you_play", topic="GTA 6 launch guide", minutes=31)
        gf = G.write("before_you_play", topic="Fact check: the 10 viral GTA 6 claims", minutes=31)
    finally:
        G.notes = _notes0
    ok("fact checks killed retention" in gw["args"]["notes"] and not SC.factcheck_asked(gw["args"]) and SC.factcheck_asked(gf["args"]),
       "a GTA 6 write: the member's standing notes (a lesson about fact checks) never exempt it; an asking topic still does")
    ap = ("CHANNEL AUTOPILOT - this video is for the member's channel X. Title words this channel's viewers click: myths, fake. Winning "
          "titles in the niche (their SHAPE only, never copy): 10 Shark Myths Debunked | Real or Fake? The member's own notes: make "
          "fact-check videos of every leak PUBLISH KIT: # = the main title")
    nw = ("TODAY'S GTA 6 NEWS - write ONLY about these stories\nFACTS TO CHECK:\n- Rockstar debunks GTA 6 delay rumour (x) - http://x\n"
          "- Fact check: GTA 6 price (y) - http://y")
    ok(not SC.factcheck_asked({"topic": "the subject of this proven winner", "notes": ap}) and not SC.factcheck_asked({"notes": nw})
       and SC.factcheck_asked({"notes": "ANGLE: Fact check: the 5 viral GTA 6 leaks FACTS TO CHECK: - the date"}),
       "...nor Channel Autopilot's brief (measured title words, the niche's titles, standing notes) or FACTS TO CHECK headlines; an ANGLE asks")

    print("3. the researchers bring story material")
    ok("Bring the STORY material of your share" in SC.RESEARCH_PROMPT and 'quote | <who>: "<exact words>" | URL' in SC.RESEARCH_PROMPT
       and "scene | <what it shows> | URL" in SC.RESEARCH_PROMPT, "RESEARCH_PROMPT: scenes, exact quotes, human details - same layout")
    ok("WRONG IN THE BRIEF:" in SC.RESEARCH_PROMPT and "UNVERIFIED:" in SC.RESEARCH_PROMPT, "...and its WRONG / UNVERIFIED lists stay")

    print("4. the writer's prompt")
    SC._w(SC.D("catalogs", "cat-story", "catalog.json"), {"name": "Chain Of Choices Autopsy", "niche": "aviation", "topic_ideas": []})
    vid = "Qx9876543_b"
    SC._w(SC.D("sources", vid, "meta.json"), {"title": "The NEW Evidence in the Crane Collapse", "channel": "Rival", "duration": 1800})
    SC._w(SC.D("sources", vid, "channel.json"), {"uploads": []})
    open(SC.D("sources", vid, "transcript.txt"), "w", encoding="utf-8").write("the investigators have now confirmed " * 40)
    ctr = SC.new("counter", catalog="cat-story", url=f"https://www.youtube.com/watch?v={vid}", minutes="18")
    SC.take(ctr["id"])
    SC.set_status(ctr["id"], "running", "Claude is writing", writer={"how": "console", "pid": os.getpid()})
    plain = open(SC.build_prompt(SC._j(SC.D("requests", ctr["id"] + ".json"))), encoding="utf-8").read()
    ok("the same story told better" in plain and SC.COUNTER_RULE in plain and "never mention it or its claims" in plain
       and "every video stands alone" in plain and "Investigation update" in plain,
       "a long-form counter: the same story told better + COUNTER_RULE (never mention their video, every video stands alone)")
    ok("fixes its weak spots" not in plain, "...the old 'fixes its weak spots' task is gone (it turned counters into rebuttals)")
    ok("it is never the source of a fact" in SC.COUNTER_RULE and "comes from the RESEARCH NOTES" in SC.COUNTER_RULE,
       "...their transcript shows the beats, never the source of a fact")
    rp = [open(x["prompt"], encoding="utf-8").read() for x in SC.research(ctr["id"])]
    tr = SC.D("requests", f"{ctr['id']}.their_story.md")              # (its transcript between the UNTRUSTED DATA markers - C-02)
    ok(rp and all("THEIR STORY - to check, never as proof" in t and tr in t and "never lines about their video" in t for t in rp)
       and "the investigators have now confirmed" in open(tr, encoding="utf-8").read(),
       "a counter's researchers check the facts behind the competitor's strongest moments (its transcript on this PC, a copy "
       "between the UNTRUSTED DATA markers)")
    ok(all("a claim only their video makes = UNVERIFIED (our viewers never hear about their video, so it is never a RUMOURS line" in t
           and "a datamine / insider claim their video cites = a RUMOURS line naming that dataminer / insider, once you find it outside" in t
           and "a claim only a creator / insider makes = a RUMOURS line (who claims it); claimed by nobody" not in t for t in rp),
       "...a claim only THEIR video makes stays UNVERIFIED - never a RUMOURS line (the 2026-11-08 failure: a father's press conference, "
       "a dash-cam); a datamine / insider it cites = a RUMOURS line naming them once found outside it (review 2026-11-10)")
    vid2 = "Qx9876543_c"
    SC._w(SC.D("sources", vid2, "meta.json"), {"title": "Another Rival Video", "channel": "Rival"})
    c2 = SC.new("counter", catalog="cat-story", url=f"https://youtu.be/{vid2}", minutes="10")
    SC.take(c2["id"])
    SC.set_status(c2["id"], "running", "Claude is writing", writer={"how": "console", "pid": os.getpid()})
    ok(all("THEIR STORY" not in open(x["prompt"], encoding="utf-8").read() for x in SC.research(c2["id"])),
       "...only when its transcript is on this PC (none cached: no such line)")
    open(SC.D("requests", f"{ctr['id']}.facts_1.md"), "w", encoding="utf-8").write(
        "# Research 1/3\njib length | 42 m | https://x\nquote | inspector: \"sheared clean through\" | https://y\n"
        "WRONG IN THE BRIEF:\n- none\nUNVERIFIED:\n- the operator was warned\n")
    pr = open(SC.build_prompt(SC._j(SC.D("requests", ctr["id"] + ".json"))), encoding="utf-8").read()
    rn = pr.split("## RESEARCH NOTES", 1)[1] if "## RESEARCH NOTES" in pr else ""
    ok(rn and SC.STORY_RULE in rn and "THEY ARE NOT ITS SUBJECT" in rn and "storycheck" in rn,
       "RESEARCH NOTES carry STORY_RULE (not its subject; storycheck before the save)")
    ok("STORY COLOUR IS FACT TOO" in rn and "never from a competitor's transcript" in rn and "no made-up dialogue" in rn
       and "less than thirty seconds\" stays that" in rn,
       "...and story colour is fact too: no scene / quote / number from a competitor's transcript or invented (2026-11-08 test)")
    ok("leave it out - only a claim viewers have surely heard gets ONE short clause, once" in rn
       and "say plainly that it is unverified" not in rn, "an UNVERIFIED line: left out, one clause only for what viewers surely heard")
    ok("never contradict them" in rn and "SOURCES TO CHECK stays SHORT" in rn and "within about 8 %" in rn
       and "sheared clean through" in rn, "...the older rules and the researchers' lines (a quote too) are all still in")
    bp = inspect.getsource(SC.build_prompt)
    ok("Never mention their short" in bp and "simply tell it" in bp, "a SHORT counter never answers the competitor's claims either")

    print("5. save")
    pa, ps, pf = (os.path.join(TMP, n) for n in ("audit.md", "story.md", "asked.md"))
    open(pa, "w", encoding="utf-8").write(answer("Ten Claims About the Crane", AUDIT))
    open(ps, "w", encoding="utf-8").write(answer("The Bolt That Held for Eleven Years", STORY))
    open(pf, "w", encoding="utf-8").write(answer("Crane Collapse: Ten Claims Fact-Checked", AUDIT))

    def saved(path, **kw):
        r = SC.new("write", catalog="cat-story", minutes="1", **kw)
        SC.take(r["id"])
        SC.set_status(r["id"], "running", "Claude is writing", writer={"how": "console", "pid": os.getpid()})
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            sid = SC.save(r["id"], path)
        st = SC._j(SC.D("requests", r["id"] + ".json"))["status"]
        return sid, buf.getvalue() + f"\n[status {st}]"

    sid_a, out_a = saved(pa, topic="The crane collapse")
    meta_a = SC._j(SC.D("scripts", sid_a, "meta.json"))
    ok("STORY CHECK: this reads like a fact-check, not a story" in out_a and f"new tweak script={sid_a}" in out_a
       and SC.STORY_TWEAK in out_a, "an audit-voice script: STORY CHECK + the one-step tweak with the story-first notes")
    ok(meta_a.get("audit_voice", 0) >= SC.AUDIT_MAX, f"...and meta keeps audit_voice ({meta_a.get('audit_voice')})")
    ok("[status done]" in out_a and os.path.exists(SC.D("scripts", sid_a, "script.md")), "...the save itself still goes through (a warning, never a refusal)")
    sid_s, out_s = saved(ps, topic="The crane collapse")
    ok("STORY CHECK" not in out_s and SC._j(SC.D("scripts", sid_s, "meta.json")).get("audit_voice", 9) < 3, "a story script: no STORY CHECK")
    sid_f, out_f = saved(pf, topic="The crane collapse", notes="make it a fact-check video: test the 10 viral claims")
    ok("STORY CHECK" not in out_f, "a fact-check video the creator asked for: no STORY CHECK")
    ok(not SC.factcheck_asked({"notes": SC.STORY_TWEAK}), "the one-step tweak's own notes never count as a fact-check request")

    print("6. storycheck")
    code, out = cli("storycheck", pa)
    ok(code == 0 and "STORY CHECK" in out and " x  " in out and "Verdict" in out,
       "storycheck <answer.md>: STORY CHECK + the sentences to rewrite (exit 0)")
    code, out = cli("storycheck", sid_s)
    ok(code == 0 and "story check OK" in out, "storycheck <sid> on a story script: OK")
    code, out = cli("storycheck", sid_f)
    ok(code == 0 and "fine here" in out, "storycheck <sid> on a fact-check the creator asked for: fine here")
    code, out = cli("storycheck", "no-such-script")
    ok(code != 0 and "no answer file or script" in out, "storycheck on nothing: said plainly")

    hype_first()

    print("13. docs")
    pb = open(os.path.join(ROOT, "library", "script_playbook", "PLAYBOOK.md"), encoding="utf-8").read()
    s8 = pb[pb.index("## 8. "):pb.index("## 9. ")]
    ok("**Facts without the fact-check voice**" in s8 and "Every video stands alone" in s8 and "0-3 fact-check words per 1,000" in s8,
       "PLAYBOOK 8: Facts without the fact-check voice (stands alone, the measured 0-3)")
    ok("11. Story first, facts underneath" in pb and "**Investigation update / \"new evidence\"**" in pb
       and "Attribute every claim to a source." not in pb and "Minute one is the event, never the registry" in pb
       and "name the suspects early" in pb, "PLAYBOOK 1 + 6: story first, the Investigation update skeleton, no 'attribute every claim'")
    ok("Story colour is fact too" in s8 and "a new reveal every 60-90 s" in pb and "Every callback points at something the script really said" in pb,
       "PLAYBOOK 7 + 8: a reveal every 60-90 s, honest callbacks, story colour is fact too (the judges' and the auditor's findings)")
    ok("Never build a case the investigators have not made" in s8 and "No paperwork in the narration" in s8 and "A comparison is a fact too" in s8
       and "Never a cause, blame or chain of mistakes" in SC.STORY_RULE and "never as a roll-call" in SC.STORY_RULE,
       "PLAYBOOK 8 + STORY_RULE: no case the investigators did not make, no paperwork / roll-calls, comparisons checked (test round 2)")
    ok("11. A counter is never a rebuttal" in pb and "12. Nothing new since their video?" in pb and "never point at their mistake" in pb,
       "PLAYBOOK 10: a counter is never a rebuttal")
    ok("target 30 of 34" in pb and "Story (2): 33" in pb and "Turn a story into an audit" in pb, "PLAYBOOK 12 + 14: the story checks, the audit is forbidden")
    ok("Facts without the fact-check voice" in SC._playbook(True) and "Turn a story into an audit" in SC._playbook(True),
       "shorts writers get section 8's block and the never-do line too")
    ok("never a competing YouTube" in SC.HYPE_SOURCES and "never a competing YouTube channel" in pb
       and "name who found it / the official source" not in SC.HYPE_SOURCES,
       "a creator's find is told through the original speaker, never by naming a competing channel (2026-11-10 test: 'Rob Nelson told TGG')")
    from tools._docs import docs_section            # CLAUDE.md + the .claude/skills (this section: the script-reaper skill)
    sec = docs_section("## Script Reaper")
    ok("storycheck" in sec and "STORY CHECK" in sec, "the docs' Script Reaper steps: the story check before the save")
    ok("storycheck <answer.md | sid>" in (SC.__doc__ or ""), "the module docstring lists storycheck")
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    ids = [e["id"] for e in wn]
    e = wn[ids.index("2026-11-08-story-first-scripts")] if "2026-11-08-story-first-scripts" in ids else {}
    fix = min([i for i, x in enumerate(wn) if str(x.get("title", "")).startswith(("Fix:", "Fixes:"))] or [len(wn)])
    ok(e and e["title"].startswith("Fix:") and ids.index(e["id"]) >= fix and e["items"] and e["try"] and len(set(ids)) == len(ids)
       and not any(x in json.dumps(e) for x in (".py", "studio.", "PLAYBOOK", "AUDIT", "storycheck")),
       "What's new: a plain-words Fix entry among the fixes (below every feature)")
    print(f"ALL OK ({N[0]} checks)")


if __name__ == "__main__":
    main()
