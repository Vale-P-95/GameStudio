# Test dei modelli di immagine a parità di prompt: Wren e porto di The Narrows (27/12/2026)

**Stato: superato.** Valerio ha notato due errori nei testi: Wren descritto come donna e porto dipinto invece che realistico. Il voto non serve più, si rifà con [questo file](test-modelli-narrows-2-2026-12-27.md). **Generate il 27/12/2026.** Via libera di Valerio alle 17:37 UTC ("ok partiamo"). 10 immagini, 13 crediti, saldo da 188,17 a 175,17. L'allegato non ha cambiato il costo.

Cinque modelli, stessi due prompt, 2K, Wren in 16:9 e porto in 4:3 come la tavola, stesso allegato per il porto e nessuno per Wren, primo risultato tenuto senza ripetizioni. Totale 10 immagini, 13 crediti (preventivi del 27/12/2026 senza allegato; si richiede il preventivo con l'allegato prima di partire).

| Modello | Impostazioni | Costo a immagine |
| --- | --- | --- |
| `muse_image_2_0` | 2k | 0,25 |
| `nano_banana_3` | 2k | 0,75 |
| `seedream_5_5` | 2k | 1,5 |
| `gpt_image_2_6` | 2k, qualità high | 2 |
| `kling_image_4_0` | 2k | 2 |

Le immagini si mostrano a Valerio con una lettera al posto del nome del modello, in ordine diverso per i due soggetti. L'abbinamento si svela dopo il voto.

## Prompt 1: Wren

Il vestito è neutro e serve solo al test: quello vero si decide insieme nelle bozze. Funzione: scegliere il modello che regge volto, mani e stoffe da più lati, perché da quelle viste nasce il modello 3D.

```text
Character concept sheet for a third-person fantasy action RPG, one single 16:9 plate on a plain neutral mid-grey background, used by 3D artists to model the playable heroine, who is seen on screen mostly from behind and from three-quarter view. Subject: one original young adult woman, about 1.70 m tall, near-real human proportions, athletic but ordinary build, not idealised. Face: angular and memorable, strong brows, slightly crooked nose, brown eyes of natural size, light freckles, visible pores and small skin variations, calm alert expression. Hair: chestnut, wavy, collar length, fine separate strands, tucked behind the ears so the whole face is clear. Test outfit: short fitted ochre waxed-canvas jacket with visible stitching, folded cuffs and horn buttons, undyed linen shirt, dark wool trousers, worn brown leather knee boots resoled once, one plain leather belt. Nothing else is worn or carried. Materials look real and used: canvas creased at the elbows, leather scuffed where it bends, wool with a soft nap. Layout, left to right: large full-body front view, full-body left profile, full-body back view, all the same height, neutral standing pose, arms slightly away from the body, hands open with five clearly separate fingers; far right column, three close-ups: face front, face three-quarter, one open hand. The same person in every view. Light: soft even studio light, no cast shadows, no dramatic rim. Style: grounded painterly realism, credible skin, cloth and leather, slightly simplified large shapes, warm earthy palette, no outlines. No text, no labels, no logos, no watermark, no existing franchise designs, original design.
```

## Prompt 2: porto, dalla tavola che abbiamo già

Regola di Valerio (27/12/2026): si parte dalle tavole esistenti di The Narrows e si aggiornano con lo stile scelto. Allegato uguale per tutti: il riquadro sinistro di `assets/art/concept/environments/09-narrows-porto.jpg`, ritagliato. Funzione: scegliere il modello che cambia lo stile senza cambiare il luogo. Wren non compare.

```text
Environment concept art for a third-person fantasy action RPG, one single 4:3 image. Image 1 is our approved harbour. Repaint this same place in a new, more realistic style. Keep exactly: the camera position, the cliff outline, the number and position of the houses, their upswept roofs (slate, pink shell, plank, and the two houses roofed with upturned boat hulls lashed with rope), their pink plaster walls and teal doors, the wooden pier and its stair, the stone stairs up the cliff, the rope bridge at the top, the small white-and-teal lighthouse, the moored boats, the tide pools on the beach. Do not add or remove buildings. Change only how it is made and lit. Function: the player arrives on foot, reads the route from beach to pier to upper houses at a glance, and walks it. Materials: cliff of layered grey-violet rock with cracks, ledges and grass only where soil can stay; pink lime plaster faded by salt, patched and stained under the windows; timber silvered by sun, darker where hands and ropes touch it; piles with a wet tide band and barnacles; slate, shell and planks of uneven tone with moss on the shaded side, tarred boat hulls worn along the keel; damp sand darker near the water. Water: clear and shallow over sand, foam only where it meets stone, soft broken reflections. Construction must make sense: posts stand on rock, beams meet posts, stairs reach doors, boats rest on sand or float at the right depth, every rope is tied to something, and the small hoist on the lighthouse carries a pulley and an iron hook holding a supply basket. Light: warm late-afternoon sun, long soft shadows, cool sky fill, light haze over the far shore. Style: grounded painterly realism, slightly simplified large shapes, warm earthy palette, calm areas beside detailed ones, no outlines, no storybook line work. No people, no text, no signs, no logos, no watermark, no existing franchise designs, original design.
```

## Generazioni

Voto alla cieca: https://claude.ai/artifact/SMEnP4ZHHhan9yWWpVxbM3. Le lettere si abbinano ai modelli qui solo dopo il voto. Originali in `/mnt/project-files/test-modelli-narrows-2026-12-27/`. Prima di generare, il prompt del porto è stato corretto perché descrivesse davvero i tetti della tavola (ardesia, conchiglia, assi, scafi rovesciati).

| Modello | Job Wren (16:9) | Job porto (4:3) |
| --- | --- | --- |
| `muse_image_2_0` | `2870fd41-83bd-4338-ab3d-ec8015e3b6cd` | `33feb449-88e0-4c59-a918-5564afc18c53` |
| `nano_banana_3` | `a4638571-ba75-49ed-9f50-25d45304fd9d` | `8e01a85b-cbd3-40cb-aa20-5412f521fc5c` |
| `seedream_5_5` | `e4685037-1b6f-4791-aa3e-ae07b86abac9` | `ce550db3-87e6-47ee-81cd-6df3a255cca1` |
| `gpt_image_2_6` | `1ea594c1-13da-4512-9f2f-b27ca9ba2742` | `ae436a83-aa9d-460b-805e-edf50fef10fd` |
| `kling_image_4_0` | `465c9214-c46a-4de7-bd04-62e6996d5852` | `3e2f515d-46fa-46f2-a8f1-c9f71e6c6de9` |

## Voto

Da 1 a 5 per ogni immagine. Wren: volto, mani, stoffe, stessa persona in ogni vista, fedeltà al testo. Porto: stesso luogo della tavola, materiali, acqua, logica delle costruzioni, spazio per camminare, fedeltà al testo. Claude conta gli errori rispetto al testo; il voto sulla bellezza è di Valerio.

## Seconda prova: coerenza

Solo i due modelli migliori. L'immagine vincente di Wren diventa il riferimento e si chiede la stessa persona di tre quarti da dietro, con il braccio alzato. Due immagini, al massimo 4 crediti.

## Tavole di The Narrows: cosa si aggiorna

Guardate tutte e 25 il 27/12/2026. Percorsi sotto `assets/art/concept/`.

| Gruppo | Tavole |
| --- | --- |
| Prima, per l'angolo di 100 x 100 m (8) | `environments/09-narrows-porto`, `environments/narrows-estensione-3-terrazza`, `environments/narrows-dettagli-3-angoli`, `environments/narrows-dettagli-5-muri`, `environments/narrows-interni-concept`, `environments/props/narrows-barche-porto-sheet`, `variety-2026-12-24/narrows-1-rocce-terreni`, `variety-2026-12-24/narrows-5-rive` |
| Dopo, quando si estende al resto (10) | `environments/narrows-estensione-2-veduta`, `-4-osservatorio`, `-5-moduli`, `environments/narrows-interni-1-osservatorio`, `-2-veleria`, `environments/narrows-dettagli-1-negozi`, `-2-strumenti`, `-4-flora`, `variety-2026-12-24/narrows-2-alberi`, `-3-vita-villaggio` |
| Restano guida per la pianta (2) | `environments/narrows-estensione-6-mappa-corretta-e-veduta` (approvata), `environments/narrows-estensione-1-mappa` (superata dalla precedente) |
| Da parte: trama, oggetti di gioco (5) | `environments/narrows-banco-eclissi-concept`, `variety-2026-12-24/narrows-6-interno`, `variety-2026-12-24/narrows-4-raccoglibili`, `containers/09-narrows-famiglia`, `containers/10-narrows-nascondiglio` |

Prima di ridisegnare ogni tavola si controlla se quello che mostra ha senso: a cosa serve, chi la usa, come ci si arriva, cosa la regge.
