# Alberi e cespugli

Costruiti da script, senza crediti. Ogni modello ha tre livelli di dettaglio (`_LOD0`, `_LOD1`, `_LOD2`) e un `.json` con triangoli e misure.

| Modello | Seme | Uso |
| --- | --- | --- |
| `tree_oak_a`, `tree_oak_b` | 1, 7 | querce larghe della pianura |
| `tree_oak_tall_a`, `tree_oak_tall_b` | 4, 9 | querce alte, per i boschetti |
| `tree_oak_bent_a` | 3 | albero piegato dal vento (concept della fattoria) |
| `tree_oak_small_a` | 2 | alberello da cortile |
| `tree_oak_great_a` | 11 | quercia monumentale (piazza, aie) |
| `tree_dry_a` | 4 | cespuglio secco e rami nudi, per il primo piano |
| `tree_bush_a`, `tree_bush_b` | 5, 12 | cespugli, siepi, brughiera |
| `tree_cedar_giant_a`, `_b` | 1, 2 | cedri giganti di Cedar Deep e della cresta (tronco di 3,4 m di raggio) |
| `tree_cedar_great` | 5 | il Grande Cedro |
| `tree_cedar_column_a`, `_b` | 3, 5 | i pilastri del bosco: tronco nudo e chioma da metà in su |
| `tree_cedar_a`, `_b`, `tree_cedar_wide_a`, `_b`, `tree_cedar_young_a` | 3, 8, 4, 9, 3 | cedri minori e giovani |
| `tree_cedar_stump_a`, `tree_cedar_stump_great` | 1, 2 | ceppi tagliati, con gli anelli |
| `tree_cedar_log_a`, `_b` | 1, 4 | tronchi caduti con funghi a mensola |
| `tree_cedar_root_a`, `_b` | 1, 6 | radici che attraversano il suolo |
| `tree_cedar_root_arch_a`, `_b` | 3, 11 | radici ad arco senza tronco, le due estremità sotto terra |
| `tree_cedar_axe` | 1 | ascia piantata, per la fila di Humbaba |
| `tree_cedar_bough` | 1 | ramo secco spezzato su cui sta il Sasabonsam (`make_bough.py`) |
| `tree_alder_high_a`, `_b` | 3, 9 | ontani alti di Stillmere: tronco nudo e contorto, chioma rada, radici ad arco sull'acqua |
| `tree_alder_a`, `_b`, `tree_alder_lean_a`, `tree_alder_tall_a`, `_b`, `tree_alder_bush_a` | nel `.json` | ontani della palude, piegati, da riva e in cespuglio |
| `tree_alder_stump_a`, `_log_a`, `_root_a` | nel `.json` | ceppi con i ricacci, tronchi caduti, radici |
| `tree_alder_post_a`, `tree_boards_a`..`_d` | nel `.json` | pali e assi della passerella (`Boardwalk`) |

- **Modelli:** `python tools/blender/trees/make_tree.py <recipe> <cartella> --seed N --name NOME` (Blender o modulo `bpy`).
- **Conifere:** `make_conifer.py`; **ceppi, tronchi, radici e ascia:** `make_forest_floor.py`, con gli stessi argomenti. La superficie `cut` usa `tree_cedar_cut.png` (anelli a sinistra, funghi e acciaio a destra); gli ontani usano `tree_alder_cut.png`, le assi `tree_boards_cut.png` (`tree_textures.py boards`).
- **Texture:** `python tools/blender/trees/tree_textures.py <oak|shrub|alder|cedar> <cartella>`. I cespugli usano la corteccia della quercia (`TreeLibrary.BARK_OF`): i file `tree_shrub_bark*` non servono.
- **Nel gioco:** `TreeLibrary` (`src/levels/dressing/tree_library.gd`) mette i materiali e sceglie il livello di dettaglio. Nel catalogo degli oggetti un albero è la voce `tree` (modelli, atlante, `leaf_tint`, `scale`); nello scatter un cespuglio è la voce `bush`.
- **Colore dei vertici delle foglie:** R vento, G apertura verso l'esterno della chioma, B variazione. Non va cambiato senza cambiare `storybook_leaves.gdshader`.
- **Ombre:** nello scatter le ombre degli alberi vengono dal secondo e terzo livello di dettaglio (`LandDressing._add_shadow`). I solchi della corteccia dei cedri grandi ci sono solo nel primo livello; gli altri stanno sul fondo dei solchi, così l'ombra non sporca le creste.
- **Alfa dei vertici della corteccia:** 1 dove la corteccia ha la sua larghezza, 0 dove è stirata quattro volte; `storybook_bark.gdshader` lì ripete le piastre.
- **Corteccia dei cedri:** viene dal materiale `cedar_bark` di Material Maker (`tools/art/material_maker`), non da `tree_textures.py`.
- **Cortecce nuove** (`textures/bark/`): `make_tree.py` e `make_conifer.py` con `--bark NOME`; l'elenco dei modelli che le portano è `textures/bark/barks.json`. Guida: `tools/art/bark/README.md`. Chi rifà uno di quei modelli deve ripetere `--bark`.
- **Prove a video:** `tools/godot/bark_stage.tscn` per il prima e dopo dei tronchi, `tools/godot/tree_stage.tscn` per un modello solo, `tools/godot/nature_shots.tscn` per le viste nel livello.
- **Chiome piene (26/12/2026):** come si costruiscono e che cosa è stato scartato: [scheda](../../../../../docs/TECNICHE.md#chiome-a-rametti-dal-bordo-ritagliato). Dopo aver rifatto un modello: `python tools/blender/flora/relevel.py tree_<nome>` per le piante basse, poi `python tools/art/crown_light/bake_crowns.py tree_<nome>`.
- **Molte piante in un giro solo:** `tools/godot/foliage_stage.tscn -- <jobs.json>` (formato in testa allo script).
