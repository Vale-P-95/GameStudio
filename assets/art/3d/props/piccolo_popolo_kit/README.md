# Oggetti di scena del piccolo popolo

Le cose che le tre creature tengono accanto, nel posto in cui stanno (`src/levels/dressing/little_dweller.gd`). Restano visibili anche
quando il klabautermann si nasconde. Costruiti in Blender con `tools/blender/piccolo_popolo_kit.py`, senza crediti.

| Nodo nel GLB | Contenuto | Funzione (missione) | Triangoli |
| --- | --- | --- | --- |
| `Domovoj` | scopa di betulla, pane e sale sul panno, vecchio stivale, pentola con la brace | oggetti da portare in S-PP2, la brace fa luce | 17.832 |
| `Caulker` | mazzuolo, ferro da calafato, pentolino della pece, matassa di stoppa | il lavoro da aiutare in S-PP3 | 12.060 |
| `Moss` | mazzo di erbe legato e pane senza cumino | l'indizio e l'offerta di S-PP4 | 5.848 |

Un solo materiale con colore, ORM e normali 4K. Origine di ogni nodo a terra, dove sta la creatura.

Rifare: `blender -b --python-exit-code 1 --python tools/blender/piccolo_popolo_kit.py -- assets/art/3d/props/piccolo_popolo_kit/piccolo_popolo_kit.glb`
