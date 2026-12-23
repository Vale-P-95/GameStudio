# The Last Word of the Bestiary — Meccaniche di gioco

20 dicembre 2026 · Proposta di design, con le decisioni di Valerio del 20 dicembre 2026 · Copia del documento Claude: https://claude.ai/artifact/VTUxmnwQXLnXGki5my8xNx

Documento delle meccaniche principali, coerente con la trama in `design/narrative/` e con il bestiario in `design/bestiary/`. È la base per i GDD di sistema in `design/gdd/`.

## 1. Pilastri di design e core loop

Il gioco si regge su quattro pilastri: ogni meccanica proposta in questo documento deve servirne almeno uno, e nessuna può contraddirne uno. I termini di gioco sono in inglese, con i nomi di `design/narrative/nomi.md` (Wren, Stillmere, Passage, Warden, living ink): Valerio li ha approvati il 20 dicembre 2026 e si possono ancora cambiare.

### I quattro pilastri

| Pilastro | In una frase | Come si verifica in un test | Cosa esclude |
| --- | --- | --- | --- |
| **Know before you hunt** (conoscere prima di cacciare) | Quello che il giocatore impara su una creatura cambia lo scontro più di qualunque numero | Un giocatore che ha studiato la creatura la risolve in meno della metà del tempo di chi la affronta alla cieca | Danni che crescono solo per livello; creature che si battono solo picchiando più forte |
| **The page is the game** (la pagina è il gioco) | Ogni sistema passa dalla pagina: ciò che è scritto dice dove trovare una creatura e come affrontarla, e dà forma ai Passage del protagonista | Il giocatore spiega come ha trovato o battuto una creatura indicando una riga della pagina | Statistiche nascoste, poteri senza origine nel libro, magia diversa dall'inchiostro vivo |
| **Every creature has its way** (ogni creatura ha la sua via) | La soluzione viene dal mito: caccia, prova, patto o inseguimento. Combattere è una via, spesso la peggiore | Almeno una creatura per atto si risolve senza combattere; nessuna creatura si comporta contro la sua scheda | Creature che combattono per il giocatore o si evocano; un contatore di bontà |
| **Small, dense, handmade** (piccolo, denso, fatto a mano) | Poche creature fatte bene in spazi piccoli e pieni, invece di un mondo grande e vuoto | Ogni area di gioco ha qualcosa da scoprire entro 30 secondi di cammino | Sistemi che chiedono centinaia di asset unici; mappe vaste da riempire |

### Core loop

**Il minuto: leggere, muoversi, rispondere.** Il giocatore segue una traccia, ascolta un verso, osserva una creatura che beve o si nasconde. In combattimento legge il segnale d'attacco, schiva o para, colpisce la parte giusta. Ogni minuto produce un'informazione o una decisione.

**L'ora: la caccia di una creatura** (in inglese *a Reading*). "A Reading" indica solo questo ciclo; "Read" è il gesto del prologo; "Reading at rest" è la sosta che salva il gioco. È il ciclo che il giocatore ripete per tutto il gioco:

1. **Rumor.** La gente racconta un pezzo della storia della creatura e indica una zona, mai un punto preciso.
2. **Track.** Tracce, versi, odori e la pagina vuota che si scalda quando la creatura è vicina portano al suo territorio.
3. **Study.** Osservare la creatura senza farsi notare e parlare con chi la conosce riempie il taccuino di appunti: abitudini, ambiente, cosa teme, cosa rispetta.
4. **Prepare.** Il giocatore sceglie i Passage alla sosta, prepara esche e strumenti, sceglie il terreno e l'ora.
5. **Resolve.** Caccia, prova, patto o inseguimento abbassano la *Resolve* (volontà di opporsi) della creatura fino a zero.
6. **Bind.** La formula riporta la creatura sulla pagina. Il protagonista riceve un Passage.
7. **Rest and read.** Al rifugio legge le pagine ad alta voce: salva, riposa, cambia i Passage, annota, e incontra la storia.
8. **The world answers.** Il villaggio cambia, si apre un nuovo racconto, compare una nuova traccia.

Un ciclo completo dura tra 20 e 45 minuti per una creatura minore e tra 60 e 90 per un Warden.

**L'intero gioco: un gesto nuovo per atto.** La trama dà al giocatore un verbo nuovo per atto, e ogni verbo cambia ciò che può fare con una pagina.

| Atto | Verbo | Nuova capacità | Cosa cambia nel loop |
| --- | --- | --- | --- |
| Prologo | Read | Leggere una pagina, preparare l'inchiostro | Tutorial di movimento e lettura |
| I. Stillmere | Catalogue | Riportare la creatura con la descrizione ufficiale | Il loop base: caccia, Passage in forma aggressiva |
| II. Tre terre a scelta | Annotate | Scrivere sulla pagina ciò che si è scoperto, pagando living ink | La creatura cambia davanti al giocatore; il Passage cambia forma |
| III. Terre restanti e Scrivenhold | Rewrite | Completare la pagina con il racconto intero e scegliere la versione | Forma piena dei Passage; i Warden si tengono o si restituiscono |

Il gioco finisce quando l'ultima riga della pagina del protagonista è scritta. Non serve completare il Bestiario: le pagine rimaste mutilate si vedono nell'epilogo come lavoro ancora da fare.

## 2. Esplorazione open world

Il mondo è aperto dentro ogni atto ma piccolo e denso: Stillmere, la regione del vertical slice, misura circa 1,5 × 1,5 km, e ogni terra successiva non supera i 2 × 2 km. L'esplorazione serve a trovare racconti e tracce, non a riempire una mappa di segnalini.

### Movimento e traversal

| Azione | Come funziona | Limite voluto | Nel vertical slice |
| --- | --- | --- | --- |
| Camminare, correre, sprint | Fuori dal combattimento lo sprint è libero e non ha barra; in combattimento (una creatura ha visto il protagonista) lo sprint consuma stamina (I-47) | Il movimento resta fluido nell'esplorazione; la stamina conta solo dove è una scelta tattica | Sì |
| Salto e scavalco | Salto basso, scavalco automatico di ostacoli fino a 1,2 m | Niente salti acrobatici o doppi salti | Sì |
| Arrampicata | Solo su superfici segnate dal mondo: rampicanti, scale di corda, rocce con appigli, travi. Le scalate brevi sono libere; solo le scalate lunghe hanno una presa che si consuma e si recupera sugli appigli di sosta (I-47) | Non su ogni parete: evita il costo di animazione e level design di un'arrampicata libera | Sì, poche superfici |
| Nuoto | In acqua bassa si cammina lenti; in acqua alta si nuota consumando stamina | Il protagonista è fatto d'inchiostro: l'acqua profonda lo stanca il doppio (vedi Inkweight) | Sì |
| Barchino (*punt*) | A Stillmere ci si sposta tra i canneti con una barca a pertica dei barcaioli | Solo nei canali e nel lago | No: rimandato a dopo lo slice (I-45). Nel slice Stillmere si gira a piedi e a nuoto |
| Passage di movimento | Alcune creature lasciano un modo di muoversi: il *River grip* del kappa tira il protagonista oltre un breve tratto d'acqua, altri fanno nuotare sott'acqua o correre sui tetti | Uno solo attivo per volta | Kappa |
| Strada conosciuta (D-062) | Sui sentieri già percorsi lo sprint va a 9 m/s invece di 6, con gocce d’inchiostro ai piedi; i sentieri percorsi si segnano sulla mappa | Mai su un sentiero nuovo, in combattimento o nell’acqua; serve la corsa animata per quella velocità | Sì, quando c’è la clip della corsa veloce |
| Viaggio rapido (D-062) | Solo dal banco di un rifugio verso un altro già letto, anche in un’altra terra, con le guide del posto (5 monete); la pagina del viaggio disegna la strada mentre la scena cambia | Mai da un punto qualsiasi né con una creatura addosso | Sì, tra i rifugi |

Ogni terra ha un traversal suo, preso dal luogo: il barchino a Stillmere (dopo il vertical slice), le funi tra i cedri a Cedar Deep, le carovane nelle Hollow Plains, i ponti sospesi delle Eight Vales. È una variazione economica, perché riusa le stesse animazioni base.

### Mappa

La mappa è un foglio della Chancery: precisa sulle strade e sui suoi edifici, vuota nella natura. Il resto lo disegna il protagonista mentre esplora, e lo completano i racconti della gente con schizzi imprecisi. Non c'è una minimappa a schermo e non ci sono icone automatiche per le creature.

- Un luogo visitato compare disegnato a mano sulla mappa.
- Un racconto aggiunge una zona tratteggiata con una nota: "la nonna dice che beve dove l'acqua è ferma".
- Il giocatore può mettere fino a 8 segni propri.
- Una bussola essenziale in alto mostra i punti cardinali e i segni messi dal giocatore.

### Punti di interesse

Ogni terra ha gli stessi tipi di luogo, riempiti con il suo carattere. Sono quelli già previsti in `docs/world-lore.md`.

| Tipo | Cosa offre al giocatore | Frequenza per terra |
| --- | --- | --- |
| Rifugio (*refuge*) | Lettura alla sosta: salvataggio, riposo, cambio dei Passage, annotazione | 3 o 4 |
| Villaggio | Racconti, artigiani, missioni secondarie | 1 o 2 |
| Santuario vuoto | Dove stava un Warden: un frammento del racconto intero e un indizio sul suo ritorno | 2 o 3 |
| Strade, tombe e archivi della Chancery | Registri leggibili, pezzi di mappa, tracce di cosa è stato tagliato | 3 o 4 |
| Rifugio di quelli del filo (*the Unbound*) | Dall'atto II: missioni di fazione, un rifugio in più | 1 |
| Tana | Il territorio di una creatura: tracce dense, l'arena dello scontro | Una per creatura |
| Luogo del racconto | Un posto citato da un racconto (un guado, un albero, un pozzo) dove il racconto si verifica | 4 o 6 |

### Tracciamento delle creature

Trovare una creatura è una piccola indagine, non un segnalino da seguire. Gli strumenti sono quattro, e crescono con il gioco:

1. **Rumors.** La gente indica una zona e un comportamento: dove beve, quando esce, cosa porta via.
2. **Signs.** Impronte, canne spezzate, pelo, odore, versi. Il giocatore li esamina e ognuno restringe la zona. Seguire una catena di tre o quattro segni porta alla tana.
3. **The blank page.** La pagina vuota della creatura nel Bestiario si scalda e trema quando la creatura è entro circa 60 m. È un senso diegetico, debole e senza direzione precisa: conferma, non guida.
4. **Passage di senso.** Alcuni Passage aggiungono un senso: sentire l'odore a distanza, vedere le impronte fresche più marcate, sentire il battito di una creatura nascosta.

Le creature hanno abitudini legate a finestre di scena: bevono quando la scena è all'alba, cacciano nelle scene di notte, dormono nella tana nelle scene di mezzogiorno. Non c'è un ciclo giorno e notte: la luce è fissata per scena (D-032). Il meteo ha tre stati (sereno, nebbia, pioggia forte) e la pioggia forte indebolisce il protagonista, come dice la trama. La pioggia forte compare solo dall’atto II, quando la scaletta la usa come indizio 7: prima di allora non piove forte.

Osservare una creatura senza farsi vedere è il cuore dello studio. Il giocatore si nasconde nelle canne o sottovento, apre il taccuino e guarda: quando la creatura compie un'abitudine scritta nel suo racconto, nel taccuino compare un appunto. Se la creatura lo nota, lo studio si interrompe e la creatura reagisce secondo la sua indole.

**Ecologia osservabile.** Le creature si comportano anche tra loro: un predatore caccia una preda, due creature litigano per il territorio, il kappa evita l'hodag (I-08). Sono solo regole di IA, senza asset nuovi, e ogni comportamento visto può diventare un appunto.

**Lo schizzo.** Dopo qualche secondo di osservazione la pagina disegna da sola uno schizzo della creatura (stato Sighted). Più comportamenti il giocatore ha visto, più lo schizzo è ricco. Non c'è un minigioco di fotografia (I-27).

## 3. Combattimento action

Il piano di sviluppo (cosa manca, idee dai giochi del genere, fasi) è in [piano-sistema-combattimento.md](piano-sistema-combattimento.md).

Il combattimento è action in terza persona, deliberato e leggibile: ogni attacco della creatura ha un segnale chiaro, ogni azione del giocatore ha un impegno. Il ritmo sta a metà tra la caccia pesante e l'action veloce, con colpi che pesano ma senza animazioni lunghissime. Le creature non muoiono mai: si combatte per far cadere la loro *Resolve*, la volontà di opporsi, finché la formula le riporta sulla pagina.

### Controlli (gamepad, con equivalenti su tastiera e mouse)

| Input | Azione |
| --- | --- |
| Stick sinistro / WASD | Movimento |
| Stick destro / mouse | Camera |
| R1 / clic sinistro | Attacco leggero |
| R2 / clic destro | Attacco pesante, si carica tenendo premuto |
| B / Alt sinistro | Schivata; sul gamepad B tenuto è anche lo sprint |
| Shift (tenuto) | Sprint |
| C | Camminata lenta (alterna); sul gamepad basta spingere poco lo stick |
| L1 / Q | Guardia; premuta al momento giusto diventa parata. Interrompe un colpo leggero dopo l'impatto (I-159) |
| L2 / X | Fionda: tenere premuto per mirare, lasciare per tirare (più si tiene, più il tiro è forte); un tocco è il tiro rapido in avanti. Mentre si mira, clic sinistro / R1 tira senza smettere di mirare e la guardia (Q / L1) annulla. Un anello d'inchiostro segna dove cadrà il sasso; col gamepad il tiro tende leggermente al bersaglio vicino al mirino (I-156, "Aiuto di mira col controller", 0 = spento) |
| L2 / X con l'arco in mano | Arco: stesso gesto della fionda, tenere per tendere e lasciare per tirare. Anche clic destro / R2 tende, clic sinistro / R1 è il tiro rapido; V passa dalle frecce da caccia a quelle smussate. Con l'altra arma in mano X torna alla fionda |
| L3 / V | Munizione della fionda: ogni tocco passa alla successiva che ha ancora colpi, anche mentre si mira (D-060) |
| R3 / clic centrale | Lock-on e cambio bersaglio (parti del corpo comprese) |
| Y / E | Interagire, esaminare, pronunciare la formula |
| X / F | Passage tecnico attivo; con un'abilità attiva equipaggiata si attiva al rilascio, e tenuto più R1 o R2 usa l'attiva 1 o 2 (costa Flusso) |
| Croce direzionale / 1-4 | Strumenti rapidi: esche, fumo, cetrioli, bende |
| Touchpad o Select / Tab (anche M) | Taccuino e Bestiario |

Il salto basso è su A del gamepad e Spazio sulla tastiera (mappa aggiornata dopo il playtest del 21/12/2026); lo scavalco degli ostacoli bassi è automatico.

### Armi

Valerio ha deciso il 20 dicembre 2026 che le armi devono essere tante, scoperte lungo la storia, personalizzabili e costruibili da zero combinando oggetti ottenuti nella storia e nelle battaglie. Il sistema regge questo con un trucco di scope: **le armi sono tante, le serie di mosse poche.** Ogni arma appartiene a una famiglia che condivide le animazioni di base; a distinguerla sono i pezzi, le proprietà e una mossa speciale propria.

#### Famiglie

Il protagonista è un apprendista rilegatore, non un guerriero: le famiglie vengono dagli attrezzi del mondo. Sei famiglie da mischia e tre a distanza coprono tutto il gioco.

| Famiglia | Esempi di armi | Ruolo | Punto forte | Punto debole | Da quando |
| --- | --- | --- | --- | --- | --- |
| **Pole** (asta) | Pertica da barcaiolo, roncola in asta, forcone | Distanza media, bilanciata | Tiene le creature lontane, buona parata; la versione a uncino tira giù le creature che volano o nuotano | Danno medio alle parti | Vertical slice |
| **Blade** (lama) | Falcetto, coltellaccio da canne, la lama trovata nella coda del serpente (M-07) | Veloce e versatile | Taglio, combo lunghe | Poco efficace sulle corazze | Atto I |
| **Twin tools** (attrezzi doppi) | Coltello e punteruolo da rilegatore, ago e tranciafilo | Molto veloce, ravvicinata | Rompe le parti rompibili più in fretta | Poca portata, parata difficile | Atto I avanzato |
| **Maul** (maglio) | Maglio da rilegatore, mazza da carpentiere, pestello da cartiera | Lenta e pesante | Abbatte la postura, fa cadere le creature grandi | Lascia scoperti a lungo | Atto II |
| **Flail** (correggiato) | Correggiato da trebbiatura, catena con peso | Colpi ad arco che girano attorno alle guardie | Colpisce più parti insieme, buono contro gli sciami | Difficile da controllare vicino ai muri | Atto II |
| **Hook and line** (uncino e corda) | Arpione da pescatore, rampino | Mischia corta più aggancio a distanza | Aggancia una parte e la tira, apre le creature che fuggono | Danno basso | Atto III |
| **Sling** (fionda) | Fionda di cuoio, fionda a bastone | Distanza, sempre con sé | Colpisce parti lontane, interrompe attacchi caricati, marca le creature | Danno basso | Vertical slice |
| **Crossbow** (balestra) | Balestra da caccia, balestra della Cancelleria | Distanza, colpo pesante | Rompe le parti lontane | Ricarica lenta | Atto II |
| **Shortbow** (arco, 22/12/2026) | Arco dei boscaioli | Distanza, ferisce da lontano | Il tiro più forte dopo la balestra, frecce che si riprendono da terra | Frecce contate, in mano toglie la mischia | Atto II (Cedar Deep) |

**Specifica implementabile.** Nessun pezzo arriva da un lancio di dadi: ognuno ha una fonte fissa, un luogo o un'azione (I-73). Pezzi, statistiche, regole di tag, ricette, consumabili e valuta sono dettagliati come classi Godot e dati in [armi-oggetti-valuta.md](armi-oggetti-valuta.md), con il catalogo in `data/armi-oggetti.json` e lo script di verifica `tools/balance/check_weapons.py`.

#### Com'è fatta un'arma

Ogni arma si compone di tre pezzi più gli innesti. I pezzi si possono smontare e rimontare dagli artigiani o al banco del rifugio.

| Pezzo | Cosa decide | Esempi |
| --- | --- | --- |
| **Head** (testa) | Danno base e tipo di colpo: taglio, punta o botta | Lama di ferro, uncino, testa di maglio, punta d'osso |
| **Haft** (corpo) | Portata, velocità, peso, quindi la stamina per colpo | Asta di frassino, manico corto di quercia, catena |
| **Binding** (legatura) | Stabilità: danno alla postura e tenuta in parata | Cuoio, filo cerato, colla e corda, fascette di ferro |
| **Grafts** (innesti), da 1 a 3 | Una proprietà ciascuno | Una spina dell'hodag, una scaglia, un dono |

Le proprietà sono sempre fisiche: una spina che fa presa, una scaglia che non si impantana, un manico che galleggia. L'unica magia del mondo è l'inchiostro vivo e gli oggetti non si incantano, perché i racconti creano solo creature.

**Tag dei pezzi.** Ogni pezzo e ogni innesto hanno da 1 a 3 tag fisici (affilato, flessibile, pesante, spinato, impermeabile) e il banco applica regole fisse: affilato più flessibile dà un taglio che segue la curva, pesante più spinato aumenta il danno alla postura (I-05). Le combinazioni nascono dalle regole, non da asset nuovi. Le famiglie restano sei, ognuna con un ritmo suo, perché i pezzi non rendano tutte le armi uguali (I-07).

**Tipi di colpo e corazze.** Taglio, punta e botta si confrontano con tre tipi di pelle (morbida, coriacea, corazzata) con moltiplicatori 0,5 / 1 / 2, come consiglia la skill `rpg`: bastano a far scegliere l'arma giusta per la creatura, e lo studio dice quale serve.

#### Da dove vengono armi e pezzi

| Fonte | Cosa dà | Esempio |
| --- | --- | --- |
| **Storia** | Armi uniche con una mossa speciale e una storia | La lama trovata nella coda del serpente delle Eight Vales |
| **Luoghi** | Armi da trovare in tombe e archivi della Chancery, santuari, rifugi | Una balestra della Cancelleria in una torre di guardia |
| **Battaglie** | Tracce lasciate a terra quando si rompe una parte, materiali trovati nelle tane dopo lo scontro | Spina dell'hodag dopo aver rotto le spine del dorso |
| **Doni** | Innesti speciali dalle vie pacifiche | Il dono del kappa dopo l'inchino |
| **Artigiani** | Teste, corpi e legature di grado più alto, in cambio di monete e materiali | Il fabbro di Wyrmcrest forgia una testa d'acciaio |
| **Smontaggio** | Ogni arma trovata si può smontare nei suoi pezzi | La roncola del taglialegna dà un uncino e un'asta |

Ogni arma unica e ogni pezzo hanno una riga di descrizione con la loro storia, scritta come le pagine: chi l'ha fatta, dove è stata trovata.

#### Costruire da zero

Al banco del rifugio o da un artigiano il giocatore sceglie una famiglia, poi combina una testa, un corpo e una legatura compatibili, e infine monta gli innesti. Il gioco mostra subito portata, velocità, danno, postura e proprietà, e permette di provare l'arma su un fantoccio di paglia prima di confermare. Il giocatore può dare un nome all'arma. Le ricette non servono: ogni combinazione compatibile funziona. Le combinazioni migliori le suggeriscono gli artigiani e le note dei pezzi.

Regole che tengono il sistema sano, prese dalle skill `rpg` e `survival-crafting`:

- **Costruire è un'azione unica.** Il gioco controlla prima che ci siano tutti i pezzi, poi li consuma e crea l'arma nello stesso passo.
- **Smontare restituisce tutti i pezzi**, così sperimentare non costa nulla.
- **Le proprietà si sommano per strato, mai a cascata**: due innesti uguali sommano le percentuali, non le moltiplicano, e i numeri non esplodono a fine gioco.
- **Niente usura delle armi.** Riparare sarebbe una corvée; la crescita è nel combinare, non nel mantenere.
- **Ogni pezzo è raggiungibile** dai materiali di inizio gioco o da una fonte della storia: un test controllerà che nessuna arma chieda un pezzo che non si può ottenere.

**Pezzi rodati.** Un pezzo usato a lungo si fa la sua storia: dopo alcuni scontri Wren annota a inchiostro comune una riga sul pezzo ("ha parato il fiato di Tarantasio") e il pezzo guadagna un tratto fisico, come una presa più salda o una tacca che regge un innesto in più (I-58, adattata). Non è magia: gli oggetti non si incantano. Il tratto resta al pezzo anche se l'arma si smonta, così chi tiene la stessa arma è premiato.

#### Cosa porta il giocatore

Due armi da mischia e una a distanza, cambiate in combattimento con un tasto. Tutte le altre armi e i pezzi stanno nella rastrelliera dei rifugi, sempre accessibile alla sosta.

#### Numeri di partenza

Da verificare con un foglio di bilanciamento, come chiede la skill `rpg`:

- Senza vie del racconto, una creatura minore cede dopo 8-15 colpi a parità di equipaggiamento; un Warden dopo 40-70. Con le vie del racconto, la metà o meno.
- La difesa riduce il danno con la formula a rapporto `dmg × K / (K + def)`, così nessuna creatura diventa immune.
- In tutto il gioco il danno di un'arma cresce di circa il 60% con i gradi dei pezzi; il resto della crescita viene dagli innesti e dai Passage.

La **fionda** è sempre con sé, in aggiunta alle due armi da mischia: colpisce parti lontane, interrompe alcuni attacchi caricati e lancia sassi, argilla o palline di colore per marcare una creatura e seguirla. Non esiste altra magia oltre all'inchiostro vivo, quindi niente incantesimi: i poteri sono i Passage (sezione 5).

### Difesa: tre risposte, tre usi

| Difesa | Costo | Uso | Ricompensa |
| --- | --- | --- | --- |
| Schivata | Passo (con lock-on) 15 stamina e 0,2 s di invulnerabilità; capriola 20 e 0,25 s | Uscire dalla traiettoria, riposizionarsi | Una schivata all'ultimo istante (*close dodge*) dà Flow |
| Guardia | Stamina a ogni colpo parato; i colpi pesanti la spezzano | Assorbire attacchi rapidi quando non si può scappare | Nessuna |
| Parata | Finestra di 0,2 s all'inizio della guardia, allargabile nelle opzioni | Rispondere a un attacco letto bene | Grande danno alla postura della creatura, più Flow |

Non tutto si para: gli attacchi delle creature enormi (la coda di Tarantasio, una carica) vanno schivati. La creatura lo segnala con un bagliore diverso prima dell'attacco: bianco per parabile, rosso inchiostro per da schivare.

### Risorse in combattimento

- **Health** (*Ink*): la vita del protagonista. Le ferite sanguinano nero, come dice la trama. Si recupera alla sosta e con le bende o i rimedi.
- **Stamina**: schivata, sprint, guardia, attacchi pesanti. Esiste solo in combattimento: fuori dagli scontri lo sprint non la consuma (I-47). Si ricarica in fretta quando non si spende.
- **Flow**: l'inchiostro del protagonista che si muove quando combatte bene. Cresce con parate, schivate all'ultimo istante e colpi alle parti giuste; serve per i Passage tecnici. Se il Flow è vuoto, un Passage si può usare lo stesso pagando con la vita: il protagonista sanguina inchiostro.
- **Inkweight**: quanto il protagonista è fatto d'inchiostro, in base ai Passage che porta (sezione 5). Con la pioggia forte o in acqua profonda la stamina si ricarica più lentamente.

### Creature: Resolve, postura e parti

Ogni creatura ha due barre, una visibile e una suggerita:

- **Resolve** è la sua volontà di opporsi, mostrata come una riga d'inchiostro che si assottiglia sotto il nome. I colpi la abbassano un poco; le azioni giuste prese dal racconto la abbassano molto (l'inchino al kappa, le acque basse per Tarantasio). Le offese la alzano: colpire un kappa che ha appena ricambiato l'inchino fa risalire la sua Resolve. A zero la creatura smette di opporsi e il giocatore può pronunciare la formula.
- **Postura** non ha una barra: si vede. Quando cede, la creatura barcolla o cade per 3 o 4 secondi, e ogni colpo vale il doppio.

**Lock-on.** Il lock-on aggancia la creatura e, sulle creature grandi, le singole parti: la testa, la coda, le corna. Cambiare parte con lo stick destro è rapido. La camera (Phantom Camera) allarga l'inquadratura con le creature enormi per tenere in vista sia il protagonista sia l'attacco in arrivo.

**Parti rompibili.** Ogni creatura grande ha da 2 a 4 parti rompibili. Rompere una parte fa cadere la postura, toglie o indebolisce un attacco e rivela un appunto sulla creatura. Dalle parti rotte non si staccano materiali da forgia: le creature tornano intere nella pagina. A volte nel terreno resta una traccia (una spina, una scaglia) che vale per il crafting (sezione 6).

**Le righe servono a trovare e affrontare.** Le creature escono dal libro già nella loro forma definitiva (decisione di Valerio, 21 dicembre 2026): la pagina non cambia il corpo né il comportamento. Ogni riga scritta dà a Wren qualcosa di utile: dove e quando trovare la creatura, cosa teme o rispetta, quale parte è il punto debole, come calmarla o come batterla. Il punto debole e le parti rompibili esistono sempre; la riga giusta li rende riconoscibili, evidenziati sotto lock-on. Le creature corrette dal Redactor hanno righe nere sulla loro pagina e nel mondo obbediscono alla Cancelleria; il ruolo della Cancelleria e il segno visibile della correzione sono da chiarire con la trama (conflitto 8).

### Boss a fasi: ogni fase è una riga

I Warden e le creature più grandi sono boss a fasi, e ogni fase corrisponde a una riga della loro pagina. La pagina tagliata di Tarantasio dice "Devours. Fouls the air. Kill." e lo scontro ha tre fasi:

| Fase | Riga | Comportamento | Risposta del giocatore |
| --- | --- | --- | --- |
| 1 | *Devours* | Assalti dalle canne, morsi e affondi rapidi | Leggere le increspature dell'acqua, schivare, colpire la testa dopo l'affondo |
| 2 | *Fouls the air* | Fiato che porta la febbre: nebbia che toglie stamina; la creatura si sposta nella nebbia | Uscire dalla nebbia, usare il fumo o il vento, colpire le sacche del fiato con la fionda |
| 3 | *Kill* | Si getta sulla riva, cariche e colpi di coda non parabili | Attirarla nelle acque basse, dove si incaglia e la postura cede |

Le tre fasi sono tre domande: la prima chiede di leggere i segnali, la seconda di usare il terreno, la terza combina le due (I-55). Le creature minori della terra insegnano i verbi che il Warden chiede: l'hodag insegna la parata, il kappa insegna a usare il racconto al momento giusto, e Tarantasio chiede entrambe le cose (I-56).

Regole per tutti i boss, prese dalle skill `game-bosses` e `design-action-combat`:

- Ogni attacco ha un segnale leggibile alla distanza normale della camera, un momento di impegno da cui non si gira più e una finestra di punizione.
- Il cambio di fase avviene solo alla fine di un'azione, mai a metà attacco.
- Ogni fase cambia la domanda posta al giocatore, ma non rende inutile quello che ha già imparato.
- Nessun attacco è inevitabile, nessun attacco colpisce attraverso le coperture.
- Lo studio fatto prima accorcia lo scontro: chi conosce le acque basse salta quasi tutta la fase 3.

## 4. Il sistema Bestiario

Il Bestiario è il cuore del gioco: è insieme la collezione, il diario della storia, la fonte dei poteri e la scheda del protagonista. Non si colleziona, si scrive: ogni riga che il giocatore ricostruisce gli insegna dove trovare la creatura e come affrontarla, e cambia il Passage che ne ricava. Le 104 creature del bestiario si dividono per indole in 13 benevole, 35 ambigue e 56 ostili (conteggio su `design/bestiary/bestiario.md`).

### Com'è fatta una pagina

Ogni pagina ha la forma già usata nella sceneggiatura del slice (`design/narrative/vertical-slice-script.md`): la riga *As found*, cioè ciò che la Chancery ha lasciato; da 3 a 5 righe di studio; il racconto intero; e, solo per alcuni Warden, due versioni del racconto. Il racconto intero è la scheda del bestiario, senza aggiunte.

| Parte della pagina | Cosa contiene | Come si scrive | Esempio: kappa |
| --- | --- | --- | --- |
| **As found** | Il pericolo, in una-tre parole | È già scritta in living ink | "Drowns." |
| **Righe viste** (*seen*) | Aspetto, tracce, dove vive | Dall'atto I: Wren le scrive con inchiostro comune mentre osserva | "The size of a child. Green, beaked, web-handed, with a shell on its back and a dish of water on its head." |
| **Righe udite** (*heard*) | Cosa teme, rispetta o ama; ciò che la gente racconta | Nell'atto I restano nel taccuino. Dall'atto II si scrivono come *margin notes* in living ink | "Bow to it and it must bow back. The dish empties and its strength goes." |
| **The whole tale** | La storia intera del mito | Dall'atto III, con Rewrite | Il braccio strappato e la ricetta della medicina |
| **Versions** | Varianti vere dello stesso mito | Scelta al momento del Rewrite | Non ne ha. Tarantasio ne ha due: i barcaioli e la nonna di Pim |

Le righe si scoprono come **appunti** nel taccuino. Un appunto è un fatto preciso, con la sua fonte: "Pim's gran: it fears those who drain the marsh". Un appunto visto diventa subito una riga vista; un appunto udito aspetta l'atto II per diventare una margin note.

**Righe mancanti.** Sulla pagina ogni riga non ancora scritta è un segnaposto bianco che dice solo la sua categoria: aspetto, luogo, abitudine, paura o rispetto, racconto. Indica dove guardare, non cosa fare, e non diventa mai una lista di compiti (I-38).

### Come si scrive una riga: più vie per ogni riga

Ogni riga ha almeno due vie per essere scritta, così il giocatore sceglie il suo stile: chi studia, chi combatte, chi parla (idee I-01, I-34, I-35 di `docs/IDEAS.md`).

| Via | Come funziona | Esempio: hodag |
| --- | --- | --- |
| **Osservare** | Guardare la creatura senza farsi vedere mentre compie un'abitudine | Lo si vede evitare chi taglia gli alberi |
| **Dedurre** | Collegare due appunti del taccuino; il libro conferma se il collegamento è giusto | "Odore nauseante" + "versi nel bosco tagliato" → la riga sull'odore che lo precede |
| **Combattere** | Rompere una parte, parare un attacco preciso, usare il terreno o l'esca giusta scrive una riga *vista in battaglia* | Rompere le spine del dorso scrive la riga sulle spine |
| **Ascoltare** | Un racconto della gente o un testo trovato in un luogo | Il cartello della fiera nella taverna |

Le righe dedotte da appunti visti e le righe viste in battaglia valgono come righe viste: si scrivono subito in inchiostro comune. Quelle che nascono da un racconto restano righe udite fino all'atto II. Ogni appunto è un fatto diverso, mai un contatore come "osserva 5 volte" (I-16).

**Conferma a blocchi.** Per le pagine dei Warden il libro conferma i collegamenti solo a blocchi di tre, così non si indovina a tentativi (I-32, adattata). Per le creature minori, che hanno 3-5 righe, la conferma è immediata: un blocco di tre coprirebbe quasi tutta la pagina e renderebbe meno chiaro come si riempie, che è una delle quattro domande del slice.

### Gli stati della pagina

La pagina di una creatura passa per questi stati. La creatura nel mondo resta sempre la stessa: gli stati riguardano solo ciò che il giocatore sa e ha scritto.

| Stato | Cosa vede il giocatore sulla pagina | Atto |
| --- | --- | --- |
| Unknown | Pagina vuota, con un'impronta sbiadita della sola riga *As found* | Sempre |
| Sighted | Uno schizzo della creatura sulla pagina | Sempre |
| Studied | Appunti nel taccuino, righe ancora da scrivere | Sempre |
| Catalogued | Pagina ufficiale: la riga *As found* in living ink, le righe viste in inchiostro comune, segnaposto per le righe mancanti | Dall'atto I |
| Annotated | Righe aggiunte dal giocatore, nella sua grafia | Dall'atto II |
| Rewritten | Pagina completa, miniata e a colori | Dall'atto III |
| Redacted | Righe nere sopra il testo: una creatura corretta dal Redactor | Dalla fine dell'atto I |
| Returned | Solo per i Warden: la creatura torna alla sua terra, la pagina resta come ritratto | Atto III |

Questi sono **stati della pagina**, cioè di ciò che il giocatore ha scritto o la Cancelleria ha tolto, non del corpo della creatura: la creatura ha una sola forma, quella intera (D-046). "Guardian" è invece una *parola* che Wren scrive sulla pagina al posto di "Terrible" (atto III); **Warden** è il ruolo di una creatura legata a una terra. I due non si scambiano.

### I tre gesti

I gesti sono quelli della trama, uno per atto. Ognuno vale sia per le pagine nel libro sia per una creatura che il giocatore ha davanti, perché l'inchiostro vivo non agisce a distanza: servono la pagina in mano e la creatura davanti (o la sua pagina nel libro).

1. **Catalogue** (atto I). Quando la Resolve della creatura arriva a zero, il giocatore tiene premuto il tasto e pronuncia la formula per 2 secondi: "What is told takes shape. What is written stays. [Name]. Stay." Se viene colpito, la formula si interrompe. La creatura torna sulla pagina con la riga *As found* più le righe viste che Wren ha scritto con inchiostro comune. Quelle righe aiutano il giocatore ma non cambiano la creatura, e il Redactor può cancellarle, come succede all'hodag nel slice. Il Passage arriva nella forma più aggressiva. Costa niente.
2. **Annotate** (atto II). Alla sosta, o durante un incontro quando la creatura è ferma o distratta, il giocatore scrive una riga udita come margin note in living ink. Costa 1 goccia per riga. La riga dà subito un'informazione nuova sulla creatura e il Passage cambia forma. La creatura non cambia: è già intera.
3. **Rewrite** (atto III). Con le righe udite tutte scritte, il giocatore riscrive la pagina con il racconto intero e, se ci sono, sceglie la versione. Costa da 3 a 5 gocce. La pagina è completa e il Passage arriva alla forma piena. Per un Warden, il giocatore decide se tenerlo nel libro o restituirlo alla sua terra.

Le riscritture della storia principale (Tarantasio in M-09, l'Autore in M-13) non consumano la scorta, come già stabilito in `design/narrative/missioni.md`, così il giocatore non resta mai bloccato.

### Le quattro vie: caccia, prova, patto, inseguimento

Tutte le vie portano allo stesso punto, la Resolve a zero, ma ci arrivano in modo diverso. La via principale dipende dall'indole, come già fissato nelle regole delle schede (`design/narrative/regioni-e-creature.md`).

| Via | Per chi | Come abbassa la Resolve | Esempio nel vertical slice |
| --- | --- | --- | --- |
| **Hunt** (caccia) | Ostili e corrette | Combattimento, terreno, strumenti. Le azioni del racconto valgono come colpi forti | Hodag: scontro diretto, oppure trappola nel bosco tagliato |
| **Trial** (prova) | Benevole | Il giocatore dimostra di conoscerle: le segue senza farsi vedere, porta ciò che amano, risponde alle loro domande con gli appunti giusti | Uomo selvatico: niente scontro, solo dialogo e scelta |
| **Pact** (patto) | Ambigue | Un servizio, un'offerta, un enigma, un gesto rispettoso. La lotta è possibile ma lenta, e alcune la amano | Kappa: l'inchino, oppure la lotta corpo a corpo |
| **Chase** (inseguimento) | Creature che fuggono | Raggiungerle, chiudere le vie di fuga, prevedere dove andranno | Nessuna nel slice; l'akhlut della Floe |

**Patto, esiti e inseguimenti.** Il patto non è un menu: è offrire la cosa giusta al momento giusto, e la creatura reagisce in modo visibile, come il kappa che si inchina quando apre il piatto d'acqua (I-53). Ogni creatura ambigua ha almeno due esiti veri, per esempio patto o lotta, e l'esito finisce nel registro di fatti (I-54). L'inseguimento è un puzzle di percorso, non di velocità: la creatura che fugge segue un percorso legato alle sue abitudini, e chi l'ha studiata la intercetta (I-57).

Le creature benevole devono poter dire la loro prima di rientrare (`trama.md`, revisione critica). In pratica, prima della formula una creatura benevola o ambigua parla, o si esprime con un gesto, e il giocatore può scegliere di non catalogarla. È così che funziona la scelta sull'uomo selvatico.

### Consultare il Bestiario

Gli incontri del slice (fasi, segnali, azioni del racconto, esiti) e il Bestiario come classi Godot sono specificati in [incontri-e-bestiario.md](incontri-e-bestiario.md), con i dati in `data/incontri-slice.json` e lo script `tools/balance/check_encounters.py`. Gli incontri di Cedar Deep (leshy, squonk, curupira, basajaun, Ḫumbaba) sono in [incontri-cedar-deep.md](incontri-cedar-deep.md), con i dati in `data/incontri-cedar-deep.json`. Le creature comuni delle prime due terre (anguana, rusalka, cuero, mapinguari, volpe a nove code) sono in [incontri-comuni.md](incontri-comuni.md), con i dati in `data/incontri-comuni.json`. Quelle delle terre 3-7 (Hollow Plains, Eight Vales, Narrows, Floe, Scrivenhold) sono in [incontri-terre-successive.md](incontri-terre-successive.md), con i dati in `data/incontri-terre-successive.json`. Le regole non letali dei boss e il bilancio di stamina e danni di Wren sono in [boss-non-letali.md](boss-non-letali.md), verificati da `tools/balance/check_boss_budget.py`. Il nunda, ultimo scontro di Scrivenhold, è in [boss-nunda.md](boss-nunda.md).

Il Bestiario si apre come un libro vero, con le pagine che si girano. È diviso per terra, poi per ambiente, come il bestiario di design.

- **La pagina** mostra il disegno della creatura (un abbozzo dove la pagina è tagliata, completo dove le righe ci sono), le righe scritte, gli appunti in attesa nel taccuino e il Passage con le sue tre forme.
- **Le voci a confronto**: dall'atto II, dove esistono, il giocatore vede la descrizione ufficiale, le sue annotazioni, le correzioni del Redactor e le brutte copie della Compilatrice. Confrontarle racconta la trama, come previsto in `trama.md`.
- **La nota del curatore**, separata e in un'altra grafia, indica il mito reale e la fonte. Serve al rispetto culturale e ai crediti, senza rompere il mondo.
- **La lettura ad alta voce**: ogni pagina si può ascoltare letta dal protagonista. È la lettura alla sosta e anche una funzione di accessibilità.
- **La pagina del protagonista** è la scheda del personaggio: quasi bianca, con le sole note a margine, fino alla brutta copia del capitolo 8.

### Creature buone, neutre e cattive

L'indole non è un numero e non cambia: viene dal mito, e la trama non la contraddice mai. Una creatura che nel mito uccide resta letale anche con la pagina completa. Cambia solo come il giocatore la affronta e cosa ne ricava.

| Indole | Comportamento da mutilata | Comportamento da completa | Cosa perde il giocatore se usa la forza |
| --- | --- | --- | --- |
| Benevola | Confusa e diffidente, attacca solo se provocata | Guida, insegna, a volte rientra nel libro da sola | La sua fiducia, il suo insegnamento, e un fatto registrato che torna nel finale |
| Ambigua | Ridotta alla sua riga di pericolo | Reagisce alle offese e rispetta chi la rispetta | Tempo, e la forma del Passage legata al patto |
| Ostile | Feroce e cieca | Ancora pericolosa, ma con segnali e debolezze del mito | Niente: la caccia è la via giusta |
| Corretta | Più povera, più feroce, obbedisce al Redactor | Dopo aver sciolto la correzione torna allo stato di prima | Non c'è altra via che lo scontro |

Le conseguenze sono fatti precisi, non un punteggio: quali pagine sono intere, quali Warden sono tornati, come sono stati trattati Tessel e il Redactor. È la regola della trama, e vale anche per il design.

## 5. Passage: i poteri delle creature

Un Passage è una riga della pagina che resta addosso al protagonista quando una creatura torna nel libro attraverso di lui. Non è la creatura che combatte al suo posto e non si richiama: è una tecnica, un modo di muoversi o un senso in più, come dice la trama. Si vede sul corpo del protagonista come una riga di scrittura sulla pelle, che si accende quando la usa.

### Tre tipi

| Tipo | Cosa dà | Come si usa | Esempio |
| --- | --- | --- | --- |
| **Technique** (tecnica) | Una mossa di combattimento, a volte con un uso fuori dal combattimento | Tasto del Passage, costa Flow | Kappa, *River grip*: sbilancia una creatura, oppure tira Wren oltre un breve tratto d'acqua |
| **Stride** (movimento) | Un modo di muoversi | Sempre attivo, o legato a un'azione di movimento | Bakunawa: nuotare sotto la superficie e risalire con un balzo |
| **Sense** (senso) | Una percezione | Sempre attivo, oppure tenendo premuto il tasto di esame | Uomo selvatico, se catalogato: tracce fresche visibili da lontano |

### Tre forme, una per gesto

Ogni Passage ha tre forme, che seguono lo stato della pagina. La forma cambia da sola quando la pagina cambia: non serve comprarla o potenziarla. La via con cui Wren ha vinto (caccia, prova, patto, inseguimento) sceglie tra due varianti della forma, quando la creatura ne ha due: il *Keeper's ward* di Ḫumbaba protegge dopo il patto e spaventa dopo la forza.

| Forma | Pagina | Carattere | Hodag: *Bellow* | Kappa: *River grip* | Tarantasio: *Marsh breath* |
| --- | --- | --- | --- | --- | --- |
| **Catalogued** | *As found* | Aggressiva e semplice | Un ruggito che fa barcollare chi è vicino e mette in fuga le creature piccole | Sbilancia una creatura (danno alla postura), oppure tira Wren oltre un breve tratto d'acqua | Una nube di febbre che rallenta e indebolisce le creature dentro |
| **Annotated** | Righe udite scritte | Cambia secondo le righe scritte | Il ruggito stana anche le creature nascoste | In acqua la presa non costa Flow e la stamina si ricarica | La nube segue le acque basse e dura il doppio lì |
| **Rewritten** | Racconto intero | Forma piena: unisce le precedenti e aggiunge un effetto | Dopo il ruggito resta un odore che le creature evitano: una zona sicura | Una volta per sosta, *the promised remedy* guarisce del tutto, come la medicina del racconto | Cambia con la versione scelta: cavaliere, più danno; sant'uomo, la nube protegge Wren dalla febbre degli altri |

Con l'annotazione la direzione della forma dipende da quali righe il giocatore ha scritto per prime: per esempio, scrivere prima la riga su cosa teme e poi quella su cosa ama dà una forma diversa dall'ordine inverso. Questo dà al Bestiario di ogni giocatore un carattere suo, come la trama chiede con le versioni che non coincidono. Per contenere il lavoro, la regola vale solo per i Warden; per le altre creature c'è una forma annotata sola.

### Slot e Inkweight

Il protagonista porta i Passage nella propria pagina, e la sua pagina ha poco margine. I Passage si cambiano solo alla sosta, durante la lettura.

- **Slot.** All'inizio: 1 Technique, 1 Stride, 1 Sense. Un quarto slot libero (*margin*) si apre a 4 pagine complete, un quinto a 12, un sesto a 24 (una pagina è completa quando tutte le sue righe sono scritte; vedi [armi-oggetti-valuta.md](armi-oggetti-valuta.md) §12).
- **Inkweight.** Ogni Passage pesa da 1 a 3, secondo la taglia della creatura (piccola 1, grande 2, enorme o colossale 3). La somma decide quanto il protagonista è fatto d'inchiostro:

**Kit di caccia.** Alla sosta il giocatore può salvare un assetto per creatura (armi, Passage, strumenti). La pagina suggerisce un assetto solo in base alle righe già scritte (I-60).

| Inkweight | Effetto con tempo sereno | Effetto con pioggia forte o in acqua profonda |
| --- | --- | --- |
| Leggero (fino a 4) | Nessuno | Stamina −10% |
| Medio (5-8) | Passage tecnici con +15% di effetto | Stamina −25%, la vita cala piano |
| Pesante (9 o più) | Passage tecnici con +30% di effetto | Stamina −50%, la vita cala, la formula è più lenta |

È il costo che la bibbia narrativa dà ai Passage: nessun prezzo in monete, ma più pagine tieni, più sei fatto d'inchiostro, e la pioggia forte indebolisce chi è fatto d'inchiostro. Il giocatore sceglie tra potenza e sicurezza secondo il meteo e il terreno, senza che il gioco lo punisca per aver scelto.

### Costi e sinergie

**Costi.** I Passage tecnici costano Flow (da 25 a 100 su 100, secondo la forza). Senza Flow si paga con la vita. Stride e Sense non costano nulla ma pesano sull'Inkweight. Il **living ink** non si spende per usare i Passage: serve solo a scrivere (annotare e riscrivere), perché è la risorsa più rara del mondo e non si crea.

**Sinergie.** Le sinergie nascono dall'ambiente del mito, non da tabelle di bonus. Sono poche e leggibili, una coppia per terra al massimo:

- **Stessa terra.** Due Passage della stessa terra nello stesso set danno un piccolo effetto legato al luogo: a Stillmere, muoversi nell'acqua bassa non rallenta.
- **Combinazioni di gesti.** Un Sense che rivela le parti nascoste rende più forte una Technique che rompe le parti. Il gioco lo suggerisce con una riga sulla pagina del protagonista, mai con un numero.
- **Contro le creature corrette.** I Passage in forma Rewritten fanno danno doppio alle creature corrette: la pagina completa scioglie meglio la correzione.

### Passage dei Warden

I Warden lasciano Passage più grandi, che cambiano il modo di giocare e aprono zone, come gli strumenti chiave di un metroidvania ma presi dal mito. Sono lo spazio giusto per l'aumento di vita e stamina: ogni Warden con la pagina riscritta aggiunge un segmento di vita (vedi sezione 6).

| Warden | Tipo | Forma Catalogued (idea) | Cosa apre |
| --- | --- | --- | --- |
| Tarantasio | Technique | *Marsh breath*: una nube di febbre che rallenta le creature | Attraversare le zone di febbre |
| Ḫumbaba | Sense | I sette splendori: vedere da lontano chi entra nel proprio territorio | Trovare le creature che si nascondono |
| Khodumodumo | Stride | Inghiottire terreno: scavare passaggi sotto ostacoli bassi | Le gallerie delle Hollow Plains |
| Yamata no Orochi | Technique | Otto colpi in sequenza, uno per testa | Spezzare i portali di pietra |
| Bakunawa | Stride | Nuotare sotto la superficie e risalire con un balzo | Le grotte marine dello Stretto |
| Akhlut | Stride | Passare da terra ad acqua senza fermarsi | Le zone di ghiaccio rotto |
| Nue | Sense | Sentire le creature malate o corrette nelle città | Le strade nascoste di Scrivenhold |

Le idee per i Warden diversi da Tarantasio sono da verificare con le schede del bestiario quando quelle terre entreranno in produzione.

## 6. Progressione, equipaggiamento, crafting ed economia

Il gioco non ha livelli né punti esperienza. Il protagonista cresce in quattro modi, tutti visibili nel mondo o nel libro: più Passage, forme migliori dei Passage, equipaggiamento migliore, più vita e stamina dai Warden. Così il pilastro *Know before you hunt* regge: nessuna creatura diventa facile solo perché il giocatore ha passato ore a combattere altrove.

### I quattro assi di crescita

Dal 22/12/2026 c'è un quinto asse, l'albero delle abilità senza livelli (D-057): vedi [piano-inventario-abilita-collezionabili.md](piano-inventario-abilita-collezionabili.md) §3.

| Asse | Cosa cresce | Da dove viene | Quanto pesa |
| --- | --- | --- | --- |
| Ampiezza | Numero di Passage e di slot | Creature riportate | Molte opzioni, nessun numero più alto |
| Profondità | Forma dei Passage | Annotare e riscrivere le pagine | È la crescita principale |
| Equipaggiamento | Danno, difesa, resistenze | Crafting dagli artigiani | Crescita numerica contenuta: circa +60% di danno in tutto il gioco |
| Resistenza | Vita e stamina | Un segmento di vita per ogni Warden riscritto, uno di stamina per ogni santuario vuoto completato | 7 segmenti di vita e 7 di stamina in tutto |

### Equipaggiamento

L'equipaggiamento resta semplice, per contenere modelli e bilanciamento:

- **Armi**: due da mischia e una a distanza, scelte tra molte armi trovate o costruite pezzo per pezzo (sezione 3). Ogni pezzo ha 4 gradi di qualità.
- **Mantello rilegato** (*bound coat*): l'armatura, fatta di cuoio, carta oleata e cuciture. 4 gradi, più 3 varianti per le resistenze (acqua, febbre, freddo).
- **Kit del rilegatore** (*binder's kit*): fionda, esche, fumo, bende, strumenti per le trappole. Si ricarica alla sosta, entro un limite per oggetto.
- **Niente amuleti magici.** L'unica magia del mondo è l'inchiostro vivo, quindi non esistono oggetti incantati.

### Crafting: cosa le creature lasciano, non cosa si stacca da loro

Qui c'è un punto da decidere (vedi sezione 10). La ADR 0002 dice di usare ciò che si ricava dalle creature per crescere ed equipaggiarsi; la trama, per evitare Monster Hunter, dice che dalla creatura si ricava un Passage, non pezzi. La proposta tiene insieme le due cose con una regola semplice: **le creature non muoiono e tornano intere nel libro, quindi non si staccano parti dai loro corpi.** Il crafting usa tre fonti:

| Fonte | Esempi | Come si ottiene |
| --- | --- | --- |
| **Materiali del mondo** | Canne, giunchi, cuoio, ferro, resina, colla, filo, carta | Raccolta, acquisto, ricompense delle missioni |
| **Tracce** (*traces*) | Una spina persa dall'hodag, una scaglia rimasta nel fango, il pelo impigliato nei rovi | Si trovano seguendo le tracce e rompendo le parti in combattimento; ogni creatura ne lascia poche e in modo limitato |
| **Doni** (*gifts*) | La ricetta della medicina del kappa, una ghirlanda della rusalka placata | Vengono solo dalle vie pacifiche: prova e patto |

Ogni ricetta ha un nome e una storia, presa dal mito quando c'è: la ricetta del kappa nasce dal suo racconto. Il crafting si fa dagli **artigiani dei villaggi** (il barcaiolo che fa le pertiche, il fabbro della rocca, la conciatrice) e al **banco del rifugio** per le cose piccole: esche, bende, fumo, munizioni della fionda. Non c'è una forgia unica: ogni terra ha i suoi artigiani e le sue ricette, così il crafting racconta la terra.

L'inchiostro comune, la carta e il filo servono anche a riparare il Bestiario. Il living ink invece non si fabbrica mai: si recupera solo sciogliendo le correzioni del Redactor (regola 7 del mondo).

### Economia

La proposta è un'economia piccola, con una moneta sola e poche uscite. Le ricompense principali restano quelle di `design/narrative/missioni.md`: Passage, living ink, appunti e oggetti del mestiere.

| | Entrate (*faucets*) | Uscite (*sinks*) |
| --- | --- | --- |
| **Monete** (*chancery marks*, nome provvisorio) | Paga della Chancery per ogni pagina catalogata negli atti I e II; vendita di materiali trovati; ricompense di alcune secondarie | Crafting presso gli artigiani, barcaioli e carri per il viaggio rapido, cibo, riparazioni, pedaggi |
| **Living ink** | Correzioni sciolte (da 2 a 4 gocce per creatura corretta); alcune missioni di fazione | Annotare (1 goccia per riga), riscrivere (3-5 gocce) |
| **Appunti** | Osservazione, racconti, santuari, archivi | Si consumano scrivendo le righe |
| **Tracce e doni** | Seguire le creature, vie pacifiche | Ricette di crafting |

La paga per pagina della Chancery è un pezzo di storia: nell'atto I il protagonista guadagna catalogando, cioè facendo il lavoro della Cancelleria. Nell'atto III, quando restituisce i Warden, la paga si ferma e il giocatore sente il prezzo della sua scelta. Le monete restano poche per tutto il gioco: servono a sbloccare comodità e gradi di equipaggiamento, mai Passage o righe.

Gli acquisti sono pochi e importanti: ogni terra ha un artigiano principale con due o tre oggetti costosi, e ogni acquisto è una scelta che finisce nel registro di fatti (I-59, adattata: nel vertical slice c'è solo il barcaiolo).

**Bilancio del living ink.** In tutto il gioco ci saranno circa 25 creature corrette, per circa 75 gocce. Annotare tutte le creature principali di sei terre ne costerebbe circa 110. Il giocatore può quindi completare circa due terzi di ciò che vorrebbe: deve scegliere quali pagine scrivere, che è una scelta con un significato. I numeri vanno verificati con `/balance-check` quando le creature delle terre successive saranno definite.

## 7. NPC, quest, fazioni e conseguenze

Le missioni sono già scritte in `design/narrative/missioni.md` (14 principali, 3 di fazione, 17 secondarie) e registrate in `docs/quest-registry.md`. Questa sezione fissa le regole di sistema che le fanno funzionare, senza cambiarne il contenuto.

### Come arriva una missione

- **Niente bacheca.** Le missioni nascono da persone e luoghi: un barcaiolo spaventato, una lavandaia curiosa, un santuario vuoto. È anche una distanza voluta da Monster Hunter.
- **Il taccuino è il diario delle missioni.** Ogni missione è una pagina del taccuino con chi l'ha data, cosa si sa e gli appunti raccolti. Non ci sono frecce verso l'obiettivo: ci sono zone sulla mappa e frasi della gente.
- **Al massimo 3 secondarie in evidenza.** Le altre restano nel taccuino. Tutte si possono abbandonare e riprendere da chi le ha date, come previsto nella verifica dei blocchi.
- **Ogni principale e di fazione ha almeno due vie**, come già scritto.

### Le conseguenze: un registro di fatti

Le scelte non hanno un contatore. Il gioco tiene un **registro di fatti** (*facts database*): ogni scelta che conta scrive un fatto preciso, e dialoghi, mondo ed epilogo leggono quei fatti. È la tecnica consigliata dalla skill `narrative-and-quest-design`, ed è la regola della trama.

| Esempio di fatto | Scritto da | Letto da |
| --- | --- | --- |
| `wild_man.catalogued = true/false` | Scelta in M-04 | Capitolo 9, S-AQ3, epilogo |
| `tarantasio.version = knight/holy_man` | M-09 | Aspetto e comportamento di Tarantasio, epilogo |
| `anguana.name_revealed = true/false` | S-AQ2 | Presenza dell'anguana al torrente, Passage o alleata |
| `tessel.trust` (insieme di fatti: aiutata in F-02, appoggiata in F-03) | F-02, F-03 | Chi legge la pagina nel finale |
| `redactor.shown_full_page = true/false` | Scontri e dialoghi con il Redactor | Destino del Redactor nel finale |
| `warden.<terra>.returned = true/false` | Atto III | Aspetto della terra, epilogo |

La **fiducia** di Tessel, di Calla e dei capifamiglia non è un numero visibile: è l'insieme dei fatti registrati con loro. Un personaggio reagisce a fatti che il giocatore ricorda di aver fatto.

**Le conseguenze si vedono due volte**, come chiede la trama: subito (una battuta, un cambiamento nel villaggio) e più avanti (un ritorno nella storia o nell'epilogo).

### Fazioni

Le fazioni sono quelle di `docs/world-lore.md`. Non c'è una barra di reputazione per fazione: ogni fazione reagisce a pochi fatti chiari.

| Fazione | Cosa le importa | Effetto in gioco |
| --- | --- | --- |
| Ufficio del Redactor | Elenchi completi, creature catalogate | Paga, living ink in F-01, accesso agli archivi; nell'atto III diventa ostile se i Warden vengono restituiti |
| Vecchi archivisti | Che nessuno scopra i tagli | Maestro Bren dà chiavi e registri; aiuto discreto |
| Quelli del filo (*the Unbound*) | Creature liberate | Rifugi in più, informazioni sui Warden, la scelta di F-03 |
| Signori delle terre | Potere e sicurezza della propria gente | Ognuno ha una creatura corretta; risolverla cambia il rapporto con il signore |

### NPC e dialoghi

- **Dialogue Manager** per tutti i dialoghi, con condizioni lette dal registro di fatti. La skill `gd-narrative-design` ha lo script `dialogue_audit.py` per controllare fatti mai usati, salti rotti e rami irraggiungibili: va usato prima di ogni commit di dialoghi.
- **I racconti sono dialoghi che lasciano appunti.** Quando un personaggio racconta un pezzo del mito, nel taccuino compare l'appunto con il suo nome come fonte. Se due persone dicono cose diverse, compaiono due appunti che non coincidono: è così che nascono le versioni.
- **Risposte che usano ciò che si sa.** Nelle prove e nei patti il giocatore risponde scegliendo un appunto dal taccuino, non una frase scritta. Una risposta sbagliata alza la Resolve della creatura, ma non chiude la via.
- **Routine leggere.** Gli NPC dei villaggi hanno 2 o 3 posti nella giornata (casa, lavoro, osteria) e una reazione alle creature notturne. Niente simulazione completa della vita.
- **Compagno di viaggio.** Pim segue il protagonista in alcune scene come personaggio di storia, non come alleato in combattimento.

## 8. UI/UX e accessibilità

L'interfaccia è carta, inchiostro e filo, come il mondo: il Bestiario e il taccuino sono oggetti veri del protagonista, e l'HUD a schermo è minimo. Il gioco ha molto testo, quindi leggibilità e lettura ad alta voce sono requisiti, non extra.

### HUD

| Elemento | Dove | Quando si vede |
| --- | --- | --- |
| Vita e stamina | In basso a sinistra, come una riga d'inchiostro e una di grafite | Sempre in combattimento; fuori, solo quando cambiano |
| Flow | Sopra la vita, come una goccia che si riempie | In combattimento |
| Inkweight e meteo | Un'icona accanto alla vita, solo con pioggia forte o acqua profonda | Quando ha effetto |
| Resolve della creatura | Sotto il nome, in alto al centro | Quando la creatura è agganciata o in combattimento |
| Bussola | In alto | Sempre, con i soli segni del giocatore |
| Strumenti rapidi | In basso a destra | Quando si cambia strumento |
| Appunto nuovo | Una nota a margine che compare e si ritira | Quando si scopre un appunto |

Nessuna minimappa, nessun numero di danno di default (attivabili nelle opzioni), nessun punto esclamativo sulle teste.

### Schermate principali

1. **Bestiario.** Il libro aperto: pagina a destra, indice per terre a sinistra, appunti in attesa a margine. Si annota trascinando un appunto su una riga. Si riapre sempre sull'ultima pagina letta, e un tasto salta alla pagina della creatura che si scalda più vicino (I-37).
2. **Taccuino.** Missioni, appunti non ancora scritti, racconti raccolti con le fonti.
3. **Mappa.** Il foglio della Chancery con i disegni del protagonista e le zone dei racconti.
4. **La pagina del protagonista.** Scheda del personaggio, slot dei Passage, equipaggiamento; quasi bianca fino al capitolo 8.
5. **La lettura alla sosta.** Schermata del rifugio: leggere le pagine (salvataggio e riposo), cambiare i Passage, annotare, craftare le cose piccole, far passare il tempo fino all'alba o alla notte.

La pagina del protagonista resta quasi bianca fino al capitolo 8, ma le sue note a margine cambiano con lo stile di gioco: chi studia, chi combatte, chi fa patti trova righe diverse ("Bows before it strikes"). È un'identità che cresce senza livelli e non tocca il twist, perché Wren continua a non poter leggere la propria pagina (I-61, adattata).

La sosta è breve e sempre uguale: leggere, salvare e cambiare i Passage richiede meno di due minuti, e il rifugio non è mai una base da gestire (I-21).

### Salvataggio

La lettura alla sosta è il salvataggio principale, come vuole la trama. Per non far perdere progressi, il gioco salva anche in automatico all'uscita e dopo ogni creatura riportata, in uno slot separato. Se il protagonista sbiadisce, torna all'ultimo rifugio letto senza perdere appunti né Passage. Perdere una caccia non ferma il gioco: la creatura fugge in un'altra parte del suo territorio, recupera metà della Resolve persa, e il taccuino registra una riga su come è andata (I-33).

Se Wren cade in combattimento si rialza dove stava prima che la creatura se ne accorgesse, non all'ingresso della terra; dopo un attimo il salto accorcia l'attesa (I-158). Il controller vibra su colpi, parate e schivate perfette, con un cursore nelle "pagine a matita" (I-161).

### Accessibilità

Requisiti da copiare in `design/accessibility-requirements.md` quando si scriverà la specifica UX completa:

- **Segnali d'attacco ridondanti.** Ogni segnale (parabile o da schivare) ha colore, forma e suono diversi.
- **Testo.** Tre dimensioni di testo, un font ad alta leggibilità per chi ha la dislessia come opzione per la grafia delle pagine, sfondo opaco dietro i sottotitoli.
- **Lettura ad alta voce.** Le pagine del Bestiario e gli appunti si possono ascoltare. È coerente con la storia: il protagonista legge ad alta voce.
- **Comandi.** Rimappatura completa, tenere premuto o premere una volta per guardia, sprint e mira, lock-on assistito.
- **Combattimento: "pagine a matita"** (I-102). Al posto dei livelli di difficoltà, quattro cursori: finestre di parata e schivata fino a ×2, velocità di rottura della postura, danni subiti fino al 25%, velocità della partita fino al 70%. Nessun contenuto è bloccato da queste opzioni.
- **Segnali visibili senza audio** (I-97, I-98). I suoni importanti hanno un sottotitolo con la direzione ("[low rumble, left]", "[water parts, ahead]"), e un indicatore sul bordo dello schermo mostra da dove arriva un attacco, con il colore e la forma del segnale. È acceso, si spegne nelle Pagine a matita e non cambia il combattimento di base.
- **Preset** (I-99). Tre preset (vista, udito, movimento) proposti al primo avvio e dopo la prima caccia persa; impostano in blocco testo, contrasto, sottotitoli, indicatori, scosse e finestre, e ogni voce resta regolabile.
- **Audio** (I-104). Quattro cursori (Musica, Effetti, Voce, Ambiente) e audio mono.
- **Movimento e camera.** Riduzione di scossoni e sfocature di movimento, campo visivo regolabile.
- **Indizi di studio.** Opzione che evidenzia le tracce e le abitudini osservabili, per chi non riesce a cogliere dettagli visivi piccoli.

## 9. Scope: vertical slice e gioco completo

Il vertical slice è quello già fissato in `design/narrative/vertical-slice.md`: prologo ridotto più atto I a Stillmere, da 60 a 90 minuti, con hodag, kappa e Tarantasio. Questa sezione dice quali meccaniche servono per farlo, e quali aspettano. Il criterio è uno sviluppatore solo: ogni sistema del slice deve rispondere a una delle quattro domande del documento del slice.

### Meccaniche: cosa entra nel slice

| Sistema | Nel vertical slice | Rimandato al gioco completo |
| --- | --- | --- |
| Movimento | Corsa, sprint, salto basso, scavalco, nuoto, poche superfici da arrampicare; viaggio rapido tra i rifugi come dissolvenza con i barcaioli | Barchino, traversal delle altre terre, Passage di movimento dei Warden |
| Mappa ed esplorazione | Mappa disegnata, bussola con segni, 2 rifugi, luce fissa per scena (D-032), nebbia | Pioggia forte e suo effetto (dall’atto II), viaggio rapido esteso, routine degli NPC |
| Tracciamento | Rumors, signs, pagina che si scalda, osservazione con appunti | Passage di senso, inseguimenti |
| Combattimento | Famiglia Pole (pertica e roncola in asta, trovata nel bosco tagliato), fionda, banco per smontare e rimontare tre pezzi, un innesto (spina dell'hodag), schivata, guardia, parata, lock-on, Resolve, postura, parti rompibili | Le altre cinque famiglie, armi uniche della storia, artigiani, numeri di danno opzionali |
| Boss | Tarantasio a 3 fasi | Gli altri Warden |
| Creature | Hodag (caccia, due vie), kappa (patto o lotta), uomo selvatico (dialogo e scelta), hodag corretto (solo scena) | Tutte le altre; il kelpie corretto e M-03 |
| Bestiario | *As found*, righe viste in inchiostro comune, catalogare, la pagina che si riempie, la nota del curatore, la pagina del protagonista quasi bianca | Annotare e riscrivere, versioni, confronto con le brutte copie |
| Passage | *Bellow* (hodag) e *River grip* (kappa) in forma Catalogued; *Marsh breath* solo sulla pagina, 3 slot, Inkweight base | Forme Annotated e Rewritten, slot extra, sinergie |
| Progressione | Un grado di testa e di mantello in più dal barcaiolo | Equipaggiamento completo, segmenti dai Warden |
| Crafting ed economia | Banco del rifugio per esche e bende; una ricetta dono (il rimedio del kappa) | Artigiani, monete, paga della Chancery |
| Living ink | Assente come risorsa | Tutto il sistema |
| Quest e fatti | M-00 ridotta, M-01, M-02, M-04; registro di fatti con la scelta sull'uomo selvatico | Fazioni, secondarie |
| Salvataggio | Lettura alla sosta più autosalvataggio | Pagina che si allenta |
| Accessibilità | Rimappatura, sottotitoli, dimensione del testo, finestre allargabili, segnali ridondanti | Il resto della lista |

### Ordine di costruzione consigliato

1. **Prototipo di combattimento grigio.** Il protagonista con il bastone contro un hodag fatto di cubi in un'arena piatta: schivata, parata, Resolve, postura, una parte rompibile. È il rischio più grande e va provato per primo, come dice anche la ADR 0002.
2. **Lo studio.** Osservazione nascosta, appunti nel taccuino, catena di tracce verso la tana.
3. **La pagina.** Bestiario con *As found* e righe viste, la formula, la creatura che rientra, il Passage che arriva.
4. **Il patto.** Il kappa e l'inchino: la prima via senza combattimento.
5. **Il boss.** Tarantasio con l'arena delle acque basse.
6. **La regione.** Stillmere in Terrain3D, il villaggio, i due rifugi, il bosco dell'uomo selvatico.
7. **La storia.** Dialoghi, la scena del Redactor, la scelta.
8. **Rifinitura.** Feedback, suono, accessibilità, playtest.

### Stima del contenuto del gioco completo

Il gioco completo con sette terre, come deciso da Valerio, chiede circa 40-50 creature giocabili delle 104 del bestiario: 7 Warden, 3-5 creature per terra e circa 25 creature corrette ottenute riusando modelli già fatti con le righe nere sopra. Le altre creature del bestiario possono comparire come pagine da trovare (avvistamenti, creature minori senza combattimento) o in espansioni. Il riuso delle creature corrette è la leva più forte sullo scope: un modello, due aspetti, come l'hodag del slice.

### Rischi

| Rischio | Probabilità | Impatto | Mitigazione |
| --- | --- | --- | --- |
| Il combattimento non è piacevole (peso, tempi, camera) | Alta | Molto alto | Prototipo grigio per primo, misurato con le tabelle delle skill di combattimento; playtest prima di fare arte |
| Animare creature diverse costa troppo | Alta | Alto | Scheletri condivisi per famiglie (quadrupedi, serpenti, umanoidi), 6-10 animazioni per creatura minore, riuso tramite le creature corrette |
| Lo studio risulta noioso o poco chiaro | Media | Alto | Ogni osservazione dura al massimo 20 secondi; un appunto nuovo ogni 1-2 minuti di studio; opzione che evidenzia le abitudini |
| La Resolve unica rende tutte le vie uguali | Media | Medio | Ogni via ha azioni sue e tempi diversi; testare che il patto sia più veloce della lotta per il kappa |
| Troppo testo da scrivere e tradurre | Alta | Medio | Pagine con 6 righe brevi; racconti dalle schede esistenti; gioco in inglese da subito |
| Open world grande per un solo sviluppatore | Alta | Molto alto | Terre piccole (massimo 2 × 2 km), una alla volta, decidendo quanto spingersi dopo ogni terra |
| Coerenza degli asset generati con AI | Media | Medio | Art bible e prompt fissi per famiglia di creature; registro in `assets/ai-generated/AI_ASSET_LOG.md` |
| Somiglianza con i riferimenti | Bassa | Alto | Le regole della sezione 1 e la tabella di `trama.md`: niente bacheca, niente pezzi di mostro, niente evocazioni |

## 10. Coerenza con la trama e decisioni per Valerio

Il documento è stato controllato contro `design/narrative/` (trama, bibbia, scaletta, missioni, vertical slice, nomi), `docs/world-lore.md`, `docs/quest-registry.md` e `design/bestiary/` allo stato del 20 dicembre 2026 (commit 833f6cb, dopo la PR 29 della sessione della trama). Le regole che non hanno eccezioni sono tutte rispettate: nessuna creatura combatte per il protagonista o si evoca, nessun punteggio di bontà, nessuna magia oltre all'inchiostro vivo, nessuna creatura contro il suo mito, l'inchiostro vivo non si crea e non agisce a distanza.

### Conflitti trovati

| N. | Conflitto | Dove | Proposta |
| --- | --- | --- | --- |
| 1 | La ADR 0002 parla di usare ciò che si ricava dalle creature "per crescere ed equipaggiarsi"; la trama dice che dalla creatura si ricava un Passage, non pezzi, per stare lontani da Monster Hunter | `docs/decisions/0002-direzione-gioco.md`, `trama.md` | Crafting con tracce e doni, mai parti staccate dai corpi (sezione 6). Se Valerio approva, aggiornare la ADR 0002 con una riga |
| 2 | Le missioni dicono che l'economia in monete non è progettata; questo documento propone una moneta | `missioni.md` | Una moneta sola e poca, la paga della Chancery per pagina (sezione 6) |
| 3 | La pioggia forte che indebolisce è l'indizio 7, previsto nella prima terra dell'atto II; un sistema meteo attivo da subito lo anticiperebbe | `scaletta.md` | Nel slice e nell'atto I non piove forte; l'effetto Inkweight parte con l'indizio 7 (sezioni 2 e 9) |
| 4 | Nel slice la sceneggiatura fa scrivere a Wren righe sulla pagina dell'hodag, mentre `vertical-slice.md` dice che annotare è rimandato | `vertical-slice-script.md`, `vertical-slice.md` | Risolto qui: nell'atto I le righe viste si scrivono in inchiostro comune e non cambiano la creatura; le righe udite in living ink arrivano con Annotate nell'atto II (sezione 4). Coerente con "Heard, not yet written" della sceneggiatura |
| 5 | Il racconto intero di Tarantasio in italiano dice ancora "poi il lago fu prosciugato"; la sceneggiatura inglese e la decisione di Valerio dicono che il lago si ritira dopo l'impresa | `regioni-e-creature.md` riga 32, scheda in `bestiario.md` | Da allineare nella sessione della trama; per le meccaniche non cambia nulla |
| 6 | La story bible dice che nel finale Wren "goes on as a person"; trama e world-lore dicono che Wren diventa la nuova voce del libro | `story-bible.md`, `trama.md` | Da chiarire nella sessione della trama. Per le meccaniche conta solo che il finale non chieda il libro completo |
| 7 | La trama chiama l'atto II "Leggere", ma il gesto dell'atto II è "annotare" | `trama.md` | Nessun cambio necessario: il documento usa *Annotate* come gesto e lascia "Leggere" come titolo dell'atto |
| 8 | ~~Stati visivi delle creature e sigillo rosso della Cancelleria (D-045)~~ | — | **Chiuso**: D-045 è superata da D-046 (una sola forma per creatura, niente sigillo né inchiostro asciugato). Il ruolo della Cancelleria è in revisione (P-07) |

### Decisioni di Valerio

Valerio ha risposto il 20 dicembre 2026:

1. **Crafting senza parti di creatura**: approvato.
2. **Una moneta piccola**: approvata.
3. **Niente livelli**: approvato.
4. **Armi**: tre famiglie erano troppo poche. Le armi diventano tante, scoperte lungo la storia, personalizzabili e costruibili da zero combinando pezzi; il sistema è nella sezione 3.
5. **Terre piccole e dense**: approvate per ora; quanto spingersi si verifica durante lo sviluppo.
6. **Annotare una creatura libera la rende più vera, e può renderla più pericolosa**: superata. Il 21 dicembre 2026 Valerio ha deciso che le creature escono dal libro già intere e che le righe servono a trovarle e affrontarle. Abbandonati anche i tre gradi visivi (D-045).
7. **Nomi dei primi tre Passage**: *Bellow* (hodag), *River grip* (kappa), *Marsh breath* (Tarantasio), proposti dalla sessione della trama e confermati qui.

### Prossimi passi

- Prototipo di combattimento grigio contro l'hodag, prima di ogni asset (sezione 9).
- Scrivere un GDD per sistema in `design/gdd/` con `/design-system`, partendo da combattimento, Bestiario e Passage.
- Tabelle dei movimenti di hodag, kappa e Tarantasio con tempi, finestre e risposte, secondo la skill `game-bosses`.

