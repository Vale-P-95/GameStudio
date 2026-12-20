# Pipeline creature: da Higgsfield a Godot con un comando

Workflow approvato da Valerio il 20/12/2026, dopo il confronto sul Bonnacon descritto in `production/qa/evidence/bonnacon-style-tests/README.md`.

1. Higgsfield genera un modello grezzo con Hunyuan 3D v3.
2. Blender lo rende un asset da gioco, in serie e senza mani.

La pipeline sta in `tools/creature_pipeline/`.

## 1. Lato Higgsfield: il modello grezzo

1. **Prompt dell'immagine di riferimento.** Va scritto secondo la regola dei prompt in `CLAUDE.md`, cioè super dettagliato e costruito su:
   - la scheda in `design/bestiary/bestiario.md`;
   - la lore in `design/narrative/`;
   - lo stile in `design/art/`;
   - i concept approvati in `assets/art/concept/`.

   Per il 3D servono in più:
   - creatura intera, in piedi, in posa neutra, con le zampe ben separate e la coda staccata dal corpo;
   - vista 3/4 su fondo neutro, luce morbida senza ombre portate forti;
   - niente erba, rocce o oggetti che tocchino la creatura;
   - una seconda immagine di lato o di fronte, in proiezione ortografica, se il modello la accetta come riferimento (vedi la memoria dei prompt dettagliati).
2. **Riferimenti.** Uno o due: l'immagine generata e, se c'è, il concept approvato della creatura.
3. **Generazione 3D.** Hunyuan 3D v3 con `face_count` 200000 e texture attive: circa 19 crediti a creatura, più 1-3 crediti per l'immagine di riferimento.
   Higgsfield può lanciare più creature insieme nello stesso tempo di una, quindi conviene generarle a lotti.
4. **Registro.** Ogni GLB grezzo va in `assets/ai-generated/AI_ASSET_LOG.md` con l'URL, il prompt completo, il job e i crediti.
   **Il GLB grezzo (40-50 MB) non entra nel repo.**

## 2. Lato Blender: cosa fa la pipeline

Tutto in headless, con gli script delle skill Blender del repo dove esistono:

| # | Passo | Script | Cosa fa |
|---|---|---|---|
| 1 | Preparazione | `blender/prep.py` | Import del GLB e saldatura dei vertici; tiene solo le parti grandi in un pezzo unico e chiude i buchi piccoli. Gira la testa verso -Y e porta la creatura all'altezza della scheda (al garrese o totale), piedi a z = 0. Scrive il colore per vertice `Col` per le maschere dei ritocchi |
| 2 | Ritocchi (facoltativi) | script della creatura | Per esempio anelli delle corna, narici o fessure degli zoccoli, come `assets/art/creatures/bonnacon/scripts/11_B_sculpt_fix.py` |
| 3 | Low poly | `blender/decimate.py` | Decimate (collasso) al budget di triangoli, senza Shrinkwrap |
| 4 | UV | skill **blender-retopology-uv**, `uv_pack.py` | Smart UV e pack con margine di 8 px |
| 5 | Bake | skill **blender-texture-baking**, `bake_maps.py` | Normal, colore e roughness dalla high poly. La GPU va a un solo job alla volta, gli altri usano la CPU |
| 6 | Materiale | skill **blender-pbr-materials**, `build_pbr_material.py` | Materiale PBR dalle texture cotte |
| 7 | Consegna | `blender/finalize.py` | `<id>.blend` con la sola low poly e percorsi relativi |
| 8 | QA | skill **blender-asset-qa**, `qa_check.py` (profilo game) | Normali, parti staccate, non-manifold, UV, scala, materiali |
| 9 | Export | skill **blender-export-pipelines**, `export_asset.py --preset godot` e `check_export.py` | GLB per Godot, poi lo rilegge e lo confronta con la sorgente (triangoli, materiali, dimensioni) |
| 10 | Controllo visivo | `blender/review_render.py` | Render 3/4 e laterale, clay e colore, con la luce standard dello studio |

## 3. Come si lancia

Prepara una cartella di input con, per ogni creatura, il GLB grezzo e un file `<id>.toml`. L'esempio commentato è `tools/creature_pipeline/examples/bonnacon/bonnacon.toml`.

```toml
id = "bonnacon"
name = "Bonnacon"
glb = "bonnacon.glb"
height_m = 1.8                 # dalla scheda del bestiario
height_mode = "withers"        # withers (quadrupedi) | total (bipedi, volanti, serpenti)
facing = "auto"                # auto | -Y | +Y | -X | +X
target_tris = 26000
bake_res = 2048
touchups = []                  # [{ script = "...", object = "nome_atteso" }]
```

Poi, dalla radice del repo:

```powershell
uv run python tools/creature_pipeline/creature_pipeline.py C:\percorso\cartella_input --jobs 2
```

| Opzione | Effetto |
|---|---|
| `--out <cartella>` | dove scrivere le creature (default `assets/art/creatures/<id>/`) |
| `--jobs N` | creature in parallelo (default 2, massimo consigliato 3 con 16 GB di RAM) |
| `--only id1 id2` | solo alcune creature della cartella |
| `--no-gpu` | bake solo su CPU |
| `--keep-work` | tiene i `.blend` intermedi in `<id>/_work/` |

Per ogni creatura la pipeline scrive:

- `<id>.blend` e `<id>.glb`;
- `textures/T_<Nome>_{N,BC,R}.png`;
- `review/` con i 4 render di controllo;
- `pipeline_log.txt`, il log completo di ogni processo Blender;
- `pipeline_report.json`, con tempi per passo, esito QA ed export, triangoli e dimensioni.

Il riepilogo di tutte le creature è in `creature_pipeline_summary.md` (e `.json`) nella cartella di output.

Se un passo fallisce, quella creatura si ferma, le altre vanno avanti e i file intermedi restano in `_work/` per capire cosa è successo.

## 4. Tempi e prova sul Bonnacon

Prova sul Bonnacon in corso (2 varianti in parallelo, con e senza ritocchi): i tempi e il confronto con la versione B manuale verranno aggiunti qui. Stima dal lavoro manuale: 15-20 minuti di Blender a creatura, quasi tutti automatici.

## 5. Limiti

- **Orientamento automatico.** `facing = "auto"` sceglie come testa l'estremità più voluminosa dell'asse lungo. Funziona su quadrupedi con testa, criniera o corna importanti. Su creature con code enormi, serpenti o uccelli ad ali aperte può sbagliare: guarda i render di `review/` e, se serve, imposta `facing` a mano.
- **Garrese.** È il punto alto del dorso nel tratto anteriore del tronco. Se criniera, piume o creste lo alzano, va usato `withers_exclude_bright_pct` (esclude i vertici più chiari). Per bipedi e volanti va usato `height_mode = "total"`.
- **Topologia.** Il Decimate dà una topologia a triangoli adatta a creature statiche o con animazioni semplici. Per creature con molte deformazioni (bocca che si apre, ali) serve una retopologia a quad. Quadriflow non regge mesh così dense, quindi va fatta a mano in Blender o con un tool dedicato.
- **Ritocchi.** Sono script specifici per creatura e con soglie legate al colore e alla posizione. Si riusano solo su creature molto simili.
- **Rig e animazioni.** Non sono nella pipeline.
- **Memoria.** Ogni istanza di Blender con una high poly da 200 mila triangoli e un bake a 2048 usa 2-3 GB di RAM. Con 16 GB, 3 job in parallelo sono il massimo; la GPU da 6 GB ne regge uno alla volta.
