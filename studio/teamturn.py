# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
"""Team mode (BETA): the team's ONE YouTube turn - 2 linked PCs never download from YouTube at the same time.

One lease for the whole team: refs/heads/team-yt/turn in the team repo (BETA: whatever their internets - a different IP alone does
not make a different YouTube identity, the same Google login can be on both PCs). studio.fetch (a fetch, a redo), studio.rushes
(a films download) and every studio.ytlock.downloading() job (the GTA 6 pack, gameplay links, cue finds, counter / reference
videos, clip downloads) take it around their downloads; YouTube lookups (searches, Niche Finder, Shorts) do not yet.

  take       fetch the team repo; no lease -> CREATE it (a compare-and-swap push: the first PC wins); a lease of the other PC ->
             wait (POLL_S), saying so: "[fetch] queued: PC 2 is downloading footage (Team mode: ...)" - app.status check reads it as
             "not stuck"; a lease whose tip stayed the same LEASE_DEAD_S by THIS PC's clock (the smaller of its wall and monotonic
             time, restarted when the PC restarted), right after a fetch of its own -> taken over with a fast-forward commit. A
             lease of this PC: its holder writes held/turn.json every LEASE_BEAT_S - missing / older than 3 beats / a dead pid =
             gone (never trusted on the pid alone: Windows reuses them). Anything that keeps this PC from reading the team (the
             team folder's git lock busy, a refused file, a disk error) = "this PC cannot reach the team": it WAITS - a take never
             fails open. A PC of the team this PC cannot verify (another licence file, another version) still counts as there.
  want       a PC that waits for the other PC's lease says so: team-yt/want-<node> (force-pushed, again every WANT_REFRESH_S,
             deleted once it holds the turn). The PC that released the turn moments ago waits FAIR_S before taking it again ONLY
             while a live "want" of the other PC is there (a PC that downloads clip after clip loses no time when nobody waits).
  hold       a heartbeat thread pushes a fast-forward commit every LEASE_BEAT_S while the download moves (the count of yt_check
             calls - a YtLock.touch() is one - + the sizes of media/, pool/, pool_photos/ read with os.stat); no progress for
             LEASE_STALL_S = no more beats (the lease dies by itself).
  fence      yt_check() at every shot / film / download progress tick: no IO while the last successful push is younger than
             FENCE_S (the larger of the wall and monotonic time since: a PC that slept is fenced at once); fenced or lost, it
             BLOCKS (one regain for all the download lanes) until a push confirms the lease again or the turn is taken again -
             REGAIN_MAX_S at most, then the step stops with the line that carries it on. FENCE_S < LEASE_DEAD_S: a holder stops
             before anyone may take over. A heartbeat that landed although this PC timed out on it is adopted (never "lost" to
             itself).
  release    a conditional delete when the last user of the turn in this process ends; a fetch with keep="sourcing" whose video
             is still in its footage stage KEEPS the lease (its redo comes next - GRACE_JOB, a console fetch GRACE_CLI): this PC's
             next take re-takes it at once, the other PC waits; this PC's loop deletes it when the grace ends (else the other PC
             takes it over after LEASE_DEAD_S).
Re-entrant per process (a fetch that downloads the subject's films holds ONE lease; threads of one process share it, the last
one releases it). A PC without team.json never gets here (studio/teamflag.py), "run alone" skips it, a team with one PC needs
none.
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import os, random, re, secrets, threading, time
from contextlib import contextmanager

from studio import team as T
from studio import teamflag
from studio import teamgit as G

TURN = T.TURN
_HL = threading.Lock()
_HELD = {}                         # team folder -> the Holder of this process
_REGAIN = threading.Lock()         # one regain for every download lane of the process
_SOFT = (G.Busy, G.Refused, OSError, RuntimeError, ValueError)   # "this PC cannot reach the team right now": wait, never go on


class FenceLost(RuntimeError):
    """the team's YouTube turn could not be regained (REGAIN_MAX_S) - a download lane stops (the main thread: SystemExit)"""


def want_ref(node):
    return f"team-yt/want-{node}"


class Holder:
    def __init__(self, ctx, slug, what, title, say, probe):
        self.ctx, self.slug, self.what, self.title, self.say = ctx, slug, what, title, say
        self.token = secrets.token_hex(8)
        self.sha, self.n, self.ok = None, 0, None
        self.lost = self.gave_up = self.stalled = self.closing = False
        self.depth, self.checks, self.msg = 1, 0, ""
        self.keep = None
        self.stop = threading.Event()
        self.push_lock = threading.Lock()
        self.thread = None
        self.probe = probe or default_probe(ctx, slug)
        self.probe_last, self.probe_at = None, T.clocks()

    def fenced(self):
        if self.ok is None:
            return True
        w, m = self.ok
        return max(time.time() - w, time.monotonic() - m) > T.FENCE_S

    def doc(self, n):
        return {"v": T.TEAM_V, "node": self.ctx.node(), "label": self.ctx.meta().get("label") or "PC", "pid": os.getpid(),
                "slug": self.slug or "", "title": str(self.title or "")[:120], "what": self.what, "n": n, "token": self.token,
                "at": T._now_iso()}

    def push(self):
        """one heartbeat (a fast-forward commit from the tip this process pushed last) -> outcome"""
        with self.push_lock:
            if self.lost or not self.sha:
                return G.LOST
            try:
                with G.lock(self.ctx.home, wait=30):
                    oc, why, sha = G.Repo(self.ctx).ref_ff(TURN, self.sha, _files(self.ctx, self.doc(self.n + 1)), "turn")
            except G.Busy:
                return G.NET
            except Exception as e:                             # noqa: BLE001
                T._log(self.ctx, f"turn beat: {e}")
                return G.NET
            if oc == G.OK:
                self.sha, self.n, self.ok = sha, self.n + 1, (time.time(), time.monotonic())
                _held_write(self)
            elif oc == G.LOST:
                self.lost = True
                T._log(self.ctx, f"the YouTube turn of {self.slug or self.what} moved on (another push won) - checked again")
            return oc


def _files(ctx, doc):
    return {"lease.json": G.dumps(G.seal(ctx.seal_key(), "lease", doc))}


def default_probe(ctx, slug):
    """the download's progress token: yt_check calls (a YtLock.touch() of a long download is one) + count / bytes / newest mtime
    of media/, pool/, pool_photos/ (os.stat: a file still being written - a .part - has a stale size in a directory listing on
    Windows) + sources.json's mtime. A download of no project (slug None): its yt_check calls only"""
    pd = os.path.join(ctx.proj, slug) if slug else None

    def probe(h):
        tok = [h.checks]
        if not pd:
            return tuple(tok)
        for d in ("media", "pool", "pool_photos"):
            p = os.path.join(pd, d)
            try:
                names = os.listdir(p)
            except OSError:
                continue
            n = total = newest = 0
            for x in names:
                try:
                    st = os.stat(os.path.join(p, x))
                except OSError:
                    continue
                n, total, newest = n + 1, total + st.st_size, max(newest, st.st_mtime)
            tok += [n, total, newest]
        try:
            tok.append(os.path.getmtime(os.path.join(pd, "sources.json")))
        except OSError:
            pass
        return tuple(tok)
    return probe


def _held_write(h):
    T._jsave(h.ctx.p("held", "turn.json"), {"pid": os.getpid(), "token": h.token, "slug": h.slug or "",
                                            "title": str(h.title or "")[:120], "mark": list(T.clocks())})


def _held_drop(h):
    d = T._jload(h.ctx.p("held", "turn.json"))
    if isinstance(d, dict) and d.get("token") == h.token:
        T._rm(h.ctx.p("held", "turn.json"))


def _beat_loop(h):
    while not h.stop.wait(T.LEASE_BEAT_S):
        if h.lost:
            continue
        try:
            tok = h.probe(h)
        except Exception:                                      # noqa: BLE001
            tok = None
        if tok != h.probe_last:
            h.probe_last, h.probe_at = tok, T.clocks()
            if h.stalled:
                h.stalled = False
                T._log(h.ctx, f"turn of {h.slug or h.what}: progress again")
        idle = T.since(h.probe_at, conservative=False)
        if idle is not None and idle > T.LEASE_STALL_S:
            if not h.stalled:
                h.stalled = True
                msg = (f"[team] {h.slug or h.what}: no progress for {int(T.LEASE_STALL_S // 60)} min - its YouTube turn is given "
                       "up (the other PC may take it; this step waits for its turn again if it goes on)")
                T._log(h.ctx, msg)
                try:
                    h.say(msg)
                except Exception:                              # noqa: BLE001
                    pass
            continue                                           # no held file either: a hung process loses its turn on this PC too
        _held_write(h)
        h.push()


def _title(ctx, slug, what=""):
    if not slug:
        return what or "a YouTube download"
    j = T._jload(os.path.join(ctx.proj, slug, "job.json"), {}) or {}
    return str(j.get("title") or slug) if isinstance(j, dict) else slug


def _refresh_hold(ctx, slug):
    """a long wait never makes this step's project lock look stale (joblock: 6 h from "started"), on this PC's absolute path"""
    if not slug:
        return
    p = os.path.join(ctx.proj, slug, ".fetch.lock")
    info = T._jload(p)
    if isinstance(info, dict) and info.get("pid") == os.getpid():
        info["started"] = time.time()
        try:
            T._jsave(p, info)
        except OSError:
            pass


def _others(ctx, repo):
    """the OTHER PCs of the team as far as this PC can tell -> a non-empty dict = the turn is needed. Every node file on main
    counts (sealed or not, of any version: a PC this PC cannot verify is still a PC that may download) unless it says "left"
    (sealed with this PC's key: trusted; unsealed: its own word). No main readable: the last sync's nodes; nothing known at
    all: None (= there may be one: wait)"""
    me = ctx.node()
    if repo.ref_tip("main"):
        keys = ctx.open_keys()
        out = {}
        for n, raw in T.raw_nodes(repo).items():
            if n == me:
                continue
            d = G.unseal(keys, "node", raw) if keys else None
            state = (d or raw).get("state")
            if state != "left":
                out[n] = d or raw
        return out
    st = T._jload(ctx.p("state.json"), {}) or {}
    if not st.get("nodes") and not st.get("raw"):
        return None
    out = {n: d for n, d in (st.get("nodes") or {}).items() if n != me and d.get("state") == "active"}
    out.update({n: d for n, d in (st.get("raw") or {}).items() if n != me and d.get("state") != "left"})
    return out


def _noop(ctx):
    """no turn needed: not linked or running alone (a team with no other PC: _take finds it after its fetch - the last-known
    node list when GitHub cannot be reached, so a PC that knows of another one waits)"""
    return not T.linked(ctx) or T.alone_on(ctx)


def _own_alive(ctx, lease):
    """this PC's lease: its holder process is alive (held/turn.json fresh - 3 beats - with a live pid)"""
    if lease.get("pid") == os.getpid() and T._jload(ctx.p("held", "turn.json"), {}).get("pid") == os.getpid():
        with _HL:
            return any(h.token == lease.get("token") for h in _HELD.values())
    return T._turn_mine(ctx) is not None


def _dead(ctx, tip, name=TURN, dead_s=None):
    """the tip has not moved for LEASE_DEAD_S by THIS PC's clock (the smaller of wall / monotonic, restarted at a reboot)"""
    mark = ((T._jload(ctx.p("seen.json"), {}) or {}).get("leases") or {}).get(name)
    if not mark or mark[0] != tip:
        return False
    age = T.since(mark[1:])
    return age is not None and age >= (T.LEASE_DEAD_S if dead_s is None else dead_s)


def _wants(ctx, repo):
    """the live "want"s of the OTHER PCs (a waiter that went silent WANT_DEAD_S by this PC's clock is left out)"""
    me = ctx.node()
    return [name for name, sha in repo.refs("team-yt/want-").items()
            if name != want_ref(me) and not _dead(ctx, sha, name, T.WANT_DEAD_S)]


def _fair_wait(ctx, repo):
    """this PC released the turn moments ago (FAIR_S) and the other PC says it waits: it goes first -> seconds to wait or 0"""
    mark = (T._jload(ctx.p("turn.json"), {}) or {}).get("released")
    age = T.since(mark) if mark else None
    if age is None or age >= T.FAIR_S or not _wants(ctx, repo):
        return 0
    return T.FAIR_S - age


def _wait_line(reason, lease, oc):
    if reason == "other":
        return (f"[fetch] queued: {lease.get('label') or 'your other PC'} is downloading footage (Team mode: your 2 PCs take turns) - "
                "this video waits its turn")
    if reason == "own":
        return (f"[fetch] queued: another video on this PC ({lease.get('slug') or lease.get('what') or '?'}) is downloading "
                "footage (Team mode) - this video waits its turn")
    if reason == "fair":
        return "[fetch] queued: your other PC waited for the YouTube turn - it goes first (Team mode), then this video"
    fix = {G.AUTH: "GitHub refuses this PC's login - ask Claude: connect me to GitHub",
           G.GONE: "the team's GitHub repo is gone, or this PC lost its access to it",
           "busy": "this PC cannot read its team files right now (another part of the studio holds them, or a file is damaged - "
                   "its team log says which); it goes on by itself once they read again"}.get(
        oc, "no contact with GitHub right now - it goes on by itself; only if your other PC is NOT downloading footage: the "
            "Team card's Run alone (python -m studio.team alone), after the member's yes")
    return f"[fetch] queued: this PC cannot reach your team (Team mode: {fix}) - this video waits its turn"


class _Want:
    """this PC's "I wait for the turn" (team-yt/want-<node>): pushed once a wait for the other PC begins, again every
    WANT_REFRESH_S, deleted when the wait ends (best effort - a dead one is ignored after WANT_DEAD_S)"""

    def __init__(self, ctx):
        self.ctx, self.sha, self.at, self.n = ctx, None, 0.0, 0

    def say(self, repo):
        if self.sha and time.monotonic() - self.at < T.WANT_REFRESH_S:
            return
        self.n += 1
        doc = G.seal(self.ctx.seal_key(), "want", {"v": T.TEAM_V, "node": self.ctx.node(), "n": self.n, "at": T._now_iso()})
        oc, why, sha = repo.ref_force(want_ref(self.ctx.node()), {"want.json": G.dumps(doc)}, "want")
        if oc == G.OK:
            self.sha, self.at = sha, time.monotonic()

    def drop(self):
        if not self.sha:
            return
        try:
            with G.lock(self.ctx.home, wait=30):
                G.Repo(self.ctx).ref_delete(want_ref(self.ctx.node()), self.sha)
        except Exception:                                      # noqa: BLE001 - a "want" left behind dies by itself
            pass
        self.sha = None


def _take(ctx, slug, what, say, probe, h=None, deadline=None):
    """blocks until this process holds the turn -> (holder, "ok") | (None, "noop") | (None, "timeout"). h: a holder taking it
    again (regain): it keeps its object, gets the new tip. Nothing here lets a download go on without the turn: an error
    reading the team = "net" (it waits)"""
    told, noted, waited, losts, said_err = 0.0, False, False, 0, False
    title = h.title if h else _title(ctx, slug, what)
    me = ctx.node()
    wkey = slug or f"_dl-{os.getpid()}-{threading.get_ident()}"
    wp = ctx.p("waits", f"{wkey}.json")
    want = _Want(ctx)
    try:
        while True:
            _refresh_hold(ctx, slug)
            reason, lease, oc, nap = None, {}, None, T.POLL_S
            if deadline and time.monotonic() > deadline:
                return None, "timeout"
            try:
                ok, oc, why = T.sync_refs(ctx)
                repo = G.Repo(ctx)
                with G.lock(ctx.home, wait=T.LOCK_WAIT_S):
                    if not T.linked(ctx) or T.alone_on(ctx):
                        return None, "noop"
                    others = _others(ctx, repo)
                    if others is not None and not others:
                        return None, "noop"                    # a team with no other PC (or every other one left)
                    if not ctx.seal_key():
                        raise RuntimeError("this PC's team files cannot be read (secret.json / the licence file)")
                    tip = repo.ref_tip(TURN)
                    hh = h or Holder(ctx, slug, what, title, say, probe)
                    if tip is None:
                        fair = _fair_wait(ctx, repo) if (ok and h is None) else 0
                        if not ok:
                            reason = "net"
                        elif fair > 0:
                            reason, nap = "fair", min(T.POLL_S, fair)
                        else:
                            doc = hh.doc(1)
                            oc2, why2, sha = repo.ref_create(TURN, _files(ctx, doc), "turn")
                            if oc2 == G.OK:
                                return _got(hh, sha, 1, waited, say), "ok"
                            reason, oc = ("lost", None) if oc2 == G.LOST else ("net", oc2)
                    else:
                        raw = repo.ref_read(TURN, "lease.json")
                        lease = G.unseal(ctx.open_keys(), "lease", raw) if raw else None
                        lease = lease or dict(G.loads(raw or b"") or {}, unverified=True)   # unverifiable = still held
                        if h is not None and lease.get("token") == h.token and lease.get("node") == me \
                                and not lease.get("unverified"):
                            # this holder's own heartbeat landed although this PC timed out on its push: adopt the tip
                            h.n = int(lease.get("n") or h.n)
                            return _got(h, tip, h.n, waited, say), "ok"
                        if lease.get("node") == me and not lease.get("unverified"):
                            steal = not _own_alive(ctx, lease) or (ok and _dead(ctx, tip))
                            reason = None if steal else "own"
                        else:
                            steal = ok and T.fetch_fresh(ctx) and _dead(ctx, tip)
                            reason = None if steal else ("other" if ok else "net")
                        if steal:
                            n = int(lease.get("n") or 0) + 1
                            oc2, why2, sha = repo.ref_ff(TURN, tip, _files(ctx, hh.doc(n)), "turn")
                            if oc2 == G.OK:
                                if lease.get("node") != me:
                                    T._log(ctx, f"took the YouTube turn over (the holder showed no sign of life: "
                                                f"{lease.get('label')})")
                                return _got(hh, sha, n, waited, say), "ok"
                            reason, oc = ("lost", None) if oc2 == G.LOST else ("net", oc2)
                        elif reason == "other" and ok:
                            try:
                                want.say(repo)                 # "this PC waits": the other PC lets it go first next time
                            except _SOFT as e:
                                T._log(ctx, f"turn want: {e}")
            except _SOFT as e:                                 # the team folder busy, a refused / unreadable file, a disk error:
                reason, oc = "net", "busy"                     # this PC cannot reach the team now - it waits (never goes on)
                if not said_err:
                    said_err = True
                    T._log(ctx, f"the YouTube turn of {slug or what} waits: {type(e).__name__}: {e}")
            if reason == "lost":
                losts += 1
                if losts <= 2:
                    continue                                   # another PC's push won: read again at once ...
                nap = random.uniform(0.2, 1.0)                 # ... and after that with a pause (never a loop of git calls)
            else:
                losts = 0
            waited = True
            holder = (lease.get("label") if reason == "other" else "another video on this PC" if reason == "own" else
                      "your other PC" if reason == "fair" else "your team")
            if reason != "lost":
                try:                                           # (only app.status check reads it: a disk error never stops the wait)
                    T._jsave(wp, {"pid": os.getpid(), "since": time.time(), "holder": holder, "slug": slug or "", "title": title,
                                  "reason": reason, "oc": oc})
                except OSError:
                    pass
                if time.time() - told >= 60:
                    say(_wait_line(reason, lease, oc))
                    told = time.time()
                if not noted and slug:
                    noted = True
                    try:
                        from studio import progress
                        progress.note(slug, "footage", "waits for the team's YouTube turn: " + (
                            f"{holder} is downloading footage" if reason in ("other", "own", "fair") else
                            "this PC cannot reach the team"))
                    except Exception:                          # noqa: BLE001
                        pass
            time.sleep(max(0.05, nap))
    finally:
        T._rm(wp)
        want.drop()


def _got(h, sha, n, waited, say):
    h.sha, h.n, h.ok, h.lost = sha, n, (time.time(), time.monotonic()), False
    _held_write(h)
    tj = T._jload(h.ctx.p("turn.json"), {}) or {}
    if tj.get("kept"):                                         # a kept turn re-taken: no longer kept
        tj.pop("kept", None)
        T._jsave(h.ctx.p("turn.json"), tj)
    if waited:
        say("[fetch] its turn: sourcing footage now (Team mode)")
    return h


def _register(h):
    with _HL:
        _HELD[h.ctx.home] = h
    teamflag.HELD.append(h)
    h.thread = threading.Thread(target=_beat_loop, args=(h,), daemon=True, name="team-yt-beat")
    h.thread.start()


def _keep_s(h):
    """how long the lease stays this PC's after the download (keep="sourcing": the video is still in its footage stage - its
    redo comes next, as joblock.sourcing_turn's grace; a console fetch without a job: GRACE_CLI) -> seconds, 0 = release now"""
    if h.keep != "sourcing" or not h.slug or h.lost or h.stalled:
        return 0
    from studio import joblock
    j = T._jload(os.path.join(h.ctx.proj, h.slug, "job.json"))
    if not isinstance(j, dict):
        return joblock.GRACE_CLI
    if j.get("status") in ("running", "queued") and j.get("stage") == "fetch":
        return joblock.GRACE_JOB
    return 0


def _release(h):
    with _HL:
        if _HELD.get(h.ctx.home) is h:
            _HELD.pop(h.ctx.home, None)
    try:
        teamflag.HELD.remove(h)
    except ValueError:
        pass
    h.stop.set()
    if h.thread is not None:
        h.thread.join(timeout=10)
    keep = 0
    try:
        keep = _keep_s(h)
    except Exception:                                          # noqa: BLE001
        keep = 0
    with h.push_lock:
        if not h.lost and h.sha and not keep:
            try:
                with G.lock(h.ctx.home, wait=30):
                    oc, why = G.Repo(h.ctx).ref_delete(TURN, h.sha)
                if oc != G.OK:
                    T._log(h.ctx, f"the YouTube turn was not released ({oc}: {why}) - it ends by itself")
            except Exception as e:                             # noqa: BLE001
                T._log(h.ctx, f"the YouTube turn was not released ({e}) - it ends by itself")
        kept = bool(keep and not h.lost and h.sha)
        h.lost = True
    _held_drop(h)
    if kept:                                                   # the redo of this video takes it again; the loop ends it later
        T._jsave(h.ctx.p("turn.json"), {"kept": {"sha": h.sha, "slug": h.slug, "mark": list(T.clocks()), "keep_s": keep},
                                        "slug": h.slug})
        T._log(h.ctx, f"the YouTube turn stays this PC's for {int(keep // 60)} min: {h.slug} is still in its footage step")
    else:
        T._jsave(h.ctx.p("turn.json"), {"released": list(T.clocks()), "slug": h.slug})


def _leave(h):
    """one user of the turn in this process is done: the last one releases it"""
    with _HL:
        h.depth -= 1
        last = h.depth <= 0 and not h.closing
        if last:
            h.closing = True
    if last:
        _release(h)


def turn_tick(ctx):
    """this PC's loop (studio.team.sync, under the git lock, after a fetch): a kept turn whose grace ended - or whose video moved
    on - is deleted (the other PC need not wait for LEASE_DEAD_S); a "want" of this PC whose waiter is gone is deleted"""
    tj = T._jload(ctx.p("turn.json"), {}) or {}
    kept = tj.get("kept") if isinstance(tj.get("kept"), dict) else None
    repo = G.Repo(ctx)
    if kept and T._turn_mine(ctx) is None:
        tip = repo.ref_tip(TURN)
        if tip != kept.get("sha"):
            tj.pop("kept", None)                               # re-taken (or taken over): nothing kept any more
            T._jsave(ctx.p("turn.json"), tj)
        else:
            age = T.since(kept.get("mark"))
            moved_on = False
            j = T._jload(os.path.join(ctx.proj, str(kept.get("slug") or ""), "job.json"))
            if isinstance(j, dict) and not (j.get("status") in ("running", "queued") and j.get("stage") == "fetch") \
                    and float(kept.get("keep_s") or 0) > 600:
                moved_on = True                                # (GRACE_JOB: its job left the footage stage - the redo is done)
            if age is None or age >= float(kept.get("keep_s") or 0) or moved_on:
                oc, why = repo.ref_delete(TURN, kept["sha"])
                T._jsave(ctx.p("turn.json"), {"released": list(T.clocks()), "slug": kept.get("slug")})
                T._log(ctx, f"the kept YouTube turn of {kept.get('slug')} was released ({oc})")
    mine = repo.ref_tip(want_ref(ctx.node()))
    if mine:
        live = False
        for f in os.listdir(ctx.p("waits")) if os.path.isdir(ctx.p("waits")) else []:
            w = T._jload(os.path.join(ctx.p("waits"), f))
            if isinstance(w, dict) and G._pid_alive(w.get("pid", -1)):
                live = True
                break
        if not live:
            repo.ref_delete(want_ref(ctx.node()), mine)


@contextmanager
def yt_turn(slug, what, say=print, probe=None, ctx=None, keep=None):
    """with yt_turn(slug, "footage fetch"): ... - waits for the team's YouTube turn, holds it (heartbeats), releases it (the
    last user in this process does; keep="sourcing": kept while the video's sourcing grace lasts)"""
    ctx = ctx or T.here()
    joined = None
    with _HL:
        h = _HELD.get(ctx.home)
        if h is not None and not h.closing:
            h.depth += 1
            joined = h
    if joined is not None:                                     # another download of this process holds it: the same lease
        try:
            yield joined
        finally:
            _leave(joined)
        return
    if _noop(ctx):
        yield None
        return
    h, how = _take(ctx, slug, what, say, probe)
    if h is None:
        yield None
        return
    h.keep = keep
    _register(h)
    try:
        yield h
    finally:
        _leave(h)


def _carry(h):
    if h.slug:
        return f"python -m app.status check {h.slug} prints the command that carries it on from its finished shots"
    return "run it again later"


def _stop(h):
    msg = h.msg or (f"[team] no YouTube turn for {max(1, int(T.REGAIN_MAX_S // 3600))} h - this download stopped; {_carry(h)}")
    if threading.current_thread() is threading.main_thread():
        raise SystemExit(msg)
    raise FenceLost(msg)


def yt_check(ctx=None):
    """at every shot / film / download tick: nothing while the turn is fresh; fenced / lost: blocks until it is confirmed or
    taken again"""
    hs = [h for h in teamflag.HELD if ctx is None or h.ctx.home == ctx.home]
    if not hs:
        return
    h = hs[0]
    h.checks += 1
    if h.gave_up:
        _stop(h)
    if not (h.lost or h.fenced()):
        return
    with _REGAIN:
        if h.gave_up:
            _stop(h)
        if not (h.lost or h.fenced()):
            return
        if not yt_regain(h):
            h.gave_up = True
            _stop(h)


def yt_regain(h=None, say=None):
    """the turn fenced (no successful push for FENCE_S: no contact, or the PC slept) or lost (another push won - the other PC
    took it over, or this PC's own heartbeat landed unseen): a push confirms it, or it is taken again (waiting like a new take;
    its own landed heartbeat is adopted) -> True; REGAIN_MAX_S without it -> False"""
    h = h or (teamflag.HELD[0] if teamflag.HELD else None)
    if h is None:
        return True
    say = say or h.say
    t0, told = time.monotonic(), set()
    while time.monotonic() - t0 < T.REGAIN_MAX_S:
        if not T.linked(h.ctx) or T.alone_on(h.ctx):
            h.ok, h.lost = (time.time(), time.monotonic()), False
            return True
        if h.lost:
            got, how = _take(h.ctx, h.slug, h.what, say, None, h=h, deadline=t0 + T.REGAIN_MAX_S)
            if got is not None or how == "noop":
                if how == "noop":
                    h.ok, h.lost = (time.time(), time.monotonic()), False
                return True
            break
        oc = h.push()
        if oc == G.OK:
            return True
        if oc == G.LOST:
            if "lost" not in told:
                told.add("lost")
                say("[team] the team's YouTube turn moved on - this download checks it again, waits for its turn if the other "
                    "PC has it, and goes on from its finished shots")
            continue
        if "net" not in told:
            told.add("net")
            say(f"[team] no contact with your team for {max(1, int(T.FENCE_S // 60))} min - this download pauses and goes on by "
                "itself once this PC reaches the team again")
            if h.slug:
                try:
                    from studio import progress
                    progress.note(h.slug, "footage", "paused: this PC cannot reach the team (Team mode) - it goes on by itself")
                except Exception:                              # noqa: BLE001
                    pass
        _refresh_hold(h.ctx, h.slug)
        time.sleep(max(0.05, min(T.POLL_S, T.REGAIN_MAX_S - (time.monotonic() - t0))))
    h.msg = f"[team] no YouTube turn for {max(1, int(T.REGAIN_MAX_S // 3600))} h - this download stopped; {_carry(h)}"
    return False


def local_wait(slug, ctx=None):
    return T.local_wait(slug, ctx)
