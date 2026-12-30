"""Tokens per step (2026-11-28, the token audit's S15 - item 7 of the token savers handoff) - a dry run, fully offline: a stand-in
claude (a script that answers like `claude -p --output-format json`), a temp projects/ folder and a stand-in Claude Code record
(CLAUDE_CONFIG_DIR in a temp folder) - never the real studio, never this PC's own chats, no network, no real Claude call.

  .venv\\Scripts\\python.exe tools\\token_ledger_selftest.py      -> "ALL OK (N checks)" or the first failed check

1 headless.reply: claude's JSON result object -> its "result" text (what the text output printed) + its tokens (modelUsage summed
  over the models, else usage); --verbose's list; plain text, a reply that is itself a JSON list, junk = the text as it is, no
  counts; an error subtype is never taken for a reply
2 headless.run with the stand-in claude (a real process): --output-format json, the reply text as before, its tokens in the video's
  effort.json under counting(); a failed run counts too, a timeout counts as "not reported"; no counting() = nothing written
3 run_many: the caller's counting() reaches its worker threads, a job's own "count" wins (the assembly line: Line._run_headless gives
  each job its part's step - review of part 2 = part p2, a request of the whole video none), two callers at once never mix their
  steps, a pool thread never keeps a step; the [agents] line says the tokens
4 the ledger: totals / ledger_lines / report / show per step (an Autopilot video's too); a fake page run's per-step tokens - the
  before / after number (before: effort.json held no token at all)
5 the chat's own count: progress.json's trail, app.status start -> done, Claude Code's record read (numbers only, once per message
  id, sub-agents apart, only the chat's time on the video, a deep sub-agent folder too, a record too big = nothing written), step by
  step (the trail, the ledger's open review), python -m studio.effort chat; the ledger's span stays the STEPS' clock (never the
  chat's own start / done, never a run's token count); done reads the record for CHAT_DONE_S at most, `effort chat` for CHAT_MAX_S;
  the CHAT line says what it counts: every chat of the studio folder in that time (a second chat, the night shift's own run)
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, datetime, io, json, os, re, shutil, sys, tempfile, threading, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ["YTA_NO_AUTOPILOT"] = "1"
TMP = tempfile.mkdtemp(prefix="token_ledger_selftest_")
HOME = os.path.join(TMP, "claude_home")
os.environ["CLAUDE_CONFIG_DIR"] = HOME                 # (Claude Code's own folder: a stand-in - never this PC's real chats)
os.environ["YTA_NO_SUGGEST"] = "1"                     # (app.status done's NEXT STEP block, 2026-11-30: never this studio's own
#                                                        suggestion ledger, projects/.suggest.json)
N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}", flush=True)


def out_of(fn, *a, **k):
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        try:
            fn(*a, **k)
        except SystemExit as e:
            if e.code not in (None, 0):
                print(f"EXIT: {e.code}")
    return b.getvalue()


from studio import headless as H, effort as EF, progress as PR          # noqa: E402

PROJ = os.path.join(TMP, "projects")
os.makedirs(PROJ)
os.chdir(TMP)                                                            # (studio.effort finds projects/<slug> of the folder it runs in)


def project(slug, options=None):
    d = os.path.join(PROJ, slug)
    os.makedirs(d, exist_ok=True)
    json.dump({"id": slug, "slug": slug, "title": slug, "created": time.time(), "status": "running",
               "options": dict({"style": "documentary", "accent": "#F5A524", "captions": False}, **(options or {})), "stages": {}},
              open(os.path.join(d, "job.json"), "w", encoding="utf-8"))
    return d


def events(slug):
    p = os.path.join(PROJ, slug, "effort.json")
    return (json.load(open(p, encoding="utf-8")).get("events") or []) if os.path.exists(p) else []


def toks(slug, step=None):
    return [e for e in events(slug) if e.get("do") == "tokens" and (step is None or e.get("step") == step)]


# ================================================================== 1. headless.reply
print("1. headless.reply: claude's JSON answer -> the reply text + its tokens")
R1 = {"type": "result", "subtype": "success", "is_error": False, "result": "[{\"id\": 3, \"ok\": true}]", "num_turns": 2,
      "usage": {"input_tokens": 1, "cache_read_input_tokens": 1, "cache_creation_input_tokens": 1, "output_tokens": 1},
      "modelUsage": {"claude-sonnet-x": {"inputTokens": 10, "outputTokens": 200, "cacheReadInputTokens": 30000,
                                         "cacheCreationInputTokens": 4000},
                     "claude-haiku-x": {"inputTokens": 5, "outputTokens": 7, "cacheReadInputTokens": 0, "cacheCreationInputTokens": 0}}}
t, u = H.reply(json.dumps(R1))
ok(t == R1["result"] and u == {"tok_in": 15, "tok_read": 30000, "tok_write": 4000, "tok_out": 207, "tokens": 34222},
   "the result object: its 'result' text exactly, the tokens of every model it called (modelUsage summed, before usage)")
t, u = H.reply(json.dumps(dict(R1, modelUsage={})))
ok(t == R1["result"] and u == {"tok_in": 1, "tok_read": 1, "tok_write": 1, "tok_out": 1, "tokens": 4}, "no modelUsage: its usage")
t, u = H.reply(json.dumps([{"type": "system"}, {"type": "assistant"}, dict(R1, result="from the list")]) + "\n")
ok(t == "from the list" and u["tokens"] == 34222, "--verbose's list of messages: the result object at its end")
ok(H.reply("OK\n") == ("OK\n", None) and H.reply('[{"id": 3, "ok": true}]') == ('[{"id": 3, "ok": true}]', None)
   and H.reply('{"rows": [1]}') == ('{"rows": [1]}', None) and H.reply("{broken") == ("{broken", None) and H.reply("") == ("", None)
   and H.reply(None) == ("", None),
   "plain text (a stand-in or an older claude), a reply that is itself JSON (rows, an object), junk: the text as it is, no counts")
t, u = H.reply("Warning: something claude printed first\n" + json.dumps(dict(R1, result="after a warning line")) + "\n")
t2, u2 = H.reply('{"note": "a log line"}\n' + json.dumps(dict(R1, result="after a JSON log line")) + "\n")
ok(t == "after a warning line" and u["tokens"] == 34222 and t2 == "after a JSON log line" and u2["tokens"] == 34222
   and H.reply("Note: plain words\nOK\n") == ("Note: plain words\nOK\n", None),
   "a line printed before claude's one-line JSON (words, or another JSON line): the JSON is still the answer (plain lines alone "
   "stay the reply as they are)")
t, u = H.reply(json.dumps({"type": "result", "subtype": "error_max_turns", "is_error": True, "num_turns": 3,
                           "usage": {"input_tokens": 9, "output_tokens": 1}}))
ok(t == "claude stopped (error_max_turns)" and u == {"tok_in": 9, "tok_read": 0, "tok_write": 0, "tok_out": 1, "tokens": 10},
   "an error subtype: its own words (never an empty or a made-up reply) and the tokens it used")
ok(H.reply(json.dumps({"type": "result", "result": "x", "usage": {"note": "none"}})) == ("x", None),
   "a result that reports no count: None (never a made-up 0)")

# ================================================================== 2. headless.run with a stand-in claude (a real process)
print("2. headless.run: --output-format json, the reply as before, its tokens in effort.json")
FB = os.path.join(TMP, "fakebin")
os.makedirs(FB)
LOGF = os.path.join(TMP, "fake_claude.log")
open(os.path.join(FB, "fake.py"), "w", encoding="utf-8").write(r'''
import json, os, sys, time
args, data = sys.argv[1:], sys.stdin.read()
open(os.environ["TL_FAKE_LOG"], "a", encoding="utf-8").write(json.dumps({"args": args, "cwd": os.getcwd()}) + "\n")
if "SLEEP" in data:
    time.sleep(60)
reply = "OK" if "Reply OK" in data else "ANSWER " + data[:20]
if "--output-format" not in args:
    print(reply); sys.exit(0)
if "FAIL" in data:
    print(json.dumps({"type": "result", "subtype": "success", "is_error": True, "result": "Claude AI usage limit reached",
                      "usage": {"input_tokens": 5, "cache_read_input_tokens": 0, "cache_creation_input_tokens": 100, "output_tokens": 2}}))
    sys.exit(1)
print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": reply, "num_turns": 1,
                  "usage": {"input_tokens": 1, "output_tokens": 1},
                  "modelUsage": {"claude-sonnet-x": {"inputTokens": len(data), "outputTokens": 300, "cacheReadInputTokens": 20000,
                                                     "cacheCreationInputTokens": 5000}}}))
''')
if os.name == "nt":                                    # (npm's layout: claude.cmd -> the program)
    FAKE = os.path.join(FB, "claude.cmd")
    open(FAKE, "w").write(f"@echo off\r\n\"{sys.executable}\" \"{os.path.join(FB, 'fake.py')}\" %*\r\n")
else:
    FAKE = os.path.join(FB, "claude")
    open(FAKE, "w").write(f"#!/bin/sh\nexec \"{sys.executable}\" \"{os.path.join(FB, 'fake.py')}\" \"$@\"\n")
    os.chmod(FAKE, 0o755)
os.environ["TL_FAKE_LOG"] = LOGF
H.exe = lambda: FAKE
tok = lambda prompt: len(prompt) + 300 + 20000 + 5000   # noqa: E731 - the stand-in's count for a prompt

V = project("tl_vid")
with H.counting("tl_vid", "plan", V):
    out = H.run("hello there", tools="")
last = json.loads(open(LOGF, encoding="utf-8").read().strip().splitlines()[-1])
a_ = last["args"]
ok(out == "ANSWER hello there" and "--output-format" in a_ and a_[a_.index("--output-format") + 1] == "json"
   and "--no-session-persistence" in a_ and os.path.samefile(last["cwd"], tempfile.gettempdir()),
   "the run asks for claude's JSON answer and returns the reply text exactly (no session kept, the temp folder as before)")
ev = toks("tl_vid", "plan")
ok(len(ev) == 1 and ev[0]["tokens"] == tok("hello there") and ev[0]["tok_in"] == len("hello there") and ev[0]["tok_read"] == 20000
   and ev[0]["tok_write"] == 5000 and ev[0]["tok_out"] == 300 and ev[0]["tok_runs"] == 1 and ev[0]["model"] == "sonnet"
   and "tok_unread" not in ev[0] and isinstance(ev[0].get("secs"), int),
   "its tokens -> step 'plan' of projects/tl_vid/effort.json: input / cache read / cache write / output, one run, the model")
with H.counting("tl_vid", "plan", V):
    try:
        H.run("FAIL please"); err = None
    except RuntimeError as e:
        err = str(e)
ev = toks("tl_vid", "plan")
ok(err == "Claude AI usage limit reached" and len(ev) == 2 and ev[1]["tokens"] == 107,
   "a failed run: claude's own words in the error (never the raw JSON) - and the tokens it used are counted")
t0 = time.time()
with H.counting("tl_vid", "plan", V):
    try:
        H.run("SLEEP please", timeout=3); terr = None
    except H.AgentTimeout as e:
        terr = e
ev = toks("tl_vid", "plan")
ok(terr is not None and time.time() - t0 < 40 and len(ev) == 3 and ev[2].get("tok_unread") == 1 and ev[2]["tok_runs"] == 1
   and "tokens" not in ev[2],
   "a run stopped at its timeout counts as a run whose tokens were not reported (never a made-up 0)")
n0 = len(events("tl_vid"))
ok(H.run("Reply OK") == "OK" and len(events("tl_vid")) == n0,
   "a run with no counting() (a script, a niche answer, the login check) writes nothing")
plain = os.path.join(FB, "plain.cmd" if os.name == "nt" else "plain")
if os.name == "nt":
    open(plain, "w").write("@echo off\r\necho OK\r\n")
else:
    open(plain, "w").write("#!/bin/sh\necho OK\n"); os.chmod(plain, 0o755)
H.exe = lambda: plain
with H.counting("tl_vid", "plan", V):
    o_plain = H.run("Reply OK")
ev = toks("tl_vid", "plan")
ok(o_plain.strip() == "OK" and len(ev) == 4 and ev[3].get("tok_unread") == 1,
   "a claude that answers in plain text (a stand-in, an older one): its reply as before, the run counted as 'not reported'")
H.exe = lambda: FAKE

# ================================================================== 3. run_many: threads, a job's own count, two callers at once
print("3. run_many: the caller's step reaches its agents; a job's own count wins; no mixing")
logs = []
jobs = [{"name": f"b{i}", "prompt": f"batch {i} " + "x" * (10 * i), "tools": ""} for i in (1, 2, 3)]
with H.counting("tl_vid", "review", V):
    ans = H.run_many(jobs, parallel=2, log=logs.append)
ev = toks("tl_vid", "review")
ok(all(isinstance(v, str) and v.startswith("ANSWER batch") for v in ans.values()) and len(ev) == 3
   and sorted(e["tokens"] for e in ev) == sorted(tok(j["prompt"]) for j in jobs),
   "run_many under counting(): each agent's tokens land in step 'review' (its worker threads carry the caller's step)")
ok(len(logs) == 3 and all(re.search(r"^\[agents\] b\d: done in \d+ s, [\d,]+ tokens$", x) for x in logs),
   "the [agents] line of each agent says its tokens after its seconds")
look = {"slug": "tl_vid", "step": "look2", "root": V, "part": "p2"}
with H.counting("tl_vid", "review", V):
    H.run_many([{"name": "x1", "prompt": "a", "count": look}, {"name": "x2", "prompt": "b"}], parallel=1, log=lambda m: None)
ok(len(toks("tl_vid", "look2")) == 1 and toks("tl_vid", "look2")[0]["part"] == "p2" and len(toks("tl_vid", "review")) == 4,
   "a job's own count wins (the assembly line's agents: their part's step); the next job of the same pool thread goes back to "
   "the caller's step")
n0 = len(events("tl_vid"))
H.run_many([{"name": "y1", "prompt": "a", "count": look}, {"name": "y2", "prompt": "b"}], parallel=1, log=lambda m: None)
ok(len(events("tl_vid")) == n0 + 1, "no counting() and one job with a count: only that job is counted (a pool thread keeps no step)")
from studio import assembly as AS                                        # noqa: E402
asm_seen = []


def asm_many(jobs, parallel=None, log=None):
    asm_seen.extend(j.get("count") for j in jobs)                        # (each job's own count - what run_many counts it under)
    return {}


pf_ = os.path.join(TMP, "asm_b1.prompt.md")
open(pf_, "w", encoding="utf-8").write("look at the sheet and answer")
ln_, rm_ = AS.Line.__new__(AS.Line), H.run_many                         # (a Line with its slug only: no plan, no thread)
ln_.slug, H.run_many = "tl_vid", asm_many
try:
    ln_._run_headless([pf_], "review", 2)
    ln_._run_headless([pf_], "look2", 0)
finally:
    H.run_many = rm_
asm_to = lambda step, part: {"slug": "tl_vid", "step": step, "root": os.path.join("projects", "tl_vid"), "part": part}  # noqa: E731
ok(asm_seen == [asm_to("review", "p2"), asm_to("look2", None)],
   "the assembly line's headless agents (Line._run_headless) carry their own count: part 2's review -> step 'review', part 'p2'; "
   "k = 0 (a request of the whole video) -> step 'look2', no part; root projects/<slug>")
V2 = project("tl_vid2")
bar = threading.Barrier(2)


def caller(slug, step, root, prompt):
    with H.counting(slug, step, root):
        bar.wait()
        H.run_many([{"name": "c1", "prompt": prompt}, {"name": "c2", "prompt": prompt + "!"}], parallel=2, log=lambda m: None)


th = [threading.Thread(target=caller, args=("tl_vid", "cards", V, "one")),
      threading.Thread(target=caller, args=("tl_vid2", "review", V2, "two"))]
for x in th:
    x.start()
for x in th:
    x.join()
ok(len(toks("tl_vid", "cards")) == 2 and len(toks("tl_vid2", "review")) == 2 and not toks("tl_vid2", "cards")
   and all(e["step"] == "cards" for e in toks("tl_vid") if e.get("tokens") in (tok("one"), tok("one!"))),
   "two callers at once (a studio thread per video): each one's agents count to its own video and step, never the other's")

# ================================================================== 4. the ledger: totals, lines, report, show
print("4. the ledger: tokens per step in totals / ledger_lines / report / show")
T = EF.totals("tl_vid", V)
want_plan = tok("hello there") + 107
ok(T["steps"]["plan"]["tokens"] == want_plan and T["steps"]["plan"]["tok_runs"] == 4 and T["steps"]["plan"]["tok_unread"] == 2
   and T["steps"]["review"]["tok_runs"] == 4 and T["steps"]["look2"]["tok_runs"] == 2 and T["tokens"] == sum(
       int(s.get("tokens") or 0) for s in T["steps"].values()),
   "totals(): per step its tokens, its runs, the runs that reported no count; 'tokens' = every step's")
LL = EF.ledger_lines("tl_vid", V)
ok(LL and "tokens in the studio's own Claude runs" in LL[0] and any(x.strip().startswith("plan") and "(4 run(s))" in x
                                                                   and "2 run(s) reported no count" in x for x in LL),
   "ledger_lines(): the total and each step's tokens, runs and 'reported no count' - plain lines")
U = project("tl_unread")
EF.ledger("tl_unread", "look2", U, do="tokens", tok_runs=1, tok_unread=1)
ok(any("look2" in x and "0 tokens (1 run(s))" in x and "1 run(s) reported no count" in x for x in EF.ledger_lines("tl_unread", U))
   and "look2 tok_runs" in out_of(EF.main, ["report", "tl_unread"]),
   "a step whose only run reported no count: its lines say so (never a crash of app.status show)")
AP = project("tl_ap", {"autopilot": True})
with H.counting("tl_ap", "plan", AP):
    H.run_many([{"name": "c1", "prompt": "plan part one"}, {"name": "c2", "prompt": "plan part two"}], log=lambda m: None)
o_ = out_of(EF.main, ["tl_ap"])
ok("no effort choice on this kind of request yet" in o_ and "LEDGER" in o_ and re.search(r"plan\s+.*tokens \(2 run\(s\)\)", o_),
   "python -m studio.effort <slug> of an Autopilot / page video (no effort choice): its ledger's tokens all the same")
# the before / after number: a fake page run (the planners + the footage check of the page pipeline, headless)
PG = project("tl_page", {"autopilot": True})
planners = [{"name": f"c{k}", "prompt": f"plan the shots of part {k}: " + "the words of this part. " * (60 * k)} for k in (1, 2, 3)]
checks = [{"name": f"b{k}", "prompt": "footage batch " * (40 * k)} for k in (1, 2)]
with H.counting("tl_page", "plan", PG):
    H.run("the subject of this video in two words", timeout=60)
    H.run_many(planners, log=lambda m: None)
with H.counting("tl_page", "review", PG):
    H.run_many(checks, log=lambda m: None)
o_ = out_of(EF.main, ["report", "tl_page"])
row = lambda lab: next((x.split()[-1] for x in o_.splitlines() if x.startswith(lab + " ")), None)   # noqa: E731
want_p = tok("the subject of this video in two words") + sum(tok(j["prompt"]) for j in planners)
want_r = sum(tok(j["prompt"]) for j in checks)
ok(row("plan tokens") == str(want_p) and row("plan tok_runs") == "4" and row("review tokens") == str(want_r)
   and row("review tok_runs") == "2" and row("tokens, the studio's Claude runs") == str(want_p + want_r),
   f"python -m studio.effort report: a fake page run's tokens per step (plan {want_p:,} in 4 runs, review {want_r:,} in 2) - "
   f"before this change effort.json held no token at all")
print(f"  NUMBER item 7: a fake page run (subject call + 3 planners + 2 footage-check agents) -> effort.json: plan {want_p:,} "
      f"tokens / 4 runs, review {want_r:,} tokens / 2 runs, {want_p + want_r:,} in all (before: 0 recorded - only seconds in the log)")

# ================================================================== 5. the chat's own count
print("5. the chat's own count: Claude Code's record, numbers only, step by step")
PR.ROOT = TMP                                                            # (progress.json of the temp projects/)
os.makedirs(os.path.join(PROJ, "tl_prog"))
for st, pct in (("plan", 10), ("plan", 60), ("footage", 0), ("footage", 40), ("linecheck", 5), ("footage", 80)):
    PR.set("tl_prog", st, pct, quiet=True)
trail = json.load(open(os.path.join(PROJ, "tl_prog", "progress.json"), encoding="utf-8")).get("trail")
ok([s for _t, s in trail] == ["plan", "footage", "linecheck", "footage"] and all(isinstance(t, float) for t, _s in trail)
   and trail == sorted(trail, key=lambda x: x[0]),
   "progress.json keeps a trail: when each step began (a step set again is no new entry; a redo going back is)")
iso = lambda t: datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"   # noqa: E731
SECRET = "the member's own words in the chat 7f3a"


def call(at, mid, tokens, side=False, typ="assistant", extra=None):
    u = {"input_tokens": 1, "cache_read_input_tokens": tokens - 11, "cache_creation_input_tokens": 4, "output_tokens": 6,
         "server_tool_use": {"web_search_requests": 0}}
    d = {"parentUuid": None, "isSidechain": side, "type": typ, "sessionId": "s1", "timestamp": iso(at),
         "message": {"id": mid, "type": "message", "role": "assistant", "model": "claude-opus-x",
                     "content": [{"type": "text", "text": SECRET}], "usage": u}}
    d.update(extra or {})
    return json.dumps(d) + "\n"


FOLDER = os.path.join(TMP, "studio_folder")                              # (the studio's folder the chat ran in)
SD = os.path.join(HOME, "projects", re.sub(r"[^A-Za-z0-9]", "-", os.path.abspath(FOLDER)))
os.makedirs(SD)
ok(EF.sessions_dir(FOLDER) == SD and EF.sessions_dir(os.path.join(TMP, "elsewhere")) is None,
   "Claude Code's record of the studio folder's chats: CLAUDE_CONFIG_DIR/projects/<the folder, every other character as '-'>")
T0 = time.time() - 5000
C = project("tl_chat")
json.dump({"v": 1, "effort": "full", "events": [
    {"step": "chat", "do": "start", "at": T0}, {"step": "review", "do": "split", "at": T0 + 550, "agents": 2},
    {"step": "review", "do": "merge", "at": T0 + 700, "misses": 1}, {"step": "chat", "do": "done", "at": T0 + 1200}]},
    open(os.path.join(C, "effort.json"), "w", encoding="utf-8"))
json.dump({"steps": {}, "current": "render", "trail": [[T0 + 100, "plan"], [T0 + 300, "footage"], [T0 + 500, "linecheck"],
                                                       [T0 + 900, "render"]]}, open(os.path.join(C, "progress.json"), "w"))
with open(os.path.join(SD, "s1.jsonl"), "w", encoding="utf-8") as fh:
    fh.write(call(T0 - 50, "m0", 999))                                    # before the chat started this video
    fh.write(call(T0 + 10, "m1", 1000))                                   # start (before the first step)
    fh.write(call(T0 + 150, "m2", 2000)); fh.write(call(T0 + 150.2, "m2", 2000))   # one call, two content blocks
    fh.write(json.dumps({"type": "user", "timestamp": iso(T0 + 151), "message": {"role": "user", "content": "assistant usage"}}) + "\n")
    fh.write("{broken line with \"assistant\" and \"usage\"\n")
    fh.write(call(T0 + 600, "m3", 3000))                                  # inside the review's open window
    fh.write(call(T0 + 800, "m4", 4000))                                  # the line check after the merge
    fh.write(call(T0 + 1000, "m5", 5000))                                 # the render
    fh.write(call(T0 + 1300, "m6", 6000))                                 # after done
DEEP = os.path.join(SD, "s1", "subagents", "workflows", "w" * 120)
os.makedirs(EF._long(DEEP))
with open(EF._long(os.path.join(DEEP, "agent-a1.jsonl")), "w", encoding="utf-8") as fh:
    fh.write(call(T0 + 160, "s1", 500, side=True))
with open(os.path.join(SD, "old.jsonl"), "w", encoding="utf-8") as fh:
    fh.write(call(T0 + 200, "o1", 7777))
os.utime(os.path.join(SD, "old.jsonl"), (T0 - 3600, T0 - 3600))       # (last written before the video: never read)
ch = EF.chat_count("tl_chat", C, folder=FOLDER)
ok(ch and ch["calls"] == 5 and ch["tokens"] == 15000 and ch["side_calls"] == 1 and ch["side_tokens"] == 500
   and ch["tok_in"] == 5 and ch["tok_write"] == 20 and ch["tok_out"] == 30 and ch["tok_read"] == 15000 - 55,
   "the chat's calls in its time on the video only (from start to done), each counted once (its message id), the sub-agent's "
   "call apart, a record last written before the video never read, a deep sub-agent folder read too (Windows' long paths)")
ok({k: (v["calls"], v["tokens"], v["side_calls"]) for k, v in ch["steps"].items()} ==
   {"start": (1, 1000, 0), "plan": (1, 2000, 1), "review": (1, 3000, 0), "linecheck": (1, 4000, 0), "render": (1, 5000, 0)},
   "step by step: before the first step = start, then the progress trail's step, the ledger's own review while it is open")
raw = open(os.path.join(C, "effort.json"), encoding="utf-8").read()
ok(json.loads(raw)["chat"]["calls"] == 5 and SECRET not in raw and "claude-opus-x" not in raw and "s1.jsonl" not in raw,
   "effort.json 'chat' holds numbers and step names only - never a word of the chat, a model or a file of the record")
LL = EF.ledger_lines("tl_chat", C)
ok(any(x.startswith("  CHAT (Claude Code's own record") and "5 call(s)" in x and "sub-agents 1 call(s)" in x for x in LL)
   and any(x.strip().startswith("render") and "chat 1 call(s) 5,000 tokens" in x for x in LL),
   "ledger_lines(): the chat's total + its sub-agents, and each step's chat calls and tokens")
cl = next((x for x in LL if x.startswith("  CHAT (")), "")
ok(cl.endswith(" - every chat of this studio folder counts in that time (a second chat open then, the night shift's own run)")
   and "other work in that chat" not in cl,
   "the CHAT line says what it counts: every chat of the studio folder in that time - a second chat open then, the night shift's "
   "own run (Claude Code's record of the folder does not say which chat made the video)")
o_ = out_of(EF.main, ["report", "tl_chat"])
ok(re.search(r"^chat calls\s+5$", o_, re.M) and re.search(r"^chat tokens\s+15000$", o_, re.M)
   and re.search(r"^render chat tokens\s+5000$", o_, re.M) and re.search(r"^chat sub-agent tokens\s+500$", o_, re.M),
   "report: the chat's calls / tokens and its tokens per step, side by side")
SP = project("tl_span")
json.dump({"v": 1, "effort": "full", "events": [
    {"step": "chat", "do": "start", "at": T0}, {"step": "plan", "do": "tokens", "at": T0 + 100, "tokens": 5, "tok_runs": 1},
    {"step": "review", "do": "split", "at": T0 + 550, "agents": 2},
    {"step": "review", "do": "tokens", "at": T0 + 600, "tokens": 7, "tok_runs": 1},
    {"step": "review", "do": "merge", "at": T0 + 700}, {"step": "chat", "do": "done", "at": T0 + 1200}]},
    open(os.path.join(SP, "effort.json"), "w", encoding="utf-8"))
T_c, T_s = EF.totals("tl_chat", C), EF.totals("tl_span", SP)
ok(T_c["span"] == 2.5 and T_c["steps"]["chat"]["minutes"] == 20.0 and T_s["span"] == 2.5 and T_s["tokens"] == 12
   and T_s["steps"]["review"]["minutes"] == 2.5 and EF.totals("tl_page", PG)["span"] == 0.0
   and re.search(r"^clock, ledger span \(min\)\s+2\.5$", o_, re.M) and re.search(r"^chat minutes\s+20$", o_, re.M),
   "the ledger's span stays the clock of the STEPS (the review's split -> merge: 2.5 min) - the chat's own start / done (20 min: "
   "its own 'chat minutes' row) and a run's token count never stretch it, so a project copied after its footage for a Full / "
   "Faster comparison still compares its steps")
with open(os.path.join(SD, "s1.jsonl"), "a", encoding="utf-8") as fh:
    for i in range(2100):
        fh.write(json.dumps({"type": "user", "n": i}) + "\n")
keep = dict(json.load(open(os.path.join(C, "effort.json"), encoding="utf-8"))["chat"])
real_calls = EF.chat_calls
EF.chat_calls = lambda wins, folder=None, max_s=EF.CHAT_MAX_S: real_calls(wins, folder, max_s=0)
try:
    gave_up = EF.chat_count("tl_chat", C, folder=FOLDER)
finally:
    EF.chat_calls = real_calls
ok(gave_up is None and json.load(open(os.path.join(C, "effort.json"), encoding="utf-8"))["chat"] == keep,
   "a record too big to read in time: no count written (never a half count), the last one kept")
ok(EF.chat_count("tl_vid", V, folder=FOLDER) is None and "chat" not in json.load(open(os.path.join(V, "effort.json"))),
   "a video the chat never started (the page / Autopilot made it): no chat count")
# app.status start -> done on a real request: the chat's window written, its count at done (the studio's own folder's record)
from app import status as STA                                            # noqa: E402
import yta_license as YL                                                 # noqa: E402
from studio import renderer as RR                                        # noqa: E402
STA.PROJ = PROJ
keep_us, keep_rr = YL.update_stop, RR.ensure
YL.update_stop = lambda *a, **k: None
RR.ensure = lambda *a, **k: {"state": "ok", "line": ""}
SDR = os.path.join(HOME, "projects", re.sub(r"[^A-Za-z0-9]", "-", os.path.abspath(EF.ROOT)))
os.makedirs(SDR, exist_ok=True)
D2 = project("tl_done")
seen_max, real_calls = [], EF.chat_calls
EF.chat_calls = lambda wins, folder=None, max_s=EF.CHAT_MAX_S: (seen_max.append(max_s), real_calls(wins, folder, max_s))[1]
try:
    out_of(STA.main, ["start", "tl_done"])
    lines_after_start = EF.ledger_lines("tl_done", D2)
    ts = time.time()
    time.sleep(0.3)
    with open(os.path.join(SDR, "chat.jsonl"), "w", encoding="utf-8") as fh:
        fh.write(call(ts + 0.1, "d1", 1234)); fh.write(call(ts + 0.2, "d2", 4321, side=True))
        fh.write(call(ts + 999, "d3", 99999))                              # (later than done: never counted)
    time.sleep(0.3)
    o_done = out_of(STA.main, ["done", "tl_done", "tl_done/out/tl_done.mp4"])
    o_chat = out_of(EF.main, ["chat", "tl_done"])
finally:
    YL.update_stop, RR.ensure = keep_us, keep_rr
    EF.chat_calls = real_calls
L2 = json.load(open(os.path.join(D2, "effort.json"), encoding="utf-8"))
ok([(e["step"], e["do"]) for e in L2["events"]] == [("chat", "start"), ("chat", "done")] and L2["chat"]["calls"] == 1
   and L2["chat"]["tokens"] == 1234 and L2["chat"]["side_tokens"] == 4321 and "tl_done done" in o_done,
   "app.status start / done mark the chat's time on the video; done counts it by itself from Claude Code's record (silent)")
ok(not any(x in o_done for x in ("CHAT (", "tokens", "LEDGER")), "done prints no token line (the count waits in effort.json)")
ok(lines_after_start == [] and any(x.startswith("  CHAT (") for x in EF.ledger_lines("tl_done", D2)),
   "after start alone (only the chat's own start event): no LEDGER lines yet - app.status show stays as it was; after done: the CHAT "
   "line")
ok(seen_max == [EF.CHAT_DONE_S, EF.CHAT_MAX_S] and 0 < EF.CHAT_DONE_S <= 15 < EF.CHAT_MAX_S,
   f"app.status done reads the record for at most {EF.CHAT_DONE_S} s (a delivery never waits a minute for a count - a record that "
   f"takes longer: nothing written); python -m studio.effort chat counts it with the full {EF.CHAT_MAX_S} s ({seen_max})")
o_ = o_chat
ok("CHAT (Claude Code's own record" in o_ and "1 call(s)" in o_ and "EXIT" in out_of(EF.main, ["chat"])
   and "no chat count" in out_of(EF.main, ["chat", "tl_ap"]),
   "python -m studio.effort chat <slug>: the count again + the ledger; usage without a slug; a video the chat never started says so")

os.chdir(ROOT)                                                           # (Windows never removes the folder a process stands in)
shutil.rmtree(EF._long(TMP) if os.name == "nt" else TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)")
