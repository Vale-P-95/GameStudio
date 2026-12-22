# Leprecauno

Calzolaio e commerciante itinerante, 90 cm: 80.000 triangoli più gli occhi.
Tratti unici: le monete al posto dei bottoni, una scarpa sola e la cassettiera sulla schiena, che è banco e negozio.

| File | Cosa |
| --- | --- |
| `leprecauno.glb` | LOD0, texture 4K (BC, N, R, AO) incorporate |
| `leprecauno_LOD1.glb`, `leprecauno_LOD2.glb` | 50% e 20% dei triangoli, texture a 2K e 1K |
| `leprecauno_rigged.glb` | scheletro e clip (Idle, Walk, Run, Attack, Hit, Yield, Talk, Bow, Point), texture 4K in JPEG |
| `scripts/` | ritocchi riproducibili, in ordine |
| `pipeline_report.json`, `pipeline_log.txt` | passi della pipeline: QA ed export PASS; il passo 10 (render di controllo) fallisce in cloud perché manca EGL |

Il `.blend` e i PNG separati non stanno nel repo (`.claude/skills/fedelta-riferimento/SKILL.md`, "Cosa va su GitHub").
La base grezza è in `/mnt/project-files/creature-test/3d/leprecauno_base.glb`.

## Come è fatto

1. Tavola Seedream a quattro viste e base Hunyuan 3.1 Pro (job `14ef3f6a`). Prompt in `assets/ai-generated/prompts/creature-leprecauno-fate-fedeli.md`.
2. `scripts/01_piede_scalzo.py`, prima della pipeline: la base aveva una scarpa anche a destra; il piede torna liscio.
3. Pipeline con `tools/creature_pipeline/examples/leprecauno/leprecauno.toml`, UV di xatlas, più texel sulla testa.
4. `scripts/02_colori.py`: calza a coste con punta e tallone rammendati; petto, grembiule, martello e scarpa dalla vista di fronte della tavola;
   lo stemma inventato sul cappello diventa una moneta liscia. **Il volto è quello della base, non ridipinto.**
5. Occhi modellati a parte con `tools/creature_pipeline/blender/occhi_da_maschera.py` e `scripts/occhi.json`, in tutti i LOD.
6. Roughness con pavimento 0,35.
7. Dopo la pipeline e prima del passo 4, `tools/creature_pipeline/pieghe.py` distende i triangoli piegati dalla riduzione, in tutti i LOD.

Primi piani e confronto con la tavola: `production/qa/evidence/creature-pipeline/leprecauno-fate/`.

## Da fare

- Render in stile C e scatti in gioco sul PC (il cloud non ha EGL).
- Cassetti apribili: la cassettiera è un pezzo unico con il corpo; per il banco aperto serve separarla.
- Clip al banco da calzolaio (martello): non ancora fatta.
- Altre versioni, fatte il 22/12: `leprecauno_panciuto`, `leprecauno_anziano`, `leprecauno_fiera`, `leprecauno_cenciaio`.
