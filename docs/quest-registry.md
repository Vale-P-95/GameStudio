# Quest Registry

Registro delle missioni, nel formato della skill `quest-narrative-coherence`. La tabella in cui sta una missione è il suo stato. Tutte le missioni sono per ora **bozze** (Planned): il dettaglio è in [design/narrative/missioni.md](../design/narrative/missioni.md), da cui questo file è generato. Per M-00, M-01, M-02 e M-04 esiste la sceneggiatura in inglese della prima versione giocabile: [vertical-slice-script.md](../design/narrative/vertical-slice-script.md). In quella versione M-03 è rimandata. Per M-05, M-06 e M-07 la sceneggiatura in inglese è nei file `design/narrative/act2-*-script.md`. Per M-08, M-09, M-10, M-11, M-12, M-13 e F-03 è nei file `design/narrative/act3-*-script.md`.

**Nota sulla prima versione giocabile.** Il prerequisito di M-04 nel gioco completo è M-03. Nella prima versione giocabile M-03 non c'è: lì M-04 si apre dopo M-02.

## Active Quests

| Quest ID | Name | Type | Quest Giver NPC | Primary Location | Factions Affected | Rewards Summary | Prerequisites | Story Arc |
|----------|------|------|-----------------|------------------|-------------------|-----------------|---------------|-----------|

## Completed Quests

| Quest ID | Name | Type | Quest Giver NPC | Primary Location | Factions Affected | Rewards Summary | Prerequisites | Story Arc |
|----------|------|------|-----------------|------------------|-------------------|-----------------|---------------|-----------|

## Planned Quests

| Quest ID | Name | Type | Quest Giver NPC | Primary Location | Factions Affected | Rewards Summary | Prerequisites | Story Arc |
|----------|------|------|-----------------|------------------|-------------------|-----------------|---------------|-----------|
| M-00 | L’ultima notte | main | Master Bren | L'Archivio | Nessuna | Il Bestiario vuoto | Nessuno | La storia del Bestiario |
| M-01 | Il primo nome sulla pagina | main | Barcaioli di Stillmere | Stillmere | Nessuna | Passage dell’hodag | M-00 | La storia del Bestiario |
| M-02 | Sai di libro | main | L’uomo selvatico | Stillmere | Nessuna | Passage del kappa, tecniche di tracciamento | M-01 | La storia del Bestiario |
| M-03 | La guardia che non dorme | main | Lady Ilda | Stillmere | Signori delle terre, Ufficio del Correttore | Prima scorta di inchiostro vivo | M-02 | La storia del Bestiario |
| M-04 | Il drago del lago | main | Lady Ilda | Stillmere | Signori delle terre, Ufficio del Correttore | Passage di Tarantasio, tre piume del Simurgh | M-03 | La storia del Bestiario |
| M-05 | Il guardiano dei cedri | main | Lord Halvard Fell | Cedar Deep | Signori delle terre, Gli Unbound | Passage di Ḫumbaba, appunti | M-04 | La storia del Bestiario |
| M-06 | Il ventre della pianura | main | Capifamiglia delle Piane | Le Hollow Plains | Signori delle terre | Passage di Khodumodumo | M-04 | La storia del Bestiario |
| M-07 | Otto porte, otto tini | main | Old Tam e Old Edda | Le Eight Vales | Signori delle terre | La lama trovata nella coda, Passage del serpente | M-04 | La storia del Bestiario |
| M-08 | La brutta copia | main | Il Simurgh | Pulpwater Mill | Vecchi archivisti | Riscrivere. La scheda del personaggio si rivela | Due tra M-05, M-06, M-07 | La storia del Bestiario |
| M-09 | Le prime righe | main | Pim | Stillmere | Signori delle terre | Forma piena del Passage di Tarantasio | M-08 | La storia del Bestiario |
| M-10 | La luna inghiottita | main | Capi delle due rive | I Narrows | Gli Unbound, Signori delle terre | Passage del Bakunawa | M-09 | La storia del Bestiario |
| M-11 | Tracce sul ghiaccio | main | Cacciatori del Floe | Il Floe | Ufficio del Correttore | Passage dell’akhlut, righe tagliate da Calla | M-10 | La storia del Bestiario |
| M-12 | Alle porte di Scrivenhold | main | Tessel, oppure Master Bren | Scrivenhold | Ufficio del Correttore, Gli Unbound | Passage del nue | M-11, M-05, M-06, M-07 | La storia del Bestiario |
| M-13 | La prima pagina e l’ultima riga | main | Nessuno | Scrivenhold | Tutte | Il finale | M-12 | La storia del Bestiario |
| F-01 | L’elenco aggiornato | faction | Calla | Stillmere | Ufficio del Correttore | Fiducia di Calla, oppure del Correttore | M-04 | L'ufficio del Correttore |
| F-02 | Un taglio pulito | faction | Tessel | Terre dell'atto II | Gli Unbound | Fiducia di Tessel, un rifugio in più | Una tra M-05, M-06, M-07 | Gli Unbound |
| F-03 | Chi tiene il filo | faction | Tessel | I Narrows | Gli Unbound | Decide chi legge la pagina nel finale | M-10 iniziata, F-02 | Gli Unbound |
| F-04 | Ciò che torna | faction | Tessel | La terza terra dell'atto II | Gli Unbound | Il dubbio di Tessel | F-02, M-09 | Gli Unbound |
| F-05 | Pagine nulle | faction | Calla | Stillmere | Ufficio del Correttore | Calla ha sentito un racconto intero | F-01, M-08 | L'ufficio del Correttore |
| F-07 | Il conto | faction | Lady Ilda | Stillmere, poi le terre già chiuse | Signori delle terre, Ufficio del Correttore | Quali signori rifiutano il conto | M-09 | I signori delle terre |
| S-AQ1 | La sorella di Pim | chain | Pim | Stillmere | Nessuna | Appunti sulla rusalka, la versione della nonna per M-09 | M-03 | La famiglia di Pim |
| S-AQ2 | Il nome dell’anguana | side | Le lavandaie | Stillmere | Nessuna | Passage di esplorazione, oppure appunti e un’alleata | M-02 | Nessuno |
| S-AQ3 | Latte e segreti | side | I pastori | Stillmere | Nessuna | Tracciamento migliorato | M-02 | L'uomo selvatico |
| S-BO1 | Lacrime nel sacco | discovery | Un cacciatore | Cedar Deep | Nessuna | Appunti | M-05 iniziata | Nessuno |
| S-BO2 | L’offerta al leshy | side | La moglie di un boscaiolo | Cedar Deep | Nessuna | Passage del leshy | M-05 iniziata | Nessuno |
| S-BO3 | La perla della volpe | side | Un mercante ingannato | Cedar Deep | Nessuna | Appunti, un oggetto del mestiere | M-05 iniziata | Nessuno |
| S-PI1 | Il corno che giudica | side | Due famiglie in lite | Le Hollow Plains | Signori delle terre | Appunti, fiducia dei capifamiglia | M-06 iniziata | Nessuno |
| S-PI2 | Lo specchio e la donnola | side | Un contadino | Le Hollow Plains | Nessuna | Passage del basilisco | M-06 iniziata | Nessuno |
| S-VA1 | La prova del tengu | chain | Un tengu | Le Eight Vales | Nessuna | Tecniche di lama | M-07 iniziata | Nessuno |
| S-VA2 | Le case nella roccia | discovery | Un messo della Cancelleria | Le Eight Vales | Ufficio del Correttore | Favore della Cancelleria, oppure appunti | M-07 iniziata | Nessuno |
| S-ST1 | La pelle nascosta | side | Una donna del porto | I Narrows | Nessuna | Passage della selkie | M-10 iniziata | Nessuno |
| S-ST2 | Costruito in una notte | timed | Un vecchio pescatore | I Narrows | Nessuna | Aiuto dei menehune per M-10 | M-10 iniziata | Nessuno |
| S-PP1 | Le lanterne perdute | discovery | Nessuno (si trova) | Torbiera ovest di Stillmere, carro rotto | Nessuna | Appunti sulle fate | M-01 | Nessuno |
| S-PP2 | Il pane sulla pietra | side | Nessuno (si trova) | Casa del telaio, Villaggio Vuoto | Nessuna | Appunti sul domovoj | M-06 | Nessuno |
| S-PP3 | Tre colpi nello scafo | discovery | Nessuno (si sente) | I Narrows, barca in secca | Nessuna | Appunti sul klabautermann | M-10 iniziata | Nessuno |
| S-PP4 | Tre tacche | side | Nessuno (si trova) | Cedar Deep, radura dei ceppi | Nessuna | Appunti sulle erbe | M-05 iniziata | Nessuno |
| S-BA1 | La risata nel vento | escort | Un cacciatore | Il Floe | Nessuna | Passage del mahaha | M-11 iniziata | Nessuno |
| S-BA2 | Più furbo dello stallo | side | Una famiglia assediata | Il Floe | Nessuna | Appunti, un oggetto del mestiere | M-11 iniziata | Nessuno |
| S-CA1 | Monete nel vicolo | discovery | Nessuno: si trova | Scrivenhold | Nessuna | La via dei cunicoli per M-12 | Arrivo a Scrivenhold | Nessuno |
| S-CA2 | I sogni di un copista | side | Calla | Il Floe | Ufficio del Correttore | Fiducia di Calla | M-11 iniziata, F-01 | L'ufficio del Correttore |
| S-X1 | Il primo testimone | discovery | Nessuno: si trova | Tutte le terre, vicino alle sorgenti | Nessuna | Una riga che nessun altro ha, per ogni terra | M-01 | Le sorgenti |

## Economy Impact Log

Nessuna moneta è ancora prevista: le ricompense sono Passage, inchiostro vivo, appunti e oggetti del mestiere. Il livello del giocatore non è ancora definito.

| Quest ID | Currency Given | Items Given | Estimated Player Level |
|----------|----------------|-------------|------------------------|
| M-00 | Nessuna | Il Bestiario vuoto | Da definire |
| M-01 | Nessuna | Passage dell’hodag | Da definire |
| M-02 | Nessuna | Passage del kappa, tecniche di tracciamento | Da definire |
| M-03 | Nessuna | Prima scorta di inchiostro vivo | Da definire |
| M-04 | Nessuna | Passage di Tarantasio, tre piume del Simurgh | Da definire |
| M-05 | Nessuna | Passage di Ḫumbaba, appunti | Da definire |
| M-06 | Nessuna | Passage di Khodumodumo | Da definire |
| M-07 | Nessuna | La lama trovata nella coda, Passage del serpente | Da definire |
| M-08 | Nessuna | Riscrivere. La scheda del personaggio si rivela | Da definire |
| M-09 | Nessuna | Forma piena del Passage di Tarantasio | Da definire |
| M-10 | Nessuna | Passage del Bakunawa | Da definire |
| M-11 | Nessuna | Passage dell’akhlut, righe tagliate da Calla | Da definire |
| M-12 | Nessuna | Passage del nue | Da definire |
| M-13 | Nessuna | Il finale | Da definire |
| F-01 | Nessuna | Fiducia di Calla, oppure del Correttore | Da definire |
| F-02 | Nessuna | Fiducia di Tessel, un rifugio in più | Da definire |
| F-03 | Nessuna | Decide chi legge la pagina nel finale | Da definire |
| F-04 | Nessuna | Il dubbio di Tessel | Da definire |
| F-05 | Nessuna | Calla ha sentito un racconto intero | Da definire |
| F-07 | Nessuna | Quali signori rifiutano il conto | Da definire |
| S-AQ1 | Nessuna | Appunti sulla rusalka, la versione della nonna per M-09 | Da definire |
| S-AQ2 | Nessuna | Passage di esplorazione, oppure appunti e un’alleata | Da definire |
| S-AQ3 | Nessuna | Tracciamento migliorato | Da definire |
| S-BO1 | Nessuna | Appunti | Da definire |
| S-BO2 | Nessuna | Passage del leshy | Da definire |
| S-BO3 | Nessuna | Appunti, un oggetto del mestiere | Da definire |
| S-PI1 | Nessuna | Appunti, fiducia dei capifamiglia | Da definire |
| S-PI2 | Nessuna | Passage del basilisco | Da definire |
| S-VA1 | Nessuna | Tecniche di lama | Da definire |
| S-VA2 | Nessuna | Favore della Cancelleria, oppure appunti | Da definire |
| S-ST1 | Nessuna | Passage della selkie | Da definire |
| S-ST2 | Nessuna | Aiuto dei menehune per M-10 | Da definire |
| S-PP1 | Nessuna | Appunti sulle fate | Da definire |
| S-PP2 | 0 | Nessuno (solo appunti) | metà atto 2 |
| S-PP3 | 0 | Nessuno (solo appunti) | atto 3 |
| S-PP4 | 0 | Nessuno (solo appunti) | inizio atto 2 |
| S-BA1 | Nessuna | Passage del mahaha | Da definire |
| S-BA2 | Nessuna | Appunti, un oggetto del mestiere | Da definire |
| S-CA1 | Nessuna | La via dei cunicoli per M-12 | Da definire |
| S-CA2 | Nessuna | Fiducia di Calla | Da definire |
| S-X1 | Nessuna | Una riga che nessun altro ha, per ogni terra | Da definire |

## Story Arcs

| Arc | Theme | Quests |
|-----|-------|--------|
| La storia del Bestiario | Chi è il protagonista e cosa farà del libro | M-00 a M-13 |
| Gli Unbound | Liberare è abbastanza? | F-02, F-04, F-03 |
| L'ufficio del Correttore | Chi esegue può scegliere | F-01, F-05, S-CA2, M-11 |
| I signori delle terre | La sicurezza comprata si paga | M-03, M-05, M-06, M-07, F-07, M-12 |
| Le sorgenti | Il racconto prima che qualcuno lo accorciasse | S-X1 |
| La famiglia di Pim | Imparare il racconto intero da chi non sa leggere | S-AQ1, M-09 |
| L'uomo selvatico | Rispetto prima della caccia | M-02, S-AQ3, M-04, M-09 |
