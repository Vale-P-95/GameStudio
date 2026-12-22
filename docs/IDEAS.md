# Registro idee e ispirazioni

20 dicembre 2026 · Copia del documento Claude: https://claude.ai/artifact/6LpxMuSaLvnRbPwQUnjF17 · Documento vivo: aggiornalo con una PR.

## Come si usa questo registro

Questo è il registro vivo degli spunti che il gioco può trarre da giochi già usciti: ogni riga è un'idea nostra, non una copia, con la fonte che l'ha ispirata. Le sessioni lo leggono prima di lavorare sulla loro area e aggiornano lo stato con una PR su `docs/IDEAS.md`.

- **Stato**: *proposta* (consiglio non ancora deciso), *accettata* (Valerio o la sessione competente la adotta), *scartata* (con il motivo).
- **Priorità**: Alta = serve al vertical slice o riduce lo scope; Media = utile nel gioco completo; Bassa = da riprendere se resta tempo.
- **Regola anti-copia**: si prende il principio, mai il nome, il design di una creatura, l'interfaccia o la meccanica firma. Ogni riga dice come la rendiamo nostra, coerente con i quattro pilastri di `design/mechanics/meccaniche-di-gioco.md` (conoscere prima di cacciare, la pagina è il gioco, ogni creatura ha la sua via, piccolo denso fatto a mano).
- **Limite**: le schede sui giochi vengono dalla conoscenza del modello, non da fonti consultate online. Prima di citare un dato (numero, data, brevetto) in un documento pubblico va verificato.
- **Conflitti**: se un'idea contraddice un documento approvato in `design/` o `docs/`, vince il documento; segnala il conflitto nella riga, non cambiare il documento.

## Registro delle idee

| ID | Idea | Fonte | Come la adattiamo | Destinataria | Priorità | Stato |
| --- | --- | --- | --- | --- | --- | --- |
| I-01 | Una riga della pagina si sblocca collegando due appunti, non uccidendo la creatura | Outer Wilds (ship log), Return of the Obra Dinn | Lo stato Studied chiede di unire due appunti del taccuino (es. "teme il fumo" + "vive nel bosco tagliato") per scrivere la riga. Il giocatore deduce, il libro conferma | Meccaniche e sistemi, UI/UX | Alta | accettata (una via tra più: vedi I-34 e I-35) |
| I-02 | Mappa degli appunti come fili d'oro tra pagine | Outer Wilds, Witcher 3 (bestiario) | Nel Bestiario una vista a fili mostra quali appunti sono collegati e quali righe mancano. Riusa l'inchiostro vivo come unico elemento emissivo | UI/UX, Arte | Media | proposta |
| I-03 | Il progresso è conoscenza: porte che si aprono solo sapendo una cosa | Outer Wilds, Tunic | Alcuni luoghi di ogni terra si raggiungono solo con un appunto giusto (una frase udita, un segno letto), non con un livello. Coerente con "niente livelli" | Level design, Meccaniche | Alta | accettata |
| I-04 | Frammenti di pagina trovati nel mondo, con testo che si capisce a poco a poco | Tunic (pagine del manuale) | Pagine strappate del Bestiario sparse nelle terre: all'inizio solo le righe As found, poi si completano. Il testo è nostro e già in lingua, non un alfabeto inventato | Narrativa, Level design | Media | proposta |
| I-05 | Le armi sono pezzi con regole (tag), non oggetti unici | Zelda TotK (Fuse), Monster Hunter | Ogni pezzo ha 2-3 tag (affilato, flessibile, caldo) e il banco applica regole fisse. Le combinazioni emergono senza asset nuovi. Si usano i nostri termini (innesto, banco), mai "fondere" | Meccaniche, Combattimento | Alta | accettata (meccaniche, sezione 3: tag fisici su pezzi e innesti) |
| I-06 | Niente armi che si rompono a caso; usura leggibile e riparabile al banco | Zelda BotW (durabilità divisiva) | L'usura si vede sul pezzo e si ripara al rifugio. Mai perdita improvvisa in un momento chiave | Meccaniche | Alta | scartata: il documento delle meccaniche esclude l'usura delle armi, che diventerebbe una corvée; si riapre solo se Valerio la vuole |
| I-07 | Sei famiglie di armi, ognuna con un verbo e un ritmo suo | Monster Hunter | Ogni famiglia insegna un ritmo (pertica = distanza, ecc.), così i pezzi modulari non rendono tutte le armi uguali. Meglio 6 famiglie ben distinte che 14 simili | Combattimento | Alta | accettata (meccaniche, sezione 3: sei famiglie da mischia) |
| I-08 | Le creature si comportano tra loro: predatore e preda, litigi di territorio | Monster Hunter (ecologia), Dragon's Dogma | Nello Study il giocatore vede il kappa evitare l'hodag. È informazione per la caccia e costa solo regole d'IA, non asset | IA, Creature e bestiario | Alta | accettata |
| I-09 | Un solo momento "scalata" per Warden scelti, non per tutti | Shadow of the Colossus, Dragon's Dogma | Tarantasio ha una fase in cui il corpo è terreno. Gli altri Warden usano altro verbo. Evita il boss-con-arrampicata ripetuto | Combattimento | Media | proposta |
| I-10 | Il Warden si annuncia: lungo avvicinamento in silenzio e solo poi la musica | Shadow of the Colossus, Hollow Knight | L'arena si vede da lontano, il sonoro si abbassa, la musica parte al primo contatto. Costo basso, effetto alto | Level design, Audio | Alta | accettata per Stillmere: la costola e The Sink si vedono dalla strada, il sonoro cala negli ultimi 80 m, la musica parte al primo contatto (livello §4.3). Approvata da Valerio il 22/12/2026; al 22/12: in parte nel codice (la terra tace al verso della creatura; manca il calo di suono in avvicinamento) |
| I-11 | Un tema musicale per terra che la creatura "canta" sempre più intero quando la pagina si completa | Final Fantasy (leitmotiv), Hollow Knight | La stessa melodia a strati: pochi strumenti con Catalogued, tutti con Rewritten. Un compositore, poca musica | Audio | Alta | proposta |
| I-12 | L'addio come momento: una creatura benevola rientra nel libro con una scena breve | Spiritfarer, Ni no Kuni | Le benevole tornano con un gesto (un oggetto lasciato, una frase) e il fatto va nel registro. Poche animazioni, molta emozione | Narrativa | Alta | proposta |
| I-13 | Il mondo reagisce con piccole sostituzioni di oggetti e battute | Fable | Dopo ogni creatura il villaggio cambia con 3-5 props e una battuta nuova, scelte dal registro di fatti. Niente moralità visibile sul corpo | Narrativa, Level design | Alta | accettata per Stillmere, 3 props dopo hodag, kappa e Tarantasio (livello §3.1); narrativa sceglie le battute. Approvata da Valerio il 22/12/2026; al 22/12: nei documenti (livello di Stillmere), non trovata nel codice |
| I-14 | Un solo landmark verticale riconoscibile per terra, senza torri che rivelano la mappa | Zelda BotW | Ogni terra ha un punto alto che si vede da ovunque. Non svela la mappa: serve solo a orientarsi | Level design | Media | accettata: a Stillmere è la costola bianca del santuario (150, 128), nessuna torre-mappa |
| I-15 | La mappa si compra a pagine e mostra solo ciò di cui si ha un appunto | Hollow Knight (cartografo), Tunic | Un cartografo della Chancery vende fogli per zona; i luoghi appaiono solo se noti. Meno marker da gestire | Level design, UI/UX | Alta | accettata |
| I-16 | Studio con scadenza: ogni osservazione è un fatto, non un contatore | Pokémon Legends Arceus (da evitare), Witcher 3 | Niente compiti tipo "osserva 5 volte". Ogni appunto è un'osservazione diversa e dura al massimo 20 secondi | Meccaniche | Alta | accettata (meccaniche, sezioni 4 e 9) |
| I-17 | Il senso del cacciatore è la pagina che si scalda, non la vista evidenziata | The Witcher 3 (sensi del Witcher) | Niente colorazione di ogni traccia. Solo la pagina vuota che si scalda e un'opzione di evidenziazione per l'accessibilità | UI/UX, Accessibilità | Alta | accettata (meccaniche, sezioni 2 e 8: evidenziazione solo come opzione di accessibilità) |
| I-18 | Pose tenute (animazione "a scatti") come stile del libro | Ni no Kuni, Okami (stampa) | Le creature si animano su pose chiave tenute: sembra pagina illustrata e dimezza il lavoro d'animazione. Va provata sul Bonnacon | Arte, Technical art | Alta | scartata (Valerio, 20/12/2026) |
| I-19 | Contorno a inchiostro e carta, ma con riferimenti occidentali (incisione e miniatura) | Okami (sumi-e) | Okami è il rischio di somiglianza maggiore sul tratto: noi usiamo incisione, miniatura e bianco = mancante. Il pennello non entra | Arte | Media | accettata (Arte, 20/12/2026) |
| I-20 | La notte aggiunge pagine, non solo pericolo | Dragon's Dogma | Alcune creature compaiono solo di notte e solo con la luce d'inchiostro. Il ciclo giorno-notte diventa informazione, non difficoltà | Level design, Creature | Media | proposta, solo gioco completo (D-032 esclude il ciclo giorno-notte nello slice) |
| I-21 | Rifugio breve e sempre uguale, mai una base da gestire | Cult of the Lamb, Monster Hunter (hub) | La sosta serve a leggere, salvare e cambiare Passage in meno di due minuti. Niente gestione di risorse in background | Meccaniche, Produzione | Alta | accettata (meccaniche, sezione 8) |
| I-22 | Una sola regola d'ambiente per terra che cambia le creature | Zelda BotW/TotK (sistemi) | Una regola semplice per terra (nebbia, pioggia, secco) cambia comportamento e Passage. Poche regole, tutte leggibili | Meccaniche, IA | Media | proposta |
| I-23 | Opzioni di aiuto nel combattimento, presentate come "bozza" | Tunic, Hollow Knight (accessibilità) | Postura più lenta, finestre allargate, invulnerabilità opzionale. Il nome in gioco: pagine a matita | UI/UX, Accessibilità | Media | proposta |
| I-24 | Voce che suggerisce solo ciò che si è già scoperto | Dragon's Dogma (pawn), Witcher 3 | La lettura ad alta voce ripete gli appunti del giocatore come consiglio vago in combattimento. Non rivela nulla di nuovo | Narrativa, UI/UX | Bassa | proposta |
| I-25 | Calendario di scope: un solo biome pronto prima di aprirne un altro | Cult of the Lamb, Hollow Knight (team piccoli) | Ogni terra chiude con un criterio di "pronta" (creature, mappa, musica) prima della successiva. Cut list a ogni terra | Produzione | Alta | proposta |

### Seconda tornata (20/12/2026)

| ID | Idea | Fonte | Come la adattiamo | Destinataria | Priorità | Stato |
| --- | --- | --- | --- | --- | --- | --- |
| I-26 | Tracce fisiche che si muovono, al posto dei marker | Ghost of Tsushima (vento guida), Elden Ring (luce guida) | Un filo d'inchiostro nell'acqua o polvere di carta che scorre indica la direzione di una traccia. Nostro, non il vento: niente piume né foglie volanti | Level design, UI/UX | Media | accettata per Stillmere: un filo d'inchiostro nell'acqua segna la pista del cervo (livello §3.3). Approvata da Valerio il 22/12/2026; al 22/12: nei documenti (livello S08f), non trovata nel codice |
| I-27 | Lo schizzo sulla pagina si fa osservando, e la qualità dipende da cosa si è colto | Pokémon Snap (foto come studio) | Lo stato Sighted produce uno schizzo automatico dopo qualche secondo di osservazione; più comportamenti visti, più lo schizzo è ricco. Nessun minigioco di fotografia | Meccaniche, UI/UX | Media | accettata (meccaniche, sezione 2) |
| I-28 | I rifugi si vedono da lontano e fanno da ancora per orientarsi | Elden Ring (luoghi di grazia), Hollow Knight | Una luce d'inchiostro dorata segna ogni rifugio. Il giocatore non si perde e sa sempre dove riposare | Level design | Media | accettata: ogni rifugio R1-R4 ha una lanterna d'inchiostro dorata visibile da 80 m |
| I-29 | Ogni ritorno al rifugio porta almeno una battuta nuova | Hades (dialoghi reattivi) | Dal registro di fatti, battute brevi e riusabili (max 120 caratteri) in risposta all'ultima creatura risolta. Complementa I-13 | Narrativa | Alta | proposta |
| I-30 | Micro-richieste degli NPC pagate in appunti, non in oggetti | A Short Hike | Una commissione di due minuti dà un appunto udito, che alimenta la pagina. Fa sentire il mondo pieno senza nuove meccaniche | Narrativa, Level design | Media | proposta, rimandata a dopo lo slice (S-AQ3 è già la prova di questo tipo di richiesta) |
| I-31 | Le creature benevole parlano con suono e gesto, non con parole | Journey | Voce fatta di versi e canti, con una riga di testo del libro che li traduce. Meno testo da scrivere e tradurre | Audio, Narrativa | Alta | proposta |
| I-32 | Il libro conferma i collegamenti a blocchi | Return of the Obra Dinn | Il feedback arriva solo dopo tre collegamenti giusti, così non si indovina a tentativi. Vale per I-01 | Meccaniche | Media | accettata con modifica (solo pagine dei Warden; per le creature minori conferma immediata, perché hanno 3-5 righe) |
| I-33 | Fallire una caccia fa fuggire la creatura e lascia una riga nuova | Pyre, Hades | Perdere non ferma la storia: la creatura se ne va e il taccuino registra come. Meno frustrazione e meno ripetizioni | Meccaniche, Combattimento | Alta | accettata (meccaniche, sezione 8: la creatura fugge, recupera metà della Resolve persa e lascia una riga). Approvata da Valerio il 22/12/2026; al 22/12: nel codice (la creatura fugge) |
| I-34 | Il combattimento scrive sulla pagina: ogni scontro lascia righe | Monster Hunter (note del cacciatore), Horizon Zero Dawn (punti deboli) | Rompere una parte, parare un attacco preciso, usare il terreno o l'esca giusta annota una riga *vista in battaglia*. Così la pagina cresce anche per chi preferisce combattere. Richiesta di Valerio il 20/12/2026 | Meccaniche, Combattimento | Alta | accettata (meccaniche, sezione 4: righe viste in battaglia) |
| I-35 | Ogni riga ha almeno due vie per scriversi (osservare, battaglia, NPC, testi, luoghi) | Witcher 3, Outer Wilds | Il giocatore sceglie il suo stile: chi studia, chi combatte, chi parla. Rinforza il pilastro "ogni creatura ha la sua via". Richiesta di Valerio il 20/12/2026 | Meccaniche, UI/UX | Alta | accettata (meccaniche, sezione 4: quattro vie per riga) |

### Terza tornata: UI, audio, scope (20/12/2026)

Prima di adottare una riga di UI controlla la sezione HUD di `design/mechanics/meccaniche-di-gioco.md`, per non duplicare.

| ID | Idea | Fonte | Come la adattiamo | Destinataria | Priorità | Stato |
| --- | --- | --- | --- | --- | --- | --- |
| I-36 | HUD che compare solo quando serve | Zelda BotW, Ghost of Tsushima | Barre e Resolve solo in combattimento; in esplorazione schermo pulito, con la bussola a segni. Meno asset UI e più mondo visibile | UI/UX | Alta | accettata: già nelle meccaniche, sezione 8 (HUD che compare solo quando cambia o in combattimento) |
| I-37 | Segnalibro automatico: il Bestiario si apre dove eri | Tunic (manuale), Outer Wilds (ship log) | Riaprendo il libro si torna all'ultima pagina letta, con un tasto per saltare alla creatura più vicina. Evita la ricerca in 104 pagine | UI/UX | Media | accettata (meccaniche, sezione 8: schermata Bestiario) |
| I-38 | Le righe mancanti sono segnaposto che dicono dove guardare, non cosa fare | Outer Wilds (indizi con "?") | Sulla pagina una riga bianca mostra solo la categoria (abitudine, paura, luogo). Guida senza una lista di compiti | UI/UX, Meccaniche | Alta | accettata (meccaniche, sezione 4: righe mancanti come segnaposto di categoria) |
| I-39 | Il bianco "mancante" ha anche tratteggio e suono, non solo colore | The Last of Us Part II (accessibilità) | La pagina tagliata sul corpo usa una trama a righe e un suono di carta che si strappa, così si legge anche con daltonismo o poca vista | UI/UX, Arte, Audio | Alta | accettata per l'arte (20/12/2026); suono e UI da confermare |
| I-40 | Musica rada in esplorazione, con lunghi silenzi | Zelda BotW | Pochi brani brevi, che partono ogni tanto; il resto è il suono del mondo. Poca musica da produrre e più effetto dei temi di I-11 | Audio | Alta | proposta |
| I-41 | Una sola voce che legge il libro e commenta | Bastion (narratore reattivo) | La lettura ad alta voce delle pagine è un'unica voce, riusata anche per i commenti brevi. Un solo attore, nessun doppiaggio per creatura. Va controllato con I-31 | Audio, Narrativa | Alta | proposta |
| I-42 | Una libreria di versi per famiglia di creature, rimixata | Monster Hunter | Un set di versi per quadrupedi, serpenti, uccelli, variato di altezza e tempo, poi il dettaglio per le creature importanti | Audio | Media | proposta |
| I-43 | Ogni attacco pericoloso ha un suono prima del colpo | Sekiro, Elden Ring | Un segnale sonoro preciso prima dell'attacco, in più a quello visivo. Riduce il costo di animazioni di anticipo e aiuta l'accessibilità | Combattimento, Audio | Alta | accettata dalla sessione prototipo: suono segnaposto prima di ogni attacco del hodag, nel piano del moveset (PR C e D); il suono finale è della sessione audio. Approvata da Valerio il 22/12/2026; al 22/12: nel codice (suono d'avviso, segnaposto) |
| I-44 | Nel slice una sola parte rompibile per creatura | Monster Hunter | Una parte per creatura che, rompendosi, scrive una riga (vedi I-34). Il resto delle parti torna nel gioco completo | Combattimento | Alta | accettata e fatta: le spine del hodag (PR #66) scrivono la riga delle tracce |
| I-45 | Nel slice solo nuoto, rimandare il barchino se il livello lo consente | Principio di scope (A Short Hike, Cult of the Lamb) | Da verificare con Level design: se Stillmere non dipende dal barchino, si rimanda. Se serve, resta | Level design, Produzione | Media | accettata dal livello: Stillmere non dipende dal barchino (nessun punto del percorso critico lo richiede, tutto è raggiungibile a piedi o a nuoto). Barchino P2: si rimanda dopo lo slice; il viaggio rapido R1-R3 è una dissolvenza con i barcaioli, senza guida della barca. Le meccaniche lo danno come "Sì" nello slice: serve il loro assenso |
| I-46 | Il prototipo grigio deve divertire in 10 minuti prima di fare arte | Pratica generale di produzione | Un criterio scritto sul combattimento contro l'hodag di cubi: se dopo 10 minuti non è piacevole, si rivede prima di produrre asset | Produzione, Combattimento | Alta | accettata dalla sessione prototipo: prova di 10 minuti con Valerio dopo la PR D del moveset, prima degli asset di Wren |

### Quarta tornata: movimento e combattimento, incontri non letali, progressione (21/12/2026)

#### Movimento, attacco, difesa, oggetti

| ID | Idea | Fonte | Come la adattiamo | Destinataria | Priorità | Stato |
| --- | --- | --- | --- | --- | --- | --- |
| I-47 | Correre senza barra; un limite di presa solo sulle scalate lunghe | Shadow of the Colossus (presa), Zelda BotW (stamina da evitare) | Niente stamina per corsa e sprint. Solo le scalate lunghe hanno una presa che si consuma, così il movimento resta fluido e si prova meno | Prototipo, Level design | Media | accettata con modifica: sprint libero fuori dal combattimento e a stamina solo in combattimento; presa solo sulle scalate lunghe (meccaniche, tabella del movimento e Stamina) |
| I-48 | La schivata riuscita apre una finestra di colpo sulla parte segnalata, senza rallentare il tempo | Sekiro, Hollow Knight, Bayonetta (finestra dopo schivata) | Schivare all'ultimo istante dà 1 secondo di danno extra alla parte che la pagina indica. Non si usa il rallentatore, che è firma di Bayonetta | Prototipo, Combattimento | Alta | accettata dalla sessione prototipo: sostituisce il rallentatore del 40% previsto per la schivata perfetta (mossa 27). Una schivata all'ultimo istante apre 1 s di danno extra sulla parte segnalata dalla pagina; arriva con la PR D del moveset. Approvata da Valerio il 22/12/2026; al 22/12: nel codice |
| I-49 | Attacchi leggeri cancellabili in schivata, attacchi pesanti impegnati | Monster Hunter (impegno), Elden Ring | Un colpo pesante non si annulla ma ha danno e postura alti; i leggeri si annullano in schivata in una finestra breve. Da provare con la tabella dei tempi del prototipo | Prototipo | Alta | accettata dalla sessione prototipo: leggeri annullabili in schivata in una finestra breve, pesanti impegnati con danno e postura alti; i tempi esatti vanno nella tabella della PR C del moveset |
| I-50 | Un colpo sul punto giusto fa schizzare inchiostro dorato e fermo immagine di 4 fotogrammi | Monster Hunter, Hades (hit-stop) | Feedback economico e leggibile: schizzo d'oro, scossa piccola, suono secco. Coerente con l'inchiostro unico emissivo | Prototipo, Arte | Alta | accettata dalla sessione prototipo: il sistema di feedback a tre livelli c'è già (PR #87); un colpo sul punto giusto userà schizzo dorato, scossa piccola e hit-stop di 4 tick (0,067 s) nella PR C. Approvata da Valerio il 22/12/2026; al 22/12: nel codice |
| I-51 | Usare un oggetto richiede un gesto impegnato di circa 1 secondo, annullabile in schivata | Monster Hunter (uso degli oggetti), Dragon's Dogma | Niente menu in pausa: ruota rapida a 4 posti, uso a gesto. Bende ed esche vanno preparate prima, non spammate | Prototipo, UI/UX | Media | accettata dalla sessione prototipo: uso a gesto di circa 1 s, annullabile in schivata, e ruota rapida a 4 posti per esca, fumo, cetriolo e benda (PR F del moveset); la ruota va disegnata con la sessione UI/UX |
| I-52 | Si scala solo dove l'inchiostro o una corda segna l'appiglio | Horizon Zero Dawn (appigli gialli), Uncharted | Evita il costo di far scalare ovunque. Gli appigli sono parte del level design e si leggono a colpo d'occhio | Level design, Prototipo | Alta | accettata dalla sessione prototipo: è già la mossa 10 del piano (arrampicata solo sui segni); l'appiglio della mossa 7 resta automatico sui bordi tra 1,2 e 2,2 m. Arriva con la PR B |

#### Incontri non letali e boss

| ID | Idea | Fonte | Come la adattiamo | Destinataria | Priorità | Stato |
| --- | --- | --- | --- | --- | --- | --- |
| I-53 | Il patto è offrire la cosa giusta al momento giusto, con la creatura che reagisce | Pokémon Legends Arceus (offrire cibo), Monster Hunter | Il kappa non vuole un menu: vuole l'inchino al momento in cui apre il piatto d'acqua. Reazioni visibili, niente barra di simpatia | Meccaniche, Bestiario | Alta | accettata; Bestiario: segue il mito del kappa (si inchina e versa l'acqua del piatto); da applicare ai Pact delle schede di dettaglio. Approvata da Valerio il 22/12/2026; al 22/12: nel codice (patto del kappa) |
| I-54 | Ogni creatura ambigua ha almeno due esiti veri, con conseguenze nel registro | The Witcher 3 (il Botchling: liberare o uccidere) | L'esito si decide dalla conoscenza accumulata e finisce nel registro di fatti. Coerente con "ogni creatura ha la sua via" | Bestiario, Narrativa | Alta | accettata; Bestiario: vale per le creature di indole ambigua; le schede di dettaglio indicano i due esiti, la Narrativa le conseguenze. Approvata da Valerio il 22/12/2026; al 22/12: in parte nel codice (kappa; da estendere alle altre ambigue) |
| I-55 | Un boss fa tre domande, una per fase, e l'ultima combina le prime due | Hollow Knight, Sekiro | Per Tarantasio: fase 1 lettura dei segnali, fase 2 uso del terreno, fase 3 le due insieme. Ogni fase insegna e verifica una sola abilità | Combattimento, Bestiario | Alta | accettata; Bestiario: per Tarantasio (segnali del fiato, terreno della palude); fasi e numeri restano al Combattimento. Approvata da Valerio il 22/12/2026; al 22/12: nel codice (Tarantasio, tre fasi) |
| I-56 | Ogni creatura minore insegna un verbo che il Warden poi richiede | Monster Hunter (creature piccole che insegnano) | L'hodag insegna la parata, il kappa il patto, e il primo Warden chiede entrambe. Meno tutorial, più coerenza | Meccaniche, Bestiario | Alta | accettata (adattata); Bestiario: per il kappa (patto); l'hodag del mito minaccia e fa rumore più che colpire, quindi la parata regge solo su cariche brevi e annunciate; la scelta resta a Meccaniche. Approvata da Valerio il 22/12/2026; al 22/12: nei documenti, non trovata nel codice |
| I-57 | L'inseguimento è un puzzle di percorso, non di velocità | Pokémon Legends Arceus, Monster Hunter | Una creatura che fugge segue un percorso legato alle sue abitudini; chi ha studiato la intercetta. Lo studio ripaga | Meccaniche, IA | Media | accettata; Bestiario: le prove Chase delle schede di dettaglio legano il percorso alle abitudini; implementazione a Meccaniche e IA |

#### Progressione e motivazione senza livelli

| ID | Idea | Fonte | Come la adattiamo | Destinataria | Priorità | Stato |
| --- | --- | --- | --- | --- | --- | --- |
| I-58 | Un pezzo d'arma si "scrive" con l'uso: dopo alcuni scontri guadagna una riga di storia e un tratto | Hades (reliquie che crescono), Monster Hunter | Non sono statistiche: un tratto leggibile (un innesto in più, un segno sul pezzo). Premia chi mantiene la stessa arma | Meccaniche | Media | accettata con modifica |
| I-59 | Moneta scarsa con pochi acquisti importanti, ognuno una scelta | Hollow Knight (Geo), Dark Souls | Solo tre artigiani vendono, a prezzi alti; ogni acquisto va nel registro di fatti. Lo scopo è decidere, non accumulare | Meccaniche, Economia | Alta | accettata con modifica |
| I-60 | Kit di caccia salvabili per creatura | Monster Hunter (assetti) | La pagina suggerisce un assetto (arma e Passage) in base agli appunti, e il giocatore lo salva. Riduce la fatica di cambiare equipaggiamento | UI/UX, Meccaniche | Alta | accettata. Approvata da Valerio il 22/12/2026; al 22/12: non trovata nel codice |
| I-61 | La pagina di Wren si scrive con lo stile di gioco | Disco Elysium (pensieri che si formano), Pyre | Studiare, combattere, fare patti lasciano righe diverse sulla pagina del protagonista: un'identità che cresce senza livelli. Si lega a I-35 | Meccaniche, Narrativa | Alta | accettata con modifica |

### Quinta tornata: trama, motivi della fuga e antagonisti (21/12/2026)

Richiesta di Valerio (21/12/2026): rivedere da zero il ruolo della Cancelleria o toglierla; resta l'idea di base che le creature siano sfuggite dal libro per un motivo e vadano riportate. Le fonti sono romanzi, film e folklore oltre ai giochi. Sono spunti di struttura e di tema: nessun personaggio, nome o scena si riprende. La decisione sulla trama spetta alla sessione Trama e a Valerio.

| ID | Idea | Fonte | Come la adattiamo | Destinataria | Priorità | Stato |
| --- | --- | --- | --- | --- | --- | --- |
| I-62 | Le creature fuggono perché nessuno le legge più: l'oblio le scioglie | La storia infinita (il Nulla), Il Piccolo Principe | Nessuna Cancelleria: il libro perde i lettori e le pagine si schiariscono. Si lega a "bianco = mancante": il nemico è la dimenticanza, e la pagina bianca la sua traccia. Differenza dal Nulla: non è un vuoto che inghiotte, è un'assenza che si ripara leggendo | Trama | Alta | proposta |
| I-63 | Il Bestiario è un'opera con errori: le creature fuggono dalla propria descrizione sbagliata | Borges, Il libro degli esseri immaginari | Una Compilatrice umana e fallibile ha scritto male, copiato male, tradotto male. Wren non cattura: corregge. Nessun antagonista unico, solo il tempo e le copie | Trama | Alta | proposta |
| I-64 | Il nome vero dà potere sulla creatura, e *l'ultima parola* è un nome | Ursula K. Le Guin, Il mago di Earthsea (nomi veri) | Catalogue pronuncia il nome scritto. *L'ultima parola del Bestiario* può essere il nome vero di una creatura o di Wren. Dà un senso al titolo senza Cancelleria | Trama, Meccaniche | Alta | proposta |
| I-65 | Ogni terra racconta la fuga in modo diverso e contraddittorio; la verità si ricostruisce | Rashomon (Kurosawa), Outer Wilds | Sette popoli, sette versioni del perché le creature sono uscite. Il giocatore le confronta (si lega a "voci a confronto" e ai "Versions" della pagina). Il vero motivo emerge alla fine | Trama, Meccaniche | Alta | proposta |
| I-66 | Un antagonista con ragioni condivisibili: chi vuole il libro chiuso perché i villaggi sopravvivono solo così | Principessa Mononoke (Lady Eboshi) | Un popolo o una persona che ha pagato caro il ritorno delle creature e vuole richiuderle. Nessun cattivo assoluto; lo scontro è tra due cure diverse | Trama | Alta | proposta |
| I-67 | La causa è interna: la prima pagina vuole riscrivere il mondo | Hollow Knight (il male nasce da dentro), Paradiso perduto | La "Pagina Uno" del Bestiario, la più antica, ha aperto le altre per uscire. Un antagonista fatto di inchiostro, non di istituzioni | Trama | Media | proposta |
| I-68 | Classificare uccide il mito: ogni cattura rischia di imprigionare più del dovuto | Borges (l'enciclopedia cinese), Linneo | La Cancelleria diventa un'abitudine, non un'istituzione: il gesto di catalogare. Il giocatore ne è complice e può scegliere quando fermarsi. Coerente con D-037 sulle vie diverse | Trama, Meccaniche | Media | proposta |
| I-69 | Il libro si legge ad alta voce a qualcuno che ascolta: il racconto cornice | La storia fantastica (cornice di lettura), Le mille e una notte | Alla sosta Wren legge a un ascoltatore (un bambino del villaggio); le sue reazioni cambiano il tono delle pagine. Si lega a I-41 e I-12 | Trama, Audio | Media | proposta |
| I-70 | La fuga ricorre a intervalli e ha un rito di ritorno | Folklore europeo (la Caccia Selvaggia, Samhain), Mari Lwyd | Una "marea" di stagione: ogni tot anni le creature escono per rinnovare il mondo, e qualcuno l'ha anticipata. È compatibile con la direzione C del concept | Trama | Media | proposta |
| I-71 | Il protagonista non è il padrone del libro, è un lettore | Neil Gaiman, Sandman (recupero di ciò che è fuggito), Inkheart | Wren non è l'erede né l'autore: è la persona giusta nel posto giusto. Evita la somiglianza con chi recupera le proprie cose | Trama | Alta | proposta |
| I-72 | Costo emotivo del ritorno: ogni creatura riportata chiede una storia di Wren | Spiritfarer, Earthsea | Il libro prende un ricordo scelto da Wren per ogni Warden. Dà peso al finale ("il libro aperto") senza un sistema di punteggio | Trama, Narrativa | Media | proposta |

Rischi di somiglianza per la trama: Inkheart (creature che escono dalla lettura ad alta voce) e Sandman (recupero di ciò che è sfuggito) sono i più vicini all'idea di base. La nostra lettura ad alta voce serve a riposare, non a far uscire le creature; la causa della fuga non è mai "qualcuno ha letto". Il Nulla de La storia infinita è il rischio di I-62.

Opzioni per la Cancelleria, per la sessione Trama: (a) sparisce; (b) diventa un'abitudine di classificare (I-68); (c) resta come popolo che vuole richiudere il libro con buone ragioni (I-66).

### Sesta tornata: meccaniche, UI, audio (21/12/2026)

Prima di adottare le righe sulle armi e sui consumabili controlla la specifica di armi modulari, consumabili e valuta già in main (PR 117), per non duplicare.

| ID | Idea | Fonte | Come la adattiamo | Destinataria | Priorità | Stato |
| --- | --- | --- | --- | --- | --- | --- |
| I-73 | Ogni pezzo d'arma viene da un luogo o da un'azione precisi, mai da un lancio di dadi | Monster Hunter (drop casuali da evitare), Zelda | Il giocatore sa dove cercare e cosa fare: un pezzo per ogni risoluzione di creatura o scoperta. Niente rigiocare per fortuna, coerente con "piccolo e denso" | Meccaniche | Alta | accettata: è già la regola della specifica armi (`armi-oggetti-valuta.md`): ogni pezzo ha una fonte fissa, niente drop casuali. Approvata da Valerio il 22/12/2026; al 22/12: in parte (regola nei documenti; in gioco innesti legati a righe o esiti) |
| I-74 | Poche cure, che si ricaricano solo al rifugio, usate con un gesto impegnato | Sekiro (zucca), Dark Souls (Estus), Hollow Knight (cura impegnata) | Un numero basso di bende per sosta. Ogni uso è una scelta di rischio e non un riflesso. Va provato nel prototipo grigio con I-51 | Meccaniche, Prototipo | Alta | accettata con modifica: 3 bende (fino a 6 con le borse) ricaricate solo alla sosta, gesto di 1 s interrompibile; il rimedio d'erbe resta fabbricabile ed è lento |
| I-75 | Dopo una caccia fallita il taccuino mostra l'unico indizio che era sfuggito | Outer Wilds (ship log), Return of the Obra Dinn | Un solo appunto mancato, detto con una riga e senza rimprovero. Complementa I-33 e rende il fallimento utile | UI/UX, Meccaniche | Media | accettata: dopo una caccia persa il taccuino aggiunge una riga con l'unico indizio non trovato (`incontri-e-bestiario.md`, regola 6) |
| I-76 | Un solo quaderno del rifugio con quattro schede: Pagine, Banco, Kit, Mappa | Hollow Knight (inventario unico) | Meno schermate da progettare. Tutto si legge a colpo d'occhio e si collega a I-60 (kit) e I-15 (mappa) | UI/UX | Media | accettata con modifica: il libro della sosta ha quattro schede (Pagine, Banco, Kit, Mappa); la pagina di Wren sta in Pagine |
| I-77 | Il grande avversario si sente prima di vederlo: un basso nel mix cresce con la vicinanza | Lo squalo (leitmotiv a due note), Monster Hunter (ruggiti) | Un suono grave unico, riconoscibile, che copre tutto il resto quando è vicino. Costo minimo, tensione alta | Audio | Alta | proposta |
| I-78 | Dopo la formula di Catalogue arriva un secondo di silenzio con la sola pagina che si chiude | Shadow of the Colossus | Il mix cala e si sente solo la carta. Dà peso a ogni creatura riportata senza una cutscene | Audio, UI/UX | Media | proposta |

### Settima tornata: trama sulle tre alternative A, B e C (21/12/2026)

Spunti per `design/narrative/macrotrame-alternative.md` (PR 116 e 120). Nessun nome o scena si riprende dalle fonti. La scelta è di Valerio e della sessione Trama. Coerenti con D-046 (ogni creatura ha una forma sola, le pagine non la cambiano).

| ID | Idea | Fonte | Come la adattiamo | Destinataria | Priorità | Stato |
| --- | --- | --- | --- | --- | --- | --- |
| I-79 | (A) Il Divoratore porta addosso i tratti delle creature mangiate; ogni creatura riportata glieli toglie | Dark Souls (Soul of Cinder usa le mosse dei boss passati), Shadow of the Colossus | Il combattimento finale è la somma di ciò che il giocatore ha imparato: ogni tratto tolto semplifica una fase. Premia lo studio e rende leggibile il progresso | Trama, Combattimento | Alta | proposta |
| I-80 | (A) Il Divoratore ha fame di una pagina non finita, non di cattiveria | Frankenstein (Shelley), Principessa Mononoke (Nago) | Una ragione triste e semplice dà un volto all'avversario e non lo rende un mostro finale già visto. La sua pagina si legge sempre più completa man mano che il giocatore avanza | Trama, Bestiario | Media | proposta |
| I-81 | (A) Un predatore apicale cambia l'ecologia di ogni terra | Monster Hunter World (Nergigante e le altre creature), Princess Mononoke | Le creature fuggono dalla direzione del Divoratore e cambiano abitudini nelle sue vicinanze. Le tracce raccontano dove è passato. Si lega a I-08 | Trama, IA | Alta | proposta |
| I-82 | (B) Un rivale ricorrente che cambia a seconda dello stile del giocatore | Hollow Knight (Hornet), Pokémon (rivale) | Tessel si incontra tre volte: con chi studia diventa alleata, con chi caccia è rivale, con chi fa patti è curiosa. Si lega a I-61 | Trama | Media | proposta |
| I-83 | (B) La gara a chi scrive prima: a volte il rivale arriva prima e il giocatore ritrova la creatura più avanti | Pyre | Perdere la gara non è un game over: la creatura è già nel Muster e si recupera con una missione. Coerente con I-33 e senza timer in tempo reale | Trama, Meccaniche | Alta | proposta |
| I-84 | (B) La guerra vista dal basso: i villaggi pagano il costo di una causa che non capiscono | Principessa Mononoke, The Witcher 3 (Velen) | Le missioni minori mostrano gli effetti della guerra del re: requisizioni, profughi. Dà peso morale senza cattivi assoluti | Trama, Narrativa | Media | proposta |
| I-85 | (C) La colpa è del giocatore, e il gioco non la nasconde né la punisce | Shadow of the Colossus, Undertale | Wren allenta la cucitura per pietà: il registro di fatti ricorda che l'ha fatto lui. Nessun punteggio, solo conseguenze che i personaggi nominano | Trama | Media | proposta |
| I-86 | (C) Sopra ogni sorgente c'è una comunità: come riportare la creatura senza distruggere la casa di nessuno | La città incantata (il fiume interrato), Principessa Mononoke | Un dilemma concreto per terra, senza cattivo: il mulino sopra la sorgente, la miniera, la città. Il giocatore cerca la via che costa meno | Trama, Level design | Alta | proposta |
| I-87 | (C) Il libro è una barca: si traghettano le creature a casa, ognuna con il suo porto | Spiritfarer, Caronte e l'Arca (folklore) | Le ultime pagine sono un viaggio: ogni creatura scende al suo porto con un addio breve (I-12). Dà al finale una forma fisica e commovente | Trama, Narrativa | Media | proposta |

### Ottava tornata: onboarding e tutorial dei primi 15 minuti dello slice (21/12/2026)

Basata su [market-notes.md](market-notes.md): quattro giochi su otto sono criticati per l'inizio (lento, poco guidato o con meccaniche spiegate male). Sequenza proposta per i 15 minuti, da verificare con Level design (il livello ha già il tutorial di tracciamento dell'uomo selvatico). La scena della correzione e il resto della trama dello slice possono cambiare con la nuova macrotrama; qui si lavora solo sul ritmo dei verbi.

| Minuti | Verbo | Idee collegate |
| --- | --- | --- |
| 0-2 | Muoversi e leggere una riga | I-88 |
| 2-5 | Studiare una creatura piccola e innocua | I-91 |
| 5-8 | Seguire una traccia | I-94 |
| 8-12 | Parare, schivare, primo scontro | I-89, I-92 |
| 12-15 | Catalogare e restare con una domanda | I-95 |

| ID | Idea | Fonte | Come la adattiamo | Destinataria | Priorità | Stato |
| --- | --- | --- | --- | --- | --- | --- |
| I-88 | Nessun menu iniziale: il primo gesto è muoversi, poi leggere una riga. I comandi compaiono solo quando servono | Tunic (comandi poco chiari, critica), Hollow Knight (inizio senza direzione, critica) | Suggerimenti contestuali di una riga, che spariscono dopo la prima volta e si rileggono nella pagina d'aiuto. Niente schermata di controlli a inizio gioco | UI/UX, Prototipo | Alta | accettata dalla sessione prototipo: suggerimenti contestuali di una riga, mostrati la prima volta che un verbo serve e poi rileggibili; arrivano nel prototipo dopo la PR D del moveset, prima della prova di 15 minuti |
| I-89 | Un solo verbo nuovo ogni 2-3 minuti, con ripasso prima del successivo | Monster Hunter: World (inizio travolgente), schema insegna-prova-complica | Ordine: muoversi, leggere, studiare, parare, schivare, catalogare. Ogni verbo si usa due volte prima del nuovo | Meccaniche, Level design | Alta | proposta |
| I-90 | La pagina d'aiuto è il Bestiario: ogni meccanica si può rileggere in un libro, anche dopo ore | Tunic (il manuale, lodato), Cult of the Lamb (meccaniche spiegate male, critica) | Una pagina per verbo, scritta nella voce di Wren, sempre consultabile dal quaderno. Evita il "punisce chi non capisce" | UI/UX, Narrativa | Alta | proposta |
| I-91 | La prima ricompensa è una riga sulla pagina, entro 5 minuti, osservando una creatura innocua | Outer Wilds, Pokémon Legends Arceus | Una creatura piccola da guardare senza rischio: la pagina si scrive subito e il giocatore capisce il gioco prima di combattere | Level design, Bestiario | Alta | proposta |
| I-92 | Il primo scontro, intorno al minuto 8-12, ha segnali forti e nessuna morte punitiva | Kena (difficoltà e cure, critica), Tunic (morti giuste, lode) | L'hodag parte con attacchi lenti e leggibili. La prima sconfitta applica I-33: la creatura fugge e lascia una riga | Combattimento, Prototipo | Alta | accettata dalla sessione prototipo: quando Wren cade contro l'hodag, la creatura fugge e lascia una riga (I-33) invece di una morte punitiva; i primi attacchi dell'hodag restano lenti e leggibili. Arriva insieme ai suggerimenti (I-88) |
| I-93 | Gli aiuti si offrono dopo la prima sconfitta, non all'inizio | Tunic (opzioni di aiuto), Kena (difficoltà) | Una proposta di una riga ("pagine a matita", I-23) quando serve davvero, e non una scelta di difficoltà prima di aver giocato | UI/UX | Media | proposta |
| I-94 | Un landmark e la bussola compaiono solo dopo il primo segno trovato | Hollow Knight (senza mappa, critica), Zelda BotW | Il giocatore vede una cosa da seguire entro un minuto; la bussola a segni si attiva quando trova la prima traccia | Level design, UI/UX | Media | proposta |
| I-95 | I 15 minuti finiscono con una domanda aperta, non con una ricompensa | Outer Wilds | La pagina bianca dell'uomo selvatico o una riga mancante: voglia di sapere cosa manca. Risponde alla quarta domanda del slice | Narrativa, Level design | Alta | proposta |
| I-96 | Playtest cronometrato dei 15 minuti con tre persone, senza spiegazioni | Pratica di playtest | Quattro misure: quando capiscono la pagina, la parata, il catalogare e dove andare. Si annotano con `playtest-report` | Produzione, Prototipo | Alta | accettata dalla sessione prototipo: si fa con `playtest-report` dopo la PR D e i suggerimenti, ed estende la prova di 10 minuti di I-46 |

### Nona tornata: accessibilità (21/12/2026)

Fonti generali: le [Game Accessibility Guidelines](https://gameaccessibilityguidelines.com) e le opzioni di accessibilità dei giochi citati. Prima di adottare una riga controlla la sezione accessibilità di `design/mechanics/meccaniche-di-gioco.md` (già prevede rimappatura, sottotitoli, dimensione del testo, finestre allargabili e segnali ridondanti).

| ID | Idea | Fonte | Come la adattiamo | Destinataria | Priorità | Stato |
| --- | --- | --- | --- | --- | --- | --- |
| I-97 | I sottotitoli descrivono anche i suoni importanti, con direzione | The Last of Us Part II, Game Accessibility Guidelines | Righe tipo "[basso profondo, a sinistra]" per il basso dell'avversario (I-77) e per i segnali d'attacco (I-43). Chi non sente sa dove guardare | UI/UX, Audio | Alta | accettata: nei requisiti di accessibilità delle meccaniche (sezione 8); i testi dei suoni vengono dalla colonna Segnale di `incontri-e-bestiario.md` |
| I-98 | Indicatori visivi direzionali per i segnali d'attacco, regolabili | God of War Ragnarök, The Last of Us Part II | Un arco o un segno sul bordo dello schermo verso la parte che attacca. Si attiva da menu e non cambia il combattimento di base | Combattimento, UI/UX | Alta | accettata: indicatore sul bordo dello schermo con il colore del segnale (bianco o rosso) e una forma diversa, attivabile dal menu |
| I-99 | Tre preset di accessibilità: vista, udito, movimento | God of War Ragnarök, The Last of Us Part II | Un solo passaggio all'inizio o dopo la prima sconfitta (I-93) che imposta in blocco sottotitoli, contrasto, finestre e cursori | UI/UX | Alta | accettata: tre preset (vista, udito, movimento) proposti al primo avvio e dopo la prima caccia persa; ogni voce resta regolabile a mano |
| I-100 | Contrasto alto e testo grande per le pagine, con lettura ad alta voce | The Last of Us Part II | La pagina si legge con testo ingrandito e voce (già prevista). Il bianco "mancante" resta distinguibile da tratteggio e suono (I-39) | UI/UX, Arte | Media | proposta |
| I-101 | Rimappatura completa e schemi a una mano | The Last of Us Part II, Game Accessibility Guidelines | `InputMap` di Godot lo rende economico: ogni azione rimappabile, anche su un solo lato del controller | Prototipo | Alta | accettata dalla sessione prototipo: tutte le azioni sono già in `InputMap`; la schermata di rimappatura e gli schemi a una mano servono la sessione UI/UX, il prototipo fornisce le azioni |
| I-102 | Una scala per i tempi del combattimento, non una difficoltà a livelli | Celeste (Assist Mode) | Cursori per ampiezza di parata e schivata, velocità di postura e danni subiti, con il nome in gioco "pagine a matita" (I-23) | Combattimento, UI/UX | Alta | accettata dalla sessione prototipo: nel codice diventa una scala nelle opzioni di accessibilità (`AccessibilitySettings`) che allarga le finestre di parata e schivata e rallenta la postura; il nome in gioco e la schermata sono della sessione UI/UX |
| I-103 | Riduzione di scosse, fermo immagine e lampi | Game Accessibility Guidelines (fotosensibilità), God of War Ragnarök | Cursori per scossa, hit-stop (I-50) e lampi d'inchiostro. Nessun lampo sopra tre al secondo | Prototipo, Arte | Alta | accettata e in parte fatta dalla sessione prototipo: forza della scossa, meno lampi e meno movimento della camera ci sono già (PR #87); mancano il cursore per l'hit-stop e il limite di tre lampi al secondo, che arrivano con la PR C del moveset |
| I-104 | Cursori audio separati e audio mono | Game Accessibility Guidelines | Quattro cursori (Musica, Effetti, Voce, Ambiente) e un interruttore mono: già coerenti con le bus di `design/audio/direzione-audio.md` | Audio, UI/UX | Alta | accettata: quattro cursori (Musica, Effetti, Voce, Ambiente) e audio mono nei requisiti delle meccaniche |
| I-105 | Una lista di controllo di accessibilità prima di ogni playtest | Game Accessibility Guidelines (livello base) | Un foglio di dieci voci da spuntare nella `playtest-report` prima di far giocare qualcuno | Produzione, QA | Media | proposta |

### Decima tornata: spunti di trama da folklore e letteratura (21/12/2026)

Dettaglio, fonti, antagonisti e rischi in [design/narrative/spunti-fuga-e-antagonisti.md](../design/narrative/spunti-fuga-e-antagonisti.md). Sono proposte per la sessione Trama; l'idea di base senza Cancelleria resta quella di Valerio.

| ID | Idea | Fonte | Come la adattiamo | Destinataria | Priorità | Stato |
| --- | --- | --- | --- | --- | --- | --- |
| I-106 | Una parola cambiata libera le creature | Il Golem (leggenda di Praga) | Vedi il file: legato a I-64, con A e C | Trama | Alta | proposta |
| I-107 | Il racconto che rinvia la fine | Le mille e una notte | Vedi il file: con B e I-69 | Trama | Media | proposta |
| I-108 | Il vaso aperto: sul fondo resta una creatura | Pandora (Esiodo) | Vedi il file: con C, il gesto è di pietà | Trama | Alta | proposta |
| I-109 | Le storie possedute da un custode antico | Anansi (folklore akan) | Vedi il file: con B, tradizione viva da rispettare | Trama | Media | proposta |
| I-110 | Il libro rubato da restituire | Setne e il libro di Thoth | Vedi il file: il verbo di Wren è restituire | Trama | Media | proposta |
| I-111 | Il libro stesso è vivo e stanco | Tsukumogami (folklore giapponese) | Vedi il file: con C, il libro come barca | Trama | Alta | proposta |
| I-112 | Ogni creatura ha un lettore che la adotta | L'ombra del vento (Zafón) | Vedi il file: con A e B | Trama | Media | proposta |
| I-113 | Il custode che chiude per paura | Il nome della rosa (Eco) | Vedi il file: con A e C | Trama | Media | proposta |

### Undicesima tornata: villaggi, creature di contorno, commercianti, effetti visivi (22/12/2026)

Richiesta di Valerio: meccaniche, ambientazioni, effetti visivi e altro. Vincoli applicati: niente livelli del personaggio (si cresce con materiali, monete, armi rodate, pagine), creature di contorno, leprecauni come commercianti, villaggi con luoghi d'insieme e interni visitabili, D-032 (niente ciclo giorno-notte), D-046 (una sola forma), D-050 (niente filtro carta sul 3D). Tutte sono **proposte**: nessuna va in produzione senza l'ok di Valerio.

| ID | Idea | Fonte | Come la adattiamo | Destinataria | Priorità | Stato |
| --- | --- | --- | --- | --- | --- | --- |
| I-114 | Il banco del leprecauno si apre solo se lo si trova: un segno di martelletto lo tradisce | Folklore del leprecauno ciabattino (racconti raccolti da D. L. Ashliman, verificato); mercanti erranti dei giochi | Un tic-tic ritmico dietro una siepe o sotto un ponte. Trovato una volta, il banco resta e si segna sulla mappa | Meccaniche, Level design, Audio | Alta | proposta |
| I-115 | Il leprecauno fa un paio di scarpe o un solo pezzo per volta, su ordine | Stessa fonte: fa e ripara una scarpa sola | Si ordina un pezzo (stivali, cinghia, fodero), lui lo finisce dopo la prossima caccia. Attesa legata al gioco, non al tempo reale | Meccaniche, Narrativa | Alta | proposta |
| I-116 | Il mercanteggiare è non distogliere lo sguardo | Stessa fonte: fugge quando chi lo tiene guarda altrove | Micro-scena opzionale: se Wren segue l'occhiata che lui suggerisce, perde lo sconto, mai l'oggetto. Accessibile: si può saltare | Meccaniche, Accessibilità | Bassa | proposta |
| I-117 | Il prezzo si paga anche in notizie: una riga di pagina vale uno sconto | I-59 (moneta scarsa), pilastro "la pagina è il gioco" | Ai leprecauni si può raccontare una riga già scritta sul loro vicino di casa. Non si consuma la riga | Meccaniche | Media | proposta |
| I-118 | La tavola comune del villaggio: un pasto prima della caccia con chi sa qualcosa | Dragon's Dogma 2 (pasto al campo, da conoscenza generale), Pentiment (scegliere con chi mangiare, non verificato) | Si siede a un tavolo su tre: ognuno dà un indizio diverso. Niente statistiche, solo informazioni: si cresce con le pagine | Narrativa, Level design | Alta | proposta |
| I-119 | La piazza tiene il conto del mondo: il pannello degli avvisi cambia dopo ogni creatura riportata | Bacheche dei giochi d'avventura (principio generico) | Un palo di legno con fogli e disegni di bambini, che cambiano. Coerente con I-13 (piccole sostituzioni) | Level design, Arte | Media | proposta |
| I-120 | Interni piccoli con un oggetto "leggibile" ciascuno | Interni di Dredge e Strange Horticulture (principio) | Ogni casa visitabile ha un oggetto che dà una riga o una battuta; interni modulari con lo stesso kit di muri. Stesso costo per tante case | Level design, Arte | Alta | proposta |
| I-121 | La locanda è il rifugio del villaggio, con posti che si riempiono | Spiritfarer (principio) | Chi Wren aiuta compare seduto lì. Un unico interno grande, pochi NPC animati | Level design, Narrativa | Media | proposta |
| I-122 | Creature di contorno che avvisano: il comportamento della fauna è un indizio | Ecologia di Monster Hunter Wilds (endemic life, fonte web) e I-08 | Uccelli che si alzano, rane che tacciono, pesci che saltano quando il Warden è vicino. Sono indizi scritti nel taccuino come I-16, non nemici né bottino | IA, Creature, Audio | Alta | proposta |
| I-123 | Alcune creature di contorno si guardano da vicino e si schizzano, senza combattere | Strange Horticulture (classificare con un libro, verificato) | Uno schizzo nel margine della pagina del villaggio; nessuna ricompensa di potenza, solo una riga e una decorazione del libro | Meccaniche, UI/UX | Bassa | proposta |
| I-124 | Un animale che segue Wren per un tratto, se rispettato | Compagni opzionali di molti giochi (principio) | Una volpe o un corvo per una sola terra, guida l'occhio verso un punto. Niente gestione né fame | IA, Narrativa | Bassa | proposta |
| I-125 | Vento d'inchiostro al posto della freccia | Ghost of Tsushima, guiding wind (verificato: sostituisce il marker) | Coerente con I-26: granelli d'inchiostro dorato nel vento che vanno verso il luogo annotato. Si chiede con un tasto, non è sempre acceso. Rischio di somiglianza medio: usare l'inchiostro, non foglie, e solo dopo una lettura | Arte, UI/UX | Media | proposta |
| I-126 | L'inchiostro "torna" nel mondo quando la creatura rientra | Ripristino del colore (principio visto in Okami, da conoscenza generale) | La macchia sorgente si ritira in un'onda di 3 s e il terreno intorno riprende colore. Solo uno shader di maschera su zona limitata, niente filtro a tutto schermo (D-050) | Arte, Level design | Alta | proposta |
| I-127 | La pagina si scrive davanti agli occhi: tratto a penna animato | Principio dei registri che si compilano (ship log) | Le righe compaiono con un tratto di 1 s e un graffio di pennino. Solo interfaccia, costo basso | UI/UX, Audio | Alta | proposta |
| I-128 | Impronte e scie persistenti su fango e neve, per la zona attiva | Tracce di molti giochi di caccia (principio) | Decal limitati (numero massimo, dissolvenza) per il Warden e Wren; servono a seguire la pista | Level design, Tecnica | Media | proposta |
| I-129 | L'erba e le canne si piegano dove passa la creatura | Shader di erba interattiva in Godot (esistono esempi pubblici) | Una texture di pressione per pochi punti (Wren, Warden, una creatura media). Rivela dove si muove un nemico nascosto | Tecnica, Arte | Media | proposta |
| I-130 | Ogni terra ha un "meteo da pagina": un solo effetto ambientale proprio | Zone con identità di molti open world (principio) | Stillmere: bolle e nebbia sull'acqua; Cedar Deep: aghi e luce a lame; altre terre uno ciascuna. Cambia solo con la scena (D-032) | Arte, Level design | Media | proposta |
| I-131 | Villaggio con un suono d'insieme che cresce con le persone aiutate | Stratificazione musicale (I-11) applicata al paese | Martello del leprecauno, campanella, voci, in strati aggiunti. Il silenzio iniziale dice che manca gente | Audio | Media | proposta |
| I-132 | Un momento di comunità per terra: festa breve dopo il Warden | Feste di fine arco (principio) | 60-90 secondi in piazza, gli aiutati compaiono, una riga sul registro. Si può saltare | Narrativa, Level design | Media | proposta |
| I-133 | Gli oggetti rodati parlano: l'arma usata a lungo riceve un segno | I-58 (accettata) più leprecauno | Il leprecauno incide una tacca o un nome sul pezzo rodato. Cresce la storia, non i numeri | Meccaniche, Arte | Bassa | proposta |

### Dodicesima tornata: sistema di combattimento (22/12/2026)

Dal [piano del combattimento](../design/mechanics/piano-sistema-combattimento.md), dove ci sono giochi di riferimento, fonti e rischio di somiglianza.

| ID | Idea | Fonte | Come la adattiamo | Destinataria | Priorità | Stato |
| --- | --- | --- | --- | --- | --- | --- |
| I-134 | La parte colpita si sottolinea in oro e un colpo pesante la sfrutta | Monster Hunter Wilds (ferite) | Si apre prima se la riga è scritta, scrive la riga se manca; nessuna ferita né mira speciale | Combattimento, Prototipo | Alta | proposta |
| I-135 | La postura incrinata si vede sul corpo, senza barra | Sekiro (postura) | Respiro, testa e suono al posto dell'indicatore | Prototipo, Creature, Audio | Media | proposta |
| I-136 | Il colpo basso ha un segnale suo e si salta | Sekiro, Elden Ring | Rosso con linea a terra; la punizione è l'attacco in aria che c'è già | Combattimento | Media | proposta |
| I-137 | Un permesso limita quante creature attaccano insieme | Pratica dei giochi d'azione (gettoni) | 1 nelle terre 1-3, 2 dopo; preavviso in più fuori schermo | Prototipo | Alta | proposta |
| I-138 | Nessun posto sicuro sui dislivelli | Pratica dei giochi d'azione | Risposta verticale o ritirata con recupero di Resolve; attacco dall'alto premiato | Level design, Prototipo | Alta | proposta |

**Rischi di somiglianza.** I-125 medio (vento guida famoso: cambiare forma e attivazione). I-126 medio (ripristino del colore: tenerlo locale, breve, d'inchiostro). Tutte le altre basso. **Regola del mondo:** il bestiario non nomina popoli o paesi reali, quindi il leprecauno va presentato senza riferimenti geografici (I-114..I-117).

**Fonti e limiti.** Verificati sul web: leprecauno ciabattino, oro nascosto e sguardo (Ashliman, `sites.pitt.edu/~dash/leprechaun.html`), Strange Horticulture (Wikipedia, 2022, Bad Viking), vento guida di Ghost of Tsushima (pagina GDC). Il resto viene da conoscenza generale del modello e va trattato come principio, non come dato.

## Schede per gioco di riferimento

| Gioco | Cosa funziona e perché | Cosa evitare | Idee |
| --- | --- | --- | --- |
| Fable | Il mondo reagisce con segni piccoli e visibili, e il tono è fiaba con ironia | Moralità a punti con aspetto che cambia (già esclusa dalla trama) | I-13 |
| Zelda BotW / TotK | Landmark leggibili, sistemi a regole che producono emergenza, esplorazione senza checklist | Armi che si rompono, torri che svelano la mappa, scope di fisica che non regge per un solo dev | I-05, I-06, I-14, I-22 |
| Monster Hunter | Mosse leggibili, armi con identità forte, ecologia che si osserva, studio premiato | Parti staccate dal corpo (esclusa), 14 armi troppo simili, loop di grind | I-05, I-07, I-08 |
| Final Fantasy | Musica che identifica personaggi e luoghi, bestiario come ricompensa | Evocazioni, Scan come potere, battaglie a turni | I-11 |
| Pokémon Legends Arceus | Osservare le creature nel mondo senza schermate di battaglia | Compiti numerici ripetuti, cattura con sfera e creatura evocata | I-16 |
| Okami | Stile unico "disegnato", il gesto come potere, mondo di miti | Pennello celeste e sumi-e come tratto: troppo riconoscibile | I-18, I-19 |
| Hollow Knight | Mappa guadagnata, narrazione frammentaria, un team piccolo, boss che insegnano | Perdita punitiva della morte, mondo labirintico senza guida | I-10, I-11, I-15, I-23 |
| Ni no Kuni | 3D che sembra illustrato, creature care, mondo da fiaba | Compagni evocati, combattimento a comando | I-12, I-18 |
| Shadow of the Colossus | Solitudine, silenzio, boss come luogo; ogni incontro è un evento | Struttura "solo boss e mondo vuoto" (contraddice "piccolo e denso") | I-09, I-10 |
| Tunic | Il manuale come mappa della conoscenza, scoperta senza tutorial, opzioni di aiuto | Alfabeto inventato illeggibile, enigmi che richiedono guide esterne | I-03, I-04, I-15, I-23 |
| Outer Wilds | La conoscenza è l'unica progressione, deduzione e collegamenti, curiosità guidata | Dipendere da un anello temporale, rischio di blocchi se non si capisce un indizio | I-01, I-02, I-03 |
| The Witcher 3 | Il bestiario, le tracce e la preparazione prima del contratto | Sensi che evidenziano tutto, contratti tutti uguali | I-16, I-17, I-24 |
| Spiritfarer | Il congedo come gioco emotivo, creature con storie personali | Gestione di risorse a ripetizione | I-12 |
| Cult of the Lamb | Un team molto piccolo, due fasi chiare, tono fiaba nera | Gestione continua della base, tono troppo ironico per noi | I-21, I-25 |
| Dragon's Dogma | Scalare creature enormi, notte pericolosa che cambia il mondo | Sistema di pawn, viaggio senza scorciatoie | I-08, I-09, I-20, I-24 |

## Rischi di somiglianza

| Punto di contatto | Con chi | Rischio | Come lo evitiamo |
| --- | --- | --- | --- |
| Catalogo di creature da completare | Pokémon, Witcher 3 | Alto: sembra un Pokédex | La pagina si scrive, non si colleziona. Nessun contatore "x su 104" in primo piano |
| Catturare e usare le creature | Pokémon, Palworld, Ni no Kuni | Alto, anche legale: la cattura con evocazione in battaglia è stata oggetto di cause sui brevetti | Il Passage è un potere del protagonista, la creatura non combatte per lui e non si evoca. Va confermato con una verifica legale prima della pubblicazione |
| Caccia a grandi creature con parti rompibili | Monster Hunter | Medio | Niente parti staccate come materiale, niente bacheca delle cacce, niente gilda di cacciatori |
| Armi combinate | Zelda TotK | Medio | Pezzi con tag e banco proprio; nessun "fondere" su qualsiasi oggetto del mondo |
| Boss grandi da scalare | Shadow of the Colossus | Medio | Scalata solo in una fase di pochi Warden, con punto debole mai segnato da una luce |
| Stile a inchiostro e carta | Okami | Medio | Incisione, miniatura e bianco = mancante; niente pennello celeste |
| Mondo aperto e paraglider/torri | Zelda BotW | Basso | Terre piccole, nessuna torre-mappa, nessun volo |
| Bestiario come libro vivo | Witcher 3, Tunic | Basso | Il libro è la storia e il gioco, non un menu |

Le note sui brevetti vengono dalla memoria e non sono consulenza legale: se il gioco va su Steam, serve una verifica prima di fissare Passage e cattura.

## Skill usate nella redazione

`pacing-and-the-player-journey`, `game-bosses`, `godot-genre-open-world` (metodo per pacing, boss e densità del mondo), più la lettura di `design/mechanics/`, `design/art/`, `design/narrative/concept-macrotrama.md` e `docs/decisions/0002-direzione-gioco.md`.
