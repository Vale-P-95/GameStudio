# Secondo test dei modelli: Wren giusto e porto realistico (bozza del 27/12/2026)

**Stato: da approvare. Nessuna immagine generata.** Il primo test ([file](test-modelli-narrows-2026-12-27.md)) non vale per scegliere: descriveva Wren come una donna, scelta mai fatta da Valerio, e chiedeva un porto dipinto invece che realistico, con la tavola illustrata come allegato.

## Cosa cambia

| | Primo test | Secondo test |
| --- | --- | --- |
| Wren | Donna adulta, capelli al colletto | La persona della tavola approvata (`characters/wren/wren_look_H_approvato.jpg`): capelli corti castano scuro spettinati, viso magro, lentiggini, occhi marroni. Genere ed età li sceglie Valerio |
| Resa | "Painterly realism, simplified shapes" | Realistica: materiali, luce e pelle come in una ripresa dal vero |
| Allegato del porto | La tavola a colori con i contorni | La stessa tavola in grigio e sfocata, senza contorni né colori: dice solo dove stanno le cose |

Allegato: `/mnt/project-files/test-modelli-narrows-2026-12-27/porto_disposizione.jpg`. Per Wren nessun allegato.

## Modelli e costo

| Modello | Costo a immagine | Wren + porto |
| --- | --- | --- |
| `muse_image_2_0` 2k | 0,25 | 0,5 |
| `seedream_5_5` 2k | 1,5 | 3 |
| `gpt_image_2_6` 2k high | 2 | 4 |

**Consigliato: tre modelli, 6 immagini, 7,5 crediti.** Con tutti e cinque: 10 immagini, 13 crediti. Il preventivo si richiede di nuovo con l'allegato nuovo. La parte di Wren (3,75) resta nel tetto di 115 con un rifacimento in meno fra le tavole definitive; quella del porto (3,75) viene dalla riserva di 60 per gli ambienti.

## Prompt 1: Wren

`[PERSONA]` si riempie con la scelta di Valerio, `[ETÀ]` con l'età:

- ragazzo: `young man`, `male`
- ragazza: `young woman`, `female`
- androgino: `young person with an androgynous face and build, not clearly male or female`

```text
Character reference sheet for a realistic third-person fantasy action RPG, one single 16:9 plate on a plain neutral mid-grey background, used by 3D artists to model the playable protagonist, who is seen on screen mostly from behind and from three-quarter view. Subject: one original [PERSONA], [ETÀ], about 1.70 m tall, slim and wiry build of someone who works with their hands, real human proportions, normal-sized head and eyes. Face: lean, slightly long, strong dark eyebrows, slightly crooked nose, brown eyes, light freckles, a little redness on cheeks and nose, visible pores and fine skin variations, calm thoughtful expression. Hair: short, dark brown, messy, uneven locks falling over the forehead and ears, clean nape, fine separate strands. Test outfit: short fitted ochre waxed-canvas jacket ending at the waist, with visible stitching, folded cuffs and horn buttons, undyed linen shirt tucked in, dark wool trousers, worn brown leather knee boots resoled once, one plain leather belt. Nothing else is worn or carried; bare clean hands. Materials look real and used: canvas creased at the elbows, leather scuffed where it bends, wool with a soft nap. Layout, left to right: full-body front view, full-body left side view with the face pointing to the left of the image, full-body back view, all the same height, neutral standing pose, arms slightly away from the body, hands open with five clearly separate fingers; far right column, three close-ups: face front, face three-quarter, one open hand. The same person in every view. Light: soft even studio light, no cast shadows, no dramatic rim. Look: photorealistic, like a photographed actor in a real tailored costume, physically accurate skin, hair, cloth and leather. Not a painting, not an illustration, not a cartoon, not an animated-film character, no outlines. No text, no labels, no logos, no watermark, no existing franchise designs, original design.
```

## Prompt 2: porto

```text
Realistic environment image for a third-person fantasy action RPG, one single 4:3 image that looks like a photograph of a real place. Image 1 is only a blurred grey layout guide: take from it the camera position, the cliff outline and where each building, pier, stair and boat stands. Do not take its softness, its lack of colour or its drawing style. The place: a small fishing harbour under a sea cliff, in a narrow inlet, low tide. From bottom to top: wet beach with tide pools, one open wooden sailing boat about 7 m long resting on the sand, two small rowing boats, a timber pier with a stair down to the sand; on the quay, a pink-plastered boathouse with a roof of large overlapping pink shells on driftwood beams, a low plank-roofed cottage with a stone chimney, and a small white lighthouse with teal bands; on the ledge above, two pink cottages roofed with upturned tarred boat hulls lashed down with rope; higher up, two joined pink houses with dark slate roofs, a small timber lookout on a stone base with fishing nets, stone stairs joining every level, and a rope bridge at the top. Doors and shutters are faded teal. Across the water, more cliffs and a distant village in haze. Do not add or remove buildings. Function: the player arrives on foot, reads the route from beach to pier to upper houses at a glance, and walks it. Real proportions: doors about 2.1 m high, walls thick and slightly uneven, roofs that sag a little under real weight. Materials: layered grey sea rock with cracks, lichen and grass only where soil can stay; lime plaster faded by salt, patched, cracked and stained under the windows; timber silvered by sun, darker where hands and ropes touch it; piles with a wet dark tide band, small barnacles and weed; slate and planks with moss on the shaded side; wet sand with footpath marks near the stairs. Water: clear and shallow over sand, foam only where it meets stone, natural reflections, no glitter. Construction must make sense: posts stand on rock, beams meet posts, stairs reach doors, boats rest on sand or float at the right depth, every rope is tied to something, and the lighthouse hoist has a pulley at the end of the beam, one rope and one iron hook holding one supply basket. Light: real late-afternoon sun, long soft shadows, natural sky colour, light sea haze over the far shore. Look: photorealistic, 28 mm lens, everything in focus, natural contrast and colour, physically accurate materials. Not a painting, not an illustration, not storybook art, no brush strokes, no outlines, no exaggerated curves. No people, no text, no signs, no logos, no watermark, no existing franchise designs, original design.
```

## Controlli prima di mostrarle

Persona scelta da Valerio e uguale in ogni vista; nessun contorno o pennellata; case nel numero e nel posto giusto; paranco, scale, corde e barche che funzionano.
