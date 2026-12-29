# Tavole delle tre zone nuove del porto di Narrows (28/12/2026)

`gpt_image_2_6`, 16:9, 2K, qualità high, 2 crediti a immagine. Quindici immagini, 30 crediti (14 per le tavole d'insieme sui 20 concordati, 6 per tre tavole di dettaglio sui 12, 10 per il relitto sui 10). Tutte approvate da Valerio il 28/12: cantina, cava e pineta alle 16:25, secca e relitto alle 16:56.
Ordine scelto da Valerio: grigio percorribile, tavole d'insieme, dettagli. Guide: scatti del grigio senza Wren, montati nella griglia della tavola (`guida-a/b/c.jpg`).

| Tavola | Job | Allegati (immagine 1, 2, 3) | Esito |
|---|---|---|---|
| Cantina, prima | `3fc02b83-1869-4bf1-b236-2da464249124` | guida a; porto dall'alto `e0b2f6c3-076d-4d0b-9322-1f1533c9e907`; interno rimessa `edbfb38d-018c-4c65-b93a-c57e95d7c89f` | scartata: manca il contrappeso, quindi niente regge la pedana |
| **Cantina, finale** | `eff38473-22d2-44ea-9d8e-630d7289970f` | tavola prima; guida a | approvata da Valerio il 28/12, 16:25 |
| Cava e pineta, prima | `b213775f-9ab6-4855-a088-fa91a6527a62` | guida b; porto dall'alto; rocce e piante `d993468d-3c5e-487e-ae87-f5e1b5367739` | scartata: due funi, manca la piazzola di chi aspetta, tettoia che scarica sull'operaio |
| **Cava e pineta, finale** | `c94b1da4-d1a6-4146-8535-5e7463bffc58` | tavola prima; guida b | approvata da Valerio il 28/12, 16:25 |
| Secca, prima | `8981ce1b-9755-454b-a10f-9446ec5f08d0` | guida c; porto dall'alto; rocce e piante | scartata: poppa come una cassa, prua come una barchetta, fune senza uso |
| Secca, seconda | `ca74c0c3-dbe0-4852-b979-08b042797464` | tavola prima; guida c; porto dall'alto | scartata: scala dalla banchina, nasse sparite, fune con un tratto cieco |
| **Secca, finale** | `ed8aaeee-89ff-4af7-8b83-e108feb11b76` | tavola seconda; guida c | approvata da Valerio il 28/12, 16:56 |
| **Dettaglio cantina** | `2537d419-cff5-43db-bc0b-4bc9181917f4` | cantina finale; barche e attrezzi `7ce6098b-5125-46b2-a7a3-069da58bc76d`; materiali `9fc8b034-36a7-4054-baf5-e418972485b4` | approvata da Valerio il 28/12, 16:25 |
| **Dettaglio cava e pineta** | `816c2c20-d712-4412-90f0-7edf966a02fa` | cava finale; barche e attrezzi; materiali | approvata da Valerio il 28/12, 16:25 |
| Relitto esterni, prima | `31420c20-fd2a-496c-b73a-61221d665631` | viste grigie della nave di 29 m (`guida-relitto-e`); secca finale | porta dal lato sbagliato, cabina senza parete |
| Relitto esterni, seconda | `e1e8f0f2-3d88-487c-97c8-e0b0b7d94c0d` | prima; viste grigie | buone tre viste su quattro; in alto a sinistra il ponte sparisce |
| Relitto esterni, terza | `8bde5bc6-2953-476c-9615-51358f926d39` | prima; viste grigie | buona la vista in alto a sinistra, fune fuori posto |
| **Relitto esterni, finale** | montaggio senza crediti: seconda, più la prima vista della terza con la fune della prima | - | approvata da Valerio il 28/12, 16:56 |
| **Relitto interni** | `91b7a748-f2e5-4592-a89f-6fd3a2fcac48` | viste grigie degli interni (`guida-relitto-i`); esterni, prima | approvata da Valerio il 28/12, 16:56 |
| **Relitto materiali e oggetti** | `cad03b70-4306-4ba1-8444-4eee19e6ba43` | esterni, seconda; interni; dettaglio cantina | approvata da Valerio il 28/12, 16:56; tolta una striscia sbagliata sul bordo alto |
| **Dettaglio secca** | `19ec3ab3-5218-4c9f-b77d-78701f823749` | secca finale; dettaglio cantina | approvata da Valerio il 28/12, 16:56 |

**Quando si modella:** correzioni, materiali e ordine stanno in [costruire-le-zone.md](../../../design/levels/narrows/costruire-le-zone.md). In più: le case del porto sullo sfondo della secca non fanno testo, vale il porto approvato. Nasse: si usa il modello già approvato nella tavola degli attrezzi. Il ceppo del freno va contro la ruota piccola dell'argano.
Le materie nuove sono sei: roccia con sale, roccia di marea con cirripedi, fronte e suolo di cava, ardesia spaccata, terra con aghi. Lastre, quercia, ferro, corda e tela sono quelle del porto; la corteccia di pino si confronta prima con quelle che abbiamo.
**Tolti dagli elenchi di partenza:** scaffali del pesce salato e sacchi di sale (in una grotta umida si guastano: il pesce sta nell'affumicatoio, il sale in botti sollevate), vetro smerigliato (nessuno lo usa), pece nera lucida (si confonde con l'inchiostro: è bruna come miele bruciato).

## Prompt delle prime tavole

### Cantina del mare

```text
Environment concept board for building a real-time 3D game level: a small medieval fishing harbour under a sea cliff. One single 16:9 image made of FOUR equal 16:9 views in a two by two grid with thin plain light gaps. Realistic medieval fantasy, photographic in-engine quality of a high-end third-person RPG. IMAGE 1 is a 3D blockout of the real level, same grid, same order: it is the only source for camera, framing, proportions, distances, openings, free floor and the position and number of every object. Follow it precisely, view by view, and turn each simple grey shape into the real thing, made by hand and worn by use. IMAGE 2 is the approved harbour this place belongs to: same rock, same grey rubble stone, hand-hewn oak, dark slate roofs, hand-forged iron, hemp rope, same clear sea; take the material language, never copy its buildings into places where image 1 has none. IMAGE 3 gives only the level of realism and the finish of surfaces, never its layout or objects. Every object has a use and stands where the person who works here would reach for it; add nothing else, no decoration, no spare barrels, crates or cranes. The empty floor of image 1 stays empty: it is the walking route. Real construction: every load reaches the ground, beams rest on stone, joints are pegged, ropes are tied at both ends, water has a way out. Rock is one irregular natural mass with strata, ledges and cracks, never a flat box. Worn and smooth where feet and hands pass, rougher elsewhere. THE SEA CELLAR. A natural sea cave under the inn, 20 m deep, 13 m wide, vault 8 to 10 m high, floor levelled by hand 1 m above the water. Small boats bring salt, wine and flour in from the sea out of the wind; a goods hoist lifts them 22 m to the inn yard. Identity: cool blue-green daylight reflected from the water against small warm lantern pools.
TOP LEFT, the whole cave seen from its inner end: two thick natural rock pillars left standing by the diggers carry the vault, wide at foot and head, free passage between them; worn slate paving that slopes gently to the boat basin so that seepage drains into the sea; far away the bright low water opening, rippling light on the vault; two iron lanterns hung from iron hooks on the walls, near the entrance and near the hoist.
TOP RIGHT, the outside from the sea: a sheer strata cliff with two separate openings, left the low boat mouth with sea running in, right the taller entrance for people reached by a natural rock ledge half a metre above the water, trimmed flat on top, three worn steps at its end; dark tide band with barnacles and brown seaweed only up to the high-water line, dry pale rock above; warm light inside.
BOTTOM LEFT, the landing: left, the square-cut boat basin with one small open rowing boat afloat, bow and stern lines to two short oak mooring posts on the edge; centre, the hoist: a flat oak platform 3 m wide, level with the paving, standing in a square shaft cut upward into the rock, two oak guide rails pegged to the shaft walls, four hemp ropes from the corners joining into one thick lifting rope, one endless thinner hand rope beside it which the rider pulls to move, a long stone counterweight in its own groove; right, two upright salt barrels on two low oak bearers off the damp floor, lantern above.
BOTTOM RIGHT, the head of the hoist in the open inn yard above: a small rubble-stone shed built against the cliff, open at the front, slate lean-to roof; inside, an oak beam across the two side walls with one large wooden pulley wheel, the thick rope running straight down the dark square shaft, a hinged oak safety bar across the opening; level flagstones, sea horizon on the left, clear late morning.
True local colours, open readable shadows, never gloomy. Empty place: no people, no animals, no creatures, no magic, no ink or black liquid, no glass panes, no metal pipes, no text, no letters, no numbers, no logos, no watermark, no outlines, no sketch look, no vignette, original design.
```

### Cava e pineta

```text
Environment concept board for building a real-time 3D game level: a small medieval fishing harbour under a sea cliff. One single 16:9 image made of FOUR equal 16:9 views in a two by two grid with thin plain light gaps. Realistic medieval fantasy, photographic in-engine quality of a high-end third-person RPG. IMAGE 1 is a 3D blockout of the real level, same grid, same order: it is the only source for camera, framing, proportions, distances, openings, free floor and the position and number of every object. Follow it precisely, view by view, and turn each simple grey shape into the real thing, made by hand and worn by use. IMAGE 2 is the approved harbour this place belongs to: same rock, same grey rubble stone, hand-hewn oak, dark slate roofs, hand-forged iron, hemp rope, same clear sea; take the material language, never copy its buildings into places where image 1 has none. IMAGE 3 gives only the level of realism and the finish of surfaces, never its layout or objects. Every object has a use and stands where the person who works here would reach for it; add nothing else, no decoration, no spare barrels, crates or cranes. The empty floor of image 1 stays empty: it is the walking route. Real construction: every load reaches the ground, beams rest on stone, joints are pegged, ropes are tied at both ends, water has a way out. Rock is one irregular natural mass with strata, ledges and cracks, never a flat box. Worn and smooth where feet and hands pass, rougher elsewhere. THE SLATE QUARRY AND ITS PINE GROVE, on top of the cliff above the harbour. Here the harbour cuts the slate for its roofs and paving, and boils pine pitch for its boats. Identity: open sky, blue-grey slate split in clean flat layers, pale stone dust, dark green sea pines, sea always in view. Clear dry morning, sun from the left.
TOP LEFT, the quarry from the road above: a wide levelled quarry floor 5 m below, reached by a long ramp along the wall in the right foreground; stepped quarry faces with horizontal strata and straight wedge marks; five squared slate blocks waiting, one low open shelter against the wall; the seaward edge is only a low rough bank of waste stone, where rubble is tipped, and beyond it beach and open sea.
TOP RIGHT, the head of the block slide: in the foreground the brake winch, a thick horizontal oak drum on two heavy oak trestles wedged into sockets cut in the rock, hemp rope wound on it and running straight ahead down the slide, one long wooden brake lever; beyond it a smooth worn slate ramp 4 m wide goes down to the boathouse yard with two shallow parallel grooves rubbed by the sledges; left a knee-to-waist-high wall of waste stone and then the grassy spoil slope toward the sea, right the tall cut rock face in irregular steps with a small standing bay where a worker waits while a block passes.
BOTTOM LEFT, the working floor: two big slate blocks set on short timber rollers, iron wedges in a line across one of them, thin split slates stacked upright on edge; behind, the splitters' shelter: four oak posts on stone feet, slate roof sloping away from the workers, one low bench with a mallet and a broad chisel; shallow gutter along the wall leading rain to the seaward edge.
BOTTOM RIGHT, the pine grove on a flat rock terrace: left foreground one small pitch kiln, a waist-high-to-shoulder-high cone of clay and stone with a low fire mouth and a stone runnel leading to one clay pot, bare swept ground around it against fire; wind-bent sea pines with real roots gripping the rock, thin soil, needles; path between them; at the end a closed heavy plank gate in a stone arch built between two rock walls, the end of the road; low parapet on the right.
True local colours, open readable shadows, never gloomy. Empty place: no people, no animals, no creatures, no magic, no ink or black liquid, no glass panes, no metal pipes, no text, no letters, no numbers, no logos, no watermark, no outlines, no sketch look, no vignette, original design.
```

### Secca del relitto

```text
Environment concept board for building a real-time 3D game level: a small medieval fishing harbour under a sea cliff. One single 16:9 image made of FOUR equal 16:9 views in a two by two grid with thin plain light gaps. Realistic medieval fantasy, photographic in-engine quality of a high-end third-person RPG. IMAGE 1 is a 3D blockout of the real level, same grid, same order: it is the only source for camera, framing, proportions, distances, openings, free floor and the position and number of every object. Follow it precisely, view by view, and turn each simple grey shape into the real thing, made by hand and worn by use. IMAGE 2 is the approved harbour this place belongs to: same rock, same grey rubble stone, hand-hewn oak, dark slate roofs, hand-forged iron, hemp rope, same clear sea; take the material language, never copy its buildings into places where image 1 has none. IMAGE 3 gives only the level of realism and the finish of surfaces, never its layout or objects. Every object has a use and stands where the person who works here would reach for it; add nothing else, no decoration, no spare barrels, crates or cranes. The empty floor of image 1 stays empty: it is the walking route. Real construction: every load reaches the ground, beams rest on stone, joints are pegged, ropes are tied at both ends, water has a way out. Rock is one irregular natural mass with strata, ledges and cracks, never a flat box. Worn and smooth where feet and hands pass, rougher elsewhere. THE REEF AND THE WRECK, a flat rock shelf half a metre above the water off the harbour, where an old wooden trading ship was driven aground years ago and broke in two. The harbour people took its rigging and good planks and use the dry stern hold to store crab pots. Identity: silver weathered wood, wet dark rock, white foam, big sky. Clear afternoon, sun from the left.
TOP LEFT, the whole reef from the open sea: a long curved flat shelf of dark strata rock with a ring of big jagged outer rocks that break the waves; on it the stern half of the ship, 13 m long, upright and slightly tilted, wedged between rock ledges and shored with a few thick timbers, one broken leaning mast with one bare yard and no sail; the separate smaller bow half lying further along; behind, the approved harbour: a natural rock arch joined to a headland, a long stone stair of three flights cut down the headland to the shelf, the stone light tower, slate-roofed houses, beach.
TOP RIGHT, the way in: the tall flat stern of the ship seen from the foot of the stair, weathered clinker planks on heavy oak frames, rusty iron nails, a rectangular opening at ground level where three planks were taken away, daylight visible right through the hull; seaweed and barnacles only on the lowest planks; the mast above; tower and beach far left; shallow pools in the rock.
BOTTOM LEFT, inside the hold: a clear straight passage 2 m wide on a flat floor of old planks laid over the rock, curved oak ribs evenly spaced on both sides, deck beams and deck boards overhead with thin sun lines between them, at the far end the hull is torn open to the light and fallen deck planks slope down on the left; against the right side one neat low stack of four round wicker crab pots.
BOTTOM RIGHT, the rope raft crossing: foreground a short plank landing on the rock shelf and one low square raft, thick logs lashed with hemp rope and decked with boards, floating beside it; one single hemp rope runs from a stout oak post on this side, through two wooden rings on the raft's edge, across 11 m of shallow clear turquoise water to a post on a small wooden pier at the beach: the passenger pulls the rope hand over hand; behind, the round stone light tower on its rock base at the left, the harbour crane beyond, sandy beach, boulders on the right with foam.
True local colours, open readable shadows, never gloomy. Empty place: no people, no animals, no creatures, no magic, no ink or black liquid, no glass panes, no metal pipes, no text, no letters, no numbers, no logos, no watermark, no outlines, no sketch look, no vignette, original design.
```

## Prompt delle correzioni

Tutti finiscono con: «Empty place: no people, no animals, no magic, no ink or black liquid, no text, no numbers, no logos, no outlines, no sketch look, no other added objects, original design.» e cominciano chiedendo di tenere griglia, inquadrature, luce e finitura dell'immagine 1, con l'immagine 2 (il grigio) solo per le posizioni.

### Cantina, finale

```text
Change only the machinery, so that the hoist can really work:
BOTTOM LEFT: add the counterweight that balances the platform: one long upright block of dressed grey stone, 40 cm wide, 30 cm deep and 1.6 m tall, bound with two hand-forged iron straps and an iron eye on top, hanging from its own thick vertical hemp rope against the back wall of the shaft, just behind the platform and to the left of the main rope, sliding between two thin oak runners pegged to the rock; its lower end hangs at about head height, because the platform is down. The platform keeps its four corner ropes joined to the main rope. At both sides the platform has a small oak shoe that wraps the tall oak guide rail, so it cannot swing. The thinner endless hand rope hangs as one long closed loop within reach of a person standing on the platform, down to waist height above the platform, on the right side.
BOTTOM RIGHT: on the oak beam the big wooden wheel has one deep groove carrying one thick rope that goes over it: the front part goes straight down into the shaft to the platform, the rear part goes down behind to the counterweight; beside it on the same axle a smaller wooden wheel carries the thin endless hand rope, whose two strands go down the shaft. The beam ends rest in sockets in the two stone side walls. The safety bar stays: hinge on the right post, resting in a wooden notch on the left post, without knotted rope.
TOP LEFT and TOP RIGHT: unchanged.
```

### Cava e pineta, finale

```text
Change only these points, so that the place works for the people who use it:
TOP RIGHT, the block slide: only ONE thick hemp rope leaves the winch drum and runs straight down the middle of the slide between the two shallow grooves worn by the sledge runners; the grooves are dry, polished and paler than the rest, no water in them. Lower down the slide, the rope is tied to one low empty oak sledge with two runners resting in the grooves, small in the distance. In the tall cut rock face on the right, about ten metres ahead, cut one clear standing bay: a rectangular recess in the rock, 2 m wide, 1.2 m deep, 2.5 m high, with a flat floor one low step above the slide and a rough stone seat at the back, where a worker waits while a block passes. The slide descends visibly toward the yard below.
BOTTOM LEFT, the shelter: the slate roof slopes DOWN toward the rock wall behind, higher at the front, so rain falls into the shallow stone gutter along the foot of the wall and not on the workers; the gutter runs along the wall to the left edge. Only one bench: the working bench with mallet and chisel, standing under the roof; remove the second bench. Remove the loose iron spikes stuck in the rock face high above the slates. The thin split slates stay upright, leaning in one row against the wall on two low timber bearers.
TOP LEFT: remove the lone bench standing in the middle of the quarry floor; the shelter roof slopes toward the wall as in the bottom left view. The rest unchanged.
BOTTOM RIGHT: unchanged.
```

### Secca, seconda

```text
SHIP DESIGN, the same ship in all views: a real broad-bellied medieval cog, built by shipwrights, clinker planked with long overlapping curved strakes. The hull is round, never a box: seen from behind it is narrow at the keel, swells to its widest at mid height and draws in a little at the rail, like a wine glass section. A thick central sternpost rises from the keel to the rail and the strakes curve in and end on it; on the sternpost remain two rusted iron rudder gudgeons, the rudder is gone. Silver weathered oak, heavy wales, rows of rivet heads.
TOP LEFT: the stern half of this cog, 13 m long, stands on the rock shelf slightly tilted, its curved belly wedged between two rock ledges and held by three thick raking timbers on the seaward side; its front end is an open break with splintered strakes and bare curved ribs. The other piece, lying separately to the right, is clearly the broken-off BOW of the same ship and not a small boat: a tall curved stem post, the same thick clinker strakes and the same height of side, lying on its side, open and splintered at the broken end where ribs stick out. Remove the loose ramp planks outside the hull. Add the way down: a long stone stair in three straight flights cut into the headland, between the rock arch and the shelf, ending on the rock shelf near the stern of the wreck.
TOP RIGHT: replace the square wooden box with the rounded stern of the cog described above, seen from slightly to one side of straight behind, belly swelling on both sides, curved strakes, sternpost standing at the left edge of the opening; to the right of the sternpost, three strakes and one rib have been sawn away at ground level to make a person-high doorway, with an oak lintel and two oak jambs pegged to the ribs so the planks above are carried; daylight visible through the hull. The hull bottom rests on rock ledges with stones wedged under the bilge on both sides. Leaning mast with one bare yard, as now, rising from inside the deck.
BOTTOM LEFT: unchanged.
BOTTOM RIGHT: the crossing rope must work: one single hemp rope, tied to the stout post in the foreground, runs nearly level at hand height ABOVE the raft from one end to the other, passing through the tops of two short upright oak posts standing on the near edge of the raft, each with an iron ring, then goes on straight across the water and is tied to the post on the small beach pier. A passenger standing on the raft would pull this rope hand over hand. No other rope hangs in the water. The pier stands on oak piles at the water's edge, its outer end over the water. Between the foreground rock and the raft lies one short plank gangway to step aboard.
```

### Secca, finale

```text
1) TOP LEFT, the way down to the reef. Remove completely the wide stone staircase in the middle that comes down from the quay: the quay wall is continuous there and between the quay and the reef there is only open water, about 15 m wide. The only stair to the reef is on the far LEFT, as in image 2: it is carved into the seaward face of the tall rock headland, on the left side of the ship, close to the natural arch; three straight flights zigzag down the bare cliff with two small landings, narrow worn steps 2 m wide with a low parapet of rough stone on the open side, from the pines at the top down to the rock shelf right beside the stern of the wreck. The rock shelf touches the foot of the headland there, so a person can walk from the last step to the ship without crossing water.
2) BOTTOM LEFT, inside the hold: the hold is used by the fishermen as a dry store, so put back one neat low stack of four wicker crab pots, two on the floor side by side and two on top, round basket-shaped with a funnel opening, standing against the ribs on the RIGHT side near the far end; the straight walking passage in the middle stays completely free.
3) BOTTOM RIGHT, the rope ferry must work mechanically. Turn the raft so that one of its long sides lies parallel to the crossing. One single continuous hemp rope: tied to the stout post on the foreground rock, it passes through the iron ring on the FIRST short post of the raft, continues along the raft edge at waist height, passes through the iron ring on the SECOND short post, then leaves the raft from that second post and goes on over the water, straight, to the post on the small pier at the beach, where it is tied. Seen from above, foreground post, first raft post, second raft post and pier post all lie on ONE straight line. No branch, no dead end, no second rope. The two short raft posts stand on the left long edge of the raft, first one near the viewer, second one toward the beach. The short plank gangway from the rock to the near end of the raft stays.
TOP RIGHT: unchanged.
```

## Prompt delle tavole di dettaglio

Inizio e fine comuni:

```text
Material and prop reference sheet for 3D modelling, one 16:9 image, plain light warm-grey background, soft even studio light, no scene. It belongs to [THE SEA CELLAR / THE SLATE QUARRY AND PINE GROVE] of a medieval fishing harbour, the place shown in IMAGE 1: every object here is the same object seen there, now isolated and close enough to model. IMAGE 2 gives the way objects are presented (three-quarter view, on plain grey, soft contact shadow, small plain grey human silhouette 1.7 m tall beside each group for scale). IMAGE 3 gives only the way material swatches are presented and the materials the harbour already owns. Photographic realism of a high-end third-person RPG: true weight, thickness, joints, tool marks, wear where hands and ropes pass.
[...]
Exactly these swatches and objects, nothing repeated, nothing added. No people except the small plain grey silhouettes, no animals, no magic, no ink or black liquid, no glass, no metal pipes, no text, no letters, no numbers, no labels, no arrows, no logos, no outlines, no sketch look, original design.
```

### Cantina

```text
TOP THIRD, one row of FIVE flat square material swatches seen straight on, evenly lit, tileable, each split in half: left half dry, right half wet.
1. Cave rock of the harbour's grey strata stone, hand-picked by diggers: short diagonal chisel marks, white salt crust blooming along the cracks.
2. Tide-line rock: the same stone with a dense band of small grey barnacles, below them brown rockweed and green slime.
3. Cellar paving: large irregular slate flags worn into shallow hollows by feet, joints of packed sand and grit, faint salt edge.
4. Oak in sea air: dark brown-grey oak beam, raised grain, white salt in the grain, one oak peg.
5. Wrought iron in sea air: hammered strap with flaking orange-brown rust over dark metal, one square nail.
MIDDLE THIRD, the working parts of the goods hoist, left to right, well separated:
A. The complete platform: 3 m square oak deck on two cross beams, four hemp ropes with spliced eyes on iron rings at the corners, joined in one iron ring to the thick lifting rope; on each side an oak shoe that wraps a vertical guide rail, a short piece of rail shown.
B. The counterweight: an upright dressed-stone block 1.6 m tall bound by two iron straps, iron eye on top with its rope, sliding between two thin oak runners.
C. The head wheels: an oak axle beam with one large grooved wooden wheel carrying the thick rope and one smaller grooved wheel with the thin endless hand rope, iron pins at the axle.
D. The brake used at each stop: a hinged oak lever 1 m long with a leather-lined wooden block that presses against the rim of the smaller wheel, held down by a loop of rope on a peg.
BOTTOM THIRD, what the cellar keeper handles, left to right, well separated:
E. Two wine barrels lying on their sides on one oak cradle with curved saddles and wooden wedges, wooden tap on one, 25 cm off the damp floor.
F. One upright salt barrel with its lid half open showing coarse grey-white sea salt, standing on two bearers, one wooden scoop resting on the lid.
G. A low two-handled oak carrying frame, a hand barrow for two men, used to move a barrel from boat to platform, empty.
H. Mooring set: one short oak post with worn rope grooves, one iron ring on an iron staple set in a piece of rock wall, one coil of hemp rope hung on a peg.
I. The wall lantern: iron frame with thin translucent horn panes, candle inside, soot on the cap, hanging from a forged wall hook.
J. One stone step edge of the boat basin with an iron-bound oak fender plank that protects the boat's side.
```

### Cava e pineta

```text
TOP THIRD, one row of FIVE flat square material swatches seen straight on, evenly lit, tileable, each split in half: left half dry, right half wet.
1. Quarry face: blue-grey slate cut in layers, thin horizontal cleavage lines, a row of straight half-round wedge holes, pale fresh breaks.
2. Quarry floor: flat slate bedrock with pale stone dust, small sharp chips gathered in the hollows.
3. Riven slate: the clean split face of one slab, finely rippled, silky grey-blue.
4. Grove ground: thin brown soil with fallen pine needles, a few small cones, a root crossing.
5. Sea-pine bark: thick reddish-grey plates with deep cracks and beads of clear amber resin.
MIDDLE THIRD, moving and splitting stone, left to right, well separated:
A. The block sledge: low oak sledge 2.2 m long on two thick runners shod with iron strips, one squared slate block on it tied with hemp rope, iron ring at the uphill end where the winch rope is hooked.
B. The brake winch: thick horizontal oak drum wound with hemp rope on two heavy oak trestles, a wooden brake band and one long lever.
C. One slate block on three short timber rollers, five iron wedges standing in a line along its top, the crack just opening between them.
D. The quarryman's tools lying side by side: heavy iron-headed sledgehammer, long iron crowbar, small iron wedge with its two thin side shims, wooden mallet, broad flat splitting chisel.
E. The splitting bench: low heavy oak bench with a notch where a slab stands on edge, half split into thin sheets by a chisel.
F. The slate rack: finished roof slates standing on edge in one leaning row on two timber bearers, all the same size, each with one small nail hole near the top.
BOTTOM THIRD, pine pitch for the boats, left to right, well separated:
G. One section of living pine trunk 1.5 m tall with a herringbone of shallow cuts in the bark, amber resin running down into one small clay cup hung on a wooden peg.
H. The resin collector's set: one wooden bucket half full of thick honey-amber resin, one curved iron bark scraper with wooden handle.
I. The pitch kiln shown twice: whole from the front, a shoulder-high cone of clay and field stone with a low fire mouth, a stone runnel and a clay pot at its end; and beside it the same kiln cut open to show the inner clay chamber filled with split pine roots, the floor sloping to the drain, the outer fire space around it.
J. One lidded clay pot of finished pine tar, warm dark-brown and translucent at the edge like burnt honey, with a stiff tar brush lying across it.
K. One stone-built corner of the quarry shelter: oak post on a stone foot, pegged brace, roof beam and slates, shallow stone gutter behind.
```

## Prompt delle tavole del relitto

Crediti: 10 per il relitto (tetto deciso da Valerio), 2 per il dettaglio della secca. Materiali e cause in [relitto-secca](../../../design/levels/narrows/relitto-secca.md).

**Quando si modella:** correzioni, materiali e ordine stanno in [costruire-le-zone.md](../../../design/levels/narrows/costruire-le-zone.md). In più: misure, aperture e lato della grata si prendono dal grigio. Il catrame è bruno, mai nero: nel campione è troppo scuro. La nave sta su un ripiano asciutto: alghe e cozze solo al piede, lato mare.

### Esterni, prima

```text
Environment concept board for a real-time 3D game level. One single 16:9 image made of FOUR equal 16:9 views in a two by two grid with thin plain light gaps. Realistic medieval fantasy, photographic in-engine quality of a high-end third-person RPG. IMAGE 1 is a 3D blockout of the real level, same grid, same order: it is the only source for camera, framing, proportions, distances, openings, free floor, position and number of every object. Follow it precisely, view by view, and turn each simple grey or tan shape into the real thing, made by hand and worn by use. IMAGE 2 is the approved harbour behind the reef and the level of realism: take its rock, sea, slate roofs, light tower and headland; its ship is an OLD version, too small and all one colour: do not copy it.
THE SHIP, the same in every view: a real broad-bellied medieval trading cog, 29 m long, 9 m wide, driven aground years ago and broken in two by the weight of the millstones it carried. The stern half is 17 m long, stands almost upright, its deck 5 m above the rock, with a covered cabin under a raised aft castle, one leaning mast 19 m high with one yard. The bow half lies 11 m further on, lower, with its own deck, a two-post windlass and a tall curved stem. Clinker planked with long overlapping curved strakes, belly round like a wine glass section, planks closing on one thick straight sternpost, heavy oak frames, every plank edge on a frame, rows of clenched iron nails.
MATERIALS AND COLOUR, the ship must be rich in different materials, each where weather and use put it, never an even brown:
- faces hit by sun and wind: oak bleached to pale silver grey, open grain, soft edges;
- sheltered planks under the rails, under the castle floor and on the harbour side: worn remains of paint, one band of red ochre and one band of yellow ochre on the upper strakes, flaked to bare wood in long patches, strongest where the overhang keeps rain away;
- below the waterline: brown pine tar, and three square grey lead sheets nailed over old leaks, dull white bloom on them;
- seams: dark green-brown moss caulking under thin laths held by small iron cramps;
- iron nails, rudder hinges and straps: orange rust that runs down the planks in thin streaks, only downward from each piece of iron;
- pulley wheels in the wooden blocks: bronze gone pale green;
- foot of the hull on the open-sea side only: green algae, then a pale band of barnacles and small clusters of blue mussels, no higher than one metre;
- upper horizontal edges in the salt wind: small round patches of orange and pale grey lichen;
- broken ends: warm honey-coloured splintered oak heart;
- rags of heavy ochre-dyed linen sail;
- pale cream gritstone millstones with a square eye, cut grooves on the face.
FUNCTION: the player walks through the hold, climbs to the deck, jumps over two rocks to the bow, winds the windlass and so lifts the fallen masthead that shuts the cabin door.
TOP LEFT, the whole wreck from the open sea at sunset, low warm sun, long shadows, violet rock: stern half on the left with its raised castle, three thick raking timbers holding it on the seaward side, two flat-topped rocks beside it like two steps up to a gap in the rail; the open break with bare curved frames; two flat-topped rocks standing in the gap between the two halves; one millstone lying on the rock; the lower bow half on the right, its stem ending in a carved wooden head of a sea ram with curled horns, bleached and worn, a trace of red in the grooves. High on the yard two torn strips of ochre sail, one at each end. One taut hemp rope runs from the bow windlass up to a block high on the mast and down to the cabin front. Behind: headland with the long stone stair, slate-roofed harbour, light tower with its lamp lit.
TOP RIGHT, the stern from the foot of the stair, midday: tall rounded stern rising 9 m, thick sternpost in the middle with two rusted rudder hinges, rudder gone. To the LEFT of the sternpost, at ground level, a doorway 1.7 m wide and 2.6 m high sawn through the planks, with an oak lintel and jambs pegged to the frames, short plank threshold, daylight visible through the hull; above it, high up, one wide low cabin window without glass. Red and yellow ochre bands run across under the window and stop where the sun has eaten them. Lead patches low on the right. Three raking timbers on the right side. Tower and beach far left.
BOTTOM LEFT, from the front edge of the castle looking along the deck to the bow: broad open deck of silver planks sloping gently away, worn dark walking line in the middle, broken frame ends at the far edge; the mast base close on the left; beyond the edge the two flat-topped rocks, then the bow deck with its windlass, the plank leading up to it on the left, stem with the carved ram head against the sea. The rope passes overhead from the windlass.
BOTTOM RIGHT, from the harbour side at ground level, the field between the two halves: right, the broken stern half with the deck planks hanging down as one ramp from the deck to the rock; frames and strakes torn open, warm splintered oak; left, the bow half with its broken end and its short plank; wide empty flat rock between them, shallow clear pools, a low spill of rounded grey-white ballast pebbles under the break. A torn strip of ochre sail and the rope against the blue sky.
True local colours, clear separation between silver, red, ochre, green, rust, lead grey and cream; open readable shadows, never gloomy. Every object has a use and a support; loads reach the ground, ropes are tied at both ends, water runs out. Add nothing that is not listed: no spare barrels, crates, cannons, flags, skulls, treasure or figures. Empty place: no people, no animals, no creatures, no magic, no ink, no black liquid, no black stains, no glass, no metal pipes, no text, no letters, no numbers, no logos, no watermark, no outlines, no sketch look, no vignette, original design.
```

### Esterni, seconda

```text
Correct IMAGE 1, a board of four views of the same wrecked medieval cog. Keep its layout, cameras, light, sea, rock, harbour, materials, colours and level of realism exactly as they are; change only the points below. IMAGE 2 is the grey 3D model of the same four views and decides where things are.
1) TOP RIGHT, the stern: the doorway is on the wrong side. As in image 2, the ground-level doorway with its oak lintel and two pegged jambs stands to the LEFT of the thick sternpost, directly below the wide low cabin window, both on the left half of the stern. Close the hull completely to the RIGHT of the sternpost with the same curved clinker strakes, brown pine tar low down, red and yellow ochre remains high up, and leave the grey lead sheets nailed low on that right half. [...]
2) TOP LEFT, the cabin under the raised aft castle must have a front wall facing the mast [...]
3) TOP LEFT and BOTTOM LEFT, the open deck boards and the top of the rails are bleached by the sun to pale silver grey, clearly lighter and cooler than now, with a slightly darker worn walking line in the middle, rust freckles around each nail, small orange and pale lichen spots along the rails. [...]
4) BOTTOM RIGHT: unchanged.
```

### Esterni, terza

```text
Small local correction of IMAGE 1 [...] Change ONLY the TOP LEFT view, and only the space under the raised aft castle, between the castle floor and the main deck, just left of the mast:
1) close it with the front wall of the cabin, one storey high, 3 m, standing ON the main deck and reaching up to the castle floor: upright oak planks with faded, flaking red ochre and a yellow ochre border, one narrow dark doorway in the middle. The main deck in front of it stays open and walkable up to the broken edge, with the hollow hold visible below it.
2) in front of that doorway, on the deck, lies the fallen top of the mast: one splintered spar as thick as a man's waist and 5 m long, leaning diagonally against the cabin wall across the doorway, with a loose tangle of hemp rigging.
3) the taut rope from the bow windlass goes up to a wooden block tied high on the standing mast and from that block comes down to the upper end of the fallen spar, where it is tied.
```

### Interni

Inizio, materiali e fine come negli esterni, adattati all'interno.

```text
FUNCTION: the hold is the road through the ship and the fishermen's dry store; the cabin above is the place of the reward, seen from below through the hatch grating long before it can be entered.
TOP LEFT, inside the hold from the stern door looking to the break, 14 m long, 4 m high: clear straight floor of old planks laid level, curved frames evenly spaced on both sides, deck beams overhead; lower strakes damp and tar brown, upper strakes drier and paler with white salt bloom; green light of algae only near the open end; on the right low neat stacks of cream gritstone millstones chocked with oak wedges, on the left against the frames five round wicker crab pots; the thick mast passes through the deck and stands in its oak step in the middle; bright torn opening at the far end.
TOP RIGHT, the hold from the break looking back to the stern: near left the stepped stacks of millstones, the frames worn thin and honey-coloured where the sea reaches; mast in the middle; far end the sawn doorway full of daylight; high near the far end one square opening in the deck above, closed by an oak grating, a soft shaft of warm light falling through its bars onto the floor.
BOTTOM LEFT, the cabin seen from its door towards the stern, 7 m wide, 3 m high: part of the roof has fallen in on the right side; sunlight comes in through the hole and falls on one long low sea chest of pale oak with iron straps and one bronze lock plate gone green, standing free on the floor; behind it the wide low stern window open to the harbour cliffs; the fallen roof planks lie as one slanting ramp along the right wall from the floor up towards the hole, one end of a plank bunk showing under them; left on the floor the square oak hatch grating with thin light coming up; walls lined with planks that keep the most colour in the ship: red ochre panels with a yellow ochre border, faded, water-stained, flaking near the hole. Floor free to walk.
BOTTOM RIGHT, the cabin from the stern corner looking to the door side: hole in the roof with blue sky and broken roof beams still pegged at one end; the slanting ramp of fallen planks on the left, chest in the sun, hatch grating in the floor; on the right against the front wall the ship's cooking hearth, a low box of small red bricks bedded in clay on a layer of sand inside an oak frame, cold grey ash, one iron pot hook hanging from the beam over it, soot-brown planks above; doorway in the front wall.
```

### Materiali e oggetti del relitto

Inizio e fine come le tavole di dettaglio, senza sagome umane.

```text
TOP HALF, flat square material swatches: 1. Sun-bleached oak planking: pale silver grey, raised open grain, fine splits, faint rust freckle around each clenched iron nail, tiny orange lichen spots on the upper plank edge. 2. Painted upper strakes, sheltered: overlapping clinker planks with worn red ochre above and yellow ochre below, chalky, flaked to silver wood in long patches along the grain. 3. Tarred lower strakes: warm brown pine tar gone matt, cracked in fine scales. 4. Seam detail: dark green-brown moss caulking under a thin split-oak lath held by a row of small iron cramps. 5. Tidal foot of the hull on the sea side: slimy green algae, a dense band of pale barnacles, small blue mussels. 6. Sheet of grey lead nailed over a leak: close small nails, dull white bloom, dents of the hammer. 7. Broken oak heart: honey-coloured long splinters, grey at the tips. 8. Hold planking inside: damp dark-brown lower half, dry paler upper half with white salt crystals. 9. Cream gritstone of a millstone: coarse grain, straight cut grooves, worn smooth at the rim. 10. Heavy linen sailcloth dyed ochre: coarse weave, frayed edge, faded in stripes.
BOTTOM HALF, objects: A. The bow windlass: oak drum 2.8 m long on two stout posts with cheek braces, square holes with two removable oak hand bars, hemp rope wound five turns, one iron pawl on a notched ring. B. Two wooden rope blocks, one whole, one cut open to show the bronze pulley wheel gone pale green. C. The carved stem head: a sea ram with two curled horns, bleached oak, deep simple medieval carving, traces of red ochre in the grooves, side and front. D. The deck hatch grating: square frame 1.4 m wide, halved oak bars, two iron strap hinges, one wooden sliding bolt on the upper side. E. The sea chest, closed: long low pale oak, rusted iron straps, two rope handles, bronze lock plate gone green. F. The brick hearth: oak frame filled with sand, small red bricks bedded in clay, cold grey ash, one iron pot hook. G. A whole cream millstone 1.2 m wide with a square eye leaning on an oak wedge, and one heap of twelve rounded pale ballast pebbles.
```

### Dettaglio secca

```text
TOP THIRD, five swatches, left half dry, right half wet: 1. Reef top, the walking surface: grey-brown strata rock worn flat by the sea in long shallow steps, small rounded hollows, fine pale salt in the cracks. 2. Reef edge at the tide, top to bottom: orange and pale grey lichen patches, bare rock, pale barnacles, blue mussels in the cracks, brown and green seaweed. 3. Tide pool floor through very clear shallow water: pale pebbles, pink-white crust, a few green fronds. 4. Rock-cut stair tread: short parallel chisel marks, hollow worn in the middle, sharp clean inner corner. 5. Raft decking: sea-worn pine boards, bleached on top, darker wet joints, treenails.
MIDDLE THIRD: A. The rope raft: 3 by 3 m, seven thick pine logs, two cross beams lashed with hemp rope, boards on top, two short oak posts on ONE long side, each with an iron ring through which one continuous rope runs straight. B. The same lashing close up, with one oak wedge that tightens it. C. The shore post: stout oak post wedged into a hole cut in reef rock, round turn and two half hitches, deep polished groove where older ropes rubbed. D. The boarding plank: 2.5 m long, 0.6 m wide, four cross cleats, one iron hook that holds on the raft's edge.
BOTTOM THIRD: E. Six rock-cut steps 2 m wide with a low rubble parapet on the open side and a small drain channel along the wall side. F. One flat-topped rock 2.3 m wide and 3 m high for climbing and jumping: strata sides with hand-deep ledges, top worn flat and pale, dark damp foot with barnacles. G. One big outer rock that breaks the waves: leaning strata wedge 5 m high, pale dry crest with orange lichen, wet seaward foot with seaweed. H. One tide pool cut from the reef. I. One small group of sea-rounded boulders and pebbles, three sizes.
```

I testi con [...] sono abbreviati nelle frasi ripetute: il testo intero resta nei lavori Higgsfield con gli id della tabella.
