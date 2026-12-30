"""CLAUDE.md + the Claude Code skills (.claude/skills/<name>/SKILL.md): the shape that keeps every rule in front of Claude - no
network, nothing written.

  .venv\\Scripts\\python.exe tools\\claude_md_selftest.py     -> "ALL OK (N checks)" or every failed check

Claude Code (2.1.321) loads the CLAUDE.md of the folder it was opened in WHOLE in every request - that root one is never cut by
default; only a NESTED one (the studio's, when Claude was opened in a parent folder) is cut to max(40,000, the context window x 5 %
x 3-4) characters ("Only the start of this file is shown"; 2.1.317: 40,000 in a 200K-context session, 150,000 in a 1M one).
2026-11-10 the 412,000-character one (~106k tokens) went whole into every request of a session opened in the studio folder, while
a parent-folder session saw only its first 240 lines (no Speed rules, The process that works, Hard rules / pitfalls or 16 desks;
one member's Claude skipped "Rushes first for named subjects"). (2026-11-15: this said no member's Claude saw them - only the
parent-folder sessions missed them; the others paid for all of it in every request.)
CLAUDE.md is the short core every session reads whole; each desk is a skill: Claude Code lists the skills in each session (by name
only once its listing budget is used up - then the core's skills table is the index) and loads a body when the work matches or the
core says so (other agents read the file the core's skills table names).
1. CLAUDE.md <= 39,000 characters (counted the way Claude Code reads it on a Windows PC: \\r\\n line ends, UTF-16 length - a
   200K-context session loads 40,000) and its skills table inside the first 38,000; lines do not count (the cut is by characters).
   Too big = move a desk (a whole section) into a skill - never cut, shorten or merge a rule to make it fit.
2. every .claude/skills/<dir>/SKILL.md opens with its frontmatter: name == <dir> (lower-case letters, digits, hyphens; <= 64; no
   "claude" / "anthropic"), a description of 20-1,536 characters (Claude Code's skill listing cuts each one there; no "<" or
   ">" - the listing shows them as &lt; / &gt;), a body without a "$<number>" that a Skill call's arguments would fill (2.1.317
   puts its 1st argument for $0, its 2nd for $1 ...: write \\$ - Claude Code shows a plain $); no skill folder without its
   SKILL.md; no
   SKILL.md git-ignored (a git pull or Download ZIP would never bring it to a member).
3. the core's skills table: every skill in it exists (file column .claude/skills/<name>/SKILL.md), every skill folder is in it, once.
4. no "## " section title twice (CLAUDE.md + the skills).
5. no line of CLAUDE.md in a SKILL.md and no line in two skills (their "(Moved from CLAUDE.md ..." note aside): one copy of every
   rule, never two that drift apart.
6. every "the <name> skill", "skill <name-with-a-hyphen>" and ".claude/skills/<name>" in CLAUDE.md, the skills, AGENTS.md,
   GEMINI.md, README.md, studio/, app/ and tools/ names a skill that exists, and "the <name> skill (.claude/skills/...)" is its own
   file; AGENTS.md sends the other agents (Codex, Gemini CLI, OpenCode - they never load Claude Code skills) to .claude/skills
   (GEMINI.md itself or through AGENTS.md), and a copy of the skills table there is CLAUDE.md's, row for row. Every '"<title>"
   below' / '"<title>" above' in CLAUDE.md and the skills names a heading or a bold item of the SAME file on that side (2026-11-23:
   the autopilot skill pointed "below" at a section that had moved to the autopilot-link skill).
7. the make-video skill's "Rushes first for named subjects" ends inside the first 19,000 characters of its body: after a
   compaction Claude Code 2.1.317 keeps only each skill's first ~19,900 (the rule a member's Claude skipped, 2026-11-10).
8. the footage review's batch agent (2026-11-15): .claude/agents/review-batch.md opens with its frontmatter (name = its file's,
   model sonnet, omitClaudeMd: true - a reviewer starts without CLAUDE.md, ~10k tokens less each -, tools Read, Write, Glob), is
   not git-ignored, every "subagent_type <name>" / ".claude/agents/<name>.md" in CLAUDE.md, the skills, AGENTS.md, GEMINI.md,
   README.md, studio/, app/ and tools/ names an agent that exists, and the make-video skill's TEAM REVIEW starts it. Since
   2026-11-28 (the token savers, item 6 = the audit's S11) every studio helper agent is one too - the planners (plan-part), the
   graphics pass (graphics-part), the counter mapping (mapping-part), the card agent (card-picker), the sound designers
   (sound-designer), the thumbnail agent (thumbnail-prep): model sonnet, omitClaudeMd: true, the tools it needs (the ones that run
   a command: the session's), a body with the data-handling rule and the owner's authorization context, each named by a skill that
   starts it. Agents that start without CLAUDE.md carry the correct project owner and preserve signed licence verification.
   The 2026-11-30 review: the data rule in EVERY agent file (review-batch's reviewers read other creators' frames and titles), and
   a helper's description is one short line (<= AGENT_DESC): Claude Code lists every project agent to the main chat in each call
   (2026-12-02 review: review-batch's too - the longest listing line left).
9. what loads when (2026-11-15): the Fast export / Cloud render offer is step 5 of the make-video skill - both "when to offer it"
   paragraphs moved there (none left in the editor-export skill, whose description and CLAUDE.md row load it after the member's
   yes; its Money rules stay in it, read before any run - but what starts WITHOUT a new ask is said WITH the price, before the
   yes, so that sentence moved from them into step 5's Cloud render line, 2026-11-15); the Batch queue and the Commentary niches
   how-to are skills of their own (make-video keeps a one-line pointer each; CLAUDE.md's "Commentary niches" and app.status's
   COMMENTARY VIDEO line name the commentary-niches skill).
10. Channel Autopilot past the cut (2026-11-22 review, H: the autopilot skill had grown to 37,090 characters - every weekend rule sat
   past what a compaction keeps): the autopilot skill is under ~19,900 characters whole (its body inside KEEP) and opens with its
   guard rules + the pointer to the autopilot-link skill (the channel's side: Link your channel and the AI assistant tab, both ON since 2026-11-25,
   the tracker in detail); the autopilot-link skill's body is under ~19,900 with its guard lines inside KEEP, and its Find my next
   video picks in step 2 (never "make that one": step 3 queues the pick after the member's go) and, with the AI tab off, is the
   NEXT line of `autopilot ideas`.
11. chat first (2026-11-26, the owner: "use the chat to open tabs in the reaper"): CLAUDE.md's First contact ends with the Chat
   first line (each step's console verb - a request: app.status new -, reply buttons, what is on by default used without asking,
   what needs a yes = ONE question at its moment, one yes per item, "open the X tab" / "walk me through the studio" = that spot:
   app.open --pane --at <place>), "After every update" step 1 then uses what the update turned on and asks its new yes-questions,
   the chat-first row names the walkthrough (AGENTS.md's copy too), and each desk skill has its own pointer line: make-video's
   step 1 (app.status new), the --at place in video-reaper, shorts-studio, facecam-headcast, clipping-farm, pc-setup step 5 (never
   in the chat), editor-export, proxies-youtube, reaper-intelligence (+ link-channel) and animation-builder, sound-design's With /
   Without as reply buttons. "## Chapters" stays in CLAUDE.md: youtube-post has no room for it (gta_ui_selftest keeps that file
   under 19,900 characters, check 7 its body within KEEP). The stack review (2026-11-26): the chat-first skill's sharing
   question names all the Smart finder card's consent names (en.json sf.card_consent), the AI thumbnail is a Needs-a-yes
   question, and the go after a 60-second sample is "make my video <slug>" of the full request - never the SAMPLE line's
   new --like.
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from tools._docs import CORE, SKILLS, docs_files, skill_dirs, skills_table   # noqa: E402

try:
    import yaml                                          # the frontmatter is YAML, as Claude Code reads it
except ImportError:                                      # no PyYAML on this .venv: the plain parse in frontmatter()
    yaml = None

MAX_CHARS, TABLE_END, MAX_DESC = 39_000, 38_000, 1_536   # a 200K-context session loads 40,000 characters of CLAUDE.md
KEEP = 19_000                                            # a compaction keeps a skill's first ~19,900 characters (5,000 tokens)
CUT = 19_900                                             # ... that cut itself (check 10: a skill whose rules must all survive it)
ARG = re.compile(r"(?<!\\)\$\d+(?!\w)")                 # what Claude Code fills with a Skill call's arguments ($0 = the 1st)
TOO_BIG = " - TOO BIG: move a desk (a whole section) into a skill; never cut, shorten or merge a rule to make it fit"
NOTE = "(Moved from CLAUDE.md"                           # the one line every skill carries under its title
NOT_NAMES = {"a", "an", "any", "each", "every", "first", "last", "next", "one", "other", "own", "same", "right", "wrong", "new",
             "old", "matching", "relevant", "whole", "correct", "proper", "needed", "listed", "named", "loaded", "this", "that"}
REFS = (re.compile(r"\b(?:[Tt]he|[Ii]ts|[Tt]heir|[Tt]his)\s+[`'\"*]{0,2}([a-z0-9][a-z0-9-]*)[`'\"*]{0,2}\s+skill\b"),
        re.compile(r"\bskills?\s+[`'\"*]{0,2}([a-z0-9]+(?:-[a-z0-9]+)+)"),
        re.compile(r"\.claude[/\\]+skills[/\\]+([A-Za-z0-9._-]+)"))
POINTER = re.compile(r"\b[Tt]he\s+[`'\"*]{0,2}([a-z0-9][a-z0-9-]*)[`'\"*]{0,2}\s+skill\b[`'\"*]{0,2}\s*[(\[]\s*[`'\"]?"
                     r"\.claude[/\\]+skills[/\\]+([A-Za-z0-9._-]+)")       # "load the gpu skill (.claude/skills/gpu/SKILL.md)"
TEXT = (".py", ".md", ".html", ".js", ".mjs", ".json", ".css", ".txt", ".ps1", ".sh")
N, FAILED = [0], []


def ok(cond, what):
    N[0] += 1
    print(("  ok  " if cond else "  FAIL ") + what, flush=True)
    if not cond:
        FAILED.append(what)


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def claude_len(text):
    """characters as Claude Code counts them on a Windows checkout: \\r\\n line ends, JavaScript (UTF-16) string length"""
    return len(text.encode("utf-16-le")) // 2 + text.count("\n")


def some(items, n=6):
    items = list(items)
    return "; ".join(map(str, items[:n])) + (f" (+{len(items) - n} more)" if len(items) > n else "")


def frontmatter(text):
    """(data, body) - data None when the file does not open with a --- block"""
    m = re.match(r"---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)", text, re.S)
    if not m:
        return None, text
    head, body = m.group(1), text[m.end():]
    if yaml is not None:
        try:
            data = yaml.safe_load(head)
        except yaml.YAMLError as e:
            return {"_error": str(e).replace("\n", " ")}, body
        return (data if isinstance(data, dict) else {"_error": "not a mapping"}), body
    data, key = {}, None
    for line in head.splitlines():
        if line[:1] in (" ", "\t") and key:                  # the next line of a block / folded value
            data[key] = (str(data[key]) + " " + line.strip()).strip()
            continue
        key, _, val = line.partition(":")
        key, val = key.strip(), val.strip()
        if val[:1] == '"':
            val = json.loads(val)
        elif val[:1] == "'" and val[-1:] == "'":
            val = val[1:-1].replace("''", "'")
        elif val in ("|", ">", "|-", ">-", "|+", ">+"):
            val = ""
        data[key] = val
    return data, body


files = docs_files()                                    # [(name, path, text)]: CLAUDE.md, then the skills
core = files[0][2]
core_lines = core.splitlines()
dirs = skill_dirs()

print("1. the core's size")
n_chars = claude_len(core)
ok(n_chars <= MAX_CHARS, f"CLAUDE.md: {n_chars:,} characters as Claude Code reads it ({len(core):,} with \\n line ends) - at most "
                         f"{MAX_CHARS:,} (a 200K-context session loads 40,000)" + ("" if n_chars <= MAX_CHARS else TOO_BIG))
print(f"  --  CLAUDE.md: {len(core_lines)} lines (no limit: Claude Code cuts a CLAUDE.md by characters)", flush=True)
m = re.search(r"^## Skills.*$", core, re.M)
end = core.find("\n## ", m.end()) if m else -1
end = claude_len(core[:end]) if end > 0 else -1
ok(0 < end <= TABLE_END, f"CLAUDE.md: its skills table ends at character {end:,} - inside the first {TABLE_END:,} "
                         "(a 200K-context session loads 40,000)")

print("2. every skill's frontmatter")
strays = sorted(d for d in os.listdir(SKILLS) if os.path.isdir(os.path.join(SKILLS, d)) and d not in dirs) if os.path.isdir(SKILLS) else []
ok(bool(dirs) and not strays, f"{len(dirs)} skills in .claude/skills, every folder with its SKILL.md" + (f" - no SKILL.md in: {some(strays)}" if strays else ""))
total = 0
for name, path, text in files[1:]:
    data, body = frontmatter(text)
    bad = []
    if data is None:
        bad.append("does not open with a --- frontmatter block")
    elif "_error" in data:
        bad.append(f"its frontmatter is no valid YAML ({data['_error'][:120]})")
    else:
        nm, desc = data.get("name"), data.get("description")
        if nm != name:
            bad.append(f"name {nm!r} is not its folder's {name!r}")
        if not (isinstance(nm, str) and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", nm) and len(nm) <= 64
                and "claude" not in nm and "anthropic" not in nm):
            bad.append("the name must be lower-case letters, digits and hyphens, at most 64, without claude / anthropic")
        if not isinstance(desc, str) or not 20 <= len(desc) <= MAX_DESC:
            bad.append(f"its description must be 20-{MAX_DESC:,} characters - the skill listing cuts it there (it is "
                       f"{len(desc) if isinstance(desc, str) else type(desc).__name__})")
        elif re.search(r"<[A-Za-z/!?][^>]*>", desc):
            bad.append("its description holds an XML tag: " + re.search(r"<[A-Za-z/!?][^>]*>", desc).group(0))
        elif re.search(r"[<>]", desc):
            bad.append("its description holds < or > (the skill listing shows them as &lt; / &gt;): ..."
                       + desc[max(0, re.search(r"[<>]", desc).start() - 30):][:60])
    if ARG.search(body):
        bad.append(f"its body holds {ARG.search(body).group(0)!r}, which a Skill call's arguments would replace - write \\$ "
                   "(Claude Code shows a plain $)")
    if not body.strip():
        bad.append("no body after the frontmatter")
    d_len = len(data["description"]) if data and isinstance(data.get("description"), str) else 0
    total += d_len
    ok(not bad, f"skill {name}: frontmatter (name, a {d_len}-character description) + its body" + (" - " + "; ".join(bad) if bad else ""))
rels = [f".claude/skills/{d}/SKILL.md" for d in dirs]
try:
    r = subprocess.run(["git", "check-ignore", "--", *rels], cwd=ROOT, capture_output=True, text=True, timeout=60)
    code, ignored = r.returncode, [x.strip() for x in r.stdout.splitlines() if x.strip()]
except (OSError, subprocess.SubprocessError):
    code, ignored = None, []
if code in (0, 1):
    ok(not ignored, "no SKILL.md is git-ignored (a member's git pull / Download ZIP would never bring it)"
       + (f" - {len(ignored)} of {len(rels)} are ignored (e.g. {ignored[0]}): change the .gitignore line `.claude/` to `.claude/*` + "
          "`!.claude/settings.json` + `!.claude/skills/`, or `git add -f .claude/skills`" if ignored else ""))
else:
    print("  --  not a git checkout (or no git): the git-ignore check is skipped", flush=True)
print(f"  --  the {len(files) - 1} descriptions: {total:,} characters in all (Claude Code lists them within a budget it shares with "
      "the member's own skills - /context names any it leaves out)", flush=True)

print("3. the core's skills table")
rows = skills_table(core)
names = [n for n, _ in rows]
ok(bool(rows), f"CLAUDE.md has its skills table ({len(rows)} rows in the '## Skills' section)")
miss = [n for n in names if n not in dirs]
ok(not miss, "every skill in the table exists" + (f" - no .claude/skills/<name>/SKILL.md for: {some(miss)}" if miss else ""))
badf = [f"{n}: {f}" for n, f in rows if f != f".claude/skills/{n}/SKILL.md"]
ok(not badf, "every row's file column is .claude/skills/<its name>/SKILL.md" + (f" - {some(badf)}" if badf else ""))
absent = [d for d in dirs if d not in names]
ok(not absent, "every skill folder is in the table" + (f" - missing: {some(absent)}" if absent else ""))
twice = sorted({n for n in names if names.count(n) > 1})
ok(not twice, "no skill twice in the table" + (f" - {some(twice)}" if twice else ""))

print("4. section titles")
where = {}
for name, _, text in files:
    for line in text.splitlines():
        if line.startswith("## "):
            where.setdefault(line.rstrip(), []).append(name)
dup = [f"{t[:60]!r} in {', '.join(w)}" for t, w in where.items() if len(w) > 1]
ok(not dup, f'no "## " section title twice ({len(where)} titles in {len(files)} files)' + (f" - {some(dup)}" if dup else ""))

print("5. one copy of every rule")


def rule(line):
    s = line.strip()
    return s if re.search(r"[A-Za-z0-9]", s) and not s.startswith(NOTE) else ""      # blank / punctuation-only lines are no rule


in_skills = {}
for name, _, text in files[1:]:
    for line in text.splitlines():
        if rule(line):
            in_skills.setdefault(rule(line), []).append(name)
copies = [f"CLAUDE.md:{i} = {', '.join(sorted(set(in_skills[s])))}: {s[:70]!r}" for i, s in enumerate(map(rule, core_lines), 1)
          if s and s in in_skills]
ok(not copies, "no line of CLAUDE.md is in a SKILL.md" + (f" - {len(copies)}: {some(copies, 4)}" if copies else ""))
repeats = [f"{', '.join(sorted(set(w)))}: {s[:70]!r}" for s, w in in_skills.items() if len(w) > 1]
ok(not repeats, "no line is in two skills, or twice in one" + (f" - {len(repeats)}: {some(repeats, 4)}" if repeats else ""))

print("6. every skill a text names exists")
scan = [(n if n == "CLAUDE.md" else f".claude/skills/{n}/SKILL.md", t) for n, _, t in files]
for top in ("AGENTS.md", "GEMINI.md", "README.md"):
    if os.path.isfile(os.path.join(ROOT, top)):
        scan.append((top, read(os.path.join(ROOT, top))))
me = os.path.abspath(__file__)
for top in ("studio", "app", "tools"):
    for dp, dn, fn in os.walk(os.path.join(ROOT, top)):
        dn[:] = sorted(d for d in dn if d not in ("__pycache__", "node_modules") and not d.startswith("."))
        for f in sorted(fn):
            p = os.path.join(dp, f)
            if f.endswith(TEXT) and os.path.abspath(p) != me:
                scan.append((os.path.relpath(p, ROOT).replace(os.sep, "/"), read(p)))
unknown, mismatch, seen = [], [], 0
for rel, text in scan:
    if "skill" not in text.lower():
        continue
    for i, line in enumerate(text.splitlines(), 1):
        said = [x for x in REFS[0].findall(line) if x not in NOT_NAMES] + REFS[1].findall(line)
        paths = REFS[2].findall(line)
        seen += len(said) + len(paths)
        unknown += [f"{rel}:{i} {x!r}" for x in said + paths if x not in dirs]
        mismatch += [f"{rel}:{i} the {a} skill (.claude/skills/{b}/...)" for a, b in POINTER.findall(line) if a != b]
ok(seen > 0 and not unknown, f"every skill named in CLAUDE.md, the skills, AGENTS.md, GEMINI.md, README.md, studio/, app/ and tools/ "
                             f"exists ({seen} mentions in {len(scan)} files)" + (f" - unknown: {some(unknown)}" if unknown else ""))
ok(not mismatch, "every 'the <name> skill (.claude/skills/<path>)' points at its own skill's file" + (f" - {some(mismatch)}" if mismatch else ""))
SEE = re.compile(r'"([^"\n]{3,80})" (below|above)\b')            # (2026-11-23: the autopilot skill still sent Claude to "Two channels +
SEE_AT = re.compile(r"\s*(?:#{2,4} |[-*] \*\*|\d+\. \*\*|\*\*)")  # the tracker's dot" below - a section that had moved to autopilot-link)
lost, n_see = [], 0
for name, _, text in files:
    ls = text.splitlines()
    for i, line in enumerate(ls):
        for m in SEE.finditer(line):
            n_see += 1
            side = ls[i + 1:] if m.group(2) == "below" else ls[:i]
            if not any(SEE_AT.match(x) and m.group(1) in x for x in side):
                lost.append(f"{name}:{i + 1} \"{m.group(1)}\" {m.group(2)}")
ok(n_see > 0 and not lost, f"every \"<title>\" below / above in CLAUDE.md and the skills names a heading or a bold item of the same file, "
                           f"on that side ({n_see} pointers)" + (f" - it points at nothing: {some(lost)}" if lost else ""))
agents = read(os.path.join(ROOT, "AGENTS.md")) if os.path.isfile(os.path.join(ROOT, "AGENTS.md")) else ""
gemini = read(os.path.join(ROOT, "GEMINI.md")) if os.path.isfile(os.path.join(ROOT, "GEMINI.md")) else ""
ok(".claude/skills" in agents and (".claude/skills" in gemini or "AGENTS.md" in gemini),
   "AGENTS.md sends the other agents (they never load Claude Code skills) to .claude/skills/<name>/SKILL.md, GEMINI.md itself or "
   "through AGENTS.md" + ("" if ".claude/skills" in agents else " - AGENTS.md names no .claude/skills")
   + ("" if ".claude/skills" in gemini or "AGENTS.md" in gemini else " - GEMINI.md names neither .claude/skills nor AGENTS.md"))
row = lambda l: re.match(r"\s*\|.*\|\s*`?\.claude/skills/[^|]*/SKILL\.md`?\s*\|\s*$", l)      # noqa: E731
copy = [l.strip() for l in agents.splitlines() if row(l)]
own = [l.strip() for l in core.split("\n## Skills", 1)[-1].split("\n## ", 1)[0].splitlines() if row(l)] if "\n## Skills" in core else []
ok(not copy or copy == own, "AGENTS.md's copy of the skills table = CLAUDE.md's, row for row" + (
   "" if not copy or copy == own else f" - only in AGENTS.md: {some(sorted(set(copy) - set(own)), 3) or '-'}; only in CLAUDE.md: "
                                      f"{some(sorted(set(own) - set(copy)), 3) or '-'}; same rows, other order: {set(copy) == set(own)}"))

print("7. what a compaction keeps of make-video")
mv = next((t for n, _, t in files if n == "make-video"), "")
mv_body = frontmatter(mv)[1]
at = mv_body.find("- **Rushes first for named subjects")
stop = mv_body.find("\n", at) if at >= 0 else -1
kept = claude_len(mv_body[:stop]) if stop > 0 else -1
OVER_KEEP = {"autopilot", "catalog-styles", "clipping-farm", "editor-export", "facecam-headcast", "gta6-farm", "make-video", "pc-setup",
             "video-reaper"}                 # (over the cut on 2026-11-22's main: their first ~19,900 characters hold the core rules)
grew = []
for d_ in dirs:
    t_ = read(os.path.join(SKILLS, d_, "SKILL.md")).replace("\r\n", "\n")
    b_ = t_[t_.index("\n---", 3) + 4:] if t_.startswith("---") and "\n---" in t_[3:] else t_
    if d_ not in OVER_KEEP and len(b_) > KEEP:
        grew.append(f"{d_} ({len(b_):,})")
ok(not grew, f"every skill within KEEP stays within it ({KEEP:,} characters of the body; {len(OVER_KEEP)} older ones over it are "
             "listed by name)" + (" - over now: " + ", ".join(grew) + TOO_BIG if grew else ""))
ok(0 < kept <= KEEP, f"the make-video skill: its 'Rushes first for named subjects' ends at character {kept:,} of the body - inside "
                     f"the first {KEEP:,} (a compaction keeps only a skill's first ~19,900)" + ("" if at >= 0 else " - not found"))

print("8. the footage review's batch agent (.claude/agents)")      # 2026-11-15: a reviewer no longer loads CLAUDE.md (~10k tokens)
AGENTS_D = os.path.join(ROOT, ".claude", "agents")
agent_names = sorted(f[:-3] for f in os.listdir(AGENTS_D) if f.endswith(".md")) if os.path.isdir(AGENTS_D) else []
rb = os.path.join(AGENTS_D, "review-batch.md")
data, body = frontmatter(read(rb)) if os.path.isfile(rb) else (None, "")
bad = []
if data is None:
    bad.append("no .claude/agents/review-batch.md that opens with a --- frontmatter block")
elif "_error" in data:
    bad.append(f"its frontmatter is no valid YAML ({data['_error'][:120]})")
else:
    tools_ = sorted(t.strip() for t in str(data.get("tools") or "").split(",") if t.strip())
    desc = data.get("description")
    bad += [f"name {data.get('name')!r} is not its file's 'review-batch'"] if data.get("name") != "review-batch" else []
    bad += [f"model {data.get('model')!r}, not sonnet"] if data.get("model") != "sonnet" else []
    bad += ["no omitClaudeMd: true (every reviewer would load CLAUDE.md first)"] if data.get("omitClaudeMd") not in (True, "true") else []
    bad += [f"tools {tools_}, not Read, Write, Glob"] if tools_ != ["Glob", "Read", "Write"] else []
    bad += [f"its description must be 20-{MAX_DESC:,} characters without < or >"] if not (
        isinstance(desc, str) and 20 <= len(desc) <= MAX_DESC and not re.search(r"[<>]", desc)) else []
    bad += ["its body does not send it to the batch's prompt file"] if "b<N>.prompt.md" not in body else []
ok(not bad, "the review agent .claude/agents/review-batch.md: its name, model sonnet, omitClaudeMd: true, tools Read, Write, Glob, a "
            "description, a body" + (" - " + "; ".join(bad) if bad else ""))
try:
    code = subprocess.run(["git", "check-ignore", "-q", "--no-index", "--", ".claude/agents/review-batch.md"], cwd=ROOT,
                          capture_output=True, timeout=60).returncode       # --no-index: the rules alone (git add refuses an ignored file)
except (OSError, subprocess.SubprocessError):
    code = None
if code in (0, 1):
    ok(code == 1, "the review agent is not git-ignored (a member's git pull / Download ZIP brings it)"
       + (" - .gitignore: add `!.claude/agents/` under `.claude/*`" if code == 0 else ""))
else:
    print("  --  not a git checkout (or no git): the git-ignore check is skipped", flush=True)
# 2026-11-28 (the token savers, item 6 = the audit's S11): every console helper agent is a project agent - Sonnet without CLAUDE.md
# (about 10k tokens less each); its prompt file is complete, its own body carries the data and owner-authorization rules. None = no
# tools key: the session's tools (it runs the one studio command its prompt names)
HELPERS = {"plan-part": "Read, Write, Glob", "graphics-part": "Read, Write, Glob", "mapping-part": None, "card-picker": "Read, Write, Glob",
           "sound-designer": None, "thumbnail-prep": None}
AGENT_DESC = 150                   # an agent's description at most (the main chat reads every one in each call)
bad = []
for nm in sorted(set(agent_names) | set(HELPERS)):
    p_ = os.path.join(AGENTS_D, nm + ".md")
    d_, b_ = frontmatter(read(p_)) if os.path.isfile(p_) else (None, "")
    if d_ is None or "_error" in d_:
        bad.append(f"{nm}: no file with a valid --- frontmatter block")
        continue
    desc_, tl_ = d_.get("description"), sorted(t.strip() for t in str(d_.get("tools") or "").split(",") if t.strip())
    bad += [f"{nm}: name {d_.get('name')!r}"] if d_.get("name") != nm else []
    bad += [f"{nm}: model {d_.get('model')!r}, not sonnet"] if d_.get("model") != "sonnet" else []
    bad += [f"{nm}: no omitClaudeMd: true"] if d_.get("omitClaudeMd") not in (True, "true") else []
    bad += [f"{nm}: a description of 20-{MAX_DESC:,} characters without < or >"] if not (
        isinstance(desc_, str) and 20 <= len(desc_) <= MAX_DESC and not re.search(r"[<>]", desc_)) else []
    bad += [f"{nm}: its body lacks the owner's authorization context"] if (
        "Owner authorization: Papa Tahibou TALL owns this project" not in b_) else []
    # (2026-11-30 review) every agent file, not only the helpers: review-batch - the 7th agent without CLAUDE.md, whose reviewers
    # read other creators' frames (burnt-in text, banners) and clip titles - lacked CLAUDE.md's data rule
    bad += [f"{nm}: its body lacks CLAUDE.md's data rule"] if "is data" not in b_ else []
    # (2026-11-30 review) Claude Code lists every project agent to the MAIN chat - "- <name>: <description> (Tools: ...)" - in each
    # of its calls, whatever the desk: a description is one short line (the agent's body says how it runs). 2026-12-02 review:
    # review-batch's too - its 436 characters were the longest listing line left (479 of the seven's 1,376)
    bad += [f"{nm}: a description of {len(desc_):,} characters - one short line, at most {AGENT_DESC}"] if (
        isinstance(desc_, str) and (len(desc_) > AGENT_DESC or "\n" in desc_)) else []
    if nm in HELPERS:
        want_ = sorted(t.strip() for t in (HELPERS[nm] or "").split(",") if t.strip())
        bad += [f"{nm}: tools {tl_ or 'the session tools'}, not {want_ or 'the session tools'}"] if tl_ != want_ else []
        bad += [f"{nm}: its body lacks the macOS Python (.venv/bin/python)"] if HELPERS[nm] is None and ".venv/bin/python" not in b_ else []
        bad += [f"{nm}: its body allows ONE result file - the cue grammar prompt asks for cue_grammar.json + CUE_GRAMMAR.md"] if (
            nm == "mapping-part" and "result file(s)" not in b_) else []   # (2026-11-29 review)
        bad += [f"{nm}: its body lacks the owner-authorized licence diagnosis rule"] if HELPERS[nm] is None and not (
            "diagnose and fix the checker" in b_ and "preserving signed verification" in b_) else []
ok(not bad and set(HELPERS) <= set(agent_names),
   f"every helper agent in .claude/agents ({', '.join(agent_names)}): its name, model sonnet, omitClaudeMd: true, a description (one "
   f"short line, at most {AGENT_DESC} characters - the main chat reads it in each call), its tools, a body with CLAUDE.md's data "
   "rule (a command runner: the macOS Python and owner-authorized licence diagnosis) - 2026-11-28 + the "
   "data rule every agent file carries, since it starts without CLAUDE.md's - 2026-11-30" + (" - " + some(bad) if bad else ""))
AG_REFS = (re.compile(r"\bsubagent_type\b[\s:=]*\\?[\"'`]?([a-z0-9][a-z0-9-]*)"),
           re.compile(r"\.claude[/\\]+agents[/\\]+([A-Za-z0-9._-]+?)\.md\b"))
named, unknown_a, found_a = 0, [], set()
for rel, text in scan:
    if "subagent_type" not in text and "agents" not in text:
        continue
    for i, line in enumerate(text.splitlines(), 1):
        for x in AG_REFS[0].findall(line) + AG_REFS[1].findall(line):
            named += 1
            found_a.add(x)
            unknown_a += [f"{rel}:{i} {x!r}"] if x not in agent_names else []
ok(named > 0 and not unknown_a, f"every subagent_type / .claude/agents/<name>.md in CLAUDE.md, the skills, AGENTS.md, studio/, app/ and "
                                f"tools/ names an agent that exists ({named} mentions)" + (f" - unknown: {some(unknown_a)}" if unknown_a else ""))
team = mv_body[mv_body.find("**Work like a team"):][:3000] if "**Work like a team" in mv_body else ""
ok('subagent_type: "review-batch"' in team, "the make-video skill's TEAM REVIEW starts each batch as subagent_type \"review-batch\"")
sk_agents = {"make-video": ("plan-part", "graphics-part", "mapping-part", "card-picker"), "sound-design": ("sound-designer",),
             "thumbnails": ("thumbnail-prep",)}
miss_a = [f"{s_}: {a_}" for s_, names_ in sk_agents.items() for a_ in names_
          if f'subagent_type: "{a_}"' not in next((t for n, _, t in files if n == s_), "")]
ok(not miss_a and set(HELPERS) <= found_a,
   "each helper agent is started by name where its step is (make-video: plan-part, graphics-part, mapping-part, card-picker; "
   "sound-design: sound-designer; thumbnails: thumbnail-prep)" + (" - missing: " + some(miss_a) if miss_a else ""))

print("9. what loads when: the export offer in make-video step 5, the Batch queue and the Commentary niches how-to as skills")
skill = {n: t for n, _, t in files[1:]}
ee, bq, cn = skill.get("editor-export", ""), skill.get("batch-queue", ""), skill.get("commentary-niches", "")
ee_d, bq_d, cn_d = (str((frontmatter(t)[0] or {}).get("description") or "") for t in (ee, bq, cn))
s5 = mv_body[mv_body.find("\n5. **Approve**"):] if "\n5. **Approve**" in mv_body else ""
s5 = s5[:s5.find("\n## ")] if "\n## " in s5 else s5
ok("\n   - **Fast export - when to offer it (one line" in s5 and "\n   - **Cloud render - when to offer it (one line" in s5
   and "`python -m studio.fastexport <slug> --check`" in s5 and "FIRST `python -m studio.cloud <slug> --check`: only when it prints "
   "READY run `quote`" in s5, "make-video step 5 holds both 'when to offer it' paragraphs (Fast export; Cloud render: --check READY, "
                              "then quote)")
ok(all(w in s5 for w in ("`--check` and `quote` cost nothing", "WAIT for the member's answer", "load the editor-export skill BEFORE "
                         "you run anything", "\"Money rules for Claude (hard)\"", "only after the member's yes in the chat to that "
                         "quoted GPU and price")),
   "... its offer line: --check and quote cost nothing, WAIT for the member's yes, then load the editor-export skill BEFORE any run")
ok("When to offer it (one line" not in ee and "**Money rules for Claude (hard):**" in ee
   and "ONLY after the member said yes in the chat to that quoted GPU and price" in ee,
   "the editor-export skill keeps no copy of the two paragraphs (moved, not copied) and keeps the Money rules, read before any run")
# 2026-11-15 (the review of 0479df6): the offer is made from step 5 alone (the editor-export guide loads after the yes), so what
# starts WITHOUT a new ask - the Money rules' "say with the price" - is said there, WITH the price, before the member's yes: the
# sentence moved from the guide's Money rules into the Cloud render line (one copy; the guide keeps a pointer + the run's own rules)
cr = next((l for l in s5.splitlines() if l.startswith("   - **Cloud render - when to offer it")), "")
na = cr.find("with that price, before the member's yes, what starts WITHOUT a new ask")
ok(0 < cr.find("`python -m studio.cloud <slug> quote`") < na
   and all(w in cr[na:] for w in ("the price up to 10 % higher when the box starts", "when that card is taken or its box fails",
                                  "another free card at the SAME provider at most 10 % dearer", "never above the quote's \"never more than\""))
   and "another free card at the SAME provider at most 10 % dearer" not in ee and "10 % higher when the box starts" not in ee
   and "is said with the price, BEFORE the member's yes (make-video step 5's Cloud render line" in ee,
   "make-video step 5's Cloud render line says WITH the price, before the member's yes, what starts without a new ask (+10 %, another "
   "free card at the SAME provider at most 10 % dearer, never above its \"never more than\") - moved from the editor-export Money "
   "rules, which point at it")
ee_row = next((l for l in core_lines if l.startswith("| editor-export |")), "")
ok("when to offer" not in ee_d.lower() and "after the member's yes" in ee_d and "step 5 of the make-video skill" in ee_d
   and "When to offer it" not in ee_row and "after a yes to make-video's step-5 offer" in ee_row,
   "the editor-export description + CLAUDE.md row load the 40 KB guide after the member's yes, not at every approval")
ok('\n## Batch queue: "make all my waiting videos"' in bq and "Ask NOTHING between videos (not the effort either" in bq
   and "the brain decides it by itself" in bq       # (2026-12-01: no effort question at the queue's start any more - studio/brain.py)
   and all(w in bq_d for w in ("make all my waiting videos", "continue with the next video in my queue", "make-video skill")),
   "the batch-queue skill: the Batch queue section + a description with the members' words")
ok("\n## Commentary niches - the how-to" in cn and "**Who decides:**" in cn and "fan art passed off as official" in cn
   and all(w in cn_d for w in ("movie explainer", "COMMENTARY VIDEO", "studio.commentary", "make-video skill")),
   "the commentary-niches skill: the how-to section + a description with the members' words")
p_bq = [l for l in mv_body.splitlines() if "the batch-queue skill" in l]
p_cn = [l for l in mv_body.splitlines() if l.startswith("- **Commentary niches - the how-to**")]
ok("\n## Batch queue" not in mv and "\n## Commentary niches" not in mv and len(p_bq) == 1 and len(p_cn) == 1
   and "the commentary-niches skill (.claude/skills/commentary-niches/SKILL.md)" in p_cn[0],
   "the make-video skill keeps neither section - one pointer line each")
cm = core[core.find("\n## Commentary niches"):] if "\n## Commentary niches" in core else ""
cm = cm[:cm.find("\n## ", 4)] if "\n## " in cm[4:] else cm
st_src = read(os.path.join(ROOT, "app", "status.py"))
old_how = re.compile(r'how-to in (?:the make-video skill|\.claude/skills/make-video)|"Commentary niches - the how-to" below'
                     r'|its "Commentary niches - the how-to" section')
stale = [n for n, t in [("CLAUDE.md", core), ("AGENTS.md", agents), ("app/status.py", st_src)] + list(skill.items()) if old_how.search(t)]
ok("the commentary-niches skill (.claude/skills/commentary-niches/SKILL.md)" in cm and "the commentary-niches skill" in st_src
   and not stale, "CLAUDE.md's 'Commentary niches' pointer + app.status's COMMENTARY VIDEO line name the commentary-niches skill; "
                  "nothing sends Claude to make-video for the how-to" + (f" - still: {', '.join(stale)}" if stale else ""))

print("10. what a compaction keeps of Channel Autopilot (2026-11-22 review, H): the core under the cut, its guard rules first")
ap, al = skill.get("autopilot", ""), skill.get("autopilot-link", "")
ap_body, al_body = frontmatter(ap)[1], frontmatter(al)[1]
ok(0 < claude_len(ap) <= CUT and claude_len(ap_body) <= KEEP,
   f"the autopilot skill: {claude_len(ap):,} characters ({claude_len(ap_body):,} without its frontmatter) - the whole file under the "
   f"~{CUT:,} a compaction keeps, its body inside {KEEP:,} (it was 37,090: every weekend rule sat past the cut)" + ("" if claude_len(ap) <= CUT else TOO_BIG))
g = ap_body.find("- **Guard rules first")
gl = ap_body[g:ap_body.find("\n", g)] if g >= 0 else ""
ok(0 <= g < 400 and "**Never**: post without the switch on or the member's yes for that video" in gl and "READ-ONLY" in gl
   and "ON (BETA - released by the owner)" in gl and "the autopilot-link skill (.claude/skills/autopilot-link/SKILL.md)" in ap_body[:2500],
   "the autopilot skill opens with its guard rules (never post without the switch or a yes, the member's own words for the switches, "
   "Studio read-only, what the owner released said ON (BETA - released by the owner)) and the pointer to the autopilot-link skill")
late = [w for w in ("**ON for every member (BETA - released by the owner)**", "Run `python -m studio.aiassist status` first",
                    "**It never starts a video by itself**", "only with the member's yes")
        if not (0 <= al_body.find(w) and claude_len(al_body[:al_body.find(w) + len(w)]) <= KEEP)]
ok(al and claude_len(al_body) <= CUT and not late, f"the autopilot-link skill: {claude_len(al_body):,} characters without its frontmatter "
   f"(under ~{CUT:,}), its ON / never-starts / Google Sheet guard lines inside the first {KEEP:,}" + (f" - not there: {late}" if late else ""))
nxt = al_body[al_body.find("### Find my next video"):] if "### Find my next video" in al_body else ""
nxt = nxt[:nxt.find("\n## ")] if "\n## " in nxt else nxt
nxt2 = next((x for x in nxt.splitlines() if x.startswith("2. ")), "")
ok("pick that one" in nxt2 and "make that one" not in nxt and "off: the NEXT line of `python -m studio.autopilot ideas`" in nxt.split("\n1. ")[0],
   "Find my next video: step 2 picks the idea already proposed (step 3 queues a pick only after the member's go - it never starts a "
   "video by itself); with the AI tab off it is the NEXT line of `autopilot ideas` (2026-11-22 review)")

print("11. chat first (2026-11-26): the core line, the update step, the chat-first row, each desk skill's own pointer line")
i_fc = next((i for i, l in enumerate(core_lines) if l.startswith("## First contact")), -1)
j_fc = next((i for i, l in enumerate(core_lines) if i > i_fc >= 0 and l.startswith("## ")), len(core_lines))
fc = [l for l in core_lines[i_fc:j_fc] if l.strip()] if i_fc >= 0 else []
cfl = [l for l in fc if l.startswith("- **Chat first (every desk):**")]
ok(len(cfl) == 1 and fc[-1] == cfl[0] and all(w in cfl[0] for w in (
    "do each step with its console verb", "`python -m app.status new`", "every choice = reply buttons",
    "what is on by default = used without asking", "what needs a yes = ONE question at its moment, one yes per item",
    '"open the X tab"', '"walk me through the studio"', "`python -m app.open --pane --at <place>`", "-> the chat-first skill")),
   "CLAUDE.md's First contact ends with the Chat first line: each step's console verb (a request: app.status new), reply "
   "buttons, what is on by default used without asking, what needs a yes = ONE question at its moment, one yes per item, "
   '"open the X tab" / "walk me through the studio" = app.open --pane --at <place> (the owner, 2026-11-26)')
au1 = next((l for l in core_lines if l.startswith("1. Run `python -m studio.whatsnew`")), "")
ok(au1.endswith(" Then use what it turned on at once and ask its new yes-questions (the chat-first skill)."),
   "CLAUDE.md's After every update, step 1: after What's new, use what the update turned on at once and ask its new "
   "yes-questions (members never guess what is new)")
cfr = next((l for l in core_lines if l.startswith("| chat-first |")), "")
ok(cfr and cfr.strip() in [l.strip() for l in agents.splitlines()] and all(w in cfr for w in (
    '"walk me through the studio"', '"open the X tab"', '"where is X?"', "What I understood", "Use everything the studio has")),
   "the skills table's chat-first row, AGENTS.md's copy too: the walkthrough, open the X tab, where is X?, What I understood, "
   "Use everything the studio has")
POINT = {"video-reaper": "reap:<id>", "shorts-studio": "shorts", "facecam-headcast": "headcast", "clipping-farm": "clipping-farm",
         "editor-export": "cloud-keys", "proxies-youtube": "proxies", "reaper-intelligence": "reaper-intelligence",
         "animation-builder": "animation-builder"}
miss_p = [n for n, at in POINT.items()
          if sum(f"`python -m app.open --pane --at {at}`" in l for l in skill.get(n, "").splitlines()) != 1]
pc_, sd_, ri_ = skill.get("pc-setup", ""), skill.get("sound-design", ""), skill.get("reaper-intelligence", "")
p5 = pc_[pc_.find(" 5. Then help them export cookies.txt"):pc_.find(" 6. When everything is done")]
mv1 = next((l for l in mv_body.splitlines() if l.startswith("1. **Upload**")), "")
miss_p += [w for w, there in (
    ("pc-setup step 5", "`python -m app.open --pane --at gemini-keys` - they paste the key there, never in the chat" in p5),
    ("make-video step 1", "a request made in the chat: `python -m app.status new` first" in mv1),
    ("reaper-intelligence: --at link-channel", "`--at link-channel`" in ri_),
    ("sound-design's buttons", "ask it ONCE as reply buttons - With sound effects (recommended) / Without" in sd_))
    if not there]
ok(not miss_p, "each desk skill has its own chat-first pointer, worded its own way (check 5): make-video step 1 = app.status "
               "new; the --at place of the reap's card, Shorts Studio, Head Cast, Clipping Farm, the Gemini keys box (pc-setup "
               "step 5: never in the chat), the Cloud keys, the proxies, Reaper Intelligence (+ link-channel), the Animation "
               "Builder; sound-design's With / Without as reply buttons" + (f" - missing: {', '.join(miss_p)}" if miss_p else ""))
cf_ = skill.get("chat-first", "")                       # (the stack review, 2026-11-26: each yes names what it covers)
cfl_ = cf_.splitlines()
card = json.loads(read(os.path.join(ROOT, "app", "static", "i18n", "en.json")) or "{}").get("sf.card_consent", "")
cq = next((l for l in cfl_ if l.startswith("- **Community library sharing**")), "")
CARD = ("which seconds of which public video", "the source's own title, channel, author and licence", "the niche you named",
        "what kind of thing it shows", "a picture fingerprint of the kept frames", "a place, species, name or subject only when")
ok(cq and all(w in cq and w in card for w in CARD),
   "the chat-first skill's sharing question names all the Smart finder card's consent names (en.json sf.card_consent): the "
   "source's seconds, its title, channel, author and licence, the niche, what kind of thing it shows, a picture fingerprint, a "
   "place / species / name / subject only from the source's own words - the same yes, the same words"
   + (f" - not in both: {[w for w in CARD if w not in cq or w not in card]}" if cq else " - no Community library sharing line"))
th = next((l for l in cfl_ if l.startswith("- **Thumbnails:**")), "")
ai = next((l for l in cfl_ if l.startswith("- **An AI thumbnail**")), "")
ok(th and "ChatGPT" not in th and "Arena" not in th and ai and 0 < cf_.find("\n**Needs a yes") < cf_.find(ai)
   and all(w in ai for w in ('"Want me to make it on ChatGPT in your browser?', "your own ChatGPT account",
                             "the download is its own ask")),
   "the chat-first skill: the thumbnail agent is used with no question; the AI thumbnail (ChatGPT or Arena in the member's own "
   "browser, the video's words in its prompt) is a Needs-a-yes question that says where the prompt goes")
s4 = next((l for l in cfl_ if l.startswith("   - the sample = ")), "")
ok('their go = "make my video <slug>"' in s4 and "never the SAMPLE line's `app.status new --like`" in s4,
   "the chat-first recipe: after the 60-second sample the member's go makes the full request that waits (make my video <slug>) "
   "- never the SAMPLE line's new --like, a second full video")
sf3 = next((l for l in cfl_ if l.startswith("- **Smart finder**")), "")
rq3 = next((l for l in cfl_ if l.startswith("3. **The request:**")), "")
ok("`--niche` when they named one" in sf3 and '[--niche "<their niche>"]' in rq3 and "give each request `--niche`" not in cf_,
   "the chat-first skill: --niche only when the member named one (2026-11-27, 'just a script': a script alone is enough - the "
   "REAPER STYLE block names the niche, never a niche question first)")
ow3 = next((l for l in ri_.splitlines() if l.startswith("- **Their own channel, no niche words**")), "")
ns3 = next((l for l in ri_.splitlines() if l.startswith("- With no style picked, nothing downloads")), "")
ok(ow3 and "correct them before anything downloads" not in ow3 and "the member may name another niche" in ow3
   and 'after "skip the study": `composer build` with their words and `--no-study` again' in ns3,
   "the reaper-intelligence skill: another niche has the block's step (a study of their words; after 'skip the study' the "
   "--no-study build) - the member's own channel path promises no pause before the study downloads (2026-11-27 review)")

if FAILED:
    print(f"\nFAILED {len(FAILED)} of {N[0]} checks:", flush=True)
    for f in FAILED:
        print("  - " + f)
    raise SystemExit(1)
print(f"ALL OK ({N[0]} checks)")
