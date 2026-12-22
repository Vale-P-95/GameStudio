# Taotie

Maschera di bronzo che divora tutto, senza mandibola: 100.000 triangoli più gli occhi, 1,6 m di altezza.
Tratti unici: la fessura al centro del volto, da cui le due metà possono aprirsi, e la crosta di vasi, monete e campane divorati sulla nuca.

| File | Cosa |
| --- | --- |
| `taotie.glb` | LOD0, texture 4K (BC, N, R, AO) incorporate |
| `taotie_LOD1.glb`, `taotie_LOD2.glb` | 50% e 20% dei triangoli, texture a 2K e 1K |
| `scripts/` | ritocchi riproducibili, in ordine |
| `pipeline_report.json`, `pipeline_log.txt` | passi della pipeline: QA ed export PASS; il passo 10 (render di controllo) fallisce in cloud perché manca EGL |

Il `.blend` e i PNG separati non stanno nel repo (`.claude/skills/fedelta-riferimento/SKILL.md`, "Cosa va su GitHub").
Le basi grezze sono in `/mnt/project-files/creature-test/3d/` (`taotie_base.glb`, `taotie_crosta_base.glb`).

## Come è fatto

1. Tavola Seedream e due basi Hunyuan 3.1 Pro: il volto da tre viste (job `95db5f61`), la crosta dalla sola vista di retro (job `973e56de`), perché la prima
   base aveva il dietro spoglio. Prompt e correzioni alle viste in `assets/ai-generated/prompts/creature-taotie-jorogumo-fedeli.md`.
2. `scripts/01_volto_e_crosta.py`, prima della pipeline: unisce le due basi; il bordo del volto si piega e si infila sotto la crosta.
3. Pipeline con `tools/creature_pipeline/examples/taotie/taotie.toml` e UV di xatlas (`uv_tool = "xatlas"`).
4. `scripts/02_colori.py`: contrasto e saturazione del bronzo come nella tavola, verderame meno steso, macchie di patina sulla giunta.
5. `scripts/03_occhi.py`: occhi d'ambra con iride, pupilla e riflessi, modellati dentro le orbite a mandorla; le palpebre di bronzo sono della base. In tutti i LOD.
6. Roughness con pavimento 0,35. Il metallo è dipinto, non PBR metallico, come le altre creature.

Primi piani e confronto con la tavola: `production/qa/evidence/creature-pipeline/taotie-jorogumo/`.

## Da fare

- Render in stile C e scatti in gioco sul PC (il cloud non ha EGL).
- Apertura del volto lungo la fessura: serve separare le due metà e modellare l'interno, quando il combattimento sarà definito.
- Differenza dalla tavola: di lato, tra il volto e i vasi, la crosta è una fascia liscia con meno oggetti del disegno.
