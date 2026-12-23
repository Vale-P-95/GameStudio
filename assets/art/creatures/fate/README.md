# Fate

Fata dei canneti, 35 cm (senza ali): 60.000 triangoli più occhi e ali.
Tratto unico: le nervature delle quattro ali sono righe di una scrittura che nessuno sa leggere.

| File | Cosa |
| --- | --- |
| `fate.glb` | LOD0, texture 4K (BC, N, R, AO) incorporate |
| `fate_LOD1.glb`, `fate_LOD2.glb` | 50% e 10% dei triangoli (circa 7.000 con occhi e ali, per i gruppi), texture a 2K e 1K |
| `fate_rigged.glb` | scheletro e clip (Idle, Walk, Run, Attack, Hit, Yield, Talk, Bow, Point, Dance), texture 4K in JPEG |
| `fate_vicina.glb` | il rigged più leggero (31.000 triangoli, texture 2K, stesse clip) per il cerchio di Stillmere: `tools/creature_pipeline/blender/rig_leggero.py` |
| `T_Fate_BC_gialla.jpg`, `T_Fate_BC_viola.jpg` | varianti di colore 4K: sostituiscono la base color di `M_Fate`, stessa UV |
| `scripts/` | ritocchi riproducibili, in ordine |
| `pipeline_report.json`, `pipeline_log.txt` | passi della pipeline: QA ed export PASS; il passo 10 (render di controllo) fallisce in cloud perché manca EGL |

Il `.blend` e i PNG separati non stanno nel repo (`.claude/skills/fedelta-riferimento/SKILL.md`, "Cosa va su GitHub").
La base grezza è in `/mnt/project-files/creature-test/3d/fate_base.glb`.

## Come è fatto

1. Tavola Seedream a quattro viste e base Hunyuan 3.1 Pro da tre (job `ce4ad341`), senza ali. Prompt in
   `assets/ai-generated/prompts/creature-leprecauno-fate-fedeli.md`.
2. Pipeline con `tools/creature_pipeline/examples/fate/fate.toml`, UV di xatlas, più texel sulla testa. `scripts/01_petali_sovrapposti.py` allontana di mezzo
   millimetro quattro coppie di triangoli quasi sovrapposti (prima QA non passata, seconda PASS).
   `scripts/01b_chignon.py`, dopo la pipeline e in tutti i LOD: chignon liscio come la mazza di tifa della tavola, triangoli piegati distesi.
3. `scripts/02_colori.py`: pelo dello chignon, nervature di foglie e chiocciola dalla tavola, tinta di pelle e capelli, giunta sugli avambracci, due varianti di colore.
   **Il volto è quello della base, non ridipinto.**
4. Occhi modellati a parte con `tools/creature_pipeline/blender/occhi_da_maschera.py` e `scripts/occhi.json`.
5. `scripts/03_ali.py`: quattro ali separate (`fate_Ala_{Alta,Bassa}_{R,L}`), origine alla radice, membrana trasparente. In tutti i LOD.
6. Roughness con pavimento 0,35.

Primi piani e confronto con la tavola: `production/qa/evidence/creature-pipeline/leprecauno-fate/`.

## Da fare

- Render in stile C e scatti in gioco sul PC (il cloud non ha EGL); controllare l'ordine delle trasparenze delle ali.

- Altre versioni, fatte il 22/12: `fata_uomo`, `fata_tonda`, `fata_uomo_autunno`, `fata_tonda_ninfea`.
