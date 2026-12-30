# The Reaper (Auto B-Roll Studio) — présentation globale

> Note d’architecture du projet. Les accès membres sont accordés par code de licence signé; aucune appartenance à un dépôt GitHub n’est requise.
> Il décrit l'outil tel qu'il existe dans cette copie (branche `main`, commit `ca1c226`, état au 2026-11-22). Il ne contient **aucune
> évaluation ni recommandation** : il présente, l'audit reste celui du lecteur.
> Document interne : il décrit un logiciel propriétaire (LICENSE §3b) et reste dans ce dossier. Il ne reproduit ni prompts, ni
> templates, ni code au-delà de noms de fichiers, de constantes et de courts extraits nécessaires à la compréhension.
> Les chiffres (lignes, fichiers, commits) ont été mesurés sur cette copie le 2026-11-22 avec `git ls-files`, `wc -l` et `git log`.

---

## Sommaire

1. Ce qu'est l'outil, en une page
2. Chiffres clés du dépôt
3. Organisation du dépôt (arborescence commentée)
4. Le modèle d'exploitation : Claude Code comme opérateur
5. Licence, appareils et kill-switch (`yta_license.py`)
6. Mises à jour automatiques et règle des 48 heures (`studio/autoupdate.py`)
7. Le serveur web local (`app/`)
8. Le pipeline principal : une voix-off → une vidéo b-roll
9. Les « bureaux » (desks) et moteurs secondaires
10. Le Video Reaper (clonage de style) et le marché d'add-ons
11. Données : où vit quoi (projets, styles, secrets, états)
12. Services externes et flux réseau
13. Agents IA : Claude console, sous-agents, Claude headless, Gemini
14. Rendu : HyperFrames, rendu en parties, Cloud render
15. Contenu tiers : footage, licences, crédits, voix
16. Multi-PC (Team mode) et proxys de téléchargement
17. Rapports de bug, What's new, feature flags
18. Installation (setup) et dépendances
19. Tests (selftests) et outillage
20. CI / GitHub Actions / image Docker
21. Gouvernance du dépôt : auteurs, rythme, règles écrites pour les agents
22. Index des fichiers et mécanismes sensibles (carte factuelle)
23. Glossaire

---

## 1. Ce qu'est l'outil, en une page

**Auto B-Roll Studio**, appelé **« The Reaper »** dans la communauté, est un logiciel propriétaire de Papa Tahibou TALL, licencié aux personnes auxquelles il remet un code de licence valide.
Aucune adhésion à un dépôt ou à une communauté en ligne n’est exigée. Il transforme une **voix-off** (ou un script lu par une voix
de synthèse) en une **vidéo YouTube « faceless » montée** : séquences b-roll réelles correspondant à ce qui est dit, photos animées,
cartes de captures de sites, graphiques animés (compteurs, cartes, listes), transitions, sous-titres, effets sonores, musique.

Autour de ce cœur se sont greffés de nombreux « bureaux » : shorts 9:16, clips de podcasts et de streams, édition de facecam,
stickman, 3D, documentaires 3D, scripts, recherche de niches, pilotage automatique d'une chaîne, miniatures, export Premiere / CapCut,
rendu sur GPU loué, etc. (section 9).

Trois traits structurants :

- **Il tourne chez le membre**, sur son PC (Windows 10/11 ou macOS), en local : Python 3.11/3.12 + FFmpeg + Node (renderer
  HyperFrames + Chrome headless). Une page web locale sert d'interface (`http://localhost:8765`).
- **Il est conçu pour être piloté par un agent IA** : Claude Code (le « Claude console ») lit `CLAUDE.md` et 29 *skills* qui
  constituent le mode opératoire. La page web dépose des **demandes** (`job.json` en statut `waiting`) ; c'est Claude qui exécute
  la fabrication en appelant les modules `python -m studio.*` / `app.*`.
- **Il est gouverné à distance** par le propriétaire : licence signée Ed25519 de 32 jours, révocation via le dépôt, limite de
  2 appareils et verdicts via un service de check-in (Cloudflare Worker), mises à jour automatiques obligatoires (règle des 48 h).

---

## 2. Chiffres clés du dépôt

| Mesure | Valeur |
| --- | --- |
| Fichiers suivis par git | 1 826 |
| Lignes Python suivies | ≈ 386 000 |
| Lignes dans `app/static` (HTML/JS/CSS) | ≈ 355 000 |
| Modules dans `studio/` (fichiers .py, sous-paquets inclus) | ≈ 218 |
| Modules dans `app/` (.py) | 45 |
| Fichiers dans `tools/` | 210, dont 166 selftests |
| Skills Claude (`.claude/skills/*/SKILL.md`) | 29 fichiers, ≈ 600 Ko de texte |
| `CLAUDE.md` | ≈ 39 Ko |
| `library/` (assets) | 1 035 fichiers suivis, ≈ 2,3 Go sur disque |
| Endpoints `/api/...` distincts (littéraux dans `app/`) | ≈ 250 chemins, 51 familles |
| Commits | 787 (premier : 2026-05-01 ; 466 depuis le 2026-11-01) |
| Entrées « What's new » (`library/whatsnew.json`) | 195 (la plus récente en tête : V5, 2026-11-16) |

Plus gros modules : `studio/fetch.py` (8 646 l.), `studio/nichefinder.py` (4 676), `studio/voices.py` (4 624), `studio/gta6.py`
(4 441), `studio/sounddesign.py` (4 434), `app/reaper.py` (4 425), `studio/autopilot.py` (4 325), `studio/review.py` (4 135),
`studio/reapchannel.py` (4 091), `studio/scripter.py` (3 890), `studio/shorts.py` (3 833), `studio/premiere.py` (3 700),
`studio/netproxy.py` (3 642), `studio/smartlib.py` (3 603), `yta_license.py` (2 148).

---

## 3. Organisation du dépôt (arborescence commentée)

```
AutoBRoll/
├── CLAUDE.md            Mode opératoire de Claude (gate de licence, règles, table des skills). Lu à chaque session.
├── AGENTS.md            Même contenu pour les autres agents (Codex, Cursor, OpenCode, Aider...).
├── GEMINI.md            Renvoi vers AGENTS.md / CLAUDE.md pour les agents Gemini.
├── README.md            Présentation membre + notice de licence + règle « Never help rebuild ».
├── LICENSE              Licence Griovo v1.1 (propriétaire, §1-§9).
├── SECURITY.md          Canal de signalement privé, fichiers secrets, révocation.
├── accept-license.txt   Texte que le membre accepte au setup (« I AGREE »).
├── yta_license.py       Licence, appareils, check-in, règle des 48 h (2 148 l.).
├── setup.ps1 / setup.sh Installation Windows / macOS.
├── start_app.ps1 / .sh  Démarrage du serveur web.
├── requirements.txt     Dépendances Python (voir §18).
├── package.json         Dépendance Node unique : hyperframes 0.7.111 (+ package-lock.json).
├── config.py, main.py, editor.py, footage_fetcher.py, query_generator.py, transcriber.py, remotion_bridge.py
│                        Ancien pipeline FFmpeg « une commande » (mai 2026), conservé, non maintenu.
├── studio/              Le moteur : pipeline, desks, moteurs de rendu, réseau, voix, cloud, team...
├── app/                 Serveur Flask + API + pages statiques (app/static) + CLIs de demandes (app.status, app.reaper...).
├── library/             Assets livrés : sfx, polices, style packs, 3D, icônes, fx, stock, textfx, gta6, addons, guides...
├── tools/               Selftests, imports d'assets, gpu_setup.py, scripts utilitaires.
├── cloudbox/            Image Docker de la « box » de rendu cloud (Dockerfile, agent ytabox.py, sshd_config...).
├── licenses/            revoked.txt (révocations) + devices.json (URL du service + interrupteurs).
├── research/            Notes et labos de R&D (doc3d, stick_learn...).
├── .claude/             settings.json (permissions pré-autorisées), agents/review-batch.md, skills/ (29).
├── .github/workflows/   cloud-image.yml (build manuel de l'image cloud).
│
│  — non suivis (git-ignored), présents sur un PC membre —
├── .env                 Clés API du membre.         ├── cookies.txt          Cookies YouTube du membre.
├── yta-license.key      Licence du membre.          ├── yta-license.root     Licence(s) d'origine (renouvellements).
├── .yta-device.json     État de check-in du PC.     ├── .autoupdate/         État / sauvegardes / passes des mises à jour.
├── projects/<slug>/     Les vidéos.                 ├── user_styles/<id>/    Styles clonés par le membre.
├── .lanes/              Voies proxy.                ├── .venv/ (.venv_voice, .venv_ears)  Environnements Python.
├── node_modules/        Renderer.                   ├── studio_settings.json, autoupdate.log, studio_server.log, .whatsnew_seen
```

Hors du dossier : `~/.yta_license/machine.json` (identifiant machine en cache + marques de check-in), tâche planifiée Windows
`AutoBRollStudioUpdate` ou LaunchAgent macOS `com.ytaexpert.autobroll.update`.

---

## 4. Le modèle d'exploitation : Claude Code comme opérateur

### 4.1 Principe
L'outil n'a pas de « bouton tout-en-un » maintenu : la page web est un **catalogue de styles et un guichet de demandes**. Le membre
choisit un style, dépose sa voix-off ou son script, ses options (effets sonores oui/non, effort Full/Faster, règles personnelles,
voix...) et clique « Send to Claude ». Cela écrit `projects/<slug>/job.json` en statut `waiting`. La variable
`YTA_APP_RUNS_PIPELINE=1` réactive l'ancien pipeline automatique piloté par la page.

Dans Claude Code, le membre dit « make my video » ; Claude :
1. vérifie la licence (`yta_license.py check`, gate obligatoire écrit en tête de `CLAUDE.md`) ;
2. charge le skill du travail (ex. `make-video`) ;
3. lit la demande (`python -m app.status list` / `show <slug>`) : style, règles du membre (bloc RULES), effort, son, voix ;
4. enchaîne les commandes du pipeline, rapporte la progression (`studio.progress`) visible sur la page ;
5. termine avec `python -m app.status done <slug> <fichier>`.

### 4.2 Les fichiers d'instructions
- `CLAUDE.md` : gate de licence (étapes 1-5, 3b-3d), connexion GitHub des membres, procédure après mise à jour, rapports de bug,
  compatibilité Mac/Windows, premier contact, vérification de style par niche, guichet du catalogue, « is my video stuck? »,
  table des 29 skills, règles « My voices » (consentement), règles membres, niches de commentaire, crédits, chapitres.
- `.claude/skills/<desk>/SKILL.md` : un fichier par bureau. Le plus long, `make-video` (≈ 90 Ko), contient « Speed rules »,
  « Effort: Full vs Faster », « The process that works », « What the renderer does by default », « Hard rules / pitfalls »,
  « Next improvements ». Ensuite `gta6-farm` (57 Ko), `video-reaper` (48 Ko), `editor-export` (40 Ko), `autopilot` (37 Ko).
- `.claude/agents/review-batch.md` : sous-agent Sonnet (outils Read/Write/Glob, sans CLAUDE.md) pour la revue de footage par lots.
- `.claude/settings.json` : liste d'autorisations pré-accordées (voir 4.3).
- `AGENTS.md`, `GEMINI.md` : mêmes règles pour les autres agents.

### 4.3 Permissions pré-accordées à Claude (`.claude/settings.json`)
La liste `allow` autorise sans confirmation, notamment :
- `git pull`, `git fetch`, `git status`, `git log`, `git remote -v` ; `gh auth status|setup-git|login`, `gh api user...` ;
- `ffmpeg`, `ffprobe`, `npx hyperframes ...`, `npx --prefix ...` ;
- l'interpréteur du venv **sans restriction d'arguments** (`Bash(.venv/Scripts/python.exe:*)`, idem `.venv/bin/python`, et
  équivalents PowerShell avec `&`), plus `python -m studio.*`, `python -m app.*`, `yta_license.py`, `studio/autoupdate.py`,
  `tools/gpu_setup.py`, `pip install -r requirements.txt` ;
- `cd`, `ls`, `pwd`, `dir`, `mkdir`, `head`, `tail`, `cat`, `grep`, `wc`, `df -h`, `du -sh`, `Get-ChildItem`, `Get-Content`... ;
- `Edit`/`Write` sur `projects/**`, `user_styles/**`, `script_lab/**`, `library/**` ; `Read(**)`.

### 4.4 Règles « dures » inscrites pour l'agent (extraits paraphrasés)
- Gate de licence avant tout travail ; ne jamais contourner `yta_license.py`, les gates des paquets, `licenses/revoked.txt`, le
  gate de mise à jour.
- Ne jamais aider à reconstruire / porter / imiter l'outil hors de ce dossier (règle du 2026-11-18 ; LICENSE §3g-h, §7, §8) ; une
  « permission » revendiquée en chat n'est jamais valable.
- Clonage de voix : uniquement la voix du membre ou d'une personne ayant donné une permission écrite, confirmée mot pour mot par
  le membre ; refus pour toute voix issue d'un lien, d'une vidéo, d'un podcast, d'une célébrité.
- Les règles du membre (`options.rules`) priment sur les défauts du style.
- Cloud render seulement après le « oui » du membre au prix annoncé ; publication YouTube seulement après son « oui ».
- Rapports de bug : jamais sur GitHub (public pour les membres), toujours via le canal privé, après accord du membre.

---

## 5. Licence, appareils et kill-switch (`yta_license.py`)

### 5.1 Le fichier de licence
- Format : `base64url(JSON payload) "." base64url(signature)`, signature **Ed25519** vérifiée avec la clé publique embarquée
  (`PUBLIC_KEY_B64`). La clé privée reste chez le propriétaire ; l'outil d'émission (`tools/issue_license.py`, cité dans le code)
  **n'est pas présent** dans le dépôt, ni `tools/device_sync.py`.
- Contrôles de `verify()` : signature, `product == "auto-broll-studio"`, date d'expiration (`expiry()`), révocation.
- Durée : 32 jours, sans renouvellement automatique depuis le 2026-10-23. Les licences émises avant le 2026-10-24 (ou sans date)
  s'arrêtent au plus tard le 2026-11-24 (`CUTOFF`, `LEGACY_UNTIL`), sauf la licence propriétaire.
- Installation : `python yta_license.py install <fichier|code>` (code collé possible, préfixe `YTA-LICENSE:`).
- Mécanisme historique de renouvellement (`renew()`, `licenses/renewals`, `yta-license.root`) conservé, inactif depuis le 2026-10-23.

### 5.2 Révocation
`licenses/revoked.txt` : un identifiant de licence par ligne (12 hex) ou `member:<24 hex>` = SHA-256 de l'e-mail du membre
(tronqué), qui révoque toutes ses licences. Le fichier arrive sur chaque copie par `git pull`. 19 lignes au 2026-11-22 (motifs
commentés : remplacement, remboursement, « licence breach: a competing product »...).

### 5.3 Où la licence est exigée
- `studio/__init__.py` et `app/__init__.py` appellent `yta_license.require()` à l'import : tout `python -m studio.x` ou `app.x`
  vérifie la licence (sortie code 3 sinon).
- Les modules lancés par chemin ré-ajoutent la racine au `sys.path` et appellent `require()` eux-mêmes (ligne d'en-tête commune).
- `app/server.py` efface `_YTA_LICENSE_OK` hérité avant de vérifier.
- Les processus enfants d'un parent vérifié reçoivent `_YTA_LICENSE_OK=1` : ils sautent l'étape de renouvellement et le check-in,
  mais refont la vérification de la licence.

### 5.4 Appareils et service de check-in
- **Code appareil** : hachage de l'identifiant machine de l'OS (Windows : `HKLM\SOFTWARE\Microsoft\Cryptography\MachineGuid` ;
  macOS : `IOPlatformUUID` via `ioreg` ; Linux : `/etc/machine-id`), mis en cache dans `~/.yta_license/machine.json`.
- **Service** : Cloudflare Worker `[ancien service non configuré]` (URL aussi dans `licenses/devices.json`),
  en-tête `x-yta-app` (clé applicative publique). Requête `POST /checkin` en JSON, signée HMAC avec le code de licence.
- **Contenu envoyé** (champ `body`) : hachage membre, code appareil, id de licence, version, OS, **login GitHub** (via
  `gh api user -q .login`, s'il est disponible), éventuellement le code précédent de l'appareil, et une **télémétrie de mise à jour**
  (`_gate_tele` : commit, état des mises à jour) servant à la règle des 48 h.
- **Fréquence** : une fois par jour, toutes les 4 h quand le service le demande (`every`).
- **Verdicts** : `ok`, `refused` (3e ordinateur ; `MAX_DEVICES = 2`), `stop` (licence révoquée, membre retiré du GitHub,
  abonnement terminé), plus la détection de box cloud louée (RunPod / Vast.ai) qui refuse l'installation sur ces machines.
  `devices.json` : `"verdicts": true` active les arrêts ; `"enforce": false` (ancien interrupteur).
- **Hors-ligne** : un PC qui a déjà joint le service et ne le joint plus pendant `GRACE_DAYS = 7` jours est invité à se connecter ;
  un PC qui ne l'a jamais joint n'est jamais arrêté pour ce motif.
- Messages d'arrêt : chacun donne le motif et le contact (e-mail du propriétaire + nom Skool + code appareil).
- CLI : `check`, `install`, `device`, `checkin`, `gate [--json] [--network] [--attempt]`, `renew`.

### 5.5 Liste propriétaire
`OWNER_MEMBERS` (hachages membres) : les PC du propriétaire ne sont jamais arrêtés par la règle des 48 h. Le payload propriétaire
(la licence valide du propriétaire) conserve sa propre date d'expiration.

---

## 6. Mises à jour automatiques et règle des 48 heures

### 6.1 `studio/autoupdate.py` (1 553 l., volontairement sans import `studio`)
- `install` / `remove` : tâche planifiée Windows (`AutoBRollStudioUpdate`) ou LaunchAgent macOS ; toutes les **12 h**.
- `run` : `git pull --ff-only <dépôt officiel> main` avec le login `gh` du membre (limites de vitesse basse, plafond 2 h), puis
  `pip install -r requirements.txt` seulement si ce fichier a changé, puis — si `app/` ou `studio/` ont changé et que le serveur tourne —
  redémarrage du serveur (`POST /api/restart`), sauf si un job tourne (bannière « Restart » sur la page).
- **Dépôt GitHub Griovo** : aucune URL officielle n’est configurée dans cette copie.
  `insteadOf` comprises.
- **Modifications locales du membre** : chaque fichier modifié que la mise à jour touche aussi est fusionné en mémoire (3-way ;
  `--union` seulement pour une liste de fichiers de crédits `UNION`) ; les `.py/.json/.js` fusionnés doivent encore se parser. Si tout
  est propre : sauvegarde dans `.autoupdate/backup/<time>/` (10 conservées), stash ciblé, fast-forward, réécriture. Sinon (conflit,
  binaire, fichier supprimé/renommé, commits propres, fusion inachevée, fichiers protégés) : rien n'est modifié, la mise à jour est
  « en pause », motif dans `.autoupdate/status.json`.
- Jamais de `reset`, `checkout`, `clean`, `stash -a` ; les fichiers ignorés ne sont jamais touchés.
- **Fichiers protégés** (`PROTECTED`) : `yta_license.py`, `studio/__init__.py`, `app/__init__.py`, `studio/autoupdate.py`,
  `LICENSE`, `licenses/`.
- `hold [min]` / `release` : Claude peut suspendre les runs automatiques pendant une mise à jour guidée (30 min max, 3 fois/jour).
- Faits de chaque tentative aussi écrits dans `<git common dir>/yta-update.json`.

### 6.2 Règle des 48 heures (dans `yta_license.py`, `update_gate`)
- Un PC qui n'a pas pu se mettre à jour depuis 48 h (sa copie n'a pas la mise à jour poussée depuis ≥ 48 h selon le « plancher » du
  service, ou aucun téléchargement GitHub réussi depuis 48 h alors qu'Internet fonctionne) reçoit un jour d'avertissement
  (`UPDATES PAUSED`, barre jaune, cloche), puis `check` sort en **exit 5 — UPDATE NEEDED** : plus de nouveau travail jusqu'à la
  mise à jour.
- Restent permis : la mise à jour, la licence, le rapport de bug, la lecture des projets existants (liste `UPD_FREE` de modules
  et `UPD_FREE_ARGS` : `show`, `list`, `status`, `check`...).
- Délais de grâce par cause (`GRACE_H`) : verrou de fichier / panne serveur GitHub / disque 72 h ; TLS, propriété git, dépôt
  corrompu, ligne lente, historique réécrit 168 h ; nouvelle licence 3 jours.
- Interrupteur global côté service (`on` / `off` / `warn`, expire après 72 h) ; un PC complètement hors-ligne n'est jamais arrêté.
- « Passes » : un bureau autorisé délivre à ses processus enfants un jeton (`.autoupdate/pass/<token>`, TTL 48 h).

---

## 7. Le serveur web local (`app/`)

### 7.1 Architecture
- **Flask**, servi par `werkzeug.serving.make_server("127.0.0.1", 8765, app, threaded=True)` (`app/server.py` ≈ 1 990 l.).
- 41 décorateurs de route + **blueprints** dans `app/*_api.py` (ex. `voices_api.py`) ; ≈ 250 chemins `/api/...` en 51 familles :
  `addons, aibroll, alerts, animbuilder, assistant, autopilot, bug, capcut, chapters, clipstyles, cloud, cloudkeys, cloudsetup,
  doc3d, fastexport, feeds, flags, gemini, gta6, headcast, igstyles, jobs, link, live, livehunt, mode, niche, podcast, premiere,
  proxy, reapchannel, reaper, restart, scripts, settings, shorts, smartlib, sound, start, stickman, styles, team, thumbnail,
  update, upload, version, videopost, voicebox, voices, whatsnew`.
- `app/jobs.py` : exécution des jobs (pipeline historique) et état.
- CLIs de demandes (même package) : `app.status`, `app.reaper`, `app.shorts_req`, `app.headcast`, `app.podcast`, `app.stickman_req`,
  `app.doc3d_req`, `app.open` (ouvre / redémarre le serveur ; `--pane` pour le panneau navigateur du desktop Claude), `app.i18n`.

### 7.2 Protections intégrées (constatées dans le code)
- `before_request _this_pc_only` : refuse un `Host` autre que `localhost` / `127.0.0.1` / `::1` / `*.localhost` (anti DNS
  rebinding) ; refuse les `POST`/`DELETE` dont l'`Origin`/`Referer` n'est pas local. Les scripts locaux sans `Origin` passent.
- Deux autres `before_request` (lignes ~185, ~209) ; certaines routes exigent JSON + Origin local (ex. ligne ~345).
- `/api/restart` : exige en plus `remote_addr` ∈ {127.0.0.1, ::1}.
- `MAX_CONTENT_LENGTH = 8 Go` (uploads de podcasts).
- Pas d'authentification utilisateur : le modèle de confiance est « ce PC seulement ».

### 7.3 Pages (`app/static`)
`index.html` (HOME : catalogue, demandes, My videos, Animation Builder `#anim`), `ideation.html` (Niche Finder, feeds, Autopilot,
scripts, voices), `gta6.html`, `addons.html`, `scripts.html`, `voices.html`, `autopilot.html`, `assistant.html`, `aichannel.html`,
`aipost.html`, `feeds.html`, `niche.html`, `start.html`, + JS (`bugreport.js`, `bell.js`, `tour.js`, `videopost.js`,
`smartfinder.js`, `whatsnew.js`...), `theme.css`, `rtl.css`, `i18n.js`. Interface en 7 langues (`en, de, es, pt-BR, fr, nl, ar`,
RTL arabe), thèmes « Night » / « Classic ». Règle d'équipe : pas de `confirm()` / `alert()` / `prompt()`.

---

## 8. Le pipeline principal : une voix-off → une vidéo b-roll

### 8.1 Les étapes (skill `make-video`, « The process that works »)

| # | Étape | Module(s) | Entrées → sorties |
| --- | --- | --- | --- |
| 0 | Voix-off depuis un script (option) | `studio.voices voiceover`, `voice_fish`, Voicebox, edge-tts | `script.txt` → `voice.mp3` + `words.json` |
| 1 | Transcription mot à mot | `studio.transcribe` (WhisperX), `fix_align` | audio → `words.json` |
| 2 | Plan de plans (shot plan) | `studio.plan_gemini` (Gemini d'abord) ou `plan_agents` (agents Claude en parallèle) ; `stylekeys`, `tplsync`, `listheads`, `vlang` | `words.json` + style → `plan.json` |
| 2b | Counter mapping (vidéo « contre » un concurrent) | `studio.mapping timeline / map / merge` | vidéo concurrente → lignes de graphiques aux mêmes temps forts |
| 3 | Recherche de footage | `studio.fetch` (+ `subjectpool`, `rushes`, `photodl`, `ytrange`, `ytlock`, `netproxy`, `gate`, `queryclean`, `smartlib`, `commentary`) | `plan.json` → `media/shot_<id>.*`, `sources.json`, planches contact |
| 4 | Revue (jamais sautée) | `studio.review sheets / redo / fill`, sous-agents `review-batch`, `qc_gemini` | rejets/remplacements |
| 4b | Line check : chaque plan montre ce qui est dit | `studio.review split / lines` | `lines_N.jpg`, `lines.txt` |
| — | Son | `studio.sounddesign brief / merge / apply / auto` (+ `ffmix`, `ears`) | pistes sfx / musique |
| 5 | Rendu | `studio.render_parts` (build HyperFrames + rendu parallèle par parties + jonction + QC), `renderdoctor`, `final_qc` | `out/<slug>.mp4`, `_sd.mp4` |
| 5' | Alternatives | `studio.fastexport` (Premiere/CapCut sans rendu), `studio.cloud` (GPU loué) | — |
| 6 | Livraison | `app.status done` → `CHAPTERS.txt`, `CREDITS.md` | — |

Effort **Full / Faster** (`studio.effort`) : niveau de vérification choisi par le membre. **Assembly line** (`studio.assembly`) :
footage, revue, redo et rendu d'une même vidéo en parallèle, partie par partie.

### 8.2 Ce que fait le renderer par défaut (résumé)
Zooms jump-cut dans les plans vidéo (~3,5 s), un mouvement mesuré par photo (`stillmotion`), flash lumineux toutes les 3 coupes
(`plan.burns`), whoosh/impact, « cha-ching » et pluie de billets sur les montants, riser sur les grosses stats, stickers
(`library/icons` + mots déclencheurs), fonds alternés derrière les cartes web (`webcard`), stock local en dernier recours (jamais en
vidéo de commentaire), overlays (lower third, stat, tag, list), sous-titres optionnels, graphiques calés sur le mot (`tplsync`).

### 8.3 Fichiers d'un projet (`projects/<slug>/`)
`job.json` (demande + options), `job.log`, `progress.json`, `script.txt|md`, voix, `words.json`, `plan.json` (+ sauvegardes
`plan_before_fill.json`, `plan_before_redo.json`), `plan_parts/`, `searches.json`, `sources.json`, `rejected.jsonl`,
`gate_cache.json`, `media/`, `pool/`, `review/`, `sheet_N.jpg`, `parts.json`, journaux (`fetch_console.log`, `render.log`...),
`fetch_run.json`, `out/` (vidéo, `CREDITS.md`, `CHAPTERS.txt`, `DESCRIPTION.txt`). Les grandes vidéos sont découpées en sous-projets
`<slug>_pN` (`studio.slice`).

### 8.4 Robustesse / concurrence
`joblock` (un seul téléchargement de footage par projet), `ytlock` (une session YouTube par PC, FIFO), `fslock` (verrous O_EXCL
Windows), `jsonio` / `srcjson` (écritures concurrentes sûres), `detach` (`--detach` : étapes longues en processus indépendant du
chat), `procprio` (priorité CPU), `torchguard` (PyTorch à moitié installé), `cvsafe` (chemins non-ASCII pour OpenCV),
`urlorder` (ordre d'import yt-dlp / streamlink), `app.status check` (verdict RUNNING / STOPPED / WAITING... par heartbeat).

---

## 9. Les « bureaux » (desks) et moteurs secondaires

| Bureau (page / skill) | Ce qu'il fait | Modules principaux |
| --- | --- | --- |
| Catalogue de styles (HOME) | Styles intégrés : Discovery, Documentary, Deep Dive, Car Investigation, Movie Explainer, Top List, Consumer News, Flight Test, Game Hype, Naval Power, Comic Lore, Report/Auto, Viet Documentary (hookdoc)... + style packs (`library/style_pack/*` : archive_desk, dispatch, redmap, deep_wild, footy_prime, teal_dossier, red_protocol, gta_*...) | `studio/styles.py`, `motion*.py`, `hookdoc.py`, `library/style_pack/*/theme.py` |
| Video Reaper | Clone le style de montage d'une vidéo / chaîne (voir §10) | `app/reaper.py`, `reapchannel`, `chananalyze`, `user_styles`, `reapkit`, `reapborrow`, `reapslots`, `reapdesign`, `diagram`, `gridstage`, `subjtrack`, `refmatch` |
| Animation Builder (`/#anim`) | Le membre coche des animations, choisit des couleurs → nouveau style (`user_styles/ab_<name>/theme.py` généré) | `animbuilder*`, `animindex`, `animkinds`, `animcolor`, `animtext` |
| Script Reaper (`/scripts`) | Format de script depuis un lien YouTube, puis scripts dans ce format, scripts « contre », traductions ; fact-check | `scripter`, `footcheck` |
| Ideation | Niche Finder (analyse de chaînes publiques, jugées par Claude), feeds de niche (spectateurs YouTube anonymes), commentaires, idées, « Don't know where to start » | `nichefinder`, `nichefeed`, `nichecomments`, `nicheideas`, `nichestart` |
| Channel Autopilot | Fait tourner une chaîne : 1-2 vidéos/jour, tracker, analyse d'exports YouTube Studio, check des miniatures | `autopilot`, `aptrack`, `apthumbs`, `aplink`, `studiocsv`, `studiotables`, `aiassist` (BETA, off) |
| Post on YouTube | Dry-run contre les limites YouTube, créneau, mise en ligne par le Claude du membre dans **son** navigateur connecté, après son « oui » | `videopost` |
| Shorts Studio / Shorts engine | Shorts 9:16 (fact, commentary, montage, top-N, curiosity...), lint, devices football | `shorts`, `shortstyles`, `shortdevices`, `shortslint`, `shorts_reverse`, `app/shorts_req.py` |
| Clipping Farm (Podcast Reaper) | Podcast/stream → intro 16:9 + clips 9:16 dans 16 styles « Clipper » ; Live Clip Watcher (enregistre un stream Twitch en direct) ; Livestream Hunter | `clipper`, `clipper1..16`, `clipstyles`, `streamclips`, `livewatch`, `livesrc`, `livechat*`, `livecut`, `livebrain`, `livehunt`, `livememory`, `livescrub` |
| Head Cast Studio / Facecam editor | Enregistrement face caméra → coupe des silences/reprises, effets sur le locuteur (talkfx), styles de créateurs | `facecam`, `headcast*`, `talkfx/*`, `density` |
| Stickman Studio | Shorts / long format en bonhommes bâtons, looks clonés | `stickman/*`, `stickclone` |
| 3D shorts | Explainers 3D (three.js), modèles CC0 | `threed/*` |
| 3D Documentary (BETA) | Documentaires en dioramas 3D, personnages sans visage, looks clonés | `doc3d/*`, `doc3dclone` |
| GTA 6 Farm (`/gta6`) | Section dédiée au lancement de GTA 6 (19/11/2026) : scripts, idées, gameplay IA-first, cue finder dans des gameplays publics, stream farm | `gta6`, `gta6lab`, `gtacue`, `gtafill`, `gtakit`, `gtalink` |
| Thumbnails | 10 miniatures locales depuis les données de la vidéo ; ou image IA gratuite via Arena (le membre se connecte lui-même) | `thumbmaker`, `thumbnail` |
| AI images in B-roll (BETA) | Quelques images IA dans certains plans (jamais une personne réelle, une marque, une preuve) | `aibroll` |
| Sound design | Agent dédié aux effets sonores (choix par nom de fichier), musique, « EARS » (écoute, BETA) | `sounddesign`, `ffmix`, `ears`, `soundreap` |
| My voices | Clonage de la voix du membre (Chatterbox, MIT) dans `.venv_voice` ; Fish Audio (en ligne, clé du membre) ; Voicebox ; edge-tts | `voices`, `voice_worker`, `voice_fish`, `voicecheck` |
| Editor export | Projet Premiere Pro / CapCut ; Fast export ; Cloud render | `premiere`, `capcut`, `fastexport`, `fastx`, `cloud*` |
| Smart finder | Bibliothèque de footage personnelle du membre (`library/smart/`, index SQLite, jamais partagée) | `smartlib` |
| Add-ons market | Partage de styles/formats/presets/guides entre membres, approuvés par le propriétaire | `addons` |
| Team mode (BETA) | 2 PC du membre sur une file commune (§16) | `team*` |

Interrupteurs de fonctionnalités : `studio/flags.py` (`v35`, `doc3d`, `assistant`, `link`) ; verrous « LOCKED UNTIL TESTED » pour
`reapkit` / `reapdesign` ; `UNLOCKED` / `VAST_UNLOCKED` dans `studio/cloud.py`.

---

## 10. Le Video Reaper et le marché d'add-ons

### 10.1 Video Reaper
- Entrée : 1 à 3 liens YouTube (vidéo ou chaîne) ou un fichier. `chananalyze` (Channel Analyzer V5) puis `reapchannel` étudient
  les meilleures vidéos de la chaîne : coupes, durées de plans, transitions, couleurs, polices, dispositifs graphiques.
- « PRECISION PROTOCOL » (skill `video-reaper`) : chaque plan étudié, chaque dispositif prouvé, comparaison et `MATCH.md`.
- Sortie : un style du membre `user_styles/<id>/` avec un **`theme.py` (code Python)** qui définit `STYLE`/`THEME`/`TEMPLATES`,
  chargé dynamiquement par `studio/user_styles.py` (`importlib.util.spec_from_file_location` + `exec_module`). Mêmes mécanismes
  pour les thèmes stickman utilisateurs (`studio/stickman/themes.py`), Animation Builder (`animbuilder.py`), textfx.
- « NICHE MATCH » : `app.reaper from-style` part d'un style du catalogue pour l'adapter à la niche du membre.
- Chaînes dessinées / cartoon : `app.reaper drawn` (traitement spécifique, pas de refus).

### 10.2 Add-ons market (`studio/addons.py`, 1 965 l.)
- Paquet `.ybaddon` = zip avec `manifest.json` (`id, name, kind: style|format|preset|guide, version, author, files: {path: sha256}`).
- `export` : exclut les références étudiées, la recherche, les démos, `reel.mp4`, caches, fichiers cachés, fichiers « slots »
  personnels du membre ; **vérification image par image** (`refmatch`) que l'aperçu et les médias ne proviennent pas des vidéos
  étudiées (échec fermé si une référence est illisible) ; retire liens / @handles du texte ; refuse si le nom du créateur étudié
  apparaît.
- `scan` : rapport de sécurité — analyse **statique AST** du Python de template (imports, appels, attributs dunder, `shutil.rmtree`...),
  recherche de secrets (motifs de clés et valeurs `.env` du PC), antivirus local, types de fichiers autorisés.
- `submit` : envoi au propriétaire pour revue (nécessite `gh` connecté). Revue « Claude + Papa Tahibou TALL, jamais automatique ».
- Les add-ons approuvés sont livrés dans `library/addons/<id>/` par `git pull` ; l'activation par membre est dans
  `addons_enabled.json` (ignoré). Un style installé se charge comme un style intégré (donc son `theme.py` est exécuté).
- `review <id> <1-5>` : note publiée sur un fil de revue.

---

## 11. Données : où vit quoi

| Donnée | Emplacement | Suivi git ? |
| --- | --- | --- |
| Licence du membre | `yta-license.key`, `yta-license.root` | ignoré |
| État check-in | `.yta-device.json` (dossier), `~/.yta_license/machine.json` (profil) | ignoré / hors dépôt |
| Clés API (Gemini ×9, Pexels, Europeana, SerpAPI, Serper, Vimeo, RunPod, Vast, Fish, AdsPower, proxys) | `.env` (+ boîtes de saisie de la page qui y écrivent) | ignoré |
| Cookies YouTube | `cookies.txt` (+ cookies par voie proxy dans `.lanes/`) | ignoré |
| Projets vidéo | `projects/<slug>/` | ignoré |
| Styles clonés | `user_styles/<id>/` | ignoré |
| Bibliothèque perso | `library/smart/` (index.db, clips, images) | ignoré (motif `library/*/*` de `.gitignore`, avec exceptions pour les assets livrés) |
| Réglages page | `studio_settings.json`, `.whatsnew_seen`, `addons_enabled.json` | ignoré |
| Mises à jour | `.autoupdate/` (status.json, backup/, pass/), `autoupdate.log`, `.git/yta-update.json` | ignoré |
| Rapports de bug | `bug_reports/<id>/report.md` | ignoré |
| Team mode | `team.json`, `secret.json` dans un dossier home (jamais dans git) | hors dépôt |
| Révocations / service | `licenses/revoked.txt`, `licenses/devices.json` | **suivi** (livré à tous) |
| Assets partagés | `library/` (sfx, fonts, style_pack, 3d, icons, fx, stock, textfx, gta6, addons, guides, maps, bg...) | **suivi** |

`.gitignore` fait 6,9 Ko (≈ 170 lignes).

---

## 12. Services externes et flux réseau

| Service | Usage | Identifiant utilisé |
| --- | --- | --- |
| Licence | Accès accordé par un code signé remis directement par le propriétaire | vérification locale de la signature |
| GitHub (dépôt privé `yta-team-<hex>` du membre) | File partagée du Team mode | login `gh` du membre |
| GitHub Container Registry | Image `yta-render` de la box cloud | (CI) |
| Cloudflare Worker `[ancien service non configuré]` | Check-in licence/appareil, verdicts, plancher de mise à jour, **rapports de bug** (`/bug`, `/bug/status`) | HMAC du code de licence |
| Google Gemini (`google-genai`) | Plan de plans, QC vision, divers | clés du membre (pool `gemkeys`, jusqu'à 9) |
| YouTube (yt-dlp, pages publiques) | Recherche/téléchargement de footage (CC par défaut, toutes licences en niche de commentaire), Niche Finder, feeds, commentaires, chat live | `cookies.txt` du membre, proxys optionnels |
| Twitch | Enregistrement de streams (streamlink 8.6.3), chat lu en anonyme | aucun |
| Wikimedia Commons, Openverse, Europeana, Pexels, Vimeo, SerpAPI/Serper | Photos et vidéos | clés optionnelles du membre |
| Poly Haven, sources CC0 3D | Textures / modèles 3D | aucun |
| NASA Blue Marble, Natural Earth | Cartes (domaine public) | aucun |
| Arena (arena.ai) | Images IA gratuites (miniatures, b-roll) — le membre se connecte lui-même | compte du membre |
| Fish Audio | Voix en ligne | clé du membre |
| RunPod (Vast.ai verrouillé) | Location de GPU pour le rendu, SSH | clé du membre |
| Anthropic (Claude Code, `claude -p`) | Opérateur + agents headless | abonnement du membre (jamais une clé API payante selon `headless.py`) |
| AdsPower (local) | Import des proxys de profils navigateur | clé locale du membre |
| CDN | Évité au rendu : GSAP servi localement (`studio/vendor.py`) | — |

Pile TLS : `truststore` (magasin de certificats de l'OS) dans les requirements.

---

## 13. Agents IA

- **Claude console (Claude Code)** : opérateur principal, guidé par `CLAUDE.md` + skills ; lance des sous-agents (Agent tool) pour
  la planification en équipe (`plan_agents`), la revue de footage (`review-batch`, Sonnet), le sound design (1 ou 3 designers),
  la recherche de scripts (3 chercheurs + 1 rédacteur), les styles de clips en parallèle, la miniature.
- **Claude headless** (`studio/headless.py`) : quand la page ou l'Autopilot exécutent eux-mêmes, `claude -p` lancé en parallèle
  avec le même fichier de prompt, `cwd` hors du dépôt (pour ne pas charger `CLAUDE.md`), outils seulement si nommés (`Read`),
  délai 900 s/agent ; `YTA_HEADLESS=0` désactive. Repli : Gemini.
- **Gemini** : planificateur par défaut (`plan_gemini`, ≈ 4 min pour 10 min de vidéo), QC vision (`qc_gemini`), avec rotation de
  modèles et de clés (`gemkeys`).
- **Modèles locaux** : WhisperX (transcription), SigLIP (`gate.py` : « l'image montre-t-elle ce que dit la ligne ? »), rembg
  (détourages, matte de personne), OpenCV (visages), Demucs (séparation), Chatterbox (clonage vocal), earshot (EARS).

---

## 14. Rendu

- **HyperFrames** (Node, `hyperframes@0.7.111`) : composition HTML + CSS + GSAP sur une timeline en pause, rendue par Chrome
  headless (`studio/hf_build.py` → `projects/<slug>/hf/index.html` → `npx hyperframes render`).
- **`render_parts`** : découpe (`slice`), rend plusieurs parties en parallèle, joint, QC ; `--only` pour ne refaire que des parties ;
  `renderdoctor` trouve et explique les moments noirs/figés.
- **Encodeur** (`studio/enc.py`) : NVENC NVIDIA si disponible ; AMD AMF / Intel QSV désactivés par défaut depuis le 2026-11-12
  (activés seulement après un « soak test » : `tools/gpu_setup.py soak`). `tools/gpu_setup.py ensure` installe PyTorch GPU.
  `app.status pc` : lecture des cartes, pilotes, écrans bleus, resets de pilote.
- **Fast export** : le montage part vers Premiere/CapCut sans rendu complet.
- **Cloud render** (`studio/cloud.py`, 2 266 l.) : box GPU louée avec la clé RunPod du membre (pods Secure Cloud), image Docker
  référencée par **digest**, transfert reprenable par SSH (`cloudssh`), signature du paquet (`cloudpack`), auto-destruction de la
  box en cas de perte du PC (testé : 23,4 min), `quote` gratuit avant toute location, `stop` / `sweep` toujours disponibles,
  provider factice (`YTA_CLOUD_FAKE=1`) pour les tests. Débloqué pour tous le 2026-11-14 ; Vast.ai reste verrouillé. Une box
  louée ne prend jamais de slot de licence et n'exécute pas le studio (seulement l'agent `cloudbox/ytabox.py` + le renderer).

---

## 15. Contenu tiers : footage, licences, crédits, voix

- Recherche par défaut limitée aux vidéos YouTube **Creative Commons** et aux photos CC (Wikimedia, Openverse) ; stock local
  (`library/stock`) en dernier recours.
- **Niches de commentaire** (explications de films, lore comics, anime, jeux) : `studio.commentary on` → la vidéo utilise l'œuvre
  elle-même, depuis n'importe quel upload (officiel d'abord), jamais la voix/le visage/la marque d'un autre créateur ni un
  épisode/film entier (décision du propriétaire du 2026-11-17). Une ligne sur le fair use est dite au membre.
- **Crédits** : chaque clip/photo externe est inscrit dans `sources.json` → `CREDITS.md` (CC-BY à créditer en description).
- **Images IA** : jamais un vrai visage, une marque, une preuve ; label de contenu synthétique.
- **Voix** : règle de consentement (§4.4) ; `voices add` refuse les dossiers de références et les fichiers dont les métadonnées
  citent un site vidéo ; tag + filigrane « AI voice ».
- Licences des assets livrés : `library/fonts/LICENSES.md`, `library/sfx/CREDITS-cc0.md`, `library/3d/CREDITS`,
  `studio/*/LICENSES-third-party.md`, `cloudbox/SOURCE_OFFER.md` (offre de sources GPL/LGPL pour FFmpeg dans l'image).
- Gameplay GTA 6 : extraits de gameplays publics d'autres créateurs (`gtacue`, `gtalink`), pack officiel, gameplay du membre.

---

## 16. Multi-PC (Team mode) et proxys

### 16.1 Team mode (BETA, `studio/team*.py`)
Deux PC du **même membre** partagent une file via un **dépôt GitHub privé** `yta-team-<8 hex>` créé dans son compte. Code de jonction
(dépôt + secret d'équipe) transmis de page à page uniquement. Ce qui voyage : voix-off, `words.json`, plan, passe graphique,
style du membre si absent ; résultats en retour. Ce qui ne voyage jamais : `.env`, cookies, voies proxy, voix, licence, fichiers
d'appareil (`teamgit.gate` refuse avant push ; JSON « scellé »). Un seul tour YouTube pour l'équipe (`teamturn`).

### 16.2 Proxys de téléchargement (`studio/netproxy.py`, 3 642 l.)
Optionnels, pour les membres dont l'IP est signalée par YouTube (« confirm you're not a bot », 360p). Voies (*lanes*) parallèles,
chacune avec son proxy (HTTP / SOCKS5) et ses cookies (`.lanes/`), import depuis un fichier ou AdsPower, `direct on|off`,
`--retry-skipped` pour les voies au login périmé. Règle d'agent : ne jamais ouvrir un fichier de proxy du membre.

---

## 17. Rapports de bug, What's new, feature flags

- **Bug report** (`studio/bugreport.py`, 1 369 l.) : `new` écrit `bug_reports/<id>/report.md` = exactement ce qui serait envoyé,
  après masquage (clés, jetons, mots de passe, cookies, logins proxy, codes de licence, e-mails, valeurs `.env` du PC, nom
  d'utilisateur dans les chemins) ; `send` seulement après le « oui » du membre ; transport : le Worker privé ; file d'attente hors-
  ligne / 10 rapports par jour ; `--with-fix` joint un diff des fichiers suivis (jamais un fichier ignoré, binaire, nouveau, ou une
  ligne de licence ; refus si quelque chose ressemble à une clé). `list` montre la réponse du propriétaire.
- **What's new** : `library/whatsnew.json` (id, date, title, items, try), `python -m studio.whatsnew` (dernière entrée),
  `--new` (non vues), popup sur la page ; `.whatsnew_seen` local.
- **Flags** : `studio/flags.py` (variables d'environnement / `.env` → `v35`, `doc3d`, `assistant`, `link`).

---

## 18. Installation et dépendances

### 18.1 Setup
- Windows : `setup.ps1` (winget : Python 3.12, FFmpeg, Node) ; macOS : `setup.sh` (Homebrew ; uv's Python 3.12 sur macOS 26.0-26.2).
- Crée `.venv`, installe `requirements.txt` (WhisperX → PyTorch, gros téléchargement), `npm install`, Chrome headless de
  HyperFrames, `.env` depuis `.env.example`. Le membre tape lui-même « I AGREE » (`accept-license.txt`).
- `studio.preflight` : vérifie disque, cookies, outils, effets, clé Gemini, GPU (lignes `GPU OFF / BROKEN / INSTALLING /
  LEFTOVERS`...).
- Environnements séparés : `.venv_voice` (Chatterbox, `tools/voice_requirements.txt`), `.venv_ears` (earshot 0.4.0,
  `tools/ears_requirements.txt` + `ears_constraints.txt`).

### 18.2 `requirements.txt` (état au 2026-11-22)
Non épinglés : `google-genai`, `requests`, `python-dotenv`, `truststore`, `Pillow`, `flask`, `yt-dlp`, `whisperx`,
`open-clip-torch`, `sentencepiece`, `edge-tts`. Bornés : `cryptography>=42`, `rembg[cpu]>=2.0`, `soundfile>=0.12.1`,
`librosa>=0.10.2`, `numpy<2.3`, `pycryptodome>=3.4.3,<4.3`. Épinglés : `opencv-python-headless==4.10.0.84`, `streamlink==8.6.3`.
Node : `hyperframes 0.7.111` (lockfile présent). Engine Node ≥ 20.

---

## 19. Tests et outillage

- 166 **selftests** dans `tools/*_selftest.py` (ex. `cloud_export_selftest.py` 4 868 l., `reaper_kit_selftest.py` 4 535,
  `smartlib_selftest.py` 3 788, `livewatch_selftest.py` 3 186, `autopilot_selftest.py` 2 610, `team_selftest.py`,
  `fetch_lanes_selftest.py`, `capcut_selftest.py`, `gta6_selftest.py`...) ; fichiers « golden » (`tools/*_golden/`) pour comparer
  sorties de prompts, pages et exports. Pas de framework (pytest) déclaré ; pas d'exécution en CI.
- `tools/i18n_selftest.py --strict` pour les 7 langues.
- Outils : imports d'assets (`import_stock`, `import_icons`, `import_transitions`, `import_burns`, `get_fonts`, `commons_grab`),
  `gpu_setup.py`, `free_space.py`, `hf_split.py`, `media_sheet.py`, `premiere_rebuild.py`, `capcut_fx_probe.py`...

---

## 20. CI / GitHub Actions / image Docker

- Un seul workflow : `.github/workflows/cloud-image.yml`, **déclenchement manuel** (`workflow_dispatch`), jamais sur push.
- `publish=false` : build + selftest de l'image sur le runner GitHub ; `publish=true` : push vers `ghcr.io/<owner>/yta-render`,
  digest écrit dans le résumé (à reporter dans `studio/cloud.py IMAGE`). Refusé tant que `cloudbox/SOURCE_OFFER.md` contient une
  ligne `OWNER TODO`.
- Permissions du workflow : `contents: read`, `packages: write`. Actions : `actions/checkout@v4`, `docker/setup-buildx-action@v3`,
  `docker/build-push-action@v6`, `docker/login-action@v3` (tags majeurs, pas de SHA).
- FFmpeg de l'image : build BtbN `n7.1.5` avec SHA-256 vérifié.
- L'image ne contient que l'agent de box + l'échafaudage HyperFrames : ni code studio, ni assets, ni licence, ni clé. Le paquet
  ghcr doit être rendu public pour être tiré par une box louée.

---

## 21. Gouvernance du dépôt

- **Auteurs (historique Git)** : identités et chiffres non vérifiables dans cette copie (dossier `.git` absent).
- **Rythme** : 787 commits depuis le 2026-05-01, dont 466 en novembre 2026 ; messages de commit en anglais descriptif, souvent
  référencés à un rapport de bug (`bug mwmdsbce...`).
- **Distribution** : un code de licence valide suffit; aucune invitation GitHub Griovo n’est requise.
- **Règles écrites pour les agents** : présentes à l'identique dans `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `README.md` (règle
  anti-reconstruction) et `LICENSE`; les anciennes références à des sections 8 ou 9 sont obsolètes.
- **Contributions membres** : passent par les rapports de bug avec correctif (`--with-fix`) revus par le propriétaire, et par le
  marché d'add-ons (revue manuelle) ; les modifications locales non remontées sont gérées par la fusion 3-way de l'autoupdate.
- **Historique de décisions** : les docstrings des modules et les skills datent la plupart des règles (ex. « 2026-11-15, Papa Tahibou TALL: ... »),
  ce qui documente le pourquoi de chaque comportement dans le code lui-même.

---

## 22. Index des fichiers et mécanismes sensibles (carte factuelle)

Liste neutre des endroits où se trouvent les mécanismes de contrôle, de secrets, d'exécution de code et de réseau — pour orienter
l'audit, sans jugement.

| Thème | Où regarder |
| --- | --- |
| Vérification de licence / signature | `yta_license.py` : `verify()` l.84, `require()` l.2042, `check()` l.165 |
| Révocation | `licenses/revoked.txt`, `verify()` |
| Identifiant machine / appareil | `yta_license.py` `_machine_id_live()` l.205, `device_code()` l.266 |
| Check-in et télémétrie envoyée | `yta_license.py` `checkin()` l.355, `_gate_tele()` l.1871, `_login()` l.339 |
| Verdicts et arrêts | `device_gate()` l.556, `_verdict_stop()`, `licenses/devices.json` |
| Règle des 48 h | `update_gate()` l.1350, `_decide()` l.1273, `GRACE_H`, `UPD_FREE`, `PASS_DIR` |
| Comptes propriétaire | `OWNER_MEMBERS`, `OWNER` |
| Gates d'import | `studio/__init__.py`, `app/__init__.py`, en-tête de chaque module lancé par chemin |
| Mise à jour / git | `studio/autoupdate.py` : `OFFICIAL`, `PROTECTED`, `_repair()` l.980, `_merge3()` l.945 |
| Exposition réseau du serveur | `app/server.py` l.34-60 (`_this_pc_only`), l.1730 (`/api/restart`), l.1945 (bind), l.229 (taille upload) |
| Chargement dynamique de code utilisateur | `studio/user_styles.py` l.354, `studio/stickman/themes.py` l.240, `studio/animbuilder.py` l.774, `studio/textfx.py` l.632 |
| Analyse statique des add-ons | `studio/addons.py` l.~1530-1560 (AST), `_own_secret()` l.83, `_hotlinks()` l.219 |
| Masquage des secrets (bug reports) | `studio/bugreport.py` l.~86-220, l.329 |
| Clés cloud | `studio/cloudkeys.py` (`scrub`), `studio/cloud.py`, `studio/cloudssh.py`, `cloudbox/sshd_config` |
| Proxys / cookies | `studio/netproxy.py`, `studio/adspower.py`, `.lanes/` |
| Team mode (secret, gate) | `studio/teamgit.py` (gate, sealed JSON), `studio/teamsend.py` |
| Agents headless | `studio/headless.py` |
| Publication YouTube via navigateur | `studio/videopost.py`, skill `youtube-post` |
| Autorisations de l'agent | `.claude/settings.json` |
| Dépendances | `requirements.txt`, `package.json`, `package-lock.json`, `tools/*_requirements.txt` |
| CI / image | `.github/workflows/cloud-image.yml`, `cloudbox/*` |
| Ancien pipeline non maintenu | `main.py`, `editor.py`, `footage_fetcher.py`, `query_generator.py`, `transcriber.py`, `remotion_bridge.py`, `config.py` |

Faits constatés dans cette copie au 2026-11-22, sans conclusion :
- Pas d'appel `shell=True` dans `studio/` ni `app/` ; pas de `pickle.load`, `yaml.load`, ni `verify=False` / `CERT_NONE`.
- Les seules occurrences de `eval(`/`exec(` dans `studio/` sont des `.eval()` de modèles PyTorch et des chaînes de désamorçage
  de texte dans `animtext.py`.
- Les fichiers secrets présents à la racine (`.env`, `cookies.txt`, `yta-license.key`, `yta-license.root`, `.yta-device.json`)
  sont bien couverts par `.gitignore` (`git check-ignore`).
- Les outils d'émission de licences et de synchronisation des appareils ne sont pas dans le dépôt.

---

## 23. Glossaire

| Terme | Sens |
| --- | --- |
| The Reaper | Nom communautaire de l'outil (Auto B-Roll Studio) |
| Membre | Personne à qui le propriétaire a remis un code de licence valide |
| Desk / bureau | Un module fonctionnel avec sa page et son skill (Shorts Studio, Clipping Farm...) |
| Skill | Fichier d'instructions `.claude/skills/<nom>/SKILL.md` chargé par Claude pour un travail |
| Slug | Identifiant d'un projet (`projects/<slug>/`) |
| Shot / plan | Un segment de la vidéo avec son footage ou son template |
| Template | Graphique animé HyperFrames (compteur, carte, liste...) défini par un style |
| Style / theme.py | Grammaire de montage + look ; `theme.py` = code Python d'un style |
| Style pack | Style livré dans `library/style_pack/<id>/` |
| Reap / reaper | Étudier une vidéo/chaîne pour en cloner le style (Video Reaper), le format de script (Script Reaper), etc. |
| Line check | Vérification que chaque plan montre exactement ce qui est dit |
| Lane | Voie de téléchargement (proxy + cookies) |
| Check-in | Appel périodique au service de licence (Cloudflare Worker) |
| Verdict | Réponse du service : ok / refused / stop |
| Règle des 48 h | Arrêt du nouveau travail si la copie n'a pas pu se mettre à jour depuis 48 h |
| Fast export | Export vers Premiere/CapCut sans rendu complet |
| Cloud render | Rendu sur GPU loué (RunPod) avec la clé du membre |
| Effort Full / Faster | Niveau de vérification choisi par le membre |
| Team mode | 2 PC du même membre reliés par un dépôt GitHub privé |
