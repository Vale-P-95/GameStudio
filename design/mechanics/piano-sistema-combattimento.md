# Piano: il sistema di combattimento

22 dicembre 2026 · **Proposta** (P-10): le aggiunte del §4 e le scelte del §11 aspettano Valerio.

Questo piano non riscrive il combattimento. Le regole di base restano in [meccaniche-di-gioco.md](meccaniche-di-gioco.md) §3, i numeri dei boss in [boss-non-letali.md](boss-non-letali.md), le mosse delle creature nei file `incontri-*`. Qui c'è cosa manca, cosa si prende da altri giochi, e in che ordine si costruisce.

Skill usate: `design-action-combat`, `analisi-giochi-riferimento`.

## In breve

- **La base è buona e in gran parte già nel gioco.** Schivata, parata, guardia, combo, contrattacco, colpo della pagina, fionda, Resolve, postura e parti funzionano nel codice.
- **Manca profondità in attacco e leggibilità nei casi difficili:** agganciare una parte, attacchi fuori schermo, più creature insieme, dislivelli, opzioni di aiuto.
- **L'idea che rende nostro il combattimento:** ogni scontro è *leggere, rispondere, scrivere*. La novità principale è la **sottolineatura** (§4, A1): la conoscenza apre i colpi forti, e il colpo forte scrive la pagina.
- **Ordine:** prima leggibilità (nessun credito), poi profondità, poi gruppi e quota, infine le famiglie di armi.

## 1. Cosa c'è già

| Sistema | Disegnato | Nel codice (`main`, 22/12) |
| --- | --- | --- |
| Attacco leggero in combo, pesante caricato, in corsa, in aria, spazzata dopo schivata | sì | sì (asta e lama) |
| Contrattacco, schivata perfetta (1 s di danno extra), colpo della pagina | sì | sì |
| Passo schivata col lock-on, capriola senza, parata 0,2 s, guardia | sì | sì |
| Fionda (tiro rapido, mirato, interrompe le cariche) | sì | sì |
| Resolve, postura senza barra, fasi a fine attacco, segnali bianco e rosso, suono prima del colpo | sì | sì |
| Parti rompibili che scrivono righe | sì | sì |
| Flusso (parata +25, schivata perfetta +15, colpo +4) | sì | sì, speso solo dal Passage |
| **Lock-on sulle singole parti** | sì (§3) | **no**: si aggancia solo la creatura |
| **Indicatore degli attacchi fuori schermo** (I-98) | sì (§8) | **no** |
| **Cursori "pagine a matita"** per parata, schivata, postura, danni, velocità (I-102) | sì (§8) | **no**: ci sono solo scossa, fermo immagine, lampi, camera |
| Regole per più creature insieme | no | no |
| Regole per i dislivelli | no | no |
| Due abilità attive dell'albero (D-057) | sì, nel piano inventario | no, e **mancano i tasti** |

## 2. Cosa rischia oggi

1. **Attacco piatto.** Contro un boss la risposta migliore è quasi sempre il colpo pesante nel recupero ([boss-non-letali.md](boss-non-letali.md) §4). Le altre mosse contano poco.
2. **Lo studio tocca poco il corpo a corpo.** Le righe accorciano lo scontro con le azioni del racconto, ma i colpi restano gli stessi.
3. **Le nidiate di contorno** (D-055) porteranno gruppi: senza regole, tre creature attaccano insieme.
4. **Gli ambienti su più livelli** (in lavorazione) creano posti sicuri da cui colpire senza rischio.

## 3. Cosa prendiamo dai giochi del genere

Si prende il principio, mai nomi, forme o schermate.

| Gioco | Cosa funziona | Cosa prendiamo | Cosa lasciamo |
| --- | --- | --- | --- |
| **Sekiro** ([guida ufficiale](https://support.activision.com/ko/sekiro/articles/sekiro-shadows-die-twice-game-mechanics)) | La parata rompe la postura: difendersi è attaccare | Già nostro: la parata pesa sulla postura. Aggiungiamo la postura che **si vede sul corpo** | Parata obbligatoria, duello di lame |
| **Monster Hunter Wilds** ([guida alle ferite](https://mobalytics.gg/mhw/guides/wounds-explained)) | Colpire più volte una parte apre una ferita, che un colpo speciale sfrutta | A1, sottolineatura: si apre con i colpi **e con quello che sai**, e scrive la pagina | Ferite, sangue, materiali staccati, modalità di mira |
| **Elden Ring** ([critiche](https://www.gamedeveloper.com/game-platforms/the-cracks-in-elden-ring-s-combat-design)) | Contrattacco dopo la guardia; saltare una spazzata | B1, salto sui colpi bassi. Le critiche diventano regole: combo corte, niente inseguimento a metà colpo, niente IA che legge i tasti | Attacchi ritardati per ingannare, evocazioni |
| **Ghost of Tsushima e Yotei** ([sviluppatori](https://blog.playstation.com/2022/10/04/game-developers-explain-what-makes-god-of-war-2018s-combat-tick/), [disarmo](https://gamingbolt.com/ghost-of-yotei-lets-you-disarm-enemies-and-swap-weapons-on-the-fly)) | Un lampo di colore dice subito la risposta; l'arma si sceglie contro il nemico | Già nostro (bianco e rosso, più forma e suono). La pagina suggerisce l'arma (I-60) | Pose, duelli a inizio scontro, disarmo |
| **God of War** (stessa fonte) | Camera e impatto curati perché si capisca tutto | B4, camera per taglia e indicatore fuori schermo | Spalla stretta, combo lunghe da circo |
| **The Witcher 3** ([analisi](https://gamedesignskills.com/game-design/witcher-3-combat/)) | Bestiario e preparazione fanno sentire cacciatori | Già nostro, ma con la lezione opposta: là si vince anche premendo a caso. La conoscenza deve cambiare il corpo a corpo (A1) | Pozioni con tossicità, segni magici |
| **Hollow Knight: Silksong** ([critiche](https://www.techradar.com/gaming/hollow-knight-silksong-has-barely-been-out-for-a-day-and-players-are-already-complaining-about-its-difficulty-level-i-feel-like-theyre-really-overusing-double-damage)) | Strumenti che cambiano lo scontro; la critica è il danno doppio troppo presto | Tetto già fissato: nessun colpo oltre il 30% della vita | Danno doppio diffuso |
| **Clair Obscur** ([accessibilità](https://www.pcgamer.com/games/rpg/i-couldnt-have-played-clair-obscur-without-its-accessibility-settings-and-now-it-might-be-my-goty)) | La parata appaga; le opzioni la rendono giocabile a tutti | La parata resta facoltativa e le finestre si allargano (B3) | Combattimento a turni |
| **Shadow of the Colossus, Dragon's Dogma 2** | Il corpo grande come luogo | Solo una fase di Tarantasio, in futuro (I-09) | Scalata per ogni boss |
| **Giochi d'azione a gruppi** ([gettoni d'attacco](https://www.strayspark.studio/blog/attack-token-system-ue5-group-combat-that-feels-fair)) | Un permesso limitato decide chi può attaccare | B5 | |

Rischio di somiglianza: medio per A1 (Monster Hunter), basso per il resto, che è pratica comune del genere.

## 4. Il sistema proposto

### Il ciclo di uno scontro

1. **Leggere.** Segnale della creatura, stato del corpo, righe della pagina.
2. **Rispondere.** Spostarsi, saltare, parare, interrompere, oppure un'azione del racconto.
3. **Scrivere.** Il colpo giusto nel punto giusto abbassa la Resolve e aggiunge una riga.

Il pilastro resta: combattere è una via, spesso la peggiore.

### Resta com'è

Comandi base, stamina (con 15 il passo e 20 la capriola), finestre di parata 0,2 s e schivata 0,2-0,25 s, contrattacco 0,5 s, finestra di schivata perfetta 1 s, leggeri annullabili e pesanti impegnati, formula di 2 s, tre bende, difesa a rapporto, moltiplicatori per tipo di pelle.

### Si aggiunge

**A1. La sottolineatura** (I-134). La parte che colpisci si carica d'inchiostro e si **sottolinea in oro**.

| Regola | Valore di partenza |
| --- | --- |
| Colpi per sottolineare una parte | 3; **2 se la riga di quella parte è già scritta** |
| Quante insieme | una |
| Quanto dura | 8 s |
| Come si sfrutta | colpo pesante o sasso mirato sulla parte |
| Effetto | postura ×2,5, e se la riga manca si scrive |

Nessuna ferita e nessun numero in più: una linea d'oro sul modello e un suono di pennino. Il pesante diventa una scelta di dove, non solo di quando.

**A2. La postura si legge sul corpo** (I-135). Tre stati senza barra: ferma, **incrinata** sotto metà (respiro forte, testa bassa, suono), a terra. Il giocatore sa quando insistere. Si fa con parametri sull'animazione e sul suono esistenti.

**B1. Il colpo basso si salta** (I-136). Alcune spazzate hanno il segnale rosso con una **linea a terra** e un suono grave. Si saltano, e il colpo in aria dopo il salto è la punizione. La schivata funziona lo stesso, con meno premio. Il salto e l'attacco in aria esistono già.

**B2. Flusso e abilità attive.** Il Flusso paga il Passage e le due attive dell'albero. Tasti proposti: tocco di X/F = Passage (come ora); **X/F tenuto più R1 o R2** (clic sinistro o destro) = attiva 1 o 2. Senza Flusso resta la regola attuale: si paga con la vita, solo per il Passage.

**B3. Pagine a matita.** I quattro cursori già disegnati entrano in `AccessibilitySettings`. La parata non è mai obbligatoria: ogni attacco si può anche evitare.

**B4. Vedere tutto.** Lock-on che passa tra le parti con lo stick destro, parte sottolineata inclusa; distanza della camera secondo la taglia; arco sul bordo dello schermo per gli attacchi fuori inquadratura, con colore e forma del segnale. La camera per Ḫumbaba più grande è della sessione animazioni e controlli: qui si aggiunge solo la regola per taglia.

**B5. Gruppi equi** (I-137).

- Un solo attacco impegnato alla volta su Wren nelle terre 1-3, due dalla quarta. Chi aspetta gira, si avvicina o fa versi.
- Chi è fuori schermo ha 0,25 s di preavviso in più, indicatore e suono.
- Il permesso si restituisce sempre: fine attacco, interruzione, barcollo, resa.
- Nelle nidiate, ogni piccolo cede con 3-4 colpi e scappa, non muore. Un'azione del racconto calma tutto il gruppo.

**B6. La quota** (I-138).

- **Nessun posto sicuro.** Ogni creatura ha una risposta verticale (salto, lancio, scrollone). Se Wren resta irraggiungibile per 6 s, la creatura si sfila e recupera Resolve al 5% al secondo.
- Attacco in aria da almeno 1,5 m: postura ×1,5.
- Ogni mossa dichiara la sua altezza: una spazzata bassa non colpisce chi è su un gradino.
- Nelle arene dei boss i dislivelli stanno tra 0,5 e 2 m, senza cadute che feriscono.

### Si cambia

Solo una riga di documento: la tabella delle difese diceva "schivata 20 stamina, 0,25 s"; il gioco e il bilancio usano 15 e 0,2 s per il passo, 20 e 0,25 s per la capriola.

### Si scarta

Barra di postura, numeri di danno di default, rallentatore alla schivata (I-48), armi che si consumano, colpi di grazia, evocazioni, difficoltà a livelli, attacchi ritardati apposta per ingannare.

## 5. La grammatica delle creature

Ogni mossa nuova dichiara nel file dell'incontro: segnale (bianco, rosso, rosso basso), suono, momento di impegno, finestra di punizione, altezza, mosse che possono seguirla.

| Regola | Valore |
| --- | --- |
| Preavviso minimo | 0,45 s (0,7 s la prima volta che si vede una mossa nella prima terra) |
| Combo di una creatura | massimo 3 mosse, poi una pausa punibile |
| La creatura smette di mirare | al 60% del preavviso (già così) |
| L'IA legge i tasti premuti | mai; reagisce a posizione e azioni visibili |
| Danno massimo di un colpo | 30% della vita |

Ogni terra aggiunge una domanda sola: Stillmere la lettura e il terreno, Cedar Deep i turni dei fuochi e il racconto, poi salto, quota, gruppi e armi nuove, una per volta (I-56, I-89). L'assegnazione alle terre 3-7 si fissa con i livelli.

## 6. Animazioni e crediti

| Fase | Cosa serve | Crediti Higgsfield |
| --- | --- | --- |
| 1 e 3 | niente di nuovo: codice, camera, interfaccia | 0 |
| 2 | salto sul colpo basso e attive dell'albero riusano le clip che ci sono (salto, affondo, giro, colpo a terra, schivate, uso oggetto) | 0 |
| 2, facoltative | rimbalzo della parata, guardia spezzata, "imitare il verso" | circa 24 (8 per clip) |
| 4, lama completa | circa 4 clip oltre a quelle già fatte | circa 32 |
| 4, attrezzi doppi, maglio, correggiato, uncino | fino a 6 clip ciascuna | fino a 192 |
| 4, balestra | 2 clip | circa 16 |

Totale massimo: circa 264 crediti, quasi tutti nella fase 4. Ogni lotto si stima e si approva prima. Dove la libreria non ha il gesto si usano pose chiave via script, a zero crediti (già fatto per la fionda). Le reazioni delle creature (incrinata, salto, sfilarsi) non sono stimate: le decide la sessione creature modello per modello.

## 7. Ordine di lavoro

| Fase | Cosa | Finita quando |
| --- | --- | --- |
| **0. Prova** | 10 minuti di Valerio contro hodag e Tarantasio (I-46), con conteggio di colpi presi e parate riuscite | sappiamo cosa dà fastidio; i numeri si ritoccano prima di aggiungere |
| **1. Leggibilità** | B3, B4, A2 | si aggancia una parte; un attacco alle spalle si vede; i cursori cambiano le finestre |
| **2. Profondità** | A1, B1, B2 (con l'albero) | con la riga giusta Tarantasio dura almeno il 30% in meno; in prova il pesante non è l'unica punizione usata |
| **3. Gruppi e quota** | B5, B6 | test automatici: mai più attacchi del permesso; nessun punto di arena irraggiungibile |
| **4. Famiglie** | una famiglia per terra, con la sua clip e il suo ritmo (I-07) | la famiglia nuova risolve un problema che le altre risolvono peggio |

Il codice è della sessione prototipo, le clip di Wren della sessione animazioni, i tasti e la ruota della sessione interfaccia.

## 8. Come si verifica

- **Test automatici** per ogni regola: soglie della sottolineatura (2 e 3 colpi, scadenza), permessi di attacco, ritiro per irraggiungibilità, altezze delle mosse, cursori ai due estremi.
- **Script di bilancio** (`tools/balance/check_boss_budget.py`, `check_encounters.py`): la sottolineatura entra nel modello; creature comuni 1-3 minuti, boss rapporto reale/teorico tra 25% e 60%.
- **In gioco**, a distanza di camera normale: screenshot di ogni segnale e della linea d'oro in `production/qa/evidence/`.
- **Playtest**: in 10 minuti il giocatore capisce senza spiegazioni parata, salto e sottolineatura.

## 9. Rischi

| Rischio | Contromisura |
| --- | --- |
| La sottolineatura somiglia alle ferite di Monster Hunter | si apre con la conoscenza e scrive la pagina; niente mira speciale né ferite |
| Troppe cose da leggere a schermo | una sola linea d'oro, nessuna barra in più |
| Tre segnali confondono | il salto arriva dopo Stillmere, con forma e suono diversi |
| La quota rompe l'IA | fase 3 solo dopo il piano dei livelli, con test per ogni arena |
| Troppo lavoro per uno sviluppatore | le fasi 1-3 non richiedono asset obbligatori; la 4 si taglia famiglia per famiglia |

## 10. Impatto sulle altre sessioni

- **Prototipo:** fasi 1-3; `AccessibilitySettings`, `LockOn`, gettoni, altezze.
- **Animazioni e controlli:** tasti delle attive, camera per taglia, eventuali clip.
- **Livelli:** regole della quota (B6) per le arene.
- **Inventario e abilità:** le due attive si usano con X/F più R1/R2.
- **Creature:** parti agganciabili e stato "incrinata" sui modelli.

## 11. Scelte per Valerio

1. **Approvi la sottolineatura (A1)?** Consiglio: sì, è la cosa che più lega combattimento e Bestiario.
2. **Il colpo basso da saltare (B1)?** Consiglio: sì, dalla seconda terra.
3. **Il resto (A2, B2-B6)** completa regole già approvate o già disegnate: procede con l'approvazione del piano.
