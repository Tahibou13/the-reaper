"""Team mode (BETA) selftest - no network, no GitHub: a local bare repo made by a FAKE gh, three simulated PCs in one process.

  .venv\\Scripts\\python.exe tools\\team_selftest.py        -> "ALL OK (N checks)" or the failed checks

PCs: A and B on the same licence (A links, B joins), C on another licence (refused), D a 3rd PC of A's licence (refused), E the
same device as A (refused while A is live). Each has its own temp root (projects/, user_styles/) and team folder. Real git; fakes:
teamgit._gh (api user, POST user/repos -> git init --bare, invitations, collaborators, repos/<r> .private) and an ACL / offline
switch in a teamgit._git wrapper (a PC without access gets "Repository not found", a blocked PC "Could not resolve host").
Wrappers record every argv + child environment (subprocess.Popen). The constants are shrunk. A finally block restores everything;
nothing touches the real projects/, %LOCALAPPDATA% or GitHub.
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
__import__("os").environ.setdefault("YTA_NO_COMMUNITYLIB", "1")   # (the community library is ON since 2026-11-26: this test never asks the real index)
import contextlib, glob, hashlib, io, json, os, re, shutil, subprocess, sys, tempfile, threading, time, traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import team as T, teamgit as G, teamflag as F       # noqa: E402

N, FAILED = [0], []
PY = sys.executable


def ok(cond, what):
    N[0] += 1
    print(("  ok  " if cond else "  FAIL ") + what, flush=True)
    if not cond:
        FAILED.append(what)
    return cond


T0 = [time.time()]


def section(name):
    print(f"\n[{name}]  (+{time.time() - T0[0]:.0f} s)", flush=True)


# ------------------------------------------------------------------ the harness
TMP = tempfile.mkdtemp(prefix="team_selftest_")
REMOTES = os.path.join(TMP, "remotes")
BASE = REMOTES.replace("\\", "/") + "/"
os.makedirs(REMOTES)
ACL, INVITES, LOGIN, BLOCK = {}, [], {}, set()          # repo -> {logins}; [{id, repo, login}]; home -> login; homes offline
GH_CALLS, GIT_CALLS, REC = [], [], []
GHSTATE = {"private": True, "next_id": 100, "public_now": set()}


def mk(name, device, member, login, lic=None):
    """a simulated PC: its licence code = the member's (a member's own PCs have the same licence file) unless lic is given"""
    root, home = os.path.join(TMP, name, "root"), os.path.join(TMP, name, "home")
    os.makedirs(os.path.join(root, "projects"))
    code = lic or ("LICCODE-" + hashlib.sha1(member.encode()).hexdigest()[:10] + "." + "y" * 40)
    c = T.Ctx(root=root, home=home, device=device, licence={"member": member, "id": f"lic-{name}", "product": "auto-broll-studio"},
              tokens=[code, f"TOKEN-{name}-" + "x" * 40], remote_base=BASE, code="abc1234")
    LOGIN[c.home] = login
    return c


def cur_login():
    c = F.CTX.get()
    return LOGIN.get(c.home) if c is not None else None


def fake_gh(args, timeout=30):
    GH_CALLS.append(list(args))
    login = cur_login()
    a = list(args)
    if a[:1] == ["--version"]:
        return G.R(0, "gh version 2.80.0 (fake)", "")
    if a[:2] == ["api", "user"] and "-q" in a:
        return G.R(0, login + "\n", "") if login else G.R(1, "", "To get started with GitHub CLI, please run:  gh auth login")
    if a[:4] == ["api", "-X", "POST", "user/repos"]:
        name = next(x.split("=", 1)[1] for x in a if x.startswith("name="))
        full = f"{login}/{name}"
        d = os.path.join(REMOTES, login, name + ".git")
        os.makedirs(os.path.dirname(d), exist_ok=True)
        subprocess.run(["git", "init", "--bare", "-q", d], check=True)
        ACL[full] = {login}
        return G.R(0, json.dumps({"full_name": full, "private": GHSTATE["private"], "clone_url": BASE + full + ".git"}), "")
    if a[:2] == ["api", "user/repository_invitations"]:
        return G.R(0, json.dumps([{"id": i["id"], "repository": {"full_name": i["repo"]}} for i in INVITES if i["login"] == login]), "")
    if a[:3] == ["api", "-X", "PATCH"] and a[3].startswith("user/repository_invitations/"):
        iid = int(a[3].rsplit("/", 1)[1])
        for i in list(INVITES):
            if i["id"] == iid and i["login"] == login:
                ACL.setdefault(i["repo"], set()).add(login)
                INVITES.remove(i)
        return G.R(0, "", "")
    if a[:3] == ["api", "-X", "PUT"] and "/collaborators/" in a[3]:
        repo, who = a[3][len("repos/"):].split("/collaborators/")
        GHSTATE["next_id"] += 1
        INVITES.append({"id": GHSTATE["next_id"], "repo": repo, "login": who})
        return G.R(0, "", "")
    if a[:1] == ["api"] and a[1].startswith("repos/") and ".private" in a:
        repo = a[1][len("repos/"):]
        return G.R(0, "false\n" if repo in GHSTATE["public_now"] else "true\n", "")
    return G.R(1, "", f"fake gh: unknown call {a[:4]}")


_REAL_GIT = G._git


def wrap_git(args, **kw):
    ctx = kw.get("ctx")
    GIT_CALLS.append((list(args), ctx.home if ctx is not None else None))
    if ctx is not None and ctx.home in BLOCK and any(str(x).startswith(BASE) for x in args):
        return G.R(128, b"", "fatal: unable to access 'https://github.com/x/y.git/': Could not resolve host: github.com")
    for x in args:
        if isinstance(x, str) and x.startswith(BASE) and x.endswith(".git"):
            repo = x[len(BASE):-4]
            who = LOGIN.get(ctx.home) if ctx is not None else None
            if repo in ACL and who not in ACL[repo]:
                return G.R(128, b"", "remote: Repository not found.\nfatal: repository 'https://github.com/x/y.git/' not found")
    return _REAL_GIT(args, **kw)


_RealPopen = subprocess.Popen


class RecPopen(_RealPopen):
    def __init__(self, args, *a, **kw):
        REC.append((args if isinstance(args, (list, tuple)) else [args], dict(kw.get("env") or {})))
        super().__init__(args, *a, **kw)


SAVED = {}


def patch(mod, name, val):
    SAVED.setdefault((mod, name), getattr(mod, name))
    setattr(mod, name, val)


def restore_all():
    for (mod, name), v in SAVED.items():
        setattr(mod, name, v)
    subprocess.Popen = _RealPopen


def counts():
    return len(GIT_CALLS), len(GH_CALLS), len(REC)


def run_in(_c, fn, *a, **kw):
    with T.context(_c):
        return fn(*a, **kw)


@contextlib.contextmanager
def cwd(path):
    old = os.getcwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(old)


def capture(fn, *a):
    buf = io.StringIO()
    code = None
    with contextlib.redirect_stdout(buf):
        try:
            fn(*a)
        except SystemExit as e:
            code = e.code
    return buf.getvalue() + (str(code) if isinstance(code, str) else ""), code


def mkvid(ctx, slug, plan=True, words=True, audio=True, voice="en-US-AriaNeural", style=None, gfx=None, **opts):
    pd = os.path.join(ctx.proj, slug)
    os.makedirs(pd, exist_ok=True)
    j = {"id": hashlib.sha1(slug.encode()).hexdigest()[:8], "slug": slug, "title": f"Title of {slug}", "created": time.time(),
         "status": "waiting", "stage": "plan" if plan else "upload", "options": dict({"runner": "claude", "voice": voice}, **opts),
         "audio": "voice.mp3" if audio else None, "audio_seconds": 30.0,
         "stages": {k: {"label": k, "status": "pending", "pct": 0, "detail": ""} for k in
                    ("upload", "transcribe", "plan", "fetch", "review", "build", "render", "join")}}
    if style:
        j["options"]["style"] = style
    if audio:
        with open(os.path.join(pd, "voice.mp3"), "wb") as fh:
            fh.write(os.urandom(40000))
    if words:
        json.dump({"audio": os.path.abspath(os.path.join(pd, "voice.mp3")), "duration": 30.0,
                   "words": [{"w": "hello", "s": 0.0, "e": 0.5}]}, open(os.path.join(pd, "words.json"), "w", encoding="utf-8"))
    if plan:
        json.dump({"shots": [{"id": 1, "start": 0, "end": 3, "kind": "video", "queries": ["a dog"]}]},
                  open(os.path.join(pd, "plan.json"), "w", encoding="utf-8"))
    if gfx:
        os.makedirs(os.path.join(pd, "plan_parts"), exist_ok=True)
        json.dump({"made": 1.0, "parts": [{"k": 1}, {"k": 2}]}, open(os.path.join(pd, "plan_parts", "gmeta.json"), "w"))
        json.dump({"made": 1.0, "parts": [1, 2] if gfx == "merged" else [1]}, open(os.path.join(pd, "plan_parts", "gmerged.json"), "w"))
        for k in (1, 2):
            json.dump({"shots": []}, open(os.path.join(pd, "plan_parts", f"g{k}.json"), "w"))
        open(os.path.join(pd, "plan_parts", "g1.prompt.md"), "w").write("prompt")
    json.dump(j, open(os.path.join(pd, "job.json"), "w", encoding="utf-8"))
    return j


def job(ctx, slug):
    return T._jload(os.path.join(ctx.proj, slug, "job.json"), {}) or {}


def remote_dir(ctx):
    return os.path.join(REMOTES, *ctx.repo_name().split("/")) + ".git"


def remote_git(ctx, *args):
    return subprocess.run(["git", "--git-dir=" + remote_dir(ctx)] + list(args), capture_output=True)


def all_objects_text(gitdir):
    r = subprocess.run(["git", "--git-dir=" + gitdir, "cat-file", "--batch-all-objects", "--batch"], capture_output=True)
    return r.stdout


def S_main(ctx, args):
    """app.status main on this PC's projects (PROJ patched), stdout captured"""
    from app import status as S
    old = S.PROJ
    S.PROJ = ctx.proj
    try:
        with T.context(ctx):
            return capture(S.main, args)
    finally:
        S.PROJ = old


LAT, W = [0.05], [20.0]                                 # a git process's time here; the wait budget (main() measures them)


def wait_until(cond, timeout=10.0, step=0.05):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if cond():
            return True
        time.sleep(step)
    return cond()


# ------------------------------------------------------------------ the checks
def t1_unlinked(Z):
    section("1. a PC without team.json: no git, no gh, no folder, nothing changes")
    from studio import joblock
    from app import status as S
    os.makedirs(os.path.join(Z.proj, "zv"), exist_ok=True)
    mkvid(Z, "zv")
    g0, h0, p0 = counts()
    with T.context(Z), cwd(Z.root):
        F.guard("zv", "plan it", os.path.join("projects", "zv"))
        F.guard_job("zv", job(Z, "zv"), "x")
        with joblock.hold("zv", "test"):
            pass
        joblock.guard_plan("zv")
        with F.yt_turn("zv", "footage fetch"):
            F.yt_check()
        F.before_start("zv", Z.root, job(Z, "zv"))
        F.after_done("zv", job(Z, "zv"), "zv/out/zv.mp4")
        F.after_error("zv", job(Z, "zv"), "x")
        started = T.start_loop(Z)
    out, _ = S_main(Z, ["list"])
    out2, _ = S_main(Z, ["show", "zv"])
    g1, h1, p1 = counts()
    ok(g1 == g0 and h1 == h0, f"no git and no gh call from any hook ({g1 - g0} git, {h1 - h0} gh)")
    ok(p1 == p0, f"no child process from the hooks ({p1 - p0})")
    ok(not started, "start_loop: nothing starts on an unlinked PC")
    ok(not os.path.exists(Z.home), "the team folder was never created")
    ok("TEAM" not in out and "TEAM" not in out2, "app.status list / show print no TEAM line")
    r = subprocess.run([PY, "-c", "import sys; sys.path.insert(0, r'%s'); import studio.joblock, studio.fetch, studio.rushes, "
                        "app.status, app.jobs, studio.render_parts, studio.commentary, studio.aibroll; print([m for m in "
                        "('studio.team', 'studio.teamgit', 'studio.teamturn', 'studio.teamsend') if m in sys.modules])" % ROOT],
                       capture_output=True, text=True, cwd=ROOT, timeout=300)
    ok(r.stdout.strip().endswith("[]"), f"importing the hooked modules imports no team module ({r.stdout.strip()[-120:]} {r.stderr[-200:]})")


def t2_link(A, A2):
    section("2. link (A): a private repo, team.json, nodes/A, the secret owner-only, the code page-only")
    p0 = len(REC)
    r = run_in(A, T.link, ctx=A)
    ok(r.get("ok") and r.get("label") == "PC 1", f"link -> ok, PC 1 ({r})")
    ok(T.linked(A) and os.path.isfile(A.p("secret.json")) and os.path.isdir(A.p("repo.git")), "team.json + secret.json + repo.git")
    meta = A.meta()
    ok(T.REPO_RE.match(meta.get("repo") or "") is not None and meta.get("label") == "PC 1", f"local team.json {meta}")
    ls = remote_git(A, "ls-tree", "-r", "--name-only", "main").stdout.decode()
    ok("team.json" in ls and f"nodes/{A.node()}.json" in ls, f"main holds team.json + nodes/<A>.json ({ls.split()})")
    first = next((a for a, h in GIT_CALLS if h == A.home and a[:1] == ["push"]), [])
    ok(any(str(x).endswith(":refs/heads/main") for x in first), "main is the first ref pushed (GitHub makes it the default branch)")
    if os.name == "nt":
        ok(any("icacls" in str(a[0]) and any("secret.json" in str(x) for x in a) for a, _ in REC[p0:]),
           "secret.json owner-only (icacls ran on it)")
    else:
        ok(os.stat(A.p("secret.json")).st_mode & 0o077 == 0, "secret.json owner-only (mode 600)")
    code = T.code(A)
    p = T._parse_code(code)
    ok(p is not None and p[1] == meta["repo"] and p[2] == A.secret(), "the join code round-trips (repo + secret)")
    ok(len(code) < 260, f"the code is short enough to paste ({len(code)} characters)")
    GHSTATE["private"] = False
    r2 = run_in(A2, T.link, ctx=A2)
    GHSTATE["private"] = True
    ok(r2.get("error") == "private" and not T.linked(A2), f"a repo GitHub did not make private is refused ({r2})")
    r3 = run_in(A, T.link, ctx=A)
    ok(r3.get("error") == "linked", "a second link of a linked PC: linked")
    return code


def secrets_nowhere(ctx, code, where):
    sec = ctx.secret()
    needles = [code, T._b64e(sec), sec.hex()]
    bad = []
    for args, env in REC:
        s = " ".join(map(str, args)) + " " + " ".join(f"{k}={v}" for k, v in env.items())
        if any(n in s for n in needles):
            bad.append("argv/env")
            break
    for f in ("team.log", "state.json", "seen.json", "local.json", "team.json"):
        try:
            t = open(ctx.p(f), encoding="utf-8", errors="replace").read()
            if any(n in t for n in needles):
                bad.append(f)
        except OSError:
            pass
    for gd in (ctx.p("repo.git"), remote_dir(ctx)):
        blob = all_objects_text(gd)
        if any(n.encode() in blob for n in needles):
            bad.append(os.path.basename(gd))
    try:
        cfg = open(os.path.join(ctx.p("repo.git"), "config"), encoding="utf-8").read()
        if "github" in cfg or BASE.split("/")[0] in cfg or any(n in cfg for n in needles):
            bad.append("repo.git/config")
    except OSError:
        pass
    ok(not bad, f"{where}: the join code / secret in no argv, child environment, team.log, state.json, git object or repo config"
       + (f" - FOUND in {bad}" if bad else ""))


def t3_join(A, B, C, D, E, code):
    section("3. join (B): bad codes, no access -> invite -> join, another licence, a 3rd PC, the same PC")
    ok(run_in(B, T.join, "YTA-TEAM-1-garbled-123456", ctx=B).get("error") == "bad_code", "a garbled code: bad_code")
    ok(run_in(B, T.join, code[:-1] + ("0" if code[-1] != "0" else "1"), ctx=B).get("error") == "bad_code", "a wrong check: bad_code")
    r = run_in(B, T.join, code, ctx=B)
    ok(r.get("error") == "no_access" and r.get("login") == "bob", f"B's GitHub account has no access yet: no_access + its login ({r})")
    ok(not T.linked(B) and not os.path.exists(B.p("secret.json")), "a refused join leaves nothing linked")
    r = run_in(A, T.invite, "bob", ctx=A)
    ok(r.get("ok"), f"A adds B's GitHub account ({r})")
    n_patch = len([c for c in GH_CALLS if c[:3] == ["api", "-X", "PATCH"]])
    r = run_in(B, T.join, code, ctx=B)
    ok(r.get("ok") and r.get("label") == "PC 2", f"B joins as PC 2 ({r})")
    ok(len([c for c in GH_CALLS if c[:3] == ["api", "-X", "PATCH"]]) == n_patch + 1, "the join accepted B's invitation itself")
    ACL[A.repo_name()].add("carol")
    r = run_in(C, T.join, code, ctx=C)
    ok(r.get("error") == "other_licence", f"C (another licence): other_licence ({r})")
    r = run_in(D, T.join, code, ctx=D)
    ok(r.get("error") == "full", f"D (a 3rd PC of the licence): full ({r})")
    run_in(A, T.sync, A, "inline")
    r = run_in(E, T.join, code, ctx=E)
    ok(r.get("error") == "same_pc", f"E (A's own device, another studio folder, A live): same_pc ({r})")
    for c in (C, D, E):
        ok(not T.linked(c), f"{os.path.basename(os.path.dirname(c.home))} stays unlinked")
    # a forged node file (no team MAC) is ignored by A
    secret = A.secret()
    forged = {"v": 1, "node": "f0f0f0f0f0f0", "lic": "x", "label": "PC 9", "state": "active", "mac": "0" * 32}
    _remote_commit(A, {"nodes/f0f0f0f0f0f0.json": json.dumps(forged).encode()})
    run_in(A, T.sync, A, "inline")
    ok("f0f0f0f0f0f0" not in T.active_nodes(A), "a node file the team secret did not seal is ignored")
    secrets_nowhere(A, code, "after link + join")


def _remote_commit(ctx, files):
    """a write to the remote's main by someone without the studio (a forged file)"""
    gd = remote_dir(ctx)
    env = dict(os.environ, GIT_INDEX_FILE=os.path.join(TMP, "forge.idx"))
    tip = subprocess.run(["git", "--git-dir=" + gd, "rev-parse", "main"], capture_output=True, text=True).stdout.strip()
    subprocess.run(["git", "--git-dir=" + gd, "read-tree", tip], env=env, check=True)
    for p, data in files.items():
        if data is None:                                 # (a file removed - the home PC's cleanup a week later; a bare repo: --index-info)
            subprocess.run(["git", "--git-dir=" + gd, "update-index", "--index-info"], input=f"0 {'0' * 40}\t{p}\n".encode(),
                           env=env, check=True)
            continue
        sha = subprocess.run(["git", "--git-dir=" + gd, "hash-object", "-w", "--stdin"], input=data, capture_output=True).stdout.decode().strip()
        subprocess.run(["git", "--git-dir=" + gd, "update-index", "--add", "--cacheinfo", f"100644,{sha},{p}"], env=env, check=True)
    tree = subprocess.run(["git", "--git-dir=" + gd, "write-tree"], env=env, capture_output=True, text=True).stdout.strip()
    c = subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@x", "--git-dir=" + gd, "commit-tree", tree, "-p", tip, "-m", "forge"],
                       capture_output=True, text=True).stdout.strip()
    subprocess.run(["git", "--git-dir=" + gd, "update-ref", "refs/heads/main", c], check=True)
    os.remove(os.path.join(TMP, "forge.idx"))


def t4_beats(A, B):
    section("4. beats: online after a beat, offline after ONLINE_S of no change, unknown while this PC cannot fetch")
    run_in(B, T.sync, B, "inline")
    run_in(A, T.sync, A, "inline")
    time.sleep(0.05)
    run_in(B, T.push_beat, B, True)
    run_in(A, T.sync, A, "inline")
    st = T.state(A)
    pb = next((p for p in st["pcs"] if not p["me"]), {})
    ok(pb.get("label") == "PC 2" and pb.get("status") == "online", f"A sees PC 2 online ({pb.get('status')})")
    ok(pb.get("free_gb") is not None and "gpu" in pb, "its facts: free disk, GPU")
    time.sleep(T.ONLINE_S + 0.3)
    run_in(A, T.sync, A, "inline")
    pb = next((p for p in T.state(A)["pcs"] if not p["me"]), {})
    ok(pb.get("status") == "offline", f"no new beat for ONLINE_S: offline ({pb.get('status')})")
    BLOCK.add(A.home)
    run_in(A, T.sync, A, "inline")
    BLOCK.discard(A.home)
    pb = next((p for p in T.state(A)["pcs"] if not p["me"]), {})
    ok(pb.get("status") == "unknown" and T.state(A)["sync"]["ok"] is False, f"A cannot fetch: PC 2 unknown ({pb.get('status')})")
    run_in(B, T.sync, B, "inline")
    run_in(A, T.sync, A, "inline")


def t5_eligible(A, B):
    section("5. send eligibility (send_check)")
    from studio import teamsend as TS
    mkvid(A, "ok1")
    c = TS.send_check("ok1", ctx=A)
    ok(c["ok"] and c["plan"] and c["target"]["label"] == "PC 2", f"a waiting video with a plan can go ({c['why']})")
    markers = {"fetch_run.json": "{}", "fetch.log": "x", "redo.log": "x", "sources.json": '{"1": {"file": "a"}}',
               "media/shot_1.mp4": "x", "pool/f.mp4": "x", "pool_photos/p.jpg": "x", "review/r.json": "x"}
    for i, (m, body) in enumerate(markers.items()):
        s = f"tl{i}"
        mkvid(A, s)
        p = os.path.join(A.proj, s, *m.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").write(body)
        ok("too_late" in TS.send_check(s, ctx=A)["why"], f"too_late: {m}")
    mkvid(A, "tlp")
    json.dump({"steps": {"footage": {"pct": 5}}}, open(os.path.join(A.proj, "tlp", "progress.json"), "w"))
    ok("too_late" in TS.send_check("tlp", ctx=A)["why"], "too_late: footage progress above 0")
    j = mkvid(A, "tls")
    j["stages"]["fetch"]["status"] = "running"
    json.dump(j, open(os.path.join(A.proj, "tls", "job.json"), "w"))
    ok("too_late" in TS.send_check("tls", ctx=A)["why"], "too_late: stages.fetch not pending")
    mkvid(A, "tlq")
    os.makedirs(os.path.join(A.root, "library", "sourcing"), exist_ok=True)
    open(os.path.join(A.root, "library", "sourcing", "tlq.json"), "w").write("{}")
    ok("too_late" in TS.send_check("tlq", ctx=A)["why"], "too_late: a sourcing ticket")
    mkvid(A, "tlh")
    json.dump({"pid": os.getppid(), "what": "x", "started": time.time()}, open(os.path.join(A.proj, "tlh", ".fetch.lock"), "w"))
    ok("too_late" in TS.send_check("tlh", ctx=A)["why"], "too_late: a live project lock")
    mkvid(A, "cnt")
    os.makedirs(os.path.join(A.proj, "cnt", "plan_parts"), exist_ok=True)
    open(os.path.join(A.proj, "cnt", "plan_parts", "map_1.json"), "w").write("{}")
    ok("counter" in TS.send_check("cnt", ctx=A)["why"], "counter: a mapping (absolute paths inside)")
    mkvid(A, "vcl", audio=False, words=False, plan=False, voice="clone:abc")
    ok("voice" in TS.send_check("vcl", ctx=A)["why"], "voice: a cloned voice without its voice-over")
    mkvid(A, "ved", audio=False, words=False, plan=False, voice="en-US-AriaNeural")
    open(os.path.join(A.proj, "ved", "script.txt"), "w").write("a script")
    c = TS.send_check("ved", ctx=A)
    ok(c["ok"], f"an edge-tts voice without its voice-over: it is made there ({c['why']})")
    mkvid(A, "big")
    old = T.SEND_MAX
    T.SEND_MAX = 1000
    ok("big" in TS.send_check("big", ctx=A)["why"], "big: over the send cap")
    T.SEND_MAX = old
    mkvid(A, "pbd")
    open(os.path.join(A.proj, "pbd", "plan.json"), "w").write("{}")
    ok("plan_bad" in TS.send_check("pbd", ctx=A)["why"], "plan_bad: a plan without shots")
    mkvid(A, "bsy")
    TS._procs = lambda slug: [("studio.fetch", 4242, {4242})]
    ok("busy" in TS.send_check("bsy", ctx=A, live=True)["why"], "busy: a step runs for it (live)")
    TS._procs = lambda slug: None
    ok("busy" in TS.send_check("bsy", ctx=A, live=True)["why"], "busy: this PC cannot list processes (never read as nothing)")
    TS._procs = lambda slug: []
    mkvid(A, "pg", runner="page")
    ok("page" in TS.send_check("pg", ctx=A)["why"], "page: a page-run request")
    mkvid(A, "ap", autopilot=True)
    ok("page" in TS.send_check("ap", ctx=A)["why"], "page: an Autopilot request")
    j = mkvid(A, "knd")
    j["kind"] = "shorts"
    json.dump(j, open(os.path.join(A.proj, "knd", "job.json"), "w"))
    ok("kind" in TS.send_check("knd", ctx=A)["why"], "kind: another desk's request")
    j = mkvid(A, "wrk")
    j["team"] = {"role": "worker", "job": "x", "epoch": 1, "home": "h", "claimed": False}
    json.dump(j, open(os.path.join(A.proj, "wrk", "job.json"), "w"))
    ok("worker" in TS.send_check("wrk", ctx=A)["why"], "worker: a received video is never sent on")
    # J1: a CLI send is not busy because of itself
    from app import status as S
    real = SAVED.get((S, "_procs"), S._procs)
    S._procs = lambda slug: [("studio.team", os.getpid(), {os.getpid()}), ("studio.team", 777, {777, os.getppid()}),
                             ("studio.fetch", 999999, {999999})]
    TS._procs = SAVED[(TS, "_procs")]
    got = TS._procs("x")
    S._procs = lambda slug: []
    TS._procs = lambda slug: []
    ok(got == [("studio.fetch", 999999, {999999})], f"J1: the send's own process (and its launcher) is not 'busy' ({got})")
    # J3: version skew
    old = B.code
    B.code = "zzz9999"
    run_in(B, T.push_beat, B, True)
    run_in(A, T.sync, A, "inline")
    ok("version" in TS.send_check("ok1", ctx=A)["why"], "version: the other PC runs another version")
    B.code = old
    run_in(B, T.push_beat, B, True)
    run_in(A, T.sync, A, "inline")
    ok(TS.send_check("ok1", ctx=A)["ok"], "the same version again: it can go")


def canaries(ctx, slug):
    pd = os.path.join(ctx.proj, slug)
    for rel in (".env", "cookies.txt", ".lanes/x.txt", "yta-license.key", "user_voices/v.wav"):
        p = os.path.join(pd, *rel.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").write("CANARY-SECRET-" + rel)
    for rel in (".env", "cookies.txt", "yta-license.key", "user_voices/x/v.wav"):
        p = os.path.join(ctx.root, *rel.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").write("CANARY-SECRET-" + rel)


def t6_send(A, B):
    section("6. send A -> B: exactly the allowlist, never a secret; A refuses every step afterwards")
    from studio import teamsend as TS
    mkvid(A, "snd", gfx="merged")
    open(os.path.join(A.proj, "snd", "script.txt"), "w").write("the script")
    canaries(A, "snd")
    r = TS.send("snd", ctx=A, wait=True)
    j = job(A, "snd")
    ok(r.get("state") == "sending" and j.get("status") == "sent" and j["team"]["state"] == "sent",
       f"sent: status sent, team state sent ({r}, {j.get('team', {}).get('state')}, {j.get('team', {}).get('why')})")
    me, key = A.node(), j["team"]["job"]
    tkt = G.unseal(A.open_keys(), "ticket", remote_git(A, "show", f"main:jobs/{me}/{key}.json").stdout)
    ok(tkt is not None and tkt["to"] == B.node() and tkt["epoch"] == 1, "the ticket on main: sealed, to PC 2, epoch 1")
    paths = sorted(f["path"] for f in tkt["files"])
    from studio.teamsend import PATH_RE
    ok(all(PATH_RE.match(p) for p in paths), f"every path is in the allowlist ({paths})")
    ok({"job.json", "voice.mp3", "words.json", "plan.json", "script.txt", "plan_parts/gmeta.json", "plan_parts/gmerged.json",
        "plan_parts/g1.json", "plan_parts/g2.json"} <= set(paths), "the voice-over, words, plan, script and the merged graphics went")
    ok("plan_parts/g1.prompt.md" not in paths, "graphics prompts stay")
    blob = all_objects_text(remote_dir(A)) + all_objects_text(A.p("repo.git"))
    ok(b"CANARY-SECRET" not in blob, "no canary (.env, cookies, lanes, licence, voices) in any git object")
    pw = tkt["payload"]
    names = remote_git(A, "ls-tree", "--name-only", pw).stdout.decode().split()
    ok(names and all(re.fullmatch(r"f\d{3}", n) for n in names), f"the payload ref holds flat blobs f000... ({len(names)})")
    wf = next(f for f in tkt["files"] if f["path"] == "words.json")
    wj = json.loads(remote_git(A, "show", f"{pw}:{wf['name']}").stdout)
    ok(wj.get("audio") == "", "words.json's audio path is emptied in the payload")
    jf = next(f for f in tkt["files"] if f["path"] == "job.json")
    jj = json.loads(remote_git(A, "show", f"{pw}:{jf['name']}").stdout)
    ok(set(jj) == {"id", "slug", "title", "created", "audio", "audio_seconds", "options"} and jj["options"]["runner"] == "claude",
       f"job.json rebuilt with the allowlisted keys ({sorted(jj)})")
    mkvid(A, "snd2", gfx="partial")
    TS.send("snd2", ctx=A, wait=True)
    j2 = job(A, "snd2")
    t2 = G.unseal(A.open_keys(), "ticket", remote_git(A, "show", f"main:jobs/{me}/{j2['team']['job']}.json").stdout)
    ok(t2 and t2["graphics"] == "dropped" and not any(f["path"].startswith("plan_parts/") for f in t2["files"]),
       "a graphics pass not merged: none of its parts go (graphics dropped)")
    out, _ = S_main(A, ["list"])
    ok("TEAM MODE (BETA) - sent to your other PC" in out and re.search(r"snd\s+sent -> PC 2:", out) is not None,
       "app.status list groups it under TEAM MODE")
    ok(not re.search(r"^snd\s+(waiting|running)", out, re.M), "... and never as a waiting row")
    out, _ = S_main(A, ["show", "snd"])
    ok("SENT TO PC 2" in out and "EFFORT" not in out and "NICHE" not in out, "show prints only the SENT TO block (J2)")
    from app import status as S
    S.PROJ, old = A.proj, S.PROJ
    try:
        with T.context(A):
            chk = S.check("snd")
    finally:
        S.PROJ = old
    ok(chk[-1].startswith("VERDICT: sent to PC 2"), f"check's verdict: sent to PC 2 ({chk[-1][:90]})")
    # every guarded writer refuses on A
    from studio import joblock, render_parts, commentary, aibroll, retime, voices
    from app import jobs as JB
    refused = []
    take = os.path.join(TMP, "new_take.mp3")
    open(take, "wb").write(os.urandom(2000))
    before = {f: open(os.path.join(A.proj, "snd", f), "rb").read() for f in ("voice.mp3", "words.json", "plan.json")}
    fake_tr = type(sys)("studio.transcribe")                  # (no guard: retime would rewrite the voice + plan, then transcribe)
    fake_tr.transcribe = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("retime reached its transcription"))
    real_tr = sys.modules.get("studio.transcribe")
    sys.modules["studio.transcribe"] = fake_tr
    real_jb = (JB.PROJ, JB.s_voice)                         # (no guard: voiceover would make a new voice for it here)
    JB.PROJ, JB.s_voice = A.proj, lambda j: (_ for _ in ()).throw(RuntimeError("voiceover reached its voice"))
    try:
        with T.context(A), cwd(A.root):
            for name, fn in (("joblock.guard_plan", lambda: joblock.guard_plan("snd")),
                             ("joblock.hold", lambda: joblock.hold("snd", "x").__enter__()),
                             ("app.status _set", lambda: S._set("snd", job(A, "snd"), "plan", 50)),
                             ("render_parts.run", lambda: render_parts.run("snd")),
                             ("commentary._set", lambda: commentary._set("snd", True)),
                             ("retime.retime", lambda: retime.retime("snd", take)),
                             ("voices.voiceover", lambda: voices.voiceover("snd"))):
                try:
                    fn()
                    refused.append((name, False))
                except SystemExit as e:
                    refused.append((name, "[team]" in str(e)))
                except RuntimeError:                              # (no guard: retime / voiceover got as far as their work)
                    refused.append((name, False))
            old_p = aibroll.PROJ
            aibroll.PROJ = A.proj
            try:
                aibroll._apply("snd", {"files": {}})
                refused.append(("aibroll._apply", False))
            except SystemExit as e:
                refused.append(("aibroll._apply", "[team]" in str(e)))
            finally:
                aibroll.PROJ = old_p
    finally:
        JB.PROJ, JB.s_voice = real_jb
        if real_tr is not None:
            sys.modules["studio.transcribe"] = real_tr
        else:
            sys.modules.pop("studio.transcribe", None)
    ok(not os.path.exists(os.path.join(A.proj, "snd", "_old_take"))
       and all(open(os.path.join(A.proj, "snd", f), "rb").read() == b for f, b in before.items()),
       "retime / voiceover touched nothing of the sent video (no _old_take, its voice-over, words.json and plan.json unchanged)")
    for name, r_ in refused:
        ok(r_, f"{name} refuses a sent video")
    for cmd in (["start", "snd"], ["done", "snd", "snd/out/x.mp4"], ["use-style", "snd", "any_style"], ["set", "snd", "plan", "50"]):
        out, code = S_main(A, cmd)
        ok("[team]" in out and "sent to PC 2" in out, f"app.status {cmd[0]} refuses a sent video")
    ok(job(A, "snd")["status"] == "sent", "the sent video's job.json is unchanged")
    import studio.plan_gemini as PGM                          # (plan_gemini, plan_agents, handplan... call guard_plan)
    src = open(PGM.__file__, encoding="utf-8").read()
    ok("guard_plan(" in src, "plan_gemini goes through joblock.guard_plan")


def t7_receive(A, B):
    section("7. receive (B): verified, an ordinary waiting request; bad payloads refused, A restored")
    from studio import teamsend as TS
    run_in(B, T.sync, B, "inline")
    run_in(B, T.sync, B, "inline")
    jb = job(B, "snd")
    ok(jb.get("status") == "waiting" and jb.get("options", {}).get("runner") == "claude" and jb.get("team", {}).get("role") == "worker",
       f"B: snd is a waiting request, runner claude, role worker ({jb.get('status')})")
    w = json.load(open(os.path.join(B.proj, "snd", "words.json"), encoding="utf-8"))
    ok(w["audio"] == os.path.abspath(os.path.join(B.proj, "snd", "voice.mp3")), "words.json's audio = B's own path")
    ok(open(os.path.join(B.proj, "snd", "voice.mp3"), "rb").read() == open(os.path.join(A.proj, "snd", "voice.mp3"), "rb").read(),
       "the voice-over arrived byte for byte")
    ok(not os.path.exists(os.path.join(B.proj, "snd", ".env")) and not os.path.exists(os.path.join(B.proj, "snd", "cookies.txt")),
       "no canary on B")
    ok(jb["stage"] == "plan" and jb["stages"]["plan"]["status"] == "done", "its stages: plan done (the plan came)")
    ok(not glob.glob(os.path.join(B.proj, ".team-in-*")), "no staging folder left")
    out, _ = S_main(B, ["list"])
    ok(re.search(r"snd\s+waiting .*\[from PC 1 - Team mode", out) is not None, "B's list: [from PC 1 - Team mode ...]")
    out, _ = S_main(B, ["show", "snd"])
    ok("TEAM MODE (BETA) - this video came from PC 1" in out and "do NOT plan again" in out and "start it first" in out,
       "B's show prints the TEAM MODE block")
    run_in(A, T.sync, A, "inline")
    ok(job(A, "snd")["team"]["state"] == "got", f"A sees it got ({job(A, 'snd')['team']['state']})")
    pw = G.unseal(A.open_keys(), "ticket", remote_git(A, "show", f"main:jobs/{A.node()}/{job(A, 'snd')['team']['job']}.json").stdout)["payload"]
    ok(remote_git(A, "rev-parse", "--verify", "-q", pw).returncode != 0, "the payload ref was deleted after the unpack")
    # a tampered payload: the ticket's sha no longer matches
    mkvid(A, "tmp1")
    TS.send("tmp1", ctx=A, wait=True)
    j = job(A, "tmp1")
    key = j["team"]["job"]
    path = f"jobs/{A.node()}/{key}.json"
    tk = G.unseal(A.open_keys(), "ticket", remote_git(A, "show", f"main:{path}").stdout)
    tk["files"][1]["sha256"] = "0" * 64
    _remote_commit(A, {path: G.dumps(G.seal(A.seal_key(), "ticket", tk))})
    run_in(B, T.sync, B, "inline")
    run_in(A, T.sync, A, "inline")
    ja = job(A, "tmp1")
    ok(not os.path.exists(os.path.join(B.proj, "tmp1")), "a payload whose sha does not match is not unpacked")
    ok(ja.get("status") == "waiting" and ja["team"]["state"] == "refused" and "bad_payload" in ja["team"].get("why", ""),
       f"A: back to waiting, refused (bad_payload) ({ja.get('status')}, {ja['team'].get('why')})")
    # a ticket without the team's seal
    bad = dict(tk, job="forged1", slug="forged1", mac="f" * 32)
    _remote_commit(A, {f"jobs/{A.node()}/forged1.json": json.dumps(bad).encode()})
    run_in(B, T.sync, B, "inline")
    ok(not os.path.exists(os.path.join(B.proj, "forged1")), "a ticket the team secret did not seal is ignored")
    # a path outside the allowlist
    mkvid(A, "trv")
    TS.send("trv", ctx=A, wait=True)
    key = job(A, "trv")["team"]["job"]
    path = f"jobs/{A.node()}/{key}.json"
    tk = G.unseal(A.open_keys(), "ticket", remote_git(A, "show", f"main:{path}").stdout)
    tk["files"][0]["path"] = "../../evil.txt"
    _remote_commit(A, {path: G.dumps(G.seal(A.seal_key(), "ticket", tk))})
    run_in(B, T.sync, B, "inline")
    ok(not os.path.exists(os.path.join(B.root, "evil.txt")) and not os.path.exists(os.path.join(B.proj, "trv")),
       "a path-traversal name is refused (bad_path)")
    run_in(A, T.sync, A, "inline")
    ok(job(A, "trv")["team"].get("why") == "bad_path", f"A hears bad_path ({job(A, 'trv')['team'].get('why')})")
    # a member's style: installed when missing, never overwritten
    sd = os.path.join(A.root, "user_styles", "mystyle")
    os.makedirs(os.path.join(sd, "ref"), exist_ok=True)
    os.makedirs(os.path.join(sd, "research"), exist_ok=True)
    open(os.path.join(sd, "theme.py"), "w").write("STYLE = {'name': 'Mine'}\n")
    json.dump({"id": "mystyle", "name": "Mine", "status": "ready", "ref": "r.mp4", "files": ["x"]}, open(os.path.join(sd, "request.json"), "w"))
    open(os.path.join(sd, "preview.mp4"), "wb").write(b"0" * 5000)
    open(os.path.join(sd, "ref", "studied.mp4"), "wb").write(b"0" * 100)
    open(os.path.join(sd, "research", "BREAKDOWN.md"), "w").write("notes")
    open(os.path.join(sd, "research", "frames.jpg"), "wb").write(b"0")
    mkvid(A, "sty", style="mystyle")
    c = TS.send_check("sty", ctx=A)
    ok(c["ok"] and c["style"] and c["style"]["id"] == "mystyle", f"the style goes along (B lacks it) ({c['why']})")
    TS.send("sty", ctx=A, wait=True)
    run_in(B, T.sync, B, "inline")
    bs = os.path.join(B.root, "user_styles", "mystyle")
    ok(os.path.isfile(os.path.join(bs, "theme.py")) and os.path.isfile(os.path.join(bs, "research", "BREAKDOWN.md")),
       "B installed the missing style (theme.py, research/BREAKDOWN.md)")
    rq = json.load(open(os.path.join(bs, "request.json")))
    ok("ref" not in rq and "files" not in rq and rq.get("status") == "ready", "its request.json without ref / files")
    ok(not os.path.exists(os.path.join(bs, "preview.mp4")) and not os.path.exists(os.path.join(bs, "ref"))
       and not os.path.exists(os.path.join(bs, "research", "frames.jpg")), "never preview.mp4, ref/ or other research files")
    sd2 = os.path.join(A.root, "user_styles", "style2")
    os.makedirs(sd2)
    open(os.path.join(sd2, "theme.py"), "w").write("STYLE = {'name': 'A2'}\n")
    json.dump({"id": "style2", "status": "ready"}, open(os.path.join(sd2, "request.json"), "w"))
    mkvid(A, "sty2", style="style2")
    TS.send("sty2", ctx=A, wait=True)
    b2 = os.path.join(B.root, "user_styles", "style2")
    os.makedirs(b2)
    open(os.path.join(b2, "theme.py"), "w").write("B's OWN\n")
    run_in(B, T.sync, B, "inline")
    ok(open(os.path.join(b2, "theme.py")).read() == "B's OWN\n", "an existing style id on B is never overwritten")
    run_in(B, T.push_beat, B, True)
    run_in(A, T.sync, A, "inline")
    mkvid(A, "sty3", style="style2")
    ok("style_differs" in TS.send_check("sty3", ctx=A)["why"], "the same style id with another look on B: style_differs")


def t8_claims(A, B):
    section("8. claims: start claims (first push wins), take back before it, give back, the stall rule")
    from studio import teamsend as TS
    jb = job(B, "snd")
    try:
        F.guard_job("snd", jb, "plan it")
        ok(False, "B's guard refuses before the start")
    except SystemExit as e:
        ok("start it first" in str(e), "B's guard refuses before the start ('start it first')")
    out, code = S_main(B, ["start", "snd"])
    jb = job(B, "snd")
    ok(jb.get("status") == "running" and jb["team"].get("claimed") and "[team] claimed" in out, f"B start: claimed + running ({out[-120:]})")
    r = TS.takeback(A, "snd")
    ok(r.get("error") == "started", f"A's take back after the start: started ({r})")
    run_in(A, T.sync, A, "inline")
    ok(job(A, "snd")["team"]["state"] == "running", f"A sees it running ({job(A, 'snd')['team']['state']})")
    # take back first, then the start is refused
    mkvid(A, "tb1")
    TS.send("tb1", ctx=A, wait=True)
    run_in(B, T.sync, B, "inline")
    r = TS.takeback(A, "tb1")
    ja = job(A, "tb1")
    ok(r.get("ok") and ja["status"] == "waiting" and ja["team"]["state"] == "back", f"A takes it back first: waiting again ({r})")
    out, code = S_main(B, ["start", "tb1"])
    ok("took this video back" in out and job(B, "tb1")["status"] == "returned", f"B's start is refused, its copy returned ({out[-100:]})")
    out, _ = S_main(B, ["list"])
    ok("tb1" not in out, "a returned copy is not listed on B")
    # the race: A's take back and B's start at the same moment
    mkvid(A, "race")
    TS.send("race", ctx=A, wait=True)
    run_in(B, T.sync, B, "inline")
    res = {}
    from app import status as S

    def a_side():
        res["a"] = TS.takeback(A, "race")

    def b_side():
        with T.context(B):
            S.PROJ = B.proj
            res["b"] = capture(S.main, ["start", "race"])
    old = S.PROJ
    ts = [threading.Thread(target=a_side), threading.Thread(target=b_side)]
    for t in ts:
        t.start()
    for t in ts:
        t.join(60)
    S.PROJ = old
    cl = remote_git(A, "show", f"team-claim/{A.node()}-{job(A, 'race')['team']['job']}-e1:claim.json").stdout
    role = (json.loads(cl or b"{}")).get("role")
    a_won, b_won = bool(res.get("a", {}).get("ok")), job(B, "race").get("status") == "running"
    ok(a_won != b_won and role == ("home" if a_won else "worker"), f"exactly one claim wins (A {a_won}, B {b_won}, claim {role})")
    run_in(A, T.sync, A, "inline")
    run_in(B, T.sync, B, "inline")
    ja, jb = job(A, "race"), job(B, "race")
    ok((ja["status"] == "waiting" and jb["status"] == "returned") if a_won else (ja["status"] == "sent" and jb["status"] == "running"),
       f"the states agree (A {ja['status']}, B {jb['status']})")
    # give back
    mkvid(A, "gb1")
    TS.send("gb1", ctx=A, wait=True)
    run_in(B, T.sync, B, "inline")
    r = TS.giveback(B, "gb1")
    run_in(A, T.sync, A, "inline")
    ok(r.get("ok") and job(B, "gb1")["status"] == "returned" and job(A, "gb1")["status"] == "waiting"
       and job(A, "gb1")["team"]["state"] == "given_back", f"B gives it back: A waiting again ({r})")
    # the stall rule (B1: the claim ref is kept, moved to role giveback)
    for s in ("stl", "stk"):
        mkvid(A, s)
        TS.send(s, ctx=A, wait=True)
    run_in(B, T.sync, B, "inline")
    S_main(B, ["start", "stl"])
    S_main(B, ["start", "stk"])
    open(os.path.join(B.proj, "stk", "fetch_run.json"), "w").write("{}")
    old_t = time.time() - 3600
    for s in ("stl", "stk"):
        for f in ("job.json", "plan.json", "progress.json", "fetch_run.json"):
            p = os.path.join(B.proj, s, f)
            if os.path.exists(p):
                os.utime(p, (old_t, old_t))
    TS._STALL_AT.clear()
    run_in(B, T.sync, B, "inline")
    ok(job(B, "stl")["status"] == "returned", f"a claimed video with nothing before its footage step for STALL_GIVEBACK_S goes back ({job(B, 'stl')['status']})")
    ok(job(B, "stk")["status"] == "running", "one whose footage step started stays")
    key = job(A, "stl")["team"]["job"]
    cl = json.loads(remote_git(A, "show", f"team-claim/{A.node()}-{key}-e1:claim.json").stdout or b"{}")
    ok(cl.get("role") == "giveback", f"its claim ref stays, moved to role giveback ({cl.get('role')})")
    run_in(A, T.sync, A, "inline")
    ok(job(A, "stl")["status"] == "waiting" and job(A, "stl")["team"].get("why") == "stalled", "A: waiting again (stalled)")


def t9_results(A, B):
    section("9. results back: done there, the drop folder, an error, done while offline (outbox)")
    from studio import teamsend as TS
    os.makedirs(os.path.join(B.proj, "snd", "out"), exist_ok=True)
    open(os.path.join(B.proj, "snd", "out", "snd_sd.mp4"), "wb").write(b"\0" * 3000)
    open(os.path.join(B.proj, "snd", "CREDITS.md"), "w").write("credits")
    drop = os.path.join(TMP, "drop")
    os.makedirs(drop)
    ok(T.set_drop(drop, ctx=B).get("ok"), "B saves its drop folder")
    ok(T.set_drop(os.path.join(TMP, "nope"), ctx=B).get("error") == "drop_bad", "a folder that does not exist: drop_bad")
    out, _ = S_main(B, ["done", "snd", "snd/out/snd_sd.mp4"])
    ok("[team] sent back" in out, f"B done: sent back ({out.strip()[-120:]})")
    run_in(B, T.sync, B, "inline")
    dp = os.path.join(drop, "YTA Team", "snd", "snd_sd.mp4")
    ok(os.path.isfile(dp) and os.path.isfile(os.path.join(drop, "YTA Team", "snd", "CREDITS.md")), "B copied the MP4 + CREDITS.md into the drop folder")
    run_in(A, T.sync, A, "inline")
    ja = job(A, "snd")
    ok(ja["status"] == "sent" and ja["team"]["state"] == "done_there" and ja["team"].get("video_there") == "projects/snd/out/snd_sd.mp4"
       and ja["team"].get("drop_there") == "YTA Team/snd/snd_sd.mp4", f"A: done there + where it is ({ja['team']})")
    out, _ = S_main(A, ["list"])
    ok(re.search(r"snd\s+sent -> PC 2: ready on PC 2", out) is not None, "A's list: ready on PC 2")
    # an error
    out, _ = S_main(B, ["error", "stk", r"render failed at C:\Users\someone\secret\path"])
    run_in(A, T.sync, A, "inline")
    je = job(A, "stk")
    ok(je["team"]["state"] == "error" and "render failed" in je["team"].get("why", "") and "someone" not in je["team"].get("why", ""),
       f"A shows the error (its paths scrubbed) ({je['team'].get('why')})")
    # done while offline: the outbox, flushed by the next sync
    mkvid(A, "obx")
    TS.send("obx", ctx=A, wait=True)
    run_in(B, T.sync, B, "inline")
    S_main(B, ["start", "obx"])
    os.makedirs(os.path.join(B.proj, "obx", "out"), exist_ok=True)
    open(os.path.join(B.proj, "obx", "out", "obx.mp4"), "wb").write(b"\0" * 100)
    BLOCK.add(B.home)
    out, _ = S_main(B, ["done", "obx", "obx/out/obx.mp4"])
    ok("gets it when this PC's studio runs" in out and glob.glob(B.p("outbox", "*.json")), f"offline at done: the outbox ({out.strip()[-90:]})")
    ok(job(B, "obx")["status"] == "done", "done still works offline")
    BLOCK.discard(B.home)
    run_in(B, T.sync, B, "inline")
    ok(not glob.glob(B.p("outbox", "*.json")), "the next sync flushed the outbox")
    run_in(A, T.sync, A, "inline")
    ok(job(A, "obx")["team"]["state"] == "done_there", f"A sees it done ({job(A, 'obx')['team']['state']})")


def t10_offline(A, B):
    section("10. a PC that cannot reach the team: no start (no claim), its turn waits, it never takes a turn over")
    from studio import teamsend as TS, teamturn as TT
    mkvid(A, "off1")
    TS.send("off1", ctx=A, wait=True)
    run_in(B, T.sync, B, "inline")
    BLOCK.add(B.home)
    out, code = S_main(B, ["start", "off1"])
    ok("start needs a quick check with your team" in out and job(B, "off1")["status"] == "waiting", f"offline: start refused ({out.strip()[-80:]})")
    key = job(A, "off1")["team"]["job"]
    ok(remote_git(A, "rev-parse", "--verify", "-q", f"team-claim/{A.node()}-{key}-e1").returncode != 0, "... and no claim was made")
    BLOCK.discard(B.home)
    # A holds the turn, then stops beating (killed); B cannot fetch: it never takes it over, even after LEASE_DEAD_S
    hA, how = TT._take(A, "off1", "test", lambda m: None, None, deadline=time.monotonic() + W[0])
    ok(hA is not None, "A holds the turn")
    BLOCK.add(B.home)
    said = []
    res = {}

    def b_take():
        res["b"] = TT._take(B, "off1", "test", said.append, None, deadline=time.monotonic() + T.LEASE_DEAD_S + 1.5)
    t = threading.Thread(target=b_take)
    t.start()
    ok(wait_until(lambda: (T._jload(B.p("waits", "off1.json"), {}) or {}).get("reason") == "net", W[0]),
       "B waits for its turn (reason net)")
    t.join(W[0] + T.LEASE_DEAD_S)
    BLOCK.discard(B.home)
    ok(res.get("b", (None,))[0] is None and res["b"][1] == "timeout", f"B never took a dead turn while it could not fetch ({res.get('b')})")
    ok(any("cannot reach your team" in s for s in said), f"its line names the fix ({said[:1]})")
    if hA is not None:
        TT._release(hA)


def _rel(TT, *hs):
    for h in hs:
        if h is not None:
            TT._release(h)


def t11_turn(A, B):
    section("11. the YouTube turn: one PC at a time, fence before a take-over, fairness, stall, re-entrant, run alone")
    from studio import teamturn as TT
    saidB = []
    ev = {}

    def a_hold(stop):
        with TT.yt_turn("ta", "footage fetch", say=lambda m: None, ctx=A) as h:
            ev["a_h"] = h
            stop.wait(4 * W[0])

    stop = threading.Event()
    ta = threading.Thread(target=a_hold, args=(stop,))
    ta.start()
    ok(wait_until(lambda: "a_h" in ev and ev["a_h"] is not None, W[0]), "A holds the turn")

    def b_take():
        with TT.yt_turn("tb", "footage fetch", say=saidB.append, ctx=B) as h:
            ev["b_h"] = h
            ev["b_at"] = time.time()
    tb = threading.Thread(target=b_take)
    tb.start()
    ok(wait_until(lambda: os.path.exists(B.p("waits", "tb.json")), W[0]), "B waits (waits/tb.json)")
    ok(wait_until(lambda: any("[fetch] queued: PC 1 is downloading footage" in s for s in saidB), W[0]),
       f"B says it: [fetch] queued: PC 1 is downloading footage ({saidB[:1]})")
    lw = T.local_wait("tb", B)
    ok(lw is not None and lw.get("holder") == "PC 1", "app.status check reads the wait")
    from app import status as S
    old = S.PROJ
    S.PROJ = B.proj
    os.makedirs(os.path.join(B.proj, "tb"), exist_ok=True)
    try:
        with T.context(B):
            chk = S.check("tb")
    finally:
        S.PROJ = old
    ok(any("waits for the team's YouTube turn" in x for x in chk) and "not stuck" in chk[-1], f"check: not stuck ({chk[-1][:80]})")
    ok("b_h" not in ev, "B does not hold it while A does")
    t_rel = time.time()
    stop.set()
    ta.join(W[0])
    tb.join(2 * W[0])
    ok(ev.get("b_h") is not None and ev["b_at"] >= t_rel, "A released -> B took it")
    ok(not os.path.exists(B.p("waits", "tb.json")), "its waits file is gone")
    run_in(A, T.sync, A, "inline")
    ok(G.Repo(A).ref_tip(T.TURN) is None, "a fetch prunes the released lease (refs/remotes/origin/team-yt/turn gone)")
    # create over an existing ref is refused
    hA, _ = TT._take(A, "c1", "t", lambda m: None, None, deadline=time.monotonic() + W[0])
    with G.lock(B.home):
        oc, why, sha = G.Repo(B).ref_create(T.TURN, {"lease.json": b"{}"})
    ok(oc == G.LOST, f"a create over an existing lease: LOST ({oc})")
    # A's beat stops (a killed holder): B takes over after LEASE_DEAD_S, A's next beat is rejected, yt_check stops it
    hB = None
    if hA is not None:
        TT._register(hA)
        hA.stop.set()
        hA.thread.join(W[0])
        t0 = time.time()
        hB, how = TT._take(B, "c2", "t", lambda m: None, None, deadline=time.monotonic() + T.LEASE_DEAD_S + 2 * W[0])
        ok(hB is not None and time.time() - t0 >= T.LEASE_DEAD_S - 0.2,
           f"B took the dead turn over after LEASE_DEAD_S ({time.time() - t0:.1f} s, LEASE_DEAD_S {T.LEASE_DEAD_S:.1f})")
        oc = hA.push()
        ok(oc == G.LOST and hA.lost, "A's next beat is rejected: lost")
        old_r = T.REGAIN_MAX_S
        T.REGAIN_MAX_S = 1.0
        err = {}

        def a_check():
            try:
                TT.yt_check(ctx=A)
                err["e"] = None
            except TT.FenceLost as e:
                err["e"] = e
        t = threading.Thread(target=a_check)
        t.start()
        t.join(2 * W[0])
        T.REGAIN_MAX_S = old_r
        ok(isinstance(err.get("e"), TT.FenceLost), f"A's yt_check stops its lane (FenceLost) after REGAIN_MAX_S ({err})")
        _rel(TT, hA)
    else:
        ok(False, "A held the turn for the take-over checks")
    _rel(TT, hB)
    # a fence before anyone may take over: A without a successful push for FENCE_S is fenced before B could steal
    hA2, _ = TT._take(A, "c3", "t", lambda m: None, None, deadline=time.monotonic() + W[0])
    if hA2 is not None:
        BLOCK.add(A.home)
        time.sleep(T.FENCE_S + 0.2)
        T.sync_refs(B)
        ok(hA2.fenced() and not TT._dead(B, G.Repo(B).ref_tip(T.TURN)), "A is fenced (FENCE_S) while B may not take over yet (LEASE_DEAD_S)")
        BLOCK.discard(A.home)
        # a wake from sleep: fenced until a push confirms the turn again
        hA2.ok = (hA2.ok[0] - 100000, hA2.ok[1])
        held0 = list(F.HELD)
        F.HELD.append(hA2)
        n0 = hA2.n
        TT.yt_check(ctx=A)
        F.HELD[:] = held0
        ok(hA2.n == n0 + 1 and not hA2.fenced(), "a simulated wake: fenced until yt_regain pushed again")
        _rel(TT, hA2)
    else:
        ok(False, "A held the turn for the fence checks")
    # fairness: B waits, A releases and wants it again at once -> B first
    hA3, _ = TT._take(A, "f1", "t", lambda m: None, None, deadline=time.monotonic() + W[0])
    got = []

    def b_wait():
        h, _ = TT._take(B, "f2", "t", lambda m: None, None, deadline=time.monotonic() + 2 * W[0])
        got.append(("B", time.time()))
        if h:
            time.sleep(0.5)
            TT._release(h)
    tb = threading.Thread(target=b_wait)
    tb.start()
    wait_until(lambda: os.path.exists(B.p("waits", "f2.json")), W[0])
    _rel(TT, hA3)
    hA4, _ = TT._take(A, "f3", "t", lambda m: None, None, deadline=time.monotonic() + 2 * W[0])
    got.append(("A", time.time()))
    tb.join(2 * W[0])
    ok([g[0] for g in sorted(got, key=lambda x: x[1])][:1] == ["B"], f"fairness: the waiting PC goes first ({[g[0] for g in got]})")
    _rel(TT, hA4)
    # a stalled probe: no more beats, the lease dies
    hS, _ = TT._take(A, "s1", "t", lambda m: None, lambda h: ("same",), deadline=time.monotonic() + W[0])
    if hS is not None:
        TT._register(hS)
        ok(wait_until(lambda: hS.stalled, T.LEASE_STALL_S + W[0]), "no progress for LEASE_STALL_S: the holder says its turn is given up")
        time.sleep(2 * T.LEASE_BEAT_S + 2 * LAT[0])            # (a beat already on its way lands)
        n1 = hS.n
        time.sleep(3 * T.LEASE_BEAT_S + LAT[0])
        ok(hS.n == n1, f"... and its beats stop ({n1} -> {hS.n})")
        hB2, _ = TT._take(B, "s2", "t", lambda m: None, None, deadline=time.monotonic() + T.LEASE_DEAD_S + 2 * W[0])
        ok(hB2 is not None, "... and the other PC takes the turn after LEASE_DEAD_S")
        with TT._HL:
            TT._HELD.pop(A.home, None)
        if hS in F.HELD:
            F.HELD.remove(hS)
        hS.stop.set()
        _rel(TT, hB2)
    else:
        ok(False, "A held the turn for the stall checks")
    # re-entrant: a nested take in one process makes no second lease
    with TT.yt_turn("n1", "fetch", say=lambda m: None, ctx=A) as h1:
        with TT.yt_turn("n1", "rushes", say=lambda m: None, ctx=A) as h2:
            same = h1 is not None and h1 is h2 and h1.depth == 2
    ok(same, "a nested yt_turn in one process holds the SAME lease")
    # run alone: a no-op
    T.alone(ctx=B)
    g0 = len(GIT_CALLS)
    with TT.yt_turn("al", "fetch", say=lambda m: None, ctx=B) as h:
        ok(h is None and len(GIT_CALLS) == g0, "run alone: no turn, no git call")
    T.alone(off=True, ctx=B)
    # two takes at the same moment: exactly one holds
    res = []
    bar = threading.Barrier(2)
    for c in (A, B):                                       # (neither just released it: no fairness wait in this race)
        T._rm(c.p("turn.json"))

    def take(c, s_):
        bar.wait()
        h, _ = TT._take(c, s_, "t", lambda m: None, lambda hh: (time.time(),), deadline=time.monotonic() + W[0])
        if h is not None:
            TT._register(h)                               # it beats (its footage "moves"): the other never sees a dead turn
        res.append((c.home, h))
    ts = [threading.Thread(target=take, args=(A, "r1")), threading.Thread(target=take, args=(B, "r2"))]
    for t in ts:
        t.start()
    for t in ts:
        t.join(3 * W[0])
    held = [h for _, h in res if h is not None]
    ok(len(held) == 1, f"two takes at once: exactly one holds ({len(held)})")
    _rel(TT, *held)
    # A4: a boot change restarts the observer's timer; A5: a stale held file of a live pid is a dead holder
    run_in(B, T.sync, B, "inline")
    hA5, _ = TT._take(A, "b1", "t", lambda m: None, None, deadline=time.monotonic() + W[0])
    T.sync_refs(B)
    seen = T._jload(B.p("seen.json"))
    lz = (seen.get("leases") or {}).get(T.TURN)
    ok(lz is not None, "B sees A's lease")
    if lz:
        seen["leases"][T.TURN] = [lz[0], time.time() - 10000, time.monotonic() - 10000, lz[3] + 999]
        T._jsave(B.p("seen.json"), seen)
        ok(not TT._dead(B, G.Repo(B).ref_tip(T.TURN)), "a boot-id change: the observer's timer restarts (never a hurried take-over)")
    held_f = T._jload(A.p("held", "turn.json"))
    if held_f:
        held_f["mark"] = [time.time() - 1000, time.monotonic() - 1000, held_f["mark"][2]]
        T._jsave(A.p("held", "turn.json"), held_f)
    hA6, _ = TT._take(A, "b2", "t", lambda m: None, None, deadline=time.monotonic() + W[0])
    ok(hA6 is not None, "a lease of this PC whose held file is stale (a live, reused pid): a dead holder - taken over")
    _rel(TT, hA6)


def t12_fetch_hooks(A):
    section("12. the fetch / rushes hooks")
    from studio import fetch as FE, rushes as RU, teamturn as TT
    calls = []
    real_check = F.yt_check
    F.yt_check = lambda: calls.append(1)
    real_do = FE._do_shot
    FE._do_shot = lambda cx, si, shot, rt: {"file": "x", "platform": "youtube"}
    try:
        FE._shot(None, 0, {"id": 1}, None)
    finally:
        FE._do_shot = real_do
        F.yt_check = real_check
    ok(calls == [1], "_shot calls yt_check first")
    mkvid(A, "fh1")
    seen = {}
    real_once, real_films, real_j = FE._fetch_once, FE.subject_films, FE._Journal

    class J:
        def __init__(self, *a): pass
        def last(self): pass
        def start(self): pass
        def end(self, how, rc=None): seen["how"], seen["rc"] = how, rc     # (main's fetch() passes the end's exit code too)

    def once(slug, redo=None, retry=False):
        with TT._HL:
            seen["held"] = TT._HELD.get(A.home) is not None
        return "done"
    FE._fetch_once, FE.subject_films, FE._Journal = once, (lambda slug: None), J
    try:
        with T.context(A), cwd(A.root):
            FE.fetch("fh1")
    finally:
        FE._fetch_once, FE.subject_films, FE._Journal = real_once, real_films, real_j
    ok(seen.get("held") and seen.get("how") == "done", f"fetch() holds the team's YouTube turn around its run ({seen})")
    run_in(A, T.sync, A, "inline")
    ok(G.Repo(A).ref_tip(T.TURN) is None, "... and releases it at the end")
    real_dl, real_sw = RU._download, RU._scan_wait

    def dl(slug, specs, height=1080, audio=False, wait=True):
        with TT._HL:
            seen["rheld"] = TT._HELD.get(A.home) is not None
        return None
    RU._download, RU._scan_wait = dl, (lambda pend, free=False: None)
    try:
        with T.context(A), cwd(A.root):
            RU.download("fh1", [])
    finally:
        RU._download, RU._scan_wait = real_dl, real_sw
    ok(seen.get("rheld"), "rushes.download() holds it too")
    src = open(RU.__file__, encoding="utf-8").read()
    ok("teamflag.yt_check()" in src.split("def film(")[1][:2500], "rushes checks the fence before each film")


def t13_unlink(A, B):
    section("13. unlink: refused while busy; else left + beat gone + local files gone, received videos given back")
    from studio import teamsend as TS
    mkvid(A, "ul1")
    TS.send("ul1", ctx=A, wait=True)
    r = T.unlink(A)
    ok(r.get("error") == "busy", f"A has a sent video not settled: busy ({r})")
    run_in(B, T.sync, B, "inline")
    ok(job(B, "ul1").get("status") == "waiting", "B received ul1 (not started)")
    for p in glob.glob(os.path.join(B.proj, "*", "job.json")):          # every received video B still makes: stopped first
        s = os.path.basename(os.path.dirname(p))
        jb = job(B, s)
        if jb.get("status") == "running" and (jb.get("team") or {}).get("role") == "worker":
            S_main(B, ["error", s, "stopped for the test"])
    bnode = B.node()
    r = T.unlink(B)
    ok(r.get("ok"), f"B unlinks ({r})")
    ok(not T.linked(B) and not os.path.exists(B.p("secret.json")) and not os.path.exists(B.p("repo.git"))
       and os.path.exists(B.p("team.log")), "B's team files are gone (team.log stays)")
    ok(job(B, "ul1")["status"] == "returned", "its received video that was not started went back (returned)")
    run_in(A, T.sync, A, "inline")
    nodes = T.active_nodes(A, every=True)
    ok(nodes.get(bnode, {}).get("state") == "left", "B's node file says left")
    ok(remote_git(A, "rev-parse", "--verify", "-q", f"team-beat/{bnode}").returncode != 0, "B's beat ref is deleted")
    ok(job(A, "ul1")["status"] == "waiting" and job(A, "ul1")["team"]["state"] == "given_back", "A: ul1 waiting again (given back)")
    out, _ = S_main(B, ["list"])
    ok("TEAM:" not in out, "B's list has no TEAM line any more")


def t14_gate(A):
    section("14. the secret gate: refused before any push")
    from studio import gemkeys as GK
    envf = os.path.join(TMP, "gem.env")
    open(envf, "w").write("GEMINI_API_KEY=AQ.Ab8RN6canaryKEYcanaryKEYcanary12345\n")
    patch(GK, "ENV_FILE", envf)
    try:
        GK._ENV["sig"] = None
    except Exception:
        pass
    pushes0 = len([c for c in GIT_CALLS if c[0][:1] == ["push"]])
    cases = {"a saved Gemini key": b'{"k": "AQ.Ab8RN6canaryKEYcanaryKEYcanary12345"}',
             "the studio folder": json.dumps({"p": A.root}).encode(),
             "the user's home": ("see " + os.path.expanduser("~").replace("\\", "/") + "/x").encode(),
             "a join code": b"YTA-TEAM-1-abc",
             "a licence code": ('{"t": "' + A.tokens()[0] + '"}').encode()}
    for what, data in cases.items():
        try:
            with G.lock(A.home):
                G.Repo(A).write_main({"results/x/y.json": data}, "t")
            ok(False, f"{what}: refused")
        except G.Refused as e:
            ok("refused to send results/x/y.json" in str(e) and b"canary" not in str(e).encode(), f"{what}: refused (path only)")
    for p in ("projects/x/.env", "cookies.txt", ".lanes/l.txt", "yta-license.key", "user_voices/a.wav", "secret.json"):
        try:
            G.gate({p: b"x"}, "payload", A)
            ok(False, f"{p}: refused")
        except G.Refused:
            ok(True, f"{p}: refused by its name")
    try:
        G.gate({"results/big.json": b"x" * (G.FILE_MAX_MAIN + 1)}, "main", A)
        ok(False, "a main file over 1 MB: refused")
    except G.Refused:
        ok(True, "a main file over 1 MB: refused")
    ok(len([c for c in GIT_CALLS if c[0][:1] == ["push"]]) == pushes0, "no push happened for any of them")
    GK.ENV_FILE = SAVED[(GK, "ENV_FILE")]
    try:
        GK._ENV["sig"] = None
    except Exception:
        pass


def t14b_gate_keys(A):
    section("14b. review fixes - the gate: the bug report's key rules on every payload file that reads as text")
    cases = {"a Pexels key written into a style's theme.py": ("user_styles/s/theme.py",
                                                            b'PEXELS_API_KEY = "a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0"\n'),
             "an sk- key in research notes": ("user_styles/s/research/BREAKDOWN.md", b"my key sk-abcdefghijklmnopqrstuvwxyz012345"),
             "a hf_ token": ("plan.json", b'{"t": "hf_abcdefghijklmnopqrstuvwxyzABCDEFGH12"}'),
             "a cookie line": ("script.txt", b".youtube.com\tTRUE\t/\tTRUE\t1893456000\tSID\tabcdefghijklmnop1234"),
             "this PC's path in a slots .css": ("user_styles/s/slots/a.css",
                                                ("url(C:/Users/" + os.path.basename(os.path.expanduser("~")) + "/x.png)").encode())}
    for what, (path, data) in cases.items():
        try:
            G.gate({path: data}, "payload", A)
            ok(False, f"{what}: refused")
        except G.Refused:
            ok(True, f"{what}: refused (path only)")
    try:
        G.gate({"voice.mp3": b"\xff\xfb\x90\x00" + bytes(range(256)) * 40}, "payload", A)
        ok(True, "a voice-over (no text): its name and size only")
    except G.Refused:
        ok(False, "a voice-over (no text): its name and size only")
    try:
        G.gate({"DESCRIPTION.txt": b"Business inquiries: brand@example.invalid - thanks for watching"}, "payload", A)
        ok(True, "an email of someone else in a description is no secret (never refused)")
    except G.Refused:
        ok(False, "an email of someone else in a description is no secret (never refused)")


def t15_api(A, Z, code):
    section("15. the page's API: only from the page, 1 KB bodies, codes only, the join code no-store")
    from flask import Flask
    from app.team_api import bp
    fa = Flask("team_selftest")
    fa.register_blueprint(bp)
    c = fa.test_client()
    H = {"X-Studio": "1", "Content-Type": "application/json"}
    g0, h0, _ = counts()
    with T.context(Z):
        r = c.get("/api/team")
        r2 = c.get("/api/team/send?slug=zv")
    g1, h1, _ = counts()
    ok(r.get_json() == {"linked": False, "beta": True} and g1 == g0 and h1 == h0,
       f"GET /api/team on a PC that never linked: {{linked: false}}, no git / gh ({r.get_json()})")
    ok(r2.get_json().get("why") == ["not_linked"], "GET /api/team/send there: not_linked")
    sec = A.secret()
    needles = [code, T._b64e(sec), sec.hex()]
    with T.context(A):
        st = c.get("/api/team")
        ok(st.get_json().get("linked") is True and not any(n in st.get_data(as_text=True) for n in needles),
           "GET /api/team (linked): every PC, and never the secret or the code")
        for path in ("link", "code", "join", "invite", "drop", "send", "takeback", "giveback", "alone", "unlink", "remove"):
            ok(c.post(f"/api/team/{path}", json={}).status_code == 403, f"POST /api/team/{path} without X-Studio: 403")
        ok(c.post("/api/team/code", json={}, headers=dict(H, Origin="https://evil.example")).status_code == 403,
           "a foreign Origin: 403")
        ok(c.post("/api/team/join", data="x" * 1500, headers=H).status_code == 413, "a body over 1 KB: 413")
        rc = c.post("/api/team/code", json={}, headers=H)
        ok(rc.get_json().get("code") == code and "no-store" in (rc.headers.get("Cache-Control") or ""),
           "POST /api/team/code: the code, Cache-Control: no-store")
        rj = c.post("/api/team/join", json={"code": "YTA-TEAM-1-nope-000000"}, headers=H)
        ok(rj.get_json() == {"error": "linked"} or rj.get_json() == {"error": "bad_code"}, f"a join answer is a code ({rj.get_json()})")
        rs = c.post("/api/team/send", json={"slug": "../x"}, headers=H)
        ok(rs.status_code == 400, "a slug that is no slug: 400")
        rb = c.post("/api/team/takeback", json={"slug": "ok1"}, headers=H)
        ok(set(rb.get_json()) <= {"error", "ok"} and not any(n in rb.get_data(as_text=True) for n in needles),
           f"a take-back answer is a code ({rb.get_json()})")
        rsc = c.get("/api/team/send?slug=ok1").get_json()
        ok(isinstance(rsc.get("why"), list) and "size" in rsc, "GET /api/team/send: the check (why codes + size)")


def t16_docs():
    section("16. docs: What's new, the pc-setup section, KEEP_EN, the skills table")
    L = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    ids = [e["id"] for e in L]
    e = next((x for x in L if x["id"] == "2026-11-16-v5"), {})       # (V5 release: Team mode folded into the one V5 entry)
    ok("2026-11-16-v5" in ids and "2026-11-15-reaper-drawn" in ids
       and ids.index("2026-11-16-v5") < ids.index("2026-11-15-reaper-drawn"), "What's new: Team mode is in the V5 entry, above reaper-drawn")
    ok(all(w in json.dumps(e) for w in ("Team mode (BETA)", "Link another PC", "Join a team")) and bool(e.get("try")),
       "... it names Team mode (BETA), Link another PC and Join a team; a try line")
    sk = open(os.path.join(ROOT, ".claude", "skills", "pc-setup", "SKILL.md"), encoding="utf-8").read()
    ok('## Team mode (BETA): your 2 PCs, one queue' in sk, "the pc-setup skill has the Team mode section")
    for line in ("Never ask for the join code", "python -m studio.team send <slug> --yes", "python -m studio.team takeback <slug>",
                 "python -m studio.team giveback <slug>", "python -m studio.team alone", "One YouTube turn for the team",
                 "python -m studio.team status"):
        ok(line in sk, f"... it says: {line}")
    ok("Team mode (BETA)" in sk.split("---")[1], "... and its description names Team mode")
    bq = open(os.path.join(ROOT, ".claude", "skills", "batch-queue", "SKILL.md"), encoding="utf-8").read()
    ok("offer ONCE, at the start" in bq and "studio.team send <slug> --yes" in bq, "the batch-queue skill: the Team mode offer")
    from app import i18n as I
    ok("Team mode" in I.KEEP_EN, "'Team mode' stays English (KEEP_EN)")
    def pc_row(path):                                      # (the row also names main's Automatic updates since the 11-16 rebase)
        return next((ln for ln in open(path, encoding="utf-8").read().splitlines() if ln.startswith("| pc-setup |")), "")
    core, ag = pc_row(os.path.join(ROOT, "CLAUDE.md")), pc_row(os.path.join(ROOT, "AGENTS.md"))
    ok("; Team mode | .claude/skills/pc-setup/SKILL.md" in core and "Automatic updates:" in core,
       "CLAUDE.md's skills table: pc-setup names Team mode (and still the Automatic updates)")
    ok(ag == core, "... and AGENTS.md's copy of the row")


def t17_turn_fixes(A, B):
    section("17. review fixes - the YouTube turn never fails open, every YouTube download takes it, its own beat, a kept turn")
    from studio import teamturn as TT, ytlock, joblock, fetch as FE, rushes as RU
    # M1: B's git lock held by another live process past the wait while A holds the turn -> B's download never runs beside A's
    hA, _ = TT._take(A, "m1a", "t", lambda m: None, lambda h: (time.time(),), deadline=time.monotonic() + W[0])
    ok(hA is not None, "A holds the turn")
    if hA is not None:
        TT._register(hA)
    sleeper = subprocess.Popen([PY, "-c", "import time; time.sleep(300)"])
    with open(B.p("git.lock"), "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"pid": sleeper.pid, "at": time.time()}))
    ran = {}

    def b_dl():
        with T.context(B):
            try:
                with F.yt_turn("m1b", "footage fetch", say=lambda m: None):
                    ran["at"] = time.time()
            except BaseException as e:                   # noqa: BLE001
                ran["err"] = repr(e)
    t = threading.Thread(target=b_dl)
    t.start()
    time.sleep(max(4 * T.LOCK_WAIT_S, 3.0))
    ok("at" not in ran and "err" not in ran, f"B's git lock busy past the wait: B's download waits - it never runs beside A's ({ran})")
    w = T._jload(B.p("waits", "m1b.json"), {}) or {}
    ok(w.get("reason") == "net", f"... it waits as 'this PC cannot reach the team' ({w.get('reason')})")
    sleeper.kill()
    sleeper.wait()
    time.sleep(2 * T.LOCK_WAIT_S + 4 * T.POLL_S)
    ok("at" not in ran, "the lock free again: B still waits while A holds the turn")
    t_rel = time.time()
    if hA is not None:
        TT._release(hA)
    t.join(3 * W[0])
    ok(ran.get("at", 0) >= t_rel, f"A released -> B's download runs ({ran})")
    # M1: an unexpected error of the team code stops the download (fail closed) - "run alone" lets it go on
    real = TT._take
    TT._take = lambda *a, **k: (_ for _ in ()).throw(TypeError("a bug in the team code"))
    stopped, ran2 = None, []
    try:
        with T.context(B):
            try:
                with F.yt_turn("m1c", "footage fetch", say=lambda m: None):
                    ran2.append(1)
            except SystemExit as e:
                stopped = str(e)
            T.alone(ctx=B)
            with F.yt_turn("m1d", "footage fetch", say=lambda m: None):
                ran2.append(2)
            T.alone(off=True, ctx=B)
    finally:
        TT._take = real
    ok(bool(stopped) and "could not check the team's YouTube turn" in stopped and 1 not in ran2,
       f"a team-code error: the download STOPS with the line that carries it on ({(stopped or '')[:90]})")
    ok(2 in ran2, "... with Run alone on, it goes on")
    # L6 / M1: a node file this PC cannot verify (another version / licence file) still counts - never "no other PC"
    with G.lock(A.home):
        o1 = TT._others(A, G.Repo(A))
    ok(bool(o1) and B.node() in o1, "B (verified) counts as the other PC")
    raw = remote_git(A, "show", f"main:nodes/{B.node()}.json").stdout
    d = json.loads(raw)
    d["v"], d["mac"] = 99, "0" * 32
    _remote_commit(A, {f"nodes/{B.node()}.json": json.dumps(d).encode()})
    T.sync_refs(A)
    with G.lock(A.home):
        o2 = TT._others(A, G.Repo(A))
    ok(B.node() in (o2 or {}), "a node file of another version / not verifiable still counts: the turn is still needed")
    _remote_commit(A, {f"nodes/{B.node()}.json": raw})
    run_in(A, T.sync, A, "inline")
    # M2: every ytlock.downloading() job takes the team's turn (the GTA 6 pack, gameplay links, ...); team=False: none
    patch(ytlock, "DL_DIR", os.path.join(TMP, "ytdl"))
    seen = {}
    with T.context(A):
        with ytlock.downloading("a test download"):
            with TT._HL:
                seen["dl"] = TT._HELD.get(A.home) is not None
        with ytlock.downloading("an X post", team=False):
            with TT._HL:
                seen["x"] = TT._HELD.get(A.home) is not None
    ok(seen.get("dl") and not seen.get("x"), f"ytlock.downloading() holds the team's YouTube turn (team=False: none) ({seen})")
    run_in(A, T.sync, A, "inline")
    ok(G.Repo(A).ref_tip(T.TURN) is None, "... and gives it back after")
    # L7: the fence inside a long download (YtLock.touch, a film's progress hook) and before each search-ahead
    calls = []
    real_check = F.yt_check
    patch(ytlock, "LOCK", os.path.join(TMP, "yt.lock"))
    held0 = list(F.HELD)
    F.yt_check = lambda: calls.append(1)
    try:
        F.HELD.append(object())
        ytlock.YtLock().touch()
        F.HELD[:] = held0
        ytlock.YtLock().touch()
    finally:
        F.HELD[:] = held0
        F.yt_check = real_check
    ok(calls == [1], f"YtLock.touch() checks the team's fence while a turn is held - and costs nothing without one ({calls})")
    fsrc = open(FE.__file__, encoding="utf-8").read().split("def _run(self, lane)")[1][:3000]
    ok("teamflag.yt_check()" in fsrc and fsrc.index("teamflag.yt_check()") < fsrc.index("_yt_search("),
       "fetch's search-ahead lanes check the fence before each search")
    rsrc = open(RU.__file__, encoding="utf-8").read().split("def hook_for(")[1][:1500]
    ok("teamflag.yt_check()" in rsrc, "rushes checks the fence inside a film's download (its progress hook)")
    # L1-10: a heartbeat that landed although this PC timed out on it is adopted (never a wait for its own lease to die)
    hX, _ = TT._take(A, "adopt", "t", lambda m: None, None, deadline=time.monotonic() + W[0])
    if hX is not None:
        old_sha, old_n = hX.sha, hX.n
        ok(hX.push() == G.OK, "a heartbeat lands")
        hX.sha, hX.n = old_sha, old_n                    # ... but this PC never heard back (its push timed out here)
        time.sleep(1.1)                                  # (its next beat is a later one: within the same second the commit would
        #                                                  be byte for byte the one that landed - "up to date", never a real beat)
        ok(hX.push() == G.LOST and hX.lost, "the next beat is refused (the tip moved on): lost")
        held0 = list(F.HELD)
        F.HELD.append(hX)
        t0 = time.time()
        try:
            TT.yt_check(ctx=A)
        finally:
            F.HELD[:] = held0
        ok(not hX.lost and time.time() - t0 < T.LEASE_DEAD_S and hX.sha == G.Repo(A).ref_tip(T.TURN),
           f"its own landed beat is adopted at once ({time.time() - t0:.1f} s)")
        TT._release(hX)
    else:
        ok(False, "A held the turn for the adopt check")
    # fairness only for a PC that waits: nobody waits -> the PC that just released takes it again at once
    h1, _ = TT._take(A, "fw1", "t", lambda m: None, None, deadline=time.monotonic() + W[0])
    _rel(TT, h1)
    t0 = time.monotonic()
    h2, _ = TT._take(A, "fw2", "t", lambda m: None, None, deadline=time.monotonic() + W[0])
    ok(h2 is not None and time.monotonic() - t0 < T.FAIR_S, f"nobody waits: taken again at once, no FAIR_S ({time.monotonic() - t0:.1f} s)")
    _rel(TT, h2)
    # L12: a fetch whose video is still in its footage step keeps the turn for its redo; the other PC waits; the loop ends it
    mkvid(A, "keep1")
    jk = job(A, "keep1")
    jk.update(status="running", stage="fetch")
    json.dump(jk, open(os.path.join(A.proj, "keep1", "job.json"), "w"))
    with TT.yt_turn("keep1", "footage fetch", say=lambda m: None, ctx=A, keep="sourcing") as hk:
        got_k = hk is not None
    T.sync_refs(A)
    ok(got_k and G.Repo(A).ref_tip(T.TURN) is not None and (T._jload(A.p("turn.json"), {}) or {}).get("kept"),
       "the fetch ended but its video is still in its footage step: the turn stays this PC's (kept)")
    hb, how = TT._take(B, "kb", "t", lambda m: None, None, deadline=time.monotonic() + 3 * T.POLL_S + 1)
    ok(hb is None and how == "timeout", "... the other PC waits meanwhile")
    t0 = time.monotonic()
    hr, _ = TT._take(A, "keep1", "t", lambda m: None, None, deadline=time.monotonic() + W[0])
    ok(hr is not None and time.monotonic() - t0 < T.FAIR_S, "... and the redo of this PC re-takes it at once")
    hr.keep = "sourcing"
    patch(joblock, "GRACE_JOB", 0.5)
    _rel(TT, hr)
    joblock.GRACE_JOB = SAVED[(joblock, "GRACE_JOB")]
    ok((T._jload(A.p("turn.json"), {}) or {}).get("kept"), "kept again after the redo (its video still in the footage step)")
    time.sleep(0.8)
    run_in(A, T.sync, A, "inline")
    T.sync_refs(A)
    ok(G.Repo(A).ref_tip(T.TURN) is None and not (T._jload(A.p("turn.json"), {}) or {}).get("kept"),
       "the grace over: this PC's loop releases the kept turn (the other PC never waits LEASE_DEAD_S for it)")
    # L3-21: the line that stops a download names the command that carries it on
    hh = TT.Holder(A, "keep1", "footage fetch", "t", print, None)
    ok("app.status check keep1" in TT._carry(hh), f"the stop line names app.status check ({TT._carry(hh)})")


def t18_send_fixes(A, B):
    section("18. review fixes - one send at a time, a new epoch every time, a stale or deleted copy, results that come back")
    from studio import teamsend as TS
    from app import status as S
    # L3: two sends of one video at once -> exactly one goes
    mkvid(A, "dup1")
    res, bar = [], threading.Barrier(2)

    def snd():
        bar.wait()
        try:
            res.append(TS.send("dup1", ctx=A, wait=True))
        except SystemExit as e:
            res.append({"error": "exit", "msg": str(e)[:80]})
    ts = [threading.Thread(target=snd) for _ in range(2)]
    for t in ts:
        t.start()
    for t in ts:
        t.join(3 * W[0])
    ok(sum(1 for r in res if r.get("state") == "sending") == 1 and job(A, "dup1")["team"]["state"] == "sent",
       f"two sends of one video at once: exactly one goes ({res})")
    # L3: a send whose video changed while it was being sent undoes itself (no ticket left for the other PC)
    mkvid(A, "chg1")
    real_man = TS.manifest

    def man(ctx, slug, j, style):
        out = real_man(ctx, slug, j, style)
        jj = job(A, "chg1")
        if slug == "chg1" and (jj.get("team") or {}).get("state") == "sending":
            jj["team"]["token"] = "settled-by-the-loop"
            json.dump(jj, open(os.path.join(A.proj, "chg1", "job.json"), "w"))
        return out
    TS.manifest = man
    try:
        TS.send("chg1", ctx=A, wait=True)
    finally:
        TS.manifest = real_man
    key = job(A, "chg1")["team"]["job"]
    tk = G.unseal(A.open_keys(), "ticket", remote_git(A, "show", f"main:jobs/{A.node()}/{key}.json").stdout) or {}
    ok(tk.get("state") == "back", f"a send whose video changed meanwhile: its ticket says back ({tk.get('state')})")
    ok(remote_git(A, "rev-parse", "--verify", "-q", f"team-send/{A.node()}-{key}-e{tk.get('epoch')}").returncode != 0,
       "... and its payload is gone")
    jj = job(A, "chg1")
    jj.pop("team", None)
    jj["status"] = "waiting"
    json.dump(jj, open(os.path.join(A.proj, "chg1", "job.json"), "w"))
    # M3: a re-send after the old ticket and claims were cleaned up never reuses an epoch
    mkvid(A, "ep1")
    TS.send("ep1", ctx=A, wait=True)
    run_in(B, T.sync, B, "inline")
    ok(job(B, "ep1").get("status") == "waiting", "B got ep1 (epoch 1)")
    TS.takeback(A, "ep1")
    run_in(B, T.sync, B, "inline")
    ok(job(B, "ep1").get("status") == "returned", "... A took it back: B's copy returned")
    key = job(A, "ep1")["team"]["job"]
    _remote_commit(A, {f"jobs/{A.node()}/{key}.json": None})          # a week later: its settled ticket and claims are gone
    remote_git(A, "update-ref", "-d", f"refs/heads/team-claim/{A.node()}-{key}-e1")
    run_in(A, T.sync, A, "inline")
    run_in(B, T.sync, B, "inline")
    TS.send("ep1", ctx=A, wait=True)
    ok(job(A, "ep1")["team"].get("epoch") == 2, f"a re-send after the cleanup: epoch 2, never 1 again ({job(A, 'ep1')['team'].get('epoch')})")
    run_in(B, T.sync, B, "inline")
    jb = job(B, "ep1")
    ok(jb.get("status") == "waiting" and jb["team"].get("epoch") == 2,
       f"... and B receives it - never its old copy ({jb.get('status')}, e{jb.get('team', {}).get('epoch')})")
    run_in(A, T.sync, A, "inline")
    ok(job(A, "ep1")["team"]["state"] == "got", f"... A sees it got ({job(A, 'ep1')['team']['state']})")
    # M4: a copy B received and never started, while B slept A took it back and sent it again -> B gets the new one
    mkvid(A, "st1")
    TS.send("st1", ctx=A, wait=True)
    run_in(B, T.sync, B, "inline")
    ok(job(B, "st1").get("status") == "waiting", "B got st1 (epoch 1)")
    BLOCK.add(B.home)
    TS.takeback(A, "st1")
    TS.send("st1", ctx=A, wait=True)
    BLOCK.discard(B.home)
    run_in(B, T.sync, B, "inline")
    run_in(B, T.sync, B, "inline")
    jb = job(B, "st1")
    ok(jb.get("status") == "waiting" and jb["team"].get("epoch") == 2,
       f"B's stale copy is returned and the new send received - never 'a video with the same name' ({jb.get('status')}, "
       f"e{jb.get('team', {}).get('epoch')})")
    ok(bool(glob.glob(os.path.join(B.proj, ".team-old-st1-e1*"))), "... its old copy moved aside")
    run_in(A, T.sync, A, "inline")
    ok(job(A, "st1")["team"]["state"] == "got", f"A: got ({job(A, 'st1')['team']['state']})")
    # L11: a started copy whose project was deleted on B goes back (never a video locked on A)
    mkvid(A, "del1")
    TS.send("del1", ctx=A, wait=True)
    run_in(B, T.sync, B, "inline")
    S_main(B, ["start", "del1"])
    ok(job(B, "del1").get("team", {}).get("claimed"), "B started del1 (claimed)")
    G.rmtree(os.path.join(B.proj, "del1"))
    run_in(B, T.sync, B, "inline")
    run_in(A, T.sync, A, "inline")
    ja = job(A, "del1")
    ok(ja.get("status") == "waiting" and ja["team"].get("state") == "given_back" and ja["team"].get("why") == "deleted",
       f"a started copy deleted on B goes back: A waiting again ({ja.get('status')}, {ja['team'].get('state')}, {ja['team'].get('why')})")
    # L2: stopped, then carried on -> A shows it running again; L4: a late "got" never turns "making it" back
    mkvid(A, "res1")
    TS.send("res1", ctx=A, wait=True)
    run_in(B, T.sync, B, "inline")
    S_main(B, ["start", "res1"])
    S_main(B, ["error", "res1", "the render stopped"])
    run_in(A, T.sync, A, "inline")
    ok(job(A, "res1")["team"]["state"] == "error", "B stopped: A shows the error")
    S_main(B, ["start", "res1"])
    run_in(A, T.sync, A, "inline")
    ok(job(A, "res1")["team"]["state"] == "running", f"B carries on: A shows it running again ({job(A, 'res1')['team']['state']})")
    b = job(A, "res1")["team"]
    with T.context(B):
        TS._write_result(B, A.node(), b["job"], b["epoch"], "got")
    run_in(A, T.sync, A, "inline")
    ok(job(A, "res1")["team"]["state"] == "running", "a late 'got' after 'running': A still shows it running")
    # M5: done with an ABSOLUTE video path (app.status takes it): the result comes back, the drop copy works
    os.makedirs(os.path.join(B.proj, "res1", "out"), exist_ok=True)
    vp = os.path.join(B.proj, "res1", "out", "res1_sd.mp4")
    open(vp, "wb").write(b"\0" * 2000)
    out, _ = S_main(B, ["done", "res1", vp])
    ok("[team] sent back" in out, f"done with an absolute path: sent back ({out.strip()[-100:]})")
    run_in(B, T.sync, B, "inline")
    run_in(A, T.sync, A, "inline")
    jt = job(A, "res1")["team"]
    ok(jt.get("state") == "done_there" and jt.get("video_there") == "projects/res1/out/res1_sd.mp4",
       f"A: ready there, the path under projects/ - never B's own folder ({jt.get('video_there')})")
    ok(os.path.isfile(os.path.join(TMP, "drop", "YTA Team", "res1", "res1_sd.mp4")), "... B's drop copy worked from it")
    ok(TS._video_paths(B, "D:/elsewhere/x_sd.mp4")[1] == "x_sd.mp4", "a video outside the projects folder: only its file name goes")
    # a result the gate refuses says so (never "PC 1 gets it")
    real_wr, real_cm = TS._write_result, TS._claim_mine
    TS._write_result, TS._claim_mine = (lambda *a, **k: "refused"), (lambda *a: True)
    try:
        fake = {"status": "done", "team": {"role": "worker", "claimed": True, "home": A.node(), "job": "zz", "epoch": 1,
                                           "home_label": "PC 1"}}
        out, _ = capture(TS.result_done, B, "no-such", fake, "no-such/out/x.mp4")
    finally:
        TS._write_result, TS._claim_mine = real_wr, real_cm
    ok("could NOT go back" in out, f"a result the gate refuses: the console says so ({out.strip()[:90]})")
    # L3-17: a drop copy that fails is reported to the home PC (its card says where the video is instead)
    mkvid(A, "dr1")
    TS.send("dr1", ctx=A, wait=True)
    run_in(B, T.sync, B, "inline")
    S_main(B, ["start", "dr1"])
    os.makedirs(os.path.join(B.proj, "dr1", "out"), exist_ok=True)
    open(os.path.join(B.proj, "dr1", "out", "dr1.mp4"), "wb").write(b"\0" * 500)
    S_main(B, ["done", "dr1", "dr1/out/dr1.mp4"])
    real_cp = TS._copy_file
    import errno as _errno
    TS._copy_file = lambda s, d: (_ for _ in ()).throw(OSError(_errno.ENOSPC, "No space left on device"))
    try:
        run_in(B, T.sync, B, "inline")
    finally:
        TS._copy_file = real_cp
    run_in(A, T.sync, A, "inline")
    jt = job(A, "dr1")["team"]
    ok(jt.get("state") == "done_there" and jt.get("drop_error") == "full" and not jt.get("drop_there"),
       f"a drop copy that failed: A hears why (full) and where the video is ({jt.get('drop_error')}, {jt.get('video_there')})")
    # L10: the ask box knows what the gate refuses (never a send that fails after the yes); an optional text stays here
    mkvid(A, "sec1")
    json.dump({"shots": [{"id": 1, "start": 0, "end": 3, "kind": "video", "queries": ["member@example.com"]}]},
              open(os.path.join(A.proj, "sec1", "plan.json"), "w"))
    c = TS.send_check("sec1", ctx=A)
    ok("text_secret" in c["why"] and c.get("secret_file") == "plan.json", f"a plan holding the member's email: text_secret ({c['why']})")
    mkvid(A, "sec2")
    open(os.path.join(A.proj, "sec2", "DESCRIPTION.txt"), "w").write("Business: member@example.com")
    c = TS.send_check("sec2", ctx=A)
    ok(c["ok"] and "DESCRIPTION.txt" in c.get("left_out", []), f"a description holding it: it stays here, the send goes ({c['why']}, {c.get('left_out')})")
    # L3-7: one file over the file cap is file_big (its name), not "too big"
    mkvid(A, "fb1")
    patch(G, "FILE_MAX_SEND", 30000)
    c = TS.send_check("fb1", ctx=A)
    G.FILE_MAX_SEND = SAVED[(G, "FILE_MAX_SEND")]
    ok("file_big" in c["why"] and "big" not in c["why"] and c.get("big_file") == "voice.mp3",
       f"one file over the file cap: file_big, its name ({c['why']}, {c.get('big_file')})")
    # a script-only video's ask box knows there is no voice-over yet
    mkvid(A, "so1", audio=False, words=False, plan=False, voice="en-US-AriaNeural")
    open(os.path.join(A.proj, "so1", "script.txt"), "w").write("a script")
    ok(TS.send_check("so1", ctx=A).get("audio") is False, "a script-only video: audio false (the ask box says 'the script')")
    # L3-4: the card counts only the received videos that still wait (not one that runs or is done)
    for s_ in ("gw1", "gw2"):
        mkvid(A, s_)
        TS.send(s_, ctx=A, wait=True)
    run_in(B, T.sync, B, "inline")
    S_main(B, ["start", "gw2"])
    st = T.state(B)
    want_n = len([x for x in st["got"] if x["status"] == "waiting" and not x["claimed"]])
    ok(st["got_waiting"] == want_n and not any(x["slug"] == "gw2" and x["status"] == "waiting" for x in st["got"]),
       f"the card's 'waits here' counts only waiting copies ({st['got_waiting']})")
    # L1-6: a title / progress line the gate refuses never makes a PC look offline (the beat goes without it)
    mkvid(B, "bt1")
    jb = job(B, "bt1")
    jb.update(status="running", title="a title with ghp_" + "A" * 36)
    json.dump(jb, open(os.path.join(B.proj, "bt1", "job.json"), "w"))
    os.utime(os.path.join(B.proj, "bt1", "job.json"))
    oc = run_in(B, T.push_beat, B, True)
    bt = G.loads(remote_git(B, "show", f"team-beat/{B.node()}:beat.json").stdout) or {}
    ok(oc == G.OK and "ghp_" not in json.dumps(bt), f"a beat the gate refuses goes again without titles / lines ({oc})")
    jb["status"] = "waiting"
    json.dump(jb, open(os.path.join(B.proj, "bt1", "job.json"), "w"))
    run_in(B, T.push_beat, B, True)
    # L3-2: "is my video stuck?" while the PC cannot reach the team: no "not stuck - it goes on by itself"
    mkvid(B, "vw1")
    T._jsave(B.p("waits", "vw1.json"), {"pid": os.getpid(), "since": time.time(), "holder": "your team", "slug": "vw1",
                                       "title": "x", "reason": "net", "oc": G.AUTH})
    old = S.PROJ
    S.PROJ = B.proj
    try:
        with T.context(B):
            chk = S.check("vw1")
    finally:
        S.PROJ = old
        T._rm(B.p("waits", "vw1.json"))
    ok("connect me to GitHub" in chk[-1] and "not stuck" not in chk[-1], f"check: waiting for the team, with the fix ({chk[-1][:100]})")
    # L2-9: the member's style is installed BEFORE the project appears (a receive cut off in between never leaves it without it)
    sd9 = os.path.join(A.root, "user_styles", "style9")
    os.makedirs(sd9, exist_ok=True)
    open(os.path.join(sd9, "theme.py"), "w").write("STYLE = {'name': 'Nine'}\n")
    json.dump({"id": "style9", "name": "Nine", "status": "ready"}, open(os.path.join(sd9, "request.json"), "w"))
    mkvid(A, "sty9", style="style9")
    TS.send("sty9", ctx=A, wait=True)
    real_ri = TS._rename_in
    cut = {"n": 0}

    def ri(src, dst):
        if os.path.basename(dst) == "sty9" and not cut["n"]:
            cut["n"] = 1
            raise OSError("the PC went to sleep right here")
        return real_ri(src, dst)
    TS._rename_in = ri
    try:
        run_in(B, T.sync, B, "inline")
    finally:
        TS._rename_in = real_ri
    b9 = os.path.join(B.root, "user_styles", "style9")
    ok(cut["n"] == 1 and os.path.isfile(os.path.join(b9, "theme.py")) and not os.path.exists(os.path.join(B.proj, "sty9")),
       "a receive cut off before its project appeared: the style is installed already")
    run_in(B, T.sync, B, "inline")
    ok(job(B, "sty9").get("status") == "waiting" and os.path.isfile(os.path.join(b9, "theme.py")),
       "... the next sync brings the project - its style is there")


def t19_trust(A, B, Q, V, code):
    section("19. review fixes - a code from someone else joins nothing, only the member's own licence seals team files")
    from studio import teamsend as TS, bugreport as BR, addons as AD
    # Q = another member with a team of his own; V = a new PC of A's member that pastes Q's code
    r = run_in(Q, T.link, ctx=Q)
    ok(r.get("ok"), f"Q (another member) links a team of his own ({r})")
    qcode = T.code(Q)
    n_patch = len([c for c in GH_CALLS if c[:3] == ["api", "-X", "PATCH"]])
    run_in(Q, T.invite, "vic", ctx=Q)
    r = run_in(V, T.join, qcode, ctx=V, check=True)
    ok(r.get("owner") == "quinn" and r.get("login") == "vic" and r.get("mine") is False,
       f"the join's check names whose GitHub account the team is in, and that it is not this PC's ({r})")
    ok(len([c for c in GH_CALLS if c[:3] == ["api", "-X", "PATCH"]]) == n_patch and not T.linked(V),
       "... and accepts no invitation, writes nothing")
    r = run_in(V, T.join, qcode, ctx=V)
    ok(r.get("error") == "other_licence" and not T.linked(V), f"V joins Q's team: refused - no PC there proves V's licence ({r})")
    ls = remote_git(Q, "ls-tree", "-r", "--name-only", "main").stdout.decode().split()
    v_node = T.node_id(V, secret=T._parse_code(qcode)[2])
    ok(f"nodes/{v_node}.json" not in ls and len([x for x in ls if x.startswith("nodes/")]) == 1, "... and nothing of V reached Q's repo")
    run_in(Q, T.unlink, Q)
    r = run_in(V, T.join, qcode, ctx=V)
    ok(r.get("error") == "no_team" and not T.linked(V), f"a team whose PCs all left (a hand-made repo): no_team ({r})")
    # a ticket sealed with the join code's secret alone (an invited stranger has it, never the member's licence): never received
    tk = {"v": 1, "job": "forge2", "slug": "forge2", "title": "x", "home": A.node(), "to": B.node(), "epoch": 1, "state": "sent",
          "payload": f"team-send/{A.node()}-forge2-e1", "files": [], "size": 0, "plan": False, "graphics": "none", "style": None,
          "sent": "x"}
    _remote_commit(A, {f"jobs/{A.node()}/forge2.json": G.dumps(G.seal(A.secret(), "ticket", tk))})
    run_in(B, T.sync, B, "inline")
    ok(not os.path.exists(os.path.join(B.proj, "forge2")), "a ticket sealed with the team secret alone is never received")
    _remote_commit(A, {f"jobs/{A.node()}/forge2.json": None})
    # a received request's id / options: plain values only (the page puts the id into markup)
    j = mkvid(A, "idv1")
    j["id"] = "x'\"><b>"
    j["options"].update(style="<b>s</b>", rules={"a": {"b": {"c": 1}}})
    json.dump(j, open(os.path.join(A.proj, "idv1", "job.json"), "w"))
    TS.send("idv1", ctx=A, wait=True)
    run_in(B, T.sync, B, "inline")
    jb = job(B, "idv1")
    ok(jb and T.KEY_RE.match(str(jb.get("id"))) and "style" not in jb.get("options", {}) and "rules" not in jb.get("options", {}),
       f"a received id / option that is no plain value is never kept ({jb.get('id')}, {sorted(jb.get('options', {}))})")
    # L1-8: a renewed licence on B: its node file is sealed again; A trusts it once it has the same licence (the old one stays
    # readable), never a PC on another licence file meanwhile
    newc = "LICCODE-renewed." + "z" * 40
    B._lic_code = newc
    run_in(B, T.sync, B, "inline")
    run_in(A, T.sync, A, "inline")
    st = T.state(A)
    mkvid(A, "rn1")
    c = TS.send_check("rn1", ctx=A)
    ok(any(h.get("why") == "licence_differs" for h in st.get("hints") or []) and "licence_differs" in c["why"],
       f"B renewed, A not yet: A names it (another licence file) and sends nothing ({c['why']})")
    A._lic_code = newc
    run_in(A, T.sync, A, "inline")
    run_in(B, T.sync, B, "inline")
    run_in(A, T.sync, A, "inline")
    c = TS.send_check("rn1", ctx=A)
    ok(c["ok"], f"both on the renewed licence: A trusts B again ({c['why']})")
    ok(job(A, "res1").get("team", {}).get("state") == "done_there", "... results sealed before the renewal still read")
    # L1-9: a bug report hides a join code; the add-on scan blocks one
    s = BR.scrub("my code says bad_code: " + code)
    ok(code not in s and "join code hidden" in s, "a bug report hides a join code")
    import zipfile
    zp = os.path.join(TMP, "guide_jc.zip")
    for body, want in ((("Paste this on the other PC: " + code + "\n").encode(), True), (b"Nothing secret here.\n", False)):
        with zipfile.ZipFile(zp, "w") as z:
            z.writestr("manifest.json", json.dumps({"kind": "guide", "id": "test_guide", "name": "T", "files": {"guide.md": AD._sha(body)}}))
            z.writestr("guide.md", body)
        hit = any("guide.md" in b and "key" in b for b in AD.scan(zp)["block"])
        ok(hit == want, "the add-on scan blocks a guide holding a join code" if want else "... a guide without one passes")
    # L1-7: run alone from the console is a dry run without --yes
    with T.context(B):
        out, _ = capture(T.main, ["alone"])
    ok("DRY RUN" in out and not T.alone_on(B), "alone without --yes: a dry run, nothing changes")
    with T.context(B):
        capture(T.main, ["alone", "--yes"])
        on = T.alone_on(B)
        capture(T.main, ["alone", "--off"])
    ok(on and not T.alone_on(B), "... --yes (after the member's yes) runs alone; --off ends it")
    # L3-1: a join code that came back wrapped (a note, an email) still parses
    wrapped = code[:30] + "\r\n  " + code[30:70] + " \n" + code[70:]
    ok(T._parse_code(wrapped) is not None, "a join code with spaces / line breaks inside still parses")
    # L2-1: a compare-and-swap another push won ON THE SERVER is LOST (re-read), a hook's refusal stays NET
    for line, want in (("[remote rejected] (cannot lock ref 'refs/heads/x': is at 1234 but expected 5678)", G.LOST),
                       ("[remote rejected] (reference already exists)", G.LOST),
                       ("[remote rejected] (incorrect old value provided)", G.LOST),
                       ("[remote rejected] (pre-receive hook declined)", G.NET),
                       ("[rejected] (stale info)", G.LOST)):
        oc, _ = G.classify_push(G.R(1, f"!\trefs/heads/x:refs/heads/x\t{line}\n".encode(), "error: failed to push some refs"))
        ok(oc == want, f"a push answered {line[:48]!r}: {want} ({oc})")
    # L2-5: an empty lock file younger than YOUNG_LOCK_S is held; one that stays empty is a dead holder's; a long hold stays fresh
    hl = os.path.join(TMP, "locktest")
    os.makedirs(hl, exist_ok=True)
    open(os.path.join(hl, "git.lock"), "w").close()
    try:
        with G.lock(hl, wait=0.5):
            got = True
    except G.Busy:
        got = False
    ok(not got, "an empty lock file just created (its pid not written yet): held - never two holders")
    t_old = time.time() - 60
    os.utime(os.path.join(hl, "git.lock"), (t_old, t_old))
    try:
        with G.lock(hl, wait=0.5):
            got = True
    except G.Busy:
        got = False
    ok(got, "... one that stays empty is a dead holder's: taken")
    with G.lock(hl, wait=1, name="duty.lock"):
        p_ = os.path.join(hl, "duty.lock")
        os.utime(p_, (time.time() - 5000, time.time() - 5000))
        time.sleep(4 * G.FRESH_EVERY_S)
        fresh = time.time() - os.path.getmtime(p_) < 60
    ok(fresh, "a long hold keeps its lock file fresh (never broken as stale while its holder lives)")
    # L2-8: the team folder is keyed by the studio folder's REAL path
    tgt = os.path.join(TMP, "r8target")
    os.makedirs(tgt, exist_ok=True)
    if os.name == "nt":
        jn = os.path.join(TMP, "r8junction")
        rj = subprocess.run(["cmd", "/c", "mklink", "/J", jn, tgt], capture_output=True)
        if rj.returncode == 0:
            ok(F.root8(jn) == F.root8(tgt), "a junction to the studio folder: the same team folder")
            os.rmdir(jn)
        ok(F.root8(tgt.upper()) == F.root8(tgt), "another spelling of the studio folder: the same team folder")
    # L3-3: the 2 PCs compare the code ON DISK (studio/ + app/ trees), never the commit a running studio started with
    v1 = T._code_here(T.Ctx(root=ROOT, home=os.path.join(TMP, "codehome")))
    ok(isinstance(v1, str) and re.fullmatch(r"[0-9a-f]{12}", v1 or "") is not None, f"the code on disk: the studio/ + app/ trees ({v1})")


def t20_remove(A2, G1, G2):
    section("20. review fixes - a PC gone for good is removed after a day without a sign of life; its place frees up")
    r = run_in(A2, T.link, ctx=A2)
    ok(r.get("ok"), f"A2 links a team ({r})")
    code2 = T.code(A2)
    ACL[A2.repo_name()] |= {"gee1", "gee2"}
    ok(run_in(G1, T.join, code2, ctx=G1).get("ok"), "G1 joins it")
    run_in(G1, T.sync, G1, "inline")
    run_in(A2, T.sync, A2, "inline")
    ok(run_in(G2, T.join, code2, ctx=G2).get("error") == "full", "G2 (a 3rd PC of the licence): full")
    ok(T.remove_node("PC 2", ctx=A2).get("error") == "alive", "G1 shows signs of life: it is not removed")
    patch(T, "FORCE_BACK_S", T.ONLINE_S + 1.0)                 # (gone = offline AND silent this long)
    try:
        BLOCK.add(G1.home)
        time.sleep(T.FORCE_BACK_S + 0.5)
        run_in(A2, T.sync, A2, "inline")
        pg = next((p for p in T.state(A2)["pcs"] if not p["me"]), {})
        ok(pg.get("gone"), "after FORCE_BACK_S without a sign of life the card offers Remove")
        with T.context(A2):
            out, _ = capture(T.main, ["remove", "PC 2"])
        ok("DRY RUN" in out and T.active_nodes(A2).get(G1.node()), "remove without --yes: a dry run")
        r = T.remove_node("PC 2", ctx=A2)
        ok(r.get("ok") and T.active_nodes(A2, every=True).get(G1.node(), {}).get("state") == "left", f"A2 removes G1 ({r})")
        r = run_in(G2, T.join, code2, ctx=G2)
        ok(r.get("ok") and r.get("label") == "PC 2", f"G2 joins in G1's place ({r})")
        BLOCK.discard(G1.home)
        run_in(G1, T.sync, G1, "inline")
        ok(T.state(G1).get("removed"), "G1 back online: its card says it was removed from the team")
    finally:
        BLOCK.discard(G1.home)
        T.FORCE_BACK_S = SAVED[(T, "FORCE_BACK_S")]
    # L1-8: the loop checks the licence again (a console serve runs for days) and stops when it ended
    real_ln = A2.licence_now
    A2.licence_now = lambda: (_ for _ in ()).throw(Exception("the licence expired on 2026-11-01"))
    patch(T, "LICENCE_CHECK_S", 0.0)
    try:
        lt = threading.Thread(target=T._loop, args=(A2, threading.Event()), daemon=True)
        lt.start()
        lt.join(20)
        ok(not lt.is_alive(), "the Team mode loop stops when this PC's licence check fails")
    finally:
        A2.licence_now = real_ln
        T.LICENCE_CHECK_S = SAVED[(T, "LICENCE_CHECK_S")]


def t21_page():
    section("21. review fixes - the page: copy without a visible box, the join asks first, sent videos show where they are")
    src = open(os.path.join(ROOT, "app", "static", "index.html"), encoding="utf-8").read()
    ct = open(os.path.join(ROOT, "app", "static", "copytext.js"), encoding="utf-8").read()
    ok("copyText(i.value,{nobox:true})" in src and "if(o.nobox)return \"none\";" in ct,
       "the join code's Copy: copytext's clipboard + execCommand steps, never its visible box")
    ok('tmPost("join",{code:v,check:true})' in src, "the join asks whose GitHub account the team is in before it joins")
    ok("function tmPct(j)" in src and "tmSentRow" in src and "tmStateOf(x,pc)" in src, "sent videos: their real progress + where they are")
    ok("idx.tm.ask_running" in src and "idx.tm.ask_left" in src, "the ask box: a running video, a file that stays here")
    en = json.load(open(os.path.join(ROOT, "app", "static", "i18n", "en.json"), encoding="utf-8"))
    ok("since" not in en["idx.tm.st_offline"] and "studio is not running" in en["idx.team.no_studio"]
       and "{why}" not in en["idx.team.err_gh"], "the wording: last sign of life, its studio not running, no raw GitHub text")
    ok("ONE PC only" in en["idx.team.intro"] and "note or an email to yourself" in en["idx.team.code_help"],
       "Link on ONE PC only; how the code reaches the other PC")


def t22_rebase_fixes(A, B, U):
    section("22. the 11-16 rebase: the 48-hour update rule and Team mode never fight; a video made there after an unlink")
    from studio import teamsend as TS
    from app import status as S
    import ast
    import yta_license as YL
    # a STOPPED worker takes nothing in (the ticket waits in the team's repo), and its beat tells the home PC why
    run_in(A, T.sync, A, "inline")
    run_in(B, T.sync, B, "inline")
    mkvid(A, "upd1")
    mkvid(A, "upd2")
    ok(TS.send("upd1", ctx=A, wait=True).get("state") == "sending", "A sends upd1 while B is not stopped")
    B.upd = True
    try:
        ok(T.beat_doc(B, 0).get("upd") == "stopped" and "upd" not in T.beat_doc(A, 0), "a stopped PC's beat says so (only then)")
        run_in(B, T.sync, B, "inline")
        ok(not os.path.exists(os.path.join(B.proj, "upd1")), "a PC the update rule stops takes no video in (upd1 stays in the repo)")
        run_in(A, T.sync, A, "inline")
        ja = job(A, "upd1")
        ok(ja.get("status") == "sent" and ja["team"].get("state") == "sent", f"A: upd1 waits for PC 2 to pick it up ({ja['team'].get('state')})")
        st = run_in(A, T.state, A)
        ok({"label": "PC 2", "why": "upd_stopped"} in (st.get("hints") or []), f"A's card: a hint names the stopped PC ({st.get('hints')})")
        c2 = TS.send_check("upd2", ctx=A)
        ok("upd_other" in c2["why"] and not c2["ok"], f"A's send check: upd_other ({c2['why']})")
        r2 = TS.send("upd2", ctx=A, wait=True)
        ok(r2.get("error") == "refused" and "upd_other" in r2.get("why", []) and job(A, "upd2").get("status") == "waiting",
           "A cannot send to the stopped PC (upd2 stays waiting here)")
        run_in(B, T.sync, B, "inline")                        # (a fresh beat: "online" is ONLINE_S - seconds here - after it)
        run_in(A, T.sync, A, "inline")
        ll = "\n".join(run_in(A, T.list_lines, []))
        ok("PC 2 is stopped by the 48-hour update rule" in ll and "online and free" not in ll,
           "A's app.status list: PC 2 is stopped - never 'online and free, offer to send'")
    finally:
        B.upd = None
    run_in(B, T.sync, B, "inline")
    jb = job(B, "upd1")
    ok(jb.get("status") == "waiting" and (jb.get("team") or {}).get("role") == "worker",
       "updated again: B takes upd1 in by itself at its next sync")
    # a STOPPED home PC sends nothing
    run_in(A, T.sync, A, "inline")
    A.upd = True
    try:
        c3 = TS.send_check("upd2", ctx=A)
        r3 = TS.send("upd2", ctx=A, wait=True)
        ok("upd_here" in c3["why"] and r3.get("error") == "refused" and job(A, "upd2").get("status") == "waiting",
           f"a PC the update rule stops sends nothing ({c3['why']})")
    finally:
        A.upd = None
    # a STOPPED copy never claims nor starts a received video: app.status start's update check first (exit 5), then the team's
    key, ep = jb["team"]["job"], int(jb["team"]["epoch"])
    cref = f"team-claim/{A.node()}-{key}-e{ep}"
    real_stop = getattr(YL, "update_stop", None)
    YL.update_stop = lambda *a, **k: "the test's stop"
    try:
        out, code = S_main(B, ["start", "upd1"])
    finally:
        YL.update_stop = real_stop
    ok(code == 5, f"app.status start on a stopped copy: exit 5 (the update rule) ({code!r})")
    B.upd = True                                              # (the rule's own decision, a pass that hides it from app.status)
    try:
        out2, code2 = S_main(B, ["start", "upd1"])
    finally:
        B.upd = None
    ok("[team]" in out2 and "48-hour update rule" in out2, f"... and the team's own check refuses the claim ({out2.strip()[-120:]})")
    jb = job(B, "upd1")
    ok(jb.get("status") == "waiting" and not jb["team"].get("claimed")
       and remote_git(A, "rev-parse", "--verify", "-q", cref).returncode != 0, "no claim was made, upd1 is still waiting on B")
    ok(TS.giveback(B, "upd1").get("ok"), "(upd1 given back: the later sections see what they expect)")
    run_in(A, T.sync, A, "inline")
    # the studio's endpoints: sending / setting up a team is new work (423 while stopped); a video back, the settings, leaving: open
    tree = ast.parse(open(os.path.join(ROOT, "app", "server.py"), encoding="utf-8").read())
    sets = {t.id: ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) for t in n.targets
            if isinstance(t, ast.Name) and t.id in ("WORK", "OPEN")}
    api = open(os.path.join(ROOT, "app", "team_api.py"), encoding="utf-8").read()
    posts = {"team." + m for m in re.findall(r'@bp\.post\("/api/team/\w+"\)\s*\ndef (\w+)\(', api)}
    work = {"team.team_send", "team.team_link", "team.team_join", "team.team_invite"}
    ok(len(posts) == 11 and work <= sets.get("WORK", set()) and posts - work <= sets.get("OPEN", set()),
       f"the update rule's lists: send / link / join / invite are WORK, the other {len(posts - work)} team POSTs OPEN")
    src = open(os.path.join(ROOT, "app", "static", "index.html"), encoding="utf-8").read()
    ok('TM_SHOWN=["upd_here","upd_other"' in src and 'r.update&&r.update.state==="stopped"' in src
       and all("48-hour update rule" in TS.CLI_WHY.get(w, "") for w in ("upd_here", "upd_other")),
       "the page: the Send box says why (this PC / the other PC needs its update); a 423 shows the rule's own words; the console too")
    # a video made on the other PC, then this PC left the team: "done" here with no file - it says where the file is
    mkvid(U, "mth")
    mkvid(U, "mtx")
    drop = os.path.join(TMP, "dropU")
    os.makedirs(drop, exist_ok=True)
    T._local_set(U, drop=drop)                                # (U's drop folder: unlink reads it before local.json goes)
    for s, dt in (("mth", "YTA Team/mth/mth_sd.mp4"), ("mtx", "../../elsewhere/x.mp4")):
        ju = job(U, s)
        ju["status"] = "sent"
        ju["team"] = {"role": "home", "job": "k" + s, "epoch": 1, "to": "n2", "to_label": "PC 2", "state": "done_there",
                      "video_there": f"projects/{s}/out/{s}_sd.mp4", "drop_there": dt}
        json.dump(ju, open(os.path.join(U.proj, s, "job.json"), "w", encoding="utf-8"))
    TS.clean_blocks(U)                                        # (unlink's local part)
    ju, jx = job(U, "mth"), job(U, "mtx")
    dp = os.path.join(drop, "YTA Team", "mth", "mth_sd.mp4")
    ok(ju.get("status") == "done" and ju["team"].get("drop_path") == dp and ju["team"].get("video_there") and ju["team"].get("left_at"),
       f"unlinked: the video made there is done here and keeps where its file is ({ju['team']})")
    ok(jx.get("status") == "done" and "drop_path" not in jx["team"], "a drop path that is no 'YTA Team/<slug>/<file>': never shown")
    old = S.PROJ
    S.PROJ = U.proj
    try:
        with T.context(U):
            chk = S.check("mth")
    finally:
        S.PROJ = old
    ok(chk[-1].startswith("VERDICT: done on PC 2 (Team mode) - its video file is not on this PC") and dp in chk[-1]
       and "projects/mth/out/mth_sd.mp4" in chk[-1], f"app.status check says where the video is ({chk[-1][:160]})")
    out, _ = S_main(U, ["show", "mth"])
    ok("MADE ON PC 2" in out and dp in out and "RULES" not in out, "app.status show: only the MADE ON block, with the paths")
    ok('b.role==="home"&&j.status==="done"&&b.state==="done_there"' in src and 'th("idx.tm.made_there",{pc})' in src
       and "b.drop_path" in src, "the page's card: made on PC 2, the file there + the drop folder's copy")
    for lang in ("en", "de", "es", "pt-BR", "fr", "nl", "ar"):
        tr = json.load(open(os.path.join(ROOT, "app", "static", "i18n", lang + ".json"), encoding="utf-8"))
        ok(all("{pc}" in tr.get(k, "") for k in ("idx.tm.made_there", "idx.tm.why_upd_other", "idx.team.hint_upd_stopped"))
           and tr.get("idx.tm.why_upd_here"), f"{lang}: the 4 new texts")


def main():
    patch(G, "_gh", fake_gh)
    patch(G, "_git", wrap_git)
    subprocess.Popen = RecPopen
    patch(T, "AUTO_LOOP", False)
    patch(T, "_gpu", lambda: False)
    t0 = time.time()
    for _ in range(3):
        _RealPopen(["git", "--version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).wait()
    LAT[0] = (time.time() - t0) / 3
    k = max(1.0, LAT[0] / 0.08)                          # a git process costs ~50 ms on an idle PC; a busy one: everything slower
    print(f"[timing] a git process takes {LAT[0] * 1000:.0f} ms here - the team's times x{k:.1f}", flush=True)
    for name, v in {"BEAT_S": 0.2, "ONLINE_S": 4.0 * k, "LEASE_BEAT_S": 0.3 * k, "FENCE_S": 1.5 * k, "LEASE_DEAD_S": 3.0 * k,
                    "FRESH_S": 2.0 * k, "LEASE_STALL_S": 1.0 * k, "POLL_S": 0.2, "FAIR_S": 2.5 * k, "STALL_GIVEBACK_S": 1800.0,
                    "REJOIN_S": 120.0, "LOOP_S": 0.5, "LOCK_WAIT_S": 1.0, "WANT_DEAD_S": 30.0 * k}.items():
        patch(T, name, v)
    patch(G, "FRESH_EVERY_S", 0.3)                       # (the lock refresher: set before the first lock starts it)
    W[0] = max(20.0, 80 * LAT[0], 4 * T.LEASE_DEAD_S)
    from studio import teamsend as TS
    from app import status as S
    patch(TS, "_procs", lambda slug: [])
    patch(S, "_procs", lambda slug: [])
    patch(S, "_nvidia", lambda: False)                    # (show's time estimate asks nvidia-smi on a PC with no measured pace: not a team hook)
    A = mk("A", "devA0000000000a", "member@example.com", "alice")
    A2 = mk("A2", "devA2000000000a", "member@example.com", "alice")
    B = mk("B", "devB0000000000b", "member@example.com", "bob")
    C = mk("C", "devC0000000000c", "other@example.com", "carol")
    D = mk("D", "devD0000000000d", "member@example.com", "alice")
    E = mk("E", "devA0000000000a", "member@example.com", "alice")
    Z = mk("Z", "devZ0000000000z", "member@example.com", "zed")
    Q = mk("Q", "devQ0000000000q", "quinn@example.com", "quinn")
    V = mk("V", "devV0000000000v", "member@example.com", "vic")
    G1 = mk("G1", "devG1000000000g", "member@example.com", "gee1")
    G2 = mk("G2", "devG2000000000g", "member@example.com", "gee2")
    U = mk("U", "devU0000000000u", "member@example.com", "uma")            # (never linked: a PC after its unlink)
    try:
        t1_unlinked(Z)
        code = t2_link(A, A2)
        t3_join(A, B, C, D, E, code)
        t4_beats(A, B)
        t5_eligible(A, B)
        t6_send(A, B)
        t7_receive(A, B)
        t8_claims(A, B)
        t9_results(A, B)
        t10_offline(A, B)
        t11_turn(A, B)
        t12_fetch_hooks(A)
        t15_api(A, Z, code)
        t17_turn_fixes(A, B)
        t18_send_fixes(A, B)
        t19_trust(A, B, Q, V, code)
        t22_rebase_fixes(A, B, U)
        secrets_nowhere(A, code, "at the end")
        t13_unlink(A, B)
        t14_gate(A)
        t14b_gate_keys(A)
        t20_remove(A2, G1, G2)
        t21_page()
        t16_docs()
    except Exception:
        traceback.print_exc()
        FAILED.append("an exception stopped the selftest")
    finally:
        restore_all()
        G.rmtree(TMP)                                     # (git object files are read-only on Windows: shutil.rmtree left them)
    if FAILED:
        print(f"\nFAILED ({len(FAILED)} of {N[0]} checks):")
        for f in FAILED:
            print("  - " + f)
        sys.exit(1)
    print(f"\nALL OK ({N[0]} checks)")


if __name__ == "__main__":
    main()
