"""A template on a shot with NO footage of its own - a plan card, a shot whose footage search found nothing, a hand plan's
template-only row - goes on screen ON THE CUT: the template IS that shot's picture (studio/tplsync.py has_footage, start(footage=)).
(2026-11-10, a member's bug report: their video's 25 full-screen graphics - solo / stat / versus / item cards of their own style -
showed an empty dark stage for up to 5 s and came in only on their spoken word. Since the 11-07 "graphics on their word" push every
template waits for the word it shows: right over footage, which carries on under it - but a card shot has nothing under it, so the
bare card stage, or the search words' text card, showed alone until that word. A member style's templates are named <id>_<what>,
so tplsync's on-the-cut name list never protected them.) Templates over real footage still land on their word; the sound brief's
moment and the Animation Builder's preview windows follow the page (a video rendered 11-07 .. 11-10 keeps its word time there).
(2026-11-23, the owner's yacht video: a shot whose search found nothing is never a card of its search words any more - the card
before it runs on under its template here, on the cut; held by a picture its template lands on its word - tools/no_footage_selftest.py)
   python tools/hikka_empty_selftest.py      (no network; builds a small page with ffmpeg test clips - everything in a temp folder,
                                              never in projects/)"""
import contextlib, io, json, math, os, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True                                      # (loading the styles must not write into user_styles/)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
WORK = tempfile.mkdtemp(prefix="hikka_empty_")
os.environ["YTA_ANIMBUILDER_DIR"] = os.path.join(WORK, "ab")        # the Animation Builder index reads this temp folder only
os.environ["YTA_ANIMBUILDER_PROJ"] = os.path.join(WORK, "projects")
os.environ.pop("YTA_TPL_ON_CUT", None)                              # (the old-timing switch: never on in this test)
from studio import tplsync as TS                                    # noqa: E402

N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


def W(*pairs):
    """words from (text, start) pairs"""
    return [{"w": w, "s": float(s), "e": float(s) + 0.3} for w, s in pairs]


def start(shot, words, **kw):
    """TS.start -> (t0, why); a tplsync without footage= (before 2026-11-10): (None, its error)"""
    try:
        return TS.start(shot, words, **kw)
    except TypeError as e:
        return None, f"{type(e).__name__}: {e}"


def has(shot, entry):
    """TS.has_footage; a tplsync without it (before 2026-11-10): None"""
    f = getattr(TS, "has_footage", None)
    return f(shot, entry) if f else None


def near(a, b):
    return a is not None and b is not None and abs(float(a) - float(b)) < 0.002


SHOT = {"start": 10.0, "end": 18.0}
SAY = W(("In", 10.0), ("2019", 10.4), ("the", 11.0), ("Ranger", 11.3), ("school", 11.7), ("lost", 13.0), ("seventy-five", 14.2),
        ("percent", 14.7), ("of", 15.1), ("them", 15.3))
STAT = {"type": "zzhk_stat", "value": 75, "label": "WASH OUT"}                    # a member style's full-screen templates: named
VERSUS = {"type": "zzhk_versus", "left": "Army Ranger", "right": "Green Beret"}    # <id>_<what>, never on the on-the-cut name list
CLIP = {"platform": "youtube", "id": "x1", "title": "t", "file": "media/clip.mp4", "from": 0, "to": 9, "kind": "video"}
NONE = {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0}      # sources.json when the footage search found nothing
BACKDROP = {"platform": "template", "kind": "image", "file": "media/backdrop.jpg", "from": 0, "to": 0, "title": "template backdrop",
            "url": "", "query": "template"}                                      # a hand plan's template-only row (studio/handplan.py)

print("a template on a shot with no footage of its own: on the cut")
for what, tp, t_word in (("a stat card (its number said 4.2 s in)", STAT, 13.95), ("a versus card (a name said 1.3 s in)", VERSUS, 11.05)):
    t, why = start({**SHOT, "kind": "card", "template": tp}, SAY)
    ok(t == 10.0 and why == "", f"{what} on a plan card: on the cut, not {t_word - 10.0:.2f} s later ({t}, {why or 'no move'})")
    t, why = start({**SHOT, "kind": "video", "template": tp}, SAY)
    ok(t == t_word and bool(why), f"  the same template over footage: on its word, as since 11-07 ({t}, {why})")
t, why = start({**SHOT, "kind": "video", "template": STAT}, SAY, footage=False)
ok(t == 10.0 and why == "", f"footage=False (a 'nothing found' shot, a template backdrop): on the cut whatever the kind says ({t}, {why})")
t, why = start({**SHOT, "kind": "card", "template": STAT}, SAY, footage=True)
ok(t == 13.95, f"footage=True: on its word ({t}, {why})")
t, _ = start({**SHOT, "kind": "image", "template": STAT}, SAY)
t2, _ = start({**SHOT, "template": STAT}, SAY)
ok(t == 13.95 and t2 == 13.95, f"an image shot / a shot with no kind and no sources row known: footage - on its word ({t}, {t2})")
pl = getattr(TS, "place", None)
r = pl({**SHOT, "kind": "card", "template": {"type": "zzhk_solo", "name": "Q COURSE", "at_word": "lost"}}, SAY) if pl else None
ok(bool(r) and r[0] == 10.0 and r[1] == "" and "no footage of its own" in (r[2] or ""),
   f'an "at_word" on a no-footage shot: on the cut too (else the bare stage until it), and the build log says why ({r})')
r = pl({**SHOT, "kind": "card", "template": {"type": "chapter_line", "title": "seventy-five"}}, SAY) if pl else None
ok(r == (10.0, "", ""), f"an on-the-cut name on a card: on the cut as before, no note ({r})")

print("what counts as footage of its own (tplsync.has_footage = what hf_build draws under the template):")
for what, s_, e_, want in (("a video shot with its clip", {"kind": "video"}, CLIP, True),
                           ("a screenshot shot with its page", {"kind": "screenshot"},
                            {"platform": "web", "file": "media/shot_2.png", "kind": "image"}, True),
                           ("an image shot with its photo", {"kind": "image"},
                            {"platform": "wikimedia", "file": "media/shot_3.jpg", "kind": "image"}, True),
                           ("a plan card (an old clip still in sources.json)", {"kind": "card"}, CLIP, False),
                           ("a shot whose search found nothing", {"kind": "video"}, NONE, False),
                           ("a shot with no sources.json row", {"kind": "video"}, None, False),
                           ("a hand plan's template backdrop", {"kind": "image"}, BACKDROP, False),
                           ("a GTA recreation clip (a Stickman render: real moving footage)", {"kind": "video"},
                            {"platform": "template", "file": "media/rec1.mp4", "kind": "video", "query": "template", "recreation": True}, True)):
    got = has(s_, e_)
    ok(got is want, f"{what}: {want} ({got})")

print("a page with a member style's full-screen templates (hf_build, the sound brief, the Animation Builder index - in a temp folder):")
SLUG = "_hikka_empty"
proj = os.path.join(WORK, "projects", SLUG)
L = 7.2                                                             # every shot 7.2 s; the word its template shows: 5.2 s in


def ff(*a):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)


try:
    with contextlib.redirect_stdout(io.StringIO()):
        from studio import motion as M, hf_build, sounddesign as SDM, animindex as AI

    def zzhk_stat(ctx, t0, dur, value, label=""):                  # like a member style's templates (user_styles.register adds
        ctx.clip(f'<div class="zzst"><b>{M.esc(value)}</b><i>{M.esc(label)}</i></div>', t0, dur, 10)   # them to studio.motion)

    def zzhk_versus(ctx, t0, dur, left, right):
        ctx.clip(f'<div class="zzvs"><b>{M.esc(left)}</b><em>VS</em><b>{M.esc(right)}</b></div>', t0, dur, 10)

    def zzhk_solo(ctx, t0, dur, name, label=""):
        ctx.clip(f'<div class="zzso"><b>{M.esc(name)}</b><i>{M.esc(label)}</i></div>', t0, dur, 10)

    def zzhk_count(ctx, t0, dur, value, label=""):
        ctx.clip(f'<div class="zzct"><b>{M.esc(value)}</b><i>{M.esc(label)}</i></div>', t0, dur, 10)

    def zzhk_item(ctx, t0, dur, title, label="", bg=None):         # its shot's own clip behind it (hf_build fills bg)
        if bg:
            ctx.bg(bg, t0, dur)
        ctx.clip(f'<div class="zzit"><b>{M.esc(title)}</b><i>{M.esc(label)}</i></div>', t0, dur, 10)

    for f in (zzhk_stat, zzhk_versus, zzhk_solo, zzhk_count, zzhk_item):
        setattr(M, f.__name__, f)                                  # in memory only
        assert not TS.ON_CUT.search(f.__name__), f.__name__
    PCLIP = dict(CLIP, file=os.path.join(proj, "media", "clip.mp4"))          # (absolute: hf_build finds a template's footage
    PBACK = dict(BACKDROP, file=os.path.join(proj, "media", "backdrop.jpg"))  # repo-relative otherwise - this one is in a temp folder)
    SH = [  # kind, template, the word it shows (5.2 s into its shot), its sources.json row (None: no row)
        ("card", {"type": "zzhk_stat", "value": 75, "label": "WASH OUT"}, "seventy-five", None),             # 1 a plan card
        ("card", {"type": "zzhk_versus", "left": "Army Ranger", "right": "Green Beret"}, "Ranger", PCLIP),  # 2 a plan card, old clip row
        ("video", {"type": "zzhk_solo", "name": "Green Beret", "label": "SPECIAL FORCES"}, "Beret", NONE),   # 3 nothing found
        ("video", {"type": "big_percent", "value": 90, "caption": "drop out"}, "ninety", NONE),             # 4 a catalog one, nothing found
        ("image", {"type": "zzhk_count", "value": 120, "label": "DAYS"}, "120", PBACK),                     # 5 a hand plan's backdrop
        ("card", {"type": "zzhk_solo", "name": "Q COURSE", "at_word": "part"}, "Course", None),             # 6 a plan card + at_word
        ("video", {"type": "zzhk_item", "title": "M4 CARBINE", "label": "RIFLE"}, "rifle", PCLIP),          # 7 footage (control)
        ("video", {"type": "big_percent", "value": 64, "caption": "graduate"}, "sixty-four", PCLIP)]        # 8 footage, a catalog one
    DUR = len(SH) * L - 0.4                                         # (hf_build: the last shot ends at duration + 0.4)
    words, shots, src = [], [], {}
    for k, (kind, tp, said, row) in enumerate(SH):
        t = k * L
        words += W(("And", t + 0.3), ("here", t + 1.0), ("comes", t + 1.6), ("the", t + 2.4), ("part", t + 3.1), ("where", t + 3.9),
                   ("about", t + 4.6), (said, t + 5.2), ("matters", t + 5.9), ("most", t + 6.5))
        shots.append({"id": k + 1, "start": round(t, 3), "kind": kind, "queries": ["q"], "must_show": f"shot {k + 1} search words",
                      "overlays": [], "template": tp})
        if row:
            src[str(k + 1)] = row
    os.makedirs(os.path.join(proj, "media"))
    os.makedirs(os.path.join(proj, "out"))
    wav = os.path.join(proj, "voice.wav")
    ff("-f", "lavfi", "-t", f"{DUR:.2f}", "-i", "anullsrc=r=48000:cl=mono", wav)
    ff("-f", "lavfi", "-t", "9", "-i", "testsrc2=s=1920x1080:r=30", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
       os.path.join(proj, "media", "clip.mp4"))
    ff("-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=1", "-frames:v", "1", os.path.join(proj, "media", "backdrop.jpg"))
    json.dump({"duration": DUR, "audio": wav, "words": words}, open(os.path.join(proj, "words.json"), "w", encoding="utf-8"))
    json.dump(src, open(os.path.join(proj, "sources.json"), "w", encoding="utf-8"))
    json.dump({"subject": "Army Ranger vs Green Beret", "motion": True, "theme": "deepdive", "style": "deepdive", "cuts_only": True,
               "burns": 0, "wipes": 0, "glitch": False, "icons": False, "captions": False, "money_rain": False, "shots": shots},
              open(os.path.join(proj, "plan.json"), "w", encoding="utf-8"))

    def built(old=False):
        """the page and the build log; old = the page a build of 11-07 .. 11-10 made (every template on its word)"""
        shutil.rmtree(os.path.join(proj, "hf"), ignore_errors=True)
        real = getattr(TS, "has_footage", None)
        if old:
            TS.has_footage = lambda shot, entry: True
        out = io.StringIO()
        os.chdir(WORK)                                              # hf_build reads projects/<slug> from here
        try:
            with contextlib.redirect_stdout(out):
                hf_build.build(SLUG)
        finally:
            os.chdir(ROOT)
            if old and real is None:
                del TS.has_footage
            elif old:
                TS.has_footage = real
        return open(os.path.join(proj, "hf", "index.html"), encoding="utf-8").read(), out.getvalue()

    def on(page, cls):
        """the data-start of every template element whose content is <div class="cls">, in page (= shot) order"""
        return [float(x) for x in re.findall(r'<div id="\w+" class="clip tpl[^"]*" data-start="([\d.]+)"[^>]*><div class="' + cls
                                             + '"', page)]

    def tpl_at(page):
        got = {"zzst": on(page, "zzst"), "zzvs": on(page, "zzvs"), "zzso": on(page, "zzso"), "ddpct": on(page, "ddpct"),
               "zzct": on(page, "zzct"), "zzit": on(page, "zzit")}
        pick = [("zzst", 0), ("zzvs", 0), ("zzso", 0), ("ddpct", 0), ("zzct", 0), ("zzso", 1), ("zzit", 0), ("ddpct", 1)]
        return {k + 1: (got[c][i] if i < len(got[c]) else None) for k, (c, i) in enumerate(pick)}

    page_old, _ = built(old=True)                                   # (a render made 11-07 .. 11-10, for the index below)
    page, log = built()
    at = tpl_at(page)
    ON_WORD = {k + 1: round(k * L + 4.95, 3) for k in range(len(SH))}   # 0.25 s before the word, 5.2 s in
    ON_WORD[6] = round(5 * L + 2.85, 3)                                  # (its at_word 'part', 3.1 s in)
    WHAT = {1: "a plan card (the bare card stage under it)", 2: "a plan card whose old clip is still in sources.json",
            3: "a shot whose footage search found nothing (the card before it runs on under it - 2026-11-23)",
            4: "a catalog template (Deep Dive's big_percent) on a shot whose search found nothing", 5: "a hand plan's template backdrop",
            6: 'a plan card with an "at_word"'}
    for k in range(1, 7):
        ok(near(at[k], (k - 1) * L), f"{WHAT[k]}: its template comes in on the cut ({(k - 1) * L:.2f} s), not at {ON_WORD[k]:.2f} s: {at[k]}")
    ok(re.search(r'<div id="s1" class="clip card" data-start="0\.000"', page) and re.search(r'<div id="s2" class="clip card"', page),
       "  (shots 1-2 are drawn as cards - a plan card's old clip is never shown)")
    ok("shot 3 search words" not in page and not re.search(r'<div id="s3" class="clip card"', page)
       and "[build] WARNING shot 3: no footage - held shot 2" in log,
       "  (shot 3's base is no card of its search words any more - 2026-11-23, the owner's yacht video: plan card 2 runs on under it, "
       "its template IS its picture; a hand plan's template backdrop after it is no picture to hold)")
    ok(bool(re.search(r'<img id="s5" class="clip media"', page)), "  (shot 5's base is the hand plan's backdrop still)")
    moved = [x for x in log.splitlines() if re.match(r"\[build\] shot [1-6]: \S+ on '", x)]
    ok(not moved, "the build log moves none of them onto a word" + (f": {moved}" if moved else ""))
    note = next((x for x in log.splitlines() if x.startswith("[build] shot 6: zzhk_solo - ")), "")
    ok("its at_word 'part' is not used" in note and "no footage of its own" in note, f"  the at_word's note says why: {note or '(no line)'}")
    ok(near(at[7], ON_WORD[7]) and near(at[8], ON_WORD[8]),
       f"over footage: on the word, as since 11-07 (a member template {at[7]}, Deep Dive's big_percent {at[8]})")
    ok("[build] shot 7: zzhk_item on 'rifle' at 48.40 s" in log, "  the build log says where it went")
    bg = re.search(r'<video id="bg\d+" class="clip full" data-start="([\d.]+)"[^>]*data-media-start="([\d.]+)"[^>]*'
                   r'src="media/mm\d+_clip\.mp4"', page)
    want_ms = 0.3 + ON_WORD[7] - (6 * L - hf_build.T)
    ok(bg and near(bg.group(1), ON_WORD[7]) and near(bg.group(2), want_ms),
       f"  its shot's own footage carries on under it (from {want_ms:.2f} s of the clip): {bg and bg.groups()}")

    old_root = SDM.ROOT
    SDM.ROOT = WORK                                                 # the sound brief reads the same temp project
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            ev = SDM.items(SLUG)[0]
    finally:
        SDM.ROOT = old_root
    brief = {}
    for k, (kind, tp, _s, _r) in enumerate(SH):
        e = [x for x in ev if f"template {tp['type']} " in str(x[2]) and k * L - 0.01 <= x[0] - 0.15 < (k + 1) * L - 0.01]
        brief[k + 1] = (round(e[0][0] - 0.15, 3), e[0][2].startswith("full-screen")) if len(e) == 1 else None
    ok(all(brief[k] and near(brief[k][0], at[k]) for k in brief),
       f"the sound brief puts every template's sound where the page starts it ({ {k: v and v[0] for k, v in brief.items()} })")
    ok(all(brief[k] and brief[k][1] for k in range(1, 7)) and not any(brief[k] and brief[k][1] for k in (7, 8)),
       "  the no-footage ones as full-screen templates on the cut, the two over footage on their word")

    frames = math.ceil((DUR + 0.4) * 30 - 1e-6)                     # the finished video (the index reads its length)
    ff("-f", "lavfi", "-i", "testsrc2=s=320x180:r=30", "-frames:v", str(frames), "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt",
       "yuv420p", os.path.join(proj, "out", f"{SLUG}.mp4"))
    AI.PROJ = os.path.join(WORK, "projects")

    def windows(pg):
        open(os.path.join(proj, "hf", "index.html"), "w", encoding="utf-8").write(pg)
        vp = AI.video_part(SLUG) or {}
        return {r["shot"]: r for r in vp.get("rows") or []}

    rows = windows(page)
    ok(all(k in rows and near(rows[k]["a"], (k - 1) * L + 1 / 30) and not rows[k]["moved"] for k in range(1, 7)),
       "the Animation Builder's preview windows open on the cut (+1 frame) where the page has them: "
       + str({k: rows[k]["a"] for k in range(1, 7) if k in rows}))
    ok(all(k in rows and near(rows[k]["a"], ON_WORD[k]) and rows[k]["moved"] for k in (7, 8)),
       f"  and on the word over footage: {[rows[k]['a'] for k in (7, 8) if k in rows]}")
    rows = windows(page_old)
    ok(all(k in rows and near(rows[k]["a"], ON_WORD[k]) and rows[k]["moved"] for k in range(1, 9)),
       "a video rendered 11-07 .. 11-10 (its page has them on their words): the windows stay on the words - never 3 s of bare stage: "
       + str({k: rows[k]["a"] for k in range(1, 9) if k in rows}))
except Exception as e:                                              # noqa: BLE001
    ok(False, f"the page build: {type(e).__name__}: {e}")
finally:
    os.chdir(ROOT)
    shutil.rmtree(WORK, ignore_errors=True)

print(f"\n{N['ok']} ok, {N['bad']} failed")
sys.exit(1 if N["bad"] else 0)
