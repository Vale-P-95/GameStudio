# Tavole di varieta' per le sette terre (24/12/2026)

38 tavole 2k 16:9, 20 crediti: 32 `muse_image_2_0` (0,25) e 6 `gpt_image_2_6` qualita' alta (2, gli interni), scelta di Valerio dopo il confronto. Immagini in `assets/art/concept/variety-2026-12-24/`. Stato (Valerio, 24/12/2026: "Per il momento parti solo dai terreni"): **approvate le 7 tavole `*-1-rocce-terreni`**; le altre 31 restano **da approvare**, nessuna modellazione prima del si' di Valerio. Non sostituiscono le tavole precedenti.

## Allegati per tipo

Un riferimento per tavola: rocce-terreni e rive = veduta della terra (`estensione-*`); alberi = tavola flora 208-220; vita-villaggio e raccoglibili = tavola oggetti 209-221; interni = veduta + tavola oggetti.

## Job

| Tavola | Job | Stato |
| --- | --- | --- |
| stillmere-1-rocce-terreni | `093628ab-d383-4927-a8e8-38207a04f05c` | approvata |
| stillmere-2-alberi | `f769c35b-6b6f-4af5-adeb-14cb0b6439f9` | da approvare |
| stillmere-3-vita-villaggio | `6366dd00-2cf4-4f8b-aef2-63ba05cbad1f` | da approvare |
| stillmere-4-raccoglibili | `50edce9c-de9f-4598-91bb-449eb935f195` | da approvare |
| cedar-deep-1-rocce-terreni | `5c0ae396-fb7e-4c5a-95c4-197a0d72f36a` | approvata |
| cedar-deep-2-alberi | `855942e3-bb67-4700-8498-6feb4015a6ce` | da approvare |
| cedar-deep-3-vita-villaggio | `eb982c1f-f7b2-4b90-b8ff-dade24443c62` | da approvare |
| cedar-deep-4-raccoglibili | `26929ffb-5439-4f96-8f73-3348aacfe855` | da approvare |
| hollow-plains-1-rocce-terreni | `b25b23c0-45e1-4fe8-b965-0df0b4d87cd9` | approvata |
| hollow-plains-2-alberi | `b47ecf76-d4a7-481a-bfc3-056e09755e1c` | da approvare |
| hollow-plains-3-vita-villaggio | `ab82179b-31a0-469a-bc28-b8c60c4b4491` | da approvare |
| hollow-plains-4-raccoglibili | `ae3f6b1a-a1d9-4565-873c-250f94deac35` | da approvare |
| eight-vales-1-rocce-terreni | `bc34c3ad-549e-49c6-9171-aa6d6e9d33e7` | approvata |
| eight-vales-2-alberi | `696e5b85-a61d-46f9-aa14-5ecdc9e3779a` | da approvare |
| eight-vales-3-vita-villaggio | `347e76f2-5e3e-4f0b-b1d2-65efb823d423` | da approvare |
| eight-vales-4-raccoglibili | `e6da2a39-2f63-4041-a7e0-4a17811e0fd2` | da approvare |
| narrows-1-rocce-terreni | `6ae97b27-0eec-4366-aa1f-f9805b50e9c0` | approvata |
| narrows-2-alberi | `a6a582ac-7601-45fe-abcc-557cc693ddff` | da approvare |
| narrows-3-vita-villaggio | `c3a4faf3-27d3-47b9-aaf0-48f2b1f1f694` | da approvare |
| narrows-4-raccoglibili | `ccb202d3-031b-481a-91f6-3f82c459f076` | da approvare |
| floe-1-rocce-terreni | `5f742e9e-83d2-481a-b34b-8dbade5d1aa8` | approvata |
| floe-2-alberi | `86a4d0c3-ee0a-45de-8a92-3f53610c42d5` | da approvare |
| floe-3-vita-villaggio | `d6b5c836-d4e1-48cb-af73-e4491fed5b85` | da approvare |
| floe-4-raccoglibili | `e69b03ff-afb4-427e-b098-77439bfd319b` | da approvare |
| scrivenhold-1-rocce-terreni | `919c4b6e-fdc4-46b1-b97a-1e2a9b0ce69d` | approvata |
| scrivenhold-2-alberi | `a1ce0288-9687-4f7b-942f-5cb9d30cd522` | da approvare |
| scrivenhold-3-vita-villaggio | `64fd3435-49a9-4700-9881-820385ad4114` | da approvare |
| scrivenhold-4-raccoglibili | `f2aee210-6eb3-4360-97ff-975275e4aacd` | da approvare |
| narrows-5-rive | `c8749cf1-15c7-4366-894d-58368d3613d8` | da approvare |
| stillmere-5-rive | `94a57071-ca94-4f7f-a20b-e8405db44559` | da approvare |
| eight-vales-5-rive | `653d38a0-5f5a-4af2-b4b8-a0277ad474f2` | da approvare |
| floe-5-rive | `93d3e9eb-ebd2-45e6-9b2e-91cee4e6c6f1` | da approvare |
| stillmere-6-interno | `764e47ce-409b-4e77-afdf-e048a85d65a9` | da approvare |
| cedar-deep-6-interno | `468b3423-1dff-441b-a64d-c21f3e96fab8` | da approvare |
| hollow-plains-6-interno | `a0ba9c58-6a05-45b8-9317-8b964969a0fb` | da approvare |
| eight-vales-6-interno | `2a11c4e1-b072-41a4-91d0-21196e990c58` | da approvare |
| narrows-6-interno | `28c2d601-f666-4e60-bd11-7da1a3f2d631` | da approvare |
| scrivenhold-6-interno | `d87d99a0-9fc2-45b9-a1c2-40953ee2aa0a` | da approvare |

## Prompt

Struttura comune per tipo; il testo sotto e' lo script che li ha composti (terra, palette, elenco dei pezzi, allegati).

```python
import json
S="STYLE: stylized storybook 3D look of a game world, chunky simplified shapes with rich layered detail, thin sepia ink outlines, soft hand-painted materials with wear, three-tone shading with violet-blue shadows and warm cream highlights, saturated but harmonious colours, readable silhouettes, no film grain, no paper texture, no vignette."
N="CONSTRAINTS: no creatures, no people except one small 1.7 m hooded traveller silhouette for scale, no text, no labels, no letters, no numbers, no logos, no watermark, original design not copied from any real culture, game, film or book."
# land: place, palette, veduta, flora, objects
L={
"stillmere":("Stillmere, a misty freshwater marsh lake of black still water under a low diffuse sun, a poor patient village of boatmen, reed cutters and eel fishers on stilts, everything repaired twice","sage green #7E8F5A, reed ochre #C9A961, mist #A7B8B4, mud #5A4A38, lantern amber #F0B050","fea77959-d4a8-42b6-bc7d-b98e10d2d639","58443206-d0e5-466d-b19d-2236c921b40a","658dc4d0-4e00-4fae-bd4e-4b3b549d0051"),
"cedar-deep":("Cedar Deep, a closed ancient forest of colossal red cedars where thin golden shafts reach the floor, a logging camp beside a sacred grove","black green #1F3A2E, cedar red #7A3E2A, gold #E8C468, moss #5F7A3E, dusky purple #6A4C7A","9c6ad941-9927-416f-9ff6-adcf9304f356","cfe22076-8522-4d19-9290-3065f5aa0438","1e6d2a8f-f27e-42ed-91dc-e88c57f62272"),
"hollow-plains":("the Hollow Plains, an endless windy high grassland with hard sun and long shadows, emptied villages with doors left open","straw #D8B35A, dry sienna #B5683A, dusty cream #E7D9B8, silver sage #A9AF8C, cornflower #5B74A8","830c704d-d354-4244-b2ae-0940b18358e3","4c8e2449-a251-4427-9b3b-a4a0e2139a99","203fea13-8c42-4fb0-ad82-e57c66d5b844"),
"eight-vales":("the Eight Vales, steep terraced river valleys below high peaks with crisp air and a sea of clouds, where the number eight repeats in daily things","jade #4E9A7A, slate #6C7FA3, vermilion #C8452F, snow white, gold #E0B040","6d1399f8-64b9-42d8-8152-785091e43aad","794dc288-35f7-4dad-810c-f854c7b51696","3599841b-e876-4914-98c4-d70a15aa8e7b"),
"narrows":("the Narrows, a bright sea coast of fishing villages on two rival shores across a dangerous strait, one painting coral red and the other sea teal","teal #2F7F86, foam #A9D6CF, driftwood #8C7B65, coral #E2724A, moon silver #C9D6E8","336a4a40-86f7-4dec-97ab-fa2526e3b930","a71b4a1c-fbd0-46b2-bef1-98be6a299064","4b00cc0d-13d0-4cd3-b510-070e83dcf776"),
"floe":("the Floe, a frozen northern coast of hunters with a low raking sun, a long cold golden hour and aurora at night","ice blue #BFE1EE, night blue #1D3552, bone #EFEFE6, aurora #6FE3B3, hide brown #7A5236","70d2a013-45fb-4e2f-b464-5e477199bb18","37efa869-5361-461a-86b2-e163c94676e3","3b94f910-5107-44a9-b535-d140c9a2887f"),
"scrivenhold":("Scrivenhold, a stone capital of a Chancery ruled by order, symmetry and ruled lines, ink blue nights and amber lamps, an official avenue and a crooked market","ink blue #27365C, stone #9A968C, lamp amber #F0B050, seal red #9E3B32, parchment #E8DDC0","0577548c-f5d7-4c11-a637-2fb0dffd1d44","c2e51cb8-f663-460b-a6ec-0cbbf4fb77e4","0e9df59b-90e7-4aa6-8e0c-6238e5926259"),
}
# rocks/ground, trees, village life, pickups
C={
"stillmere":["a sunken peat bank with exposed black layers; a mud flat with drying polygon cracks; a low mossy boulder ringed by a waterline stain; a root-bound earth hummock; a shingle spit of flat dark pebbles; a half-sunk carved boundary stone; a plank-reinforced path edge; a sucking bog pool with duckweed","a bog cypress on wide knee roots; a split lightning-struck willow leaning over water; a dead silver alder full of shelf fungus; a young alder clump of five thin trunks; a huge hollow willow a person can stand inside; a fallen mossy trunk bridging a channel","a rain-hooded lamp post on a leaning pole; a drying line with patched oilskins; an upturned boat used as a shed roof; a smoke rack of eels; a stilt ladder with a bucket hoist; a reed screen windbreak; a tarred cauldron on three stones; a child's swing from a boat rib","eel skin bundle; marsh iris root; freshwater mussel with pearl glint; bog myrtle sprig; carved reed float; lost brass net needle; sealed wax candle; clay jar of smoked fish"],
"cedar-deep":["a giant root arch over a path; a moss-covered fallen boulder with fern crevices; a layered needle and cone forest floor slab; a red clay bank with exposed roots; a stepping-stone stream bed; a split granite rock with resin seep; a rotting log full of orange fungus; a root stair worn by feet","a colossal cedar base with buttress roots wide as a house; a burnt-out hollow cedar; a nurse log with young cedars in a row; a twisted iron-barked understory yew; a tall slender hemlock-like tree with drooping tips; a broken storm snag with a platform nail","a hanging bark lantern; a saw-sharpening bench; a log stack with tally notches; a rope pulley with a bark basket; a tent of bark sheets; a smoke pit with a tripod pot; a boot-drying rack; a shrine shelf of cones and red cord","amber resin lump; golden chanterelle-like mushroom; red bark cord coil; cedar cone; lost logger pocket knife; dusky bell flower; owl feather; carved wooden tally peg"],
"hollow-plains":["a wind-carved sandstone outcrop with undercut; a cracked dry-earth pan; a dry gully bank with striped strata; a cairn of flat stones; a half-buried millstone in tussocks; a rutted cart track section; an orange-lichen slab; a sinkhole mouth ringed with leaning turf","a wind-bent umbrella thorn tree; a gnarled old pear tree in an abandoned orchard; a dead white tree with rag ribbons; a squat thick-trunked bottle tree; a row of three thin windbreak poplars; a lightning-split oak stump with new shoots","a patched cloth sunshade over a bench; a stone well with a dry bucket; a scarecrow of old kitchen clothes; a collapsed hay rick; a clay bread oven outdoors; a laundry line left full; a wagon wheel fence; a bell on a timber frame","sun-dried wheat ear bundle; blue chicory flower; clay marble; old door key; straw doll; wild almond; orange lichen scraping pot; hawk feather"],
"eight-vales":["a dry stone terrace wall with drain holes; a slate cliff ledge in diagonal slabs; a stepped waterfall rock; a flooded terrace mud edge; a mossy boulder with eight carved notches; a gravel river bar; a scree fan; a rock stair cut into the slope","a cliff pine growing sideways; a broad tiered golden fan tree young form; a tall bamboo-like cane grove cluster; an old blossoming plum with a stone seat in its roots; a weeping violet tree over water; a wind-flagged juniper","a vermilion bridge post with paper-free lantern; a water-wheel rice pounder; a ladder rack of drying indigo cloth; a stone steam bath tub; a mule tether post with saddle packs; a tea drying tray stand; a bronze gong on a slate frame; eight small offering niches in a wall","persimmon-like fruit; blue gentian; bronze lottery token without marks; jade river pebble; dried tea brick; red thread charm; silk cocoon cluster; slate chisel"],
"narrows":["a barnacled tide rock stack; a layered sea cliff buttress with ledges; a rock pool with weed and shells; a pebble and shell beach slab; a natural rock arch; a mossy seep wall; a salt pan with white crust edges; a carved stone slip with iron rings","a wind-shaped cliff pine; a driftwood-trunk sail-leaf tree young form; a fig-like tree clinging to a wall; a tamarisk with pink plumes; a lemon tree in a half barrel; a dead salt-killed tree with net floats hung on it","a knotted tide cord frame; a net-mending stool and frame; a fish-scale cleaning table; a signal drum on a post for the twelfth night; a coral-painted bench with pots; a teal boat prow used as a porch; a rope winch; hanging glass floats","spiral sea shell; sea glass shard; glasswort sprig; knotted tide cord; dried octopus; small brass fish hook box; moon blossom; float of green glass"],
"floe":["a pressure ridge of stacked ice slabs; a wind-sculpted snow drift with hard crust; a black basalt shore rock with ice skirt; a clear black ice sheet with trapped bubbles; a tidal crack with blue depth; a gravel beach with frozen kelp; a hot spring rim with mineral crust; a frost-split boulder with lichen","a knee-high dwarf willow mat; a frozen wind-killed spruce-like snag; a driftwood trunk bleached and half buried; a whalebone marker arch; a tall ice spire cluster; a crowberry hummock with red berries","a snow-block windbreak with a seat; a hide stretched on a frame; a seal-oil lamp post; a sled with lashed bundles; a fish cache raised on poles; a kayak rack; a bone wind chime; a fur-lined doorway flap frame","arctic poppy-like flower; crowberry cluster; carved bone float; walrus-like tooth charm; dried fish strip; flint and tinder pouch; blue ice crystal; snow owl feather"],
"scrivenhold":["a ruled-line cobble pavement section with drain grate; a stone embankment wall with mooring rings; a worn stair flight with brass nosing; a crooked market paving with patched tiles; a canal edge with algae line; a buttress base with posted boards left blank; a fountain basin rim; a rubble corner with weeds breaking the order","a clipped cone tree in a stone tub; an espaliered tree trained on ruled wires; a single old tree that broke its iron cage; a row planter of square hedges; an ivy mass escaping over a wall; a roof garden pot cluster","an ink-blue lamp post with amber glass; a blank notice board with red wax seals; a paper drying rack; a lamplighter ladder cart; a scribe street desk with inkwells; a market awning stall of binder goods; a bronze boundary chain post; a rain gutter spout head","red sealing wax stick; goose quill; blank bound booklet; brass ruler; ink bottle; pressed escaped flower; old coin without marks; lamp wick tin"],
}
K=[("ground-and-rock kit","ground, cliff and rock modules","eight modules in two rows of four, each a chunk on its own base with clear strata, edges and three sizes of broken form, plus four flat top-down surface swatches in a bottom strip","they build the walkable terrain and hide the flat patches",0),
("tree kit","tree variants","six trees side by side on the same ground line, very different silhouettes and trunk shapes, leaves in thick readable clusters, two circular bark close-ups","they break the repetition of the forest and serve as landmarks the player steers by",1),
("village life kit","outdoor daily-life props","eight props in two rows of four in three-quarter view, each with visible joinery, wear and a small sign of recent use","villagers work at them, so the settlement reads as lived in",2),
("collectibles sheet","small collectable objects","eight objects in two rows of four, large, each on a small soft shadow, with a strong distinct silhouette and one bright accent","the player sees them from 8 metres, clicks and picks them up",2)]
W={"narrows":"a stone quay edge with steps; a shallow foam line on pebbles; a tide pool with weed; a tarred piling cluster; a boat slip with rollers; a sea wall with drain spout",
"stillmere":"a reed bed margin in black water; a lily-pad carpet edge; a rotting landing stage; a shallow ford with stepping logs; a mud bank with boat drag marks; a sunken root tangle",
"eight-vales":"a terrace spillway of stone; a river bank with round boulders; a small cascade basin; a bamboo pipe outlet; a plank weir; a mossy ford with eight stepping stones",
"floe":"a broken ice shelf edge; floating pancake ice; a frozen surf line on black gravel; a fishing hole with rim; a steaming spring channel; a snow bank overhang above dark water"}
out=[]; meta=[]
def add(name,m,p,refs):
  out.append({"index":len(out),"params":dict(m,resolution="2k",aspect_ratio="16:9",prompt=p,medias=[{"value":v,"role":"image_references"} for v in refs])}); meta.append(name)
MU={"model":"muse_image_2_0"}
for land,(place,pal,ved,flo,obj) in L.items():
  for i,(title,what,layout,fn,rc) in enumerate(K):
    ref=[[ved,flo,obj][0],flo,obj][0] if False else (ved if i==0 else flo if i==1 else obj)
    p=(f"Game asset concept sheet for a stylized 3D fantasy action RPG, {title}, one single 16:9 plate on a plain warm parchment-cream background, used by 3D artists to model {what}. Region: {place}. "
       f"Image 1 is approved art of this region: keep its drawing style, materials and colours, but every item here must be NEW and different from those in it. "
       f"Function: {fn}. Items, all clearly separated, none cut by the frame, proportioned for a 1.7 m person: {C[land][i]}. Layout: {layout}. Palette {pal}. {S} {N}")
    add(f"{land}-{i+1}-"+["rocce-terreni","alberi","vita-villaggio","raccoglibili"][i],MU,p,[ref])
for land,items in W.items():
  place,pal,ved=L[land][:3]
  add(f"{land}-5-rive",MU,f"Game asset concept sheet for a stylized 3D fantasy action RPG, water edge kit, one single 16:9 plate on a plain warm parchment-cream background, used by 3D artists to model shorelines. Region: {place}. Image 1 is approved art of this region: keep its style and colours but design new pieces. Function: they replace hard straight waterlines so the player sees soft, believable banks and safe places to step. Six modular pieces in two rows of three, three-quarter view from slightly above, each with a slice of water showing depth, foam or reflections and the ground meeting it: {items}. Palette {pal}. {S} {N}",[ved])
I={"stillmere":"an eel smoker's stilt house: smoke hearth with hanging eels (amber), sleeping loft with patched quilts (deep red), net and trap workbench (sage), a floor hatch onto black water with a moored punt",
"cedar-deep":"the loggers' mess hall of split cedar: iron stove and long table (amber), bunk wall with personal things of missing men (deep red), saw and axe sharpening corner (moss green), a drying loft reached by a half-log stair",
"hollow-plains":"an emptied family kitchen stopped mid-meal: hearth with bread oven (sienna), table with bowls and an overturned stool (straw), a loom left half woven (cornflower), a cellar trapdoor with stored grain jars",
"eight-vales":"a lottery house hall of slate and vermilion timber: bronze drum on a dais (vermilion), exactly eight seats (jade), a tea corner with brazier (gold), a wall of eight small niches, one empty",
"narrows":"a tide keeper's loft: a wall of knotted counting cords (coral), a brass tide basin and moon chart without writing (moon silver), bunk and sea chest (teal), a drum rack by a wide window over the strait",
"scrivenhold":"a Chancery copy office: ruled rows of high desks (ink blue), a wall of blank bound registers with red seals (seal red), a stove corner with a forbidden untidy personal shelf (amber), a paper chute and ladder"}
for land,room in I.items():
  place,pal,ved,flo,obj=L[land]
  add(f"{land}-6-interno",{"model":"gpt_image_2_6","quality":"high"},f"Interior environment concept art for a stylized 3D fantasy action RPG, one single 16:9 image: a wide eye-level cutaway of one room filling the top four fifths, and a bottom strip on cream of five collectable objects belonging to this room. Region: {place}. Image 1 is the approved view of this region and image 2 its approved objects: keep architecture language, materials and style, design new furnishings. Room, about 10 by 7 metres and 4 metres high: {room}. Function: the player walks in, explores, rests and picks up objects, so keep a clear walking lane at least 2 metres wide, doors and stairs sized for a 1.7 m person, and four zones readable at a glance by their colour accent. Warm lamp or fire light against cool window light. Palette {pal}. {S} {N}",[ved,obj])
json.dump({"b1":out[:12],"b2":out[12:24],"b3":out[24:36],"b4":out[36:],"meta":meta,"P":[o["params"]["prompt"] for o in out]},open("new.json","w"))
print(len(out), sum(1 for o in out if o["params"]["model"]=="muse_image_2_0"), [len(out[i]["params"]["prompt"]) for i in (0,28,32)])
```
