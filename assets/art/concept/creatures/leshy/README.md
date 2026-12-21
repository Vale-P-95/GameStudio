# Leshy: dalla base Higgsfield allo stile c

Spirito della foresta di Cedar Deep. Tavola comune: `../leshy_curupira_tavola_stile_c.jpg` (quinta colonna: primo piano di volto e occhi).

| | |
|---|---|
| Base | Hunyuan 3D v3 da `leshy_riferimento_higgsfield.jpg` (riferimento v2, costume del canone), 198.326 tris |
| Misure | 2,2 m di altezza |
| LOD0 | 26.888 tris (testa, mani e scarpe protette nella riduzione) |
| LOD1 | 13.444 tris (`leshy_LOD1.glb`) |
| Pipeline | 1,0 min (bake CPU), in parallelo col curupira |
| QA / export Godot | PASS / PASS, anche il LOD1 |
| IoU sul riferimento | 0,91, uguale alla base grezza |

**Costume del canone** (correzione della PR 181, tabella in `design/bestiary/bestiario-note-interne.md`): giacca abbottonata dal
lato sbagliato, scarpe di corteccia al piede sbagliato, occhi verdi. I bottoni si leggono nel 3/4; le scarpe, una a punta
arricciata e una tozza, si vedono in `leshy_primo_piano_scarpe_34.jpg` e `_fronte.jpg`.
**Il concept in scena e' quello vecchio**: va bene come atmosfera, ma il costume e' stato aggiornato dopo.

**Volto e occhi.** Occhi verdi puliti, senza buchi, pupille a fessura leggibili; nessun ritocco necessario. Il volto e' in zona
protetta (densita' 1,5 volte il resto). Primi piani: `leshy_primo_piano_volto_{fronte,34}_{stile_c,clay}.jpg`.
Nessuna parte rompibile, nessun emissivo.

Render: `leshy_stile_c_34.jpg` (camera calibrata sul riferimento), `_laterale.jpg`, `_cedardeep.jpg`, `_scala_umana.jpg`
(figura di 1,70 m). Fatti con `tools/creature_pipeline/blender/style_c_render.py --palette cedardeep --human --face --feet`.
