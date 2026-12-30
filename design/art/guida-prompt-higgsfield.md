# Guida ai prompt Higgsfield

Vale per ogni sessione che genera immagini (concept, riferimenti per il 3D, tavole). Completa la regola di `CLAUDE.md` (prompt estremamente dettagliati, informazioni prese dalle altre sessioni, registro in `AI_ASSET_LOG.md`) e la regola di risparmio di `docs/COORDINATION.md` §9. Nata dal confronto Muse/Seedream del 21/12/2026 (`assets/ai-generated/prompts/confronto-muse-seedream-2026-12-21.md`).

> Aggiornata il 30/12/2026 allo stile realistico, senza contorno (D-078). Lo standard di qualità di ogni prompt è in [REGOLE](../../docs/REGOLE.md) §2.1: qui ci sono modelli, layout e testi pronti.

## 1. Quale modello e quanto costa

| Uso | Modello |
| --- | --- |
| Tavole del porto e di Wren | `gpt_image_2_6` |
| Prove economiche | `muse_image_2_0` (0,25 crediti) |
| Altri soggetti e luoghi | Si concorda con Valerio |
| Ritocco di un'immagine approvata | Lo stesso modello dell'originale, con l'immagine come `image_references`, cambiando una cosa sola |

Prima di generare si dice a Valerio quante immagini, che cosa rappresentano, con quale modello e il costo. Niente doppioni (`assets/art/concept/` e registro) e una tavola con più viste invece di più immagini. Si registrano prompt completo, job e crediti.

## 2. Struttura del brief

Il prompt è in inglese, a blocchi, in quest'ordine: tipo di tavola e scopo; soggetto con taglia reale e silhouette; anatomia o costruzione; materiali, colori e usura; posa o azione; ambiente e luce; layout; stile; esclusioni. Ogni prompt dice a che cosa serve il soggetto nel gioco e lo lega al suo ambiente. Le cose che contano stanno all'inizio e alla fine.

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

- Prima la forma: silhouette, masse grandi, medie e piccole; poi superfici; poi dettaglio.
- Parole utili: *realistic, physically plausible, readable silhouette, weathered materials, natural skin, worn leather, wet stone, overcast light, atmospheric depth, focal point*.
- Da evitare: parole vuote ("8k", "epic", "masterpiece") e quelle che portano al disegno (*ink outlines, cel shading, storybook, painterly*).
- Una sola azione, una sola emozione, un solo punto focale.
- Colore come segnale: i colori accesi solo dove il giocatore deve guardare.
- Effetti di camera e filtri si decidono livello per livello (REGOLE §3.6), non nel prompt di un oggetto.

## 5. Vincoli ed esclusioni

Incolla sempre: `no text, no labels, no logos, no watermark, no existing franchise designs, original design`. Poi aggiungi quelli del soggetto, per esempio "no accessories or clothing that are not listed" (Seedream tende ad aggiungerli), "exactly three fingers per hand", "no people", "no UI". Le esclusioni sono frasi positive quando si può ("plain cream background" invece di "no background").

## 6. Coerenza con le fonti

Prima di scrivere, apri le fonti e copia i dati, senza andare a memoria:

1. Concept approvati in `assets/art/concept/`, passati come `image_references` con un ruolo per ciascuno.
2. Direzione artistica in `design/art/` e schede del progetto in `docs/stato/`.
3. Meccaniche generali del gioco (`design/mechanics/`, solo quelle attuali) e livelli (`design/levels/`).
4. Per Wren: [REGOLE](../../docs/REGOLE.md) §3.7 e [docs/stato/wren.md](../../docs/stato/wren.md).

Trama, bestiario e bibbie visive della fase fantasy iniziale non si usano.

## 7. Modelli di prompt

Sostituisci i campi tra parentesi quadre; il blocco `STYLE` e il blocco `CONSTRAINTS` sono fissi.

```text
STYLE: realistic, physically plausible medieval fantasy, grounded materials with visible wear, natural light, readable silhouette, no drawn outlines, no cel shading, no painterly brush strokes, no film grain, no vignette.
CONSTRAINTS: no text, no labels, no logos, no watermark, no existing franchise designs, original design, [soggetto: es. no accessories that are not listed].
```

**Creatura**

```text
Concept art character model sheet for a realistic third-person fantasy action RPG creature, one single 16:9 plate on a plain neutral mid-grey background. Subject: [nome], [taglia reale], [proporzioni e silhouette]. Anatomy: [testa, occhi con pupilla, bocca, arti, coda, tratto distintivo]. Materials: [pelle/pelo/guscio con #RRGGBB e finitura]. Pose and mood: [posa leggibile, emozione]. Layout: left large three-quarter front view full body; centre side and back views, smaller, same proportions; right three detail insets: [volto], [tratto distintivo], [mano o zampa]. Lighting: soft even studio lighting. STYLE. CONSTRAINTS.
```

**Creatura per il 3D, multivista** (16:9, modello concordato con Valerio, concept approvato come `image_references`)

```text
Orthographic character turnaround plate of a realistic third-person fantasy action RPG creature, made as the exact reference for building a 3D model, one single 16:9 image on a plain flat neutral mid-grey background (#8C8C8C), no floor, no cast shadows. Four full-body views of the SAME creature in one row, left to right: front view, left side view (the creature's left), back view, right side view. All four figures exactly the same height and scale, feet on the same baseline, generous empty space between figures, nothing overlapping, nothing cropped by the frame. Subject: [nome], [taglia reale], [proporzioni e silhouette]. Anatomy: [testa, occhi con iride e pupilla, bocca, mani o zampe con dita separate, coda staccata dal corpo, tratto distintivo]. Hair, fur, beard, feathers: [lunghezza, ciocche o ciuffi con direzione, colore #RRGGBB], kept off the face, tied back or swept to the sides in every view. FACE CLEAR: the forehead, eyes, nose, cheeks and mouth are completely free and uninterrupted in every view; the hair starts above the hairline and falls behind the ears or at the sides of the face, never over it; no strand, fringe tip, curl or loose wisp hangs in front of the skin of the face; eyebrows are two soft solid shapes, not spiky hair; a beard starts below the cheekbones and grows downward from the jaw and chin, its upper edge clean. Materials: [pelle/pelo/stoffa/metallo con #RRGGBB e finitura]. Clothing and accessories: [ogni pezzo, lato di chiusure e bottoni]. Pose: neutral relaxed A-pose, arms slightly away from the body, legs apart, mouth closed, identical pose in every view. Lighting: flat, even, shadowless studio light from the front, no rim light, no highlights painted on the surfaces, so the colours read as pure local colour. STYLE. CONSTRAINTS, no smoke, no glow rings, no particles, no props touching the creature, no extra views or insets.
```

**Ambiente**

```text
Environment concept art plate for a realistic third-person fantasy action RPG, one single 16:9 image: main wide scene at human eye level plus two small inset detail panels in the lower-right corner. Place: [nome e idea in una frase]. Light: [momento, meteo, direzione, temperatura]. Palette: [3-5 colori con #RRGGBB]. Foreground: [elementi]. Middle ground: [elementi con numeri esatti]. Background: [profondità, nebbia]. Insets: [prop], [edificio o materiale]. No characters. STYLE. CONSTRAINTS.
```

**Prop**

```text
Concept art prop sheet for a realistic third-person fantasy action RPG, one single 16:9 plate on a plain neutral mid-grey background. Prop: [nome], [dimensioni reali], [funzione nel mondo]. Shape language: [rotonda / angolare, perché]. Materials: [legno, metallo, tessuto con #RRGGBB, usura]. Layout: large three-quarter view, front view, side view, one inset of material details, one inset of the prop in use or on the ground. STYLE. CONSTRAINTS.
```

**Arma**

```text
Concept art weapon sheet for a realistic third-person fantasy action RPG, one single 16:9 plate on a plain neutral mid-grey background. Weapon: [tipo], total length [cm], weight feel [leggera/pesante], carried [schiena/cintura]. Parts: [lama o testa, guardia, impugnatura, pomolo] with materials [#RRGGBB, finitura] and one detail that tells its use [descrizione]. Layout: large three-quarter view, full-length profile with a scale line (cm), inset of the grip, inset of the blade or head, inset of how it is carried. STYLE. CONSTRAINTS.
```

## 8. Controllo del risultato

- Esame di [REGOLE](../../docs/REGOLE.md) §2.8 e conteggio di ciò che era richiesto con un numero.
- Nessun accessorio, testo o marchio comparso senza richiesta; colori confrontati con la richiesta.
- Per il 3D le viste hanno le stesse proporzioni: `split_views.py` (skill `fedelta-riferimento`) deve trovare quattro figure con una differenza di altezza sotto il 3%.
- **Volto libero** nelle viste per la testa: controllo con `face_clear_check.py` prima della base 3D (REGOLE §3.9). Volto e correzioni: REGOLE §3.10.
- Si tiene solo ciò che serve: file in `assets/art/concept/` (JPEG qualità 88–90), riga in `AI_ASSET_LOG.md`, prompt in `assets/ai-generated/prompts/`.
