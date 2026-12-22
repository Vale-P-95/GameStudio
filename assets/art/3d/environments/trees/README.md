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

- **Modelli:** `python tools/blender/trees/make_tree.py <recipe> <cartella> --seed N --name NOME` (Blender o modulo `bpy`).
- **Texture:** `python tools/blender/trees/tree_textures.py <oak|shrub|alder|cedar> <cartella>`. I cespugli usano la corteccia della quercia (`TreeLibrary.BARK_OF`): i file `tree_shrub_bark*` non servono.
- **Nel gioco:** `TreeLibrary` (`src/levels/dressing/tree_library.gd`) mette i materiali e sceglie il livello di dettaglio. Nel catalogo degli oggetti un albero è la voce `tree` (modelli, atlante, `leaf_tint`, `scale`); nello scatter un cespuglio è la voce `bush`.
- **Colore dei vertici delle foglie:** R vento, G apertura verso l'esterno della chioma, B variazione. Non va cambiato senza cambiare `storybook_leaves.gdshader`.
- **Prove a video:** `tools/godot/tree_stage.tscn` per un modello solo, `tools/godot/nature_shots.tscn` per le viste nel livello.
