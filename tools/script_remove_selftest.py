"""Script Reaper "Remove" self-test: a saved SCRIPT's Remove button - studio/scripter.py (script_usage, remove_script, restore_script,
removed_scripts, `remove-script` / `restore-script` / `removed`), app/scripts_api.py (the usage + remove routes), the page - and the
format's Remove it mirrors. No network, no claude, nothing written outside a temp folder (YTA_SCRIPT_LAB = its script_lab, a temp
projects folder, a temp Channel Autopilot folder; the console runs read nothing else of this PC but its projects/ list).

  .venv\\Scripts\\python.exe tools\\script_remove_selftest.py     -> "ALL OK (N checks)" or the first failed check

1. A duplicate pair (a writer saved one script twice: ids <sid> and <sid>-2): removing one moves its WHOLE folder (the script, an
   earlier version, meta, script.txt, the thumbnail prompt) to script_lab/removed/scripts/<sid> - gone from the list, removed.json
   says when; the other copy stays byte for byte; usage names the other copy (the box says only this one goes).
2. Refused while in use, nothing moved - each reason, exact ids only ("<sid>-2" never holds "<sid>"): a tweak / similar / translate /
   description request waiting or being written (done / error = free); its voice-over being made (the page's voice thread, a moving
   voice_status - one a dead voice job left long ago holds nothing); a My videos request made from it that is not finished (to-video,
   a Shorts / Stickman Studio request, an older request that names it only in its notes; done / error / cancelled = free; a
   shorts-engine project carries its own copy); a Channel Autopilot run in the making (ready / failed = free; a run whose script was
   saved a moment ago holds it too); two reasons at once in their order.
3. restore-script brings it back (the voice-over too, every file as it was, removed.json gone); refused when a script with that id is
   on the list again (both stay); a second removal of one id keeps both copies (<sid>~<time>), restore takes the newest; a new script
   never gets the id of a removed one (_fresh); unknown / odd ids are refused.
4. A file held open (Windows): "locked" - nothing moved, nothing half-copied; it moves once the file is closed.
5. After a removal: voice / to-video refuse the id before writing anything (no meta.json alone = no blank card, no blocked restore);
   a failed Autopilot video whose script was removed: Try again says to restore it first, a voice step fails with that reason (no
   voice-over loop); after the restore Try again works.
6. The console in plain words (remove-script / restore-script / removed with both kinds / busy / exists / unknown / usage); the page
   API (GET usage, POST remove: 200 / 409 busy + why / 404; the voice-over and video routes of a removed script; the overview); the
   page (a Remove button on every script card -> usage -> the "are you sure" box naming the script -> POST remove, every text in
   en.json and the 6 other languages).
7. The format's Remove (the same removed/ folder) still works beside it."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import json, os, shutil, socket, subprocess, sys, tempfile, threading, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="yta_script_remove_selftest_")
LAB = os.path.join(TMP, "script_lab")
PROJ = os.path.join(TMP, "projects"); os.makedirs(PROJ)
os.environ["YTA_SCRIPT_LAB"] = LAB                                     # before studio.scripter is imported: every script lives here
os.environ["YTA_AUTOPILOT_DIR"] = os.path.join(TMP, "autopilot")       # Channel Autopilot's runs of this test
os.environ["YTA_NO_AUTOPILOT"] = "1"


def _no_net(*a, **k):
    raise RuntimeError("a network call in the script remove selftest")


socket.socket.connect = _no_net                                        # removing a script is files only
socket.socket.connect_ex = _no_net
socket.create_connection = _no_net
socket.getaddrinfo = _no_net

from studio import scripter as SC, autopilot as AP                    # noqa: E402
from app import jobs, reqtool as R                                     # noqa: E402
SC.ROOT = TMP                                                          # the Script Reaper's videos: projects/<slug> under the temp folder
jobs.PROJ = R.PROJ = PROJ

N = [0]
LANGS = ("de", "es", "pt-BR", "fr", "nl", "ar")
KEYS = ("scripts.scr.remove_title", "scripts.scr.remove_text", "scripts.scr.remove_saved", "scripts.scr.remove_copies",
        "scripts.scr.remove_ok", "scripts.scr.remove_busy_request", "scripts.scr.remove_busy_voice", "scripts.scr.remove_busy_video",
        "scripts.scr.remove_busy_autopilot", "scripts.scr.remove_locked", "scripts.toast.script_removed")


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")


def cli(*args):
    """the real command line, in its own process, on the temp script_lab + Autopilot folder -> (exit code, stdout + stderr)"""
    env = dict(os.environ, YTA_SCRIPT_LAB=LAB, PYTHONIOENCODING="utf-8")
    p = subprocess.run([sys.executable, "-m", "studio.scripter", *args], cwd=ROOT, env=env, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=120)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def make_script(sid, title, voiced=False, meta=None, created=None):
    """a saved script the way scripter.save() leaves it (+ an earlier version, script.txt, a thumbnail prompt; voiced = the
    voice-over and its word times) - placeholder words only"""
    d = SC.D("scripts", sid); os.makedirs(d, exist_ok=True)
    md = (f"# {title}\nTITLES: One | Two | Three\nTHUMBNAIL: \"TWO WORDS\" | a hook | a ship at sea | circle: the hull\nLENGTH: 1 min, 20 words\n"
          "## SCRIPT\nThe ship left the harbour at dawn. Nobody on board knew what the sea would do that day.\n"
          "## BEATS\n0:00 | hook | open loop | the harbour\n## SOURCES TO CHECK\n- [ ] the harbour | placeholder\n")
    open(os.path.join(d, "script.md"), "w", encoding="utf-8").write(md)
    open(os.path.join(d, "script.v3.md"), "w", encoding="utf-8").write(md.replace("dawn", "noon"))   # the version an edit kept
    open(os.path.join(d, "script.txt"), "w", encoding="utf-8").write("The ship left the harbour at dawn.\n")
    open(os.path.join(d, "thumbnail_prompt.txt"), "w", encoding="utf-8").write("a placeholder thumbnail prompt\n")
    m = {"title": title, "kind": "write", "catalog": "cat-test", "words": 20, "created": created or time.time()}
    m.update(meta or {})
    if voiced:
        open(os.path.join(d, "voice.mp3"), "wb").write(b"ID3" + os.urandom(64))
        SC._w(os.path.join(d, "voice.words.json"), {"audio": os.path.join(d, "voice.mp3"), "duration": 3.0, "words": []})
        m.update(voice="edge-tts", voice_label="AI voice: placeholder", voice_pick="en-GB-RyanNeural")
    SC._w(os.path.join(d, "meta.json"), m)
    return d


def snap(d):
    """{relative path: bytes} of every file in a folder"""
    out = {}
    for base, _dirs, files in os.walk(d):
        for f in files:
            p = os.path.join(base, f)
            out[os.path.relpath(p, d).replace("\\", "/")] = open(p, "rb").read()
    return out


def listed(sid):
    return sid in [s["id"] for s in SC.scripts()]


def refused(sid, why, what):
    """remove_script(sid) must say busy with exactly these reasons, and leave the script where it is"""
    before = snap(SC.D("scripts", sid))
    try:
        SC.remove_script(sid)
    except SC.ScriptError as e:
        ok(e.code == "busy" and e.info.get("why") == why and snap(SC.D("scripts", sid)) == before and listed(sid)
           and not SC._removed_script(sid), what)
        return e
    ok(False, what + " (it was removed)")


def free(sid, what):
    ok(SC.script_usage(sid)["busy"] == [], what)


def job_status(slug, st):
    p = os.path.join(PROJ, slug, "job.json")
    j = SC._j(p); j["status"] = st; SC._w(p, j)


try:
    SC._w(SC.D("catalogs", "cat-test", "catalog.json"), {"name": "Hidden Limit Exposé", "niche": "boats", "topic_ideas": []})
    A = "11070930-why-ships-sink-in-calm-water"                        # a writer saved the same script twice in one minute
    B = A + "-2"
    TITLE = "Why Ships Sink in Calm Water"
    make_script(A, TITLE, created=time.time() - 60)
    make_script(B, TITLE, voiced=True, created=time.time() - 30)
    C = "11070931-the-storm-that-sank-a-fleet"                         # the requests / voice / videos / Autopilot tests
    make_script(C, "The Storm That Sank a Fleet", voiced=True)

    print("1. a duplicate pair: remove one copy")
    u = SC.script_usage(A)
    ok(u["busy"] == [] and u["copies"] == [B] and u["voice"] is False and u["requests"] == u["videos"] == u["autopilot"] == [],
       "usage: nothing holds it; the other copy with the same title is named (copies)")
    a0, b0 = snap(SC.D("scripts", A)), snap(SC.D("scripts", B))
    r = SC.remove_script(A)
    kept = SC.D("removed", "scripts", A)
    ok(not os.path.exists(SC.D("scripts", A)) and not listed(A), "removed: its folder left script_lab/scripts and the list")
    ok(r["kept_in"] == kept and r["title"] == TITLE and os.path.isdir(kept), "...it is kept in script_lab/removed/scripts/<sid>")
    a1 = snap(kept); note = json.loads(a1.pop("removed.json", b"{}"))
    ok(a1 == a0, "...every file moved with it, byte for byte (script.md, the earlier version, meta, script.txt, the thumbnail prompt)")
    ok(note.get("id") == A and note.get("title") == TITLE and time.time() - (note.get("removed") or 0) < 120,
       "...removed.json: its id, title and when")
    ok(snap(SC.D("scripts", B)) == b0 and listed(B), "the other copy (<sid>-2, the voiced one) is untouched, byte for byte, still listed")
    ok(SC.script_usage(B)["copies"] == [], "...and no copy of it is left on the list")

    print("2. refused while the script is in use (nothing moved)")
    for kind, extra in (("tweak", {"notes": "a shorter hook"}), ("similar", {}), ("translate", {"lang": "French"}), ("publish", {})):
        rq = SC.new(kind, script=C, **extra)
        e = refused(C, ["request"], f"a waiting {kind} request on it -> busy 'request'")
        ok(e.info.get("requests") == [rq["id"]], f"...naming that request ({kind})")
        SC.set_status(rq["id"], "running", "Claude is writing", writer={"how": "console", "pid": os.getpid()})
        refused(C, ["request"], f"...and while the {kind} is being written")
        SC.set_status(rq["id"], "done" if kind != "publish" else "error", "finished")
        free(C, f"...free once the {kind} request is {'done' if kind != 'publish' else 'error'}")
    SC.new("tweak", script=C + "-2", notes="x")                         # one id is the other's prefix
    free(C, "a request on '<sid>-2' never holds '<sid>' (exact ids)")
    for r_ in SC.requests():
        if r_["status"] == "waiting":
            SC.set_status(r_["id"], "done", "finished")

    stop = threading.Event()
    other = threading.Thread(target=stop.wait, name=f"scripts-voice-{C}-2", daemon=True); other.start()
    free(C, "the page's voice thread of '<sid>-2' never holds '<sid>'")
    th_ = threading.Thread(target=stop.wait, name=f"scripts-voice-{C}", daemon=True); th_.start()
    refused(C, ["voice"], "the page's voice-over thread for it is running -> busy 'voice'")
    stop.set(); th_.join(5); other.join(5)
    free(C, "...free once the voice-over ended")
    mp = SC.D("scripts", C, "meta.json")
    m = SC._j(mp); m["voice_status"] = "40% speaking"; SC._w(mp, m)
    refused(C, ["voice"], "a voice-over in another process (its voice_status moving: a console voice, Autopilot) -> busy 'voice'")
    old = time.time() - SC.VOICE_FRESH_S - 60
    os.utime(mp, (old, old))
    free(C, "...a voice_status a voice job left long ago (it died) holds nothing")
    m = SC._j(mp); m.pop("voice_status", None); SC._w(mp, m)

    j = SC.to_video(C, "documentary")                                  # the real "Send to the editor": a My videos request
    ok((SC._j(os.path.join(PROJ, j["slug"], "job.json")) or {}).get("options", {}).get("script_id") == C,
       "to-video: the My videos request names its script (options.script_id)")
    e = refused(C, ["video"], "a My videos request made from it is waiting -> busy 'video'")
    ok(e.info.get("videos") == [j["slug"]], "...naming that video")
    for st in ("queued", "running", "review", "interrupted"):
        job_status(j["slug"], st)
        refused(C, ["video"], f"...and while it is {st}")
    for st in ("error", "cancelled", "done"):
        job_status(j["slug"], st)
        free(C, f"...free once it is {st}")
    rq = SC.new("tweak", script=C, notes="more numbers")
    job_status(j["slug"], "running")
    refused(C, ["request", "video"], "two reasons at once: both, in their order (request, then video)")
    SC.set_status(rq["id"], "done", "finished"); job_status(j["slug"], "done")

    S3, ST = "11070932-a-3d-short", "11070933-a-stickman-short"
    make_script(S3, "A 3D Short", voiced=True, meta={"short": True, "engine": "threed", "seconds": 25, "format": "3d"})
    make_script(ST, "A Stickman Short", meta={"short": True, "engine": "stickman", "seconds": 25, "format": "stickman"})
    j3, jst = SC.to_video(S3, "documentary"), SC.to_video(ST, "documentary")
    o3 = SC._j(os.path.join(PROJ, j3["slug"], "job.json"))
    ost = SC._j(os.path.join(PROJ, jst["slug"], "job.json"))
    ok(o3["kind"] == "shorts" and o3["options"]["script_id"] == S3 and SC._j(os.path.join(PROJ, j3["slug"], "target.json"))["script_id"] == S3
       and ost["kind"] == "stickman" and ost["options"]["script_id"] == ST,
       "to-video of a short: the Shorts Studio / Stickman Studio request names its script too")
    refused(S3, ["video"], "a waiting Shorts Studio request made from it -> busy 'video'")
    refused(ST, ["video"], "a waiting Stickman Studio request made from it -> busy 'video'")
    job_status(j3["slug"], "done"); job_status(jst["slug"], "done")
    free(S3, "...free once that short is done")
    OLD = "old-stickman-request"
    SC._w(os.path.join(PROJ, OLD, "job.json"), {"id": "old1", "slug": OLD, "kind": "stickman", "status": "waiting",
                                                "options": {"notes": f"Script Reaper script {ST} (script_lab/scripts/{ST}/script.md)"}})
    SC._w(os.path.join(PROJ, "old-stickman-2", "job.json"), {"id": "old2", "slug": "old-stickman-2", "kind": "stickman", "status": "waiting",
                                                             "options": {"notes": f"Script Reaper script {ST}-2 (script_lab/scripts/{ST}-2/script.md)"}})
    e = refused(ST, ["video"], "an older Stickman request that names the script only in its notes -> busy 'video'")
    ok(e.info.get("videos") == [OLD], "...that one only: a request for '<sid>-2' never holds '<sid>'")
    job_status(OLD, "done"); job_status("old-stickman-2", "done")
    SC._w(os.path.join(PROJ, "plain-short", "target.json"), {"script_id": ST, "seconds": 25})   # `studio.shorts new`: no job.json
    free(ST, "a shorts-engine project made from it (its own script.txt + target.json, no My videos request) holds nothing")

    run = {"id": "ap-run-1", "created": time.time(), "day": "2026-11-07", "stage": "voice", "sid": C, "idea": {"subject": "storms"},
           "voice": "clone:me", "style": "documentary", "render": "page"}
    AP.run_put(run)
    e = refused(C, ["autopilot"], "a Channel Autopilot run making a video from it (voice) -> busy 'autopilot'")
    ok(e.info.get("runs") == ["ap-run-1"], "...naming that run")
    for st in ("render", "sound"):
        AP.run_put(dict(AP.run_get("ap-run-1"), stage=st))
        refused(C, ["autopilot"], f"...and at '{st}'")
    for st in ("ready", "error"):
        AP.run_put(dict(AP.run_get("ap-run-1"), stage=st))
        free(C, f"...free once that video is {st}")
    AP.run_put({"id": "ap-run-2", "created": time.time(), "stage": "voice", "sid": C + "-2", "idea": {"subject": "x"}, "voice": "clone:me"})
    free(C, "a run on '<sid>-2' never holds '<sid>'")
    rq = SC.new("write", catalog="cat-test", topic="storms")
    SC.set_status(rq["id"], "done", "Script ready", {"script": C})
    AP.run_put({"id": "ap-run-3", "created": time.time(), "stage": "script", "script_rid": rq["id"], "idea": {"subject": "storms"},
                "voice": "clone:me"})
    refused(C, ["autopilot"], "a run whose script was saved a moment ago (still at 'script': its next step reads it) -> busy 'autopilot'")
    AP.run_put(dict(AP.run_get("ap-run-3"), stage="ready", sid=C))
    free(C, "...free once it is ready")

    print("3. restore")
    b0 = snap(SC.D("scripts", B))
    SC.remove_script(B)
    ok(os.path.isfile(SC.D("removed", "scripts", B, "voice.mp3")) and os.path.isfile(SC.D("removed", "scripts", B, "voice.words.json")),
       "the voice-over and its word times move with the script")
    rs = SC.removed_scripts()
    ok([x["id"] for x in rs] == [B, A] and rs[0]["has_voice"] and not rs[1]["has_voice"] and rs[0]["title"] == TITLE,
       "removed_scripts: both copies, newest first, the voiced one says so")
    r = SC.restore_script(B)
    ok(r == {"id": B, "title": TITLE} and snap(SC.D("scripts", B)) == b0 and not os.path.exists(SC.D("removed", "scripts", B)),
       "restore-script: back with every file as it was (the voice-over too), removed.json gone, nothing left in removed/")
    ok(listed(B) and next(s for s in SC.scripts() if s["id"] == B)["has_voice"], "...listed again, voiced")
    make_script(A, "A newer script with the old id")                  # a script with that id is on the list again
    try:
        SC.restore_script(A)
        ok(False, "restore refused when a script with that id is on the list again")
    except SC.ScriptError as e:
        ok(e.code == "exists" and os.path.isdir(SC.D("removed", "scripts", A))
           and SC._j(SC.D("scripts", A, "meta.json"))["title"] == "A newer script with the old id",
           "restore refused ('exists') when a script with that id is on the list again: both stay as they are")
    r2 = SC.remove_script(A)
    ok(os.path.basename(r2["kept_in"]).startswith(A + "~") and os.path.isdir(SC.D("removed", "scripts", A)),
       "removing a second script with the same id keeps both removed copies (<sid>~<time>)")
    ok(SC.restore_script(A)["title"] == "A newer script with the old id" and os.path.isdir(SC.D("removed", "scripts", A)),
       "...restore takes the newest one, the older copy stays in removed/")
    D0 = "11070934-a-lost-ship"
    make_script(D0, "A Lost Ship"); SC.remove_script(D0)
    got = SC._fresh(D0, "scripts")
    ok(got == D0 + "-2", "a new script never gets the id of a removed one (_fresh skips it: its restore stays possible)")
    os.rmdir(SC.D("scripts", got))
    for bad in ("nope-0000", "../catalogs", "_builtin", "", "a/b", "a\\b", "cat-test"):
        try:
            SC.remove_script(bad)
            ok(False, f"remove_script({bad!r}) refused")
        except SC.ScriptError as e:
            ok(e.code == "unknown", f"remove_script({bad!r}): unknown")
    try:
        SC.restore_script("nope-0000")
        ok(False, "restore of an unknown id refused")
    except SC.ScriptError as e:
        ok(e.code == "unknown", "restore_script of an id nothing removed: unknown")

    print("4. a file held open")
    E = "11070935-a-locked-script"
    make_script(E, "A Locked Script", voiced=True)
    if os.name == "nt":
        e0 = snap(SC.D("scripts", E))
        fh = open(SC.D("scripts", E, "voice.mp3"), "rb")
        try:
            SC.remove_script(E)
            ok(False, "a file held open: refused")
        except SC.ScriptError as e:
            ok(e.code == "locked" and snap(SC.D("scripts", E)) == e0 and not os.path.exists(SC.D("removed", "scripts", E)),
               "a file held open (Windows): 'locked' - nothing moved, nothing half-copied")
        finally:
            fh.close()
    else:
        print("  (skipped: only Windows refuses to move a folder with an open file)")
    SC.remove_script(E)
    ok(not os.path.exists(SC.D("scripts", E)) and os.path.isfile(SC.D("removed", "scripts", E, "voice.mp3")), "...it moves once the file is closed")

    print("5. after a removal: nothing writes into the removed id")
    for fn, what in ((lambda: SC.voice(E, "en-GB-RyanNeural"), "voice"), (lambda: SC.to_video(E, "documentary"), "to-video")):
        try:
            fn()
            ok(False, f"{what} of a removed script refused")
        except SystemExit as e:
            ok("no script " + E in str(e) and not os.path.exists(SC.D("scripts", E)) and SC.restore_script(E) and SC.remove_script(E),
               f"{what} of a removed script: refused before anything is written (no blank card, the restore still works)")
    AP.run_put({"id": "ap-run-err", "created": time.time(), "stage": "error", "sid": E, "error": "the render failed",
                "idea": {"subject": "x"}, "voice": "clone:me", "style": "documentary", "render": "page"})
    try:
        AP.retry("ap-run-err")
        ok(False, "Try again on a failed Autopilot video whose script was removed: refused")
    except SystemExit as e:
        ok("restore-script " + E in str(e) and AP.run_get("ap-run-err")["stage"] == "error",
           "Try again on a failed Autopilot video whose script was removed: refused in plain words (restore it first), still failed")
    AP.run_put({"id": "ap-run-v", "created": time.time(), "stage": "voice", "sid": E, "idea": {"subject": "x"}, "voice": "clone:me"})
    rv = AP._step(AP.run_get("ap-run-v"), False, False)
    ok(rv["stage"] == "error" and "restore-script " + E in rv["error"] and not os.path.exists(SC.D("scripts", E)),
       "a voice step whose script was removed fails the video with that reason (no voice-over loop, no folder made)")
    SC.restore_script(E)
    ok(AP.retry("ap-run-err")["stage"] == "voice", "...after restore-script, Try again works")
    refused(E, ["autopilot"], "...and that run holds the script again")
    AP.run_put(dict(AP.run_get("ap-run-err"), stage="ready"))

    print("6. the console, the page API, the page")
    F = "11070936-a-console-script"
    make_script(F, "A Console Script", voiced=True)
    code, out = cli("remove-script", F)
    ok(code == 0 and f"removed the script 'A Console Script' ({F})" in out and f"restore-script {F}" in out and "with its voice-over" in out,
       "console: remove-script <sid> says where it is kept and how to bring it back")
    code, out = cli("removed")
    ok(code == 0 and f"REMOVED SCRIPT  {F}" in out and "A Console Script (20 words, voiced)" in out and "no removed catalogues" in out,
       "console: removed lists the removed scripts (and says there is no removed catalogue)")
    code, out = cli("restore-script", F)
    ok(code == 0 and f"restored the script 'A Console Script' ({F})" in out and listed(F), "console: restore-script <sid> brings it back")
    code, out = cli("restore-script", F)
    ok(code != 0 and f"no removed script '{F}'" in out, "console: restore-script of a script that is not removed says so")
    rq = SC.new("similar", script=F)
    code, out = cli("remove-script", F)
    ok(code != 0 and "is in use, nothing was moved" in out and rq["id"] in out and listed(F),
       "console: remove-script while a request on it waits: refused in plain words (the request named), nothing moved")
    SC.set_status(rq["id"], "done", "finished")
    AP.run_put({"id": "ap-run-cli", "created": time.time(), "stage": "render", "sid": F, "idea": {"subject": "x"}, "voice": "clone:me"})
    code, out = cli("remove-script", F)
    ok(code != 0 and "Channel Autopilot is making a video from it (ap-run-cli)" in out, "console: ...and while Channel Autopilot makes a video from it")
    AP.run_put(dict(AP.run_get("ap-run-cli"), stage="ready"))
    SC.remove_script(F); make_script(F, "Another script, same id")
    code, out = cli("restore-script", F)
    ok(code != 0 and "is on the list already - nothing was restored" in out, "console: restore-script refused when that id is on the list again")
    code, out = cli("remove-script", "nope-1111")
    ok(code != 0 and "no script 'nope-1111'" in out, "console: an unknown id says so")
    code, out = cli("remove-script")
    ok(code != 0 and "usage: python -m studio.scripter remove-script <script id>" in out, "console: no id = the usage line")

    from flask import Flask
    from app import scripts_api as SA
    app = Flask(__name__); app.register_blueprint(SA.bp); c = app.test_client()
    G = "11070937-a-page-script"
    make_script(G, "A Page Script", voiced=True)
    rq_ = c.get(f"/api/scripts/script/{G}/usage")
    ok(rq_.status_code == 200 and rq_.get_json()["busy"] == [] and rq_.get_json()["copies"] == [], "GET usage: 200, nothing holds it")
    ok(c.get("/api/scripts/script/nope-2222/usage").status_code == 404, "GET usage of an unknown script: 404")
    rq = SC.new("tweak", script=G, notes="x")
    rp = c.post(f"/api/scripts/script/{G}/remove")
    ok(rp.status_code == 409 and rp.get_json() == {"ok": False, "code": "busy", "why": ["request"], "n": 1} and listed(G),
       "POST remove while a request on it waits: 409 + the reason as a code (the page says it in the member's language)")
    SC.set_status(rq["id"], "done", "finished")
    stop2 = threading.Event()
    tv = threading.Thread(target=stop2.wait, name=f"scripts-voice-{G}", daemon=True); tv.start()
    ok(c.get(f"/api/scripts/script/{G}/usage").get_json()["busy"] == ["voice"]
       and c.post(f"/api/scripts/script/{G}/remove").get_json()["why"] == ["voice"],
       "the page's own voice-over thread (same studio process): usage + remove say 'voice'")
    stop2.set(); tv.join(5)
    rp = c.post(f"/api/scripts/script/{G}/remove")
    ok(rp.status_code == 200 and rp.get_json() == {"ok": True, "id": G} and os.path.isdir(SC.D("removed", "scripts", G)),
       "POST remove: 200, the script is in removed/")
    ok(G not in [s["id"] for s in c.get("/api/scripts").get_json()["scripts"]], "the page's overview no longer lists it")
    rp = c.post(f"/api/scripts/script/{G}/remove")
    ok(rp.status_code == 404 and rp.get_json()["code"] == "unknown", "POST remove again: 404 unknown")
    ok(c.post(f"/api/scripts/script/{G}/voice", json={"voice": "en-GB-RyanNeural"}).status_code == 404
       and c.post(f"/api/scripts/script/{G}/video", json={"style": "documentary"}).status_code == 400
       and c.get(f"/api/scripts/script/{G}").status_code == 404 and not os.path.exists(SC.D("scripts", G)),
       "a page still open on it: its voice-over (404) and Send to the editor (400) make nothing, no folder appears")
    html = open(os.path.join(ROOT, "app", "static", "scripts.html"), encoding="utf-8").read()
    card = html.split('$("scrs").innerHTML=', 1)[1].split("function fold(", 1)[0]
    ok("onclick='removeScr(${js(s.id)})'>${th(\"common.remove\")}</button>" in card,
       "the page: a Remove button on every script card")
    fn = html.split("async function removeScr(", 1)[1].split("function render(", 1)[0]
    ok("/usage`" in fn and "scripts.scr.remove_title" in fn and "scripts.scr.remove_text\",{title:s.title||sid}" in fn
       and "/remove`,{method:\"POST\"}" in fn and "scripts.scr.remove_copies" in fn and "j.code===\"busy\"?scrBusy(j.why)" in fn,
       "...usage first, then the 'are you sure' box naming the script (+ the copy line), then POST remove; busy says why")
    en = json.load(open(os.path.join(ROOT, "app", "static", "i18n", "en.json"), encoding="utf-8"))
    ok(all(k in en for k in KEYS) and all(f't("{k}")' in html or f'th("{k}"' in html or f't("{k}"' in html for k in KEYS),
       "every new text is an en.json key the page uses")
    for lang in LANGS:
        d = json.load(open(os.path.join(ROOT, "app", "static", "i18n", lang + ".json"), encoding="utf-8"))
        ok(all(d.get(k) for k in KEYS) and "{title}" in d["scripts.scr.remove_text"] and "<b>{title}</b>" in d["scripts.scr.remove_text"]
           and "{date}" in d["scripts.scr.remove_saved"] and "Channel Autopilot" in d["scripts.scr.remove_busy_autopilot"]
           and "Claude" in d["scripts.scr.remove_text"], f"{lang}: every new text translated (same params and tags, names kept English)")

    print("7. the format's Remove beside it")
    CAT = "11070938-hidden-limit"
    SC._w(SC.D("catalogs", CAT, "catalog.json"), {"name": "Hidden Limit", "niche": "boats", "topic_ideas": []})
    SC.remove_catalog(CAT)
    ok(os.path.isfile(SC.D("removed", "catalogs", CAT, "catalog.json")) and os.path.isdir(SC.D("removed", "scripts")),
       "a format removes into removed/catalogs next to removed/scripts")
    code, out = cli("removed")
    ok(code == 0 and f"REMOVED  {CAT}" in out and "REMOVED SCRIPT  " in out, "removed lists both kinds")
    ok(SC._fresh(CAT, "catalogs") == CAT + "-2", "...a new format never gets a removed one's id either")
    os.rmdir(SC.D("catalogs", CAT + "-2"))
    ok(SC.restore_catalog(CAT)["name"] == "Hidden Limit" and os.path.isfile(SC.D("catalogs", CAT, "catalog.json")),
       "restore <cid> still brings a format back")
    print(f"ALL OK ({N[0]} checks)")
finally:
    shutil.rmtree(TMP, ignore_errors=True)
