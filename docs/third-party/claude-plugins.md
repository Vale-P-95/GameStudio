# Plugin e skill di terze parti per Claude Code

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
- Non copiata `limboai`: LimboAI non è ancora installato. **Attenzione**: LimboAI v1.8.1 non funziona con Godot 4.8
  (issue limbonaut/limboai#477, l'editor diventa inutilizzabile); il supporto 4.8 è su `master` ma non ancora in una release.
