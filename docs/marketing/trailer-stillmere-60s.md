# Piano: teaser di 60 secondi del vertical slice di Stillmere

21 dicembre 2026 · **Solo piano: nessuna generazione eseguita, nessun credito speso.** Proposta della sessione Ispirazioni. Il teaser non dipende dalla trama A/B/C né dal ruolo della Cancelleria: usa solo ciò che è deciso per Stillmere (D-029, D-031, D-032, D-025, D-026, D-047) e le tre creature dello slice (hodag, kappa, Tarantasio).
Fonti: `design/levels/stillmere/stillmere-level-design.md`, `design/narrative/lore-stillmere.md`, `design/art/art-direction.md`, `design/art/stillmere-bibbia-visiva.md`, `design/mechanics/meccaniche-di-gioco.md`, `docs/pitch.md`, `design/audio/direzione-audio.md`.
Skill usate: `analisi-giochi-riferimento` (cosa fanno i buoni teaser di giochi di questo tipo, senza copiarne uno), `pacing-and-the-player-journey` (curva di tensione del minuto), `audio-design`, `asset-spec`/regola Higgsfield (prompt dettagliati).

## Principi

1. **Il gioco si vede in gioco.** Almeno il 75% dei secondi viene catturato da Godot. Le immagini concept non si mostrano come se fossero il gioco.
2. **Higgsfield solo dove Godot non arriva ancora**: tre clip da 5 secondi (apertura atmosferica, sagoma della creatura grande, passaggio tra le terre). Totale 15 secondi, 25%.
3. **Mostra il pilastro, non la trama**: studiare, scegliere la via, la pagina che si illumina. Niente antagonista, niente finale.
4. **Una sola idea di tensione**: calma e nebbia, un inchino che sorprende, un lago che si abbassa, poi il drago, poi la pagina che si chiude. Curva: basso, medio, picco a 0:40, quiete finale.
5. **Divulgazione AI**: i clip Higgsfield vanno dichiarati se il teaser va su Steam (regola da ricontrollare quando la pagina esiste) e registrati in `assets/ai-generated/AI_ASSET_LOG.md` con il prompt completo.

## Storyboard, inquadratura per inquadratura

Formato 16:9, 1080p, 30 fps. Fonte: **G** = catturato da Godot, **H** = Higgsfield video, **M** = montaggio.

| N. | Tempo | Fonte | Inquadratura | Azione | Suono |
| --- | --- | --- | --- | --- | --- |
| 1 | 0:00-0:04 | G (UI) | Pagina del Bestiario a tutto schermo, carta `#F2E6CB`, incisione seppia, schizzo sbiadito di una creatura | Una riga appare scritta a inchiostro: "The creatures have left the pages." | Fruscio di carta, pennino, un solo accordo lungo |
| 2 | 0:04-0:09 | **H1** | Lago di Stillmere all'alba, canneti, torre storta del villaggio nella nebbia, carrellata lenta in avanti | Nebbia che si muove, un barcaiolo lontano | Acqua, uccelli, voce di canne |
| 3 | 0:09-0:12 | G | Wren (variante H) di spalle sul sentiero di canne, pertica in mano | Si ferma e apre il taccuino | Passi sul legno, pagina che gira |
| 4 | 0:12-0:15 | G | Dettaglio: orme nel fango, poi la pagina del Bestiario che si scalda e si illumina | Una riga appare da sola in oro d'inchiostro `#D9A441` | Nota tenuta, un po' calda |
| 5 | 0:15-0:20 | G | Guado con il palo scolpito BOW FIRST; il kappa piccolo e verde sul bordo dell'acqua | Wren si inchina; il kappa si inchina a sua volta e l'acqua sul capo si versa | Silenzio, un tonfo d'acqua, risata breve |
| 6 | 0:20-0:24 | G | Bosco tagliato, tracce dell'hodag, odore (fumo verde-giallo) | L'hodag esce dai tronchi e la trappola scatta | Verso grave dell'hodag, legno che si rompe |
| 7 | 0:24-0:27 | G | Wren su un ostacolo di rami | Il Passage *Bellow*: il verso dell'hodag in mano a lei, l'ostacolo crolla | Il verso, ripreso e trasformato |
| 8 | 0:27-0:31 | G | Banco del rifugio, vista dall'alto sulle mani | Testa, corpo e legatura si incastrano; l'arma prende forma | Click ritmici di pezzi incastrati |
| 9 | 0:31-0:36 | **H2** | Superficie scura del lago con canneti gialli; una sagoma enorme si muove sotto l'acqua | Il dorso di Tarantasio rompe la superficie, poi di nuovo giù | Basso profondo, nebbia che si apre |
| 10 | 0:36-0:41 | G | The Hollow, isole di canne; Wren schiva un affondo, scocca un colpo di fionda a una sacca del fiato | Fumo di canna che disperde la nebbia gialla | Ritmo che sale, percussioni di legno |
| 11 | 0:41-0:45 | G | Le due paratie di drenaggio vengono aperte; l'acqua cala di 0,4 m e le thin flats emergono | Il drago si incaglia sul fondale | Un grande respiro d'acqua |
| 12 | 0:45-0:49 | G | Primo piano sulla pagina e sul drago che si dissolve in inchiostro | La creatura torna sulla pagina; la riga si completa e si accende un filo d'oro | L'accordo del primo quadro, ora pieno |
| 13 | 0:49-0:54 | **H3** | Pagine che girano velocissime, ognuna una terra: cedri, pianure, valli, mare, ghiaccio, città di notte | Le pagine si fermano sulla pagina vuota di Wren | Fruscio crescente, poi silenzio |
| 14 | 0:54-0:57 | G | Rifugio di notte, Wren seduta che legge a voce alta davanti al fuoco | Chiude il libro | Fuoco, voce di Wren appena percepibile (o niente voce, vedi decisioni aperte audio) |
| 15 | 0:57-1:00 | M | Titolo su carta: THE LAST WORD OF THE BESTIARY | Sotto, una riga: "Every creature has its way." | Ultima nota |

Se la pagina Steam non esiste, il quadro 15 non mostra pulsanti né date.

## Cosa serve da Godot (da verificare nel prototipo)

| Elemento | Serve per | Stato da verificare |
| --- | --- | --- |
| Wren modello, animazioni (cammino, scrittura, schivata, inchino) | 3, 4, 5, 7, 10, 14 | Wren 3D variante H con 46 animazioni indicata in `docs/ROADMAP.md`; verificare inchino e lettura |
| Terreno di Stillmere con canneti e nebbia, preset di luce per scena (D-032) | 3, 4, 5, 6, 10, 11 | Layout in `design/levels/stillmere/`; verificare scena giocabile |
| Kappa con inchino | 5 | Concept in `assets/art/concept/creatures/kappa/`; modello Blender da verificare |
| Hodag con trappola e verso | 6, 7 | Concept presente; modello da verificare |
| Tarantasio grande, fasi 2 e 3 | 10, 11, 12 | Pipeline Higgsfield+Blender indicata; modello da verificare |
| UI del Bestiario (pagina che si scalda, riga che appare) | 1, 4, 12 | Schermata concept `key-plates/07-schermata-bestiario.jpg`; implementazione da verificare |
| Banco armi | 8 | Specifica in `design/mechanics/armi-oggetti-valuta.md`; implementazione da verificare |
| Cattura video | tutti i G | `godot --write-movie` con `xvfb-run` (come da skill `audio-design` e `engine-guide`); 1080p a 30 fps su GTX 1660 Super come riferimento (D-009) |

**Se manca qualcosa il giorno della cattura**: il piano regge togliendo i quadri 8 e 14 (7 secondi) e allungando 5 e 10. Non si sostituisce mai una scena giocabile con un concept presentato come gioco.

## Cosa può fare Higgsfield video e cosa no

| Può fare bene | Rischioso | Non lo si usa per |
| --- | --- | --- |
| Atmosfera: nebbia, acqua, luce bassa, carrellate lente, sagome | Creature che devono restare uguali al modello (cambiano tra i frame) | Wren in primo piano (varia l'aspetto), UI del Bestiario (testo e incisione), qualunque scena che mostri meccaniche reali |
| Transizioni di pagina e cambi di ambiente | Mani e dettagli fini | Combattimento, inchino, trappola |
| Partire da un fotogramma iniziale approvato e muoverlo | Durata oltre 5-8 secondi: la coerenza cala | Audio finale (si usa solo audio del gioco o del compositore) |

Modello consigliato: **Seedance 2.6** in modalità `omni_reference` (immagini di riferimento fino a 30, primo fotogramma, durata 4-30 s, risoluzione 720p/1080p/4k). Alternativa per l'atmosfera: Cinema Studio Video 3.0 (4-15 s). Audio generato spento in tutti i clip.

### Prompt dettagliati dei tre clip (regola Higgsfield: basati sui documenti del repo)

**H1, quadro 2 (5 s, 16:9). Riferimenti: `key-plates/04-stillmere.jpg` come primo fotogramma, `design/art/stillmere-bibbia-visiva.md`.**
> Painterly stylized 3D animated fantasy landscape, soft hand-painted textures with visible brush grain like an illustrated storybook, the first land of a world called Stillmere at dawn: a wide shallow marsh lake with a smooth mirror surface, dense rows of green sage reeds (#7E8F5A) and golden ochre reed beds (#C9A961), low thick mist (#A7B8B4) drifting over the water, mud banks (#5A4A38), wooden boardwalks and flat-bottomed boatman skiffs tied to posts, in the middle distance a small fishing village with a crooked leaning wooden tower as the landmark, low sun hidden behind overcast cloud giving soft diffuse light with cool shadows and warm highlights. Slow steady forward dolly at eye height just above the water, 5 seconds, only gentle motion: mist drifting, reeds swaying slightly, ripples, one tiny distant boatman poling a skiff. Colour palette rounded and gently heavy shapes, sepia ink outlines (#2B1D14), paper-cream sky (#F2E6CB). No text, no logos, no people close to camera, no creatures, no existing game designs, no photorealism, no harsh contrast, no volumetric god rays, no sudden cuts.

**H2, quadro 9 (5 s, 16:9). Riferimenti: `creatures/tarantasio/tarantasio_stile_c_stillmere.jpg`, `tarantasio_stile_c_scala_umana.jpg`, `design/bestiary/` scheda Tarantasio.**
> The same painterly storybook 3D style, overcast flat yellowish light over a dark marsh lake basin called The Hollow: a vast dark water surface with clumps of yellow reeds, drifting banks of sickly yellow fever mist low over the water. Beneath the surface an enormous serpentine dragon (about 28 m long, the dragon Tarantasio of Lombard folklore, long snake-like body with scaled dark green-brown back, a ridge of pale spines, small fins) glides slowly; in the second half of the clip its back and part of its long neck rise out of the water and sink again, water sheeting off the scales, mist parting around it, the head never fully shown (silhouette, jaw and one eye only). Camera low and static on the water at a small boat's height, slight handheld sway. Sepia ink outlines, rounded heavy shapes, one exaggerated trait: the great length of the body. Mood: dread and awe, not gore. 5 seconds, slow. No text, no logos, no people, no blood, no fire, no existing creature designs from other games, no sharp teeth close-ups.

**H3, quadro 13 (5 s, 16:9). Riferimenti: `environments/cedar-deep.jpg`, `hollow-plains.jpg`, `eight-vales.jpg`, `key-plates/05-scrivenhold-notte.jpg`, `design/art/art-direction.md` (palette delle terre).**
> Close view of an old illustrated bestiary seen from above on cream paper (#F2E6CB), engraved sepia ink borders, thick hand-cut pages turning very quickly one after another, each page a different painted land opening as a miniature scene: huge dark green cedar forest with golden light shafts (#1F3A2E, #E8C468); wide dry steppe with straw-gold grass and lone empty houses (#D8B35A); terraced jade valleys under slate peaks (#4E9A7A, #6C7FA3); a teal sea strait with twin cliffs and a silver moon (#2F7F86, #C9D6E8); an icy coast with aurora (#BFE1EE, #6FE3B3); a city at night with lamp light in ink-blue (#1E2A44, #F0A93C). The turning slows and stops on a nearly empty page with a single line of faint ink. 5 seconds, camera fixed above, soft warm light, paper fibre texture, hand-painted storybook 3D style. No readable text, no logos, no hands, no characters, no photographs.

## Stima dei crediti (quote Higgsfield del 21/12/2026, nessuna generazione)

Saldo letto: **279,5 crediti** (piano Plus). Quote ottenute con `estimate_video_cost`:

| Voce | Quote |
| --- | --- |
| Seedance 2.6 omni_reference, 10 s, 1080p, senza audio | 160 crediti (circa 16 al secondo) |
| Seedance 2.6 omni_reference, 5 s, 720p, senza audio | 35 crediti (7 al secondo) |
| Cinema Studio Video 3.0, 6 s, 1080p, senza audio | 78 crediti (circa 13 al secondo) |

Ne segue che a 1080p con Seedance un clip da 5 secondi costerebbe circa 80 crediti (stima per proporzione, non una quote): **tre clip a 1080p costerebbero circa 240 crediti per un solo tentativo**, quasi tutto il saldo. Quindi:

| Strategia | Costo | Commento |
| --- | --- | --- |
| **Consigliata**: 3 clip da 5 s a **720p** (35 ciascuno), 2 tentativi per clip | 210 crediti | Dentro il saldo (279,5), margine 69,5 per 1-2 fotogrammi iniziali (immagini circa 1,5 crediti) e ripetizioni; i 720p si portano a 1080p nel montaggio |
| Un solo tentativo per clip a 720p | 105 crediti | Se il primo va bene |
| 1080p per tutti | circa 240 per un tentativo | Non consigliato col saldo attuale |

La stima è una media: il vero costo dipende da come cambia il prezzo con più riferimenti; ricontrollare con `estimate_video_cost` subito prima di lanciare. D-027 impone di stimare i crediti prima di generare: questo è il documento della stima.

## Montaggio e audio

- Montaggio: DaVinci Resolve o simile, **fuori dal repo** (file pesanti, vedi `marketing/README.md`); export H.264 in `marketing/trailer/` con data nel nome.
- Audio: tutto dal gioco e da `design/audio/direzione-audio.md` (strumenti per Stillmere, motivi di hodag, kappa e Tarantasio). **Voce e compositore sono decisioni aperte per Valerio**: finché non sono prese, il teaser è senza voce parlata e con musica provvisoria dichiarata come tale.
- Ritmo: tagli ogni 3-5 s (la curva del minuto è nel piano), un solo silenzio vero a 0:15 (inchino) per far respirare.
- Sottotitoli: solo la riga di apertura e il titolo, così il teaser funziona senza suono.

## Dipendenze e rischi

| Rischio | Mitigazione |
| --- | --- |
| Il vertical slice non è pronto per le catture | Registrare solo ciò che esiste; il piano è modulare (vedi sopra) |
| I tre clip Higgsfield cambiano stile rispetto al gioco | Primo fotogramma da concept approvati e riferimenti di palette; provare un test a 3 s prima di spendere |
| Tarantasio mostrato troppo presto | Il quadro 9 lo mostra solo a pezzi; la rivelazione intera è in gioco |
| Somiglianza con altri teaser (es. Demi and the Fractured Dream) | Non mostriamo dungeon né combattimenti a catena; il centro è lo studio e la pagina |
| Dichiarazione AI su Steam | Tenere il registro dei clip e controllare la regola al momento della pagina (D-003 rimanda Steam) |
| Decisioni aperte (voce, compositore) | Teaser senza voce con musica provvisoria dichiarata |

## Prossimi passi proposti

1. Aspettare che nel prototipo esistano almeno Wren, canneti e il kappa, poi rifare l'elenco "Stato da verificare".
2. Fare un test Seedance a 720p di 3 s con `key-plates/04-stillmere.jpg` per giudicare lo stile (circa 20 crediti, dopo una nuova quote).
3. Decidere voce e musica (Valerio).
4. Registrare i clip in `AI_ASSET_LOG.md` con il prompt completo.
