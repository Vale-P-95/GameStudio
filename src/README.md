# src/

Codice e scene del gioco, in **Godot 4.7.2** con GDScript ([ADR 0001](../docs/decisions/0001-engine.md)).

`project.godot` sta alla **radice del repo** (`res://`), non qui; gli addon sono in `addons/`. Struttura consigliata:
- `src/scenes/`: scene (`.tscn`) per livelli, creature, UI
- `src/scripts/`: script GDScript non legati a una sola scena
- `src/resources/`: Resource (`.tres`) per dati di creature, oggetti, abilità, missioni

**Convenzioni**
- Asset sorgente (file di lavoro) restano in `assets/` e `audio/`; qui solo i file importati/esportati usati dal gioco.
- Seguire lo stile di naming dell'engine (es. Godot: `snake_case` per file, `PascalCase` per classi).
- Nessun segreto o chiave API nel codice: usare `.env` (ignorato da git).
- Le build vanno in `builds/`, mai committate.
