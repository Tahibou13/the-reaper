"""The instruction set Claude reads, for the selftests that check the docs: CLAUDE.md (the core, loaded into every session) + one
Claude Code skill per desk in .claude/skills/<name>/SKILL.md (Claude Code lists the skills in every session - by name only once
its listing budget is used up, so the core's skills table is the index - and loads a body when the work matches or the core says
so; other agents read the file the core's skills table names). A rule that moves between CLAUDE.md and
a skill keeps its check: read the docs through here, never CLAUDE.md alone, unless the check is that a rule is IN the core.

  docs_text()            CLAUDE.md + every SKILL.md: CLAUDE.md first, then the skills in the order of the core's skills table
                         (make-video, pc-setup and voices first, then the desks in their one-file CLAUDE.md order), then any skill
                         not in the table, by name
  docs_file(name)        one file: "CLAUDE.md" or a skill's name ("thumbnails" = .claude/skills/thumbnails/SKILL.md); "" when missing
  docs_section(heading)  one "## " section: from the line that starts with `heading` to the next "## " line of the SAME file or that
                         file's end (never on into the next skill); "" when no file has it
  docs_files()           [(name, path, text)] in that order;  skill_dirs()  the skill folders that hold a SKILL.md
  skills_table()         [(name, file column)] of the core's "## Skills" table, in its order
"""
import glob
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(ROOT, "CLAUDE.md")
SKILLS = os.path.join(ROOT, ".claude", "skills")


def _read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return ""


def skill_dirs():
    return sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(SKILLS, "*", "SKILL.md")))


def skills_table(core=None):
    rows, on = [], False
    for line in (_read(CORE) if core is None else core).splitlines():
        if line.startswith("## "):
            on = line.startswith("## Skills")
        elif on and line.lstrip().startswith("|"):
            cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
            if cells[0] and cells[0] != "skill" and any(ch.isalnum() for ch in cells[0]):
                rows.append((cells[0], cells[-1]))
    return rows


def docs_files():
    names = skill_dirs()
    order = [n for n, _ in skills_table() if n in names]
    order = list(dict.fromkeys(order)) + [n for n in names if n not in order]
    paths = [("CLAUDE.md", CORE)] + [(n, os.path.join(SKILLS, n, "SKILL.md")) for n in order]
    return [(n, p, _read(p)) for n, p in paths]


def docs_text():
    return "\n".join(text for _, _, text in docs_files())


def docs_file(name):
    return _read(CORE if name == "CLAUDE.md" else os.path.join(SKILLS, name, "SKILL.md"))


def docs_section(heading):
    for _, _, text in docs_files():
        i = 0 if text.startswith(heading) else text.find("\n" + heading) + 1
        if i == 0 and not text.startswith(heading):
            continue                                     # not in this file
        j = text.find("\n## ", i + 1)
        return text[i:] if j < 0 else text[i:j]
    return ""
