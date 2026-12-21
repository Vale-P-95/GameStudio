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
- Registra la tavola in `assets/ai-generated/AI_ASSET_LOG.md` con il prompt completo.

### 2. Ritaglio delle viste (locale, gratis)

```bash
python scripts/split_views.py tavola.png --out viste/<id> --names front,left,back,right --size 2048
```

Lo script trova le figure, le centra in quadrati sul colore del fondo e scrive `<vista>.png` (per Higgsfield),
`<vista>_rgba.png` (sagoma in alfa, per la proiezione) e `views.json`. Leggi le osservazioni che stampa: se la
differenza di altezza tra le figure supera il 3%, la tavola non è ortografica e la proiezione andrà fuori registro.
Se la sagoma ha buchi (colori della creatura vicini al fondo), alza `--close` o abbassa `--thr`.

### 3. Base 3D (Higgsfield, 22 crediti con 4 viste)

- `generate_3d` con `model: "hunyuan3d_v3_1_image_to_3d"`, `face_count: 500000`, `enable_pbr: true`,
  `generate_type: "Normal"`, e in `medias` le viste caricate con `media_upload` nell'ordine front, left, back, right,
  ruolo `image_references`. I campi di un altro provider vengono scartati senza errore: usa esattamente questi.
- Costo: 22 crediti con 4 viste a 500k facce e PBR (job 2c3c431b del basajaun), 17 con una o due viste; le viste in più costano. Preventivo prima (`get_cost: true`), registro dopo, GLB grezzo fuori dal repo come da pipeline.
- **Boss e creature di punta:** `hyper3d_rodin_v2_5_image_to_3d` con `tier: "Gen-2.5-High"`, `material: "PBR"`,
  `quality_mesh_option: "500K Triangle"`, `high_pack: true` (38 crediti, texture 4K senza luce cotta).
- Regola del piano consumi: nessuna nuova base finché più di 2 aspettano Blender.

### 4. Pipeline Blender

`creature_pipeline.py` come sempre (prep, decimate, UV con la testa più densa, bake 4K, QA, export), poi
`face_pass.py` per gli occhi.

### 5. Proiezione del concept sulla texture

```bash
blender -b assets/art/creatures/<id>/<id>.blend -P .claude/skills/fedelta-riferimento/scripts/project_reference.py -- \
  --object <Oggetto> --views viste/<id> --out assets/art/creatures/<id>/textures/T_<Nome>_BC.png --res 4096 --apply --save
```

- Ogni vista ortografica viene proiettata solo sulle superfici che la guardano e che vede davvero (ray cast), con un
  passaggio morbido tra le viste. Dove nessuna vista arriva (sommità della testa, pancia, interno delle zampe) resta la
  base color cotta da Hunyuan.
- Controlla `<out>_coverage.png`: bianco = colore dal concept, nero = colore originale. Le zone grigie di passaggio e
  le nere visibili in gioco si ritoccano a mano (ArmorPaint o Krita), mai con rumore o macchie.
- `--mix 0.7` se il concept ha ombre dipinte troppo forti; `--mirror-side` se la tavola ha un solo fianco.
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

Render frontale ortografico con la stessa inquadratura della vista (stessa bounding box e margine 4%) e vista colore
neutra. Lo script stampa ΔE00, ΔL* e ΔC* per zona: la soglia sta nello standard (§2). Poi i primi piani dello
standard §4, affiancati al concept.

## Consegna

- Tavola multivista e viste in `assets/art/concept/creatures/<id>/` (JPEG 88-90), registro aggiornato.
- Texture proiettata, mappa di copertura, tabella `colori.md` e primi piani concept contro render nella cartella di
  evidenza della creatura.
- Nel README della creatura: crediti spesi, viste usate, zone ritoccate a mano, tratti che non sono riusciti.

## Script

| Script | Dove gira | Cosa fa |
| --- | --- | --- |
| `scripts/split_views.py` | Python 3 con numpy e Pillow | Ritaglia la tavola in viste quadrate con sagoma in alfa |
| `scripts/project_reference.py` | Blender 5.3 (headless o MCP) | Proietta le viste sulla UV della creatura e cuoce la base color e la copertura |
| `scripts/color_check.py` | Python 3 con numpy e Pillow | Confronta i colori di render e concept zona per zona (CIEDE2000) |
| `scripts/prova_andata_ritorno.py` | Blender 5.3 | Verifica gli altri due su un oggetto di colore noto |

Gli script emettono osservazioni, non verdetti (regola dei helper in `CLAUDE.md`).
