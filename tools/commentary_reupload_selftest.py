"""Commentary videos take the work's scenes from any clean upload (2026-11-17, the owner's decision, word for word: "the intentional
limit should be lifted, its members call anyway and they just need brolls") - a dry run: NO YouTube, no network (every connection
out of this PC is refused and counted), never the member's .env / cookies / proxy files (studio.netproxy points at a temp folder);
a fake search + download around the real shot loop.

  .venv\\Scripts\\python.exe tools\\commentary_reupload_selftest.py     -> "ALL OK (N checks)" or every failed check

R1 the title rules (studio.commentary): any_upload=True - a commentary video - takes a clean re-upload, a scene / clip compilation
   and a fan upload of the work's own scenes from ANY channel; still never another creator's voice or brand (a facecam, commentary,
   reaction, review, essay, edit, AMV, a recap of another channel), an uploader's burnt-in subtitles ("Eng Sub"), a whole episode /
   film, a fan animation / AI remake (a dub passes since the 2026-11-18 review: only its sound differs), and never a trailer / teaser / "Official" title on a channel that is not the
   work's own (the fake trailers: fan art passed off as official); an official channel's upload passes as before (its own recap
   too); any_upload=False - a GTA 6 video, every older caller - is the official-only rule, unchanged.
R2 the real shot loop of a commentary plan: a line whose only clean clips are re-uploads gets one - its uploader and link in
   sources.json (the credit) and "reupload": true; a re-upload's picture gets the clean-picture checks (another creator's burnt-in
   captions / logo / watermark, a QR sponsor read, a talking head on a title that is no scene / clip) - an official upload's never;
   a facecam / reaction / subtitled re-upload is never downloaded; an official upload of the scene goes first, even listed after a
   re-upload that names more of the line's words.
R3 unchanged rules: a non-commentary video (a broadcaster's title on another channel is still a re-upload, every clip gets the
   overlay check); a GTA 6 video keeps official uploads only (GTA 6 Farm's own switch decides other creators' clips).
R4 the docs say it: the commentary-niches skill (no "official-channel footage only", no "never pirated copies"), CLAUDE.md, AGENTS.md,
   app.status's COMMENTARY VIDEO block, the review / line-check prompts; What's new's Fix entry heads the Fix block in plain words.
R5 the review's findings (2026-11-18): a clean upload's label ("No Commentary", "No Facecam", a dub) never refuses it; a reaction /
   streamer channel or a title of one always does; another channel's upload over 20 min (a whole episode / film) too; more subtitle
   forms; the any-upload rule never hangs on GTA 6 Farm's broad words (trailer 2, Lucia, Rockstar); a re-upload's picture always gets
   the face check; official channels first across ALL the shot's searches; a refusal says its real reason; a re-uploader the review
   refused for its logo is banned (never an official channel); the review sheet / line check mark a RE-UPLOAD - its subtitles are
   its uploader's, an official channel's own are fine; the make-video skill no longer says official-only.
R6 a commentary video's stills from ANY web page (2026-11-17 15:45, the same decision): a fan wiki / review page's words never refuse
   its picture, fan art always does, the publisher's / a database's own picture first, the page kept for the credit.
"""
import contextlib, io, json, os, re, shutil, socket, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
TMP = tempfile.mkdtemp(prefix="commentary_reupload_selftest_")
for k in ("YTA_PROXY", "YTA_PROXIES", "YTA_LANES_DIRECT", "YTA_MAX_LANES", "YTA_LANES_COOKIES", "YTA_NO_RANGES", "YTA_GATE_EXP",
          "YTA_NO_OVERLAY", "http_proxy", "HTTP_PROXY", "https_proxy", "HTTPS_PROXY"):
    os.environ.pop(k, None)                                     # the member's own settings never leak into the dry run
os.environ["YTA_NO_GATE"] = "1"                                 # no SigLIP here (off for a commentary video's work footage anyway)
os.environ["YTA_NO_NVENC"] = "1"                                # the same encoder on every PC
os.environ["NO_PROXY"] = os.environ["no_proxy"] = ""
os.makedirs(os.path.join(TMP, "tmp"))
tempfile.tempdir = os.path.join(TMP, "tmp")
N, FAILED, NET = [0], [], []

_connect = socket.socket.connect


def _no_net(self, addr):                                        # no connection out of this PC during the whole test
    host = addr[0] if isinstance(addr, tuple) else str(addr)
    if host not in ("127.0.0.1", "::1", "localhost"):
        NET.append(host)
        raise OSError(f"commentary_reupload_selftest: no network ({host})")
    return _connect(self, addr)


socket.socket.connect = _no_net


def ok(cond, what):
    N[0] += 1
    try:
        c = bool(cond() if callable(cond) else cond)
    except Exception as e:                                      # noqa: BLE001 - the code before the fix: a crash is a failed check
        c, what = False, f"{what} (crashed: {type(e).__name__}: {str(e)[:160]})"
    print(("  ok  " if c else "  FAIL ") + what, flush=True)
    if not c:
        FAILED.append(what)


def read(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as fh:
        return fh.read()


from studio import netproxy, progress, fetch, gate as G, commentary as CM, enc as ENC   # noqa: E402
from app import status                                                                   # noqa: E402

netproxy.ENV_FILE, netproxy.LANE_DIR, netproxy.ROOT = os.path.join(TMP, ".env"), os.path.join(TMP, ".lanes"), TMP
open(netproxy.ENV_FILE, "w", encoding="utf-8").write("\n")
netproxy._STATE.clear()
ENC._CACHE = os.path.join(TMP, "yta_gpu_probe.json")           # never the PC's own probe cache
SAID = []
_say = netproxy.say
netproxy.say = lambda *a: (SAID.append(" ".join(map(str, a))), _say(*a))
progress.ROOT, status.PROJ = TMP, os.path.join(TMP, "projects")

try:
    # ================================================================================================ R1 the title rules
    print("R1 the title rules (studio.commentary): any uploader's clean upload of the work's scenes; never another creator's voice or brand")
    q = "Doctor Doom Fantastic Four scene"
    nq = "Naruto vs Pain fight scene"
    for qq, t, ch in ((q, "All Doctor Doom Scenes | Fantastic Four 2005 [4K]", "SceneHub"),                 # a scene compilation
                      (q, "Doctor Doom vs Fantastic Four 1080p HD", "Marvel Movies Vault"),                  # a clean re-upload
                      (q, "Fantastic Four Doctor Doom final fight", "Disney Lover 2005"),                    # a fan upload of its scene
                      (q, "Victor Von Doom's Arm Mutation Scene | Fantastic Four (2005) 4K HDR Movie Clip", "Filmey Box"),
                      (nq, "Naruto vs Pain Full Fight English Dub [1080p]", "AnimeScenesHD"),
                      (nq, "Naruto Shippuden - Naruto vs Pain (Full Fight)", "Shinobi Clips"),
                      (nq, "Naruto vs Pain | Best Moments Compilation", "Konoha Archive")):
        ok(lambda: CM.work_title(t, ch, qq, None, any_upload=True) and CM.title_names(qq, t) and not CM.work_title(t, ch, qq, None)
           and G.title_reason(t, qq.lower(), work=True, any_upload=True) is None,
           f"a clean upload of the work's own scenes passes for a commentary video from any channel (the official-only rule refuses "
           f"it, as before): '{t}' [{ch}]")
    for qq, t, ch in (("Elden Ring Malenia boss fight", "Elden Ring Malenia Boss Fight Gameplay (Facecam)", "Asmongold Clips"),
                      ("Elden Ring Malenia boss fight", "Elden Ring Malenia boss fight gameplay with commentary", "xQc Clips"),
                      (nq, "Naruto vs Pain REACTION - First Time Watching", "Anime Reacts"),
                      (nq, "Naruto vs Pain fight scene | My Thoughts", "Otaku Talks"),
                      (nq, "Naruto vs Pain Explained", "Anime Lore Explained"),
                      (nq, "Naruto vs Pain fight scene review", "Weeb Reviews"),
                      (nq, "Naruto vs Pain [AMV] - Phonk", "AMV Zone"),
                      (nq, "Naruto vs Pain Edit 4K", "Shinobi Edits"),
                      (nq, "Naruto vs Pain Full Fight [ENG SUB]", "Anime Subbed"),
                      (nq, "Naruto vs Pain Full Fight English Subbed 1080p", "Anime Subbed"),
                      (nq, "Naruto vs Pain (Sub) HD", "Anime Subbed"),
                      ("Naruto Shippuden Pain scene", "Naruto Shippuden Episode 167 Full Episode", "Free Anime"),
                      (nq, "Naruto vs Pain fight scene | Fan Animation", "StickStudios"),
                      (nq, "Naruto vs Pain AI remake", "Future Anime"),
                      (q, "Fantastic Four full movie HD", "Free Movies"),
                      ("Doctor Doom origin Reed Richards panel", "Doctor Doom Origin Recap", "Comic Drake"),
                      (q, "FANTASTIC FOUR 2: Doctor Doom - Official Teaser Trailer (2026)", "Screen Culture"),
                      ("Avengers Secret Wars trailer", "AVENGERS: SECRET WARS - Official Trailer (2027) | Marvel Studios", "KH Studio"),
                      ("Avengers Doomsday Doctor Doom trailer", "Avengers: Doomsday Trailer - Doctor Doom vs The Council of Kangs", "timeory"),
                      (nq, "Naruto vs Pain | Official Clip", "Anime Hub 4K")):
        ok(lambda: not CM.work_title(t, ch, qq, None, any_upload=True) and CM.upload_why(t, ch, qq, None, any_upload=True),
           f"still refused from another channel (its voice / brand, subtitles, a whole episode, fan art passed off as official): "
           f"'{t}' [{ch}] - {CM.upload_why(t, ch, qq, None, any_upload=True) if hasattr(CM, 'upload_why') else '?'}")
    for qq, t, ch in ((q, "Doctor Doom Origin Scene | FANTASTIC FOUR (2015) Movie CLIP HD", "JoBlo Movie Clips"),
                      (nq, "Naruto vs Pain | Naruto Shippuden", "Crunchyroll"),
                      ("Toy Story 5 official teaser", "Toy Story 5 | Official Teaser Trailer", "Pixar"),
                      ("Doctor Doom origin Reed Richards panel", "The Comics History of Doctor Doom | Marvel Recap - Parts 1-3",
                       "Marvel Entertainment")):
        ok(lambda: CM.work_title(t, ch, qq, None) and CM.work_title(t, ch, qq, None, any_upload=True)
           and CM.upload_why(t, ch, qq, None, any_upload=True) is None,
           f"an official channel's upload passes either way (its trailer, its own recap): '{t}' [{ch}]")
    ct = "Naruto vs Pain | Best Moments Compilation"
    ok(lambda: G.title_reason(ct, nq.lower(), work=True, any_upload=True) is None
       and "compilation" in (G.title_reason(ct, nq.lower(), work=True) or ""),
       "gate.title_reason: a scene compilation passes for a commentary video that takes any upload; the official-only rule (a GTA 6 "
       "video) still refuses it")
    ok(lambda: "trailer" in CM.upload_why("FANTASTIC FOUR 2: Doctor Doom - Official Teaser Trailer (2026)", "Screen Culture", q, None,
                                          any_upload=True).lower()
       and "subtitles" in CM.upload_why("Naruto vs Pain Full Fight [ENG SUB]", "Anime Subbed", nq, None, any_upload=True).lower(),
       "the reason says why: another channel's trailer / 'Official' title, its uploader's subtitles")

    # ================================================================================================ R2 the real shot loop
    print("R2 the real shot loop of a commentary plan: re-uploads used, with credit; their picture checked; official first")
    GOOD = os.path.join(TMP, "good.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=30", "-t", "14", "-c:v", "libx264",
                    "-preset", "veryfast", "-pix_fmt", "yuv420p", GOOD], capture_output=True, check=True)
    HITS, got = {}, []
    CALLS = {"overlay": [], "qr": [], "face": [], "lookup": []}
    CAPT, LOGO, FACE = {"nrcaption1"}, {"fflogo0001"}, {"nrfaceup01"}

    def fake_dl(vid, dest, start, dur, total=0, tell=None):     # (the hit's own title and channel, as the lookup gives them)
        got.append(vid)
        shutil.copy(GOOD, dest)
        h = HITS.get(vid) or {}
        return {"title": h.get("title", vid), "uploader": h.get("channel", "Someone"), "channel": h.get("channel", "Someone"),
                "license": "Standard YouTube License"}

    def fake_overlay(path, line_text="", owner=None):           # another creator's burnt-in captions / logo on these clips
        vid = got[-1] if got else None
        CALLS["overlay"].append(vid)
        if vid in CAPT:
            return "burnt-in captions / text bar (4 of 5 frames)"
        if vid in LOGO:
            return "another channel's logo / watermark burnt in (corner at 560,12 64x30 of 640 px, strokes 0.31)"
        return None

    def fake_qr(path):
        CALLS["qr"].append(got[-1] if got else None)
        return False

    def fake_face(path):                                        # a big face in most frames: a facecam / presenter
        vid = got[-1] if got else None
        CALLS["face"].append(vid)
        return vid in FACE

    def fake_lookup(vid):
        CALLS["lookup"].append(vid)
        raise RuntimeError(f"ERROR: [youtube] {vid}: Video unavailable")

    def dry(slug, shots, hits, extra=None, search=None):
        d = os.path.join(TMP, "projects", slug)
        os.makedirs(d, exist_ok=True)
        json.dump({"subject": "", "photo_every": 0, **(extra or {}), "shots": shots}, open(os.path.join(d, "plan.json"), "w", encoding="utf-8"))
        json.dump({"duration": shots[-1]["start"] + 10.0}, open(os.path.join(d, "words.json"), "w", encoding="utf-8"))
        got.clear(); SAID.clear()
        for v in CALLS.values():
            v.clear()
        HITS.update({h["id"]: h for h in hits})
        saved = (fetch._yt_search, fetch.yt_download, fetch.SEARCH_GAP_S, G.overlay_reason, fetch.has_qr, fetch.has_talking_head,
                 fetch._lookup, fetch.web_image, fetch.local_stock, fetch._net_ok)
        fetch._yt_search = ((lambda q, limit=8, cc=True, own_login=True: [dict(h) for h in search(q)]) if search else
                            (lambda q, limit=8, cc=True, own_login=True: [dict(h) for h in hits]))
        fetch.yt_download, fetch.SEARCH_GAP_S = fake_dl, 0
        G.overlay_reason, fetch.has_qr, fetch.has_talking_head, fetch._lookup = fake_overlay, fake_qr, fake_face, fake_lookup
        fetch.web_image = lambda *a, **k: None                  # no web search in a dry run
        fetch.local_stock = lambda *a, **k: None
        fetch._net_ok = lambda timeout=5.0: True
        os.chdir(TMP)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                fetch._fetch(slug)
        finally:
            os.chdir(ROOT)
            (fetch._yt_search, fetch.yt_download, fetch.SEARCH_GAP_S, G.overlay_reason, fetch.has_qr, fetch.has_talking_head,
             fetch._lookup, fetch.web_image, fetch.local_stock, fetch._net_ok) = saved
        rp = os.path.join(d, "rejected.jsonl")
        rej = open(rp, encoding="utf-8").read() if os.path.exists(rp) else ""
        return json.load(open(os.path.join(d, "sources.json"), encoding="utf-8")), list(SAID), rej

    COM = {"commentary": True, "any_license": True}
    naruto = [{"id": 1, "kind": "video", "start": 0, "text": "Naruto finally faces Pain in the ruins of the village",
               "queries": [nq]}]
    hits = [{"id": "nrfacecam1", "title": "Naruto vs Pain Full Fight (Facecam)", "channel": "Anime Reacts", "channel_is_verified": None,
             "duration": 600},
            {"id": "nrsubbed01", "title": "Naruto vs Pain Full Fight [ENG SUB]", "channel": "Anime Subbed", "channel_is_verified": None,
             "duration": 420},
            {"id": "nrcaption1", "title": "Naruto vs Pain Full Fight 1080p", "channel": "Shinobi Uploads", "channel_is_verified": None,
             "duration": 420},
            {"id": "nrclean001", "title": "Naruto vs Pain - Full Fight (English Dub)", "channel": "Konoha Scenes",
             "channel_is_verified": None, "duration": 420}]
    try:
        reg, said, rej = dry("naruto", naruto, hits, COM)
    except Exception as e:                                      # noqa: BLE001 - reported by the checks below
        reg, said, rej = {}, [f"crashed: {type(e).__name__}: {e}"], ""
    e1 = reg.get("1") or {}
    ok(e1.get("id") == "nrclean001" and e1.get("kind") == "video",
       f"a line whose only clean clips are re-uploads gets one (it was a card: 'not an official upload of the work') "
       f"({e1.get('id') or e1.get('kind')}, downloaded {got})")
    ok(e1.get("channel") == "Konoha Scenes" and e1.get("url") == "https://www.youtube.com/watch?v=nrclean001"
       and e1.get("title") == "Naruto vs Pain - Full Fight (English Dub)" and e1.get("reupload") is True,
       f"...credited: its uploader, link and title in sources.json, marked \"reupload\": true (credit the studio) ({e1})")
    ok("nrfacecam1" not in got and "nrsubbed01" not in got and "facecam" in rej.lower() and "sub" in rej.lower(),
       f"a facecam / reaction re-upload and a subtitled one ('ENG SUB': its uploader's captions) are never downloaded - refused by "
       f"title, named in rejected.jsonl ({got})")
    ok(got[:1] == ["nrcaption1"] and "burnt-in captions" in rej and CALLS["overlay"][:2] == ["nrcaption1", "nrclean001"]
       and CALLS["qr"] == ["nrcaption1", "nrclean001"],
       f"a re-upload's picture gets the clean-picture checks: another creator's burnt-in captions refuse it (the next one is used), "
       f"the QR sponsor-read check runs ({CALLS['overlay']}, qr {CALLS['qr']})")
    ff = [{"id": 1, "kind": "video", "start": 0, "text": "Doom unmasks himself in front of the Fantastic Four",
           "queries": ["Doctor Doom Fantastic Four 2005 scene"]}]
    hits = [{"id": "fflogo0001", "title": "Doctor Doom Unmasked Scene | Fantastic Four (2005) 4K", "channel": "Movie Scenes Daily",
             "channel_is_verified": None, "duration": 300},
            {"id": "ffreup0001", "title": "Doctor Doom Arm Mutation Scene | Fantastic Four (2005) Victor Von Doom 4K",
             "channel": "Filmey Box", "channel_is_verified": True, "duration": 300},
            {"id": "ffoffic001", "title": "Fantastic Four (2005) - Doom Unmasked Scene | Movieclips", "channel": "Movieclips",
             "channel_is_verified": True, "duration": 160}]
    try:
        reg, said, rej = dry("ffdoom", ff, hits, COM)
    except Exception as e:                                      # noqa: BLE001
        reg, said, rej = {}, [f"crashed: {type(e).__name__}: {e}"], ""
    e1 = reg.get("1") or {}
    ok(e1.get("id") == "ffoffic001" and got == ["ffoffic001"] and "reupload" not in e1 and CALLS["overlay"] == []
       and CALLS["qr"] == [],
       f"an official upload of the scene goes first - listed after two re-uploads that name more of the line's words - and its "
       f"picture gets no overlay / QR check (an official channel's own logo is never a refusal) ({e1.get('id')}, {got}, "
       f"{CALLS['overlay']})")
    hits_ff = list(hits)
    hits = [h for h in hits if h["id"] != "ffoffic001"]
    try:
        reg, said, rej = dry("ffdoom2", ff, hits, COM)
    except Exception as e:                                      # noqa: BLE001
        reg, said, rej = {}, [f"crashed: {type(e).__name__}: {e}"], ""
    e1 = reg.get("1") or {}
    ok(e1.get("id") == "ffreup0001" and got == ["fflogo0001", "ffreup0001"] and "logo / watermark" in rej and e1.get("reupload") is True,
       f"no official upload: another creator's logo / watermark refuses the first re-upload, the clean one is used ({e1.get('id')}, "
       f"{got})")
    face = [{"id": 1, "kind": "video", "start": 0, "text": "Naruto stands alone against Pain", "queries": [nq]}]
    hits = [{"id": "nrfaceup01", "title": "Naruto vs Pain Fight 4K 60fps", "channel": "Uploader Cam", "channel_is_verified": None,
             "duration": 420},
            {"id": "nrclean002", "title": "Naruto vs Pain Full Fight HD", "channel": "Konoha Scenes", "channel_is_verified": None,
             "duration": 420}]
    try:
        reg, said, rej = dry("nrface", face, hits, COM)
    except Exception as e:                                      # noqa: BLE001
        reg, said, rej = {}, [f"crashed: {type(e).__name__}: {e}"], ""
    e1 = reg.get("1") or {}
    ok(e1.get("id") == "nrclean002" and "nrfaceup01" in CALLS["face"] and "talking head" in rej,
       f"a re-upload whose picture shows a big face (a facecam) under a title that names no scene / clip is refused by the face "
       f"check; the clean one is used ({e1.get('id')}, {got})")
    ok(not CALLS["lookup"], f"every hit carried its channel: no lookup ({CALLS['lookup']})")

    # ================================================================================================ R3 unchanged rules
    print("R3 unchanged rules: a non-commentary video, a GTA 6 video")
    shark = [{"id": 1, "kind": "video", "start": 0, "text": "a great white shark breaches the surface",
              "queries": ["great white shark breaching"]}]
    hits = [{"id": "bbcreup001", "title": "Planet Earth II: Great White Shark Breach | BBC Earth", "channel": "Shark Clips HD",
             "duration": 300},
            {"id": "sharkok001", "title": "Great white shark breaching 4K", "channel": "Ocean Films", "duration": 300}]
    try:
        reg, said, rej = dry("shark", shark, hits, {"commentary": False, "any_license": True})
    except Exception as e:                                      # noqa: BLE001
        reg, said, rej = {}, [f"crashed: {type(e).__name__}: {e}"], ""
    e1 = reg.get("1") or {}
    ok(e1.get("id") == "sharkok001" and "bbcreup001" not in got and "a re-upload: " in rej and "reupload" not in e1
       and "sharkok001" in CALLS["overlay"] and not any("commentary video" in x for x in said),
       f"a non-commentary video: a broadcaster's title on another channel is still refused as a re-upload, the clip it uses got the "
       f"overlay check as always, no commentary rule ({e1.get('id')}, {got}, {CALLS['overlay']})")
    gta = [{"id": 1, "kind": "video", "start": 0, "text": "Lucia drives through Vice City at night",
            "queries": ["Grand Theft Auto VI Lucia Vice City scene"]}]
    hits = [{"id": "gtareup001", "title": "Grand Theft Auto VI Lucia Vice City scene 4K", "channel": "GTA Clips Daily",
             "channel_is_verified": None, "duration": 200},
            {"id": "gtarock001", "title": "Grand Theft Auto VI: Lucia in Vice City", "channel": "Rockstar Games",
             "channel_is_verified": True, "duration": 200}]
    try:
        reg, said, rej = dry("gtaonly", gta, hits, {**COM, "gta6": True})
    except Exception as e:                                      # noqa: BLE001
        reg, said, rej = {}, [f"crashed: {type(e).__name__}: {e}"], ""
    e1 = reg.get("1") or {}
    ok(e1.get("id") == "gtarock001" and "gtareup001" not in got and "channel 'GTA Clips Daily' is not an official one" in rej,
       f"a GTA 6 video keeps official uploads only - another channel's GTA clip is refused (GTA 6 Farm's own switch decides other "
       f"creators' clips) ({e1.get('id')}, {got})")
    ok(lambda: CM.work_title("Grand Theft Auto V: The Official Gameplay Video", "Rockstar Games", "Grand Theft Auto V Official Gameplay "
                             "Video", True) and not CM.work_title("GTA 5 gameplay 4K no HUD", "SomeGamer", "GTA 5 gameplay", None),
       "work_title's default (no any_upload) is the official-only rule: Rockstar's upload yes, a creator's no")

    # ================================================================================================ R4 the docs
    print("R4 the docs and What's new say it")
    sk = read(".claude", "skills", "commentary-niches", "SKILL.md")
    desc = sk.split("\n---", 1)[0]
    ok("official-channel footage only" not in desc and "pirated" not in sk.lower() and "any upload" in desc.lower(),
       "the commentary-niches skill's description no longer says 'official-channel footage only'; no 'never pirated copies'")
    ok(all(w in sk for w in ("re-upload", "fan art passed off as official", "facecam", "burnt-in captions", "logo / watermark",
                             "reference-channel rule", "official channel", "\"reupload\": true")) and "keeps ONLY uploads of an official" not in sk,
       "the skill: any clean upload of the work (official channels first), never another creator's voice / facecam / captions / "
       "logo, the reference-channel rule, the credit")
    core = read("CLAUDE.md")
    cm = core[core.find("\n## Commentary niches"):]
    cm = cm[:cm.find("\n## ", 4)]
    ok("official-channel fetch" not in cm and "re-upload" in cm and "fan art passed off as official" in cm,
       "CLAUDE.md's Commentary niches: no 'official-channel fetch' - any clean upload, the same never-list")
    ag = read("AGENTS.md")
    ok("Only official channels' uploads are used" not in ag and "re-upload" in ag, "AGENTS.md: no 'Only official channels' uploads'")
    st = read("app", "status.py")
    ok("keeps only official channels' uploads of the work" not in st and "re-upload" in st,
       "app.status's COMMENTARY VIDEO block: official channels first, then clean re-uploads")
    from studio import review as RV, qc_gemini as QC                                  # noqa: E402
    ok(all("burnt-in captions" in x and "logo / watermark" in x for x in (RV.RULES_WORK, RV.HARD_WORK, QC.PROMPT_WORK))
       and "the work's own title logo" in RV.RULES_WORK and "NOT misses" in RV.RULES_WORK,
       "the review and the line check refuse an uploader's burnt-in captions / logo over the work (the work's own title logo stays)")
    wn = json.loads(read("library", "whatsnew.json"))
    ids = [e.get("id") for e in wn]
    isfix = lambda x: str(x.get("title", "")).startswith(("Fix:", "Fixes:"))    # noqa: E731
    e_ = next((x for x in wn if x.get("id") == "2026-11-17-commentary-any-upload"), None)
    i_ = ids.index(e_["id"]) if e_ else -1
    feats = [j for j, x in enumerate(wn[:max(i_, 0)]) if not isfix(x)]
    v5 = ids.index("2026-11-16-v5") if "2026-11-16-v5" in ids else -1
    tx = json.dumps(e_ or {}, ensure_ascii=False)
    ok(bool(e_) and isfix(e_) and e_.get("date") == "2026-11-17" and feats and v5 >= 0
       and all(not isfix(x) and not str(x.get("title", "")).startswith("V5.1") for x in wn[:v5])
       and all(isfix(x) and str(x.get("date", "")) >= "2026-11-17" for x in wn[max(feats) + 1:i_])
       and all(j > i_ for j, x in enumerate(wn) if isfix(x) and str(x.get("date", "")) < "2026-11-17") and len(set(ids)) == len(ids),
       f"What's new: ONE Fix entry heading the Fix block (only a Fix entry of its day or later may sit above it; the feature entries "
       f"above keep their order, V5 on top - only a newer major release above it) - at {i_}")
    ok(bool(e_) and e_["title"] == ("Fix: Movie / anime / game explainers: Claude now takes the work's scenes from any upload, not only "
                                    "the official channels - your call on fair use")
       and e_.get("items") and e_.get("try") and not any(x in tx for x in (".py", "studio.", "/api/", "python -m", "any_upload", "--")),
       "...its title as the owner put it, plain words - no file, code or command names, a try line")
    # ================================================================================================ R5 the review's findings
    print("R5 the review's findings (2026-11-18): labels, reaction channels, whole episodes, subtitles, GTA's own names, the face "
          "check, official first across searches, the reasons, a re-uploader's ban, RE-UPLOAD on the review sheet")
    for t, qq in (("Elden Ring - Malenia Boss Fight (No Commentary) 4K", "Elden Ring Malenia boss fight"),
                  ("Malenia Boss Fight [NO COMMENTARY]", "Elden Ring Malenia boss fight"),
                  ("Elden Ring Malenia Boss Fight - Without Commentary", "Elden Ring Malenia boss fight"),
                  ("God of War Ragnarok - Thor Boss Fight [No Facecam]", "God of War Ragnarok Thor boss fight"),
                  ("Naruto vs Pain Full Fight English Dubbed", nq)):
        ok(lambda: CM.upload_why(t, "Some Uploader", qq, None, any_upload=True) is None,
           f"a clean upload's own label never refuses it (it did: 'commentary' / 'facecam' / 'dubbed'): '{t}'")
    for t in ("Naruto vs Pain Full Fight (Facecam)", "Naruto vs Pain Full Fight with my commentary"):
        ok(lambda: CM.upload_why(t, "Some Uploader", nq, None, any_upload=True),
           f"...a title that HAS another creator's voice / face still refuses: '{t}'")
    ok(lambda: "reaction / streamer channel" in (CM.upload_why("NARUTO VS PAIN FULL FIGHT SCENE", "Kev Reacts", nq, None, any_upload=True) or "")
       and "watching the work" in (CM.upload_why("xQc Watches Naruto vs Pain Full Fight Scene", "xQc Clips", nq, None, any_upload=True) or "")
       and CM.upload_why("Naruto vs Pain Full Fight Scene", "Shinobi Clips", nq, None, any_upload=True) is None,
       "a reaction / streamer channel or a title of one is refused ('Kev Reacts', 'xQc Watches ...' - they passed with a 'scene' "
       "title); a scene channel's upload passes")
    ok(lambda: "whole episode / film" in (CM.upload_why("Naruto Shippuden Pain Arc Naruto vs Pain", "Konoha Scenes", nq, None,
                                                        any_upload=True, dur=24 * 60) or "")
       and CM.upload_why("Naruto vs Pain Full Fight HD", "Konoha Scenes", nq, None, any_upload=True, dur=8 * 60) is None
       and CM.upload_why("The Comics History of Doctor Doom | Marvel Recap - Parts 1-3", "Marvel Entertainment",
                         "Doctor Doom origin Reed Richards panel", None, any_upload=True, dur=80 * 60) is None,
       "another channel's upload over 20 min (a whole episode / film: an arbitrary moment of it was placed) is refused - 8 min "
       "passes; an official channel's long recap passes as before")
    for t in ("Naruto vs Pain Full Fight Sub Eng", "Naruto vs Pain Vietsub", "Naruto vs Pain Pelea Completa Subtitulado",
              "Naruto vs Pain Full Fight w/ subs", "Naruto vs Pain Sottotitoli ITA"):
        ok(lambda: "subtitles burnt" in (CM.upload_why(t, "Some Uploader", nq, None, any_upload=True) or ""),
           f"a subtitled upload's title is refused (it passed): '{t}'")
    ok(lambda: CM.upload_why("Mortal Kombat 1 - Sub-Zero vs Scorpion Fight Scene", "Some Uploader",
                             "Mortal Kombat Sub-Zero Scorpion fight scene", None, any_upload=True) is None,
       "...'Sub-Zero' is no subtitle word")

    class _CX:
        pass

    def gx(shots, extra=None):
        d = os.path.join(TMP, "projects", "gtax")
        os.makedirs(d, exist_ok=True)
        json.dump({"words": []}, open(os.path.join(d, "words.json"), "w", encoding="utf-8"))
        c = _CX()
        c.plan, c.root = {**(extra or {}), "shots": shots}, d
        return fetch._gta_named(c)
    av = [{"id": i, "start": i * 5, "queries": [f"Avengers Doomsday trailer 2 {x}"], "must_show": x}
          for i, x in enumerate(("Doom", "Thor", "Cap", "Loki", "Hulk"))]
    mm = [{"id": i, "start": i * 5, "queries": [f"Mermaid Melody Lucia {x}"], "must_show": ["Lucia", x]}
          for i, x in enumerate(("sings", "pearl", "Kaito", "Hanon", "Rina"))]
    rs = [{"id": i, "start": i * 5, "queries": [f"Rockstar 2011 film {x} scene"]} for i, x in enumerate(("Jordan", "concert", "Heer",
                                                                                                        "Prague", "finale"))]
    g6 = [{"id": i, "start": i * 5, "queries": [f"GTA 6 {x}"]} for i, x in enumerate(("Vice City beach", "Leonida Keys", "Lucia car",
                                                                                       "Jason", "map"))]
    ok(lambda: not gx(av) and not gx(mm) and not gx(rs),
       "the any-upload rule never hangs on GTA 6 Farm's broad words: an Avengers 'trailer 2' breakdown, a Mermaid Melody explainer "
       "(Lucia, a list must_show - it crashed into 'GTA') and the film Rockstar are no GTA 6 video")
    ok(lambda: gx(g6) and gx(av, {"gta6": True}) and not gx(g6, {"gta6": False}),
       "...a GTA 6 plan by its own names is one (official uploads only), plan \"gta6\": true too; \"gta6\": false never")

    FACE.add("nrreact001")
    react = [{"id": "nrreact001", "title": "Naruto vs Pain Full Fight Scene", "channel": "Shinobi Uploads", "channel_is_verified": None,
              "duration": 420},
             {"id": "nrsubbed02", "title": "Naruto vs Pain Full Fight Scene [ENG SUB]", "channel": "Anime Subbed",
              "channel_is_verified": None, "duration": 420},
             {"id": "nrclean003", "title": "Naruto vs Pain Full Fight Scene HD", "channel": "Konoha Scenes", "channel_is_verified": None,
              "duration": 420}]
    try:
        reg, said, rej = dry("nrreact", face, react, COM)
    except Exception as e:                                      # noqa: BLE001
        reg, said, rej = {}, [f"crashed: {type(e).__name__}: {e}"], ""
    e1 = reg.get("1") or {}
    ok(e1.get("id") == "nrclean003" and "nrreact001" in CALLS["face"] and "talking head" in rej,
       f"a re-upload's picture always gets the face check - a facecam under a 'scene' title is refused (it passed: the check was off "
       f"for 'scene' titles), the clean one is used ({e1.get('id')}, {got}, face {CALLS['face']})")
    ok("not the work's own footage: '[eng sub]' in title" in rej.lower() and "not an official one" not in rej,
       "a re-upload refused for its title says that reason in rejected.jsonl - never 'channel ... is not an official one'")
    off_only = [h for h in hits_ff if h["id"] == "ffoffic001"]
    try:
        reg, said, rej = dry("ffdoom3", ff, off_only, COM)
    except Exception as e:                                      # noqa: BLE001
        reg, said, rej = {}, [f"crashed: {type(e).__name__}: {e}"], ""
    ok((reg.get("1") or {}).get("id") == "ffoffic001" and CALLS["face"] == [],
       f"...an official channel's scene upload never gets it (its faces are the characters) ({CALLS['face']})")

    two = [{"id": 1, "kind": "video", "start": 0, "text": "Doom unmasks himself in front of the Fantastic Four",
            "queries": ["Doctor Doom unmasked scene Fantastic Four", "Fantastic Four 2005 Doom unmasked clip"]}]
    reup2 = {"id": "ffreup0002", "title": "Doctor Doom Unmasked Scene Fantastic Four 2005", "channel": "Movie Scenes Daily",
             "channel_is_verified": None, "duration": 300}
    offic2 = {"id": "ffoffic002", "title": "Fantastic Four (2005) - Doom Unmasked Scene | Movieclips", "channel": "Movieclips",
              "channel_is_verified": True, "duration": 160}
    try:
        reg, said, rej = dry("fftwo", two, [reup2, offic2], COM,
                             search=lambda q: [offic2] if "clip" in q.lower() else [reup2])
    except Exception as e:                                      # noqa: BLE001
        reg, said, rej = {}, [f"crashed: {type(e).__name__}: {e}"], ""
    e1 = reg.get("1") or {}
    ok(e1.get("id") == "ffoffic002" and "ffreup0002" not in got,
       f"official channels first across the shot's searches: search 1's clean re-upload waits, search 2's official clip is used "
       f"(it took the re-upload: the shot stops at its first clip) ({e1.get('id')}, {got})")
    try:
        reg, said, rej = dry("fftwo2", two, [reup2], COM, search=lambda q: [] if "clip" in q.lower() else [reup2])
    except Exception as e:                                      # noqa: BLE001
        reg, said, rej = {}, [f"crashed: {type(e).__name__}: {e}"], ""
    ok((reg.get("1") or {}).get("id") == "ffreup0002",
       f"...and with no official clip in any search, the waiting re-upload comes back and is used ({(reg.get('1') or {}).get('id')}, {got})")

    from studio import review as RV, qc_gemini as QC                                  # noqa: E402
    plan_b = {"commentary": True, "shots": [{"id": 7, "kind": "video"}, {"id": 8, "kind": "video"}]}
    s7, s8 = plan_b["shots"]
    RV._verdict(plan_b, s7, {"problem": "the uploader's channel logo / watermark burnt into the corner", "fix": "another upload"},
                {"platform": "youtube", "channel": "Shinobi Clips", "title": "Naruto vs Pain", "reupload": True, "id": "SHINOHIT001"},
                TMP, com=True)
    RV._verdict(plan_b, s8, {"problem": "the channel logo burnt into the corner", "fix": "another clip"},
                {"platform": "youtube", "channel": "Crunchyroll", "title": "Naruto vs Pain | Naruto Shippuden", "id": "CRHIT00001"},
                TMP, com=True)
    own_, wide_ = RV._mark_chans(plan_b, com=True)

    class _CXB:
        pass
    cb = _CXB()
    cb.com, cb.plan = True, plan_b
    ok(s7.get("avoid_channels") == ["Shinobi Clips"] and (s7.get("miss_why") or {}).get("reupload") is True
       and not s8.get("avoid_channels") and own_.get(7) == {"shinobiclips"} and not own_.get(8)
       and fetch._chan_bans(cb, s7) == {"shinobiclips"} and fetch._chan_bans(cb, s8) == set(),
       f"a commentary video: the review's logo verdict bans the RE-UPLOADER's channel - fetch skips its next upload before any "
       f"download (a commentary video banned none) - never an official channel's (its own logo) ({s7.get('avoid_channels')}, "
       f"{s8.get('avoid_channels')}, {own_})")
    pw = " ".join(QC.PROMPT_WORK.split())
    rw = " ".join(RV.RULES_WORK.split())
    ok(RV.REUP_TAG.startswith("RE-UPLOAD") and "starts RE-UPLOAD" in rw and "official channel's own subtitled upload is fine" in rw
       and "RE-UPLOAD's burnt-in captions" in RV.HARD_WORK and "tile marked (re-upload)" in pw
       and "an official upload's own subtitles are fine" in pw
       and 'REUP_TAG if e.get("reupload")' in read("studio", "review.py") and '" (re-upload)" if tmpl is PROMPT_WORK' in read(
           "studio", "qc_gemini.py"),
       "the review sheet and the line check mark a RE-UPLOAD: only its burnt-in subtitles are refused - an official channel's own "
       "subtitled upload (which fetch keeps on purpose) is fine")
    mv = read(".claude", "skills", "make-video", "SKILL.md")
    ok("only an official channel's upload is used" not in mv and "any clean upload" in mv,
       "the make-video skill's Footage gate no longer says a commentary video uses only an official channel's upload")
    cmd = read("CLAUDE.md")
    ok("stay official-only" in read(".claude", "skills", "commentary-niches", "SKILL.md")
       and "a GTA 6 video and trailers: official only" in read("AGENTS.md") and len(cmd) <= 39000,
       "the GTA 6 / trailer exception the code has: in the commentary-niches skill and AGENTS.md (CLAUDE.md stays under its size "
       "limit - its line points to the skill)")

    # ================================================================================================ R6 stills from any web page
    print("R6 a commentary video's stills from ANY web page (2026-11-17 15:45): a page's words never refuse its picture")
    import html as _html
    from PIL import Image as _Im
    _b = io.BytesIO()
    _Im.frombytes("RGB", (1600, 900), os.urandom(1600 * 900 * 3)).save(_b, "JPEG", quality=90)
    JPG = _b.getvalue()

    class _R:
        status_code, content = 200, JPG
    wiki = {"murl": "https://static.wikia.nocookie.net/naruto/images/pain_nagato.jpg", "purl": "https://naruto.fandom.com/wiki/Pain",
            "t": "Pain (Episode 167) | Narutopedia | Fandom - Naruto and Nagato"}
    blog = {"murl": "https://animeblog.example.com/img/naruto-pain.jpg", "purl": "https://animeblog.example.com/naruto-pain-arc-review",
            "t": "Naruto Shippuden Review: the Pain arc explained - Naruto vs Nagato"}
    fan = {"murl": "https://artsite.example.com/naruto-pain.jpg", "purl": "https://artsite.example.com/naruto-vs-pain",
           "t": "Naruto vs Pain fan art - Nagato"}
    pref = {"murl": "https://upload.wikimedia.org/naruto_pain_nagato.jpg", "purl": "https://en.wikipedia.org/wiki/Pain_(Naruto)",
            "t": "Pain (Naruto) - Nagato - Wikipedia"}

    def web(metas):
        sv = (fetch._bing, fetch.requests.get)
        fetch._bing = lambda q: "".join(f'm="{_html.escape(json.dumps(m))}"' for m in metas)
        fetch.requests.get = lambda url, timeout=25, headers=None: _R()
        try:
            qq = "Naruto Pain Nagato still"
            return fetch.web_image(qq, os.path.join(TMP, "web.jpg"), words=CM.name_words(qq), portrait=True) or {}
        finally:
            fetch._bing, fetch.requests.get = sv
    ok(lambda: web([fan, wiki]).get("page") == "https://naruto.fandom.com/wiki/Pain",
       "a fan wiki page titled 'Episode 167' gives its picture of the work (refused before: 'episode 167' in title) - fan art never")
    ok(lambda: web([blog]).get("page") == "https://animeblog.example.com/naruto-pain-arc-review",
       "a review page's screenshot ('Review', 'explained' - words about the page, not the picture) is taken, its page kept for the credit")
    ok(lambda: web([wiki, pref]).get("page") == "https://en.wikipedia.org/wiki/Pain_(Naruto)" and web([fan]) == {},
       "the publisher's / a database's own picture still comes first; fan art alone gives nothing")
    sk2 = read(".claude", "skills", "commentary-niches", "SKILL.md")
    ok("from ANY web page" in sk2 and "CREDITS.md" in sk2 and "official still" not in read("studio", "plan_gemini.py")
       and "stills and screenshots: from any web page" in read("library", "whatsnew.json"),
       "the skill, the planner (no 'official still' forced on image queries) and What's new say the stills come from any web page")
finally:
    os.chdir(ROOT)
    socket.socket.connect = _connect
    shutil.rmtree(TMP, ignore_errors=True)

ok(not NET, f"no connection out of this PC during the whole test{': ' + str(sorted(set(NET))[:5]) if NET else ''}")
if FAILED:
    print(f"\nFAILED {len(FAILED)} of {N[0]} checks:")
    for f in FAILED:
        print("  - " + f)
    sys.exit(1)
print(f"ALL OK ({N[0]} checks)")
