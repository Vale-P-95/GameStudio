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
