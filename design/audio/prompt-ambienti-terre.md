# Prompt degli ambienti sonori delle terre

> **Archiviato il 30/12/2026 (D-099).** Descrive la fase iniziale superata e non fa testo. Oggi vale la [guida ai suoni](guida-prompt-suoni.md).

21 dicembre 2026 · **Pronti, non generati.** Ogni lotto parte solo con il sì di Valerio e un tetto di crediti. Regola: `docs/REGOLE.md` §2.7 e `guida-prompt-suoni.md`. Fonti: `direzione-audio.md` (musica rada, silenzio prima del Warden), `sfx-e-firme-sonore.md` §3-4, `docs/world-lore.md`, `design/narrative/regioni-e-creature.md`, concept in `assets/art/concept/`.

## Come si montano

- **Letto** (loop stereo) sempre acceso sul bus `Ambience`, a circa -26 LUFS come la palude.
- **Dettagli** (colpi singoli mono) sparsi a caso ogni 10-40 s intorno a Wren: evitano che il loop si riconosca.
- Il letto è breve (8 s) e si chiude con dissolvenza incrociata, come `amb_marsh_day_01`. Eventi riconoscibili solo nei dettagli, mai nel letto.
- L'ambiente B approvato è di Mirelo, che non accetta immagini e costa 1 credito ogni 4 s. `seed_audio` accetta il concept (circa 2,7 crediti) ma non ha un controllo di durata: per ogni terra si prova prima un letto con immagine e uno con Mirelo, poi si tiene il metodo migliore.

| Terra | Letti | Dettagli | Immagine (job Higgsfield) |
| --- | --- | --- | --- |
| Stillmere | bosco, lago, villaggio (la palude c'è già) | 2 | 4b4b9d98-772b-438a-8615-4b01c198b8f8 |
| Archivio | sala | 1 | 1df476da-9732-4c25-973c-ec1a66a7a13d |
| Cedar Deep | sotto i cedri, sette fuochi, cantiere | 2 | 6dc42535-cc39-404a-90a5-fca0c8d68025, df425770-41ec-42f2-a831-5b077dd5d5b6, c4b5e33c-b3bc-4359-86b9-b11b0ef91a66 |
| Hollow Plains | piana, villaggio vuoto | 2 | 5a6d7417-2cf9-490b-aaed-7f6a7b0f3827 |
| Eight Vales | valli | 2 | 4129f4cc-03fa-4280-a154-06dbac6b8850 |
| Narrows | costa | 2 | manca un concept |
| Floe | ghiaccio | 2 | manca un concept |
| Scrivenhold | notte | 2 | 675809ee-9f5b-4627-9e0f-c3fff80e6cf8 |

Totale: 13 letti e 15 dettagli. Stima con una versione per suono: circa 26 crediti per i letti (Mirelo, 8 s) e circa 15 per i dettagli (Mirelo, 4 s); con le immagini si sale a circa 75. Ordine consigliato: Cedar Deep, resto di Stillmere, Archivio, poi le altre terre quando hanno un livello.

Coda comune dei letti: `Seamless loopable game ambience bed, even level from start to end, no sudden events, natural field recording, wide stereo. No music, no voices, no footsteps.`
Coda comune dei dettagli: `Isolated one-shot game sound effect, close microphone, dry, mono, silence after it. No music, no voice, no background.`

## Stillmere

**`amb_wildwood_day_01`** · Wet lowland alder wood around a marsh, late morning. Soft steady wind in small round leaves, thin branches rubbing, distant slow water under roots, very sparse small birds far away and high, damp muffled air. Calm, a little watchful.
**`amb_lake_open_01`** · Shallow foggy lake at dawn seen from a flat punt. Small slow wavelets lapping on wood and reeds, wide empty air, a low soft breath of wind over flat water, fog swallowing the high frequencies. Quiet dread beneath the calm: something large lives here.
**`amb_boatmen_village_01`** · Stilt village above marsh water. Ropes creaking on posts, planks shifting, water tapping under floors, hanging nets and wooden floats knocking softly, a distant hearth. Lived-in, modest, warm, no intelligible people.
**`sfx_amb_reed_rustle_01`** · One dry gust crossing a reed bed from left to right, 2 seconds, thin stalks clattering lightly, seed heads hissing.
**`sfx_amb_bittern_far_01`** · One distant marsh bird booming twice, deep hollow bottle-like note around 160 Hz, softened by fog.

## Archivio

**`amb_archive_hall_01`** · Huge round stone library under a glass dome, almost silent. Very low room tone, dust and old paper settling, a page edge lifting in a slow draught, oil lamps breathing faintly, thick ink dripping very rarely far below. Sacred, abandoned, intimate.
**`sfx_amb_ink_drip_01`** · One heavy drop of thick ink falling into a dark puddle in a stone hall, low round plop, short natural tail.

## Cedar Deep

**`amb_cedar_floor_01`** · Forest floor under colossal red cedars, vertical and closed, almost no sky. Wind only very high above, slow and far like a distant sea; near silence below, needles ticking down, thick moss absorbing everything, a trunk groaning once in a long while, very low. Awe, held breath.
**`amb_seven_fires_01`** · Clearing at the foot of the greatest cedar with seven small fires around it. Seven soft crackling flames at different distances and pitches, resin popping gently, a deep wooden hum from the giant trunk near 60 Hz, forest silent around. Ritual, solemn, guarded.
**`amb_timber_yard_01`** · Abandoned timber yard at the edge of the great trees. Embers in a fire pit, loose bark flapping, stacked logs settling, a rope and iron hook swinging slowly, open wind where trees are missing. A wound in the forest.
**`sfx_amb_cedar_creak_01`** · One colossal cedar trunk leaning in the wind, 3 seconds, deep fibrous creak falling from 140 to 70 Hz, bark flakes dropping.
**`sfx_amb_saw_far_01`** · Two strokes of a long two-man saw very far away through dense forest, dull, rhythmic, unwelcome.

## Hollow Plains

**`amb_plains_day_01`** · Vast dry golden plateau in late sun. Constant low wind over tall dead grass, waves of dry stems, tiny grit blowing on hard earth, sparse insects, huge open distance. Empty, warm, sad.
**`amb_emptied_village_01`** · Village where everyone vanished. Wind passing through open doorways and thatch, a loose shutter moving without slamming, a well rope turning slowly, straw sliding on clay floors, no animals at all. The silence of missing people.
**`sfx_amb_well_rope_01`** · An old wooden well winch turning half a circle by itself, dry squeak, rope tightening, bucket tapping stone once.
**`sfx_amb_toy_wheel_01`** · A small wooden toy horse on wheels nudged by the wind, rolling a hand's width on dry earth, one tiny axle squeak.

## Eight Vales

**`amb_vales_day_01`** · Deep terraced valleys under snow peaks. Clear river running over stones below, several distant waterfalls blending into one soft white layer, bamboo swaying, thin cold wind from above, paper streamers fluttering lightly. Beautiful and uneasy.
**`sfx_amb_bamboo_knock_01`** · Three hollow bamboo canes knocking in a gust, uneven, warm, short.
**`sfx_amb_wine_vat_01`** · A huge clay vat of strong wine settling in the shade, one slow bubble rising and bursting, deep ceramic resonance.

## Narrows

**`amb_narrows_coast_01`** · Fishing coast on a dangerous strait between two cliffs. Long heavy swell breathing against rock, a strong current pulling pebbles, wind whistling low across the gap, hulls and ropes working far off. Powerful, salty, divided in two sides.
**`sfx_amb_tide_suck_01`** · One wave drawn back through a rock crack, deep gulp, pebbles rattling away.
**`sfx_amb_boat_bell_01`** · One small bronze boat bell moved by the swell, single soft uneven double strike, distant.

## Floe

**`amb_floe_wind_01`** · Frozen northern coast where ice meets black open water. Thin dry polar wind, fine snow hissing over hard crust, very deep slow groans travelling inside the ice, slush moving at the edge. Bare, immense, lonely.
**`sfx_amb_ice_crack_01`** · One long crack running through thick sea ice, sharp start, descending laser-like natural chirp, deep boom at the end.
**`sfx_amb_ice_breath_01`** · Something large exhaling once through a breathing hole in the ice, wet burst, falling spray, silence.

## Scrivenhold, notte

**`amb_scrivenhold_night_01`** · Capital of clerks at night after rain. Wet cobbled avenue between tall stone houses, gutters trickling, lamp flames breathing, posted papers lifting on walls, a slow wind high over rooftops, faint pen scratching from many closed windows. Orderly, cold, watched.
**`sfx_amb_roof_tile_01`** · One roof tile shifting high above under a careful heavy paw, tiny slide, stop, a few grains falling.
**`sfx_amb_stamp_far_01`** · One heavy official stamp hitting paper behind a closed window, dull, final, with a short room.
