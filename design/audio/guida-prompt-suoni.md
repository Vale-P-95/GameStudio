# Guida ai prompt per i suoni con Higgsfield

Regola di Valerio (21/12/2026): i prompt audio sono molto dettagliati, scritti come farebbe un sound designer di videogiochi. Se il modello lo permette, si allega l'immagine della creatura o dell'ambiente. Prima si leggono la scheda del bestiario e le firme sonore (`sfx-e-firme-sonore.md`).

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

Dove l'immagine non si può allegare, i dettagli visivi che contano per il suono (taglia, muso, torace, materiali, terreno) vanno scritti nel campo Sorgente. Se `seed_audio` renda meglio con l'immagine è da decidere all'ascolto del primo confronto (`assets/ai-generated/prompts/audio-pilota-stillmere-2026-12-21.md`).
