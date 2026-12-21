# Prompt Higgsfield: kelpie e anguana fedeli al riferimento (metodo multivista, D-051)

21/12/2026. Una tavola multivista unica per creatura (regola di Valerio: più viste in una tavola), con profili veri a 90°
per evitare i fianchi impastati visti sul basajaun. Riferimenti approvati passati come `image_references`: kelpie-ref
`711ce6d2-d889-47e0-971a-49fb1c7bfcc0`, anguana-ref `818c3130-8526-461f-94e9-560380668612` (in `creature-kelpie-anguana.md`).
Fonti: `design/bestiary/prompt-produzione/coppie-01-04.md`, `design/bestiary/bestiario-note-interne.md` (anguana: zoccoli di
capra, niente piedi d'oca né coda di serpe), `design/art/guida-prompt-higgsfield.md` §7, `design/art/standard-qualita-creature-3d.md`.

Modello: seedream_5_5, 4k, 21:9, 2,5 crediti per tavola (preventivo). Le viste sono ritagliate in locale alla stessa scala
(quadrato comune, figure vicine mascherate col fondo) e caricate su Higgsfield come media.

| Creatura | Tavola (job) | File | Viste caricate (media id, ordine fronte, retro, sinistra, destra) |
| --- | --- | --- | --- |
| Kelpie | `619282ad-ff10-46c3-8715-534365e829c7` | `assets/art/concept/creatures/kelpie/kelpie_tavola_multivista.jpg` | ac488664, 0c5515f7, 87700fbf, dd9000d5 |
| Anguana | `b19c2d31-25b2-497f-902f-232c4f96c673` | `assets/art/concept/creatures/anguana/anguana_tavola_multivista.jpg` | 9711e7cd, 1eb417df, 485415fe, 06591d2e |

"Sinistra" è la vista in cui la creatura guarda verso il bordo sinistro della tavola (si vede il suo fianco sinistro).

Controllo del risultato: quattro figure alla stessa altezza in entrambe. Kelpie: profili veri, criniera e coda d'alghe a
nastri, briglia con due anelli, nessun corno. Anguana: zoccoli di capra con ciuffo, veste di lino sopra le caviglie, cintura
annodata con due capi; i profili sono quasi a 90° (lieve 3/4). Aggiunte del modello: cerchietto d'alghe sulla testa
dell'anguana, macchie d'acqua sull'orlo (previste dal prompt).

## Prompt kelpie

```text
Orthographic character turnaround plate of a stylized 3D fantasy action RPG creature, made as the exact reference for building a 3D model, one single 21:9 image on a plain flat neutral mid-grey background (#8C8C8C), no floor, no cast shadows. Keep exactly the design, colours and proportions of the attached reference image. Four full-body views of the SAME creature in one row, left to right: front view (head toward the camera), left side view (true 90 degree profile, the creature's left flank, head pointing to the left edge of the frame), back view (tail toward the camera), right side view (true 90 degree profile, the creature's right flank, head pointing to the right edge of the frame). All four figures exactly the same height and scale, hooves on the same baseline, generous empty space between figures, nothing overlapping, nothing cropped by the frame. Subject: the Kelpie, a malevolent water spirit in the shape of a heavy draught horse, about 1.6 m at the withers and 2.4 m long, back about 20 percent longer than a normal horse, calm and too still. Anatomy: deep chest, thick arched neck, long straight legs with heavy joints and broad dark hooves #3A3430, round powerful haunches, long refined head with large dark liquid eyes with visible iris and round pupil set slightly too far forward, soft rounded muzzle, closed mouth, small upright ears. Mane and tail: made entirely of dark green lake weed #3F5A3A in thick separate ribbon-like strands with small frilled leaves and a few pale bladder pods #B7B98A, mane hanging in long ropes down both sides of the neck almost to the knees, tail a long heavy bundle of weed hanging straight down below the hocks and slightly away from the legs; wet-looking but no drips. Materials: smooth flat-lying dappled grey coat #8E9592 like a seal pelt, legs darker #5C625F from the knees down, faint grey-green tint around muzzle and eyes. Accessories: only an old dark leather bridle #3B2F26 snug on the head, swollen with water, with two small dull brass rings at the bit; no reins, no saddle, no harness. Pose: neutral standing pose on four straight legs, front and hind legs clearly separated with visible gaps, head level, identical pose in every view. Lighting: flat, even, shadowless studio light from the front, no rim light, no highlights painted on the surfaces, so the colours read as pure local colour. STYLE: stylized storybook 3D look with clean thin sepia outlines, painterly soft light, saturated but harmonious colours, readable silhouette, clean detail, no film grain, no paper texture, no vignette. CONSTRAINTS: no text, no labels, no logos, no watermark, no existing franchise designs, original design, no accessories that are not listed, not a unicorn, no horn, no wings, no water, no smoke, no glow rings, no particles, no props, no extra views or insets.
```

## Prompt anguana

```text
Orthographic character turnaround plate of a stylized 3D fantasy action RPG creature, made as the exact reference for building a 3D model, one single 21:9 image on a plain flat neutral mid-grey background (#8C8C8C), no floor, no cast shadows. Keep exactly the design, colours and proportions of the attached reference image. Four full-body views of the SAME figure in one row, left to right: front view, left side view (true 90 degree profile showing her left side, face pointing to the left edge of the frame), back view, right side view (true 90 degree profile showing her right side, face pointing to the right edge of the frame). All four figures exactly the same height and scale, hooves on the same baseline, generous empty space between figures, nothing overlapping, nothing cropped by the frame. Subject: the Anguana, a mountain water spirit in the shape of a young woman about 1.65 m tall, slender with natural modest proportions, calm, guarded and dignified. Anatomy: gentle oval face, large dark brown eyes with visible iris and round pupil, straight small nose, closed lips with a faint reserved expression, slim arms, relaxed open hands with five separate fingers; below the dress hem, instead of human feet, a pair of small cloven goat feet with glossy dark brown hooves #3A2E24 and a short tuft of brown hair at the fetlock, clear and readable, standing flat. Hair: very long loose wavy dark chestnut hair #4B3A2A with green glints of river weed, falling down her back to the back of the knees in clearly separated wavy locks with direction and volume, one thin strand of green weed braided in with a small gold glint, kept behind the shoulders so arms and body outline stay clear. Materials: pale skin with a faint cool tint #E3DCCF. Clothing: a long loose modest dress of undyed linen #D8D2BE with long sleeves and a simple rounded neckline, visible linen weave and stitched seams, falling straight to just above the ankles so the hooves show, hem darkened by water; a simple woven belt in reed ochre #C9A961 with readable weave, tied in a knot at the front with two hanging ends. Pose: neutral relaxed A-pose, arms slightly away from the body with a clear gap to the dress, feet slightly apart, head straight, mouth closed, identical pose in every view. Lighting: flat, even, shadowless studio light from the front, no rim light, no highlights painted on the surfaces, so the colours read as pure local colour. STYLE: stylized storybook 3D look with clean thin sepia outlines, painterly soft light, saturated but harmonious colours, readable silhouette, clean detail, no film grain, no paper texture, no vignette. CONSTRAINTS: no text, no labels, no logos, no watermark, no existing franchise designs, original design, no accessories that are not listed, fully clothed, not sexualised, not a mermaid, no fish tail, not a faun, no horns, no water, no smoke, no particles, no props, no extra views or insets.
```

## Basi 3D

Modello `hunyuan3d_v3_1_image_to_3d`, 500.000 facce, PBR, quattro viste: 22 crediti ciascuna.

- Kelpie: job `7c39aa04-eb69-412e-8527-b7e324b1ee7f`
- Anguana: job `c6801768-0430-4e5f-b318-4ab0205a3ace`
- Kelpie GLB: https://d8j0ntlcm91z4.cloudfront.net/user_3Fu1G9MEjO0K7LUsw5kNmZDb0eA/hf_20261221_132335_7c39aa04-eb69-412e-8527-b7e324b1ee7f.glb
- Anguana GLB: https://d8j0ntlcm91z4.cloudfront.net/user_3Fu1G9MEjO0K7LUsw5kNmZDb0eA/hf_20261221_132337_c6801768-0430-4e5f-b318-4ab0205a3ace.glb
