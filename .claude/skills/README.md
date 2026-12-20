# Skill di Claude Code per il GameStudio

Queste skill vengono caricate automaticamente da Claude Code quando lavori in questo repository.
Provengono da [awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills)
(commit 4a1a306, licenza Apache-2.0: vedi `LICENSE-awesome-gamedev-agent-skills` e `NOTICE-awesome-gamedev-agent-skills`).

- `router`: sceglie le skill giuste per ogni richiesta
- Godot (16): `godot-*`
- Discipline (16): asset, visual, game feel, level design, UI/UX, camera, IA, procedurale, dialoghi, salvataggi, audio, shader, fisica, input, prestazioni
- Generi (9): platformer, roguelike, rpg, puzzle, survival-crafting, tower-defense, card-game, fps-shooter, visual-novel
- Workflow (4): game-loop, prototype-fast, game-jam, game-docs

Non incluse per ora: Unity, Unreal, altri engine, steam-publish, itch-publish.
Si aggiungono copiando la cartella della skill dal repository originale.

## Claude Code Game Studios

Le altre skill (es. `/start`, `/brainstorm`, `/prototype`, `/sprint-plan`, `/team-*`) insieme ai 49 agenti in `.claude/agents/`
vengono da [Claude-Code-Game-Studios](https://github.com/Donchitos/Claude-Code-Game-Studios) (commit abc0de7, v1.3.0, licenza MIT).

## Skill di terze parti aggiunte

Copiate senza modifiche; dettagli, costi e avvertenze in `docs/third-party/claude-plugins.md`.

- `engine-guide` e `asset-gen` da [godogen](https://github.com/htdt/godogen) (commit 07eaa1d, licenza MIT: vedi `LICENSE-godogen` e `NOTICE-godogen`).
  `engine-guide`: scelta dell'engine (Godot C#/GDScript, Bevy, Babylon.js, three.js, HTML), setup, cattura headless di screenshot e video, trappole silenziose.
  `asset-gen`: generazione di immagini, sprite, 3D e audio. **Usa API a pagamento** (OpenAI, xAI, Gemini, Tripo) se trova le chiavi; la generazione locale gratuita richiede una GPU NVIDIA.
- `webapp-testing` da [anthropics/skills](https://github.com/anthropics/skills) (commit c82f95b, licenza Apache-2.0: `webapp-testing/LICENSE.txt`):
  test di pagine web locali con script Python Playwright (utile per i prototipi web di `/prototype`).
- `dialogue-manager` e `phantom-camera` da [GodotPrompter](https://github.com/jame581/GodotPrompter) (commit 27fb5b2, licenza MIT:
  vedi `LICENSE-GodotPrompter` e `NOTICE-GodotPrompter`). Uso degli addon Dialogue Manager e Phantom Camera presenti in `addons/`.
  Modifiche minime: i rimandi ad altre skill puntano a quelle di questo repository, più una nota sulla versione di Dialogue Manager.

## Skill per il fantasy RPG open world (aggiunte il 20/12/2026)

Dettagli, licenze e motivi delle esclusioni in `docs/third-party/claude-plugins.md` (sezione "Skill per il fantasy RPG open world").

- Open world: `godot-genre-open-world` (streaming a chunk, floating origin, HLOD, stato persistente, punti di interesse),
  `godot-scene-management` (caricamento asincrono di scene e risorse), `multithreading` (WorkerThreadPool, caricamento in thread).
- Combattimento action e boss: `godot-combat-system` (hitbox/hurtbox, danni, i-frame, combo), `design-action-combat`
  (finestre di schivata e parata, postura, lock-on, test deterministici), `game-bosses` (boss a fasi, creature a più parti,
  attacchi leggibili), `state-machine` (stati del giocatore, delle creature e delle fasi del boss).
- Sistemi RPG: `godot-genre-action-rpg` (statistiche, loot, equipaggiamento), `godot-quest-system` (missioni),
  `godot-inventory-system` (inventario, equipaggiamento, crafting), `ability-system` (abilità, buff e debuff, stati alterati).
- Creature: `ai-navigation` (NavigationAgent3D, pattuglie, inseguimento).

Fonti: [gd-agentic-skills](https://github.com/thedivergentai/gd-agentic-skills) (commit db004d7, LGPL-3.0:
`LICENSE-gd-agentic-skills`, `NOTICE-gd-agentic-skills`), [GodotPrompter](https://github.com/jame581/GodotPrompter)
(commit 27fb5b2, MIT) e [MengTo/Skills](https://github.com/MengTo/Skills) (commit b94a46d, MIT: `LICENSE-MengTo-Skills`,
`NOTICE-MengTo-Skills`). Ogni skill Godot termina con una tabella che rimanda alle skill di questo repository.

## Skill per Blender (aggiunte il 20/12/2026)

Lavorano con il Blender MCP ufficiale già configurato in `.mcp.json` (scena aperta) oppure in background
su un `.blend` salvato con `python .claude/skills/blender-core/scripts/run_in_blender.py`. Gratuite, locali,
nessuna API a pagamento. Dettagli ed esclusioni in `docs/third-party/claude-plugins.md` (sezione "Skill per Blender").

- Punto di partenza: `blender-core` (instrada verso le altre e spiega il runner), `blender-asset-qa` (topologia, UV, pesi, anteprime).
- Creature da concept art: `blender-image-to-3d` (da immagini di riferimento a GLB riggato, a fasi verificate con render).
- Modellazione e scultura: `blender-sculpting`, `blender-hardsurface-modeling`, `blender-geometry-nodes`, `blender-environment-kits`.
- Low-poly, UV e texture: `blender-retopology-uv`, `blender-pbr-materials`, `blender-texture-baking`, `blender-stylized-npr`, `blender-game-optimization` (LOD e budget).
- Rigging e animazione: `blender-character-rigging`, `blender-animation`, `blender-facial-shapekeys`, `blender-hair-grooming`, `blender-clothing`.
- Export verso Godot: `blender-export-pipelines` (preset `godot`, reimport e confronto del GLB), `blender-pipeline-automation` (conversioni in blocco).
- Scripting bpy: `blender-addon-development`, più gli esempi in `blender-core/references/`.
- Render e materiale promozionale: `blender-scene-setup`, `blender-lighting-lookdev`, `blender-rendering`, `blender-camera-framing`, `blender-compositing`, `blender-weather-fx`, `blender-simulation`.

Fonti: [EL4CTEO/blender-skills](https://github.com/EL4CTEO/blender-skills) (commit 164b01d, MIT:
`LICENSE-EL4CTEO-blender-skills`, `NOTICE-EL4CTEO-blender-skills`) e
[majidmanzarpour/blender-game-skills](https://github.com/majidmanzarpour/blender-game-skills) (commit f5a1a73, MIT:
`LICENSE-blender-game-skills`, `NOTICE-blender-game-skills`). Copiate senza modifiche.
