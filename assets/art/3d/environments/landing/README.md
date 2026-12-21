# The Landing (Stillmere): props rifiniti

Basi 3D Higgsfield (circa 500k triangoli, branch `claude/landing-basi`) rifinite con la pipeline creature
(`tools/creature_pipeline/creature_pipeline.py`, `height_mode = "total"`, `head_density = 1`) e gli script in `scripts/`.
Riferimenti: `assets/art/concept/environments/stillmere-landing-props-sheet.jpg` e il concept di The Landing.

| Prop | Misure (m) | LOD0 / LOD1 / LOD2 (triangoli) | Texture |
|---|---|---|---|
| `landing_stilt_house/` casa su palafitte | 5,2 x 7,1 x 6,7 (colmo) | 19.500 / 9.750 / 3.900 | 4K BC, N, R, AO; E 1K |
| `landing_lantern_tower/` torre con lanterna | 3,0 x 2,9 x 14,0 | 14.500 / 7.250 / 2.900 | 4K BC, N, R, AO; E 1K |

Scala reale (1 unita' = 1 m), origine al centro della base a z = 0. Un materiale per prop; QA (profilo game) ed export
Godot PASS su tutti i LOD. I GLB portano la mappa emissiva (`KHR_materials_emissive_strength`).

Passi dopo la pipeline:
1. `scripts/emissivo.py`: la finestra della casa e la lanterna della torre diventano emissive gialle (`T_<Nome>_E`), solo
   nei box 3D dati, cosi' la paglia del tetto resta spenta. Casa: `--box=-9,9,-9,9,2.5,3.45` (2.850 texel accesi);
   torre: `--box=-9,9,-9,9,8.9,10.8` (3.150).
2. `scripts/pulizia_texture.py`: casa, tetto riportato alla tinta della paglia (via le macchie grigio-azzurre) e macchie
   grigie delle pareti; torre, assi del basamento a strisce gialle e bianche riportate alla tinta del legno dei montanti,
   un po' piu' scure.
3. `scripts/separa_facce_coplanari.py` sulla torre (1 coppia di facce sovrapposte segnalata dal QA).

Render (`render/`): 3/4, fronte, scala umana e scena Stillmere in resa viva, con contorno seppia sottile
(`style_c_render.py --emit-mask texture --fronte`, `--aspect 1.5` per la torre), e il confronto col riferimento
`render/landing_props_confronto_riferimento.jpg`.

Limiti: il legno resta piu' caldo e chiaro del riferimento, che e' piu' grigio e vissuto; la paglia ha le ciocche meno
leggibili che nel concept (la base 3D e' liscia sul tetto); la torre della base e' dritta, l'inclinazione di 7 gradi va data
in scena.
