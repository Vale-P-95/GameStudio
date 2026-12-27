# Attrezzi dei paesani

Ventuno oggetti da lavoro, usati e riparati a mano, che i paesani tengono nel pugno destro durante i
gesti (`assets/art/3d/characters/villagers/scripts/work/`). Sono modellati da codice, senza crediti.

**Spazio del glb:** metri, origine al centro del pugno, +Y lungo il manico verso il pollice, +Z fronte
o taglio. Un materiale (`village_tools`) e una superficie per attrezzo.

| Nome | Triangoli | Uso | Segni di vita |
| --- | ---: | --- | --- |
| `broom` | 2148 | spazzare aie e botteghe | saggina consumata da un lato, laccio per appenderla |
| `rake` | 1522 | rastrellare fieno e foglie | un dente spezzato e due nuovi, giunto legato a croce |
| `hoe` | 664 | zappare l'orto | taglio smussato dai sassi, cuneo di ferro |
| `shovel` | 1352 | spalare terra, neve, letame | punta lucida mangiata a destra, staffe ribattute |
| `knife` | 900 | cucina, pesce | lama assottigliata dalla cote, corda sul manico |
| `cleaver` | 932 | macellaio, cucina | tacche sul filo, occhiello per il gancio |
| `nail_hammer` | 1216 | carpentiere | manico spaccato e chiuso con due piastre |
| `mallet` | 796 | scalpello, cunei, botti | teste sbeccate, cerchi di ferro inchiodati |
| `chisel` | 824 | falegname, intagliatore | testa slabbrata dal mazzuolo |
| `hand_plane` | 846 | piallare assi | corno lucido, angolo riparato con una piastra |
| `brush` | 1622 | calce e intonaco | setole incollate, fascia di cuoio |
| `pestle` | 786 | mortaio, erbe | fondo macchiato di verde, crepa con due grappe |
| `rolling_cloth` | 964 | pulire banchi e boccali | lino macchiato, un angolo più lungo |
| `quill` | 1088 | scrivani, registri | punta nera d'inchiostro, barbe aperte |
| `ledger_stamp` | 1126 | timbrare i registri | faccia incisa e inchiostrata, borchia sul davanti |
| `needle` | 1490 | reti e cuoio | spago avvolto e un capo che pende |
| `spindle` | 1698 | filare la lana | filo a doppio cono, ciuffo di lana fra le dita |
| `rod` | 1820 + 312 | pescare | nodi del nocciolo, giunta legata, impugnatura in cuoio |
| `mug` | 1087 | bere, servire birra | doghe, cerchi, birra con un resto di schiuma |
| `scraper` | 1656 | raschiare pelli e pali | una mano in cuoio, l'altra in corda |
| `adze` | 852 | squadrare travi, scafi | manico a esse, filo curvo |

## Texture e memoria

Tutti leggono lo stesso atlante a strisce (`scripts/lanes.py`), esterno ai glb come nei kit delle terre.

| File | Lato | Compressione | Memoria video con mipmap |
| --- | ---: | --- | ---: |
| `village_tools_color.png` | 4096 | BC7 | 21,3 MiB |
| `village_tools_normal.png` (+Y) | 2048 | 1 byte per pixel | 5,3 MiB |
| `village_tools_orm.png` (occlusione, rugosità, metallo) | 1024 | BC7 | 1,3 MiB |
| **Totale, una volta sola per tutti** | | | **28,0 MiB** |

Fonti: `hp_wood_light`, `hp_wood_dark`, `wood_salt`, `wood_cut`, `iron_worn`, `hp_linen`, `leather`,
`rope`, `bone` da `assets/art/environments/materials/surfaces`. Saggina, setole e piuma sono dipinte da
codice, le prime due con i colori di `hp_thatch` e `hp_linen`. I colori dei vertici aggiungono ombre,
sporco e il legno scurito dove si stringe.

## In Godot

- I glb funzionano già da soli: chiamano le tre texture vicine (`../village_tools_*.png`).
- `village_tools.tres` è lo stesso materiale, unico per tutti, con il contorno seppia sottile
  (`ink_outline.gdshader` come `next_pass`). Si collega in `villager.gd`, nel ciclo di `_take_tool`:

  ```gdscript
  mesh.material_override = preload("res://assets/art/3d/props/village_tools/village_tools.tres")
  ```

- Le normali sono continue sugli smussi, quindi il contorno non si apre agli spigoli.
- LOD: niente file `_LOD1`; bastano quelli automatici dell'importatore (`meshes/generate_lods`) e la
  distanza massima già impostata da `villager.gd`.
- `rod` ha un secondo nodo, `rod_line` (lenza, galleggiante, amo), con l'origine sulla punta. Da fermo
  scende a piombo se la canna è alzata di 40° sull'orizzonte. Per tenerla sempre a piombo:
  `line.global_basis = Basis.IDENTITY` a ogni fotogramma.

## Rifare

```bash
cd scripts
python3 build_atlas.py                                   # texture e .import, 30 s
python3 build_tools.py --sheet /tmp/tavola.png           # tutti i glb e la tavola
python3 build_tools.py hoe brush --no-export --close --turn 25,0,35 --sheet /tmp/vicino.png
```

Servono `bpy` 5.3, `numpy`, `opencv-python`. Le forme stanno in `tools.py`, i mattoni in `shapes.py`.
