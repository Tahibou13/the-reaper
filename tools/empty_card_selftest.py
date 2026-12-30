"""No EMPTY card in a built video - a dark glow, faint rings and one short accent bar with no text (2026-11-22, two members' GTA 6 Farm
videos, the Skool post "bug in reaper": it came back at every build, deleting it from plan.json did not stick).

How it got there: a shot with no footage was drawn as a full-screen card (studio.hf_build card_html) whose words were the planner's
caption, else what the narrator says over the shot (no_footage_words - gone since 2026-11-23: a footage shot is never a card of words,
tools/no_footage_selftest.py). A shot whose must_show is a search (no caption) and whose time range holds no word - a pause, a cut
placed between two sentences, a words.json gap - got a card with NO text. And why GTA 6 shots had
no footage at all, though the gap tier (studio.gta6 place gaps=True, tools/gta6_textcard_selftest.py) fills every GTA line the search
finds nothing for: on a current copy it does fill a shot between two sentences - when the PC has the official pack. With only a
gameplay recording that is not tagged yet (or whose tagging failed), or only another creator's pasted link, needs_pack() said "no
pack needed", so the page never fetched it - and place, with no moment to give, refused: the tier was off for the whole fetch, and
every GTA line the search found nothing for reached the build with no clip. Now:

    .venv\\Scripts\\python.exe tools\\empty_card_selftest.py      -> "ALL OK (N checks)" or the failed checks (exit 1)

1. a plain video: a no-footage shot between two sentences is never an empty card - the shot before runs on over it (its element to
   that shot's end, no cut into it, "[build] WARNING shot N: no footage and no words - held shot M"); a no-footage shot WITH words is
   held too since 2026-11-23 (channel-test item 7: a footage shot is never a card - tools/no_footage_selftest.py); the next shot's
   track still alternates; plan.json / sources.json are never written
2. the first shot with no footage and no words (the voice-over starts late - the planner's "establishing" opening shot): the shot
   after it starts on its cut (the first shot's element plays its clip to its end - "held shot 2")
3. card_empty: a statement with no text, a list with no item, a stat with nothing; a kicker is something to read; a plan card left
   empty by hand (no template) is held too; a template card keeps its stage (its template is its picture, by design)
4. a GTA 6 video (a fake official pack): the fetch's gap tier fills a shot between two sentences (the repro on a current copy); a shot
   that still reaches the build with no clip gets the gap tier's moment AT THE BUILD (sources.json gets it - "a moment of GTA 6
   instead"); a news line between two sentences (left to its article by design) is held; a render part asks its video's project
   (the main's sources.json and the part's own get the moment), and a part whose first shot has nothing holds the shot after it
5. needs_pack: a recording not tagged yet / whose tagging failed, or only another creator's pasted link, never replaces the pack (the
   page gets it, the console fetch says so - and how to tag); the member's own tagged recording does, as before; place's refusal
   names the untagged recording
6. What's new: a Fix: entry at the head of the Fix block, plain words
No network, no model: a temp projects folder and a fake pack - this PC's projects, pack, gameplay and notes are never read or written."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, io, json, os, re, shutil, socket, subprocess, sys, tempfile, types, wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
except Exception:                                              # noqa: BLE001
    pass
os.environ["YTA_NO_GATE"] = "1"
os.environ["YTA_FETCH_NO_SHEETS"] = "1"
os.environ["YTA_SCRIPT_LAB"] = tempfile.mkdtemp(prefix="yta_emptycard_lab_")
TMP = tempfile.mkdtemp(prefix="yta_empty_card_selftest_")
os.environ.update(YTA_GEMKEYS_ENV=os.path.join(TMP, "_none.env"), YTA_GEMKEYS_DIR=os.path.join(TMP, "_gemkeys"))


def _no_net(*a, **k):
    raise RuntimeError("a network call in the empty-card selftest")


socket.socket.connect = _no_net
from studio import hf_build as HB, gta6 as G6, fetch as F   # noqa: E402

N, BAD = [0], []


def ok(cond, what, more=""):
    N[0] += 1
    if cond:
        print(f"  ok  {what}")
    else:
        BAD.append(what)
        print(f"FAIL  {what}" + (f"\n      {more}" if more else ""))


def quiet(fn, *a, **k):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        r = fn(*a, **k)
    return r, out.getvalue()


NONE = {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0, "searched": 1763300000}
CLIP = os.path.join(TMP, "clip.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=640x360:r=25:d=8", "-c:v", "libx264", "-preset",
                "ultrafast", "-pix_fmt", "yuv420p", CLIP], check=True)


def project(slug, sents, shots, foot, dur, **plan_keys):
    """projects/<slug> in the temp folder: words.json (sents = [(text, start)], a word every 0.3 s), a silent voice-over, plan.json
    and sources.json (foot = the shot ids with a clip of their own; every other shot 'nothing found')"""
    pd = os.path.join("projects", slug)
    shutil.rmtree(pd, ignore_errors=True)
    os.makedirs(os.path.join(pd, "media"))
    words = []
    for txt, t0 in sents:
        words += [{"w": w, "s": round(t0 + k * 0.3, 2), "e": round(t0 + k * 0.3 + 0.26, 2)} for k, w in enumerate(txt.split())]
    wav = os.path.abspath(os.path.join(pd, "voice.wav"))
    with wave.open(wav, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(16000); wf.writeframes(b"\0\0" * int(16000 * dur))
    json.dump({"words": words, "duration": dur, "audio": wav}, open(os.path.join(pd, "words.json"), "w", encoding="utf-8"))
    json.dump({"options": {}}, open(os.path.join(pd, "job.json"), "w", encoding="utf-8"))
    for s in shots:
        s.setdefault("overlays", [])
        s.setdefault("kind", "video")
    plan = dict({"subject": "harbour", "da": {"accent": "#F5A524", "background": "#0B1220", "text": "#FFFFFF"}, "captions": False,
                 "ms_marked": True, "shots": shots}, **plan_keys)
    json.dump(plan, open(os.path.join(pd, "plan.json"), "w", encoding="utf-8"), indent=1)
    reg = {}
    for s in shots:
        if s["id"] in foot:
            shutil.copy(CLIP, os.path.join(pd, "media", f"shot_{s['id']}.mp4"))
            reg[str(s["id"])] = {"platform": "youtube", "file": f"media/shot_{s['id']}.mp4", "kind": "video", "from": 0, "to": 8,
                                 "title": "a test clip", "channel": "test", "id": f"v{s['id']}"}
        elif s.get("kind") != "card":
            reg[str(s["id"])] = dict(NONE)
    json.dump(reg, open(os.path.join(pd, "sources.json"), "w", encoding="utf-8"))
    return words


def build(slug):
    """hf_build.build -> (the page, what it printed)"""
    pd = os.path.join("projects", slug)
    shutil.rmtree(os.path.join(pd, "hf"), ignore_errors=True)
    _, said = quiet(HB.build, slug)
    return open(os.path.join(pd, "hf", "index.html"), encoding="utf-8").read(), said


def els_of(page, sid):
    """the page's own elements of shot sid (its picture / card: id="s<sid>") -> [{tag, cls, start, dur, src, line}]"""
    out = []
    for ln in page.splitlines():
        m = re.match(rf'\s*<(video|img|div) id="s{sid}" class="([^"]*)"[^>]*', ln)
        if m:
            g = lambda a: (re.search(rf'{a}="([^"]*)"', m.group(0)) or [None, None])[1]
            out.append({"tag": m.group(1), "cls": m.group(2), "start": float(g("data-start") or 0), "dur": float(g("data-duration") or 0),
                        "src": g("src"), "ms": g("data-media-start"), "trk": g("data-track-index"), "line": ln})
    return out


def empty_cards(page, plan):
    """the shots (no template - a template card's stage is its template's backdrop, by design) whose full-screen card has nothing
    to read: its card element's text is empty"""
    tpl = {s["id"] for s in plan["shots"] if isinstance(s.get("template"), dict)}
    out = []
    for ln in page.splitlines():
        m = re.match(r'\s*<div id="s(\d+)" class="clip card"', ln)
        if m and int(m.group(1)) not in tpl and not re.sub(r"<[^>]+>", "", ln).strip():
            out.append(int(m.group(1)))
    return out


def card_text(page, sid):
    e = [x for x in els_of(page, sid) if "card" in x["cls"].split()]
    return " / ".join(re.findall(r'<div class="ln">(.*?)</div>', e[0]["line"])) if e else None


def cut_into(page, sid):
    """a transition / cut drawn into shot sid (its opacity / x tweens at its cut)"""
    return bool(re.search(rf'tl\.(?:fromTo|set)\("#s{sid}",\{{(?:opacity|x):', page))


def bytes_of(*p):
    return [open(x, "rb").read() for x in p]


os.chdir(TMP)
try:
    # ------------------------------------------------------------------------------------------------------------------------
    print("1. a plain video: a no-footage shot between two sentences holds the shot before it")
    SL = "_ec_plain"
    SENTS = [("The old harbour was the busiest port on the whole coast.", 0.3),       # words 0.30 - 3.56
             ("Every morning the fishing boats came back full.", 5.0),                # (a 1.4 s pause before it)
             ("Traders sold the catch before the sun was up.", 9.0),
             ("Today the harbour is quiet again.", 13.0)]
    SHOTS = [{"id": 1, "start": 0.0, "queries": ["old harbour port"], "must_show": "the old harbour"},
             {"id": 2, "start": 3.9, "queries": ["harbour b-roll"], "must_show": "harbour b-roll", "ms_search": True},   # the pause
             {"id": 3, "start": 5.0, "queries": ["fishing boats harbour"], "must_show": "fishing boats coming back"},
             {"id": 4, "start": 9.0, "queries": ["fish market traders"], "must_show": "fish market traders", "ms_search": True},
             {"id": 5, "start": 13.0, "queries": ["quiet harbour"], "must_show": "a quiet harbour"}]
    words = project(SL, SENTS, json.loads(json.dumps(SHOTS)), {1, 3, 5}, 16.0)
    pd = os.path.join("projects", SL)
    before = bytes_of(os.path.join(pd, "plan.json"), os.path.join(pd, "sources.json"))
    page, said = build(SL)                                     # (the case: shot 2 has no footage, no caption - its must_show is its
    #                                                            search - and no word is said over it; 2026-11-23: no card words exist
    #                                                            any more - tools/no_footage_selftest.py)
    plan = json.load(open(os.path.join(pd, "plan.json"), encoding="utf-8"))
    ok(not empty_cards(page, plan), f"no card with an empty body in the built page ({empty_cards(page, plan)})")
    ok(not els_of(page, 2), f"shot 2 draws no picture or card of its own ({[x['line'][:90] for x in els_of(page, 2)]})")
    e1 = els_of(page, 1)
    ok(len(e1) == 1 and e1[0]["tag"] == "video" and abs(e1[0]["start"] + e1[0]["dur"] - 5.0) < 0.01,
       f"shot 1's clip runs on over shot 2, to its end at 5.00 s (one element, one camera move) ({[(x['start'], x['dur']) for x in e1]})")
    ok("[build] WARNING shot 2: no footage and no words - held shot 1" in said,
       "the build says it: '[build] WARNING shot 2: no footage and no words - held shot 1'", said[-600:])
    ok(not cut_into(page, 2) and cut_into(page, 3), "no cut into shot 2 (no transition, no flash) - shot 3 still cuts in")
    e3 = els_of(page, 3)
    ok(e3 and e1 and e3[0]["trk"] != e1[0]["trk"], f"shot 3's clip sits on the other track than shot 1's, which it fades in over "
       f"({e1[0]['trk'] if e1 else None} / {e3[0]['trk'] if e3 else None})")
    ok(card_text(page, 4) is None and not els_of(page, 4) and "[build] WARNING shot 4: no footage - held shot 3 (never its search or "
       "a line as a card)" in said, f"shot 4 (no footage, but its words): held by shot 3 too - never a card (2026-11-23, channel-test "
       f"item 7) ({card_text(page, 4)!r}, {len(els_of(page, 4))} element(s))", said[-600:])
    ok(bytes_of(os.path.join(pd, "plan.json"), os.path.join(pd, "sources.json")) == before,
       "plan.json and sources.json are never written by the build (the next build decides again)")

    # ------------------------------------------------------------------------------------------------------------------------
    print("2. the first shot with no footage and no words: the shot after it starts on its cut")
    SL2 = "_ec_first"
    SENTS2 = [("Nobody expected the old harbour to come back.", 1.6), ("But the boats returned one by one.", 5.4)]
    SHOTS2 = [{"id": 1, "start": 0.0, "queries": ["harbour footage", "harbour b-roll"], "must_show": "establishing"},
              {"id": 2, "start": 1.6, "queries": ["old harbour"], "must_show": "the old harbour"},
              {"id": 3, "start": 5.4, "queries": ["boats returning"], "must_show": "boats returning"}]
    project(SL2, SENTS2, SHOTS2, {2, 3}, 8.5)
    page, said = build(SL2)
    e1, e2 = els_of(page, 1), els_of(page, 2)
    ok(len(e1) == 1 and e1[0]["tag"] == "video" and e1[0]["start"] == 0.0 and abs(e1[0]["dur"] - 5.4) < 0.01 and not e2,
       f"the voice-over starts at 1.6 s, the opening shot ('establishing') has nothing: shot 2's clip plays from 0.00 s to its end "
       f"(5.40 s) - one element ({[(x['start'], x['dur'], x['src']) for x in e1]}, shot 2: {len(e2)} element(s))")
    ok("[build] WARNING shot 1: no footage and no words - held shot 2" in said and not empty_cards(page, {"shots": SHOTS2}),
       "...'held shot 2' said; no empty card", said[-500:])
    ok(not cut_into(page, 2) and cut_into(page, 3), "no cut at 1.6 s (the clip runs on), shot 3 cuts in as before")

    # ------------------------------------------------------------------------------------------------------------------------
    print("3. what an empty card is; a plan card left empty by hand; a template card")
    ce = HB.card_empty
    ok(ce({"text": ""}) and ce({"text": " \n "}) and ce({}) and ce({"type": "list", "items": []}) and ce({"type": "list", "items": [{"text": ""}]})
       and ce({"type": "stat"}) and not ce({"text": "Vice City"}) and not ce({"text": "", "kicker": "CHAPTER 2"})
       and not ce({"type": "list", "items": ["a", ""]}) and not ce({"type": "stat", "value": 7, "label": "years"}),
       "card_empty: no text / no item / no stat = empty; a kicker or a single item is something to read")
    SL3 = "_ec_hand"
    SHOTS3 = [{"id": 1, "start": 0.0, "queries": ["old harbour port"], "must_show": "the old harbour"},
              {"id": 2, "start": 5.0, "kind": "card", "card": {"type": "statement", "text": ""}},   # its text removed by hand
              {"id": 3, "start": 9.0, "kind": "card", "card": {"type": "statement", "text": "THE CATCH"}},
              {"id": 4, "start": 13.0, "queries": ["quiet harbour"], "must_show": "a quiet harbour"}]
    project(SL3, SENTS, SHOTS3, {1, 4}, 16.0)
    page, said = build(SL3)
    ok(not els_of(page, 2) and "[build] WARNING shot 2: no footage and no words - held shot 1" in said
       and card_text(page, 3) == "THE CATCH",
       "a plan card whose text was removed by hand is held too (never its bare stage); a card with words stays", said[-400:])

    # ------------------------------------------------------------------------------------------------------------------------
    print("4. a GTA 6 video (a fake official pack): the gap tier, at the fetch and at the build")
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
    LIB = os.path.join(TMP, "lib")
    for d in ("media", "cat", "gameplay"):
        os.makedirs(os.path.join(LIB, d))
    json.dump({"videos": {"trailer2": {"id": off["trailer2"]["id"], "title": off["trailer2"]["title"],
                                       "shots": [dict({"a": a, "b": b, "d": d, "tags": t}, **x) for a, b, d, t, x in MOMENTS]}}},
              open(os.path.join(LIB, "shots.json"), "w", encoding="utf-8"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=640x360:r=25:d=12", "-c:v", "libx264", "-preset",
                    "ultrafast", "-pix_fmt", "yuv420p", os.path.join(LIB, "media", "trailer2.mp4")], check=True)
    G6.ROOT, G6.SHOTS_P, G6.MEDIA_D, G6.CAT_D, G6.GP_D = TMP, os.path.join(LIB, "shots.json"), os.path.join(LIB, "media"), \
        os.path.join(LIB, "cat"), os.path.join(LIB, "gameplay")
    G6.STATE_P, G6.NOTES_P = os.path.join(LIB, "state.json"), os.path.join(LIB, "notes.md")
    G6._IDF.clear()
    SG = "_ec_gta"
    GSENTS = [("Lucia walks out of the prison gate in her orange jumpsuit.", 0.3),     # words 0.30 - 3.26
              ("The police cruiser waits by the mural wall.", 5.0),
              ("And the speedboats race through the Keys at noon.", 8.4),               # words 8.40 - 11.06
              ("Every corner of this map is packed with life.", 13.0),
              ("Chapter two: the map.", 16.4),
              ("Nobody has seen anything like it before.", 19.8)]
    GSHOTS = [{"id": 1, "start": 0.0, "queries": ["GTA 6 Lucia prison jumpsuit"], "must_show": "Lucia in an orange prison jumpsuit"},
              {"id": 2, "start": 3.6, "queries": ["GTA 6 trailer 2 b-roll"], "must_show": "GTA 6 trailer 2 b-roll", "ms_search": True},
              {"id": 3, "start": 5.0, "queries": ["GTA 6 police cruiser mural wall"], "must_show": "a police cruiser by a mural wall"},
              {"id": 4, "start": 8.4, "queries": ["GTA 6 speedboat Leonida Keys"], "must_show": "a speedboat in the Leonida Keys"},
              {"id": 5, "start": 11.6, "queries": ["GTA 6 delay report news"], "must_show": "GTA 6 delay report news",
               "ms_search": True},                                             # a NEWS line in the pause: left to its article
              {"id": 6, "start": 13.0, "queries": ["GTA 6 map packed with life"], "must_show": "every corner of the GTA 6 map"},
              {"id": 7, "start": 16.4, "kind": "card", "template": {"type": "gh_chapter", "n": 2, "title": "The map"}},
              {"id": 8, "start": 19.8, "queries": ["GTA 6 nobody has seen"], "must_show": "something nobody has seen"}]
    project(SG, GSENTS, json.loads(json.dumps(GSHOTS)), set(), 23.0, style="gamehype", theme="gamehype", gta6=True, motion=True,
            subject="GTA 6")
    PG_ = os.path.join(TMP, "projects", SG)
    os.remove(os.path.join(PG_, "sources.json"))
    reg = lambda p=PG_: json.load(open(os.path.join(p, "sources.json"), encoding="utf-8"))   # noqa: E731
    ok(G6.wants(SG) and not G6.needs_pack(SG) and not G6.news_line(GSHOTS[1]) and G6.news_line(GSHOTS[4]),
       "the case: a GTA 6 video, the official pack on this PC; shot 2 (between two sentences) is a GTA line, shot 5 a news line")
    quiet(G6.place, SG)                                                        # the page's step before the fetch
    pl = json.load(open(os.path.join(PG_, "plan.json"), encoding="utf-8"))
    cx = types.SimpleNamespace(slug=SG, plan=pl, reg=reg(), reg_path=os.path.join("projects", SG, "sources.json"),
                               root=os.path.join("projects", SG), redo=None, retry=False, inj=set(), dirty=set(),
                               counted=lambda s: True, live=types.SimpleNamespace(shot_done=lambda *a, **k: None, n=len(GSHOTS)),
                               found=types.SimpleNamespace(save=lambda: None))
    real = {k: getattr(F, k) for k in ("_shot", "_finish")}
    lanes0 = F.netproxy.lanes
    try:
        F._shot = lambda cx_, si, shot, rt: dict(NONE)                         # every search of this run finds nothing
        F._finish = lambda cx_: F._gta_gaps(cx_)
        F.netproxy.lanes = lambda *a, **k: []
        _, said = quiet(F._one_lane, cx, None)
    finally:
        for k, v in real.items():
            setattr(F, k, v)
        F.netproxy.lanes = lanes0
    now = reg()
    ok((now.get("2") or {}).get("file") and (now["2"].get("gta6") or "").startswith("trailer2:"),
       f"on a current copy the fetch's gap tier DOES fill the shot between two sentences (pack on the PC): {now.get('2', {}).get('gta6')}",
       said[-500:])
    ok(not (now.get("5") or {}).get("file"), "the news line between two sentences is left to its article (the tier's rule) - no clip")
    rg = now
    rg["2"] = dict(NONE)                                                       # the shot reaches the build with no clip after all
    for f in os.listdir(os.path.join(PG_, "media")):
        if f.split(".")[0] == "shot_2":
            os.remove(os.path.join(PG_, "media", f))
    json.dump(rg, open(os.path.join(PG_, "sources.json"), "w", encoding="utf-8"))
    page, said = build(SG)
    now = reg()
    e2 = els_of(page, 2)
    ok((now.get("2") or {}).get("file") and (now["2"].get("gta6") or "").startswith("trailer2:") and now["2"].get("gap")
       and os.path.isfile(os.path.join(PG_, now["2"]["file"])),
       f"the BUILD asks studio.gta6: shot 2 gets the gap tier's moment of its line, in sources.json ({now.get('2')})", said[-800:])
    ok(len(e2) == 1 and e2[0]["tag"] in ("img", "video") and "card" not in e2[0]["cls"] and "shot 2: no footage and no words - a "
       "moment of GTA 6 instead" in said,
       f"...and plays it: its own picture, never a card ({[x['line'][:100] for x in e2]})", said[-800:])
    ok(not els_of(page, 5) and "[build] WARNING shot 5: no footage and no words - held shot 4" in said,
       "the news line between two sentences (no moment for it, by design) holds shot 4's picture", said[-800:])
    ok(not empty_cards(page, json.load(open(os.path.join(PG_, "plan.json"), encoding="utf-8"))),
       f"no card with an empty body in the GTA 6 video ({empty_cards(page, pl)})")
    e7 = els_of(page, 7)
    ok(len(e7) == 1 and "card" in e7[0]["cls"].split(), "the chapter card (a template card by design) keeps its card stage")
    print("   ...a render part asks its video's own project")
    rg = reg()
    rg["2"] = dict(NONE)
    for f in os.listdir(os.path.join(PG_, "media")):
        if f.split(".")[0] == "shot_2":
            os.remove(os.path.join(PG_, "media", f))
    json.dump(rg, open(os.path.join(PG_, "sources.json"), "w", encoding="utf-8"))
    from studio import slice as SLC
    _, said_sl = quiet(SLC.slice_project, SG, 2)
    P1, P2 = os.path.join(TMP, "projects", SG + "_p1"), os.path.join(TMP, "projects", SG + "_p2")
    ok(os.path.isdir(P1) and os.path.isdir(P2) and "2" in reg(P1) and not reg(P1)["2"].get("file"),
       "sliced into 2 render parts; part 1 holds shot 2 with no clip", said_sl[-300:])
    page1, said1 = build(SG + "_p1")
    ok((reg().get("2") or {}).get("file") and (reg(P1).get("2") or {}).get("file") == reg()["2"]["file"]
       and len(els_of(page1, 2)) == 1 and "card" not in els_of(page1, 2)[0]["cls"],
       f"part 1's build gives shot 2 the gap tier's moment in the VIDEO's sources.json (and the part's own copy) and plays it "
       f"({reg().get('2', {}).get('gta6')})", said1[-600:])
    page2, said2 = build(SG + "_p2")
    p2 = json.load(open(os.path.join(P2, "plan.json"), encoding="utf-8"))
    e5, e6 = els_of(page2, 5), els_of(page2, 6)
    ok(p2["shots"][0]["id"] == 5 and len(e5) == 1 and e5[0]["start"] == 0.0 and not e6
       and "[build] WARNING shot 5: no footage and no words - held shot 6" in said2 and not empty_cards(page2, p2),
       f"part 2 opens on the news line in the pause: shot 6's picture starts on its cut ({[(x['start'], x['dur'], x['src']) for x in e5]})",
       said2[-600:])
    for p in (P1, P2):
        SLC._remove_part(p)                                                    # (its media/ is a junction: unlinked first)

    # ------------------------------------------------------------------------------------------------------------------------
    print("5. needs_pack: only the member's own TAGGED GTA 6 recordings replace the official pack")
    for f in os.listdir(os.path.join(LIB, "media")):                           # no official pack on this "PC" now
        os.remove(os.path.join(LIB, "media", f))
    G6._IDF.clear()
    gpd = os.path.join(LIB, "gameplay", "g1")
    os.makedirs(gpd)
    shutil.copy(CLIP, os.path.join(gpd, "clip.mp4"))
    meta = {"name": "my Vice City drive", "file": "clip.mp4", "added": 1}
    json.dump(meta, open(os.path.join(gpd, "meta.json"), "w", encoding="utf-8"))
    TAGS = {"shots": [{"a": 0.15, "b": 3.9, "d": "a sunset over the sea; a beach with people", "tags": ["sea", "people"], "violence": 0,
                       "dark": False}, {"a": 4.15, "b": 7.9, "d": "a city skyline at night with neon lights", "tags": ["lights"],
                                        "violence": 0, "dark": False}], "tagged": 1, "by": "siglip"}
    ok(G6.needs_pack(SG), "a recording of the member's own that is NOT tagged yet never replaces the pack (the page gets the pack)")
    try:
        _, _s = quiet(G6.place, SG, gaps=True)
        refusal = ""
    except SystemExit as e:
        refusal = str(e)
    ok("not tagged yet" in refusal and "gameplay tag g1" in refusal,
       f"...and place says why it has no moment: the recording not tagged yet, with the command ({refusal[:200]})")
    json.dump({"error": "the tagger could not read the video"}, open(os.path.join(gpd, "tags.json"), "w", encoding="utf-8"))
    ok(G6.needs_pack(SG), "a recording whose tagging failed never replaces it either")
    json.dump(TAGS, open(os.path.join(gpd, "tags.json"), "w", encoding="utf-8"))
    json.dump(dict(meta, name="a creator's drive", creator={"channel": "SomeCreator", "url": "https://www.youtube.com/watch?v=x",
                                                             "title": "GTA 6 drive", "vid": "x", "t": 0.0, "via": "link",
                                                             "site": "youtube", "link": "https://youtu.be/x", "checked": True}),
              open(os.path.join(gpd, "meta.json"), "w", encoding="utf-8"))
    ok(G6.needs_pack(SG), "another creator's pasted clip (tagged, looked at) never replaces it - it is never a calm moment")
    json.dump(meta, open(os.path.join(gpd, "meta.json"), "w", encoding="utf-8"))
    G6._IDF.clear()
    ok(not G6.needs_pack(SG), "the member's OWN tagged GTA 6 recording does, as before (the gap tier's calm moments come from it)")
    json.dump(dict(meta, game="gta5"), open(os.path.join(gpd, "meta.json"), "w", encoding="utf-8"))
    ok(G6.needs_pack(SG), "...a GTA 5 capture never did (as before)")
    os.remove(os.path.join(gpd, "tags.json"))
    json.dump(meta, open(os.path.join(gpd, "meta.json"), "w", encoding="utf-8"))
    stop = F.no_pack_stop(SG) or ""
    src_ = open(F.__file__, encoding="utf-8").read()
    ok("WITHOUT THE OFFICIAL FOOTAGE PACK" in stop and "gameplay tag g1" in stop and "_np = no_pack_stop(slug)" in src_,
       f"the console fetch stops for the pack and says how the recording counts: tag it ({stop[-260:]})")

    # ------------------------------------------------------------------------------------------------------------------------
    print("6. What's new")
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    ids = [x.get("id") for x in wn]
    is_fix = lambda x: str(x.get("title", "")).startswith(("Fix:", "Fixes:"))   # noqa: E731
    e = next((x for x in wn if x.get("id") == "2026-11-22-no-empty-card"), {})
    fix = next((j for j, x in enumerate(wn) if is_fix(x)), -1)
    i = ids.index(e["id"]) if e else -1
    txt = json.dumps(e, ensure_ascii=False)
    v5 = ids.index("2026-11-16-v5") if "2026-11-16-v5" in ids else -1
    ok(e and 0 <= fix <= i and all(is_fix(x) for x in wn[fix:i + 1]) and v5 == 0 and e.get("items") and e.get("try")
       and re.search(r"GTA 6", txt) and re.search(r"\bcard\b", txt) and re.search(r"tagged", txt)
       and not any(x in txt for x in (".py", "studio.", "/api/", "--", "must_show", "hf_build", "needs_pack")) and len(set(ids)) == len(ids),
       f"What's new: a Fix: entry at the head of the Fix block (newer Fix entries may sit above it; V5 stays on top), plain words "
       f"({e.get('id')} at {i}, the Fix block starts at {fix})")
finally:
    os.chdir(ROOT)
    for d in (os.path.join(TMP, "projects", "_ec_gta_p1"), os.path.join(TMP, "projects", "_ec_gta_p2")):
        m_ = os.path.join(d, "media")
        if os.path.isdir(d) and (os.path.islink(m_) or getattr(os.path, "isjunction", lambda p: False)(m_)):
            with contextlib.suppress(OSError):
                os.unlink(m_) if os.path.islink(m_) else os.rmdir(m_)          # (a junction: never deleted through)
    shutil.rmtree(TMP, ignore_errors=True)
    shutil.rmtree(os.environ["YTA_SCRIPT_LAB"], ignore_errors=True)
if BAD:
    print(f"\n{len(BAD)} FAILED of {N[0]} checks:")
    for b in BAD:
        print("  -", b)
    sys.exit(1)
print(f"ALL OK ({N[0]} checks)")
