# Nue

Chimera notturna di Scrivenhold: 100.000 triangoli più occhi, palpebre e zanne, circa 1,1 m al garrese, 1,9 m in cima alla nuvola, 1,9 m di
lunghezza con la coda raccolta a S.
Tratto unico: la nuvola nera nasce dalle sue strisce e gli si arriccia sul dorso in volute solide.

| File | Cosa |
| --- | --- |
| `nue.glb` | LOD0, texture 4K (BC, N, R, AO) incorporate |
| `nue_LOD1.glb`, `nue_LOD2.glb` | 50% e 20% dei triangoli, texture a 2K e 1K |
| `scripts/` | ritocchi riproducibili, in ordine |
| `pipeline_report.json`, `pipeline_log.txt` | passi della pipeline: QA ed export PASS; il passo 10 (render di controllo) fallisce in cloud perché manca EGL |

Il `.blend` e i PNG separati non stanno nel repo (`.claude/skills/fedelta-riferimento/SKILL.md`, "Cosa va su GitHub").
La base grezza è in `/mnt/project-files/creature-test/3d/nue_base.glb`.

## Come è fatto

1. Tavola Seedream e base Hunyuan 3.1 Pro da quattro viste (job `055b48c3`). Prompt, correzioni alle viste e tentativi scartati in `assets/ai-generated/prompts/creature-nue-aigamuxa-fedeli.md`.
2. Pipeline con `tools/creature_pipeline/examples/nue/nue.toml` (`bake_extrusion = 0.003`).
3. `scripts/01_dorso_e_nuvola.py`: retro delle zampe, fianchi e ventre della coda prendono il colore dalla vista di retro della tavola (la base
   li aveva lasciati bruni); la nuvola passa da blu notte a nero inchiostro.
4. **Volto dalla base**: nessuna proiezione e nessun tratto ridipinto. Solo l'interno delle narici, le schegge scure del bake e la pelle rosa finita sotto il mento.
5. `scripts/02_occhi_e_zanne.py`: occhi, palpebre superiori e quattro zanne modellati a parte, in tutti i LOD, e scala finale.
6. Roughness con pavimento 0,35.

Primi piani e confronto con la tavola: `production/qa/evidence/creature-pipeline/nue-aigamuxa/`.

## Da fare

- Render in stile C e scatti in gioco sul PC (il cloud non ha EGL).
- Fumo attorno alle volute: effetto in Godot. Le volute sono fuse con la mesh: per il combattimento, dove si strappano, vanno separate.
- Difetto minore noto: alla radice della coda, da dietro, resta qualche segno scuro irregolare.
