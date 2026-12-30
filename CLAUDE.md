# The Reaper (Auto B-Roll Studio) - instructions for Claude

The Reaper is proprietary software by **Papa Tahibou TALL**. Only people who have received a personal signed licence file
(`yta_licence.key`) from him may use it.

## Installing for a new member
1. When the member asks you to "set up the tool", use the `pc-setup` skill. On Windows it runs
   `powershell -ExecutionPolicy Bypass -File setup.ps1 -License "<path to their .key file>"`, and on macOS it runs `bash setup.sh`.
2. Only the member accepts the licence: they type `I AGREE` themselves in `accept-license.txt`.
3. The licence file comes from Papa Tahibou TALL. Never create, edit or copy a licence, and never use another person's.
4. The member adds their own keys to `.env`: a free Gemini key, plus ElevenLabs or ai33 for voices if they want. Never
   print the contents of `.env`.
5. Asset packs (`library/`) are not in this repository. Follow `library/README.md`.

## Using the studio
- Start it with `start_app.ps1` (Windows) or `start_app.sh` (macOS), then open http://localhost:8765.
- The skills in `.claude/skills` describe every desk: make-video, video-reaper, script-reaper, shorts-studio,
  thumbnails, youtube-post, and the others.
- The rules in `.claude/rules` always apply.
