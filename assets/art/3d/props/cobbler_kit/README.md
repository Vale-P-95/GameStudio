# Attrezzi del leprecauno calzolaio

Martello, scarpa sulla forma di ferro, pedana e attrezzi sparsi (bullette in una ciotola, refe, lesina, cera, ritagli, tre monete) per il banco di Stillmere.
Costruiti in Blender con `tools/blender/cobbler_kit.py`, senza crediti. Forma del martello e della scarpa dalla tavola del leprecauno
(`assets/art/concept/creatures/leprecauno/leprecauno_tavola_multivista.jpg`).

| Pezzo nel GLB | Triangoli | Origine |
| --- | --- | --- |
| `Hammer` | 6.104 | dove lo stringe la mano |
| `Shoe` | 6.736 | sul piano del banco, sotto il punto che batte |
| `Step` | 1.728 | sotto i piedi del leprecauno |
| `Tools` | 14.152 | sul piano del banco |

Un solo materiale con colore, ORM e normali 4K. Le misure sono nello spazio del leprecauno, le stesse di `src/levels/stillmere/cobbler_at_work.gd`:
chi sposta il punto battuto lo cambia anche lì e in `tools/creature_pipeline/clip_piccolo_popolo.py`.

Rifare: `blender -b --python-exit-code 1 --python tools/blender/cobbler_kit.py -- assets/art/3d/props/cobbler_kit/cobbler_kit.glb`
