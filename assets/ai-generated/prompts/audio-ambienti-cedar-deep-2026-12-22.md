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
