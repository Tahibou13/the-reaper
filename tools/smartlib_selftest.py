"""Smart finder, build stages 1 + 2 (studio/smartlib.py) - fully offline: no network, no picture model (stand-ins), temp projects and
a temp library (the real library/smart is never touched).

    .venv\\Scripts\\python.exe tools\\smartlib_selftest.py      -> "ALL OK (N checks)" or every failed check

1. ingest: a finished video's KEPT shots go into the library - never a shot the review still calls a miss, a Faster near miss, a
   redo nobody looked at again, a card, a website screenshot, library stock, an AI image or another creator's gameplay - each with
   its licence (cc / standard), credit, words, must_show, names, places, species, embedding (+ the model and gate._GATE_V), dHash
   (pictures), niche / channel, project, dates and uses; a COPY (never a link); a 2nd ingest adds nothing; never from a commentary
   / GTA 6 video (its licence mode forbids reuse) or from a video nobody reviewed
2. backfill: every finished b-roll project once (the shots its review kept, while media/ still holds them); render parts, shorts
   desks and unfinished projects never; the same picture from another site is one row
3. search: ranked by the picture check, the 0.3 floor, the entity rule (a tiger-shark row never fills a great-white line - even
   when its picture score is the best; an Abilene, Kansas row never an Abilene, Texas line; Shark Tank never a shark line), and the
   batched score is gate.score_emb's own number
4. the 30-day rule, per channel
5. Claims: one row once per video, a picture the video shows already (dHash) never again, a YouTube window the video holds never
6. THE LOCK: 9 finished videos in the niche -> no library round, 10 -> the round; smart_reuse off -> none; "X/10 videos in this niche"
7. the library round in a stubbed footage fetch: the filled shots never searched / downloaded, the rest fetched as before,
   sources.json + CREDITS.md credit the original upload, the use is recorded at once; a redo has no round (stage 3)
8. two ingests of one video at once (two processes): one row per item, no use twice, no temp file or lock left
9. the hooks: the page's join (app/jobs.py s_join, after CREDITS.md) and render_parts.join_and_qc (the console, the assembly line,
   the cloud join) start the ingest; a project outside this studio's projects/ folder never
10. a review VERDICT only: the line check alone, a look never merged, a NOT DONE batch, a redo's kept clip ("kept") and a clip a
   redo brought after the shot's last look ("redo_at") are never "kept" - a later look that passed it is
11. the copy is the window the fetch's own cut test cleared (a REAL clip with a hard cut in its unchecked 3 s tail): the library
   holds the window only, and the round refuses a row whose shown part holds a cut (an old row stored whole)
12. the round runs THIS line's checks: a caption bar / a slide / a logo picture kept for a line about screens, slides or logos never
   fills an ordinary line; the line's own broadcaster's corner bug passes there only; a black clip never
13. the niche: a catalog style is no niche (10 unrelated Documentary videos unlock nothing), a member's own style / NICHE MATCH
   tune is one, a style pack is none
14. Autopilot: a run from before runs kept their channel is the FIRST channel's (autopilot._run_cid), never today's; a gone run
   names no channel
15. a row whose library file is gone gets it back from the next video that keeps the same moment / picture (the lib branch too)
16. the round's filters each refuse alone (avoid / avoid_lib / avoid_photos / channel bans, too short, archive, licence mode of the
   video), a model / _GATE_V change re-embeds, a gone file is never offered, a stale lock is taken over, the review's refusal of a
   library shot reaches its row, `ingest --join` backfills
17. robustness: an ingest killed mid-copy / while it holds the lock (the next one heals: no duplicate, no temp, no lock left), an
   old project without the newer fields, a studio folder with a non-English name ('مستندات Café')
Stages 3-5 + the rebase onto main (2026-11-16; the PLAN's section 4 with the critic's corrections):
18. the release switch, OPEN for every member since the unlock (2026-11-17, the owner): UNLOCKED and GROW True with no tester's
   switch (the round fills, a join starts the ingest), YTA_SMARTLIB_NEED ignored (Papa Tahibou TALL's 10 can never be lowered by an env var); a
   FUTURE LOCK (UNLOCKED False) still shuts the round / tier / fill with one 'coming soon' line (a whole line under the fetch lanes'
   line lock), its testers' YTA_SMARTLIB_UNLOCK / _NEED / _GROW count again, status / search / trim always; the kill switch
   YTA_NO_SMARTLIB=1 stops the reuse (its own line) and the growing; What's new: the unlock's NEW entry on top (above V5 and the
   V5.1 entries, plain words, no UNLOCK_NOTES copy left); the page's live state (GET /api/smartlib unlocked + growing, the form's
   line released, the 'coming soon' chip hidden until a future lock shows it); the make-video skill without 'coming soon'
19. the rebase: the text-screen test reads the line ALONE (gate.LineWords - proof: the branch's plain string let it through), a
   '... | Videohive' title, ffprobe's bytes (errors='replace'), the detached end (marker + PYTHONIOENCODING, __main__ through
   hard_exit), the round INSIDE the team's YouTube turn with no YouTube request, F1's verified mark through searches.json
20. 2b: another library's 'lib' id / the same id on another item never trusted (lib_uid + the item), refusals only from a look that
   SAW the library clip (near stored, never retiring; NOT DONE nothing), model numbers (Sunseeker 68 vs 76, a line's Learjet 45 -
   proof: without the rule it passed), the ingest's own output on a cp1252 stdout, no re-embedding in the round (embed_pass does
   it), silence on GTA 6 / commentary, every voice-over language since x F2 (a French one, a Dutch one: section 36 reads them)
21. 3.1: one product a shot = gate.score_emb's number within 1e-4 (500 rows, 1 and 2 frames)
22. 3.2: refuse() once per video + shot, 2 refusals retire (never offered again), avoid_lib from redo / the page's Replace /
   _redo_check's refusal of a library pick (its row learns it)
23. 3.3: the redo tier inside the real _do_shot (a hard miss before any search, a soft one never under its old clip, avoid_lib,
   nothing fits = the old clip back), two lanes never one row, an assembly-line shot asks it
24. 3.4: a kept 'nothing found' filled by the first fetch's round
25. 3.5 / 3.6: fill after the job's clips (one use a video, SRC_CAP, never the clip before, plan cards / GTA / commentary out),
   hardmiss runs it before the card agent
26. 3.7: the subject lock (a Sunseeker row never on a Nordhavn video's generic line - proof: its score was high), topic videos free
27. 4.1 / 4.2: the cap (20 GB or 10 %, a member may only lower it), held DURING the copy and above the free-disk floor, trim's order /
   48 h / an open file, file-less rows keep their embedding
28. 4.1b: never in OneDrive (the per-user folder) - 29. 4.3: free_space stores before media/ goes, never stops on an error -
30. 4.4: a past video's niche - 31. 4.5: the API + OPEN routes - 32. 4.9: a Fast-export video is finished + the SMART FINDER line
33. the 11-16 code review's findings (each check fails on c471bec): fill / hardmiss never delete a shot's own photo when the
   library's picture is on screen already (1), a voice-over in a language vlang has no words for is not English (2 - section 20;
   since x F2 it is read in English, as a French one),
   GROW (off until the unlock) + ONE background step at a time (3 - with section 18), cap_gb 0 is 0 bytes and the page's field takes 0-20 (4 - section
   27), a library pick of a subject photo / a film's frame keeps that mark through the soft redo's checks (5), a join's backfill
   names no other video in the joined video's log (6), free_space stores a video with AI pictures too (7 - section 29), the redo
   tier's line through the lanes' line lock (9 - section 18)
34. stage 6's fix (the boat test, 2026-11-16: 8 of 10 library shots showed another entry's boat on lines that say "she"): ingest
   stores what a row is about (its shot's list entry / the video's one subject); in a top list a row of another entry is refused
   on a line that names nothing - by its stored entry, its title, its names or its video's subject (proof: without the lock each
   passed at 0.8) -, a row that names nothing stays usable, a line that names the row's thing takes it, the intro takes no named
   row; a row from before the column reads its source plan (about_pass stores it; its project gone: its stored subject), an old
   library gets the column; the redo tier, fill and the first round obey it; a one-subject video never takes another named
   subject (proof: it passed before), --subject none has no lock; the review prompt carries each shot's entry; fill's 2nd cut
   keeps its entry; plan_gemini.finish never calls an empty subject a named subject
35. stage 6, round 2 (the 11-16 verifier's findings): what a clip SHOWS - its title first (a lone name as its head 'LATITUDE |
   ...' / 'Alioth - ...', a yard 'Latitude Yachts', a code model 'Sanlorenzo SX88', 'Oasis 40M'), then the names of its line
   ('alioth' on an explorer-yacht line), then its entry unless the title is scenery / a place (the Svalbard drone, the Lofoten
   sailing film, the Mavic 3 drone stay usable on every line); each refused row passed without the lock; a category subject stores nothing; a
   lower-case voice-over and a name said with its number name it; a bare countdown heading ('2. Polar Bound') is an entry and a
   plan made before it has those shots of no entry (the lock, the review's ENTRY lines); review fill's own pool never lends
   another entry's / another boat's clip - the library's Arksen 85 clip on a Hanse Explorer line by its row (proof: it lent one)
36. x F2 (2026-11-17, the main PC's verifier, note 3): a non-English voice-over reuses, its lines read in English - a French
   tiger-shark line (its caption) never takes the great white, a French great-white line of a plan made before the caption (its
   first 2 searches) never the tiger shark at 1.0, 'En Floride' refuses the Philippines surge (proof: read as fetch reads them,
   both passed); the picture check's English words; the round, the redo tier (the fetch's own context untouched) and fill; a
   subject in the voice-over's language; the rows a French video stores carry English places / species an English line judges.
   Its code review (2026-11-17): the English reading's names - 'Pelé' said is 'pele' (accents off), 'Poutine' Putin where its own
   caption writes it - so a generic football row never fills the Pelé line; an Arabic line (no Latin letter) without its caption
   takes no row, with it a generic EV row is refused on its Tesla line; the lower-case leniency reads the voice-over's own words
   only ('Storm clouds over the open sea' never names the yacht Sea Cloud); 'La Alhambra de Granada' names no Grenada
37. the boat re-test (2026-11-17, not passed): a row that shows a thing of a class (a boat, a vehicle, an aircraft, a train, a
   building, a person - its title / its line's must_show say so) and names none is an UNKNOWN one: never on a line about a named
   thing of that class (a list entry, the video's one subject) - THE REAL CASE: library row #20 as stored (the Svalbard drone kept
   'from yacht' on run A's Latitude line - a tall ship in the bay) on shot 32 (Polar Bound) is refused (proof: every other rule
   passed it), row #19 (the Mavic 3 drone, no boat) still fills it, the intro takes either; a car for a named car, a person for a
   named person. The 30-day rule counts a use marked 'refused' whose clip stayed in that video (the redo kept it: run B's shot 23
   came back in the same channel 9 h later) or whose video is gone - never one the redo replaced. Review fill's donor (PoolLock,
   LIVE for every member - Papa Tahibou TALL: "1 softer", "not everyone is doing boats") has fill's own SOFT rule (_live_why): refused only
   when it names / was kept for a specific thing of the line's class that is not the line's own - shot 17's 'Sailing Florence'
   clip (its series names the yacht Florence: the uploader's own thing) never fills a Northabout line, a clip kept for the Ford
   Mustang never the Tesla Model 3's; an unknown boat / an unnamed car and a name or place the line says that the donor does not
   pass (the library row of the same clip is still refused); a countdown's number is no model ('Number 9. Hanse Explorer.' never
   reads 'hanse 9'): the HANSE EXPLORER clip still fills its heading line (the re-test's shot 1)
38. THE HARD SHOT (2026-12-01): reuse_ok(hard=True) passes the niche lock only (0/10 here) - the kill switch, the release switch,
   reuse off and a commentary / GTA 6 / no-reuse video still say no; tier(): the redo tier stays locked (its line), the hard
   shot's is made quietly (one tier a run); Tier.pick(hard=True): the row marked lib_hard, its use recorded, the 30-day rule held,
   the fetch's face check run (an ordinary pick: its checks as always). The fetch itself: tools/hardlib_selftest.py
39. THE OPEN LIBRARY (2026-12-01, the owner: no 10-video lock, "adapt to what's new") behind its ONE switch YTA_SMARTLIB_OPEN -
   off by default (OPEN_DEFAULT False: the niche lock exactly as before), read at once (.env's line first, then the environment;
   OPEN_DEFAULT True = its release, 0 turns it off). On: no niche lock on any reuse path (a niche with no finished video, a video
   of no niche; reuse off, the kill switch, the release switch and a commentary / GTA 6 / no-reuse video still say no); the first
   fetch's round takes a row before the search only at a strong, fresh match (STRONG 0.5 = review.POOL_FILL_MIN for a row a
   review kept today, 0.75 kept 30 days ago, 0.90 at 59, never 60+ days - on the model's own logit: the same step of evidence every
   10 days): of 7 rows kept 1, 10, 40 and 90 days ago it fills 3 of 6 shots - a
   weak row (0.4), an old one (0.8 at 40 days) and a stale one (1.0 at 90 days) leave their shots to the search, a fresher row
   (0.8, 10 days) beats an older one (1.0, 40 days); every pick passed the round's own filters first (_best); its lines say why
   (one "waits" line per shot it leaves: its best row's score, age and bar), where the other shots go (the community library,
   then a fresh search) and its seconds; a shot whose row a check left out is counted as such, never "nothing fits"; today's rule
   (the switch off, an unlocked niche) fills all 6. After the search the library is the fallback at FLOOR, any age (THE HARD
   SHOT's pick - fetch._lib_after); BEFORE a redo's search the redo tier holds the round's gate (the old 0.8 row waits). The age
   is the last review that KEPT a clip of the row a search found (a row kept again is fresh again, a pick alone is not, and a
   library reuse its review kept - "kept_lib" through the real ingest - is not either, nor one an old ingest wrote "kept": its
   video's sources.json names the row; a search's own find of its window elsewhere is); ONE CHANNEL: its own rows come back only
   after 30 days, so its bar starts at 0.75; a pick a redo replaced ("replaced") holds the channel only while it is on screen; the
   30-day rule, the copy checks and the licence mode hold - across the two libraries a picture by its url, never a near dHash (the
   Moon and Jupiter); show / status (and where it read the switch: open_where) / search / the page (open, never / reuse for a GTA 6
   / commentary style or reuse off, 6 strings in the 7 languages) say "from your first video", never X/10; the release list (every
   text that states the 10-video lock, a new What's new entry, the timed-run words) is complete; the module text and the make-video
   skill
"""
import array, contextlib, hashlib, io, json, math, os, random, re, shutil, sqlite3, subprocess, sys, tempfile, time, zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
try:
    sys.stdout.reconfigure(errors="backslashreplace")        # (section 17's Arabic folder name never crashes a cp1252 pipe)
except Exception:                                           # noqa: BLE001
    pass
TMP = tempfile.mkdtemp(prefix="smartlib_selftest_")
for k in ("YTA_PROXY", "YTA_PROXIES", "YTA_LANES_DIRECT", "YTA_MAX_LANES", "YTA_LANES_COOKIES", "YTA_FETCH_LANES", "http_proxy",
          "HTTP_PROXY", "https_proxy", "HTTPS_PROXY", "YTA_NO_SMARTLIB", "YTA_NO_GATE", "YTA_SMARTLIB_UNLOCK", "YTA_SMARTLIB_GROW",
          "YTA_SMARTLIB_NEED", "YTA_SMARTLIB_DIR", "YTA_NO_PHOTO_FALLBACK", "YTA_FETCH_INBOX", "YTA_SMARTLIB_OPEN"):
    os.environ.pop(k, None)                                     # the member's own settings never leak into the dry run
os.environ.update(NO_PROXY="", no_proxy="", YTA_SOURCING_QUEUE="0", YTA_NO_POOL="1", YTA_FETCH_NO_SHEETS="1",
                  YTA_AUTOPILOT_DIR=os.path.join(TMP, "autopilot"), YTA_NO_GATE_CACHE="1",
                  YTA_NO_COMMUNITYLIB="1")                      # (2026-12-01: a redo asks the community index too - this test's
#                                                                 fetches never ask the real one; tools/communitylib_selftest.py
#                                                                 tests it with its own local store)
os.makedirs(os.path.join(TMP, "tmp"))
tempfile.tempdir = os.path.join(TMP, "tmp")
N = {"ok": 0, "bad": 0}
DAY = 86400.0
# since the unlock (2026-11-17) every section runs on the SHIPPED switches - UNLOCKED and GROW True, no tester's switch (section 18
# tests them, a future lock and the kill switch); from section 20 on the tests lower the niche lock's 10 with set_need (SL.NEED
# itself: the tester's YTA_SMARTLIB_NEED is ignored since the unlock)


def ok(cond, what):
    if cond:
        N["ok"] += 1
        print(f"  ok  {what}", flush=True)
    else:
        N["bad"] += 1
        print(f"  FAILED  {what}", flush=True)


def check(what, fn):
    try:
        r = fn()
    except Exception as e:                                       # noqa: BLE001 - (no module / no function: the check fails)
        ok(False, f"{what} [{type(e).__name__}: {str(e)[:160]}]")
        return None
    ok(bool(r), what)
    return r


def jw(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=1)


def jr(p):
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


PJ = os.path.join(TMP, "projects")
LIBD = os.path.join(TMP, "library", "smart")
os.makedirs(PJ)
from studio import netproxy as _np0                             # noqa: E402
_np0.ENV_FILE = os.path.join(TMP, ".env")                        # (the tester's switches come from this run's environment only)
open(_np0.ENV_FILE, "w").write("")
try:
    from studio import smartlib as SL
    SL.ROOT, SL.PROJ, SL.LIB = TMP, PJ, LIBD                     # (never the real library/smart)
    SL._disk_free = lambda p: 500e9                              # (this PC's own free disk never decides a check: sections 27+ fake it)
except Exception as e:                                           # noqa: BLE001 - no module: every check below fails
    print(f"  (studio.smartlib does not load: {type(e).__name__}: {e})")
    SL = None
from studio import fetch as F, gate as G, netproxy, progress, subjectpool as SP   # noqa: E402
NEED0 = getattr(SL, "NEED", 10)                                  # (Papa Tahibou TALL's 10, as shipped)


def set_need(n):
    """the tests' own niche lock: SL.NEED = n (from section 20 on one finished video unlocks a niche); None = Papa Tahibou TALL's 10 again.
    Since the unlock (2026-11-17) the tester's YTA_SMARTLIB_NEED is ignored - Papa Tahibou TALL's 10 can never be lowered by an env var - so
    the tests set the module's own number (section 18 checks the env var is ignored)"""
    if SL:
        SL.NEED = NEED0 if n is None else int(n)

# ------------------------------------------------------------------ the stand-ins: a clip's "picture" = the words its file was made of
CONTENT = {}                 # md5 of a media file's bytes -> the words it shows
VEC = 768


def md5(path):
    with open(path, "rb") as fh:
        return hashlib.md5(fh.read()).hexdigest()


def words_of(text):
    return set(re.findall(r"[a-z0-9]+", str(text or "").lower()))


def _slots(w):
    """a word's 3 places in the bag (all 3 must be on: a chance match of another word is ~1 in 10^5)"""
    return [zlib.crc32(f"{w}#{k}".encode()) % VEC for k in range(3)]


SRC_CACHE = {}               # md5 of a project file -> the words its picture-check cache entry holds (gate.emb_key: the fetch scored it)


def fake_embed(path, src=None):
    """2 frames x 768 numbers: the words the file shows, hashed into a bag (the same 2 frames - a stand-in for SigLIP); src = the
    project file whose cache entry may be read instead (smartlib._embed: only for a copy that is that file unchanged)"""
    ws = None
    if src is not None:
        with contextlib.suppress(OSError):
            ws = SRC_CACHE.get(md5(src))
    if ws is None:
        ws = CONTENT.get(md5(path))
    if ws is None:
        return None
    v = [0.0] * VEC
    for w in sorted(ws):
        for i in _slots(w):
            v[i] = 1.0
    return [v, list(v)]


def fake_score(blobs, texts):
    """the share of the line's words (gate.wanted) the picture shows - deterministic, 0..1"""
    tw = set().union(*(words_of(t) for t in texts)) - {"a", "an", "the", "of", "to", "in", "on", "at"}
    if not tw:
        return None
    out = []
    for b in blobs:
        a = array.array("f")
        a.frombytes(b)
        out.append(round(sum(all(a[i] > 0.5 for i in _slots(w)) for w in tw) / len(tw), 4))
    return out


def _clip_text(path):
    """a fake clip's text ("CLIP ... dur=<s> ...") or None (a real picture / clip)"""
    try:
        with open(path, "rb") as fh:
            b = fh.read(4096)
    except OSError:
        return None
    return b.decode("utf-8", "replace") if b.startswith(b"CLIP ") else None


FLAGS = {}                   # md5 of a media file -> what the gate's checks find in it: overlay / corner / slide / file / graphic / cut
CALLS = []                   # (check, path, line words, owner) - what the checks were asked, in order
CUTS = []                    # (path, s) of every copy cut to its window


def flag(path, **kw):
    FLAGS.setdefault(md5(path), {}).update(kw)


def _flags(path):
    try:
        return FLAGS.get(md5(path)) or {}
    except OSError:
        return {}


def fake_probe(path):
    """a fake clip: the length its text says (dur=); a real picture / clip: the real probe (PIL / ffprobe)"""
    t = _clip_text(path)
    if t is None:
        return REAL["probe"](path)
    m = re.search(r"\bdur=([\d.]+)", t)
    return 1920, 1080, float(m.group(1)) if m else 7.0, 30.0


def fake_cut(path, secs):
    """the copy cut to its window: a fake clip's text gets its new length (what it shows and its flags go with it), a real clip
    the real ffmpeg cut"""
    k0 = md5(path)
    t = _clip_text(path)
    if t is None:
        REAL["cut"](path, secs)
    else:
        with open(path, "wb") as fh:
            fh.write(re.sub(r"\bdur=[\d.]+", f"dur={float(secs):.2f}", t).encode())
    k1 = md5(path)
    for d in (CONTENT, FLAGS):
        if k0 in d:
            d[k1] = d[k0]
    CUTS.append((path, float(secs)))


def fake_overlay(path, line_text="", owner=None):
    """gate.overlay_reason's rules on the flags: a line about text / screens keeps every mark (DOC_WORDS); the line's own
    broadcaster (owner) passes a CORNER mark only"""
    CALLS.append(("overlay", path, line_text, owner))
    if G.DOC_WORDS.search(line_text or ""):
        return None
    f = _flags(path)
    return f.get("overlay") if f.get("overlay") and not (owner and f.get("corner")) else None


def fake_slide(path, line_text=""):
    CALLS.append(("slide", path, line_text, None))
    return None if G.DOC_WORDS.search(line_text or "") else _flags(path).get("slide")


def fake_graphic(path, line_text="", text_only=False):
    CALLS.append(("graphic", path, line_text, None))
    return None if G.LOGO_LINE.search(line_text or "") and not text_only else _flags(path).get("graphic")


def fake_file_reason(path):
    CALLS.append(("file", path, "", None))
    return _flags(path).get("file")


def fake_has_cut(path, need):
    """fetch.has_cut: a real clip - the real scene scan (ffmpeg); a fake one - its flagged cut time inside the seen part"""
    CALLS.append(("cut", path, need, None))
    if _clip_text(path) is None and str(path).lower().endswith((".mp4", ".mov", ".webm", ".mkv")):
        return REAL["has_cut"](path, need)
    t = _flags(path).get("cut")
    return t is not None and 0.15 < float(t) < float(need) + 0.1


REAL = {"has_cut": F.has_cut, "score_emb": G.score_emb}
if SL is not None:
    REAL.update(probe=SL._probe, cut=getattr(SL, "_cut", None), spawn=SL._spawn)
    SL._embed, SL._score_rows_gate = fake_embed, SL._score_rows
    SL._score_rows = fake_score
    SL._probe = fake_probe
    SL._cut = fake_cut
    SL._spawn = lambda args, log: None                          # (never a real process from this test: section 9 records them)
# the gate's / fetch's file checks the round asks (the real ones read pixels / scene scores: here the flags say what they find)
G.overlay_reason, G.slide_reason, G.graphic_reason, G.file_reason = fake_overlay, fake_slide, fake_graphic, fake_file_reason
G.slide_prob, G.prefetch = (lambda path, ws=None, lt="": None), (lambda path, extra=None: None)
F.has_cut = fake_has_cut


def W(text, step=0.4):
    return [{"w": w, "s": round(i * step, 2), "e": round(i * step + step * 0.8, 2)} for i, w in enumerate(text.split())]


def at(words, needle):
    ws = needle.split()
    return next(words[k]["s"] for k in range(len(words)) if [x["w"] for x in words[k:k + len(ws)]] == ws)


def clip(slug, sid, words, ext="mp4", dur=9.0, **flags):
    """a fake clip file in projects/<slug>/media whose 'picture' shows these words; dur = its length (9 s: a 6 s window + the 3 s
    the fetch downloads past it, fetch.EXTRA); flags = what the gate's checks find in it (fake_overlay ...)"""
    p = os.path.join(PJ, slug, "media", f"shot_{sid}.{ext}")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as fh:
        fh.write(f"CLIP {slug} {sid} {words} dur={float(dur):.2f} {random.random()}".encode())
    CONTENT[md5(p)] = words_of(words)
    if flags:
        flag(p, **flags)
    return f"media/shot_{sid}.{ext}"


def picture(path, seed, size=(640, 360), words=""):
    """a real JPEG (its dHash is real): coloured blocks drawn from the seed - the same seed in another size = the same picture"""
    from PIL import Image, ImageDraw
    rnd = random.Random(seed)
    im = Image.new("RGB", (640, 360), (rnd.randrange(256), rnd.randrange(256), rnd.randrange(256)))
    d = ImageDraw.Draw(im)
    for _ in range(14):
        x, y = rnd.randrange(600), rnd.randrange(330)
        d.rectangle([x, y, x + rnd.randrange(40, 260), y + rnd.randrange(30, 200)],
                    fill=(rnd.randrange(256), rnd.randrange(256), rnd.randrange(256)))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.resize(size).save(path, quality=92)
    CONTENT[md5(path)] = words_of(words)


def yt(vid, title, channel, frm, to, file, lic="Creative Commons Attribution license (reuse allowed)", **more):
    return dict({"platform": "youtube", "id": vid, "title": title, "channel": channel, "url": f"https://www.youtube.com/watch?v={vid}",
                 "license": lic, "file": file, "from": frm, "to": to, "kind": "video", "query": "q", "match": 0.6}, **more)


def project(slug, text, rows, subject, channel="", entries=None, status="done", finished_days=0.0, plan_extra=None, options=None,
            review=None, out=True, kind=None):
    """a project: words.json from the text, plan.json from rows (id, first words, must_show, queries[, kind]), sources.json,
    job.json; out/<slug>.mp4 dated finished_days ago (out=False: none); review = {file: content} under review/"""
    d = os.path.join(PJ, slug)
    os.makedirs(os.path.join(d, "media"), exist_ok=True)
    words = W(text)
    jw(os.path.join(d, "words.json"), {"duration": words[-1]["e"] + 0.5, "words": words})
    shots = [{"id": r[0], "start": at(words, r[1]), "kind": r[4] if len(r) > 4 else "video", "must_show": r[2], "queries": list(r[3]),
              "text": r[1]} for r in rows]
    jw(os.path.join(d, "plan.json"), dict({"subject": subject, "shots": shots, "photo_every": 0, "pool": False}, **(plan_extra or {})))
    jw(os.path.join(d, "sources.json"), entries or {})
    o = dict({"channel": channel, "style": "documentary", "style_name": "Documentary", "runner": "claude"}, **(options or {}))
    job = {"id": slug.replace("-", ""), "slug": slug, "status": status, "options": o}
    if kind:
        job["kind"] = kind
    jw(os.path.join(d, "job.json"), job)
    if out:
        f = os.path.join(d, "out", f"{slug}.mp4")
        os.makedirs(os.path.dirname(f), exist_ok=True)
        open(f, "wb").write(b"\0" * 100)
        t = time.time() - finished_days * DAY
        os.utime(f, (t, t))
    for name, content in (review or {}).items():
        jw(os.path.join(d, "review", name), content)
    return d


def filler(slug, channel, days=50.0):
    """a finished video of that channel (no review: it only counts toward the niche)"""
    project(slug, "Filler words for a finished video here.", [(1, "Filler words", "filler", ["filler"])], "", channel=channel,
            finished_days=days)


def items():
    if not os.path.exists(os.path.join(LIBD, "index.db")):
        return []
    c = sqlite3.connect(os.path.join(LIBD, "index.db"))
    c.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in c.execute("SELECT * FROM items ORDER BY id")]
    finally:
        c.close()


def uses():
    c = sqlite3.connect(os.path.join(LIBD, "index.db"))
    c.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in c.execute("SELECT * FROM uses ORDER BY item, slug, shot")]
    finally:
        c.close()


def item_of(slug, shot):
    return next((r for r in items() if r["project"] == slug and r["shot"] == shot), None)


def quiet(fn, *a, **k):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        r = fn(*a, **k)
    return r, out.getvalue()


def accepted(slug, sid):
    """the rows the library would give that shot, best first: [(row id, score)]"""
    return [(c["id"], c["score"]) for c in SL.candidates(slug, sid) if not c["why"]]


def refused(slug, sid, rid):
    return next((c["why"] for c in SL.candidates(slug, sid) if c["id"] == rid), None)


os.chdir(TMP)                                                   # (fetch / the library round work in projects/<slug> of this folder)
try:
    # ================================================================ 1. ingest
    print("1. ingest: only the shots the review KEPT, each with what the library needs")
    TA = ("When a great white breaches, it strikes a Cape fur seal from below. The tiger shark, with its striped back, eats almost "
          "anything. Divers watch from steel cages as the sharks circle the boat. A dorsal fin cuts the surface and the seals scatter. "
          "Seal Island lies off the coast of South Africa. Scientists tag the sharks to follow them. Every year the fur seals return "
          "to the rocks. Night falls on the bay. The researchers open their website. A school of fish turns silver. An artist paints "
          "the ocean. Gamers swim with sharks in a game. Rangers count the young pups on the beach.")
    RA = [(1, "When a great", "Great white shark breaching to catch a seal", ["great white shark breaching seal"]),
          (2, "The tiger shark,", "Tiger shark with a striped back swimming", ["tiger shark swimming"]),
          (3, "Divers watch from", "Cage divers watching sharks circle", ["shark cage diving"]),
          (4, "A dorsal fin", "A shark dorsal fin cutting the surface", ["shark dorsal fin"], "card"),
          (5, "Seal Island lies", "Seal Island off South Africa", ["Seal Island South Africa"], "image"),
          (6, "Scientists tag the", "Scientists tagging a shark", ["shark tagging scientists"]),
          (7, "Every year the", "Cape fur seals on the rocks", ["cape fur seals colony rocks"]),
          (8, "Night falls on", "The bay at night", ["bay at night"]),
          (9, "The researchers open", "The research website", ["shark research website"], "screenshot"),
          (10, "A school of", "A school of silver fish", ["silver fish school"]),
          (11, "An artist paints", "Ocean painting", ["ocean painting"], "image"),
          (12, "Gamers swim with", "Shark game", ["shark game"]),
          (13, "Rangers count the", "Rangers counting seal pups", ["rangers counting seal pups beach"])]
    ea = {"1": yt("gwBreach001", "Massive Great White Breach | Seal Island", "Ocean Films", 10.0, 16.0,
                  clip("sharks-a", 1, "great white shark breaching seal jump water")),
          "2": yt("tigerShk002", "Tiger Shark Hunting at Tiger Beach", "Reef Life", 30.0, 36.0,
                  clip("sharks-a", 2, "tiger shark striped swimming great white breaching seal")),
          "3": yt("cageDive003", "Cage Diving Trip Vlog", "Diver Dan", 5.0, 11.0, clip("sharks-a", 3, "cage divers sharks")),
          "5": {"platform": "wikimedia", "title": "File:Seal Island False Bay.jpg", "license": "CC BY-SA 4.0", "author": "A. Photographer",
                "url": "https://commons.wikimedia.org/wiki/File:Seal_Island_False_Bay.jpg", "file": "media/shot_5.jpg", "from": 0,
                "to": 0, "kind": "image", "query": "Seal Island South Africa"},
          "6": yt("tagShark006", "Tagging Sharks at Sea", "Science Now", 40.0, 46.0, clip("sharks-a", 6, "scientists tagging shark")),
          "7": yt("sealsRock07", "Cape Fur Seals on the Rocks", "Wild Coast", 3.0, 9.0, clip("sharks-a", 7, "cape fur seals rocks colony"),
                  lic=None),
          "8": {"platform": "library", "title": "bay_night.mp4", "kind": "video", "from": 0, "to": 6, "query": "bay night",
                "file": clip("sharks-a", 8, "bay night")},
          "9": {"platform": "web", "title": "https://example.org", "url": "https://example.org", "license": "web screenshot",
                "file": "media/shot_9.png", "from": 0, "to": 0, "kind": "image"},
          "10": yt("redone0010", "Silver Fish School Underwater", "Blue Lens", 50.0, 56.0, clip("sharks-a", 10, "silver fish school")),
          "11": {"platform": "ai-image", "kind": "image", "file": "media/shot_11.jpg", "from": 0, "to": 0, "title": "AI image",
                 "ai": True},
          "12": yt("gameShark12", "Shark Game Gameplay", "Gamer Joe", 0.0, 6.0, clip("sharks-a", 12, "shark game"), creator=True),
          "13": yt("pupCount013", "Counting Seal Pups", "Wild Coast", 60.0, 66.0, clip("sharks-a", 13, "rangers seal pups"))}
    picture(os.path.join(PJ, "sharks-a", "media", "shot_5.jpg"), 5, words="seal island south africa rocks colony")
    picture(os.path.join(PJ, "sharks-a", "media", "shot_9.png"), 9, words="website")
    picture(os.path.join(PJ, "sharks-a", "media", "shot_11.jpg"), 11, words="ocean painting")
    seen = lambda e, f=None: [e.get("platform"), e.get("id") or e.get("title") or e.get("url"), e.get("from"), e.get("to"),
                              e.get("file"), None]
    t1, t2 = time.time() - 50 * DAY, time.time() - 49 * DAY
    ea["3"]["kept"] = "2026-10-01 10:00:00"                     # (the redo kept its old clip: still the hard miss)
    review_a = {  # round 1 (misses_before_redo): 3 hard, 10 soft, 6 near, 13 soft; the redo redid 3, 10, 13; the 2nd look: 10, 13
        "misses_before_redo.json": [
            {"id": 3, "ok": False, "severity": "hard", "problem": "a presenter", "seen": seen(ea["3"])},
            {"id": 10, "ok": False, "severity": "soft", "problem": "generic water",
             "seen": ["youtube", "oldclip0010", 1.0, 7.0, "media/shot_10.mp4", None]},
            {"id": 6, "ok": False, "severity": "soft", "problem": "a boat, not the tagging", "near": True, "seen": seen(ea["6"])},
            {"id": 13, "ok": False, "severity": "soft", "problem": "no pups", "seen": ["youtube", "oldclip0013", 0, 6, "x", None]}],
        "redone.json": {"ids": [3, 10, 13], "at": t1},
        "split.json": {"ids": [10, 13], "at": t2, "full_at": t1 - 3600},
        "misses.json": [{"id": 13, "ok": False, "severity": "soft", "problem": "still no pups", "seen": seen(ea["13"]), "round": 2}],
        "near.json": {"at": t1, "ids": [6]}}
    project("sharks-a", TA, RA, "Great White Shark", channel="Ocean Facts", entries=ea, finished_days=40, review=review_a)
    res = check("ingest runs on the finished video", lambda: quiet(SL.ingest, "sharks-a")[0])
    rows = items()
    got = sorted(r["shot"] for r in rows if r["project"] == "sharks-a")
    ok(got == [1, 2, 5, 7, 10], f"only the KEPT shots went in: 1 (clip), 2 (clip), 5 (Commons picture), 7 (standard licence), 10 "
                               f"(redone, passed its 2nd look) - got {got}")
    ok(isinstance(res, dict) and res.get("added") == 5, f"its result counts them ({(res or {}).get('added')} added)")
    for sid, why in ((3, "a hard miss the redo kept"), (6, "a Faster near miss (close, not exact)"),
                     (13, "a miss of the last look"), (4, "a plan card"), (8, "library stock"), (9, "a website screenshot"),
                     (11, "an AI image"), (12, "another creator's gameplay")):
        ok(item_of("sharks-a", sid) is None, f"shot {sid} never goes in: {why}")
    r1, r5, r7 = item_of("sharks-a", 1) or {}, item_of("sharks-a", 5) or {}, item_of("sharks-a", 7) or {}
    ok(r1.get("lic") == "cc" and r5.get("lic") == "cc" and r7.get("lic") == "standard"
       and "Creative Commons" in str(r1.get("license")) and r5.get("license") == "CC BY-SA 4.0",
       f"the licence stored per row, as fetched + its class: {r1.get('lic')} / {r5.get('lic')} / {r7.get('lic')}")
    ok(r1.get("src_id") == "gwBreach001" and r1.get("src_from") == 10.0 and r1.get("src_to") == 16.0
       and r1.get("url") == "https://www.youtube.com/watch?v=gwBreach001" and r1.get("platform") == "youtube",
       "the source: YouTube id + its window + the url")
    ok("Massive Great White Breach" in str(r1.get("credit")) and "Ocean Films" in str(r1.get("credit"))
       and "gwBreach001" in str(r1.get("credit")) and "A. Photographer" in str(r5.get("credit")),
       f"the credit line CREDITS.md prints: {str(r1.get('credit'))[:90]}")
    ok("great white breaches" in str(r1.get("line")) and r1.get("must_show") == "Great white shark breaching to catch a seal",
       f"the words said over the shot + its must_show: '{str(r1.get('line'))[:60]}'")
    sp1 = json.loads(r1.get("species") or "[]")
    ok(r1.get("head") == "shark" and ["great", "white"] in sp1,
       f"the line's species (fetch's own reading): head {r1.get('head')}, {sp1}")
    pl5 = json.loads(r5.get("places") or "[]")
    ok(any(p[0] == "South Africa" for p in pl5), f"the line's places: {pl5}")
    ok(isinstance(json.loads(r1.get("names") or "null"), list), "the line's names (fetch _shot_names) as a list")
    ok(r1.get("emb") and len(r1["emb"]) == 2 * 768 * 4 and r1.get("emb_model") == G.MODEL and r1.get("emb_v") == G._GATE_V,
       f"the embedding: 2 frames x 768, with the model ({r1.get('emb_model')}) and gate._GATE_V ({r1.get('emb_v')})")
    h5 = F.pic_hash(os.path.join(PJ, "sharks-a", "media", "shot_5.jpg"))
    ok(r5.get("dhash") == f"{h5:016x}", f"the picture's dHash (fetch.pic_hash): {r5.get('dhash')}")
    ok(r1.get("niche") == SL.niche_of("sharks-a")[0] == "channel:ocean facts" and r1.get("chan") == "channel:ocean facts",
       f"its niche / channel: {r1.get('niche')} / {r1.get('chan')}")
    ok(SL.niche_of(job={"options": {"niche": "Shark Facts", "channel": "Ocean Facts"}}) == ("niche:shark facts", "Shark Facts")
       and SL.niche_of(job={"options": {"channel": "Ocean Facts", "style": "documentary"}})[0] == "channel:ocean facts"
       and SL.channel_of({"options": {"niche": "Shark Facts", "channel": "Ocean Facts"}}) == "channel:ocean facts",
       "the niche: a niche the request names first (the page, stage 4), else its channel; the channel stays the channel (the 30-day "
       "rule)")
    ok(SL.niche_of(job={"options": {"style": "documentary"}})[0] == getattr(SL, "NO_NICHE", "-")
       and SL.niche_of(job={})[0] == getattr(SL, "NO_NICHE", "-"),
       f"a catalog style alone is no niche, nor a video with no request: {SL.niche_of(job={'options': {'style': 'documentary'}})}")
    ok(r1.get("dur") == 6.0 and any(os.path.basename(p).startswith(".in_") and s == 6.0 for p, s in CUTS),
       f"the copy holds the clip's window (6.0 s of its 9.0 s file - the 3 s past it were never checked): {r1.get('dur')}")
    ok(r1.get("project") == "sharks-a" and r1.get("added", 0) > 0, "its project + the date it came in")
    lf = os.path.join(LIBD, str(r1.get("file") or "-"))
    ok(os.path.isfile(lf) and r1["file"].startswith("clips/") and str(r5.get("file", "")).startswith("images/"),
       f"its file: {r1.get('file')} / {r5.get('file')}")
    before = open(lf, "rb").read() if os.path.isfile(lf) else b""
    with open(os.path.join(PJ, "sharks-a", "media", "shot_1.mp4"), "wb") as fh:
        fh.write(b"a later ffmpeg -y over the project's file")
    ok(os.path.isfile(lf) and open(lf, "rb").read() == before and before,
       "a COPY, never a link: a later write over the project's media/shot_1.mp4 never reaches the library")
    u1 = [u for u in uses() if u["item"] == r1.get("id")]
    ok(len(u1) == 1 and u1[0]["slug"] == "sharks-a" and u1[0]["shot"] == 1 and abs(u1[0]["at"] - (time.time() - 40 * DAY)) < 120,
       "its first use: this video, this shot, on the day the video was finished")
    n0, u0 = len(items()), len(uses())
    quiet(SL.ingest, "sharks-a")
    ok(len(items()) == n0 and len(uses()) == u0, "a 2nd ingest of the same video adds no row and no use")
    # the licence mode / no review
    project("anime-x", "The hero draws his sword at last.", [(1, "The hero", "The hero drawing his sword", ["hero sword"])], "Hero",
            entries={"1": yt("animeTr0001", "Hero Official Trailer", "Studio", 1, 7, clip("anime-x", 1, "hero sword"))},
            plan_extra={"commentary": True}, review={"misses.json": []})
    r_c = quiet(SL.ingest, "anime-x")[0]
    ok(item_of("anime-x", 1) is None and "commentary" in str((r_c or {}).get("skipped")),
       f"a commentary video's footage never goes in (its licence mode forbids reuse): {(r_c or {}).get('skipped')}")
    project("gta-x", "Lucia drives through Vice City at night.", [(1, "Lucia drives", "Lucia driving", ["GTA 6 Lucia driving"])], "GTA 6",
            entries={"1": yt("gtaTrail001", "GTA 6 Trailer 2", "Rockstar Games", 1, 7, clip("gta-x", 1, "lucia car"))},
            plan_extra={"gta6": True}, review={"misses.json": []})
    r_g = quiet(SL.ingest, "gta-x")[0]
    ok(item_of("gta-x", 1) is None and (r_g or {}).get("skipped"), f"a GTA 6 video's never: {(r_g or {}).get('skipped')}")
    TGL = ("Lucia drives through Vice City at night. Jason waits in Leonida. The Vice Beach lights are on. Rockstar shows the "
           "trailer. The fans count the days.")
    project("gta-lines", TGL, [(1, "Lucia drives", "Lucia driving a car", ["Lucia driving car"]),
                               (2, "Jason waits", "Jason waiting", ["Jason waiting Leonida"]),
                               (3, "The Vice", "Vice Beach lights at night", ["Vice Beach night"]),
                               (4, "Rockstar shows", "The trailer", ["trailer"]), (5, "The fans", "Fans counting days", ["fans"])],
            "Grand Theft Auto VI", entries={"1": yt("gtaLine0001", "Night Drive Through The City", "Car Cam", 1, 7,
                                                    clip("gta-lines", 1, "car night city"))}, review={"misses.json": []})
    r_gl = quiet(SL.ingest, "gta-lines")[0]
    ok(item_of("gta-lines", 1) is None and "GTA 6" in str((r_gl or {}).get("skipped")),
       f"...nor one GTA 6 Farm reads as GTA 6 from its lines alone (no plan key, no gta_ style): {(r_gl or {}).get('skipped')}")
    project("pack-x", "The city lights shine at night over the bay.", [(1, "The city", "City lights at night", ["city lights night"])],
            "City Nights", entries={"1": yt("gtaPack0001", "Grand Theft Auto VI Trailer 2", "Rockstar Games", 30, 36,
                                            clip("pack-x", 1, "city lights night"), lic="official trailer - commentary excerpt",
                                            gta6="t2_031")}, review={"misses.json": []})
    quiet(SL.ingest, "pack-x")
    ok(item_of("pack-x", 1) is None, "a GTA 6 pack clip (official trailer, a commentary excerpt) never goes in, whatever the video")
    project("norev-x", "A seal sleeps on the warm sand.", [(1, "A seal", "A seal sleeping", ["seal sleeping sand"])], "Seals",
            entries={"1": yt("sealSleep01", "Seal Sleeping", "Wild Coast", 1, 7, clip("norev-x", 1, "seal sleeping sand"))})
    r_n = quiet(SL.ingest, "norev-x")[0]
    ok(item_of("norev-x", 1) is None and "review" in str((r_n or {}).get("skipped")),
       f"a video nobody reviewed: nothing kept, nothing in ({(r_n or {}).get('skipped')})")

    # ================================================================ 2. backfill
    print("2. backfill: every finished b-roll project once, from what media/ still holds")
    TB = "When a great white breaches near the boat, the whole crew cheers. A great white swims past the cage."
    RB = [(1, "When a great", "Great white shark breaching near a boat", ["great white shark breaching boat"]),
          (2, "A great white", "Great white shark swimming past a cage", ["great white shark swimming cage"])]
    project("bf-1", TB, RB, "Great White Shark", channel="Ocean Facts", finished_days=45, review={"misses.json": []},
            entries={"1": yt("gwBoat00001", "Great White Breaching Next to Our Boat", "Sea Trips", 20.0, 26.0,
                             clip("bf-1", 1, "great white shark breaching boat")),
                     "2": yt("gwCage00002", "Great White Shark Swimming Past the Cage", "Sea Trips", 80.0, 86.0,
                             clip("bf-1", 2, "great white shark swimming cage"))})
    project("bf-2", TB, RB, "Great White Shark", channel="Ocean Facts", finished_days=44, review={"misses.json": []},
            entries={"1": yt("gwGone00001", "Great White Gone", "Sea Trips", 1.0, 7.0, "media/shot_1.mp4")})   # (free_space took media/)
    project("bf-3", TB, RB, "Great White Shark", channel="Ocean Facts", status="running", out=False, review={"misses.json": []},
            entries={"1": yt("gwNotDone01", "Not Finished", "Sea Trips", 1.0, 7.0, clip("bf-3", 1, "great white unfinished"))})
    os.makedirs(os.path.join(PJ, "bf-1_p1", "out"))
    shutil.copy(os.path.join(PJ, "bf-1", "sources.json"), os.path.join(PJ, "bf-1_p1", "sources.json"))
    project("bf-short", TB, RB, "Great White Shark", channel="Ocean Facts", kind="shorts", review={"misses.json": []},
            entries={"1": yt("gwShort0001", "A Short", "Sea Trips", 1.0, 7.0, clip("bf-short", 1, "great white short"))})
    project("bf-4", TB, RB, "Great White Shark", channel="Ocean Facts", status="error", finished_days=43, review={"misses.json": []},
            entries={"2": yt("gwCage00002", "Great White Shark Swimming Past the Cage", "Sea Trips", 80.5, 86.5,
                             clip("bf-4", 2, "great white shark swimming cage"))})        # (the same moment as bf-1's shot 2)
    # the same Seal Island picture from another site, in another size
    picture(os.path.join(PJ, "seal-2", "media", "shot_1.jpg"), 5, size=(320, 180), words="seal island south africa")
    project("seal-2", "Seal Island lies off the coast of South Africa.", [(1, "Seal Island", "Seal Island", ["Seal Island"], "image")],
            "Seals", channel="Ocean Facts", finished_days=42, review={"misses.json": []},
            entries={"1": {"platform": "openverse", "title": "seal island", "license": "CC BY", "author": "B. Photographer",
                           "url": "https://openverse.org/image/seal-island-copy", "file": "media/shot_1.jpg", "from": 0, "to": 0,
                           "kind": "image"}})
    bf, bf_out = (quiet(SL.backfill) if SL else (None, ""))
    done = {r["slug"] for r in (bf or [])}
    ok({"bf-1", "bf-2", "bf-4", "seal-2"} <= done and not {"bf-3", "bf-1_p1", "bf-short"} & done,
       f"the finished b-roll projects (also one whose job says error - its final was joined) - never an unfinished one, a render "
       f"part or a shorts desk's: {sorted(done)}")
    ok("sharks-a" not in done, "a project the library holds already is not done again")
    ok(item_of("bf-1", 1) and item_of("bf-1", 2) and item_of("bf-2", 1) is None,
       "bf-1's kept shots came in; bf-2's media/ is gone - recorded, nothing to copy")
    ok(item_of("bf-4", 2) is None and len([u for u in uses() if u["item"] == (item_of("bf-1", 2) or {}).get("id")]) == 2,
       "the same YouTube moment in another video is ONE row with two uses")
    ok(item_of("seal-2", 1) is None and len([u for u in uses() if u["item"] == r5.get("id")]) == 2,
       "the same picture from another site in another size (dHash) is ONE row with two uses")
    n1 = len(items())
    quiet(SL.backfill)
    ok(len(items()) == n1, "a 2nd backfill adds nothing")
    ok(SL.niche_count("channel:ocean facts") == 5,
       f"the niche counts its finished videos - ingested, backfilled, and one with nothing to keep ({SL.niche_count('channel:ocean facts')})")
    shutil.rmtree(os.path.join(PJ, "bf-2"))                     # (removed folders: one gave the library nothing, one a picture)
    shutil.rmtree(os.path.join(PJ, "seal-2"))
    n_oc = SL.niche_count("channel:ocean facts")
    ok(n_oc == 4, f"a removed project folder still counts when the library holds its clips (seal-2), never when it gave nothing - "
                  f"a test's fixture neither (bf-2): {n_oc}")

    # ================================================================ 3. search: ranking + the entity rule
    print("3. search: the picture check ranks, the entity rule refuses")
    TQ = ("When a great white breaches, the seal has no chance. Sharks are older than trees. This is Abilene, a city of about 125,000 "
          "people. Viewers watch the business pitch.")
    RQ = [(1, "When a great", "Great white shark breaching to catch a seal", ["great white shark breaching seal"]),
          (2, "Sharks are older", "Sharks swimming", ["sharks swimming"]),
          (3, "This is Abilene,", "Abilene, Texas seen from above", ["Abilene Texas drone footage"])]
    project("q-ocean", TQ, RQ, "Great White Shark", channel="Ocean Facts", status="running", out=False)
    gw, tiger, gw2 = (item_of("sharks-a", 1) or {}).get("id"), (item_of("sharks-a", 2) or {}).get("id"), (item_of("bf-1", 1) or {}).get("id")
    acc = check("search the great-white line", lambda: accepted("q-ocean", 1))
    ok(bool(acc) and acc[0][0] == gw and gw2 in [a[0] for a in acc] and [a[1] for a in acc] == sorted([a[1] for a in acc], reverse=True),
       f"ranked by the picture check: the Seal Island breach first, the boat breach after it - {acc}")
    sc_t = fake_score([sqlite3.Binary(next(r for r in items() if r["id"] == tiger)["emb"])], G.wanted(
        next(s for s in jr(os.path.join(PJ, "q-ocean", "plan.json"))["shots"] if s["id"] == 1))) if tiger else [0]
    wt = refused("q-ocean", 1, tiger)
    ok(sc_t[0] >= 0.5 and wt and "species" in wt,
       f"the tiger-shark row (picture score {sc_t[0]}: the best of all) never fills a great-white line - {wt}")
    ok(all(c["score"] is None or c["score"] >= SL.FLOOR or c["why"] for c in SL.candidates("q-ocean", 1)),
       "nothing under the 0.3 floor is offered")
    low = next((c for c in SL.candidates("q-ocean", 1) if c["id"] == (item_of("sharks-a", 7) or {}).get("id")), {})
    ok(low.get("why") and "licen" in low["why"],
       f"a standard-licence row never fills a Creative-Commons-only request's shot ({low.get('why')})")
    # the namesakes: Abilene, Kansas and Shark Tank
    TK = "In Abilene, Kansas, the old cattle trail still lives. Tourists walk the main street of Abilene every summer."
    project("abilene-ks", TK, [(1, "In Abilene, Kansas,", "Abilene, Kansas old town", ["Abilene Kansas old town"]),
                               (2, "Tourists walk", "Main street of Abilene", ["Abilene Kansas main street"])],
            "Abilene Kansas", channel="Town Walks", finished_days=60, review={"misses.json": []},
            entries={"1": yt("abiKansas01", "Old Abilene Town Walk", "Kansas Walks", 5, 11, clip("abilene-ks", 1, "abilene texas drone city")),
                     "2": yt("abiKansas02", "Abilene Main Street", "Kansas Walks", 15, 21, clip("abilene-ks", 2, "abilene street"))})
    TX = "This is Abilene, Texas, a city on the plains. The drone rises over Abilene at sunset."
    project("abilene-tx", TX, [(1, "This is Abilene,", "Abilene, Texas", ["Abilene Texas city"]),
                               (2, "The drone rises", "Abilene, Texas from a drone", ["Abilene Texas drone"])],
            "Abilene Texas", channel="Town Walks", finished_days=60, review={"misses.json": []},
            entries={"1": yt("abiTexas001", "Abilene Texas City Tour", "Texas Views", 5, 11, clip("abilene-tx", 1, "abilene city")),
                     "2": yt("abiTexas002", "Abilene, Texas Drone 4K", "Texas Views", 20, 26, clip("abilene-tx", 2, "abilene texas drone"))})
    TT = "On Shark Tank the sharks love a good pitch. The investors laugh at the deal."
    project("sharktank", TT, [(1, "On Shark Tank", "Shark Tank investors listening to a pitch", ["Shark Tank pitch sharks"]),
                              (2, "The investors laugh", "Investors laughing", ["investors laughing"])],
            "Shark Tank", channel="Business Bites", finished_days=60, review={"misses.json": []},
            entries={"1": yt("sharkTank01", "Shark Tank Best Pitch", "Business TV", 5, 11, clip("sharktank", 1, "sharks swimming pitch")),
                     "2": yt("sharkTank02", "Investors Laugh", "Business TV", 15, 21, clip("sharktank", 2, "investors laughing"))})
    quiet(SL.backfill)
    ks, tx = (item_of("abilene-ks", 1) or {}).get("id"), (item_of("abilene-tx", 2) or {}).get("id")
    st_ = (item_of("sharktank", 1) or {}).get("id")
    wk = refused("q-ocean", 3, ks)
    ok(ks and wk and ("namesake" in wk or "another place" in wk),
       f"an Abilene, KANSAS row never fills the Abilene, Texas line (a namesake) - {wk}")
    ok(tx in [a[0] for a in accepted("q-ocean", 3)], "...the Abilene, Texas drone row does")
    ws_ = refused("q-ocean", 2, st_)
    ok(st_ and ws_ and ("namesake" in ws_ or "animal" in ws_),
       f"a Shark Tank row never fills a line about the animal (its 'sharks' are investors) - {ws_}")
    sharky = {gw, gw2, (item_of("bf-1", 2) or {}).get("id")}
    ok(bool(sharky & {a[0] for a in accepted("q-ocean", 2)}), "...a real shark row may")
    # the batched picture check is gate's own number
    print("   the batched score = gate.score_emb's number for the same frames")

    def gate_same():
        import torch

        class Proc:
            def __call__(self, text=None, padding=None, return_tensors=None, **k):
                return {"input_ids": torch.tensor([[zlib.crc32(t.encode()) % 100003] for t in text])}

        class Model:
            logit_scale, logit_bias = torch.tensor(math.log(10.0)), torch.tensor(-4.0)

            def get_text_features(self, input_ids=None, **k):
                out = []
                for i in input_ids[:, 0].tolist():
                    g = torch.Generator().manual_seed(int(i))
                    out.append(torch.randn(768, generator=g))
                return torch.stack(out)
        keep = (G._load, dict(G._TXT))
        G._load = lambda: {"m": Model(), "p": Proc(), "dev": "cpu"}
        G._TXT.clear()
        try:
            g = torch.Generator().manual_seed(7)
            embs = [torch.nn.functional.normalize(torch.randn(2, 768, generator=g), dim=-1) for _ in range(6)]
            blobs = [array.array("f", e.flatten().tolist()).tobytes() for e in embs]
            texts = ["great white shark breaching", "seal island"]
            mine = SL._score_rows_gate(blobs, texts)
            theirs = [G.score_emb(e, texts) for e in embs]
            return mine is not None and len(mine) == 6 and all(abs(a - b) <= 1e-4 for a, b in zip(mine, theirs))
        finally:
            G._load = keep[0]
            G._TXT.clear()
            G._TXT.update(keep[1])
    check("6 stored embeddings x 2 wordings: _score_rows gives gate.score_emb's number (the same prompts, logit scale / bias, sigmoid, "
          "best frame, 4 decimals)", gate_same)

    # ================================================================ 4. the 30-day rule, per channel
    print("4. 'don't reuse across my videos for 30 days', per channel")
    project("q-kelp", TQ, RQ, "Great White Shark", channel="Kelp Channel", status="running", out=False)
    project("q-kelp2", TQ, RQ, "Great White Shark", channel="Kelp Channel", status="running", out=False)
    ok(gw in [a[0] for a in accepted("q-kelp", 1)], "the breach row is free for the Kelp Channel (its only use: Ocean Facts, 40 days ago)")
    check("a use in another Kelp Channel video 10 days ago", lambda: SL.add_use(gw, "kelp-old", "channel:kelp channel",
                                                                                 "channel:kelp channel", 1, time.time() - 10 * DAY, "kept") or True)
    w30 = refused("q-kelp", 1, gw)
    ok(w30 and "30" in w30, f"...then it is not reused in the Kelp Channel's next video: {w30}")
    ok(gw in [a[0] for a in accepted("q-ocean", 1)], "...while Ocean Facts (another channel) may use it")
    SL.add_use(gw2, "kelp-older", "channel:kelp channel", "channel:kelp channel", 1, time.time() - 31 * DAY, "kept")
    ok(gw2 in [a[0] for a in accepted("q-kelp2", 1)], "a use 31 days ago on the same channel: free again")
    SL.set_setting("reuse_days", 0)
    ok(gw in [a[0] for a in accepted("q-kelp", 1)], "reuse_days 0 = the rule off")
    SL.set_setting("reuse_days", 30)
    ok(SL.settings().get("reuse_days") == 30 and SL.REUSE_DAYS == 30, "30 days by default (Papa Tahibou TALL's answer 1)")

    # ================================================================ 6. THE LOCK (before 5: Claims needs an unlocked niche)
    print("6. the lock: the library round only from 10 finished videos in the SAME niche")
    TD = ("When a great white breaches, the seal has no chance. A great white swims past the cage. Night falls over the quiet bay.")
    RD = [(1, "When a great", "Great white shark breaching to catch a seal", ["great white shark breaching seal"]),
          (2, "A great white", "Great white shark swimming past a cage", ["great white shark swimming cage"]),
          (3, "Night falls over", "The quiet bay at night", ["quiet bay night"])]
    for i in range(9):
        filler(f"deep-{i}", "Deep Blue")
    project("deep-new", TD, RD, "Great White Shark", channel="Deep Blue", status="running", out=False)
    ls9 = check("lock_status of a Deep Blue video", lambda: SL.lock_status("deep-new"))
    ok(ls9 and ls9["count"] == 9 and not ls9["unlocked"] and ls9["line"] == "9/10 videos in this niche",
       f"9 finished Deep Blue videos: locked - '{(ls9 or {}).get('line')}'")
    filled, out9 = quiet(SL.fetch_round, "deep-new") if SL else ([], "")
    ok(filled == [] and not any(v.get("lib") for v in jr(os.path.join(PJ, "deep-new", "sources.json")).values())
       and "9/10" in out9, f"...no library round (it says so: {out9.strip()[:110]})")
    cli = quiet(SL.main, ["status", "deep-new"])[1] if SL else ""
    ok("9/10 videos in this niche" in cli, f"the CLI line for the page: {cli.strip().splitlines()[-1][:100] if cli.strip() else ''}")
    ok(len(items()) >= 8, "...while ingest kept the library growing (locked or not)")
    filler("deep-9", "Deep Blue")
    ls10 = SL.lock_status("deep-new")
    ok(ls10["count"] == 10 and ls10["unlocked"] and ls10["reuse"] and ls10["line"] == "10/10 videos in this niche",
       f"the 10th finished video unlocks it: '{ls10['line']}', reuse on by default")
    SL.set_setting("smart_reuse", False)
    filled_off, out_off = quiet(SL.fetch_round, "deep-new")
    ok(filled_off == [] and SL.lock_status("deep-new")["reuse"] is False, f"smart_reuse off: no round ({out_off.strip()[:80]})")
    quiet(SL.main, ["set", "smart_reuse", "on"])
    ok(SL.settings().get("smart_reuse") is True and SL.lock_status("deep-new")["reuse"], "set smart_reuse on (the CLI)")
    filled10, out10 = quiet(SL.fetch_round, "deep-new")
    reg10 = jr(os.path.join(PJ, "deep-new", "sources.json"))
    ok(sorted(filled10) == [1, 2] and reg10.get("1", {}).get("lib") and reg10.get("2", {}).get("lib") and "3" not in reg10,
       f"10 videos: the round fills the great-white lines from the library, the bay line waits for the fetch ({filled10})")
    TW = "Silence. When a great white breaches, the seal has no chance."
    project("deep-w", TW, [(1, "Silence.", "", []), (2, "When a great", "Great white shark breaching to catch a seal",
                                                     ["great white shark breaching seal"])],
            "Great White Shark", channel="Deep Blue", status="running", out=False)
    fw, ow = quiet(SL.fetch_round, "deep-w")
    ok(fw == [2], f"a shot with no words to match (no must_show, no searches) is left to the fetch - the round goes on for the others "
                  f"({fw}; {ow.strip().splitlines()[-1][:90] if ow.strip() else ''})")

    # ================================================================ 5. Claims
    print("5. Claims: one row once per video, a picture once (dHash), a window once")
    SL.set_setting("reuse_days", 0)                            # (the 30-day rule is section 4's: here the Claims alone)
    TE = ("When a great white breaches, the seal has no chance. Again a great white breaches by the boat. Seal Island lies off South "
          "Africa. Seal Island is home to thousands of seals.")
    RE = [(1, "When a great", "Great white shark breaching to catch a seal", ["great white shark breaching seal"]),
          (2, "Again a great", "Great white shark breaching by the boat", ["great white shark breaching seal"]),
          (3, "Seal Island lies", "Seal Island off South Africa", ["Seal Island South Africa"], "image"),
          (4, "Seal Island is", "Seal Island off South Africa", ["Seal Island South Africa"], "image")]
    project("deep-e", TE, RE, "Great White Shark", channel="Deep Blue", status="running", out=False)
    fe, _ = quiet(SL.fetch_round, "deep-e")
    rege = jr(os.path.join(PJ, "deep-e", "sources.json"))
    libs = [v.get("lib") for v in rege.values() if v.get("lib")]
    ok(len(libs) == len(set(libs)) and "1" in rege and "2" in rege and rege["1"]["lib"] != rege["2"]["lib"],
       f"two lines want the same breach row: one gets it, the other the next best row - never one row twice ({libs})")
    ok(sum(1 for k in ("3", "4") if (rege.get(k) or {}).get("lib")) == 1,
       "the Seal Island picture fills ONE of the two Seal Island lines (the same row never twice)")
    left_ = next((k for k in ("3", "4") if not (rege.get(k) or {}).get("lib")), None)
    wh = refused("deep-e", int(left_), r5.get("id")) if left_ else None
    ok(wh == "used in this video already", f"...and a later run of this video never offers it to the other line: {wh}")
    # a picture the video shows already (from a search, another site) and a window it holds already
    TF = "Seal Island lies off South Africa. When a great white breaches, the seal has no chance."
    RF = [(1, "Seal Island lies", "Seal Island off South Africa", ["Seal Island South Africa"], "image"),
          (2, "When a great", "Great white shark breaching to catch a seal", ["great white shark breaching seal"]),
          (3, "Seal Island lies", "x", ["x"])]
    picture(os.path.join(PJ, "deep-f", "media", "shot_9.jpg"), 5, size=(400, 225), words="seal island")
    project("deep-f", TF, RF[:2], "Great White Shark", channel="Deep Blue", status="running", out=False,
            entries={"9": {"platform": "wikimedia", "title": "File:Another Seal Island copy.jpg", "url": "https://example.org/seal.jpg",
                           "license": "CC0", "file": "media/shot_9.jpg", "from": 0, "to": 0, "kind": "image"},
                     "8": yt("gwBreach001", "Massive Great White Breach | Seal Island", "Ocean Films", 9.0, 15.0, "media/shot_8.mp4")})
    ff_, _ = quiet(SL.fetch_round, "deep-f")
    regf = jr(os.path.join(PJ, "deep-f", "sources.json"))
    ok(not (regf.get("1") or {}).get("lib"), "the Seal Island picture the video shows already (another site, another size: dHash) "
                                              "is never put on screen twice")
    ok((regf.get("2") or {}).get("lib") != gw, f"the breach row whose YouTube window the video holds already (9-15 vs 10-16) is never "
                                              f"used again (Claims) - shot 2 got {(regf.get('2') or {}).get('lib')}")
    SL.set_setting("reuse_days", 30)

    # ================================================================ 7. the library round in a stubbed fetch
    print("7. the library round inside studio.fetch (offline fakes): filled shots skip the network")
    REC = []
    netproxy.ENV_FILE = os.path.join(TMP, ".env")
    netproxy.LANE_DIR = os.path.join(TMP, ".lanes")
    os.makedirs(netproxy.LANE_DIR, exist_ok=True)
    open(netproxy.ENV_FILE, "w").write("")                      # no proxies: the home internet, one lane
    progress.ROOT = TMP
    F.COOKIES_TXT = os.path.join(TMP, "cookies.txt")
    open(F.COOKIES_TXT, "w").write("# Netscape HTTP Cookie File\n")

    def fake_search(q, limit=8, cc=True, own_login=None):
        REC.append(("search", q))
        k = re.sub(r"\W+", "", q)[:8]
        return [{"id": f"v{k}{c}aaaaaaaaaa"[:11], "title": f"{q} footage {c}", "duration": 700} for c in "AB"]

    def fake_dl(vid, dest, start, dur, total=0, tell=None):
        REC.append(("dl", vid))
        open(dest, "wb").write(b"\0" * 6000)
        return {"title": vid, "uploader": "Someone", "license": "Creative Commons Attribution license (reuse allowed)"}
    F._yt_search, F.yt_download = fake_search, fake_dl
    F._probe = lambda p: (1920, 1080, 60.0)
    F.clean_offset = lambda path, need, have: 0.0
    F.has_talking_head = lambda p: False
    F.openverse_image = F.wiki_image = F.web_image = F.web_screenshot = lambda *a, **k: None
    F.sheets = lambda slug: None
    F._Ahead.start = lambda *a, **k: None
    F._net_ok = lambda timeout=5.0: True
    F.SEARCH_GAP_S = 0.0
    F.subject_films = lambda slug, say=None: None
    G.score, G.warm = (lambda path, texts: 0.5), (lambda: None)
    G.clip_emb, G.score_emb = (lambda path: None), (lambda emb, texts: 0.5)
    G.slide_ban = lambda *a, **k: None                          # (slide / file / overlay: the flags' fakes above - none on these)
    STOCK = os.path.join(TMP, "stock")
    os.makedirs(STOCK)
    json.dump([], open(os.path.join(STOCK, "stock.json"), "w"))
    F.STOCK_DIR = STOCK
    TG = ("When a great white breaches, the seal has no chance. The old engine coughs and starts. Seal Island lies off South Africa. "
          "Rain falls on the window.")
    RG = [(1, "When a great", "Great white shark breaching to catch a seal", ["great white shark breaching seal"]),
          (2, "The old engine", "An old boat engine starting", ["old boat engine starting"]),
          (3, "Seal Island lies", "Seal Island off South Africa", ["Seal Island South Africa"], "image"),
          (4, "Rain falls on", "Rain on a window", ["rain window"])]
    for i in range(6):
        filler(f"ocean-{i}", "Ocean Facts")                    # (Ocean Facts: 4 + 6 = 10 finished videos - unlocked)
    project("ocean-g", TG, RG, "Great White Shark", channel="Ocean Facts", status="running", out=False)
    ok(SL.lock_status("ocean-g")["unlocked"], f"Ocean Facts is unlocked ({SL.lock_status('ocean-g')['line']})")
    alt = os.path.join(TMP, "other")
    shutil.copytree(os.path.join(PJ, "ocean-g"), os.path.join(alt, "projects", "ocean-g"))
    os.chdir(alt)
    try:
        r_alt, o_alt = quiet(SL.fetch_round, "ocean-g")
    finally:
        os.chdir(TMP)
    ok(r_alt == [] and not o_alt.strip() and not jr(os.path.join(alt, "projects", "ocean-g", "sources.json")),
       "a fetch run in another folder (a test's projects/, not this library's) never gets a library round")
    out = io.StringIO()
    err = None
    with contextlib.redirect_stdout(out):
        try:
            F.fetch("ocean-g")
        except BaseException as e:                              # noqa: BLE001 - (SystemExit too)
            err = e
    log = out.getvalue()
    regg = jr(os.path.join(PJ, "ocean-g", "sources.json"))
    qs = [q for k, q in REC if k == "search"]
    ok(err is None, f"the fetch ran to its end ({err!r})")
    ok((regg.get("1") or {}).get("lib") and (regg.get("3") or {}).get("lib"), "shots 1 (a clip) and 3 (a picture) came from the library")
    ok(not any("great white" in q or "Seal Island" in q for q in qs) and any("engine" in q for q in qs) and any("rain" in q for q in qs),
       f"...and were never searched nor downloaded; shots 2 and 4 went through today's fetch unchanged: {qs}")
    ok((regg.get("2") or {}).get("file") and not (regg.get("2") or {}).get("lib") and (regg.get("4") or {}).get("file"),
       "shots 2 and 4: their own clips, no library mark")
    e1 = regg.get("1") or {}
    ok(e1.get("url") == "https://www.youtube.com/watch?v=gwBreach001" and e1.get("title") == "Massive Great White Breach | Seal Island"
       and e1.get("channel") == "Ocean Films" and "Creative Commons" in str(e1.get("license")) and e1.get("platform") == "youtube"
       and e1.get("from") == 10.0 and e1.get("to") == 16.0 and e1.get("lib") == gw and e1.get("file") == "media/shot_1.mp4",
       "sources.json: the original upload (url, title, channel, licence, window) + its library row")
    lf1 = os.path.join(LIBD, next(r for r in items() if r["id"] == gw)["file"])
    ok(os.path.isfile(os.path.join(PJ, "ocean-g", "media", "shot_1.mp4"))
       and open(os.path.join(PJ, "ocean-g", "media", "shot_1.mp4"), "rb").read() == open(lf1, "rb").read(),
       "media/shot_1.mp4 is a copy of the library's file")
    ok("[fetch] your library: 2 of 4 shots (no search, no download)" in log, "the fetch says so: " +
       next((l for l in log.splitlines() if "[fetch] your library" in l), "(no line)")[:120])
    ok(not re.search(r"kept in|sharks-a|bf-1", "\n".join(l for l in log.splitlines() if "your library" in l)),
       "the fetch log names the row, never the member's other video (2b.7: log tails go into bug reports)")
    ok(not re.search(r"going on from the earlier run", log), "a first fetch whose only finished shots are the library's says no "
                                                            "'going on from the earlier run'")
    from app import jobs as JB
    keepj = JB.PROJ
    JB.PROJ = PJ
    try:
        JB.credits({"slug": "ocean-g", "id": "x"})
    finally:
        JB.PROJ = keepj
    cr = open(os.path.join(PJ, "ocean-g", "CREDITS.md"), encoding="utf-8").read()
    ok("https://www.youtube.com/watch?v=gwBreach001" in cr and "Ocean Films" in cr and "Seal_Island_False_Bay" in cr,
       "CREDITS.md credits the library shots' original uploads (no change to the credits writer)")
    ug = [u for u in uses() if u["slug"] == "ocean-g"]
    ok(sorted(u["shot"] for u in ug) == [1, 3] and all(u["chan"] == "channel:ocean facts" for u in ug),
       "the uses are recorded at once (the 30-day rule sees them for the channel's next video)")
    REC.clear()
    out, rounds, keep_fr = io.StringIO(), [], SL.fetch_round
    SL.fetch_round = lambda *a, **k: rounds.append(a) or keep_fr(*a, **k)
    err = None
    with contextlib.redirect_stdout(out):
        try:
            F.fetch("ocean-g", redo=[2])
        except BaseException as e:                              # noqa: BLE001
            err = e
        finally:
            SL.fetch_round = keep_fr
    ok(err is None and not rounds and "[fetch] your library: 2 of" not in out.getvalue(),
       f"a redo has no library ROUND (its shots ask the library one by one: stage 3's tier) ({err!r})")

    # ================================================================ 8. two ingests at once
    print("8. two ingests of one video at the same time (two processes)")
    TC = " ".join(f"Clip number {w} shows the reef." for w in ("one", "two", "three", "four", "five", "six"))
    RC = [(i + 1, f"Clip number {w}", f"reef {w}", [f"reef {w}"]) for i, w in enumerate(("one", "two", "three", "four", "five", "six"))]
    project("conc-1", TC, RC, "Reef", channel="Reef TV", finished_days=35, review={"misses.json": []},
            entries={str(i): yt(f"conc{i:07d}", f"Reef {i}", "Reef Cam", 1.0, 7.0, clip("conc-1", i, f"reef {i}")) for i in range(1, 7)})
    worker = os.path.join(TMP, "worker.py")
    open(worker, "w", encoding="utf-8").write(
        "import os, sys, time\n"
        f"sys.path.insert(0, {ROOT!r})\n"
        f"os.chdir({TMP!r})\n"
        "from studio import smartlib as SL\n"
        f"SL.ROOT, SL.PROJ, SL.LIB = {TMP!r}, {PJ!r}, {LIBD!r}\n"
        "SL._disk_free = lambda p: 500e9\n"                       # (this PC's own free disk never decides it: the floor)
        "def emb(path, src=None):\n"
        "    time.sleep(0.15)\n"
        "    return [[0.5] * 768, [0.5] * 768]\n"
        "SL._embed = emb\n"
        "SL._probe = lambda p: (1920, 1080, 6.0, 30.0)\n"
        "SL._cut = lambda p, s: None\n"
        "r = SL.ingest(sys.argv[1], say=lambda m: None)\n"
        "print('RESULT', r.get('added'), r.get('known'))\n")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    ps = [subprocess.Popen([sys.executable, "-B", worker, "conc-1"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                           env=env, cwd=TMP) for _ in range(2)]
    outs = [p.communicate(timeout=300)[0] for p in ps]
    rcs = [p.returncode for p in ps]
    conc = [r for r in items() if r["project"] == "conc-1"]
    uc = [u for u in uses() if u["slug"] == "conc-1"]
    ok(rcs == [0, 0], f"both ingests ended cleanly ({rcs}; {' | '.join(o.strip().splitlines()[-1][:80] if o.strip() else '' for o in outs)})")
    ok(len(conc) == 6 and len({r["src_id"] for r in conc}) == 6, f"one row per item: {len(conc)} rows for 6 kept clips")
    ok(len(uc) == 6, f"no use twice: {len(uc)} uses")
    left = [f for d in ("clips", "images", "") for f in (os.listdir(os.path.join(LIBD, d)) if os.path.isdir(os.path.join(LIBD, d)) else [])
            if f.startswith(".in_") or f == ".lock"]
    ok(not left, f"no temp copy and no lock file left ({left})")
    ok(all(os.path.isfile(os.path.join(LIBD, r["file"])) for r in conc), "every row's file is there")

    # ================================================================ 9. the hooks
    print("9. the hooks: every join that finishes a video starts the ingest")
    jsrc = open(os.path.join(ROOT, "app", "jobs.py"), encoding="utf-8").read()
    sj = jsrc.split("def s_join(j):", 1)[-1].split("\ndef ", 1)[0]
    ok("credits(j)" in sj and "smartlib.after_join(" in sj and sj.index("smartlib.after_join(") > sj.index("credits(j)"),
       "app/jobs.py s_join: the ingest starts right after CREDITS.md is written")
    rsrc = open(os.path.join(ROOT, "studio", "render_parts.py"), encoding="utf-8").read()
    rj = rsrc.split("def join_and_qc(", 1)[-1].split("\ndef ", 1)[0]
    ok("smartlib.after_join(" in rj, "studio/render_parts.py join_and_qc (the console render, the assembly line) starts it")
    csrc = open(os.path.join(ROOT, "studio", "cloud.py"), encoding="utf-8").read()
    ok("RP.join_and_qc(" in csrc.split("    def join(self):", 1)[-1][:800], "the cloud render's join is that same join_and_qc")
    spawned = []
    if SL:
        SL._spawn = lambda args, log: spawned.append((list(args), log))
    from studio import render_parts as RP, progress as PRG
    keep = (RP.ROOT, RP.join_parts, RP.qc, PRG.set)
    project("hook-a", TB, RB, "Great White Shark", channel="Ocean Facts", status="running", out=False, review={"misses.json": []})
    os.makedirs(os.path.join(PJ, "hook-a_p1", "out"), exist_ok=True)
    try:
        RP.ROOT, PRG.set = TMP, (lambda *a, **k: None)
        RP.join_parts = lambda lst, final, *a, **k: open(final, "wb").write(b"\0")
        RP.qc = lambda path, footage=None, shots=None: {"duration": 1.0, "codec": "h264", "pix_fmt": "yuv420p", "short_black_flashes": [],
                                                         "black_at": [], "frozen_at": [], "frozen_footage": [], "held_at": []}
        r_ok = quiet(RP.join_and_qc, "hook-a", 1, {"shots": []}, False)[0]
    finally:
        RP.ROOT, RP.join_parts, RP.qc, PRG.set = keep
    ok(r_ok is True and any(a[-3:-1] == ["ingest", "hook-a"] or "hook-a" in a for a, _ in spawned)
       and any(a[1:3] == ["-m", "studio.smartlib"] for a, _ in spawned),
       f"a real join_and_qc of a project of projects/ starts 'python -m studio.smartlib ingest hook-a' ({[a[1:] for a, _ in spawned]})")
    ok(any(lg.endswith(os.path.join("hook-a", "smartlib.log")) for _, lg in spawned), "...its output in projects/hook-a/smartlib.log")
    spawned.clear()
    keepj = (JB.PROJ, JB.run_proc)

    def fake_rp(j_, args, **k):
        if "--join" in args:
            open(args[-1], "wb").write(b"\0")
        return 0
    try:
        JB.PROJ, JB.run_proc = PJ, fake_rp
        jj = {"slug": "hook-a", "id": "h", "parts": 1, "options": {"sfx": True}, "stages": {}}
        quiet(JB.s_join, jj)
    finally:
        JB.PROJ, JB.run_proc = keepj
    ok(any("hook-a" in a for a, _ in spawned) and os.path.isfile(os.path.join(PJ, "hook-a", "CREDITS.md")),
       "the page's join (s_join): CREDITS.md, then the ingest starts")
    spawned.clear()
    other = os.path.join(TMP, "elsewhere", "projects", "hook-b")
    os.makedirs(other)
    open(os.path.join(other, "sources.json"), "w").write("{}")
    ok(SL.after_join("hook-b", other) is False and not spawned, "a project outside this studio's projects/ folder (a test's) never")
    project("hook-c", TB, RB, "Great White Shark", channel="Ocean Facts", out=True)
    ok(SL.after_join("hook-c", os.path.join(PJ, "hook-c")) is False and not spawned,
       "a video no review looked at (nothing a review kept - a test's fixture in projects/ too) starts none")
    os.environ["YTA_NO_SMARTLIB"] = "1"
    ok(SL.after_join("hook-a", os.path.join(PJ, "hook-a")) is False and not spawned, "YTA_NO_SMARTLIB=1: off")
    os.environ.pop("YTA_NO_SMARTLIB")
    ok(SL.after_join("hook-a", os.path.join(PJ, "hook-a")) is True and spawned, "...and on again without it")
    # the CLI
    st_out = quiet(SL.main, ["status"])[1]
    ok("Ocean Facts" in st_out and "videos in this niche" in st_out and "items" in st_out,
       f"python -m studio.smartlib status: {st_out.strip().splitlines()[0][:100] if st_out.strip() else ''}")
    se_out = quiet(SL.main, ["search", "q-ocean", "1"])[1]
    ok("Massive Great White Breach" in se_out and "species" in se_out, "python -m studio.smartlib search <slug> <shot>: the rows + why")
    fid = (item_of("conc-1", 6) or {}).get("id")
    ffile = os.path.join(LIBD, (item_of("conc-1", 6) or {}).get("file") or "-")
    quiet(SL.main, ["forget", str(fid)])
    ok(item_of("conc-1", 6) is None and not os.path.exists(ffile) and not [u for u in uses() if u["item"] == fid],
       "python -m studio.smartlib forget <id>: the row, its uses and its file are gone")

    NO = getattr(SL, "NO_NICHE", "-")

    def item(rid):
        return next((r for r in items() if r["id"] == rid), None)

    def libfile(r):
        return os.path.join(LIBD, *str((r or {}).get("file") or "-").split("/"))

    def edit_plan(slug, fn):
        p = os.path.join(PJ, slug, "plan.json")
        pl = jr(p)
        fn(pl)
        jw(p, pl)

    # ================================================================ 10. a review VERDICT only
    print("10. what the review KEPT: only with a review verdict - never the line check alone, a look never merged, a redo's kept clip")
    NOW = time.time()
    T0, T1, T2, T3, T4 = NOW - 5000, NOW - 4000, NOW - 3000, NOW - 2000, NOW - 1000
    stamp = lambda t: time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t))
    TV = "Harbour boats rock in the wind. Bridge lights glow over the river. Tower bells ring at noon. Park benches fill with people."
    RVX = [(1, "Harbour boats", "harbour boats", ["harbour boats"]), (2, "Bridge lights", "bridge lights river", ["bridge lights"]),
           (3, "Tower bells", "tower bells", ["tower bells"]), (4, "Park benches", "park benches", ["park benches"])]

    def vproj(slug, rv=None, marks=None, options=None, root_files=None):
        """a finished Verdict TV video (4 shots with footage); rv = {name: (content, mtime)} under review/; marks = {shot: {...}}
        into its sources.json entries ("kept", "redo_at"); root_files = {name: text} at its root (the line check's files)"""
        ents = {str(i): yt(f"v{zlib.crc32(slug.encode()) % 10 ** 6:06d}{i:04d}", f"City view {i}", "City Cam", 10.0 * i,
                           10.0 * i + 6, clip(slug, i, RVX[i - 1][2]), **((marks or {}).get(i) or {})) for i in range(1, 5)}
        d = project(slug, TV, RVX, "City Views", channel="Verdict TV", entries=ents, finished_days=40, options=options)
        for name, (content, mt) in (rv or {}).items():
            p = os.path.join(d, "review", name)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            if isinstance(content, str):
                open(p, "w", encoding="utf-8").write(content)
            else:
                jw(p, content)
            if mt:
                os.utime(p, (mt, mt))
        for name, text in (root_files or {}).items():
            open(os.path.join(d, name), "w", encoding="utf-8").write(text)
        return d

    def batch(n, ids, rows=None, at=T0):
        """a review batch as split / its agent leave it: b<n>.prompt.md, b<n>.json (its shots), b<n>.result.json (None: none)"""
        out = {f"b{n}.prompt.md": ("read the sheets", at), f"b{n}.json": ({str(i): {"said": "", "seen": None} for i in ids}, at)}
        if rows is not None:
            out[f"b{n}.result.json"] = (rows, at + 60)
        return out

    def kept(slug):
        k, rf, why = SL.kept_shots(slug)
        return sorted(k), rf, why

    LINES = {"lines.txt": "   1     0.0-   2.4  [video] City view 1\n      SAID: Harbour boats rock in the wind.",
             "lines.json": json.dumps({"1": {"a": 0, "b": 2.4, "said": "Harbour boats rock in the wind.", "score": 0.4}})}
    vproj("v-lc", rv={"redone.json": ({"ids": [2, 3], "at": T2}, None)}, root_files=LINES,
          marks={2: {"kept": stamp(T2), "redo_at": round(T2, 1)}, 3: {"redo_at": round(T2, 1)}})
    k_lc = check("kept_shots of a video checked by the line check alone", lambda: kept("v-lc")) or ([0], {}, "?")
    ok(not k_lc[0] and not k_lc[2], f"the line check alone (lines.txt / lines.json + a redo's marks, no verdict anywhere): nothing "
                                    f"counts as kept ({k_lc[0]}, reviewed: {k_lc[2]!r})")
    r_lc = quiet(SL.ingest, "v-lc")[0] or {}
    ok(not r_lc.get("added") and not [r for r in items() if r["project"] == "v-lc"] and "verdict" in str(r_lc.get("skipped")),
       f"...its ingest stores nothing - not shot 2 (a miss whose clip the redo kept), not shot 3 (redone, no look saw it): "
       f"{str(r_lc.get('skipped'))[:80]}")
    ok(SL.after_join("v-lc", os.path.join(PJ, "v-lc")) is False, "...and its join starts no ingest")
    vproj("v-split", rv={"split.json": ({"ids": None, "at": T0, "full_at": T0}, None), **batch(1, [1, 2, 3, 4])})
    k_sp = kept("v-split")
    ok(not k_sp[0] and not k_sp[2], f"a look dealt out (split.json + its batch) but never merged: no verdict, nothing kept ({k_sp[0]})")
    vproj("v-notdone", rv={"split.json": ({"ids": None, "at": T0, "full_at": T0}, None),
                           **batch(1, [1, 2], [{"id": 1, "ok": True}, {"id": 2, "ok": True}]),
                           **batch(2, [3, 4], [{"id": 3, "ok": True}]), "misses.json": ([], T1)})
    k_nd = kept("v-notdone")
    ok(k_nd[0] == [1, 2, 3] and "never merged" in str(k_nd[1].get(4)),
       f"a merge that said NOT DONE (batch b2 has no row for shot 4): shot 4 is refused, the judged ones kept - {k_nd[0]}, "
       f"4: {k_nd[1].get(4)}")
    vproj("v-nores", rv={"split.json": ({"ids": None, "at": T0, "full_at": T0}, None),
                         **batch(1, [1, 2], [{"id": 1, "ok": True}, {"id": 2, "ok": True}]), **batch(2, [3, 4]),
                         "misses.json": ([], T1)})
    k_nr = kept("v-nores")
    ok(k_nr[0] == [1, 2] and {3, 4} <= set(k_nr[1]), f"...and a batch with no result file at all: its shots are refused ({k_nr[0]})")
    m2 = [{"id": 2, "ok": False, "severity": "hard", "problem": "a presenter", "redone": "new"}]
    vproj("v-look2", rv={"split.json": ({"ids": [2, 3], "at": T3, "full_at": T0}, None),
                         **batch(1, [2, 3], [{"id": 2, "ok": True}, {"id": 3, "ok": True}], at=T3),
                         "misses.json": (m2, T2), "misses_before_redo.json": (m2, T2), "redone.json": ({"ids": [2, 3], "at": T2}, None)},
          marks={2: {"redo_at": round(T2, 1)}, 3: {"redo_at": round(T2, 1)}})
    k_l2 = kept("v-look2")
    ok(k_l2[0] == [1, 4] and 3 in k_l2[1], f"a 2nd look dealt out but never merged (misses.json older than its split): shot 3 - redone "
                                           f"by hand, its new clip in that look - is refused ({k_l2[0]}; 3: {k_l2[1].get(3)})")
    m_e = [{"id": 2, "ok": False, "severity": "hard", "problem": "a presenter", "redone": "kept"}]
    rows_e = [{"id": 1, "ok": True}, {"id": 2, "ok": False, "severity": "hard", "problem": "a presenter"}, {"id": 3, "ok": True},
              {"id": 4, "ok": True}]
    vproj("v-kept", rv={"split.json": ({"ids": None, "at": T0, "full_at": T0}, None), **batch(1, [1, 2, 3, 4], rows_e),
                        "misses.json": (m_e, T2), "misses_before_redo.json": (m_e, T2), "redone.json": ({"ids": [2, 3], "at": T2}, None)},
          marks={2: {"kept": stamp(T2), "redo_at": round(T2, 1)}, 3: {"kept": stamp(T2), "redo_at": round(T2, 1)}})
    k_k = kept("v-kept")
    ok(k_k[0] == [1, 4] and "kept" in str(k_k[1].get(3)),
       f"a team review + `redo 2,3 --hard`, both kept their old clip (sources.json 'kept' - still misses): shot 3, named by hand "
       f"with no row before the redo, is refused too ({k_k[0]}; 3: {k_k[1].get(3)})")
    vproj("v-passed", rv={"split.json": ({"ids": [2], "at": T3, "full_at": T0}, None), **batch(1, [2], [{"id": 2, "ok": True}], at=T3),
                          "misses.json": ([], T4), "misses_before_redo.json": (m_e, T2), "redone.json": ({"ids": [2], "at": T2}, None)},
          marks={2: {"kept": stamp(T2), "redo_at": round(T2, 1)}})
    k_p = kept("v-passed")
    ok(k_p[0] == [1, 2, 3, 4], f"...while a kept clip that a later look passed (a 2nd look after the redo, merged) is kept ({k_p[0]})")
    vproj("v-late", rv={"split.json": ({"ids": None, "at": T0, "full_at": T0}, None),
                        **batch(1, [1, 2, 3, 4], [{"id": i, "ok": True} for i in range(1, 5)]), "misses.json": ([], T1),
                        "misses_before_redo.json": ([], T2), "redone.json": ({"ids": [4], "at": T2}, None)},
          marks={4: {"redo_at": round(T2, 1)}})
    k_g = kept("v-late")
    ok(k_g[0] == [1, 2, 3] and 4 in k_g[1], f"a clip a redo brought after the shot's last look (redo_at newer, no look since) is "
                                           f"refused ({k_g[0]}; 4: {k_g[1].get(4)})")
    vproj("v-page", options={"runner": "page"}, marks={2: {"redo_at": round(T2, 1)}, 3: {"redo_at": round(T4, 1)}})
    jpg = os.path.join(PJ, "v-page", "job.json")
    jj_ = jr(jpg)
    jj_["stages"] = {"review": {"status": "done", "ended": T3}}
    jw(jpg, jj_)
    k_h = kept("v-page")
    ok(k_h[2] and k_h[0] == [1, 2, 4] and 3 in k_h[1], f"the page's own review approved by the member: its shots are kept - a clip "
                                                       f"replaced before the approval too, never one replaced after it ({k_h[0]})")

    # ================================================================ 11. the copy = the window the fetch cut-tested (a REAL clip)
    print("11. the library's copy is the window the fetch's own cut test cleared (a REAL clip: a hard cut in its unchecked tail)")

    def realclip(path, pattern):
        """a real 9 s clip: 6 s of a moving test pattern, then a hard cut to 3 s of another (fetch's scene scan sees it at 6.0 s)"""
        return subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"{pattern}=size=640x360:rate=30:duration=6",
                               "-f", "lavfi", "-i", "mandelbrot=size=640x360:rate=30", "-filter_complex",
                               "[1:v]trim=duration=3,setpts=PTS-STARTPTS[b];[0:v][b]concat=n=2:v=1:a=0,format=yuv420p[v]", "-map",
                               "[v]", "-c:v", "libx264", "-preset", "ultrafast", "-g", "30", path], capture_output=True, text=True)
    RA_, RB_ = os.path.join(TMP, "real_a.mp4"), os.path.join(TMP, "real_b.mp4")
    rcs_ = [realclip(RA_, "testsrc2").returncode, realclip(RB_, "testsrc").returncode]
    ok(rcs_ == [0, 0] and REAL["has_cut"](RA_, 8.0) and not REAL["has_cut"](RA_, 5.5),
       f"two real 9 s clips: clean for 6 s, a hard cut at 6.0 s (fetch.has_cut finds it only past 6 s) ({rcs_})")
    for i in range(9):
        filler(f"tail-f{i}", "Tail TV")
    TTS = "The crane lifts a red box onto the ship today. Gulls cry over the quiet dock."
    RTS = [(1, "The crane lifts", "Crane lifting a red box onto a ship", ["crane lifting box ship"]),
           (2, "Gulls cry", "Gulls over a dock", ["gulls dock"])]

    def put_real(slug, src, words):
        p = os.path.join(PJ, slug, "media", "shot_1.mp4")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        shutil.copyfile(src, p)
        CONTENT[md5(p)] = words_of(words)
        return "media/shot_1.mp4"
    project("tail-src", TTS, RTS, "Harbour Work", channel="Tail TV", finished_days=40, review={"misses.json": []},
            entries={"1": yt("tailSrc0001", "Harbour Crane Day", "Dock Cam", 100.0, 105.5,
                             put_real("tail-src", RA_, "crane lifting red box onto ship"))})   # (its 4.0 s shot + 1.5 s: the window)
    # (the fetch scored the whole 9 s file: its cache entry's 0.7 frame - 6.3 s - is the fractal past the cut)
    SRC_CACHE[md5(os.path.join(PJ, "tail-src", "media", "shot_1.mp4"))] = words_of("crane lifting red box onto ship mandelbrot fractal")
    quiet(SL.ingest, "tail-src")
    rt = item_of("tail-src", 1) or {}
    real_d = REAL["probe"](libfile(rt))[2] if os.path.isfile(libfile(rt)) else None
    ok(rt and abs(float(rt.get("dur") or 0) - 5.5) < 0.1 and real_d and real_d < 5.65 and not REAL["has_cut"](libfile(rt), real_d),
       f"the library holds the 5.5 s the fetch's cut test cleared (from - to), not the 9 s file with its unchecked tail: row "
       f"{rt.get('dur')} s, file {real_d} s")
    ok(rt.get("emb") and fake_score([rt["emb"]], ["mandelbrot fractal"]) == [0.0],
       "...and its embedding is the copy's own frames - never the whole file's cache entry, whose 0.7 frame sat in the tail")
    TTN = "The crane lifts a red box onto the ship and then another one again and again. Gulls cry over the quiet dock."
    project("tail-new", TTN, RTS, "Harbour Work", channel="Tail TV", status="running", out=False)
    ft_, ot_ = quiet(SL.fetch_round, "tail-new")
    dn = os.path.join(PJ, "tail-new", "media", "shot_1.mp4")
    seen_ = min(REAL["probe"](dn)[2] or 0, 6.4 + 0.72) if os.path.isfile(dn) else 0
    ok(ft_ == [1] and seen_ and not REAL["has_cut"](dn, seen_),
       f"a 6.4 s shot takes it (slowed to fit, as a short take): nothing it shows was left unchecked - no cut in its first "
       f"{seen_:.2f} s ({ft_})")
    project("tail-old", TTS.replace("lifts a red box", "loads a blue crate"),
            [(1, "The crane loads", "Crane loading a blue crate", ["crane loading blue crate"]), RTS[1]], "Harbour Work",
            channel="Tail TV", finished_days=40, review={"misses.json": []},
            entries={"1": yt("tailOld0001", "Blue Crate Crane", "Dock Cam", 0.0, 0.0,
                             put_real("tail-old", RB_, "crane loading blue crate"))})   # (an old row: no window known)
    quiet(SL.ingest, "tail-old")
    ro_ = item_of("tail-old", 1) or {}
    project("tail-new2", TTN.replace("lifts a red box", "loads a blue crate"),
            [(1, "The crane loads", "Crane loading a blue crate", ["crane loading blue crate"]), RTS[1]], "Harbour Work",
            channel="Tail TV", status="running", out=False)
    ft2, ot2 = quiet(SL.fetch_round, "tail-new2")
    ok(ro_.get("dur") and float(ro_["dur"]) > 8.5 and ft2 == [] and "source cut" in ot2,
       f"a row stored whole (no window known: {ro_.get('dur')} s) is refused where the new shot would show its cut (the round's own "
       f"cut test over the shot's length + its transitions): {next((l for l in ot2.splitlines() if 'left out' in l), ot2.strip())[:120]}")

    # ================================================================ 12. the round runs THIS line's checks
    print("12. the round checks the copy with THIS line's words (marks, slides, logos kept for another line never come along)")
    for i in range(9):
        filler(f"mark-f{i}", "Mark TV")
    TMS = ("The headline on the screen said the tram market had crashed. The company changed its logo in that year. The BBC's Planet "
           "Earth crew filmed the neon lights at night. The presentation showed the kiosk budget. The ferris wheel sleeps under a "
           "dark sky. The zeppelin drifts over the bay. The old film shows the lighthouse.")
    RMS = [(1, "The headline on", "Tram market crash headline on a screen", ["tram market crash screen"]),
           (2, "The company changed", "Acme Motors new logo", ["Acme Motors logo"], "image"),
           (3, "The BBC's Planet", "Neon lights at night", ["neon lights night"]),
           (4, "The presentation showed", "Kiosk budget presentation", ["kiosk budget presentation"]),
           (5, "The ferris wheel", "Ferris wheel under a dark sky", ["ferris wheel dark"]),
           (6, "The zeppelin drifts", "Zeppelin over the bay", ["zeppelin bay"], "image"),
           (7, "The old film", "Lighthouse", ["lighthouse"], "image")]
    TITLE_BBC = "Neon Lights at Night | Planet Earth | BBC Earth"
    em = {"1": yt("markHead001", "Tram Market Crash Coverage", "Market Cam", 10, 16,
                  clip("mark-src", 1, "tram market crash screen headline", overlay="burnt-in captions / text bar (3 of 5 frames)")),
          "2": {"platform": "wikimedia", "title": "File:Acme Motors 2019.png", "license": "CC BY-SA 4.0", "author": "Acme",
                "url": "https://commons.wikimedia.org/wiki/File:Acme_Motors_2019.png", "file": "media/shot_2.png", "from": 0, "to": 0,
                "kind": "image"},
          "3": yt("markBBC0003", TITLE_BBC, "BBC Earth", 20, 26,
                  clip("mark-src", 3, "neon lights night crew",
                       overlay="another channel's logo / watermark burnt in (corner at 0,3 51x19 of 640 px, strokes 0.21)", corner=True)),
          "4": yt("markSlid004", "Kiosk Budget Talk", "Town Hall", 30, 36,
                  clip("mark-src", 4, "kiosk budget presentation", slide="slide / text card, not footage (2 of 3 frames)")),
          "5": yt("markDark005", "Ferris Wheel Night Sky", "Sky Cam", 40, 46,
                  clip("mark-src", 5, "ferris wheel dark sky", file="mostly black (3.0 of 6.0 s)")),
          "6": {"platform": "wikimedia", "title": "File:Zeppelin NT over the bay.jpg", "license": "CC BY 2.0", "author": "B. Pilot",
                "url": "https://commons.wikimedia.org/wiki/File:Zeppelin_NT_over_the_bay.jpg", "file": "media/shot_6.jpg", "from": 0,
                "to": 0, "kind": "image", "query": "subject photos", "pool": "zeppelin_1.jpg", "match": 0.6},   # (a subject photo)
          "7": {"platform": "youtube-frame", "id": "lightFilm01", "title": "Lighthouse Film", "channel": "Coast Cam",
                "license": "Creative Commons Attribution license (reuse allowed)", "file": "media/shot_7.jpg", "from": 30.0,
                "to": 30.0, "kind": "image", "query": "hand-cut"}}                                                # (a film's frame)
    picture(os.path.join(PJ, "mark-src", "media", "shot_2.png"), 202, words="acme motors cars logo")
    flag(os.path.join(PJ, "mark-src", "media", "shot_2.png"), graphic="a logo / flat graphic, not a photo (99% of it flat colour)")
    for k_, seed_, w_ in ((6, 206, "zeppelin bay sky"), (7, 207, "lighthouse tower sea")):   # (a plane on a clear sky: "flat" -
        picture(os.path.join(PJ, "mark-src", "media", f"shot_{k_}.jpg"), seed_, words=w_)     # the fetch never logo-tests these)
        flag(os.path.join(PJ, "mark-src", "media", f"shot_{k_}.jpg"), graphic="a logo / flat graphic, not a photo (78% of it flat)")
    project("mark-src", TMS, RMS, "Metro Life", channel="Mark TV", finished_days=40, review={"misses.json": []}, entries=em)
    jw(os.path.join(PJ, "mark-src", "searches.json"), {"searches": [{"q": "neon lights night", "hits": [
        {"id": "markBBC0003", "title": TITLE_BBC, "channel": "BBC Earth", "channel_is_verified": True}]}]})
    quiet(SL.ingest, "mark-src")
    mk = {i: (item_of("mark-src", i) or {}).get("id") for i in range(1, 8)}
    ok(all(mk.values()) and json.loads((item(mk[3]) or {}).get("entry") or "{}").get("verified") is True,
       f"7 rows kept on lines about a screen, a logo, the BBC, a presentation, the night, a zeppelin and a lighthouse - the BBC "
       f"upload's verified channel kept with its row ({mk})")
    TMN = ("Investors watched the tram market crash on the floor. Acme sold two million cars that year. Tourists love the neon lights "
           "at night. The BBC's Planet Earth crew filmed the neon lights again. The mayor gave a short talk about the kiosk budget. "
           "The ferris wheel sleeps under a dark sky. A zeppelin drifts over the quiet bay. The lighthouse stands on the cliff.")
    RMN = [(1, "Investors watched", "Tram market crash", ["tram market crash"]),
           (2, "Acme sold", "Acme Motors cars", ["Acme Motors cars"], "image"),
           (3, "Tourists love", "Neon lights at night", ["neon lights night"]),
           (4, "The BBC's Planet", "Neon lights at night", ["neon lights night"]),
           (5, "The mayor gave", "Kiosk budget", ["kiosk budget"]),
           (6, "The ferris wheel", "Ferris wheel under a dark sky", ["ferris wheel dark"]),
           (7, "A zeppelin drifts", "Zeppelin over the bay", ["zeppelin bay"], "image"),
           (8, "The lighthouse stands", "Lighthouse", ["lighthouse"], "image")]
    project("mark-new", TMN, RMN, "Metro Life", channel="Mark TV", status="running", out=False)
    ok(SL.lock_status("mark-new")["unlocked"], f"Mark TV is unlocked ({SL.lock_status('mark-new')['line']})")
    CALLS.clear()
    fm, om = quiet(SL.fetch_round, "mark-new")
    regm = jr(os.path.join(PJ, "mark-new", "sources.json"))
    lib_of = lambda k: (regm.get(str(k)) or {}).get("lib")
    left = lambda rid: next((l for l in om.splitlines() if f"library #{rid} left out" in l), "")
    ok(lib_of(1) != mk[1] and "caption" in left(mk[1]),
       f"a clip with a caption bar, kept for a line about a headline on a screen, never fills an ordinary line: {left(mk[1])[:110]}")
    asked = [c[2] for c in CALLS if c[0] == "overlay" and os.path.basename(c[1]) == os.path.basename(libfile(item(mk[1])))]
    ok(asked and all("Investors watched" in a and "headline" not in a for a in asked),
       f"...the overlay check was asked with THIS line's words, never the line it was kept for: {str(asked[:1])[:110]}")
    ok(lib_of(2) != mk[2] and "flat graphic" in left(mk[2]),
       f"a logo picture kept for a line about a logo never fills a line about the company's cars: {left(mk[2])[:100]}")
    ok(lib_of(3) != mk[3] and "logo / watermark" in left(mk[3]) and lib_of(4) == mk[3],
       f"the BBC's own upload with its corner bug: refused on a line that names no broadcaster, taken on the BBC line (gate.owner_mark: "
       f"its own bug there) - shot 3 {lib_of(3)}, shot 4 {lib_of(4)}")
    ok(lib_of(5) != mk[4] and "slide" in left(mk[4]), f"a slide kept for a line about a presentation never fills a plain line: "
                                                      f"{left(mk[4])[:100]}")
    ok(lib_of(6) != mk[5] and "mostly black" in left(mk[5]), f"a black clip never: {left(mk[5])[:100]}")
    ok(any(c[0] == "cut" for c in CALLS), "...and the cut test ran on the clips it would show")
    ok(lib_of(7) == mk[6] and lib_of(8) == mk[7] and all((regm.get(k) or {}).get("pool") is True
                                                         and (regm.get(k) or {}).get("query") == "library" for k in ("7", "8")),
       f"a subject photo and a film's frame get no logo test in the round either - as in the fetch (graphic_reason calls a plane on a "
       f"clear sky flat) - and their entries say so (pool: true, never the other video's pool file name; query stays 'library' - "
       f"the 11-16 review, finding 5): shots 7 / 8 -> {lib_of(7)} / {lib_of(8)}")

    # ================================================================ 13. the niche
    print("13. the niche: a catalog style is no niche (10 unrelated Documentary videos unlock nothing); a member's own style is one")
    FW = ("Filler words for a finished video here.", [(1, "Filler words", "filler", ["filler"])])
    for i, subj in enumerate(("Sharks", "Abilene", "Ediacaran", "Molasses", "Panama Canal", "Learjet", "Nordhavn", "Stargate",
                              "Roman Empire", "Bitcoin")):
        project(f"cat-{i}", *FW, subj, finished_days=50)
    project("cat-new", *FW, "Iceland Volcanoes", status="running", out=False)
    ls_c = SL.lock_status("cat-new")
    ok(ls_c["niche"] == NO and ls_c["count"] == 0 and not ls_c["unlocked"] and not ls_c["reuse"],
       f"10 finished Documentary videos on 10 unrelated subjects, no channel named: no niche - nothing unlocked ('{ls_c['line'][:60]}')")
    fr_c, out_c = quiet(SL.fetch_round, "cat-new")
    ok(fr_c == [] and "no niche named" in out_c, f"...the round says why: {out_c.strip()[:110]}")

    def ustyle(sid, **kw):
        jw(os.path.join(TMP, "user_styles", sid, "request.json"), dict({"id": sid, "name": sid.replace("_", " ").title(),
                                                                         "status": "ready"}, **kw))
    ustyle("reef_look", niche="coral reefs")
    ustyle("desk_pack", pack=True, niche="History")
    for i in range(10):
        project(f"own-{i}", *FW, f"Reef {i}", finished_days=50, options={"style": "reef_look", "style_name": "Reef Look"})
    project("own-new", *FW, "Reef 11", status="running", out=False, options={"style": "reef_look"})
    ls_o = SL.lock_status("own-new")
    ok(ls_o["niche"] == "style:reef_look" and ls_o["label"] == "coral reefs" and ls_o["count"] == 10 and ls_o["unlocked"],
       f"a member's own style (Video Reaper: 'it IS their niche') is one niche: {ls_o['count']} videos, '{ls_o['label']}'")
    ok(SL.niche_of(job={"options": {"style": "documentary", "niche_style": "reef_look"}})[0] == "style:reef_look"
       and SL.niche_of(job={"options": {"style": "reef_look", "base_style": "documentary"}})[0] == "style:reef_look",
       "a NICHE MATCH tune is the niche - before use-style (options.niche_style) and after it (options.style) - never its catalog "
       "base_style")
    ok(SL.niche_of(job={"options": {"style": "desk_pack"}})[0] == NO and SL.niche_of(job={"options": {"style": "gone_style"}})[0] == NO,
       "a style pack is no niche, nor a style that is not there")
    st_n = quiet(SL.main, ["status"])[1]
    ok("name no niche" in st_n and "coral reefs" in st_n, f"`status` says how many videos name no niche: "
                                                         f"{next((l for l in st_n.splitlines() if 'no niche' in l), '')[:100]}")

    # ================================================================ 14. Autopilot runs without a cid
    print("14. Autopilot: a run with no channel is the FIRST channel's (autopilot._run_cid), never today's")
    APD = os.environ["YTA_AUTOPILOT_DIR"]
    OLD, NEW = "UColdchannel00000000000a", "UCnewchannel00000000000b"
    jw(os.path.join(APD, "state.json"), {"channel": {"cid": NEW, "name": "Cooking Daily"},
                                          "channels": [{"cid": NEW, "name": "Cooking Daily", "dir": f"channels/{NEW}"}],
                                          "archived": [{"cid": OLD, "name": "Shark Facts", "dir": ""}]})
    for i in range(10):
        jw(os.path.join(APD, "runs", f"old{i}.json"), {"id": f"old{i}", "created": time.time() - 40 * DAY})   # (before 10-25: no cid)
        project(f"ap-old-{i}", *FW, "Sharks", finished_days=40, options={"autopilot": f"old{i}"})
    jw(os.path.join(APD, "runs", "new1.json"), {"id": "new1", "cid": NEW})
    project("ap-new", *FW, "Pasta", status="running", out=False, options={"autopilot": "new1"})
    project("ap-gone", *FW, "Sharks", finished_days=5, options={"autopilot": "gone1"})   # (Remove card: its run file deleted)
    from studio import autopilot as AP
    ok(SL.niche_of("ap-old-0") == (f"yt:{OLD}", "Shark Facts") and AP._run_cid({"id": "old0"}) == OLD
       and SL.channel_of(SL._job("ap-old-0")) == f"yt:{OLD}",
       f"a run with no cid belongs to the first channel (dir ''), as autopilot._run_cid says - not today's: {SL.niche_of('ap-old-0')}")
    ls_ap = SL.lock_status("ap-new")
    ok(ls_ap["niche"] == f"yt:{NEW}" and ls_ap["count"] == 0 and not ls_ap["unlocked"],
       f"the new Autopilot channel inherits none of the old channel's videos: {ls_ap['count']}/10, locked")
    ok(SL.niche_count(f"yt:{OLD}") == 10, f"...Shark Facts keeps its 10 ({SL.niche_count(f'yt:{OLD}')})")
    ok(SL.niche_of("ap-gone")[0] != f"yt:{NEW}" and SL.channel_of(SL._job("ap-gone")) != f"yt:{NEW}",
       f"a run whose file is gone names no channel - never today's: {SL.niche_of('ap-gone')}")

    # ================================================================ 15. a row whose file is gone
    print("15. a row whose library file is gone gets it back from the next video that keeps the same moment / picture")
    rb = item_of("bf-1", 1) or {}
    os.remove(libfile(rb))
    st_g = quiet(SL.status)[0] or {}
    ok(st_g.get("gone") == 1, f"`status` counts it as an item without its file (never its bytes): {st_g.get('gone')}")
    ok(rb.get("id") not in [c["id"] for c in SL.candidates("q-ocean", 1)], "a row whose file is gone is never offered to a shot")
    project("dead-b", TB, RB, "Great White Shark", channel="Ocean Facts", finished_days=35, review={"misses.json": []},
            entries={"1": yt("gwBoat00001", "Great White Breaching Next to Our Boat", "Sea Trips", 20.5, 26.5,
                             clip("dead-b", 1, "great white shark breaching boat"))})
    r_db = quiet(SL.ingest, "dead-b")[0] or {}
    rb2 = item(rb.get("id")) or {}
    ok(r_db.get("restored") == 1 and os.path.isfile(libfile(rb2)) and rb2.get("src_from") == 20.5
       and json.loads(rb2.get("entry") or "{}").get("from") == 20.5 and not [r for r in items() if r["project"] == "dead-b"],
       f"the next video that keeps the same moment (20.5-26.5 over 20-26): its copy is the row's file again, with its window "
       f"({r_db.get('restored')} restored, file {rb2.get('file')}, from {rb2.get('src_from')})")
    ok(rb.get("id") in [c["id"] for c in SL.candidates("q-ocean", 1)] and (quiet(SL.status)[0] or {}).get("gone") == 0,
       "...and the round offers it again")
    rc_ = item_of("abilene-tx", 2) or {}
    os.remove(libfile(rc_))
    el = json.loads(rc_.get("entry") or "{}")
    el.update(kind="video", query="library", match=0.9, lib=rc_.get("id"), lib_from="abilene-tx",
              file=clip("dead-lib", 1, "abilene texas drone"))
    project("dead-lib", "The drone rises over Abilene at sunset.", [(1, "The drone rises", "Abilene, Texas from a drone",
                                                                      ["Abilene Texas drone"])], "Abilene Texas",
            channel="Town Walks", finished_days=35, review={"misses.json": []}, entries={"1": el})
    r_dl = quiet(SL.ingest, "dead-lib")[0] or {}
    ok(r_dl.get("restored") == 1 and os.path.isfile(libfile(item(rc_.get("id")))),
       f"...a library shot the review kept, whose library file is gone: its copy is the file again ({r_dl})")
    rp_ = item_of("sharks-a", 5) or {}
    os.remove(libfile(rp_))
    picture(os.path.join(PJ, "dead-pic", "media", "shot_1.jpg"), 5, words="seal island south africa")
    project("dead-pic", "Seal Island lies off the coast of South Africa.", [(1, "Seal Island", "Seal Island", ["Seal Island"],
                                                                             "image")], "Seals", channel="Ocean Facts",
            finished_days=35, review={"misses.json": []},
            entries={"1": {"platform": "wikimedia", "title": "File:Seal Island False Bay.jpg", "license": "CC BY-SA 4.0",
                           "author": "A. Photographer", "url": "https://commons.wikimedia.org/wiki/File:Seal_Island_False_Bay.jpg",
                           "file": "media/shot_1.jpg", "from": 0, "to": 0, "kind": "image"}})
    r_dp = quiet(SL.ingest, "dead-pic")[0] or {}
    ok(r_dp.get("restored") == 1 and os.path.isfile(libfile(item(rp_.get("id")))), f"...a picture too ({r_dp})")

    # ================================================================ 16. the round's filters, each alone
    print("16. each filter of the round refuses alone; a model change re-embeds; a stale lock; refused_for; ingest --join backfills")
    TFL = ("When a great white breaches, the seal has no chance. Another great white breaches near the boat at dawn. Seal Island lies "
           "off the coast of South Africa. A third great white breaches beside the cage. Yet another great white breaches in the "
           "bay. Rangers count the young pups on the beach while the waves roll in and the wind blows the sand across the rocks. "
           "The end.")
    GWL = ("Great white shark breaching to catch a seal", ["great white shark breaching seal"])
    RFL = [(1, "When a great", *GWL), (2, "Another great white", *GWL),
           (3, "Seal Island lies", "Seal Island off South Africa", ["Seal Island South Africa"], "image"),
           (4, "A third great", *GWL), (5, "Yet another great", *GWL),
           (6, "Rangers count the", "Rangers counting seal pups on a beach", ["rangers counting seal pups beach"]),
           (7, "The end.", "", [])]
    project("flt-1", TFL, RFL, "Great White Shark", channel="Filter TV", status="running", out=False)
    sealurl = "https://commons.wikimedia.org/wiki/File:Seal_Island_False_Bay.jpg"
    project("short-src", "Rangers count the young pups. The end.", [(1, "Rangers count", "Rangers counting seal pups on a beach",
                                                                      ["rangers counting seal pups beach"]), (2, "The end.", "", [])],
            "Seals", channel="Filter TV", finished_days=40, review={"misses.json": []},
            entries={"1": yt("shortSrc001", "Counting Pups", "Wild Coast", 50.0, 54.0,
                             clip("short-src", 1, "rangers counting seal pups beach", dur=4.0))})
    quiet(SL.ingest, "short-src")
    rs_ = (item_of("short-src", 1) or {}).get("id")

    def flt(pl):
        S = {s["id"]: s for s in pl["shots"]}
        S[1]["avoid"] = ["gwBreach001"]
        S[2]["avoid_lib"] = [gw]
        S[3]["avoid_photos"] = [{"url": sealurl}]
        S[4]["avoid_channels"] = ["Ocean Films"]
    edit_plan("flt-1", flt)
    ok(gw in [a[0] for a in accepted("flt-1", 5)], "the Seal Island breach row is free for a plain great-white line of this video")
    ok("upload" in str(refused("flt-1", 1, gw)), f"...never on a shot whose avoid list holds its upload: {refused('flt-1', 1, gw)}")
    ok("library row" in str(refused("flt-1", 2, gw)), f"...nor whose avoid_lib holds the row: {refused('flt-1', 2, gw)}")
    ok("picture" in str(refused("flt-1", 3, r5.get("id"))), f"a picture whose url is on the shot's avoid_photos never: "
                                                            f"{refused('flt-1', 3, r5.get('id'))}")
    ok("channel refused" in str(refused("flt-1", 4, gw)), f"an upload of a channel the review banned on that shot never: "
                                                         f"{refused('flt-1', 4, gw)}")
    ok(rs_ and "too short" in str(refused("flt-1", 6, rs_)), f"a 4 s row never fills an 8.8 s line (fetch's SHORT_TAKE): "
                                                            f"{refused('flt-1', 6, rs_)}")
    project("flt-arch", TFL, RFL, "Great White Shark", channel="Filter TV", status="running", out=False, plan_extra={"archive": True})
    ok("archive" in str(refused("flt-arch", 5, gw)), f"an archive video never takes modern footage: {refused('flt-arch', 5, gw)}")
    project("list-src", "Number one is the paper lantern parade. The end.", [(1, "Number one", "Paper lantern parade",
                                                                               ["paper lantern parade"]), (2, "The end.", "", [])],
            "Festivals", channel="List TV", finished_days=40, review={"misses.json": []},
            entries={"1": yt("lantern0001", "Top 10 Lantern Parades Ever", "Fest Cam", 5, 11, clip("list-src", 1,
                                                                                                   "paper lantern parade"))})
    quiet(SL.ingest, "list-src")
    rl_ = (item_of("list-src", 1) or {}).get("id")
    project("title-new", "The paper lantern parade lights the town. The end.", [(1, "The paper lantern", "Paper lantern parade",
                                                                                  ["paper lantern parade"]), (2, "The end.", "", [])],
            "Metro Life", channel="Mark TV", status="running", out=False, plan_extra={"topic": True})   # (a topic video: no subject
    #                                                                                                       lock - the title rule decides)
    ft_t, ot_t = quiet(SL.fetch_round, "title-new")
    ok(rl_ and ft_t == [] and "'top 10' in title" in ot_t,
       f"a 'Top 10' upload kept for a list line never fills a plain line (the title rule with THIS line's words): "
       f"{next((l for l in ot_t.splitlines() if 'left out' in l), ot_t.strip())[:100]}")
    for slug_, kw_ in (("forbid-com", {"plan_extra": {"commentary": True}}), ("forbid-nr", {"options": {"no_reuse": True}}),
                       ("forbid-gta", {"options": {"style": "gta_countdown"}})):
        project(slug_, TMN, RMN, "Metro Life", channel="Mark TV", status="running", out=False, **kw_)
        fz, oz = quiet(SL.fetch_round, slug_)
        ok(fz == [] and not oz.strip(), f"{slug_}: no library round for a video whose licence mode forbids reuse - and no line "
                                        f"about it at all (2b.6) '{oz.strip()[:60]}'")
    keepv = G._GATE_V
    G._GATE_V = keepv + 100
    try:
        SL.candidates("q-ocean", 1)
        ok((item(gw) or {}).get("emb_v") == keepv + 100, "a gate._GATE_V change: a row is embedded again from its file before it "
                                                         "is scored")
    finally:
        G._GATE_V = keepv
    SL.candidates("q-ocean", 1)
    lp = os.path.join(LIBD, ".lock")
    gone_p = subprocess.Popen([sys.executable, "-c", "pass"])
    gone_p.wait()
    for what, info, age in (("a process that is gone", {"pid": gone_p.pid, "at": time.time()}, 0),
                            ("a live process, 20 minutes ago", {"pid": os.getpid(), "at": time.time() - 1200}, 1200)):
        jw(lp, info)
        os.utime(lp, (time.time() - age, time.time() - age))
        t0 = time.time()
        try:
            with SL._writer(wait=6):
                pass
            took = time.time() - t0
            ok(took < 3 and not os.path.exists(lp), f"a lock left by {what} is stale: taken over at once ({took:.2f} s)")
        except SL.Busy:
            ok(False, f"a lock left by {what} is stale: taken over at once (it waited {time.time() - t0:.0f} s, then Busy)")
        with contextlib.suppress(OSError):
            os.remove(lp)
    gc_ = (item_of("bf-1", 2) or {}).get("id")
    er = json.loads((item(gc_) or {}).get("entry") or "{}")
    er.update(kind="video", query="library", match=0.8, lib=gc_, lib_uid=SL.lib_uid(), lib_from="bf-1",
              file=clip("refd", 1, "great white shark swimming cage"))
    project("refd", TB, RB[:1], "Great White Shark", channel="Ocean Facts", finished_days=33, entries={"1": er},
            review={"misses.json": [{"id": 1, "ok": False, "severity": "soft", "problem": "not the cage"}]})
    quiet(SL.ingest, "refd")
    rfd = json.loads((item(gc_) or {}).get("refused_for") or "[]")
    ok(any(x.get("slug") == "refd" and x.get("shot") == 1 for x in rfd)
       and any(u["slug"] == "refd" and u["how"] == "refused" for u in uses() if u["item"] == gc_),
       f"the review refused a library shot: its row learns it (refused_for + a 'refused' use - stage 3 retires): {rfd}")
    project("join-a", TB, RB, "Great White Shark", channel="Join TV", finished_days=20, review={"misses.json": []},
            entries={"1": yt("joinA000001", "Join A", "Sea Trips", 1, 7, clip("join-a", 1, "join a"))})
    project("join-b", TB, RB, "Great White Shark", channel="Join TV", finished_days=21, review={"misses.json": []},
            entries={"1": yt("joinB000001", "Join B", "Sea Trips", 1, 7, clip("join-b", 1, "join b"))})
    from studio import procprio as PP
    keep_pp = PP.set_low
    PP.set_low = lambda pids, low: 0                            # (never lower this test's own priority)
    try:
        quiet(SL.main, ["ingest", "join-a", "--join"])
    finally:
        PP.set_low = keep_pp
    ok(item_of("join-a", 1) and item_of("join-b", 1), "`ingest <slug> --join` (the join's own process): its video, then every "
                                                       "finished video the library has not seen yet (backfill: join-b)")

    # ================================================================ 17. robustness
    print("17. robustness: an ingest killed half-way, an old project, a studio folder with a non-English name")
    TCR = " ".join(f"Crash clip number {w} shows the dock." for w in ("one", "two", "three", "four", "five", "six"))
    RCR = [(i + 1, f"Crash clip number {w}", f"dock {w}", [f"dock {w}"]) for i, w in enumerate(("one", "two", "three", "four",
                                                                                                "five", "six"))]
    for k in (1, 2):
        project(f"crash-{k}", TCR, RCR, "Docks", channel="Crash TV", finished_days=35, review={"misses.json": []},
                entries={str(i): yt(f"crash{k}{i:05d}", f"Dock {i}", "Dock Cam", 1.0, 7.0, clip(f"crash-{k}", i, f"dock {i}"))
                         for i in range(1, 7)})
    crash = os.path.join(TMP, "crash_worker.py")
    open(crash, "w", encoding="utf-8").write(
        "import os, sys, time\n"
        f"sys.path.insert(0, {ROOT!r})\n"
        f"os.chdir({TMP!r})\n"
        "from studio import smartlib as SL\n"
        f"SL.ROOT, SL.PROJ, SL.LIB = {TMP!r}, {PJ!r}, {LIBD!r}\n"
        "SL._disk_free = lambda p: 500e9\n"
        "SL._embed = lambda path, src=None: [[0.5] * 768, [0.5] * 768]\n"
        "SL._probe = lambda p: (1920, 1080, 6.0, 30.0)\n"
        "SL._cut = lambda p, s: None\n"
        "mode, sig = sys.argv[2], sys.argv[3]\n"
        "def stop():\n"
        "    open(sig, 'w').write(str(os.getpid()))\n"
        "    time.sleep(300)\n"
        "if mode == 'copy':\n"
        "    probe = SL._probe\n"
        "    SL._probe = lambda p: stop() if '_3.' in os.path.basename(p) else probe(p)\n"
        "else:\n"
        "    same = SL._same_item\n"
        "    SL._same_item = lambda c, e, dh: stop() if getattr(SL._TL, 'held', 0) and str(e.get('id')).endswith('3') else same(c, e, dh)\n"
        "SL.ingest(sys.argv[1], say=lambda m: None)\n")
    keep_wait = SL.LOCK_WAIT_S
    for k, mode in ((1, "copy"), (2, "locked")):
        sig = os.path.join(TMP, f"crash_{k}.sig")
        pw = subprocess.Popen([sys.executable, "-B", crash, f"crash-{k}", mode, sig], cwd=TMP, stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        t0 = time.time()
        while not os.path.exists(sig) and pw.poll() is None and time.time() - t0 < 120:
            time.sleep(0.1)
        time.sleep(0.2)
        wpid = open(sig).read().strip() if os.path.exists(sig) else "-"   # (the venv's python.exe on Windows is a launcher: the
        pw.kill()                                                        # worker's own pid is its child's - it names it here)
        pw.wait()
        t0 = time.time()
        while wpid.isdigit() and SL._alive(wpid) and time.time() - t0 < 10:
            time.sleep(0.1)
        tmps = [f for d in ("clips", "images") for f in (os.listdir(os.path.join(LIBD, d)) if os.path.isdir(os.path.join(LIBD, d))
                                                         else []) if f.startswith(f".in_{wpid}_")]
        held = os.path.exists(os.path.join(LIBD, ".lock"))
        ok(os.path.exists(sig) and tmps and (held if mode == "locked" else True),
           f"an ingest killed {'mid-copy' if mode == 'copy' else 'while it holds the library lock'}: it left "
           f"{len(tmps)} half-made copy(ies){' and its lock' if held else ''}")
        SL.LOCK_WAIT_S = 10
        t0 = time.time()
        try:
            r_cr = quiet(SL.ingest, f"crash-{k}")[0] or {}
        except Exception as e_:                                 # noqa: BLE001 - (Busy: the stale lock was never taken over)
            r_cr = {"error": f"{type(e_).__name__}: {e_}"}
        finally:
            SL.LOCK_WAIT_S = keep_wait
        left_ = [f for d in ("clips", "images", "") for f in (os.listdir(os.path.join(LIBD, d)) if os.path.isdir(os.path.join(LIBD, d))
                                                              else []) if f.startswith(".in_") or f == ".lock"]
        rows_k = [r for r in items() if r["project"] == f"crash-{k}"]
        ok(not r_cr.get("error") and len(rows_k) == 6 and len({r["src_id"] for r in rows_k}) == 6 and not left_
           and time.time() - t0 < 8 and all(os.path.isfile(libfile(r)) for r in rows_k),
           f"...the next ingest of that video heals it: 6 rows, none twice, every file there, no half-made copy and no lock left "
           f"({r_cr.get('error') or len(rows_k)}; left {left_}; {time.time() - t0:.1f} s)")
    od = os.path.join(PJ, "old-1")
    for sub_ in ("media", "out", "review"):
        os.makedirs(os.path.join(od, sub_), exist_ok=True)
    jw(os.path.join(od, "plan.json"), {"shots": [{"id": 1, "start": 0.0, "kind": "video"}, {"id": 2, "start": 3.0}]})
    picture(os.path.join(od, "media", "shot_2.jpg"), 77, words="old harbour photo")
    jw(os.path.join(od, "sources.json"), {"1": {"platform": "youtube", "id": "oldProj0001", "title": "Old Clip",
                                                "file": clip("old-1", 1, "old harbour"), "kind": "video"},
                                          "2": {"platform": "wikimedia", "title": "File:Old.jpg",
                                                "url": "https://commons.wikimedia.org/wiki/File:Old.jpg", "file": "media/shot_2.jpg"}})
    jw(os.path.join(od, "review", "misses.json"), [])
    open(os.path.join(od, "out", "old-1.mp4"), "wb").write(b"\0" * 10)
    r_old = check("an old project (no job.json, no words.json, no subject; entries without a window / licence / channel / kind) "
                  "ingests", lambda: quiet(SL.ingest, "old-1")[0])
    ok(r_old and r_old.get("added") == 2 and SL.niche_of("old-1")[0] == NO,
       f"...both shots go in, it names no niche ({(r_old or {}).get('added')}, {SL.niche_of('old-1')})")
    check("...and a shot of it with no words to match is searched without an error",
          lambda: all(c["why"] for c in SL.candidates("old-1", 2)) or True)
    # a studio folder with a non-English name (a member's OneDrive "Documents" in Arabic, an accented letter, a space)
    NA = os.path.join(TMP, "مستندات Café")
    keep_paths = (SL.ROOT, SL.PROJ, SL.LIB, PJ, LIBD)
    PJ, LIBD = os.path.join(NA, "projects"), os.path.join(NA, "library", "smart")
    SL.ROOT, SL.PROJ, SL.LIB = NA, PJ, LIBD
    os.makedirs(PJ)
    os.chdir(NA)
    try:
        for i in range(9):
            filler(f"cafe-f{i}", "Café Crème")
        TNA = "The barista pours a heart into the cup. The end."
        RNA = [(1, "The barista", "Barista pouring latte art", ["barista latte art"]), (2, "The end.", "", [])]
        project("cafe-src", TNA, RNA, "Coffee", channel="Café Crème", finished_days=40, review={"misses.json": []},
                entries={"1": yt("cafeSrc0001", "Latte Art Café", "Café Cam", 10, 16, clip("cafe-src", 1, "barista latte art heart"))})
        r_na = check("ingest under 'مستندات Café'", lambda: quiet(SL.ingest, "cafe-src")[0])
        project("cafe-new", TNA, RNA, "Coffee", channel="Café Crème", status="running", out=False)
        f_na = check("the library round under 'مستندات Café'", lambda: quiet(SL.fetch_round, "cafe-new")[0])
        st_na = check("status under 'مستندات Café'", lambda: quiet(SL.main, ["status"])[1])
        ok(r_na and r_na.get("added") == 1 and f_na == [1] and os.path.isfile(os.path.join(PJ, "cafe-new", "media", "shot_1.mp4"))
           and "Café Crème" in str(st_na),
           f"a studio folder named 'مستندات Café': ingest, the round and status work ({(r_na or {}).get('added')}, {f_na})")
    finally:
        os.chdir(TMP)
        SL.ROOT, SL.PROJ, SL.LIB, PJ, LIBD = keep_paths
    # ================================================================ 18. the release switch (3.0) - OPEN since the unlock (2026-11-17)
    print("18. the release switch: OPEN for every member since the unlock (2026-11-17) - a future lock still shuts the round, the tier "
          "and fill (one 'coming soon' line); the kill switch stops reuse and growing; What's new, the page and the docs say it")
    from studio import review as RV, detach as DT
    for k_ in ("YTA_SMARTLIB_UNLOCK", "YTA_SMARTLIB_GROW", "YTA_SMARTLIB_NEED", "YTA_NO_SMARTLIB"):
        os.environ.pop(k_, None)                                # (the shipped switches alone: no tester's switch anywhere)
    ok(SL.UNLOCKED is True and SL.unlocked() and SL.GROW is True and SL.growing(),
       "UNLOCKED and GROW are True: reusing earlier clips and the growing library are on for every member with no tester's switch "
       "(the unlock, 2026-11-17 - a future lock turns this check around)")
    project("sw-1", TG, RG, "Great White Shark", channel="Ocean Facts", status="running", out=False)
    ok(SL.lock_status("sw-1")["unlocked"] and SL.reuse_ok("sw-1") == (True, ""),
       "sw-1's niche is unlocked (10 Ocean Facts videos): reuse_ok says yes with no tester's switch")

    class _Cx:
        pass
    cxs = _Cx()
    cxs.slug, cxs.root, cxs.plan = "sw-1", os.path.join("projects", "sw-1"), jr(os.path.join(PJ, "sw-1", "plan.json"))
    keep_u = SL.UNLOCKED
    SL.UNLOCKED = False                                         # (a FUTURE LOCK: what said "coming soon" while locked still works)
    try:
        ok(not SL.unlocked(), "a future lock (UNLOCKED False) shuts reusing earlier clips again")
        fz, oz = quiet(SL.fetch_round, "sw-1")
        ok(fz == [] and oz.count("coming soon") == 1 and not jr(os.path.join(PJ, "sw-1", "sources.json")),
           f"...no round, the 'coming soon' line once: {oz.strip()[:100]}")
        rec9 = []

        class _LineLock:                                        # (netproxy.say's line lock, counted)
            def __enter__(self):
                rec9.append(1)
                return self

            def __exit__(self, *a):
                return False
        keep_pl9 = netproxy._PLOCK
        netproxy._PLOCK = _LineLock()
        try:
            tz, otz = quiet(SL.tier, cxs)
        finally:
            netproxy._PLOCK = keep_pl9
        ok(tz is None and "coming soon" in otz, "...no redo tier")
        ok(bool(rec9), "...its line goes out whole through netproxy.say's line lock: the tier is made in a fetch lane's thread, "
                       "where a bare print mixed with another lane's line (the 11-16 review, finding 9)")
        fl = SL.Fill("sw-1", os.path.join("projects", "sw-1"), cxs.plan, {})
        ok(not fl.ok and fl.pick(cxs.plan["shots"][0], 4.0) is None, "...no fill")
        st_s = quiet(SL.main, ["status"])[1]
        ok("coming soon" in st_s and "items" in st_s, "...status works (and says coming soon)")
        ok(any(not c["why"] for c in SL.candidates("sw-1", 1)), "...search works")
        ok(isinstance(quiet(SL.trim)[0], dict), "...trim works")
        os.environ["YTA_SMARTLIB_UNLOCK"] = "1"
        ok(SL.unlocked() and SL.reuse_ok("sw-1") == (True, ""), "...and a tester's YTA_SMARTLIB_UNLOCK=1 opens a future lock again")
    finally:
        os.environ.pop("YTA_SMARTLIB_UNLOCK", None)
        SL.UNLOCKED = keep_u
    # the kill switch (the environment) still works since the unlock - and now it has the reuse to stop too, not only the growing
    os.environ["YTA_NO_SMARTLIB"] = "1"
    try:
        rk, wk = SL.reuse_ok("sw-1")
        fk, ofk = quiet(SL.fetch_round, "sw-1")
        tk, otk = quiet(SL.tier, cxs)
        flk = SL.Fill("sw-1", os.path.join("projects", "sw-1"), cxs.plan, {})
        stk = quiet(SL.main, ["status", "sw-1"])[1]
        spawned.clear()
        hk = SL.after_join("hook-a", os.path.join(PJ, "hook-a"))
        ok(not rk and "YTA_NO_SMARTLIB=1" in wk and fk == [] and ofk.count("YTA_NO_SMARTLIB=1") == 1 and "coming soon" not in ofk
           and not jr(os.path.join(PJ, "sw-1", "sources.json")) and tk is None and not flk.ok and not SL.growing() and hk is False
           and not spawned and "off on this PC" in stk,
           f"the kill switch YTA_NO_SMARTLIB=1 still works on the unlocked module: no round (its own line once), no redo tier, no "
           f"fill - and no growing, no join's ingest; status says so ({ofk.strip()[:90]})")
    finally:
        os.environ.pop("YTA_NO_SMARTLIB", None)
    f18, o18 = quiet(SL.fetch_round, "sw-1")
    ok(f18 and "your library:" in o18 and "coming soon" not in o18,
       f"shipped open: the round fills with no tester's switch ({f18})")
    ok(not SL.lock_status("cat-new")["unlocked"] and quiet(SL.fetch_round, "cat-new")[0] == [],
       "...and the niche lock still applies (a video of no niche: nothing)")
    os.environ["YTA_SMARTLIB_NEED"] = "2"
    try:
        project("need-1", TG, RG, "Great White Shark", channel="Two TV", status="running", out=False)
        filler("need-f0", "Two TV")
        filler("need-f1", "Two TV")
        a1 = SL.lock_status("need-1")
        ok(SL.need() == 10 and a1["need"] == 10 and not a1["unlocked"] and a1["line"] == "2/10 videos in this niche",
           f"YTA_SMARTLIB_NEED=2 is IGNORED since the unlock: Papa Tahibou TALL's 10 can never be lowered by an env var ('{a1['line']}')")
        SL.UNLOCKED = False                                     # (a future lock: stage 6's tester's rule counts again)
        try:
            a2 = SL.lock_status("need-1")
            ok(SL.need() == 2 and a2["unlocked"] and a2["line"] == "2/2 videos in this niche",
               f"...honoured only while UNLOCKED is False (a future lock's tester): '{a2['line']}' -> unlocked at 2")
        finally:
            SL.UNLOCKED = keep_u
    finally:
        os.environ.pop("YTA_SMARTLIB_NEED", None)
    keep_g = SL.GROW
    try:
        spawned.clear()
        ok(SL.GROW is True and SL.growing() and SL.after_join("hook-a", os.path.join(PJ, "hook-a")) is True and spawned,
           "GROW ships True since the unlock: a member's join starts the ingest with no tester's switch (its disk cap, trim and the "
           "free-disk floor: section 27)")
        SL.GROW, SL.UNLOCKED = False, False                     # (a future lock of both switches)
        ok(not SL.growing(), "...a future lock of GROW + UNLOCKED: the library does not grow")
        os.environ["YTA_SMARTLIB_GROW"] = "1"
        ok(SL.growing(), "...then a tester's YTA_SMARTLIB_GROW=1 grows it (stage 6's run 0)")
    finally:
        os.environ.pop("YTA_SMARTLIB_GROW", None)
        SL.GROW, SL.UNLOCKED = keep_g, keep_u
    # the unlock's What's new entry: NEW, right under the V5 release (2026-11-17 the owner: V5 back on top for the V5 post - the
    # major release on top), above the V5.1 entries and every Fix, one copy, plain words
    wn18 = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    ids18 = [e.get("id") for e in wn18]
    top18 = next((e for e in wn18 if e.get("id") == "2026-11-17-smart-finder"), {})
    tx18 = json.dumps(top18, ensure_ascii=False)
    i18 = ids18.index("2026-11-17-smart-finder") if "2026-11-17-smart-finder" in ids18 else -1
    above18 = wn18[1:i18] if i18 > 0 else []           # (2026-11-20: newer features - Post on YouTube, the Autopilot loop - go under V5
    ok(top18.get("id") == "2026-11-17-smart-finder" and top18.get("date") == "2026-11-17" and "2026-11-16-v5" in ids18   # too: only
       and ids18.index("2026-11-16-v5") == 0 and i18 >= 1                                                              # NEWER ones
       and all(str(e.get("date") or "") > "2026-11-17" and not str(e.get("title", "")).startswith(("Fix:", "Fixes:"))   # above it)
               for e in above18)
       and not str(top18.get("title", "")).startswith(("Fix:", "Fixes:", "V5"))
       and "Smart finder" in top18.get("title", "") and len(top18.get("items") or []) >= 5 and top18.get("try")
       and len(set(ids18)) == len(ids18),
       f"What's new: the unlock is a NEW entry under V5 (V5 on top), only newer features above it - above the V5.1 entries - with its "
       f"items and a try line {ids18[:i18 + 1]}")
    miss18 = [w for w in ("your own library on this PC", "10 videos in the same niche", "no search and no download",
                          "YouTube blocks you less often", "30 days", "20 GB", "HOME -> Smart finder", "Reuse my earlier clips",
                          "Your niche") if w not in tx18]
    ok(not miss18 and "never shared" not in tx18, f"...in plain words what a member needs: their own library on this PC (no 'never shared': the community library, 2026-11-27), 10 videos in "
                   f"one niche, no search / download (faster, fewer YouTube blocks), not again in the channel for 30 days, the disk "
                   f"cap, HOME -> Smart finder (reuse off there), the niche on the request form first {miss18}")
    ok(not any(x in tx18 for x in (".py", "studio.", "/api/", "python -m", "YTA_", "--", "coming soon", "UNLOCK")),
       "...no file, command or switch names - and nothing 'coming soon'")
    ok(not hasattr(SL, "UNLOCK_NOTES"), "...one copy only: studio/smartlib.py keeps no UNLOCK_NOTES any more")
    # the page: the live state is the server's (GET /api/smartlib unlocked, the form's lock line released); the chip starts hidden
    import flask
    from app import smartlib_api as SAPI18
    fa18 = flask.Flask("sf_test18")
    fa18.register_blueprint(SAPI18.bp)
    tc18 = fa18.test_client()
    g18 = tc18.get("/api/smartlib").get_json() or {}
    l18 = tc18.get("/api/smartlib/lock?channel=Ocean%20Facts").get_json() or {}
    ok(g18.get("unlocked") is True and g18.get("growing") is True and l18.get("released") is True and l18.get("unlocked") is True,
       f"the page's live state: GET /api/smartlib says unlocked + growing, the request form's line is released ({l18})")
    idx18 = open(os.path.join(ROOT, "app", "static", "index.html"), encoding="utf-8").read()
    sfj18 = open(os.path.join(ROOT, "app", "static", "smartfinder.js"), encoding="utf-8").read()
    chip18 = re.search(r'<span class="sfsoon" id="sfSoon"[^>]*>', idx18)
    ok(chip18 and " hidden" in chip18.group(0) and '$("#sfSoon").hidden = !!d.unlocked;' in sfj18
       and 'root.classList.toggle("off", !d.unlocked);' in sfj18 and 'const soon = j.released ? "" : " " + th("sf.line_soon");' in sfj18,
       "...the HOME card's 'coming soon' chip starts hidden (a slow or failed answer never shows it); the server's unlocked / released "
       "decide the greyed card, the chip and the form's 'coming soon' - only a future lock shows them")
    from tools._docs import docs_text as _dt18
    mv18 = open(os.path.join(ROOT, ".claude", "skills", "make-video", "SKILL.md"), encoding="utf-8").read()
    sf18 = mv18[mv18.find("**Smart finder** (studio/smartlib.py"):][:1500]
    dl18 = [ln_[:80] for ln_ in (_dt18() + "\n" + open(os.path.join(ROOT, "AGENTS.md"), encoding="utf-8").read()).splitlines()
            if re.search(r"smart finder|smartlib", ln_, re.I) and re.search(r"coming soon|once unlocked", ln_, re.I)]
    ok(sf18 and "on for every member since 2026-11-17" in sf18 and "coming soon" not in mv18.lower() and "YTA_SMARTLIB_NEED" not in mv18
       and not dl18,
       f"the docs: the make-video skill says Smart finder is on for every member since 2026-11-17 (no 'coming soon', never the "
       f"tester's NEED switch) and no CLAUDE.md / skill / AGENTS.md line calls it 'coming soon' or 'once unlocked' {dl18}")

    # ================================================================ 19. the rebase onto main: its 3 fixes, Team mode, F1
    print("19. the rebase: the line ALONE for text screens (LineWords), a stock-site title, ffprobe's bytes, the detached end, the "
          "team's YouTube turn, F1's verified mark")

    def fake_slide_lw(path, line_text=""):
        """gate.slide_reason's text-screen rule: a gate.LineWords reads its .said (the line alone) - a plain string all of itself"""
        CALLS.append(("slide", path, line_text, None))
        said = getattr(line_text, "said", None)
        return None if G.DOC_WORDS.search(said if said is not None else (line_text or "")) else _flags(path).get("slide")
    keep_sl = G.slide_reason
    G.slide_reason = fake_slide_lw
    try:
        for i in range(9):
            filler(f"news-f{i}", "Paper TV")
        TNS = "The front page of the newspaper showed the printer at night. The press room hums all day."
        RNS = [(1, "The front page", "Newspaper front page in the printer at night", ["newspaper printer night"]),
               (2, "The press room", "Press room humming", ["press room hum"])]
        project("news-src", TNS, RNS, "Newspaper History", channel="Paper TV", finished_days=40, review={"misses.json": []},
                entries={"1": yt("newsPage001", "Night Shift at the Printer", "Print Cam", 10, 16,
                                 clip("news-src", 1, "newspaper front page printer night", slide="text-only screen (1 of 3 frames)")),
                         "2": yt("newsPress02", "Press Room Hum | Videohive", "Clip Store", 10, 16,
                                 clip("news-src", 2, "press room hum machines"))})
        quiet(SL.ingest, "news-src")
        np1, np2 = (item_of("news-src", 1) or {}).get("id"), (item_of("news-src", 2) or {}).get("id")
        TNN = "The printer worked through the night. The press room hums again."
        RNN = [(1, "The printer worked", "Printer at night", ["printer night"]), (2, "The press room", "Press room", ["press room hum"])]
        project("news-new", TNN, RNN, "Newspaper History", channel="Paper TV", status="running", out=False)
        fn_, on_ = quiet(SL.fetch_round, "news-new")
        regn = jr(os.path.join(PJ, "news-new", "sources.json"))
        lo = lambda rid: next((l for l in on_.splitlines() if f"library #{rid} left out" in l), "")
        ok(np1 and (regn.get("1") or {}).get("lib") != np1 and "text-only" in lo(np1),
           f"a text-screen row kept for a line ABOUT a newspaper never fills a plain line of a video whose SUBJECT says newspaper "
           f"(gate.LineWords: the line alone): {lo(np1)[:90]}")
        line_old = " ".join(["Newspaper History", "The printer worked through the night.", "Printer at night"])
        ok(fake_slide_lw(libfile(item(np1)), line_old) is None,
           "...proof: the plain string the branch passed (subject + line) let the same row through (the subject's 'newspaper')")
        ok(np2 and (regn.get("2") or {}).get("lib") != np2 and "stock" in lo(np2).lower(),
           f"a '... | Videohive' upload is refused by title_reason's stock-site rule: {lo(np2)[:90]}")
    finally:
        G.slide_reason = keep_sl
    import subprocess as _subp
    keep_run = _subp.run

    class _R:
        stdout = json.dumps({"streams": [{"width": 640, "height": 360, "r_frame_rate": "30/1"}], "format": {"duration": "4.5"}})
        returncode = 0

    def strict_run(args, **kw):
        if kw.get("text") and kw.get("errors") != "replace":
            raise UnicodeDecodeError("charmap", b"\x81", 0, 1, "character maps to <undefined>")
        return _R()
    _subp.run = strict_run
    try:
        pr_ = REAL["probe"](os.path.join(PJ, "news-src", "media", "shot_1.mp4"))
    finally:
        _subp.run = keep_run
    ok(pr_ == (640, 360, 4.5, 30.0), f"_probe reads ffprobe's output with errors='replace' (a cp1252 byte of a non-English path never "
                                     f"loses the clip's size): {pr_}")
    got_sp = {}
    keep_spawn = DT.spawn
    DT.spawn = lambda args, log, env=None, cwd=None: got_sp.update(args=list(args), env=env, cwd=cwd)
    try:
        REAL["spawn"]([sys.executable, "-m", "studio.smartlib", "ingest", "x", "--join"], os.path.join(TMP, "x.log"))
    finally:
        DT.spawn = keep_spawn
    ev_ = got_sp.get("env") or {}
    ok(ev_.get(DT.MARK) == "studio.smartlib" and ev_.get("PYTHONIOENCODING") == "utf-8" and ev_.get("PYTHONUNBUFFERED") == "1",
       f"the join's ingest is spawned with studio.smartlib's detach marker (F3) + PYTHONIOENCODING / PYTHONUNBUFFERED (2b.4): "
       f"{ev_.get(DT.MARK)}")
    import runpy
    ended, keep_he, keep_argv, keep_cwd = [], DT.hard_exit, sys.argv, os.getcwd()
    DT.hard_exit = lambda code=0, files=(): ended.append(code)
    os.environ[DT.MARK] = "studio.smartlib"
    try:
        sys.argv = ["smartlib", "--help"]
        try:
            quiet(runpy.run_module, "studio.smartlib", run_name="__main__", alter_sys=True)
        except SystemExit as e_:
            ended.append(("SystemExit", e_.code))
    finally:
        DT.hard_exit, sys.argv = keep_he, keep_argv
        os.environ.pop(DT.MARK, None)
        os.chdir(keep_cwd)
    ok(ended == [0], f"python -m studio.smartlib under its marker ends through detach.hard_exit with its own code (F3: never a "
                     f"torch DLL's hang at exit): {ended}")
    # Team mode: the round runs INSIDE the team's YouTube turn and makes no YouTube request
    from studio import teamflag as TFL, ytlock as YL
    seq = []
    keep_t, keep_fr2, keep_ys, keep_yd, keep_dl = TFL.yt_turn, SL.fetch_round, F._yt_search, F.yt_download, YL.downloading

    @contextlib.contextmanager
    def turn(slug, what, keep=None):
        seq.append("turn-in")
        try:
            yield
        finally:
            seq.append("turn-out")

    def fr2(*a, **k):
        seq.append("round-in")
        try:
            return keep_fr2(*a, **k)
        finally:
            seq.append("round-out")
    TFL.yt_turn, SL.fetch_round = turn, fr2
    F._yt_search = lambda *a, **k: seq.append("search") or keep_ys(*a, **k)
    F.yt_download = lambda *a, **k: seq.append("download") or keep_yd(*a, **k)
    YL.downloading = lambda *a, **k: seq.append("ytlock") or keep_dl(*a, **k)
    project("tm-1", TG, RG, "Great White Shark", channel="Ocean Facts", status="running", out=False)
    SL.set_setting("reuse_days", 0)
    try:
        quiet(F.fetch, "tm-1")
    except BaseException as e_:                                 # noqa: BLE001
        seq.append(f"error {e_!r}")
    finally:
        TFL.yt_turn, SL.fetch_round, F._yt_search, F.yt_download, YL.downloading = keep_t, keep_fr2, keep_ys, keep_yd, keep_dl
        SL.set_setting("reuse_days", 30)
    i0 = seq.index("round-in") if "round-in" in seq else -1
    i1 = seq.index("round-out") if "round-out" in seq else -1
    ok(0 <= seq.index("turn-in") < i0 < i1 and not {"search", "download", "ytlock"} & set(seq[i0:i1])
       and any(x in seq[i1:] for x in ("search", "download")),
       f"inside main's fetch() the round runs after the team's YouTube turn began, with no search / download / ytlock.downloading "
       f"during it (the fetch's own searches come after): {seq[:6]}")
    os.makedirs(os.path.join(PJ, "f1-src"), exist_ok=True)
    fd_ = F._Found.load(os.path.join(PJ, "f1-src", "searches.json"), "Whales")
    fd_.put(("whale breach", True), [{"id": "f1Verified1", "title": "Whale Breach", "channel": "Ocean Docs", "uploader": None,
                                      "channel_id": "UCf1", "uploader_id": "@oceandocs", "channel_is_verified": True}])
    fd_.save()
    ok("f1Verified1" in SL._verified(os.path.join(PJ, "f1-src")),
       "F1: a hit's verified mark (with F1's channel_id / uploader_id) goes through searches.json to the row's evidence")

    # ================================================================ 20. 2b: the critic's corrections to stages 1-2
    print("20. 2b: a 'lib' of another library, refusals nobody made, model numbers, the ingest's own output, no re-embedding in the "
          "round, silence on GTA 6 / commentary, every voice-over language since x F2")
    set_need(1)                                                  # (from here on one finished video unlocks a niche: the tests' own)
    uid = SL.lib_uid()
    ok(re.fullmatch(r"[0-9a-f]{16}", uid or "") and SL.lib_uid() == uid, f"the library has its own id (meta lib_uid): {uid}")
    u_gw = len([u for u in uses() if u["item"] == gw])
    project("idx-other", "A humpback whale breaches in the bay.", [(1, "A humpback", "Humpback whale breaching",
                                                                    ["humpback whale breaching"])], "Whales", channel="Whale TV",
            finished_days=30, review={"misses.json": []},
            entries={"1": yt("humpBrch001", "Humpback Breach", "Sea Cam", 5, 11, clip("idx-other", 1, "humpback whale breaching"),
                             lib=gw, lib_uid="0123456789abcdef", query="library")})
    quiet(SL.ingest, "idx-other")
    ok(len([u for u in uses() if u["item"] == gw]) == u_gw and item_of("idx-other", 1),
       "a 'lib' id from ANOTHER library never gives its use to this library's row of that id: the clip is matched as any kept shot")
    project("idx-a", "A grey seal naps on the pier.", [(1, "A grey seal", "Grey seal napping", ["grey seal napping"])], "Seals",
            channel="Pier TV", finished_days=30, review={"misses.json": []},
            entries={"1": yt("greySeal001", "Grey Seal Naps", "Pier Cam", 5, 11, clip("idx-a", 1, "grey seal napping pier"))})
    quiet(SL.ingest, "idx-a")
    ra = item_of("idx-a", 1) or {}
    os.remove(libfile(ra))
    project("idx-b", "A red kite circles the field.", [(1, "A red kite", "Red kite circling", ["red kite circling"])], "Birds",
            channel="Field TV", finished_days=29, review={"misses.json": []},
            entries={"1": yt("redKite0001", "Red Kite Circling", "Field Cam", 5, 11, clip("idx-b", 1, "red kite circling field"),
                             lib=ra.get("id"), lib_uid=uid, query="library")})
    quiet(SL.ingest, "idx-b")
    ra2 = item(ra.get("id")) or {}
    ok(ra2.get("title") == "Grey Seal Naps" and not os.path.isfile(libfile(ra2)) and item_of("idx-b", 1)
       and item_of("idx-b", 1)["id"] != ra.get("id"),
       "the same library's id on ANOTHER item (a deleted-and-new library: ids start at 1 again) never 'restores' that row with this "
       "clip - its own row is made")
    # refusals: only a look that SAW the library clip
    project("rf-src", "A tern dives into the waves. A gull steals a fish.", [(1, "A tern", "Tern diving", ["tern diving waves"]),
                                                                             (2, "A gull", "Gull stealing a fish", ["gull stealing fish"])],
            "Sea Birds", channel="Bird TV", finished_days=40, review={"misses.json": []},
            entries={"1": yt("ternDive001", "Tern Dives", "Bird Cam", 5, 11, clip("rf-src", 1, "tern diving waves")),
                     "2": yt("gullFish002", "Gull Steals Fish", "Bird Cam", 5, 11, clip("rf-src", 2, "gull stealing fish"))})
    quiet(SL.ingest, "rf-src")
    rt1, rt2 = (item_of("rf-src", 1) or {}).get("id"), (item_of("rf-src", 2) or {}).get("id")

    def lib_ent(slug, sid, rid, words):
        r = item(rid) or {}
        e = json.loads(r.get("entry") or "{}")
        e.update(kind="video", query="library", match=0.7, lib=rid, lib_uid=uid, lib_from="rf-src", file=clip(slug, sid, words))
        return e
    T2 = "A tern dives into the waves. A gull steals a fish. A tern dives again. A gull steals again."
    R2 = [(1, "A tern dives into", "Tern diving", ["tern diving waves"]), (2, "A gull steals a", "Gull stealing a fish", ["gull fish"]),
          (3, "A tern dives again.", "Tern diving", ["tern diving waves"]), (4, "A gull steals again.", "Gull stealing", ["gull fish"])]
    e1, e2 = lib_ent("rf-a", 1, rt1, "tern diving waves"), lib_ent("rf-a", 2, rt2, "gull stealing fish")
    e3, e4 = lib_ent("rf-a", 3, rt1, "tern diving waves"), lib_ent("rf-a", 4, rt2, "gull stealing fish")
    cur = lambda e: [e.get("platform"), e.get("id"), e.get("from"), e.get("to"), e.get("file"), None]
    t_split = time.time() - 600
    project("rf-a", T2, R2, "Sea Birds", channel="Bird TV", finished_days=20, entries={"1": e1, "2": e2, "3": e3, "4": e4},
            review={"misses.json": [{"id": 1, "ok": False, "severity": "soft", "problem": "a tern, not this dive",
                                     "seen": ["youtube", "oldTern0001", 1.0, 7.0, "media/shot_1.mp4", None]},
                                    {"id": 2, "ok": False, "severity": "hard", "problem": "no fish", "seen": cur(e2)}],
                    "near.json": {"at": time.time(), "ids": [3]}})
    jw(os.path.join(PJ, "rf-a", "review", "split.json"), {"ids": [4], "at": t_split})
    open(os.path.join(PJ, "rf-a", "review", "b1.prompt.md"), "w").write("x")
    jw(os.path.join(PJ, "rf-a", "review", "b1.json"), {"4": {}})
    os.utime(os.path.join(PJ, "rf-a", "review", "misses.json"), (t_split + 5, t_split + 5))
    quiet(SL.ingest, "rf-a")
    rf_of = lambda rid: [x for x in json.loads((item(rid) or {}).get("refused_for") or "[]") if x.get("slug") == "rf-a"]
    ok(not any(x["shot"] == 1 for x in rf_of(rt1)) and {1, 3, 4} <= set(SL.kept_shots("rf-a")[1]),
       "a library row placed AFTER the look (misses.json 'seen' = the shot's OLD clip) gets no refusal nobody made - the branch's "
       "loop refused every shot kept_shots refuses (1, 3, 4 among them)")
    ok(any(x["shot"] == 2 and not x.get("near") for x in rf_of(rt2)), "...one the look SAW (its 'seen' = the library clip) does")
    ok(any(x["shot"] == 3 and x.get("near") for x in rf_of(rt1)) and not (item(rt1) or {}).get("retired"),
       "a Faster near miss is stored as 'near' and never retires the row")
    ok(not any(x["shot"] == 4 for x in rf_of(rt2)), "a NOT DONE batch (no look judged it) stores nothing")
    # model numbers (2b.3): a Sunseeker 68 is no Sunseeker 76, a Learjet 45 no Learjet 60
    TSS = "The Sunseeker cruises past the harbour wall at dawn."
    RSS = [(1, "The Sunseeker", "Sunseeker cruising past the harbour", ["Sunseeker cruising harbour"])]
    project("ss-68", TSS, RSS, "Sunseeker 68", channel="Boat TV", finished_days=40, review={"misses.json": []},
            entries={"1": yt("ss68cruise1", "Sunseeker 68 Sport Yacht Cruising", "Yacht Cam", 5, 11,
                             clip("ss-68", 1, "sunseeker cruising harbour yacht"))})
    project("ss-76a", TSS, RSS, "Sunseeker 76", channel="Boat TV", finished_days=40, review={"misses.json": []},
            entries={"1": yt("ss76cruise1", "Sunseeker 76 Yacht Cruising", "Yacht Cam", 5, 11,
                             clip("ss-76a", 1, "sunseeker cruising harbour yacht"))})
    quiet(SL.backfill)
    r68, r76 = (item_of("ss-68", 1) or {}).get("id"), (item_of("ss-76a", 1) or {}).get("id")
    project("ss-76new", TSS, RSS, "Sunseeker 76", channel="Boat TV", status="running", out=False)
    w68 = refused("ss-76new", 1, r68)
    ok(r68 and w68 and "another model" in w68, f"a Sunseeker 68 row never fills a line of a Sunseeker 76 video: {w68}")
    ok(r76 in [a[0] for a in accepted("ss-76new", 1)], "...the Sunseeker 76 row from another Sunseeker 76 video does")
    keep_mw = SL._model_why
    SL._model_why = lambda *a, **k: None
    try:
        ok(r68 in [a[0] for a in accepted("ss-76new", 1)],
           "...proof: without the model rule the Sunseeker 68 row passed every other check (the subject word 'sunseeker' alone)")
    finally:
        SL._model_why = keep_mw
    TLJ = "Years before, the Learjet 45 crashed near the runway."
    RLJ = [(1, "Years before,", "Learjet crash near a runway", ["Learjet crash runway"])]
    RLJ0 = [(1, "The Learjet", "Learjet crash near a runway", ["Learjet crash runway"])]
    project("lj-60", "The Learjet 60 crashed near the runway.", RLJ0, "Learjet 60", channel="Air TV", finished_days=40,
            review={"misses.json": []}, entries={"1": yt("lj60crash01", "Learjet 60 Crash Site", "Air Cam", 5, 11,
                                                        clip("lj-60", 1, "learjet crash runway wreck"))})
    project("lj-45", "The Learjet 45 crashed near the runway.", RLJ0, "Learjet 45", channel="Air TV", finished_days=40,
            review={"misses.json": []}, entries={"1": yt("lj45crash01", "Learjet 45 Crash Site", "Air Cam", 5, 11,
                                                        clip("lj-45", 1, "learjet crash runway wreck"))})
    quiet(SL.backfill)
    l60, l45 = (item_of("lj-60", 1) or {}).get("id"), (item_of("lj-45", 1) or {}).get("id")
    project("lj-new", TLJ, RLJ, "Learjet 60", channel="Air TV", status="running", out=False)
    wl = refused("lj-new", 1, l60)
    ok(wl and "45" in wl and l45 in [a[0] for a in accepted("lj-new", 1)],
       f"a line that SAYS 'the Learjet 45' (in a Learjet 60 video) takes the Learjet 45 row, never the 60: {wl}")
    # the ingest's own output (2b.4): a cp1252 stdout and an Arabic / Café error text
    project("out-ar", "A heron waits by the river.", [(1, "A heron", "Heron waiting", ["heron waiting river"]),
                                                      (2, "A heron", "Heron", ["heron"])], "Herons", channel="River TV",
            finished_days=30, review={"misses.json": []},
            entries={"1": yt("heronWait01", "Heron Waits", "River Cam", 5, 11, clip("out-ar", 1, "heron waiting river")),
                     "2": yt("heronFail02", "Heron", "River Cam", 5, 11, clip("out-ar", 2, "heron"))})
    keep_prep, keep_out = SL._prepare, sys.stdout

    def bad_prep(e, src, kind, tmp, embed):
        if "_2." in os.path.basename(src):
            raise RuntimeError("could not cut 'مستندات Café/shot_2.mp4'")
        return keep_prep(e, src, kind, tmp, embed)
    from studio import progress as PRG2
    SL._prepare = bad_prep
    res_ar = {}
    try:
        for mode in ("raw", "live"):
            buf = io.BytesIO()
            sys.stdout = io.TextIOWrapper(buf, encoding="cp1252", errors="strict")
            if mode == "live":
                PRG2.live_output()
            try:
                SL.ingest("out-ar")
                res_ar[mode] = "ok"
            except UnicodeEncodeError:
                res_ar[mode] = "UnicodeEncodeError"
            finally:
                sys.stdout.flush()
                sys.stdout.detach()
                sys.stdout = keep_out
            if mode == "raw":
                with contextlib.closing(SL._db()) as c_:
                    c_.execute("DELETE FROM projects WHERE slug='out-ar'")
                    c_.commit()
    finally:
        SL._prepare, sys.stdout = keep_prep, keep_out
    ok(res_ar.get("raw") == "UnicodeEncodeError" and res_ar.get("live") == "ok",
       f"a cp1252 stdout + an Arabic / 'Café' error text: without progress.live_output() the ingest died on its own log line, with it "
       f"(smartlib's __main__ now) it ends: {res_ar}")
    # no re-embedding inside the round (2b.5)
    project("emb-new", TD, RD, "Great White Shark", channel="Emb TV", status="running", out=False)
    filler("emb-f0", "Emb TV")
    keep_v = G._GATE_V
    G._GATE_V = keep_v + 7
    try:
        fe_, oe_ = quiet(SL.fetch_round, "emb-new")
        ok(fe_ == [] and "wait for their picture check" in oe_,
           f"after a _GATE_V change the round re-embeds nothing (inside the fetch's locks): '{oe_.strip()[:100]}'")
        ne_ = quiet(SL.embed_pass)[0]
        ok(ne_ > 0, f"...the background pass (ingest --join's last step / `embed`) embeds them: {ne_} rows")
        fe2, _ = quiet(SL.fetch_round, "emb-new")
        ok(fe2, f"...then the round uses them ({fe2})")
    finally:
        G._GATE_V = keep_v
        quiet(SL.embed_pass)
    # silence on GTA 6 / commentary; every voice-over language since 'x F2' (2026-11-17 - section 36 reads such lines in English)
    for s_ in ("gta-x", "anime-x", "gta-lines"):
        f_, o_ = quiet(SL.fetch_round, s_)
        ok(f_ == [] and not o_.strip(), f"{s_}: no library line at all (2b.6 - the GTA 6 launch week's fetches say nothing of it)")
    project("fr-new", TD, RD, "Great White Shark", channel="Fr TV", status="running", out=False)
    filler("fr-f0", "Fr TV")
    wfr = jr(os.path.join(PJ, "fr-new", "words.json"))
    wfr["language"] = "fr"
    jw(os.path.join(PJ, "fr-new", "words.json"), wfr)
    ffr, ofr = quiet(SL.fetch_round, "fr-new")
    cxf = _Cx()
    cxf.slug, cxf.root, cxf.plan = "fr-new", os.path.join("projects", "fr-new"), jr(os.path.join(PJ, "fr-new", "plan.json"))
    cxf.reg, cxf.lang = {}, "fr"                                  # (fetch._setup's own: its sources.json, the video's language)
    tfr = quiet(SL.tier, cxf)[0]
    ok(ffr and "English voice-overs only" not in ofr and tfr is not None and tfr.rd.en is not None
       and SL.Fill("fr-new", os.path.join("projects", "fr-new"), cxf.plan, {}).ok,
       f"a French voice-over reuses since 'x F2' - the round, the redo tier, fill (its lines read in English - section 36; it "
       f"reused nothing before: 'English voice-overs only for now') ({ffr})")
    from studio import vlang as VL
    TNL = ("het grote dier zwemt rustig door blauw water jaagt op zeehonden bij rotsen van het eiland terwijl duikers vanuit hun "
           "kooi toekijken")
    project("nl-new", TD, RD, "Great White Shark", channel="Nl TV", status="running", out=False)
    filler("nl-f0", "Nl TV")
    jw(os.path.join(PJ, "nl-new", "words.json"), {"duration": 12.0, "words": W(TNL)})   # (no "language": vlang reads the words)
    fnl, onl = quiet(SL.fetch_round, "nl-new")
    ok(VL.video_lang(os.path.join(PJ, "nl-new")) == "" and G.foreign(VL.video_lang(os.path.join(PJ, "nl-new"))) and fnl
       and "English voice-overs only" not in onl and SL._en_view(SL._cx(os.path.join(PJ, "nl-new"), jr(os.path.join(PJ, "nl-new",
                                                                                                                   "plan.json")),
                                                                         "nl-new", en=True)) is not None,
       f"a Dutch voice-over (a language vlang has no words for: video_lang '' - never English, the 11-16 review's finding 2) is "
       f"read in English the same way: it reuses too ({fnl})")

    # ================================================================ 21. 3.1 the batched score
    print("21. 3.1: one product a shot - the same number as gate.score_emb, 500 rows (2 frames and 1), within 1e-4")

    def gate_500():
        import torch

        class Proc:
            def __call__(self, text=None, padding=None, return_tensors=None, **k):
                return {"input_ids": torch.tensor([[zlib.crc32(t.encode()) % 100003] for t in text])}

        class Model:
            logit_scale, logit_bias = torch.tensor(math.log(10.0)), torch.tensor(-4.0)

            def get_text_features(self, input_ids=None, **k):
                return torch.stack([torch.randn(768, generator=torch.Generator().manual_seed(int(i))) for i in input_ids[:, 0].tolist()])
        keep = (G._load, dict(G._TXT))
        G._load = lambda: {"m": Model(), "p": Proc(), "dev": "cpu"}
        G._TXT.clear()
        try:
            g = torch.Generator().manual_seed(11)
            embs = [torch.nn.functional.normalize(torch.randn(1 if k % 7 == 0 else 2, 768, generator=g), dim=-1) for k in range(500)]
            blobs = [array.array("f", e.flatten().tolist()).tobytes() for e in embs] + [b"", b"\0" * 10]
            texts = ["a great white shark breaching", "a seal colony"]
            t0 = time.time()
            mine = SL._score_rows_gate(blobs, texts)
            took = time.time() - t0
            theirs = [REAL["score_emb"](e, texts) for e in embs]   # (the real one: section 7 faked it)
            return (mine is not None and len(mine) == 502 and all(abs(a - b) <= 1e-4 for a, b in zip(mine, theirs))
                    and mine[500] == 0.0 and mine[501] == 0.0 and took < 5), took
        finally:
            G._load = keep[0]
            G._TXT.clear()
            G._TXT.update(keep[1])
    g5 = check("500 stored embeddings (1 and 2 frames) x 2 wordings in one product: gate.score_emb's number within 1e-4; a blob with "
               "no whole frame scores 0.0", lambda: gate_500()[0])

    # ================================================================ 22. 3.2 refusals, retiring, avoid_lib
    print("22. 3.2: refuse() once per video + shot, 2 refusals retire a row (never offered again), avoid_lib from every refusal path")
    project("ret-src", "A puffin lands on the cliff.", [(1, "A puffin", "Puffin landing on a cliff", ["puffin landing cliff"])],
            "Puffins", channel="Cliff TV", finished_days=40, review={"misses.json": []},
            entries={"1": yt("puffinLand1", "Puffin Landing", "Cliff Cam", 5, 11, clip("ret-src", 1, "puffin landing cliff"))})
    quiet(SL.ingest, "ret-src")
    rp = (item_of("ret-src", 1) or {}).get("id")
    project("ret-new", "A puffin lands on the cliff again.", [(1, "A puffin", "Puffin landing on a cliff", ["puffin landing cliff"])],
            "Puffins", channel="Cliff TV", status="running", out=False)
    ok(rp in [a[0] for a in accepted("ret-new", 1)], "the puffin row is offered")
    quiet(SL.refuse, rp, "ret-a", 1, "no puffin")
    quiet(SL.refuse, rp, "ret-a", 1, "no puffin (again)")
    rf_ = json.loads((item(rp) or {}).get("refused_for") or "[]")
    ok(len(rf_) == 1 and not (item(rp) or {}).get("retired") and rp in [a[0] for a in accepted("ret-new", 1)],
       f"refused twice for the same video + shot = ONE refusal, not retired: {len(rf_)}")
    quiet(SL.refuse, rp, "ret-b", 3, "a cliff, no puffin")
    ok((item(rp) or {}).get("retired") == 1 and rp not in [c["id"] for c in SL.candidates("ret-new", 1)],
       "a 2nd refusal (another video) retires it: never offered again (round, tier, fill - every path reads the same rows)")
    se_ = {"id": 1}
    RV.avoid_old(se_, {"platform": "youtube", "id": "puffinLand1", "lib": rp, "lib_uid": uid}, os.path.join(PJ, "ret-new"))
    sp_ = {"id": 1}
    RV.avoid_old(sp_, {"platform": "youtube", "id": "puffinLand1", "lib": rp, "lib_uid": uid})
    sx_ = {"id": 1}
    RV.avoid_old(sx_, {"platform": "youtube", "id": "puffinLand1", "lib": rp, "lib_uid": "ffffffffffffffff"})
    ok(se_.get("avoid_lib") == [rp] and sp_.get("avoid_lib") == [rp] and not sx_.get("avoid_lib"),
       "avoid_lib: redo's avoid_old (with its verdict) and the page's Replace (no root) both write it; another library's id never")
    ppl = os.path.join(PJ, "ret-new", "plan.json")
    RV._avoid_add(ppl, 1, [], [], None, (), [rp])
    ok(rp in (jr(ppl)["shots"][0].get("avoid_lib") or []), "_redo_check's refusal (_avoid_add libs=) writes it in the LATEST plan.json")
    # _redo_check refuses a NEW library pick for the review's verdict: avoid_lib + the row's refusal
    project("rc-src", "A walrus hauls out on the ice.", [(1, "A walrus", "Walrus hauling out on ice", ["walrus hauling out ice"])],
            "Walruses", channel="Ice TV", finished_days=40, review={"misses.json": []},
            entries={"1": yt("walrusIce01", "Walrus On Ice", "Ice Cam", 5, 11, clip("rc-src", 1, "walrus hauling out ice"))})
    quiet(SL.ingest, "rc-src")
    rw = (item_of("rc-src", 1) or {}).get("id")
    old_e = yt("walrusOld01", "Walrus Old", "Old Cam", 1, 7, clip("rc-1", 1, "walrus old"))
    new_e = lib_ent("rc-1", 1, rw, "walrus hauling out ice")
    new_e["lib_from"] = "rc-src"
    flag(os.path.join(PJ, "rc-1", "media", "shot_1.mp4"), overlay="another channel's logo / watermark burnt in (corner)")
    project("rc-1", "A walrus hauls out on the ice.", [(1, "A walrus", "Walrus hauling out on ice", ["walrus hauling out ice"])],
            "Walruses", channel="Ice TV", status="running", out=False, entries={"1": new_e},
            plan_extra={"shots": [{"id": 1, "start": 0.0, "kind": "video", "must_show": "Walrus hauling out on ice",
                                   "queries": ["walrus hauling out ice"], "text": "A walrus", "miss": "hard",
                                   "miss_why": {"kinds": ["overlay"], "problem": "a logo"}}]})
    os.makedirs(os.path.join(PJ, "rc-1", "review", "redo_keep"), exist_ok=True)
    open(os.path.join(PJ, "rc-1", "review", "redo_keep", "1.mp4"), "wb").write(b"CLIP old walrus")
    rcr = check("review._redo_check on a library pick the verdict check refuses", lambda: quiet(RV._redo_check, "rc-1", [1],
                                                                                              {"1": old_e})[0])
    pl_rc = jr(os.path.join(PJ, "rc-1", "plan.json"))["shots"][0]
    ok(rcr and 1 in rcr and rw in (pl_rc.get("avoid_lib") or []) and any(x.get("slug") == "rc-1" for x in
                                                                          json.loads((item(rw) or {}).get("refused_for") or "[]")),
       "...its row goes on the shot's avoid_lib and learns the refusal (refused_for)")

    # ================================================================ 23. 3.3 the redo tier inside the real _do_shot
    print("23. 3.3: a redo shot asks the library before any search - soft only above its old clip, hard / empty at the floor")
    SL.set_setting("reuse_days", 0)                            # (the 30-day rule is section 4's: here the tier alone)
    REC.clear()
    TT3 = ("When a great white breaches, the seal has no chance. Again a great white breaches by the boat. A purple zebra dances "
           "on the moon. When a great white breaches near the cage, the crew cheers.")
    RT3 = [(1, "When a great white breaches, the", *GWL), (2, "Again a great", *GWL),
           (3, "A purple zebra", "A purple zebra dancing on the moon", ["zzempty purple zebra moon"]),
           (4, "When a great white breaches near", *GWL)]
    et3 = {str(i): yt(f"tierOld000{i}", f"Old clip {i}", "Old Cam", 1.0, 7.0, clip("tier-1", i, f"old clip {i}")) for i in (1, 2, 3, 4)}
    project("tier-1", TT3, RT3, "Great White Shark", channel="Ocean Facts", status="running", out=False, entries=et3)

    def t3(pl):
        S = {s["id"]: s for s in pl["shots"]}
        S[1]["miss"], S[2]["miss"], S[3]["miss"], S[4]["miss"] = "hard", "soft", "hard", "hard"
        S[4]["avoid_lib"] = [gw]
    edit_plan("tier-1", t3)
    keep_score, keep_srch = G.score, F._yt_search
    G.score = lambda path, texts: 0.95 if "shot_2.prev" in str(path) else 0.5
    F._yt_search = lambda q, limit=8, cc=True, own_login=None: [] if "zzempty" in q else keep_srch(q, limit, cc, own_login)
    out3, err3 = io.StringIO(), None
    with contextlib.redirect_stdout(out3):
        try:
            F.fetch("tier-1", redo=[1, 2, 3, 4])
        except BaseException as e_:                            # noqa: BLE001
            err3 = e_
        finally:
            G.score, F._yt_search = keep_score, keep_srch
    reg3, log3 = jr(os.path.join(PJ, "tier-1", "sources.json")), out3.getvalue()
    q3 = [q for k, q in REC if k == "search"]
    ok(err3 is None, f"the redo fetch ran to its end ({err3!r})")
    ok((reg3.get("1") or {}).get("lib") and "[fetch] shot 1: your library #" in log3 and "[fetch] shot 1: yt '" not in log3,
       f"shot 1 (a hard miss) took a library row before any search: #{(reg3.get('1') or {}).get('lib')}")
    ok(not (reg3.get("2") or {}).get("lib"), "shot 2 (a soft miss whose old clip shows the line better, 0.95) never takes a row under it")
    ok((reg3.get("3") or {}).get("kept") and (reg3.get("3") or {}).get("id") == "tierOld0003",
       "shot 3: nothing fits (no row, no hit) - its old clip comes back (_redo_end, 'kept')")
    ok((reg3.get("4") or {}).get("lib") != gw, f"shot 4: the row on its avoid_lib never comes back ({(reg3.get('4') or {}).get('lib')})")
    ok((reg3.get("1") or {}).get("lib_uid") == uid, "a pick carries this library's lib_uid")
    # two lanes at once never take the same row (the run's Claims + one use a video)
    project("tier-2", TE, RE, "Great White Shark", channel="Ocean Facts", status="running", out=False)
    cx2 = SL._cx(os.path.join("projects", "tier-2"), jr(os.path.join(PJ, "tier-2", "plan.json")), "tier-2")
    cx2.slug, cx2.root, cx2.reg = "tier-2", os.path.join("projects", "tier-2"), {}
    cx2.claims = F.Claims({}, {str(s["id"]): s.get("start", 0) for s in cx2.plan["shots"]}, root=cx2.root)
    cx2.media = os.path.join("projects", "tier-2", "media")
    os.makedirs(cx2.media, exist_ok=True)
    tr2 = SL.tier(cx2)
    import threading as _th
    got2 = {}

    def lane(i):
        s_ = cx2.plan["shots"][i]
        got2[i] = tr2.pick(cx2, i, s_, lambda m: None, None)
    ths = [_th.Thread(target=lane, args=(i,)) for i in (0, 1)]
    for t_ in ths:
        t_.start()
    for t_ in ths:
        t_.join(60)
    libs2 = [(got2.get(i) or {}).get("lib") for i in (0, 1)]
    ok(tr2 is not None and all(libs2) and libs2[0] != libs2[1],
       f"two lanes picking the same best row at once: one gets it, the other the next one - never one row twice ({libs2})")
    fsrc = open(os.path.join(ROOT, "studio", "fetch.py"), encoding="utf-8").read()
    ok("int(sid) in cx.inj" in fsrc.split("Smart finder, stage 3.3: a REDO shot", 1)[-1][:900]
       and "cx.smart_ok = redo is not None or bool(os.environ.get(INBOX_ENV))" in fsrc,
       "an assembly-line shot handed to a running first fetch (cx.inj) asks the tier too")

    # ================================================================ 24. 3.4 'nothing found' shots
    print("24. 3.4: the first fetch's round also fills a kept 'nothing found' shot (a resumed run, --retry-missing)")
    project("nf-1", TD, RD, "Great White Shark", channel="Ocean Facts", status="running", out=False,
            entries={"1": {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0, "searched": round(time.time()),
                           "key": "x"}})
    fnf, _ = quiet(SL.fetch_round, "nf-1")
    ok(1 in fnf and (jr(os.path.join(PJ, "nf-1", "sources.json")).get("1") or {}).get("lib"),
       f"a kept 'nothing found' card got a library clip ({fnf})")

    # ================================================================ 25. 3.5 / 3.6 fill + hardmiss
    print("25. 3.5 / 3.6: fill takes the library after the job's own clips, before a card; hardmiss runs it before the card agent")
    TF5 = ("Rain falls on the harbour. When a great white breaches, the seal has no chance. Again a great white breaches by the boat. "
           "A third great white breaches beside the cage.")
    RF5 = [(1, "Rain falls on", "Rain on the harbour", ["rain harbour"]), (2, "When a great", *GWL), (3, "Again a great", *GWL),
           (4, "A third great", *GWL, "card")]
    ef5 = {"1": yt("fillOwn0001", "Random Harbour Footage", "Harbour Cam", 1, 7, clip("fill-1", 1, "rain harbour")),
           "2": {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0}, "3": {"platform": "none", "file": None,
                                                                                            "kind": "card", "from": 0, "to": 0}}
    project("fill-1", TF5, RF5, "Great White Shark", channel="Ocean Facts", status="running", out=False, entries=ef5)
    fo5 = check("review fill of shots 2, 3, 4", lambda: quiet(RV.fill, "fill-1", [2, 3, 4])[1])
    reg5 = jr(os.path.join(PJ, "fill-1", "sources.json"))
    l2, l3 = (reg5.get("2") or {}).get("lib"), (reg5.get("3") or {}).get("lib")
    ok(l2 and l3 and l2 != l3 and os.path.isfile(os.path.join(PJ, "fill-1", *str((reg5.get("2") or {}).get("file") or "-").split("/"))),
       f"shots 2 and 3 (nothing of the job shows them) got library clips - each a different row, each its own file ({l2}, {l3})")
    ok("from your library" in str(fo5), "fill says so: " + next((l for l in str(fo5).splitlines() if "your library" in l), "")[:100])
    ok(not (reg5.get("4") or {}).get("lib"), "shot 4, a plan card, is left out (a card is never refilled)")
    project("fill-u", TF5, RF5, "Great White Shark", channel="Ocean Facts", status="running", out=False)
    plu = jr(os.path.join(PJ, "fill-u", "plan.json"))
    s5 = plu["shots"][1]
    p_cap = SL.Fill("fill-u", os.path.join("projects", "fill-u"), plu, {}).pick(dict(s5, id=902), 4.0, None,
                                                                            cap=lambda k: k != "gwBreach001")
    p_bef = SL.Fill("fill-u", os.path.join("projects", "fill-u"), plu, {}).pick(dict(s5, id=903), 4.0,
                                                                            {"platform": "youtube", "id": "gwBreach001"})
    ok(p_cap and (p_cap[0].get("id") != "gwBreach001") and p_bef and p_bef[0].get("id") != "gwBreach001",
       "SRC_CAP counts the row's source video, and never the clip of the shot before")
    ok(not SL.Fill("gta-x", os.path.join("projects", "gta-x"), {"gta6": True}, {}).ok
       and not SL.Fill("anime-x", os.path.join("projects", "anime-x"), {"commentary": True}, {}).ok,
       "a GTA 6 / commentary video: fill never reaches the library")
    project("hm-1", TF5, RF5[:3], "Great White Shark", channel="Ocean Facts", status="running", out=False,
            entries={"1": ef5["1"], "2": {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0},
                     "3": {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0}})
    clip("hm-1", 1, "rain harbour")
    hm_left = check("review hardmiss of shots 2, 3 (no footage)", lambda: quiet(RV.hardmiss, "hm-1", [2, 3])[0] is not None)
    reg_h = jr(os.path.join(PJ, "hm-1", "sources.json"))
    ok(hm_left and (reg_h.get("2") or {}).get("lib") and not os.path.isfile(os.path.join(PJ, "hm-1", "review", "cards.todo.json"))
       or (os.path.isfile(os.path.join(PJ, "hm-1", "review", "cards.todo.json"))
           and 2 not in [r_["id"] for r_ in jr(os.path.join(PJ, "hm-1", "review", "cards.todo.json"))]),
       "hardmiss: fill (your library included) runs before cards.todo.json - a shot the library filled never goes to the card agent")
    SL.set_setting("reuse_days", 30)

    # ================================================================ 26. 3.7 the subject lock
    print("26. 3.7: a subject video's generic line takes only rows of THIS subject (Nordhavn, never a Sunseeker)")
    TNH = "The owner steps aboard. The crew checks the engine room. The Sunseeker Manhattan sails by."
    RNH = [(1, "The owner", "Owner stepping aboard a yacht", ["owner stepping aboard yacht"]),
           (2, "The crew", "Crew checking the engine room", ["crew engine room"]),
           (3, "The Sunseeker", "Sunseeker Manhattan sailing", ["Sunseeker Manhattan sailing"])]
    project("ssk-src", TNH, RNH[:1], "Sunseeker Manhattan", channel="Yacht TV", finished_days=40, review={"misses.json": []},
            entries={"1": yt("sskAboard01", "Stepping Aboard The Yacht", "Yacht Cam", 5, 11,
                             clip("ssk-src", 1, "owner stepping aboard yacht engine room crew"))})
    project("nd-src", TNH, RNH[:2], "Nordhavn 41", channel="Yacht TV", finished_days=40, review={"misses.json": []},
            entries={"2": yt("ndEngine002", "Engine Room Walkthrough", "Trawler Cam", 5, 11,
                             clip("nd-src", 2, "crew engine room owner stepping aboard yacht"))})
    quiet(SL.backfill)
    rss, rnd = (item_of("ssk-src", 1) or {}).get("id"), (item_of("nd-src", 2) or {}).get("id")
    project("nd-new", TNH, RNH, "Nordhavn 41", channel="Yacht TV", status="running", out=False)
    wss = refused("nd-new", 1, rss)
    ok(rss and wss and "subject lock" in wss, f"a Sunseeker row at a high picture score never fills 'the owner steps aboard' in a "
                                              f"Nordhavn video: {wss}")
    pl_nd = jr(os.path.join(PJ, "nd-new", "plan.json"))
    ok(fake_score([sqlite3.Binary(item(rss)["emb"])], G.wanted(pl_nd["shots"][0]))[0] >= 0.6,
       "...proof: its picture score for that line is high (stage 2's rules alone let it through)")
    ok(rnd in [a[0] for a in accepted("nd-new", 1)] and rnd in [a[0] for a in accepted("nd-new", 2)],
       "...a Nordhavn row from another Nordhavn video does")
    wnm = refused("nd-new", 3, rss)
    ok(wnm and "the line names" in wnm, f"a named line keeps the names rule: {wnm}")
    project("nd-topic", TNH, RNH, "Nordhavn 41", channel="Yacht TV", status="running", out=False, plan_extra={"topic": True})
    ok(rss in [a[0] for a in accepted("nd-topic", 1)], "a topic video: no subject lock (each line searches what it names)")

    # ================================================================ 27. 4.1 / 4.2 the cap + trim (a library of its own)
    print("27. 4.1 / 4.2: the cap (20 GB or 10 % - the member may only lower it), held DURING the copy, trim's order and its rows")
    keep_paths2, keep_free = (SL.LIB, LIBD), SL._disk_free
    LIBD = os.path.join(TMP, "lib27")
    SL.LIB = LIBD
    try:
        SL._disk_free = lambda p: 100e9
        ok(SL.cap_bytes(0)[0] == int(10e9), f"auto: min(20 GB, 10 % of 100 GB free) = 10 GB ({SL.cap_bytes(0)[0]})")
        SL._disk_free = lambda p: 900e9
        ok(SL.cap_bytes(0)[0] == int(20e9), "...a big disk: Papa Tahibou TALL's 20 GB")
        SL.set_setting("cap_gb", 5)
        ok(SL.cap_bytes(0)[0] == int(5e9), "a member's lower cap wins (5 GB)")
        try:
            SL.set_setting("cap_gb", 50)
            raised = False
        except ValueError:
            raised = True
        jw(os.path.join(LIBD, "settings.json"), dict(jr(os.path.join(LIBD, "settings.json")), cap_gb=50))
        ok(raised and SL.settings()["cap_gb"] == 20.0 and SL.cap_bytes(0)[0] == int(20e9),
           "cap_gb 50 is refused, and one written by hand reads as 20: never over Papa Tahibou TALL's 20 GB")
        try:
            o0 = quiet(SL.main, ["set", "cap_gb", "0"])[1]
            st0 = quiet(SL.main, ["status"])[1]
            c0 = SL.cap_bytes(0)[0]
        except Exception as e_:                                 # noqa: BLE001
            o0, st0, c0 = f"{type(e_).__name__}: {e_}", "", None
        ok(SL.settings()["cap_gb"] == 0.0 and c0 == 0 and "cap_gb 0" in o0 and "auto" not in o0 and "(0 GB," in st0,
           f"cap_gb 0 is a cap of 0 bytes (keep no file), never 'auto' (20 GB / 10 %) - set and status say 0 (the 11-16 review, "
           f"finding 4): {o0.strip()[:90]}")
        sfj = open(os.path.join(ROOT, "app", "static", "smartfinder.js"), encoding="utf-8").read()
        ok('id="sfCap" min="0" max="20"' in sfj and "reportValidity()" in sfj,
           "...and the page's disk-cap field takes the server's 0-20 (it took 1-2000, then said only 'check the numbers'): a number "
           "outside it gets the browser's own message")
        SL.set_setting("cap_gb", "auto")
        for i in range(4):
            project(f"cap-{i}", "A crab walks on the sand.", [(1, "A crab", "Crab walking", ["crab walking sand"])], "Crabs",
                    channel="Sand TV", finished_days=30 - i, review={"misses.json": []},
                    entries={"1": yt(f"crabWalk{i:03d}", f"Crab {i}", "Sand Cam", 5, 11, clip(f"cap-{i}", 1, f"crab walking sand {i}"))})
        one = os.path.getsize(os.path.join(PJ, "cap-0", "media", "shot_1.mp4"))
        keep_cb = SL.cap_bytes
        SL.cap_bytes = lambda have=None: (int(2.5 * one), keep_cb(have)[1])
        try:
            bf27 = [quiet(SL.ingest, f"cap-{i}")[0] for i in range(4)]
        finally:
            SL.cap_bytes = keep_cb
        rows27 = [r for r in items() if str(r["project"]).startswith("cap-")]
        ok(len(rows27) == 2 and sum(r_.get("full", 0) for r_ in bf27) == 2 and all(SL.recorded(f"cap-{i}") for i in range(4))
           and SL.niche_count("channel:sand tv") == 4,
           f"the cap holds DURING the copies (2 of 4 fit) - every video still recorded and counted ({len(rows27)} rows, "
           f"{SL.niche_count('channel:sand tv')} videos)")
        wn27 = next((e_ for e_ in json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
                     if e_.get("id") == "2026-11-17-smart-finder"), {})
        d27 = next((x for x in wn27.get("items") or [] if "20 GB" in x), "")
        ok(sorted(str(r["project"]) for r in rows27) == ["cap-0", "cap-1"] and d27 and "make room" not in d27
           and "or the library is full" in d27 and "lower the cap" in d27 and "used longest ago" in d27,
           f"...and What's new says what the code does: a full library adds nothing - its older clips never make room for a new "
           f"video's (the first 2 videos' rows stay) - only a smaller free disk or a lower cap removes the clips used longest ago "
           f"first (the unlock's verifier, 2026-11-17): {d27[-110:]}")
        project("cap-x", "A crab walks on the sand.", [(1, "A crab", "Crab walking", ["crab walking sand"])], "Crabs",
                channel="Sand TV", finished_days=10, review={"misses.json": []},
                entries={"1": yt("crabWalkX01", "Crab X", "Sand Cam", 5, 11, clip("cap-x", 1, "crab walking sand x"))})
        SL._disk_free = lambda p: (SL.FREE_FLOOR_GB - 1) * 1e9
        rx = quiet(SL.ingest, "cap-x")[0]
        ok(rx.get("full") == 1 and not item_of("cap-x", 1), f"under {SL.FREE_FLOOR_GB} GB free: no copy (the next render needs the room)")
        SL._disk_free = lambda p: 900e9
        quiet(SL.ingest, "cap-x")
        # trim's order: retired first, then the oldest last use, then the oldest added; a row picked < 48 h ago and an open file stay
        with contextlib.closing(SL._db()) as c_:
            ids27 = [r["id"] for r in c_.execute("SELECT id FROM items ORDER BY id")]
            now_ = time.time()
            a_, b_, c3_ = ids27[0], ids27[1], ids27[2]
            c_.execute("UPDATE items SET retired=1, last_used=? WHERE id=?", (now_ - 1 * DAY, c3_))
            c_.execute("UPDATE items SET last_used=? WHERE id=?", (now_ - 20 * DAY, b_))
            c_.execute("UPDATE items SET last_used=? WHERE id=?", (now_ - 10 * DAY, a_))
            c_.commit()
        SL.add_use(b_, "pick-now", "x", "x", 1, now_ - 3600, "picked")
        with contextlib.closing(SL._db()) as c_:
            c_.execute("UPDATE items SET last_used=? WHERE id=?", (now_ - 20 * DAY, b_))
            c_.commit()
        sizes = {r["id"]: r["bytes"] for r in items()}
        have27 = sum(sizes.values())
        keep_un = SL._unlink
        open_f = libfile(item(a_))
        SL._unlink = lambda p: (_ for _ in ()).throw(PermissionError("in use")) if os.path.normcase(p) == os.path.normcase(open_f) else keep_un(p)
        try:
            tr = quiet(SL.trim, None, have27 - sizes[c3_] - sizes[a_] - 1)[0]
        finally:
            SL._unlink = keep_un
        gone27 = {r["id"] for r in items() if not r["file"]}
        ok(c3_ in gone27 and b_ not in gone27 and a_ not in gone27 and tr["skipped"] == 1,
           f"trim: the retired row's file first; the oldest last use next - but one picked 1 h ago stays (48 h), and a file Windows "
           f"holds open is skipped ({tr})")
        r_c3 = item(c3_) or {}
        ok(r_c3.get("file") is None and r_c3.get("bytes") == 0 and r_c3.get("emb") and r_c3.get("entry") and r_c3.get("credit"),
           "the ROW stays file-less: its embedding, entry, credit and window kept (Papa Tahibou TALL's 'keep file-less rows')")
        st27 = quiet(SL.main, ["status"])[1]
        ok("without their file" in st27, "status counts it")
    finally:
        SL.LIB, LIBD = keep_paths2
        SL._disk_free = keep_free

    # ================================================================ 28. 4.1b never in a cloud-synced folder
    print("28. 4.1b: a studio folder in OneDrive / iCloud keeps its library in the per-user app folder")
    keep_env = {k: os.environ.get(k) for k in ("OneDrive", "OneDriveConsumer", "OneDriveCommercial", "LOCALAPPDATA", "YTA_SMARTLIB_DIR")}
    try:
        os.environ.pop("YTA_SMARTLIB_DIR", None)
        od_ = os.path.join(TMP, "OneDrive")
        os.makedirs(os.path.join(od_, "studio"), exist_ok=True)
        os.environ["LOCALAPPDATA"] = os.path.join(TMP, "appdata")
        if os.name == "nt":
            os.environ["OneDrive"] = od_
            in_od, out_od = SL._lib_dir(os.path.join(od_, "studio")), SL._lib_dir(os.path.join(TMP, "plain"))
            from studio import teamflag as TF2
            ok(os.path.normcase(in_od).startswith(os.path.normcase(os.path.join(TMP, "appdata", "yta", "smart")))
               and in_od.endswith(TF2.root8(os.path.join(od_, "studio")))
               and os.path.normcase(out_od) == os.path.normcase(os.path.join(TMP, "plain", "library", "smart")),
               f"under %OneDrive%: %LOCALAPPDATA%/yta/smart/<root8> ({in_od}); elsewhere library/smart/")
        else:
            ok(True, "(a Mac / Linux run: the OneDrive rule is Windows')")
    finally:
        for k, v in keep_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    # ================================================================ 29. 4.3 free_space
    print("29. 4.3: free_space stores a finished video's kept shots before its media/ goes (embed later), then trims")
    import importlib
    FS = importlib.import_module("tools.free_space")
    keep_fs = (FS.PROJ, FS.frame_indexes, os.environ.get("TEMP"))
    FS.PROJ, FS.frame_indexes = PJ, (lambda now: [])
    os.environ["TEMP"] = os.path.join(TMP, "tmp")

    def old(slug):
        t_ = time.time() - 40 * 3600
        for dp, dn, fn in os.walk(os.path.join(PJ, slug)):
            for n in fn + [""]:
                with contextlib.suppress(OSError):
                    os.utime(os.path.join(dp, n) if n else dp, (t_, t_))

    def fs_run(argv):
        keep_a = sys.argv
        sys.argv = ["free_space.py"] + argv
        try:
            return quiet(FS.main)[1]
        finally:
            sys.argv = keep_a
    try:
        project("fs-1", "A sea lion barks on the dock.", [(1, "A sea lion", "Sea lion barking", ["sea lion barking dock"])],
                "Sea Lions", channel="Dock TV", finished_days=3, review={"misses.json": []},
                entries={"1": yt("seaLion0001", "Sea Lion Barks", "Dock Cam", 5, 11, clip("fs-1", 1, "sea lion barking dock"))})
        old("fs-1")
        dry = fs_run([])
        ok("your library:" in dry and "would be stored first" in dry and os.path.isdir(os.path.join(PJ, "fs-1", "media"))
           and not item_of("fs-1", 1), f"the dry run deletes nothing and says it: {next((l for l in dry.splitlines() if 'your library' in l), '')[:110]}")
        fs_run(["--apply"])
        r_fs = item_of("fs-1", 1) or {}
        ok(r_fs and not r_fs.get("emb") and not os.path.isdir(os.path.join(PJ, "fs-1", "media")),
           "--apply: its kept shot went in (no picture model here: embedded later) BEFORE media/ was deleted")
        n_fs = len(items())
        project("fs-1b", "A sea lion barks.", [(1, "A sea lion", "Sea lion", ["sea lion"])], "Sea Lions", channel="Dock TV",
                finished_days=3, review={"misses.json": []},
                entries={"1": yt("seaLion0002", "Sea Lion 2", "Dock Cam", 5, 11, clip("fs-1b", 1, "sea lion"))})
        old("fs-1b")
        os.environ["YTA_NO_SMARTLIB"] = "1"                     # (the library not growing: since the unlock - GROW and UNLOCKED
        try:                                                    #  True - the kill switch, or a future lock of both)
            fs_run(["--apply"])
        finally:
            os.environ.pop("YTA_NO_SMARTLIB", None)
        ok(len(items()) == n_fs and not item_of("fs-1b", 1), "the library not growing (the kill switch): free_space stores nothing")
        project("fs-2", "A sea lion sleeps.", [(1, "A sea lion", "Sea lion sleeping", ["sea lion sleeping"])], "Sea Lions",
                channel="Dock TV", finished_days=3, review={"misses.json": []},
                entries={"1": yt("seaLion0003", "Sea Lion 3", "Dock Cam", 5, 11, clip("fs-2", 1, "sea lion sleeping"))})
        old("fs-2")
        keep_ing = SL.ingest
        SL.ingest = lambda *a, **k: (_ for _ in ()).throw(SL.Busy("busy"))
        try:
            o_fs2 = fs_run(["--apply"])
        finally:
            SL.ingest = keep_ing
        ok(not os.path.isdir(os.path.join(PJ, "fs-2", "media")) and "not stored" in o_fs2,
           "an ingest error / Busy never stops the cleanup: media/ still goes")
        project("fs-ai", "A sea lion naps on the dock.", [(1, "A sea lion", "Sea lion napping", ["sea lion napping dock"])],
                "Sea Lions", channel="Dock TV", finished_days=3, review={"misses.json": []},
                entries={"1": yt("seaLionAi01", "Sea Lion Naps", "Dock Cam", 5, 11, clip("fs-ai", 1, "sea lion napping dock"))})
        ai_f = os.path.join(PJ, "fs-ai", "media", "ai_shot_2.jpg")
        open(ai_f, "wb").write(b"an AI picture the member made")
        old("fs-ai")
        fs_run(["--apply"])
        ok(item_of("fs-ai", 1) and os.path.isfile(ai_f) and not os.path.isfile(os.path.join(PJ, "fs-ai", "media", "shot_1.mp4")),
           "a finished video whose media/ also holds the member's AI pictures (kept: free_space lists its other files one by one): "
           "its kept shot is stored BEFORE its clip goes (the 11-16 review, finding 7)")
    finally:
        FS.PROJ, FS.frame_indexes = keep_fs[0], keep_fs[1]
        if keep_fs[2] is None:
            os.environ.pop("TEMP", None)
        else:
            os.environ["TEMP"] = keep_fs[2]

    # ================================================================ 30. 4.4 naming the niche
    print("30. 4.4: a past video's niche (niches.json, `niche`, `niche --unnamed`) - options.niche first")
    SL.set_niche(["cat-3"], "Canals")
    ok(SL.niche_of("cat-3") == ("niche:canals", "Canals") and SL.niche_count("niche:canals") == 1,
       f"`niche cat-3 Canals`: it counts toward Canals ({SL.niche_of('cat-3')})")
    ok(SL.niche_of(job={"slug": "cat-3", "options": {"niche": "Locks"}})[0] == "niche:locks",
       "a request's own options.niche wins over niches.json")
    n_un = len(SL.unnamed())
    quiet(SL.main, ["niche", "--unnamed", "Mixed Docs"])
    ok(n_un > 0 and not SL.unnamed() and SL.niche_count("niche:mixed docs") == n_un,
       f"`niche --unnamed \"Mixed Docs\"` names every finished video that named none ({n_un})")

    # ================================================================ 31. 4.5 the API
    print("31. 4.5: GET /api/smartlib, the form's lock line, the settings / niche POSTs (the studio page only), OPEN routes")
    import flask
    from app import smartlib_api as SAPI
    fa = flask.Flask("sf_test")
    fa.register_blueprint(SAPI.bp)
    tc = fa.test_client()
    H_ = {"X-Studio": "1", "Content-Type": "application/json"}
    g_ = tc.get("/api/smartlib").get_json()
    ok(all(k in g_ for k in ("unlocked", "items", "bytes", "cap", "settings", "niches", "unnamed", "gone", "retired", "need")),
       f"GET /api/smartlib: {sorted(g_)[:8]}")
    lk_ = tc.get("/api/smartlib/lock?niche=Canals").get_json()
    ok(lk_.get("niche") == "niche:canals" and lk_.get("count") == 1, f"GET /api/smartlib/lock?niche=Canals: {lk_}")
    ok(tc.post("/api/smartlib/settings", data=json.dumps({"reuse_days": 20}), headers={"Content-Type": "application/json"}).status_code
       == 403, "a POST without the studio page's header is refused (403)")
    good = tc.post("/api/smartlib/settings", data=json.dumps({"reuse_days": 20, "smart_reuse": True}), headers=H_)
    bad1 = tc.post("/api/smartlib/settings", data=json.dumps({"reuse_days": 999}), headers=H_)
    bad2 = tc.post("/api/smartlib/settings", data=json.dumps({"cap_gb": 50}), headers=H_)
    bad3 = tc.post("/api/smartlib/settings", data=json.dumps({"smart_reuse": "yes"}), headers=H_)
    ok(good.status_code == 200 and SL.settings()["reuse_days"] == 20 and {bad1.status_code, bad2.status_code, bad3.status_code} == {400},
       f"settings: good -> 200, reuse_days 999 / cap_gb 50 / a non-bool -> 400 ({good.status_code}, {bad1.status_code}, "
       f"{bad2.status_code}, {bad3.status_code})")
    SL.set_setting("reuse_days", 30)
    nb = tc.post("/api/smartlib/niche", data=json.dumps({"niche": "Canals", "slugs": ["cat-4", "../x", "nope-slug"]}), headers=H_)
    ok(nb.status_code == 200 and nb.get_json().get("named") == ["cat-4"],
       f"niche: only a finished video of projects/ is named ({(nb.get_json() or {}).get('named')})")
    ok(tc.post("/api/smartlib/niche", data=json.dumps({"niche": "  ", "unnamed": True}), headers=H_).status_code == 400,
       "an empty niche -> 400")
    ssrc = open(os.path.join(ROOT, "app", "server.py"), encoding="utf-8").read()
    open_blk = ssrc.split("OPEN = {", 1)[-1].split("}", 1)[0]
    ok('"smartlib.settings"' in open_blk and '"smartlib.niche"' in open_blk and "app.register_blueprint(_smartlib_bp)" in ssrc,
       "both POST routes are OPEN (settings, never new work: the 48-hour update rule leaves them alone) and the blueprint is on")
    up = ssrc.split("def upload():", 1)[-1].split("\n@app.", 1)[0]
    rq = open(os.path.join(ROOT, "app", "reqopts.py"), encoding="utf-8").read().split("def catalog(", 1)[-1]
    ok("RQ.catalog(request.form.get)" in up and 'opts["niche"] = niche' in rq and "image_first_ok(style)" in rq,
       "/api/upload saves the form's niche (80 chars) and the image-first tick (an image-first style only) - app/reqopts.py, the "
       "builder HOME's Send and the chat's app.status new share")

    # ================================================================ 32. 4.9 a Fast-export video is finished too
    print("32. 4.9: a Fast-export video (no join, no 'done') counts as finished and starts the ingest")
    project("fx-1", TG, RG, "Great White Shark", channel="Fast TV", status="running", out=False, review={"misses.json": []},
            entries={"1": yt("fastClip001", "Fast Clip", "Fast Cam", 5, 11, clip("fx-1", 1, "great white shark breaching seal"))})
    jw(os.path.join(PJ, "fx-1", "out", "fast", "fx-1_fast_premiere", "manifest.json"), {"v": 1})
    ok(SL._finished(os.path.join(PJ, "fx-1"), "fx-1", SL._job("fx-1")) and SL.niche_count("channel:fast tv") == 1,
       "its Premiere export's record finishes it: it counts toward its niche")
    fxs = open(os.path.join(ROOT, "studio", "fastexport.py"), encoding="utf-8").read()
    ok("smartlib.after_join(slug)" in fxs.split('set_state(slug, state="ready"', 1)[-1][:600],
       "the export's end starts the ingest as a join does")
    set_need(None)
    sh_ = SL.show_line("sw-1")
    ok("SMART FINDER" in sh_ and "videos in this niche" in sh_ and "came from your library" in sh_,
       f"app.status show's SMART FINDER line: {sh_[:120]}")

    # ================================================================ 33. the 11-16 code review's findings
    print("33. the 11-16 review: fill never deletes a shot's own photo, a library subject photo / film frame keeps its mark, ONE "
          "background step at a time, a join's backfill names no other video in the joined video's log")
    set_need(1)                                                  # (the tests' own: one finished video unlocks a niche)

    def main_(args):
        """SL.main in this process -> (its output, an error or None) - a crash is a failed check, never the selftest's end"""
        try:
            return quiet(SL.main, args)[1], None
        except Exception as e_:                                 # noqa: BLE001
            return "", f"{type(e_).__name__}: {e_}"
    # finding 1: review fill / hardmiss - a library picture the video shows already never costs the target its own photo
    TOS = "The zorbic beacon stands on quellstone. A plimsy viaduct spans the drovel gorge."
    ROS = [(1, "The zorbic beacon", "Zorbic beacon on quellstone", ["zorbic beacon quellstone"], "image"),
           (2, "A plimsy viaduct", "Plimsy viaduct over the drovel gorge", ["plimsy viaduct drovel gorge"], "image")]
    eos = {str(k): {"platform": "wikimedia", "title": f"File:{n}.jpg", "license": "CC BY-SA 4.0", "author": "K. Lamp",
                    "url": f"https://commons.wikimedia.org/wiki/File:{n.replace(' ', '_')}.jpg", "file": f"media/shot_{k}.jpg",
                    "from": 0, "to": 0, "kind": "image", "query": q, "match": 0.7}
           for k, n, q in ((1, "Zorbic Beacon", "zorbic beacon quellstone"), (2, "Plimsy Viaduct", "plimsy viaduct drovel gorge"))}
    picture(os.path.join(PJ, "own-src", "media", "shot_1.jpg"), 5101, words="zorbic beacon quellstone")
    picture(os.path.join(PJ, "own-src", "media", "shot_2.jpg"), 5102, words="plimsy viaduct drovel gorge")
    project("own-src", TOS, ROS, "Coastal Sights", channel="Own Src TV", finished_days=40, review={"misses.json": []}, entries=eos,
            plan_extra={"topic": True})
    quiet(SL.ingest, "own-src")
    rzb, rpv = (item_of("own-src", 1) or {}).get("id"), (item_of("own-src", 2) or {}).get("id")
    TON = "The zorbic beacon glows at dusk. The zorbic beacon stands on quellstone. A plimsy viaduct spans the drovel gorge."
    RON = [(7, "The zorbic beacon glows", "Zorbic beacon at dusk", ["zorbic beacon dusk"], "image"),
           (12, "The zorbic beacon stands", "Zorbic beacon on quellstone", ["zorbic beacon quellstone"], "image"),
           (13, "A plimsy viaduct", "Plimsy viaduct over the drovel gorge", ["plimsy viaduct drovel gorge"], "image")]
    pic7, pic12, pic13 = (os.path.join(PJ, "own-new", "media", f"shot_{k}.jpg") for k in (7, 12, 13))
    picture(pic7, 5101, size=(800, 450), words="zorbic beacon dusk")      # (the row's picture from another site: on screen)
    picture(pic12, 5103, words="grey fog sea")                             # (shot 12's own photo: the review's miss)
    picture(pic13, 5104, words="muddy road")
    eon = {str(k): {"platform": p, "title": t, "license": "CC BY 2.0", "author": "Q. Dusk", "url": u, "file": f"media/shot_{k}.jpg",
                    "from": 0, "to": 0, "kind": "image"}
           for k, p, t, u in ((7, "openverse", "Beacon at dusk", "https://openverse.org/image/zorbic-dusk"),
                              (12, "wikimedia", "File:Old Fog.jpg", "https://commons.wikimedia.org/wiki/File:Old_Fog.jpg"),
                              (13, "wikimedia", "File:Muddy Road.jpg", "https://commons.wikimedia.org/wiki/File:Muddy_Road.jpg"))}
    project("own-new", TON, RON, "Coastal Sights", channel="Ocean Facts", status="running", out=False, entries=eon,
            plan_extra={"topic": True})
    md12 = md5(pic12)
    ok(rzb and rpv and F.same_pic(F.pic_hash(pic7), F.pic_hash(libfile(item(rzb))))
       and rzb in [a[0] for a in accepted("own-new", 12)] and rpv in [a[0] for a in accepted("own-new", 13)],
       "(the set-up: the zorbic beacon row is offered for shot 12 - and shot 7 shows that very picture, from another site)")
    try:
        fo1 = quiet(RV.fill, "own-new", [12, 13])[1]
    except Exception as e_:                                     # noqa: BLE001
        fo1 = f"fill crashed: {type(e_).__name__}: {e_}"
    reg1 = jr(os.path.join(PJ, "own-new", "sources.json"))
    ok(os.path.isfile(pic12) and md5(pic12) == md12 and (reg1.get("12") or {}).get("file") == "media/shot_12.jpg"
       and not (reg1.get("12") or {}).get("lib"),
       "fill: the library's best picture for shot 12 is on screen already (shot 7) - shot 12 keeps its OWN photo, byte for byte "
       "(Claims.photo is asked before the copy; it was asked after the copy had overwritten the shot's file, then deleted it - "
       "the 11-16 review, finding 1): " + next((l for l in fo1.splitlines() if "keep their old clip" in l or "crashed" in l), "")[:90])
    ok((reg1.get("13") or {}).get("lib") == rpv and os.path.isfile(pic13) and md5(pic13) == md5(libfile(item(rpv))),
       "...and shot 13's picture (on screen nowhere) is placed as before: claimed, then copied over its old photo")

    # finding 5: a library pick of a subject photo / a film's frame keeps that mark - the soft redo's checks never logo-test it
    TPS = "A zeppelin drifts over the quiet bay. The lighthouse stands on the cliff."
    RPS = [(7, "A zeppelin drifts", "Zeppelin over the bay", ["zeppelin bay"], "image"),
           (8, "The lighthouse stands", "Lighthouse", ["lighthouse"], "image")]
    project("pool-soft", TPS, RPS, "Metro Life", channel="Ocean Facts", status="running", out=False)
    quiet(SL.fetch_round, "pool-soft")
    regp = jr(os.path.join(PJ, "pool-soft", "sources.json"))
    ok({(regp.get(k) or {}).get("lib") for k in ("7", "8")} == {mk[6], mk[7]},
       f"(the set-up: the round put section 12's zeppelin subject photo and lighthouse film frame - both 'flat' to the graphic "
       f"test - on shots 7 / 8: {[(regp.get(k) or {}).get('lib') for k in ('7', '8')]})")
    kd5 = os.path.join(PJ, "pool-soft", "review", "redo_keep")
    picture(os.path.join(kd5, "7.jpg"), 5301, words="grey cloud")       # (each shot's old picture, kept aside by the redo)
    picture(os.path.join(kd5, "8.jpg"), 5302, words="grey rock")
    bef5 = {k: {"platform": "wikimedia", "title": f"File:Old {k}.jpg", "license": "CC BY 2.0", "author": "O. Ld",
                "url": f"https://commons.wikimedia.org/wiki/File:Old_{k}.jpg", "file": f"media/shot_{k}.jpg", "from": 0, "to": 0,
                "kind": "image"} for k in ("7", "8")}

    def soft5(pl):
        for s_ in pl["shots"]:
            s_["miss"], s_["miss_why"] = "soft", {"kinds": [], "problem": "a weak picture"}
    edit_plan("pool-soft", soft5)
    keep_sc5 = G.score
    G.score = lambda path, texts: 0.2 if "redo_keep" in str(path) else 0.9   # (the new pictures show the line better)
    try:
        rc5 = quiet(RV._redo_check, "pool-soft", [7, 8], bef5)[0]
    except Exception as e_:                                     # noqa: BLE001
        rc5 = {"crashed": f"{type(e_).__name__}: {e_}"}
    finally:
        G.score = keep_sc5
    rf5 = [x for rid in (mk[6], mk[7]) for x in json.loads((item(rid) or {}).get("refused_for") or "[]")
           if isinstance(x, dict) and x.get("slug") == "pool-soft"]
    ok(rc5 == {} and not rf5,
       f"a soft redo whose new pictures are those library picks: the logo / flat-graphic test the fetch never runs on a subject "
       f"photo or a film's frame refuses neither, and neither row learns a refusal (two retire it - the 11-16 review, finding 5): "
       f"{str(rc5)[:120]}")

    # finding 3: ONE background library step at a time (GROW's default: section 18)
    from studio import procprio as PP3
    keep_pp3, keep_al3, keep_ep3 = PP3.set_low, SL._alive, SL.embed_pass
    eps3 = []
    PP3.set_low = lambda pids, low: 0                           # (never lower this test's own priority)
    SL.embed_pass = lambda say=None: eps3.append(1) or 0
    TW = "A tugboat pushes the barge. A tugboat sounds its horn."
    project("wk-join", TW, [(1, "A tugboat pushes", "Tugboat pushing a barge", ["tugboat pushing barge"])], "Tugboats",
            channel="Tug TV", finished_days=1, review={"misses.json": []},
            entries={"1": yt("tugJoin0001", "Tugboat Push", "Tug Cam", 5, 11, clip("wk-join", 1, "tugboat pushing barge"))})
    project("wk-other", TW, [(1, "A tugboat sounds", "Tugboat horn", ["tugboat horn"])], "Tugboats", channel="Tug TV",
            finished_days=2, review={"misses.json": []},
            entries={"1": yt("tugOther001", "Tugboat Horn", "Tug Cam", 5, 11, clip("wk-other", 1, "tugboat horn"))})
    wlock = os.path.join(LIBD, ".worker")
    try:
        jw(wlock, {"pid": 424242, "at": time.time()})            # (another join's background step, alive)
        SL._alive = lambda pid: str(pid) == "424242" or keep_al3(pid)
        try:
            ow3, ew3 = main_(["ingest", "wk-join", "--join"])
            w_own, w_oth, w_lock = item_of("wk-join", 1), item_of("wk-other", 1), os.path.isfile(wlock)
        finally:
            SL._alive = keep_al3
            with contextlib.suppress(OSError):
                os.remove(wlock)
        ok(not ew3 and w_own and not w_own.get("emb") and not w_oth and not eps3 and w_lock and "424242" in ow3,
           f"a join while another join's background step runs (its live .worker): this video's own clips only, without the picture "
           f"check (no 2nd SigLIP next to it), no backfill, no embed pass - two joins never run two backfills side by side (the "
           f"11-16 review, finding 3) {ew3 or ''}")
        # finding 6: the leading join's backfill names the member's other videos in the library's own log only
        for k_, (s_, d_) in enumerate((("pv-join", 0.5), ("pv-other-a", 3.0), ("pv-other-b", 4.0))):
            project(s_, TW, [(1, "A tugboat pushes", "Tugboat pushing a barge", ["tugboat pushing barge"])], "Tugboats",
                    channel="Tug TV", finished_days=d_, review={"misses.json": []},
                    entries={"1": yt(f"tugPv{k_:06d}", f"Tug {s_}", "Tug Cam", 5, 11, clip(s_, 1, f"tugboat barge {s_}"))})
        ow6, ew6 = main_(["ingest", "pv-join", "--join"])
        lg6 = os.path.join(LIBD, "ingest.log")
        libl = open(lg6, encoding="utf-8").read() if os.path.isfile(lg6) else ""
        nm = lambda txt: set(re.findall(r"\[library\] ([\w.-]+)(?: shot \d+)?:", txt))   # noqa: E731
        ok(not ew6 and item_of("wk-other", 1) and eps3 == [1] and not os.path.isfile(wlock),
           f"...the next join (no step running) leads: it backfills the video the first one left (wk-other), runs the embed pass "
           f"once, and leaves no .worker behind {ew6 or ''}")
        ok(item_of("pv-other-a", 1) and item_of("pv-other-b", 1) and not (nm(ow6) - {"pv-join", "backfill"})
           and {"pv-other-a", "pv-other-b", "wk-other"} <= nm(libl) and "other finished video" in ow6,
           f"the join's own output (projects/pv-join/smartlib.log - a bug report carries it) names no other video: the backfill's "
           f"lines go to the library's own ingest.log, the join's log gets their count (the 11-16 review, finding 6): "
           f"{sorted(nm(ow6))[:6]}")
    finally:
        PP3.set_low, SL.embed_pass = keep_pp3, keep_ep3
        set_need(None)

    # ================================================================ 34. stage 6: the entry lock (the boat test, 2026-11-16)
    print("34. stage 6's fix: THE ENTRY LOCK - a top list's line takes only rows of ITS entry (or what the line names), a row that "
          "names nothing stays usable, a one-subject video never another named subject; the round, the redo tier and fill obey it; "
          "the review prompt carries each shot's entry; --subject none is no subject")
    set_need(1)                                                  # (the tests' own: one finished video unlocks a niche)
    SL.set_setting("reuse_days", 0)                              # (the 30-day rule is section 4's: the copies below share a channel)
    keep_lw34 = SL._lock_why
    try:
        # every boat row's picture shows the same things: it scores high on every boat line (explorer yachts look alike - the
        # boat test's 0.99s)
        LOOK = "zodiac launching glacier explorer hull pack ice helideck ship cruising far marinas deck long"

        def lst34(w_, names):
            return [{"t": at(w_, f"Number {n},"), "name": nm} for n, nm in names]

        def ents34(m):
            def fn(pl):
                for s_ in pl["shots"]:
                    if m.get(s_["id"]):
                        s_["entry"] = m[s_["id"]]
            return fn
        # the sources: a top list (an intro shot of no entry, two Arksen 85 lines, one Dirona line), a topic explainer, two videos
        # about ONE subject (the Arksen 85)
        TES = ("The open sea rolls under a pale dawn. Number one, Arksen 85. A fine boat. She was built for owners who cruise far "
               "from marinas. Her hull is bare and strong. Number two, Dirona. A quiet boat. She crossed the ocean with a hum.")
        RES = [(1, "The open sea", "Open sea at dawn", ["open sea swell dawn"]),
               (2, "She was built", "Explorer cruising far from marinas", ["Arksen 85 cruising remote"]),
               (3, "Her hull is", "Bare aluminium hull", ["Arksen 85 aluminium hull"]),
               (4, "She crossed the", "Trawler crossing the ocean", ["Dirona Nordhavn 52 ocean"])]
        project("el-src", TES, RES, "", channel="Boat A", finished_days=40, review={"misses.json": []},
                plan_extra={"list": lst34(W(TES), (("one", "Arksen 85"), ("two", "Dirona Nordhavn 52")))},
                entries={"1": yt("elSea000001", "Calm Ocean Swell at Dawn", "Sea Cam", 5, 11,
                                 clip("el-src", 1, "ship pushing pack ice dawn swell open sea")),
                         "2": yt("elArk000002", "Inside the 89ft Yacht Built for Endless Oceans", "NeoN Cam", 5, 11,
                                 clip("el-src", 2, LOOK)),
                         "3": yt("elArk000003", "Arksen 85 on technical sea trials", "Arksen Yard", 5, 11,
                                 clip("el-src", 3, LOOK + " bare")),
                         "4": yt("elNord00004", "Nordhavn 52 Video Tour", "Trawler Cam", 5, 11, clip("el-src", 4, LOOK + " trawler"))})
        edit_plan("el-src", ents34({2: "Arksen 85", 3: "Arksen 85", 4: "Dirona Nordhavn 52"}))
        project("el-topic", "Long range explorers cross whole oceans in comfort. The deck of Turmoil is long and wide.",
                [(1, "Long range explorers", "Long-range explorer crossing open ocean", ["long range explorer ocean"]),
                 (2, "The deck of", "Expedition deck walkthrough", ["Turmoil deck walkthrough"])], "Explorer yachts",
                channel="Boat T", finished_days=40, review={"misses.json": []}, plan_extra={"topic": True},
                entries={"1": yt("elTop000001", "Arksen 85: The British-Built Explorer with Incredible 7,000 Mile Range", "Neon Cab",
                                 5, 11, clip("el-topic", 1, LOOK)),
                         "2": yt("elTop000002", "Expedition Deck Walkthrough", "Deck Cam", 5, 11,
                                 clip("el-topic", 2, LOOK + " walkthrough"))})
        project("el-solo", "The owner checks the lines at the dock.",
                [(1, "The owner", "Owner checking mooring lines", ["owner mooring lines dock"])], "Arksen 85", channel="Boat S",
                finished_days=40, review={"misses.json": []},
                entries={"1": yt("elSolo00001", "Dockside Morning Routine", "Dock Cam", 5, 11,
                                 clip("el-solo", 1, LOOK + " owner mooring"))})
        project("el-zod", "Her Zodiac boats launch at the glacier.",
                [(1, "Her Zodiac", "Zodiac boats launching at a glacier", ["Zodiac launch glacier"])], "Arksen 85", channel="Boat S",
                finished_days=40, review={"misses.json": []},
                entries={"1": yt("elZod000001", "Zodiac Launch at the Glacier", "Dock Cam", 5, 11, clip("el-zod", 1, LOOK))})
        quiet(SL.backfill)
        r34 = [item_of("el-src", 2), item_of("el-src", 3), item_of("el-src", 4), item_of("el-src", 1), item_of("el-topic", 1),
               item_of("el-topic", 2), item_of("el-solo", 1), item_of("el-zod", 1)]
        A1, A2, A3, G1, T1, T2, S1, Z1 = ((r_ or {}).get("id") for r_ in r34)
        ok(all(r34) and [r_.get("about") for r_ in r34] == ["Arksen 85", "Arksen 85", "Dirona Nordhavn 52", "", "", "", "Arksen 85",
                                                           "Arksen 85"]
           and json.loads((r34[5] or {}).get("names") or "[]") == ["turmoil"],
           f"ingest stores what each row is about: its shot's list entry in a top list, the one subject of a one-subject video, "
           f"nothing for the intro / a topic explainer ({[(r_ or {}).get('about') for r_ in r34]})")
        # the new video: a top list - Hanse Explorer (its lines say 'she'), then Arksen 85 and Turmoil
        TNW = ("The open sea rolls under a pale dawn. Number one, Hanse Explorer. A rare ship. She launches her zodiac at the "
               "glacier. She pushes through the pack ice. Unlike the Arksen 85, she carries a helideck. Number two, Arksen 85. A fine "
               "boat. She was built for owners who cruise far from marinas. Number three, Turmoil. A long hull. Her deck is long and "
               "wide.")
        RNW = [(1, "The open sea", "Open sea at dawn", ["open sea swell dawn"]),
               (2, "She launches her", "Zodiac launching at a glacier", ["Hanse Explorer zodiac glacier"]),
               (3, "She pushes through", "Ship pushing through pack ice", ["Hanse Explorer pack ice"]),
               (4, "Unlike the Arksen", "Helideck on an explorer ship", ["Arksen 85 helideck"]),
               (5, "She was built", "Explorer cruising far from marinas", ["Arksen 85 cruising far"]),
               (6, "Her deck is", "Long deck of an expedition ship", ["Turmoil deck"])]
        LNW = lst34(W(TNW), (("one", "Hanse Explorer"), ("two", "Arksen 85"), ("three", "Turmoil")))
        for sl_ in ("el-new", "el-tier", "el-fill", "el-round"):
            project(sl_, TNW, RNW, "", channel="Deep Blue", status="running", out=False, plan_extra={"list": LNW})
            edit_plan(sl_, ents34({2: "Hanse Explorer", 3: "Hanse Explorer", 4: "Hanse Explorer", 5: "Arksen 85", 6: "Turmoil"}))
        wrong = {"a1 (its stored entry only)": A1, "a2 (title + entry)": A2, "a3 (another entry, Dirona)": A3,
                 "t1 (named in its title only)": T1, "t2 (named in its names only)": T2, "s1 (a one-subject video's row)": S1,
                 "z1 (a one-subject video's row, naming Zodiac)": Z1}
        w2 = {k: refused("el-new", 2, rid) or "" for k, rid in wrong.items()}
        ok(all(v.startswith("another entry's subject: the row shows ") and v.endswith(", this shot is about Hanse Explorer")
               for v in w2.values())
           and "shows Arksen 85," in w2["a1 (its stored entry only)"] and "shows Dirona Nordhavn 52," in w2["a3 (another entry, Dirona)"]
           and "shows Arksen 85," in w2["t1 (named in its title only)"] and "shows Turmoil," in w2["t2 (named in its names only)"],
           f"a Hanse Explorer line that says 'she': every row of another entry / another named boat is refused - by its stored entry, "
           f"its title, its names or its video's one subject: {w2}")
        SL._lock_why = lambda *a, **k: None
        try:
            acc2 = dict(accepted("el-new", 2))
        finally:
            SL._lock_why = keep_lw34
        ok(all((acc2.get(rid) or 0) >= 0.6 for rid in wrong.values()),
           f"...proof: without the lock every one of them passed every other rule at a high picture score (the boat test's wrong "
           f"boats): {sorted((rid, acc2.get(rid)) for rid in wrong.values())}")
        ok(G1 in dict(accepted("el-new", 3)) and G1 in dict(accepted("el-new", 1)),
           "a row that names nothing (an open-sea swell) stays usable on any shot: a Hanse Explorer line, the intro")
        ok(T1 in dict(accepted("el-new", 4)) and A2 in dict(accepted("el-new", 4)),
           "a Hanse Explorer line that NAMES the Arksen 85 ('Unlike the Arksen 85, she ...') takes the Arksen 85 rows that name it")
        w5 = refused("el-new", 5, A3) or ""
        ok(A1 in dict(accepted("el-new", 5)) and S1 in dict(accepted("el-new", 5))
           and w5 == "another entry's subject: the row shows Dirona Nordhavn 52, this shot is about Arksen 85",
           f"the Arksen 85 entry's own lines take that entry's rows (its stored entry, a one-subject video of it), never the Dirona "
           f"row: {w5}")
        ok(T2 in dict(accepted("el-new", 6)), "the Turmoil entry's line takes the row whose words name Turmoil")
        w1 = refused("el-new", 1, A1) or ""
        ok(w1.startswith("a named subject: the row shows Arksen 85") and "belongs to no entry" in w1,
           f"the intro (a shot of no entry) takes no named row - only rows that name nothing: {w1}")
        pse = {"list": [{"t": 0, "name": "Hanse Explorer"}],
               "shots": [{"id": 1, "start": 0.0, "entry": "Hanse Explorer", "must_show": "ice", "queries": ["Hanse Explorer ice"]},
                         {"id": 9, "start": 2.5, "must_show": "ice", "queries": ["Hanse Explorer ice"]},
                         {"id": 2, "start": 5.0, "must_show": "dock", "queries": ["dock"]}]}
        ok(SL.shot_entry(pse, pse["shots"][1]) == "Hanse Explorer" and SL.shot_entry(pse, pse["shots"][2]) == ""
           and SL.shot_entry(dict(pse, list=None), pse["shots"][0]) == "",
           "shot_entry: a piece fill cut off a long shot (no entry, the same words) is its parent's; another shot of no entry names "
           "none; a plan with no list has no entries")

        # the rows from before the column: read from their source project's plan.json, stored by the background step
        def set_about(rid, v):
            c_ = sqlite3.connect(os.path.join(LIBD, "index.db"))
            try:
                c_.execute("UPDATE items SET about=? WHERE id=?", (v, rid))
                c_.commit()
            finally:
                c_.close()
        set_about(A1, None)
        wl34 = refused("el-new", 2, A1) or ""
        n_up = SL.about_pass(say=lambda m: None)
        ok(wl34.startswith("another entry's subject: the row shows Arksen 85") and n_up >= 1
           and (item(A1) or {}).get("about") == "Arksen 85",
           f"a row stored before the column (about NULL) reads its entry from its source project's plan.json - the background "
           f"step's about_pass stores it ({n_up} row(s)): {wl34}")
        set_about(S1, None)
        solo = os.path.join(PJ, "el-solo")
        os.rename(solo, solo + "-gone")
        try:
            wg34 = refused("el-new", 2, S1) or ""
            n_g = SL.about_pass(say=lambda m: None)
            ab_g = (item(S1) or {}).get("about")
        finally:
            os.rename(solo + "-gone", solo)
        ok("the row shows Arksen 85," in wg34 and n_g == 0 and ab_g is None,
           f"...its project gone: the stored subject stands in (never less careful) and the row stays unread: {wg34}")
        SL.about_pass(say=lambda m: None)
        old34 = os.path.join(TMP, "lib34old")
        os.makedirs(old34)
        c_ = sqlite3.connect(os.path.join(old34, "index.db"))
        c_.executescript(SL.SCHEMA.replace(", about TEXT);", ");"))
        c_.close()
        keep_lib34 = SL.LIB
        SL.LIB = old34
        try:
            with contextlib.closing(SL._db()) as c_:
                cols34 = {r_[1] for r_ in c_.execute("PRAGMA table_info(items)")}
        finally:
            SL.LIB = keep_lib34
        ok("about" in cols34 and "about TEXT" in SL.SCHEMA,
           "a library made before the column gets it at its first open (ALTER TABLE, NULL = not read yet)")

        # the redo tier, fill / hardmiss and the first fetch's round all judge through it
        cxt = SL._cx(os.path.join("projects", "el-tier"), jr(os.path.join(PJ, "el-tier", "plan.json")), "el-tier")
        cxt.slug, cxt.root, cxt.reg = "el-tier", os.path.join("projects", "el-tier"), {}
        cxt.claims = F.Claims({}, {str(s_["id"]): s_.get("start", 0) for s_ in cxt.plan["shots"]}, root=cxt.root)
        cxt.media = os.path.join("projects", "el-tier", "media")
        os.makedirs(cxt.media, exist_ok=True)
        trt = SL.tier(cxt)
        sht = {s_["id"]: s_ for s_ in cxt.plan["shots"]}
        gt2 = trt.pick(cxt, 1, sht[2], lambda m: None, None) if trt else None
        gt3 = trt.pick(cxt, 2, sht[3], lambda m: None, None) if trt else None
        ok(trt is not None and (gt2 or {}).get("lib") not in wrong.values() and gt3 and gt3.get("lib") not in wrong.values(),
           f"the redo tier: a Hanse Explorer redo shot never takes another entry's row ({(gt2 or {}).get('lib')}), a row that "
           f"names nothing it may ({(gt3 or {}).get('lib')}; the swell is #{G1})")
        plf = jr(os.path.join(PJ, "el-fill", "plan.json"))
        flf = SL.Fill("el-fill", os.path.join("projects", "el-fill"), plf, {})
        shf = {s_["id"]: s_ for s_ in plf["shots"]}
        pf2 = flf.pick(shf[2], 3.0) if flf.ok else None
        pf3 = flf.pick(shf[3], 3.0) if flf.ok else None
        ok(flf.ok and (pf2 is None or pf2[0].get("lib") not in wrong.values()) and pf3 and pf3[0].get("lib") not in wrong.values(),
           f"fill / hardmiss: the same ({pf2 and pf2[0].get('lib')}, {pf3 and pf3[0].get('lib')})")
        fr34, fo34 = quiet(SL.fetch_round, "el-round")
        lib34 = {int(k): v.get("lib") for k, v in jr(os.path.join(PJ, "el-round", "sources.json")).items()
                 if isinstance(v, dict) and v.get("lib")}
        named34 = set(wrong.values())
        ok(fr34 and not ({lib34.get(1), lib34.get(2), lib34.get(3)} & named34) and lib34.get(1) == G1
           and lib34.get(5) in (A1, A2, S1, T1) and lib34.get(6) == T2 and lib34.get(4) in (None, A2, T1),
           f"the first fetch's round: no named row on the intro / the Hanse Explorer lines that say 'she', each entry's line its own "
           f"entry's row ({lib34})")

        # a video about ONE subject: another named subject never fills a line that does not name it - the subject lock extended
        project("el-he", "Her Zodiac boats launch at the glacier. The crew waits on the ice.",
                [(1, "Her Zodiac", "Zodiac boats launching at a glacier", ["Zodiac launch glacier"]),
                 (2, "The crew", "Crew waiting on the ice", ["crew waiting ice"])], "Hanse Explorer", channel="Deep Blue",
                status="running", out=False)
        wz = refused("el-he", 1, Z1) or ""
        SL._lock_why = lambda *a, **k: None
        try:
            z_old = Z1 in dict(accepted("el-he", 1))
        finally:
            SL._lock_why = keep_lw34
        ok(wz.startswith("the subject lock: the row shows Arksen 85, this video is about Hanse Explorer") and z_old,
           f"a video about ONE subject: a line that names its own thing ('Her Zodiac boats ...') never takes a clip kept in a video "
           f"about ANOTHER boat (proof: before, it passed - the row names Zodiac too): {wz}")
        w3b = refused("el-he", 2, Z1) or ""
        ok("subject lock" in w3b, f"...and a line that names nothing: {w3b}")
        project("el-none", "Her Zodiac boats launch at the glacier.",
                [(1, "Her Zodiac", "Zodiac boats launching at a glacier", ["Zodiac launch glacier"])], "", channel="Deep Blue",
                status="running", out=False)
        ok(Z1 in dict(accepted("el-none", 1)),
           "a video with NO subject ('--subject none', no list): no subject lock - the same row is judged by the other rules only")

        # the review: each batch prompt carries the shot's entry (round 1, the 2nd look's few shots, a headless one)
        pln = jr(os.path.join(PJ, "el-new", "plan.json"))
        pr34 = RV._prompt("el-new", pln, "b1", [1, 2, 3, 4, 5, 6], ["sheet_1.jpg"])
        pr34b = RV._prompt("el-new", pln, "b2", [3, 6], ["sheet_2.jpg"], headless=True)
        ln34 = re.findall(r"^- shot (\d+): ENTRY (.+)$", pr34, re.M)
        pl_plain = {k: v for k, v in pln.items() if k != "list"}
        plain = RV._prompt("el-new", pl_plain, "b1", [1, 2, 3, 4, 5, 6], ["sheet_1.jpg"])
        ok("TOP LIST" in pr34 and "is a hard miss (another named subject)" in pr34
           and ln34 == [("2", "Hanse Explorer"), ("3", "Hanse Explorer"), ("4", "Hanse Explorer"), ("5", "Arksen 85"),
                        ("6", "Turmoil")]
           and re.findall(r"^- shot (\d+): ENTRY", pr34b, re.M) == ["3", "6"] and "TOP LIST" not in plain
           and len(pr34) - len(plain) < len(RV.RULES_LIST) + 6 * 40,
           f"the review's batch prompt carries each shot's entry - one short line a shot, none for the intro; another video's "
           f"prompt as before ({ln34})")
        # review fill's 2nd cut of a long shot keeps its list entry (the boat test's shot 47 lost it)
        TSP = ("Number one, Hanse Explorer. She pushes through the pack ice for hours and hours while the crew watches from the bridge "
               "in silence. She reaches the floe edge. She turns for home.")
        project("el-split", TSP, [(1, "She pushes through", "Ship pushing through pack ice", ["Hanse Explorer pack ice"]),
                                  (2, "She reaches the", "Ship at the floe edge", ["Hanse Explorer floe edge"]),
                                  (3, "She turns for", "Ship turning for home", ["Hanse Explorer turning home"])], "",
                channel="Deep Blue", status="running", out=False, plan_extra={"list": lst34(W(TSP), (("one", "Hanse Explorer"),))},
                entries={"1": {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0},
                         "2": yt("elSpl000002", "Hanse Explorer in the pack ice", "Ice Cam", 5, 11, clip("el-split", 2, "pack ice")),
                         "3": yt("elSpl000003", "Hanse Explorer pack ice crossing", "Ice Cam Two", 5, 11,
                                 clip("el-split", 3, "pack ice crossing"))})
        edit_plan("el-split", ents34({1: "Hanse Explorer", 2: "Hanse Explorer", 3: "Hanse Explorer"}))

        class _Probe:
            stdout, returncode = "30", 0
        keep_run, keep_ff = RV.subprocess.run, RV._ff
        RV.subprocess.run, RV._ff = (lambda *a, **k: _Probe()), (lambda: "")   # (fill asks ffprobe each pool clip's length)
        try:
            quiet(RV.fill, "el-split", [1])
        finally:
            RV.subprocess.run, RV._ff = keep_run, keep_ff
        psp = jr(os.path.join(PJ, "el-split", "plan.json"))
        piece = [s_ for s_ in psp["shots"] if s_["id"] not in (1, 2, 3)]
        ok(len(piece) == 1 and piece[0].get("entry") == "Hanse Explorer" and SL.shot_entry(psp, piece[0]) == "Hanse Explorer",
           f"review fill cuts a long Hanse Explorer shot in two: the 2nd cut keeps its entry ({[(s_['id'], s_.get('entry')) for s_ in piece]})")

        # plan_gemini.finish (plan_agents merge) with --subject none: an empty subject is NO subject
        from studio import plan_gemini as PG34
        pgd = os.path.join(PJ, "pg-none")
        os.makedirs(pgd, exist_ok=True)
        wpg = W("Number nine, Hanse Explorer sails north. Number eight, Northabout crosses the ice. Number six, Ragnar breaks the floes.")
        jw(os.path.join(pgd, "words.json"), {"duration": wpg[-1]["e"] + 0.5, "words": wpg})
        jw(os.path.join(pgd, "job.json"), {"slug": "pg-none", "status": "waiting", "options": {}})

        def fin34(subject):
            lg_ = []
            with contextlib.redirect_stdout(io.StringIO()):
                P_ = PG34.prepare("pg-none", None, subject, log=lg_.append)
                sh_ = [{"start": s_["s"], "kind": "video", "queries": [q_], "must_show": q_, "overlays": []}
                       for s_, q_ in zip(P_["sents"], ["Hanse Explorer sailing North", "Northabout Arctic crossing",
                                                       "Ragnar Icon Yachts floes"])]
                return PG34.finish("pg-none", P_, sh_, log=lg_.append), lg_
        pn34, ln_n = fin34("")
        ps34, ln_s = fin34("Hanse Explorer")
        ok(pn34.get("any_license_by") == "named lines" and not any("is a named subject" in x for x in ln_n)
           and any("of the lines name a real thing" in x for x in ln_n) and not any("films first" in x for x in ln_n)
           and ps34.get("any_license_by") == "named subject" and any("'Hanse Explorer' is a named subject" in x for x in ln_s),
           "plan_agents merge --subject none: never \"'' is a named subject\" - the lines name real things (a top list): every "
           "licence, said as such; a named subject as before")
    finally:
        SL._lock_why = keep_lw34
        SL.set_setting("reuse_days", 30)
        set_need(None)

    # ================================================================ 35. stage 6, round 2 (the 11-16 verifier's findings)
    print("35. stage 6 round 2: what a clip SHOWS - its title first (a lone name, a code model, a yard), then its line's names, then "
          "its entry unless the title is scenery / a place; review fill's own pool; a lower-case voice-over; a category subject; a "
          "countdown heading the plan's list missed ('7. Polar Bound')")
    set_need(1)
    SL.set_setting("reuse_days", 0)
    keep_lw35, keep_why35 = SL._lock_why, SL.PoolLock.why
    try:
        ok(SL._models("Sanlorenzo SX88 full walkthrough") == [("sanlorenzo sx88", "Sanlorenzo SX88")]
           and SL._models("Princess Y85 sea trial") == [("princess y85", "Princess Y85")]
           and SL._models("Benetti Oasis 40M at anchor") == [("oasis 40m", "Oasis 40M")]
           and not SL._models("RAGNAR, 68m former offshore tugboat") and not SL._models("Svalbard in 4K")
           and not SL._models("DJI Mavic 3 drone - 550 miles Offshore") and not SL._models("Sailing Florence Ep.212 EP213"),
           "a code model after its make ('Sanlorenzo SX88', 'Princess Y85') and a length in capital M ('Benetti Oasis 40M') are "
           "models - never '68m former tugboat' (a size), 4K, 'Mavic 3', '550 miles' or an episode")
        LP = {"list": [{"t": 0, "name": "Hanse Explorer"}, {"t": 9, "name": "Northabout"}, {"t": 20, "name": "Ragnar"}]}

        def sh(title, ms="Explorer yacht at sea", names=(), about="", places=(), line=""):
            return SL.shows(LP, title, ms, list(names), about, list(places), line)
        named35 = [
            (sh("LATITUDE | Exploring the Arctic with Captain Sean", "Yacht crew watching Arctic ice from bridge"), ["Latitude"]),
            (sh("A bird's-eye view inside the Latitude Yachts shipyard", "Steel expedition yacht hull in a shipyard", ["latitude"]),
             ["Latitude"]),
            (sh("Alioth - The Northwest Passage - 2019 (Sound issue fixed)", "Expedition yacht in Arctic ice", ["northwest", "passage"]),
             ["Alioth"]),
            (sh("Northwest Passage 2019", "Explorer yacht in Arctic ice", ["alioth"]), ["Alioth"]),
            (sh("Sanlorenzo SX88 full walkthrough"), ["Sanlorenzo SX88"]),
            (sh("Benetti Oasis 40M at anchor"), ["Oasis 40M"]),
            (sh("Alioth - The Northwest Passage - 2019", "Latitude yacht in Northwest Passage ice", about="Latitude"), ["Alioth"]),
            (sh("Icon Yachts' converted explorer yacht Ragnar", "Ragnar, 68 meter explorer by Icon Yachts", ["icon", "yachts"], "Ragnar",
                line="The Dutch yard icon yachts spent two years on her."), ["Ragnar", "Icon"]),
            (sh("Inside the 89ft Yacht Built for Endless Oceans", "Unpainted aluminium workboat-style hull", about="Arksen 85"),
             ["Arksen 85"]),
            (sh("Dockside Morning Routine", "Owner checking mooring lines", about="Arksen 85"), ["Arksen 85"])]
        ok([g for g, _w in named35] == [w for _g, w in named35],
           f"a clip SHOWS what its title names (a lone name as its head - 'LATITUDE | ...', 'Alioth - ...' -, a yard, a code model; "
           f"the title wins over the line it was kept for: Alioth kept for a Latitude line shows Alioth), else its line's names of "
           f"a thing ('alioth' on an explorer-yacht line), else its entry - 'Inside the 89ft Yacht', 'Dockside Morning Routine' "
           f"({[g for g, _w in named35]})")
        free35 = [
            sh("Svalbard in 4K | Calming Cinematic Arctic Drone Footage", "Svalbard coast seen from yacht", ["svalbard"], "Latitude"),
            sh("Sailing Lofoten in Norway – Sailing Florence Ep.212", "Nordhavn trawler yacht in Lofoten Islands, Norway", ["norway"],
               "Dirona Nordhavn 52", [["Norway", []]]),
            sh("DJI Mavic 3 drone Northwest Passage, Weber Arctic, Somerset Island, Nunavut, Canada, 2023-07-21",
               "Belcher Strait and Amundsen route, Arctic Canada", ["amundsen"], "Latitude", [["Arctic", []], ["Canada", []]]),
            sh("Portrush : we visited this Northern Ireland seaside town and was surprised!", "Portrush harbour, Northern Ireland",
               ["alaska", "ireland", "rush"], "", [["Port Rush", []], ["Northern Ireland", []]]),
            sh("Inside the 89ft Yacht Built for Endless Oceans", "Yacht cruising along a coastline"),
            sh("Svalbard Expedition: Polar Bears", "Polar charter ship with guests", ["polar"], line="She was built for polar charters.")]
        ok(free35 == [[]] * len(free35),
           f"...and a clip of scenery / a place names nothing, whatever line it was kept for: the Svalbard drone (a Latitude line), "
           f"the Lofoten sailing film (a Dirona line), the Mavic 3 drone over the Northwest Passage, Portrush (its line's 'Port "
           f"Rush'), a yacht of an intro line, a word its line says in lower case ('polar charters') ({free35})")
        ok(SL.about_of({"subject": "explorer yachts"}, {"id": 1}) == "" and SL.about_of({"subject": "Hanse Explorer"}, {"id": 1})
           == "Hanse Explorer" and SL._things({"about": "explorer yachts", "title": "Explorer yacht pushing through sea ice",
                                               "must_show": "Explorer yacht in sea ice"}, {"memo": {}}, LP) == [],
           "a one-subject video whose subject is a category ('explorer yachts', no capital) stores no entry / subject - and one "
           "stored as such shows nothing (the verifier's row was refused on every entry line)")

        # the round (rd.why: the first fetch's round, the redo tier, fill, search all judge through it) on in-memory rows
        with contextlib.closing(SL._db()) as c_:
            base35 = next(r_ for r_ in SL._rows(c_) if r_["id"] == G1)
        base35.pop("_ev", None)

        def row35(i, title, ms="Explorer yacht at sea", names=(), about="", places=(), line="The ocean is wide."):
            r_ = dict(base35)
            r_.update(id=9000 + i, title=title, must_show=ms, names=list(names), about=about, subject="", project="gone35", shot=1,
                      src_id=f"r35v{i:07d}", channel=f"Chan35 {i}", places=[list(p) for p in places], species=[], head="",
                      url=f"https://example.invalid/35/{i}", dhash=None, refused_for=[], line=line)
            r_.pop("_ev", None)
            return r_
        rds35 = {}

        def why35(slug, sid, r_, lock=True):
            if slug not in rds35:
                rds35[slug] = quiet(SL._Round, slug)[0]
            rd_ = rds35[slug]
            shot_ = next(s_ for s_ in rd_.plan["shots"] if s_["id"] == sid)
            r_ = dict(r_)
            r_.pop("_ev", None)
            if lock:
                return rd_.why(shot_, r_)
            SL._lock_why = lambda *a, **k: None
            try:
                return rd_.why(shot_, r_)
            finally:
                SL._lock_why = keep_lw35
        RW = {"latitude": row35(1, "LATITUDE | Exploring the Arctic with Captain Sean", "Yacht crew watching Arctic ice from bridge"),
              "yard": row35(2, "A bird's-eye view inside the Latitude Yachts shipyard", "Steel expedition yacht hull in a shipyard",
                            ["latitude"]),
              "alioth": row35(3, "Alioth - The Northwest Passage - 2019 (Sound issue fixed)", "Expedition yacht in Arctic ice"),
              "names": row35(4, "Northwest Passage 2019", "Explorer yacht in Arctic ice", ["alioth"]),
              "sx88": row35(5, "Sanlorenzo SX88 full walkthrough"), "oasis": row35(6, "Benetti Oasis 40M at anchor")}
        w35 = {k: why35("el-new", 2, r_) or "" for k, r_ in RW.items()}
        p35 = {k: why35("el-new", 2, r_, lock=False) for k, r_ in RW.items()}
        ok(all(v.startswith("another entry's subject: the row shows ") and v.endswith("this shot is about Hanse Explorer")
               for v in w35.values()) and all(v is None for v in p35.values())
           and "shows Latitude," in w35["latitude"] and "shows Alioth," in w35["names"] and "shows Sanlorenzo SX88," in w35["sx88"],
           f"rows that name ANOTHER boat with no entry stored (a topic video's / an intro's) are refused on a Hanse Explorer 'she' "
           f"line - by a lone name, a yard, its line's names, a code model (proof: each passed without the lock): {w35}")
        G35 = {"svalbard": row35(11, "Svalbard in 4K | Calming Cinematic Arctic Drone Footage", "Svalbard coast seen from yacht",
                                 ["svalbard"], "Latitude"),
               "lofoten": row35(12, "Sailing Lofoten in Norway – Sailing Florence Ep.212",
                                "Nordhavn trawler yacht in Lofoten Islands, Norway", ["norway"], "Dirona Nordhavn 52",
                                [["Norway", []]]),
               "mavic": row35(13, "DJI Mavic 3 drone Northwest Passage, Weber Arctic, Somerset Island, Nunavut, Canada",
                              "Belcher Strait and Amundsen route, Arctic Canada", ["amundsen"], "Latitude", [["Canada", []]])}
        g35 = {k: [why35(sl_, sid_, r_) for sl_, sid_ in (("el-new", 2), ("el-new", 5), ("el-new", 1))] for k, r_ in G35.items()}
        # (the boat re-test, 2026-11-17 - section 37: a scenery row whose line wanted a boat - "seen from yacht", a sailing film -
        # shows a boat it does not name, an UNKNOWN boat: never on a line about a named boat; scenery with no boat in it stays
        # usable on every line)
        ok(g35["mavic"] == [None, None, None]
           and all(v[2] is None and all(str(w).startswith("an unknown boat") for w in v[:2])
                   for k, v in g35.items() if k != "mavic"),
           f"...a row of scenery names nothing: the Mavic 3 drone (no boat in it) stays usable on EVERY line - a Hanse Explorer "
           f"line, an Arksen 85 line, the intro; the Svalbard drone kept 'from yacht' and the Lofoten sailing film show a boat "
           f"they do not name - the intro only {g35}")
        lw35 = why35("el-new", 4, row35(21, "Arksen 85 sea trials at speed")) is None
        ok(lw35 and why35("el-new", 2, row35(22, "Arksen 85 sea trials at speed")),
           "the 'Unlike the Arksen 85, she ...' line still takes an Arksen 85 row; a 'she' line never")

        # a lower-case voice-over: 'unlike the arksen 85, she ...' names it (and a name said with its number in any voice-over)
        TLW = "number one, hanse explorer. unlike the arksen 85, she carries a dive center. she pushes into the ice."
        wlw = W(TLW)
        project("el-lower", TLW, [(1, "number one,", "Hanse Explorer expedition ship", ["Hanse Explorer ship"]),
                                  (2, "unlike the", "Dive center on an expedition ship", ["dive center expedition ship"]),
                                  (3, "she pushes", "Ship pushing into ice", ["ship pushing into ice"])], "", channel="Deep Blue",
                status="running", out=False, plan_extra={"list": [{"t": 0.0, "name": "Hanse Explorer"}]})
        edit_plan("el-lower", ents34({1: "Hanse Explorer", 2: "Hanse Explorer", 3: "Hanse Explorer"}))
        TMX = "Number one, Hanse Explorer. Unlike the arksen 85, she carries a dive center. Explorers love high latitudes."
        project("el-mixed", TMX, [(1, "Number one,", "Hanse Explorer expedition ship", ["Hanse Explorer ship"]),
                                  (2, "Unlike the", "Dive center on an expedition ship", ["dive center expedition ship"]),
                                  (3, "Explorers love", "Calm fjord in high latitudes", ["calm fjord high latitudes"])], "",
                channel="Deep Blue", status="running", out=False, plan_extra={"list": [{"t": 0.0, "name": "Hanse Explorer"}]})
        edit_plan("el-mixed", ents34({1: "Hanse Explorer", 2: "Hanse Explorer", 3: "Hanse Explorer"}))
        ark = row35(31, "THIS Is The ARKSEN 85! Liveaboard Explorer Yacht!", "Mamaluna explorer yacht sailing", about="Arksen 85")
        lat = row35(32, "LATITUDE | Exploring the Arctic", "Yacht crew watching Arctic ice", about="Latitude")
        ok(why35("el-lower", 2, ark) is None and (why35("el-lower", 3, ark) or "").startswith("another entry's subject")
           and why35("el-mixed", 2, ark) is None and (why35("el-mixed", 3, lat) or "").startswith("another entry's subject"),
           "a voice-over in lower case names the Arksen 85 by its words ('unlike the arksen 85, she ...'), and so does a name said "
           "with its number in any voice-over - 'high latitudes' still never names the yacht Latitude")

        # a countdown heading the plan's list missed: '2. Polar Bound' with no 'Number' (the boat test's run B: 13 lines of Polar
        # Bound were labelled Northabout) - list mode reads it now; a plan made before it: those shots belong to no entry
        from studio import listheads as LH, plan_gemini as PG35
        TPB = ("Number four, Hanse Explorer. She is a polar ship. Number three, Northabout. She is a small cutter. 2. Polar Bound. "
               "She sails alone through the ice. Number one, Ragnar. She was a tug.")
        wpb = W(TPB)
        RPB = [(1, "Number four,", "Hanse Explorer polar ship", ["Hanse Explorer ship"]),
               (2, "Number three,", "Northabout aluminium cutter", ["Northabout cutter"]),
               (3, "2. Polar", "Polar Bound motor yacht", ["Polar Bound yacht"]),
               (4, "She sails alone", "Small boat alone in the ice", ["small boat alone in ice"]),
               (5, "Number one,", "Ragnar explorer yacht", ["Ragnar yacht"])]
        old_list = [{"t": at(wpb, "Number four,"), "name": "Hanse Explorer"}, {"t": at(wpb, "Number three,"), "name": "Northabout"},
                    {"t": at(wpb, "Number one,"), "name": "Ragnar"}]
        project("el-stale", TPB, RPB, "", channel="Deep Blue", status="running", out=False, plan_extra={"list": old_list})
        edit_plan("el-stale", ents34({1: "Hanse Explorer", 2: "Northabout", 3: "Northabout", 4: "Northabout", 5: "Ragnar"}))
        pls = jr(os.path.join(PJ, "el-stale", "plan.json"))
        heads35 = [(n, wpb[i]["w"]) for i, n, _a in LH.heads([x["w"] for x in wpb])]
        ok(heads35 == [(4, "Number"), (3, "Number"), (2, "2."), (1, "Number")]
           and [nm for _t, nm in PG35.list_entries(wpb)] == ["Hanse Explorer", "Northabout", "Polar Bound", "Ragnar"]
           and not LH.heads("In 2012, she left. It costs 5. That is a lot.".split())
           and SL.stale_shots(pls, wpb) == {3, 4},
           f"list mode reads a bare heading that continues the countdown ('2. Polar Bound' between 'Number three' and 'Number "
           f"one') - never a number inside a sentence; a plan made before it: its shots 3-4 are stale ({heads35})")
        nab = row35(41, "Northabout", "Northabout aluminium sailing yacht", ["northabout"], "Northabout")
        ws4 = why35("el-stale", 4, nab) or ""
        ok(ws4.startswith("a named subject: the row shows Northabout") and why35("el-stale", 2, nab) is None
           and why35("el-stale", 4, G35["svalbard"]) is None,
           f"...the entry lock: the Northabout row never on Polar Bound's 'She sails alone' line labelled Northabout (it is a shot "
           f"of no entry now), on Northabout's own line it is; a scenery row on any: {ws4}")
        pr35 = RV._prompt("el-stale", pls, "b1", [1, 2, 3, 4, 5], ["sheet_1.jpg"])
        ok(re.findall(r"^- shot (\d+): ENTRY (.+)$", pr35, re.M) == [("1", "Hanse Explorer"), ("2", "Northabout"), ("5", "Ragnar")]
           and "the line's own words always win" in pr35,
           "...the review's batch prompt gives those shots no ENTRY line (the line alone judges them) - and says the line's own "
           "words win")
        pl2 = jr(os.path.join(PJ, "el-stale", "plan.json"))
        for s_ in pl2["shots"]:
            s_.pop("entry", None)
        pl2.pop("list", None)
        PG35.apply_list(pl2, wpb, log=lambda *a: None)
        ok([s_.get("entry") for s_ in sorted(pl2["shots"], key=lambda x: x["start"])]
           == ["Hanse Explorer", "Northabout", "Polar Bound", "Polar Bound", "Ragnar"] and not SL.stale_shots(pl2, wpb),
           "...and planned again, the video has its 4 entries: shots 3-4 are Polar Bound's")

        # review fill's OWN pool (the video's clips lent to other shots - live for every member): never another entry's boat
        TPO = ("Number one, Hanse Explorer. She pushes through the pack ice. She rides out the storm in the pack ice. Number two, "
               "Arksen 85. She crosses the pack ice fast. Her hull is bare. Number three, Ragnar. She was a tug in the pack ice.")
        wpo = W(TPO)
        RPO = [(1, "Number one,", "Hanse Explorer expedition ship", ["Hanse Explorer ship"]),
               (2, "She pushes through", "Ship pushing through pack ice", ["Hanse Explorer pack ice", "explorer yacht endless oceans"]),
               (3, "She rides out", "Ship in a storm in pack ice", ["Hanse Explorer storm pack ice"]),
               (4, "Number two,", "Arksen 85 explorer yacht", ["Arksen 85 yacht"]),
               (5, "She crosses the", "Yacht crossing pack ice", ["Arksen 85 pack ice"]),
               (6, "Her hull is", "Bare aluminium hull", ["Arksen 85 hull"]),
               (7, "Number three,", "Ragnar explorer yacht", ["Ragnar yacht"]),
               (8, "She was a", "Tug in the pack ice", ["Ragnar tug pack ice"])]
        lpo = [{"t": at(wpo, "Number one,"), "name": "Hanse Explorer"}, {"t": at(wpo, "Number two,"), "name": "Arksen 85"},
               {"t": at(wpo, "Number three,"), "name": "Ragnar"}]
        uid35 = SL.lib_uid()
        a1r = item(A1) or {}

        def pool35(slug, keep=None):
            ents = {"1": yt(f"{slug[:4]}Han01", "Hanse Explorer in the pack ice", "Ice Cam", 5, 11, clip(slug, 1, "pack ice ship")),
                    "2": {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0},
                    "3": dict(yt(a1r.get("src_id") or "elArk000002", a1r.get("title") or "", "NeoN Cam", 5, 11,
                                 clip(slug, 3, "pack ice yacht oceans")), lib=A1, lib_uid=uid35, lib_from="el-src"),
                    "5": yt(f"{slug[:4]}Ark05", "Arksen 85 crossing the pack ice", "Arksen Yard", 5, 11, clip(slug, 5, "pack ice")),
                    "6": yt(f"{slug[:4]}Sva06", "Svalbard pack ice in 4K | Calming Arctic Drone Footage", "Drone Cam", 5, 11,
                            clip(slug, 6, "pack ice drone")),
                    "8": yt(f"{slug[:4]}Rag08", "RAGNAR in the pack ice", "Tug Cam", 5, 11, clip(slug, 8, "pack ice tug"))}
            ents = {k: v for k, v in ents.items() if keep is None or k in keep or k == "2"}
            project(slug, TPO, RPO, "", channel="Deep Blue", status="running", out=False, plan_extra={"list": lpo}, entries=ents)
            edit_plan(slug, ents34({1: "Hanse Explorer", 2: "Hanse Explorer", 3: "Hanse Explorer", 4: "Arksen 85", 5: "Arksen 85",
                                    6: "Arksen 85", 7: "Ragnar", 8: "Ragnar"}))
        keep_run35, keep_ff35 = RV.subprocess.run, RV._ff
        RV.subprocess.run, RV._ff = (lambda *a, **k: _Probe()), (lambda: "")   # (fill asks ffprobe each pool clip's length)
        try:
            pool35("el-pool")
            fo35 = quiet(RV.fill, "el-pool", [2, 3])[1]
            rg35 = jr(os.path.join(PJ, "el-pool", "sources.json"))
            rf35, rf35d = ((rg35.get(k) or {}).get("reused_from") for k in ("3", "2"))
            pool35("el-pool2", keep={"3", "5", "8"})
            fo35b = quiet(RV.fill, "el-pool2", [2])[1]
            rf35b = (jr(os.path.join(PJ, "el-pool2", "sources.json")).get("2") or {}).get("reused_from")
            SL.PoolLock.why = lambda self, lender, target: None
            pool35("el-pool3", keep={"3", "5", "8"})
            quiet(RV.fill, "el-pool3", [2])
            rf35c = (jr(os.path.join(PJ, "el-pool3", "sources.json")).get("2") or {}).get("reused_from")
        finally:
            RV.subprocess.run, RV._ff = keep_run35, keep_ff35
            SL.PoolLock.why = keep_why35
        # (the boat re-test, 2026-11-17 - section 37: fill's own SOFT rule, Papa Tahibou TALL: "1 softer" - the drone kept for 'Her hull is
        # bare' shows a boat it does not name: no refusal in live fill; the line right after 'Number one, Hanse Explorer.' names
        # it - a name the line says that the donor does not is no refusal there either)
        ok(rf35 == 1 and rf35d == 6 and rf35b is None and "the entry lock" in fo35b and rf35c in (3, 5, 8),
           f"review fill's own pool: Hanse Explorer's lines take its own entry's clip ({rf35}) and the scenery drone kept for "
           f"'Her hull is bare' ({rf35d} - an unknown boat passes in live fill; its own entry's clip is the shot right before) - "
           f"never the Arksen 85's, RAGNAR's, the library's Arksen 85 clip a Hanse Explorer line holds (the row's own entry "
           f"decides); with only other entries' clips in the pool it keeps its old state ({rf35b}) and fill says why; proof: "
           f"without the lock fill lent one ({rf35c})")
        pl_ = SL.PoolLock("el-pool", os.path.join("projects", "el-pool"), jr(os.path.join(PJ, "el-pool", "plan.json")),
                          jr(os.path.join(PJ, "el-pool", "sources_before_fill.json")))
        ok((pl_.why(3, 2) or "").startswith("another entry's subject: the clip shows Arksen 85")
           and (pl_.why(8, 2) or "").startswith("another entry's subject: the clip shows Ragnar")
           and pl_.why(6, 2) is None and pl_.why(1, 3) is None and pl_.why(5, 6) is None
           and SL.PoolLock("x", "projects/x", {"shots": []}, {}).why(5, 2) is None,
           "...PoolLock says why: the library clip shows its row's Arksen 85, the RAGNAR clip Ragnar; the drone kept for 'Her "
           "hull is bare' (a hull it does not name) and a clip of the shot's own entry pass; a video with no list has no pool "
           "lock (fill's pool as before)")
    finally:
        SL._lock_why, SL.PoolLock.why = keep_lw35, keep_why35
        SL.set_setting("reuse_days", 30)
        set_need(None)

    # ================================================================ 36. x F2: a non-English voice-over's lines in English
    print("36. x F2 (2026-11-17, the main PC's verifier, note 3): a non-English voice-over reuses - its lines read in English (the "
          "caption must_show_en, else its first 2 searches; the English names of what is said), the rows it stores English")
    set_need(1)
    try:
        TS6 = ("The tiger shark, with its striped back, eats almost anything. When a great white breaches, the seal has no chance. "
               "Hurricane Ian hit the Florida coast in the autumn. Typhoon Haiyan hit the Philippines a year before.")
        RS6 = [(1, "The tiger shark,", "Tiger shark with a striped back swimming", ["tiger shark swimming"]),
               (2, "When a great", "Great white shark breaching to catch a seal", ["great white shark breaching seal"]),
               (3, "Hurricane Ian hit", "Hurricane storm surge on the Florida coast", ["Hurricane Ian Florida storm surge"]),
               (4, "Typhoon Haiyan hit", "Typhoon storm surge in the Philippines", ["Typhoon Haiyan Philippines storm surge"])]
        project("fx-src", TS6, RS6, "Sharks and Storms", channel="Src TV", finished_days=40, review={"misses.json": []},
                entries={"1": yt("fxTiger0001", "Tiger Shark Hunting at Tiger Beach", "Reef Life", 30, 36,
                                 clip("fx-src", 1, "tiger shark striped swimming great white breaching seal")),
                         "2": yt("fxGwBrch002", "Massive Great White Breach | Seal Island", "Ocean Films", 10, 16,
                                 clip("fx-src", 2, "great white shark breaching seal jump water")),
                         "3": yt("fxIanFl0003", "Hurricane Ian storm surge hits the Florida coast", "Storm Chasers", 5, 11,
                                 clip("fx-src", 3, "hurricane storm surge coast")),
                         "4": yt("fxHaiyan004", "Typhoon Haiyan storm surge hits the Philippines coast", "Storm Chasers", 5, 11,
                                 clip("fx-src", 4, "hurricane storm surge coast"))})
        quiet(SL.ingest, "fx-src")
        x_tg, x_gw, x_fl, x_ph = ((item_of("fx-src", k) or {}).get("id") for k in (1, 2, 3, 4))
        TF6 = ("La saison commence en juin sur toute la côte. Le requin-tigre, avec son dos rayé, mange presque tout ce qu'il "
               "trouve. Quand un grand requin blanc surgit, le phoque n'a aucune chance. En Floride, l'ouragan a frappé la côte "
               "à l'automne, et les familles ont tout perdu.")
        RF6 = [(1, "Le requin-tigre,", "Un requin-tigre au dos rayé", ["tiger shark swimming"]),
               (2, "Quand un grand", "Un grand requin blanc qui surgit", ["great white shark breaching seal"]),
               (3, "En Floride,", "Un ouragan frappe la côte de Floride", ["hurricane storm surge coast"])]
        project("fx-fr", TF6, RF6, "", channel="Fx TV", status="running", out=False)
        filler("fx-f0", "Fx TV")
        edit_plan("fx-fr", lambda pl: pl["shots"][0].update(must_show_en="A tiger shark with a striped back swimming"))
        from studio import vlang as VL
        ok(all((x_tg, x_gw, x_fl, x_ph)) and VL.video_lang(os.path.join(PJ, "fx-fr")) == "fr",
           f"a French video (vlang reads its words: fr) and an English library: a tiger shark, a great white breach, a Florida "
           f"and a Philippines storm surge ({x_tg}, {x_gw}, {x_fl}, {x_ph})")
        w1, w2, w3 = refused("fx-fr", 1, x_gw), refused("fx-fr", 2, x_tg), refused("fx-fr", 3, x_ph)
        a1, a2, a3 = ([a[0] for a in accepted("fx-fr", k)] for k in (1, 2, 3))
        ok(w1 and "species" in w1 and x_tg in a1,
           f"'Le requin-tigre ...' (its English caption: a tiger shark) takes the tiger-shark row, never the great white - {w1}")
        ok(w2 and "species" in w2 and x_gw in a2,
           f"'Quand un grand requin blanc surgit' - a plan made before the caption, read by its first 2 searches: the tiger-shark "
           f"row (its picture 1.0, the best) never fills it, the great-white breach does - {w2}")
        ok(w3 and "Florida" in w3 and x_fl in a3,
           f"'En Floride, ...' names Florida in English: the Philippines storm surge is refused, the Florida one taken - {w3}")
        keep_env = SL._en_view
        SL._en_view = lambda cx: None
        try:
            p2, p3 = ([a[0] for a in accepted("fx-fr", k)] for k in (2, 3))
        finally:
            SL._en_view = keep_env
        ok(x_tg in p2 and x_ph in p3,
           "...proof: read as fetch reads such a line (no English view: no species, 'Floride' no place) both wrong rows passed")
        seen36 = []
        keep_sr36 = SL._score_rows
        SL._score_rows = lambda blobs, texts: seen36.append(list(texts)) or keep_sr36(blobs, texts)
        try:
            accepted("fx-fr", 2)
        finally:
            SL._score_rows = keep_sr36
        ok(seen36 and ["great white shark breaching seal"] in seen36
           and not any("Un grand requin blanc qui surgit" in t for ts in seen36 for t in ts),
           f"the picture check reads its English words (gate.wanted with the video's language) - never its French must_show "
           f"({seen36[:1]})")
        f36, o36 = quiet(SL.fetch_round, "fx-fr")
        r36 = jr(os.path.join(PJ, "fx-fr", "sources.json"))
        tigers = {x_tg, tiger}
        ok(sorted(f36) == [1, 2, 3] and (r36.get("1") or {}).get("lib") in tigers
           and (r36.get("2") or {}).get("lib") not in tigers and (r36.get("3") or {}).get("lib") == x_fl
           and "English voice-overs only" not in o36,
           f"the round fills the French video: a tiger row on the tiger line, a great white on the breach line, the Florida "
           f"surge on the Florida line ({f36}; {[(k, v.get('lib')) for k, v in sorted(r36.items())]})")

        class _Cx36:
            pass
        cxt = _Cx36()
        cxt.slug, cxt.root, cxt.plan = "fx-fr", os.path.join("projects", "fx-fr"), jr(os.path.join(PJ, "fx-fr", "plan.json"))
        cxt.reg, cxt.lang = {}, "fr"
        t36 = quiet(SL.tier, cxt)[0]
        sh3 = next(s for s in cxt.plan["shots"] if s["id"] == 3)
        rph = next((r for r in (t36.rd.rows if t36 else []) if r["id"] == x_ph), None)
        ok(t36 is not None and t36.rd.en is not None and "Florida" in t36.rd.line(sh3).own_pl and rph
           and "Florida" in (t36.rd.why(sh3, rph) or "") and not hasattr(cxt, "sp_head"),
           "the redo tier on the running fetch's own context (cx.lang 'fr'): the same English reading, the fetch's context "
           "untouched")
        fl36 = SL.Fill("fx-fr", os.path.join("projects", "fx-fr"), jr(os.path.join(PJ, "fx-fr", "plan.json")), {})
        fp36 = quiet(fl36.pick, sh3, 4.0)[0] if fl36.ok else None
        ok(fl36.ok and fp36 and fp36[0].get("lib") == x_fl, f"fill reads it the same way ({(fp36 or [{}])[0].get('lib')})")
        cxr = SL._cx(os.path.join(PJ, "fx-fr"), dict(jr(os.path.join(PJ, "fx-fr", "plan.json")), subject="Requins"), "fx-fr", en=True)
        cxe = SL._cx(os.path.join(PJ, "fx-src"), jr(os.path.join(PJ, "fx-src", "plan.json")), "fx-src", en=True)
        env_r = SL._en_view(cxr) or {}
        ok(env_r.get("head") == "shark" and {frozenset({"tiger"}), frozenset({"white"})} <= set(env_r.get("vspecies") or {})
           and "florida" in (env_r.get("vsaid") or ()) and SL._en_view(cxe) is None and getattr(cxr, "sp_head", "") == "",
           f"a subject in the voice-over's language ('Requins'): the animal its English words name most (shark) and their "
           f"species; Floride said = Florida said; an English video has no English view - every reading as before "
           f"({env_r.get('head')}, {sorted(' '.join(sorted(k)) for k in env_r.get('vspecies') or {})})")
        # the rows a non-English video stores: English names / places / species, so English lines can judge them
        TF7 = ("La saison commence en juin sur toute la côte. En Floride, l'ouragan a frappé la côte à l'automne, et les "
               "familles ont tout perdu. Le requin-tigre, avec son dos rayé, mange presque tout ce qu'il trouve.")
        RF7 = [(1, "En Floride,", "Un ouragan frappe la côte de Floride", ["hurricane storm surge coast"]),
               (2, "Le requin-tigre,", "Un requin-tigre au dos rayé", ["tiger shark swimming"])]
        project("fx-srcfr", TF7, RF7, "Sharks and Storms", channel="Src TV", finished_days=39, review={"misses.json": []},
                entries={"1": yt("fxFrStorm01", "Storm surge floods the coast", "Coast Cam", 5, 11,
                                 clip("fx-srcfr", 1, "hurricane storm surge coast")),
                         "2": yt("fxFrTiger02", "Striped hunter of the reef", "Reef Cam", 5, 11,
                                 clip("fx-srcfr", 2, "tiger shark striped swimming"))})
        quiet(SL.ingest, "fx-srcfr")
        rf1, rf2 = item_of("fx-srcfr", 1) or {}, item_of("fx-srcfr", 2) or {}
        pl_f = json.loads(rf1.get("places") or "[]")
        sp_f = json.loads(rf2.get("species") or "[]")
        ok(any(p and p[0] == "Florida" for p in pl_f) and ["tiger"] in sp_f and rf2.get("head") == "shark"
           and "Floride" in str(rf1.get("line")),
           f"ingest: a French line's row keeps its words as said and reads its place / species in English ({pl_f}, {sp_f}, "
           f"{rf2.get('head')})")
        TE7 = "In Florida, hurricanes hit the coast every autumn. The tiger shark, with its striped back, hunts on the reef."
        project("fx-en", TE7, [(1, "In Florida,", "Hurricane storm surge on the coast", ["hurricane storm surge coast"]),
                               (2, "The tiger shark,", "Tiger shark hunting on the reef", ["tiger shark swimming"])],
                "Sharks and Storms", channel="Fx TV", status="running", out=False)
        ae1, ae2 = ([a[0] for a in accepted("fx-en", k)] for k in (1, 2))
        ok(rf1.get("id") in ae1 and rf2.get("id") in ae2,
           "...an English video's Florida line takes that row (its title names no place: its stored Florida does), its tiger line "
           "the French tiger-shark row (its species stored in English)")
        # (the code review of x F2, 2026-11-17: the English reading's names, a script with no Latin letter, the entry lock's case)
        TP8 = ("La saison commence en juin sur toute la côte et le public est là. Hier soir, Poutine a parlé devant la presse "
               "du pays. Le roi Pelé a marqué mille buts pendant sa longue carrière de joueur.")
        RP8 = [(1, "Hier soir,", "Poutine parle devant la presse", ["Putin speech Kremlin", "Vladimir Putin press conference"]),
               (2, "Le roi", "Pelé marque un but", ["Pele scoring goal 1970", "Pele football legend dribbling"])]
        project("fx-fr8", TP8, RP8, "", channel="Fx TV", status="running", out=False)
        edit_plan("fx-fr8", lambda pl: pl["shots"][0].update(must_show_en="Vladimir Putin giving a speech at the Kremlin"))
        pl8 = jr(os.path.join(PJ, "fx-fr8", "plan.json"))
        cx8 = SL._cx(os.path.join(PJ, "fx-fr8"), pl8, "fx-fr8", en=True)
        en8 = SL._en_view(cx8)
        l81, l82 = (SL._Line(cx8, s, en8) for s in pl8["shots"])
        soccer = {"id": 98001, "title": "Amazing football goals compilation", "must_show": "", "names": [], "places": [],
                  "species": [], "head": "", "subject": "Football", "about": "Football"}
        w82 = SL._entity_why(cx8, l82, dict(soccer))
        ok(en8 is not None and "putin" in l81.names and "pele" in l82.names and "'pele'" in (w82 or ""),
           f"the English reading's names: 'Pelé' said is 'pele' with its accents off (its search 'Pele scoring goal'), 'Poutine' "
           f"is Putin where its own caption writes it - a generic football row never fills the Pelé line (it passed: no name "
           f"was read) ({l81.names}, {l82.names}, {w82})")
        TA8 = ("تسلا موديل إس تسير على الطريق السريع في المدينة الكبيرة كل يوم من الصباح حتى المساء مع الكثير من السيارات "
               "الأخرى حولها والغيوم تغطي البحر المفتوح قبل العاصفة الكبيرة في الليل")
        RA8 = [(1, "تسلا موديل", "تسلا موديل إس", ["Tesla Model S driving highway", "Tesla electric car"]),
               (2, "والغيوم تغطي", "الغيوم فوق البحر", ["storm clouds open sea", "dark clouds over the ocean"])]
        project("fx-ar8", TA8, RA8, "", channel="Fx TV", status="running", out=False)
        edit_plan("fx-ar8", lambda pl: pl["shots"][1].update(must_show_en="Storm clouds over the open sea"))
        pa8 = jr(os.path.join(PJ, "fx-ar8", "plan.json"))
        cxa = SL._cx(os.path.join(PJ, "fx-ar8"), pa8, "fx-ar8", en=True)
        ena = SL._en_view(cxa)
        la1, la2 = (SL._Line(cxa, s, ena) for s in pa8["shots"])
        evr = {"id": 98002, "title": "Electric car driving on the highway at night", "must_show": "", "names": [], "places": [],
               "species": [], "head": "", "subject": "Electric cars", "about": "Electric cars"}
        wa1 = SL._entity_why(cxa, la1, dict(evr))
        la1c = SL._Line(cxa, dict(pa8["shots"][0], must_show_en="A Tesla Model S driving on a highway"), ena)
        wa1c = SL._entity_why(cxa, la1c, dict(evr))
        ok(ena is not None and la1.blind and "script" in (wa1 or "") and not la1c.blind and "tesla" in la1c.names
           and "'tesla'" in (wa1c or ""),
           f"an Arabic line (no Latin letter) without its English caption takes no library row - no name of it can be read "
           f"({wa1}); with the caption 'A Tesla Model S ...' it names tesla and the generic EV row is refused ({la1c.names}, {wa1c})")
        ok(la2.lower and not la2.names_thing("Sea Cloud"),
           "the entry lock's lower-case leniency reads the voice-over's own words only: an Arabic line (no capitals at all) whose "
           "English caption says 'Storm clouds over the open sea' never names the yacht Sea Cloud")
        TG8 = ("La temporada empieza en junio en toda la región y el público llega. La Alhambra de Granada recibe millones de "
               "visitantes cada año desde todo el mundo.")
        project("fx-es8", TG8, [(1, "La Alhambra", "La Alhambra de Granada", ["Alhambra Granada palace sunset"])], "",
                channel="Fx TV", status="running", out=False)
        pg8 = jr(os.path.join(PJ, "fx-es8", "plan.json"))
        cxg = SL._cx(os.path.join(PJ, "fx-es8"), pg8, "fx-es8", en=True)
        lg8 = SL._Line(cxg, pg8["shots"][0], SL._en_view(cxg))
        alh = {"id": 98003, "title": "The Alhambra palace in Granada at sunset", "must_show": "", "names": [], "places": [],
               "species": [], "head": "", "subject": "Spain", "about": "Spain"}
        wg8 = SL._entity_why(cxg, lg8, dict(alh))
        ok(cxg.lang == "es" and "Granada" in lg8.own_pl and "Grenada" not in lg8.own_pl and not wg8,
           f"a Spanish 'La Alhambra de Granada' line: Granada is its place, never Grenada - the Granada row fills it "
           f"({lg8.own_pl}, {wg8})")
    finally:
        set_need(None)

    # ================================================================ 37. the boat re-test (2026-11-17)
    print("37. the boat re-test (2026-11-17): a row that shows a boat and names none is an UNKNOWN boat - never on a line about a "
          "named boat (library row #20's Svalbard drone on Polar Bound's line); a 'refused' use whose clip stayed on screen counts "
          "for the 30-day rule; review fill's donor has fill's own soft rule - another named thing never (shot 17's 'Sailing "
          "Florence' clip), an unknown one passes")
    set_need(1)
    SL.set_setting("reuse_days", 0)                              # (the 30-day rule: its own part below)
    keep_uw37 = getattr(SL, "_unknown_why", None)
    try:
        check("the classes a text names an instance of: a yacht / 'Sailing Florence' a boat, a young sailor on a yacht deck a "
              "boat and a person, a sports car a vehicle, a private jet an aircraft (a jet ski never) - a drone film, a strait, a "
              "shipyard none (the drone is the camera)",
              lambda: SL._classes("Svalbard coast seen from yacht") == {"boat"}
              and SL._classes("Arctic Ocean Crossing – 550 miles Offshore | Sailing Florence Ep.215") == {"boat"}
              and SL._classes("Young sailor on yacht deck") == {"boat", "person"}
              and SL._classes("Svalbard in 4K | Calming Cinematic Arctic Drone Footage") == set()
              and SL._classes("Belcher Strait and Amundsen route, Arctic Canada") == set()
              and SL._classes("Red sports car on a coastal road") == {"vehicle"}
              and SL._classes("Private jet landing at dusk") == {"aircraft"} and "aircraft" not in SL._classes("Jet ski on a lake")
              and SL._classes("Shipyard facility in Harlingen") == set())
        # the re-test's Polar Bound lines as its FIRST fetch read them (projects/stage-6-re-test-boats-librar-fe42/
        # plan_before_redo.json: shot 32's words, entry, must_show and searches as they were when the round gave it row #20)
        # (a filler sentence after each heading: fetch reads what is said over a shot from 1 s before it - in the real voice-over
        # no heading sits that close to these lines)
        TRT = ("Four small boats crossed the top of the world, and each one did it her own way. Number two, Polar Bound. A very "
               "different kind of boat. She is a fourteen metre aluminium motor yacht built for the ice. The key is the aluminium "
               "hull, strong enough for ICE contact and simple enough for one person to run. In 2009, on his sixth solo voyage "
               "around the world, Calper took her through the northwest passage solo in a single season. Number one, Ragnar. The "
               "last one is the biggest. She was a tug before she was a yacht.")
        wrt = W(TRT)
        RRT = [(1, "Four small", "Small expedition boats in polar ice", ["small expedition boats polar ice"]),
               (28, "Number two,", "Polar Bound motor yacht in the ice", ["Polar Bound yacht"]),
               (29, "She is a", "Motor yacht Polar Bound in arctic ice", ["Polar Bound Northwest Passage",
                                                                         "Polar Bound yacht Arctic"]),
               (31, "The key is", "Solo navigator at helm of motor boat", ["solo sailor boat helm", "single handed sailing navigator",
                                                                          "solo motor yacht captain"]),
               (32, "In 2009,", "Small motor yacht navigating ice field", ["motorboat polar sea", "Polar Bound motor yacht arctic",
                                                                          "Polar Bound small boat icy"]),
               (39, "Number one,", "Ragnar explorer yacht at sea", ["Ragnar yacht"]),
               (40, "She was a", "Icebreaking support vessel at sea", ["Ragnar Santa Borg",
                                                                      "Ragnar Santa Borg Icebreaking support vessel sea"])]
        project("rt-pb", TRT, RRT, "", channel="Boat Test B", status="running", out=False,
                plan_extra={"topic": True, "list": lst34(wrt, (("two", "Polar Bound"), ("one", "Ragnar")))})
        edit_plan("rt-pb", ents34({28: "Polar Bound", 29: "Polar Bound", 31: "Polar Bound", 32: "Polar Bound", 39: "Ragnar",
                                   40: "Ragnar"}))

        def row37(i, **kw):
            r_ = dict(base35)
            r_.update(id=9700 + i, src_id=f"r37v{i:07d}", url=f"https://example.invalid/37/{i}", dhash=None, refused_for=[],
                      places=[], species=[], head="", subject="", names=[], about="", channel=f"Chan37 {i}")
            r_.update(kw)
            r_.pop("_ev", None)
            return r_
        # library row #20 exactly as stored (index.db of the main PC, 2026-11-17): kept from run A's Latitude line (its shot 42)
        R20 = {"title": "Svalbard in 4K | Calming Cinematic Arctic Drone Footage", "channel": "Tamara Susa",
               "must_show": "Svalbard coast seen from yacht", "names": ["svalbard"], "places": [], "species": [], "head": "",
               "subject": "", "about": None, "project": "stage-6-run-1-boats-library--8bcd", "shot": 42, "dur": 7.590917,
               "src_from": 164.18333333333334, "src_to": 171.63333333333333,
               "line": "Then she went further north. She circumnavigated Svalbard and became, by her captain's account, the first "
                       "super yacht to reach 82 degrees north."}
        # ...and library row #19, a scenery row with no boat in it (the Mavic 3 drone over the Northwest Passage, run A's shot 40;
        # its words as stored - its window here long enough for these lines: the lock is what this part tests)
        R19 = {"title": "DJI Mavic 3 drone Northwest Passage, Weber Arctic, Somerset Island, Nunavut, Canada, 2023-07-21",
               "channel": "BenSlivka", "must_show": "Belcher Strait and Amundsen route, Arctic Canada", "names": ["amundsen"],
               "places": [["Arctic", []], ["Belet Strait", []], ["Canada", []]], "species": [], "head": "", "subject": "",
               "about": None, "project": "stage-6-run-1-boats-library--8bcd", "shot": 40, "dur": 9.0,
               "line": "That is around 3,500 nautical miles of Arctic route, through places like Belet Strait and along Amundsen's"}
        r20, r20l, r19 = row37(20, **R20), row37(21, **dict(R20, about="Latitude")), row37(19, **R19)
        w32, w32l = why35("rt-pb", 32, r20) or "", why35("rt-pb", 32, r20l) or ""
        ok(w32.startswith("an unknown boat: the row shows a boat and names none - this line is about Polar Bound")
           and w32l.startswith("an unknown boat") and why35("rt-pb", 32, r20, lock=False) is None,
           f"THE REAL CASE: row #20 as stored (its source project gone: no entry; with about_pass's 'Latitude' alike) on shot 32 "
           f"('In 2009, ... Calper took her through the northwest passage', entry Polar Bound, its first fetch's searches) - a "
           f"boat its title does not name is refused (proof: every other rule passed it - the round gave it at 0.90): {w32}")
        ok(why35("rt-pb", 32, r19) is None and why35("rt-pb", 29, r19) is None,
           "...a scenery row with no boat in it (row #19, the Mavic 3 drone over the Northwest Passage) stays usable on the Polar "
           "Bound lines")
        ok(why35("rt-pb", 1, r20) is None and (why35("rt-pb", 31, r20) or "").startswith("an unknown boat")
           and (why35("rt-pb", 40, r20) or "").endswith("this line is about Ragnar"),
           "...and row #20 still fills a line about no named boat (the intro), never another entry's line (Polar Bound's helm "
           "line, Ragnar's)")
        # the rule for the named thing's own class: a car for a named car, a person for a named person
        TCR = ("Number two, Tesla Model S. Electric cars were rare back then. She glides down the coast road at dusk. Number one, "
               "Porsche Taycan. The German answer came late. It launches hard out of the bend.")
        project("rt-car", TCR, [(1, "She glides", "Red electric sedan on a coastal road", ["Tesla Model S coast road"]),
                                (2, "It launches", "Sports car accelerating out of a bend", ["Porsche Taycan launch"])], "",
                channel="Car Test", status="running", out=False, plan_extra={"list": lst34(W(TCR), (("two", "Tesla Model S"),
                                                                                                     ("one", "Porsche Taycan")))})
        edit_plan("rt-car", ents34({1: "Tesla Model S", 2: "Porsche Taycan"}))
        drive = row37(31, title="Scenic Coastal Drive 4K | Relaxing Driving Footage", must_show="Car driving along a coastal road")
        coast = row37(32, title="Big Sur Coastline 4K | Relaxing Drone Footage", must_show="Coastline cliffs at sunset")
        TPP = ("Number two, Ben Edwards. The youngest of the whole crew. He was fourteen when he signed on. He stood his watch at "
               "night. Number one, Jarlath Cunnane. The builder of the boat. He built the boat himself.")
        project("rt-ppl", TPP, [(1, "He was fourteen", "Teenage sailor standing on deck", ["Ben Edwards sailor"]),
                                (2, "He stood his", "Young sailor on night watch", ["Ben Edwards night watch"]),
                                (3, "He built the", "Man welding an aluminium hull", ["Jarlath Cunnane welding"])], "",
                channel="Crew Test", status="running", out=False, plan_extra={"list": lst34(W(TPP), (("two", "Ben Edwards"),
                                                                                                       ("one", "Jarlath Cunnane")))})
        edit_plan("rt-ppl", ents34({1: "Ben Edwards", 2: "Ben Edwards", 3: "Jarlath Cunnane"}))
        watch = row37(33, title="Night Watch at Sea | Sailing Vlog", must_show="Sailor on night watch at the helm")
        ok((why35("rt-car", 1, drive) or "").startswith("an unknown vehicle") and why35("rt-car", 1, coast) is None
           and (why35("rt-ppl", 2, watch) or "").startswith("an unknown person"),
           "a car for a named car (a coastal-drive film's car never on a Tesla Model S line; the coastline with no car fills it), a "
           "person for a named person (a sailing vlog's sailor never on Ben Edwards' line)")

        # (b) THE 30-DAY RULE: run B (11-16, channel Boat Test B) kept the library's Svalbard drone on its shot 23 - the review
        # called it a soft miss (its use is 'refused'), the redo found nothing better and kept it ('kept') - and 9 hours later the
        # re-test, the same channel, got it again
        SL.set_setting("reuse_days", 30)
        uid37, g1r = SL.lib_uid(), item(G1) or {}
        lent = lambda **more: dict(yt(g1r.get("src_id") or "x", g1r.get("title") or "", "Sea Cam", g1r.get("src_from") or 5,
                                      g1r.get("src_to") or 11, "media/shot_23.mp4"), lib=G1, lib_uid=uid37, lib_from="el-src",
                                   **more)
        TSEA = "The open sea rolls under a pale dawn. The ice pack waits further north."
        RSEA = [(1, "The open sea", "Open sea at dawn", ["open sea swell dawn"]), (2, "The ice pack", "Pack ice", ["pack ice"])]
        t9h = time.time() - 9 * 3600
        for sl_, chan_, ent_ in (("bt-b1", "Boat Test B", lent(kept=stamp(t9h + 600))),
                                 ("bt-r1", "Boat Test R", yt("btRedo00023", "Open ocean swell at dawn", "Other Cam", 5, 11,
                                                             "media/shot_23.mp4", redo_at=t9h + 600)),
                                 ("bt-b2", "Boat Test B", None), ("bt-r2", "Boat Test R", None), ("bt-g2", "Boat Test G", None)):
            project(sl_, TSEA, RSEA, "", channel=chan_, status="done" if ent_ else "running", out=bool(ent_),
                    entries={"23": ent_} if ent_ else {})
        for sl_, chan_ in (("bt-b1", "boat test b"), ("bt-r1", "boat test r"), ("bt-g1-gone", "boat test g")):
            SL.add_use(G1, sl_, f"channel:{chan_}", "niche:boats", 23, t9h, "refused")
        wb2 = refused("bt-b2", 1, G1) or ""
        ok(wb2.startswith("used in another video of this channel 0 day(s) ago (bt-b1)") and G1 in dict(accepted("bt-r2", 1)),
           f"a use marked 'refused' whose clip STAYED in that video (its sources.json still holds the row: the redo kept it) "
           f"counts - the same channel's next video never gets it within 30 days ({wb2}); one the redo replaced does not "
           f"(another channel's video, its shot 23 shows another clip now)")
        wg2 = refused("bt-g2", 1, G1) or ""
        ok(wg2.startswith("used in another video of this channel 0 day(s) ago (bt-g1-gone)"),
           f"...and a refused use of a video whose project is gone counts (never a repeat by a guess): {wg2}")
        SL.set_setting("reuse_days", 0)

        # (c) REVIEW FILL's donor: the re-test lent shot 17's clip - 'Arctic Ocean Crossing ... | Sailing Florence Ep.215', the
        # yacht Florence's own vlog, a Northabout line's search clip - to shot 25, another Northabout line (fill's own pool,
        # PoolLock: its title names no boat the way shows() reads one, so it 'showed nothing'). PoolLock is LIVE for every member
        # (never behind the lock), and the library's whole rule on it cut the re-test's fill from 45 shots with a donor to 22 -
        # Papa Tahibou TALL, 2026-11-17: "1 softer", "not everyone is doing boats": fill's own rule (_live_why) refuses a donor only when it
        # names / was kept for a SPECIFIC thing of the line's class that is not the line's own; the library keeps its whole rule
        check("the uploader's own thing (a series named after ONE thing: its class word, then the name - where an upload writes "
              "its series: before an episode number, or its uploader's name its title repeats) - the yacht Florence's vlog, "
              "Captain Joe, a truck called Bertha; never a region / a country, a media word, a host, a phrase, the uploader's "
              "name alone (a magazine's)",
              lambda: [(n, k) for n, k, _s in SL._uploader_things(
                  {"title": "Arctic Ocean Crossing – 550 miles Offshore | Sailing Florence Ep.215", "channel": "Sailing Florence"})]
              == [("Florence", "boat")]
              and [(n, k) for n, k, _s in SL._uploader_things({"title": "How pilots land in fog | Captain Joe Ep. 45"})]
              == [("Joe", "person")]
              and [(n, k) for n, k, _s in SL._uploader_things({"title": "Coastal road at dusk | Truck Bertha Episode 12"})]
              == [("Bertha", "vehicle")]
              and SL._uploader_things({"title": "Captain Joe Ep. 45"}, {"boat"}) == []
              and not any(SL._uploader_things({"title": t_, "channel": c_}) for t_, c_ in (
                  ("Sailing Lofoten in Norway", "Sailing Lofoten"), ("Sailing Norway Ep. 3 - fjords", ""),
                  ("We Bought The Cheapest Supercar | Car Throttle", "Car Throttle"), ("Sailing the Northwest Passage Ep 4", ""),
                  ("Nordhavn 52 Video Tour | Yachting with Fernando Ep 3", "Yachting with Fernando"),
                  ("Floating Platforms in Polar Seas: Sailing for Science", "Arctic Circle"), ("Truck Hauling Ep 5", ""),
                  ("THIS Is The ARKSEN 85! Liveaboard Explorer Yacht!", "Yacht Buoy"),
                  ("Arctic Ocean Crossing – 550 miles Offshore", "Sailing Florence"))))
        TFL = ("Number three, Northabout. A boat built by hand. She was built for one goal to sail all the way around the Arctic. "
               "It is light, it does not rust, and it is tough when it meets ice. Out there the sea turned grey and hard. The ice "
               "was thick that year and grey. The Northwest Passage Leg, about 1800 miles, took 14 days, and her crew stayed calm. "
               "Off Greenland the pack ice closed in behind her. She came home in the autumn, tired and proud. Number two, Polar "
               "Bound. A very different kind of boat. She is a motor yacht built for the ice.")
        RFL = [(16, "She was built", "Aluminium sailboat navigating arctic sea",
                ["Northabout Jarlath Cunnane", "Northabout aluminium boat Arctic", "Northabout Northwest Passage yacht"]),
               (17, "It is light,", "Aluminium sailboat navigating arctic sea",
                ["Northabout sailing yacht arctic ocean", "Northabout cutter sailboat polar ice",
                 "Northabout aluminium sailboat arctic sea"]),
               (18, "Out there the", "Sailboat crossing a grey arctic sea", ["sailboat grey arctic sea"]),
               (19, "The ice was", "Thick grey pack ice from above", ["arctic pack ice aerial"]),
               (25, "The Northwest", "Young sailor on yacht deck", ["Northwest Passage Leg",
                                                                   "Northwest Passage Leg Young sailor yacht deck"]),
               (26, "Off Greenland the", "Sailboat in pack ice off Greenland", ["Greenland pack ice sailboat"]),
               (28, "She came home", "Aluminium sailboat arriving in a harbour", ["Northabout sailboat harbour arctic"]),
               (29, "She is a", "Motor yacht Polar Bound in arctic ice", ["Polar Bound Northwest Passage",
                                                                         "Polar Bound yacht Arctic"])]
        card37 = {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0}
        project("rt-fill", TFL, RFL, "", channel="Boat Test B", status="running", out=False,
                plan_extra={"topic": True, "list": lst34(W(TFL), (("three", "Northabout"), ("two", "Polar Bound")))},
                entries={"16": yt("rtNorthab16", "Northabout", "Unu Mondo Expedition", 5, 11,
                                  clip("rt-fill", 16, "aluminium sailboat arctic sea")),
                         "17": yt("txW9Sug59v0", "Arctic Ocean Crossing – 550 miles Offshore | Sailing Florence Ep.215",
                                  "Sailing Florence", 419.15, 426.76, clip("rt-fill", 17, "sailboat arctic ocean crossing")),
                         "18": yt("rtArcCro018", "Arctic Ocean Crossing – 550 miles Offshore", "Blue Water Cam", 300, 306,
                                  clip("rt-fill", 18, "sailboat grey arctic sea")),
                         "19": yt("rtSvalPk019", "Svalbard pack ice in 4K | Calming Arctic Drone Footage", "Drone Cam", 5, 11,
                                  clip("rt-fill", 19, "pack ice drone")),
                         "25": dict(card37), "26": dict(card37), "28": dict(card37), "29": dict(card37)})
        edit_plan("rt-fill", ents34({16: "Northabout", 17: "Northabout", 18: "Northabout", 19: "Northabout", 25: "Northabout",
                                     26: "Northabout", 28: "Northabout", 29: "Polar Bound"}))
        edit_plan("rt-fill", lambda pl: next(s_ for s_ in pl["shots"] if s_["id"] == 17).update(ms_parent=True))
        pfl = jr(os.path.join(PJ, "rt-fill", "plan.json"))
        pk = SL.PoolLock("rt-fill", os.path.join("projects", "rt-fill"), pfl, jr(os.path.join(PJ, "rt-fill", "sources.json")))
        w1725, w1728, w1729 = pk.why(17, 25) or "", pk.why(17, 28) or "", pk.why(17, 29) or ""
        ok(w1725.startswith("another named boat: the clip comes from 'Sailing Florence', the boat Florence's own series - this "
                            "shot is about Northabout")
           and w1728.startswith("another named boat") and w1729.endswith("this shot is about Polar Bound"),
           f"THE REAL CASE: shot 17's 'Sailing Florence' clip (its series names ANOTHER boat, the yacht Florence) never fills "
           f"shot 25 ('The Northwest Passage Leg ...' - {w1725}), nor another Northabout line, nor a Polar Bound line")
        w1629 = pk.why(16, 29) or ""
        ok(pk.why(16, 28) is None and w1629.startswith("another entry's subject: the clip shows Northabout")
           and pk.why(19, 28) is None and pk.why(19, 29) is None,
           f"...a clip whose title names Northabout fills Northabout's line, never Polar Bound's ({w1629}); a pack-ice drone with "
           f"no boat in it fills either")
        # the same clips read as LIBRARY rows on those lines: the library's whole rule, unchanged (_entity_why)
        lw = lambda x_, t_: SL._entity_why(pk.cx, SL._Line(pk.cx, pk.by[t_]), pk._row(x_), "the clip") or ""
        w1825, w1828, w1829 = pk.why(18, 25), pk.why(18, 28), pk.why(18, 29)
        ok(w1825 is None and w1828 is None and w1829 is None
           and lw(18, 28).startswith("an unknown boat: the clip shows a boat and names none - this line is about Northabout"),
           f"...an UNKNOWN boat - shot 18's crossing with no series, a sailboat it does not name - fills a named boat's line in "
           f"live fill (Northabout's, Polar Bound's: fill is the last step before a card); a library row of it never "
           f"({lw(18, 28)})")
        w1625, w1626 = pk.why(16, 25), pk.why(16, 26)
        ok(w1625 is None and w1626 is None and "northwest" in lw(16, 25).lower() and "greenland" in lw(16, 26).lower(),
           f"...a name or a place the line says that the donor does not ('The Northwest Passage Leg', 'Off Greenland') is no "
           f"refusal in live fill - the library row still needs it ({lw(16, 25)} / {lw(16, 26)})")
        keep_ut37 = SL._uploader_things
        SL._uploader_things = lambda *a, **k: []
        try:
            pk2 = SL.PoolLock("rt-fill", os.path.join("projects", "rt-fill"), pfl, jr(os.path.join(PJ, "rt-fill", "sources.json")))
            p1725 = pk2.why(17, 25)
        finally:
            SL._uploader_things = keep_ut37
        ok(p1725 is None, "...proof: without the uploader's own thing the Sailing Florence clip passed on shot 25 (it names "
                          "nothing else - an unknown boat)")
        # (the verifier of 6f4fa46, 2026-11-17) a countdown's number is no model: the re-test's shot 1 says "... Number 9. Hanse
        # Explorer." - the real fill lent it the HANSE EXPLORER clip (its own clip showed another ship: a hard miss), and the donor
        # check read 'hanse 9' as a model that clip does not name (_model_near)
        TH9 = ("The right crew and the right season can be a whole rating. Number 9. Hanse Explorer. She was built for polar "
               "charters. The ice was thick that year. Number 8. Northabout. She is a small cutter.")
        wh9 = W(TH9)
        project("rt-head", TH9, [(1, "The right", "Hanse Explorer expedition ship at sea in ice", ["Hanse Explorer ship"]),
                                 (3, "She was built", "Hanse Explorer expedition ship", ["Hanse Explorer polar charter ship"]),
                                 (4, "The ice was", "Expedition ship in pack ice", ["expedition ship pack ice"]),
                                 (5, "Number 8.", "Northabout aluminium cutter", ["Northabout cutter"])], "",
                channel="Boat Test B", status="running", out=False,
                plan_extra={"topic": True, "list": [{"t": at(wh9, "Number 9."), "name": "Hanse Explorer"},
                                                    {"t": at(wh9, "Number 8."), "name": "Northabout"}]},
                entries={"1": dict(card37), "5": dict(card37),
                         "3": yt("rtHanse0003", "HANSE EXPLORER", "Ship Cam", 5, 11, clip("rt-head", 3, "expedition ship")),
                         "4": yt("rtSvalExp04", "Svalbard Expedition: Polar Bears & Arctic Wildlife | Expedition Cruise",
                                 "Cruise Cam", 5, 11, clip("rt-head", 4, "expedition ship pack ice"))})
        edit_plan("rt-head", ents34({3: "Hanse Explorer", 4: "Hanse Explorer", 5: "Northabout"}))
        ph = SL.PoolLock("rt-head", os.path.join("projects", "rt-head"), jr(os.path.join(PJ, "rt-head", "plan.json")),
                         jr(os.path.join(PJ, "rt-head", "sources.json")))
        w31, w41 = ph.why(3, 1), ph.why(4, 1)
        l41 = SL._entity_why(ph.cx, SL._Line(ph.cx, ph.by[1]), ph._row(4), "the clip") or ""
        mn = lambda t_, w_: SL._model_near(SL._mtoks(t_), w_)
        ok(w31 is None and w41 is None and l41.startswith("the line names") and mn(TH9, "hanse") == set()
           and mn("She sails on. 7. Polar Bound. She is small.", "polar") == set()
           and mn("Then came Hanse Explorer. Number 8, Northabout.", "explorer") == set()
           and mn("Years before, the Learjet 45 crashed.", "learjet") == {"45"} and mn("The F-35 Lightning flew.", "lightning") == {"f35"},
           f"a countdown's number is no model ('Number 9. Hanse Explorer.', '7. Polar Bound', '... Number 8, Northabout'): the "
           f"HANSE EXPLORER clip fills its heading line in review fill (the re-test's shot 1: {w31}) - and so does the expedition "
           f"cruise kept for a Hanse Explorer line ({w41}: live fill); a library row of it needs the name the line says ({l41}); "
           f"'the Learjet 45', 'the F-35 Lightning' are still models")
        # NOT ONLY BOATS (Papa Tahibou TALL: "not everyone is doing boats"): a top list of cars - a clip kept for the Ford Mustang never on
        # the Tesla Model 3's line, an unnamed car (the intro's) fills it in live fill; the library still refuses that car there
        TCF = ("These are the cars that changed the road. Number two, Ford Mustang. The pony car that started it all. It roars "
               "off the line in a cloud of smoke. Number one, Tesla Model 3. The electric sedan for everyone. It glides down the "
               "coast road at dusk.")
        wcf = W(TCF)
        project("rt-carfill", TCF, [(1, "These are the", "Sports car driving on a coastal road", ["sports car coastal road"]),
                                    (2, "Number two,", "Ford Mustang muscle car", ["Ford Mustang"]),
                                    (3, "It roars off", "Muscle car doing a burnout", ["Ford Mustang burnout"]),
                                    (4, "Number one,", "Tesla Model 3 electric sedan", ["Tesla Model 3"]),
                                    (5, "It glides down", "Electric sedan on a coastal road", ["Tesla Model 3 coast road"])], "",
                channel="Car Test", status="running", out=False,
                plan_extra={"topic": True, "list": [{"t": at(wcf, "Number two,"), "name": "Ford Mustang"},
                                                    {"t": at(wcf, "Number one,"), "name": "Tesla Model 3"}]},
                entries={"1": yt("rtCoast0001", "Sports car on a coastal road at dusk", "Road Cam", 5, 11,
                                 clip("rt-carfill", 1, "sports car coastal road")),
                         "3": yt("rtBurnt0003", "Red muscle car burnout at the drag strip", "Drag Cam", 5, 11,
                                 clip("rt-carfill", 3, "muscle car burnout")),
                         "2": dict(card37), "4": dict(card37), "5": dict(card37)})
        edit_plan("rt-carfill", ents34({2: "Ford Mustang", 3: "Ford Mustang", 4: "Tesla Model 3", 5: "Tesla Model 3"}))
        pc = SL.PoolLock("rt-carfill", os.path.join("projects", "rt-carfill"), jr(os.path.join(PJ, "rt-carfill", "plan.json")),
                         jr(os.path.join(PJ, "rt-carfill", "sources.json")))
        w35c, w15c, w32c = pc.why(3, 5) or "", pc.why(1, 5), pc.why(3, 2)
        l15c = SL._lock_why(pc.cx, SL._Line(pc.cx, pc.by[5]), pc._row(1), SL._ev(pc._row(1)), "the clip") or ""
        ok(w35c.startswith("another entry's subject: the clip shows Ford Mustang, this shot is about Tesla Model 3")
           and w15c is None and w32c is None
           and l15c.startswith("an unknown vehicle: the clip shows a vehicle and names none - this line is about Tesla Model 3"),
           f"not only boats: the burnout clip kept for the Ford Mustang never fills the Tesla Model 3's line ({w35c}); the intro's "
           f"unnamed sports car does in live fill ({w15c}) - a library row of it never ({l15c}); the Mustang's own clip fills "
           f"the Mustang's heading")
    finally:
        if keep_uw37 is not None:
            SL._unknown_why = keep_uw37
        SL.set_setting("reuse_days", 30)
        set_need(None)

    # ================================================================ 38. THE HARD SHOT (2026-12-01)
    print("38. THE HARD SHOT (2026-12-01): one explicit reuse_ok(hard=True) for a shot the fetch would otherwise end NOTHING FOUND "
          "- the niche lock only; every ordinary reuse path stays locked (tools/hardlib_selftest.py runs the fetch itself)")
    set_need(None)                                             # (Papa Tahibou TALL's 10: this channel's niche has none of them)
    TH38 = "When a great white breaches, the seal has no chance. Again a great white breaches by the boat."
    RH38 = [(1, "When a great", *GWL), (2, "Again a great", *GWL)]
    for sl38, ex38, op38 in (("hs-1", None, None), ("hs-com", {"commentary": True}, None), ("hs-gta", {"gta6": True}, None),
                             ("hs-nore", None, {"no_reuse": True})):
        project(sl38, TH38, RH38, "Great White Shark", channel="Hard Shot TV", status="running", out=False, plan_extra=ex38,
                options=op38)
    st38 = SL.lock_status("hs-1")
    lk38, hd38 = SL.reuse_ok("hs-1"), SL.reuse_ok("hs-1", hard=True)
    ok(not st38["unlocked"] and lk38[0] is False and "locked - 0/10" in lk38[1] and hd38 == (True, ""),
       f"a video of a niche with no finished video: every ordinary path is locked ('{lk38[1][:60]}') - hard=True passes it")
    os.environ["YTA_NO_SMARTLIB"] = "1"
    try:
        k38 = SL.reuse_ok("hs-1", hard=True)
    finally:
        os.environ.pop("YTA_NO_SMARTLIB", None)
    SL.UNLOCKED = False
    try:
        c38 = SL.reuse_ok("hs-1", hard=True)
    finally:
        SL.UNLOCKED = True
    SL.set_setting("smart_reuse", False)
    try:
        o38 = SL.reuse_ok("hs-1", hard=True)
    finally:
        SL.set_setting("smart_reuse", True)
    ok(k38 == (False, SL.OFF) and c38 == (False, SL.COMING) and o38[0] is False and "reuse is off" in o38[1],
       "hard=True keeps every other rule: the kill switch, the release switch (a future lock), the member's reuse off")
    ok(all(SL.reuse_ok(s_, hard=True) == (False, "") for s_ in ("hs-com", "hs-gta", "hs-nore")),
       "...and the licence mode: a commentary / GTA 6 / no-reuse video never hears of the library, hard or not")

    def cx38(slug):                                            # (a fetch-like context, as section 23's lanes)
        c_ = SL._cx(os.path.join("projects", slug), jr(os.path.join(PJ, slug, "plan.json")), slug)
        c_.slug, c_.root, c_.reg = slug, os.path.join("projects", slug), {}
        c_.claims = F.Claims({}, {str(s["id"]): s.get("start", 0) for s in c_.plan["shots"]}, root=c_.root)
        c_.media = os.path.join("projects", slug, "media")
        os.makedirs(c_.media, exist_ok=True)
        return c_
    cxa = cx38("hs-1")
    tn38, outn38 = quiet(SL.tier, cxa)
    th38, outh38 = quiet(SL.tier, cxa, hard=True)
    ok(tn38 is None and "locked - 0/10" in outn38 and th38 is not None and not outh38.strip()
       and quiet(SL.tier, cxa, have=th38)[0] is None and quiet(SL.tier, cxa, hard=True, have=th38)[0] is th38,
       "tier(): the redo tier stays locked (its line said); the hard shot's tier is made, quietly - one tier a run (have)")
    said38 = []
    eh38 = th38.pick(cxa, 0, cxa.plan["shots"][0], said38.append, None, hard=True) if th38 else None
    ok(eh38 and eh38.get("lib") and eh38.get("lib_hard") is True and not any("no search, no download" in m for m in said38)
       and os.path.isfile(os.path.join(PJ, "hs-1", "media", "shot_1.mp4"))
       and any(u["slug"] == "hs-1" and u["shot"] == 1 for u in uses()),
       f"Tier.pick(hard=True): a clip of the line's own subject, marked lib_hard, its use recorded - the fetch says the line "
       f"(row #{(eh38 or {}).get('lib')})")
    r38 = (eh38 or {}).get("lib")
    SL.add_use(r38, "hs-old", "channel:thirty day tv", "channel:thirty day tv", 1, time.time() - 10 * DAY, "kept")
    project("hs-2", TH38, RH38, "Great White Shark", channel="Thirty Day TV", status="running", out=False)
    w38 = refused("hs-2", 1, r38)
    cxb = cx38("hs-2")
    tb38 = quiet(SL.tier, cxb, hard=True)[0]
    eb38 = tb38.pick(cxb, 0, cxb.plan["shots"][0], lambda m: None, None, hard=True) if tb38 else None
    ok(tb38 is not None and w38 and "10 day(s) ago (hs-old)" in w38 and "30 days" in w38 and (eb38 or {}).get("lib") != r38,
       f"the 30-day rule holds for the hard shot: the row used in another video of the channel 10 days ago is never taken ({w38}; "
       f"the pick: {(eb38 or {}).get('lib')})")
    keep_th38 = F.has_talking_head
    F.has_talking_head = lambda p: True                        # (every library clip shows a talking head)
    try:
        project("hs-3", TH38, RH38, "Great White Shark", channel="Face Check TV", status="running", out=False)
        cxc = cx38("hs-3")
        tc38 = quiet(SL.tier, cxc, hard=True)[0]
        sf38 = []
        ef38 = tc38.pick(cxc, 0, cxc.plan["shots"][0], sf38.append, None, hard=True) if tc38 else None
        eo38 = quiet(tc38.pick, cxc, 1, cxc.plan["shots"][1], lambda m: None, None)[0] if tc38 else None
    finally:
        F.has_talking_head = keep_th38
    ok(tc38 is not None and ef38 is None and any("a talking head (the fetch's face check)" in m for m in sf38) and eo38
       and eo38.get("lib") and not eo38.get("lib_hard"),
       "the hard shot runs the fetch's face check on the library's clip (refused); an ordinary pick runs the checks it always ran")

    # ================================================================ 39. THE OPEN LIBRARY (2026-12-01)
    print("39. THE OPEN LIBRARY (2026-12-01, the owner: no 10-video lock, 'adapt to what's new'): ONE switch YTA_SMARTLIB_OPEN, off "
          "by default - on: no niche lock, a row fills a shot before its search only at a strong, fresh match, the rest search first")
    from studio import review as RV39
    set_need(None)
    SL.set_setting("reuse_days", 30)
    SL.set_setting("smart_reuse", True)
    os.environ.pop("YTA_SMARTLIB_OPEN", None)
    env39 = netproxy.ENV_FILE                                  # (this run's own .env - the tester's switches, never the member's)
    keep_env39 = open(env39, encoding="utf-8").read() if os.path.isfile(env39) else ""
    keep_od39 = SL.OPEN_DEFAULT
    rid39 = {}

    def wenv39(text):
        with open(env39, "w", encoding="utf-8") as fh:
            fh.write(text)

    def src39(slug, days, clips):
        """a finished video of Canyon Films (days ago) whose review kept every clip: [(shot, YouTube id, the words it shows)] -
        each kept clip one library row, its 'kept' use at the video's finish (the row's age)"""
        nm = ("one", "two", "three")
        text = " ".join(f"Clip {nm[i]} is here." for i in range(len(clips)))
        rows = [(sid, f"Clip {nm[i]}", w, [w]) for i, (sid, vid, w) in enumerate(clips)]
        ents = {str(sid): yt(vid, f"{w} in the desert", "Canyon Films", 10.0, 16.0, clip(slug, sid, w)) for sid, vid, w in clips}
        project(slug, text, rows, "Desert Landscapes", channel="Canyon Films", entries=ents, finished_days=days,
                review={"misses.json": []})
        quiet(SL.ingest, slug)
        for sid, vid, w in clips:
            rid39[vid] = next((r["id"] for r in items() if r.get("src_id") == vid), None)
    for s_, d_, c_ in (("op-s1", 1, [(1, "opArowA0001", "ochre sandstone arch"), (2, "opBrowB0002", "pale limestone scree")]),
                       ("op-s10", 10, [(1, "opFrowF0003", "narrow slot corridor sunlight")]),
                       ("op-s40", 40, [(1, "opCrowC0004", "parched cracked riverbed summer"),
                                       (2, "opDrowD0005", "tall hoodoo pillar cobalt sky"),
                                       (3, "opGrowG0006", "narrow slot corridor sunlight beam")]),
                       ("op-s90", 90, [(1, "opErowE0007", "sandy dune crest wind ripples")])):
        src39(s_, d_, c_)
    A39, B39, F39, C39, D39, G39, E39 = (rid39.get(v) for v in ("opArowA0001", "opBrowB0002", "opFrowF0003", "opCrowC0004",
                                                                 "opDrowD0005", "opGrowG0006", "opErowE0007"))
    ok(all((A39, B39, F39, C39, D39, G39, E39)), f"7 rows from 4 finished Canyon Films videos (kept 1, 10, 40 and 90 days ago): {rid39}")
    TO39 = ("The ochre sandstone arch glows at dusk. A pale limestone ledge shines in the noon glare. The parched cracked riverbed "
            "bakes in the summer haze. A tall hoodoo pillar stands under a cobalt sky. The dune crests ripple in the wind. The "
            "sunlight falls into the narrow slot corridor.")
    RO39 = [(1, "The ochre sandstone", "ochre sandstone arch dusk glow", ["ochre sandstone arch dusk glow"]),
            (2, "A pale limestone", "pale limestone ledge noon glare", ["pale limestone ledge noon glare"]),
            (3, "The parched cracked", "parched cracked riverbed summer haze", ["parched cracked riverbed summer haze"]),
            (4, "A tall hoodoo", "tall hoodoo pillar cobalt sky", ["tall hoodoo pillar cobalt sky"]),
            (5, "The dune crests", "sandy dune crest wind ripples", ["sandy dune crest wind ripples"]),
            (6, "The sunlight falls", "narrow slot corridor sunlight beam", ["narrow slot corridor sunlight beam"])]
    # the picture check's stand-in (the share of the line's words a row shows): shot 1 - A 0.6 (1 day); shot 2 - B 0.4 (1 day);
    # shot 3 - C 0.8 (40 days); shot 4 - D 1.0 (40 days); shot 5 - E 1.0 (90 days); shot 6 - F 0.8 (10 days), G 1.0 (40 days)
    project("op-new", TO39, RO39, "Desert Landscapes", channel="Open TV", status="running", out=False)
    for s_, ex_, op_ in (("op-cat", None, {"channel": ""}), ("op-com", {"commentary": True}, None), ("op-gta", {"gta6": True}, None),
                         ("op-nore", None, {"no_reuse": True})):
        project(s_, TO39, RO39[:1], "Desert Landscapes", channel="Elsewhere TV", status="running", out=False, plan_extra=ex_,
                options=op_)
    # (a) the switch: off by default - the 10-video lock exactly as before
    l39, r39 = SL.lock_status("op-new"), SL.reuse_ok("op-new")
    f0, o0 = quiet(SL.fetch_round, "op-new")
    ok(SL.OPEN_DEFAULT is False and SL.open_lib() is False and l39["open"] is False and not l39["unlocked"]
       and l39["line"] == "0/10 videos in this niche" and r39[0] is False and "locked - 0/10" in r39[1] and f0 == [] and "0/10" in o0
       and not jr(os.path.join(PJ, "op-new", "sources.json")) and SL.reuse_from() == "from 10 videos in the niche"
       and SL.reuse_ok("op-cat")[0] is False,
       f"OPEN_DEFAULT False: the switch is off by default - the niche lock as before ('{r39[1][:60]}'), a video of no niche "
       f"locked too")
    sw39, ow39 = [], []
    try:
        wenv39("YTA_SMARTLIB_OPEN=1\n")
        sw39.append(SL.open_lib())
        ow39.append(SL.open_where())
        os.environ["YTA_SMARTLIB_OPEN"] = "1"
        wenv39("YTA_SMARTLIB_OPEN=0\n")
        sw39.append(SL.open_lib())                              # (the .env line wins over the environment - netproxy._get)
        ow39.append(SL.open_where())
        wenv39("")
        sw39.append(SL.open_lib())
        ow39.append(SL.open_where())
        os.environ["YTA_SMARTLIB_OPEN"] = "off"
        sw39.append(SL.open_lib())
        os.environ.pop("YTA_SMARTLIB_OPEN", None)
        ow39.append(SL.open_where())
        SL.OPEN_DEFAULT = True                                  # (its release: on for everyone - YTA_SMARTLIB_OPEN=0 turns it off)
        sw39.append(SL.open_lib())
        os.environ["YTA_SMARTLIB_OPEN"] = "0"
        sw39.append(SL.open_lib())
    finally:
        SL.OPEN_DEFAULT = keep_od39
        os.environ.pop("YTA_SMARTLIB_OPEN", None)
        wenv39(keep_env39)
    ok(sw39 == [True, False, True, False, True, False],
       f"ONE switch, read at once: .env's YTA_SMARTLIB_OPEN=1 on, its 0 beats the environment's 1, the environment's 1 / off, "
       f"OPEN_DEFAULT True (the release) on and YTA_SMARTLIB_OPEN=0 off ({sw39})")
    ok(ow39 == [f"YTA_SMARTLIB_OPEN=1 in {env39}", f"YTA_SMARTLIB_OPEN=0 in {env39}",
                f"YTA_SMARTLIB_OPEN=1 in this console's environment (no line in {env39})",
                "YTA_SMARTLIB_OPEN not set - OPEN_DEFAULT (off)"],
       f"open_where says where THIS process read the switch - the env file netproxy reads (YTA_NETPROXY_ENV's, else .env: the "
       f"timed run's check b, the smart-open fix review), the console's environment, or not set ({ow39[2][:70]})")
    ok(SL.STRONG == RV39.POOL_FILL_MIN == 0.5 and SL.STRONG > SL.FLOOR and SL.STALE_DAYS == 2 * SL.REUSE_DAYS
       and SL.strong_bar(0) == 0.5 and SL.strong_bar(30) == 0.75 and 0.89 < SL.strong_bar(59.9) < 0.9
       and SL.strong_bar(60) is None and SL.strong_bar(90) is None and SL.strong_bar(None) is None
       and SL.strong_bar(float("nan")) is None and SL.strong_bar(-3) == 0.5,
       "the bar: STRONG 0.5 (= review.POOL_FILL_MIN, above FLOOR 0.3) for a row kept today, 0.75 kept 30 days ago, 0.90 just "
       "before STALE_DAYS (60 = 2 x REUSE_DAYS), never one kept 60+ days ago, nor one of no known age")
    lg39 = lambda p: math.log(p / (1.0 - p))
    step39 = [lg39(SL.strong_bar(d_ + 10)) - lg39(SL.strong_bar(d_)) for d_ in (0, 10, 20, 30, 40)]
    cs39 = [round((lg39(SL.strong_bar(d_)) + 12.932) / 117.331, 4) for d_ in (0, 30, 59)]
    ok(all(abs(x - math.log(3) / 3) < 0.002 for x in step39) and cs39[0] < cs39[1] < cs39[2] < 0.13,
       f"...on the model's own logit (the smart-open review): every 10 days the bar asks the same step more of the picture "
       f"check's evidence ({[round(x, 3) for x in step39]}) - at SigLIP's scale / bias the cosine it needs goes {cs39}, never "
       f"the 0.149 a straight line in the score asked at 59 days")
    os.environ["YTA_SMARTLIB_OPEN"] = "1"                      # (on for the rest of this section - off again at its end)
    try:
        # (b) no niche lock - every other rule of reuse_ok still says no
        l39 = SL.lock_status("op-new")
        ok(SL.open_lib() and l39["open"] and l39["unlocked"] and l39["reuse"] and "/10" not in l39["line"]
           and l39["line"] == "open from your first video - 0 finished video(s) in this niche"
           and SL.reuse_ok("op-new") == (True, "") and SL.reuse_ok("op-cat") == (True, "")
           and SL.reuse_from() == "open from the first video",
           f"switch on: no niche lock - a niche with no finished video and a video of no niche reuse from the first ('{l39['line']}')")
        SL.set_setting("smart_reuse", False)
        try:
            off39 = SL.reuse_ok("op-new")
        finally:
            SL.set_setting("smart_reuse", True)
        os.environ["YTA_NO_SMARTLIB"] = "1"
        try:
            kill39 = SL.reuse_ok("op-new")
        finally:
            os.environ.pop("YTA_NO_SMARTLIB", None)
        SL.UNLOCKED = False
        try:
            soon39 = SL.reuse_ok("op-new")
        finally:
            SL.UNLOCKED = True
        ok(off39[0] is False and "reuse is off" in off39[1] and kill39 == (False, SL.OFF) and soon39 == (False, SL.COMING)
           and all(SL.reuse_ok(s_) == (False, "") for s_ in ("op-com", "op-gta", "op-nore")),
           "...every other rule holds, in order: reuse off, the kill switch, the release switch, a commentary / GTA 6 / no-reuse video")
        cxo39 = cx38("op-new")
        tr39, otr39 = quiet(SL.tier, cxo39)
        fl39 = SL.Fill("op-new", os.path.join("projects", "op-new"), cxo39.plan, {})
        ok(tr39 is not None and not otr39.strip() and fl39.ok,
           "...the redo tier and review fill have no niche lock either (a niche with no finished video)")
        # (c) the round: a row before the search only at a strong, fresh match - every old rule first (_best)
        seen39, keep_best39 = [], SL._best

        def best39(rd, s, extra=None):
            got = keep_best39(rd, s, extra)
            seen39.extend((s.get("id"), r["id"]) for _, r in (got or []))
            return got
        SL._best = best39
        try:
            fo39, oo39 = quiet(SL.fetch_round, "op-new")
        finally:
            SL._best = keep_best39
        rg39 = jr(os.path.join(PJ, "op-new", "sources.json"))
        lib39 = {k: v.get("lib") for k, v in rg39.items()}
        ok(fo39 == [1, 4, 6] and lib39 == {"1": A39, "4": D39, "6": F39},
           f"only strong, fresh matches fill a shot before its search: A 0.6 (kept 1 day ago, needs 0.51), D 1.0 (40 days, needs "
           f"0.81), F 0.8 (10 days, needs 0.59) - {fo39} {lib39}")
        ok(all(k not in rg39 for k in ("2", "3", "5")),
           "...a weak row (B 0.4, 1 day), an old one (C 0.8 at 40 days) and a stale one (E 1.0 at 90 days) leave their shots to "
           "the search")
        ok(lib39.get("6") == F39 and (6, G39) in seen39,
           "freshness ranks: shot 6 takes F (0.8, 10 days) over G (1.0, 40 days) - its score minus the age term is higher")
        ok(seen39 and all((int(k), v) in seen39 for k, v in lib39.items()),
           "every pick passed the round's own filters and FLOOR first (_best: kind, licence, the avoid lists, this video, the 30-day "
           "rule, length, archive, the entity / subject rule) - the open library only narrows what they let through")
        ok("[fetch] your library: 3 of 6 shots (no search, no download): 1,4,6" in oo39
           and "the open library (YTA_SMARTLIB_OPEN): only a strong, fresh match fills a shot before its search" in oo39
           and "3 other shot(s) with a weaker or older row are searched fresh first, your library their fallback after the search"
           in oo39 and f"shot 6: your library #{F39} " in oo39
           and "last kept 10 day(s) ago - a strong, fresh match needs 0.59" in oo39
           and "last kept 40 day(s) ago - a strong, fresh match needs 0.81" in oo39 and re.search(r"after the search \(\d+ s\)", oo39),
           "the round says why, shot by shot, and how many shots it left to the search (this selftest: the community library off) "
           "- with its seconds (the timed run): " + next((l for l in oo39.splitlines() if "of 6 shots" in l), "")[-170:])
        ok(f"shot 2: your library #{B39} waits (match 0.400, last kept 1 day(s) ago - a strong, fresh match needs 0.51): this shot "
           f"is searched fresh first, your library its fallback after the search" in oo39
           and f"shot 3: your library #{C39} waits (match 0.800, last kept 40 day(s) ago - a strong, fresh match needs 0.81)" in oo39
           and f"shot 5: your library #{E39} waits (match 1.000, last kept 90 day(s) ago - a row kept 60+ days ago never goes "
               f"before its search)" in oo39,
           "...and one line for each shot it leaves to the search: its best row's score, age and bar - the good rows the bar "
           "skipped, for the timed run")
        os.environ.pop("YTA_NO_COMMUNITYLIB", None)            # (the community library on: where the shots it leaves go next)
        try:
            project("op-cl", TO39, RO39, "Desert Landscapes", channel="Community TV", status="running", out=False)
            fc39, oc39 = quiet(SL.fetch_round, "op-cl")
            stc39 = quiet(SL.main, ["status", "op-cl"])[1]
            slc39 = SL.show_line("op-cl")
        finally:
            os.environ["YTA_NO_COMMUNITYLIB"] = "1"
        ok(fc39 == [1, 4, 6] and "3 other shot(s) with a weaker or older row go on to the community library and a fresh search "
           "first, your library their fallback after the search" in oc39
           and f"shot 2: your library #{B39} waits (match 0.400, last kept 1 day(s) ago - a strong, fresh match needs 0.51): this "
               f"shot goes on to the community library and a fresh search first" in oc39
           and "every other shot goes on to the community library and a fresh search first" in stc39
           and "every other shot goes on to the community library and a fresh search, your library its fallback" in slc39,
           "the community library on (every member's default): the round, status and show say the shots it leaves go on to the "
           "community library's own round and a fresh search - never 'searched fresh' alone (the smart-open review)")
        ok(sorted(u["shot"] for u in uses() if u["slug"] == "op-new" and u["how"] == "picked") == [1, 4, 6],
           "...the uses recorded at once (the 30-day rule)")
        # (d) the lines: no X/10 anywhere while the switch is on
        sl39 = SL.show_line("op-new")
        st39 = quiet(SL.main, ["status", "op-new"])[1]
        sa39 = quiet(SL.main, ["status"])[1]
        se1, se2, se3 = (quiet(SL.main, ["search", "op-new", str(i)])[1] for i in (1, 2, 3))
        ok("the open library" in sl39 and "open from your first video" in sl39 and "/10" not in sl39
           and "3 shot(s) of this video came from your library: 1,4,6" in sl39,
           f"app.status show's SMART FINDER line: {sl39[:150]}")
        ok("open from your first video" in st39 and "YTA_SMARTLIB_OPEN" in st39 and "/10" not in st39
           and "is searched fresh first, your library its fallback after the search" in st39
           and "the open library is on (YTA_SMARTLIB_OPEN - the owner's timed run only)" in sa39
           and "reuse on from the first video" in sa39 and "0.75 for one kept 30 days ago" in sa39
           and "within one channel the bar starts there" in sa39 and "0.90 at 59 days" in sa39
           and "a reuse the review kept never makes a row fresh again" in sa39 and "before the closest clip" in sa39
           and "finished video(s) in this niche" in sa39 and not re.search(r"\d+/10 videos in this niche", sa39)
           and f"its switch: YTA_SMARTLIB_OPEN=1 in this console's environment (no line in {env39})" in sa39
           and "app.open --restart and the page's Restart keep the old studio's environment" in sa39,
           "status <slug> / status: the open library - its bar on the model's scale, where a one-channel member's bar starts, where "
           "the other shots go - the videos per niche counted, never an X/10; and where it read the switch (the timed run's check b)")
        row39 = lambda out, rid: next((l for l in out.splitlines() if l.strip().startswith(f"#{rid} ")), "")
        ok("before the search (last kept 1 day(s) ago: a strong, fresh match needs 0.51)" in row39(se1, A39)
           and "after the search only (last kept 1 day(s) ago: a strong, fresh match needs 0.51)" in row39(se2, B39)
           and "after the search only (last kept 40 day(s) ago: a strong, fresh match needs 0.81)" in row39(se3, C39)
           and "the open library" in se1.splitlines()[0],
           f"search says before or after the search for each row, and why: {row39(se2, B39).strip()[-90:]}")
        # (e) after the search the library is the fallback at FLOOR, of any age (THE HARD SHOT's pick - fetch._lib_after uses it,
        # before the closest clip - and review fill); BEFORE a redo's search the redo tier holds the round's own gate (the
        # smart-open review: a 40-day-old 0.8 row never fills a review's miss ahead of the redo's new search)
        th39 = quiet(SL.tier, cxo39, hard=True)[0]
        eh39 = th39.pick(cxo39, 1, cxo39.plan["shots"][1], lambda m: None, None, hard=True) if th39 else None
        er39, oer39 = quiet(tr39.pick, cxo39, 2, cxo39.plan["shots"][2], print, None) if tr39 else (None, "")
        ed39, oed39 = quiet(tr39.pick, cxo39, 3, cxo39.plan["shots"][3], print, None) if tr39 else (None, "")
        ea39 = th39.pick(cxo39, 2, cxo39.plan["shots"][2], lambda m: None, None, hard=True) if th39 else None
        ok((eh39 or {}).get("lib") == B39 and (eh39 or {}).get("lib_hard") is True
           and (ea39 or {}).get("lib") == C39 and (ea39 or {}).get("lib_hard") is True,
           f"after the search the library still fills at FLOOR, any age: the weak B (0.4) and the old C (0.8 at 40 days) - "
           f"({(eh39 or {}).get('lib')}, {(ea39 or {}).get('lib')})")
        ok(er39 is None and f"your library #{C39} waits (match 0.800, last kept 40 day(s) ago - a strong, fresh match needs 0.81): "
           f"this redo shot is searched fresh first" in oer39 and (ed39 or {}).get("lib") == D39 and not (ed39 or {}).get("lib_hard")
           and "last kept 40 day(s) ago - a strong, fresh match needs 0.81) - no search, no download" in oed39,
           f"the redo tier before a redo's search: only a strong, fresh match (D 1.0 at 40 days, {(ed39 or {}).get('lib')}) - the "
           f"old C (0.8 at 40 days) waits for the redo's new search, its line says so: {oer39.strip()[:120]}")
        # (f) the same video under today's rule (switch off, an unlocked niche): every shot with a row at FLOOR, before any search
        os.environ.pop("YTA_SMARTLIB_OPEN", None)
        set_need(0)
        try:
            project("op-old", TO39, RO39, "Desert Landscapes", channel="Old Rules TV", status="running", out=False)
            fd39, od39 = quiet(SL.fetch_round, "op-old")
        finally:
            set_need(None)
            os.environ["YTA_SMARTLIB_OPEN"] = "1"
        ld39 = {k: v.get("lib") for k, v in jr(os.path.join(PJ, "op-old", "sources.json")).items()}
        ok(fd39 == [1, 2, 3, 4, 5, 6] and ld39 == {"1": A39, "2": B39, "3": C39, "4": D39, "5": E39, "6": G39}
           and "searched fresh" not in od39 and "last kept" not in od39,
           f"the switch off (an unlocked niche): today's round fills all 6 before any search - the weak B, the 90-day-old E, and G "
           f"over the fresher F ({fd39})")
        # (g) the age is the last time a review KEPT the row: a row kept again is fresh again - a pick alone is not
        SL.add_use(E39, "op-elsewhere", "channel:elsewhere", "channel:elsewhere", 1, time.time() - 2 * DAY, "kept")
        SL.add_use(C39, "op-elsewhere", "channel:elsewhere", "channel:elsewhere", 3, time.time(), "picked")
        project("op-fresh", TO39, RO39, "Desert Landscapes", channel="Fresh TV", status="running", out=False)
        rd39 = SL._Round("op-fresh", os.path.join("projects", "op-fresh"))
        by39 = {r["id"]: r for r in rd39.rows}
        ag39 = {k: rd39.age(by39[k]) for k in (A39, F39, C39, D39, E39)}
        ok(all(abs(ag39[k] - d) < 0.05 for k, d in ((A39, 1), (F39, 10), (C39, 40), (D39, 40), (E39, 2))),
           f"_Round.age: the days since a review last KEPT the row - E kept again 2 days ago is 2 days old, C picked today is "
           f"still 40 ({ {k: round(v, 2) for k, v in ag39.items()} })")
        ff39, of39 = quiet(SL.fetch_round, "op-fresh")
        lf39 = {k: v.get("lib") for k, v in jr(os.path.join(PJ, "op-fresh", "sources.json")).items()}
        ok(ff39 == [1, 4, 5, 6] and lf39.get("5") == E39 and "3" not in lf39,
           f"...so E fills its shot before the search again, C still does not ({ff39})")
        # (g2) a REUSE of the row that a review kept never makes it fresh again (the smart-open review): a finished video whose
        # shot 1 was the library's C (picked a day before its finish), its review kept it - the ingest records "kept_lib"
        uid39 = SL.lib_uid()
        er39b = dict(yt("opCrowC0004", "parched cracked riverbed summer in the desert", "Canyon Films", 10.0, 16.0,
                        clip("op-reuse", 1, "parched cracked riverbed summer")), lib=C39, lib_uid=uid39, query="library")
        project("op-reuse", "Clip one is here.", [(1, "Clip one", "parched cracked riverbed summer",
                                                    ["parched cracked riverbed summer"])], "Desert Landscapes",
                channel="Reuse TV", entries={"1": er39b}, finished_days=0, review={"misses.json": []})
        SL.add_use(C39, "op-reuse", "channel:reuse tv", "niche:desert landscapes", 1, time.time() - DAY, "picked")
        n_items39 = len(items())
        quiet(SL.ingest, "op-reuse")
        u39 = next((u for u in uses() if u["item"] == C39 and u["slug"] == "op-reuse"), {})
        project("op-fresh2", TO39, RO39, "Desert Landscapes", channel="Fresh Two TV", status="running", out=False)
        rd39b = SL._Round("op-fresh2", os.path.join("projects", "op-fresh2"))
        ag39b = rd39b.age(next(r for r in rd39b.rows if r["id"] == C39))
        ff39b, of39b = quiet(SL.fetch_round, "op-fresh2")
        lf39b = {k: v.get("lib") for k, v in jr(os.path.join(PJ, "op-fresh2", "sources.json")).items()}
        ok(u39.get("how") == "kept_lib" and len(items()) == n_items39 and abs(ag39b - 40) < 0.05 and "3" not in lf39b
           and f"shot 3: your library #{C39} waits (match 0.800, last kept 40 day(s) ago" in of39b,
           f"a library pick the review kept is 'kept_lib' (its use - the 30-day rule counts it), never a fresh keep: C is still "
           f"{ag39b:.0f} days old and still waits for the next video's search ({ff39b}) - the reviewer's 90-day row no longer turns "
           f"0 days old")
        from studio import communitylib as CL39
        ok(any(r_.get("src_id") == "opCrowC0004" for r_ in CL39.rows_for("op-reuse")[0]),
           "...and the community library still gets a reused row its review kept (rows_for: 'kept' and 'kept_lib')")
        # (g3) ONE CHANNEL (the smart-open review): a member whose videos share one channel gets a row back in that channel only
        # after REUSE_DAYS - so its bar starts at 0.75 there (30 days), never at 0.5: Canyon Films' own next video
        project("op-one", TO39, RO39, "Desert Landscapes", channel="Canyon Films", status="running", out=False)
        fo39c, oo39c = quiet(SL.fetch_round, "op-one")
        lo39c = {k: v.get("lib") for k, v in jr(os.path.join(PJ, "op-one", "sources.json")).items()}
        w39a, w39b = refused("op-one", 1, A39), refused("op-one", 2, B39)
        rd39c = SL._Round("op-one", os.path.join("projects", "op-one"))
        mine39 = (A39, B39, F39, C39, D39, G39)                 # (the rows only Canyon Films' own videos kept - E was kept elsewhere)
        bars39 = [SL.strong_bar(rd39c.age(r)) for r in rd39c.rows if r["id"] in mine39 and r["id"] not in rd39c.recent]
        ok(fo39c == [4, 5, 6] and lo39c == {"4": D39, "5": E39, "6": G39} and w39a and "this channel 1 day(s) ago" in w39a
           and w39b and "30 days" in w39b and f"shot 3: your library #{C39} waits (match 0.800, last kept 40 day(s) ago - a strong, "
           f"fresh match needs 0.81)" in oo39c and {A39, B39, F39} <= set(rd39c.recent) and len(bars39) == 3
           and min(bars39) >= 0.75,
           f"one channel: the rows its own videos kept 1 and 10 days ago never come back within 30 days (the 30-day rule), so every "
           f"row it may use is 30+ days past its keep and needs 0.75 or more (here {bars39}): D and G (1.0) fill shots 4 and 6, "
           f"E (kept again elsewhere 2 days ago) shot 5, C (0.8) waits ({fo39c})")
        # (g4) THE OLD LABEL (the smart-open fix review): an ingest from before "kept_lib" wrote every library reuse a review kept as
        # "kept" (with its pick's time) and nothing relabels it - _Round reads it as the reuse it was when that video's sources.json
        # names this library's row on the shot; a search's own find of the same window in another video is still a fresh keep
        age39 = lambda rid: (lambda rd: rd.age(next(r for r in rd.rows if r["id"] == rid)))(   # noqa: E731
            SL._Round("op-fresh2", os.path.join("projects", "op-fresh2")))
        project("op-found", "Clip one is here.",
                [(1, "Clip one", "parched cracked riverbed summer", ["parched cracked riverbed summer"])],
                "Desert Landscapes", channel="Found TV", status="running", out=False,
                entries={"1": yt("opCrowC0004", "parched cracked riverbed summer in the desert", "Canyon Films", 10.0, 16.0,
                                 clip("op-found", 1, "parched cracked riverbed summer"))})
        with SL._conn() as c_:
            c_.execute("UPDATE uses SET how='kept' WHERE item=? AND slug='op-reuse'", (C39,))
        try:
            ag39d = age39(C39)
            SL.add_use(C39, "op-found", "channel:found tv", "niche:desert landscapes", 1, time.time() - 3 * DAY, "kept")
            ag39f = age39(C39)
        finally:
            with SL._conn() as c_:
                c_.execute("UPDATE uses SET how='kept_lib' WHERE item=? AND slug='op-reuse'", (C39,))
                c_.execute("DELETE FROM uses WHERE item=? AND slug='op-found'", (C39,))
        ok(abs(ag39d - 40) < 0.05 and abs(ag39f - 3) < 0.05 and abs(age39(C39) - 40) < 0.05,
           f"a reuse an old ingest wrote 'kept' (op-reuse's shot 1 names library row C) never makes C fresh: still "
           f"{ag39d:.1f} days old - a search's own find of C's window in another video (op-found, no 'lib') is a keep: "
           f"{ag39f:.1f} days")
        # (g5) A PICK A REDO REPLACED (the smart-open fix review): THE OPEN LIBRARY's stand-in that --retry-skipped searched again and
        # found a clip for never shipped - fetch._redo_end makes its "picked" use "replaced" (smartlib.replaced), and the 30-day
        # rule reads it like a refused one: only while its clip is still on a screen of that video (_on_screen)
        uid39s = SL.lib_uid()
        swp39 = os.path.join(PJ, "op-swap", "sources.json")
        project("op-swap", TO39, RO39[:1], "Desert Landscapes", channel="Swap TV", status="running", out=False,
                entries={"1": yt("opSwap00001", "the ochre arch from a fresh search", "Fresh Films", 1.0, 7.0,
                                 clip("op-swap", 1, "ochre sandstone arch dusk glow"))})
        SL.add_use(A39, "op-swap", "channel:swap tv", "niche:desert landscapes", 1, time.time() - DAY, "picked")
        project("op-swap2", TO39, RO39[:1], "Desert Landscapes", channel="Swap TV", status="running", out=False)
        held39 = A39 in SL._Round("op-swap2", os.path.join("projects", "op-swap2")).recent
        rp39 = [SL.replaced({"lib": A39, "lib_uid": "0123456789abcdef"}, "op-swap", 1),   # (another library's row: nothing)
                SL.replaced({"lib": A39, "lib_uid": uid39s}, "op-swap", 1),
                SL.replaced({"lib": A39, "lib_uid": uid39s}, "op-swap", 1)]               # (only a "picked" use, once)
        how39 = next((u["how"] for u in uses() if u["item"] == A39 and u["slug"] == "op-swap"), None)
        free39 = A39 not in SL._Round("op-swap2", os.path.join("projects", "op-swap2")).recent
        keep_sw39 = jr(swp39)
        jw(swp39, {"1": dict(yt("opArowA0001", "ochre sandstone arch in the desert", "Canyon Films", 10.0, 16.0,
                                "media/shot_1.mp4"), lib=A39, lib_uid=uid39s)})
        back39 = A39 in SL._Round("op-swap2", os.path.join("projects", "op-swap2")).recent
        jw(swp39, keep_sw39)
        SL.add_use(C39, "op-swap", "channel:swap tv", "niche:desert landscapes", 2, time.time() - DAY, "kept_lib")
        try:
            kept39 = [SL.replaced({"lib": C39, "lib_uid": uid39s}, "op-swap", 2),
                      next((u["how"] for u in uses() if u["item"] == C39 and u["slug"] == "op-swap"), None)]
        finally:
            with SL._conn() as c_:                                  # (C's other checks never see this use)
                c_.execute("DELETE FROM uses WHERE item=? AND slug='op-swap'", (C39,))
        ok(held39 and rp39 == [False, True, False] and how39 == "replaced" and free39 and back39 and kept39 == [False, "kept_lib"],
           f"a library pick a redo replaced: its use 'picked' -> 'replaced' (this library's row only, once) and the channel's next "
           f"video may take the row again - unless that video shows it again (on screen: held); a kept use stays as it is "
           f"({rp39}, {how39}, held before {held39}, back on screen {back39}, {kept39})")
        # (h) the old rules: the 30-day rule, the copy checks, the licence mode
        project("op-30", TO39, RO39, "Desert Landscapes", channel="Open TV", status="running", out=False)
        w39 = refused("op-30", 1, A39)
        f30, o30 = quiet(SL.fetch_round, "op-30")
        l30 = {k: v.get("lib") for k, v in jr(os.path.join(PJ, "op-30", "sources.json")).items()}
        ok(w39 and "30 days" in w39 and f30 == [5, 6] and l30 == {"5": E39, "6": G39},
           f"the 30-day rule holds: Open TV's next video never gets A, D or F again ({w39[:70] if w39 else w39}) - shot 6 takes "
           f"G, the strong row it may still use ({f30})")
        fa39 = os.path.join(LIBD, next(r for r in items() if r["id"] == A39)["file"])
        flag(fa39, overlay="another channel's logo")
        try:
            project("op-mark", "The ochre sandstone arch glows at dusk.", RO39[:1], "Desert Landscapes", channel="Mark TV",
                    status="running", out=False)      # (one short line: the row's 6 s cover it)
            fm39, om39 = quiet(SL.fetch_round, "op-mark")
        finally:
            FLAGS.pop(md5(fa39), None)
        ok(fm39 == [] and f"your library #{A39} left out - another channel's logo" in om39
           and not jr(os.path.join(PJ, "op-mark", "sources.json")),
           f"the first fetch's own checks still run on a strong, fresh row (a mark: left out - the shot searches): {fm39} "
           f"{om39.strip()[-200:]}")
        ok("none of its rows passed for these 1 shots - 1 shot(s) whose strong, fresh row a check left out (its line above) "
           "search as before - the open library (YTA_SMARTLIB_OPEN) (" in om39 and "nothing in it fits" not in om39,
           f"...and its last line counts that shot as left out by a check - never 'nothing fits' (the smart-open review): "
           f"{om39.strip().splitlines()[-1][:170]}")
        sil39 = [quiet(SL.fetch_round, s_) for s_ in ("op-com", "op-gta", "op-nore")]
        ok(all(f_ == [] and not o_.strip() for f_, o_ in sil39),
           "a commentary / GTA 6 / no-reuse video never hears of the library, switch on or off")
        # (h2) THE 30-DAY RULE ACROSS THE TWO LIBRARIES - a picture by its url, never by a dHash alone (the smart-open fix review):
        # the Moon, Jupiter, a glow on black hash a bit apart (fetch.PIC_DEGEN) - a community row of ANOTHER picture is no twin
        moon39 = "https://commons.wikimedia.org/wiki/File:Full_Moon_op39.jpg"
        picture(os.path.join(PJ, "op-moon", "media", "shot_1.jpg"), 3901, words="full moon night sky")
        project("op-moon", "Clip one is here.", [(1, "Clip one", "full moon night sky", ["full moon night sky"], "image")],
                "Night Sky", channel="Moon TV", finished_days=5, review={"misses.json": []},
                entries={"1": {"platform": "wikimedia", "title": "File:Full Moon op39.jpg", "license": "CC BY-SA 4.0",
                               "author": "A. Photographer", "url": moon39, "file": "media/shot_1.jpg", "from": 0, "to": 0,
                               "kind": "image", "query": "full moon"}})
        quiet(SL.ingest, "op-moon")
        mid39 = next((r["id"] for r in items() if r.get("url") == moon39), None)
        with SL._conn() as c_:                                      # (a planet-like picture: its dHash is the box's shape)
            c_.execute("UPDATE items SET dhash='0f0f0f0f0f0f0f0f' WHERE id=?", (mid39,))
        project("op-moon2", "Clip one is here.", [(1, "Clip one", "a planet in the night sky", ["planet night sky"], "image")],
                "Night Sky", channel="Moon TV", status="running", out=False)
        rd39m = SL._Round("op-moon2", os.path.join("projects", "op-moon2"))
        jup39 = {"kind": "image", "platform": "wikimedia", "url": "https://commons.wikimedia.org/wiki/File:Jupiter_op39.jpg",
                 "dhash": "0f0f0f0f0f0f0f0e"}
        tw39 = [rd39m.twin_recent(dict(jup39, id=-88)), rd39m.own_twin(dict(jup39, id=-89)),
                rd39m.twin_recent(dict(jup39, id=-90, url=moon39, dhash="ffff0000ffff0000")),
                rd39m.own_twin(dict(jup39, id=-91, url=moon39, dhash="ffff0000ffff0000"))]
        ok(mid39 is not None and mid39 in rd39m.recent and tw39[0] is None and tw39[1] is None
           and (tw39[2] or (None, None, None))[1:] == ("op-moon", mid39) and tw39[3] == mid39,
           f"a community picture of Jupiter (its dHash 1 bit from the Moon row's) is no twin of the Moon this channel used 5 days "
           f"ago - neither held by the 30-day rule nor by the Moon row's bar; the Moon's own url is ({tw39})")
        # (i) the page: open in both answers, the form's line and the card's words - 4 new strings in the 7 languages
        import flask
        from app import smartlib_api as SAPI39
        fa39_ = flask.Flask("sf_test39")
        fa39_.register_blueprint(SAPI39.bp)
        tc39 = fa39_.test_client()
        g39, k39 = tc39.get("/api/smartlib").get_json() or {}, tc39.get("/api/smartlib/lock?channel=Open%20TV").get_json() or {}
        os.environ.pop("YTA_SMARTLIB_OPEN", None)
        try:
            g39o, k39o = tc39.get("/api/smartlib").get_json() or {}, tc39.get("/api/smartlib/lock?channel=Open%20TV").get_json() or {}
        finally:
            os.environ["YTA_SMARTLIB_OPEN"] = "1"
        ok(g39.get("open") is True and k39.get("open") is True and k39.get("unlocked") is True and g39o.get("open") is False
           and k39o.get("open") is False and k39o.get("unlocked") is False,
           f"GET /api/smartlib and the form's lock line carry open (on: {k39.get('open')}, off: {k39o.get('open')})")
        lk39 = {s_: tc39.get(f"/api/smartlib/lock?channel=Open%20TV&style={s_}").get_json() or {}
                for s_ in ("documentary", "movie", "comiclore", "gamehype", "gta_hype", "gta_countdown")}
        SL.set_setting("smart_reuse", False)
        try:
            lkoff39 = tc39.get("/api/smartlib/lock?channel=Open%20TV&style=documentary").get_json() or {}
        finally:
            SL.set_setting("smart_reuse", True)
        ok(lk39["documentary"].get("reuse") is True and lk39["documentary"].get("never") is False
           and all(lk39[s_].get("never") is True and lk39[s_].get("reuse") is False and lk39[s_].get("open") is True
                   for s_ in ("movie", "comiclore", "gamehype", "gta_hype", "gta_countdown"))
           and lkoff39.get("reuse") is False and lkoff39.get("never") is False and lkoff39.get("open") is True,
           f"the form's lock line: a movie / comic / game explainer and a GTA 6 style never reuse (never: true), the member's reuse "
           f"turned off says reuse: false - the page never says 'on from your first video' for them (the smart-open review): "
           f"{ {s_: (v.get('never'), v.get('reuse')) for s_, v in lk39.items()} }, off {lkoff39.get('reuse')}")
        sfj39 = open(os.path.join(ROOT, "app", "static", "smartfinder.js"), encoding="utf-8").read()
        ok('if (j.released && j.never) { box.innerHTML = th("sf.line_never"); return; }' in sfj39
           and 'if (j.released && j.open) { box.innerHTML = j.reuse === false ? th("sf.line_off") : th("sf.line_free"); return; }'
           in sfj39 and 'j.unlocked ? (j.reuse === false ? th("sf.line_off") : th("sf.line_open"))' in sfj39
           and sfj39.index('th("sf.line_never")') < sfj39.index('th("sf.line_free")')
           and 'd.open ? th("sf.card_niche_open", {niche: x.label, n: x.count})' in sfj39
           and 'd.open ? (cm.on && cm.share ? th("sf.card_intro_open_shared") : th("sf.card_intro_open"))' in sfj39
           and 'cm.on && cm.share ? th("sf.card_intro_shared") : th("sf.card_intro")' in sfj39,
           "the page: the form's line and the card say 'from your first video' while open (never an X/10) - a request that never "
           "reuses (GTA 6, commentary) or a member who turned reuse off gets its own line - the old words otherwise")
        tx39 = {lg: json.load(open(os.path.join(ROOT, "app", "static", "i18n", lg + ".json"), encoding="utf-8"))
                for lg in ("en", "de", "es", "pt-BR", "fr", "nl", "ar")}
        ks39 = ("sf.line_free", "sf.card_intro_open", "sf.card_intro_open_shared", "sf.card_niche_open", "sf.line_off",
                "sf.line_never")
        ok(all(str(tx39[lg].get(k) or "").strip() for lg in tx39 for k in ks39)
           and all(set(re.findall(r"\{\w+\}", tx39[lg]["sf.card_niche_open"])) == {"{niche}", "{n}"}
                   and not re.findall(r"\{\w+\}", tx39[lg]["sf.line_free"] + tx39[lg]["sf.card_intro_open"]
                                      + tx39[lg]["sf.line_off"] + tx39[lg]["sf.line_never"]) for lg in tx39)
           and all("CC BY-SA" in tx39[lg]["sf.card_intro_open_shared"] and "CC0" in tx39[lg]["sf.card_intro_open_shared"]
                   and tx39[lg]["sf.card_intro_open_shared"].endswith(tx39[lg]["sf.card_intro_shared"][-60:]) for lg in tx39)
           and not any(re.search(r"\b10\b", tx39[lg][k]) for lg in tx39 for k in ks39)
           and all("community" in tx39["en"][k] and "searched fresh." not in tx39["en"][k]
                   for k in ("sf.line_free", "sf.card_intro_open", "sf.card_intro_open_shared"))
           and all(len({tx39[lg][k] for lg in tx39}) == 7 for k in ("sf.line_free", "sf.line_off", "sf.line_never")),
           "the 6 open-library strings in all 7 languages (each its own words): the same {params}, the sharing words kept word for "
           "word, no '10 videos' - and the other shots 'look further first: the community library, then a fresh search'")
        # (j) the docs say it
        mv39 = open(os.path.join(ROOT, ".claude", "skills", "make-video", "SKILL.md"), encoding="utf-8").read()
        dm39 = " ".join(SL.__doc__.split())
        ok(all(w in dm39 for w in ("THE OPEN LIBRARY", "YTA_SMARTLIB_OPEN", "OPEN_DEFAULT", "STRONG = 0.5", "STALE_DAYS (60)",
                                   "app/static/guide/index.html", "the 30-day rule (REUSE_DAYS"))
           and "**The open library**" in mv39 and "YTA_SMARTLIB_OPEN" in mv39,
           "the module text and the make-video skill say what the switch does, its numbers and what its release changes")
        ok(all(w in dm39 for w in ("WITHIN ONE CHANNEL the bar starts at 0.75", '"kept_lib"', "_lib_after", "CUT_SKIP",
                                   "_Round.own_twin", "_Round.twin_recent", "_reused", '"replaced"', "never by a dHash alone"))
           and all(w in mv39 for w in ("within one channel the bar starts", "the redo tier only a strong, fresh match before the "
                                                                              "redo's search")),
           "the module text and the make-video skill say how the open library ages a row (a reuse never makes it fresh - nor an "
           "old ingest's 'kept' reuse), where a row goes after the search, what a replaced pick holds and what a twin is")
        # (the timed-run words hold only BEFORE the release - the smart-open fix review: after it, "never set on a member's PC" and
        # "the one deliberate exception" are wrong; the release rewords them into how YTA_SMARTLIB_OPEN=0 turns it off on one PC)
        timed39 = (("The switch is for that run only, never set on a member's PC", "the one deliberate exception is THE OPEN LIBRARY's "
                    "YTA_SMARTLIB_OPEN"), ("for the owner's timed run only, never set on a member's PC",))
        if SL.OPEN_DEFAULT:
            ok(not any(w in dm39 for w in timed39[0]) and not any(w in mv39 for w in timed39[1])
               and "YTA_SMARTLIB_OPEN=0" in dm39 and "YTA_SMARTLIB_OPEN=0" in mv39,
               "the release (OPEN_DEFAULT True) reworded the timed-run words of the module text and the make-video skill - each says "
               "how YTA_SMARTLIB_OPEN=0 turns the open library off on one PC")
        else:
            ok(all(w in dm39 for w in timed39[0] + ("the line YTA_SMARTLIB_OPEN=1 goes into the env file the studio READS",
                                                    "YTA_NETPROXY_ENV", "Never a console variable alone", "app/server.py _ENV0",
                                                    "open_where", "different channel names", "take B fetches BEFORE take A's join",
                                                    "A copy of the library per take (YTA_SMARTLIB_DIR) reaches a take only through "
                                                    "the studio's own environment"))
               and all(w in mv39 for w in timed39[1] + ("`YTA_SMARTLIB_OPEN=1` line in the env file the studio reads",
                                                        "YTA_NETPROXY_ENV", "never a console variable alone",
                                                        "keep the old studio's environment", "different channel names",
                                                        "take B fetches before take A's join", "YTA_SMARTLIB_DIR")),
               "the timed run is written down (the switch's line in the env file the studio reads - YTA_NETPROXY_ENV's, else .env -, "
               "never a console variable alone, status and where it read the switch, the fetch log's own proof, A / B takes on "
               "separate channels with B fetched before A's join, a library copy only from the studio's environment) and the switch "
               "is the owner's timed run only - in the module text and the make-video skill")
        # (k) THE RELEASE LIST (the smart-open review): every text that states the 10-video lock as the default - while
        # OPEN_DEFAULT is False each must still say it (the list is complete: a text edited before the release breaks this check),
        # and the release (OPEN_DEFAULT True) fails while any one of them is left
        rel39 = {"the guide's footage step": ("app/static/guide/index.html", "once you have 10 finished videos in one niche"),
                 "the guide's niche note": ("app/static/guide/index.html", "Smart finder starts after 10 finished videos in one niche, so"),
                 "the guide's Good to know": ("app/static/guide/index.html", "and Smart finder starts after 10 finished videos in one "
                                                                             "niche."),
                 "chat-first's Smart finder line": (".claude/skills/chat-first/SKILL.md", "from 10 finished videos in one niche it fills"),
                 "make-video's default": (".claude/skills/make-video/SKILL.md", "only from 10 finished videos in the niche (until then"),
                 "make-video's open-library sentence": (".claude/skills/make-video/SKILL.md", "off until his timed run"),
                 "make-video's redo": (".claude/skills/make-video/SKILL.md", "**Smart finder in the redo** (from 10 videos in the niche")}
        left39 = [k for k, (f_, w_) in rel39.items() if w_ in open(os.path.join(ROOT, *f_.split("/")), encoding="utf-8").read()]
        left39 += [f"sf.card_intro{x} ({lg})" for lg in tx39 for x in ("", "_shared") if re.search(r"\b10\b", tx39[lg]["sf.card_intro" + x])]
        ok((not left39) if SL.OPEN_DEFAULT else len(left39) == len(rel39) + 14,
           ("the release (OPEN_DEFAULT True) changed every text that stated the 10-video lock" if SL.OPEN_DEFAULT else
            f"the release list is complete: all {len(rel39)} texts + the page's 14 still state the 10-video lock while "
            f"OPEN_DEFAULT is False - the release must change each of them") + (f" - left: {left39}" if SL.OPEN_DEFAULT and left39
                                                                               else f" ({len(left39)} found)"))
        ok(all(w in dm39 for w in ("THREE Smart finder sentences", "the chat-first skill's Smart finder line",
                                   "the make-video skill's Smart finder sentence", "Smart finder in the redo (from 10 videos in the "
                                   "niche", "sf.card_intro / sf.card_intro_shared", "section 39 fails a release that leaves one",
                                   "a NEW What's new entry", "the selftest checks that test the niche lock as the default")),
           "the module text's release list names every one of them (the guide's three sentences, chat-first, make-video's three, "
           "the page's card words, a new What's new entry, the timed-run words, the selftests) and the check that holds it")
        # (the smart-open fix review) the release's NEW What's new entry: one dated 2026-12-01 or later - never one of the entries
        # from before it (they stay as they were) - that names the library and its first video / the 10 videos
        wn39 = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
        old39 = {"2026-11-17-smart-finder", "2026-11-26-community-library", "2026-12-01-hard-shots"}
        new39 = [e.get("id") for e in (wn39 if isinstance(wn39, list) else []) if isinstance(e, dict)
                 and str(e.get("date") or "") >= "2026-12-01" and e.get("id") not in old39
                 and re.search(r"smart finder|your (own )?library", json.dumps(e, ensure_ascii=False), re.I)
                 and re.search(r"first video|\b10 (finished )?videos", json.dumps(e, ensure_ascii=False), re.I)]
        ok(bool(new39) if SL.OPEN_DEFAULT else "a NEW What's new entry (the old entries stay as they were" in dm39,
           ("the release (OPEN_DEFAULT True) has its own What's new entry: " + (", ".join(new39) or "NONE - add one")
            if SL.OPEN_DEFAULT else "before the release no What's new entry is due - the release list asks for a NEW one and this "
                                    "check holds the release to it"))
    finally:
        os.environ.pop("YTA_SMARTLIB_OPEN", None)
        SL.OPEN_DEFAULT = keep_od39
        wenv39(keep_env39)
        set_need(None)
    l39e = SL.lock_status("op-new")
    ok(not SL.open_lib() and l39e["line"] == "0/10 videos in this niche" and not l39e["unlocked"]
       and quiet(SL.fetch_round, "op-30")[0] == [],
       "the switch off again: the niche lock is back, exactly as before")
except Exception as e:                                          # noqa: BLE001 - a crash is a failed check, never a pass
    import traceback
    traceback.print_exc()
    ok(False, f"the selftest itself crashed: {type(e).__name__}: {e}")
finally:
    os.chdir(ROOT)
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{'ALL OK' if not N['bad'] else str(N['bad']) + ' FAILED'} ({N['ok'] + N['bad']} checks)")
sys.exit(1 if N["bad"] else 0)
