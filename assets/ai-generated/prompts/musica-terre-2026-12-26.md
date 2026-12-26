# Colonne sonore delle terre e del combattimento (26/12/2026)

Metodo approvato da Valerio il 26/12/2026: prompt più filmato delle tavole. ElevenLabs, `eleven_video_to_music_v1`, piano Starter. Visione comune: [`design/audio/identita-musicale.md`](../../../design/audio/identita-musicale.md). **Ascolto di Valerio, 26/12:** Eight Vales versione A scelta (nel gioco); Scrivenhold monotona, da rifare; Narrows ha un rumore di fondo, da rifare; combattimento va bene per ora, si riprende più avanti; Hollow Plains e Floe ancora senza giudizio. **Scelte finali, stesso giorno:** Hollow Plains, Floe e Narrows ripulita (35 s) tenute e messe nel gioco. I brani nel gioco vanno dichiarati come AI su Steam.

File tagliati e a -20 LUFS, originali e pagina di ascolto: `/mnt/project-files/audio/colonne-sonore/`. Filmati: `tools/audio/music_film.py`.

| Brano | Generazione | Filmato | Crediti | Misure dell'originale |
| --- | --- | --- | --- | --- |
| Hollow Plains, 1° giro, scartato | 6vbS3l6mjJ5nCbAZbYC3 | 120 s | 900 | Mi minore; muto da 53 a 100 s |
| Hollow Plains, 2° giro | Ancw9aQCkuGcIr2BDYO3 | 100 s | 750 | Mi minore, 72 battiti; pieno fino a 62 s, poi muto. Tenuti i primi 64 s |
| Eight Vales, versione A | q7tAHZPJBTS6ns3aR2Ca | 75 s | 563 | Si minore, 88 battiti; suona fino a 70 s |
| Eight Vales, versione B | dAxKY6h74ZPnJJOM0JX0 | 75 s | 563 | Si minore, la più netta; cresce piano, fino a 72 s |
| Eight Vales, terza | F3xDLFbSOx3szJgBalMb | 75 s | 563 | Si minore; cambia tonalità a metà, più scura |
| Eight Vales, quarta, scartata | 3dAe3bNHjcdFOaBQGytb | 75 s | 563 | muta dopo 45 s |
| Narrows | miZaECHrij83j7ptcIBm | 60 s | 450 | Re minore, 92 battiti; bassi molto forti (oltre il 70% sotto i 150 Hz). **Da 27 a 45 s non è musica: è fruscio puro**, con due buchi muti (E-191). Versione provvisoria di 35 s con le due parti buone, unite sul battito |
| Floe | 05rSLqhG9IPEN7OLEZnx | 60 s | 450 | Mi minore; nessun battito netto; senza bassi profondi dopo 30 s |
| Scrivenhold | 4SetUUk1pzJrLxHZvtFp | 60 s | 450 | Si minore, 76 battiti esatti; senza bassi profondi |
| Combattimento | de2ZYM1Y3X49OSxyxssb | 60 s | 450 | La minore, circa 120 battiti, energia costante |

Le quattro versioni di Eight Vales sono partite per errore: senza `generations_count: 1` il modello ne genera quattro (E-190). Le misure non dicono se il brano piace né se gli strumenti sembrano veri.

## Prompt

### Hollow Plains, 1° giro (scartato)

```text
Instrumental acoustic folk chamber music, E minor, 72 BPM, slow swaying 6/8, for solo fiddle, cello, double bass, low plucked lute and one soft frame drum. A lonely solo fiddle carries the melody from the first bar: a simple five-note tune that climbs two steps and steps back down to where it began (E, F sharp, G, F sharp, E), singing, slightly rough, with audible bow grain. This tune returns in every section and stays easy to hum.

Mood: wide, golden, dry and empty, warm but sad, the kindness of people who are gone. Quiet and patient, with short pauses between phrases, so it can sit under footsteps and wind in a storybook fantasy exploration game.

Development: solo fiddle alone over a held low bass note; then the lute enters with slow open broken chords; then the frame drum and cello join in a gentle walking sway, the warmest passage, turning briefly to G major; then the drum drops away and cello and fiddle play the tune together in low harmony; finally the fiddle alone again, softer, ending on the same low E, sounding until the very end of the film.

Sound: a small live ensemble in one warm wooden hall, close and natural, dark and woody, short dry reverb, soft dynamics. Purely acoustic and instrumental, chamber-sized.
```

### Hollow Plains, 2° giro

```text
Continuous instrumental folk chamber music for a small acoustic ensemble: cello, double bass, low plucked lute, folk fiddle and a soft hand-played frame drum. E minor, 72 BPM, gently swaying 6/8. The ensemble plays together from the first second to the last, with warm sustained cello and double bass always sounding under the melody and the lute keeping a flowing broken-chord pattern.

Melody: a simple, hummable five-note tune on the fiddle that climbs two steps and steps back down to where it began (E, F sharp, G, F sharp, E), singing and slightly rough with audible bow grain. It returns throughout, passed between fiddle and cello, with small variations.

Mood: wide golden plains at the end of the day, warm, nostalgic, tender and a little sad, calm and steady enough to sit under footsteps and wind in a storybook fantasy exploration game.

Arc: begins softly with lute, bass and fiddle, grows as cello and frame drum join, blossoms into a warm G major middle with the full ensemble, then returns to the opening tune in E minor, soft and complete.

Sound: live recording in one warm wooden hall, close, natural, dark and woody, smooth even dynamics, low and middle register, mellow highs.
```

### Eight Vales

```text
Instrumental chamber-folk theme for an exploration video game, one continuous piece played by a small acoustic ensemble from the first second to the last.

Key and pulse: B minor, 4/4, 88 BPM, steady and gently walking.

Ensemble: plucked psaltery (bright metal strings, small wooden body) as the lead; low wooden flute as second voice; cello and double bass as the warm foundation, playing long bowed notes and soft pizzicato under everything.

Signature melody: five notes rising two steps and returning, B - C sharp - D - C sharp - B. The psaltery plays it inside rolling patterns of eight even plucked notes, one pattern per bar, turning like a wheel. This eight-note wheel is the identity of the piece and keeps turning throughout.

Development: the psaltery wheel and pizzicato bass begin together at once. The cello joins with a warm sustained line. The wooden flute takes the five-note melody and carries it higher over the wheel. The harmony moves B minor, G major, D major, F sharp minor, lovely and sunlit. In the second half the cello slides one low note beneath the same pretty pattern so the chords turn darker while the psaltery keeps smiling. All four instruments play together in the fullest passage, then flow on in the same steady pulse to a final B minor chord at the end of the film.

Mood: beautiful, green and welcoming on the surface, with a quiet secret underneath. Graceful, slightly ceremonial, never sentimental.

Sound: intimate close recording in a warm wooden hall, natural short reverb, audible plucks, breath and bow, soft dynamics, clear space in the middle range for footsteps and voices. Purely acoustic and instrumental, hand-played, old European folk colour.
```

### Narrows

```text
Instrumental chamber-folk theme for an exploration video game, one continuous piece played by a small acoustic ensemble from the first second to the last.

Key and pulse: D minor with a Dorian colour, 6/8, 92 BPM, a rocking boat-like lilt, steady throughout.

Ensemble: small button squeezebox (reedy, breathing bellows) and hurdy-gurdy (buzzing string, turning wheel) as two equal leads; cello and double bass as the warm foundation, bowed long notes and soft pizzicato on the first beat of every bar.

Signature melody: five notes rising two steps and returning, D - E - F - E - D. The squeezebox plays the phrase on the left side, the hurdy-gurdy answers it on the right side with a small variation. This question and answer between two opposite sides is the identity of the piece and is heard from the opening bar.

Development: the squeezebox and pizzicato bass begin together at once. The hurdy-gurdy answers over the same rocking pulse. Their phrases grow shorter and closer, each finishing the other's sentence, while the cello sings a warm line between them. In the last third the two leads finally play the whole melody together, in thirds, with the full ensemble underneath, the warmest and fullest moment of the piece. They hold the last D minor chord together at the end of the film.

Mood: two riverbanks with an old quarrel, stubborn and wry at first, then tender. Working-harbour warmth, salt wind, wooden boats. Dignified, never comic, never a drinking dance.

Sound: intimate close recording in a warm wooden hall, natural short reverb, wide left and right placement of the two leads, audible bellows and wheel, soft dynamics, clear space in the middle range for footsteps and voices. Purely acoustic and instrumental, hand-played, old European folk colour.
```

### Floe

```text
Instrumental chamber-folk theme for an exploration video game, one continuous piece played by a small acoustic ensemble from the first second to the last.

Key and pulse: E minor, very slow 4/4, 50 BPM, broad breathing phrases, each bow stroke overlapping the next so the sound flows unbroken.

Ensemble: solo viola as the lead, dark and human; bowed metal (bowed vibraphone bars and bowed small cymbal) as a high glassy second voice; cello and double bass as the deep foundation on long low bowed notes; a few soft harp notes marking the slow pulse.

Signature melody: five notes rising two steps and returning, E - F sharp - G - F sharp - E, one note per beat, stretched and tender. The viola sings it in its warm middle register.

Identity of the piece: two voices of one being, one very high and one very low. The glassy bowed metal shimmers far above, the double bass hums far below, and the viola moves between them, drawn first to one and then to the other.

Development: deep bass and high bowed metal begin together at once with the viola entering in the first seconds. The viola sings the five-note melody, then the cello repeats it an octave lower while the viola holds a long note over it. The harmony moves slowly E minor, C major, A minor, B minor. In the last third the high and low voices lean toward each other and the full ensemble swells into one broad warm chord, then settles together on E minor at the end of the film.

Mood: vast pale ice, cold light, great loneliness with a living heart inside it. Tender awe and longing, never horror.

Sound: intimate close recording in a warm wooden hall, longer natural reverb than usual, audible rosin and bow hair, soft dynamics, clear space in the middle range for footsteps and voices. Purely acoustic and instrumental, hand-played, old European folk colour.
```

### Scrivenhold

```text
Instrumental chamber-folk theme for an exploration video game, one continuous piece played by a small acoustic ensemble from the first second to the last.

Key and pulse: B minor, exact 4/4, 76 BPM, strict and even like a tower clock, the same tempo from start to end.

Ensemble: harpsichord as the lead, dry and precise; pizzicato violins and viola as ticking inner parts; cello and double bass as the warm foundation, short plucked notes on the beat and long bowed notes under the melody; a light wooden tick on every beat like a clock escapement.

Signature melody: five notes rising two steps and returning, B - C sharp - D - C sharp - B. The harpsichord writes it out in neat sixteenth-note figures, like a quill copying the same line again and again.

Identity of the piece: clockwork and pens. Interlocking small patterns fit together like gears, perfectly regular, elegant and slightly suffocating.

Development: wooden tick, harpsichord and pizzicato bass begin together at once. The pizzicato strings add a second gear, then a third, each pattern locking into the others in strict canon. The harmony circles B minor, E minor, F sharp major, B minor. In the middle a bowed cello lays a warm, human, aching version of the five-note melody across the machine, while the clockwork keeps its pace beneath. In the last third all the gears turn together at their densest, and the piece closes exactly on the beat with a firm B minor chord at the end of the film.

Mood: a city of archives where order has become an illness. Beautiful, polished, courteous and cold, with one warm voice trapped inside. Restrained, never comic, never a dance.

Sound: intimate close recording in a warm wooden hall, short natural reverb, audible plucks and wooden mechanism, controlled dynamics, clear space in the middle range for footsteps and voices. Purely acoustic and instrumental, hand-played, old European folk and early-music colour.
```

### Combattimento

```text
Instrumental chamber-folk battle music for an action exploration video game, one continuous loop-friendly piece played by a small acoustic ensemble at a steady high energy from the first second to the last.

Key and pulse: A minor, driving 4/4, 120 BPM, locked and relentless, the same tempo from start to end.

Ensemble: two cellos playing a fast biting ostinato in eighth notes with short bow strokes; double bass doubling the accents; hurdy-gurdy with its rasping, buzzing string as the wild lead voice; hand-played frame drums with animal skins and struck hollow wooden logs.

Signature melody: five notes rising two steps and returning, A - B - C - B - A. The cello ostinato is built on these five notes, compressed and urgent, and the hurdy-gurdy cries the same five notes long and high above it.

Development: cello ostinato, bass and skin drums strike together on the very first beat, already at full tension. The wooden logs add an off-beat answer every second bar. The hurdy-gurdy enters with the long melody. The harmony moves A minor, F major, D minor, E minor. In the middle the cellos split into two interlocking rhythms and the drums press forward. In the last third the hurdy-gurdy and cellos play the melody together in octaves over the full percussion. The final bar lands on the same A minor pulse as the opening so the music can circle back to the start.

Mood: danger, claws and breath, quick feet on earth and roots. Tense, physical, wary respect for a creature defending its place. Grim and alert, never triumphant, never heroic fanfare.

Sound: intimate close recording in a warm wooden hall, short natural reverb, audible rosin, skin and wood, punchy but controlled low end, clear space in the upper middle range for weapon and creature sounds. Purely acoustic and instrumental, hand-played, old European folk colour, small group rather than orchestra.
```

## Secondo giro, pronto e non ancora generato

Floe, Stillmere versione B e Scrivenhold; Narrows più lunga solo se richiesta. Il mese ElevenLabs è quasi finito (16:40 minuti su 17). Preventivo Higgsfield: `elevenlabs_video_to_music`, `music_v2_5`, 9 + 9,15 + 9,15 crediti, stessi filmati da 60 s. **Valerio ha scelto di aspettare il 22 gennaio 2027**, quando riparte il mese ElevenLabs: si generano allora con `eleven_video_to_music_v1`, una volta sola ciascuno. Filmati in `/mnt/project-files/audio/colonne-sonore/filmati/`.

### Floe, nuova

Valerio, 26/12: «i temi musicali di Cedar Deep e The Floe sono quasi identici». I due avevano la stessa firma di cinque note, un arco grave come solista e un passo quasi uguale (60 e 50). Qui cambiano solista, registro, misura, melodia e colore; Cedar Deep resta com'è.

```text
Instrumental chamber-folk theme for an exploration video game, one continuous piece played by a small acoustic ensemble from the first second to the last.

Key and pulse: E Dorian with a bright raised C sharp, slow swaying 5/4, 56 BPM, like floating ice that lifts and settles.

Ensemble: glass harmonica as the lead, pure, high and luminous, like light through ice; solo bass clarinet as the second lead, very low, round and breathy; bowed vibraphone bars glinting around the glass; cello playing only high whistling natural harmonics and double bass playing soft single plucked notes. The two leads carry every melody, and the strings stay in the background.

Identity of the piece: two voices of one being, one very high and one very low, with a wide open space between them. The glass speaks above, the bass clarinet answers far below, and they never meet until the end.

Melody: wide and airy, made of large leaps. The glass harmonica leaps from E up to B and on to the high F sharp, hangs there, then drifts down slowly through C sharp to G. The bass clarinet answers with its own different melody, a long line sinking from B through G and D to its lowest E. Each return of the melodies goes to a new height and a new chord.

Development: glass, bowed vibraphone and plucked bass begin together at once, bright and weightless. The bass clarinet enters and the harmony moves to A major, luminous and strange. In the middle the colour turns to C major and G major, the glass lines overlap like echoes across the ice while the bass clarinet sings its longest and most human phrase. In the last third the low voice climbs and the high voice descends until they meet for the first time on the same note in the middle register, held together warmly, then part again and settle on a bare open E and B at the end of the film.

Mood: vast pale ice, cold morning light, great loneliness with a living heart inside it. Wonder and longing, transparent and weightless.

Sound: close recording in a warm wooden hall, longer natural reverb than usual, crystalline highs, clean quiet background, soft dynamics, clear space in the middle range for footsteps and voices. Purely acoustic and instrumental, hand-played, old European folk colour.
```

### Stillmere, versione B

```text
Instrumental chamber-folk theme for an exploration video game, one continuous piece played by a small acoustic ensemble from the first second to the last.

Key and pulse: D minor with a Dorian colour, slow 3/4, 66 BPM, floating and unhurried like a flat-bottomed boat drifting.

Ensemble: plucked medieval harp with warm gut strings as the lead; low breathy reed flute as the second voice; solo cello and double bass as the warm foundation, always sounding softly underneath on long bowed notes.

Signature melody: five notes rising two steps and returning, D - E - F - E - D. The harp plays it once at the opening and once at the very end, each note left ringing over the next. Between them the harp unrolls a wider melody of its own, and high notes fall one by one behind it, like drops from an oar. These falling notes are the identity of the piece.

Development, in four clearly different scenes that flow into one another: first, harp and low double bass together, close and intimate. Second, the reed flute plays a new melody of long sighing descents, lower and darker while the cello moves in slow steps, G minor and B flat major. Third, the warmest passage, turning to F major: the cello sings a new broad melody in its rich middle register, the harp ripples in flowing broken chords and the flute answers above, like lit windows seen across the water. Fourth, back to D minor, harp and flute weaving their two melodies together over the bass, settling on the same low D harp note that opened the piece, exactly at the end of the film.

Mood: a shallow misty lake, reeds, stilt houses of ferrymen, one warm lantern in a pale landscape. Calm, curious, slightly melancholic, tender, never sad for its own sake.

Sound: intimate close recording in a warm wooden hall, soft natural reverb, clean quiet background, audible plucks, breath and bow, gentle dynamics that rise into the third scene and fall again, clear space in the middle range for footsteps and voices. Purely acoustic and instrumental, hand-played, old European folk colour.
```

### Scrivenhold, nuova

Valerio, 26/12: «è monotona nel senso ripetitiva, sono sempre le stesse note per tutta la canzone». Il prompt di prima chiedeva la firma in ogni scena: ora la firma si sente solo all'inizio e alla fine, e ogni scena ha una melodia sua.

```text
Instrumental chamber-folk theme for an exploration video game, one continuous through-composed piece played by a small acoustic ensemble from the first second to the last. The melody keeps travelling to new places: four scenes, four different melodies, each with its own notes, contour, rhythm, harmony and leading instrument.

Key and pulse: starts in B minor, 4/4, 76 BPM.

Ensemble: harpsichord, dry and elegant; solo cello, warm and human; pizzicato violins and viola; double bass with deep, round, clearly audible low notes from the first bar.

Scene one, the clock, B minor: the harpsichord states a short signature of five notes, B - C sharp - D - C sharp - B, once, then leaves it behind and unrolls a long winding line that climbs over an octave, over deep plucked double bass and a soft wooden tick. Quiet, precise, curious.
Scene two, the city, D major moving to G major and A major: a new dancing melody for the pizzicato violins, built on wide upward leaps and quick syncopated answers, passed from violins to viola to harpsichord. Bright, elegant, busy, louder, chords changing every bar.
Scene three, the person inside, E minor moving to C major and F sharp major: harpsichord and pizzicato give way to a new, slow, lyrical melody for the solo cello, long held notes that fall from its high register to its lowest string, free and aching, over swelling bowed double bass and rich changing harmony. The emotional heart of the piece and the greatest change of colour.
Scene four, both together: the cello song and the dancing string melody are woven in counterpoint with running harpsichord passages, the harmony rises step by step to the fullest and most intense moment, then closes suddenly soft in B minor. The five-note signature returns once, on the harpsichord, and a low B from the double bass ends the piece with the film.

Mood: a splendid city of archives where order has become an illness, courteous and cold on the surface, with one warm voice that keeps trying to be heard.

Sound: intimate close recording in a warm wooden hall, short natural reverb, clean quiet background, wide dynamics from very soft to full, rich low end, varied phrase lengths, constantly developing melody and harmony, clear space in the middle range for footsteps and voices. Purely acoustic and instrumental, hand-played, old European folk and early-music colour.
```

### Narrows, più lunga (di riserva, da generare solo se Valerio la chiede)

```text
Instrumental chamber-folk theme for an exploration video game, one continuous melodic piece played by a small acoustic ensemble from the first second to the last, with clear pitched notes and harmony in every bar.

Key and pulse: D minor with a Dorian colour, 6/8, 92 BPM, a rocking boat-like lilt, steady throughout.

Ensemble: small button concertina (warm, reedy, singing) and hurdy-gurdy (sweet melody string, bowed-fiddle tone) as two equal leads; cello and double bass as the warm foundation, bowed long notes and soft pizzicato on the first beat of every bar.

Signature melody: five notes rising two steps and returning, D - E - F - E - D. The concertina plays the phrase on the left side, the hurdy-gurdy answers it on the right side with a small variation. This question and answer between two opposite sides is the identity of the piece and is heard from the opening bar.

Development: the concertina and pizzicato bass begin together at once. The hurdy-gurdy answers over the same rocking pulse. In the second quarter the harmony opens to F major and C major and both phrases climb higher. In the middle the cello takes the melody and sings it broad and warm while the two leads trade short playful replies above the walking pizzicato bass; the full ensemble keeps playing through this passage. In the last third the two leads finally play the whole melody together, in thirds, with the full ensemble underneath, the fullest moment of the piece. They land together on a final D minor chord at the end of the film.

Mood: two riverbanks with an old quarrel, stubborn and wry at first, then tender. A working harbour of wooden boats, warm and dignified, never comic, never a drinking dance.

Sound: clean, clear studio-quality recording in a warm wooden hall, quiet background, short natural reverb, wide left and right placement of the two leads, balanced gentle bass, soft dynamics, clear space in the middle range for footsteps and voices. Purely musical, acoustic and instrumental, hand-played, old European folk colour.
```
