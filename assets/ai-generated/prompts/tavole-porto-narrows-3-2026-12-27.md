# Ultime tavole del porto di The Narrows: come le vede il giocatore (27/12/2026)

Approvate da Valerio alle 19:39 UTC («Si procedi con la generazione»), dopo aver visto la [camminata nel modello grigio](https://claude.ai/artifact/3TaUXUDQRKiVgUw78MdX8q): 10,75 crediti. Il tramonto nell'arco si vede dalla terrazza delle reti, non dalla locanda. Nella stessa risposta approva la presa sulla spada di Wren rifatta, 0,25 crediti.

Allegati: immagine 1, porto approvato (`cdd89b23-ec95-45a3-854d-5bd79704e507`); immagine 2, guida grigia della tavola, resa da `tools/blender/narrows_porto/camminata.py` senza il personaggio. La tavola 3 ha anche quella delle tre case (`7355f605-db49-43aa-9951-7374ac959c36`).

## Base comune, in testa ai testi da 1 a 5

```text
Environment concept board for building a real-time 3D game level, a small medieval fishing harbour under a sea cliff. Realistic medieval fantasy, photographic in-engine quality of a high-end third-person RPG. Image 1 is the approved harbour: the only source for shapes, materials, colours and wear. Image 2 is a grey 3D blockout: it is the only source for camera position, framing, proportions, distances, walls, openings and free floor; follow it precisely and replace every grey box with the real structure of image 1. Materials: uneven grey stone, hand-hewn silver-grey oak with pegged joints, faded dusty rose lime plaster worn through to stone, sea-green painted wood, uneven grey slate with moss, hand-forged iron, hemp rope, ochre canvas. Every object has a use, stands where a worker would put it, against walls or in corners, and leaves the walking route free. Everything rests on something, water drains to the sea, every rope is tied at both ends. Lively natural light, open readable shadows, never gloomy, true local colours. Empty place: no people, no animals, no creatures, no magic, no glass panes, no text, no letters, no numbers, no arrows, no logos, no watermark, no outlines, no sketch look, original design.
```

## 1. Vista dall'alto

`gpt_image_2_6`, 2K.

```text
VIEW FROM ABOVE, one single 16:9 image, oblique aerial view from the open sea, 35 mm lens, same camera as image 2. Function: it fixes how all parts of the level fit together, so every stair, terrace and roof must be visible and connected.
From front to back: low-tide beach of ribbed wet sand on the right with one wooden sailing boat propped upright; stone quay with its stair and boat slipway; tide tower on its own rock at the left end of the quay, open lantern with a small fire; treadwheel crane under a slate roof on a round stone base; fish loggia with four arches; open double gate and straight stone stair behind it; two-arch boathouse. Above, the net terrace with its parapet, two see-through net racks and three joined houses of different height. Above them the sailmaker's loft with an open front and one ochre sail hanging from a beam over the sea side. On top the inn with a vine pergola, and the rope bridge between stone pillars to the headland with wind-bent pines and the great natural sea arch below. On the right a path leaves the inn terrace inland along the cliff.
Turn the grey blocks of rock into one natural cliff: layered grey rock, ledges, coarse grass, small wild flowers, a thin spring that ends in the quay drain. The buildings grow from the rock without gaps. Around it clear turquoise shallows, seaweed on the rocks, deep blue sea further out. Late clear morning, soft long shadows that explain heights.
```

## 2. Parte bassa

`gpt_image_2_6`, 4K.

```text
WHAT THE PLAYER SEES, LOWER HARBOUR. One 16:9 board of four equal 16:9 views in a two by two grid with thin plain light gaps, same order and same cameras as the four panels of image 2, 24 mm lens at about 2 m height, late bright morning, sun from the right. Function: they set the first minutes of play, each view must make clear where to walk next.
TOP LEFT, arrival from the beach: wet sand in front, the quay wall with a dark tide band and seaweed at its foot, the 2.5 m wide stone stair going straight up, worn hollows in the steps, the open oak gate and the climbing stair in line behind it, roofs above on both sides.
TOP RIGHT, on the quay: 10 m of broad uneven paving, free in the middle, treadwheel crane under its slate roof on a round stone base, tide tower behind it at the edge of the sea, arches of the fish loggia on the right, one oak leaf of the gate close by on the right edge, sea horizon on the left.
BOTTOM LEFT, looking back along the quay from the crane: low parapet over the water on the left, plastered end wall and arches of the loggia, open gate further on, great wooden treadwheel and its stone steps on the right, workbenches kept inside the arches along the side walls.
BOTTOM RIGHT, the stair beyond the gate: 3 m wide stone stair between a plastered wall on the right and the loggia roof on the left, one landing with the plank door of the salt store at the left, small hanging oil lantern on an iron bracket, green-doored house at the top, a strip of sky.
```

## 3. Parte alta

`gpt_image_2_6`, 4K.

```text
WHAT THE PLAYER SEES, UPPER HARBOUR. One 16:9 board of four equal 16:9 views in a two by two grid with thin plain light gaps, same order and same cameras as the four panels of image 2, 24 mm lens at about 2 m height. Image 3 shows the three houses in detail. Function: each view is a reward for the climb and shows the next goal.
TOP LEFT, net terrace at SUNSET: a stone parapet runs along the left, the corner of the tall plastered house stands on the right, and across the water the great natural sea arch in the headland. The low sun stands exactly behind the arch: warm golden light pours through the opening, makes a bright path on the sea and touches the parapet and the paving; violet-blue open shadows, pines on top, rope bridge high on the right. The opening is wide and clear, sky and sea visible through it.
TOP RIGHT, sailmaker's loft, late morning: broad gable end of the long low loft with stone base, silver-grey oak boards, slate roof, one wide plank door with a worn stone step; stone parapet and roofs of the houses below on the left, natural cliff with grass on the right, a rolled ochre sail on two trestles against the wall.
BOTTOM LEFT, inn terrace, late afternoon: long paved terrace, low sea parapet on the left, vine pergola with two oak tables and benches under it, the two stone pillars of the rope bridge at the far end, pines beyond, on the right the plastered inn wall with an open door and two barrels against the wall; 3 m of free floor in the middle.
BOTTOM RIGHT, crossing the rope bridge, late afternoon: 1.8 m wide oak planks lashed close together with thick hemp rope, two thick hand ropes with vertical ties, gentle sag, two sturdy stone pillars with iron rings on the far bank, path into short coarse grass, wind-bent pines, bright sea far below on both sides.
```

## 4. Entrare negli edifici

`gpt_image_2_6`, 2K.

```text
ENTERING THE BUILDINGS. One 16:9 board of four equal 16:9 views in a two by two grid with thin plain light gaps, same order and same cameras as the four panels of image 2, 24 mm lens at about 2 m height, just inside each open door, looking in. Function: rooms where a third-person player moves easily, high ceilings, wide free floor, furniture along the walls, one clear focus in each room. Daylight comes from the door behind the viewer and from unglazed shuttered openings, warm bounce light, every corner readable.
TOP LEFT, fish loggia: open vaulted hall behind the arches, stone floor with a shallow drain groove to the sea, long gutting bench against the side wall, row of salt barrels along the back wall, baskets on iron hooks, oak beams.
TOP RIGHT, boathouse: tall space open to the oak roof trusses, a small rowing boat half planked on its cradle on the right, long planks on a rack on the left, tools in order on the back wall, curls of wood shavings under the boat only.
BOTTOM LEFT, fisherman's house: one room 7 m deep, bench and long table on the left, stone hearth with a small fire and an iron hood that leads into a chimney on the back wall, box bed with a wool curtain in the corner, folded nets on a shelf, big cupboard on the right, rose plaster and oak posts.
BOTTOM RIGHT, inn: large hall, solid oak counter at the back with barrels on cradles and clay jugs on shelves behind it, one long table with benches on the left, broad stone fireplace on the right, big beams, one iron ring chandelier with candles, hanging herbs.
```

## 5. Dove finisce la zona

`muse_image_2_0`, 2K.

```text
WHERE THE PLAYABLE AREA ENDS. One 16:9 board of two equal views side by side with a thin plain light gap, same order and same cameras as the two panels of image 2, 24 mm lens at about 2 m height, late bright morning. Function: the player understands at a glance, without invisible walls, that the way stops here for a natural reason, and still sees an inviting land beyond.
LEFT, the far end of the beach: ribbed wet sand narrows between the cliff on the left and the sea; the way is closed by a natural fall of huge rounded boulders with seaweed and barnacles, taller than a person, waves breaking around them; beyond, a second bay with pale cliffs and green hills in soft sea haze.
RIGHT, the inland road: a paved cliff road 3 m wide, rock wall on the left, low stone parapet on the right; ahead it is closed by a sturdy closed oak double gate in a stone gatehouse arch built from the rock face to the parapet, heavy bar across it, moss on the threshold showing it is seldom opened; above and beyond it the road can be seen winding up through green pastures with drystone walls to a distant wooded pass.
```

## 6. Wren, presa sulla spada

`muse_image_2_0`, 2K. Allegati: mani, piedi e stivali di Wren (`434cc006-b96d-4320-a9b2-967afd5be1e2`), spada definitiva (`ae0605ec-9e65-42ee-83dc-0e16fcfe93fd`), vestito indossato (`2e357026-9ddb-4125-a6ac-56f6e3e97b0b`).

```text
Hand grip reference sheet for modelling and animating the protagonist of a realistic medieval fantasy game, one single 16:9 plate on a plain even neutral mid-grey background. Image 1 gives the skin and hands of the young man; ignore the way it shows the held object, which is wrong. Image 2 is the exact object he holds. Image 3 gives his leather bracer and rolled jacket sleeve. Do not draw whole figures.

The object has one simple order from end to end: bronze pommel, short wrapped grip 17 cm long, bronze guard, then bare dark steel leaf-shaped blade up to the point. There is exactly one pommel and one grip. The wrapping exists only between pommel and guard. After the guard there is only bare flat steel, and no hand ever touches the steel.

Layout: four large pictures in two rows of two, equal scale, generous space, forearms included. In every picture the object is shown complete, from pommel to point, inside the frame.
Top left: right hand closed around the grip, seen from the back of the hand; four knuckles in a row, index finger touching the guard, pommel just visible below the little finger, blade pointing straight up.
Top right: the same grip seen from the palm side: fingertips and thumb closing over the wrapping, blade pointing straight up.
Bottom left: both hands on the grip, right hand against the guard, left hand with the leather bracer just below it, its last two fingers partly on the pommel, blade pointing up to the left.
Bottom right: relaxed carry, right arm hanging at the side, wrist soft, fingers closed around the grip, blade pointing down and slightly forward.

Exact anatomy: four fingers and one thumb on every hand, three joints per finger, natural pressure of the skin against the wrapping, light veins, clean short nails. Flat soft even light, no hard shadows, true colours, photographic realism. No face, no whole body, no gloves, no text, no letters, no numbers, no arrows, no logos, no watermark, no outlines.
```

## Risultati

Pagina: https://claude.ai/artifact/JsJa3Kaj5N2getLyQH3SYh. Originali nella cartella condivisa `porto-narrows/tavola3-*.png` e `wren/tavole-definitive/8b-presa.png`. Spesa 11 crediti, saldo 109,42. Tavole 1-5 approvate da Valerio il 27/12/2026. La 6 no: polso innaturale a sinistra e manico troppo lungo a due mani.

| Tavola | Job | Da correggere nel modello |
|---|---|---|
| 1 Dall'alto | `e0b2f6c3-076d-4d0b-9322-1f1533c9e907` | casetta di troppo accanto al ponte; banchi sotto gli archi |
| 2 Parte bassa | `3075bc47-eaf5-4f0d-a6de-90810e1adc79` | botti e banchi fuori dal passaggio |
| 3 Parte alta | `1f8bf67e-9611-4de2-b358-0d4ed29e425d` | allargare il foro dell'arco per il sole al centro |
| 4 Interni | `3ed5cfa1-757f-4ed2-a0ca-26a745de12c0` | niente vetri alle finestre, solo ante |
| 5 Confini | `d5adc11d-cd35-4343-9e3c-6824ab6b770e` | sbarra del portone dall'altro lato; massi irregolari e senza varchi |
| 6 Presa sulla spada | `0580a0bd-a018-4478-88ab-a6b841b33390` | a due mani l'impugnatura è più lunga del vero: la sinistra si appoggia sul pomolo |
