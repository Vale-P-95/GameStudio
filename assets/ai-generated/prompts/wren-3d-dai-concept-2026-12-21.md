# Wren: armi e outfit 3D dai concept (21/12/2026)

Metodo delle creature approvate: pezzo isolato dal concept approvato, riferimento pulito con Seedream 5.5,
base image-to-3D con Hunyuan 3D v3, rifinitura con `tools/creature_pipeline/` (texture 4K) e render a colori pieni
(AgX, saturazione piena, lucidi) con contorno seppia sottile.

## Alabarda (riferimento, job f5057c0d-1897-44a3-9903-eb5adbdb6fdb, 1,5 crediti)

Riferimento: ritaglio della prima arma di `assets/art/concept/characters/wren/fantasy/wren_armi_fantasy.jpg` (media ebc5bbe3).

```text
Clean production reference of the exact pole weapon shown in the reference image, an original medieval-fantasy billhook-halberd carried by Wren, a young binder (scribe of living books) in a stylized fantasy action RPG. Reproduce the reference design faithfully: total length about 2 meters; straight ash-wood haft, warm mid-brown with visible long grain and a hand-worn polish, a dark-brown leather strap wrapped in a diagonal spiral along the middle third and a second short leather wrap near the head; a short brass ferrule cap at the butt end. Forged iron head: a long leaf-shaped spear point with a central ridge, a forward-curving hooked axe blade on one side with a notched back spur, and two riveted iron langets running down the haft with round rivet heads; hammered steel with soft grey highlights, light edge wear, faint dark forge scale near the rivets. Head about one fifth of the total length. Presentation: the whole weapon fully visible, standing vertically, slightly diagonal, gentle three-quarter view, centered, nothing cropped, single object only, on a seamless plain warm light-grey background, soft even studio light from the upper left, no cast shadow, no hands, no stand. Style: hand-painted stylized realism of a warm storybook fantasy game, painterly but with clear readable forms and a crisp silhouette, materials clearly distinct (wood, leather, iron, brass). Constraints: no text, no runes, no labels, no logo, no watermark, no frame, no parchment, no second object, not a copy of any existing game weapon.
```

Base 3D: job 7dfb4ab4-b1bc-4898-8a17-e02215bfceb8, Hunyuan 3D v3, face_count 100000, PBR, 19 crediti.

## Outfit Water (riferimento, job 9ac1ca70-ca4a-4540-bfad-69eba2478d37, 1,5 crediti)

Riferimento: ritaglio del terzo outfit di `wren_outfit_fantasy.jpg` (media edc8ecce).

```text
Clean full-body production reference for 3D modelling of the exact character and outfit in the reference image: Wren, the young binder protagonist of an original stylized medieval-fantasy action RPG, in the Water outfit for marshlands. Wren is an androgynous teenager about 15, slim build, about 1.6 m tall, head about one seventh of body height, short messy dark-brown hair, warm light skin with faint freckles and rosy cheeks, large calm brown eyes, gentle neutral expression; fingertips stained black with ink with a tiny warm golden glow at the tips. Outfit faithful to the reference: wide-brimmed conical oilskin rain hat in olive-yellow waxed canvas with a darker band; long olive-yellow oilskin coat to below the knee, glossy waxed surface with soft highlights and darker grime toward the hem, a short shoulder capelet of the same waxed cloth closed with toggles, hood folded behind the neck; under it a green quilted doublet with diamond stitching and a linen shirt; wide brown leather belt with a brass buckle, a coiled hemp rope at the right hip, a small net bag at the left hip; brown leather satchel on a cross-body strap holding a thick leather-bound book; woven reed arm guards on both forearms tied with cord; dark charcoal trousers tucked into tall olive waxed-leather wading boots up to the knee. Pose: neutral A-pose for rigging, arms straight and angled about 35 degrees away from the body, hands open and relaxed, feet shoulder-width apart, facing the camera directly, front view, the whole body from hat to boots fully visible and centered with margin, nothing cropped. Background: seamless plain warm light-grey, soft even studio light from the front-left, no cast shadow. Style: hand-painted stylized realism of a warm storybook fantasy game, clear readable shapes, crisp silhouette, materials clearly distinct (waxed canvas, quilted wool, leather, reed, brass). Constraints: no text, no labels, no logo, no watermark, no props in the hands, no weapon, single character only, not a copy of any existing game character.
```

Base 3D: job 488d08a2-3632-40df-86ed-c4b7f91756a6, Hunyuan 3D v3, face_count 200000, PBR, 19 crediti.

## Gli altri 15 pezzi (riferimenti seedream_5_5, 1,5 crediti ciascuno; basi hunyuan3d_v3_image_to_3d, 19 crediti ciascuna)

Ogni riferimento usa come `image_references` la tavola concept indicata. Coda comune dei prompt:

- oggetti e armi:

```text
Presentation: the whole object fully visible, gentle three-quarter view, centered with margin, nothing cropped, single object only, on a seamless plain warm light-grey background, soft even studio light from the upper left, no cast shadow, no hands, no stand. Style: hand-painted stylized realism of a warm storybook medieval-fantasy action RPG, rich true colours (not washed out), painterly but with clear readable forms, crisp silhouette and clean surfaces, materials clearly distinct. Constraints: no text, no runes, no labels, no logo, no watermark, no frame, no parchment, no second object, not a copy of any existing game item.
```

- outfit:

```text
Wren: androgynous teenager about 15, slim, about 1.6 m tall, head one seventh of body height, short messy dark-brown hair with clear separated locks, warm light skin with faint freckles and rosy cheeks, large calm brown eyes with clean irises and catchlights, gentle neutral expression; fingertips stained black with ink with a tiny warm golden glow at the tips. Pose: neutral A-pose for rigging, arms straight and angled about 35 degrees away from the body, hands open and relaxed, feet shoulder-width apart, facing the camera, front view, the whole body from head to boots fully visible and centered with margin. Background: seamless plain warm light-grey, soft even studio light from the front-left, no cast shadow. Style: hand-painted stylized realism of a warm storybook medieval-fantasy action RPG, rich true colours (not washed out), every garment detail clean and readable: seams, stitching, buckles, folds. Constraints: no text, no logo, no watermark, nothing in the hands, no weapon, single character only, not a copy of any existing game character.
```

### outfit_default

Riferimento: job 54d600e4-96c8-4e8d-9478-b9a06898fc9f (tavola wren_outfit_fantasy.jpg (5cd44c8a)). Base 3D: job 6502296f-e334-4ea6-8760-fff0564809fc, face_count 200000, PBR.

```text
Clean full-body production reference for 3D modelling of the FIRST (leftmost) character in the reference sheet: Wren, the young binder protagonist, in the default bound-scribe outfit. Faithful to the sheet: long cream-white linen work coat to below the knee with turned lapels, brass buttons and thin gold thread repair lines; brown diamond-quilted padded doublet with toggles; chunky brown knitted wool scarf; wide brown leather belt with brass buckle carrying small ink bottles, a quill case and a pouch; brown leather satchel on a cross-body strap with a thick leather-bound book; laced brown leather bracers on both forearms; loose cream trousers wrapped with cream linen leg bands and brown straps from shin to knee; sturdy brown leather ankle boots. Wren: androgynous teenager about 15, slim, about 1.6 m tall, head one seventh of body height, short messy dark-brown hair with clear separated locks, warm light skin with faint freckles and rosy cheeks, large calm brown eyes with clean irises and catchlights, gentle neutral expression; fingertips stained black with ink with a tiny warm golden glow at the tips. Pose: neutral A-pose for rigging, arms straight and angled about 35 degrees away from the body, hands open and relaxed, feet shoulder-width apart, facing the camera, front view, the whole body from head to boots fully visible and centered with margin. Background: seamless plain warm light-grey, soft even studio light from the front-left, no cast shadow. Style: hand-painted stylized realism of a warm storybook medieval-fantasy action RPG, rich true colours (not washed out), every garment detail clean and readable: seams, stitching, buckles, folds. Constraints: no text, no logo, no watermark, nothing in the hands, no weapon, single character only, not a copy of any existing game character.
```

### outfit_fever

Riferimento: job 08ab0e6e-3989-48d2-82c0-c776d81cabd0 (tavola wren_outfit_fantasy.jpg (5cd44c8a)). Base 3D: job 59c9fea1-8470-4e99-b31a-60b989679836, face_count 200000, PBR.

```text
Clean full-body production reference for 3D modelling of the SECOND character from the left in the reference sheet: Wren in the Fever outfit for hot fever-marsh lands. Faithful to the sheet but WITHOUT any respirator filters: a cloth-and-bark face mask covering mouth and nose, tied behind the head with cord; deep rust-red waxed wool coat to below the knee, ragged dyed hem with dark mud stains, hood down; a layered shoulder capelet of overlapping copper-brown leather scales like feathers; olive quilted doublet with toggles; brown belt with brass buckle carrying bundled reed and bark sticks, a quill case and rolled scrolls tied with cord; laced leather bracers; dark brown trousers with leg wraps; muddy brown leather boots. Wren: androgynous teenager about 15, slim, about 1.6 m tall, head one seventh of body height, short messy dark-brown hair with clear separated locks, warm light skin with faint freckles and rosy cheeks, large calm brown eyes with clean irises and catchlights, gentle neutral expression; fingertips stained black with ink with a tiny warm golden glow at the tips. Pose: neutral A-pose for rigging, arms straight and angled about 35 degrees away from the body, hands open and relaxed, feet shoulder-width apart, facing the camera, front view, the whole body from head to boots fully visible and centered with margin. Background: seamless plain warm light-grey, soft even studio light from the front-left, no cast shadow. Style: hand-painted stylized realism of a warm storybook medieval-fantasy action RPG, rich true colours (not washed out), every garment detail clean and readable: seams, stitching, buckles, folds. Constraints: no text, no logo, no watermark, nothing in the hands, no weapon, single character only, not a copy of any existing game character.
```

### outfit_cold

Riferimento: job 68ddebce-85da-4fbd-bcfb-d60357d84a08 (tavola wren_outfit_fantasy.jpg (5cd44c8a)). Base 3D: job 8db78da4-9d1e-43e1-94d0-e6ff2a145a2f, face_count 200000, PBR.

```text
Clean full-body production reference for 3D modelling of the FOURTH (rightmost) character in the reference sheet: Wren in the Cold outfit for frozen lands. Faithful to the sheet: slate-blue felted wool long coat to below the knee with thick cream sheepskin fur trim on hem, cuffs and collar, faint pale embroidered geometric pattern near the hem, light frost on the shoulders; blue-grey knitted wool hat with sheepskin ear flaps and fur brim; long grey knitted scarf with fringe; grey felt mittens; wide brown leather belt with brass buckle; brown leather satchel with a thick book; a small iron-and-horn lantern hanging at the left hip; a spare mitten on a cord; dark trousers tucked into grey fur-topped felt boots. Wren: androgynous teenager about 15, slim, about 1.6 m tall, head one seventh of body height, short messy dark-brown hair with clear separated locks, warm light skin with faint freckles and rosy cheeks, large calm brown eyes with clean irises and catchlights, gentle neutral expression; fingertips stained black with ink with a tiny warm golden glow at the tips. Pose: neutral A-pose for rigging, arms straight and angled about 35 degrees away from the body, hands open and relaxed, feet shoulder-width apart, facing the camera, front view, the whole body from head to boots fully visible and centered with margin. Background: seamless plain warm light-grey, soft even studio light from the front-left, no cast shadow. Style: hand-painted stylized realism of a warm storybook medieval-fantasy action RPG, rich true colours (not washed out), every garment detail clean and readable: seams, stitching, buckles, folds. Constraints: no text, no logo, no watermark, nothing in the hands, no weapon, single character only, not a copy of any existing game character.
```

### wpn_sword

Riferimento: job edfdef08-5b77-4fdd-94df-0ea25485c38b (tavola wren_armi_fantasy.jpg (f1beb178)). Base 3D: job c5f54bee-2f57-42b0-b76c-c145712c4105, face_count 100000, PBR.

```text
Clean production reference of the SWORD in the top row (second from left) of the reference sheet: an original short arming sword carried by Wren, the young binder. Faithful to the sheet: about 75 cm long, broad straight steel blade with a slightly clipped point, a shallow fuller etched with a fine scrollwork pattern, hammered surface with soft grey highlights and light edge wear; steel crossguard with curled scroll ends; grip wrapped in deep oxblood-red leather with criss-cross binding; round steel pommel with a small inset brass disc showing an open book. Presentation: the whole object fully visible, gentle three-quarter view, centered with margin, nothing cropped, single object only, on a seamless plain warm light-grey background, soft even studio light from the upper left, no cast shadow, no hands, no stand. Style: hand-painted stylized realism of a warm storybook medieval-fantasy action RPG, rich true colours (not washed out), painterly but with clear readable forms, crisp silhouette and clean surfaces, materials clearly distinct. Constraints: no text, no runes, no labels, no logo, no watermark, no frame, no parchment, no second object, not a copy of any existing game item.
```

### wpn_knife

Riferimento: job fa89e0a3-02a0-4705-a70c-a3b6c84d9078 (tavola wren_armi_fantasy.jpg (f1beb178)). Base 3D: job 33810151-367a-4028-b720-ca2909da2cb4, face_count 100000, PBR.

```text
Clean production reference of the KNIFE in the top row (third panel, the right blade with the tassel) of the reference sheet: an original binder's knife carried by Wren. Faithful to the sheet: about 35 cm long, slender leaf-shaped steel blade with a central ridge and slight edge wear; small brass guard ring; handle of pale bone wrapped with cream linen cord in tight spirals, a brass ferrule and a small bone pommel; a golden-ochre silk tassel hanging from a cord loop at the pommel. Presentation: the whole object fully visible, gentle three-quarter view, centered with margin, nothing cropped, single object only, on a seamless plain warm light-grey background, soft even studio light from the upper left, no cast shadow, no hands, no stand. Style: hand-painted stylized realism of a warm storybook medieval-fantasy action RPG, rich true colours (not washed out), painterly but with clear readable forms, crisp silhouette and clean surfaces, materials clearly distinct. Constraints: no text, no runes, no labels, no logo, no watermark, no frame, no parchment, no second object, not a copy of any existing game item.
```

### wpn_awl

Riferimento: job 15d615e4-8cf0-4dce-ae0e-6b8e84057e77 (tavola wren_armi_fantasy.jpg (f1beb178)). Base 3D: job 1866c90f-a294-4a76-91be-b696900816b8, face_count 100000, PBR.

```text
Clean production reference of the AWL-DAGGER in the top row (third panel, the left needle-thin blade) of the reference sheet: an original binder's awl-dagger, a long bookbinding awl turned into a stiletto, carried by Wren. Faithful to the sheet: about 40 cm long, very thin square-section steel spike tapering to a needle point; small brass collar guard; handle of pale bone wrapped with cream linen cord, brass ferrule, rounded bone pommel. Presentation: the whole object fully visible, gentle three-quarter view, centered with margin, nothing cropped, single object only, on a seamless plain warm light-grey background, soft even studio light from the upper left, no cast shadow, no hands, no stand. Style: hand-painted stylized realism of a warm storybook medieval-fantasy action RPG, rich true colours (not washed out), painterly but with clear readable forms, crisp silhouette and clean surfaces, materials clearly distinct. Constraints: no text, no runes, no labels, no logo, no watermark, no frame, no parchment, no second object, not a copy of any existing game item.
```

### wpn_maul

Riferimento: job 89cb0791-3435-490e-a022-06d2e87e2ddd (tavola wren_armi_fantasy.jpg (f1beb178)). Base 3D: job adbbfd82-3065-42e7-94f1-881fbb352e06, face_count 100000, PBR.

```text
Clean production reference of the MAUL in the top row (rightmost panel) of the reference sheet: an original binder's mallet-maul carried by Wren. Faithful to the sheet: about 90 cm long; large rectangular oak hammer head with visible wood grain, both striking faces capped by riveted iron plates with square rivets and iron corner bands, a small gold-painted mark on the side; straight ash haft with a dark brown leather grip wrap, an iron collar under the head and a short iron spike at the butt. Presentation: the whole object fully visible, gentle three-quarter view, centered with margin, nothing cropped, single object only, on a seamless plain warm light-grey background, soft even studio light from the upper left, no cast shadow, no hands, no stand. Style: hand-painted stylized realism of a warm storybook medieval-fantasy action RPG, rich true colours (not washed out), painterly but with clear readable forms, crisp silhouette and clean surfaces, materials clearly distinct. Constraints: no text, no runes, no labels, no logo, no watermark, no frame, no parchment, no second object, not a copy of any existing game item.
```

### wpn_flail

Riferimento: job 676da2b6-7f84-446f-9e0d-0c432a485ec5 (tavola wren_armi_fantasy.jpg (f1beb178)). Base 3D: job d2b075c3-b398-4cb5-83c9-b5eb2af927d0, face_count 100000, PBR.

```text
Clean production reference of the FLAIL in the bottom row (leftmost panel) of the reference sheet: an original threshing-flail weapon carried by Wren. Faithful to the sheet: a straight worn ash handle about 70 cm with two iron bands near the top; an iron ring and a short chain of thick forged links; a cylindrical oak striker about 25 cm long bound by two iron bands and studded with short pyramidal iron spikes; dark wood grain and light iron wear. The chain hangs in a gentle natural curve. Presentation: the whole object fully visible, gentle three-quarter view, centered with margin, nothing cropped, single object only, on a seamless plain warm light-grey background, soft even studio light from the upper left, no cast shadow, no hands, no stand. Style: hand-painted stylized realism of a warm storybook medieval-fantasy action RPG, rich true colours (not washed out), painterly but with clear readable forms, crisp silhouette and clean surfaces, materials clearly distinct. Constraints: no text, no runes, no labels, no logo, no watermark, no frame, no parchment, no second object, not a copy of any existing game item.
```

### wpn_grapnel

Riferimento: job e34e203b-1ef2-4ded-bc17-f86759460c58 (tavola wren_armi_fantasy.jpg (f1beb178)). Base 3D: job 2432e143-1555-4179-981e-1bf7cb9c3972, face_count 100000, PBR.

```text
Clean production reference of the HARPOON-GRAPNEL in the bottom row (second panel) of the reference sheet: an original marsh harpoon with a grappling hook carried by Wren. Faithful to the sheet: straight ash shaft about 1.5 m with hemp cord wrapping near the head and at the grip; forged iron head with a barbed arrow point and a single back-curving hook; a coil of thick hemp rope tied to the shaft and lying in loose loops beside it as one connected object. Presentation: the whole object fully visible, gentle three-quarter view, centered with margin, nothing cropped, single object only, on a seamless plain warm light-grey background, soft even studio light from the upper left, no cast shadow, no hands, no stand. Style: hand-painted stylized realism of a warm storybook medieval-fantasy action RPG, rich true colours (not washed out), painterly but with clear readable forms, crisp silhouette and clean surfaces, materials clearly distinct. Constraints: no text, no runes, no labels, no logo, no watermark, no frame, no parchment, no second object, not a copy of any existing game item.
```

### wpn_sling

Riferimento: job 50ede4bd-b150-49bc-926e-9b13537e2052 (tavola wren_armi_fantasy.jpg (f1beb178)). Base 3D: job 613df336-0f98-423e-b237-bd27085175c2, face_count 100000, PBR.

```text
Clean production reference of the SLING in the bottom row (third panel) of the reference sheet: an original shepherd's sling carried by Wren. Faithful to the sheet: a diamond-shaped stitched brown leather cradle with visible saddle stitching, two long braided hemp cords ending in a finger loop and a knotted release tab, laid out in loose curves; beside it, as part of the same set, a small drawstring burlap pouch spilling a few smooth river stones in grey, ochre and rust, one stone with a carved spiral. Presentation: the whole object fully visible, gentle three-quarter view, centered with margin, nothing cropped, single object only, on a seamless plain warm light-grey background, soft even studio light from the upper left, no cast shadow, no hands, no stand. Style: hand-painted stylized realism of a warm storybook medieval-fantasy action RPG, rich true colours (not washed out), painterly but with clear readable forms, crisp silhouette and clean surfaces, materials clearly distinct. Constraints: no text, no runes, no labels, no logo, no watermark, no frame, no parchment, no second object, not a copy of any existing game item.
```

### wpn_crossbow

Riferimento: job deefafab-785c-4b97-8453-ec87c26536ee (tavola wren_armi_fantasy.jpg (f1beb178)). Base 3D: job 41cb1770-78f9-46b3-afc2-632c866a3c94, face_count 100000, PBR.

```text
Clean production reference of the CROSSBOW in the bottom row (rightmost panel) of the reference sheet: an original light hunting crossbow carried by Wren. Faithful to the sheet: carved walnut stock with interlaced knotwork carving on the butt, iron trigger lever underneath, iron stirrup at the front; a recurved composite bow prod of horn and wood bound with cord at the centre; a taut twisted bowstring; a loaded bolt in the groove; two spare bolts with grey-white fletching lying beside it. Presentation: the whole object fully visible, gentle three-quarter view, centered with margin, nothing cropped, single object only, on a seamless plain warm light-grey background, soft even studio light from the upper left, no cast shadow, no hands, no stand. Style: hand-painted stylized realism of a warm storybook medieval-fantasy action RPG, rich true colours (not washed out), painterly but with clear readable forms, crisp silhouette and clean surfaces, materials clearly distinct. Constraints: no text, no runes, no labels, no logo, no watermark, no frame, no parchment, no second object, not a copy of any existing game item.
```

### tool_bait

Riferimento: job 57a87af3-5a52-4bf0-86fb-702c43ff5ad8 (tavola wren_oggetti_fantasy.jpg (3878135e)). Base 3D: job f9cadcf0-ef7c-4cf8-bb5d-821966f34fbb, face_count 60000, PBR.

```text
Clean production reference of the BAIT BUNDLE in the top-left panel of the reference sheet: an original quick-use item, a lure for beasts. Faithful to the sheet: a parcel of coarse off-white cheesecloth folded around dark red raw meat chunks that show at the open ends, tied with hemp twine in a bow, a clean knuckle bone tucked under the twine, a sprig of fresh thyme; small grease stains on the cloth. About 25 cm long. Presentation: the whole object fully visible, gentle three-quarter view, centered with margin, nothing cropped, single object only, on a seamless plain warm light-grey background, soft even studio light from the upper left, no cast shadow, no hands, no stand. Style: hand-painted stylized realism of a warm storybook medieval-fantasy action RPG, rich true colours (not washed out), painterly but with clear readable forms, crisp silhouette and clean surfaces, materials clearly distinct. Constraints: no text, no runes, no labels, no logo, no watermark, no frame, no parchment, no second object, not a copy of any existing game item.
```

### tool_smoke

Riferimento: job f51d6e9e-67f8-48fb-91b1-314de9348a4f (tavola wren_oggetti_fantasy.jpg (3878135e)). Base 3D: job c8fcb8a7-e0cc-4ba1-9fa8-cdca4881ebcf, face_count 60000, PBR.

```text
Clean production reference of the SMOKE POT in the top row (second panel) of the reference sheet: an original quick-use item, a clay smoke bomb. Faithful to the sheet: round terracotta pot about 15 cm tall with a short neck, warm red-orange fired clay with a carved band of spiral waves around the belly and two incised lines; a pale cork stopper with a twisted hemp fuse; no smoke, no fire (the fuse is unlit). Presentation: the whole object fully visible, gentle three-quarter view, centered with margin, nothing cropped, single object only, on a seamless plain warm light-grey background, soft even studio light from the upper left, no cast shadow, no hands, no stand. Style: hand-painted stylized realism of a warm storybook medieval-fantasy action RPG, rich true colours (not washed out), painterly but with clear readable forms, crisp silhouette and clean surfaces, materials clearly distinct. Constraints: no text, no runes, no labels, no logo, no watermark, no frame, no parchment, no second object, not a copy of any existing game item.
```

### tool_cucumber

Riferimento: job 7b54e931-acaf-4891-8acd-55ccf70c6203 (tavola wren_oggetti_fantasy.jpg (3878135e)). Base 3D: job b214d8eb-d686-4e77-a0d5-831c718c867c, face_count 60000, PBR.

```text
Clean production reference of the CUCUMBER OFFERING in the top row (third panel) of the reference sheet: an original quick-use item, an offering for water spirits. Faithful to the sheet: a fresh bumpy dark-green cucumber about 25 cm long with a short stem, tied with a thin red cord in a small bow, lying on a folded mat of woven green bamboo strips bound with pale cord, with a small blank paper slip tucked under the cucumber (no writing on it). Presentation: the whole object fully visible, gentle three-quarter view, centered with margin, nothing cropped, single object only, on a seamless plain warm light-grey background, soft even studio light from the upper left, no cast shadow, no hands, no stand. Style: hand-painted stylized realism of a warm storybook medieval-fantasy action RPG, rich true colours (not washed out), painterly but with clear readable forms, crisp silhouette and clean surfaces, materials clearly distinct. Constraints: no text, no runes, no labels, no logo, no watermark, no frame, no parchment, no second object, not a copy of any existing game item.
```

### tool_bandage

Riferimento: job 484d7383-b3bc-4180-b6c4-1edc1cb53893 (tavola wren_oggetti_fantasy.jpg (3878135e)). Base 3D: job c58dc618-ae19-44f5-81ab-40cfba042cee, face_count 60000, PBR.

```text
Clean production reference of the BANDAGE KIT in the top-right panel of the reference sheet: an original quick-use healing item. Faithful to the sheet: a thick roll of coarse cream linen bandage tied with hemp twine with a loose unrolled end, next to a small glass jar of brown herbal salve with a cloth cover tied by red string and a green leaf on the label area (no writing). About 20 cm wide as a pair. Presentation: the whole object fully visible, gentle three-quarter view, centered with margin, nothing cropped, single object only, on a seamless plain warm light-grey background, soft even studio light from the upper left, no cast shadow, no hands, no stand. Style: hand-painted stylized realism of a warm storybook medieval-fantasy action RPG, rich true colours (not washed out), painterly but with clear readable forms, crisp silhouette and clean surfaces, materials clearly distinct. Constraints: no text, no runes, no labels, no logo, no watermark, no frame, no parchment, no second object, not a copy of any existing game item.
```


## Colbacco e reticella (metodo D-051, muse_image_2_0, 16:9, 2K; riferimento la tavola outfit 5cd44c8a)

### Colbacco (job 041dd21d-f68a-47b3-83f3-80c781ccffed; base 3D 50d34f4c-d033-4a90-9ee7-5f9b3a8771cb, Hunyuan 3.1 dalle 4 viste)

```text
Orthographic prop turnaround plate for a stylized 3D fantasy action RPG, made as the exact reference for building a 3D model of one hat, one single 16:9 image on a plain flat neutral mid-grey background (#8C8C8C), no floor, no cast shadows. Four views of the SAME empty hat in one row, left to right: front view, left side view, back view, right side view, all exactly the same size and scale, same baseline, generous empty space between them, nothing overlapping or cropped. Prop: the fur-lined winter cap worn by Wren, a 15-year-old binder, in the Cold outfit of the reference sheet (rightmost character); sized for a teenager's head, about 22 cm wide and 18 cm tall without the flaps, shown alone with no head inside, keeping its round worn shape. Shape: a rounded dome crown of slate-blue felted wool (#5E6F86) made of six stitched panels with visible seams and a small round wool button on top; a thick turned-up brim of cream sheepskin fur (#E6DCC8) with soft clumped tufts all around; two long ear flaps of the same fur-lined felt hanging down on the sides to below the jaw line, each ending in a rounded edge, with a thin brown leather tie (#6B4A2F) at the tip. Materials: matte felt with fine fibrous texture, soft fluffy fur clearly separated in tufts, a few tiny frost flecks on the crown. Lighting: flat, even, shadowless studio light from the front, no rim light, no highlights painted on the surfaces, pure local colour. STYLE: stylized storybook 3D look with clean ink outlines, painterly soft light, saturated but harmonious colours, small toon specular glints, readable silhouette, no film grain, no paper texture, no vignette. CONSTRAINTS: no text, no labels, no logos, no watermark, no existing franchise designs, original design, no head, no mannequin, no hands, no extra objects, no extra views or insets.
```

### Reticella (job ee6463c1-13c7-4295-8123-250eb4724c4c; base 3D 98b0bb72-d47e-4e89-9923-16bc09c18183)

```text
Orthographic prop turnaround plate for a stylized 3D fantasy action RPG, made as the exact reference for building a 3D model of one hanging net bag, one single 16:9 image on a plain flat neutral mid-grey background (#8C8C8C), no floor, no cast shadows. Four views of the SAME bag in one row, left to right: front view, left side view, back view, right side view, all exactly the same size and scale, hanging straight down at the same height, generous empty space between them, nothing overlapping or cropped. Prop: the small forager's net bag that Wren, a 15-year-old binder, carries at the right hip in the Water outfit for the marshes of Stillmere (third character of the reference sheet); about 30 cm tall and 20 cm wide, light, holding a few river finds. Shape: a teardrop-shaped bag of knotted hemp cord netting (#CDBB94) with clear diamond-shaped open meshes about 2.5 cm wide and visible knots at every crossing, drawn as a thick, chunky, readable net, not fine lace; a rim of a bent willow ring (#8A6A44) at the top wrapped in cord; a short braided hemp hanging strap with a small brown leather loop (#6B4A2F) and a brass ring for the belt; inside, filling the lower half and seen through the meshes, three smooth river stones in grey and ochre, a bunch of green reed stems (#5F7A3A) and a pale freshwater shell. Materials: matte rough hemp, waxed willow, worn leather, dull brass. Lighting: flat, even, shadowless studio light from the front, no rim light, no highlights painted on the surfaces, pure local colour. STYLE: stylized storybook 3D look with clean ink outlines, painterly soft light, saturated but harmonious colours, small toon specular glints, readable silhouette, no film grain, no paper texture, no vignette. CONSTRAINTS: no text, no labels, no logos, no watermark, no existing franchise designs, original design, no person, no hands, no belt, no extra objects, no extra views or insets.
```
