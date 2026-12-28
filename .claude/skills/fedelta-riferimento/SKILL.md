---
name: fedelta-riferimento
description: >
  Porta una creatura, un personaggio o un prop 3D il più vicino possibile al suo concept Higgsfield: tavola multivista,
  base Hunyuan 3.1 Pro da più viste, proiezione del concept sulla texture in Blender, pelo e barbe in geometria, resa
  colore neutra e confronto numerico dei colori. Usala per ogni nuova base image-to-3D e quando un modello "non somiglia"
  al concept, ha colori lavati o luci posticce. Non per scrivere il prompt da zero (`design/art/guida-prompt-higgsfield.md`)
  né per la parte meccanica della pipeline (`docs/tools/creature-pipeline.md`).
---

# Fedeltà al riferimento Higgsfield

> **Dal 27-28/12/2026:** la base 3D si genera con Meshy per la forma e Tripo per la pelle (D-083), il modello delle tavole si sceglie secondo D-085 e non si disegna nessun contorno (D-078). I passi qui sotto con Hunyuan e Seedream restano come esperienza sulle creature già fatte.

Metodo approvato da Valerio il 21/12/2026 ("ok procedi") dopo la ricerca in `docs/tools/strumenti-fedelta-3d.md`.
Si aggiunge alla pipeline creature (`docs/tools/creature-pipeline.md`) e allo standard
(`design/art/standard-qualita-creature-3d.md`), non li sostituisce.

Perché serve: con un solo riferimento in 3/4 il modello inventa retro e fianchi; la texture generata contiene le luci e
le ombre del concept e Blender ci aggiunge sopra la sua luce; barbe, pelo e rametti diventano colore sulla pelle.

## Procedura

### 1. Tavola multivista (Higgsfield, 1,5 crediti)

- Modello "Creatura per il 3D, multivista" in `design/art/guida-prompt-higgsfield.md` §7, con `seedream_5_5`, 16:9, 2K.
- Prompt dalla scheda del bestiario, come sempre (regola Higgsfield di `CLAUDE.md`). Il concept approvato in
  `assets/art/concept/` va passato come `image_references`, così la tavola resta la stessa creatura.
- Controlla il risultato: quattro figure intere separate da spazio vuoto, stessa altezza, posa neutra identica, arti
  staccati, nessuna ombra portata, niente fumo, anelli o particelle. Se una vista è sbagliata, un solo ritocco con la
  tavola come riferimento; poi si segnala.
- **Volto libero (regola di Valerio, 21/12/2026).** Il prompt contiene la clausola `FACE CLEAR` del modello in
  §7 della guida: fronte, occhi, naso, guance e bocca liberi in ogni vista, capelli in poche ciocche spesse che partono
  sopra l'attaccatura e cadono dietro le orecchie o ai lati, nessuna ciocca sottile, frangia o ricciolo davanti alla
  pelle, sopracciglia come due masse morbide, barba che parte sotto gli zigomi. Dopo il ritaglio (passo 2) guarda i
  primi piani della testa:

  ```bash
  python scripts/face_clear_check.py viste/<id>/front.png viste/<id>/left.png viste/<id>/back.png viste/<id>/right.png \
    --out production/qa/evidence/creature-pipeline/<id>/volto_viste.jpg [--head 0.2]
  ```

  Se una ciocca attraversa il volto in una qualsiasi vista, un ritocco della tavola (tavola come riferimento, richiesta
  esplicita di spostare quella ciocca) prima della base 3D: 2,5 crediti contro i 22 della base e le ore di Blender.
  Lo script stampa `NON VALUTATO` ed esce con codice 2 se non trova una sagoma: allora il controllo non è fatto.
  Perché: Hunyuan rifà le ciocche sottili davanti al viso come nastri staccati dalla pelle, la proiezione del passo 5
  li colora come la pelle che hanno davanti e dalla camera di gioco, che guarda dall'alto e di lato, sembrano un velo
  trasparente sul volto (basajaun e homo salvadego, PR 263).
- Registra la tavola in `assets/ai-generated/AI_ASSET_LOG.md` con il prompt completo.

### 2. Ritaglio delle viste (locale, gratis)

```bash
python scripts/split_views.py tavola.png --out viste/<id> --names front,left,back,right --size 2048
```

Lo script trova le figure, le centra in quadrati sul colore del fondo e scrive `<vista>.png` (per Higgsfield),
`<vista>_rgba.png` (sagoma in alfa, per la proiezione) e `views.json`. Leggi le osservazioni che stampa: se la
differenza di altezza tra le figure supera il 3%, la tavola non è ortografica e la proiezione andrà fuori registro.
Se la sagoma ha buchi (colori della creatura vicini al fondo), alza `--close` o abbassa `--thr`.
L'alfa esce stretta di 5 px (`--erode`): il bordo antialias porta il grigio del fondo sui ciuffi.
Se le viste sono file separati e non una tavola, affiancale prima in un'unica immagine sullo stesso fondo
(basajaun, 21/12: quattro JPEG 1760x2352 affiancati con Pillow). Attenzione ai nomi: in una vista "profilo destro"
il personaggio guarda a sinistra, quindi la camera sta alla sua sinistra (+X) ed è la vista `left` dello script.

### 3. Base 3D (Higgsfield, 22 crediti con 4 viste)

- `generate_3d` con `model: "hunyuan3d_v3_1_image_to_3d"`, `face_count: 500000`, `enable_pbr: true`,
  `generate_type: "Normal"`, e in `medias` le viste caricate con `media_upload` nell'ordine front, back, left, right,
  ruolo `image_references`. I campi di un altro provider vengono scartati senza errore: usa esattamente questi.
- Costo: 22 crediti con 4 viste a 500k facce e PBR (job 2c3c431b del basajaun), 17 con una o due viste; le viste in più costano. Preventivo prima (`get_cost: true`), registro dopo, GLB grezzo fuori dal repo come da pipeline.
- **Boss e creature di punta:** `hyper3d_rodin_v2_5_image_to_3d` con `tier: "Gen-2.5-High"`, `material: "PBR"`,
  `quality_mesh_option: "500K Triangle"`, `high_pack: true` (38 crediti, texture 4K senza luce cotta).
- Regola del piano consumi: nessuna nuova base finché più di 2 aspettano Blender.

### 3b. Controllo del volto sulla base (locale, gratis)

Subito dopo la base e prima della proiezione:

```bash
python scripts/glb_face_preview.py base.glb --out production/qa/evidence/creature-pipeline/<id>/volto_base.jpg \
  [--bot 0.8 --top 1.0]
```

Quattro primi piani della sola texture (fronte, 3/4, lato e dall'alto a 30°, l'angolo della camera di gioco), senza
Blender né GPU. Cerca nastri o ciocche staccati davanti a occhi, naso, fronte e guance. Se ci sono, in Blender si tolgono
dalla mesh (facce connesse che stanno davanti al volto, verifica dopo con la stessa anteprima) e i bordi dei capelli
rimasti prendono il colore dei capelli, mai quello della pelle; poi si proietta. Con `NON VALUTATO` (codice 2: puntatore
LFS, fascia vuota) il controllo non è fatto: correggi l'ingresso e rilancia.

**Testa dritta (regola emersa sul Basajaun, 21/12/2026).** Nella stessa anteprima guarda anche la geometria: naso e
occhi modellati devono stare al centro della vista di fronte. Se la testa della base è girata rispetto al corpo (sul
Basajaun di circa 35°), proiettare la vista frontale del concept dritta sposta il viso dipinto di lato: naso dipinto
sulla guancia, capelli dipinti su mezzo viso. Misura l'angolo (la direzione fronte-naso rispetto all'asse del corpo) e
proietta la vista frontale lungo la direzione vera del viso, o rigenera la base se la testa è troppo girata. Annota
l'angolo misurato nel README della creatura.

### 4. Pipeline Blender

`creature_pipeline.py` come sempre (prep, decimate, UV con la testa più densa, bake 4K, QA, export), poi
`face_pass.py` per gli occhi.

- **Orientamento:** la base Hunyuan può guardare di sbieco (basajaun: 36° a destra della vista di fronte) e il prep
  corregge solo a passi di 90°. Confronta un render ortografico di fronte (`render_views.py`) con la vista prima della
  proiezione e, se serve, ruota con il ritocco `tools/creature_pipeline/blender/rotate_z.py --deg N` nella toml.

### 5. Proiezione del concept sulla texture

> **Volto dalla base (regola di Valerio, 21/12/2026, vince su tutto il passo 5 e sul 7b).** Sulla testa di creature e
> personaggi non si proietta il concept e non si ridipinge nulla: il volto resta la texture della base Higgsfield così
> com'è. La proiezione e le ridipinture sul volto lasciano bordi, aloni e occhi doppi dove il disegno non coincide con la
> forma (Makara, Rusalka, Basajaun, Homo salvadego, Wren: E-22 in `docs/ERRORI.md`). Si proietta, se serve, solo sul
> corpo: dopo la proiezione i texel della testa tornano alla base color originale (maschera della testa nella UV), e se il
> passaggio lascia un bordo visibile sul collo non si proietta affatto. Se il primo piano della base mostra un alone, ciocche
> sul viso o occhi sbagliati, **si rigenera** (tavola corretta e nuova base, o il solo pezzo), non si ritocca. Blender
> serve solo per ritocchi che non lasciano bordi: LOD, pulizia della geometria, resa colore uniforme su
> tutto il modello. Controllo con primi piani in tre passaggi: base (`glb_face_preview.py`), Blender (`render_views.py`),
> Godot (scatti in gioco), tutti prima del merge.

```bash
blender -b assets/art/creatures/<id>/<id>.blend -P .claude/skills/fedelta-riferimento/scripts/project_reference.py -- \
  --object <Oggetto> --views viste/<id> --out assets/art/creatures/<id>/textures/T_<Nome>_BC.png --res 4096 --apply --save
```

- Ogni vista ortografica viene proiettata solo sulle superfici che la guardano e che vede davvero (dal 21/12 per texel,
  con un bake della luce diretta di un sole nella direzione della vista; `--vis vertex` torna al ray cast per vertice), con un
  passaggio morbido tra le viste. Dove nessuna vista arriva (sommità della testa, pancia, interno delle zampe) resta la
  base color cotta da Hunyuan.
- Controlla `<out>_coverage.png`: bianco = colore dal concept, nero = colore originale. Le zone grigie di passaggio e
  le nere visibili in gioco si ritoccano a mano (ArmorPaint o Krita), mai con rumore o macchie.
- `--mix 0.7` se il concept ha ombre dipinte troppo forti; `--mirror-side` se la tavola ha un solo fianco.
- **Fianchi in 3/4.** Le tavole di Seedream disegnano spesso i "profili" a 3/4: proiettati a ±90° vengono in
  registro solo sul fianco e sbavano davanti. Procedura usata sul basajaun (21/12), in due passate:
  1. solo `left` e `right` (cartella con quelle due viste) → base intermedia, senza `--apply`;
  2. solo `front` e `back`, con `--base` = la base intermedia, `--apply --save`.
  Fronte e retro restano nitidi, i fianchi prendono il colore dei profili invece del verde della base Hunyuan.
  `--power 2` in entrambe. `--az left=65` (azimut reale) è disponibile ma sul basajaun non ha registrato meglio.
  Con profili veri a 90° (kelpie e anguana, tavole 4K) basta una passata con le quattro viste, `--power 3`.
- **Guardia** (`scripts/guard_projection.py`, fuori da Blender): ciocche, nastri e frange della mesh che pendono dove
  la vista dipinge altro prendono il colore sbagliato. `--schiarite 10 --blur 1.5 --base <bake di Hunyuan>` riporta la
  base solo dove questa è scura (capelli, alghe) e la proiezione più chiara e meno satura. Il modo generale
  (`--soglia`, ΔE00) sul kelpie e sull'anguana peggiorava il volto: la base Hunyuan ha un viso meno nitido. `--fondo`
  riempie i texel color fondo dai vicini, ma **non** su creature grigie come il fondo (sul kelpie ha rovinato il muso).
- **Roughness:** controlla la mappa R di Hunyuan. Su kelpie e anguana era quasi a 0: tutto lucido come plastica, e i
  riflessi del cielo sulle ciocche sembravano striature grigie (prova: render con roughness 1, spariscono). Rimappa con
  un pavimento (0,5 alghe bagnate, 0,6 capelli e stoffa) prima dei render e dell'export.
- **Viste dall'alto** (creature basse e piatte, es. cuero: tavola a 25° sopra l'orizzonte): `--elev 25` alza tutte
  le camere di proiezione; lo stesso `--elev` va dato a `render_views.py` per il confronto. Le viste di Seedream non
  sono coerenti tra loro in elevazione (sul cuero la sagoma di fronte vuole ~31°, i fianchi ~25°): resta il valore
  del prompt. Con motivi netti (macchie del mantello) `--power 8` dà bordi più puliti di `--power 3`.
- Prova senza crediti: `blender -b -P scripts/prova_andata_ritorno.py -- cartella` (21/12/2026: errore medio 1,5 su
  255 sui texel coperti; immagine in `production/qa/evidence/fedelta-riferimento/prova-andata-ritorno.jpg`).

### 6. Colore senza velature

Se dopo la proiezione i colori restano lavati o con ombre dipinte (succede quando il concept ha una luce marcata):
`meshy_v7_retexture` con `image_style_url` = vista frontale, `enable_original_uv: true`, `enable_pbr: true`,
`texture_resolution: "4k"` (9,5 crediti), poi di nuovo il passo 5 con `--mix` più basso. Solo se serve.

### 7. Barbe, capelli, pelo, rametti

Quello che nel concept è fatto di ciocche o filamenti si rifà in geometria, non resta dipinto:

- barba, capelli, criniere, ciuffi: curve hair di Blender convertite in hair card (skill `blender-hair-grooming`,
  setup gratuito "Hair Cards from Curves" di Daniel Bystedt), texture delle ciocche dal colore proiettato;
- pelo corto e fitto: shell fur in Godot (da verificare l'addon su Godot 4.7 prima di adottarlo);
- rametti, foglie, corna sottili: parti separate (a mano o con `tripo_segment`) rifatte come mesh o card.
- nessuna card o ciocca davanti al volto: barba e capelli si fermano ai bordi del viso come nel concept; una card che
  passa sopra la pelle prende il colore dei capelli dalla radice, non quello proiettato sotto di lei.

### 7b. Occhi e parti staccabili

- Occhi modellati a parte solo se coincidono esattamente con quelli dipinti della base (posizione, misura, direzione);
  altrimenti restano quelli della base. Mai un occhio modellato sopra un occhio dipinto diverso, mai una ridipintura
  dell'orbita.

- Due occhi frontali: `tools/creature_pipeline/face_pass.py` o direttamente `blender/face_eyes.py --eyes "x,z;x,z"`
  (posizioni lette sulla vista di fronte nella stessa inquadratura di `render_views.py`). Se la sclera chiara sporge
  dalla palpebra, `--eye-depth 1.4` e `--eye-r` più piccolo.
- Più di due occhi, o occhi sul dorso: script per creatura (esempio `assets/art/creatures/cuero/scripts/01_occhi_dorso.py`):
  i bulbi che Hunyuan ha già modellato si trovano dai texel del colore degli occhi nella base color cotta, e sopra
  ognuno va una sfera pulita con UV scalata sulla calotta che sporge (iride, bordo, palpebra sul bordo visibile, non
  sull'equatore). Non togliere le facce dei bulbi Hunyuan: si aprono buchi.
- Armi fuse alla mano (clava dell'homo salvadego): una scatola sotto il pugno, il pezzo connesso più grande, copia dei
  dati della mesh ridotta a quelle facce (stessi attributi, quindi nessuna variante di materiale nel glTF), figlia del
  corpo. Esempio `assets/art/creatures/homo_salvadego/scripts/01_clava_separata.py`. `style_c_render.py` dà alle parti
  col materiale del corpo la stessa resa e lo stesso contorno.

### 8. Luce e resa colore in Blender

- Per i render di confronto con il concept usa la vista colore `Khronos PBR Neutral` (Blender 5.3 la ha): lascia la
  base color com'è. AgX e il look a contrasto alto cambiano saturazione e luminosità.
- Ricostruisci la luce dal concept (direzione del sole, colore della luce chiave e delle ombre) con
  `blender-lighting-lookdev`, invece della luce standard uguale per tutte. I render in stile c di `style_c_render.py`
  restano quelli approvati (resa `viva`) per la presentazione.

### 9. Confronto numerico e primi piani

```bash
python scripts/color_check.py --ref viste/<id>/front.png --render review/<id>_front_neutra.png \
  --zone volto=... --zone pelo=... --zone vestito=... --out production/qa/evidence/creature-pipeline/<id>/colori.md
```

Render ortografici con la stessa inquadratura delle viste (stessa bounding box e margine 4%) e vista colore
neutra: `blender -b <id>.blend -P scripts/render_views.py -- --object <Oggetto> --out cartella [--res 2048]`
(scrive front, left, back, right su grigio; `--extra` per card e parti separate). Le viste Seedream hanno luce
piatta: `--key 0.9 --world 0.95` porta il render alla loro luminosità (con 1,2 e 1,0 era 4-6 L* più chiaro). Se una zona cade sul fondo nel
render (la geometria della base non coincide), dalla con `--render-zone` alle coordinate del render. Lo script stampa ΔE00, ΔL* e ΔC* per zona: la soglia sta nello standard (§2). Poi i primi piani dello
standard §4, affiancati al concept.

## Consegna

- Tavola multivista e viste in `assets/art/concept/creatures/<id>/` (JPEG 88-90), registro aggiornato.
- Texture proiettata, mappa di copertura, tabella `colori.md` e primi piani concept contro render nella cartella di
  evidenza della creatura.
- Nel README della creatura: crediti spesi, viste usate, zone ritoccate a mano, tratti che non sono riusciti.

### Cosa va su GitHub (regola di Valerio, 21/12/2026)

Lo spazio Git LFS è limitato: su GitHub va solo ciò che serve al gioco e a rifare il lavoro, il resto resta sul disco del PC.

| Su GitHub | Solo sul PC (`_work/` o archivio locale) |
| --- | --- |
| GLB finale (texture 4K incorporate) e LOD1/LOD2 con texture a 2K e 1K | File `.blend` (si rigenerano dagli script e dal toml) |
| README della creatura, `pipeline_report`, toml di esempio | PNG delle texture separate (sono già dentro il GLB) |
| Script di ritocco (`scripts/*.py`) | Basi Hunyuan grezze, render intermedi, cartelle `work/` |
| Tavola multivista e viste JPEG, evidenze JPEG (primi piani, confronti) sotto 2 MB | Render PNG a piena risoluzione, doppioni di prova |

Ogni GLB porta dentro le sue texture: un LOD con le 4K pesa quanto il LOD0. `scripts/` della pipeline non le riduce ancora,
quindi riesporta LOD1 e LOD2 con le immagini ridotte (import glTF, `image.scale`, `image.pack`, export GLB) e controlla che
triangoli, nomi e materiale restino uguali.

Prima del commit: `git diff --cached --stat` e `du -ch` sui file LFS. Se il push supera circa 150 MB per creatura, qualcosa
di intermedio è entrato: toglilo dal commit e lascialo sul PC. Non cancellare i file locali finché il GLB non è su `main`.

## Script

| Script | Dove gira | Cosa fa |
| --- | --- | --- |
| `scripts/split_views.py` | Python 3 con numpy e Pillow | Ritaglia la tavola in viste quadrate con sagoma in alfa |
| `scripts/project_reference.py` | Blender 5.3 (headless o MCP) | Proietta le viste sulla UV della creatura e cuoce la base color e la copertura |
| `scripts/render_views.py` | Blender 5.3 | Render ortografici in luce neutra con l'inquadratura delle viste, per il confronto |
| `scripts/guard_projection.py` | Python 3 con numpy e Pillow | Riporta la base Hunyuan dove la proiezione dipinge il materiale sbagliato |
| `scripts/color_check.py` | Python 3 con numpy e Pillow | Confronta i colori di render e concept zona per zona (CIEDE2000) |
| `scripts/prova_andata_ritorno.py` | Blender 5.3 | Verifica gli altri due su un oggetto di colore noto |
| `scripts/face_clear_check.py` | Python 3 con numpy e Pillow | Primi piani della testa dalle viste, per il volto libero prima della base |
| `scripts/glb_face_preview.py` | Python 3 con trimesh, numpy e Pillow | Primi piani della texture di una base GLB da quattro angoli, camera di gioco compresa |
| `scripts/fix_roughness.py` | Python 3 con numpy e Pillow | Rialza la roughness quasi a 0 delle basi Hunyuan con un pavimento, anche per zona |

Gli script emettono osservazioni, non verdetti (regola dei helper in `CLAUDE.md`).
