# Manticora

Belva divoratrice di uomini della Hollow Plains: 100.000 triangoli, circa 1,6 m al garrese, 2,9 m con la coda alzata.
Tratto unico: gli aculei cavi della coda sono canne di flauto, la sua voce passa da lì.

| File | Cosa |
| --- | --- |
| `manticora.glb` | LOD0, texture 4K (BC, N, R, AO) incorporate |
| `manticora_LOD1.glb`, `manticora_LOD2.glb` | 50% e 20% dei triangoli, texture a 2K e 1K |
| `scripts/` | ritocchi riproducibili, in ordine |
| `pipeline_report.json`, `pipeline_log.txt` | passi della pipeline: QA ed export PASS; il passo 10 (render di controllo) fallisce in cloud perché manca EGL |

Il `.blend` e i PNG separati non stanno nel repo (`.claude/skills/fedelta-riferimento/SKILL.md`, "Cosa va su GitHub").
La base grezza è in `/mnt/project-files/creature-test/3d/manticora_base.glb`.

## Come è fatta

1. Tavola Seedream (profili e retro) più una frontale corretta, base Hunyuan 3.1 Pro da quattro viste (job `811d2fd9`). Prompt e
   tentativi scartati in `assets/ai-generated/prompts/creature-manticora-camazotz-fedeli.md`.
2. Pipeline con `tools/creature_pipeline/examples/manticora/manticora.toml`. `bake_extrusion = 0.003`: con il valore automatico
   (2% della diagonale, circa 8 cm) il bake lasciava schegge tra palpebre, naso e denti.
3. **Volto dalla base**: nessuna proiezione del concept, nessun tratto ridipinto. Solo ritocchi che non lasciano bordi:
   `02_schegge.py` rimette il colore della base dove il bake aveva pescato un'altra piega e leviga quattro pieghe di pochi millimetri;
   `01_stacco_colore.py` sfuma una riga orizzontale di tinta che la base ha all'altezza degli occhi (presente anche in una seconda
   base di prova, `e13fe0e1`, scartata);
   `03_occhi_lucidi_e_rilievo.py` rende lucidi gli occhi (roughness 0,18, la pupilla torna scura) e spiana la stessa riga nella mappa
   dei rilievi. `04_narice.py` corregge la macchia sulla narice e la piega del sopracciglio
   copiando il colore dal lato opposto del volto. Ordine: 02, 01, 03, 04.
4. Roughness con pavimento 0,6 (la mappa della base era quasi lucida, media 0,26).

Primi piani e confronto con la tavola: `production/qa/evidence/creature-pipeline/manticora-camazotz/`.

## Da fare

- Render in stile C e scatti in gioco sul PC (il cloud non ha EGL).
- Difetto minore noto: qualche bordo irregolare tra i denti, visibile solo da pochi centimetri.
- Per le animazioni: gli aculei sono fusi con la coda; servono come parti separate se devono staccarsi quando li lancia.
