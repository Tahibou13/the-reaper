"""What git must never pick up, and what must keep shipping (security report 1, L-07, 2026-11-22) - read-only git queries on this
checkout's own rules: nothing written, no network.

  .venv\\Scripts\\python.exe tools\\gitignore_secrets_selftest.py     -> "ALL OK (N checks)" or every failed check

On the owner's and the builders' PCs a `git add -A` / `git add .` would push a secret saved under another name to every member (the
automatic update copies it within ~12 hours): only the exact names cookies.txt, yta-license.key / .root, .env and .yta-device.json
were ignored, while a browser's cookies export is called "www.youtube.com_cookies.txt" (the default of the 'Get cookies.txt
LOCALLY' extension) and a second download "cookies (1).txt" / "yta-license (1).key". And .claude/settings.json - shipped on
purpose, members' Claude runs with it - sat under `.claude/*` (git ls-files -ci listed it). Commit by explicit paths anyway.
1. ignored by the rules alone (git check-ignore --no-index): those names, any *cookies*.txt (cookies_lane2.txt), any *.key,
   yta-license* (a .bak copy too), SSH keys (id_rsa, id_ed25519 + their .pub) - in the top folder, inside an approved add-on's
   folder (library/addons/<x>/: its ! rule comes earlier, so the secret rules come last) and inside a skill's folder; the old
   exact names still are
2. still shipped: .claude/settings.json is not ignored and `git ls-files -ci --exclude-standard` no longer lists it; Claude Code's
   settings.local.json and launch.json stay ignored; every SKILL.md, the review agent and the tool's own files with "cookies" in
   their names (tools/*cookies*_selftest.py) are not ignored
3. no tracked file falls under the secret rules (git check-ignore -v names none of them for any tracked-but-ignored file)
4. HEAD carries .claude/settings.json, every skill's SKILL.md on disk and the review agent - what a clone checks out (git ls-tree)
"""
import glob
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECRET_RULES = ("*cookies*.txt", "yta-license*", "*.key", "id_rsa*", "id_ed25519*")
SECRETS = ("www.youtube.com_cookies.txt", "cookies (1).txt", "cookies_lane2.txt", "yta-license (1).key", "yta-license.key.bak",
           "backup.key", "id_rsa", "id_rsa.pub", "id_ed25519", "id_ed25519.pub",
           "library/addons/demo_pack/cookies.txt", "library/addons/demo_pack/www.youtube.com_cookies.txt",
           "library/addons/demo_pack/id_ed25519", "library/addons/demo_pack/licence.key",
           ".claude/skills/pc-setup/cookies (1).txt")
OLD = ("cookies.txt", "yta-license.key", "yta-license.root", ".env", ".yta-device.json")
N, FAILED = [0], []
try:
    sys.stdout.reconfigure(errors="backslashreplace")
except Exception:                                                      # noqa: BLE001
    pass


def ok(cond, what):
    N[0] += 1
    print(("  ok  " if cond else "  FAIL ") + what, flush=True)
    if not cond:
        FAILED.append(what)


def git(*args, stdin=None):
    r = subprocess.run(["git", *args], cwd=ROOT, input=stdin, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=120)
    return r.returncode, r.stdout


def ignored(path):
    """by the ignore rules alone (--no-index: whether the file is tracked does not matter) -> True / False"""
    code, _ = git("check-ignore", "-q", "--no-index", "--", path)
    if code not in (0, 1):
        raise SystemExit(f"git check-ignore failed on {path!r} (exit {code})")
    return code == 0


def main():
    try:
        inside = git("rev-parse", "--is-inside-work-tree")[1].strip() == "true"
    except (OSError, subprocess.SubprocessError):
        inside = False
    if not inside:
        print("  --  not a git checkout (or no git): nothing to check")
        return 0

    print("1. secrets under other names are ignored")
    miss = [p for p in SECRETS if not ignored(p)]
    ok(not miss, f"{len(SECRETS)} secret names (a browser's cookies export, a second download, a lane's cookies, any .key, SSH keys - "
                 "in the top folder, an approved add-on's folder and a skill's folder) are ignored" + (f" - NOT ignored: {miss}" if miss else ""))
    miss = [p for p in OLD if not ignored(p)]
    ok(not miss, "the old exact names (cookies.txt, yta-license.key / .root, .env, .yta-device.json) still are" + (f" - NOT: {miss}" if miss else ""))

    print("2. what ships stays shippable")
    _, ci = git("ls-files", "-ci", "--exclude-standard")
    ci = [x.strip() for x in ci.splitlines() if x.strip()]
    ok(not ignored(".claude/settings.json") and ".claude/settings.json" not in ci,
       ".claude/settings.json (members' Claude runs with it) is not ignored and `git ls-files -ci --exclude-standard` does not list it")
    ok(ignored(".claude/settings.local.json") and ignored(".claude/launch.json"),
       "Claude Code's own settings.local.json and launch.json stay ignored (this PC only)")
    keep = sorted(os.path.relpath(p, ROOT).replace(os.sep, "/") for p in glob.glob(os.path.join(ROOT, ".claude", "skills", "*", "SKILL.md")))
    keep += [".claude/agents/review-batch.md", "tools/cookies_360p_selftest.py", "tools/niche_cookies_selftest.py"]
    keep += sorted(os.path.relpath(p, ROOT).replace(os.sep, "/") for p in glob.glob(os.path.join(ROOT, ".claude", "agents", "*.md"))
                   if not p.endswith("review-batch.md"))           # (2026-11-28: every helper agent - Sonnet without CLAUDE.md)
    bad = [p for p in keep if ignored(p)]
    ok(len(keep) > 3 and not bad, f"{len(keep)} shipped files are not ignored (every SKILL.md, the review agent, the tool's own files with "
                                  "'cookies' in their names)" + (f" - ignored: {bad}" if bad else ""))

    print("3. no tracked file falls under the secret rules")
    _, why = git("check-ignore", "-v", "--no-index", "--stdin", stdin="\n".join(ci) + "\n") if ci else (0, "")
    hit = [ln for ln in why.splitlines() if ln.split("\t")[0].rsplit(":", 1)[-1] in SECRET_RULES]
    ok(not hit, f"none of the {len(ci)} tracked-but-ignored files (force-added on purpose) is matched last by a secret rule"
                + (f" - {hit[:5]}" if hit else ""))

    print("4. what a clone checks out")
    _, tree = git("ls-tree", "-r", "--name-only", "HEAD")
    tree = set(tree.splitlines())
    need = [".claude/settings.json", ".claude/agents/review-batch.md"] + [p for p in keep if p.startswith(".claude/skills/")]
    gone = [p for p in need if p not in tree]
    ok(not gone, f"HEAD carries .claude/settings.json, the review agent and all {len(need) - 2} SKILL.md files" + (f" - missing: {gone}" if gone else ""))

    if FAILED:
        print(f"\nFAILED {len(FAILED)} of {N[0]} checks:", flush=True)
        for f in FAILED:
            print("  - " + f)
        return 1
    print(f"ALL OK ({N[0]} checks)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
