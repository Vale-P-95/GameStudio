# Leshy: dalla base Higgsfield allo stile c

Spirito della foresta di Cedar Deep. Tavola comune: `../leshy_curupira_tavola_stile_c.jpg` (quinta colonna: primo piano di volto e occhi).

| | |
|---|---|
| Base | Hunyuan 3D v3 da `leshy_riferimento_higgsfield.jpg` (riferimento v2, costume del canone), 198.326 tris |
| Misure | 2,2 m di altezza |
| LOD0 | 90.406 tris: corpo 89.702 piu' i due occhi (testa, mani e scarpe protette nella riduzione) |
| LOD1 / LOD2 | 45.554 / 18.644 tris (`leshy_LOD1.glb`, `leshy_LOD2.glb`, occhi compresi) |
| Pipeline | 1,0 min (bake CPU), in parallelo col curupira |
| Texture | 4096 px: colore, normal, roughness e AO cotte dalla base grezza; testa a 3,5 volte i texel del corpo |
| QA / export Godot | PASS / PASS, anche LOD1 e LOD2 |
| IoU sul riferimento | 0,91 con la base grezza (misurata sulla versione PR 220; la sagoma non cambia) |

**Costume del canone** (correzione della PR 181, tabella in `design/bestiary/bestiario-note-interne.md`): giacca abbottonata dal
lato sbagliato, scarpe di corteccia al piede sbagliato, occhi verdi. I bottoni si leggono nel 3/4; le scarpe, una a punta
arricciata e una tozza, si vedono in `leshy_primo_piano_scarpe_34.jpg` e `_fronte.jpg`.
**Il concept in scena e' quello vecchio**: va bene come atmosfera, ma il costume e' stato aggiornato dopo.

**Volto e occhi.** Occhi verdi puliti, senza buchi, pupille a fessura leggibili; nessun ritocco necessario. Il volto e' in zona
protetta (densita' 1,5 volte il resto). Primi piani: `leshy_primo_piano_volto_{fronte,34}_{stile_c,clay}.jpg`.
Nessuna parte rompibile, nessun emissivo.

Render: `leshy_stile_c_34.jpg` (camera calibrata sul riferimento), `_laterale.jpg`, `_cedardeep.jpg`, `_scala_umana.jpg`
(figura di 1,70 m). Fatti con `tools/creature_pipeline/blender/style_c_render.py --palette cedardeep --human --face --feet`.

## Standard di dettaglio del 21/12/2026

Rifatto da capo con `creature_pipeline.py` e i nuovi default (vedi `docs/tools/creature-pipeline.md`, "Standard di
dettaglio"): circa 90.000 triangoli invece di 27.000, bake a 4096 con AO dalla mesh grezza, testa a 3,5 volte i texel del corpo,
LOD1 al 50% e LOD2 al 20%. Gli occhi sono bulbi separati (`leshy_Occhio_L`/`_R`, materiale `M_Leshy_Occhi`, texture
`T_Leshy_Occhi.png`) fatti con `tools/creature_pipeline/face_pass.py`: iride verde (#4E9A3A), trovata da sola per tinta, pupilla netta, riflesso e palpebra, niente
emissivo. Contorno a inchiostro molto piu' sottile (circa un terzo), seppia `#4A3021`, sul viso a 0,3 dello spessore.
Prima e dopo: `leshy_prima_dopo.jpg` (a sinistra la versione della PR 220).

## Scheletro, clip e incontro del 23/12/2026

`assets/art/creatures/leshy/leshy_rigged.glb`: lo stesso modello, volto invariato, con scheletro, pesi, ciocche di barba e
capelli che seguono il corpo e 11 clip (`Idle`, `Watch`, `Walk`, `Palm`, `Mislead`, `Regard`, `StepAside`, `Laugh`, `Part`,
`Vanish`, `Bow`). Nessun attacco: la scheda dice che nel gioco non ne ha. Guarda lungo +Z; `Mislead` indica circa 68 gradi alla
sua sinistra. Si rifa' con `tools/creature_pipeline/clip_leshy.py`, `blender/rig_piccolo_popolo.py` e
`examples/leshy/{raddrizza,tessuto,ciocche}.py`, tabella in `examples/leshy/leshy_rig.json`.

Gli oggetti dei suoi indizi (cappotto al rovescio, muschio strappato, erba schiacciata, pane e sale) stanno in
`assets/art/3d/environments/cedar_deep/leshy_clues/` e nascono da `examples/leshy/indizi.py`; il cappotto e' una stoffa simulata.
L'incontro e' descritto in `design/mechanics/incontro-leshy.md`; un foglio di fotogrammi dal gioco in `leshy_nel_gioco.jpg`.
