# Audio, lotto 2 delle creature: Leshy (sentiero), Kelpie, Bonnacon, Orochi, Basajaun

Stato: generati il 21/12/2026 con `seed_audio` (wav, 48 kHz, immagine del concept allegata). Valerio ha approvato un tetto di 50 crediti; spesi 46,7 per 18 generazioni (17 suoni e un rifacimento). Scelte del 22/12/2026: vedi la tabella qui sotto. Fonti: `design/bestiary/bestiario.md`, `design/mechanics/incontri-cedar-deep.md` §5, `design/mechanics/incontri-terre-successive.md` §3, `design/audio/sfx-e-firme-sonore.md`.

Immagini (job Higgsfield dei concept): leshy e552aeb3-77f1-4dea-bfaf-efb3f7a60423; kelpie 619282ad-ff10-46c3-8715-534365e829c7 (tavola multivista); bonnacon e605c088-cb34-406f-9ba9-d3b40e585997; orochi 9f5c65f3-02b2-4334-96e6-a548e5f970d2; basajaun 54a632fb-767c-4f8d-b246-3456b0c18d2c.

Note di design: il basajaun non attacca mai, quindi ha il grido della tempesta invece dei ruggiti. Il bonnacon non attacca per primo: ha l'allarme di fuga e la scia ardente. Per Orochi non c'è ancora una scheda di scontro: i suoni si basano sul bestiario.

## Scelte di Valerio (22/12/2026)

| Originale | File in `audio/sfx/` |
| --- | --- |
| `sfx_kelpie_breath` | `sfx_kelpie_breath_01.wav` |
| `sfx_kelpie_neigh_a` | `sfx_kelpie_neigh_01.wav` |
| `sfx_bonnacon_breath` | `sfx_bonnacon_breath_01.wav` |
| `sfx_bonnacon_burning_trail` | `sfx_bonnacon_burning_trail_01.wav` |
| `sfx_bonnacon_bellow` | `sfx_bonnacon_bellow_01.wav` |
| `sfx_orochi_breath` | `sfx_orochi_breath_01.wav` |
| `sfx_orochi_roar_a` | `sfx_orochi_roar_01.wav` |
| `sfx_basajaun_storm_cry_a` | `sfx_basajaun_storm_cry_01.wav` |
| `sfx_basajaun_grunt` (rifacimento) | `sfx_basajaun_grunt_01.wav` |
| `sfx_leshy_path_turn` | `sfx_leshy_path_turn_01.wav` |

Non scelti: avviso e nitrito B del kelpie, avviso di fuga del bonnacon, avviso e ruggito B di Orochi, respiro e grido B del basajaun. Kelpie, bonnacon e Orochi restano senza avviso d'attacco: serve prima di metterli in gioco (I-43). Nessuna delle cinque creature ha ancora una scena; i suoni si collegano con un nodo `CreatureVoice` quando arriva.

## Da rifare (rimandati, non generati)

Quattro suoni, circa 11 crediti con `seed_audio` e l'immagine del concept. Si generano quando la creatura entra nel gioco, con il sì di Valerio e un tetto di crediti. I prompt chiedono un suono forte e presente dal primo istante, perché al primo giro tre su quattro erano quasi muti o di durata sbagliata.

**`sfx_kelpie_attack_tell`** (il primo durava 20 s)
Isolated game sound effect, no speech, no music. The grey water horse in the image drops its disguise, one single short sound of 1.5 seconds: a loud wet nostril snort, then a throat gurgle rising fast in pitch like water filling a pipe, cut off sharply at the peak. Clear danger signal, strong from the first instant. Close microphone, loud, dry, mono. No hooves, no splash, no neigh, no human voice, no background.

**`sfx_bonnacon_flee_tell`** (preparazione 0,9 s; il primo era basso)
Isolated game sound effect, no speech, no music. The massive maned bull in the image takes fright, 1.5 seconds: two loud quick snorts, one heavy hoof scrape on dry earth, a tight bovine grunt rising for 0.9 seconds and stopping. Worried, not aggressive, full bodied and present. Close microphone, loud, dry, mono. No gallop, no cartoon moo, no human voice, no background.

**`sfx_orochi_attack_tell`** (non scelto)
Isolated game sound effect, no speech, no music. One head of the colossal serpent in the image pulls back to strike, 1.5 seconds: a deep chest growl tightening upward, heavy scales grinding on stone under it, a hard hiss swelling over the top, sudden stop with a jaw crack. Enormous weight, clear danger signal. Close microphone, loud, dry, mono. No bite, no rattle, no human voice, no background.

**`sfx_basajaun_breath`** (il primo era quasi muto)
Isolated game sound effect, wordless, no music. The giant hairy lord of the woods in the image breathes beside the listener, 4 seconds: one loud broad inhale through a wide nose, then a long warm exhale with a low kind chest hum near 80 Hz. Full, resonant, protective, strong from the first instant. Close microphone, loud, dry, mono. No growl, no gorilla, no words, no background.

## Leshy

**`sfx_leshy_path_turn`** (rifacimento)
Sound effect only, wordless foley, no speech, no music. The forest around the tall spirit in the image rearranges itself, 3 seconds: thick roots dragging under wet soil, moss tearing, one long wave of dry leaves rushing past, a deep trunk groan bending down in pitch, a last twig snap, then stillness. Loud, close, dry, mono. No narrator, no voice, no chimes, no birds, no background.

## Kelpie (cavallo d'acqua)

**`sfx_kelpie_breath`**
Isolated game sound effect, no speech, no music. The grey water horse in the image breathes once, calm on the bank, 3 seconds: soft warm horse exhale fluttering through wet nostrils, water dripping from a mane of weeds, a faint gurgle deep in the chest that no real horse has. Gentle, inviting, slightly wrong. Close microphone, dry, mono. No hooves, no human voice, no background.

**`sfx_kelpie_attack_tell`**
Isolated game sound effect, no speech, no music. The grey water horse in the image drops its disguise before striking, 1.5 seconds: sharp nostril snort, teeth clack, wet weeds whipping, a throat gurgle rising fast like water filling a pipe, cut off at the peak. Clear danger signal. Close microphone, dry, mono. No hooves, no splash, no human voice, no background.

**`sfx_kelpie_neigh_a`**
Isolated game sound effect, no speech, no music. The grey water horse in the image neighs once, 3 seconds: a real stallion scream that starts bright, then sinks as if pulled under water, bubbling and darkening, ending in a drowned low growl. Beautiful, then terrifying. Close microphone, dry, mono. No cartoon horse, no hooves, no human voice, no background.

**`sfx_kelpie_neigh_b`**
Isolated game sound effect, no speech, no music. The grey water horse in the image screams in anger, 3 seconds: hard hoarse attack, torn stallion squeal with river water boiling in the throat, a second lower voice under it an octave below, ending in a violent wet snort. Fierce and cold. Close microphone, dry, mono. No cartoon horse, no hooves, no human voice, no background.

## Bonnacon (toro dalla criniera di cavallo, scia ardente)

**`sfx_bonnacon_breath`**
Isolated game sound effect, no speech, no music. The massive maned bull in the image breathes while grazing, 4 seconds: slow heavy bovine inhale, grass tearing once between flat teeth, long contented exhale with a loose lip flutter, a faint ember crackle behind it. Peaceful, huge, warm. Close microphone, dry, mono. No moo, no bells, no human voice, no background.

**`sfx_bonnacon_flee_tell`** (preparazione 0,9 s)
Isolated game sound effect, no speech, no music. The massive maned bull in the image panics before running, 1.5 seconds: startled double snort, a hoof scraping dry earth once, a short rising bovine grunt that tightens for 0.9 seconds and stops. Worried, not aggressive. Close microphone, dry, mono. No gallop, no cartoon moo, no human voice, no background.

**`sfx_bonnacon_burning_trail`** (preparazione 1 s)
Isolated game sound effect, no speech, no music. The massive maned bull in the image throws its burning trail behind it, 3 seconds: a tight gut rumble swelling for one second, a wet pressurised blast, then heavy clumps slapping the ground and igniting with thick sizzling flame. Dangerous, a little comic but never a joke. Close microphone, dry, mono. No explosion, no human voice, no background.

**`sfx_bonnacon_bellow`**
Isolated game sound effect, no speech, no music. The massive maned bull in the image bellows in alarm, 3 seconds: deep ox bellow around 100 Hz cracking upward into a hoarse horse-like whinny, breath shaking with fear, long tired tail. Big animal that would rather run. Close microphone, dry, mono. No lion, no cartoon moo, no human voice, no background.

## Yamata no Orochi (otto teste, colossale)

**`sfx_orochi_breath`**
Isolated game sound effect, no speech, no music. The colossal eight-headed serpent in the image breathes at rest, 5 seconds: eight slow breaths overlapping out of time, each a different pitch, long reptile hisses over a mountain-deep rumble near 40 Hz, giant scales sliding on stone, moss and small pebbles falling. Immense, sleepy, many. Close microphone, dry, mono. No rattle, no human voice, no background.

**`sfx_orochi_attack_tell`**
Isolated game sound effect, no speech, no music. One head of the colossal serpent in the image rears back to strike, 1.5 seconds: huge scales tightening like wet rope on stone, a hiss rising fast in pitch and pressure for one second, jaw joints cracking open, sudden stop. Clear danger signal. Close microphone, dry, mono. No bite, no rattle, no human voice, no background.

**`sfx_orochi_roar_a`**
Isolated game sound effect, no speech, no music. The colossal eight-headed serpent in the image roars, 5 seconds: one low head begins near 55 Hz, then the others join one after another, each higher and hoarser, until eight throats clash in a grinding wall of sound, collapsing into a long venomous hiss. Colossal, ancient, hungry. Close microphone, dry, mono. No lion, no movie dinosaur, no human voice, no background.

**`sfx_orochi_roar_b`**
Isolated game sound effect, no speech, no music. The colossal eight-headed serpent in the image strikes the valley with one shared roar, 4 seconds: hard attack of all eight throats together, bronze temple bell weight in the lows, tearing reptile shriek above, cedar trunks cracking on its back, abrupt choking end. Furious. Close microphone, dry, mono. No lion, no music bell, no human voice, no background.

## Basajaun (signore del bosco, benevolo)

**`sfx_basajaun_breath`**
Isolated game sound effect, no speech, no music. The giant hairy lord of the woods in the image breathes calmly, 4 seconds: broad slow inhale through a wide nose, long thick hair and dry leaves brushing together, a low kind hum inside the chest on the exhale, around 80 Hz. Huge, old, protective. Close microphone, dry, mono. No growl, no gorilla, no words, no background.

**`sfx_basajaun_storm_cry_a`**
Isolated game sound effect, wordless, no music. The giant hairy lord of the woods in the image cups a hand to his mouth and calls to warn the shepherds, 5 seconds: one enormous open-throat mountain call, steady at 180 Hz then sliding up a fifth and holding, grainy chest power, no anger. It must carry across a valley. Close microphone, dry, mono. No words, no yodel, no gorilla, no echo, no background.

**`sfx_basajaun_storm_cry_b`**
Isolated game sound effect, wordless, no music. The giant hairy lord of the woods in the image calls before a storm, 5 seconds: a long whistle-edged cry blown through huge hands like a wooden horn, two notes falling then one rising, breath and bark texture around it, slow fade. Lonely, kind, urgent. Close microphone, dry, mono. No words, no flute, no gorilla, no echo, no background.

**`sfx_basajaun_grunt`**
Isolated game sound effect, wordless, no music. The giant hairy lord of the woods in the image notices the traveller and approves, 2 seconds: a short warm two-part grunt, low then slightly higher, with a slow nose exhale and leaves settling on his shoulders. Curious, gentle, unmistakably friendly. Close microphone, dry, mono. No words, no growl, no gorilla, no background.

**Rifacimento di `sfx_basajaun_grunt`** (il primo era quasi muto, -52 LUFS; il job valido è questo)
Isolated game sound effect, wordless, no music. The giant hairy lord of the woods in the image greets the traveller, 2 seconds: one loud, full, warm chest grunt in two parts, first low near 90 Hz, then slightly higher, strong and present from the first instant, ending in a short nose exhale. Friendly giant, deep resonant body. Close microphone, loud, dry, mono. No words, no growl, no gorilla, no background.

## Job Higgsfield

- `sfx_leshy_path_turn`: 58db5f5c-9d03-4af0-a9b9-fdd03d7956e4
- `sfx_kelpie_breath`: 23302db5-8466-447c-a9b0-c6e0f4d13281
- `sfx_kelpie_attack_tell`: a3e5a547-fb4f-45f6-bbe9-220678bd024e (durato 20,6 s; usato il tratto 14,9-16,5 s)
- `sfx_kelpie_neigh_a`: 175477e2-70a4-443f-8c7a-93146d322315
- `sfx_kelpie_neigh_b`: 2f71d5c3-77b9-49ab-a527-12b14e7ca457
- `sfx_bonnacon_breath`: 78e931d9-c6b4-453d-b3b4-77adc79800b0
- `sfx_bonnacon_flee_tell`: ce52946f-708f-40d0-b03d-579efc83201a
- `sfx_bonnacon_burning_trail`: 4dff30ce-856a-4039-8833-30f859cddd41
- `sfx_bonnacon_bellow`: c304b677-f4de-40a1-83c7-5c012c211d7d
- `sfx_orochi_breath`: ca4e6ef9-71c9-40b1-8629-29237f971949
- `sfx_orochi_attack_tell`: 06627014-bd8f-4d9a-bc6c-463a151a49a2
- `sfx_orochi_roar_a`: 73d983d3-b95c-4fd2-be70-5f041d1427d3
- `sfx_orochi_roar_b`: 4c99d715-7689-4e1e-a081-6ef53712dc2f
- `sfx_basajaun_breath`: 6302930e-b2fc-4e64-9b2f-f469115db6b5
- `sfx_basajaun_storm_cry_a`: 584e077a-bb35-4a9e-b509-b946e1d38c07
- `sfx_basajaun_storm_cry_b`: ec0dca15-8666-4545-a929-0ee7a08482ad
- `sfx_basajaun_grunt`: 1fda471d-7f3f-412d-a1a2-01788f426ed1 (scartato: a303787e-1f80-48ea-b67b-95967aad7c5d)
