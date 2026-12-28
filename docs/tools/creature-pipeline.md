# Pipeline creature: da Higgsfield a Godot con un comando

> **Dal 21/12/2026** la base si genera con il metodo di fedeltà al riferimento (skill `fedelta-riferimento`): tavola multivista, Hunyuan 3.1 Pro da più viste (`hunyuan3d_v3_1_image_to_3d`, `face_count` 500000, `enable_pbr`, 22 crediti con 4 viste), proiezione del concept sulla texture dopo il passo 11. I punti 1-3 qui sotto descrivono il metodo di prima e restano validi per il resto.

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
| 3 | Low poly | `blender/decimate.py` | Decimate (collasso) al budget di triangoli (default 90.000), senza Shrinkwrap; zone protette (`protect_top_frac`, `protect_boxes`) piu' dense |
| 4 | UV | `blender/face_uv.py` (con `head_density` 0 o 1: skill **blender-retopology-uv**, `uv_pack.py`) | Smart UV di testa e corpo a parte, isole della testa ingrandite a `head_density` volte i texel del corpo (default 3,5), pack con margine di 8 px |
| 5 | Bake | skill **blender-texture-baking**, `bake_maps.py` | Normal, colore, roughness e AO dalla high poly grezza (circa 200k facce), a 4096 px. La GPU va a un solo job alla volta, gli altri usano la CPU |
| 6 | Materiale | skill **blender-pbr-materials**, `build_pbr_material.py` | Materiale PBR dalle texture cotte |
| 7 | Consegna | `blender/finalize.py` | `<id>.blend` con la sola low poly e percorsi relativi |
| 8 | QA | skill **blender-asset-qa**, `qa_check.py` (profilo game) | Normali, parti staccate, non-manifold, UV, scala, materiali |
| 8b | LOD | skill **blender-game-optimization**, `make_lods.py` | `<id>_LOD1` al 50% e `<id>_LOD2` al 20% (`lod_ratios`) |
| 9 | Export | skill **blender-export-pipelines**, `export_asset.py --preset godot` e `check_export.py` | GLB per Godot, poi lo rilegge e lo confronta con la sorgente (triangoli, materiali, dimensioni); `<id>_LOD1.glb` e `<id>_LOD2.glb` |
| 10 | Controllo visivo | `blender/review_render.py` | Render 3/4 e laterale, clay e colore, con la luce standard dello studio |

Dopo la pipeline, per ogni creatura con un volto:

| # | Passo | Script | Cosa fa |
|---|---|---|---|
| 11 | Occhi | `face_pass.py` (usa `blender/face_eyes.py`) | Bulbi `<id>_Occhio_L/_R` con materiale proprio: iride dipinta del colore della scheda (`--iris`), pupilla netta, riflesso, palpebra; niente emissivo salvo scheda. Gruppo `Contorno_spessore` per il contorno sottile sul viso. Riesporta LOD0, LOD1 e LOD2 con gli occhi |
| 12 | Concept sulla texture | `project_reference.py` della skill `fedelta-riferimento` | Proietta le viste della tavola multivista sulla UV e cuoce la base color 4K e la mappa di copertura; poi riesportare LOD0-2 |

### Standard di dettaglio (dal 21/12/2026)

Valerio ha chiesto piu' dettaglio e un contorno meno marcato. Valori di default di `creature_pipeline.py`, da tenere
anche nei TOML:

- **Triangoli:** circa 90.000 a LOD0 per una creatura di taglia umana (`target_tris`); proporzionale per le piu'
  grandi o piccole. LOD1 al 50%, LOD2 al 20%. Densita' piu' alta su volto, mani, piedi e dettagli del costume
  (`protect_top_frac`, `protect_boxes`, `protect_density` 1,4-1,8).
- **Dettaglio dalla base:** normal e AO cotte dalla mesh grezza Higgsfield prima della riduzione, cosi' pieghe,
  cuciture e grana restano dove i poligoni calano.
- **Texture:** 4096 px (`bake_res`); la testa a 3-4 volte i texel del corpo (`head_density` 3,5, `head_frac` la fascia
  della testa, `head_axis` z per i bipedi, y per i quadrupedi a muso basso).
- **UV per le basi image-to-3D** (`uv_tool = "xatlas"`, dal 22/12): sulle mesh ridotte lo smart project crea migliaia di
  schegge e usa poca texture (copertura misurata dalla QA: circa 8% su Jorōgumo e Nue). `blender/uv_xatlas.py` fa isole grandi e
  porta la copertura al 16-18%, cioè il doppio dei texel sul volto. Serve `pip install xatlas scipy` nel Python di Blender.
  È il default: lo smart project **sovrappone anche facce diverse** nella stessa zona di texture (`uv_overlap_pct` della QA
  sopra 0), e il bake di una finisce sull'altra. Sul Basajaun erano macchie scure su una mano, sul naso e sulla veste: sovrapposizione
  1,06% → 0, copertura 7,5% → 24,5% con lo stesso modello. Con mani e pieghe serve anche `bake_extrusion` abbastanza larga
  (0,006 su basi alte circa 1 m).
- **Occhi dal bianco della base** (`blender/occhi_da_maschera.py`, dal 22/12): se le viste caricate hanno le iridi coperte da
  una tinta piatta, la base conserva la forma esatta dell'occhio tra le palpebre. Una maschera sulla UV basta per costruire i due
  occhi a parte (iride, pupilla, bordo, ombra della palpebra, riflessi), con i colori in un `occhi.json`. Il volto non si ridipinge.
- **Ritocchi alla texture in coordinate del modello** (`texel.py`, dal 22/12): dà posizione e normale di ogni texel, riempie lo
  spazio tra le isole (niente puntini neri nei LOD) e porta in registro una vista della tavola con il flusso ottico, per vestiti e
  accessori. Esempi: `assets/art/creatures/leprecauno/scripts/02_colori.py` e `fate/scripts/02_colori.py`.
- **Tasselli di tono diverso** (`tasselli.py`, dal 22/12): piccole isole UV più chiare o più scure dei vicini, visibili come poligoni sulla pelliccia.
  Lo script le riporta al tono medio dei texel vicini nello spazio 3D e tiene la grana: `python tasselli.py modello.glb BC.png uscita.png 6`.
- **Denti, spine e ciocche** (dal 22/12): si riconoscono dalla forma, non dal colore. Le pieghe concave oltre 14 gradi separano ogni dente dal labbro;
  esempi in `assets/art/creatures/mapinguari/scripts/mapinguari_denti.py`.
- **Attaccatura dei capelli** (`attaccatura.py`, dal 22/12): separa pelle e ciocche seguendo le pieghe della forma e ridà a ognuna il suo
  colore. Serve quando il primo piano mostra bordi frastagliati o pezzi di pelle sulle ciocche. Esempio: anguana.
- **Incarnato continuo** (`incarnato.py`, dal 22/12): per i volti umani, dopo `attaccatura.py`. Toglie ombre dipinte, aloni attorno alle
  sopracciglia, chiazze alle tempie e occhiaie, e lascia intatti sopracciglia, ciglia e labbra. Si vede solo nel primo piano: guardarlo
  a 1200 px prima di unire. Esempio: `assets/art/creatures/anguana/scripts/volto.json`.
- **Teste montate su un corpo** (dal 22/12): se una parte è specchiata, le facce si girano verso l'esterno e le normali personalizzate si
  tolgono, altrimenti la luce cade al contrario. Esempio in `assets/art/creatures/orochi/scripts/orochi_normali.py`.
- **Confronto con la tavola:** render con `--fronte` e soggetto ritagliato alla stessa altezza della vista della tavola, poi i due primi piani.
- **Resti dell'occhio dipinto** (`orlo_occhio.py`, dal 22/12): attorno alla calotta di `occhi_calotta.py` le schegge dell'occhio della base
  diventano la rima scura della palpebra. Solo per musi scuri; negli altri casi, volpe compresa, si usa `palpebre.py`. Controllare sempre
  l'angolo interno dell'occhio di tre quarti, dove i resti si vedono di più.
- **Triangoli piegati dopo la riduzione** (`pieghe.py`, dal 22/12): segni scuri piccoli sulla pelle liscia sono spesso triangoli
  rovesciati, non difetti della texture. `python pieghe.py modello.glb uscita.glb` li distende senza toccare UV e texture; si passa su
  tutti i LOD, poi si ripete la QA. Per rifare liscia una zona intera, esempio in `fate/scripts/01b_chignon.py`.
- **Dettaglio della tavola sui vestiti** (`tavola.py`, dal 22/12): porta stoffe, legno, vimini e foglie dalla tavola alla texture cotta,
  tenendo la luce della base, e ne ricava il rilievo nella normale. Il volto resta escluso. `giunta()` toglie i gradini di colore orizzontali.
- **Righe sottili della base** (`righe.py`, dal 22/12): le basi lasciano righe orizzontali di puntini, più visibili dopo una deformazione. Lo script le
  trova da solo e le cancella da colore e normali, senza toccare il resto. Da lanciare prima di costruire i LOD.
- **Ali con nervature scritte** (`blender/ali_scritte.py`, dal 22/12): forma, colore e attacco in un `ali.json`; ogni ala è un oggetto a parte.
- **Versioni senza crediti** (`varianti_piccolo_popolo.py`, dal 22/12): da una base pagata si ricava un altro individuo spostando i vertici in modo
  morbido e ricolorando materiale per materiale. UV e triangoli non cambiano, quindi si riusano anche scheletro e pesi.
  Cambiare solo i colori non basta (Valerio, 22/12): due versioni si devono riconoscere dalla sola sagoma. Quindi si cambiano anche volto,
  postura, taglio di barba e vestiti, e si aggiungono accessori propri con `blender/accessori_piccolo_popolo.py` (un oggetto a parte, un atlante).
  Controllo: ogni coppia affiancata a colori e in nero pieno, davanti e di lato.
- **Giunte di colore tra le ciocche** (`tavola.py`, `giunta_vicina()` e `leviga()`, dal 22/12): la prima toglie il gradino ciocca per ciocca, la seconda
  liscia un segno in una zona del volto senza toccare il resto.
- **Volto:** occhi separati con `face_pass.py`; se la base color del viso resta sgranata, ridipingere il volto.
- **Superato da D-078: nessun contorno sui lavori nuovi.** **Contorno** (`style_c_render.py`): filo seppia scuro `#4A3021`, spessore circa 0,3% dell'altezza (prima 1%), sul
  viso 0,3 di quello del corpo.
- **Render:** primi piani del volto (fronte e 3/4, stile c e clay) per ogni creatura.
- **Resa dei render** (`style_c_render.py --resa`, dal 21/12): `viva` e' il default. AO cotta moltiplicata nelle pieghe,
  sole quasi neutro (energia 2,9, #FFF5E6) invece del velo caldo, ombre meno grigie, rim dorato leggero, nessuna
  desaturazione. `--resa spenta` torna alla resa di prima, che Valerio trovava opaca e scura. Confronto:
  `production/qa/evidence/creature-pipeline/squonk-basajaun/colore_prima_dopo.jpg`. Le texture restano con i colori
  pieni del riferimento: in Godot lo shader del libro aggiunge da se' saturazione 1,25.
- **Qualità su tutta la creatura (D-049):** capelli o pelo, corpo, mani e vestiti curati quanto il volto, con primi
  piani dedicati. Checklist parte per parte in [`design/art/standard-qualita-creature-3d.md`](../../design/art/standard-qualita-creature-3d.md).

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

Prova del 20/12/2026 sul PC di sviluppo: i5-11400F (12 thread), 16 GB di RAM, GTX 1660 Super, Blender 5.3.1. Ho lanciato due varianti del Bonnacon in parallelo (`--jobs 2`) sullo stesso GLB grezzo Hunyuan (198.510 triangoli). Le immagini sono in `production/qa/evidence/creature-pipeline/`.

| Passo | Con ritocchi (s) | Senza ritocchi (s) |
|---|---|---|
| 1 Preparazione | 9,0 | 9,0 |
| 2 Ritocchi (`11_B_sculpt_fix.py`) | 8,0 | - |
| 3 Decimate a 26.000 tris | 8,2 | 4,3 |
| 4 UV | 3,5 | 2,7 |
| 5 Bake 2048 (normal, colore, roughness, CPU) | 18,0 | 17,4 |
| 6-7 Materiale e consegna | 4,5 | 6,5 |
| 8-9 QA, export e verifica | 10,8 | 13,4 |
| 10 Render di controllo | 4,9 | 5,7 |
| **Totale per creatura** | **66,9 s** | **58,9 s** |
| **Totale delle due in parallelo** | **1,1 min** | |

Esito: entrambe hanno 26.000 triangoli, QA PASS ed export PASS.

- L'orientamento automatico ha trovato la testa (`-X` nel GLB, girata a -Y).
- La scala è identica alla versione manuale: 2,5948, altezza totale 1,865 m.
- **Confronto con la B fatta a mano (40 min):** la variante con ritocchi è praticamente identica, in colore, clay e vista laterale (`confronto_pipeline_B.jpg`). Quella senza ritocchi differisce solo per le corna più lisce, senza anelli, e per le narici meno scavate.

Tempi realistici per creatura, con il GLB già scaricato:
- circa **1 minuto di macchina** con bake su CPU a 2048;
- più **5-10 minuti di controllo umano**, per guardare i render di `review/` e correggere `facing` o l'altezza se serve;
- più gli eventuali ritocchi scritti per quella creatura.

Con `--jobs 3` una decina di creature richiede circa 5 minuti di macchina. Il limite resta la generazione su Higgsfield e il controllo visivo, non Blender.

**Perché il bake non usa la GPU.** La skill `bake_maps` chiede la GPU (OptiX, poi CUDA), ma Blender 5.3 segnala la GTX 1660 Super con `meets_driver_requirement = False`, sia per OptiX sia per CUDA. Il driver NVIDIA installato è il **512.52** (CUDA 11.6, del 2022): troppo vecchio per i kernel Cycles di Blender 5.x. La skill quindi ripiega da sola sulla CPU, e la pipeline ora lo scrive nel report (`bake_note`).

Per attivare la GPU serve aggiornare il driver NVIDIA a una versione recente (Game Ready o Studio) dal sito NVIDIA o da GeForce Experience. Va fatto a mano da chi usa il PC. Su questi bake a 2048 con 8 campioni il guadagno sarebbe di circa 10-15 s per creatura: utile, non indispensabile. EEVEE (render e prove di stile) usa OpenGL e non dipende da questo.

## 5. Limiti

- **Orientamento automatico.** `facing = "auto"` sceglie come testa l'estremità più voluminosa dell'asse lungo. Funziona su quadrupedi con testa, criniera o corna importanti. Su creature con code enormi, serpenti o uccelli ad ali aperte può sbagliare: guarda i render di `review/` e, se serve, imposta `facing` a mano.
- **Garrese.** È il punto alto del dorso nel tratto anteriore del tronco. Se criniera, piume o creste lo alzano, va usato `withers_exclude_bright_pct` (esclude i vertici più chiari). Per bipedi e volanti va usato `height_mode = "total"`.
- **Topologia.** Il Decimate dà una topologia a triangoli adatta a creature statiche o con animazioni semplici. Per creature con molte deformazioni (bocca che si apre, ali) serve una retopologia a quad. Quadriflow non regge mesh così dense, quindi va fatta a mano in Blender o con un tool dedicato.
- **Ritocchi.** Sono script specifici per creatura e con soglie legate al colore e alla posizione. Si riusano solo su creature molto simili.
- **Rig e animazioni.** Non sono nella pipeline.
- **Memoria.** Ogni istanza di Blender con una high poly da 200 mila triangoli e un bake a 2048 usa 2-3 GB di RAM. Con 16 GB, 3 job in parallelo sono il massimo; la GPU da 6 GB ne regge uno alla volta.

## 6. A creatura finita (regola di Valerio)

Quando una creatura è unita su main, chi l'ha prodotta avvisa la sessione del bestiario (thread "Scrivere il bestiario delle creature") con i percorsi di riferimento, concept in scena, render in stile c e tavola, così le immagini entrano nel documento del bestiario man mano. I prompt completi vanno in `assets/ai-generated/prompts/creature-<nomi>.md`, con il rimando nelle righe di `AI_ASSET_LOG.md`.

Per le creature grandi (boss) la base Higgsfield si genera da un riferimento senza effetti sospesi (fiato, anelli di luce, fumo): l'image-to-3D li trasformerebbe in geometria. Gli effetti si aggiungono in Blender come oggetti separati, che nel gioco possono diventare parti rompibili.

## Metodo fedele: proiezione delle viste (D-051, collaudo sul basajaun, poi kelpie e anguana, 21/12)

Procedura ripetibile dopo la pipeline, con gli script di `.claude/skills/fedelta-riferimento/scripts/`
(dettagli nello SKILL.md della skill; esempio completo in `assets/art/creatures/basajaun/README.md`):

1. **Viste in una tavola.** Se sono file separati, affiancale su un'unica immagine; `split_views.py tavola --out
   viste/<id> --names front,left,back,right` (alfa stretta di 5 px). `left` = camera alla sinistra della creatura (+X):
   è la vista in cui la creatura guarda verso sinistra dell'immagine, anche se il file si chiama "profilo destro".
2. **Orientamento.** Pipeline normale, poi `render_views.py` e confronto della vista di fronte: se la base guarda di
   sbieco, ritocco `blender/rotate_z.py --deg N` nella toml e pipeline da capo (basajaun: 36°).
3. **Proiezione in due passate** se i profili sono 3/4: (a) `project_reference.py` con solo left e right, senza
   `--apply`; (b) con solo front e back, `--base` = risultato di (a), `--power 2 --apply --save`. Controlla la mappa
   `_coverage.png`.
4. **Confronto.** `render_views.py --res 2048` (Khronos PBR Neutral, look None), foglio affiancato con le viste,
   primi piani (volto, barba, mani, piedi), `color_check.py` per zona: ΔE00 ≤ 5.
   Poi `guard_projection.py --schiarite 10 --blur 1.5` (kelpie e anguana, 21/12) e controllo della roughness di
   Hunyuan (quasi a 0 su entrambe: rimappata con un pavimento 0,5-0,62).
5. **Riesporta i LOD** (`export_asset`, `check_export`, `qa_check` su ognuno): i GLB della pipeline hanno ancora la
   base color di Hunyuan.
6. **Hair card:** non automatiche. La prova con `groom.py` (guide su gruppi di vertici, card colorate dalla texture
   sotto: `assets/art/creatures/basajaun/scripts/05_hair_card.py`) dà ciocche che sembrano paglia sopra il pelo già
   dipinto; vanno disegnate a mano o non messe.

### Aggiunte del 21/12 (homo salvadego e cuero)

- `project_reference.py --elev G` e `render_views.py --elev G`: camere di proiezione e di confronto alzate di G gradi,
  per tavole riprese dall'alto (cuero: 25°).
- `style_c_render.py --el34 G`: elevazione della camera 3/4 (default 6,25°; cuero 30°). Le parti staccabili col
  materiale del corpo (clava) prendono resa e contorno del corpo.
- Occhi multipli sui bulbi di Hunyuan e armi staccate dalla mano: vedi SKILL.md della skill `fedelta-riferimento`,
  paragrafo 7b, ed esempi in `assets/art/creatures/cuero/` e `assets/art/creatures/homo_salvadego/`.

## Scheletro per le creature a quattro zampe (21/12/2026)

`blender/rig_quadruped.py` costruisce uno scheletro da gioco sulla mesh finale e la lega. `blender/rig_pose_test.py`
rende le pose di prova. Si eseguono le skill `blender-character-rigging` (`bind_mesh.run`, `rig_check.run`) dentro lo
script.

1. **Punti di riferimento** nel toml `examples/<id>/<id>_rig.toml`, sezione `[rig]`, in frazioni del riquadro della mesh
   (y da 0 al muso, lato -Y, a 1 in fondo; z da 0 a terra a 1 in cima): schiena, collo, punta della testa, coda, e per
   ogni coppia di zampe la posizione y e le altezze dei quattro giunti (spalla o anca, gomito o ginocchio, carpo o garretto,
   nodello).
2. **Zampe dentro il volume**: ogni giunto va al centro della sezione della zampa a quell'altezza, cercato dal basso verso
   l'alto attorno al giunto sotto, così criniere e pancia non lo spostano. Lo scheletro è simmetrico (media delle due
   zampe), perché le animazioni si specchino.
3. **Rollio uniforme**: l'asse X locale di ogni osso è il +X del mondo. Una rotazione positiva attorno a X porta sempre la
   punta in basso o all'indietro: collo +40° abbassa la testa, zampa -30° va avanti.
4. **Pesi**: calore delle ossa con ripiego sul proxy voxel (le mesh di Hunyuan non sono chiuse), i vertici rimasti senza
   peso prendono quelli del vicino, al massimo 4 ossa per vertice. `rig_check` profilo game deve dare PASS.
5. **Controllo**: sovrapposizione dello scheletro su fianco, fronte e alto; pose riposo, passo, testa bassa, impennata,
   curva e coda in Cycles; import in Godot 4.7.2 headless (29 ossa, skin presente, la testa si muove ruotando il collo).

```bash
blender -b -P tools/creature_pipeline/blender/rig_quadruped.py -- --glb assets/art/creatures/kelpie/kelpie.glb \
  --config tools/creature_pipeline/examples/kelpie/kelpie_rig.toml --out kelpie_rig.blend --glb-out kelpie_rigged.glb
blender -b kelpie_rig.blend -P tools/creature_pipeline/blender/rig_pose_test.py -- --out kelpie_pose.jpg
```

**Clip di gioco** (`blender/rig_clips_quadruped.py`, richiesta del CreatureAnimator, PR 292): `Idle`, `Walk`, `Run`
in loop e sul posto, `Attack`, `Hit`, `Yield` una volta sola, a 30 fps, scritte come curve sulle rotazioni (passo
laterale a quattro tempi, galoppo con le coppie sfasate, morso o carica a testa bassa scelti con `[clips] attack`).
Si esportano come azioni nel `<id>_rigged.glb`; in Godot 4.7.2 compaiono con questi nomi nell'AnimationPlayer. Il loop
lo imposta chi le usa (il glTF non lo porta).

Ossa (nomi per Godot): `root`, `hips`, `spine_01..`, `chest`, `neck_01..`, `head`, `tail_01..`, e per ogni zampa
`front|hind_upper|lower|foot|toe.L|.R`. Ogni creatura ha `<id>_rigged.glb` accanto al GLB statico, che resta com'era
finché le scene di Godot non passano alla versione con lo scheletro.

### Creature a catene: Orochi (21/12/2026)

Per creature con più colli o più code, `blender/rig_chains.py` costruisce lo scheletro da un JSON di catene
(`examples/orochi/orochi_chains.json`: corpo, 8 colli con testa, 8 code; 124 ossa). Sull'Orochi, lungo 80 m, il
proxy voxel con 124 ossa supera i 10 GB di memoria e il processo viene ucciso: si usa `--method segments`, che pesa
ogni vertice in base alla distanza dai segmenti delle ossa vicine (1/d^4, solo ossa entro 1,6 volte la più vicina),
poi tre passate di Smooth. Il bind dura 50 secondi; rig_check profilo game PASS, nessun vertice senza pesi.
`blender/rig_clips_chains.py` crea le sei clip: onda laterale lungo le code per Walk e Run, i tre colli più avanti
che mordono in Attack, colli che si afflosciano in Yield. Verifica in Godot 4.7.2: Attack 1,20 s, Hit 0,50 s,
Idle 3,03 s, Run 0,97 s, Walk 1,63 s, Yield 1,50 s.

Limite di quel giro: nella base i colli erano fusi a gruppi di quattro e la pelle fra due colli si stirava. Dal 22/12 ogni collo è una mesh a parte.

**Clip a 60 fps per colli e code (22/12/2026).** `animazione/motore_colli.py` descrive ogni collo da dove va la testa, non osso per osso: la curva
si raddrizza quando la testa si allunga e si piega a S quando si ritrae, sempre con la stessa lunghezza. `animazione/clip_orochi.py` contiene le undici clip.
`esporta_clip.py` e `controlla_clip.py` riconoscono da soli questo scheletro dalle ossa `neck_1_*`. I limiti (strappi, pieghe, colli che si incrociano,
pelle sotto terra) stanno in `motore_colli.LIMITS`. Prima di esportare va guardata la pelle con i colori veri: un errore di lunghezza dei colli non si
vedeva dai numeri, solo dall'immagine.

**Bocca da una base chiusa.** `assets/art/creatures/orochi/scripts/orochi_bocca.py` taglia le labbra e costruisce l'interno. Si può riusare per altri musi chiusi.

## Props ed edifici con la stessa pipeline

La pipeline funziona anche per i props (esempio: `assets/art/3d/environments/landing/`): `height_mode = "total"` con
l'altezza reale, `facing = "-Y"`, `head_density = 1` (niente testa), `min_part_ratio` basso per tenere scale e pezzi
staccati. Per i render `style_c_render.py` ha `--fronte` (render frontale) e `--aspect` (altezza/larghezza, 1,5 per le
torri); `--emit-mask texture` accende la mappa `T_<Nome>_E`.

Dal 21/12: `height_mode = "length"` scala sul lato orizzontale piu' lungo (moli, barche, edifici dati in pianta).
Colori fedeli al concept senza proiezione (tavole di props con una sola vista per oggetto): `tools/environment/render_confronto.py`
(render neutro da azimut ed elevazione dati) e `tools/environment/colore_dal_concept.py` (sposta L*, croma e tinta della
base color finche' la sagoma del render ha il colore medio del soggetto nella tavola). Esempi in
`assets/art/3d/environments/cedar_deep/README.md`.

## Animazioni a 60 fps per i quattro zampe (22/12/2026)

`animazione/` sostituisce `rig_clips_quadruped.py` e `rig_clips_tired.py` per le creature nuove o rifatte. Il movimento si calcola prima in
numpy, si controlla in pochi secondi e solo alla fine si scrive in Blender. Segue `design/art/guida-animazioni.md`. Primo uso: Hodag.

| File | Cosa fa |
| --- | --- |
| `motore.py` | curve morbide, scheletro, zampe piantate con IK a due ossa e tallone che si alza da solo, `Settle` (testa, coda e pancia seguono in ritardo e non entrano nel terreno) |
| `applica_clip.py` | riscrive solo le animazioni di un GLB già finito, senza Blender: pelle, texture e materiali restano identici |
| `clip_quadrupede.py` | `Idle`, `Walk`, `Run`, `Hit`, `Yield`, `Roar`, `TiredIdle`, `TiredWalk` e gli attacchi `cornata`, `spazzata`, `carica` |
| `clip_squonk.py` | esempio di clip di carattere, senza combattimento: `Weep`, `Notice`, `Tremble`, `Melt` con occhi, palpebre, orecchie e mento |
| `clip_tarantasio.py` | Drago basso da 18 m: camminata con l'onda della colonna, mandibola, morsi, coda, fiato, schianto e carica |
| `cerca_galoppo.py` | cerca oscillazione e beccheggio del galoppo in cui le zampe arrivano a terra senza allungarsi; il risultato va in `run_body` |
| `controlla_clip.py` | limiti: 50° in 1/60 s per osso, 0,15 m/s di scivolamento, 0,06 m di errore delle zampe, 0,05 m di corpo nel terreno |
| `parti_rompibili.py` | stacca corna o coda come mesh a parte, con il moncone spezzato sotto (`[[parti]]` nel toml) |
| `esporta_clip.py` | scrive le chiavi ed esporta `<id>_rigged.glb` e `<id>_tired.glb`; `--pose clip:secondi` salva una posa ferma per guardare la pelle |

```bash
cd tools/creature_pipeline/animazione
blender -b hodag_rig.blend -P parti_rompibili.py -- --config ../examples/hodag/hodag_rig.toml --out hodag_parti.blend   # facoltativo
blender -b hodag_parti.blend -P esporta_clip.py -- --npz hodag.npz
python controlla_clip.py hodag.npz clip_quadrupede ../examples/hodag/hodag_rig.toml
blender -b hodag_parti.blend -P esporta_clip.py -- --npz hodag.npz --modulo clip_quadrupede \
  --config ../examples/hodag/hodag_rig.toml --out hodag_clip.blend --glb-out hodag_rigged.glb --tired-out hodag_tired.glb
```

**Piedi senza scatti (23/12/2026).** `Fluida`, applicata dopo `Settle`, calcola il tallone su tutta la clip invece che fotogramma per fotogramma
e in volo tiene la zampa piegata. `controlla_clip.py` stampa `scatto_piedi`, il cambio di velocità angolare più brusco tra due fotogrammi.
Nelle rotazioni locali del GLB il picco peggiore è sceso da 33 a 5 gradi nel colpo subito dall'Hodag e da 35 a 3 in quello del Tarantasio.

**Piedi che coprono il terreno in gioco.** `walk_speed` e `run_speed` di `CreatureAnimator` sono metri al secondo **dopo** la scala del modello:
il Kappa aveva i valori prima della scala (0,647) e in corsa pattinava di quasi 2 m/s; la sua `Run` ora copre tre volte il terreno di prima (`raccogli` in `clip_incontri.py`). Il test `test_feet_keep_up_with_the_body` controlla passo e corsa,
anche con la postura incrinata. Il passo sfinito si usa solo fino alla velocità che i suoi passi coprono; oltre parte `TiredRun`.
Un colpo, una botta o la resa sfumano dalla posa in corso in 0,14 s: prima `AnimationPlayer.stop()` cancellava la posa e il corpo saltava in un fotogramma
(`test_creature_transitions.gd`). `turn_radius` è la distanza in metri tra l'asse del corpo e i piedi: chi si gira sul posto cammina invece di ruotare da fermo.

**Il corpo nel gioco, sopra le clip (24/12/2026).** Le clip da sole non bastano: nel gioco il corpo frena, gira, viene colpito. Tre cose lo tengono credibile, per ogni creatura:

- *Peso.* `Creature` porta la velocità verso quella chiesta dal cervello con `speed_up` e `slow_down` (11 e 17 m/s²), e cammina dove guarda: se la meta è alle spalle prima si gira.
- *Piedi a terra.* `CreatureFooting` (modificatore dello scheletro, creato da `CreatureAnimator`) tiene fermo nel mondo il piede che appoggia; se il corpo va troppo lontano il piede fa un passo.
  Cerca anche il terreno sotto ogni piede: su quattro zampe il tronco si inclina con la pendenza, su due si abbassa. Costa 0,06-0,09 ms a creatura e si spegne oltre 45 m dalla telecamera.
  Riconosce le zampe dai nomi delle ossa della pipeline. In una clip il piede d'appoggio deve stare sotto il 3% della lunghezza della gamba, quello in volo sopra il 6%.
- *Colpi ricevuti.* Ferma, la creatura usa la clip `Hit` intera. In corsa, durante un attacco o già colpita, `HitLayer` somma la stessa clip solo dal tronco in su e torce il corpo dalla parte opposta al colpo.
  Il primo fotogramma di `Hit` deve quindi essere la posa di riposo.

*Leshy e Uomo Selvatico* non sono `Creature` (non combattono) ma usano lo stesso `CreatureFooting`: `configure(nodo, scheletro)` accetta qualunque nodo che si muove con l'origine a terra.
Rallentano prima di arrivare e, se qualcosa interrompe il cammino, il passo si spegne in 0,3 s. Prova: `test_walkers_feet.gd`; fotogrammi su 14° in `production/qa/evidence/creature-pipeline/movimenti/leshy-uomo-selvatico-pendenza-2026-12-24.jpg`.

`AttackData.step_in` sono i metri di cui il corpo si butta dentro il colpo (da 0,1 s prima a 0,2 s dopo il contatto), se il bersaglio lascia spazio. L'area di danno arretra della stessa misura: la portata non cambia.

**Misurare i movimenti nel gioco.** `tools/godot/creature_motion_audit.tscn` fa combattere una creatura contro Wren su un piano e stampa, per ogni stato, quanto scivolano i piedi, i cambi di velocità bruschi e i salti di posa:
`godot --headless --fixed-fps 60 --path . res://tools/godot/creature_motion_audit.tscn -- creatura=hodag` (`piedi=no` per il confronto, `pendenza=14` per una discesa; con `--write-movie` e `vista=lato` si guarda).
Fotogrammi prima, dopo e nello Stillmere: `production/qa/evidence/creature-pipeline/movimenti/peso-e-piedi-2026-12-24.jpg`.
Tempo passato a scivolare, prima e dopo: Hodag 51% e 0%, Kappa 55% e 8%, Ḫumbaba 57% e 3%, Tarantasio 46% e 7%, Mapinguari 47% e 4%, Sasabonsam a terra 38% e 0%.

**Inseguire da sfiniti (`TiredRun`).** Con la postura incrinata una creatura insegue al 65% della corsa. Hodag, Tarantasio, Kappa e Ḫumbaba hanno per questo una
corsa trascinata: corpo basso, testa che cade sul lato sano, appoggi più lunghi. `tired_run_speed` del `CreatureAnimator` è la velocità in m/s, dopo la scala, a cui i piedi non
scivolano (3,18 / 3,77 / 2,07 / 3,85). Senza clip o senza valore resta l'andatura normale. Le pose vengono da `tired_run` (`clip_quadrupede.py`, `clip_tarantasio.py`) e da
`marcia_*(corsa=True, stanco=True)` (`clip_incontri.py`); `applica_clip.py --aggiungi TiredRun` la aggiunge a un GLB finito. Prova: `test_a_worn_out_chase_limps`.

**Guardare un duello a velocità normale.** `tools/film/combattimento_creature.tscn` mette Wren contro l'Hodag o il Tarantasio nello Stillmere, visti di lato (`vista=gioco` per la telecamera del gioco):
`godot --path . --write-movie OUT.avi --fixed-fps 60 --resolution 1920x1080 res://tools/film/combattimento_creature.tscn -- creatura=hodag` (o `creatura=tarantasio`).
Senza `--write-movie` stampa il registro di clip, attacchi e colpi. Le forzature (fase, postura, resa) sono scritte in testa allo script.

**Quale attacco viene dopo.** `AttackSelector.next` non ripete la stessa mossa finché un'altra arriva a Wren. Con probabilità `CreatureData.follow_chance` (0,65) segue la catena
del design (colonna "Poi" degli incontri, campo `follow_ups` di `AttackData`), altrimenti pesca fra le mosse a portata, le più forti più spesso. Un attacco nuovo va aggiunto alle catene.
Prova: `test_attack_variety.gd`.

**Zampe corte e pose basse.** `Settle(..., arm=(davanti, dietro))` cambia il braccio con cui testa e coda reagiscono, per i corpi piccoli.

**Una clip per attacco.** In `[clips.attacchi.<movimento>]` si scrivono il nome, uguale ad `AttackData.id`, e i tempi di anticipazione, colpo e
recupero, uguali a quelli dell'attacco. `CreatureAnimator` usa quella clip se c'è, altrimenti `Attack`. `Roar` parte con il muggito.
Le velocità naturali del passo e della corsa, stampate dai controlli, moltiplicate per la scala del modello vanno in `walk_speed` e `run_speed`.

## Clip di stanchezza (22/12/2026)

`blender/rig_clips_tired.py` crea TiredIdle e TiredWalk per uno scheletro a quattro zampe (postura incrinata del
combattimento) e le esporta in un GLB senza mesh né texture, che il `CreatureAnimator` carica da `tired_clips`.
Va eseguito su ogni creatura: le rotazioni dipendono dalla posa di riposo del suo scheletro. Funziona anche con il
modulo `bpy` di PyPI.

```bash
blender -b -P tools/creature_pipeline/blender/rig_clips_tired.py -- --rigged assets/art/creatures/kelpie/kelpie_rigged.glb \
  --config tools/creature_pipeline/examples/kelpie/kelpie_rig.toml --out assets/art/creatures/kelpie/kelpie_tired.glb
```

## Scheletro e clip del piccolo popolo (22/12/2026)

I dieci leprecauni e fate hanno `<id>_rigged.glb` accanto al GLB statico: scheletro, pezzi molli e clip `Idle`, `Walk`, `Run`,
`Attack`, `Hit`, `Yield` (i nomi del `CreatureAnimator`) più `Talk`, `Bow`, `Point` e, solo per le fate, `Dance`. Nessun credito:
il movimento viene dalle clip di Wren, riadattato a ogni corpo, con gesti propri per carattere.

1. `blender/clip_sorgente.py`: estrae le clip di Wren in un `.npz` neutro (60 fotogrammi al secondo).
2. `blender/rig_piccolo_popolo.py`: scheletro e pesi dai punti in `examples/<id>/<id>_rig.json`. Le versioni ricavate (fiera, cenciaio,
   autunno, ninfea) usano il JSON della loro base con `--base <base>.glb`. Accessori con ossa proprie: tenda, monete, sacco, stracci,
   boccioli. `"braccia": "taglio"` separa le mani saldate al vestito (fata tonda e ninfea).
3. `clip_piccolo_popolo.py` con `movimento.py`: calcola le clip senza Blender. `CARATTERI` tiene postura, passo, ritmo, battito d'ali.
   Barbe, gonne, tende e monete sono molle con urti sul corpo. Stampa scivolamento dei piedi, chiusura dei cicli e scatto massimo.
4. `blender/clip_scrivi.py`: scrive le azioni ed esporta. `alleggerisci_glb.py`: normali e superfici in JPEG 4:4:4 (da 34 a 21 MB circa);
   il GLB statico resta quello senza perdite.

```bash
blender -b -P tools/creature_pipeline/blender/clip_sorgente.py -- assets/art/3d/characters/wren/char_wren_v01.glb wren.npz Idle_Loop Walk_Loop ...
blender -b -P tools/creature_pipeline/blender/rig_piccolo_popolo.py -- fata_tonda.glb tools/creature_pipeline/examples/fata_tonda/fata_tonda_rig.json fata_tonda.blend
python tools/creature_pipeline/clip_piccolo_popolo.py fata_tonda_pesi.npz wren.npz fata_tonda fata_tonda_clip.npz
blender -b -P tools/creature_pipeline/blender/clip_scrivi.py -- fata_tonda.blend fata_tonda_clip.npz fata_tonda_anim.blend fata_tonda_r.glb 1
python tools/creature_pipeline/alleggerisci_glb.py fata_tonda_r.glb fata_tonda_rigged.glb 95 85
```

**Al banco da calzolaio** (solo `leprecauno`, voce `calzolaio` in `CARATTERI`): `Hammer` (ciclo di 4,5 s: sei colpi ogni 0,57 s, poi guarda la suola e
chi ha davanti), `HammerDown` (1,2 s, molla il martello a 0,62 s), `HammerUp` (1,3 s, lo riprende a 0,52 s) e `HammerBow` (saluto breve: l'inchino pieno finirebbe sulla scarpa). Le mani seguono punti fissi in metri
(`BATTE`, `POSATO`, `TESTA`, `PRESA`), gli stessi di `tools/blender/cobbler_kit.py`, che costruisce martello, scarpa sulla forma, pedana e attrezzi
(`assets/art/3d/props/cobbler_kit/cobbler_kit.glb`), e di `src/levels/stillmere/cobbler_at_work.gd`. Chi sposta uno di questi punti li cambia tutti e tre:
`tests/integration/levels/test_cobbler_at_work.gd` controlla che la bocca del martello cada sulla suola.
I colpi cadono su quadri pari: Godot importa le clip a 30 quadri al secondo e un contatto su un quadro dispari resterebbe a mezz'aria.

Valori per `CreatureAnimator` (metri al secondo; `attack_contact` è 0,43 per i leprecauni e 0,45 per le fate):

| Creatura | `walk_speed` | `run_speed` |
| --- | --- | --- |
| `leprecauno` | 0,49 | 1,66 |
| `leprecauno_panciuto` | 0,31 | 1,08 |
| `leprecauno_anziano` | 0,19 | 1,02 |
| `leprecauno_fiera` | 0,39 | 1,84 |
| `leprecauno_cenciaio` | 0,39 | 1,38 |
| `fate` | 0,90 | 3,00 |
| `fata_uomo` | 1,08 | 3,60 |
| `fata_tonda` | 0,82 | 2,74 |
| `fata_uomo_autunno` | 1,02 | 3,41 |
| `fata_tonda_ninfea` | 0,87 | 2,91 |

Le fate volano a circa 0,4 volte la loro altezza da terra: la quota è già nelle clip, il nodo resta al suolo.
Prova: `tests/integration/creatures/test_small_folk_clips.gd` (clip presenti, nessuno scatto fra le mosse, resa riconoscibile).
Limite: la bocca non ha ossa, quindi nel parlato si muovono testa, busto, mani, sguardo, baffi e barba.

## Bocche, clip d'incontro e texture per Godot (22/12/2026)

Kappa e Ḫumbaba sono i primi bipedi rifiniti con bocca vera e un movimento per ogni colpo. Nessun credito.

1. `blender/apri_bocca.py`: taglia la bocca chiusa lungo il solco delle labbra, senza ridipingere il volto, e aggiunge palato, lingua e denti. La linea si misura sulle sezioni (`bocca` nel JSON).
2. `blender/rig_piccolo_popolo.py`: come sopra, più mandibola, lingua e anelli. `leviga_zone` allarga la transizione dei pesi dove una piega si apre molto (inguine del kappa: prima si strappava).
3. `clip_incontri.py`: le clip di kappa e humbaba. Le durate vengono da `src/resources/attacks/<id>.tres`: cambiando un tempo si rigenera la clip.
4. `texture_per_godot.py`: **ultimo passo per ogni creatura**, al posto di `alleggerisci_glb.py`. Raddrizza le normali che puntano dentro la superficie (macchie nere in Godot: 14% della pelle del kappa, 9% di Ḫumbaba) e riempie i bordi delle isole UV.
5. `blender/conca.py` (solo kappa, dopo lo scheletro): toglie l'acqua dipinta e modella la conca vuota; i numeri in `conca.json` sono gli stessi di `kappa_dish.gd`.
6. Import a 60 fotogrammi (`animation/fps=60` nel `.import`): a 30, il valore di partenza di Godot, i colpi veloci perdono metà delle pose.

```bash
blender -b -P tools/creature_pipeline/blender/apri_bocca.py -- kappa.glb tools/creature_pipeline/examples/kappa/kappa_rig.json kappa.blend
blender -b -P tools/creature_pipeline/blender/rig_piccolo_popolo.py -- kappa.blend tools/creature_pipeline/examples/kappa/kappa_rig.json kappa_r.blend
python tools/creature_pipeline/clip_incontri.py kappa_r_pesi.npz wren.npz kappa kappa_clip.npz
blender -b -P tools/creature_pipeline/blender/clip_scrivi.py -- kappa_r.blend kappa_clip.npz kappa_anim.blend kappa_e.glb 1
python tools/creature_pipeline/texture_per_godot.py kappa_e.glb kappa_rigged.glb
```

| Creatura | `walk_speed` | `run_speed` | `tired_stride` | `attack_contact` |
| --- | --- | --- | --- | --- |
| `kappa` | 0,343 | 2,2 | 0,33 | 0,33 |
| `humbaba` (scala 1,556) | 2,76 | 6,71 | 0,51 | 0,38 |

Prova: `tests/integration/creatures/test_refined_bipeds.gd` (clip presenti, durata uguale ai dati, nessuno scatto fra due fotogrammi).
