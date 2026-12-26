# Stoffa simulata

Il movimento dei panni stesi e degli stendardi è quello di una stoffa vera, simulata **una volta sola** in Blender e scritta in quattro texture 3D piccole (1,4 MB di memoria video in tutto). Nel gioco nessuna simulazione: lo shader legge lo spostamento di ogni punto e lo mescola secondo la raffica del momento (`WindField`).

| Passo | Comando |
|---|---|
| Simulare | `python simulate.py sheet 0 sim/sheet_calm.npz`, poi `300` → `sheet_breeze`, `750` → `sheet_gust`; `banner` con `0`, `260`, `620` |
| Campi in ciclo | `python field.py sim campi` |
| Texture di Godot | `godot --path . --rendering-method forward_plus -s res://tools/blender/cloth/pack_fields.gd -- campi` (con schermo o xvfb: con `--headless` escono vuote) |

- `sheet`: lenzuolo di 1,2 × 1,15 m su tre mollette. Lo usa `storybook_linen.gdshader` per i panni del kit (superficie `M_HP_HouseCloth`).
- `banner`: drappo di 0,9 × 2,5 m tenuto dal bordo alto. Lo usa `kit_sway.gdshaderinc` per ciò che è appeso nei pezzi del kit.
- Il ciclo dura 8 s e non ha giunta. Ogni panno lo legge da un momento diverso e sente la raffica quando gli arriva: due panni vicini non si muovono mai uguali.
- La simulazione è caotica: con un'altra forza o un altro Blender il movimento cambia, il metodo no.
