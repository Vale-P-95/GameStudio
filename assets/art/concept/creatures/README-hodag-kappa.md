# Hodag e kappa: dalla base Higgsfield allo stile c

Tavola: `hodag_kappa_tavola_stile_c.jpg` (riferimento Higgsfield | concept in scena | 3D stile c 3/4 | 3D stile c laterale).
Render nella palette di Stillmere: `hodag/hodag_stile_c_stillmere.jpg`, `kappa/kappa_stile_c_stillmere.jpg`.

| | Hodag | Kappa |
|---|---|---|
| Base | Hunyuan 3D v3, 196.756 tris | Hunyuan 3D v3, 199.402 tris |
| Misura | 2,0 m al garrese (5,75 m con la coda) | 1,10 m totale, piatto compreso |
| Triangoli finali | 28.000 | 26.000 (piatto protetto nel decimate) |
| Pipeline (2 in parallelo) | 1,0 min | 1,0 min |
| QA / export Godot | PASS / PASS | PASS / PASS |
| IoU silhouette sul riferimento | 0,84 (grezzo 0,84) | 0,91 (grezzo 0,90) |

L'IoU è misurato con la camera calibrata sul riferimento (`production/qa/evidence/creature-pipeline/hodag-kappa/calib_*.json`);
quello della mesh finale è uguale a quello della base grezza, quindi la pipeline non perde fedeltà. Il limite del hodag (0,84)
è della base Hunyuan: spine e corna un po' diverse dal disegno. Nessun ritocco è servito.

Stile c (D-026) con `tools/creature_pipeline/blender/style_c_render.py`: rampa a tre toni con pigmento nelle ombre, rim dorato,
contorno a inchiostro seppia con inverted hull, grana di carta. Nessun oro emissivo (né il hodag né il kappa hanno braci; gli
occhi del riferimento non sono luminosi). Gli asset Godot sono in `assets/art/creatures/{hodag,kappa}/`.
