# Rocce

Costruite da script, senza crediti e senza texture: il colore lo danno gli shader.

| Modello | Script e seme | Uso |
| --- | --- | --- |
| `rock_field_a`, `rock_field_b` | `make_rock.py` | massi isolati dei campi e delle strade |
| `cliff_a`, `cliff_b`, `cliff_c`, `cliff_d` | `make_cliff.py --kind face`, semi 3, 8, 14, 21 | pareti a strati: blocchi, fratture, sporgenze; 8 m di larghezza, circa 5 m di altezza |
| `scree_a`, `scree_b` | `make_cliff.py --kind scree`, semi 5, 9 | detriti ai piedi delle pareti |
| `landing_stone` | `make_standing_stone.py --seed 4` | la pietra dell'approdo di Stillmere: facce scalpellate, crepe, solco delle cime, muschio nei colori dei vertici |
| `boulder_a`, `boulder_b`, `boulder_c` | `make_boulder.py` (`--seed 3 --flat 0.72 --beds 4`, `--seed 8 --flat 0.42 --beds 2.6`, `--seed 12 --flat 1.0 --beds 5`) | affioramenti, massi e pietre delle Hollow Plains e di Stillmere: strati di arenaria, giunti aperti, crepe e licheni nei colori dei vertici (9.000, 1.700 e 260 triangoli). A Stillmere le stesse pietre hanno il muschio: chiave `moss` (colore) in `stone` nella regola di dressing |
| `hp_strata_*`, `hp_scree_*`, `hp_slab_stack_a`, `hp_crust_slab_a`, `hp_block_a`, `hp_crag_a`, `hp_chip_a` | `make_strata.py --kind face, overhang, scree, pile, crust, block, crag, chip` | Hollow Plains, dalla tavola `hollow-plains-1-rocce-terreni`: pareti a strati (la `d` ha l'incavo sotto lo sbalzo), detriti, lastre impilate e pietre dei campi. Ogni pezzo ha l'ingombro di quello che sostituisce |

- **Modelli:** `python tools/blender/rocks/make_cliff.py <cartella> <nome> --seed N --kind face|scree` (Blender o modulo `bpy`). Tre livelli di dettaglio per pezzo.
- **Nel gioco:** `CliffDressing` (`src/levels/dressing/cliff_dressing.gd`) li mette da solo dove il terreno è ripido, leggendo solo le altezze: se il terreno cambia, la roccia lo segue. Le regole stanno nel blocco `cliffs` del file di dressing della terra. Strade e oggetti restano liberi (`clear`).
- **Colore dei vertici:** R tono del blocco, G incavo (fratture e giunti), B casuale per strato. Il colore degli strati segue l'altezza nel mondo (`storybook_cliff.gdshader`), così continua da un pezzo all'altro.
