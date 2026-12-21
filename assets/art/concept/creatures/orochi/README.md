# Yamata no Orochi: dalla base Higgsfield allo stile c

Custode delle Eight Vales. Tavola comune: `../khodumodumo_orochi_tavola_stile_c.jpg`.

| | |
|---|---|
| Base | Hunyuan 3D v3 da `orochi_riferimento_higgsfield.jpg` (forma raccolta), 199.174 tris |
| Misure | 31 m di altezza totale, ingombro 73 x 54 m; ogni testa circa 6 m (occhi distanti 2,4-3,2 m) |
| LOD0 | 79.588 tris (meta' superiore, cioe' teste e colli, protetta nel decimate) |
| LOD1 / LOD2 | 39.794 / 15.916 tris (`orochi_LOD1.glb`, `orochi_LOD2.glb`) |
| Pipeline | 59,6 s (bake CPU 22,1 s) |
| QA / export Godot | PASS / PASS, anche LOD1 e LOD2 |
| IoU sul riferimento | 0,59, uguale alla base grezza (il decimate non perde fedelta'). E' bassa perche' la base 3D si scosta gia' dal disegno: code piu' lunghe e distese, colli in posizioni diverse |

**Teste e code.**
- Teste: **8**, contate da quattro lati e confermate dagli 8 gruppi di occhi rossi trovati in automatico. Nessuna fusa, nessun ritocco.
- Code: **10**, non 8 (contate dall'alto), due con la punta biforcuta. Ho provato a togliere le due in
  piu' in Blender, ma resta un moncone piatto, peggio delle code in piu'. Le ho lasciate: si possono correggere a mano o
  rigenerare la base.
- Frammento staccato: una scaglia di 672 vertici vicino alle code, tolta dalla pipeline (`min_part_ratio = 0.01`).
  Le scintille dorate del riferimento non sono nella base 3D.

**Parti rompibili** (attributo `_breakable`, nel GLB `_BREAKABLE`, valore k = zanne della testa k, numerate dall'alto in basso):
`Breakable_Fangs_1` ... `Breakable_Fangs_8`, il muso sotto gli occhi di ogni testa (zanne e punta delle mascelle).

**Emissivo:** nessuno.

Fatto con `tools/creature_pipeline/examples/orochi/orochi.toml` e `tools/creature_pipeline/blender/breakable_parts.py`.

Render: `orochi_stile_c_34.jpg`, `_laterale.jpg`, `_eightvales.jpg` (giada #4E9A7A, ardesia #6C7FA3; il vermiglio
#C8452F colora un torii che con questa inquadratura resta fuori campo), `_scala_umana.jpg` (figura di 1,70 m), `orochi_parti_rompibili.jpg` (un colore per testa).
