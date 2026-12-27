# Wren: studio della presa e testa 3D (27/12/2026)

Valerio, 19:54 UTC: buone solo le due immagini a destra della tavola precedente; a sinistra il polso è innaturale e, a due mani, il manico è più lungo. Chiede un paio di tavole solo sulla presa. Guide fatte in Blender con mano e spada a misura fissa: [presa.py](../../../tools/blender/narrows_porto/presa.py). **Da generare solo dopo il suo sì alla spesa.**

Misure uguali in ogni riquadro: spada 95 cm (pomo 5, manico 19, guardia 4, lama 67), mano 19 cm. Angolo fra lama e avambraccio: 52-56° a riposo, 65° in guardia, 38° a braccio disteso nel taglio.

| Tavola | Contenuto | Modello | Crediti |
|---|---|---|---|
| 1 Una mano | dorso, palmo, nocche, braccio lungo il fianco, guardia, taglio con la spada intera | `gpt_image_2_6`, alta, 2K | 2 |
| 2 Due mani | lato destro, lato sinistro, davanti, come le vede Wren, spada alzata, colpo con la spada intera | `gpt_image_2_6`, alta, 2K | 2 |

Allegati: la guida corrispondente (sola fonte di posa, inquadratura e misure), spada definitiva (`ae0605ec-9e65-42ee-83dc-0e16fcfe93fd`), mani di Wren (`434cc006-b96d-4320-a9b2-967afd5be1e2`), vestito indossato (`2e357026-9ddb-4125-a6ac-56f6e3e97b0b`, solo tavola 2).

## 1. Una mano

```text
Hand grip reference sheet for modelling and rigging the protagonist of a realistic medieval fantasy adventure video game: one single 16:9 plate, six equal pictures in three columns and two rows, plain even mid-grey background, no frames.

Image 1 is a plain 3D mannequin guide with real measurements. It is the only source for composition, camera, wrist angle, finger placement and proportions: repaint each of its six pictures in the same place, with the same crop, the same angle between forearm and prop, the same length of wrapped grip visible below the hand. Image 2 is the exact prop: bronze pommel, dark wrapped leather grip with thin cord, bronze guard, dark patterned steel in a leaf outline. Image 3 gives the skin and shape of the hands of a lean young man of twenty who works at a harbour; ignore the way it shows any held object.

Fixed measurements in all six pictures: grip 19 cm between pommel and guard, hand 19 cm long, hand width 8.5 cm. The closed hand covers a little less than half of the grip, resting just under the guard; the other half and the whole pommel stay visible below it. One pommel, one grip, one guard. No hand touches the steel.

Top left: right hand from the back; forearm arrives from lower left, wrist straight and relaxed, four clear knuckles and tendons on the back of the hand.
Top centre: same grip from the palm side; fingertips wrap round the grip, thumb crosses over the index and middle fingers.
Top right: same grip seen from the knuckles, four finger segments stacked evenly one below the other.
Bottom left: arm hanging down at the side, forearm coming from the top, prop pointing down and slightly forward, fingers closed but soft.
Bottom centre: forearm level, prop rising forward at about sixty five degrees from the forearm.
Bottom right: arm stretched, wrist tilted so the prop almost continues the line of the forearm; the whole prop is visible up to its tip.

Anatomy: a right hand every time, exactly four fingers and one thumb, three segments per finger, the grip crossing the palm diagonally from the base of the index finger to the heel of the hand, skin pressed gently against the leather, light veins, small scars, short clean nails. Bare forearm, no sleeve.

Flat soft even light, no strong shadows, true colours, photographic realism, sharp everywhere. No face, no body, no gloves, no text, no letters, no numbers, no arrows, no logos, no watermark, no outlines.
```

## 2. Due mani

La prima stesura è stata fermata dal filtro di sicurezza, senza addebito. Questa toglie l'allegato del vestito e parla di oggetto di scena; il bracciale è descritto a parole.

```text
Product reference sheet for a museum replica prop held in two hands, used to model hands in 3D for a medieval fantasy adventure video game: one single 16:9 plate, six equal pictures in three columns and two rows, plain even mid-grey background, no frames.

Image 1 is a plain 3D mannequin guide with real measurements. It is the only source for composition, camera, wrist angles, order of the hands and proportions: repaint each of its six pictures in the same place, with the same crop and the same angles. Image 2 is the exact prop: bronze pommel, dark wrapped leather grip with thin cord, bronze guard, dark patterned steel in a leaf outline. Image 3 gives the skin and shape of the adult hands; ignore the way it shows any held object.

Fixed measurements in all six pictures: grip 19 cm between pommel and guard, each hand 8.5 cm wide. The two closed hands touch each other and together fill almost the whole grip: right hand just under the guard, left hand directly below it, about one centimetre of leather left before the pommel. One pommel, one grip, one guard. No empty stretch of grip between the hands. The hands stay on the leather only.

The left forearm wears a plain bracer of dark brown leather, stitched along one side, that stops two fingers before the wrist. The right forearm is plain skin.

Top left: seen from the right side, prop upright, right forearm in front, left forearm with bracer behind it, both coming from lower left.
Top centre: the same grip from the left side, left forearm with bracer in front, both coming from lower right.
Top right: the same grip from the knuckles, the two forearms opening downwards like a narrow V, plain one on the left, bracer on the right.
Bottom left: seen from above and behind the wrists, prop edge-on pointing away, forearms coming from the bottom, bracer on the left.
Bottom centre: prop leaning up to the left, forearms coming from below.
Bottom right: prop almost in line with the forearms, slightly lowered, the whole prop visible up to its tip.

Anatomy: one right hand and one left hand every time, exactly four fingers and one thumb each, three segments per finger, wrists straight and relaxed, the grip crossing each palm diagonally, skin pressed gently against the leather, light veins, short clean nails.

Flat soft even light, no strong shadows, true colours, photographic realism, sharp everywhere. No people, no faces, no gloves, no text, no letters, no numbers, no arrows, no logos, no watermark, no outlines.
```

## 3. Preparazione della testa 3D

Valerio, 20:04 UTC: «Procediamo intanto con la testa», dopo il preventivo di 22-27 crediti. Hunyuan 3D 3.1 con quattro viste e 500.000 facce ne costa 22. Nelle viste approvate i capelli coprono fronte, tempie e orecchie: il generatore li fonde con la pelle. Per una testa pulita serve prima una tavola delle stesse quattro viste con i capelli raccolti (`gpt_image_2_6`, alta, 4K, 3,25 crediti): 25,25 in tutto. **Da generare solo dopo il suo sì a questo passaggio in più.**

Allegato: tavola definitiva del volto (`e5194739-4c27-41f3-b6a5-3d66cf8228ef`).

```text
Head scan reference plate for modelling a video game protagonist in 3D: one single 16:9 plate on a plain even mid-grey background, four pictures in two columns and two rows, same scale, same eye height, generous empty space around each head.

The attached image shows the approved face of a lean twenty year old man. Keep exactly the same person in every picture: same bone structure, long straight nose with a slight bump, strong straight eyebrows, brown eyes, freckles across nose and cheeks, faint stubble, full lower lip, defined jaw, long neck. Do not beautify, do not change age.

One change only: his hair is shaved very short, about three millimetres, so the whole skull, hairline, forehead, temples and both ears are completely visible. Not a single strand crosses the skin. Bare neck down to the collar bones, no clothes edge touching the neck.

Top left: exact front view, eyes level, looking straight at the camera.
Top right: exact back view of the same head.
Bottom left: exact left profile, ninety degrees, nose pointing left.
Bottom right: exact right profile, ninety degrees, nose pointing right.

Neutral relaxed expression, mouth closed, eyes open. Orthographic look with a very long lens, no perspective distortion, head upright in all four. Flat even light from every side, no cast shadows, no bright highlights on skin, matte true colours, pores and freckles sharp. No text, no letters, no numbers, no lines, no logos, no watermark, no outlines, no accessories.
```

## Risultati

Valerio approva la spesa alle 20:10 UTC («ok» a tutte e due). Pagina della presa: https://claude.ai/artifact/V4j3Jut6CMKU9TMF72TT8U.

| Immagine | Job | Crediti | Esito |
|---|---|---|---|
| Presa a una mano | `58e78e2d-7960-497e-a759-6c5d2e9a319f` | 2 | sei riquadri fedeli alla guida |
| Presa a due mani | `bdfe4cf6-4536-417e-ab08-8348980b87a2` | 2 | cinque riquadri buoni; il colpo è sbagliato (un solo avambraccio, bracciale a destra, lama corta) |
| Viste rasate | `74e0e8e1-9998-4da8-800c-8d831da07e58` | 3,25 | stesso volto, quattro viste pulite; profili più piccoli del 4,5%, corretti nel ritaglio |
| Base 3D della testa | `0cafdb14-b0fd-4660-b092-aad98e95399d` | 0 | scaduta dopo circa 35 minuti («Generation timed out»), 22 crediti restituiti; `hunyuan3d_v3_1_image_to_3d`, 500.000 facce, PBR; viste in `assets/art/concept/wren/testa-calco/` |
| Base 3D della testa, secondo lancio | `2fce41dd-bfdc-49f3-a429-17e7f691dfa8` | 22 | arrivata, ma lontana dalla tavola: punta del naso avanti di circa 6 mm e bassa di circa 1 cm, metà uguali, poche lentiggini. Teste di partenza alte solo 640 pixel e senza tre quarti. Conservata per il confronto |

## 4. Viste ravvicinate per la testa (sera del 27/12)

Valerio, 23:15 UTC: «intanto crea delle tavole con le viste mancanti da dare come allegati». 23:20: prima si concordano e si verificano insieme le tavole, poi si lanciano Meshy, Rodin e Tripo (102 crediti). Sei viste approvate alle 23:25 (scheda) e alle 23:32 («Si vanno bene procedi»).

Tutte `gpt_image_2_6`, alta, 4K, 16:9, 3,25 crediti l'una. Teste alte circa 1.210 pixel, quasi il doppio di prima.

| Tavola | Job | Allegati | Esito |
|---|---|---|---|
| Lato sinistro | `d5dfb482-be17-4b38-95e2-88ce4d29eb59` | volto `e5194739`, viste rasate `74e0e8e1` | ruga fra le sopracciglia e sguardo laterale nel tre quarti: corretta sotto |
| Lato destro e nuca, primo testo | `c596d353-ff0b-4ae6-94b0-44538b86c4c0` | come sopra più la prima tavola | fermata dal filtro, 3,25 crediti restituiti; riscritta senza l'allegato delle viste rasate e senza la riga sui vestiti |
| Lato destro e nuca | `3a3bbfb7-4fea-4fbc-84c2-c9bcc74b0d47` | `d5dfb482`, `e5194739` | buona |
| Lato sinistro corretto | `5a159469-9aab-4251-85c9-21aad8df5d37` | `d5dfb482`, `3a3bbfb7` | buona: sagome uguali alla prima al 99%, ruga sparita, sguardo dritto |

### Lato sinistro

```text
Close head turnaround plate used as input for building the 3D head of the protagonist of a realistic medieval fantasy adventure video game: one single 16:9 plate on a plain even mid-grey background, exactly three pictures of the same head standing side by side in three equal columns, like three frames of one turntable that stops at 0, 45 and 90 degrees.

Image 1 is the approved face: it is the only source for identity, skin colour, age and expression. Image 2 shows the same adult man of twenty with his hair shaved to three millimetres: it is the source for skull, hairline, forehead and ears. Keep exactly this person: lean oval face, long straight nose with a slight bump on the bridge and a softly rounded tip that does not droop, strong straight dark brown eyebrows with separate hairs, hazel brown eyes with a clear dark pupil, clean white sclera and one small catchlight, dense freckles across nose, cheeks and forehead, faint stubble on jaw and upper lip, full lower lip, small natural asymmetries between the two halves of the face, defined jaw, long neck. Do not beautify, do not change age.

Left column: exact front view, nose pointing straight at the camera.
Centre column: the same head turned 45 degrees, three-quarter view, nose pointing towards the left of the image; the near ear completely visible, the far eye completely visible, the bridge of the nose just clear of the far cheek.
Right column: exact profile, 90 degrees, nose pointing left, only one eye and one ear visible, the full outline of forehead, nose, lips and chin sharp against the grey.

Scale: each head fills its column. From the top of the skull to the chin it takes three fifths of the height of the plate, the neck continues below and ends in a clean horizontal cut just above the collar bones; no shoulders, no chest. Same size in all three; top of the skull, eyes, base of the nose, mouth and chin lie on the same horizontal lines across the plate. Head perfectly upright, chin level, never tilted. A strip of empty grey separates the three heads, nothing touches the borders.

Expression: completely neutral and relaxed, brows at rest with no frown and no vertical crease between them, eyes naturally open and looking straight ahead along the direction of the face, lips closed without a smile, identical in all three.
Hair: three millimetres, dark brown, no single strand on the skin, hairline and both ears clear.
Light: flat and even from every side, as inside a white light tent, identical in the three pictures: no cast shadow under brow, nose or chin, no highlight on the skin, no rim light. True warm skin colour, not pale, not grey.
Look: high resolution photographic head scan reference, very long lens, orthographic, no perspective distortion, pores, freckles, eyelashes and eyebrow hairs sharp everywhere, no depth of field blur. No clothes, no jewellery, no text, no letters, no numbers, no lines, no arrows, no logos, no watermark, no outlines, no frames.
```

### Lato destro e nuca

```text
Character head turnaround sheet for modelling the head of a video game protagonist in 3D: one single 16:9 plate on a plain even mid-grey background, exactly three pictures of the same head side by side in three equal columns, the continuation of the turntable shown in image 1.

Image 1 is the first half of the sheet, with the nose pointing left: keep the same adult character, the same scale, the same height of every feature, the same neck crop, light, skin colour, very short hair and grey background. Image 2 is the approved face of the same character: use its views with the nose pointing right and its back view for identity; ignore its longer hair and its shirt.

The three new pictures show the other side of the head and the back.
Left column: exact profile, 90 degrees, nose pointing to the right of the image, one eye and one ear visible, clean outline of forehead, nose, lips and chin against the grey. The outline is the mirror of the profile in image 1: same forehead, same nose length, same height of the nose tip, same lips, same chin.
Centre column: the head turned 45 degrees, three-quarter view, nose pointing towards the right of the image; near ear and far eye completely visible.
Right column: exact back view, 180 degrees, both ears seen from behind, whorl on the crown, short natural hairline on the nape.

Features: lean oval face, long straight nose with a slight bump on the bridge and a softly rounded tip that does not droop, strong straight dark brown eyebrows, hazel brown eyes with a clear dark pupil and clean white sclera, freckles across nose, cheeks and forehead, faint stubble, full lower lip, defined jaw. The freckles on this side are a natural new pattern of the same density, not a mirrored copy.

Scale: from the top of the skull to the chin the head takes three fifths of the height of the plate; top of the skull, eyes, base of the nose, mouth and chin lie on the same horizontal lines in all three pictures; each picture is only head and neck, ending in a clean horizontal cut at the base of the neck. Head perfectly upright, chin level. A strip of empty grey separates the three heads, nothing touches the borders.

Expression: neutral and calm, brows at rest, eyes open and looking straight ahead along the direction of the face, lips closed.
Hair: three millimetres, dark brown, hairline and ears clear.
Light: flat and even from every side, no cast shadow, no highlight on the skin, no rim light, true warm colours.
Look: high resolution reference for 3D modelling, very long lens, orthographic, no perspective distortion, pores, freckles, eyelashes and eyebrow hairs sharp everywhere. No text, no letters, no numbers, no lines, no arrows, no logos, no watermark, no outlines, no frames.
```

### Correzione del lato sinistro

```text
Precise retouch of image 1, a character head turnaround sheet used for modelling the head of a video game protagonist in 3D. Return the same 16:9 plate with the same three pictures: front view on the left, three-quarter view with the nose pointing left in the centre, exact profile with the nose pointing left on the right.

Keep everything of image 1 unchanged and in the same place: position, size and outline of the three heads, skull, hairline, very short hair, eyebrow shape and thickness, nose length and height of the nose tip, lips, chin, jaw, ears, neck and its horizontal cut, every freckle, stubble, skin colour, flat even light, plain mid-grey background, sharpness. The heights of eyes, nose, mouth and chin must stay on the same horizontal lines. Image 2 is the other half of the same sheet and is only a check for the same person, colour and light; do not copy its views.

Make only these two corrections:
1. Between the eyebrows, in the front view and in the three-quarter view, the skin is smooth and relaxed: remove the small vertical crease and the thin lines beside it, continue the natural pores and freckles there. The inner ends of the eyebrows rest at their natural height, not pulled together and not lowered. The forehead is relaxed too.
2. In the centre picture, the three-quarter view, both eyes look straight ahead along the direction in which the face and the nose are pointing, towards the left of the image, not at the viewer and not to the side: the two irises sit centred in the eye openings as seen from this angle, the same calm gaze as in the front view, eyelids unchanged.

The expression in all three pictures is neutral and calm, lips closed without a smile. High resolution reference for 3D modelling, orthographic, sharp pores, eyelashes and eyebrow hairs. No text, no letters, no numbers, no lines, no arrows, no logos, no watermark, no outlines, no frames.
```

## 5. Quattro modelli 3D a confronto

Viste ritagliate a 1960 × 1960, stessa scala, fondo grigio uniforme: 1 fronte, 2 tre quarti sinistro, 3 profilo sinistro, 4 profilo destro, 5 tre quarti destro, 6 nuca. Questi modelli lavorano dalle immagini, senza testo.

| Modello | Job | Viste, in ordine | Impostazioni | Crediti |
|---|---|---|---|---|
| Hunyuan 3.1 | `2fce41dd-bfdc-49f3-a429-17e7f691dfa8` | 4 vecchie viste rasate | 500.000 facce, PBR | 22 |
| Meshy 7.1 | `cc38aad5-41c6-46e5-b78c-61b1394bef16` | 1, 2, 5, 3 | geometria 2K, 300.000 facce, simmetria spenta, PBR | 46 |
| Rodin 2.5 | `53b195d5-72b7-49b0-af46-a879968b7a1c` | 1, 2, 5, 3, 4 | Extreme-High, 2 milioni di triangoli, HighPack 4K, PBR | 38 |
| Tripo H3.1 | `1100df15-165b-45f6-b972-28893e05a4bc` | 1, 3, 6, 4 | geometria e texture dettagliate, PBR | 18 |
