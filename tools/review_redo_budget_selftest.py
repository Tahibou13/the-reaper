"""Selftest: the redo and the search budget, round 2 of the member report 2026-11-10 ("my videos mostly show random footage over the
voice-over ... even after the redo several shots stay wrong") - studio/review.py and studio/fetch.py, offline (no YouTube, no
Wikimedia: fakes around the real redo / shot code, temp projects).

    .venv\\Scripts\\python.exe tools\\review_redo_budget_selftest.py                -> "ALL OK (N checks)" or the failed checks (exit 1)
    .venv\\Scripts\\python.exe tools\\review_redo_budget_selftest.py --head <dir>   -> the same checks on <dir>/review.py + <dir>/fetch.py
                                                                    (copies of another version, imported by path - e.g. the commit
                                                                    before this fix: its checks FAIL)

1 one picture by its CONTENT, never by its link (fetch.pic_hash / same_pic): the round-1 redo gave Ediacaran shot 14 Openverse's copy
  of the diorama shot 11 showed from Commons - the real pair, the subject pool's 40 photos (all different), the claims of a fetch
  run (seeded from sources.json when the claims are made - a redo shot's first claim of its own new picture is taken; a pool
  photo's own 2nd use stays the pool's call), the pool's next photo when its best one is on screen from a search, the redo's
  same-picture test, fill's pool claims
1b footage round 3, C gap 4: a picture on screen already, back INSIDE another video's black bars (a 4:3 picture pillarboxed in a
  16:9 clip with a slow zoom - ffmpeg-made, it moves, so the still-image rule passes it): fetch.clip_pics hashes the picture between
  the bars from the frames the fetch's decode put in the memo, a full frame has none, a letterboxed test pattern matches no picture;
  the claims refuse such a clip for a photo on screen, a used clip's pictures (its entry's "pics") refuse that photo later - a
  subject pool's own photo too - and never another clip's inside; a planet / the Moon on black sky has no bars, a centred glow
  between real bars hashes as the box's shape (fetch.PIC_DEGEN): never compared
2 a SOFT miss's new clip must pass every gate check the first fetch runs, with no exemption from the searches' words (the round-1
  redo swapped Ediacaran shot 4's soft ice-floe clip for a photo with a burnt-in caption bar: its score was higher) - a line about
  text keeps text, a clean clip is kept, a subject-pool photo gets no logo / graphic test (as in the fetch), a hard miss is judged
  as before; 2b the redo's memory of the first fetch's refusals (a 3D render, burnt-in text: gate.OVERLAY_WHY / RENDER_WHY);
  footage round 3, gap 3: two scores both under gate.NEAR_ZERO are a tie - the old clip stays (0.003 vs 0.001: the QA guard
  refused 0.000 < 0.001 and passed 0.003 > 0.001), the guard and fetch's closest clip by one test (2c: gate.soft_worse)
3 an EMPTY shot: the redo writes the searches a reviewer would ("This is Abilene" -> "Abilene Texas", its must_show; never one bare
  word), and the fetch tries the subject's own films on it first, whatever its words name (Stargate shot 2 stayed a card in both
  rounds) - a subject photo before its searches only when it clearly shows the line (fetch.POOL_SURE: Ediacaran shot 11's redo took
  a Cyclomedusa disc at 0.056 and none of its searches ran); footage round 3, gap 17: such a shot searches ONLY those new searches
  (its exhausted old ones with " b-roll" / " drone footage" / " stock footage 4k" took 2 of its 4 search turns) - an archive video
  keeps its period rewordings, a line that names nothing its old searches reworded, a shot with a clip the reviewer's + reworded;
  and on a wildlife video the line's lower-case species phrase as a 3rd new search ("hammerhead shark" for "a hammerhead school":
  gap 17's 2nd half with gap 12, both planner paths);
  3d footage round 3, gap 22: the review refused a subject film's take for its mark or as an essay - the film is retired for the
  whole video (pool/subject_films.json), another redo shot gets no take of it; refused for its subtitles - its other take still
  3e footage round 3, gap 21: the review refused ONE TAKE of a subject film on this PC (a presenter, subtitles) - that shot avoids
  the take ("avoid_takes"), never the film nor its channel, and its own fetch cuts the film's other take (its own old take no longer
  blocks the film for itself: Claims.reserve_take mine=); a mark / a search hit's presenter verdict: the whole video as before; the
  take the redo check refused is never cut again although it scores best (_film_pick's avoid_takes skip); a film with a refused
  take on the shot is never a search download there (A -> B -> A); soft verdicts on its takes never retire the film; a verdict
  left from an earlier round (no "take" of this clip) bans the whole film as before (_redo_keep)
4b footage round 3, before any download: a channel the review refused for a burnt-in mark on this shot (or on MARK_SHOTS+ shots) is
  dropped from the hits (gap 15 - another shot still tries it, never in a commentary video); a broadcaster's / its show's title on
  someone else's channel is a re-upload (gap 10 - its own upload is tried; on any line, a search naming it too: a line naming it
  keeping it is Papa Tahibou TALL's call)
4 the try budget: on a line that names something, a search naming none of it goes after every named search and its 2nd turn,
  keeps none of their tries, and its hits must name a word of the line (Ediacaran shot 7 took a rock-polishing clip on try 7 from
  the planner's 'fossil rock surface close up'); a line naming nothing searches as before; footage round 3, gap 16: a search asks
  for fetch.SEARCH_HITS hits (one results page - 8 were kept, the shark sample's clean ones sat at ranks 9-10), the search-ahead too
4c footage round 3, gap 18: a SOFT redo shot's photo picks (the pool, an image shot's Commons / Openverse pick, the pool's fallback
  after LOW_STOP) take the old clip's score as their bar, with gap 3's near-zero tie - the guard refused 3 such photos after the QA
  redos; a hard miss, a photo with no score: as before
5 the subject films: one line says why none fits a shot (Stargate shot 7 got no take and no line); a film of a channel the review
  refused for a mark on that shot is left out before any take is scored (footage round 3, gap 15)
6 the reproduced pictures / clips (research/qa/footage_1110/fixtures, pinned by md5 - skipped when absent, a FAIL when changed):
  the soft-miss guard keeps two real subject-pool photos of a Learjet 60 in flight (graphic_reason calls them flat graphics) and
  refuses the round-1 redo's caption clip
7 one shot's own refusals and its time (bug mwd4v4wl, 2026-11-12: a member's CPU-only PC spent 20+ min on each missing shot; on
  upstream main a commentary shot downloaded the SAME official trailer windows twice - a video judged "cuts too often" came back
  through the shot's next search): a window refused in a shot is never downloaded again for it, a video it left (cuts too often,
  slide-like, its picture missed the line) never comes back through a later search - commentary and footage alike, a cut refused
  by the raw window's precheck or by the clip check, with and without the picture memory; a shot past fetch.SHOT_BUDGET_S (a
  fake clock) after SHOT_MIN_TRIES tries falls back (the closest clip / a card) with a plain line, never before its 3rd try;
  YTA_SHOT_BUDGET_S overrides the budget; (f) footage round 3, gap 20: once the shot asks for its shorter take, a later search's
  moment of a film inside a window refused for a cut whose clean runs are all shorter than that take is not downloaded again
  (zz-fl-stargate_redo3 shot 4)
8 a non-English voice-over (2026-11-16, bug mwf3kh6m: a French video's 157 cards): a French words.json with the plan's English
  searches keeps its closest clip (shot 304's 'lit window at night house footage', match 0.007) and its generic search's hits - an
  old French words.json without "language" too; with the plan's English caption (must_show_en) both are judged by it and the
  picture check is asked it first; an English video as before. 8b: the redo check's title rules and soft-miss scores read that
  caption (a French line's "press conference" clip stays), an English line as before. Its review (2026-11-16): the caption turns
  no check off (a French line on "Market screens turning red": the logo clip refused, as in English); a line's places come from
  it too (a French line about Florida never takes a Philippines clip) - on a plan made before the caption from its first 2
  English searches (the branch's final check: that clip stood in there, a Shanghai clip for a Spanish line about Germany), at
  country level only (its 2nd final check: read as the line's own places they refused right clips - 'North Texas' / 'South
  Texas' for 'West Texas' searches, 'Wall Street ...' for 'New York financial district', 'Tokyo, Japan' beside a search naming
  Shanghai, glued names such as 'Asian City Skyline At Night' as places; a Genoa, Italy clip for 'À Marseille', a Saudi one for
  'In Ägypten', an Australian one for 'Na Califórnia' are refused); 8b: a
  title-card verdict's text-screen test keeps its exemption for the line said only (the caption named a website: a typed list
  of casinos stayed)
The last line says ALL OK only when nothing was skipped ("OK (N checks) - K SKIPPED: ...").
"""
import contextlib, hashlib, importlib.util, io, json, os, random, re, shutil, subprocess, sys, tempfile, time, types
__import__("os").environ.setdefault("YTA_NO_COMMUNITYLIB", "1")   # (the community library is ON since 2026-11-26: this test never asks the real index)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
HEAD_DIR = sys.argv[sys.argv.index("--head") + 1] if "--head" in sys.argv else None
for k in ("YTA_PROXY", "YTA_PROXIES", "YTA_LANES_DIRECT", "YTA_MAX_LANES", "YTA_LANES_COOKIES", "YTA_FETCH_LANES", "http_proxy",
          "HTTP_PROXY", "https_proxy", "HTTPS_PROXY", "YTA_NO_SUBJECT_FILMS", "YTA_FETCH_MEMORY", "YTA_NO_GATE", "YTA_NO_OVERLAY",
          "YTA_SHOT_BUDGET_S"):                                 # (part 7's budget checks: a PC's own budget never reaches them)
    os.environ.pop(k, None)                                     # the member's own settings never leak into the dry run
os.environ["YTA_NO_POOL"] = "1"                                 # (no Wikipedia here: a pool is given by hand where one is needed)
os.environ["YTA_SOURCING_QUEUE"] = "0"
import studio  # noqa: E402,F401  (the licence check, as every tool)


def load_as(name, path):
    """another version of a studio module, imported by path in its place (the real package, every other module the real one)"""
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    setattr(sys.modules["studio"], name.split(".")[1], mod)
    return mod


if HEAD_DIR:
    F = load_as("studio.fetch", os.path.join(HEAD_DIR, "fetch.py"))
    R = load_as("studio.review", os.path.join(HEAD_DIR, "review.py"))
    print(f"(review.py and fetch.py from {HEAD_DIR})")
else:
    from studio import fetch as F, review as R  # noqa: E402
# 2026-11-15 (bug mwfjey50): review._fetch starts the fetch with Popen and ends one that never closes (detach_selftest part 4) -
# the fake fetches here still stand in for it through subprocess.run
R._fetch_wait = lambda slug, argv, env: subprocess.run(argv, env=env).returncode
from studio import gate as G, subjectpool as SP, netproxy, progress, rushes as RU  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

TMP = tempfile.mkdtemp(prefix="review_redo_budget_selftest_")
N, BAD, SKIP = [0], [], []
QA = os.path.join(ROOT, "research", "qa", "footage_1110")


def ok(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what)
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)


def check(what, fn):
    """fn() -> bool; an error is a FAIL with its message (another version may lack a function: a FAIL, never a crash)"""
    try:
        cond, why = bool(fn()), ""
    except Exception as e:                                       # noqa: BLE001 - a selftest reports every error as a FAIL
        cond, why = False, f"  ({e.__class__.__name__}: {str(e)[:140]})"
    ok(cond, what + why)


def pinned(rel):
    """a reproduced file (path relative to research/qa/footage_1110) -> its path: None when it is not on this PC (skipped); a FAIL when
    it is there but not the file these checks were written on (its md5 in fixtures/manifest.json, fixtures/redo_r2/manifest.json
    or fixtures/fixup_r2/manifest.json)"""
    p = os.path.join(QA, rel)
    if not os.path.isfile(p):
        return None
    pin = None
    for man in ("fixtures/redo_r2/manifest.json", "fixtures/fixup_r2/manifest.json", "fixtures/manifest.json"):
        with contextlib.suppress(OSError, ValueError, KeyError):
            pin = pin or json.load(open(os.path.join(QA, man), encoding="utf-8"))["files"].get(rel)
    h = hashlib.md5()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    if pin != h.hexdigest():
        ok(False, f"{rel} is the pinned file the checks were written on (md5 {h.hexdigest()} - pinned {pin})")
        return None
    return p


def jl(p):
    return json.load(open(p, encoding="utf-8"))


def jw(p, obj):
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    json.dump(obj, open(p, "w", encoding="utf-8"), indent=1)


def quiet(fn, *a, **k):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        r = fn(*a, **k)
    return r, out.getvalue()


def picture(path, seed, size=(1280, 720)):
    """a made-up photo: soft shapes on a gradient (resizing / recompressing it keeps its look, as a real photo's)"""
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
    im.filter(ImageFilter.GaussianBlur(3)).save(path, quality=92)
    return path


def copy_of(src, dst, scale=0.55, quality=70):
    """the same picture from another site: another size and compression"""
    im = Image.open(src).convert("RGB")
    im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS).save(dst, quality=quality)
    return dst


# the member's two samples (their own scripts - the reproduction's voice-overs)
SG = ("Two hours west of Fort Worth, the ranch land of West Texas runs flat to the horizon. This is Abilene, a city of about one "
      "hundred and twenty-five thousand people. It was founded in 1881, when the railroad arrived, and the town grew up along the "
      "old Texas and Pacific tracks, shipping cattle to the east. For more than a century, not much changed. Then the bulldozers "
      "came. On the edge of town, eight colossal structures now rise from the red dirt. This is the first site of the Stargate "
      "project, a five hundred billion dollar plan announced at the White House in January 2025. Here, OpenAI will train its next "
      "artificial intelligence models, on machines run by Oracle. Each building is packed with tens of thousands of Nvidia chips, "
      "and every one of them needs power.")
ED = ("Around six hundred and fifty million years ago, the planet was locked in Snowball Earth, a deep freeze that covered the globe "
      "in ice almost to the equator. When the ice finally melted, the oceans changed chemically. Oxygen built up in the deep water, "
      "and for the first time, life could grow large. What appeared next is called the Ediacaran biota. Charnia looked like a "
      "feather planted in the mud, rising from a holdfast on the sea floor.")


def W(text, step=0.4):
    return [{"w": w, "s": round(i * step, 2), "e": round(i * step + step * 0.8, 2)} for i, w in enumerate(text.split())]


def at(words, needle):
    """the start time of the sentence that holds `needle`"""
    st = [w["s"] for i, w in enumerate(words) if i == 0 or words[i - 1]["w"].endswith((".", "!", "?"))]
    i = next(k for k in range(len(words)) if " ".join(x["w"] for x in words[k:k + len(needle.split())]) == needle)
    return max(s for s in st if s <= words[i]["s"])


SGW, EDW = W(SG), W(ED)


def sg_shots():
    S = [("Two hours west", "Flat West Texas ranch land to the horizon", ["West Texas ranch land drone", "Texas prairie ranch footage"]),
         ("This is Abilene,", "Abilene, Texas seen from above", ["Abilene Texas drone footage", "Abilene Texas downtown aerial",
                                                                 "small Texas city drone footage"]),
         ("It was founded", "Texas and Pacific Railway tracks in old Abilene", ["Texas and Pacific Railway Abilene"]),
         ("For more than", "Historic downtown Abilene street", ["Abilene Texas historic downtown"]),
         ("Then the bulldozers", "Stargate Abilene buildings under construction", ["Stargate Abilene construction drone"]),
         ("This is the first", "Stargate project announced at the White House", ["Stargate project White House announcement"]),
         ("Here, OpenAI will", "OpenAI and Oracle servers at Stargate Abilene", ["Stargate Abilene OpenAI Oracle",
                                                                                "Oracle OpenAI data center Abilene",
                                                                                "data center server racks footage"]),
         ("Each building is", "Racks of Nvidia chips inside a Stargate building", ["Stargate Abilene Nvidia chips"])]
    return [{"id": k + 1, "start": at(SGW, n), "kind": "video", "must_show": ms, "queries": qs} for k, (n, ms, qs) in enumerate(S)]


# ---------------------------------------------------------------------------------------------- the fakes (gate: by tags in the bytes)
def tag(p):
    try:
        return open(p, "rb").read(48).decode("latin-1").split("\0")[0]
    except OSError:
        return ""


SC = {}                                                         # tag -> score (the fake picture check)
# (getattr's default: the gate before footage round 3 batch 9 has no overlay_more - part 4d FAILS there, the rest runs)
SAVED = {k: getattr(G, k, None) for k in ("score", "overlay_reason", "slide_reason", "file_reason", "graphic_reason", "logo_name_reason",
                                          "slide_prob", "prefetch", "warm", "score_pics_cached", "clip_emb", "score_emb", "slide_ban",
                                          "overlay_more")}


def fakes_on():
    G.score = lambda path, texts: SC.get(tag(path), 0.5) if texts else None
    G.overlay_reason = lambda path, line_text="": (None if G.DOC_WORDS.search(line_text or "") else
                                                   "burnt-in captions / text bar (3 of 5 frames)" if "CAPTION" in tag(path) else None)
    G.overlay_more = lambda path, line_text="", hints=None: None   # (batch 9's stricter passes: nothing on these tagged files)
    G.slide_reason = lambda path, line_text="": None
    G.file_reason = lambda path: None
    G.graphic_reason = lambda path, line_text="": "a logo / flat graphic, not a photo (90% of it flat colour)" if "GRAPHIC" in tag(path) else None
    G.slide_prob = lambda path, ws=None, lt="": None
    G.prefetch = lambda path, extra=None: None
    G.warm = lambda: None
    G.clip_emb, G.score_emb, G.slide_ban = (lambda path: None), (lambda emb, texts: None), (lambda *a, **k: None)


def fakes_off():
    for k, v in SAVED.items():
        setattr(G, k, v)


def body(p, b):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "wb").write(b.encode() + b"\0" * 64)


def yt(i, vid, title, channel="Some channel", ext=".mp4", **kw):
    return dict({"platform": "youtube", "id": vid, "title": title, "channel": channel, "url": f"https://www.youtube.com/watch?v={vid}",
                 "file": f"media/shot_{i}{ext}", "from": 10.0, "to": 16.0, "kind": "video", "query": "q", "match": 0.2}, **kw)


def pic(i, platform, title, url, **kw):
    return dict({"platform": platform, "title": title, "url": url, "file": f"media/shot_{i}.jpg", "from": 0, "to": 0, "kind": "image",
                 "query": "q"}, **kw)


def fake_fetch(P, calls, table, files=None):
    """review redo's `python -m studio.fetch <slug> <ids>`: (call n, shot) -> (entry, bytes tag | a picture file to copy); a shot
    not listed keeps its old clip ("kept")"""
    def run_(args, *a, **k):
        if "studio.fetch" not in args:
            return subprocess.CompletedProcess(args, 0, stdout="30")
        calls.append(args)
        n = len(calls)
        reg = jl(os.path.join(P, "sources.json"))
        for i in [int(x) for x in args[-1].split(",")]:
            got = table.get((n, i))
            if got:
                e, b = got
                dst = os.path.join(P, e["file"])
                if os.path.isfile(str(b)):
                    shutil.copy(b, dst)
                else:
                    body(dst, b)
                reg[str(i)] = dict(e, redo_at=time.time())
            elif (reg.get(str(i)) or {}).get("file"):
                reg[str(i)] = dict(reg[str(i)], kept=time.strftime("%Y-%m-%d %H:%M:%S") + f".{n}", redo_at=time.time())
            else:
                reg[str(i)] = dict(reg.get(str(i)) or {}, redo_at=time.time())
        jw(os.path.join(P, "sources.json"), reg)
        return subprocess.CompletedProcess(args, 0)
    return run_


def redo_with(slug, table, ids=None):
    """R.redo of a temp project with the fake fetch -> (plan, sources, misses, the console, the fetch calls)"""
    P = os.path.join("projects", slug)
    calls, real = [], R.subprocess.run
    R.subprocess.run = fake_fetch(P, calls, table)
    try:
        _, out = quiet(R.redo, slug, ids)
    finally:
        R.subprocess.run = real
    return jl(os.path.join(P, "plan.json")), jl(os.path.join(P, "sources.json")), out, calls


def misses_of(P, reg, rows):
    jw(os.path.join(P, "review", "misses.json"),
       [{"id": i, "ok": False, "severity": sv, "problem": pr, "fix": fx, "queries": qs, "batch": "b1", "route": "redo",
         **({"seen": R._seen_now(P, reg[str(i)])} if (reg.get(str(i)) or {}).get("file") else {})} for i, sv, pr, fx, qs in rows])


# ============================================================================================ 1. one picture by its content
def part1():
    print("1. one picture by its content, never by its link")
    d = os.path.join(TMP, "pics")
    os.makedirs(d)
    A, B = picture(os.path.join(d, "a.jpg"), 1), picture(os.path.join(d, "b.jpg"), 2)
    A2 = copy_of(A, os.path.join(d, "a_other_site.jpg"))
    check("the same picture in another size / compression is one picture (fetch.same_pic on fetch.pic_hash); another one is not",
          lambda: F.same_pic(F.pic_hash(A), F.pic_hash(A2)) and not F.same_pic(F.pic_hash(A), F.pic_hash(B)))
    check("...a file that is no picture has no hash (compared by its link only, as before)",
          lambda: F.pic_hash(os.path.join(d, "none.jpg")) is None and not F.same_pic(None, None))
    # the real repeat of the round-1 redo: Openverse's copy (Ediacaran shot 14) of the Commons diorama (pool photo p07, shot 11)
    ov = pinned("fixtures/redo_r2/zz-fl-ediacaran/media/shot_14.jpg")
    p07 = pinned("fixtures/projects/zz-fl-ediacaran/pool_photos/p07.jpg")
    if ov and p07:
        check("the round-1 redo's repeat: Openverse's diorama (1.6 MB, its own title and link) is the Commons diorama of shot 11",
              lambda: F.same_pic(F.pic_hash(ov), F.pic_hash(p07)))
    else:
        SKIP.append("1 (the round-1 diorama pair is not on this PC)")
        print("  skip  the round-1 diorama pair is not on this PC")
    pool = [pinned(f"fixtures/projects/zz-fl-ediacaran/pool_photos/p{k:02d}.{'png' if k in (3, 12, 36, 37, 38, 39) else 'jpg'}")
            for k in range(1, 41)]
    if all(pool):
        def apart():
            hs = [F.pic_hash(p) for p in pool]
            same = [(i + 1, j + 1) for i in range(len(hs)) for j in range(i + 1, len(hs)) if F.same_pic(hs[i], hs[j])]
            low = min(bin(hs[i] ^ hs[j]).count("1") for i in range(len(hs)) for j in range(i + 1, len(hs)))
            print(f"       (the 40 pool photos: the closest two are {low} of 64 bits apart; one picture = {F.PIC_BITS} or less)")
            return not same
        check("the subject pool's 40 photos of one subject (Dickinsonia fossils, Charnia, reconstructions): no two are one picture",
              apart)
    else:
        SKIP.append("1 (the Ediacaran subject pool is not on this PC)")
        print("  skip  the Ediacaran subject pool is not on this PC")

    # the claims of a fetch run
    def claims():
        cl = F.Claims({}, {})
        return cl.photo("https://commons/a", A) and not cl.photo("https://openverse/a", A2) and cl.photo("https://x/b", B)
    check("a fetch run's claims: a picture another shot shows is refused under another link (Openverse vs Commons); another "
          "picture is not", claims)
    P = os.path.join("projects", "pc1")
    os.makedirs(os.path.join(P, "media"))
    shutil.copy(A, os.path.join(P, "media", "shot_11.jpg"))
    shutil.copy(B, os.path.join(P, "media", "shot_3.png"))
    reg = {"11": pic(11, "wikimedia", "File:Diorama of the Ediacaran biota.jpg", "https://commons/diorama", pool="p07.jpg"),
           "3": {"platform": "web", "kind": "image", "file": "media/shot_3.png", "url": "https://example.org/page", "title": "a page"}}

    def seeded():
        cl = F.Claims(reg, {"11": 47.0, "3": 10.0}, root=P)
        return (not cl.photo("https://openverse/diorama", A2)                       # (a search's copy of the pool photo on screen)
                and cl.photo("https://commons/diorama", A, pool="p07.jpg")          # (the pool's own 2nd use: the pool's rules)
                and not cl.photo("https://commons/other", A2, pool="p09.jpg")       # (another pool photo that is the same picture)
                and cl.photo("https://x/b2", copy_of(B, os.path.join(d, "b2.jpg"))))  # (a website screenshot is never a picture claim)
    check("...seeded from sources.json (root=): the diorama on shot 11 refuses Openverse's copy for shot 14; the pool's own 2nd use "
          "of it stays the pool's call; a website screenshot claims no picture", seeded)

    # the redo's same-picture test: the refused picture back under another link, title and bytes
    P = os.path.join("projects", "pc2")
    os.makedirs(os.path.join(P, "media"))
    shots = [{"id": 1, "kind": "image", "start": 0.0, "queries": ["Cephalonega fossil"], "must_show": "a Cephalonega fossil"},
             {"id": 2, "kind": "image", "start": 5.0, "queries": ["Dickinsonia fossil"], "must_show": "a Dickinsonia fossil"}]
    reg = {"1": pic(1, "wikimedia", "File:Cephalonega stepanovi life restoration.jpg", "https://commons/ceph"),
           "2": pic(2, "wikimedia", "File:Dickinsonia costata.jpg", "https://commons/dc")}
    shutil.copy(A, os.path.join(P, "media", "shot_1.jpg"))
    shutil.copy(B, os.path.join(P, "media", "shot_2.jpg"))
    jw(os.path.join(P, "plan.json"), {"subject": "Ediacaran biota", "shots": shots})
    jw(os.path.join(P, "sources.json"), reg)
    jw(os.path.join(P, "words.json"), {"duration": 10.0, "words": []})
    misses_of(P, reg, [(1, "hard", "a paleo-art drawing with a burnt-in caption and the artist's signature", "a real fossil",
                        ["Cephalonega fossil photo"])])
    fakes_on()
    try:
        _, reg2, out, _ = redo_with("pc2", {(1, 1): (pic(1, "openverse", "An Ediacaran animal, restored", "https://flickr/xyz"), A2)})
    finally:
        fakes_off()
    check("the redo: the refused picture back from another site (another link, title and bytes - its content is the same) is "
          "refused, the old entry back, no 2nd search", lambda: reg2["1"].get("kept") and "same picture" in (reg2["1"].get("refused") or {}).get("why", "")
          and reg2["1"]["url"] == "https://commons/ceph")

    # fill: a pool photo on screen under another name counts as a use of it
    P = os.path.join("projects", "pc3")
    os.makedirs(os.path.join(P, "media"))
    os.makedirs(os.path.join(P, "pool_photos"))
    shutil.copy(A, os.path.join(P, "pool_photos", "p01.jpg"))
    shutil.copy(B, os.path.join(P, "pool_photos", "p02.jpg"))
    jw(os.path.join(P, "pool_photos", "pool.json"), {"subject": "Ediacaran biota", "photos": [
        {"file": "p01.jpg", "title": "File:Diorama of the Ediacaran biota.jpg", "url": "https://commons/diorama"},
        {"file": "p02.jpg", "title": "File:Charnia Spun.jpg", "url": "https://commons/charnia"}]})
    shots = [{"id": i, "kind": "video", "start": (i - 1) * 5.0, "queries": ["Ediacaran biota"], "must_show": "x"} for i in range(1, 9)]
    plan = {"subject": "Ediacaran biota", "shots": shots}
    jw(os.path.join(P, "plan.json"), plan)
    shutil.copy(A2, os.path.join(P, "media", "shot_4.jpg"))
    reg = {"4": pic(4, "openverse", "Diorama, Field Museum, Chicago", "https://openverse/diorama")}

    def fillpool():
        os.environ.pop("YTA_NO_POOL", None)                     # (fill's own switch: this project's pool is on)
        try:
            pp = R._fill_pool("pc3", P, plan, reg, [s["id"] for s in shots])
        finally:
            os.environ["YTA_NO_POOL"] = "1"
        return pp is not None and 3 in (pp.used.get("p01.jpg") or [])
    check("fill: Openverse's copy of the pool's diorama on shot 4 counts as a use of the pool photo (its 2 uses, 4 shots apart)",
          fillpool)

    # a redo shot's first claim of the run is its own NEW picture, written over its old one first (wiki_image, openverse_image and
    # _pool_pick write media/shot_<id>.jpg, then claim it): the pictures on screen are read when the run's claims are made, before
    # any lane writes (the code review 2026-11-11: the Stargate redo's first photo claim refused shot 3's own new photo as "the
    # same picture another shot shows", and the refused old underpass photo was never known)
    P = os.path.join("projects", "pc4")
    os.makedirs(os.path.join(P, "media"))
    OLD, NEW = picture(os.path.join(d, "old3.jpg"), 3), picture(os.path.join(d, "new3.jpg"), 4)
    shutil.copy(OLD, os.path.join(P, "media", "shot_3.jpg"))
    reg4 = {"3": pic(3, "wikimedia", "File:Texas and Pacific Railway Cedar St Underpass Abilene TX.jpg", "https://commons/underpass")}

    def redo_first_claim():
        cl = F.Claims(reg4, {"3": 13.0}, root=P)                    # (the run's claims: made before any lane runs)
        dest = os.path.join(P, "media", "shot_3.jpg")
        shutil.copy(NEW, dest)                                      # (the redo's photo search writes its candidate over the old one)
        return (not F.same_pic(F.pic_hash(OLD), F.pic_hash(NEW)) and cl.photo("https://commons/depot", dest)
                and not cl.photo("https://openverse/underpass-copy", copy_of(OLD, os.path.join(d, "old3_other_site.jpg"))))
    check("a redo shot's first photo claim of the run is its own NEW picture, written over its old one: taken; the refused old "
          "picture back under another link: refused", redo_first_claim)

    # the pool's next photo when its best one is on screen already from a search (the code review 2026-11-11: Ediacaran shot 11
    # ended a card - the diorama was on shot 2 from a search, and the free Dickinsonia photo after it was never tried)
    P = os.path.join("projects", "pc5")
    os.makedirs(os.path.join(P, "media"))
    os.makedirs(os.path.join(P, "pool_photos"))
    shutil.copy(A, os.path.join(P, "pool_photos", "p07.jpg"))
    shutil.copy(B, os.path.join(P, "pool_photos", "p06.jpg"))
    shutil.copy(A2, os.path.join(P, "media", "shot_2.jpg"))         # (Openverse's copy of the diorama on shot 2, from a search)

    class Cx:
        pass

    def next_photo():
        pool = SP.Pool("pc5", [{"file": "p07.jpg", "title": "File:Diorama of the Ediacaran biota.jpg", "url": "https://commons/dio"},
                               {"file": "p06.jpg", "title": "File:DickinsoniaCostata.jpg", "url": "https://commons/dc"}])
        pool.score = lambda texts: {"p07.jpg": 0.30, "p06.jpg": 0.25}
        cx = Cx()
        cx.pool, cx.plan, cx.subj_word, cx.media = pool, {"subject": "Ediacaran biota"}, "ediacaran", os.path.join(P, "media")
        cx.claims = F.Claims({"2": pic(2, "openverse", "Ediacaran diorama, Field Museum", "https://openverse/dio")},
                             {"2": 5.0, "11": 60.0}, root=P)
        said = []
        e = F._pool_pick(cx, 10, "11", {"id": 11, "kind": "video", "start": 60.0, "end": 66.0, "must_show": "a Dickinsonia fossil",
                                        "queries": ["Dickinsonia fossil"]}, said.append, F.POOL_MIN)
        return ((e or {}).get("pool") == "p06.jpg" and any("same picture another shot shows" in x for x in said)
                and 10 not in pool.used.get("p07.jpg", []))
    check("a subject photo a search put on another shot already: the pool's next photo over the floor is taken (never a card for "
          "it), the refused one given back", next_photo)


# ================================================================== 1b. a picture inside another video's black bars (C gap 4)
def boxed(src, out, rate=0.0003, secs=5):
    """a 4:3 picture pillarboxed in a 1920x1080 frame with a slow centred zoom (it MOVES: gate.file_reason's still rule passes it)"""
    vf = (f"[0:v]scale=-2:1080,zoompan=z='1+{rate}*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1440x1080:fps=30[p];"
          "color=black:s=1920x1080:r=30[bg];[bg][p]overlay=(W-w)/2:0,format=yuv420p")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", src, "-filter_complex", vf, "-t", str(secs), "-c:v", "libx264",
                    "-preset", "ultrafast", out], check=True)
    return out


def lavfi(out, vf=None, size="1920x1080", secs=4):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc2=size={size}:rate=30"]
                   + (["-vf", vf] if vf else []) + ["-t", str(secs), "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                                                     out], check=True)
    return out


def part1b():
    print("1b. a picture on screen already, back INSIDE another video's black bars (footage round 3, C gap 4)")
    d = os.path.join(TMP, "boxed")
    os.makedirs(d)
    A, B = picture(os.path.join(d, "a43.jpg"), 1, (960, 720)), picture(os.path.join(d, "b43.jpg"), 2, (960, 720))
    mp4 = boxed(A, os.path.join(d, "a_zoom.mp4"))
    full, lbox = lavfi(os.path.join(d, "full.mp4")), lavfi(os.path.join(d, "lbox.mp4"), "pad=1920:1080:0:138:black", "1920x804")
    dist = lambda hs, p: [bin(h ^ F.pic_hash(p)).count("1") for h in hs]

    def zoom():
        fresh = shutil.copy(mp4, os.path.join(d, "a_zoom_copy.mp4"))
        before = F.clip_pics(fresh)                             # (not decoded by any check yet: nothing in the frame memo)
        G.prefetch(mp4)                                         # (the fetch's one decode of the clip's check frames)
        hs = F.clip_pics(mp4)
        print(f"       the inside of the zooming clip vs its picture: {dist(hs, A)} bits, vs another picture: {dist(hs, B)} "
              f"(one picture = {F.PIC_BITS} or less); file_reason: {G.file_reason(mp4)}")
        return (G.file_reason(mp4) is None and before == [] and hs and any(F.same_pic(h, F.pic_hash(A)) for h in hs)
                and not any(F.same_pic(h, F.pic_hash(B)) for h in hs))
    check("a 4:3 picture pillarboxed in a 16:9 video with a slow zoom (it moves: no still image) - the picture between its bars "
          "is that picture (fetch.clip_pics, from the frames the fetch's decode put in the memo - none decoded for it), never "
          "another one", zoom)

    def no_bars():
        G.prefetch(full)
        G.prefetch(lbox)
        hl = F.clip_pics(lbox)
        print(f"       a letterboxed test pattern's inside vs the two pictures: {dist(hl, A)} / {dist(hl, B)} bits")
        return (F.clip_pics(full) == [] and hl and not any(F.same_pic(h, F.pic_hash(p)) for h in hl for p in (A, B)))
    check("a full-frame video has no bars (nothing compared); a letterboxed moving test pattern's inside is neither picture",
          no_bars)

    import numpy as np
    rnd = np.random.default_rng(7)
    yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float64)

    def still(a, name):                                         # (a numpy frame made into a short clip, its check frames decoded)
        png = os.path.join(d, f"{name}.png")
        Image.fromarray(np.clip(a, 0, 255).astype("uint8")).convert("RGB").save(png)
        mp = os.path.join(d, f"{name}.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", png, "-t", "2", "-c:v", "libx264", "-preset",
                        "ultrafast", "-pix_fmt", "yuv420p", mp], check=True)
        G.prefetch(mp)
        return mp

    def false_bars():                                           # (the bar rule's edges - each inside a TEXTURED picture, so only
        #                                                         the bar rule itself can say no: the code review of C gap 4)
        tex = 40 + 120 * (xx / 1920.0) + 60 * np.sin(yy / 170.0) + 50 * ((xx // 400 + yy // 300) % 2)   # a low-frequency picture
        night = np.clip(np.kron(rnd.normal(9, 7, (45, 80)), np.ones((24, 24))), 0, 255)   # dark edges WITH texture: 24 px grain
        night[300:780, 500:1420] = tex[300:780, 500:1420]        # (it survives x264 and file_reason's 448 px frames)
        one = tex + 60
        one[:, :300] = 0                                         # one dark side only (a scene's shadow, not a pillarbox)
        flat = np.full((1080, 1920), 128.0)
        flat[:, :240] = flat[:, -240:] = 0                       # real bars around a FLAT grey inside: no picture to hash
        out = [F.clip_pics(still(a, f"bars{k}")) for k, a in enumerate((night, one, np.zeros((1080, 1920)), flat))]
        print(f"       a night scene / one dark side / all black / bars around a flat inside: {out}")
        return hasattr(F, "clip_pics") and out == [[], [], [], []]
    check("no picture is read from a dark scene's textured edges around a textured picture (the bar rule: dark AND flat), one "
          "dark side of a textured picture (both sides alike), an all-black frame or bars around a flat inside (PIC_FLAT)",
          false_bars)

    def disks():                                                # (the code review of C gap 4: Jupiter refused the Moon)
        r = np.hypot(xx - 960, yy - 540)

        def body(rad, surf):                                     # a limb-darkened round body centred on black sky
            a = np.zeros((1080, 1920))
            m = r < rad
            a[m] = (surf * np.sqrt(np.clip(1 - (r / rad) ** 2, 0, 1)))[m]
            return a
        jup = still(body(420, 150 + 60 * np.sin(yy / 23.0) + 20 * np.sin(xx / 61.0)), "jupiter")
        moon = still(body(380, np.clip(170 + np.kron(rnd.normal(0, 35, (54, 96)), np.ones((20, 20))), 0, 255)), "moon")
        glow = np.zeros((1080, 1920))                            # REAL pillarbox bars around a centred glow on dark grey: its
        glow[:, 240:1680] = (40 + 190 * np.exp(-((xx - 960) ** 2 + (yy - 540) ** 2) / (2 * 380.0 ** 2)))[:, 240:1680]
        glow = still(glow, "glow")                               # dHash is the box's shape (0f0f0f0f0f0f0f0f), no picture
        got = {k: (len(G.inner_pictures(p, decode=False)), F.clip_pics(p)) for k, p in (("jupiter", jup), ("moon", moon),
                                                                                         ("glow", glow))}
        cl = F.Claims({}, {})
        cl.pic_add(F.clip_pics(jup))
        print(f"       (insides with bars, clip_pics) per clip: {got}")
        return (got == {"jupiter": (0, []), "moon": (0, []), "glow": (3, [])} and not cl.pic_seen(F.clip_pics(moon))
                and F._hex_pics(["0f0f0f0f0f0f0f0f", "0f0f0f0f0f0f0f1f", "0" * 16, "f" * 16, "0123456789abcdef"])
                == [0x0123456789ABCDEF])
    check("a planet / the Moon centred on black sky is no picture in bars (every corner of its 'box' is sky); a centred glow "
          "inside real bars hashes as the box's shape (PIC_DEGEN) - never compared, nor read back from a seeded 'pics'", disks)

    P = os.path.join("projects", "pc6")
    os.makedirs(os.path.join(P, "media"))
    shutil.copy(A, os.path.join(P, "media", "shot_2.jpg"))
    hx = [f"{h:016x}" for h in F.clip_pics(mp4)] if hasattr(F, "clip_pics") else []

    def claims():
        cl = F.Claims({"2": pic(2, "wikimedia", "File:A picture.jpg", "https://commons/a")}, {"2": 5.0}, root=P)
        seeded = F.Claims({"4": yt(4, "BOXEDVID001", "A picture, slowly", pics=hx)}, {"4": 20.0}, root=P)
        pool = F.Claims({}, {}, root=P)
        pool.pic_add(F.clip_pics(mp4))
        return (hx and cl.pic_seen(F.clip_pics(mp4)) and not cl.pic_seen(F.clip_pics(lbox))
                and not seeded.photo("https://openverse/a-copy", copy_of(A, os.path.join(d, "a_copy.jpg")))
                and seeded.photo("https://x/b", B)
                and not pool.photo("https://commons/a", A, pool="p01.jpg")
                and not seeded.pic_seen(hx) and not pool.pic_seen(F.clip_pics(mp4)))
    check("the claims: a photo on screen refuses the clip with it inside its bars (Claims.pic_seen); a used clip's pictures "
          "(its entry's 'pics', seeded from sources.json) refuse the same photo from another site, never another photo; once a "
          "clip with it is used, the subject pool's own photo of it is refused too; a clip's inside is never compared with "
          "another clip's (the code review: moving film inside bars - dark underwater scenes - falls within PIC_BITS)", claims)


# ============================================================================================ 2. a soft miss's new clip
def part2():
    print("2. a soft miss's new clip passes every gate check the first fetch runs (no exemption from the searches)")
    P = os.path.join("projects", "sm1")
    os.makedirs(os.path.join(P, "media"))
    q = lambda *x: list(x)
    shots = [{"id": 1, "queries": q("Snowball Earth frozen globe"), "must_show": "Snowball Earth: the whole globe frozen in ice"},
             {"id": 2, "queries": q("Stargate control room screens"), "must_show": "the Stargate control room"},
             {"id": 3, "queries": q("newspaper front page 1881"), "must_show": "a newspaper headline about the railroad"},
             {"id": 4, "queries": q("Dickinsonia fossil"), "must_show": "a Dickinsonia fossil"},
             {"id": 5, "kind": "image", "queries": q("Charnia fossil"), "must_show": "a Charnia fossil"},
             {"id": 6, "queries": q("White Sea cliffs Russia"), "must_show": "the White Sea cliffs in Russia"},
             {"id": 7, "kind": "image", "queries": q("Learjet 60 cruise flight"), "must_show": "Learjet 60 in high-altitude cruise flight"},
             # footage round 3, gap 3: two scores both under gate.NEAR_ZERO are a tie
             {"id": 8, "queries": q("Charnia frond fossil"), "must_show": "a Charnia frond fossil"},
             {"id": 9, "queries": q("Spriggina fossil"), "must_show": "a Spriggina fossil"},
             {"id": 10, "queries": q("Kimberella fossil"), "must_show": "a Kimberella fossil"}]
    for k, s in enumerate(shots):
        s.setdefault("kind", "video"); s["start"] = k * 5.0
    reg = {"1": yt(1, "OLDICE00001", "How Volcanoes Froze the Earth (Twice)", "PBS Eons"),
           "2": yt(2, "OLDROOM0002", "a server room", "Someone"),
           "3": yt(3, "OLDPAPER003", "old papers", "Someone"),
           "4": yt(4, "OLDFOSSIL04", "a fossil", "Someone"),
           "5": pic(5, "wikimedia", "File:Charnia fossil old.jpg", "https://commons/charnia-old"),
           "6": yt(6, "OLDDOVER006", "White Cliffs of Dover | England", "Drone 45"),
           "7": pic(7, "wikimedia", "File:Learjet 60 on the ramp.jpg", "https://commons/lj-ramp"),
           "8": yt(8, "OLDFROND008", "a fern frond", "Someone"),
           "9": yt(9, "OLDSPRIG009", "a worm", "Someone"),
           "10": yt(10, "OLDKIMBE010", "a slug", "Someone")}
    for k, b in (("1", "OLD1"), ("2", "OLD2"), ("3", "OLD3"), ("4", "OLD4"), ("5", "OLD5"), ("6", "OLD6"), ("7", "OLD7"),
                 ("8", "OLD8"), ("9", "OLD9"), ("10", "OLD10")):
        body(os.path.join(P, reg[k]["file"]), b)
    jw(os.path.join(P, "plan.json"), {"subject": "Ediacaran biota", "shots": shots})
    jw(os.path.join(P, "sources.json"), reg)
    jw(os.path.join(P, "words.json"), {"duration": 40.0, "words": W("one two three four five six seven eight nine ten " * 8),
                                       "language": "en"})   # (an English video, as transcribe writes it: these placeholder words
    #                                                         alone are no language studio.vlang knows - '', not English, 2026-11-16)
    misses_of(P, reg, [(1, "soft", "a few ice floes on open water, not a globe frozen in ice", "the whole Earth frozen", ["Snowball Earth globe"]),
                       (2, "soft", "a generic server room, not the Stargate control room", "the control room", ["Stargate control room"]),
                       (3, "soft", "old papers, not a newspaper headline", "a newspaper headline", ["newspaper headline 1881"]),
                       (4, "soft", "a museum cast, not a fossil", "a Dickinsonia fossil", ["Dickinsonia fossil rock"]),
                       (5, "soft", "a drawing of Charnia, not a fossil", "a Charnia fossil", ["Charnia fossil photo"]),
                       (6, "hard", "the White Cliffs of Dover in England (another place)", "the White Sea cliffs", ["White Sea cliffs"]),
                       (7, "soft", "a Learjet 60 on the ramp, not in flight", "a Learjet 60 in cruise flight", ["Learjet 60 in flight"]),
                       (8, "soft", "a fern frond, not a Charnia fossil", "a Charnia frond fossil", ["Charnia frond"]),
                       (9, "soft", "a worm, not a Spriggina fossil", "a Spriggina fossil", ["Spriggina fossil"]),
                       (10, "soft", "a sea slug, not a Kimberella fossil", "a Kimberella fossil", ["Kimberella fossil"])])
    SC.clear()
    SC.update({"OLD1": 0.08, "OLD2": 0.2, "OLD3": 0.2, "OLD4": 0.2, "OLD5": 0.2, "OLD6": 0.2, "OLD7": 0.2,
               "CAPTION NEW1": 0.0827, "CAPTION NEW2": 0.6, "CAPTION NEW3": 0.6, "CLEAN NEW4": 0.6, "GRAPHIC NEW5": 0.6, "CAPTION NEW6": 0.6,
               "GRAPHIC POOL7": 0.6,
               "OLD8": 0.001, "CLEAN NEW8": 0.003, "OLD9": 0.001, "CLEAN NEW9": 0.02, "OLD10": 0.30, "CLEAN NEW10": 0.20})
    table = {(1, 1): (yt(1, "y4kSfXfxu7s", "When Earth Froze Over: Snowball Earth", "Strata to Stars"), "CAPTION NEW1"),
             (1, 2): (yt(2, "NEWROOM0002", "Stargate control room tour", "Someone"), "CAPTION NEW2"),
             (1, 3): (yt(3, "NEWPAPER003", "1881 newspaper front page", "Someone"), "CAPTION NEW3"),
             (1, 4): (yt(4, "NEWFOSSIL04", "Dickinsonia fossil close up", "Someone"), "CLEAN NEW4"),
             (1, 5): (pic(5, "openverse", "Charnia drawing", "https://openverse/charnia"), "GRAPHIC NEW5"),
             (1, 6): (yt(6, "NEWWHITE006", "White Sea coast", "Someone"), "CAPTION NEW6"),
             (1, 7): (pic(7, "wikimedia", "File:Learjet 60 N60FG BWI MD1.jpg", "https://commons/lj60-n60fg", pool="p30.jpg",
                          query="subject photos", match=0.6), "GRAPHIC POOL7"),
             (1, 8): (yt(8, "NEWFROND008", "Charnia frond fossil", "Someone"), "CLEAN NEW8"),
             (1, 9): (yt(9, "NEWSPRIG009", "Spriggina fossil", "Someone"), "CLEAN NEW9"),
             (1, 10): (yt(10, "NEWKIMBE010", "Kimberella fossil", "Someone"), "CLEAN NEW10")}
    fakes_on()
    try:
        plan, reg2, out, calls = redo_with("sm1", table)
    finally:
        fakes_off()
    rb = lambda i: tag(os.path.join(P, reg2[str(i)]["file"]))
    check("shot 4 of the Ediacaran sample: a soft miss's new clip with a burnt-in caption bar is refused although it scores higher "
          "(0.083 > 0.08) - the soft clip stays", lambda: reg2["1"].get("kept") and rb(1) == "OLD1"
          and "soft miss keeps its old clip" in (reg2["1"].get("refused") or {}).get("why", ""))
    check("...the searches' words never exempt it (a search saying 'screens' switched the fetch's text checks off): refused",
          lambda: reg2["2"].get("kept") and rb(2) == "OLD2")
    check("...a line ABOUT text (its must_show: a newspaper headline) keeps a clip with text", lambda: reg2["3"]["id"] == "NEWPAPER003"
          and "refused" not in reg2["3"])
    check("...a clean clip that scores higher replaces the soft miss as before", lambda: reg2["4"]["id"] == "NEWFOSSIL04")
    check("...a picture the gate calls a flat graphic is refused for a soft miss (the old photo back)",
          lambda: reg2["5"].get("kept") and reg2["5"]["url"] == "https://commons/charnia-old")
    check("...but a SUBJECT-POOL photo gets no logo / flat-graphic test, as in the fetch (graphic_reason calls a Learjet 60 against "
          "a clear sky a flat graphic - the code review 2026-11-11): it replaces the soft miss",
          lambda: reg2["7"].get("pool") == "p30.jpg" and not reg2["7"].get("kept") and "refused" not in reg2["7"])
    check("...a HARD miss (another place) is judged as before - the fetch's own checks decided its new clip",
          lambda: reg2["6"]["id"] == "NEWWHITE006")
    check("...a refused YouTube clip is searched once more, its video avoided (never a 3rd time)",
          lambda: len(calls) == 2 and set(calls[1][-1].split(",")) == {"1", "2"} and "y4kSfXfxu7s" in
          next(s for s in plan["shots"] if s["id"] == 1).get("avoid", []))
    # footage round 3, gap 3: the guard compared two near-zero scores - 0.000 < 0.001 refused a photo, 0.003 > 0.001 passed: noise
    check(f"gap 3: a soft miss's new clip at 0.003 over an old clip at 0.001 (both under gate.NEAR_ZERO) is a tie - refused, the "
          f"old clip back ({(reg2['8'].get('refused') or {}).get('why', '')[:70]})",
          lambda: reg2["8"].get("kept") and rb(8) == "OLD8"
          and "neither it nor the old clip shows the line" in (reg2["8"].get("refused") or {}).get("why", ""))
    check("...0.02 over 0.001 is better: the new clip stays", lambda: reg2["9"]["id"] == "NEWSPRIG009" and "refused" not in reg2["9"])
    check("...0.20 under 0.30 is refused as before (it scores lower)", lambda: reg2["10"].get("kept") and rb(10) == "OLD10"
          and "scores lower than the old clip" in (reg2["10"].get("refused") or {}).get("why", ""))

    # the redo's memory of what the first fetch refused (rejected.jsonl): round 2's reasons too - the fetch leaves a video refused
    # for burnt-in text or as a 3D render for the rest of its run (set_bad overlay / slide), so the redo avoids it before any try
    # (the code review 2026-11-11: the Stargate redo spent 2 of shot 4's 8 tries on the render video the first fetch had refused)
    print("2b. the redo's memory of the first fetch's refusals")
    P = os.path.join("projects", "rj1")
    os.makedirs(P)
    rows = [("uUZVJEKM_EI@138", "a 3D render / architectural visualisation, not real footage (picture check: render 0.080 vs wanted 0.003)"),
            ("CLS3GLrI6xE@184", "burnt-in text / logo (x 80%-90%, y 87%-91% of the frame: the same letters in every frame, 1.31 vs 0.40 "
                                "around them)"),
            ("STILLCRED01@12", "burnt-in caption / credit on a still picture (a line of letters along its top edge, x 10%-60%, y 2%-6% "
                               "of the frame)"),
            ("CHANLOGO001@30", "another channel's logo / watermark burnt in (top-right at 560,20 60x30 of 640 px, strokes 0.31)"),
            ("WEAKPIC0001@40", "picture does not show 'Historic downtown Abilene street' (match 0.001)")]
    with open(os.path.join(P, "rejected.jsonl"), "w", encoding="utf-8") as fh:
        for src, why in rows:
            fh.write(json.dumps({"shot": "4", "source": src, "reason": why}) + "\n")
    mem = R._rejected_videos(P)
    check(f"a 3D render -> 'slide', burnt-in text / logo, a still's credit line and a channel's mark -> 'overlay'; a weak picture is "
          f"no verdict ({ {k: sorted(v) for k, v in mem.items()} })",
          lambda: mem.get("uUZVJEKM_EI") == {"slide"} and mem.get("CLS3GLrI6xE") == {"overlay"} and mem.get("STILLCRED01") == {"overlay"}
          and mem.get("CHANLOGO001") == {"overlay"} and "WEAKPIC0001" not in mem)
    import inspect, re
    starts = re.findall(r'return \(?f?"([^"{]+)', inspect.getsource(G.overlay_reason))
    render = re.findall(r'f"(a 3D render[^"{]*)', inspect.getsource(G.slide_prob))
    check(f"every reason gate.overlay_reason gives starts with one of gate.OVERLAY_WHY, slide_prob's render refusal with "
          f"gate.RENDER_WHY - the list the redo reads them back by ({len(starts)} overlay reasons)",
          lambda: len(starts) >= 4 and all(x.startswith(G.OVERLAY_WHY) for x in starts) and render
          and all(x.startswith(G.RENDER_WHY) for x in render))
    # footage round 3, batch 9: the redo path's stricter passes (gate.overlay_more) give their reasons the same starts - the redo's
    # channel-ban / film-mark tests and the first fetch's set_bad read them by these words
    more_src = inspect.getsource(SAVED["overlay_more"]) if SAVED.get("overlay_more") else ""
    starts_m = re.findall(r'return \(?f?"([^"{]+)', more_src)
    check(f"...and every reason gate.overlay_more gives ({len(starts_m)} reasons)",
          lambda: len(starts_m) >= 4 and all(x.startswith(G.OVERLAY_WHY) for x in starts_m))

    # footage round 3, gap 3: ONE near-zero rule for the guard and fetch's old-clip bars (gate.soft_worse). The tie's direction
    # (a near-zero tie keeps the old clip) is the mapper's proposal - not decided: it sits next to gap 19, Papa Tahibou TALL's call
    print("2c. two near-zero picture-check scores are a tie (gate.soft_worse)")
    tt = [((0.000, 0.001), True), ((0.003, 0.001), True), ((0.0049, 0.004), True), ((0.02, 0.001), False), ((0.05, 0.08), True),
          ((0.08, 0.08), False), ((None, 0.1), False), ((0.1, None), False)]
    check("gate.soft_worse(new, old): lower = worse, both under NEAR_ZERO = a tie (the old clip stays), None = no test - "
          + ", ".join(f"{a}->{w}" for a, w in tt), lambda: all(G.soft_worse(*a) is w for a, w in tt))
    check("...gate.NEAR_ZERO is fetch.LOW_MATCH ('shows nothing of the line')", lambda: G.NEAR_ZERO == F.LOW_MATCH)
    old_ = ({"platform": "youtube", "id": "OLDNEAR0001", "match": 0.001}, "")
    sh_ = {"id": 1, "must_show": "a Charnia frond fossil", "queries": ["Charnia frond fossil"], "miss": "soft"}
    check("...fetch's closest clip agrees with the guard: 0.003 over an old 0.001 is no better (not used), 0.02 is",
          lambda: F._old_beats(old_, False, 0.003, sh_) and not F._old_beats(old_, False, 0.02, sh_))


# ============================================================================================ 3. an empty shot
def part3():
    print("3. an empty shot: the searches a reviewer would write, the subject's own films first")
    shots = sg_shots()
    plan = {"subject": "Stargate Abilene", "any_license": True, "topic": True, "shots": shots}
    S = sorted(shots, key=lambda x: x["start"])
    end = {x["id"]: (S[k + 1]["start"] if k + 1 < len(S) else x["start"] + 8) for k, x in enumerate(S)}
    check("'This is Abilene, a city of ...' (must_show 'Abilene, Texas seen from above'): 'Abilene Texas' (the town with the state "
          "the plan puts it in) and its must_show", lambda: R._empty_searches(plan, shots[1], SGW, end[2])
          == ["Abilene Texas", "Abilene Texas seen from above"])
    check("'Here, OpenAI will train ... machines run by Oracle': its names with the video's setting ('OpenAI Oracle Abilene') and "
          "its must_show", lambda: R._empty_searches(plan, shots[6], SGW, end[7])
          == ["OpenAI Oracle Abilene", "OpenAI and Oracle servers at Stargate Abilene"])
    # a must_show that cleans to one word is no search either (the code review 2026-11-11: 21 footage shots on this PC - 'Part',
    # 'Learjet', 'NTSB', 'Pacific', 'Earth', 'subscribe' - would have searched that bare word first)
    t2, t3 = at(EDW, "When the ice"), at(EDW, "Oxygen built up")

    def one_word():
        out = []
        for ms in ("Pacific", "Part", "Texas drone footage"):
            sh = [{"id": 1, "start": 0.0, "kind": "video", "must_show": "Snowball Earth", "queries": ["Snowball Earth"]},
                  {"id": 2, "start": t2, "kind": "video", "must_show": ms, "queries": ["ocean waves footage"]},
                  {"id": 3, "start": t3, "kind": "video", "must_show": "x", "queries": ["x"]}]
            out.append(R._empty_searches({"subject": "Ediacaran biota", "shots": sh}, sh[1], EDW, t3))
        print(f"       (one-word must_shows 'Pacific', 'Part', 'Texas drone footage' -> {out})")
        return all(len(q.split()) >= 2 for o in out for q in o) and out[0] == [] and out[1] == []
    check("an empty shot whose must_show is one word ('Pacific', 'Part', 'Texas drone footage' -> 'Texas'): no one-word search - "
          "nothing written, its old searches reworded as before", one_word)
    P = os.path.join("projects", "em1")
    os.makedirs(os.path.join(P, "media"))
    jw(os.path.join(P, "plan.json"), plan)
    jw(os.path.join(P, "words.json"), {"duration": SGW[-1]["e"] + 0.5, "words": SGW})
    reg = {str(s["id"]): {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0} for s in shots[1:2]}
    jw(os.path.join(P, "sources.json"), reg)
    jw(os.path.join(P, "review", "misses.json"), [{"id": 2, "ok": False, "severity": "hard", "problem": "no footage",
                                                   "fix": "Abilene, Texas seen from above", "queries": [], "batch": "", "route": "redo"}])
    quiet(R.redo, "em1", None, fetch=False)
    s2 = next(s for s in jl(os.path.join(P, "plan.json"))["shots"] if s["id"] == 2)
    q2 = s2["queries"]
    # footage round 3, gap 17: its old searches found nothing clean already - their " b-roll" / " drone footage" / " stock footage 4k"
    # rewordings took 2 of the 4 search turns (1 shot fixed in 8, QA): only the new searches, every try theirs
    check(f"the redo of the empty shot searches ONLY them - never its exhausted old searches with stock words ({q2})",
          lambda: q2 == ["Abilene Texas", "Abilene Texas seen from above"] and not any(x.endswith(R.SUFFIXES) for x in q2))
    check("...the round is still counted (s['tried'] == 1: requery ran)", lambda: s2.get("tried") == 1)

    def redo_q(slug, plan_, reg_, row):
        Pq = os.path.join("projects", slug)
        os.makedirs(os.path.join(Pq, "media"), exist_ok=True)
        jw(os.path.join(Pq, "plan.json"), plan_)
        jw(os.path.join(Pq, "words.json"), {"duration": SGW[-1]["e"] + 0.5, "words": SGW})
        for e_ in reg_.values():
            if e_.get("file"):
                open(os.path.join(Pq, e_["file"]), "wb").write(b"OLD" + b"\0" * 64)
        jw(os.path.join(Pq, "sources.json"), reg_)
        jw(os.path.join(Pq, "review", "misses.json"), [row])
        quiet(R.redo, slug, None, fetch=False)
        return next(s for s in jl(os.path.join(Pq, "plan.json"))["shots"] if s["id"] == row["id"])["queries"]
    nofoot = {"id": 2, "ok": False, "severity": "hard", "problem": "no footage", "fix": "x", "queries": [], "batch": "", "route": "redo"}
    qa = redo_q("em1a", dict(plan, archive=True), reg, nofoot)
    check(f"...an archive video's empty shot keeps its period rewordings after the new searches ({qa})",
          lambda: qa[:2] == ["Abilene Texas", "Abilene Texas seen from above"] and any(x.endswith(R.ARCHIVE_SUFFIXES) for x in qa[2:]))
    sh1 = [{"id": 1, "start": 0.0, "kind": "video", "must_show": "Snowball Earth", "queries": ["Snowball Earth"]},
           {"id": 2, "start": t2, "kind": "video", "must_show": "Part", "queries": ["ocean waves footage"]},
           {"id": 3, "start": t3, "kind": "video", "must_show": "x", "queries": ["x"]}]
    Pe = os.path.join("projects", "em1b")
    os.makedirs(Pe, exist_ok=True)
    jw(os.path.join(Pe, "words.json"), {"duration": EDW[-1]["e"] + 0.5, "words": EDW})
    jw(os.path.join(Pe, "plan.json"), {"subject": "Ediacaran biota", "shots": sh1})
    jw(os.path.join(Pe, "sources.json"), {"2": {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0}})
    jw(os.path.join(Pe, "review", "misses.json"), [nofoot])
    quiet(R.redo, "em1b", None, fetch=False)
    qn = next(s for s in jl(os.path.join(Pe, "plan.json"))["shots"] if s["id"] == 2)["queries"]
    check(f"...an empty shot whose line names nothing (must_show 'Part': no new search) keeps its old searches reworded ({qn})",
          lambda: qn and all(x.endswith(R.SUFFIXES) for x in qn))
    qf = redo_q("em1c", plan, {"2": {"platform": "youtube", "id": "OLDCLIP0002", "title": "a city", "file": "media/shot_2.mp4",
                                     "from": 1.0, "to": 7.0, "kind": "video", "query": "q"}},
                dict(nofoot, severity="soft", problem="another city", queries=["Abilene Texas aerial"]))
    check(f"...a shot WITH a clip (a soft miss): the reviewer's searches, then its old ones reworded - as before ({qf[:3]})",
          lambda: qf[0] == "Abilene Texas aerial" and any(x.endswith(R.SUFFIXES) for x in qf[1:]))
    # footage round 3, gap 17's 2nd half (critic J, with gap 12's species phrase): a lower-case species gives no name (name_runs),
    # so an empty shot of a wildlife video searched its must_show only - now also the line's species phrase, "<modifiers> <head>"
    SHW = W("Off the coast of South Africa, the ocean explodes. Around the islands, a hammerhead school circles the reef at dawn. "
            "The tiger shark, with its striped back, eats almost anything.")
    # (no must_show nor word says "great white shark": on the Gemini path plan "subject_full" is the only place the head word comes
    # from - the round 3 review: this check passed with that read deleted)
    shs = [{"id": 1, "start": 0.0, "kind": "video", "must_show": "Great white breaching off South Africa",
            "queries": ["great white shark breaching"]},
           {"id": 2, "start": at(SHW, "Around the islands,"), "kind": "video", "must_show": "hammerheads circling a reef",
            "queries": ["hammerhead shark school reef"]},
           {"id": 3, "start": at(SHW, "The tiger shark,"), "kind": "video", "must_show": "x", "queries": ["x"]}]

    def sh_q(plan_):
        try:
            return R._empty_searches(plan_, plan_["shots"][1], SHW, plan_["shots"][2]["start"])
        except Exception as e:                                  # noqa: BLE001 - (an old review: a FAIL, never a crash)
            return [f"error {e.__class__.__name__}"]
    q_ag = sh_q({"subject": "Great White Shark", "any_license": True, "shots": shs})
    q_gm = sh_q({"subject": "Great White", "subject_full": "Great White Shark", "shots": shs})
    q_nf = sh_q({"subject": "Great White", "shots": shs})
    check(f"gap 17 + 12: 'Around the islands, a hammerhead school circles the reef' (must_show 'hammerheads circling a reef'): its "
          f"must_show AND the line's species phrase 'hammerhead shark' ({q_ag}) - the Gemini planner's cut 'Great White' too ({q_gm}), "
          f"never without plan subject_full ({q_nf}: no head word anywhere)",
          lambda: q_ag == ["hammerheads circling a reef", "hammerhead shark"] and q_gm == q_ag
          and q_nf == ["hammerheads circling a reef"])
    Ps = os.path.join("projects", "em1s")
    os.makedirs(os.path.join(Ps, "media"), exist_ok=True)
    jw(os.path.join(Ps, "plan.json"), {"subject": "Great White Shark", "any_license": True, "shots": [dict(x) for x in shs]})
    jw(os.path.join(Ps, "words.json"), {"duration": SHW[-1]["e"] + 0.5, "words": SHW})
    jw(os.path.join(Ps, "sources.json"), {"2": {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0}})
    jw(os.path.join(Ps, "review", "misses.json"), [nofoot])
    quiet(R.redo, "em1s", None, fetch=False)
    qs_ = next(s for s in jl(os.path.join(Ps, "plan.json"))["shots"] if s["id"] == 2)["queries"]
    check(f"...the redo of that empty shot searches them, every try theirs (no stock-suffixed old search; the 6-search cap: {qs_})",
          lambda: qs_ == ["hammerheads circling a reef", "hammerhead shark"] and len(qs_) <= 6)

    # the fetch: an empty redo shot takes a subject film's take that shows its line, whatever its words name
    print("3b. the fetch of an empty redo shot")
    fslug = "em2"
    P = os.path.join("projects", fslug)
    os.makedirs(os.path.join(P, "media"))
    os.makedirs(os.path.join(P, "pool", "cat"))
    sh = sg_shots()
    sh[1]["miss"] = "hard"
    jw(os.path.join(P, "plan.json"), {"subject": "Stargate Abilene", "any_license": True, "topic": True, "photo_every": 0,
                                      "commentary": False, "shots": sh})
    jw(os.path.join(P, "words.json"), {"duration": SGW[-1]["e"] + 0.5, "words": SGW})
    jw(os.path.join(P, "sources.json"), {"2": {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0}})
    name = "sf_dnzxcYl4xYI"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x996633:size=1280x720:rate=30", "-t", "30",
                    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", os.path.join(P, "pool", name + ".mp4")], check=True)
    jw(os.path.join(P, "pool", "subject_films.json"), {"v": 1, "subject": "Stargate Abilene", "searched": ["Stargate Abilene"], "tries": 1,
                                                       "films": [{"id": "dnzxcYl4xYI", "name": name, "channel": "OpenAI",
                                                                  "title": "The Texas Town at the forefront of OpenAI's Stargate Project",
                                                                  "why": "its channel 'OpenAI' is a name the voice-over says",
                                                                  "duration": 159}]})
    th = []
    for j in range(2):
        p = os.path.join(P, "pool", "cat", f"t_{name}_{j}.jpg")
        Image.new("RGB", (240, 135), (150, 100, 60)).save(p)
        th.append(p)
    real_takes, real_search, real_dl = RU._film_takes, F._yt_search, F.yt_download
    RU._film_takes = lambda slug, n, min_len=3.2: [{"film": n, "a": 2.0, "e": 14.0, "th": th, "face": 0, "luma": 90, "dup": 0.0}]
    searched = []
    F._yt_search = lambda q, limit=8, cc=True, own_login=None: searched.append(q) or []
    F.yt_download = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("no download in this test"))
    fakes_on()
    G.score_pics_cached = lambda key, ims, texts: [0.7] * len(ims)
    G.score = lambda path, texts: 0.7
    real_head, real_qr = F.has_talking_head, F.has_qr
    F.has_talking_head, F.has_qr = (lambda p: False), (lambda p: False)
    try:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            cx = F._setup(fslug, redo=[2])
            si = next(i for i, s in enumerate(cx.plan["shots"]) if s["id"] == 2)
            e = F._do_shot(cx, si, cx.plan["shots"][si], F._Rt())
    finally:
        RU._film_takes, F._yt_search, F.yt_download = real_takes, real_search, real_dl
        F.has_talking_head, F.has_qr = real_head, real_qr
        fakes_off()
    check("'This is Abilene' (an empty shot of a redo - the line never says 'Stargate'): the subject film's take that shows it is "
          "tried first and taken, no YouTube search", lambda: (e or {}).get("film") == name and not searched)

    # ...a subject photo goes before its searches only when it clearly shows the line (fetch.POOL_SURE): the code review 2026-11-11
    # - Ediacaran shot 11's redo took a Cyclomedusa disc from the pool at 0.056 and none of the searches review._empty_searches
    # wrote ran; a weaker photo now waits for them, and the pool's fallback after the searches may still take it
    print("3c. the fetch of an empty redo shot: a subject photo before its searches only when it clearly shows the line")
    fslug = "em3"
    P = os.path.join("projects", fslug)
    os.makedirs(os.path.join(P, "media"))
    os.makedirs(os.path.join(P, "pool_photos"))
    picture(os.path.join(P, "pool_photos", "p19.jpg"), 19)
    sh = sg_shots()
    sh[1]["miss"] = "hard"
    jw(os.path.join(P, "plan.json"), {"subject": "Stargate Abilene", "any_license": True, "photo_every": 0, "commentary": False,
                                      "subject_films": False, "shots": sh})
    jw(os.path.join(P, "words.json"), {"duration": SGW[-1]["e"] + 0.5, "words": SGW})

    def empty_with_pool(match):
        jw(os.path.join(P, "sources.json"), {"2": {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0}})
        searched = []
        real_search, real_dl = F._yt_search, F.yt_download
        F._yt_search = lambda q, limit=8, cc=True, own_login=None: searched.append(q) or []
        F.yt_download = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("no download in this test"))
        fakes_on()
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                cx = F._setup(fslug, redo=[2])
                cx.pool = SP.Pool(fslug, [{"file": "p19.jpg", "title": "File:Abilene Texas from the air.jpg", "url": "https://commons/abi"}])
                cx.pool.score = lambda texts: {"p19.jpg": match}
                si = next(i for i, s in enumerate(cx.plan["shots"]) if s["id"] == 2)
                e = F._do_shot(cx, si, cx.plan["shots"][si], F._Rt())
        finally:
            F._yt_search, F.yt_download = real_search, real_dl
            fakes_off()
        lines = out.getvalue().splitlines()
        first = next((k for k, x in enumerate(lines) if "subject photo '" in x), None)
        yt1 = next((k for k, x in enumerate(lines) if " yt '" in x or "search '" in x), None)
        return e, searched, lines, first, yt1
    e, searched, lines, first, yt1 = empty_with_pool(0.056)
    check(f"a weak subject photo (match 0.056): the redo's searches run first ({searched[:2]}), and with nothing found the pool's "
          f"fallback after them takes the photo", lambda: searched and (e or {}).get("pool") == "p19.jpg"
          and first is not None and yt1 is not None and yt1 < first)
    e, searched, lines, first, yt1 = empty_with_pool(0.9)
    check("a subject photo that clearly shows the line (0.9): taken before any search - no YouTube search, and no line about "
          "searches that never run", lambda: (e or {}).get("pool") == "p19.jpg" and not searched
          and not any("name nothing of what the line names" in x for x in lines))


def part3d():
    print("3d. the review refused a subject film's take: its mark / an essay retires the film for the whole video, its captions "
          "never (footage round 3, gap 22)")
    name, fid = "sf_dnzxcYl4xYI", "dnzxcYl4xYI"
    src = os.path.join(TMP, "film3d.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x996633:size=1280x720:rate=30", "-t", "30",
                    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", src], check=True)

    def case(slug, problem):
        """shot 5 holds a take of the film, the review refused it for `problem`; R.redo (plan only), then the fetch of ANOTHER redo
        shot about the subject (8: racks inside a Stargate building) -> (the film's subject_films.json entry, shot 8's entry, the
        fetch's lines, the redo's console)"""
        P = os.path.join("projects", slug)
        os.makedirs(os.path.join(P, "media")); os.makedirs(os.path.join(P, "pool", "cat"))
        shutil.copy(src, os.path.join(P, "pool", name + ".mp4"))
        jw(os.path.join(P, "plan.json"), {"subject": "Stargate Abilene", "any_license": True, "topic": True, "photo_every": 0,
                                          "commentary": False, "shots": sg_shots()})
        jw(os.path.join(P, "words.json"), {"duration": SGW[-1]["e"] + 0.5, "words": SGW})
        jw(os.path.join(P, "pool", "subject_films.json"), {"v": 1, "subject": "Stargate Abilene", "searched": ["Stargate Abilene"],
                                                           "tries": 1, "films": [{"id": fid, "name": name, "channel": "OpenAI",
                                                                                  "title": "The Texas Town at the forefront of OpenAI's "
                                                                                           "Stargate Project", "duration": 159,
                                                                                  "why": "its channel 'OpenAI' is a name the voice-over says"}]})
        reg = {"5": dict(yt(5, fid, "The Texas Town at the forefront of OpenAI's Stargate Project", "OpenAI"), **{
            "from": 3.0, "to": 9.0, "query": "subject films", "film": name, "take": [2.0, 14.0]})}
        body(os.path.join(P, reg["5"]["file"]), "OLDFILM5")
        jw(os.path.join(P, "sources.json"), reg)
        misses_of(P, reg, [(5, "hard", problem, "the Stargate buildings under construction", ["Stargate Abilene construction aerial"])])
        _, said = quiet(R.redo, slug, None, fetch=False)
        th = {}
        for a, e_ in ((2.0, 14.0), (16.0, 28.0)):
            th[a] = []
            for j in range(2):
                p = os.path.join(P, "pool", "cat", f"t_{name}_{a}_{j}.jpg")
                Image.new("RGB", (240, 135), (150, 100, 60)).save(p)
                th[a].append(p)
        real_takes, real_search, real_dl = RU._film_takes, F._yt_search, F.yt_download
        RU._film_takes = lambda slug_, n, min_len=3.2: [{"film": n, "a": a, "e": e_, "th": th[a], "face": 0, "luma": 90, "dup": 0.0}
                                                        for a, e_ in ((2.0, 14.0), (16.0, 28.0))]
        F._yt_search = lambda q, limit=8, cc=True, own_login=None: []
        F.yt_download = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("no download in this test"))
        fakes_on()
        G.score_pics_cached = lambda key, ims, texts: [0.7] * len(ims)
        G.score = lambda path, texts: 0.7
        real_head, real_qr = F.has_talking_head, F.has_qr
        F.has_talking_head, F.has_qr = (lambda p: False), (lambda p: False)
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                cx = F._setup(slug, redo=[8])
                si = next(i for i, s in enumerate(cx.plan["shots"]) if s["id"] == 8)
                e8 = F._do_shot(cx, si, cx.plan["shots"][si], F._Rt())
        finally:
            RU._film_takes, F._yt_search, F.yt_download = real_takes, real_search, real_dl
            F.has_talking_head, F.has_qr = real_head, real_qr
            fakes_off()
        f = (jl(os.path.join(P, "pool", "subject_films.json"))["films"] or [{}])[0]
        return f, e8 or {}, out.getvalue().splitlines(), said
    f, e8, lines, said = case("fr1", "the Stargate site, but a see-through drone company mark in the corner")
    check(f"a film take refused for 'a see-through drone company mark in the corner': the film is retired in "
          f"pool/subject_films.json (by review) and the redo says so ({str(f.get('bad'))[:70]})",
          lambda: f.get("bad_by") == "review" and "drone company mark" in str(f.get("bad"))
          and "left out for the whole video" in said)
    check("...another redo shot about the subject (8) gets no take of it - the fetch's log says why (was: its other take, the "
          "geography sample's shot 9)", lambda: e8.get("film") != name and any(name in x and "left out" in x for x in lines))
    f, e8, lines, said = case("fr2", "a video essay with its narrator graphics, not the Stargate site")
    check("...refused as another creator's video essay: retired too, shot 8 gets no take of it",
          lambda: f.get("bad_by") == "review" and e8.get("film") != name)
    f, e8, lines, said = case("fr3", "burnt-in subtitles over the Stargate site")
    check(f"...refused for burnt-in subtitles (one take's): NOT retired - shot 8 gets the film's other take ({e8.get('take')})",
          lambda: not f.get("bad") and e8.get("film") == name and e8.get("take") == [16.0, 28.0])


def part3e():
    print("3e. the review refused ONE TAKE of a subject film (a presenter, captions): that shot avoids the take, never the film - its "
          "other take is cut on this PC (footage round 3, gap 21)")
    name, fid = "sf_dnzxcYl4xYI", "dnzxcYl4xYI"
    src = os.path.join(TMP, "film3e.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x996633:size=1280x720:rate=30", "-t", "30",
                    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", src], check=True)
    title = "The Texas Town at the forefront of OpenAI's Stargate Project"

    last = {}

    def case(slug, problem, film=True, fetch=True, then_refused=None, scores=(0.9, 0.9, 0.6, 0.6), hit_b=False, hits=(),
             sev="hard"):
        """shot 5 holds take [2, 14] of the film (film=False: the same upload as a SEARCH hit; hit_b: another video B - a later
        round, both takes refused on shot 5 before), the review refused it for `problem` (sev); R.redo (plan only) - then_refused =
        a take the redo check refused afterwards (avoid_takes, the old take put back: _redo_check) -, then the fetch of shot 5
        itself (hits: what every search finds, scores: the takes' picture scores) -> (plan shot 5, the plan, the film's
        subject_films.json entry, shot 5's new entry, the searches it made); last = its console lines and the videos it downloaded"""
        P = os.path.join("projects", slug)
        os.makedirs(os.path.join(P, "media")); os.makedirs(os.path.join(P, "pool", "cat"))
        shutil.copy(src, os.path.join(P, "pool", name + ".mp4"))
        shots_ = sg_shots()
        if hit_b:
            next(s_ for s_ in shots_ if s_["id"] == 5)["avoid_takes"] = [{"id": fid, "take": [2.0, 14.0]},
                                                                        {"id": fid, "take": [16.0, 28.0]}]
        jw(os.path.join(P, "plan.json"), {"subject": "Stargate Abilene", "any_license": True, "topic": True, "photo_every": 0,
                                          "commentary": False, "shots": shots_})
        jw(os.path.join(P, "words.json"), {"duration": SGW[-1]["e"] + 0.5, "words": SGW})
        jw(os.path.join(P, "pool", "subject_films.json"), {"v": 1, "subject": "Stargate Abilene", "searched": ["Stargate Abilene"],
                                                           "tries": 1, "films": [{"id": fid, "name": name, "channel": "OpenAI",
                                                                                  "title": title, "duration": 159,
                                                                                  "why": "its channel 'OpenAI' is a name the voice-over says"}]})
        e5 = yt(5, "NEWHITBBBB1", "Abilene drone flight", "Drone Co") if hit_b else yt(5, fid, title, "OpenAI")
        if film and not hit_b:
            e5.update({"from": 3.0, "to": 9.0, "query": "subject films", "film": name, "take": [2.0, 14.0]})
        reg = {"5": e5}
        body(os.path.join(P, reg["5"]["file"]), "OLDFILM5")
        jw(os.path.join(P, "sources.json"), reg)
        misses_of(P, reg, [(5, sev, problem, "the Stargate buildings under construction", ["Stargate Abilene construction aerial"])])
        quiet(R.redo, slug, None, fetch=False)
        if then_refused:                                    # (_redo_check refused the redo's new take: avoid_takes, old take back)
            R._avoid_add(os.path.join(P, "plan.json"), 5, [], [], None, [{"id": fid, "take": list(then_refused)}])
        plan = jl(os.path.join(P, "plan.json"))
        s5 = next(s for s in plan["shots"] if s["id"] == 5)
        if not fetch:
            return s5, plan, (jl(os.path.join(P, "pool", "subject_films.json"))["films"] or [{}])[0], {}, []
        th = {}
        for a, e_ in ((2.0, 14.0), (16.0, 28.0)):
            th[a] = []
            for j in range(2):
                p = os.path.join(P, "pool", "cat", f"t_{name}_{a}_{j}.jpg")
                Image.new("RGB", (240, 135), (150, 100, 60)).save(p)
                th[a].append(p)
        real_takes, real_search, real_dl = RU._film_takes, F._yt_search, F.yt_download
        RU._film_takes = lambda slug_, n, min_len=3.2: [{"film": n, "a": a, "e": e_, "th": th[a], "face": 0, "luma": 90, "dup": 0.0}
                                                        for a, e_ in ((2.0, 14.0), (16.0, 28.0))]
        searched, tried = [], []
        F._yt_search = lambda q, limit=8, cc=True, own_login=None: searched.append(q) or [dict(h) for h in hits]
        F.yt_download = lambda vid, *a, **k: tried.append(vid) or (_ for _ in ()).throw(RuntimeError("no download in this test"))
        fakes_on()
        G.score_pics_cached = lambda key, ims, texts: list(scores)
        G.score = lambda path, texts: 0.7
        real_head, real_qr = F.has_talking_head, F.has_qr
        F.has_talking_head, F.has_qr = (lambda p: False), (lambda p: False)
        out, new5 = io.StringIO(), None
        try:
            with contextlib.redirect_stdout(out):
                cx = F._setup(slug, redo=[5])
                si = next(i for i, s in enumerate(cx.plan["shots"]) if s["id"] == 5)
                new5 = F._do_shot(cx, si, cx.plan["shots"][si], F._Rt())
        except RuntimeError as e:                           # (a download tried: the fake refuses it - `tried` says which)
            if "no download in this test" not in str(e):
                raise
        finally:
            RU._film_takes, F._yt_search, F.yt_download = real_takes, real_search, real_dl
            F.has_talking_head, F.has_qr = real_head, real_qr
            fakes_off()
        last.update(lines=out.getvalue().splitlines(), tried=tried)
        return s5, plan, (jl(os.path.join(P, "pool", "subject_films.json"))["films"] or [{}])[0], new5 or {}, searched
    s5, plan, f, new5, searched = case("tk1", "a TV presenter talking to the camera in front of the Stargate site")
    check(f"a film take refused for 'a TV presenter talking to the camera': shot 5 avoids THAT TAKE (avoid_takes "
          f"{s5.get('avoid_takes')}), not the film (avoid {s5.get('avoid')}); one face refusal counted, the film not retired "
          f"({f.get('refused')})",
          lambda: s5.get("avoid_takes") == [{"id": fid, "take": [2.0, 14.0]}] and fid not in (s5.get("avoid") or [])
          and (s5.get("miss_why") or {}).get("take") == [2.0, 14.0] and f.get("refused") == {"face": 1} and not f.get("bad"))
    # (the refused take [2, 14] scores best here, but it is the shot's own old take: Claims holds it until a new clip wins, so it
    # is "held" - the avoid_takes skip in _film_pick is what tk5 below tests)
    check(f"...the fetch of shot 5 cuts the film's OTHER take on this PC (take {new5.get('take')}) - its own old take no longer blocks "
          f"the film for itself (Claims), the old take itself stays held although it scores best - no YouTube search ({searched})",
          lambda: new5.get("film") == name and new5.get("take") == [16.0, 28.0] and not searched)
    # (the redo's fetch cut take [16, 28]; the redo check refused it on the 1-of-5 face rule - avoid_takes - and searched once
    # more: Claims holds only the put-back [2, 14] then, so [16, 28] is free again and scores best - only the skip refuses it)
    s5, plan, f, new5, searched = case("tk5", "a TV presenter talking to the camera in front of the Stargate site",
                                       then_refused=(16.0, 28.0), scores=(0.6, 0.6, 0.9, 0.9))
    check(f"...the once-more fetch never cuts the take the redo check refused (avoid_takes), although it scores best (take "
          f"{new5.get('take')}, {[x for x in last['lines'] if 'refused on this shot before' in x][:1]})",
          lambda: new5.get("take") != [16.0, 28.0] and any("2 refused on this shot before" in x for x in last["lines"]))
    s5, plan, f, new5, searched = case("tk2", "burnt-in subtitles over the Stargate site")
    own, wide = R._mark_chans(plan)
    check(f"a film take refused for its burnt-in subtitles: that take only, and NO channel ban - 'OpenAI' nowhere in avoid_channels, "
          f"_mark_chans derives none ({own}, {wide}) - shot 5 gets the other take ({new5.get('take')})",
          lambda: s5.get("avoid_takes") == [{"id": fid, "take": [2.0, 14.0]}] and not s5.get("avoid_channels")
          and not plan.get("avoid_channels") and not own and not wide and new5.get("take") == [16.0, 28.0])
    s5l, _, fl, _, _ = case("tk3", "the Stargate site, but the drone company's logo is burnt in at the corner", fetch=False)
    s5s, _, fs, _, _ = case("tk4", "a TV presenter talking to the camera in front of the Stargate site", film=False, fetch=False)
    check(f"...the whole video stays banned for a mark (the film retired too: {str(fl.get('bad'))[:50]}) and for a search hit's presenter "
          f"verdict (kinds {(s5s.get('miss_why') or {}).get('kinds')}, avoid {s5s.get('avoid')})",
          lambda: fid in (s5l.get("avoid") or []) and not s5l.get("avoid_takes") and fl.get("bad_by") == "review"
          and (s5s.get("miss_why") or {}).get("kinds") == ["presenter"] and fid in (s5s.get("avoid") or [])
          and not s5s.get("avoid_takes") and not fs.get("refused"))
    # (a later round: both takes of the film were refused on shot 5, its redo gave it a search hit B, and the review refused B for a
    # generic view: its searches find the film's own upload - the search path once took it and could cut inside a refused take)
    hit = {"id": fid, "title": title, "channel": "OpenAI", "duration": 159}
    s5b, _, _, new5b, searched_b = case("tk6", "a generic aerial of the plains, not the construction", hit_b=True, hits=[hit])
    check(f"a film with a take the review refused on this shot is never a search download there (A -> B -> A): its upload "
          f"found by {len(searched_b)} search(es), not tried ({last['tried']}); B avoided ({s5b.get('avoid')})",
          lambda: searched_b and fid not in last["tried"] and "NEWHITBBBB1" in (s5b.get("avoid") or [])
          and fid not in (s5b.get("avoid") or []))
    # (gap 21 with gap 14(d): only a HARD verdict on a take counts toward FILM_REFUSE - two soft "another species" verdicts on two
    # shots' takes ban those takes, never retire the film)
    s5x, _, fx, _, _ = case("tk7", "another species: a hammerhead school, not the site", fetch=False, sev="soft")
    P7 = os.path.join("projects", "tk7")
    reg7 = jl(os.path.join(P7, "sources.json"))
    e9 = {**reg7["5"], "take": [16.0, 28.0], "from": 17.0, "to": 23.0, "file": "media/shot_8.mp4"}
    body(os.path.join(P7, e9["file"]), "OLDFILM8")
    jw(os.path.join(P7, "sources.json"), {**reg7, "8": e9})
    plan7 = jl(os.path.join(P7, "plan.json"))
    s9 = next(s_ for s_ in plan7["shots"] if s_["id"] == 8)
    s9["miss"] = "soft"
    R._verdict(plan7, s9, {"problem": "a different species (tiger shark) at the site", "fix": "the site"}, e9, P7)
    fx2 = (jl(os.path.join(P7, "pool", "subject_films.json"))["films"] or [{}])[0]
    check(f"two SOFT species verdicts on two takes of the film: each take banned ({s5x.get('avoid_takes')}, miss_why take "
          f"{(s9.get('miss_why') or {}).get('take')}) - none counted toward FILM_REFUSE, the film not retired ({fx2.get('refused')}, "
          f"{fx2.get('bad')})", lambda: s5x.get("avoid_takes") == [{"id": fid, "take": [2.0, 14.0]}]
          and (s9.get("miss_why") or {}).get("take") == [16.0, 28.0] and not fx.get("refused") and not fx2.get("refused")
          and not fx2.get("bad"))
    # (a verdict left from an earlier round - kinds 'presenter' on a search hit, no "take" - and a hand `studio.fetch <slug> 5`
    # later, the shot holding a film take now: _redo_keep bans the whole film as before, never only that take)
    P8 = os.path.join("projects", "tk8")
    os.makedirs(os.path.join(P8, "pool"))
    shutil.copy(src, os.path.join(P8, "pool", name + ".mp4"))
    ftake = {"platform": "youtube", "id": fid, "title": title, "channel": "OpenAI", "kind": "video", "film": name,
             "take": [16.0, 28.0], "from": 17.0, "to": 23.0}
    stale = {"id": 5, "kind": "video", "miss": "hard", "miss_why": {"kinds": ["presenter"], "problem": "a TV presenter talking"}}
    fresh = {"id": 6, "kind": "video", "miss": "hard", "miss_why": {"kinds": ["presenter"], "problem": "a TV presenter talking",
                                                                    "take": [16.0, 28.0]}}
    cx8 = types.SimpleNamespace(plan={"shots": [stale, fresh]}, reg={"5": dict(ftake), "6": dict(ftake)}, root=P8,
                                media=os.path.join(P8, "media"), prev={})
    F._redo_keep(cx8, [5, 6])
    check(f"a verdict left from an earlier round (no 'take' of this clip) bans the whole film for a hand redo ({stale.get('avoid')}, "
          f"{stale.get('avoid_takes')}); one _verdict marked for THIS take bans the take only ({fresh.get('avoid_takes')})",
          lambda: stale.get("avoid") == [fid] and not stale.get("avoid_takes")
          and fresh.get("avoid_takes") == [{"id": fid, "take": [16.0, 28.0]}] and not fresh.get("avoid"))


# ============================================================================================ 4. the try budget
CFG = {"hits": {}, "score": {}, "tries": [], "searched": [], "limits": []}
# part 7: the windows downloaded (video, start), the videos / (video, start) windows cut everywhere / there, the windows whose
# download fails once, and the seconds each download takes on the fake clock (a number, or try number -> seconds); pre = a cut
# window is refused by the raw window's precheck (Refused("cut") out of yt_download - the reproduction's own path) instead of the
# clip check after its re-encode; slide = the videos the pixel slide test calls slide-like
CFG.update(wins=[], cut=set(), fail=set(), dl_s=0, pre=False, slide=set(), winx=[], pat=None)
CLK = [0.0]                                                     # the fake clock fetch._shot_clock reads (part 7)


def setup_env():
    """temp .env / .lanes / progress / cookies: the member's own settings and projects are never read or written"""
    netproxy.ENV_FILE = os.path.join(TMP, ".env")
    netproxy.LANE_DIR = os.path.join(TMP, ".lanes")
    os.makedirs(netproxy.LANE_DIR, exist_ok=True)
    open(netproxy.ENV_FILE, "w").write("")
    progress.ROOT = TMP
    F.COOKIES_TXT = os.path.join(TMP, "cookies.txt")
    F.SEARCH_GAP_S = 0.01


def setup_shot_fakes():
    dummy = set()

    def fake_search(q, limit=8, cc=True, own_login=None):
        CFG["searched"].append(q)
        CFG["limits"].append(limit)                             # (gap 16: the hits one search asks for - YouTube gives that many)
        return [dict(h) for h in CFG["hits"].get(q, [])][:limit]

    def fake_dl(vid, dest, start, dur, total=0, tell=None):
        CFG["tries"].append(vid)
        CFG["wins"].append((vid, round(start)))
        CFG["winx"].append((vid, round(start, 2), round(dur, 2)))   # (the exact window downloaded: its start and length + EXTRA)
        s = CFG["dl_s"]
        CLK[0] += s(len(CFG["tries"])) if callable(s) else s    # (this try's seconds on the fake clock)
        if (vid, round(start)) in CFG["fail"]:                  # (a download that fails once: the next one of it works)
            CFG["fail"].discard((vid, round(start)))
            raise RuntimeError("HTTP Error 503: Service Unavailable")
        if CFG["pre"] and (vid in CFG["cut"] or (vid, round(start)) in CFG["cut"]):
            # the raw window's precheck ("seen before cutting it") - the reproduction's own path; pat = its scan (_cut_pattern)
            p = CFG["pat"](vid, start) if callable(CFG.get("pat")) else CFG.get("pat")
            raise F.Refused("cut", 0.0, dict(p)) if p else F.Refused("cut")
        open(dest, "wb").write(b"\0" * 5000)
        dummy.add(os.path.abspath(dest))
        return {"title": vid, "uploader": "x", "license": None}
    real_probe = F._probe
    F._probe = lambda p: (1920, 1080, 60.0) if os.path.abspath(p) in dummy else real_probe(p)
    F._yt_search, F.yt_download = fake_search, fake_dl
    F._lookup = lambda vid: {"id": vid, "formats": []}
    cut = lambda: bool(CFG["wins"]) and (CFG["wins"][-1][0] in CFG["cut"] or CFG["wins"][-1] in CFG["cut"])
    F.clean_offset = lambda path, need, have: None if cut() else 0.0
    F.edge_offset = lambda path, need, have, play=None: None if cut() else 0.0   # (commentary: a trailer's clean edges)
    F._shot_clock = lambda: CLK[0]                              # (an older fetch.py has no shot clock: set, never read)
    F.has_qr = lambda p: False
    F.has_talking_head = lambda p: False
    F.wiki_image = lambda q, dest, subject=None, line="", refuse=None: None
    F.openverse_image = lambda q, dest, min_w=900, exclude=None, subject=None, line="", refuse=None: None
    F.web_image = lambda *a, **k: None
    F.web_screenshot = lambda *a, **k: None
    F.STOCK_DIR = os.path.join(TMP, "nostock")
    os.makedirs(F.STOCK_DIR, exist_ok=True)
    fakes_on()
    G.score = lambda path, texts: CFG["score"].get(CFG["tries"][-1] if CFG["tries"] else "", 0.5)
    G.overlay_reason = lambda path, lt="": None


def run_shot(slug, sid, hits, score):
    CFG.update(hits=hits, score=score)
    CFG["tries"].clear(); CFG["searched"].clear(); CFG["wins"].clear(); CFG["limits"].clear(); CFG["winx"].clear()
    CLK[0] = 0.0
    F._NOHD.clear()
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        cx = F._setup(slug)
        si = next(i for i, s in enumerate(cx.plan["shots"]) if s["id"] == sid)
        e = F._do_shot(cx, si, cx.plan["shots"][si], F._Rt())
    return e, out.getvalue().splitlines()


def project(slug, words, shots, subject, **keys):
    P = os.path.join("projects", slug)
    shutil.rmtree(P, ignore_errors=True)
    os.makedirs(P)
    jw(os.path.join(P, "words.json"), {"duration": words[-1]["e"] + 0.5, "words": words})
    jw(os.path.join(P, "plan.json"), {"subject": subject, "photo_every": 0, "commentary": False, "shots": shots, **keys})


def part4():
    print("4. the try budget: a search naming nothing of the line goes last, its hits must name the line")
    H = lambda vid, title, d=400: {"id": vid, "title": title, "channel": "Some channel", "duration": d}
    t7 = at(EDW, "What appeared next")
    shot = lambda qs: [{"id": 1, "start": 0.0, "kind": "video", "must_show": "Snowball Earth: the whole globe frozen in ice",
                        "queries": ["Snowball Earth"]},
                       {"id": 7, "start": t7, "kind": "video", "must_show": "Ediacaran biota fossils on a rock surface", "queries": qs},
                       {"id": 8, "start": at(EDW, "Charnia looked like"), "kind": "video", "must_show": "x", "queries": ["x"]}]
    qn1, qg, qn2 = "Ediacaran biota fossils footage", "polished stone slab close up", "Ediacaran fossil rock"
    project("bud1", EDW, shot([qn1, qg, qn2]), "Ediacaran biota", any_license=True, topic=True)
    hits = {qn1: [H("named1aaaaa", "Ediacaran biota fossils in the field"), H("named1bbbbb", "Ediacaran fossils at Mistaken Point")],
            qg: [H("polishaaaaa", "Polished stone slab macro"), H("mudrockaaaa", "Mud Rocks FULL of Fossils, a polished stone slab")],
            qn2: [H("named2aaaaa", "Ediacaran fossil rock outcrop"), H("named2bbbbb", "Ediacaran fossil rock at Nilpena")]}
    score = {"named1aaaaa": 0.006, "named1bbbbb": 0.006, "named2aaaaa": 0.006, "named2bbbbb": 0.9, "polishaaaaa": 0.9, "mudrockaaaa": 0.9}
    e, lines = run_shot("bud1", 7, hits, score)
    check(f"Ediacaran shot 7: both Ediacaran searches go before the planner's generic one - the clip comes from them, the generic "
          f"search's hits are never tried ({CFG['tries']})", lambda: (e or {}).get("id") == "named2bbbbb"
          and CFG["tries"] == ["named1aaaaa", "named1bbbbb", "named2aaaaa", "named2bbbbb"])
    check("...the console says which search names nothing of the line and goes last",
          lambda: any("name nothing of what the line names" in x and qg in x for x in lines))
    e, lines = run_shot("bud1", 7, {qg: hits[qg]}, score)
    check(f"...when the named searches find nothing, the generic one runs - a hit naming no word of the line (its must_show / its "
          f"words) is dropped: the fossil clip, not 'Polished stone slab macro' ({CFG['tries']})",
          lambda: (e or {}).get("id") == "mudrockaaaa" and "polishaaaaa" not in CFG["tries"]
          and any("no word of the line in title" in x for x in lines))
    # a named search's 2nd turn comes before the generic search
    qn3 = "Ediacaran biota fossil site"
    project("bud2", EDW, shot([qn1, qg, qn2, qn3]), "Ediacaran biota", any_license=True, topic=True)
    many = [H(f"n1v{k}aaaaaaa", f"Ediacaran biota fossils {k}") for k in range(6)]
    sc2 = {h["id"]: 0.006 for h in many}
    sc2.update({"n2v0aaaaaaa": 0.006, "n3v0aaaaaaa": 0.006, "mudrockaaaa": 0.9})
    e, lines = run_shot("bud2", 7, {qn1: many, qg: hits[qg][1:], qn2: [H("n2v0aaaaaaa", "Ediacaran fossil rock A")],
                                    qn3: [H("n3v0aaaaaaa", "Ediacaran biota fossil site B")]}, sc2)
    check(f"...a named search's hits it had no share for come back BEFORE the generic search: the 8 tries go to the Ediacaran "
          f"searches - its first share, the two other named searches, then its 2nd turn ({CFG['tries']})",
          lambda: len(CFG["tries"]) == F.MAX_TRIES and "mudrockaaaa" not in CFG["tries"]
          and CFG["tries"][:6] == [f"n1v{k}aaaaaaa" for k in range(4)] + ["n2v0aaaaaaa", "n3v0aaaaaaa"]
          and all(v.startswith("n1v") for v in CFG["tries"][6:]))
    # a line that names nothing: its searches as before (order, hits)
    project("bud3", EDW, [{"id": 5, "start": at(EDW, "Oxygen built up"), "kind": "video", "must_show": "Oxygen bubbles rising through deep "
                           "ocean water", "queries": ["oxygen bubbles deep ocean footage", "deep blue ocean underwater footage"]},
                          {"id": 6, "start": at(EDW, "What appeared next"), "kind": "video", "must_show": "x", "queries": ["x"]}],
            "Ediacaran biota", any_license=True, topic=True)
    e, lines = run_shot("bud3", 5, {"oxygen bubbles deep ocean footage": [H("bubbleaaaaa", "Oxygen bubbles deep ocean")],
                                    "deep blue ocean underwater footage": [H("bluesea0000", "Deep blue ocean underwater")]},
                        {"bubbleaaaaa": 0.006, "bluesea0000": 0.9})
    check("a line that names nothing (the oxygen line): its searches keep their order and their hits",
          lambda: CFG["tries"] == ["bubbleaaaaa", "bluesea0000"] and (e or {}).get("id") == "bluesea0000"
          and not any("name nothing of what the line names" in x for x in lines))
    # footage round 3, gap 16: a search kept its first 8 hits - the shark sample's clean ones sat at ranks 9-10. YouTube's first
    # results page carries 16 (measured on this PC: 8 / 16 / 20 hits = one request each): the shot loop asks for SEARCH_HITS
    project("bud16", EDW, shot([qn1]), "Ediacaran biota", any_license=True, topic=True)
    trl = [H(f"trailer{k}aaaa", f"Ediacaran biota fossils {k} | Official Trailer") for k in range(8)]
    rest = [H(f"rank{k:02d}aaaaa", f"Ediacaran biota fossils on rock {k}") for k in range(8, 12)]
    e, lines = run_shot("bud16", 7, {qn1: trl + rest}, {h["id"]: 0.9 for h in rest})
    check(f"gap 16: the shot loop's search asks for fetch.SEARCH_HITS = {getattr(F, 'SEARCH_HITS', '-')} hits ({CFG['limits']}) - "
          f"one results page", lambda: CFG["limits"] and set(CFG["limits"]) == {F.SEARCH_HITS} and F.SEARCH_HITS >= 16)
    check(f"...its first 8 hits all refused by their titles (trailers): rank 9 is tried and taken ({CFG['tries']})",
          lambda: CFG["tries"][:1] == ["rank08aaaaa"] and (e or {}).get("id") == "rank08aaaaa")
    # ...and the search-ahead of several lanes (_Ahead) asks for the same lists: searches.json serves both
    saved = netproxy.using, netproxy.check, netproxy.others_waiting, netproxy.release
    netproxy.using = lambda lane, swap=False, what="": contextlib.nullcontext()
    netproxy.check, netproxy.others_waiting, netproxy.release = (lambda: False), (lambda: False), (lambda lane: None)
    CFG["hits"], CFG["limits"] = {"ahead query": rest}, []
    try:
        a = F._Ahead([(0, ("ahead query", False))], "selftest")
        a._run({"n": 2, "label": "selftest lane"})
    finally:
        netproxy.using, netproxy.check, netproxy.others_waiting, netproxy.release = saved
    check(f"...the search-ahead on another lane asks for the same SEARCH_HITS ({CFG['limits']})",
          lambda: CFG["limits"] == [F.SEARCH_HITS] and ("ahead query", False) in a.res)


# ============================================================================================ 4b. before any download
def part4b():
    print("4b. before any download: the review's channel bans (gap 15) and a broadcaster's re-upload (gap 10)")
    Hc = lambda vid, title, ch, d=400: {"id": vid, "title": title, "channel": ch, "duration": d}
    q = "Ediacaran fossil rock"
    ts = [at(EDW, "What appeared next"), at(EDW, "Charnia looked like"), at(EDW, "Oxygen built up")]
    ts.sort()

    def plan_shots(bans=(), ms="Ediacaran biota fossils on a rock surface"):
        sh = [{"id": 7 + k, "start": t, "kind": "video", "must_show": ms if k == 0 else "Ediacaran biota fossils on a rock surface",
               "queries": [q]} for k, t in enumerate(ts)]
        for s in sh:
            if s["id"] in bans:
                s["avoid_channels"] = ["Fox Business"]
        return sh
    fox = [Hc("foxbiz00001", "Ediacaran fossil rock outcrop", "Fox Business"), Hc("clean000001", "Ediacaran fossil rock at Nilpena", "Paleo Walks")]
    sc = {"foxbiz00001": 0.9, "clean000001": 0.9}
    project("ban1", EDW, plan_shots(bans=(7,)), "Ediacaran biota", any_license=True, topic=True)
    e, lines = run_shot("ban1", 7, {q: fox}, sc)
    check(f"a shot whose clip the review refused for Fox Business's burnt-in mark: that channel's NEXT upload is dropped before any "
          f"download - the clean hit is tried ({CFG['tries']})", lambda: CFG["tries"] == ["clean000001"] and (e or {}).get("id") == "clean000001")
    check("...the search line says so (dropped: 1 channel refused by the review for a burnt-in mark)",
          lambda: any("dropped:" in x and "1 channel refused by the review for a burnt-in mark" in x for x in lines))
    e, lines = run_shot("ban1", 8, {q: fox}, sc)
    check(f"...another shot of the video still tries it - one shot's mark bans a channel there only (MARK_SHOTS) ({CFG['tries']})",
          lambda: CFG["tries"][:1] == ["foxbiz00001"])
    project("ban2", EDW, plan_shots(bans=(7, 9)), "Ediacaran biota", any_license=True, topic=True)
    e, lines = run_shot("ban2", 8, {q: fox}, sc)
    check(f"...refused so on {R.MARK_SHOTS} shots: dropped on every shot ({CFG['tries']})", lambda: CFG["tries"] == ["clean000001"])
    project("ban3", EDW, plan_shots(), "Ediacaran biota", any_license=True, topic=True)
    e, lines = run_shot("ban3", 7, {q: fox}, sc)
    check(f"...a plan with no verdict: the same tries as before ({CFG['tries']})",
          lambda: CFG["tries"][:1] == ["foxbiz00001"] and not any("channel refused by the review" in x for x in lines))
    p_ = {"shots": plan_shots(bans=(7,))}
    po = {"shots": [dict(s, avoid_channels=["Marvel Entertainment"]) if s.get("avoid_channels") else s for s in plan_shots(bans=(7,))]}
    check("...a commentary video (2026-11-18 review): a channel the review refused for a mark is banned too - never an official "
          "channel (its own logo on every upload); review._mark_chans' keys otherwise",
          lambda: F._chan_bans(types.SimpleNamespace(plan=p_, com=True), p_["shots"][0]) == {"foxbusiness"}
          and F._chan_bans(types.SimpleNamespace(plan=po, com=True), po["shots"][0]) == set()
          and F._chan_bans(types.SimpleNamespace(plan=p_, com=False), p_["shots"][0]) == {"foxbusiness"}
          and F._chan_bans(types.SimpleNamespace(plan=p_, com=False), p_["shots"][1]) == set())
    # gap 10: a broadcaster's / its show's title on someone else's channel - a re-upload, refused before any download
    bbc = [Hc("reupbbc0001", "Ediacaran fossil rock | BBC Earth", "Fossil Clips HD"), Hc("clean000001", "Ediacaran fossil rock at Nilpena", "Paleo Walks")]
    sc = {"reupbbc0001": 0.9, "clean000001": 0.9}
    project("reup1", EDW, plan_shots(), "Ediacaran biota", any_license=True, topic=True)
    e, lines = run_shot("reup1", 7, {q: bbc}, sc)
    check(f"'Ediacaran fossil rock | BBC Earth' uploaded by another channel: a re-upload, never downloaded ({CFG['tries']})",
          lambda: CFG["tries"] == ["clean000001"] and any("dropped:" in x and "1 a re-upload" in x for x in lines))
    e, lines = run_shot("reup1", 7, {q: [dict(bbc[0], channel="BBC Earth"), bbc[1]]}, sc)
    check(f"...the broadcaster's own upload is tried as before ({CFG['tries']})", lambda: CFG["tries"][:1] == ["reupbbc0001"])
    project("reup2", EDW, plan_shots(ms="the BBC filmed these Ediacaran fossils on a rock surface"), "Ediacaran biota", any_license=True,
            topic=True)
    e, lines = run_shot("reup2", 7, {q: bbc}, sc)
    check(f"...on any line: a line naming the broadcaster (its must_show: 'the BBC filmed ...') does not keep it - that exemption is "
          f"Papa Tahibou TALL's call ({CFG['tries']})", lambda: CFG["tries"] == ["clean000001"])
    project("reup3", EDW, [dict(s, queries=[q + " BBC Earth"]) for s in plan_shots()], "Ediacaran biota", any_license=True, topic=True)
    e, lines = run_shot("reup3", 7, {q + " BBC Earth": bbc}, sc)
    check(f"...nor a SEARCH naming it (member report 2026-11-10: a search's words never exempt) ({CFG['tries']})",
          lambda: CFG["tries"] == ["clean000001"])


# ============================================================================================ 4c. a soft redo's photo picks
def part4c():
    print("4c. a soft redo shot's photo picks take the old clip's score as their bar (gap 18, with gap 3's near-zero tie)")
    t5, t6 = at(EDW, "What appeared next"), at(EDW, "Charnia looked like")
    PH = []                                                      # (picture hash, its picture-check score): a photo by its CONTENT
    real_score = G.score                                         # (_pool_pick re-encodes it - another file, the same picture)

    def score(path, texts):
        t = tag(path)
        if t in SC:
            return SC[t]
        h = F.pic_hash(path)
        hit = next((v for ph, v in PH if h is not None and F.same_pic(h, ph)), "none")
        return hit if hit != "none" else CFG["score"].get(CFG["tries"][-1] if CFG["tries"] else "", 0.5)
    G.score = score

    def soft_project(slug, kind="image", miss="soft", old_sc=0.30):
        """a redo shot 5 whose old clip (tag OLD5) scores old_sc for its words"""
        P = os.path.join("projects", slug)
        shutil.rmtree(P, ignore_errors=True)
        os.makedirs(os.path.join(P, "pool_photos"))
        sh = [{"id": 5, "start": t5, "kind": kind, "must_show": "Ediacaran biota fossils on a rock surface",
               "queries": ["Ediacaran biota fossils"], "miss": miss},
              {"id": 6, "start": t6, "kind": "video", "must_show": "x", "queries": ["x"]}]
        jw(os.path.join(P, "words.json"), {"duration": EDW[-1]["e"] + 0.5, "words": EDW})
        jw(os.path.join(P, "plan.json"), {"subject": "Ediacaran biota", "any_license": True, "photo_every": 0, "commentary": False,
                                          "shots": sh})
        old = (pic(5, "wikimedia", "File:Ediacaran old.jpg", "https://commons/ediacaran-old") if kind == "image" else
               yt(5, "OLDVIDEO005", "an old clip", "Someone"))
        body(os.path.join(P, old["file"]), "OLD5")
        jw(os.path.join(P, "sources.json"), {"5": old})
        SC["OLD5"] = old_sc
        PH.clear()
        photos = []
        for k in (1, 2):
            picture(os.path.join(P, "pool_photos", f"p0{k}.jpg"), 40 + k)
            photos.append({"file": f"p0{k}.jpg", "title": f"File:Ediacaran fossil {k}.jpg", "url": f"https://commons/p0{k}"})
        return P, photos

    def redo_shot(slug, photos=None, pscore=None, hits=None, clip_sc=None):
        CFG.update(hits=hits or {}, score=clip_sc or {})
        CFG["tries"].clear(); CFG["searched"].clear(); CFG["limits"].clear()
        F._NOHD.clear(); F._OLD_SC.clear()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            cx = F._setup(slug, redo=[5])
            if photos:
                cx.pool = SP.Pool(slug, photos)
                cx.pool.score = lambda texts: dict(pscore)
            si = next(i for i, s in enumerate(cx.plan["shots"]) if s["id"] == 5)
            e = F._do_shot(cx, si, cx.plan["shots"][si], F._Rt())
        return e, out.getvalue().splitlines(), cx, si
    barred = lambda lines, what: [x for x in lines if what in x and "no better than the old clip" in x]
    try:
        # (a) the pool's best photo by its own score shows the line worse than the old clip: the next one
        P, photos = soft_project("ph1")
        PH[:] = [(F.pic_hash(os.path.join(P, "pool_photos", "p01.jpg")), 0.10), (F.pic_hash(os.path.join(P, "pool_photos", "p02.jpg")), 0.60)]
        e, lines, cx, si = redo_shot("ph1", photos, {"p01.jpg": 0.9, "p02.jpg": 0.6})
        rej = open(os.path.join(P, "rejected.jsonl"), encoding="utf-8").read() if os.path.exists(os.path.join(P, "rejected.jsonl")) else ""
        check(f"a soft redo's photo shot: the pool's first pick (0.100 for the line) is under the old clip's 0.300 - not used, given "
              f"back, the next photo (0.600) taken ({(e or {}).get('pool')})",
              lambda: (e or {}).get("pool") == "p02.jpg" and barred(lines, "Ediacaran fossil 1") and si not in cx.pool.used.get("p01.jpg", [])
              and "a soft redo's photo no better than the old clip" in rej)
        # (b) no photo beats it: the searches run, and with nothing better the old clip is kept
        P, photos = soft_project("ph2")
        PH[:] = [(F.pic_hash(os.path.join(P, "pool_photos", f"p0{k}.jpg")), 0.10) for k in (1, 2)]
        hits = {"Ediacaran biota fossils": [{"id": f"weakclip{k}aa", "title": f"Ediacaran biota fossils {k}", "channel": "c",
                                             "duration": 400} for k in range(3)]}
        e, lines, cx, si = redo_shot("ph2", photos, {"p01.jpg": 0.9, "p02.jpg": 0.6}, hits, {f"weakclip{k}aa": 0.001 for k in range(3)})
        check(f"...every photo under the old clip: no photo, its searches run ({CFG['searched'][:1]}), and nothing better found - "
              f"the old clip is kept", lambda: (e or {}).get("kept") and (e or {}).get("url") == "https://commons/ediacaran-old"
              and CFG["searched"] and len(barred(lines, "Ediacaran fossil")) >= 2)
        # (c) a HARD miss takes either
        P, photos = soft_project("ph3", miss="hard")
        PH[:] = [(F.pic_hash(os.path.join(P, "pool_photos", "p01.jpg")), 0.10), (F.pic_hash(os.path.join(P, "pool_photos", "p02.jpg")), 0.60)]
        e, lines, cx, si = redo_shot("ph3", photos, {"p01.jpg": 0.9, "p02.jpg": 0.6})
        check("...a HARD miss (another thing, a logo) has no bar: the pool's pick is taken as before",
              lambda: (e or {}).get("pool") == "p01.jpg" and not barred(lines, "Ediacaran fossil"))
        # (d) gap 3: near zero both sides is a tie
        P, photos = soft_project("ph4", old_sc=0.001)
        PH[:] = [(F.pic_hash(os.path.join(P, "pool_photos", "p01.jpg")), 0.003), (F.pic_hash(os.path.join(P, "pool_photos", "p02.jpg")), 0.02)]
        e, lines, cx, si = redo_shot("ph4", photos, {"p01.jpg": 0.9, "p02.jpg": 0.6})
        check("...an old clip at 0.001: a photo at 0.003 is a near-zero tie (not used), one at 0.02 is taken",
              lambda: (e or {}).get("pool") == "p02.jpg" and any("(match 0.003)" in x and "(match 0.001)" in x for x in barred(lines, "fossil 1")))
        # (e) no score (the picture check off / failed): taken
        P, photos = soft_project("ph5")
        PH[:] = [(F.pic_hash(os.path.join(P, "pool_photos", "p01.jpg")), None)]
        e, lines, cx, si = redo_shot("ph5", photos, {"p01.jpg": 0.9, "p02.jpg": 0.6})
        check("...a photo the picture check cannot score is taken (no test - as the guard)",
              lambda: (e or {}).get("pool") == "p01.jpg" and not barred(lines, "Ediacaran fossil"))
        # (f) a Commons pick (an image shot's own search) and the pool's fallback after LOW_STOP (a video shot)
        P, photos = soft_project("ph6")
        A, B = picture(os.path.join(TMP, "ph6_a.jpg"), 61), picture(os.path.join(TMP, "ph6_b.jpg"), 62)
        PH[:] = [(F.pic_hash(A), 0.10), (F.pic_hash(B), 0.60)]
        real_wiki, real_ov = F.wiki_image, F.openverse_image
        F.wiki_image = lambda q, dest, subject=None, line="", refuse=None: (shutil.copy(A, dest), {
            "title": "File:Ediacaran Commons A.jpg", "url": "https://commons/a", "license": "CC BY-SA 4.0"})[1]
        F.openverse_image = lambda q, dest, min_w=900, exclude=None, subject=None, line="", refuse=None: (shutil.copy(B, dest), {
            "title": "Ediacaran Openverse B", "url": "https://openverse/b", "license": "CC BY 2.0"})[1]
        try:
            e, lines, cx, si = redo_shot("ph6")
        finally:
            F.wiki_image, F.openverse_image = real_wiki, real_ov
        check(f"...an image shot's Commons pick (0.100) under the old clip: not used - the Openverse one (0.600) is "
              f"({(e or {}).get('platform')})", lambda: (e or {}).get("url") == "https://openverse/b"
              and barred(lines, "Ediacaran Commons A"))
        P, photos = soft_project("ph7", kind="video")
        PH[:] = [(F.pic_hash(os.path.join(P, "pool_photos", "p01.jpg")), 0.10)]
        e, lines, cx, si = redo_shot("ph7", photos[:1], {"p01.jpg": 0.9}, hits, {f"weakclip{k}aa": 0.001 for k in range(3)})
        check(f"...a video shot: {F.LOW_STOP} clips showing nothing of the line, then the pool's fallback - its photo (0.100) is "
              f"under the old clip too: the old clip is kept (Ediacaran shot 11's redo took a pool photo there)",
              lambda: (e or {}).get("kept") and (e or {}).get("id") == "OLDVIDEO005" and barred(lines, "Ediacaran fossil 1")
              and len(CFG["tries"]) == F.LOW_STOP)
    finally:
        G.score = real_score
        PH.clear()
        SC.pop("OLD5", None)


# ============================================================================================ 4d. batch 9 on the first fetch
def part4d():
    print("4d. footage round 3, batch 9: the stricter overlay passes (gate.overlay_more) run on the FIRST fetch only with "
          "YTA_GATE_EXP=1; the log-only face / species values (YuNet, SigLIP's presenter opinion, the own-species shares) never refuse")
    import cv2
    import numpy as np
    os.environ.pop("YTA_GATE_EXP", None)
    H = lambda vid, title, d=400: {"id": vid, "title": title, "channel": "Some channel", "duration": d}
    VW = W("The great white shark rules these waters. A great white breaches after a seal near the island. The tiger shark hunts "
           "the reef at night. Hammerhead sharks school in the open sea far from the coast.")
    q = "great white shark breach"
    shots = [{"id": 1, "start": 0.0, "kind": "video", "must_show": "a great white shark in the water", "queries": ["great white shark"]},
             {"id": 2, "start": at(VW, "A great white breaches"), "kind": "video", "must_show": "a great white breaching", "queries": [q]},
             {"id": 3, "start": at(VW, "The tiger shark hunts"), "kind": "video", "must_show": "a tiger shark on the reef",
              "queries": ["tiger shark reef"]}]
    project("exp1", VW, shots, "Great White Shark", any_license=True)
    hits = {q: [H("faintaaaaaa", "Great white shark breach 4K"), H("cleanaaaaaa", "Great white shark breaching a seal")]}
    sc = {"faintaaaaaa": 0.9, "cleanaaaaaa": 0.8}
    called = []

    def more(path, line_text="", hints=None):                 # (a mark only the stricter passes see on 'faint'; a log-only hint)
        called.append(CFG["tries"][-1])
        if hints is not None:
            hints.append("capleft: a line of letters at the bottom left in 3 of 5 frames")
        return ("another channel's logo / watermark burnt in (corner at 552,321 76x25 of 640 px, strokes 0.24; 4 of 5 frames)"
                if CFG["tries"][-1] == "faintaaaaaa" else None)
    saved_more = G.overlay_more
    G.overlay_more = more
    rows = lambda: [json.loads(x) for x in open(os.path.join("projects", "exp1", "rejected.jsonl"), encoding="utf-8")] \
        if os.path.exists(os.path.join("projects", "exp1", "rejected.jsonl")) else []
    try:
        e, lines = run_shot("exp1", 2, hits, sc)
        check(f"YTA_GATE_EXP unset: the first fetch as before - overlay_more never runs, the first clip is used ({CFG['tries']}, {called})",
              lambda: (e or {}).get("id") == "faintaaaaaa" and not called and "ovl_hint" not in (e or {}))
        open(netproxy.ENV_FILE, "w").write("YTA_GATE_EXP=0\n")
        e, lines = run_shot("exp1", 2, hits, sc)
        check("...YTA_GATE_EXP=0: the same", lambda: (e or {}).get("id") == "faintaaaaaa" and not called)
        open(netproxy.ENV_FILE, "w").write("YTA_GATE_EXP=1\n")          # (read through netproxy._get: the .env line, like every switch)
        e, lines = run_shot("exp1", 2, hits, sc)
        rr = [r for r in rows() if r.get("source", "").startswith("faintaaaaaa@")]
        check(f"YTA_GATE_EXP=1 in .env: overlay_more runs after overlay_reason - the faint mark is refused like any overlay (the next "
              f"video), its row says so (check 'overlay_more'); the clip used carries the log-only hint ({CFG['tries']}, "
              f"{(e or {}).get('ovl_hint')})",
              lambda: (e or {}).get("id") == "cleanaaaaaa" and CFG["tries"] == ["faintaaaaaa", "cleanaaaaaa"] and rr
              and rr[-1]["reason"].startswith("another channel's logo") and rr[-1].get("check") == "overlay_more"
              and (e or {}).get("ovl_hint") == ["capleft: a line of letters at the bottom left in 3 of 5 frames"])
    finally:
        open(netproxy.ENV_FILE, "w").write("")
        G.overlay_more = saved_more

    # the log-only values: YuNet's faces on the face check's own prefetched frames, SigLIP's presenter opinion and the own-species
    # shares from score()'s cached frame embeddings (faked here: a frontal face at one place in every frame, a presenter look 0.90,
    # a tiger shark on a great-white line) - each logged, none refuses
    class YN:                                                 # (cv2.FaceDetectorYN's detect: [x, y, w, h, 5 landmarks, score])
        def setInputSize(self, wh):
            pass

        def detect(self, img):
            return 1, np.array([[288, 100, 64, 80, 300, 130, 340, 130, 320, 150, 305, 165, 335, 165, 0.95]], np.float32)
    jpg = cv2.imencode(".jpg", np.full((360, 640, 3), 90, np.uint8))[1].tobytes()
    saved = (getattr(F, "_yunet", None), G.memo_dur, G.memo_jpg, getattr(F, "_pic_logits", None))
    F._yunet = lambda w, h: YN()
    G.memo_dur = lambda p: 6.0
    G.memo_jpg = lambda p, t, vf: jpg if vf == F.HEAD_VF else None
    F._pic_logits = lambda img, prompts: [[2.2 if ("presenter" in p or "anchor" in p) else 4.0 if "tiger" in p else -6.0
                                           for p in prompts]] * 2
    env0 = open(netproxy.ENV_FILE, encoding="utf-8").read() if os.path.exists(netproxy.ENV_FILE) else ""
    try:
        hits2 = {q: [H("weakpicaaaa", "Great white shark breach close"), H("logged00000", "Great white shark breaching")]}
        open(netproxy.ENV_FILE, "w").write("YTA_GATE_EXP=0\n")   # (switch off: no YuNet face log - ~0.35 s of processor a face clip)
        e0, _ = run_shot("exp1", 2, hits2, {"weakpicaaaa": 0.001, "logged00000": 0.9})
        open(netproxy.ENV_FILE, "w").write("YTA_GATE_EXP=1\n")
        e, lines = run_shot("exp1", 2, hits2, {"weakpicaaaa": 0.001, "logged00000": 0.9})
    finally:
        F._yunet, G.memo_dur, G.memo_jpg, F._pic_logits = saved
        open(netproxy.ENV_FILE, "w").write(env0)
    e0 = e0 or {}
    check("YTA_GATE_EXP off: the clip is used with NO YuNet face log (it costs processor time and decides nothing) - the presenter "
          "opinion and the species shares (cached embeddings) are still logged",
          lambda: e0.get("id") == "logged00000" and "face_yn" not in e0 and e0.get("face_p") is not None
          and (e0.get("species_share") or {}).get("other") == "tiger shark")
    e = e or {}
    sh = e.get("species_share") or {}
    rr = [r for r in rows() if r.get("source", "").startswith("weakpicaaaa@")]
    check(f"a frontal face at one place in 5 of 5 frames (YuNet's presenter rule), a presenter look 0.90, a tiger shark on a "
          f"great-white line: the clip is USED - logged in its sources.json entry, never a refusal ({e.get('face_yn', {}).get('hit')}, "
          f"{e.get('face_p')}, {sh.get('other')})",
          lambda: e.get("id") == "logged00000" and e["face_yn"]["hit"] is True and len(e["face_yn"]["f"]) == 5
          and abs(e["face_p"] - 0.9002) < 0.001 and sh.get("want") == "great white shark" and sh.get("other") == "tiger shark"
          and {"great white shark", "tiger shark", "hammerhead shark"} <= set(sh.get("shares") or {}))
    check("...and in the rejected.jsonl row of a clip refused for something else (its picture: match 0.001)",
          lambda: rr and "picture does not show" in rr[-1]["reason"] and rr[-1].get("face_p") and rr[-1].get("species_share")
          and rr[-1].get("face_yn"))


# ============================================================================================ 5. why no film fits
def part5():
    print("5. the subject films: one line says why none fits a shot")

    class Cx:
        pass
    cx = Cx()
    cx.com, cx.any_lic, cx.slug, cx.subj_word = False, True, "fl1", "stargate"
    cx.root = os.path.join("projects", "fl1"); cx.media = os.path.join(cx.root, "media")
    os.makedirs(cx.media, exist_ok=True)
    shots = sg_shots()
    S = shots
    for a, b in zip(S, S[1:]):
        a["end"] = b["start"]
    S[-1]["end"] = S[-1]["start"] + 6
    cx.plan, cx.words = {"subject": "Stargate Abilene", "shots": shots}, SGW
    im = Image.new("RGB", (240, 135), (90, 90, 90))
    cx.films = [{"id": "oyRJfRhVE1U", "name": "sf_oyRJfRhVE1U", "channel": "KTXS News", "title": "Political leaders tour Abilene's Stargate",
                 "src": "none.mp4", "why": "local", "takes": [{"a": 59.6, "e": 63.1, "ims": [im, im]}, {"a": 108.9, "e": 112.3, "ims": [im, im]},
                                                              {"a": 38.6, "e": 45.9, "ims": [im, im]}]}]
    cx.claims = F.Claims({}, {})
    s7 = shots[6]
    tok = cx.claims.reserve_take("6", "oyRJfRhVE1U", 1.0, 2.0, s7["start"] - 4.0)    # (shot 6 holds the film 4 s before shot 7)
    fakes_on()
    G.score_pics_cached = lambda key, ims, texts: [0.99] * len(ims)
    said = []
    try:
        e = F._film_pick(cx, 6, "7", s7, said.append)
    finally:
        fakes_off()
        cx.claims.release(tok)
    print("       " + (said[-1] if said else "(nothing said)"))
    check("Stargate shot 7 (OpenAI / Oracle): no take fits - one line says why (2 takes shorter than it needs, 1 held by the shot "
          "4 s before it)", lambda: e is None and said and said[-1].startswith("subject films: none fits this shot")
          and "shorter than" in said[-1] and "held by a shot within" in said[-1])
    # footage round 3, gap 15: _film_pick honours the review's channel bans too (it read only the shot's avoided ids): a film of a
    # channel the review refused for a burnt-in mark ON this shot is left out before any take is scored or cut
    s7b = dict(s7, avoid_channels=["KTXS News"])
    cx.plan = {"subject": "Stargate Abilene", "shots": [s7b if s is s7 else s for s in shots]}
    tok = cx.claims.reserve_take("6", "oyRJfRhVE1U", 1.0, 2.0, s7["start"] - 4.0)
    fakes_on()
    G.score_pics_cached = lambda key, ims, texts: [0.99] * len(ims)
    said = []
    try:
        e = F._film_pick(cx, 6, "7", s7b, said.append)
    finally:
        fakes_off()
        cx.claims.release(tok)
        cx.plan = {"subject": "Stargate Abilene", "shots": shots}
    print("       " + (said[-1] if said else "(nothing said)"))
    check("...the same shot after the review refused a KTXS News clip on it for a burnt-in mark: the KTXS film is left out before "
          "any take is scored (the line: 1 film avoided / left out, no take counted)",
          lambda: e is None and said and said[-1] == "subject films: none fits this shot - 1 film(s) avoided / left out")


# ============================================================================================ 6. the reproduced clips (for the record)
def part6():
    print("6. the reproduced clips (the md5-pinned fixtures; skipped when they are not on this PC)")
    # two real subject-pool photos of a Learjet 60 in flight (the delivered Learjet video's pool, "match 0.600"): the redo's soft-miss
    # guard keeps them, as the fetch's pool path does - graphic_reason calls a plane against a clear sky a flat graphic (the code
    # review 2026-11-11). The same picture found by a SEARCH still gets the logo / graphic test (the fetch's _no_logo)
    lj = [pinned(f"fixtures/fixup_r2/learjet-60-crash-the-5-quest-83ce/pool_photos/p{k}.jpg") for k in (30, 33)]
    if all(lj) and hasattr(R, "_fetch_checks"):
        line = ("Learjet 60 A little over one minute. That is how long the FAA says it took a Learjet 60 to fall Learjet 60 in "
                "high-altitude cruise flight")
        got = []
        for k, p in zip((30, 33), lj):
            tmp = os.path.join(TMP, f"lj_p{k}.jpg")
            shutil.copy(p, tmp)
            e = {"platform": "wikimedia", "kind": "image", "title": f"File:Learjet 60 {'N60FG' if k == 30 else 'C6-ROV'} BWI MD1.jpg",
                 "url": f"https://commons.wikimedia.org/wiki/p{k}", "query": "subject photos", "pool": f"p{k}.jpg", "match": 0.6}
            got.append((R._fetch_checks(tmp, e, line), G.graphic_reason(tmp, line)))
        for (why, gr), k in zip(got, (30, 33)):
            print(f"       p{k}: the guard on the pool photo -> {why or 'kept'}; graphic_reason on it -> {gr or 'a photo'}")
        check("the redo's soft-miss guard keeps both real Learjet 60 pool photos (no logo / graphic test on a pool photo)",
              lambda: all(why is None for why, _ in got))
    else:
        SKIP.append("6 (the Learjet pool photos are not on this PC)" if not all(lj) else "6 (this version has no _fetch_checks)")
        print("  skip  " + SKIP[-1][2:])
    clip = pinned("fixtures/redo_r2/zz-fl-ediacaran/media/shot_4.mp4")
    if not clip or not hasattr(R, "_fetch_checks"):
        SKIP.append("6 (the round-1 caption clip is not on this PC)" if not clip else "6 (this version has no _fetch_checks)")
        print("  skip  " + SKIP[-1][2:])
        return
    tmp = os.path.join(TMP, "shot_4.mp4")
    shutil.copy(clip, tmp)
    e = {"platform": "youtube", "kind": "video", "title": "When Earth Froze Over: Snowball Earth", "channel": "Strata to Stars"}
    why = R._fetch_checks(tmp, e, "Ediacaran biota Snowball Earth: the whole globe frozen in ice")
    print(f"       the gate on Ediacaran shot 4's redo pick (a photo with a burnt-in caption bar, bottom left): {why or 'passes'} - "
          f"(the soft-miss check calls the gate's own functions: it refuses this clip once the gate reads its caption)")
    check("...and the soft-miss guard refuses it - the gate's caption reading, called by the guard (the code review 2026-11-11: this "
          "check could not fail before)", lambda: bool(why) and why.startswith(G.OVERLAY_WHY))


# ============================================================================================ 7. one shot's refusals + its time
DD = ("Victor von Doom rules Latveria from a castle of stone. He hides his face behind a mask of iron. Every trailer shows him alone "
      "on a throne. Then the armour moves. Doctor Doom turns to the camera and the screen goes black.")
DDW = W(DD)


def part7():
    print("7. one shot's own refusals and its time (bug mwd4v4wl): no window twice, no video it left back, a time budget")
    T = lambda vid, title, d=150: {"id": vid, "title": title, "channel": "Marvel Entertainment", "channel_is_verified": True,
                                   "duration": d}
    H = lambda vid, title, d=400: {"id": vid, "title": title, "channel": "Some channel", "duration": d}
    tried_after = lambda vid, n: vid in CFG["tries"][[k for k, v in enumerate(CFG["tries"]) if v == vid][n - 1] + 1:]
    dup = lambda: [w for k, w in enumerate(CFG["wins"]) if w in CFG["wins"][:k]]
    try:
        # (a) commentary (the reproduction's shot 5): two official trailers cut at every window, three searches bring them back
        qa, qb, qc = "Doctor Doom official trailer", "Doctor Doom trailer scene", "Doctor Doom teaser trailer"
        com = lambda slug: project(slug, DDW, [{"id": 4, "start": 0.0, "kind": "video", "must_show": "Doctor Doom on his throne",
                                                "queries": ["Doctor Doom throne scene"]},
                                               {"id": 5, "start": at(DDW, "Then the armour"), "kind": "video",
                                                "must_show": "Doctor Doom in his armour", "queries": [qa, qb, qc]},
                                               {"id": 6, "start": at(DDW, "Doctor Doom turns"), "kind": "video", "must_show": "x",
                                                "queries": ["x"]}], "Doctor Doom", commentary=True)
        t1, t2 = T("QdBZY2fkU-0", "Doctor Doom | Official Trailer"), T("trailer2aaa", "Doctor Doom - Official Teaser Trailer", 120)
        t3 = T("trailer3aaa", "Doctor Doom | Official Trailer")
        s5, s6 = at(DDW, "Then the armour"), at(DDW, "Doctor Doom turns")
        w1, w2 = [round(s) for s in F.pick_starts(150, s6 - s5 + 1.5, [])[:2]]   # (the shot's first two windows of it)
        # each refusal path once (review 2026-11-12): the raw window's precheck ("seen before cutting it" - Refused out of the
        # download: every one of the reproduction's 46 refusals) and the clip check after the re-encode (a trailer's edges)
        for CFG["pre"] in (True, False):
            how = "the raw window's precheck" if CFG["pre"] else "the clip check"
            com("rf1")
            CFG["cut"] = {t1["id"], t2["id"]}
            e, lines = run_shot("rf1", 5, {qa: [t1], qb: [t1, t2], qc: [t2, t1]}, {})
            print(f"       tries ({how}): {CFG['wins']}")
            check(f"(a) a commentary shot whose official trailer windows are all refused for a cut ({how}) never downloads the "
                  f"same window twice ({dup() or 'none twice'})", lambda: CFG["wins"] and not dup())
            check(f"(a) ...and a trailer judged 'this video cuts too often for this shot' ({how}) never comes back through the "
                  "shot's later searches (one line says so, no try spent) - the shot falls back to a card",
                  lambda: CFG["tries"].count(t1["id"]) == 2 and not tried_after(t1["id"], 2) and CFG["tries"].count(t2["id"]) == 2
                  and any(t1["id"] in x and "left for this shot already" in x and "cuts too often" in x for x in lines)
                  and (e or {}).get("platform") == "none")
            # ...a window refused for a cut whose video comes back (its next window's download failed: a refused WINDOW, not a
            # video)
            com("rf1b")
            CFG["cut"], CFG["fail"] = {(t3["id"], w1)}, {(t3["id"], w2)}
            e, lines = run_shot("rf1b", 5, {qa: [t3], qb: [t3]}, {})
            print(f"       tries ({how}): {CFG['wins']}")
            check(f"(a) ...a trailer back through the next search (its 2nd window's download failed) skips its window refused for "
                  f"a cut ({how}: 'already refused for this shot', no try spent) and takes the next one ({CFG['wins']})",
                  lambda: CFG["wins"].count((t3["id"], w1)) == 1 and (e or {}).get("id") == t3["id"] and round(e["from"]) == w2
                  and any(t3["id"] in x and "already refused for this shot - no download" in x for x in lines))
            CFG["fail"] = set()

        # (b) footage: a short shot (no shorter take) - film A cut at every window, film B's pictures miss the line
        t7 = at(EDW, "What appeared next")
        qn1, qn2 = "Ediacaran biota fossils footage", "Ediacaran fossil rock"
        shots = [{"id": 1, "start": 0.0, "kind": "video", "must_show": "Snowball Earth", "queries": ["Snowball Earth"]},
                 {"id": 7, "start": t7, "kind": "video", "must_show": "Ediacaran biota fossils on a rock surface", "queries": [qn1, qn2]},
                 {"id": 8, "start": t7 + 2.0, "kind": "video", "must_show": "x", "queries": ["x"]}]
        a, b = H("cutfilmaaaa", "Ediacaran biota fossils in the field"), H("missfilmaaa", "Ediacaran fossil rock at Mistaken Point")
        b_left = lambda: (CFG["tries"].count(b["id"]) == 1     # (a picture miss leaves the VIDEO: never its 2nd window either)
                          and any(b["id"] in x and "already refused for this shot - no download" in x for x in lines))
        a_gone = lambda: (CFG["tries"].count(a["id"]) == 2 and not tried_after(a["id"], 2)
                          and any(a["id"] in x and "left for this shot already" in x for x in lines)
                          and (e or {}).get("id") == b["id"] and e.get("weak_match"))
        emb0 = G.clip_emb, G.score_emb
        try:
            # without and with the picture memory (review 2026-11-12): fakes_on keeps no frames (no picture model / memory off);
            # a PC with the picture model keeps them and main's _seen_skip re-scores B's window -> "picture already checked ->
            # trying another video", so the fix must leave B at that window too, never download its 2nd one
            for mem in (False, True):
                if mem:
                    G.clip_emb = lambda path: CFG["tries"][-1]
                    G.score_emb = lambda emb, texts: CFG["score"].get(emb, 0.5)
                project("rf2", EDW, shots, "Ediacaran biota", any_license=True, topic=True)
                CFG["cut"] = {a["id"]}
                e, lines = run_shot("rf2", 7, {qn1: [a, b], qn2: [b, a]}, {b["id"]: 0.006})
                print(f"       tries ({'picture memory' if mem else 'no picture memory'}): {CFG['wins']}")
                if not mem:
                    check(f"(b) a footage shot never downloads a window twice - film B, whose picture missed the line, is "
                          f"downloaded once: the 2nd search leaves it at its refused window ({dup() or 'none twice'})",
                          lambda: CFG["wins"] and not dup() and b_left())
                    check("(b) ...and film A, judged 'this video cuts too often for this shot', never comes back through the 2nd "
                          "search (one line says so) - the closest clip (B) is used", a_gone)
                else:
                    check("(b) ...with the picture memory on (a PC with the picture model): film B is left at its refused window "
                          "(no 2nd window of it) and film A never comes back - the closest clip (B)",
                          lambda: CFG["wins"] and not dup() and b_left() and a_gone())
        finally:
            G.clip_emb, G.score_emb = emb0
        CFG["cut"] = set()
        # ...a video the pixel slide test calls slide-like is left for the shot (main: tried LAST by the next search and its
        # window downloaded again - the run's bad list "slide?" keeps it; review 2026-11-12: the leave branch's gone_here)
        project("rf2s", EDW, shots, "Ediacaran biota", any_license=True, topic=True)
        sl = H("slidefilmaa", "Ediacaran fossil rock slab at Nilpena")   # (no "lecture" / "explained": a talking format, dropped)
        sr0, CFG["slide"] = G.slide_reason, {sl["id"]}
        G.slide_reason = lambda path, lt="": "slide-like frames" if CFG["tries"] and CFG["tries"][-1] in CFG["slide"] else None
        try:
            e, lines = run_shot("rf2s", 7, {qn1: [sl], qn2: [sl]}, {})
        finally:
            G.slide_reason, CFG["slide"] = sr0, set()
        print(f"       tries: {CFG['wins']}")
        check(f"(b) ...a slide-like video left by its first try is not downloaded again when the 2nd search brings it back "
              f"(one line says so) ({CFG['wins']})",
              lambda: CFG["tries"].count(sl["id"]) == 1 and not dup()
              and any(sl["id"] in x and "left for this shot already" in x for x in lines))

        # (c)-(e) the shot's time: 8 films whose pictures miss the line (each a weak closest-clip candidate), a fake clock
        project("rf3", EDW, [{"id": 1, "start": 0.0, "kind": "video", "must_show": "Snowball Earth", "queries": ["Snowball Earth"]},
                             {"id": 7, "start": t7, "kind": "video", "must_show": "Ediacaran biota fossils on a rock surface",
                              "queries": [qn1]},
                             {"id": 8, "start": at(EDW, "Charnia looked like"), "kind": "video", "must_show": "x", "queries": ["x"]}],
                "Ediacaran biota", any_license=True, topic=True)
        eight = [H(f"slowfilm{k}aa", f"Ediacaran biota fossils {k}") for k in range(8)]
        sc8 = {h["id"]: 0.006 + 0.0001 * k for k, h in enumerate(eight)}
        up = lambda ls: [x for x in ls if "its time is up" in x]
        n_try = lambda ls: [k for k, x in enumerate(ls) if re.search(r": try \d+/", x)]
        budget = getattr(F, "SHOT_BUDGET_S", 300)
        CFG["dl_s"] = 70
        e, lines = run_shot("rf3", 7, {qn1: eight}, sc8)
        print("       " + (up(lines)[0].split(": ", 1)[1] if up(lines) else "(no time-up line)"))
        check(f"(c) a shot past its {budget} s budget (70 s a try on a fake clock) after 3+ tries stops before its 6th try with one "
              f"plain line - and falls back to the closest clip ({len(CFG['tries'])} tries)",
              lambda: len(CFG["tries"]) == 5 and len(up(lines)) == 1 and "looked for 350 s" in up(lines)[0]
              and "falls back to the closest clip / photos / a card" in up(lines)[0]
              and (e or {}).get("weak_match") and e.get("id") == "slowfilm4aa"
              and any("using the closest clip" in x for x in lines[lines.index(up(lines)[0]):]))
        com("rf3c")
        CFG["cut"] = {f"trailer{k}aaaa" for k in range(4)}
        e, lines = run_shot("rf3c", 5, {qa: [T(f"trailer{k}aaaa", "Doctor Doom | Official Trailer") for k in range(4)]}, {})
        check(f"(c) ...a commentary shot (every trailer window cut) stops the same way and falls back to a card "
              f"({len(CFG['tries'])} tries)", lambda: len(CFG["tries"]) == 5 and len(up(lines)) == 1
              and (e or {}).get("platform") == "none")
        CFG["cut"] = set()
        # (d) the first try alone takes 1000 s: tries 2 and 3 still run, the stop comes before the 4th
        CFG["dl_s"] = lambda n: 1000 if n == 1 else 1
        e, lines = run_shot("rf3", 7, {qn1: eight}, sc8)
        check(f"(d) fewer than {getattr(F, 'SHOT_MIN_TRIES', 3)} tries never stop on the budget: a first try of 1000 s, then tries "
              f"2 and 3, and the stop before the 4th ({len(CFG['tries'])} tries)",
              lambda: len(CFG["tries"]) == 3 and len(up(lines)) == 1 and lines.index(up(lines)[0]) > n_try(lines)[-1]
              and len(n_try(lines)) == 3)
        # (e) YTA_SHOT_BUDGET_S overrides: 30 s a try = 8 tries in 240 s (inside 300 s); with 130 s the shot stops after 5
        CFG["dl_s"] = 30
        e, lines = run_shot("rf3", 7, {qn1: eight}, sc8)
        n_default, up_default = len(CFG["tries"]), up(lines)
        os.environ["YTA_SHOT_BUDGET_S"] = "130"
        try:
            e, lines = run_shot("rf3", 7, {qn1: eight}, sc8)
        finally:
            os.environ.pop("YTA_SHOT_BUDGET_S", None)        # (popped at the start of the selftest: unset before, unset after)
        check(f"(e) YTA_SHOT_BUDGET_S overrides the budget: 30 s a try - 8 tries inside the default ({n_default}), 5 with "
              f"YTA_SHOT_BUDGET_S=130 ({len(CFG['tries'])})",
              lambda: n_default == F.MAX_TRIES and not up_default and len(CFG["tries"]) == 5 and len(up(lines)) == 1
              and "budget is 130 s" in up(lines)[0])

        # (f) footage round 3, gap 20 (zz-fl-stargate_redo3 shot 4: two refused windows came back once the take shrank): a 10 s
        # shot; film Y a montage (one try), film X's first window refused for a cut - its raw scan's longest clean run 6 s (< the
        # 7.5 s shorter take the shot asks for after these 2 cuts); the 2nd search brings X back at the shorter length: its
        # moment near the first window (pick_starts moves it < 2 s) lies inside that refused window - not downloaded again
        x, y = H("cutfilmxxxx", "Ediacaran biota fossils in the field"), H("cutfilmyyyy", "Ediacaran biota fossils seen from above")
        z = H("goodfilmzzz", "Ediacaran fossil slab at Nilpena")
        w1 = F.pick_starts(400, 10.0, [])[0]                    # (X's first window: the shot's full length)
        CFG["dl_s"], CFG["pre"], CFG["cut"] = 0, True, {x["id"], y["id"]}
        CFG["pat"] = lambda vid, start: ({"events": 2, "longest": 1.0, "after": 5.0, "have": 13.0} if vid == y["id"] else
                                         {"events": 1, "longest": 6.0, "after": 12.0, "have": 13.0} if abs(start - w1) < 0.5 else None)
        qs4 = [qn1, qn2, "Ediacaran fossil slab", "Ediacaran seabed fossils"]
        project("rf4", EDW, [{"id": 1, "start": 0.0, "kind": "video", "must_show": "Snowball Earth", "queries": ["Snowball Earth"]},
                             {"id": 7, "start": t7, "kind": "video", "must_show": "Ediacaran biota fossils on a rock surface",
                              "queries": qs4},
                             {"id": 8, "start": t7 + 8.5, "kind": "video", "must_show": "x", "queries": ["x"]}],
                "Ediacaran biota", any_license=True, topic=True)
        e, lines = run_shot("rf4", 7, {qn1: [y, x], qn2: [x], qs4[2]: [z]}, {})
        xw = [(s, d) for v, s, d in CFG["winx"] if v == x["id"]]
        inside = [(s, d) for k, (s, d) in enumerate(xw) for (s0, d0) in xw[:k] if s0 - 0.01 <= s and s + d <= s0 + d0 + 0.01]
        print(f"       film X's windows (start, length + EXTRA): {xw}")
        # (footage round 3, batch 14: the skipped window counts as the cut refusal it remembers - _cut_next's next step: X's 2nd
        # window with a cut in search 2 (134 s live, then 243 s remembered) leaves the video, as two live refusals would)
        check(f"(f) a shorter take inside a window refused for a cut whose longest clean run is shorter than it is not downloaded "
              f"again when a later search brings the film back (one line says so, with the live refusal's next step) - "
              f"{len(inside)} such downloads", lambda: len(xw) >= 2 and not inside and (e or {}).get("id") == z["id"]
              and any("inside a window refused for a cut before" in l and "this video cuts too often for this shot" in l
                      for l in lines))
    finally:
        CFG.update(cut=set(), fail=set(), dl_s=0, pre=False, slide=set(), pat=None)


# ============================================================================================ 8. a non-English voice-over
# 2026-11-16 (bug mwf3kh6m): a member's French voice-over (306 shots) ended with 157 cards - every closest clip refused ("a search
# that names nothing said over this line": an English search never shares a word with French speech) and every hit of a generic
# search dropped ("no word of the line in title"). The fetch reads the video's language (cx.lang) and judges such a line by the
# plan's English caption (must_show_en) - none: no words known, the old rule. An English video as before.
FR8 = ("La nuit tombe sur le village. Le soir, une fenêtre allumée dans une maison silencieuse veille encore sur le village. "
       "Personne ne dort vraiment dans cette rue, et les chiens aboient au loin. À Mistaken Point, des fossiles couvrent la roche "
       "grise. Les chercheurs viennent du monde entier pour les voir. Le matin arrive avec la pluie sur les toits.")
EN8 = ("Night falls on the village. In the evening, one light still burns in a quiet home above the sleeping streets. Nobody "
       "really sleeps on this street, and the dogs bark far away. At Mistaken Point, fossils cover the grey rock. Researchers come "
       "from all over the world to see them. The morning comes with rain on the roofs.")


def project8(slug, en, lang=None, **ms):
    """a 5-shot plan with English searches on the French (en=False) or English voice-over: shot 2 = shot 304's line with the planner's
    generic search, shot 4 = a line naming Mistaken Point with a named and a generic search; words.json "language" = lang (None: a
    words.json made before 2026-11-16); ms: en2 / en4 = the shots' must_show_en"""
    words = W(EN8 if en else FR8)
    L = (["Night falls", "In the evening,", "Nobody really", "At Mistaken", "Researchers come"] if en else
         ["La nuit", "Le soir,", "Personne ne", "À Mistaken", "Les chercheurs"])
    ms2 = "A light in a quiet home at night" if en else "Fenêtre allumée d'une maison la nuit"
    ms4 = "Fossils on the grey rock at Mistaken Point" if en else "Des fossiles sur la roche à Mistaken Point"
    shots = [{"id": 1, "start": 0.0, "kind": "video", "must_show": "x", "queries": ["village at night drone footage"]},
             {"id": 2, "start": at(words, L[1]), "kind": "video", "must_show": ms2, "queries": ["lit window at night house footage"],
              **({"must_show_en": ms["en2"]} if ms.get("en2") else {})},
             {"id": 3, "start": at(words, L[2]), "kind": "video", "must_show": "x", "queries": ["x"]},
             {"id": 4, "start": at(words, L[3]), "kind": "video", "must_show": ms4,
              "queries": ["Mistaken Point fossils footage", "polished stone slab close up"],
              **({"must_show_en": ms["en4"]} if ms.get("en4") else {})},
             {"id": 5, "start": at(words, L[4]), "kind": "video", "must_show": "x", "queries": ["x"]}]
    project(slug, words, shots, "", any_license=True, topic=True)
    if lang:
        jw(os.path.join("projects", slug, "words.json"), {"duration": words[-1]["e"] + 0.5, "words": words, "language": lang})


def part8():
    print("8. a non-English voice-over (bug mwf3kh6m): its closest clip and a generic search's hits are judged in English")
    H = lambda vid, title, d=400: {"id": vid, "title": title, "channel": "Some channel", "duration": d}
    qw, qn, qg = "lit window at night house footage", "Mistaken Point fossils footage", "polished stone slab close up"
    win = {qw: [H("winnight001", "Lit window of a house at night")]}
    weak = {"winnight001": 0.007}
    project8("f2fr", False, "fr")
    e, lines = run_shot("f2fr", 2, win, weak)
    check("shot 304's case - a French words.json, the plan's English searches: the closest clip (match 0.007) from 'lit window at "
          "night house footage' is used, flagged for the line check (it was refused: 'a search that names nothing said over this "
          "line'), and the refusal names the picture check's English wording, never the French must_show",
          lambda: (e or {}).get("id") == "winnight001" and (e or {}).get("weak_match")
          and any("using the closest clip (match 0.007)" in x for x in lines)
          and not any("names nothing said over this line" in x for x in lines)
          and any("picture does not show 'lit window at night house'" in x for x in lines))
    project8("f2old", False)
    e, lines = run_shot("f2old", 2, win, weak)
    check("...an old French words.json without 'language' is French by its words: the same",
          lambda: (e or {}).get("id") == "winnight001" and any("using the closest clip (match 0.007)" in x for x in lines))
    project8("f2fren", False, "fr", en2="Lit window of a quiet house at night", en4="Fossils on a rock surface at Mistaken Point")
    seen_t, g0 = [], G.score
    G.score = lambda path, texts: (seen_t.append(list(texts)), g0(path, texts))[1]
    try:
        e, lines = run_shot("f2fren", 2, win, weak)
    finally:
        G.score = g0
    check(f"...a plan with the English caption (must_show_en): the closest clip of a search sharing its words is used, and the "
          f"picture check is asked that caption first ({seen_t[:1]})",
          lambda: (e or {}).get("id") == "winnight001" and (e or {}).get("weak_match")
          and seen_t[:1] == [["Lit window of a quiet house at night", "lit window at night house"]])
    project8("f2en", True, "en")
    e, lines = run_shot("f2en", 2, win, weak)
    check("...an English video as before: a line that says nothing of the search ('In the evening, one light still burns ...') "
          "refuses that closest clip",
          lambda: (e or {}).get("id") != "winnight001" and any("names nothing said over this line" in x for x in lines))
    # a line that names something (Mistaken Point): its named search finds nothing, the generic one runs last
    hits4 = {qg: [H("polish00001", "Polished stone slab macro"), H("mudrock0001", "Mud Rocks FULL of Fossils, a polished stone slab")]}
    sc4 = {"polish00001": 0.9, "mudrock0001": 0.9}
    e, lines = run_shot("f2fr", 4, hits4, sc4)
    check(f"a French line naming Mistaken Point, its named search empty: the generic search's hits are kept - none dropped as 'no "
          f"word of the line in title' (an English title never names a French word) ({CFG['tries']})",
          lambda: (e or {}).get("id") == "polish00001" and not any("no word of the line in title" in x for x in lines)
          and any("name nothing of what the line names" in x for x in lines))
    e, lines = run_shot("f2fren", 4, hits4, sc4)
    check(f"...with the English caption: a hit must name one of its words - the fossil clip, never 'Polished stone slab macro' "
          f"({CFG['tries']})", lambda: (e or {}).get("id") == "mudrock0001" and "polish00001" not in CFG["tries"]
          and any("no word of the line in title" in x for x in lines))
    e, lines = run_shot("f2en", 4, hits4, sc4)
    check(f"...an English line as before: the fossil clip ('fossils' is said), never the slab ({CFG['tries']})",
          lambda: (e or {}).get("id") == "mudrock0001" and "polish00001" not in CFG["tries"])
    # ---- the review of F2 (2026-11-16): the English caption turns no check off (it reaches the title rules only), and a line's
    # places come from it too - 'En Floride' names no place the gazetteer knows
    qm = ["Wall Street stock exchange floor", "New York financial district", "busy city office workers"]
    for slug, en, lang in (("f2mkfr", False, "fr"), ("f2mken", True, "en")):
        words = W("Night falls on the city. That morning, the market screens turn red on Wall Street. The brokers watch the numbers "
                  "fall without a word. The evening finally comes over the glass towers." if en else
                  "La nuit tombe sur la ville. Ce matin-là, les écrans de la bourse virent au rouge à Wall Street. Les courtiers "
                  "regardent les chiffres tomber sans un mot. Le soir arrive enfin sur les tours de verre.")
        L = ["That morning,", "The brokers"] if en else ["Ce matin-là,", "Les courtiers"]
        project(slug, words, [{"id": 1, "start": 0.0, "kind": "video", "must_show": "x", "queries": ["city at night drone footage"]},
                              {"id": 2, "start": at(words, L[0]), "kind": "video", "queries": qm,
                               "must_show": "Market screens turning red" if en else "Les écrans de la bourse virent au rouge",
                               **({} if en else {"must_show_en": "Market screens turning red"})},
                              {"id": 3, "start": at(words, L[1]), "kind": "video", "must_show": "x", "queries": ["x"]}],
                "", any_license=True, topic=True)
        jw(os.path.join("projects", slug, "words.json"), {"duration": words[-1]["e"] + 0.5, "words": words, "language": lang})
    LOGO = "another channel's logo / watermark burnt in (corner at 560,18 66x40 of 640 px, strokes 0.31)"
    hm = {qm[0]: [H("newslogo001", "Wall Street stock exchange floor trading day"), H("cleanfloor1", "New York Stock Exchange floor 4K")]}
    o0, res = G.overlay_reason, {}
    G.overlay_reason = lambda path, lt="", owner=None: (None if G.DOC_WORDS.search(lt or "") else   # (the real check's exemption:
                                                        LOGO if CFG["tries"][-1:] == ["newslogo001"] else None)   # a line about text)
    try:
        for slug in ("f2mkfr", "f2mken"):
            res[slug] = run_shot(slug, 2, hm, {"newslogo001": 0.5, "cleanfloor1": 0.5})
    finally:
        G.overlay_reason = o0
    check(f"a French line's English caption turns no check off: on 'Market screens turning red' ('screens': a word of a line "
          f"about text) the news channel's logo clip is refused and the clean clip used, as on the English line "
          f"({[(res[k][0] or {}).get('id') for k in res]})",
          lambda: all((res[k][0] or {}).get("id") == "cleanfloor1" for k in res)
          and any("logo / watermark burnt in" in x for x in res["f2mkfr"][1]))
    qf = "hurricane storm surge coast"
    for slug, en, cap in (("f2flfr", False, True), ("f2flen", True, False)):
        words = W("The season starts in June across the whole region. In Florida, hurricanes hit the coast every autumn. Families "
                  "lose everything they had. The sun comes back on the beach." if en else
                  "La saison commence en juin sur toute la région. En Floride, les ouragans frappent la côte chaque automne. Les "
                  "familles perdent tout ce qu'elles avaient. Le soleil revient ensuite sur la plage.")
        L = ["In Florida,", "Families lose"] if en else ["En Floride,", "Les familles"]
        project(slug, words, [{"id": 1, "start": 0.0, "kind": "video", "must_show": "x", "queries": ["summer beach drone footage"]},
                              {"id": 2, "start": at(words, L[0]), "kind": "video", "queries": [qf],
                               "must_show": "A hurricane hitting the Florida coast" if en else "Un ouragan frappe la côte de Floride",
                               **({"must_show_en": "A hurricane hitting the Florida coast"} if cap else {})},
                              {"id": 3, "start": at(words, L[1]), "kind": "video", "must_show": "x", "queries": ["x"]}],
                "", any_license=True, topic=True)
        jw(os.path.join("projects", slug, "words.json"), {"duration": words[-1]["e"] + 0.5, "words": words,
                                                          "language": "en" if en else "fr"})
    weakf = {"haiyan00001": 0.007, "ianflorida1": 0.007}
    tf = {"haiyan00001": "Typhoon Haiyan storm surge hits the Philippines coast", "ianflorida1": "Hurricane Ian storm surge hits the Florida coast"}
    dl0 = F.yt_download                                         # (the download's own title: the closest clip's place test reads it)
    F.yt_download = lambda vid, dest, start, dur, total=0, tell=None: dict(dl0(vid, dest, start, dur, total, tell), title=tf.get(vid, vid))
    try:
        e_fr, l_fr = run_shot("f2flfr", 2, {qf: [H("haiyan00001", tf["haiyan00001"])]}, weakf)
        e_en, _ = run_shot("f2flen", 2, {qf: [H("haiyan00001", tf["haiyan00001"])]}, weakf)
        e_ok, _ = run_shot("f2flfr", 2, {qf: [H("ianflorida1", tf["ianflorida1"])]}, weakf)
    finally:
        F.yt_download = dl0
    check(f"a French line about Florida ('En Floride, ...': no place the gazetteer knows) with the English caption 'A hurricane "
          f"hitting the Florida coast': the Philippines clip (match 0.007) never stands in - its title names another place, as on "
          f"the English line - while a Florida clip does ({(e_fr or {}).get('id')}, {(e_en or {}).get('id')}, {(e_ok or {}).get('id')})",
          lambda: (e_fr or {}).get("id") != "haiyan00001" and (e_en or {}).get("id") != "haiyan00001"
          and (e_ok or {}).get("id") == "ianflorida1" and (e_ok or {}).get("weak_match")
          and any("another place" in x for x in l_fr))
    # (the branch's final check, 2026-11-16) a plan made before the caption - every member's plan before this update, the
    # reporter's own video when its missing shots are searched again, its words.json without "language": the Philippines clip
    # stood in for 'En Floride, ...', a Shanghai clip for 'Hoy en Alemania, ...'. The countries of its first 2 English searches
    # rule now ('Florida hurricane damage aerial': US, 'Germany car factory assembly line': DE); the English lines as before
    qcar = "car factory robots"
    qfl = ["Florida hurricane damage aerial", qf, "destroyed houses after storm"]
    qde = ["Germany car factory assembly line", qcar, "automotive assembly line"]
    OLD8 = {"f2flold": ("La saison commence en juin sur toute la région. En Floride, les ouragans frappent la côte chaque automne. "
                        "Les familles perdent tout ce qu'elles avaient. Le soleil revient ensuite sur la plage.",
                        ["En Floride,", "Les familles"], "Un ouragan frappe la côte de Floride", qfl, None),
            "f2flolden": ("The season starts in June across the whole region. In Florida, a hurricane storm surge hits the coast every "
                          "autumn. Families lose everything they had. The sun comes back on the beach.",   # (it says the search)
                          ["In Florida,", "Families lose"], "A hurricane hitting the Florida coast", qfl, "en"),
            "f2deold": ("La semana empieza temprano en toda la región. Hoy en Alemania, las fábricas de coches trabajan día y noche. "
                        "Los robots montan miles de vehículos cada semana para clientes de todo el mundo. El sol se pone sobre la ciudad.",
                        ["Hoy en", "Los robots"], "Una fábrica de coches en Alemania", qde, None),
            "f2deolden": ("The week starts early across the whole region. Today in Germany, car factories work day and night. Robots "
                          "assemble thousands of vehicles every week for customers all over the world. The sun sets over the city.",
                          ["Today in", "Robots assemble"], "A car factory in Germany", qde, "en")}
    for slug, (text, L, ms, qs, lang) in OLD8.items():
        words = W(text)
        project(slug, words, [{"id": 1, "start": 0.0, "kind": "video", "must_show": "x", "queries": ["summer beach drone footage"]},
                              {"id": 2, "start": at(words, L[0]), "kind": "video", "queries": qs, "must_show": ms},
                              {"id": 3, "start": at(words, L[1]), "kind": "video", "must_show": "x", "queries": ["x"]}],
                "", any_license=True, topic=True)
        if lang:                                                # (the old French / Spanish ones: no "language" - by their words)
            jw(os.path.join("projects", slug, "words.json"), {"duration": words[-1]["e"] + 0.5, "words": words, "language": lang})
    tf["shanghai001"], weakf["shanghai001"] = "Tesla Shanghai Gigafactory robots 4K", 0.007
    F.yt_download = lambda vid, dest, start, dur, total=0, tell=None: dict(dl0(vid, dest, start, dur, total, tell), title=tf.get(vid, vid))
    res8 = {}
    try:
        for slug, q, vid in (("f2flold", qf, "haiyan00001"), ("f2flolden", qf, "haiyan00001"), ("f2deold", qcar, "shanghai001"),
                             ("f2deolden", qcar, "shanghai001"), ("f2flold", qf, "ianflorida1"), ("f2flolden", qf, "ianflorida1")):
            res8[(slug, vid)] = run_shot(slug, 2, {q: [H(vid, tf[vid])]}, weakf)
    finally:
        F.yt_download = dl0
    gid = lambda k: (res8[k][0] or {}).get("id")
    check(f"a plan made before the caption (no must_show_en, an old words.json): the Philippines clip (match 0.007) never stands in "
          f"for 'En Floride, ...' (its search 'Florida hurricane damage aerial'), nor a Shanghai clip for 'Hoy en Alemania, ...' "
          f"('Germany car factory assembly line') - their titles name another place; the English lines never take them either "
          f"({[(k[0], gid(k)) for k in res8 if k[1] != 'ianflorida1']})",
          lambda: all(gid(k) != k[1] for k in res8 if k[1] != "ianflorida1")
          and all(any("another place" in x or "cannot vouch for the place" in x for x in res8[k][1])
                  for k in (("f2flold", "haiyan00001"), ("f2deold", "shanghai001"))))
    check(f"...while a Florida clip still stands in, flagged for the line check - on the French line as on the English one "
          f"({gid(('f2flold', 'ianflorida1'))}, {gid(('f2flolden', 'ianflorida1'))})",
          lambda: all(gid(k) == "ianflorida1" and (res8[k][0] or {}).get("weak_match")
                      and any("using the closest clip (match 0.007)" in x for x in res8[k][1])
                      for k in (("f2flold", "ianflorida1"), ("f2flolden", "ianflorida1"))))
    # (the branch's 2nd final check, 2026-11-16) read as the line's own places, those searches refused right clips on this PC's real
    # plans: 'North Texas' / 'South Texas' clips for 'West Texas' searches, 'Wall Street ...' for 'New York financial district', the
    # 1st search's own 'Tokyo, Japan skyline' for a 2nd search naming Shanghai, glued names as places ('Asian City Skyline At
    # Night', 'Great White Shark Seal Island'). Only their COUNTRIES count now: a hit / a closest clip naming another country is
    # refused (a French Marseille line's Genoa, Italy clip, a German Ägypten line's Saudi one, a Portuguese Califórnia line's
    # Australian one - as the Florida / Alemania ones above), a place of the same country or a title naming none passes
    ASIA = ("La nuit tombe sur toute la région. Dans les grandes villes d'Asie, les tours de verre poussent chaque année. Les "
            "bureaux restent allumés toute la nuit. Le matin revient enfin sur la ville.", ["Dans les", "Les bureaux"],
            "Les tours des grandes villes d'Asie")
    OLD9 = {   # slug: (voice-over, [its line, the next], must_show, searches, [(vid, search index, title, score, used?)])
        "f2mrold": ("Le jour se lève sur toute la côte. À Marseille, les bateaux de pêche rentrent au port chaque matin avec leurs "
                    "filets. Les touristes arrivent plus tard dans la journée. La nuit tombe ensuite sur la mer.",
                    ["À Marseille,", "Les touristes"], "Les bateaux de pêche au port de Marseille",
                    ["Marseille France fishing boats harbor", "fishing boats harbor morning", "mediterranean harbor drone"],
                    [("genoa000001", 1, "Fishing boats in the harbor of Genoa, Italy at morning", 0.007, False),
                     ("marseille01", 1, "Marseille France fishing boats harbor morning 4K", 0.007, True)]),
        "f2egold": ("Die Woche beginnt früh in der ganzen Region. In Ägypten bauen die Arbeiter eine neue Hauptstadt mitten in der "
                    "Wüste. Kräne stehen überall auf der Baustelle und es wird Tag und Nacht gebaut. Die Sonne geht über der Stadt "
                    "unter.", ["In Ägypten", "Kräne stehen"], "Eine neue Hauptstadt in der Wüste Ägyptens",
                    ["Egypt new capital city construction aerial", "desert city construction cranes", "construction site aerial"],
                    [("neom0000001", 1, "NEOM The Line desert city construction cranes, Saudi Arabia", 0.007, False),
                     ("egyptcap001", 1, "Egypt new capital city construction cranes drone 4K", 0.007, True)]),
        "f2caold": ("A semana começa cedo em toda a região. Na Califórnia, os incêndios queimam as florestas todos os verões. As "
                    "famílias perdem as suas casas e tudo o que tinham. O sol volta depois sobre a praia.",
                    ["Na Califórnia,", "As famílias"], "Um incêndio na floresta da Califórnia",
                    ["California wildfire forest aerial", "wildfire burning forest night", "forest fire smoke drone"],
                    [("ausbush0001", 1, "Australia bushfire wildfire burning forest at night", 0.007, False),
                     ("calfire0001", 1, "California wildfire burning forest at night 4K", 0.007, True)]),
        "f2txold": ("Esto es Abilene, una ciudad de Texas con mucho viento. Durante más de un siglo, esta fue tierra de ganado y de "
                    "algodón en Texas. Hoy la tierra acoge enormes centros de datos para la inteligencia artificial.",
                    ["Durante más", "Hoy la"], "Ranchos de ganado y campos de algodón de Texas",
                    ["West Texas cattle ranch drone", "Texas cotton field footage", "cattle ranch aerial"],
                    [("northtx0001", 0, "Texas Ranch Life 4k Aerial Drone photography - Luxury Ranch - North Texas Farm Land", 0.5,
                      True), ("southtx0001", 1, "Cotton Field South Texas Pan Rt Hd. Stock Footage", 0.5, True)]),
        "f2wsold": ("La nuit tombe sur la ville. Ce matin-là, les écrans de la bourse virent au rouge à Wall Street. Les courtiers "
                    "regardent les chiffres tomber sans un mot. Le soir arrive enfin sur les tours de verre.",
                    ["Ce matin-là,", "Les courtiers"], "Les écrans de la bourse virent au rouge", qm,
                    [("wallst00001", 0, "Wall Street stock exchange trading floor 4K", 0.007, True)]),
        "f2tsold": (*ASIA, ["Tokyo skyline night aerial", "Shanghai skyline at night", "modern city skyline"],
                    [("tokyo000002", 0, "Tokyo, Japan skyline at night 4K", 0.5, True)]),
        "f2asold": (*ASIA, ["Asian City Skyline At Night", "Skyscrapers Construction Timelapse", "Modern City Aerial"],
                    [("tokyo000001", 0, "Tokyo skyline at night 4K", 0.007, True),
                     ("shanghai002", 0, "Shanghai, China skyline at night", 0.5, True)]),
        "f2skold": ("Les grands requins blancs chassent près des côtes. À l'aube, il chasse les phoques quand la lumière faible cache "
                    "son dos sombre. Les phoques ne le voient jamais arriver. Le soleil monte ensuite sur la baie.",
                    ["À l'aube,", "Les phoques"], "Un grand requin blanc chasse les phoques à l'aube",
                    ["Great White Shark hunting seal dawn", "Great White Shark Seal Island sunrise", "great white breach"],
                    [("sealdawn001", 1, "Great White Shark hunting seals at dawn 4K", 0.007, True),
                     ("sealisl0001", 1, "Breaching Great White sharks, Seal Island South Africa", 0.5, True)])}
    for slug, (text, L, ms, qs, _hs) in OLD9.items():
        words = W(text)
        project(slug, words, [{"id": 1, "start": 0.0, "kind": "video", "must_show": "x", "queries": ["summer beach drone footage"]},
                              {"id": 2, "start": at(words, L[0]), "kind": "video", "queries": qs, "must_show": ms},
                              {"id": 3, "start": at(words, L[1]), "kind": "video", "must_show": "x", "queries": ["x"]}],
                "", any_license=True, topic=True)           # (words.json without "language": a plan made before the update)
    res9 = {}
    for slug, (_t, _L, _ms, qs, hs) in OLD9.items():
        for vid, qi, title, sc, _u in hs:
            tf[vid], weakf[vid] = title, sc
    F.yt_download = lambda vid, dest, start, dur, total=0, tell=None: dict(dl0(vid, dest, start, dur, total, tell), title=tf.get(vid, vid))
    try:
        for slug, (_t, _L, _ms, qs, hs) in OLD9.items():
            for vid, qi, title, sc, _u in hs:
                res9[(slug, vid)] = run_shot(slug, 2, {qs[qi]: [H(vid, title)]}, {vid: sc})
    finally:
        F.yt_download = dl0
    g9 = lambda k: (res9[k][0] or {}).get("id")
    wrong9 = [(s, h[0]) for s, v in OLD9.items() for h in v[4] if not h[4]]
    why9 = lambda k: next((x.split(": ", 1)[-1][:110] for x in res9[k][1] if "another place" in x), None)
    check(f"...a plan made before the caption, more of them: a French Marseille line's 'Genoa, Italy' clip, a German Ägypten line's "
          f"'..., Saudi Arabia' one, a Portuguese Califórnia line's 'Australia bushfire ...' one never stand in - their titles "
          f"name another place, another country than the line's searches ('Marseille France ...', 'Egypt ...', 'California ...') "
          f"({[(k[0], g9(k), why9(k)) for k in wrong9]})",
          lambda: all(g9(k) != k[1] and why9(k) for k in wrong9))
    right9 = [(s, h[0], h[3]) for s, v in OLD9.items() for h in v[4] if h[4]]
    check(f"...while every right clip stands in or is used: the Marseille, Egypt and California ones; the 'North Texas' ranch and "
          f"'South Texas' cotton clips of 'West Texas' / 'Texas' searches (the same country - both reviewer-passed on this PC); "
          f"'Wall Street stock exchange trading floor 4K' for 'New York financial district' (it names no country); 'Tokyo, Japan "
          f"skyline' beside a 2nd search naming Shanghai; the Tokyo / Shanghai clips of 'Asian City Skyline At Night' and the shark "
          f"clips of 'Great White Shark Seal Island sunrise' (glued names: no place) "
          f"({[(k[0], g9(k[:2])) for k in right9 if g9(k[:2]) != k[1]] or 'all used'})",
          lambda: all(g9(k[:2]) == k[1] and (k[2] >= 0.5 or ((res9[k[:2]][0] or {}).get("weak_match") and any(
              "using the closest clip (match 0.007)" in x for x in res9[k[:2]][1]))) for k in right9))
    EN9 = {"f2txen": ("This is Abilene, a windy city in Texas. For more than a century, this was cattle and cotton country in Texas. "
                      "Today the land hosts huge data centers for artificial intelligence.", ["For more", "Today the"],
                      "Cattle ranches and cotton fields of Texas", "f2txold"),
           "f2wsen": ("Night falls on the city. That morning, the screens turn red on the Wall Street stock exchange floor. The "
                      "brokers watch the numbers fall without a word. The evening finally comes over the glass towers.",
                      ["That morning,", "The brokers"], "Market screens turning red", "f2wsold"),
           "f2tsen": ("Night falls over the whole region. In the big cities of Asia, the city skyline grows every year at night. "
                      "Offices stay lit all night. Morning finally comes back over the city.", ["In the", "Offices stay"],
                      "Glass towers of big Asian cities", "f2tsold")}
    for slug, (text, L, ms, old) in EN9.items():
        words = W(text)
        project(slug, words, [{"id": 1, "start": 0.0, "kind": "video", "must_show": "x", "queries": ["summer beach drone footage"]},
                              {"id": 2, "start": at(words, L[0]), "kind": "video", "queries": OLD9[old][3], "must_show": ms},
                              {"id": 3, "start": at(words, L[1]), "kind": "video", "must_show": "x", "queries": ["x"]}],
                "", any_license=True, topic=True)
        jw(os.path.join("projects", slug, "words.json"), {"duration": words[-1]["e"] + 0.5, "words": words, "language": "en"})
    F.yt_download = lambda vid, dest, start, dur, total=0, tell=None: dict(dl0(vid, dest, start, dur, total, tell), title=tf.get(vid, vid))
    try:
        en9 = {(slug, h[0]): run_shot(slug, 2, {OLD9[old][3][h[1]]: [H(h[0], h[2])]}, {h[0]: h[3]})[0]
               for slug, (_t, _L, _ms, old) in EN9.items() for h in OLD9[old][4]}
    finally:
        F.yt_download = dl0
    check(f"...as on their English lines, which use them all ({[k for k, e in en9.items() if (e or {}).get('id') != k[1]] or 'all used'})",
          lambda: all((e or {}).get("id") == k[1] for k, e in en9.items()))


def part8b():
    print("8b. a non-English voice-over's redo check: the title rules' exemption and the soft-miss scores read English")
    for slug, en in (("f2rc", False), ("f2rcen", True)):
        P = os.path.join("projects", slug)
        os.makedirs(os.path.join(P, "media"))
        text = ("The president speaks to reporters at the palace. Then he walks back inside." if en else
                "Le président tient une conférence de presse au palais. Puis il rentre dans le bâtiment.")
        shots = [{"id": 1, "start": 0.0, "kind": "video", "queries": ["Elysee palace president footage"],
                  "must_show": "The president speaking to reporters" if en else "Le président en conférence de presse",
                  **({} if en else {"must_show_en": "the president at a press conference"})},
                 {"id": 2, "start": 4.0, "kind": "video", "queries": ["Elysee palace night"], "must_show": "x"}]
        reg = {"1": yt(1, "OLDPRES0001", "Elysee palace gates", "Someone"), "2": yt(2, "OLDPAL00002", "palace at night", "Someone")}
        body(os.path.join(P, reg["1"]["file"]), "OLDPC")
        body(os.path.join(P, reg["2"]["file"]), "OLDPAL")
        jw(os.path.join(P, "plan.json"), {"subject": "", "shots": shots})
        jw(os.path.join(P, "sources.json"), reg)
        jw(os.path.join(P, "words.json"), {"duration": 9.0, "words": W(text), "language": "en" if en else "fr"})
        misses_of(P, reg, [(1, "soft", "the palace gates, not the president speaking", "the president speaking",
                            ["president press conference Elysee"])])
    table = lambda: {(1, 1): (yt(1, "NEWPRES0001", "President press conference at the Elysee Palace", "Some channel"), "CLEAN NEWPC")}
    SC.clear()
    SC.update({"OLDPC": 0.01, "CLEAN NEWPC": 0.6})
    texts = []
    fakes_on()
    sc0 = G.score
    G.score = lambda path, t: (texts.append(list(t or [])), sc0(path, t))[1]
    try:
        _, reg_fr, _, _ = redo_with("f2rc", table())
        t_fr = list(texts)
        texts.clear()
        _, reg_en, _, _ = redo_with("f2rcen", table())
    finally:
        fakes_off()
    check(f"a French soft miss: the new clip 'President press conference at the Elysee Palace' stays - the line's English caption "
          f"(must_show_en) says 'press conference' (the French words said were the only ones read: refused as a talking format) "
          f"({(reg_fr['1'].get('refused') or {}).get('why', '')[:80]})",
          lambda: reg_fr["1"]["id"] == "NEWPRES0001" and "refused" not in reg_fr["1"])
    check(f"...its soft-miss scores asked the English caption first, never the French must_show ({t_fr[:1]})",
          lambda: t_fr and all(t[:1] == ["the president at a press conference"] for t in t_fr))
    check(f"...an English line that never says it: refused as before ({(reg_en['1'].get('refused') or {}).get('why', '')[:80]})",
          lambda: reg_en["1"].get("kept") and "talking format" in (reg_en["1"].get("refused") or {}).get("why", ""))
    # (the review of F2, 2026-11-16) a title-card verdict ("screen") on a French line: the redo's text-screen test keeps its
    # exemption for the line said, never for the planner's English caption ('Online casino website on a phone screen' names a
    # website: a typed list of casinos came back and stayed). The fake has the real test's exemption: SCREEN_WORDS in .said
    for slug, en in (("f2scr", False), ("f2scren", True)):
        P = os.path.join("projects", slug)
        os.makedirs(os.path.join(P, "media"))
        text = ("Online casinos draw millions of players on their phones every night. Then the money is gone." if en else
                "Les casinos en ligne attirent des millions de joueurs sur leur téléphone chaque soir. Puis l'argent disparaît.")
        shots = [{"id": 1, "start": 0.0, "kind": "video", "queries": ["online casino roulette footage", "casino chips table"],
                  "must_show": "Online casino website on a phone screen" if en else "Un site de casino en ligne sur un téléphone",
                  **({} if en else {"must_show_en": "Online casino website on a phone screen"})},
                 {"id": 2, "start": 5.0, "kind": "video", "queries": ["city at night"], "must_show": "x"}]
        reg = {"1": yt(1, "OLDCAS00001", "Casino floor at night", "Someone"), "2": yt(2, "OLDCTY00002", "city at night", "Someone")}
        body(os.path.join(P, reg["1"]["file"]), "OLDCAS")
        body(os.path.join(P, reg["2"]["file"]), "OLDCTY")
        jw(os.path.join(P, "plan.json"), {"subject": "", "shots": shots})
        jw(os.path.join(P, "sources.json"), reg)
        jw(os.path.join(P, "words.json"), {"duration": 9.0, "words": W(text), "language": "en" if en else "fr"})
        misses_of(P, reg, [(1, "hard", "a title card, not footage", "real casino footage", ["casino floor slot machines"])])
    table = lambda: {(1, 1): (yt(1, "NEWLIST0001", "Top 5 online casinos list", "Some channel"), "TEXTSCREEN NEWLIST")}
    said_of = lambda lt: str(lt or "") if getattr(lt, "said", None) is None else lt.said
    fakes_on()
    G.slide_reason = lambda path, lt="": ("slide / text screen, not footage (a text-only screen in 3 of 3 frames: 5 line(s) of "
                                          "text on a plain dark background, nothing else)"
                                          if "TEXTSCREEN" in tag(path) and not G.SCREEN_WORDS.search(said_of(lt)) else None)
    try:
        _, sfr, _, _ = redo_with("f2scr", table())
        _, sen, _, _ = redo_with("f2scren", table())
    finally:
        fakes_off()
    check(f"a French title-card verdict: the new typed list of casinos is refused, its old clip back - its English caption names "
          f"a website, but the text-screen test's exemption reads the line said only, as on the English line "
          f"({[((x['1'].get('refused') or {}).get('why') or x['1'].get('id'))[:60] for x in (sfr, sen)]})",
          lambda: all(x["1"]["id"] == "OLDCAS00001" and "text screen" in (x["1"].get("refused") or {}).get("why", "")
                      for x in (sfr, sen)))


if __name__ == "__main__":
    t0 = time.time()
    os.chdir(TMP)
    setup_env()
    try:
        part1()
        part1b()
        part2()
        part3()
        part3d()
        part3e()
        part8b()
        setup_shot_fakes()
        part4()
        part7()
        part4b()
        part4c()
        part4d()
        part8()
        part5()
        fakes_off()
        part6()
    finally:
        os.chdir(ROOT)
        shutil.rmtree(TMP, ignore_errors=True)
    print(f"\n({time.time() - t0:.0f} s)")
    if BAD:
        print(f"FAILED: {len(BAD)} of {N[0]} checks")
        for b in BAD:
            print("  - " + b)
        sys.exit(1)
    print(f"OK ({N[0]} checks) - {len(SKIP)} SKIPPED: " + "; ".join(SKIP) if SKIP else f"ALL OK ({N[0]} checks)")
