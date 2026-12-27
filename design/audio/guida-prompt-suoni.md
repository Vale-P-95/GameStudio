# Guida ai prompt per i suoni con Higgsfield

**Regola di Valerio (21/12/2026).** Ogni suono si genera con un prompt da sound designer esperto **e** con l'immagine di riferimento della creatura o dell'ambiente allegata. Il ruggito dell'hodag fatto così è risultato nettamente superiore agli altri. Prima si leggono la scheda del bestiario e le firme sonore (`sfx-e-firme-sonore.md`), e si parte dal concept approvato in `assets/art/concept/`.

## Struttura

1. **Tipo:** effetto isolato, loop o ambiente, e quanti eventi contiene.
2. **Sorgente:** taglia, massa, anatomia che produce il suono, stato (fermo, in allerta, in carica).
3. **Tempi:** cosa succede secondo per secondo, dentro la durata richiesta.
4. **Strati:** suoni reali da fondere e cosa porta ciascuno (peso, grana, carattere).
5. **Funzione nel gioco:** cosa deve capire il giocatore e sopra quali suoni deve leggersi.
6. **Mix:** mono o stereo, distanza del microfono, riverbero, frequenze da riempire.
7. **Da evitare:** versi famosi, voce umana, musica, sfondo.

## Modelli e immagini

| Modello | Uso | Accetta immagini | Costo letto il 21/12/2026 |
| --- | --- | --- | --- |
| `mirelo_text_to_audio` | Effetti e ambienti | No | 1 credito per 4 s |
| `elevenlabs_music_v2`, `v2_5` | Musica | No | 3,84 e 8,72 al minuto |
| `seed_audio` | Voce; provato anche per un verso | Sì, una | Cresce con la lunghezza del prompt: 2,6 con circa 400 caratteri, 8,1 con circa 1.400 |

- **Versi di creature e suoni legati a un soggetto o a un luogo:** `seed_audio` con il concept allegato (`image_references`, una sola immagine) e un prompt compatto da circa 400 caratteri che tiene tutti i punti della struttura. Riferimento riuscito: `sfx_hodag_bellow_08` in `assets/ai-generated/prompts/audio-pilota-stillmere-2026-12-21.md`.
- **Musica:** i modelli non accettano immagini. I dettagli visivi del luogo si scrivono nel prompt. Dal 26/12/2026 è in prova il filmato delle tavole con ElevenLabs `eleven_video_to_music_v1`: [scheda](../../docs/TECNICHE.md#musica-dal-filmato-delle-tavole).
- **Mirelo** resta per i suoni senza un'immagine utile (carta, interfaccia, passi).
- Prima di generare si legge sempre il preventivo: un prompt tre volte più lungo costa circa il triplo.
- **Controllo dopo ogni lotto:** `seed_audio` nasce per la voce e può leggere il prompt ad alta voce invece di produrre il suono (successo una volta su 16 nel lotto 1). Se la durata supera di molto quella richiesta, il file è parlato e si scarta. I suoni molto delicati (foglie, vento) escono quasi muti, circa -40 LUFS: vanno alzati e possono avere fruscio.
- **Concept già su Higgsfield:** come immagine si può usare l'id del job del concept (`AI_ASSET_LOG.md`), senza ricaricarlo.
- **Ambienti con `seed_audio` (22/12/2026):** un prompt lungo di sola descrizione viene letto ad alta voce (5 su 5). Iniziare con `Sound effect only, wordless ..., no speech, no narration, no music.`, poi citare l'immagine e la durata, restando brevi.
