# Ḫumbaba: dalla base Higgsfield allo stile c

Prima creatura chiave di Cedar Deep (capitolo 5). Tavola comune: `../tarantasio_humbaba_tavola_stile_c.jpg`.

| | |
|---|---|
| Base | Hunyuan 3D v3 da `humbaba_riferimento_higgsfield.jpg` (senza splendori), 198.308 tris |
| Misure | 4,5 m di altezza |
| LOD0 | corpo 44.278 tris (testa, volto e mani protetti nel decimate) + 7 splendori da 864 tris = 50.326 |
| LOD1 | corpo 22.138 tris (`humbaba_LOD1.glb`; gli splendori sono gia' leggeri e restano quelli del LOD0) |
| Pipeline | 58,6 s (bake CPU 20 s), in parallelo con il Tarantasio |
| QA / export Godot | corpo PASS; con gli splendori l'unico avviso e' "parti staccate", voluto: gli anelli non toccano il corpo. Export PASS |
| IoU sul riferimento | 0,91 (uguale alla base grezza: il decimate non perde fedelta') |

**I sette splendori.** `assets/art/creatures/humbaba/scripts/01_splendori.py` aggiunge `Splendor_1` ... `Splendor_7`, dalle
spalle (3,44 m) alle ginocchia (1,06 m). Ognuno segue la sagoma del corpo a quella quota, con una leggera inclinazione alternata.
Sono oggetti separati, figli del corpo, con le proprieta' `parte_rompibile` e `splendore` = 1..7, e con un materiale emissivo
proprio, dall'oro #E8C468 all'ambra #D9963C. Sono l'unico emissivo dello stile c. Riferimento: `humbaba_riferimento_sette_splendori.jpg`.

**Volto e mani.** Le pieghe "a intestino" del viso e le dita restano leggibili (zone protette, densita' 1,6 volte il resto).

Render: `humbaba_stile_c_34.jpg` (camera calibrata sul riferimento), `_laterale.jpg`, `_cedardeep.jpg`
(verde nero, rosso cedro, raggi d'oro). Fatti con `tools/creature_pipeline/blender/style_c_render.py --palette cedardeep`.
