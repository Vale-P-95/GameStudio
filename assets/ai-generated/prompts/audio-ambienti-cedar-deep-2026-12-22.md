# Ambienti sonori di Cedar Deep, 22/12/2026

Valerio ha approvato 5 suoni in due versioni con un tetto di 25 crediti. Spesi 23,0 (preventivo 19,4 più due rifacimenti da 3,6). File grezzi in `/mnt/project-files/audio/ambienti/cedar-deep/originali/`. Nessuno è nel gioco: serve la sua scelta.

**Cosa è andato storto:** le 5 versioni `seed_audio` con immagine sono uscite parlate (19-31 s): il modello ha letto il prompt. Iniziando con `Sound effect only, wordless ..., no speech, no narration, no music.` e nominando ciò che si vede nell'immagine, con un prompt breve, i due rifacimenti sono usciti della durata giusta (8 e 3 s). Gli altri tre non sono stati rifatti.

I prompt di partenza (entrambe le versioni) sono in `design/audio/prompt-ambienti-terre.md`, sezione Cedar Deep.

| File grezzo | Modello | Job | Esito |
| --- | --- | --- | --- |
| `floor_img.wav` | seed_audio | 8a76196a-d5e2-42e2-8f58-bbdea4389cd7 | parlato, scartato |
| `fires_img.wav` | seed_audio | b09a6284-69cf-4303-aedc-e63d9b32efe9 | parlato, scartato |
| `yard_img.wav` | seed_audio | 3611715d-f570-456a-af91-1f003e566787 | parlato, scartato |
| `creak_img.wav` | seed_audio | 033e6ed9-89be-47fb-81f4-a3b91217696f | parlato, scartato |
| `saw_img.wav` | seed_audio | 2d2949f1-77a7-4eb2-b31b-019d74950ce8 | parlato, scartato |
| `floor_mir.mp3` | mirelo 8 s | bc4f2f11-92d3-42f4-9865-1bbc03612064 | in ascolto |
| `fires_mir.mp3` | mirelo 8 s | f3981bd4-449e-462c-9998-3d1b520a5704 | in ascolto |
| `yard_mir.mp3` | mirelo 8 s | 3524db6c-0b2c-453e-885b-08b4d72c2841 | in ascolto |
| `creak_mir.mp3` | mirelo 4 s | e51371e9-41ab-4942-8800-8e117d7d5835 | in ascolto |
| `saw_mir.mp3` | mirelo 4 s | 233c48c0-3097-43e5-994f-17d461d40b14 | in ascolto |
| `floor_img2.wav` | seed_audio, immagine 6dc42535 | 80f8a60c-5e3a-4330-a74a-55cf62a7c2a9 | in ascolto |
| `creak_img2.wav` | seed_audio, immagine 6dc42535 | 94b4e586-d81e-4dda-bcae-fe455adb5fb3 | in ascolto |

## Prompt dei due rifacimenti

`floor_img2`: Sound effect only, wordless ambience, no speech, no narration, no music. The cedar forest in the image, 8 seconds: slow wind very high in the crowns like a distant sea, dry needles ticking down, deep moss silence, one very low trunk groan. Even level, natural field recording, wide stereo.

`creak_img2`: Sound effect only, wordless foley, no speech, no narration, no music. A giant cedar in the image leans in the wind, 3 seconds: one deep fibrous wood creak falling in pitch, bark flakes dropping, then silence. Close, dry, mono.

## Scelte di Valerio (22/12/2026) e secondo giro

Tenuti e messi nel progetto: `floor_img2` (`audio/ambience/amb_cedar_floor_01.ogg`, suona in Cedar Deep), `yard_mir` (`audio/ambience/amb_timber_yard_01.ogg`, non ancora collegato), `creak_img2` (`audio/sfx/sfx_amb_cedar_creak_01.wav`, non ancora collegato). I letti sono chiusi in loop con una dissolvenza incrociata di 1 s.

Da rifare: fuochi e sega. Spesi altri 4,3 crediti (totale 27,3, oltre il tetto di 25).

| File grezzo | Job | Esito |
| --- | --- | --- |
| `fires_img2.wav` | cbb3a802-d461-43ab-a4ca-b1c905aacd16 | 8 s, buono, in attesa del giudizio di Valerio |
| `saw_img2.wav` | 06ba539a-9973-4e6b-aa1a-9b191669f141 | parlato, scartato |


`fires_img2`: Sound effect only, wordless ambience, no speech, no narration, no music. The clearing with seven small fires in the image, 8 seconds: many dry wood crackles and resin pops close and far, small flames fluttering, continuous and lively. No low drone, no hum, no wind roar. Even level, natural field recording, wide stereo.

`saw_img2`: Sound effect only, wordless foley, no speech, no narration, no music. A long two-man saw in the timber yard in the image, heard far away through the forest, 4 seconds: exactly two slow strokes, teeth rasping wood, push then pull, short pause between. Dull, muffled, dry, mono. No whoosh, no wind, no hiss.


## Rifacimento con ElevenLabs

Modello `eleven_text_to_sound_v3`, influence 0.6, 60 crediti ElevenLabs. Valerio ha tenuto i fuochi 1 e 2 e le seghe 2 e 3; il fuoco di Higgsfield con immagine non è stato scelto.

- Fuochi (8 s, in ciclo): Seven small wood fires around a forest clearing: many dry crackles and resin pops close and far, small flames fluttering, continuous and even, seamless loop. No low drone, no hum, no wind roar, no voices, no music.
- Sega (4 s): A long two-man crosscut saw heard far away through a dense forest: exactly two slow strokes, teeth rasping through wood, push then pull, short pause between, dull and muffled by distance. No voices, no speech, no music, no wind, no whoosh, no hiss.

Nel gioco: `audio/ambience/amb_seven_fires_01.ogg` e `_02.ogg` (-26 LUFS) sui sette fuochi; `audio/sfx/sfx_amb_saw_far_01.wav` e `_02.wav` (due colpi tagliati dalle prove 2 e 3, -22 LUFS) al cantiere, ogni 20-45 s. Il cantiere e il cedro che scricchiola ora suonano nel livello.
