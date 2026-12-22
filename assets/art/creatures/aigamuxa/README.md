# Aigamuxa

Divoratore cieco delle dune: 100.000 triangoli più occhi e interno della bocca, 1,9 m.
Tratti unici: cranio a cresta di duna senza occhi, un occhio grande su ogni piede, braccia lunghissime perché corre sulle mani con i piedi in aria.

| File | Cosa |
| --- | --- |
| `aigamuxa.glb` | LOD0, texture 4K (BC, N, R, AO) incorporate |
| `aigamuxa_LOD1.glb`, `aigamuxa_LOD2.glb` | 50% e 20% dei triangoli, texture a 2K e 1K |
| `scripts/` | ritocchi riproducibili, in ordine |
| `pipeline_report.json`, `pipeline_log.txt` | passi della pipeline: QA ed export PASS; il passo 10 (render di controllo) fallisce in cloud perché manca EGL |

Il `.blend` e i PNG separati non stanno nel repo (`.claude/skills/fedelta-riferimento/SKILL.md`, "Cosa va su GitHub").
La base grezza è in `/mnt/project-files/creature-test/3d/aigamuxa_base.glb`.

## Come è fatto

1. Tavola Seedream e base Hunyuan 3.1 Pro da quattro viste (job `948bcf2b`). Prompt, correzioni alle viste e tentativi scartati in `assets/ai-generated/prompts/creature-nue-aigamuxa-fedeli.md`.
2. Pipeline con `tools/creature_pipeline/examples/aigamuxa/aigamuxa.toml` (`bake_extrusion = 0.003`).
3. **Volto dalla base**: nessuna proiezione sulla testa. `scripts/01_denti_e_schiena.py` ridà ai denti una sfumatura d'avorio pulita (la base li aveva
   macchiati di nero), toglie le schegge del bake dal muso e una macchia da un braccio, e riporta le fasce a onde sulla schiena dalla vista di retro.
4. `scripts/02_occhi_e_bocca.py`: occhi modellati sui piedi, sotto le palpebre della base, e un volume scuro dentro la bocca, che nella base era
   aperta da guancia a guancia. In tutti i LOD.
5. Roughness con pavimento 0,35.

Primi piani e confronto con la tavola: `production/qa/evidence/creature-pipeline/nue-aigamuxa/`.

## Da fare

- Render in stile C e scatti in gioco sul PC (il cloud non ha EGL).
- Palpebre dei piedi: per chiuderle quando il piede tocca la sabbia servono shape key.
- Difetti minori noti: l'ultimo molare superiore per lato ha ancora qualche macchia; sotto l'ascella sinistra il colore è irregolare.
