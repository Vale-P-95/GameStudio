# Mapinguari (Cedar Deep)

Gigante peloso amazzonico, 4 m, un occhio solo, bocca verticale dal naso alla pancia, zoccoli rivolti all'indietro. Modello statico del 22/12/2026.

| File | Cosa |
| --- | --- |
| `mapinguari.glb` | LOD0, 90.966 tris con gli occhi, texture 4K |
| `mapinguari_LOD1.glb`, `mapinguari_LOD2.glb` | 46.346 e 19.574 tris, texture 2K e 1K, occhi compresi |
| `mapinguari.blend` | i tre LOD e gli occhi, con i percorsi delle texture relativi |
| `textures/` | colore, normal, roughness, AO e `T_Mapinguari_Occhi.png` |
| `scripts/` | posizione, forma e colori degli occhi (`occhi.json`) e ritocchi della texture |

## Come è fatto

1. **Tavola** Seedream 5.5 4K a quattro viste e **base** Hunyuan 3.1 Pro da quattro viste. Prompt e job in `assets/ai-generated/prompts/creature-mapinguari-volpe-hodag-orochi-2026-12-22.md`.
2. **Pipeline** `tools/creature_pipeline/examples/mapinguari/mapinguari.toml`, UV `xatlas`, bake 4K.
3. **Occhio** separato con `occhi_calotta.py`: iride ambra, pupilla, riflessi e palpebra; pelle attorno ripulita con `palpebre.py`.
4. **Denti:** `scripts/mapinguari_denti.py` riconosce i 18 denti dalla forma e dà a ognuno un avorio continuo, scuro alla radice.
5. **Controlli:** export PASS sui tre LOD, fronte, profilo e primi piani confrontati a parità di vista con la tavola in
   `production/qa/evidence/creature-pipeline/creature-rifinite-2026-12-22/mapinguari_confronto.jpg`.

## Scostamenti dal concept

- Il muschio copre una parte più larga delle spalle.
- Scheletro e clip da fare.
