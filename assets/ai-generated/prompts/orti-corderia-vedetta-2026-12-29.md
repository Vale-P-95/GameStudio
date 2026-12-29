# Orti, corderia e capanna della vedetta: due tavole (29/12/2026)

`gpt_image_2_6`, 16:9, 4K (3840x2160), qualità high, 3,25 crediti a immagine: tre immagini, **9,75 crediti** sui 10 concordati con Valerio. Saldo dopo: 270,92. **Pareri di Valerio (29/12):** approvati i due riquadri in alto (orti e scesa) e tutta la tavola di materiali e oggetti; corderia con più spazio attorno ai sacchi, vedetta con gradini di pietra al posto della scala. Per questi due vale il grigio, non il disegno. Servono solo da guida per modellare, non entrano nel gioco.
Immagini e allegati: cartella condivisa del progetto, `porto-narrows/orti-corderia-vedetta/`.

| Tavola | Job | Allegati | Esito |
|---|---|---|---|
| Luoghi, prima | `07799db8-e107-435b-99f2-3e1226c9b67b` | tutti e sei, nell'ordine sotto | scartata: vedetta senza parapetto sul tetto e con acqua che cade col sole, scala che non porta a un varco, gancio della slitta dal lato sbagliato, sacchi macchiati, fagioli più alti del muro |
| **Luoghi, finale** | `35104b0b-185d-4798-8ccf-6b2fa48da170` | tavola prima; allegato 1; allegato 6 | approvati i due riquadri in alto |
| **Materiali e oggetti** | `793c17f9-ea34-4752-931b-821c45f1843b` | luoghi finale; allegato 4; allegato 6 | approvata |

## Allegati: chi decide cosa

1. **Quattro viste grigie dal gioco** (Godot, 1600x900 l'una, sagoma di 1,75 m): decidono inquadratura, misure, posizione e numero degli oggetti.
2. **Pianta dall'alto**: solo distanze, percorsi, vento. Mai disegnata nella tavola.
3. **Tavola veleria e locanda**: stile degli edifici vicini.
4. **Tavola dei materiali del porto**: pietra, legno, ardesia, tela.
5. **Tavola rupe e promontorio**: roccia, prato, erica, ginestrone, pini.
6. **Foglio di foto vere**: come funzionano le cose. Da Wikimedia Commons: `Inisheer_Gardens_2002_dry-stone_walls`, `Drystone_wall_step_stile_-_geograph.org.uk_-_5375197`, `Codfish_Drying_Flake,_Å_i_Lofoten_20150608_1`, `Alte_Seilerei_Lefken_Hohenlimburg`, `Freilichtmuseum_Hagen_Beige_Alert_79`, `The_Huer's_Hut_on_King_Edward_Crescent_-_geograph.org.uk_-_2510887`. Autori e licenze da completare (il sito limitava le richieste): fino ad allora il foglio non si pubblica nel repo.

## Da correggere quando si modella

- **Ruota della corderia:** la cinghia passa sul bordo della ruota, non sul mozzo; i tre ganci guardano verso la slitta, orizzontali, non pendono in basso. Vale la frase del prompt, non il disegno.
- **Slitta:** il gancio attraversa il montante in orizzontale e gira; nella tavola è un anello in cima.
- **Cono:** i tre capi corrono dentro le scanalature.
- **Sacchi:** telaio a due montanti come nella vista dei luoghi, non a uno.
- **Beccuccio del tetto della vedetta:** asciutto quando non piove.
- **Rastrelliere:** sei, staccate; due file da tre come nel grigio.
- **Torre della luce e tetti sullo sfondo** non fanno testo: vale il porto approvato.
- **Vasca:** la riempie una piccola sorgente che filtra dalla rupe dietro la strada, così l'acqua c'è anche col sole.

## Prompt della prima tavola dei luoghi

```text
Environment concept board for building a real-time 3D game level: the top of a sea cliff above a small medieval fishing harbour. One single 16:9 image made of FOUR equal 16:9 views in a two by two grid with thin plain light gaps. Realistic medieval fantasy, photographic in-engine quality of a high-end third-person action adventure, no drawn outline.

WHAT EACH ATTACHMENT DECIDES.
IMAGE 1 is a 3D blockout of the real level, same grid, same order: it alone decides camera, framing, proportions, distances, openings, free floor, position and number of every object. Turn each simple shape into the real thing: the pale box against the wall in the top right view is the stone trough, the green box in the top left view is the seaweed heap. The blue block figure is only a 1.75 m scale mark: do not draw it, put nothing in its place. Flat floors with a square grid are ground or paving to be made real.
IMAGE 2 is the plan from above, only for understanding where things are and how far: A gardens, B rope walk, C lookout, D sail loft, E inn, red dashes the paths, red triangle the climb, blue dot the rain trough, white arrows the sea wind. Never draw this plan, its letters or its lines.
IMAGE 3 decides the building style: the sail loft and the inn stand right beside these places; same grey rubble stone, hand-hewn dark oak, slate roofs, ochre sailcloth.
IMAGE 4 decides the finish of materials: grey stone, silver sea-weathered wood, slate, ochre canvas, dry half of each sample.
IMAGE 5 decides the ground: strata rock with yellow lichen, short windswept grass, thrift, heather, gorse, sea pines, trodden earth path.
IMAGE 6 are real photographs that show only HOW things work: dry-stone field walls against sea wind, steps made of long stones sticking out of a wall, fish racks, a rope walk with its travelling sledge, laid rope and wheel, a fish-spotter's coast hut. Take the working principle, never modern parts, paint, metal rails or buildings.

Every object has a user, a use and a place it would really stand; add nothing else, no decoration, no spare barrels, crates, baskets or tools. Empty floor in image 1 stays empty: it is the player's walking route, trodden and worn. Every load reaches the ground, ropes are tied at both ends, water has a way out. Clear late morning, sun from the left, steady wind from the sea.

TOP LEFT, THE INN GARDENS from the cliff road 4 m above. The innkeeper's family grows its food here, 19 m above the sea, so everything hides from the salt wind: three long low dry-stone walls 0.8 m high, flat coping stones, no mortar, each stopping short at alternating ends so that people walk through and the player can vault over. In the lee of each wall two long narrow raised beds of dark soil edged with small stones: sea kale and cabbages, leeks and onions, broad beans tied to short hazel sticks, never higher than the wall. Beside the first bed one low heap of dark seaweed carried up from the beach as manure. In front, six oak racks in two rows for drying fish. A stone parapet at the edge of the cliff with small drain holes at its foot, then open sea; slate roofs of the sail loft and the harbour light tower to the right, lower.

TOP RIGHT, THE SAME TERRACE AT EYE LEVEL, looking back at the 4 m dry-stone retaining wall that carries the cliff road with its low parapet; the tall plain grey masses above and behind the road are the living cliff of layered rock, 10 m high, no buildings on it. Left, the racks: two round oak posts and two rails each, 1.9 m high, braced and wedged with stones, split cod tied in pairs by the tail and hung over the rails, pale and stiff, all swinging the same way in the wind; the fishermen dry them here because the wind is constant and the smell stays away from the houses. Against the wall one rough stone trough, 2.2 m long, 60 cm high, fed by a stone spout in the wall above it: rain running off the road falls into it, the gardeners dip their water here, the overflow leaves by a notch in the rim and a shallow stone gutter toward the beds. Right of the trough the gardeners' short cut to the road, which is the player's climb: one vertical line of about ten long flat stones built through the wall and sticking out 25 cm, staggered left and right, tops worn smooth and paler by hands and boots, ending at a gap in the parapet. It must read at first glance as climbable by shape alone, without paint or marks. Bare trodden earth at its foot, where one drops and rolls.

BOTTOM LEFT, THE ROPE WALK, a straight strip 15 m long between the back wall of the sail loft on the left and the living cliff on the right: out of the wind, so the yarns do not tangle. The harbour makes here the ropes for boats, crane and nets. In the right foreground, exactly where the large plain box stands, the sledge: a low heavy oak frame on two wooden runners, loaded with three flat stones, with one turning iron hook in front; twisting shortens the rope and drags the sledge slowly forward, leaving two polished tracks in the earth. From it three taut hemp strands run straight back at waist height, resting in the notches of three low oak trestles, and close to the sledge they join into one thick new rope behind a grooved wooden cone. At the far end the wheel: a waist-high to head-high oak frame with one hand-cranked wooden wheel and three small iron hooks, standing dry under a small slate lean-to on two oak posts, its roof resting on the cliff and draining away from the wheel. Left of the walking strip a plain oak gallows of two posts and a beam, braced, feet in stone sockets: from it hang two long ochre sailcloth sacks full of tow, off the damp ground away from mice, bottoms at knee height, hung by one rope each so they swing; their middles are dented and scuffed because the sailmaker's boys punch them, and there the player tries the first blows. Free strip 1.5 m wide between sacks and rope.

BOTTOM RIGHT, THE LOOKOUT HUT on the pine headland, reached from the inn by a rope footbridge. From its roof a spotter watches for the dark shoals of fish and calls the boats out; the player climbs up to find his bearings over harbour, wreck and sea. A small square hut, 3.4 m by 3.2 m, thick rubble walls 2.5 m high with big corner stones, one low plank door on the left face; flat roof of heavy slate slabs on oak beams, slightly tilted, with one stone spout that throws the rain over the cliff side; all round it a solid stone parapet 1 m high with one gap, exactly where a fixed oak ladder leans on the right-hand wall, tied to two iron rings, rungs worn. On the parapet, one large curved ox-horn hangs from a peg by a leather strap: the call to the boats. Path of trodden earth to door and ladder, heather and thrift, the pines keep clear of ladder and view, sea horizon behind.

True local colours, open readable shadows, never gloomy; clear reading of path, climb, vault and ladder. Empty place: no people, no silhouettes, no animals, no birds, no creatures, no magic, no ink or black liquid, no glass, no metal pipes, no text, no letters, no numbers, no arrows, no logos, no watermark, no outlines, no sketch look, no vignette, original design.
```

## Prompt della correzione (tavola finale)

```text
IMAGE 1 is a finished environment concept board of four 16:9 views. Make the same board again: same two by two grid with the same light gaps, same cameras, same buildings, rock, sea, light, colours, materials and photographic finish. Change ONLY the points listed here, because in those points the objects would not work in reality. IMAGE 2 is the 3D blockout of the same four views: use it only for the shape of the lookout hut, bottom right. IMAGE 3 shows real photographs: use only the rope walk and the rope wheel, bottom row, to understand how a rope is made.

TOP LEFT, THE GARDENS. Keep everything. Only make all THREE low dry-stone garden walls readable, one behind the other, each with its two planted beds on the near side, and lower the bean sticks of the far bed so that no plant or stick stands higher than its wall: the wall is there to keep the salt wind off them.

TOP RIGHT, THE TROUGH AND THE CLIMB. Keep everything. Only the water: it is a small constant spring that seeps out of the cliff behind the road, so the stone spout gives a thin quiet trickle, a finger wide, and only a thin film leaves by the notch into the gutter. Keep the staggered projecting stones exactly as they are, up to the gap in the road parapet.

BOTTOM LEFT, THE ROPE WALK. Keep place, wheel, lean-to, trestles, gallows and light. Correct the rope and the sledge so that they work: the sledge is a low oak frame on two runners, with one short strong upright at its FAR end, the end that looks toward the wheel; through that upright passes one iron hook that can turn, pointing toward the wheel. The new thick rope is tied to that hook and runs from there straight toward the wheel, pulled tight at waist height, passing over nothing else. About two metres from the sledge, held on the thick rope, is the grooved wooden cone, as big as a melon: on the sledge side of the cone there is one thick laid rope, on the wheel side there are three separate thin taut strands, which run side by side in the notches of the three trestles and end on three small iron hooks on the wheel frame, one strand on each hook. No other rope anywhere, no strand going elsewhere. Behind the upright, on the near part of the sledge, lie three flat stones as weight, tied down with one cord; no hook and no rope at the near end. The two smooth tracks in the earth run in line under the runners, from the sledge toward the wheel. The two hanging sacks: plain clean ochre sailcloth with a softened, dented middle, slightly polished by use, no dark stains, no red marks.

BOTTOM RIGHT, THE LOOKOUT. The roof is a place where a person stands to watch the sea, so rebuild the top of the hut as in IMAGE 2: a flat roof of slate slabs, and all round its edge, standing on top of the walls, a solid rubble stone parapet one metre high with flat coping stones; on the right-hand face the parapet has one gap as wide as the ladder, and the oak ladder leans exactly there, its two side poles rising one metre above the roof floor inside the gap as handholds, its feet on bare trodden earth. Keep walls, big corner stones, the plank door on the left face. The ox-horn hangs by its strap from a peg on the inner side of the roof parapet, where the watcher stands, just visible through the gap beside the ladder; no horn on the outer wall. One short stone spout at the foot of the roof parapet on the far side, DRY, no water: it is a sunny day. Remove the low stone walls in front of the hut and in front of the ladder: open trodden ground leads freely to both the door and the ladder, only the parapet along the cliff edge behind and to the left remains. Heather, thrift and gorse only at the sides, never on the path.

Everything not listed stays identical. Realistic medieval fantasy, true local colours, open readable shadows. Empty place: no people, no silhouettes, no animals, no birds, no creatures, no magic, no ink or black liquid, no glass, no metal pipes, no text, no letters, no numbers, no arrows, no logos, no watermark, no outlines, no sketch look, no vignette, original design.
```

## Prompt di materiali e oggetti

```text
Material and prop reference sheet for 3D modelling, one 16:9 image, plain light warm-grey background, soft even studio light, no scene. It belongs to the top of a sea cliff above a medieval fishing harbour: the inn's vegetable gardens, a rope walk and a fish-spotter's lookout hut. IMAGE 1 shows these places: every object here is the same object seen there, same stone, same silver sea-weathered oak, same ochre sailcloth, now isolated and close enough to model. IMAGE 2 gives only the way materials are shown, flat swatches, and the finish of stone, wood, slate and canvas. IMAGE 3 are real photographs that show only how a rope walk, laid rope, fish racks and stones projecting from a wall work: never copy their modern parts, metal rails or buildings. Photographic realism of a high-end third-person action adventure: true weight, thickness, joints, tool marks, wear where hands, feet and ropes pass. Everything was made and repaired by the people of the harbour with hand tools: pegs, wedges, lashings, a few forged iron parts.

TOP QUARTER, one row of SIX flat square material swatches seen straight on, evenly lit, same size.
1. Dry-stone garden wall: flat grey stones laid without mortar, small wedging stones in the gaps, yellow and pale grey lichen, flat coping on top.
2. Garden soil of a raised bed: dark, crumbly, with shreds of dry seaweed and tiny shell fragments worked in, edged with small stones.
3. Trodden earth of the paths: pale brown, compact, small stones pressed in, a few flattened grass blades at one side.
4. Silver oak of posts and rails: open grain, long drying cracks, one side polished by hands.
5. Heavy ochre sailcloth: visible weave, one double seam with waxed thread, softened and slightly shiny where it is hit.
6. New laid hemp rope, three strands, golden, with short loose fibres, next to the same rope old and grey.

MIDDLE AND BOTTOM, NINE objects in three-quarter view, all standing on the same plain grey with a soft contact shadow, well separated, each complete, in true proportion to each other inside its row, arranged in two tidy rows.
MIDDLE ROW, THE ROPE WALK, five objects.
A. The rope wheel, 1.7 m high: oak frame on two feet, braced, one big wooden wheel with a hand crank, and in front of it a small oak head board with THREE forged iron hooks side by side; a thin cord belt goes from the rim of the wheel round the small wooden pulleys of the hooks, so that one turn of the wheel spins the hooks many times. Crank handle polished by hands.
B. The sledge, 1.3 m long: low oak frame on two runners worn shiny underneath, short braced upright at one end with ONE forged iron hook that turns in a hole through the wood, three flat stones as weight tied by one cord.
C. The laying cone, as big as a melon: pear-shaped hard wood with three smooth deep grooves along its sides; three thin strands enter the grooves on the wide side and leave the narrow side twisted together into one thick rope.
D. One trestle, waist high: two pairs of splayed legs and a top bar with three rounded notches polished by the strands, empty.
E. The hanging sack, 1.2 m long: ochre sailcloth filled tight with tow, neck gathered and bound by several turns of cord, one strong rope to an oak beam end above it, dented soft middle. This is where the player learns to punch: it must look heavy and able to swing.
BOTTOM ROW, GARDENS AND LOOKOUT, four objects.
F. One bay of the fish rack: two round oak posts wedged upright in a ring of stones, two rails lashed with cord into notches, four split dried cod hung in pairs tied by the tail, stiff and pale.
G. The spring trough against a short piece of wall: one block of rough stone hollowed by chisel, 2.2 m long, a stone spout in the wall above it with a thin trickle, a worn notch in the rim where the water leaves into a shallow stone gutter, a line of green only where it is always wet.
H. The climbing stones: a piece of dry-stone wall 2 m high with five long flat stones built deep through it and projecting 25 cm, staggered left and right a comfortable step apart, upper faces and front edges worn smooth and paler, so that they read as holds by shape alone.
I. The top of the lookout: a corner of the roof parapet with flat coping stones, slate slab floor sloping gently to a short stone spout, the gap in the parapet with the top of the oak ladder tied to two forged iron rings, its poles rising above the floor as handholds, and the ox-horn hanging by a leather strap from an oak peg on the inner side, polished at the mouthpiece.

Clean professional reference sheet, generous empty space, no object cut by the border, nothing added: no baskets, no barrels, no crates, no tools, no decorations. No people, no hands, no animals, no birds, no creatures, no magic, no ink or black liquid, no glass, no modern metal, no screws, no text, no letters, no numbers, no labels, no arrows, no logos, no watermark, no outlines, no sketch look, original design.
```
