"""Selftest: chat first, lane B (handoffs/2026-11-23-chat-first.md) - app/reqopts.py is HOME's Send AND the chat's request
(`python -m app.status new`): the same fields give the same request, the same refusals; `app.status audio-files`, the ESTIMATE line,
`--sample`, `--like`, `--footage cc`, and `done`'s CHAPTERS line. Temp projects only (app.jobs + app.status PROJ in a temp folder,
Flask's test client), stubs for Voicebox / Fish Audio / the NVIDIA check / the 48-hour update rule: no studio, no network.
The main PC's review of edc8ced (SMALL FIXES FIRST, 2026-11-23): the update rule, --like's image-first + niche, --sample on a
script in any language (section 5), audio-files' budget per folder + junctions (6), the ESTIMATE's guards, a script without
spaces, the planner's shot length, the resumed run's floor, show's ESTIMATE only while a request waits (7).
B6 (2026-11-26): What's new's chat-first entry, a feature under the end screen's, in plain words (9).
My videos' Resume (2026-11-27, the owner's fix): the card's button only for a stopped request the page makes itself (index.html
vidAgain, run in node), Autopilot's own Try again for an Autopilot video, POST /api/jobs/<id>/resume's refusals (a chat request,
another desk's, an Autopilot video, one that has not stopped - never queued) and every stop's carry-on words (10).

    .venv\\Scripts\\python.exe tools\\status_new_selftest.py      -> "ALL OK (N checks)"
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, io, json, os, re, shutil, struct, subprocess, sys, tempfile, time  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
with contextlib.suppress(Exception):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
os.environ["YTA_NO_AUTOPILOT"] = "1"
TMP = tempfile.mkdtemp(prefix="status_new_selftest_")
os.environ["YTA_SCENEMEM_DIR"] = os.path.join(TMP, "scenemem")   # (RI3 M1-1d) a done here never reaches this PC's scene memory
N = [0]


def ok(cond, what):
    N[0] += 1
    print(("  ok  " if cond else "FAILED: ") + what, flush=True)
    if not cond:
        shutil.rmtree(TMP, ignore_errors=True)
        sys.exit(1)


def ff(*a):
    subprocess.run(["ffmpeg", "-y", "-v", "error", *a], check=True, capture_output=True)


from app import server, jobs, status as STA, reqopts as RQ  # noqa: E402
from studio import voice_fish as FISH  # noqa: E402
PJ = os.path.join(TMP, "projects")
os.makedirs(PJ)
jobs.PROJ = STA.PROJ = PJ
c = server.app.test_client()
H = {"Origin": "http://localhost"}
jobs.voicebox_profiles = lambda *a, **k: None          # Voicebox is not running (never a call to it)
FISH.problem = lambda v, language=None: "Fish Audio: STUB - this voice cannot be used now"
STA._nvidia = lambda: False                            # the PC has no NVIDIA card (never nvidia-smi here)


def run(*args):
    """python -m app.status <args> in this process -> (exit code, its output + its exit message)"""
    out = io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        try:
            STA.main(list(args))
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else 1
            if not isinstance(e.code, int) and e.code:
                print(e.code)
    return code, out.getvalue()


def new(*args):
    code, out = run("new", *args)
    m = re.search(r"^NEW (\S+) \(waiting\)$", out, re.M)
    return (m.group(1) if m else None), code, out


def job(slug):
    return json.load(open(os.path.join(STA.PROJ, slug, "job.json"), encoding="utf-8"))


def page(fields, audio=None):
    d = dict(fields)
    fh = None
    if audio:
        fh = open(audio, "rb")
        d["audio"] = (fh, os.path.basename(audio))
    try:
        res = c.post("/api/upload", data=d, headers=H, content_type="multipart/form-data")
    finally:
        if fh:
            fh.close()
    return res.status_code, res.get_json() or {}


AUD = os.path.join(TMP, "voice one.mp3")
ff("-f", "lavfi", "-t", "3", "-i", "sine=frequency=330:sample_rate=44100", AUD)
SCRIPT = os.path.join(TMP, "script.txt")
open(SCRIPT, "w", encoding="utf-8").write("The tide rolls in over the old harbour wall. Nobody sees the boat until morning. " * 3)
NICHE_REF = "https://www.youtube.com/@harbourstories"

# ================================================================== 1. parity: HOME's Send and `app.status new` make the same request
print("1. parity: the same fields through POST /api/upload and through app.status new give the same request")
VARIANTS = [
    ("audio, the defaults", {"style": "documentary", "title": "Parity A", "channel": "Harbour Tales"},
     ["--style", "documentary", "--title", "Parity A", "--channel", "Harbour Tales"], AUD),
    ("audio, rules + Without sound + Faster", {"style": "documentary", "title": "Parity B", "rules": "No captions.\nNo maps.",
                                                "sfx": "off", "effort": "fast"},
     ["--style", "documentary", "--title", "Parity B", "--rules", "No captions.\nNo maps.", "--sfx", "off", "--effort", "fast"], AUD),
    ("audio, niche refs + AI images + image-first + niche", {"style": "documentary", "title": "Parity C", "niche_refs": NICHE_REF,
                                                             "ai_broll": "few", "image_first": "on", "niche": "old harbours",
                                                             "effort": "full", "sfx": "on"},
     ["--style", "documentary", "--title", "Parity C", "--niche-ref", NICHE_REF, "--ai-broll", "few", "--image-first", "--niche",
      "old harbours", "--effort", "full", "--sfx", "on"], AUD),
    ("a script + a free voice", {"style": "documentary", "title": "Parity D", "voice": "en-US-AndrewNeural",
                                 "script": open(SCRIPT, encoding="utf-8").read().strip(), "rules": "Calm pace."},
     ["--style", "documentary", "--title", "Parity D", "--voice", "en-US-AndrewNeural", "--script", SCRIPT, "--rules", "Calm pace."], None),
]
DROP = ("id", "slug", "created")
for what, fields, args, aud in VARIANTS:
    st_p, jp = page(dict(fields, format="long", auto="on"), aud)
    slug_c, code_c, out_c = new(*args, *(["--audio", aud] if aud else []))
    ok(st_p == 200 and jp.get("slug") and slug_c and code_c == 0, f"{what}: both made a request ({st_p}, {code_c}{'' if slug_c else ' | ' + out_c[-300:]})")
    a_, b_ = job(jp["slug"]), job(slug_c)
    same = {k: (a_.get(k), b_.get(k)) for k in set(a_) | set(b_) if k not in DROP + ("stages", "options") and a_.get(k) != b_.get(k)}
    ok(a_["options"] == b_["options"] and not same,
       f"{what}: the same options and the same request fields (only id / slug / created differ) {same or ''}"
       + ("" if a_["options"] == b_["options"] else f" | page {a_['options']} | chat {b_['options']}"))
    ok(b_["status"] == "waiting" and b_["options"].get("runner") == "claude" and a_["status"] == "waiting",
       f"{what}: waiting for the Claude console (runner claude), as the page's own request")
    if aud:
        ok(b_["audio"] == "voice.mp3" and abs(float(b_["audio_seconds"] or 0) - 3.0) < 0.2, f"{what}: the voice-over kept as voice.mp3 (3 s)")
    else:
        ok(open(os.path.join(PJ, slug_c, "script.txt"), encoding="utf-8").read() == open(os.path.join(PJ, jp["slug"], "script.txt"),
                                                                                            encoding="utf-8").read(),
           f"{what}: the same script.txt")
o_c = job(slug_c)["options"]
ok(o_c.get("auto_approve") is True and o_c.get("format") == "long" and "effort" not in job(new("--style", "documentary", "--audio", AUD)[0])["options"],
   "the chat sends what HOME's Send always sends (format long, auto on); no --effort = no choice saved (the brain decides it)")
lines = new("--style", "documentary", "--audio", AUD, "--title", "Show me")[2]
ok("NEW " in lines and '"options"' in lines and "PANE: http://localhost:8765/#vids:" in lines and "&focus=video:" in lines
   and re.search(r"^next: make my video \S+$", lines, re.M),
   "app.status new prints NEW <slug> (waiting), the same summary show prints, the PANE url at its card and the next line")

# ================================================================== 2. every refusal unchanged, the same words on both paths
print("2. the refusals: unchanged on the page, the same words in the chat")
before2 = sorted(os.listdir(PJ))
CASES = [
    ("an unknown style", {"style": "no-such-style", "title": "x"}, ["--style", "no-such-style", "--audio", AUD], "Unknown style"),
    ("a script with no voice", {"style": "documentary", "script": "Hello there."}, ["--style", "documentary", "--script", SCRIPT],
     "Pick a voice for the script (one of My voices, a free voice or a Voicebox voice)"),
    ("a cloned voice that is not there", {"style": "documentary", "script": "Hello there.", "voice": "clone:zz_no_such_voice"},
     ["--style", "documentary", "--script", SCRIPT, "--voice", "clone:zz_no_such_voice"], None),
    ("a Fish Audio problem", {"style": "documentary", "script": "Hello there.", "voice": "fish:abc123"},
     ["--style", "documentary", "--script", SCRIPT, "--voice", "fish:abc123"], "Fish Audio: STUB - this voice cannot be used now"),
    ("Voicebox not running", {"style": "documentary", "script": "Hello there.", "voice": "My Voicebox Profile"},
     ["--style", "documentary", "--script", SCRIPT, "--voice", "My Voicebox Profile"],
     "Voicebox is not running. Open the Voicebox app, pick one of My voices / a free voice, or upload an audio file instead."),
]
for what, fields, args, want in CASES:
    st_p, jp = page(dict(fields, format="long", auto="on"))
    slug_c, code_c, out_c = new(*args)
    msg = (jp.get("error") or "")
    ok(st_p == 400 and msg and (want is None or msg == want) and slug_c is None and code_c != 0 and out_c.strip().endswith(msg),
       f"{what}: the page answers 400 '{msg[:70]}' (unchanged) and the chat stops with the very same words")
st_p, jp = page({"style": "documentary", "title": "no file", "format": "long", "auto": "on"})
slug_c, code_c, out_c = new("--style", "documentary")
ok(st_p == 400 and jp.get("error") == "No audio file" and slug_c is None and code_c != 0 and "No audio file" in out_c,
   "no voice-over: the page's 'No audio file' (unchanged); the chat says it too, with the two ways to give one")
import yta_license as YL  # noqa: E402
keep_us, keep_g, keep_lift = YL.update_stop, jobs.UPDATE.get("g"), server._lifted
YL.update_stop = lambda *a, **k: "Your studio needs its latest update (paused since 2026-11-20)"
jobs.UPDATE["g"] = {"state": "stopped", "since": time.time() - 3 * 86400, "rule": "floor"}
server._lifted = lambda *a, **k: False                 # (this checkout never counts as updated meanwhile)
try:
    slug_u, code_u, out_u = new("--style", "documentary", "--audio", AUD, "--title", "Made while stopped")
    st_u, ju = page({"style": "documentary", "title": "Made while stopped", "format": "long", "auto": "on"}, AUD)
finally:
    YL.update_stop, server._lifted = keep_us, keep_lift
    jobs.UPDATE["g"] = keep_g
ok(slug_u is None and code_u == 5 and "UPDATE NEEDED - Your studio needs its latest update" in out_u and "make this request again" in out_u
   and st_u == 423 and "update" in (ju.get("error") or "").lower(),
   f"the 48-hour update rule stops the chat's new as it stops the page's Send: exit 5 + UPDATE NEEDED, the page 423 ({code_u}, {st_u})")
_rs = os.environ.get("YTA_REAPER_STYLE")
os.environ["YTA_REAPER_STYLE"] = "0"                   # (the Reaper's style switched off on this PC: a style is needed, as before)
try:
    slug_s, code_s, out_s = new("--audio", AUD, "--title", "No style given")
finally:
    os.environ["YTA_REAPER_STYLE"] = "1"
ok(slug_s is None and code_s != 0 and "Pick a style first" in out_s,
   "no --style (and no --like that has one), the Reaper's style OFF: one refusal line, nothing made - HOME keeps Send off until a "
   "style is picked")
try:
    slug_r, code_r, out_r = new("--audio", AUD, "--title", "No style the Reaper builds", "--niche", "yacht ownership")
finally:
    if _rs is None:
        os.environ.pop("YTA_REAPER_STYLE", None)
    else:
        os.environ["YTA_REAPER_STYLE"] = _rs
o_r = (job(slug_r).get("options") or {}) if slug_r else {}
if slug_r:                                             # (the folders' count below is the refused requests' - this one was made)
    shutil.rmtree(os.path.join(PJ, slug_r), ignore_errors=True)
ok(slug_r is not None and code_r == 0 and not o_r.get("style") and o_r.get("compose") is True and o_r.get("niche") == "yacht ownership",
   f"no --style, the Reaper's style ON (RI 3f): a video with no style - the Reaper builds it from the niche ({code_r}, {o_r.get('style')}, "
   f"{o_r.get('compose')})")
NOTES = os.path.join(TMP, "notes.txt")
open(NOTES, "w", encoding="utf-8").write("Just my notes for the video.\n" * 20)
FAKE = os.path.join(TMP, "fake voice.mp3")
open(FAKE, "wb").write(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n1 0 obj\n<< /Type /Catalog >>\nendobj\n" * 40)
for f_ in (NOTES, FAKE):
    slug_n, code_n, out_n = new("--style", "documentary", "--audio", f_)
    ok(slug_n is None and code_n != 0 and "has no sound in it" in out_n,
       f"a file with no sound as the voice-over ({os.path.basename(f_)}): refused - ffprobe finds no audio in it")
if os.name == "nt":                                    # a voice-over another program holds open (share mode 0): one plain line
    import ctypes  # noqa: E402
    from ctypes import wintypes  # noqa: E402
    LOCKED = os.path.join(TMP, "locked voice.mp3")
    shutil.copy(AUD, LOCKED)
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateFileW.restype = wintypes.HANDLE
    k32.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD,
                                wintypes.HANDLE]
    k32.CloseHandle.argtypes = [wintypes.HANDLE]
    hl = k32.CreateFileW(LOCKED, 0x80000000, 0, None, 3, 0x80, None)   # GENERIC_READ, no sharing, OPEN_EXISTING
    try:
        held = hl not in (None, 0, wintypes.HANDLE(-1).value)
        slug_k, code_k, out_k = new("--style", "documentary", "--audio", LOCKED)
        slug_k2, code_k2, out_k2 = new("--style", "documentary", "--audio", LOCKED, "--sample", "60")
    finally:
        if hl not in (None, 0, wintypes.HANDLE(-1).value):
            k32.CloseHandle(hl)
    ok(held and slug_k is None and code_k != 0 and "could not be read" in out_k and "close the program that has it open" in out_k
       and "Traceback" not in out_k and slug_k2 is None and code_k2 != 0,
       "a voice-over another program holds open: 'could not be read ... close the program that has it open' - no traceback, with "
       "or without --sample")
OUTSIDE = os.path.join(TMP, "not a project")
os.makedirs(OUTSIDE)
json.dump({"title": "Outside", "options": {"style": "documentary", "rules": "Rules from outside projects/."}},
          open(os.path.join(OUTSIDE, "job.json"), "w", encoding="utf-8"))
for v in (os.path.join("..", "not a project"), OUTSIDE):
    slug_x, code_x, out_x = new("--like", v, "--audio", AUD)
    ok(slug_x is None and code_x != 0 and "there is no request with that name" in out_x,
       f"--like takes a request's name only - a path out of projects/ is refused ({v})")
ok(sorted(os.listdir(PJ)) == before2, "a refused request leaves nothing behind (no project folder, on either path)")

# ================================================================== 3. a WAV whose header is not its sound is made clean on the chat's path
print("3. a WAV with a wrong header: made clean on the chat's path too (app/jobs.py new_job -> studio.voicecheck)")
GOOD = os.path.join(TMP, "good.wav")
ff("-f", "lavfi", "-t", "2", "-i", "sine=frequency=440:sample_rate=22050", "-ac", "1", "-c:a", "pcm_s16le", GOOD)
BAD = os.path.join(TMP, "bad header.wav")
b = bytearray(open(GOOD, "rb").read())
f_ = b.index(b"fmt ") + 8
struct.pack_into("<I", b, f_ + 8, struct.unpack_from("<I", b, f_ + 8)[0] * 2)      # byte_rate twice the real one
open(BAD, "wb").write(bytes(b))
slug_w, code_w, out_w = new("--style", "documentary", "--audio", BAD)
pw = os.path.join(PJ, slug_w or "?")


def hdr(path):
    bb = open(path, "rb").read(4096)
    i = bb.index(b"fmt ") + 8
    _t, ch, rate, br, ba, bits = struct.unpack_from("<HHIIHH", bb, i)
    return br, rate * ch * bits // 8


ok(slug_w and os.path.isfile(os.path.join(pw, "voice.orig.wav")) and hdr(os.path.join(pw, "voice.wav"))[0] == hdr(os.path.join(pw, "voice.wav"))[1]
   and hdr(os.path.join(pw, "voice.orig.wav"))[0] != hdr(os.path.join(pw, "voice.orig.wav"))[1],
   "the chat's WAV: voice.wav now has a true header, the original kept as voice.orig.wav")

# ================================================================== 4. the page lists the chat's request by itself
print("4. the page lists the chat's request by itself (jobs.sync_disk)")
jobs.JOBS.clear()
jobs.sync_disk()
ok(any(j.get("slug") == slug_w and j.get("status") == "waiting" for j in jobs.JOBS.values()),
   "jobs.sync_disk() lists it, waiting - HOME's My videos shows it without a restart")
lst = run("list")[1]
ok(slug_w in lst and "waiting" in lst.split(slug_w, 1)[1].split("\n", 1)[0], "app.status list shows it waiting for Claude")

# ================================================================== 5. --sample, --like, --footage cc
print("5. --sample 60 (audio + script), --like, --footage cc, --my-channel")
PAUSE = os.path.join(TMP, "talk with a pause.mp3")
ff("-f", "lavfi", "-t", "57", "-i", "sine=frequency=300:sample_rate=44100", "-f", "lavfi", "-t", "1.2", "-i", "anullsrc=r=44100:cl=mono",
   "-f", "lavfi", "-t", "30", "-i", "sine=frequency=300:sample_rate=44100", "-filter_complex", "[0:a][1:a][2:a]concat=n=3:v=0:a=1", PAUSE)
TONE = os.path.join(TMP, "no pause at all.mp3")
ff("-f", "lavfi", "-t", "90", "-i", "sine=frequency=300:sample_rate=44100", TONE)
s1, code1, out1 = new("--style", "documentary", "--audio", PAUSE, "--title", "Harbour night", "--sample", "60")
j1 = job(s1) if s1 else {}
ok(s1 and abs(float(j1.get("audio_seconds") or 0) - 57.15) < 0.35 and j1.get("title") == "Harbour night - 60-second sample"
   and j1["options"].get("sample") == 60 and j1.get("audio") == "voice.wav",
   f"--sample 60: cut at the first pause of 0.3 s or more after 55 s ({j1.get('audio_seconds')} s), the title says it, options.sample 60")
ok("SAMPLE: a 60-second sample" in out1 and f"new --like {s1} --audio" in out1, "show prints the SAMPLE line: how the full video follows")
s2 = new("--style", "documentary", "--audio", TONE, "--sample", "60")[0]
j2 = job(s2) if s2 else {}
ok(s2 and abs(float(j2.get("audio_seconds") or 0) - 60.0) < 0.3 and j2.get("title") == "no pause at all - 60-second sample",
   f"--sample 60 with no pause: cut at 60 s ({j2.get('audio_seconds')} s), the title from the file's name")
LONG = os.path.join(TMP, "long script.txt")
open(LONG, "w", encoding="utf-8").write(" ".join(f"Sentence number {i} tells the slow story of the harbour at night." for i in range(40)))
s3 = new("--style", "documentary", "--script", LONG, "--voice", "en-US-AndrewNeural", "--sample", "60")[0]
txt3 = open(os.path.join(PJ, s3, "script.txt"), encoding="utf-8").read() if s3 else ""
ok(s3 and 100 <= len(txt3.split()) <= 150 and txt3.rstrip().endswith(".") and job(s3)["title"] == "Script video - 60-second sample",
   f"--sample 60 on a script: whole sentences, at most ~150 words ({len(txt3.split())})")
base = new("--style", "documentary", "--audio", AUD, "--title", "Liked one", "--rules", "Only wide shots.", "--sfx", "off", "--effort",
           "fast", "--niche-ref", NICHE_REF, "--channel", "Harbour Tales", "--ai-broll", "some", "--footage", "cc", "--sample", "60",
           "--image-first", "--niche", "old harbours")[0]
like, _lc, out_like = new("--like", base, "--audio", AUD)
ob, ol = job(base)["options"], job(like)["options"] if like else {}
keys = ("style", "voice", "sfx", "effort", "rules", "niche_refs", "channel", "ai_broll", "license", "image_first", "niche", "my_channel")
ok(like and all(ob.get(k) == ol.get(k) for k in keys) and job(like)["title"] == "Liked one" and "sample" not in ol
   and ob.get("image_first") is True and ob.get("niche") == "old harbours" and "IMAGE-FIRST: on" in out_like,
   f"--like <sample>: the same choices ({', '.join(keys)}), the title without the sample's ending, a full video "
   f"({ {k: ol.get(k) for k in keys} })")
ok(job(like)["options"].get("like") == base and "like" not in job(base)["options"],
   "--like <slug> keeps that link in the new request's options (the SAMPLE line finds a full request by it, never by title)")
code_sf, out_sf = run("show", base)                   # (2026-11-27: a full request made --like the sample waits)
ln_sf = next((x for x in out_sf.splitlines() if x.startswith("SAMPLE:")), "")
ok(code_sf == 0 and f"make my video {like}" in ln_sf and "new --like" not in ln_sf,
   f"show <a sample> whose full request waits in My videos: the SAMPLE line's go is 'make my video <that slug>', never a second "
   f"full copy (chat-first) ({ln_sf[:150]})")
jl = job(like)
lines_ = {}
for st_ in ("done", "running", "interrupted", "error"):
    with open(os.path.join(STA.PROJ, like, "job.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(jl, status=st_), fh)
    lines_[st_] = next((x for x in run("show", base)[1].splitlines() if x.startswith("SAMPLE:")), "")
with open(os.path.join(STA.PROJ, like, "job.json"), "w", encoding="utf-8") as fh:
    json.dump(jl, fh)
ok(f"{like} is already done - nothing to make" in lines_["done"] and f"app.status check {like}" in lines_["running"]
   and f"carry it on (make my video {like})" in lines_["interrupted"] and f"new --like {base} --audio" in lines_["error"]
   and all("new --like" not in lines_[s_] for s_ in ("done", "running", "interrupted")),
   f"...its full request done: nothing to make; running: follow it; interrupted: carry it on; failed: the new --like line again "
   f"({ {k: v[60:130] for k, v in lines_.items()} })")
sx = new("--style", "documentary", "--script", LONG, "--voice", "en-US-AndrewNeural")[0]   # an untitled full request: "Script video"
ln_sx = next((x for x in run("show", s3)[1].splitlines() if x.startswith("SAMPLE:")), "")
ok(sx and job(sx)["title"] == "Script video" and job(s3)["title"] == "Script video - 60-second sample"
   and f"new --like {s3}" in ln_sx and str(sx) not in ln_sx,
   "a sample with no link never borrows another request with the same title (every untitled script request is 'Script video')")
odd = os.path.join(STA.PROJ, "zz-odd-job")
os.makedirs(odd, exist_ok=True)
with open(os.path.join(odd, "job.json"), "w", encoding="utf-8") as fh:
    json.dump({"title": "Liked one", "options": ["x"], "kind": ["x"], "status": "waiting", "created": 1}, fh)
code_od, out_od = run("show", base)
shutil.rmtree(odd, ignore_errors=True)
ok(code_od == 0 and f"make my video {like}" in out_od, "an odd job.json elsewhere (its options a list) never breaks the SAMPLE line")
like3 = new("--like", base, "--audio", AUD, "--no-image-first")[0]
ol3 = job(like3)["options"] if like3 else {}
like4 = new("--like", like3, "--audio", AUD)[0] if like3 else None          # (the member's no goes over with --like too)
ok(like3 and ol3.get("image_first") is False and ol3.get("niche") == "old harbours" and ol3.get("rules") == "Only wide shots."
   and new("--style", "documentary", "--audio", AUD, "--image-first", "--no-image-first")[1] != 0
   and like4 and job(like4)["options"].get("image_first") is False,
   "--like ... --no-image-first: the member's no, kept as false (2026-12-01: never turned on by itself), the rest kept; --like carries "
   "that no over; both flags together are refused")
blike = new("--style", "documentary", "--audio", AUD, "--title", "Brain liked")[0]
jb_ = job(blike)
jb_["options"].update(image_first=True, image_first_by="brain", image_first_why="its footage would take about 3.8 h on this PC")
json.dump(jb_, open(os.path.join(STA.PROJ, blike, "job.json"), "w", encoding="utf-8"))
olb = job(new("--like", blike, "--audio", AUD)[0])["options"]
ok("image_first" not in olb and "image_first_by" not in olb,
   "--like a request whose more photos the brain turned on: never copied as the member's yes (the new request's brain decides)")
fb1 = new("--style", "documentary", "--audio", AUD, "--title", "Slice A", "--footage-budget", "30")[0]
fb2 = new("--like", fb1, "--audio", AUD)[0] if fb1 else None
fb3 = new("--like", fb1, "--audio", AUD, "--footage-budget", "45")[0] if fb1 else None
ok(fb1 and job(fb1)["options"].get("footage_budget") == 30.0 and fb2 and job(fb2)["options"].get("footage_budget") == 30.0
   and fb3 and job(fb3)["options"].get("footage_budget") == 45.0
   and new("--style", "documentary", "--audio", AUD, "--footage-budget", "2")[1] != 0
   and "footage_budget" not in olb,
   "(2026-12-02 review) --footage-budget <min>: THE BALANCE's own budget for that request (studio/brain.py - the timed A/B's slice "
   "at its full video's ratio), carried over by --like, the flag given wins; out of 5-3000 refused; none = none")
from studio import reapchannel as RCH  # noqa: E402
_rs5 = os.environ.get("YTA_REAPER_STYLE")
os.environ["YTA_REAPER_STYLE"] = "1"                   # (the Reaper's style ON, as shipped: the member's own channel, no style)
try:
    s_mc, code_mc, out_mc = new("--audio", AUD, "--title", "My channel only", "--my-channel", "@zzme")
    s_md = new("--style", "documentary", "--audio", AUD, "--my-channel", "@zzme")[0]
    s_mx, code_mx, out_mx = new("--audio", AUD, "--my-channel", "https://example.com/x")
    s_ml = new("--like", s_mc, "--audio", AUD)[0] if s_mc else None
    st_mp, jmp = page({"format": "long", "auto": "on", "title": "My channel only", "my_channel": "@zzme"}, AUD)
finally:
    if _rs5 is None:
        os.environ.pop("YTA_REAPER_STYLE", None)
    else:
        os.environ["YTA_REAPER_STYLE"] = _rs5
o_mc = job(s_mc)["options"] if s_mc else {}
ok(s_mc and code_mc == 0 and not o_mc.get("style") and o_mc.get("compose") is True
   and o_mc.get("my_channel") == "https://www.youtube.com/@zzme",
   f"--my-channel @zzme with no --style: options.my_channel, the full link - the Reaper studies its competitors "
   f"({o_mc.get('my_channel')}{'' if s_mc else ' | ' + out_mc[-200:]})")
ok(s_md and "my_channel" not in job(s_md)["options"], "--my-channel with --style documentary: not kept (a style picked needs no channel)")
want_mx = RCH.ref_check("https://example.com/x")[1]
ok(s_mx is None and code_mx != 0 and out_mx.strip().endswith(want_mx),
   f"--my-channel <another site's link>: stops with ref_check's words, nothing made ({out_mx.strip()[-90:]!r})")
ok(s_ml and job(s_ml)["options"].get("my_channel") == o_mc["my_channel"], "--like <that request>: the same channel link")
ok(st_mp == 200 and jmp.get("slug") and job(jmp["slug"])["options"] == o_mc,
   "HOME's Send with the same fields: the very same options, my_channel included (one builder, app/reqopts.py)")
SCRIPTS = [
    ("Hindi (\u0964, with and without a space)", "".join("\u092c\u0902\u0926\u0930\u0917\u093e\u0939 \u092a\u0930 \u0930\u093e\u0924 "
     "\u092c\u0939\u0941\u0924 \u0936\u093e\u0902\u0924 \u0939\u0948 \u0914\u0930 \u0915\u094b\u0908 \u0928\u093e\u0935 "
     "\u0928\u0939\u0940\u0902 \u0926\u093f\u0916\u0924\u0940\u0964" + (" " if i % 2 else "") for i in range(88)), "words", 150),
    ("Chinese (\u3002, no spaces)", "\u6e2f\u53e3\u7684\u591c\u665a\u5f88\u5b89\u9759\u3002" * 400, "chars", 300),
    ("Arabic (\u061f)", "\u0627\u0644\u0645\u064a\u0646\u0627\u0621 \u0647\u0627\u062f\u0626 \u0641\u064a "
     "\u0627\u0644\u0644\u064a\u0644 \u0648\u0644\u0627 \u0623\u062d\u062f \u064a\u0631\u0649 \u0627\u0644\u0642\u0627\u0631\u0628 "
     "\u062d\u062a\u0649 \u0627\u0644\u0635\u0628\u0627\u062d\u061f " * 56, "words", 150),
    ("150 lines with no end punctuation", "\n".join("the boat waits by the old harbour wall while the night slowly turns to grey "
                                                    "light" for _ in range(150)), "words", 150),
]
for what, body, unit, most in SCRIPTS:
    sf = os.path.join(TMP, "script any.txt")
    open(sf, "w", encoding="utf-8").write(body)
    s4 = new("--style", "documentary", "--script", sf, "--voice", "en-US-AndrewNeural", "--sample", "60")[0]
    kept = open(os.path.join(PJ, s4, "script.txt"), encoding="utf-8").read().strip() if s4 else ""
    size = len(kept.split()) if unit == "words" else len(kept)
    whole = len(body.split()) if unit == "words" else len(body)
    ok(s4 and 0 < size <= most and body.startswith(kept) and job(s4)["title"] == "Script video - 60-second sample"
       and job(s4)["options"].get("sample") == 60,
       f"--sample 60 on a script, {what}: at most ~{most} {unit} kept, as written ({size} of {whole})")
ok(STA._sample_script("Word " * 400, 60).split() == ["Word"] * 150 and STA._sample_script("x" * 2000, 60) == "x" * 900,
   "a first sentence longer than the sample is cut after its last whole word (a run of letters with no space: by its letters)")
s_title = STA._sample_script("My Boat Story\n" + "word " * 400, 60)
ok(s_title.startswith("My Boat Story") and 100 <= len(s_title.split()) <= 152,
   f"a title line + one long unpunctuated paragraph: cut inside the paragraph, never just the title (2026-11-24 review) "
   f"({len(s_title.split())} words)")
_real_run = subprocess.run
subprocess.run = lambda *a, **k: subprocess.CompletedProcess(a[0] if a else [], 3221225794, "", "")
try:
    crashed = STA._not_audio(AUD)
finally:
    subprocess.run = _real_run
ok(crashed is None, "ffprobe itself crashing (exit 0xC0000142) never refuses a voice-over - only its exit 0 / 1 counts (2026-11-24)")
ok(all("_ff(\"ff" in src for src in (__import__("inspect").getsource(STA._not_audio),))
   and not re.search(r'subprocess\.run\(\[\s*"ff(mpeg|probe)"', open(os.path.join(ROOT, "app", "status.py"), encoding="utf-8").read()),
   "every ffmpeg / ffprobe call of app/status.py goes through _ff (studio.enc.ffmpeg_exe: PATH, else the WinGet folder)")
like2 = new("--like", base, "--audio", AUD, "--sfx", "on", "--effort", "full", "--title", "Changed")[0]
ol2 = job(like2)["options"] if like2 else {}
ok(like2 and ol2.get("sfx") is True and ol2.get("effort") == "full" and ol2.get("rules") == "Only wide shots." and job(like2)["title"] == "Changed",
   "--like: the flags given win (sound on, Full, a new title), the rest comes from that request")
oany = job(new("--style", "documentary", "--audio", AUD, "--footage", "any", "--match", "fast")[0])["options"]
ok(ob.get("license") == "cc" and oany.get("license") == "any" and oany.get("match") == "fast"
   and "license" not in job(new("--style", "documentary", "--audio", AUD, "--footage", "auto")[0])["options"]
   and "license" not in job(new("--style", "documentary", "--audio", AUD)[0])["options"]
   and "match" not in job(new("--style", "documentary", "--audio", AUD)[0])["options"],
   "--footage cc | any -> options.license (2026-11-30: the member's own choice, studio/footage.py), --match fast -> options.match; "
   "auto / none = nothing saved (the member's saved choice decides)")
st_l, jl = page({"style": "documentary", "format": "long", "auto": "on", "license": "cc"}, AUD)
st_l2, jl2 = page({"style": "documentary", "format": "long", "auto": "on", "license": "everything"}, AUD)
ok(job(jl["slug"])["options"].get("license") == "cc" and "license" not in job(jl2["slug"])["options"],
   "the same licence rule on the page's path (app/reqopts.py - the page itself sends none)")

# ================================================================== 6. audio-files
print("6. audio-files: audio only, newest first, 2 levels deep, never this studio's folder (a temp home)")
HOME = os.path.join(TMP, "home")
now = time.time()


def mk(rel, age_h):
    p = os.path.join(HOME, *rel.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "wb").write(b"\0" * 2048)
    os.utime(p, (now - age_h * 3600, now - age_h * 3600))
    return p


mk("Downloads/newest take.mp3", 1)
mk("Music/a podcast intro.wav", 5)
mk("Downloads/drafts/second take.m4a", 3)
mk("Documents/notes.txt", 0.5)
mk("Desktop/old voice.mp3", 24 * 60)
mk("Downloads/a/b/c/too deep.mp3", 2)
mk("OneDrive/Documents/from onedrive.flac", 4)
mk("Documents/MyStudio/projects/x/voice.mp3", 0.2)
keep_root, keep_home = STA.ROOT, STA.AUDIO_HOME
STA.AUDIO_HOME, STA.ROOT = HOME, os.path.join(HOME, "Documents", "MyStudio")
try:
    code_a, out_a = run("audio-files")
    got_a = STA.audio_files(30, 8)
    code_b, out_b = run("audio-files", "--days", "1", "--n", "1")
finally:
    STA.ROOT, STA.AUDIO_HOME = keep_root, keep_home
names = [os.path.basename(p) for p, _, _ in got_a]
ok(names == ["newest take.mp3", "second take.m4a", "from onedrive.flac", "a podcast intro.wav"],
   f"the audio files of the last 30 days, newest first; never a text file, a 60-day-old file, one 3 folders deep, or one inside "
   f"the studio's own folder ({names})")
ok(code_a == 0 and re.search(r"^ 1\. newest take\.mp3 - \S+ - 0\.0 MB - 1 h ago - .*newest take\.mp3$", out_a, re.M)
   and 'ask "Which one?"' in out_a and "python -m app.status new --style <id> --audio" in out_a,
   "each line: number, name, length, size, age, full path - then the next step (Which one? as reply buttons)")
ok(code_b == 0 and out_b.count(" - ") >= 4 and "newest take.mp3" in out_b and "second take" not in out_b, "--days / --n narrow it")
NA = os.path.join(TMP, "home_na")
os.makedirs(os.path.join(NA, "Downloads"), exist_ok=True)
open(os.path.join(NA, "Downloads", "narración final.mp3"), "wb").write(b"\0" * 2048)
env_na = {k: v for k, v in os.environ.items() if k not in ("PYTHONIOENCODING", "PYTHONUTF8")}
code_na = ("import sys; sys.path.insert(0, %r); from app import status as S; S.AUDIO_HOME = %r; S.ROOT = %r; S.main(['audio-files'])"
           % (ROOT, NA, os.path.join(NA, "Documents", "MyStudio")))
pr_na = subprocess.run([sys.executable, "-c", code_na], capture_output=True, env=env_na, cwd=ROOT, timeout=180)
txt_na = pr_na.stdout.decode("utf-8", "replace")
ok(pr_na.returncode == 0 and "narración final.mp3" in txt_na,
   f"audio-files through a pipe with no PYTHONIOENCODING (Claude's Bash tool): the path in UTF-8 - never the PC's code page "
   f"(2026-11-24 review) ({txt_na.strip().splitlines()[:1]})")
HOME2 = os.path.join(TMP, "empty home")
os.makedirs(os.path.join(HOME2, "Downloads"))
STA.AUDIO_HOME = HOME2
try:
    out_e = run("audio-files")[1]
finally:
    STA.AUDIO_HOME = keep_home
ok("none changed in the last 30 days" in out_e and "drop the file into the chat" in out_e, "nothing found: says so and what to ask instead")
HOME3 = os.path.join(TMP, "full downloads home")
DL3 = os.path.join(HOME3, "Downloads")
os.makedirs(DL3)
for i in range(301):                                   # (the budget is lowered to 300 here: the same code path as 20,000)
    open(os.path.join(DL3, f"f{i:05d}.txt"), "wb").close()


def mk3(rel, age_h):
    p = os.path.join(HOME3, *rel.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "wb").write(b"\0" * 2048)
    os.utime(p, (now - age_h * 3600, now - age_h * 3600))


mk3("Downloads/zz voice in downloads.mp3", 1)
mk3("Desktop/my voice-over on the desktop.mp3", 0.2)
mk3("Music/song.mp3", 2)
keep_look = STA.AUDIO_LOOK
STA.AUDIO_LOOK, STA.AUDIO_HOME = 300, HOME3
try:
    cut3 = []
    names3 = [os.path.basename(p) for p, _, _ in STA.audio_files(30, 8, cut=cut3)]
    out3 = run("audio-files")[1]
finally:
    STA.AUDIO_LOOK, STA.AUDIO_HOME = keep_look, keep_home
ok("my voice-over on the desktop.mp3" in names3 and "song.mp3" in names3 and cut3 == [DL3]
   and f"looked at the first 300 entries of {DL3} only" in out3 and "my voice-over on the desktop.mp3" in out3,
   f"a budget per folder: a full Downloads never hides Desktop or Music, and the folder searched only in part is named ({names3}, {cut3})")
if os.name == "nt":                                    # a junction inside Downloads to a folder elsewhere: never followed
    OUT6 = os.path.join(TMP, "elsewhere on disk")
    os.makedirs(os.path.join(OUT6, "sub"))
    for rel in ("outside.mp3", "sub/deep outside.mp3"):
        open(os.path.join(OUT6, *rel.split("/")), "wb").write(b"\0" * 2048)
    JN = os.path.join(HOME, "Downloads", "elsewhere")
    made_j = subprocess.run(["cmd", "/c", "mklink", "/J", JN, OUT6], capture_output=True).returncode == 0
    STA.AUDIO_HOME, STA.ROOT = HOME, os.path.join(HOME, "Documents", "MyStudio")
    try:
        names_j = [os.path.basename(p) for p, _, _ in STA.audio_files(30, 50)]
    finally:
        STA.ROOT, STA.AUDIO_HOME = keep_root, keep_home
        subprocess.run(["cmd", "/c", "rmdir", JN], capture_output=True)
    ok(made_j and not any("outside" in x for x in names_j) and "newest take.mp3" in names_j and os.path.isfile(os.path.join(OUT6, "outside.mp3")),
       f"a junction in Downloads to another folder is never followed (the folder it points to is left as it was) ({names_j})")

# ================================================================== 7. ESTIMATE
print("7. ESTIMATE: this PC's own pace (its last 5 footage runs), the 1-minute line without an NVIDIA card, a script request")
PJ2 = os.path.join(TMP, "projects-est")
os.makedirs(PJ2)
jobs.PROJ = STA.PROJ = PJ2


def run_file(name, **d):
    os.makedirs(os.path.join(PJ2, name), exist_ok=True)
    json.dump(d, open(os.path.join(PJ2, name, "fetch_run.json"), "w", encoding="utf-8"))


T0 = 1_700_000_000
for i, pace in enumerate((9.0, 3.0, 2.0, 1.5, 1.0, 0.5)):                 # the oldest (9.0) is the 6th: left out
    run_file(f"run{i}", started=T0 + i * 10000, ended=T0 + i * 10000 + int(pace * 60 * 40), beat=T0 + i * 10000 + 5, how="done", n=40,
             done0=0, t0=T0 + i * 10000)
run_file("resumed", started=T0 + 70000, t0=T0 + 80000, done0=100, n=140, ended=T0 + 80000 + 2880, how="done")   # its own 40 shots: 1.2
run_file("small", started=T0 + 90000, ended=T0 + 90000 + 600, how="done", n=10)                               # (< 30 shots)
run_file("stopped", started=T0 + 95000, ended=T0 + 99000, how="stopped", n=200)                               # (not finished)
pace_, runs_ = STA._pace()
ok(runs_ == 5 and abs(pace_ - 1.2) < 1e-6, f"the median of the last 5 finished runs of 30+ shots - a resumed run counted from where it "
                                          f"started counting (1.2, never 1.53 over all 140) -, never a small, stopped or 6th-oldest one "
                                          f"({pace_}, {runs_})")
se = new("--style", "documentary", "--audio", TONE, "--title", "Est")[0]
est = run("estimate", se)[1].strip()
ok(est.startswith("ESTIMATE: about 11 shots (90 s / 8 s)") and "footage about 13 min on this PC (its last 5 videos: 1.2 min a shot)" in est
   and "+ sound about" in est and "a 60-second sample: about 8 shots, about" in est,
   f"the line: shots from the voice-over / the style's shot length, footage from THIS PC's pace, the sound pass, a sample ({est})")
ok("ESTIMATE: about 11 shots" in run("show", se)[1], "show prints the ESTIMATE line too (What I understood)")
# a LONG video on this PC (2026-11-30): show asks the BEFORE YOU PLAN question - the time-savers that fit this member and this video
from studio import suggest as SG7  # noqa: E402
SG7.ROOT, SG7.PROJ = TMP, PJ2
SG7._CACHE.clear()
gem7, px7 = SG7.CHECKS["no_gemini"], SG7.CHECKS["no_proxy"]
SG7.CHECKS["no_gemini"] = lambda c: False
SG7.CHECKS["no_proxy"] = lambda c: True
short7 = run("show", se)[1]
j7 = job(se)
json.dump(dict(j7, audio_seconds=1500.0), open(os.path.join(PJ2, se, "job.json"), "w", encoding="utf-8"))
SG7._CACHE.clear()
sh7, mins7 = STA.footage_est(se, job(se))
long7 = run("show", se)[1]
ok("BEFORE YOU PLAN" not in short7 and (sh7, round(mins7)) == (188, 226) and "BEFORE YOU PLAN" in long7 and "needs about 3.8 h of footage search on your PC" in long7
   and f"python -m app.status image-first {se} on" not in long7 and "Download my footage on several lanes" in long7 and "Add my free Gemini key" not in long7
   and "more photos for a long video" in long7,
   f"a 25-minute voice-over here = about {sh7} shots, about {round(mins7)} min of footage: show asks the one question before the plan (download lanes - "
   "this PC has a Gemini key; more photos is no question any more: on by itself, said in the head); a 90-second video gets no question")
ok(f"MORE PHOTOS: on by itself for this video (its footage would take about 3.8 h on this PC) - stills with a slow move where the line "
   f"allows; back to clips: python -m app.status image-first {se} off" in long7 and "MORE PHOTOS" not in short7
   and "image_first" not in job(se)["options"],
   "(2026-12-01, the brain) never chosen + a long video: show says more photos are on by itself, with the member's way back - nothing "
   "is written before the plan (the planner records it); a short video: no line")
# at a video's START (2026-11-30): a member who never opened the Editor window is asked ONCE whether they want to watch it there
ok("BEFORE YOU START" in short7 and "Want to watch this video come together on a timeline while I make it?" in short7 and f"python -m app.editor open {se} " in short7
   and "No, just make it" in short7 and "BEFORE YOU START" not in long7 and "EDITOR: this member" not in short7 + long7,
   "show asks it under the ESTIMATE of a waiting request (never next to a BEFORE YOU PLAN question: ONE question)")
real_proj7 = SG7.PROJ
SG7.PROJ = os.path.join(TMP, "another-studio")
other7 = run("show", se)[1]
SG7.PROJ = real_proj7
ok("BEFORE YOU" not in other7 and not os.path.exists(os.path.join(TMP, "another-studio")),
   "a self-test's own projects folder never reads or writes the member's ledger of suggestions: no question from it")
sm7 = new("--style", "documentary", "--audio", TONE, "--title", "Start sample", "--sample", "60")[0]
ok(sm7 and "BEFORE YOU START" not in run("show", sm7)[1], "a 60-second sample gets no such question (a first video stays simple)")
se8 = new("--style", "documentary", "--audio", TONE, "--title", "Est two")[0]
ask8 = run("show", se8)[1]                                  # (the question, then their yes to it)
SG7.said("editor_window", "yes")
SG7._CACHE.clear()
yes7 = run("show", se)[1]
yes8 = run("show", se8)[1]
ok("BEFORE YOU START" in ask8 and f"EDITOR: this member watches their videos in the Editor window (their yes) - open it for this one too" in yes8 and f"python -m app.editor open {se8} " in yes8
   and "BEFORE YOU START" not in yes8 and "BEFORE YOU PLAN" in yes7 and f"python -m app.editor open {se} " in yes7,
   "after their yes: every next video's show says to open the Editor window for it too - next to a long video's question as well")
SG7.said("editor_window", "no")
SG7._CACHE.clear()
no8 = run("show", se8)[1]
ok("EDITOR: this member" not in no8 and "BEFORE YOU START" not in no8, "a no ends it: no line, and the question is not asked again")
c7, o7 = run("image-first", se, "on")
on7 = job(se)["options"].get("image_first")
again7 = run("show", se)[1]
c7b, _ = run("image-first", se, "off")
off7 = job(se)["options"].get("image_first") is False
offshow7 = run("show", se)[1]
open(os.path.join(PJ2, se, "plan.json"), "w").write("{}")
c7c, o7c = run("image-first", se, "on")
os.remove(os.path.join(PJ2, se, "plan.json"))
ok(c7 == 0 and on7 is True and "image-first is ON" in o7 and "IMAGE-FIRST: on" in again7 and "MORE PHOTOS" not in again7
   and f"image-first {se} on" not in again7 and c7b == 0 and off7 and "MORE PHOTOS" not in offshow7 and "IMAGE-FIRST" not in offshow7
   and c7c != 0 and "planned already" in o7c and job(se)["options"].get("image_first") is False,
   "their yes: app.status image-first <slug> on turns it on for THAT waiting request (show then says IMAGE-FIRST: on); off is kept as "
   "their no (2026-12-01: never turned on by itself then - no MORE PHOTOS line on this long video); a request whose shots are planned "
   "already is refused with the way to do it")
json.dump(j7, open(os.path.join(PJ2, se, "job.json"), "w", encoding="utf-8"))
SG7.CHECKS["no_gemini"], SG7.CHECKS["no_proxy"] = gem7, px7
for f7 in (os.path.join(PJ2, ".suggest.json"),):
    if os.path.exists(f7):
        os.remove(f7)
for d in os.listdir(PJ2):
    if d != se:
        shutil.rmtree(os.path.join(PJ2, d))
est2 = run("estimate", se)[1].strip()
ok("about 1 minute a shot without an NVIDIA card - nothing measured on this PC yet" in est2 and "footage about 11 min" in est2,
   f"no footage run measured and no NVIDIA card: the 1-minute rule, said as such ({est2})")
STA._nvidia = lambda: True
try:
    est3 = run("estimate", se)[1].strip()
finally:
    STA._nvidia = lambda: False
ok("footage: no pace measured on this PC yet" in est3 and "min a shot" not in est3 and "8 shots," not in est3,
   f"an NVIDIA PC with nothing measured: no invented number ({est3})")
ss = new("--style", "documentary", "--script", LONG, "--voice", "en-US-AndrewNeural", "--sfx", "off")[0]
est4 = run("estimate", ss)[1].strip()
ok("(3 min - a script of 480 words / 8 s)" in est4 and "about 24 shots" in est4 and "sound" not in est4,
   f"a script request: its words at 150 a minute; Without sound effects: no sound pass ({est4})")
dj = job(se)
dj["stages"]["render"].update(started=1000.0, ended=1000.0 + 90 * 2.0)            # this PC rendered 90 s in 3 min (2 min a minute)
dj["status"] = "done"
json.dump(dj, open(os.path.join(PJ2, se, "job.json"), "w", encoding="utf-8"))
ok(abs((STA._render_rate() or 0) - 2.0) < 1e-6 and "+ render about 6 min" in run("estimate", ss)[1],
   "a finished video here that recorded its render time: the render is added (minutes per minute of video)")
os.makedirs(os.path.join(PJ2, "odd-render"))
json.dump({"status": "done", "audio_seconds": 90, "stages": {"render": "done"}},
          open(os.path.join(PJ2, "odd-render", "job.json"), "w", encoding="utf-8"))
sc = new("--style", "documentary", "--script", LONG, "--voice", "en-US-AndrewNeural")[0]
open(os.path.join(PJ2, sc, "script.txt"), "wb").write(("Caf\u00e9 au bord du port, la nuit. " * 60).encode("cp1252"))
try:
    code7a, est7a = run("estimate", sc)
    code7b, est7b = run("estimate", se)
except Exception as e:                                 # noqa: BLE001 - the bug: a traceback
    code7a, est7a, code7b, est7b = 1, repr(e), 1, ""
ok(code7a == 0 and est7a.startswith("ESTIMATE: about") and code7b == 0 and est7b.startswith("ESTIMATE: about"),
   f"estimate never crashes: a cp1252 script.txt and a done job.json whose render stage is not a dict ({est7a.strip()[:90]})")
CN = os.path.join(TMP, "chinese script.txt")
open(CN, "w", encoding="utf-8").write("\u6e2f\u53e3\u7684\u591c\u665a\u5f88\u5b89\u9759\u3002" * 400)
scn = new("--style", "documentary", "--script", CN, "--voice", "en-US-AndrewNeural", "--sfx", "off")[0]
est9 = run("estimate", scn)[1].strip()
m9 = re.search(r"\((\d+) min - a script of 3,600 characters / 8 s\)", est9)
TINY = os.path.join(TMP, "tiny script.txt")
open(TINY, "w", encoding="utf-8").write("Hello there.")
est9b = run("estimate", new("--style", "documentary", "--script", TINY, "--voice", "en-US-AndrewNeural", "--sfx", "off")[0])[1]
ok(m9 and 12 <= int(m9.group(1)) <= 15 and "about 1 shot (" in est9b,
   f"a script without spaces counts its characters (about 4.5 a second), never '1 words / 0 s'; '1 shot' in the singular ({est9})")
from studio import styles as SY, plan_gemini as PG  # noqa: E402
keep_get = SY.get
bad10 = []
with contextlib.redirect_stdout(io.StringIO()):
    CAT10 = SY.available()                             # (every catalog style: the base list + the style packs - the review's 31)
for st_ in CAT10:
    want = sum(PG.shot_len(SY.get(st_["id"]))) / 2.0
    if abs(STA._shot_s(st_["id"])[0] - want) > 1e-9:
        bad10.append(st_["id"])
try:
    for v in ("3-5 s", "5-3", "0-4", "6-10s", "2.5-4", None):
        SY.get = lambda sid, v=v: {"shot_len": v}
        if abs(STA._shot_s("x")[0] - sum(PG.shot_len({"shot_len": v})) / 2.0) > 1e-9:
            bad10.append(repr(v))
finally:
    SY.get = keep_get
ok(not bad10 and STA._shot_s(None) == (6.0, False) and len(CAT10) >= len(SY.STYLES) > 0,
   f"the ESTIMATE's shot length is the planner's (studio/plan_gemini.py shot_len) for all {len(CAT10)} catalog styles, no style "
   f"(4-8 s: 6 s) and '3-5 s', '5-3', '0-4', '6-10s' ({bad10})")
PJ3 = os.path.join(TMP, "projects-pace")
os.makedirs(PJ3)
jobs.PROJ = STA.PROJ = PJ3


def run_file3(name, **d):
    os.makedirs(os.path.join(PJ3, name), exist_ok=True)
    json.dump(d, open(os.path.join(PJ3, name, "fetch_run.json"), "w", encoding="utf-8"))


for name, d in (("p1", dict(started=T0, ended=T0 + 40 * 60, how="done", n=40)),
                ("p2", dict(started=T0 + 5000, t0=T0 + 6000, done0=100, n=140, ended=T0 + 6000 + int(40 * 1.5 * 60), how="done")),
                ("p3", dict(started=T0 + 20000, ended=T0 + 20000 + int(45 * 2.0 * 60), how="done", n=45))):
    run_file3(name, **d)
pace3 = STA._pace()
run_file3("p4", started=T0 + 30000, t0=T0 + 31000, done0=198, n=200, ended=T0 + 31000 + 400, how="done")   # a resume of 2 shots
pace4 = STA._pace()
ok(pace3 == (1.5, 3) and pace4 == (1.5, 3),
   f"a resumed run that measured fewer than 30 shots itself is left out (the floor on n - done0, not n) ({pace3}, {pace4})")
# (2026-11-30) the tool's own probe projects never count; a video with recorded runs counts by its biggest finished run - on its
# WORKING seconds - also when its last run was a redo of 2 shots
for name in ("zz-probe-a", "zz_probe_b", "_scratch", ".hidden"):
    run_file3(name, started=T0 + 40000, ended=T0 + 40000 + 48, how="done", n=40)                           # 0.02 min a shot
pace5 = STA._pace()
from studio import footage as FP7  # noqa: E402
os.makedirs(os.path.join(PJ3, "rec"))
with open(os.path.join(PJ3, "rec", FP7.TIMES_FILE), "w", encoding="utf-8") as fh7:
    for row7 in (dict(what="fetch", started=T0 + 50000, ended=T0 + 50000 + 30000, active=40 * 3.0 * 60, how="done", n=40, done0=0),
                 dict(what="redo of shot(s) 3,4", started=T0 + 90000, ended=T0 + 90060, active=60, how="done", n=2, done0=0),
                 "not json"):
        fh7.write((row7 if isinstance(row7, str) else json.dumps(row7)) + "\n")
run_file3("rec", started=T0 + 90000, ended=T0 + 90060, how="done", n=2, what="redo of shot(s) 3,4")       # (its last run: the redo)
pace6 = STA._pace()
ok(pace5 == (1.5, 3) and pace6 == (1.75, 4),
   f"probe projects (zz-, zz_, _, .) are never a video's pace; a video with recorded runs counts by its first fetch on its working "
   f"seconds (3.0 min a shot - not the 12.5 its clock shows across a night asleep), its last run being a 2-shot redo ({pace5}, {pace6})")
jobs.PROJ = STA.PROJ = PJ2
s12 = new("--style", "documentary", "--audio", TONE, "--title", "Under way")[0]
j12 = job(s12)
j12["status"] = "running"
json.dump(j12, open(os.path.join(PJ2, s12, "job.json"), "w", encoding="utf-8"))
ok("ESTIMATE:" not in run("show", s12)[1] and run("estimate", s12)[1].startswith("ESTIMATE: about"),
   "show prints the ESTIMATE only while the request waits (one under way: `check` says what is left); `estimate` still answers")

# ================================================================== 8. done prints the CHAPTERS line
print("8. done prints the CHAPTERS line (the delivery mention travels with the command)")
from studio import chapters as CHM  # noqa: E402
keep_w = CHM.write
CHM.write = lambda slug, titles=None, say=print: {"text": "0:00 Start\n1:10 The night\n2:30 Morning", "chapters": [1, 2, 3]}
try:
    out_d = run("done", ss, f"{ss}/out/{ss}.mp4")[1]
finally:
    CHM.write = keep_w
ok("CHAPTERS: out/CHAPTERS.txt (3 chapters) - mention it when delivering (page: My videos -> Copy chapters)" in out_d
   and job(ss)["status"] == "done", "done: CHAPTERS: out/CHAPTERS.txt (N chapters) + where the page copies them")
CHM.write = lambda slug, titles=None, say=print: {"text": "", "chapters": [], "why": "too short"}
try:
    out_d2 = run("done", se, f"{se}/out/{se}.mp4")[1]
finally:
    CHM.write = keep_w
ok("CHAPTERS:" not in out_d2, "no chapters made: no CHAPTERS line")

# ================================================================== 9. What's new: the chat-first entry (B6)
print("9. What's new: the chat-first entry - a feature under the end screen's, in plain words")
wn9 = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
ids9 = [e_.get("id") for e_ in wn9]
e9 = next((e_ for e_ in wn9 if e_.get("id") == "2026-11-26-chat-first"), {})
tx9 = json.dumps(e9, ensure_ascii=False)
fix9 = next((i_ for i_, e_ in enumerate(wn9) if str(e_.get("title", "")).startswith(("Fix:", "Fixes:"))), len(wn9))
ok(ids9.count("2026-11-26-chat-first") == 1 and "2026-11-26-end-screen" in ids9
   and ids9.index("2026-11-26-end-screen") < ids9.index("2026-11-26-chat-first") < fix9
   and e9.get("date") == "2026-11-26" and not str(e9.get("title", "")).startswith(("Fix:", "Fixes:", "V5", "V6"))
   and len(e9.get("items") or []) >= 3 and "make me a video from my voice-over" in str(e9.get("try", "")),
   "What's new: ONE 2026-11-26-chat-first entry, a feature under the end screen's and above the first Fix, with its items and "
   f"a try line (make me a video from my voice-over) {ids9[:8]}")
ok(all(w in tx9 for w in ("buttons", "on your PC", "exact spot", "walk you through the studio", "Smart finder",
                          "community library", "Reaper Intelligence", "Your channel", "once"))
   and not any(x in tx9 for x in (".py", "studio.", "/api/", "--", "python", "app.open", "app.status", "gta_ui")),
   "... in plain words: the request in the chat with buttons, the time on this PC, the exact spot on the page, the walk through "
   "the studio, everything that is on used by itself, a one-time choice asked once - no file, command or switch name")

# ================================================================== 10. My videos' Resume (2026-11-27, the owner's fix)
print("10. My videos' Resume: a stopped page request carries on; a chat request, another desk's and an Autopilot video are refused")
jobs.PROJ = STA.PROJ = PJ
st10, j10 = page({"style": "documentary", "title": "Resume from the chat", "format": "long", "auto": "on"}, AUD)
jid_chat = j10.get("id")
ok(st10 == 200 and jid_chat in jobs.JOBS and jobs.JOBS[jid_chat]["options"].get("runner") == "claude",
   "HOME's Send makes a request the chat carries on (runner claude)")


def stopped(name, status="error", kind=None, **opts):
    """a request in the studio's memory as My videos' card gets it: its footage step failed, the steps before it are done"""
    jid, slug = "rz" + name, "resume-" + name
    os.makedirs(os.path.join(PJ, slug), exist_ok=True)
    jobs.JOBS[jid] = {"id": jid, "slug": slug, "title": name, "created": time.time(), "status": status, "stage": "fetch",
                      "options": dict(opts), "error": "Footage search failed", **({"kind": kind} if kind else {}),
                      "stages": {k: {"label": lb, "status": "done" if n_ < 3 else "error" if k == "fetch" else "pending", "pct": 0,
                                     "detail": ""} for n_, (k, lb) in enumerate(jobs.STAGES)}}
    return jid


def press_resume(jid):
    """the card's Resume: POST /api/jobs/<id>/resume -> (status, its JSON)"""
    r = c.post(f"/api/jobs/{jid}/resume", headers=H)
    return r.status_code, r.get_json(silent=True) or {}


QUEUED = []
keep_enq = jobs.enqueue
jobs.enqueue = lambda jid: QUEUED.append(jid)          # (never the real pipeline here: what Resume queues is only recorded)
try:
    jobs.JOBS[jid_chat]["status"] = "error"
    jobs.JOBS[jid_chat]["stages"]["fetch"]["status"] = "error"
    for what, jid, code in (("a request made in the chat (HOME's Send)", jid_chat, "chat"),
                            ("another desk's request (a podcast)", stopped("pod", kind="podcast", runner="claude"), "chat"),
                            ("another desk's request with no runner", stopped("sho", kind="shorts"), "chat"),
                            ("an Autopilot render", stopped("ap1", runner="autopilot", autopilot="r_ap1", auto_approve=True), "autopilot"),
                            ("an Autopilot video the console makes", stopped("ap2", runner="claude", autopilot="r_ap2"), "autopilot"),
                            ("a page request that runs", stopped("run", status="running"), "not_stopped"),
                            ("a page request that is done", stopped("done", status="done"), "not_stopped")):
        before = json.dumps(jobs.JOBS[jid], sort_keys=True, default=str)
        st_, d_ = press_resume(jid)
        ok(st_ == 409 and d_.get("code") == code and d_.get("error") and not QUEUED
           and json.dumps(jobs.JOBS[jid], sort_keys=True, default=str) == before,
           f"{what}: Resume is refused - 409, code {code} ({str(d_.get('error'))[:70]}), never queued, the request untouched")
    ok(f"make my video {jobs.JOBS[jid_chat]['slug']}" in str(press_resume(jid_chat)[1].get("error")),
       "...the chat's request: the answer says what to tell Claude (make my video <slug>)")
    jid_e = stopped("err")
    st_e, d_e = press_resume(jid_e)
    se = jobs.JOBS[jid_e]["stages"]
    ok(st_e == 200 and d_e.get("ok") is True and QUEUED == [jid_e] and se["fetch"]["status"] == "pending"
       and [se[k]["status"] for k in ("upload", "transcribe", "plan")] == ["done"] * 3,
       "a page request whose footage step failed (no runner: the studio page runs it): Resume queues it - that step back to "
       "pending, the steps that are done kept (the pipeline skips them)")
    QUEUED.clear()
    jid_i = stopped("int", status="interrupted")
    jobs.JOBS[jid_i]["stages"]["fetch"]["status"] = "running"         # (a studio restart cut it off in its footage step)
    st_i = press_resume(jid_i)[0]
    jid_x = stopped("cnl", status="cancelled")
    st_x = press_resume(jid_x)[0]
    ok(st_i == 200 and st_x == 200 and QUEUED == [jid_i, jid_x] and jobs.JOBS[jid_i]["stages"]["fetch"]["status"] == "pending",
       "an interrupted page request (its running step back to pending) and a cancelled one: Resume queues them")
    QUEUED.clear()
    ok(c.post("/api/jobs/rznosuch/resume", headers=H).status_code == 404 and not QUEUED, "a request that is not there: 404")
finally:
    jobs.enqueue = keep_enq
ok("resume" in server.WORK and "resume" not in server.OPEN,
   "Resume is still new work that the 48-hour update rule stops (WORK) - no new route")
IDX10 = open(os.path.join(ROOT, "app", "static", "index.html"), encoding="utf-8").read()
r0 = IDX10.index("function render(j){")
rb10 = IDX10[r0:IDX10.index("\n}\n", r0)]
ok("const ag=vidAgain(j);" in rb10 and rb10.count('th("idx.vids.resume")') == 1 and "/resume" not in rb10
   and re.search(r'if\(ag==="resume"\)h\+=`[^`]*onclick="vidResume\(this,\$\{js\(j\.id\)\}\)">\$\{th\("idx\.vids\.resume"\)\}</button>',
                 rb10)
   and re.search(r'else if\(ag\)h\+=`[^`]*\$\{ag==="ap"\?th\("idx\.vids\.ap_try_again_html"\):th\("idx\.vids\.ap_self"\)\}', rb10),
   "My videos' card (index.html render): the Resume button only where vidAgain says resume, Autopilot's lines where it says ap / "
   "ap_self")


def js_fn(src, head):
    """a page function's source, from its head to its closing brace"""
    i, d = src.index(head), 0
    for k in range(src.index("{", i), len(src)):
        d += {"{": 1, "}": -1}.get(src[k], 0)
        if d == 0:
            return src[i:k + 1]
    return ""


CASES10 = [({"status": "error", "options": {}}, "resume"), ({"status": "interrupted", "options": {}}, "resume"),
           ({"status": "cancelled", "options": {}}, "resume"), ({"status": "error", "options": None}, "resume"),
           ({"status": "running", "options": {}}, ""), ({"status": "done", "options": {}}, ""),
           ({"status": "queued", "options": {}}, ""), ({"status": "error", "options": {"runner": "claude"}}, ""),
           ({"status": "waiting", "options": {"runner": "claude"}}, ""), ({"status": "interrupted", "options": {"runner": "claude"}}, ""),
           ({"status": "error", "kind": "podcast", "options": {"runner": "claude"}}, ""),
           ({"status": "error", "kind": "shorts", "options": {}}, ""),
           ({"status": "error", "options": {"runner": "autopilot", "autopilot": "r1"}}, "ap"),
           ({"status": "cancelled", "options": {"runner": "autopilot", "autopilot": "r1"}}, "ap"),
           ({"status": "error", "options": {"runner": "claude", "autopilot": "r2"}}, "ap"),
           ({"status": "error", "kind": "shorts", "options": {"runner": "claude", "autopilot": "r3"}}, "ap"),
           ({"status": "interrupted", "options": {"runner": "autopilot", "autopilot": "r1"}}, "ap_self"),
           ({"status": "interrupted", "options": {"runner": "claude", "autopilot": "r2"}}, ""),
           ({"status": "running", "options": {"runner": "autopilot", "autopilot": "r1"}}, "")]
node10 = shutil.which("node")
ok(bool(node10), "node is installed (the card's choice is run in node)")
h10 = os.path.join(TMP, "vidagain.js")
with open(h10, "w", encoding="utf-8") as fh10:
    fh10.write(js_fn(IDX10, "function vidAgain(j){") + "\nconsole.log(JSON.stringify(" + json.dumps([c_ for c_, _ in CASES10])
               + ".map(vidAgain)));\n")
r10 = subprocess.run([node10, h10], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
try:
    got10 = json.loads(r10.stdout.strip().splitlines()[-1])
except (ValueError, IndexError):
    got10 = None
ok(got10 == [w for _, w in CASES10],
   "the card's choice (index.html vidAgain, run in node): Resume only for a stopped request the page makes itself; Autopilot's Try "
   "again for a stopped Autopilot video, 'Autopilot carries it on' for its interrupted render; nothing for a chat request, another "
   f"desk's or one that has not stopped ({got10} | {r10.stderr.strip()[-200:]})")
srv10 = open(os.path.join(ROOT, "app", "server.py"), encoding="utf-8").read()
rr10 = srv10[srv10.index('@app.post("/api/jobs/<jid>/resume")'):srv10.index('@app.get("/api/clipstyles")')]
m10 = re.search(r"const RESUME_CODES=\[([^\]]*)\]", IDX10)
vr10 = js_fn(IDX10, "async function vidResume(b,id){")
ok(sorted(set(re.findall(r'code="(\w+)"', rr10))) == sorted(re.findall(r'"(\w+)"', m10.group(1) if m10 else ""))
   == ["autopilot", "chat", "not_stopped"]
   and 'fetch(`/api/jobs/${encodeURIComponent(id)}/resume`,{method:"POST"})' in vr10 and "idx.vids.resume_code.${j.code}" in vr10
   and "say(" in vr10 and vr10.rstrip("}").endswith("refresh();"),
   "the card's Resume posts /api/jobs/<id>/resume; each refusal code of the server is said in the member's language "
   "(idx.vids.resume_code.*), then the card is drawn again")
L10 = {lg: json.load(open(os.path.join(ROOT, "app", "static", "i18n", f"{lg}.json"), encoding="utf-8"))
       for lg in ("en", "de", "es", "pt-BR", "fr", "nl", "ar")}
K10 = ["idx.vids.resume", "idx.vids.ap_try_again_html", "idx.vids.ap_self"] + [f"idx.vids.resume_code.{k}" for k in
                                                                                ("chat", "autopilot", "not_stopped", "failed")]
miss10 = [f"{lg}:{k}" for lg, d in L10.items() for k in K10 if not str(d.get(k) or "").strip()]
ok(not miss10 and all(d["idx.vids.resume"] == d["live.btn.resume"] and d["common.try_again"] in d["idx.vids.ap_try_again_html"]
                      and "goIdea('#autopilot')" in d["idx.vids.ap_try_again_html"] and "Autopilot" in d["idx.vids.ap_self"]
                      for d in L10.values()),
   "the 7 language files: the button (the studio's own word for Resume), Autopilot's two lines - the first names Try again as "
   f"Autopilot's card does and opens Autopilot - and the refusals {miss10[:4] or ''}")
W10 = [({"options": {}}, "press Resume"), ({}, "press Resume"),
       ({"options": {"runner": "claude"}}, "ask Claude to carry on with your video"),
       ({"kind": "podcast", "options": {}}, "ask Claude to carry on with your video"),
       ({"options": {"runner": "autopilot", "autopilot": "r1"}}, "press Try again on its card in Autopilot"),
       ({"options": {"runner": "claude", "autopilot": "r2"}}, "press Try again on its card in Autopilot")]
src10 = open(os.path.join(ROOT, "app", "jobs.py"), encoding="utf-8").read()
ok([jobs.resume_words(j_) for j_, _ in W10] == [w for _, w in W10] and src10.count("press Resume") == 1,
   "app/jobs.py: every stop's carry-on words come from resume_words - Resume for a page request, Try again on its Autopilot "
   "card for an Autopilot video, the chat for a request made there (no other 'press Resume' left in the file)")
from studio import render_parts as RP10, cardgate as CG10  # noqa: E402
keep_vp = RP10.voice_problems
RP10.voice_problems = lambda slug, parts, done="nothing was joined", rebuilt=(): (
    f"part 2 holds another moment of the voice-over - {done}. Render the video again in full - its parts are cut again: "
    f"python -m studio.render_parts {slug}")
said10 = []
try:
    for j_, w in W10:
        jv = dict(j_, id="rzvoice", slug="resume-voice", stages={"build": {"status": "done"}, "render": {"status": "done"}})
        try:
            jobs._voice_stop(jv, 2)
            said10.append("no stop")
        except RuntimeError as e:
            said10.append("ok" if str(e).endswith(": " + w) and "render_parts" not in str(e)
                          and jv["stages"]["build"]["status"] == jv["stages"]["render"]["status"] == "pending" else str(e)[-120:])
finally:
    RP10.voice_problems = keep_vp
ok(said10 == ["ok"] * len(W10),
   f"the page pipeline's voice stop (app/jobs.py _voice_stop) ends with THAT request's words, build + render back to pending {said10}")
msg10 = CG10.message("resume-cg", {"hard": [{"part": 1, "id": 3, "words": "the harbour at dawn", "why": "placeholder"}], "warn": []})
ok("press Resume on its card" in msg10 and "(an Autopilot video: Try again on its card in Autopilot)" in msg10,
   "the card gate's refusal (studio/cardgate.py): a video the studio page makes - Resume on its card; an Autopilot video - Try "
   "again on its card in Autopilot")
st10s = open(os.path.join(ROOT, "app", "status.py"), encoding="utf-8").read()
i10 = st10s.index('V["page"] = (')
pg10 = st10s[i10:st10s.index("procs = _procs(slug)", i10)]
ok("Resume on its card" not in pg10 and '"interrupted" else' in pg10 and "resumes it by itself" in pg10
   and "Try again on its card in Autopilot" in pg10,
   "app.status check of an Autopilot video: interrupted - the studio resumes it by itself; stopped - Try again on its card in "
   "Autopilot (an Autopilot card has no Resume)")
for jid in [k for k in jobs.JOBS if k.startswith("rz")] + [jid_chat]:
    jobs.JOBS.pop(jid, None)

shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)")
