# One-time setup for Auto B-Roll Studio on Windows 10/11.
# Run in PowerShell from the repo folder:   powershell -ExecutionPolicy Bypass -File setup.ps1
# Claude can run it for the member (2026-11-07): the member accepts the license by typing I AGREE in accept-license.txt (setup opens
# it in Notepad and waits until it is saved), and Claude passes the licence the member gave it:  setup.ps1 -License "<path-to-.key-file>"
param([string]$License = "")
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
function Has($cmd) { return [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }
function RefreshPath { $env:Path = [Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [Environment]::GetEnvironmentVariable("Path","User") }

Write-Host ""
Write-Host "================================ LICENSE NOTICE ================================" -ForegroundColor Red
Write-Host " Auto B-Roll Studio (c) Papa Tahibou TALL. Proprietary software, NOT open source." -ForegroundColor Yellow
Write-Host " Licensed to people issued a valid personal licence by Papa Tahibou TALL." -ForegroundColor Yellow
Write-Host " Sharing a licence or access outside the issued-user list is not allowed. See the" -ForegroundColor Yellow
Write-Host " full licence terms in LICENSE." -ForegroundColor Yellow
Write-Host "================================================================================" -ForegroundColor Red
$runSelf = "Only you can accept the license: open PowerShell yourself in this folder and run  powershell -ExecutionPolicy Bypass -File setup.ps1"
$acceptFile = Join-Path $PSScriptRoot "accept-license.txt"
function Norm($s) { return ((("$s" -replace '[^A-Za-z\s]', '') -replace '\s+', ' ').Trim()).ToUpper() }   # quotes, dots, spaces, case are fine
function Accepted { if (-not (Test-Path $acceptFile)) { return $false }; foreach ($l in (Get-Content $acceptFile)) { if ((Norm $l) -eq "I AGREE") { return $true } }; return $false }
$ok = $null
if (Accepted) { $ok = "I AGREE"; Write-Host "License accepted (you typed I AGREE in accept-license.txt)." -ForegroundColor Green }
elseif (-not [Console]::IsInputRedirected) {           # the member runs it in their own PowerShell window: type it here
  try { $ok = Norm (Read-Host "Type I AGREE to accept the license and continue") } catch { $ok = $null }
  if ($ok -and $ok -ne "I AGREE") { Write-Host "License not accepted - setup stopped. Type just the two words I AGREE and press Enter." -ForegroundColor Red; exit 1 }
}
if ($ok -ne "I AGREE") {                               # run by Claude (no keyboard here): the member types it in Notepad
  if (-not (Test-Path $acceptFile)) {
    Set-Content -Path $acceptFile -Encoding UTF8 -Value @(
      "LICENSE - Auto B-Roll Studio (c) Papa Tahibou TALL. Proprietary software, NOT open source.",
      "Licensed only to people issued a valid personal licence by Papa Tahibou TALL.",
      "Membership in a GitHub organization or online group is not required.",
      "Full terms: the LICENSE file in this folder.",
      "",
      "To accept: type the two words  I AGREE  on the empty line below, press Ctrl+S to save, then close this window.",
      "") }
  try { Start-Process notepad.exe -ArgumentList "`"$acceptFile`"" } catch { }
  Write-Host "A Notepad window opened with the license (accept-license.txt): type I AGREE on the empty line, press Ctrl+S, close it." -ForegroundColor Yellow
  Write-Host "Setup continues by itself as soon as it is saved (waiting up to 10 minutes)..." -ForegroundColor Yellow
  $t0 = Get-Date
  while (-not (Accepted)) {
    if (((Get-Date) - $t0).TotalMinutes -gt 10) { Write-Host "License not accepted yet - setup stopped. Type I AGREE in accept-license.txt, save it, then run setup again. $runSelf" -ForegroundColor Red; exit 1 }
    Start-Sleep -Seconds 2 }
  $ok = "I AGREE"; Write-Host "License accepted (you typed I AGREE in accept-license.txt)." -ForegroundColor Green
}
$licenseFile = @("yta_license.key", "yta_licence.key") | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
if (-not $licenseFile) {
  $licensePath = $License
  if (-not $licensePath -and [Console]::IsInputRedirected) { Write-Host "No licence file found. Rerun with -License <path-to-.key-file>." -ForegroundColor Red; exit 1 }
  if (-not $licensePath) { $licensePath = Read-Host "Path to your signed .key licence file" }
  $licensePath = "$licensePath".Trim().Trim([char[]]@('"', "'"))
  if (-not (Test-Path -LiteralPath $licensePath -PathType Leaf)) { Write-Host "Licence file not found: $licensePath" -ForegroundColor Red; exit 1 }
  Copy-Item -LiteralPath $licensePath -Destination "yta_license.key"
  $licenseFile = "yta_license.key"
}

Write-Host "== 1/5 System tools (Python 3.12, FFmpeg, Node.js)" -ForegroundColor Cyan
if (-not (Test-Path "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe")) {
  winget install --id Python.Python.3.12 -e --source winget --accept-package-agreements --accept-source-agreements }
if (-not (Has ffmpeg)) { winget install --id Gyan.FFmpeg -e --source winget --accept-package-agreements --accept-source-agreements }
if (-not (Has node))   { winget install --id OpenJS.NodeJS.LTS -e --source winget --accept-package-agreements --accept-source-agreements }
if (Has node) {          # yt-dlp's puzzle solver needs Node 22+: older, YouTube's made-for-kids uploads come in 360p or not at all (studio/ytdeps.py)
  $nv = 0; try { $nv = [int]((((& node --version) -replace '^v', '') -split '\.')[0]) } catch { }
  if ($nv -gt 0 -and $nv -lt 22) { winget upgrade --id OpenJS.NodeJS.LTS -e --source winget --accept-package-agreements --accept-source-agreements } }
# GitHub CLI is not required: licence codes, not repository membership, grant access.
# Microsoft Visual C++ Redistributable: PyTorch needs msvcp140.dll / vcruntime140_1.dll - a PC without it (a member, 2026-11-07:
# Windows 11, no NVIDIA card) could not load torch, so transcribing, SigLIP and the Video Reaper's analysis failed quietly
function HasVC { return ((Test-Path "$env:SystemRoot\System32\msvcp140.dll") -and (Test-Path "$env:SystemRoot\System32\vcruntime140_1.dll")) }
if (-not (HasVC)) { winget install --id Microsoft.VCRedist.2015+.x64 -e --source winget --accept-package-agreements --accept-source-agreements }
RefreshPath

Write-Host "== 2/5 Python environment (.venv) - whisperx/PyTorch is a large download" -ForegroundColor Cyan
$py = "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"
if (-not (Test-Path .venv)) { & $py -m venv .venv }
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$eap = $ErrorActionPreference; $ErrorActionPreference = "Continue"      # PyTorch must LOAD, not only be installed
& .\.venv\Scripts\python.exe -c "import torch" *> $null
if ($LASTEXITCODE -ne 0) {
  Write-Host "PyTorch did not load - installing the Microsoft Visual C++ Redistributable and trying again" -ForegroundColor Yellow
  winget install --id Microsoft.VCRedist.2015+.x64 -e --source winget --accept-package-agreements --accept-source-agreements
  & .\.venv\Scripts\python.exe -c "import torch" *> $null
  if ($LASTEXITCODE -ne 0) { Write-Host "PyTorch still does not load - the check at the end (studio.preflight) says what to do." -ForegroundColor Red }
}
$ErrorActionPreference = $eap

Write-Host "== 3/5 HyperFrames renderer (npm) + headless Chrome" -ForegroundColor Cyan
npm install
npx hyperframes browser ensure

Write-Host "== 4/5 Config" -ForegroundColor Cyan
if (-not (Test-Path .env)) { Copy-Item .env.example .env; Write-Host "Created .env - open it and paste your GEMINI_API_KEY" -ForegroundColor Yellow }
if (-not (Test-Path cookies.txt)) { Write-Host "Missing cookies.txt - see README step 'YouTube cookies'" -ForegroundColor Yellow }

Write-Host "== Licence check" -ForegroundColor Cyan
& .\.venv\Scripts\python.exe yta_license.py $licenseFile
if ($LASTEXITCODE -ne 0) { Write-Host "Licence verification failed. Check that the signed .key file is valid." -ForegroundColor Red; exit 1 }

# GPU: pip's PyTorch on Windows is the processor build, so an NVIDIA card sat idle (a member's RTX 5070 Ti, 2026-11-09) and members
# still turned it on by hand. ensure finds the card itself (also without nvidia-smi on PATH), installs the CUDA build of the same
# PyTorch (~3.5 GB, once), checks it loads AND sees the card, puts the processor build back if not; its last line = GPU: ON / none / OFF
Write-Host "== GPU check - an NVIDIA card makes the picture checks + transcription several times faster" -ForegroundColor Cyan
$env:PYTHONPATH = (Get-Location).Path
$eap = $ErrorActionPreference; $ErrorActionPreference = "Continue"      # pip's warnings on stderr must never stop the setup
& .\.venv\Scripts\python.exe tools\gpu_setup.py ensure
if ($LASTEXITCODE -eq 2) { Write-Host "GPU still off - the GPU: line above says why (a driver update is yours to do, Claude does the rest)" -ForegroundColor Yellow }
# YouTube in HD: the newest tested yt-dlp + its puzzle solver (studio/ytdeps.py - its state and the way-back copy; no test video here)
Write-Host "== yt-dlp check - YouTube downloads in HD" -ForegroundColor Cyan
& .\.venv\Scripts\python.exe -m studio.ytdeps ensure --no-canary
$ErrorActionPreference = $eap

Write-Host "== 5/5 Check" -ForegroundColor Cyan
$env:PYTHONPATH = (Get-Location).Path
.\.venv\Scripts\python.exe -m studio.preflight
Write-Host "Done. Start the app with:  powershell -ExecutionPolicy Bypass -File start_app.ps1   then open http://localhost:8765" -ForegroundColor Green
