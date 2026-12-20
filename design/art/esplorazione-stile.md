# Esplorazione dello stile grafico

Serve a scegliere lo stile finale del gioco (ADR 0002: 3D stilizzato, non fotorealistico). Ogni stile candidato si prova sugli stessi due soggetti, una creatura e un paesaggio, così il confronto dipende solo dallo stile.

Prima tornata: 20/12/2026, Higgsfield con Seedream 5.5, creatura 1:1 (2048 px) e paesaggio 16:9 (2720×1536). Costo: 30 crediti (1,5 per immagine). Immagini in `assets/art/concept/style-exploration/` (JPEG qualità 90, convertite dai PNG originali per contenere lo spazio LFS).

## Prompt base

Si sostituiscono `{STYLE}` e `{SUBJECT}`; il resto resta identico in ogni prova.

```text
Game art direction test, screenshot of a third-person 3D open-world fantasy action RPG, non-photorealistic stylized look. STYLE: {STYLE}. {SUBJECT}. Readable shapes, clear silhouettes, cohesive palette, no UI, no text, no logos, original design.
```

## Soggetti fissi

**Creatura** (il Bonnacon del bestiario):

```text
SUBJECT: a massive bull-like beast with a long flowing blond horse mane over neck and shoulders, tawny hide, horns curling backward tightly behind its ears, short thick tail, hindquarters blackened and smouldering with embers, standing in a meadow, full body, three-quarter view, a small human traveller nearby for scale
```

**Paesaggio** (regione inventata, nessun luogo reale):

```text
SUBJECT: wide landscape vista of an invented fantasy region: rolling green hills, a marshy lake with reed beds, an old stone bridge, a small village with a crooked watchtower, distant forested mountains, a winding dirt road, late afternoon light
```

## Stili candidati

| # | Stile | Testo per `{STYLE}` | Note di produzione |
| --- | --- | --- | --- |
| 1 | Low-poly | low-poly faceted geometry with flat-shaded polygons, simple gradients, crisp clean colors | economico da produrre, regge bene asset AI semplificati |
| 2 | Dipinto a mano | hand-painted textures with visible brush strokes, soft painterly lighting and warm rim light, chunky stylized proportions | caldo e fiabesco; richiede texture dipinte per ogni asset |
| 3 | Cel-shading | cel-shaded toon rendering with bold dark ink outlines, two-tone flat shading, saturated colors | leggibile in combattimento; outline e toon shader in Godot |
| 4 | Acquerello da fiaba | watercolor storybook look, soft bleeding pigments, paper grain, pastel fairy-tale palette, gentle outlines | molto riconoscibile, difficile da tenere coerente in 3D |
| 5 | Incisione da bestiario antico | antique bestiary engraving look, fine cross-hatched ink lines over muted hand-tinted color washes, aged parchment tones | lega lo stile al Bestiario; serve uno shader a tratteggio |
| 6 | Carta / papercraft | papercraft diorama, everything built from layered cut paper and folded card with visible paper edges, soft studio shadows | originale, coerente col tema del libro; limita le animazioni organiche |
| 7 | Dark fantasy | dark fantasy, moody dramatic lighting, gritty textures, muted desaturated palette with warm ember glow, misty atmosphere | tono cupo; si allontana dal fiabesco dell'ADR 0002 |
| 8 | Inchiostro vivo | living ink: the world drawn in flowing sepia and black ink strokes on parchment-colored surfaces, with glowing gold ink accents on magical elements | nasce dalla trama (l'inchiostro vivo); rischio di leggibilità bassa |
| 9 | Diorama in miniatura | miniature tabletop diorama, soft clay and painted-figurine materials, tilt-shift shallow depth of field, cozy lighting | accogliente, adatto a una regione piccola e densa |
| 10 | Manoscritto miniato | illuminated-manuscript inspired, rich jewel-tone colors, gilded gold highlights, ornate decorative patterns on surfaces, flat-ish medieval perspective cues | forte identità; difficile da rendere in 3D senza appiattire |

## Esito della prima tornata

Gli stili più distinti sono usciti **carta/papercraft**, **dark fantasy**, **acquerello da fiaba** e **manoscritto miniato**. Low-poly, cel-shading, incisione e inchiostro vivo sono venuti troppo simili al dipinto a mano: la parte fissa "screenshot of a 3D action RPG" spinge il modello verso lo stesso look pittorico e copre lo stile.

Per la prossima tornata sugli stili deboli: mettere `STYLE` all'inizio del prompt, ripeterlo alla fine, e togliere "screenshot of a 3D action RPG" lasciando solo "stylized 3D game art". Per il low-poly e il cel-shading conviene anche chiedere esplicitamente "visible polygon facets" e "thick black outlines".

## Prompt dettagliato per le creature

Indicazione di Valerio: per un risultato ottimale i prompt Higgsfield devono essere molto dettagliati e partire dalla scheda della creatura in `design/bestiary/bestiario.md`. Il prompt base qui sopra serve solo a confrontare gli stili; per i concept di una creatura si usa questo modello, compilando ogni campo dalla scheda (Aspetto, Comportamento, Ambientazione, taglia e indole) e aggiungendo quello che la scheda non dice: materiali, proporzioni, posa, luce, inquadratura.

```text
[STILE] {stile scelto, con materiali di resa, linee, palette}.
[SOGGETTO] {nome inventato o descrittivo, mai il nome del mito se rimanda a un'opera esistente}, {taglia in metri e confronto con un umano}, {indole espressa nella postura}.
[ANATOMIA E PROPORZIONI] {forma del corpo, testa, arti, coda, rapporti tra le parti, silhouette da leggere a distanza}.
[SUPERFICI E MATERIALI] {pelle, pelo, scaglie, corna, zoccoli: colore, texture, usura, cicatrici, parti che emettono luce o fumo}.
[TRATTI DISTINTIVI DAL MITO] {il dettaglio che rende la creatura riconoscibile, fedele alla scheda}.
[POSA E AZIONE] {cosa sta facendo, presa dal Comportamento della scheda}.
[AMBIENTAZIONE] {habitat dalla scheda, ora del giorno, meteo, elementi di scala}.
[LUCE] {direzione, colore, rim light, contrasto}.
[INQUADRATURA] {figura intera, vista 3/4 o laterale, altezza della camera, obiettivo, sfondo}.
[VINCOLI] original design, no text, no logos, no existing characters, {cosa evitare dalla scheda}.
```

Per un modello 3D da ricreare in Blender servono anche viste pulite: aggiungere una seconda generazione con "orthographic side view and front view, neutral grey background, even lighting, no perspective distortion".

### Esempio compilato: Bonnacon

Dalla scheda: *Pianure · ambigua · grande*; testa e corpo di toro, lunga criniera da cavallo sul collo, corna piegate all'indietro e arrotolate che non feriscono, scia fumante e odore acre quando fugge; pascola tranquillo, scappa al galoppo emettendo sterco bollente; vive in vaste pianure erbose.

```text
Stylized 3D fantasy game creature concept, hand-painted textures with visible brush strokes, soft painterly shading, chunky readable shapes, warm earthy palette.
A large legendary grazing bull-beast, about 1.8 m at the shoulder and 3 m long, twice the bulk of a farm bull, standing next to a human herder for scale; calm, wary, gentle posture with head slightly lowered, ears turned back toward the viewer.
Massive barrel-shaped torso, heavy shoulders and a high hump, shorter hindquarters, thick sturdy legs with broad cloven hooves, broad flat muzzle with wet dark nose, small amber eyes with long lashes, short thick tail ending in a dark tuft.
Short tawny-golden hide with darker brown shading on the legs and belly, faint scars on the flanks; a very long flowing pale-blond horse mane running from the forehead down the whole neck to the withers, falling in heavy wavy locks over the shoulders, lighter at the tips.
Horns that curve backward and curl tightly into closed spirals beside the ears, pointing away from the face so they are clearly harmless, ridged ivory horn with darker tips.
Hindquarters and back legs blackened and charred like burnt wood, with cracks glowing orange with embers, thin wisps of grey smoke rising from the rump and tail.
Grazing peacefully, mid-chew, a few scorched patches of grass behind it hinting at a past escape.
Vast open grassy plain with low rolling hills, scattered wildflowers and a few boulders, wide sky, late afternoon.
Warm low sun from the left, soft blue skylight fill, golden rim light on the mane, gentle contrast.
Full body, three-quarter front view, camera at shoulder height, 50 mm lens, subject centred with space around it, clear silhouette against the sky.
Original design, no text, no logos, no saddle or harness, not a bison or yak copy, not resembling any existing game or film creature.
```

## Come aggiungere uno stile

1. Scrivi una riga nuova nella tabella con il testo per `{STYLE}`: descrivi materiali, luce, linee e palette, mai "nello stile di" uno studio, un gioco o un artista.
2. Genera i due soggetti con lo stesso modello e gli stessi formati della tornata, per confrontarli alla pari.
3. Salva le immagini in `assets/art/concept/style-exploration/` come `NN-nome-creatura.jpg` e `NN-nome-paesaggio.jpg`, e registrale in `assets/ai-generated/AI_ASSET_LOG.md`.

## Prossimo passo

Scegliere due o tre stili finalisti, provarli in Blender e in Godot sul modello del Bonnacon (shader e materiali), e fissare la scelta nell'art bible (`/art-bible`).
