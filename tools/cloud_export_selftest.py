"""Cloud render (studio/cloud.py, cloudbox/ytabox.py, studio/cloudprov, studio/cloudssh.py, studio/cloudpack.py, studio/cloudkeys.py)
with the FAKE provider - no network (every non-loopback connection raises), no money, no real key (a SENTINEL key in a temp .env).

  .venv\\Scripts\\python.exe tools\\cloud_export_selftest.py        -> "ALL OK (N checks)" or every failed check (exit 1)
  CLOUD_ONLY=a,c  runs only those sections; CLOUD_KEEP=1 keeps the temp folders and the test projects

Synthetic projects projects/_cloudst_<x> with 3 PRE-BUILT parts (index.html with its root data-duration, unique clips per part, the
SAME font file in every part, a voice, GSAP, the HyperFrames scaffold, a render.log + media709/ that must stay home, and a junction
to a big folder that must never be followed). The fake box runs the REAL box agent (ytabox.py) whose renderer is an ffmpeg test
pattern of the exact frame count, so the PC's sha / frame checks, render_parts.join_and_qc and the ledger run on real files.

 A  providers against local stubs of RunPod (REST v2 + GraphQL prices) and Vast.ai: the key only in the Authorization header (never
    a URL / body / repr), Secure Cloud + 1 GPU + no volume, A100 / H100 / MIG never offered or requested, /account/ssh-keys never
    called, 400 -> NoCapacity, 402 -> NoMoney, 401 -> BadKey, 429 -> RateLimited(Retry-After), 5xx -> ProviderDown (v1's error
    form and v2's problem objects, their text scrubbed), 404 on get / destroy = gone, the label prefix on find; Vast's env string
    (spaces refused, -p 22:22)
 N  RunPod REST v2 (2026-11-16: RunPod retired REST v1 on 2026-11-15 - rest.runpod.io no longer resolves, the setup guide said
    "did not answer" to every member, bug mwjjlwrm): a fake v2 server in the shapes of docs.runpod.io/api-reference-v2 - check =
    GET /v2/pods?limit=1 (200 / 401 / 403 problem objects -> BadKey); create = ONE POST /v2/pods with exactly the nested body (name,
    image, cloud SECURE, gpu {id, count 1, minVcpuCountPerGpu 8, minRamPerGpu 24}, disk, ports [22/tcp], env strings - no v1 field,
    no mounts / queue / startSsh / CUDA filter) -> 201 + its id; 400 (v2's "could not be placed", no machine-readable code) -> taken
    "no free <GPU> at RunPod right now (RunPod: <detail>)", 402 / 403 (the rights + RunPod's detail) / 422 / 409 / 429 / 5xx ('no
    instances' words = taken) / 202 queued / a 2xx without an id; get = the bare Pod (runtime.ports 22/tcp or ssh.direct - never
    ssh.proxy, a private address or an http port; PROVISIONING / STARTING / RUNNING / EXITED / ERROR / TERMINATED, 404); find = the
    WRAPPED list page by page (the cursor URL-encoded), our prefix, TERMINATED dropped, v1's bare list still read, an answer it
    cannot read = ProviderDown (never "no pod"); destroy = the terminate action (204; 404 gone; refused -> DELETE /v2/pods/{id}),
    never stop, the id URL-quoted; a DNS failure on the REAL base (getaddrinfo stubbed, no connection opened) = "RunPod could not be
    reached ..." in the run, the setup guide and the quote - no stack trace; the key only ever in the Authorization header
 B  the whole run: quote -> run --yes -> 3 parts rendered -> downloaded to projects/<slug>_pK/out/part.mp4 (frames + sha) -> the box
    deleted (verified) BEFORE the join -> out/<slug>.mp4 joined + QC'd here; fonts uploaded once; the render lock / PC lock released
 C  every failure deletes the box (no box left in the fake registry, the locks released, a plain error in state.json): create 400 /
    402 / 401 / 429 / 500 / 500-that-made-a-box, boot stuck / error / exited / no NVENC / no ssh / host key / self-check failed,
    upload dropped at 50 % (resumed: < 1.1x the bytes), a damaged upload (sent again), the box's disk full, an NVENC failure (the part
    renders again on the box's CPU; enc.render_failed never called), a render failing twice (STOPPED), a wrong frame count, a
    download dropped (resumed) / damaged (again) / this PC's disk full, ssh calls that fail 3x in a row (retried: one network blip
    never ends a paid run - in hello AND mid-run), a download dropped 4x / 6x in a row and the provider's API down mid-render
    (both within the network grace), a long build + boot before the upload (the stall clock starts with it), the page's stop file,
    over the max price, the network's price over the max, a delete that fails 3x (still verified) and one that never lands
    (box_left - also after a page run's app.status done -> the sweep deletes it), a failed box whose delete is not confirmed (no
    2nd box, the red card, stop deletes it), stop deleting an EARLIER unconfirmed box, KeyboardInterrupt at every stage, while
    the create call is in flight (the box found by its label) and a 2nd one during the delete / the bye (the delete still lands);
    a run that stopped leaves its request "interrupted" under its STOPPED line (never "running")
 D  the PC DIES (the run's process killed hard mid-render): the box's own watchdog deletes it (heartbeat lost) through the stub with
    its BOX token; kill.sh (sh + curl, no Python) deletes a box at its deadline and on demand; the watchdog's NO_PC / DONE / deadline
    rules; a restarted box keeps its deadline. The crashed console run's REQUEST (2026-11-14: "running 70%" for hours): the page's
    poll alone (sync_disk) writes it down - interrupted, its Render video stage STOPPED (progress.json too), state.json crashed;
    `status` once the box deleted itself says deleted (the fake provider no longer lists it), never "deletes itself by HH:MM", and
    the card drops its "Delete the box now"; app.status check says the cloud render stopped (never "running": a dead run's render
    lock is fresh for 90 s); the resume runs the request again (the old stop line gone); a request that moved on to another step
    is never marked by an old run's crash
 P  a dead run is written down whoever looks first (review 2026-11-14): `stop` run BEFORE anything read state() (no page open)
    and the page's Stop in state()'s 8 s grace leave the request interrupted under its STOPPED line (never "running 70%" under a
    "stopped" card, its live box deleted too); a pid Windows gave to another program after a PC restart (that process started
    after the card's last write, the run's run.lock / render lock stale) is a dead run - Resume allowed - while a fresh run.lock
    (a clock set back) or the run's own older process (a PC that slept) still runs; the page's card of a dead run whose box
    deleted itself drops Delete it now + "deletes itself by HH:MM" on its next polls (GET /api/cloud asks the provider in the
    background, read-only) - and keeps them while the provider still lists the box
 W  the My videos card follows a page's cloud run live, to done: the page's scripts (comments taken out) poll My videos every 3 s
    (setInterval(refresh,3000) sat inside a // comment from 2026-11-04 to 2026-11-14: a card kept the step it had when the tab
    opened); the run (--finish, its sound pass left out) polled through GET /api/jobs/<id>'s own code (sync_disk + view): the
    card's stage, % and line are progress.json's at every poll, renting -> parts back -> downloading -> Finish, and at the end
    done with every stage done, the video, Finish = progress.json's QC line
 K  a RunPod box deletes itself through RunPod's GraphQL (2026-11-14: its REST API answered the pod-scoped RUNPOD_API_KEY 403 - a
    real box failed its self-check; two probe pods read and deleted themselves through GraphQL with it). urllib stubbed, a DUMMY
    key: the self-check = ONE POST of query pod(podId) - ok only for 2xx + no "errors" + its own id (errors at HTTP 200, another
    id, no pod, not JSON, 403, no answer = fail); the delete = mutation podTerminate - an "errors" body at HTTP 200 is a failure
    (asked again with back-off, podStop after the 3rd); already gone ONLY for a whole error message of the closed set at HTTP 2xx
    ("pod not found" / "pod <its own id> does not exist" / "this pod has already been terminated") - "Pod API key not found", "pod
    machine not found", another pod's id, no pod access, those words at 500 / 401, a 404 (podStop after the 3rd), the words only in
    extensions are NOT; a "gone" the box outlives (still running after its hour) -> podStop at once, never believed again; a full
    disk (the "killing" marker unwritable) still sends the delete; the key in no URL / body / events.log line (a GraphQL error
    echoing it is logged scrubbed). kill.sh the same with a stand-in curl / python3 / runpodctl / sleep (it never runs unless they
    ARE the stubs: no real call; the real loop without BOX_FAKE ended by the stand-in sleep), a pod id that is not letters / digits
    never sent
 R  the first real RunPod test (2026-11-14, the owner's account, nothing spent): the create body never has allowedCudaVersions (with
    it every create answered "no instances"; the box's NVENC test guards the driver - REST v2's gpu object neither); RunPod's 500
    "There are no instances currently available" (REST v1; REST v2's no-capacity 400: N) on create = NoCapacity "no free <GPU> at
    RunPod right now" (one POST), any other 5xx and that text on any other call
    stay ProviderDown; a run whose first offer answers it rents the next one AT ONCE (no find / list wait), every offer taken = a
    plain "quote again" line; a taken create is never one of the MAX_BOXES (billed) tries: every offer within the ceiling is asked
    (3 taken + a free 4th rents; 2 taken + a no-NVENC box + a free 4th rents), "every ... taken" only once all were asked, the
    MAX_CREATES cap says how many, MAX_BOXES still caps the billed boxes; the price list asks lowestPrice with 8 vCPU / 24 GB,
    the quote shows RunPod's stock; a create 403 names the rights; GraphQL API = Read/Write (never Read Only) everywhere a member
    or Claude reads the key's rights, and what it lets the key do (the whole RunPod account: keep it secret, delete it when
    unused); the setup guide's ALL SET says RunPod checks the pod right at the first run, a run's create 403 marks THAT key (key
    [ ] nographql - another key / a create that works clears it, the key itself never on disk); the comments on a no-NVENC box's
    bill (FAIL_BOX_S, never "~1 billed minute") and on who filters on CUDA (Vast.ai only)
 E  never pay twice: interrupt after part 2 is downloaded, resume -> parts 1-2 never uploaded / submitted / rendered again; the box's
    render count per signature is 1; a resume onto the SAME live box re-renders nothing (also when the provider's API blips then);
    its uploader's re-submit answered "cached" AFTER the main loop downloaded that part never sets it back to "rendered" (2026-11-22:
    the run waited for a part already here until its stall guard deleted the box, and the next resume paid to render it again);
    a downloaded part whose part.mp4 is gone or written over (a local render) is rendered and downloaded again by the resume, which
    ends done (2026-11-23: its kept "downloaded" row ended the run without it - the join failed after the box had rendered it);
    an earlier box near its deadline deleted BEFORE a new one; every part here + a live crashed box -> deleted; the price guard (no
    quote / an old quote / a price +20 % -> refused, nothing created; one +10 % from the CONFIRMED price; the run's ceiling = the
    quote's "never more than"); `quote` refuses a video that is not ready. The page's ceiling (review 2026-11-14): the price rose
    +7 % between the card and the click - the run starts (no new ask: the confirm box says up to +10 %), but quote.json "confirmed"
    and the card keep the "never more than" the confirm box SHOWED and the run's ceiling is that figure, never the re-quote's
    higher one (a page without it: the re-quote's figure scaled back to the price shown)
 V  Vast.ai's own lock (the unlock's review, 2026-11-14 - only RunPod had the real tests): the shipped module keeps it locked
    (VAST_UNLOCKED = False; a fresh process with no YTA_CLOUD_VAST_UNLOCK: RunPod only), the tester's switch opens it; Vast.ai at
    0.7x RunPod's price (the review's market): the quote, the page's card and the CLI's pick stay RunPod's (and the CLI's quote
    says with the price what starts without a new ask, above its "start it ONLY after ..." line - 2026-11-15); quote / run / setup
    with --provider vast or a vast: offer refuse ("Vast.ai is not open yet"), nothing quoted / rented / written; a Vast.ai key alone
    is no key (--check: the add-a-key line); the keys box's rows (a Vast.ai row only while its key is saved: open false, its note +
    Remove), a Vast.ai key refused (400 closed, .env untouched) while its remove works; GET /api/cloud's keys RunPod's only;
    ?provider=vast = RunPod's guide; the sweep still asks Vast.ai. The page (node): the provider picker hides Vast.ai, the guide
    stays on RunPod's steps with a saved Vast.ai key, the confirm box says what starts without a new ask and the POST sends the
    "never more than" it showed; the 4 RunPod-only strings + the 2 new ones in all 7 languages; What's new honest about the +10 %
    and Vast.ai. A confirmed run stays at its provider (Vast.ai opened by the tester's switch, cheaper): every fallback offer is
    the confirmed provider's, --provider runpod too, a mismatching --provider refuses, a RunPod "no instances" rents the next
    RunPod card - never a Vast.ai box
 M  the box WITHOUT a graphics card (a RunPod CPU pod - LOCKED, 2026-11-22; studio/cloud.py CPU_UNLOCKED / cpu_open): shipped
    locked - also in a fresh process - so a member sees nothing new: no CPU line in the quote or on the page's card, no CPU price
    call, `run --offer <a CPU offer>` and a run on an old tester's quote refuse. RunPod's CPU price: the REST v2 catalog
    (GET /v2/catalog/cpus?include=AVAILABILITY&product=POD&vcpuCount=16 / 32 - general purpose only, availability NONE dropped,
    per-vCPU price and RAM x the vCPU, never 4 / 8 / 64), a 403 there -> GraphQL cpuFlavors (implausible prices never believed),
    neither -> the marked CEILING; create = cpu {id, vcpuCount} INSTEAD of gpu (a 400 = no free box, taken). The tester's switch
    (cpu_on): the CPU box is an "or" line - never the pick, even cheaper AND faster, also with no GPU card free (no pick at all);
    libx264's figure (measured: 0.0247 s a frame) in the estimate, the deadline, the part time limit (BOX_PART_TIMEOUT_S) and its learned
    speed (per flavor + size, never a GPU's entry); BOX_VCPU / BOX_RAM_GB / BOX_KIND sent; the RAM's clip cap (16 / 64 GB and
    32 / 128 GB: 30, 16 / 32 GB: 11) reaches the build; hello() refuses "no NVENC" on a GPU box only; a whole fake run renders every
    part WITHOUT --gpu, the box sizes itself 3 parts at once; a fallback is the same kind and size (cpu3g-32 taken -> cpu5g-32,
    never a 16 or a GPU card; a GPU run never asks for CPU prices); the ceiling holds (a box billing above the price it was rented
    at - 5 % above too - is deleted at once, nothing rendered; one billing less is counted at its real rate). The page (node): the
    CPU line an "or" button after the GPU card's main one, its confirm box (no graphics card - it encodes on the processor, the
    same size, the ceiling); the 4 texts
    in all 7 languages. The probe (tools/cloud_cpu_probe.py, stubs): refused without YTA_CLOUD_CPU_UNLOCK=1 and over the budget;
    its ledger row written BEFORE the create; ONE smallest general-purpose pod (cpu 2 vCPU) with the studio's image and a 10-min
    deadline; ssh 'nproc; free -g; ffmpeg -version | head -1' + hello + bye; deleted in every case (its own self-delete, the
    probe's verified delete, no ssh, a Ctrl+C mid-create, a real rate over the budget); a pod not its own never touched.
    ROUND 2 (2026-11-23, after the real test): the switch is YTA_CLOUD_CPU_UNLOCK (environment and .env; round 1's
    YTA_CLOUD_CPU_TEST opens nothing - also in a fresh process and for the probe); libx264's MEASURED figure (0.019 x1.3 = 0.0247 s a
    frame, the box agent's the same) - join() on the real 32-vCPU run's parts (121.8 s / 1885 frames, 118.3 s / 2330) learns a
    capture factor inside (0.3, 4.0), never the floor (round 1's 0.0715 gave the floor); the stall guard never fires before the
    box's own part limit (one capture factor, learned x 0.3-4.0, 16 / 32 vCPU, also from an older box row); a box billing above its
    rented price: its history row, spent() and the card at the REAL rate, a box_left one's "never more than" up to its deadline at
    it, a ceiling-priced box with no rate shown deleted; a CPU run's words (taken: "every box without a graphics card of this size",
    the card's running / done titles and its resume button - 3 new texts in all 7 languages); every box's real CPU share (the box
    agent: affinity, the cgroup quota v2 / v1 / none, RUNPOD_CPU_COUNT out of /proc/1/environ ONLY, memory.max, the CPU model -
    each failing soft; vcpu() = the smallest, the quota rounded down, at least 1) in hello, the "box ready" line and the history
    row of a GPU box too (a fake GPU pod with a quota of 8 - no RunPod GPU create sends BOX_VCPU / BOX_RAM_GB: the box sizes
    itself, section Q - its queue renders 8 vCPU, the smallest; the planted pod key never reaches the PC); the probe's port wait counted from the create (a virtual clock: RUNNING at
    12 s, the port at 100 s = YES; no port = NO only 360 s after the create) and its GPU mode (--gpu pick / 16 / an id: the card,
    the row before the create, no size floor sent, the share + libx264 1 / 8 / 16 / 32 threads, deleted in the finally, --plan
    and --max-usd, the environ cut on the box gives digits only)
 Q  the GPU box's size + the upload in the quote (2026-11-28, findings 2 + 3 of the Cloud render test, video-time item 11 - a GPU pod
    may use 85 % of RunPod's vCPU for it, the pinned image sizes itself from the host; the release check timed a box shrunk to
    85 % of its pod slower): pod_size / gpu_box_env - NO BOX_VCPU / BOX_RAM_GB sent, the quote plans the pinned agent's own rule
    (the host's threads, the pod's GB as its memory.max: an A40-like 9 vCPU / 50 GB -> 46.6 GiB, an L40S-like 32 / 125 -> 116.4,
    RunPod's floor 8 / 24 - a price list without lowestPrice's minVcpu / minMemory - -> 22.4), said in the log; RunPod's price list asks those two (both -> the card's
    own size, never under the floor, garbage -> the floor; a GraphQL that refuses them -> the query as before at once, a 5xx
    answer -> the query as before that time only, a refused key / RunPod down raised as before); learned per card from this PC's
    last 3 pods (the smallest; an observation, not a bound: the list's size and the floor are the lower bounds; a quota one of
    them got is named), Vast.ai unchanged (no env); every card its own parts at once / Chrome workers / minutes (fewer parts
    than it could run = more workers each); the upload: none measured -> a marked 5 Mbit/s estimate (never 20), the slowest of the
    last 5 measured runs (6 Mbit/s used and named in ONE plain line; never under 0.01), the older running mean kept as a run; its
    bytes = what each part had to send (a put that broke part-way counts whole - never the sftp's own count), its seconds those
    parts' only; a no-history 75-min video at the default $3 maximum refused before any create with the reason (1.2 x its
    minutes), the least maximum that fits and the upload estimate a shorter cloud render measures; the share read over ssh
    (cloudssh.SHARE_SH on stdin to `sh -s`, the environ cut ON the box - digits only; parse_share: cgroup v2 / v1 / none / garbage,
    the quota rule = the box agent's; no environ, an unreadable one, a failing ssh: fail soft, the line says so) - ONE line per run,
    the history row, the card's next quote; the Chrome workers each part really ran (its render.log) -> the learned x (the 11-22
    A4000 parts: 1.04 with the old rule's 5 workers, ~1.67 with the 8 it ran; without them the estimate's own workers; a GPU card's
    x learned before the fix never reads under SERVER_X - remember_speed's "w"; the CPU box's x as before: its fewest workers) and
    when each part started on the box (its job.json - the script on a real sh prints what the fake box prints) -> the TIMED load
    (the release check's own parts on their real starts; parts the upload paced, a fluid model of the pinned agent: the next quote
    within a few % above its render where the start rule was 2 x too fast; a part downloaded again keeps no earlier start); the
    estimate's OWN minutes for a learned per-share x (multiplied back by its box's load) and the $3 maximum's deadline after it; the
    16+ vCPU "or" line - LOCKED as shipped (WIDE_UNLOCKED False: no 16+ price call, no line, a run on one refused by the console
    before the run and by the run itself) and opened by the tester's
    YTA_CLOUD_WIDE_UNLOCK=1 (wide_on): RunPod's same price list with the 16 / 64 floor, the RTX 3090 else the L40S, only when
    faster per video, never the pick, the page's main button never it, a run on it creates with minVcpuCountPerGpu 16 and falls
    back only to another 16+ box - a regular run never to one); whole fake
    runs: a floor-sized A40 run (nothing sent, its record 9 / 50 learned) then the learned one (46.6 GiB planned), a run whose
    share read and
    workers read both fail (one "could not be read" line, done, the record still learned, no workers), a crash + resume on the
    same box (one learned row per pod), an L40S-like run (3 parts at once x 8 planned, nothing sent); the planted pod key never on the PC; the
    page's upload line in all 7 languages; the CPU path unchanged
 O  a run refused before it owns the video (a live run of it: resume --yes; an orphan + another video's run) never deletes their
    keys, never marks their ledger, never writes over a live run's card; the sweep keeps the orphan's box
 X  the card says WHY it is not offered (2026-11-19, bug mwn1ggm8 - a Mac member saw no RunPod option at all): GET /api/cloud's
    edit_ready; an edit that is ready while a local render of it holds its lock -> not ready + edit_ready + that reason (the page
    draws the title + the why lines, never a silent hidden card); the lock gone -> ready again; an unfinished edit -> edit_ready false
 F  the key is never printed: the sentinel key (and its URL-quoted and base64 forms) in NO output, log, file under the projects /
    the fake boxes / the cloud home, subprocess argv or env, page answer; bugreport.scrub / the add-ons scan / app.jobs.log /
    cloudkeys.scrub hide it; a provider error that echoes it is scrubbed; the page API (GET mask only, no X-Studio -> 403, > 1 KB -> 413);
    the page's own start (POST with the shown price) runs to the end - the run never refuses itself on the card's "starting" state;
    Stop clicked right after Render (nothing rented); the confirmed price in quote.json; ?state=1; the sweep from the keys GET and
    the studio start; the finished video's warning card + need_key on the page; an environment-only key reaches the page's run
 G  pack rules + parity: junctions never followed, logs / media709 / tmp left out, an http or absolute path refused; _GPU_FAIL, the
    jobs / workers formulas and HyperFrames' version identical to render_parts / fastx; the image's package files pin 0.7.111
 H  the estimate: minutes and dollars never go down when the work grows; the cap is always >= the estimate; the pick rule; Vast's
    network both ways at the dearer rate; a failed box counted at FAIL_BOX_S; spent() with the network and the boxes left behind
 S  ... + the ssh argv: -F none, no agent / forwardings (ssh -G checks it), --finish's absolute path for the sound pass (B)
 L  the lock switch, BOTH states (locked 2026-11-13, UNLOCKED for every member since 2026-11-14 - the owner: "Yes, unlock it"):
    the SHIPPED module is unlocked (UNLOCKED = True - in this file and in a fresh process with no YTA_CLOUD_UNLOCK anywhere: GET
    /api/cloud, /api/cloudkeys and /api/cloudsetup say locked:false, the keys come back); a tester's leftover YTA_CLOUD_UNLOCK=0
    never locks it. LOCKED (cloud.UNLOCKED patched False - a future lock): the ONE switch + the tester's YTA_CLOUD_UNLOCK (.env
    first, then the environment); the page: the greyed "Render on a rented GPU" with its lock + "Coming soon", no keys box; GET
    /api/cloud locked (no quote, no price list), every quoting / renting / key-saving route 423 (nothing saved, rented or started);
    the CLI's run / resume / quote (also --detach, and a real `python -m studio.cloud ... quote` in its own process) refuse; stop +
    sweep + status still work while locked (a tester's box is always deletable); --check on a member's PC (no key) says the
    locked line, never a key / OpenSSH / image line; the setup guide locked: `python -m studio.cloud setup` refuses, GET
    /api/cloudsetup = {locked: true} - no key read, no call; this suite's children read a copy of this PC's .env without its
    YTA_CLOUD_UNLOCK lines (YTA_NETPROXY_ENV - a tester's =0 line never locks D's / F's runs on a locked module). The unlock
    itself: What's new: "cloud-render-unlocked" on top, only a newer major release above it (a NEW id - c43208c's 2026-11-13-cloud-render is marked seen by the
    members who updated then: the unlock entry is shown to them), HOME right under it, no "next update" wording, the Set up cloud
    render guide on HOME; no second copy in cloud.py (UNLOCK_NOTES gone); the editor-export / make-video skills, CLAUDE.md /
    AGENTS.md and .env.example say when to offer it and keep the money rules (make-video's step 5 says with the price what starts
    without a new ask - moved there from editor-export's Money rules, 2026-11-15)
 U  the setup guide (studio/cloudsetup.py, `python -m studio.cloud setup`, GET /api/cloudsetup): account / credit / key / ready,
    the balance and what is next for no key (no provider call), a refused key, offline, an unexpected error (plain words, no
    stack trace), $0 / $1.50 / $10, the balance not shown, a key that may not read it; the API's 30 s cache + Check again, only
    from the page; the key in no answer and no CLI line; the page: the guide INSIDE #cloudkeys above the key rows, RunPod's own
    pages in a new tab (noopener noreferrer), logical CSS + colour tokens, every text in all 7 languages, a message for each code;
    a key saved / removed while the guide's GET still asks the provider: the server never caches that GET's old-key answer
    (_SGEN), and the page (ckGuide run in node) runs the dropped fresh ask again once that GET is back. A balance read that failed
    (no answer / 429 / an unexpected error) is never ALL SET / "All set!" (ready [ ] with that code, next = ready, never cached
    30 s); the balance missing stays non-blocking. Vast.ai: no balance (as the real class), the no-key text never promises one.
    The ready step's own failures (no OpenSSH client, the image not published - the real checks under YTA_CLOUD_FAKE_LOCAL=1).
    RunPod's console links + its words (Credentials -> API Keys tab, GraphQL API / REST API, no Catalog), step 2 and the tip
    under the guide both "Auto-pay", French tu / Spanish "video" in the box; only a Vast.ai key saved: the page (node) asks
    provider=vast, hides RunPod's own steps, words Vast.ai, Paste keeps Vast.ai, a Vast.ai save never re-asks RunPod.
    (A: RunPod's balance = GraphQL myself.clientBalance against the stub; Vast.ai: not shown, no call.)
 T  a cloud file read while it is being written (2026-11-15: F failed once under heavy load - "the page's run: done, its box
    deleted (downloading: None)": state() had read {"state": "none"} for a moment mid-run). studio/cloud.py's reads of state.json
    that meet a write - Windows' PermissionError while _put's os.replace swaps the file in, or half a file - for the first 1-2
    reads: state(), the page's card (GET /api/cloud), app.status check and `status` still give the run's real state, the ledger
    (run.json) and quote.json their real content, and set_state keeps the card's other fields; the real race (a thread
    rewriting state.json through _put while state() is asked) never reads "none"; a missing state.json is still "none" at once
    (one read) and one that stays unreadable falls back the same within ~0.3 s. The speed file (.cloud_speed.json, review
    2026-11-15): a quote and a run's rent read it ONCE (never once per offer); one that does not parse (NUL bytes / empty after a
    power cut - only _put writes it, whole) gives the defaults at once, one read; one locked for its first read is still read
EVERY other section runs UNLOCKED, set explicitly (cloud.UNLOCKED patched True + YTA_CLOUD_UNLOCK=1 in this process and its
children - the shipped default is unlocked too, the switch keeps them unlocked on a re-locked module; netproxy's .env here and in
the children = this PC's .env minus its YTA_CLOUD_UNLOCK / YTA_CLOUD_VAST_UNLOCK lines, pc_env_copy); L locks and unlocks it
itself. Vast.ai runs as SHIPPED - locked (no YTA_CLOUD_VAST_UNLOCK in this process): only the blocks that test Vast.ai itself
open it with the tester's switch (vast_open). A run falls back only at its own provider, so the cases that need 4 offers within
the confirmed price + 10 % give the fake market's 3090 / 4090 RunPod prices inside it (FOUR_IN).
"""
import base64, glob, io, json, os, re, shutil, socket, subprocess, sys, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="cloud_selftest_")
SENTINEL = "rpa_SENTINELkey0123456789abcdefXYZ987654"      # the member's "key" - must appear NOWHERE but the temp .env
SENTINEL_V = "vastSENTINEL0123456789abcdef0123456789ab"
ENV = os.path.join(TMP, ".env")
with open(ENV, "w", encoding="utf-8") as _f:
    _f.write(f"# temp .env of the cloud selftest\nRUNPOD_API_KEY={SENTINEL}\nVAST_API_KEY={SENTINEL_V}\n")
for _k in ("RUNPOD_API_KEY", "VAST_API_KEY"):
    os.environ.pop(_k, None)
PC_ENV = os.path.join(ROOT, ".env")                           # this PC's own .env: read below, never written by this suite
NP_ENV = os.path.join(TMP, "netproxy_pc.env")                 # netproxy's .env here and in every child (YTA_NETPROXY_ENV)
_NOT_COPIED = re.compile(rb"\s*(?:export\s+)?(?:YTA_CLOUD_UNLOCK|YTA_CLOUD_VAST_UNLOCK|YTA_CLOUD_CPU_UNLOCK|YTA_CLOUD_CPU_TEST|"
                         rb"YTA_CLOUD_WIDE_UNLOCK|RUNPOD_API_KEY|VAST_API_KEY)\s*=")
os.environ.pop("YTA_CLOUD_VAST_UNLOCK", None)                 # Vast.ai as shipped (locked) - a tester's switch never leaks in
os.environ.pop("YTA_CLOUD_CPU_UNLOCK", None)                  # the box without a graphics card as shipped (locked) - the same (M)
os.environ.pop("YTA_CLOUD_CPU_TEST", None)                    # (round 1's name: opens nothing any more - M checks it)
os.environ.pop("YTA_CLOUD_WIDE_UNLOCK", None)                 # the 16+ vCPU GPU box as shipped (locked) - the same (Q)


def pc_env_copy(src, dst):
    """netproxy's .env for this process AND its children (D's `python -m studio.cloud <slug> run`, F's page start through the API's
    Popen): this PC's .env line for line - its switches (YTA_NO_NVENC, YTA_HWENC ...) still count - WITHOUT its YTA_CLOUD_UNLOCK
    lines (a tester's YTA_CLOUD_UNLOCK=0 or empty line beats the environment's 1 and locked those runs: 'no box rendering'), its
    YTA_CLOUD_VAST_UNLOCK lines (Vast.ai as shipped; vast_open sets the switch in the environment), its YTA_CLOUD_CPU_UNLOCK lines
    (+ round 1's YTA_CLOUD_CPU_TEST: the box without a graphics card as shipped - locked; cpu_on sets it in the environment), its
    YTA_CLOUD_WIDE_UNLOCK lines (the 16+ vCPU GPU box as shipped - locked; wide_on sets it) and without the cloud keys
    (this suite's own are in ENV). Deleted at the end, also with CLOUD_KEEP"""
    try:
        lines = open(src, "rb").read().splitlines()
    except OSError:
        lines = []
    with open(dst, "wb") as f:
        f.write(b"".join(ln + b"\n" for ln in lines if not _NOT_COPIED.match(ln)))


pc_env_copy(PC_ENV, NP_ENV)
os.environ.update(YTA_CLOUDKEYS_ENV=ENV, YTA_NETPROXY_ENV=NP_ENV, YTA_CLOUD_FAKE="1", YTA_CLOUD_FAKE_DIR=os.path.join(TMP, "fake"),
                  YTA_CLOUD_HOME=os.path.join(TMP, "home"), YTA_CLOUD_POLL_S="0.3", YTA_CLOUD_READY_S="6",
                  YTA_CLOUD_DESTROY_WAIT_S="2", YTA_CLOUD_BACKOFF_S="0.05", YTA_CLOUD_NO_PROGRESS_S="60", YTA_CLOUD_SSH_UP_S="1", YTA_CLOUD_CTL_GRACE_S="3",
                  YTA_CLOUD_FIND_WAIT_S="0.3",
                  BOX_TICK_S="0.3", BOX_FAKE_RENDER="1", PYTHONIOENCODING="utf-8",
                  YTA_CLOUD_UNLOCK="1",            # every section but L tests it unlocked, also on a re-locked module (L: both)
                  YTA_CLOUD_SPEED_FILE=os.path.join(TMP, "cloud_speed.json"))
os.makedirs(os.environ["YTA_CLOUD_FAKE_DIR"], exist_ok=True)

# ------------------------------------------------------------------ no network: only loopback
_real_connect = socket.socket.connect


def _guard(self, addr):
    host = addr[0] if isinstance(addr, tuple) else str(addr)
    if host not in ("127.0.0.1", "::1", "localhost"):
        raise OSError(f"cloud selftest: network call to {host!r} blocked")
    return _real_connect(self, addr)


socket.socket.connect = _guard

from studio import cloud as C  # noqa: E402
from studio import cloudkeys as CK  # noqa: E402
from studio import cloudpack as PK  # noqa: E402
from studio import cloudssh as SSH  # noqa: E402
from studio import cloudprov as CP  # noqa: E402
from studio.cloudprov import fake as FK  # noqa: E402
from studio import render_parts as RP  # noqa: E402

C.UNLOCKED = True                                             # (in this process even when this PC's .env says YTA_CLOUD_UNLOCK=0)
# four RunPod cards within the confirmed price + 10 % (the pick, the A5000 at $0.27/h: up to $0.297/h): a run falls back only at
# the confirmed offer's provider (the unlock's review, 2026-11-14), and the fake market has two such cards at RunPod's real prices
FOUR_IN = {"RTX 3090": 0.29, "RTX 4090": 0.29}
N, BAD = [0], []


class vast_open:
    """`with vast_open():` - Vast.ai opened for that block by the TESTER's switch (YTA_CLOUD_VAST_UNLOCK=1 in the environment, as
    on the builder's PC for its paid test); the module keeps its shipped VAST_UNLOCKED = False. on=False: locked for the block"""

    def __init__(self, on=True):
        self.on = on

    def __enter__(self):
        self.old = os.environ.get("YTA_CLOUD_VAST_UNLOCK")
        if self.on:
            os.environ["YTA_CLOUD_VAST_UNLOCK"] = "1"
        else:
            os.environ.pop("YTA_CLOUD_VAST_UNLOCK", None)
        return self

    def __exit__(self, *a):
        if self.old is None:
            os.environ.pop("YTA_CLOUD_VAST_UNLOCK", None)
        else:
            os.environ["YTA_CLOUD_VAST_UNLOCK"] = self.old


class cpu_on(vast_open):
    """`with cpu_on():` - the box without a graphics card opened for that block by the TESTER's switch (YTA_CLOUD_CPU_UNLOCK=1 in the
    environment, as on the builder's PC for its paid probes); the module keeps its shipped CPU_UNLOCKED = False. on=False: locked"""
    NAME = "YTA_CLOUD_CPU_UNLOCK"

    def __enter__(self):
        self.old = os.environ.get(self.NAME)
        if self.on:
            os.environ[self.NAME] = "1"
        else:
            os.environ.pop(self.NAME, None)
        return self

    def __exit__(self, *a):
        if self.old is None:
            os.environ.pop(self.NAME, None)
        else:
            os.environ[self.NAME] = self.old


class wide_on(cpu_on):
    """`with wide_on():` - the 16+ vCPU GPU box (video-time item 11) opened for that block by the TESTER's switch
    (YTA_CLOUD_WIDE_UNLOCK=1 in the environment, as on the builder's PC for its paid check); the module keeps its shipped
    WIDE_UNLOCKED = False. on=False: locked"""
    NAME = "YTA_CLOUD_WIDE_UNLOCK"


ONLY = set(filter(None, os.environ.get("CLOUD_ONLY", "").lower().split(",")))
OUT = io.StringIO()                                           # everything the runs print (scanned for the key in F)


def ok(cond, what):
    N[0] += 1
    if cond:
        print(f"  ok  {what}")
    else:
        BAD.append(what)
        print(f"  XX  {what}")
    return bool(cond)


def section(name, title):
    print(f"\n{name}. {title}")
    return not ONLY or name.lower() in ONLY


class Tee(io.TextIOBase):
    def __init__(self, a, b):
        self.a, self.b = a, b

    def write(self, s):
        self.a.write(s)
        self.b.write(s)
        return len(s)

    def flush(self):
        self.a.flush()


sys.stdout = Tee(sys.__stdout__, OUT)

# ------------------------------------------------------------------ the synthetic projects
PROJ = os.path.join(ROOT, "projects")
BIG = os.path.join(TMP, "big_folder")                         # what a junction points at: must never be packed
os.makedirs(BIG, exist_ok=True)
with open(os.path.join(BIG, "huge.bin"), "wb") as _f:
    _f.write(os.urandom(256 * 1024))
FONT = os.urandom(300 * 1024)                                 # the SAME font in every part: uploaded once
LENS = (2.0, 1.5, 1.0)                                        # seconds per part -> 60 / 45 / 30 frames
MADE = []


def _junction(link, target):
    if os.name == "nt":
        subprocess.run(["cmd", "/c", "mklink", "/J", link, target], capture_output=True)
    else:
        os.symlink(target, link)


def make_project(slug, lens=LENS):
    """projects/<slug> (an edit) + projects/<slug>_pK/hf (built parts) - like build_parts + premix + localize left them"""
    for d in [os.path.join(PROJ, slug)] + glob.glob(os.path.join(PROJ, glob.escape(slug) + "_p*")):
        _rm(d)
    p = os.path.join(PROJ, slug)
    os.makedirs(os.path.join(p, "media"), exist_ok=True)
    MADE.append(slug)
    t, shots = 0.0, []
    for i, ln in enumerate(lens):
        shots.append({"id": i + 1, "start": round(t, 3), "kind": "card", "text": f"part {i + 1}"})
        t += ln
    total = sum(lens) - 0.4
    json.dump({"shots": shots, "title": "cloud selftest"}, open(os.path.join(p, "plan.json"), "w"))
    json.dump({"duration": total, "audio": os.path.join(p, "voice.mp3"), "words": []}, open(os.path.join(p, "words.json"), "w"))
    json.dump({}, open(os.path.join(p, "sources.json"), "w"))
    json.dump({"options": {"sfx": False, "runner": "claude"}}, open(os.path.join(p, "job.json"), "w"))
    json.dump({"parts": len(lens)}, open(os.path.join(p, "parts.json"), "w"))
    for k, ln in enumerate(lens, 1):
        part = os.path.join(PROJ, f"{slug}_p{k}")
        hf = os.path.join(part, "hf")
        for sub in ("media", "fonts", "audio", "media709"):
            os.makedirs(os.path.join(hf, sub), exist_ok=True)
        if not os.path.exists(os.path.join(part, "media")):
            _junction(os.path.join(part, "media"), os.path.join(p, "media"))
        _junction(os.path.join(hf, "linked"), BIG)            # a junction INSIDE hf/: never followed
        with open(os.path.join(hf, "index.html"), "w", encoding="utf-8") as f:
            f.write(f'<!doctype html><html><head><script src="gsap-3.14.2-gsap.min.js"></script><style>@font-face{{font-family:x;'
                    f'src:url(\'fonts/inter.woff2\')}}</style></head><body><svg xmlns="http://www.w3.org/2000/svg"></svg>'
                    f'<div id="root" data-composition-id="main" data-start="0" data-duration="{ln:.3f}" data-width="1920" '
                    f'data-height="1080"><video src="media/s{k}.mp4"></video></div></body></html>')
        open(os.path.join(hf, "media", f"s{k}.mp4"), "wb").write(os.urandom(400 * 1024 + k))
        open(os.path.join(hf, "fonts", "inter.woff2"), "wb").write(FONT)
        open(os.path.join(hf, "audio", "voice.mp3"), "wb").write(os.urandom(20 * 1024))
        open(os.path.join(hf, "gsap-3.14.2-gsap.min.js"), "w").write("/* gsap */")
        for n in ("hyperframes.json", "meta.json", "package.json"):
            shutil.copy(os.path.join(ROOT, "studio", "hf_scaffold", n), hf)
        open(os.path.join(hf, "render.log"), "w").write("a local render's log")
        open(os.path.join(hf, "media709", "x.mov"), "wb").write(b"fast export only")
        open(os.path.join(hf, "junk.tmp"), "wb").write(b"tmp")
    return slug


def _rm(d):
    """remove a test folder WITHOUT following its junctions (rmtree on Windows would delete the junction target's files)"""
    if not os.path.lexists(d):
        return
    for root, dirs, files in os.walk(d, topdown=True):
        for x in list(dirs):
            q = os.path.join(root, x)
            if os.path.islink(q) or _isjunction(q):
                if os.name == "nt":
                    os.rmdir(q)
                else:
                    os.unlink(q)
                dirs.remove(x)
    shutil.rmtree(d, ignore_errors=True)


def _isjunction(p):
    try:
        return bool(os.lstat(p).st_file_attributes & 0x400)
    except (OSError, AttributeError):
        return False


def reset_fake(faults=None):
    """a fresh fake world: every box of the last test killed, an empty registry, these faults"""
    d = os.environ["YTA_CLOUD_FAKE_DIR"]
    for b in FK.registry().get("boxes", {}).values():
        FK.kill_box_procs(b)
    time.sleep(0.3)
    FK.rmtree(os.path.join(d, "boxes"))
    for n in ("registry.json", "faults.json", "stub_seen.jsonl"):     # (box ids restart at fk1 in every fresh world: an old
        try:                                                            # world's calls for "fk1" must not count for the new one)
            os.remove(os.path.join(d, n))
        except OSError:
            pass
    if faults:
        FK._put(os.path.join(d, "faults.json"), faults)


def fresh(slug):
    """the run's own files out (ledger, quote, state, downloaded parts) - the built parts stay"""
    shutil.rmtree(os.path.join(PROJ, slug, "out"), ignore_errors=True)
    for f in ("progress.json", "render.log", "job.log"):
        try:
            os.remove(os.path.join(PROJ, slug, f))
        except OSError:
            pass
    json.dump({"steps": {"linecheck": {"pct": 100}}}, open(os.path.join(PROJ, slug, "progress.json"), "w"))   # the line check done
    for k in range(1, 6):
        shutil.rmtree(os.path.join(PROJ, f"{slug}_p{k}", "out"), ignore_errors=True)


def live_boxes():
    return [b for b in FK.registry().get("boxes", {}).values() if b.get("state") != "gone"]


def wait_for(cond, timeout=20, step=0.2):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if cond():
            return True
        time.sleep(step)
    return bool(cond())


def do_run(slug, **kw):
    """quote (fresh) + run --yes in this process (the parts pre-built: no hf_build)"""
    os.environ["YTA_CLOUD_TEST_PREBUILT"] = "1"
    if kw.pop("quote", True):
        C.quote(slug)
    kw.setdefault("yes", True)
    kw.setdefault("check", False)
    return C.run(slug, **kw)


def locks_free(slug):
    return not RP.render_locks(slug) and not os.path.exists(os.path.join(SSH.home(), "run.lock"))


def st(slug):
    return C._j(C.state_path(slug), {}) or {}


# ================================================================== B: the whole run
def test_b():
    if not section("B", "the whole run: quote -> run -> parts back -> the box deleted -> join + QC here"):
        return
    slug = make_project("_cloudst_b")
    fresh(slug)
    reset_fake()
    q = C.quote(slug)
    ok(q["offers"] and q["pick"], f"a quote: {len(q['offers'])} offers, the pick {q['pick']}")
    ok(all("A100" not in o["gpu"] for o in q["offers"]), "the A100 (no NVENC) is never offered")
    ok(all(o["cap_usd"] >= o["usd"] and o["worst_usd"] >= o["cap_usd"] for o in q["offers"]), "each offer's cap >= its estimate")
    t0 = time.time()
    r = do_run(slug, quote=False, offer_id=q["pick"])
    ok(r is True, f"run -> True ({time.time() - t0:.1f} s)")
    s = st(slug)
    ok(s.get("state") == "done", f"state.json: done ({s.get('state')}: {s.get('error')})")
    for k, ln in enumerate(LENS, 1):
        p = os.path.join(PROJ, f"{slug}_p{k}", "out", "part.mp4")
        n = C.PR_nframes(p) if hasattr(C, "PR_nframes") else _nframes(p)
        ok(n == round(ln * 30), f"part {k}: projects/{slug}_p{k}/out/part.mp4 with {n} frames ({round(ln * 30)} expected)")
        ok(not os.path.exists(p + ".cloud.part"), f"part {k}: no download leftover")
    final = os.path.join(PROJ, slug, "out", f"{slug}.mp4")
    ok(os.path.isfile(final) and _nframes(final) == sum(round(x * 30) for x in LENS), f"joined here: out/{slug}.mp4 ({_nframes(final)} frames)")
    reg = FK.registry()
    boxes = list(reg["boxes"].values())
    ok(len(boxes) == 1 and boxes[0]["state"] == "gone" and boxes[0]["by"] == "pc", "ONE box, deleted by the PC")
    dtime = boxes[0]["destroyed"] or 0
    ok(dtime and dtime <= os.path.getmtime(final), "the box was deleted BEFORE the join (the join never bills)")
    ok(boxes[0].get("volume") == 0 and not any(c["op"].startswith("stop") for c in reg["calls"]), "no volume, never a 'stop'")
    lg = C.ledger(slug)
    ok(all(v["state"] == "downloaded" for v in lg["parts"].values()), "the ledger: every part downloaded")
    ok((lg.get("box") or {}).get("destroyed"), "the ledger: the box deleted")
    font_sha = PK._sha(os.path.join(PROJ, f"{slug}_p1", "hf", "fonts", "inter.woff2"))
    blobs = os.listdir(os.path.join(boxes[0]["work"], "blobs"))
    ok(font_sha in blobs, "the font reached the box")
    ups = [l for l in open(os.path.join(boxes[0]["work"], "events.log"), encoding="utf-8")] if os.path.exists(os.path.join(boxes[0]["work"], "events.log")) else []
    ok(any("queued" in l for l in ups), "the box queued the parts")
    rn = FK.renders()
    ok(len(rn) == 3 and len({x[1] for x in rn}) == 3, f"3 renders, one per part ({len(rn)})")
    ok(all(x[3] for x in rn), "every part rendered with --gpu (NVENC ok)")
    ok(locks_free(slug), "the render lock and the PC lock are released")
    ok(not os.path.isdir(SSH.run_dir(lg["runid"])), "the run's ssh keys are deleted (the box is gone)")
    ok("linked" not in json.dumps(lg) and not any("huge" in f for f in blobs), "the junction inside hf/ was never followed")
    # --finish (every page run): the sound pass must get the joined video's ABSOLUTE path - it runs with cwd=ROOT and uses the path as
    # given ("out/<slug>.mp4" was ROOT/out/..., no such file: no page cloud render ever got its sound pass)
    calls, real_run = [], subprocess.run

    def spy_run(cmd, *a, **k):
        calls.append(list(cmd))
        return subprocess.CompletedProcess(cmd, 0)
    subprocess.run = spy_run
    try:
        C.finish_video(slug)
    finally:
        subprocess.run = real_run
    sd = next((x for x in calls if "studio.sounddesign" in x), [])
    vid = sd[5] if len(sd) > 5 else ""
    ok(os.path.isabs(vid) and os.path.isfile(vid), f"--finish: the sound pass gets the joined video's absolute path ({vid})")


def _nframes(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets",
                        "-of", "csv=p=0", p], capture_output=True, text=True)
    m = re.match(r"\s*(\d+)", r.stdout or "")
    return int(m.group(1)) if m else 0


# ================================================================== G: pack rules + parity
def test_g():
    if not section("G", "pack rules + parity with render_parts"):
        return
    slug = make_project("_cloudst_g")
    fresh(slug)
    sig, files, frames = PK.signature(slug, 1)
    rels = [r for r, _, _ in files]
    ok(frames == 60, f"part 1: {frames} frames from its root data-duration")
    ok("index.html" in rels and "fonts/inter.woff2" in rels and "media/s1.mp4" in rels and "hyperframes.json" in rels,
       "packed: the page, its media, fonts, the scaffold")
    ok(not any(r.startswith(("linked", "media709")) or r in ("render.log", "junk.tmp") for r in rels),
       "left out: the junction, media709/, render.log, *.tmp")
    ok(PK.signature(slug, 1)[0] == sig, "the same built part -> the same signature")
    hf = PK.hf_dir(slug, 2)
    html = open(os.path.join(hf, "index.html"), encoding="utf-8").read()
    for bad in ('<script src="https://cdn.jsdelivr.net/npm/gsap@3/dist/gsap.min.js"></script>', '<video src="C:\\Users\\x\\a.mp4">',
                "<style>@font-face{src:url('/Users/x/f.woff2')}</style>", '<img src="file:///tmp/x.png">'):
        open(os.path.join(hf, "index.html"), "w", encoding="utf-8").write(html.replace("</body>", bad + "</body>"))
        try:
            PK.signature(slug, 2)
            ok(False, f"refused: {bad[:50]}")
        except PK.PackRefused:
            ok(True, f"refused: {bad[:50]}")
    open(os.path.join(hf, "index.html"), "w", encoding="utf-8").write(html)
    import importlib.util
    spec = importlib.util.spec_from_file_location("ytabox_p", os.path.join(ROOT, "cloudbox", "ytabox.py"))
    YB = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(YB)
    ok(YB._GPU_FAIL.pattern == RP._GPU_FAIL.pattern, "the box's _GPU_FAIL = render_parts._GPU_FAIL")
    real_cpu, real_ram = os.cpu_count, RP._ram_gb
    good = True
    os.environ.pop("YTA_RENDER_WORKERS", None)
    try:
        for cpu in (4, 8, 9, 12, 16, 24, 32, 48):
            for ram in (16, 24, 32, 64, 128):
                os.cpu_count = lambda c=cpu: c
                RP._ram_gb = lambda r=ram: float(r)
                RP._RAM.clear()
                RP._RAM["gb"] = float(ram)
                j = RP.auto_jobs()
                w = RP._workers(j)
                if not (j == YB.auto_jobs(cpu, ram) == C.auto_jobs(cpu, ram) and w == YB.workers(j, cpu, ram) == C.box_workers(j, cpu, ram)):
                    good = False
                    print("   mismatch", cpu, ram, j, w, YB.auto_jobs(cpu, ram), YB.workers(j, cpu, ram))
    finally:
        os.cpu_count, RP._ram_gb = real_cpu, real_ram
        RP._RAM.clear()
    ok(good, "parts at once + Chrome workers: the box = studio.cloud = render_parts on 40 vCPU / RAM pairs")
    from studio import fastx as FX
    pkg = json.load(open(os.path.join(ROOT, "package.json"), encoding="utf-8"))
    dock = open(os.path.join(ROOT, "cloudbox", "Dockerfile"), encoding="utf-8").read()
    ok(pkg["dependencies"]["hyperframes"] == FX.HF_VERSION and f"HF_VERSION={FX.HF_VERSION}" in dock,
       f"HyperFrames {FX.HF_VERSION}: package.json (the image's npm ci) = fastx = the Dockerfile")
    lock = json.load(open(os.path.join(ROOT, "package-lock.json"), encoding="utf-8"))
    ok((lock.get("packages", {}).get("node_modules/hyperframes") or {}).get("version") == FX.HF_VERSION, "package-lock.json pins it too")
    ok("COPY package.json package-lock.json" in dock and "npm ci" in dock, "the image installs from the lock file (npm ci)")
    for f in ("entry.sh", "kill.sh", "sshd_config", "ytabox.py"):
        ok(b"\r\n" not in open(os.path.join(ROOT, "cloudbox", f), "rb").read(), f"cloudbox/{f} has LF line ends")
    ent = open(os.path.join(ROOT, "cloudbox", "entry.sh"), encoding="utf-8").read()
    ok(ent.index("kill.sh loop") < ent.index("/usr/sbin/sshd") and ent.index("watchdog") < ent.index("/usr/sbin/sshd"),
       "entry.sh arms the deadline + the watchdog BEFORE sshd")
    r = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "cloudbox", "ytabox.py"), "selftest"], capture_output=True, text=True)
    ok(r.returncode == 0, f"ytabox.py selftest ({r.stdout.strip()})")
    src = open(os.path.join(ROOT, "cloudbox", "ytabox.py"), encoding="utf-8").read()
    ok("yta_license" not in src.split('"""', 2)[2] and "from studio" not in src and "import studio" not in src,
       "the box agent never imports studio code (no licence check, no device slot on the box)")


# ================================================================== A: providers against local stubs
def rp_pod(pid, name, status, runtime=None, direct=None, cost=0.27, **kw):
    """a RunPod REST v2 Pod object with every field get-a-pod / list-pods call required (https://docs.runpod.io/api-reference-v2/
    pods/get-a-pod: id, name, status, actions, image, args, disk, mounts, ports, env, registry, cloud, dataCenterId, cudaVersion,
    ssh {proxy, direct}, template, cost, locked, runtime, createdAt, startedAt, globalNetworking) - ssh.proxy is RunPod's own
    ssh.runpod.io (never ours)"""
    acts = {"RUNNING": ["stop", "restart", "terminate"], "EXITED": ["start", "terminate"], "ERROR": ["start", "terminate"],
            "PROVISIONING": ["stop", "terminate"], "STARTING": ["stop", "terminate"]}.get(status, [])
    d = {"id": pid, "name": name, "status": status, "actions": acts, "image": "ghcr.io/x/yta-render@sha256:" + "a" * 64, "args": "",
         "disk": 50, "mounts": {}, "ports": ["22/tcp"], "env": {"BOX_PROVIDER": "runpod"}, "registry": None, "cloud": "SECURE",
         "dataCenterId": "US-KS-2", "cudaVersion": "12.8",
         "ssh": {"proxy": {"host": "ssh.runpod.io", "port": 22, "username": f"{pid}-64411eb2", "command": f"ssh {pid}-64411eb2@ssh.runpod.io"},
                 "direct": direct},
         "gpu": {"id": "NVIDIA RTX A5000", "count": 1, "vcpuCount": 9, "memory": 24}, "template": None, "cost": cost, "locked": False,
         "runtime": runtime, "createdAt": "2026-11-16T18:00:00Z", "startedAt": "2026-11-16T18:01:00Z" if runtime else None,
         "globalNetworking": {"enabled": False}}
    d.update(kw)
    return d


def rp_run(ip="1.2.3.4", public=10341, private=22, typ="tcp"):
    """a running pod's runtime (get-a-pod: uptime, gpus, cpu, memory, ports [{private, public, type, ip}])"""
    return {"uptime": 42, "gpus": [{"util": 0, "memoryUtil": 1}], "cpu": {"util": 3}, "memory": {"util": 4},
            "ports": [{"private": private, "public": public, "type": typ, "ip": ip}]}


def rp_problem(status, title, detail, errors=None):
    """a REST v2 error: RFC 9457 problem+json - title, status, detail (required), errors (optional) (migrate-from-v1)"""
    d = {"title": title, "status": status, "detail": detail}
    if errors is not None:
        d["errors"] = errors
    return d


class _Api(BaseHTTPRequestHandler):
    log = []
    plan = []                                                # [(status, body, headers)] answered in order, else the default

    def log_message(self, *a):
        pass

    def _go(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n).decode() if n else ""
        _Api.log.append({"m": self.command, "path": self.path, "auth": self.headers.get("Authorization"), "body": body})
        if _Api.plan:
            code, data, hdr = _Api.plan.pop(0)
        else:
            code, data = self.default(body)
            hdr = {}
        raw = b"" if data is None or code == 204 else json.dumps(data).encode()   # (204 / None: no body at all)
        self.send_response(code)
        for k, v in hdr.items():
            self.send_header(k, v)
        if raw:
            prob = code >= 400 and isinstance(data, dict) and "title" in data and "detail" in data
            self.send_header("Content-Type", "application/problem+json" if prob else "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        if raw:
            self.wfile.write(raw)

    do_GET = do_POST = do_PUT = do_DELETE = do_PATCH = _go

    def default(self, body=""):
        """(status, body) when no plan entry is left: RunPod REST v2 + GraphQL, Vast.ai"""
        p, m = self.path.split("?", 1)[0], self.command
        lp = lambda price, stock: {"uninterruptablePrice": price, "stockStatus": stock}
        if p.endswith("/graphql"):
            return 200, {"data": {"gpuTypes": [
                {"id": "NVIDIA RTX A5000", "displayName": "RTX A5000", "securePrice": 0.27, "lowestPrice": lp(0.27, "High")},
                {"id": "NVIDIA A100 80GB PCIe", "displayName": "A100 PCIe", "securePrice": 1.19, "lowestPrice": lp(1.19, "High")},
                {"id": "NVIDIA H100 PCIe", "displayName": "H100 PCIe", "securePrice": 1.99, "lowestPrice": lp(1.99, "High")},
                {"id": "NVIDIA RTX PRO 6000 Blackwell Server Edition MIG 1g.24gb", "displayName": "PRO 6000 MIG 24GB", "securePrice": 0.2,
                 "lowestPrice": lp(0.2, "High")},
                {"id": "NVIDIA GeForce RTX 4090", "displayName": "RTX 4090", "securePrice": 0.69, "lowestPrice": lp(0.69, "Low")},
                {"id": "NVIDIA L4", "displayName": "L4", "securePrice": 0.43, "lowestPrice": lp(None, None)}]}}
        # RunPod REST v2 (https://docs.runpod.io/api-reference-v2/pods/...): create 201 + the Pod, list WRAPPED + pagination, get =
        # the bare Pod, the terminate action and DELETE = 204 without a body
        if p.endswith("/v2/pods") and m == "POST":
            try:
                nm = json.loads(body or "{}").get("name") or "?"
            except (ValueError, AttributeError):
                nm = "?"
            return 201, rp_pod("pod123", nm, "PROVISIONING")
        if p.endswith("/v2/pods") and m == "GET":
            return 200, {"pods": [rp_pod("pod123", "ytacloud-aaaaaaaa-bbbbbb-1999999999", "RUNNING"),
                                  rp_pod("pod9", "my own pod", "RUNNING")],
                         "pagination": {"nextCursor": None, "hasNextPage": False}}
        if re.search(r"/v2/pods/[^/]+/action$", p) and m == "POST":
            return 204, None
        if re.search(r"/v2/pods/[^/]+$", p) and m == "DELETE":
            return 204, None
        if re.search(r"/v2/pods/[^/]+$", p) and m == "GET":
            return 200, rp_pod(p.rsplit("/", 1)[1], "ytacloud-x", "RUNNING", runtime=rp_run(),
                               direct={"host": "1.2.3.4", "port": 10341, "username": "root", "command": "ssh root@1.2.3.4 -p 10341"})
        if "/bundles" in p:
            return 200, {"offers": [{"id": 11, "gpu_name": "RTX 3090", "num_gpus": 1, "dph_total": 0.31, "cpu_cores_effective": 16, "cpu_ram": 64000,
                                     "inet_up_cost": 0.002, "inet_down_cost": 0.003, "storage_cost": 0.15},
                                    {"id": 12, "gpu_name": "H100 SXM", "num_gpus": 1, "dph_total": 2.1, "cpu_cores_effective": 32, "cpu_ram": 128000},
                                    {"id": 13, "gpu_name": "A100 PCIE", "num_gpus": 1, "dph_total": 0.9, "cpu_cores_effective": 16, "cpu_ram": 64000}]}
        if "/asks/" in p:
            return 200, {"success": True, "new_contract": 777}
        if p.endswith("/instances/") and m == "GET":
            return 200, {"instances": [{"id": 777, "label": "ytacloud-aaaaaaaa-bbbbbb-1999999999", "actual_status": "running"},
                                       {"id": 5, "label": "member's own", "actual_status": "running"}]}
        if "/instances/" in p and m == "GET":
            return 200, {"instances": {"id": 777, "actual_status": "running", "public_ipaddr": "5.6.7.8", "ports": {"22/tcp": [{"HostPort": "40022"}]}}}
        return 200, {}


RP_SPEC = {"image": "docker.io/x/yta-render@sha256:" + "a" * 64, "disk_gb": 50, "label": "ytacloud-aaaaaaaa-bbbbbb-1999999999",
           "env": {"BOX_DEADLINE": "1999999999", "YTA_AUTHKEY_B64": "QUJD"}}


def test_a():
    if not section("A", "providers against local stubs (RunPod REST v2 + GraphQL, Vast.ai)"):
        return
    os.environ["NO_PROXY"] = "127.0.0.1,localhost"
    srv = ThreadingHTTPServer(("127.0.0.1", 0), _Api)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    from studio.cloudprov import runpod as RPD, vast as VA
    rp = RPD.RunPod(SENTINEL, base=base + "/v2", gql=base + "/graphql")
    _Api.log.clear()
    _Api.plan.clear()
    offs = rp.offers({"disk_gb": 50})
    names = [o["gpu"] for o in offs]
    ok(names == ["RTX A5000", "RTX 4090"], f"RunPod offers: NVENC cards in stock only, cheapest first ({names})")
    spec = dict(RP_SPEC)
    bid = rp.create(offs[0], spec)
    body = json.loads(_Api.log[-1]["body"])
    ok(bid == "pod123" and body["cloud"] == "SECURE" and body["gpu"]["count"] == 1 and "mounts" not in body and "volumeInGb" not in body
       and body["gpu"]["id"] == "NVIDIA RTX A5000" and body["ports"] == ["22/tcp"] and "interruptible" not in body,
       "RunPod create (REST v2): Secure Cloud, 1 GPU, no volume (no mounts), port 22, no Spot pod (v2 has none)")
    ok(body["name"].startswith("ytacloud-") and body["env"]["BOX_PROVIDER"] == "runpod", "RunPod create: our label + BOX_PROVIDER")
    g = rp.get("pod123")
    ok(g.state == "running" and tuple(g.ssh) == ("1.2.3.4", 10341), "RunPod get: running + its public ssh port")
    ok([b.id for b in rp.find()] == ["pod123"], "RunPod find: only our prefix (the member's own pod is never touched)")
    _Api.plan[:] = [(404, {}, {})]
    ok(rp.get("pod123").state == "gone", "RunPod get 404 -> gone")
    _Api.plan[:] = [(404, {}, {})]
    ok(rp.destroy("pod123") is True and _Api.log[-1]["m"] == "POST" and _Api.log[-1]["path"].endswith("/v2/pods/pod123/action")
       and json.loads(_Api.log[-1]["body"] or "{}") == {"action": "terminate"},
       "RunPod destroy: POST /v2/pods/{id}/action terminate; 404 = done")
    for code, exc, hdr in ((400, CP.NoCapacity, {}), (402, CP.NoMoney, {}), (401, CP.BadKey, {}), (403, CP.BadKey, {}),
                           (429, CP.RateLimited, {"Retry-After": "7"}), (500, CP.ProviderDown, {}), (503, CP.ProviderDown, {})):
        for data in ({"error": f"echo {SENTINEL}"}, rp_problem(code, "Error", f"echo {SENTINEL}")):   # (v1's form, v2's problem)
            _Api.plan[:] = [(code, data, hdr)]
            try:
                rp.create(offs[0], spec)
                ok(False, f"HTTP {code} raises {exc.__name__}")
            except exc as e:
                ok(SENTINEL not in str(e) + str(getattr(e, "detail", "")) and (code != 429 or e.retry_after == 7),
                   f"HTTP {code} -> {exc.__name__}" + (" (Retry-After 7)" if code == 429 else "") + ", its text scrubbed"
                   + (" (a problem object)" if "title" in data else ""))
    ok(all(x["auth"] == f"Bearer {SENTINEL}" for x in _Api.log), "the key only ever in the Authorization header")
    ok(not any(SENTINEL in x["path"] or SENTINEL in x["body"] for x in _Api.log), "never in a URL or a body")
    ok(not any("ssh-keys" in x["path"] for x in _Api.log), "never /account/ssh-keys (the member's own key list)")
    ok(not any("A100" in x["body"] or "H100" in x["body"] for x in _Api.log if x["m"] == "POST" and "pods" in x["path"]),
       "an A100 / H100 is never requested")
    # the setup guide's balance (read-only GraphQL myself.clientBalance)
    _Api.log.clear()
    _Api.plan[:] = [(200, {"data": {"myself": {"clientBalance": 12.5}}}, {})]
    b = rp.balance()
    lb = _Api.log[-1] if _Api.log else {}
    ok(b == 12.5 and lb.get("m") == "POST" and lb.get("path", "").endswith("/graphql")
       and "myself { clientBalance }" in json.loads(lb.get("body") or "{}").get("query", "") and lb.get("auth") == f"Bearer {SENTINEL}"
       and SENTINEL not in lb.get("path", "") + lb.get("body", ""),
       f"RunPod balance: POST /graphql query {{ myself {{ clientBalance }} }} -> 12.5 USD, the key only in the header ({b})")
    _Api.plan[:] = [(200, {"data": {"myself": {}}}, {})]
    b1 = rp.balance()
    _Api.plan[:] = [(200, {"data": None}, {})]
    b2 = rp.balance()
    ok(b1 is None and b2 is None, f"RunPod balance: the field missing -> None ({b1}, {b2})")
    for code, data, exc in ((200, {"data": {"myself": None}, "errors": [{"message": f"Unauthorized {SENTINEL}"}]}, CP.BadKey),
                            (403, {"error": f"echo {SENTINEL}"}, CP.BadKey), (401, {}, CP.BadKey), (502, {}, CP.ProviderDown)):
        _Api.plan[:] = [(code, data, {})]
        try:
            rp.balance()
            ok(False, f"RunPod balance HTTP {code} raises {exc.__name__}")
        except exc as e:
            ok(SENTINEL not in str(e), f"RunPod balance HTTP {code}{' + a GraphQL unauthorized error' if code == 200 else ''} -> "
                                       f"{exc.__name__}, its text scrubbed")
    va = VA.Vast(SENTINEL_V, base=base + "/api/v0")
    n0 = len(_Api.log)
    ok(va.balance() is None and len(_Api.log) == n0, "Vast balance: not shown for Vast.ai -> None, no call")
    _Api.log.clear()
    vo = va.offers({"disk_gb": 50})
    q = json.loads(_Api.log[-1]["body"])
    ok([o["gpu"] for o in vo] == ["RTX 3090"], f"Vast offers: NVENC cards only ({[o['gpu'] for o in vo]})")
    ok(q["verified"] == {"eq": True} and q["num_gpus"] == {"eq": 1} and q["type"] == "ondemand" and q["cuda_max_good"]["gte"] >= 12.4,
       "Vast search: verified, 1 GPU, on-demand, CUDA >= 12.4")
    ok(vo[0]["vcpu"] == 16 and vo[0]["ram_gb"] == 62.5 and vo[0]["inet_up_usd_gb"] == 0.002, "Vast offer: vCPU, RAM, the network's price")
    vid = va.create(vo[0], spec)
    vb = json.loads(_Api.log[-1]["body"])
    ok(vid == "777" and _Api.log[-1]["m"] == "PUT" and _Api.log[-1]["path"].endswith("/asks/11/") and vb["runtype"] == "args" and
       "-p 22:22" in vb["env"] and vb["cancel_unavail"] is True, "Vast create: PUT /asks/{id}/, runtype args, -p 22:22")
    g = va.get("777")
    ok(g.state == "running" and tuple(g.ssh) == ("5.6.7.8", 40022), "Vast get: running + its ssh port")
    ok([b.id for b in va.find()] == ["777"], "Vast find: only our label prefix")
    ok(va.destroy("777") and _Api.log[-1]["m"] == "DELETE" and _Api.log[-1]["path"].endswith("/instances/777/"), "Vast destroy: DELETE /instances/{id}/")
    try:
        VA._envstr({"X": "a b"})
        ok(False, "Vast env: a space is refused")
    except ValueError:
        ok(True, "Vast env: a value with a space is refused (the ssh keys go base64)")
    ok(all(x["auth"] == f"Bearer {SENTINEL_V}" for x in _Api.log) and not any(SENTINEL_V in x["path"] + x["body"] for x in _Api.log),
       "Vast: the key only in the Authorization header")
    for n in ("NVIDIA A100 80GB PCIe", "NVIDIA H100 NVL", "H200", "NVIDIA B200", "NVIDIA A30", "AMD Instinct MI300X OAM",
              "NVIDIA RTX PRO 6000 Blackwell Server Edition MIG 2g.48gb", "Tesla V100-PCIE-16GB"):
        ok(not CP.nvenc_card(n), f"never offered: {n}")
    for n in ("NVIDIA RTX A4000", "NVIDIA RTX A5000", "NVIDIA A40", "NVIDIA L4", "NVIDIA L40S", "NVIDIA RTX 4000 Ada Generation",
              "NVIDIA GeForce RTX 3090", "NVIDIA GeForce RTX 4090", "NVIDIA GeForce RTX 5090", "RTX 6000Ada", "A10"):
        ok(CP.nvenc_card(n), f"an NVENC card: {n}")
    srv.shutdown()


# ================================================================== N: RunPod REST v2 (2026-11-16)
def test_n():
    if not section("N", "RunPod REST v2 (v1 retired 2026-11-15: rest.runpod.io no longer resolves) - every pod call against a fake v2 "
                        "server, RFC 9457 errors, 'could not be reached'"):
        return
    os.environ["NO_PROXY"] = "127.0.0.1,localhost"
    srv = ThreadingHTTPServer(("127.0.0.1", 0), _Api)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    from urllib.parse import urlencode
    from studio.cloudprov import runpod as RPD
    from studio import cloudsetup as CS
    rp = RPD.RunPod(SENTINEL, base=base + "/v2", gql=base + "/graphql")
    offer = CP.Offer(id="runpod:NVIDIA RTX A5000", provider="runpod", gpu="RTX A5000", gpu_id="NVIDIA RTX A5000", vcpu=8, ram_gb=24,
                     usd_h=0.27, disk_usd_h=0.0, inet_up_usd_gb=0.0, inet_down_usd_gb=0.0, stock="High", disk_gb=50)
    spec = dict(RP_SPEC)
    L = spec["label"]
    DOC = "docs.runpod.io/api-reference-v2/pods/"

    def err(fn):
        try:
            fn()
        except CP.CloudError as e:
            return e
        return None

    def since(n0):
        return _Api.log[n0:]
    try:
        _Api.log.clear()
        _Api.plan.clear()
        # ---- the module: REST v2's own host; v1's only in the docstring's history
        src = _read("studio", "cloudprov", "runpod.py")
        after_doc = src.split('"""', 2)[2] if src.count('"""') >= 2 else src
        ok(RPD.API == "https://api.runpod.io/v2" and RPD.RunPod("x").base == RPD.API and "https://rest.runpod.io" not in after_doc
           and not hasattr(RPD, "REST") and RPD.GQL == "https://api.runpod.io/graphql",
           "runpod.py: pods through https://api.runpod.io/v2 (REST v2 overview), GraphQL unchanged - v1's rest.runpod.io in no URL")
        # ---- check: GET /v2/pods?limit=1 (list-pods) - 200 = the key works; 401 / 403 problem objects -> BadKey
        n0 = len(_Api.log)
        e0 = err(rp.check)
        c0 = since(n0)
        ok(e0 is None and len(c0) == 1 and c0[0]["m"] == "GET" and c0[0]["path"] == "/v2/pods?limit=1",
           f"check: ONE GET /v2/pods?limit=1 -> 200 = the key works ({DOC}list-pods) ({[x['path'] for x in c0]})")
        bad = []
        for code, data in ((401, rp_problem(401, "Unauthorized", "missing bearer token")), (403, rp_problem(403, "Forbidden", "access denied")),
                           (401, rp_problem(401, "Unauthorized", f"invalid token {SENTINEL}")), (403, None)):
            _Api.plan[:] = [(code, data, {})]
            e = err(rp.check)
            if not (isinstance(e, CP.BadKey) and e.status == code and SENTINEL not in str(e) + str(getattr(e, "detail", ""))):
                bad.append(f"{code} {data}: {type(e).__name__} {e}")
        _Api.plan[:] = [(503, rp_problem(503, "Service Unavailable", "try later"), {})]
        e5 = err(rp.check)
        ok(not bad and isinstance(e5, CP.ProviderDown) and not getattr(e5, "unreachable", False),
           f"check: 401 / 403 (problem objects, an empty body) -> BadKey with its status, RunPod's detail scrubbed; 5xx -> ProviderDown {bad}")
        # ---- create: POST /v2/pods, the NESTED body field by field (create-a-pod) -> 201 + the Pod object's id
        n0 = len(_Api.log)
        bid = rp.create(offer, spec)
        c1 = since(n0)
        body = json.loads(c1[-1]["body"]) if c1 else {}
        want = {"name": L, "image": spec["image"], "cloud": "SECURE",
                "gpu": {"id": "NVIDIA RTX A5000", "count": 1, "minVcpuCountPerGpu": 8, "minRamPerGpu": 24},
                "disk": 50, "ports": ["22/tcp"],
                "env": {"BOX_DEADLINE": "1999999999", "YTA_AUTHKEY_B64": "QUJD", "BOX_PROVIDER": "runpod"}}
        ok(bid == "pod123" and len(c1) == 1 and c1[0]["m"] == "POST" and c1[0]["path"] == "/v2/pods" and body == want
           and RPD.RunPod("x").create_body(offer, spec) == want,
           f"create: ONE POST /v2/pods, exactly the v2 body - name, image, cloud SECURE, gpu {{id, count 1, minVcpuCountPerGpu 8, "
           f"minRamPerGpu 24}}, disk 50 (GB), ports [22/tcp], env {{KEY: string}} -> 201, the Pod's id ({DOC}create-a-pod) {sorted(body)}")
        v1 = ("imageName", "gpuTypeIds", "gpuCount", "cloudType", "computeType", "containerDiskInGb", "volumeInGb", "interruptible",
              "minVCPUPerGPU", "minRAMPerGPU", "supportPublicIp", "dockerEntrypoint", "dockerStartCmd", "volumeMountPath")
        never = ("mounts", "queue", "startSsh", "startJupyter", "templateId", "dataCenterIds", "globalNetworking", "cpu", "registry",
                 "args", "cmd", "entrypoint", "allowedCudaVersions", "minCudaVersion")
        keys = set(body) | set(body.get("gpu") or {})
        ok(not [k for k in v1 + never if k in keys] and "cuda" not in json.dumps(body).lower()
           and all(isinstance(v, str) for v in (body.get("env") or {}).values()),
           "create: no v1 field (v2 answers an unknown one 422), no volume (mounts) / queue / startSsh / template / data center / CUDA "
           f"filter, every env value a string {sorted(k for k in v1 + never if k in keys)}")
        # ---- create: RunPod's answers (create-a-pod's own table: 400 next candidate, 402 stop, 403, 422 never retry, 429, 5xx)
        rows = []
        for det in ("request could not be processed", "this GPU and data center combination could not be placed"):
            _Api.plan[:] = [(400, rp_problem(400, "Bad Request", det), {})]
            n0 = len(_Api.log)
            e = err(lambda: C._create(rp, offer, spec))
            if not (isinstance(e, CP.NoCapacity) and getattr(e, "taken", False) and e.status == 400 and len(since(n0)) == 1
                    and str(e) == f"no free RTX A5000 at RunPod right now (RunPod: {det})"):
                rows.append(f"400 {det}: {type(e).__name__} {e}")
        ok(not rows, "create 400 (v2: 'could not be placed' - capacity carries no machine-readable code, only its detail; any wording) "
                     f"-> NoCapacity TAKEN 'no free RTX A5000 at RunPod right now (RunPod: <detail>)', ONE POST: the next offer at once {rows}")
        rows = []
        for code, data, hdr, cls, check in (
                (402, rp_problem(402, "Payment Required", "insufficient balance"), {}, CP.NoMoney, lambda e: True),
                (403, rp_problem(403, "Forbidden", "access denied"), {}, CP.BadKey,
                 lambda e: e.status == 403 and RW_RIGHTS.search(str(e)) and str(e).endswith("(RunPod: access denied)")),
                (403, None, {}, CP.BadKey, lambda e: str(e) == RPD.RIGHTS_403),
                (422, rp_problem(422, "Unprocessable Entity", "Request validation failed.", ["$: additional properties 'bogus' not allowed"]),
                 {}, CP.NoCapacity, lambda e: not getattr(e, "taken", False) and "HTTP 422" in str(e)
                 and "Request validation failed." in str(e) and "additional properties 'bogus' not allowed" in str(e)),
                (409, rp_problem(409, "Conflict", "queue full"), {}, CP.NoCapacity, lambda e: not getattr(e, "taken", False)),
                (429, rp_problem(429, "Too Many Requests", "rate limit exceeded for the minute window"), {"Retry-After": "3"}, CP.RateLimited,
                 lambda e: e.retry_after == 3),
                (500, rp_problem(500, "Internal Server Error", f"internal error {SENTINEL}"), {}, CP.ProviderDown, lambda e: True),
                (500, rp_problem(500, "Internal Server Error", "create pod: There are no instances currently available"), {}, CP.NoCapacity,
                 lambda e: getattr(e, "taken", False) and str(e) == "no free RTX A5000 at RunPod right now"),
                (503, None, {}, CP.ProviderDown, lambda e: True),
                (202, {"id": "qp1", "status": "QUEUED", "podId": None, "name": L}, {}, CP.ProviderDown, lambda e: "queued" in str(e)),
                (201, {"name": L, "status": "PROVISIONING"}, {}, CP.ProviderDown, lambda e: "no pod id" in str(e))):
            _Api.plan[:] = [(code, data, hdr)]
            n0 = len(_Api.log)
            e = err(lambda: rp.create(offer, spec))
            if not (type(e) is cls and check(e) and len(since(n0)) == 1 and SENTINEL not in str(e) + str(getattr(e, "detail", ""))):
                rows.append(f"{code} {json.dumps(data)[:60]}: {type(e).__name__} {e}")
        ok(not rows, "create: 402 -> NoMoney; 403 -> BadKey naming the rights (+ RunPod's detail); 422 / 409 -> refused (not taken: "
                     "RunPod's detail + errors in the line); 429 -> RateLimited(Retry-After); 5xx -> ProviderDown (a pod may exist: the "
                     "run looks for it) unless it says 'no instances ... available' (taken); 202 queued / a 2xx without an id -> "
                     f"ProviderDown (the run looks for it by its label) {rows}")
        # ---- get: GET /v2/pods/{id} -> the bare Pod (get-a-pod)
        dr = {"host": "5.6.7.8", "port": 20022, "username": "root", "command": "ssh root@5.6.7.8 -p 20022"}
        cases = (("RUNNING + runtime.ports 22/tcp", (200, rp_pod("pod123", L, "RUNNING", runtime=rp_run())), "running", ("1.2.3.4", 10341)),
                 ("RUNNING + only ssh.direct", (200, rp_pod("pod123", L, "RUNNING", direct=dr)), "running", ("5.6.7.8", 20022)),
                 ("RUNNING + only RunPod's ssh.proxy", (200, rp_pod("pod123", L, "RUNNING")), "starting", None),
                 ("RUNNING + a private address only", (200, rp_pod("pod123", L, "RUNNING", runtime=rp_run(ip="10.0.0.5"))), "starting", None),
                 ("RUNNING + 22 as http only", (200, rp_pod("pod123", L, "RUNNING", runtime=rp_run(typ="http"))), "starting", None),
                 ("PROVISIONING", (200, rp_pod("pod123", L, "PROVISIONING")), "starting", None),
                 ("STARTING", (200, rp_pod("pod123", L, "STARTING")), "starting", None),
                 ("EXITED", (200, rp_pod("pod123", L, "EXITED", direct=dr)), "failed", ("5.6.7.8", 20022)),
                 ("ERROR", (200, rp_pod("pod123", L, "ERROR")), "failed", None),
                 ("TERMINATED at 200", (200, rp_pod("pod123", L, "TERMINATED")), "gone", None),
                 ("404 problem", (404, rp_problem(404, "Not Found", "resource not found")), "gone", None),
                 ("v1's form", (200, {"id": "pod123", "name": L, "desiredStatus": "RUNNING", "publicIp": "1.2.3.4",
                                      "portMappings": {"22": 10341}, "costPerHr": 0.27}), "running", ("1.2.3.4", 10341)))
        bad = []
        for what, (code, data), want_st, want_ssh in cases:
            _Api.plan[:] = [(code, data, {})]
            n0 = len(_Api.log)
            g = rp.get("pod123")
            c = since(n0)
            if not (g.state == want_st and (tuple(g.ssh) if g.ssh else None) == want_ssh and len(c) == 1 and c[0]["m"] == "GET"
                    and c[0]["path"] == "/v2/pods/pod123"):
                bad.append(f"{what}: {g.state} {g.ssh}")
        _Api.plan[:] = [(200, rp_pod("pod123", L, "RUNNING", runtime=rp_run(), cost=0.31), {})]
        g = rp.get("pod123")
        ok(not bad and g.usd_h == 0.31 and g.raw_status == "RUNNING" and g.label == L and g.id == "pod123",
           f"get: ONE GET /v2/pods/{{id}} -> the bare Pod: RUNNING + a public 22/tcp (runtime.ports, else ssh.direct) = running, never "
           f"RunPod's ssh.proxy / a private address / an http port; PROVISIONING / STARTING = starting; EXITED / ERROR = failed; "
           f"TERMINATED or 404 = gone; cost = usd_h; v1's form still read ({DOC}get-a-pod) {bad}")
        # ---- find: GET /v2/pods -> {"pods": [...], "pagination": {...}} (list-pods): every page, our prefix, TERMINATED dropped
        cur = "c2/+=x&y"
        _Api.plan[:] = [(200, {"pods": [rp_pod("pod123", L, "RUNNING"), rp_pod("pod9", "my own pod", "RUNNING"),
                                        rp_pod("pod55", "ytacloud-old00000-cccccc-1999999999", "TERMINATED")],
                               "pagination": {"nextCursor": cur, "hasNextPage": True}}, {}),
                        (200, {"pods": [rp_pod("pod77", "ytacloud-bbbbbbbb-cccccc-1999999999", "EXITED"),
                                        rp_pod("pod8", "not-ytacloud-x", "RUNNING")],
                               "pagination": {"nextCursor": None, "hasNextPage": False}}, {})]
        n0 = len(_Api.log)
        fb = rp.find()
        c = since(n0)
        ok([b.id for b in fb] == ["pod123", "pod77"] and [x["path"] for x in c] == ["/v2/pods", "/v2/pods?" + urlencode({"cursor": cur})]
           and all(x["m"] == "GET" for x in c) and [b.state for b in fb] == ["starting", "failed"],
           f"find: GET /v2/pods, its WRAPPED list ('pods') page by page (pagination.nextCursor, URL-encoded, until hasNextPage is "
           f"false), only our prefix (the member's own pods never), TERMINATED dropped ({DOC}list-pods) "
           f"{[b.id for b in fb]} {[x['path'] for x in c]}")
        _Api.plan[:] = [(200, {"pods": [rp_pod("pod123", L, "RUNNING"), rp_pod("pod124", L + "0", "RUNNING")],
                               "pagination": {"nextCursor": None, "hasNextPage": False}}, {})]
        f_label = [b.id for b in rp.find(L)]
        _Api.plan[:] = [(200, [{"id": "pod123", "name": L, "desiredStatus": "RUNNING"}, {"id": "pod9", "name": "x", "desiredStatus": "RUNNING"},
                               {"id": "pod5", "name": L, "desiredStatus": "TERMINATED"}], {})]
        f_v1 = [b.id for b in rp.find()]
        odd = []
        for what, plan in (("no 'pods' key", [(200, {"data": []}, {})]), ("not JSON", [(200, None, {})]),
                           ("hasNextPage without a cursor", [(200, {"pods": [], "pagination": {"nextCursor": None, "hasNextPage": True}}, {})]),
                           ("the same cursor again", [(200, {"pods": [], "pagination": {"nextCursor": "a", "hasNextPage": True}}, {}),
                                                      (200, {"pods": [], "pagination": {"nextCursor": "a", "hasNextPage": True}}, {})])):
            _Api.plan[:] = list(plan)
            e = err(rp.find)
            if not isinstance(e, CP.ProviderDown):
                odd.append(f"{what}: {type(e).__name__}")
        _Api.plan.clear()
        ok(f_label == ["pod123", "pod124"] and f_v1 == ["pod123"] and not odd,
           f"find(label) filters on the prefix it is given; v1's bare list still read; an answer it cannot read (no 'pods', not JSON, a "
           f"next page without a cursor, a cursor loop) = ProviderDown - never 'no pod' (a delete is verified on it) {f_label} {f_v1} {odd}")
        # ---- destroy: POST /v2/pods/{id}/action {"action": "terminate"} (trigger-a-pod-state-transition) -> 204; 404 = gone; a refused
        #      action -> DELETE /v2/pods/{id} (terminate-a-pod); never "stop" (a stopped pod bills its disk)
        n0 = len(_Api.log)
        r1 = rp.destroy("pod123")
        c = since(n0)
        ok(r1 is True and len(c) == 1 and c[0]["m"] == "POST" and c[0]["path"] == "/v2/pods/pod123/action"
           and json.loads(c[0]["body"] or "{}") == {"action": "terminate"},
           f"destroy: ONE POST /v2/pods/{{id}}/action {{\"action\": \"terminate\"}} -> 204, no body ({DOC}trigger-a-pod-state-transition)")
        res = {}
        for what, plan in (("404", [(404, rp_problem(404, "Not Found", "resource not found"), {})]),
                           ("409 -> DELETE 204", [(409, rp_problem(409, "Conflict", "action not valid for current pod status"), {})]),
                           ("409 -> DELETE 404", [(409, rp_problem(409, "Conflict", "x"), {}), (404, rp_problem(404, "Not Found", "resource not found"), {})]),
                           ("422 -> DELETE 204", [(422, rp_problem(422, "Unprocessable Entity", "Request validation failed."), {})])):
            _Api.plan[:] = list(plan)
            n0 = len(_Api.log)
            e = err(lambda: rp.destroy("pod123"))
            res[what] = (e, [(x["m"], x["path"]) for x in since(n0)])
        _Api.plan.clear()
        act, dele = ("POST", "/v2/pods/pod123/action"), ("DELETE", "/v2/pods/pod123")
        ok(res["404"] == (None, [act]) and res["409 -> DELETE 204"] == (None, [act, dele]) and res["409 -> DELETE 404"] == (None, [act, dele])
           and res["422 -> DELETE 204"] == (None, [act, dele]),
           f"destroy: 404 = already gone (done); a refused terminate action (409 'Action not valid for current pod status', 422) -> "
           f"DELETE /v2/pods/{{id}} (operation deletePod, 204; 404 = gone - {DOC}terminate-a-pod) {res}")
        bad = []
        for code, cls in ((500, CP.ProviderDown), (401, CP.BadKey), (403, CP.BadKey), (429, CP.RateLimited)):
            _Api.plan[:] = [(code, rp_problem(code, "Error", "x"), {"Retry-After": "1"} if code == 429 else {})]
            e = err(lambda: rp.destroy("pod123"))
            if type(e) is not cls:
                bad.append(f"{code}: {type(e).__name__}")
        _Api.plan.clear()
        n0 = len(_Api.log)
        rp.destroy("a/b?c")
        q = since(n0)
        allb = [x["body"] for x in _Api.log if "/action" in x["path"]]
        ok(not bad and q and q[0]["path"] == "/v2/pods/a%2Fb%3Fc/action" and all(json.loads(b or "{}") == {"action": "terminate"} for b in allb)
           and not any(x["path"].split("?")[0].endswith("/stop") for x in _Api.log),
           f"destroy: 5xx -> ProviderDown, 401 / 403 -> BadKey, 429 -> RateLimited (destroy_verified tries again and checks get + find); "
           f"the id is one URL-quoted path piece; every action sent was terminate - never stop {bad}")
        # ---- a DNS failure (2026-11-16: rest.runpod.io = NXDOMAIN): a plain "RunPod could not be reached", never a stack trace -
        #      the REAL base (https://api.runpod.io/v2), its name never resolves here and no connection is opened at all
        import socket as _so
        real_gai, real_conn = _so.getaddrinfo, _so.socket.connect
        asked, conns = [], []

        def no_dns(host, *a, **kw):
            if str(host) in ("127.0.0.1", "::1", "localhost"):
                return real_gai(host, *a, **kw)
            asked.append(str(host))
            raise _so.gaierror(11001, "getaddrinfo failed")

        def no_conn(self_, addr):
            conns.append(addr)
            raise OSError("cloud selftest N: no connection at all here")
        keep = {k: os.environ.get(k) for k in ("NO_PROXY", "no_proxy", "HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy",
                                               "ALL_PROXY", "all_proxy", "YTA_CLOUD_FAKE")}
        try:
            for k in keep:
                os.environ.pop(k, None)
            os.environ["NO_PROXY"] = os.environ["no_proxy"] = "*"           # (never a proxy - also not a system one)
            _so.getaddrinfo, _so.socket.connect = no_dns, no_conn
            real = RPD.RunPod(SENTINEL)
            ed = err(real.check)
            ec = err(lambda: real.create(offer, spec))
            s = CS.setup_state("runpod")                                    # (YTA_CLOUD_FAKE off: the real RunPod class, the real key)
            sl = "\n".join(CS.lines(s))
            q_offers, q_errs = C._all_offers(["runpod"], {"disk_gb": 50, "frames": 10})
        finally:
            _so.getaddrinfo, _so.socket.connect = real_gai, real_conn
            for k, v in keep.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
        msg = str(ed or "")
        ok(isinstance(ed, CP.ProviderDown) and getattr(ed, "unreachable", False) and msg.startswith("RunPod could not be reached")
           and "Traceback" not in msg and "getaddrinfo" not in msg and SENTINEL not in msg and ed.__suppress_context__
           and isinstance(ec, CP.ProviderDown) and str(ec) == msg and "api.runpod.io" in asked and not conns,
           f"a DNS failure (the name does not resolve): ProviderDown .unreachable, one plain line 'RunPod could not be reached - check this "
           f"PC's internet ...' (no stack trace, no socket words, no key), check and create alike; no connection opened ({msg[:90]})")
        kst = {x["id"]: x for x in s.get("steps") or []}.get("key", {})
        ok(kst.get("code") == "offline" and "could not be reached" in kst.get("note", "") and s.get("next") == "key"
           and "Traceback" not in sl + json.dumps(s) and SENTINEL not in sl + json.dumps(s) and "runpod.io" not in s.get("say", "")
           and "could not be reached" in sl,
           f"... the setup guide (the member's bug report mwjjlwrm): key [ ] 'your key is saved (...) but RunPod could not be reached - "
           f"check your internet, then check again' - no stack trace, no key ({kst.get('note', '')[:100]})")
        ok(not q_offers and q_errs and "RunPod could not be reached" in q_errs[0] and SENTINEL not in json.dumps(q_errs),
           f"... the quote's price list: no offer, the same plain line ({(q_errs or [''])[0][:90]})")
        # ---- the key: only in the Authorization header of every call of this section - never a URL, a body, an error line
        ok(_Api.log and all(x["auth"] == f"Bearer {SENTINEL}" for x in _Api.log)
           and not any(SENTINEL in x["path"] + x["body"] for x in _Api.log),
           f"the key only in the Authorization header ('Bearer', migrate-from-v1) of all {len(_Api.log)} calls - never a URL, a body")
    finally:
        _Api.plan.clear()
        srv.shutdown()


# ================================================================== H: the estimate
def test_h():
    if not section("H", "the estimate"):
        return
    o = CP.Offer(id="x", provider="runpod", gpu="RTX A5000", vcpu=9, ram_gb=24, usd_h=0.27, disk_usd_h=0.005, inet_up_usd_gb=0.0,
                 inet_down_usd_gb=0.0)
    prev, good = None, True
    for parts in (1, 3, 8, 13, 28):
        e = C.estimate(o, [1600] * parts, int(30e6 * parts), int(30e6))
        if prev and (e["min"] < prev["min"] or e["usd"] < prev["usd"] or e["cap_usd"] < prev["cap_usd"]):
            good = False
        if not (e["cap_min"] >= e["min"] and e["cap_usd"] >= e["usd"] and e["worst_usd"] >= e["cap_usd"]):
            good = False
        prev = e
    ok(good, "more parts -> never fewer minutes or dollars; the cap >= the estimate; the worst case >= the cap")
    e1 = C.estimate(o, [1600] * 13, int(0.4e9), int(30e6))
    e2 = C.estimate(CP.Offer(o, vcpu=16, ram_gb=64, usd_h=0.50, gpu="RTX 3090"), [1600] * 13, int(0.4e9), int(30e6))
    ok(e2["jobs"] == 3 and e1["jobs"] == 2 and e2["min"] < e1["min"],
       f"a bigger pod renders more parts at once (the box sizes itself on its RAM: 24 GB 2 at once, 64 GB 3): faster ({e1['min']} -> "
       f"{e2['min']} min)")
    ok(0.05 < e1["usd"] < 1.0 and 10 < e1["min"] < 60, f"a 10-min video on an A5000: about {e1['min']} min, ${e1['usd']}")
    e3 = C.estimate(o, [1600] * 13, int(0.8e9), int(30e6))
    ok(e3["min"] >= e1["min"] and e3["up_gb"] > e1["up_gb"], "more to upload -> never faster")
    ok(C.estimate(CP.Offer(o, inet_up_usd_gb=0.01, inet_down_usd_gb=0.01), [1600] * 13, int(0.4e9), int(30e6))["usd"] > e1["usd"],
       "Vast's network price is counted")
    e5 = C.estimate(CP.Offer(o, inet_up_usd_gb=0.005, inet_down_usd_gb=0.08), [1600] * 13, int(5e9), int(30e6))
    ok(e5["net_usd"] >= (5.0 + e5["down_gb"]) * 0.08 - 0.01,
       f"Vast's network: both ways at the DEARER rate (5 GB up on a $0.08/GB host: ${e5['net_usd']:.2f}, never ~$0.03)")
    usd_h = o["usd_h"] + o["disk_usd_h"]
    ok(C.FAIL_BOX_S >= C.READY_S + C.SSH_UP_S + C.DESTROY_WAIT_S and
       e1["worst_usd"] >= e1["cap_usd"] + (C.MAX_BOXES - 1) * C.FAIL_BOX_S / 3600 * usd_h * C.PRICE_SLACK - 0.01,
       "the worst case counts each failed box at its real maximum (not ready + hello + bye + the verified delete, +10 %)")
    # spent(): what OverBudget and the max price see - deleted boxes, the live box's minutes AND its network, and a box of the run
    # left behind unconfirmed (it bills until its deadline)
    r = C.Run("_cloudst_none")
    r.save = lambda: None
    now = time.time()
    r.lg = {"runid": "r1", "left": [{"id": "b2", "deadline": now + 1000}],
            "history": [{"runid": "r1", "box": "b1", "usd": 0.1, "destroyed": now - 50},
                        {"runid": "r1", "box": "b2", "usd_h": 3.6, "created": now - 100, "destroyed": None, "usd": 0},
                        {"runid": "r1", "box": "b3", "usd_h": 1.0, "net_usd": 0.5, "created": now - 3600, "destroyed": None, "usd": 0},
                        {"runid": "r0", "box": "old", "usd": 9.0}]}
    r.box = {"id": "b3", "created": now - 3600, "usd_h": 1.0, "net_usd": 0.5, "ran": True}
    ok(abs(r.spent() - 1.7) < 0.01, f"spent(): deleted boxes + the live box's minutes and network + a box left unconfirmed ({r.spent():.3f}, 1.7)")
    r._mark_destroyed(r.box)
    ok(abs(next(h for h in r.lg["history"] if h["box"] == "b3")["usd"] - 1.5) < 0.01, "a deleted box that ran: its minutes + its network")


# ================================================================== T: a cloud file read while it is being written (2026-11-15)
class torn_reads:
    """`with torn_reads(path, n, how) as t:` - the first n reads of that file through studio/cloud.py meet a write in progress, as
    they do on Windows: how="locked" -> PermissionError (the read lands while _put's os.replace swaps the file in), "partial" ->
    half of its text (a writer that writes in place); n=None -> every read. t.opens counts the reads of that file. Only
    studio/cloud.py's own open is swapped for the block: its writes and every other file go through untouched"""

    def __init__(self, path, n=2, how="locked"):
        self.path, self.n, self.how, self.opens = os.path.normcase(os.path.abspath(path)), n, how, 0

    def __enter__(self):
        self.prev = vars(C).get("open")
        real = self.prev or open

        def torn_open(p, mode="r", *a, **kw):
            if isinstance(p, str) and mode in ("r", "rt") and os.path.normcase(os.path.abspath(p)) == self.path:
                self.opens += 1
                if self.n is None or self.opens <= self.n:
                    if self.how == "partial":
                        with real(p, encoding="utf-8-sig") as f:
                            txt = f.read()
                        return io.StringIO(txt[:len(txt) // 2])
                    raise PermissionError(13, "Permission denied", p)
            return real(p, mode, *a, **kw)
        C.open = torn_open
        return self

    def __exit__(self, *a):
        if self.prev is None:
            vars(C).pop("open", None)
        else:
            C.open = self.prev


def test_t():
    if not section("T", "a cloud file read while it is being written: state() never says 'none' mid-run, a missing file still "
                        "does"):
        return
    slug = "_cloudst_t"
    _rm(os.path.join(PROJ, slug))
    MADE.append(slug)
    os.makedirs(os.path.join(PROJ, slug, "out", "cloud"), exist_ok=True)
    sp, rp, qp = C.state_path(slug), C.run_path(slug), C.quote_path(slug)
    line = "cloud render: 1 of 3 parts back, 2 rendering"
    live = {"state": "rendering", "pid": os.getpid(), "pct": 70, "detail": line, "gpu": "RTX A5000", "provider": "runpod",
            "usd_h": 0.27, "cap_usd": 0.64}                     # a live run's card (its pid: this process)
    C._put(rp, {"v": 1, "runid": "7e57da7a", "state": "running", "slug": slug, "box": {},
                "parts": {"1": {"state": "fetched"}, "2": {"state": "rendering"}, "3": {"state": "rendering"}}})
    C._put(qp, {"at": time.time(), "pick": "runpod:NVIDIA RTX A5000", "offers": [{"id": "runpod:NVIDIA RTX A5000", "usd_h": 0.27}],
                "confirmed": {"id": "runpod:NVIDIA RTX A5000", "usd_h": 0.27, "worst_usd": 0.64}})
    for how in ("locked", "partial"):
        for n in (1, 2):
            C._put(sp, dict(live, at=time.time()))
            with torn_reads(sp, n, how) as t:
                s = C.state(slug)
            ok(s.get("state") == "rendering" and s.get("detail") == line,
               f"state.json {how} for its first {n} read(s) (a write in progress): state() = the run's real state, never 'none' "
               f"({s.get('state')} after {t.opens} reads)")
    with torn_reads(rp, 2) as t:
        lg = C.ledger(slug)
    ok(lg.get("runid") == "7e57da7a" and len(lg.get("parts") or {}) == 3,
       f"run.json (the ledger: `status`, a resume's never-pay-twice) locked for its first 2 reads: ledger() = the real ledger, "
       f"never an empty one ({lg.get('runid')} after {t.opens} reads)")
    with torn_reads(qp, 2, "partial") as t:
        q = C._j(qp, {}) or {}
    ok((q.get("confirmed") or {}).get("worst_usd") == 0.64 and q.get("pick"),
       f"quote.json half-written for its first 2 reads: the run's price guard and the page read the quote and the confirmed price "
       f"({q.get('confirmed')} after {t.opens} reads)")
    with torn_reads(sp, 1), torn_reads(rp, 1, "partial"):
        sl = C.status_lines(slug)
    ok(sl[:1] == [f"STATE: rendering - {line}"] and any(x.startswith("PARTS: ") for x in sl),
       f"`status` with state.json and run.json mid-write: the run's real state and its parts ({' | '.join(sl[:2])})")
    with torn_reads(sp, 1):
        C.set_state(slug, detail="cloud render: 2 of 3 parts back, 1 rendering")
    d = C._j(sp, {}) or {}
    kept = {k: d.get(k) for k in ("state", "pid", "gpu", "cap_usd")}
    ok(kept == {k: live[k] for k in kept} and d.get("detail") == "cloud render: 2 of 3 parts back, 1 rendering",
       f"set_state whose read of the card meets a write keeps the card's other fields (state, pid, GPU, ceiling): {kept}")
    from flask import Flask
    from app import cloudexport_api as API
    sw = API._SWEEP["at"]
    API._SWEEP["at"] = time.time()                              # (no orphan sweep from this block: S plants boxes for its own)
    try:
        app = Flask("cloud_selftest_t", root_path=TMP)
        app.register_blueprint(API.bp)
        C._put(sp, dict(live, at=time.time()))
        with torn_reads(sp, 2) as t:
            g = json.loads(app.test_client().get(f"/api/cloud?slug={slug}&state=1").get_data(as_text=True))
    finally:
        API._SWEEP["at"] = sw
    gs = g.get("state") or {}
    ok(gs.get("state") == "rendering" and gs.get("detail") == line,
       f"the page's card (GET /api/cloud) while state.json is mid-write: the run's real state ({gs.get('state')} after "
       f"{t.opens} reads)")
    try:
        from app import status as AST
        with torn_reads(sp, 2):
            chk = AST.check(slug)
    except BaseException as e:                                   # noqa: BLE001
        chk = [f"check raised {type(e).__name__}: {e}"]
    ok(any(x.startswith("CLOUD RENDER: running") for x in chk),
       "app.status check ('is my video stuck?') while state.json is mid-write: the cloud render runs - "
       + next((x for x in chk if x.startswith("CLOUD RENDER")), chk[-1] if chk else "")[:120])
    # the real race, no stand-in: a thread rewrites the card through _put (os.replace) every ~5 ms while state() is asked every
    # ~1 ms for 1.5 s (before the fix this PC read "none" about 30 times in 1.5 s; F's page run read it once under load)
    halt, wrote, seen = threading.Event(), [0, 0], {}

    def writer():
        k = 0
        while not halt.is_set():
            k += 1
            try:
                C._put(sp, dict(live, state=("rendering", "downloading")[k % 2], at=time.time()))
                wrote[0] += 1
            except OSError:
                wrote[1] += 1
            time.sleep(0.005)
    th = threading.Thread(target=writer, daemon=True)
    th.start()
    t0, slow = time.time(), 0.0
    try:
        while time.time() - t0 < 1.5:
            a = time.time()
            x = C.state(slug).get("state")
            slow = max(slow, time.time() - a)
            seen[x] = seen.get(x, 0) + 1
            time.sleep(0.001)
    finally:
        halt.set()
        th.join(15)
    ok(set(seen) <= {"rendering", "downloading"} and wrote[0] >= 3,
       f"the real race: state.json replaced {wrote[0]} times by _put while state() was asked {sum(seen.values())} times - never "
       f"'none' ({seen}; slowest read {slow * 1000:.0f} ms, writes that failed {wrote[1]})")
    os.remove(sp)
    with torn_reads(sp, 0) as t:
        s = C.state(slug)
    ok(s == {"state": "none"} and t.opens == 1,
       f"no state.json (no cloud run): 'none' at once - one read, no wait ({s}, {t.opens} read)")
    C._put(sp, dict(live, at=time.time()))
    with torn_reads(sp, None) as t:
        a = time.time()
        s = C.state(slug)
        dt = time.time() - a
    ok(s == {"state": "none"} and dt < 2.0,
       f"a state.json that stays unreadable: the same fallback as before ('none') after {t.opens} read(s) in {dt:.2f} s - never a "
       f"long wait")
    # the speed file (.cloud_speed.json, review 2026-11-15): a quote reads it ONCE, never once per offer (the card's quote, the
    # Render click's fresh re-quote and `quote` estimate every offer the provider lists - 15 at RunPod), and so does a run's rent;
    # one that does not parse gives the defaults at once: only _put writes it (a temp file + os.replace - never half a file), so
    # NUL bytes or an empty file (NTFS after a power cut: _put never fsyncs) are damage, never a write in progress. Each read of
    # such a file had waited ~0.3 s (6 reads) for every offer - ~4.6 s per quote with 15 offers - until a later real run rewrote it
    spf = C.SPEED_FILE
    try:
        with open(spf, "rb") as f:
            had = f.read()
    except OSError:
        had = None
    good = {"up_mbps": 37.5, "gpu": {"RTX A5000": {"x": 1.1, "at": "2026-11-15"}}}
    real_est, n_est = C.estimate, [0]

    def count_est(*a, **kw):
        n_est[0] += 1
        return real_est(*a, **kw)
    C.estimate = count_est
    try:
        C._put(spf, good)
        with torn_reads(spf, 0) as t:
            q = C.quote(slug, save=False)
        rows = q.get("offers") or []
        ok(n_est[0] >= 2 and t.opens == 1 and rows and all(o["up_measured"] and o["up_mbps"] == 37.5 for o in rows),
           f"a quote reads the speed file once, not once per offer ({t.opens} read(s) for {n_est[0]} offers) - every offer still at "
           f"this PC's measured upload speed")
        r, rid = C.Run(slug), "7e57da7b"
        r.save = lambda: None
        r.lg, r.todo, r.max_usd = {"runid": rid}, ["1"], 0.001     # every offer over this maximum: refused before any create
        r.pk = {"parts": {"1": {"frames": 1600, "bytes": int(30e6)}}, "unique": {"a" * 64: ("media/s1.mp4", int(30e6))}}
        offers = [CP.Offer(id=f"runpod:t{i}", provider="runpod", gpu="RTX A5000", vcpu=9, ram_gb=24, usd_h=0.27 + i / 100,
                           disk_usd_h=0.005, inet_up_usd_gb=0.0, inet_down_usd_gb=0.0) for i in range(6)]
        n_est[0] = 0
        with torn_reads(spf, 0) as t:
            try:
                r.rent(offers)
                why = "a box was rented"
            except C.Refused as e:
                why = str(e)
        SSH.forget(rid)
        ok(n_est[0] == 6 and t.opens == 1 and r.boxes_tried == 0,
           f"a run's rent reads the speed file once for all its offers ({t.opens} read(s) for {n_est[0]} offers; "
           f"{why.split(' (')[0]})")
        for name, raw in (("NUL bytes", b"\0" * 96), ("nothing (0 bytes)", b"")):
            with open(spf, "wb") as f:
                f.write(raw)
            with torn_reads(spf, 0) as t:
                a = time.time()
                d = C._speed()
                dt = time.time() - a
            ok(d == {} and t.opens == 1,
               f"a speed file of {name} (NTFS after a power cut: damage, never a write in progress): the defaults at once - one "
               f"read, no wait ({t.opens} read(s), {dt * 1000:.0f} ms)")
            n_est[0] = 0
            with torn_reads(spf, 0) as t:
                a = time.time()
                q = C.quote(slug, save=False)
                dt = time.time() - a
            rows = q.get("offers") or []
            ok(t.opens == 1 and rows and not any(o["up_measured"] or o["speed_measured"] for o in rows),
               f"a quote with that speed file: one read for {n_est[0]} offers ({t.opens}), every offer at the defaults - no wait "
               f"per offer ({dt:.2f} s)")
        C._put(spf, good)
        with torn_reads(spf, 1) as t:
            d = C._speed()
        ok(d == good and t.opens == 2,
           f"a speed file locked for its first read (remember_speed's os.replace swapping it in): still read - the race fix stays "
           f"({t.opens} reads)")
        os.remove(spf)
        with torn_reads(spf, 0) as t:
            d = C._speed()
        ok(d == {} and t.opens == 1, f"no speed file (no real run yet): the defaults at once - one read ({t.opens})")
    finally:
        C.estimate = real_est
        if had is None:
            try:
                os.remove(spf)
            except OSError:
                pass
        else:
            with open(spf, "wb") as f:
                f.write(had)
    if not os.environ.get("CLOUD_KEEP"):
        _rm(os.path.join(PROJ, slug))


# ================================================================== C: every failure deletes the box
def _after_fail(slug, name, want_ok, t0, r, boxes_min=1, state=None):
    live = live_boxes()
    ok(r is want_ok, f"{name}: run -> {want_ok} ({r}, {time.time() - t0:.1f} s)")
    ok(not live, f"{name}: no box left running ({[b['id'] for b in live]})")
    ok(locks_free(slug), f"{name}: the render lock + the PC lock released")
    s = st(slug)
    if want_ok:
        ok(s.get("state") == "done", f"{name}: state done ({s.get('state')}: {s.get('error')})")
    else:
        ok(s.get("state") in (state or ("error", "stopped")) and s.get("error") and not s.get("pid"),
           f"{name}: state {s.get('state')} with a plain error ({str(s.get('error'))[:110]})")
    lg = C.ledger(slug)
    b = lg.get("box") or {}
    ok(not b.get("id") or b.get("destroyed") or b.get("state") == "never", f"{name}: the ledger's box is deleted / never made")
    n = len(FK.registry().get("boxes", {}))
    ok(n >= boxes_min, f"{name}: {n} box(es) rented (>= {boxes_min})")
    return s


def fail_case(slug, name, faults, want_ok, boxes_min=1, state=None, **kw):
    fresh(slug)
    reset_fake(faults)
    t0 = time.time()
    r = do_run(slug, **kw)
    return _after_fail(slug, name, want_ok, t0, r, boxes_min, state)


def test_c():
    if not section("C", "every failure deletes the box"):
        return
    slug = make_project("_cloudst_c")
    fail_case(slug, "create 400 x3 (no capacity anywhere)", {"create": ["400", "400", "400"]}, False, boxes_min=0)
    s = fail_case(slug, "create 402 (no balance)", {"create": ["402"]}, False, boxes_min=0)
    ok("balance" in str(s.get("error")), "402: says the balance is the problem")
    jr = json.load(open(os.path.join(PROJ, slug, "job.json"), encoding="utf-8"))
    ok(jr.get("status") == "interrupted" and str(((jr.get("stages") or {}).get("render") or {}).get("detail")).startswith("STOPPED: cloud render"),
       f"a run that stopped: its request reads interrupted under its STOPPED line, never 'running' ({jr.get('status')}, "
       f"{str(((jr.get('stages') or {}).get('render') or {}).get('detail'))[:70]})")
    fail_case(slug, "create 401 (key refused)", {"create": ["401"]}, False, boxes_min=0)
    fail_case(slug, "create 429 once (waits, then rents)", {"create": ["429"]}, True)
    fail_case(slug, "create 500 everywhere", {"create": ["500"] * 12}, False, boxes_min=0)
    fail_case(slug, "create 500 AFTER making a box (found + deleted, next offer)", {"create": ["500_created"]}, True, boxes_min=2)
    calls = FK.registry()["calls"]
    ok(any(c["op"] == "destroy:pc" and c["id"] == "fk1" for c in calls), "the box the failed call made was found and deleted")
    for bf in ("stuck", "error", "exited", "nonvenc", "nossh", "hostkey", "selfkill_fail"):
        fail_case(slug, f"boot {bf} (deleted, the next offer)", {"boot": [bf]}, True, boxes_min=2)
        ok((FK.registry()["boxes"].get("fk1") or {}).get("state") == "gone", f"boot {bf}: the bad box fk1 is gone")
    fail_case(slug, "3 boxes fail to boot (at most 3, then stop)", {"boot": ["nonvenc"] * 4, "prices": FOUR_IN}, False, boxes_min=3)
    ok(len(FK.registry()["boxes"]) == 3, "never more than 3 boxes in a run (4 offers within the ceiling at the run's provider)")
    fail_case(slug, "upload dropped at 50 % (resumed)", {"transport": {"put_drop": 2}}, True)
    fail_case(slug, "a damaged upload (sent again)", {"transport": {"put_corrupt": 1}}, True)
    fail_case(slug, "the box's disk full", {"transport": {"put_full": 8}}, False)
    import studio.enc as ENC
    real_rf = ENC.render_failed
    ENC.render_failed = lambda *a, **k: (_ for _ in ()).throw(AssertionError("enc.render_failed called for a box"))
    try:
        fail_case(slug, "NVENC fails on part 2 (CPU render on the box)", {"box": {"gpu_fail": {"2": 1}}}, True)
        gp = [x[3] for x in FK.renders() if x[2] == 2]
        ok(gp == [True, False], f"part 2: --gpu, then the box's own CPU ({gp}); the member's card never switched off")
        ok(C.ledger(slug)["parts"]["2"].get("gpu") is False, "the ledger says part 2 rendered on the CPU")
    finally:
        ENC.render_failed = real_rf
    fail_case(slug, "a render failing once (the box's retry)", {"box": {"render_fail": {"1": 1}}}, True)
    s = fail_case(slug, "a render failing twice (STOPPED)", {"box": {"render_fail": {"3": 2}}}, False)
    ok("part 3" in str(s.get("error")), "names the part that failed")
    fail_case(slug, "a wrong frame count once (the retry renders it right)", {"box": {"wrong_frames": {"1": 1}}}, True)
    fail_case(slug, "a wrong frame count twice", {"box": {"wrong_frames": {"2": 2}}}, False)
    os.environ["BOX_PART_TIMEOUT_S"] = "3"
    try:
        fail_case(slug, "a hung render (killed after its time limit, the retry)", {"box": {"hang": {"1": 1}}}, True)
    finally:
        os.environ.pop("BOX_PART_TIMEOUT_S", None)
    fail_case(slug, "a download dropped (resumed)", {"transport": {"get_drop": 2}}, True)
    fail_case(slug, "the box does not answer 3 ssh calls in a row (retried: one blip never ends a paid run)",
              {"transport": {"ctl_fail": 3}}, True)
    # (the case above is used up by hello's own knock loop) - the drops land AFTER hello here: have / status / submit go through
    # Run.ctl's CTL_GRACE_S retry (with it reverted to a plain tp.ctl this case fails: a blip deleted a box full of parts)
    real_hello0 = C.Run.hello

    def hello_then_blip(self):
        real_hello0(self)
        FK._put(os.path.join(FK.fdir(), "faults.json"), {"transport": {"ctl_fail": 3}})
    C.Run.hello = hello_then_blip
    try:
        fail_case(slug, "3 ssh calls dropped MID-RUN (Run.ctl retries: one blip never ends a paid run)", {}, True)
    finally:
        C.Run.hello = real_hello0
    for n in (4, 6):                                              # a Wi-Fi drop of a few seconds: every try of a download breaks
        fail_case(slug, f"a download dropped {n}x in a row (resumed within the network grace, never the end)",
                  {"transport": {"get_drop": n}}, True)

    def hello_then_api_down(self):                                # the provider's API blips while the box renders (its 5xx)
        real_hello0(self)
        f = FK.faults()
        f["get_fail"] = 5
        FK._put(os.path.join(FK.fdir(), "faults.json"), f)
    C.Run.hello = hello_then_api_down
    os.environ["BOX_FAKE_RENDER_S"] = "1.5"
    seen0 = OUT.getvalue().count("checking the provider again later")
    try:
        fail_case(slug, "the provider's API down for 5 answers mid-render (the box itself answers: the run goes on)", {}, True)
        ok(OUT.getvalue().count("checking the provider again later") > seen0, "... the API errors really came during the render")
    finally:
        C.Run.hello = real_hello0
        os.environ.pop("BOX_FAKE_RENDER_S", None)
    real_up = C.Run.uploader

    def long_boot(self):                                          # the build + the rent + a slow image pull + hello took an hour
        real_hello0(self)
        self.progress_at = time.time() - 3600

    def slow_first_upload(self):                                  # (no seal yet when pump looks the first time)
        time.sleep(1.0)
        real_up(self)
    C.Run.hello, C.Run.uploader = long_boot, slow_first_upload
    try:
        fail_case(slug, "a long build + boot before the upload (the stall clock starts with the upload, never 'no progress')", {}, True)
    finally:
        C.Run.hello, C.Run.uploader = real_hello0, real_up
    fail_case(slug, "a damaged download (again)", {"transport": {"get_bad": 1}}, True)
    fail_case(slug, "this PC's disk full", {"transport": {"get_full": 1}}, False)
    fresh(slug)
    reset_fake()
    os.environ["BOX_FAKE_RENDER_S"] = "2"

    def stopper():
        if wait_for(lambda: any(os.path.exists(os.path.join(b.get("work") or "-", "renders.jsonl"))
                                for b in FK.registry().get("boxes", {}).values()), 30):
            open(C.stop_path(slug), "w").close()
    th = threading.Thread(target=stopper)
    th.start()
    t0 = time.time()
    r = do_run(slug)
    th.join()
    os.environ.pop("BOX_FAKE_RENDER_S", None)
    _after_fail(slug, "the page's Stop", False, t0, r, state=("stopped",))
    real_hello = C.Run.hello

    def poor_hello(self):
        real_hello(self)
        self.max_usd = 0.0
    C.Run.hello = poor_hello
    try:
        s = fail_case(slug, "over the maximum price", {}, False)
        ok("maximum" in str(s.get("error")), "says the maximum price was reached")
    finally:
        C.Run.hello = real_hello
    fail_case(slug, "a delete failing 3 times (tried again, verified)", {"destroy_fail": 3}, True)
    fresh(slug)
    reset_fake({"destroy_fail": 99, "stub_refuse": 999})          # neither the PC's delete nor the box's own lands
    os.environ["BOX_KILL_TRIES"] = "2"                            # (the fake box gives up its own delete after 2 tries)
    jp = os.path.join(PROJ, slug, "job.json")
    job0 = open(jp, encoding="utf-8").read()
    real_fin = C.finish_video

    def page_finish(sl):                                          # a PAGE run (--finish): app.status done sets the job's video
        j = json.load(open(jp, encoding="utf-8"))                 # BEFORE join() writes box_left
        j["video"] = f"{sl}/out/{sl}.mp4"
        json.dump(j, open(jp, "w", encoding="utf-8"))
        return j["video"]
    C.finish_video = page_finish
    try:
        do_run(slug, finish=True)
    finally:
        os.environ.pop("BOX_KILL_TRIES", None)
        C.finish_video = real_fin
    ok(C.ledger(slug).get("box", {}).get("state") == "box_left", f"a delete that never lands: box_left in the ledger")
    ok(st(slug).get("state") == "box_left" and json.load(open(jp, encoding="utf-8")).get("video"),
       f"... and on the card, also after a page run's app.status done ({st(slug).get('state')}: {str(st(slug).get('error'))[:80]})")
    open(jp, "w", encoding="utf-8").write(job0)
    ok(len(live_boxes()) == 1, "... and the box really is still there")
    FK._put(os.path.join(os.environ["YTA_CLOUD_FAKE_DIR"], "faults.json"), {})
    swept = C.sweep()
    ok(swept and not live_boxes(), f"the sweep deletes it ({swept})")
    ok(st(slug).get("state") != "box_left", "the card no longer says box_left after the sweep")
    # a failed box whose delete is not confirmed (it cannot delete itself either): the run stops there - never a 2nd box while one
    # may still bill - and the card is the red box_left one (not "Not started"); "Delete it now" (stop) deletes it
    # (destroy_fail 5: the failed box's own delete fails, the teardown's retry lands; 10: both fail - the API stays down)
    fresh(slug)
    reset_fake({"boot": ["selfkill_fail"], "destroy_fail": 5, "create": [None, "400", "400"]})
    r = do_run(slug)
    s = st(slug)
    ok(r is False and not live_boxes() and len(FK.registry()["boxes"]) == 1 and s.get("state") == "error"
       and "was deleted" in str(s.get("error")),
       f"a failed box whose delete is not confirmed at once: no 2nd box, the teardown's retry deletes it ({str(s.get('error'))[:90]})")
    fresh(slug)
    reset_fake({"boot": ["selfkill_fail"], "destroy_fail": 10, "create": [None, "400", "400"]})
    r = do_run(slug)
    s = st(slug)
    ok(r is False and s.get("state") == "box_left" and len(live_boxes()) == 1,
       f"a failed box that could not be confirmed deleted: the card is box_left ({s.get('state')}: {str(s.get('error'))[:90]})")
    ok(len(FK.registry()["boxes"]) == 1 and "was deleted" not in str(s.get("error")),
       "... no 2nd box is rented while it may still bill, and nothing says 'deleted'")
    ok(locks_free(slug), "... the render lock + the PC lock released")
    msg = C.stop(slug)
    ok(not live_boxes() and st(slug).get("state") != "box_left", f"... 'Delete it now' (stop) deletes it ({msg})")
    # 'Delete it now' on a box_left card that names an EARLIER failed box (lg['left']) while the last box was deleted fine
    fresh(slug)
    reset_fake()
    ok(do_run(slug) is True, "(a finished run)")
    lg = C.ledger(slug)
    dl = int(time.time() + 3600)
    lab = C.label_of(lg["runid"], dl)
    FK._put(os.path.join(FK.fdir(), "faults.json"), {"boot": ["stuck"]})
    prov = FK.FakeProvider("runpod")
    extra = prov.create(prov.offers({})[0], {"image": "x", "disk_gb": 40, "env": {}, "label": lab})
    lg.setdefault("left", []).append({"id": extra, "label": lab, "provider": "runpod", "deadline": dl})
    C._put(C.run_path(slug), lg)
    C.set_state(slug, state="box_left", label=lab, provider="runpod", deadline=dl, error="test")
    msg = C.stop(slug)
    ok(FK.registry()["boxes"][extra]["state"] == "gone" and st(slug).get("state") == "done",
       f"'Delete it now' deletes an EARLIER unconfirmed box of the run too; the card goes back to done ({msg}; {st(slug).get('state')})")
    # the network's price counts against the maximum (Vast bills it): $1000/GB here -> no box fits $3, nothing is rented
    s = fail_case(slug, "the network's price counts against the maximum (nothing rented)", {"net_usd_gb": 1000}, False, boxes_min=0)
    ok("maximum" in str(s.get("error")) and not FK.registry()["boxes"], f"... says the maximum ({str(s.get('error'))[:90]})")
    # Ctrl+C while the create call is in flight: the provider made the box but its id never came back - found by its label, deleted
    s = fail_case(slug, "Ctrl+C while the create call is in flight (the box it made is found by its label)", {"create": ["kbi_created"]},
                  False, state=("stopped",))
    ok((FK.registry()["boxes"].get("fk1") or {}).get("by") == "pc" and "was deleted" in str(s.get("error")),
       "... the PC deleted the box the cut-off call made, and only then the card says so")
    # a 2nd Ctrl+C (or closing the window) while the box is being deleted: the delete still lands, the card never lies
    real_dv, real_dl, real_ctl = C.destroy_verified, C.Run.download, SSH.LocalTransport.ctl
    for where in ("delete", "bye"):
        hits = [0]

        def dl_boom(self, *a, **k):
            raise KeyboardInterrupt("test: Ctrl+C")

        def dv_once(*a, **k):
            hits[0] += 1
            if hits[0] == 1:
                raise KeyboardInterrupt("test: a 2nd Ctrl+C while deleting")
            return real_dv(*a, **k)

        def ctl_bye(self, cmd, *a, **k):
            if cmd == "bye" and not hits[0]:
                hits[0] += 1
                raise KeyboardInterrupt("test: a 2nd Ctrl+C during the bye")
            return real_ctl(self, cmd, *a, **k)
        C.Run.download = dl_boom
        if where == "delete":
            C.destroy_verified = dv_once
        else:
            SSH.LocalTransport.ctl = ctl_bye
        try:
            s = fail_case(slug, f"a 2nd Ctrl+C during the {where} (the delete still lands)", {}, False, state=("stopped",))
        finally:
            C.Run.download, C.destroy_verified, SSH.LocalTransport.ctl = real_dl, real_dv, real_ctl
        b = C.ledger(slug).get("box") or {}
        ok(hits[0] >= 1 and b.get("state") in ("deleted", "box_left"), f"... the 2nd Ctrl+C landed; the ledger's box is {b.get('state')}")
        ok(b.get("state") == "deleted" or "was deleted" not in str(s.get("error")), "... the card says 'deleted' only when it is")
    for meth in ("build", "rent", "wait_ready", "hello", "uploader", "download", "join"):
        real = getattr(C.Run, meth)

        def boom(self, *a, **k):
            raise KeyboardInterrupt("test")
        setattr(C.Run, meth, boom)
        try:
            fail_case(slug, f"Ctrl+C during {meth}", {}, False, boxes_min=0 if meth in ("build", "rent") else 1, state=("stopped",))
        finally:
            setattr(C.Run, meth, real)


# ================================================================== D: the PC dies -> the box deletes itself
def _sh():
    for c in (r"C:\Program Files\Git\bin\sh.exe", shutil.which("sh")):
        if c and os.path.isfile(c):
            return c
    return None


def _ytabox_module(work):
    import importlib.util
    os.environ["WORK"] = work
    spec = importlib.util.spec_from_file_location("ytabox_t", os.path.join(ROOT, "cloudbox", "ytabox.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    os.environ.pop("WORK", None)
    return m


PAGE_STAGES = [("upload", "Voice-over"), ("transcribe", "Transcribe voice"), ("plan", "Plan shots"), ("fetch", "Find footage"),
               ("review", "Footage review"), ("build", "Build scenes"), ("render", "Render video"), ("join", "Finish")]


def page_job(slug, jid):
    """projects/<slug>/job.json as the studio page writes a request (an id, its 8 stages, runner claude), its edit done: Claude
    reported the line check - the My videos card shows it "running" at Footage review"""
    done = {"upload", "transcribe", "plan", "fetch", "review"}
    j = {"id": jid, "slug": slug, "title": slug, "created": time.time(), "status": "running", "stage": "review",
         "options": {"sfx": False, "runner": "claude"},
         "stages": {k: {"label": lb, "status": "done" if k in done else "pending", "pct": 100 if k in done else 0, "detail": ""}
                    for k, lb in PAGE_STAGES}}
    with open(os.path.join(PROJ, slug, "job.json"), "w", encoding="utf-8") as f:
        json.dump(j, f, indent=1)
    return j


def card(jid):
    """what the page's My videos card gets: GET /api/jobs/<id> = app.jobs.sync_disk() + view(job, True) (app/server.py job())"""
    from app import jobs as J
    J.sync_disk()
    return J.view(J.JOBS[jid], True) if jid in J.JOBS else {}


def test_d():
    if not section("D", "the PC dies: the box deletes itself"):
        return
    slug = make_project("_cloudst_d")
    fresh(slug)
    reset_fake()
    page_job(slug, "cloudstd")                                   # (a request of the page: its card must not read "running" for ever)
    C.quote(slug)
    env = dict(os.environ, YTA_CLOUD_TEST_PREBUILT="1", BOX_HB_LOST_S="2", BOX_PICKUP_S="3", BOX_FAKE_RENDER_S="4",
               YTA_CLOUD_FAKE_API=FK.api_base())
    pick = C._j(C.quote_path(slug))["pick"]
    p = subprocess.Popen([sys.executable, "-m", "studio.cloud", slug, "run", "--yes", "--offer", pick], cwd=ROOT, env=env,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    got = wait_for(lambda: any(os.path.exists(os.path.join(b.get("work") or "-", "renders.jsonl"))
                               for b in FK.registry().get("boxes", {}).values()), 40)
    ok(got, "the run (its own process) rented a box that is rendering")
    if not got:
        p.kill()
        print(p.communicate(timeout=10)[0].decode("utf-8", "replace")[-1500:])
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
    else:
        p.kill()
    try:
        OUT.write(p.communicate(timeout=10)[0].decode("utf-8", "replace"))
    except Exception:                                         # noqa: BLE001
        pass
    t0 = time.time()
    gone = wait_for(lambda: not live_boxes(), 40)
    b = list(FK.registry()["boxes"].values())[0] if FK.registry()["boxes"] else {}
    ok(gone and b.get("by") == "box", f"the PC was killed mid-render -> the box deleted ITSELF ({b.get('by')}, {time.time() - t0:.1f} s)")
    ev = open(os.path.join(b.get("work", "-"), "events.log"), encoding="utf-8").read() if b.get("work") else ""
    ok("KILL hb_lost" in ev, "... because the PC's heartbeat was lost (the watchdog)")
    seen = [json.loads(l) for l in open(os.path.join(os.environ["YTA_CLOUD_FAKE_DIR"], "stub_seen.jsonl"), encoding="utf-8")]
    ok(seen and all(x["auth"] == f"Bearer {b.get('token')}" for x in seen if x["id"] == b.get("id")),
       "the box used its own BOX-scoped token on the provider's API (never the member's key)")
    # the crashed console run's REQUEST (2026-11-14: taskkill /F left job.json "running 70% - cloud render: 0 of 4 parts back, 3
    # rendering" for hours): the page's poll alone (GET /api/jobs -> sync_disk) writes the stop down - interrupted, its stage
    # STOPPED, progress.json too - and the card's cloud box is the stopped one (Resume)
    jd = {}

    def interrupted():
        jd.update(card("cloudstd"))
        return jd.get("status") == "interrupted"
    ok(wait_for(interrupted, 25, 0.5), f"a crashed console run: the page's poll shows its request interrupted, not running "
                                       f"({jd.get('status')} at {jd.get('stage')})")
    rs = (jd.get("stages") or {}).get("render") or {}
    pr = ((C._j(os.path.join(PROJ, slug, "progress.json"), {}) or {}).get("steps") or {}).get("render") or {}
    ok(jd.get("stage") == "render" and rs.get("status") == "error" and str(rs.get("detail")).startswith("STOPPED: cloud render")
       and str(pr.get("detail")).startswith("STOPPED: cloud render"),
       f"  ... its Render video stage says STOPPED (the card, progress.json): {str(rs.get('detail'))[:110]}")
    sj = C._j(C.state_path(slug), {}) or {}
    ok(sj.get("state") == "error" and sj.get("crashed") and not sj.get("pid"),
       f"  ... and the cloud card's state.json is written down as stopped ({sj.get('state')}, crashed {sj.get('crashed')})")
    # `status` once the box deleted itself: the provider no longer lists it -> never "its box deletes itself by HH:MM" again
    sl = C.status_lines(slug)
    ok(not any("deletes itself by" in x for x in sl) and any(x.startswith("BOX:") and "deleted" in x for x in sl),
       "`status` after the box deleted itself: 'deleted' (the provider no longer lists it), never 'deletes itself by HH:MM' - "
       + " | ".join(x for x in sl if x.startswith(("WHY", "BOX"))))
    cs = C.state(slug)
    ok(cs.get("state") == "error" and not cs.get("orphan") and "deletes itself" not in str(cs.get("error")),
       f"  ... and the card: stopped, no 'Delete the box now' for a box that is gone ({str(cs.get('error'))[:90]})")
    try:
        from app import status as AST
        chk = AST.check(slug)
    except BaseException as e:                                   # noqa: BLE001
        chk = [f"check raised {type(e).__name__}: {e}"]
    ok(any(x.startswith("REQUEST: interrupted") for x in chk) and any(x.startswith("CLOUD RENDER: error") for x in chk)
       and "cloud render stopped" in chk[-1],
       "  ... app.status check ('is my video stuck?'): the request interrupted, the cloud render stopped - " + chk[-1][:120])
    wait_for(lambda: C.state(slug).get("state") not in C.BUSY_STATES, 15)       # (8 s of grace: a run may be between two writes)
    st0 = C.state(slug)
    ok(st0.get("state") not in C.BUSY_STATES, f"the card shows the dead run as stopped ({st0.get('state')}: {str(st0.get('error'))[:90]})")
    C.quote(slug)
    r = do_run(slug, resume=True, quote=False)
    ok(r is True and len(FK.registry()["boxes"]) == 2, "the resume after the death renders the rest on a new box")
    jd2 = card("cloudstd")
    ok(jd2.get("status") == "running" and ((jd2.get("stages") or {}).get("join") or {}).get("pct") == 100
       and "WHY" not in " ".join(C.status_lines(slug)),
       f"  ... its request runs again to the join, the old stop line gone from `status` ({jd2.get('status')} at {jd2.get('stage')})")
    # a request the console moved on with since (another step) is never marked by an old run's crash - only the cloud card is
    sp, jp = C.state_path(slug), os.path.join(PROJ, slug, "job.json")
    C._put(sp, dict(C._j(sp, {}) or {}, state="rendering", pid=4194300, at=time.time() - 60))   # (a pid no process has)
    jx = json.load(open(jp, encoding="utf-8"))
    jx.update(status="running", stage="fetch")
    with open(jp, "w", encoding="utf-8") as f:
        json.dump(jx, f)
    jd3 = card("cloudstd")
    ok(jd3.get("status") == "running" and jd3.get("stage") == "fetch" and C.state(slug).get("state") == "error",
       f"  ... a request that moved on to another step is not touched by an old run's crash ({jd3.get('status')} at {jd3.get('stage')})")
    # Channel Autopilot's heavy-jobs count reads job.json with no page open: a crashed run is written down there too
    jx = json.load(open(jp, encoding="utf-8"))
    jx.update(status="running", stage="render")
    jx["stages"]["render"].update(status="running", detail="cloud render: 1 of 3 parts back, 2 rendering, 3 of 3 uploaded")
    with open(jp, "w", encoding="utf-8") as f:
        json.dump(jx, f)
    C._put(sp, {**{k: v for k, v in (C._j(sp, {}) or {}).items() if k != "crashed"}, "state": "rendering", "pid": 4194296,
                "at": time.time() - 60})
    from studio import autopilot as AP
    AP.heavy_jobs()
    ja = json.load(open(jp, encoding="utf-8"))
    ok(ja.get("status") == "interrupted", f"  ... Channel Autopilot's heavy-jobs count (no page open) writes a crashed run's request down "
                                          f"too - never a heavy job nothing runs ({ja.get('status')})")
    reset_fake()
    os.environ["BOX_NO_PC_S"] = "1"
    try:
        prov = FK.FakeProvider("runpod")
        bid = prov.create(prov.offers({})[0], {"image": "x", "disk_gb": 40, "env": {"BOX_DEADLINE": str(int(time.time() + 3600))},
                                               "label": "ytacloud-test"})
        ok(wait_for(lambda: FK.registry()["boxes"][bid]["state"] == "gone", 30) and FK.registry()["boxes"][bid]["by"] == "box",
           "NO_PC: no hello from the PC -> the box deletes itself")
    finally:
        os.environ.pop("BOX_NO_PC_S", None)
    reset_fake()
    prov = FK.FakeProvider("runpod")
    bid = prov.create(prov.offers({})[0], {"image": "x", "disk_gb": 40, "env": {"BOX_DEADLINE": str(int(time.time() - 5))}, "label": "ytacloud-d"})
    ok(wait_for(lambda: FK.registry()["boxes"][bid]["state"] == "gone", 20) and FK.registry()["boxes"][bid]["by"] == "box",
       "a box booting past its deadline deletes itself at once (a restart never extends its life)")
    w = os.path.join(TMP, "wd")
    os.makedirs(os.path.join(w, "parts", "a"), exist_ok=True)
    m = _ytabox_module(w)
    m.HB_LOST_S, m.PICKUP_S, m.DONE_IDLE_S, m.NO_PC_S = 10, 10, 5, 100
    m._put_json(m.W("boot.json"), {"started": time.time(), "deadline": int(time.time() + 1000)})
    ok(m.watchdog_tick() is None, "watchdog: a fresh box waits for the PC")
    m._touch(m.W("hello"))
    m._touch(m.W("hb"))
    m._put_json(m.W("parts", "a", "job.json"), {"k": 1, "sig": "a" * 64, "frames": 3, "state": "rendering"})
    ok(m.watchdog_tick() is None, "watchdog: a part rendering, the PC there -> go on")
    old = time.time() - 15
    os.utime(m.W("hb"), (old, old))
    ok(m.watchdog_tick() is None and os.path.exists(m.W("draining")), "watchdog: heartbeat lost -> no new parts, the running one finishes")
    m._put_json(m.W("parts", "a", "job.json"), {"k": 1, "sig": "a" * 64, "frames": 3, "state": "done"})
    ok(m.watchdog_tick() is None, "watchdog: a finished part waits for its pickup")
    old = time.time() - 25
    os.utime(m.W("hb"), (old, old))
    ok(m.watchdog_tick() == "hb_lost", "watchdog: no pickup within HB_LOST + PICKUP -> delete")
    m._put_json(m.W("parts", "a", "job.json"), {"k": 1, "sig": "a" * 64, "frames": 3, "state": "fetched"})
    old = time.time() - 6
    os.utime(m.W("hb"), (old, old))
    ok(m.watchdog_tick() == "done", "watchdog: everything fetched + idle -> delete (DONE)")
    m._touch(m.W("hb"))
    m._touch(m.W("bye"))
    ok(m.watchdog_tick() == "bye", "watchdog: bye -> delete")
    os.remove(m.W("bye"))
    m._put_json(m.W("boot.json"), {"started": time.time(), "deadline": int(time.time() - 1)})
    ok(m.watchdog_tick() == "deadline", "watchdog: the deadline -> delete")
    sh = _sh()
    if not sh:
        ok(True, "kill.sh: no sh on this PC - skipped (the image build runs it)")
        return
    for mode in ("now", "loop"):
        reset_fake({"boot": ["stuck"]})                          # a box with NO agent: only kill.sh can delete it
        prov = FK.FakeProvider("runpod")
        bid = prov.create(prov.offers({})[0], {"image": "x", "disk_gb": 40, "env": {}, "label": f"ytacloud-k{mode}"})
        tok = FK.registry()["boxes"][bid]["token"]
        kenv = {k: v for k, v in os.environ.items() if not k.startswith(("RUNPOD", "VAST"))}
        kw = os.path.join(TMP, "kw")
        os.makedirs(kw, exist_ok=True)
        kenv.update(BOX_PROVIDER="fake", BOX_FAKE="1", BOX_API_BASE=FK.api_base(), BOX_ID=bid, BOX_TOKEN=tok, WORK=kw.replace("\\", "/"),
                    BOX_DEADLINE=str(int(time.time() + 2)), BOX_KILL_POLL_S="1", BOX_KILL_TRIES="3", TMPDIR=TMP.replace("\\", "/"))
        r = subprocess.run([sh, os.path.join(ROOT, "cloudbox", "kill.sh").replace("\\", "/"), mode], env=kenv, capture_output=True,
                           text=True, timeout=90)
        ok(wait_for(lambda: FK.registry()["boxes"][bid]["state"] == "gone", 10) and FK.registry()["boxes"][bid]["by"] == "box",
           f"kill.sh {mode} (sh + curl, no Python): the box deleted through the provider's API (rc {r.returncode} {r.stderr[-120:]})")
        ok(not glob.glob(os.path.join(TMP, ".ytakill.*")), f"kill.sh {mode}: its header file (the box token) is gone")


# ================================================================== P: a dead run is written down whoever looks first
def cloud_job(slug, jid, line="cloud render: 0 of 3 parts back, 2 rendering"):
    """job.json of a page request whose Render video stage shows a cloud run's own line (Run.st writes it): "running 70%" """
    j = page_job(slug, jid)
    j.update(status="running", stage="render")
    j["stages"]["build"].update(status="done", pct=100)
    j["stages"]["render"].update(status="running", pct=70, detail=line)
    with open(os.path.join(PROJ, slug, "job.json"), "w", encoding="utf-8") as f:
        json.dump(j, f, indent=1)


def _req(slug):
    """(the request's status, its Render video line) as job.json says"""
    j = C._j(os.path.join(PROJ, slug, "job.json"), {}) or {}
    return j.get("status"), str(((j.get("stages") or {}).get("render") or {}).get("detail") or "")


def _kill_tree(p):
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
    else:
        p.kill()
    try:
        p.wait(10)
    except Exception:                                             # noqa: BLE001
        pass


def _stuck_box(runid):
    """a fresh fake world with ONE box that has no agent (it never deletes itself) -> (its id, label, deadline)"""
    reset_fake({"boot": ["stuck"]})
    prov = FK.FakeProvider("runpod")
    dl = time.time() + 3600
    lab = C.label_of(runid, dl)
    return prov.create(prov.offers({})[0], {"image": "x", "disk_gb": 40, "env": {}, "label": lab}), lab, dl


def test_p():
    if not section("P", "a dead run is written down whoever looks first: `stop` before state(), the page's Stop in the 8 s grace, "
                        "its pid given to another program, its box gone by itself on the page's card"):
        return
    slug = "_cloudst_p"
    root = os.path.join(PROJ, slug)
    _rm(root)
    os.makedirs(os.path.join(root, "out", "cloud"))
    MADE.append(slug)
    sp, rl = C.state_path(slug), os.path.join(SSH.home(), "run.lock")
    early = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])   # (3: a process that started BEFORE the card's
    helpers = [early]                                                                   #  last write - the run itself)
    try:
        # ---- 1 `python -m studio.cloud <slug> stop` BEFORE anything called state() (the PC died; the editor-export skill's stop,
        #      no page open): stop() wrote "stopped" over the busy card and the request read "running 70%" for ever (review 2026-11-14)
        reset_fake()
        cloud_job(slug, "cloudstp")
        C._put(sp, {"state": "rendering", "pid": 4194292, "pct": 70, "detail": "0 of 3 parts back, 2 rendering", "at": time.time() - 600})
        C._put(C.run_path(slug), {"state": "running", "runid": "0badc0de", "box": {}})
        rc, out = _main_out([slug, "stop"])
        s, line = _req(slug)
        jd = card("cloudstp")
        ok(rc == 0 and s == "interrupted" and line.startswith("STOPPED: cloud render") and jd.get("status") == "interrupted",
           f"`stop` first after a crash (nothing read state() before): the request interrupted, its line STOPPED ({s}: {line[:60]})")
        ok(C.state(slug).get("state") not in C.BUSY_STATES, "  ... and the cloud card is no busy one")
        # ---- 2 the page's Stop 2 s after the dead run's last write (state() still gives it its 8 s of grace), its box still live
        bid, lab, dl = _stuck_box("0badc0df")
        cloud_job(slug, "cloudstp")
        C._put(C.run_path(slug), {"state": "running", "runid": "0badc0df", "box": {"id": bid, "provider": "runpod", "label": lab,
                                                                                   "deadline": dl, "gpu": "A40", "state": "ready"}})
        C._put(sp, {"state": "rendering", "pid": 4194288, "pct": 70, "detail": "0 of 3 parts back, 2 rendering", "at": time.time() - 2})
        g = C.state(slug).get("state")
        r = C.stop(slug)
        s, line = _req(slug)
        ok(g == "rendering" and "deleted" in r and not live_boxes() and s == "interrupted" and line.startswith("STOPPED: cloud render"),
           f"the page's Stop 2 s after a dead run's last write (state() still in its grace: {g}): its box deleted ({r}), the request "
           f"interrupted ({s})")
        # ---- 3 the run's pid given to another program (a PC restart): the card read "rendering" for ever, Resume refused, the
        #      request "running" (review 2026-11-14) - that process started AFTER the card's last write, the run's own heartbeats
        #      (run.lock, its render lock) are stale
        reset_fake()
        other = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])
        helpers.append(other)
        cloud_job(slug, "cloudstp")
        C._put(C.run_path(slug), {"state": "running", "runid": "0badc0e0", "box": {}})
        old = time.time() - 3 * 3600
        lk = os.path.join(root, f".render.{other.pid}.lock")
        with open(lk, "w") as f:
            f.write(f"{other.pid} {old:.0f}")
        os.utime(lk, (old, old))
        C._put(rl, {"pid": other.pid, "slug": slug, "at": time.time()})           # a fresh heartbeat of the run (a clock set back)
        C._put(sp, {"state": "rendering", "pid": other.pid, "pct": 70, "detail": "0 of 3 parts back, 2 rendering", "at": old})
        g1 = C.state(slug).get("state")
        ok(g1 == "rendering" and _req(slug)[0] == "running",
           f"a pid whose process started after the card's last write, the run's own run.lock fresh: still running ({g1})")
        os.utime(rl, (old, old))                                                   # the dead run's stale run.lock
        s3 = C.state(slug)
        s, line = _req(slug)
        why = C.readiness(slug)[1]
        ok(s3.get("state") == "error" and s3.get("crashed") and s == "interrupted" and line.startswith("STOPPED: cloud render")
           and not any("running right now" in w for w in why),
           f"the dead run's pid now another program's (started after the card's last write, no heartbeat): written down as stopped "
           f"({s3.get('state')}, the request {s}) - Resume allowed")
        os.remove(rl)
        from studio.animindex import proc_started
        b0 = proc_started(early.pid) or time.time()
        wait_for(lambda: time.time() > b0 + 12, 20, 0.5)
        cloud_job(slug, "cloudstp")
        C._put(sp, {"state": "rendering", "pid": early.pid, "pct": 70, "detail": "0 of 3 parts back, 2 rendering", "at": b0 + 3})
        g3 = C.state(slug).get("state")
        ok(g3 == "rendering" and _req(slug)[0] == "running",
           f"the run's own process (started before the card's last write), no fresh heartbeat (a PC that slept): still running ({g3})")
        C._put(sp, {"state": "stopped", "pid": None, "at": time.time()})
        # ---- 4 the page's card of a dead run whose box deleted itself (its watchdog): "its box deletes itself by HH:MM" and Delete it
        #      now stayed until someone ran `status` (review 2026-11-14) - GET /api/cloud asks the provider in the background
        from flask import Flask
        from app import cloudexport_api as API
        app = Flask(__name__)
        app.register_blueprint(API.bp)
        c = app.test_client()
        API._SWEEP["at"] = time.time() + 3600                    # (no background sweep in the middle of these checks)
        bid, lab, dl = _stuck_box("0badc0e1")
        C._put(C.run_path(slug), {"state": "running", "runid": "0badc0e1", "box": {"id": bid, "provider": "runpod", "label": lab,
                                                                                   "deadline": dl, "gpu": "A40", "state": "ready"}})
        C._put(sp, {"state": "rendering", "pid": 4194284, "at": time.time() - 1800})
        getattr(C, "_GONE_AT", {}).clear()

        def view():
            return (c.get(f"/api/cloud?slug={slug}&state=1").get_json() or {}).get("state") or {}
        v1 = view()
        time.sleep(2)                                            # (the card's background ask of a box the provider still lists)
        v2 = view()
        ok(v1.get("orphan") and v2.get("orphan") and "deletes itself by" in str(v2.get("error"))
           and not (C.ledger(slug).get("box") or {}).get("destroyed"),
           f"a dead run's card while its box is still listed: Delete it now + 'deletes itself by' stay ({str(v2.get('error'))[-40:]})")
        FK._destroy(bid, "box")                                  # its watchdog deleted it: the provider no longer lists it
        getattr(C, "_GONE_AT", {}).clear()
        vv = {}

        def gone():
            vv.clear()
            vv.update(view())
            return not vv.get("orphan") and "deletes itself" not in str(vv.get("error"))
        ok(wait_for(gone, 10, 0.5) and (C.ledger(slug).get("box") or {}).get("gone") == "itself",
           f"  ... once it deleted itself, the card's next polls drop Delete it now + 'deletes itself by' - no `status` run "
           f"({vv.get('orphan')}: {str(vv.get('error'))[:70]})")
        API._SWEEP["at"] = 0.0
    finally:
        for h in helpers:
            _kill_tree(h)
        for p in (rl,):
            try:
                os.remove(p)
            except OSError:
                pass
        reset_fake()


# ================================================================== W: the My videos card follows a page's cloud run, to done
def js_code(src):
    """a page script with its comments taken out - strings, template literals (their ${...} too) and regexes kept as they are"""
    out, i, n, stack, prev = [], 0, len(src), [["code", 0]], ""
    while i < n:
        c, top = src[i], stack[-1]
        if top[0] == "tpl":                                    # inside `...`: ${ opens code, ` closes
            if c == "\\":
                out.append(src[i:i + 2])
                i += 2
                continue
            if src.startswith("${", i):
                stack.append(["code", 0])
                out.append("${")
                i += 2
                prev = "{"
                continue
            if c == "`":
                stack.pop()
                prev = "`"
            out.append(c)
            i += 1
            continue
        if src.startswith("//", i) or src.startswith("/*", i):
            j = src.find("\n", i) if src[i + 1] == "/" else src.find("*/", i + 2) + 2
            i = n if j < (2 if src[i + 1] == "*" else 0) else j
            continue
        if c in "'\"":                                         # a string: to its closing quote
            j = i + 1
            while j < n and src[j] != c and src[j] != "\n":
                j += 2 if src[j] == "\\" else 1
            out.append(src[i:j + 1])
            i, prev = j + 1, c
            continue
        if c == "/" and (prev == "" or prev in "(,=:[!&|?{};+-*%<>~^"):   # a regex literal
            j, cls = i + 1, False
            while j < n and src[j] != "\n" and (cls or src[j] != "/"):
                cls = (cls or src[j] == "[") and src[j] != "]"
                j += 2 if src[j] == "\\" else 1
            out.append(src[i:j + 1])
            i, prev = j + 1, "/"
            continue
        if c == "`":
            stack.append(["tpl"])
        elif c == "{":
            top[1] += 1
        elif c == "}":
            if top[1] == 0 and len(stack) > 1:
                stack.pop()                                    # the end of a ${...}: back in the template
            else:
                top[1] -= 1
        out.append(c)
        if not c.isspace():
            prev = c
        i += 1
    return "".join(out)


def page_scripts(path):
    html = open(path, encoding="utf-8").read()
    return "\n".join(js_code(m.group(1)) for m in re.finditer(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", html, re.S))


def test_w():
    if not section("W", "the My videos card follows a page's cloud run live, to done (its 3-s poll, job.json from progress.json)"):
        return
    # the page polls My videos every 3 s (GET /api/jobs + the open card): from 2026-11-04 to 2026-11-14 that line sat INSIDE a //
    # comment, so a card showed the step it had when the tab opened - a cloud render's "waiting for the A40 box to start (0 min)"
    # to its end, "running 68 %" over a finished video
    code = page_scripts(os.path.join(ROOT, "app", "static", "index.html"))
    ok("async function refreshList(){" in code and "function render(j){" in code and "setInterval(()=>{if(!$(\"#pReap\").hidden)" in code,
       "(the page's scripts read with their comments taken out - its code is all there)")
    ok(re.search(r"(?<![\w.])setInterval\(refresh,3000\)", code) is not None and re.search(r"(?<![\w.])refreshList\(\);", code),
       "the page polls My videos every 3 s - setInterval(refresh,3000) is code, not inside a comment")
    slug = make_project("_cloudst_w")
    fresh(slug)
    reset_fake()
    jid = "cloudstw"
    page_job(slug, jid)
    from studio import progress as PG
    samples, halt = [], threading.Event()

    def poll():                                                  # the page's GET /api/jobs/<id> every ~0.2 s while the run runs
        while not halt.is_set():
            p1 = PG.load(slug)
            v = card(jid)
            samples.append((p1, v, PG.load(slug)))
            time.sleep(0.2)
    real_run = subprocess.run

    def no_sound(args, *a, **kw):                                # --finish's sound pass: left out (no voice to mix, never a music
        if "studio.sounddesign" in [str(x) for x in args]:       # download) - app.status done after it runs for real
            return subprocess.CompletedProcess(args, 1, "", "")
        return real_run(args, *a, **kw)
    th = threading.Thread(target=poll, daemon=True)
    th.start()
    subprocess.run = no_sound
    try:
        r = do_run(slug, finish=True)                            # the page's run: run --yes --offer <pick> --finish
    finally:
        subprocess.run = real_run
        time.sleep(0.5)
        halt.set()
        th.join(10)
    v = card(jid)
    ok(r is True and C.state(slug).get("state") == "done", f"(the page's run ended: {C.state(slug).get('state')})")

    def line(p):                                                 # progress.json's current step -> (page stage, %, detail)
        cur = p.get("current")
        s = (p.get("steps") or {}).get(cur) or {}
        return (PG.PAGE.get(cur), s.get("pct"), s.get("detail")) if cur else None
    live = [(p1, x, p2) for p1, x, p2 in samples if x.get("status") == "running" and (line(p1) or line(p2))]   # (from the run's 1st line)
    seen = [(x["stage"], (x["stages"].get(x["stage"]) or {}).get("pct"), (x["stages"].get(x["stage"]) or {}).get("detail")) for _, x, _ in live]
    off = [s for (p1, _, p2), s in zip(live, seen) if s not in (line(p1), line(p2))]
    ok(live and len(off) <= max(1, len(live) // 10),
       f"while it runs, the card's stage, % and line are progress.json's ({len(live) - len(off)} of {len(live)} polls; "
       f"off: {off[:2]})")
    rl = []
    for st_, _, d in seen:
        if st_ == "render" and d and d not in rl:
            rl.append(d)
    # (the fake box rents in a blink: a busy PC's poll can miss "renting" and first see "waiting for the ... box to start" - either
    #  proves the card followed the box's start; 2026-11-14, the 64-suite lane under load)
    ok(len(rl) >= 4 and any("renting" in d or "box to start" in d for d in rl) and any("parts back" in d for d in rl)
       and any("downloading" in d for d in rl),
       f"  ... it follows the run live: {len(rl)} render lines, renting -> parts back -> downloading ({' | '.join(rl[:3])} ...)")
    ok(any(st_ == "join" for st_, _, _ in seen), "  ... and the join + QC on this PC (Finish)")
    pq = ((PG.load(slug).get("steps") or {}).get("qc") or {})
    stg = v.get("stages") or {}
    ok(v.get("status") == "done" and all((stg.get(k) or {}).get("status") == "done" for k, _ in PAGE_STAGES)
       and v.get("video") == f"{slug}/out/{slug}.mp4" and (stg.get("join") or {}).get("detail") == pq.get("detail"),
       f"at the end the card is done: every stage done, the video, Finish = progress.json's QC line ({v.get('status')}, "
       f"{(stg.get('join') or {}).get('detail')})")


# ================================================================== K: a RunPod box deletes itself through GraphQL (2026-11-14)
K_POD = "k7podid0abc123"
K_KEY = "rpa_KBOXdummy" + "0123456789abcdefGHIJKLMNOPQRST"     # a DUMMY pod-scoped key (never a real one, never printed)
K_GQL = "https://api.runpod.io/graphql"
K_POD_Q = 'query { pod(input: {podId: "%s"}) { id desiredStatus } }' % K_POD
K_TERM_Q = 'mutation { podTerminate(input: {podId: "%s"}) }' % K_POD
K_STOP_Q = 'mutation { podStop(input: {podId: "%s"}) { id desiredStatus } }' % K_POD
K_DOWN = "down"


class _KStop(Exception):
    """ends a stubbed kill() loop: "landed" (the 1-hour sleep after a delete that landed) or "tries" (the planned tries used up)"""


def _k_urlopen(plan, seen):
    """urllib.request.urlopen for the box agent - NO network: every request recorded; ONLY a POST to RunPod's GraphQL URL gets the
    next planned answer ((status, a dict / a text) or K_DOWN), anything else gets no answer, as on a dead network"""
    import urllib.error

    class Resp:
        def __init__(self, code, raw):
            self.status, self.raw = code, raw

        def read(self, *a):
            return self.raw

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def urlopen(req, timeout=None, **kw):
        seen.append({"m": req.get_method(), "url": req.full_url, "auth": req.get_header("Authorization") or "",
                     "ct": req.get_header("Content-type") or "", "body": req.data.decode("utf-8") if req.data else ""})
        if req.get_method() != "POST" or req.full_url != K_GQL or not plan:
            raise urllib.error.URLError("no answer (selftest)")
        item = plan.pop(0)
        if item == K_DOWN:
            raise urllib.error.URLError("no answer (selftest)")
        code, data = item
        raw = (json.dumps(data) if isinstance(data, (dict, list)) else str(data or "")).encode("utf-8")
        if code >= 400:
            raise urllib.error.HTTPError(req.full_url, code, "refused", {}, io.BytesIO(raw))
        return Resp(code, raw)
    return urlopen


def _k_call(m, fn, plan):
    """fn() of the box agent with urllib.request.urlopen stubbed -> (its result, the requests it sent)"""
    import urllib.request
    seen, real = [], urllib.request.urlopen
    urllib.request.urlopen = _k_urlopen(list(plan), seen)
    try:
        return fn(), seen
    finally:
        urllib.request.urlopen = real


def _k_kill(m, plan, tries=4, outlive=0):
    """m.kill() as on a real RunPod box (FAKE off: the real loop), urllib and its back-off sleeps stubbed: it ends at the delete that
    landed (its 1-hour sleep) or after `tries` sleeps -> (how it ended, the requests, the sleeps, its events.log). outlive = how many
    of those 1-hour sleeps the box survives first (a "deleted" answer that was wrong: the container is still there an hour later)"""
    sleeps, real_t, lived = [], m.time, [0]

    def sleep(s):
        if s < 1:                                             # (_put_json's own short waits)
            return time.sleep(s)
        sleeps.append(s)
        if s >= 3600:
            if lived[0] >= outlive:
                raise _KStop("landed")
            lived[0] += 1
        if len(sleeps) >= tries:
            raise _KStop("tries")

    class T:
        pass
    t = T()
    t.time, t.strftime, t.sleep = time.time, time.strftime, sleep
    for f in ("killing", "events.log"):
        try:
            os.remove(m.W(f))
        except OSError:
            pass

    def run():
        try:
            m.kill("selftest")
            return "returned"
        except _KStop as e:
            return str(e)
    m.time = t
    try:
        end, seen = _k_call(m, run, plan)
    finally:
        m.time = real_t
    try:
        log = open(m.W("events.log"), encoding="utf-8").read()
    except OSError:
        log = ""
    return end, seen, sleeps, log


def _k_query(x):
    """the GraphQL query a recorded request sent ("" for anything that is not a POST of a JSON {"query": ...})"""
    try:
        return json.loads(x["body"]).get("query", "") if x["m"] == "POST" else ""
    except (ValueError, AttributeError):
        return ""


def _k_shape(x, q):
    """one request = a POST of exactly {"query": q} to RunPod's GraphQL URL, JSON, the box key ONLY in the Bearer header"""
    try:
        body = json.loads(x["body"])
    except ValueError:
        body = None
    return (x["m"] == "POST" and x["url"] == K_GQL and body == {"query": q} and x["auth"] == f"Bearer {K_KEY}"
            and "application/json" in x["ct"])


_K_CURL = r'''#!/bin/sh
# the cloud selftest's stand-in curl - NO network: records each call ($KSTUB/call.N: method, url, headers, data; a header read
# from a file is marked @), answers from $KSTUB/plan (one "code|body" line per call, the last line again when they run out)
out=""; w=""; m=GET; d=""; u=""; h=""
while [ $# -gt 0 ]; do
  case "$1" in
    -o) out=$2; shift;;
    -w) w=$2; shift;;
    -X) m=$2; shift;;
    -d|--data|--data-raw|--data-binary) d=$2; shift;;
    -H) case "$2" in @*) h="$h@$(cat "${2#@}")|";; *) h="$h$2|";; esac; shift;;
    --max-time|-m) shift;;
    -*) ;;
    *) u=$1;;
  esac
  shift
done
n=$(( $(cat "$KSTUB/n" 2>/dev/null || echo 0) + 1 )); echo "$n" > "$KSTUB/n"
printf '%s\n' "$m" "$u" "$h" "$d" > "$KSTUB/call.$n"
line=$(sed -n "${n}p" "$KSTUB/plan"); [ -n "$line" ] || line=$(tail -n 1 "$KSTUB/plan")
[ -n "$out" ] && printf '%s' "${line#*|}" > "$out"
[ -n "$w" ] && printf '%s' "${line%%|*}"
exit 0
'''
_K_FALLBACK = '#!/bin/sh\nprintf \'%s\\n\' "$(basename "$0") $*" >> "$KSTUB/fallbacks"\nexit 1\n'
# the stand-in sleep: records the seconds and returns at once; the KSLEEPS-th one ends kill.sh (its parent) - the way to run kill.sh
# WITHOUT BOX_FAKE (its real `sleep 3600; continue` after a delete it was told landed) and still stop it
_K_SLEEP = ('#!/bin/sh\nprintf \'%s\\n\' "$1" >> "$KSTUB/sleeps"\n'
            '[ "$(wc -l < "$KSTUB/sleeps")" -ge "${KSLEEPS:-1000000}" ] && kill -TERM "$PPID"\nexit 0\n')
# runs kill.sh with the stubs FIRST on its PATH (Git's sh.exe puts its own bin folders first, so PATH is set inside the shell) - and
# never at all unless curl / python3 / runpodctl / pkill / sleep ARE the stubs (exit 97): a real RunPod call is impossible from this test
_K_WRAP = ('d=$(cygpath -u "$1" 2>/dev/null || printf %s "$1"); PATH="$d:$PATH"; export PATH; '
           'for c in curl python3 runpodctl pkill sleep; do [ "$(command -v $c)" = "$d/$c" ] || exit 97; done; exec sh "$2" "$3"')


def test_k():
    if not section("K", "a RunPod box deletes itself through GraphQL with its pod-scoped key (REST answered it 403, 2026-11-14)"):
        return
    names = ("BOX_PROVIDER", "RUNPOD_POD_ID", "RUNPOD_API_KEY", "CONTAINER_ID", "CONTAINER_API_KEY", "BOX_FAKE", "BOX_API_BASE")
    old = {k: os.environ.get(k) for k in names}
    allreq, logs = [], []
    try:
        for k in names:
            os.environ.pop(k, None)
        os.environ.update(BOX_PROVIDER="runpod", RUNPOD_POD_ID=K_POD, RUNPOD_API_KEY=K_KEY)
        w = os.path.join(TMP, "k_box")
        os.makedirs(w, exist_ok=True)
        m = _ytabox_module(w)                                 # FAKE off: the agent exactly as a RunPod box runs it
        m._pids_kill = lambda: None                           # (never a pkill on the PC that runs this suite)
        # ---- selfcheck: ONE GraphQL pod query; "ok" only for 2xx + no errors + data.pod.id == its own id
        r, seen = _k_call(m, m.selfcheck, [(200, {"data": {"pod": {"id": K_POD, "desiredStatus": "RUNNING"}}})])
        allreq += seen
        ok(r == "ok" and len(seen) == 1 and _k_shape(seen[0], K_POD_Q),
           f"selfcheck (RunPod): exactly ONE POST to {K_GQL} with the pod query for its own id, the key only in the Bearer header "
           f"-> ok on its own id ({r}, {[(x['m'], x['url']) for x in seen]})")
        for what, ans, want in (
                ("a GraphQL errors body at HTTP 200 (data null)", (200, {"errors": [{"message": "Unauthorized"}], "data": None}), "fail:gql"),
                ("errors next to its own pod", (200, {"errors": [{"message": "Something went wrong"}], "data": {"pod": {"id": K_POD}}}),
                 "fail:gql"),
                ("another pod's id", (200, {"data": {"pod": {"id": "otherpod999xyz", "desiredStatus": "RUNNING"}}}), "fail:gql"),
                ("no pod (data.pod null, no errors)", (200, {"data": {"pod": None}}), "fail:gql"),
                ("an answer that is not JSON", (200, "<html>bad gateway</html>"), "fail:gql"),
                ("HTTP 403", (403, {"errors": [{"message": "forbidden"}]}), "fail:403"),
                ("no answer", K_DOWN, "fail:0")):
            r, seen = _k_call(m, m.selfcheck, [ans])
            allreq += seen
            ok(r == want and len(seen) == 1 and _k_shape(seen[0], K_POD_Q),
               f"selfcheck (RunPod): {what} -> {want} after its one GraphQL POST ({r})")
        # ---- kill: mutation podTerminate; deleted = 2xx + no errors + data; podStop after the 3rd failure; for ever
        end, seen, sleeps, log = _k_kill(m, [(200, {"data": {"podTerminate": None}})])
        allreq += seen
        logs.append(log)
        ok(end == "landed" and len(seen) == 1 and _k_shape(seen[0], K_TERM_Q) and "KILL: deleted by the provider" in log,
           f"kill (RunPod): ONE POST of mutation podTerminate for its own id (the Bearer header) -> deleted, it stops asking "
           f"({end}, {len(seen)} call(s))")
        echo = f"Something went wrong (key {K_KEY})"           # a GraphQL error that echoes the key: never in the log
        err = (200, {"errors": [{"message": echo, "path": ["podTerminate"]}], "data": None})
        stop_ok = (200, {"data": {"podStop": {"id": K_POD, "desiredStatus": "EXITED"}}})
        end, seen, sleeps, log = _k_kill(m, [err, err, err, stop_ok, err], tries=4)
        allreq += seen
        logs.append(log)
        qs = [_k_query(x) for x in seen]
        ok(end == "tries" and qs == [K_TERM_Q] * 3 + [K_STOP_Q, K_TERM_Q] and all(_k_shape(x, q) for x, q in zip(seen, qs))
           and sleeps == [2.0, 4.0, 8.0, 16.0] and "deleted by the provider" not in log,
           f"kill (RunPod): a GraphQL errors body at HTTP 200 = NOT deleted: asked again with back-off, after the 3rd failure "
           f"mutation podStop for its own id, then the delete again ({len(seen)} calls, back-off {sleeps})")
        other = []
        for what, ans in (("data null, no errors", (200, {"data": None})), ("unauthorized", (200, {"errors": [{"message": "Unauthorized"}]})),
                          ("'API key not found' (not the pod)", (200, {"errors": [{"message": "API key not found"}], "data": None})),
                          ("HTTP 500", (500, "Internal Server Error")), ("HTTP 401", (401, {"errors": [{"message": "unauthorized"}]})),
                          ("not JSON", (200, "<html></html>")), ("no answer", K_DOWN)):
            end, seen, sleeps, log = _k_kill(m, [ans], tries=1)
            allreq += seen
            logs.append(log)
            if not (end == "tries" and len(seen) == 1 and _k_shape(seen[0], K_TERM_Q)):
                other.append(what)
        ok(not other, f"kill (RunPod): data null / unauthorized / 'API key not found' / HTTP 500 / 401 / not JSON / no answer = not "
                      f"deleted either (asked again) {other}")
        gone = []
        for ans in ((200, {"errors": [{"message": "Pod not found"}], "data": None}),
                    (200, {"errors": [{"message": f"pod {K_POD} does not exist"}]}),
                    (200, {"errors": [{"message": f"Pod '{K_POD}' not found."}]}),
                    (200, {"errors": [{"message": "This pod has already been terminated"}], "data": {"podTerminate": None}})):
            end, seen, sleeps, log = _k_kill(m, [ans], tries=2)
            allreq += seen
            logs.append(log)
            if not (end == "landed" and len(seen) == 1 and _k_shape(seen[0], K_TERM_Q) and "already gone" in log):
                gone.append(ans[1]["errors"][0]["message"])
        ok(not gone, f"kill (RunPod): a WHOLE GraphQL error message of the closed set at HTTP 2xx ('pod not found' / 'pod <its own "
                     f"id> does not exist' / 'this pod has already been terminated') = already gone - done after one call {gone}")
        # NOT the pod gone (asked again in 2 s, never an hour's wait): another thing missing after "pod", another pod's id, no pod
        # ACCESS, the gone words at a non-2xx status, a 404 (RunPod's GraphQL URL never answers 404 for a pod: that is the URL not
        # answering), the words only in an error's extensions
        wrong = []
        for what, ans in (("'Pod API key not found'", (200, {"errors": [{"message": "Pod API key not found"}], "data": None})),
                          ("'pod machine not found'", (200, {"errors": [{"message": "pod machine not found"}], "data": None})),
                          ("'pod network volume not found'", (200, {"errors": [{"message": "pod network volume not found"}]})),
                          ("'pod template not found'", (200, {"errors": [{"message": "pod template not found"}]})),
                          ("another pod's id", (200, {"errors": [{"message": "pod otherpod999xyz not found"}]})),
                          ("'You have no pod access'", (200, {"errors": [{"message": "You have no pod access"}]})),
                          ("'Pod not found or you do not have access'",
                           (200, {"errors": [{"message": "Pod not found or you do not have access"}]})),
                          ("HTTP 500 'pod not found'", (500, {"errors": [{"message": "pod not found"}]})),
                          ("HTTP 401 'pod not found'", (401, {"errors": [{"message": "pod not found"}]})),
                          ("HTTP 404 HTML", (404, "<html>404 Not Found</html>")), ("HTTP 404 empty", (404, "")),
                          ("HTTP 404 'not found'", (404, {"errors": [{"message": "not found"}]})),
                          ("only in extensions", (200, {"errors": [{"message": "Something went wrong",
                                                                    "extensions": {"detail": "pod 7 user not found"}}]}))):
            end, seen, sleeps, log = _k_kill(m, [ans], tries=1)
            allreq += seen
            logs.append(log)
            if not (end == "tries" and len(seen) == 1 and _k_shape(seen[0], K_TERM_Q) and sleeps == [2.0]
                    and "deleted by the provider" not in log):
                wrong.append(what)
        ok(not wrong, f"kill (RunPod): 'Pod API key not found' / 'pod machine (network volume, template) not found' / another pod's "
                      f"id / no pod access / 'pod not found' at HTTP 500 or 401 / a 404 / the words only in extensions = NOT gone: "
                      f"asked again in 2 s (judged gone wrongly: {wrong})")
        n404 = (404, "<html>404 Not Found</html>")
        end, seen, sleeps, log = _k_kill(m, [n404, n404, n404, stop_ok, n404], tries=4)
        allreq += seen
        logs.append(log)
        qs = [_k_query(x) for x in seen]
        ok(end == "tries" and qs == [K_TERM_Q] * 3 + [K_STOP_Q, K_TERM_Q] and sleeps == [2.0, 4.0, 8.0, 16.0],
           f"kill (RunPod): a GraphQL URL that keeps answering 404 = a failure: back-off, mutation podStop after the 3rd "
           f"({len(seen)} calls, sleeps {sleeps})")
        # a "deleted" the box OUTLIVES (still running an hour later) was wrong: the stop at once, no such answer believed again
        gmsg = (200, {"errors": [{"message": "Pod not found"}], "data": None})
        end, seen, sleeps, log = _k_kill(m, [gmsg, stop_ok, gmsg, gmsg, stop_ok, gmsg], tries=3, outlive=1)
        allreq += seen
        logs.append(log)
        qs = [_k_query(x) for x in seen]
        ok(end == "tries" and qs == [K_TERM_Q, K_STOP_Q, K_TERM_Q, K_TERM_Q, K_STOP_Q] and sleeps == [3600, 2.0, 4.0]
           and "still running an hour" in log,
           f"kill (RunPod): still running an hour after 'already gone' -> mutation podStop at once, then the delete again with "
           f"back-off, 'gone' never believed again, podStop again after the 3rd ({len(seen)} calls {[q[:14] for q in qs]}, sleeps "
           f"{sleeps})")
        # a FULL /work disk: the "killing" marker cannot be written (ENOSPC) - the delete is still sent
        import builtins
        import errno

        def full_open(p, *a, **kw):
            if os.path.basename(str(p)).startswith("killing.") and str(p).endswith(".tmp"):
                builtins.open(p, *a, **kw).close()            # the file is made, its write fails: Linux on a full disk
                raise OSError(errno.ENOSPC, "No space left on device")
            return builtins.open(p, *a, **kw)

        def pk_fail():
            raise OSError(errno.ENOSPC, "No space left on device")
        m.open, real_pk = full_open, m._pids_kill
        m._pids_kill = pk_fail
        try:
            end, seen, sleeps, log = _k_kill(m, [(200, {"data": {"podTerminate": None}})])
        except Exception as e:                                # noqa: BLE001 - the bug: kill() raised before any delete
            end, seen, log = f"raised {type(e).__name__}: {e}", [], ""
        finally:
            del m.open
            m._pids_kill = real_pk
        allreq += seen
        logs.append(log)
        ok(end == "landed" and len(seen) == 1 and _k_shape(seen[0], K_TERM_Q) and "deleted by the provider" in log
           and not glob.glob(m.W("killing*")),
           f"kill (RunPod): the box's disk FULL (the 'killing' marker and the process stop raise ENOSPC) -> the delete is still sent "
           f"and lands, no half-written marker left ({end}, {len(seen)} call(s))")
        joined = "\n".join(logs)
        bad = [x["url"] for x in allreq if K_KEY in x["url"] or K_KEY in x["body"]]
        ok(allreq and not bad and K_KEY not in joined and K_KEY[4:20] not in joined
           and re.search(r"HTTP 200[^\n]*Something went wrong", joined),
           f"the pod-scoped key in no URL, no request body, no events.log line: the log says the HTTP status and the first GraphQL "
           f"error message, the key scrubbed out of it ({len(allreq)} requests, {len(bad)} with the key)")
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    # ---- kill.sh (sh + curl, NO Python) the same way, curl / python3 / runpodctl / pkill stubbed
    sh = _sh()
    if not sh:
        ok(True, "kill.sh (RunPod): no sh on this PC - skipped (the image build runs it)")
        return
    stub = os.path.join(TMP, "k_stub")
    bin_, kwork, ktmp = os.path.join(stub, "bin"), os.path.join(stub, "work"), os.path.join(stub, "tmp")
    for d in (bin_, kwork, ktmp):
        os.makedirs(d, exist_ok=True)
    for name, src in (("curl", _K_CURL), ("python3", _K_FALLBACK), ("runpodctl", _K_FALLBACK), ("pkill", "#!/bin/sh\nexit 0\n"),
                      ("sleep", _K_SLEEP)):
        with open(os.path.join(bin_, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(src)
        os.chmod(os.path.join(bin_, name), 0o755)
    killsh = os.path.join(ROOT, "cloudbox", "kill.sh").replace("\\", "/")

    def ksh(plan, pod=K_POD, tries=3, real_loop=0):
        """kill.sh now with the stubs; real_loop=N: WITHOUT BOX_FAKE (the real box's loop), ended by the N-th sleep"""
        for f in glob.glob(os.path.join(stub, "*")) + glob.glob(os.path.join(kwork, "*")) + glob.glob(os.path.join(ktmp, ".*")):
            if os.path.isfile(f):
                os.remove(f)
        with open(os.path.join(stub, "plan"), "w", encoding="utf-8", newline="\n") as f:
            f.write("".join(p + "\n" for p in plan))
        kenv = {k: v for k, v in os.environ.items() if not k.startswith(("RUNPOD", "VAST", "BOX_", "CONTAINER", "KSLEEPS"))}
        kenv.update(BOX_PROVIDER="runpod", RUNPOD_POD_ID=pod, RUNPOD_API_KEY=K_KEY,
                    KSTUB=stub.replace("\\", "/"), WORK=kwork.replace("\\", "/"), TMPDIR=ktmp.replace("\\", "/"))
        kenv.update(KSLEEPS=str(real_loop)) if real_loop else kenv.update(BOX_FAKE="1", BOX_KILL_TRIES=str(tries))
        r = subprocess.run([sh, "-c", _K_WRAP, "_", bin_, killsh, "now"], env=kenv, capture_output=True, text=True, timeout=120)
        calls = []
        for i in range(1, 50):
            p = os.path.join(stub, f"call.{i}")
            if not os.path.isfile(p):
                break
            ln = open(p, encoding="utf-8").read().split("\n") + ["", "", "", ""]
            calls.append({"m": ln[0], "url": ln[1], "h": ln[2], "d": ln[3]})
        try:
            evl = open(os.path.join(kwork, "events.log"), encoding="utf-8").read()
        except OSError:
            evl = ""
        return r, calls, evl

    def kshape(c, q):
        try:
            body = json.loads(c["d"])
        except ValueError:
            body = None
        return (c["m"] == "POST" and c["url"] == K_GQL and body == {"query": q} and f"@Authorization: Bearer {K_KEY}" in c["h"]
                and "application/json" in c["h"] and K_KEY not in c["url"] + c["d"])

    def kq(c):
        try:
            return json.loads(c["d"]).get("query", "")
        except (ValueError, AttributeError):
            return ""

    r, calls, evl = ksh(["200|" + json.dumps({"data": {"podTerminate": None}})])
    ok(r.returncode == 0 and len(calls) == 1 and kshape(calls[0], K_TERM_Q) and "deleted by the provider" in evl
       and not os.listdir(ktmp),
       f"kill.sh (RunPod, sh + curl): ONE POST of mutation podTerminate for its own id, the key from a header FILE -> deleted, it "
       f"stops; its temp files gone (rc {r.returncode}, {len(calls)} call(s) {r.stderr[-100:]})")
    err = "200|" + json.dumps({"errors": [{"message": "Something went wrong"}], "data": None})
    stop_ok = "200|" + json.dumps({"data": {"podStop": {"id": K_POD, "desiredStatus": "EXITED"}}})
    r, calls, evl = ksh([err, err, err, stop_ok, err], tries=3)
    fb_p = os.path.join(stub, "fallbacks")
    wait_for(lambda: os.path.isfile(fb_p) and len(open(fb_p, encoding="utf-8").read().splitlines()) >= 2, 10)
    fb = open(fb_p, encoding="utf-8").read() if os.path.isfile(fb_p) else ""
    qs = [kq(c) for c in calls]
    ok(r.returncode == 1 and qs == [K_TERM_Q] * 3 + [K_STOP_Q] and all(kshape(c, q) for c, q in zip(calls, qs))
       and "python3 -I /opt/ytabox/ytabox.py kill kill.sh" in fb and f"runpodctl remove pod {K_POD}" in fb
       and "deleted by the provider" not in evl and not os.listdir(ktmp),
       f"kill.sh (RunPod): a GraphQL errors body at HTTP 200 = NOT deleted: asked again, after the 3rd failure mutation podStop + "
       f"the python3 and runpodctl ways (rc {r.returncode}, {len(calls)} calls)")
    other = []
    for what, ans in (("data null", "200|" + json.dumps({"data": None})),
                      ("'API key not found'", "200|" + json.dumps({"errors": [{"message": "API key not found"}], "data": None})),
                      ("HTTP 401", "401|" + json.dumps({"errors": [{"message": "unauthorized"}]})), ("no answer", "000|")):
        r, calls, evl = ksh([ans], tries=1)
        if not (r.returncode == 1 and len(calls) == 1 and kshape(calls[0], K_TERM_Q) and "deleted by" not in evl):
            other.append(what)
    gone = []
    for ans in ("200|" + json.dumps({"errors": [{"message": "Pod not found"}], "data": None}),
                "200|" + json.dumps({"errors": [{"message": "This pod has already been terminated"}]}),
                "200|" + json.dumps({"errors": [{"message": f"pod {K_POD} does not exist"}]}),
                "200|" + json.dumps({"errors": [{"message": f"Pod '{K_POD}' not found."}]})):
        r, calls, evl = ksh([ans], tries=1)
        if not (r.returncode == 0 and len(calls) == 1 and kshape(calls[0], K_TERM_Q) and "already gone" in evl):
            gone.append(json.loads(ans[4:])["errors"][0]["message"])
    ok(not other and not gone, f"kill.sh (RunPod): data null / 'API key not found' / 401 / no answer = not deleted; a whole message "
                               f"of the closed set at 2xx ('pod not found' / 'already terminated' / 'pod <its own id> does not exist') = "
                               f"already gone (not deleted wrongly: {other}, not gone wrongly: {gone})")
    # NOT gone - the same answers as the agent's (ytabox.py) check: only an error's "message", only 2xx, only the closed set
    wrong = []
    for what, ans in (("'Pod API key not found'", "200|" + json.dumps({"errors": [{"message": "Pod API key not found"}], "data": None})),
                      ("'pod machine not found'", "200|" + json.dumps({"errors": [{"message": "pod machine not found"}]})),
                      ("'pod network volume not found'", "200|" + json.dumps({"errors": [{"message": "pod network volume not found"}]})),
                      ("'pod template not found'", "200|" + json.dumps({"errors": [{"message": "pod template not found"}]})),
                      ("another pod's id", "200|" + json.dumps({"errors": [{"message": "pod otherpod999xyz not found"}]})),
                      ("'You have no pod access'", "200|" + json.dumps({"errors": [{"message": "You have no pod access"}]})),
                      ("HTTP 500 'pod not found'", "500|" + json.dumps({"errors": [{"message": "pod not found"}]})),
                      ("HTTP 401 'pod not found'", "401|" + json.dumps({"errors": [{"message": "pod not found"}]})),
                      ("HTTP 404 HTML", "404|<html>404 Not Found</html>"), ("HTTP 404 empty", "404|"),
                      ("only in extensions", "200|" + json.dumps({"errors": [{"message": "Something went wrong",
                                                                              "extensions": {"detail": "pod 7 user not found"}}]}))):
        r, calls, evl = ksh([ans], tries=1)
        if not (r.returncode == 1 and len(calls) == 1 and kshape(calls[0], K_TERM_Q) and "deleted by" not in evl):
            wrong.append(what)
    ok(not wrong, f"kill.sh (RunPod): 'Pod API key not found' / 'pod machine (network volume, template) not found' / another pod's id "
                  f"/ no pod access / 'pod not found' at HTTP 500 or 401 / a 404 / the words only in extensions = NOT gone, asked "
                  f"again (judged gone wrongly: {wrong})")
    spaced = json.dumps({"errors": [{"message": "Pod not found"}], "data": None}, indent=2).replace("\n", " ")
    r, calls, evl = ksh(["200|" + spaced], tries=1)
    ok(r.returncode == 0 and len(calls) == 1 and "already gone" in evl,
       f"kill.sh (RunPod): 'Pod not found' in a spaced-out answer ({spaced[:40]}...) = already gone (rc {r.returncode})")
    n404 = "404|<html>404 Not Found</html>"
    r, calls, evl = ksh([n404, n404, n404, stop_ok], tries=3)
    wait_for(lambda: os.path.isfile(fb_p) and len(open(fb_p, encoding="utf-8").read().splitlines()) >= 2, 10)
    fb = open(fb_p, encoding="utf-8").read() if os.path.isfile(fb_p) else ""
    qs = [kq(c) for c in calls]
    ok(r.returncode == 1 and qs == [K_TERM_Q] * 3 + [K_STOP_Q] and "python3 -I /opt/ytabox/ytabox.py kill kill.sh" in fb
       and f"runpodctl remove pod {K_POD}" in fb and "deleted by" not in evl,
       f"kill.sh (RunPod): a GraphQL URL that keeps answering 404 = a failure: after the 3rd mutation podStop + the python3 and "
       f"runpodctl ways (rc {r.returncode}, {len(calls)} calls)")
    # the REAL box loop (no BOX_FAKE): a "gone" the box outlives (still running after its sleep 3600) was wrong -> the stop + the
    # other ways at once, then the delete again with back-off, never believed again
    gmsg = "200|" + json.dumps({"errors": [{"message": "Pod not found"}], "data": None})
    r, calls, evl = ksh([gmsg, stop_ok, gmsg, gmsg, stop_ok, gmsg], real_loop=3)
    wait_for(lambda: os.path.isfile(fb_p) and len(open(fb_p, encoding="utf-8").read().splitlines()) >= 4, 10)
    fb = open(fb_p, encoding="utf-8").read() if os.path.isfile(fb_p) else ""
    sl_p = os.path.join(stub, "sleeps")
    sl = open(sl_p, encoding="utf-8").read().split() if os.path.isfile(sl_p) else []
    qs = [kq(c) for c in calls]
    ok(qs == [K_TERM_Q, K_STOP_Q, K_TERM_Q, K_TERM_Q, K_STOP_Q] and sl == ["3600", "2", "4"] and fb.count("python3 -I") == 2
       and fb.count(f"runpodctl remove pod {K_POD}") == 2 and "still running an hour" in evl,
       f"kill.sh (RunPod, the real loop): still running an hour after 'already gone' -> mutation podStop + python3 + runpodctl at "
       f"once, then the delete again with back-off, 'gone' never believed again ({len(calls)} calls {[q[:14] for q in qs]}, sleeps "
       f"{sl})")
    r, calls, evl = ksh(["200|" + json.dumps({"data": {"podTerminate": None}})], pod='x"}) { id } } #')
    ok(r.returncode == 1 and not calls, f"kill.sh (RunPod): a pod id that is not letters / digits never goes into a GraphQL query "
                                        f"(rc {r.returncode}, {len(calls)} calls)")


# ================================================================== E: never pay twice + the price guard
def test_e():
    if not section("E", "never pay twice, the price guard"):
        return
    slug = make_project("_cloudst_e")
    fresh(slug)
    reset_fake()
    real = C.Run.download
    n = [0]

    def two_then_stop(self, k, row):
        real(self, k, row)
        n[0] += 1
        if n[0] == 2:
            raise KeyboardInterrupt("test: stop after 2 parts")
    C.Run.download = two_then_stop
    try:
        r = do_run(slug)
    finally:
        C.Run.download = real
    ok(r is False and not live_boxes(), "interrupted after 2 parts are back: the box deleted")
    lg = C.ledger(slug)
    have = sorted(int(k) for k, v in lg["parts"].items() if v["state"] == "downloaded")
    ok(len(have) == 2, f"the ledger: 2 parts downloaded ({have})")
    left = [k for k in (1, 2, 3) if k not in have]
    before = FK.renders()
    r = do_run(slug, resume=True)
    ok(r is True and st(slug).get("state") == "done", f"resume -> done ({st(slug).get('error')})")
    new = [x for x in FK.renders() if x not in before]
    boxes = sorted(FK.registry()["boxes"].values(), key=lambda b: b["created"])
    ok(len(boxes) == 2, "the resume rented ONE new box")
    ok({x[2] for x in new} == set(left), f"the new box rendered ONLY part(s) {left} ({sorted({x[2] for x in new})})")
    blobs2 = set(os.listdir(os.path.join(boxes[-1]["work"], "blobs")))
    for k in have:
        sha = PK._sha(os.path.join(PROJ, f"{slug}_p{k}", "hf", "media", f"s{k}.mp4"))
        ok(sha not in blobs2, f"part {k}'s clip was never uploaded again")
    cnt = {}
    for _, sig, k, gpu in FK.renders():
        cnt[k] = cnt.get(k, 0) + 1
    ok(all(cnt[k] == 1 for k in have), f"the parts already back were rendered exactly once ({cnt})")
    nbox = len(FK.registry()["boxes"])
    r = do_run(slug, resume=True)
    ok(r is True and len(FK.registry()["boxes"]) == nbox, "a run with every part already here rents nothing")
    slug2 = make_project("_cloudst_e2")
    fresh(slug2)
    reset_fake()
    real_td, real_dl = C.Run.teardown, C.Run.download
    n = [0]

    def dead(timeout=120):
        """the crashed run's process is gone, every thread of it with it: this in-process stand-in waits for the run's uploader
        thread (a daemon that only the stubbed teardown would halt) - else it saves the ledger after the test changed it. 2026-11-29:
        with the box's share-sized queue (BOX_VCPU 7: one part at a time) part 1 came back while that thread still submitted part
        3, and its save put the box's old deadline back (the 'near its deadline' case below carried on with the box)"""
        late = [t_ for t_ in threading.enumerate() if t_.name == "cloud-upload" and t_.is_alive()]
        for t_ in late:
            t_.join(timeout)
        return len(late)

    def die(self, k, row):
        real_dl(self, k, row)
        n[0] += 1
        if n[0] == 1:
            raise KeyboardInterrupt("test: the PC dies")
    C.Run.teardown = lambda self, why: setattr(self, "torn", True)
    C.Run.download = die
    try:
        do_run(slug2)
    finally:
        C.Run.teardown, C.Run.download = real_td, real_dl
    dead()
    ok(len(live_boxes()) == 1, "a PC death without its teardown leaves the box alive (its watchdog would end it)")
    r = do_run(slug2, resume=True, quote=False)
    ok(r is True and len(FK.registry()["boxes"]) == 1, "the resume carried on with the SAME box (nothing new rented, no new quote)")
    cnt = {}
    for _, sig, k, gpu in FK.renders():
        cnt[k] = cnt.get(k, 0) + 1
    ok(all(v == 1 for v in cnt.values()) and len(cnt) == 3, f"... and every part was rendered exactly once ({cnt})")
    ok(not live_boxes(), "... then deleted")

    def crash_run(sl, at):
        """the run's process dies (no teardown) right after part `at` is downloaded -> its box stays alive"""
        fresh(sl)
        reset_fake()
        m = [0]

        def die_at(self, k, row):
            real_dl(self, k, row)
            m[0] += 1
            if m[0] == at:
                raise KeyboardInterrupt("test: the PC dies")
        C.Run.teardown = lambda self, why: setattr(self, "torn", True)
        C.Run.download = die_at
        try:
            do_run(sl)
        finally:
            C.Run.teardown, C.Run.download = real_td, real_dl
        crash_run.late = dead()                            # (nothing of the dead run writes its ledger after this)
        return len(live_boxes()) == 1
    # the provider's API blips exactly when the resume asks about the box: the box's ssh address in the ledger still answers -
    # carried on with, never a 2nd box renting next to it (its parts paid twice)
    ok(crash_run(slug2, 1), "(a crash leaves the box alive)")
    FK._put(os.path.join(FK.fdir(), "faults.json"), {"get_fail": 3})
    r = do_run(slug2, resume=True, quote=False)
    ok(r is True and len(FK.registry()["boxes"]) == 1 and not live_boxes(),
       f"a resume whose provider check fails (an API blip): the SAME box over its ssh address, no 2nd box ({len(FK.registry()['boxes'])})")
    # the earlier box is too near its deadline to carry on: it is DELETED (verified) before a new one is rented, never walked away from
    ok(crash_run(slug2, 1), "(a crash leaves the box alive)")
    lg2 = C.ledger(slug2)
    lg2["box"]["deadline"] = int(time.time() + 60)
    C._put(C.run_path(slug2), lg2)
    r = do_run(slug2, resume=True)
    bx = sorted(FK.registry()["boxes"].values(), key=lambda b: b["created"])
    ok(r is True and len(bx) == 2 and bx[0]["state"] == "gone" and bx[0]["by"] == "pc" and bx[0]["destroyed"] <= bx[1]["created"]
       and not live_boxes(), "a resume whose earlier box is near its deadline: that box is deleted BEFORE a new one is rented "
       f"(the crashed run's uploader still running at its crash: {crash_run.late})")
    # every part already here, the crashed run's box still alive: the resume deletes it (it was never set as the run's box)
    ok(crash_run(slug2, 3), "(a crash after the last part leaves the box alive)")
    r = do_run(slug2, resume=True, quote=False)
    ok(r is True and not live_boxes() and len(FK.registry()["boxes"]) == 1,
       "every part already here + the crashed run's box alive: the resume deletes that box (verified)")
    ok(not os.path.isdir(SSH.run_dir(C.ledger(slug2)["runid"])), "... and only then forgets the run's keys")
    # 2026-11-22: a resume onto a live box whose parts are already rendered - the uploader thread re-submits them (the box answers
    # "cached") while the main loop downloads them; an answer landing AFTER a part's download set its ledger row back to
    # "rendered": the run waited for a part already on this PC (the box: "fetched") until its stall guard deleted the box, and the
    # next resume paid to render that part again. Here every cached answer is held until the main loop has downloaded that part
    ok(crash_run(slug2, 1), "(a crash leaves the box alive)")
    wait_for(lambda: len([p_ for p_ in os.listdir(os.path.join(live_boxes()[0]["work"], "parts")) if (C._j(os.path.join(
        live_boxes()[0]["work"], "parts", p_, "job.json"), {}) or {}).get("state") in ("done", "fetched")]) == 3 if live_boxes() else True,
        timeout=60, step=0.3)
    real_ctl, held = C.Run.ctl, []

    def late_cached(self, cmd, data=None, timeout=120):
        r_ = real_ctl(self, cmd, data, timeout)
        if cmd == "submit" and r_.get("cached"):
            k_ = str((data or {}).get("k"))
            held.append(k_)
            wait_for(lambda: (self.lg.get("parts") or {}).get(k_, {}).get("state") == "downloaded", timeout=30, step=0.05)
        return r_
    C.Run.ctl = late_cached
    try:
        r = do_run(slug2, resume=True, quote=False)
    finally:
        C.Run.ctl = real_ctl
    lg2 = C.ledger(slug2)
    ok(r is True and held and all(v.get("state") == "downloaded" for v in lg2["parts"].values()) and not live_boxes(),
       f"a resume whose uploader's 'cached' answer lands after the part's download: never a step back from downloaded - the run "
       f"ends (held {held}; {st(slug2).get('error')})")
    # 2026-11-23 (review of the resume race): a downloaded part whose part.mp4 is gone, or no longer the downloaded one (a local
    # render wrote over it), kept its "downloaded" row (the same signature) - the resume skipped it and counted it as back: the box
    # was deleted and the join failed on the missing file (or joined the local one) after the box had rendered it - paid, on every
    # resume. Now both are rendered and downloaded again and the run ends done
    p1, p2, p3 = (os.path.join(PROJ, f"{slug2}_p{k}", "out", "part.mp4") for k in (1, 2, 3))
    other = None
    try:
        os.remove(p2)
        shutil.copyfile(p1, p3)                                  # (other bytes than the downloaded ones: part 1's)
        other = PK._sha(p3)
    except OSError as e:
        print(f"  (the parts of the resume before are not all here: {e})")
    before = FK.renders()
    r = do_run(slug2, resume=True)
    new = sorted({x[2] for x in FK.renders() if x not in before})
    rows = C.ledger(slug2).get("parts") or {}
    got3 = bool(other) and os.path.isfile(p3) and PK._sha(p3) == (rows.get("3") or {}).get("local_sha") != other
    ok(r is True and st(slug2).get("state") == "done" and new == [2, 3] and os.path.isfile(p2) and got3
       and [v.get("state") for _, v in sorted(rows.items())] == ["downloaded"] * 3 and not live_boxes(),
       f"a downloaded part's part.mp4 deleted, another's written over: the resume renders and downloads both again (rendered "
       f"{new}, part 1 never; part 2 here: {os.path.isfile(p2)}, part 3 the downloaded one: {got3}) and ends done "
       f"({st(slug2).get('state')}; {st(slug2).get('error')})")
    fresh(slug)
    reset_fake()
    os.environ["YTA_CLOUD_TEST_PREBUILT"] = "1"
    r = C.run(slug, yes=True, check=False)
    ok(r is False and not FK.registry()["boxes"] and "quote" in str(st(slug).get("error")), "no quote -> refused, nothing rented")
    r = C.run(slug, yes=False, check=False)
    ok(r is False and not FK.registry()["boxes"], "no --yes -> refused, nothing rented")
    q = C.quote(slug)
    q["at"] -= 700
    C._put(C.quote_path(slug), q)
    r = C.run(slug, offer_id=q["pick"], yes=True, check=False)
    ok(r is False and not FK.registry()["boxes"], "a quote older than 10 min -> refused, nothing rented")
    q = C.quote(slug)
    pick = next(o for o in q["offers"] if o["id"] == q["pick"])
    reset_fake({"prices": {pick["gpu"]: pick["usd_h"] * 1.2}})
    r = C.run(slug, offer_id=q["pick"], yes=True, check=False)
    ok(r is False and not FK.registry()["boxes"] and "went up" in str(st(slug).get("error")), "the price went up 20 % -> refused, nothing rented")
    reset_fake({"prices": {pick["gpu"]: pick["usd_h"] * 1.05}})
    ok(C.Run(slug, q["pick"]).offers_to_try()[0]["id"] == q["pick"], "+5 % -> still the member's offer")
    reset_fake({"prices": {m[1]: 9.0 for m in FK.MARKET}})
    try:
        C.Run(slug, q["pick"]).offers_to_try()
        ok(False, "a dearer box is never taken instead")
    except C.Refused:
        ok(True, "every box dearer than the quote -> refused (a dearer alternative is never taken)")
    # ONE +10 % slack: the page re-quotes on the click (up to +10 % accepted) - the run counts its own +10 % from the price the member
    # CONFIRMED (quote.json "confirmed"), never from that re-quote
    reset_fake()
    q = C.quote(slug)
    pick = next(o for o in q["offers"] if o["id"] == q["pick"])
    qq = C._j(C.quote_path(slug))
    qq["confirmed"] = {"id": pick["id"], "usd_h": round(pick["usd_h"] / 1.08, 5)}
    C._put(C.quote_path(slug), qq)
    reset_fake({"prices": {pick["gpu"]: pick["usd_h"] * 1.05}})
    try:
        C.Run(slug, q["pick"]).offers_to_try()
        ok(False, "+5 % on a re-quote that was +8 % already -> refused")
    except C.Refused as e:
        ok("went up" in str(e), "+5 % on a re-quote that was +8 % above the confirmed price -> refused (the slacks never stack)")
    reset_fake()
    qq.pop("confirmed")
    C._put(C.quote_path(slug), qq)
    rr = C.Run(slug, q["pick"])
    rr.offers_to_try()
    ok(abs(rr.max_usd - min(C.MAX_USD, rr.spent() + pick["worst_usd"])) < 1e-6,
       f"the run's ceiling = the 'never more than' the member said yes to (${rr.max_usd:.2f})")
    rr = C.Run(slug, q["pick"], max_usd=5)
    rr.offers_to_try()
    ok(rr.max_usd == 5.0, "--max-usd: the member's own ceiling stays")
    # the page's ceiling (the unlock's review, 2026-11-14): the price rose +7 % between the card and the click. The run starts (up
    # to +10 % starts without a new ask - the confirm box says so), but quote.json "confirmed", the card and the run's ceiling keep
    # the "never more than" the confirm box SHOWED - never the click's re-quote's higher figure ($0.64 shown, $0.69 held before)
    from flask import Flask
    from app import cloudexport_api as API
    app = Flask("cloud_selftest_e", root_path=TMP)
    app.register_blueprint(API.bp)
    API._SWEEP["at"] = time.time()
    c = app.test_client()
    real_api_popen, started = API.subprocess.Popen, []

    def no_run(args, *a, **kw):                                  # (the run's process is never started here)
        if "studio.cloud" in list(args):
            started.append(list(args))
            return type("P", (), {"pid": 0})()
        return real_api_popen(args, *a, **kw)
    seen = {}
    try:
        for sent in (True, False):                               # the confirm box's figure in the POST / a page from before it
            fresh(slug)
            reset_fake()
            API._Q.clear()
            g = c.get(f"/api/cloud?slug={slug}").get_json(silent=True) or {}
            q0 = g.get("quote") or {}
            pk = next((o for o in q0.get("offers") or [] if o["id"] == q0.get("pick")), None) or {}
            reset_fake({"prices": {pk.get("gpu"): round(float(pk.get("usd_h") or 0) * 1.07, 4)}})
            body = {"slug": slug, "offer": pk.get("id"), "usd_h": pk.get("usd_h")}
            if sent:
                body["worst_usd"] = pk.get("worst_usd")
            API.subprocess.Popen = no_run
            del started[:]
            try:
                r = c.post("/api/cloud", json=body, headers={"X-Studio": "1"}).get_json(silent=True) or {}
            finally:
                API.subprocess.Popen = real_api_popen
            qf = C._j(C.quote_path(slug), {}) or {}
            fp = next((o for o in qf.get("offers") or [] if o["id"] == pk.get("id")), {})
            rr = C.Run(slug, pk.get("id"))
            try:
                first = rr.offers_to_try()[0]
            except C.Refused as e:
                first = {"refused": str(e)}
            seen[sent] = (pk, r, qf.get("confirmed") or {}, fp, (C._j(C.state_path(slug), {}) or {}).get("cap_usd"), rr.max_usd,
                          first, bool(started))
    finally:
        API.subprocess.Popen = real_api_popen
        API._Q.clear()
        API._SWEEP["at"] = 0.0
    pk, r, conf, fp, cap, mx, first, run = seen.get(True) or ({}, {}, {}, {}, None, 0.0, {}, False)
    ok(pk and (r.get("state") or {}).get("state") == "building" and run and abs(float(first.get("usd_h") or 0) - round(pk["usd_h"] * 1.07, 4)) < 1e-6
       and float(fp.get("worst_usd") or 0) > float(pk["worst_usd"]),
       f"+7 % between the card and the click: the run starts at the new price, no new ask (the confirm box says up to +10 %) - "
       f"the re-quote's 'never more than' is higher (${fp.get('worst_usd')} vs ${(pk or {}).get('worst_usd')}) ({(r.get('state') or {}).get('state')})")
    ok(pk and conf == {"id": pk["id"], "usd_h": pk["usd_h"], "worst_usd": pk["worst_usd"]} and cap == pk["worst_usd"]
       and abs(mx - min(C.MAX_USD, pk["worst_usd"])) < 1e-9,
       f"... but quote.json 'confirmed', the card and the run's ceiling keep the 'never more than' the confirm box showed "
       f"(${(pk or {}).get('worst_usd')}): confirmed {conf}, card ${cap}, the run's ceiling ${mx:.2f}")
    pk, r, conf, fp, cap, mx, first, run = seen.get(False) or ({}, {}, {}, {}, None, 0.0, {}, False)
    cw = float(conf.get("worst_usd") or 0)
    ok(pk and 0 < cw <= float(pk["worst_usd"]) and cw < float(fp.get("worst_usd") or 0) and cap == cw
       and abs(mx - min(C.MAX_USD, cw)) < 1e-9,
       f"a page from before the update (no worst_usd in the POST): the re-quote's figure scaled back to the price shown - never above "
       f"what the card showed (${cw} <= ${(pk or {}).get('worst_usd')}, the re-quote ${fp.get('worst_usd')}, the run's ceiling ${mx:.2f})")
    fresh(slug)
    reset_fake()
    # `quote` never prices a run that would be refused (here: a Fast export of the video is running)
    fl = os.path.join(PROJ, slug, "out", "fast")
    os.makedirs(fl, exist_ok=True)
    open(os.path.join(fl, "export.lock"), "w").close()
    try:
        os.remove(C.quote_path(slug))
    except OSError:
        pass
    try:
        rc = C.main([slug, "quote"])
    finally:
        os.remove(os.path.join(fl, "export.lock"))
    ok(rc == 1 and not os.path.exists(C.quote_path(slug)), "`quote` on a video that is not ready: NOT READY, no price")


# ================================================================== O: a refused run owns nothing
def test_o():
    if not section("O", "a refused run never touches a live run's or an orphan's box, keys, ledger or card"):
        return
    slug = make_project("_cloudst_o")
    fresh(slug)
    reset_fake({"boot": ["stuck"]})
    runid = "0b0b0b0b"
    SSH.keypair(runid)
    prov = FK.FakeProvider("runpod")
    dl = int(time.time() + 3600)
    lab = C.label_of(runid, dl)
    bid = prov.create(prov.offers({})[0], {"image": "x", "disk_gb": 40, "env": {}, "label": lab})
    box = {"id": bid, "label": lab, "provider": "runpod", "gpu": "RTX A5000", "usd_h": 0.27, "deadline": dl, "state": "running",
           "created": time.time(), "destroyed": None}
    C._put(C.run_path(slug), {"v": 1, "runid": runid, "state": "running", "slug": slug, "box": box, "parts": {},
                              "history": [{"runid": runid, "box": bid, "label": lab, "provider": "runpod", "gpu": "RTX A5000",
                                           "usd_h": 0.27, "created": time.time(), "destroyed": None, "usd": 0}]})
    C._index(runid, slug)
    sleeper = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(180)"])
    lock = os.path.join(PROJ, slug, f".render.{sleeper.pid}.lock")
    try:
        # 1 a run of THIS video is live (its render lock, its card) - the member types "it stopped, go" -> resume --yes
        open(lock, "w").write(f"{sleeper.pid} {time.time():.0f}")
        C.set_state(slug, state="rendering", pid=sleeper.pid, detail="2 of 3 parts back")
        rc = C.main([slug, "resume", "--yes"])
        ok(rc == 1, "a resume while a run of the same video is live: refused")
        ok(os.path.isfile(os.path.join(SSH.run_dir(runid), "host_ed25519.pub")), "... the live run's ssh keys are kept")
        ok(C.ledger(slug).get("state") == "running", f"... its ledger still says running ({C.ledger(slug).get('state')})")
        s = st(slug)
        ok(s.get("state") == "rendering" and s.get("pid") == sleeper.pid, f"... its card is untouched ({s.get('state')}, pid {s.get('pid')})")
        ok(len(live_boxes()) == 1, "... and its box is alive")
        os.remove(lock)
        # 2 an orphan (the run's process died) whose resume is refused by the PC lock (another video's cloud run)
        dead = subprocess.Popen([sys.executable, "-c", "pass"])
        dead.wait()
        C.set_state(slug, state="rendering", pid=dead.pid, detail="2 of 3 parts back")
        C._put(os.path.join(SSH.home(), "run.lock"), {"pid": sleeper.pid, "slug": "_another_video", "at": time.time()})
        r = C.run(slug, yes=True, resume=True, check=False)
        s = st(slug)
        ok(r is False and "another video" in str(s.get("error")), f"an orphan's resume refused by the PC lock ({str(s.get('error'))[:80]})")
        ok(os.path.isfile(os.path.join(SSH.run_dir(runid), "host_ed25519.pub")), "... the orphan's keys are kept (a later resume reconnects)")
        ok(C.ledger(slug).get("state") == "running", "... its ledger is not marked error")
        ok(s.get("orphan"), "... the card keeps its 'Delete it now'")
        C.sweep(quiet=True)
        ok(len(live_boxes()) == 1, "... and the sweep keeps its box (a dead run inside its deadline: Continue / Delete)")
    finally:
        for p in (lock, os.path.join(SSH.home(), "run.lock")):
            try:
                os.remove(p)
            except OSError:
                pass
        sleeper.kill()
        reset_fake()
        SSH.forget(runid)


# ================================================================== X: the card says why it is not offered (2026-11-19, bug mwn1ggm8)
def test_x():
    if not section("X", "the card says WHY it is not offered (bug mwn1ggm8): an edit that is ready while a render of it runs -> "
                        "edit_ready + the reason, never a silent hidden card"):
        return
    code = page_scripts(os.path.join(ROOT, "app", "static", "index.html"))
    ok("else if(c.edit_ready&&(c.why||[]).length)" in code and 'th("idx.cl.not_now")' in code
       and code.find("else if(c.ready||c.need_key)") < code.find("else if(c.edit_ready&&"),
       "the page: an edit that is ready but cannot start -> the card's title + its why lines (after the offer branch, never hidden)")
    from flask import Flask
    from app import cloudexport_api as API
    app = Flask("cloud_selftest_x", root_path=TMP)
    app.register_blueprint(API.bp)
    API._SWEEP["at"] = time.time()
    c = app.test_client()
    slug = make_project("_cloudst_x")
    fresh(slug)
    reset_fake()

    def get():
        with API._LOCK:
            API._Q.clear()                                       # (the 60-s readiness cache: every step reads it fresh)
        return c.get(f"/api/cloud?slug={slug}").get_json(silent=True) or {}
    g = get()
    ok(g.get("ready") is True and g.get("edit_ready") is True, f"a ready edit, nothing running: ready + edit_ready ({g.get('why')})")
    sleeper = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])
    lock = os.path.join(PROJ, slug, f".render.{sleeper.pid}.lock")
    words = os.path.join(PROJ, slug, "words.json")
    try:
        open(lock, "w").write(f"{sleeper.pid} {time.time():.0f}")
        g = get()
        why = " | ".join(g.get("why") or [])
        ok(g.get("ready") is False and g.get("edit_ready") is True and not g.get("need_key")
           and "render of this video" in why and "running right now" in why,
           f"a local render of it holds its lock: not ready, edit_ready, the reason in why ({why[:80]})")
        os.remove(lock)
        g = get()
        ok(g.get("ready") is True and g.get("edit_ready") is True, "... its lock gone: ready again (the offer comes back)")
        os.replace(words, words + ".x")
        g = get()
        ok(g.get("ready") is False and g.get("edit_ready") is False,
           f"an unfinished edit (no words.json): edit_ready false - the card stays hidden ({' | '.join(g.get('why') or [])[:70]})")
    finally:
        try:
            os.remove(lock)
        except OSError:
            pass
        if os.path.exists(words + ".x"):
            os.replace(words + ".x", words)
        sleeper.kill()
        reset_fake()


# ================================================================== F: the key is never printed
def _scan_files(roots):
    hits = []
    forms = [SENTINEL, quote(SENTINEL, safe=""), base64.b64encode(SENTINEL.encode()).decode().rstrip("="), SENTINEL_V]
    for r in roots:
        for dp, dn, fn in os.walk(r):
            dn[:] = [d for d in dn if not _isjunction(os.path.join(dp, d))]
            for f in fn:
                path = os.path.join(dp, f)
                if os.path.abspath(path) == os.path.abspath(ENV):
                    continue
                try:
                    data = open(path, "rb").read()
                except OSError:
                    continue
                for s in forms:
                    if s.encode() in data:
                        hits.append(f"{os.path.relpath(path, ROOT)}: {s[:8]}...")
    return hits


def test_f():
    if not section("F", "the key is never printed"):
        return
    slug = make_project("_cloudst_f")
    fresh(slug)
    reset_fake()
    os.environ["RUNPOD_API_KEY"] = SENTINEL                     # also in the environment: no child may inherit it
    seen = []
    real_popen = subprocess.Popen.__init__

    def spy(self, args, *a, **kw):
        env = kw.get("env")
        seen.append((json.dumps(args if isinstance(args, (list, tuple)) else [args], default=str),
                     json.dumps(dict(env if env is not None else os.environ))))
        return real_popen(self, args, *a, **kw)
    subprocess.Popen.__init__ = spy
    try:
        r = do_run(slug)
        fresh(slug)
        reset_fake({"transport": {"put_drop": 1}, "box": {"render_fail": {"2": 2}}})
        do_run(slug)
    finally:
        subprocess.Popen.__init__ = real_popen
    ok(r is True, "a full run with the key in .env AND in the environment")
    ok("RUNPOD_API_KEY" not in os.environ, "the run took the key out of its own environment (hold_environ)")
    ok(CK.get("runpod") == SENTINEL, "... and still reads it for the provider")
    ok(seen and not [a for a, e in seen if SENTINEL in a], f"no subprocess argv holds the key ({len(seen)} subprocesses)")
    ok(not [a[:80] for a, e in seen if SENTINEL in e], "no subprocess environment holds the key")
    hits = _scan_files([os.path.join(PROJ, s) for s in MADE if os.path.isdir(os.path.join(PROJ, s))] +
                       [d for s in MADE for d in glob.glob(os.path.join(PROJ, glob.escape(s) + "_p*"))] +
                       [os.environ["YTA_CLOUD_FAKE_DIR"], os.environ["YTA_CLOUD_HOME"]])
    ok(not hits, f"no file under the projects / the fake boxes / the cloud home holds the key ({hits[:3]})")
    out = OUT.getvalue()
    ok(SENTINEL not in out and quote(SENTINEL, safe="") not in out and SENTINEL_V not in out, "no printed line holds the key")
    ok(SENTINEL not in json.dumps(FK.registry()), "the create calls never carried the key")
    from studio import bugreport, addons
    t = (f"Traceback ... Authorization: Bearer {SENTINEL}\nurl ?k={quote(SENTINEL, safe='')} b64 "
         f"{base64.b64encode(SENTINEL.encode()).decode()} {SENTINEL_V}")
    sc = CK.scrub(t)
    ok(SENTINEL not in sc and quote(SENTINEL, safe="") not in sc and SENTINEL_V not in sc and
       base64.b64encode(SENTINEL.encode()).decode().rstrip("=") not in sc, "cloudkeys.scrub: the value, URL-quoted, base64")
    ok(SENTINEL not in bugreport.scrub(f"a bare {SENTINEL} in a log"), "bugreport.scrub hides a bare key")
    ok(addons._own_secret(f"style notes ... {SENTINEL} ...") != "" and addons._own_secret("clean text") == "",
       "the add-ons scan blocks a text holding the key")
    from app import jobs as J
    J.log({"slug": slug, "id": "x"}, f"step said {SENTINEL}")
    ok(SENTINEL not in open(os.path.join(PROJ, slug, "job.log"), encoding="utf-8").read(), "app.jobs.log writes it hidden")
    os.environ["YTA_CLOUD_FAKE_ECHO"] = SENTINEL
    reset_fake({"check": "401"})
    try:
        FK.FakeProvider("runpod").check()
        ok(False, "a 401 raises")
    except CP.BadKey as e:
        ok(SENTINEL not in str(e) and SENTINEL not in repr(e), "a provider error that echoes the key is scrubbed")
    os.environ.pop("YTA_CLOUD_FAKE_ECHO", None)
    from studio.cloudprov import runpod as RPD
    ok(SENTINEL not in repr(RPD.RunPod(SENTINEL)) and SENTINEL not in str(RPD.RunPod(SENTINEL)), "repr(provider) shows the mask only")
    ok(CK.mask(SENTINEL) == SENTINEL[:4] + "..." + SENTINEL[-4:], "the mask = the first 4 + the last 4")
    ok("runpod yes" in CK.summary() and SENTINEL not in CK.summary(), "the bug report's line: counts only")
    reset_fake()
    from flask import Flask
    from app import cloudexport_api as API
    app = Flask(__name__)
    app.register_blueprint(API.bp)
    c = app.test_client()
    g = c.get("/api/cloudkeys")
    ok(g.status_code == 200 and SENTINEL not in g.get_data(as_text=True) and CK.mask(SENTINEL) in g.get_data(as_text=True),
       "GET /api/cloudkeys: the mask, never the key")
    ok(c.post("/api/cloudkeys", json={"provider": "vast", "key": "x" * 30}).status_code == 403, "POST without X-Studio -> 403")
    ok(c.post("/api/cloudkeys", json={"provider": "vast", "key": "x" * 30},
              headers={"X-Studio": "1", "Origin": "https://evil.example"}).status_code == 403, "POST from another site -> 403")
    ok(c.post("/api/cloudkeys", data="{" + " " * 2000 + "}", content_type="application/json", headers={"X-Studio": "1"}).status_code == 413,
       "POST over 1 KB -> 413")
    newk = "vastNEWkey0123456789abcdefABCDEF012345"
    with vast_open():                                            # (a Vast.ai key is saved only once Vast.ai is open - V)
        r2 = c.post("/api/cloudkeys", json={"provider": "vast", "key": newk}, headers={"X-Studio": "1"})
        body = r2.get_data(as_text=True)
        ok(r2.status_code == 200 and newk not in body and json.loads(body)["mask"] == CK.mask(newk) and json.loads(body)["check"] == "ok",
           "POST a key -> saved; the answer holds its mask + the check, never the key")
        ok(CK.get("vast") == newk and open(ENV, encoding="utf-8").read().count("VAST_API_KEY=") == 1, ".env holds it once (its line rewritten)")
        ok(c.post("/api/cloudkeys", json={"provider": "vast", "key": "has space in it  x"}, headers={"X-Studio": "1"}).status_code == 400,
           "a key of a wrong shape -> 400")
    ok(c.post("/api/cloud", json={"slug": slug, "offer": "x", "usd_h": 1}).status_code == 403, "POST /api/cloud without X-Studio -> 403")
    ga = c.get(f"/api/cloud?slug={slug}")
    gd = ga.get_data(as_text=True)
    ok(ga.status_code == 200 and SENTINEL not in gd and newk not in gd, "GET /api/cloud holds no key")
    gj = json.loads(gd)
    ok(gj.get("ready") is not None and "keys" in gj, f"GET /api/cloud: readiness + keys ({gj.get('why')})")
    rq = c.post("/api/cloud", json={"slug": slug, "offer": "runpod:NVIDIA RTX A5000", "usd_h": 0.10}, headers={"X-Studio": "1"})
    rj = json.loads(rq.get_data(as_text=True))
    ok((rj.get("state") or {}).get("state") in ("requote", "error"), f"POST /api/cloud with a price the page showed too low -> asks again ({rj.get('state')})")
    ok(not FK.registry().get("boxes"), "... nothing rented")
    ok(c.post("/api/cloud/stop", json={"slug": slug}).status_code == 403, "POST /api/cloud/stop without X-Studio -> 403")
    # the page's own start (the price the card showed): the run's process must NOT refuse itself on the card's "starting" state
    # (it did before 2026-11-13: its readiness read "building" and said "a cloud render of this video is running right now"). Its
    # --finish (the sound pass + app.status done) is left out here: a synthetic project has no voice to mix.
    fresh(slug)
    reset_fake()
    real_api_popen = API.subprocess.Popen
    started = []

    def no_finish(args, *a, **kw):                           # (subprocess.run uses Popen too: tasklist in state() lands here)
        started.append(list(args))
        return real_api_popen([x for x in args if x != "--finish"], *a, **kw)
    try:
        g2 = json.loads(c.get(f"/api/cloud?slug={slug}").get_data(as_text=True))
        q2 = g2.get("quote") or {}
        pk = next((o for o in q2.get("offers") or [] if o["id"] == q2.get("pick")), None)
        API.subprocess.Popen = no_finish
        try:
            rs = json.loads(c.post("/api/cloud", json={"slug": slug, "offer": (pk or {}).get("id"), "usd_h": (pk or {}).get("usd_h")},
                                   headers={"X-Studio": "1"}).get_data(as_text=True))
        finally:
            API.subprocess.Popen = real_api_popen
        ok(g2.get("ready") and pk and (rs.get("state") or {}).get("state") == "building" and any("studio.cloud" in x and "--yes" in x and "--offer" in x for x in started),
           f"the page's start: ready, quoted, its process started with --yes --offer ({(rs.get('state') or {}).get('state')})")
        ok(wait_for(lambda: C.state(slug).get("state") not in C.BUSY_STATES, 120), "the page's run ended by itself")
        s2 = C.state(slug)
        ok(s2.get("state") == "done" and not live_boxes(),
           f"the page's run: done, its box deleted ({s2.get('state')}: {str(s2.get('error'))[:120]})")
        log2 = os.path.join(PROJ, slug, "out", "cloud", "cloud.log")
        ok(os.path.isfile(log2) and SENTINEL not in open(log2, encoding="utf-8", errors="replace").read(),
           "the page's run log (out/cloud/cloud.log) holds no key")
    except Exception as e:                                       # noqa: BLE001
        ok(False, f"the page's start raised {type(e).__name__}: {e}")
    # Stop clicked right after Render (the run's python is still starting): the run sees it before anything is rented - the stop
    # file was deleted unread before, a box was rented and the page's 30 s fallback deleted it under the run
    try:
        fresh(slug)
        reset_fake()
        g3 = json.loads(c.get(f"/api/cloud?slug={slug}").get_data(as_text=True))
        q3 = g3.get("quote") or {}
        pk3 = next((o for o in q3.get("offers") or [] if o["id"] == q3.get("pick")), None) or {}
        API.subprocess.Popen = no_finish
        try:
            c.post("/api/cloud", json={"slug": slug, "offer": pk3.get("id"), "usd_h": pk3.get("usd_h")}, headers={"X-Studio": "1"})
        finally:
            API.subprocess.Popen = real_api_popen
        ok(((C._j(C.quote_path(slug), {}) or {}).get("confirmed") or {}).get("usd_h") == pk3.get("usd_h"),
           "the price the member confirmed is in quote.json (the run's one +10 % counts from it)")
        c.post("/api/cloud/stop", json={"slug": slug}, headers={"X-Studio": "1"})
        ok(wait_for(lambda: C.state(slug).get("state") not in C.BUSY_STATES, 90), "the stopped page run ended")
        time.sleep(1.0)
        s3 = C.state(slug)
        ok(s3.get("state") == "stopped" and not FK.registry().get("boxes"),
           f"Stop clicked right after Render: stopped before anything was rented ({s3.get('state')}: {str(s3.get('error'))[:80]})")
    except Exception as e:                                       # noqa: BLE001
        ok(False, f"the page's stop-at-once raised {type(e).__name__}: {e}")
    # a finished video's card asks for the state only; the sweep runs with no card open (the home page's keys GET, the studio start)
    fresh(slug)
    C.set_state(slug, state="box_left", label="ytacloud-x", provider="runpod", deadline=int(time.time() + 600), error="test")
    gs = json.loads(c.get(f"/api/cloud?slug={slug}&state=1").get_data(as_text=True))
    ok((gs.get("state") or {}).get("state") == "box_left" and "ready" not in gs and "quote" not in gs,
       "GET /api/cloud?state=1 (a finished video's card): the box_left state, no readiness / price-list call")
    API._SWEEP["at"] = 0.0
    c.get("/api/cloudkeys")
    ok(API._SWEEP["at"] > 0, "GET /api/cloudkeys (the home page, every load) starts the orphan sweep")
    API._SWEEP["at"] = 0.0
    Flask("cloud_selftest_app2", root_path=TMP).register_blueprint(API.bp)
    ok(API._SWEEP["at"] > 0, "registering the blueprint (the studio's start) starts the orphan sweep")
    page = open(os.path.join(ROOT, "app", "static", "index.html"), encoding="utf-8").read()
    ok("clBox(j.slug,1)" in page and "data-clfin" in page and 'st.state!=="box_left"' in page and "&state=1" in page,
       "the page keeps the cloud card under a FINISHED video, for the box_left / orphan warning only")
    ok("c.ready||c.need_key" in page, "the page's card shows 'add a key' when only the key is missing")
    real_rd = C.readiness
    C.readiness = lambda s, starting=False: (False, [C.NO_KEY_WHY], {"seconds": 4})
    try:
        API._Q.clear()
        gk = json.loads(c.get(f"/api/cloud?slug={slug}").get_data(as_text=True))
        rk = json.loads(c.post("/api/cloud", json={"slug": slug, "offer": "x", "usd_h": 1}, headers={"X-Studio": "1"}).get_data(as_text=True))
    finally:
        C.readiness = real_rd
        API._Q.clear()
    ok(gk.get("need_key") is True and gk.get("ready") is False and (rk.get("state") or {}).get("state") == "error",
       "ready but for the key: need_key on GET (the card's 'Add a key'), POST still refuses")
    # a key ONLY in the environment (no .env line): the page's run process gets it (the server's hold_environ took it out of
    # os.environ, child_env alone started a run with no key); a .env key is never added (the run reads .env itself)
    env0, held0 = open(ENV, encoding="utf-8").read(), CK._HELD.get("RUNPOD_API_KEY")
    envonly = "rpa_ENVONLYkey0123456789abcdefXYZ98765"
    captured = []

    def cap(args, *a, **kw):
        if "studio.cloud" in list(args):
            captured.append(dict(kw.get("env") or {}))
            return type("P", (), {"pid": 0})()
        return real_api_popen(args, *a, **kw)
    try:
        with open(ENV, "w", encoding="utf-8") as f:
            f.write(f"VAST_API_KEY={SENTINEL_V}\n")
        os.environ["RUNPOD_API_KEY"] = envonly
        CK.hold_environ()
        ok(any(k["provider"] == "runpod" and k["set"] and k["env"] for k in CK.keys()), "(a RunPod key only in the environment)")
        fresh(slug)
        reset_fake()
        API._Q.clear()
        g4 = json.loads(c.get(f"/api/cloud?slug={slug}").get_data(as_text=True))
        q4 = g4.get("quote") or {}
        pk4 = next((o for o in q4.get("offers") or [] if o["id"] == q4.get("pick")), None) or {}
        API.subprocess.Popen = cap
        try:
            c.post("/api/cloud", json={"slug": slug, "offer": pk4.get("id"), "usd_h": pk4.get("usd_h")}, headers={"X-Studio": "1"})
        finally:
            API.subprocess.Popen = real_api_popen
        e4 = captured[-1] if captured else {}
        ok(e4.get("RUNPOD_API_KEY") == envonly and "VAST_API_KEY" not in e4 and e4.get("YTA_CLOUD_PAGE_T0"),
           "the page's run gets an environment-only key (never a .env key), and the time the page started it")
    finally:
        open(ENV, "w", encoding="utf-8").write(env0)
        if held0:
            CK._HELD["RUNPOD_API_KEY"] = held0
        else:
            CK._HELD.pop("RUNPOD_API_KEY", None)
        os.environ.pop("RUNPOD_API_KEY", None)
        fresh(slug)
    CK._env_set("VAST_API_KEY", SENTINEL_V)
    os.environ.pop("RUNPOD_API_KEY", None)


# ================================================================== S: the sweep's limits + the real ssh transport's argv
def test_s():
    if not section("S", "the sweep never touches what is not ours / not over; the ssh transport pins the box"):
        return
    reset_fake({"boot": ["stuck"] * 6})                          # boxes with no agent: only the sweep can delete them
    prov = FK.FakeProvider("runpod")
    o = prov.offers({})[0]
    now = int(time.time())
    other = prov.create(o, {"image": "x", "disk_gb": 40, "env": {}, "label": f"ytacloud-abcdef12-ffffff-{now + 3600}"})
    over = prov.create(o, {"image": "x", "disk_gb": 40, "env": {}, "label": f"ytacloud-abcdef13-ffffff-{now - 120}"})
    mine = prov.create(o, {"image": "x", "disk_gb": 40, "env": {}, "label": "my own pod"})
    unknown = prov.create(o, {"image": "x", "disk_gb": 40, "env": {}, "label": f"ytacloud-abcdef14-{C.machine()}-{now + 3600}"})
    swept = dict(C.sweep(quiet=True))
    reg = FK.registry()["boxes"]
    ok(reg[other]["state"] != "gone", "another PC's box inside its deadline is never deleted (two PCs on one account)")
    ok(reg[over]["state"] == "gone", "any box of ours past its deadline is deleted (it should have deleted itself)")
    ok(reg[mine]["state"] != "gone", "a box without our prefix (the member's own pod) is never touched")
    ok(reg[unknown]["state"] != "gone", "this PC's box no run knows, inside its deadline: left to its own watchdog")
    ok(len(swept) == 1, f"the sweep deleted exactly one ({swept})")
    reset_fake()
    runid = "0a1b2c3d"
    keys = SSH.keypair(runid)
    d = SSH.run_dir(runid)
    priv = open(os.path.join(d, "id_ed25519"), encoding="utf-8").read()
    ok(priv.startswith("-----BEGIN OPENSSH PRIVATE KEY-----"), "the run's client key: OpenSSH format (made with cryptography)")
    ok(base64.b64decode(keys["auth_b64"]).decode().startswith("ssh-ed25519 ") and
       base64.b64decode(keys["host_b64"]).decode().startswith("-----BEGIN OPENSSH PRIVATE KEY-----"), "the box gets the client's PUBLIC key + its own host key")
    ok(not os.path.abspath(d).startswith(os.path.abspath(ROOT)), "the run's keys live outside the tool folder (never in a zip / OneDrive)")
    s = SSH.Ssh("203.0.113.9", 10341, runid)
    argv = s.argv_ctl("status")
    j = " ".join(argv)
    ok("StrictHostKeyChecking=yes" in j and "BatchMode=yes" in j and "IdentitiesOnly=yes" in j and f'UserKnownHostsFile="{s.kh}"' in j,
       "ssh: the pinned host key (StrictHostKeyChecking=yes, the run's known_hosts), batch mode, the run's key only")
    kh = open(s.kh, encoding="utf-8").read()
    ok(kh.startswith("[203.0.113.9]:10341 ssh-ed25519 ") and keys["host_pub"][1] in kh, "known_hosts pins the host key WE made, before the first connection")
    ok(SENTINEL not in j and "/opt/ytabox/ytabox.py" in j, "ssh argv: the box agent's ctl, never a key")
    ok(argv[1:3] == ["-F", "none"] and all(x in j for x in ("ForwardAgent=no", "IdentityAgent=none", "ClearAllForwardings=yes")),
       "ssh / sftp: -F none + no agent / forwardings (a member's 'Host *' ForwardAgent / SendEnv / IdentityFile never reaches a box)")
    exe = SSH._exe("ssh")
    if exe:                                                      # what OpenSSH itself makes of those options (-G: nothing connects)
        g = subprocess.run([exe, *s._opts(), "-G", "-p", "10341", "root@203.0.113.9"], capture_output=True, text=True, timeout=30)
        lines = [l.strip().lower() for l in (g.stdout or "").splitlines()]
        ids = [l.split(" ", 1)[1] for l in lines if l.startswith("identityfile ")]
        ok(g.returncode == 0 and "forwardagent no" in lines and not any(l.startswith("sendenv ") or l.startswith("setenv ") for l in lines)
           and ids and all(os.path.basename(i.replace("/", os.sep)) == "id_ed25519" for i in ids),
           f"ssh -G: forwardagent no, no SendEnv / SetEnv, the run's key the only identity (rc {g.returncode}, {ids})")
        # bug mwmhvm03 (2026-11-18): the Mac cloud folder '~/Library/Application Support/...' has a SPACE - unquoted, ssh read
        # UserKnownHostsFile as 2 files and every box failed 'Host key verification failed'. A spaced folder with a '~' after the
        # space shows the split (each piece is tilde-expanded on its own): the quoted value must stay ONE file.
        old_home, sp_id = os.environ.get("YTA_CLOUD_HOME"), "0a1b2c3e"
        os.environ["YTA_CLOUD_HOME"] = os.path.join(tempfile.mkdtemp(prefix="ytacl"), "Application Support ~x", "cloud")
        try:
            SSH.keypair(sp_id)
            s2 = SSH.Ssh("203.0.113.9", 10341, sp_id)
            g2 = subprocess.run([exe, *s2._opts(), "-G", "-p", "10341", "root@203.0.113.9"], capture_output=True, text=True, timeout=30)
            kh_lines = [l.strip()[len("userknownhostsfile "):] for l in (g2.stdout or "").splitlines()
                        if l.strip().lower().startswith("userknownhostsfile ")]
            norm = lambda p: os.path.normcase(p.replace("/", os.sep))
            ok(g2.returncode == 0 and kh_lines and norm(kh_lines[0]) == norm(s2.kh),
               f"ssh -G: a cloud folder with a space (the Mac's 'Application Support') stays ONE known_hosts file (rc {g2.returncode}, {kh_lines})")
        finally:
            SSH.forget(sp_id)
            if old_home is None:
                os.environ.pop("YTA_CLOUD_HOME", None)
            else:
                os.environ["YTA_CLOUD_HOME"] = old_home
    else:
        ok(True, "ssh -G: no OpenSSH client on this PC - skipped")
    SSH.forget(runid)
    ok(not os.path.isdir(d), "forget(): the run's keys are deleted")


# ================================================================== L: the lock switch - unlocked since 2026-11-14, a future lock
LOCKED_TXT = "Cloud render is coming soon (locked)"
UNLOCK_ID, OLD_CLOUD_ID = "cloud-render-unlocked", "2026-11-13-cloud-render"   # c43208c shipped the old id: closing that popup marked it seen
CLAUDE_ROW = ("Cloud render on a rented GPU (\"set up cloud render\"; run it only after the member's yes to its price), after a yes to "
              "make-video's step-5 offer |")     # 2026-11-15: the offer itself is make-video's step 5


def _unlocked():
    """cloud.unlocked() (c43208c had no lock: always 'unlocked' - each check below then fails on its own)"""
    f = getattr(C, "unlocked", None)
    return f() if f else True


def _main_out(argv):
    """python -m studio.cloud <argv> in this process -> (exit code, what it printed)"""
    buf, old = io.StringIO(), sys.stdout
    sys.stdout = Tee(old, buf)
    try:
        rc = C.main(list(argv))
    except SystemExit as e:
        rc = e.code
    except Exception as e:                                       # noqa: BLE001
        print(f"(raised {type(e).__name__}: {e})")
        rc = -1
    finally:
        sys.stdout = old
    return rc, buf.getvalue()


def _read(*p):
    try:
        return open(os.path.join(ROOT, *p), encoding="utf-8").read()
    except OSError:
        return ""


def test_l():
    if not section("L", "the lock switch: UNLOCKED for every member (2026-11-14); a future lock greys the button, hides the keys box, "
                        "the server, the CLI and Claude refuse"):
        return
    from studio import netproxy as NPX
    from studio import detach as DT
    from flask import Flask
    from app import cloudexport_api as API
    ok(re.search(r"^UNLOCKED = True\b", _read("studio", "cloud.py"), re.M) is not None
       and re.search(r"^UNLOCKED = False\b", _read("studio", "cloud.py"), re.M) is None,
       "the shipped studio/cloud.py is UNLOCKED (UNLOCKED = True - Cloud render for every member since 2026-11-14)")
    # ... and a fresh process of it with NO tester switch anywhere (no YTA_CLOUD_UNLOCK in the environment, an empty .env for
    # netproxy._get) is unlocked: what a member's studio and console get
    empty_env = os.path.join(TMP, "member_empty.env")
    with open(empty_env, "w", encoding="utf-8") as f:
        f.write("")
    p0 = subprocess.run([sys.executable, "-c", "from studio import cloud as C, netproxy as N; "
                                               "print('UNLOCKED' if C.unlocked() else 'LOCKED', C.UNLOCKED, N._get('YTA_CLOUD_UNLOCK') or '-')"],
                        cwd=ROOT, env=dict({k: v for k, v in os.environ.items() if k != "YTA_CLOUD_UNLOCK"}, YTA_NETPROXY_ENV=empty_env),
                        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
    l0 = ((p0.stdout or "").strip().splitlines() or [""])[-1]
    ok(l0 == "UNLOCKED True -", f"a fresh process, no YTA_CLOUD_UNLOCK anywhere (the member's PC): cloud.unlocked() is True ({l0!r})")
    real_env_file, env_before = NPX.ENV_FILE, open(ENV, "rb").read()
    unl0, env_unl0 = getattr(C, "UNLOCKED", None), os.environ.get("YTA_CLOUD_UNLOCK")
    tmp_env = os.path.join(TMP, "netproxy.env")              # this PC's own .env (a tester's YTA_CLOUD_UNLOCK) never counts here
    real_q, real_all = C.quote, C._all_offers
    real_popen, real_relaunch = API.subprocess.Popen, DT.relaunch
    calls, started = [], []

    def lock():
        C.UNLOCKED = False
        os.environ.pop("YTA_CLOUD_UNLOCK", None)
        NPX.ENV_FILE = tmp_env
        with open(tmp_env, "w", encoding="utf-8") as f:
            f.write("# the selftest's .env for netproxy._get: no YTA_CLOUD_UNLOCK line\n")

    def spy_q(*a, **k):
        calls.append("quote")
        return real_q(*a, **k)

    def spy_all(*a, **k):
        calls.append("price list")
        return real_all(*a, **k)

    def spy_popen(args, *a, **kw):
        if "studio.cloud" in list(args):
            started.append(list(args))
            return type("P", (), {"pid": 0})()
        return real_popen(args, *a, **kw)

    slug = make_project("_cloudst_l")
    try:
        # ---- the one switch
        lock()
        ok(_unlocked() is False, "locked: no flag, no YTA_CLOUD_UNLOCK -> cloud.unlocked() is False")
        os.environ["YTA_CLOUD_UNLOCK"] = "1"
        ok(_unlocked() is True, "a tester's YTA_CLOUD_UNLOCK=1 in the environment unlocks it")
        still = []
        for v in ("0", "", "no", "off", "maybe"):
            os.environ["YTA_CLOUD_UNLOCK"] = v
            if _unlocked():
                still.append(v)
        ok(getattr(C, "unlocked", None) and not still, f"... 0 / empty / no / off / maybe keep it locked {still}")
        os.environ["YTA_CLOUD_UNLOCK"] = "1"
        with open(tmp_env, "w", encoding="utf-8") as f:
            f.write("YTA_CLOUD_UNLOCK=0\n")
        ok(_unlocked() is False, ".env first: YTA_CLOUD_UNLOCK=0 in .env beats a 1 in the environment (netproxy._get, as the PC switches)")
        os.environ.pop("YTA_CLOUD_UNLOCK", None)
        with open(tmp_env, "w", encoding="utf-8") as f:
            f.write("YTA_CLOUD_UNLOCK=1\n")
        ok(_unlocked() is True, "... and YTA_CLOUD_UNLOCK=1 in .env unlocks it with nothing in the environment")
        lock()
        C.UNLOCKED = True
        ok(_unlocked() is True, "the module flag alone unlocks it (UNLOCKED = True)")
        with open(tmp_env, "w", encoding="utf-8") as f:
            f.write("YTA_CLOUD_UNLOCK=0\n")
        os.environ["YTA_CLOUD_UNLOCK"] = "0"
        ok(_unlocked() is True, "... and a tester's leftover YTA_CLOUD_UNLOCK=0 (.env + the environment) never locks the unlocked module")
        lock()

        # ---- this suite's children (D's run, F's page start) never read this PC's YTA_CLOUD_UNLOCK: a tester who wrote
        # YTA_CLOUD_UNLOCK=0 (or an empty line) in .env to see the locked page got "no box rendering" from D and F (the probe locks
        # its own module first: the tester switch only counts on a locked module)
        probe = ("from studio import cloud as C, netproxy as N; C.UNLOCKED = False; "
                 "print('UNLOCKED' if C.unlocked() else 'LOCKED', N._get('YTA_NO_NVENC') or '-', N.ENV_FILE)")

        def child(**extra):
            p = subprocess.run([sys.executable, "-c", probe], cwd=ROOT, env=dict(os.environ, YTA_CLOUD_UNLOCK="1", **extra),
                               capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
            ln = ((p.stdout or "").strip().splitlines() or [""])[-1].split(" ", 2)
            return ln + [""] * (3 - len(ln))

        same = lambda a, b: os.path.normcase(os.path.abspath(a or ".")) == os.path.normcase(os.path.abspath(b or ""))
        relocked, kept = os.path.join(TMP, "pc_relocked.env"), os.path.join(TMP, "pc_relocked_copy.env")
        with open(relocked, "wb") as f:
            f.write(b"# a tester's PC, locked again to see the locked page\nYTA_NO_NVENC=1\nYTA_CLOUD_UNLOCK=0\n"
                    b"  export YTA_CLOUD_UNLOCK=\nRUNPOD_API_KEY=rpa_notakey0123456789abcdef\n")
        lk, nv, path = child(YTA_NETPROXY_ENV=relocked)
        ok(lk == "LOCKED" and nv == "1" and same(path, relocked),
           f"a child reads netproxy's .env from YTA_NETPROXY_ENV (that re-locked .env: LOCKED, its YTA_NO_NVENC=1 read) ({lk} {nv})")
        pc_env_copy(relocked, kept)
        body = open(kept, "rb").read()
        lk, nv, path = child(YTA_NETPROXY_ENV=kept)
        ok(body == b"# a tester's PC, locked again to see the locked page\nYTA_NO_NVENC=1\n" and lk == "UNLOCKED" and nv == "1"
           and same(path, kept),
           f"pc_env_copy: the PC's lines kept (YTA_NO_NVENC=1), its YTA_CLOUD_UNLOCK lines + key dropped -> the child UNLOCKED ({lk} {nv})")
        has_unl = any(_NOT_COPIED.match(ln) for ln in open(NP_ENV, "rb").read().splitlines())
        lk, nv, path = child()
        ok(os.environ.get("YTA_NETPROXY_ENV") == NP_ENV and not has_unl and lk == "UNLOCKED" and same(path, NP_ENV),
           f"... every child of this suite inherits that copy of this PC's .env (no YTA_CLOUD_UNLOCK line): UNLOCKED ({lk})")

        # ---- what a member SEES: the page (static) + its 7 languages
        page = _read("app", "static", "index.html")
        ok('<footer class="gem" id="cloudkeys" hidden>' in page and "ckLocked(s.locked!==false)" in page
           and "if(s.locked===false){ckShow(s.keys)" in page,
           "the page: the Cloud render keys box is hidden in the HTML and shown only when the server says locked:false")
        ok('f=$("#cloudkeys");if(!d||!f||f.hidden)return;' in page, "... a #cloudkeys link never opens the hidden box")
        i = page.find("function clLocked(){")
        ends = [k for k in (page.find("\nfunction ", i + 1), page.find("\nasync function ", i + 1), page.find("\n/*", i + 1)) if k > 0]
        cl = page[i:min(ends)] if i >= 0 and ends else ""
        ok(cl and ' disabled aria-disabled="true"' in cl and "${CL_LOCK}" in cl and 'th("idx.cl.button")' in cl and 'th("idx.cl.soon")' in cl
           and 't("idx.cl.locked_tip")' in cl and 'title="${tip}"' in cl,
           "the locked card: 'Render on a rented GPU' disabled, its lock icon, 'Coming soon', the tooltip (+ the same line under it)")
        ok(cl and "onclick" not in cl and "fetch(" not in cl and "clGo" not in cl and "ask(" not in cl,
           "... nothing on it can be clicked, nothing is fetched (no price), no confirm box")
        ok("const CL_LOCK='<svg" in page and 'stroke="currentColor"' in page[page.find("const CL_LOCK="):page.find("const CL_LOCK=") + 400],
           "... the lock icon: an inline SVG in the text's colour (Night and Classic)")
        ib = page.find('else if(c.locked&&!st.orphan)h=c.edit_ready?clLocked():"";')
        ok(0 < page.find('else if(st.state==="box_left")') < ib < page.find("else if(c.ready||c.need_key)h="),
           "the card: the locked branch before the offers - a tester's running box / box_left keeps its Stop / Delete")
        ok("if(!o||c.locked)return;" in page and "if(r.locked){" in page,
           "clGo never starts anything on a locked card (and a lock since the page loaded is shown, not an error)")
        css = page[page.find(".cllock{"):page.find(".cllock{") + 600]
        ok(".cllock button:disabled{" in css and "cursor:not-allowed" in css and "var(--mut,#8f99ad)" in css and "var(--line,#252b3a)" in css,
           "the locked button's CSS: greyed, not-allowed, colour tokens with the classic fallback")
        langs = {c_: json.loads(_read("app", "static", "i18n", c_ + ".json") or "{}") for c_ in ("en", "de", "es", "pt-BR", "fr", "nl", "ar")}
        tip = langs["en"].get("idx.cl.locked_tip", "")
        ok(langs["en"].get("idx.cl.soon") == "Coming soon" and "tested" in tip and "future update" in tip,
           f"en: 'Coming soon' + the tooltip '{tip}'")
        miss = [c_ for c_, d in langs.items() if not (d.get("idx.cl.soon") and d.get("idx.cl.locked_tip"))]
        ok(not miss, f"'Coming soon' + its tooltip in all 7 languages {miss}")

        # ---- the server, locked
        fresh(slug)
        reset_fake()
        app = Flask(__name__)
        app.register_blueprint(API.bp)
        API._SWEEP["at"] = time.time()                       # (no background sweep in the middle of these checks)
        c = app.test_client()
        API._Q.clear()
        getattr(API, "_E", {}).clear()
        C.quote, C._all_offers = spy_q, spy_all
        API.subprocess.Popen = spy_popen
        DT.relaunch = lambda *a, **k: started.append(["detach", *map(str, a)])
        H = {"X-Studio": "1"}
        g = c.get(f"/api/cloud?slug={slug}")
        gj = g.get_json(silent=True) or {}
        ok(g.status_code == 200 and gj.get("locked") is True and gj.get("ready") is False and "quote" not in gj and "keys" not in gj,
           f"GET /api/cloud locked: locked:true, not ready, no quote, no keys ({sorted(gj)})")
        ok(gj.get("edit_ready") is True, "... edit_ready:true on an edit that is ready (where the card draws its greyed button)")
        ok(any(LOCKED_TXT in str(w) for w in gj.get("why") or []), f"... its why: '{LOCKED_TXT}'")
        gs = c.get(f"/api/cloud?slug={slug}&state=1").get_json(silent=True) or {}
        ok(gs.get("locked") is True and "edit_ready" not in gs and "quote" not in gs, "GET ?state=1 locked (a finished video): the state only")
        gk = c.get("/api/cloudkeys")
        gkj, gkt = gk.get_json(silent=True) or {}, gk.get_data(as_text=True)
        ok(gk.status_code == 200 and gkj.get("locked") is True and gkj.get("keys") == [] and SENTINEL not in gkt
           and CK.mask(SENTINEL) not in gkt, "GET /api/cloudkeys locked: locked:true and no key rows (not even masked)")
        r1 = c.post("/api/cloud", json={"slug": slug, "offer": "fk-offer", "usd_h": 0.5}, headers=H)
        j1 = r1.get_json(silent=True) or {}
        ok(r1.status_code == 423 and j1.get("locked") is True and str(j1.get("error", "")).startswith(LOCKED_TXT),
           f"POST /api/cloud (Render) locked: 423 + '{LOCKED_TXT}' ({r1.status_code})")
        r2 = c.post("/api/cloudkeys", json={"provider": "vast", "key": "vastLOCKEDkey0123456789abcdefABCDEF01"}, headers=H)
        ok(r2.status_code == 423 and (r2.get_json(silent=True) or {}).get("locked") is True and LOCKED_TXT in r2.get_data(as_text=True),
           f"POST /api/cloudkeys (save a key) locked: 423 + coming soon ({r2.status_code})")
        r3 = c.post("/api/cloudkeys", json={"remove": "runpod"}, headers=H)
        ok(r3.status_code == 423, f"POST /api/cloudkeys (remove a key) locked: 423 ({r3.status_code})")
        ok(open(ENV, "rb").read() == env_before, "... .env untouched: no paid key is saved or removed before the feature works")
        ok(c.post("/api/cloud", json={"slug": slug}).status_code == 403, "... a POST without X-Studio is still 403 (the page-only rule first)")

        # ---- the CLI + the module, locked (run first: never a quote on disk that a run could use)
        r = C.run(slug, offer_id="fk1", yes=True, check=False)
        ok(r is False and C.state(slug).get("state") == "none", "cloud.run() itself refuses while locked (nothing written over a card)")
        for argv, what in (([slug, "run", "--yes", "--offer", "fk1"], "run --yes --offer"),
                           ([slug, "run", "--yes", "--offer", "fk1", "--detach"], "run --yes --offer --detach"),
                           ([slug, "resume", "--yes"], "resume --yes"),
                           (["resume", slug, "--yes", "--detach"], "resume --yes --detach (the command first)"),
                           ([slug, "quote"], "quote"),
                           (["estimate", slug], "estimate (= quote)")):
            rc, out = _main_out(argv)
            ok(rc == 1 and LOCKED_TXT in out, f"python -m studio.cloud {what} locked: refused, '{LOCKED_TXT}' (rc {rc})")
        try:
            real_q(slug)
            ok(False, "cloud.quote() itself refuses while locked (it returned a price)")
        except Exception as e:                                   # noqa: BLE001
            ok(LOCKED_TXT in str(e), f"cloud.quote() itself refuses while locked ({type(e).__name__})")
        ok(not started and not calls and not FK.registry().get("boxes") and not os.path.exists(C.quote_path(slug))
           and C.state(slug).get("state") == "none",
           f"... the page and the CLI: nothing started or detached, no quote / price list, no box, no card state ({started[:1]} {calls[:2]})")

        # ---- the setup guide (studio/cloudsetup.py), locked: refused by the CLI, {locked: true} from the API - no key read, no call
        from studio import cloudsetup as CS
        real_gp, real_get, seen = CP.get_provider, CK.get, []
        getattr(API, "_S", {}).clear()
        CP.get_provider = lambda *a, **k: (seen.append(("provider", a)), real_gp(*a, **k))[1]
        CK.get = lambda *a, **k: (seen.append(("key", a)), real_get(*a, **k))[1]
        try:
            rc, out = _main_out(["setup"])
            rcv, outv = _main_out(["setup", "--provider", "vast"])
            s0 = CS.setup_state()
            g0 = c.get("/api/cloudsetup", headers=H)
            g1 = c.get("/api/cloudsetup?provider=vast&fresh=1", headers=H)
            g2 = c.get("/api/cloudsetup")
        finally:
            CP.get_provider, CK.get = real_gp, real_get
        ok(rc == 1 and rcv == 1 and LOCKED_TXT in out and LOCKED_TXT in outv and "[x]" not in out + outv and "[ ]" not in out + outv
           and "runpod.io" not in out + outv, f"python -m studio.cloud setup (and --provider vast) locked: refused, '{LOCKED_TXT}' (rc {rc} {rcv})")
        ok(s0 == {"locked": True}, f"cloudsetup.setup_state() locked: {{locked: true}} and nothing else ({s0})")
        ok(g0.status_code == 200 and g0.get_json(silent=True) == {"locked": True} and g1.get_json(silent=True) == {"locked": True},
           f"GET /api/cloudsetup locked: {{locked: true}} and nothing else ({g0.status_code} {g0.get_data(as_text=True)[:80]})")
        ok(g2.status_code == 403, f"... without X-Studio: 403 (the page-only rule first - it calls the provider once unlocked) ({g2.status_code})")
        ok(not seen and not getattr(API, "_S", {}), f"... no key read, no provider call, nothing cached while locked {seen[:2]}")
        API.subprocess.Popen, DT.relaunch = real_popen, real_relaunch   # (API.subprocess IS subprocess: the real one from here on)
        rc, out = _main_out([slug, "--check"])
        why = [ln.strip() for ln in out.splitlines() if ln.strip().startswith("- ")]
        ok(rc == 1 and "NOT READY" in out and why and LOCKED_TXT in why[0],
           "--check locked: NOT READY with the locked reason first (Claude offers Fast export only)")
        nokey = os.path.join(TMP, "nokey.env")                   # a member's PC: the real providers' checks, no key saved
        with open(nokey, "w", encoding="utf-8") as f:
            f.write("")
        fake0, ck0, held0 = os.environ.pop("YTA_CLOUD_FAKE", None), CK.ENV_FILE, dict(getattr(CK, "_HELD", {}))
        CK.ENV_FILE = nokey
        getattr(CK, "_HELD", {}).clear()
        try:
            rc, out = _main_out([slug, "--check"])
            C.UNLOCKED = True
            rc2, out2 = _main_out([slug, "--check"])
        finally:
            lock()
            if fake0 is not None:
                os.environ["YTA_CLOUD_FAKE"] = fake0
            CK.ENV_FILE = ck0
            getattr(CK, "_HELD", {}).update(held0)
        bad = [w for w in ("Cloud render keys", "RunPod", "Vast", "key is saved", "OpenSSH", "image is not published") if w in out]
        ok(rc == 1 and LOCKED_TXT in out and not bad,
           f"--check locked on a member's PC (no key): the locked line - never a key / OpenSSH / image line (no paid key asked for) {bad}")
        ok(rc2 == 1 and C.NO_KEY_WHY in out2, "... once unlocked the same --check asks for the key (the card's add-a-key line)")
        rc, out = _main_out([slug, "status"])
        ok(rc == 0 and "STATE:" in out and "LOCKED:" in out, "status still answers while locked, and says LOCKED")
        # a real `python -m studio.cloud <slug> quote` in its own process, its module locked (a future lock: UNLOCKED = False), no
        # tester switch (no YTA_CLOUD_UNLOCK in the environment, netproxy's .env without the line) - the fake provider all the same
        env = dict({k: v for k, v in os.environ.items() if k != "YTA_CLOUD_UNLOCK"}, YTA_NETPROXY_ENV=tmp_env, YTA_CLOUD_FAKE="1")
        p = subprocess.run([sys.executable, "-c", "import sys; from studio import cloud as C; C.UNLOCKED = False; "
                                                  "sys.exit(C.main(sys.argv[1:]))", slug, "quote"],
                           cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
        ok(p.returncode == 1 and LOCKED_TXT in (p.stdout or "") and not os.path.exists(C.quote_path(slug)),
           f"a real `studio.cloud <slug> quote` (its own process, its module locked, no tester switch) refuses (rc {p.returncode})")

        # ---- never lock the way out: sweep + stop while locked
        C.quote, C._all_offers = real_q, real_all
        reset_fake({"boot": ["stuck"] * 3})
        prov = FK.FakeProvider("runpod")
        over = prov.create(prov.offers({})[0], {"image": "x", "disk_gb": 40, "env": {},
                                                "label": f"ytacloud-abcdef13-ffffff-{int(time.time()) - 120}"})
        rc, out = _main_out(["sweep"])
        ok(rc == 0 and FK.registry()["boxes"][over]["state"] == "gone", "python -m studio.cloud sweep works while locked (a box past its deadline: deleted)")
        C.UNLOCKED = True                                        # a tester's run leaves a box it could not confirm deleted ...
        fresh(slug)
        reset_fake({"boot": ["selfkill_fail"], "destroy_fail": 99, "create": [None, "400", "400"]})
        r = do_run(slug)
        left = st(slug).get("state") == "box_left" and len(live_boxes()) == 1
        lock()                                                   # ... then it is locked again (the tester's .env line removed)
        FK._put(os.path.join(FK.fdir(), "faults.json"), {})
        ok(r is False and left and not _unlocked(), "(a tester's run left a box it could not confirm deleted - now locked)")
        gl = c.get(f"/api/cloud?slug={slug}").get_json(silent=True) or {}
        ok((gl.get("state") or {}).get("state") == "box_left", "GET /api/cloud locked still shows that box (the red card + Delete it now)")
        rc, out = _main_out([slug, "stop"])
        ok(rc == 0 and LOCKED_TXT not in out and not live_boxes(), f"python -m studio.cloud <slug> stop works while locked: the box is deleted (rc {rc})")
        sp = c.post("/api/cloud/stop", json={"slug": slug}, headers=H)
        ok(sp.status_code == 200 and (sp.get_json(silent=True) or {}).get("ok") is True, "POST /api/cloud/stop is never refused while locked")
        time.sleep(0.5)                                          # (its stop thread)

        # ---- the unlock (2026-11-14): What's new - the entry on top, under a NEW id, the button there NOW
        wn = json.loads(_read("library", "whatsnew.json") or "[]")
        ids = [e.get("id") for e in wn]
        top = next((e for e in wn if e.get("id") == UNLOCK_ID), {})   # (V5, 2026-11-15: a newer major release sits above it)
        tx = json.dumps(top, ensure_ascii=False)
        above = wn[:ids.index(UNLOCK_ID)] if UNLOCK_ID in ids else []
        ok(UNLOCK_ID in ids and ids.index("2026-11-13-home-tab") == ids.index(UNLOCK_ID) + 1
           and all(not str(e.get("title", "")).startswith(("Fix:", "Fixes:")) for e in above)
           and OLD_CLOUD_ID not in ids and len(set(ids)) == len(ids),
           f"What's new: the Cloud render unlock is a top entry (a major feature - Papa Tahibou TALL: on top; only newer major releases above it), "
           f"HOME right under it, never {OLD_CLOUD_ID}, no duplicate id {ids[:3]}")
        ok(top.get("date") == "2026-11-14" and "BETA" in top.get("title", "") and not top.get("title", "").startswith(("Fix:", "Fixes:"))
           and len(top.get("items") or []) >= 5 and top.get("try"),
           f"... dated 2026-11-14, a BETA feature, its items + its try line ({top.get('date')}, {len(top.get('items') or [])} items)")
        stale = [w for w in ("next update", "comes with", "appears with the update", "coming soon", "Coming soon", "future update",
                             "already save your key") if w in tx]
        ok(not stale, f"... nothing 'comes with the next update' any more: the Render on a rented GPU button is there NOW {stale}")
        need = [w for w in ("Render on a rented GPU", "Set up cloud render", "Cloud render keys", "HOME", "BEFORE anything is rented",
                            "deletes itself", "Auto-pay", "hard limit", "GraphQL API = Read/Write", "Pods with Read/Write",
                            "ask Claude: set up cloud render", "Vast.ai is not offered yet") if w not in tx]
        ok(not need, f"... what a member needs: the button, the step-by-step Set up cloud render guide in Cloud render keys on HOME, the "
                     f"price before anything is rented, the box deletes itself, their own balance is the limit, the key's rights as the "
                     f"guide names them, RunPod only (Vast.ai not offered until its own real test) {need}")
        # the price promise is the tool's own (review 2026-11-14: "if it changes in the meantime ... asks you again" while up to +10 %
        # and another card started without a new ask): it names the +10 %, the other card at the SAME provider, the ceiling the
        # member said yes to, and a bigger rise asking again - and never invites a Vast.ai key
        pr = next((x for x in top.get("items") or [] if "BEFORE anything is rented" in x), "")
        ok(all(w in pr for w in ("up to 10 % higher", "another free RunPod card at most 10 % dearer",
                                 "never above the maximum you said yes to", "asks you again", "without your yes"))
           and "in the meantime" not in tx
           and "save a Vast.ai key" not in tx and "start with RunPod" not in tx,
           f"... its price promise is what the tool does: up to +10 % or another free RunPod card at most 10 % dearer start without a "
           f"new ask, never above the maximum said yes to, a bigger rise asks again; no 'save a Vast.ai key' ({pr[:90]})")
        ok(not any(x in tx for x in (".py", "studio.", "/api/", ".env", "UNLOCK", "--yes")),
           "... in plain words (no file, command or switch names)")
        ok(not hasattr(C, "UNLOCK_NOTES"), "... and one copy only: studio/cloud.py keeps no UNLOCK_NOTES any more")
        from studio import whatsnew as W
        seen0 = W.SEEN
        try:
            W.SEEN = os.path.join(TMP, "wn_seen.json")
            with open(W.SEEN, "w", encoding="utf-8") as f:     # a member who updated to c43208c and closed its What's new: every id
                json.dump(sorted(set(ids[ids.index(UNLOCK_ID) + 1:]) | {OLD_CLOUD_ID}), f)   # of THAT file seen (mark_seen) - an
            shown = [e.get("id") for e in W.latest()]           # entry above the unlock came later: unseen (the 2026-11-15 review)
            unseen_c = [e.get("id") for e in W.unseen()]        # (what --new lists to that member)
            with open(W.SEEN, "w", encoding="utf-8") as f:     # a member who saw none of it (pulls HOME + the unlock at once)
                json.dump([], f)
            shown_new = [e.get("id") for e in W.latest()]
        finally:
            W.SEEN = seen0
        tx_of = lambda i: json.dumps(next((e for e in wn if e.get("id") == i), {}), ensure_ascii=False)
        v5c = ids.index("2026-11-16-v5") if "2026-11-16-v5" in ids else -1   # (2026-11-17: a newer MAJOR release on top of V5 -
        top_c = (set(ids[:v5c]) if v5c > 0 and all(not str(e.get("title", "")).startswith(("Fix:", "Fixes:", "V5.1"))   # Smart
                                                    for e in wn[:v5c]) else set())                                    # finder's unlock)
        ok(len(shown) == 1 and len(shown_new) == 1 and UNLOCK_ID in unseen_c
           and all(("Render on a rented GPU" in tx_of(i) and "Cloud render keys" in tx_of(i)) or i in top_c for i in shown + shown_new),
           f"... the unlock's news IS shown - to a member who closed c43208c's popup and to one who saw nothing yet (popup + python -m "
           f"studio.whatsnew show ONE entry and closing it marks all seen: the entry shown is the unlock, a newer major release "
           f"that names it, or a newer major release on top of V5 - while the unlock stays unseen, --new lists it) {shown} {shown_new}")

        # ---- Claude: when to offer it, the money rules, the guided setup - and what a future lock says
        ee = _read(".claude", "skills", "editor-export", "SKILL.md")
        sec = ee[ee.find("## Cloud render"):] if "## Cloud render" in ee else ""
        head = sec.split("\n", 1)[0]
        ok(sec and "LOCKED" not in head and "coming soon" not in head.lower() and "Unlocked for every member since 2026-11-14" in sec
           and "NEVER offer it" not in sec and "ONCE UNLOCKED" not in sec and "Not tested on a real box yet" not in sec,
           "the editor-export skill: Cloud render unlocked since 2026-11-14 - no 'LOCKED - coming soon', no 'never offer it'")
        # 2026-11-15: the offer moved into make-video's step 5 (this 40 KB guide had loaded at every approval only to make it):
        # the paragraph is there, word for word, and no copy is left here
        mv = _read(".claude", "skills", "make-video", "SKILL.md")
        s5 = mv[mv.find("\n5. **Approve**"):] if "\n5. **Approve**" in mv else ""
        s5 = s5[:s5.find("\n## ")] if "\n## " in s5 else s5
        ok("   - **Cloud render - when to offer it (one line, at the same moment as Fast export - the edit is ready):** FIRST "
           "`python -m studio.cloud <slug> --check`" in s5 and "When to offer it (one line" not in sec
           and "next to Fast export, in step 5 of the make-video skill" in sec,
           "... its 'When to offer it' is make-video's step 5 now (one line, with Fast export, --check READY first) - moved, not copied")
        ok(all(w in s5 for w in ("`--check` and `quote` cost nothing", "WAIT for the member's answer",
                                 "load the editor-export skill BEFORE you run anything", "only after the member's yes in the chat to that "
                                 "quoted GPU and price")),
           "... and step 5's offer line: check + quote first (free), wait for the member's yes, load this guide (its Money rules) for "
           "the run")
        # 2026-11-15 (the review of 0479df6): this guide loads only after the yes, so its "say with the price what starts WITHOUT a
        # new ask" moved into step 5's Cloud render line - the member hears the +10 % / the other card BEFORE their yes, as on the
        # page's confirm box; the Money rules here keep a pointer and the run's own rule (one provider, the ceiling)
        cr = next((ln for ln in s5.splitlines() if ln.startswith("   - **Cloud render - when to offer it")), "")
        na = cr.find("with that price, before the member's yes, what starts WITHOUT a new ask")
        ok(0 < cr.find("`python -m studio.cloud <slug> quote`") < na
           and all(w in cr[na:] for w in ("up to 10 % higher when the box starts", "another free card at the SAME provider at most 10 % "
                                          "dearer", "never above the quote's \"never more than\""))
           and "another free card at the SAME provider at most 10 % dearer" not in sec
           and "is said with the price, BEFORE the member's yes" in sec and "a run stays at the SAME provider" in sec,
           "... step 5's Cloud render line says WITH the price, before the member's yes, what starts without a new ask (+10 %, another "
           "free card at the SAME provider at most 10 % dearer, never above its 'never more than') - moved from this guide's Money "
           "rules (they point at it and keep: a run stays at the SAME provider)")
        ok("ONLY after the member said yes in the chat to that quoted GPU and price" in sec and "Money rules for Claude (hard)" in sec
           and "never type, read, ask for or print a key" in sec,
           "... the money rules kept: run --yes only after the member's yes in the chat to the quoted GPU and price, never a key")
        ok("- **Guide the member through the setup" in sec and "python -m studio.cloud setup" in sec and "Set up cloud render" in sec,
           "... the guided setup kept (python -m studio.cloud setup + the page's Set up cloud render guide on HOME)")
        ok("`UNLOCKED`" in sec and "YTA_CLOUD_UNLOCK=1" in sec and LOCKED_TXT in sec
           and "Cloud render is coming soon - it unlocks in a future update" in sec,
           "... and what a future lock looks like (the one switch, the tester's switch, the refusal line, what to tell a member)")
        ok("Tested on real boxes (2026-11-14" in sec and "Vast.ai has NOT been run against its real API yet" in sec,
           "... the honest test status: RunPod tested on real boxes, Vast.ai not yet")
        desc = ee.split("\n---", 1)[0]
        ok("LOCKED" not in desc and "coming soon" not in desc and "when to OFFER" not in desc and "after the member's yes to the Fast "
           "export / Cloud render offer" in desc and "step 5 of the make-video skill" in desc
           and "set up cloud render" in desc and "only after the member's yes in the chat to the quoted GPU and price" in desc,
           "... and its description loads it after the member's yes to make-video's offer (no longer at every approval) - no LOCKED")
        ok("Cloud render is LOCKED" not in mv and mv.count("Fast export / Cloud render offer") >= 2,
           "the make-video skill: its description + step 5 offer Fast export / Cloud render (no LOCKED)")
        ok(CLAUDE_ROW in _read("CLAUDE.md") and CLAUDE_ROW in _read("AGENTS.md")
           and not any("LOCKED - coming soon" in _read(f_) for f_ in ("CLAUDE.md", "AGENTS.md")),
           "CLAUDE.md + AGENTS.md: the editor-export row loads it after a yes to make-video's step-5 offer and runs Cloud render only "
           "after the member's yes to its price")
        envx = _read(".env.example")
        ok("COMING SOON" not in envx and "Cloud render (optional, BETA)" in envx, ".env.example: Cloud render (optional, BETA) - no 'coming soon'")

        # ---- the shipped default again (UNLOCKED = True, NO tester switch: the environment and netproxy's .env without the line):
        # the server answers locked:false - the page's card draws the real offer, the keys box and its guide show
        lock()
        C.UNLOCKED = True
        API._Q.clear()
        getattr(API, "_S", {}).clear()
        API._SWEEP["at"] = time.time()
        gk2 = c.get("/api/cloudkeys").get_json(silent=True) or {}
        ok(gk2.get("locked") is False and any(k.get("set") for k in gk2.get("keys") or []) and SENTINEL not in json.dumps(gk2),
           "unlocked, no tester switch: GET /api/cloudkeys says locked:false + the masked keys (the keys box shows)")
        fresh(slug)
        g2 = c.get(f"/api/cloud?slug={slug}")
        g2j = g2.get_json(silent=True) or {}
        ok(g2.status_code == 200 and g2j.get("locked") is False and "keys" in g2j and "ready" in g2j
           and not any(LOCKED_TXT in str(w) for w in g2j.get("why") or [])
           and g2j.get("edit_ready") is True,          # (2026-11-19, bug mwn1ggm8: edit_ready comes with the real readiness too)
           f"... GET /api/cloud says locked:false with the run's readiness + keys (the card's real offer, not 'Coming soon') "
           f"({g2j.get('locked')}, ready {g2j.get('ready')})")
        g3 = c.get("/api/cloudsetup", headers=H).get_json(silent=True) or {}
        ok(g3.get("locked") is False and [x.get("id") for x in g3.get("steps") or []] == ["account", "credit", "key", "ready"],
           f"... GET /api/cloudsetup says locked:false with the guide's 4 steps ({g3.get('locked')})")
        rc, out = _main_out([slug, "--check"])
        ok(LOCKED_TXT not in out, "... and --check never says the locked line")
    finally:
        C.quote, C._all_offers = real_q, real_all
        API.subprocess.Popen, DT.relaunch = real_popen, real_relaunch
        NPX.ENV_FILE = real_env_file
        C.UNLOCKED = unl0 if unl0 is not None else True
        if env_unl0 is None:
            os.environ.pop("YTA_CLOUD_UNLOCK", None)
        else:
            os.environ["YTA_CLOUD_UNLOCK"] = env_unl0
        with open(ENV, "wb") as f:
            f.write(env_before)
        API._Q.clear()
        API._SWEEP["at"] = 0.0
        reset_fake()
        fresh(slug)


# ================================================================== U: the setup guide (unlocked, the fake provider)
GUIDE_LINKS = ("https://console.runpod.io/signup", "https://console.runpod.io/user/billing",   # RunPod's console (docs.runpod.io,
               "https://console.runpod.io/user/credentials")                                       # "Manage credentials", 2026-11)
VAST_LINKS = ("https://cloud.vast.ai/billing/", "https://cloud.vast.ai/manage-keys/")              # the page's Vast.ai buttons


def test_u():
    if not section("U", "the setup guide: account / credit / key / ready, the balance and what is next - never the key"):
        return
    from flask import Flask
    from app import cloudexport_api as API
    from studio import cloudsetup as CS
    ck0, held0, env_before = CK.ENV_FILE, dict(getattr(CK, "_HELD", {})), open(ENV, "rb").read()
    env0 = {k: os.environ.get(k) for k in ("YTA_CLOUD_FAKE_BALANCE", "YTA_CLOUD_FAKE_ECHO")}
    real_gp, pcalls, outs = CP.get_provider, [], []
    spy = lambda *a, **k: (pcalls.append(a), real_gp(*a, **k))[1]    # noqa: E731
    nokey = os.path.join(TMP, "setup_nokey.env")
    with open(nokey, "w", encoding="utf-8") as f:
        f.write("# a member's .env: no cloud key yet\n")
    ids = ["account", "credit", "key", "ready"]

    def state(provider="runpod", **env):
        for k, v in env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = str(v)
        s = CS.setup_state(provider)
        outs.append(json.dumps(s))
        return s, {x["id"]: x for x in s.get("steps") or []}

    def cli(*argv):
        rc, out = _main_out(["setup", *argv])
        outs.append(out)
        return rc, out

    try:
        C.UNLOCKED = True
        CP.get_provider = spy
        # ---- no key yet
        CK.ENV_FILE = nokey
        getattr(CK, "_HELD", {}).clear()
        reset_fake()
        s, b = state(YTA_CLOUD_FAKE_BALANCE=None, YTA_CLOUD_FAKE_ECHO=SENTINEL)
        ok(s.get("locked") is False and [x["id"] for x in s.get("steps") or []] == ids
           and all(set(x) >= {"id", "done", "note"} for x in s["steps"]),
           f"unlocked: {{locked: false}} + the steps in order {ids}, each with done + a note")
        ok(all(x["done"] is False for x in s["steps"]) and s["next"] == "account" and s["code"] == "nokey" and s["balance_usd"] is None
           and s["mask"] == "", f"no key: nothing done, next = account, no balance, no mask ({s['next']} {s['code']})")
        ok(not pcalls, "no key: no provider call")
        ok((b["account"]["url"], b["credit"]["url"], b["key"]["url"]) == GUIDE_LINKS and b["ready"]["url"] is None,
           "the official RunPod pages (console.runpod.io): sign-up, Billing, Credentials (the API Keys tab)")
        kn = b["key"]["note"]
        ok(all(w in kn for w in ("Credentials -> API Keys tab -> Create API Key", "Settings", "Restricted", "GraphQL API = Read/Write",
                                 "REST API = Pods Read/Write")) and "Catalog" not in kn and "$10" in b["credit"]["note"]
           and "Auto-pay OFF" in b["credit"]["note"] and "automatic payments" not in b["credit"]["note"],
           "... the key's rights as RunPod's docs name them (Credentials -> API Keys tab, older pages: Settings; GraphQL API = Read/"
           "Write, REST API = Pods Read/Write, no Catalog) and the credit's advice ($10, RunPod's own Auto-pay OFF) in the notes")
        rc, out = cli()
        ok(rc == 0 and "[ ] 1. Account" in out and "[ ] 4. Ready" in out and out.count("open: ") == 1
           and f"open: {GUIDE_LINKS[0]}" in out and "NEXT: " in out and "THEMSELVES" in out,
           "python -m studio.cloud setup, no key: the checklist [ ] + the sign-up link of the next step + NEXT")
        # ---- the key saved but refused (its error text echoes the key: scrubbed)
        CK.ENV_FILE = ck0
        getattr(CK, "_HELD", {}).update(held0)
        reset_fake({"check": ["401", "401"]})                      # (the state, then the CLI)
        s, b = state()
        ok(b["key"]["done"] is False and b["key"]["code"] == "refused" and s["next"] == "key" and s["code"] == "refused"
           and b["account"]["done"] is None and b["credit"]["done"] is None and s["balance_usd"] is None and b["ready"]["done"] is False,
           f"key refused: key [ ] refused, account / credit cannot tell, next = key ({s['next']} {s['code']})")
        ok(SENTINEL not in json.dumps(s) and s["mask"] == CK.mask(SENTINEL) and "[key hidden]" not in b["key"]["note"],
           "... the key never in the answer (only its mask), the provider's echo never reaches the note")
        rc, out = cli()
        ok(rc == 0 and "[ ] 3. Key" in out and f"open: {GUIDE_LINKS[2]}" in out and SENTINEL not in out,
           "... the CLI: [ ] 3. Key + the API keys page")
        # ---- the provider does not answer / an unexpected error: plain words, never a stack trace
        reset_fake({"check": ["down"]})
        s, b = state()
        ok(b["key"]["code"] == "offline" and s["next"] == "key" and "did not answer" in b["key"]["note"] and "runpod.io" not in s["say"],
           f"offline: key [ ] 'did not answer - check your internet' (no page to open) ({b['key']['code']})")

        def boom(*a, **k):
            raise RuntimeError(f"boom {SENTINEL}")
        CP.get_provider = boom
        s, b = state()
        rc, out = cli()
        CP.get_provider = spy
        ok(b["key"]["code"] == "error" and "RuntimeError" in b["key"]["note"] and "boom" not in json.dumps(s)
           and "Traceback" not in json.dumps(s) + out and rc == 0,
           "an unexpected error: 'could not check ... (RuntimeError)' - no stack trace, not its text")
        # ---- balance $0 / low / $10 / not shown / a key that may not read it
        reset_fake()
        s, b = state(YTA_CLOUD_FAKE_BALANCE="0")
        ok(b["account"]["done"] is True and b["key"]["done"] is True and b["credit"]["done"] is False and b["credit"]["code"] == "zero"
           and s["balance_usd"] == 0.0 and s["next"] == "credit" and s["code"] == "zero" and b["ready"]["done"] is False,
           f"balance $0: account [x], key [x], credit [ ] zero, next = credit ({s['balance_usd']} {s['next']})")
        rc, out = cli()
        ok(rc == 0 and "[x] 1. Account" in out and "[ ] 2. Credit" in out and "$0.00" in out and "[x] 3. Key" in out
           and f"open: {GUIDE_LINKS[1]}" in out and out.count("open: ") == 1 and CK.mask(SENTINEL) in out,
           "... the CLI: [x] / [ ] + the Billing page as the next step (the key as its mask)")
        s, b = state(YTA_CLOUD_FAKE_BALANCE="1.5")
        ok(b["credit"]["done"] is True and b["credit"]["code"] == "low" and s["balance_usd"] == 1.5 and s["next"] is None
           and "$1.50" in b["credit"]["note"], f"balance $1.50: credit [x] with a warning under $2 ({b['credit']['code']})")
        s, b = state(YTA_CLOUD_FAKE_BALANCE="10")
        ok(all(x["done"] is True for x in s["steps"]) and s["balance_usd"] == 10.0 and s["next"] is None and s["code"] == "ready"
           and "$10.00" in b["credit"]["note"] and "Render on a rented GPU" in b["ready"]["note"],
           f"balance $10: every step [x], next = none, ready ({s['code']})")
        rc, out = cli()
        ok(rc == 0 and out.count("[x]") == 4 and "ALL SET" in out and "open: " not in out, "... the CLI: 4 x [x] + ALL SET")
        s, b = state(YTA_CLOUD_FAKE_BALANCE="none")
        ok(b["credit"]["done"] is None and b["credit"]["code"] == "unknown" and s["balance_usd"] is None and b["ready"]["done"] is True,
           "the balance not shown: credit cannot tell [?] - not blocking (ready)")
        rc, out = cli()
        ok("[?] 2. Credit" in out, "... the CLI: [?] 2. Credit")
        reset_fake({"balance": ["401"]})
        s, b = state(YTA_CLOUD_FAKE_BALANCE="10")
        ok(b["key"]["done"] is False and b["key"]["code"] == "nographql" and s["next"] == "key"
           and "GraphQL API = Read/Write" in b["key"]["note"] and SENTINEL not in json.dumps(s),
           "a key that may not read the balance: key [ ] - a new key with GraphQL API = Read/Write")
        # ---- the balance read failed (no answer / too many requests / an unexpected error): never ALL SET - a $0 member after a
        #      blip was told "All set!" (credit [?] let ready through); only a balance the provider does not show stays non-blocking
        real_bal = FK.FakeProvider.balance

        def bal_boom(self):
            raise RuntimeError(f"boom {SENTINEL}")
        for fl, want in ((["down", "down"], "offline"), (["rate", "rate"], "rate"), (None, "error")):
            reset_fake({"balance": fl} if fl else {})
            if fl is None:
                FK.FakeProvider.balance = bal_boom
            try:
                s, b = state(YTA_CLOUD_FAKE_BALANCE="0")
                rc, out = cli()
            finally:
                FK.FakeProvider.balance = real_bal
            ok(b["credit"]["done"] is None and b["credit"]["code"] == want and b["key"]["done"] is True and b["ready"]["done"] is False
               and s["next"] == "ready" and s["code"] == want and "ALL SET" not in out and "NEXT: " in out and "open: " not in out
               and "boom" not in json.dumps(s) + out and rc == 0,
               f"the balance read failed ({want}): credit [?], ready [ ] {want}, next = ready - NEXT, never ALL SET "
               f"({s['next']} {s['code']}, ALL SET in the CLI: {'ALL SET' in out})")
        reset_fake({"balance": ["missing", "missing"]})
        s, b = state(YTA_CLOUD_FAKE_BALANCE="10")
        rc, out = cli()
        ok(b["credit"]["done"] is None and b["credit"]["code"] == "unknown" and b["ready"]["done"] is True and s["code"] == "ready"
           and "ALL SET" in out, "... the balance field missing (not shown): still non-blocking - ready, ALL SET")
        # ---- Vast.ai (opened by the tester's switch - members get it only after its own real test, V): its balance is never shown
        #      (the real class makes no call - the fake does the same), the no-key text never promises it
        vonly = os.path.join(TMP, "setup_vast.env")
        with open(vonly, "w", encoding="utf-8") as f:
            f.write(f"# only a Vast.ai key\nVAST_API_KEY={SENTINEL_V}\n")
        CK.ENV_FILE = nokey
        getattr(CK, "_HELD", {}).clear()
        reset_fake()
        with vast_open():
            s, b = state("vast", YTA_CLOUD_FAKE_BALANCE="10")
            rc, out = cli("--provider", "vast")
        cn = b["credit"]["note"]
        ok(s["label"] == "Vast.ai" and b["credit"]["done"] is False and "balance shows here" not in cn and "not shown here" in cn
           and "Billing" in cn and "Auto-pay" not in cn and "balance shows here" not in out and "[ ] 2. Credit" in out,
           f"Vast.ai, no key: credit [ ] - add credit on its Billing page, its balance is not shown here (never 'shows here') ({cn[-80:]})")
        CK.ENV_FILE = vonly
        with vast_open():
            s, b = state("vast", YTA_CLOUD_FAKE_BALANCE="10")
            rc, out = cli("--provider", "vast")
        ok(b["credit"]["done"] is None and b["credit"]["code"] == "unknown" and "not shown for Vast.ai" in b["credit"]["note"]
           and s["balance_usd"] is None and b["key"]["done"] is True and b["ready"]["done"] is True and s["code"] == "ready"
           and "[?] 2. Credit" in out and "$10" not in out and SENTINEL_V not in json.dumps(s) + out,
           f"Vast.ai, a key saved: credit [?] 'not shown for Vast.ai' (as the real class: no balance), ready - never a $ balance "
           f"({b['credit']['code']} {s['balance_usd']})")
        CK.ENV_FILE = ck0
        getattr(CK, "_HELD", {}).update(held0)
        # ---- the ready step's own failures: this PC has no OpenSSH client / the image is not published (the real checks, run
        #      under the fake with YTA_CLOUD_FAKE_LOCAL=1)
        real_tf, real_img = SSH.tools_found, C.IMAGE_PUBLISHED
        local_codes = set()
        os.environ["YTA_CLOUD_FAKE_LOCAL"] = "1"
        try:
            for tf, img, want, words in (((False, ["ssh", "sftp"]), True, "nossh", "OpenSSH Client"),
                                         ((True, []), False, "noimage", "not published")):
                SSH.tools_found = (lambda r: (lambda: r))(tf)
                C.IMAGE_PUBLISHED = img
                reset_fake()
                s, b = state(YTA_CLOUD_FAKE_BALANCE="10")
                rc, out = cli()
                local_codes.add(s["code"])
                ok(b["ready"]["done"] is False and b["ready"]["code"] == want and s["next"] == "ready" and s["code"] == want
                   and words in s["say"] and "ALL SET" not in out and "open: " not in out and b["credit"]["done"] is True,
                   f"the ready step: {want} -> ready [ ], next = ready, '{words}' - no link, never ALL SET ({s['code']})")
        finally:
            SSH.tools_found, C.IMAGE_PUBLISHED = real_tf, real_img
            os.environ.pop("YTA_CLOUD_FAKE_LOCAL", None)
        rc, out = _main_out(["setup", "--provider", "nope"])
        ok(rc == 2 and "runpod or vast" in out, f"setup --provider nope: refused (rc {rc})")
        # ---- the page's API: the same answer, cached 30 s, Check again asks again, only from the page
        reset_fake()
        os.environ["YTA_CLOUD_FAKE_BALANCE"] = "0"
        app = Flask(__name__)
        app.register_blueprint(API.bp)
        API._SWEEP["at"] = time.time()
        API._S.clear()
        c = app.test_client()
        H = {"X-Studio": "1"}
        n0 = len(pcalls)
        r = c.get("/api/cloudsetup", headers=H)
        j = r.get_json(silent=True) or {}
        outs.append(r.get_data(as_text=True))
        ok(r.status_code == 200 and j.get("locked") is False and [x["id"] for x in j.get("steps") or []] == ids and j.get("next") == "credit"
           and j.get("balance_usd") == 0.0 and j.get("code") == "zero" and len(pcalls) > n0,
           f"GET /api/cloudsetup: the setup_state JSON (balance $0 -> next credit) ({r.status_code} {j.get('next')})")
        n1 = len(pcalls)
        os.environ["YTA_CLOUD_FAKE_BALANCE"] = "10"
        j2 = c.get("/api/cloudsetup", headers=H).get_json(silent=True) or {}
        ok(len(pcalls) == n1 and j2.get("next") == "credit", "... a 2nd GET within 30 s: cached, no provider call")
        r3 = c.get("/api/cloudsetup?fresh=1", headers=H)
        j3 = r3.get_json(silent=True) or {}
        outs.append(r3.get_data(as_text=True))
        ok(len(pcalls) > n1 and j3.get("next") is None and j3.get("code") == "ready" and j3.get("balance_usd") == 10.0,
           "... Check again (fresh=1) asks the provider again: all set")
        os.environ["YTA_CLOUD_FAKE_BALANCE"] = "0"
        sv = c.post("/api/cloudkeys", json={"provider": "runpod", "key": "rpa_GUIDEtest0123456789abcdefABCDEF"}, headers=H)
        j4 = c.get("/api/cloudsetup", headers=H).get_json(silent=True) or {}
        ok(sv.status_code == 200 and j4.get("next") == "credit" and j4.get("mask") == CK.mask("rpa_GUIDEtest0123456789abcdefABCDEF"),
           "... a key saved on the page drops the cached answer (the guide asks again)")
        with vast_open():
            rv = c.get("/api/cloudsetup?provider=vast", headers=H)
        ok(rv.status_code == 200 and (rv.get_json(silent=True) or {}).get("label") == "Vast.ai",
           "?provider=vast: the Vast.ai steps (Vast.ai opened by the tester's switch)")
        API._S.clear()
        reset_fake({"balance": ["down"]})
        os.environ["YTA_CLOUD_FAKE_BALANCE"] = "10"
        n2 = len(pcalls)
        jb = c.get("/api/cloudsetup", headers=H).get_json(silent=True) or {}
        jb2 = c.get("/api/cloudsetup", headers=H).get_json(silent=True) or {}
        ok(jb.get("code") == "offline" and jb.get("next") == "ready" and len(pcalls) == n2 + 2 and jb2.get("code") == "ready",
           f"... a failed balance read is never cached: the next GET asks again ({jb.get('code')} -> {jb2.get('code')}, "
           f"{len(pcalls) - n2} provider calls)")
        os.environ["YTA_CLOUD_FAKE_BALANCE"] = "0"
        ok(c.get("/api/cloudsetup").status_code == 403
           and c.get("/api/cloudsetup", headers={"X-Studio": "1", "Origin": "https://example.com"}).status_code == 403,
           "... only from the studio page: no X-Studio or another web site -> 403")
        ok(c.get("/api/cloudsetup?provider=nope", headers=H).status_code == 400, "... an unknown provider -> 400")
        ok(not any(SENTINEL in o or quote(SENTINEL, safe="") in o or "GUIDEtest0123456789abcdef" in o for o in outs),
           f"the key in NO answer and no CLI line of the guide ({len(outs)} answers) - its mask at most")

        # ---- the page: the guide INSIDE #cloudkeys (hidden with it while locked), above the key rows, official links only
        page = _read("app", "static", "index.html")
        f0 = page.find('<footer class="gem" id="cloudkeys" hidden>')
        f1 = page.find("</footer>", f0)
        box = page[f0:f1] if f0 >= 0 and f1 > f0 else ""
        g0, rows = box.find('id="ckGuide"'), box.find('id="ckRows"')
        ok(0 < g0 < rows, "the page: the step-by-step guide sits INSIDE the hidden #cloudkeys box, above the key rows")
        guide = box[g0:rows]
        hrefs = re.findall(r'href="([^"]+)"', guide)
        anchors = re.findall(r"<a\b[^>]*>", guide)
        ok(sorted(hrefs) == sorted(GUIDE_LINKS + VAST_LINKS) and all('target="_blank"' in a and 'rel="noopener noreferrer"' in a for a in anchors)
           and len(anchors) == 5, f"... its buttons open RunPod's (and Vast.ai's) own pages in a new tab, rel=noopener noreferrer {hrefs}")
        ok(GUIDE_LINKS == tuple(CS.LINKS["runpod"][k] for k in ("account", "credit", "key"))
           and VAST_LINKS == tuple(CS.LINKS["vast"][k] for k in ("credit", "key")),
           "... the page's buttons and the CLI / Claude's links are the same pages (studio/cloudsetup.py LINKS)")
        rp_only = re.findall(r"<(?:p|li)\b[^>]*\bdata-rp\b[^>]*>", guide)
        vbox = re.search(r'<div class="ckg-v" id="ckgVast" hidden>(.*?)</div>', guide, re.S)
        ok(len(rp_only) == 4 and all('data-step="' in x for x in rp_only[1:]) and 'data-i18n="idx.ck.g_intro"' in rp_only[0]
           and vbox and "cloud.vast.ai/billing/" in vbox.group(1) and "runpod" not in vbox.group(1).lower(),
           f"... RunPod's own steps (the intro, account, credit, the key page) marked data-rp; a hidden Vast.ai block with its own "
           f"pages ({len(rp_only)} data-rp)")
        ok(guide.count("<li data-step=") == 5 and 'onclick="ckGuide(1)"' in guide and 'data-i18n="idx.ck.g_check"' in guide
           and guide.count('class="ckg-tick"') == 5, "... 5 numbered steps, a tick each, one Check again button")
        i = page.find("async function ckGuide(")
        fn = page[i:page.find("\nfunction ", i)] if i >= 0 else ""
        ok('fetch("/api/cloudsetup' in fn and '"X-Studio":"1"' in fn and "f.hidden)return;" in fn and "if(s.locked){" in fn,
           "... it asks GET /api/cloudsetup (X-Studio) only while the box is shown; a lock since the page loaded hides it")
        ok("if(s.locked===false){ckShow(s.keys);ckgInit();" in page and page.count("ckgInit();") == 1,
           "... the guide starts only when GET /api/cloudkeys said locked:false")
        ok(not re.search(r"\b(confirm|alert|prompt)\(", fn), "... no confirm() / alert() / prompt()")
        css = page[page.find(".gem .ckguide{"):page.find(".gem .ckg-msg.bad{")]
        ok(css and "margin-left" not in css and "margin-right" not in css and "padding-left" not in css and "text-align:left" not in css
           and "margin-inline-start:auto" in css and "border-inline-start" in css and '[dir="rtl"]' in css
           and not re.search(r"(?<![,(])#[0-9a-fA-F]{3,6}\b", css),
           "... its CSS: logical properties (Arabic mirrors), every colour a token with the classic fallback (Night + Classic)")
        langs = {c_: json.loads(_read("app", "static", "i18n", c_ + ".json") or "{}") for c_ in ("en", "de", "es", "pt-BR", "fr", "nl", "ar")}
        keys = sorted(k for k in langs["en"] if k.startswith(("idx.ck.g_", "idx.ck.g1", "idx.ck.g2", "idx.ck.g3", "idx.ck.g4", "idx.ck.g5",
                                                               "idx.ck.gmsg_", "idx.ck.gv")))
        used = set(re.findall(r'data-i18n(?:-html)?="(idx\.ck\.g[^"]*)"', guide)) | set(re.findall(r't\("(idx\.ck\.g[^"]*)"', page))
        miss = [f"{c_}:{k}" for c_, d in langs.items() for k in keys if not d.get(k)]
        ok(len(keys) >= 25 and not miss and used <= set(keys), f"every guide key ({len(keys)}) in all 7 languages {miss[:4]}")
        # one name for one setting: step 2 and the tip under the guide both name RunPod's own "Auto-pay" (its Billing page), the
        # same limit words; French says tu in the whole box (and the card), Spanish writes "video" as the rest of es.json
        two = [c_ for c_, d in langs.items() if not ("<b>Auto-pay</b>" in d.get("idx.ck.g2", "") and "Auto-pay" in d.get("idx.ck.tip", ""))
               or re.search(r"automati|automáti|التلقائي", d.get("idx.ck.g2", "") + d.get("idx.ck.tip", ""), re.I)]
        ok(not two and "hard limit" in langs["en"]["idx.ck.g2"] and "hard limit" in langs["en"]["idx.ck.tip"]
           and all("Catalog" not in d.get("idx.ck.g3", "") and "Credentials" in d.get("idx.ck.g3", "")
                   and "GraphQL API" in d.get("idx.ck.g3", "") + d.get("idx.ck.gmsg_nographql", "") for d in langs.values()),
           f"... step 2 and the tip name the same setting, RunPod's own Auto-pay, in every language; step 3 = Credentials, no "
           f"Catalog {two}")
        cloud_fr = {k: v for k, v in langs["fr"].items() if k.startswith(("idx.ck.", "idx.cl."))}
        vous = [k for k, v in cloud_fr.items() if re.search(r"\b(vous|votre|vos)\b", v, re.I)
                or [w for w in re.findall(r"\b[A-Za-zéèêà]+ez\b", v) if w.lower() not in ("chez", "assez")]]
        vid = [k for k, v in langs["es"].items() if k.startswith(("idx.ck.", "idx.cl.")) and "vídeo" in v]
        ok(not vous and not vid, f"... French: tu in the whole Cloud render box + card {vous[:5]}; Spanish: 'video' only {vid[:5]}")
        codes = set(re.findall(r'"([a-z]+)"', page[page.find("const CKG_CODES="):page.find("\n", page.find("const CKG_CODES="))]))
        ok(codes and all(f"idx.ck.gmsg_{x}" in langs["en"] for x in codes), f"... a message for every code the page shows ({len(codes)})")
        made = set()
        for fl, env in (({"check": ["401"]}, "10"), ({"check": ["down"]}, "10"), ({"balance": ["401"]}, "10"), ({}, "0"), ({}, "10")):
            reset_fake(fl)
            made.add(state(YTA_CLOUD_FAKE_BALANCE=env)[0]["code"])
        for fl in ("down", "rate"):
            reset_fake({"balance": [fl]})
            made.add(state(YTA_CLOUD_FAKE_BALANCE="10")[0]["code"])
        made |= local_codes
        CK.ENV_FILE = nokey
        made.add(state()[0]["code"])
        CK.ENV_FILE = ck0
        ok(made <= codes and {"offline", "rate", "nossh", "noimage"} <= made,
           f"... every code the server answers is one the page words {sorted(made - codes)} ({sorted(made)})")

        # ---- a key saved / removed WHILE the guide's GET still asks the provider (a slow RunPod: up to 2 x 30 s): that GET's
        #      answer (worked out with the OLD key) is never cached over the save's clear - the next plain GET asks again
        #      (a generation counter: keys_post bumps it with _S.clear(), setup_get stores only when it did not move)
        real_ss, hold = CS.setup_state, {"n": 0}
        started, go = threading.Event(), threading.Event()

        def slow_ss(provider="runpod"):
            hold["n"] += 1
            if hold["n"] == 1:                                     # the GET that started before the save: the OLD key's answer
                started.set()
                go.wait(10)
                return {"locked": False, "provider": provider, "steps": [], "next": "key", "code": "refused", "say": "OLD key"}
            return real_ss(provider)
        CS.setup_state = slow_ss
        try:
            reset_fake()
            os.environ["YTA_CLOUD_FAKE_BALANCE"] = "10"
            for what, body, want in (("saved", {"provider": "runpod", "key": "rpa_GUIDEtest0123456789abcdefABCDEF"}, "ready"),
                                     ("removed", {"remove": "runpod"}, "nokey")):
                API._S.clear()
                hold["n"] = 0
                started.clear()
                go.clear()
                got = []
                th = threading.Thread(target=lambda: got.append(app.test_client().get("/api/cloudsetup", headers=H)), daemon=True)
                th.start()
                started.wait(10)
                pr = c.post("/api/cloudkeys", json=body, headers=H)        # the member saves / removes while it still runs
                go.set()
                th.join(10)
                jn = c.get("/api/cloudsetup", headers=H).get_json(silent=True) or {}
                outs.append(json.dumps(jn))
                ok(pr.status_code == 200 and got and hold["n"] == 2 and jn.get("code") == want,
                   f"a key {what} while the guide's GET still ran: its old answer is not cached - the next GET asks again "
                   f"({want}; got {jn.get('code')}, {hold['n']} setup_state calls)")
            API._S.clear()
            hold["n"] = 0
            go.set()
            c.get("/api/cloudsetup", headers=H)
            c.get("/api/cloudsetup", headers=H)
            ok(hold["n"] == 1, f"... with no save in between the answer is still cached 30 s ({hold['n']} setup_state calls)")
        finally:
            CS.setup_state = real_ss
            go.set()

        # ---- the page: ckGuide(1) asked while the guide's GET still runs (ckSave / ckRemove right after opening the box) is not
        #      dropped - it runs again with fresh=1 once that GET is back, so the guide never keeps the old key's answer
        node = shutil.which("node")
        g0 = page.find("let CKG={}")
        g1 = page.find("function ckgInit(", g0)
        if ok(bool(node) and 0 <= g0 < g1, "node is installed and the page's guide script was found (ckgPaint + ckGuide run in node)"):
            src = os.path.join(TMP, "ckguide.js")
            with open(src, "w", encoding="utf-8") as f:
                f.write(page[g0:g1] + "\n;globalThis.__ckg=()=>({CKG,busy:CKGBUSY});\n")
            harness = os.path.join(TMP, "ckguide_run.js")
            with open(harness, "w", encoding="utf-8") as f:
                f.write(r"""
const fs = require("fs");
const els = {};
const mk = () => ({className: "", textContent: "", hidden: false, disabled: false, title: "", setAttribute() {}, removeAttribute() {},
                   classList: {toggle() {}}, querySelector: () => mk(), focus() {}, scrollIntoView() {}});
global.$ = s => els[s] || (els[s] = mk());
global.document = {querySelectorAll: () => []};
global.CKROWS = [];                                              // no key saved: the guide asks RunPod
global.t = k => k; global.clUsd = x => "$" + x; global.ckShow = () => {}; global.ckLocked = () => {};
let log = [], n = 0;
const OLD = {locked: false, steps: [{id: "key", done: false}], next: "key", code: "refused"};
const NEW = {locked: false, steps: [{id: "key", done: true}], next: null, code: "ready"};
global.fetch = url => { log.push(url); const first = n++ === 0;      // the 1st GET: slow + the OLD key's answer
  return new Promise(r => setTimeout(() => r({json: async () => (first ? OLD : NEW)}), first ? 300 : 10)); };
eval(fs.readFileSync(process.argv[2], "utf8"));
let painted = [];
const paint0 = ckgPaint;
ckgPaint = s => { painted.push(s && s.code); paint0(s); };
const wait = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const p0 = ckGuide(0); await wait(50); ckGuide(1); await p0; await wait(200);   // open the box, Save 50 ms later
  const a = {log, code: __ckg().CKG.code, busy: __ckg().busy, painted};
  log = []; n = 0; painted = [];
  const p1 = ckGuide(0); await wait(50); ckGuide(0); await p1; await wait(200);   // the box's toggle again: no 2nd request
  console.log(JSON.stringify({a, b: {log, code: __ckg().CKG.code}}));
})().catch(e => console.log(JSON.stringify({err: String(e)})));
""")
            r = subprocess.run([node, harness, src], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
            try:
                R = json.loads(r.stdout.strip().splitlines()[-1])
            except (ValueError, IndexError):
                R = {}
            a, b = R.get("a") or {}, R.get("b") or {}
            ok(a.get("log") == ["/api/cloudsetup?provider=runpod", "/api/cloudsetup?provider=runpod&fresh=1"] and a.get("code") == "ready"
               and a.get("busy") == 0 and a.get("painted") == ["ready"],
               "... the page (node): a key saved while the guide's GET runs -> that refresh runs once it is back, with fresh=1; "
               "the old key's answer is never painted, the guide ends on the new key's "
               f"({a or r.stdout.strip()[-200:] or r.stderr.strip()[-300:]})")
            ok(b.get("log") == ["/api/cloudsetup?provider=runpod"] and b.get("code") == "refused",
               f"... a plain ckGuide(0) while busy (the box's toggle) sends no 2nd request ({b})")
            # ---- only a Vast.ai key saved: the guide asks provider=vast and paints ITS answer - never RunPod's "Start with step 1"
            #      (a member whose Vast.ai key works was told to make a RunPod account); RunPod's own steps hidden, Paste keeps Vast.ai
            CK.ENV_FILE = nokey
            getattr(CK, "_HELD", {}).clear()
            reset_fake()
            os.environ["YTA_CLOUD_FAKE_BALANCE"] = "10"
            ans = {"runpod": CS.setup_state("runpod")}
            CK.ENV_FILE = vonly
            with vast_open():                                      # (Vast.ai opened by the tester's switch; locked: V)
                ans["vast"] = CS.setup_state("vast")
            CK.ENV_FILE = ck0
            getattr(CK, "_HELD", {}).update(held0)
            outs.append(json.dumps(ans))
            ansf = os.path.join(TMP, "ckguide_answers.json")
            with open(ansf, "w", encoding="utf-8") as f:
                json.dump(ans, f)
            harness2 = os.path.join(TMP, "ckguide_vast.js")
            with open(harness2, "w", encoding="utf-8") as f:
                f.write(r"""
const fs = require("fs");
const ANS = JSON.parse(fs.readFileSync(process.argv[3], "utf8"));
const els = {};
const mk = () => ({className: "", textContent: "", hidden: false, disabled: false, title: "", value: "", setAttribute() {},
                   removeAttribute() {}, classList: {toggle() {}}, querySelector: () => mk(), focus() {}, scrollIntoView() {}});
global.$ = s => els[s] || (els[s] = mk());
function li(step, rp) { const cls = new Set();
  return {dataset: {step}, hidden: false, rp, cls, classList: {toggle: (c, on) => { if (on) cls.add(c); else cls.delete(c); }},
          setAttribute() {}, removeAttribute() {}, querySelector: () => mk()}; }
const LIS = [li("account", 1), li("credit", 1), li("key", 1), li("key", 0), li("ready", 0)];
const INTRO = {hidden: false};
global.document = {querySelectorAll: s => s.includes("[data-rp]") ? [INTRO, ...LIS.filter(x => x.rp)] :
                                           s.includes("li[data-step]") ? LIS : []};
global.t = k => k; global.clUsd = x => "$" + x; global.ckShow = () => {}; global.ckLocked = () => {};
let log = [];
global.fetch = url => { log.push(url); const p = /provider=([a-z]+)/.exec(url);
  return Promise.resolve({json: async () => ANS[p ? p[1] : "runpod"]}); };
global.CKROWS = [{provider: "runpod", set: false}, {provider: "vast", set: true}];
eval(fs.readFileSync(process.argv[2], "utf8"));
const wait = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  await ckGuide(0);
  const steps = LIS.map(x => ({step: x.dataset.step, hidden: x.hidden, now: x.cls.has("now"), done: x.cls.has("done")}));
  $("#ckProv").value = "runpod"; ckgPaste();
  const a = {log, steps, intro: INTRO.hidden, vast: $("#ckgVast").hidden, msg: $("#ckgMsg").textContent, sel: $("#ckProv").value,
             prov: __ckg().CKG.provider};
  // a key saved / removed: ask again only for the guide's provider (or when the guide changes provider)
  log = []; CKROWS = [{provider: "runpod", set: true}, {provider: "vast", set: true}];
  ckgPaint(ANS.runpod); ckgAfter("vast"); await wait(30);
  const b1 = log.slice(); log = [];
  ckgAfter("runpod"); await wait(30);
  const b2 = log.slice(); log = [];
  CKROWS = [{provider: "runpod", set: false}, {provider: "vast", set: true}];
  ckgAfter("runpod"); await wait(30);                           // the RunPod key removed: the guide moves to Vast.ai
  console.log(JSON.stringify({a, b: {vast_saved: b1, runpod_saved: b2, runpod_removed: log}}));
})().catch(e => console.log(JSON.stringify({err: String(e)})));
""")
            r2 = subprocess.run([node, harness2, src, ansf], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
            try:
                R2 = json.loads(r2.stdout.strip().splitlines()[-1])
            except (ValueError, IndexError):
                R2 = {}
            a2, b2 = R2.get("a") or {}, R2.get("b") or {}
            st2 = {x["step"] + ("4" if i == 3 else ""): x for i, x in enumerate(a2.get("steps") or [])}
            ok(ans["vast"].get("code") == "ready" and ans["runpod"].get("code") == "nokey"
               and a2.get("log") == ["/api/cloudsetup?provider=vast"] and a2.get("prov") == "vast"
               and not any(x.get("now") for x in st2.values()) and a2.get("msg") == "idx.ck.gvmsg_ready",
               "the page (node): only a Vast.ai key saved -> the guide asks provider=vast, no step is 'now', the Vast.ai all-set "
               f"message - never RunPod's step 1 / gmsg_nokey ({a2 or r2.stdout.strip()[-200:] or r2.stderr.strip()[-300:]})")
            ok(st2 and all(st2[k].get("hidden") for k in ("account", "credit", "key")) and not st2["key4"].get("hidden")
               and not st2["ready"].get("hidden") and st2["key4"].get("done") and st2["ready"].get("done") and a2.get("intro") is True
               and a2.get("vast") is False and a2.get("sel") == "vast",
               f"... RunPod's own steps + intro hidden, the Vast.ai block shown, paste + done ticked, Paste keeps Vast.ai ({st2})")
            ok(b2.get("vast_saved") == [] and b2.get("runpod_saved") == ["/api/cloudsetup?provider=runpod&fresh=1"]
               and b2.get("runpod_removed") == ["/api/cloudsetup?provider=vast&fresh=1"],
               f"... a Vast.ai key saved while the guide shows RunPod asks nothing; a RunPod save asks RunPod; the RunPod key removed "
               f"-> the guide asks Vast.ai ({b2})")
    finally:
        CP.get_provider = real_gp
        CK.ENV_FILE = ck0
        getattr(CK, "_HELD", {}).clear()
        getattr(CK, "_HELD", {}).update(held0)
        for k, v in env0.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        with open(ENV, "wb") as f:
            f.write(env_before)
        API._S.clear()
        API._Q.clear()
        API._SWEEP["at"] = 0.0
        reset_fake()


# ================================================================== V: Vast.ai's own lock (the unlock's review, 2026-11-14)
VAST_TXT = "Vast.ai is not open yet"


def test_v():
    if not section("V", "Vast.ai stays locked until its own real test (never quoted, rented or fallen back to; the keys box and the "
                        "guide offer RunPod only), and a confirmed run stays at the provider the member said yes to"):
        return
    from flask import Flask
    from app import cloudexport_api as API
    from studio import detach as DT
    src = _read("studio", "cloud.py")
    ok(re.search(r"^VAST_UNLOCKED = False\b", src, re.M) is not None and re.search(r"^VAST_UNLOCKED = True\b", src, re.M) is None
       and VAST_TXT in C.VAST_LOCKED_MSG,
       "the shipped studio/cloud.py keeps Vast.ai locked (VAST_UNLOCKED = False): it has never run against its real API")
    empty_env = os.path.join(TMP, "member_empty_v.env")
    with open(empty_env, "w", encoding="utf-8") as f:
        f.write("")
    p0 = subprocess.run([sys.executable, "-c", "from studio import cloud as C; print(C.open_providers(), C.provider_open('vast'))"],
                        cwd=ROOT, env=dict({k: v for k, v in os.environ.items() if k != "YTA_CLOUD_VAST_UNLOCK"}, YTA_NETPROXY_ENV=empty_env),
                        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
    l0 = ((p0.stdout or "").strip().splitlines() or [""])[-1]
    ok(l0 == "['runpod'] False", f"a fresh process, no YTA_CLOUD_VAST_UNLOCK anywhere (a member's PC): only RunPod is open ({l0!r})")
    with vast_open():
        on = C.provider_open("vast") and C.open_providers() == ["runpod", "vast"]
    still = []
    for v in ("0", "", "no", "off", "maybe"):
        os.environ["YTA_CLOUD_VAST_UNLOCK"] = v
        if C.provider_open("vast"):
            still.append(v)
    os.environ.pop("YTA_CLOUD_VAST_UNLOCK", None)
    ok(on and not still and not C.provider_open("vast") and C.provider_open("runpod") and not C.provider_open("nope"),
       f"a tester's YTA_CLOUD_VAST_UNLOCK=1 opens it (RunPod first, then Vast.ai); 0 / empty / no / off / maybe keep it locked {still}")

    slug = make_project("_cloudst_v")
    fresh(slug)
    reset_fake()
    real_offers, real_gp, real_relaunch = FK.FakeProvider.offers, CP.get_provider, DT.relaunch
    ck0, held0, env_before = CK.ENV_FILE, dict(getattr(CK, "_HELD", {})), open(ENV, "rb").read()
    detached = []

    def cheap_vast(self, need):                                  # the review's market: Vast.ai at 0.7x RunPod's price
        out = real_offers(self, need)
        if self.name == "vast":
            for o in out:
                o["usd_h"] = round(float(o["usd_h"]) * 0.7, 4)
        return sorted(out, key=lambda o: o["usd_h"])
    FK.FakeProvider.offers = cheap_vast
    DT.relaunch = lambda *a, **k: detached.append([str(x) for x in a])
    app = Flask("cloud_selftest_v", root_path=TMP)
    app.register_blueprint(API.bp)
    API._SWEEP["at"] = time.time()
    API._Q.clear()
    API._S.clear()
    c = app.test_client()
    H = {"X-Studio": "1"}
    vonly = os.path.join(TMP, "v_vast_only.env")
    with open(vonly, "w", encoding="utf-8") as f:
        f.write(f"# only a Vast.ai key\nVAST_API_KEY={SENTINEL_V}\n")
    rows = {}
    try:
        # ---- the quote, the page's card and the CLI's pick: RunPod's - Vast.ai is never asked (both keys saved, Vast.ai cheaper)
        q = C.quote(slug)
        provs = sorted({o["provider"] for o in q["offers"]})
        g = c.get(f"/api/cloud?slug={slug}").get_json(silent=True) or {}
        gq = g.get("quote") or {}
        rc, out = _main_out([slug, "quote"])
        line = next((ln for ln in out.splitlines() if "run --yes --offer" in ln), "")
        ok(provs == ["runpod"] and str(q.get("pick")).startswith("runpod:") and str(gq.get("pick")).startswith("runpod:")
           and gq.get("offers") and all(o["provider"] == "runpod" for o in gq["offers"]) and rc == 0 and "--offer runpod:" in line
           and "Vast.ai" not in out,
           f"Vast.ai at 0.7x RunPod's price, both keys saved: the quote, the page's card (its Render button) and the CLI's pick are "
           f"RunPod's - Vast.ai is never asked ({q.get('pick')}, card {gq.get('pick')}, {provs})")
        # 2026-11-15 (the review of 0479df6): the chat's offer is made from make-video's step 5 + this output (the editor-export
        # guide loads only after the member's yes), so `quote` itself says WITH the price what starts WITHOUT a new ask - up to
        # +10 %, or another free card at the SAME provider (named) at most 10 % dearer, never above the offer's "never more than" -
        # above its "start it ONLY after the member said yes" line, as the page's confirm box does (idx.cl.ask_slack)
        qo = out.splitlines()
        na = next((i for i, ln in enumerate(qo) if "WITHOUT a new ask" in ln), -1)
        go = next((i for i, ln in enumerate(qo) if "start it ONLY after the member said yes" in ln), -1)
        nl = qo[na] if na >= 0 else ""
        ok(rc == 0 and 0 <= na < go and all(w in nl for w in ("before the member's yes", "up to 10 % higher when the box starts",
                                                             "another free RunPod card at most 10 % dearer", "never above the offer's "
                                                             "\"never more than\"")) and "run --yes" not in nl and "Vast" not in nl,
           f"`quote` says WITH the price, before the member's yes, what starts without a new ask (up to +10 %, another free RunPod "
           f"card at most 10 % dearer, never above its \"never more than\") - above its 'start it ONLY after ...' line ({nl[:140]!r})")
        # ---- --provider vast / a vast: offer: refused before anything is quoted, rented, detached or written
        qb, st0 = open(C.quote_path(slug), "rb").read(), C.state(slug).get("state")
        res = []
        for argv in ([slug, "quote", "--provider", "vast"], ["setup", "--provider", "vast"],
                     [slug, "run", "--yes", "--offer", "vast:NVIDIA RTX A5000"], [slug, "run", "--yes", "--provider", "vast"],
                     [slug, "run", "--yes", "--offer", "vast:NVIDIA RTX A5000", "--detach"], [slug, "resume", "--yes", "--provider", "vast"]):
            rc, out = _main_out(argv)
            res.append((rc, VAST_TXT in out, "[x]" in out or "[ ]" in out))
        try:
            C.quote(slug, "vast")
            qv = "a price"
        except C.Refused as e:
            qv = str(e)
        try:
            C.Run(slug, "vast:NVIDIA RTX A5000", guard=False).offers_to_try()
            rv = "offers"
        except C.Refused as e:
            rv = str(e)
        ok(all(x == (1, True, False) for x in res) and VAST_TXT in qv and VAST_TXT in rv and open(C.quote_path(slug), "rb").read() == qb
           and not FK.registry().get("boxes") and not detached and C.state(slug).get("state") == st0,
           f"quote / setup / run / resume with --provider vast or a vast: offer (the CLI, quote(), the run's own offers): refused "
           f"'{VAST_TXT}' - nothing quoted, rented, detached or written {res}")
        # ---- a Vast.ai key alone is no key (a member's PC: the real checks, no fake): the card's add-a-key line
        fake0 = os.environ.pop("YTA_CLOUD_FAKE", None)
        CK.ENV_FILE = vonly
        getattr(CK, "_HELD", {}).clear()
        try:
            why0 = C.readiness(slug)[1]
            with vast_open():
                why1 = C.readiness(slug)[1]
        finally:
            if fake0 is not None:
                os.environ["YTA_CLOUD_FAKE"] = fake0
            CK.ENV_FILE = ck0
            getattr(CK, "_HELD", {}).clear()
            getattr(CK, "_HELD", {}).update(held0)
        ok(C.NO_KEY_WHY in why0 and C.NO_KEY_WHY not in why1 and "RunPod key" in C.NO_KEY_WHY,
           "only a Vast.ai key saved: no key for a run (--check and the card: add your RunPod key) - it counts once Vast.ai is open")
        # ---- the keys box (GET / POST /api/cloudkeys) and the card's keys (GET /api/cloud)
        gk = c.get("/api/cloudkeys").get_json(silent=True) or {}
        rows["locked"] = gk.get("keys") or []
        by = {k["provider"]: k for k in rows["locked"]}
        ok(gk.get("locked") is False and (by.get("runpod") or {}).get("open") is True and (by.get("vast") or {}).get("open") is False
           and by["vast"].get("set") and by["vast"].get("mask") == CK.mask(SENTINEL_V) and SENTINEL_V not in json.dumps(gk),
           "GET /api/cloudkeys: RunPod's row open; a SAVED Vast.ai key keeps its row (masked) with open:false - for its note + Remove")
        CK.ENV_FILE = vonly
        try:
            rows["vast_only"] = c.get("/api/cloudkeys").get_json(silent=True).get("keys") or []
            with vast_open():
                rows["vast_only_open"] = c.get("/api/cloudkeys").get_json(silent=True).get("keys") or []
        finally:
            CK.ENV_FILE = ck0
        rponly = os.path.join(TMP, "v_runpod_only.env")
        with open(rponly, "w", encoding="utf-8") as f:
            f.write(f"RUNPOD_API_KEY={SENTINEL}\n")
        CK.ENV_FILE = rponly
        try:
            nov = [k["provider"] for k in c.get("/api/cloudkeys").get_json(silent=True).get("keys") or []]
        finally:
            CK.ENV_FILE = ck0
        with vast_open():
            rows["open"] = c.get("/api/cloudkeys").get_json(silent=True).get("keys") or []
        ok(nov == ["runpod"] and [k["provider"] for k in rows["open"]] == ["runpod", "vast"] and all(k["open"] for k in rows["open"]),
           f"... no Vast.ai key saved: no Vast.ai row at all (nothing invites one) {nov}; the tester's switch: both rows open")
        API._Q.clear()
        ga = c.get(f"/api/cloud?slug={slug}").get_json(silent=True) or {}
        ok([k["provider"] for k in ga.get("keys") or []] == ["runpod"],
           "GET /api/cloud: the card's keys are the open providers' only (a Vast.ai key alone shows the card's add-a-key line)")
        newv = "vastCLOSEDkey0123456789abcdefABCDEF0123"
        pv = c.post("/api/cloudkeys", json={"provider": "vast", "key": newv}, headers=H)
        pj = pv.get_json(silent=True) or {}
        ok(pv.status_code == 400 and pj.get("error") == "closed" and open(ENV, "rb").read() == env_before
           and newv not in pv.get_data(as_text=True),
           f"POST /api/cloudkeys with a Vast.ai key: refused (400 closed) - nothing saved, .env untouched ({pv.status_code} {pj.get('error')})")
        rm = c.post("/api/cloudkeys", json={"remove": "vast"}, headers=H)
        ok(rm.status_code == 200 and not CK.get("vast") and CK.get("runpod") == SENTINEL,
           "... removing a saved Vast.ai key always works (never lock the way out)")
        with open(ENV, "wb") as f:
            f.write(env_before)
        # ---- the setup guide: ?provider=vast answers RunPod's guide (never a Vast.ai key check or its all-set)
        API._S.clear()
        gs = c.get("/api/cloudsetup?provider=vast&fresh=1", headers=H).get_json(silent=True) or {}
        ok(gs.get("provider") == "runpod" and gs.get("label") == "RunPod" and "vast" not in json.dumps(gs).lower(),
           f"GET /api/cloudsetup?provider=vast while Vast.ai is locked: RunPod's guide ({gs.get('provider')} {gs.get('code')})")
        # ---- the sweep still asks Vast.ai while it is locked (a tester's box there is always deletable)
        asked = []
        CP.get_provider = lambda name, *a, **k: (asked.append(name), real_gp(name, *a, **k))[1]
        try:
            C.sweep(quiet=True)
        finally:
            CP.get_provider = real_gp
        ok("vast" in asked and "runpod" in asked, f"the sweep asks every provider with a key - Vast.ai too while it is locked {asked}")

        # ---- a confirmed run stays at its provider (Vast.ai opened by the tester's switch, and cheaper): the review's fallback
        #      [runpod A5000, vast A5000, runpod A4500, vast A4500] moved a confirmed RunPod run onto a Vast.ai box
        with vast_open():
            fresh(slug)
            reset_fake()
            q = C.quote(slug)
            rp = next((o for o in q["offers"] if o["provider"] == "runpod"), None) or {}
            offer_view = API._offer_view(rp) if rp else {}
            qq = C._j(C.quote_path(slug), {}) or {}
            if rp:
                qq["confirmed"] = {"id": rp["id"], "usd_h": rp["usd_h"], "worst_usd": rp["worst_usd"]}   # as the page writes it
                C._put(C.quote_path(slug), qq)
            try:
                o1 = [o["id"] for o in C.Run(slug, rp.get("id")).offers_to_try()]
                o2 = [o["id"] for o in C.Run(slug, rp.get("id"), "runpod").offers_to_try()]
            except C.Refused as e:
                o1 = o2 = [f"refused: {e}"]
            try:
                C.Run(slug, rp.get("id"), "vast").offers_to_try()
                o3 = "offers"
            except C.Refused as e:
                o3 = str(e)
            ok(rp and any(o["provider"] == "vast" for o in q["offers"]) and o1 and o1[0] == rp["id"] and len(o1) >= 2
               and all(x.startswith("runpod:") for x in o1) and o2 == o1 and "is at RunPod, not at Vast.ai" in o3,
               f"Vast.ai open and cheaper, the member confirmed a RunPod offer: every offer the run may rent is RunPod's (the next RunPod "
               f"card too), also with --provider runpod; --provider vast refuses ({o1}; {o3[:70]})")
            fresh(slug)
            reset_fake({"create": ["500_noinst"]})
            q = C.quote(slug)
            rp = next((o for o in q["offers"] if o["provider"] == "runpod"), None) or {}
            qq = C._j(C.quote_path(slug), {}) or {}
            if rp:
                qq["confirmed"] = {"id": rp["id"], "usd_h": rp["usd_h"], "worst_usd": rp["worst_usd"]}
                C._put(C.quote_path(slug), qq)
            o0 = len(OUT.getvalue())
            r = do_run(slug, quote=False, offer_id=rp.get("id")) if rp else None
            out = OUT.getvalue()[o0:]
            rent = re.findall(r"\[cloud\] renting (.+?) at (RunPod|Vast\.ai) \(", out)
            boxes = list(FK.registry()["boxes"].values())
            ok(r is True and len(rent) == 2 and all(p_ == "RunPod" for _g, p_ in rent) and "no free" in out and len(boxes) == 1
               and st(slug).get("provider") == "runpod" and "Vast.ai" not in out,
               f"... RunPod's 'no instances' on the confirmed card: the next RunPod card is rented - never a Vast.ai box "
               f"({rent}, {st(slug).get('provider')})")

        # ---- the page (node): the provider picker, the guide's provider, the locked row, the confirm box and its POST
        page = _read("app", "static", "index.html")
        node = shutil.which("node")
        cuts = [(page.find("let CKROWS=[]"), page.find("function openCloudKeys(")), (page.find("let CKG={}"), page.find("function ckgInit(")),
                (page.find("function clUsd("), page.find("function clLine(")), (page.find("async function clGo("), page.find("async function clStop("))]
        if ok(bool(node) and all(0 <= a_ < b_ for a_, b_ in cuts) and offer_view,
              "node + the page's keys box, guide, offer and confirm scripts found (they run in node)"):
            srcf, dataf, harness = (os.path.join(TMP, n) for n in ("v_page.js", "v_rows.json", "v_run.js"))
            with open(srcf, "w", encoding="utf-8") as f:
                f.write("\n".join(page[a_:b_] for a_, b_ in cuts) + "\n;globalThis.__v={ckgProv, ckOpenP};\n")
            with open(dataf, "w", encoding="utf-8") as f:
                json.dump({"rows": rows, "offer": offer_view}, f)
            with open(harness, "w", encoding="utf-8") as f:
                f.write(r"""
const fs = require("fs");
const D = JSON.parse(fs.readFileSync(process.argv[3], "utf8"));
const els = {};
const opt = v => ({value: v, hidden: false, disabled: false});
const SEL = {options: [opt("runpod"), opt("vast")], value: "vast"};
const mk = () => ({className: "", textContent: "", innerHTML: "", hidden: false, disabled: false, value: "", setAttribute() {},
                   removeAttribute() {}, classList: {toggle() {}}, querySelector: () => mk(), focus() {}, scrollIntoView() {}});
global.$ = s => s === "#ckProv" ? SEL : (els[s] || (els[s] = mk()));
global.document = {querySelectorAll: () => []};
global.t = (k, p) => k + (p ? JSON.stringify(p) : ""); global.th = global.t; global.esc = s => String(s);
global.I18N = {money: x => "$" + Number(x).toFixed(2), num: x => String(x)};
global.CL = {}; global.CL_BUSY = ["building"]; global.clPaint = () => {}; global.clFetch = () => {}; global.say = () => {};
const asked = [], posted = [];
global.ask = async txt => { asked.push(txt); return true; };
global.fetch = async (url, o) => { posted.push({url, body: o && o.body}); return {json: async () => ({state: {state: "done"}})}; };
eval(fs.readFileSync(process.argv[2], "utf8"));
const look = () => ({sel: SEL.value, opts: SEL.options.map(o => [o.value, o.hidden, o.disabled]), prov: __v.ckgProv(),
                     rows: els["#ckRows"].innerHTML, on: els["#ckOn"].textContent});
(async () => {
  const out = {};
  for (const k of ["locked", "vast_only", "open", "vast_only_open"]) { SEL.value = "vast"; ckShow(D.rows[k]); out[k] = look(); }
  CL.s1 = {quote: {offers: [D.offer]}};
  await clGo("s1", D.offer.id);
  out.asked = asked; out.posted = posted;
  console.log(JSON.stringify(out));
})().catch(e => console.log(JSON.stringify({err: String(e && e.stack || e)})));
""")
            pr = subprocess.run([node, harness, srcf, dataf], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
            try:
                R = json.loads(pr.stdout.strip().splitlines()[-1])
            except (ValueError, IndexError):
                R = {"err": (pr.stdout + pr.stderr)[-300:]}
            lk, vo, op, vop = (R.get(k) or {} for k in ("locked", "vast_only", "open", "vast_only_open"))
            ok(lk.get("opts") == [["runpod", False, False], ["vast", True, True]] and lk.get("sel") == "runpod"
               and vo.get("opts") == [["runpod", False, False], ["vast", True, True]] and vo.get("sel") == "runpod"
               and op.get("opts") == [["runpod", False, False], ["vast", False, False]] and op.get("sel") == "vast",
               f"the page (node): Vast.ai locked -> the provider picker offers RunPod only (Vast.ai hidden + disabled, the picker on RunPod); "
               f"the tester's switch -> both ({lk.get('opts')} / {op.get('opts')} {R.get('err', '')[:200]})")
            ok(lk.get("prov") == "runpod" and vo.get("prov") == "runpod" and vop.get("prov") == "vast",
               f"... the guide follows an OPEN provider's key: only a Vast.ai key saved while it is locked -> RunPod's steps (Vast.ai's "
               f"view once open) ({lk.get('prov')} {vo.get('prov')} {vop.get('prov')})")
            vrow = (vo.get("rows") or "").split('<div class="gkrow')
            ok("idx.ck.vast_closed" in (vo.get("rows") or "") and "idx.ck.vast_closed" not in (op.get("rows") or "")
               and any("Vast.ai" in x and "ckRemove" in x and 'class="gkrow ok"' not in '<div class="gkrow' + x for x in vrow[1:])
               and lk.get("on") == 'idx.ck.on{"n":1}' and not vo.get("on"),
               f"... a saved Vast.ai key's row: its mask, 'not open yet' and its Remove - never counted as a saved key ({lk.get('on')!r} "
               f"{vo.get('on')!r})")
            ask_t = ((R.get("asked") or [""])[0])
            body = json.loads(((R.get("posted") or [{}])[0]).get("body") or "{}")
            sl = ask_t.split("\nidx.cl.ask_slack", 1)
            ok(len(sl) == 2 and '"provider":"⁨RunPod⁩"' in sl[1] and '"cap":"$' in sl[1] and "idx.cl.ask_vast" not in ask_t
               and body.get("usd_h") == offer_view.get("usd_h") and body.get("worst_usd") == offer_view.get("worst_usd")
               and body.get("offer") == offer_view.get("id"),
               f"... the confirm box says what starts without a new ask (up to +10 %, another free card at the SAME provider, never above "
               f"its cap) and the POST sends the 'never more than' it showed ({body})")
        # ---- the words: the keys box and the card name RunPod only; the 2 new texts in all 7 languages
        langs = {c_: json.loads(_read("app", "static", "i18n", c_ + ".json") or "{}") for c_ in ("en", "de", "es", "pt-BR", "fr", "nl", "ar")}
        named = [f"{c_}:{k}" for c_, d in langs.items() for k in ("idx.ck.title", "idx.ck.intro", "idx.cl.intro", "idx.cl.no_key")
                 if "Vast" in d.get(k, "") or "RunPod" not in d.get(k, "")]
        new = [f"{c_}:{k}" for c_, d in langs.items() for k in ("idx.cl.ask_slack", "idx.ck.vast_closed")
               if not d.get(k) or (k == "idx.cl.ask_slack" and (sorted(re.findall(r"\{(\w+)\}", d[k])) != ["cap", "provider"] or "10" not in d[k]))
               or (k == "idx.ck.vast_closed" and not ("Vast.ai" in d[k] and "RunPod" in d[k]))]
        en = langs["en"]
        ok(not named and not new and "up to 10 % higher" in en.get("idx.cl.ask_slack", "")
           and "at most 10 % dearer" in en.get("idx.cl.ask_slack", ""),
           f"the keys box + card words name RunPod only while Vast.ai is locked; the confirm box's +10 % line and the 'not open yet' "
           f"note in all 7 languages, with their {{provider}} / {{cap}} {named} {new}")
        ee = _read(".claude", "skills", "editor-export", "SKILL.md")
        sec = ee[ee.find("## Cloud render"):] if "## Cloud render" in ee else ""
        ok(all(w in sec for w in ("Vast.ai is not open yet", "`VAST_UNLOCKED`", "YTA_CLOUD_VAST_UNLOCK=1", "never ask for a Vast.ai key",
                                  "SAME provider")) and "VAST_API_KEY=" not in sec and "Vast.ai second" not in sec,
           "the editor-export skill: Vast.ai not open (its switch, the tester's switch, never ask for its key), a run stays at its provider")
    finally:
        FK.FakeProvider.offers, CP.get_provider, DT.relaunch = real_offers, real_gp, real_relaunch
        os.environ.pop("YTA_CLOUD_VAST_UNLOCK", None)
        CK.ENV_FILE = ck0
        getattr(CK, "_HELD", {}).clear()
        getattr(CK, "_HELD", {}).update(held0)
        with open(ENV, "wb") as f:
            f.write(env_before)
        API._Q.clear()
        API._S.clear()
        API._SWEEP["at"] = 0.0
        reset_fake()
        fresh(slug)


# ================================================================== R: the first real RunPod test (2026-11-14)
NOI = {"error": "create pod: There are no instances currently available", "status": 500}   # RunPod's own answer, word for word
RO_RIGHTS = re.compile(r"GraphQL(?:\s*API)?(?:</b>)?\s*=\s*Read\s*Only", re.I)                # the old (wrong) advice
RW_RIGHTS = re.compile(r"GraphQL API(?:</b>)? = Read/Write")


def taken_run(slug, faults):
    """quote + run under these fake faults -> (ok, what it printed, its "renting" lines, the offers rent() got, the fake's boxes, the
    state's error) - the offers come from a spy on Run.rent (test_r puts it in). FOUR_IN: four RunPod offers within the ceiling
    (a run never falls back to another provider)"""
    fresh(slug)
    reset_fake(dict({"prices": FOUR_IN}, **faults))
    del R_SEEN[:]
    o0 = len(OUT.getvalue())
    r = do_run(slug)
    out = OUT.getvalue()[o0:]
    return (r, out, re.findall(r"\[cloud\] renting (.+?) at (RunPod|Vast\.ai) \(", out), (R_SEEN[0] if R_SEEN else []),
            list(FK.registry()["boxes"].values()), str(st(slug).get("error") or ""))


R_SEEN = []

def test_r():
    if not section("R", "the first real RunPod test (2026-11-14): no allowedCudaVersions, 'no instances' = no free card (the next "
                        "offer at once), GraphQL API = Read/Write"):
        return
    os.environ["NO_PROXY"] = "127.0.0.1,localhost"
    srv = ThreadingHTTPServer(("127.0.0.1", 0), _Api)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    from studio.cloudprov import runpod as RPD
    from studio import cloudsetup as CS
    rp = RPD.RunPod(SENTINEL, base=base + "/v2", gql=base + "/graphql")
    spec = dict(RP_SPEC)

    def err(fn):
        try:
            fn()
        except CP.CloudError as e:
            return e
        return None
    try:
        _Api.log.clear()
        _Api.plan.clear()
        offs = rp.offers({"disk_gb": 50})
        gq = json.loads(_Api.log[-1]["body"]).get("query", "") if _Api.log else ""
        ok(re.search(r"lowestPrice\(input:\s*\{[^}]*gpuCount:\s*1[^}]*secureCloud:\s*true[^}]*minVcpuCount:\s*8\b[^}]*"
                     r"minMemoryInGb:\s*24\b", gq) and [o["gpu"] for o in offs] == ["RTX A5000", "RTX 4090"],
           "the price list asks for the box's own minimum (lowestPrice: minVcpuCount 8, minMemoryInGb 24 - what create asks for)")
        _Api.log.clear()
        bid = rp.create(offs[0], spec)
        body = json.loads(_Api.log[-1]["body"]) if _Api.log else {}
        gpu = body.get("gpu") if isinstance(body.get("gpu"), dict) else {}
        ok(bid == "pod123" and body and "allowedCudaVersions" not in body and "cuda" not in json.dumps(body).lower()
           and gpu.get("id") == "NVIDIA RTX A5000" and body.get("cloud") == "SECURE"
           and gpu.get("minVcpuCountPerGpu") == 8 and gpu.get("minRamPerGpu") == 24,
           "RunPod create: never allowedCudaVersions / minCudaVersion - also not under REST v2's gpu (with it RunPod answered 'no "
           f"instances' for every card, 2026-11-14 - the box's NVENC test at boot guards the driver) ({sorted(body)} {sorted(gpu)})")
        # RunPod's 500 "There are no instances currently available" = no machine fits right now: NoCapacity, one POST, never retried
        for code, data in ((500, NOI), (500, {"error": NOI["error"].upper()}), (500, {"message": "There are no instances available"}),
                           (503, NOI)):
            _Api.plan[:] = [(code, data, {})]
            n0 = len(_Api.log)
            e = err(lambda: C._create(rp, offs[0], spec))
            ok(isinstance(e, CP.NoCapacity) and getattr(e, "taken", False) and str(e) == "no free RTX A5000 at RunPod right now"
               and len(_Api.log) - n0 == 1,
               f"create HTTP {code} {json.dumps(data)[:70]} -> NoCapacity 'no free RTX A5000 at RunPod right now', one POST "
               f"({type(e).__name__}: {e})")
        # ... and ONLY that: any other 5xx of the create (it may have made a pod) and that text on any other call stay ProviderDown
        _Api.plan[:] = [(500, NOI, {})]
        noi = err(lambda: rp.create(offs[0], spec))
        other = []
        for code, data in ((500, {"error": f"internal error {SENTINEL}"}), (500, {"error": "pod not available"}),
                           (500, {"error": "create pod: the instance is not available yet"}), (503, {"error": "Service Unavailable"}),
                           (502, None)):
            _Api.plan[:] = [(code, data, {})]
            e = err(lambda: rp.create(offs[0], spec))
            if not isinstance(e, CP.ProviderDown) or SENTINEL in str(e):
                other.append(f"create {code} {data}: {type(e).__name__}")
        for what, fn in (("offers", lambda: rp.offers({"disk_gb": 50})), ("get", lambda: rp.get("pod123")), ("find", rp.find),
                         ("destroy", lambda: rp.destroy("pod123")), ("check", rp.check), ("balance", rp.balance)):
            # (the price list: a 5xx to its query with the card's size is asked again as before - 2026-11-30 - so both answer it)
            _Api.plan[:] = [(500, NOI, {})] * (2 if what == "offers" else 1)
            e = err(fn)
            if not isinstance(e, CP.ProviderDown):
                other.append(f"{what}: {type(e).__name__}")
        _Api.plan[:] = [(500, NOI, {})]                                  # the quote's price list: retried, then it answers
        try:
            again = [o["gpu"] for o in CP.retry(lambda: rp.offers({"disk_gb": 50}), tries=3)]
        except CP.CloudError as e:
            again = [type(e).__name__]
        ok(isinstance(noi, CP.NoCapacity) and not other and again == ["RTX A5000", "RTX 4090"],
           "only the create call reads 'no instances': its other 5xx (a pod may exist: the run looks for it) and that text on the "
           f"price list / get / find / destroy / check / balance stay ProviderDown; the quote retries its price list ({other} {again})")
        # a key with GraphQL API = Read Only: RunPod's 403 (an empty body) on create -> BadKey that says which rights it needs
        _Api.plan[:] = [(403, None, {})]
        e = err(lambda: rp.create(offs[0], spec))
        ok(isinstance(e, CP.BadKey) and RW_RIGHTS.search(str(e)) and "Pods Read/Write" in str(e) and SENTINEL not in str(e),
           f"create 403 -> BadKey naming the rights pod creation needs: GraphQL API = Read/Write + REST API Pods ({e})")
    finally:
        srv.shutdown()

    # ---- a run: RunPod's "no instances" (the fake answers it through runpod.no_free) -> the next offer AT ONCE, never the
    #      find / list wait of a create that may have made a box; every offer taken -> a plain "quote again"
    slug = make_project("_cloudst_r")
    adopt, real_adopt, fw0 = [], C.Run._adopt_or_destroy, C.FIND_WAIT_S

    def spy_adopt(self, label):
        adopt.append(label)
        return real_adopt(self, label)
    real_rent = C.Run.rent

    def spy_rent(self, offers):
        R_SEEN.append([o["id"] for o in offers])
        return real_rent(self, offers)
    C.Run._adopt_or_destroy, C.FIND_WAIT_S = spy_adopt, 20.0
    try:
        fresh(slug)
        reset_fake({"create": ["500_noinst"]})
        o0 = len(OUT.getvalue())
        r = do_run(slug)
        out = OUT.getvalue()[o0:]
        rent = re.findall(r"\[cloud\] renting (.+?) at (RunPod|Vast\.ai) \(", out)
        boxes = list(FK.registry()["boxes"].values())
        ok(r is True and len(rent) == 2 and rent[0][1] == "RunPod" and f"no free {rent[0][0]} at RunPod right now" in out
           and len(boxes) == 1 and boxes[0]["gpu"] == rent[1][0] and not adopt and "looking for a box" not in out
           and "server error" not in out,
           f"the first offer answers 'no instances': straight to the next one, no find / list wait, one box ({rent} {adopt})")
        fresh(slug)
        reset_fake({"create": ["500_noinst"] * 8})
        adopt.clear()
        o0 = len(OUT.getvalue())
        r = do_run(slug)
        out = OUT.getvalue()[o0:]
        s = st(slug)
        er = str(s.get("error") or "")
        ok(r is False and not FK.registry()["boxes"] and not adopt and s.get("state") == "error" and "taken right now" in er
           and "nothing was rented" in er and "Quote again" in er and "server error" not in er and "HTTP" not in er
           and locks_free(slug),
           f"every offer 'no instances': stops at once with the plain line, nothing rented, no find ({er})")
        # ---- a "no instances" create made nothing and bills nothing: never one of the MAX_BOXES tries (they cap the BILLED failed
        #      boxes the quote's worst case counts). Every offer within the confirmed price + 10 % is asked (up to MAX_CREATES create
        #      calls) before "every graphics card ... is taken" (review 2026-11-14: 4 offers within the ceiling, 3 asked, the free 4th
        #      never - and the member was told every card was taken)
        C.Run.rent = spy_rent
        r, out, rent, offs, boxes, er = taken_run(slug, {"create": ["500_noinst"] * 3})
        ok(r is True and len(offs) >= 4 and len(rent) == 4 and len(boxes) == 1 and "taken right now" not in out + er,
           f"3 offers 'no instances', the 4th within the ceiling free: asked and rented - a taken create never uses up one of the "
           f"{C.MAX_BOXES} box tries ({len(rent)} creates of {len(offs)} offers {er})")
        r, out, rent, offs, boxes, er = taken_run(slug, {"create": ["500_noinst"] * 8})
        ok(r is False and len(offs) >= 4 and len(rent) == len(offs) and not boxes and "every graphics card" in er
           and out.count("trying the next offer") == len(offs) - 1,
           f"every offer 'no instances': EVERY offer within the ceiling asked ({len(rent)} of {len(offs)}) before 'every graphics card "
           f"... is taken'; the last one never says 'trying the next offer' ({out.count('trying the next offer')} times)")
        mc0 = getattr(C, "MAX_CREATES", None)
        C.MAX_CREATES = 2
        try:
            r, out, rent, offs, boxes, er = taken_run(slug, {"create": ["500_noinst"] * 8})
        finally:
            if mc0 is None:
                del C.MAX_CREATES
            else:
                C.MAX_CREATES = mc0
        ok(r is False and len(rent) == 2 and not boxes and "every graphics card" not in er and f"2 of the {len(offs)}" in er
           and "nothing was rented" in er and "Quote again" in er and out.count("trying the next offer") == 1,
           f"... a run's create calls are capped (MAX_CREATES, taken ones included): stopped there, it says how many of the offers "
           f"were asked - never 'every' ({er})")
        r, out, rent, offs, boxes, er = taken_run(slug, {"create": ["500_noinst"] * 2, "boot": ["nonvenc"]})
        ok(r is True and len(rent) == 4 and len(boxes) == 2 and all(b["state"] == "gone" for b in boxes),
           f"2 taken + a box that cannot encode (deleted, the next offer) -> the 4th offer is still asked and rents ({len(rent)} creates, "
           f"{len(boxes)} boxes {er})")
        mb0 = C.MAX_BOXES
        C.MAX_BOXES = 2
        try:
            r, out, rent, offs, boxes, er = taken_run(slug, {"create": ["500_noinst"], "boot": ["nonvenc"] * 4})
        finally:
            C.MAX_BOXES = mb0
        ok(r is False and len(rent) == 3 and len(boxes) == 2 and all(b["state"] == "gone" for b in boxes) and locks_free(slug),
           f"... the money rule stays: at most MAX_BOXES BILLED boxes a run (here 2: a taken create + 2 failed boxes, the 4th offer "
           f"never asked), every one deleted ({len(rent)} creates, {len(boxes)} boxes)")
        C.Run.rent = real_rent
        # the quote shows RunPod's stock (High / Medium / Low), never Vast.ai's "offer"
        q = json.loads(json.dumps(C.quote(slug)))
        q["offers"][0]["stock"] = "Low"
        for o in q["offers"][1:]:
            o["stock"] = "offer"
        ql = C.quote_lines(q)
        ok(len(q["offers"]) >= 2 and "(stock: low)" in ql[0] and not any("stock" in x for x in ql[1:]),
           f"the quote's lines show RunPod's stock ('stock: low'), nothing for Vast.ai ({ql[0][:110]})")
    finally:
        C.Run._adopt_or_destroy, C.FIND_WAIT_S, C.Run.rent = real_adopt, fw0, real_rent
        reset_fake()

    # ---- the key's rights: GraphQL API = Read/Write (+ REST API Pods Read/Write) wherever a member or Claude reads them - a key
    #      with GraphQL = Read Only got 403 on every pod create (2026-11-14)
    ck0, held0 = CK.ENV_FILE, dict(getattr(CK, "_HELD", {}))
    nokey = os.path.join(TMP, "r_nokey.env")
    with open(nokey, "w", encoding="utf-8") as f:
        f.write("# no cloud key\n")
    try:
        CK.ENV_FILE = nokey
        getattr(CK, "_HELD", {}).clear()
        cli_lines = "\n".join(CS.lines(CS.setup_state("runpod")))
    finally:
        CK.ENV_FILE = ck0
        getattr(CK, "_HELD", {}).clear()
        getattr(CK, "_HELD", {}).update(held0)
    langs = {c_: json.loads(_read("app", "static", "i18n", c_ + ".json") or "{}") for c_ in ("en", "de", "es", "pt-BR", "fr", "nl", "ar")}
    html = _read("app", "static", "index.html")
    m = re.search(r'data-i18n-html="idx\.ck\.g3">(.*?)</span>', html, re.S)
    places = {f"{c_}:{k}": d.get(k, "") for c_, d in langs.items() for k in ("idx.ck.g3", "idx.ck.gmsg_nographql")}
    places.update({"index.html step 3": m.group(1) if m else "", "CLI setup (no key)": cli_lines, "cloudsetup.RIGHTS": CS.RIGHTS["runpod"],
                   ".env.example": _read(".env.example"), "studio/cloudkeys.py": CK.__doc__ or "", "studio/cloudprov/runpod.py": RPD.__doc__ or ""})
    skill = _read(".claude", "skills", "editor-export", "SKILL.md")
    wrong = [k for k, v in places.items() if RO_RIGHTS.search(v) or not RW_RIGHTS.search(v)]
    wrong += [] if not RO_RIGHTS.search(skill) and len(RW_RIGHTS.findall(skill)) >= 2 else ["editor-export skill"]
    ok(not wrong, f"GraphQL API = Read/Write (never Read Only) in all 7 languages' step 3 + key message, the page, the CLI setup, the "
                  f"editor-export skill, .env.example, cloudkeys, runpod ({wrong})")
    why = [k for k, v in (("en:idx.ck.g3", langs["en"].get("idx.ck.g3", "")), ("CLI", CS.RIGHTS["runpod"]))
           if not ("Pods with Read/Write" in v or "Pods Read/Write" in v) or not re.search(r"RunPod checks .{0,40}pod", v)
           or "Auto-pay" not in v]
    ok(not why and all(d.get("idx.ck.g3", "").count("GraphQL") >= 2 and "Auto-pay" in d.get("idx.ck.g3", "") for d in langs.values()),
       f"... with one honest line why (RunPod checks pod creation against the GraphQL right; the balance, Auto-pay off, stays the "
       f"hard limit) in every language and the CLI {why}")
    # ---- ... and what that right lets the key do: RunPod's GraphQL Read/Write is its whole legacy API (every pod of the member,
    #      volumes, endpoints, templates, account settings) - "(nothing else)" alone read as a pods-only key (review 2026-11-14)
    en_like = {"en:idx.ck.g3": langs["en"].get("idx.ck.g3", ""), "index.html step 3": m.group(1) if m else "",
               "cloudsetup.RIGHTS": CS.RIGHTS["runpod"], ".env.example": _read(".env.example"), "editor-export skill": skill}
    scope = [k for k, v in en_like.items() if not re.search(r"whole\s+(?:#\s+)?RunPod\s+(?:#\s+)?account", v)
             or not re.search(r"delete\s+(?:#\s+)?it", v) or not re.search(r"secret", v)]
    scope += [c_ for c_, d in langs.items() if d.get("idx.ck.g3", "").count("API Keys") < 3]
    ok(not scope, f"... and what it lets the key do (your whole RunPod account, not only the studio's pods): keep it secret, delete it "
                  f"on the API Keys tab when you stop - step 3 in all 7 languages, the page, the CLI, .env.example, the skill {scope}")
    # ---- the setup guide (studio/cloudsetup.py) checks a RunPod key with reads only (its pods, the balance): a key with GraphQL =
    #      Read Only passes both and still gets 403 on every pod create. The guide never says ALL SET without saying the first run
    #      checks that right, and a run whose RunPod create answered 403 marks THAT key (a fingerprint, never the key): key [ ]
    #      nographql until another key is saved or a create with it works (review 2026-11-14: ALL SET for the key that can never rent)
    env_b0 = os.environ.pop("YTA_CLOUD_FAKE_BALANCE", None)
    other = os.path.join(TMP, "r_other.env")
    with open(other, "w", encoding="utf-8") as f:
        f.write("# another RunPod key\nRUNPOD_API_KEY=rpa_OTHERkey0123456789abcdefXYZ000111\n")
    try:
        reset_fake()
        s0 = CS.setup_state("runpod")
        l0 = CS.lines(s0)
        all_set = next((x for x in l0 if x.startswith("ALL SET")), "")
        kn0 = {x["id"]: x for x in s0.get("steps") or []}.get("key", {}).get("note", "")
        ok(s0.get("code") == "ready" and all_set and RW_RIGHTS.search(all_set) and "403" in all_set and "first run" in all_set
           and "make a pod" in kn0,
           f"the guide's ALL SET (a RunPod key that passed the read-only checks) says RunPod checks its right to make a pod (GraphQL "
           f"API = Read/Write) only at the first run - a 403 there = a new key ({all_set[:150]})")
        rdy = [c_ for c_, d in langs.items() if not RW_RIGHTS.search(d.get("idx.ck.gmsg_ready", "")) or "403" not in d.get("idx.ck.gmsg_ready", "")
               or not RW_RIGHTS.search(d.get("idx.ck.gmsg_nographql", ""))]
        ok(not rdy and "making a pod at your last run" in langs["en"].get("idx.ck.gmsg_nographql", ""),
           f"... the page's 'All set!' says the same in all 7 languages; its nographql message covers a key RunPod refused a pod {rdy}")
        fresh(slug)
        reset_fake({"create": ["403_rights"]})
        r = do_run(slug)
        er = str(st(slug).get("error") or "")
        s1 = CS.setup_state("runpod")
        b1 = {x["id"]: x for x in s1.get("steps") or []}
        l1 = "\n".join(CS.lines(s1))
        home_txt = ""
        for root_, _d, fs in os.walk(SSH.home()):
            for fn in fs:
                try:
                    home_txt += open(os.path.join(root_, fn), encoding="utf-8", errors="replace").read()
                except OSError:
                    pass
        ok(r is False and "403" in er and RW_RIGHTS.search(er) and not FK.registry()["boxes"] and b1["key"]["done"] is False
           and b1["key"]["code"] == "nographql" and s1["next"] == "key" and "403" in b1["key"]["note"] and "ALL SET" not in l1
           and "[ ] 3. Key" in l1 and SENTINEL not in json.dumps(s1) + l1 + home_txt,
           f"a run whose RunPod create answered 403 (a GraphQL read-only key): nothing rented, and the guide shows key [ ] nographql "
           f"for THAT key - never ALL SET; the key itself nowhere ({s1.get('code')} / {b1['key']['note'][:100]})")
        CK.ENV_FILE = other
        getattr(CK, "_HELD", {}).clear()
        try:
            s2 = CS.setup_state("runpod")
        finally:
            CK.ENV_FILE = ck0
            getattr(CK, "_HELD", {}).clear()
            getattr(CK, "_HELD", {}).update(held0)
        s3 = CS.setup_state("runpod")
        fresh(slug)
        reset_fake()
        r4 = do_run(slug)
        s4 = CS.setup_state("runpod")
        ok(s2.get("code") == "ready" and s3.get("code") == "nographql" and r4 is True and s4.get("code") == "ready",
           f"... another key saved: not marked (ready); the marked key again: still key [ ]; a create with it that works clears the "
           f"mark ({s2.get('code')} {s3.get('code')} {r4} {s4.get('code')})")
    finally:
        CK.ENV_FILE = ck0
        getattr(CK, "_HELD", {}).clear()
        getattr(CK, "_HELD", {}).update(held0)
        if env_b0 is not None:
            os.environ["YTA_CLOUD_FAKE_BALANCE"] = env_b0
        reset_fake()
    # ---- the comments say what a box that cannot encode bills and who filters on CUDA: RunPod sends no allowedCudaVersions, its
    #      guard is the box's NVENC test at boot - pull + boot + the test + the delete (at most FAIL_BOX_S, in the quote's worst
    #      case), never "~1 billed minute" (review 2026-11-14)
    init_src = _read("studio", "cloudprov", "__init__.py")
    wf = _read(".github", "workflows", "cloud-image.yml")
    mc = init_src[init_src.find("MIN_CUDA = "):init_src.find("def nvenc_card")]
    cm = [k for k, v in (("runpod.py", RPD.__doc__ or ""), ("cloudprov MIN_CUDA", mc), ("cloud-image.yml", wf))
          if "~1 billed minute" in v or "the cloud offers are filtered on CUDA" in v]
    ok(not cm and "FAIL_BOX_S" in (RPD.__doc__ or "") and "FAIL_BOX_S" in mc and re.search(r"Vast\.ai[^\n]*CUDA >= 12\.4", wf)
       and re.search(r"RunPod[^\n]*\n?[^\n]*NVENC test", wf),
       f"the comments: a no-NVENC RunPod box bills pull + boot + its test + the delete (at most FAIL_BOX_S), never '~1 billed minute'; "
       f"only Vast.ai offers are filtered on CUDA >= 12.4 (the image workflow) {cm}")


# ================================================================== M: the box without a graphics card (a RunPod CPU pod) - LOCKED
CPU32, CPU16 = "runpod:cpu3g-32", "runpod:cpu3g-16"


class _ProbeProv:
    """the probe's RunPod stand-in (no network, no money): its pods in a dict, every call counted; create reads the LEDGER at the
    moment it is called (the row must be there before it); a pod that is not the probe's is listed and must never be touched"""
    name = "runpod"

    def __init__(self, ledger, self_delete=True, kbi=False, cost=0.10, live_s=0.0):
        from studio.cloudprov import runpod as RPD
        self.ledger, self.self_delete, self.kbi, self.cost, self.rpd = ledger, self_delete, kbi, cost, RPD.RunPod("x")
        self.live_s = live_s                               # (the pod lives at least this long: a cost check that needs some minutes)
        self.pods, self.calls, self.row_before, self.body, self.env = {}, [], None, None, None
        self.other = CP.Box(id="notmine1", label="ytacloud-ffffffff-ffffff-1999999999", state="running")

    def cpu_offers(self, need, sizes=CP.CPU_SIZES):
        from studio.cloudprov import runpod as RPD
        self.calls.append(("cpu_offers", tuple(sizes)))
        self.cpu_source, self.cpu_why = "ceiling", ["catalog: RunPod refused the key (HTTP 403)", "graphql: no plausible price"]
        return RPD.ceiling_offers(need["disk_gb"], sizes)

    def create_body(self, o, spec):
        return self.rpd.create_body(o, spec)

    def create(self, o, spec):
        try:
            self.row_before = dict((json.load(open(self.ledger, encoding="utf-8")) or [{}])[-1])
        except (OSError, ValueError):
            self.row_before = None
        self.body, self.env = self.create_body(o, spec), dict(spec["env"])
        pid = f"pp{len(self.pods) + 1}"
        self.pods[pid] = {"label": spec["label"], "state": "RUNNING"}
        self.calls.append(("create", pid))
        time.sleep(self.live_s)
        if self.kbi:
            raise KeyboardInterrupt("a Ctrl+C while the create call is in flight")
        return pid

    def get(self, pid):
        p = self.pods.get(str(pid))
        if not p or p["state"] == "gone":
            return CP.Box(id=str(pid), state="gone", ssh=None)
        return CP.Box(id=str(pid), label=p["label"], state="running", ssh=("203.0.113.5", 40022), usd_h=self.cost,
                      raw_status="RUNNING")

    def raw(self, pid):
        p = self.pods.get(str(pid))
        if not p or p["state"] == "gone":
            return None
        return {"id": pid, "status": "RUNNING", "cost": self.cost, "cpu": {"id": "cpu3g", "vcpuCount": 2, "memory": 8},
                "env": {"YTA_HOSTKEY_B64": "SECRETHOSTKEY"}, "runtime": {"ports": [{"private": 22, "public": 40022, "type": "tcp",
                                                                                    "ip": "203.0.113.5"}]}}

    def find(self, prefix=CP.PREFIX):
        return [CP.Box(id=k, label=v["label"], state="running") for k, v in self.pods.items()
                if v["state"] != "gone" and v["label"].startswith(prefix)] + ([self.other] if self.other.label.startswith(prefix) else [])

    def destroy(self, pid):
        self.calls.append(("destroy", str(pid)))
        if str(pid) in self.pods:
            self.pods[str(pid)]["state"] = "gone"
        return True


def _probe_ssh(prov, seen, fail=False):
    """the probe's ssh stand-in: the command's answer, the box agent's hello / log, and `bye` = the pod deletes itself (when the
    provider stand-in says its key's self-delete works)"""
    class S:
        def __init__(self, host, port, runid):
            seen.append(("ssh", host, port, runid))

        def run(self, cmd, timeout=60):
            seen.append(("run", cmd))
            if fail:
                raise SSH.TransportError("ssh exit 255: Connection refused (stub)")
            return 0, "2\n              total  used  free\nMem:      7     0     7\nffmpeg version n7.1.5-12 Copyright\n", ""

        def ctl(self, cmd, data=None, timeout=60):
            seen.append(("ctl", cmd))
            if cmd == "hello":
                return {"booted": True, "selfkill": "ok", "nvenc": False, "vcpu": 2, "ram_gb": 8.0, "disk_free_gb": 18.0}
            if cmd == "log":
                return {"log": "12:00:00 booted\n"}
            if cmd == "bye" and prov.self_delete:
                for p in prov.pods.values():
                    p["state"] = "gone"
            return {"ok": True}
    return S


class _Clock:
    """a virtual clock for the probe (its module's `time`): sleep() moves it on at once - its waits of minutes run in no time with
    the REAL constants (READY_S, NO_PORT_S, POLL_S ...); everything else of the time module is the real one"""

    def __init__(self):
        self.t = float(int(time.time()))                  # (a whole second: its 5-s polls add up exactly)

    def time(self):
        return self.t

    def sleep(self, s):
        self.t += max(0.0, float(s))

    def __getattr__(self, name):
        return getattr(time, name)


class _TimedProv(_ProbeProv):
    """the probe's stand-in whose pod turns RUNNING running_at s after its create and gets its public 22/tcp port_at s after it
    (None: never) - on the probe's virtual clock (2026-11-22, the real try 1: RUNNING ~12 s, the port ~100 s after the create)"""

    def __init__(self, ledger, clock, running_at=12, port_at=100, **kw):
        super().__init__(ledger, **kw)
        self.clock, self.running_at, self.port_at, self.t_create = clock, running_at, port_at, None

    def create(self, o, spec):
        self.t_create = self.clock.time()
        return super().create(o, spec)

    def _st(self):
        age = self.clock.time() - (self.t_create if self.t_create is not None else self.clock.time())
        run = age >= self.running_at
        return ("RUNNING" if run else "STARTING"), bool(run and self.port_at is not None and age >= self.port_at)

    def get(self, pid):
        p = self.pods.get(str(pid))
        if not p or p["state"] == "gone":
            return CP.Box(id=str(pid), state="gone", ssh=None)
        st_, port = self._st()
        return CP.Box(id=str(pid), label=p["label"], state="running" if port else "starting",
                      ssh=("203.0.113.5", 40022) if port else None, usd_h=self.cost, raw_status=st_)

    def raw(self, pid):
        d = super().raw(pid)
        if d is not None:
            st_, port = self._st()
            d.update(status=st_, runtime=d["runtime"] if port else None)
        return d


class _GpuProv(_ProbeProv):
    """the probe's RunPod stand-in in GPU mode: RunPod's GPU price list (an A100 - no NVENC - the cheapest of all, never picked;
    drop = cards not free right now)"""
    LIST = (("NVIDIA RTX A4000", "RTX A4000", 0.25), ("NVIDIA RTX A5000", "RTX A5000", 0.27),
            ("NVIDIA GeForce RTX 3090", "RTX 3090", 0.46), ("NVIDIA L40S", "L40S", 0.86), ("NVIDIA A100 80GB PCIe", "A100 PCIe", 0.10))

    def __init__(self, ledger, drop=(), **kw):
        super().__init__(ledger, **kw)
        self.drop = set(drop)

    def offers(self, need):
        self.calls.append(("offers", need.get("disk_gb")))
        disk = int(need.get("disk_gb") or 40)
        return [CP.Offer(id=f"runpod:{gid}", provider="runpod", gpu=name, gpu_id=gid, vcpu=8, ram_gb=24, usd_h=usd,
                         disk_usd_h=disk * 0.10 / 730, inet_up_usd_gb=0.0, inet_down_usd_gb=0.0, stock="High", disk_gb=disk)
                for gid, name, usd in self.LIST if gid not in self.drop]


GPU_SHARE = ("nproc=128\naffinity=128\ncpu.max=800000 100000\ncfs_quota_us=\ncfs_period_us=\nruntime=x\nrunpod_cpu_count=9\n"
             "memory.max=61203283968\ncpu_model= AMD EPYC 7702 64-Core Processor\n")


def _gpu_ssh(PB, seen, clock, walls=None, fail=False):
    """the probe's ssh stand-in in GPU mode: SHARE_CMD's key=value answer (as the box's own cut gives it: RUNPOD_CPU_COUNT digits
    only), each libx264 run's two stamps of the BOX's clock walls[N] s apart (the virtual clock moves on by as much), the hello of
    the published image (no share fields)"""
    walls = walls or {1: 31.2, 8: 5.0, 16: 3.1, 32: 2.4}

    class S:
        def __init__(self, host, port, runid):
            seen.append(("ssh", host, port, runid))

        def run(self, cmd, timeout=60):
            seen.append(("run", cmd))
            if fail:
                raise SSH.TransportError("ssh exit 255: Connection refused (stub)")
            if cmd == PB.SHARE_CMD:
                return 0, GPU_SHARE, ""
            m_ = re.search(r"-threads (\d+) ", cmd)
            if m_:
                t1 = int(clock.time() * 1e9)
                clock.sleep(walls[int(m_.group(1))])
                return 0, f"{t1}\nrc=0\n{int(clock.time() * 1e9)}\n", ""
            return 0, "", ""

        def ctl(self, cmd, data=None, timeout=60):
            seen.append(("ctl", cmd))
            if cmd == "hello":
                return {"booted": True, "selfkill": "ok", "nvenc": True, "vcpu": 128, "ram_gb": 57.7, "disk_free_gb": 18.0}
            return {"ok": True}
    return S


def _probe_module(name):
    """tools/cloud_cpu_probe.py loaded as its own module (its constants as shipped)"""
    import importlib.util
    spec_ = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "tools", "cloud_cpu_probe.py"))
    m_ = importlib.util.module_from_spec(spec_)
    spec_.loader.exec_module(m_)
    return m_


def _m_round2(slug, led):
    """section M, round 2 (2026-11-23 - after the real test; the 5 items of the build): the switch's name, libx264's measured figure +
    join()'s learned speed on the real run's parts, one capture factor for the stall guard and the box's part limit, the real rate
    of a box billing more, a CPU run's own words, every box's real CPU share, the probe's port wait from the create + its GPU mode"""
    from studio import netproxy as NPX
    from studio.cloudprov import runpod as RPD
    src = _read("studio", "cloud.py")
    secret = "PODKEYmarker7f3a9c0d"                        # a pod-scoped key planted in a fake box's /proc/1/environ: never on the PC

    # ---- 1. the switch: YTA_CLOUD_CPU_UNLOCK (like YTA_CLOUD_VAST_UNLOCK) - round 1's YTA_CLOUD_CPU_TEST opens nothing any more
    keep = {k: os.environ.get(k) for k in ("YTA_CLOUD_CPU_UNLOCK", "YTA_CLOUD_CPU_TEST")}
    env_file0, tmp_env, got = NPX.ENV_FILE, os.path.join(TMP, "m_switch.env"), {}

    def env_lines(*ls):
        with open(tmp_env, "w", encoding="utf-8") as fh:
            fh.write("".join(x + "\n" for x in ls) or "# none\n")
    try:
        NPX.ENV_FILE = tmp_env
        for k in keep:
            os.environ.pop(k, None)
        env_lines()
        os.environ["YTA_CLOUD_CPU_TEST"] = "1"
        got["env TEST=1"] = C.cpu_open()
        os.environ.pop("YTA_CLOUD_CPU_TEST")
        env_lines("YTA_CLOUD_CPU_TEST=1")
        got[".env TEST=1"] = C.cpu_open()
        env_lines()
        os.environ["YTA_CLOUD_CPU_UNLOCK"] = "1"
        got["env UNLOCK=1"] = C.cpu_open()
        env_lines("YTA_CLOUD_CPU_UNLOCK=0")
        got[".env UNLOCK=0 + env 1"] = C.cpu_open()
        os.environ.pop("YTA_CLOUD_CPU_UNLOCK")
        env_lines("YTA_CLOUD_CPU_UNLOCK=1")
        got[".env UNLOCK=1"] = C.cpu_open()
    finally:
        NPX.ENV_FILE = env_file0
        for k, v in keep.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    ok(got == {"env TEST=1": False, ".env TEST=1": False, "env UNLOCK=1": True, ".env UNLOCK=0 + env 1": False, ".env UNLOCK=1": True},
       f"the switch is YTA_CLOUD_CPU_UNLOCK (the environment or .env - .env first, like YTA_CLOUD_VAST_UNLOCK); round 1's "
       f"YTA_CLOUD_CPU_TEST=1 opens nothing any more ({got})")
    skill = _read(".claude", "skills", "editor-export", "SKILL.md")
    psrc = _read("tools", "cloud_cpu_probe.py")
    ok('_switch("YTA_CLOUD_CPU_UNLOCK")' in src and '"YTA_CLOUD_CPU_TEST")' not in src and "YTA_CLOUD_CPU_UNLOCK=1" in skill
       and "YTA_CLOUD_CPU_TEST=1" not in skill + psrc + src and 'SWITCH = "YTA_CLOUD_CPU_UNLOCK"' in psrc,
       "... cloud.cpu_open and the probe ask YTA_CLOUD_CPU_UNLOCK; the editor-export skill names it (never 'YTA_CLOUD_CPU_TEST=1')")

    # ---- 2. libx264's MEASURED figure: join() on the REAL run's parts learns a capture factor inside (0.3, 4.0) - never the floor
    real = [{"render_s": 121.8, "frames": 1885}, {"render_s": 118.3, "frames": 2330}]   # cpu3g-32, 2026-11-22 (its box's status.json)
    raw, x = C.learn_x(real, 32, 128, "cpu")
    e0 = (C.ENCODE_X264_S, C.X264_MARGIN_X)
    try:
        C.ENCODE_X264_S, C.X264_MARGIN_X = 0.055, 1.3        # round 1's figure on the same parts
        raw1, x1 = C.learn_x(real, 32, 128, "cpu")
    finally:
        C.ENCODE_X264_S, C.X264_MARGIN_X = e0
    YB = _ytabox_module(os.path.join(TMP, "m_yb0"))
    ok(0.3 < x < 4.0 and x == raw and abs(x - 1.283) < 0.01 and x1 == 0.3 and raw1 < -0.9 and abs(YB.X264_S - C.encode_s("cpu")) < 1e-12,
       f"the real 32-vCPU run's parts (121.8 s / 1885 frames, 118.3 s / 2330) teach a capture factor of {x:.3f} - inside (0.3, 4.0), "
       f"not clamped; round 1's 0.0715 gave {raw1:.2f} = the 0.3 floor; the box agent's libx264 figure is the PC's ({YB.X264_S:.4f})")
    real_jq, real_save = RP.join_and_qc, C.Run.save
    try:
        os.remove(os.environ["YTA_CLOUD_SPEED_FILE"])
    except OSError:
        pass
    fresh(slug)
    RP.join_and_qc = lambda slug_, n, plan, doctor=True: True
    C.Run.save = lambda self: None
    try:
        r = C.Run(slug)
        now_ = time.time()
        r.lg = {"runid": "r2r2r2r2", "parts_n": 2, "parts": {str(k + 1): dict(p_, state="downloaded", gpu=False) for k, p_ in enumerate(real)},
                "history": [{"runid": "r2r2r2r2", "box": "fq1", "kind": "cpu", "speed": "cpu3g-32", "gpu": "CPU 32 vCPU (Gen 3)",
                             "provider": "runpod", "usd_h": 1.2855, "created": now_ - 420, "destroyed": now_, "usd": 0.15}]}
        r.todo = [1, 2]
        r.box = {"kind": "cpu", "vcpu_offer": 32, "ram_offer": 128.0, "speed": "cpu3g-32", "gpu": "CPU 32 vCPU (Gen 3)",
                 "provider": "runpod", "destroyed": now_, "state": "deleted"}
        r.hw = {"vcpu": 32, "ram_gb": 119.2}
        r.join()
    finally:
        RP.join_and_qc, C.Run.save = real_jq, real_save
    jx = ((C._speed().get("cpu") or {}).get("cpu3g-32") or {}).get("x")
    ok(jx is not None and 0.3 < jx < 4.0 and abs(jx - round(x, 3)) < 1e-9 and st(slug).get("kind") == "cpu" and st(slug).get("state") == "done",
       f"... join() itself on those parts stores cpu3g-32's learned speed {jx} (not the 0.3 floor); the card's kind: cpu")

    # ---- 3. the stall guard never fires before the box's own part limit: ONE capture factor (learned x 0.3 - 4.0, 16 / 32 vCPU)
    bad, old_first = [], []
    np0 = os.environ.pop("YTA_CLOUD_NO_PROGRESS_S", None)
    sp_path = os.environ["YTA_CLOUD_SPEED_FILE"]
    try:
        for v in (16, 32):
            o = next(o_ for o_ in RPD.ceiling_offers(50) if o_["id"] == f"runpod:cpu3g-{v}")
            nw = C.box_workers(C.auto_jobs(v, 4 * v), v, 4 * v)
            for xl in (0.3, 0.6, 1.0, 1.3, 2.0, 2.8, 3.5, 4.0):
                sp = {"cpu": {f"cpu3g-{v}": {"x": xl}}}
                for fr in (1801, 2330):
                    limit = int(C.cpu_box_env(o, [fr, 60], sp)["BOX_PART_TIMEOUT_S"])
                    for row_kind in ("rent's box row", "an older box row"):
                        r = C.Run(slug)
                        r.pk = {"parts": {1: {"frames": fr, "files": [("a", "0" * 64, 1000)]}, 2: {"frames": 60, "files": []}}}
                        r.todo = [1, 2]
                        r.box = {"kind": "cpu", "speed": f"cpu3g-{v}", "vcpu_offer": v, "ram_offer": float(4 * v)}
                        if row_kind == "rent's box row":
                            r.box.update(part_limit_s=limit, guard_x=C.guard_x(o, sp))
                            C._put(sp_path, {})              # (the row's own figures count, also when the speed file moved since)
                        else:
                            C._put(sp_path, sp)              # (a row without them: the same factor from the speed file)
                        stall = r.stall_window()
                        if not stall >= limit + 300 - 1e-6:
                            bad.append((v, xl, fr, row_kind, round(stall), limit))
                    if max(C.NO_PROGRESS_S, 3 * C.part_seconds(fr, nw, C.SERVER_X, "cpu") + 900) < limit:
                        old_first.append((v, xl, fr))        # round 1's rule (SERVER_X) fired first here
    finally:
        if np0 is not None:
            os.environ["YTA_CLOUD_NO_PROGRESS_S"] = np0
        try:
            os.remove(sp_path)
        except OSError:
            pass
    sizes = []
    for share in ({"affinity": 32, "cpu_quota": 16.0, "runpod_cpu_count": 32}, {"affinity": 32, "runpod_cpu_count": 24},
                  {"vcpu": 20}, {"affinity": None, "cpu_quota": None, "runpod_cpu_count": None, "vcpu": 20}, {"cpu_quota": 0.4}):
        r = C.Run(slug)
        r.box = {"kind": "cpu", "vcpu_offer": 32, "ram_offer": 128.0, "share": C.box_share(share)}
        sizes.append(r.box_size())
    ok(sizes == [(16, 128.0), (24, 128.0), (32, 128.0), (32, 128.0), (1, 128.0)],
       f"a CPU box renders as the smallest of the vCPU sent and what its share READ (the quota rounded down, at least 1 - never "
       f"hello's own os.cpu_count fallback, never an older image's figure) - as its queue does (ytabox vcpu) {sizes}")
    ok(not bad and old_first and C.guard_x({"kind": "gpu"}) == C.SERVER_X,
       f"the stall guard (stall_window) is >= the box's own part limit (BOX_PART_TIMEOUT_S) + 5 min for every learned x 0.3-4.0 on "
       f"16 and 32 vCPU, 1801 / 2330-frame parts, from rent's box row or an older one {bad[:3]}; round 1's rule fired first at "
       f"{old_first[:3]}...")

    # ---- 4 + 5. a box billing above its rented price: its seconds at the REAL rate; a CPU run's own words (taken)
    with cpu_on():
        fresh(slug)
        reset_fake({"cpu_source": "ceiling", "bill_usd_h": [5.0, 5.0, 5.0]})
        C.quote(slug)
        r = do_run(slug, quote=False, offer_id=CPU32)
        lg = C.ledger(slug)
        hs = [h for h in lg.get("history") or [] if h.get("runid") == lg.get("runid")]
        ok(r is False and len(hs) == 2 and all(abs(float(h["usd_h"]) - 5.0) < 0.01 and h.get("real_usd_h") == 5.0 and h.get("destroyed")
                                               and abs(float(h["usd"]) - (h["destroyed"] - h["created"]) / 3600 * float(h["usd_h"])) < 1e-3
                                               for h in hs)
           and abs(float(st(slug).get("usd") or 0) - sum(float(h["usd"]) for h in hs)) < 0.002,
           f"a box billing $5/h above its $1.92/h ceiling: deleted at once - its history row keeps the REAL rate, its seconds billed "
           f"at it (spent(), the card: ${st(slug).get('usd')}) {[(h.get('usd_h'), h.get('usd')) for h in hs]}")
        fresh(slug)
        reset_fake({"cpu_source": "ceiling", "bill_usd_h": [5.0, 5.0, 5.0], "destroy_fail": 99})
        C.quote(slug)
        r = do_run(slug, quote=False, offer_id=CPU32)
        lg, s_ = C.ledger(slug), st(slug)
        bx = lg.get("box") or {}
        lf = [x_ for x_ in lg.get("left") or [] if not x_.get("deleted")]
        hb = next((h for h in lg.get("history") or [] if h.get("box") == bx.get("id")), {})
        worst_real = (float(bx.get("deadline") or 0) - float(hb.get("created") or 0)) / 3600 * 5.0
        ok(r is False and s_.get("state") == "box_left" and lf and abs(float(lf[-1].get("usd_h") or 0) - 5.0) < 0.01
           and abs(float(hb.get("usd_h") or 0) - 5.0) < 0.01 and float(s_.get("cap_usd") or 0) >= worst_real - 0.01 > 0
           and len(FK.registry()["boxes"]) == 1,
           f"... its delete NOT confirmed (box_left): the left box bills at the real rate until its deadline - spent() counts it so "
           f"and the card's 'never more than' becomes ${s_.get('cap_usd')} (>= ${worst_real:.2f} = its deadline at $5/h)")
        reset_fake()                                       # (the box that was never confirmed deleted: gone with its world)
        fresh(slug)
        reset_fake({"cpu_source": "ceiling", "bill_usd_h": ["none"] * 3})
        C.quote(slug)
        o0 = len(OUT.getvalue())
        r = do_run(slug, quote=False, offer_id=CPU32)
        out = OUT.getvalue()[o0:]
        ok(r is False and not FK.renders() and not live_boxes() and "RunPod showed no hourly rate for it" in out
           and FK.registry()["boxes"] and all(b_.get("by") == "pc" for b_ in FK.registry()["boxes"].values()),
           "a CEILING-priced box whose real rate RunPod never shows before it is ready: deleted, nothing uploaded or rendered")
        fresh(slug)
        reset_fake({"bill_usd_h": ["none"]})
        C.quote(slug)
        r = do_run(slug, quote=False, offer_id=CPU32)
        ok(r is True and st(slug).get("state") == "done" and st(slug).get("kind") == "cpu",
           f"... a box priced by RunPod's own list with no rate shown renders as before (that rule is the ceiling's only); its "
           f"card's kind: cpu ({st(slug).get('state')}: {st(slug).get('error')})")
        fresh(slug)
        reset_fake({"create": ["500_noinst"] * 4, "cpu_prices": {"cpu3g": 0.04, "cpu5g": 0.042}})
        C.quote(slug)
        r = do_run(slug, quote=False, offer_id=CPU32)
        er = str(st(slug).get("error") or "")
        ok(r is False and "every box without a graphics card of this size (32 vCPU) at the price you said yes to is taken right "
           "now" in er and "every graphics card" not in er and not FK.registry()["boxes"],
           f"a CPU run whose every box is taken never says 'every graphics card ... is taken' ({er[:150]})")

    # ---- 5. the card's words for a CPU run (node): its running / done titles and its resume button - 3 texts in all 7 languages
    page = _read("app", "static", "index.html")
    node = shutil.which("node")
    cuts = [(page.find("function clUsd("), page.find("function clPaint(")), (page.find("function clPaint("), page.find("async function clGo("))]
    if ok(bool(node) and all(0 <= a_ < b_ for a_, b_ in cuts), "node + the page's card scripts found"):
        srcf, harness = os.path.join(TMP, "m_words.js"), os.path.join(TMP, "m_words_run.js")
        with open(srcf, "w", encoding="utf-8") as fh:
            fh.write("\n".join(page[a_:b_] for a_, b_ in cuts))
        gq = {"id": "runpod:NVIDIA RTX A5000", "provider": "runpod", "gpu": "RTX A5000", "vcpu": 8, "ram_gb": 24, "usd_h": 0.27, "min": 30,
              "usd": 0.2, "worst_usd": 1.1, "cap_min": 90, "up_gb": 1, "up_min": 5, "up_measured": True}
        cq = dict(gq, id=CPU32, gpu="CPU 32 vCPU (Gen 3)", vcpu=32, ram_gb=128, usd_h=1.28, kind="cpu", price_source="graphql")
        with open(harness, "w", encoding="utf-8") as fh:
            fh.write(r"""
const fs = require("fs");
global.t = (k, p) => k + (p ? JSON.stringify(p) : ""); global.th = global.t; global.esc = s => String(s);
global.I18N = {money: x => "$" + Number(x).toFixed(2), num: x => String(x), time: x => "12:00"};
global.CL = {}; global.CL_BUSY = ["building", "rendering"]; global.clFetch = () => {}; global.say = () => {};
const box = {dataset: {clbox: "s1"}, hidden: true, innerHTML: ""};
global.document = {querySelectorAll: () => [box]};
eval(fs.readFileSync(process.argv[2], "utf8"));
const G = JSON.parse(process.argv[3]), P = JSON.parse(process.argv[4]);
const paint = st => { CL.s1 = {state: st, ready: true, keys: [{set: true}], quote: {offers: [G, P], pick: G.id}}; box._h = null; clPaint("s1"); return box.innerHTML; };
const out = {
  done_cpu: paint({state: "done", kind: "cpu", gpu: P.gpu, minutes: 7, usd: 0.15}),
  run_cpu: paint({state: "rendering", kind: "cpu", gpu: P.gpu, pct: 40, usd: 0.05, cap_usd: 1.5}),
  done_gpu: paint({state: "done", kind: "gpu", gpu: G.gpu, minutes: 7, usd: 0.03}),
  run_gpu: paint({state: "rendering", gpu: G.gpu, pct: 40, usd: 0.01, cap_usd: 0.3}),
  again: paint({state: "stopped", kind: "cpu", error: "Stopped"}),
  first: clOffers({keys: [{set: true}], quote: {offers: [G, P], pick: G.id}}, false),
  again_only_cpu: clOffers({keys: [{set: true}], quote: {offers: [P], pick: null}}, true)};
console.log(JSON.stringify(out));
""")
        pr = subprocess.run([node, harness, srcf, json.dumps(gq), json.dumps(cq)], capture_output=True, text=True, encoding="utf-8",
                            errors="replace", timeout=60)
        try:
            R = json.loads(pr.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            R = {"err": (pr.stdout + pr.stderr)[-300:]}
        gpu_key = lambda k, s_: bool(re.search(re.escape(k) + r"(?![_\w])", s_ or ""))   # noqa: E731 - the GPU key, never its _cpu one
        ok("idx.cl.done_title_cpu" in R.get("done_cpu", "") and not gpu_key("idx.cl.done_title", R.get("done_cpu"))
           and "idx.cl.running_title_cpu" in R.get("run_cpu", "") and not gpu_key("idx.cl.running_title", R.get("run_cpu"))
           and gpu_key("idx.cl.done_title", R.get("done_gpu")) and "_cpu" not in R.get("done_gpu", "x_cpu")
           and gpu_key("idx.cl.running_title", R.get("run_gpu")) and "running_title_cpu" not in R.get("run_gpu", "running_title_cpu"),
           f"the card (node): a CPU run's running / done titles are its own (never 'Rendered on a rented GPU'); a GPU run's unchanged "
           f"{R.get('err', '')[:200]}")
        ag, fi, ao = R.get("again", ""), R.get("first", ""), R.get("again_only_cpu", "")
        ok(gpu_key("idx.cl.again", ag) and "idx.cl.again_cpu" in ag and "idx.cl.alt_cpu" not in ag and ag.find("idx.cl.again_cpu") > ag.find('class="primary"')
           and "idx.cl.alt_cpu" in fi and "idx.cl.again" not in fi and "idx.cl.again_cpu" in ao and 'class="primary"' not in ao,
           "... a stopped run's card: the GPU card's main 'Resume on a rented GPU', the CPU box's own 'or resume on a box without a "
           "graphics card' (an 'or' button, never the main one); a first offer keeps 'or a box without a graphics card'")
    langs = {c_: json.loads(_read("app", "static", "i18n", c_ + ".json") or "{}") for c_ in ("en", "de", "es", "pt-BR", "fr", "nl", "ar")}
    new = ("idx.cl.running_title_cpu", "idx.cl.done_title_cpu", "idx.cl.again_cpu")
    ph = lambda s_: sorted(set(re.findall(r"\{(\w+)\}", s_)))   # noqa: E731
    badl = [f"{c_}:{k}" for c_, d in langs.items() for k in new if not d.get(k) or ph(d[k]) != ph(langs["en"][k]) or "GPU" in d[k]]
    ok(not badl and all(d.get(k) != langs["en"][k] for c_, d in langs.items() if c_ != "en" for k in new)
       and "without a graphics card" in langs["en"]["idx.cl.done_title_cpu"],
       f"the 3 new texts in all 7 languages (translated, the same placeholders, never 'GPU') {badl}")

    # ---- 6. every box's real CPU share: the box agent's reads (each failing soft), hello, the PC's line + history row (a GPU box too)
    hostA = {"affinity": 128, "cpu.max": "800000 100000", "memory.max": 61203283968,
             "environ": {"PATH": "/usr/bin", "RUNPOD_API_KEY": secret, "RUNPOD_CPU_COUNT": "9", "YTA_HOSTKEY_B64": "QUJD",
                         "X": "RUNPOD_CPU_COUNT=99"},
             "cpuinfo": "processor\t: 0\nvendor_id\t: AuthenticAMD\nmodel name\t: AMD EPYC 7702 64-Core Processor\n"}
    w = os.path.join(TMP, "m_share")

    def layout(host, extra=None):
        FK.rmtree(w)
        os.makedirs(w, exist_ok=True)
        FK.plant_host(w, host)
        for rel, data in (extra or {}).items():
            p = os.path.join(w, "host", *rel.split("/"))
            if data is None:                               # a directory where the file should be: unreadable
                os.makedirs(p, exist_ok=True)
            else:
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, "w", encoding="utf-8") as fh:
                    fh.write(data)
        m_ = _ytabox_module(w)
        m_.FAKE = True                                     # (its reads of /sys and /proc: the planted WORK/host/ copies)
        m_._FAKE_BOX.clear()
        return m_
    res, bv0 = {}, os.environ.pop("BOX_VCPU", None)
    try:
        m = layout(hostA)
        hA = m.ctl("hello", [], "")
        os.environ["BOX_VCPU"] = "32"
        res["A"] = (m.host_share(), m.vcpu())
        os.environ.pop("BOX_VCPU")
        res["A_hello"] = {k: hA.get(k) for k in C.SHARE_KEYS + ("vcpu", "ram_gb")}
        evA = open(os.path.join(w, "events.log"), encoding="utf-8").read()
        m = layout({"affinity": 64}, {"sys/fs/cgroup/cpu,cpuacct/cpu.cfs_quota_us": "1600000",
                                      "sys/fs/cgroup/cpu,cpuacct/cpu.cfs_period_us": "100000",
                                      "sys/fs/cgroup/memory/memory.limit_in_bytes": "9223372036854771712"})
        res["v1 cpu,cpuacct"] = (m.host_share(), m.vcpu())
        m = layout({"affinity": 24, "cfs_quota_us": "-1", "cfs_period_us": "100000", "memory.max": 8000000000})
        res["v1 no quota"] = (m.host_share(), m.vcpu())
        m = layout({})
        res["none"] = (m.host_share(), m.vcpu())
        m = layout({"affinity": "lots"}, {"sys/fs/cgroup/cpu.max": None, "proc/1/environ": None, "proc/cpuinfo": "",
                                          "sys/fs/cgroup/memory.max": "max"})
        res["unreadable"] = (m.host_share(), m.vcpu(), sorted(m.ctl("hello", [], "")))
        m = layout({"affinity": 8, "cpu.max": "50000 100000", "environ": {"RUNPOD_API_KEY": secret}})
        res["tiny quota"] = (m.host_share(), m.vcpu())
        os.environ["RUNPOD_CPU_COUNT"] = "12"                  # (the container's own environment first: boot, the queue)
        res["env count"] = m.runpod_cpu_count()
    finally:
        os.environ.pop("RUNPOD_CPU_COUNT", None)
        os.environ.pop("BOX_VCPU", None)
        if bv0 is not None:
            os.environ["BOX_VCPU"] = bv0
    none5 = {"affinity": None, "cpu_quota": None, "runpod_cpu_count": None, "mem_max_gb": None, "cpu_model": ""}
    shA = {"affinity": 128, "cpu_quota": 8.0, "runpod_cpu_count": 9, "mem_max_gb": 57.0, "cpu_model": "AMD EPYC 7702 64-Core Processor"}
    ok(res.get("A") == (shA, 8) and res.get("A_hello") == dict(shA, vcpu=8, ram_gb=57.0) and secret not in json.dumps(hA) + evA
       and "QUJD" not in json.dumps(hA),
       f"the box agent (cgroup v2): affinity 128, cpu.max 800000/100000 = a quota of 8, RUNPOD_CPU_COUNT 9 out of /proc/1/environ "
       f"(ONLY that entry - the planted pod key and host key never in hello / events.log), memory.max 57 GB, the CPU model; vcpu() = "
       f"8 (also with BOX_VCPU 32) {res.get('A')}")
    ok(res.get("v1 cpu,cpuacct") == (dict(none5, affinity=64, cpu_quota=16.0), 16) and res.get("v1 no quota") == (dict(none5, affinity=24, mem_max_gb=7.5), 24)
       and res.get("none") == (none5, os.cpu_count() or 4) and res.get("unreadable", [None, None])[:2] == (none5, os.cpu_count() or 4)
       and set(C.SHARE_KEYS) <= set(res.get("unreadable", [0, 0, []])[2])
       and res.get("tiny quota") == (dict(none5, affinity=8, cpu_quota=0.5), 1) and res.get("env count") == 12,
       f"... cgroup v1 (cpu,cpuacct: 16; -1 = none), no cgroup at all, unreadable / garbage files (a folder, 'max', 'lots') -> "
       f"None, never an error (hello still answers); a quota of 0.5 -> 1 vCPU (rounded down, at least 1); RUNPOD_CPU_COUNT from the "
       f"container's environment first {[(k, v[1]) for k, v in res.items() if isinstance(v, tuple)]}")
    weird = {"affinity": "128", "cpu_quota": "8.5", "runpod_cpu_count": True, "mem_max_gb": float("nan"), "vcpu": -3, "ram_gb": 1e9,
             "cpu_model": "AMD <script>alert(1)</script> " + "x" * 500, "env": {"RUNPOD_API_KEY": secret}}
    bs = C.box_share(weird)
    ok(set(bs) == {"reported", *C.SHARE_KEYS, "vcpu", "ram_gb"} and bs["reported"] and bs["affinity"] == 128 and bs["cpu_quota"] == 8.5
       and bs["runpod_cpu_count"] is None and bs["mem_max_gb"] is None and bs["vcpu"] is None and bs["ram_gb"] is None
       and "<" not in bs["cpu_model"] and len(bs["cpu_model"]) <= 80 and secret not in json.dumps(bs)
       and not C.box_share({"vcpu": 8, "ram_gb": 24})["reported"] and not hasattr(C, "share_line"),
       f"the PC keeps plain values only of what a box says (numbers in range, a short text - nothing else); an older image: "
       f"reported False (2026-11-28: the run's ONE share line is read over ssh on any image - Q - never a 2nd copy in 'box "
       f"ready') {bs}")
    with cpu_on(False):                                    # (a member's ordinary GPU run - its box's real share as RunPod gives it)
        fresh(slug)
        reset_fake({"host": hostA})
        q = C.quote(slug)
        o0 = len(OUT.getvalue())
        r = do_run(slug, quote=False, offer_id=q["pick"])
        out = OUT.getvalue()[o0:]
        boxes = list(FK.registry()["boxes"].values())
        b0 = boxes[0] if boxes else {}
        evb = ""
        try:
            evb = open(os.path.join(b0.get("work", ""), "events.log"), encoding="utf-8").read()
        except OSError:
            pass
        lg = C.ledger(slug)
        hist = (lg.get("history") or [{}])[-1]
        ready = [l_ for l_ in out.splitlines() if "box ready" in l_]
        files = "".join(_read("projects", slug, "out", "cloud", n_) for n_ in ("run.json", "state.json", "quote.json"))
        # (the release check of the GPU box's size, 2026-12: a box shrunk to 85 % of its pod rendered slower than its own sizing -
        # no RunPod GPU create sends BOX_VCPU / BOX_RAM_GB: section Q)
        ok(r is True and b0.get("kind") == "gpu" and not b0.get("env_box")
           and not {"BOX_VCPU", "BOX_RAM_GB", "BOX_KIND", "BOX_PART_TIMEOUT_S"} & set(b0.get("env_names") or []),
           f"a GPU run: done, and its create sends NO BOX_VCPU / BOX_RAM_GB (the box sizes itself) - never a CPU box's BOX_KIND / "
           f"part limit {b0.get('env_names')}")
        ok("worker: 8 vCPU, 57 GB -> 1 part(s) at a time, NVENC" in evb
           and "cpu share: affinity 128, cgroup quota 8, RUNPOD_CPU_COUNT 9, memory.max 57.0 GB, AMD EPYC 7702 64-Core Processor" in evb,
           f"... its box (affinity 128, a quota of 8, RUNPOD_CPU_COUNT 9) renders with 8 vCPU - the smallest {[l_ for l_ in evb.splitlines() if 'worker:' in l_ or 'share' in l_][:2]}")
        shl = [l_ for l_ in out.splitlines() if "CPU share" in l_]
        ok(ready and ready[0].endswith("box ready: 8 vCPU, 57.0 GB RAM, NVENC ok")
           and shl == ["[cloud] the box's real CPU share: a cgroup quota of 8 vCPU, RUNPOD_CPU_COUNT 9 (RunPod's vCPU for this pod), "
                       "memory.max 57 GB; affinity 128 (the host's threads - never its share), AMD EPYC 7702 64-Core Processor - no "
                       "BOX_VCPU was sent: it sizes itself"]
           and hist.get("share") == dict(shA, reported=True, vcpu=8, ram_gb=57.0) and st(slug).get("kind") == "gpu",
           f"... the PC's 'box ready' line, ONE line its share (read over ssh, 2026-11-28 - never a 2nd copy from its hello) and the "
           f"run's history row keeps the hello's ({ready[:1]} {shl})")
        ok(secret not in out + files + evb and "YTA_HOSTKEY_B64=QUJD" not in out + files + evb,
           "... the pod key planted in its /proc/1/environ reaches no line, no ledger, no card, no box log")

    # ---- 7. the probe: the port wait counted from the CREATE (a virtual clock, the shipped constants) + its GPU mode (stubs)
    PB2 = _probe_module("cloud_cpu_probe_m2")
    ok(300 <= PB2.NO_PORT_S <= PB2.READY_S and PB2.READY_S == 360,
       f"the probe waits for the public 22/tcp up to NO_PORT_S = {PB2.NO_PORT_S} s after the create (capped by READY_S {PB2.READY_S} s)")
    clock = _Clock()
    PB2.time = clock
    try:
        with cpu_on():
            for f_ in (led,):
                if os.path.exists(f_):
                    os.remove(f_)
            pv = _TimedProv(led, clock, running_at=12, port_at=100)
            rc, row = PB2.probe(pv, led, ssh_cls=_probe_ssh(pv, []))
            u1 = (row or {}).get("unknown1") or ""
            os.remove(led)
            pv2 = _TimedProv(led, clock, running_at=12, port_at=None)
            rc2, row2 = PB2.probe(pv2, led, ssh_cls=_probe_ssh(pv2, []))
            u2 = (row2 or {}).get("unknown1") or ""
            os.remove(led)
            ok(rc == 0 and u1.startswith("YES") and "(100 s after the create)" in u1 and (row or {}).get("unknown2", "").startswith("YES"),
               f"RUNNING 12 s after the create and its port only at 100 s (an image still pulling - round 1's try 1, a false NO): YES "
               f"({u1})")
            ok(rc2 == 0 and re.match(r"NO - RUNNING \(after 1[2-5] s\) but no public 22/tcp", u2) and f" {PB2.NO_PORT_S} s after the create" in u2
               and ("destroy", "pp1") in pv2.calls and pv2.pods["pp1"]["state"] == "gone",
               f"... a port that never comes: NO only {PB2.NO_PORT_S} s after the CREATE (never 90 s after RUNNING), the pod deleted ({u2})")
            # ---- its GPU mode: which card
            gp = _GpuProv(led)
            offs = gp.offers({"disk_gb": 20})
            picks = {w_: (PB2.gpu_pick(offs, w_)[0] or {}).get("id") for w_ in ("pick", "16", "runpod:NVIDIA L40S", "runpod:NVIDIA H100 PCIe",
                                                                                "vast:1", "runpod:cpu3g-32", "x")}
            no3090 = (PB2.gpu_pick([o_ for o_ in offs if o_["gpu_id"] != "NVIDIA GeForce RTX 3090"], "16")[0] or {}).get("id")
            ok(picks == {"pick": "runpod:NVIDIA RTX A4000", "16": "runpod:NVIDIA GeForce RTX 3090", "runpod:NVIDIA L40S": "runpod:NVIDIA L40S",
                         "runpod:NVIDIA H100 PCIe": None, "vast:1": None, "runpod:cpu3g-32": None, "x": None} and no3090 == "runpod:NVIDIA L40S",
               f"--gpu pick = the cheapest NVENC card (never the A100 below it), 16 = the RTX 3090 (else the L40S), an id = that card "
               f"({picks}; no 3090: {no3090})")
            reset_fake()
            o0 = len(OUT.getvalue())
            rcu = [PB2.main(["--gpu", "x", "--plan"]), PB2.main(["--gpu", "vast:1", "--ledger", led]), PB2.main(["--gpu", "pick", "--max-usd", "0", "--plan"])]
            rcp = [PB2.main(["--gpu", "pick", "--plan"]), PB2.main(["--gpu", "16", "--plan"])]
            out = OUT.getvalue()[o0:]
            ok(rcu == [2, 2, 2] and rcp == [0, 0] and not FK.registry().get("boxes") and not [c_ for c_ in FK.registry().get("calls", []) if c_.get("op") == "create"]
               and '"gpu": {"id": "NVIDIA RTX A5000"' in out and '"gpu": {"id": "NVIDIA GeForce RTX 3090"' in out and "worst case: $" in out
               and not os.path.exists(led),
               f"... --plan (the fake provider's price list): the card and the body it would send - no pod, no ledger row; a --gpu "
               f"that is not pick / 16 / a RunPod GPU id, or --max-usd 0: usage ({rcu} {rcp})")
            # ---- its GPU mode: the probe itself
            gp, seen = _GpuProv(led), []
            o0 = len(OUT.getvalue())
            rc, row = PB2.probe(gp, led, gpu="16", ssh_cls=_gpu_ssh(PB2, seen, clock))
            out = OUT.getvalue()[o0:]
            rb, row = gp.row_before or {}, row or {}
            worst = round((0.46 + 20 * 0.10 / 730) * 10 / 60, 4)
            ok(rb.get("kind") == "gpu" and rb.get("pod_id") is None and rb.get("deleted_utc") is None and abs(float(rb.get("est_cost_usd") or 0) - worst) < 1e-6
               and rb.get("offer") == "runpod:NVIDIA GeForce RTX 3090",
               f"GPU mode: the ledger row (kind gpu) written BEFORE the create, at its worst case ((rate + disk) x 10 min) ({rb})")
            ok((gp.body or {}).get("gpu", {}).get("id") == "NVIDIA GeForce RTX 3090" and "cpu" not in (gp.body or {})
               and (gp.body or {}).get("image") == C.IMAGE and not {"BOX_VCPU", "BOX_RAM_GB", "BOX_KIND"} & set(gp.env or {})
               and int((gp.env or {}).get("BOX_DEADLINE") or 0) <= clock.time() + 600,
               f"... ONE GPU pod: the studio's own GPU body and image, a hard 10-min deadline, NO size floor in its env ({sorted(gp.env or {})})")
            runs = [c_[1] for c_ in seen if c_[0] == "run"]
            thr = [int(m_.group(1)) for c_ in runs for m_ in [re.search(r"-threads (\d+) ", c_)] if m_]
            ok(runs[:1] == [PB2.SHARE_CMD] and thr == [1, 8, 16, 32]
               and all(c_.startswith("date +%s%N; /opt/ffmpeg/bin/ffmpeg ") and "-f lavfi -i testsrc2=size=1920x1080:rate=30 -t 10 -c:v libx264 "
                       "-preset medium -threads" in c_ and c_.endswith("-f null - ; echo rc=$?; date +%s%N") for c_ in runs if "-threads" in c_),
               f"... over ssh: its CPU share, then libx264 1080p preset medium for 10 s at 1 / 8 / 16 / 32 threads, timed on the box ({thr})")
            sh = row.get("share") or {}
            x2 = row.get("x264") or {}
            ok(sh == {"nproc": 128, "affinity": 128, "cpu_quota": 8.0, "runpod_cpu_count": 9, "mem_max_gb": 57.0,
                      "cpu_model": "AMD EPYC 7702 64-Core Processor"}
               and [(x2.get(str(n_)) or {}).get("wall_s") for n_ in (1, 8, 16, 32)] == [31.2, 5.0, 3.1, 2.4]
               and all((x2.get(str(n_)) or {}).get("clock") == "box" for n_ in (1, 8, 16, 32))
               and "1 thread: 31.2 s, 8: 5 s (6.2x), 16: 3.1 s (10.1x), 32: 2.4 s (13.0x)" in out and "the pod's CPU share: nproc 128" in out,
               f"... the report (and the ledger row): its share - nproc, affinity, the cgroup quota, RUNPOD_CPU_COUNT, memory.max, the "
               f"CPU model - and each thread count's wall time + speed-up ({row.get('x264_line')})")
            ok(rc == 0 and ("destroy", "pp1") in gp.calls and gp.pods["pp1"]["state"] == "gone" and row.get("deleted_by") == "the probe"
               and row.get("deleted_utc") and "NONE of the probe's pods remain" in out and ("ctl", "bye") not in seen
               and gp.other.id not in [c_[1] for c_ in gp.calls if c_[0] == "destroy"] and not [c_ for c_ in gp.calls if c_[0] == "cpu_offers"]
               and PB2.read_ledger(led)[-1] == row,
               "... the pod deleted by the probe (verified) in its finally, the account's pods listed after, the row closed; no CPU "
               "price call; a pod not its own never touched")
            os.remove(led)
            gp = _GpuProv(led)
            rcm, rowm = PB2.probe(gp, led, gpu="16", max_usd=0.01, ssh_cls=_gpu_ssh(PB2, [], clock))
            PB2.write_ledger(led, [{"pod_id": "old1", "kind": "cpu", "offer": "x", "usd_per_h": 1, "est_cost_usd": 5.99}])
            gp2 = _GpuProv(led)
            rcb, rowb = PB2.probe(gp2, led, gpu="pick", ssh_cls=_gpu_ssh(PB2, [], clock))
            ok(rcm == 1 and rowm is None and rcb == 1 and rowb is None and not [c_ for c_ in gp.calls + gp2.calls if c_[0] == "create"]
               and len(PB2.read_ledger(led)) == 1,
               "... refused before any create: a worst case above --max-usd ($0.077 > $0.01), and the ledger's $5.99 + its worst case "
               "above the $6.00 cap")
            os.remove(led)
            gp, seen = _GpuProv(led), []
            rcf, rowf = PB2.probe(gp, led, gpu="pick", ssh_cls=_gpu_ssh(PB2, seen, clock, fail=True))
            gp2 = _GpuProv(led, kbi=True)
            rck, rowk = PB2.probe(gp2, led, gpu="pick", ssh_cls=_gpu_ssh(PB2, [], clock))
            gp3, seen3 = _GpuProv(led, cost=6.0), []
            rcr, rowr = PB2.probe(gp3, led, gpu="pick", ssh_cls=_gpu_ssh(PB2, seen3, clock))
            ok(("destroy", "pp1") in gp.calls and gp.pods["pp1"]["state"] == "gone" and (rowf or {}).get("deleted_utc")
               and str((rowf or {}).get("share", "")).startswith("not read")
               and rck == 1 and ("destroy", "pp1") in gp2.calls and gp2.pods["pp1"]["state"] == "gone" and (rowk or {}).get("pod_id") == "pp1"
               and ("destroy", "pp1") in gp3.calls and not [c_ for c_ in seen3 if c_[0] == "run" and "-threads" in c_[1]]
               and float((rowr or {}).get("usd_per_h") or 0) == 6.0,
               "... deleted in every case: no ssh (the row closed), a Ctrl+C mid-create (found by its label), a real rate whose worst "
               "case passes --max-usd (deleted at once, no test run)")
    finally:
        PB2.time = time
        try:
            os.remove(led)
        except OSError:
            pass
    shx = _sh()
    if shx:
        envf = os.path.join(TMP, "m_environ.bin")
        with open(envf, "wb") as fh:
            fh.write(b"PATH=/usr/bin\0RUNPOD_API_KEY=" + secret.encode() + b"\0RUNPOD_CPU_COUNT=16\0X=RUNPOD_CPU_COUNT=99\0")
        r1 = subprocess.run([shx, "-c", PB2.environ_cmd(envf.replace("\\", "/"))], capture_output=True, text=True, timeout=60)
        r0 = subprocess.run([shx, "-c", PB2.environ_cmd(os.path.join(TMP, "no_such_environ").replace("\\", "/"))], capture_output=True,
                            text=True, timeout=60)
        ok(r1.stdout == "16\n" and secret not in r1.stdout + r1.stderr and r0.stdout == "" and PB2.environ_cmd() in PB2.SHARE_CMD,
           f"the probe's environ cut runs ON the box (sh, a planted /proc/1/environ): only RUNPOD_CPU_COUNT's digits come out - never "
           f"the pod key next to it; no file = nothing ({r1.stdout!r} {r0.stdout!r})")


def test_m():
    if not section("M", "the box without a graphics card (a RunPod CPU pod) - LOCKED: no CPU line or call for a member; the tester's "
                        "switch: an 'or' line never picked, cpu not gpu in the create, no NVENC accepted only there, libx264's "
                        "figures, the same kind + size on a fallback, the price ceiling, the RAM's clip cap, the probe's money rules"):
        return
    # M's fake runs test the CPU path, not the boot window (C does, with the suite's 6 s): a fake box took 6-15 s to boot on the
    # builder PC at 100 % CPU with other worktrees' suites (2026-11-23) - "not ready after 0 min" there was the load, never the code
    ready0 = C.READY_S
    C.READY_S = max(ready0, 30.0)
    try:
        _test_m()
    finally:
        C.READY_S = ready0


def _test_m():
    import math
    from studio.cloudprov import runpod as RPD
    from app import cloudexport_api as API
    from flask import Flask
    slug = make_project("_cloudst_m")
    src = _read("studio", "cloud.py")
    calls = lambda op: [c_ for c_ in FK.registry().get("calls", []) if c_.get("op") == op]   # noqa: E731

    # ---- LOCKED as shipped: the module, a fresh process, the quote, the CLI, the run, the page's quote
    ok(C.CPU_UNLOCKED is False and re.search(r"(?m)^CPU_UNLOCKED = False\b", src) and not C.cpu_open(),
       "shipped LOCKED: CPU_UNLOCKED = False, no tester switch here -> cpu_open() False")
    # (round 1's tester switch YTA_CLOUD_CPU_TEST=1 set in that fresh process: it opens nothing any more - YTA_CLOUD_CPU_UNLOCK does)
    env0 = dict({k: v for k, v in os.environ.items() if k not in ("YTA_CLOUD_CPU_UNLOCK", "YTA_CLOUD_CPU_TEST")}, YTA_CLOUD_CPU_TEST="1")
    pr = subprocess.run([sys.executable, "-c", "from studio import cloud; print('CPU', cloud.cpu_open())"], cwd=ROOT, env=env0,
                        capture_output=True, text=True, timeout=120)
    ok("CPU False" in pr.stdout, f"... a fresh process with no YTA_CLOUD_CPU_UNLOCK (only round 1's YTA_CLOUD_CPU_TEST=1): locked "
                                 f"({pr.stdout.strip()[-60:]} {pr.stderr.strip()[-120:]})")
    with cpu_on(False):
        fresh(slug)
        reset_fake()
        q = C.quote(slug)
        lines = C.quote_lines(q)
        ok(q["offers"] and not [o for o in q["offers"] if CP.offer_kind(o) == "cpu"] and not calls("cpu_offers")
           and not [ln for ln in lines if ln.startswith("  or ")] and "graphics card" not in C.no_new_ask_line(q),
           f"locked: the quote has no CPU line and never asks for CPU prices (no catalog call) ({[o['id'] for o in q['offers']]})")
        app = Flask("cloud_selftest_m", root_path=TMP)
        app.register_blueprint(API.bp)
        API._SWEEP["at"] = time.time()
        API._Q.clear()
        g = app.test_client().get(f"/api/cloud?slug={slug}").get_json(silent=True) or {}
        ok((g.get("quote") or {}).get("offers") and not [o for o in g["quote"]["offers"] if o.get("kind")]
           and not calls("cpu_offers"), "locked: the page's card gets no CPU line (no kind on any offer, no CPU call)")
        rc, out = _main_out([slug, "run", "--yes", "--offer", CPU32])
        ok(rc == 1 and C.CPU_LOCKED_MSG in out and not live_boxes() and not FK.registry().get("boxes"),
           f"locked: run --offer {CPU32} refuses with the locked line before anything (nothing created) ({out.strip()[-120:]})")
        qq = C._j(C.quote_path(slug), {}) or {}
        qq["offers"] = list(qq.get("offers") or []) + [dict(RPD.ceiling_offers(40)[0], min=10, usd=0.5, worst_usd=1.5, cap_min=50)]
        C._put(C.quote_path(slug), qq)
        try:
            C.Run(slug, qq["offers"][-1]["id"]).offers_to_try()
            got = "no refusal"
        except C.Refused as e:
            got = str(e)
        ok(got == C.CPU_LOCKED_MSG, f"locked: a run on a CPU offer (a tester's old quote) is refused by the run itself ({got[:80]})")

    # ---- the provider: REST v2 catalog (documented), GraphQL (second-hand), the CEILING; create = cpu not gpu
    os.environ["NO_PROXY"] = "127.0.0.1,localhost"
    srv = ThreadingHTTPServer(("127.0.0.1", 0), _Api)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    rp = RPD.RunPod(SENTINEL, base=base + "/v2", gql=base + "/graphql")

    def cat(n, avail="HIGH", gen5="MEDIUM"):
        return {"cpus": [
            {"id": "cpu3g", "name": "General Purpose", "group": "Gen 3", "vcpu": {"min": 2, "max": 32}, "ramGbPerVcpu": 4,
             "price": {"securePerVcpu": 0.04, "serverlessPerVcpu": 0.03}, "availability": avail,
             "dataCenters": [{"id": "US-KS-2", "name": "US Kansas 2", "availability": avail}]},
            {"id": "cpu5g", "name": "General Purpose", "group": "Gen 5", "vcpu": {"min": 2, "max": 64}, "ramGbPerVcpu": 4,
             "price": {"securePerVcpu": 0.05, "serverlessPerVcpu": 0.04}, "availability": gen5},
            {"id": "cpu3c", "name": "Compute-Optimized", "group": "Gen 3", "vcpu": {"min": 2, "max": 32}, "ramGbPerVcpu": 2,
             "price": {"securePerVcpu": 0.01, "serverlessPerVcpu": 0.01}, "availability": "HIGH"},
            {"id": "cpu3m", "name": "Memory-Optimized", "group": "Gen 3", "vcpu": {"min": 2, "max": 32}, "ramGbPerVcpu": 8,
             "price": {"securePerVcpu": 0.02, "serverlessPerVcpu": 0.02}, "availability": "HIGH"}]}
    try:
        _Api.log.clear()
        _Api.plan[:] = [(200, cat(16), {}), (200, cat(32, avail="NONE"), {})]
        offs = rp.cpu_offers({"disk_gb": 50})
        c0 = list(_Api.log)
        want_paths = ["/v2/catalog/cpus?include=AVAILABILITY&product=POD&vcpuCount=16", "/v2/catalog/cpus?include=AVAILABILITY&product=POD&vcpuCount=32"]
        ok([x["path"] for x in c0] == want_paths and all(x["m"] == "GET" and x["auth"] == f"Bearer {SENTINEL}" and SENTINEL not in
                                                        x["path"] + x["body"] for x in c0),
           f"catalog: GET /v2/catalog/cpus?include=AVAILABILITY&product=POD&vcpuCount=16 / 32 (listCpuTypes), the key only in the "
           f"Authorization header ({[x['path'] for x in c0]})")
        ids = {o["id"]: o for o in offs}
        ok(sorted(ids) == ["runpod:cpu3g-16", "runpod:cpu5g-16", "runpod:cpu5g-32"] and rp.cpu_source == "catalog"
           and ids["runpod:cpu3g-16"]["usd_h"] == 0.64 and ids["runpod:cpu3g-16"]["ram_gb"] == 64 and ids["runpod:cpu5g-32"]["usd_h"] == 1.6
           and all(o["kind"] == "cpu" and o["price_source"] == "catalog" and o["cpu_id"] in ("cpu3g", "cpu5g") for o in offs)
           and ids["runpod:cpu3g-16"]["stock"] == "High",
           f"... general purpose only (never compute- / memory-optimised), availability NONE dropped, the price and RAM per vCPU x "
           f"the vCPU, 16 / 32 only ({sorted(ids)})")
        ok(not RPD.catalog_offers(cat(8), 8, 40) and not RPD.catalog_offers(cat(64), 64, 40) and not RPD.catalog_offers(cat(4), 4, 40),
           "... never 8, 4 or 64 vCPU for a render (cloudprov.CPU_SIZES)")
        _Api.log.clear()
        _Api.plan[:] = [(403, rp_problem(403, "Forbidden", "this key has no catalog:read scope"), {}),
                        (200, {"data": {"cpuFlavors": [{"id": "cpu3c", "s16": {"stockStatus": "High", "securePrice": 0.3}},
                                                       {"id": "cpu3g", "groupId": "cpu3", "groupName": "CPU3",
                                                        "s16": {"stockStatus": None, "securePrice": 0.72},
                                                        "s32": {"stockStatus": "High", "securePrice": 0.05}}]}}, {})]
        offs = rp.cpu_offers({"disk_gb": 50})
        gq = next((x for x in _Api.log if x["path"].endswith("/graphql")), {})
        ok(rp.cpu_source == "graphql" and [o["id"] for o in offs] == [CPU16] and offs[0]["usd_h"] == 0.72 and offs[0]["stock"] == ""
           and 'instanceId: \\"cpu3g-16-64\\"' in gq.get("body", "") and 'instanceId: \\"cpu3g-32-128\\"' in gq.get("body", "")
           and any("catalog:" in w and "403" in w for w in rp.cpu_why),
           f"a key without catalog:read (403) -> GraphQL cpuFlavors (cpu3g, instanceId flavor-vCPU-RAM); a null stock = unknown; an "
           f"implausible price ($0.05 for 32 vCPU) never believed ({[o['id'] for o in offs]} {rp.cpu_why})")
        _Api.plan[:] = [(403, rp_problem(403, "Forbidden", "no catalog:read"), {}),
                        (200, {"errors": [{"message": "Cannot query field \"cpuFlavors\" on type \"Query\"."}], "data": None}, {})]
        offs = rp.cpu_offers({"disk_gb": 50})
        ok(rp.cpu_source == "ceiling" and offs and all(o["price_source"] == "ceiling" and o["usd_h"] == round(CP.CPU_CEILING_USD_VCPU_H * o["vcpu"], 4)
                                                       and o["vcpu"] in (16, 32) and o["ram_gb"] == 4 * o["vcpu"] for o in offs)
           and {o["cpu_id"] for o in offs} == {"cpu3g", "cpu5g"} and len(rp.cpu_why) == 2,
           f"no price call works with the key: the marked CEILING (${CP.CPU_CEILING_USD_VCPU_H} a vCPU-hour, price_source ceiling), "
           f"the known general-purpose flavors ({[(o['id'], o['usd_h']) for o in offs]})")
        o32 = next(o for o in RPD.ceiling_offers(50) if o["id"] == CPU32)
        spec = dict(RP_SPEC)
        _Api.log.clear()
        _Api.plan.clear()
        bid = rp.create(o32, spec)
        body = json.loads(_Api.log[-1]["body"]) if _Api.log else {}
        want = {"name": spec["label"], "image": spec["image"], "cloud": "SECURE", "cpu": {"id": "cpu3g", "vcpuCount": 32}, "disk": 50,
                "ports": ["22/tcp"], "env": {"BOX_DEADLINE": "1999999999", "YTA_AUTHKEY_B64": "QUJD", "BOX_PROVIDER": "runpod"}}
        ok(bid == "pod123" and len(_Api.log) == 1 and _Api.log[0]["path"] == "/v2/pods" and body == want and "gpu" not in body
           and rp.create_body(o32, spec) == want,
           f"create (CPU): ONE POST /v2/pods with cpu {{id, vcpuCount}} INSTEAD of gpu - nothing else differs ({sorted(body)})")
        gbody = rp.create_body(CP.Offer(id="runpod:NVIDIA RTX A5000", provider="runpod", gpu="RTX A5000", gpu_id="NVIDIA RTX A5000"), spec)
        ok("cpu" not in gbody and gbody["gpu"]["id"] == "NVIDIA RTX A5000", "... and a GPU offer's body is the GPU one, no cpu key")
        _Api.plan[:] = [(400, rp_problem(400, "Bad Request", "this CPU flavor and data center combination could not be placed"), {})]
        e = None
        try:
            C._create(rp, o32, spec)
        except CP.NoCapacity as ex:
            e = ex
        ok(e is not None and getattr(e, "taken", False) and str(e).startswith("no free CPU 32 vCPU (Gen 3) at RunPod right now"),
           f"create (CPU) 400 'could not be placed' = no free box: taken, the next offer ({e})")
        _Api.plan[:] = [(200, rp_pod("pod7", "ytacloud-x", "RUNNING", runtime=rp_run(), cost=1.28, cpu={"id": "cpu3g", "vcpuCount": 32, "memory": 128}), {})]
        gb = rp.get("pod7")
        ok(gb.state == "running" and gb.ssh == ("1.2.3.4", 10341) and gb.usd_h == 1.28 and gb.get("vcpu") == 32 and gb.get("ram_gb") == 128,
           f"get (CPU pod): its real rate (cost), vcpuCount / memory and the direct 22/tcp read ({dict(gb)})")
    finally:
        _Api.plan.clear()
        srv.shutdown()

    # ---- the tester's switch: the quote lists the CPU box as an "or" line - NEVER the pick, even when it is cheaper AND faster
    with cpu_on():
        fresh(slug)
        reset_fake({"cpu_prices": {"cpu3g": 0.004, "cpu5g": 0.0042}})   # (32 vCPU at $0.13/h: below every GPU card)
        q = C.quote(slug)
        cpu = [o for o in q["offers"] if CP.offer_kind(o) == "cpu"]
        gpu = [o for o in q["offers"] if CP.offer_kind(o) == "gpu"]
        cheap = min(q["offers"], key=lambda o: o["usd"]) if q["offers"] else {}
        ok(cpu and gpu and q["pick"] == gpu[0]["id"] and CP.offer_kind(cheap) == "cpu" and all(o["id"] != q["pick"] for o in cpu)
           and cheap["usd"] < gpu[0]["usd"],
           f"tester: the CPU box is the cheapest in total here (the pick rule would take it), yet the pick stays a GPU card "
           f"({q['pick']}; or: {[(o['id'], o['usd']) for o in cpu]})")
        ok(sorted(o["vcpu"] for o in cpu) == [16, 32] and {o["cpu_id"] for o in cpu} == {"cpu3g"} and calls("cpu_offers"),
           f"... one 'or' line per size (16, 32), the cheapest flavor of each - never compute-optimised, never 8 / 64 "
           f"({[(o['id'], o['usd_h']) for o in cpu]})")
        ql = C.quote_lines(q)
        orl = [ln for ln in ql if ln.startswith("  or ")]
        ok(len(orl) == 2 and all("NO graphics card - it encodes on the processor" in ln and "never more than $" in ln for ln in orl)
           and not [ln for ln in ql if ln.startswith("* ") and "cpu3g" in ln] and "SAME size" in C.no_new_ask_line(q),
           f"... the CLI: 'or' lines saying no graphics card / the processor encodes, the pick's star on a GPU card, what starts "
           f"without a new ask names the same size ({orl[:1]})")
        v = API._offer_view(cpu[0])
        ok(v.get("kind") == "cpu" and v.get("price_source") == "catalog" and "kind" not in API._offer_view(gpu[0]),
           "... the page's offer view: kind cpu (+ its price source) on the CPU line only")
        reset_fake({"cpu_source": "ceiling"})
        q2 = C.quote(slug)
        cl = [ln for ln in C.quote_lines(q2) if ln.startswith("  or ")]
        ok(cl and all("at most - RunPod did not show this key the price: a CEILING" in ln for ln in cl),
           f"... a ceiling-priced line says so ({cl[:1]})")
        # no GPU card listed right now: only "or" lines, and still NO pick (never one of another kind)
        real_market = FK.MARKET
        FK.MARKET = []
        reset_fake()
        try:
            q3 = C.quote(slug)
            rc3, out3 = _main_out([slug, "quote"])
        finally:
            FK.MARKET = real_market
        ok(q3["offers"] and all(CP.offer_kind(o) == "cpu" for o in q3["offers"]) and q3["pick"] is None
           and rc3 == 0 and "no GPU box is free right now (no pick)" in out3 and "--offer None" not in out3,
           f"... no GPU card free: the CPU lines stay 'or' lines, the quote has NO pick, the CLI says so ({q3['pick']})")

    # ---- the estimate, the deadline, the part limit, the stall guard and the learned speed: libx264's figure
    f, nw = 1801, 7
    ok(abs(C.part_seconds(f, nw, 1.3, "cpu") - C.part_seconds(f, nw, 1.3, "gpu") - f * (C.ENCODE_X264_S * C.X264_MARGIN_X - C.ENCODE_S)) < 1e-6
       and C.encode_s("gpu") == C.ENCODE_S == 0.0175 and abs(C.encode_s("cpu") - 0.0247) < 1e-9
       and (C.ENCODE_X264_S, C.X264_MARGIN_X) == (0.019, 1.3),
       "the encode figure: NVENC 0.0175 s a frame, libx264 MEASURED 0.019 (the 32-vCPU box's slow part) x1.3 = 0.0247 on a box "
       "without a graphics card")
    og = CP.Offer(id="x", provider="runpod", gpu="RTX A5000", vcpu=32, ram_gb=128, usd_h=1.0, disk_usd_h=0.0)
    oc = CP.Offer(og, id=CPU32, kind="cpu", cpu_id="cpu3g", gpu="CPU 32 vCPU (Gen 3)")
    # (a fast upload: the render decides - at 2.7 GB over 20 Mbit/s the 18-min upload decides for both, the same minutes. 2026-11-28:
    # 20 Mbit/s is a MEASURED upload here - the default became a marked 5 Mbit/s estimate, section Q)
    f20 = {"up_runs": [{"mbps": 20.0}]}
    eg, ec = C.estimate(og, [1801] * 20, int(0.6e9), int(0.1e9), sp=f20), C.estimate(oc, [1801] * 20, int(0.6e9), int(0.1e9), sp=f20)
    eg2, ec2 = C.estimate(og, [1801] * 20, int(2.7e9), int(0.3e9), sp=f20), C.estimate(oc, [1801] * 20, int(2.7e9), int(0.3e9), sp=f20)
    ok(ec["min"] > eg["min"] and ec["cap_min"] > eg["cap_min"] and ec["jobs"] == 3 and ec["workers"] == 7 and ec2["min"] >= eg2["min"],
       f"the estimate of a CPU box (32 vCPU, 20 parts of 1801 frames, its render deciding): {ec['min']} min vs {eg['min']} on NVENC at "
       f"the same size - its deadline (cap) is longer too ({ec['cap_min']} vs {eg['cap_min']} min); an upload that decides: never less "
       f"({ec2['min']} vs {eg2['min']})")
    sp = {"cpu": {"cpu3g-32": {"x": 2.6}}, "gpu": {"CPU 32 vCPU (Gen 3)": {"x": 0.4}, "RTX A5000": {"x": 0.4}}, "up_runs": f20["up_runs"]}
    el = C.estimate(oc, [1801] * 20, int(2.7e9), int(0.3e9), sp=sp)
    ok(el["speed_measured"] and el["min"] > ec["min"] and C.speed_key(oc) == ("cpu", "cpu3g-32"),
       f"... its learned speed is read per flavor + size (cpu3g-32), never a GPU's entry of the same name ({el['min']} min)")
    env = C.cpu_box_env(oc, [60, 45, 30], sp={})
    want_limit = int(math.ceil(3 * C.part_seconds(60, C.box_workers(3, 32, 128), C.SERVER_X, "cpu") + 600))
    ok(env == {"BOX_VCPU": "32", "BOX_RAM_GB": "128", "BOX_KIND": "cpu", "BOX_PART_TIMEOUT_S": str(want_limit)},
       f"what the PC sends a CPU box: its real size (BOX_VCPU / BOX_RAM_GB), BOX_KIND, a part time limit from libx264's figure ({env})")
    grid = [(c_, r_) for c_ in (2, 4, 8, 16, 32, 64) for r_ in (4, 8, 16, 32, 64, 128, 256)]
    ok(C.box_part_videos(16, 64) == 30 and C.box_part_videos(32, 128) == 30 and C.box_part_videos(16, 32) == 11
       and all(RP.PART_VIDEOS_MIN <= C.box_part_videos(c_, r_) <= RP.PART_VIDEOS for c_, r_ in grid)
       and all(C.box_part_videos(c_, r_) <= C.box_part_videos(c_, r_ * 2) for c_, r_ in grid),
       f"the RAM's clip cap: 16 / 64 GB and 32 / 128 GB keep 30 clips a part; 16 vCPU / 32 GB would get 11; always "
       f"{RP.PART_VIDEOS_MIN}-{RP.PART_VIDEOS}, more RAM never fewer ({C.box_part_videos(16, 64)}, {C.box_part_videos(32, 128)}, "
       f"{C.box_part_videos(16, 32)})")
    real_bp, seen_bp = RP.build_parts, []
    RP.build_parts = lambda slug_, parts, env=None, report=True, videos=None: seen_bp.append(videos) or 0
    try:
        C._build(slug, 3, videos=11)
        C._build(slug, 3)
    finally:
        RP.build_parts = real_bp
    ok(seen_bp == [11, RP.PART_VIDEOS], f"... the build gets that cap (a GPU box: {RP.PART_VIDEOS}) ({seen_bp})")
    with cpu_on():
        fresh(slug)
        reset_fake()
        qq = C.quote(slug)
        qq["offers"].append(dict(next(o for o in qq["offers"] if o["id"] == CPU16), id="runpod:cpu3c-16", cpu_id="cpu3c", ram_gb=32))
        C._put(C.quote_path(slug), qq)
        ok(C.Run(slug, CPU16).part_videos() == 30 and C.Run(slug, "runpod:cpu3c-16").part_videos() == 11
           and C.Run(slug, qq["pick"]).part_videos() == RP.PART_VIDEOS and C.Run(slug).part_videos() == RP.PART_VIDEOS,
           "... a run's parts are cut to ITS box: the confirmed CPU offer's RAM, a GPU pick's cap as always")

    # ---- hello: "no NVENC" is accepted ONLY for a box without a graphics card
    class _Tp:
        def ctl(self, cmd, data=None, timeout=120):
            return {"booted": True, "selfkill": "ok", "nvenc": False, "vcpu": 4, "ram_gb": 8.0, "disk_free_gb": 200, "work": "/work"}
    real_tr, real_save = SSH.transport, C.Run.save
    SSH.transport = lambda box, runid: _Tp()
    C.Run.save = lambda self: None
    res = {}
    try:
        for kind in ("gpu", "cpu"):
            r = C.Run(slug)
            r.lg = {"runid": "abcd1234"}
            r.pk, r.todo = {"parts": {1: {"bytes": 1000}}}, [1]
            r.box = {"ssh": ["1.2.3.4", 22], "label": "x", "provider": "runpod", "gpu": "x", **({"kind": "cpu", "vcpu_offer": 32,
                                                                                                "ram_offer": 128.0} if kind == "cpu" else {})}
            try:
                r.hello()
                res[kind] = "ok"
            except C.BoxBad as e:
                res[kind] = str(e)
    finally:
        SSH.transport, C.Run.save = real_tr, real_save
    ok("NVENC" in res.get("gpu", "") and res.get("cpu") == "ok",
       f"hello(): a GPU box without NVENC is refused (deleted, the next offer), a box without a graphics card is fine ({res})")

    # ---- a whole run on the CPU box (the fake): no --gpu anywhere, its size sent, the box's own sizing, its learned speed
    with cpu_on():
        fresh(slug)
        reset_fake()
        try:
            os.remove(os.environ["YTA_CLOUD_SPEED_FILE"])
        except OSError:
            pass
        # (2026-11-28: a measured 20 Mbit/s upload - the old default this check was made with; the default is a 5 Mbit/s estimate
        # now, which widens the gap between the quote's forecast of an unbuilt edit and the run's own estimate of its real parts)
        C._put(os.environ["YTA_CLOUD_SPEED_FILE"], {"up_runs": [{"mbps": 20.0}]})
        q = C.quote(slug)
        o32 = next((o for o in q["offers"] if o["id"] == CPU32), None) or {}
        o0 = len(OUT.getvalue())
        r = do_run(slug, quote=False, offer_id=CPU32)
        out = OUT.getvalue()[o0:]
        boxes = list(FK.registry()["boxes"].values())
        b0 = boxes[0] if boxes else {}
        rn = FK.renders()
        ev = ""
        try:
            ev = open(os.path.join(b0.get("work", ""), "events.log"), encoding="utf-8").read()
        except OSError:
            pass
        ok(r is True and st(slug).get("state") == "done" and len(boxes) == 1 and b0.get("by") == "pc",
           f"a run on the CPU box (fake): done, ONE box, deleted by the PC ({st(slug).get('state')}: {st(slug).get('error')})")
        ok(b0.get("kind") == "cpu" and b0.get("body", {}).get("cpu") == {"id": "cpu3g", "vcpuCount": 32} and "gpu" not in b0.get("body", {}),
           f"... its create body: cpu {{id cpu3g, vcpuCount 32}}, no gpu ({b0.get('body', {}).get('cpu')})")
        ok(len(rn) == 3 and not any(x[3] for x in rn) and "no NVENC" in ev and "32 vCPU, 128 GB -> 3 part(s) at a time" in ev,
           f"... every part rendered WITHOUT --gpu (libx264), the box sized itself from BOX_VCPU / BOX_RAM_GB: 3 parts at once "
           f"({[x[3] for x in rn]}; {[l_ for l_ in ev.splitlines() if 'worker:' in l_][:1]})")
        envb = b0.get("env_box") or {}
        ok(envb.get("BOX_VCPU") == "32" and envb.get("BOX_RAM_GB") == "128" and envb.get("BOX_KIND") == "cpu"
           and int(envb.get("BOX_PART_TIMEOUT_S") or 0) == want_limit,
           f"... the create's env: BOX_VCPU 32, BOX_RAM_GB 128, BOX_KIND cpu, the libx264 part limit ({envb})")
        lg = C.ledger(slug)
        bx = lg.get("box") or {}
        hist = (lg.get("history") or [{}])[-1]
        ok(bx.get("kind") == "cpu" and bx.get("vcpu_offer") == 32 and hist.get("kind") == "cpu" and hist.get("speed") == "cpu3g-32"
           and "no graphics card - it encodes on the processor" in out and "NVENC ok" not in out,
           f"... the ledger knows the box's kind + size; 'box ready' says no graphics card ({[l_ for l_ in out.splitlines() if 'box ready' in l_][:1]})")
        cap = C.parse_label(bx.get("label"))
        dl_min = (cap[2] - float(bx.get("created") or 0)) / 60 if cap else 0
        ok(cap and abs(dl_min - o32.get("cap_min", -99)) <= 1.5,
           f"... its deadline (the label's) is the CPU estimate's cap: {dl_min:.1f} min vs {o32.get('cap_min')} min quoted")
        spd = C._speed()
        ok("cpu3g-32" in (spd.get("cpu") or {}) and not [k for k in (spd.get("gpu") or {}) if "CPU" in k],
           f"... its learned speed went under cpu / cpu3g-32, never under a GPU's name ({sorted(spd)})")
        # a fallback box: the SAME kind and size - a taken cpu3g-32 rents cpu5g-32 (never a 16, never a GPU card)
        fresh(slug)
        reset_fake({"create": ["500_noinst"], "cpu_prices": {"cpu3g": 0.04, "cpu5g": 0.042}})
        q = C.quote(slug)
        oo = [o["id"] for o in C.Run(slug, CPU32).offers_to_try()]
        ok(oo == [CPU32, "runpod:cpu5g-32"], f"a CPU run's fallbacks: the same size only, never a GPU card or a 16 ({oo})")
        r = do_run(slug, quote=False, offer_id=CPU32)
        boxes = list(FK.registry()["boxes"].values())
        ok(r is True and len(boxes) == 1 and (boxes[0].get("body") or {}).get("cpu") == {"id": "cpu5g", "vcpuCount": 32},
           f"... cpu3g-32 taken -> cpu5g-32 rented (the same size), done ({[(b_.get('body') or {}).get('cpu') for b_ in boxes]})")
        # a GPU run with the switch on: never a CPU box, and never a CPU price call
        fresh(slug)
        reset_fake({"cpu_prices": {"cpu3g": 0.001}})
        q = C.quote(slug)
        n0 = len(calls("cpu_offers"))
        oo = C.Run(slug, q["pick"]).offers_to_try()
        ok(oo and all(CP.offer_kind(o) == "gpu" for o in oo) and len(calls("cpu_offers")) == n0,
           f"a GPU run's fallbacks: GPU cards only, and it never asks for CPU prices ({[o['id'] for o in oo]})")

        # ---- the price ceiling holds: a box that bills more than the ceiling + 10 % is deleted at once, nothing rendered
        fresh(slug)
        try:                                               # (no learned speed: the fallback run above taught cpu5g-32 one - the
            os.remove(os.environ["YTA_CLOUD_SPEED_FILE"])  # quote's 32-vCPU line would be that flavor's, a load-slowed first run
        except OSError:                                    # left cpu3g-32 none)
            pass
        reset_fake({"cpu_source": "ceiling", "bill_usd_h": [5.0, 5.0, 5.0]})
        q = C.quote(slug)
        oc = next(o for o in q["offers"] if o["id"] == CPU32)
        o0 = len(OUT.getvalue())
        r = do_run(slug, quote=False, offer_id=CPU32)
        out = OUT.getvalue()[o0:]
        ok(r is False and not FK.renders() and not live_boxes() and "RunPod bills $5.00/h for it" in out
           and all(b_.get("by") == "pc" for b_ in FK.registry()["boxes"].values()) and oc["price_source"] == "ceiling",
           f"the ceiling holds: a box billing $5.00/h against a ${oc['usd_h']:.2f}/h ceiling is deleted at once - nothing uploaded or "
           f"rendered ({str(st(slug).get('error'))[:120]})")
        fresh(slug)
        reset_fake({"cpu_source": "ceiling", "bill_usd_h": [round(oc["usd_h"] * 1.05, 4)] * 3})
        C.quote(slug)
        o0 = len(OUT.getvalue())
        r = do_run(slug, quote=False, offer_id=CPU32)
        out = OUT.getvalue()[o0:]
        ok(r is False and not FK.renders() and not live_boxes() and "it was rented at (its deadline was set with that price" in out,
           f"... also 5 % above the price it was rented at (inside the yes + 10 %): its deadline was set with the lower price, so it is "
           f"deleted at once too ({str(st(slug).get('error'))[:100]})")
        fresh(slug)
        reset_fake({"cpu_source": "ceiling", "bill_usd_h": [1.0]})
        q = C.quote(slug)
        o0 = len(OUT.getvalue())
        r = do_run(slug, quote=False, offer_id=CPU32)
        out = OUT.getvalue()[o0:]
        bx = C.ledger(slug).get("box") or {}
        ok(r is True and "RunPod bills $1.00/h for this box (quoted $1.92/h)" in out and abs(float(bx.get("usd_h") or 0) - 1.0) < 0.01
           and bx.get("real_usd_h") == 1.0,
           f"... a box billing LESS than its ceiling: the run counts the real rate ({bx.get('usd_h')}), its deadline unchanged")

    # ---- the page (node): the CPU line is an "or" button (never the main one), its confirm box says it has no graphics card
    page = _read("app", "static", "index.html")
    node = shutil.which("node")
    cuts = [(page.find("function clUsd("), page.find("function clPaint(")), (page.find("async function clGo("), page.find("async function clStop("))]
    if ok(bool(node) and all(0 <= a_ < b_ for a_, b_ in cuts), "node + the page's offer / confirm scripts found"):
        srcf, harness = os.path.join(TMP, "m_page.js"), os.path.join(TMP, "m_run.js")
        with open(srcf, "w", encoding="utf-8") as fh:
            fh.write("\n".join(page[a_:b_] for a_, b_ in cuts))
        gq = {"id": "runpod:NVIDIA RTX A5000", "provider": "runpod", "gpu": "RTX A5000", "vcpu": 8, "ram_gb": 24, "usd_h": 0.27, "min": 30,
              "usd": 0.2, "worst_usd": 1.1, "cap_min": 90, "up_gb": 1, "up_min": 5, "up_measured": False}
        cq = dict(gq, id=CPU32, gpu="CPU 32 vCPU (Gen 3)", vcpu=32, ram_gb=128, usd_h=1.92, kind="cpu", price_source="ceiling")
        with open(harness, "w", encoding="utf-8") as fh:
            fh.write(r"""
const fs = require("fs");
global.t = (k, p) => k + (p ? JSON.stringify(p) : ""); global.th = global.t; global.esc = s => String(s);
global.I18N = {money: x => "$" + Number(x).toFixed(2), num: x => String(x)};
global.CL = {}; global.CL_BUSY = ["building"]; global.clPaint = () => {}; global.clFetch = () => {}; global.say = () => {};
const asked = [];
global.ask = async txt => { asked.push(txt); return false; };
global.fetch = async () => ({json: async () => ({})});
eval(fs.readFileSync(process.argv[2], "utf8"));
const G = JSON.parse(process.argv[3]), P = JSON.parse(process.argv[4]);
(async () => {
  const both = clOffers({keys: [{set: true}], quote: {offers: [G, P], pick: G.id}}, false);
  const only = clOffers({keys: [{set: true}], quote: {offers: [P], pick: null}}, false);
  CL.s1 = {quote: {offers: [G, P]}};
  await clGo("s1", P.id); await clGo("s1", G.id);
  console.log(JSON.stringify({both, only, asked}));
})().catch(e => console.log(JSON.stringify({err: String(e && e.stack || e)})));
""")
        pr = subprocess.run([node, harness, srcf, json.dumps(gq), json.dumps(cq)], capture_output=True, text=True, encoding="utf-8",
                            errors="replace", timeout=60)
        try:
            R = json.loads(pr.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            R = {"err": (pr.stdout + pr.stderr)[-300:]}
        both, only, asked = R.get("both") or "", R.get("only") or "", R.get("asked") or ["", ""]
        prim = re.search(r'class="primary"[^>]*data-off="([^"]+)"', both)
        ok(prim and prim.group(1) == gq["id"] and both.count("idx.cl.alt_cpu") == 1 and both.find("idx.cl.alt_cpu") > both.find('class="primary"'),
           f"the page (node): the GPU card is the main button, the CPU box an 'or' button after it {R.get('err', '')[:200]}")
        ok('class="primary"' not in only and "idx.cl.no_offer" in only and "idx.cl.alt_cpu" in only,
           "... no GPU card free: 'no GPU box free' + the CPU box as an 'or' button - never the main one")
        a_cpu, a_gpu = (asked + ["", ""])[:2]
        ok(a_cpu.startswith("idx.cl.ask_cpu{") and "\nidx.cl.ask_slack_cpu{" in a_cpu and "\nidx.cl.ask_cpu_ceiling{" in a_cpu
           and "idx.cl.ask{" not in a_cpu and "idx.cl.ask_slack{" not in a_cpu and '"vcpu":"32"' in a_cpu
           and a_gpu.startswith("idx.cl.ask{") and "idx.cl.ask_cpu" not in a_gpu and "\nidx.cl.ask_slack{" in a_gpu,
           f"... its confirm box: no graphics card - it encodes on the processor, a fallback of the same size, the ceiling line; the "
           f"GPU card's box unchanged ({a_cpu[:60]!r})")
    langs = {c_: json.loads(_read("app", "static", "i18n", c_ + ".json") or "{}") for c_ in ("en", "de", "es", "pt-BR", "fr", "nl", "ar")}
    new = ("idx.cl.alt_cpu", "idx.cl.ask_cpu", "idx.cl.ask_slack_cpu", "idx.cl.ask_cpu_ceiling")
    ph = lambda s_: sorted(set(re.findall(r"\{(\w+)\}", s_)))   # noqa: E731
    bad = [f"{c_}:{k}" for c_, d in langs.items() for k in new if not d.get(k) or ph(d[k]) != ph(langs["en"][k])]
    ok(not bad and "it encodes on the processor" in langs["en"]["idx.cl.ask_cpu"] and "No graphics card" in langs["en"]["idx.cl.ask_cpu"],
       f"the 4 CPU texts in all 7 languages with the same placeholders; en: 'No graphics card - it encodes on the processor' {bad}")

    # ---- the probe tool (tester only): stubs, no network, no money
    import importlib.util
    spec_ = importlib.util.spec_from_file_location("cloud_cpu_probe_m", os.path.join(ROOT, "tools", "cloud_cpu_probe.py"))
    PB = importlib.util.module_from_spec(spec_)
    spec_.loader.exec_module(PB)
    for k_, v_ in (("POLL_S", 0.05), ("SELF_DELETE_S", 1.0), ("NO_PORT_S", 1.0), ("READY_S", 10), ("SSH_UP_S", 1.0), ("BOOT_S", 1.0),
                   ("FIND_WAIT_S", 0.3), ("MARGIN_S", 0)):
        setattr(PB, k_, v_)
    led = os.path.join(TMP, "m_ledger.json")
    with cpu_on(False):
        pv = _ProbeProv(led)
        old_t = os.environ.get("YTA_CLOUD_CPU_TEST")
        os.environ["YTA_CLOUD_CPU_TEST"] = "1"            # (round 1's switch: it opens nothing any more)
        try:
            rc, row = PB.probe(pv, led, ssh_cls=_probe_ssh(pv, []))
            rc2 = PB.main(["--ledger", led])
            rc3 = PB.main(["--gpu", "pick", "--ledger", led])
        finally:
            if old_t is None:
                os.environ.pop("YTA_CLOUD_CPU_TEST", None)
            else:
                os.environ["YTA_CLOUD_CPU_TEST"] = old_t
        ok(rc == 1 and rc2 == 1 and rc3 == 1 and row is None and not pv.calls and not os.path.exists(led) and PB.SWITCH == "YTA_CLOUD_CPU_UNLOCK",
           "the probe refuses without YTA_CLOUD_CPU_UNLOCK=1 (round 1's YTA_CLOUD_CPU_TEST=1 set: refused too, both modes): no "
           "provider call, no ledger row, no pod")
    with cpu_on():
        ok(PB.main([]) == 2, "... --ledger is required (a row before every pod)")
        PB.write_ledger(led, [{"pod_id": "old1", "kind": "gpu", "offer": "x", "usd_per_h": 1, "created_utc": "", "deleted_utc": "",
                               "est_cost_usd": 5.99}])
        pv = _ProbeProv(led)
        rc, row = PB.probe(pv, led, budget=6.0, ssh_cls=_probe_ssh(pv, []))
        ok(rc == 1 and not [c_ for c_ in pv.calls if c_[0] == "create"] and len(PB.read_ledger(led)) == 1,
           "... refused when the ledger's rows ($5.99) + this pod's worst case pass $6.00: no create, the ledger unchanged")
        os.remove(led)
        pv, seen = _ProbeProv(led), []
        t0 = time.time()
        o0 = len(OUT.getvalue())
        rc, row = PB.probe(pv, led, ssh_cls=_probe_ssh(pv, seen))
        out = OUT.getvalue()[o0:]
        rb = pv.row_before or {}
        worst = round((float(rb.get("usd_per_h") or 0) + float(rb.get("disk_usd_per_h") or 0)) * 10 / 60, 4)
        ok(rb and rb.get("pod_id") is None and rb.get("kind") == "cpu" and rb.get("deleted_utc") is None and rb.get("disk_usd_per_h")
           and abs(float(rb.get("est_cost_usd") or -1) - worst) < 1e-6 and rb.get("offer") == "runpod:cpu3g-2",
           f"the probe: its ledger row is written BEFORE the create call, at the worst case ((rate + its disk) x 10 min) ({rb})")
        ok(pv.body and pv.body.get("cpu") == {"id": "cpu3g", "vcpuCount": 2} and "gpu" not in pv.body and pv.body.get("image") == C.IMAGE
           and int(pv.env.get("BOX_DEADLINE") or 0) <= t0 + 600 + 5 and pv.env.get("BOX_KIND") == "cpu",
           f"... ONE smallest general-purpose pod (cpu3g, 2 vCPU), the studio's image, a hard 10-min deadline ({pv.body and pv.body.get('cpu')})")
        ok(("run", PB.CMD + "; " + PB.EXTRA) in seen and ("ctl", "hello") in seen and ("ctl", "bye") in seen
           and "UNKNOWN 1 (a direct TCP port for our ssh): YES" in out and "UNKNOWN 2 (the pod key's self-delete): YES" in out,
           "... it runs 'nproc; free -g; ffmpeg -version | head -1' over the studio's ssh, the box's hello, then bye: the pod deleted "
           "itself")
        led_rows = PB.read_ledger(led)
        ok(rc == 0 and row and row.get("pod_id") == "pp1" and row.get("deleted_utc") and row.get("deleted_by") == "itself"
           and 0 <= float(row.get("est_cost_usd")) < worst and led_rows[-1] == row and not [c_ for c_ in pv.calls if c_[0] == "destroy"]
           and "NONE of the probe's pods remain" in out and '"pod_id": "pp1"' in out and "SECRETHOSTKEY" not in out,
           f"... the row updated (pod id, deleted, its real cost), the account's pods listed - none of the probe's left; the pod's env "
           f"never printed ({row})")
        ok(pv.other.id not in [c_[1] for c_ in pv.calls if c_[0] == "destroy"] and pv.pods["pp1"]["state"] == "gone",
           "... a pod that is not the probe's is never touched")
        os.remove(led)
        pv = _ProbeProv(led, self_delete=False)
        o0 = len(OUT.getvalue())
        rc, row = PB.probe(pv, led, ssh_cls=_probe_ssh(pv, []))
        out = OUT.getvalue()[o0:]
        ok(rc == 0 and ("destroy", "pp1") in pv.calls and row.get("deleted_by") == "the probe" and "UNKNOWN 2 (the pod key's "
           "self-delete): NO" in out and pv.pods["pp1"]["state"] == "gone",
           "... the self-delete did not land: the probe deletes the pod itself (verified) and says NO")
        os.remove(led)
        pv = _ProbeProv(led)
        rc, row = PB.probe(pv, led, ssh_cls=_probe_ssh(pv, [], fail=True))
        ok(("destroy", "pp1") in pv.calls and pv.pods["pp1"]["state"] == "gone" and row.get("deleted_utc"),
           "... no ssh to the box: the pod is still deleted (finally), the row closed")
        os.remove(led)
        pv = _ProbeProv(led, kbi=True)
        rc, row = PB.probe(pv, led, ssh_cls=_probe_ssh(pv, []))
        ok(rc == 1 and ("destroy", "pp1") in pv.calls and pv.pods["pp1"]["state"] == "gone" and (row or {}).get("pod_id") == "pp1",
           "... a Ctrl+C while the create call is in flight: the pod it made is found by its label and deleted")
        os.remove(led)
        pv = _ProbeProv(led, cost=60.0, live_s=0.12)        # (2026-11-23: a pod deleted within 60 ms booked 60 $/h x ~0 min = the
        rc, row = PB.probe(pv, led, budget=6.0, ssh_cls=_probe_ssh(pv, []))   # rounded-up 0.001 - the check below failed on a fast run)
        ok(("destroy", "pp1") in pv.calls and not [x for x in pv.calls if x[0] == "create" and x[1] != "pp1"]
           and float((row or {}).get("usd_per_h") or 0) == 60.0
           and float((row or {}).get("est_cost_usd") or 0) >= 60.0 * max(0.0, float((row or {}).get("minutes") or 0) - 0.005) / 60 - 1e-6
           and float((row or {}).get("est_cost_usd") or 0) > 0.001,     # (the row's minutes are rounded to 0.01; the quoted rate: 0.001)
           f"... a pod whose REAL rate's worst case passes the budget is deleted at once (nothing else run), its cost booked at the "
           f"real rate ({(row or {}).get('est_cost_usd')} for {(row or {}).get('minutes')} min)")
    try:
        os.remove(led)
    except OSError:
        pass
    _m_round2(slug, led)                                  # (round 2, 2026-11-23: the build's 5 items)


# ================================================================== Q: the GPU box's size + the upload in the quote (2026-11-28)
def _q_offer(gpu, gid, v, r, usd, **kw):
    """a RunPod GPU offer as a quote row starts (the fake market's shape: its own size, size "offer" - or kw size="floor")"""
    return CP.Offer(dict(id=f"runpod:{gid}", provider="runpod", gpu=gpu, gpu_id=gid, vcpu=v, ram_gb=r, usd_h=usd, disk_usd_h=0.005,
                         inet_up_usd_gb=0.0, inet_down_usd_gb=0.0, stock="High", min_vcpu=CP.MIN_VCPU, min_ram_gb=CP.MIN_RAM_GB,
                         size="offer"), **kw)


def _q_wide(gpu, gid, usd):
    return CP.Offer(id=f"runpod:{gid}{CP.WIDE_TAG}", provider="runpod", gpu=f"{gpu} ({CP.WIDE_VCPU}+ vCPU)", gpu_id=gid,
                    vcpu=CP.WIDE_VCPU, ram_gb=CP.WIDE_RAM_GB, min_vcpu=CP.WIDE_VCPU, min_ram_gb=CP.WIDE_RAM_GB, size="floor", wide=True,
                    usd_h=usd, disk_usd_h=0.005, inet_up_usd_gb=0.0, inet_down_usd_gb=0.0, stock="High")


def test_q():
    if not section("Q", "the GPU box's size + the upload in the quote (findings 2 + 3 of the Cloud render test, video-time item 11): "
                        "no BOX_VCPU / BOX_RAM_GB (the box sizes itself - the quote plans its own rule), the share read over ssh in "
                        "ONE line, every card its own minutes, the 16+ vCPU 'or' line (LOCKED - the tester's switch), the measured "
                        "upload"):
        return
    import math
    secret = "PODKEYmarkerQ5b2e8d1"                      # a pod-scoped key planted in a fake box's /proc/1/environ: never on the PC
    a40, l40 = _q_offer("A40", "NVIDIA A40", 9, 50, 0.59), _q_offer("L40S", "NVIDIA L40S", 32, 125, 1.09)
    flo = _q_offer("A40", "NVIDIA A40", 8, 24, 0.59, size="floor")
    # ---- 1. the size each GPU offer's box sizes itself with (pod_size) - its create sends NOTHING (gpu_box_env: the release check)
    (ea, pa), (el, pl), (ef, pf) = C.gpu_box_env(a40, {}), C.gpu_box_env(l40, {}), C.gpu_box_env(flo, {})
    ok(ea == el == ef == {} and CP.SHARE_PCT == 85 and not hasattr(C, "RAM_PCT") and C.HOST_THREADS == 96
       and (pa["box_vcpu"], pa["box_ram_gb"], pl["box_ram_gb"], pf["box_ram_gb"]) == (96, 46.6, 116.4, 22.4)
       and (pa["src"], pl["src"], pf["src"]) == ("offer", "offer", "floor")
       and C.size_words(pa) == ("no BOX_VCPU / BOX_RAM_GB sent - the box sizes itself (the pinned image's rule: the host's threads and "
                                "its memory.max of 46.6 GiB - the 9 vCPU / 50 GB its price list gives)")
       and "RunPod's 8 vCPU / 24 GB minimum the create asks for - this card's own size is not known before its first pod here"
           in C.size_words(pf),
       f"no RunPod GPU create sends BOX_VCPU / BOX_RAM_GB (the release check: a box shrunk to 85 % of its pod rendered slower than "
       f"its own sizing): the quote plans the pinned image's rule on the host's threads (at least 96) and the pod's GB as its "
       f"memory.max - an A40-like 50 GB -> 46.6 GiB, an L40S-like 125 -> 116.4, RunPod's floor 24 -> 22.4 - and the words say so "
       f"({ea} {el} {ef})")
    sp1 = {"cards": {"runpod:A40": [{"vcpu": 9, "ram_gb": 50, "quota": 7.65}]}}
    p1 = C.pod_size(flo, sp1)
    p2 = C.pod_size(l40, {"cards": {"runpod:L40S": [{"vcpu": 16, "ram_gb": 94}, {"vcpu": 32, "ram_gb": 125, "quota": 27.2}]}})
    p3 = C.pod_size(l40, {"cards": {"runpod:L40S": [{"vcpu": 32, "quota": 13.6}]}})
    p4 = C.pod_size(_q_offer("L40S", "NVIDIA L40S", 8, 24, 1.09, size="floor"),
                    {"cards": {"runpod:L40S": [{"vcpu": 16}, {"vcpu": 32}, {"vcpu": 32}, {"vcpu": 32}]}})
    p5 = C.pod_size(flo, {"cards": {"vast:A40": [{"vcpu": 4}], "runpod:A40": "garbage"}})
    ev_, pv_ = C.gpu_box_env(CP.Offer(a40, id="vast:1", provider="vast", vcpu=16, ram_gb=64), sp1)
    ok((p1["vcpu"], p1["ram_gb"], p1["box_ram_gb"], p1["src"], p1["quota"]) == (9, 50.0, 46.6, "learned", 7.65)
       and (p2["vcpu"], p2["ram_gb"], p2["box_ram_gb"]) == (16, 94.0, 87.5) and (p3["vcpu"], p3["quota"]) == (32, 13.6)
       and (p4["vcpu"], p4["src"]) == (32, "learned") and (p5["vcpu"], p5["src"]) == (8, "floor") and ev_ == {}
       and (pv_["box_vcpu"], pv_["box_ram_gb"]) == (16, 16 * 4.0) and "this PC's last pods of this card had" in C.size_words(p1)
       and "its real share: the 7.65-vCPU quota one of them got" in C.size_words(p1),
       f"learned per card: a floor offer of a card whose last pod had 9 vCPU / 50 GB (quota 7.65) -> planned on 46.6 GiB, the quota "
       f"named; the smaller of the list's size and this PC's last pods of that card (one L40S pod of 16 / 94 -> 16 / 94); the last 3 "
       f"pods only (an old 16 aged out -> 32: an observation, not a bound - the list's size and the floor are the lower bounds); "
       f"another provider's or a damaged record never counts; a Vast.ai offer: no env, its own share (as before) "
       f"({p1['vcpu']}, {p2['vcpu']}, {p3['vcpu']}, {p4['vcpu']}, {p5['vcpu']}, {pv_['box_vcpu']})")

    # ---- 2. every card its own parts at once / Chrome workers / minutes (a measured fast upload: the render decides)
    fast, frames = {"up_runs": [{"mbps": 100.0}]}, [1801] * 20
    qa = C.estimate(a40, frames, int(2.7e9), int(0.15e9), sp=fast)
    ql = C.estimate(l40, frames, int(2.7e9), int(0.15e9), sp=fast)
    q2 = C.estimate(l40, [1801] * 2, int(0.3e9), int(0.15e9), sp=fast)
    nwa, nwl = C.box_workers(3, 96, 46.6), C.box_workers(3, 96, 116.4)
    # (2026-12-02, the fallback's review: its 3 x 4 = 12 Chrome workers share the A40's 7.65-vCPU share, which feeds 4 at SERVER_X
    # - share_workers: a box sized to it runs 1 part x 4 - so each is timed 3 x slower; the L40S-like 32 vCPU: 27.2 feed 18 of its 24)
    want_a = (C.BOOT_MIN + 1 + max(2.7e9 * 8 / 100e6 / 60, 0.15e9 * 8 / 100e6 / 60 + C.part_seconds(1801, nwa, C.SERVER_X * 3) * 7 / 60)
              + 1801 * C.BYTES_PER_FRAME * 8 / (C.DOWN_MBPS_DEFAULT * 1e6) / 60 + 0.5)
    qa2 = C.estimate(a40, [1801] * 2, int(0.3e9), int(0.15e9), sp=fast)
    ok((qa["jobs"], qa["workers"], qa["box_vcpu"], qa["box_ram_gb"]) == (3, nwa, 96, 46.6) and nwa == 4
       and (ql["jobs"], ql["workers"], ql["box_vcpu"]) == (3, nwl, 96) and nwl == 8 and abs(qa["min"] - want_a) < 0.11
       and (qa["share_vcpu"], qa["load"], ql["share_vcpu"], ql["load"]) == (7.65, 3.0, 27.2, 1.33)
       and C.share_workers(7.65, 46.6) == 4 and C.share_workers(27.2, 116.4) == 18 and C.share_load(None, 46.6, 3, 4) == 1.0
       and ql["min"] < qa["min"] and (q2["jobs"], q2["workers"]) == (2, 8) and (qa2["jobs"], qa2["workers"], qa2["load"]) == (2, 7, 3.5),
       f"each card its own minutes from what its box really runs, timed on its CPU share (a 20-min video, 20 parts, a measured fast "
       f"upload): the A40-like box 3 parts at once x {nwa} workers on its {qa['share_vcpu']} vCPU (3 x what they feed) = "
       f"{qa['min']} min, the L40S-like 3 at once x {nwl} on {ql['share_vcpu']} ({ql['load']} x) = {ql['min']} min; a 2-part video "
       f"on the A40: 2 at once x {qa2['workers']} (fewer parts than it could run = more workers each - the box's own rule)")
    # ---- 3. the upload: measured here (the slowest of the last runs) or a marked estimate - never 20 Mbit/s, never faster than measured
    u0 = C.upload_speed({})
    e0 = C.estimate(a40, frames, int(2.7e9), int(0.15e9), sp={})
    e6 = C.estimate(a40, frames, int(2.7e9), int(0.15e9), sp={"up_runs": [{"mbps": 6.0, "mb": 2700, "s": 3600}]})
    ok(u0 == (C.UP_MBPS_DEFAULT, False, 0) and C.UP_MBPS_DEFAULT <= 6 and C.UP_MBPS_DEFAULT != 20 and not e0["up_measured"]
       and e0["up_mbps"] == C.UP_MBPS_DEFAULT and e6["up_measured"] and e6["up_mbps"] == 6.0
       and abs(e6["up_min"] - 2.7e9 * 8 / 6e6 / 60) < 0.1 and e6["min"] >= e6["up_min"],
       f"no history: the upload is a marked estimate of {C.UP_MBPS_DEFAULT:g} Mbit/s (never the old assumed 20); a measured 6 Mbit/s "
       f"times 2.7 GB at {e6['up_min']} min, never less")
    ln6 = C.quote_lines({"offers": [dict(a40, **e6)], "pick": a40["id"]})
    ln0 = C.quote_lines({"offers": [dict(a40, **e0)], "pick": a40["id"]})
    up6, up0 = [x for x in ln6 if x.startswith("  upload: ")], [x for x in ln0 if x.startswith("  upload: ")]
    ok(up6 == ["  upload: 6 Mbit/s - measured on this PC's cloud render (its last one: the quote never times the upload faster)"]
       and len(up0) == 1 and "ESTIMATED" in up0[0] and f" {C.UP_MBPS_DEFAULT:g} Mbit/s" in up0[0] and "20 Mbit" not in "\n".join(ln0 + ln6)
       and "at 6 Mbit/s)" in ln6[0] and "Mbit/s, estimated)" in ln0[0]
       and "3 parts at once x 4 Chrome workers - the box sizes itself on the 9 vCPU its price list gives, timed on its 7.65-vCPU "
           "share, about " in ln6[0],
       f"... ONE plain line names the speed used - measured / ESTIMATED - and each offer line its box ({up6[:1]} {up0[:1]})")
    # (2026-12-02, review r3: a measured figure under 0.05 rounded to 0.0 - falsy - and the upload line named the 5 Mbit/s estimate
    # as measured while its offer line said "at 0 Mbit/s")
    e004 = C.estimate(a40, frames, int(2.7e9), int(0.15e9), sp={"up_runs": [{"mbps": 0.04, "mb": 1.0, "s": 200}]})
    ln004 = C.quote_lines({"offers": [dict(a40, **e004)], "pick": a40["id"]})
    up004 = [x for x in ln004 if x.startswith("  upload: ")]
    ok(e004["up_mbps"] == 0.04 and e004["up_measured"]
       and up004 == ["  upload: 0.04 Mbit/s - measured on this PC's cloud render (its last one: the quote never times the upload faster)"]
       and "at 0.04 Mbit/s)" in ln004[0] and f" {C.UP_MBPS_DEFAULT:g} Mbit/s" not in "\n".join(ln004)
       and C.upload_words({"up_measured": True, "up_runs": 1}).startswith(f"upload: {C.UP_MBPS_DEFAULT:g} Mbit/s"),
       f"a measured 0.04 Mbit/s is named as it is in BOTH lines - the upload line and its offer's (never 0, never the "
       f"{C.UP_MBPS_DEFAULT:g} Mbit/s estimate called measured) ({up004} {ln004[:1]})")
    runs7 = [{"mbps": m} for m in (3.0, 9.0, 6.1, 12.0, 7.0, 8.0, 30.0)]
    ok(C.upload_speed({"up_runs": runs7}) == (6.1, True, 5) and C.upload_speed({"up_mbps": 37.5}) == (37.5, True, 1)
       and C.upload_speed({"up_runs": "x", "up_mbps": "fast"}) == (C.UP_MBPS_DEFAULT, False, 0)
       and C.upload_speed({"up_runs": [{"mbps": float("nan")}, {"mbps": True}, "x"]})[1] is False
       and C.upload_speed({"up_runs": [{"mbps": 0.001}]}) == (0.01, True, 1) and C.upload_speed({"up_mbps": 0.004}) == (0.01, True, 1)
       and C.estimate(a40, frames, int(2.7e9), int(0.15e9), sp={"up_runs": [{"mbps": 0.001}]})["up_min"] > 1e4,
       "the quote's upload = the SLOWEST of the last 5 measured runs (an old slow one ages out); a speed file from before (its running "
       "mean) counts as measured; damage -> the marked estimate; a hand-edited 0.001 reads 0.01, never 0 (every time divides by it)")
    spf = C.SPEED_FILE
    keep = C._j(spf, None, whole=True)
    try:
        C._put(spf, {"up_mbps": 9.0})                    # (a speed file from before 2026-11-28: its running mean only)
        C.remember_speed(up_mbps=6.0, up_bytes=2.7e9, up_s=3600)
        d1 = C._speed()
        C.remember_speed(up_mbps=12.0, up_bytes=1e9, up_s=667)
        d2 = C._speed()
    finally:
        C._put(spf, keep if isinstance(keep, dict) else {})
    r1 = (d1.get("up_runs") or [{}, {}])
    ok([r_.get("mbps") for r_ in r1] == [9.0, 6.0] and d1.get("up_mbps") == 6.0 and r1[-1].get("mb") == 2700.0 and r1[-1].get("s") == 3600.0
       and d2.get("up_mbps") == 6.0 and [r_.get("mbps") for r_ in d2.get("up_runs") or []] == [9.0, 6.0, 12.0],
       f"remember_speed keeps each run's upload (Mbit/s, MB, seconds - never averaged away), the older mean as one run; the figure "
       f"the quote uses = the slowest ({d1.get('up_runs')})")
    # the measurement itself (Run.uploader): the seconds of the parts that SENT bytes - a resume's parts whose files are all on the
    # box already (each still an ssh submit) never read as a slower line (the quote keeps the slowest of the last runs)

    class _UpTp:
        sent = 0

        def put(self, pairs, partial=None, work=None, timeout=None):
            time.sleep(1.3)                                # (30 MB in 1.3 s)
            self.sent += 30_000_000
            return 30_000_000
    shq = {k_: "%064x" % k_ for k_ in range(1, 6)}
    ru = C.Run("_cloudst_qu")
    ru.tp, ru.todo, ru.box, ru.save = _UpTp(), [1, 2, 3, 4, 5], {"id": "bxq", "work": "/work"}, (lambda: None)
    ru.pk = {"parts": {k_: {"files": [(f"c{k_}.mp4", shq[k_], 30_000_000)], "frames": 60} for k_ in ru.todo},
             "unique": {shq[k_]: (os.path.join(TMP, "q_up.bin"), 30_000_000) for k_ in ru.todo}}
    ru.lg = {"parts": {str(k_): {"sig": "a" * 16, "state": "packed"} for k_ in ru.todo}, "history": [{"box": "bxq"}]}

    def _up_ctl(cmd, data=None, timeout=120):
        if cmd == "have":                                  # (parts 2-5: their files are on the box already - a resume)
            return {"have": [shq[k_] for k_ in (2, 3, 4, 5)], "partial": {}}
        if cmd == "seal":
            return {"sealed": list(data["shas"]), "bad": []}
        time.sleep(0.5)                                    # (a submit: one ssh call to the box)
        return {"k": data["k"], "state": "queued"}
    ru.ctl = _up_ctl
    keep = C._j(spf, None, whole=True)
    try:
        C._put(spf, {})
        t_up = time.time()
        ru.uploader()
        wall_up = time.time() - t_up
        du = C._speed()
    finally:
        C._put(spf, keep if isinstance(keep, dict) else {})
    uq = (du.get("up_runs") or [{}])[-1]
    # (its seconds: more than part 1's 1.3-s put, and at least the 4 resumed parts' 2 s of submits under the uploader's whole time -
    # neither bound a busy PC can miss: every sleep only grows, and the 4 submits stay outside the measured seconds whatever they take)
    ok(not ru.up_err and uq.get("mb") == 30.0 and 1.2 < float(uq.get("s") or 0) < wall_up - 1.5
       and ru.lg["history"][0].get("up", {}).get("s") == uq.get("s")
       and all(ru.lg["parts"][str(k_)]["state"] == "uploaded" for k_ in ru.todo),
       f"the measured upload = the bytes over the seconds of the parts that sent them ({uq.get('s')} s for 30 MB of the uploader's "
       f"{wall_up:.1f} s - part 1's put + submit, never the 4 resumed parts' 2 s of ssh calls); kept in the run's history row too "
       f"{ru.up_err[:1]}")
    # ... and its bytes = what each part HAD to send - never the transport's own count: the real sftp (cloudssh.Ssh.put) counts a put
    # only when the WHOLE put went through, so a put that broke part-way moved bytes nobody counted while its seconds counted (the
    # review, 2026-12-02: every part's first put dying at 90 % stored 31 Mbit/s for a 313 Mbit/s line - kept 5 runs by the
    # slowest-of-the-last rule). Here each part's first put breaks after 90 % of its file (the real put's accounting: nothing
    # counted), the resumed put sends the last 10 %

    class _BrokenTp:
        def __init__(self):
            self.sent, self.box_has = 0, {}

        def put(self, pairs, partial=None, work=None, timeout=None):
            total = 0
            for local, sha in pairs:
                if sha not in self.box_has:                # (its first try: 27 of its 30 MB arrive, then the line breaks)
                    time.sleep(0.9)
                    self.box_has[sha] = 27_000_000
                    raise SSH.TransportError("sftp: Connection reset by peer (test, mid-upload)")
                time.sleep(0.1)
                total += 30_000_000 - int((partial or {}).get(sha) or 0)
                self.box_has[sha] = 30_000_000
            self.sent += total                             # (as the real Ssh.put: counted only when the WHOLE put went through)
            return total
    tpb, shb = _BrokenTp(), {k_: "%064x" % (100 + k_) for k_ in (1, 2)}
    rb = C.Run("_cloudst_qu2")
    rb.tp, rb.todo, rb.box, rb.save = tpb, [1, 2], {"id": "bxq2", "work": "/work"}, (lambda: None)
    rb.pk = {"parts": {k_: {"files": [(f"c{k_}.mp4", shb[k_], 30_000_000)], "frames": 60} for k_ in rb.todo},
             "unique": {shb[k_]: (os.path.join(TMP, "q_up.bin"), 30_000_000) for k_ in rb.todo}}
    rb.lg = {"parts": {str(k_): {"sig": "b" * 16, "state": "packed"} for k_ in rb.todo}, "history": [{"box": "bxq2"}]}

    def _bk_ctl(cmd, data=None, timeout=120):
        if cmd == "have":                                  # (what the box holds of each file not sealed yet - a resumed put's start)
            return {"have": [], "partial": dict(tpb.box_has)}
        if cmd == "seal":
            return {"sealed": list(data["shas"]), "bad": []}
        return {"k": data["k"], "state": "queued"}
    rb.ctl = _bk_ctl
    keep = C._j(spf, None, whole=True)
    try:
        C._put(spf, {})
        rb.uploader()
        db_ = C._speed()
    finally:
        C._put(spf, keep if isinstance(keep, dict) else {})
    ub = (db_.get("up_runs") or [{}])[-1]
    ok(not rb.up_err and tpb.sent == 6_000_000 and ub.get("mb") == 60.0
       and abs(float(ub.get("mbps") or 0) * float(ub.get("s") or 0) / 8 - 60.0) < 2.0
       and rb.lg["history"][0].get("up", {}).get("mb") == 60.0,
       f"... and its bytes = what the parts had to send (60 MB over {ub.get('s')} s = {ub.get('mbps')} Mbit/s), never the transport's "
       f"own count (6 MB: the real sftp counts only a put that went through whole - every part's first put broke at 90 % here) "
       f"{rb.up_err[:1]}")
    # (2026-12-02, review r4) a PC with no measured upload: a 75-min video at the default $3 maximum is refused by Run.rent before
    # any create - "the estimate on A40 ($2.73) does not fit the maximum of $3.00" read as a contradiction on the page (it shows this
    # text alone): it names the reason (1.2 x the minutes), the least maximum that fits and - the upload still the estimate - that a
    # shorter video's cloud render measures it; a measured slow line: the same refusal without the estimate's words
    n75, shm, got_, made_ = 75, {k_: "%064x" % (500 + k_) for k_ in range(1, 76)}, {}, []
    real_create = C._create
    C._create = lambda *a_, **k_: made_.append(a_) or (_ for _ in ()).throw(AssertionError("a create call"))
    keep = C._j(spf, None, whole=True)
    try:
        for lab_, spd in (("est", {}), ("slow", {"up_runs": [{"mbps": 4.0, "mb": 2700, "s": 5400}]})):
            C._put(spf, spd)
            rm_ = C.Run("_cloudst_qmax")
            rm_.max_usd, rm_.todo, rm_.save = 3.0, list(range(1, n75 + 1)), (lambda: None)
            rm_.lg = {"runid": "qmax" + lab_, "parts": {}, "history": []}
            rm_.pk = {"parts": {k_: {"frames": 1801, "bytes": 135_000_000, "files": [(f"m{k_}.mp4", shm[k_], 135_000_000)]}
                                for k_ in rm_.todo},
                      "unique": {shm[k_]: (os.path.join(TMP, "q_up.bin"), 135_000_000) for k_ in rm_.todo}}
            try:
                rm_.rent([a40])
                got_[lab_] = "(rented)"
            except C.Refused as ex_:
                got_[lab_] = str(ex_)
    finally:
        C._create = real_create
        C._put(spf, keep if isinstance(keep, dict) else {})
    e75 = C.estimate(a40, [1801] * n75, n75 * 135_000_000, 135_000_000, sp={})
    rate75 = float(a40["usd_h"]) + float(a40["disk_usd_h"])
    m75 = re.search(r"that needs a maximum of \$(\d+\.\d\d)", got_.get("est", ""))
    need75 = float(m75.group(1)) if m75 else 0.0
    ok(not made_ and e75["usd"] < 3.0 < need75 and not e75["up_measured"]
       and got_["est"].startswith(f"no box could be rented (the estimate on A40 (${e75['usd']:.2f}) does not fit the maximum of $3.00: "
                                  f"the box must be able to run 1.2 x its {e75['min']:.0f} min so a slower render still finishes")
       and need75 / rate75 * 60 >= e75["min"] * 1.2 > (need75 - 0.01) / rate75 * 60
       and got_["est"].endswith(f"; its minutes rest on the {C.UP_MBPS_DEFAULT:g} Mbit/s upload ESTIMATE - a shorter video's cloud "
                                "render first measures this PC's upload)")
       and "does not fit the maximum of $3.00: the box must be able to run 1.2 x" in got_["slow"] and "ESTIMATE" not in got_["slow"],
       f"a no-history 75-min video at the default $3 maximum: refused before any create WITH the reason and the way out - 1.2 x its "
       f"{e75['min']:.0f} min, the least maximum that fits (${need75:.2f}), the upload estimate a shorter cloud render measures; a "
       f"measured slow line: no estimate words ({got_.get('est', '')[:150]}... | {got_.get('slow', '')[-90:]})")

    # ---- 4. the share read over ssh: the script (the environ cut ON the box), its parser (v2 / v1 / none / garbage), the line
    sh_env = [l_ for l_ in SSH.SHARE_SH.splitlines() if "environ" in l_]
    ok(len(sh_env) == 1 and "| sed -n 's/^RUNPOD_CPU_COUNT=\\([0-9][0-9]*\\)$/\\1/p' | head -n 1" in sh_env[0]
       and sh_env[0].startswith("echo runpod_cpu_count=$(tr '\\0' '\\n' < /proc/1/environ 2>/dev/null")
       and "\r" not in SSH.SHARE_SH and not re.search(r"\b(printenv|env|export|set)\b", SSH.SHARE_SH)
       and set(C.SHARE_FIELDS) == {l_.split("=")[0].replace("echo ", "") for l_ in SSH.SHARE_SH.splitlines() if l_},
       "the ssh share script: /proc/1/environ read ONCE, through a digits-only sed - only RUNPOD_CPU_COUNT's digits leave the box; no "
       "CR, no env / printenv; one key=value line per field the PC parses")
    shx = shutil.which("sh")
    if shx:                                              # (Git's sh on a Windows builder PC: the script itself, on a planted environ)
        fe = os.path.join(TMP, "q_environ")
        with open(fe, "wb") as fh:
            fh.write(b"PATH=/usr/bin\0RUNPOD_API_KEY=" + secret.encode() + b"\0RUNPOD_CPU_COUNT=9\0X=RUNPOD_CPU_COUNT=99\0")
        scr = SSH.SHARE_SH.replace("/proc/1/environ", fe.replace("\\", "/"))
        pr = subprocess.run([shx, "-s"], input=scr.encode(), capture_output=True, timeout=60)
        o_ = pr.stdout.decode("utf-8", "replace")
        ok("runpod_cpu_count=9\n" in o_.replace("\r", "") and secret not in o_ + pr.stderr.decode("utf-8", "replace") and "99" not in o_.split("runpod_cpu_count=")[1][:4],
           f"... run by a real sh on a planted environ (a key, RUNPOD_CPU_COUNT 9, a decoy): 'runpod_cpu_count=9' and nothing of the key "
           f"({[l_ for l_ in o_.splitlines() if 'runpod' in l_]})")
    YB = _ytabox_module(os.path.join(TMP, "q_yb"))
    qcases = [("765000 100000", None, None), ("max 100000", None, None), (None, "2720000", "100000"), (None, "-1", "100000"),
              ("garbage", None, None), (None, None, None), ("50000 100000", None, None), ("0 100000", None, None), (None, "x", "y")]
    ok(all(C.quota_cpus(*c_) == YB.quota_cpus(*c_) for c_ in qcases),
       f"the PC's quota rule = the box agent's ({[C.quota_cpus(*c_) for c_ in qcases]})")
    v2 = ("nproc=96\naffinity=96\ncpu.max=765000 100000\ncfs_quota_us=\ncfs_period_us=\nrunpod_cpu_count=9\nmemory.max=50000000000\n"
          "cpu_model= Intel(R) Xeon(R) Gold 6342 CPU @ 2.80GHz\nRUNPOD_API_KEY=" + secret + "\n")
    v1 = "nproc=256\naffinity=256\ncpu.max=\ncfs_quota_us=2720000\ncfs_period_us=100000\nrunpod_cpu_count=32\nmemory.max=125000000000\ncpu_model=AMD EPYC 9554\n"
    nq = "nproc=12\naffinity=12\ncpu.max=max 100000\ncfs_quota_us=-1\ncfs_period_us=100000\nrunpod_cpu_count=\nmemory.max=max\ncpu_model=\n"
    junk = "cpu.max=lots of cores\nrunpod_cpu_count=9; rm -rf /\nmemory.max=-5\naffinity=99999999\ncpu_model=<script>x</script>\n"
    S2, S1, SN, SJ, S0 = (C.parse_share(t_) for t_ in (v2, v1, nq, junk, ""))
    # (digits str.isdigit() takes but int() refuses - "²" - or reads in another script - "١٢": never a crash, never a number)
    SU = C.parse_share("nproc=²\naffinity=١٢\nrunpod_cpu_count=9²\nmemory.max=²\ncpu.max=² 100000\n"
                       "cfs_quota_us=²\ncfs_period_us=100000\n")
    ok(SU["read"] and (SU["nproc"], SU["affinity"], SU["runpod_cpu_count"], SU["mem_max_gb"], SU["cpu_quota"]) == (None,) * 5,
       f"parse_share: non-ASCII digits read as nothing, never a crash ({SU})")
    ok((S2["cpu_quota"], S2["runpod_cpu_count"], S2["mem_max_gb"], S2["affinity"]) == (7.65, 9, 46.6, 96)
       and (S1["cpu_quota"], S1["runpod_cpu_count"], S1["mem_max_gb"]) == (27.2, 32, 116.4)
       and SN["read"] and (SN["cpu_quota"], SN["runpod_cpu_count"], SN["mem_max_gb"]) == (None, None, None)
       and SJ["read"] and (SJ["cpu_quota"], SJ["runpod_cpu_count"], SJ["mem_max_gb"], SJ["affinity"]) == (None, None, None, None)
       and "<" not in SJ["cpu_model"] and not S0["read"] and secret not in json.dumps([S2, S1, SN, SJ, S0]),
       "parse_share: cgroup v2 (cpu.max 765000/100000 = 7.65, RUNPOD_CPU_COUNT 9, 46.6 GB) and v1 (cfs 2720000/100000 = 27.2, 32), "
       "no quota ('max' / -1 / an empty RUNPOD_CPU_COUNT), garbage -> None, nothing -> not read; only its fields, plain values")
    l2, l1 = C.share_seen_line(S2, (7, 45.0)), C.share_seen_line(S1, (27, 112.0))
    lsm = C.share_seen_line(dict(S1, cpu_quota=13.6), (27, 112.0))
    l0 = C.share_seen_line(S0, (6, 21.0), "ssh exit 255: refused")
    ok(l2 == "[cloud] the box's real CPU share: a cgroup quota of 7.65 vCPU, RUNPOD_CPU_COUNT 9 (RunPod's vCPU for this pod), "
             "memory.max 46.6 GB; affinity 96 (the host's threads - never its share), Intel(R) Xeon(R) Gold 6342 CPU @ 2.80GHz - it "
             "renders as BOX_VCPU 7 / BOX_RAM_GB 45"
       and "a cgroup quota of 27.2 vCPU, RUNPOD_CPU_COUNT 32" in l1 and lsm.endswith(" - its quota is SMALLER than that")
       and l0 == "[cloud] the box's real CPU share could not be read (ssh exit 255: refused) - it renders as BOX_VCPU 6 / BOX_RAM_GB 21"
       and "no cgroup CPU quota, no RUNPOD_CPU_COUNT, no memory.max; affinity 12 -" in C.share_seen_line(SN, (6, 21.0)),
       f"the ONE share line: the quota, RUNPOD_CPU_COUNT, memory.max, the host's affinity named as such, the size sent; a quota "
       f"under it says so; nothing read says so ({l2[:90]}...)")
    # (the fallback) no line promises a plan with the quota: the quote never plans with one (a RunPod GPU box sizes itself on the
    # host's threads; its learned x carries the share) - the box without a graphics card (LOCKED - its BOX_VCPU is its offer's
    # 32) and a GPU pod made before the fallback (a resume: its BOX_VCPU 27 sent) state a smaller quota as a fact alone; the
    # card still learns the pod once (card_kept)
    v1s = v1.replace("cfs_quota_us=2720000", "cfs_quota_us=1360000")       # (a 13.6-vCPU quota)

    class _ShTp:
        def share(self):
            return v1s if self.small else v1

        def __init__(self, small):
            self.small = small

    def _rs(box_, small):
        r_ = C.Run.__new__(C.Run)                          # (only what read_share reads: the box row, its transport, the ledger)
        r_.box, r_.tp, r_.lg = box_, _ShTp(small), {"history": [{"box": box_["id"]}]}
        r_.save = lambda: None
        o0_ = len(OUT.getvalue())
        r_.read_share()
        return [l_ for l_ in OUT.getvalue()[o0_:].splitlines() if "the box's real CPU share" in l_]
    keep4 = C._j(C.SPEED_FILE, None, whole=True)
    try:
        C._put(C.SPEED_FILE, {})
        lc_ = _rs({"id": "q4cpu", "provider": "runpod", "kind": "cpu", "gpu": "CPU 32 vCPU", "vcpu_offer": 32, "ram_offer": 128.0}, False)
        gb_ = {"id": "q4gpu", "provider": "runpod", "gpu": "Q4 Card", "box_vcpu": 27, "box_ram_gb": 112.0}
        lg1_, lg2_ = _rs(gb_, True), _rs(gb_, True)
        sp4 = C._speed()
        ps4 = C.pod_size(CP.Offer(_q_offer("Q4 Card", "x", 8, 24, 1.0), id="runpod:Q4 Card", gpu="Q4 Card", size="floor"), sp4)
    finally:
        C._put(C.SPEED_FILE, keep4 if isinstance(keep4, dict) else {})
    cards4 = sp4.get("cards") or {}
    ok(len(lc_) == 1 and lc_[0].endswith(" - it renders as BOX_VCPU 32 / BOX_RAM_GB 128 - its quota is SMALLER than that")
       and "plans with" not in lc_[0] and list(cards4) == ["runpod:Q4 Card"]
       and len(lg1_) == 1 and lg1_[0].endswith(" - it renders as BOX_VCPU 27 / BOX_RAM_GB 112 - its quota is SMALLER than that")
       and len(lg2_) == 1 and lg2_[0].endswith(" - its quota is SMALLER than that") and gb_.get("card_kept") is True
       and len(cards4["runpod:Q4 Card"]) == 1 and ps4["box_vcpu"] == C.HOST_THREADS and ps4["quota"] == 13.6,
       f"no line promises a plan with the quota (the fallback: the quote plans what the box runs - {ps4['box_vcpu']} host threads - "
       f"and names the quota): the box without a graphics card (32 sent, a 27.2 quota) and a GPU pod made before the fallback (27 "
       f"sent, a 13.6 quota) state the smaller quota alone; the card learns the pod once ({lc_} {lg1_[-1:]} {lg2_})")
    # the transports: the real ssh (stubbed subprocess - no network) sends the script on stdin as bytes to `sh -s`; the fake box's
    # copy cuts its planted environ the same way; a failing read fails soft
    keys_ = SSH.keypair("q0runid0")
    seen_, real_run = [], SSH.subprocess.run

    def fake_run(argv, **kw):
        seen_.append((list(argv), kw.get("input"), kw.get("text")))
        return subprocess.CompletedProcess(argv, 0, stdout=b"cpu.max=765000 100000\nrunpod_cpu_count=9\n", stderr=b"")
    try:
        s_ = SSH.Ssh("203.0.113.9", 22041, "q0runid0")
        SSH.subprocess.run = fake_run
        txt_ = s_.share()
        s_.part_workers("/work")
        s_.part_workers("/work; rm -rf /")
    finally:
        SSH.subprocess.run = real_run
        SSH.forget("q0runid0")
    a0, i0, t0 = (seen_ + [([], b"", None)])[0]
    ok(a0[-3:] == ["root@203.0.113.9", "sh", "-s"] and "-F" in a0 and "StrictHostKeyChecking=yes" in a0 and isinstance(i0, bytes)
       and i0 == SSH.SHARE_SH.encode() and b"\r" not in i0 and not t0 and C.parse_share(txt_)["cpu_quota"] == 7.65 and keys_
       and len(seen_) == 3 and seen_[1][1] == seen_[2][1] == SSH.workers_sh("/work").encode() and b"rm -rf" not in seen_[2][1],
       "the real ssh read: the pinned per-run key options, `sh -s` with the fixed script on stdin as bytes (no CR, nothing through "
       "Windows' command line); a box path that is not a plain one is never put in a script (/work)")
    wq = os.path.join(TMP, "q_box")
    FK.rmtree(wq)
    os.makedirs(wq, exist_ok=True)
    FK.plant_host(wq, {"affinity": 96, "cpu.max": "765000 100000", "memory.max": 50000000000,
                       "environ": {"RUNPOD_API_KEY": secret, "RUNPOD_CPU_COUNT": "9", "X": "RUNPOD_CPU_COUNT=99"},
                       "cpuinfo": "processor\t: 0\nmodel name\t: Intel(R) Xeon(R) Gold 6342 CPU @ 2.80GHz\n"})
    lt = SSH.LocalTransport(wq)
    fk_share = lt.share()
    os.remove(os.path.join(wq, "host", "proc", "1", "environ"))
    no_env = C.parse_share(lt.share())
    os.makedirs(os.path.join(wq, "host", "proc", "1", "environ"), exist_ok=True)       # (a folder where the file should be: unreadable)
    bad_env = C.parse_share(lt.share())
    ok(secret not in fk_share and "runpod_cpu_count=9\n" in fk_share and C.parse_share(fk_share)["cpu_quota"] == 7.65
       and no_env["read"] and no_env["runpod_cpu_count"] is None and no_env["cpu_quota"] == 7.65
       and bad_env["read"] and bad_env["runpod_cpu_count"] is None,
       "the fake box's share: RUNPOD_CPU_COUNT's digits only (its planted key never read out); no environ, an unreadable one: no "
       "count, the rest still read - fail soft")

    # ---- 5. the Chrome workers each part really ran -> the learned speed
    s1_, s2_ = "a" * 64, "b" * 64
    pw = C.parse_workers(f"W {s1_} --- render part 1 --gpu workers 8\nW {s2_} --- render part 2 cpu workers 3\n"
                         f"W  --- render part 3 --gpu workers 4\nW {s1_} --- render part 1 --gpu workers 99\nnoise\n")
    real = [{"render_s": 121, "frames": 1885}, {"render_s": 103, "frames": 2330}]   # the 11-22 A4000 box: 2 parts x 8 workers each

    def x_at(rows_, nws_, enc_=C.ENCODE_S):
        return sum((r_["render_s"] - C.PART_FIXED_S - r_["frames"] * enc_) / (r_["frames"] * C.CAPTURE_S / n_)
                   for r_, n_ in zip(rows_, nws_)) / len(rows_)
    x5, want8 = x_at(real, (5, 5)), x_at(real, (8, 8))    # (5: the old rule's fewest workers - auto_jobs(128, 57.7) = 3 parts at once)
    x8 = C.learn_x([dict(r_, workers=8) for r_ in real], 128, 57.7)[0]
    xfb = C.learn_x(real, 128, 57.7)[0]                    # (no workers said: the estimate's rule - 2 parts on that box = 8 each)
    xmix = C.learn_x([dict(real[0], workers=4), real[1]], 7, 45)[0]
    xcpu = C.learn_x(real, 32, 128, "cpu")[0]
    ok(pw == {s1_: 8, s2_: 3} and abs(x5 - 1.042) < 0.01 and abs(x8 - want8) < 1e-9 and x8 > 1.6 and abs(xfb - want8) < 1e-9
       and abs(xmix - x_at(real, (4, C.box_workers(1, 7, 45)))) < 1e-9
       and xcpu == C.learn_x([dict(r_, workers=None) for r_ in real], 32, 128, "cpu")[0]
       and xcpu == C.learn_x([dict(r_, workers=8) for r_ in real], 32, 128, "cpu")[0]
       and abs(xcpu - x_at(real, (C.box_workers(3, 32, 128),) * 2, C.encode_s("cpu"))) < 1e-9,
       f"the learned x with the workers each part REALLY ran (its render.log): the 11-22 A4000 parts teach {x8:.2f} with their 8 "
       f"workers, not the {x5:.3f} the old rule's 5 gave; a part without the figure: the workers the estimate plans for that box "
       f"(2 parts there: 8 each, {xfb:.2f}); the box without a graphics card (LOCKED) keeps its fewest - also when its parts said "
       f"theirs (its estimate plans with its fewest: its x as before) ({pw})")
    # (2026-12-02, review round 5) when each part's render STARTED on the box - its job.json "started" (the published image writes
    # it: the release check read it on its pod) - read with the workers: 'S <sha> <seconds>' lines, digits only; the script itself on
    # a real sh over planted parts (a part without job.json, one without done.json, one never rendered) = the fake box's copy
    s3_ = "c" * 64
    pst = C.parse_started(f"S {s1_} 1796222812.6642385\nS {s2_} 1796222812\nS {s3_} 12.5\nS zz 1796222812.5\nS {s1_}0 1796222812.5\n"
                          f"S {s3_} 1796222812.5x\nW {s1_} --- render part 1 --gpu workers 8\n")
    wpp = os.path.join(TMP, "q_parts")
    FK.rmtree(wpp)
    for k_, files_ in (("k1", {"render.log": "--- render part 1 --gpu workers 8\nframes\n--- render part 1 --gpu workers 7\n",
                               "done.json": json.dumps({"sha": s1_, "seconds": 233.7}),
                               "job.json": json.dumps({"k": 1, "state": "done", "submitted": 1796222800.25, "started": 1796222812.6642385})}),
                       ("k2", {"render.log": "--- render part 2 --gpu workers 7\n", "done.json": json.dumps({"sha": s2_})}),
                       ("k3", {"render.log": "--- render part 3 --gpu workers 4\n", "job.json": json.dumps({"started": 1796222900.5})}),
                       ("k4", {"job.json": json.dumps({"started": 1796222900.5})})):
        os.makedirs(os.path.join(wpp, "parts", k_), exist_ok=True)
        for n_, t_ in files_.items():
            with open(os.path.join(wpp, "parts", k_, n_), "w", encoding="utf-8", newline="\n") as fh:
                fh.write(t_)
    fk_w = SSH.LocalTransport(wpp).part_workers()
    want_w = (f"W {s1_} --- render part 1 --gpu workers 7\nS {s1_} 1796222812.6642385\nW {s2_} --- render part 2 --gpu workers 7\n"
              f"W  --- render part 3 --gpu workers 4\n")
    sh_w = None
    if shx:                                              # (Git's sh on a Windows builder PC: the box's script on the planted parts)
        scr = SSH.workers_sh("/work").replace("/work/parts", wpp.replace("\\", "/") + "/parts")
        pr = subprocess.run([shx, "-s"], input=scr.encode(), capture_output=True, timeout=60)
        sh_w = pr.stdout.decode("utf-8", "replace").replace("\r", "")
    ok(pst == {s1_: 1796222812.6642385, s2_: 1796222812.0} and fk_w == want_w and sh_w in (None, want_w)
       and C.parse_started(fk_w) == {s1_: 1796222812.6642385} and C.parse_workers(fk_w) == {s1_: 7, s2_: 7}
       and "job.json" in SSH.workers_sh() and "\r" not in SSH.workers_sh(),
       f"each part's start on the box (its job.json 'started'): 'S <sha> <seconds>' lines - an epoch's digits only (a short, a "
       f"garbled or a sha-less line ignored); none without its done.json sha or its job.json; the script on a real sh "
       f"({'run' if sh_w is not None else 'no sh here'}) prints what the fake box prints ({fk_w.splitlines()} {sh_w!r})")
    # a GPU card's x learned BEFORE this fix (no "w": the old rule's fewer workers - it reads too fast, and it carried its box's
    # load) never times a box faster than SERVER_X on its share - and is never multiplied by that load again (an old 2.0 reads as
    # the share's 3.9; an old 5.0 still counts); one learned with the real workers ("w": per share worker) times the load of the box
    # planned; the CPU box's learned x as before
    ocq = CP.Offer(_q_offer("CPU 32 vCPU (Gen 3)", "x", 32, 128, 1.2855), id="runpod:cpu3g-32", kind="cpu", cpu_id="cpu3g")
    est_ = lambda o_, extra: C.estimate(o_, frames, int(2.7e9), int(0.15e9), sp=dict(fast, **extra))   # noqa: E731
    e_def, e_old, e_oldhi, e_new = (est_(a40, {}), est_(a40, {"gpu": {"A40": {"x": 0.9}}}), est_(a40, {"gpu": {"A40": {"x": 5.0}}}),
                                    est_(a40, {"gpu": {"A40": {"x": 0.9, "w": 1}}}))
    e_old2 = est_(a40, {"gpu": {"A40": {"x": 2.0}}})
    e_cdef, e_cx = est_(ocq, {}), est_(ocq, {"cpu": {"cpu3g-32": {"x": 0.9}}})
    keep_w = C._j(spf, None, whole=True)
    try:
        C._put(spf, {"gpu": {"A40": {"x": 0.9, "at": "2026-11-22"}}, "cpu": {"cpu3g-32": {"x": 1.0}}})
        C.remember_speed(gpu="A40", server_x=1.6)
        dw1 = (C._speed().get("gpu") or {}).get("A40")
        C.remember_speed(gpu="A40", server_x=1.8)
        dw2 = (C._speed().get("gpu") or {}).get("A40")
        C.remember_speed(cpu="cpu3g-32", server_x=2.0)
        dwc = (C._speed().get("cpu") or {}).get("cpu3g-32")
    finally:
        C._put(spf, keep_w if isinstance(keep_w, dict) else {})
    # (review round 5: the estimate's OWN minutes for a learned per-share x - multiplied back by its box's load, 3 x 4 workers on
    # the A40's 7.65 vCPU = 3.0 - Q.2's formula with x 0.9 x 3.0; an estimate that stopped multiplying it would plan 3 x too fast)
    want_new = (C.BOOT_MIN + 1 + max(2.7e9 * 8 / 100e6 / 60, 0.15e9 * 8 / 100e6 / 60 + C.part_seconds(1801, 4, 0.9 * 3.0) * 7 / 60)
                + 1801 * C.BYTES_PER_FRAME * 8 / (C.DOWN_MBPS_DEFAULT * 1e6) / 60 + 0.5)
    ok(e_old["min"] == e_def["min"] == e_old2["min"] and not e_old["speed_measured"] and not e_old2["speed_measured"]
       and e_oldhi["min"] > e_def["min"] and e_oldhi["speed_measured"] and e_new["min"] < e_def["min"]
       and abs(e_new["min"] - want_new) < 0.11 and e_new["load"] == 3.0
       and e_new["speed_measured"] and e_cx["min"] < e_cdef["min"] and e_cx["speed_measured"]
       and (dw1 or {}).get("x") == 1.6 and (dw1 or {}).get("w") == 1 and (dw2 or {}).get("x") == 1.7 and (dw2 or {}).get("w") == 1
       and (dwc or {}).get("x") == 1.5 and "w" not in (dwc or {}),
       f"a GPU card's x from before (0.9 / 2.0 without 'w') never times a box under SERVER_X on its share ({e_old['min']} = "
       f"{e_old2['min']} = {e_def['min']} min - never multiplied by its load again; an old 5.0 still counts: {e_oldhi['min']}); one "
       f"learned with the real workers is per share worker, multiplied back by its box's load ({e_new['min']} min = "
       f"{want_new:.1f}: 0.9 x {e_new['load']}); remember_speed replaces an old figure (never averaged "
       f"in) and marks the new {dw1} -> {dw2}; the CPU box's x as before {dwc}")
    # the release check's OWN parts (2026-12-02, one A40 pod at $0.59/h - a 7.65-vCPU quota, 9 vCPU / 50 GB, the host's 96 threads;
    # the same 2-part video, 1885 + 2330 frames): B = the box's own sizing, both parts at once x 7 workers, 233.7 / 225.9 s; A = the
    # branch's old sizing (BOX_VCPU 7 / BOX_RAM_GB 45), 1 part at a time x 4, 132.6 + 145.3 s; the member's run (phase 1) the same,
    # 140.4 + 144.2 s. SERVER_X alone planned the box's own sizing at 117 s a part where it took 233.7 (review 2026-12-02: the first
    # quote of every card about twice too fast)
    fr_chk = [1885, 2330]
    b_parts = [{"frames": 1885, "render_s": 233.7, "workers": 7}, {"frames": 2330, "render_s": 225.9, "workers": 7}]
    a_parts = [{"frames": 1885, "render_s": 132.6, "workers": 4}, {"frames": 2330, "render_s": 145.3, "workers": 4}]
    p_parts = [{"frames": 1885, "render_s": 140.4, "workers": 4}, {"frames": 2330, "render_s": 144.2, "workers": 4}]
    shr = C.share_vcpu(9, 7.65)

    def phase_s(o_, sp_):
        # (the render phase the quote plans, read off the estimate's OWN minutes - review round 5: a fast measured upload, so the
        # render decides: min = BOOT_MIN + 1 + the first part's upload + the render + the last download + 0.5, kept to 0.1 min
        # (+-3 s) - and the same plan built here from the speed file's x times the box's load: those minutes must hold it)
        e_ = C.estimate(o_, fr_chk, int(0.11e9), int(0.05e9), sp=dict(fast, **sp_))
        own_ = (e_["min"] - C.BOOT_MIN - 1.5 - 0.05e9 * 8 / 100e6 / 60
                - fr_chk[-1] * C.BYTES_PER_FRAME * 8 / (C.DOWN_MBPS_DEFAULT * 1e6) / 60) * 60
        xe_ = ((sp_.get("gpu") or {}).get(o_["gpu"]) or {})
        xp_ = float(xe_["x"]) * e_["load"] if xe_.get("w") else C.SERVER_X * e_["load"]
        built_ = max(C.part_seconds(f_, e_["workers"], xp_) for f_ in fr_chk) * math.ceil(2 / C.auto_jobs(e_["box_vcpu"], e_["box_ram_gb"]))
        return e_, own_, abs(own_ - built_) <= 3.1
    (ec_, ph_, okc_), (ecf_, phf_, okf_) = phase_s(a40, {}), phase_s(flo, {})
    ok(shr == 7.65 and C.share_vcpu(9) == 7.65 and C.share_vcpu(32, 27.2) == 27.2 and C.share_vcpu(16, 9.0) == 9.0
       and C.share_vcpu() is None and C.share_vcpu("x", True) is None
       and (ec_["jobs"], ec_["workers"], ec_["load"]) == (2, 7, 3.5) and ph_ >= 233.7 and phf_ >= 233.7 and okc_ and okf_
       and not ec_["speed_measured"],
       f"a card's FIRST quote (no x learned) times its box on its share: the check video on an unlearned A40 plans both parts at once "
       f"x 7 workers on its 7.65 vCPU ({ec_['load']} x what they feed) - the render phase in its own minutes {ph_:.1f} s (the floor "
       f"offer: {phf_:.1f}) is at least the 233.7 s it took (SERVER_X alone: ~117)")
    xb_, xa_, xp_ = (C.learn_x(b_parts, 96, 46.57, share=shr), C.learn_x(a_parts, 7, 45, share=shr),
                     C.learn_x(p_parts, 7, 45, share=shr))
    xb_raw, xcpu_hi = C.learn_x(b_parts, 96, 46.57), C.learn_x([dict(r_, render_s=900) for r_ in b_parts], 32, 128, "cpu")
    e_b, ph_b, okb_ = phase_s(a40, {"gpu": {"A40": {"x": round(xb_[1], 3), "w": 1}}})
    ok(abs(xb_[1] - 1.188) < 0.005 and abs(xa_[1] - 1.168) < 0.005 and abs(xp_[1] - 1.218) < 0.005
       and max(xb_[1], xa_[1], xp_[1]) / min(xb_[1], xa_[1], xp_[1]) < 1.05
       and abs(xb_raw[0] - 4.158) < 0.005 and xb_raw[1] == xb_raw[0] and xcpu_hi[1] == 4.0
       and 233.7 <= ph_b <= 233.7 * 1.15 and okb_ and e_b["speed_measured"],
       f"... and its parts teach ONE figure per share worker for both sizings (no start times: the parts in flight each started "
       f"with): B (2 x 7 on the share) {xb_[1]:.3f}, A (1 x 4) {xa_[1]:.3f}, the member's run {xp_[1]:.3f}; B's raw x "
       f"{xb_raw[0]:.3f} is kept as it is (a GPU box's ceiling is 8 - it was stored as 4.0; the CPU box keeps 4.0); after B the "
       f"same video plans {ph_b:.1f} s in the estimate's own minutes (it took 233.7)")
    # (review round 5) the TIMED load: the same parts with their real starts on the pod (the release check read each part's job.json
    # "started"): B's two started together (part 2's capture ended first - part 1 captured its last ~16 s alone), A's and the
    # member's run's one after the other -> one figure per share worker for both sizings, and after B the estimate's own minutes
    st_b, st_a, st_p = (1796222812.6642385, 1796222812.6665697), (1796223064.408256, 1796223197.271031), (1796222342.5036514, 1796222483.0758169)
    tim = lambda rows_, st_: [dict(r_, box_started=s_) for r_, s_ in zip(rows_, st_)]   # noqa: E731
    xbt_, xat_, xpt_ = (C.learn_x(tim(b_parts, st_b), 96, 46.57, share=shr), C.learn_x(tim(a_parts, st_a), 7, 45, share=shr),
                        C.learn_x(tim(p_parts, st_p), 7, 45, share=shr))
    xb_half = C.learn_x([tim(b_parts, st_b)[0], b_parts[1]], 96, 46.57, share=shr)   # (one part without its start: the start rule)
    e_bt, ph_bt, okbt_ = phase_s(a40, {"gpu": {"A40": {"x": round(xbt_[1], 3), "w": 1}}})
    ok(abs(xbt_[1] - 1.245) < 0.005 and abs(xat_[1] - xa_[1]) < 1e-9 and abs(xpt_[1] - xp_[1]) < 1e-9 and xb_half == xb_
       and max(xbt_[1], xat_[1], xpt_[1]) / min(xbt_[1], xat_[1], xpt_[1]) < 1.08
       and 233.7 <= ph_bt <= 233.7 * 1.15 and okbt_ and e_bt["load"] == 3.5,
       f"... timed on their real starts on the pod: B {xbt_[1]:.3f} a share worker (part 1 captured its last seconds alone), A "
       f"{xat_[1]:.3f} and the member's run {xpt_[1]:.3f} (one part after the other: as before) - one figure for both sizings; "
       f"after B the same video plans {ph_bt:.1f} s in the estimate's own minutes (it took 233.7); a part without its start: the "
       f"start rule for all ({xb_half[1]:.3f})")
    # parts the UPLOAD paces (review round 5: they start one by one, each with the workers the box's rule gives it then - the
    # pinned agent counts a part in its last seconds as in flight): a fluid model of that agent - the share's ~23.5 frames a second
    # (the check's B and A on the A40's 7.65 vCPU, in proportion on a bigger share) split by the capturing parts' Chrome workers,
    # never more than each worker's own core, then each part's encode + fixed steps. What a run teaches must time the NEXT video
    # (all its parts at once - the render decides) as the model renders it: timed, within a few % above; the start rule could not
    # (up to 2 x too fast)

    def fluid(cpu_, ram_, share_, n_, gap_, fr_=1801, dt_=0.1):
        jobs_, sw_, fps_ = C.auto_jobs(cpu_, ram_), C.share_workers(share_, ram_), 23.5 * share_ / 7.65
        st_, q_, done_, t_, nx_ = {}, [], {}, 0.0, 0
        while len(done_) < n_:
            while nx_ < n_ and gap_ * (nx_ + 1) <= t_:
                q_.append(nx_)
                nx_ += 1
            run_ = [k_ for k_ in st_ if k_ not in done_]
            while q_ and len(run_) < jobs_:
                k_ = q_.pop(0)
                st_[k_] = {"left": fr_, "tail": fr_ * C.ENCODE_S + C.PART_FIXED_S, "t": t_,
                           "w": C.box_workers(max(1, min(jobs_, len(run_) + 1 + len(q_))), cpu_, ram_)}
                run_.append(k_)
            capw_ = sum(st_[k_]["w"] for k_ in run_ if st_[k_]["left"] > 0)
            for k_ in run_:
                s_ = st_[k_]
                if s_["left"] > 0:
                    s_["left"] -= fps_ * min(1.0, capw_ / sw_) * s_["w"] / capw_ * dt_
                else:
                    s_["tail"] -= dt_
                    if s_["tail"] <= 0:
                        done_[k_] = {"frames": fr_, "render_s": round(t_ + dt_ - s_["t"], 1), "workers": s_["w"],
                                     "box_started": round(1796222000 + s_["t"], 3)}
            t_ += dt_
        return [done_[k_] for k_ in range(n_)], t_

    def next_render(o_, x_):                             # (the next 20-part video's render phase in the estimate's own minutes)
        e_ = C.estimate(o_, [1801] * 20, int(20 * 0.135e9), int(0.135e9), sp={"up_runs": [{"mbps": 1e4}], "gpu": {o_["gpu"]: {"x": x_, "w": 1}}})
        return (e_["min"] - C.BOOT_MIN - 1.5 - 0.135e9 * 8 / 1e10 / 60 - 1801 * C.BYTES_PER_FRAME * 8 / (C.DOWN_MBPS_DEFAULT * 1e6) / 60) * 60
    flu, l16 = [], _q_offer("L40S", "NVIDIA L40S", 16, 94, 1.09)   # (an L40S pod of 16 / 94: 8 / 8 / 8 workers - the start rule's tie)
    for o_, cpu_, ram_, sh_, n_, gap_ in ((a40, 96, 46.6, 7.65, 6, 90), (l16, 96, 87.5, 13.6, 6, 120), (l16, 96, 87.5, 13.6, 6, 40)):
        parts_, _ = fluid(cpu_, ram_, sh_, n_, gap_)
        real_n = fluid(cpu_, ram_, sh_, 20, 0.001)[1]
        x_t, x_s = (C.learn_x(parts_, cpu_, ram_, share=sh_)[1],
                    C.learn_x([{k_: v_ for k_, v_ in p_.items() if k_ != "box_started"} for p_ in parts_], cpu_, ram_, share=sh_)[1])
        flu.append((o_["gpu"], n_, gap_, round(next_render(o_, round(x_t, 3)) / real_n, 3), round(next_render(o_, round(x_s, 3)) / real_n, 3)))
    ok(all(0.98 <= f_[3] <= 1.07 and f_[4] < 0.8 for f_ in flu),
       f"parts the upload paced (a fluid model of the pinned agent): what they teach TIMED plans the next 20-part video within a few "
       f"% above the model's render; the start rule (no start times) up to 2 x too fast - (card, parts, a part every N s, timed, "
       f"start rule): {flu}")
    # a 4-part run on an A40: 3 at once x 4 workers, the 4th started as the 1st ended - with 4 workers too (the box's rule: 3 in
    # flight) - and ran its end alone (its x reads ~3 x too fast per share worker): the MEDIAN keeps the steady figure
    four = [{"frames": 1801, "render_s": C.part_seconds(1801, 4, 1.19 * 3), "workers": 4} for _ in range(3)]
    four.append({"frames": 1801, "render_s": C.part_seconds(1801, 4, 1.19 * 1.2), "workers": 4})
    x4 = C.learn_x(four, 96, 46.57, share=shr)
    x4m = (3 * 1.19 + 1.19 * 1.2 / 3) / 4                  # (the mean of the same four per-share figures)
    ok(abs(x4[1] - 1.19) < 0.01 and x4m < 1.06,
       f"the median of a run's parts: a 4-part run whose last part rendered its end alone keeps 1.19 a share worker ({x4[1]:.3f}; "
       f"the mean would keep {x4m:.2f})")
    # no run is accepted at the default $3 maximum with a box deadline its share-bound render passes (review 2026-12-02: from 193
    # one-minute parts at 20-50 Mbit/s the run was accepted with a 302-min deadline and the render needed more): the throughput of
    # the check's B (both parts at once on the 7.65-vCPU share) stands for the box - a card's first run, and (review round 5) a
    # card that learned B's figure, by the start rule (1.188) or timed (B's real starts) - its estimate multiplies it back by the load
    fps_b = sum(r_["frames"] / (r_["render_s"] - C.PART_FIXED_S - r_["frames"] * C.ENCODE_S) for r_ in b_parts)
    rate_ = float(a40["usd_h"]) + float(a40["disk_usd_h"])
    past, first_no = [], {}
    for xl_ in (None, 1.188, round(xbt_[1], 3)):
        for mb_ in (20.0, 50.0):
            sp_ = dict({"up_runs": [{"mbps": mb_}]}, **({"gpu": {"A40": {"x": xl_, "w": 1}}} if xl_ else {}))
            for n_ in range(40, 330, 3):
                e_ = C.estimate(a40, [1801] * n_, int(n_ * 0.135e9), int(0.135e9), sp=sp_)
                cap_ = e_["cap_min"]
                if cap_ / 60 * rate_ > C.MAX_USD:
                    cap_ = C.MAX_USD / rate_ * 60
                    if cap_ < e_["min"] * 1.2:
                        first_no.setdefault((xl_, mb_), n_)
                        continue
                part_ = 1801 / (fps_b / e_["jobs"]) + 1801 * C.ENCODE_S + C.PART_FIXED_S
                real_ = (C.BOOT_MIN + 1 + max(e_["up_min"], 0.135e9 * 8 / (mb_ * 1e6) / 60 + part_ * math.ceil(n_ / 3) / 60)
                         + 1801 * C.BYTES_PER_FRAME * 8 / (C.DOWN_MBPS_DEFAULT * 1e6) / 60 + 0.5)
                if real_ > cap_ or real_ > e_["min"] * 1.05:
                    past.append((xl_, mb_, n_, e_["min"], round(cap_), round(real_, 1)))
    ok(not past and C.MAX_USD == 3.0 and len(first_no) == 6 and max(first_no.values()) < 193,
       f"an A40 at a measured 20 / 50 Mbit/s - unlearned, or after B's figure (1.188 by the start rule, {xbt_[1]:.3f} timed): every "
       f"length the default $3 maximum accepts plans at least the share-bound render (the check's B) and its deadline covers it; "
       f"longer ones are refused before any rent (from (x, Mbit/s): one-minute parts {first_no}) {past[:2]}")
    # the run's own learning (Run.learn_speed - join): a RunPod box that sized itself teaches per share worker (its share from the
    # pod's record or RUNPOD_CPU_COUNT and the quota read on it); one whose share is not known teaches nothing (a figure with its
    # box's load still in it would be multiplied by that load again); a box sized to its own share (Vast.ai, LOCKED) as before

    def _learn(box_, st_=None):
        r_ = C.Run("_cloudst_qlearn")
        r_.save, r_.todo, r_.box, r_.hw = (lambda: None), [1, 2], box_, {"vcpu": 96, "ram_gb": 46.57}
        rows_ = tim(b_parts, st_) if st_ else b_parts
        r_.lg = {"parts": {"1": dict(rows_[0]), "2": dict(rows_[1])}, "history": [{"runid": "ql", "gpu": "A40"}]}
        C._put(spf, {})
        xv_ = r_.learn_speed(r_.lg["history"])
        return xv_, (C._speed().get("gpu") or {}).get("A40")
    keep_l = C._j(spf, None, whole=True)
    rec_ = {"provider": "runpod", "box_own": True, "pod_vcpu": 9, "share_seen": {"read": True, "cpu_quota": 7.65}}
    try:
        l_rec = _learn(rec_)
        l_tim = _learn(rec_, st_b)
        l_rc = _learn({"provider": "runpod", "box_own": True, "share_seen": {"read": True, "runpod_cpu_count": 9}})
        l_none = _learn({"provider": "runpod", "box_own": True, "share_seen": {"read": False}}, st_b)
        l_vast = _learn({"provider": "vast"}, st_b)
    finally:
        C._put(spf, keep_l if isinstance(keep_l, dict) else {})
    ok(abs((l_rec[0] or 0) - 1.188) < 0.005 and (l_rec[1] or {}).get("x") == round(l_rec[0], 3) and (l_rec[1] or {}).get("w") == 1
       and abs((l_tim[0] or 0) - xbt_[1]) < 1e-9 and (l_tim[1] or {}).get("x") == round(xbt_[1], 3)
       and abs((l_rc[0] or 0) - 1.188) < 0.005 and l_none == (None, None)
       and abs((l_vast[0] or 0) - 4.158) < 0.005 and (l_vast[1] or {}).get("x") == round(l_vast[0], 3),
       f"a run teaches its card per share worker: the check's B parts on a RunPod A40 that sized itself -> {l_rec[1]} (its record's "
       f"9 vCPU and the 7.65 quota; RUNPOD_CPU_COUNT alone: the same), with their starts on the box: timed {l_tim[1]}; no share "
       f"known -> nothing learned ({l_none}); a box sized to its own share (Vast.ai, LOCKED) keeps its raw figure ({l_vast[1]})")

    # ---- 6. the 16+ vCPU "or" line (video-time item 11): the RTX 3090, else the L40S - only when faster per video, never the pick
    pick = dict(a40, **C.estimate(a40, frames, int(2.7e9), int(0.15e9), sp=fast))
    w39, w40 = _q_wide("RTX 3090", "NVIDIA GeForce RTX 3090", 0.50), _q_wide("L40S", "NVIDIA L40S", 1.09)
    r39, r40 = (dict(o_, **C.estimate(o_, frames, int(2.7e9), int(0.15e9), sp=fast)) for o_ in (w39, w40))
    ok(C.wide_line([r40, r39], pick) is r39 and C.wide_line([r40], pick) is r40 and C.wide_line([r39], dict(pick, min=r39["min"] + 0.4)) is None
       and C.wide_line([r39], None) is None and C.wide_line([dict(r39, wide=False, id="runpod:x")], pick) is None
       and CP.offer_class(w39) == "wide" and CP.offer_class(a40) == "gpu" and CP.wide_offer_id(w39["id"]) and not CP.wide_offer_id(a40["id"])
       and (r39["box_vcpu"], r39["jobs"], r39["workers"]) == (96, 3, 6) and r39["min"] < pick["min"],
       f"the 16+ vCPU line: the RTX 3090 first, the L40S when it is taken; none when it is not faster per video by a minute or there is no "
       f"pick; its box sizes itself on the 16 / 64 floor: 3 parts at once x 6 workers ({r39['min']} vs the pick's {pick['min']} min)")
    from studio.cloudprov import runpod as RPD
    rp, asked = RPD.RunPod("not-a-key"), []

    def fake_req(method, url, body=None, timeout=30, ok404=False):
        asked.append((method, (body or {}).get("query")))
        return 200, {"data": {"gpuTypes": [
            {"id": "NVIDIA A40", "displayName": "A40", "lowestPrice": {"uninterruptablePrice": 0.59, "stockStatus": "High"}},
            {"id": "NVIDIA GeForce RTX 3090", "displayName": "RTX 3090", "lowestPrice": {"uninterruptablePrice": 0.5, "stockStatus": "Low"}},
            {"id": "NVIDIA L40S", "displayName": "L40S", "lowestPrice": {"uninterruptablePrice": 1.09, "stockStatus": "None"}},
            {"id": "NVIDIA A100 80GB PCIe", "displayName": "A100", "lowestPrice": {"uninterruptablePrice": 1.19, "stockStatus": "High"}}]}}
    rp._req = fake_req
    keep_sizes = RPD._SIZES["ok"]                         # (this process may have met a refusal before: every case below starts fresh)
    RPD._SIZES["ok"] = True
    reg_, wide_ = rp.offers({"disk_gb": 40}), rp.wide_offers({"disk_gb": 40})
    q8 = ("query { gpuTypes { id displayName memoryInGb securePrice lowestPrice(input: {gpuCount: 1, secureCloud: true, minVcpuCount: 8, "
          "minMemoryInGb: 24}) { uninterruptablePrice stockStatus } } }")
    spec_ = {"label": "ytacloud-q", "image": "img", "disk_gb": 40, "env": {"BOX_DEADLINE": "1700000000"}}
    bw, b8 = rp.create_body(wide_[0], spec_) if wide_ else {}, rp.create_body(reg_[0], spec_) if reg_ else {}
    bx = rp._box({"id": "p1", "name": "ytacloud-q", "status": "RUNNING", "gpu": {"count": 1, "id": "NVIDIA A40", "memory": 50, "vcpuCount": 9}})
    bxn = rp._box({"id": "p2", "name": "ytacloud-q", "status": "RUNNING", "gpu": {"count": 1, "id": "x", "memory": "lots", "vcpuCount": True}})
    q8s = q8.replace("{ uninterruptablePrice stockStatus }", "{ uninterruptablePrice stockStatus minVcpu minMemory }")
    q16s = q8s.replace("minVcpuCount: 8, minMemoryInGb: 24", "minVcpuCount: 16, minMemoryInGb: 64")
    ok([q_ for _, q_ in asked] == [q8s, q16s] and RPD._Q == q8 and RPD._QS == q8s and RPD.price_query(8, 24) == q8
       and [o_["id"] for o_ in reg_] == ["runpod:NVIDIA GeForce RTX 3090", "runpod:NVIDIA A40"]
       and all(o_["size"] == "floor" and (o_["vcpu"], o_["min_vcpu"], o_["min_ram_gb"]) == (8, 8, 24) and not o_.get("wide") for o_ in reg_)
       and [o_["id"] for o_ in wide_] == ["runpod:NVIDIA GeForce RTX 3090@16"] and wide_[0]["gpu"] == "RTX 3090 (16+ vCPU)"
       and (wide_[0]["min_vcpu"], wide_[0]["min_ram_gb"], wide_[0]["wide"]) == (16, 64, True)
       and bw.get("gpu") == {"id": "NVIDIA GeForce RTX 3090", "count": 1, "minVcpuCountPerGpu": 16, "minRamPerGpu": 64}
       and b8.get("gpu") == {"id": "NVIDIA GeForce RTX 3090", "count": 1, "minVcpuCountPerGpu": 8, "minRamPerGpu": 24}
       and b8.get("env", {}).get("BOX_DEADLINE") == "1700000000" and (bx.vcpu, bx.ram_gb) == (9, 50.0) and "kind" not in bx
       and (bxn.vcpu, bxn.ram_gb) == (None, None),
       "RunPod: the regular price list asks the 8 / 24 floor + lowestPrice's minVcpu / minMemory (without them: the query as before, "
       "word for word); an answer without the two: its offers carry only that floor (size floor); the 16+ line = the SAME list "
       "asked with 16 / 64, the 3090 / L40S only (the L40S out of stock here); a 16+ create asks minVcpuCountPerGpu 16 / "
       "minRamPerGpu 64, a regular one 8 / 24; the create's env rides in its body; the pod's record gives its size (gpu.vcpuCount 9, "
       "memory 50 GB), garbage gives none")
    # the card's own size from that SAME price list (2026-11-30: lowestPrice's minVcpu / minMemory = the least a pod made with the
    # floor gets): both -> size "offer" (an A40 9 / 50 -> planned on 46.6 GiB before its first pod, a 3090 16 / 125); one missing, a
    # bool, a fraction, above 64 vCPU -> the floor; under the floor -> the floor. A GraphQL that refuses the two fields -> the query
    # as before at once (a 4xx or errors naming them: never asked again by this process; another error: only this time); a refused
    # key / RunPod down -> raised as before (never swallowed by the extra fields)

    def lp_(price, stock, **kw):
        return dict({"uninterruptablePrice": price, "stockStatus": stock}, **kw)
    sized_ans = {"data": {"gpuTypes": [
        {"id": "NVIDIA A40", "displayName": "A40", "lowestPrice": lp_(0.59, "High", minVcpu=9, minMemory=50)},
        {"id": "NVIDIA GeForce RTX 3090", "displayName": "RTX 3090", "lowestPrice": lp_(0.5, "Low", minVcpu=16.0, minMemory=125)},
        {"id": "NVIDIA RTX A5000", "displayName": "RTX A5000", "lowestPrice": lp_(0.27, "High", minVcpu=4, minMemory=12)},
        {"id": "NVIDIA RTX A4500", "displayName": "RTX A4500", "lowestPrice": lp_(0.28, "High", minVcpu=True, minMemory=31)},
        {"id": "NVIDIA RTX 4000 Ada Generation", "displayName": "RTX 4000 Ada", "lowestPrice": lp_(0.26, "High", minVcpu=9.5, minMemory=50)},
        {"id": "NVIDIA RTX A6000", "displayName": "RTX A6000", "lowestPrice": lp_(0.49, "High", minVcpu=96, minMemory=50)},
        {"id": "NVIDIA L40", "displayName": "L40", "lowestPrice": lp_(0.99, "High", minVcpu="16", minMemory=94)},
        {"id": "NVIDIA RTX 6000 Ada Generation", "displayName": "RTX 6000 Ada", "lowestPrice": lp_(0.77, "High", minVcpu=16)}]}}
    plain_ans = {"data": {"gpuTypes": [{"id": "NVIDIA A40", "displayName": "A40", "lowestPrice": lp_(0.59, "High")}]}}
    plan_, asked2 = [], []

    def fake_req2(method, url, body=None, timeout=30, ok404=False):
        asked2.append((body or {}).get("query"))
        step = plan_.pop(0) if plan_ else (200, sized_ans)
        if isinstance(step, Exception):
            raise step
        return step
    rp2 = RPD.RunPod("not-a-key")
    rp2._req = fake_req2

    def raised(fn):
        try:
            fn()
        except CP.CloudError as e:
            return type(e).__name__
        return None
    try:
        RPD._SIZES["ok"] = True
        so = {o_["gpu_id"]: o_ for o_ in rp2.offers({"disk_gb": 40})}
        sz = {g_.replace("NVIDIA ", ""): (o_["size"], o_["vcpu"], o_["ram_gb"]) for g_, o_ in so.items()}
        ps_a40 = C.pod_size(so["NVIDIA A40"], {})
        ps_a40l = C.pod_size(so["NVIDIA A40"], {"cards": {"runpod:A40": [{"vcpu": 32, "ram_gb": 125}]}})
        n_sized = len(asked2)
        plan_[:] = [CP.NoCapacity("RunPod refused (HTTP 400): Cannot query field \"minVcpu\" on type \"LowestPrice\".", status=400),
                    (200, plain_ans)]
        r400 = [(o_["size"], o_["vcpu"]) for o_ in rp2.offers({"disk_gb": 40})]
        a400, off400 = asked2[n_sized:], RPD._SIZES["ok"]
        n1 = len(asked2)
        plan_[:] = [(200, plain_ans)]
        rp2.offers({"disk_gb": 40})
        a400b = asked2[n1:]                                       # (this process never asks the two fields again)
        RPD._SIZES["ok"] = True
        n2 = len(asked2)
        plan_[:] = [(200, {"errors": [{"message": "Cannot query field \"minMemory\" on type \"LowestPrice\"."}], "data": None}),
                    (200, plain_ans)]
        rerr = [o_["size"] for o_ in rp2.offers({"disk_gb": 40})]
        aerr, offerr = asked2[n2:], RPD._SIZES["ok"]
        RPD._SIZES["ok"] = True
        n3 = len(asked2)
        plan_[:] = [(200, {"errors": [{"message": "Something went wrong"}]}), (200, plain_ans)]
        roth = [o_["size"] for o_ in rp2.offers({"disk_gb": 40})]
        aoth, onoth = asked2[n3:], RPD._SIZES["ok"]
        plan_[:] = [CP.BadKey("RunPod refused the key (HTTP 403)", status=403)]
        kbad = raised(lambda: rp2.offers({"disk_gb": 40}))
        n4 = len(asked2)
        plan_[:] = [CP.ProviderDown("RunPod did not answer (ConnectionError)")]
        kdown = raised(lambda: rp2.offers({"disk_gb": 40}))
        adown = asked2[n4:]                                       # (a connection that failed: raised at once, no 2nd call)
        sizes_on = RPD._SIZES["ok"]
        n5 = len(asked2)
        plan_[:] = [CP.ProviderDown("RunPod had a server error (HTTP 502)", status=502),
                    CP.ProviderDown("RunPod had a server error (HTTP 502)", status=502)]
        k5xx = raised(lambda: rp2.offers({"disk_gb": 40}))       # (RunPod down: both answer 5xx - raised, the fields kept)
        a5xx, on5xx = asked2[n5:], RPD._SIZES["ok"]
        n6 = len(asked2)
        plan_[:] = [CP.ProviderDown("RunPod had a server error (HTTP 500)", status=500), (200, plain_ans)]
        r5xx = [o_["size"] for o_ in rp2.offers({"disk_gb": 40})]
        a5ok, on5xx2 = asked2[n6:], RPD._SIZES["ok"]             # (that time only: the next list asks the two fields again)
        # (the real _req: RunPod's 5xx answer carries its status - never a connection that failed)
        e5 = rp2._server_error(503, {}, "POST", rp2.gql)
        einst = rp2._server_error(500, {"error": "There are no instances currently available"}, "POST", f"{rp2.base}/pods")
    finally:
        RPD._SIZES["ok"] = keep_sizes
        plan_.clear()
    ok(sz.get("A40") == ("offer", 9, 50.0) and sz.get("GeForce RTX 3090") == ("offer", 16, 125.0)
       and sz.get("RTX A5000") == ("offer", 8, 24.0) and sz.get("RTX A4500") == ("floor", 8, 24)
       and sz.get("RTX 4000 Ada Generation") == ("floor", 8, 24) and sz.get("RTX A6000") == ("floor", 8, 24)
       and sz.get("L40") == ("floor", 8, 24) and sz.get("RTX 6000 Ada Generation") == ("floor", 8, 24)
       and (ps_a40["vcpu"], ps_a40["ram_gb"], ps_a40["box_ram_gb"], ps_a40["src"]) == (9, 50.0, 46.6, "offer")
       and (ps_a40l["vcpu"], ps_a40l["src"]) == (9, "offer+learned"),
       f"the card's own size in the price list (minVcpu / minMemory): an A40 9 / 50 -> size offer -> planned on 46.6 GiB "
       f"before its first pod here (a learned bigger pod never raises it: the smaller wins); a 3090 16 / 125; under the floor -> "
       f"the floor; a bool, a fraction, above 64 vCPU, a text, one of the two missing -> the floor ({sz})")
    ok(r400 == [("floor", 8)] and a400 == [q8s, q8] and off400 is False and a400b == [q8]
       and rerr == ["floor"] and aerr == [q8s, q8] and offerr is False
       and roth == ["floor"] and aoth == [q8s, q8] and onoth is True
       and kbad == "BadKey" and kdown == "ProviderDown" and adown == [q8s] and sizes_on is True
       and k5xx == "ProviderDown" and a5xx == [q8s, q8] and on5xx is True and r5xx == ["floor"] and a5ok == [q8s, q8]
       and on5xx2 is True and isinstance(e5, CP.ProviderDown) and getattr(e5, "status", None) == 503
       and isinstance(einst, CP.NoCapacity) and einst.taken,
       f"a GraphQL that refuses the two fields: a 400 -> the query as before, at once (and never the fields again in this "
       f"process); a 200 whose errors name them -> the same; another 200 error or a 5xx answer -> the query as before this "
       f"time only (RunPod down answers it a 5xx too: raised as before); a refused key / a connection that failed -> raised as "
       f"before, no 2nd call ({a400} {aoth} {a5xx})")

    # ---- 7. whole fake runs: a floor-sized A40 run (its record learned) -> the learned run; an L40S-like run; the 16+ line + its run
    slug = make_project("_cloudst_q")
    mk = [{"gid": "NVIDIA A40", "name": "A40", "usd": 0.59, "vcpu": 9, "ram": 50, "size": "floor", "pod_vcpu": 9, "pod_ram": 50}]
    host = {"affinity": 96, "cpu.max": "765000 100000", "memory.max": 50000000000,
            "environ": {"PATH": "/usr/bin", "RUNPOD_API_KEY": secret, "RUNPOD_CPU_COUNT": "9", "YTA_HOSTKEY_B64": "QUJD"},
            "cpuinfo": "processor\t: 0\nmodel name\t: Intel(R) Xeon(R) Gold 6342 CPU @ 2.80GHz\n"}
    keep = C._j(spf, None, whole=True)
    mm0 = (C.UP_MEASURE_MIN_B, C.UP_MEASURE_MIN_S)

    def one_run(faults_, offer=None, quote_=True):
        fresh(slug)
        reset_fake(faults_)
        q_ = C.quote(slug) if quote_ else None
        o0_ = len(OUT.getvalue())
        r_ = do_run(slug, quote=False, offer_id=offer or (q_ or {}).get("pick"))
        out_ = OUT.getvalue()[o0_:]
        bs_ = list(FK.registry()["boxes"].values())
        ev__ = ""
        for b_ in bs_:
            try:
                ev__ += open(os.path.join(b_.get("work", ""), "events.log"), encoding="utf-8").read()
            except OSError:
                pass
        return q_, r_, out_, bs_, ev__
    try:
        C._put(spf, {})                                  # (a PC with no measured run yet)
        C.UP_MEASURE_MIN_B, C.UP_MEASURE_MIN_S = 1e5, 0.0   # (the test parts are ~1.5 MB: let their upload count as a measured run)
        q1, r1, out1, bs1, ev1 = one_run({"market": mk, "host": host})
        lg1 = C.ledger(slug)
        h1 = (lg1.get("history") or [{}])[-1]
        spa = C._speed()
        pk1 = next((o_ for o_ in q1["offers"] if o_["id"] == q1["pick"]), {})
        files1 = "".join(_read("projects", slug, "out", "cloud", n_) for n_ in ("run.json", "state.json", "quote.json"))
        shl = [l_ for l_ in out1.splitlines() if "the box's real CPU share" in l_]
        ok(r1 is True and (pk1.get("box_vcpu"), pk1.get("box_ram_gb"), pk1.get("size_src")) == (96, 22.4, "floor")
           and bs1 and bs1[0].get("env_box") == {} and (bs1[0].get("body") or {}).get("gpu", {}).get("minVcpuCountPerGpu") == 8
           and "[cloud] its box: no BOX_VCPU / BOX_RAM_GB sent - the box sizes itself (the pinned image's rule: the host's threads and "
               "its memory.max of 22.4 GiB - RunPod's 8 vCPU / 24 GB minimum the create asks for - this card's own size is not known "
               "before its first pod here)" in out1
           and "worker: 7 vCPU, 47 GB -> 1 part(s) at a time, NVENC" in ev1,
           f"a RunPod-shaped A40 (its price list: the 8 / 24 floor only): the quote plans the box's own rule on the floor, the create "
           f"sends no size, said in the log - its box sizes itself (this fake box = the repo's agent: its quota, 7) "
           f"({bs1[0].get('env_box') if bs1 else None})")
        ok(len(shl) == 1 and shl[0] == "[cloud] the box's real CPU share: a cgroup quota of 7.65 vCPU, RUNPOD_CPU_COUNT 9 (RunPod's "
                                        "vCPU for this pod), memory.max 46.6 GB; affinity 96 (the host's threads - never its share), "
                                        "Intel(R) Xeon(R) Gold 6342 CPU @ 2.80GHz - no BOX_VCPU was sent: it sizes itself"
           and (h1.get("box_vcpu"), h1.get("box_ram_gb"), h1.get("size_src"), h1.get("pod_vcpu"), h1.get("pod_ram_gb")) == (None, None, "floor", 9, 50.0)
           and (h1.get("share_seen") or {}).get("cpu_quota") == 7.65 and (h1.get("share_seen") or {}).get("runpod_cpu_count") == 9
           and [(c_.get("vcpu"), c_.get("ram_gb"), c_.get("quota")) for c_ in (spa.get("cards") or {}).get("runpod:A40") or []] == [(9, 50.0, 7.65)],
           f"... ONE line with the share it really got (read over ssh), kept in the run's history row with its record's 9 vCPU / "
           f"50 GB - and learned for the card ({shl})")
        parts1 = [lg1["parts"][k_] for k_ in sorted(lg1.get("parts") or {})]
        upr = spa.get("up_runs") or [{}]
        # (its seconds: ANY measured time counts - UP_MEASURE_MIN_S is 0 above. This asked for more than 1 s and the same ~1.6 MB took
        # 1.2 s on 2026-12-01 and 0.8 s on 12-02 on the same PC: a threshold a quick moment misses says nothing about the code)
        ok(parts1 and all(p_.get("workers") == C.box_workers(1, 7, 46.57) == 4 for p_ in parts1)
           and all(isinstance(p_.get("box_started"), float) and p_["box_started"] > 1e9 for p_ in parts1)
           and len(upr) == 1 and upr[0].get("mb", 0) > 1 and upr[0].get("s", 0) > 0 and h1.get("up", {}).get("mbps") == upr[0].get("mbps")
           and secret not in out1 + files1 + json.dumps(spa) and "QUJD" not in out1 + files1,
           f"... each part's ledger row has the Chrome workers it really ran (4, read on the box) and when it started there (its "
           f"job.json); the upload measured (MB, seconds: the speed file and the history row); the planted pod key nowhere on the PC "
           f"({[(p_.get('workers'), p_.get('box_started')) for p_ in parts1]} {upr})")
        q2_, r2, out2, bs2, ev2 = one_run({"market": mk, "host": host})
        pk2 = next((o_ for o_ in q2_["offers"] if o_["id"] == q2_["pick"]), {})
        ql2 = C.quote_lines(q2_)
        spb = C._speed()
        ok(r2 is True and (pk2.get("box_vcpu"), pk2.get("box_ram_gb"), pk2.get("size_src")) == (96, 46.6, "learned")
           and bs2 and bs2[0].get("env_box") == {} and "worker: 7 vCPU, 47 GB -> 1 part(s) at a time" in ev2
           and "the box sizes itself on the 9 vCPU this PC's last pods of this card had" in ql2[0] and pk2.get("up_measured")
           and any(l_.startswith("  upload: ") and "measured" in l_ for l_ in ql2)
           and len((spb.get("cards") or {}).get("runpod:A40") or []) == 2,
           f"... the NEXT quote of that card learned its pod: planned on its 50 GB (46.6 GiB), nothing sent; the upload is now the "
           f"measured one ({pk2.get('box_ram_gb')} {ql2[:1]})")
        # the two fail-soft reads in a WHOLE run (2026-12-02, the review): the share read and the workers read each fail (an ssh
        # error) on a box whose hello reports no share - the PUBLISHED image's hello (box_share stands in for it here): ONE "could
        # not be read" line and the run ends done; the card still learns the pod's record (9 / 50, no quota); no part row gets
        # "workers" (its learned x then uses the workers the estimate plans for that box)
        real_bs = C.box_share
        C.box_share = lambda h_: real_bs({k_: v_ for k_, v_ in (h_ or {}).items() if k_ not in C.SHARE_KEYS})
        try:
            qf, rf, outf, bsf, evf = one_run({"market": mk, "host": host, "transport": {"share_fail": 1, "workers_fail": 1}})
        finally:
            C.box_share = real_bs
        lgf = C.ledger(slug)
        hff = (lgf.get("history") or [{}])[-1]
        shf = [l_ for l_ in outf.splitlines() if "the box's real CPU share" in l_]
        cf = ((C._speed().get("cards") or {}).get("runpod:A40") or [{}])[-1]
        ok(rf is True and len(shf) == 1 and shf[0].startswith("[cloud] the box's real CPU share could not be read (TransportError: ")
           and shf[0].endswith(" - no BOX_VCPU was sent: it sizes itself") and (hff.get("share_seen") or {}).get("read") is False
           and (cf.get("vcpu"), cf.get("ram_gb"), cf.get("quota")) == (9, 50.0, None)
           and lgf.get("parts") and not [p_ for p_ in lgf["parts"].values() if "workers" in p_ or "box_started" in p_],
           f"a whole run whose share read AND workers read fail (an ssh error each; a hello without the share, as the published "
           f"image's): ONE line says the share could not be read, the run ends done, the card still learns the pod's record "
           f"(9 / 50, no quota), no part row gets workers or a start ({shf} {cf})")
        # one learned row per POD (card_kept - a resume's hello on the same box adds none): a run whose PC dies after its first part
        # (no teardown: its box stays alive), then its resume carries on with the SAME box - each says its share line once
        dq = C._speed()
        dq.pop("cards", None)
        C._put(spf, dq)
        real_td, real_dl, died = C.Run.teardown, C.Run.download, [0]

        def _die1(self_, k_, row_):
            real_dl(self_, k_, row_)
            died[0] += 1
            if died[0] == 1:
                raise KeyboardInterrupt("test: the PC dies after part 1")
        fresh(slug)
        reset_fake({"market": mk, "host": host})
        o0c = len(OUT.getvalue())
        C.Run.teardown, C.Run.download = (lambda self_, why: setattr(self_, "torn", True)), _die1
        try:
            do_run(slug)
        finally:
            C.Run.teardown, C.Run.download = real_td, real_dl
        for t_ in [t_ for t_ in threading.enumerate() if t_.name == "cloud-upload" and t_.is_alive()]:
            t_.join(120)                                  # (the dead run's uploader: nothing of it writes the ledger after this)
        outc1 = OUT.getvalue()[o0c:]
        rows_c1 = list((C._speed().get("cards") or {}).get("runpod:A40") or [])
        alive_c = len(live_boxes())
        # (review round 5: a start read with an earlier render never stays with a part downloaded again - every row gets a stale
        # one here and the resume's workers read fails: the parts it downloads lose theirs, the part already here keeps its own)
        lgx = C.ledger(slug)
        for r_ in (lgx.get("parts") or {}).values():
            r_["box_started"] = 1796000000.5
        C._put(C.run_path(slug), lgx)
        FK._put(os.path.join(os.environ["YTA_CLOUD_FAKE_DIR"], "faults.json"), dict(FK.faults(), transport={"workers_fail": 1}))
        o0c = len(OUT.getvalue())
        rres = do_run(slug, resume=True, quote=False)
        outc2 = OUT.getvalue()[o0c:]
        rows_c2 = list((C._speed().get("cards") or {}).get("runpod:A40") or [])
        n_sh = lambda t_: len([l_ for l_ in t_.splitlines() if "the box's real CPU share" in l_])   # noqa: E731
        stc = {k_: p_.get("box_started") for k_, p_ in (C.ledger(slug).get("parts") or {}).items()}
        ok(alive_c == 1 and rres is True and len(FK.registry()["boxes"]) == 1 and len(rows_c1) == 1 and len(rows_c2) == 1
           and n_sh(outc1) == 1 and n_sh(outc2) == 1 and (C.ledger(slug).get("box") or {}).get("card_kept") is True
           and not live_boxes() and len(stc) > 1 and stc.get("1") == 1796000000.5 and not [k_ for k_, v_ in stc.items() if k_ != "1" and v_],
           f"one learned row per POD: a run whose PC dies after part 1 (its box alive) learns the card once; its resume carries on "
           f"with the SAME box (no 2nd box) - its hello reads the share again (one line) but adds no 2nd row (card_kept); the parts "
           f"it downloads keep no earlier start ({len(rows_c1)} -> {len(rows_c2)} rows, {len(FK.registry()['boxes'])} box, {stc})")
        mk2 = [{"gid": "NVIDIA L40S", "name": "L40S", "usd": 1.09, "vcpu": 32, "ram": 125}]
        q3, r3, out3, bs3, ev3 = one_run({"market": mk2})
        pk3 = next((o_ for o_ in q3["offers"] if o_["id"] == q3["pick"]), {})
        j3 = min(3, int(q3.get("parts") or 1))            # (the quote of an unbuilt edit forecasts its parts from the plan)
        e3 = C.estimate(pk3, [60, 45, 30], int(1.5e6), int(0.5e6)) if pk3 else {}
        ok(r3 is True and bs3 and bs3[0].get("env_box") == {} and "worker: " in ev3
           and (pk3.get("jobs"), pk3.get("workers"), pk3.get("box_vcpu")) == (j3, C.box_workers(j3, 96, 116.4), 96)
           and (e3.get("jobs"), e3.get("workers")) == (3, C.box_workers(3, 96, 116.4)) and e3.get("workers") == 8
           and "the box's real CPU share: no cgroup CPU quota, no RUNPOD_CPU_COUNT, no memory.max - no BOX_VCPU was sent: it sizes "
               "itself" in out3,
           f"an L40S-like offer (32 vCPU / 125 GB): no size in the create env, planned as its box runs: 3 parts at once x 8 for its 3 "
           f"built parts ({e3.get('jobs')} x {e3.get('workers')}; the forecast of {q3.get('parts')} part: {pk3.get('jobs')} x "
           f"{pk3.get('workers')}); a box whose share reads nothing says so in its one line")
        # the 16+ vCPU line on a long video (the quote's forecast: 3 parts of 20 min / 3), then a run on it and its fallbacks
        mk3 = [{"gid": "NVIDIA GeForce RTX 3090", "name": "RTX 3090", "usd": 0.50, "vcpu": 16, "ram": 64, "size": "floor", "pod_vcpu": 16, "pod_ram": 125},
               {"gid": "NVIDIA A40", "name": "A40", "usd": 0.59, "vcpu": 9, "ram": 50, "size": "floor", "pod_vcpu": 9, "pod_ram": 50},
               {"gid": "NVIDIA L40S", "name": "L40S", "usd": 1.09, "vcpu": 32, "ram": 125, "size": "floor", "pod_vcpu": 32, "pod_ram": 125}]
        C._put(spf, {"up_runs": [{"mbps": 100.0}]})       # (a fast measured upload: the render decides)
        slug_l = make_project("_cloudst_ql")
        plan_l = {"shots": [{"id": i + 1, "start": i * 28.0, "kind": "card", "text": f"s{i}"} for i in range(42)], "title": "long"}
        json.dump(plan_l, open(os.path.join(PROJ, slug_l, "plan.json"), "w"))
        json.dump({"duration": 1199.6, "audio": "", "words": []}, open(os.path.join(PROJ, slug_l, "words.json"), "w"))
        from app import cloudexport_api as API
        wcalls = lambda: [c_ for c_ in FK.registry().get("calls", []) if c_.get("op") == "wide_offers"]   # noqa: E731
        # LOCKED as shipped (2026-11-28 - the owner's rule: locked until tested; no pod has been made with the 16 / 64 floor yet):
        # no 16+ price call, no 16+ line in the quote, a run on a 16+ offer (an old tester's quote) refused by the run itself
        with wide_on(False):
            fresh(slug_l)
            reset_fake({"market": mk3, "wide": {"NVIDIA GeForce RTX 3090": "High", "NVIDIA L40S": "Low"}})
            q0 = C.quote(slug_l)
            n0 = len(wcalls())
            qq = C._j(C.quote_path(slug_l), {}) or {}
            w0 = next(o_ for o_ in FK.FakeProvider("runpod").wide_offers({"disk_gb": 40}) if o_["gpu_id"] == "NVIDIA GeForce RTX 3090")
            fr0, up0_, first0, _ = C._plan_parts(slug_l)
            qq["offers"] = list(qq.get("offers") or []) + [dict(w0, **C.estimate(w0, fr0, up0_, first0))]
            C._put(C.quote_path(slug_l), qq)
            try:
                C.Run(slug_l, w0["id"]).offers_to_try()
                got = "no refusal"
            except C.Refused as e:
                got = str(e)
            ok(C.WIDE_UNLOCKED is False and not C.wide_open() and q0["offers"] and q0["pick"] and n0 == 0
               and not [o_ for o_ in q0["offers"] if CP.offer_class(o_) == "wide"]
               and not [l_ for l_ in C.quote_lines(q0) if l_.startswith("  or ")] and "16+" not in C.no_new_ask_line(q0)
               and got == C.WIDE_LOCKED_MSG and not FK.registry().get("boxes"),
               f"shipped LOCKED (WIDE_UNLOCKED False, no tester switch): a 20-min video's quote asks no 16+ price list ({n0} calls) "
               f"and shows no 16+ line; a run on a 16+ offer is refused by the run itself, nothing created ({got[:80]})")
            # ... and the console refuses `run` / `resume --offer <a 16+ offer>` BEFORE the run - its local build of the parts and
            # any provider call - as it does the locked CPU box (2026-12-02, the review: only the run refused it, after the build)
            real_run_, called_ = C.run, []
            C.run = lambda *a_, **k_: called_.append(a_) or True
            try:
                o0w = len(OUT.getvalue())
                rc16 = (C.main([slug_l, "run", "--yes", "--offer", "runpod:NVIDIA GeForce RTX 3090@16"]),
                        C.main([slug_l, "resume", "--yes", "--offer", "runpod:NVIDIA L40S@16"]))
                out16 = OUT.getvalue()[o0w:]
            finally:
                C.run = real_run_
            ok(rc16 == (1, 1) and not called_ and out16.count(f"[cloud] STOPPED: {C.WIDE_LOCKED_MSG}") == 2
               and not FK.registry().get("boxes"),
               f"... and the console refuses `run` / `resume --offer <a 16+ offer>` before the run, its local build and any provider "
               f"call - as the locked CPU box ({rc16})")
        # the tester's switch (YTA_CLOUD_WIDE_UNLOCK=1 - the builder's PC, for its paid check): the line, its fallbacks, its run
        with wide_on():
            real_run_, called_ = C.run, []
            C.run = lambda *a_, **k_: called_.append(a_) or True
            try:
                rc16o = C.main([slug_l, "run", "--yes", "--offer", "runpod:NVIDIA GeForce RTX 3090@16"])
            finally:
                C.run = real_run_
            ok(rc16o == 0 and len(called_) == 1 and called_[0][1] == "runpod:NVIDIA GeForce RTX 3090@16",
               f"... the tester's switch on: the console hands a 16+ offer to the run (its own checks decide) ({rc16o} {called_[:1]})")
            fresh(slug_l)
            reset_fake({"market": mk3, "wide": {"NVIDIA GeForce RTX 3090": "High", "NVIDIA L40S": "Low"}})
            qw = C.quote(slug_l)
            qwl = C.quote_lines(qw)
            wl = [o_ for o_ in qw["offers"] if CP.offer_class(o_) == "wide"]
            pkw = next((o_ for o_ in qw["offers"] if o_["id"] == qw["pick"]), {})
            orw = [l_ for l_ in qwl if l_.startswith("  or runpod:NVIDIA GeForce RTX 3090@16: RTX 3090 (16+ vCPU) at ")]
            ok(qw["parts"] == 3 and pkw.get("id") == "runpod:NVIDIA GeForce RTX 3090"
               and [o_["id"] for o_ in wl] == ["runpod:NVIDIA GeForce RTX 3090@16"]
               and qw["pick"] != wl[0]["id"] and wl[0]["min"] < pkw["min"] and len(orw) == 1 and "FASTER per video than the pick" in orw[0]
               and "3 parts at once x 6 Chrome workers - the box sizes itself on the 16-vCPU floor the create asks for" in orw[0]
               and "16+ vCPU \"or\" line: only another free 16+ vCPU box" in C.no_new_ask_line(qw)
               and API._offer_view(wl[0]).get("wide") is True and "wide" not in API._offer_view(pkw)
               and "kind" not in API._offer_view(wl[0]),
               f"opened by the tester's switch - a 20-min video: the 16+ vCPU RTX 3090 is an 'or' line with its own minutes "
               f"({wl[0]['min'] if wl else '?'} vs the pick's {pkw.get('min')}), never the pick (the regular 3090 is); the page's view "
               f"marks it; what starts without a new ask names it ({orw[:1]})")
            reset_fake({"market": mk3, "wide": {"NVIDIA GeForce RTX 3090": "none", "NVIDIA L40S": "Low"}})
            qw2 = C.quote(slug_l)
            reset_fake({"market": mk3, "wide": "down"})
            qw3 = C.quote(slug_l)
            reset_fake({"market": mk3})
            qw4 = C.quote(slug_l)
            ok([o_["id"] for o_ in qw2["offers"] if CP.offer_class(o_) == "wide"] == ["runpod:NVIDIA L40S@16"]
               and not [o_ for o_ in qw3["offers"] if CP.offer_class(o_) == "wide"] and qw3["pick"] == qw["pick"] and not qw3["errors"]
               and not [o_ for o_ in qw4["offers"] if CP.offer_class(o_) == "wide"] and qw4["pick"] == qw["pick"],
               "... the 3090 taken: the L40S's 16+ line; that price list down: no 16+ line, the regular offers and no error line "
               "(fail-soft); none in stock: no line")
            # a run on the 16+ card: its create asks the 16 / 64 floor; taken -> only another 16+ box (never the regular 3090 at that
            # price)
            C._put(spf, {})
            fresh(slug)
            reset_fake({"market": mk3, "wide": {"NVIDIA GeForce RTX 3090": "High", "NVIDIA L40S": "High"}, "prices": {"L40S": 0.52},
                        "create": ["500_noinst"]})
            qr = C.quote(slug)
            if not any(o_["id"] == "runpod:NVIDIA GeForce RTX 3090@16" for o_ in qr["offers"]):    # (a short video: not faster - put it in)
                w_ = next(o_ for o_ in FK.FakeProvider("runpod").wide_offers({"disk_gb": qr["disk_gb"]})
                          if o_["gpu_id"] == "NVIDIA GeForce RTX 3090")
                fr_, up_, first_, _ = C._plan_parts(slug)
                qr["offers"].append(dict(w_, **C.estimate(w_, fr_, up_, first_)))
                C._put(C.quote_path(slug), qr)
            o0 = len(OUT.getvalue())
            r4 = do_run(slug, quote=False, offer_id="runpod:NVIDIA GeForce RTX 3090@16")
            out4 = OUT.getvalue()[o0:]
            bs4 = list(FK.registry()["boxes"].values())
            creates = [c_ for c_ in FK.registry().get("calls", []) if c_.get("op") == "create"]
            b4 = bs4[0] if bs4 else {}
            h4 = (C.ledger(slug).get("history") or [{}])[-1]
            ok(r4 is True and len(bs4) == 1
               and (b4.get("body") or {}).get("gpu") == {"id": "NVIDIA L40S", "count": 1, "minVcpuCountPerGpu": 16, "minRamPerGpu": 64}
               and b4.get("env_box") == {} and b4.get("gpu") == "L40S (16+ vCPU)" and h4.get("wide") is True
               and "no free RTX 3090 (16+ vCPU) at RunPod right now" in out4 and len(creates) == 1,
               f"a run on the 16+ RTX 3090: taken -> the 16+ L40S (+4 % - within the +10 %), made with minVcpuCountPerGpu 16 / "
               f"minRamPerGpu 64 (no size in its env) - never the regular RTX 3090 at the price said yes to "
               f"({b4.get('gpu')}, {b4.get('env_box')})")
            fresh(slug)
            reset_fake({"market": mk3, "wide": {"NVIDIA GeForce RTX 3090": "High", "NVIDIA L40S": "High"}, "prices": {"L40S": 0.52},
                        "create": ["500_noinst"]})
            C.quote(slug)
            r5 = do_run(slug, quote=False, offer_id="runpod:NVIDIA GeForce RTX 3090")
            b5 = (list(FK.registry()["boxes"].values()) or [{}])[0]
            ok(r5 is True and (b5.get("body") or {}).get("gpu", {}).get("minVcpuCountPerGpu") == 8 and b5.get("gpu") == "L40S"
               and not CP.wide_offer_id(b5.get("label")) and "@16" not in json.dumps(C.ledger(slug).get("box") or {}),
               f"... and a regular run's fallback is a regular card (the L40S at the 8 floor), never a 16+ box ({b5.get('gpu')})")
    finally:
        C.UP_MEASURE_MIN_B, C.UP_MEASURE_MIN_S = mm0
        C._put(spf, keep if isinstance(keep, dict) else {})
        reset_fake()

    # ---- 8. the page (node): the upload line (measured / the estimate, with its speed); the 16+ card never the main button
    page = _read("app", "static", "index.html")
    node = shutil.which("node")
    cuts = [(page.find("function clUsd("), page.find("function clPaint("))]
    if ok(bool(node) and all(0 <= a_ < b_ for a_, b_ in cuts), "node + the page's offer script found"):
        srcf, harness = os.path.join(TMP, "q_page.js"), os.path.join(TMP, "q_run.js")
        with open(srcf, "w", encoding="utf-8") as fh:
            fh.write("\n".join(page[a_:b_] for a_, b_ in cuts))
        gq = {"id": "runpod:NVIDIA A40", "provider": "runpod", "gpu": "A40", "vcpu": 8, "ram_gb": 24, "usd_h": 0.59, "min": 40,
              "usd": 0.4, "worst_usd": 1.5, "cap_min": 110, "up_gb": 1, "up_min": 27, "up_mbps": 5.0, "up_measured": False}
        wq_ = dict(gq, id="runpod:NVIDIA GeForce RTX 3090@16", gpu="RTX 3090 (16+ vCPU)", usd_h=0.5, min=25, wide=True)
        mq = dict(gq, up_mbps=6.1, up_measured=True)
        sq = dict(gq, up_mbps=0.04, up_measured=True)    # (review r3: a measured figure under 0.05 - the page read it as 0)
        with open(harness, "w", encoding="utf-8") as fh:
            fh.write(r"""
const fs = require("fs");
global.t = (k, p) => k + (p ? JSON.stringify(p) : ""); global.th = global.t; global.esc = s => String(s);
global.I18N = {money: x => "$" + Number(x).toFixed(2),
               num: (x, o) => (o && o.maximumFractionDigits != null ? String(+Number(x).toFixed(o.maximumFractionDigits)) : String(x))};
eval(fs.readFileSync(process.argv[2], "utf8"));
const G = JSON.parse(process.argv[3]), W = JSON.parse(process.argv[4]), M = JSON.parse(process.argv[5]), S = JSON.parse(process.argv[6]);
const both = clOffers({keys: [{set: true}], quote: {offers: [W, G], pick: G.id}}, false);
const nopick = clOffers({keys: [{set: true}], quote: {offers: [W, G], pick: null}}, false);
const meas = clOffers({keys: [{set: true}], quote: {offers: [M], pick: M.id}}, false);
const slow = clOffers({keys: [{set: true}], quote: {offers: [S], pick: S.id}}, false);
console.log(JSON.stringify({both, nopick, meas, slow}));
""")
        pr = subprocess.run([node, harness, srcf, json.dumps(gq), json.dumps(wq_), json.dumps(mq), json.dumps(sq)], capture_output=True,
                            text=True, encoding="utf-8", errors="replace", timeout=60)
        try:
            R = json.loads(pr.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            R = {"err": (pr.stdout + pr.stderr)[-300:]}
        both, nopick, meas, slow = R.get("both") or "", R.get("nopick") or "", R.get("meas") or "", R.get("slow") or ""
        prim = re.search(r'class="primary"[^>]*data-off="([^"]+)"', both)
        prim2 = re.search(r'class="primary"[^>]*data-off="([^"]+)"', nopick)
        ok(prim and prim.group(1) == gq["id"] and prim2 and prim2.group(1) == gq["id"] and both.count("idx.cl.alt{") == 1
           and 'idx.cl.assumed{"mbps":"5"}' in both and 'idx.cl.up_measured{"mbps":"6.1"}' in meas and "idx.cl.assumed" not in meas
           and 'idx.cl.up_measured{"mbps":"0.04"}' in slow,
           f"the page (node): the regular card is the main button, the 16+ one an 'or' button (also when the quote names no pick); ONE "
           f"line names the upload speed - the estimate's or the measured one (a measured 0.04 as 0.04, never 0) "
           f"{R.get('err', '')[:200]}")
    langs = {c_: json.loads(_read("app", "static", "i18n", c_ + ".json") or "{}") for c_ in ("en", "de", "es", "pt-BR", "fr", "nl", "ar")}
    badq = [f"{c_}:{k_}" for c_, d_ in langs.items() for k_ in ("idx.cl.assumed", "idx.cl.up_measured")
            if "{mbps}" not in (d_.get(k_) or "") or "20 " in (d_.get(k_) or "") or (c_ != "en" and d_.get(k_) == langs["en"].get(k_))]
    ok(not badq and "measured on your earlier cloud renders" in langs["en"]["idx.cl.up_measured"] and "estimate" in langs["en"]["idx.cl.assumed"],
       f"the upload line's 2 texts in all 7 languages, translated, with {{mbps}} - no '20 Mbit/s' left {badq}")
    # What's new: ONE Fix entry in plain words - and no word of the LOCKED 16+ vCPU line (its own line comes with its unlock)
    wnq = [e_ for e_ in json.loads(_read("library", "whatsnew.json") or "[]") if e_.get("id") == "2026-11-28-cloud-quote-share"]
    txq = json.dumps(wnq, ensure_ascii=False)
    ok(len(wnq) == 1 and wnq[0].get("title", "").startswith("Fix:") and len(wnq[0].get("items") or []) >= 2 and wnq[0].get("try")
       and all(w_ in txq for w_ in ("upload", "estimate", "processor", "workers"))
       and not any(w_ in txq for w_ in (".py", "studio.", "BOX_VCPU", "BOX_RAM_GB", "UNLOCK", "16 or more", "16+", "RTX 3090", "L40S")),
       "What's new: one Fix entry (2026-11-28-cloud-quote-share) in plain words - the measured / estimated upload, the processor "
       "share, the workers - and nothing of the locked 16+ vCPU line")
    ske = _read(".claude", "skills", "editor-export", "SKILL.md")
    skb = next((l_ for l_ in ske.splitlines() if l_.startswith("- **What the quote's minutes rest on")), "")
    ok("BOX_VCPU" in skb and "ESTIMATED" in skb and "LOCKED until its real test" in skb and "YTA_CLOUD_WIDE_UNLOCK=1" in skb
       and "never set it for a member" in skb and "ESTIMATED before this PC's first cloud render"
       in _read(".claude", "skills", "make-video", "SKILL.md"),
       "the editor-export skill: what the minutes rest on (BOX_VCPU, the share line, the upload line, the 16+ line LOCKED - a "
       "tester's switch only); make-video step 5's offer says the upload line (measured / ESTIMATED) with the price")

    # ---- 9. the CPU path unchanged: its real size, its own env, never a GPU's share rule
    oc = CP.Offer(_q_offer("CPU 32 vCPU (Gen 3)", "x", 32, 128, 1.2855), id="runpod:cpu3g-32", kind="cpu", cpu_id="cpu3g")
    ecpu = C.estimate(oc, frames, int(0.6e9), int(0.1e9), sp=fast)
    ec2 = C.estimate(oc, [1801] * 2, int(0.6e9), int(0.1e9), sp=fast)    # (a 2-part video: its fewest workers, as before)
    want2 = C.part_seconds(1801, C.box_workers(3, 32, 128), C.SERVER_X, "cpu")
    ok((ecpu["box_vcpu"], ecpu["box_ram_gb"], ecpu["jobs"], ecpu["workers"]) == (32, 128.0, 3, 7) and CP.offer_class(oc) == "cpu"
       and (ec2["jobs"], ec2["workers"]) == (3, 7) and C.box_workers(2, 32, 128) != 7
       and abs(ec2["min"] - (C.BOOT_MIN + 1 + max(0.6e9 * 8 / 100e6 / 60, 0.1e9 * 8 / 100e6 / 60 + want2 / 60)
                             + 1801 * C.BYTES_PER_FRAME * 8 / (C.DOWN_MBPS_DEFAULT * 1e6) / 60 + 0.5)) < 0.11
       and C.cpu_box_env(oc, [60], sp={})["BOX_VCPU"] == "32" and C.cpu_box_env(oc, [60], sp={})["BOX_RAM_GB"] == "128",
       "the box without a graphics card (LOCKED) keeps its offer's real size: 32 vCPU / 128 GB, 3 parts x 7 workers, BOX_VCPU 32 "
       "(never 85 %) - and its estimate is unchanged (a 2-part video still at its fewest workers: 7, never the GPU box's 'fewer "
       f"parts = more workers' rule) ({ec2['jobs']} x {ec2['workers']}, {ec2['min']} min)")


def main():
    try:
        for t in [test_l, test_g, test_k, test_a, test_n, test_u, test_h, test_t, test_s, test_b, test_c, test_r, test_e, test_v, test_o, test_x,
                  test_m, test_q, test_d, test_p, test_w, test_f]:
            try:
                t()
            except Exception as e:                            # noqa: BLE001
                import traceback
                traceback.print_exc()
                ok(False, f"{t.__name__} raised {type(e).__name__}: {e}")
    finally:
        reset_fake()
        try:
            os.remove(NP_ENV)                                 # (a copy of this PC's .env: never kept, also with CLOUD_KEEP)
        except OSError:
            pass
        if not os.environ.get("CLOUD_KEEP"):
            for s in MADE:
                for d in [os.path.join(PROJ, s)] + glob.glob(os.path.join(PROJ, glob.escape(s) + "_p*")):
                    _rm(d)
            shutil.rmtree(TMP, ignore_errors=True)
    sys.stdout = sys.__stdout__
    print(f"\n{'ALL OK' if not BAD else 'FAILED'} ({N[0]} checks{', ' + str(len(BAD)) + ' failed' if BAD else ''})")
    for b in BAD:
        print("  FAILED:", b)
    return 0 if not BAD else 1


if __name__ == "__main__":
    sys.exit(main())
