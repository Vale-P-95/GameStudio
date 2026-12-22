# Camazotz

Spirito pipistrello del mondo di sotto: 100.000 triangoli più gli occhi, circa 1,8 m alla sommità del capo, 2,25 m con le orecchie.
Tratti unici: lama di ossidiana al posto della foglia nasale, lame sugli avambracci, interno delle ali come un cielo stellato.

| File | Cosa |
| --- | --- |
| `camazotz.glb` | LOD0, texture 4K (BC, N, R, AO) incorporate |
| `camazotz_LOD1.glb`, `camazotz_LOD2.glb` | 50% e 20% dei triangoli, texture a 2K e 1K |
| `scripts/` | ritocchi riproducibili, in ordine |
| `pipeline_report.json`, `pipeline_log.txt` | passi della pipeline: QA ed export PASS; il passo 10 (render di controllo) fallisce in cloud perché manca EGL |

Il `.blend` e i PNG separati non stanno nel repo (`.claude/skills/fedelta-riferimento/SKILL.md`, "Cosa va su GitHub").
La base grezza è in `/mnt/project-files/creature-test/3d/camazotz_base.glb`.

## Come è fatto

1. Tavola Seedream e base Hunyuan 3.1 Pro da quattro viste (job `34e3e5ae`). Prompt, correzioni alle viste e tentativi scartati in `assets/ai-generated/prompts/creature-manticora-camazotz-fedeli.md`.
2. Pipeline con `tools/creature_pipeline/examples/camazotz/camazotz.toml` (`bake_extrusion = 0.008`).
3. **Volto dalla base**: texture della testa intatta. La base ha due bulbi ambra lisci, senza pupilla: `scripts/01_occhi.py` ci mette
   sopra due sfere con lo stesso centro (fit con errore medio 0,2 mm) e raggio +5%, con iride, pupilla verticale e riflesso. Restano sotto le
   palpebre della base e non coprono nessun occhio dipinto. Oggetti `camazotz_Occhio_L` e `_R`, materiale `M_Camazotz_Occhi`, in tutti i LOD.
4. `scripts/02_zanne.py`: le punte delle zanne tornano color avorio, con il colore preso dalla stessa zanna.
5. Roughness con pavimento 0,55.

Primi piani e confronto con la tavola: `production/qa/evidence/creature-pipeline/manticora-camazotz/`.

## Da fare

- Render in stile C e scatti in gioco sul PC (il cloud non ha EGL).
- Ali ripiegate: per il volo serve un rig con le dita dell'ala; le lame degli avambracci sono fuse con la mesh.
