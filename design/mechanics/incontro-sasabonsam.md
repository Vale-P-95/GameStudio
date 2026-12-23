# Lo scontro con il Sasabonsam

23 dicembre 2026 · Specifica dello scontro costruito in Godot · Dati della pagina e degli attacchi in [data/incontri-cedar-deep.json](data/incontri-cedar-deep.json) (`sasabonsam`)

**In una frase.** Colpisce dall'alto e a terra è impacciato: Wren legge la sua ombra, lo colpisce quando pende dal ramo, e quando il ramo si spezza lui cade e perde il suo vantaggio.

Fonti: la scheda in [cedar-deep.md](../bestiary/schede-dettaglio/cedar-deep.md) (presa di circa 1 s, picchiata, uncini rompibili, azione del racconto "spezzare il ramo su cui siede"), le regole della sezione 1 di [incontri-e-bestiario.md](incontri-e-bestiario.md) e l'arena C07e di [cedar-deep-level-design.md](../levels/cedar-deep/cedar-deep-level-design.md).

**Solo lo scontro.** Il ruolo del Sasabonsam nella trama (scena 5.5, redazione, inchiostro vivo) dipende dalla Cancelleria ed è in sospeso (D-046): qui non c'è nessun dialogo e nessuna redazione.

## Dove sta

Un ramo secco a 9,55 m da terra sul terzo cedro di Watch Ridge. Nota Wren entro 22 m e la segue con la testa; la dimentica oltre 30 m, dopo 4 s.

## Cosa fa

| Luogo | Situazione | Mossa |
| --- | --- | --- |
| Ramo | Wren entro 1,8 m dal piede del ramo | **Presa** (`s_grab`), al massimo due di fila |
| Ramo | Wren fino a 9,5 m, entro 78° da dove guarda | **Picchiata** (`s_dive`), poi 9 s a terra |
| Ramo | Wren fuori portata per 8 s | Scende da solo |
| Terra | Wren vicina | **Artigliata** (`s_rake`) o **pugni** (`s_slam`); se è di spalle prima si gira |
| Terra | passati 9 s, ramo intero | Torna sotto il ramo e risale |

| Mossa | Danno | Preparazione | Difesa | Finestra per Wren |
| --- | --- | --- | --- | --- |
| `s_grab` | 24 | 1,1 s | schivata | resta appeso circa 1,5 s con i piedi a portata di lama, poi risale (recupero 3,9 s) |
| `s_dive` | 26 | 1,8 s; il punto di arrivo si ferma a 0,55 s | schivata o corsa | atterraggio (1,55 s) |
| `s_rake` | 18 | 0,84 s | parata, guardia, schivata | 1,26 s |
| `s_slam` | 24 | 1,1 s | schivata | 1,95 s |

**Segnale dall'alto.** Un'ombra bordata di rosso si allarga nel punto esatto in cui cadrà: Wren può leggerlo anche guardando in basso.

## Il ramo

Forza 100. Si piega con il peso, scricchiola, sotto il 60% si apre a vista.

| Cosa lo consuma | Forza tolta |
| --- | --- |
| Fendente a lui mentre sta sul ramo o ci pende | 25 |
| Sasso sul legno | 10 |
| Sasso su di lui | 4 |
| Presa / picchiata / discesa / risalita | 12 / 10 / 6 / 16 |

Il suo peso da solo non lo porta mai sotto 25: **l'ultimo colpo è sempre di Wren**. Senza colpirlo mai, il ramo diventa però molto più facile da spezzare.

**Ramo spezzato sotto di lui** (azione del racconto): perde il 25% della Resolve, cade di schiena, resta stordito finché non si rialza e combatte a terra fino alla fine. Se il ramo cede mentre lui è a terra, non può più risalire. Anche la postura rotta sul ramo lo fa cadere, ma il ramo resta.

## Le altre regole

- **Uncini** (90 punti): rotti, si spezzano a vista e non usa più la presa.
- **Resa**: a Resolve zero sul ramo prima scende, poi si inchina. La formula vale solo allora.
- **Wren sbiadisce**: torna sul ramo, se c'è ancora.
- **Telecamera**: con il bersaglio agganciato alza lo sguardo quanto basta a tenere in campo lui e il suolo (`lock_camera_pitch`).

## Durata

Resolve 420, postura 160, difesa 14. Stima di `check_encounters.py`: 4,7 minuti senza conoscere il racconto, 2,2 spezzando il ramo. Da misurare con una persona alla tastiera.

## Dove sono i numeri

| Cosa | File |
| --- | --- |
| Resolve, postura, attacchi | `src/resources/creatures/sasabonsam.tres`, `src/resources/attacks/s_*.tres` |
| Distanze, tempi, consumo del ramo dalle sue mosse | valori esportati di `sasabonsam.gd` |
| Forza del ramo | valori esportati di `sasabonsam_bough.gd` |

## Test di accettazione

1. Entro 22 m la nota, oltre 30 m la dimentica dopo 4 s.
2. La distanza sceglie la mossa; dopo due prese di fila fa altro; senza uncini non afferra più.
3. Dopo una presa a vuoto i piedi restano a portata di lama per almeno 1,4 s.
4. La picchiata arriva su Wren e lui torna esattamente al suo posto.
5. Il suo peso da solo non spezza mai il ramo.
6. Ramo spezzato: cade, è stordito e non risale più.
7. Un sasso sul legno consuma il ramo e non ferisce lui.
8. Vinto sul ramo, scende prima di potersi catalogare.

Coperti da `tests/integration/creatures/test_sasabonsam.gd` e `tests/unit/creatures/test_sasabonsam_gaze.gd`.

## Da fare

- Vederlo nel livello vero e misurarne il costo a schermo.
- Suoni che mancano: scatto dei ganci, avviso della picchiata (oggi usa quello comune), ganci che si rompono, tonfo del ramo (ancora sintetico, `tools/audio/bough_crack.py`). Gli altri li ha scelti Valerio il 23 dicembre: i momenti stanno in `sasabonsam_sounds.gd` e, per gli avvisi dei colpi, nel nodo `Voice` della scena.
- Pendere dai ganci a fine scontro (C07f): oggi si arrende a terra.
- Trama della scena 5.5, quando il ruolo della Cancelleria è deciso.
