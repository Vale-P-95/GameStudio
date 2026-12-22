# Jorōgumo

Ragno tessitore gigante: 100.000 triangoli più gli occhi, 1,75 m di altezza e circa 3,7 m di apertura delle zampe.
Tratto unico: l'addome alzato mostra un volto di donna addormentata, e chi arriva dal davanti vede prima lei che il ragno.

| File | Cosa |
| --- | --- |
| `jorogumo.glb` | LOD0, texture 4K (BC, N, R, AO) incorporate |
| `jorogumo_LOD1.glb`, `jorogumo_LOD2.glb` | 50% e 20% dei triangoli, texture a 2K e 1K |
| `scripts/` | ritocchi riproducibili, in ordine |
| `pipeline_report.json`, `pipeline_log.txt` | passi della pipeline: QA ed export PASS; il passo 10 (render di controllo) fallisce in cloud perché manca EGL |

Il `.blend` e i PNG separati non stanno nel repo (`.claude/skills/fedelta-riferimento/SKILL.md`, "Cosa va su GitHub").
La base grezza è in `/mnt/project-files/creature-test/3d/jorogumo_base.glb`.

## Come è fatto

1. Tavola dell'aspetto con Seedream, viste con le zampe aperte con Muse e base Hunyuan 3.1 Pro da tre viste (job `1c09ff43`). Prompt e tentativi scartati
   in `assets/ai-generated/prompts/creature-taotie-jorogumo-fedeli.md`.
2. `scripts/01_otto_zampe.py`, prima della pipeline: la base aveva dieci zampe; ne toglie due e chiude l'anca.
3. Pipeline con `tools/creature_pipeline/examples/jorogumo/jorogumo.toml` e UV di xatlas (`uv_tool = "xatlas"`), con più texel sulla metà alta, dov'è il volto.
4. **Volto dalla base**: nessuna proiezione. `scripts/02_colori.py` riporta sul retro dell'addome bande gialle e macchia rossa dalla vista di retro, rende nette le
   bande delle zampe, scurisce la riga bianca tra le labbra e toglie una giunta di colore all'altezza del naso.
5. `scripts/03_occhi.py`: otto occhi neri e lucidi, due grandi e sei piccoli, in tutti i LOD.
6. Roughness con pavimento 0,35.

Primi piani e confronto con la tavola: `production/qa/evidence/creature-pipeline/taotie-jorogumo/`.

## Da fare

- Render in stile C e scatti in gioco sul PC (il cloud non ha EGL).
- Gli occhi della donna sono chiusi nella mesh: per farli aprire servono shape key e due occhi in più.
- Fili di seta: effetto in Godot.
- Difetto minore noto: accanto al capo, a sinistra, un piccolo bordo frastagliato che si vede solo in primo piano.
