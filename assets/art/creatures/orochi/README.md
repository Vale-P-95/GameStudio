# Yamata no Orochi (Eight Vales)

Serpente a otto teste e otto code, 31 m di altezza. Teste e colli rifatti il 22/12/2026: la base intera aveva sette colli e musi impastati.

| File | Cosa |
| --- | --- |
| `orochi.glb` | LOD0, 185.185 tris con gli occhi, texture 4K per il corpo e 4K per la testa |
| `orochi_LOD1.glb`, `orochi_LOD2.glb` | 100.327 e 46.664 tris, texture 2K e 1K, occhi compresi |
| `orochi_rigged.glb` | **ancora la mesh vecchia** con lo scheletro del 21/12: scheletro e clip nuovi arrivano con la prossima pull request |
| `scripts/` | montaggio delle teste, giunti, scaglie dei colli, ciuffi e muschio alla base |

Sorgenti (`.blend` e texture 4K separate) in `/mnt/project-files/sorgenti-creature/orochi/`, non su GitHub ([REGOLE](../../../../docs/REGOLE.md) §2.6).

## Come è fatto

1. **Testa:** tavola Seedream 5.5 4K e base Hunyuan 3.1 Pro da quattro viste solo per la testa e il primo tratto di collo. Prompt e job in `assets/ai-generated/prompts/creature-mapinguari-volpe-hodag-orochi-2026-12-22.md`.
2. `orochi_teste.py` toglie le teste vecchie e stende il collo a scaglie della testa nuova lungo gli otto colli (`curve.json`).
3. `orochi_giunti.py`, `orochi_colli.py` e `orochi_normali.py` nascondono il giunto: stessa sezione, stesse scaglie, stessa luce.
4. `orochi_muschio.py` e `orochi_ciuffi.py`: le scaglie escono da muschio ed erba, non da un taglio.
5. **Controlli:** export PASS sui tre LOD, confronto con il riferimento in `production/qa/evidence/creature-pipeline/creature-rifinite-2026-12-22/orochi_confronto.jpg`.

## Scheletro e clip del 21/12 (mesh vecchia)

124 ossa (corpo, 8 colli `neck_N_01..` con `neck_N_head`, 8 code) da `rig_chains.py --method segments`, clip da `rig_clips_chains.py`.
