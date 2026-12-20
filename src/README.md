# src/

Qui vivrà il progetto dell'engine (codice, scene, configurazione).

La struttura interna **dipende dall'engine scelto**, documentato in
[`docs/decisions/0001-engine.md`](../docs/decisions/0001-engine.md)
(raccomandazione attuale: Godot 4; alternative: Unity, Unreal).

Indicativamente:
- **Godot 4**: `project.godot` in questa cartella, poi `scenes/`, `scripts/`, `addons/`, `resources/`.
- **Unity**: `Assets/`, `Packages/`, `ProjectSettings/` (non versionare `Library/`, `Temp/`).
- **Unreal**: `<Progetto>.uproject`, `Source/`, `Content/`, `Config/`.

**Convenzioni**
- Asset sorgente (file di lavoro) restano in `assets/` e `audio/`; qui solo i file importati/esportati usati dal gioco.
- Seguire lo stile di naming dell'engine (es. Godot: `snake_case` per file, `PascalCase` per classi).
- Nessun segreto o chiave API nel codice: usare `.env` (ignorato da git).
- Le build vanno in `builds/`, mai committate.
