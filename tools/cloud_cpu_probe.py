"""tools/cloud_cpu_probe.py - the PAID probes for the box WITHOUT a graphics card (a RunPod CPU pod - LOCKED, studio/cloud.py
CPU_UNLOCKED) on the TESTER's own RunPod account (its .env key, read the way studio/cloud* reads it - never printed). TESTER ONLY: it
refuses without YTA_CLOUD_CPU_UNLOCK=1 (.env first, then the environment - studio/cloud.py cpu_open's switch, the same shape as
Vast.ai's YTA_CLOUD_VAST_UNLOCK; round 1's YTA_CLOUD_CPU_TEST opens nothing any more). Never on a member's PC; it never unlocks
anything.

  .venv\\Scripts\\python.exe tools\\cloud_cpu_probe.py --plan                       read-only: the CPU price sources, the pod + its body
  .venv\\Scripts\\python.exe tools\\cloud_cpu_probe.py --ledger <ledger.json> [--budget 6.00] [--max-usd 0.50]
        CPU mode: ONE smallest general-purpose CPU pod - its two unknowns (a direct TCP port for our ssh, the pod key's self-delete)
  .venv\\Scripts\\python.exe tools\\cloud_cpu_probe.py --gpu pick|16|<runpod GPU offer id> --plan      read-only: the card, the body
  .venv\\Scripts\\python.exe tools\\cloud_cpu_probe.py --gpu pick|16|<id> --ledger <ledger.json> [--budget 6.00] [--max-usd 0.50]
        GPU mode (2026-11-23 - the main PC's "deciding unknown"): ONE GPU pod, rented ONLY to read its real CPU share

--gpu pick = the cheapest NVENC card per hour (not always the normal quote's pick since 2026-11-28: each card is quoted with its own
size and minutes, and the pick weighs the cost per video), --gpu 16 = the cheapest card RunPod lists with 16+ vCPU (GPU16: the
RTX 3090, else the L40S), --gpu runpod:<GPU type> = that card. Either mode, ONE pod with the studio's own render image
(cloud.IMAGE, by digest) and a HARD deadline of DEADLINE_MIN (10) min:
 0 read-only: the price list (CPU: REST catalog, else GraphQL, else the marked ceiling - runpod.cpu_offers says which answered; GPU:
   the GraphQL price list the quote reads)
 1 the LEDGER row is written BEFORE the create call: {pod_id: null, kind, offer, usd_per_h, disk_usd_per_h, created_utc, deleted_utc:
   null, est_cost_usd = (rate + disk) x the hard deadline (the worst case)}; REFUSED when every row's est_cost_usd + this worst case
   is above --budget (default $6.00: the owner's yes for the whole test), or this worst case alone above --max-usd (default $0.50:
   this run's own ceiling). A create that made no pod closes its row at $0
 2 create (REST v2 POST /v2/pods - the studio's own RunPod client and create body), BOX_DEADLINE = now + 10 min: the box deletes
   ITSELF then (its watchdog, and kill.sh without Python). CPU mode: BOX_VCPU / BOX_RAM_GB / BOX_KIND as a run sends them; GPU mode:
   none of them (a GPU offer never gets a floor - its pod keeps the cores it really has)
 3 a RUNNING pod with a DIRECT public 22/tcp (runtime.ports / ssh.direct; never RunPod's ssh proxy), waited for up to NO_PORT_S
   counted FROM THE CREATE (capped by READY_S - 2026-11-23: round 1's 90 s counted from RUNNING gave a false NO on a host still
   pulling the ~3 GB image: RUNNING after ~12 s, the port only ~100 s after the create), then the studio's own ssh (cloudssh.Ssh:
   the run's key, the pinned host key, -F none). RunPod's own rate of the pod (its "cost") is read as soon as it shows: a worst
   case at that rate over --budget / --max-usd = the pod is deleted at once
 4 CPU mode - UNKNOWN 1 (that port) and `nproc; free -g; ffmpeg -version | head -1` (+ the image's ffmpeg, the cgroup limits,
   libx264 in its encoder list), the box agent's hello, then UNKNOWN 2: `bye` - the box's watchdog deletes the pod through
   RunPod's GraphQL with its pod-scoped RUNPOD_API_KEY (cloudbox/ytabox.py kill); the probe waits SELF_DELETE_S (2 min)
   GPU mode - the pod's real CPU share over ssh (SHARE_CMD: nproc, sched_getaffinity, the cgroup quota - v2 cpu.max, else v1
   cpu.cfs_quota_us / cpu.cfs_period_us -, RUNPOD_CPU_COUNT from /proc/1/environ - ONLY that variable, cut out ON THE BOX: digits
   only ever reach the PC, that file holds the box's keys -, memory.max, the CPU model), the box agent's hello (the published image
   reports no share yet), and a short libx264 scaling test: /opt/ffmpeg/bin/ffmpeg -f lavfi -i testsrc2=size=1920x1080:rate=30 -t 10
   -c:v libx264 -preset medium -threads N -f null - for N = 1, 8, 16, 32 - the wall time of each (the box's own clock)
 5 FINALLY - always (an error, a timeout, Ctrl+C / the window closed): a pod still listed is deleted by the probe itself (verified:
   cloud.destroy_verified - gone AND no longer in the list), then the account's pods are listed (read-only) and the probe says that
   NONE of its pods remain - or names the one that does (delete it in RunPod's console at once; it also deletes itself at its
   deadline). It never touches a pod it did not create
 6 the ledger row is closed: pod_id, deleted_utc, est_cost_usd = the pod's real rate (RunPod's own "cost") x its minutes, + what it
   found (the unknowns; the share and the libx264 table)
Prints the answers and, last, the ledger row as JSON. Exit 0 = the probe ran (whatever it found), 1 = refused, or its pod could not be
confirmed deleted, 2 = usage. Checked with stubs (no network, no money, no create at RunPod): tools/cloud_export_selftest.py M."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import argparse, datetime, json, math, os, re, secrets, signal, subprocess, sys, threading, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import cloud as C  # noqa: E402
from studio import cloudkeys, cloudssh  # noqa: E402
from studio import cloudprov as CP  # noqa: E402

SWITCH = "YTA_CLOUD_CPU_UNLOCK"   # the tester's switch (studio/cloud.py cpu_open's): this tool runs only with it, also once unlocked
BUDGET_USD = 6.00               # the owner's yes for the whole test (probes + comparison renders): "Yes, up to $6"
MAX_USD = 0.50                  # this run's own ceiling (--max-usd): one pod's worst case (a GPU pod for 10 min is ~$0.04-0.15)
DEADLINE_MIN = 10               # the pod's hard deadline
DISK_GB = 20                    # the image (~3 GB) + nothing uploaded
PROBE_SIZES = (2, 4)            # the smallest general-purpose pods, in this order (a size RunPod refuses: the next)
GPU16 = ("NVIDIA GeForce RTX 3090", "NVIDIA L40S")   # the cards RunPod lists with 16 vCPU (the design note's table): the 3090 first
READY_S = 6 * 60                # created -> RUNNING with a public 22/tcp, at most
NO_PORT_S = READY_S             # no public 22/tcp this long after the CREATE (never counted from RUNNING): no direct port
SSH_UP_S = 150                  # the public port -> the box's sshd answers
BOOT_S = 180                    # the box agent's boot checks (its self-check of the pod key, the NVENC test)
SELF_DELETE_S = 120             # after `bye`: RunPod lists the pod as gone within this
FIND_WAIT_S = 30                # a create that failed / was cut off: its pod can show up in the list this late
POLL_S = 5.0
MARGIN_S = 90                   # every step ends this long before the pod's own deadline (time for the probe's own delete)
CMD = "nproc; free -g; ffmpeg -version | head -1"
EXTRA = ("/opt/ffmpeg/bin/ffmpeg -version | head -1; echo cpu.max=$(cat /sys/fs/cgroup/cpu.max 2>/dev/null); "
         "echo memory.max=$(cat /sys/fs/cgroup/memory.max 2>/dev/null); "
         "echo libx264=$(/opt/ffmpeg/bin/ffmpeg -hide_banner -encoders 2>/dev/null | grep -c libx264)")
FFMPEG = "/opt/ffmpeg/bin/ffmpeg"   # the image's own (an ssh session does not get the image's PATH: a bare `ffmpeg` is not found)
X264_THREADS = (1, 8, 16, 32)
X264_FRAMES = 300               # testsrc2 1080p30 for 10 s
X264_TIMEOUT_S = 150
GPU_HELLO_S = 60                # GPU mode: the box agent's boot checks waited for at most this (the timings need the pod's time)


def environ_cmd(path="/proc/1/environ"):
    """the shell words that print RUNPOD_CPU_COUNT's DIGITS out of /proc/1/environ - and nothing else of that file (it holds the box's
    keys): the cut happens on the box, the PC only ever sees a number (or nothing)"""
    return f"tr '\\0' '\\n' < {path} 2>/dev/null | sed -n 's/^RUNPOD_CPU_COUNT=\\([0-9][0-9]*\\)$/\\1/p' | head -1"


# the pod's real CPU share in key=value lines (parse_share) - every read fails soft (2>/dev/null: an empty value)
SHARE_CMD = "; ".join([
    "echo nproc=$(nproc 2>/dev/null)",
    "echo affinity=$(python3 -c 'import os; print(len(os.sched_getaffinity(0)))' 2>/dev/null)",
    "echo cpu.max=$(cat /sys/fs/cgroup/cpu.max 2>/dev/null)",
    "echo cfs_quota_us=$(cat /sys/fs/cgroup/cpu/cpu.cfs_quota_us /sys/fs/cgroup/cpu,cpuacct/cpu.cfs_quota_us 2>/dev/null | head -1)",
    "echo cfs_period_us=$(cat /sys/fs/cgroup/cpu/cpu.cfs_period_us /sys/fs/cgroup/cpu,cpuacct/cpu.cfs_period_us 2>/dev/null | head -1)",
    f"echo runpod_cpu_count=$({environ_cmd()})",
    "echo memory.max=$(cat /sys/fs/cgroup/memory.max /sys/fs/cgroup/memory/memory.limit_in_bytes 2>/dev/null | head -1)",
    "echo cpu_model=$(grep -m1 'model name' /proc/cpuinfo 2>/dev/null | cut -d: -f2-)"])
SHARE_FIELDS = ("nproc", "affinity", "cpu.max", "cfs_quota_us", "cfs_period_us", "runpod_cpu_count", "memory.max", "cpu_model")


def x264_cmd(n):
    """one libx264 scaling run with N threads, timed on the BOX's own clock (date +%s%N before and after)"""
    return (f"date +%s%N; {FFMPEG} -hide_banner -nostdin -loglevel error -f lavfi -i testsrc2=size=1920x1080:rate=30 -t 10 "
            f"-c:v libx264 -preset medium -threads {int(n)} -f null - ; echo rc=$?; date +%s%N")


def say(*a):
    C.say(*a)                                         # (every line through cloudkeys.scrub)


def utc(t=None):
    return datetime.datetime.fromtimestamp(time.time() if t is None else t, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def tester_on():
    return C._switch(SWITCH)


# ------------------------------------------------------------------ the ledger (the money rule: a row BEFORE every create)
def read_ledger(path):
    """the ledger's rows ([] when there is no file yet); a file that does not read as a list of rows -> ValueError (no pod then)"""
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
    except FileNotFoundError:
        return []
    rows = d.get("rows") if isinstance(d, dict) else d
    if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
        raise ValueError(f"the ledger {path} is not a list of rows")
    return rows


def write_ledger(path, rows):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp = f"{path}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=1)
    os.replace(tmp, path)


def committed(rows):
    """dollars every row may have cost: its est_cost_usd (a finished row's estimate; an open row's worst case - it may still bill)"""
    return sum(float(r.get("est_cost_usd") or 0) for r in rows)


# ------------------------------------------------------------------ the box's ssh (the studio's own: cloudssh.Ssh)
class ProbeSsh:
    """cloudssh.Ssh (the run's key, the pinned per-run host key, -F none, no agent / forwarding) + one plain command"""

    def __init__(self, host, port, runid):
        self.s = cloudssh.Ssh(host, port, runid)

    def run(self, cmd, timeout=60):
        argv = [cloudssh._exe("ssh"), *self.s._opts(), "-p", str(self.s.port), f"root@{self.s.host}", cmd]
        try:
            r = subprocess.run(argv, capture_output=True, text=True, timeout=timeout, env=cloudkeys.child_env())
        except (OSError, subprocess.SubprocessError) as e:
            raise cloudssh.TransportError(f"ssh: {type(e).__name__}") from None
        return r.returncode, cloudkeys.scrub(r.stdout or ""), cloudkeys.scrub(r.stderr or "")

    def ctl(self, cmd, data=None, timeout=60):
        return self.s.ctl(cmd, data, timeout=timeout)


def _sane(raw):
    """what the report shows of a pod's own record: its state, rate, cpu and ports - never its env (it holds the run's host key)"""
    raw = raw if isinstance(raw, dict) else {}
    rt = raw.get("runtime") if isinstance(raw.get("runtime"), dict) else {}
    ssh = raw.get("ssh") if isinstance(raw.get("ssh"), dict) else {}
    return {"status": raw.get("status"), "cost": raw.get("cost"), "cpu": raw.get("cpu"), "gpu": raw.get("gpu"),
            "dataCenterId": raw.get("dataCenterId"), "ports": raw.get("ports"), "runtime.ports": rt.get("ports"),
            "ssh.direct": ssh.get("direct"), "publicIp": raw.get("publicIp"), "portMappings": raw.get("portMappings")}


def _raw(prov, bid):
    try:
        return prov.raw(bid) if hasattr(prov, "raw") else None
    except CP.CloudError as e:
        say(f"[probe] the pod's record could not be read ({e})")
        return None


_YB = []


def _ytabox():
    """cloudbox/ytabox.py as a module (standard library only, no studio import): the cgroup quota is parsed with the box's own rule"""
    if not _YB:
        import importlib.util
        spec = importlib.util.spec_from_file_location("ytabox_probe", os.path.join(ROOT, "cloudbox", "ytabox.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        _YB.append(m)
    return _YB[0]


def parse_share(text):
    """SHARE_CMD's answer (key=value lines) -> {nproc, affinity, cpu_quota (vCPU), runpod_cpu_count, mem_max_gb, cpu_model} - None /
    "" where the pod gave nothing or something else; only these fields and plain values (a number, a short text) are ever kept"""
    kv = {}
    for line in str(text or "").splitlines():
        k, sep, v = line.partition("=")
        if sep and k.strip() in SHARE_FIELDS and k.strip() not in kv:
            kv[k.strip()] = v.strip()
    whole = lambda s: int(s) if s and s.isdigit() and 0 < int(s) < 100000 else None   # noqa: E731
    mm = kv.get("memory.max") or ""
    return {"nproc": whole(kv.get("nproc")), "affinity": whole(kv.get("affinity")),
            "cpu_quota": _ytabox().quota_cpus(cpu_max=kv.get("cpu.max") or None, cfs_quota=kv.get("cfs_quota_us") or None,
                                              cfs_period=kv.get("cfs_period_us") or None),
            "runpod_cpu_count": whole(kv.get("runpod_cpu_count")),
            "mem_max_gb": round(int(mm) / 2 ** 30, 1) if mm.isdigit() and 0 < int(mm) < 1 << 50 else None,
            "cpu_model": " ".join(re.sub(r"[^\w .,:/()@+-]", " ", kv.get("cpu_model") or "")[:200].split())[:80]}


def share_words(s):
    q = s.get("cpu_quota")
    return (f"nproc {s.get('nproc') or '?'}, sched_getaffinity {s.get('affinity') or '?'}, "
            + (f"cgroup CPU quota {q:g} vCPU" if q else "no cgroup CPU quota")
            + f", RUNPOD_CPU_COUNT {s.get('runpod_cpu_count') or '(not set)'}, memory.max "
            + (f"{s['mem_max_gb']:g} GB" if s.get("mem_max_gb") else "(none)") + (f", {s['cpu_model']}" if s.get("cpu_model") else ""))


def parse_x264(text, ssh_wall):
    """one x264_cmd answer -> {wall_s, clock: "box" | "pc", rc} - the box's own clock when both stamps came back, else the ssh call's
    wall time on this PC (a little longer: the ssh round trip)"""
    stamps = [int(x) for x in re.findall(r"(?m)^\s*(\d{15,})\s*$", str(text or ""))]
    m = re.search(r"(?m)^rc=(\d+)\s*$", str(text or ""))
    box = (stamps[-1] - stamps[0]) / 1e9 if len(stamps) >= 2 and stamps[-1] > stamps[0] else None
    return {"wall_s": round(box if box else float(ssh_wall), 2), "clock": "box" if box else "pc", "rc": int(m.group(1)) if m else None}


def x264_words(tab):
    """the scaling table in one line: "1 thread 31.2 s, 8: 5.1 s (6.1x), ..." """
    base = (tab.get("1") or {}).get("wall_s")
    out = []
    for n in X264_THREADS:
        r = tab.get(str(n))
        if not r:
            continue
        sp = f" ({base / r['wall_s']:.1f}x)" if base and r.get("wall_s") and n != 1 else ""
        out.append((f"{n} thread" if n == 1 else f"{n}") + f": {r['wall_s']:g} s{sp}" + ("" if r.get("rc") in (0, None) else f" (exit {r['rc']})"))
    return ", ".join(out) or "not run"


# ------------------------------------------------------------------ the probe
def plan(prov):
    """CPU mode, read-only: the price sources and the pods the probe would try -> [Offer], smallest first"""
    offers = CP.retry(lambda: prov.cpu_offers({"disk_gb": DISK_GB}, sizes=PROBE_SIZES), tries=3)
    say(f"[probe] CPU price list: {getattr(prov, 'cpu_source', '?')}"
        + (f" (not used: {'; '.join(getattr(prov, 'cpu_why', []) or [])})" if getattr(prov, "cpu_why", None) else ""))
    offers = sorted(offers, key=lambda o: (int(o["vcpu"]), float(o["usd_h"])))
    for o in offers:
        say(f"[probe]   {o['id']}: {o['gpu']}, {o['ram_gb']:g} GB, ${o['usd_h']:.3f}/h ({o.get('price_source')}"
            + (f", stock {o['stock']}" if o.get("stock") else "") + ")")
    return offers


def gpu_pick(offers, which):
    """the GPU offer --gpu names -> (offer or None, why): "pick" = the cheapest NVENC card per hour (not always the quote's pick since
    2026-11-28 - each card carries its own size and minutes, and the pick weighs the cost per video), "16" = the cheapest card RunPod
    lists with 16+ vCPU (GPU16: the RTX 3090, else the L40S), else an explicit RunPod GPU offer id of the price list"""
    gpus = sorted([o for o in offers or [] if CP.offer_kind(o) == "gpu" and CP.nvenc_card(o.get("gpu_id") or o.get("gpu"))],
                  key=lambda o: float(o["usd_h"]))
    w = str(which or "").strip()
    if w == "pick":
        return (gpus[0], "the cheapest NVENC card per hour") if gpus else (None, "no NVENC card is free right now")
    if w == "16":
        for gid in GPU16:
            hit = [o for o in gpus if o.get("gpu_id") == gid]
            if hit:
                return hit[0], f"the cheapest card RunPod lists with 16+ vCPU ({hit[0]['gpu']})"
        return None, "neither the RTX 3090 nor the L40S is free right now"
    if not w.startswith("runpod:") or CP.cpu_offer_id(w):
        return None, f"--gpu takes pick, 16 or a RunPod GPU offer id (runpod:<GPU type>), not {w!r}"
    hit = [o for o in gpus if o["id"] == w]
    return (hit[0], "the card named") if hit else (None, f"{w} is not in RunPod's price list right now (not free, or no NVENC card)")


def gpu_plan(prov, which):
    """GPU mode, read-only: RunPod's GPU price list (the quote's own call) -> [the one Offer --gpu names] ([] when it is not free)"""
    offers = CP.retry(lambda: prov.offers({"disk_gb": DISK_GB}), tries=3)
    o, why = gpu_pick(offers, which)
    say(f"[probe] GPU price list: {len(offers)} NVENC card(s) free - --gpu {which}: " + (f"{o['id']} ({why}), ${float(o['usd_h']):.3f}/h"
                                                                                         if o else why))
    return [o] if o else []


def _rate(o):
    return float(o["usd_h"]) + float(o.get("disk_usd_h") or 0)


def probe(prov, ledger, budget=BUDGET_USD, deadline_min=DEADLINE_MIN, ssh_cls=ProbeSsh, plan_only=False, gpu=None, max_usd=MAX_USD):
    """the whole probe -> (exit code, the ledger row of the pod it made or None). gpu: None = CPU mode, else --gpu's value. See the
    module header"""
    if not tester_on():
        say(f"[probe] STOPPED: tester only - it rents a paid pod on YOUR RunPod account: set {SWITCH}=1 (.env or the environment) on "
            "the builder's PC. Never on a member's PC")
        return 1, None
    cloudkeys.hold_environ()                              # no child (ssh) ever inherits the key
    try:
        rows = [] if plan_only else read_ledger(ledger)
    except (OSError, ValueError) as e:
        say(f"[probe] STOPPED: the ledger cannot be read ({e}) - no pod without its ledger row")
        return 1, None
    try:
        offers = gpu_plan(prov, gpu) if gpu else plan(prov)
    except CP.CloudError as e:
        say(f"[probe] STOPPED: RunPod's price list did not answer ({e}) - nothing was rented")
        return 1, None
    if not offers:
        say("[probe] STOPPED: " + ("that card is not free right now" if gpu else "RunPod lists no general-purpose CPU pod free right now")
            + " - nothing was rented")
        return 1, None
    if plan_only:
        o = offers[0]
        from studio.cloudprov import runpod as RPD        # (the body only - no call: a provider without create_body, the fake one)
        make = getattr(prov, "create_body", None) or RPD.RunPod("").create_body
        body = make(o, {"label": C.label_of("0" * 8, int(time.time() + deadline_min * 60)), "image": C.IMAGE, "disk_gb": DISK_GB,
                        "env": {"BOX_DEADLINE": "<now + 10 min>"}})
        say("[probe] the body it would send: " + json.dumps({k: v for k, v in body.items() if k != "env"}))
        say(f"[probe] worst case: ${_rate(o) * deadline_min / 60:.3f} (${_rate(o):.3f}/h with its disk x {deadline_min} min) - this "
            f"run's ceiling ${float(max_usd):.2f}, the ledger's ${float(budget):.2f}")
        return 0, None
    old = {}
    for s in ("SIGINT", "SIGTERM", "SIGBREAK"):           # Ctrl+C / the window closed: the finally below deletes the pod
        if hasattr(signal, s) and threading.current_thread() is threading.main_thread():
            try:
                old[s] = signal.signal(getattr(signal, s), C._on_signal)
            except (ValueError, OSError):
                pass
    try:
        for o in offers:
            rc, row, made = _one(prov, o, ledger, rows, budget, deadline_min, ssh_cls, "gpu" if gpu else "cpu", float(max_usd))
            if made or rc:
                return rc, row
        say("[probe] STOPPED: RunPod made no pod at any of these sizes - nothing was rented")
        return 1, None
    finally:
        for s, h in old.items():
            try:
                signal.signal(getattr(signal, s), h if h is not None else signal.SIG_DFL)
            except (ValueError, OSError, TypeError):
                pass


def _one(prov, o, ledger, rows, budget, deadline_min, ssh_cls, mode="cpu", max_usd=MAX_USD):
    """one create (+ the probe when it made a pod) -> (exit code, row, made a pod)"""
    usd_h, disk_h = float(o["usd_h"]), float(o.get("disk_usd_h") or 0)
    worst = round((usd_h + disk_h) * deadline_min / 60, 4)
    if committed(rows) + worst > budget + 1e-9:
        say(f"[probe] STOPPED: the ledger's rows (${committed(rows):.3f}) + this pod's worst case (${worst:.3f}) would pass "
            f"${budget:.2f} - nothing was rented")
        return 1, None, False
    if worst > max_usd + 1e-9:
        say(f"[probe] STOPPED: this pod's worst case (${worst:.3f}) is above this run's --max-usd (${max_usd:.2f}) - nothing was rented")
        return 1, None, False
    runid = secrets.token_hex(4)
    t0 = time.time()
    deadline = int(t0 + deadline_min * 60)
    label = C.label_of(runid, deadline)
    row = {"pod_id": None, "kind": "gpu" if mode == "gpu" else "cpu", "offer": o["id"], "usd_per_h": usd_h, "disk_usd_per_h": disk_h,
           "created_utc": utc(t0), "deleted_utc": None, "est_cost_usd": worst, "label": label,
           "what": ("probe: the GPU pod's real CPU share (affinity, cgroup quota, RUNPOD_CPU_COUNT, libx264 1-32 threads)" if mode == "gpu"
                    else "probe: direct TCP port + the pod key's self-delete"),
           "price_source": o.get("price_source") or ("graphql" if mode == "gpu" else None)}
    rows.append(row)
    write_ledger(ledger, rows)                            # the row BEFORE the create call (the money rule)
    keys = cloudssh.keypair(runid)
    env = {"BOX_DEADLINE": str(deadline), "BOX_IMAGE": C.IMAGE, "YTA_AUTHKEY_B64": keys["auth_b64"], "YTA_HOSTKEY_B64": keys["host_b64"]}
    if mode == "cpu":                                     # (as a run sends a CPU box its size - never a GPU box: it keeps its cores)
        env.update(BOX_VCPU=str(int(o["vcpu"])), BOX_RAM_GB=f"{float(o['ram_gb']):g}", BOX_KIND="cpu")
    spec = {"image": C.IMAGE, "disk_gb": DISK_GB, "env": env, "label": label}
    say(f"[probe] creating {o['gpu']} ({o['id']}, ${usd_h:.3f}/h, {row['price_source']}) - it deletes itself by "
        f"{time.strftime('%H:%M', time.localtime(deadline))} whatever happens")
    bid, rc, report = None, 1, {}
    made = True                                           # from the create call on a pod may exist (a Ctrl+C mid-call too): the
    try:                                                  # finally looks for it by its label - only a refusal made nothing
        try:
            bid = C._create(prov, o, spec)
        except CP.NoCapacity as e:                        # (400 / 422 ...: nothing was made - the next size)
            made = False
            say(f"[probe] RunPod made no pod: {e}")
            row.update(deleted_utc=utc(), est_cost_usd=0.0, note=f"no pod made: {str(e)[:200]}")
            write_ledger(ledger, rows)
            return 0, row, False
        except (CP.NoMoney, CP.BadKey) as e:
            made = False
            say(f"[probe] STOPPED: {e} - nothing was rented")
            row.update(deleted_utc=utc(), est_cost_usd=0.0, note=f"refused: {str(e)[:200]}")
            write_ledger(ledger, rows)
            return 1, row, False
        except CP.CloudError as e:                        # a 5xx / timeout: a pod may exist - found by its label in the finally
            say(f"[probe] the create call failed ({e}) - looking for a pod it may have made")
        if bid:
            row["pod_id"] = bid
            write_ledger(ledger, rows)
            _probe_pod(prov, bid, o, row, ledger, rows, budget, deadline, runid, ssh_cls, t0, report, mode, max_usd)   # (fills report
            rc = 0                                                                                                     # as it goes)
    except KeyboardInterrupt:
        say("[probe] stopped (Ctrl+C / the window closed) - deleting the pod")
        rc = 1
    except Exception as e:                                # noqa: BLE001 - every failure: the finally deletes the pod
        say(f"[probe] the probe stopped: {type(e).__name__}: {cloudkeys.scrub(str(e))[:300]} - deleting the pod")
        rc = 1
    finally:
        if made:
            gone = _finish(prov, bid, label, row, o, ledger, rows, report, t0)
            rc = rc if gone else 1
        cloudssh.forget(runid)
    say("[probe] LEDGER ROW " + json.dumps(row))
    return rc, row, made


def _wait_port(prov, bid, o, row, ledger, rows, budget, max_usd, deadline, t0, rep):
    """step 3: a RUNNING pod with a direct public 22/tcp, waited for up to NO_PORT_S (capped by READY_S) counted FROM THE CREATE ->
    (host, port) or None; RunPod's own rate checked as soon as it shows. rep["unknown1"] says what was found"""
    t_end = min(deadline - MARGIN_S, t0 + min(NO_PORT_S, READY_S))
    ssh, raw = None, None
    while True:
        b = CP.retry(lambda: prov.get(bid), tries=3)
        raw = _raw(prov, bid) or raw
        if raw and isinstance(raw.get("cost"), (int, float)) and raw["cost"] > 0 and "real_usd_h" not in rep:
            rep["real_usd_h"] = float(raw["cost"])
            say(f"[probe] RunPod's own rate for the pod: ${rep['real_usd_h']:.3f}/h (quoted ${float(o['usd_h']):.3f}/h)")
            real_worst = (rep["real_usd_h"] + float(o.get("disk_usd_h") or 0)) * (deadline - t0) / 3600
            row.update(usd_per_h=rep["real_usd_h"], quoted_usd_per_h=float(o["usd_h"]),
                       est_cost_usd=round(max(float(row["est_cost_usd"]), real_worst), 4))
            write_ledger(ledger, rows)
            if committed([r for r in rows if r is not row]) + real_worst > budget + 1e-9:
                raise RuntimeError(f"its real rate's worst case (${real_worst:.3f}) would pass the budget of ${budget:.2f}")
            if real_worst > max_usd + 1e-9:
                raise RuntimeError(f"its real rate's worst case (${real_worst:.3f}) is above this run's --max-usd (${max_usd:.2f})")
        if b.state in ("gone", "failed"):
            rep["unknown1"] = f"the pod {'vanished' if b.state == 'gone' else 'stopped'} while starting ({b.get('raw_status')})"
            break
        st = str(b.get("raw_status") or "").upper()
        if st == "RUNNING" and "running_after_s" not in rep:
            rep["running_after_s"] = round(time.time() - t0)
        if b.state == "running" and b.ssh:
            ssh = b.ssh
            rep["port_after_s"] = round(time.time() - t0)
            rep["unknown1"] = f"YES - a direct public TCP port for ssh: {ssh[0]}:{ssh[1]} ({rep['port_after_s']} s after the create)"
            break
        if time.time() >= t_end:
            waited = round(time.time() - t0)
            rep["unknown1"] = (f"NO - RUNNING (after {rep['running_after_s']} s) but no public 22/tcp (runtime.ports / ssh.direct) "
                               f"{waited} s after the create" if "running_after_s" in rep else
                               f"not answered - the pod was not RUNNING with a public 22/tcp {waited} s after the create")
            break
        time.sleep(POLL_S)
    rep["pod"] = _sane(raw)
    say(f"[probe] UNKNOWN 1 (a direct TCP port for our ssh): {rep['unknown1']}")
    say("[probe] the pod's record: " + json.dumps(rep["pod"]))
    return ssh


def _first_answer(tp, cmd, t_end, rep):
    """the box's sshd: the first command until it answers (SSH_UP_S) -> (exit, out, err) or None (rep["ssh"] says why)"""
    t_ssh, last = time.time(), ""
    while time.time() < t_end:
        try:
            r = tp.run(cmd, timeout=60)
            if r[0] == 0 or r[1].strip():                 # (ssh's own exit 255 with no output: not up yet)
                return r
            last = (r[2] or "").strip()[-200:]
        except cloudssh.TransportError as e:
            last = str(e)
        if time.time() - t_ssh > SSH_UP_S:
            break
        time.sleep(POLL_S)
    rep["ssh"] = f"the box's sshd did not answer within {SSH_UP_S} s ({last})"
    say(f"[probe] ssh: {rep['ssh']}")
    return None


def _hello(tp, t_end, t_ssh, rep, wait_s=None):
    """the box agent's hello, until its boot checks are done (at most wait_s after ssh answered: SSH_UP_S + BOOT_S)"""
    wait_s = SSH_UP_S + BOOT_S if wait_s is None else wait_s
    h = {}
    while time.time() < t_end:
        try:
            h = tp.ctl("hello", timeout=60)
        except cloudssh.TransportError as e:
            h = {"error": str(e)}
        if (h.get("booted") and h.get("selfkill") != "pending") or time.time() - t_ssh > wait_s:
            break
        time.sleep(POLL_S)
    rep["hello"] = {k: h.get(k) for k in ("vcpu", "ram_gb", "disk_free_gb", "nvenc", "booted", "selfkill", "image", "error",
                                          "affinity", "cpu_quota", "runpod_cpu_count", "mem_max_gb")}
    say("[probe] the box agent's hello: " + json.dumps(rep["hello"]))
    return h


def _probe_pod(prov, bid, o, row, ledger, rows, budget, deadline, runid, ssh_cls, t0, rep, mode="cpu", max_usd=MAX_USD):
    """steps 3 and 4 on the pod that exists -> rep, the report dict, filled AS IT GOES (an error half-way: the finally still reads
    the pod's real rate and what was found)"""
    rep["pod_id"] = bid
    t_end = deadline - MARGIN_S
    ssh = _wait_port(prov, bid, o, row, ledger, rows, budget, max_usd, deadline, t0, rep)
    if not ssh:
        rep["unknown2" if mode == "cpu" else "share"] = "not tested (no ssh to the pod)"
        return rep
    tp = ssh_cls(ssh[0], ssh[1], runid)
    t_ssh = time.time()
    if mode == "gpu":
        return _gpu_steps(tp, t_end, t_ssh, rep)
    # ---- CPU mode: the command + the box agent's hello, then unknown 2
    out = _first_answer(tp, CMD + "; " + EXTRA, t_end, rep)
    if not out:
        rep["unknown2"] = "not tested (no ssh to the box)"
        return rep
    rep["ssh_after_s"] = round(time.time() - t0)
    rep["cmd"] = {"exit": out[0], "out": out[1][-1500:], "err": out[2][-300:]}
    say(f"[probe] ssh root@{ssh[0]} -p {ssh[1]} '{CMD}' (+ the image's ffmpeg, cgroup limits, libx264) -> exit {out[0]}:")
    for line in out[1].strip().splitlines()[:20]:
        say(f"[probe]   {line}")
    try:
        sh = tp.run(SHARE_CMD, timeout=60)
        rep["share"] = parse_share(sh[1])
        say("[probe] the pod's CPU share: " + share_words(rep["share"]))
    except cloudssh.TransportError as e:
        rep["share"] = f"not read ({e})"
    _hello(tp, t_end, t_ssh, rep)
    try:
        rep["events_before"] = (tp.ctl("log", timeout=30).get("log") or "")[-1500:]
    except cloudssh.TransportError:
        pass
    # ---- unknown 2: the pod key's self-delete (bye -> the watchdog -> GraphQL podTerminate with the pod-scoped key)
    if time.time() > t_end - SELF_DELETE_S:
        rep["unknown2"] = "not tested (too close to the pod's deadline)"
        return rep
    try:
        tp.ctl("bye", timeout=30)
    except cloudssh.TransportError as e:
        rep["unknown2"] = f"not tested (bye did not reach the box: {e})"
        return rep
    t_bye = time.time()
    time.sleep(min(8.0, POLL_S * 2))
    try:
        rep["events_after"] = (tp.ctl("log", timeout=20).get("log") or "")[-1500:]
    except cloudssh.TransportError:
        rep["events_after"] = "(the box no longer answers - it may be gone already)"
    while time.time() - t_bye < SELF_DELETE_S:
        g = CP.retry(lambda: prov.get(bid), tries=3)
        if g.state == "gone" and not [x for x in prov.find(CP.PREFIX) if x.id == str(bid)]:
            rep["self_deleted"] = True
            rep["unknown2"] = f"YES - the pod deleted itself with its pod key {round(time.time() - t_bye)} s after bye"
            break
        rep["last_status"] = g.get("raw_status")
        time.sleep(POLL_S)
    else:
        rep["self_deleted"] = False
        rep["unknown2"] = (f"NO - still listed {SELF_DELETE_S} s after bye (last status {rep.get('last_status')}); the probe "
                           "deletes it itself")
    say(f"[probe] UNKNOWN 2 (the pod key's self-delete): {rep['unknown2']}")
    for k in ("events_before", "events_after"):
        if rep.get(k):
            say(f"[probe] the box's events ({'before' if k == 'events_before' else 'after'} bye):")
            for line in str(rep[k]).strip().splitlines()[-12:]:
                say(f"[probe]   {line}")
    return rep


def _gpu_steps(tp, t_end, t_ssh, rep):
    """GPU mode, step 4: the pod's real CPU share (SHARE_CMD), the box agent's hello, the libx264 scaling test (1 / 8 / 16 / 32
    threads) - the pod is deleted by the finally (the probe's own verified delete)"""
    out = _first_answer(tp, SHARE_CMD, t_end, rep)
    if not out:
        rep["share"] = "not read (no ssh to the box)"
        return rep
    rep["share"] = parse_share(out[1])
    say("[probe] the pod's CPU share: " + share_words(rep["share"]))
    _hello(tp, t_end, t_ssh, rep, wait_s=GPU_HELLO_S)     # (its NVENC test and self-check done before the timings - never long)
    tab = {}
    for n in X264_THREADS:
        if time.time() + X264_TIMEOUT_S > t_end:
            tab[str(n)] = {"skipped": "too close to the pod's deadline"}
            continue
        t1 = time.time()
        try:
            r = tp.run(x264_cmd(n), timeout=X264_TIMEOUT_S)
        except cloudssh.TransportError as e:
            tab[str(n)] = {"error": str(e)[:200]}
            continue
        x = parse_x264(r[1], time.time() - t1)
        x["fps"] = round(X264_FRAMES / x["wall_s"], 1) if x["wall_s"] > 0 else None
        tab[str(n)] = x
    rep["x264"] = {k: v for k, v in tab.items()}
    rep["x264_line"] = x264_words({k: v for k, v in tab.items() if "wall_s" in v})
    say(f"[probe] libx264 1080p preset medium, {X264_FRAMES} frames (testsrc2): {rep['x264_line']}")
    return rep


def _finish(prov, bid, label, row, o, ledger, rows, report, t0):
    """ALWAYS: the pod deleted (verified) unless it is gone already, the account's pods listed (read-only), the row closed -> True
    when NONE of the probe's pods remain. Signals are ignored meanwhile (a 2nd Ctrl+C never cuts the delete short)"""
    old = {}
    if threading.current_thread() is threading.main_thread():
        for s in ("SIGINT", "SIGTERM", "SIGBREAK"):
            if hasattr(signal, s):
                try:
                    old[s] = signal.signal(getattr(signal, s), signal.SIG_IGN)
                except (ValueError, OSError):
                    pass
    try:
        listed = True
        if not bid:                                       # a create that failed / was cut off: find it by its label (a pod just
            t_find, hits = time.time() + FIND_WAIT_S, []  # made can show up in the list late)
            while True:
                try:
                    hits = [b for b in CP.retry(lambda: prov.find(label), tries=3) if b.label == label]
                except CP.CloudError as e:
                    listed = False
                    say(f"[probe] could not list the pods ({e})")
                    break
                if hits or time.time() >= t_find:
                    break
                time.sleep(min(POLL_S, max(0.1, FIND_WAIT_S / 6)))
            if hits:
                bid = hits[0].id
                row["pod_id"] = bid
                say(f"[probe] found pod {bid} the failed create made - deleting it")
        deleted_by = "itself" if report.get("self_deleted") else None
        ok = listed
        if bid and not report.get("self_deleted"):
            ok = C.destroy_verified(prov, bid, label)
            deleted_by = "the probe" if ok else None
            say(f"[probe] the pod {bid} " + ("was deleted by the probe (verified)" if ok else "could NOT be confirmed deleted"))
        t_del = time.time()
        try:
            pods = prov.find(CP.PREFIX)                   # (read-only: the studio's pods of the account - only ever looked at)
            mine = [b for b in pods if (bid and b.id == str(bid)) or b.label == label]
            others = [b for b in pods if b not in mine]
        except CP.CloudError as e:
            mine, others = None, []
            say(f"[probe] could not list the account's pods ({e}) - check RunPod's console for {label}")
        if mine == []:
            say("[probe] the account's pods (read-only list): NONE of the probe's pods remain"
                + (f" ({len(others)} other studio pod(s) listed - not the probe's, never touched)" if others else ""))
        else:
            ok = False
            if mine:
                say(f"[probe] WARNING: the probe's pod is STILL LISTED ({[b.id for b in mine]}) - delete it in RunPod's console "
                    f"NOW (it also deletes itself by {time.strftime('%H:%M', time.localtime(C.parse_label(label)[2]))})")
        rate = float(report.get("real_usd_h") or o["usd_h"]) + float(o.get("disk_usd_h") or 0)
        found = {k: report.get(k) for k in ("unknown1", "unknown2", "share", "x264_line", "x264") if report.get(k) is not None}
        if bid:
            mins = (t_del - t0) / 60
            row.update(deleted_utc=utc(t_del) if ok else None, deleted_by=deleted_by, minutes=round(mins, 2),
                       est_cost_usd=round(math.ceil(rate * mins / 60 * 1000) / 1000, 3) if ok else row["est_cost_usd"],
                       real_usd_h=report.get("real_usd_h"), **found)
        elif ok:
            row.update(deleted_utc=utc(t_del), est_cost_usd=0.0, note="no pod was made (none listed with its label)")
        else:
            row.update(note="the create failed and the pods could not be listed - check RunPod's console for this label")
        write_ledger(ledger, rows)
        return ok
    finally:
        for s, h in old.items():
            try:
                signal.signal(getattr(signal, s), h if h is not None else signal.SIG_DFL)
            except (ValueError, OSError, TypeError):
                pass


def main(argv):
    ap = argparse.ArgumentParser(prog="tools/cloud_cpu_probe.py", description="the paid probes of RunPod pods (tester only)")
    ap.add_argument("--ledger", help="the money ledger (JSON list of rows): a row is written BEFORE the pod is created")
    ap.add_argument("--budget", type=float, default=BUDGET_USD, help="every row + this pod's worst case stays under it (USD)")
    ap.add_argument("--max-usd", type=float, default=MAX_USD, dest="max_usd", help="this run's own ceiling: the pod's worst case (USD)")
    ap.add_argument("--plan", action="store_true", help="read-only: the price list and the pod it would make - no pod")
    ap.add_argument("--gpu", help="GPU mode: pick | 16 | runpod:<GPU type> - a GPU pod rented only to read its real CPU share")
    a = ap.parse_args(argv)
    if not a.plan and not a.ledger:
        ap.print_usage()
        say("[probe] --ledger is required (the money rule: a row before every pod)")
        return 2
    if a.gpu is not None and gpu_pick([], a.gpu)[1].startswith("--gpu takes"):
        say(f"[probe] {gpu_pick([], a.gpu)[1]}")
        return 2
    if not (a.max_usd > 0 and math.isfinite(a.max_usd)) or not (a.budget > 0 and math.isfinite(a.budget)):
        say("[probe] --max-usd and --budget are dollar amounts above 0")
        return 2
    if not tester_on():
        say(f"[probe] STOPPED: tester only - set {SWITCH}=1 (.env or the environment) on the builder's PC")
        return 1
    if not CP.fake_on() and not cloudkeys.get("runpod"):
        say("[probe] STOPPED: no RunPod key in .env (RUNPOD_API_KEY) - nothing was rented")
        return 1
    rc, _row = probe(CP.get_provider("runpod"), a.ledger, budget=a.budget, plan_only=a.plan, gpu=a.gpu, max_usd=a.max_usd)
    return rc


if __name__ == "__main__":
    from studio.progress import live_output
    live_output()
    sys.exit(main(sys.argv[1:]))
