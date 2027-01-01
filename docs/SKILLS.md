# Mappa delle skill: quali usare e quando

Regola di Valerio: prima di un compito apri **la riga della tua disciplina**, carica quelle skill ed **eseguile** (passi, modelli, script); leggerle non basta. Nel riepilogo elenca quelle usate e segnala quelle che mancavano. Se una skill contraddice un documento approvato, vince il documento. Le skill danno il metodo, i documenti i contenuti ([PROGETTO.md](PROGETTO.md)).

Le skill stanno in `.claude/skills/`, gli agenti in `.claude/agents/`; fonti e licenze in [third-party/claude-plugins.md](third-party/claude-plugins.md).

## Gioco attuale

| Disciplina | Obbligatorie | Consigliate | Da leggere prima |
|---|---|---|---|
| Animazioni di Wren | `blender-animation`, `blender-character-rigging`, `keyframe-coach` | `godot-animation`, `game-feel`, `state-machine`, `blender-facial-shapekeys`, `blender-clothing`, `blender-hair-grooming` | `design/art/guida-animazioni.md`, `docs/stato/wren.md` |
| Modelli 3D | `blender-core`, `blender-export-pipelines` | vedi [Blender](#blender-e-3d) | `docs/REGOLE.md` §3 |
| Immagini e Higgsfield | `asset-spec`, `create-game-assets` | `game-visuals`, `asset-audit`, `art-bible` (se cambia lo stile), `asset-gen` (solo con spesa concordata) | `design/art/guida-prompt-higgsfield.md`, `docs/REGOLE.md` §2 |
| Ambienti e mappa | `level-design` | `godot-genre-open-world`, `blender-environment-kits`, `procedural-gen` | `design/levels/narrows/`, `docs/stato/narrows.md` |
| Programmazione | `godot-gdscript`, `godot-nodes-scenes`, `godot-resources` | vedi [Godot](#programmazione-godot) | `docs/decisions/` |
| Movimento e combattimento | `design-action-combat` | `godot-combat-system`, `ability-system`, `camera-systems`, `input-systems` | `docs/PROGETTO.md` §5 |
| Meccaniche nuove | `design-system`, `quick-design` | `brainstorm`, `rpg`, `godot-genre-action-rpg`, `godot-inventory-system`, `balance-check`, `design-review` | `docs/PROGETTO.md` §5 |
| Prestazioni | `performance-optimization` | `perf-profile`, `multithreading`, `blender-game-optimization`, `soak-test` | `docs/REGOLE.md` §6, `docs/tecniche/fluidita.md` |
| Audio | `audio-design` | `godot-audio` | `design/audio/guida-prompt-suoni.md` |
| Menu e interfaccia | `game-ui-ux`, `godot-ui-control` | `ux-design`, `ux-review` | `design/ui-ux/` |
| Test e bug | `godot-gdscript-headless-testing`, `smoke-check` | `test-helpers`, `bug-report`, `playtest-report` | `docs/ERRORI.md` |
| Ispirazioni | `analisi-giochi-riferimento`, `verifica-fonti` | | `docs/IDEAS.md` |
| Produzione e coordinamento | | `stay-within-limits` | `docs/COORDINATION.md` |
| Architettura | `architecture-decision` | `code-review` | `docs/decisions/` |
| Prototipi | `prototype-fast` | | |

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

## Tolte il 1/1/2027

Su richiesta di Valerio: 84 skill mai usate o legate alla fase superata. Il loro nome e la descrizione si caricavano in ogni sessione (circa 22.000 caratteri, su 49.000). Per riprenderne una:

```bash
git checkout 2703eacc -- .claude/skills/<nome>
```

Se una skill rimasta o un agente ne nomina una tolta, quel passo si salta.

| Gruppo | Skill |
|---|---|
| Trama, personaggi e creature | `ai-authored-content-coherence`, `ai-behavior-trees-utility-ai`, `ai-navigation`, `character-design-narrative`, `design-fictional-creature`, `design-plot-twist`, `dialogue-manager`, `dialogue-systems`, `game-ai`, `game-bosses`, `game-narrative`, `game-quest-narrative-architect`, `gd-narrative-design`, `godot-quest-system`, `localize`, `narrative-and-quest-design`, `pacing-and-the-player-journey`, `quest-mission-design`, `quest-narrative-coherence`, `story-structure-game`, `team-narrative`, `worldbuilding`, `worldbuilding-and-lore` |
| Altri generi, stili e motori | `blender-stylized-npr`, `card-game`, `engine-guide`, `fps-shooter`, `game-docs`, `game-jam`, `game-loop`, `godot-2d-movement`, `godot-csharp`, `godot-multiplayer`, `godot-tilemap`, `platformer`, `puzzle`, `roguelike`, `router`, `survival-crafting`, `tower-defense`, `visual-novel` |
| Pubblicazione e gestione dopo il lancio | `patch-notes`, `release-checklist`, `security-audit`, `team-live-ops`, `team-release`, `write-changelog` |
| Gestione del framework (sprint, storie, documenti di pre-produzione, squadre) | `adopt`, `architecture-review`, `asset-audit`, `bug-triage`, `content-audit`, `create-architecture`, `create-control-manifest`, `create-epics`, `create-stories`, `cut`, `gate-check`, `milestone-review`, `onboard`, `project-settings`, `prototype`, `retrospective`, `reverse-document`, `review-all-gdds`, `setup-engine`, `skill-improve`, `skill-test`, `soak-test`, `sprint-plan`, `sprint-status`, `start`, `story-readiness`, `team-audio`, `team-combat`, `team-level`, `team-polish`, `team-qa`, `team-ui`, `tech-debt`, `test-evidence-review`, `test-flakiness`, `test-setup`, `vertical-slice` |

Tornano quando serve: le skill di trama e creature quando Valerio riapre quel lavoro, quelle di pubblicazione quando chiede di preparare Steam.

### Seconda pulizia: skill di gestione e agenti

Approvata da Valerio il 1/1/2027. Tolte altre 17 skill di gestione: `dev-story`, `story-done`, `project-stage-detect`, `next-step`, `propagate-design-change`, `consistency-check`, `estimate`, `scope-check`, `map-systems`, `qa-plan`, `regression-suite`, `changelog`, `day-one-patch`, `hotfix`, `launch-checklist`, `help`, `settings`. Per riprenderne una:

```bash
git checkout 153c7eb5 -- .claude/skills/<nome>
```

Restano 16 agenti (Godot, codice, grafica, audio, prove). Gli altri, compresi Unity e Unreal, sono in `.claude/agents-archive/` e non si caricano. Per riprenderne uno:

```bash
git mv .claude/agents-archive/<nome>.md .claude/agents/
```

Il testo di un agente ripreso contiene ancora la vecchia regola del kit «chiedi il permesso prima di ogni file»: va sostituita come negli altri.

## Mancanze note

- Un controllo automatico di coerenza fra documenti (numeri di decisione doppi, rimandi rotti).
- `fedelta-riferimento` va aggiornata ai modelli attuali.

## Manutenzione

Chi aggiunge o toglie una skill aggiorna questa pagina nella stessa PR.

**Versioni copiate da fuori:** `keyframe-coach`, commit `9d21312d4984f78188b7317df74c1890f64df812`, MIT, senza modifiche; sui nostri GLB le righe `INTERPOLATION` e le giunte sotto 1 cm sono falsi allarmi. Chi riprende `gd-narrative-design` la prende dal commit indicato sopra: contiene la correzione locale a `dialogue_audit.py`.
