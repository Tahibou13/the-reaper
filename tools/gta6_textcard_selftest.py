"""No full-screen text card where footage should be in a GTA 6 video (a member's video, Skool DM 2026-11-15, before the Nov 19
launch: "Most GTA 6 videos exaggerate from here on" in big white letters on a grey / orange glow, no footage).

How it got there: `studio.gta6 place` puts the official moment on every GTA line it matches (MATCH); a line it cannot match goes
to the footage search, and when that finds nothing the entry says "nothing found" - the renderer then draws the line's own words
as a full-screen card (hf_build's no-footage card), and the hard-miss step's last tier is a plain text card too. Papa Tahibou TALL's rule:
never a text-card fallback - the photo of the exact thing first; in a GTA 6 video the official trailer / screenshot / gameplay of
that moment. Now:

    .venv\\Scripts\\python.exe tools\\gta6_textcard_selftest.py      -> "ALL OK (N checks)" or the first failed check

1. the fetch's end (studio.fetch._finish -> _gta_gaps -> studio.gta6.place gaps=True): every GTA line the search found nothing
   for gets the official moment of its line, else the closest official one, else a calm establishing moment of GTA 6 - a still
   (or a clip), never violent, never a title card, never the moment of the shot beside it; a news line (its article - never a
   trailer shot), a line about GTA 5 (never a GTA 6 shot), a plan card (a chapter by design) and every shot with footage are left
   as they were; `python -m studio.gta6 place <slug> --gaps` does the same by hand
2. the hard-miss step (studio.review hardmiss): a GTA 6 video's hard misses get the official moment of their line FIRST (a shot
   with no footage at all: the closest official still) - never the moment the review refused; the rest go to fill and the agent,
   whose prompt names the official moment and the member's own gameplay and asks for NO text card; `review cards` refuses a text-
   card row on a GTA 6 shot that has a clip (a card only on a real title / chapter line by design)
3. the plan's statement title: Game Hype's gh_title is for a real title (a date, the video's title, a chapter's name) over the
   shot's own footage - never a narration line made into a card; the gta6-farm and make-video skills say the same
4. (2026-11-15 review) the assembly line: a GTA line the fetch finds nothing for gets its official moment DURING the fetch, before
   its entry is saved (one lane and several) - the line reviews the moment, never the card; the line's hard step runs the tier
   beside its own running fetch (a by-hand place is still refused then); one place of a video at a time across processes
5. (2026-11-15 review) the tier writes only the shots it fills: a graphics merge (plan.json) and the line's fill (sources.json)
   written while it cuts both stay
6. (2026-11-15 review) a member with their own GTA 6 gameplay and no official pack (the page never downloads it then): a line
   nothing fits gets a calm moment of their own gameplay - never a violent / dark one, never a text card
7. (2026-11-15 review 2) a news line is what its plan says (an article / post / source-tag template, a website page, a search
   naming the news or its outlet) - a story line whose search says "interview", "report" or "post" (Lucia's parole interview,
   the police report scene, an in-game social media post) gets its official moment like any GTA line; a news line that names a
   GTA 6 place or character and finds nothing gets a calm official moment of it; the other news lines are left as they were
8. (2026-11-15 review 3) a real news line whose search says trailer / gameplay ("IGN article GTA 6 trailer 2 views record",
   "Kotaku report GTA 6 gameplay reveal", "GTA 6 trailer 3 release date news") is still a news line - no trailer shot before
   the fetch or at its end, its article / tweet is searched; the game's own world (in-game, a cutscene, the trailer's news banner /
   anchor) and the story lines (Lucia's prison interview) are no news
9. (2026-11-15 review 3) What's new: one GTA 6 text-card entry, and it names the exception - a news line shows its article or post
   (and can still end as a card when that is not found)
10. (2026-11-16 review 4) a real news line whose search says news itself ("GTA 6 trailer 3 news", "GTA 6 gameplay news"), its
   outlet ("Fox News segment GTA 6", "GTA 6 TV news report") or a report / interview / post that names no GTA 6 character, place or
   scene ("Dan Houser interview", "GTA 6 delay report", "Rockstar Games X post") gets no pack moment before the fetch or at its
   end; Lucia's prison interview, the police report scene, the trailer's news banner / anchor / TV news segment stay the game's
No network, no picture-check model: a fake official pack (a 12-s test video + 8 described moments) in a temp folder; this PC's
own GTA 6 pack, gameplay, notes and projects are never read or written."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, inspect, io, json, os, re, shutil, socket, subprocess, sys, tempfile, time, types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ["YTA_NO_GATE"] = "1"
os.environ["YTA_SCRIPT_LAB"] = tempfile.mkdtemp(prefix="yta_gtatc_lab_")
TMP = tempfile.mkdtemp(prefix="yta_gta6_textcard_selftest_")


def _no_net(*a, **k):
    raise RuntimeError("a network call in the GTA 6 text-card selftest")


socket.socket.connect = _no_net
from studio import gta6 as G6, review as R, fetch as F, styles as STY   # noqa: E402

N = [0]


def ok(cond, what, more=""):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}" + (f"\n{more}" if more else ""))
    print(f"  ok  {what}")


def quiet(fn, *a, **k):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        r = fn(*a, **k)
    return r, out.getvalue()


# ---------------------------------------------------------------- a fake official pack: trailer2 = a 12-s test video, 8 moments
off = {o["name"]: o for o in G6.farm()["official"]}
MOMENTS = [
    (0.0, 1.4, "Lucia in an orange prison jumpsuit walks out of the prison gate", ["prison", "jumpsuit", "orange"], {"who": ["lucia"]}),
    (1.4, 2.8, "Aerial view of the Vice City skyline at pink sunset with palms", ["skyline", "aerial", "sunset", "city", "palms"],
     {"place": "vice_city"}),
    (2.8, 4.2, "A police cruiser parked by a mural wall, an officer beside it", ["police", "cruiser", "mural", "officer"], {}),
    (4.2, 5.6, "Gunfight on a rooftop, a man firing a pistol at a man", ["gun", "shooting", "rooftop"], {"violence": 2}),
    (5.6, 7.0, "GRAND THEFT AUTO VI title card on black", ["title", "logo", "text"], {"text": True, "dark": True}),
    (7.0, 8.4, "A speedboat races through the Leonida Keys at noon", ["boat", "speedboat", "keys", "sea"], {"place": "leonida_keys"}),
    (8.4, 9.8, "Beach crowd at Vice Beach, people in swimwear under umbrellas", ["beach", "crowd", "umbrella"], {"place": "vice_city"}),
    (9.8, 11.2, "A muscle car drifts through a neon-lit downtown street at night", ["car", "street", "night", "neon"], {})]
os.makedirs(os.path.join(TMP, "media")); os.makedirs(os.path.join(TMP, "cat")); os.makedirs(os.path.join(TMP, "gameplay"))
json.dump({"videos": {"trailer2": {"id": off["trailer2"]["id"], "title": off["trailer2"]["title"],
                                   "shots": [dict({"a": a, "b": b, "d": d, "tags": t}, **x) for a, b, d, t, x in MOMENTS]}}},
          open(os.path.join(TMP, "shots.json"), "w", encoding="utf-8"))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=640x360:r=25:d=12", "-c:v", "libx264", "-preset",
                "ultrafast", "-pix_fmt", "yuv420p", os.path.join(TMP, "media", "trailer2.mp4")], check=True)
G6.ROOT, G6.SHOTS_P, G6.MEDIA_D, G6.CAT_D, G6.GP_D = TMP, os.path.join(TMP, "shots.json"), os.path.join(TMP, "media"), \
    os.path.join(TMP, "cat"), os.path.join(TMP, "gameplay")
G6.STATE_P, G6.NOTES_P = os.path.join(TMP, "state.json"), os.path.join(TMP, "notes.md")
G6._IDF.clear()
VIOLENT, TITLE = "trailer2:4.20", "trailer2:5.60"

SLUG = "_gtatc"
LINES = [("Lucia walks out of the prison gate in her orange jumpsuit.", ["GTA 6 Lucia prison jumpsuit"], "Lucia in an orange prison jumpsuit"),
         ("Most GTA 6 videos exaggerate from here on.", ["GTA 6 videos exaggerate"], "Most GTA 6 videos exaggerate from here on"),
         ("Today's biggest GTA 6 news report.", ["GTA 6 news report article"], "a news article"),
         ("In GTA 5, the cops gave up the chase fast.", ["GTA 5 police chase"], "GTA 5 police chase"),
         ("The police cruiser waits by the mural wall.", ["GTA 6 police cruiser mural wall"], "a police cruiser by a mural wall"),
         ("And the speedboats? They race through the Keys.", ["GTA 6 speedboat Leonida Keys"], "a speedboat in the Leonida Keys"),
         ("Every corner of this map is packed with life.", ["GTA 6 map packed with life"], "every corner of the GTA 6 map"),
         ("Chapter two: the map.", ["GTA 6 map"], "chapter two")]
os.chdir(TMP)
P = os.path.join(TMP, "projects", SLUG)
os.makedirs(os.path.join(P, "media")); os.makedirs(os.path.join(P, "review"))
words, shots = [], []
for i, (txt, q, m) in enumerate(LINES):
    t0 = 8.0 + i * 3.4                                         # (the first 7 seconds: a hook of its own, not these lines)
    ws = txt.split()
    words += [{"w": w, "s": round(t0 + k * 3.0 / len(ws), 2), "e": round(t0 + (k + 1) * 3.0 / len(ws), 2)} for k, w in enumerate(ws)]
    shots.append({"id": i + 1, "start": t0, "kind": "video", "queries": q, "must_show": m, "overlays": []})
shots[7].update(kind="card", template={"type": "gh_chapter", "n": 2, "title": "The map"})   # a chapter card by design
json.dump({"duration": 8.0 + len(LINES) * 3.4, "words": words}, open(os.path.join(P, "words.json"), "w", encoding="utf-8"))
json.dump({"style": "gamehype", "theme": "gamehype", "gta6": True, "shots": shots}, open(os.path.join(P, "plan.json"), "w", encoding="utf-8"))
NONE = {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0, "searched": 1763200000}
HOLD = []                                                      # (a live process that holds a lock: killed at the end)


def reg():
    return json.load(open(os.path.join(P, "sources.json"), encoding="utf-8"))


def moment_of(e):
    return (e or {}).get("gta6")


try:
    print("0. the official moments the normal place gives (as before)")
    got, _ = quiet(G6.place, SLUG)
    ok(set(got) == {"1", "5", "6"}, f"place: the 3 lines a described moment shows exactly ({sorted(got)})")
    rg = reg()
    for sid in ("2", "3", "4", "7"):                           # the footage search found nothing for these lines
        rg[sid] = dict(NONE)
    json.dump(rg, open(os.path.join(P, "sources.json"), "w", encoding="utf-8"))
    before = reg()

    print("1. the fetch's end: a GTA line that found nothing gets its official moment - never a text card")
    ok(hasattr(F, "_gta_gaps") and "_gta_gaps(cx)" in inspect.getsource(F._finish),
       "studio.fetch._finish runs the GTA 6 gap tier (_gta_gaps) - every fetch: the page's, the console's, the assembly line's")
    plan = json.load(open(os.path.join(P, "plan.json"), encoding="utf-8"))
    cx = types.SimpleNamespace(slug=SLUG, plan=plan, reg=dict(before), reg_path=os.path.join("projects", SLUG, "sources.json"),
                               redo=None)
    _, said = quiet(F._gta_gaps, cx)
    now = reg()
    e2, e7 = now.get("2") or {}, now.get("7") or {}
    ok(e2.get("file") and os.path.isfile(os.path.join(P, e2["file"])) and moment_of(e2),
       f"the member's line ('Most GTA 6 videos exaggerate...') shows an official moment, not its words as a card ({e2.get('gta6')})", said)
    ok(e7.get("file") and moment_of(e7), f"'Every corner of this map is packed with life' too ({e7.get('gta6')})", said)
    for sid, e in (("2", e2), ("7", e7)):
        ok(moment_of(e) not in (VIOLENT, TITLE) and e.get("channel") == "Rockstar Games" and e.get("kind") in ("image", "video"),
           f"shot {sid}: never the violent moment or the title card; credited to Rockstar Games ({e.get('gta6')}, {e.get('kind')})")
    ok(moment_of(e2) != moment_of(now.get("1")) and moment_of(e7) != moment_of(now.get("6")),
       "...never the moment of the shot right before it")
    ok(all(not now.get(s, {}).get("file") for s in ("3", "4")),
       "a news line (its article, never a trailer shot) and a line about GTA 5 (never a GTA 6 shot) are left as they were")
    ok(all(now.get(s) == before.get(s) for s in ("1", "5", "6")) and "8" not in now,
       "every shot with footage and the chapter card (by design) are untouched")
    ok(cx.reg.get("2", {}).get("file") == e2.get("file"), "the fetch's own copy of sources.json has the new entries (its summary counts them)")
    pl2 = json.load(open(os.path.join(P, "plan.json"), encoding="utf-8"))
    ok(next(s for s in pl2["shots"] if s["id"] == 2)["kind"] == e2.get("kind") and pl2["shots"][7]["kind"] == "card",
       "the plan's shot kind follows what was cut; the plan card stays a card")
    rg = reg(); rg["2"] = dict(NONE)
    json.dump(rg, open(os.path.join(P, "sources.json"), "w", encoding="utf-8"))
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        G6.main(["place", SLUG, "--gaps", "--dry"])
    ok("shot 2" in out.getvalue() and not reg()["2"].get("file"),
       "python -m studio.gta6 place <slug> --gaps does it by hand (--dry: it only says what it would do)", out.getvalue()[-400:])

    print("2. the hard-miss step: the official moment first, no text card in a GTA 6 video")
    saved_fill = R.fill
    filled = []
    R.fill = lambda slug, targets: filled.append(list(targets))
    try:
        rg = reg()
        seen6 = R._seen_now(P, rg["6"])
        json.dump([{"id": 6, "ok": False, "severity": "hard", "problem": "a lake, not the Keys", "seen": seen6}],
                  open(os.path.join(P, "review", "misses.json"), "w", encoding="utf-8"))
        rej6 = moment_of(rg["6"])
        hm = R.hard_misses(SLUG)
        ok(set(hm) >= {2, 3, 4, 6}, f"hard misses: the refused clip (6) and the shots with no footage (2, 3, 4): {hm}")
        left, said = quiet(R.hardmiss, SLUG)
        now = reg()
        ok(now["2"].get("file") and moment_of(now["2"]) and 2 not in left,
           f"shot 2 (no footage at all) gets an official moment before fill and the agent ({moment_of(now['2'])})", said)
        ok(moment_of(now["6"]) == rej6 and 6 in left,
           "shot 6: never the moment the review refused again - no other moment shows the Keys: fill / the agent decide", said)
        ok(filled and 2 not in filled[-1] and 6 in filled[-1], f"fill runs on the rest only ({filled})")
        ok("GTA 6" in said and "official" in said.lower() and "LOOK" in said, "the console names the shots the official tier filled",
           said[-600:])
        pr = open(os.path.join(P, "review", "cards.prompt.md"), encoding="utf-8").read()
        ok(re.search(r"GTA 6 video", pr) and re.search(r"no text card", pr, re.I) and re.search(r"official", pr, re.I)
           and re.search(r"own gameplay|own recording", pr, re.I),
           "the agent's prompt: a GTA 6 video takes NO text card - the official moment / the member's own gameplay first", pr[:1500])
        json.dump([{"id": 6, "type": "statement", "text": "SPEEDBOATS\nIN THE KEYS"}],
                  open(os.path.join(P, "review", "cards.result.json"), "w", encoding="utf-8"))
        _, said = quiet(R.cards, SLUG)
        pl3 = json.load(open(os.path.join(P, "plan.json"), encoding="utf-8"))
        s6 = next(s for s in pl3["shots"] if s["id"] == 6)
        ok(s6.get("kind") != "card" and not s6.get("card") and "refused 6" in said and "GTA 6" in said,
           "review cards refuses a text-card row on a GTA 6 shot with a clip - it keeps its clip", said[-500:])
    finally:
        R.fill = saved_fill

    print("3. the statement title is for a real title by design; the skills say it")
    gh = next(s for s in STY.STYLES if s["id"] == "gamehype")["planner"]
    i = gh.find('"type":"gh_title"')
    ln = " ".join(gh[i:gh.find('{{"type"', i + 10)].split())       # (its line and the lines that carry it on)
    ok(i > 0 and "big statements" not in ln and re.search(r"title", ln) and re.search(r"chapter", ln) and re.search(r"footage", ln),
       f"Game Hype's gh_title line: a date / the video's title / a chapter's name, over its own footage ({ln[:220]})")
    ok(re.search(r"never a (?:full-screen )?text card", gh, re.I), "...and the planner says a GTA line never becomes a text card")
    sk = open(os.path.join(ROOT, ".claude", "skills", "gta6-farm", "SKILL.md"), encoding="utf-8").read()
    mv = open(os.path.join(ROOT, ".claude", "skills", "make-video", "SKILL.md"), encoding="utf-8").read()
    ok("--gaps" in sk and "Most GTA 6 videos exaggerate from here on" in sk, "the gta6-farm skill: the gap tier and the angle rule")
    ok(re.search(r"GTA 6 video[^.]{0,80}never a text card", mv), "the make-video skill's hard-miss step: never a text card in a GTA 6 video")

    print("4. the assembly line: a GTA line the fetch finds nothing for gets its official moment BEFORE the line reviews it")
    # (2026-11-15 review: the end-of-fetch tier ran once the line's inbox closed - every part was reviewed and rendered by then -
    # and the line's hard step could not run place beside its own fetch: the project lock refused it, the part rendered the card)
    pl0 = json.load(open(os.path.join(P, "plan.json"), encoding="utf-8"))
    for f in os.listdir(os.path.join(P, "media")):
        if f.split(".")[0] in ("shot_2", "shot_3", "shot_4", "shot_7"):
            os.remove(os.path.join(P, "media", f))
    rg = {k: v for k, v in reg().items() if k in ("1", "5", "6")}      # what place gave before the fetch; nothing fetched yet
    json.dump(rg, open(os.path.join(P, "sources.json"), "w", encoding="utf-8"))
    cx = types.SimpleNamespace(slug=SLUG, plan=pl0, reg=dict(rg), reg_path=os.path.join("projects", SLUG, "sources.json"),
                               root=os.path.join("projects", SLUG), redo=None, retry=False, inj=set(), dirty=set(),
                               counted=lambda s: True, live=types.SimpleNamespace(shot_done=lambda *a, **k: None, n=len(LINES)),
                               found=types.SimpleNamespace(save=lambda: None))
    snaps, real = [], {k: getattr(F, k) for k in ("_shot", "_save", "_finish")}
    lanes0 = F.netproxy.lanes

    def save_spy(cx_, tries=10):                               # what the assembly line could read after each save of the fetch
        r_ = real["_save"](cx_, tries)
        d_ = reg()
        snaps.append({k: (d_[k] or {}).get("file") for k in ("2", "7") if k in d_})
        return r_
    try:
        F._shot = lambda cx_, si, shot, rt: dict(NONE, searched=1763300000)   # every search of this run finds nothing
        F._save, F._finish = save_spy, (lambda cx_: None)      # (the end's tier off: the one inside the run is checked here)
        F.netproxy.lanes = lambda *a, **k: []                  # (one lane, no search-ahead)
        _, said = quiet(F._one_lane, cx, None)
    finally:
        for k, v in real.items():
            setattr(F, k, v)
        F.netproxy.lanes = lanes0
    now = reg()
    ok((now.get("2") or {}).get("file") and moment_of(now.get("2")) and (now.get("7") or {}).get("file") and moment_of(now.get("7")),
       f"the fetch itself gives shots 2 and 7 (nothing found) an official moment of GTA 6 ({moment_of(now.get('2'))}, "
       f"{moment_of(now.get('7'))})", said[-800:])
    ok(snaps and not any(k in s and not s[k] for s in snaps for k in ("2", "7")),
       "...before their entry is saved: sources.json never holds them as 'nothing found' (the line reviews the moment, never a card)",
       str(snaps))
    ok(all(F._nothing(now.get(s)) for s in ("3", "4")), "the news line and the GTA 5 line still end 'nothing found' (their own sources)")
    ok((cx.reg.get("2") or {}).get("file") and cx.reg["2"]["file"] == (now.get("2") or {}).get("file"),
       "the fetch's own copy of sources.json holds the moment")
    src = inspect.getsource(F._Lanes.run)
    ok(0 < src.find("_gta_gap_one(") < src.find("_put(cx, sid, entry)"),
       "several lanes: the main thread puts a shot's official moment in before it saves the shot")

    print("   ...and the line's hard step runs the tier beside its own running fetch")
    rg = reg(); rg["2"] = dict(NONE)
    for f in os.listdir(os.path.join(P, "media")):
        if f.split(".")[0] == "shot_2":
            os.remove(os.path.join(P, "media", f))
    json.dump(rg, open(os.path.join(P, "sources.json"), "w", encoding="utf-8"))
    HOLD.append(subprocess.Popen([sys.executable, "-c", "import time; time.sleep(300)"], cwd=ROOT))   # the line's fetch: a live process
    lockp = os.path.join(P, ".fetch.lock")
    json.dump({"pid": HOLD[0].pid, "what": R.FETCH_WHAT, "started": time.time()}, open(lockp, "w", encoding="utf-8"))
    saved_fill = R.fill
    try:
        try:
            quiet(G6.place, SLUG, gaps=True)
            refused = ""
        except SystemExit as e:
            refused = str(e)
        ok("[lock]" in refused and "ALREADY RUNNING" in refused, "a by-hand place is still refused while a fetch of the video runs")
        R.fill = lambda slug, targets: None
        R.BESIDE_FETCH = True                                  # what the line's hard step sets (studio.assembly Line.hard)
        try:
            left, said = quiet(R.hardmiss, SLUG, None, {2})
        finally:
            R.BESIDE_FETCH = False
        e2 = reg().get("2") or {}
        ok(e2.get("file") and moment_of(e2) and left == [] and "could not run" not in said,
           f"beside the line's own fetch: hardmiss gives shot 2 its official moment ({moment_of(e2)}) - no card agent, no text card",
           said[-700:])
    finally:
        R.fill = saved_fill
        with contextlib.suppress(OSError):
            os.remove(lockp)

    print("   ...one place of a video at a time across processes (the fetch's tier and the line's run beside each other)")
    pk = os.path.join(P, ".gta6_place.lock")
    open(pk, "w").write(str(HOLD[0].pid))                      # another live process places this video right now
    w0 = getattr(G6, "PLACE_WAIT", None)
    G6.PLACE_WAIT = 1.0
    try:
        t0 = time.time()
        _, said = quiet(G6.place, SLUG, gaps=True)
        ok(time.time() - t0 >= 0.9 and "another place" in said and os.path.exists(pk),
           "a place waits while another live process places the same video (then goes on, and says so)", said[-300:])
        gone = subprocess.Popen([sys.executable, "-c", "pass"], cwd=ROOT)
        gone.wait()
        open(pk, "w").write(str(gone.pid))                     # a lock left by a process that is gone
        _, said = quiet(G6.place, SLUG, gaps=True)
        ok("another place" not in said and not os.path.exists(pk), "a lock left by a process that is gone is taken over at once, and freed after",
           said[-300:])
    finally:
        if w0 is not None:
            G6.PLACE_WAIT = w0

    print("5. the tier writes only the shots it fills: what another program wrote meanwhile stays")
    rg = reg(); rg["7"] = dict(NONE)
    for f in os.listdir(os.path.join(P, "media")):
        if f.split(".")[0] == "shot_7":
            os.remove(os.path.join(P, "media", f))
    json.dump(rg, open(os.path.join(P, "sources.json"), "w", encoding="utf-8"))
    from studio import enc as ENC, srcjson as SJ                 # noqa: E402
    fired, real_enc, real_run = [], ENC.run, subprocess.run

    def others(argv):                                          # while place cuts shot 7: a graphics merge writes the plan (it runs
        if fired or not any("shot_7" in str(x) for x in (argv or [])):   # beside a fetch) and the line's fill merges another shot
            return
        fired.append(1)
        pp = os.path.join(P, "plan.json")
        pl = json.load(open(pp, encoding="utf-8"))
        next(s for s in pl["shots"] if s["id"] == 5)["template"] = {"type": "gh_bars", "rows": [["GTA 5", 1], ["GTA 6", 2]], "title": "map"}
        json.dump(pl, open(pp + ".gfx.tmp", "w", encoding="utf-8"))
        os.replace(pp + ".gfx.tmp", pp)
        SJ.merge(os.path.join(P, "sources.json"), {"6": dict(reg()["6"], filled_by="review fill (assembly line)")})

    def enc_hook(argv, *a, **k):
        r_ = real_enc(argv, *a, **k)
        others(argv)
        return r_

    def run_hook(argv, *a, **k):
        r_ = real_run(argv, *a, **k)
        others(argv)
        return r_
    ENC.run, subprocess.run = enc_hook, run_hook
    try:
        cx = types.SimpleNamespace(slug=SLUG, plan=json.load(open(os.path.join(P, "plan.json"), encoding="utf-8")), reg=reg(),
                                   reg_path=os.path.join("projects", SLUG, "sources.json"), redo=None)
        got, said = quiet(F._gta_gaps, cx)
    finally:
        ENC.run, subprocess.run = real_enc, real_run
    s5 = next(s for s in json.load(open(os.path.join(P, "plan.json"), encoding="utf-8"))["shots"] if s["id"] == 5)
    now = reg()
    ok(fired and "7" in (got or {}) and (now.get("7") or {}).get("file"),
       "the fetch's end fills shot 7 while another program writes plan.json and sources.json", said[-500:])
    ok((s5.get("template") or {}).get("type") == "gh_bars", "a graphics merge written while the tier cut its shot stays in plan.json")
    ok(now["6"].get("filled_by") == "review fill (assembly line)" and now["6"].get("file"),
       "a shot the line's fill merged into sources.json meanwhile stays")

    print("6. own GTA 6 gameplay and no official pack: a line nothing fits shows a calm moment of the member's own gameplay")
    paths0, today0 = (G6.SHOTS_P, G6.MEDIA_D, G6.CAT_D, G6.GP_D), os.environ.get("YTA_GTA6_TODAY")
    LG = os.path.join(TMP, "gp_lib")
    gpd = os.path.join(LG, "gameplay", "g1")
    for d in (os.path.join(LG, "media"), os.path.join(LG, "cat"), gpd):
        os.makedirs(d)
    json.dump({"videos": {}}, open(os.path.join(LG, "shots.json"), "w", encoding="utf-8"))   # no official video on this PC
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=640x360:r=25:d=37", "-c:v", "libx264", "-preset",
                    "ultrafast", "-pix_fmt", "yuv420p", os.path.join(gpd, "clip.mp4")], check=True)
    json.dump({"name": "my Vice City drive", "file": "clip.mp4", "added": 1, "game": "gta6"},
              open(os.path.join(gpd, "meta.json"), "w", encoding="utf-8"))
    GPM = [(0.15, 5.9, "a sunset over the sea; a beach with people", ["sea", "people"], {}),     # (gameplay_tag's own layout)
           (6.15, 11.9, "a gunfight; a person holding a gun", ["gunfight", "gun"], {"violence": 2}),
           (12.15, 17.9, "a dark alley at night", ["alley", "night"], {"dark": True}),
           (18.15, 23.9, "a city skyline at night with neon lights", ["lights"], {}),
           (24.15, 29.9, "a car driving through a city street; a highway", ["street", "highway"], {}),
           (30.15, 35.9, "a boat on the water; a harbor with ships", ["water", "ships"], {})]
    json.dump({"shots": [dict({"a": a, "b": b, "d": d, "tags": t, "violence": 0, "dark": False}, **x) for a, b, d, t, x in GPM],
               "tagged": 1, "by": "siglip"}, open(os.path.join(gpd, "tags.json"), "w", encoding="utf-8"))
    SG = "_gtagp"
    PG = os.path.join(TMP, "projects", SG)
    os.makedirs(os.path.join(PG, "media"))
    GL = [("And this is where the story really starts.", ["GTA 6 story"], "the story starts"),
          ("Trust me, this changes everything you know.", ["GTA 6 hype"], "the hype"),
          ("Most GTA 6 videos exaggerate from here on.", ["GTA 6 videos exaggerate"], "Most GTA 6 videos exaggerate from here on")]
    wg, sg = [], []
    for i, (txt, q, m) in enumerate(GL):
        t0 = 8.0 + i * 3.4
        ws = txt.split()
        wg += [{"w": w, "s": round(t0 + k * 3.0 / len(ws), 2), "e": round(t0 + (k + 1) * 3.0 / len(ws), 2)} for k, w in enumerate(ws)]
        sg.append({"id": i + 1, "start": t0, "kind": "video", "queries": q, "must_show": m, "overlays": []})
    json.dump({"duration": 8.0 + len(GL) * 3.4, "words": wg}, open(os.path.join(PG, "words.json"), "w", encoding="utf-8"))
    json.dump({"style": "gamehype", "theme": "gamehype", "gta6": True, "shots": sg}, open(os.path.join(PG, "plan.json"), "w", encoding="utf-8"))
    json.dump({str(i + 1): dict(NONE) for i in range(len(GL))}, open(os.path.join(PG, "sources.json"), "w", encoding="utf-8"))
    G6.SHOTS_P, G6.MEDIA_D, G6.CAT_D, G6.GP_D = (os.path.join(LG, "shots.json"), os.path.join(LG, "media"), os.path.join(LG, "cat"),
                                                 os.path.join(LG, "gameplay"))
    G6._IDF.clear()
    os.environ["YTA_GTA6_TODAY"] = "2026-11-21"                # after launch day: the member records their own
    try:
        ok(G6.wants(SG) and not G6.needs_pack(SG), "the case: a GTA 6 video, the member's own gameplay - the page never downloads the pack")
        cx = types.SimpleNamespace(slug=SG, plan=json.load(open(os.path.join(PG, "plan.json"), encoding="utf-8")),
                                   reg=json.load(open(os.path.join(PG, "sources.json"), encoding="utf-8")),
                                   reg_path=os.path.join("projects", SG, "sources.json"), redo=None)
        got, said = quiet(F._gta_gaps, cx)
        rg = json.load(open(os.path.join(PG, "sources.json"), encoding="utf-8"))
        es = [rg.get(str(i)) or {} for i in (1, 2, 3)]
        ok(all(e.get("file") and os.path.isfile(os.path.join(PG, e["file"])) and str(e.get("gta6") or "").startswith("gp_g1:") for e in es),
           f"every line nothing fits shows a moment of the member's own gameplay - never a text card ({[e.get('gta6') for e in es]})",
           said[-600:])
        ok(not {e.get("gta6") for e in es} & {"gp_g1:6.15", "gp_g1:12.15"} and all(e.get("gap") == "calm" for e in es)
           and all(e.get("license") == "the member's own gameplay" for e in es),
           "...a calm one: never the gunfight or the dark alley; credited as the member's own gameplay")
    finally:
        G6.SHOTS_P, G6.MEDIA_D, G6.CAT_D, G6.GP_D = paths0
        G6._IDF.clear()
        if today0 is None:
            os.environ.pop("YTA_GTA6_TODAY", None)
        else:
            os.environ["YTA_GTA6_TODAY"] = today0

    print("7. a news line is what its plan says - a story line whose search says interview / report / post gets its moment")
    # (2026-11-15 review 2: any search word "post", "report" or "interview" made a news line - no official moment before the fetch
    # or at its end; Trailer 1 opens on "Lucia's prison interview")
    SN = "_gtanews"
    PN = os.path.join(TMP, "projects", SN)
    os.makedirs(os.path.join(PN, "media"))
    NL = [("Trailer two opens on Lucia's parole interview at the prison.", ["GTA 6 Lucia prison interview"],
           "Lucia in an orange prison jumpsuit", None),
          ("Then comes the police report scene by the mural wall.", ["GTA 6 police report scene mural"],
           "a police cruiser by a mural wall", None),
          ("The in-game social media posts in that trailer are wild.", ["GTA 6 trailer in-game social media post"],
           "in-game social media clips", None),
          ("IGN's report says the preload opens on November tenth.", ["IGN GTA 6 preload report article"],
           "IGN article about the preload", None),
          ("IGN's article says Vice Beach is packed every single weekend.", ["IGN GTA 6 Vice Beach crowds article"],
           "IGN article about Vice Beach", {"template": {"type": "gh_article", "outlet": "IGN", "headline": "Vice Beach is packed",
                                                          "quote": "Vice Beach is packed every single weekend.", "highlight": "packed"}}),
          ("Real Miami news showed a man wrestling a gator on the highway.", ["Miami man wrestles alligator highway"],
           "a man wrestling an alligator on a highway", {"template": {"type": "gh_source", "text": "WSVN 7 NEWS"}}),
          ("Its Wikipedia page already lists the release date.", ["Grand Theft Auto VI cover art", "GTA 6 logo"],
           "the GTA 6 Wikipedia page", {"kind": "screenshot", "url": "https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI"})]
    wn, sn = [], []
    for i, (txt, q, m, extra) in enumerate(NL):
        t0 = 8.0 + i * 3.4
        ws = txt.split()
        wn += [{"w": w, "s": round(t0 + k * 3.0 / len(ws), 2), "e": round(t0 + (k + 1) * 3.0 / len(ws), 2)} for k, w in enumerate(ws)]
        sn.append(dict({"id": i + 1, "start": t0, "kind": "video", "queries": q, "must_show": m, "overlays": []}, **(extra or {})))
    json.dump({"duration": 8.0 + len(NL) * 3.4, "words": wn}, open(os.path.join(PN, "words.json"), "w", encoding="utf-8"))
    json.dump({"style": "gamehype", "theme": "gamehype", "gta6": True, "shots": sn}, open(os.path.join(PN, "plan.json"), "w", encoding="utf-8"))
    rn = lambda: json.load(open(os.path.join(PN, "sources.json"), encoding="utf-8"))   # noqa: E731
    got, said = quiet(G6.place, SN)
    ok((got or {}).get("1") == "trailer2:0.00",
       f"before the fetch: 'Lucia's parole interview' (search 'GTA 6 Lucia prison interview') gets her exact moment ({got})", said[-600:])
    ok((got or {}).get("2") == "trailer2:2.80", f"...and 'the police report scene' the cruiser by the mural ({got})", said[-600:])
    ok(not set(got or {}) & {"4", "5", "6", "7"},
       f"the news lines (an article, an article card, a real-world clip's source tag, a website page) get no trailer shot ({sorted(got or {})})")
    rg = rn()
    for sid in ("3", "4", "5", "6", "7"):                      # the footage search found nothing for these lines
        rg[sid] = dict(NONE)
    json.dump(rg, open(os.path.join(PN, "sources.json"), "w", encoding="utf-8"))
    before = rn()
    cx = types.SimpleNamespace(slug=SN, plan=json.load(open(os.path.join(PN, "plan.json"), encoding="utf-8")), reg=dict(before),
                               reg_path=os.path.join("projects", SN, "sources.json"), redo=None)
    _, said = quiet(F._gta_gaps, cx)
    now = rn()
    e3, e5 = now.get("3") or {}, now.get("5") or {}
    ok(e3.get("file") and moment_of(e3) and moment_of(e3) not in (VIOLENT, TITLE),
       f"the fetch's end: 'the in-game social media posts' (search '... in-game social media post') shows a moment of GTA 6, not a "
       f"text card ({moment_of(e3)})", said[-600:])
    ok(e5.get("file") and moment_of(e5) == "trailer2:8.40" and e5.get("gap") in ("closest", "calm"),
       f"a news line that names Vice Beach (its article card found nothing) gets the calm official moment of Vice Beach ({moment_of(e5)}, "
       f"{e5.get('gap')})", said[-600:])
    ok(all(now.get(s) == before.get(s) for s in ("4", "6", "7")),
       "the news lines that name no GTA 6 place or character (the preload article, the real Miami clip, the website page) are left "
       "as they were: their own sources", str({s: now.get(s) for s in ("4", "6", "7")}))
    rg = rn(); rg["1"] = dict(NONE)                            # shot 1 with no footage at all: a hard miss of the review
    for f in os.listdir(os.path.join(PN, "media")):
        if f.split(".")[0] == "shot_1":
            os.remove(os.path.join(PN, "media", f))
    json.dump(rg, open(os.path.join(PN, "sources.json"), "w", encoding="utf-8"))
    placed, said = quiet(R._gta_tier, SN, os.path.join("projects", SN), [1])
    ok(placed == {1} and moment_of(rn().get("1")) == "trailer2:0.00",
       f"the hard-miss step: Lucia's parole interview line gets her official moment back ({placed}, {moment_of(rn().get('1'))})", said[-500:])

    print("8. (2026-11-15 review 3) a real news line whose search says trailer / gameplay is still a news line")
    # (review 2's checker: "in-game / trailer / gameplay / cutscene" in a search made any line the game's own world - "IGN article GTA
    # 6 trailer 2 views record" got a trailer shot before the fetch, and the fetch never searched its article)
    nl = getattr(G6, "news_line", None)
    NEWSQ = ["IGN article GTA 6 trailer 2 views record", "Rockstar tweet GTA 6 trailer 3 announcement",
             "Kotaku report GTA 6 gameplay reveal", "GTA 6 trailer 3 release date news", "GTA 6 gameplay leak news"]
    WORLDQ = ["GTA 6 trailer in-game social media post", "GTA 6 in-game news helicopter", "GTA 6 trailer 1 news banner crash",
              "GTA 6 trailer news anchor", "GTA 6 cutscene news report", "GTA 6 Lucia prison interview", "GTA 6 police report scene mural"]
    ok(nl is not None and all(nl({"queries": [q]}) for q in NEWSQ) and not any(nl({"queries": [q]}) for q in WORLDQ),
       "a search naming the news, its outlet or a tweet is a news line also when it says trailer / gameplay; the game's own world "
       "(in-game, a cutscene, the trailer's news banner / anchor) and a story line are not",
       str({q: nl({"queries": [q]}) for q in NEWSQ + WORLDQ}) if nl else "no studio.gta6.news_line")
    SN3 = "_gtanews3"
    PN3 = os.path.join(TMP, "projects", SN3)
    os.makedirs(os.path.join(PN3, "media"))
    NL3 = [("Trailer one opens on Lucia's parole interview at the prison.", ["GTA 6 Lucia prison interview"],
            "Lucia in an orange prison jumpsuit"),
           ("IGN says Trailer 2 hit 475 million views in a single day.", [NEWSQ[0]], "IGN article about Trailer 2's views"),
           ("Rockstar tweeted that Trailer 3 drops on Tuesday.", [NEWSQ[1]], "Rockstar's tweet about Trailer 3"),
           ("Kotaku reports the gameplay reveal is next week.", [NEWSQ[2]], "Kotaku report on the gameplay reveal"),
           ("The GTA 6 trailer 3 release date news broke this morning.", [NEWSQ[3]], "news headline about trailer 3")]
    wn3, sn3 = [], []
    for i, (txt, q, m) in enumerate(NL3):
        t0 = 8.0 + i * 3.4
        ws = txt.split()
        wn3 += [{"w": w, "s": round(t0 + k * 3.0 / len(ws), 2), "e": round(t0 + (k + 1) * 3.0 / len(ws), 2)} for k, w in enumerate(ws)]
        sn3.append({"id": i + 1, "start": t0, "kind": "video", "queries": q, "must_show": m, "overlays": []})
    json.dump({"duration": 8.0 + len(NL3) * 3.4, "words": wn3}, open(os.path.join(PN3, "words.json"), "w", encoding="utf-8"))
    json.dump({"style": "gamehype", "theme": "gamehype", "gta6": True, "shots": sn3},
              open(os.path.join(PN3, "plan.json"), "w", encoding="utf-8"))
    rn3 = lambda: json.load(open(os.path.join(PN3, "sources.json"), encoding="utf-8"))   # noqa: E731
    got, said = quiet(G6.place, SN3)
    ok((got or {}).get("1") == "trailer2:0.00" and not set(got or {}) & {"2", "3", "4", "5"},
       f"before the fetch: Lucia's parole interview gets her moment, the IGN / Rockstar tweet / Kotaku / release-date news lines no "
       f"trailer shot ({got})", said[-600:])
    rg = rn3() if os.path.exists(os.path.join(PN3, "sources.json")) else {}
    for sid in ("2", "3", "4", "5"):                           # the footage search found nothing for these lines
        rg[sid] = dict(NONE)
    json.dump(rg, open(os.path.join(PN3, "sources.json"), "w", encoding="utf-8"))
    before3 = rn3()
    cx = types.SimpleNamespace(slug=SN3, plan=json.load(open(os.path.join(PN3, "plan.json"), encoding="utf-8")), reg=dict(before3),
                               reg_path=os.path.join("projects", SN3, "sources.json"), redo=None)
    _, said = quiet(F._gta_gaps, cx)
    now3 = rn3()
    ok(moment_of(now3.get("1")) == "trailer2:0.00" and all(now3.get(s) == before3.get(s) for s in ("2", "3", "4", "5")),
       "the fetch's end: the news lines that say trailer / gameplay stay news lines - no calm trailer moment, left for their "
       f"article / tweet ({ {s: moment_of(now3.get(s)) for s in ('1', '2', '3', '4', '5')} })", said[-600:])

    print("9. (2026-11-15 review 3) What's new: one GTA 6 text-card entry, honest about news lines")
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    tc = [e for e in wn if "textcard" in str(e.get("id"))]
    it1 = ((tc[0].get("items") or [""])[0] if len(tc) == 1 else "")
    ok(len(tc) == 1 and re.search(r"news line", it1, re.I) and re.search(r"article", it1) and re.search(r"\bcard\b", it1)
       and not re.search(r"^GTA 6 videos: a line the footage search finds nothing for no longer", it1),
       "What's new: one GTA 6 text-card entry; its first item names the exception - a news line shows its article or post (and can "
       "still end as a card) - never 'a line the search finds nothing for no longer turns into a card' for every line",
       str([e.get("id") for e in tc]) + " | " + it1[:400])

    print("10. (2026-11-16 review 4) a news line whose search says news, its outlet or a report / interview / post is a news line")
    # (review 3's lens: "GTA 6 trailer 3 news", "Fox News segment GTA 6", "Dan Houser interview", "GTA 6 delay report" got a pack
    # moment before the fetch - the shipped pack's living room with a TV, at 3x the match bar - and the fetch never searched them)
    NEWSQ4 = ["GTA 6 trailer 3 news", "GTA 6 trailer 2 news", "GTA 6 gameplay news", "GTA 6 new trailer news", "GTA 6 delay report",
              "GTA 6 release date report", "GTA 6 price report", "Rockstar Games X post", "Obbe Vermeij interview",
              "Dan Houser interview", "GTA 6 TV news report", "Fox News segment GTA 6", "CNN news segment GTA 6 trailer",
              "Kotaku article on GTA 6 in-game economy"]
    WORLDQ4 = WORLDQ + ["GTA 6 trailer social media posts", "GTA 6 trailer instagram post", "GTA 6 trailer 2 Jason interview",
                        "GTA 6 trailer TV news segment", "GTA 6 news anchor in the trailer", "GTA 6 trailer 2 news broadcast"]
    ok(nl is not None and all(nl({"queries": [q]}) for q in NEWSQ4) and not any(nl({"queries": [q]}) for q in WORLDQ4),
       "a search that says news itself (in a trailer / gameplay search too), names a news outlet (Fox News, CNN, TV news) or a "
       "report / interview / post with no GTA 6 character, place or scene is a news line; the trailer's own news banner / anchor / "
       "TV news segment, its social media clips and the story lines are not",
       str({q: nl({"queries": [q]}) for q in NEWSQ4 + WORLDQ4}) if nl else "no studio.gta6.news_line")
    SN4 = "_gtanews4"
    PN4 = os.path.join(TMP, "projects", SN4)
    os.makedirs(os.path.join(PN4, "media"))
    NL4 = [("Trailer one opens on Lucia's parole interview at the prison.", ["GTA 6 Lucia prison interview"],
            "Lucia in an orange prison jumpsuit"),
           ("Fox News even ran a segment on the packed beach crowds in the trailer.", ["Fox News segment GTA 6 beach crowds"],
            "Fox News segment on the beach crowds"),
           ("Dan Houser said in an interview that the police cruisers took years.", ["Dan Houser interview police cruiser"],
            "Dan Houser interview"),
           ("Even local TV news covered the speedboat races like a world event.", ["GTA 6 TV news report speedboat"],
            "local TV news report"),
           ("A new report says the muscle cars drift at night in neon streets.", ["GTA 6 delay report"], "a news report")]
    wn4, sn4 = [], []
    for i, (txt, q, m) in enumerate(NL4):
        t0 = 8.0 + i * 3.4
        ws = txt.split()
        wn4 += [{"w": w, "s": round(t0 + k * 3.0 / len(ws), 2), "e": round(t0 + (k + 1) * 3.0 / len(ws), 2)} for k, w in enumerate(ws)]
        sn4.append({"id": i + 1, "start": t0, "kind": "video", "queries": q, "must_show": m, "overlays": []})
    json.dump({"duration": 8.0 + len(NL4) * 3.4, "words": wn4}, open(os.path.join(PN4, "words.json"), "w", encoding="utf-8"))
    json.dump({"style": "gamehype", "theme": "gamehype", "gta6": True, "shots": sn4},
              open(os.path.join(PN4, "plan.json"), "w", encoding="utf-8"))
    rn4 = lambda: json.load(open(os.path.join(PN4, "sources.json"), encoding="utf-8"))   # noqa: E731
    got, said = quiet(G6.place, SN4)
    ok((got or {}).get("1") == "trailer2:0.00" and not set(got or {}) & {"2", "3", "4", "5"},
       f"before the fetch: Lucia's parole interview gets her moment; the Fox News / Dan Houser interview / TV news / report lines no "
       f"pack moment - the fetch searches their news ({got})", said[-600:])
    rg = rn4() if os.path.exists(os.path.join(PN4, "sources.json")) else {}
    for sid in ("2", "3", "4", "5"):                           # the footage search found nothing for these lines
        rg[sid] = dict(NONE)
    json.dump(rg, open(os.path.join(PN4, "sources.json"), "w", encoding="utf-8"))
    before4 = rn4()
    cx = types.SimpleNamespace(slug=SN4, plan=json.load(open(os.path.join(PN4, "plan.json"), encoding="utf-8")), reg=dict(before4),
                               reg_path=os.path.join("projects", SN4, "sources.json"), redo=None)
    _, said = quiet(F._gta_gaps, cx)
    now4 = rn4()
    ok(moment_of(now4.get("1")) == "trailer2:0.00" and all(now4.get(s) == before4.get(s) for s in ("2", "3", "4", "5")),
       "the fetch's end: those news lines are left for their news - no calm pack moment "
       f"({ {s: moment_of(now4.get(s)) for s in ('1', '2', '3', '4', '5')} })", said[-600:])
finally:
    for h in HOLD:
        with contextlib.suppress(Exception):
            h.kill()
            h.wait(timeout=10)
    os.chdir(ROOT)
    shutil.rmtree(TMP, ignore_errors=True)
    shutil.rmtree(os.environ["YTA_SCRIPT_LAB"], ignore_errors=True)
print(f"ALL OK ({N[0]} checks)")
