# Onboarding dei primi 15 minuti a Stillmere

21 dicembre 2026 · **Proposta** della sessione Ispirazioni per Level design e Prototipo Godot. Non cambia il canone: riordina e comprime, per il primo quarto d'ora, scene e luoghi già scritti in `design/levels/stillmere/stillmere-level-design.md` (§1.4, §2.4, §3.2, §4.1), in `design/narrative/vertical-slice-script.md` (scene 1.1-1.4) e in `design/mechanics/incontri-e-bestiario.md` (hodag). Idee collegate: I-88..I-96 (onboarding), I-33, I-50, I-99 in `docs/IDEAS.md`; dati di mercato in `docs/market-notes.md` (quattro giochi su otto criticati per l'inizio).
**Valido per tutte e tre le macrotrame (A, B, C):** usa solo le scene 1.1-1.4, che non contengono la Cancelleria. Dove un dettaglio dipende dalla trama è marcato.
Skill usate: `pacing-and-the-player-journey` (first-hour pacing, un verbo alla volta), `level-design` (insegna-prova-complica, controllo di ritmo), `game-ui-ux` (suggerimenti contestuali), `design-action-combat` (primo scontro leggibile), `playtest-report` (per la verifica).

## 1. Obiettivi e regole

Alla fine dei 15 minuti il giocatore ha, senza aver letto un tutorial: mosso Wren e la camera; letto la pagina e capito che le righe mancanti sono "cose da scoprire"; scritto almeno tre righe osservando; parato e schivato un attacco leggibile; catalogato una creatura; e porta con sé una domanda.

| Regola | Come si applica | Fonte |
| --- | --- | --- |
| **Nessun menu iniziale oltre a un solo schermo di preset** (vista, udito, movimento) | Un solo passaggio al primo avvio, tutto modificabile dopo | I-88, I-99 |
| **Un verbo nuovo ogni 2-3 minuti, usato due volte prima del successivo** | Ordine: muoversi, leggere, studiare, parare, schivare, catalogare | I-89 |
| **I comandi compaiono quando servono, una riga, una volta sola** | Suggerimento sotto la scena, sparisce all'azione giusta; si rilegge nella pagina d'aiuto del quaderno | I-88, I-90 |
| **La prima ricompensa è una riga sulla pagina entro 5 minuti** | Osservare, senza rischio | I-91 |
| **Il primo scontro ha segnali forti e nessuna morte punitiva** | Attacchi bianchi (parabili), lenti; la prima sconfitta lascia una riga | I-92, I-33 |
| **Gli aiuti si offrono dopo la prima sconfitta** | Una riga ("pagine a matita", I-23) e il passaggio ai cursori dei preset, non una scelta di difficoltà all'inizio | I-93 |
| **I 15 minuti finiscono con una domanda, non con una ricompensa** | La pagina catalogata ha ancora righe mancanti | I-95 |
| **La voce del mondo insegna prima del testo** | Pim dice a voce ciò che il suggerimento scrive | Script 1.1-1.4 |

**Cosa non si fa:** niente tutorial a schermo intero, nessuna barra della vita del nemico (c'è la riga di inchiostro della Resolve, che compare solo nello scontro), nessun segnaposto di missione, nessuna spiegazione dei Passage (arrivano dopo), nessuna morte nei primi 8 minuti.

## 2. Il quarto d'ora in una tabella

Tempi per un giocatore medio; il percorso critico è già definito (tratti 1 e 2 di §2.4 del livello: Road Gate → The Landing 517 m, Landing → radura per la passerella 346 m). Il minutaggio qui **comprime** le scene 1.1-1.4: 5 + 8 + 7 minuti del livello diventano 15, perché il livello conta anche il tempo libero di esplorazione, che qui si toglie.

| Minuti | Luogo | Verbo nuovo | Cosa succede | Come lo insegna |
| --- | --- | --- | --- | --- |
| 0:00-0:45 | Road Gate (S01) | **Muoversi, camera** | Nebbia, strada rialzata a senso unico. Wren cammina verso una luce calda in lontananza (la lanterna del villaggio, landmark) | Nessun testo: l'unico percorso e la luce. Se non si muove per 10 s, un tocco di suggerimento: "Move" con lo stick |
| 0:45-1:30 | Strada (S02-S03) | Camera | Il ponte e una curva stretta; un paletto con un cartello che si legge guardando | Camera guidata dal paesaggio: la lanterna esce dall'inquadratura a destra e il giocatore gira la camera |
| 1:30-3:00 | **Lettura della pagina** | **Leggere** | Sulla strada Wren si ferma, apre il quaderno e la pagina dell'hodag mostra una sola riga, *Savage*, e segnaposto bianchi (aspetto, luogo, abitudine, paura, racconto). L'azione è una pressione del tasto del Bestiario | Suggerimento: "Y: open the page". Pim non c'è ancora; la voce è quella di Wren a bassa voce |
| 3:00-4:30 | The Landing (S04a) | Interagire | Scena 1.1. Il barcaiolo, Pim. Si sceglie se farsi guidare (`pim_guides`) o restare dentro | Il dialogo ha solo due risposte. L'interazione è il tasto "E / Y": suggerimento una volta |
| 4:30-6:00 | Passerella (S05) | **Salto basso, scavalco** | 247 m di tavole. Pim avverte: "la terza tavola è marcia": il giocatore vede la tavola incrinata e la scavalca | Il pericolo si mostra, non si dice. Scavalco automatico per gli ostacoli bassi (meccaniche §3); salto con A/Ctrl suggerito una sola volta |
| 6:00-8:30 | Ceppi, vapori, belvedere (S06b, S06c, S06d) | **Studiare (tre righe)** | Scena 1.2. Tre cose da trovare, ognuna con un indizio fisico visibile prima di aprire la pagina: due solchi alla stessa altezza (corna), nube gialla (odore), verso che arriva dal bosco (Bellow). Ogni scoperta scrive una riga sulla pagina | **Ripasso:** la pagina "si scalda" avvicinandosi (ottimo per I-94); dopo la prima riga scritta compare il primo marcatore sulla bussola a segni. Ogni riga ha un suono firma (carta e penna) |
| 8:30-9:30 | Radura dell'hodag (S06e), ingresso | Lock-on | La creatura esce dalla tana. Resolve compare sotto il nome come una riga d'inchiostro sottile | Suggerimento: "Lock on: R3" in basso, solo ora. Pim si nasconde dietro un ceppo |
| 9:30-12:00 | Radura, fase 1 | **Parare, schivare, colpire** | Fase 1 della scheda: *Horn gore* e *Spine sweep*, entrambi bianchi (parabili), 0,7 e 0,5 s di segnale. Wren ha 18/25 danni in gioco | La pagina scritta insegna: *Horned* dice "abbassa la testa" e *Hides in marsh and cut woods* dice "tienti ai ceppi". La parata ha 0,2 s di finestra: **la prima volta il bagliore bianco dura più a lungo**, poi torna normale. Suggerimenti: "L1: guard, press as it lands" e "B: dodge" una volta ciascuno, in questo ordine |
| 12:00-13:00 | Radura, fine fase 1 | Resolve a zero | Primo colpo ricevuto: ferita che sanguina nero (indizio 3, **dipende dalla trama**, vedi §4). Dopo l'ultimo colpo la creatura si ferma e resta in piedi | Telecamera lenta sul braccio e Pim a distanza di voce |
| 13:00-14:30 | Radura | **Catalogue** | Scena 1.4. Il giocatore tiene premuto il tasto e pronuncia la formula per 2 secondi; se colpito, si interrompe | Suggerimento in sovrimpressione solo quando la Resolve è a zero: "Hold Y: speak the words". Il testo della formula appare sul libro, riga per riga; non c'è altro da fare |
| 14:30-15:00 | Radura | (nessuno) | La creatura torna in linee d'inchiostro sulla pagina. La pagina è calda e un passaggio resta acceso. Pim: "Is it dead?" "It is written." "That's not what I asked." Sul libro restano **tre segnaposto bianchi** | Fine: nessuna ricompensa a schermo, solo la pagina con le righe mancanti. Titolo del capitolo e silenzio |

**Cosa cambia rispetto al livello** (da concordare con Level design): la scena 1.1 si accorcia a 90 secondi, le tre tracce restano ma a circa 100 m una dall'altra (già così), la fase 2 dell'hodag (carica e verso, velocità x1,3) **non si gioca** nella prima volta: il Resolve a zero si raggiunge già dalla fase 1 perché le righe scritte (corna, odore, verso) valgono come colpi forti (azioni del racconto, meccaniche §3). La fase 2 resta per chi rigioca e per la trappola (D-031).

## 3. Come si insegna ogni verbo

### Muoversi e camera
- Il primo percorso è un corridoio visivo nella nebbia: una luce, una strada, nessun bivio. Se il giocatore non lo segue per 10 secondi compare **una** parola di suggerimento.
- La camera: il landmark (lanterna) esce dal campo e attira il giro dello stick destro. Phantom Camera allarga solo in arena.
- Sprint e scavalco compaiono solo quando il terreno li chiede (passerella).

### Leggere la pagina (e ritrovare il significato dei segnaposto)
- La prima apertura del quaderno è **comandata dalla scena** (Wren lo apre da sola mentre cammina) per mostrare il gesto; la seconda volta tocca al giocatore (dopo la prima traccia).
- La pagina mostra la riga *Savage* e cinque segnaposto bianchi con la categoria (aspetto, luogo, abitudine, paura, racconto), senza testo che dica "fai questo": vedi I-38.
- Il quaderno ha una **pagina d'aiuto** per ogni verbo, scritta nella voce di Wren (I-90): chi non ha letto un suggerimento lo ritrova lì.

### Studiare
- Tre indizi, tre luoghi, nessun contatore. Ogni scoperta scrive una riga in inchiostro comune. Pim commenta a voce (script 1.2), così il giocatore sente che qualcosa è cambiato prima di guardare la pagina.
- **Prova dell'apprendimento** (pilastro *Know before you hunt*): lo scontro successivo deve essere visibilmente più facile con le tre righe scritte che senza; è la misura n. 1 del playtest.

### Parare e schivare
- Prima parata: la creatura carica **lenta** (0,7 s) e il bagliore bianco dura più a lungo (+0,3 s) la prima volta. Se il giocatore la manca, non c'è punizione grave: la guardia assorbe il colpo, Wren perde poca vita.
- Prima schivata: *Spine sweep* è più rapido (0,5 s) e il suggerimento "B: dodge" compare **dopo** la prima parata riuscita.
- Colore dell'attacco: nei primi 15 minuti tutti gli attacchi sono bianchi. **Il rosso (da schivare)** entra nella fase 2 e nel kappa/Tarantasio.
- Suono prima del colpo (I-43): il raspare dello zoccolo per *Horn gore*, un fruscio di spine per *Spine sweep*. Vedi `design/audio/sfx-e-firme-sonore.md`.

### Primo incontro, sconfitta e aiuto
- Se Wren cade (I-33): **non c'è schermata di morte**; l'hodag fugge nella tana e lascia una riga sulla pagina ("Retreats to its lair when wounded"); il giocatore si risveglia al fuoco più vicino con la pagina in mano. Subito dopo, **una riga** offre l'aiuto: "Pencil pages?" (I-23) e il passaggio ai preset (I-93, I-99).
- Mai una scelta di difficoltà prima del primo scontro.

### Catalogare
- La formula è una **azione tenuta**, non un menu: tieni premuto e Wren pronuncia, la creatura si dissolve. L'interruzione se colpito è un rischio appena visibile (l'hodag è fermo): al primo tentativo non può essere colpita. Dalla seconda volta (kappa, Tarantasio) il rischio è reale.
- Dopo la formula, **una sola** ricompensa visibile: il passaggio (Bellow) acceso sulla pagina; nessun contatore, nessuna pioggia di oggetti.

## 4. Cosa dipende dalla trama (A/B/C) e come tenerlo fuori

| Elemento | Dipende dalla trama? | Scelta |
| --- | --- | --- |
| Scene 1.1-1.4 (barcaiolo, Pim, tracce, fine) | No | Usate così |
| Sangue nero alla prima ferita (indizio 3) | **Sì** (la scoperta di cosa è Wren è nella trama in revisione) | Tenerlo come beat opzionale: se la trama non lo conserva, la ferita sanguina senza commento |
| La Cancelleria al molo, la lettera di Ilda | Sì (scene 3, 4.4) | Fuori dai 15 minuti |
| Dichiarazione "è scritta" di Wren davanti a Pim | No | Tenuta: è la domanda che chiude il quarto d'ora |
| "Se il drago si è svegliato, un libro non aiuta" (barcaiolo) | No | Tenuta come semina di Tarantasio |

La domanda finale (le tre righe bianche) non dipende da A, B o C: parla dell'hodag e del lago, non dell'antagonista.

## 5. Suggerimenti sullo schermo (testi proposti, in inglese, una riga)

| Quando | Testo | Sparisce quando |
| --- | --- | --- |
| Dopo 10 s fermi sul primo percorso | "Left stick: move" | Wren si muove |
| Prima apertura voluta del quaderno | "Y: open the page" | Il quaderno si apre |
| Primo ostacolo basso | "A: jump" | Salto riuscito |
| Ingresso nell'arena | "R3: lock on" | Lock-on attivato |
| Primo attacco della creatura | "L1: guard, tap as it lands" | Una parata o una guardia |
| Dopo la prima parata | "B: dodge" | Una schivata |
| Resolve a zero | "Hold Y: speak the words" | Formula completata |

Tutti i suggerimenti si trovano poi nella pagina d'aiuto del quaderno. Per la tastiera e il mouse il testo mostra il tasto corrispondente (`input-systems`: azioni, non tasti).

## 6. Accessibilità

- **Preset iniziale** (vista, udito, movimento) al primo avvio, in una schermata, con un tasto "keep default" (I-99).
- Finestra di parata allargabile (già nelle opzioni, meccaniche §3) e un suggerimento per rallentare i segnali alla prima sconfitta.
- I segnali dell'hodag hanno sempre **tre forme**: bagliore, gesto, suono (I-43); chi non vede il bagliore sente il raspare.
- Tutto il testo del tutorial è nella voce di Wren o di Pim e quindi sottotitolato; nessuna informazione solo a colori.

## 7. Come lo verifichiamo (I-96)

Playtest di tre persone che non hanno letto nulla, con `playtest-report`. Si registra, con il cronometro:

| Misura | Obiettivo | Come |
| --- | --- | --- |
| **Quando capiscono la pagina** (hanno scritto la prima riga e sanno che cosa mancava) | entro il minuto 8 | Domanda a voce alta alla fine: "cosa c'era scritto?" |
| **Quando riescono la prima parata** | entro il minuto 12, al massimo due tentativi falliti | Cronometro e conta |
| **Se catalogano senza chiedere** | sì, al primo tentativo | Osservazione |
| **Dove vanno** (strada, passerella, radura) | senza sbagliare direzione più di una volta | Osservazione, mappa del percorso |
| **Quale domanda si portano via** | una sola, sulle righe mancanti o sulla creatura | Dopo il test |
| **Prova di studio** | con le tre righe scritte lo scontro dura meno della metà del tempo di chi non le ha | Confronto con un tester che salta lo studio |

Criterio di superamento: almeno 2 su 3 persone passano le misure 1, 2 e 3. Se falliscono, si riscrive il suggerimento o si sposta l'indizio, non si aggiunge un tutorial.

## 8. Cosa serve al Prototipo (elenco)

| Cosa | Dettaglio |
| --- | --- |
| Scene e flag | `s1_landing`, `s1_tracks_found`, `s1_smell_found`, `s1_bellow_heard`, `s1_first_wound`, `s1_binding`; flag `Slice.pim_guides`; le tre righe come stati `seen` (dati in `data/incontri-slice.json`) |
| Suggerimenti | Un sistema di una riga, con stato "mostrato" salvato, che si rilegge nella pagina d'aiuto |
| Pagina | Segnaposto bianchi con categoria, la riga *Savage* già scritta |
| Combattimento | Fase 1 dell'hodag con *Horn gore* e *Spine sweep*; bagliore bianco più lungo alla prima parata; Resolve a zero raggiungibile in fase 1 con le tre righe |
| Sconfitta | Fuga dell'hodag, riga sulla pagina, ripresa al fuoco, offerta "pagine a matita" |
| Preset | Schermata unica al primo avvio |
| Misure | Cronometro per i 15 minuti e i cinque eventi della tabella §7 |

## 9. Rischi

| Rischio | Misura |
| --- | --- |
| Il quarto d'ora è più lungo di 15 minuti | Tagliare la scena 1.1 e la lettura sulla strada, non le tre tracce |
| Il giocatore ignora le tre righe e non vede legame con la lotta | Il suono e il gesto dell'hodag restano leggibili anche senza le righe; con le righe il combattimento è più corto |
| Troppi suggerimenti | Massimo sette in tutto, uno per verbo; il secondo ripasso è la pagina d'aiuto |
| Dipendenza dall'indizio 3 | Marcato opzionale |
| Differenza con il livello scritto | Concordare con Level design: questo file è una proposta |
