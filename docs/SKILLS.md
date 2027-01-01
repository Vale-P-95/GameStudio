# Mappa delle skill: quali usare e quando

Regola di Valerio: prima di un compito apri **la riga della tua disciplina**, carica quelle skill ed **eseguile** (passi, modelli, script); leggerle non basta. Nel riepilogo elenca quelle usate e segnala quelle che mancavano. Se una skill contraddice un documento approvato, vince il documento. Le skill danno il metodo, i documenti i contenuti ([PROGETTO.md](PROGETTO.md)).

Le skill stanno in `.claude/skills/`, gli agenti in `.claude/agents/`; fonti e licenze in [third-party/claude-plugins.md](third-party/claude-plugins.md). Se non sai quale serve: `router` o `next-step`.

## Gioco attuale

| Disciplina | Obbligatorie | Consigliate | Da leggere prima |
|---|---|---|---|
| Animazioni di Wren | `blender-animation`, `blender-character-rigging`, `keyframe-coach` | `godot-animation`, `game-feel`, `state-machine`, `blender-facial-shapekeys`, `blender-clothing`, `blender-hair-grooming` | `design/art/guida-animazioni.md`, `docs/stato/wren.md` |
| Modelli 3D | `blender-core`, `blender-export-pipelines` | vedi [Blender](#blender-e-3d) | `docs/REGOLE.md` §3 |
| Immagini e Higgsfield | `asset-spec`, `create-game-assets` | `game-visuals`, `asset-audit`, `art-bible` (se cambia lo stile), `asset-gen` (solo con spesa concordata) | `design/art/guida-prompt-higgsfield.md`, `docs/REGOLE.md` §2 |
| Ambienti e mappa | `level-design` | `godot-genre-open-world`, `blender-environment-kits`, `procedural-gen`, `team-level` | `design/levels/narrows/`, `docs/stato/narrows.md` |
| Programmazione | `godot-gdscript`, `godot-nodes-scenes`, `godot-resources` | vedi [Godot](#programmazione-godot) | `docs/decisions/` |
| Movimento e combattimento | `design-action-combat` | `godot-combat-system`, `ability-system`, `camera-systems`, `input-systems`, `team-combat` | `docs/PROGETTO.md` §5 |
| Meccaniche nuove | `design-system`, `quick-design` | `map-systems`, `brainstorm`, `rpg`, `godot-genre-action-rpg`, `godot-inventory-system`, `balance-check`, `design-review` | `docs/PROGETTO.md` §5 |
| Prestazioni | `performance-optimization` | `perf-profile`, `multithreading`, `blender-game-optimization`, `soak-test` | `docs/REGOLE.md` §6, `docs/tecniche/fluidita.md` |
| Audio | `audio-design` | `godot-audio`, `team-audio` | `design/audio/guida-prompt-suoni.md` |
| Menu e interfaccia | `game-ui-ux`, `godot-ui-control` | `ux-design`, `ux-review`, `team-ui` | `design/ui-ux/` |
| Test e bug | `godot-gdscript-headless-testing`, `smoke-check` | `qa-plan`, `regression-suite`, `test-helpers`, `bug-report`, `playtest-report`, `team-qa` | `docs/ERRORI.md` |
| Ispirazioni | `analisi-giochi-riferimento`, `verifica-fonti` | | `docs/IDEAS.md` |
| Produzione e coordinamento | `next-step` | `stay-within-limits`, `scope-check`, `estimate`, `project-stage-detect`, `consistency-check`, `propagate-design-change` | `docs/COORDINATION.md` |
| Architettura | `architecture-decision` | `architecture-review`, `tech-debt`, `code-review` | `docs/decisions/` |
| Prototipi | `prototype-fast` | `vertical-slice` | |

## In pausa: trama, personaggi e creature

Da riprendere quando Valerio lo chiede, con personaggi e creature nuovi e realistici: `story-structure-game`, `quest-narrative-coherence`, `game-narrative`, `gd-narrative-design`, `character-design-narrative`, `design-plot-twist`, `worldbuilding`, `worldbuilding-and-lore`, `quest-mission-design`, `narrative-and-quest-design`, `game-quest-narrative-architect`, `godot-quest-system`, `dialogue-manager`, `dialogue-systems`, `localize`, `design-fictional-creature`, `game-ai`, `ai-behavior-trees-utility-ai`, `ai-navigation`, `game-bosses`, `team-narrative`.

## Programmazione Godot

4.7.2, GDScript, 3D, un giocatore.

| Quando | Skill |
|---|---|
| Script e scene | `godot-gdscript`, `godot-nodes-scenes`, `godot-signals-groups`, `godot-resources` |
| Scena 3D, luci, materiali | `godot-3d-essentials` |
| Shader | `godot-shaders`, `shader-programming` |
| Fisica e collisioni | `godot-physics`, `physics-tuning` |
| Animazioni | `godot-animation` |
| Telecamera e comandi | `phantom-camera`, `camera-systems`, `input-systems` |
| Caricamento del mondo | `godot-scene-management`, `multithreading` |
| Salvataggi | `save-systems` |
| Build | `godot-export` |

## Blender e 3D

| Quando | Skill |
|---|---|
| Sempre, con Blender via MCP | `blender-core`, `blender-scene-setup` |
| Personaggi da un concept | `fedelta-riferimento` (cita ancora modelli superati: per i modelli vale `docs/REGOLE.md` §3.5), `blender-image-to-3d`, `blender-sculpting` |
| Topologia, UV, cottura | `blender-retopology-uv`, `blender-texture-baking` |
| Materiali | `blender-pbr-materials` |
| Ambienti e oggetti | `blender-hardsurface-modeling`, `blender-geometry-nodes`, `blender-environment-kits` |
| Tessuti e simulazioni | `blender-simulation`, `blender-clothing` |
| Controllo ed export | `blender-asset-qa`, `blender-game-optimization`, `blender-export-pipelines` |
| Render di confronto | `blender-lighting-lookdev`, `blender-camera-framing`, `blender-rendering`, `blender-compositing`, `blender-weather-fx` |
| Lavori in serie e add-on | `blender-pipeline-automation`, `blender-addon-development` |

Quando una skill non copre uno strumento o un'API dà errore, consulta il [manuale](https://docs.blender.org/manual/en/latest/) e l'[API Python](https://docs.blender.org/api/current/).

## Plugin e connettori

| Strumento | Quando |
|---|---|
| context7 | prima di usare un'API di Godot, di un addon o di una libreria |
| Serena | simboli e riferimenti nel codice senza leggere file interi (serve l'editor Godot aperto) |
| Blender MCP | ogni lavoro in Blender |
| Higgsfield | immagini e video, con `docs/REGOLE.md` §2 |
| ElevenLabs | suoni e musica, a lotti che Valerio ascolta |
| playwright, `webapp-testing` | pagine web e schermate |

## Non usate

In `.claude/settings.json` (`skillOverrides`):

- **Spente**, perché di altri generi o tecniche: `card-game`, `fps-shooter`, `platformer`, `puzzle`, `roguelike`, `tower-defense`, `visual-novel`, `game-jam`, `survival-crafting`, `godot-csharp`, `godot-multiplayer`, `godot-2d-movement`, `godot-tilemap`.
- **Solo il nome**, perché rimandate: pubblicazione e lancio (`release-checklist`, `launch-checklist`, `team-release`, `day-one-patch`, `hotfix`, `patch-notes`, `write-changelog`), live ops (`team-live-ops`), nomi vecchi (`help`, `settings`, `changelog`).

Gli agenti Unity e Unreal sono archiviati in `.claude/agents-archive/`. Le altre skill del framework (avvio, documenti, sprint, storie, controllo delle skill) restano installate e si usano solo se un compito le richiama.

## Mancanze note

- Un controllo automatico di coerenza fra documenti (numeri di decisione doppi, rimandi rotti).
- `fedelta-riferimento` va aggiornata ai modelli attuali.

## Manutenzione

Chi aggiunge o toglie una skill aggiorna questa pagina nella stessa PR.

**Versioni copiate da fuori:** `keyframe-coach`, commit `9d21312d4984f78188b7317df74c1890f64df812`, MIT, senza modifiche; sui nostri GLB le righe `INTERPOLATION` e le giunte sotto 1 cm sono falsi allarmi. `gd-narrative-design`: `dialogue_audit.py` corretto in locale per riconoscere `$>` e `$>>`; va riapplicato se la skill si aggiorna.
