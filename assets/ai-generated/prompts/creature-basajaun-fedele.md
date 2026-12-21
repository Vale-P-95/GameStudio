# Prompt Higgsfield: basajaun fedele al riferimento (metodo multivista)

21/12/2026. Prima prova del metodo approvato da Valerio ("ok procedi", vedi `docs/tools/strumenti-fedelta-3d.md`):
viste ortogonali coerenti con il riferimento approvato, poi base Hunyuan 3.1 Pro da più viste.

Fonti: `design/bestiary/schede-dettaglio/cedar-deep.md`, `design/bestiary/bestiario-note-interne.md` (pelo al ginocchio),
`design/art/guida-prompt-higgsfield.md`, `design/art/standard-qualita-creature-3d.md`. Riferimento passato come
`image_references`: job `157f8acc-f19b-4a5b-bb0b-3f8463225ee4` (basajaun-ref, in `creature-squonk-basajaun.md`).

Modello: seedream_5_5, 2k, 3:4, 1,5 crediti per vista (6 in tutto). Fondo grigio neutro invece del crema della guida,
perché le viste servono alla ricostruzione 3D.

## Viste

| Vista | Riga VIEW anteposta al prompt comune | Job | File |
| --- | --- | --- | --- |
| Fronte | VIEW: exact FRONT view, figure facing the camera straight on, symmetric. | `7d4eb87e-fa26-4288-984d-14e07aa0725b` | `assets/art/concept/creatures/basajaun/basajaun_vista_fronte.jpg` |
| Retro | VIEW: exact BACK view, figure facing away from the camera, showing the long hair cloak ending at the knees and the bare heels. | `53350708-3dd7-48e4-b983-ba9b074a7c55` | `.../basajaun_vista_retro.jpg` |
| Profilo destro (guarda a sinistra) | VIEW: exact LEFT side profile view, the figure turned 90 degrees and facing the left edge of the frame, showing the depth of beard, belly and hair cloak. | `0a98398d-52d3-458c-8c21-bef32c8ccf48` | `.../basajaun_vista_profilo_destro.jpg` |
| Profilo sinistro (guarda a destra) | VIEW: exact RIGHT side profile view, the figure turned 90 degrees and facing the right edge of the frame, showing the depth of beard, belly and hair cloak. | `9d569b37-aa47-4385-aed4-5cf2c87d26e1` | `.../basajaun_vista_profilo_sinistro.jpg` |

Controllo del risultato: proporzioni coerenti nelle quattro viste, barba folta, pelo al ginocchio, rametti di cedro
leggibili. Differenze dal riferimento: unghie verdastre e trecce sul retro (aggiunte dal modello, accettabili).

## Prompt comune

```text
Orthographic turnaround reference for 3D reconstruction of a stylized fantasy action RPG creature: the Basajaun, the gentle giant lord of the Basque cedar forest. Keep exactly the same design, colours and proportions as the attached reference image. Subject: a giant wild man about 3.5 m tall, twice a human, immensely strong and calm; broad rounded shoulders, thick neck, barrel chest, long heavy arms, short sturdy legs. Head: round kind face, broad flat nose with soft rounded tip, warm skin #C99A7A with rosy cheeks, calm dark brown eyes with round pupils and heavy lids, thick bushy brows, a gentle closed-mouth smile; a full thick chestnut beard #5A3E2B growing from the cheekbones down over the chest in long separate wavy locks, clearly sculpted and readable. Hair and body fur: very long shaggy deep-brown hair #4E3626 with long moss-green streaks #5E6B3A (about one third), falling from head and shoulders like a cloak in big separate rope-like locks with clear direction and volume, ending exactly at the knees; several small cedar twigs with flat scale-like green sprays tangled in the hair, distinct and readable. Body: simple undyed brown hide tunic #7A5A40 under the fur, with visible stitched seams, a twisted three-strand rope belt #B08A5A tied in a knot at the front with hanging ends. Hands: large calloused hands, five separate thick fingers with short dark nails. Legs and feet: bare hairy shins visible below the knee-length fur, big bare broad feet with five separate toes and dark toenails, flat on the ground. Pose: neutral A-pose, arms held 25 degrees away from the body so hands are clear of the fur, legs slightly apart, standing straight, no motion. Lighting: soft even studio light, no cast shadows. Background: plain flat light grey #D9D9D9, full body in frame with margin, orthographic camera, no perspective. STYLE: stylized storybook 3D look with clean thin sepia outlines, painterly soft light, three-tone shading, saturated but harmonious colours, readable silhouette, clean detail, no film grain, no paper texture, no vignette. CONSTRAINTS: single figure, no text, no labels, no logos, no watermark, no props, no ground, no existing franchise designs, original design, no accessories that are not listed.
```

## Base 3D

- Modello: `hunyuan3d_v3_1_image_to_3d` (3.1 Pro), 500.000 facce, PBR, viste in ordine fronte, retro, sinistra, destra
  (fronte, retro, profilo sinistro, profilo destro). 22 crediti (preventivo `get_cost`).
- Job: `2c3c431b-747d-418b-9d16-0609519d5037`
- Risultato: https://d8j0ntlcm91z4.cloudfront.net/user_3Fu1G9MEjO0K7LUsw5kNmZDb0eA/hf_20261221_122701_2c3c431b-747d-418b-9d16-0609519d5037.glb
