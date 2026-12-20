# Bonnacon: confronto di due workflow 3D e prova di 4 stili

Data: 2026-12-20. Lavoro eseguito su Blender 5.3 nel PC di sviluppo, in modalità **headless** (`blender -b`), tranne il controllo finale del GLB fatto **via MCP** (Blender MCP, porta 9876).

## Fonti (fuori dal repo)

| Cosa | URL |
|---|---|
| Immagine di riferimento (Higgsfield) | https://d8j0ntlcm91z4.cloudfront.net/user_3Fu1G9MEjO0K7LUsw5kNmZDb0eA/hf_20261220_190125_e605c088-cb34-406f-9ba9-d3b40e585997.png |
| GLB grezzo Hunyuan 3D v3 (198.510 triangoli, 47 MB, 19 crediti) | https://d8j0ntlcm91z4.cloudfront.net/user_3Fu1G9MEjO0K7LUsw5kNmZDb0eA/hf_20261220_190219_143f6554-f4b6-4fcd-98ea-bbbb4045da0a.glb |

Il GLB grezzo non è nel repo perché è troppo pesante. Una copia del riferimento è in `riferimento_higgsfield.png`.

## 1. Confronto A e B

- **A, solo Blender.** Calibro la camera sul riferimento, modello l'high poly con SDF guidate da punti di riferimento (corpo, criniera a ciocche, corna a spirale, zoccoli fessi), poi faccio retopologia, UV e bake.
- **B, Hunyuan 3D v3 e rifinitura in Blender.** Importo il GLB, lo porto a 1,8 m al garrese e lo oriento. Lo pulisco in un pezzo unico e ritocco corna (anelli), narici, solchi della criniera e fessura degli zoccoli. Poi lo riduco a 26.000 triangoli, faccio UV e bake di normal e colore dall'high poly.

Le immagini usano la stessa camera e la stessa luce per grezzo, A e B, in vista 3/4 (camera calibrata sul riferimento) e laterale:

- `confronto_A_B.jpg`: la tavola riferimento | A | B.
- `confronto_AB/`: i 12 render singoli, clay e colore.

| | A (solo Blender) | B (Hunyuan + rifinitura) |
|---|---|---|
| Tempo | circa 2 h e 30 min (high poly SDF in più iterazioni, retopologia, bake) | **circa 40 min**, metà dei quali per scrivere gli script, che ora si riusano |
| Triangoli low poly | 24.800 | 26.000 |
| Fedeltà (IoU della silhouette sul riferimento) | 0,716 | **0,891**, uguale al grezzo |
| Topologia (qa_check) | **FAIL**: 263 bordi aperti, 64 lati non-manifold, 10 parti con normali invertite, 3.394 isole UV, copertura UV 17% | **PASS**: 1 parte chiusa, 0 non-manifold, sovrapposizione UV 0,08%, copertura UV 38,5% |
| Crediti Higgsfield | 0 | 19 (generazione 3D) |
| Problemi | Criniera e testa meno fedeli; Quadriflow rifiuta la mesh e il decimate crea molte isole UV | Corna del grezzo lisce (anelli scolpiti); Quadriflow si blocca dopo oltre 15 min, sostituito da Decimate |

**Esito: B è nettamente migliore.** Valerio l'ha scelto come workflow di produzione.

### Skill e script usati per fase

| Fase | Skill del repo (`.claude/skills/`) | Script |
|---|---|---|
| Calibrazione della camera sul riferimento, overlay della silhouette | blender-image-to-3d (metodo di calibrazione e confronto della silhouette); `compose_review` dava IoU costante a causa dello sfondo grigio, quindi ho scritto un calibratore IoU apposito | script di lavoro `calib.py`, `overlay.py` (fuori dal repo) |
| High poly A | blender-sculpting (`sculpt_ops`: remesh, smooth, apply) | `scripts/06_sdf_highpoly.py`, `07_build_A.py` |
| Import e preparazione B | blender-core (`run_in_blender.py` come runner) | `scripts/10_B_prep.py` |
| Ritocchi B | blender-sculpting | `scripts/11_B_sculpt_fix.py` |
| Retopologia | blender-retopology-uv (`auto_retopo`: Quadriflow fallito, il decimate con Shrinkwrap sgualciva la mesh, quindi Decimate COLLAPSE senza Shrinkwrap) | `scripts/12_decimate_low.py` |
| UV | blender-retopology-uv (`uv_pack`, smart) | |
| Bake normal, colore e roughness | blender-texture-baking (`bake_maps`, Cycles su CPU, meno di 1 min per mappa) | |
| Materiali | blender-pbr-materials (`build_pbr_material`) | |
| QA | blender-asset-qa (`qa_check`) | |
| Render di confronto | blender-lighting-lookdev (luce standard a 3 punti) | `scripts/09_ab_render.py` |
| Stili | blender-stylized-npr (Shader to RGB, tratteggio in spazio schermo, Freestyle), blender-compositing (Kuwahara, Glare) | `scripts/20_style_tests.py` |
| Export per Godot | blender-export-pipelines (`export_asset --preset godot`, `check_export`: PASS, 26.000 tris, 1 materiale, 3 immagini, dimensioni identiche alla sorgente) | |
| Controllo finale | **Blender MCP**: import del GLB in una scena separata e render del viewport | `mcp_viewport_B_glb.png` |

## 2. I 4 stili sul modello B

Il render 3/4 di ogni stile è in `stili/bonnacon_stile_XX.png` (1200 px, EEVEE). La tavola `stili_2x2.jpg` affianca a ogni concept di `assets/art/concept/style-exploration/` il suo render.

La scena è la stessa per tutti: prato con colline, 14.000 fili d'erba sottili, fiori, monti lungo la direzione di vista e cielo a gradiente con nuvole. Erba e fiori stanno in una collezione esclusa da Freestyle. La creatura usa la sua albedo cotta. Ricavo dall'albedo tre maschere: criniera (G/R alto e non scuro), carbonizzato (molto scuro) e braci (rosso con G/R < 0,1). Sono semplici operazioni sul colore, quindi si rifanno identiche in uno shader di Godot.

| Stile | Fedeltà al concept | Tecniche in Blender | Cosa serve in Godot | Rischi |
|---|---|---|---|---|
| 04 acquerello da fiaba | Media: palette e morbidezza giuste, ma manca la luce calda dorata e il paesaggio è spoglio | Luce quantizzata in 2 toni morbidi (Shader to RGB), ombra fredda violacea, fioriture di colore con noise, grana della carta in spazio schermo, contorno leggero al 50%, Kuwahara nel compositor | Shader spatial con luce a gradini (`light()` personalizzata), texture di carta in screen space, post-process Kuwahara (shader di schermo, costo medio) | Kuwahara costoso a 4K e sfoca i dettagli piccoli; rischio "slavato" a distanza; servono paesaggi dipinti per raggiungere il concept |
| 05 incisione da bestiario antico | Buona sulla creatura (tratteggio a croce, contorno bruno, pergamena); paesaggio molto più povero del concept | Tratteggio a 3 serie in spazio schermo che compare sotto soglie di luce, toni scuri dell'albedo resi col tratteggio, contorno Freestyle bruno, pergamena | Shader con tratteggio in screen space (onde sin su `SCREEN_UV`), contorno con inverted hull o post-process sui bordi di profondità e normali | Tratteggio in screen space "scivola" quando la camera si muove (effetto shower-door); moiré su schermi piccoli; serve un tratteggio stabile in object space o in UV per il gameplay |
| 08 inchiostro vivo | Media-buona: seppia e nero su pergamena, criniera in oro, carbonizzato in nero pieno; le braci d'oro sono poche perché le zone accese nell'albedo sono piccole | Luce disturbata da noise (pennellata) e posterizzata in 4 toni seppia, tratteggio ondulato, criniera dorata e luci in oro, braci emissive con bloom (Glare), contorno spesso | Shader a toni costanti con noise, emissione mascherata e glow dell'ambiente (WorldEnvironment), contorni | Il corpo tende al bianco sotto luce forte (corretto riducendo la luce sulla creatura); le braci vanno dipinte a parte in una mappa di emissione se le vogliamo più evidenti |
| 09 diorama in miniatura | **La più vicina**: argilla dipinta, luce calda, tilt-shift; mancano i dettagli scenici (rocce, alberi, rovine) | Principled con subsurface leggero, saturazione dell'albedo, bump da impronte d'argilla con normal map cotta, AgX Punchy, ray tracing EEVEE, DoF a fuoco cortissimo | Materiale PBR standard (il più semplice da portare), DoF della camera (CameraAttributes), SSAO e SSIL, luce calda | Il DoF forte nasconde il gioco lontano: va dosato in gameplay; il look "giocattolo" dipende molto da scenografia e scala |

**Nota generale.** La creatura è già convincente negli stili 05, 08 e 09. Lo scarto maggiore dai concept sta nel **paesaggio**: qui è procedurale e minimale, mentre i concept hanno valli, rovine, cieli dipinti e personaggi. Per giudicare lo stile serve anche una scena ambientale curata.

## 3. File consegnati

- **Modelli** in `assets/art/creatures/bonnacon/` (LFS):
  - `Bonnacon_B.blend`: modello scelto, 26.000 tris, texture relative.
  - `Bonnacon_B.glb`: preset Godot, verificato con check_export.
  - `Bonnacon_A.blend`: per confronto, QA FAIL.
  - `textures/T_Bonnacon_{A,B}_*.png`
- **Script** in `assets/art/creatures/bonnacon/scripts/`: da `06_*` a `12_*` e `20_style_tests.py`. Uso: `blender -b Bonnacon_B.blend --python 20_style_tests.py -- 04 <cartella> 1200`.
- **Evidenze** in questa cartella: confronti, stili, tavole e screenshot MCP.
