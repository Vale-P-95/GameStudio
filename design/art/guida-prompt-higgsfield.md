# Guida ai prompt Higgsfield

Vale per ogni sessione che genera immagini (concept, riferimenti per il 3D, tavole). Completa la regola di `CLAUDE.md` (prompt estremamente dettagliati, informazioni prese dalle altre sessioni, registro in `AI_ASSET_LOG.md`) e la regola di risparmio di `docs/COORDINATION.md` §9. Nata dal confronto Muse/Seedream del 21/12/2026 (`assets/ai-generated/prompts/confronto-muse-seedream-2026-12-21.md`).

> **Dal 28/12/2026 (D-085):** GPT Image 2.6 per le tavole del porto e di Wren, Muse per le prove economiche. Per altre creature e terre il modello si concorda quando si riprendono: le righe su Seedream qui sotto restano come esperienza, non come regola. Stile: realistico, senza contorno (D-078).

## 1. Quale modello e quanto costa

| Uso | Modello | Costo | Note |
| --- | --- | --- | --- |
| Esplorazioni, ambienti, prop, armi, bozze | `muse_image_2_0`, `resolution` 2k | 0,25 | Predefinito. Più saturo e contrastato; segue il brief alla lettera. |
| Tavola finale di una creatura (da cui si modella) | `seedream_5_5` | 1,5 | Tratto e volti più "libro illustrato", mani coerenti. Controlla che non aggiunga accessori non richiesti. |
| Ritocco di un'immagine approvata | stesso modello dell'originale, con l'immagine come `image_references` | come sopra | Solo una variabile alla volta. |

Regole di spesa: stima prima (`estimate_image_cost`), lotti per soggetti indipendenti (`generate_image_batch`), niente doppioni (controlla `assets/art/concept/` e il registro), **una tavola con più viste e più dettagli invece di più immagini**. Registra prompt completo, job e crediti.

## 2. Struttura del brief (ordine fisso)

Scrivi il prompt in inglese, come un brief da art director, in questo ordine. Ogni blocco è una o due frasi, con colori in esadecimale presi dalla bibbia visiva.

1. **Tipo di tavola e obiettivo**: "Concept art character model sheet for a stylized 3D fantasy action RPG creature, one single 16:9 plate on a plain warm parchment-cream background". Dichiara a cosa serve (modellare in Blender, fissare l'atmosfera, definire un prop).
2. **Soggetto**: cosa è, taglia reale ("about 1.1 metres tall"), proporzioni ("large head, thin wiry limbs, round belly"), silhouette in una frase. Per i prop e le armi: dimensione in mano, peso apparente.
3. **Anatomia e tratti distintivi**: dalla scheda del bestiario, parte per parte (testa, occhi con forma della pupilla, bocca, arti, coda). Un tratto riconoscibile a colpo d'occhio, uno solo in primo piano.
4. **Materiali e superfici**: pelle, pelo, guscio, metallo, legno, con colore (`#RRGGBB`) e finitura (opaco, bagnato, graffiato). Dove serve, indica la lucentezza in toni di "small toon specular glints", non "glossy realistic".
5. **Posa, azione, espressione**: una posa leggibile in silhouette, l'emozione ("mischievous but not evil").
6. **Ambientazione e luce** (solo per scene): momento, direzione e temperatura della luce, ombre viola, nebbia, profondità. Per le tavole su fondo neutro: "soft even studio lighting".
7. **Layout della tavola**: elenca le viste e i riquadri e dove stanno (sezione 3).
8. **Stile**: sempre lo stesso blocco, preso da `design/art/art-direction.md` e `stillmere-bibbia-visiva.md`: "stylized storybook 3D look with clean ink outlines, painterly soft light, three-tone shading (soft violet-blue shadows, warm cream highlights), saturated but harmonious colours, readable silhouette".
9. **Vincoli ed esclusioni** (sezione 5).

Lunghezza: 200–300 parole. Meno non basta, più fa ignorare le ultime righe: le cose che contano stanno all'inizio e alla fine.

**Funzione e terra (regola di Valerio, 24/12/2026).** Ciò che si crea non è fine a se stesso: ogni prompt dice a cosa serve nel gioco (che cosa fa il giocatore o la gente del luogo) e lega forma, materiali e meccanismo alla sua macroambientazione. Se `muse_image_2_0` diventa ripetitivo, si può provare un altro modello non costoso, stimando prima.

## 3. Viste e riquadri per tavola

| Soggetto | Layout consigliato (16:9) |
| --- | --- |
| Creatura | Sinistra: vista 3/4 anteriore grande in posa viva. Centro: laterale e posteriore piccole, stesse proporzioni. Destra: tre riquadri (volto, tratto distintivo, mano o zampa). Per le creature grandi aggiungi una sagoma umana per la scala. |
| Creatura per il 3D | Come sopra, ma con pose neutre e arti staccati dal corpo nelle viste frontale/laterale/posteriore (turnaround ortografico), così Blender ha le proporzioni. |
| Creatura per il 3D, multivista (metodo dal 21/12/2026) | Quattro figure intere affiancate, da sinistra: fronte, fianco sinistro, retro, fianco destro. Stessa altezza, stessa posa neutra, proiezione ortografica, spazio vuoto tra le figure, nessun riquadro. È la tavola da cui si ritagliano le viste per Hunyuan 3.1 e per la proiezione della texture (skill `fedelta-riferimento`). |
| Ambiente | Scena larga a livello occhi, più due riquadri di dettaglio (un prop, un edificio o una texture). Indica primo piano, piano medio, sfondo. |
| Prop | Vista 3/4 grande, frontale e laterale, un riquadro di materiali e uno in uso (in mano o a terra). |
| Arma | Vista 3/4 grande, profilo a lunghezza intera con scala (lunghezza in cm), impugnatura in dettaglio, punta o lama in dettaglio, come si porta (schiena, cintura). |

Metti sempre i numeri che contano ("seven light shafts", "eight gates"): i modelli sbagliano i conteggi, quindi ricontrolla nel risultato e annota gli errori nel registro.

## 4. Linguaggio da concept artist

- Prima la **forma**: silhouette, masse grandi, medie, piccole; poi superfici; poi dettaglio.
- Parole che funzionano: *readable silhouette, chunky simplified shapes, clean ink outlines, three-tone shading, rim light, atmospheric depth, hero prop, focal point, shape language (round = friendly, angular = hostile)*.
- Parole da evitare: "ultra realistic", "8k", "photorealistic", "hyperdetailed", "octane render": spingono verso un aspetto lucido e realistico che non è il nostro stile.
- Un solo verbo per l'azione, una sola emozione, un solo punto focale.
- Colore come segnale (bibbia visiva §1): giallo e rosso solo per pericolo o magia, il resto resta nelle terre della zona.
- Nessun filtro carta, grana o vignetta sul mondo 3D (D-050): chiedilo esplicitamente ("no film grain, no paper texture, no vignette"). La carta resta solo in interfaccia e nel Bestiario.

**Gusto di Valerio per le creature** (dalle scelte del 23/12/2026, indicazione per i prossimi prompt): tiene creature cupe e inquietanti, fatte di materia e di dettaglio (ossa, legacci, ferro, lame, piume scure, capelli), con sagoma insolita e un'idea forte. Scarta quelle colorate, luminose o simpatiche e gli animali reali con poche modifiche. È una deduzione dalle scelte, non una sua frase: la sua scelta sulla singola tavola vince sempre.

## 5. Vincoli ed esclusioni

Incolla sempre: `no text, no labels, no logos, no watermark, no existing franchise designs, original design`. Poi aggiungi quelli del soggetto, per esempio "no accessories or clothing that are not listed" (Seedream tende ad aggiungerli), "exactly three fingers per hand", "no people", "no UI". Le esclusioni sono frasi positive quando si può ("plain cream background" invece di "no background").

## 6. Coerenza con le fonti

Prima di scrivere, apri e copia i dati (non riassumerli a memoria):

1. Scheda della creatura in `design/bestiary/bestiario.md` (aspetto, comportamento, ambientazione), con la forma unica e definitiva (D-046).
2. Lore e trama in `design/narrative/`, nomi in vigore (The Sink, Passage, Warden).
3. Palette e luci della zona in `design/art/stillmere-bibbia-visiva.md` e `art-direction.md`.
4. Concept approvati in `assets/art/concept/`, passati come `image_references` quando devono restare coerenti (fino a 10 per Muse).
5. Per le creature: standard in `design/art/standard-qualita-creature-3d.md` (volto e occhi curati).

Wren (personalizzazione, vestiti, armi) segue `design/art/wren-personalizzazione.md`; il suo modello e i suoi look sono della sessione dedicata.

## 7. Modelli di prompt

Sostituisci i campi tra parentesi quadre; il blocco `STYLE` e il blocco `CONSTRAINTS` sono fissi.

```text
STYLE: stylized storybook 3D look with clean ink outlines, painterly soft light, three-tone shading (soft violet-blue shadows, warm cream highlights), saturated but harmonious colours, small toon specular glints, readable silhouette, no film grain, no paper texture, no vignette.
CONSTRAINTS: no text, no labels, no logos, no watermark, no existing franchise designs, original design, [soggetto: es. no accessories that are not listed].
```

**Creatura**

```text
Concept art character model sheet for a stylized 3D fantasy action RPG creature, one single 16:9 plate on a plain warm parchment-cream background. Subject: [nome], [taglia reale], [proporzioni e silhouette]. Anatomy: [testa, occhi con pupilla, bocca, arti, coda, tratto distintivo]. Materials: [pelle/pelo/guscio con #RRGGBB e finitura]. Pose and mood: [posa leggibile, emozione]. Layout: left large three-quarter front view full body; centre side and back views, smaller, same proportions; right three detail insets: [volto], [tratto distintivo], [mano o zampa]. Lighting: soft even studio lighting. STYLE. CONSTRAINTS.
```

**Creatura per il 3D, multivista** (`seedream_5_5`, 16:9, 2K, concept approvato come `image_references`)

```text
Orthographic character turnaround plate of a stylized 3D fantasy action RPG creature, made as the exact reference for building a 3D model, one single 16:9 image on a plain flat neutral mid-grey background (#8C8C8C), no floor, no cast shadows. Four full-body views of the SAME creature in one row, left to right: front view, left side view (the creature's left), back view, right side view. All four figures exactly the same height and scale, feet on the same baseline, generous empty space between figures, nothing overlapping, nothing cropped by the frame. Subject: [nome], [taglia reale], [proporzioni e silhouette]. Anatomy: [testa, occhi con iride e pupilla, bocca, mani o zampe con dita separate, coda staccata dal corpo, tratto distintivo]. Hair, fur, beard, feathers: [lunghezza, ciocche o ciuffi con direzione, colore #RRGGBB], drawn as a few thick compact locks with clear direction, no thin flyaway strands or wisps. FACE CLEAR: the forehead, eyes, nose, cheeks and mouth are completely free and uninterrupted in every view; the hair starts above the hairline and falls behind the ears or at the sides of the face, never over it; no strand, fringe tip, curl or loose wisp hangs in front of the skin of the face; eyebrows are two soft solid shapes, not spiky hair; a beard starts below the cheekbones and grows downward from the jaw and chin, its upper edge clean. Materials: [pelle/pelo/stoffa/metallo con #RRGGBB e finitura]. Clothing and accessories: [ogni pezzo, lato di chiusure e bottoni]. Pose: neutral relaxed A-pose, arms slightly away from the body, legs apart, mouth closed, identical pose in every view. Lighting: flat, even, shadowless studio light from the front, no rim light, no highlights painted on the surfaces, so the colours read as pure local colour. STYLE. CONSTRAINTS, no smoke, no glow rings, no particles, no props touching the creature, no extra views or insets.
```

**Ambiente**

```text
Environment concept art plate for a stylized 3D fantasy action RPG, one single 16:9 image: main wide scene at human eye level plus two small inset detail panels in the lower-right corner. Place: [nome e idea in una frase]. Light: [momento, direzione, temperatura, ombre viola]. Palette: [3-5 colori con #RRGGBB dalla bibbia]. Foreground: [elementi]. Middle ground: [elementi con numeri esatti]. Background: [profondità, nebbia]. Insets: [prop], [edificio o materiale]. No characters. STYLE. CONSTRAINTS.
```

**Prop**

```text
Concept art prop sheet for a stylized 3D fantasy action RPG, one single 16:9 plate on a plain warm cream background. Prop: [nome], [dimensioni reali], [funzione nel mondo]. Shape language: [rotonda / angolare, perché]. Materials: [legno, metallo, tessuto con #RRGGBB, usura]. Layout: large three-quarter view, front view, side view, one inset of material details, one inset of the prop in use or on the ground. STYLE. CONSTRAINTS.
```

**Arma**

```text
Concept art weapon sheet for a stylized 3D fantasy action RPG, one single 16:9 plate on a plain warm cream background. Weapon: [tipo], total length [cm], weight feel [leggera/pesante], carried [schiena/cintura]. Parts: [lama o testa, guardia, impugnatura, pomolo] with materials [#RRGGBB, finitura] and one magical or story detail [descrizione]. Layout: large three-quarter view, full-length profile with a scale line (cm), inset of the grip, inset of the blade or head, inset of how it is carried. STYLE. CONSTRAINTS.
```

## 8. Controllo del risultato

- Conta gli elementi richiesti con numero e confrontali; annota gli errori nel registro.
- Controlla che non siano comparsi accessori, testo o marchi.
- Confronta i colori con la bibbia: la resa su Higgsfield è il riferimento del look, ma i valori finali si fissano in Godot sulla GTX.
- Se l'immagine serve per il 3D, controlla che le viste abbiano le stesse proporzioni; se no, una seconda tavola di sole viste ortografiche con la prima come `image_references`.
- **Volto libero (regola di Valerio, 21/12/2026).** Prima di generare la base 3D, primi piani della testa di ogni vista con `face_clear_check.py` (skill `fedelta-riferimento`, passo 1): fronte, occhi, naso e guance liberi in tutte e quattro le viste, nessuna ciocca sottile o ricciolo davanti alla pelle, sopracciglia come masse morbide. Se una ciocca attraversa il volto, un ritocco della tavola con la tavola come `image_references` e la richiesta esplicita di spostarla dietro l'orecchio o di lato; non si genera la base su una tavola col volto coperto. Motivo: Hunyuan rifà quelle ciocche come nastri staccati dal viso e la proiezione li colora come la pelle; dalla camera di gioco sembrano un velo trasparente (basajaun e homo salvadego).
- **Volto dalla base (regola di Valerio, 21/12/2026).** Il volto deve uscire pulito già dalla base Higgsfield, perché in Blender non si proietta né si ridipinge nulla sulla testa (skill `fedelta-riferimento`, passo 5). Quindi la tavola va controllata prima della base: volto libero, testa dritta sul busto, occhi grandi e leggibili. Se il primo piano della base mostra aloni, ciocche sul viso o occhi sbagliati, si corregge la tavola e si rigenera la base.
- Tavola multivista: passa la tavola a `split_views.py` (skill `fedelta-riferimento`): deve trovare quattro figure e una differenza di altezza sotto il 3%. Se fallisce, un solo ritocco della tavola.
- Tieni solo ciò che serve e registra: file in `assets/art/concept/...` (JPEG qualità 88–90), riga in `AI_ASSET_LOG.md`, prompt in `assets/ai-generated/prompts/`.
