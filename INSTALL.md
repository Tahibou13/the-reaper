# Installing The Reaper

You need a **personal licence file** (`yta_licence.key`) from Papa Tahibou TALL. Without it, the studio does not start.

## The easy way: ask Claude
1. Install **Claude Code**, either the desktop app (Code tab) or the `claude` command line.
2. Paste this into Claude:

   > Clone https://github.com/Tahibou13/the-reaper into a folder named AutoBRoll in my user folder, open it,
   > and set up the tool. My licence file is at `<path to yta_licence.key>`.

3. Claude installs Python, FFmpeg, Node.js and the packages. This takes 20-40 minutes, because PyTorch is a large download.
   When the setup asks, **you type `I AGREE` yourself** to accept the licence.
4. Get a free Gemini key at https://aistudio.google.com/apikey and give it to Claude, or paste it into the studio's
   Gemini keys box.
5. Start the studio and open http://localhost:8765.

## By hand (Windows)
```powershell
git clone https://github.com/Tahibou13/the-reaper "$HOME\AutoBRoll"
cd "$HOME\AutoBRoll"
powershell -ExecutionPolicy Bypass -File setup.ps1 -License "C:\path\to\yta_licence.key"
```
On macOS, run `bash setup.sh` instead, then copy the licence file into the folder.

## Updating
Run `git pull` in the folder, or ask Claude to "update".
