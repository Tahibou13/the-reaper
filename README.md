Turn a **voice-over** into an edited faceless YouTube video: real B-roll footage and photos matched to what's being said, jump-cut zooms, light-leak transitions, animated text overlays timed to the speech, sound effects, and website-screenshot cards. Built to be driven by **Claude Code**.

Pipeline: transcribe (WhisperX) → shot plan (Gemini, or Claude in a session) → find footage (Creative-Commons YouTube, Wikimedia, Openverse photos) → **review** → compose (HyperFrames HTML/GSAP) → render in parts → join.

## Setup (macOS or Windows)

Works on **macOS (Apple Silicon / Intel)** and **Windows 10/11**. The easiest way: open this folder in **Claude Code** (the Claude console) and say *"set up the tool"* - Claude runs the right setup for your computer.

1. Clone the repo, then **inside the repo folder**:
   - **macOS** (Terminal): `bash setup.sh` - installs Homebrew, Python 3.12, FFmpeg and Node.js if missing.
   - **Windows** (PowerShell): `powershell -ExecutionPolicy Bypass -File setup.ps1` - installs them with winget.

   Both create `.venv`, install the Python packages (WhisperX pulls PyTorch, a large download), run `npm install` for the HyperFrames renderer, download its headless Chrome, and create `.env`.
2. **Gemini key** (free): get one at https://aistudio.google.com/apikey and paste it into `.env` after `GEMINI_API_KEY=` (or in the studio's Gemini keys box). More keys: `GEMINI_API_KEY_2=` ... `_9=` - the tool switches when one's daily limit is used up; keys from one Google Cloud project share one limit.
3. **YouTube cookies** (needed, YouTube blocks anonymous downloads):
   - In Chrome, install the extension **"Get cookies.txt LOCALLY"**.
   - Open youtube.com while signed in (a secondary Google account is safer), click the extension → **Export**.
   - Save the file as `cookies.txt` in the repo root. It is git-ignored — never share or commit it.
4. **Effects (optional)**: put your own sound effects, light-leak flashes and grid backdrops in `library/` — see `library/README.md`. Without them the tool works, just without SFX/flashes.
5. Check everything: `.venv/bin/python -m studio.preflight` (Mac) or `.venv\Scripts\python.exe -m studio.preflight` (Windows).

## Make a video - in the Claude console

Open the folder in Claude Code and:
- **Clone a style with the Video Reaper**: give Claude any YouTube video whose editing you love. It studies it frame by frame, rebuilds it as your own style, and keeps it in your library.
- **Or use a ready-made style** (Discovery, Documentary, Deep Dive, Car Investigation, Movie Explainer, Top List, Consumer News, Car Industry): send Claude your voice-over and say *"make my video"*.

The catalog page shows every style with its preview and your progress: `bash start_app.sh` (Mac) or `powershell -ExecutionPolicy Bypass -File start_app.ps1` (Windows), then open **http://localhost:8765**.

### On the page

Open **http://localhost:8765** and follow the 4 steps:

1. **Niche**: pick the kind of channel the video is for.
2. **Format**: long-form 16:9 (Shorts / Reels coming soon).
3. **Style**: every style has a preview reel (hover to play, click to watch full size) and a link to a channel in that niche. Pick the look you want.
4. **Voice-over**: upload your narration (mp3/wav/m4a), **or** paste your script and let **[Voicebox](https://github.com/jamiepine/voicebox)** read it. Voicebox is free and runs on your own computer: install it from [voicebox.sh](https://voicebox.sh), open it, pick or clone a voice, and the app finds it automatically.

Then follow the live progress under **My videos**: current stage, overall %, time left and the log. A 20-minute voice-over takes roughly: transcription 5–15 min (CPU), footage search ~1 h, render ~1–1.5 h.

### Styles

| Style | Niche | Look |
|---|---|---|
| **Consumer News** | Consumer & retail news (Costco, Walmart, airlines, product changes) | first-hand phone footage, vertical clips on a blurred fill, numbered countdown labels, word tags, price pops, Reddit cards, product cutouts, zoom-smash transitions |
| **Top List** | Top 10-20 countdowns of unusual things | polaroid item cards, whip-blur cuts, yellow fact boxes, source tags, waving flags, money rain, paper galleries, sepia teaser |
| **Car Industry** | Car industry reports (engines, recalls, prices, specs) | navy grid, blur-pop cards with labels, counted numbers, step titles, article pages, press clippings, quotes |

**Leave "Skip manual review" unticked and let Claude review.** The job pauses at *Your review*; in Claude Code say *"review the job at localhost:8765 and approve it"*. Claude follows `CLAUDE.md` and its make-video skill (`.claude/skills/make-video/SKILL.md`): looks at every contact sheet, replaces bad clips, fills gaps, approves, then checks the final video.

The video lands in `projects/<name>/out/<name>.mp4`, with `CREDITS.md` next to it (Creative-Commons clips need credit in your video description).

## Using it with Claude Code

Open Claude Code in this folder. `CLAUDE.md` (the core every session reads) and its skills in `.claude/skills/` hold the full playbook: the make-video skill has the 5-step process, the review checklist and every known pitfall (YouTube rate limits, Gemini 503s, render size limits). Useful commands Claude uses:

| Command | What it does |
|---|---|
| `python -m studio.preflight` | checks disk space, cookies, tools, effects |
| `python -m studio.review sheets <slug>` | contact sheets of every clip → `projects/<slug>/rv_N.jpg` |
| `python -m studio.review fill <slug> 3,7,12` | fill bad/empty shots with on-topic clips already in the job |
| `python -m studio.fetch <slug> 3,7,12` | re-search footage for specific shots |
| `python -m studio.hf_build <slug>` | compose a project into HyperFrames HTML |

## Good to know

- **Niche subjects** (a specific product brand, a small company) have little free footage: expect generic-but-related shots and some repeats. Your own photos fix that.
- **YouTube rate limits**: the fetcher is deliberately slow (pauses between searches). If you see "Sign in to confirm you're not a bot", re-export `cookies.txt` or wait ~1 hour.
- **Gemini free tier** is often busy (503) — the tool retries and rotates models automatically.
- **Licensing**: footage is filtered to Creative-Commons YouTube videos and CC photos; you are still responsible for credits and for checking anything you monetise.
- The old one-command FFmpeg pipeline (`main.py`, `editor.py`, …) is still here but the web app + `studio/` is the maintained path.
