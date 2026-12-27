# Secondo test dei modelli: Wren giusto e porto realistico (27/12/2026)

**Stato: generate il 27/12/2026, scelta fatta: Wren A, nessun porto.** I tre porti sembrano la vecchia tavola con un filtro: si riparte da [qui](porto-narrows-ripensato-2026-12-27.md). Via libera alle 17:48 UTC ("Procedi"). 6 immagini, 7,5 crediti, saldo da 175,17 a 167,67. Il primo test ([file](test-modelli-narrows-2026-12-27.md)) non vale per scegliere: descriveva Wren come una donna, scelta mai fatta da Valerio, e chiedeva un porto dipinto invece che realistico, con la tavola illustrata come allegato.

## Generazioni

Confronto alla cieca: https://claude.ai/artifact/Ca5UiACH499FoPjicXe4CV. Lettere: A e D `gpt_image_2_6`, B e F `muse_image_2_0`, C ed E `seedream_5_5`. Originali in `/mnt/project-files/test-modelli-narrows-2-2026-12-27/`.

| Modello | Job Wren (16:9) | Job porto (4:3) |
| --- | --- | --- |
| `muse_image_2_0` | `07a64839-b541-4471-8f33-aa77eaceff6e` | `1179812b-7193-49e3-966c-40e1f7084d5c` |
| `seedream_5_5` | `651d5a6c-b6e8-41c1-9026-0b2f77cbd22d` | `47aaf429-1645-49b7-8efc-ecc83a4274e9` |
| `gpt_image_2_6` | `3749fc0e-773a-4f9b-be4f-9220883625d0` | `4106d052-c2aa-4228-a5ff-ca3b8a3446b8` |

**Tecnica utile:** la tavola illustrata in grigio e sfocata come allegato tiene la disposizione senza trascinare i contorni disegnati. Nel primo test, con la tavola a colori, tre modelli su cinque li avevano tenuti.

## Cosa cambia

| | Primo test | Secondo test |
| --- | --- | --- |
| Wren | Donna adulta, capelli al colletto | La persona della tavola approvata (`characters/wren/wren_look_H_approvato.jpg`): capelli corti castano scuro spettinati, viso magro, lentiggini, occhi marroni. Uomo di 20 anni, scelto da Valerio |
| Resa | "Painterly realism, simplified shapes" | Fantasy realistico: materiali, luce e pelle credibili, con i sette giochi scelti come riferimento di qualità |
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

Scelta di Valerio (27/12/2026): uomo, giovane adulto, 20 anni. Il vestito serve al test, quello vero si decide insieme nella tappa 4.

```text
Character reference sheet for a realistic third-person fantasy action RPG, one single 16:9 plate on a plain neutral mid-grey background, used by 3D artists to model the playable protagonist, who is seen on screen mostly from behind and from three-quarter view. Subject: one original young adult man, 20 years old, clearly male, a bookbinder's apprentice who has learned to use a sword, about 1.70 m tall, slim and wiry, forearms and hands strong from work, real human proportions, normal-sized head and eyes. Face: lean, slightly long, defined jaw, strong dark eyebrows, slightly crooked nose, brown eyes, light freckles, a trace of light stubble, a little redness on cheeks and nose, visible pores and fine skin variations, calm thoughtful expression. Hair: short, dark brown, messy, uneven locks falling over the forehead and ears, clean nape, fine separate strands. Test outfit, grounded fantasy with a clear craft logic: short fitted ochre waxed-canvas jacket ending at the waist, fastened off-centre with horn toggles, a raised seam down the middle of the back sewn with thick waxed thread like the spine of a hand-bound book, folded cuffs, undyed linen shirt tucked in, dark wool trousers, worn brown leather knee boots resoled once, one plain leather belt. Nothing else is worn or carried; bare clean hands. Materials look real and used: canvas creased at the elbows and faded on the shoulders, leather scuffed where it bends, wool with a soft nap. Quality references, only for level of realism and craft, never for characters, costumes or symbols: credible skin and eyes as in Clair Obscur: Expedition 33; an angular face you remember, as in Dishonored 2; clothes built seam by seam as in Hogwarts Legacy and A Plague Tale: Requiem; heavy worn leather and wool as in The Witcher 3; reinvented historical tailoring as in GreedFall: The Dying World; a simple silhouette readable from afar as in Ghost of Yotei. Layout, left to right: full-body front view, full-body left side view with the face pointing to the left of the image, full-body back view, all the same height, neutral standing pose, arms slightly away from the body, hands open with five clearly separate fingers; far right column, three close-ups: face front, face three-quarter, one open hand. The same man in every view. Light: soft even studio light, no cast shadows, no dramatic rim. Look: realistic fantasy, like the final in-engine model of a current high-end game, physically accurate skin, hair, cloth and leather, warm earthy palette. Not a painting, not an illustration, not a cartoon, not an animated-film character, no outlines. No text, no labels, no logos, no watermark, no existing franchise designs, original design.
```

## Prompt 2: porto

```text
Realistic environment image for a third-person fantasy action RPG, one single 4:3 image that looks like an in-engine view from a current high-end game: a place that could exist, with one step of fantasy in how its people build. Image 1 is only a blurred grey layout guide: take from it the camera position, the cliff outline and where each building, pier, stair and boat stands. Do not take its softness, its lack of colour or its drawing style. The place: a small fishing harbour under a sea cliff, in a narrow inlet, low tide. From bottom to top: wet beach with tide pools, one open wooden sailing boat about 7 m long resting on the sand, two small rowing boats, a timber pier with a stair down to the sand; on the quay, a pink-plastered boathouse with a roof of large overlapping pink shells on driftwood beams, a low plank-roofed cottage with a stone chimney, and a small white lighthouse with teal bands; on the ledge above, two pink cottages roofed with upturned tarred boat hulls lashed down with rope; higher up, two joined pink houses with dark slate roofs, a small timber lookout on a stone base with fishing nets, stone stairs joining every level, and a rope bridge at the top. Doors and shutters are faded teal. Across the water, more cliffs and a distant village in haze. Do not add or remove buildings. Function: the player arrives on foot, reads the route from beach to pier to upper houses at a glance, and walks it. Real proportions: doors about 2.1 m high, walls thick and slightly uneven, roofs that sag a little under real weight. Materials: layered grey sea rock with cracks, lichen and grass only where soil can stay; lime plaster faded by salt, patched, cracked and stained under the windows; timber silvered by sun, darker where hands and ropes touch it; piles with a wet dark tide band, small barnacles and weed; slate and planks with moss on the shaded side; wet sand with footpath marks near the stairs. Water: clear and shallow over sand, foam only where it meets stone, natural reflections, no glitter. Construction must make sense: posts stand on rock, beams meet posts, stairs reach doors, boats rest on sand or float at the right depth, every rope is tied to something, and the lighthouse hoist has a pulley at the end of the beam, one rope and one iron hook holding one supply basket. Wind: grass, nets and hanging ropes lean the same way. Quality references, only for level of realism, light and craft, never for places, buildings or symbols: timber, rope and stone worn by sea and use as in The Witcher 3; dense detail only where people work as in A Plague Tale: Requiem; buildings with a believable structure and natural light as in Hogwarts Legacy; a salt-beaten port with classical light as in GreedFall: The Dying World; one strong light and clear shadows as in Dishonored 2; few well-chosen elements and visible wind as in Ghost of Yotei; one colour mood for the whole place as in Clair Obscur: Expedition 33. Light: late-afternoon sun from the left, long clear shadows, cool sky fill, light sea haze over the far shore, warm earthy palette. Look: realistic fantasy, 28 mm lens, everything in focus, natural contrast and colour, physically accurate materials. Not a painting, not an illustration, not storybook art, no brush strokes, no outlines, no exaggerated curves. No people, no text, no signs, no logos, no watermark, no existing franchise designs, original design.
```

## Cosa si prende da ogni gioco

| Gioco | Wren | Porto |
| --- | --- | --- |
| The Witcher 3 | Cuoio e lana pesanti, usati | Legno, corda e pietra consumati da mare e uso |
| A Plague Tale: Requiem | Cuciture e stoffe | Molti dettagli solo dove si lavora |
| Hogwarts Legacy | Vestito costruito pezzo per pezzo | Edifici che stanno in piedi, luce naturale |
| GreedFall: The Dying World | Taglio storico reinventato | Porto battuto dal sale, luce da pittura classica |
| Dishonored 2 | Volto spigoloso che si ricorda | Una luce forte e ombre nette |
| Ghost of Yōtei | Sagoma semplice, leggibile da lontano | Pochi elementi scelti bene, vento visibile |
| Clair Obscur: Expedition 33 | Pelle e occhi credibili | Un solo clima di colore |

I nomi valgono solo come livello di qualità: il testo vieta di copiare personaggi, costumi, luoghi e simboli. Se un modello rifiuta i nomi, si toglie la sola frase dei giochi per tutti e tre, così il confronto resta alla pari.

## Controlli prima di mostrarle

Persona scelta da Valerio e uguale in ogni vista; nessun contorno o pennellata; case nel numero e nel posto giusto; paranco, scale, corde e barche che funzionano.
