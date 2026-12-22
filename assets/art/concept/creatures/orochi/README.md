# Yamata no Orochi: dalla base Higgsfield allo stile c

Custode delle Eight Vales. Tavola comune: `../khodumodumo_orochi_tavola_stile_c.jpg`.

| | |
|---|---|
| Base | Hunyuan 3D v3 da `orochi_riferimento_higgsfield.jpg` (forma raccolta), 199.174 tris |
| Misure | 31 m di altezza totale, ingombro 73 x 54 m; ogni testa circa 6 m (occhi distanti 2,4-3,2 m) |
| Teste | base Hunyuan 3.1 Pro a parte, dalla tavola `orochi_testa_tavola_multivista.jpg`, montata sugli otto colli (22/12/2026) |
| LOD0 / LOD1 / LOD2 | 185.185 / 100.327 / 46.664 tris con gli occhi (dettagli in `assets/art/creatures/orochi/README.md`) |
| QA / export Godot | PASS / PASS, anche LOD1 e LOD2 |
| IoU sul riferimento | 0,59, uguale alla base grezza (il decimate non perde fedelta'). E' bassa perche' la base 3D si scosta gia' dal disegno: code piu' lunghe e distese, colli in posizioni diverse |

**Teste e code.**
- Teste: **8**, tutte nuove dal 22/12/2026. La base intera aveva sette colli: la seconda testa era un moncone fuso al terzo.
- Code: **10**, non 8 (contate dall'alto), due con la punta biforcuta. Ho provato a togliere le due in
  piu' in Blender, ma resta un moncone piatto, peggio delle code in piu'. Le ho lasciate: si possono correggere a mano o
  rigenerare la base.
- Frammento staccato: una scaglia di 672 vertici vicino alle code, tolta dalla pipeline (`min_part_ratio = 0.01`).
  Le scintille dorate del riferimento non sono nella base 3D.

> Dal 22/12/2026 il GLB statico non porta più l'attributo `_BREAKABLE`: le teste sono mesh separate (`*_Testa_N`), quindi ogni testa si riconosce dal nome.
> La sezione qui sotto vale per `orochi_rigged.glb`, che usa ancora la mesh vecchia.

**Parti rompibili** (attributo `_breakable`, nel GLB `_BREAKABLE`, valore k = zanne della testa k, numerate dall'alto in basso):
`Breakable_Fangs_1` ... `Breakable_Fangs_8`, il muso sotto gli occhi di ogni testa (zanne e punta delle mascelle).

**Emissivo:** nessuno.

Fatto con `tools/creature_pipeline/examples/orochi/orochi.toml` e `tools/creature_pipeline/blender/breakable_parts.py`.

Render: `orochi_stile_c_34.jpg`, `_laterale.jpg`, `_eightvales.jpg` (giada #4E9A7A, ardesia #6C7FA3; il vermiglio
#C8452F colora un torii che con questa inquadratura resta fuori campo), `_scala_umana.jpg` (figura di 1,70 m), `orochi_parti_rompibili.jpg` (un colore per testa).
