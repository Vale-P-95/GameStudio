# Plugin e skill di terze parti per Claude Code

> Dal 1/1/2027 molte skill elencate qui sono state tolte: l'elenco e come riprenderle in [SKILLS.md](../SKILLS.md). Questa pagina resta come registro di fonti e licenze.

Strumenti gratuiti aggiunti al progetto il 20/12/2026. Nessuno richiede software a pagamento;
alcuni possono usare API esterne a pagamento **solo se** imposti le relative chiavi.

## Plugin (marketplace ufficiale Anthropic)

Abilitati a livello progetto in `.claude/settings.json`:

```json
"enabledPlugins": {
  "context7@claude-plugins-official": true,
  "playwright@claude-plugins-official": true
}
```

Il marketplace `claude-plugins-official` ([anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official),
licenza del repository Apache-2.0, commit c9308d8) non va dichiarato in `extraKnownMarketplaces`: una voce
`nome@claude-plugins-official` in `enabledPlugins` basta a dichiararlo (documentazione Claude Code, "Manage plugins for your organization").

### Come si attivano

1. Avvia Claude Code nella cartella del repository e accetta la finestra di fiducia della cartella (workspace trust).
2. `enabledPlugins` nel repository **abilita** i plugin ma non li scarica. Se in `/plugin` (scheda Errors) compare
   "isn't installed here", installali una volta:
   ```bash
   claude plugin install context7@claude-plugins-official --scope project
   claude plugin install playwright@claude-plugins-official --scope project
   ```
   oppure dall'interfaccia `/plugin`. Claude Code mostra un avviso di fiducia prima dell'installazione.
3. Verifica con `/plugin` o `/mcp`.

### context7

- **Cosa fa**: server MCP remoto di Upstash che recupera documentazione aggiornata e per versione di librerie
  (es. three.js, Phaser, Vite, Godot) per evitare API inventate o obsolete.
- **Requisiti**: nessuno in locale (server HTTP remoto `https://mcp.context7.com/mcp`).
- **Dati inviati**: i nomi delle librerie e le domande di ricerca vanno ai server di Context7.
- **Costo**: gratis in forma anonima con limiti di frequenza. Facoltativo: `CONTEXT7_API_KEY` (account Context7) per limiti più alti.
- **Licenza**: plugin nel marketplace ufficiale (Apache-2.0); il servizio è di Upstash, con i suoi termini.

### playwright

- **Cosa fa**: server MCP di Microsoft (`@playwright/mcp`) per controllare un browser: aprire pagine, cliccare,
  compilare form, fare screenshot. Utile per provare i prototipi web e raccogliere screenshot in `production/qa/evidence/`.
- **Requisiti**: Node.js con `npx`. Al primo avvio `npx` scarica `@playwright/mcp@latest` da npm (versione non fissata)
  e può servire scaricare un browser (es. `npx playwright install chromium`).
- **Costo**: gratis (Apache-2.0).

## Skill copiate in `.claude/skills/`

### `engine-guide` e `asset-gen` (godogen)

Fonte: [htdt/godogen](https://github.com/htdt/godogen), commit 07eaa1d (21/11/2026), licenza MIT
(`.claude/skills/LICENSE-godogen`, `.claude/skills/NOTICE-godogen`). Copiate senza modifiche; i nomi non collidono con le skill esistenti.

- **engine-guide**: aiuta a scegliere l'engine (Godot 4 C# o GDScript, Bevy, Babylon.js, three.js, HTML), installare la toolchain,
  impostare il progetto, catturare screenshot e video in headless (movie writer di Godot) ed evitare errori silenziosi.
  Solo documentazione. Quando la si usa, l'agente può installare strumenti (Godot da GitHub, .NET, Node/Vite, ffmpeg,
  ImageMagick, xvfb). Gratis.
- **asset-gen**: generazione di immagini, sprite, sprite animati, modelli 3D, audio e voci. Contiene script Python
  (`asset-gen/scripts/`, non eseguiti durante l'installazione).
  - **API a pagamento**, usate solo se imposti le chiavi: `OPENAI_API_KEY` (immagini GPT-Image, circa 2,2 centesimi a immagine
    1024x1024 in batch), `XAI_API_KEY` (video Grok, 8-14 centesimi al secondo), `GEMINI_API_KEY`/`GOOGLE_API_KEY`
    (voci TTS e musica Lyria), `TRIPO_API_KEY` (3D, tramite la CLI `tripo-cli` da npm). Prompt e immagini di riferimento
    vengono inviati a questi servizi.
  - **Generazione locale gratuita** con [godogen_assets](https://github.com/htdt/godogen_assets): richiede GPU NVIDIA,
    circa 130 GB di disco, un token Hugging Face e un lungo download. Senza chiavi né GPU la skill ripiega su `qwen-image`
    locale (solo asset semplici).
  - Dipendenze Python: `openai`, `xai-sdk`, `google-genai`, `requests`, `numpy`, `pillow`; più `ffmpeg`/`ffprobe` e,
    facoltativo, Blender.
  - La skill dice all'agente di chiedere conferma prima della prima chiamata a pagamento: indica sempre "solo gratis"
    o un budget nella richiesta.
  - Si sovrappone in parte a `create-game-assets` e `asset-spec` (che restano le skill di riferimento per art bible e licenze degli asset).

### `webapp-testing` (Anthropic)

Fonte: [anthropics/skills](https://github.com/anthropics/skills) (`skills/webapp-testing`), commit c82f95b (04/12/2026),
licenza Apache-2.0 (`.claude/skills/webapp-testing/LICENSE.txt`, `NOTICE`). Copiata senza modifiche.

- **Cosa fa**: testa applicazioni web locali con script Python Playwright: avvia il server (`scripts/with_server.py`),
  verifica il comportamento, cattura screenshot e log della console.
- **Requisiti**: Python 3, `pip install playwright` e `playwright install chromium`. Lavora su `localhost`.
- **Costo**: gratis.

---

# Ottimizzazione di Claude Code e risparmio token (aggiunti il 20/12/2026)

Scelti per non entrare in conflitto con CCGS (agenti, skill, hook, statusline) e con le 46 skill di
awesome-gamedev-agent-skills. Tutti gratuiti.

## security-guidance (plugin ufficiale Anthropic)

Abilitato in `.claude/settings.json` (`security-guidance@claude-plugins-official`), dal marketplace
`claude-plugins-official` (commit c9308d8, Apache-2.0). Si installa come context7 e playwright:
`claude plugin install security-guidance@claude-plugins-official --scope project`.

- **Cosa fa qui**: avvisi istantanei (regex, nessun modello) quando Claude scrive codice pericoloso
  (`innerHTML`, deserializzazione non sicura, segreti nel codice, TLS disattivato…) e, a ogni `git commit`,
  cerca chiavi API vere nelle righe aggiunte. Tutto in locale, senza token.
- **Revisioni con il modello spente**: il plugin di default manda il diff a Opus a ogni fine turno e a ogni
  commit, il che consuma molti token. In `.claude/settings.json` c'è `"env": {"ENABLE_CODE_SECURITY_REVIEW": "0"}`, che
  le spegne lasciando attivi avvisi e ricerca delle chiavi. Per riaccenderle prima di un rilascio togli quella riga.
- **Requisiti**: Python 3.8+ sul PATH.
- **Convivenza con CCGS**: aggiunge i propri hook a quelli di CCGS (che restano tutti attivi); `/security-audit`
  di CCGS resta l'audit completo prima di una pubblicazione.

## Serena (server MCP, solo lettura)

Fonte: [oraios/serena](https://github.com/oraios/serena) (GPL-3.0/MIT). Configurazione in `.mcp.json` e `.serena/project.yml`.

- **Cosa fa**: Claude trova simboli, riferimenti e definizioni nel codice GDScript tramite il language server
  di Godot, invece di leggere file interi. Meno token per ogni ricerca nel codice.
- **Perché in sola lettura** (`read_only: true`): gli strumenti di modifica di Serena scavalcherebbero gli hook
  di CCGS su Write/Edit (`validate-write.sh`, ecc.). Le modifiche restano a Write/Edit di Claude Code.
- **Memorie spente** (`ignored_memory_patterns: [".*"]`): la memoria di sessione del progetto è
  `production/session-state/active.md`; due memorie parallele si contraddirebbero.
- **Ignora** `addons/`, `.godot/`, `builds/`.
- **Installazione sul PC** (una volta):
  1. Installa [uv](https://docs.astral.sh/uv/getting-started/installation/) (Windows: `winget install astral-sh.uv`).
  2. `uv tool install -p 3.13 serena-agent`
  3. Apri Claude Code nella cartella del repository e approva il server `serena` quando lo chiede (`/mcp` per verificare).
- **Requisito per GDScript**: l'editor Godot deve essere aperto sul progetto (il language server integrato
  ascolta sulla porta 6008; Serena non avvia Godot da solo). Funziona solo dopo che esiste `project.godot`.
- Se Serena non è installato, Claude Code segnala il server come non avviato e tutto il resto funziona.

## RTK – Rust Token Killer (si installa sul PC, non nel repository)

Fonte: [rtk-ai/rtk](https://github.com/rtk-ai/rtk) (Apache-2.0; il motore a pipeline facoltativo è BUSL-1.1,
gratuito per l'uso normale).

- **Cosa fa**: un hook di Claude Code comprime l'output dei comandi (git, test, build, `ls`…) prima che Claude
  lo legga. Fino al 90% di output in meno su quei comandi (non sul costo totale). `rtk gain` mostra il risparmio.
- **Installazione** (Windows): `winget install rtk-ai.rtk`, poi `rtk init -g --agent claude`. Va nelle impostazioni utente (`~/.claude/settings.json`), non nel repository.
- **Non attivare** le "pipeline" e `rtk-proxy`: mandano contenuti ad altri modelli con le tue chiavi.
- **Convivenza con CCGS**: gli hook di CCGS su `git commit`/`git push` leggono il comando originale, quindi
  continuano a funzionare.

## ccusage (nessuna installazione)

[ryoppippi/ccusage](https://github.com/ryoppippi/ccusage) (MIT). Legge i log locali di Claude Code e mostra token e costi
per giorno, sessione e finestra di 5 ore: `npx ccusage@latest` (serve Node.js). Non tocca il progetto.

## `stay-within-limits` (Builder.io, aggiunta il 21/12/2026)

Fonte: [BuilderIO/skills](https://github.com/BuilderIO/skills) (`skills/stay-within-limits`), commit 575d037, licenza MIT
(`.claude/skills/stay-within-limits/LICENSE`). Copiata senza modifiche.

- **Cosa fa**: tiene il lavoro lungo o parallelo dentro il limite di 5 ore e quello settimanale: ondate di massimo 3
  sessioni, controllo dell'uso tra un'ondata e l'altra, pausa al 95% e ripresa solo a finestra libera.
- **Nel progetto**: applicata in [PIANO-CONSUMI.md](../PIANO-CONSUMI.md). Nelle sessioni cloud il comando `ccusage` non
  funziona (legge i log locali): si usa lo stato del limite delle sessioni.
- **Costo**: gratis.

## Comandi già inclusi in Claude Code

`/context` (cosa occupa il contesto), `/usage` (quanto pesano skill, plugin e MCP, con suggerimenti),
`/clear` tra un compito e l'altro (costa meno di `/compact`). Guida ufficiale: https://code.claude.com/docs/en/costs

## Valutati e lasciati fuori (conflitti)

| Strumento | Motivo |
|---|---|
| ccstatusline | CCGS ha già la sua statusline (`.claude/statusline.sh`); ne può esistere una sola. |
| code-review (plugin ufficiale) | Stesso nome e scopo della skill `/code-review` di CCGS (e del comando integrato). |
| Superpowers | Si sovrappone al flusso di CCGS (brainstorm, piano, review). |
| GodotPrompter (plugin intero) | È costruito su Superpowers, aggiunge un hook di avvio, 9 agenti e circa 50 skill che duplicano CCGS e awesome-gamedev. Copiate solo le 2 skill sugli addon già installati (sotto). |
| Godot-MCP (IvanMurzak) | Rimandato: richiede l'editor Godot **.NET**, l'SDK .NET 10 e una soluzione C# nel progetto, e la modalità predefinita passa dal relay cloud ai-game.dev. Va deciso quando esiste `project.godot` e se si usa il C#. |

## Skill copiate da GodotPrompter

Fonte: [jame581/GodotPrompter](https://github.com/jame581/GodotPrompter), commit 27fb5b2 (v1.18.1), licenza MIT
(`.claude/skills/LICENSE-GodotPrompter`, `NOTICE-GodotPrompter`).

- `dialogue-manager`: uso dell'addon Dialogue Manager (file `.dialogue`, balloon, condizioni, C#).
- `phantom-camera`: uso dell'addon Phantom Camera v0.12 (priorità, follow, transizioni).
- Modifiche: i rimandi alle "Related skills" puntano alle skill di questo repository; nota sulla versione 4.3.0 di Dialogue Manager.
- Non copiata `limboai` (LimboAI è ora installato in `addons/limboai`, v1.8.1: vedi `docs/third-party/godot-addons.md`). **Attenzione**: LimboAI v1.8.1 non funziona con Godot 4.8
  (issue limbonaut/limboai#477, l'editor diventa inutilizzabile); il supporto 4.8 è su `master` ma non ancora in una release.

---

# Skill per il fantasy RPG open world (aggiunte il 20/12/2026)

Gioco di riferimento: fantasy RPG open world 3D in Godot con creature da mitologie e folklore, combattimento action
e boss a più fasi. Tutto gratuito. Prima di aggiungere ogni skill è stato verificato che il nome non esista già
e che non copra lo stesso compito di una skill presente.

## Skill aggiunte

| Skill | Fonte | A cosa serve qui | Perché non è un doppione |
|---|---|---|---|
| `godot-genre-open-world` | gd-agentic-skills | Streaming a chunk, floating origin oltre i 5000 m, HLOD, stato persistente delle zone scaricate, scoperta dei punti di interesse | Nessuna skill esistente tratta il mondo aperto |
| `godot-scene-management` | gd-agentic-skills | Cambio scena e caricamento asincrono di risorse senza scatti | `godot-nodes-scenes` copre la struttura delle scene, non il caricamento in background |
| `multithreading` | GodotPrompter | WorkerThreadPool, Mutex, `call_deferred`, caricamento in thread | Nessuna skill esistente sui thread |
| `godot-combat-system` | gd-agentic-skills | Hitbox/hurtbox, `DamageData`, componente salute, i-frame, combo | `game-feel` copre solo la sensazione dei colpi, `rpg` solo le formule |
| `design-action-combat` | MengTo/Skills | Progettazione di ogni azione (avvio, finestra attiva, recupero), schivata e parata, postura, lock-on, test deterministici | Breve e indipendente dall'engine; `team-combat` di CCGS la può usare |
| `game-bosses` | MengTo/Skills | Boss con segnali leggibili, attacchi a impegno, cambi di fase, creature a più parti, ricompense | Nessuna skill esistente sui boss. Gli script in `scripts/` sono JavaScript (Node) per controllare i dati dell'incontro |
| `state-machine` | GodotPrompter | Macchine a stati (enum, nodi, Resource) per giocatore, creature e fasi del boss | `game-ai` sceglie il modello di IA, non implementa FSM in Godot |
| `godot-genre-action-rpg` | gd-agentic-skills | Progressione, loot con rarità e affissi, slot di equipaggiamento, abilità ad area | `rpg` è indipendente dall'engine; questa dà il codice Godot |
| `godot-quest-system` | gd-agentic-skills | Missioni come Resource, obiettivi, catene ramificate, salvataggio | `rpg` tratta le missioni solo in breve |
| `godot-inventory-system` | gd-agentic-skills | Slot, stack, peso, equipaggiamento, drag and drop, crafting dalle parti dei mostri | Scelta al posto di `inventory-system` di GodotPrompter (sotto) |
| `ability-system` | GodotPrompter | Abilità con costo e ricarica, buff e debuff, stati alterati (veleno, stordimento), tag | Più completa della parte abilità di `godot-genre-action-rpg` |
| `ai-navigation` | GodotPrompter | NavigationAgent3D, steering, pattuglie, inseguimento per le creature | `game-ai` è teoria indipendente dall'engine |

**Modifiche**: le skill di gd-agentic-skills e GodotPrompter rimandano a molte altre skill della loro libreria che qui
non ci sono. In fondo a ogni SKILL.md c'è una tabella "Nota di GameStudio" che indica la skill da usare in questo
repository. Le due skill di MengTo/Skills sono copiate senza modifiche.

**Licenza LGPL-3.0 (gd-agentic-skills)**: vale per i file delle skill. Se copi uno degli script `.gd` di esempio nel
gioco, mantieni l'intestazione di licenza o riscrivilo; il resto del gioco non ne è toccato.

**Versione di Godot**: gd-agentic-skills è scritto per Godot 4.7+, GodotPrompter per 4.3+.

## Blender MCP ufficiale (Blender Lab)

Configurato in `.mcp.json` come server `blender`:

```json
"blender": {
  "type": "stdio",
  "command": "uvx",
  "args": ["--from", "git+https://projects.blender.org/lab/blender_mcp.git#subdirectory=mcp", "blender-mcp"]
}
```

- **Cosa fa**: Claude legge la scena di Blender e ne usa l'API Python (modellazione, materiali, export glTF per Godot).
- **Perché questo e non `ahujasid/blender-mcp`**: è il progetto ufficiale di Blender Lab, GPL-3.0, senza telemetria
  né piani a pagamento. Il server della community invia di default dati d'uso anonimi e offre un piano Premium per
  la generazione 3D. Entrambi usano la porta 9876: non attivarli insieme.
- **Requisiti**: **Blender 5.1 o successivo**, `uv` (già richiesto da Serena) e Git.
- **Installazione sul PC** (una volta):
  1. In Blender: Modifica > Preferenze > Sistema, attiva "Allow Online Access".
  2. Preferenze > Get Extensions: aggiungi il repository `https://lab.blender.org/`, poi installa e attiva l'add-on "MCP".
  3. Nel pannello dell'add-on lascia host `localhost` e porta `9876`, e attiva Auto Start (o premi il pulsante di avvio).
  4. Apri Claude Code nella cartella del repository con Blender aperto e approva il server `blender` (`/mcp` per verificare).
- **Sicurezza**: il server può eseguire codice Python dentro Blender. Salva il file `.blend` prima di chiedere modifiche grandi.
- Se Blender è chiuso, Claude Code segnala il server come non connesso e tutto il resto funziona.

## Skill per Blender

Aggiunte il 20/12/2026 in `.claude/skills/`. Elenco per area in `.claude/skills/README.md`.

- **EL4CTEO/blender-skills** (commit 164b01d, MIT): 26 skill `blender-*` su 28, scritte per Blender 5.2 LTS e 5.3
  (sul PC c'è la 5.3.1, la versione consigliata dal progetto). Ogni skill ha script `bpy` verificabili: QA di
  topologia e UV, retopologia e decimazione con budget di triangoli, bake, Rigify, LOD, export con preset `godot`
  e reimport del GLB per confrontare mesh, skin e animazione fotogramma per fotogramma.
  - Usano il Blender MCP ufficiale quando la scena è aperta ("Blender bridge"), altrimenti lanciano Blender in
    background su un `.blend` salvato: `python .claude/skills/blender-core/scripts/run_in_blender.py --list`.
    Richiede Python 3.9+; il percorso di Blender si imposta con `BLENDER_EXE` se non lo trova da solo.
  - Nessuna chiamata di rete o telemetria negli script (controllato con grep su `urllib`, `requests`, `socket`, URL e chiavi).
  - Escluse `blender-gaussian-splats` (scansioni 3D Gaussian) e `blender-video-editing` (montaggio e camera tracking):
    non servono al gioco. `blender-core` le nomina ancora nella sua tabella; se servissero, si copiano dalla stessa fonte.
- **majidmanzarpour/blender-game-skills** (commit f5a1a73, MIT): `blender-image-to-3d`. Da concept art o
  turnaround (anche generati con Higgsfield) a un asset di gioco riggato ed esportato in GLB, a fasi: ogni fase passa
  solo se i render confrontati con il riferimento rientrano nella tolleranza. Copre esplicitamente creature,
  quadrupedi e personaggi. Tutto locale, solo `bpy` e Pillow.
- **Come convivono con le skill esistenti**: per un modello 3D da un'immagine usa `blender-image-to-3d`; per un
  modello generato da IA (Tripo, Higgsfield) resta `asset-gen`, poi `blender-retopology-uv` e `blender-asset-qa`
  per pulirlo; `create-game-assets` e `asset-spec` restano il riferimento per stile e licenze. Su Godot dopo
  l'import valgono `godot-3d-essentials` e `godot-animation`.

### Skill Blender valutate e lasciate fuori

| Fonte | Motivo |
|---|---|
| arjun988/blender-skills (95 skill) | Scritte per il server MCP della community (`ahujasid`), in conflitto con quello ufficiale sulla porta 9876; soprattutto linee guida di stile senza script, con nomi generici (`rigging`, `animation`, `materials`) che si scontrano con le skill esistenti. |
| RobLe3/cc-blender-skill (30 skill) | Si sovrappone quasi del tutto a EL4CTEO, con un orchestratore `text-to-blender` che competerebbe con `blender-core`. |
| gokayfem/image-to-sculpt | Usa API a pagamento di fal.ai per le viste generate; `blender-image-to-3d` fa lo stesso lavoro in locale. |
| Somiona/OpenVibeModel (19 skill) | Pensate per personaggi umani in stile anime, documentazione principalmente in cinese, si sovrappongono a EL4CTEO. |
| luccacerfz/character-factory-skills | La pipeline finisce in Unity, non in Godot. |
| new-experement/blender-asset-studio | Una sola skill che si sovrappone a `blender-asset-qa` e `blender-image-to-3d`. |
| scenario-labs/skills | Pensate per il servizio a pagamento Scenario. |

## Valutati e lasciati fuori

| Strumento | Motivo |
|---|---|
| `inventory-system` (GodotPrompter) | Doppione di `godot-inventory-system`, che copre anche equipaggiamento e crafting. |
| `component-system` (GodotPrompter) | Hitbox, hurtbox e salute come componenti sono già in `godot-combat-system`. |
| `godot-rpg-stats`, `godot-economy-system` (gd-agentic-skills) | Si sovrappongono a `rpg`, `survival-crafting` e `balance-check`. |
| `godot-3d-world-building` (gd-agentic-skills) | Tratta GridMap e CSG per livelli a blocchi, non terreni aperti. |
| `godot-animation-tree-mastery` (gd-agentic-skills) | Si sovrappone a `godot-animation`. |
| `design-game-encounters`, `build-game-monster-system` (MengTo/Skills) | Scritti per Three.js e giochi web. |
| Libreria completa gd-agentic-skills (184 skill) | Duplica gran parte delle skill Godot esistenti e include Bevy. |
| MCP for Blender (`ahujasid/blender-mcp`) | Sostituito dal server ufficiale (vedi sopra). |
| Pandora (database RPG per Godot) | Ancora in alpha secondo il suo README. Il bestiario si fa con `godot-resources` (una Resource per creatura) e il registro entità di CCGS (`design/registry/`). |
| Skill per terreno e LOD in Godot | Nessuna skill gratuita dedicata trovata oltre a quelle aggiunte; Terrain3D ha una buona documentazione propria. |

# Skill di narrativa, trame e lore (aggiunte il 20/12/2026)

Ricerca su GitHub e nei cataloghi di skill (circa 40 repository letti) di skill gratuite per scrittura di storie,
narrative design, worldbuilding, quest, personaggi, dialoghi ramificati e lore. Criteri: licenza aperta che permette
l'uso commerciale, contenuto concreto (procedure, checklist, template), nessuna API a pagamento, nessun conflitto di nome
o di ruolo con le skill e gli agenti già presenti. Elenco per area in `.claude/skills/README.md`.

## Skill aggiunte

- **fcsouza/agent-skills** (commit a4a46b8, MIT): `worldbuilding`, `story-structure-game`, `quest-mission-design`,
  `quest-narrative-coherence`, `character-design-narrative`. Ogni skill ha template e fonti (Schell, GDC). Le skill di quest
  tengono due file nel progetto: `docs/world-lore.md` (il mondo come stabilito) e `docs/quest-registry.md` (ogni quest con
  NPC, luogo, fazioni e ricompense) e rifiutano una quest che contraddice la lore o usa un NPC già occupato.
  `quest-mission-design` contiene un esempio in TypeScript (`boilerplate/quest-system.ts`): in Godot vale `godot-quest-system`.
  Nominano `game-economy-design` e il comando `game-quest`, che qui non ci sono: per le ricompense usare `rpg` e `balance-check`.
- **rondorkerin/gamestack** (commit 0419358, MIT): `worldbuilding-and-lore`, `narrative-and-quest-design`,
  `pacing-and-the-player-journey`, `ai-authored-content-coherence`. Ognuna ha `GUIDE.md` (il perché, con esempi da
  FromSoftware, Morrowind, Elden Ring, RDR2) e `CHECKLIST.md` (cosa fare e come verificarlo). Il plugin completo carica un
  "preamble" che crea `.gamestack/bible/`: le quattro skill copiate non lo richiamano, quindi non viene creato nulla.
  Rimandano ad altre skill del plugin (`open-world-design`, `procedural-generation`) non copiate: qui valgono
  `godot-genre-open-world` e `procedural-gen`.
- **ncdlek/game-dev-agent-skills** (commit 20d63af, MIT): `game-quest-narrative-architect`. Quest come macchine a stati
  salvabili, matrice dei softlock (NPC morti, ordine imprevisto), rami che si ricongiungono, esempio completo di quest
  secondaria e `scripts/validate_quest_graph.py` (solo libreria standard, legge un JSON e segnala prerequisiti circolari e
  contenuti irraggiungibili).
- **mattstruble/skills** (commit 1e9f522, MIT): `game-narrative`. NPC con agenda propria, narrativa scoperta in ordine libero,
  meccaniche di deduzione, regola per cui ogni dialogo reattivo deve aggiungere informazione.
- **minh190902/gd-skills** (commit 02d67f5, MIT): `gd-narrative-design`. Tabelle scelta e conseguenza, payoff dei flag,
  archi dei personaggi. `scripts/dialogue_audit.py` (solo libreria standard, sola lettura) analizza i file `.dialogue` di
  Dialogue Manager; la configurazione facoltativa va in `docs/design/gd.config.json`. La skill nomina file e skill del suo
  framework (`PROJECT.md`, `gd-originality`, `moves_log.py`) che qui non ci sono: al posto di `PROJECT.md` leggere
  i pilastri in `docs/decisions/0002-direzione-gioco.md`.
- **hermes-hq/hodios-dist** (commit 88b52b6, CC0-1.0): `design-fictional-creature` (utile per il bestiario in
  `design/bestiary/`: nicchia, anatomia, comportamento, folklore e ruolo di gioco, con il vincolo di non copiare creature di
  altri franchise) e `design-plot-twist`. Sono prompt singoli con un formato d'uscita fisso.

### Come convivono con l'esistente

- Gli agenti CCGS restano i responsabili: `narrative-director` (struttura), `world-builder` (lore), `writer` (testi), coordinati
  da `/team-narrative`. Le nuove skill sono il loro manuale di tecnica.
- Due skill sul mondo: `worldbuilding` produce la bibbia del mondo, `worldbuilding-and-lore` decide come la lore arriva al giocatore.
- Quest: progettazione con `quest-mission-design` e `narrative-and-quest-design`, controllo di coerenza con
  `quest-narrative-coherence`, robustezza e softlock con `game-quest-narrative-architect`, codice con `godot-quest-system`.
- Dialoghi: scrittura con `character-design-narrative`, implementazione con `dialogue-manager`, verifica con `gd-narrative-design`.

## Valutati e lasciati fuori

| Fonte | Motivo |
|---|---|
| gofastercloud/worldbuilder (MIT) | Ottimo per la lore causale, ma considera "progetto" qualunque cartella con `project.yaml`, e la radice del repository ne ha già uno (CCGS): si attiverebbe su tutto il repository. Ha anche skill `worldbuilding` e `writing` con nomi in conflitto. Si può usare in un repository separato. |
| haowjy/creative-writing-skills (Apache-2.0) | Pensato per la narrativa in prosa; il suo agente `writer` si scontra con quello di CCGS e `story-memory` duplica `quest-narrative-coherence`. |
| danjdewhurst/story-skills (MIT) | Buoni modelli di struttura (tre atti, viaggio dell'eroe, Save the Cat, Kishotenketsu), ma ogni skill dipende dalla sua CLI `story` e dalla sua struttura di progetto per romanzi. |
| jtydhr88/screenwriting-skills (MIT) | Per cinema e TV; i file di riferimento contengono citazioni di libri protette da copyright che il NOTICE esclude dalla licenza MIT. |
| revfactory/harness-100 `05-game-narrative` (Apache-2.0) | Pipeline a 5 agenti che richiede Agent Teams e duplica `/team-narrative`; agente `worldbuilder` in conflitto con `world-builder`. |
| omer-metin/skills-for-antigravity (Apache-2.0) | Superficiale rispetto alle scelte sopra; diverse skill rimandano ad API a pagamento. |
| ericrisco/rsc-harness `game-storytelling` (MIT) | Si sovrappone a `story-structure-game` e a `narrative-director`. |
| cloud-oc/GameQuestDesignerSkill (Apache-2.0) | Metodo valido ma tutto in cinese; coperto da `quest-mission-design` e `game-quest-narrative-architect`. |
| leapwithluvi/storycraft-skills, forsonny/The-Crucible-Writing-System (MIT) | Per romanzi; Crucible è legato alla sua struttura in 36 battute e fermo da un anno. |
| Calliope-Editor/writing-skills (MIT) | Solo revisione di prosa, mai scrittura; utile per un romanzo, poco per un gioco. |
| hiveforge-sh/hivemind, mm-weber/loremaester (MIT) | Server MCP per Obsidian; loremaester richiede Docker e Postgres. Da riconsiderare se la bibbia del mondo passa a Obsidian. |
| chaoz23/inkcheck, spaceninja/narrative-ink-skills, Unveil-gg/twine-mcp (MIT) | Per Ink e Twine; il progetto usa Dialogue Manager. |
| wlcarden/worldanvil-mcp (MIT) | Richiede un account WorldAnvil, API legata ai piani a pagamento. |
| anotherpanacea-eng/apodictic | Licenza non commerciale (CC BY-NC-SA). |
| jwynia/agent-skills, howells/fiction, Rukongai/Lorewalker, LocalGore/Game-Narrative-Skills, Ru5Kasper/game-narrative-design-skill e altri | Nessuna licenza: non utilizzabili. |
