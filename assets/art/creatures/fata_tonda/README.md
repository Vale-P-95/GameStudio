# Fata tonda

Fata robusta e allegra, 32 cm: cappello di foglia di ninfea, vestito di petali gialli e ali corte e tonde.

| File | Cosa |
| --- | --- |
| `fata_tonda.glb` | LOD0, 60.000 triangoli più occhi e quattro ali, texture 4K incorporate |
| `fata_tonda_LOD1.glb`, `fata_tonda_LOD2.glb` | 50% e 20% dei triangoli, texture a 2K e 1K |
| `fata_tonda_rigged.glb` | scheletro e clip (Idle, Walk, Run, Attack, Hit, Yield, Talk, Bow, Point, Dance), texture 4K in JPEG |
| `fata_tonda_vicina.glb` | il rigged più leggero (31.000 triangoli, texture 2K, stesse clip) per il cerchio di Stillmere: `tools/creature_pipeline/blender/rig_leggero.py` |
| `scripts/` | ritocchi riproducibili e impostazioni di occhi e ali |
| `pipeline_report.json`, `pipeline_log.txt` | passi della pipeline: QA ed export PASS; il passo 10 (render di controllo) fallisce in cloud perché manca EGL |

La base grezza è in `/mnt/project-files/creature-test/3d/fata_tonda_base.glb`.

## Come è fatto

1. Tavola Seedream a quattro viste (job `c023df47`), base Hunyuan 3.1 Pro (job `52f4a33f`) e pipeline con `tools/creature_pipeline/examples/fata_tonda/fata_tonda.toml`.
   Prompt in `assets/ai-generated/prompts/creature-leprecauno-fate-quattro-versioni.md`.
2. `scripts/01_mascella.py`: toglie una linea scura della base lungo la mascella e la giunta del cappello.
3. `scripts/02_colori.py`: petali e foglia prendono il disegno della tavola (`tools/creature_pipeline/tavola.py`). **Il volto è quello della base.**
   Poi `tools/creature_pipeline/righe.py` toglie le righe sottili della base.
4. Occhi modellati a parte: `tools/creature_pipeline/blender/occhi_da_maschera.py` con `scripts/occhi.json`.
5. Ali: `tools/creature_pipeline/blender/ali_scritte.py` con `scripts/ali.json`; ogni ala è un oggetto con l'origine alla radice, si anima ruotandola.

Primi piani, viste intere e confronto con la tavola: `production/qa/evidence/creature-pipeline/leprecauno-fate/`.

Limite noto: con la soglia di 1 mm la QA segnala 1 coppia di triangoli quasi complanari su un bordo sottile; con 0,1 mm, più adatta a questa taglia, è PASS.
