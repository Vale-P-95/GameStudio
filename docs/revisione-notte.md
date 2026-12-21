# Revisione critica delle PR della notte (dalla 129 alla 170)

21 dicembre 2026 · Letti: DECISIONS.md, DECISIONI-APERTE.md, e i documenti toccati dalle PR, con ricerche mirate (non tutte le righe di ogni file). Segnalo, non cambio il lavoro delle altre sessioni. Ogni punto dice chi deve agire.

## 1. Contraddizioni vere
| # | Dove | Problema | Chi |
|---|---|---|---|
| C1 | `design/mechanics/meccaniche-di-gioco.md` riga 98 contro D-032 | La meccanica descrive un "ciclo giorno e notte di 40 minuti reali" e abitudini con orario; D-032 (approvata) dice niente ciclo, solo preset di luce per scena. `proposte-progressione-wren.md` ha già adattato le abitudini a finestre scriptate. | Meccaniche: riscrivere la riga 98 con le finestre per scena |
| C2 | D-045 contro D-046 e P-07 | D-045 afferma ancora che le creature della Cancelleria hanno inchiostro asciugato e sigillo rosso e i tre gradi "informe, intravista, intera"; D-046 abolisce gli stati del corpo, e la Cancelleria è stata rifiutata (macrotrame A/B/C non la contengono). `meccaniche-di-gioco.md` riga 642 lo segnala come rischio aperto. | Coordinamento: segnare D-045 come sostituita in parte (restano i tre gradi di conoscenza legati alle righe della pagina, non l'aspetto) |
| C3 | `design/levels/cedar-deep/cedar-deep-level-design.md` righe 88, 133, 216 | Usa "Passo del leshy" (ora "Passage") e dice che la scena 5.5 va riscritta se le redazioni cambiano, mentre D-046 è già decisa | Level design: "Passage", e togliere la riserva sulla 5.5 |
| C4 | Vocabolario Custode, The Hollow, Passo | Le sostituzioni (Warden, The Sink, Passage) sono state applicate in PR 153 solo ai documenti principali. Restano "Custode"/"Hollow" nelle proposte `macrotrame-alternative.md` (14), `macrotrame-alternative-dettaglio.md` (13), `scaletta-proposta-A.md` (10), `scaletta-proposta-B.md` (6), `nomi.md`, `macrotrama-rivista.md`. In `bestiario.md` le occorrenze sono il verbo "custodisce": non è un errore. | Trama: un solo passaggio dopo la scelta (vedi §2) |
| C5 | `docs/pitch.md` (neutro) contro `capitoli-atto2.md` e altri | Il pitch usa Wren neutro; i capitoli usano "lui" e "figlio". La decisione 5 di DECISIONI-APERTE è ancora aperta | Valerio decide; poi un passaggio unico |
| C6 | `project.godot` contro `design/narrative/dialogue/` | `translations_pot_files` elenca 4 file; i `.dialogue` sono 7 (mancano act3_narrows_floe, act3_pulpwater_stillmere, act3_scrivenhold_ending) | Prototipo |
| C7 | `docs/roadmap-produzione.md` | Scritta prima del blockout di Stillmere (PR 141), di Cedar Deep (157), del moveset (152) e del catalogo 3D (146): le stime di M1 possono essere troppo pessimistiche | Producer/io: ricalcolare con le PR fatte, dopo la decisione 2 |

## 2. Documenti da fondere o archiviare
- **Trama.** Esistono 10 documenti sulla stessa decisione: `macrotrame-alternative.md`, `-dettaglio.md`, `macrotrama-rivista.md`, `scelta-trama-sintesi.md`, `scaletta-proposta-A/B/C.md`, `slice-nelle-tre-trame.md`, `spunti-fuga-e-antagonisti.md` e il mio `secondarie-proposte`. **Fondere** dopo la scelta di Valerio: tenere la sintesi e la scaletta della trama scelta, spostare le altre in `design/narrative/archivio/` (con una riga in alto che dice perché). Finché Valerio non decide: non toccare.
- **Primi minuti di Stillmere.** Nei documenti compaiono: scene 1.1-1.4 del livello, `onboarding-15-minuti.md`, `market-notes.md` (idee di onboarding) e `docs/IDEAS.md`. Non si contraddicono (il mio testo usa le scene del livello), ma il livello dovrebbe **linkare** `onboarding-15-minuti.md` come dettaglio, e `market-notes.md` rimanda al documento invece di ripetere. Chi: Level design.
- **Spunti e secondarie.** `secondarie-proposte-stillmere-cedar-deep.md` (mie P-SQ/P-CD) è già stato valutato in `valutazione-spunti-ispirazioni.md`: P-SQ-01 va unita a M-02, P-SQ-03 a M-01, P-SQ-02 da prendere. **Scartare** dal mio file le voci unite, tenere in `missioni-come-storie.md` solo ciò che la valutazione ha accettato. Chi: Trama.
- **Misure di prestazione.** `docs/tech/ottimizzazione-godot-gtx1660.md` ripete budget di §5.5 del livello e §11 di art-direction: va bene (cita), ma se i budget cambiano si aggiorna §5.5 e il mio testo rimanda. Nessuna fusione.
- **Audio.** `direzione-audio.md` (PR 131) e `sfx-e-firme-sonore.md` (PR 154) sono complementari. Nessuna fusione; incrociare i link.

## 3. Idee duplicate o in conflitto
- Ciclo giorno-notte: citato in IDEAS I-20, meccaniche e DECISIONI-APERTE "Ciclo giorno-notte"; tutto ricondotto a D-032: **scartare** I-20 come "non adottata".
- Abitudini delle creature con orario: tenere solo la versione a finestre di scena (progressione di Wren).
- Stati visivi delle creature: `design/art/stati-pagina-proposte.md` è superato (D-046): marcarlo "superato" in testa, non cancellarlo (storia e prove).
- Titolo, nome di Wren e termini: la decisione 4 raccoglie tutto; **il glossario vince** sui nomi finché Valerio non decide.

## 4. Proposte che si scontrano
- **Scope (decisione 2) contro roadmap:** lo scenario C (104 creature in 3D, circa 3.140 crediti) non è realistico con il saldo di 279,5 crediti; sono possibili solo A e B. Tutte le sessioni di creature devono lavorare per **gruppi di 2** (D-048) fino alla decisione.
- **Cancelleria contro trama A/B/C:** tutte e tre le macrotrame omettono la Cancelleria. I documenti che la usano ancora (circa 20 file di design/narrative e livelli) dovranno essere aggiornati subito dopo la scelta; lista: `missioni.md`, `capitoli-prologo-atto1.md`, `capitoli-atto2.md`, `personaggi.md`, `vertical-slice.md`, `regioni-e-creature.md`, `scaletta.md`, `pagine-bestiario-stillmere-cedar-deep.md`, i livelli di Stillmere e Cedar Deep.
- **Localizzazione contro testi in italiano:** se si sceglie l'inglese come sorgente (decisione 11), i testi di pagina già scritti vanno tradotti: prevedere il lavoro.

## 5. Cosa NON ho trovato
Nessuna contraddizione tra D-029..D-048 e i numeri di dimensione (Stillmere 1,5 km, terre al massimo 2×2 km), né tra budget di prestazioni dei documenti letti. Non ho letto riga per riga tutti i 40 documenti: la revisione è per ricerche mirate, quindi non esaustiva.

## 6. Avvisi mandati
Meccaniche (C1), Level design (C3, primi minuti), Prototipo (C6), Trama/Narrativa (C4, §2, §4), Coordinamento (C2, C7).

Skill usate: `verifica-fonti`, `scope-check`, `consistency-check` (metodo), `docs/SKILLS.md`.

## Giro 2 (21/12/2026, 05:45 UTC): PR dalla 172 alla 203
Controllate con ricerche mirate le PR unite dopo la 171 (circa 35: Wren, incontri, Tarantasio, Cedar Deep, prompt del Bestiario, registro notte).

**Risolte dalle sessioni**
| Punto | Esito |
|---|---|
| C1 ciclo giorno-notte | Riga 98 di meccaniche riscritta con le finestre di scena (PR 193) |
| C3 "Passo del leshy" in Cedar Deep | Corretto (PR 166, 168) |
| C4 Custode e The Hollow nelle proposte | Nessuna occorrenza residua in macrotrame e scalette A/B (PR 168) |
| C6 elenco POT | I tre `.dialogue` act3 sono in `project.godot` |

**Ancora aperte**
| Punto | Stato | Chi |
|---|---|---|
| C2 D-045 (sigillo rosso, Cancelleria) | Il testo di D-045 in DECISIONS.md non è ancora segnato come superato | Coordinamento |
| C5 Wren neutro o "lui" | Decisione 5 ancora aperta | Valerio |
| C7 roadmap da ricalcolare | Il lavoro fatto (blockout Stillmere e Cedar Deep, Tarantasio e kappa giocabili, boss non letali) supera le stime di M1: ricalcolare dopo la decisione 2 | io, a decisione presa |

**Nuovi punti, nessuna contraddizione grave**
- Le sessioni si correggono già da sole: C-13, C-14 e C-15 in DECISIONS.md (prime parole delle pagine, curupira, selkie). C-15 coincide con la decisione 6, già in DECISIONI-APERTE.
- Le tre nuove righe di dettaglio (curupira e basajaun facoltativi, Resolve doppia di Ḫumbaba, *Keeper's ward*) sono già nella tabella della decisione 10.
- Da tenere d'occhio: Tarantasio giocabile "con tre fasi" (PR 200) contro la scheda del Bestiario ("le tre fasi seguono la pagina"): coerente; verificare solo che le fasi del prototipo seguano le righe della pagina e non un valore a parte.
- Le skill mancanti sono in `docs/SKILLS.md` (PR 196).
