# Khodumodumo: dalla base Higgsfield allo stile c

Custode delle Hollow Plains. Tavola comune: `../khodumodumo_orochi_tavola_stile_c.jpg`.

| | |
|---|---|
| Base | Hunyuan 3D v3 da `khodumodumo_riferimento_higgsfield.jpg`, 198.030 tris, un solo pezzo |
| Misure | 60 m alla gobba, 139 m di lunghezza, 56 m di larghezza (vedi sotto) |
| LOD0 | 49.822 tris (testa, bocca e denti protetti nel decimate) |
| LOD1 / LOD2 | 24.910 / 9.964 tris (`khodumodumo_LOD1.glb`, `khodumodumo_LOD2.glb`) |
| Pipeline | 60,1 s (bake CPU 23,8 s), in parallelo con l'Orochi |
| QA / export Godot | PASS / PASS, anche LOD1 e LOD2 |
| IoU sul riferimento | 0,83, uguale alla base grezza: il decimate non perde fedelta' |

**Scala.** Con 60 m alla gobba la sagoma del riferimento e' lunga circa 139 m. Per arrivare a 200 m bisognerebbe stirare il
corpo del 44%, perdendo la forma tozza del concept, oppure alzare la creatura a circa 86 m alla gobba. Ho tenuto
l'altezza della scheda e le proporzioni del riferimento. Se serve davvero la lunghezza di 200 m, basta `height_m = 86` nel TOML.

**Parti rompibili** (attributo intero per vertice `_breakable`, esportato nel GLB come `_BREAKABLE`, 1 = denti, 2 = zampe anteriori):
- `Breakable_Teeth`: i denti della bocca (716 vertici);
- `Breakable_ForeLegs`: le due zampe anteriori dalla spalla in giu' (2.782 vertici).

**Emissivo.** L'unico emissivo e' l'oro delle crepe sul ventre: mappa `textures/T_Khodumodumo_E.png`, oro #E8C468 solo dove
l'albedo mostra le crepe (0,7% della texture), collegata all'emissione del materiale (forza 2). Nel render stile c la stessa
mappa accende le crepe (`--emit-mask texture`).

Fatto con `tools/creature_pipeline/examples/khodumodumo/khodumodumo.toml` e `tools/creature_pipeline/blender/breakable_parts.py`.

Render: `khodumodumo_stile_c_34.jpg`, `_laterale.jpg`, `_hollowplains.jpg` (paglia #D8B35A, siena secca #B5683A, cielo
polveroso #E7D9B8), `_scala_umana.jpg` (figura di 1,70 m davanti alla zampa), `khodumodumo_parti_rompibili.jpg` (rosso denti, blu zampe).
