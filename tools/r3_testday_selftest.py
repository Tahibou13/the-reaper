"""Selftest: footage round 3, batch 12 - the blind test day (2026-11-13) traced 5 lost shots to round-3 rules; these checks hold
their fixes, offline (no YouTube, no Wikimedia: fakes around the real shot / redo code, temp projects), on the test day's own
voice-over, titles, channels and scores (projects zz-r3-<sample>-B1 / -A, research/qa/footage_r3).

    .venv\\Scripts\\python.exe tools\\r3_testday_selftest.py      -> "ALL OK (N checks)" or the failed checks (exit 1)

1 shark 12 / sharkgw 3 (gap 30): BBC Earth's own Planet Earth upload ('Great White Shark Attack and Breach | Planet Earth | BBC
  Earth', Qzxy3GtSzt0@73, its BBC bug at the corner 0,3 51x19) passes on the line that names the BBC ("The BBC's Planet Earth filmed
  these seal hunts ...", kicker BBC) - gate.owner_mark: the line / must_show / kicker names the broadcaster, the channel is its
  own verified one (the re-upload rule's table), the title names the work; only the CORNER mark - captions and a ticker line stay
  refused; refused on a line that does not name the BBC, on another channel's upload (Ayman B.'s re-upload), on an unverified
  channel. The shot loop: refused on shot 3's line, then kept for shot 12 in the same run; review._seed_avoid never puts it on the
  BBC line's avoid list (the corner row of rejected.jsonl), review._fetch_checks passes it with the owner. The real clip (the A
  arm's media/shot_12.mp4, md5-pinned in research/qa/footage_r3/fixtures - skipped when absent)
2 abilene 8 (gap 16): search 1's ranks 9-16 wait until search 2 had its first 8 - the shot takes Unmapped's 'The $500 Billion AI City
  in the Middle of Texas' (0.264), never WTOC's rank-13 comparison piece (0.018) before search 2 ran
3 sharkgw 14: the hard-miss redo's photo search never cuts inside the subject's phrase ('Nicole Great' -> 'Nicole Great White'),
  a photo naming the animal's name and no animal is a namesake ('File:Nicole (21188972918).jpg'), a hard redo's photo has an
  absolute floor (0.000 never), and the subject pool comes before the photo search (its 0.948 great white by a boat) - since
  batch 14 both after the shot's own searches (part 7)
4 sharkgw 9: title_relevant's drop ('Scuba Diving With WHALE SHARKS In The Galapagos' on the hammerhead line) is in rejected.jsonl
5 kept from batch 5 (it won shark 9): the 'whale shark' titles are refused before any download on the Galapagos hammerhead line
6 batch 13 - the code review of batch 12 (it turned the shark sample's films back on): a film whose title names another species
  is no take for the line (shark 9: 'Orca Grandmother Defeats Great White Shark ...' never takes the Galapagos hammerhead line
  before its search); a line naming its broadcaster takes no other channel's film (shark 12); takes tied on their thumbnails are
  told apart by their clips (shark 5: the fin 8.51-20.19, not the orca strike 26.07-33.50); a broadcaster's own film refused for
  its corner bug is left out on that line only (fix 1's film path, 'overlay-own'); a redo shot's weak clip from a later search
  waits for an earlier search's untried first 8 (sharkgw 3: 0CrRDiD0OuU 0.875, not GJHDjmReMC0 0.092); the namesake rule reads
  the line's species names and only a name the voice-over GIVES ('named Nicole' - never Jaws, Gansbaai, the BBC); a subject of
  common words only searches no films (sharkgw); the refill counts the films _films_setup offers and each redo shot's avoid list
  (abilene 3); the review's 'another species' verdicts never retire a film
7 batch 14 - the re-test (2026-11-14, arms B2 / A2) traced 3 losses to round-3 rules; replayed on its logged titles, ids, scores
  and redo paths: sharkgw 9 - a title naming the line's hammerhead AND 'Galapagos sharks' names the Galapagos' sharks on the
  line that says "the Galapagos Islands" (B2's 16 hits: dqridZYrp40 'Hammerheads and Galapagos sharks', the A2 arm's 0.909 clip,
  is tried and taken; the Lord Howe Island Galapagos shark and the whale-shark titles stay refused); sharkgw 14 - a HARD miss's
  redo of an every-Nth video shot runs the reviewer's searches first, the subject pool / photo search after them (B2 took a
  0.048 still and ran none); ediacaran 11 - a remembered cut window takes the live refusal's next step, _cut_next: RDQa0okkpf0
  @ 185.5 s -> the take right after its cut (195 s), never the storyboard's next moment (344 s, a fish of a later era); 7d (batch
  14's review) - the line's own place is never read into an animal match-up ('Hammerhead vs Galapagos Shark - Who Would Win?' is
  refused before any download, as by batch 5's rule; 'Expectations vs Reality' is no match-up) nor into a species the voice-over
  names on another line ('Galapagos sharks patrol the reefs of Wolf Island')
(The subject-film fixes of batch 12 - shark 5's lower-case voice-over, abilene 3's takes / refill / logged hits - are in
tools/fetch_subject_selftest.py, which owns the films' harness.)
"""
import contextlib, hashlib, io, json, os, random, shutil, subprocess, sys, tempfile, types
__import__("os").environ.setdefault("YTA_NO_COMMUNITYLIB", "1")   # (the community library is ON since 2026-11-26: this test never asks the real index)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
for k in ("YTA_PROXY", "YTA_PROXIES", "YTA_LANES_DIRECT", "YTA_MAX_LANES", "YTA_LANES_COOKIES", "YTA_FETCH_LANES", "http_proxy",
          "HTTP_PROXY", "https_proxy", "HTTPS_PROXY", "YTA_NO_SUBJECT_FILMS", "YTA_FETCH_MEMORY", "YTA_NO_GATE", "YTA_NO_OVERLAY",
          "YTA_SHOT_BUDGET_S", "YTA_GATE_EXP"):
    os.environ.pop(k, None)                                     # the member's own settings never leak into the dry run
os.environ["YTA_NO_POOL"] = "1"                                 # (no Wikipedia here: a pool is given by hand where one is needed)
os.environ["YTA_SOURCING_QUEUE"] = "0"
import studio  # noqa: E402,F401  (the licence check, as every tool)
from studio import fetch as F, review as R, gate as G, subjectpool as SP, rushes as RU, netproxy, progress  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

TMP = tempfile.mkdtemp(prefix="r3_testday_selftest_")
N, BAD, SKIP = [0], [], []
FIX = os.path.join(ROOT, "research", "qa", "footage_r3", "fixtures")
PIN = {"shark-A_shot_12.mp4": "76fe85412dfd009bfdff03dd3eefd663"}   # (the A arm's shot 12: Qzxy3GtSzt0 @ 73.2 s, BBC Earth)


def ok(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what)
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)


def check(what, fn):
    """fn() -> bool; an error is a FAIL with its message (the code before batch 12 lacks the new functions: a FAIL, never a crash)"""
    try:
        cond, why = bool(fn()), ""
    except Exception as e:                                       # noqa: BLE001 - a selftest reports every error as a FAIL
        cond, why = False, f"  ({e.__class__.__name__}: {str(e)[:140]})"
    ok(cond, what + why)


def pinned(name):
    """a test-day clip in research/qa/footage_r3/fixtures -> its path; None when it is not on this PC (skipped); a FAIL when it is
    there but not the file these checks were written on"""
    p = os.path.join(FIX, name)
    if not os.path.isfile(p):
        return None
    h = hashlib.md5()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    if h.hexdigest() != PIN[name]:
        ok(False, f"{name} is the pinned file these checks were written on (md5 {h.hexdigest()} - pinned {PIN[name]})")
        return None
    return p


def jw(p, obj):
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    json.dump(obj, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def W(text, step=0.4):
    return [{"w": w, "s": round(i * step, 2), "e": round(i * step + step * 0.8, 2)} for i, w in enumerate(text.split())]


def at(words, needle):
    """the start time of the sentence that holds `needle`"""
    st = [w["s"] for i, w in enumerate(words) if i == 0 or words[i - 1]["w"].endswith((".", "!", "?"))]
    i = next(k for k in range(len(words)) if " ".join(x["w"] for x in words[k:k + len(needle.split())]) == needle)
    return max(s for s in st if s <= words[i]["s"])


def picture(path, seed, size=(1280, 720)):
    """a made-up photo: soft shapes on a gradient (recompressing it keeps its look - fetch.pic_hash finds it again)"""
    rnd = random.Random(seed)
    im = Image.new("RGB", size)
    dr = ImageDraw.Draw(im)
    for y in range(size[1]):
        c = int(40 + 160 * y / size[1])
        dr.line([(0, y), (size[0], y)], fill=(c, rnd.randint(60, 90), 200 - c // 2))
    for _ in range(14):
        x, y = rnd.randint(0, size[0]), rnd.randint(0, size[1])
        r = rnd.randint(40, 260)
        dr.ellipse([x - r, y - r, x + r, y + r], fill=tuple(rnd.randint(0, 255) for _ in range(3)))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.filter(ImageFilter.GaussianBlur(3)).save(path, quality=92)
    return path


# the test day's voice-over (all four shark samples read it; the abilene sample its own) - projects/zz-r3-*/words.json
SHARK = ("The great white shark is the largest predatory fish in the sea, growing up to 6 metres long. Off Seal Island in South "
         "Africa's False Bay, great whites leap clear of the water. When a great white breaches, it strikes a Cape for a seal from "
         "below at full speed. It hunts the seals at dawn, when the low light hides its dark back from above. A dorsal fin cutting "
         "the surface is often the only sign that one is near. In Gansbaai, tourists watch them from steel cages lowered beside the "
         "boat. Its rows of serrated teeth are replaced again and again throughout its life. The tiger shark, with its striped "
         "back, will eat almost anything it finds. Around the Galapagos Islands, scalloped hammerheads gather in schools of "
         "hundreds. The whale shark, the biggest fish of all, feeds by filtering plankton through its open mouth. Millions of years "
         "ago, the extinct megalodon was more than twice the size of today's great white. The BBC's Planet Earth filmed these seal "
         "hunts in slow motion at Seal Island. In 1975, the film Jaws made the great white the most feared animal in the ocean. A "
         "tagged great white named Nicole swam from South Africa to Australia and back in nine months. Since 2017, a pair of orcas "
         "has been hunting great whites off Gansbaai for their livers. Today great whites are protected in South African waters, "
         "yet they remain one of the least understood animals in the sea.")
ABILENE = ("In the open ranch land outside Abilene, Texas, one of the largest data centers on Earth is rising. It is the first site "
           "of Stargate, the AI project announced at the White House in January 2025. OpenAI, Oracle and SoftBank promised to "
           "invest up to $500 billion The developer, Crusoe, is building it on the Lancium Clean Campus. Eight giant buildings will "
           "hold hundreds of thousands of Nvidia chips. The halls are cooled by a closed loop of water, so they barely draw on the "
           "city's supply. West Texas offered cheap land, open space and plenty of wind power. Thousands of construction workers "
           "drive in every day from Abilene and the towns around it. For more than a century, this was cattle and cotton country. "
           "The city grew up around the Texas and Pacific Railway in 1881. Dyess Air Force Base, home to be, one bombers, sits just "
           "west of town. When it is finished, the campus will draw about 1.2 gigawatts of power.")
SW, AW = W(SHARK), W(ABILENE)
H = lambda vid, title, ch, d, ver=None: {"id": vid, "title": title, "channel": ch, "uploader": ch, "duration": d,
                                          "channel_is_verified": ver}
# the shark samples' shots (plan_before_redo.json: id, must_show, the first searches; the starts by their sentences)
SHARK_SHOTS = [(1, "The great white", "video", "Great white shark swimming, full body"),
               (2, "Off Seal Island", "image", "Seal Island, False Bay, South Africa"),
               (3, "When a great", "video", "Great white breaching, seal strike from below"),
               (4, "It hunts the", "video", "Cape fur seals at dawn, shark hunting"),
               (5, "A dorsal fin", "video", "Shark dorsal fin cutting the surface"),
               (6, "In Gansbaai, tourists", "image", "Gansbaai shark cage diving boat"),
               (7, "Its rows of", "video", "Great white shark open jaws, serrated teeth"),
               (8, "The tiger shark,", "image", "Tiger shark with striped back"),
               (9, "Around the Galapagos", "video", "Scalloped hammerhead school, Galapagos"),
               (10, "The whale shark,", "video", "Whale shark filter feeding, open mouth"),
               (11, "Millions of years", "video", "Megalodon, extinct giant shark"),
               (12, "The BBC's Planet", "video", "Planet Earth great white seal hunt slow motion"),
               (13, "In 1975, the", "image", "Jaws (1975) film poster"),
               (14, "A tagged great", "video", "Tagged great white Nicole swimming"),
               (15, "Since 2017, a", "video", "Orcas hunting great whites off Gansbaai"),
               (16, "Today great whites", "video", "Great white shark swimming in South African waters")]


def shark_plan(subject, over=None):
    """the shark samples' 16 shots; over = {id: the shot's own keys}"""
    out = []
    for i, n, kind, ms in SHARK_SHOTS:
        s = {"id": i, "start": at(SW, n), "kind": kind, "must_show": ms, "queries": [ms]}
        s.update((over or {}).get(i, {}))
        out.append(s)
    return {"subject": subject, "any_license": True, "commentary": False, "shots": out}


def project(slug, words, plan):
    P = os.path.join("projects", slug)
    shutil.rmtree(P, ignore_errors=True)
    os.makedirs(os.path.join(P, "media"))
    jw(os.path.join(P, "words.json"), {"duration": words[-1]["e"] + 0.5, "words": words})
    jw(os.path.join(P, "plan.json"), plan)
    return P


# ---------------------------------------------------------------------------------------------------------- the shot-loop fakes
CFG = {"hits": {}, "score": {}, "tries": [], "searched": [], "cut": set(), "ovl": {}, "pre": False, "cutpat": {}, "thumbs": None,
       "fail": {}}
PH = []                                                          # (picture hash, its picture-check score): a photo by its CONTENT
LASTCX = [None]                                                  # (the last run_shots' context: its claims)
MONTAGE = {"events": 2, "longest": 1.0, "after": 5.0, "have": 13.0}   # (the precheck's scan of a montage: one try, the next video)
CORNER = "another channel's logo / watermark burnt in (corner at 0,3 51x19 of 640 px, strokes 0.21)"   # (shark B1 rejected.jsonl 26)
SAVED_G = {k: getattr(G, k, None) for k in ("score", "overlay_reason", "overlay_more", "slide_reason", "file_reason", "graphic_reason",
                                            "slide_prob", "prefetch", "warm", "clip_emb", "score_emb", "slide_ban", "score_pics_cached")}
SAVED_F = {k: getattr(F, k, None) for k in ("_yt_search", "yt_download", "_probe", "_lookup", "clean_offset", "edge_offset",
                                            "has_qr", "has_talking_head", "wiki_image", "openverse_image", "web_image",
                                            "web_screenshot", "STOCK_DIR", "_local_cut")}
SAVED_RU = {k: getattr(RU, k, None) for k in ("_film_takes", "download")}


def verdict(tab, key, default):
    """a fake verdict by the last try's key - a search download's video id, or a subject film's cut "sf_<id>@<start>" (exact, then
    the film alone)"""
    return tab.get(key, tab.get(key.split("@")[0], default)) if key else default


def fakes_on():
    dummy = set()

    def fake_search(q, limit=8, cc=True, own_login=None):
        CFG["searched"].append(q)
        return [dict(h) for h in CFG["hits"].get(q, [])][:limit]

    def fake_dl(vid, dest, start, dur, total=0, tell=None):
        CFG["tries"].append(vid)
        if CFG["pre"] and vid in CFG["cut"]:
            raise F.Refused("cut", 0.0, dict(MONTAGE))           # (the raw window's precheck: a montage, the next video)
        if vid in CFG["cutpat"]:                                 # (one cut inside the window: its next take, as the test day's
            raise F.Refused("cut", 0.0, dict(CFG["cutpat"][vid], have=round(dur, 2)))   # cTrQjja4Q1o at 72 s, then 76 s)
        if vid in CFG["fail"]:                                   # (yt-dlp's own error, as the test day's log has it)
            raise RuntimeError(CFG["fail"][vid])
        open(dest, "wb").write(vid.encode() + b"\0" * 5000)
        dummy.add(os.path.abspath(dest))
        return {"title": vid, "uploader": "x", "license": None}

    def fake_score(path, texts):
        if str(path).lower().endswith((".jpg", ".jpeg", ".png")):
            h = F.pic_hash(path)
            return next((v for ph, v in PH if h is not None and F.same_pic(h, ph)), 0.5)
        return verdict(CFG["score"], CFG["tries"][-1] if CFG["tries"] else "", 0.001)

    def fake_overlay(path, line_text="", owner=None):             # (the gate's mark verdicts of the test day, by video)
        why = verdict(CFG["ovl"], CFG["tries"][-1] if CFG["tries"] and str(path).endswith(".mp4") else "", None)
        return None if (owner and why == CORNER) else why        # (an owner's line: its corner bug passed over - the real gate)
    real_probe, real_cut = SAVED_F["_probe"], SAVED_F["_local_cut"]
    F._probe = lambda p: (1920, 1080, 60.0) if os.path.abspath(p) in dummy else real_probe(p)

    def film_cut(src, dest, off, dur, *a, **k):                  # (a subject film's take: the real cut, named for the fakes)
        dummy.discard(os.path.abspath(dest))
        CFG["tries"].append(f"{os.path.splitext(os.path.basename(src))[0]}@{off:.2f}")
        return real_cut(src, dest, off, dur, *a, **k)
    F._local_cut = film_cut

    def thumbs(key, ims, texts):                                 # (the catalog thumbnails' picture check, by film and line)
        fn = CFG["thumbs"]
        sc = fn(key[1], texts) if callable(fn) else None
        return list(sc) if sc and len(sc) == len(ims) else [0.0] * len(ims)
    G.score_pics_cached = thumbs
    F._yt_search, F.yt_download = fake_search, fake_dl
    F._lookup = lambda vid: {"id": vid, "formats": []}
    F.clean_offset = lambda path, need, have: 0.0
    F.edge_offset = lambda path, need, have, play=None: 0.0
    F.has_qr = lambda p: False
    F.has_talking_head = lambda p: False
    F.wiki_image = lambda q, dest, subject=None, line="", refuse=None: None
    F.openverse_image = lambda q, dest, min_w=900, exclude=None, subject=None, line="", refuse=None: None
    F.web_image = lambda *a, **k: None
    F.web_screenshot = lambda *a, **k: None
    F.STOCK_DIR = os.path.join(TMP, "nostock")
    os.makedirs(F.STOCK_DIR, exist_ok=True)
    F.MO.MIN_TOTAL = 10 ** 9                                     # (no storyboard lookups: the fake has no storyboard)
    G.score, G.overlay_reason = fake_score, fake_overlay
    G.overlay_more = lambda path, line_text="", hints=None, owner=None: None
    G.slide_reason = lambda path, line_text="": None
    G.file_reason = lambda path: None
    G.graphic_reason = lambda path, line_text="", text_only=False: None
    G.slide_prob = lambda path, ws=None, lt="": None
    G.prefetch = lambda path, extra=None: None
    G.warm = lambda: None
    G.clip_emb, G.score_emb, G.slide_ban = (lambda path: None), (lambda emb, texts: None), (lambda *a, **k: None)


def fakes_off():
    for k, v in SAVED_G.items():
        setattr(G, k, v)
    for k, v in SAVED_F.items():
        setattr(F, k, v)
    for k, v in SAVED_RU.items():
        setattr(RU, k, v)


def run_shots(slug, sids, hits, score, ovl=None, cut=(), nohd=(), redo=None, pool=None, cutpat=None, fail=None):
    """F._setup (a redo of `redo` ids, a pool = (photos, scores) given by hand) + F._do_shot for each shot of `sids` in ONE run
    (its claims shared) -> ({id: entry}, the console lines)"""
    CFG.update(hits=hits, score=score, ovl=ovl or {}, cut=set(cut), pre=bool(cut), cutpat=dict(cutpat or {}), fail=dict(fail or {}))
    CFG["tries"].clear(); CFG["searched"].clear()
    F._NOHD.clear()
    F._NOHD.update({v: "no 720-1080p stream" for v in nohd})
    out, got = io.StringIO(), {}
    with contextlib.redirect_stdout(out):
        cx = F._setup(slug, redo=redo)
        if pool:
            cx.pool = SP.Pool(slug, pool[0])
            cx.pool.score = lambda texts, sc=pool[1]: dict(sc)
        for sid in sids:
            si = next(i for i, s in enumerate(cx.plan["shots"]) if s["id"] == sid)
            got[sid] = F._do_shot(cx, si, cx.plan["shots"][si], F._Rt())
    LASTCX[0] = cx
    return got, out.getvalue().splitlines()


def rows(slug):
    p = os.path.join("projects", slug, "rejected.jsonl")
    return [json.loads(x) for x in open(p, encoding="utf-8")] if os.path.exists(p) else []


# ============================================================================================ 1. the owner's own corner mark
LINE12 = None


def part1():
    global LINE12
    print("1. shark 12 / sharkgw 3: the line's own broadcaster's corner bug (gap 30's owner exemption)")
    t12, t3 = at(SW, "The BBC's Planet"), at(SW, "When a great")
    said12 = "The BBC's Planet Earth filmed these seal hunts in slow motion at Seal Island."
    LINE12 = " | ".join([said12, "Planet Earth great white seal hunt slow motion", "BBC", "Planet Earth, Seal Island"])
    line3 = " | ".join(["When a great white breaches, it strikes a Cape for a seal from below at full speed.",
                        "Great white breaching, seal strike from below"])
    bbc = "Great White Shark Attack and Breach | Planet Earth | BBC Earth"
    check(f"gate.owner_mark: BBC Earth's own verified upload '{bbc}' on the line that names the BBC (said 'The BBC's Planet Earth "
          f"...', kicker 'BBC') is the owner's ({G.owner_mark(LINE12, bbc, 'BBC Earth', True) if hasattr(G, 'owner_mark') else '-'})",
          lambda: G.owner_mark(LINE12, bbc, "BBC Earth", True) == "BBC's Planet Earth")
    check("...never on shot 3's line (no BBC named), Ayman B.'s re-upload 'Great White Shark Attack - BBC's Planet Earth ®', an "
          "unverified 'BBC Earth' channel, Discovery UK's own upload on the BBC line, nor a BBC Earth title that does not name the "
          "line's work ('Polar Bear Hunts Seal | Frozen Planet | BBC Earth')",
          lambda: G.owner_mark(line3, bbc, "BBC Earth", True) is None
          and G.owner_mark(LINE12, "Great White Shark Attack - BBC's Planet Earth ®", "Ayman B.", None) is None
          and G.owner_mark(LINE12, bbc, "BBC Earth", None) is None
          and G.owner_mark(LINE12, "Incredible Footage of Sharks Leaping Out the Water", "Discovery UK", True) is None
          and G.owner_mark(LINE12, "Polar Bear Hunts Seal | Frozen Planet | BBC Earth", "BBC Earth", True) is None)
    # the real clip: the A arm's shot 12 (fixtures, md5-pinned)
    clip = pinned("shark-A_shot_12.mp4")
    if not clip:
        SKIP.append("1 (the test day's shot-12 clip is not on this PC)")
        print("  skip  the test day's shot-12 clip (research/qa/footage_r3/fixtures) is not on this PC")
    else:
        lw = "Great White Shark Planet Earth Great White Shark slow motion Great White Shark Seal Island slow motion breach"
        own = G.owner_mark(LINE12, bbc, "BBC Earth", True) if hasattr(G, "owner_mark") else None
        r0 = G.overlay_reason(clip, lw)
        try:
            r1, r2 = G.overlay_reason(clip, lw, owner=own), G.overlay_more(clip, lw, owner=own)
        except TypeError as e:
            r1 = r2 = f"error {e}"
        check(f"the real clip (Qzxy3GtSzt0 @ 73 s): refused for its corner bug as on the test day ({r0}) - passed with its owner "
              f"({r1}; the stricter passes: {r2})", lambda: r0 == CORNER and r1 is None and r2 is None)
        e12 = {"platform": "youtube", "id": "Qzxy3GtSzt0", "title": bbc, "channel": "BBC Earth", "kind": "video"}
        try:
            f0 = R._fetch_checks(clip, e12, "Great White " + LINE12)
            f1 = R._fetch_checks(clip, e12, "Great White " + LINE12, owner=own)
        except TypeError as e:
            f0, f1 = CORNER, f"error {e}"
        check(f"...the redo's soft-miss check (review._fetch_checks) refuses it without the owner ({f0}), passes it with ({f1})",
              lambda: f0 == CORNER and f1 is None)
    # synthetic clips: a corner logo passes with an owner, captions and a static line at the bottom never do
    font = os.path.join(ROOT, "library", "fonts", "Anton-Regular.ttf").replace("\\", "/").replace(":", "\\:")

    def make(name, vf):
        out = os.path.join(TMP, name + ".mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "mandelbrot=s=1280x720:rate=30,format=yuv420p", "-t", "6",
                        "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out], check=True)
        return out
    logo = make("logo", f"drawtext=fontfile='{font}':text='BBC':fontsize=46:fontcolor=white:borderw=3:bordercolor=black:x=40:y=34")
    caps = make("caps", ",".join(
        f"drawtext=fontfile='{font}':text='{t}':fontsize=40:fontcolor=white:box=1:boxcolor=black@0.75:boxborderw=12:"
        f"x=(w-tw)/2:y=h-110:enable='between(t,{a},{b})'"
        for t, a, b in (("The seals leave the island at dawn", 0, 2.1), ("and the sharks wait below them", 2.1, 4.1),
                        ("in the channel they must cross", 4.1, 6.1))))
    tick = make("tick", f"drawtext=fontfile='{font}':text='BREAKING NEWS - SHARK ATTACK OFF SEAL ISLAND':fontsize=34:"
                        f"fontcolor=white:box=1:boxcolor=black@0.8:boxborderw=10:x=(w-tw)/2:y=h-70")
    for p in (logo, caps, tick):
        G.prefetch(p)
    try:
        a0, a1 = G.overlay_reason(logo), G.overlay_reason(logo, "", owner="BBC's Planet Earth")
        c1, k1 = G.overlay_reason(caps, "", owner="BBC's Planet Earth"), G.overlay_reason(tick, "", owner="BBC's Planet Earth")
    except TypeError as e:
        a0 = a1 = c1 = k1 = f"error {e}"
    check(f"a 'BBC' bug burnt into the corner of a moving picture: refused ({a0}), passed for its owner ({a1}) - captions ({c1}) "
          f"and a static line along the bottom ({k1}) stay refused for the owner too",
          lambda: str(a0).startswith("another channel's logo") and "(corner at" in str(a0) and a1 is None
          and str(c1).startswith("burnt-in caption") and bool(k1) and not str(k1).startswith("error"))


def part1b():
    print("1b. the same in the shot loop and the redo's avoid lists (fakes around the real code)")
    bbc = "Great White Shark Attack and Breach | Planet Earth | BBC Earth"
    # the shot loop: the real search of shot 12 ('Great White Shark Seal Island slow motion breach', 16 hits, B1's searches.json)
    q = "Great White Shark Seal Island slow motion breach"
    hits = [H("vFgyFLbLejE", "Flying Shark: Great White Breaches Off South Africa's Coast", "truly", 163, True),
            H("Qzxy3GtSzt0", bbc, "BBC Earth", 196, True),
            H("tigIiGT0yO8", "Great White Shark Breach Attack in Epic Slow Motion | Shark Week Highlight", "Lion Mountain TV", 43),
            H("_Y-zCc9tVAw", "FULL EPISODE: Great White Shark Attack Compilation | 4K Seal Island Documentary", "Nature's Wildlife",
              3671),
            H("5I1QBOoFkZ8", "Great White Sharks Seal Island predations and breach/kill #1", "Desertmark69", 68),
            H("nNLGAEREkF4", "Great White Shark Breaches in SLOW MOTION", "The Slow Down Show", 130),
            H("GJHDjmReMC0", "Great White Shark Legend - Seal Island and Breach clip", "African Shark Eco-Charters", 217),
            H("pIq0L8Y69Hs", "Great White Shark Breaching", "unrealdive", 17),
            H("pgYmY6--DjI", "Incredible Footage of Sharks Leaping Out the Water", "Discovery UK", 478, True),
            H("4EojXTOtNTA", "Breaching Great White Sharks | Shweekend", "Discovery", 73, True),
            H("zcCqYG5ruEc", "No Safe Passage | Air Jaws", "Discovery UK", 469, True),
            H("mmEHH6u8ivs", "Great White Shark attacks Cape Fur Seal Pup", "Great White Shark", 58),
            H("uu3wYFTjcjg", "Great White Shark Breeching in Slow Motion at 1000 Frames per Second", "BiopixelOceans", 74),
            H("8NfLiFKwBC8", "Death from Below: Great White Sharks of Seal Island | Wildlife Documentary EP13", "Untamed Earth", 301),
            H("H2zLvWeyiJY", "Great White Shark Attack - BBC's Planet Earth ®", "Ayman B.", 185),
            H("5KqaHHZdKkI", "SEAL ISLAND | Inside the Deadliest Hunting Ground of Great White Sharks | Nature Animal Documentary",
              "Ocean Thesis", 7655)]
    # (vFgyFLbLejE / mmEHH6u8ivs: left by B1's earlier shots before shot 12 searched - "1 a burnt-in logo / captions earlier", the
    # @greatwhitesharksa watermark; avoided here the same way. Shot 3 searches 'Great White Shark breach Cape fur seal': BBC Earth's
    # clip and the clip B1's redo gave shot 3 - GJHDjmReMC0, 0.092)
    q3 = "Great White Shark breach Cape fur seal"
    h3 = [hits[1], H("GJHDjmReMC0", "Great White Shark Legend - Seal Island and Breach clip", "African Shark Eco-Charters", 217)]
    plan = shark_plan("Great White Shark", {
        3: {"queries": [q3]},
        12: {"queries": [q], "avoid": ["vFgyFLbLejE", "mmEHH6u8ivs"],
             "overlays": [{"type": "lower_third", "at": 1.0, "at_word": "Planet", "kicker": "BBC", "text": "Planet Earth, Seal Island",
                           "dur": 3.5}]}})
    project("td_shark12", SW, plan)
    sc = {"Qzxy3GtSzt0": 0.9121, "5I1QBOoFkZ8": 0.579, "GJHDjmReMC0": 0.092}   # (A's 0.912 for the BBC clip, B1's 0.579 / 0.092)
    got, lines = run_shots("td_shark12", [3, 12], {q: hits, q3: h3}, sc, ovl={"Qzxy3GtSzt0": CORNER})
    check(f"the shot loop, one run: shot 3's line (no BBC) refuses BBC Earth's clip for its corner bug and takes another "
          f"({(got.get(3) or {}).get('id')}); shot 12's line (the BBC's Planet Earth) tries it again and takes it "
          f"({(got.get(12) or {}).get('id')}) - B1 took Desertmark69's 0.579 clip",
          lambda: (got.get(3) or {}).get("id") == "GJHDjmReMC0" and (got.get(12) or {}).get("id") == "Qzxy3GtSzt0"
          and any("shot 3:" in x and CORNER in x for x in lines)
          and any("shot 12:" in x and "the line's own broadcaster" in x for x in lines))
    # review._seed_avoid: the redo's avoid lists from rejected.jsonl - B1's own row 26 (shot 12, Qzxy3GtSzt0@73)
    P = project("td_shark12r", SW, shark_plan("Great White Shark", {
        3: {"queries": [q], "miss": "soft", "miss_why": {"problem": "cage divers with sharks underwater, no breach on a Cape fur seal"}},
        12: {"queries": [q], "miss": "soft", "miss_why": {"problem": "Grey murky water with a tiny fin, no seal hunt or slow-motion "
                                                                    "breach visible"},
             "overlays": [{"type": "lower_third", "at": 1.0, "at_word": "Planet", "kicker": "BBC", "text": "Planet Earth, Seal Island",
                           "dur": 3.5}]}}))
    open(os.path.join(P, "rejected.jsonl"), "w", encoding="utf-8").write(json.dumps(
        {"t": "14:34:58", "shot": "12", "source": "Qzxy3GtSzt0@73", "reason": CORNER}) + "\n")
    jw(os.path.join(P, "searches.json"), {"searches": [{"q": q, "cc": False, "t": 1794580149, "hits": hits}]})
    pl = json.load(open(os.path.join(P, "plan.json"), encoding="utf-8"))
    try:
        R._seed_avoid(P, pl, [3, 12])
    except Exception as e:                                       # noqa: BLE001
        print(f"  (_seed_avoid: {e.__class__.__name__}: {str(e)[:80]})")
    by = {s["id"]: s for s in pl["shots"]}
    check(f"review._seed_avoid: rejected.jsonl's corner row for BBC Earth's clip puts it on shot 3's avoid list "
          f"({by[3].get('avoid')}), never on the BBC line's ({by[12].get('avoid')}) - B1's redo had it there",
          lambda: "Qzxy3GtSzt0" in (by[3].get("avoid") or []) and "Qzxy3GtSzt0" not in (by[12].get("avoid") or []))


# ============================================================================================ 2. ranks 9-16 wait (abilene 8)
def part2():
    print("2. abilene 8: a search's ranks 9-16 wait until the shot's later searches had their first 8 (gap 16)")
    q1, q2, q3 = ("Stargate Abilene construction workers", "Abilene Texas construction workers site",
                  "construction workers arriving site footage")
    # the B1 arm's 16 hits of search 1 (searches.json) and the A arm's 8 of search 2 - B1 never ran it
    h1 = [H("5t7_4NcOV-w", "Inside America's $100 Billion STARGATE AI Data Center – Nothing Like This Exists On Earth!",
            "Rewired States", 1052),
          H("GhIJs4zbH0o", "Inside OpenAI's Stargate Megafactory with Sam Altman | The Circuit", "Bloomberg Originals", 2532),
          H("tJ-wM17rq64", "Stargate data center project in Abilene, TX", "Whitney Tilson", 17),
          H("k0IDT38ePD8", "stargate project Abilene tx", "BCAI", 113),
          H("-Lq8vl1xf8s", 'Visiting "Stargate," the Data Center in Abilene', "City of Granbury", 454),
          H("wGw-4fVMPeU", '"Abilene Texas A-I Data Center is Hiring- How to Get These Construction Jobs."', "bills stealth camper", 55),
          H("pXPQh_0WGrY", "Abilene's Data Center advances swiftly with 5,000+ workers", "BigCountryHomepage", 139),
          H("t20TdGue_OQ", "Shackelford County selected for new Stargate AI data center, possible expansion for Abilene",
            "BigCountryHomepage", 62),
          H("tFjm3p015pA", "Data center boom fueling Abilene housing crisis", "KVUE", 203),
          H("Dpf5l0S8nvI", "Abilene emerges as major hub for massive AI data center development | Texas Monthly", "CBS TEXAS", 289),
          H("CLS3GLrI6xE", "Stargate project Abilene, texas", "Big Country Aerial Imagery", 569),
          H("T5tI9soEV_k", "Inside Abilene: Who Really Powers Stargate? | AI Infrastructure", "DeyronLabs", 392),
          H("I--TSYP6-GY", "AI Next Door: What Abilene learned living by Stargate, and what Effingham Co. could see", "WTOC", 1251),
          H("Ai-8v_NfHlY", "'IT'S HUGE': Fox gets sneak peek into 'Stargate' data center", "Fox Business", 158),
          H("rvlUd7GOCnc", "Why Is a West Texas Town Paying for OpenAI’s Stargate?", "THE CONCRETE WHY", 643),
          H("WkkgqXrg-Xg", "Building the Future of AI Infrastructure with Oracle: Abilene, TX", "Oracle", 77)]
    h2 = [H("0b64kBlvTwA", "6,000 Workers Built This AI Data Center in Texas. Only 57 Jobs Are Guaranteed", "Fortune & Fall", 1146),
          H("p87F1i71lPA", "The $500 Billion AI City in the Middle of Texas", "Unmapped", 651),
          H("Vh8GRyoExPs", "Unbelievable Smart Workers | Genius Construction Skills, Crazy Fails | Part 114 #construct", "Epic Fails", 3603),
          H("rvlUd7GOCnc", "Why Is a West Texas Town Paying for OpenAI’s Stargate?", "THE CONCRETE WHY", 643),
          H("id7YHf3OjNw", "10 Reasons You Will HATE Living in Abilene, Texas", "Living in Abilene Texas With The Tonya Harbin Team", 821),
          H("EmcTX_o4LCI", "The Developments That Could Change Abilene, Texas | Kyle Paul on What's Next for Abilene",
            "Living in Abilene Texas With The Tonya Harbin Team", 1055),
          H("pXPQh_0WGrY", "Abilene's Data Center advances swiftly with 5,000+ workers", "BigCountryHomepage", 139),
          H("Fcl5LoWum0g", "EVERYTHING You NEED to Know BEFORE Moving to Abilene, Texas in 2026 | Living in Abilene, T",
            "Living in Abilene Texas With The Tonya Harbin Team", 940)]
    t8 = at(AW, "Thousands of construction")
    shots = [{"id": 7, "start": at(AW, "West Texas offered"), "kind": "video", "must_show": "West Texas wind turbines and open land",
              "queries": ["West Texas wind farm aerial"]},
             # (left by B1's earlier shots before shot 8 searched: two burnt-in logos, the retired subject film, a clip held by
             # another shot - B1's log: "2 a burnt-in logo / captions earlier"; the plan's avoid list stands for them here)
             {"id": 8, "start": t8, "kind": "video", "must_show": "Construction workers at Stargate Abilene site",
              "queries": [q1, q2, q3], "avoid": ["t20TdGue_OQ", "Ai-8v_NfHlY", "CLS3GLrI6xE", "tJ-wM17rq64"]},
             {"id": 9, "start": at(AW, "For more than"), "kind": "video", "must_show": "Texas cattle ranch and cotton fields",
              "queries": ["West Texas cattle ranch drone"]}]
    project("td_abilene8", AW, {"subject": "Stargate Abilene", "any_license": True, "commentary": False, "photo_every": 0,
                                "shots": shots})
    # the test day's verdicts: the two montages (5t7 / GhIJ in both arms, 0b64 in A), k0IDT38ePD8's 0.001, the logos of T5tI9soEV_k
    # / rvlUd7GOCnc, -Lq8vl1xf8s with no 720-1080p stream; WTOC's 0.018 (B1 took it) and Unmapped's 0.264 (A took it)
    sc = {"k0IDT38ePD8": 0.001, "I--TSYP6-GY": 0.0182, "p87F1i71lPA": 0.264}
    ovl = {"T5tI9soEV_k": "another channel's logo / watermark burnt in (corner at 17,11 153x14 of 640 px, strokes 0.20)",
           "rvlUd7GOCnc": "another channel's logo / watermark burnt in (corner at 465,18 160x16 of 640 px, strokes 0.22)"}
    got, lines = run_shots("td_abilene8", [8], {q1: h1, q2: h2}, sc, ovl=ovl,
                           cut=("5t7_4NcOV-w", "GhIJs4zbH0o", "0b64kBlvTwA"), nohd=("-Lq8vl1xf8s",))
    e = got.get(8) or {}
    check(f"abilene 8: search 1's first 8 are tried ({CFG['tries'][:3]}), its ranks 9-16 wait - search 2 runs and the shot takes "
          f"Unmapped's 'The $500 Billion AI City in the Middle of Texas' at 0.264 ({e.get('id')}, {e.get('query')}); WTOC's rank-13 "
          f"comparison piece (0.018, B1's clip) is never tried ({CFG['tries']})",
          lambda: e.get("id") == "p87F1i71lPA" and e.get("query") == q2 and "I--TSYP6-GY" not in CFG["tries"]
          and CFG["searched"][:2] == [q1, q2] and any("wait until every later search" in x for x in lines))
    # ...and the last search of a shot keeps its 16 hits in order (nothing later to wait for): rank 9+ tried at once
    shots1 = [dict(shots[0]), dict(shots[1], queries=[q1]), dict(shots[2])]
    project("td_abilene8b", AW, {"subject": "Stargate Abilene", "any_license": True, "commentary": False, "photo_every": 0,
                                 "shots": shots1})
    got, lines = run_shots("td_abilene8b", [8], {q1: h1}, sc, ovl=ovl, cut=("5t7_4NcOV-w", "GhIJs4zbH0o"), nohd=("-Lq8vl1xf8s",))
    check(f"...a shot whose only search it is: ranks 9-16 are tried in its one turn as before (B1's own clip: "
          f"{(got.get(8) or {}).get('id')})", lambda: (got.get(8) or {}).get("id") == "I--TSYP6-GY"
          and not any("wait until every later search" in x for x in lines))


# ============================================================================================ 3. the hard-miss redo's photo (sharkgw 14)
def part3():
    print("3. sharkgw 14: the hard-miss redo photo - its search never cut inside the subject, a namesake refused, a floor, the pool "
          "before the photo search")
    cx = types.SimpleNamespace(plan={"subject": "Great White"}, subj_word="great", sp_head="shark")
    q = "Nicole Great White South Africa Australia"
    check(f"the photo search's short form keeps the subject's phrase whole: '{q}' -> "
          f"{F._photo_short(cx, q) if hasattr(F, '_photo_short') else '-'} (the test day: 'Nicole Great')",
          lambda: F._photo_short(cx, q) == ["Nicole Great White"]
          and F._photo_short(cx, "tagged Great White Nicole migration") == ["tagged Great White"]
          and F._photo_short(cx, "Great White") == [])
    cxn = types.SimpleNamespace(plan={"subject": "Great White"}, sp_head="shark", vspecies={})
    check("a photo naming the line's name for its animal and no animal is a namesake: 'File:Nicole (21188972918).jpg' refused; "
          "'Nicole the great white shark, tagged by OCEARCH' and 'File:Great White Shark (Carcharodon carcharias) (32872284396).jpg' "
          "never", lambda: bool(F._namesake_photo(cxn, ["Nicole"], {}, "File:Nicole (21188972918).jpg"))
          and F._namesake_photo(cxn, ["Nicole"], {}, "Nicole the great white shark, tagged by OCEARCH") is None
          and F._namesake_photo(cxn, ["Nicole"], {}, "File:Great White Shark (Carcharodon carcharias) (32872284396).jpg") is None)
    # the redo of shot 14 (plan.json after the review: the reviewer's searches, a HARD miss for the white shark trust.org logo)
    s14 = {"queries": ["Nicole Great White South Africa Australia", "tagged Great White Nicole migration",
                       "Great White Nicole tracking nine months", "Nicole tagged Great White Shark b-roll"],
           "overlays": [{"type": "lower_third", "at": 1.0, "at_word": "Nicole", "kicker": "Tagged Shark",
                         "text": "Nicole: South Africa to Australia", "dur": 3.5}],
           "miss": "hard", "miss_why": {"kinds": ["overlay"], "problem": "white shark trust.org channel logo watermark; no tagged shark "
                                                                         "named Nicole or tracking map",
                                        "channel": "SHARK BYTES", "title": "Fastest EVER: White Shark's 12,000-Mile Ocean Trek!"}}
    nicole, boat = picture(os.path.join(TMP, "nicole.jpg"), 71), picture(os.path.join(TMP, "p13.jpg"), 72)
    PH[:] = [(F.pic_hash(nicole), 0.0), (F.pic_hash(boat), 0.948)]
    pool = [{"file": "p13.jpg", "title": "File:Great White Shark (Carcharodon carcharias) (32872284396).jpg",
             "desc": "The Shallows, Gansbaai, Western Cape, SOUTH AFRICA",
             "url": "https://commons.wikimedia.org/wiki/File:Great_White_Shark_(Carcharodon_carcharias)_(32872284396).jpg"}]
    called = []

    def wiki(qq, dest, subject=None, line="", refuse=None):      # Commons answers the woman named Nicole (B1 05_redo.log:199)
        called.append(qq)
        title = "File:Nicole (21188972918).jpg"
        if refuse is not None and refuse(title):
            return None
        shutil.copy(nicole, dest)
        return {"title": title, "url": "https://commons.wikimedia.org/wiki/File:Nicole_(21188972918).jpg", "license": "CC BY 2.0"}

    def redo_project(slug):
        P = project(slug, SW, shark_plan("Great White", {14: s14}))
        open(os.path.join(P, "media", "shot_14.mp4"), "wb").write(b"HsMdUOKhl_4" + b"\0" * 5000)
        jw(os.path.join(P, "sources.json"), {"14": {"platform": "youtube", "id": "HsMdUOKhl_4", "channel": "SHARK BYTES",
                                                    "title": "Fastest EVER: White Shark's 12,000-Mile Ocean Trek!",
                                                    "url": "https://www.youtube.com/watch?v=HsMdUOKhl_4", "file": "media/shot_14.mp4",
                                                    "from": 265.0, "to": 271.5, "kind": "video", "query": "Nicole tagged Great White Shark",
                                                    "match": 0.864}})
        os.makedirs(os.path.join(P, "pool_photos"), exist_ok=True)
        shutil.copy(boat, os.path.join(P, "pool_photos", "p13.jpg"))
        return P
    F.wiki_image = wiki
    try:
        redo_project("td_gw14")
        got, lines = run_shots("td_gw14", [14], {}, {}, redo=[14], pool=(pool, {"p13.jpg": 0.948}))
        e = got.get(14) or {}
        check(f"the hard miss's redo asks the subject pool before the photo search: the great white by a boat (32872284396, 0.948 - "
              f"the photo the A arm kept) ({e.get('title')}), never the woman named Nicole (photo searches: {called})",
              lambda: e.get("pool") == "p13.jpg" and "Nicole (2118" not in str(e.get("title")) and not called)
        P = redo_project("td_gw14b")
        called.clear()
        got, lines = run_shots("td_gw14b", [14], {}, {}, redo=[14])
        e = got.get(14) or {}
        rj = [r for r in rows("td_gw14b") if "Nicole (2118" in str(r.get("source"))]
        check(f"...with no pool: the photo search asks 'Nicole Great White' ({called}), the namesake is refused "
              f"({[r['reason'][:60] for r in rj]}), the shot never takes it ({e.get('title') or e.get('id')})",
              lambda: "Nicole Great White" in called and "Nicole Great" not in called and rj and "namesake" in rj[0]["reason"]
              and "Nicole (2118" not in str(e.get("title")))
        # a non-namesake photo at 0.000 for the line: the floor
        F.wiki_image = lambda qq, dest, subject=None, line="", refuse=None: (shutil.copy(nicole, dest), {
            "title": "File:White shark.jpg", "url": "https://commons.wikimedia.org/wiki/File:White_shark.jpg", "license": "CC BY 2.5"})[1]
        redo_project("td_gw14c")
        got, lines = run_shots("td_gw14c", [14], {}, {}, redo=[14])
        e = got.get(14) or {}
        check(f"...a photo that names the animal but scores 0.000 for the line is under a hard redo's floor ({F.POOL_MIN}) - never "
              f"taken ({e.get('title') or e.get('id')})", lambda: e.get("title") != "File:White shark.jpg"
              and any("a hard redo's photo under the floor" in str(r.get("reason")) for r in rows("td_gw14c")))
    finally:
        F.wiki_image = lambda q, dest, subject=None, line="", refuse=None: None
        PH.clear()


# ============================================================================================ 4-5. the species title rules
def part45():
    print("4-5. sharkgw 9 / shark 9: title_relevant's drop is logged; the 'whale shark' titles stay refused (batch 5)")
    qd = "Galapagos Islands hammerhead sharks drone footage"
    h9 = [H("mwUSSUa-dJA", "Diving Into a School of Hammerhead Sharks", "Adventures with Duncan", 257),
          H("llXRJjY_PjY", "Scuba Diving With WHALE SHARKS In The Galapagos", "Adventures with Duncan", 312),
          H("Yheu1cfFh44", "Galapagos Islands - Extraordinary Voyages - 4K", "Fly&Dive", 224),
          H("GxFuRkRTLng", "Diving with galapagos sharks off the north shore of Oahu island in Hawaii", "woodturningfool", 110),
          H("z0wmQ98pTYY", "hammerhead and white tip sharks", "Ryan Chan", 243),
          H("q1l7whNFi4A", "SNORKELLING THE GALAPAGOS ISLANDS || Penguins, Sea Lions, Rays, Turtles || 10 day Galapago",
            "Escaping Comfort Zone", 426)]
    project("td_gw9", SW, shark_plan("Great White", {9: {"queries": [qd], "overlays": [
        {"type": "lower_third", "at": 1.0, "at_word": "Galapagos", "kicker": "Galapagos Islands", "text": "Scalloped hammerhead schools",
         "dur": 3.5}]}}))
    got, lines = run_shots("td_gw9", [9], {qd: h9}, {"mwUSSUa-dJA": 0.9018})
    rj = [r for r in rows("td_gw9") if "WHALE SHARKS In The Galapagos" in str(r.get("source"))]
    check(f"sharkgw 9: 'Scuba Diving With WHALE SHARKS In The Galapagos' dropped by title_relevant (the head of another species) is "
          f"in rejected.jsonl ({[r['reason'][:90] for r in rj]}) - never tried ({CFG['tries']})",
          lambda: rj and rj[0]["reason"].startswith("off-topic title") and "another species" in rj[0]["reason"]
          and "llXRJjY_PjY" in rj[0]["source"] and "llXRJjY_PjY" not in CFG["tries"])
    qs = "Galapagos Islands hammerhead sharks"
    h5 = [H("KsWuJtQpgsw", "Hammerhead Sharks' Complex Mating Rituals | BBC Earth", "BBC Earth", 238, True),
          H("6xfHxOXhtpc", "THREE HOURS of the World's Best Dive: Thousands of Hammerhead Sharks in the Galapagos Isla",
            "Nature Tripper", 10882),
          H("SMM-JN-LamU", "See a Hidden Hammerhead Shark Nursery in the Galapagos | National Geographic", "National Geographic", 172,
            True),
          H("YCo_TLTFBak", "Hammerheads and Whale Sharks! | Darwin & Wolf, Galapagos Islands | Scuba Diving", "Omni Reef", 272),
          H("9yA_bdLpjIs", "How Hammerhead Sharks Could be Affected by El Niño in Galapagos | Ep. 45 (EN)",
            "Charles Darwin Foundation", 1097),
          H("CIAfrj5L3-A", "Galapagos: Realm of Giant Sharks HD", "MagellanTV", 3168),
          H("PYZskMNpw_4", "Diving with Hammerhead Sharks in the Galapagos !", "BackpackingSimon", 921),
          H("xeL13MCMeus", "Diving with HAMMERHEAD SHARKS at Darwin's Arch | 4K", "egoceanic", 187),
          H("Melxo6eKgoA", "See a Hidden Hammerhead Shark Nursery in the Galapagos | Nat Geo Wild", "Nat Geo Animals", 172),
          H("BWhVJUDOCR4", "My Galápagos Liveaboard Experience: Hammerheads & Giant Whale Sharks", "Kaush", 1784),
          H("dfFPOygh2xs", "Scuba Diving with HUGE Hammerhead Schools and Whale Sharks at Wolf Island, Galapagos - 4K",
            "The Dive Planner", 593)]
    project("td_shark9", SW, shark_plan("Great White Shark", {9: {"queries": [qs]}}))
    got, lines = run_shots("td_shark9", [9], {qs: h5}, {"CIAfrj5L3-A": 0.898})
    whale = ("YCo_TLTFBak", "dfFPOygh2xs", "BWhVJUDOCR4")
    rs = [r for r in rows("td_shark9") if "another species: 'whale shark' (the line names hammerhead shark)" in str(r.get("reason"))]
    check(f"shark 9 (kept from batch 5 - it won the shot): the three 'whale shark' titles are refused before any download "
          f"({len(rs)} rows: 'another species: whale shark') and never tried ({[v for v in CFG['tries'] if v in whale]})",
          lambda: len(rs) == 3 and not any(v in whale for v in CFG["tries"]))



# ============================================================================================ 6. batch 13 (the code review of batch 12)
FILM = {}                                                        # the synthetic film every subject film is cut from (one file)
# the A arm's subject films (ewc_r3_before zz-r3-shark-A pool/subject_films.json: what main's 'Great White Shark' search chose) and
# the Nat Geo film's real takes (pool/cat/takes_sf_3DkEePjRP04.json)
A_FILMS = [("cEHOT9qqhDA", "Gansbaai: Home of Flying Great White Sharks", "Beautiful News Travel", 60, None),
           ("oGtQKF62ZYg", "Great white shark swims into cage", "smackme1", 21, None),
           ("3DkEePjRP04", "Orca Grandmother Defeats Great White Shark with One Blow | Queens", "National Geographic", 101, True),
           ("t82m6vPhsEA", "Great White Sharks of Guadalupe Island | Most Wanted Sharks", "National Geographic", 243, True)]
NATGEO_TAKES = [(0.25, 4.17), (4.67, 8.01), (8.51, 20.19), (26.07, 33.5), (34.0, 39.79), (45.25, 49.0), (52.09, 58.0), (65.5, 71.5),
                (73.5, 82.5)]
# shot 5's thumbnails on its own words (the real gate, measured here: s0 / s1 of each take) - the orca strike 0.792, the fin 0.790
NATGEO_THUMBS5 = [0.0, 0.0, 0.331, 0.615, 0.506, 0.790, 0.157, 0.792, 0.127, 0.002, 0.866, 0.848, 0.172, 0.511, 0.744, 0.496, 0.198,
                  0.195]


def films_project(slug, plan, films, takes, words=SW, spare=None):
    """a project whose pool holds subject films - pool/subject_films.json (its "subject" = the plan's film subject), each film's
    file (the synthetic film: the cuts are real), a fake catalog (RU._film_takes: clean takes, 2 real thumbnails each) -> its folder"""
    P = project(slug, words, plan)
    pool = os.path.join(P, "pool")
    os.makedirs(os.path.join(pool, "cat"))
    if "src" not in FILM:
        FILM["src"] = os.path.join(TMP, "film.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=30", "-t", "90", "-c:v",
                        "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", FILM["src"]], check=True)
    rows = []
    for vid, title, ch, d, ver in films:
        name = "sf_" + vid
        shutil.copy(FILM["src"], os.path.join(pool, name + ".mp4"))
        rows.append({"id": vid, "name": name, "title": title, "channel": ch, "duration": d, "rank": 2,
                     "why": "its title names the whole subject", **({"verified": True} if ver else {})})
        tk = []
        for a, e in takes.get(vid, [(2.0, 14.0), (16.0, 28.0)]):
            th = []
            for j in range(2):
                p = os.path.join(pool, "cat", f"t_{name}_{a:.2f}_{e:.2f}_{j}.jpg")
                Image.new("RGB", (240, 135), (40, 80, 160)).save(p)
                th.append(p)
            tk.append({"film": name, "a": a, "e": e, "th": th, "face": 0, "luma": 70, "dup": 0.0})
        TAKES[name] = tk
    jw(os.path.join(pool, F.FILMS_FILE), {"v": 1, "subject": F._film_subject(slug, plan), "searched": [plan["subject"]], "tries": 1,
                                          "films": rows, **({"spare": spare} if spare else {})})
    return P


TAKES = {}


def part6():
    print("6. batch 13 - the code review of batch 12 (the films back on for shark, the namesake rule, the redo's weak clip, the refill)")
    RU._film_takes = lambda slug, name, min_len=3.2: [dict(t) for t in TAKES.get(name, [])]
    # ---- 6a: shark (subject 'Great White Shark', films on since batch 12): shots 5, 9 and 12 in ONE first fetch with the A arm's films
    q5 = ["Great White Shark dorsal fin surface", "Great White Shark fin cruising surface"]   # (the cloned plan's own searches)
    q9 = "Galapagos Islands hammerhead sharks"
    q12 = "Great White Shark Seal Island slow motion breach"
    t5, t6 = at(SW, "A dorsal fin"), at(SW, "In Gansbaai, tourists")
    lt12 = [{"type": "lower_third", "at": 1.0, "at_word": "Planet", "kicker": "BBC", "text": "Planet Earth, Seal Island", "dur": 3.5}]
    plan = shark_plan("Great White Shark", {5: {"queries": q5}, 6: {"start": round(t5 + 4.82, 2)},   # (shot 5 is 4.82 s, as on the day)
                                            9: {"queries": [q9]},
                                            12: {"queries": [q12], "avoid": ["vFgyFLbLejE", "mmEHH6u8ivs"], "overlays": lt12}})
    films_project("td_sf", plan, A_FILMS, {"3DkEePjRP04": NATGEO_TAKES})
    h9 = [H("KsWuJtQpgsw", "Hammerhead Sharks' Complex Mating Rituals | BBC Earth", "BBC Earth", 238, True),
          H("YCo_TLTFBak", "Hammerheads and Whale Sharks! | Darwin & Wolf, Galapagos Islands | Scuba Diving", "Omni Reef", 272),
          H("CIAfrj5L3-A", "Galapagos: Realm of Giant Sharks HD", "MagellanTV", 3168)]
    h12 = [H("Qzxy3GtSzt0", "Great White Shark Attack and Breach | Planet Earth | BBC Earth", "BBC Earth", 196, True),
           H("5I1QBOoFkZ8", "Great White Sharks Seal Island predations and breach/kill #1", "Desertmark69", 68)]

    def th(name, texts):                                         # (the thumbnails: shot 5's real ones; every take 0.06 on the
        n = 2 * len(TAKES[name])                                 # hammerhead line, 0.5 on the BBC line - any film fits them)
        if texts[0].startswith("Shark dorsal fin"):
            return NATGEO_THUMBS5 if name == "sf_3DkEePjRP04" else [0.3] * n
        return [0.06 if texts[0].startswith("Scalloped") else 0.5] * n
    CFG["thumbs"] = th
    # (the cut clips: shot 5's three windows of the Nat Geo film as the real gate scored them here - the orca strike @27.18 0.7795,
    # the fin @13.87 0.6149 and @8.85 0.8768; any other take 0.0551, the orca take's real match on the hammerhead line)
    sc = {"sf_3DkEePjRP04@27.18": 0.7795, "sf_3DkEePjRP04@13.87": 0.6149, "sf_3DkEePjRP04@8.85": 0.8768,
          **{"sf_" + f[0]: 0.0551 for f in A_FILMS}, "CIAfrj5L3-A": 0.898, "Qzxy3GtSzt0": 0.9121, "5I1QBOoFkZ8": 0.579}
    got, lines = run_shots("td_sf", [5, 9, 12], {q9: h9, q12: h12}, sc, ovl={"Qzxy3GtSzt0": CORNER})
    e5, e9, e12 = (got.get(i) or {} for i in (5, 9, 12))
    sp9 = [r for r in rows("td_sf") if r.get("shot") == "9" and "(subject film" in str(r.get("source"))
           and str(r.get("reason")).startswith("another species: 'great white shark' (the line names hammerhead shark)")]
    check(f"shark 9 (the Galapagos hammerhead line): no subject film take - the 4 great-white film titles name another species "
          f"({len(sp9)} rows in rejected.jsonl), its own search '{q9}' runs ({CFG['searched']}) and takes MagellanTV's 0.898 "
          f"({e9.get('id')}, {e9.get('film') or 'no film'}) - batch 12 took 'Orca Grandmother Defeats Great White Shark' first",
          lambda: not e9.get("film") and e9.get("id") == "CIAfrj5L3-A" and q9 in CFG["searched"] and len(sp9) == 4)
    check(f"shark 12 (the line that names the BBC): no film of another channel - its search reaches BBC Earth's own Planet Earth "
          f"clip ({e12.get('id')}, {e12.get('film') or 'no film'})", lambda: not e12.get("film") and e12.get("id") == "Qzxy3GtSzt0"
          and any("shot 12:" in x and "of another channel than BBC's" in x for x in lines))
    check(f"shark 5: the Nat Geo film's takes 26.07-33.50 (the orca strike) and 8.51-20.19 (the fin) tie on the thumbnails (0.792 / "
          f"0.790) - their clips decide: the fin take, cut at 8.85 s (0.877), not the orca strike (0.780) ({e5.get('take')} @ "
          f"{e5.get('from')}, {e5.get('match')})", lambda: e5.get("film") == "sf_3DkEePjRP04" and e5.get("take") == [8.51, 20.19]
          and e5.get("from") == 8.85 and e5.get("match") == 0.8768
          and [x for x in CFG["tries"] if x.startswith("sf_")] == ["sf_3DkEePjRP04@27.18", "sf_3DkEePjRP04@13.87",
                                                                   "sf_3DkEePjRP04@8.85"])
    # ---- 6b: a broadcaster's own upload as a subject film (fix 1's hole): refused for its BBC bug on shot 3's line, never retired -
    # shot 12's line (the BBC's Planet Earth) cuts it
    bbc = ("Qzxy3GtSzt0", "Great White Shark Attack and Breach | Planet Earth | BBC Earth", "BBC Earth", 196, True)
    q3 = "Great White Shark breach Cape fur seal"
    plan = shark_plan("Great White Shark", {3: {"queries": [q3]}, 12: {"queries": [q12], "overlays": lt12}})
    P = films_project("td_sfbbc", plan, [bbc], {"Qzxy3GtSzt0": [(60.0, 72.0), (73.5, 85.5)]})
    CFG["thumbs"] = lambda name, texts: [0.5] * (2 * len(TAKES[name]))
    got, lines = run_shots("td_sfbbc", [3, 12], {q3: [H("GJHDjmReMC0", "Great White Shark Legend - Seal Island and Breach clip",
                                                       "African Shark Eco-Charters", 217)], q12: []},
                           {"sf_Qzxy3GtSzt0": 0.9121, "GJHDjmReMC0": 0.092}, ovl={"sf_Qzxy3GtSzt0": CORNER})
    fr = (json.load(open(os.path.join(P, "pool", F.FILMS_FILE), encoding="utf-8"))["films"] or [{}])[0]
    bad = LASTCX[0].claims.bad("Qzxy3GtSzt0") if LASTCX[0] else "-"
    check(f"BBC Earth's own film: its BBC corner bug refused on shot 3's line (no BBC), never retired (pool 'bad' {fr.get('bad')}, "
          f"the run's bad list {bad}) - shot 12 (the BBC's Planet Earth) cuts it ({(got.get(12) or {}).get('film')})",
          lambda: any("shot 3:" in x and CORNER in x for x in lines) and not fr.get("bad") and bad is None
          and (got.get(12) or {}).get("film") == "sf_Qzxy3GtSzt0")
    # ...a film an EARLIER run retired for that corner bug (its "bad" in pool/subject_films.json): the run's bad list keeps it open for
    # the line that names its broadcaster ("overlay-own", as the search path's own refusal) - shot 12's search takes it
    plan = shark_plan("Great White Shark", {12: {"queries": [q12], "overlays": lt12}})
    P = films_project("td_sfbbc2", plan, [bbc], {})
    st = json.load(open(os.path.join(P, "pool", F.FILMS_FILE), encoding="utf-8"))
    st["films"][0].update(bad=CORNER, bad_by="fetch")
    jw(os.path.join(P, "pool", F.FILMS_FILE), st)
    got, lines = run_shots("td_sfbbc2", [12], {q12: h12}, {"Qzxy3GtSzt0": 0.9121, "5I1QBOoFkZ8": 0.579}, ovl={"Qzxy3GtSzt0": CORNER})
    bad = LASTCX[0].claims.bad("Qzxy3GtSzt0") if LASTCX[0] else "-"
    check(f"...retired by an earlier run for its corner bug: the run's bad list says '{bad}' (its owner's line keeps it) - shot 12's "
          f"search takes it ({(got.get(12) or {}).get('id')}), batch 12's 'overlay' dropped it",
          lambda: bad == "overlay-own" and (got.get(12) or {}).get("id") == "Qzxy3GtSzt0")
    CFG["thumbs"] = None
    # ---- 6c: sharkgw 3, the B1 arm's redo replayed (05_redo/plan.json's shot 3, its searches' real 16 hits; batch 12's first fetch
    # never refused the BBC Earth clips): search 1's 2 tries go to a cut-prone video, search 2's 0.092 waits for search 1's next hit
    qs3 = ["Great White breach Cape fur seal", "Great White Seal Island False Bay", "Great White breaching seal Shark Alley",
           "Great White Shark breaching seal b-roll", "Great White Shark Seal Island breach drone footage",
           "shark breaching ocean stock footage 4k"]
    g1 = [H("s3u8_dajPE4", "Great Whites Hunt Cape Fur Seals | 20 Years of Planet Earth | BBC Earth", "BBC Earth", 207, True),
          H("mmEHH6u8ivs", "Great White Shark attacks Cape Fur Seal Pup", "Great White Shark", 58),
          H("XtSAnt2HnhU", "Drone Spots Shark Hunting Seal | Shark Week", "Discovery", 196, True),
          H("Qzxy3GtSzt0", "Great White Shark Attack and Breach | Planet Earth | BBC Earth", "BBC Earth", 196, True),
          H("_1NnmgIdVXM", "Jaw-dropping moment a great white shark catches a seal", "Daily Mail World", 51, True),
          H("cTrQjja4Q1o", "Great White Shark Vs Fur Seal", "John Downer Productions", 192, True),
          H("0CrRDiD0OuU", "Breaching Great White sharks, Seal Island South Africa", "Apex Shark Expeditions", 105),
          H("rTC7mAdkyvM", "Great White Shark Kills Cape Fur Seal!", "Great White Shark", 72),
          H("4EojXTOtNTA", "Breaching Great White Sharks | Shweekend", "Discovery", 73, True),
          H("s7ozUhhvitg", "Great White Shark vs. Seal | World's Deadliest", "Nat Geo Animals", 165, True),
          H("_Y-zCc9tVAw", "FULL EPISODE: Great White Shark Attack Compilation | 4K Seal Island Documentary", "Nature's Wildlife",
            3671),
          H("RuLUdd9QyOM", "Fur Seals vs. Great White Sharks | Hostile Planet", "National Geographic", 177, True),
          H("NP2lrEh-dvs", "Great White Shark Breach Attacks on Cape Fur Seals | South Africa", "Tide & Tusk", 907),
          H("E9Jzv52Ewp8", "Great White Shark predation and breach Seal 2", "Desertmark69", 31),
          H("vFgyFLbLejE", "Flying Shark: Great White Breaches Off South Africa's Coast", "truly", 163, True),
          H("ovBvGelWHIk", "Great White Shark Mobbed by Gang Of Seals | Planet Earth III | BBC Earth", "BBC Earth", 203, True)]
    g2 = [H("5KqaHHZdKkI", "SEAL ISLAND | Inside the Deadliest Hunting Ground of Great White Sharks | Nature Animal Documentary",
            "Ocean Thesis", 7655),
          H("GJHDjmReMC0", "Great White Shark Legend - Seal Island and Breach clip", "African Shark Eco-Charters", 217),
          H("zcCqYG5ruEc", "No Safe Passage | Air Jaws", "Discovery UK", 469, True),
          H("pUDdoW4ca1g", "\U0001f988 Great White Sharks in False Bay", "TLetter Films", 356),
          H("zCcBPuQ-HK8", "Explore Seal Island, False Bay – A Wildlife Adventure!", "Cape Ocean Adventures ", 98),
          H("_Y-zCc9tVAw", "FULL EPISODE: Great White Shark Attack Compilation | 4K Seal Island Documentary", "Nature's Wildlife",
            3671),
          H("OGX0AcGakfA", "The Great White Sharks of Seal Island VANISHED — Now They're Back \U0001f988",
            "\U0001f33f Echoes of the Wild ", 617),
          H("E9Jzv52Ewp8", "Great White Shark predation and breach Seal 2", "Desertmark69", 31),
          H("W9OosrH10BI", "The first Great White Shark arrive. Seal Island, False bay. South Africa.", "Aaronne Colagrossi", 40),
          H("VEMUznSJMZ0", "Great White Shark: The Seal Island Ambush", "Ambush Atlas", 602),
          H("iVqO76lr4W4", "Great white sharks at Seal Island, False Bay, Cape Town, South Africa.", "Gareth Barkwill", 200),
          H("BV5Td-X0q9A", "A Great White Shark appear. Seal Island, False Bay. South Africa.", "Aaronne Colagrossi", 93),
          H("zoVi9nR7gCw", "Great White Shark vs Seal: Ocean's Deadliest Ambush | Wildlife Documentary", "WildCrafted", 1824),
          H("2SAGNIXiLBE", "Great White Shark Seal Island False Bay South Africa 09/07/2018", "Ronan Felix", 391),
          H("g0LrqOWm9f0", "A Great White Shark swim fast around the cage. Seal Island, in the cage. False Bay. South Africa",
            "Aaronne Colagrossi", 21),
          H("gTmFIXlm27U", "We Were Wrong About Why the Great Whites Left False Bay", "ELSEORBIT", 1250)]
    s3 = {"queries": qs3, "miss": "hard", "tried": 1, "avoid_channels": ["Discovery"],
          "miss_why": {"kinds": ["overlay"], "problem": "channel watermark logo in the corner; shark barely visible, no breach at a "
                                                        "Cape fur seal", "fix": "a Great White breaching to hit a Cape fur seal at "
                                                                               "Seal Island, no logo",
                       "channel": "Discovery", "title": "Drone Spots Shark Hunting Seal | Shark Week"},
          "avoid": ["XtSAnt2HnhU", "mmEHH6u8ivs", "N6huAWy2baw", "fv4t6hxicn8", "AMv33s0EgQc", "4EojXTOtNTA", "DWGtBCLsoKk",
                    "4hF1PqCu7Rs", "nB83-5ZXaTY", "73PW56YHvXs", "yay9cTATgZY"]}
    CORNER_S3 = "another channel's logo / watermark burnt in (corner at 18,20 99x20 of 640 px, strokes 0.21)"

    def gw3(slug, sc):
        plan = shark_plan("Great White", {3: s3})
        plan["avoid_channels"] = ["Discovery", "truly", "SHARK BYTES"]
        P = project(slug, SW, plan)
        open(os.path.join(P, "media", "shot_3.mp4"), "wb").write(b"XtSAnt2HnhU" + b"\0" * 5000)
        jw(os.path.join(P, "sources.json"), {"3": {"platform": "youtube", "id": "XtSAnt2HnhU", "channel": "Discovery",
                                                   "title": "Drone Spots Shark Hunting Seal | Shark Week",
                                                   "url": "https://www.youtube.com/watch?v=XtSAnt2HnhU", "file": "media/shot_3.mp4",
                                                   "from": 73.26, "to": 79.88, "kind": "video", "match": 0.5432,
                                                   "query": "Great White Shark breaching seal footage"}})
        return run_shots(slug, [3], {qs3[0]: g1, qs3[1]: g2}, sc, ovl={"s3u8_dajPE4": CORNER_S3, "Qzxy3GtSzt0": CORNER},
                         redo=[3], cutpat={"cTrQjja4Q1o": {"events": 1, "longest": 3.6, "after": 3.9}},
                         fail={"_1NnmgIdVXM": "ERROR: [youtube] _1NnmgIdVXM: Requested format is not available. Use --list-formats"})
    got, lines = gw3("td_gw3", {"0CrRDiD0OuU": 0.8747, "GJHDjmReMC0": 0.092})
    e3, tr3 = got.get(3) or {}, list(CFG["tries"])
    got, lines2 = gw3("td_gw3b", {"0CrRDiD0OuU": 0.003, "GJHDjmReMC0": 0.092})   # (search 1's waiting hits show nothing better)
    e3b = got.get(3) or {}
    check(f"sharkgw 3, the B1 redo replayed: search 1 ('{qs3[0]}') spends its 2 tries on cTrQjja4Q1o's cuts, search 2's "
          f"'Great White Shark Legend - Seal Island and Breach clip' (0.092) is held while search 1's first 8 wait - its 2nd turn "
          f"takes Apex Shark Expeditions' breach 0CrRDiD0OuU at 0.875 ({e3.get('id')} {e3.get('match')}; tries {tr3}); when those "
          f"show nothing better the held clip is the shot's ({e3b.get('id')} {e3b.get('match')})",
          lambda: e3.get("id") == "0CrRDiD0OuU" and tr3.index("GJHDjmReMC0") < tr3.index("0CrRDiD0OuU")
          and any("is weak for a redo shot" in x for x in lines)
          and e3b.get("id") == "GJHDjmReMC0" and not e3b.get("weak_match") and any("the held clip" in x for x in lines2))
    # ---- 6d / 6e: the namesake rule - the line's own species names (never frozenset keys), and only a name the voice-over GIVES
    plan = shark_plan("Great White Shark")
    project("td_ns", SW, plan)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        cx = F._setup("td_ns")
    by = {s_["id"]: s_ for s_ in cx.plan["shots"]}
    sh14 = by[14]
    lsp14 = F._line_species(cx, sh14)[0]
    nm = {i: F._photo_namesakes(cx, by[i], F._line_places(cx, by[i])) for i in (6, 12, 13, 14, 15, 16)}
    good = ["Nicole, a great white tagged off South Africa", "Great white Nicole crossing to Australia",
            "Nicole (great white) satellite track", "Nicole the Great White"]
    refused = ["File:Nicole (21188972918).jpg", "Nicole Whale Watching Tours, Hermanus"]
    gv = {t: F._namesake_photo(cx, nm[14], lsp14, t) for t in good + refused}
    check(f"shark 14 ('A tagged great white named Nicole', subject 'Great White Shark'): a photo naming Nicole and the line's own "
          f"species passes ({[t for t in good if gv[t]]} refused) - 'File:Nicole (21188972918).jpg' and a 'Nicole Whale' title "
          f"(another species of the video is no exemption) stay refused", lambda: nm[14] == ["Nicole"]
          and not any(gv[t] for t in good) and all(gv[t] for t in refused))
    check(f"the voice-over's other names are no name of the shark - only one it GIVES ('named Nicole'): shots 6 / 12 / 13 / 15 / 16 "
          f"give none ({ {i: nm[i] for i in (6, 12, 13, 15, 16)} })", lambda: not any(nm[i] for i in (6, 12, 13, 15, 16)))
    # the shot loop: shot 13 (an image line - the Jaws poster) and shot 6 (a Gansbaai cage-diving boat) take their Commons photos
    pics = {13: ("File:JAWS (1975) theatrical poster.jpg", "Theatrical release poster for Jaws (1975), directed by Steven Spielberg"),
            6: ("File:Cage diving boat in Gansbaai.jpg", "A cage diving boat in the harbour of Gansbaai")}
    pfile = {13: picture(os.path.join(TMP, "jaws.jpg"), 13), 6: picture(os.path.join(TMP, "boat.jpg"), 6)}

    def wiki(qq, dest, subject=None, line="", refuse=None):      # (Commons answers each line's own photo, as on the day)
        sid_ = 13 if "jaws" in qq.lower() else 6
        title, desc = pics[sid_]
        if refuse is not None and refuse(f"{title} {desc}"):
            return None
        shutil.copy(pfile[sid_], dest)
        return {"title": title, "url": "https://commons.wikimedia.org/wiki/" + title.replace(" ", "_"), "license": "CC BY-SA 4.0"}
    F.wiki_image = wiki
    try:
        plan = shark_plan("Great White", {13: {"queries": ["Jaws 1975 film poster"]},
                                          6: {"queries": ["Gansbaai shark cage diving"]}})
        project("td_ns2", SW, plan)
        got, lines = run_shots("td_ns2", [13, 6], {}, {})
    finally:
        F.wiki_image = lambda q, dest, subject=None, line="", refuse=None: None
    check(f"sharkgw 13 / 6 (image lines): the Jaws poster ({(got.get(13) or {}).get('title')}) and the Gansbaai cage-diving boat "
          f"({(got.get(6) or {}).get('title')}) are taken - batch 12 refused both as 'a namesake ... of its shark'",
          lambda: (got.get(13) or {}).get("title") == pics[13][0] and (got.get(6) or {}).get("title") == pics[6][0]
          and not any("namesake" in str(r.get("reason")) for r in rows("td_ns2")))
    # ---- 6f: sharkgw's plan (subject 'Great White' - common words only, no subject_full): no subject-film search at all
    project("td_gwoff", SW, shark_plan("Great White"))
    CFG["searched"].clear()
    said = []
    try:
        F.subject_films("td_gwoff", say=said.append)
    except Exception as e:                                       # noqa: BLE001
        said.append(f"error {e}")
    check(f"sharkgw's plan (subject 'Great White', no subject_full): 'subject films: off' and no search ({CFG['searched']}; "
          f"{[x[:90] for x in said]}) - batch 12 searched 4 times for films _choose_films can never take",
          lambda: not CFG["searched"] and any(x.startswith("[fetch] subject films: off") for x in said))
    # ---- 6g: abilene 3, the B1 redo's real pool under batch 12's rules: the SD film on disk, CLS3GLrI6xE not retired (one take
    # banned) but on shot 3's avoid list - shot 3 has 1 usable film: the refill fires (BCAI's 'stargate project Abilene tx')
    shots = [{"id": 1, "start": 0.0, "kind": "video", "must_show": "Stargate Abilene data center construction aerial",
              "queries": ["Stargate Abilene aerial"]},
             {"id": 3, "start": at(AW, "OpenAI, Oracle and"), "kind": "video", "must_show": "Stargate Abilene data center site",
              "queries": ["Stargate Abilene site"], "miss": "hard", "avoid": ["CLS3GLrI6xE"],
              "miss_why": {"problem": "captions over the site", "kinds": ["overlay"]}},
             {"id": 4, "start": at(AW, "The developer, Crusoe,"), "kind": "video", "must_show": "Crusoe building the campus",
              "queries": ["Crusoe Abilene"]}]
    ab = [("-Lq8vl1xf8s", 'Visiting "Stargate," the Data Center in Abilene', "City of Granbury", 454, None),
          ("oyRJfRhVE1U", "Political leaders and investors tour Abilene's Stargate Project", "KTXS News", 167, None),
          ("CLS3GLrI6xE", "Stargate project Abilene, texas", "Big Country Aerial Imagery", 569, None),
          ("t20TdGue_OQ", "Shackelford County selected for new Stargate AI data center, possible expansion for Abilene",
           "BigCountryHomepage", 62, None),
          ("ihnqxynwtYk", "OpenAI Academy Abilene: Teaching AI literacy in the home of the first Stargate data center", "OpenAI", 99,
           None)]
    spare = [{"id": "k0IDT38ePD8", "name": "sf_k0IDT38ePD8", "title": "stargate project Abilene tx", "channel": "BCAI",
              "duration": 113, "rank": 2, "why": "its title names the whole subject (stargate + abilene)"}]
    plan = {"subject": "Stargate Abilene", "any_license": True, "commentary": False, "photo_every": 0, "shots": shots}
    P = films_project("td_ab3", plan, ab, {}, words=AW, spare=spare)
    pool = os.path.join(P, "pool")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x996633:size=640x360:rate=30", "-t", "2", "-c:v",
                    "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", os.path.join(pool, "sf_-Lq8vl1xf8s.mp4")], check=True)
    os.remove(os.path.join(pool, "sf_t20TdGue_OQ.mp4"))          # (B1: retired, never kept on disk - either way it counts for none)
    st = json.load(open(os.path.join(pool, F.FILMS_FILE), encoding="utf-8"))
    for f in st["films"]:
        if f["id"] in ("oyRJfRhVE1U", "t20TdGue_OQ"):
            f.update(bad="2 takes refused (2 caption) - the last: burnt-in captions / text bar (5 of 5 frames)", bad_by="fetch")
        if f["id"] == "CLS3GLrI6xE":
            f.update(refused={"caption": 2}, refused_takes=[[387.7, 568.4]], bad_takes=[[387.7, 568.4]])
    st["tries"] = 2
    jw(os.path.join(pool, F.FILMS_FILE), st)
    dl = []

    def download(slug, specs, height=1080, audio=False):
        for spec in specs:
            vid, name = spec.split(":", 1)
            dl.append(vid)
            shutil.copy(FILM["src"], os.path.join("projects", slug, "pool", name + ".mp4"))
            TAKES[name] = [dict(t, film=name) for t in TAKES["sf_ihnqxynwtYk"]]
    RU.download = download
    said = []
    try:
        F.subject_films("td_ab3", say=said.append)
    except Exception as e:                                       # noqa: BLE001
        said.append(f"error {e}")
    check(f"abilene 3 (the B1 redo's pool: the 640x360 film on disk, CLS3GLrI6xE kept but avoided on shot 3): 1 usable film for shot "
          f"3 - the next ranked film is downloaded ({dl}; {[x[:110] for x in said if 'usable' in x]})",
          lambda: dl == ["k0IDT38ePD8"] and any("1 usable film(s) left for shot 3" in x for x in said))
    # ---- 6h: the review's "another species" verdicts are one line's: two HARD ones on two takes of the Nat Geo film (the tiger and
    # the hammerhead lines) ban those takes there, and never retire the film that won shark 5
    P = films_project("td_rv", shark_plan("Great White Shark"), A_FILMS[2:3], {"3DkEePjRP04": NATGEO_TAKES})
    ng = A_FILMS[2]
    pl = json.load(open(os.path.join(P, "plan.json"), encoding="utf-8"))
    for sid_, take, prob in ((8, [65.5, 71.5], "another species: a great white, not a tiger shark with a striped back"),
                             (9, [8.51, 20.19], "a different species (a great white), not a scalloped hammerhead school")):
        s_ = next(x for x in pl["shots"] if x["id"] == sid_)
        s_["miss"] = "hard"
        e_ = {"platform": "youtube", "id": ng[0], "title": ng[1], "channel": ng[2], "kind": "video", "film": "sf_" + ng[0],
              "take": take, "from": take[0] + 1, "to": take[0] + 7, "file": f"media/shot_{sid_}.mp4"}
        R._verdict(pl, s_, {"problem": prob, "fix": "the line's own species"}, e_, P)
    fr = json.load(open(os.path.join(P, "pool", F.FILMS_FILE), encoding="utf-8"))["films"][0]
    by = {x["id"]: x for x in pl["shots"]}
    check(f"two HARD 'another species' verdicts on two takes of 'Orca Grandmother Defeats Great White Shark' (the tiger and the "
          f"hammerhead lines): each take banned on its line ({(by[8].get('miss_why') or {}).get('take')}, "
          f"{(by[9].get('miss_why') or {}).get('take')}), the film never retired ({fr.get('bad')}; refused {fr.get('refused')})",
          lambda: (by[8].get("miss_why") or {}).get("take") == [65.5, 71.5] and (by[9].get("miss_why") or {}).get("take") == [8.51, 20.19]
          and not fr.get("bad") and not fr.get("refused"))


# ============================================================================================ 7. the re-test (2026-11-14) - batch 14
MO_MIN = F.MO.MIN_TOTAL                                          # (the real storyboard threshold: the shot-loop fakes switch it off)
# the sharkgw B2 arm, shot 9's first search (research/qa/footage_r3/zz-r3-sharkgw-B2/01_fetch/searches.json, 16 hits, in order)
GW9_HITS = [H("cltd3lO-G4Q", "Galapagos Sky Liveaboard: Hammerhead Sharks & Darwin Island | DEMA Show 2026 | Marketing Minutes",
              "Scuba Diving Industry Magazine Podcasts ", 288),
            H("mwUSSUa-dJA", "Diving Into a School of Hammerhead Sharks", "Adventures with Duncan", 257),
            H("ZZBLTypkGuY", "Scalloped Hammerhead Sharks (Marchena Island)", "Deep Marine Scenes Footage", 46),
            H("N6huAWy2baw", "I've Never Seen This Many Sharks While Diving! Galapagos of my life! | 4K #Galapagos #SharkDiving",
              "egoceanic", 339),
            H("6aDa_MDmAt0", "\U0001f988 Galapagos shark (Carcharhinus galapagensis) at Lord Howe Island", "MrChopsta", 36),
            H("f7NlO7hEdgE", "Snorkeling with Scalloped Hammerhead Sharks at Kicker Rock", "Jordan Alexander Hartley", 9),
            H("d_o7I4zpM04", "Snorkeling with Scalloped Hammerhead Sharks and Galapagos Sharks at Kicker Rock", "Jordan Alexander Hartley",
              40),
            H("llXRJjY_PjY", "Scuba Diving With WHALE SHARKS In The Galapagos", "Adventures with Duncan", 312),
            H("R1Ou3KEBPu8", "Hammerhead Shark Turnaround", "Diego Villacis", 25),
            H("dqridZYrp40", "Hammerheads and Galapagos sharks", "Elqueno Quiere", 117),
            H("24lZfandMmQ", "Marc Shargel's Galapagos 2016", "Living Sea Images", 321),
            H("PxWVesoim0g", "first upload of a series of galapagos underwater encounters", "Eduardo A. Mahauad", 34),
            H("cN7zNqN0aFc", "Socorro hammerhead", "Richard Fuchs", 55),
            H("ub560Af4JaQ", "Scuba Diving with a GIANT Whale Shark in the Galapagos Islands", "FlipFlopsAbroad.com", 83),
            H("NntvQ8-uTkU", "Hammerheads", "Steve Winkworth", 87),
            H("6oqjElLx7gE", "Hammerhead Shark", "BurlesonISD LearnTech", 183)]
# the sharkgw B2 arm's first fetch of shot 14 ('Nicole tagged Great White Shark', 01_fetch/searches.json) - aGot6oj7kQU (rank 3)
# won the shot in the A2 arm at 0.958. The reviewer's searches never ran in B2: these hits stand in for their first one
NICOLE_HITS = [H("HsMdUOKhl_4", "Fastest EVER: White Shark's 12,000-Mile Ocean Trek!", "SHARK BYTES", 984, True),
               H("_xHJhqQL7Tg", "Nicole's Migration Across The World (Great White Shark, 2003-04)", "Antimatter31", None),
               H("aGot6oj7kQU", "This Great White Swam From South Africa to Australia in 99 Days", "WildEmmett", 1229),
               H("0B9hmgR7jlY", "Tagging the Great White | National Geographic", "National Geographic", 297, True),
               H("v0Iom_DPJZo", "World's Biggest Great White Full Episode | Nat Geo Kids", "Nat Geo Kids", 2552, True),
               H("zdF8Tg6fw8o", "Great White Shark Caught, Tagged, Released For Science", "Live Science", 235),
               H("evotxXf5ePg", "Expedition Update #7 - Tagging White Shark Katharine", "OCEARCH", 360),
               H("O6U33gIIlUE", "W5: Tracking Atlantic Canada's great white sharks", "Official W5", 1336, True),
               H("duSPHGiPhwk", "Ocean Ramsey Shares Exclusive Video Of Swimming With Massive Great White Shark | TODAY", "TODAY", 217,
                 True),
               H("0fBLXJrfTcg", 'Massive, 50-year-old great white shark nicknamed "Queen of the Ocean"', "CBS Mornings", 377, True),
               H("PfIcT1mziFM", "Marine Biologists Solved the Mystery of the Vanished Great White — The Predator Is Terrifying",
                 "Galaxy Vault", 1298),
               H("7jVX49BKgP8", "This Shark Bites off Nicole Moore’s Arm While She Keeps Fighting", "FIERCE", 534),
               H("ZeGfVXKiCqg", "Six Tagged Great Whites Off Gansbaai Flee in the Same Week — Not One Returned for Two Years",
                 "The Deep Record ", 3146),
               H("K-JgapGeijc", '3,541LBS GREAT WHITE SHARK "NUKUMI"', "OCEARCH", 157),
               H("JM1-CfmSxTw", "Terrifying Great White Shark Gets Tagged As It Hunts | Shallow Water Invasion", "Discovery UK", 470,
                 True)]
# the Ediacaran sample (projects/zz-r3-ediacaran-B2/words.json) and its B2 redo of shot 11 (05_redo: plan.json, searches.json)
EDI = ("More than 550 million years ago, in the Ediacaran period, the first large animals appeared. The period is named after the "
       "Ediacara Hills in South Australia, where their fossils were found in 1946. It began as the ice of Snowball Earth melted "
       "away. Dickinsonia, a flat oval creature, grew to more than a metre across. In 2018, scientists found traces of cholesterol "
       "in its fossils, proof that it was an animal. Charnia looked like a fern, anchored to the sea floor by a small disc. At "
       "Mistaken Point in Newfoundland, thousands of these fronds are preserved under volcanic ash. Kimberella may have crawled "
       "slowly over microbial mats, grazing as it went. The cliffs of the White Sea in Russia hold some of the best preserved "
       "fossils of all. These creatures had no shells, no eyes and no legs. Then, about 539 million years ago, the Cambrian "
       "explosion replaced them. Their fossils are still found today in Namibia, Australia and Canada.")
EW = W(EDI)
CAMB = [H("Dy_F0wegvCM", "The Trilobites - Bringing Fossils to Life", "Paleozoic", 346),
        H("qNtQwUO9ff8", "What caused the Cambrian explosion?", "The Economist", 657, True),
        H("Aji2VnQFUCs", "The Trouble With Trilobites", "PBS Eons", 415, True),
        H("cNeHTOpf1T4", "Extraordinary soft-bodied fossils highlight the Cambrian explosion",
          "Museum of Natural History, University of Oxford", 4511),
        H("L5L2zBxPagQ", "Cambrian Explosion Explained: The Fossil Evidence That Rewrote Evolution", "Primal Data", 81),
        H("9hvqYobOM-w", "Exploring the Cambrian Explosion: The Rise of Ancient Trilobites", "ThinLe Discovery", 531),
        H("5IvKLNZCpPY", "We've Been Collecting This Fossil for 15,000 Years", "SciShow", 424, True),
        H("RDQa0okkpf0", "From the Cambrian Explosion to the Great Dying", "PBS Eons", 718, True),
        H("sT_UDZmpS4U", "Cambrian Fossils", "COSI", 61),
        H("FJv1eGwgFnw", "Cambrian Explosion | That's a Fact", "Institute for Creation Research (ICR)", 96, True),
        H("Fsvdd5ks6c0", "The Most Successful Animals You've Never Seen (Spoiler: It's Trilobites)", "American Museum of Natural History",
          354, True),
        H("XeyoAoHgpfc", "V25 Cambrian Explosion", "Richard Norris", 460),
        H("tOYI0c8zSPg", "I Found a 500 Million Year Old Fossil!", "Brave Wilderness", 329, True),
        H("01guCa-lME8", "Fossil Hunting for Trilobites in Cambrian rock of Cranbrook British Columbia", "Brennan The Paleo Dude", 284),
        H("cqGo77afgLw", "The Cambrian Explosion: evidence and uncertainty over palaeontology's greatest mystery", "Life Through Time",
          3462),
        H("fFr1U7TSDkQ", "The Cambrian Explosion: Evolution’s Other “Big Bang” Problem | Creation Connection Ep. 6",
          "Institute for Creation Research (ICR)", 729, True)]
BURG = [H("p9GUv6IltjQ", "In search of 500-million-year-old fossils of marine life", "CBC British Columbia", 386, True),
        H("_I-YTSsB7ZA", "Creatures of the Burgess Shale", "UTD GEOSCIENCE STUDIO", 218),
        H("4SEP2-RSXVU", "Des Collins, Paleontologist  - The Burgess Shale", "Shape of Life", 372),
        H("f2fBp0qxrl4", "Explore the Burgess Shale with a Paleontologist | Parks Canada", "Parks Canada", 199, True),
        H("UjP_A9_8sZU", "Weird Creatures at the Burgess Shale", "John Adolfi", 85),
        H("GNYZ_fAtEtE", "Burgess Shale Secrets \U0001f41a | Soft-Bodied Creatures Frozen in Time from the Cambrian World",
          "Ocean Before Us \U0001f30a", 496),
        H("SEG0PusKy3Y", "Just how complex were the animals found in the Burgess Shale?", "John Ankerberg Show", 230),
        H("hmFSnzpRp5k", "Burgess Shale: A 500-Million-Year-Old Window Into the Cambrian World", "Real History Stories", 102),
        H("KYrMxdTrQHw", "Mighty Burgess Shale fossil site discovered in Kootenay National Park", "Royal Ontario Museum", 256),
        H("9hiF2tbFlKk", "What makes the Burgess fossils so important?", "John Ankerberg Show", 274),
        H("w_VZKeWKcYw", "Burgess Shale Biota: Life in Middle Cambrian Seas", "ARCHEA: Fossil Huntress Musings in Natural History", 898),
        H("vqeGlBQfFNw", "\U0001f1e8\U0001f1e6 BURGESS SHALES: The Explosion of Forms (Life 508 Million years ago)", "Anthöny Pain",
          4963),
        H("9mRSOetcBIY", "Fossil Huntress Podcast: The Burgess Shale – A Window into Deep Time EP #111",
          "ARCHEA: Fossil Huntress Musings in Natural History", 499),
        H("wwOCWBuur6w", "The Burgess Shale fossils - READING MARATHON 8 | Day 19", "NAME", 1291),
        H("sML_a6nz0-Q", "Why did the Burgess Shale fossils pose a problem for Darwin’s evolutionary theory", "John Ankerberg Show",
          261),
        H("KAi7YAFo1QU", "Where else have scientists found fossils contemporaneous to the Burgess Shale finds?", "John Ankerberg Show",
          164)]
# B2's rejected.jsonl row 55 (the first fetch, 10:43:05): RDQa0okkpf0's window at 185.5 s refused for a cut - its sure cut at
# 195.153 s, the raw scan's longest clean run 4.94 s of 10.19 s (rows before batch 14 keep no "ev" / "after")
RDQA_ROW = {"s": 185.5, "d": 7.19, "v": "cut", "bad": [195.153], "long": 4.94, "have": 10.19}
RDQA_CUT = {"events": 1, "longest": 4.94, "after": 9.653, "have": 10.19}    # (the same window refused live: its scan, as _cut_pattern)


def part7():
    print("7. the re-test (2026-11-14): the 3 losses traced to round-3 rules - sharkgw 9, sharkgw 14, ediacaran 11 (batch 14)")
    part7a()
    part7b()
    part7c()
    part7d()


def part7a():
    print("7a. sharkgw 9: 'Galapagos' of 'Hammerheads and Galapagos sharks' is the line's own place, not the Galapagos shark")
    qg = "Galapagos Islands hammerhead sharks"
    q9 = ["scalloped hammerhead school Galapagos footage", qg, "hammerhead sharks underwater b-roll"]   # (B2's plan.json, shot 9)
    lt9 = [{"type": "lower_third", "at": 1.0, "at_word": "Galapagos", "kicker": "Galapagos Islands", "text": "Scalloped hammerhead schools",
            "dur": 3.5}]
    project("td_b14_gw9", SW, shark_plan("Great White", {9: {"queries": q9, "overlays": lt9}}))
    with contextlib.redirect_stdout(io.StringIO()):
        cx = F._setup("td_b14_gw9")
    sh9 = next(s for s in cx.plan["shots"] if s["id"] == 9)
    lsp, lt = F._line_species(cx, sh9)
    own = F._line_places(cx, sh9, setting=False)
    sr = lambda t, pl: SP.species_reason(t, cx.sp_head, lsp, cx.vspecies, lt, pl)
    both = ["Hammerheads and Galapagos sharks", "Snorkeling with Scalloped Hammerhead Sharks and Galapagos Sharks at Kicker Rock"]
    # (every other 'another species' refusal of both test days' shark arms - B1 and B2 rejected.jsonl - that names a place word:
    # re-judged offline, all 39 others unchanged; these are the ones on the Galapagos line)
    stay = ["\U0001f988 Galapagos shark (Carcharhinus galapagensis) at Lord Howe Island",
            "Scuba Diving with a GIANT Whale Shark in the Galapagos Islands",
            "Diving with galapagos sharks off the north shore of Oahu island in Hawaii",
            "Hammerheads and Whale Sharks! | Darwin & Wolf, Galapagos Islands | Scuba Diving",
            "Scuba Diving with HUGE Hammerhead Schools and Whale Sharks at Wolf Island, Galapagos - 4K",
            "My Galápagos Liveaboard Experience: Hammerheads & Giant Whale Sharks"]
    check(f"subjectpool.species_reason on 'Around the Galapagos Islands, scalloped hammerheads gather' (its own places: {own}): a "
          f"title that names the line's hammerhead AND 'Galapagos sharks' names the sharks of its place - {both} pass; with no "
          f"places (batch 5's rule) both are refused as 'another species: galapagos shark'",
          lambda: own == ["Galapagos Islands"] and all(sr(t, own) is None for t in both)
          and all(str(sr(t, ())).startswith("another species: 'galapagos shark'") for t in both))
    check("...still refused there: the Galapagos shark at Lord Howe Island (no hammerhead in its title), the whale sharks of the "
          "Galapagos (a whale is no place), Oahu's galapagos sharks", lambda: all(str(sr(t, own)).startswith("another species")
                                                                             for t in stay))
    lsw = {frozenset({"white"}): ("great", "white")}
    check("...and on a line naming no place, or another one: 'Hammerheads and Galapagos sharks' on a hammerhead line at Cocos Island, "
          "'Great White and Tiger Shark Together' on a great-white line off South Africa (tiger is no place)",
          lambda: str(SP.species_reason("Hammerheads and Galapagos sharks", "shark", lsp, cx.vspecies, "hammerheads at Cocos Island",
                                        ["Cocos Island"])).startswith("another species")
          and str(SP.species_reason("Great White and Tiger Shark Together", "shark", lsw, cx.vspecies, "a great white off South Africa",
                                    ["South Africa"])).startswith("another species: 'tiger shark'"))
    # the shot loop, on B2's 16 hits: B2's own scores (mwUSSUa 0.001, ZZBL 0.004, R1Ou 0.001), the A2 arm's (d_o7 0.000, dqrid
    # 0.9087 @ 44 s, 6aDa 0.009), N6hu's captions (both arms)
    sc = {"mwUSSUa-dJA": 0.001, "ZZBLTypkGuY": 0.004, "R1Ou3KEBPu8": 0.001, "d_o7I4zpM04": 0.0, "dqridZYrp40": 0.9087,
          "6aDa_MDmAt0": 0.009}
    got, lines = run_shots("td_b14_gw9", [9], {qg: GW9_HITS}, sc, ovl={"N6huAWy2baw": "burnt-in captions / text bar (3 of 5 frames)"})
    e9, tr = got.get(9) or {}, list(CFG["tries"])
    rs = {r["source"]: r["reason"] for r in rows("td_b14_gw9") if str(r.get("reason")).startswith("another species")}
    print(f"       (replay: tries {tr}; refused as another species: {sorted(rs)})")
    check(f"sharkgw 9, B2's search replayed: N6hu (captions), then d_o7 'Snorkeling with Scalloped Hammerhead Sharks and Galapagos "
          f"Sharks' (0.000), then dqridZYrp40 'Hammerheads and Galapagos sharks' - taken at 0.909 ({e9.get('id')}, {e9.get('match')}; "
          f"tries {tr}) - B2 refused both before any download and ended on LOW_STOP, then a shoreline in the redo",
          lambda: e9.get("id") == "dqridZYrp40" and tr == ["N6huAWy2baw", "d_o7I4zpM04", "dqridZYrp40"]
          and "Hammerheads and Galapagos sharks" not in rs and any("Lord Howe Island" in k for k in rs)
          and "Scuba Diving with a GIANT Whale Shark in the Galapagos Islands" in rs)


def part7b():
    print("7b. sharkgw 14: a hard miss's redo of an every-Nth video shot searches first - the subject pool / photo after")
    qs = ["Nicole Great White migration Australia", "Great White Nicole tagged South Africa", "Nicole white shark 12,000 mile",
          "Nicole tagged Great White Shark b-roll", "Great White Shark tagging research drone footage",
          "shark swimming open ocean stock footage 4k"]
    s14 = {"queries": qs, "tried": 1, "miss": "hard",                  # (B2's 05_redo/plan.json, shot 14)
           "overlays": [{"type": "lower_third", "at": 1.0, "at_word": "Nicole", "kicker": "Tagged Shark",
                         "text": "Nicole: South Africa to Australia", "dur": 3.5}],
           "miss_why": {"kinds": ["overlay"], "problem": "White Shark Trust logo watermark burnt in top corner, no Nicole tracking shown",
                        "fix": "Great White named Nicole tagged, South Africa to Australia migration", "channel": "SHARK BYTES",
                        "title": "Fastest EVER: White Shark's 12,000-Mile Ocean Trek!"},
           "avoid_channels": ["SHARK BYTES"], "avoid": ["HsMdUOKhl_4", "N6huAWy2baw", "AMv33s0EgQc", "KNAQjoEagNQ", "NuoIRdF17x8"]}
    still = picture(os.path.join(TMP, "p14.jpg"), 14)
    pool = [{"file": "p14.jpg", "title": "File:Great White Shark (Carcharodon carcharias) (32872284396).jpg",
             "desc": "The Shallows, Gansbaai, Western Cape, SOUTH AFRICA",
             "url": "https://commons.wikimedia.org/wiki/File:Great_White_Shark_(Carcharodon_carcharias)_(32872284396).jpg"}]

    def redo_project(slug, over=None):
        plan = shark_plan("Great White", {14: over or s14})
        plan["avoid_channels"] = ["Discovery", "truly", "SHARK BYTES"]
        P = project(slug, SW, plan)
        if over is None:                                         # (the redo: B2's old clip, sources_before_redo.json)
            open(os.path.join(P, "media", "shot_14.mp4"), "wb").write(b"HsMdUOKhl_4" + b"\0" * 5000)
            jw(os.path.join(P, "sources.json"), {"14": {"platform": "youtube", "id": "HsMdUOKhl_4", "channel": "SHARK BYTES",
                                                        "title": "Fastest EVER: White Shark's 12,000-Mile Ocean Trek!",
                                                        "url": "https://www.youtube.com/watch?v=HsMdUOKhl_4", "file": "media/shot_14.mp4",
                                                        "from": 265.1, "to": 272.56, "kind": "video",
                                                        "query": "Nicole tagged Great White Shark", "match": 0.8642}})
        os.makedirs(os.path.join(P, "pool_photos"), exist_ok=True)
        shutil.copy(still, os.path.join(P, "pool_photos", "p14.jpg"))
    redo_project("td_b14_gw14")
    got, lines = run_shots("td_b14_gw14", [14], {qs[0]: NICOLE_HITS}, {"aGot6oj7kQU": 0.958}, redo=[14],
                           pool=(pool, {"p14.jpg": 0.048}))
    e, srch, tr = got.get(14) or {}, list(CFG["searched"]), list(CFG["tries"])
    print(f"       (replay: searches {srch[:3]}; tries {tr})")
    check(f"sharkgw 14, B2's hard redo: the reviewer's searches run first ({srch[:1]}) - on the first fetch's hits for the shot "
          f"(standing in: B2 never ran them) WildEmmett's 'This Great White Swam From South Africa to Australia in 99 Days', the A2 "
          f"arm's 0.958 winner, is taken ({e.get('id')}) - never the subject pool's 0.048 still before a single search "
          f"({e.get('pool') or 'no pool photo'})", lambda: srch[:1] == [qs[0]] and e.get("id") == "aGot6oj7kQU" and not e.get("pool")
          and any("its searches first" in x for x in lines))
    redo_project("td_b14_gw14b")
    got, lines = run_shots("td_b14_gw14b", [14], {}, {}, redo=[14], pool=(pool, {"p14.jpg": 0.048}))
    e, srch = got.get(14) or {}, list(CFG["searched"])
    check(f"...when its searches find nothing, the shot still ends on the subject pool's still (0.048 >= POOL_MIN {F.POOL_MIN}: "
          f"{e.get('pool')}) after all {len([q for q in qs if q in srch])} of its searches ran - never worse than B2's end",
          lambda: e.get("pool") == "p14.jpg" and all(q in srch for q in qs[:3]))
    # the first fetch (no redo): the every-Nth subject photo still comes first, no YouTube request (main's rule, unchanged)
    q1 = ["Nicole tagged Great White Shark", "Great White Shark tagging research footage", "shark swimming open ocean b-roll"]
    redo_project("td_b14_gw14c", {"queries": q1})
    pic = picture(os.path.join(TMP, "gw14c.jpg"), 141)
    PH[:] = [(F.pic_hash(pic), 0.6)]
    F.wiki_image = lambda qq, dest, subject=None, line="", refuse=None: (shutil.copy(pic, dest), {
        "title": "File:Great White Shark (14730796397).jpg", "url": "https://commons.wikimedia.org/wiki/File:Great_White_Shark_(14730796397).jpg",
        "license": "CC BY 2.0"})[1]
    try:
        got, lines = run_shots("td_b14_gw14c", [14], {q1[0]: NICOLE_HITS}, {"aGot6oj7kQU": 0.958})
    finally:
        F.wiki_image = lambda q, dest, subject=None, line="", refuse=None: None
        PH.clear()
    e = got.get(14) or {}
    check(f"...the first fetch of the same shot keeps main's every-Nth subject photo first: no search ({CFG['searched']}), the photo "
          f"({e.get('title')})", lambda: not CFG["searched"] and e.get("title") == "File:Great White Shark (14730796397).jpg")


def part7c():
    print("7c. ediacaran 11: a remembered cut window takes the live refusal's next step (_cut_next) - the memory saves the download")
    t11 = at(EW, "Then, about 539")
    s11 = {"id": 11, "start": t11, "kind": "video", "must_show": "Cambrian explosion of new animal life",   # (B2's 05_redo/plan.json)
           "queries": ["Cambrian explosion trilobite fossils", "Burgess Shale Cambrian fossils", "Anomalocaris Cambrian explosion",
                       "Cambrian explosion trilobite fossils drone footage", "Burgess Shale Cambrian fossils stock footage 4k",
                       "Cambrian explosion Ediacaran biota footage no copyright"],
           "overlays": [{"type": "stat", "at": 1.0, "at_word": "539", "value": 539, "unit": "M", "label": "years ago", "dur": 3.2}],
           "tried": 2, "miss": "hard",
           "avoid": ["FJv1eGwgFnw", "jE_wDeHvAV4", "BMJJoAtvHiY", "IYBbR8n753o", "f53ZtCkuDyw", "MHE3jIXcENQ", "o4Ja61bQNNw",
                     "hmFSnzpRp5k", "ZQKzQgGKLIk", "aUXVnJp2BHg", "rTEyaMY5dFc", "fS6jFZavX-Q", "xxfuYGpQabA", "szlQKOuAqLA",
                     "9hvqYobOM-w", "GNYZ_fAtEtE"],
           "miss_why": {"kinds": ["overlay"], "problem": "Dinosaur-like skeleton exhibit with burnt-in subtitles; nothing about the "
                                                         "Cambrian explosion",
                        "fix": "Cambrian explosion: Burgess Shale or Chengjiang trilobites, Anomalocaris, Hallucigenia fossils or "
                               "animation, no text", "channel": "Real History Stories",
                        "title": "Burgess Shale: A 500-Million-Year-Old Window Into the Cambrian World"},
           "avoid_channels": ["Skulls of Scola", "Real History Stories"]}
    shots = [{"id": 10, "start": at(EW, "These creatures had"), "kind": "video", "must_show": "Soft-bodied Ediacaran creatures, no shells "
              "or eyes", "queries": ["Ediacaran biota soft-bodied animals"]}, s11,
             {"id": 12, "start": round(t11 + 5.69, 2), "kind": "video",                # (shot 11 is 5.69 s: its take 7.19 s, as the day)
              "must_show": "Ediacaran fossil sites in Namibia, Australia, Canada", "queries": ["Ediacaran biota Namibia fossils"]}]
    plan = {"subject": "Ediacaran biota", "any_license": True, "commentary": False, "topic": True, "shots": shots,
            "avoid_channels": ["Skulls of Scola", "World Wonders", "Department for Environment and Water", "Real History Stories"]}
    ver = f"{F.SEEN_V}/{G.EMB_VER}"

    def ed_project(slug, memory):
        P = project(slug, EW, json.loads(json.dumps(plan)))
        open(os.path.join(P, "media", "shot_11.mp4"), "wb").write(b"hmFSnzpRp5k" + b"\0" * 5000)
        jw(os.path.join(P, "sources.json"), {"11": {"platform": "youtube", "id": "hmFSnzpRp5k", "channel": "Real History Stories",
                                                    "title": "Burgess Shale: A 500-Million-Year-Old Window Into the Cambrian World",
                                                    "url": "https://www.youtube.com/watch?v=hmFSnzpRp5k", "file": "media/shot_11.mp4",
                                                    "from": 39.30, "to": 46.49, "kind": "video", "query": "Burgess Shale Cambrian fossils",
                                                    "match": 0.5571}})
        if memory:                                               # (B2's rejected.jsonl row 55, read back by the redo: "an earlier run")
            open(os.path.join(P, "rejected.jsonl"), "w", encoding="utf-8").write(json.dumps(
                {"t": "10:43:05", "shot": "11", "source": "RDQa0okkpf0@186", "reason": "source cut / black flash inside",
                 "window": dict(RDQA_ROW, ver=ver)}) + "\n")
    saved = (F.MO.MIN_TOTAL, F.MO.scan, F.MO.tiles, F.yt_download)
    dl, cutat = [], {}
    base = F.yt_download

    def ydl(vid, dest, start, dur, total=0, tell=None):          # (a download's key for the fakes: "<id>@<start>")
        dl.append(f"{vid}@{start:.2f}")
        try:
            if (vid, round(start, 1)) in cutat:                  # (the window refused live, its raw scan as the test day's)
                CFG["tries"].append(vid)
                raise F.Refused("cut", 0.0, dict(cutat[(vid, round(start, 1))]))
            return base(vid, dest, start, dur, total, tell)
        finally:
            CFG["tries"][-1] = f"{vid}@{start:.2f}"
    # the storyboard (B2 05_redo.log:105): RDQa0okkpf0's moments 186 s, 344 s, 141 s (top 0.756) - 185.5 s / 343.7 s as the rows
    F.MO.MIN_TOTAL = MO_MIN
    F.MO.scan = lambda info, texts, dur, total, taken, get=None, score=None: (
        ([185.5, 343.7, 141.0], 0.756) if (info or {}).get("id") == "RDQa0okkpf0" else ([], None))
    F.MO.tiles = lambda info, total, get=None: None
    F.yt_download = ydl
    # the scores: 343.7 s - B2's own (0.6424, the later-era fish); 195.25 s - never downloaded by B2: the first test day's main arm
    # took it there after the same cut (zz-r3-ediacaran-Ar 05_redo.log:136-138, a picture miss at 0.004)
    sc = {"RDQa0okkpf0@343.70": 0.6424, "RDQa0okkpf0@195.25": 0.004}
    hits = {"Cambrian explosion trilobite fossils": CAMB, "Burgess Shale Cambrian fossils": BURG}
    try:
        ed_project("td_b14_ed11", True)
        got, lines = run_shots("td_b14_ed11", [11], hits, sc, redo=[11])
        e, mem = got.get(11) or {}, list(dl)
        dl.clear()
        ed_project("td_b14_ed11l", False)
        cutat[("RDQa0okkpf0", 185.5)] = RDQA_CUT
        got2, lines2 = run_shots("td_b14_ed11l", [11], hits, sc, redo=[11])
        live = list(dl)
    finally:
        F.MO.MIN_TOTAL, F.MO.scan, F.MO.tiles, F.yt_download = saved
    rq = lambda xs: [x for x in xs if x.startswith("RDQa0okkpf0@")]
    print(f"       (replay, the memory: downloads {mem}; the shot's clip {e.get('id')} @ {e.get('from')})")
    print(f"       (the same redo with the window refused live: downloads {live})")
    check(f"ediacaran 11, B2's redo replayed: RDQa0okkpf0 @ 185.5 s is skipped from the memory (no download) and the next try is "
          f"the take right after its cut, 195 s ({rq(mem)[:1]}) - its picture miss leaves the video, the 344 s armoured fish B2 "
          f"took at 0.642 is never downloaded (here, with no pool photo, the shot ends on {e.get('id')} @ {e.get('from')} "
          f"{'- its closest clip, flagged' if e.get('weak_match') else ''})",
          lambda: rq(mem)[:1] == ["RDQa0okkpf0@195.25"] and "RDQa0okkpf0@185.50" not in mem and "RDQa0okkpf0@343.70" not in mem
          and any("skipped, no download" in x and "the take that starts right after its cut at 195s" in x for x in lines))
    check(f"...the memory only saves the download: the same redo with that window downloaded and refused live tries RDQa0okkpf0 at "
          f"{rq(live)} - the memory's {rq(mem)} plus the refused window, nothing else", lambda: rq(live) == ["RDQa0okkpf0@185.50"] + rq(mem))
    # the rule on its own (Claims + _seen_skip + _cut_next): every remembered verdict, as its live refusal goes on
    cl = F.Claims({}, {})
    rec = lambda s, d, v, bad=(), **k: F._seen_rec(s, d, v, list(bad), old=True, **k)
    cl.seen_add("RDQa0okkpf0", rec(185.5, 7.19, "cut", [195.153], long=4.94, have=10.19))
    cl.seen_add("Oo8UhWZZAuk", rec(333.007, 6.19, "cut", [], long=5.33, have=9.19))       # (B2 row 59: ediacaran 12, no sure cut)
    cl.seen_add("montageAAAA", rec(100.0, 7.19, "cut", [], long=1.0, have=10.19, mont="4"))
    cl.seen_add("clipcutAAAA", rec(100.0, 7.19, "cut", [104.0]))                           # (the clip check's cut: no scan kept)
    cl.seen_add("faceAAAAAAA", rec(100.0, 7.19, "face"))
    nx = lambda vid, s, d, tot, n=1: (lambda h: (h[0], h[2], F._cut_next(h[2] or None, n, s, d, tot, False)[:2]) if h else None)(
        F._seen_skip(cl, vid, s, d, ["x"], -1.0))
    r1, r2, r3, r4, r5 = (nx("RDQa0okkpf0", 185.5, 7.19, 718), nx("Oo8UhWZZAuk", 333.007, 6.19, 900), nx("montageAAAA", 100.0, 7.19, 700),
                          nx("clipcutAAAA", 100.0, 7.19, 700), nx("faceAAAAAAA", 100.0, 7.19, 700))
    check(f"_seen_skip -> _cut_next: RDQa's remembered cut -> the take at 195.25 s ({r1}); ediacaran 12's Oo8U @ 333 s (no sure cut "
          f"in its row) -> the next planned moment, 179 s as in B2 ({r2}); a remembered montage -> the next video ({r3}); the clip "
          f"check's cut (no scan) -> another moment ({r4}); a talking head -> no cut, the next moment as before ({r5})",
          lambda: r1[0] == "moment" and r1[2] == ("moment", 195.25) and r2[2] == ("moment", None) and r3[2][0] == "video"
          and r4[1] == {} and r4[2] == ("moment", None) and r5[0] == "moment" and r5[1] is None)
    d = os.path.join(TMP, "b14_rows")
    os.makedirs(d, exist_ok=True)
    w = F._seen_row(F._seen_rec(333.007, 6.19, "cut", [], long=5.33, have=9.19, ev=2, after=3.9))["window"]
    open(os.path.join(d, "rejected.jsonl"), "w", encoding="utf-8").write(
        json.dumps({"shot": "12", "source": "Oo8UhWZZAuk@333", "reason": "source cut / black flash inside", "window": w}) + "\n")
    back = (F._seen_load(d).get("Oo8UhWZZAuk") or [{}])[0]
    pat = F._seen_cuts(back) if back else None
    check(f"a cut row written now keeps its scan's cuts and where the last one ends (window {w}) - read back, the remembered skip "
          f"leads where the live refusal did (A2's Oo8U @ 333 s -> 337 s: {F._cut_next(pat, 1, 333.007, 6.19, 900, False)[:2] if pat else '-'})",
          lambda: w.get("ev") == 2 and w.get("after") == 3.9 and pat and pat["events"] == 2 and pat["after"] == 3.9
          and F._cut_next(pat, 1, 333.007, 6.19, 900, False)[:2] == ("moment", 337.01))


def part7d():
    print("7d. sharkgw 9, batch 14's review: the line's own place is never read into a match-up 'X vs Y', nor into a species the "
          "video names")
    qg = "Galapagos Islands hammerhead sharks"
    project("td_b14_vs9", SW, shark_plan("Great White", {9: {"queries": [qg, "hammerhead sharks underwater b-roll"]}}))
    with contextlib.redirect_stdout(io.StringIO()):
        cx = F._setup("td_b14_vs9")
    sh9 = next(s for s in cx.plan["shots"] if s["id"] == 9)
    lsp, lt = F._line_species(cx, sh9)
    own = F._line_places(cx, sh9, setting=False)
    sr = lambda t: SP.species_reason(t, cx.sp_head, lsp, cx.vspecies, lt, own)
    vs = ["Hammerhead vs Galapagos Shark - Who Would Win?", "Galapagos Shark vs Hammerhead Shark | Shark Fight",
          "Hammerhead Shark VS Galapagos Shark", "Galapagos Shark vs Great Hammerhead - Who Wins?"]
    check(f"species_reason on sharkgw 9's line (its own places: {own}): a match-up names two animals that fight - 'Galapagos Shark' "
          f"there is a species, never the Galapagos' sharks: {vs} refused as 'another species: galapagos shark' as by batch 5's rule "
          f"(the first: {sr(vs[0])!r} - batch 14 passed all 4)",
          lambda: own == ["Galapagos Islands"] and all(str(sr(t)).startswith("another species: 'galapagos shark'") for t in vs))
    nomu = "Galapagos Liveaboard: Expectations vs Reality | Hammerheads and Galapagos Sharks"
    check(f"...a 'vs' that is no match-up (no animal on either side) keeps the place reading: '{nomu}' passes, as 'Hammerheads and "
          f"Galapagos sharks' ({sr(nomu)!r})", lambda: sr(nomu) is None and sr("Hammerheads and Galapagos sharks") is None)
    hits = [H("vsAAAAAAAAA", "Hammerhead vs Galapagos Shark - Who Would Win?", "Shark Battles 3D", 300),
            H("vsBBBBBBBBB", "Galapagos Shark vs Hammerhead Shark | Shark Fight", "Animal Duels", 240)]
    got, _ = run_shots("td_b14_vs9", [9], {qg: hits}, {"vsAAAAAAAAA": 0.30, "vsBBBBBBBBB": 0.30})
    e9, tr = got.get(9) or {}, list(CFG["tries"])
    rs = {r["source"]: r["reason"] for r in rows("td_b14_vs9")}
    check(f"sharkgw 9's shot loop on two shark-fight hits (0.30 each): both refused before any download (tries {tr}; the shot "
          f"took {e9.get('id')})", lambda: tr == [] and e9.get("id") not in ("vsAAAAAAAAA", "vsBBBBBBBBB")
          and all(str(rs.get(h["title"])).startswith("another species: 'galapagos shark'") for h in hits))
    # a voice-over that names the Galapagos shark as its own species on another line: there 'Galapagos sharks' is that species
    gt = ("Sharks rule these islands. Galapagos sharks patrol the reefs of Wolf Island at dusk. Around the Galapagos Islands, "
          "scalloped hammerheads gather in schools of hundreds.")
    gw = W(gt)
    shots = [{"id": 1, "start": 0.0, "kind": "video", "must_show": "sharks", "queries": ["sharks"]},
             {"id": 2, "start": at(gw, "Galapagos sharks patrol"), "kind": "video", "must_show": "Galapagos sharks on a reef",
              "queries": ["Galapagos sharks reef"]},
             {"id": 3, "start": at(gw, "Around the Galapagos"), "kind": "video", "must_show": "Scalloped hammerhead school",
              "queries": ["scalloped hammerhead school Galapagos"]}]
    project("td_b14_vsp", gw, {"subject": "Sharks", "any_license": True, "commentary": False, "shots": shots})
    with contextlib.redirect_stdout(io.StringIO()):
        cg = F._setup("td_b14_vsp")
    sh3 = next(s for s in cg.plan["shots"] if s["id"] == 3)
    lsp3, lt3 = F._line_species(cg, sh3)
    own3 = F._line_places(cg, sh3, setting=False)
    r3 = {t: SP.species_reason(t, cg.sp_head, lsp3, cg.vspecies, lt3, own3)
          for t in ("Hammerheads and Galapagos sharks", "Hammerhead vs Galapagos Shark")}
    gal = frozenset({"galapago"})
    check(f"a voice-over naming 'Galapagos sharks' on their own line (video species {sorted(map(sorted, cg.vspecies))}): on its "
          f"Galapagos hammerhead line (places {own3}) 'Galapagos sharks' is that species - {r3}; sharkgw's voice-over names none "
          f"(its 'Hammerheads and Galapagos sharks' passes, 7a)",
          lambda: gal in cg.vspecies and own3 == ["Galapagos Islands"] and any(SP._sp_match(k, frozenset({"hammerhead"})) for k in lsp3)
          and all(str(r).startswith("another species: 'galapagos shark'") for r in r3.values()) and gal not in cx.vspecies)


if __name__ == "__main__":
    os.chdir(TMP)
    netproxy.ENV_FILE = os.path.join(TMP, ".env")
    netproxy.LANE_DIR = os.path.join(TMP, ".lanes")
    os.makedirs(netproxy.LANE_DIR, exist_ok=True)
    open(netproxy.ENV_FILE, "w").write("")
    progress.ROOT = TMP
    F.COOKIES_TXT = os.path.join(TMP, "cookies.txt")
    F.SEARCH_GAP_S = 0.01
    try:
        part1()                                                  # (the real gate: real / synthetic clips, no network)
        fakes_on()                                               # (from here: no search, download or picture check is real)
        part1b()
        part2()
        part3()
        part45()
        part6()
        part7()
    finally:
        fakes_off()
        os.chdir(ROOT)
        shutil.rmtree(TMP, ignore_errors=True)
    if BAD:
        print(f"\nFAILED: {len(BAD)} of {N[0]} checks")
        for b in BAD:
            print("  - " + b)
        sys.exit(1)
    print(f"\nOK ({N[0]} checks) - {len(SKIP)} SKIPPED: " + "; ".join(SKIP) if SKIP else f"\nALL OK ({N[0]} checks)")
