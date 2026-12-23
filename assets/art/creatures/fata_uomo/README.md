# Fata uomo

Uomo delle canne, 42 cm: alto e magro, capelli dritti come carice, tunica di foglie, fascia di iris viola e ali lunghe da libellula.

| File | Cosa |
| --- | --- |
| `fata_uomo.glb` | LOD0, 60.000 triangoli più occhi e quattro ali, texture 4K incorporate |
| `fata_uomo_LOD1.glb`, `fata_uomo_LOD2.glb` | 50% e 20% dei triangoli, texture a 2K e 1K |
| `fata_uomo_rigged.glb` | scheletro e clip (Idle, Walk, Run, Attack, Hit, Yield, Talk, Bow, Point, Dance), texture 4K in JPEG |
| `fata_uomo_vicina.glb` | il rigged più leggero (31.000 triangoli, texture 2K, stesse clip) per il cerchio di Stillmere: `tools/creature_pipeline/blender/rig_leggero.py` |
| `scripts/` | ritocchi riproducibili e impostazioni di occhi e ali |
| `pipeline_report.json`, `pipeline_log.txt` | passi della pipeline: QA ed export PASS; il passo 10 (render di controllo) fallisce in cloud perché manca EGL |

La base grezza è in `/mnt/project-files/creature-test/3d/fata_uomo_base.glb`.

## Come è fatto

1. Tavola Seedream a quattro viste (job `8e86a38c`), base Hunyuan 3.1 Pro (job `cf3a4cea`) e pipeline con `tools/creature_pipeline/examples/fata_uomo/fata_uomo.toml`.
   Prompt in `assets/ai-generated/prompts/creature-leprecauno-fate-quattro-versioni.md`.
2. `pieghe.py` distende i triangoli piegati dalla riduzione, in tutti i LOD.
3. `scripts/02_colori.py`: foglie, fascia e legacci prendono il disegno della tavola (`tools/creature_pipeline/tavola.py`). **Il volto è quello della base.**
   Poi `tools/creature_pipeline/righe.py` toglie le righe sottili della base.
4. Occhi modellati a parte: `tools/creature_pipeline/blender/occhi_da_maschera.py` con `scripts/occhi.json`.
5. Ali: `tools/creature_pipeline/blender/ali_scritte.py` con `scripts/ali.json`; ogni ala è un oggetto con l'origine alla radice, si anima ruotandola.

Primi piani, viste intere e confronto con la tavola: `production/qa/evidence/creature-pipeline/leprecauno-fate/`.
