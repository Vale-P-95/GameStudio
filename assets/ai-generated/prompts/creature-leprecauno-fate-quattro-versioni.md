# Prompt Higgsfield: tavole finali delle quattro nuove versioni di Leprecauno e Fate

22/12/2026. Scelta di Valerio: quattro nuove basi (leprecauno panciuto, leprecauno anziano, fata uomo, fata tonda); le altre versioni
si ricavano in Blender senza crediti. Tavole `seedream_5_5`, 2k, 16:9, 1,5 crediti ciascuna, con la tavola di gruppo come `image`.
Basi `hunyuan3d_v3_1_image_to_3d`, 500.000 facce, PBR, 22 crediti ciascuna. Totale 94 crediti.

| Versione | Tavola (job) | Riferimento | Base 3D (job) | Viste usate |
| --- | --- | --- | --- | --- |
| `leprecauno_panciuto` | `a1dfc30a-b0b3-438b-9401-3285ce2aa014` | `f3480fdf-f8d8-49f5-a3e3-9e354e3180ee` | `0f1fd7ee-1556-4139-a6af-3ac4afa90964` | fronte (specchiata), retro, sinistra |
| `leprecauno_anziano` | `a415d3e2-f095-41c3-8cf9-f66a1b519e06` | `f3480fdf-f8d8-49f5-a3e3-9e354e3180ee` | `8048723c-f748-4747-9bf2-305534f185d5` | tutte e quattro |
| `fata_uomo` | `8e86a38c-5925-4a2b-a681-85f8721b5863` | `58bccea4-6ff2-471d-a475-7a8ce9892f51` | `cf3a4cea-c49b-43e9-b3c5-4b40a1a64b61` | fronte, retro, sinistra |
| `fata_tonda` | `c023df47-769c-4c03-8890-61e2d84055db` | `58bccea4-6ff2-471d-a475-7a8ce9892f51` | `52f4a33f-5603-4e45-9a89-75c7d484ae3d` | tutte e quattro |

**Ritocchi alle viste prima della base:** iridi e pupille coperte di avorio piatto (gli occhi si modellano a parte); stelle tolte dalle
monete del panciuto; nastro pendente tolto dalla fascia della fata uomo. Nel panciuto la scarpa cambiava piede tra una vista e l'altra:
la vista di fronte è specchiata e il profilo destro è escluso; nella fata uomo il profilo destro è escluso perché manca il petalo sul fianco.

Ogni prompt è: **apertura comune** + parte specifica + **chiusura comune** + vincoli.

## Apertura comune

```text
Orthographic character turnaround plate for a stylized 3D fantasy action RPG, made as the exact reference for building a 3D model, one single 16:9 image on a plain flat neutral mid-grey background (#8C8C8C), no floor, no cast shadows. Four full-body views of the SAME character in one row, left to right: front view, left side view (nose pointing to the left edge), back view, right side view (nose pointing to the right edge). All four exactly the same height and scale, soles on the same baseline, generous empty space between figures, nothing overlapping, nothing cropped.
```

## Chiusura comune

```text
LIGHTING: flat, even, shadowless studio light from the front, no rim light, no highlights painted on the surfaces, pure local colour.
STYLE: stylized storybook 3D look with clean thin sepia outlines #4A3021, painterly soft forms, saturated but harmonious colours, chunky readable shapes, crisp clean detail in face, hands and [cloth, wood and leather | cloth, wicker and leather | leaves and cord | leaves and petals], no film grain, no paper texture, no vignette.
```

## leprecauno_panciuto

```text
The character is the FIRST figure on the left of the reference sheet (the stout one with the wide hat and the barrel); ignore the other three figures.
SUBJECT: a stout solitary fairy shoemaker turned travelling merchant from old Irish folktales, 85 cm tall, about three heads tall, a barrel belly, short thick legs, short neck, big soft hands; jovial, greedy, sharp, not a clown. Silhouette in one phrase: a wide hat, a round belly and a barrel with legs.
FACE CLEAR: round ruddy face #C98A68, bulbous nose, full cheeks, double chin, bald head; large round eyes, bright gold-green iris #C9A93A with a round dark pupil, thick lids, looking straight ahead; two thick solid grey eyebrows; long ears with rounded tips; one enormous white #D8D2C4 walrus moustache brushed sideways, sculpted as two thick solid masses that cover only the upper lip, no thin loose strands. Forehead, eyes, nose and cheeks completely free.
CLOTHES: wide flat round-brimmed dark-brown felt hat #4A3A2C, thick brim, worn level and pushed back so that the whole forehead, eyes and ears are visible from the front; mustard wool waistcoat #C08A2E tight over the belly, closed by ONE vertical row of five very big plain flat old-gold coins #D9A441; cream shirt #E6D9B8 with sleeves rolled to the elbow; brown leather belt with a plain square buckle; brown knee breeches #6B5236; ochre knitted stockings #B8975A. ONE SHOE ONLY: on his left foot a polished black leather shoe with a big square brass buckle; on his right foot no shoe, only the ochre stocking with a neat darned patch on the toe.
PACK: on his back an upright wooden barrel #8A5A34 with two dark iron hoops, as tall as his torso, carried with two wide leather shoulder straps; two small closed doors with round brass knobs on its back, one short brass tap at the bottom of its right side, a rolled cloth tied on top.
POSE: neutral relaxed A-pose, arms well away from the belly, empty hands open with five separate fingers, legs apart, head upright, identical in every view.
CONSTRAINTS: original design, no green clothing, no shamrock, no pot of gold, no pipe, no buckle on the hat, no red beard, no stars or marks on the coins, no text, no labels, no logos, no watermark, no smoke, no glow, no extra views, no insets, no close-ups, no props in the hands, not resembling any existing mascot, film or game character.
```

## leprecauno_anziano

```text
The character is the THIRD figure of the reference sheet (the ancient one with the blue hood, the braided beard and the wicker basket); ignore the other three figures.
SUBJECT: the oldest of the solitary fairy shoemakers turned travelling merchants from old Irish folktales, 75 cm tall, about three heads tall, thin and withered, back strongly rounded and head carried forward, knees slightly bent, big bony hands; patient, cunning, a little sad, not evil. Silhouette in one phrase: a pointed hood, a long braid and a basket taller than its owner.
FACE CLEAR: weathered nut-brown skin #B98260 with deep clean wrinkles, long hooked nose, sunken cheeks, high cheekbones; large round eyes, bright gold-green iris #C9A93A with a round dark pupil, heavy lids, looking straight ahead; two thick solid silver eyebrows; long ears with rounded tips coming out through the sides of the hood. Beard: silver #BDB8AE, starting under the lower lip, one thick solid braid hanging down the front to his knees, closed at the end by one plain gold coin #D9A441, no thin loose strands. Forehead, eyes, nose and cheeks completely free of hair and of cloth shadow.
CLOTHES: a deep slate-blue #4F6272 wool cloak with a tall soft pointed hood worn back enough to show the whole face, thick heavy cloth with three square ochre patches #A8803C, open at the front, reaching the calves, hem uneven but thick, no thin tatters; under it a brown tunic #6B5236, a leather belt with one small pouch, a vertical row of three plain gold coins as buttons on the chest; rust-brown knitted stockings #8A4B2E. ONE SHOE ONLY: on his left foot a worn dark-brown leather shoe with a square brass buckle; on his right foot no shoe, only the knitted stocking with a neat darned patch on the toe.
PACK: on his back a tall round wicker basket #A8763E with thick simple weave, taller than his head, carried with two wide leather shoulder straps, covered on top by a cream cloth #D8C9A4 tied down, one rolled cloth lying across it, nothing sticking out.
POSE: neutral relaxed A-pose with the rounded back, arms away from the cloak, empty hands open with five separate fingers, legs apart, identical in every view. NO walking stick: it is built separately.
CONSTRAINTS: original design, exactly one shoe, no green clothing, no shamrock, no pot of gold, no pipe, no red beard, no stars or marks on the coins, no text, no labels, no logos, no watermark, no smoke, no glow, no extra views, no insets, no close-ups, no props in the hands, not resembling any existing wizard, dwarf, mascot, film or game character.
```

## fata_uomo

```text
The character is the FIRST figure on the left of the reference sheet (the tall man with the spiky green hair and the violet sash); ignore the other three figures and leave out his wings.
SUBJECT: a marsh fairy man of the reed beds from old Irish and British folktales, an adult man 40 cm tall, about six heads tall, tall, lean and long-limbed, long neck, long hands and long narrow bare feet; ageless, watchful, proud, dangerous to the rude. Silhouette in one phrase: a clump of sedge that learned to stand.
FACE CLEAR: an adult male face, angular jaw, long straight nose, high cheekbones, thin closed mouth; skin pale moss-ivory #DDE0C4 with a soft green blush #9DB38A on cheeks, nose tip and fingertips; very large almond eyes slightly slanted, clear green iris #5E9A6A with a dark vertical oval pupil, looking straight ahead, clean dark upper lid; long leaf-shaped pointed ears lying back; two thick solid dark-green eyebrows. The whole forehead, eyes, cheeks and mouth are free of hair.
HAIR: a stiff upright crest of about fifteen thick pointed sedge blades #4F5A34, broad and solid like leaves, rising up and back from the hairline, no thin strands.
CLOTHES: a sleeveless short tunic of long overlapping iris leaves #6F8350 with clear lengthwise veins, crossed over the chest, high collar, two pointed leaf shoulder pieces, the skirt of the tunic made of thick pointed leaves ending above the knee over short dark-green leaf breeches; one violet iris petal #7A6A9E worn as a sash from the left shoulder to the right hip, lying flat on the tunic and ending at the hip; a belt of twisted ochre reed #C9A961; wrists and calves wrapped in neat bands of ochre reed cord. Between the shoulder blades two small smooth ochre bumps where wings attach. NO WINGS in this plate: wings are built separately.
POSE: neutral relaxed A-pose standing on his bare feet, arms held about 35 degrees away from the body, empty hands with five separate fingers, legs slightly apart, head upright, mouth closed, identical in every view.
CONSTRAINTS: original design, fully dressed, no wings, no wand, no crown, no jewels, no weapons, no hanging ribbon, no text, no labels, no logos, no watermark, no smoke, no glow, no thin transparent parts, no extra views, no insets, no close-ups, no props in the hands, not resembling any existing film, toy or game elf or fairy.
```

## fata_tonda

```text
The character is the THIRD figure of the reference sheet (the stout woman with the lily pad hat and the yellow petal dress); ignore the other three figures and leave out her wings.
SUBJECT: a marsh fairy matron of the reed beds from old Irish and British folktales, a mature adult woman about fifty years old in look, 28 cm tall, about four heads tall, stout and strong, broad shoulders and hips, plump arms and calves, short neck, small bare feet; cheerful, motherly, shrewd, offended easily. Silhouette in one phrase: a marsh marigold under a lily pad. Clearly a grown woman, not a child, not a baby, not a doll.
FACE CLEAR: a mature round face with full cheeks, soft smile lines beside the mouth, light crow's feet, a defined strong chin above a soft double chin, short rounded nose, closed mouth with a knowing smile; skin pale moss-ivory #DDE0C4 with a green-pink blush #C9A58A on the cheeks; large almond eyes, clear green iris #5E9A6A with a dark vertical oval pupil, looking straight ahead, clean dark upper lid; long leaf-shaped pointed ears; two solid moss-green eyebrows. The whole forehead, eyes, cheeks and mouth are free of hair.
HAIR: thick dark moss #6B7A3A parted in the middle and gathered in two big solid coiled buns at the sides of the head behind the ears, compact masses with a soft moss surface, no loose strands.
HAT: one whole thick round lily pad #7E8F5A with a single notch at the back and clear radial veins, as wide as her shoulders, sitting level on top of the head above the hairline, not hiding the forehead.
CLOTHES: a dress of thick overlapping marsh-marigold petals #D9AE45 with orange-gold bases #B97F2A: a short petal collar covering shoulders and chest, a fitted bodice, a full round skirt of two layers of petals to just below the knee over an under-layer of sage leaves #7E8F5A; a belt of twisted ochre reed #C9A961. Between the shoulder blades two small smooth ochre bumps where wings attach. NO WINGS in this plate: wings are built separately.
POSE: neutral relaxed A-pose standing on her bare feet, arms held about 35 degrees away from the body, empty hands with five separate fingers, legs slightly apart, head upright, identical in every view.
CONSTRAINTS: original design, fully dressed, no wings, no wand, no crown, no jewels, no text, no labels, no logos, no watermark, no smoke, no glow, no thin transparent parts, no extra views, no insets, no close-ups, no props in the hands, not resembling any existing film, toy or game fairy.
```
