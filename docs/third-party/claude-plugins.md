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
