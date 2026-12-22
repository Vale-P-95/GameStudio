# Leprecauno anziano

Vecchissimo e magro, 95 cm: mantello grigio azzurro con cappuccio a punta, barba a treccia chiusa da una moneta, gerla di vimini e bastone.

| File | Cosa |
| --- | --- |
| `leprecauno_anziano.glb` | LOD0, 80.000 triangoli più occhi, texture 4K incorporate |
| `leprecauno_anziano_LOD1.glb`, `leprecauno_anziano_LOD2.glb` | 50% e 20% dei triangoli, texture a 2K e 1K |
| `leprecauno_anziano_rigged.glb` | scheletro e clip (Idle, Walk, Run, Attack, Hit, Yield, Talk, Bow, Point), texture 4K in JPEG |
| `bastone.glb` | bastone da passeggio, oggetto separato |
| `scripts/` | ritocchi riproducibili e impostazioni di occhi |
| `pipeline_report.json`, `pipeline_log.txt` | passi della pipeline: export PASS; la QA segnava una coppia di triangoli sovrapposti, sparita dopo `pieghe.py` (QA ripetuta: PASS); il passo 10 (render di controllo) fallisce in cloud perché manca EGL |

La base grezza è in `/mnt/project-files/creature-test/3d/leprecauno_anziano_base.glb`.

## Come è fatto

1. Tavola Seedream a quattro viste (job `a415d3e2`), base Hunyuan 3.1 Pro (job `8048723c`) e pipeline con `tools/creature_pipeline/examples/leprecauno_anziano/leprecauno_anziano.toml`.
   Prompt in `assets/ai-generated/prompts/creature-leprecauno-fate-quattro-versioni.md`.
2. `pieghe.py` distende i triangoli piegati dalla riduzione, in tutti i LOD.
3. `scripts/02_colori.py`: mantello, vimini e treccia prendono il disegno della tavola (`tools/creature_pipeline/tavola.py`). **Il volto è quello della base.**
   Poi `tools/creature_pipeline/righe.py` toglie le righe sottili della base.
4. `scripts/03_bastone.py`: bastone costruito in Blender, oggetto separato da mettere in mano (0,66 m, 6.000 triangoli).
5. Occhi modellati a parte: `tools/creature_pipeline/blender/occhi_da_maschera.py` con `scripts/occhi.json`.

Primi piani, viste intere e confronto con la tavola: `production/qa/evidence/creature-pipeline/leprecauno-fate/`.
