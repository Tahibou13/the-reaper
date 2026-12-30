"""studio/gemkeys.py - several Gemini keys in ONE pool behind every Gemini request (bug mwdh701b, 2026-11-12) - fully offline: fake
keys only ("AIzaFAKE...", AI Studio's new "AQ." shape + one of another format), Google's answers made with the SDK's own error classes
(google.genai.errors.ClientError / ServerError, built offline), a fake google-genai client per key that closes like the SDK's
(17: one real google-genai client too, against a dead localhost port), a temp .env and a temp state
folder (YTA_GEMKEYS_ENV / YTA_GEMKEYS_DIR, also for every subprocess) - no real key, no network, never the studio on :8765
(the page API through Flask's test client). time.sleep is patched to FAIL wherever no wait is allowed.

  .venv\\Scripts\\python.exe tools\\gemkeys_selftest.py      -> "ALL OK (N checks)" or every failed check (exit 1)

 1 reading: the 9 names from .env and the environment, .env wins per name (an empty line too), empty / placeholder / short / spaced
   values skipped, quotes / export / comments / a BOM, the LAST line wins, a duplicate counted once, slot order, a new .env line
   seen by a running process; setup's placeholder line + a key in the system environment -> Key 1 = that key (env: remove -> env,
   add -> Key 2, preflight sees it), an empty line still beats it
 2 classify: per day (quotaId, the 'PerDay' text, "limit: 0"), per minute (RetryInfo 41s / 41.5s / none = 60 / clamps, the
   "retry in" text), a per-day answer WITH a RetryInfo (the day wins), 400 API_KEY_INVALID / expired, 401, 403 leaked / disabled,
   403 naming a model, 404, 400 location, 500 / 503 / a timeout / the network (None: not the key's)
 3 midnight Pacific: fixed instants incl. both 2026 DST days and 23:59:59 PT, with zoneinfo AND the by-hand rule - the same answers
 4 the next key: Key 1 day -> Key 2 answers the SAME request (2 calls, no sleep, Key 1 rests on that model only), per minute the
   same, auth rests every model (+ its one line, masked), 404 -> no rest written, the next key, then ModelMissing; 5xx /
   location -> re-raised, nothing written, no second key asked
 5 every key resting -> Resting with the earliest until + the one line (local HH:MM) in under 0.1 s; minute-only -> .soon
 6 persistence: a new process sees the rest; expired rests dropped at the next write; the state file holds no key; the
   fingerprint is not the key and the same in two processes
 7 concurrency: 2 processes x 8 threads write 64 rests -> all 64, valid JSON at every read; a stale lock is broken; a fresh lock
   is waited for
 8 masks / scrub / status / CLI: AIza...last4 only; scrub hides each value, also URL-quoted; no output holds a value or a fingerprint
 9 .env add / remove: every other line byte for byte (CRLF, BOM, comments, a YTA_PROXY line), the placeholder replaced in place,
   the next free slot appended, a removed slot reused in place, 9 -> full, a duplicate / a bad format refused, no temp file left
10 plan_gemini: _ask (Key 1 day -> Key 2 at once; every key resting -> RuntimeError with the until line in under 1 s),
   detect_subject re-raises, `python -m studio.plan_gemini` exit 3 + the one line, make_plan logs "Key 2"
11 qc_gemini: every key resting -> stops at once with its line, returns what it has, no sleep
12 the page API (app/gemkeys_api.py): GET holds no value / fingerprint; POST without X-Studio / from another site -> 403, over
   1 KB -> 413; add -> the mask + the check's code; remove; check; the key never in an answer; registered in app/server.py
13 preflight: no key -> GEMINI KEY: NOT SET; 3 keys / 1 resting -> the GEMINI KEYS line; a refused key; all fine -> no line
14 scrubbers: bugreport.scrub (GEMINI_API_KEY_2=..., GEMINI_API_KEY_9="...", a bare value of another format), addons.scan (a STYLE
   add-on's planner .md with GEMINI_API_KEY_7=..., a preset .json with this PC's own key - blocked; a clean one passes),
   app.jobs.log writes a scrubbed line; setup's placeholder is no secret (scrub keeps it, a guide quoting it passes the scan), a
   spaced pasted-wrong value is still hidden
15 config.py with only GEMINI_API_KEY_2 set: no exit, GEMINI_API_KEY = that key
16 AI Studio's new "AQ." keys (bugs mwh39uy2 / mwgh2dep, 2026-11-15): add(), the page and `gemkeys add` save one (the bad shapes stay
   refused, the refusal says "starts with AQ. or AIza"), its mask is AQ.A...last4, scrub / bugreport.scrub hide it by value, the
   add-on scan blocks an AQ. value and a GEMINI_API_KEY_N=AQ.... line (a guide that only names "AQ." passes), also right after
   an escape (a .json's \\n \\t \\r\\n \\u00a0, a .py string's \\n \\x0a, a link's %3D; the real `export preset` with long notes) while
   FAQ.xxx / aq.xxx after an escape still pass, the page's texts in all 7 languages name both shapes
17 check()'s own client (bug mwgh2dep, 2026-11-15): the fake client closes like google-genai's (its __del__ closes it; a call on
   a closed client raises "Cannot send a request, as the client has been closed.") - check() keeps its client for the call (a
   working key says works), a pool request keeps its client when another thread empties the client cache, and ONE real
   genai.Client against a dead localhost port gives a connection error, never "the client has been closed" (no network);
   What's new says the old check read "no answer" for every key (never that a refused key "still" said so)
The plan_agents / fetchfix_gate selftests replace plan_gemini._client / detect_subject / _ask: run them too."""
import contextlib, glob, io, json, os, re, shutil, subprocess, sys, tempfile, threading, time, zipfile
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="gemkeys_selftest_")
for _k in list(os.environ):
    if _k.startswith("GEMINI_API_KEY") or _k in ("YTA_PROXY", "YTA_PROXIES"):
        os.environ.pop(_k)                                       # the member's own keys / proxies never leak into the dry run
STATE = os.path.join(TMP, "state")
ENV = os.path.join(TMP, ".env")
os.environ["YTA_GEMKEYS_DIR"], os.environ["YTA_GEMKEYS_ENV"] = STATE, ENV
from studio import gemkeys as GK  # noqa: E402
from google.genai import errors as GE  # noqa: E402

N, BAD = [0], []


def ok(cond, what):
    N[0] += 1
    if cond:
        print(f"  ok  {what}", flush=True)
    else:
        BAD.append(what)
        print(f"  FAIL {what}", flush=True)


K1 = "AIzaFAKEkeyONE" + "a1" * 12 + "x"           # 39 characters, like a real key
K2 = "AIzaFAKEkeyTWO" + "b2" * 12 + "y"
K3 = "AIzaFAKEkeyTHREE" + "c3" * 11 + "z"
K4 = "AIzaFAKEkeyFOUR" + "d4" * 12
KX = "gkFAKE+other/format=key0123456789"           # another format (an env-only key): scrubbed by value, URL-quoted too
# AI Studio's new keys (2026-11-15): "AQ." + letters, digits and more dots - built here, never a real key. KQ2 is never saved
# (only the add-on scan's shape rule can catch it); KQ3 goes in through the page, KQ4 through `gemkeys add`
KQ = "AQ.Ab8FAKEkeyAQ" + "e5" * 14 + ".fZ9q"
KQ2 = "AQ.Ab8FAKEkeyAQtwo" + "f6" * 14 + ".gY8r"
KQ3 = "AQ.Ab8FAKEkeyAQthree" + "g7" * 14 + ".hX7s"
KQ4 = "AQ.Ab8FAKEkeyAQfour" + "h8" * 14 + ".jW6t"
KS = [K1, K2, K3, K4, KX, KQ, KQ2, KQ3, KQ4]
M0, M1, M2, M3 = GK.MODELS
CHILD_ENV = {**os.environ, "PYTHONPATH": ROOT, "YTA_GEMKEYS_OFFLINE": "1"}   # a subprocess never reaches Google, even by mistake


def env(text, crlf=False):
    data = text.replace("\n", "\r\n") if crlf else text
    with open(ENV, "w", encoding="utf-8", newline="") as fh:
        fh.write(data)
    GK._ENV.update(sig=None, vals={})


def reset():
    """a clean pool: no rests, nothing said, no cached client, a new salt; no Gemini key in os.environ (python-dotenv's
    load_dotenv(".env") in plan_gemini copies the temp .env there - the stale-copy case .env's empty lines exist for)"""
    shutil.rmtree(STATE, ignore_errors=True)
    for k in [k for k in os.environ if k.startswith("GEMINI_API_KEY")]:
        os.environ.pop(k)
    GK._LOCAL.clear(); GK._MISSING.clear(); GK._SAID.clear(); GK._CL.clear(); GK._OK_SAID.clear(); GK._SALT.clear()
    GK._ST.update(sig=None, data=None)
    CALLS.clear(); LOGS.clear(); CONNS.clear()


# ------------------------------------------------------------------ Google's answers (the SDK's own error classes)
def _err(code, status, message, details=(), cls=GE.ClientError):
    return cls(code, {"error": {"code": code, "message": message, "status": status, "details": list(details)}})


def day_err(model=M0, retry="41s"):
    d = [{"@type": "type.googleapis.com/google.rpc.QuotaFailure", "violations": [{
        "quotaMetric": "generativelanguage.googleapis.com/generate_content_free_tier_requests",
        "quotaId": "GenerateRequestsPerDayPerProjectPerModel-FreeTier", "quotaDimensions": {"location": "global", "model": model},
        "quotaValue": "250"}]}]
    if retry:
        d.append({"@type": "type.googleapis.com/google.rpc.RetryInfo", "retryDelay": retry})
    return _err(429, "RESOURCE_EXHAUSTED", "You exceeded your current quota, please check your plan and billing details. * Quota "
                "exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 250, model: "
                f"{model}\nPlease retry in 41.5s.", d)


def minute_err(delay="41s", qid="GenerateRequestsPerMinutePerProjectPerModel-FreeTier", value="10", text_delay=None):
    d = [{"@type": "type.googleapis.com/google.rpc.QuotaFailure", "violations": [{"quotaId": qid, "quotaValue": value}]}]
    if delay:
        d.append({"@type": "type.googleapis.com/google.rpc.RetryInfo", "retryDelay": delay})
    msg = "You exceeded your current quota." + (f" Please retry in {text_delay}s." if text_delay else "")
    return _err(429, "RESOURCE_EXHAUSTED", msg, d)


def invalid_err():
    return _err(400, "INVALID_ARGUMENT", "API key not valid. Please pass a valid API key.",
                [{"@type": "type.googleapis.com/google.rpc.ErrorInfo", "reason": "API_KEY_INVALID", "domain": "googleapis.com"}])


def expired_err():
    return _err(400, "INVALID_ARGUMENT", "API key expired. Please renew the API key.",
                [{"@type": "type.googleapis.com/google.rpc.ErrorInfo", "reason": "API_KEY_EXPIRED", "domain": "googleapis.com"}])


def unauth_err():
    return _err(401, "UNAUTHENTICATED", "Request had invalid authentication credentials.")


def leaked_err():
    return _err(403, "PERMISSION_DENIED", "Your API key was reported as leaked. Please use another API key.")


def disabled_err():
    return _err(403, "PERMISSION_DENIED", "Generative Language API has not been used in project 123456 before or it is disabled.",
                [{"@type": "type.googleapis.com/google.rpc.ErrorInfo", "reason": "SERVICE_DISABLED"}])


def model403_err(model=M1):
    return _err(403, "PERMISSION_DENIED", f"You do not have access to model {model}.")


def missing_err(model=M1):
    return _err(404, "NOT_FOUND", f"models/{model} is not found for API version v1beta, or is not supported for generateContent.")


def location_err():
    return _err(400, "FAILED_PRECONDITION", "User location is not supported for the API use.")


def overloaded_err():
    return _err(503, "UNAVAILABLE", "The model is overloaded. Please try again later.", cls=GE.ServerError)


def internal_err():
    return _err(500, "INTERNAL", "An internal error has occurred.", cls=GE.ServerError)


# ------------------------------------------------------------------ a fake google-genai client per key
CALLS, LOGS, MADE, CONNS = [], [], [], []
ANSWER = {"fn": lambda v, model, contents: "OK"}
CLOSED = "Cannot send a request, as the client has been closed."     # google-genai's words for a call on a closed client


class _Resp:
    def __init__(self, text):
        self.text = text


class _Conn:
    """a client's connection (google-genai: its httpx client) - its .models uses it, closing the client closes it"""
    closed = False


class _FakeModels:
    def __init__(self, v, conn):
        self.v, self.conn = v, conn

    def generate_content(self, model, contents, config=None, **kw):
        if self.conn.closed:
            raise RuntimeError(CLOSED)
        CALLS.append((self.v, model))
        a = ANSWER["fn"](self.v, model, contents)
        if self.conn.closed:                                     # closed while the request was out: its answer never comes
            raise RuntimeError(CLOSED)
        if isinstance(a, BaseException):
            raise a
        return _Resp(a)


class _FakeClient:
    """closes like google-genai's Client (2026-11-15, bug mwgh2dep): close() - and __del__, the moment nothing holds the client any
    more - closes the connection its .models uses. The old fake never closed, so `_make_client(...).models.generate_content(...)`
    (a client nobody holds, closed before its request goes out - "no answer" for every working key) passed here."""

    def __init__(self, v, timeout_ms):
        MADE.append((v, timeout_ms))
        self._conn = _Conn()
        CONNS.append(self._conn)
        self.models = _FakeModels(v, self._conn)

    def close(self):
        self._conn.closed = True

    def __del__(self):
        self.close()


GK._make_client = lambda v, t: _FakeClient(v, t)
REAL_SLEEP = time.sleep


class NoSleep(Exception):
    pass


@contextlib.contextmanager
def no_sleep():
    """time.sleep fails while inside (the pool must never wait where the design says 'at once')"""
    def boom(s):
        raise NoSleep(f"slept {s}")
    time.sleep = boom
    try:
        yield
    finally:
        time.sleep = REAL_SLEEP


def answers(table):
    """table: key value -> answer, or -> {model: answer}; an answer is a text or an exception (a callable: called each time)"""
    def fn(v, model, contents):
        a = table.get(v, "OK")
        if isinstance(a, dict):
            a = a.get(model, a.get("*", "OK"))
        return a() if callable(a) else a
    ANSWER["fn"] = fn


def leak_free(text, what, fps_ok=False):
    t = str(text)
    hits = [GK.mask(v) for v in KS if v in t or quote(v, safe="") in t]
    fps = [] if fps_ok else [k["fp"] for k in GK._keys()[0] if k["fp"] in t]
    ok(not hits and not fps, f"{what}: no key value and no fingerprint in it" + (f" - LEAK {hits} {len(fps)} fp" if hits or fps else ""))


try:
    # ================================================================ 1. reading
    print("1. reading the keys")
    reset()
    os.environ["GEMINI_API_KEY_2"] = "AIzaENVcopyOLDerTHANdotenv123456789"   # .env wins over the environment
    os.environ["GEMINI_API_KEY_9"] = KX                                       # env-only
    os.environ["GEMINI_API_KEY_4"] = K4                                       # ... but an empty .env line beats it
    env("﻿" + f"GEMINI_API_KEY=your_gemini_api_key_here\n# my keys\nGEMINI_API_KEY={K1}\n"
        f"GEMINI_API_KEY_2=\"{K2}\"\nexport GEMINI_API_KEY_3={K3}  # the third one\nGEMINI_API_KEY_4=\n"
        f"GEMINI_API_KEY_5=your_gemini_api_key_here\nGEMINI_API_KEY_6=AIzaShort\nGEMINI_API_KEY_7=AIza FAKE with a space 12345678\n"
        f"GEMINI_API_KEY_8={K1}\nYTA_PROXY=http://user:pw@host:1\n")
    ks, dups = GK._keys()
    ok([k["n"] for k in ks] == [1, 2, 3, 9], f"slots 1, 2, 3 and 9 are keys - empty / placeholder / short / spaced skipped "
                                            f"({[k['n'] for k in ks]})")
    ok(ks[0]["value"] == K1 and ks[1]["value"] == K2 and ks[2]["value"] == K3,
       "the LAST line wins (Key 1), quotes (Key 2), export + a comment (Key 3), a BOM before the first line")
    ok(not ks[1]["env"] and ks[3]["env"] and ks[3]["value"] == KX, ".env wins over the environment (Key 2); Key 9 from the environment")
    ok(4 not in [k["n"] for k in ks], "an empty GEMINI_API_KEY_4= line in .env beats an old copy in the environment")
    ok(dups == {8: 1}, f"Key 8 is the same key as Key 1: counted once ({dups})")
    st = GK.status()
    ok(any(r["n"] == 8 and r["state"] == "same" and r["same_as"] == 1 for r in st["keys"]) and st["count"] == 4,
       "status: Key 8 'the same key as Key 1', 4 keys")
    ok("same key as Key 1" in GK._row_words(next(r for r in st["keys"] if r["n"] == 8)), "...said in plain words")
    with open(ENV, "a", encoding="utf-8") as fh:                              # a running process: the page adds a key
        fh.write(f"GEMINI_API_KEY_6={K4}\n")
    ok(any(k["n"] == 6 and k["value"] == K4 for k in GK._keys()[0]), "a key added to .env is seen by a running process (no restart)")
    ok([k["n"] for k in GK.keys()] == [1, 2, 3, 6, 9] and all(set(k) == {"n", "name", "mask", "env"} for k in GK.keys()),
       "keys(): slot order, masks only")
    for k in ("GEMINI_API_KEY_2", "GEMINI_API_KEY_4", "GEMINI_API_KEY_9"):
        os.environ.pop(k, None)
    # review: setup copies .env.example (the placeholder line) and the member set their real key as a Windows user variable
    # (Google's quickstart / Gemini CLI) - on main load_dotenv never overrode it, so the placeholder line must not hide it now
    reset()
    os.environ["GEMINI_API_KEY"] = K4
    env("GEMINI_API_KEY=your_gemini_api_key_here\n# GEMINI_API_KEY_2=\n")
    ks = GK._keys()[0]
    ok([(k["n"], k["env"], k["value"] == K4) for k in ks] == [(1, True, True)],
       "a placeholder GEMINI_API_KEY= line + the key in the system environment: Key 1 = the environment's key (as on main)")
    from studio import preflight as PF
    ok(PF.gemini_key() and not any(l.startswith("GEMINI KEY: NOT SET") for l in PF.gemini_lines()),
       "...preflight sees it: no 'GEMINI KEY: NOT SET'")
    try:
        GK.remove(1)
        got = None
    except GK.KeyRefused as e:
        got = e.code
    ok(got == "env", f"remove(1) of that key -> env (the member removes it in the system settings) ({got})")
    ok(GK.add(K2) == 2 and "GEMINI_API_KEY=your_gemini_api_key_here" in open(ENV, encoding="utf-8").read()
       and [k["n"] for k in GK.keys()] == [1, 2], "add() then takes Key 2 - the placeholder line is never rewritten over the "
                                                   "environment's Key 1")
    env("GEMINI_API_KEY=\n")
    ok(GK.keys() == [], "an EMPTY GEMINI_API_KEY= line (remove() writes it) still beats the environment's copy")
    os.environ.pop("GEMINI_API_KEY", None)

    # ================================================================ 2. classify
    print("2. what Google said")
    C = lambda e, m=None: (GK.classify(e, m) or {}).get("kind")
    ok(C(day_err()) == "day", "429 with quotaId ...PerDay... -> day")
    ok(C(RuntimeError("429 RESOURCE_EXHAUSTED. quotaId GenerateRequestsPerDayPerProjectPerModel-FreeTier")) == "day",
       "a plain error whose text says PerDay -> day (today's test)")
    ok(C(minute_err(value="0")) == "day" and C(_err(429, "RESOURCE_EXHAUSTED", "Quota exceeded for metric x, limit: 0")) == "day",
       "quotaValue \"0\" / 'limit: 0' (no free quota for this model at all) -> day")
    ok(day_err(retry="41s") and C(day_err(retry="41s")) == "day", "a per-day answer WITH a RetryInfo: the day wins")
    secs = lambda e: (GK.classify(e) or {}).get("secs")
    ok(C(minute_err()) == "minute" and secs(minute_err("41s")) == 41 and secs(minute_err("41.5s")) == 41.5,
       "per minute: RetryInfo 41s / 41.5s")
    ok(secs(minute_err(None)) == 60 and secs(minute_err(None, text_delay="12.5")) == 12.5,
       "per minute without a RetryInfo: 'retry in 12.5s' in the text, else 60 s")
    ok(secs(minute_err("2s")) == GK.WAIT_MIN and secs(minute_err("900s")) == GK.WAIT_MAX, "clamped to 5-300 s")
    ok(C(_err(429, "RESOURCE_EXHAUSTED", "Resource has been exhausted (e.g. check quota).")) == "minute",
       "a 429 without any quota detail -> per minute")
    ok(C(invalid_err()) == "auth" and C(expired_err()) == "auth" and C(unauth_err()) == "auth", "400 API_KEY_INVALID / EXPIRED, 401 -> auth")
    ok(C(leaked_err()) == "auth" and C(disabled_err()) == "auth", "403 leaked / API switched off in its project -> auth")
    ok(C(model403_err(M1), M1) == "model403", "403 naming a model -> that model only")
    ok(C(missing_err()) == "missing", "404 -> missing (a model fact, never a rest)")
    ok(GK.classify(location_err()) is None and GK.classify(overloaded_err()) is None and GK.classify(internal_err()) is None,
       "400 location, 503 overloaded, 500 -> None (the caller's own rules)")
    ok(GK.classify(TimeoutError("timed out")) is None and GK.classify(ConnectionError("getaddrinfo failed")) is None
       and GK.classify(ValueError("400 Bad JSON")) is None, "a timeout / the network / another 400 -> None")

    # ================================================================ 3. midnight Pacific
    print("3. the next midnight Pacific (Google's daily reset)")
    import datetime as _dt
    U = lambda *a: _dt.datetime(*a, tzinfo=_dt.timezone.utc).timestamp()
    CASES = [(U(2026, 3, 8, 9, 59, 59), U(2026, 3, 9, 7)),        # 01:59:59 PST on the spring-forward day -> 00:00 PDT
             (U(2026, 3, 8, 10, 0, 0), U(2026, 3, 9, 7)),         # 03:00 PDT
             (U(2026, 3, 8, 7, 30), U(2026, 3, 8, 8)),            # 23:30 PST the evening before -> midnight PST
             (U(2026, 11, 1, 7, 30), U(2026, 11, 2, 8)),          # 00:30 PDT on the fall-back day
             (U(2026, 11, 1, 8, 30), U(2026, 11, 2, 8)),          # 01:30 PDT
             (U(2026, 11, 1, 9, 30), U(2026, 11, 2, 8)),          # 01:30 PST (the hour again)
             (U(2026, 11, 2, 7, 59, 59), U(2026, 11, 2, 8)),      # 23:59:59 PST
             (U(2026, 11, 2, 8, 0, 0), U(2026, 11, 3, 8)),        # exactly midnight -> the NEXT one
             (U(2026, 7, 4, 19), U(2026, 7, 5, 7)),               # summer
             (U(2026, 12, 31, 7, 0), U(2026, 12, 31, 8)),         # 23:00 PST on Dec 30
             (U(2027, 1, 1, 7, 59), U(2027, 1, 1, 8))]            # 23:59 PST on New Year's Eve
    got_zi = [GK.next_reset(t) for t, _ in CASES]
    import zoneinfo
    real_zi = zoneinfo.ZoneInfo

    def _no_tz(*a, **k):
        raise zoneinfo.ZoneInfoNotFoundError("no tzdata (test)")
    zoneinfo.ZoneInfo = _no_tz
    try:
        got_hand = [GK.next_reset(t) for t, _ in CASES]
    finally:
        zoneinfo.ZoneInfo = real_zi
    want = [w for _, w in CASES]
    ok(got_zi == want, f"zoneinfo: {sum(a == b for a, b in zip(got_zi, want))}/{len(want)} instants right (both 2026 DST days, 23:59:59 PT)")
    ok(got_hand == want, f"the by-hand US rule (zoneinfo forced to fail): {sum(a == b for a, b in zip(got_hand, want))}/{len(want)} - "
                         "the same answers")
    import random
    rnd = random.Random(7)
    pts = [U(2026, 1, 1) + rnd.random() * 2 * 365 * 86400 for _ in range(3000)]
    ok(all(GK.next_reset(t) == GK._reset_by_hand(t) for t in pts), "3,000 random instants of 2026-2027: by hand == zoneinfo")

    # ================================================================ 4. the next key
    print("4. a key that rests: the SAME request goes to the next key at once")
    reset()
    env(f"GEMINI_API_KEY={K1}\nGEMINI_API_KEY_2={K2}\n")
    cl = GK.client(log=LOGS.append, tag="[t]")
    answers({K1: {M0: day_err()}, K2: "answer by key 2"})
    with no_sleep():
        r = cl.models.generate_content(model=M0, contents="the same prompt")
    ok(r.text == "answer by key 2" and CALLS == [(K1, M0), (K2, M0)] and GK.last_key_n() == 2,
       f"Key 1 used up today -> Key 2 answered the same request: 2 calls, no sleep ({[(GK.mask(v), m) for v, m in CALLS]})")
    ok(any("today's free limit is used up on Key 1 - Key 2 takes over" in l for l in LOGS), f"its line: {LOGS[-1:]}")
    rs = GK._rests()
    ok(len(rs) == 1 and rs[0]["model"] == M0 and rs[0]["kind"] == "day" and abs(rs[0]["until"] - GK.next_reset()) < 2,
       "Key 1 rests on THAT model until the next midnight Pacific")
    CALLS.clear()
    with no_sleep():
        cl.models.generate_content(model=M1, contents="x")
    ok(CALLS == [(K1, M1)], "...its other models still go to Key 1 first")
    CALLS.clear()
    with no_sleep():
        cl.models.generate_content(model=M0, contents="x")
    ok(CALLS == [(K2, M0)], "...and the rested model goes straight to Key 2 (no call spent on Key 1)")
    # per minute
    reset()
    answers({K1: {M0: minute_err("41s")}, K2: "k2"})
    t0 = time.time()
    with no_sleep():
        r = cl.models.generate_content(model=M0, contents="x")
    rs = GK._rests()
    ok(r.text == "k2" and len(CALLS) == 2 and rs and rs[0]["kind"] == "minute" and 39 <= rs[0]["until"] - t0 <= 43,
       "per minute: Key 1 rests 41 s on that model, Key 2 answered at once")
    # auth: every model
    reset()
    answers({K1: invalid_err(), K2: "k2"})
    with no_sleep():
        cl.models.generate_content(model=M0, contents="x")
        CALLS.clear()
        cl.models.generate_content(model=M2, contents="x")
    rs = GK._rests()
    ok(CALLS == [(K2, M2)] and rs and rs[0]["model"] == "*" and rs[0]["kind"] == "auth" and rs[0]["until"] - time.time() > 23 * 3600,
       "a refused key (API key not valid) rests 24 h on EVERY model")
    refl = [l for l in LOGS if "was refused by Google" in l]
    ok(len(refl) == 1 and GK.mask(K1) in refl[0] and "aistudio.google.com/apikey" in refl[0] and K1 not in refl[0],
       f"...said once, masked, with where to check it: {refl[:1]}")
    # 404: no rest, the next key, then ModelMissing
    reset()
    answers({K1: {M1: missing_err(M1)}, K2: "k2"})
    with no_sleep():
        r = cl.models.generate_content(model=M1, contents="x")
    ok(r.text == "k2" and CALLS == [(K1, M1), (K2, M1)] and not GK._read_disk()[0]["rests"],
       "404 on Key 1: NO rest written, Key 2 asked for the same model")
    answers({K1: {M1: missing_err(M1)}, K2: {M1: missing_err(M1)}})
    CALLS.clear()
    try:
        with no_sleep():
            cl.models.generate_content(model=M1, contents="x")
        got = None
    except GK.ModelMissing as e:
        got = e
    ok(isinstance(got, GK.ModelMissing) and CALLS == [(K2, M1)], f"404 on every key -> ModelMissing (Key 1 not asked again: {len(CALLS)} call)")
    # 5xx / location: untouched
    for name, e in (("503 overloaded", overloaded_err()), ("400 location", location_err()), ("a timeout", TimeoutError("timed out"))):
        reset()
        answers({K1: e, K2: "k2"})
        try:
            with no_sleep():
                cl.models.generate_content(model=M0, contents="x")
            raised = None
        except Exception as x:                                              # noqa: BLE001
            raised = x
        ok(raised is e and CALLS == [(K1, M0)] and not GK._rests(), f"{name}: re-raised untouched, nothing written, no 2nd key asked")

    # ================================================================ 5. every key resting
    print("5. every key resting")
    reset()
    answers({K1: day_err(), K2: day_err()})
    for m in GK.MODELS:
        with contextlib.suppress(GK.Resting):
            cl.models.generate_content(model=m, contents="x")
    t0 = time.time()
    try:
        with no_sleep():
            cl.models.generate_content(model=M0, contents="x")
        got = None
    except GK.Resting as e:
        got = e
    took = time.time() - t0
    hm = time.strftime("%H:%M", time.localtime(GK.next_reset()))
    ok(isinstance(got, GK.Resting) and took < 0.1 and abs(got.until - GK.next_reset()) < 2 and got.kind == "day",
       f"Resting at once ({took * 1000:.0f} ms), until the next midnight Pacific")
    line = GK.why_none(GK.MODELS)
    ok("Keys 1 and 2 rest until" in line and hm in line and "midnight Pacific" in line and not got.soon, f"the one line: {line}")
    ok(not GK.usable(M0) and GK.none_left(GK.MODELS).line == line, "usable() False, none_left() says the same")
    reset()
    answers({K1: minute_err("20s"), K2: minute_err("30s")})
    with contextlib.suppress(GK.Resting):
        cl.models.generate_content(model=M0, contents="x")
    e5 = GK.none_left([M0])
    ok(e5.kind == "minute" and e5.soon and 15 <= e5.until - time.time() <= 21, f"minute rests only -> .soon (until in "
                                                                              f"{e5.until - time.time():.0f} s)")
    reset()
    env("")
    nk = GK.none_left()
    ok(isinstance(nk, GK.NoKey) and "no Gemini key saved" in nk.line, "no key at all -> NoKey with the pc-setup words")
    env(f"GEMINI_API_KEY={K1}\nGEMINI_API_KEY_2={K2}\n")

    # ================================================================ 6. persistence
    print("6. the rests survive a restart and are shared by every process")
    reset()
    answers({K1: {M0: day_err()}, K2: "k2"})
    cl.models.generate_content(model=M0, contents="x")
    probe = ("import json\nfrom studio import gemkeys as GK\n"
             "print(json.dumps({'k0': GK._pick(%r)['n'], 'fp': GK.fp(%r)}))\n" % (M0, K1))
    out = subprocess.run([sys.executable, "-c", probe], capture_output=True, text=True, env=CHILD_ENV, cwd=TMP, timeout=120)
    try:
        pj = json.loads(out.stdout.strip().splitlines()[-1])
    except Exception:                                                       # noqa: BLE001
        pj = {}
    ok(pj.get("k0") == 2, f"a new process picks Key 2 for {M0} (Key 1 rests there) {out.stderr[-200:]}")
    f1 = GK.fp(K1)
    ok(pj.get("fp") == f1 and f1 != K1 and K1[:8] not in f1 and len(f1) == 16, "the fingerprint is not the key and the same in two processes")
    raw = open(GK._state_path(), encoding="utf-8").read()
    leak_free(raw, "state.json (fingerprints only - its job)", fps_ok=True)
    d = json.loads(raw)
    d["rests"].append({"fp": "deadbeefdeadbeef", "model": M2, "until": time.time() - 5, "kind": "minute", "why": "", "at": 0})
    open(GK._state_path(), "w", encoding="utf-8").write(json.dumps(d))
    GK._rest({"fp": "feedfacefeedface"}, M3, time.time() + 60, "minute", "x")
    d2 = GK._read_disk()[0]
    ok(not any(r["fp"] == "deadbeefdeadbeef" for r in d2["rests"]) and any(r["fp"] == "feedfacefeedface" for r in d2["rests"])
       and any(r["fp"] == f1 for r in d2["rests"]), "an expired rest is dropped at the next write, the others stay")
    open(GK._state_path(), "w", encoding="utf-8").write("{ not json")
    GK._ST.update(sig=None, data=None)
    ok(GK._rests() == [] and GK.usable(M0), "a state file that does not parse = no rests (bookkeeping never stops a plan)")

    # ================================================================ 7. concurrency
    print("7. two processes x 8 threads writing at once")
    reset()
    writer = os.path.join(TMP, "writer.py")
    open(writer, "w", encoding="utf-8").write(
        "import sys, threading, time\nfrom studio import gemkeys as GK\nbase = int(sys.argv[1])\n"
        "def w(i):\n    GK._rest({'fp': 'fp%04d' % (base + i)}, 'm', time.time() + 600, 'minute', 'x')\n"
        "ts = [threading.Thread(target=w, args=(i,)) for i in range(32)]\n[t.start() for t in ts]\n[t.join() for t in ts]\n"
        "print('LOCAL', len(GK._LOCAL))\n")
    bad_reads, held, nreads, stop = [0], [0], [0], threading.Event()

    def reader():                                                   # (Windows refuses an open during a writer's swap now and
        while not stop.is_set():                                    # then: never half a file - the pool keeps its copy then)
            try:
                with open(GK._state_path(), encoding="utf-8") as fh:
                    json.load(fh)
                nreads[0] += 1
            except FileNotFoundError:
                pass
            except PermissionError:
                held[0] += 1
            except ValueError:
                bad_reads[0] += 1
            REAL_SLEEP(0.002)
    os.makedirs(STATE, exist_ok=True)
    rt = threading.Thread(target=reader, daemon=True)
    rt.start()
    ps = [subprocess.Popen([sys.executable, writer, str(b)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=CHILD_ENV,
                           cwd=TMP) for b in (0, 1000)]
    outs = [p.communicate(timeout=180) for p in ps]
    stop.set(); rt.join(5)
    got = {r["fp"] for r in GK._read_disk()[0]["rests"]}
    want = {"fp%04d" % (b + i) for b in (0, 1000) for i in range(32)}
    ok(want <= got and len(want) == 64, f"all 64 rests in the file ({len(want & got)}/64) {[o[1][-150:] for o in outs if o[1]]}")
    ok(bad_reads[0] == 0 and nreads[0] > 0, f"every read during the writes was whole JSON ({nreads[0]} reads, {bad_reads[0]} bad, "
                                            f"{held[0]} refused by Windows during a swap)")
    lk = os.path.join(STATE, "state.lock")
    open(lk, "w").write("99999999 0")
    os.utime(lk, (time.time() - 60, time.time() - 60))
    t0 = time.time()
    ok(GK._update(lambda d: None) and time.time() - t0 < 1.0 and not os.path.exists(lk), "a 60 s old lock (dead writer) is broken")
    open(lk, "w").write(f"{os.getpid()} {time.time()}")
    res = {}
    th = threading.Thread(target=lambda: res.update(ok=GK._update(lambda d: d["rests"].append(
        {"fp": "waited00waited00", "model": "m", "until": time.time() + 60, "kind": "minute", "why": "", "at": 0})), t=time.time()))
    t0 = time.time()
    th.start()
    REAL_SLEEP(0.4)
    ok(th.is_alive(), "a fresh lock is waited for (the writer still waits after 0.4 s)")
    os.remove(lk)
    th.join(5)
    ok(res.get("ok") and res["t"] - t0 >= 0.39 and any(r["fp"] == "waited00waited00" for r in GK._read_disk()[0]["rests"]),
       f"...and it writes once the lock is gone ({res.get('t', 0) - t0:.2f} s)")

    # ================================================================ 8. masks / scrub / status / CLI
    print("8. masks, scrub, status, the command line")
    reset()
    os.environ["GEMINI_API_KEY_9"] = KX
    env(f"GEMINI_API_KEY={K1}\nGEMINI_API_KEY_2={K2}\nGEMINI_API_KEY_3={K3}\n")
    ok(GK.mask(K1) == K1[:4] + "..." + K1[-4:] and GK.mask(K1) == "AIza..." + K1[-4:], f"mask: {GK.mask(K1)}")
    txt = f"key={K1} url=https://x/?key={quote(KX, safe='')} raw {KX} and {K3}"
    sc = GK.scrub(txt)
    ok(K1 not in sc and KX not in sc and quote(KX, safe="") not in sc and K3 not in sc and sc.count("[key hidden]") == 4,
       f"scrub hides every saved value, also URL-quoted: {sc}")
    ok(GK.scrub("no key here") == "no key here" and GK.scrub(None) == "", "scrub leaves other text alone")
    answers({K2: invalid_err()})
    with contextlib.suppress(Exception):
        GK.client(log=LOGS.append).models.generate_content(model=M0, contents="x")   # Key 1 answers: no rest
    GK._rest(GK._keys()[0][1], "*", time.time() + 3600, "auth", "API key not valid. Please pass a valid API key.")
    GK._rest(GK._keys()[0][2], M0, GK.next_reset(), "day", "quota")
    st = GK.status()
    leak_free(json.dumps(st), "status()")
    states = {r["n"]: r["state"] for r in st["keys"]}
    ok(states == {1: "ok", 2: "refused", 3: "partly", 9: "ok"} and next(r for r in st["keys"] if r["n"] == 9)["env"],
       f"states: works / refused / partly resting / env-only ({states})")
    cli = subprocess.run([sys.executable, "-m", "studio.gemkeys", "status"], capture_output=True, text=True, env={**CHILD_ENV,
                         "GEMINI_API_KEY_9": KX}, cwd=TMP, timeout=120)
    leak_free(cli.stdout + cli.stderr, "`gemkeys status`")
    ok(cli.returncode == 0 and GK.mask(K1) in cli.stdout and "refused by Google" in cli.stdout and "partly resting" in cli.stdout
       and "set in your system settings" in cli.stdout and "share one limit" in cli.stdout, f"`status`: {cli.stdout.strip()[:400]}")
    cli = subprocess.run([sys.executable, "-m", "studio.gemkeys", "add"], capture_output=True, text=True, env=CHILD_ENV, cwd=TMP,
                         timeout=120, stdin=subprocess.DEVNULL)
    ok(cli.returncode == 2 and "Gemini keys box" in cli.stdout and "never in a chat" in cli.stdout,
       "`add` outside the member's own terminal: never a prompt - the page box or their own window")
    cli = subprocess.run([sys.executable, "-m", "studio.gemkeys", "rests", "clear", "2"], capture_output=True, text=True, env=CHILD_ENV,
                         cwd=TMP, timeout=120)
    GK._ST.update(sig=None, data=None)
    ok(cli.returncode == 0 and not any(r["fp"] == GK.fp(K2) for r in GK._rests()) and any(r["fp"] == GK.fp(K3) for r in GK._rests()),
       "`rests clear 2`: Key 2's rests forgotten, Key 3's kept")
    rows = GK.check()
    leak_free(json.dumps(rows), "check()")
    ok([r["check"] for r in rows] == ["ok", "auth", "ok", "ok"] and not any(r["fp"] == GK.fp(K3) for r in GK._rests()),
       f"check(): one tiny call per key - an answer lifts its rests (Key 3), a refused key says so ({[r['check'] for r in rows]})")
    ok(all(t == GK.CHECK_TIMEOUT_MS for v, t in MADE[-4:]), "check(): a 30 s timeout")
    os.environ.pop("GEMINI_API_KEY_9", None)

    # ================================================================ 9. .env add / remove
    print("9. adding / removing a key in .env")
    reset()
    base = ("﻿# my settings\r\nGEMINI_API_KEY=your_gemini_api_key_here\r\nYTA_PROXY=http://alice:fakePw0rd@127.0.0.1:9101"
            "\r\n\r\n# fish\r\nFISH_API_KEY=abc  # mine\r\n")
    with open(ENV, "w", encoding="utf-8", newline="") as fh:
        fh.write(base)
    GK._ENV.update(sig=None, vals={})
    before = open(ENV, "rb").read()
    n1 = GK.add(K1)
    after = open(ENV, "rb").read()
    ok(n1 == 1 and after == before.replace(b"GEMINI_API_KEY=your_gemini_api_key_here", f"GEMINI_API_KEY={K1}".encode()),
       "Key 1: the placeholder line rewritten IN PLACE, every other byte as it was (BOM, CRLF, comments, the proxy line)")
    n2 = GK.add(" " + K2 + " ")
    a2 = open(ENV, "rb").read()
    ok(n2 == 2 and a2 == after + f"GEMINI_API_KEY_2={K2}\r\n".encode(), "Key 2 appended at the end in the file's own line ending")
    for bad, code in ((K2, "dup"), ("not a key!", "bad"), ("AIzaShort", "bad"), ("", "bad")):
        try:
            GK.add(bad)
            got = None
        except GK.KeyRefused as e:
            got = (e.code, e.n)
        ok(got and got[0] == code and (code != "dup" or got[1] == 2), f"add({GK.mask(bad) if bad else repr(bad)}) refused: {got}")
    GK.remove(2)
    a3 = open(ENV, "rb").read()
    ok(a3 == after + b"GEMINI_API_KEY_2=\r\n" and [k["n"] for k in GK.keys()] == [1], "remove(2): its line empty (beats an old copy in "
                                                                                    "os.environ), the rest byte for byte")
    ok(GK.add(K3) == 2 and open(ENV, "rb").read() == after + f"GEMINI_API_KEY_2={K3}\r\n".encode(), "a removed slot is reused in place")
    for i in range(3, 10):
        GK.add("AIzaFAKEfill" + str(i) * 27)
    try:
        GK.add(K4)
        got = None
    except GK.KeyRefused as e:
        got = e.code
    ok(got == "full" and len(GK.keys()) == 9, "9 keys saved -> full")
    try:
        GK.remove(5); GK.remove(5)
        got = None
    except GK.KeyRefused as e:
        got = e.code
    ok(got == "none", "removing an empty slot -> none")
    os.environ["GEMINI_API_KEY_5"] = K4
    env(open(ENV, encoding="utf-8", newline="").read().replace("GEMINI_API_KEY_5=\r\n", ""))
    try:
        GK.remove(5)
        got = None
    except GK.KeyRefused as e:
        got = e.code
    ok(got == "env", "a key set in the system settings (not in .env) -> env: the member removes it there")
    os.environ.pop("GEMINI_API_KEY_5", None)
    ok(not glob.glob(ENV + ".*tmp") and not glob.glob(os.path.join(TMP, "*.tmp")), "no temp file left next to .env (it holds a key)")
    if os.name != "nt":
        env("")
        os.remove(ENV)
        GK.add(K1)
        ok(os.stat(ENV).st_mode & 0o777 == 0o600, ".env made by add() is owner-only (0600)")

    # ================================================================ 10. plan_gemini
    print("10. studio.plan_gemini through the pool")
    from studio import plan_gemini as PG
    reset()
    env(f"GEMINI_API_KEY={K1}\nGEMINI_API_KEY_2={K2}\n")
    SHOTS = json.dumps([{"start": 0.0, "kind": "video", "queries": ["boat harbour"], "must_show": "a boat", "overlays": []}])
    answers({K1: {M0: day_err(M0)}, K2: SHOTS})
    logs = []
    with no_sleep():
        out = PG._ask(PG._client(), "plan it", logs.append)
    ok(out and out[0]["queries"] == ["boat harbour"] and CALLS == [(K1, M0), (K2, M0)] and PG._LAST.key == 2,
       "_ask: Key 1's day used up -> Key 2 answered the same prompt at once")
    ok(any("[plan] gemini-3.5-flash: today's free limit is used up on Key 1 - Key 2 takes over" in l for l in logs),
       f"...the plan's log says it: {[l for l in logs if 'Key' in l][:1]}")
    answers({K1: day_err(), K2: day_err()})
    for m in GK.MODELS:
        with contextlib.suppress(GK.Resting):
            GK.client().models.generate_content(model=m, contents="x")
    t0 = time.time()
    try:
        with no_sleep():
            PG._ask(PG._client(), "plan it", logs.append)
        got = None
    except RuntimeError as e:
        got = e
    ok(got is not None and str(got).startswith("Gemini planning failed:") and "until" in str(got) and time.time() - t0 < 1,
       f"every key resting on every model: RuntimeError at once ({time.time() - t0:.2f} s): {str(got)[:160]}")
    try:
        with no_sleep():
            PG.detect_subject(PG._client(), [{"s": 0, "text": "The boat sailed."}], logs.append)
        got = None
    except GK.Resting as e:
        got = e
    ok(isinstance(got, GK.Resting), "detect_subject re-raises Resting (never a silent '' subject)")
    PROJ = os.path.join(TMP, "projects", "gk_selftest_boat")
    os.makedirs(PROJ)
    words, t = [], 0.0
    for i in range(70):
        for w in f"Sentence {i} about the boat harbour.".split():
            words.append({"w": w, "s": round(t, 2), "e": round(t + 0.3, 2)}); t += 0.4
    json.dump({"duration": round(t, 2), "words": words}, open(os.path.join(PROJ, "words.json"), "w", encoding="utf-8"))
    cp = subprocess.run([sys.executable, "-m", "studio.plan_gemini", "gk_selftest_boat"], capture_output=True, text=True, env=CHILD_ENV,
                        cwd=TMP, timeout=300)
    one = [l for l in cp.stdout.splitlines() if l.startswith("[plan] Gemini can't plan now:")]
    ok(cp.returncode == 3 and len(one) == 1 and "plan_agents split gk_selftest_boat" in one[0] and "until" in one[0]
       and "today's free limit is used up" in one[0]
       and "Traceback" not in cp.stderr, f"`python -m studio.plan_gemini`: exit 3 + ONE line ({cp.returncode}): {one[:1]} {cp.stderr[-300:]}")
    leak_free(cp.stdout + cp.stderr, "plan_gemini's console output")
    reset()
    many = json.dumps([{"start": round(i * 1.6, 1), "kind": "video", "queries": [f"boat harbour {i}"], "must_show": "a boat in a harbour",
                        "overlays": []} for i in range(60)])
    def plan_answer(v, model, contents):
        if v == K1:
            return day_err(model)
        if isinstance(contents, str) and contents.startswith(PG.SUBJECT_Q[:30]):
            return "Boat"
        return many if "part 1 of" in str(contents) else "[]"
    ANSWER["fn"] = plan_answer
    cwd0 = os.getcwd()
    os.chdir(TMP)
    logs = []
    try:
        with no_sleep():
            plan = PG.make_plan("gk_selftest_boat", log=logs.append)
    except Exception as e:                                                  # noqa: BLE001
        plan = None
        logs.append(f"ERROR {e!r}")
    finally:
        os.chdir(cwd0)
    part = [l for l in logs if re.search(r"part \d+/\d+ answered \(\d+ shots, by gemini-[\w.-]+, Key 2\)", l)]
    ok(plan is not None and part, f"make_plan logs the key that answered: {part[:1] or logs[-3:]}")
    leak_free("\n".join(logs), "make_plan's log")

    # ================================================================ 11. qc_gemini
    print("11. studio.qc_gemini: every key resting -> it stops at once")
    from studio import qc_gemini as QC
    from PIL import Image
    reset()
    QP = os.path.join(TMP, "projects", "gk_selftest_qc")
    os.makedirs(os.path.join(QP, "_thumbs")); os.makedirs(os.path.join(QP, "media"))
    shots, reg = [], {}
    for i in range(1, 14):
        shots.append({"id": i, "kind": "video", "must_show": f"a boat {i}", "queries": [f"boat {i}"]})
        open(os.path.join(QP, "media", f"shot_{i}.mp4"), "wb").write(b"x")
        reg[str(i)] = {"platform": "youtube", "file": f"media/shot_{i}.mp4", "kind": "video"}
        Image.new("RGB", (40, 22), (i * 9, 50, 90)).save(os.path.join(QP, "_thumbs", f"{i}.jpg"))
    json.dump({"shots": shots}, open(os.path.join(QP, "plan.json"), "w"))
    json.dump(reg, open(os.path.join(QP, "sources.json"), "w"))
    env(f"GEMINI_API_KEY={K1}\n")
    seen = {"n": 0}

    def qc_answer(v, model, contents):
        seen["n"] += 1
        return '{"bad": [{"id": 3, "why": "talking head"}]}' if seen["n"] == 1 else day_err(model)
    ANSWER["fn"] = qc_answer
    os.chdir(TMP)
    qlog = []
    try:
        with no_sleep():
            res = QC.check("gk_selftest_qc", log=qlog.append)
    finally:
        os.chdir(cwd0)
    stopl = [l for l in qlog if l.startswith("[qc] Gemini can't check footage now:")]
    ok(res == {3: "talking head"} and stopl and "checked 12 of 13 clips" in stopl[0] and "until" in stopl[0],
       f"the 1st chunk checked, then every model used up: stopped at once with its line, the partial result kept ({stopl[:1]})")
    ok(seen["n"] == 1 + len(GK.MODELS), f"one call per model for the 2nd chunk, then no more ({seen['n']} calls)")

    # ================================================================ 12. the page API
    print("12. the page's Gemini keys box (app/gemkeys_api.py)")
    reset()
    env(f"GEMINI_API_KEY={K1}\n")
    from flask import Flask
    from app import gemkeys_api as GA
    fa = Flask("gk_selftest")
    fa.register_blueprint(GA.bp)
    c = fa.test_client()
    H = {"X-Studio": "1", "Origin": "http://localhost:8765"}
    g = c.get("/api/gemini")
    gj = g.get_json()
    leak_free(g.get_data(as_text=True), "GET /api/gemini")
    ok(g.status_code == 200 and gj["count"] == 1 and gj["keys"][0]["mask"] == GK.mask(K1) and "value" not in gj["keys"][0]
       and "fp" not in gj["keys"][0], f"GET: the keys masked ({gj['keys'][0].get('mask')}), count {gj['count']}")
    ok(c.post("/api/gemini", json={"add": K2}).status_code == 403, "POST without X-Studio -> 403")
    ok(c.post("/api/gemini", json={"add": K2}, headers={"X-Studio": "1", "Origin": "https://evil.example"}).status_code == 403,
       "POST from another web site -> 403")
    ok(c.post("/api/gemini", data="x" * 2000, headers={**H, "Content-Type": "application/json"}).status_code == 413, "over 1 KB -> 413")
    answers({K2: "OK"})
    r = c.post("/api/gemini", json={"add": K2}, headers=H)
    rj = r.get_json()
    leak_free(r.get_data(as_text=True), "POST add")
    ok(r.status_code == 200 and rj.get("added") == 2 and rj.get("mask") == GK.mask(K2) and rj.get("check") == "ok"
       and len(rj.get("keys") or []) == 2, f"add: Key 2 saved, its mask + the check's code ({rj.get('added')}, {rj.get('check')})")
    ok(f"GEMINI_API_KEY_2={K2}" in open(ENV, encoding="utf-8").read(), "...written to .env")
    r = c.post("/api/gemini", json={"add": K2}, headers=H)
    ok(r.get_json().get("error") == "dup" and r.get_json().get("n") == 2, "the same key again -> dup")
    r = c.post("/api/gemini", json={"add": "not a key"}, headers=H)
    ok(r.get_json().get("error") == "bad", "not a key -> bad")
    answers({K1: invalid_err()})
    r = c.post("/api/gemini", json={"check": 1}, headers=H)
    rj = r.get_json()
    leak_free(r.get_data(as_text=True), "POST check")
    ok(rj.get("checked", {}).get("check") == "auth" and next(k for k in rj["keys"] if k["n"] == 1)["state"] == "refused",
       f"check Key 1: refused by Google -> its row says so ({rj.get('checked')})")
    r = c.post("/api/gemini", json={"remove": 2}, headers=H)
    ok(r.status_code == 200 and [k["n"] for k in r.get_json()["keys"]] == [1] and K2 not in open(ENV, encoding="utf-8").read(),
       "remove Key 2")
    src = open(os.path.join(ROOT, "app", "server.py"), encoding="utf-8").read()
    ok("from app.gemkeys_api import bp" in src and re.search(r"register_blueprint\(_gemkeys_bp\)", src), "registered in app/server.py")

    # ================================================================ 13. preflight
    print("13. studio.preflight")
    from studio import preflight as PF
    reset()
    env("")
    ok(any(l.startswith("GEMINI KEY: NOT SET") and "Gemini keys box" in l for l in PF.gemini_lines()),
       "no key: GEMINI KEY: NOT SET (+ the box on the page)")
    env(f"GEMINI_API_KEY={K1}\nGEMINI_API_KEY_2={K2}\nGEMINI_API_KEY_3={K3}\n")
    ok(PF.gemini_lines() == [], "3 keys, all fine: no line")
    GK._rest(GK._keys()[0][1], M0, GK.next_reset(), "day", "quota")
    ls = PF.gemini_lines()
    ok(len(ls) == 1 and ls[0].startswith("GEMINI KEYS: 3 - 1 resting until") and "Key 2" in ls[0] and "share one limit" in ls[0],
       f"1 resting: {ls}")
    GK._rest(GK._keys()[0][2], "*", time.time() + 3600, "auth", "API key not valid. Please pass a valid API key.")
    ls = PF.gemini_lines()
    ok(len(ls) == 1 and "Key 3 (" + GK.mask(K3) + ") was refused by Google" in ls[0] and "aistudio.google.com/apikey" in ls[0],
       f"a refused key: {ls}")
    leak_free("\n".join(ls), "preflight's line")

    # ================================================================ 14. scrubbers
    print("14. every secret scrubber")
    from studio import bugreport as BR, addons as AD
    reset()
    os.environ["GEMINI_API_KEY_8"] = KX
    env(f"GEMINI_API_KEY={K1}\nGEMINI_API_KEY_2={K2}\n")
    rep = BR.scrub(f"GEMINI_API_KEY_2={K2}\nGEMINI_API_KEY_9=\"{K3}\"\ntraceback: bad value {KX} here\nGEMINI_API_KEY={K1}")
    ok(K2 not in rep and K3 not in rep and KX not in rep and K1 not in rep, f"bugreport.scrub: {rep!r}")
    AD.antivirus = lambda p: (False, True, "antivirus skipped (selftest)")

    def pkg(name, kind, files):
        p = os.path.join(TMP, name + ".ybaddon")
        man = {"format": 1, "id": name, "name": name, "kind": kind, "version": "1", "author": "selftest", "description": "x",
               "files": {n: AD._sha(b) for n, b in files.items()}}
        with zipfile.ZipFile(p, "w") as z:
            z.writestr("manifest.json", json.dumps(man))
            for n, b in files.items():
                z.writestr(n, b)
        return p
    theme = b"THEME = {'accent': '#ff0000'}\nTEMPLATES = []\n"
    clean = AD.scan(pkg("gk_clean", "style", {"theme.py": theme, "planner.md": b"Plan a map for every place."}))
    ok(clean["ok"], f"a clean style add-on passes ({clean['block']})")
    s1 = AD.scan(pkg("gk_style", "style", {"theme.py": theme, "planner.md": b"notes\nGEMINI_API_KEY_7=AIzaSomethingSomethingLong1234\n"}))
    ok(not s1["ok"] and any("planner.md" in b for b in s1["block"]), f"a STYLE add-on's planner .md with GEMINI_API_KEY_7=... is blocked "
                                                                    f"({s1['block'][:1]})")
    s2 = AD.scan(pkg("gk_preset", "preset", {"preset.json": json.dumps({"notes": "use " + KX}).encode()}))
    ok(not s2["ok"] and any("your own Gemini key" in b for b in s2["block"]), f"a preset .json with this PC's own key (another format) "
                                                                            f"is blocked ({s2['block'][:1]})")
    leak_free(json.dumps(s1) + json.dumps(s2), "the add-on scan's report")
    # review: setup's placeholder is no secret - a member with no key (only .env.example's line, also copied into os.environ by
    # python-dotenv) exports a guide that quotes it: never 'contains your own Gemini key', never [key hidden] in a log
    os.environ.pop("GEMINI_API_KEY_8", None)
    env("GEMINI_API_KEY=your_gemini_api_key_here\n")
    os.environ["GEMINI_API_KEY_3"] = "your_gemini_api_key_here"
    ok(GK.scrub("replace your_gemini_api_key_here with your key") == "replace your_gemini_api_key_here with your key",
       "scrub leaves setup's placeholder as it is")
    s3 = AD.scan(pkg("gk_guide", "guide", {"guide.md": b"Open .env and replace your_gemini_api_key_here with your own key."}))
    ok(not any("Gemini key" in b for b in s3["block"]), f"a guide add-on quoting the placeholder is not 'your own Gemini key' "
                                                      f"({s3['block'][:1]})")
    env("GEMINI_API_KEY=AIza FAKE with a space 12345678\n")
    ok("FAKE with a space" not in GK.scrub("pasted AIza FAKE with a space 12345678 here"),
       "...a pasted-wrong value (spaced, not a usable key) is still hidden")
    os.environ.pop("GEMINI_API_KEY_3", None)
    os.environ["GEMINI_API_KEY_8"] = KX
    env(f"GEMINI_API_KEY={K1}\nGEMINI_API_KEY_2={K2}\n")
    from app import jobs as JB
    JD = os.path.join(TMP, "jobsproj")
    JB.PROJ = JD
    os.makedirs(os.path.join(JD, "gk_job"))
    JB.log({"slug": "gk_job"}, f"[plan] something said {K1} and {KX}")
    jl = open(os.path.join(JD, "gk_job", "job.log"), encoding="utf-8").read()
    ok(K1 not in jl and KX not in jl and "[key hidden]" in jl, "app.jobs.log writes the line scrubbed (job.log feeds the page and bug "
                                                               "reports)")
    os.environ.pop("GEMINI_API_KEY_8", None)

    # ================================================================ 15. config.py
    print("15. config.py (the old main.py pipeline)")
    env(f"GEMINI_API_KEY=\nGEMINI_API_KEY_2={K2}\n")
    cp = subprocess.run([sys.executable, "-c", "import config, os; print('SAME' if config.GEMINI_API_KEY == os.environ['GK_WANT'] "
                         "else 'OTHER')"], capture_output=True, text=True, env={**CHILD_ENV, "GK_WANT": K2}, cwd=TMP, timeout=300)
    ok(cp.returncode == 0 and "SAME" in cp.stdout, f"only GEMINI_API_KEY_2 set: no exit, config.GEMINI_API_KEY = that key "
                                                   f"({cp.returncode}) {cp.stderr[-200:]}")
    leak_free(cp.stdout + cp.stderr, "config.py's output")

    # ================================================================ 16. AI Studio's new "AQ." keys
    print("16. AI Studio's new \"AQ.\" keys (bugs mwh39uy2 / mwgh2dep, 2026-11-15)")
    reset()
    env(f"GEMINI_API_KEY={K1}\n")
    answers({})

    def add_code(v):
        try:
            return GK.add(v)
        except GK.KeyRefused as e:
            return e.code
    got = add_code(KQ)
    ok(got == 2 and f"GEMINI_API_KEY_2={KQ}\n" in open(ENV, encoding="utf-8").read() and [k["n"] for k in GK.keys()] == [1, 2],
       f"add(): an AQ.-shaped key (dots inside) is saved as Key 2 ({got})")
    ok(GK.mask(KQ) == "AQ.A..." + KQ[-4:] and [k["mask"] for k in GK.keys()] == [GK.mask(K1), GK.mask(KQ)],
       f"its mask: {GK.mask(KQ)} (the first 4 and the last 4 characters, as for AIza...)")
    leak_free(json.dumps(GK.status()), "status() with an AQ. key")
    for bad in ("not a key!", "AIzaShort", "", "AQ.Ab8FAKEshort", "AQ.Ab8 FAKE with a space " + "k9" * 10,
                "https://aistudio.google.com/apikey"):
        got = add_code(bad)
        ok(got == "bad", f"add({GK.mask(bad) if bad else repr(bad)}) is still refused as not a key ({got})")
    sc = GK.scrub(f"Traceback: key={KQ} url=https://x/?key={quote(KQ, safe='')}")
    ok(KQ not in sc and sc.count("[key hidden]") == 2, f"scrub hides the saved AQ. key by value: {sc}")
    rep = BR.scrub(f"GEMINI_API_KEY_2={KQ}\ntraceback: bad value {KQ} here")
    ok(KQ not in rep, f"bugreport.scrub hides the saved AQ. key (by value): {rep!r}")
    r = c.post("/api/gemini", json={"add": KQ3}, headers=H)
    rj = r.get_json() or {}
    leak_free(r.get_data(as_text=True), "POST add of an AQ. key")
    ok(r.status_code == 200 and rj.get("added") == 3 and rj.get("mask") == GK.mask(KQ3) and rj.get("check") == "ok",
       f"the page's Save: an AQ. key saved as Key 3 and checked ({r.status_code}, {rj.get('error') or rj.get('added')}, "
       f"{rj.get('check')})")
    import getpass
    real_gp, real_cp, outs = getpass.getpass, GK._can_prompt, {}
    GK._can_prompt = lambda: True                                # the member's own terminal: `add` asks for the key hidden
    try:
        for paste in ("not a key!", KQ4):
            getpass.getpass = lambda prompt="", paste=paste: paste
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = GK.main(["add"])
            outs[paste] = (rc, buf.getvalue())
    finally:
        getpass.getpass, GK._can_prompt = real_gp, real_cp
    rc, out = outs["not a key!"]
    ok(rc == 1 and "starts with AQ. or AIza and has no spaces" in out,
       f"`gemkeys add` of a bad paste names both shapes: {out.strip()}")
    rc, out = outs[KQ4]
    leak_free(out, "`gemkeys add` of an AQ. key")
    ok(rc == 0 and f"Key 4 saved ({GK.mask(KQ4)})" in out and f"Key 4 {GK.mask(KQ4)}: works" in out,
       f"`gemkeys add` of an AQ. key: saved as Key 4 and checked ({out.strip()[:200]})")
    s4 = AD.scan(pkg("gk_style_aq", "style", {"theme.py": theme, "planner.md": f"notes\nGEMINI_API_KEY_7={KQ2}\n".encode()}))
    ok(not s4["ok"] and any("planner.md" in b and "API key" in b for b in s4["block"]),
       f"the add-on scan blocks a GEMINI_API_KEY_7=AQ.... line - a key this PC never saved ({s4['block'][:1]})")
    s5 = AD.scan(pkg("gk_guide_aq", "guide", {"guide.md": f"Paste this one: {KQ2} - it works.".encode()}))
    ok(not s5["ok"] and any("guide.md" in b and "API key" in b for b in s5["block"]),
       f"...and a bare AQ. value in a guide ({s5['block'][:1]})")
    s6 = AD.scan(pkg("gk_guide_aq_words", "guide", {"guide.md": b"New Gemini keys start with AQ. and hold dots, like AQ.Ab12... - "
                                                                b"paste yours in the Gemini keys box. See FAQ.gemini_keys_and_the_box"
                                                                b"_on_HOME and aq.notes_about_gemini_keys_v2.txt"}))
    ok(not any("API key" in b or "Gemini key" in b for b in s6["block"]),
       f"a guide that only names AQ. keys in words passes (also FAQ.xxx / a lower-case aq.xxx file name) ({s6['block'][:1]})")
    leak_free(json.dumps(s4) + json.dumps(s5) + json.dumps(s6), "the add-on scan's report on AQ. keys")
    # 2026-11-15 review: an AQ. key right after an escape - a .json's \n \t \r\n \u00a0 (json.dumps writes a new line in the notes
    # as a backslash and an n), a .py string's \n \x0a, a link's %3D - has a letter or a digit right before its "A": the old
    # word-start rule let it pass, while the AIza rule stopped the same spot. KQ2 is never saved: only the shape rule can stop it
    def key_block(r, n):
        return any(n in b and "API key" in b for b in r["block"])
    esc = [("preset.json", "preset", json.dumps({"name": "x", "style": "gamehype", "niche": "", "plan": {},
                                                 "planner_notes": "tips\n" + KQ2}, indent=1, ensure_ascii=False), "\\n"),
           ("preset.json", "preset", json.dumps({"planner_notes": "tips\t" + KQ2}), "\\t"),
           ("preset.json", "preset", json.dumps({"planner_notes": "tips\r\n" + KQ2}), "\\r\\n"),
           ("preset.json", "preset", json.dumps({"planner_notes": "tips" + chr(0xa0) + KQ2}), "\\u00a0 (ensure_ascii)"),
           ("catalog.json", "format", json.dumps({"name": "x", "promise": "my key:\n" + KQ2}), "a format's field, \\n"),
           ("theme.py", "style", theme.decode() + "NOTES = 'gemini:\\n" + KQ2 + "'\n", "a Python string, \\n"),
           ("theme.py", "style", theme.decode() + "NOTES = 'gemini:\\x0a" + KQ2 + "'\n", "a Python string, \\x0a"),
           ("guide.md", "guide", "Test it at https://x.example/check?key%3D" + KQ2 + " first.", "a link's %3D")]
    reps = []
    for i, (n, kind, text, how) in enumerate(esc):
        reps.append(AD.scan(pkg(f"gk_aq_esc{i}", kind, {n: text.encode()})))
        ok(not reps[-1]["ok"] and key_block(reps[-1], n),
           f"the add-on scan blocks an AQ. key right after an escape: {how} in {n} ({reps[-1]['block'][:1]})")
    AD.OUT, AD._author = os.path.join(TMP, "addons_out"), (lambda: "member")   # never the gh login (network), never ROOT/addons_out
    notes = "Plan a map for every place, and a slow push on every photo. " * 9   # 540 characters: past the card's 400
    with contextlib.redirect_stdout(io.StringIO()):
        px = AD.export_preset("Gk Aq Notes", "gamehype", notes=notes + "\n" + KQ2)
    with zipfile.ZipFile(px) as zz:
        card = json.loads(zz.read("manifest.json"))["description"]
    reps.append(AD.scan(px))
    ok(KQ2 not in card and not reps[-1]["ok"] and key_block(reps[-1], "preset.json"),
       f"`export preset` with long notes, then a new line and an AQ. key: the card stops before the key, and preset.json is "
       f"blocked ({reps[-1]['block'][:1]})")
    reps.append(AD.scan(pkg("gk_aq_esc_words", "guide", {"guide.json": json.dumps(
        {"see": "New keys start with AQ.\nFAQ.gemini_keys_and_the_box_on_HOME\taq.notes_about_gemini_keys_v2.txt"}).encode()})))
    ok(not any("API key" in b or "Gemini key" in b for b in reps[-1]["block"]),
       f"...while FAQ.xxx and a lower-case aq.xxx right after an escape still pass ({reps[-1]['block'][:1]})")
    leak_free(json.dumps(reps), "the add-on scan's report on AQ. keys after an escape")
    for code in ("en", "de", "nl", "es", "fr", "pt-BR", "ar"):
        d = json.load(open(os.path.join(ROOT, "app", "static", "i18n", f"{code}.json"), encoding="utf-8"))
        both = [k for k in ("idx.gem.placeholder", "idx.gem.err_bad") if "AQ." in d.get(k, "") and "AIza" in d.get(k, "")]
        ok(len(both) == 2, f"{code}.json: the box's placeholder and its 'not a Gemini API key' line name both shapes, AQ. and AIza "
                           f"({both})")
    html = open(os.path.join(ROOT, "app", "static", "index.html"), encoding="utf-8").read()
    ok('placeholder="paste the key (it starts with AQ. or AIza)"' in html,
       "index.html: the box's fallback placeholder names both shapes")

    # ================================================================ 17. check()'s own client
    print("17. check() keeps its own client for its call (bug mwgh2dep, 2026-11-15)")
    reset()
    env(f"GEMINI_API_KEY={K1}\nGEMINI_API_KEY_2={K2}\n")
    answers({})
    MADE.clear()
    rows = GK.check()
    ok([r["check"] for r in rows] == ["ok", "ok"] and not any("closed" in r["why"] for r in rows),
       f"check(): a working key says works - never 'no answer this time (... the client has been closed.)' "
       f"({[(r['check'], r['why'][:70]) for r in rows]})")
    ok(len(MADE) == 2 and not GK._CL and len(CONNS) == 2 and all(x.closed for x in CONNS),
       f"...each key on a fresh client of its own (its own timeout, not the pool's cached client), closed right after "
       f"({len(MADE)} made, {len(GK._CL)} cached, {sum(x.closed for x in CONNS)} closed)")
    reset()
    env(f"GEMINI_API_KEY={K1}\n")

    def cache_emptied(v, model, contents):
        GK._CL.clear()                                           # another thread's 65th client empties the cache meanwhile
        return "answered"
    ANSWER["fn"] = cache_emptied
    try:
        got = GK.client().models.generate_content(model=M0, contents="x").text
    except Exception as e:                                                  # noqa: BLE001
        got = f"{type(e).__name__}: {e}"
    ok(got == "answered", f"a pool request keeps its client while another thread empties the client cache ({got})")
    import socket
    from google import genai as GG
    from google.genai import types as GT
    sk = socket.socket()
    sk.bind(("127.0.0.1", 0))
    dead = sk.getsockname()[1]
    sk.close()                                                   # nothing listens there: refused at once - never the network
    seen, real_classify, fake_make = [], GK.classify, GK._make_client
    GK.classify = lambda e, model=None: (seen.append(e), real_classify(e, model))[1]
    GK._make_client = lambda v, t: GG.Client(vertexai=False, api_key=v, http_options=GT.HttpOptions(
        timeout=t, base_url=f"http://127.0.0.1:{dead}/", client_args={"trust_env": False}))   # trust_env: no proxy of this PC
    reset()
    env(f"GEMINI_API_KEY={K1}\n")
    t0 = time.time()
    try:
        rows = GK.check(1)
    finally:
        GK.classify, GK._make_client = real_classify, fake_make
    e0, why = (seen[0] if seen else None), (rows[0]["why"] if rows else "")
    ok(len(rows) == 1 and rows[0]["check"] == "error" and "closed" not in why and e0 is not None and "Connect" in type(e0).__name__,
       f"a REAL google-genai client against a dead localhost port: a connection error, never 'the client has been closed' "
       f"({type(e0).__name__ if e0 else None}: {why[:80]}, {time.time() - t0:.1f} s)")
    leak_free(json.dumps(rows), "check() through the real client")
    # 2026-11-15 review: What's new says what the old check did - it never asked Google, so EVERY key read "no answer", a key
    # Google refuses too: never that a refused key "still" said so, never that everyone's keys were fine all along
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    ent = next((e for e in wn if isinstance(e, dict) and e.get("id") == "2026-11-15-gemini-aq-keys"), {})
    txt = " ".join([ent.get("title", "")] + ent.get("items", []))
    en = json.load(open(os.path.join(ROOT, "app", "static", "i18n", "en.json"), encoding="utf-8"))
    ok(ent and "for every key" in txt and "refused by Google" in txt and "refused by Google" in en.get("idx.gem.check_auth", "")
       and "still says so" not in txt and not re.search(r"your keys were (all )?fine", txt, re.I),
       "What's new: the old check said \"no answer\" for every key, and a refused key now says \"refused by Google\" (the box's "
       "own words) - never that it \"still\" said so, never that every key was fine all along")
finally:
    time.sleep = REAL_SLEEP
    shutil.rmtree(TMP, ignore_errors=True)

if BAD:
    print(f"FAILED {len(BAD)} of {N[0]} checks:", *BAD, sep="\n  ")
    sys.exit(1)
print(f"ALL OK ({N[0]} checks)")
