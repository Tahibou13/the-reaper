"""A template the plan pins to a word ("at_word") goes on THAT word, also when its name is on tplsync's on-the-cut list; the build
log says why a pinned word could not be used (never for a word on the cut, nor for a template that takes at_word itself - GTA's like
click lands on its word wherever it starts - unless the word is not said); and an automatic update that the member's own edits
block names those files - and, since 2026-11-15, repairs itself when the edits fit the new version (a member's PC appended ONE line
to library/fonts/LICENSES.md and stayed 4 days on an old version): the merge is tested first, anything not clean changes nothing.
(2026-11-10, a member's bug report: "a style whose graphics are templates cannot put them on the spoken word". The 11-07 push fixed
the template timing (studio/tplsync.py); what was left: a member style's "cruise_invest_deck_plan" or a "frank_rankings" style's
templates matched the on-the-cut names ("deck", "rank") and the plan's word was silently ignored - and the member never got the
11-07 fix: their own edit of a tool file stopped every automatic update, and autoupdate.log said only "skipped: Aborting".)
   python tools/template_word_selftest.py      (no network; builds a small page with ffmpeg test clips and a few throwaway git
                                                repositories - everything in a temp folder, never in projects/)"""
import contextlib, io, json, os, re, shutil, stat, subprocess, sys, tempfile

sys.dont_write_bytecode = True                                      # (loading the styles must not write into user_styles/)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import tplsync as TS                                    # noqa: E402

N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


def W(*pairs):
    """words from (text, start) pairs"""
    return [{"w": w, "s": float(s), "e": float(s) + 0.3} for w, s in pairs]


def place(tpl, words, shot):
    """TS.place -> (t0, why, miss); a tplsync without place() (before 2026-11-10): start() and miss None"""
    sh = {**shot, "template": tpl}
    if hasattr(TS, "place"):
        return TS.place(sh, words)
    t, why = TS.start(sh, words)
    return t, why, None


def _rm(p):
    def force(fn, path, *_):                                        # git's object files are read-only on Windows
        try:
            os.chmod(path, stat.S_IWRITE)
            fn(path)
        except OSError:
            pass
    shutil.rmtree(p, **({"onexc": force} if sys.version_info >= (3, 12) else {"onerror": force}))


SHOT = {"start": 10.0, "end": 18.0}
SAY = W(("the", 10.0), ("ship", 10.6), ("has", 11.2), ("twenty", 12.0), ("decks", 12.4), ("and", 13.0), ("deck", 14.0),
        ("eighteen", 14.4), ("cost", 15.0), ("billions", 16.4))

print("an explicit at_word beats the on-the-cut names:")
for typ in ("cruise_invest_deck_plan", "frank_rankings_label", "cruise_invest_stage_card", "deep_cover_stat", "rank_title"):
    t, why, miss = place({"type": typ, "headline_text": "DECK 18", "at_word": "eighteen"}, SAY, SHOT)
    ok(t == 14.15 and "eighteen" in why and miss == "",
       f"{typ} with \"at_word\": \"eighteen\" (said at 14.4 s) starts 0.25 s before it: {t} ({why})")
r = TS.start({**SHOT, "template": {"type": "cruise_invest_deck_plan", "at_word": "eighteen"}}, SAY)
ok(isinstance(r, tuple) and len(r) == 2 and r[0] == 14.15,
   f"start() still answers (t0, why) - the sound brief and the animation index unpack two values - with that time: {r}")
for typ in ("cruise_invest_deck_plan", "frank_rankings_label", "gta_countdown_deck", "chapter_line", "item_card"):
    t, why, miss = place({"type": typ, "title": "DECK 18", "value": 18, "label": "eighteen decks"}, SAY, SHOT)
    ok(t == 10.0 and why == "" and miss == "", f"{typ} with no at_word: still on the cut, no note ({t})")
t, why, miss = place({"type": "cruise_invest_deck_plan", "at_word": "..."}, SAY, SHOT)
ok(t == 10.0 and why == "", f"an at_word of punctuation only is no word: an on-the-cut name stays on the cut ({t})")
os.environ["YTA_TPL_ON_CUT"] = "1"
t, _, _ = place({"type": "cruise_invest_deck_plan", "at_word": "eighteen"}, SAY, SHOT)
os.environ.pop("YTA_TPL_ON_CUT")
ok(t == 10.0, f"YTA_TPL_ON_CUT=1 (the old timing): on the cut ({t})")

print("the build log's note when a plan's at_word is not used:")
t, why, miss = place({"type": "cruise_invest_deck_plan", "at_word": "eighteen", "on_cut": True}, SAY, SHOT)
ok(t == 10.0 and "on_cut" in (miss or ""), f'"on_cut": true still wins, and says so ({t}: {miss})')
t, why, miss = place({"type": "cruise_invest_deck_plan", "at_word": "decks"}, SAY, {"start": 10.0, "end": 12.9})
ok(t == 10.0 and "2.90 s long" in (miss or ""), f"a shot under 3 s stays on the cut, and says so ({t}: {miss})")
t, why, miss = place({"type": "cruise_invest_label", "at_word": "ship"}, SAY, SHOT)
ok(t == 10.0 and "0.60 s after the cut" in (miss or ""), f"a word 0.6 s after the cut: on the cut, and says so ({t}: {miss})")
r = place({"type": "cruise_invest_label", "at_word": "the"}, SAY, SHOT)
ok(r == (10.0, "", ""), f"a word said ON the cut ('the' at 10.0 s): the template on the cut is on its word - no note ({r})")
for aw, at_ in (("the", 9.97), ("1247", 10.3)):                      # (10.3 - 10.0 = 0.3000000000000007: the tolerance is 0.30)
    r = place({"type": "cruise_invest_label", "at_word": aw}, W(("in", 9.5), (aw, at_), ("was", 10.9), ("late", 12.0)), SHOT)
    ok(r == (10.0, "", ""), f"  a word said {abs(at_ - 10.0):.2f} s {'before' if at_ < 10.0 else 'after'} the cut (LEAD + 0.05 s "
                            f"at most): no note either ({r})")
t, why, miss = place({"type": "cruise_invest_deck_plan", "at_word": "dekcs"}, SAY, SHOT)
ok(t == 10.0 and "not said in this shot" in (miss or ""), f"a word not said in the shot (a typo): on the cut, and says so ({miss})")
t, why, miss = place({"type": "cruise_invest_label", "at_word": "billions"}, SAY, SHOT)
ok(t == 15.8 and "late in the shot" in (miss or "") and "0.60 s before" in (miss or ""),
   f"a word late in the shot: 2.2 s before the next cut, and how early it is ({t}: {miss})")
t, why, miss = place({"type": "cruise_invest_label", "at_word": "decks"}, SAY, SHOT)
ok(t == 12.15 and miss == "", f"a word that lands: no note ({t}, {why})")
t, why, miss = place({"type": "glass_stat", "value": 740000}, SAY, SHOT)
ok(t == 10.0 and miss == "", "a template with no at_word never gets a note (its number not said: on the cut, as before)")
CASES = [({"type": "cruise_invest_deck_plan", "at_word": "eighteen"}, SHOT), ({"type": "glass_stat", "value": 2e9}, SHOT),
         ({"type": "cruise_invest_label", "at_word": "billions"}, SHOT), ({"type": "chapter_line", "title": "x"}, SHOT),
         ({"type": "cruise_invest_label", "at_word": "decks"}, {"start": 10.0, "end": 12.9}), ({}, SHOT)]
ok(hasattr(TS, "place") and all(TS.place({**s, "template": tp}, SAY)[:2] == TS.start({**s, "template": tp}, SAY) for tp, s in CASES),
   "place() and start() give the same time and reason")

print("a page built with a member style's templates (hf_build + the sound brief, in a temp folder):")
WORK = tempfile.mkdtemp(prefix="template_word_")
SLUG = "_template_word"
proj = os.path.join(WORK, "projects", SLUG)


def ff(*a):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)


try:
    with contextlib.redirect_stdout(io.StringIO()):
        from studio import motion as M, hf_build, sounddesign as SDM

    def _tpl(name, cls, own=False):
        def fn(ctx, t0, dur, headline_text=""):                     # like a member style's template: no **kwargs, so hf_build
            ctx.clip(f'<div class="{cls}">{M.esc(headline_text)}</div>', t0, dur, 10)   # strips at_word from its call

        def fn_own(ctx, t0, dur, at_word="", headline_text=""):     # one that takes at_word ITSELF (GTA's like click: its click
            ctx.clip(f'<div class="{cls}" data-word="{M.esc(at_word)}">{M.esc(headline_text)}</div>', t0, dur, 10)   # lands on it)
        f = fn_own if own else fn
        f.__name__ = name
        return f

    TPL = {"tw_cruise_deck_plan": "twdeck", "tw_frank_rankings_label": "twrank", "tw_cruise_stage_card": "twstage",
           "tw_cruise_title_card": "twtitle"}                       # 'deck', 'rank', 'stage', 'title': all on tplsync's ON_CUT list
    OWN = {"tw_cruise_like_click": "twlike", "tw_cruise_sub_click": "twsub"}
    for name, cls in TPL.items():
        setattr(M, name, _tpl(name, cls))                          # in memory only (user_styles.register adds them the same way)
    for name, cls in OWN.items():
        setattr(M, name, _tpl(name, cls, own=True))
    os.makedirs(os.path.join(proj, "media"))
    wav = os.path.join(proj, "voice.wav")
    ff("-f", "lavfi", "-t", "37", "-i", "anullsrc=r=48000:cl=mono", wav)
    for sid in range(1, 7):
        ff("-f", "lavfi", "-t", "10", "-i", "testsrc2=s=1920x1080:r=30", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt",
           "yuv420p", os.path.join(proj, "media", f"shot_{sid}.mp4"))
    words = W(("Royal", 0.2), ("Caribbean", 0.6), ("built", 1.2), ("her", 1.6), ("with", 2.0), ("twenty", 2.6), ("decks", 3.0),
              ("and", 3.6), ("the", 4.0), ("pool", 4.4), ("sits", 4.8), ("on", 5.1), ("eighteen.", 5.4), ("It", 6.5), ("changed", 6.9),
              ("everything.", 7.4),
              ("Building", 9.3), ("the", 9.8), ("biggest", 10.2), ("ship", 10.7), ("afloat,", 11.0), ("the", 12.2), ("Icon", 12.6),
              ("of", 13.0), ("the", 13.1), ("Seas,", 13.3), ("took", 14.0), ("five", 14.4), ("years.", 14.8),
              ("She", 16.9), ("cost", 17.3), ("two", 17.8), ("billion", 18.1), ("dollars", 18.6), ("to", 19.2), ("build", 19.5),
              ("and", 20.5), ("every", 20.9), ("cabin", 21.4), ("sold", 21.9), ("out.", 22.3),
              ("When", 24.4), ("the", 24.8), ("Icon", 26.0), ("sailed,", 26.5), ("nobody", 28.0), ("was", 28.4), ("ready.", 28.7),
              ("Hit", 30.3), ("like", 30.9), ("if", 31.3), ("you", 31.5), ("agree.", 31.7),
              ("The", 32.4), ("next", 32.8), ("ship", 33.2), ("is", 33.6), ("even", 33.9), ("bigger.", 34.3))
    json.dump({"duration": 36.0, "audio": wav, "words": words}, open(os.path.join(proj, "words.json"), "w", encoding="utf-8"))
    json.dump({str(i): {"platform": "youtube", "id": f"x{i}", "title": "t", "file": f"media/shot_{i}.mp4", "from": 0, "to": 10,
                        "kind": "video"} for i in range(1, 7)}, open(os.path.join(proj, "sources.json"), "w", encoding="utf-8"))
    shots = [("tw_cruise_deck_plan", 0.0, {"headline_text": "DECK 18", "at_word": "eighteen"}),
             ("tw_frank_rankings_label", 9.0, {"headline_text": "THE BIGGEST AFLOAT", "at_word": "Icon"}),
             ("tw_cruise_stage_card", 16.6, {"headline_text": "TWO BILLION", "at_word": "Ikon"}),
             ("tw_cruise_title_card", 24.0, {"headline_text": "ICON OF THE SEAS"}),
             ("tw_cruise_like_click", 30.0, {"headline_text": "LIKE", "at_word": "like"}),           # a 2.1 s shot, 'like' 0.9 s in
             ("tw_cruise_sub_click", 32.1, {"headline_text": "SUBSCRIBE", "at_word": "subscribe"})]   # (never said)
    json.dump({"subject": "cruise ships", "motion": True, "theme": "deepdive", "style": "deepdive", "cuts_only": True, "burns": 0,
               "wipes": 0, "glitch": False, "icons": False, "captions": False,
               "shots": [{"id": k + 1, "start": st, "kind": "video", "queries": ["q"], "must_show": "the ship", "overlays": [],
                          "template": {"type": name, **tp}} for k, (name, st, tp) in enumerate(shots)]},
              open(os.path.join(proj, "plan.json"), "w", encoding="utf-8"))
    out = io.StringIO()
    os.chdir(WORK)                                                  # hf_build reads projects/<slug> from here
    try:
        with contextlib.redirect_stdout(out):
            hf_build.build(SLUG)
    finally:
        os.chdir(ROOT)
    page = open(os.path.join(proj, "hf", "index.html"), encoding="utf-8").read()
    log = out.getvalue()

    def on(cls):
        m = re.search(r'<div id="\w+" class="clip tpl[^"]*" data-start="([\d.]+)"[^>]*><div class="' + cls + '"', page)
        return float(m.group(1)) if m else None

    ok(on("twdeck") == 5.15, f"a 'deck' template pinned to 'eighteen' (said at 5.4 s) comes in at 5.15 s, not on the cut: {on('twdeck')}")
    ok(on("twrank") == 12.35, f"a 'frank_rankings' template pinned to 'Icon' (12.6 s) comes in at 12.35 s: {on('twrank')}")
    ok(on("twstage") == 16.6, f"a word that is not said in its shot: on the cut ({on('twstage')})")
    ok(on("twtitle") == 24.0, f"a title card with no at_word: on the cut as before, though 'Icon' is said mid-shot ({on('twtitle')})")
    ok("tw_cruise_deck_plan on 'eighteen" in log, "the build log says where the pinned template went")
    ok("tw_cruise_stage_card - its at_word 'Ikon' is not said in this shot" in log,
       "the build log says why a pinned word was not used: "
       + (next((x for x in log.splitlines() if "tw_cruise_stage_card -" in x), "(no line)")))
    ok(on("twlike") == 30.0 and 'class="twlike" data-word="like"' in page,
       f"a template that takes at_word itself, on a 2.1 s shot: on the cut, and the word is handed to it ({on('twlike')})")
    ok("tw_cruise_like_click - its at_word" not in log,
       "  no note for it (it puts its own moment on 'like', said 0.9 s in, wherever it starts - like GTA's like click): "
       + (next((x for x in log.splitlines() if "tw_cruise_like_click -" in x), "(no line)")))
    ok("tw_cruise_sub_click - its at_word 'subscribe' is not said in this shot" in log,
       "  but its word not said in the shot still gets the note: "
       + (next((x for x in log.splitlines() if "tw_cruise_sub_click -" in x), "(no line)")))
    old_root = SDM.ROOT
    SDM.ROOT = WORK                                                 # the sound brief reads the same temp project
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            ev = SDM.items(SLUG)[0]
    finally:
        SDM.ROOT = old_root
    deck = [e for e in ev if "tw_cruise_deck_plan" in str(e[2])]
    ok(len(deck) == 1 and abs(deck[0][0] - 5.30) < 0.002 and "full-screen" not in deck[0][2],
       f"the sound brief puts its sound on the same moment (5.15 s + 0.15): {deck}")
except Exception as e:                                              # noqa: BLE001
    ok(False, f"the page build: {type(e).__name__}: {e}")
finally:
    os.chdir(ROOT)
    _rm(WORK)

print("an automatic update the member's own edits block names their files:")
import time                                                         # noqa: E402
from studio import autoupdate as AU                                 # noqa: E402


def why(err, out=""):
    return AU._why(err, out) if hasattr(AU, "_why") else None


MEMBER = ("From https://github.com/example-owner/example-project\n   625bff3..f85c3f3  main       -> origin/main\n"
          "error: Your local changes to the following files would be overwritten by merge:\n\tstudio/motion_gamehype.py\n"
          "Please commit your changes or stash them before you merge.\nAborting\n")
w = why(MEMBER, "Updating 625bff3..f85c3f3\n")
ok(w == "your own changes to the tool's files block it (studio/motion_gamehype.py) - tell Claude: update",
   f"the member's own git output (it ends on 'Aborting'): {w}")
w = why("error: Your local changes to the following files would be overwritten by merge:\n"
        + "".join(f"\tstudio/f{i}.py\n" for i in range(5)) + "Please commit your changes or stash them before you merge.\nAborting\n")
ok(w is not None and "studio/f0.py, studio/f1.py, studio/f2.py and 2 more" in w, f"5 files: the first 3 + how many more ({w})")
w = why("From https://github.com/example-owner/example-project\n   1a403bc..9f8e7d6  main       -> origin/main\n"
        "error: unable to unlink old 'studio/x.py': Invalid argument\n")
ok(w == "error: unable to unlink old 'studio/x.py': Invalid argument",
   f"a commit id with 403 in it is no GitHub login problem: git's last line, no hint ({w})")
w = why("remote: Permission to example-owner/example-project.git denied to someone.\nfatal: unable to access "
        "'https://github.com/example-owner/example-project.git/': The requested URL returned error: 403\n")
ok(w is not None and w.endswith(" - tell Claude: connect me to GitHub") and "error: 403" in w, f"a real 403: connect me to GitHub ({w})")
w = why("remote: Repository not found.\nfatal: repository 'https://github.com/example-owner/example-project.git/' not found\n")
ok(w is not None and w.endswith(" - tell Claude: connect me to GitHub"), f"repository not found: connect me to GitHub ({w})")
w = why("fatal: unable to access 'https://github.com/example-owner/example-project.git/': Could not resolve host: github.com\n")
ok(w == "fatal: unable to access 'https://github.com/example-owner/example-project.git/': Could not resolve host: github.com",
   f"no internet: git's line as it is, no hint ({w})")
ok(why("", "") == "unknown error", "no output at all: unknown error")
w = AU._why("error: unable to unlink old 'studio/zz_held.py': Invalid argument\n", "", "locked")
ok("a program has one of the studio's files open (studio/zz_held.py)" in w, f"a file held open: the plain hint names it ({w})")
for txt, kind in (("fatal: Unable to create 'C:/x/.git/index.lock': File exists.", "lock"),
                  ("error: unable to unlink old 'a.py': Invalid argument", "locked"),
                  ("fatal: You are not currently on a branch.", "detached"),
                  ("fatal: detected dubious ownership in repository at 'C:/x'", "ownership"),
                  ("fatal: unable to access 'https://github.com/...': SSL certificate problem: unable to get local issuer certificate", "tls"),
                  ("fatal: unable to access 'https://github.com/...': The requested URL returned error: 503", "server"),
                  ("fatal: unable to access 'https://github.com/...': The requested URL returned error: 429", "server"),
                  ("fatal: unable to access 'https://github.com/...': The requested URL returned error: 403", "auth"),
                  ("remote: Repository not found.\nfatal: repository 'https://github.com/x/' not found", "notfound"),
                  ("git@github.com: Permission denied (publickey).\nfatal: Could not read from remote repository.", "auth"),
                  ("error: RPC failed; curl 28 Operation too slow. Less than 1000 bytes/sec transferred the last 300 seconds", "slow"),
                  ("fatal: unable to access 'https://github.com/...': Could not resolve host: github.com", "network"),
                  ("fatal: unable to access 'https://github.com/...': Received HTTP code 407 from proxy after CONNECT", "proxy"),
                  ("error: Your local changes to the following files would be overwritten by merge:\n\ta.py\nerror: The following untracked "
                   "working tree files would be overwritten by merge:\n\tb.py\nAborting", "edits"),
                  ("fatal: Not possible to fast-forward, aborting.", "diverged"),
                  ("fatal: You have not concluded your merge (MERGE_HEAD exists).", "unmerged"),
                  ("xcrun: error: invalid active developer path (/Library/Developer/CommandLineTools)", "git_broken")):
    k, _gh = AU._refusal(txt)
    ok(k == kind, f"refusal kind {kind}: {k} ({txt[:60]}...)")
ok(AU._kinds("error: Your local changes to the following files would be overwritten by merge:\n\ta.py\nerror: The following untracked "
             "working tree files would be overwritten by merge:\n\tb.py\n") == {"edits", "untracked"},
   "one pull naming local edits AND files in the way: both kinds")
seen = {}


class _Rec:
    """stands in for subprocess inside autoupdate: records the env _git gives git"""
    TimeoutExpired = subprocess.TimeoutExpired
    SubprocessError = subprocess.SubprocessError
    DEVNULL = subprocess.DEVNULL

    def run(self, cmd, **k):
        seen.update(k.get("env") or {})
        return subprocess.CompletedProcess(cmd, 0, "", "")


real_sp = AU.subprocess
AU.subprocess = _Rec()
os.environ["GIT_DIR"], os.environ["GIT_INDEX_FILE"] = os.path.join(tempfile.gettempdir(), "elsewhere.git"), "elsewhere.index"
try:
    AU._SSH.clear()
    AU._git("rev-parse", "HEAD")
finally:
    AU.subprocess = real_sp
    os.environ.pop("GIT_DIR", None), os.environ.pop("GIT_INDEX_FILE", None)
ok(seen.get("LC_ALL") == "C", f"git runs in English (LC_ALL=C), so the hints read its words on a German or French PC too ({seen.get('LC_ALL')})")
ok("GIT_DIR" not in seen and "GIT_INDEX_FILE" not in seen and seen.get("GIT_NO_REPLACE_OBJECTS") == "1"
   and seen.get("GIT_GRAFT_FILE") == os.devnull and seen.get("GIT_TERMINAL_PROMPT") == "0",
   "git's environment: no GIT_DIR / GIT_INDEX_FILE from the shell, replace refs + grafts off, no prompts")
ok(seen.get("GIT_HTTP_LOW_SPEED_LIMIT") == "1000" and seen.get("GIT_HTTP_LOW_SPEED_TIME") == "300" and seen.get("GIT_LITERAL_PATHSPECS") == "1",
   "L2.3 / L2.17 the low-speed limits as variables (an http.<url>.lowSpeedTime=1 key can no longer turn every pull into 'slow') and "
   "literal paths")

GT = tempfile.mkdtemp(prefix="template_word_git_")
GENV = {"GIT_CONFIG_GLOBAL": os.path.join(GT, "gitconfig"), "GIT_CONFIG_NOSYSTEM": "1"}   # the throwaway repos ignore this PC's git
GOLD = {k: os.environ.get(k) for k in GENV}                                                # config (a pull.rebase, signing...)
open(GENV["GIT_CONFIG_GLOBAL"], "w").close()
os.environ.update(GENV)
SAVED = {k: getattr(AU, k) for k in ("ROOT", "LOG", "OFFICIAL", "restart_studio", "_fix_schedule", "_canary_get", "_system_proxy",
                                     "_own_proxy")}
AU.restart_studio = lambda *a, **k: "not running"                   # (never the real studio)
AU._fix_schedule = lambda *a, **k: None                             # (never the real scheduler)
AU._canary_get = lambda: 200                                        # (never the network)
AU._system_proxy = lambda: None
AU._own_proxy = lambda remote, url: False                          # (never a direct try to the real GitHub)
N_SC = [0]
IGN = {"projects/x/a.mp4": b"\x00\x01video", "user_styles/s/style.json": b'{"mine": true}', ".env": b"GEMINI_API_KEY=mine\n"}
GITIGNORE = "/.autoupdate/\nprojects/\nuser_styles/\n.env\nautoupdate.log\n"
FONTS = "library/fonts/LICENSES.md"


def g(cwd, *a, env=None):
    r = subprocess.run(["git", "-c", "user.name=selftest", "-c", "user.email=selftest@example.invalid", *a], cwd=cwd,
                       capture_output=True, text=True, env=dict(os.environ, **(env or {})))
    if r.returncode:
        raise RuntimeError(f"git {' '.join(a)}: {r.stderr.strip()}")
    return r.stdout


def put(root, rel, data):
    path = os.path.join(root, *rel.split("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data if isinstance(data, bytes) else data.encode("utf-8"))


def rd(root, rel):
    try:
        with open(os.path.join(root, *rel.split("/")), "rb") as f:
            return f.read()
    except OSError:
        return None


def sha(b):
    import hashlib
    return hashlib.sha256(b or b"").hexdigest()


class S:
    pass


def scenario(v1, v2, crlf=False, depth=None):
    """a fresh up (bare) / dev / member trio: dev pushes v1, the member clones it, dev pushes v2 (None = the file goes). The member's
    git-ignored files (projects/, user_styles/, .env) are planted and hashed; autoupdate points at the member's copy."""
    N_SC[0] += 1
    base = os.path.join(GT, f"s{N_SC[0]}")
    s = S()
    s.up, s.dev, s.mem = (os.path.join(base, x) for x in ("up.git", "dev", "member"))
    g(GT, "init", "-q", "--bare", "-b", "main", s.up)
    g(GT, "init", "-q", "-b", "main", s.dev)
    put(s.dev, ".gitignore", GITIGNORE)
    for k, v in v1.items():
        put(s.dev, k, v)
    g(s.dev, "add", "-A"); g(s.dev, "commit", "-q", "-m", "v1"); g(s.dev, "remote", "add", "origin", s.up)
    g(s.dev, "push", "-q", "origin", "main")
    src = ("file:///" + s.up.replace("\\", "/").lstrip("/")) if depth else s.up
    g(GT, *(["-c", "core.autocrlf=true"] if crlf else []), "clone", "-q", *(["--depth", str(depth)] if depth else []), src, s.mem)
    if crlf:
        g(s.mem, "config", "core.autocrlf", "true")
    for k, v in v2.items():
        if v is None:
            g(s.dev, "rm", "-q", k)
        else:
            put(s.dev, k, v)
    g(s.dev, "add", "-A"); g(s.dev, "commit", "-q", "-m", "v2"); g(s.dev, "push", "-q", "origin", "main")
    s.v2 = g(s.dev, "rev-parse", "HEAD").strip()
    s.head0 = g(s.mem, "rev-parse", "HEAD").strip()
    for k, v in IGN.items():
        put(s.mem, k, v)
    s.ign = {k: sha(rd(s.mem, k)) for k in IGN}
    AU.ROOT, AU.LOG = s.mem, os.path.join(base, "autoupdate.log")
    forms = {s.up, s.up.replace("\\", "/"), s.up[:-4], s.up[:-4].replace("\\", "/")}
    forms |= {"file:///" + f.replace("\\", "/").lstrip("/") for f in list(forms)}
    AU.OFFICIAL = re.compile("^(" + "|".join(re.escape(f) for f in sorted(forms, key=len, reverse=True)) + r")(\.git)?/?$", re.I)
    return s


def pull(by="run"):
    with contextlib.redirect_stdout(io.StringIO()):
        rc = AU.run(by=by)
    lines = open(AU.LOG, encoding="utf-8").read().splitlines() if os.path.exists(AU.LOG) else []
    return rc, (lines[-1].split(" ", 2)[2] if lines else "")


def head(s):
    return g(s.mem, "rev-parse", "HEAD").strip()


def stashes(s):
    return [x for x in g(s.mem, "stash", "list", "--format=%H %s").splitlines() if x.strip()]


def untouched(s, what):
    ok(all(sha(rd(s.mem, k)) == s.ign[k] for k in IGN), f"  (c) {what}: projects/, user_styles/ and .env untouched")


def backups(s):
    b = os.path.join(s.mem, ".autoupdate", "backup")
    return sorted(os.listdir(b)) if os.path.isdir(b) else []


try:
    print("(a) the member's own edits that fit the new version: the update goes through, the edit stays")
    base = subprocess.run(["git", "-C", ROOT, "cat-file", "blob", f"30e9e7a:{FONTS}"], capture_output=True).stdout
    theirs = subprocess.run(["git", "-C", ROOT, "cat-file", "blob", f"origin/main:{FONTS}"], capture_output=True).stdout
    if not base or not theirs or base == theirs:
        print(f"  --  30e9e7a / origin/main:{FONTS} not in this checkout: the real-blob case is skipped")
    else:
        mine = b"- My Font: Google Fonts, SIL Open Font License 1.1 (added on my PC)\r\n"
        s = scenario({FONTS: base, "README.md": "the tool\n"}, {FONTS: theirs, "studio/new.py": "X = 1\n"}, crlf=True)
        put(s.mem, "README.md", "the tool - my own notes\n")
        g(s.mem, "stash", "push", "-q", "-m", "my own stash", "--", "README.md")
        pre = stashes(s)
        put(s.mem, FONTS, rd(s.mem, FONTS) + mine)
        ok(rd(s.mem, FONTS).count(b"\r\n") == rd(s.mem, FONTS).count(b"\n"), "a1 the member's copy is a Windows (CRLF) checkout")
        rc, line = pull()
        res = rd(s.mem, FONTS) or b""
        lfs = res.replace(b"\r\n", b"\n")
        ok(rc == 0 and head(s) == s.v2, f"a1 updated to the new version: rc {rc}, {line}")
        ok(lfs == theirs.replace(b"\r\n", b"\n") + mine.replace(b"\r\n", b"\n") and res.count(b"\r\n") == res.count(b"\n"),
           "a1   the file = the update's lines + the member's line, CRLF kept")
        bk = backups(s)
        bd = os.path.join(s.mem, ".autoupdate", "backup", bk[-1]) if bk else ""
        ok(bk and os.path.getsize(os.path.join(bd, "edits.diff")) > 0 and os.path.exists(os.path.join(bd, "files", *FONTS.split("/"))),
           f"a1   a copy of the edit: .autoupdate/backup/{bk[-1] if bk else '?'}/edits.diff + files/")
        ok(stashes(s) == pre, f"a1   the member's own stash is still there, nothing of ours left: {stashes(s)}")
        st = AU._status()
        ok(st.get("last_result") == "repaired" and not st.get("blocked_since") and "your edits to library/fonts/LICENSES.md kept" in line,
           f"a1   status: repaired; the log says the edit was kept ({st.get('last_result')})")
        ok(AU._rec().get("last_try_ok") is True and AU._rec().get("fetch_ok") is True, "a1   the record (git dir): a good attempt")
        ok(g(s.mem, "status", "--porcelain", "--untracked-files=no").strip() == f"M {FONTS}", "a1   only the member's edit is left as a change")
        untouched(s, "a1")
        s = scenario({FONTS: base}, {FONTS: theirs}, crlf=True)
        put(s.mem, FONTS, rd(s.mem, FONTS) + b"- Mixed: a bare LF line\n")
        rc, line = pull()
        res = rd(s.mem, FONTS) or b""
        ok(rc == 0 and head(s) == s.v2 and b"- Mixed: a bare LF line" in res and res.count(b"\r\n") == res.count(b"\n"),
           f"a2 an LF line in a CRLF copy: repaired, the copy's own (dominant) line ending kept: {line}")
        untouched(s, "a2")
    code1 = "import os\n\n\ndef gh_zoom():\n    return 1\n"
    code2 = code1 + "\n\ndef gh_pip():\n    return 2\n"
    s = scenario({"studio/motion_gamehype.py": code1}, {"studio/motion_gamehype.py": code2})
    put(s.mem, "studio/motion_gamehype.py", code1.replace("import os", "import os, sys"))
    rc, line = pull()
    res = (rd(s.mem, "studio/motion_gamehype.py") or b"").decode()
    ok(rc == 0 and head(s) == s.v2 and "import os, sys" in res and "def gh_pip" in res, f"a3 a code file merged cleanly: {line}")
    untouched(s, "a3")

    def crash_case(step):
        s = scenario({FONTS: "# Font licences\n- A\n", "studio/m.py": code1},
                     {FONTS: "# Font licences\n- A\n- B (new)\n", "studio/m.py": code2, "studio/new.py": "N = 1\n"})
        put(s.mem, FONTS, "# Font licences\n- A\n- Mine\n")
        put(s.mem, "studio/new.py", "N = 1\n")                     # (our own leftover of an interrupted update)
        pre = stashes(s)
        real_git, real_unlink, real_w = AU._git, AU._unlink, AU._wbytes

        def boom_git(*a, **k):
            r = real_git(*a, **k)
            if (step == "stash" and "stash" in a and "push" in a) or (step == "ff" and a[:2] == ("merge", "--ff-only")):
                raise KeyboardInterrupt(f"crash after {step}")
            return r

        def boom_unlink(p):
            real_unlink(p)
            raise KeyboardInterrupt("crash after a leftover went")

        def boom_w(p, d):
            raise KeyboardInterrupt("crash while writing")
        if step == "residue":
            AU._unlink = boom_unlink
        elif step == "write":
            AU._wbytes = boom_w
        else:
            AU._git = boom_git
        crashed = False
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                AU.run()
        except KeyboardInterrupt:
            crashed = True
        finally:
            AU._git, AU._unlink, AU._wbytes = real_git, real_unlink, real_w
        mark = os.path.exists(os.path.join(s.mem, ".autoupdate", "repair.json"))
        rc, line = pull()
        res = (rd(s.mem, FONTS) or b"").replace(b"\r\n", b"\n")
        ok(crashed and mark and rc == 0 and head(s) == s.v2 and b"- Mine" in res and b"- B (new)" in res and stashes(s) == pre
           and not os.path.exists(os.path.join(s.mem, ".autoupdate", "repair.json")),
           f"a4 a crash at step '{step}' (repair.json left: {mark}): the next run finishes it - edit kept, no stash of ours left ({line})")
        untouched(s, f"a4 {step}")
    for step in ("residue", "stash", "ff", "write"):
        crash_case(step)

    s = scenario({FONTS: "# Font licences\n- A\n", "studio/zz_held.py": "H = 1\n", "studio/other.py": "O = 1\n"},
                 {FONTS: "# Font licences\n- A\n- B\n", "studio/zz_held.py": "H = 2\n", "studio/other.py": "O = 2\n",
                  "studio/new.py": "N = 2\n"})
    put(s.mem, FONTS, "# Font licences\n- A\n- Mine\n")
    mine_b = rd(s.mem, FONTS)
    pre = stashes(s)
    if os.name == "nt":
        fh = open(os.path.join(s.mem, "studio", "zz_held.py"), "rb")      # (Python's open blocks deleting the file on Windows)
        try:
            rc, line = pull()
        finally:
            fh.close()
        st = AU._status()
        ok(rc == 1 and head(s) == s.head0 and rd(s.mem, FONTS) == mine_b and stashes(s) == pre and st.get("reason") == "locked",
           f"a5 a tool file held open by another program: nothing moved, the edit's bytes intact, no stash left ({st.get('reason')}): {line}")
    else:
        put(s.mem, "studio/other.py", "O = 2\n")                         # (the leftovers a held file leaves, written by hand)
        put(s.mem, "studio/new.py", "N = 2\n")
        print("  --  a5: no Windows file lock here - the leftovers were written by hand")
    rc, line = pull()
    bk = backups(s)
    resid = os.path.join(s.mem, ".autoupdate", "backup", bk[-1], "residue", "studio", "new.py") if bk else ""
    ok(rc == 0 and head(s) == s.v2 and b"- Mine" in (rd(s.mem, FONTS) or b"") and os.path.exists(resid),
       f"a5   closed again: the next run clears the leftovers (a copy in backup/*/residue/) and updates: {line}")
    untouched(s, "a5")

    s = scenario({"README.md": "x\n"}, {"studio/new.py": "N = 1\n"})
    put(s.mem, "studio/new.py", "N = 1\n")
    rc, line = pull()
    ok(rc == 0 and head(s) == s.v2 and "leftovers of an interrupted update cleared" in line,
       f"a6 an untracked file identical to the update's: cleared as a leftover, updated: {line}")
    untouched(s, "a6")

    py1 = 'A = 1\nB = 2\nC = 3\nD = 4\nE = 5\n'
    s = scenario({"studio/q.py": py1}, {"studio/q.py": py1.replace("A = 1", 'A = """').replace("E = 5", '"""')})
    put(s.mem, "studio/q.py", py1.replace("C = 3", 'C = 3  # """'))
    before_b = rd(s.mem, "studio/q.py")
    rc, line = pull()
    ok(rc == 1 and head(s) == s.head0 and rd(s.mem, "studio/q.py") == before_b and AU._status().get("reason") == "conflict"
       and not backups(s), f"a7 a clean text merge that would break a .py file: refused, nothing changed: {line}")
    untouched(s, "a7")

    s = scenario({"README.md": "x\n"}, {"README.md": "x\ny\n"}, depth=1)
    rc, line = pull()
    ok(rc == 0 and head(s) == s.v2 and g(s.mem, "rev-parse", "--is-shallow-repository").strip() == "false",
       f"a8 a shallow copy (--depth 1): it gets its history, then updates: {line}")

    s = scenario({"README.md": "x\n"}, {"README.md": "x\ny\n"})
    lk = os.path.join(s.mem, ".git", "index.lock")
    put(s.mem, ".git/index.lock", "")
    os.utime(lk, (time.time() - 7200, time.time() - 7200))
    rc, line = pull()
    ok(rc == 0 and head(s) == s.v2 and not os.path.exists(lk) and "removed a stale git lock" in open(AU.LOG, encoding="utf-8").read(),
       f"a9 a 2-hour-old index.lock (git killed earlier): removed, updated: {line}")
    s = scenario({"README.md": "x\n"}, {"README.md": "x\ny\n"})
    put(s.mem, ".git/index.lock", "")
    rc, line = pull()
    ok(rc == 1 and head(s) == s.head0 and AU._status().get("reason") == "lock", f"a9 a fresh index.lock (git busy): refused as 'lock': {line}")
    os.remove(os.path.join(s.mem, ".git", "index.lock"))

    print("(b) anything that is not clean changes nothing")
    gh1 = "def gh_zoom():\n    return 1\n"
    gh2 = "def gh_zoom():\n    return 1\n\n\ndef gh_pip():\n    return 2\n"
    s = scenario({"studio/motion_gamehype.py": gh1, "README.md": "the tool\n"}, {"studio/motion_gamehype.py": gh2, "studio/gh_new.py": "X = 1\n"})
    mine = "def gh_zoom():\n    return 1    # the member's own edit\n"
    put(s.mem, "studio/motion_gamehype.py", mine)
    pre = stashes(s)
    rc, line = pull()
    st = AU._status()
    ok(rc == 1 and "studio/motion_gamehype.py" in line and "tell Claude: update" in line and "not repaired" in line,
       f"b1 a real conflict in a code file names the file: {line}")
    ok(head(s) == s.head0 and rd(s.mem, "studio/motion_gamehype.py") == mine.encode() and stashes(s) == pre and not backups(s),
       "b1   nothing was changed (HEAD, the file's bytes, the stash list, no backup)")
    ok(st.get("reason") == "conflict" and st.get("files") == ["studio/motion_gamehype.py"] and st.get("skipped_runs") == 1
       and st.get("blocked_since"), f"b1   status: reason conflict, the file, 1 skipped run, paused since ({st.get('reason')}, {st.get('files')})")
    t1 = st["blocked_since"]
    rc, line = pull()
    st = AU._status()
    ok(st.get("skipped_runs") == 2 and st.get("blocked_since") == t1, "b1   a 2nd skipped run: counted, still paused since the first")
    untouched(s, "b1")
    import yta_license as YL
    LSAVE = {k: getattr(YL, k) for k in ("MACHINE_CACHE", "DEVICE_STATE", "DEVICES", "OFFICIAL_URL", "_login", "_checkin_later")}
    YL.MACHINE_CACHE, YL.DEVICE_STATE, YL.DEVICES = (os.path.join(GT, x) for x in ("machine.json", "state.json", "devices.json"))
    YL.OFFICIAL_URL, YL._login, YL._checkin_later = AU.OFFICIAL, (lambda: ""), (lambda: None)
    try:
        gq = YL.update_gate({"member": "jane@mail.com", "id": "lic1"}, root=s.mem, network=False)
        from app.server import _update_public
        pub = _update_public(gq)
        ok(gq.get("state") == "paused" and pub.get("state") == "paused" and pub.get("reason") == "conflict"
           and pub.get("files") == ["studio/motion_gamehype.py"],
           f"b2 after 2 skipped runs: the rule says paused, the page's bar gets it: {pub}")
    finally:
        for k, v in LSAVE.items():
            setattr(YL, k, v)
    g(s.mem, "checkout", "--", "studio/motion_gamehype.py")
    put(s.mem, "studio/gh_new.py", "MINE = 1\n")
    rc, line = pull()
    ok(rc == 1 and "studio/gh_new.py" in line and "tell Claude: update" in line and AU._status().get("reason") == "untracked"
       and rd(s.mem, "studio/gh_new.py") == b"MINE = 1\n", f"b3 a file of their own where the update brings one: named, kept: {line}")
    os.remove(os.path.join(s.mem, "studio", "gh_new.py"))
    put(s.mem, "README.md", "the tool - my notes\n")
    g(s.mem, "commit", "-q", "-am", "my notes")
    h = head(s)
    rc, line = pull()
    ok(rc == 1 and "fast-forward" in line.lower() and "tell Claude: update" in line and head(s) == h, f"b3 their own commit (diverged): {line}")
    untouched(s, "b3 diverged")

    def refused(v1, v2, edit, kind, what, extra=None):
        s = scenario(v1, v2)
        for k, v in edit.items():
            put(s.mem, k, v)
        if extra:
            extra(s)
        snap = {k: rd(s.mem, k) for k in list(edit) + list(v2)}
        h0 = head(s)
        rc, line = pull()
        st = AU._status()
        ok(rc == 1 and head(s) == h0 and all(rd(s.mem, k) == v for k, v in snap.items()) and not backups(s)
           and (st.get("reason") == kind or kind in str(st.get("detail"))),
           f"b3 {what}: nothing changed ({st.get('reason')} / {st.get('detail')}): {line}")
        untouched(s, f"b3 {what}")
        return s
    refused({"yta_license.py": "X = 1\n"}, {"yta_license.py": "X = 1\nY = 2\n"}, {"yta_license.py": "# mine\nX = 1\n"}, "protected",
            "an edit of a licence file")
    refused({"library/x.bin": b"\x00\x01\x02\n"}, {"library/x.bin": b"\x00\x01\x03\n"}, {"library/x.bin": b"\x00\x09\x02\n"}, "binary",
            "a binary file")
    s = scenario({"studio/gone.py": "G = 1\n", "README.md": "x\n"}, {"studio/gone.py": None})   # (2026-11-21: a release removes
    put(s.mem, "studio/gone.py", "G = 1  # mine\n")                                              #  the dev-only files)
    pre = stashes(s)
    rc, line = pull()
    bk, st = backups(s), AU._status()
    kept = g(s.mem, "show", "stash@{0}:studio/gone.py") if len(stashes(s)) == len(pre) + 1 else ""
    ok(rc == 0 and head(s) == s.v2 and rd(s.mem, "studio/gone.py") is None and kept == "G = 1  # mine\n" and len(bk) == 1
       and rd(s.mem, f".autoupdate/backup/{bk[0]}/files/studio/gone.py") == b"G = 1  # mine\n" and st.get("last_result") == "repaired"
       and "the update removed that file" in open(AU.LOG, encoding="utf-8").read(),
       f"b3 an edited file the update deletes: updated, the file gone, the edit kept in git stash (never dropped) + the backup: {line}")
    untouched(s, "b3 an edited file the update deletes")
    ok("removed" in getattr(AU, "CARRIES", ()), 'b3 CARRIES names "removed" (it is read before an update may remove files)')

    def kept_then_cut(case):                                        # (review 2026-11-23: a removed file's edit kept in git stash,
        s = scenario({"studio/gone.py": "G = 1\n", "studio/m.py": code1, "README.md": "x\n"}, {"studio/gone.py": None})  # then the
        put(s.mem, "studio/gone.py", "G = 1  # mine\n")                                                                 # next repair
        rc0, _l = pull()                                                                                                # is killed)
        kept = stashes(s)
        top0 = kept[0].split(" ")[0] if len(kept) == 1 else ""
        mine0 = g(s.mem, "show", f"{top0}:studio/gone.py") if top0 else ""
        put(s.dev, "studio/m.py", code2)
        g(s.dev, "commit", "-q", "-am", "v3"); g(s.dev, "push", "-q", "origin", "main")
        v3 = g(s.dev, "rev-parse", "HEAD").strip()
        put(s.mem, "studio/m.py", code1.replace("import os", "import os, sys"))
        real_git, real_jw = AU._git, AU._jw

        def cut_jw(p, d):                                           # S7d: killed between the 'stash' and the 'pre_top' marker writes
            r = real_jw(p, d)
            if os.path.basename(p) == "repair.json" and d.get("step") == "stash" and "pre_top" not in d:
                raise KeyboardInterrupt("killed before pre_top")
            return r

        def cut_git(*a, **k):                                       # S7b: killed right after the stash push
            r = real_git(*a, **k)
            if "stash" in a and "push" in a:
                raise KeyboardInterrupt("killed after the stash push")
            return r
        if case == "S7d":
            AU._jw = cut_jw
        else:
            AU._git = cut_git
        crashed = False
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                AU.run()
        except KeyboardInterrupt:
            crashed = True
        finally:
            AU._git, AU._jw = real_git, real_jw
        mark, mid = AU._jr(os.path.join(s.mem, ".autoupdate", "repair.json")), stashes(s)
        cut = ("pre_top" not in mark and mid == kept) if case == "S7d" else (
            mark.get("pre_top") == top0 and len(mid) == 2 and mid[1:] == kept)
        rc, line = pull()
        res = (rd(s.mem, "studio/m.py") or b"").decode()
        good = (rc0 == 0 and mine0 == "G = 1  # mine\n" and crashed and mark.get("step") == "stash" and mark.get("stash") is None and cut
                and rc == 0 and head(s) == v3 and "import os, sys" in res and "def gh_pip" in res
                and not os.path.exists(os.path.join(s.mem, ".autoupdate", "repair.json"))
                and "an interrupted update repair was rolled back: your edits are as they were" in open(AU.LOG, encoding="utf-8").read())
        return s, good, kept, stashes(s), line
    s, good, kept, after, line = kept_then_cut("S7d")
    ok(good and after == kept, f"b3 S7d a removed file's edit kept in git stash, then the next repair killed between its 'stash' and "
                               f"'pre_top' marker writes (repair.json: step stash, no pre_top): the next run keeps that entry (never taken "
                               f"as the killed repair's own), rolls back and updates ({len(kept)} entry -> {len(after)}): {line}")
    untouched(s, "b3 S7d")
    s, good, kept, after, line = kept_then_cut("S7b")
    ok(good and after == kept, f"b3 S7b the same, the next repair killed right after its stash push (pre_top = the kept entry): the new "
                               f"entry is the repair's own - rolled back and dropped -, the kept entry stays ({len(kept)} entry -> "
                               f"{len(after)}): {line}")
    untouched(s, "b3 S7b")
    refused({"README.md": "x\n"}, {"README.md": "x\ny\n"}, {}, "unmerged", "an unfinished merge (MERGE_HEAD)",
            extra=lambda s: put(s.mem, ".git/MERGE_HEAD", g(s.mem, "rev-parse", "HEAD")))
    refused({"README.md": "x\n"}, {"README.md": "x\ny\n"}, {}, "detached", "not on a branch (detached)",
            extra=lambda s: g(s.mem, "checkout", "-q", "--detach"))
    refused({"README.md": "x\n"}, {"README.md": "x\ny\n"}, {}, "noremote", "the remote set to another copy",
            extra=lambda s: (g(GT, "clone", "-q", "--bare", s.up, s.up[:-4] + "_copy.git"),
                             g(s.mem, "remote", "set-url", "origin", s.up[:-4] + "_copy.git")))
    refused({"README.md": "x\n"}, {"README.md": "x\ny\n"}, {}, "noremote", "a url.insteadOf redirect (only get-url shows it)",
            extra=lambda s: (g(GT, "clone", "-q", "--bare", s.up, s.up[:-4] + "_mirror.git"),
                             g(s.mem, "config", f"url.{s.up[:-4]}_mirror.git.insteadOf", s.up)))

    s = scenario({"README.md": "x\n"}, {"README.md": "x\ny\n"})
    os.makedirs(os.path.join(s.mem, ".autoupdate"), exist_ok=True)
    holder = subprocess.Popen([sys.executable, "-c", (
        "import os,sys,time\nfd=os.open(sys.argv[1],os.O_RDWR|os.O_CREAT)\n"
        "if os.name=='nt':\n import msvcrt;os.lseek(fd,0,0);msvcrt.locking(fd,msvcrt.LK_NBLCK,1)\n"
        "else:\n import fcntl;fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)\nprint('locked',flush=True)\ntime.sleep(30)\n"),
        os.path.join(s.mem, ".autoupdate", "lock")], stdout=subprocess.PIPE, text=True)
    try:
        ready = holder.stdout.readline().strip() == "locked"
        rc, line = pull()
    finally:
        holder.kill(); holder.wait()
    ok(ready and rc == 3 and head(s) == s.head0 and "another update is running" in line, f"b4 another process holds the update lock: rc {rc}: {line}")

    s = scenario({FONTS: "# Font licences\n- A\n"}, {FONTS: "# Font licences\n- A\n- B\n"})
    g(s.mem, "fetch", "-q", "origin")
    g(s.mem, "remote", "set-url", "origin", "https://github.com/example-owner/example-project.git")
    g(s.mem, "config", "http.proxy", "http://127.0.0.1:9")            # (GitHub unreachable: a dead proxy, nothing leaves this PC)
    put(s.mem, FONTS, "# Font licences\n- A\n- Mine\n")
    AU.OFFICIAL = SAVED["OFFICIAL"]
    rc, line = pull()
    st, rec = AU._status(), AU._rec()
    ok(rc == 0 and head(s) == s.v2 and b"- Mine" in (rd(s.mem, FONTS) or b"") and st.get("offline") is True and rec.get("fetch_ok") is False
       and rec.get("last_try_ok") is False, f"b5 offline: the update fetched before goes in (repaired), the failed fetch still counts: {line}")
    untouched(s, "b5")

    s = scenario({"README.md": "x\n"}, {"README.md": "x\ny\n"})
    with contextlib.redirect_stdout(io.StringIO()):
        AU.hold(30)
    sk0 = int(AU._status().get("skipped_runs") or 0)
    rc, line = pull(by="task")
    rec = AU._rec()
    ok(rc == 1 and head(s) == s.head0 and AU._status().get("last_result") == "held" and int(AU._status().get("skipped_runs") or 0) == sk0
       and rec.get("last_try") and rec.get("last_try_ok") is False, f"b6 Claude holds the copy: the task's run waits (an attempt, no skipped run): {line}")
    rc, line = pull(by="run")
    ok(rc == 0 and head(s) == s.v2, f"b6   a run Claude starts by hand goes through the hold: {line}")
    with contextlib.redirect_stdout(io.StringIO()) as out:
        r2, r3, r4 = AU.hold(5), AU.hold(5), AU.hold(5)
    ok((r2, r3, r4) == (0, 0, 1) and "refused" in out.getvalue(), f"b6   a 4th hold in one day is refused ({r2}, {r3}, {r4})")
    AU.release()
    print("(d) the three reviews (2026-11-15): one check per finding")
    # L3.2: a path that holds a refusal word is no refusal
    code_a = "import os\n\n\ndef a():\n    return 1\n"
    code_b = code_a + "\n\ndef b():\n    return 2\n"
    s = scenario({"studio/netproxy.py": code_a}, {"studio/netproxy.py": code_b})
    put(s.mem, "studio/netproxy.py", code_a.replace("import os", "import os, sys"))
    rc, line = pull()
    res = (rd(s.mem, "studio/netproxy.py") or b"").decode()
    ok(rc == 0 and head(s) == s.v2 and "import os, sys" in res and "def b" in res,
       f"L3.2 a clean edit to studio/netproxy.py (\"proxy\" in its path) is repaired like any other: {line}")
    untouched(s, "L3.2")
    ok(AU._kinds("error: Your local changes to the following files would be overwritten by merge:\n\tstudio/permission_denied.py\n"
                 "\tapp/proxy_login_api.py\n") == {"edits"}, "L3.2 git's own file list never names a kind (permission_denied.py, proxy_login)")
    # L1.5: a line that breaks off, a damaged repository, a full disk
    for txt, kind in (("error: RPC failed; curl 92 HTTP/2 stream 5 was not closed cleanly: CANCEL (err 8)\nfatal: early EOF", "transfer"),
                      ("error: RPC failed; curl 18 transfer closed with outstanding read data remaining\nfatal: early EOF", "transfer"),
                      ("error: RPC failed; curl 56 Recv failure: Connection was reset", "transfer"),
                      ("fetch-pack: unexpected disconnect while reading sideband packet", "transfer"),
                      ("error: object file .git/objects/3f/1a2b is empty\nfatal: loose object 3f1a2b is corrupt", "corrupt"),
                      ("error: bad signature 0x00000000\nfatal: index file corrupt", "corrupt"),
                      ("fatal: bad object refs/remotes/origin/main", "corrupt"),
                      ("error: unable to write file .git/objects/pack/tmp_pack_x: No space left on device", "disk"),
                      ("fatal: Unable to create 'C:/x/.git/index.lock': No space left on device", "disk")):
        k, _gh = AU._refusal(txt)
        ok(k == kind, f"L1.5 refusal kind {kind}: {k} ({txt[:50]}...)")
    ok("tell Claude: update" in AU._why("fatal: index file corrupt", "", "corrupt") and "full" in AU._why("No space left on device", "", "disk"),
       "L1.5 their own plain hints (a damaged copy: git checks it, downloads again; a full disk: free some space)")
    # L1.5: a proxy of git's own that does not answer: tried once without it
    s = scenario({"README.md": "x\n"}, {"README.md": "x\ny\n"})
    g(s.mem, "config", "remote.origin.proxy", "http://127.0.0.1:9")
    real_git = AU._git
    tried = []

    def dead_proxy(*a, **k):
        if a[:2] == ("pull", "--ff-only"):
            tried.append(tuple(k.get("cfg") or ()))
            if "remote.origin.proxy=" not in (k.get("cfg") or ()):
                return subprocess.CompletedProcess(a, 1, "", "fatal: unable to access 'https://github.com/example-owner/example-project.git/': "
                                                            "Failed to connect to 127.0.0.1 port 9 after 2 ms: Couldn't connect to server\n")
        return real_git(*a, **k)
    AU._git, AU._own_proxy = dead_proxy, SAVED["_own_proxy"]      # (its remote is a folder here: the direct try stays on this PC)
    try:
        rc, line = pull()
    finally:
        AU._git, AU._own_proxy = real_git, (lambda remote, url: False)
    ok(rc == 0 and head(s) == s.v2 and len(tried) == 2 and "remote.origin.proxy=" in tried[1] and "proxy setting" in open(AU.LOG).read(),
       f"L1.5 a dead proxy in git's settings: the update is tried once without it and goes through, the log says so ({tried})")
    # L2.5: only a 5xx / 429 from GitHub makes a "not found" GitHub's own outage
    for status, want in ((0, "notfound"), (403, "notfound"), (503, "server"), (429, "server")):
        s = scenario({"README.md": "x\n"}, {"README.md": "x\ny\n"})
        AU._canary_get = lambda st=status: st

        def nf(*a, **k):
            if a[:2] == ("pull", "--ff-only"):
                return subprocess.CompletedProcess(a, 128, "", "remote: Repository not found.\nfatal: repository 'https://github.com/x/' not found\n")
            return real_git(*a, **k)
        AU._git = nf
        try:
            pull()
        finally:
            AU._git = real_git
            AU._canary_get = lambda: 200
        ok(AU._rec().get("kind") == want, f"L2.5 not found while GitHub's organisation answers {status or 'nothing'}: {AU._rec().get('kind')} "
                                          f"(a hosts line that blocks api.github.com is no outage)")
    # L1.7: a main Papa Tahibou TALL rewrote is no member's own commits
    s = scenario({"a.py": "A = 1\n"}, {"a.py": "A = 2\n"})
    g(s.mem, "pull", "-q", "--ff-only", "origin", "main")
    g(s.dev, "reset", "-q", "--hard", "HEAD~1")
    put(s.dev, "a.py", "A = 3\n")
    g(s.dev, "commit", "-q", "-am", "v2 rewritten")
    g(s.dev, "push", "-q", "-f", "origin", "main")
    h0 = head(s)
    rc, line = pull()
    st = AU._status()
    ok(rc == 1 and head(s) == h0 and st.get("reason") == "rewritten" and AU._rec().get("kind") == "rewritten" and "rewritten on GitHub" in line,
       f"L1.7 a force-pushed main, the member's copy clean: 'rewritten' (a 7-day grace), never 'your own commits' - nothing changed: {line}")
    # L1.8: an interrupted repair + an edit made after the crash: that edit stays
    s = scenario({FONTS: "# Font licences\n- A\n"}, {FONTS: "# Font licences\n- A\n- B (new)\n"})
    put(s.mem, FONTS, "# Font licences\n- A\n- Mine\n")
    pre = stashes(s)
    real_w = AU._wbytes

    def boom_w(p, d):
        raise KeyboardInterrupt("crash while writing")
    AU._wbytes = boom_w
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            AU.run()
    except KeyboardInterrupt:
        pass
    finally:
        AU._wbytes = real_w
    put(s.mem, FONTS, "# Font licences\n- A\n- B (new)\n- Mine, written again after the crash\n")
    after_crash = rd(s.mem, FONTS)
    rc, line = pull()
    ok(rd(s.mem, FONTS) == after_crash and len(stashes(s)) == len(pre) + 1 and "changed again since" in open(AU.LOG).read(),
       f"L1.8 a repair cut off at 'write', the file edited again before the next run: that edit is kept (never the old result over it), "
       f"the stash entry stays: {line}")
    untouched(s, "L1.8")
    # L1.9: a program writes the file between the test and the stash: its newest content is kept
    s = scenario({FONTS: "# Font licences\n- A\n"}, {FONTS: "# Font licences\n- A\n- B (new)\n"})
    put(s.mem, FONTS, "# Font licences\n- A\n- Mine\n")
    pre = stashes(s)

    def racing(*a, **k):
        if "stash" in a and "push" in a:
            put(s.mem, FONTS, (rd(s.mem, FONTS) or b"") + b"- Mine, written meanwhile\n")
        return real_git(*a, **k)
    AU._git = racing
    try:
        rc, line = pull()
    finally:
        AU._git = real_git
    res = (rd(s.mem, FONTS) or b"").replace(b"\r\n", b"\n")
    ok(rc == 0 and head(s) == s.v2 and b"- Mine, written meanwhile" in res and b"- B (new)" in res and len(stashes(s)) == len(pre) + 1
       and "changed while the update ran" in open(AU.LOG).read(),
       f"L1.9 a write between the merge test and the stash: merged again with the newest content, the stash entry kept ({res[-60:]!r})")
    untouched(s, "L1.9")
    # L2.4: a lock FILE that cannot be used is never "another update runs"
    s = scenario({"README.md": "x\n"}, {"README.md": "x\ny\n"})
    os.makedirs(os.path.join(s.mem, ".autoupdate", "lock"), exist_ok=True)       # (a folder where the lock file goes)
    rc, line = pull()
    ok(rc == 0 and head(s) == s.v2 and AU._status().get("last_result") == "updated",
       f"L2.4 a folder in the lock file's place: the git dir's lock is used, the update goes through (never exit 3): {line}")
    s = scenario({"README.md": "x\n"}, {"README.md": "x\ny\n"})
    os.makedirs(os.path.join(s.mem, ".autoupdate", "lock"), exist_ok=True)
    os.makedirs(os.path.join(s.mem, ".git", "yta-update.lock"), exist_ok=True)
    rc, line = pull()
    log = open(AU.LOG, encoding="utf-8").read()
    ok(rc == 0 and head(s) == s.v2 and "the update lock cannot be used" in log and AU._status().get("lock_unusable"),
       "L2.4 ...no lock file usable at all: the run goes on without one and says so (the status records it)")
    # L2.7: release never gives a hold back; a held run is recorded as "held"
    s = scenario({"README.md": "x\n"}, {"README.md": "x\ny\n"})
    with contextlib.redirect_stdout(io.StringIO()) as out:
        rs = [AU.hold(5), AU.release(), AU.hold(5), AU.release(), AU.hold(5), AU.release(), AU.hold(5)]
    ok(rs == [0, 0, 0, 0, 0, 0, 1] and "refused" in out.getvalue(), f"L2.7 hold / release / hold...: the 4th hold of the day is refused ({rs})")
    s = scenario({"README.md": "x\n"}, {"README.md": "x\ny\n"})
    with contextlib.redirect_stdout(io.StringIO()):
        AU.hold(30)
    os.remove(os.path.join(s.mem, ".autoupdate", "hold.json"))
    rc, line = pull(by="task")
    ok(rc == 1 and AU._rec().get("kind") == "held" and AU._rec().get("kind_since", {}).get("held"),
       f"L2.7 the hold lives in the git record (deleting hold.json changes nothing); a held run is recorded as kind 'held': {line}")
    with contextlib.redirect_stdout(io.StringIO()):
        AU.release()
    # L3.9: an update that went in offline ends "paused since"
    s = scenario({FONTS: "# Font licences\n- A\n"}, {FONTS: "# Font licences\n- A\n- B\n"})
    g(s.mem, "fetch", "-q", "origin")
    g(s.mem, "remote", "set-url", "origin", "https://github.com/example-owner/example-project.git")
    g(s.mem, "config", "http.proxy", "http://127.0.0.1:9")
    AU._status_put(blocked_since=time.time() - 86400, skipped_runs=3, reason="conflict", files=["x.py"])
    AU.OFFICIAL = SAVED["OFFICIAL"]
    rc, line = pull()
    st = AU._status()
    ok(rc == 0 and head(s) == s.v2 and st.get("offline") is True and not st.get("blocked_since") and not st.get("skipped_runs")
       and not st.get("reason"), f"L3.9 the update fetched before went in offline: no 'paused since' any more ({st.get('blocked_since')}): {line}")
    # L2.17: a tracked name with [ ] is a name, never a pattern
    s = scenario({"docs/a[1].md": "one\n", "docs/a1.md": "other\n"}, {"docs/a[1].md": "one\nupdate\n"})
    put(s.mem, "docs/a[1].md", "mine\none\n")
    put(s.mem, "docs/a1.md", "other - my own edit\n")
    rc, line = pull()
    ok(rc == 0 and head(s) == s.v2 and rd(s.mem, "docs/a1.md") == b"other - my own edit\n" and b"mine" in (rd(s.mem, "docs/a[1].md") or b""),
       f"L2.17 the repair of docs/a[1].md leaves docs/a1.md's own edit alone (literal paths): {line}")
    untouched(s, "L2.17")
    # L3.3: a refusal notes the HEAD it left and the main it fetched
    s = scenario({"studio/m.py": "def f():\n    return 1\n"}, {"studio/m.py": "def f():\n    return 2\n"})
    put(s.mem, "studio/m.py", "def f():\n    return 3  # mine\n")
    pull()
    st = AU._status()
    ok(st.get("head") == s.head0 and st.get("track") == s.v2, "L3.3 a refusal notes the HEAD it left and the main it fetched (a hand update clears the bar)")
except Exception as e:                                              # noqa: BLE001
    import traceback
    traceback.print_exc()
    ok(False, f"the git simulation: {type(e).__name__}: {e}")
finally:
    for k, v in SAVED.items():
        setattr(AU, k, v)
    for k, v in GOLD.items():
        os.environ.pop(k) if v is None else os.environ.__setitem__(k, v)
    _rm(GT)

print(f"\n{N['ok']} ok, {N['bad']} failed")
sys.exit(1 if N["bad"] else 0)
