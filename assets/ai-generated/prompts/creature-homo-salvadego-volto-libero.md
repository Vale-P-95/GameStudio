# Prompt Higgsfield: Homo salvadego con volto libero (tavola v2)

21/12/2026. Rifatta la tavola multivista dell'Homo salvadego con la clausola FACE CLEAR di `design/art/guida-prompt-higgsfield.md` §7
(regola di Valerio del 21/12/2026) e con la testa dritta sul busto (skill `fedelta-riferimento` §3b). La base precedente
(`98518118`) aveva ciocche sottili e sopracciglia a punte davanti al viso: due giri di correzione in Blender (PR 263 e 273)
non le hanno tolte del tutto. Fonti come la tavola v1: `design/bestiary/bestiario.md`, `design/bestiary/prompt-produzione/coppie-01-04.md`,
`assets/ai-generated/prompts/creature-homo-salvadego-cuero-fedeli.md`.

Modello: seedream_5_5, 4k, 21:9, 2,5 crediti. Base: `hunyuan3d_v3_1_image_to_3d`, 500.000 facce, PBR, 22 crediti, da tre viste
(fronte, retro, sinistra): la vista destra è scartata perché non mostra la clava.

| Cosa | Job | File |
| --- | --- | --- |
| Tavola v2 | `5c995188-ab93-46a2-a869-d5d864ff5105` | `assets/art/concept/creatures/homo-salvadego/homo_salvadego_v2_tavola_multivista.jpg` e `homo_salvadego_v2_{fronte,retro,sinistra,destra}.png` |
| Base 3D | `07732960-8f76-49bd-a5f5-b42345f6de03` | URL sotto |

Controllo del volto sulle viste (`face_clear_check.py`, codice 0): fronte, fronte alta e guance libere in tutte le viste,
capelli tirati indietro dietro le orecchie, barba che parte sotto gli zigomi. Prova:
`production/qa/evidence/fedelta-riferimento/volto-viste-homo-salvadego-v2.jpg`. Nota: le viste laterali sono di 3/4 più che di
profilo vero, e nella vista destra manca la clava.

## Prompt

```text
Orthographic character turnaround plate of a stylized 3D fantasy action RPG creature, made as the exact reference for building a 3D model, one single 21:9 image on a plain flat neutral mid-grey background (#8C8C8C), no floor, no cast shadows. Four full-body views of the SAME figure in one row, left to right: front view (facing the camera), left side view (true 90 degree profile showing his left side, face pointing to the left edge of the frame), back view, right side view (true 90 degree profile showing his right side, face pointing to the right edge of the frame). All four figures exactly the same height and scale, bare feet on the same baseline, generous empty space between figures, nothing overlapping, nothing cropped by the frame. Subject: the Homo salvadego, the wild man of the Alpine mountain woods, a huge, strong, solitary man about 2.1 m tall, a head and a half taller than a person; imposing and feared but not evil, watchful, calm and wise. Anatomy: fully human proportions scaled up and heavier: very broad shoulders, deep barrel chest, thick arms and legs, big rough hands with five thick separate fingers and visible knuckles and nails, big bare feet with five long toes standing flat; head held perfectly straight and aligned with the chest, the face pointing exactly the same direction as the torso in every view, no head turn or tilt; a weathered human face with a broad forehead, heavy brow ridge, a broad nose, deep-set sharp attentive grey-brown eyes with visible iris, round pupil and a small highlight, lines of age around the eyes, closed mouth with the lips visible just above the beard. Hair: covered in shaggy hair from the neck to the feet like a coat, drawn as a few thick compact wavy locks with clear direction and volume, no thin flyaway strands or wisps, warm grey-brown #6E5E4A with lighter grey streaks #A79C88 at the temples and in the beard. The head hair is swept straight back from a clean hairline high on the forehead, passes behind the ears and falls down the back as an enormous mane to the back of the knees, blending into the body hair. FACE CLEAR: the forehead, eyes, nose, cheeks and mouth are completely free and uninterrupted in every view; no strand, fringe tip, curl or loose wisp hangs in front of the skin of the face; the eyebrows are two soft solid rounded shapes of grey-brown #5E5040, smooth like felt, not spiky hair; a short trimmed moustache sits only above the upper lip; the enormous beard starts below the cheekbones with a clean, sharp upper edge along the jaw, grows downward from the jaw and chin and hangs in front of the chest and belly to the knees as one thick central mass split into five or six large readable locks, about 30 percent exaggerated. A few oak leaves, small patches of green moss and small twigs are caught only in the lower beard and in the mane on the back, never near the face. Skin: tanned and weathered #A37E5E on face, ears, palms, soles and knees, smooth even colour with fine wrinkles, no painted hair or stubble on the cheeks. Accessories: a belt of twisted bark at the waist with three small bundles of dried herbs tied to it, one sprig with a small gold glint, the only gold detail; in his right hand a large rough wooden club, a cut young tree trunk about 1.4 m long, pale debarked wood #B49A72 with visible grain, the heavy dark root knot #5A4A38 at the lower end with a few cut root stubs. Pose: neutral relaxed standing pose, legs slightly apart and straight, arms hanging slightly away from the body with a clear gap between arms, torso and beard, the right hand holding the club pointing straight down beside the right leg with the root knot near the ground and a clear gap between club and leg, the left hand open and relaxed, identical pose in every view. Lighting: flat, even, shadowless studio light from the front, no rim light, no highlights painted on the surfaces, so the colours read as pure local colour. STYLE: stylized storybook 3D look with clean thin sepia outlines, painterly soft light, saturated but harmonious colours, readable chunky silhouette, clean crisp detail on hair, hands, feet and face, no film grain, no paper texture, no vignette. CONSTRAINTS: original design, a man not an animal, no nudity (the body hair covers him like a coat), no text, no labels, no logos, no watermark, no red marks, no stamped emblems, no accessories that are not listed, not a yeti, not a bigfoot or sasquatch, not an ape or gorilla, not a caveman cliché, not a dwarf, not resembling any existing game or film character, no gore, no leaves falling, no smoke, no glow rings, no particles, no extra views or insets.
```

## Base 3D

URL: https://d8j0ntlcm91z4.cloudfront.net/user_3Fu1G9MEjO0K7LUsw5kNmZDb0eA/hf_20261221_191428_07732960-8f76-49bd-a5f5-b42345f6de03.glb

Controllo sulla base (`glb_face_preview.py --bot 0.80`, codice 0): fronte, occhi, naso e guance liberi in tutte e quattro le
viste, anche dalla camera di gioco; testa dritta sul busto; sopracciglia come due masse morbide; barba che parte sotto gli zigomi.
Prova: `production/qa/evidence/fedelta-riferimento/volto-base-homo-salvadego-v2.jpg`.
