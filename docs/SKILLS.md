# Mappa delle skill: quali usare e quando

> **Dal 1/1/2027** sono state tolte 84 skill non usate, che si caricavano in ogni sessione (PR #1006). Se la pagina qui sotto ne nomina una, quel passo si salta. Per riprenderne una: `git checkout 2703eacc -- .claude/skills/<nome>`. Tolte: `adopt`, `ai-authored-content-coherence`, `ai-behavior-trees-utility-ai`, `ai-navigation`, `architecture-review`, `asset-audit`, `blender-stylized-npr`, `bug-triage`, `card-game`, `character-design-narrative`, `content-audit`, `create-architecture`, `create-control-manifest`, `create-epics`, `create-stories`, `cut`, `design-fictional-creature`, `design-plot-twist`, `dialogue-manager`, `dialogue-systems`, `engine-guide`, `fps-shooter`, `game-ai`, `game-bosses`, `game-docs`, `game-jam`, `game-loop`, `game-narrative`, `game-quest-narrative-architect`, `gate-check`, `gd-narrative-design`, `godot-2d-movement`, `godot-csharp`, `godot-multiplayer`, `godot-quest-system`, `godot-tilemap`, `localize`, `milestone-review`, `narrative-and-quest-design`, `onboard`, `pacing-and-the-player-journey`, `patch-notes`, `platformer`, `project-settings`, `prototype`, `puzzle`, `quest-mission-design`, `quest-narrative-coherence`, `release-checklist`, `retrospective`, `reverse-document`, `review-all-gdds`, `roguelike`, `router`, `security-audit`, `setup-engine`, `skill-improve`, `skill-test`, `soak-test`, `sprint-plan`, `sprint-status`, `start`, `story-readiness`, `story-structure-game`, `survival-crafting`, `team-audio`, `team-combat`, `team-level`, `team-live-ops`, `team-narrative`, `team-polish`, `team-qa`, `team-release`, `team-ui`, `tech-debt`, `test-evidence-review`, `test-flakiness`, `test-setup`, `tower-defense`, `vertical-slice`, `visual-novel`, `worldbuilding`, `worldbuilding-and-lore`, `write-changelog`.

## Seconda pulizia: skill di gestione e agenti

Approvata da Valerio il 1/1/2027. Tolte altre 17 skill di gestione: `dev-story`, `story-done`, `project-stage-detect`, `next-step`, `propagate-design-change`, `consistency-check`, `estimate`, `scope-check`, `map-systems`, `qa-plan`, `regression-suite`, `changelog`, `day-one-patch`, `hotfix`, `launch-checklist`, `help`, `settings`. Per riprenderne una:

```bash
git checkout 153c7eb5 -- .claude/skills/<nome>
```

Restano 16 agenti (Godot, codice, grafica, audio, prove). Gli altri, compresi Unity e Unreal, sono in `.claude/agents-archive/` e non si caricano. Per riprenderne uno:

```bash
git mv .claude/agents-archive/<nome>.md .claude/agents/
```

Il testo di un agente ripreso contiene ancora la vecchia regola del kit «chiedi il permesso prima di ogni file»: va sostituita come negli altri.


Regola di Valerio, vale per **ogni sessione**: prima di lavorare, controlla questa mappa e usa davvero le skill della tua disciplina. Le altre regole condivise (proprietà dei file, gerarchia del canone, checklist) sono in [COORDINATION.md](COORDINATION.md); le decisioni già prese in [DECISIONS.md](DECISIONS.md). Le skill installate sono circa 180 (in `.claude/skills/`), più gli agenti di Claude Code Game Studios (`.claude/agents/`) e alcuni plugin e server MCP. Fonti e licenze: [third-party/claude-plugins.md](third-party/claude-plugins.md).

## Come si usa

1. Trova la tua disciplina nella tabella qui sotto.
2. Carica le skill **obbligatorie** (strumento Skill o `/nome-skill`) e segui davvero il procedimento: passi, template, checklist e script che contengono. Leggere solo il nome non conta.
3. Aggiungi le skill **consigliate** quando il compito tocca il loro tema.
4. Se non sai quale skill serve, usa `router` (sceglie la skill di game dev giusta) o `next-step` (dice il prossimo passo del progetto).
5. Prima di una tecnica grafica, di fisica o di animazione cerca nell'[indice delle tecniche](TECNICHE.md) che cosa c'è già o è stato scartato; a lavoro finito aggiorna la sua scheda.
6. Nel riepilogo finale elenca le skill usate. Se per il compito mancava una skill utile, segnalalo.

La fonte di verità del gioco sono i documenti in `design/` e `docs/`: le skill danno il **metodo**, i documenti danno i **contenuti**. Se una skill suggerisce qualcosa che contraddice un documento approvato, vince il documento e il conflitto va segnalato.

## Panoramica per disciplina

| Disciplina | Obbligatorie | Consigliate | Documenti da leggere prima |
|---|---|---|---|
| Trama e narrativa | `story-structure-game`, `quest-narrative-coherence` | `game-narrative`, `gd-narrative-design`, `design-plot-twist`, `character-design-narrative`, `pacing-and-the-player-journey`, `team-narrative` | `design/narrative/` (story-bible, trama, scaletta, personaggi), `docs/world-lore.md` |
| Mondo e lore | `worldbuilding-and-lore`, `verifica-fonti` (miti, libri, date) | `worldbuilding`, `ai-authored-content-coherence`, `consistency-check` | `docs/world-lore.md`, `design/narrative/bibbia-narrativa.md`, `design/registry/entities.yaml` |
| Missioni e quest | `quest-mission-design`, `quest-narrative-coherence` | `narrative-and-quest-design`, `game-quest-narrative-architect`, `godot-quest-system` (codice) | `design/narrative/missioni.md`, `docs/quest-registry.md` |
| Dialoghi | `dialogue-manager` (addon installato) | `dialogue-systems`, `gd-narrative-design`, `localize` | `design/narrative/dialogue/`, `design/narrative/personaggi.md` |
| Creature e bestiario | `design-fictional-creature` | `game-ai`, `game-bosses`, `worldbuilding-and-lore`, `asset-spec` | `design/bestiary/bestiario.md`, `design/narrative/regioni-e-creature.md` |
| Meccaniche e sistemi | `design-system` (GDD per sistema) | `map-systems`, `quick-design`, `rpg`, `godot-genre-action-rpg`, `survival-crafting`, `balance-check`, `design-review`, `game-docs` | `design/mechanics/meccaniche-di-gioco.md` |
| Combattimento e boss | `design-action-combat`, `game-bosses` | `team-combat`, `godot-combat-system`, `ability-system`, `game-feel`, `state-machine` | `design/mechanics/`, scheda della creatura nel bestiario |
| Level design e open world | `level-design`, `godot-genre-open-world` | `team-level`, `pacing-and-the-player-journey`, `procedural-gen`, `blender-environment-kits` | `design/levels/`, `design/narrative/regioni-e-creature.md` |
| Arte, stile e Higgsfield | `art-bible` (se lo stile cambia), `asset-spec`, `create-game-assets` | `game-visuals`, `asset-audit`, `asset-gen` (solo con budget esplicito) | `design/art/art-direction.md`, `design/art/esplorazione-stile.md`, `design/art/guida-prompt-higgsfield.md`, regola Higgsfield in `CLAUDE.md` |
| Blender e 3D | `blender-core`, `blender-export-pipelines` (verso Godot, glTF) | vedi sezione Blender sotto | `docs/tools/blender-mcp.md`, `design/art/art-direction.md` |
| Programmazione Godot | `godot-gdscript`, `godot-nodes-scenes`, `godot-resources` | vedi sezione Godot sotto | `docs/decisions/`, `docs/architecture/` |
| IA delle creature | `game-ai`, `ai-behavior-trees-utility-ai` | `ai-navigation`, `state-machine` (LimboAI è installato) | scheda della creatura |
| Test e QA | `godot-gdscript-headless-testing`, `smoke-check` | `qa-plan`, `test-helpers`, `regression-suite`, `playtest-report`, `bug-report`, `team-qa`, `webapp-testing` (prototipi web) | `docs/third-party/dev-tools.md` |
| Audio | `audio-design` | `godot-audio`, `team-audio` | `design/art/art-direction.md` (tono) |
| UI e UX | `game-ui-ux`, `godot-ui-control` | `ux-design`, `ux-review`, `team-ui`, `input-systems` | `design/ui-ux/` |
| Coordinamento tra sessioni | `next-step`, `consistency-check`, `stay-within-limits` (ondate di massimo 3 sessioni, stop al 95% del limite) | `propagate-design-change`, `project-stage-detect`, `scope-check` | `docs/COORDINATION.md`, `docs/DECISIONS.md` |
| Ispirazioni da altri giochi | `analisi-giochi-riferimento` (procedura, scheda, anti-copia), `verifica-fonti`, `pacing-and-the-player-journey`, `game-bosses`, `godot-genre-open-world` (metodo) | `worldbuilding-and-lore`, `design-action-combat` | `docs/IDEAS.md` (registro delle idee: consultalo prima di lavorare sulla tua area) |
| Produzione e piano | `next-step` | `stay-within-limits` (consumi e limite di 5 ore, vedi [PIANO-CONSUMI.md](PIANO-CONSUMI.md)), `project-stage-detect`, `scope-check`, `cut`, `sprint-plan`, `sprint-status`, `estimate`, `milestone-review`, `gate-check`, `create-epics`, `create-stories`, `story-readiness`, `dev-story`, `story-done` | `docs/ROADMAP.md` |
| Architettura e decisioni | `architecture-decision` (per ogni scelta tecnica) | `create-architecture`, `architecture-review`, `create-control-manifest`, `propagate-design-change`, `tech-debt` | `docs/decisions/`, `docs/architecture/` |
| Prototipi | `prototype-fast` | `prototype`, `vertical-slice`, `game-loop` | `design/narrative/vertical-slice.md` |
| Prestazioni | `performance-optimization` | `perf-profile`, `multithreading`, `blender-game-optimization`, `soak-test` | — |

## Dettaglio per le discipline più ampie

### Programmazione Godot (4.7.2, GDScript)

| Quando | Skill |
|---|---|
| Qualunque script `.gd` | `godot-gdscript` |
| Scene, istanze, autoload, percorsi `res://` | `godot-nodes-scenes` |
| Dati di creature, oggetti, abilità come `.tres` | `godot-resources` |
| Comunicazione tra nodi | `godot-signals-groups` |
| Scena 3D, luci, ambiente, materiali | `godot-3d-essentials` |
| Fisica, collisioni, raycast | `godot-physics`, `physics-tuning` |
| Animazioni, AnimationTree, tween | `godot-animation` |
| Caricamento a pezzi del mondo, cambio scena | `godot-scene-management`, `godot-genre-open-world`, `multithreading` |
| Inventario, crafting dalle parti delle creature | `godot-inventory-system` |
| Missioni | `godot-quest-system` |
| Abilità, buff, stati alterati | `ability-system` |
| Telecamera | `phantom-camera` (addon installato), `camera-systems` |
| Input e controller | `input-systems` |
| Salvataggi | `save-systems` |
| Shader | `godot-shaders`, `shader-programming` |
| Export delle build | `godot-export` |
| Revisione del codice | `code-review` |

Non usare `godot-csharp`, `godot-multiplayer`, `godot-2d-movement` e `godot-tilemap`: il progetto è in GDScript, single player e 3D.

### Blender e 3D (Blender 5.3.1 con MCP)

| Quando | Skill |
|---|---|
| Sempre, per usare Blender via MCP | `blender-core`, `blender-scene-setup` |
| Creatura da un concept di Higgsfield | `fedelta-riferimento` (tavola multivista, proiezione, colori), `blender-image-to-3d`, poi `blender-sculpting` |
| Topologia e UV per il gioco | `blender-retopology-uv`, `blender-texture-baking` |
| Materiali | `blender-pbr-materials`, `blender-stylized-npr` (stile stilizzato) |
| Scheletro e animazioni | `blender-character-rigging`, `blender-animation`, `blender-facial-shapekeys` |
| Controllo di una clip (piedi che scivolano, giunte, rotazioni) e animazioni di creature a più zampe | `keyframe-coach` (alle sue due domande iniziali la risposta è: export Godot; stile dal documento d'arte, non chiedere a Valerio) |
| Pelliccia, piume, vestiti | `blender-hair-grooming`, `blender-clothing` |
| Ambienti e oggetti di scena | `blender-environment-kits`, `blender-hardsurface-modeling`, `blender-geometry-nodes` |
| Controllo qualità prima dell'export | `blender-asset-qa`, `blender-game-optimization` |
| Export verso Godot | `blender-export-pipelines` (glTF/GLB) |
| Render per presentazioni e concept | `blender-lighting-lookdev`, `blender-camera-framing`, `blender-rendering`, `blender-compositing`, `blender-weather-fx` |
| Lavori in serie | `blender-pipeline-automation` |

Manuali ufficiali: [manuale di Blender](https://docs.blender.org/manual/en/latest/) e [API Python (`bpy`)](https://docs.blender.org/api/current/). Consultali quando una skill non copre uno strumento o quando un'API dà errore.

### Arte e Higgsfield

1. Leggi `design/art/art-direction.md` e la scheda nel bestiario.
2. Usa `asset-spec` per la specifica dell'asset e `create-game-assets` per il procedimento, il controllo qualità e il registro delle licenze.
3. Scrivi il prompt seguendo la regola Higgsfield in `CLAUDE.md` e la guida con i modelli per creature, ambienti, prop e armi in `design/art/guida-prompt-higgsfield.md` (modello: GPT Image 2.6 per le tavole del porto e di Wren, Muse 0,25 per le prove economiche, D-085).
4. Registra il risultato in `assets/ai-generated/AI_ASSET_LOG.md`.
5. Per una base 3D (creatura, personaggio, prop) segui la skill `fedelta-riferimento`: tavola multivista prima del 3D, concept proiettato sulla texture, confronto dei colori.

## Agenti di Claude Code Game Studios

Per un lavoro grande che tocca più ruoli, usa la skill `team-*` della disciplina: coordina gli agenti giusti. Sono `team-narrative`, `team-combat`, `team-level`, `team-ui`, `team-audio`, `team-qa` e `team-polish`. Per un solo ruolo puoi chiamare direttamente l'agente, per esempio `narrative-director`, `world-builder`, `writer`, `game-designer`, `systems-designer`, `level-designer`, `art-director`, `gameplay-programmer`, `ai-programmer`, `godot-specialist`, `godot-gdscript-specialist`, `technical-artist` o `qa-tester`.

## Plugin, MCP e connettori

| Strumento | Quando |
|---|---|
| context7 | Prima di usare un'API di Godot, di un addon o di una libreria, per avere la documentazione aggiornata |
| Serena (MCP) | Per cercare simboli e riferimenti nel codice GDScript senza leggere file interi (serve l'editor Godot aperto) |
| Blender MCP | Per ogni lavoro in Blender, insieme alle skill `blender-*` |
| Higgsfield (connettore) | Immagini e video AI, sempre con la regola dei prompt in `CLAUDE.md` |
| security-guidance | Sempre attivo: avvisi su codice rischioso e segreti nei commit |
| playwright | Per provare prototipi web e fare screenshot |

## Da non usare per ora

- **Pubblicazione e lancio** (rimandati): `release-checklist`, `launch-checklist`, `team-release`, `day-one-patch`, `hotfix`, `patch-notes`, `write-changelog`.
- **Live ops**: `team-live-ops`.
- **Generi diversi dal nostro**: `card-game`, `fps-shooter`, `platformer`, `puzzle`, `roguelike`, `tower-defense`, `visual-novel`, `game-jam`.
- **Nomi vecchi** che rimandano ad altre skill: `help` (ora `next-step`), `settings` (ora `project-settings`), `changelog` (ora `write-changelog`).

## Altre skill installate non ancora in tabella

Sono nel framework CCGS o nei pacchetti Blender e non erano in nessuna riga della mappa. Usale quando il compito le richiama.

| Skill | Quando |
|---|---|
| `start`, `onboard`, `adopt` | Prima sessione, nuovo contributore, controllo di un lavoro già avviato |
| `brainstorm` | Cercare o cambiare un'idea di gioco |
| `setup-engine` | Cambiare o aggiornare la versione di Godot (D-001: restare sulla 4.7.x) |
| `review-all-gdds`, `content-audit` | Controllo incrociato tra GDD, o tra contenuti pianificati e fatti |
| `bug-triage`, `test-setup`, `test-evidence-review`, `test-flakiness` | Gestione di bug e test |
| `security-audit` | Prima di una build pubblica (salvataggi, input) |
| `retrospective` | Fine di uno sprint o di una tornata di lavoro |
| `reverse-document` | Scrivere un documento a partire dal codice |
| `skill-test`, `skill-improve` | Controllare o migliorare una skill |
| `engine-guide` | Confronti tra motori (il motore è deciso: Godot) |
| `blender-addon-development`, `blender-simulation` | Add-on per Blender, tessuti e simulazioni (non servono allo slice) |

## Skill mancanti segnalate

- **Coordinamento tra sessioni.** Nessuna skill dice come tenere coerenti i documenti di più sessioni. Per ora la funzione la svolge [COORDINATION.md](COORDINATION.md); se serve ripeterla spesso conviene trasformarla in una skill.
- **Controllo notturno di coerenza** (ID duplicati, file troncati, vecchi termini). Oggi è un elenco di comandi nel registro [ATTIVITA-NOTTE.md](ATTIVITA-NOTTE.md); uno script in `.claude/scripts/` lo renderebbe ripetibile.
- **`art-bible`** (sessione art direction, 21/12/2026): non è stata eseguita perché richiede un brief di gioco che non esiste; manca un modello di brief che parta da `docs/pitch.md`.
- **Traduzione dei testi di gioco** (italiano a inglese, con le voci dei personaggi): lo chiede il piano di localizzazione; la skill `localize` copre le stringhe, non la resa dei dialoghi.

- **Misura dell'uso nelle sessioni cloud** (21/12/2026): `stay-within-limits` suggerisce `ccusage`, che legge i log locali e non funziona in cloud. Oggi il coordinatore legge lo stato del limite e il costo cumulato dai metadati delle sessioni; uno script che li riassuma per ondata renderebbe il controllo ripetibile.

## Skill copiate da fuori: versioni fissate

- `keyframe-coach`: [Guilherme-M-Mateus/keyframe-coach](https://github.com/Guilherme-M-Mateus/keyframe-coach), commit `9d21312d4984f78188b7317df74c1890f64df812` (21/10/2026), MIT (`.claude/skills/LICENSE-keyframe-coach`), copiata senza modifiche il 25/12/2026. Codice letto: `scripts/audit.py` legge soltanto, non usa la rete. Sui nostri GLB le righe `INTERPOLATION` e le giunte sotto 1 cm sono falsi allarmi: vedi la [prova del 25/12](ricerche/skill-video-e-addon/README.md).
- Addon di Blender provati (Flow, Ucupaint, HairMesh): non sono skill; versioni fissate, uso e parere in [tools/blender-addons/README.md](../tools/blender-addons/README.md). Flow ha lo script `flow_sway.py` per code e stendardi.

## Manutenzione

Quando si aggiunge o si rimuove una skill, aggiorna questa mappa nella stessa pull request.

## Modifiche locali alle skill scaricate

Nota del 20 dicembre 2026: lo script `dialogue_audit.py` della skill `gd-narrative-design` è stato corretto di una riga per riconoscere anche `$>` e `$>>`, la notazione di Dialogue Manager 4 chiesta dalla skill `dialogue-manager`. Prima contava come "senza effetto" le scelte scritte con la notazione nuova. È una modifica locale rispetto alla skill scaricata: va riapplicata se la skill viene aggiornata.
