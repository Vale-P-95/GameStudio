# Tavole di piante e rocce del porto di The Narrows (28/12/2026)

**Stato: approvate da Valerio il 28/12 alle 11:08 UTC** ("Sì, genera le quattro tavole"), con i pini del promontorio quasi dritti (11:09 UTC). Tetto dato da lui: 20 crediti in tutto, rifacimenti compresi.

- Modello: `gpt_image_2_6`, qualità alta, 16:9, 4K, lo stesso delle ultime tavole del porto approvate. Preventivo del 28/12: 13 crediti per le quattro (3,25 l'una); restano 7 crediti, cioè due rifacimenti. Saldo letto: 330,17. Preventivo e saldo si rileggono prima di lanciare.
- Immagine 1: porto approvato (`cdd89b23-ec95-45a3-854d-5bd79704e507`).
- Immagine 2: guida grigia della tavola, resa da `tools/blender/narrows_porto_verde/verde.py` senza il manichino (tavola 1 `marea`, 2 `banchina`, la scala fra le case e la veleria, 3 `promontorio`).
- Immagine 3: foglio unico delle 16 foto vere (`8b1553e1-c32f-4ff0-81d1-cec8dbb28833`), quattro per riga: fuco, ascofillo, ulva, alga rossa; balani, lichene nero, giallo, grigio; muschio, armeria, finocchio marino, felce marina; festuca, ginestrone, erica, pino.
- Guide grigie caricate: `342a2139-10a8-4ac8-bdc5-43f649dc2cfb` (1), `78107562-78b6-4086-92f4-57404c63c2c6` (2), `f166a789-256b-4ec9-908d-5aaa29869999` (3). La tavola 4 non ha guida grigia: riceve solo porto e foto.
- Funzione: guida per modellare e per il confronto finale. Le tavole non diventano texture.

## Base comune, in testa a ogni testo

```text
Environment concept board for building a real-time 3D game level, a small medieval fishing harbour under a sea cliff on a cool Atlantic coast. Realistic medieval fantasy, photographic in-engine quality of a high-end third-person RPG. Image 1 is the approved harbour: the only source for stone, masonry, materials, colours and wear. Image 2 is a grey 3D blockout: the only source for camera position, framing, proportions, and for WHERE each plant and rock stands; its flat colours only tell groups apart, replace them with real plants and rock. Image 3 is a grid of sixteen photographs of the real species, four per row: bladder wrack, knotted wrack, gutweed, carrageen; barnacles, black lichen, yellow lichen, grey lichen; wall moss, sea thrift, rock samphire, sea spleenwort; red fescue, western gorse, bell heather, maritime pine. It is the only source for the shape, leaf, growth habit and true colour of each plant; do not copy its backgrounds. Botanical truth first: every plant grows from a crack, a ledge, a mortar joint or a pocket of soil that is visible, never glued on bare smooth stone. Natural uneven spread, dense where water and soil collect, bare where people walk or waves scour. Steps, paving and paths stay free of plants. Rock is layered grey sandstone with tilted strata, sharp fresh breaks and rounded worn edges, wet and dark near the water, pale and dry above. Lively natural light, open readable shadows, never gloomy, true local colours. Empty place: no people, no animals, no creatures, no magic, no tropical plants, no palms, no cactus, no garden flowers, no text, no letters, no numbers, no arrows, no logos, no watermark, no outlines, no sketch look, original design.
```

## 1. Linea di marea

```text
TIDE LINE, one single 16:9 image, same camera as image 2, about 1.6 m above the wet sand, 28 mm lens, low tide, bright late morning after a wave has drained, sun from the right. Function: it fixes the order of the bands from sea to dry stone, so each band must be clearly readable and follow one level line around every boulder, rock shelf and the foot of the quay wall.
From the water upward: clear shallow sea; olive-brown bladder wrack with paired air bladders and a midrib, 15 to 90 cm, lying flat and glossy over the boulders and pointing downhill; on the sheltered quay wall long hanging strands of knotted wrack up to 1 m with single egg-shaped bladders; above them a pale rough belt of barnacles 5 to 15 mm wide with a few limpets; then a thin matt black lichen belt 30 to 60 cm high like a tar stain with soft broken upper edge; then dry pale stone with small yellow and grey lichen rosettes.
In front a flat rock shelf with two still tide pools: transparent water with a crisp reflection of the sky, dark red-purple fan-shaped carrageen tufts at the rim under water. Bright green thread-like gutweed ONLY low down, wet and lying flat, in the narrow trickle below the drain mouth in the quay wall, never above the black band, never on dry stone or on top of a boulder, and a little in one pool. Five different boulders 0.5 to 3 m, each half sunk in sand with a scoured hollow and a small puddle around its foot, cobbles and broken shells gathered in the lee side, a few torn brown fronds along the last wave line.
```

## 2. Scala e muri

```text
STAIR AND WALLS, one single 16:9 image, same camera as image 2, eye height 1.9 m, 24 mm lens, soft clear late morning, sun from the left so that the right wall is lit and the left wall is in open shade. Function: it shows how plants age the masonry without hiding it and without blocking the climb.
A 2.5 m wide grey stone stair climbs in several flights between two high stone walls towards the upper cliff. The middle of every step is completely bare, hollowed and polished by feet; only in the corners where tread meets wall there are thin lines of short moss and a few small tufts of coarse grass. Lit right wall: small orange-yellow and pale grey lichen rosettes 2 to 12 cm, denser on the coping stones; from a few deep mortar joints rock samphire clumps 20 to 40 cm, fleshy blue-green narrow forked leaflets and flat yellow-green flower heads, stiff woody base, hanging slightly outward; two or three low cushions of sea thrift with fine dark green leaves and round pink heads on 15 cm stems.
Shaded left wall: velvety olive-green wall moss cushions 1 to 4 cm in the horizontal mortar joints with fine upright reddish stalks, a few pale grey lichens, small tufts of sea spleenwort, leathery glossy dark green once-divided fronds 10 to 25 cm, growing out of damp cracks and arching down. One dark damp streak below a stone drain hole. At most one tenth of the walls is covered, the masonry stays the subject. Every flight is joined to the next by a proper stone landing, no gaps, no black openings.
```

## 3. Rupe e promontorio

```text
CLIFF TOP AND HEADLAND, one single 16:9 image, same camera as image 2, 24 mm lens, late clear afternoon, warm low sun from the sea on the left, steady wind from the sea toward the land. Function: it fixes the growth from bare spray-washed rock up to the pines, and the direction of the wind, visible only in grass and low shrubs. The upright pines of image 2 override the bent pines of image 1.
Layered grey rock with tilted strata that break into real ledges 20 to 80 cm deep. Nearest the edge almost bare, with yellow lichen and thrift cushions in cracks; one or two samphire clumps in sunny cracks. On the ledges tufts of fine red fescue 15 to 50 cm with last year's straw-coloured blades at the base, all combed toward the land. On the broad top low dense western gorse 30 to 90 cm, dark green spines with golden-yellow flowers, clipped by salt wind into smooth low cushions, mixed with bell heather 20 to 45 cm in purple-pink flower; between them thin turf and bare rock. Four healthy maritime pines 6 to 9 m, each different, with ALMOST STRAIGHT UPRIGHT trunks: at most a slight natural tilt of 3 to 6 degrees, different for each tree, no bent, twisted, curved or flag-shaped trees; deep plated red-brown bark, roots gripping the cracks, branches all around the upper half of the trunk, full rounded crowns in loose layers, long paired needles in open tufts through which the sky is visible.
Loose stones and earth collect in the hollows. A worn path 2 m wide with short dry grass at its edges winds between the pines. Sea horizon behind, gentle haze.
```

## 4. Tavola dei dettagli

```text
DETAIL SHEET, one 16:9 board, plain neutral mid-grey background, soft even daylight from the upper left with one soft contact shadow, orthographic look, 85 mm lens, no perspective distortion. Function: modelling reference, every item must be complete, separate, in focus, uncropped, not overlapping, with its real base (rock crack, mortar joint or soil pocket) included.
Four horizontal rows with thin light gaps.
ROW 1, tide plants, side view: bladder wrack clump with holdfast on a stone, hanging knotted wrack, gutweed tuft, red carrageen tuft, a hand-size stone with barnacles and limpets.
ROW 2, crack plants, side view and next to each a close view of leaf and flower: sea thrift cushion, rock samphire, sea spleenwort, wall moss cushion on a mortar joint, a stone with the black, yellow and grey lichens one above the other.
ROW 3, cliff-top plants at one common scale: three tufts of red fescue of different height, two wind-cut gorse cushions, two bell heather cushions, one whole almost straight upright maritime pine at reduced scale with a close view of its bark plates and one needle tuft.
ROW 4, rocks: five boulders of clearly different shape with the dark tide band at the same height, one piece of stratified ledge, a group of cobbles, a flat shelf with one pool, a corner drift of gravel and broken shells.
Species shapes and colours exactly as in image 2.
```

## Controlli prima di mostrarle

Fasce nell'ordine giusto e alla stessa quota; ogni pianta esce da una fessura o da terra; niente piante sui passaggi; vento in una sola direzione su erba e cuscini; pini quasi dritti (Valerio, 28/12); nessuna scritta; sulla tavola 4 pezzi interi e separati. Quello che non passa si rifà una volta sola, dentro il tetto.

## Esito (28/12/2026)

13 crediti, saldo dopo 317,17. File in `porto-narrows/piante-rocce/` della cartella condivisa del progetto.

| Tavola | Job | Che cosa si usa | Che cosa non si copia |
|---|---|---|---|
| 1 | `320c4655-9a43-4545-a256-3e68b3b876ef` | ordine delle fasce, scolo con ulva adagiata, massi affondati, pozze | ruota della gru in pietra, erica e ginestrone sulla banchina, patelle troppo grandi |
| 2 | `979bfdbd-2221-4ea9-aa56-9cd72edc0bd5` | finocchio marino, licheni, muschio nelle fughe, gradini nudi al centro | la felce, qui di un'altra specie: vale quella della tavola 4 |
| 3 | `0e4c48c1-98e8-4387-95b8-1bb5c15b605a` | pini quasi dritti, erba mossa dal vento, cuscini di erica e ginestrone, sentiero | i grumi chiari sulla roccia in basso a sinistra, simili a balani |
| 4 | `c433c488-e0c2-47aa-bee9-4ff9bd85f363` | forme di ogni pianta e roccia, felce marina | il finocchio marino, che qui torna simile alla salicornia: vale quello della tavola 2 e la foto vera |
