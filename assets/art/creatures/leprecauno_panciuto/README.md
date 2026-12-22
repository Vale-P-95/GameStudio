# Leprecauno panciuto

Commerciante grosso e basso, 86 cm: baffi bianchi, cappello a tesa larga, panciotto ocra con le monete e una botte con gli sportelli sulla schiena.

| File | Cosa |
| --- | --- |
| `leprecauno_panciuto.glb` | LOD0, 80.000 triangoli più occhi, texture 4K incorporate |
| `leprecauno_panciuto_LOD1.glb`, `leprecauno_panciuto_LOD2.glb` | 50% e 20% dei triangoli, texture a 2K e 1K |
| `leprecauno_panciuto_rigged.glb` | scheletro e clip (Idle, Walk, Run, Attack, Hit, Yield, Talk, Bow, Point), texture 4K in JPEG |
| `scripts/` | ritocchi riproducibili e impostazioni di occhi |
| `pipeline_report.json`, `pipeline_log.txt` | passi della pipeline: QA ed export PASS; il passo 10 (render di controllo) fallisce in cloud perché manca EGL |

La base grezza è in `/mnt/project-files/creature-test/3d/leprecauno_panciuto_base.glb`.

## Come è fatto

1. Tavola Seedream a quattro viste (job `a1dfc30a`), base Hunyuan 3.1 Pro (job `0f1fd7ee`) e pipeline con `tools/creature_pipeline/examples/leprecauno_panciuto/leprecauno_panciuto.toml`.
   Prompt in `assets/ai-generated/prompts/creature-leprecauno-fate-quattro-versioni.md`.
2. `scripts/01_cappello.py`: chiude due buchi della cupola che la base aveva lasciato, in tutti i LOD.
3. `scripts/02_colori.py`: stoffe, legno e cuoio prendono il disegno della tavola (`tools/creature_pipeline/tavola.py`). **Il volto è quello della base.**
   Poi `tools/creature_pipeline/righe.py` toglie le righe sottili della base.
4. Occhi modellati a parte: `tools/creature_pipeline/blender/occhi_da_maschera.py` con `scripts/occhi.json`.

Primi piani, viste intere e confronto con la tavola: `production/qa/evidence/creature-pipeline/leprecauno-fate/`.
