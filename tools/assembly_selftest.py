"""Checks for the assembly line (studio/assembly.py) and its pieces - no network, no render, no agents:
sources.json merges (studio.srcjson, fetch._save), the per-part review folders (review.SUB), the parts' cuts, the redo watch.
    python tools/assembly_selftest.py"""
import os, sys, json, tempfile, threading, types
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import srcjson as SJ, fetch as F, review as RV

ok = bad = 0


def check(name, cond):
    global ok, bad
    ok, bad = (ok + 1, bad) if cond else (ok, bad + 1)
    print(("  ok   " if cond else "  FAIL ") + name)


tmp = tempfile.mkdtemp(prefix="asm_test_")
os.chdir(tmp)
slug = "asm"
proj = os.path.join("projects", slug); os.makedirs(os.path.join(proj, "media"))
shots = [{"id": i, "start": i * 5.0, "kind": "video", "queries": [f"q{i}"]} for i in range(1, 31)]
json.dump({"subject": "Test", "shots": shots}, open(os.path.join(proj, "plan.json"), "w"))
json.dump({"duration": 150.0, "audio": "x.mp3", "words": [{"w": "w", "s": i * 1.0, "e": i * 1.0 + .5} for i in range(150)]},
          open(os.path.join(proj, "words.json"), "w"))
sp = os.path.join(proj, "sources.json")

print("srcjson")
json.dump({"1": {"a": 1}}, open(sp, "w"))
SJ.merge(sp, {"2": {"b": 2}})
SJ.merge(sp, {"3": {"c": 3}}, order=["3", "2", "1"])
d = SJ.read(sp)
check("two merges keep every shot", d == {"1": {"a": 1}, "2": {"b": 2}, "3": {"c": 3}})
check("plan order kept", list(d) == ["3", "2", "1"])
SJ.merge(sp, {}, drop=["3"])
check("drop removes a key", "3" not in SJ.read(sp))


def w(n):
    for j in range(25):
        SJ.merge(sp, {f"t{n}_{j}": {"n": n}})
ts = [threading.Thread(target=w, args=(n,)) for n in range(6)]
[t.start() for t in ts]; [t.join() for t in ts]
d = SJ.read(sp)
check("6 writers x 25 merges at once: no shot lost", all(f"t{n}_{j}" in d for n in range(6) for j in range(25)))
check("no lock file left", not os.path.exists(sp + ".lock"))
_rep = os.replace


def _refuse(a, b):                                                  # Windows refusing the swap (another program has the file open)
    if os.path.abspath(b) == os.path.abspath(sp):
        raise PermissionError(13, "in use (test)")
    return _rep(a, b)
os.replace = _refuse
try:
    r_drop = SJ.merge(sp, {"k1": {"x": 1}}, tries=2)
    gone = not os.path.exists(SJ.tmp_path(sp))
    r_keep = SJ.merge(sp, {"k2": {"x": 2}}, tries=2, keep=True)
    kept = SJ.read(SJ.tmp_path(sp))
finally:
    os.replace = _rep
check("a refused swap: None, and its temp file goes (another writer, keep=False)", r_drop is None and gone)
check("keep=True (the fetch): the refused merge stays in tmp_path with every shot - nothing lost (fetch_lanes R6, 2026-11-07)",
      r_keep is None and kept.get("k2") == {"x": 2} and kept.get("t0_0") == {"n": 0} and "k1" not in SJ.read(sp))
SJ.merge(sp, {})                                                    # the next merge of this process writes the same temp and swaps it in
check("the next merge swaps that temp in: no temp left", not os.path.exists(SJ.tmp_path(sp)))
pid_live, pid_dead = os.getppid(), 999999
check("_stray_live: another running process's temp is left alone, a dead one's / our own is taken back",
      F._stray_live(f"{sp}.{pid_live}.m.tmp", sp) and not F._stray_live(f"{sp}.{pid_dead}.m.tmp", sp)
      and not F._stray_live(f"{sp}.{os.getpid()}.m.tmp", sp) and not F._stray_live(f"{sp}.{pid_dead}.tmp", sp))

print("fetch._save merges")
json.dump({"1": {"old": 1}, "5": {"keep": 5}}, open(sp, "w"))
cx = types.SimpleNamespace(reg={"1": {"old": 1}, "5": {"keep": 5}}, dirty=set(), plan={"shots": shots}, reg_path=sp)
SJ.merge(sp, {"5": {"filled": True}, "99": {"new": True}})          # another program (a part's fill) writes meanwhile
F._put(cx, "1", {"fetched": 1})
check("_save -> True", F._save(cx) is True)
d = SJ.read(sp)
check("the fetch's own shot written", d["1"] == {"fetched": 1})
check("the other program's change kept (not overwritten by the fetch's old copy)", d["5"] == {"filled": True} and d["99"] == {"new": True})
check("memory follows the disk for shots the fetch did not change", cx.reg["5"] == {"filled": True} and cx.reg["99"] == {"new": True})
check("dirty cleared", not cx.dirty)
F._put(cx, "2", {"x": 2})
SJ.merge(sp, {"2": {"other": 1}})
F._save(cx)
check("a shot the fetch changed wins over the disk", SJ.read(sp)["2"] == {"x": 2})

print("quick fixes")
check("_short_q: a 7-word search -> its first 4 words", F._short_q("Great Molasses wave debris path newsreel footage") == "Great Molasses wave debris")
check("_short_q: a short search stays", F._short_q("Boston 1919 flood") is None)
ents = [{"id": "a", "title": "harbor drone footage", "duration": 200, "url": "https://www.youtube.com/watch?v=a"},
        {"id": "b", "title": "harbor drone footage", "duration": 200, "url": "https://www.youtube.com/shorts/b"}]
c = F.yt_candidates("harbor", 5, entries=ents)
check("a Short's hit is dropped before any download", [e["id"] for e in c] == ["a"])

print("review parts")
RV.SUB = "p2"
check("_rv -> review/p2", RV._rv(proj).replace(os.sep, "/").endswith("projects/asm/review/p2"))
pr = RV._prompt(slug, {"subject": "Test"}, "b1", [1, 2], ["s.jpg"])
check("agent writes its result into review/p2", "projects/asm/review/p2/b1.result.json" in pr)
cp = RV._cards_prompt(slug, [{"id": 1, "start": 0, "end": 5, "said": "x", "must_show": "", "overlays": []}])
check("card agent: review/p2 + no command to run", "review/p2/cards.result.json" in cp and "studio.review cards" not in cp)
RV.SUB = ""
pr = RV._prompt(slug, {"subject": "Test"}, "b1", [1, 2], ["s.jpg"])
check("no part: review/ as before", "projects/asm/review/b1.result.json" in pr)
cp = RV._cards_prompt(slug, [{"id": 1, "start": 0, "end": 5, "said": "x", "must_show": "", "overlays": []}])
check("no part: the card prompt still says to run cards", "python -m studio.review cards asm" in cp)

print("redo watch")
json.dump({"7": {"id": "old7"}, "8": {"id": "old8"}}, open(sp, "w"))
before = RV.redo_before(slug, [7, 8])
check("nothing done yet", RV.redo_done(slug, before) == [])
SJ.merge(sp, {"8": {"id": "old8", "file": "media/shot_8_own.mp4"}})
check("a file-only change (its own copy) is not the end of a redo shot", RV.redo_done(slug, before) == [])
SJ.merge(sp, {"7": {"id": "new7"}})
check("shot 7 done", RV.redo_done(slug, before) == [7])
SJ.merge(sp, {"8": {"id": "old8", "file": "media/shot_8_own.mp4", "redo_at": 123.0}})
check("a redo shot where nothing new came is done once the fetch stamps it", sorted(RV.redo_done(slug, before)) == [7, 8])
SJ.merge(sp, {"8": {"id": "old8", "kept": "now"}})
check("a kept shot counts as done", sorted(RV.redo_done(slug, before)) == [7, 8])

print("hard misses of one part")
json.dump({}, open(sp, "w"))
SJ.merge(sp, {"3": {"kind": "card", "platform": "none"}, "20": {"kind": "card", "platform": "none"}})
check("only the part's no-footage shots", RV.hard_misses(slug, only={1, 2, 3, 4}) == [3])
check("all of them without a part", sorted(RV.hard_misses(slug)) == [3, 20])

print("parts")
from studio import assembly as A
L = A.Line(slug, parts=3)
check("3 parts, cuts from 0 to the end", len(L.cuts) == 4 and L.cuts[0] == 0.0 and abs(L.cuts[-1] - 150.4) < 1e-6)
allids = [i for k in range(1, 4) for i in L.ids(k)]
check("every shot in exactly one part", sorted(allids) == [s["id"] for s in shots])
check("parts in time order", L.ids(1)[0] == 1 and L.ids(3)[-1] == 30)
check("the same cuts as studio.slice", L.cuts[1:-1] == [shots[int(round(i * 10))]["start"] for i in (1, 2)])
plan = json.load(open(os.path.join(proj, "plan.json")))
plan["shots"].append({"id": 31, "start": 12.5, "kind": "video", "queries": []})   # a fill cut shot 3 in two
json.dump(plan, open(os.path.join(proj, "plan.json"), "w"))
check("a shot fill added lands in its part by time", 31 in L.ids(1))
json.dump({str(i): {"kind": "video", "file": "x"} for i in L.ids(1)}, open(sp, "w"))
check("part 1 fetched, part 2 not", L.fetched(1) and not L.fetched(2))

print("test 5 fixes")
from studio import plan_gemini as PG
check("a brand is a named subject", PG.named_subject("Mercury Marine") and PG.named_subject("Nordhavn 41"))
check("a topic is not", not PG.named_subject("sleep habits") and not PG.named_subject("the topic") and not PG.named_subject(""))
lst = [{"kind": "video", "queries": ["Damen SeaXplorer 77 ice"]}, {"kind": "image", "queries": ["Arksen 85 explorer"]},
       {"kind": "video", "queries": ["ocean waves at night"]}, {"kind": "card"}]
check("a top list of named boats counts as named lines", abs(PG.named_lines(lst) - 2 / 3) < 1e-9)
check("generic searches do not", PG.named_lines([{"kind": "video", "queries": ["sleep tips bedroom"]}]) == 0)
check("fill skips a reviewer's upload", bool(RV._PRESENTER_T.search("How BAD is The Mercury 600 Actually?"))
      and bool(RV._PRESENTER_T.search("REVIEW: Everything Wrong With A Mercury")))
check("...but not a plain footage title", not RV._PRESENTER_T.search("Mercury Verado V12 600hp running on a 45 ft boat 4K"))
check("the assembly line's fetches make no contact sheets", A._ENV.get("YTA_FETCH_NO_SHEETS") == "1")

print("test 6 fixes")
from studio import footcheck as FC
check("script entries from the script's words", PG.script_entries("Number two. The Arctic P. A tug. Number one. Octopus.")
      == [(2, "Arctic P"), (1, "Octopus")])
check("the list's noun from the script", FC.noun_of("thirteen yachts ... this yacht ... a ship") == "yacht")
mk = lambda t, d=300, ch="c", u="https://www.youtube.com/watch?v=x": {"title": t, "duration": d, "channel": ch, "url": u}
check("a one-word name needs the list's kind in the title", not FC.names_it("Turmoil - official music video", ["turmoil"], "yacht")
      and FC.names_it("Mega Yacht Turmoil HD", ["turmoil"], "yacht"))
check("a two-word name too (Polar Bound the racehorse)", not FC.names_it("POLAR BOUND barbe cup 2014", ["polar", "bound"], "yacht"))
check("a model number is enough", FC.names_it("Tour of Nordhavn 52 Dirona", ["dirona", "nordhavn"], "yacht", True))
check("searched with the noun unless a model number", FC.query_of("Legend", "yacht") == "Legend yacht"
      and FC.query_of("Arksen 85", "yacht") == "Arksen 85")
g = FC.judge("Octopus", [mk(f"Octopus superyacht tour {i}", ch=f"c{i}") for i in range(5)], "yacht")
check("5 films from 5 channels = GOOD", g["verdict"] == "GOOD" and g["films"] == 5)
t = FC.judge("Turmoil", [mk("Mega Yacht Turmoil HD"), mk("Turmoil yacht Guernsey", ch="d"), mk("Turmoil yacht", d=40),
                         mk("Turmoil yacht", u="https://www.youtube.com/shorts/y"), mk("REVIEW: Turmoil yacht")], "yacht")
check("2 films (a 40 s clip, a Short, a review left out) = THIN", t["verdict"] == "THIN" and t["films"] == 2 and t["talk"] == 1)
check("4 films of ONE channel is not GOOD", FC.judge("Northabout", [mk(f"Northabout yacht ep {i}") for i in range(4)], "yacht")["verdict"] == "THIN")
check("nothing = DESERT", FC.judge("Northabout", [], "yacht")["verdict"] == "DESERT")
check("reviewers reject ad banners", "travel agency" in RV.HARD and "ad / promo banner" in RV.RULES)
check("an 'ad banner' problem counts as hard", bool(RV._SEVERE_RE.search("travel ad banner burnt in")))
reg = {"1": {"id": "V1", "file": "a"}, "2": {"id": "V1", "file": "b"}, "3": {"reused_from": 1, "id": "V1", "file": "a"}, "4": {"file": "c"}}
check("a shot's source video (a reused clip: its original's)", RV._video_of(reg, 3) == "V1" and RV._video_of(reg, 4) == "c")

print("fill caps one source video")
proj_f = os.path.join("projects", "fillcap"); os.makedirs(os.path.join(proj_f, "media"), exist_ok=True)
fs = [{"id": i, "start": i * 4.0, "kind": "video", "queries": ["tour octopus"]} for i in range(1, 21)]
json.dump({"subject": "Octopus", "shots": fs}, open(os.path.join(proj_f, "plan.json"), "w"))
json.dump({"duration": 84.0, "words": []}, open(os.path.join(proj_f, "words.json"), "w"))
freg = {}
for i in range(1, 9):                                               # 8 clips of the SAME tour (V1, different windows) + 2 of V2
    open(os.path.join(proj_f, "media", f"s{i}.mp4"), "w").close()
    freg[str(i)] = {"kind": "video", "id": "V1" if i <= 8 else "V2", "title": "Octopus tour", "file": f"media/s{i}.mp4"}
for i in (9, 10):
    open(os.path.join(proj_f, "media", f"s{i}.mp4"), "w").close()
    freg[str(i)] = {"kind": "video", "id": "V2", "title": "Octopus at sea", "file": f"media/s{i}.mp4"}
json.dump(freg, open(os.path.join(proj_f, "sources.json"), "w"))
RV.SUB = ""
_len = RV.subprocess.run
RV.subprocess.run = lambda *a, **k: types.SimpleNamespace(stdout="30")   # every clip 30 s long (no ffprobe here)
try:
    RV.fill("fillcap", list(range(11, 21)))
finally:
    RV.subprocess.run = _len
after = SJ.read(os.path.join(proj_f, "sources.json"))
from collections import Counter
cnt = Counter(RV._video_of(after, s) for s in after if after[s].get("file"))
check("no source video on screen more than SRC_CAP times after a fill (V1 already had 8: none added)",
      cnt["V1"] == 8 and cnt["V2"] <= RV.SRC_CAP)
check("the other video still fills up to the cap", cnt["V2"] == RV.SRC_CAP)

print("test 7 follow-ups")
from studio import gate as GT
check("a hype explainer's title is a video essay", bool(GT.title_reason("Japan's New Flexible Solar Sheet Could Replace Solar Panels Forever", "solar film"))
      and bool(GT.title_reason("Flexible Solar Film - What's the Catch?", "solar film")))
check("...a plain footage title is not", GT.title_reason("Sekisui Chemical perovskite film installation", "solar film") is None)
check("reviewers reject another video's sponsor segment", "sponsor segment" in RV.RULES and "QR code" in RV.HARD
      and bool(RV._SEVERE_RE.search("a sponsor read with a QR code")))
import cv2, numpy as np, subprocess as _sp
qd = tempfile.mkdtemp(prefix="qr_")
ok_q, code = cv2.QRCodeEncoder.create().encode("https://example.com/sponsor"), None
img = np.full((720, 1280, 3), 90, np.uint8)
q = cv2.resize(code if code is not None else ok_q, (300, 300), interpolation=cv2.INTER_NEAREST)
img[200:500, 100:400] = cv2.cvtColor(q, cv2.COLOR_GRAY2BGR) if q.ndim == 2 else q
cv2.imwrite(os.path.join(qd, "qr.png"), img); cv2.imwrite(os.path.join(qd, "plain.png"), np.full((720, 1280, 3), 90, np.uint8))
for n in ("qr", "plain"):
    _sp.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", os.path.join(qd, n + ".png"), "-t", "4", "-pix_fmt", "yuv420p",
             os.path.join(qd, n + ".mp4")], check=True)
check("a clip showing a QR code (a sponsor read) is refused", F.has_qr(os.path.join(qd, "qr.mp4")))
check("...a clip without one is not", not F.has_qr(os.path.join(qd, "plain.mp4")))
check("assembly: renders wait for disk space AND for the fetch", A.RENDER_FREE_GB >= 5 and "self.fetch is not None" in open(A.__file__, encoding="utf-8").read())

print("agent requests are asked again (test 9: part 13's AGENTS line was missed - 75 min idle)")
import io, contextlib as _cl
L.headless = False
pd = tempfile.mkdtemp(prefix="ask_")
fs = [os.path.join(pd, f"b{i}.prompt.md") for i in (1, 2)]
for f in fs:
    open(f, "w").write("x")
def _ask():
    buf = io.StringIO()
    with _cl.redirect_stdout(buf):
        r = L.agents_done(2, "review", fs)
    return r, [x for x in buf.getvalue().splitlines() if "AGENTS review p2" in x]
r, out = _ask()
check("first ask: one AGENTS line naming both files", not r and len(out) == 1 and "b1.prompt.md" in out[0] and "b2.prompt.md" in out[0])
check("... and it names the review agent: subagent_type review-batch (2026-11-15: Sonnet without CLAUDE.md)",
      bool(out) and "AGENTS review p2 (subagent_type review-batch): " in out[0])
r, out = _ask()
check("asked again at once: nothing printed (no spam)", not r and not out)
open(fs[0][:-len(".prompt.md")] + ".result.json", "w").write("[]")
L.asked[(2, "review")][1] -= A.REASK_S + 1
r, out = _ask()
check("after REASK_S: printed AGAIN, STILL WAITING, only the file without a result",
      not r and len(out) == 1 and "STILL WAITING" in out[0] and "b2.prompt.md" in out[0] and "b1.prompt.md" not in out[0])
op = json.load(open(os.path.join(L.dir, "agents_open.json")))
check("agents_open.json lists the open request", len(op) == 1 and op[0]["part"] == 2 and len(op[0]["files"]) == 1)
open(fs[1][:-len(".prompt.md")] + ".result.json", "w").write("[]")
r, out = _ask()
check("both answered: done, nothing open", r and not out and json.load(open(os.path.join(L.dir, "agents_open.json"))) == [])
check("cards use the same re-ask (no one-shot print left)", "self.asked.add" not in open(A.__file__, encoding="utf-8").read())

print("sound designers start when the last part is FINAL (test 9: after the join)")
src = open(A.__file__, encoding="utf-8").read()
check("the loop starts sound_brief itself when every part is final", "target=self.sound_brief" in src and "SOUND READY" not in src)
sdir = os.path.join(proj, "sound"); os.makedirs(sdir, exist_ok=True)
import studio.sounddesign as SDM
_real, _root = SDM.sfx_on, SDM.ROOT
SDM.ROOT = tmp                                               # (the sound module's paths: this test's folder, never the real projects)
SDM.sfx_on = lambda s: True
json.dump({"ranges": [[0, 50], [50, 100], [100, 150]]}, open(os.path.join(sdir, "ranges.json"), "w"))
for i in (1, 2, 3):
    open(os.path.join(sdir, f"brief.r{i}.md"), "w").write("x")
os.utime(os.path.join(sdir, "ranges.json"), (os.path.getmtime(os.path.join(proj, "plan.json")) + 5,) * 2)
L.sound = None
L.sound_brief()                                              # (a brief of this plan already there: not run again)
check("3 range designers found from ranges.json", L.sound and L.sound["ranges"] == 3 and len(L.sound["files"]) == 3)
buf = io.StringIO()
with _cl.redirect_stdout(buf):
    L.sound_watch()
check("their AGENTS sound line is printed (2026-11-28: it names the project agent sound-designer)",
      "AGENTS sound (subagent_type sound-designer):" in buf.getvalue() and "brief.r3.md" in buf.getvalue())
check("... and a cards line names the card agent: subagent_type card-picker (2026-11-28: Sonnet without CLAUDE.md)",
      A._AGENT_HOW.get("cards") == " (subagent_type card-picker)" and A._AGENT_HOW.get("sound") == " (subagent_type sound-designer)")
SDM.sfx_on = lambda s: False
L.sound = None
L.sound_brief()
check("Without sound effects: no designers", L.sound is None)
SDM.sfx_on, SDM.ROOT = _real, _root

print("archive films: the storyboard moment that matches the line (test 9: right film, wrong minute)")
from studio import moments as MO
from PIL import Image
sheet = Image.new("RGB", (5 * 160, 5 * 90), (90, 90, 90))
for n in range(25):
    r_, c_ = divmod(n, 5)
    if n == 17:
        sheet.paste((250, 20, 20), (c_ * 160, r_ * 90, (c_ + 1) * 160, (r_ + 1) * 90))   # the one red tile = "the moment"
bb = io.BytesIO(); sheet.save(bb, "JPEG"); bb = bb.getvalue()
info = {"id": "vidA", "formats": [{"format_id": "sb0", "rows": 5, "columns": 5, "fps": 0.1, "width": 160, "height": 90,
                                  "fragments": [{"url": f"u{i}", "duration": 250.0} for i in range(4)]}]}
tl = MO.tiles(info, 1000.0, get=lambda u: bb)
check("tiles: 4 mosaics x 25 = 100 tiles, 10 s apart", len(tl) == 100 and abs(tl[1][0] - 10.0) < 1e-6 and abs(tl[30][0] - 300.0) < 1e-6)
red = lambda ims, t: [0.9 if im.getpixel((80, 45))[0] > 200 else 0.001 for im in ims]
b = MO.best_starts(info, ["x"], 6.0, 1000.0, [], get=lambda u: bb, score=red)
check("the matching tiles' moments come first (170 s = tile 17 of mosaic 1)", b and abs(b[0] - (170 - 2.0)) < 0.2)
check("picks are different scenes (>= SEP shot lengths apart)", all(abs(x - y) >= MO.SEP * 6 for i, x in enumerate(b) for y in b[i + 1:]))
check("a taken window is skipped", all(not (x < 172 and x + 6 > 166) for x in MO.best_starts(info, ["x"], 6.0, 1000.0, [(165, 172)],
                                                                                              get=lambda u: bb, score=red)))
check("nothing matches: [] (the old evenly spaced starts)", MO.best_starts(info, ["x"], 6.0, 1000.0, [], get=lambda u: bb,
                                                                          score=lambda ims, t: [0.0] * len(ims)) == [])
check("a short video: [] (no storyboard read)", MO.best_starts({"id": "s"}, ["x"], 6.0, 100.0, [], get=lambda u: 1 / 0) == [])
check("no storyboard formats: []", MO.best_starts({"id": "n", "formats": []}, ["x"], 6.0, 900.0, [], score=red) == [])
check("a failing read never stops the fetch", MO.best_starts({"id": "e", "formats": info["formats"]}, ["x"], 6.0, 900.0, [],
                                                             get=lambda u: 1 / 0, score=red) == [])
check("scan gives the best tile score (a film whose top is under SKIP_SCORE is skipped)",
      MO.scan(info, ["x"], 6.0, 1000.0, [], get=lambda u: bb, score=red)[1] == 0.9
      and MO.scan(info, ["x"], 6.0, 1000.0, [], get=lambda u: bb, score=lambda ims, t: [0.001] * len(ims))[1] < MO.SKIP_SCORE)
src_f = open(F.__file__, encoding="utf-8").read()
check("fetch skips a film whose storyboard shows nothing of the line (no download)", "MO.SKIP_SCORE" in src_f and "no download" in src_f)
check("an archive video never falls back to the modern stock library (test 10: 'profit-skyrocket' on Sputnik)",
      'not getattr(cx, "archive", False) and not _old_beats' in src_f)
check("watermarked archive sellers are refused by channel (test 10: footagefarm 5/5 refused)",
      bool(GT.channel_reason("footagefarm")) and bool(GT.channel_reason("Critical Past")) and GT.channel_reason("British Pathé") is None
      and GT.channel_reason(None) is None)
check("fetch tries the storyboard moments first on archive / long films",
      "MO.scan" in src_f)

print("a WEAK plan is refused at the start (test 10 went on: 126 cards, 3 h 46)")
import subprocess as _spx
_wd = tempfile.mkdtemp(prefix="weak_")
os.makedirs(os.path.join(_wd, "projects", "wk"))
json.dump({"shots": shots, "quality": {"verdict": "weak", "weak": ["54% of the video searches name nothing"]}},
          open(os.path.join(_wd, "projects", "wk", "plan.json"), "w"))
_r = _spx.run([sys.executable, "-m", "studio.assembly", "wk"], cwd=_wd, capture_output=True, text=True,
              env=dict(os.environ, PYTHONPATH=ROOT), timeout=120)
check("assembly refuses a weak plan (exit != 0, PLAN WEAK, names --force)",
      _r.returncode != 0 and "PLAN WEAK" in (_r.stdout + _r.stderr) and "--force" in (_r.stdout + _r.stderr))

print("a reviewed part's redo goes into the RUNNING fetch (test 10: part 1 reviewed at +9 min waited 80 for every part's fetch)")
os.chdir(tmp)
RV.SUB = ""


class _FakeFetch:                                            # a running studio.fetch: poll() None until it ends
    def __init__(self):
        self.rc, self.pid = None, 4242

    def poll(self):
        return self.rc


L2 = A.Line(slug, parts=3)
check("the line's fetches get the inbox (YTA_FETCH_INBOX)", L2._fenv().get("YTA_FETCH_INBOX") == L2.inbox if A.INJECT else True)
json.dump({str(i): {"id": f"old{i}", "kind": "video", "file": "x"} for i in range(1, 31)}, open(sp, "w"))
fk = _FakeFetch()
L2.fetch = (fk, "main", {})
L2._inbox_write(True, reset=True)
L2.redo_targets = lambda k: {1: [1, 2], 2: [12, 13], 3: [25]}[k]   # (review.redo itself: the redo tests above)
for k in (1, 2, 3):
    L2.st[k] = {"state": "fetching"}
L2.st[1] = {"state": "reviewed", "misses": [1, 2]}
_buf = io.StringIO()
with _cl.redirect_stdout(_buf):
    L2.inject_ready()
ib = json.load(open(L2.inbox))
check("part 1's redo written into the inbox while the fetch runs (open, its ids, a unique request id)",
      ib["open"] and len(ib["adds"]) == 1 and ib["adds"][0]["ids"] == [1, 2] and ib["adds"][0]["part"] == 1 and ib["pid"] == os.getpid())
check("part 1 is 'redoing' with its request, watched as part of the running fetch",
      L2.st[1]["state"] == "redoing" and L2.st[1]["req"] == ib["adds"][0]["n"] and 1 in L2.fetch[2]
      and "handed to the running fetch" in _buf.getvalue())
with _cl.redirect_stdout(io.StringIO()):
    L2.watch_fetch()
check("nothing done yet: part 1 still redoing", L2.st[1]["state"] == "redoing")
SJ.merge(sp, {"1": {"id": "new1", "kind": "video", "file": "x"}, "2": {"id": "old2", "kind": "video", "file": "x", "redo_at": 9.0}})
with _cl.redirect_stdout(io.StringIO()):
    L2.watch_fetch()
check("its shots done (a new clip, a stamped kept one) -> part 1 'redone' while the fetch still runs",
      L2.st[1]["state"] == "redone" and 1 not in L2.fetch[2] and L2.fetch[0] is fk)
L2.st[2] = {"state": "reviewed", "misses": [12, 13]}
with _cl.redirect_stdout(io.StringIO()):
    L2.inject_ready()
n2 = L2.st[2]["req"]
L2.st[3] = {"state": "review"}
with _cl.redirect_stdout(io.StringIO()):
    L2.close_inbox()
check("a part still in review: the inbox stays open", json.load(open(L2.inbox))["open"])
L2.st[3] = {"state": "reviewed", "misses": [25]}
with _cl.redirect_stdout(io.StringIO()):
    L2.inject_ready()
n3 = L2.st[3]["req"]
with _cl.redirect_stdout(io.StringIO()):
    L2.close_inbox()
ib = json.load(open(L2.inbox))
check("every part reviewed and handed over: the inbox is closed, its requests kept",
      not ib["open"] and [a["n"] for a in ib["adds"]] == [ib["adds"][0]["n"], n2, n3] and not L2.inbox_open)
json.dump({"taken": [ib["adds"][0]["n"], n3]}, open(L2.inbox + ".taken.json", "w"))   # the fetch took part 1 and part 3 only
SJ.merge(sp, {"25": {"id": "new25", "kind": "video", "file": "x"}})
fk.rc = 0
_buf = io.StringIO()
with _cl.redirect_stdout(_buf):
    L2.watch_fetch()
check("the fetch ends: part 3 (taken, done) closed; part 2 (never taken) back to 'reviewed' for the next redo fetch",
      L2.st[3]["state"] == "redone" and L2.st[2]["state"] == "reviewed" and L2.st[2].get("req") is None
      and "ended before it took this part's redo" in _buf.getvalue())
check("...and the main fetch is done: no fetch, main_done, the inbox no longer open",
      L2.fetch is None and L2.main_done and not L2.inbox_open)
src_a = open(A.__file__, encoding="utf-8").read()
check("a part reviewed with no fetch running still gets ONE redo fetch (start_redo) - with the inbox for the later parts",
      "env=self._fenv()" in src_a and src_a.count("self._inbox_write(True, reset=True)") >= 2)
check("the kill switch: YTA_ASSEMBLY_INJECT=0 keeps the old join_redo restart", "elif self.fetch and self.fetch[1] == \"redo\":" in src_a
      and "self.join_redo()" in src_a)
check("review.redo may write the plan beside the running fetch only when the line says so (BESIDE_FETCH)",
      "_guard(slug, \"change the shots' searches (review redo)\")" in open(RV.__file__, encoding="utf-8").read())

print("renders beside the fetch (test 11): low CPU priority, a failed render tried again in the run, the sound not held back")
check("a failed render does not hold the sound designers back (every part's PLAN is final)",
      "render_failed" in A.PLAN_FINAL and "final" in A.PLAN_FINAL and "in PLAN_FINAL for v in self.st.values()" in src_a)


class _Pool:                                                 # the line's render pool: remembers what was queued
    def __init__(self):
        self.subs = []

    def submit(self, fn, *a):
        self.subs.append((fn, a))


class _RP:                                                   # render_parts: no build, no render - the outcome given
    def __init__(self, results):
        self.results, self.seen = list(results), []

    def _refresh_parts(self, slug, todo, parts, low=None):
        self.seen.append(("build", low() if low else None))
        return True

    def _render(self, slug, k, workers=None, low=None, say=None):
        self.seen.append(("render", low() if low else None))
        if say:
            say(False)                                       # (the fetch ended during the render)
        return k, self.results.pop(0), 60.0

    def _workers(self, n):
        return 2


L3 = A.Line(slug, parts=3)
L3.jobs, L3.pool, L3.RP = 1, _Pool(), _RP([False, True])
L3.fetch = (_FakeFetch(), "main", {})
L3.st = {1: {"state": "rendered"}, 2: {"state": "final"}, 3: {"state": "rendered"}}
_buf = io.StringIO()
with _cl.redirect_stdout(_buf):
    L3._render(2)
check("beside a running fetch the build and the render are told 'low' (True)", L3.RP.seen == [("build", True), ("render", True)])
check("the render says when it is back to normal priority", "back to normal CPU priority - the fetch is done" in _buf.getvalue()
      and "renders at low CPU priority while the fetch runs" in _buf.getvalue())
check("a failed render goes back to 'final' and is queued again once (never 'render_failed' in between)",
      L3.st[2]["state"] == "final" and 2 in L3.retried and len(L3.pool.subs) == 1 and "tried again when its turn comes" in _buf.getvalue())
check("...so the sound designers can still start (the part counts as final)", all(v["state"] in A.PLAN_FINAL for v in L3.st.values()))
L3.fetch = None
fn, a = L3.pool.subs[0]
with _cl.redirect_stdout(io.StringIO()):
    fn(*a)
check("its 2nd try after the fetch: normal priority (False), rendered", L3.RP.seen[-1] == ("render", False) and L3.st[2]["state"] == "rendered")
L3.RP, L3.st[2] = _RP([False]), {"state": "final"}
with _cl.redirect_stdout(io.StringIO()):
    L3._render(2)
check("a part tried again already: 'render_failed' (the end-of-run try is its last)", L3.st[2]["state"] == "render_failed" and len(L3.pool.subs) == 1)
L3.retried, L3.RP, L3.st[2] = set(), _RP([False]), {"state": "final"}
with _cl.redirect_stdout(io.StringIO()):
    L3._render(2, retry=False)
check("the end-of-run try (retry=False) never queues it again", L3.st[2]["state"] == "render_failed" and len(L3.pool.subs) == 1)
A.LOW_RENDER, L3.RP, L3.st[2] = False, _RP([True]), {"state": "final"}
L3.fetch = (_FakeFetch(), "main", {})
with _cl.redirect_stdout(io.StringIO()):
    L3._render(2)
A.LOW_RENDER = True
check("YTA_ASSEMBLY_LOW_RENDER=0: no priority change (low None)", L3.RP.seen == [("build", None), ("render", None)])
check("the line clears old render temp at its start", "RP.sweep_tmp(shared=True)" in src_a)
check("the end-of-run retry passes retry=False", "self._render(k, retry=False)" in src_a)

print("a 2nd low-priority render beside the fetch (test 12: one at a time left 4 parts for after the fetch)")
import time as _t


class _Mem:                                                  # render_parts.mem_avail: (free GB, commit left GB)
    def __init__(self, phys, commit):
        self.v = (phys, commit)

    def mem_avail(self):
        return self.v


check("default: ONE render beside the fetch (one render uses the whole CPU of a 12-thread PC: 2 at once = 1.05x)",
      A.BESIDE == 1 or os.environ.get("YTA_ASSEMBLY_RENDERS_BESIDE"))
_b0 = A.BESIDE
A.BESIDE = 2                                                 # (the opt-in: YTA_ASSEMBLY_RENDERS_BESIDE=2)
L5 = A.Line(slug, parts=3)
L5.fetch, L5._free_gb, L5.RP = (_FakeFetch(), "main", {}), (lambda: 20.0), _Mem(8.0, 20.0)
L5.st = {1: {"state": "rendering"}, 2: {"state": "final"}, 3: {"state": "final"}}
L5.render_q, L5.render_t0 = [2, 3], {1: _t.time() - 300}
check("opt-in 2: beside a fetch, one render running (settled), memory + disk to spare: the next part starts (None)",
      L5._wait_why(2) is None)
check("...the part after it keeps its turn", "earlier final part" in (L5._wait_why(3) or ""))
L5.st[2], L5.render_q = {"state": "rendering"}, [3]
L5.render_t0[2] = _t.time() - 300
check("BESIDE renders already running beside the fetch: the next waits", "at most beside a fetch" in (L5._wait_why(3) or ""))
L5.st[2], L5.render_q, L5.render_t0[1] = {"state": "final"}, [2, 3], _t.time() - 30
check("the other render started 30 s ago: wait for its memory to settle", "settle" in (L5._wait_why(2) or ""))
L5.render_t0[1] = _t.time() - 300
L5.RP = _Mem(3.0, 20.0)
check("only 3 GB of free memory: wait (no paging)", "memory (3.0 GB free" in (L5._wait_why(2) or ""))
L5.RP = _Mem(8.0, 4.0)
check("Windows would grow its page file: wait", "page file" in (L5._wait_why(2) or ""))
L5.RP = _Mem(None, None)
check("memory that cannot be read does not block it", L5._wait_why(2) is None)
L5._free_gb = lambda: 5.0
check("a tight disk beside another render: wait for disk space", "disk space (5.0 GB free" in (L5._wait_why(2) or ""))
L5.st[1] = {"state": "rendered"}
check("...alone it starts even on a tight disk (as before)", L5._wait_why(2) is None)
L5.st[1], L5._free_gb, L5.fetch = {"state": "rendering"}, (lambda: 20.0), None
L5.st[3] = {"state": "rendering"}
check("no fetch, disk fine: no limit here (the pool renders auto_jobs at a time)", L5._wait_why(2) is None)
A.BESIDE, L5.fetch, L5.st[3] = 1, (_FakeFetch(), "main", {}), {"state": "final"}
check("the default 1: one at a time beside the fetch, as in test 12", "1 render(s) at most" in (L5._wait_why(2) or ""))
A.BESIDE = _b0
check("the render's start time is kept for the next one's wait", "self.render_t0[k] = time.time()" in src_a)

print(f"\n{ok} ok, {bad} failed")
sys.exit(1 if bad else 0)
