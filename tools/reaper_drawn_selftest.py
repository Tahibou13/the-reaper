"""Video Reaper DRAWN / 3D ROUTING (2026-11-15; yta-admin handoff 2026-11-14-reaper-style-match-gap.md, its 11-15 member cases): two
members reaped drawn channels on the Video Reaper page - a hand-drawn cartoon business channel and a vector explainer. Their Claude
first refused ("can't copy frame for frame"), then the video maker filled every scene with stock footage. Papa Tahibou TALL: the reaper detects a
drawn / vector channel from its own analyse and routes the member to the drawn path BY ITSELF, with one plain line why - never a
refusal first, never silently a stock-footage video.

  .venv\\Scripts\\python.exe tools\\reaper_drawn_selftest.py     -> "ALL OK (N checks)" or the first failed check
  REAPER_ALL=1 ... reaper_drawn_selftest.py                    -> every failed check, then "FAILED: x of N" (on 7a11572 every
                                                                  check fails but the ones marked "(a control)")

No network, no model (YTA_NO_GATE=1: SigLIP is replaced by stand-ins where a check needs its numbers), no render: a temp user_styles
+ projects folder and one tiny ffmpeg video.

1. the measure (studio/reapchannel.py drawn_stats): shot fixtures shaped like the calibration - the hand-drawn reap (.82 / .73) drawn,
   the GTA 6 reaps (.04 / .07) footage, a borderline (.20 / .15) look, a bright 3D look (P '3d render' .49) 3d; black shots and
   unmeasured ones never count; the routing probability leaves out "a still frame from a filmed video" (it wins any video frame, a
   vector one too); an analysis made before 2026-11-15 is read from its own cache (frames.json + emb.npz, no model, nothing written);
   an upload is measured from a frame sample (drawn_check: drawn.json + drawn_sheet.jpg, its own cache - analyze's untouched -, the
   member's earlier choice kept; no model = nothing written)
2. CHANNEL_STYLE.md: a drawn channel's paragraph sends to `app.reaper drawn` (never "literal b-roll"), What to build starts with it;
   footage: no drawn paragraph
3. show: the DRAWN CHANNEL / DRAWN OR FILMED? / 3D-ANIMATED OR FILMED? block BEFORE the precision flow (never a switch by itself), nothing for
   footage (the output = show without the block), one line once the member chose a catalog style or while nothing is measured;
   PRECISION_FLOW = its golden copy byte for byte; show never loads the picture model - study measures an upload once (a stand-in
   model), never while it downloads
4. `app.reaper drawn`: the switch (16:9; a Shorts channel 9:16; 3D -> doc3d; its windows kept; the graphics list with the engine's
   items / "not drawn yet"; it shows in My stickman styles), --undo round-trips request.json, --keep; the refusals (finished, Head
   Cast, already stickman / 3D, Animation Builder, measured as filmed without --to, doc3d in 9:16, bad flags, nothing to undo)
5. reapchannel pick keeps a stickman request's format on a Shorts channel (a catalog request still becomes "short", Head Cast stays)
5b. (2026-11-26, bug mwts6vsx) a pick of a channel link on its own: the new request's niche = the words of the newest Niche Finder run
    that found the channel, else the words its own titles repeat (the titles of the format the pick studies: --kind short on a
    long-video channel reads its Shorts) - never its RPM bucket's name (a money estimate, not a niche)
6. the video maker: app.status show's DRAWN STYLE block (ask the member once; a ready drawn look of the same channel named), one
   line after --keep, nothing for a footage style or another desk's request; plan_gemini.drawn_note
7. the texts: STICK_FLOW (a switched request, the graphics, generic real people), the video-reaper / stickman / make-video skills
8. the 2026-11-15 review of 002e0a1 (REAPER_ALL=1 on 002e0a1: every check of 8a-8e fails but the ones marked "(a control)"):
   a. the '3d render' number is never a verdict (it measured the filmed Deep Wild preview .34, stock b-roll .40 / .76, the real 3D
      Case File look .07): a LOOK (3D-ANIMATED OR FILMED?) without the false "(filmed channels <= 0.10)", `drawn` never goes to
      doc3d by itself, the video maker never asks about 3D (an old '3d' drawn.json, an old analysis cache)
   b. the commentary exception reaches the video maker: no DRAWN STYLE question for a decided commentary video, --keep records why
      (--commentary / --filmed / the member's wish), no block for a commentary / filmed one, no "(recommended)", the kept line says
      "its usual sources" - never "filmed footage, not drawings"; show words a kept request by its why
   c. drawn only when every studied video is: one animated video among filmed ones = DRAWN OR FILMED? (each video's share, the
      swap), an old pooled 'drawn' read as a look; the DRAWN CHANNEL plan LOOKs at the sheets before the member hears anything;
      a sample counts a window for its video
   d. no picture model: known before any frame is grabbed, a marker saved once, show / CHANNEL_STYLE.md say NOT MEASURED (the eyes
      decide), measured again only when the model can be here
   e. the switch moves the catalog build aside (--undo puts it back), check / done refuse a reel older than the switch, a drawn
      look is never a catalog style (entries, use-style), a video in one is built in it, a NICHE MATCH request asks first and its
      video is built in the look
9. the 2026-11-15 check of d1498e0 (REAPER_ALL=1 on d1498e0: every check of 9a-9f fails but the ones marked "(a control)"):
   a. Autopilot never page-renders a member's style measured drawn that nobody decided: autopilot.styles() page False with the
      plain reason, setup goes to the Claude console and says why, status says it, a run set up on 'page' before the measure goes
      to the console at its render step, app/jobs.py s_plan stops one already queued; a kept style renders as before
   b. never wait on a GPU install: show never loads the picture model; study and the video maker's one-time measure test the
      install lock first - held: "not measured yet (the GPU install is running)" at once, nothing saved; a later run measures
   c. finished styles: one nothing measured is measured once by the video maker's DRAWN STYLE path (cached; never a style
      download_ref reopened); show of a finished drawn style gives the NEW-request path, never the in-place switch; --keep /
      --look are refused while download_ref has it reopened (done still puts it back)
   d. --undo moves the drawn look's own theme.json aside too (never also a stickman / 3D Doc look, nor in Autopilot); an add-on
      never carries catalog_build/ or drawn_build/
   e. the DRAWN STYLE block names a drawn look being made (never a 2nd pick, the block's own pick too); `drawn <style> --look`
      records the member's choice: never asked again
   f. show of a finished, built-in or kept style prints nothing new; the 'never refused' line only for a request in progress
   g. the texts: app.reaper's docstring and the video-reaper / make-video / stickman / autopilot skills say all of it
10. Papa Tahibou TALL's defaults of 2026-11-15 (yta-admin status/2026-11-14-Papa Tahibou TALL-answers.md, its 15:45 section; REAPER_ALL=1 on 99d4a44:
    every check of 10a-10e fails but the ones marked "(a control)"):
   a. default 4 - the drawn look of a FINISHED drawn catalog style COPIES what it already has: `drawn <finished id>` = a NEW
      "<name> drawn" request with its fetched windows, the member's own video, channel.json and the research a look reads (hard
      links where the volume allows, else copies; a file rewritten in place always a copy; its commands / paths / id name the new
      request), switched like a request in progress - nothing downloaded (pick / fetch / download_ref / linkdl / the channel list
      stubbed and counted), never its theme.py / preview / catalog build; the finished style stays byte for byte, in the catalog
   b. refused: a drawn look of the same channel being made / ready (named: one per channel), a built-in pack, the UNDO state,
      --to doc3d in 9:16, measured filmed without --to; no windows on disk (an upload): the pick, said so; no hard links: copies
   c. show / app.status's DRAWN STYLE / plan_gemini's [plan] line give `drawn <style>` (the copy), never the pick, when the
      windows are on disk
   d. default 5 - the Video Reaper page never promises a frame-exact copy to a drawn channel: both texts name the drawn look in
      Stickman Studio in all 7 languages, the page's own English text = en.json (2026-11-16, rebased onto V5: its Channel Analyzer
      hero replaced the intro text, so the texts are "How to reap a style perfectly" and the Channel report's drawn line)
   e. default 1 - a real CEO = a GENERIC figure + a name plate, never the face or trademark hair / glasses (video-reaper +
      stickman skills, STICK_FLOW); the texts name `drawn <finished id>`
11. the 2026-11-15 review of 9dba3d3 (REAPER_ALL=1 on 9dba3d3: every check of 11a-11e fails but the ones marked "(a control)"):
   a. a window rewritten in a copied look never reaches the finished style: `doc3dclone windows <look> --from <video>` (DOC3D_FLOW
      step 1) wrote ffmpeg -y straight onto the hard-linked refs/v1_w<K>.mp4 - through the link into the finished style's file; it
      now writes a temp file and moves it into place (a NEW file: the finished style's window stays byte for byte)
   b. a copied look can be redone: `drawn <look> --undo` discards the copy (its folder - the links and copies; the finished style
      stays as it is) while it is not finished, then `drawn <finished> --to doc3d` copies it again under the same id; `drawn <look>
      --to doc3d`, `drawn <finished> --to doc3d` while it is being made, `--keep` on the copy and its show all name that way out
   c. two `drawn <finished>` at once make ONE look: the copy holds a lock from the one-look check to its request.json (the 2nd
      waits, then is refused); a folder another run made under the same name is never written into nor removed when the copy fails
   d. a FINISHED upload / one-link style (its video whole, no windows) is copied too: its video is the look's reference (nothing
      downloaded - the pick downloaded the same video's windows again); show / the DRAWN STYLE block give that command, the pick
      only as an option
   e. no hard links on the disk: the member's own video is never copied when the look reads windows (it never reads it), and the
      copy never leaves less than 6 GB free (fetch's rule) - refused, nothing made
12. the TEXT findings of the 2026-11-15 review of 9dba3d3, re-checked on V5 (2026-11-16; REAPER_ALL=1 on 8171244 - the branch
    rebased onto V5 - every check of 12a-12g fails but the ones marked "(a control)"):
   a. `drawn <style> --look` and the UNDO refusal of `drawn <finished>` give the one command that makes the drawn look (studio.
      reapchannel drawn_make): `drawn <id>` only with its windows or its video on disk, else the pick of a NEW request - never
      "the windows it has, copied" for a style that has none
   b. show of a finished style download_ref reopened (UNDO) never says it stays "(ready, in the catalog)"
   c. the reaper's own lines - `drawn <finished>` refused while its look is being made, the show of that finished style - never the
      video maker's "this video waits for it (never a 2nd pick ...)": no video, no pick there
   d. a one-link style: app.status's DRAWN STYLE block and plan_gemini's [plan] line give its own link, never '<its channel link>'
      (2798b62's drawn_make never takes the placeholder: a control)
   e. the effort picker of the Video Reaper form: Full effort's "compared until each graphic matches" says a channel that draws its
      own pictures is rebuilt as its drawn look in Stickman Studio (7 languages)
   f. "How to reap a style perfectly": only a channel that draws its own pictures is rebuilt as a drawn look - one that comments on
      cartoons or anime keeps its catalog style (V5's page has no intro note any more; this is the text left that says it)
   g. What's new: ONE Fix entry for the drawn copy, in the Fix block under the V5 entry, in plain words
13. the 2026-11-16 review of fd9c5e9 (REAPER_ALL=1 on fd9c5e9: every check of 13a-13f fails but the ones marked "(a control)"):
   a. `drawn <style> --look` while a drawn look of its channel is being made / ready names that look - never `drawn <id>`, the copy
      `drawn` then refuses (one drawn look per channel)
   b. `drawn <finished>` refused while its look is ready: "a video in this style is built in it" only once the member chose its
      drawn look (--look) - before that a video in it asks them once, as app.status's DRAWN STYLE block does
   c. a look COPIED from a finished style that download_ref then reopened (UNDO): the copy's show, --undo and refusals never say the
      finished style is in the catalog, and put `done <finished>` before its copy again
   d. a one-link style download_ref reopened: its own video, waiting in ref/ref_before_download.mp4, is the drawn look's reference
      (named ref/ref.mp4, where done puts it back) - never the pick of a NEW request; the side video on ref/ref.mp4 of a style
      that had none is never its own
   e. a style reaped from a TikTok / Instagram video (V5): its drawn look never offers `reapchannel pick <that link>` (pick reads
      YouTube links only) - the member is asked for the channel's YouTube link
   f. What's new: the branch's ONE Fix entry (no 2nd) says it in plain words - one drawn look per channel, the TikTok / Instagram
      style asks for the channel's YouTube link
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, io, json, os, re, shutil, subprocess, sys, tempfile, time

os.environ["YTA_NO_GATE"] = "1"                                         # no SigLIP here: stand-ins give the numbers a check needs
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import numpy as np                                                      # noqa: E402
from studio import user_styles as U                                     # noqa: E402
from studio import reapchannel as RC                                    # noqa: E402
from app import reaper as R                                             # noqa: E402
from app import status as STA                                           # noqa: E402

TMP = tempfile.mkdtemp(prefix="reaper_drawn_")
os.environ["YTA_AUTOPILOT_DIR"] = os.path.join(TMP, "autopilot")        # (2026-11-15 check: section 9 sets Autopilot up - never the PC's
os.environ["YTA_NO_AUTOPILOT"] = "1"                                    # own library/autopilot, and no Autopilot loop when app.server loads)
U.DIR = os.path.join(TMP, "user_styles")
STA.PROJ = os.path.join(TMP, "projects")
os.makedirs(U.DIR, exist_ok=True); os.makedirs(STA.PROJ, exist_ok=True)
N, FAILED = [0], []
ALL = os.environ.get("REAPER_ALL") == "1"


def ok(cond, what):
    """a check: cond may be a callable (an error in it = the check fails - the old code lacks the functions)"""
    N[0] += 1
    if callable(cond):
        try:
            cond = cond()
        except Exception as e:                                          # noqa: BLE001
            what, cond = f"{what} [{type(e).__name__}: {str(e)[:90]}]", False
    if not cond:
        if ALL:
            FAILED.append(what); print(f"  FAIL {what}", flush=True); return False
        os.chdir(ROOT); shutil.rmtree(TMP, ignore_errors=True)
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}", flush=True)
    return True


def out_of(fn, *a):
    """(exit code, stdout) of a call - a SystemExit message is printed into the output"""
    b, code = io.StringIO(), 0
    with contextlib.redirect_stdout(b):
        try:
            fn(*a)
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else 1
            if not isinstance(e.code, int) and e.code:
                print(e.code)
    return code, b.getvalue()


def run(*a):
    return out_of(R.main, list(a))


def req(sid, **kw):
    os.makedirs(os.path.join(U.DIR, sid, "research"), exist_ok=True)
    r = dict({"id": sid, "name": sid.replace("_", " ").title(), "niche": "business stories", "notes": "", "files": [], "status": "waiting",
              "stage": "waiting", "pct": 0, "detail": "Waiting for Claude", "created": time.time()}, **kw)
    json.dump(r, open(os.path.join(U.DIR, sid, "request.json"), "w", encoding="utf-8"), indent=1)
    return r


def put(sid, rel, obj):
    p = os.path.join(U.DIR, sid, *rel.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(obj, open(p, "w", encoding="utf-8"), indent=1)


def rj(sid, rel="request.json"):
    p = os.path.join(U.DIR, sid, *rel.split("/"))
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def sh(n, cartoon, foot="footage", p3d=0.01, black=False, v=1, ln=3.0):
    return [{"ok": True, "black": black, "len": ln, "cartoon": cartoon, "foot": foot, "p3d": p3d, "v": v} for _ in range(n)]


VID = os.path.join(TMP, "tiny.mp4")                                     # one tiny video: an upload / a fetched window
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=320x180:r=12:d=4", "-c:v", "libx264", "-preset",
                "ultrafast", "-pix_fmt", "yuv420p", VID], check=True)
DRAWN = {"verdict": "drawn", "share": 0.824, "mean": 0.731, "three": 0.04, "shots": 211, "seconds": 673.0, "by": "analyze",
         "per_video": {"1": {"share": 0.795}, "2": {"share": 0.793}, "3": {"share": 0.883}}}
FOOT = {"verdict": "footage", "share": 0.041, "mean": 0.068, "three": 0.058, "shots": 123, "by": "analyze"}
LOOKV = {"verdict": "look", "share": 0.2, "mean": 0.15, "three": 0.02, "shots": 40, "by": "sample", "frames": 24}
THREE = {"verdict": "3d", "share": 0.0, "mean": 0.03, "three": 0.49, "shots": 24, "by": "sample", "frames": 24}
REAL_PROBS = RC._siglip_probs
REAL_OFF = getattr(RC, "_model_off", None)
REAL_GPU = getattr(RC, "_gpu_busy", None)
CALLS = []


def stand_in(cartoon, p3d=0.01):
    """a stand-in for reapchannel._siglip_probs: every frame P(drawn) = cartoon, P('3d render') = p3d; records the cache it got"""
    def f(res, F, cache=None, tag="analyze"):
        CALLS.append({"res": res, "cache": cache, "n": len(F), "tag": tag})
        n, ng, nf = len(F), len(RC.GRAPHIC_P), len(RC.FOOTAGE_P)
        PR = np.full((n, ng + nf), 0.001)
        PR[:, [l for l, _ in RC.GRAPHIC_P].index("3d render")] = p3d
        PR[:, ng] = 0.5                                                 # the first footage label ("footage") wins
        return np.zeros((n, 8), "float32"), PR, np.full(n, 0.01), np.full(n, cartoon)
    return f


@contextlib.contextmanager
def model(cartoon, p3d=0.01):
    """a stand-in picture model for a block: stand_in's numbers + "the model is here" (2026-11-15 review: the sample asks first) +
    no GPU install running (the 2026-11-15 check: the sample tests the install lock first - section 9b holds it)"""
    RC._siglip_probs, RC._model_off, RC._gpu_busy = stand_in(cartoon, p3d), (lambda: ""), (lambda: False)
    try:
        yield
    finally:
        RC._siglip_probs, RC._model_off, RC._gpu_busy = REAL_PROBS, REAL_OFF, REAL_GPU


def job(slug, style, kind=None, **opts):
    """a b-roll request projects/<slug>/job.json in the member's style"""
    os.makedirs(os.path.join(STA.PROJ, slug), exist_ok=True)
    j = {"slug": slug, "title": f"Video {slug}", "status": "waiting", "created": time.time(),
         "options": dict({"style": style, "runner": "claude", "effort": "full"}, **opts)}
    if kind:
        j["kind"] = kind
    json.dump(j, open(os.path.join(STA.PROJ, slug, "job.json"), "w"))


def show_of(slug):
    """app.status show <slug>'s output (run from the temp folder: the commentary decision reads projects/ there)"""
    os.chdir(TMP)
    try:
        return out_of(STA.main, ["show", slug])[1]
    finally:
        os.chdir(ROOT)


def style_md(dv, ill=0.0, sid="zz_md"):
    """CHANNEL_STYLE.md of an analysis whose routing measure is dv"""
    out = {"videos": 3, "need": 2, "rhythm": {"combined": {}, "videos": {}}, "palette": {"videos": {}}, "structure": {},
           "illustrated": ill, "warnings": [], "every_s": 1.5, "frames": 400, "shots": 211, "graphic_shots": 113, "text_events": 9,
           "base_layer": {"illustrated": ill}, "drawn": dv}
    ch = {"channel": {"name": "Drawn Channel", "url": "https://www.youtube.com/@drawnchan", "subs": 20300, "median_views": 1000},
          "kind": "long"}
    return RC._style_md(sid, ch, [], out, [], lambda *a: "")


PROMPTS = [p for _, p in RC.GRAPHIC_P] + [p for _, p in RC.FOOTAGE_P] + [p for _, p in RC.DRAWN_P]


def old_cache(sid, kind, **kw):
    """an analysis made before 2026-11-15: frames.json + emb.npz (no "cartoon" on its shots), read without the model - kind "vector"
    (a cartoon picture), "foot" (a real photograph) or "3d" (a photograph the '3d render' prompt wins - a dark filmed shot)"""
    ax = {p: i for i, p in enumerate(PROMPTS)}
    req(sid, **(kw or {"channel": {"url": "https://www.youtube.com/@oldchan", "n": 3, "kind": "long"}, "status": "running"}))
    fd = os.path.join(U.DIR, sid, "research", ".frames"); os.makedirs(fd, exist_ok=True)
    E, F, units = [], [], []
    for k in range(12):
        e = np.zeros(len(PROMPTS), "float32")
        e[ax["a cartoon drawing" if kind == "vector" else "a real photograph"]] = 0.6
        e[ax["a still frame from a filmed video"]] = 0.8              # (it wins every frame: the old measure says 'photo')
        if kind == "3d":
            e[ax["a 3d rendered model on a dark background"]] = 0.8
        E.append(e); F.append({"f": os.path.join("C:/elsewhere", f"v1_w1_{k:04d}.jpg"), "v": 1})
        units.append({"ok": True, "black": False, "len": 2.0, "frames": [k], "v": 1 + k // 6, "foot": "footage",
                      "drawn": 0.12 if kind == "vector" else 0.0})
    json.dump({"frames": F, "units": units, "text": []}, open(os.path.join(fd, "frames.json"), "w"))
    np.savez(os.path.join(fd, "emb.npz"), E=np.stack(E), names=np.array([f"v1_w1_{k:04d}.jpg@{1000 + k}" for k in range(12)]),
             T=np.eye(len(PROMPTS), dtype="float32"), prompts=np.array(PROMPTS), scale=10.0)


def pg():
    from studio import plan_gemini as PG
    return PG


# ============================================================================================ 1. the measure
def s1():
    print("1. the drawn / 3D measure: every non-black shot, the routing probability, an old analysis' cache, an upload's sample")
    ok(lambda: RC.drawn_stats(sh(8, 0.92) + sh(2, 0.15))["verdict"] == "drawn",
       "a hand-drawn channel's shots (8 of 10 drawn, like the reap's .82 / .73): drawn")
    ok(lambda: RC.drawn_stats(sh(19, 0.02) + sh(1, 0.6))["verdict"] == "footage" and RC.drawn_stats(sh(19, 0.02) + sh(1, 0.6))["share"] == 0.05,
       "the GTA 6 reaps' shape (1 of 20 shots drawn-like, mean .05): footage")
    ok(lambda: RC.drawn_stats(sh(2, 0.55) + sh(8, 0.05))["verdict"] == "look",
       "a borderline channel (share .20, mean .15 - between filmed <= .12 and drawn >= .30): look, never drawn")
    ok(lambda: RC.drawn_stats(sh(10, 0.02, p3d=0.49))["verdict"] == "look" and RC.drawn_stats(sh(10, 0.02, p3d=0.2))["verdict"] == "look",
       "a bright 3D-render look (P '3d render' .49, Miniature History's) and .20: a LOOK - never a '3d' verdict (2026-11-15 review)")
    ok(lambda: RC.drawn_stats(sh(10, 0.02, p3d=0.10))["verdict"] == "footage",
       "a dark lamp-lit 3D look measures like footage (.10, Case File's - the existing prompts cannot tell it: the agent's eyes do)")
    ok(lambda: RC.drawn_stats(sh(9, 0.95, black=True) + sh(10, 0.01))["verdict"] == "footage"
       and RC.drawn_stats(sh(3, 0.9) + [{"ok": True, "len": 3.0, "cartoon": None}] * 30)["verdict"] == "drawn",
       "black shots and shots without a measure never count")
    ok(lambda: RC.drawn_stats(sh(5, 0.1, foot="illustrated scene") + sh(5, 0.05))["share"] == 0.5,
       "a shot the model labels 'illustrated scene' counts as drawn time")
    ok(lambda: RC.drawn_stats([{"ok": True, "len": 2, "cartoon": None}]) is None and RC.drawn_stats([]) is None,
       "nothing measured (no SigLIP): None, never a verdict")
    ok(lambda: (RC.DRAWN_SHARE, RC.DRAWN_MEAN, RC.LOOK_SHARE, RC.LOOK_MEAN) == (0.30, 0.30, 0.15, 0.15) and "a still frame from a filmed video" in RC.ROUTE_DROP,
       "the bars: drawn 30 %, borderline 15 % (calibration in reapchannel's comment); the filmed-frame prompt left out")
    lgd = np.array([[5.0, 3.0, 2.0, 9.0]])                              # cartoon, hand-drawn, real photograph, filmed frame
    old4 = float(np.exp(lgd[0, :2]).sum() / np.exp(lgd[0]).sum())
    ok(lambda: old4 < 0.1 and float(RC._route_drawn(lgd)[0]) > 0.9,
       f"a vector frame the 'filmed video' prompt wins: the old 4-way P(drawn) {old4:.2f}, the routing one > .9 (The Infographics Show "
       "measured .03 / .11 with it, .48 / .86 without)")
    ok(lambda: RC._siglip_probs(TMP, [{"f": VID}])[0] is None and len(RC._siglip_probs(TMP, [{"f": VID}])) == 4,
       "no model (YTA_NO_GATE): _siglip_probs gives 4 Nones (the routing probabilities are its 4th value)")

    # an analysis made before 2026-11-15: frames.json + emb.npz, read without the model and without a write
    old_cache("zz_oldvec", "vector"); old_cache("zz_oldfoot", "foot")
    ok(lambda: RC.drawn_info("zz_oldvec")["verdict"] == "drawn" and RC.drawn_info("zz_oldvec")["by"] == "analyze (its cache)"
       and set(RC.drawn_info("zz_oldvec")["per_video"]) == {"1", "2"},
       "a reap analysed before this fix (its shots' old P(drawn) .12): drawn from its own cache (frames.json + emb.npz), per video")
    ok(lambda: RC.drawn_info("zz_oldfoot")["verdict"] == "footage", "...and a filmed one: footage")
    ok(lambda: RC.drawn_info("zz_oldvec")["verdict"] == "drawn" and not os.path.exists(os.path.join(U.DIR, "zz_oldvec", "research", "drawn.json")),
       "...read only: drawn_info writes nothing (a finished style's research stays as `done` verified it)")

    # an upload: drawn_check's frame sample (a stand-in model)
    req("zz_up", files=["ref/ref.mp4"]); os.makedirs(os.path.join(U.DIR, "zz_up", "ref"), exist_ok=True)
    shutil.copy(VID, os.path.join(U.DIR, "zz_up", "ref", "ref.mp4"))
    put("zz_up", "research/drawn.json", {"kept": {"by": "keep", "at": 1.0}})
    d_ = None
    with model(0.9), contextlib.suppress(Exception):
        d_ = RC.drawn_check("zz_up", [os.path.join(U.DIR, "zz_up", "ref", "ref.mp4")])
    dj = rj("zz_up", "research/drawn.json") or {}
    ok(lambda: d_["verdict"] == "drawn" and d_["by"] == "sample" and d_["frames"] == RC.DRAWN_FRAMES == 24 and dj.get("verdict") == "drawn",
       "an upload (slider at 1, no analyze): 24 frames through the same prompts -> research/drawn.json drawn")
    ok(lambda: os.path.isfile(os.path.join(U.DIR, "zz_up", "research", "drawn_sheet.jpg"))
       and CALLS and CALLS[-1]["cache"] == os.path.join(U.DIR, "zz_up", "research", ".drawn", "emb.npz") and CALLS[-1]["tag"] == "drawn"
       and not os.path.exists(os.path.join(U.DIR, "zz_up", "research", ".frames", "emb.npz")),
       "...its frames on one sheet to LOOK at (research/drawn_sheet.jpg), its own embedding cache (analyze's stays as it is)")
    ok(lambda: dj.get("kept") == {"by": "keep", "at": 1.0} and dj.get("verdict") == "drawn", "...the member's earlier choice (kept) is carried over")
    req("zz_nomodel", files=["ref/ref.mp4"]); os.makedirs(os.path.join(U.DIR, "zz_nomodel", "ref"), exist_ok=True)
    shutil.copy(VID, os.path.join(U.DIR, "zz_nomodel", "ref", "ref.mp4"))
    nm_ = None
    with contextlib.suppress(Exception):
        nm_ = RC.drawn_check("zz_nomodel", [os.path.join(U.DIR, "zz_nomodel", "ref", "ref.mp4")])
    dn_ = rj("zz_nomodel", "research/drawn.json") or {}
    ok(lambda: nm_ and nm_.get("verdict") is None and nm_.get("off") == "env" and dn_.get("off") == "env" and dn_.get("verdict") is None
       and "share" not in dn_ and not os.path.exists(os.path.join(U.DIR, "zz_nomodel", "research", ".drawn")),
       "no model (YTA_NO_GATE=1): known BEFORE any frame is grabbed (no research/.drawn), a marker saved - verdict None, off 'env' "
       "(2026-11-15 review: 24 grabs on every show for a measure that never came)")


# ============================================================================================ 2. CHANNEL_STYLE.md
def s2():
    print("2. CHANNEL_STYLE.md says it - the drawn path, never 'literal b-roll'")
    md_d, md_f = "", ""
    with contextlib.suppress(Exception):
        md_d, md_f = style_md(dict(DRAWN), 0.8), style_md(dict(FOOT), 0.0)
    ok(lambda: "A DRAWN / CARTOON CHANNEL" in md_d and "python -m app.reaper drawn zz_md" in md_d and "never 'it cannot be copied'" in md_d
       and "literal b-roll" not in md_d and "the drawn scenes become" not in md_d,
       "a drawn channel: the paragraph sends to `app.reaper drawn` - the old 'drawn scenes become literal b-roll' (the refusal's premise) is gone")
    ok(lambda: md_d.split("## What to build", 1)[1].lstrip().startswith("- DRAWN CHANNEL: the drawn look first"),
       "...and What to build starts with the drawn look")
    ok(lambda: md_f and "DRAWN" not in md_f.split("## What to build")[0].split("**Base layer**")[1][:400] and "app.reaper drawn" not in md_f,
       "a filmed channel: no drawn paragraph, no `drawn` command (a control)")


# ============================================================================================ 3. show
def s3():
    print("3. show: the block BEFORE the precision flow - none for footage, PRECISION_FLOW byte for byte")
    gold = json.load(open(os.path.join(ROOT, "tools", "effort_modes_golden", "reaper.json"), encoding="utf-8"))["precision_flow"]
    ok(R.PRECISION_FLOW.format(id="zz_reap") == gold, "PRECISION_FLOW = its golden copy (tools/effort_modes_golden/reaper.json), byte for byte (a control)")
    for sid, dv in (("zz_drawn", DRAWN), ("zz_foot", FOOT), ("zz_look", LOOKV), ("zz_three", THREE)):
        req(sid, channel={"url": f"https://www.youtube.com/@{sid}", "n": 3, "kind": "long"}, options={"effort": "full"})
        put(sid, "research/drawn.json", dv)
    c_, o_ = run("show", "zz_drawn")
    i_d, i_p = o_.find("DRAWN CHANNEL - measured: 82 %"), o_.find("PRECISION PROTOCOL - every")
    ok(c_ == 0 and 0 <= i_d < i_p and "(v1 80 %, v2 79 %, v3 88 %; filmed channels measure under 15 %)" in o_,
       "a drawn channel: DRAWN CHANNEL - measured 82 % (each video's share) BEFORE the precision flow")
    ok(lambda: "python -m app.reaper drawn zz_drawn " in o_ and R.DRAWN_TELL["stickman"] in o_ and "go on without waiting" in o_
       and "Never answer that it can't be copied frame for frame" in o_ and "never real footage in place of the drawings" in o_,
       "...the plan: one plain line to the member (\"Their videos are drawn, not filmed ...\"), `drawn <id>`, never the refusal")
    ok(lambda: "comments ON drawn works it did not draw" in o_ and "drawn zz_drawn --keep" in o_ and "generic figure" in o_,
       "...the exception (commentary on drawn works), --keep for a catalog style anyway, generic figures for real people")
    ok(lambda: R.precision_flow(rj("zz_drawn")) in o_ and o_.index("ONLY AFTER python -m app.reaper drawn zz_drawn --keep") < i_p,
       "...the catalog flow after it, marked: only after --keep")
    ok(lambda: rj("zz_drawn").get("format") is None and "drawn_from" not in rj("zz_drawn"), "...show switches nothing by itself (a control)")
    c_, o_f = run("show", "zz_foot")
    real_block = getattr(R, "drawn_block", None)
    if real_block:
        R.drawn_block = lambda r, d: ""
    _, o_f0 = run("show", "zz_foot")
    if real_block:
        R.drawn_block = real_block
    norm = lambda s: "\n".join(x for x in s.splitlines() if '"updated"' not in x)
    ok(c_ == 0 and not any(x in o_f for x in ("DRAWN CHANNEL", "DRAWN OR FILMED", "3D CHANNEL", "3D-ANIMATED", "NOT MEASURED", "never refused",
                                              "app.reaper drawn"))
       and norm(o_f) == norm(o_f0),
       "a filmed channel: no block at all - show prints exactly what it prints without the drawn routing (a control)")
    _, o_ = run("show", "zz_look")
    ok(lambda: "DRAWN OR FILMED? - measured: 20 %" in o_ and "LOOK at the sheets (research/drawn_sheet.jpg)" in o_
       and "never a switch on these numbers alone" in o_ and o_.index("DRAWN OR FILMED?") < o_.index("PRECISION PROTOCOL - every")
       and rj("zz_look").get("format") is None,
       "a borderline channel: DRAWN OR FILMED? - LOOK at the sheets and decide (both paths), never an automatic switch")
    _, o_ = run("show", "zz_three")
    ok(lambda: "3D-ANIMATED OR FILMED? - measured: the '3d render' picture is 0.49" in o_ and "drawn zz_three --to doc3d" in o_
       and R.DRAWN_TELL["doc3d"] in o_ and "drawn zz_three --keep --filmed" in o_ and "filmed channels <= 0.10" not in o_,
       "a 3D-looking channel: 3D-ANIMATED OR FILMED? - LOOK first, then the 3D Doc look (--to doc3d) or --keep --filmed (2026-11-15 review)")
    req("zz_kept", channel={"url": "https://www.youtube.com/@zz_kept", "n": 3, "kind": "long"})
    put("zz_kept", "research/drawn.json", dict(DRAWN, kept={"by": "keep", "at": 1.0}))
    _, o_ = run("show", "zz_kept")
    ok(lambda: "A CATALOG STYLE BY THE MEMBER'S CHOICE" in o_ and "DRAWN CHANNEL - measured" not in o_ and "PRECISION PROTOCOL - every" in o_,
       "the member chose a catalog style (--keep): one line, then the catalog flow - the drawn plan is never pushed again")
    req("zz_unmeasured", channel={"url": "https://www.youtube.com/@x", "n": 3, "kind": "long"})
    _, o_ = run("show", "zz_unmeasured")
    ok(lambda: "A drawn / cartoon / vector channel is never refused" in o_ and "DRAWN CHANNEL - measured" not in o_,
       "nothing measured yet (a channel request before its fetch): one line - never refused, the plan comes once it is measured")
    req("zz_upshow", files=["ref/ref.mp4"]); os.makedirs(os.path.join(U.DIR, "zz_upshow", "ref"), exist_ok=True)
    shutil.copy(VID, os.path.join(U.DIR, "zz_upshow", "ref", "ref.mp4"))
    env0, d_1 = os.environ.pop("YTA_NO_GATE", None), "?"              # (a PC whose picture model is on: the stand-in model below)
    try:
        with model(0.85):
            _, o_1 = run("show", "zz_upshow")
            d_1 = rj("zz_upshow", "research/drawn.json")
            _, o_s = run("study", "zz_upshow")
            _, o_2 = run("show", "zz_upshow")
    finally:
        os.environ["YTA_NO_GATE"] = env0 or "1"
    ok(lambda: "[drawn]" not in o_1 and d_1 is None and "never refused" in o_1
       and "[drawn] drawn or filmed?" in o_s and "DRAWN CHANNEL: 100 %" in o_s and (rj("zz_upshow", "research/drawn.json") or {}).get("by") == "sample"
       and "[drawn] drawn or filmed?" not in o_2 and "DRAWN CHANNEL - measured: 100 %" in o_2,
       "an upload nothing measured: show never loads the picture model (the 2026-11-15 check: it waited behind a GPU install) - study "
       "measures it once (a frame sample, its one line), then show prints the plan from drawn.json")
    req("zz_dl", files=["ref/ref.mp4"], status="downloading", url="https://youtu.be/AbCdEfGhIjK"); os.makedirs(os.path.join(U.DIR, "zz_dl", "ref"), exist_ok=True)
    shutil.copy(VID, os.path.join(U.DIR, "zz_dl", "ref", "ref.mp4"))
    with model(0.85):
        _, o_ = run("show", "zz_dl")
    ok("[drawn]" not in o_ and not os.path.exists(os.path.join(U.DIR, "zz_dl", "research", "drawn.json")) and "never refused" in o_,
       "a reference still downloading: never measured half-written (the one 'never refused' line meanwhile)")
    c_, o_ = run("start", "zz_drawn")
    ok(c_ == 0 and "PRECISION PROTOCOL: every shot" in o_ and "DRAWN CHANNEL: 82 %" in o_,
       "start: today's line, then the drawn line when it was measured")
    ok(lambda: "DRAWN CHANNEL" in RC.drawn_line("x", DRAWN) and RC.drawn_line("x", FOOT) == ""
       and "3D-ANIMATED OR FILMED?" in RC.drawn_line("x", THREE) and "DRAWN OR FILMED?" in RC.drawn_line("x", LOOKV)
       and "never refused" in RC.drawn_line("x", DRAWN),
       "the one line analyze / study / start print: drawn / 3D-animated or filmed? / borderline, nothing for footage")


# ============================================================================================ 4. drawn
def s4():
    print("4. python -m app.reaper drawn <id>: the switch, --undo, --keep, the refusals")
    SW = "zz_switch"
    os.makedirs(os.path.join(U.DIR, SW, "refs"), exist_ok=True)
    for w in ("v1_w1", "v1_w2", "v2_w1"):
        shutil.copy(VID, os.path.join(U.DIR, SW, "refs", f"{w}.mp4"))
    req(SW, files=["refs/v1_w1.mp4", "refs/v1_w2.mp4", "refs/v2_w1.mp4"], status="running", stage="analyse", pct=30,
        detail="Channel analysed: reading the style breakdown", channel={"url": "https://www.youtube.com/watch?v=AbCdEfGhIjK", "n": 3,
                                                                          "kind": "long", "picked": 2}, options={"rules": "", "effort": "full"})
    put(SW, "research/drawn.json", DRAWN)
    put(SW, "research/channel_style.json", {"videos": 2, "devices": [
        {"k": 1, "class": "style", "kind": "graphic", "label": "map", "n_videos": 2, "occurrences": 4},
        {"k": 2, "class": "style", "kind": "text", "label": "text: big white letters on a black background (centre)", "n_videos": 2, "occurrences": 9},
        {"k": 3, "class": "style", "kind": "graphic", "label": "character card", "n_videos": 2, "occurrences": 47},
        {"k": 4, "class": "style", "kind": "graphic", "label": "chart", "n_videos": 2, "occurrences": 3},
        {"k": 5, "class": "one-off", "kind": "graphic", "label": "newspaper", "n_videos": 1, "occurrences": 1}]})
    before = rj(SW)
    c_, o_ = run("drawn", SW)
    r_ = rj(SW)
    ok(lambda: c_ == 0 and r_["format"] == "stickman" and r_["stickman"] == {"aspect": "16:9"} and R.is_stick(r_) and not R._catalog(r_),
       "drawn <id>: the request becomes a Stickman Studio look clone (16:9 - a long-video channel)")
    ok(lambda: r_["files"] == before["files"] and r_["channel"] == before["channel"] and r_["status"] == "running"
       and r_["drawn_from"]["keys"]["detail"] == before["detail"] and "Stickman Studio" in r_["detail"],
       "...its windows, channel and status stay; drawn_from keeps what it changes; the page's detail says it")
    ok(lambda: "its 3 fetched window(s) in refs/ stay - step 1 is done (no new download)" in o_ and R.DRAWN_TELL["stickman"] in o_
       and "STICKMAN LOOK REQUEST (16:9)" in o_ and "drawn " + SW + " --undo" in o_,
       "...it says so (no new download), the one line for the member, the STICKMAN LOOK flow, the undo")
    ok(lambda: "dev_1 map (2/2 videos, 4x) -> not drawn yet" in o_ and 'dev_4 chart (2/2 videos, 3x) -> "bars" / "graph"' in o_
       and "dev_3 character card (2/2 videos, 47x) -> the drawn scenes themselves" in o_ and 'dev_2 text: big white letters' in o_
       and "newspaper" not in o_,
       "...the channel's graphics with the engine item that draws each (a map: not drawn yet; a 'character card' = the scenes; no one-offs)")
    _, o_ = run("show", SW)
    ok(lambda: "STICKMAN LOOK REQUEST" in o_ and "PRECISION PROTOCOL - every" not in o_ and "THE CHANNEL'S GRAPHICS" in o_
       and R.precision(r_) == [],
       "show of the switched request: the STICKMAN LOOK flow + its graphics, no precision protocol (done checks the look)")
    try:
        from app import server
        looks = server.app.test_client().get("/api/stickman/looks", headers={"Origin": "http://localhost"}).get_json() or {}
        mine = [x["id"] for x in looks.get("mine") or []]
    except Exception as e:                                              # noqa: BLE001
        mine = [f"error {e}"]
    ok(SW in mine, f"...and it is listed under My stickman styles (/api/stickman/looks: {mine[:4]})")
    c_, o_ = run("drawn", SW)
    ok(c_ != 0 and "already a Stickman Studio look request" in o_ and f"drawn {SW} --undo" in o_ and rj(SW)["format"] == "stickman",
       "drawn again: refused - it is a stickman look already (--undo puts the catalog request back)")
    c_, o_ = run("drawn", SW, "--undo")
    after = rj(SW)
    strip = lambda r: {k: v for k, v in r.items() if k != "updated"}
    ok(lambda: c_ == 0 and strip(after) == strip(before) and "the catalog request it was" in o_,
       "--undo: request.json is the catalog request it was (every key, 'updated' aside)")
    ok(lambda: (rj(SW, "research/drawn.json") or {}).get("kept", {}).get("by") == "undo" and "show " + SW in o_,
       "...the member's choice is saved (drawn.json kept): show stops pushing the drawn plan")
    c_, o_ = run("drawn", SW)
    ok(lambda: c_ == 0 and rj(SW)["format"] == "stickman" and "kept" not in (rj(SW, "research/drawn.json") or {}),
       "a switch after that: the drawn path after all - the saved choice is cleared")
    run("drawn", SW, "--undo")
    c_, o_ = run("drawn", SW, "--undo")
    ok(c_ != 0 and "nothing to undo" in o_ and "--keep" in o_, "--undo of a request `drawn` never switched: refused, says --keep")
    # Shorts / 3D / aspect
    req("zz_shorts", channel={"url": "https://www.youtube.com/@shortschan", "n": 3, "kind": "short"}, format="short")
    put("zz_shorts", "research/drawn.json", DRAWN)
    c_, o_ = run("drawn", "zz_shorts", "--to", "doc3d")
    ok(c_ != 0 and "16:9 documentaries only" in o_ and rj("zz_shorts")["format"] == "short",
       "a Shorts channel to the 3D Doc look: refused (3D Doc Studio is 16:9) - the request untouched")
    c_, o_ = run("drawn", "zz_shorts")
    ok(lambda: c_ == 0 and rj("zz_shorts")["stickman"] == {"aspect": "9:16"} and "STICKMAN LOOK REQUEST (9:16)" in o_,
       "a Shorts channel: a 9:16 stickman look")
    run("drawn", "zz_shorts", "--undo")
    c_, o_ = run("drawn", "zz_shorts", "--aspect", "16:9")
    ok(lambda: c_ == 0 and rj("zz_shorts")["stickman"] == {"aspect": "16:9"}, "--aspect 16:9 chooses it")
    c_, o_ = run("drawn", "zz_three", "--to", "doc3d")
    ok(lambda: c_ == 0 and rj("zz_three")["format"] == "doc3d" and rj("zz_three")["doc3d"] == {"aspect": "16:9"} and R.is_doc3d(rj("zz_three"))
       and "3D DOCUMENTARY LOOK REQUEST" in o_ and R.DRAWN_TELL["doc3d"] in o_,
       "a 3D channel the agent LOOKED at: drawn <id> --to doc3d = a 3D Doc Studio look (16:9) + its flow")
    c_, o_ = run("drawn", "zz_three", "--undo")
    ok(lambda: c_ == 0 and "format" not in rj("zz_three") and "doc3d" not in rj("zz_three") and "the catalog request it was" in o_,
       "...--undo: back to the catalog request")
    # refusals
    c_, o_ = run("drawn", "zz_foot")
    ok(c_ != 0 and "measured as FILMED" in o_ and "--to stickman" in o_ and "format" not in rj("zz_foot"),
       "a channel measured as filmed: refused without --to (LOOK at the sheets), untouched")
    c_, o_ = run("drawn", "zz_foot", "--to", "stickman")
    ok(lambda: c_ == 0 and rj("zz_foot")["format"] == "stickman", "...--to stickman: the member's own call goes through")
    req("zz_ready", status="ready", stage="done", pct=100, channel={"url": "https://www.youtube.com/@readychan", "n": 3, "kind": "long"})
    put("zz_ready", "research/drawn.json", DRAWN)
    c_, o_ = run("drawn", "zz_ready")
    ok(c_ != 0 and "finished style" in o_ and "python -m studio.reapchannel pick https://www.youtube.com/@readychan --n 3" in o_
       and "drawn <new id>" in o_ and rj("zz_ready").get("format") is None,
       "a finished style: refused - it stays; the drawn look is a new request from the same channel (the commands)")
    req("zz_hc", format="headcast", headcast={"aspect": "16:9"})
    c_, o_ = run("drawn", "zz_hc")
    ok(c_ != 0 and "Head Cast Studio style" in o_ and rj("zz_hc")["format"] == "headcast", "a Head Cast style: refused")
    req("zz_d3", format="doc3d", doc3d={"aspect": "16:9"})
    c_, o_ = run("drawn", "zz_d3")
    ok(c_ != 0 and "already a 3D Doc Studio look request" in o_, "a 3D Doc look request (the 3D Doc card): refused - it is one already")
    req("zz_ab", anim_builder=True, status="ready")
    c_, o_ = run("drawn", "zz_ab")
    ok(c_ != 0 and "Animation Builder style" in o_ and "anim_builder" in json.dumps(rj("zz_ab")),
       "an Animation Builder style: refused (a control: app.reaper refuses every reap command for one)")
    c_, o_ = run("drawn", "zz_drawn", "--to", "paper")
    ok(c_ != 0 and "--to stickman|doc3d" in o_ and rj("zz_drawn").get("format") is None, "a bad --to / --aspect: the usage, nothing changed")
    c_, o_ = run("drawn", "zz_drawn", "--keep")
    ok(lambda: c_ == 0 and (rj("zz_drawn", "research/drawn.json") or {}).get("kept", {}).get("by") == "keep" and rj("zz_drawn").get("format") is None,
       "--keep: the member keeps a catalog style - saved in drawn.json, request.json untouched")
    _, o_ = run("show", "zz_drawn")
    ok("A CATALOG STYLE BY THE MEMBER'S CHOICE" in o_ and "DRAWN CHANNEL - measured" not in o_, "...show then prints the catalog flow with one line")
    run("drawn", SW)                                                    # (switched again for the two refusals below)
    c_, o_ = run("drawn", SW, "--keep")
    ok(c_ != 0 and "--undo" in o_, "--keep on a switched request: refused, --undo is the way back")
    rr = rj(SW); rr["status"] = "ready"; json.dump(rr, open(os.path.join(U.DIR, SW, "request.json"), "w"))
    c_, o_ = run("drawn", SW, "--undo")
    ok(c_ != 0 and "finished and stays" in o_ and rj(SW)["format"] == "stickman", "--undo of a FINISHED drawn look: refused (it stays)")


# ============================================================================================ 5. pick
def s5():
    print("5. reapchannel pick keeps a stickman request's format on a Shorts channel")
    from studio import nichefinder as NF
    now = time.time()

    def fake_channel(url, fresh=False, **k):
        return {"id": "UCshortsdrawn0000000000", "name": "Drawn Shorts", "url": "https://www.youtube.com/@drawnshorts", "subs": 5000,
                "videos": [], "shorts": [{"id": f"sh{k_:09d}", "title": f"Short number {k_}", "views": 50000 - k_ * 1000} for k_ in range(6)]}
    sv = (NF.fetch_channel, NF.metrics, NF._vcache)
    NF.fetch_channel = fake_channel
    NF.metrics = lambda c, max_age_months=12: {"kind": "shorts", "median_short_views": 20000, "median_views": 0, "rpm": {"label": "x"}}
    NF._vcache = lambda vid: {"dur": 45, "ts": now - 40 * 86400}
    try:
        for sid, extra in (("zz_pick_stick", {"format": "stickman", "stickman": {"aspect": "9:16"}}), ("zz_pick_cat", {}),
                           ("zz_pick_hc", {"format": "headcast", "headcast": {"aspect": "9:16"}})):
            req(sid, channel={"url": "https://www.youtube.com/@drawnshorts", "n": 2, "kind": "short"}, **extra)
            out_of(RC.pick, sid)
    finally:
        NF.fetch_channel, NF.metrics, NF._vcache = sv
    ok(lambda: rj("zz_pick_stick")["format"] == "stickman" and rj("zz_pick_stick")["channel"]["kind"] == "short"
       and len((RC._cj("zz_pick_stick") or {}).get("picks") or []) == 2,
       "a 9:16 stickman clone of a Shorts channel stays format stickman after pick (it used to become 'short' and left My stickman styles)")
    ok(lambda: rj("zz_pick_cat").get("format") == "short" and rj("zz_pick_hc").get("format") == "headcast",
       "...a catalog request still becomes a clip style ('short'), a Head Cast one stays headcast (controls)")


# ============================================================================================ 5b. a whole-channel pick's niche
def s5b():
    print("5b. reapchannel pick of a channel link on its own: the new request's niche = the channel's own words, never its RPM bucket")
    from studio import nichefinder as NF
    now = time.time()
    geo = "Geopolitics / military / geography"                          # rpm_for's bucket for "empire" (bug mwts6vsx): a money estimate
    rap = ["Rap Wealth Secrets of a Hip Hop Empire", "Rap Wealth and the Liquor Brand Deal", "Rap Wealth From Sneakers to Stadiums",
           "Rap Wealth Built on Publishing Rights", "Rap Wealth Lost in a Record Label War", "Rap Wealth Hidden in Fast Food Stores",
           "Rap Wealth That Outlasted the Charts", "Rap Wealth Versus Old Money Families"]
    sea = ["Deep Sea Giants of the Midnight Zone", "Deep Sea Vents and Strange Chemistry", "Deep Sea Cables Under Every Ocean",
           "Deep Sea Mining Rush Begins", "Deep Sea Anglers Hunting in Darkness", "Deep Sea Wrecks Found by Sonar"]
    link = lambda k: f"https://www.youtube.com/@zzchannel{k}"            # (no request of this test has these links: pick makes one)
    cid = lambda k: "UC" + k * 22
    chans = {link(k): {"id": cid(k), "name": f"Channel {k.upper()}", "url": "https://www.youtube.com/channel/" + cid(k), "subs": 5000,
                       "videos": [{"id": f"{k * 2}L{i:08d}", "title": t, "views": 60000 - i * 1000, "dur": 600} for i, t in enumerate(sea)]
                       if k == "u" else [],                             # channel U: long videos (deep sea) and Shorts (rap wealth)
                       "shorts": [{"id": f"{k * 2}{i:09d}", "title": t, "views": 50000 - i * 1000} for i, t in enumerate(rap)]}
             for k in "stu"}
    rid = "20261126-1200-rap-wealth-explainers"                         # a Niche Finder run that found channel S - not T or U
    os.makedirs(os.path.join(TMP, "nf_5b", "runs", rid), exist_ok=True)
    with open(os.path.join(TMP, "nf_5b", "runs", rid, "report.json"), "w", encoding="utf-8") as f:
        json.dump({"id": rid, "seed": "faceless rap wealth explainers", "query": "rap wealth explainers", "ref": None,
                   "channels": [{"id": cid("s"), "name": "Channel S"}]}, f)
    sv = (NF.fetch_channel, NF.metrics, NF._vcache, NF.D)
    NF.fetch_channel = lambda url, fresh=False, **k: json.loads(json.dumps(chans[url]))
    NF.metrics = lambda c, max_age_months=12: {"kind": "long" if c.get("videos") else "shorts", "median_short_views": 20000,
                                                "median_views": 0, "rpm": {"key": "geo", "label": geo, "low": 4, "high": 10}}
    NF._vcache = lambda vid: {"dur": 45, "ts": now - 40 * 86400}
    NF.D = lambda *p: os.path.join(TMP, "nf_5b", *p)                   # that run only - never this PC's Niche Finder runs
    try:
        for k in "st":
            out_of(RC.pick, link(k))
        out_of(RC.pick, link("u"), None, "short")                      # --kind short: the Shorts of a channel of long videos
    finally:
        NF.fetch_channel, NF.metrics, NF._vcache, NF.D = sv

    def niche(k):                                                       # the niche of the request the pick made for that link
        sid = RC._find_req(link(k))
        return (rj(sid) or {}).get("niche") if sid else None
    ok(lambda: niche("s") == "rap wealth explainers",
       "a pick of a channel link on its own: its new Video Reaper request's niche = the words of the newest Niche Finder run that found "
       f"the channel, never its RPM bucket ({niche('s')!r})")
    ok(lambda: niche("t") == "rap wealth", f"...no run found it: the words its own titles repeat - never {geo!r} ({niche('t')!r})")
    ok(lambda: niche("u") == "rap wealth", "...--kind short on a channel of long videos: the words of the Shorts the pick studies, not of "
       f"its long videos ({niche('u')!r})")


# ============================================================================================ 6. the video maker
def s6():
    print("6. the video maker: a member's style from a drawn channel never becomes a stock-footage video silently")
    req("zz_dstyle", status="ready", stage="done", pct=100, name="Paper Stories", channel={"url": "https://www.youtube.com/@drawnchan", "n": 3, "kind": "long"})
    put("zz_dstyle", "research/drawn.json", DRAWN)
    put("zz_dstyle", "channel.json", {"channel": {"id": "UCdrawnchan000000000000", "url": "https://www.youtube.com/@drawnchan"}})
    req("zz_fstyle", status="ready", stage="done", pct=100, name="Film Stories")
    put("zz_fstyle", "research/drawn.json", FOOT)
    job("zz_vid_d", "zz_dstyle"); job("zz_vid_f", "zz_fstyle"); job("zz_vid_k", "zz_dstyle", kind="stickman")
    os.chdir(TMP)
    try:
        _, o_d = out_of(STA.main, ["show", "zz_vid_d"])
        _, o_f = out_of(STA.main, ["show", "zz_vid_f"])
        _, o_k = out_of(STA.main, ["show", "zz_vid_k"])
    finally:
        os.chdir(ROOT)
    ok(lambda: "DRAWN STYLE - Paper Stories (zz_dstyle) was reaped from a drawn channel (measured: 82 %" in o_d
       and "ask the member ONCE" in o_d and "never become a stock-footage video silently" in o_d,
       "app.status show, a video in a member's style from a drawn channel: DRAWN STYLE - ask the member once, before planning")
    ok(lambda: "python -m studio.reapchannel pick https://www.youtube.com/@drawnchan --n 3" in o_d and "python -m app.reaper drawn zz_dstyle --keep" in o_d
       and "studio.stickman check / render projects/zz_vid_d" in o_d and "not by the automatic planner" in o_d,
       "...both answers with their commands: the drawn look (made first, then this video built by the stickman engine) or --keep")
    ok("DRAWN STYLE" not in o_f and "DRAWN STYLE" not in o_k, "a footage style / another desk's request (stickman): no block (controls)")
    req("zz_dlook", status="ready", stage="done", pct=100, format="stickman", stickman={"aspect": "16:9"})
    put("zz_dlook", "channel.json", {"channel": {"id": "UCdrawnchan000000000000", "url": "https://www.youtube.com/@drawnchan"}})
    os.chdir(TMP)
    try:
        _, o_d2 = out_of(STA.main, ["show", "zz_vid_d"])
    finally:
        os.chdir(ROOT)
    ok(lambda: "its drawn look is ready: zz_dlook" in o_d2, "a drawn look of the same channel is ready: the block names it")
    from studio import plan_gemini as PG
    ok(lambda: "DRAWN STYLE: Paper Stories comes from a drawn channel" in PG.drawn_note({"id": "zz_dstyle", "name": "Paper Stories", "user": True}, "zz_vid_d")
       and PG.drawn_note({"id": "zz_fstyle", "name": "F", "user": True}, "s") == "" and PG.drawn_note({"id": "zz_dstyle", "name": "P"}, "s") == ""
       and PG.drawn_note(None, "s") == "",
       "plan_gemini.drawn_note: the same warning before planning (a member's drawn style only)")
    run("drawn", "zz_dstyle", "--keep")
    os.chdir(TMP)
    try:
        _, o_d3 = out_of(STA.main, ["show", "zz_vid_d"])
    finally:
        os.chdir(ROOT)
    ok(lambda: "DRAWN STYLE BY THE MEMBER'S CHOICE" in o_d3 and "ask the member ONCE" not in o_d3
       and PG.drawn_note({"id": "zz_dstyle", "name": "P", "user": True}, "s") == "",
       "after --keep (a finished style too): one line - made as usual by their choice - never asked again")


# ============================================================================================ 7. the texts
def s7():
    print("7. the texts")
    ok(lambda: all(x in R.STICK_FLOW for x in ("drawn {id}` has its reference", '"## Graphics"', "not drawn yet", "GENERIC figure", "every graphic once")),
       "STICK_FLOW: a switched request skips the fetch, the channel's graphics -> engine items or 'not drawn yet', generic real people")
    ok(lambda: "drawn <id> [--to stickman|doc3d]" in R.__doc__ and "drawn <id> --undo" in R.__doc__ and "drawn <id> --keep" in R.__doc__,
       "app.reaper's docstring lists drawn / --undo / --keep")
    sk = open(os.path.join(ROOT, ".claude", "skills", "video-reaper", "SKILL.md"), encoding="utf-8").read()
    ok("## A drawn / cartoon / vector channel (never a refusal)" in sk and "python -m app.reaper drawn <id>" in sk and "--keep" in sk
       and "--undo" in sk and "GENERIC figures" in sk and "they become literal b-roll" not in sk and "DRAWN CHANNEL" in sk.split("---")[1],
       "the video-reaper skill: its own section (never a refusal, drawn / --keep / --undo, generic real people), its description, no 'literal b-roll'")
    sk2 = open(os.path.join(ROOT, ".claude", "skills", "stickman", "SKILL.md"), encoding="utf-8").read()
    sk3 = open(os.path.join(ROOT, ".claude", "skills", "make-video", "SKILL.md"), encoding="utf-8").read()
    ok("A switched request" in sk2 and "app.reaper drawn <id>" in sk2 and "DRAWN STYLE" in sk3 and "drawn <style> --keep" in sk3,
       "the stickman skill (part B: a switched request) and the make-video skill (the DRAWN STYLE block)")
    ok("--keep --commentary" in sk and "--keep --filmed" in sk and "NOT MEASURED" in sk and "3D-ANIMATED OR FILMED?" in sk
       and "catalog_build/" in sk and "--keep --commentary" in sk3 and "DRAWN LOOK" in sk3 and "catalog_build/" in sk2
       and "--keep [--commentary | --filmed]" in (R.__doc__ or ""),
       "the 2026-11-15 review in the texts: --keep --commentary / --filmed, NOT MEASURED, 3D-ANIMATED OR FILMED?, the catalog build "
       "aside, DRAWN LOOK (video-reaper / make-video / stickman skills, app.reaper's docstring)")


# ============================================================================================ 8. the 2026-11-15 review of 002e0a1
THEME_PY = ('THEME = {"accent": "#F5A524", "hl_h": "100%", "faces": [], "css": ""}\nTEMPLATES = []\n'
            'STYLE = {"name": "Leftover Catalog", "niche": "business", "tagline": "t", "description": "d", "templates": [], "plan": {}, '
            '"shot_len": [2, 4], "planner": "full-frame footage of the exact thing named"}\n\n\ndef demo(hf):\n    pass\n')


def build(sid):
    """a catalog build in user_styles/<sid>/ (theme.py with THEME + STYLE, preview.mp4, poster.jpg, reel.mp4, demo_src/) -> its bytes"""
    home = os.path.join(U.DIR, sid)
    open(os.path.join(home, "theme.py"), "w", encoding="utf-8").write(THEME_PY)
    for nm in ("preview.mp4", "reel.mp4"):
        shutil.copy(VID, os.path.join(home, nm))
    open(os.path.join(home, "poster.jpg"), "wb").write(b"\xff\xd8 the catalog poster")
    os.makedirs(os.path.join(home, "demo_src"), exist_ok=True)
    shutil.copy(VID, os.path.join(home, "demo_src", "clip_1.mp4"))
    return {nm: open(os.path.join(home, nm), "rb").read() for nm in ("theme.py", "preview.mp4", "poster.jpg", "reel.mp4")}


def r1():
    print("8a. review: the '3d render' number is never a verdict - a LOOK, never `drawn` by itself, never the video maker")
    ok(lambda: all(RC.drawn_verdict(s, m, t) != "3d" for s in (0.0, 0.1) for m in (0.0, 0.1) for t in (0.3, 0.342, 0.5, 0.758, 1.0)),
       "drawn_verdict is never '3d', whatever P('3d render') says (measured on this PC: the filmed Deep Wild preview .34, stock b-roll "
       ".40 / .76, the real 3D looks .50 / .07)")
    deep = {"verdict": "3d", "share": 0.0, "mean": 0.029, "three": 0.342, "shots": 22, "seconds": 22.0, "by": "sample", "frames": 24}
    ok(lambda: RC.route_verdict(deep) == "look" and RC.drawn_look_why(deep) == "3d",
       "a drawn.json saved '3d' (002e0a1's verdict on the filmed Deep Wild preview): read as a LOOK - 3D-animated or filmed?")
    ln_, md_ = "", ""
    with contextlib.suppress(Exception):
        ln_ = RC.drawn_line("x", deep)
    with contextlib.suppress(Exception):
        md_ = style_md(deep)
    ok(lambda: "3D-ANIMATED OR FILMED?" in ln_ and "dark filmed footage" in ln_ and "filmed channels <= 0.10" not in ln_
       and "3D-ANIMATED OR FILMED?" in md_ and "--to doc3d" in md_ and "--keep --filmed" in md_ and "filmed channels <= 0.10" not in md_,
       "analyze's last line and CHANNEL_STYLE.md: 3D-ANIMATED OR FILMED? - it fires on dark filmed footage too, both paths; never the "
       "false '(filmed channels <= 0.10)'")
    req("zz_r3d", channel={"url": "https://www.youtube.com/@deepsea", "n": 3, "kind": "long"}, options={"effort": "full"})
    put("zz_r3d", "research/drawn.json", deep)
    _, o_ = run("show", "zz_r3d")
    ok(lambda: "3D-ANIMATED OR FILMED? - measured: the '3d render' picture is 0.34" in o_ and "never a switch on this number alone" in o_
       and "drawn zz_r3d --to doc3d" in o_ and "drawn zz_r3d --keep --filmed" in o_ and "filmed channels <= 0.10" not in o_
       and o_.index("3D-ANIMATED OR FILMED?") < o_.index("PRECISION PROTOCOL - every"),
       "show: 3D-ANIMATED OR FILMED? - LOOK first, the 3D Doc look only after it (--to doc3d) or --keep --filmed, no false claim")
    c_, o_ = run("drawn", "zz_r3d")
    ok(lambda: c_ == 0 and rj("zz_r3d").get("format") == "stickman" and "doc3d" not in rj("zz_r3d"),
       "drawn <id> without --to on a 3D-looking channel: never the 3D Doc look by itself (only --to doc3d, after a LOOK)")
    run("drawn", "zz_r3d", "--undo")
    req("zz_deepsea", status="ready", stage="done", pct=100, name="Deep Sea Tales",
        channel={"url": "https://www.youtube.com/@deepsea", "n": 3, "kind": "long"})
    put("zz_deepsea", "research/drawn.json", dict(deep, by="analyze", per_video={"1": dict(deep), "2": dict(deep)}))
    old_cache("zz_deepold", "3d", status="ready", stage="done", pct=100, name="Deep Sea Old",
              channel={"url": "https://www.youtube.com/@deepold", "n": 3, "kind": "long"})
    ok(lambda: RC.drawn_info("zz_deepold")["verdict"] == "look" and RC.drawn_info("zz_deepold")["by"] == "analyze (its cache)"
       and RC.drawn_info("zz_deepold")["three"] > 0.9,
       "a style analysed before 2026-11-15 whose cache says '3d render' (a dark filmed channel): a LOOK from its cache, never '3d'")
    job("zz_vid_deep", "zz_deepsea"); job("zz_vid_deepold", "zz_deepold")
    o1, o2 = show_of("zz_vid_deep"), show_of("zz_vid_deepold")
    ok(lambda: not any(x in o1 + o2 for x in ("DRAWN STYLE", "3D-animated"))
       and pg().drawn_note({"id": "zz_deepsea", "name": "Deep Sea Tales", "user": True}, "zz_vid_deep") == ""
       and pg().drawn_note({"id": "zz_deepold", "name": "Deep Sea Old", "user": True}, "zz_vid_deepold") == "",
       "the video maker (app.status show, plan_gemini) never asks about 3D - no LOOK happened: no '3D-animated channel', no 1-2 h "
       "reap, no 3D Doc build")
    run("drawn", "zz_deepsea", "--keep", "--filmed")
    o3 = show_of("zz_vid_deep")
    ok(lambda: (rj("zz_deepsea", "research/drawn.json") or {}).get("kept", {}).get("why") == "filmed" and "DRAWN STYLE" not in o3
       and "3D-animated" not in o3,
       "...and once the reap's LOOK said filmed (--keep --filmed): nothing at all - never 'comes from a 3D-animated channel'")


def r2():
    print("8b. review: the video maker knows the commentary exception; --keep records why; the kept line names its usual sources")
    req("zz_comic", status="ready", stage="done", pct=100, name="Comic Vault",
        channel={"url": "https://www.youtube.com/@comicvault", "n": 3, "kind": "long"})
    put("zz_comic", "research/drawn.json", dict(DRAWN, share=0.833, mean=0.743))     # (the comic lore preview measured .83 / .74)
    job("zz_vid_cj", "zz_comic", commentary=True); job("zz_vid_cn", "zz_comic")
    o_c, o_n = show_of("zz_vid_cj"), show_of("zz_vid_cn")
    st_ = {"id": "zz_comic", "name": "Comic Vault", "user": True}
    ok(lambda: "COMMENTARY VIDEO" in o_c and "DRAWN STYLE" not in o_c and "Stickman Studio" not in o_c and "DRAWN STYLE - Comic Vault" in o_n,
       "a decided commentary video (the request says so) in a style measured drawn: the COMMENTARY block only - no Stickman question "
       "(another video in the same style still gets it)")
    ok(lambda: pg().drawn_note(st_, "zz_vid_cj", True) == "" and "DRAWN STYLE" in pg().drawn_note(st_, "zz_vid_cn", False),
       "plan_gemini.drawn_note gives the same answer: nothing for the commentary video, the warning for the other one")
    ok(lambda: "DRAWN STYLE - Comic Vault" in o_n and "(recommended)" not in o_n[o_n.index("DRAWN STYLE - Comic Vault"):]
       and "comments ON drawn works it did not draw" in o_n and o_n.index("--keep --commentary") < o_n.index("ask the member ONCE"),
       "the question of a never-kept drawn style: first the exception (a channel commenting ON drawn works: --keep --commentary, no "
       "question), no '(recommended)'")
    c_, o_ = run("drawn", "zz_comic", "--keep", "--commentary")
    o_n2 = show_of("zz_vid_cn")
    ok(lambda: c_ == 0 and (rj("zz_comic", "research/drawn.json") or {}).get("kept", {}).get("why") == "commentary"
       and "DRAWN STYLE" not in o_n2 and "filmed footage, not drawings" not in o_n2 and pg().drawn_note(st_, "zz_vid_cn") == "",
       "drawn <style> --keep --commentary: saved with its why - no block for any video in it (never 'filmed footage, not drawings' "
       "for comic panels)")
    req("zz_wish", status="ready", stage="done", pct=100, name="Paper Wish")
    put("zz_wish", "research/drawn.json", dict(DRAWN))
    job("zz_vid_w", "zz_wish")
    c_, o_ = run("drawn", "zz_wish", "--keep")
    o_w = show_of("zz_vid_w")
    ok(lambda: c_ == 0 and (rj("zz_wish", "research/drawn.json") or {}).get("kept", {}).get("why") == "member"
       and "DRAWN STYLE BY THE MEMBER'S CHOICE" in o_w and "its usual sources" in o_w and "filmed footage, not drawings" not in o_w + o_,
       "the member's own wish (--keep): saved as such; one line - the style's graphics over its usual sources, never 'filmed "
       "footage, not drawings'")
    for sid_, dv_ in (("zz_kc", dict(DRAWN, kept={"by": "keep", "why": "commentary", "at": 1.0})),
                      ("zz_kf", dict(LOOKV, kept={"by": "keep", "why": "filmed", "at": 1.0}))):
        req(sid_, channel={"url": f"https://www.youtube.com/@{sid_}", "n": 3, "kind": "long"}, options={"effort": "full"})
        put(sid_, "research/drawn.json", dv_)
    _, o_kc = run("show", "zz_kc")
    _, o_kf = run("show", "zz_kf")
    ok(lambda: "comments ON drawn works it did not draw (recorded: python -m app.reaper drawn zz_kc --keep --commentary)" in o_kc
       and "MEMBER'S CHOICE" not in o_kc and "FILMED, BY EYE (recorded: python -m app.reaper drawn zz_kf --keep --filmed)" in o_kf
       and "MEMBER'S CHOICE" not in o_kf,
       "the reaper's show words a kept request by its why: commentary on drawn works / filmed by eye (the member's choice only when "
       "it was)")
    req("zz_flags", channel={"url": "https://www.youtube.com/@zz_flags", "n": 3, "kind": "long"})
    put("zz_flags", "research/drawn.json", DRAWN)
    c1, o1_ = run("drawn", "zz_flags", "--commentary")
    c2, o2_ = run("drawn", "zz_flags", "--keep", "--commentary", "--filmed")
    ok(lambda: c1 != 0 and c2 != 0 and "--commentary | --filmed" in o1_ + o2_ and rj("zz_flags").get("format") is None
       and "kept" not in (rj("zz_flags", "research/drawn.json") or {}),
       "--commentary / --filmed only with --keep / --undo, never both: the usage - nothing switched, nothing saved")


def r3():
    print("8c. review: drawn only when every studied video is; the plan LOOKs at the sheets before the member hears anything")
    st_ = {}
    with contextlib.suppress(Exception):
        st_ = RC.drawn_stats(sh(5, 0.95, v=1) + sh(5, 0.03, v=2) + sh(5, 0.03, v=3), "v")
    ok(lambda: st_["verdict"] == "look" and RC.drawn_look_why(st_) == "mixed" and set(st_["per_video"]) == {"1", "2", "3"}
       and st_["share"] == 0.333,
       "v1 drawn, v2 / v3 filmed, equal time (pooled 33 %): a LOOK - the videos disagree (the review's case: it was 'drawn')")
    ok(lambda: RC.drawn_stats(sh(5, 0.95, v=1) + sh(5, 0.9, v=2) + sh(5, 0.85, v=3))["verdict"] == "drawn",
       "every studied video drawn: drawn (a control)")
    pooled = {"verdict": "drawn", "share": 0.333, "mean": 0.32, "three": 0.01, "shots": 30, "seconds": 90.0, "by": "analyze",
              "per_video": {"1": {"share": 1.0, "mean": 0.9}, "2": {"share": 0.0, "mean": 0.03}, "3": {"share": 0.0, "mean": 0.03}}}
    req("zz_mixed", channel={"url": "https://www.youtube.com/@zz_mixed", "n": 3, "kind": "long"}, options={"effort": "full"})
    put("zz_mixed", "research/drawn.json", pooled)
    _, o_ = run("show", "zz_mixed")
    ok(lambda: RC.drawn_info("zz_mixed")["verdict"] == "look"
       and "DRAWN OR FILMED? - measured: 33 % of the studied picture time is drawn, but the studied videos disagree (v1 100 %, v2 0 %, "
           "v3 0 %" in o_ and "DRAWN CHANNEL - measured" not in o_ and "go on without waiting" not in o_
       and "studio.reapchannel swap zz_mixed" in o_,
       "a drawn.json saved 'drawn' on pooled numbers its videos disagree on: show prints DRAWN OR FILMED? with each video's share and "
       "the swap - never 'Tell the member now ... without waiting'")
    ok(lambda: "the studied videos disagree" in RC.drawn_line("zz_mixed", RC.drawn_info("zz_mixed"))
       and "DRAWN CHANNEL" not in RC.drawn_line("zz_mixed", RC.drawn_info("zz_mixed")),
       "...and the one line analyze / study / start print says so")
    req("zz_drawn_r", channel={"url": "https://www.youtube.com/@zz_drawn_r", "n": 3, "kind": "long"}, options={"effort": "full"})
    put("zz_drawn_r", "research/drawn.json", DRAWN)
    _, o_d = run("show", "zz_drawn_r")
    ok(lambda: "1. LOOK at the sheets first" in o_d and o_d.index("LOOK at the sheets first") < o_d.index(R.DRAWN_TELL["stickman"])
       and "filmed footage in most shots -> python -m app.reaper drawn zz_drawn_r --keep --filmed" in o_d,
       "the DRAWN CHANNEL plan: LOOK at the sheets first, then the one line to the member (filmed in most shots: --keep --filmed)")
    req("zz_win", files=["refs/v1_w1.mp4", "refs/v1_w2.mp4", "refs/v2_w1.mp4"])
    os.makedirs(os.path.join(U.DIR, "zz_win", "refs"), exist_ok=True)
    for w in ("v1_w1", "v1_w2", "v2_w1"):
        shutil.copy(VID, os.path.join(U.DIR, "zz_win", "refs", f"{w}.mp4"))
    sm_ = {}
    with model(0.9), contextlib.suppress(Exception):
        sm_ = RC._drawn_sample("zz_win", [os.path.join(U.DIR, "zz_win", "refs", f"{w}.mp4") for w in ("v1_w1", "v1_w2", "v2_w1")])
    ok(lambda: set(sm_["per_video"]) == {"v1", "v2"} and sm_["verdict"] == "drawn",
       "a frame sample of fetched windows: per VIDEO (v1_w1 + v1_w2 count for v1), never per window")


def r4():
    print("8d. review: no picture model - known before a frame is grabbed, saved once, show says the eyes decide")
    req("zz_nm_show", files=["ref/ref.mp4"], options={"effort": "full"}); os.makedirs(os.path.join(U.DIR, "zz_nm_show", "ref"), exist_ok=True)
    shutil.copy(VID, os.path.join(U.DIR, "zz_nm_show", "ref", "ref.mp4"))
    _, o1 = run("show", "zz_nm_show")
    d1 = rj("zz_nm_show", "research/drawn.json") or {}
    _, o2 = run("show", "zz_nm_show")
    d2 = rj("zz_nm_show", "research/drawn.json") or {}
    ok(lambda: "DRAWN OR FILMED? - NOT MEASURED" in o1 and "YTA_NO_GATE=1" in o1 and "your eyes decide" in o1
       and "drawn zz_nm_show --keep --filmed" in o1 and "drawn zz_nm_show --to doc3d" in o1
       and "never refused: once its videos are here" not in o1 and o1.index("NOT MEASURED") < o1.index("PRECISION PROTOCOL - every"),
       "show on a PC without the picture model: NOT MEASURED - the eyes decide from the sheets, every path named, before the catalog "
       "flow (never the promise of a plan that cannot come)")
    ok(lambda: d1.get("off") == "env" and d2.get("at") == d1.get("at") and "NOT MEASURED" in o2 and "24 frames" not in o1 + o2
       and not os.path.exists(os.path.join(U.DIR, "zz_nm_show", "research", ".drawn")),
       "...no frame grabbed (no research/.drawn), the marker saved once: the next show reads it and grabs nothing")
    env_back = None
    os.environ.pop("YTA_NO_GATE", None)
    try:
        with contextlib.suppress(Exception):
            env_back = RC.drawn_retry({"off": "env"})
    finally:
        os.environ["YTA_NO_GATE"] = "1"
    ok(lambda: RC.drawn_retry({"off": "env"}) is False and env_back is True and RC.drawn_retry({"off": "load", "at": time.time()}) is False
       and RC.drawn_retry({"off": "load", "at": time.time() - 25 * 3600}) is True,
       "measured again only when the model can be here: once YTA_NO_GATE is off ('env'), a day later ('load': a repaired PyTorch)")
    md_, ln_ = "", ""
    with contextlib.suppress(Exception):
        mk = RC.drawn_off("env", "analyze")
        md_, ln_ = style_md(mk), RC.drawn_line("x", mk)
    ok(lambda: "DRAWN OR FILMED? - NOT MEASURED" in md_ and "--keep --filmed" in md_ and "NOT MEASURED" in ln_ and "LOOK at the sheets" in ln_,
       "an analysis without the model: CHANNEL_STYLE.md and its last line say NOT MEASURED - LOOK at the sheets")


def r5():
    print("8e. review: the switch moves the catalog build aside; a drawn look is never a catalog style; a NICHE MATCH asks first")
    SB = "zz_build"
    home = os.path.join(U.DIR, SB)
    req(SB, files=["refs/v1_w1.mp4"], status="running", stage="analyse", pct=30, options={"effort": "full"},
        channel={"url": "https://www.youtube.com/@buildchan", "n": 3, "kind": "long"})
    os.makedirs(os.path.join(home, "refs"), exist_ok=True); shutil.copy(VID, os.path.join(home, "refs", "v1_w1.mp4"))
    put(SB, "research/drawn.json", DRAWN)
    before = build(SB)
    names = ("theme.py", "preview.mp4", "poster.jpg", "reel.mp4", "demo_src")
    c_, o_ = run("drawn", SB)
    r_ = rj(SB) or {}
    ok(lambda: c_ == 0 and r_.get("format") == "stickman" and not any(os.path.exists(os.path.join(home, nm)) for nm in names)
       and all(os.path.exists(os.path.join(home, "catalog_build", nm)) for nm in names)
       and set(r_["drawn_from"]["moved"]) == set(names) and "catalog_build/" in o_,
       "drawn <id>: the catalog build (theme.py, preview.mp4, poster.jpg, reel.mp4, demo_src/) waits in catalog_build/ - drawn_from "
       "records it, the output says so")
    from studio.stickman import themes as T
    json.dump({"STICKMAN": {"scene": {"bg": "#222222"}, "fig": {"head": "round"}, "accept": ["the look"]}},
              open(os.path.join(home, "theme.json"), "w"))
    open(os.path.join(home, "preview.mp4"), "wb").write(open(VID, "rb").read() + b" the look's own reel")
    at = float((r_.get("drawn_from") or {}).get("at") or time.time())
    os.utime(os.path.join(home, "preview.mp4"), (at - 3600, at - 3600))
    p_old, p_new, root0 = ["?"], ["?"], T._ROOT
    T._ROOT = TMP                                                       # (the engine finds looks in <root>/user_styles)
    try:
        with contextlib.suppress(Exception):
            p_old = R.check(rj(SB))
            os.utime(os.path.join(home, "preview.mp4"), None)
            p_new = R.check(rj(SB))
    finally:
        T._ROOT = root0
    ok(lambda: any("older than the switch" in p for p in p_old) and p_new == [],
       "check / done of the switched look: a preview.mp4 older than the switch (the catalog's stock-footage reel) is refused; the "
       "look's own reel passes")
    c_, o_ = run("drawn", SB, "--undo")
    ok(lambda: c_ == 0 and all(open(os.path.join(home, nm), "rb").read() == b for nm, b in before.items())
       and os.path.isfile(os.path.join(home, "demo_src", "clip_1.mp4")) and os.path.isfile(os.path.join(home, "drawn_build", "preview.mp4"))
       and not os.path.exists(os.path.join(home, "catalog_build")) and "drawn_from" not in rj(SB),
       "--undo: the catalog build back byte for byte (theme.py, preview, poster, reel, demo_src/), the look's own reel in drawn_build/")
    req("zz_look_left", status="ready", stage="done", pct=100, name="Leftover Look", format="stickman", stickman={"aspect": "16:9"},
        drawn_from={"at": 1.0, "to": "stickman", "keys": {}})
    build("zz_look_left")                                               # (a look 002e0a1 switched: its catalog theme.py + reel left)
    req("zz_cat_ok", status="ready", stage="done", pct=100, name="A Catalog Style")
    build("zz_cat_ok")
    ids = []
    with contextlib.suppress(Exception):
        ids = [e["id"] for e in U.entries()]
    ok(lambda: "zz_look_left" not in ids and "zz_cat_ok" in ids,
       "user_styles.entries(): a ready Stickman look with a leftover catalog theme.py is never a catalog style (My styles, Autopilot) - "
       "a catalog style still is")
    job("zz_vid_u", "deepdive")
    os.chdir(TMP)
    try:
        c_, o_ = out_of(STA.main, ["use-style", "zz_vid_u", "zz_look_left"])
    finally:
        os.chdir(ROOT)
    ok(lambda: c_ != 0 and "BUILT in it" in o_
       and json.load(open(os.path.join(STA.PROJ, "zz_vid_u", "job.json")))["options"]["style"] == "deepdive",
       "app.status use-style <slug> <a drawn look>: refused - the video is built in the look (how), the request untouched")
    job("zz_vid_l", "zz_look_left")
    o_l = show_of("zz_vid_l")
    ok(lambda: "DRAWN LOOK - Leftover Look (zz_look_left) is a Stickman Studio look" in o_l and '"theme": "zz_look_left"' in o_l
       and "[plan] DRAWN LOOK" in pg().drawn_note(None, "zz_vid_l", False, "zz_look_left"),
       "a video whose style IS a drawn look: app.status show and plan_gemini say it is BUILT in it (one answer), never a b-roll plan")
    req("zz_niche", channel={"url": "https://www.youtube.com/@nichechan", "n": 3, "kind": None}, base_style="deepdive",
        niche_refs=["https://www.youtube.com/@nichechan"], for_request="zz_vid_n", options={"effort": "full"}, status="running")
    put("zz_niche", "research/drawn.json", DRAWN)
    open(os.path.join(U.DIR, "zz_niche", "theme.py"), "w", encoding="utf-8").write(THEME_PY)      # (from-style seeds theme.py)
    job("zz_vid_n", "deepdive", niche_style="zz_niche")
    _, o_ = run("show", "zz_niche")
    ok(lambda: "ASK the member ONCE (a NICHE MATCH request: they chose the catalog style deepdive for their video zz_vid_n)" in o_
       and "go on without waiting" not in o_,
       "show of a NICHE MATCH request measured drawn: ASK the member once (they chose a catalog style for their video) - never 'go on "
       "without waiting'")
    c_, o_ = run("drawn", "zz_niche")
    jn = json.load(open(os.path.join(STA.PROJ, "zz_vid_n", "job.json")))
    nb1, nb2 = "", ""
    with contextlib.suppress(Exception):
        nb1 = STA.niche_block("zz_vid_n", jn)
        rr = rj("zz_niche"); rr["status"] = "ready"
        json.dump(rr, open(os.path.join(U.DIR, "zz_niche", "request.json"), "w"))
        nb2 = STA.niche_block("zz_vid_n", jn)
    ok(lambda: c_ == 0 and "NICHE MATCH: this request tuned the catalog style deepdive for the video zz_vid_n" in o_
       and not os.path.exists(os.path.join(U.DIR, "zz_niche", "theme.py"))
       and "NICHE MATCH IN PROGRESS - A DRAWN LOOK" in nb1 and "use-style" not in nb1
       and "NICHE MATCH -> A DRAWN LOOK" in nb2 and "never use-style" in nb2 and "app.status use-style" not in nb2,
       "drawn <a NICHE MATCH request>: its seeded theme.py waits aside, the member's video is BUILT in the look - niche_block says "
       "so (in progress / ready), never use-style")
    if os.name == "nt":                                                 # (Windows: a file open in another program cannot move)
        req("zz_lock", status="running", channel={"url": "https://www.youtube.com/@lockchan", "n": 3, "kind": "long"})
        put("zz_lock", "research/drawn.json", DRAWN)
        build("zz_lock")
        fh = open(os.path.join(U.DIR, "zz_lock", "preview.mp4"), "rb")
        try:
            c_, o_ = run("drawn", "zz_lock")
        finally:
            fh.close()
        ok(lambda: c_ != 0 and "nothing changed" in o_ and os.path.isfile(os.path.join(U.DIR, "zz_lock", "theme.py"))
           and os.path.isfile(os.path.join(U.DIR, "zz_lock", "preview.mp4")) and rj("zz_lock").get("format") is None,
           "a file of the build open in another program: nothing changed - theme.py put back, still a catalog request")


# ============================================================================================ 9. the 2026-11-15 check of d1498e0
def ready_style(sid, dv=None, theme=True, files=False, **kw):
    """a FINISHED member style (status ready) - its drawn.json dv, theme.py (a catalog STYLE: listed in the catalog / Autopilot),
    its own uploaded reference ref/ref.mp4"""
    req(sid, **dict({"status": "ready", "stage": "done", "pct": 100, "detail": "Your style is in the catalog"}, **kw,
                    **({"files": ["ref/ref.mp4"]} if files else {})))
    if dv is not None:
        put(sid, "research/drawn.json", dv)
    if theme:
        open(os.path.join(U.DIR, sid, "theme.py"), "w", encoding="utf-8").write(THEME_PY)
        shutil.copy(VID, os.path.join(U.DIR, sid, "preview.mp4"))
    if files:
        os.makedirs(os.path.join(U.DIR, sid, "ref"), exist_ok=True)
        shutil.copy(VID, os.path.join(U.DIR, sid, "ref", "ref.mp4"))


def reopened(sid, link):
    """what user_styles.download_ref does to a FINISHED style before it downloads a side video over it (the UNDO record: its status,
    files and the fingerprint of what `done` verified; its own ref/ref.mp4 kept aside) - then the side video in ref/ref.mp4"""
    r = rj(sid)
    U._keep_undo(sid, r)
    r.update(status="waiting", stage="waiting", detail="Waiting for Claude - say: reap my style", url=link, files=["ref/ref.mp4"])
    U.write(r)
    os.makedirs(os.path.join(U.DIR, sid, "ref"), exist_ok=True)
    shutil.copy(VID, os.path.join(U.DIR, sid, "ref", "ref.mp4"))


def c1():
    print("9a. check: Autopilot never page-renders a member's style measured drawn that nobody decided (styles, setup, status, the "
          "render step, app/jobs.py s_plan)")
    from studio import autopilot as AP, scripter as SC, headless as HL
    from app import jobs as JB
    for sid, dv in (("zz_apd", DRAWN), ("zz_apk", dict(DRAWN, kept={"by": "keep", "why": "member", "at": 1.0})),
                    ("zz_apc", dict(DRAWN, kept={"by": "keep", "why": "commentary", "at": 1.0})), ("zz_apf", FOOT)):
        ready_style(sid, dv, name=sid.replace("zz_", "Ap ").title())
    sts = {}
    with contextlib.suppress(Exception):
        sts = {s["id"]: s for s in AP.styles()}
    ok(lambda: sts["zz_apd"]["page"] is False and "drawn channel" in sts["zz_apd"]["why"] and "catalog style" in sts["zz_apd"]["why"]
       and "drawn look" in sts["zz_apd"]["why"],
       "autopilot.styles(): a member's style measured drawn that nobody decided - page False with a plain reason (the member decides "
       "once: its drawn look, or keep it as a catalog style)")
    ok(lambda: all(sts[s]["page"] is True and "why" not in sts[s] for s in ("zz_apk", "zz_apc", "zz_apf")),
       "...kept (--keep, --keep --commentary) or filmed: page True as before (a control)")
    sv = (AP.voice_ok, AP.my_voices, AP._channel_now, AP._new_channel, AP._ensure_feed)
    AP.voice_ok, AP.my_voices = (lambda v: True), (lambda: [{"id": "clone:me", "name": "Me"}])
    AP._channel_now = lambda link, cb=None: ({"id": "UC" + "m" * 22, "name": "Member", "subs": 10}, "UC" + "m" * 22, False)
    AP._new_channel, AP._ensure_feed = (lambda old, cid: None), (lambda link, cid: "Autopilot reads the winners of your 1 niche feed(s) in My feeds.")
    stk, std, note, sl = {}, {}, "", []
    try:
        with contextlib.suppress(Exception, SystemExit):
            stk, _ = AP.setup("https://www.youtube.com/@member", "zz_apk", "clone:me", 1, "page")
        with contextlib.suppress(Exception, SystemExit):
            std, note = AP.setup("https://www.youtube.com/@member", "zz_apd", "clone:me", 1, "page")
            sl = AP.status_lines(AP.state(), None)
    finally:
        AP.voice_ok, AP.my_voices, AP._channel_now, AP._new_channel, AP._ensure_feed = sv
    ok(lambda: std["render"] == "claude" and "comes from a drawn channel" in note and "My feeds" in note and stk["render"] == "page",
       "setup with it (render 'page' asked): the Claude console makes its videos, the page's note says why; a kept style stays 'page'")
    ok(lambda: any("comes from a drawn channel" in x and "DRAWN STYLE" in x for x in sl),
       "python -m studio.autopilot status says it too (the style comes from a drawn channel: its DRAWN STYLE block)")
    enq, runs = [], {}
    sv2 = (SC.to_video, AP._enqueue, AP.PROJ, JB.PROJ)

    def fake_to_video(sid, style, title=None, sfx=True):
        slug = f"zz-ap-{style}"
        os.makedirs(os.path.join(STA.PROJ, slug), exist_ok=True)
        return {"id": "j_" + style, "slug": slug, "title": title or "x", "status": "waiting", "created": time.time(), "stages": {},
                "options": {"style": style, "runner": "claude", "accent": "#F5A524", "captions": False}}
    SC.to_video, AP._enqueue = fake_to_video, (lambda j: enq.append(j["options"]["style"]))
    AP.PROJ = JB.PROJ = STA.PROJ
    try:
        for sid in ("zz_apd", "zz_apk"):
            rr = {"id": f"zz-run-{sid}", "stage": "render", "style": sid, "render": "page", "sid": "zz-script", "voice": "clone:me",
                  "kind": "long", "idea": {"subject": "x"}, "created": time.time(), "day": AP._today(), "kit": {"title": "Why X failed"}}
            with contextlib.suppress(Exception, SystemExit):
                runs[sid] = AP.advance(rr, False, True)
    finally:
        SC.to_video, AP._enqueue, AP.PROJ, JB.PROJ = sv2
    ok(lambda: runs["zz_apd"]["render"] == "claude" and "zz_apd" not in enq and any("drawn channel" in m for _, m in runs["zz_apd"]["log"])
       and json.load(open(os.path.join(STA.PROJ, "zz-ap-zz_apd", "job.json")))["options"]["runner"] == "claude",
       "the render step: a run set up on 'page' before the style was measured goes to the Claude console (never the studio's own "
       "pipeline), the reason in its log")
    ok(lambda: runs["zz_apk"]["render"] == "page" and "zz_apk" in enq, "...a kept style is page-rendered as before (a control)")
    calls, msg = [], {}
    sv3 = (JB.run_proc, JB.PROJ, HL.available)
    JB.run_proc, JB.PROJ, HL.available = (lambda j, args, **k: (calls.append(j["options"]["style"]), 1)[1]), STA.PROJ, (lambda *a, **k: False)
    try:
        for sid in ("zz_apd", "zz_apk"):
            jj = {"id": "p_" + sid, "slug": f"zz-plan-{sid}", "stages": {}, "options": {"style": sid, "autopilot": f"zz-run-{sid}",
                                                                                        "runner": "autopilot", "accent": "#F5A524", "captions": False}}
            os.makedirs(os.path.join(STA.PROJ, jj["slug"]), exist_ok=True)
            try:
                JB.s_plan(jj)
                msg[sid] = "planned"
            except Exception as e:                                      # noqa: BLE001
                msg[sid] = str(e)
    finally:
        JB.run_proc, JB.PROJ, HL.available = sv3
    ok(lambda: "comes from a drawn channel" in msg["zz_apd"] and "Claude console" in msg["zz_apd"] and "zz_apd" not in calls,
       "app/jobs.py s_plan: an Autopilot page request in it (queued before the measure) stops with the reason before any plan - "
       "Try again hands it to the console")
    ok(lambda: "zz_apk" in calls, "...a kept style is planned as before (a control)")


def c2():
    print("9b. check: never wait on a GPU install - show never loads the picture model; study and the video maker's measure test the "
          "install lock first (held: not measured yet, nothing saved); a later run measures")
    from studio import torchguard as TG, gate as GT
    g = TG._gs()
    ok(g is not None and hasattr(g, "OsLock"), "tools/gpu_setup.py loads (its install lock) (a control)")
    lock0 = g.ILOCK
    os.makedirs(os.path.join(TMP, "venv"), exist_ok=True)
    g.ILOCK = os.path.join(TMP, "venv", "gpu_install.lock")              # (never the PC's own .venv lock)
    holder = g.OsLock(g.ILOCK)                                          # tools/gpu_setup.py holds it alone while pip installs PyTorch
    held = holder.acquire(0)
    loads, load0, probs0, env0 = [], GT._load, RC._siglip_probs, os.environ.pop("YTA_NO_GATE", None)
    GT._load = lambda: (loads.append(1), {"m": object(), "p": None, "dev": "cpu"})[1]     # (a load here = a wait behind the install)
    RC._siglip_probs = stand_in(0.9)
    req("zz_gpu", files=["ref/ref.mp4"])
    os.makedirs(os.path.join(U.DIR, "zz_gpu", "ref"), exist_ok=True); shutil.copy(VID, os.path.join(U.DIR, "zz_gpu", "ref", "ref.mp4"))
    ready_style("zz_gpu_r", None, files=True, name="Gpu Ready")
    job("zz_vid_gpu", "zz_gpu_r")
    o1 = o2 = o3 = o4 = ""
    t1 = t2 = 99.0
    n1 = n2 = n3 = -1
    d_held = d_held_r = "?"
    try:
        t0 = time.time(); _, o1 = run("show", "zz_gpu"); t1, n1 = time.time() - t0, len(loads)
        t0 = time.time(); _, o2 = run("study", "zz_gpu"); t2, n2 = time.time() - t0, len(loads)
        o3 = show_of("zz_vid_gpu"); n3 = len(loads)
        d_held, d_held_r = rj("zz_gpu", "research/drawn.json"), rj("zz_gpu_r", "research/drawn.json")
        holder.release()
        _, o4 = run("study", "zz_gpu")
    finally:
        holder.release()
        g.ILOCK, GT._load, RC._siglip_probs = lock0, load0, probs0
        os.environ["YTA_NO_GATE"] = env0 or "1"
    ok(lambda: held and "[drawn]" not in o1 and n1 == 0 and "PRECISION PROTOCOL - every" in o1 and t1 < 15,
       f"show of an unmeasured upload never loads the picture model ({t1:.1f} s, {n1} load(s)) - study / analyze measure (the check: "
       "show waited behind a GPU install, up to 20 min)")
    ok(lambda: "not measured yet (the GPU install is running)" in o2 and n2 == 0 and d_held is None and t2 < 30,
       f"study while a GPU install holds the lock: 'not measured yet (the GPU install is running)' at once ({t2:.1f} s), no model load, "
       "nothing saved (no marker that stops a later measure)")
    ok(lambda: "not measured yet (the GPU install is running)" in o3 and n3 == 0 and d_held_r is None,
       "the video maker's one-time measure of a finished style (app.status show): the same - at once, nothing saved")
    ok(lambda: "[drawn] drawn or filmed? 24 frames" in o4 and (rj("zz_gpu", "research/drawn.json") or {}).get("verdict") == "drawn"
       and len(loads) >= 1, "...the install over: the next study measures it (a frame sample -> research/drawn.json)")


def c3():
    print("9c. check: finished styles - measured once by the video maker (never a reopened one), show gives the NEW-request path "
          "(never the in-place switch), --keep / --look refused while download_ref has it reopened (done still puts it back)")
    ready_style("zz_upr", None, files=True, name="Vector Ready")
    job("zz_vid_upr", "zz_upr")
    with model(0.9):
        n0 = len(CALLS)
        _, o_r = run("show", "zz_upr")
        n1 = len(CALLS)
        o_v1 = show_of("zz_vid_upr")
        n2 = len(CALLS)
        o_v2 = show_of("zz_vid_upr")
        n3 = len(CALLS)
    ok(lambda: n1 == n0 and n2 == n0 + 1 and CALLS[-1]["tag"] == "drawn" and "DRAWN STYLE - Vector Ready (zz_upr)" in o_v1
       and n3 == n2 and "DRAWN STYLE - Vector Ready (zz_upr)" in o_v2 and (rj("zz_upr", "research/drawn.json") or {}).get("by") == "sample",
       "a FINISHED upload style nothing measured: the video maker's DRAWN STYLE path (app.status show) measures it ONCE - a frame "
       "sample cached in research/drawn.json - and asks; the reaper's show of it measures nothing")
    ready_style("zz_upl", {"verdict": None, "off": "load", "why": "x", "by": "sample", "at": time.time() - 25 * 3600}, files=True,
                name="Vector Load")
    job("zz_vid_upl", "zz_upl")
    with model(0.9):
        o_l = show_of("zz_vid_upl")
    ok(lambda: "DRAWN STYLE - Vector Load (zz_upl)" in o_l and (rj("zz_upl", "research/drawn.json") or {}).get("verdict") == "drawn",
       "...and one whose 'the picture model does not load' marker is a day old: measured there again (a repaired PyTorch)")
    ready_style("zz_upu", None, files=True, name="Vector Reopened")
    reopened("zz_upu", "https://youtu.be/SideVideo01")
    job("zz_vid_upu", "zz_upu")
    with model(0.9):
        n4 = len(CALLS)
        show_of("zz_vid_upu")
        n5 = len(CALLS)
    ok(n5 == n4 and not os.path.exists(os.path.join(U.DIR, "zz_upu", "research", "drawn.json")),
       "...never a style download_ref reopened (its research stays as done verified it) (a control)")
    ready_style("zz_rdy", DRAWN, name="Paper Empire", channel={"url": "https://www.youtube.com/@paperempire", "n": 3, "kind": "long"})
    c_, o_ = run("show", "zz_rdy")
    c2_, o2_ = run("drawn", "zz_rdy")
    pick_ = 'python -m studio.reapchannel pick https://www.youtube.com/@paperempire --n 3 --name "Paper Empire drawn"'
    ok(lambda: c_ == 0 and "a NEW request" in o_ and pick_ in o_ and "drawn <new id>" in o_ and pick_ in o2_
       and "drawn zz_rdy   ->" not in o_ and "no new download" not in o_ and "go on without waiting" not in o_
       and o_.index("a NEW request") < o_.index("PRECISION PROTOCOL"),
       "show of a FINISHED drawn style: it stays, its drawn look is a NEW request (the same pick `drawn` gives) - never the in-place "
       "switch `drawn` refuses, never 'tell the member now'")
    ready_style("zz_und", DRAWN, files=True, name="Undo Style")
    reopened("zz_und", "https://youtu.be/SideVideo02")
    dj0 = open(os.path.join(U.DIR, "zz_und", "research", "drawn.json"), encoding="utf-8").read()
    _, o_s = run("show", "zz_und")
    c1_, o1_ = run("drawn", "zz_und", "--keep")
    c2_, o2_ = run("drawn", "zz_und", "--look")
    same = open(os.path.join(U.DIR, "zz_und", "research", "drawn.json"), encoding="utf-8").read() == dj0
    c3_, o3_ = run("done", "zz_und")
    ok(lambda: "UNDO:" in o_s and "python -m app.reaper done zz_und puts it back" in o_s and "go on without waiting" not in o_s
       and "drawn zz_und   ->" not in o_s,
       "show of a finished style download_ref reopened (UNDO): done puts it back first - never the in-place plan")
    ok(lambda: c1_ != 0 and c2_ != 0 and "put it back first: python -m app.reaper done zz_und" in o1_
       and "put it back first: python -m app.reaper done zz_und" in o2_ and same and c3_ == 0 and rj("zz_und")["status"] == "ready",
       "drawn --keep / --look while download_ref has a finished style reopened: refused (put it back first) - research/drawn.json "
       "untouched, so done still puts it back as it was")


def c4():
    print("9d. check: --undo sets the drawn look's own files aside too (never also a stickman / 3D Doc look); an add-on export never "
          "carries catalog_build/ or drawn_build/")
    from studio.stickman import themes as T
    from studio.doc3d import looks as LK
    from studio import autopilot as AP, addons as A
    for sid, to in (("zz_lft", "stickman"), ("zz_lft3", "doc3d")):
        home = os.path.join(U.DIR, sid)
        req(sid, files=["refs/v1_w1.mp4"], status="running", stage="analyse", pct=30, options={"effort": "full"},
            channel={"url": f"https://www.youtube.com/@{sid}", "n": 3, "kind": "long"})
        os.makedirs(os.path.join(home, "refs"), exist_ok=True); shutil.copy(VID, os.path.join(home, "refs", "v1_w1.mp4"))
        put(sid, "research/drawn.json", DRAWN)
        build(sid)
        run("drawn", sid, *(["--to", "doc3d"] if to == "doc3d" else []))
        json.dump({"STICKMAN": {"scene": {"bg": "#222222"}, "fig": {"head": "round"}, "accept": ["the look"]}} if to == "stickman" else
                  {"DOC3D": {"look": "casefile", "accept": ["the look"]}}, open(os.path.join(home, "theme.json"), "w"))
        open(os.path.join(home, "preview.mp4"), "wb").write(open(VID, "rb").read() + b" the look's own reel")
        open(os.path.join(home, "poster.jpg"), "wb").write(b"\xff\xd8 the look's own poster")
        run("drawn", sid, "--undo")
        rr = rj(sid); rr.update(status="ready", stage="done", pct=100)  # (the catalog flow then finishes it as a catalog style)
        json.dump(rr, open(os.path.join(home, "request.json"), "w"))
    ut, lu, lk3, aps, root0 = {"?": 1}, "?", "?", [], T._ROOT
    T._ROOT = TMP                                                       # (the engine finds looks in <root>/user_styles)
    try:
        with contextlib.suppress(Exception):
            ut, lu, lk3 = T.user_themes(), T.load_user("zz_lft"), LK.get("zz_lft3")
            aps = [s["id"] for s in AP.styles()]
    finally:
        T._ROOT = root0
    ok(lambda: all(not os.path.exists(os.path.join(U.DIR, s, "theme.json")) and os.path.isfile(os.path.join(U.DIR, s, "drawn_build", "theme.json"))
                   for s in ("zz_lft", "zz_lft3")) and os.path.isfile(os.path.join(U.DIR, "zz_lft", "drawn_build", "poster.jpg"))
       and open(os.path.join(U.DIR, "zz_lft", "theme.py"), encoding="utf-8").read() == THEME_PY,
       "--undo: the look's own theme.json (stickman and 3D Doc), preview and poster wait in drawn_build/ - the catalog build is back")
    ok(lambda: "zz_lft" not in ut and lu is None and lk3 is None and "stickman:zz_lft" not in aps and "zz_lft" in aps and "zz_lft3" in aps,
       "...so the restored catalog style is never also a stickman look (studio.stickman.themes.user_themes, Autopilot) nor a 3D Doc look "
       "(studio.doc3d.looks) - only a catalog style")
    ok(lambda: A._private("catalog_build/theme.py") and A._private("drawn_build/theme.json") and A._private("Drawn_Build/preview.mp4")
       and A._private("catalog_build/demo_src/a.mp4") and A._private("assets/drawn_build/x.png") is None,
       "studio/addons.py: catalog_build/ and drawn_build/ at the top of a style never ship (the export leaves them out, the scan "
       "blocks them); a style's own folder of that name deeper in is no build")


def c5():
    print("9e. check: the DRAWN STYLE block names a drawn look being made (never a 2nd pick); drawn <style> --look records the member's "
          "choice")
    cid = "UC" + "c" * 22
    ready_style("zz_coin", DRAWN, theme=False, name="Coin Tales", channel={"url": "https://www.youtube.com/@coinchan", "n": 3, "kind": "long"})
    put("zz_coin", "channel.json", {"channel": {"id": cid, "url": "https://www.youtube.com/@coinchan"}})
    req("zz_coin_look", status="running", stage="analyse", pct=40, name="Coin Look", format="stickman", stickman={"aspect": "16:9"},
        drawn_from={"at": 1.0, "to": "stickman", "keys": {}, "moved": []}, channel={"url": "https://www.youtube.com/@coinchan", "n": 3})
    put("zz_coin_look", "channel.json", {"channel": {"id": cid, "url": "https://www.youtube.com/@coinchan"}})
    job("zz_vid_c1", "zz_coin"); job("zz_vid_c2", "zz_coin")
    o1 = show_of("zz_vid_c1")
    ok(lambda: "being made: zz_coin_look (running" in o1 and "studio.reapchannel pick" not in o1 and "ask the member ONCE" in o1,
       "a drawn look of the same channel still being made (running): the block names it - never another pick (the check: only ready "
       "looks were named, so every video started a 2nd look)")
    c_, o_ = run("drawn", "zz_coin", "--look")
    o2 = show_of("zz_vid_c2")
    nt = ""
    with contextlib.suppress(Exception):
        nt = pg().drawn_note(None, "zz_vid_c2", False, "zz_coin")
    ok(lambda: c_ == 0 and isinstance((rj("zz_coin", "research/drawn.json") or {}).get("look"), dict) and "ask the member ONCE" not in o2
       and "THE MEMBER CHOSE ITS DRAWN LOOK" in o2 and "being made: zz_coin_look" in o2 and "[plan] DRAWN STYLE" in nt and "chose" in nt,
       "drawn <style> --look records the member's 'drawn look' (research/drawn.json \"look\"): the next video never asks again - it is "
       "built in that look (app.status show, plan_gemini)")
    ready_style("zz_pk", DRAWN, theme=False, name="Paper Kings")       # (an upload style: no channel.json)
    req("paper_kings_drawn", name="Paper Kings drawn", channel={"url": "https://www.youtube.com/@paperkings", "n": 3, "kind": "long"})
    job("zz_vid_pk", "zz_pk")
    o3 = show_of("zz_vid_pk")
    ok(lambda: "being made: paper_kings_drawn (waiting" in o3 and "python -m app.reaper drawn paper_kings_drawn" in o3
       and "studio.reapchannel pick" not in o3,
       "...the request the block's own pick made (\"<name> drawn\", not switched yet): named too - never a 2nd pick")
    run("drawn", "zz_coin", "--keep")
    o4 = show_of("zz_vid_c2")
    ok(lambda: "look" not in (rj("zz_coin", "research/drawn.json") or {}) and "DRAWN STYLE BY THE MEMBER'S CHOICE" in o4,
       "--keep afterwards: the member changed their mind - a catalog style (a control)")


def c6():
    print("9f. check: show of a finished, built-in or kept style prints nothing new; the 'never refused' line only for a request in "
          "progress")
    ready_style("zz_quiet", None, theme=False, files=True, name="Quiet Upload")
    norm = lambda s: "\n".join(x for x in s.splitlines() if '"updated"' not in x)
    real, res = R.drawn_block, {}
    for sid in ("zz_quiet", "archive_desk", "zz_apk", "zz_deepsea", "zz_deepold"):
        c_, o_ = run("show", sid)
        R.drawn_block = lambda r, d: ""
        try:
            _, o0 = run("show", sid)
        finally:
            R.drawn_block = real
        res[sid] = c_ == 0 and norm(o_) == norm(o0) and "never refused" not in o_
    ok(lambda: all(res.values()),
       f"show of a finished style - nothing measured, a built-in pack, kept as a catalog style, a LOOK verdict - prints exactly what it "
       f"prints without the drawn routing ({res})")
    _, o_ = run("show", "zz_unmeasured")
    ok("A drawn / cartoon / vector channel is never refused" in o_,
       "...a catalog request in progress, nothing measured yet: its one line (a control)")


def c7():
    print("9g. check: the texts - app.reaper's docstring, the video-reaper / make-video / stickman / autopilot skills")
    sk = {n: open(os.path.join(ROOT, ".claude", "skills", n, "SKILL.md"), encoding="utf-8").read()
          for n in ("video-reaper", "make-video", "stickman", "autopilot")}
    rd = R.__doc__ or ""
    ok(lambda: "python -m app.reaper drawn <id> --look" in rd and "never `show`" in rd
       and "not measured yet (the GPU install is running)" in sk["video-reaper"] and "drawn <id> --look" in sk["video-reaper"]
       and "drawn_build/" in sk["video-reaper"] and "done <id>` puts it back first" in sk["video-reaper"]
       and "drawn <style> --look" in sk["make-video"] and "never a 2nd pick" in sk["make-video"] and "drawn_build/" in sk["stickman"]
       and "drawn channel nobody decided" in sk["autopilot"],
       "the check in the texts: study measures (never show, never behind a GPU install), --look, finished styles, the UNDO refusal, "
       "drawn_build/, a look being made is named, Autopilot hands a drawn style nobody decided to the console")


def c8():
    print("9h. check of 97a1e8c: the reaper's show of a FINISHED drawn style names its drawn look (being made / ready) and the member's "
          "--look choice - never another pick; drawn --look only on a style measured drawn")
    cid = "UC" + "h" * 22
    ready_style("zz_hold", DRAWN, theme=False, name="Hold Tales", channel={"url": "https://www.youtube.com/@holdchan", "n": 3, "kind": "long"})
    put("zz_hold", "channel.json", {"channel": {"id": cid, "url": "https://www.youtube.com/@holdchan"}})
    req("zz_hold_look", status="running", stage="analyse", pct=30, name="Hold Look", format="stickman", stickman={"aspect": "16:9"},
        drawn_from={"at": 1.0, "to": "stickman", "keys": {}, "moved": []}, channel={"url": "https://www.youtube.com/@holdchan", "n": 3})
    put("zz_hold_look", "channel.json", {"channel": {"id": cid, "url": "https://www.youtube.com/@holdchan"}})
    c_, o_ = run("show", "zz_hold")
    ok(lambda: "being made: zz_hold_look" in o_ and "Hold Tales drawn" not in o_,
       "the reaper's show of a finished drawn style names its drawn look being made - never the pick of a NEW '<name> drawn' request "
       "(a 2nd look per channel; the protocol's own re-study steps stay)")
    run("drawn", "zz_hold", "--look")
    c2_, o2_ = run("show", "zz_hold")
    ok(lambda: "chose its drawn look" in o2_ and "Hold Tales drawn" not in o2_,
       "...and says the member chose its drawn look (research/drawn.json \"look\")")
    ready_style("zz_ft", FOOT, theme=False, name="Film Tales")
    c3_, o3_ = run("drawn", "zz_ft", "--look")
    ok(lambda: c3_ != 0 and "look" not in (rj("zz_ft", "research/drawn.json") or {}),
       f"drawn --look on a style measured as FILMED footage: refused, nothing recorded ({o3_[-160:]!r})")
    ready_style("zz_nm", None, theme=False, name="Never Measured")
    c4_, o4_ = run("drawn", "zz_nm", "--look")
    ok(lambda: c4_ != 0 and not os.path.exists(os.path.join(U.DIR, "zz_nm", "research", "drawn.json")),
       f"drawn --look on a style never measured: refused and research/drawn.json NOT written - its measure still runs ({o4_[-160:]!r})")


# ============================================================================================ 10. Papa Tahibou TALL's defaults (2026-11-15 15:45)
LINKS = [None]


def can_link():
    """hard links on TMP's volume (NTFS: yes) - probed once: the copy links there, else it copies"""
    if LINKS[0] is None:
        a, b = os.path.join(TMP, "probe_a.bin"), os.path.join(TMP, "probe_b.bin")
        open(a, "wb").write(b"x")
        try:
            os.link(a, b)
            LINKS[0] = True
        except OSError:
            LINKS[0] = False
        for p in (a, b):
            with contextlib.suppress(OSError):
                os.remove(p)
    return LINKS[0]


def same(a, b):
    """a and b are ONE file on the disk (a hard link), not a copy"""
    try:
        return os.path.samefile(a, b)
    except OSError:
        return False


def tree(sid):
    """every file of user_styles/<sid>/ -> {relative path: its bytes}"""
    home, out = os.path.join(U.DIR, sid), {}
    for root_, _ds, fs in os.walk(home):
        for f in fs:
            p = os.path.join(root_, f)
            out[os.path.relpath(p, home).replace("\\", "/")] = open(p, "rb").read()
    return out


def fin_style(sid, name, chan, cid=None, wins=("v1_w1", "v1_w2", "v2_w1"), own=True, kind="long", dv=None):
    """a FINISHED drawn catalog style shaped like the reap ewc_reaper/user_styles/billion_dollar_stories: its fetched windows in refs/
    (+ the member's own video ref/ref.mp4), channel.json, the research a drawn look reads (CHANNEL_STYLE.md + channel_style.json naming
    the style, dev_1.jpg, palette.png, a window sheet + its cuts in research/v1/, the frames cache research/.frames/, drawn.json), the
    catalog's own research (SHOTLIST.md, BREAKDOWN.md, MATCH.md, devices.json, a whole-video sheet, study/) and its catalog build
    (theme.py, preview, poster, reel, demo_src/, hf/, cache/)"""
    home = os.path.join(U.DIR, sid)
    files = [f"refs/{w}.mp4" for w in wins] + (["ref/ref.mp4"] if own else [])
    req(sid, status="ready", stage="done", pct=100, detail="Your style is in the catalog", name=name, files=files,
        channel={"url": chan, "n": 3, "kind": kind, "picked": 2}, options={"rules": "", "effort": "full"},
        **({"sent_video": {"id": "AbCdEfGhIjK", "file": "ref/ref.mp4", "title": "The video the member sent", "duration": 4}} if own else {}))
    for f in files:
        os.makedirs(os.path.join(home, os.path.dirname(f)), exist_ok=True)
        shutil.copy(VID, os.path.join(home, f))
    picks = {}
    for w in wins:
        v_, k_ = w.split("_")
        picks.setdefault(v_, []).append({"file": f"refs/{w}.mp4", "w": k_, "a": 0.0, "b": 4.0, "dur": 4.0})
    put(sid, "channel.json", {"id": sid, "ref": chan, "kind": kind, "n": 3,
                              "channel": {"id": cid or "UC" + (sid + "_" * 22)[:22], "name": name, "url": chan},
                              "picks": [{"n": int(v_[1:]), "id": f"vid{v_}xxxxxxxx"[:11], "title": f"Video {v_}", "refs": rf}
                                        for v_, rf in picks.items()]})
    put(sid, "research/drawn.json", dict(dv or DRAWN))
    put(sid, "research/channel_style.json", {"id": sid, "videos": 2, "devices": [
        {"k": 1, "class": "style", "kind": "graphic", "label": "chart", "n_videos": 2, "occurrences": 3,
         "montage": os.path.join(home, "research", "dev_1.jpg")}]})
    open(os.path.join(home, "research", "CHANNEL_STYLE.md"), "w", encoding="utf-8").write(
        f"# {name} - channel style\nRead by `python -m studio.reapchannel analyze {sid}` from 12 frames.\n"
        f"- strip: `python -m studio.reapchannel seq {sid} v1_w1 dev1:1.0:2.0`\n")
    for rel, data in (("research/dev_1.jpg", b"\xff\xd8 a device montage"), ("research/palette.png", b"\x89PNG the palette"),
                      ("research/v1/w1_sheet_01.jpg", b"\xff\xd8 a window sheet"), ("research/v1/w1_cuts.txt", b"window w1 = 0:00-0:04\n1.0\n"),
                      ("research/.frames/v1_w1_0001.jpg", b"\xff\xd8 a frame"), ("research/.frames/v1_w1.thumbs", b"\x00" * 64),
                      ("research/.frames/emb.npz", b"PK the embeddings"), ("research/SHOTLIST.md", b"# SHOTLIST (the catalog's)\n"),
                      ("research/BREAKDOWN.md", b"# BREAKDOWN (the catalog's)\n"), ("research/MATCH.md", b"# MATCH\n"),
                      ("research/sheet_01.jpg", b"\xff\xd8 a whole-video sheet"), ("research/study/v1_w1/meta.json", b"{}"),
                      ("hf/index.html", b"<html></html>"), ("cache/map.png", b"\x89PNG a map")):
        p = os.path.join(home, *rel.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "wb").write(data)
    put(sid, "research/devices.json", {"devices": []})
    put(sid, "research/.frames/frames.json", {"frames": [{"f": os.path.join(home, "research", ".frames", "v1_w1_0001.jpg"), "v": 1}],
                                              "units": [], "text": []})
    put(sid, "research/.frames/v1_w1.pass.json", {"key": {"src": "vidv1xxxxxx|1|1", "every": 1.5}, "ts": [], "nframes": 1})
    build(sid)                                                          # theme.py (a catalog STYLE), preview, poster, reel, demo_src/


def no_download():
    """every way a copy could download: pick / fetch (studio.reapchannel), download_ref, studio.linkdl, the channel list - each a
    counted stand-in that refuses -> (the calls list, a function that puts the real ones back)"""
    from studio import nichefinder as NF, linkdl as LD
    calls, sv = [], (RC.pick, RC.fetch, RC._fetch, U.download_ref, LD.download, NF.fetch_channel)

    def stub(what):
        def f(*a, **k):
            calls.append(what)
            raise RuntimeError(f"{what}: a download while copying a finished style")
        return f
    RC.pick, RC.fetch, RC._fetch, U.download_ref, LD.download, NF.fetch_channel = (
        stub("reapchannel pick"), stub("reapchannel fetch"), stub("reapchannel _fetch"), stub("download_ref"), stub("linkdl"),
        stub("the channel list"))

    def back():
        RC.pick, RC.fetch, RC._fetch, U.download_ref, LD.download, NF.fetch_channel = sv
    return calls, back


def d1():
    print("10a. Papa Tahibou TALL's default 4: a FINISHED drawn style's drawn look COPIES its windows + research (nothing downloaded), switched like "
          "a request in progress; the finished style stays as it is")
    FS, NEW = "zz_fin", "coin_empire_drawn"
    fin_style(FS, "Coin Empire", "https://www.youtube.com/@coinempire")
    src, dst = os.path.join(U.DIR, FS), os.path.join(U.DIR, NEW)
    t0, fp0, n_model = tree(FS), U.fingerprint(FS), len(CALLS)
    calls, back = no_download()
    try:
        c_, o_ = run("drawn", FS)
    finally:
        back()
    r_ = rj(NEW) or {}
    ok(lambda: c_ == 0 and r_.get("name") == "Coin Empire drawn" and r_.get("format") == "stickman" and r_.get("stickman") == {"aspect": "16:9"}
       and R.is_stick(r_) and (r_.get("drawn_from") or {}).get("copied_from") == FS and r_.get("channel") == rj(FS)["channel"],
       f"drawn <a FINISHED style>: a NEW request 'Coin Empire drawn' ({NEW}), switched to the Stickman look (16:9) as `drawn` switches "
       f"a request in progress - drawn_from names the style it was copied from ({c_}, {o_[-200:]!r})")
    ok(lambda: calls == [] and len(CALLS) == n_model,
       f"...nothing downloaded: pick / fetch / download_ref / linkdl / the channel list never called ({calls}), no picture model (a control)")
    vids = ["refs/v1_w1.mp4", "refs/v1_w2.mp4", "refs/v2_w1.mp4", "ref/ref.mp4"]
    ok(lambda: r_["files"] == vids and all(open(os.path.join(dst, f), "rb").read() == t0[f] for f in vids)
       and all(same(os.path.join(src, f), os.path.join(dst, f)) == can_link() for f in vids) and r_.get("sent_video", {}).get("file") == "ref/ref.mp4",
       f"...its fetched windows (refs/) and the member's own video (ref/ref.mp4) are there - hard links on a volume that has them "
       f"(here: {can_link()}), request.json lists them")
    look_reads = ("channel.json", "research/channel_style.json", "research/CHANNEL_STYLE.md", "research/drawn.json", "research/dev_1.jpg",
                  "research/palette.png", "research/v1/w1_sheet_01.jpg", "research/v1/w1_cuts.txt", "research/.frames/frames.json",
                  "research/.frames/emb.npz", "research/.frames/v1_w1_0001.jpg", "research/.frames/v1_w1.thumbs",
                  "research/.frames/v1_w1.pass.json")
    ok(lambda: all(os.path.isfile(os.path.join(dst, *f.split("/"))) for f in look_reads),
       "...the research a drawn look reads: channel.json, the analysis (CHANNEL_STYLE.md, channel_style.json, dev_*.jpg, palette.png, "
       "the window sheets of research/v<N>/), its frames cache (research/.frames), drawn.json")
    in_place = ("channel.json", "research/channel_style.json", "research/CHANNEL_STYLE.md", "research/drawn.json", "research/dev_1.jpg",
                "research/palette.png", "research/v1/w1_cuts.txt", "research/.frames/frames.json", "research/.frames/emb.npz")
    ok(lambda: not any(same(os.path.join(src, f), os.path.join(dst, f)) for f in in_place)
       and all(same(os.path.join(src, f), os.path.join(dst, f)) == can_link()
               for f in ("research/.frames/v1_w1_0001.jpg", "research/.frames/v1_w1.thumbs", "research/v1/w1_sheet_01.jpg")),
       "...a file the studio rewrites in place (the JSON / .md, emb.npz, dev_*.jpg, palette.png, cuts.txt) is a COPY - a later write in "
       "the look never reaches the finished style; frames, thumbnails and window sheets (removed before analyze writes new ones) link")
    ok(lambda: not any(os.path.exists(os.path.join(dst, *f.split("/"))) for f in (
        "theme.py", "preview.mp4", "poster.jpg", "reel.mp4", "demo_src", "hf", "cache", "catalog_build", "research/SHOTLIST.md",
        "research/BREAKDOWN.md", "research/MATCH.md", "research/devices.json", "research/sheet_01.jpg", "research/study")),
       "...never its theme.py, preview, poster, reel, demo clips, hf/, cache/ - nor the catalog's own research (SHOTLIST / BREAKDOWN / "
       "MATCH / devices.json, the whole-video sheets, study/) (a control)")
    md_ = open(os.path.join(dst, "research", "CHANNEL_STYLE.md"), encoding="utf-8").read() if os.path.isfile(os.path.join(dst, "research", "CHANNEL_STYLE.md")) else ""
    ok(lambda: f"seq {NEW} v1_w1" in md_ and f"analyze {NEW}`" in md_ and f" {FS} " not in md_ and f"{FS}`" not in md_
       and rj(NEW, "channel.json")["id"] == NEW and rj(NEW, "research/channel_style.json")["id"] == NEW
       and rj(NEW, "research/channel_style.json")["devices"][0]["montage"] == os.path.join(dst, "research", "dev_1.jpg")
       and rj(NEW, "research/.frames/frames.json")["frames"][0]["f"] == os.path.join(dst, "research", ".frames", "v1_w1_0001.jpg")
       and rj(NEW, "channel.json")["channel"] == rj(FS, "channel.json")["channel"],
       "...its commands, paths and \"id\" name the new request (a strip run from its CHANNEL_STYLE.md never writes into the finished "
       "style); the channel stays the same channel")
    ok(lambda: RC.drawn_info(NEW)["verdict"] == "drawn" and not ({"kept", "look"} & set(rj(NEW, "research/drawn.json") or {})),
       "...drawn.json came along: measured drawn, no choice of the finished style carried over")
    ids = []
    with contextlib.suppress(Exception):
        ids = [e["id"] for e in U.entries()]
    ok(lambda: tree(FS) == t0 and U.fingerprint(FS) == fp0 and rj(FS)["status"] == "ready" and FS in ids and NEW not in ids,
       "the finished style stays as it is: every file byte for byte (request.json ready), the fingerprint `done` verified, still in the "
       "catalog (U.entries) - the look is not (a control)")
    ok(lambda: "STICKMAN LOOK REQUEST (16:9)" in o_ and f"stickclone features {NEW}" in o_ and R.DRAWN_TELL["stickman"] in o_
       and "stays as it is" in o_ and "nothing downloaded again" in o_ and '--name "Coin Empire drawn"' not in o_
       and 'dev_1 chart (2/2 videos, 3x) -> "bars" / "graph"' in o_,
       "...it says so: the new request's STICKMAN LOOK flow (step 1 done), the one line for the member, the channel's graphics - never "
       "a pick")
    _, o_s = run("show", NEW) if os.path.isfile(os.path.join(dst, "request.json")) else (1, "")
    ok(lambda: "STICKMAN LOOK REQUEST" in o_s and "THE CHANNEL'S GRAPHICS" in o_s and "PRECISION PROTOCOL - every" not in o_s,
       "show of the new look: the STICKMAN LOOK flow + the channel's graphics, no precision protocol")


def d2():
    print("10b. refused: a drawn look of the channel being made / ready (named), a built-in pack, the UNDO state, --to doc3d in 9:16, "
          "filmed without --to; no windows on disk (an upload): the pick, said so; no hard links on the volume: copies")
    listing = lambda: sorted(os.listdir(U.DIR))
    l0 = listing()
    c_, o_ = run("drawn", "zz_fin")
    ok(lambda: c_ != 0 and "being made: coin_empire_drawn" in o_ and "one drawn look per channel" in o_ and listing() == l0,
       f"drawn <the finished style> again while its look is being made: refused, the look named (one per channel) - nothing copied "
       f"({o_[-160:]!r})")
    rr = rj("coin_empire_drawn")
    if rr:                                                              # (the look 10a made, now finished)
        rr["status"] = "ready"
        json.dump(rr, open(os.path.join(U.DIR, "coin_empire_drawn", "request.json"), "w", encoding="utf-8"))
    fin_style("zz_fin_b", "Coin Empire Two", "https://www.youtube.com/@coinempire", cid="UC" + ("zz_fin" + "_" * 22)[:22])
    l1 = listing()
    c1_, o1_ = run("drawn", "zz_fin")
    c2_, o2_ = run("drawn", "zz_fin_b")
    ok(lambda: c1_ != 0 and c2_ != 0 and "its drawn look is ready: coin_empire_drawn" in o1_ and "coin_empire_drawn" in o2_
       and listing() == l1,
       "...once it is ready: refused, named - and a 2nd finished style of the same channel (its channel id) is refused too")
    c_, o_ = run("drawn", "archive_desk")
    ok(lambda: c_ != 0 and "built-in" in o_ and not os.path.exists(os.path.join(U.DIR, "archive_desk_drawn")) and listing() == l1,
       "a built-in style pack: refused, nothing copied")
    fin_style("zz_fin_u", "Undo Empire", "https://www.youtube.com/@undoempire")
    reopened("zz_fin_u", "https://youtu.be/SideVideo03")
    l2 = listing()
    c_, o_ = run("drawn", "zz_fin_u")
    ok(lambda: c_ != 0 and "put it back first: python -m app.reaper done zz_fin_u" in o_ and listing() == l2
       and rj("zz_fin_u").get("format") is None,
       "the UNDO state (download_ref reopened the finished style): refused - put it back first, nothing copied")
    fin_style("zz_fin_s", "Short Empire", "https://www.youtube.com/@shortempire", wins=("v1_full", "v2_full"), own=False, kind="short")
    l3 = listing()
    c_, o_ = run("drawn", "zz_fin_s", "--to", "doc3d")
    ok(lambda: c_ != 0 and "16:9 documentaries only" in o_ and listing() == l3,
       "--to doc3d of a 9:16 (Shorts) style: refused - 3D Doc Studio is 16:9 - nothing copied")
    link0 = os.link

    def no_link(*a, **k):
        raise OSError("no hard links on this volume")
    os.link = no_link
    try:
        c_, o_ = run("drawn", "zz_fin_s")
    finally:
        os.link = link0
    r_ = rj("short_empire_drawn") or {}
    fs_ = ["refs/v1_full.mp4", "refs/v2_full.mp4"]
    ok(lambda: c_ == 0 and r_.get("stickman") == {"aspect": "9:16"} and r_.get("files") == fs_
       and all(os.path.isfile(os.path.join(U.DIR, "short_empire_drawn", f)) and not same(os.path.join(U.DIR, "zz_fin_s", f),
                                                                                       os.path.join(U.DIR, "short_empire_drawn", f)) for f in fs_)
       and "0 hard link(s)" in o_,
       "a Shorts style (its videos taken whole: refs/v<N>_full.mp4) on a volume without hard links: a 9:16 look, every file copied")
    fin_style("zz_fin_3", "Cube Empire", "https://www.youtube.com/@cubeempire")
    t3 = tree("zz_fin_3")
    c_, o_ = run("drawn", "zz_fin_3", "--to", "doc3d")
    f3 = (rj("cube_empire_drawn") or {}).get("format")
    c2_, o2_ = run("drawn", "cube_empire_drawn", "--undo") if rj("cube_empire_drawn") else (1, "")
    ok(lambda: c_ == 0 and f3 == "doc3d" and "3D DOCUMENTARY LOOK REQUEST" in o_
       and c2_ == 0 and "discarded" in o2_ and "zz_fin_3" in o2_ and not os.path.exists(os.path.join(U.DIR, "cube_empire_drawn"))
       and tree("zz_fin_3") == t3,
       "--to doc3d (after a LOOK): a 3D Doc Studio look copied the same way; its --undo discards the copy (never a catalog request - "
       "the finished style stays in the catalog, byte for byte; the 2026-11-15 review of 9dba3d3: it was refused, so no copy could "
       "ever be redone)")
    fin_style("zz_fin_f", "Film Empire", "https://www.youtube.com/@filmempire", dv=FOOT)
    l4 = listing()
    c_, o_ = run("drawn", "zz_fin_f")
    ok(c_ != 0 and "measured as FILMED" in o_ and listing() == l4, "a finished style measured as filmed: refused without --to, as the "
                                                                  "switch - nothing copied")
    ready_style("zz_upl_d", DRAWN, files=False, name="Upload Empire")   # (an upload whose video is no longer on disk: no channel,
    l5 = listing()                                                      # no windows, no video - 11d: one with its video is copied)
    c_, o_ = run("drawn", "zz_upl_d")
    _, o_s = run("show", "zz_upl_d")
    ok(lambda: c_ != 0 and "an upload" in o_ and "python -m studio.reapchannel pick" in o_ and "drawn <new id>" in o_ and listing() == l5
       and "an upload" in o_s and '--name "Upload Empire drawn"' in o_s,
       "a finished style with neither windows nor its video on disk (an upload whose file is gone): the pick of a NEW request, and "
       "it says so - nothing copied (show too)")


def d3():
    print("10c. show / app.status's DRAWN STYLE / plan_gemini's [plan] line give `drawn <style>` (its windows copied), never the pick")
    fin_style("zz_fin_t", "Text Empire", "https://www.youtube.com/@textempire")
    job("zz_vid_ft", "zz_fin_t")
    mk = "python -m app.reaper drawn zz_fin_t (its fetched windows + research copied"
    pk = '--name "Text Empire drawn"'                                  # (the pick of a NEW request - the flows' own pick lines aside)
    _, o_ = run("show", "zz_fin_t")
    o_v = show_of("zz_vid_ft")
    st_ = {"id": "zz_fin_t", "name": "Text Empire", "user": True}
    nt = ""
    with contextlib.suppress(Exception):
        nt = pg().drawn_note(st_, "zz_vid_ft")
    ok(lambda: mk in o_ and pk not in o_ and o_.index(mk) < o_.index("PRECISION PROTOCOL"),
       "app.reaper show of a FINISHED drawn style with its windows on disk: `drawn <style>` (copied), never the pick")
    ok(lambda: "ask the member ONCE" in o_v and mk in o_v and pk not in o_v and mk in nt and pk not in nt,
       "a video in it: app.status's DRAWN STYLE block and plan_gemini's [plan] line give the same command, never the pick")
    run("drawn", "zz_fin_t", "--look")
    o_c = show_of("zz_vid_ft")
    nc = ""
    with contextlib.suppress(Exception):
        nc = pg().drawn_note(st_, "zz_vid_ft")
    ok(lambda: "THE MEMBER CHOSE ITS DRAWN LOOK" in o_c and mk in o_c and pk not in o_c + nc and mk in nc,
       "...the member chose its drawn look (--look): the block and the [plan] line say how it is made - the same command")
    run("drawn", "zz_fin_t")
    o_m = show_of("zz_vid_ft")
    ok(lambda: "being made: text_empire_drawn (running" in o_m and mk not in o_m and pk not in o_m,
       "...once it is made: the look named (being made) - neither the command nor a pick again")


def d4():
    print("10d. Papa Tahibou TALL's default 5: the Video Reaper page never promises a frame-exact copy to a drawn channel (7 languages + the page)")
    keys = ("idx.reap.perfect.sub", "idx.reap.an.reap_drawn")          # (2026-11-16, rebased onto V5: its Channel Analyzer hero replaced
    langs = {lg: json.load(open(os.path.join(ROOT, "app", "static", "i18n", f"{lg}.json"), encoding="utf-8"))   # the intro text, and
             for lg in ("en", "de", "es", "pt-BR", "fr", "nl", "ar")}                                            # its report says it)
    ok(lambda: all("Stickman Studio" in langs[lg][k] for lg in langs for k in keys) and all(len({langs[lg][k] for lg in langs}) == 7 for k in keys),
       "both page texts ('How to reap a style perfectly', the Channel report's line for a drawn channel) say a drawn channel is "
       "rebuilt as a drawn look in Stickman Studio - in all 7 languages, each its own translation")
    ok(lambda: all("idx.reap.found_channel_whose_edit" not in langs[lg] for lg in langs) and "idx.reap.an.hero" in langs["en"]
       and not re.search(r"frame[- ]exact|frame by frame", langs["en"]["idx.reap.an.hero"], re.I),
       "V5's Video Reaper tab: the Channel Analyzer hero replaced the old intro (gone in all 7 languages) and promises no frame-exact "
       "copy (a control)")
    keys = ("idx.reap.perfect.sub",)                                    # (the report's line is drawn by the page's script: no HTML text)
    en = langs["en"]
    promise = sorted(k for k, v in en.items() if re.search(r"frame[- ]exact", v, re.I) or (k.startswith("idx.reap.") and "frame by frame" in v))
    ok(lambda: promise and all("drawn" in en[k] and all("Stickman Studio" in langs[lg].get(k, "") for lg in langs) for k in promise),
       f"no text promises a frame-exact copy without the drawn note, in any language ({promise})")
    idx = open(os.path.join(ROOT, "app", "static", "index.html"), encoding="utf-8").read()
    page = {}
    for k in keys:
        m_ = re.search(r'data-i18n="' + re.escape(k) + r'">([^<]*)<', idx)
        page[k] = " ".join(m_.group(1).split()) if m_ else None
    ok(lambda: all(page[k] == en[k] for k in keys) and 'data-i18n="idx.reap.found_channel_whose_edit"' not in idx,
       "the page's own English text (index.html) of 'How to reap a style perfectly' = en.json's, no old intro text (a control)")


def d5():
    print("10e. Papa Tahibou TALL's default 1: a real CEO = a GENERIC figure + a name plate, never a likeness; the texts name `drawn <finished id>`")
    sk_vr = open(os.path.join(ROOT, ".claude", "skills", "video-reaper", "SKILL.md"), encoding="utf-8").read()
    sk_st = open(os.path.join(ROOT, ".claude", "skills", "stickman", "SKILL.md"), encoding="utf-8").read()
    sk_mv = open(os.path.join(ROOT, ".claude", "skills", "make-video", "SKILL.md"), encoding="utf-8").read()
    vr = next((x for x in sk_vr.splitlines() if x.startswith("- **Real people the channel draws**")), "")
    i_ = sk_st.find("Real people the channel caricatures")
    st = sk_st[i_:i_ + 500] if i_ >= 0 else ""
    ok(lambda: all(x in vr for x in ("GENERIC figure", "name plate", "who it is", "face", "trademark hair")) and "with their name plate" not in vr,
       "the video-reaper skill: a GENERIC figure may carry a name plate (who it is) - never the person's face or trademark hair / "
       "glasses (the old line read as 'no name plate')")
    ok(lambda: all(x in st for x in ("GENERIC figure", "name plate", "who it is", "face", "trademark hair")),
       "the stickman skill: the same")
    ok(lambda: all(x in R.STICK_FLOW for x in ("GENERIC figure", "name plate", "trademark hair")), "STICK_FLOW (app.reaper show / drawn): the same")
    rd = R.__doc__ or ""
    ok(lambda: "drawn <finished id>" in rd and "hard link" in rd and "drawn <finished id>" in sk_vr and "COPIES" in sk_vr and "hard link" in sk_vr
       and "refuses a finished style" not in sk_vr and "drawn <finished id>" in sk_st and "drawn <style>` makes it" in sk_mv,
       "the texts: app.reaper's docstring, the video-reaper / stickman / make-video skills name `drawn <finished id>` (its windows "
       "copied) - never 'drawn refuses a finished style'")


# ============================================================================================ 11. the 2026-11-15 review of 9dba3d3
def listing():
    return sorted(os.listdir(U.DIR))


def no_link(*a, **k):
    raise OSError("no hard links on this volume")


def e1():
    print("11a. a window rewritten in a copied look never reaches the finished style (doc3dclone windows --from wrote through the "
          "hard link)")
    from studio import doc3dclone as D3
    other = os.path.join(TMP, "other_local.mp4")                       # an unrelated video on this PC (DOC3D_FLOW step 1's --from)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "smptebars=s=320x180:r=12:d=2", "-c:v", "libx264", "-preset",
                    "ultrafast", "-pix_fmt", "yuv420p", other], check=True)
    FS, LK = "zz_win", "window_empire_drawn"
    fin_style(FS, "Window Empire", "https://www.youtube.com/@windowempire")
    c_, o_ = run("drawn", FS, "--to", "doc3d")
    a, b = os.path.join(U.DIR, FS, "refs", "v1_w1.mp4"), os.path.join(U.DIR, LK, "refs", "v1_w1.mp4")
    b0, t0, linked = open(a, "rb").read(), tree(FS), same(a, b)
    ok(lambda: c_ == 0 and (rj(LK) or {}).get("format") == "doc3d" and linked == can_link(),
       f"drawn <finished> --to doc3d: its refs/v1_w1.mp4 is a hard link of the finished style's (here: {can_link()}) (a control)")
    c2_, o2_ = out_of(D3.windows, LK, other)
    ok(lambda: c2_ == 0 and open(a, "rb").read() == b0 and tree(FS) == t0 and os.path.isfile(b) and not same(a, b)
       and open(b, "rb").read() != b0,
       "doc3dclone windows <the copied look> --from <a video on this PC>: the look's refs/v1_w1.mp4 is a NEW file - the finished "
       "style's window stays byte for byte (ffmpeg -y wrote straight onto the hard link: the finished style's reference was replaced)")
    ok(lambda: not [f for f in os.listdir(os.path.join(U.DIR, LK, "refs")) if not re.fullmatch(r"v\d+_w\d+\.mp4", f)]
       and [os.path.basename(x) for x in D3.refs(LK)][:1] == ["v1_w1.mp4"],
       "...no temp file left in refs/, and the look reads its windows as before (a control)")


def e2():
    print("11b. a copied look can be redone: --undo discards the copy (the finished style stays), then the copy again with --to / "
          "--aspect; every refusal on the way names it")
    FS, LK = "zz_redo", "redo_empire_drawn"
    fin_style(FS, "Redo Empire", "https://www.youtube.com/@redoempire")
    t0 = tree(FS)
    c0, _ = run("drawn", FS)                                           # (the agent picked stickman ...)
    ok(lambda: c0 == 0 and (rj(LK) or {}).get("format") == "stickman", "drawn <finished>: its Stickman look copied (a control)")
    if os.path.isdir(os.path.join(U.DIR, LK, "research")):              # (... and the look's own work began: its notes)
        open(os.path.join(U.DIR, LK, "research", "STICK_NOTES.md"), "w", encoding="utf-8").write("# the look's own notes\n")
    c1, o1 = run("drawn", LK, "--to", "doc3d")                         # (... then a LOOK at the sheets says 3D)
    c2, o2 = run("drawn", FS, "--to", "doc3d")
    c3, o3 = run("drawn", LK, "--keep")
    _, o4 = run("show", LK)
    way = f"python -m app.reaper drawn {LK} --undo"
    ok(lambda: c1 != 0 and way in o1 and f"python -m app.reaper drawn {FS} --to doc3d" in o1 and c2 != 0 and way in o2
       and c3 != 0 and way in o3 and way in o4 and f"python -m app.reaper drawn {FS} --to" in o4 and (rj(LK) or {}).get("format") == "stickman",
       "the copy is the wrong look: `drawn <look> --to doc3d`, `drawn <finished> --to doc3d`, `drawn <look> --keep` are refused and "
       "each - and the look's show - names the way out: `drawn <look> --undo`, then `drawn <finished> --to doc3d` (none did)")
    lock = os.path.join(U.DIR, LK, ".fetch.lock")
    json.dump({"pid": os.getpid(), "what": "analyze", "started": time.time()}, open(lock, "w"))
    cl, ol = run("drawn", LK, "--undo")
    with contextlib.suppress(OSError):
        os.remove(lock)
    ok(lambda: cl != 0 and "analyze" in ol and os.path.isfile(os.path.join(U.DIR, LK, "request.json")),
       "...--undo while a run works on the look (its .fetch.lock alive): refused, nothing changed - wait for it")
    c5, o5 = run("drawn", LK, "--undo")
    ok(lambda: c5 == 0 and "discarded" in o5 and FS in o5 and not os.path.exists(os.path.join(U.DIR, LK)) and tree(FS) == t0
       and rj(FS)["status"] == "ready" and not [x for x in listing() if x.startswith(".")],
       "drawn <copied look> --undo: the copy is discarded - its folder (the hard links, the copies, the look's own notes) - while it "
       "is not finished; the finished style stays byte for byte (its hard-linked windows too), ready (it was refused: 'nothing to undo')")
    c6, o6 = run("drawn", FS, "--to", "doc3d")
    ok(lambda: c6 == 0 and (rj(LK) or {}).get("format") == "doc3d" and "3D DOCUMENTARY LOOK REQUEST" in o6
       and not os.path.exists(os.path.join(U.DIR, LK + "_2")) and tree(FS) == t0,
       "...then drawn <finished> --to doc3d copies it again: a 3D Doc look under the same id, no stale stickman look or '<slug>_2'")
    rr = rj(LK)
    if rr:
        rr["status"] = "ready"
        json.dump(rr, open(os.path.join(U.DIR, LK, "request.json"), "w", encoding="utf-8"))
    c7, o7 = run("drawn", LK, "--undo")
    ok(lambda: c7 != 0 and os.path.isfile(os.path.join(U.DIR, LK, "request.json")) and "finished" in o7,
       "a FINISHED copied look: --undo refused, it stays (a control)")


def e3():
    print("11c. two `drawn <finished>` at once make ONE look; a folder another run made under the same name is never touched")
    FS, LK = "zz_race", "race_empire_drawn"
    fin_style(FS, "Race Empire", "https://www.youtube.com/@raceempire")
    l0, inner, started = listing(), [], []
    real_copy, had_wait, wait0 = R._copy_in, hasattr(R, "COPY_WAIT_S"), getattr(R, "COPY_WAIT_S", None)

    def racing(src, dst, link, *a, **k):                               # a 2nd `drawn <finished>` starts while the 1st copies
        if not started:                                                # (once: the 2nd run's own copy goes straight through)
            started.append(1)
            inner.append(run("drawn", FS))
        return real_copy(src, dst, link, *a, **k)
    R._copy_in, R.COPY_WAIT_S = racing, 0.5
    try:
        c_, o_ = run("drawn", FS)
    finally:
        R._copy_in = real_copy
        if had_wait:
            R.COPY_WAIT_S = wait0
        else:
            del R.COPY_WAIT_S
    made = sorted(set(listing()) - set(l0))
    ci, oi = inner[0] if inner else (0, "")
    ok(lambda: c_ == 0 and made == [LK] and ci != 0 and "being copied" in oi and (rj(LK) or {}).get("format") == "stickman",
       f"a 2nd `drawn <finished>` while the 1st copies: ONE look ({made}) - the 2nd waits for the 1st's lock and is refused, nothing "
       "copied (the one-look check ran long before the 1st wrote its request.json: two looks, or on one slug the loser's cleanup "
       f"deleted the winner's folder) ({oi[-120:]!r})")
    ok(lambda: not [x for x in listing() if x.startswith(".")], "...the lock is gone once the copy is done (a control)")
    FS2 = "zz_race2"
    fin_style(FS2, "Slug Empire", "https://www.youtube.com/@slugempire")
    t2 = tree(FS2)
    other = os.path.join(U.DIR, "slug_empire_drawn")                   # another run made this folder after the copy's slug
    os.makedirs(other)
    open(os.path.join(other, "mine.txt"), "w").write("another run's file")
    real_slug, n_ = U.slug, []

    def slug_(name):
        n_.append(name)
        return "slug_empire_drawn" if len(n_) == 1 else real_slug(name)

    def fail_late(src, dst, link, *a, **k):                            # the disk fills up near the end of the copy
        if dst.replace("\\", "/").endswith("research/drawn.json"):
            raise OSError(28, "No space left on device")
        return real_copy(src, dst, link, *a, **k)
    U.slug, R._copy_in = slug_, fail_late
    try:
        c2_, o2_ = run("drawn", FS2)
    finally:
        U.slug, R._copy_in = real_slug, real_copy
    ok(lambda: c2_ != 0 and "nothing made" in o2_ and os.path.isdir(other) and sorted(os.listdir(other)) == ["mine.txt"]
       and not os.path.exists(os.path.join(U.DIR, "slug_empire_drawn_2")) and tree(FS2) == t2,
       "a folder another run made under the same name (after the slug, before the copy): never written into, and the failed copy "
       "removes only the folder it made itself - never the other run's (its cleanup did)")


def e4():
    print("11d. a FINISHED upload / one-link style (no windows: its video whole) is copied too - nothing downloaded, the pick only as "
          "an option")
    from studio import stickclone as SC
    sample = dict(DRAWN, by="sample", frames=24)
    ready_style("zz_one", sample, files=True, name="One Link Empire", url="https://youtu.be/AbCdEfGhIjK",
                source={"title": "How a Paper Empire Fell", "site": "youtube"})
    for rel, data in (("research/drawn_sheet.jpg", b"\xff\xd8 the sample's sheet"), ("research/.drawn/d_01.jpg", b"\xff\xd8 a frame")):
        p = os.path.join(U.DIR, "zz_one", *rel.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "wb").write(data)
    ready_style("zz_upl2", sample, files=True, name="Upload Empire Two")
    t0, t1 = tree("zz_one"), tree("zz_upl2")
    calls, back = no_download()
    try:
        c_, o_ = run("drawn", "zz_one")
        c2_, o2_ = run("drawn", "zz_upl2")
    finally:
        back()
    LK, LK2 = "one_link_empire_drawn", "upload_empire_two_drawn"
    r_, r2_ = rj(LK) or {}, rj(LK2) or {}
    a, b = os.path.join(U.DIR, "zz_one", "ref", "ref.mp4"), os.path.join(U.DIR, LK, "ref", "ref.mp4")
    ok(lambda: c_ == 0 and r_.get("format") == "stickman" and r_.get("files") == ["ref/ref.mp4"] and os.path.isfile(b)
       and same(a, b) == can_link() and (r_.get("drawn_from") or {}).get("copied_from") == "zz_one" and r_.get("url") == rj("zz_one")["url"]
       and os.path.isfile(os.path.join(U.DIR, LK, "research", "drawn.json")) and os.path.isfile(os.path.join(U.DIR, LK, "research", "drawn_sheet.jpg"))
       and calls == [] and tree("zz_one") == t0,
       "a FINISHED one-link style: its drawn look is COPIED - its video (ref/ref.mp4, a hard link where the disk allows) + drawn.json "
       "and the sample's sheet - nothing downloaded, the style byte for byte (it gave the pick, which downloaded the same video's "
       "windows again)")
    ok(lambda: [os.path.normcase(x) for x in SC.refs(LK)] == [os.path.normcase(b)] and "STICKMAN LOOK REQUEST" in o_ and "ref/ref.mp4" in o_,
       "...the look reads that video (stickclone.refs: ref/ when refs/ is empty) and says so")
    ok(lambda: c2_ == 0 and r2_.get("files") == ["ref/ref.mp4"] and os.path.isfile(os.path.join(U.DIR, LK2, "ref", "ref.mp4"))
       and tree("zz_upl2") == t1,
       "...and an upload: its video is the look's reference - no extra question to the member for the channel's link")
    ready_style("zz_one3", sample, files=True, name="Third Empire", url="https://youtu.be/ZzZzZzZzZzZ")
    job("zz_vid_one3", "zz_one3")
    _, o3_ = run("show", "zz_one3")
    o3v = show_of("zz_vid_one3")
    mk = "python -m app.reaper drawn zz_one3 (its video ref/ref.mp4"
    ok(lambda: mk in o3_ and mk in o3v and "no fetched windows on disk to copy" not in o3_ + o3v
       and o3_.index(mk) < o3_.find("studio.reapchannel pick https://youtu.be/ZzZzZzZzZzZ") and "only when the member wants" in o3_,
       "show and the DRAWN STYLE block of such a style: `drawn <style>` (its video copied) - the pick of a new request only as an "
       "option after it (more of the channel's videos), never 'no windows to copy'")


def e5():
    print("11e. no hard links: the member's own video is never copied when the look reads windows; the copy never leaves less than "
          "6 GB free")

    def fat(sid, name):
        fin_style(sid, name, f"https://www.youtube.com/@{sid}")
        for w in ("v1_w1", "v1_w2", "v2_w1"):
            open(os.path.join(U.DIR, sid, "refs", f"{w}.mp4"), "wb").write(os.urandom(400_000))
        open(os.path.join(U.DIR, sid, "ref", "ref.mp4"), "wb").write(os.urandom(900_000))
    fat("zz_fat", "Fat Empire")
    fat("zz_fat2", "Fat Empire Two")
    t0, t2, MIN = tree("zz_fat"), tree("zz_fat2"), RC.MIN_FREE_GB * 2 ** 30
    link0, had_free, free0 = os.link, hasattr(R, "_free_bytes"), getattr(R, "_free_bytes", None)
    l0 = listing()
    try:
        os.link, R._free_bytes = no_link, (lambda p: MIN + 1_000_000)  # 1 MB over the 6 GB: less than its 3 windows (1.2 MB)
        cB, oB = run("drawn", "zz_fat")
        lB = listing()
        R._free_bytes = lambda p: MIN + 50_000_000                     # 50 MB over
        cA, oA = run("drawn", "zz_fat")
        os.link, R._free_bytes = link0, (lambda p: MIN + 1_000_000)    # hard links: the same 1 MB is plenty
        cC, oC = run("drawn", "zz_fat2")
    finally:
        os.link = link0
        if had_free:
            R._free_bytes = free0
        else:
            del R._free_bytes
    ok(lambda: cB != 0 and lB == l0 and "6 GB" in oB and "nothing made" in oB and tree("zz_fat") == t0,
       f"no hard links and less room than the copies need over 6 GB: refused, nothing made - the disk is never filled (fetch stops "
       f"under 6 GB free, the copy had no check) ({oB[-160:]!r})")
    LK, LK2 = "fat_empire_drawn", "fat_empire_two_drawn"
    r_ = rj(LK) or {}
    wins = ["refs/v1_w1.mp4", "refs/v1_w2.mp4", "refs/v2_w1.mp4"]
    ok(lambda: cA == 0 and r_.get("files") == wins and "sent_video" not in r_ and not os.path.exists(os.path.join(U.DIR, LK, "ref"))
       and all(os.path.isfile(os.path.join(U.DIR, LK, f)) and not same(os.path.join(U.DIR, "zz_fat", f), os.path.join(U.DIR, LK, f)) for f in wins)
       and "ref/ref.mp4" in oA and "stays in zz_fat" in oA and tree("zz_fat") == t0,
       "...with room: its windows copied, the member's own video NOT (the look reads its windows - stickclone / doc3dclone refs/ "
       "first: a copy of it only filled the disk), and it says so")
    r2_ = rj(LK2) or {}
    ok(lambda: cC == 0 and r2_.get("files") == wins + ["ref/ref.mp4"] and same(os.path.join(U.DIR, "zz_fat2", "ref", "ref.mp4"),
                                                                          os.path.join(U.DIR, LK2, "ref", "ref.mp4")) == can_link()
       and tree("zz_fat2") == t2,
       "with hard links the copy needs almost nothing: the same 1 MB over 6 GB is enough, the member's video comes along as a link "
       "(a control)")


# ============================================================================================ 12. the review's TEXT findings, on V5
OWN = {"en": "draws its own pictures", "de": "seine Bilder selbst zeichnet", "es": "dibuja sus propias imágenes",   # a channel that
       "fr": "dessine ses propres images", "nl": "zijn eigen beelden tekent", "pt-BR": "desenha as próprias imagens",   # draws its own
       "ar": "ترسم صورها بنفسها"}                                                                                      # pictures


def page_langs():
    return {lg: json.load(open(os.path.join(ROOT, "app", "static", "i18n", f"{lg}.json"), encoding="utf-8")) for lg in OWN}


def f1():
    print("12a. drawn --look and the UNDO refusal give the one command that makes the drawn look: `drawn <id>` only with its windows "
          "or its video on disk, else the pick of a NEW request")
    ready_style("zz_lk_gone", DRAWN, theme=False, name="Look Gone")     # (an upload whose video is no longer on disk)
    ready_style("zz_lk_up", DRAWN, theme=False, files=True, name="Look Upload")
    fin_style("zz_lk_win", "Look Windows", "https://www.youtube.com/@lookwindows")
    c1_, o1_ = run("drawn", "zz_lk_gone", "--look")
    c2_, o2_ = run("drawn", "zz_lk_up", "--look")
    c3_, o3_ = run("drawn", "zz_lk_win", "--look")
    ok(lambda: c1_ == 0 and "python -m studio.reapchannel pick" in o1_ and '--name "Look Gone drawn"' in o1_
       and "python -m app.reaper drawn zz_lk_gone:" not in o1_ and "the windows it has" not in o1_,
       f"drawn --look on a finished style with neither windows nor its video on disk: the confirmation gives the pick of a NEW "
       f"request - never `drawn <id>`, which refuses there ({o1_[-160:]!r})")
    ok(lambda: c2_ == 0 and "python -m app.reaper drawn zz_lk_up (its video ref/ref.mp4" in o2_ and "the windows it has" not in o2_,
       "...an upload with its video on disk: `drawn <id>` (its video copied) - never 'the windows it has'")
    ok(lambda: c3_ == 0 and "python -m app.reaper drawn zz_lk_win" in o3_, "...a style with its windows on disk: `drawn <id>` (a control)")
    ready_style("zz_lk_ug", DRAWN, theme=False, name="Undo Gone")
    reopened("zz_lk_ug", "https://youtu.be/SideVideo12")
    fin_style("zz_lk_uw", "Undo Windows", "https://www.youtube.com/@undowindows")
    reopened("zz_lk_uw", "https://youtu.be/SideVideo14")
    c4_, o4_ = run("drawn", "zz_lk_ug")
    c5_, o5_ = run("drawn", "zz_lk_uw")
    ok(lambda: c4_ != 0 and "put it back first: python -m app.reaper done zz_lk_ug" in o4_ and "python -m studio.reapchannel pick" in o4_
       and "drawn zz_lk_ug makes its drawn look" not in o4_,
       f"the UNDO refusal of `drawn <finished>` with neither windows nor its video: done first, then the pick of a NEW request - "
       f"never 'drawn <id> makes its drawn look from what it has' ({o4_[-160:]!r})")
    ok(lambda: c5_ != 0 and "put it back first: python -m app.reaper done zz_lk_uw" in o5_ and "python -m app.reaper drawn zz_lk_uw" in o5_,
       "...one whose windows are on disk: done first, then `drawn <id>` (a control)")


def f2():
    print("12b. show of a finished style download_ref reopened (UNDO) never says it stays '(ready, in the catalog)'")
    ready_style("zz_lk_ur", DRAWN, theme=False, files=True, name="Undo Ready")
    reopened("zz_lk_ur", "https://youtu.be/SideVideo13")
    _, o_ = run("show", "zz_lk_ur")
    _, o2_ = run("show", "zz_lk_up")
    ok(lambda: "puts it back in the catalog first (UNDO" in o_ and "(ready, in the catalog)" not in o_,
       "show of a finished drawn style in the UNDO state (status waiting, out of the catalog): done puts it back first - never 'It "
       "stays as it is (ready, in the catalog)'")
    ok(lambda: "It stays as it is (ready, in the catalog)" in o2_, "...a finished style in the catalog: '(ready, in the catalog)' (a control)")


def f3():
    print("12c. the reaper's own lines never use the video maker's 'this video waits for it (never a 2nd pick ...)'")
    fin_style("zz_lk_busy", "Busy Empire", "https://www.youtube.com/@busyempire")
    c0, _ = run("drawn", "zz_lk_busy")
    l0 = listing()
    c1_, o1_ = run("drawn", "zz_lk_busy")
    _, o2_ = run("show", "zz_lk_busy")
    job("zz_vid_busy", "zz_lk_busy")
    o3_ = show_of("zz_vid_busy")
    ok(lambda: c0 == 0 and c1_ != 0 and "being made: busy_empire_drawn" in o1_ and "one drawn look per channel" in o1_
       and "nothing copied" in o1_ and "this video" not in o1_ and "2nd pick" not in o1_ and listing() == l0,
       f"drawn <finished> again while its look is being made: refused in its own words - the look named, one drawn look per channel, "
       f"nothing copied - never 'this video waits for it (never a 2nd pick ...)' (no video, no pick here) ({o1_[-200:]!r})")
    ok(lambda: "being made: busy_empire_drawn" in o2_ and "this video waits" not in o2_ and "never a 2nd pick" not in o2_,
       "...the reaper's show of that finished style: the same - its look named, no 'this video waits for it'")
    ok(lambda: "being made: busy_empire_drawn" in o3_ and "this video waits for it" in o3_,
       "...app.status show of a video in that style keeps the video maker's line (a control)")


def f4():
    print("12d. a one-link style: app.status's DRAWN STYLE block and plan_gemini's [plan] line give its own link")
    link = "https://www.youtube.com/watch?v=AAAAAAAAAAA"
    ready_style("zz_lk_one", dict(DRAWN, by="sample", frames=24), theme=False, name="One Link Gone", url=link)
    job("zz_vid_lk_one", "zz_lk_one")
    _, o_ = run("show", "zz_lk_one")
    o_v = show_of("zz_vid_lk_one")
    nt = ""
    with contextlib.suppress(Exception):
        nt = pg().drawn_note({"id": "zz_lk_one", "name": "One Link Gone", "user": True}, "zz_vid_lk_one")
    pk = f'pick {link} --n 3 --name "One Link Gone drawn"'
    ok(lambda: pk in o_ and pk in o_v and pk in nt and "<its channel link>" not in o_ + o_v + nt,
       "a finished one-link style (no channel, its video gone): show, app.status's DRAWN STYLE block and plan_gemini's [plan] line all "
       "give the pick from its own link - never '<its channel link>' (2798b62's drawn_make never takes the placeholder: a control)")


def f5():
    print("12e. the Video Reaper form's effort picker: Full effort's exact match says a drawn channel's look is rebuilt (7 languages)")
    langs, k = page_langs(), "effpick.reap.full_sub"
    ok(lambda: all("Stickman Studio" in langs[lg][k] and OWN[lg] in langs[lg][k] for lg in langs) and len({langs[lg][k] for lg in langs}) == 7,
       "effpick.reap.full_sub (Full effort: 'compared until each graphic matches') says a channel that draws its own pictures is rebuilt "
       "as its drawn look in Stickman Studio - in all 7 languages, each its own translation")
    idx = open(os.path.join(ROOT, "app", "static", "index.html"), encoding="utf-8").read()
    ok(lambda: "close instead of exact" in langs["en"]["effpick.reap.fast_sub"] and '<div class="effbox" data-k="reaper" data-kind="reap">' in idx,
       "...Faster keeps its words (an animation close instead of exact, next to Full's note); the reap box is on the Video Reaper form "
       "(a control)")


def f6():
    print("12f. 'How to reap a style perfectly': only a channel that draws its own pictures is rebuilt as a drawn look (7 languages)")
    langs, k = page_langs(), "idx.reap.perfect.sub"
    ok(lambda: all(OWN[lg] in langs[lg][k] and "Stickman Studio" in langs[lg][k] for lg in langs),
       "perfect.sub: a channel that draws its own pictures is rebuilt as a drawn look in Stickman Studio - one that comments on "
       "cartoons or anime keeps its catalog style (drawn --keep --commentary; the 2026-11-15 What's new says so) - in all 7 languages")


def f7():
    print("12g. What's new: one Fix entry for the drawn copy, in the Fix block (the V5 entry stays on top), plain words")
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    ids = [e.get("id") for e in wn]
    e_ = next((e for e in wn if e.get("id") == "2026-11-16-reaper-drawn-copy"), None)
    i = ids.index(e_["id"]) if e_ else -1
    feats = [j for j, x in enumerate(wn[:max(i, 0)]) if not str(x.get("title", "")).startswith(("Fix:", "Fixes:"))]
    tx = json.dumps(e_ or {}, ensure_ascii=False)
    v5 = ids.index("2026-11-16-v5") if "2026-11-16-v5" in ids else -1    # (2026-11-17: a newer MAJOR release - Smart finder's
    v5top = v5 >= 0 and all(not str(x.get("title", "")).startswith(("Fix:", "Fixes:", "V5.1")) for x in wn[:v5])   # unlock - may
    ok(lambda: e_["title"].startswith("Fix:") and e_["items"] and e_["try"] and v5top and feats                    # sit above V5)
       and all(str(x["title"]).startswith(("Fix:", "Fixes:")) for x in wn[max(feats) + 1:i]) and len(set(ids)) == len(ids)
       and not any(x in tx for x in (".py", "studio.", "/api/", "app.reaper", "python -m")) and "Stickman Studio" in tx and "6 GB" in tx,
       "What's new: ONE Fix entry for the drawn copy in the Fix block (newer Fix entries may sit above it; the V5 entry on top - only "
       "a newer major release above it), plain words - no file or command names")


# ============================================================================================ 13. the 2026-11-16 review of fd9c5e9
def set_status(sid, st):
    rr = rj(sid)
    if rr:
        rr["status"] = st
        json.dump(rr, open(os.path.join(U.DIR, sid, "request.json"), "w", encoding="utf-8"))


def before(o, a, b):
    """a and b are both in o, a first"""
    return a in o and b in o and o.index(a) < o.index(b)


def g1():
    print("13a. drawn <style> --look while a drawn look of its channel is being made / ready: the line names that look - never "
          "`drawn <id>`, the copy `drawn` then refuses")
    FS, LK = "zz_rv_made", "made_empire_drawn"
    fin_style(FS, "Made Empire", "https://www.youtube.com/@madeempire")
    c0, _ = run("drawn", FS)                                           # (its look made by `drawn <style>` directly: no --look recorded)
    job("zz_vid_rv_made", FS)
    o_v = show_of("zz_vid_rv_made")
    ok(lambda: c0 == 0 and (rj(LK) or {}).get("status") == "running" and "ask the member ONCE" in o_v and f"being made: {LK}" in o_v
       and f"python -m app.reaper drawn {FS} --look" in o_v,
       "the state: its look being made, a video in the style asks the member once and gives `drawn <style> --look` for their "
       "'drawn look' (a control)")
    mk = f"python -m app.reaper drawn {FS} ("                          # (the copy command drawn_make names)
    c1_, o1_ = run("drawn", FS, "--look")
    c2_, o2_ = run("drawn", FS)
    ok(lambda: c1_ == 0 and isinstance((rj(FS, "research/drawn.json") or {}).get("look"), dict) and f"being made: {LK} (running" in o1_
       and "one drawn look per channel" in o1_ and mk not in o1_ and c2_ != 0 and f"being made: {LK}" in o2_,
       f"drawn <style> --look while its look is being made: recorded, and its line names that look (one per channel) - never `drawn "
       f"<style>`, which then refuses ({o1_[-200:]!r})")
    set_status(LK, "ready")
    c3_, o3_ = run("drawn", FS, "--look")
    ok(lambda: c3_ == 0 and f"its drawn look is ready: {LK}" in o3_ and mk not in o3_,
       f"...once that look is ready: its line names the ready look - never the copy command ({o3_[-160:]!r})")


def g2():
    print("13b. drawn <finished> refused while its look is ready: 'a video in this style is built in it' only once the member chose "
          "its drawn look - before that a video in it asks them once")
    FS, LK = "zz_rv_rdy", "ready_empire_drawn"
    fin_style(FS, "Ready Empire", "https://www.youtube.com/@readyempire")
    c0, _ = run("drawn", FS)
    set_status(LK, "ready")
    job("zz_vid_rv_rdy", FS)
    o_v = show_of("zz_vid_rv_rdy")
    c1_, o1_ = run("drawn", FS)
    ok(lambda: c0 == 0 and c1_ != 0 and f"its drawn look is ready: {LK}" in o1_ and "is built in it" not in o1_
       and "asks the member once" in o1_ and "ask the member ONCE" in o_v and RC.drawn_style(FS)[0] == "ask",
       f"its look ready, the member's choice not recorded: the refusal says a video in this style asks the member once (app.status "
       f"show of one asks) - never that it is built in it ({o1_[-200:]!r})")
    run("drawn", FS, "--look")
    c2_, o2_ = run("drawn", FS)
    ok(lambda: c2_ != 0 and f"its drawn look is ready: {LK}" in o2_ and "is built in it" in o2_ and RC.drawn_style(FS)[0] == "chosen",
       "...once the member chose it (--look): a video in this style is built in it (a control)")


def g3():
    print("13c. a look COPIED from a finished style that download_ref then reopened: its show, --undo and refusals never say the "
          "finished style is in the catalog - done comes before its copy again")
    FS, LK = "zz_rv_cu", "copy_undo_empire_drawn"
    fin_style(FS, "Copy Undo Empire", "https://www.youtube.com/@copyundoempire")
    c0, _ = run("drawn", FS)
    _, s0 = run("show", LK)
    reopened(FS, "https://youtu.be/SideVideo21")
    _, s1 = run("show", LK)
    cp0, cp1 = (([x for x in s.splitlines() if x.startswith("COPIED from")] or [""])[0] for s in (s0, s1))
    done_ = f"python -m app.reaper done {FS}"
    said = lambda o: any(x in o for x in ("(ready, in the catalog", "stays as it is, in the catalog", "stays in the catalog"))
    ok(lambda: c0 == 0 and "stays as it is, in the catalog" in cp0 and done_ not in cp0,
       "show of the copy while its finished style is in the catalog: 'it stays as it is, in the catalog' (a control)")
    ok(lambda: cp1 and not said(cp1) and before(cp1, done_, f"python -m app.reaper drawn {FS} --to"),
       f"...once download_ref reopened the finished style (out of the catalog): its COPIED line never says it is in the catalog, and "
       f"puts `done <finished>` before `drawn <finished> --to` (refused until then) ({cp1[-200:]!r})")
    c2_, o2_ = run("drawn", LK, "--to", "doc3d")
    c3_, o3_ = run("drawn", LK, "--keep")
    ok(lambda: c2_ != 0 and not said(o2_) and before(o2_, done_, f"python -m app.reaper drawn {FS} --to doc3d")
       and c3_ != 0 and not said(o3_) and before(o3_, done_, f"python -m app.reaper drawn {FS} --keep"),
       "...`drawn <copy> --to doc3d` and `--keep` (refused): the same - done first, then `drawn <finished> --to doc3d` / `--keep`")
    set_status(LK, "ready")
    c4_, o4_ = run("drawn", LK, "--undo")
    set_status(LK, "running")
    c5_, o5_ = run("drawn", LK, "--undo")
    ok(lambda: c4_ != 0 and not said(o4_) and done_ in o4_ and c5_ == 0 and "discarded" in o5_ and not os.path.exists(os.path.join(U.DIR, LK))
       and not said(o5_) and before(o5_, done_, f"python -m app.reaper drawn {FS} [--to"),
       f"...--undo of a finished copy (refused) and of the copy (discarded): never '(ready, in the catalog)' - done first, then `drawn "
       f"<finished>` ({o5_[-200:]!r})")
    c6_, _ = run("done", FS)
    ok(lambda: c6_ == 0 and rj(FS)["status"] == "ready", "...done puts the finished style back as it was (a control)")


def dl_with(fn, sid, link):
    """user_styles.download_ref(sid, link) with studio.linkdl.download = fn (no network): its UNDO record, as on a member's PC"""
    from studio import linkdl as LD
    dl0 = LD.download
    LD.download = fn
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return U.download_ref(sid, link)
    finally:
        LD.download = dl0


def g4():
    print("13d. a one-link style download_ref reopened: its own video waits in ref/ref_before_download.mp4 - the drawn look's command "
          "copies it once done puts it back, never the pick; a side video is never its own")
    sample = dict(DRAWN, by="sample", frames=24)
    FS, ref = "zz_rv_ou", lambda sid, f="ref.mp4": os.path.join(U.DIR, sid, "ref", f)
    ready_style(FS, sample, files=True, name="Own Undo", url="https://youtu.be/OwnVideo001", source={"title": "Own", "site": "youtube"})

    def fails(url, out, progress=None, **k):                           # (the side link's download fails: no network here)
        raise RuntimeError("no network in the selftest")
    got = dl_with(fails, FS, "https://youtu.be/SideVideo31")
    u_ = (rj(FS) or {}).get("undo") or {}
    ok(lambda: got is False and rj(FS)["status"] == "error" and u_.get("ref") == U.UNDO_REF and u_.get("had_ref") is True
       and not os.path.exists(ref(FS)) and os.path.isfile(ref(FS, U.UNDO_REF)),
       "the state: download_ref over a FINISHED one-link style - its own video moved to ref/ref_before_download.mp4, the side "
       "download failed, nothing on ref/ref.mp4 (a control)")
    job("zz_vid_rv_ou", FS)
    mk = f"python -m app.reaper drawn {FS} (its video ref/ref.mp4"
    _, o_s = run("show", FS)
    c_, o_d = run("drawn", FS)
    o_v = show_of("zz_vid_rv_ou")
    gone = "no fetched windows or video on disk"
    ok(lambda: RC.drawn_own(FS) == ["ref/ref.mp4"] and "puts it back in the catalog first (UNDO" in o_s and mk in o_s and gone not in o_s
       and c_ != 0 and f"put it back first: python -m app.reaper done {FS}" in o_d and mk in o_d and gone not in o_d
       and mk in o_v and gone not in o_v,
       f"its own video waiting in ref/ref_before_download.mp4 counts (drawn_own: ref/ref.mp4, where done puts it): show, the UNDO "
       f"refusal of `drawn` and app.status's DRAWN STYLE block give `drawn <style>` (its video copied) - never 'no video on disk' and "
       f"a pick that downloads the channel again ({o_s[o_s.find('DRAWN CHANNEL'):][:160]!r})")
    c2_, _ = run("done", FS)
    c3_, o3_ = run("drawn", FS)
    LK = "own_undo_drawn"
    ok(lambda: c2_ == 0 and os.path.isfile(ref(FS)) and c3_ == 0 and (rj(LK) or {}).get("files") == ["ref/ref.mp4"]
       and open(os.path.join(U.DIR, LK, "ref", "ref.mp4"), "rb").read() == open(VID, "rb").read(),
       "...done puts it back, then that command copies the style's own video (a control)")
    FS2 = "zz_rv_ou2"
    ready_style(FS2, sample, files=True, name="Side Undo", url="https://youtu.be/OwnVideo002")
    os.remove(ref(FS2))                                                # (its own video deleted since: "free up disk space")

    def side(url, out, progress=None, **k):                            # (a side video downloaded over it: a stand-in, no network)
        shutil.copy(VID, out)
        return {"title": "a side video", "duration": 4, "uploader": "Someone", "url": url, "site": "Youtube", "mb": 1}
    got2 = dl_with(side, FS2, "https://youtu.be/SideVideo32")
    u2 = (rj(FS2) or {}).get("undo") or {}
    _, o2s = run("show", FS2)
    c4_, o2d = run("drawn", FS2)
    ok(lambda: got2 is True and u2.get("had_ref") is False and os.path.isfile(ref(FS2)) and RC.drawn_own(FS2) == []
       and f"drawn {FS2} (its video" not in o2s + o2d and gone in o2s and gone in o2d and c4_ != 0,
       "a style that had no ref/ref.mp4 when download_ref ran (had_ref False): the side video now on ref/ref.mp4 is never its own "
       "(done removes it) - no video to copy, said so")


def g5():
    print("13e. a style reaped from a TikTok / Instagram video: its drawn look never offers `reapchannel pick <that link>` - the member "
          "is asked for the channel's YouTube link")
    sample = dict(DRAWN, by="sample", frames=24)
    tt, ig, yt = ("https://www.tiktok.com/@drawnchan/video/7300000000000000001", "https://www.instagram.com/reel/AbCdEfGhIjK/",
                  "https://youtu.be/TubeVideo01")
    ready_style("zz_rv_tt", sample, files=True, name="Tok Empire", url=tt, source={"title": "A drawn TikTok", "site": "tiktok"})
    ready_style("zz_rv_ig", sample, files=True, name="Gram Empire", url=ig, source={"title": "A drawn reel", "site": "instagram"})
    os.remove(os.path.join(U.DIR, "zz_rv_ig", "ref", "ref.mp4"))       # (its video no longer on disk)
    ready_style("zz_rv_yt", sample, files=True, name="Tube Empire", url=yt)
    os.remove(os.path.join(U.DIR, "zz_rv_yt", "ref", "ref.mp4"))
    job("zz_vid_rv_tt", "zz_rv_tt")
    job("zz_vid_rv_ig", "zz_rv_ig")
    out = {}
    for sid, vid, refused in (("zz_rv_tt", "zz_vid_rv_tt", False), ("zz_rv_ig", "zz_vid_rv_ig", True)):
        nt = ""
        with contextlib.suppress(Exception):
            nt = pg().drawn_note({"id": sid, "name": sid, "user": True}, vid)
        out[sid] = run("show", sid)[1] + show_of(vid) + nt + (run("drawn", sid)[1] if refused else "")   # (with its video `drawn`
    ask = "channel's YouTube link"                                     # copies it) - show's own PRECISION PROTOCOL says "a YouTube link"
    ok(lambda: "python -m app.reaper drawn zz_rv_tt (its video ref/ref.mp4" in out["zz_rv_tt"] and "pick https://www.tiktok.com" not in
       out["zz_rv_tt"] and out["zz_rv_tt"].count(ask) >= 3,
       "a TikTok style with its video: `drawn <style>` (its video copied); more of the channel's videos: ask the member for the "
       "channel's YouTube link (show, `drawn`, app.status, plan_gemini) - never `reapchannel pick <the TikTok link>`, which refuses it")
    ok(lambda: "pick https://www.instagram.com" not in out["zz_rv_ig"] and out["zz_rv_ig"].count(ask) >= 4
       and "pick <its channel link>" in out["zz_rv_ig"],
       "an Instagram style whose video is gone: show, `drawn`, app.status's DRAWN STYLE block and plan_gemini's [plan] line ask for "
       "the channel's YouTube link - never a pick of the Instagram link")
    ok(lambda: f"pick {yt} --n 3" in RC.drawn_make("zz_rv_yt") and ask not in RC.drawn_make("zz_rv_yt"),
       "a YouTube one-link style whose video is gone: the pick from its own link, as before (a control)")


def g6():
    print("13f. What's new: the branch's one Fix entry says it in plain words")
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    tx = " ".join(next((e for e in wn if e.get("id") == "2026-11-16-reaper-drawn-copy"), {}).get("items") or [])
    ok(lambda: "one drawn look per channel" in tx and "TikTok or Instagram" in tx and "channel's YouTube link" in tx
       and [e.get("id") for e in wn].count("2026-11-16-reaper-drawn-copy") == 1
       and not [e for e in wn if str(e.get("id", "")).startswith("2026-11-16-reaper")      # (2026-11-16: the Reaper phase 2 landing's
                and e.get("id") not in ("2026-11-16-reaper-drawn-copy", "2026-11-16-reaper-preview-honest")],   # preview fix is no 2nd drawn entry)
       "What's new: the same ONE Fix entry (no 2nd) says Claude makes one drawn look per channel, and asks for the channel's YouTube "
       "link for a style made from a TikTok or Instagram video")


SECTIONS = [s1, s2, s3, s4, s5, s5b, s6, s7, r1, r2, r3, r4, r5, c1, c2, c3, c4, c5, c6, c7, c8, d1, d2, d3, d4, d5, e1, e2, e3, e4, e5,
            f1, f2, f3, f4, f5, f6, f7, g1, g2, g3, g4, g5, g6]
try:
    for fn in SECTIONS:
        try:
            fn()
        except SystemExit:
            raise
        except Exception as e:                                          # noqa: BLE001 - a crash outside a check (the old code)
            import traceback
            traceback.print_exc()
            N[0] += 1
            FAILED.append(f"{fn.__name__} crashed: {type(e).__name__}: {e}")
            print(f"  FAIL {fn.__name__} crashed: {type(e).__name__}: {str(e)[:120]}", flush=True)
            if not ALL:
                raise SystemExit(f"FAILED: {fn.__name__} crashed: {type(e).__name__}: {e}")
finally:
    RC._siglip_probs = REAL_PROBS
    os.chdir(ROOT)
    shutil.rmtree(TMP, ignore_errors=True)

if FAILED:
    print(f"FAILED: {len(FAILED)} of {N[0]}")
    sys.exit(1)
print(f"ALL OK ({N[0]} checks)")
