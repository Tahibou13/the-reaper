# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
"""My voices API (studio/voices.py): add a cloned voice (upload, browser recording, or a link to ONE of the member's OWN
YouTube videos + the REQUIRED consent choice: "This is my own voice" or "I have written permission from <speaker> to clone
their voice"), list, delete, preview, and the one-time engine setup. The voice pickers on the pages (Style catalog script
tab, Script Reaper, Shorts Studio) list these voices as "clone:<id>" through GET /api/voices (app/server.py); GET
/api/voices/estimate?voice=clone:<id>&words=N[&lang=French] = the measured minutes on this PC for a script in that language
(Shorts Studio's "about N min", + the voice's own language and why it cannot read that language here). Every POST / DELETE here is
refused from other web sites (app/server.py checks Host + Origin on every request), and the setup only starts from a JSON
request (a cross-site form cannot send one).
YouTube (own videos only): POST /api/voices/youtube/check = V.add(link, ..., dry_run=True) in a background job (audio only,
nothing saved: video title + channel, the chosen sample in video seconds, speech / music / second speaker, verdict + advice,
user_voices/.incoming/<id>_sample.wav to listen to); POST /api/voices/add with a "link" field instead of a file = the real
add() (consent checked FIRST, exactly as for uploads). Only a YouTube video id ever reaches add(): the link is rebuilt as
https://www.youtube.com/watch?v=<id>, so the link field can never smuggle a local file path in. One YouTube job at a time
(this page: the busy test + the start under one lock; the whole PC, console included: the core's .incoming/.job.lock).
Uploads of the check's sample (or of any file the tool keeps as other people's media) are refused by the core even though
the page renames them (sha256 / fingerprint registry, same-bytes check: studio.voices._foreign_media).
FISH AUDIO (online, optional - studio/voice_fish.py; only when FISH_API_KEY is in .env, the key itself never reaches a
response): GET /api/voices/library carries "fish" (model, parts at once, measured speed, Fish's terms, the voices made on
fish.audio + whether each is confirmed) and each voice its own "fish_optin" sentence (own voice / written permission naming
the speaker) or "fish_refused" (why it cannot go to Fish); POST /api/voices/<id>/fish {"agree": <that voice's sentence,
word for word>} = the member's opt-in: the saved sample becomes a PRIVATE model in their Fish account (created once, one
task per voice; the consent record says when + which model); DELETE /api/voices/<id>/fish deletes that Fish copy. The
voice then speaks through Fish as "fish:<model id>" (GET /api/voices lists it as "<name> · Fish" in the "Fish Audio
(online, fast)" group, app/server.py). A voice made on fish.audio itself is usable only after POST
/api/voices/fish/account/<model id> {"consent": "own"} | {"consent": "permission", "speaker": "<name>"} (the same choice
as My voices, once per model; DELETE forgets it)."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import os, re, threading, time, uuid
from flask import Blueprint, jsonify, request, send_from_directory, abort
from studio import voices as V
from studio import voice_fish as FISH

bp = Blueprint("voices", __name__)
TASKS = {}                                   # task id -> {status, pct, msg, voice?, url?, error?} (in memory)
MAX_MB = 50
READ_ME = ("The best stories start with a simple question. Why does the ocean look blue, and why do some cities grow faster "
           "than others? In this video, I walk you through the facts one step at a time, with real examples and clear numbers. "
           "Stay with me until the end, because the last part changes everything.")


def _task(fn, *a, plain=None, words=None):
    """fn(prog, *a) in a background thread -> TASKS[tid]; plain(e) = an unexpected error in plain words, words(s) = every
    error text rewritten for the page"""
    words = words or (lambda s: s)
    tid = uuid.uuid4().hex[:10]
    TASKS[tid] = {"status": "running", "pct": 0, "msg": "Starting", "started": time.time()}

    def prog(pct, msg):
        if pct is None:                              # a waiting message: keep the bar where it is
            TASKS[tid].update(msg=msg)
        else:
            TASKS[tid].update(pct=int(pct), msg=msg)

    def run():
        try:
            TASKS[tid].update(status="done", pct=100, **(fn(prog, *a) or {}))
        except V.VoiceError as e:
            TASKS[tid].update(status="error", error=words(str(e)))
        except Exception as e:                          # unexpected: keep the page usable, say what broke
            TASKS[tid].update(status="error", error=words((plain and plain(e)) or f"{type(e).__name__}: {str(e)[:300]}"))
    threading.Thread(target=run, daemon=True).start()
    return tid


# ---- YouTube: the member's OWN video (or a person who gave written permission) ------------------------------------------
_YT_ID = re.compile(r"[A-Za-z0-9_-]{11}")
_YT = {"tid": None}                                  # one YouTube check / save at a time from this page (one heavy job per PC)
_YT_START = threading.Lock()                         # the busy test + the start are ONE step (two clicks at once: one job)
# (a console `add` at the same time is refused by the core's PC-wide .incoming/.job.lock, studio.voices._yt_job)
NOT_YT = ("Only a link to ONE of your own YouTube videos works here. TikTok, Instagram, X, Facebook and other sites are not "
          "accepted - upload or record a file of your own voice instead.")


def _yt_busy():
    t = TASKS.get(_YT["tid"] or "")
    return bool(t and t.get("status") == "running")


def _yt_link(s):
    """(video id, canonical link) or a VoiceError in plain words. Only a YouTube video id ever reaches add(): never the typed
    text itself (it could be a local file path or another site)"""
    s = str(s or "").strip()[:500]
    if not s:
        raise V.VoiceError("Paste the link of ONE of your own YouTube videos")
    yid = V.is_youtube_link(s)                       # channel / @handle / playlist links -> VoiceError("send the link of ONE ...")
    if not yid or not _YT_ID.fullmatch(str(yid)):
        raise V.VoiceError(getattr(V, "LINK_REFUSED", None) or NOT_YT)
    return yid, f"https://www.youtube.com/watch?v={yid}"


def _yt_start(s):
    """'2:10' / '1:02:10' / '130' -> seconds (float) or None; anything else -> VoiceError"""
    s = str(s or "").strip()
    if not s:
        return None
    m = re.fullmatch(r"(?:(\d{1,2}):)?(\d{1,3}):([0-5]?\d(?:\.\d+)?)|(\d{1,5}(?:\.\d+)?)\s*s?", s)
    if not m:
        raise V.VoiceError("Write the start time as m:ss (for example 2:10), or leave it empty")
    if m.group(4) is not None:
        return float(m.group(4))
    return int(m.group(1) or 0) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


def _yt_plain(e):
    """an unexpected download / tool error in plain words (the core's own VoiceErrors already are)"""
    t = str(e)
    if re.search(r"sign in to confirm|not a bot|HTTP Error 429|Too Many Requests|HTTP Error 403", t, re.I):
        return "YouTube is blocking this PC for now: wait about 1 hour, then press Check it again (do not retry in a loop)."
    if re.search(r"Private video|members-only|Join this channel|Video unavailable|has been removed|age-restricted", t, re.I):
        return ("This video cannot be downloaded (private, members-only, removed or age-restricted). Use a public video of your "
                "own channel, or upload a recording of your voice.")
    return None


def _yt_words(s):
    """the core's console wording in page words: "--from 2:10 (on the page: Start at 2:10)" / "--from m:ss (on the page: the
    Start at box)" -> the "Start at" box; no console flag ever reaches the page"""
    if not s:
        return s
    s = str(s)
    t = r"(\d{1,2}(?::\d{2}){1,2}(?:\.\d+)?|\d+(?:\.\d+)?|m:ss)"
    s = re.sub(r"--from\s+" + t + r"(?:\s*\(on the page:[^)]*\))?",
               lambda m: ('"Start at" ' + m.group(1) if m.group(1) != "m:ss" else 'a time in "Start at"') + " (the box under the link)",
               s, flags=re.I)
    s = re.sub(r"\s*\(--from[^)]*\)", "", s)
    s = re.sub(r"--from\b", '"Start at"', s)
    s = re.sub(r"\s*without --dry-run", "", s).replace("--dry-run", "Check it")
    return s


def _hms(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    h, r = divmod(int(round(x)), 3600)
    return f"{h}:{r // 60:02d}:{r % 60:02d}" if h else f"{r // 60}:{r % 60:02d}"


def _pair(x):
    try:
        a, b = float(x[0]), float(x[1])
        return [round(a, 1), round(b, 1)]
    except (TypeError, ValueError, IndexError, KeyError):
        return None


def _num(x, nd=1):
    return round(float(x), nd) if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def _check_view(r, yid):
    """the dry run's answer (V.add(..., dry_run=True)) -> what the page shows: no file paths, no console wording"""
    r = r if isinstance(r, dict) else {}
    info = r.get("video") or {}
    sample = _pair(r.get("sample"))
    wins = [w for w in (_pair(x) for x in (r.get("windows") or [])) if w]
    cached = list(r.get("windows_cached") or [])
    ok = bool(r.get("ok"))
    sec = r.get("second_speaker")
    samp = os.path.join(getattr(V, "INCOMING", os.path.join(V.LIB, ".incoming")), f"{yid}_sample.wav")
    return {"video": {k: info.get(k) for k in ("id", "url", "title", "channel", "handle", "duration", "upload_date")},
            "duration_hms": _hms(info.get("duration")),
            "windows": wins, "windows_cached": [bool(cached[k]) if k < len(cached) else False for k in range(len(wins))],
            "downloaded_s": _num(r.get("downloaded_s")), "audio_used_s": _num(r.get("audio_used_s"), 0),
            "youtube_calls": r.get("youtube_calls"),
            "sample": sample, "sample_hms": f"{_hms(sample[0])}-{_hms(sample[1])}" if sample else None,
            "speech_s": _num(r.get("speech_s")), "music_db": _num(r.get("music_db")),
            "second_speaker": None if sec is None else bool(sec),
            "ok": ok, "verdict": "OK" if ok else "problem",
            "problem": None if ok else _yt_words(r.get("problem") or "this part of the video cannot be cloned"),
            "advice": None if ok else _yt_words(r.get("advice")),        # the OK advice is console wording: the page says it itself
            "sample_url": f"/api/voices/youtube/sample/{yid}?t={int(time.time())}" if sample and os.path.isfile(samp) else None}


def _pub(v):
    """V.public + where a YouTube voice came from (title, channel, link) for the saved-voices list + the Fish opt-in
    sentence for THIS voice (own / written permission naming the speaker) or why it cannot go to Fish"""
    p = V.public(v)
    s = v.get("source") or {}
    if s.get("kind") == "youtube":
        p["youtube"] = {k: s.get(k) for k in ("url", "title", "channel", "handle", "upload_date")}
        p["source"] = "youtube"
    p["fish_optin"], p["fish_refused"] = FISH.optin_for(v)
    return p


@bp.post("/api/voices/youtube/check")
def youtube_check():
    """"Check it": the dry run (nothing saved, no voice engine) in a background job -> video, chosen sample, verdict + advice"""
    b = request.get_json(silent=True) or {}
    try:
        yid, url = _yt_link(b.get("link"))
        start = _yt_start(b.get("start"))
    except V.VoiceError as e:
        return jsonify(error=str(e)), 400
    lang = str(b.get("language") or "en")[:8]
    name = re.sub(r"\s+", " ", str(b.get("name") or "")).strip()[:60] or "My voice"

    def job(prog):
        lines = []
        r = V.add(url, name, None, lang, speaker=None, source="youtube", progress=prog, log=lambda s: lines.append(str(s)[:300]),
                  start=start, dry_run=True)
        return {"check": _check_view(r, yid), "log": lines[-12:], "msg": "Checked"}
    with _YT_START:
        if _yt_busy():
            return jsonify(error="A YouTube check or save is already running - wait for it to finish (one at a time on this PC)"), 409
        _YT["tid"] = _task(job, plain=_yt_plain, words=_yt_words)
        return jsonify(task=_YT["tid"], video_id=yid)


@bp.get("/api/voices/youtube/sample/<yid>")
def youtube_sample(yid):
    """the sample the check chose (the dry run wrote it), to listen to before saving"""
    if not _YT_ID.fullmatch(yid):
        abort(404)
    d = getattr(V, "INCOMING", os.path.join(V.LIB, ".incoming"))
    if not os.path.isfile(os.path.join(d, f"{yid}_sample.wav")):
        abort(404)
    return send_from_directory(d, f"{yid}_sample.wav", conditional=True, mimetype="audio/wav")


def _setup_view():
    st = V.engine_state()
    log = []
    try:
        log = open(os.path.join(V.LIB, "setup.log"), encoding="utf-8", errors="replace").read().replace("\r", "\n").splitlines()
        log = [l for l in log if l.strip()][-14:]
    except OSError:
        pass
    gpu = V._nvidia()
    return {"ready": st["ready"], "running": st["setup_running"], "installed": st["installed"], "models": st["models"],
            "device": st["device"], "rtf": st["rtf"], "log": log,
            "download_gb": V.download_gb(), "multilingual_gb": V.ENGINES["mtl"]["gb"],
            "gpu": (gpu or {}).get("name"), "mac_intel": V.sys.platform == "darwin" and V.platform.machine().lower() not in ("arm64", "aarch64")}


@bp.get("/api/voices/library")
def library():
    vb = V.vb_status()
    st = _setup_view()
    return jsonify(voices=[_pub(v) for v in V.list_voices()], consent=V.CONSENT_TEXT, consent_own=V.CONSENT_OWN,
                   consent_permission=V.CONSENT_PERMISSION, read_me=READ_ME,
                   languages=[{"code": c, "name": n, "ready": bool(st["models"].get(V.engine_for(c)))} for c, n in V.LANGS.items()],
                   engine=st, voicebox={"running": bool(vb), "clone": bool(vb and vb["clone"])},
                   per_1000_words_min=V.minutes_for(1000) if st["ready"] else None, fish=_fish_status())


def _fish_status():
    """Fish Audio for the page (never the key / account id); a Fish problem never breaks My voices"""
    try:
        return FISH.status()
    except Exception as e:
        return {"enabled": FISH.enabled(), "account_error": f"Fish Audio could not be checked ({type(e).__name__})",
                "optin": FISH.OPTIN, "terms": FISH.TERMS, "key_page": FISH.KEY_PAGE, "group": FISH.GROUP, "account_models": []}


_FISH_UP = {}                                        # voice id -> its running upload task (a double click = the same task)
_FISH_UP_LOCK = threading.Lock()


@bp.post("/api/voices/<vid>/fish")
def fish_upload(vid):
    """the member's opt-in "Also use Fish Audio": {"agree": the opt-in sentence of THIS voice word for word
    (FISH.optin_for: own voice / written permission naming the speaker)} -> a background job that uploads the saved sample
    as a PRIVATE model of their Fish account (once) -> {"voice": the voice with "fish": "fish:<model id>"}"""
    if not request.is_json:                          # the page always sends JSON; a cross-site <form> cannot
        return jsonify(error="Send this from the My voices window"), 415
    agree = str((request.get_json(silent=True) or {}).get("agree") or "").strip()
    if not FISH.enabled():
        return jsonify(error=FISH.NO_KEY), 400
    try:
        v = V.get(vid)
    except V.VoiceError as e:
        return jsonify(error=str(e)), 404
    want, why = FISH.optin_for(v)
    if not want:
        return jsonify(error=why), 400
    if agree != want:
        return jsonify(error=f"Tick the box to confirm: \"{want}\""), 400

    def job(prog):
        prog(10, "Uploading the sample to Fish Audio (private)")
        m = FISH.upload_voice(v["id"], agree, log=lambda s: None)
        return {"voice": _pub(m), "msg": "On Fish Audio"}
    with _FISH_UP_LOCK:                              # one upload task per voice (the engine also locks per voice)
        t = TASKS.get(_FISH_UP.get(v["id"]) or "")
        if t and t.get("status") == "running":
            return jsonify(task=_FISH_UP[v["id"]])
        _FISH_UP[v["id"]] = _task(job, words=FISH._scrub)
        return jsonify(task=_FISH_UP[v["id"]])


@bp.post("/api/voices/fish/account/<mid>")
def fish_account_confirm(mid):
    """a voice made on fish.audio (the member's own Fish account): the member confirms whose voice it is, ONCE per model,
    with the SAME choice as My voices: {"consent": "own"} or {"consent": "permission", "speaker": "<their name>"}"""
    if not request.is_json:
        return jsonify(error="Send this from the My voices window"), 415
    if not FISH.enabled():
        return jsonify(error=FISH.NO_KEY), 400
    b = request.get_json(silent=True) or {}
    consent = str(b.get("consent") or "").strip().lower()
    speaker = re.sub(r"\s+", " ", str(b.get("speaker") or "")).strip()[:80]
    try:
        rec = FISH.confirm_account_model(mid, consent if consent in ("own", "permission") else "", speaker)
    except V.VoiceError as e:
        return jsonify(error=FISH._scrub(e)), 400
    return jsonify(confirmed=True, voice="fish:" + rec["model_id"], text=rec["text"], at=rec["at"])


@bp.delete("/api/voices/fish/account/<mid>")
def fish_account_forget(mid):
    if not re.fullmatch(r"[A-Za-z0-9_-]{6,64}", mid or ""):
        abort(404)
    return jsonify(forgotten=FISH.forget_account_model(mid))


@bp.delete("/api/voices/<vid>/fish")
def fish_remove(vid):
    try:
        r = FISH.remove_voice(vid)
    except V.VoiceError as e:
        return jsonify(error=FISH._scrub(e)), 404
    return jsonify(r)


@bp.get("/api/voices/estimate")
def estimate():
    """how long a cloned voice (My voices, clone:<id>) takes for N words in `lang` (default its own) on THIS PC (Shorts
    Studio's "about N min"): {"minutes", "voicebox", "ready", "name", "language" (the voice's own, e.g. "French"),
    "problem" (why it cannot read `lang` here: studio.voices.clone_problem, else null)} - the measured speed
    (studio.voices.minutes_for, the multilingual model's for a non-English script), Voicebox when it runs"""
    v = (request.args.get("voice") or "").strip()[:80]
    try:
        words = max(1, min(20000, int(request.args.get("words") or 80)))
    except ValueError:
        words = 80
    if v.startswith("fish:"):                        # Fish Audio: the speed measured on this account (None until measured)
        bad = FISH.problem(v, (request.args.get("lang") or "").strip()[:40] or None)
        mine = FISH.voice_for(v[5:])
        return jsonify(name=(mine or {}).get("name"), fish=True, voicebox=False, ready=FISH.enabled(), problem=bad,
                       language=V.LANGS.get((mine or {}).get("language"), (mine or {}).get("language")),
                       minutes=None if bad else FISH.minutes_for(words))
    if not v.startswith("clone:"):
        return jsonify(error="only a cloned voice (clone:<id>) has a measured speed"), 400
    try:
        m = V.get(v)
    except V.VoiceError:
        return jsonify(error="Your cloned voice is not on this PC any more - pick it again (or + Add my voice...)"), 404
    want = (request.args.get("lang") or "").strip()[:40] or None
    try:
        lc = V.lang_code(want) if want else m["language"]
    except V.VoiceError:
        lc = None
    bad = V.clone_problem(m, want or m["language"])
    vb, st = V.vb_status(), V.engine_state()
    return jsonify(name=m["name"], voicebox=bool(vb and vb["clone"] and vb["generate"]), ready=st["ready"],
                   language=V.LANGS.get(m["language"], m["language"]), problem=bad[1] if bad else None,
                   minutes=V.minutes_for(words, lc) if st["ready"] and lc and not bad else None)


@bp.post("/api/voices/add")
def add():
    f = request.files.get("audio")
    link = (request.form.get("link") or "").strip()
    if link and f and f.filename:
        return jsonify(error="Send a file OR the link of your own YouTube video, not both"), 400
    if not link and (not f or not f.filename):
        return jsonify(error="Choose or record an audio file of your voice - or paste the link of one of your own YouTube videos"), 400
    consent = (request.form.get("consent") or "").strip().lower()
    speaker = re.sub(r"\s+", " ", request.form.get("speaker") or "").strip()[:80]
    try:                                             # consent FIRST, for a link exactly as for a file
        V._consent(consent if consent in ("own", "permission") else "", speaker)
    except V.VoiceError as e:
        return jsonify(error=str(e)), 400
    name = (request.form.get("name") or "").strip()[:60]
    if not name:
        return jsonify(error="Give your voice a name"), 400
    lang = request.form.get("language") or "en"
    if link:                                         # one of the member's OWN YouTube videos (the core records link + channel)
        try:
            yid, url = _yt_link(link)
            start = _yt_start(request.form.get("start"))
        except V.VoiceError as e:
            return jsonify(error=str(e)), 400

        def yjob(prog):
            lines = []
            m = V.add(url, name, consent, lang, speaker=speaker, source="youtube", progress=prog,
                      log=lambda s: lines.append(str(s)[:300]), start=start)
            return {"voice": _pub(m), "log": lines[-12:], "msg": "Saved"}
        with _YT_START:
            if _yt_busy():
                return jsonify(error="A YouTube check or save is already running - wait for it to finish (one at a time on this PC)"), 409
            _YT["tid"] = _task(yjob, plain=_yt_plain, words=_yt_words)
            return jsonify(task=_YT["tid"])
    src = "recording" if request.form.get("source") == "recording" else "upload"
    ext = (os.path.splitext(f.filename)[1].lower() or ".webm")
    if not re.fullmatch(r"\.(wav|mp3|m4a|aac|ogg|oga|opus|webm|flac|mp4|mov|wma|aiff?)", ext):
        return jsonify(error="Upload an audio file (wav, mp3, m4a, ogg, webm, flac) - or record in the browser"), 400
    up = os.path.join(V.LIB, ".uploads"); os.makedirs(up, exist_ok=True)
    path = os.path.join(up, uuid.uuid4().hex[:12] + ext)
    f.save(path)
    if os.path.getsize(path) > MAX_MB * 1024 * 1024:
        os.remove(path)
        return jsonify(error=f"The file is bigger than {MAX_MB} MB - 15-60 seconds of your voice is enough"), 400

    def job(prog):
        try:
            m = V.add(path, name, consent, lang, speaker=speaker, source=src, progress=prog, log=lambda s: None)
        finally:
            try:
                os.remove(path)
            except OSError:
                pass
        return {"voice": _pub(m), "msg": "Saved"}
    return jsonify(task=_task(job))


@bp.get("/api/voices/task/<tid>")
def task(tid):
    t = TASKS.get(tid)
    if not t:
        abort(404)
    return jsonify(t)


@bp.delete("/api/voices/<vid>")
def delete(vid):
    try:
        r = V.delete(vid)
    except V.VoiceError as e:
        return jsonify(error=str(e)), 409 if "speaking" in str(e) or "open" in str(e) else 404
    return jsonify(deleted=r["id"], voicebox_pending=r["voicebox_pending"], fish_pending=r.get("fish_pending", False))


@bp.post("/api/voices/<vid>/preview")
def preview(vid):
    text = ((request.get_json(silent=True) or {}).get("text") or "").strip()[:300]
    try:
        v = V.get(vid)
    except V.VoiceError as e:
        return jsonify(error=str(e)), 404

    def job(prog):
        prog(10, "Speaking a test sentence")
        p = V.preview(v["id"], text, wait=lambda pct, msg: prog(None, msg))
        return {"url": f"/api/voices/{v['id']}/audio/{os.path.basename(p)}", "msg": "Ready"}
    return jsonify(task=_task(job))


SAMPLE_TEXT = {"en": "This is how your video will sound with this voice.", "fr": "Voici comment ta vidéo sonnera avec cette voix.",
               "es": "Así sonará tu video con esta voz.", "de": "So klingt dein Video mit dieser Stimme.",
               "pt": "É assim que o seu vídeo vai soar com esta voz.", "nl": "Zo klinkt je video met deze stem.",
               "it": "Ecco come suonerà il tuo video con questa voce."}
_SAMPLE_LOCK = threading.Lock()


@bp.get("/api/voices/sample")
def sample():
    """a voice of the pickers, HEARD before it is chosen (2026-11-30, the owner: "voice sample"). ?voice=<picker id>:
    a free neural voice = one short sentence in its own language, made once (edge-tts, it needs the internet) and kept in
    user_voices/_samples/; one of My voices ("clone:<id>") = its own test sentence (studio.voices preview: made when the voice
    was added). Fish Audio and Voicebox voices have no sample here - a Fish sample would spend the member's credits, Voicebox
    must be open: 404 no_sample. Never another text than the fixed sentence, never a voice that is not in the picker."""
    vid = (request.args.get("voice") or "").strip()[:120]
    try:
        if vid.startswith("clone:"):
            p = V.preview(V.get(vid)["id"])
            return send_from_directory(os.path.dirname(p), os.path.basename(p), conditional=True, max_age=3600)
        from app.server import VOICES
        if vid in {i for i, _n in VOICES} and V.EDGE_RE.match(vid):
            d = os.path.join(V.LIB, "_samples")
            os.makedirs(d, exist_ok=True)
            if not os.path.isfile(os.path.join(d, vid + ".mp3")):
                with _SAMPLE_LOCK:
                    if not os.path.isfile(os.path.join(d, vid + ".mp3")):
                        tmp = os.path.join(d, f"{vid}.{uuid.uuid4().hex[:8]}.part.mp3")
                        V.speak(SAMPLE_TEXT.get(vid.split("-")[0].lower(), SAMPLE_TEXT["en"]), vid, tmp)
                        os.replace(tmp, os.path.join(d, vid + ".mp3"))
            return send_from_directory(d, vid + ".mp3", conditional=True, max_age=86400)
    except V.VoiceError:
        return jsonify(error="sample_failed"), 502
    except Exception:                                   # noqa: BLE001 - no internet, no edge-tts: said, never a crash page
        return jsonify(error="sample_failed"), 502
    return jsonify(error="no_sample"), 404


@bp.get("/api/voices/<vid>/audio/<fname>")
def audio(vid, fname):
    if not re.fullmatch(r"preview_[0-9a-f]{10}\.wav", fname):
        abort(404)
    try:
        d = V._vdir(V.get(vid)["id"])
    except V.VoiceError:
        abort(404)
    return send_from_directory(d, fname, conditional=True)


@bp.get("/api/voices/setup")
def setup_state():
    return jsonify(_setup_view())


@bp.post("/api/voices/setup")
def setup_start():
    """the member pressed "Set up voice cloning": the same explicit setup as `python -m studio.voices setup`"""
    if not request.is_json:                          # the page always sends JSON; a cross-site <form> cannot
        return jsonify(error="Send the setup request from the My voices window"), 415
    st = _setup_view()
    if st["mac_intel"]:
        return jsonify(error="Intel Macs cannot run the cloning engine - use the Voicebox app or the free voices"), 400
    multi = bool((request.get_json(silent=True) or {}).get("multilingual"))
    started = V.start_setup(multilingual=multi)
    return jsonify(started=started, **_setup_view())
