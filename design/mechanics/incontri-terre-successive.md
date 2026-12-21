# Incontri con le creature comuni delle terre 3-7: specifica implementabile

21 dicembre 2026 · Specifica di design per il prototipo Godot · Stesso formato di [incontri-comuni.md](incontri-comuni.md)

Questo documento dà regole e numeri alle creature comuni (non Warden) delle Hollow Plains, delle Eight Vales, dei Narrows, del Floe e di Scrivenhold, nell'ordine dei capitoli. I dati stanno in [data/incontri-terre-successive.json](data/incontri-terre-successive.json) e [tools/balance/check_encounters.py](../../tools/balance/check_encounters.py) li controlla con le stesse regole delle prime due terre. Le tabelle sono generate dal file JSON.

Fonti: le schede di dettaglio del Bestiario (`design/bestiary/schede-dettaglio/hollow-plains.md`, `eight-vales.md`, `narrows.md`, `floe.md`, `scrivenhold.md`, Provisional) per righe, vie, segnali, parti e azioni del racconto; `design/narrative/regioni-e-creature.md` e i capitoli in `capitoli-atto2.md` e `capitoli-atto3.md` per l'ordine e i luoghi; la scala per terra del catalogo armi. Le righe e le loro due vie vengono dalle schede così come sono: io ho aggiunto categorie, cosa rivela ogni riga, fasi, tempi delle mosse, percentuali, esiti e simulazione.

Skill usate: `game-bosses` (una riga per mossa con segnale, impegno, difese, recupero e mosse successive; cambio di fase solo a fine azione).

## 1. Quali creature, e perché

| Creatura | Terra | Via | Resolve | Difesa | Note |
| --- | --- | --- | --- | --- | --- |
| Bonnacon | 3, Hollow Plains | patto | 150 | 20 | Si cataloga senza inseguirlo, come consiglia la sua storia (HP-3) |
| Basilisco | 3, Hollow Plains | caccia | 150 | 20 | Piccolo e letale |
| Haetae | 3, Hollow Plains | prova | 150 | — | Una prova di sincerità |
| Qilin | 3, Hollow Plains | prova | 150 | — | Compare solo se nella lite di S-PI1 il campo è tornato a chi ne aveva diritto (HP-9) |
| Karkadann | 3, Hollow Plains | caccia | 150 | 20 | La forza non lo doma, e la pagina lo dice |
| Bulgasari | 3, Hollow Plains | patto | 150 | 20 | Un patto di metallo |
| Tengu | 4, Eight Vales | patto | 165 | 25 | Tre prove senza vantarsi |
| Janas | 4, Eight Vales | patto | 165 | — | Silenzio, buio e un piccolo dono |
| Simurgh | 4, Eight Vales | prova | 165 | — | Si sale alla vetta e si risponde alle sue domande |
| Anzû | 4, Eight Vales | caccia | 220 | 25 | L'incantesimo trasforma le armi che lo colpiscono al corpo nel loro materiale grezzo |
| Scilla | 5, Narrows | prova | 180 | — | Non si combatte: si sceglie da che parte passare |
| Menehune | 5, Narrows | prova | 180 | — | Un lavoro notturno da pagare e proteggere |
| Qalupalik | 6, Floe | caccia | 195 | 35 | Si sente prima di vederlo |
| Mahaha | 6, Floe | caccia | 195 | 35 | La risata nel vento dice da dove arriva |
| Stallo | 6, Floe | prova | 195 | 35 | La via principale è l'inganno, ma solo durante la rabbia: fuori dalla rabbia prevede le mosse ovvie |
| Selkie | 6, Floe | patto | 195 | — | Un patto intorno alla pelle, con una scelta vera: restituirla separa una famiglia, lasciarla dov'è tiene la selkie sulla terra |
| Lamassu | 7, Scrivenhold | prova | 210 | — | La prova della porta di Scrivenhold |
| Munaciello | 7, Scrivenhold | patto | 210 | — | Un patto di silenzio |
| Baku | 7, Scrivenhold | prova | 210 | — | Chiamarlo una volta sola, per qualcun altro |
| Cadejo | 7, Scrivenhold | patto | 210 | 40 | Due cani: il bianco accompagna, il nero insegue |
| Banshee | 7, Scrivenhold | patto | 210 | — | Non si combatte e non si ferma: si ascolta il pianto e si avverte la famiglia |

**La Resolve segue la terra giocata.** I numeri in tabella sono quelli della posizione della terra nel catalogo armi (Hollow Plains 3, Eight Vales 4). Nell'atto II il giocatore sceglie l'ordine fra Cedar Deep, Hollow Plains ed Eight Vales: il gioco legge `minor.resolve` e `minor.defense` alla posizione della terra giocata, come fa già la valuta (§14 di [armi-oggetti-valuta.md](armi-oggetti-valuta.md)).

Restano fuori, e perché:

- **manticore**: al servizio del consiglio dei capifamiglia: dipende dal ruolo della Cancelleria (P-07).
- **adaro**: al servizio dei capi delle due rive: dipende dal ruolo della Cancelleria (P-07).
- **tatzelwurm**: gli anziani lo usano per avvelenare i sentieri: come lo tengano dipende dal ruolo della Cancelleria (P-07).
- **nunda**: è l'ultimo combattimento di Scrivenhold: va trattato come un boss, non come creatura comune.
- **griffin**: spostato come riserva in montagne.md dal Bestiario, senza scheda delle Eight Vales.

I Warden (Khodumodumo, Yamata no Orochi, Bakunawa, Akhlut, Nue) avranno la loro specifica come quella di Ḫumbaba.

## 2. Regole comuni

Valgono le regole di [incontri-comuni.md](incontri-comuni.md) §2: da 1 a 3 minuti senza racconto, almeno il 40% di risparmio con il racconto, una sola forma per creatura (D-046), parti che non si staccano (D-020), doni che vengono dalla gente del posto e mai dal corpo della creatura. In più:

1. **Le terre avanzate chiedono più ascolto che riflessi.** Su 21 creature, solo 5 sono cacce; il tengu e lo stallo hanno una lotta come alternativa, e le altre sono prove e patti. Il punto di Scrivenhold è che la conoscenza apre la città (lamassu, munaciello).
2. **Un segnale per ogni pericolo che non si vede.** Il qalupalik bussa sotto il ghiaccio, il mahaha ride nel vento, il nero del cadejo smette di far tintinnare le catene: ogni segnale sonoro ha anche un sottotitolo.
3. **Le offese hanno un prezzo leggibile e reversibile.** Un'offesa fa salire la Resolve o rimanda la prova alla notte dopo. L'unica perdita permanente è l'arma offerta al bulgasari, e la riga della pagina lo dice prima.

## 3. Le Hollow Plains

### Bonnacon

Pascolo aperto della piana, con una forra stretta a est e strisce di erba bruciata. Si cataloga senza inseguirlo, come consiglia la sua storia (HP-3). Chi lo rincorre da dietro finisce nella scia; chi lo chiude nella forra lo ferma, ed è la via lenta.

#### Righe della pagina

*As found*: "Flees, burning."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `body` | appearance | seen | Bull's body. Horse's mane. Horns curled back, useless. | **observe**: dalla distanza mentre bruca; **fight**: le corna non feriscono mai durante lo scontro | `outline:bonnacon` |
| `would_rather_run` | habit | seen | It would rather run than fight. | **observe**: lo si vede allontanarsi da ogni ombra; **deduce**: nessun segno di scontro nei pascoli + erba bruciata in linea | `outline:bonnacon` |
| `burning_dung` | fear_respect | heard | Its dung burns whoever follows it. | **listen**: un pastore con la mano scottata; **deduce**: erba bruciata + puzzo acre nell'aria | `warn:burning_trail` |
| `open_ground` | place | heard | It needs open ground to escape. | **deduce**: dove non pascola mai (tra colline strette); **fight**: chiuderlo in una forra lo immobilizza | `map_hint:bonnacon_gorge` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `nessun_segno_scontro_nei`: nessun segno di scontro nei pascoli
- `erba_bruciata_linea`: erba bruciata in linea
- `erba_bruciata`: erba bruciata
- `puzzo_acre_nell_aria`: puzzo acre nell'aria
- `dove_pascola_mai_tra`: dove non pascola mai (tra colline strette)

#### Fasi

| Fase | Entra a | Domanda al giocatore | Comportamento | Attacchi |
| --- | --- | --- | --- | --- |
| 1 | 100% di Resolve | Non inseguirlo: dargli spazio o chiuderlo dove non può correre | pascola; se Wren si avvicina di corsa fugge e lascia la scia; non attacca mai per primo | `bo_flee`, `bo_burning_trail` |

#### Mosse

| Id | Mossa | Fase da | Segnale | Prep. | Attiva | Recupero | Danno / postura | Difese | Poi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `bo_flee` | Flight at a gallop | 1 | rosso, da schivare: abbassa la testa e le orecchie vanno all'indietro; galoppo lontano da Wren | 0.9 s | 3.0 s | 2.0 s | 0 / 0 | stare di fianco, non inseguire | bo_burning_trail, pausa |
| `bo_burning_trail` | Burning trail | 1 | rosso, da schivare: fumo sulla groppa e un puzzo acre che arriva prima; la scia resta a terra 6 s | 1.0 s | 4.0 s | 1.5 s | 16 / 20 | uscire dalla linea dietro di lui, inseguire dal fianco | pausa |

#### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| Il pascolo aperto e protetto (patto) | accompagnarlo al pascolo libero senza correre, restando a più di 8 m | -60% | si mette a brucare e abbassa le orecchie | `bonnacon_pasture` | riga open_ground: il pascolo largo sulla mappa |
| Fermarlo nella forra (lotta) | spingerlo dal fianco nella forra stretta, dove non ha spazio per correre | -40%, postura rotta 4.0 s | si ferma: la scia non ha dove scorrere | — | riga open_ground: la forra sulla mappa |
| Offesa: chase_from_behind | inseguirlo da dietro entro 6 m | +20% | fugge più lontano e la scia si allunga | — | — |

#### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| pact | Resolve a zero senza inseguirlo | `bonnacon_pact=true` | dono dei pastori: un fascio di cuoio e canapa |
| caught | Resolve a zero nella forra e formula tenuta 2 s | `bonnacon_catalogued=true` | — |
| fled | Wren lo insegue da dietro tre volte | `bonnacon_fled=true` | lascia la piana per un giorno; la Resolve torna piena |

### Basilisco

Tana al margine del deserto: un cerchio di erba morta e rocce spaccate, 20 m, con massi da usare come copertura. Piccolo e letale. La difesa contro lo sguardo è voltarsi o coprirsi, non parare. Lo specchio o la donnola lo paralizzano, e rompere la corona toglie lo sguardo.

#### Righe della pagina

*As found*: "Kills by sight."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `crown` | appearance | seen | No longer than a dozen fingers. A white crown on its head. | **observe**: da lontano mentre prende il sole; **fight**: rompere la macchia bianca | `highlight_part:white_crown` |
| `dead_ground` | place | seen | Where it lives, the grass is dead and the stones are split. | **observe**: il cerchio di terra morta intorno alla tana; **deduce**: erba secca + rocce spaccate in un punto preciso | `map_hint:basilisk_den` |
| `rises` | habit | seen | It rises on the front of its body when it walks. | **observe**: lo si vede muoversi senza strisciare; **listen**: il racconto del carovaniere che lo evita | `outline:basilisk` |
| `fears_weasel` | fear_respect | heard | It fears the weasel, and its own reflection. | **listen**: i cacciatori di serpenti della piana; **fight**: usare uno specchio durante lo scontro | `prompt:tale_action:show_mirror` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `erba_secca`: erba secca
- `rocce_spaccate_punto_preciso`: rocce spaccate in un punto preciso

#### Fasi

| Fase | Entra a | Domanda al giocatore | Comportamento | Attacchi |
| --- | --- | --- | --- | --- |
| 1 | 100% di Resolve | Non incrociare lo sguardo | resta sulla roccia, eretto; fissa Wren appena entra nel cerchio | `ba_gaze`, `ba_bite` |
| 2 | 50% di Resolve | Uscire dal cono del respiro e colpire la corona | scende dalla roccia e soffia; lo sguardo dura di più | `ba_gaze`, `ba_breath`, `ba_bite` |

#### Mosse

| Id | Mossa | Fase da | Segnale | Prep. | Attiva | Recupero | Danno / postura | Difese | Poi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `ba_gaze` | Gaze | 1 | rosso, da schivare: gli occhi si schiariscono e un'aura pallida corre sul terreno verso Wren | 1.2 s | 2.0 s | 1.0 s | 0 / 35 | voltarsi, copertura piena, specchio | ba_bite, pausa |
| `ba_breath` | Withering breath | 2 | rosso, da schivare: la gola si gonfia e la polvere si alza davanti a lui | 0.9 s | 1.2 s | 1.1 s | 18 / 25 | uscire dal cono | ba_bite, pausa |
| `ba_bite` | Upright strike | 1 | bianco, si para: si solleva ancora di più ed è ben visibile | 0.5 s | 0.2 s | 0.9 s | 14 / 15 | parata, schivata | ba_gaze, pausa |

Parti: `white_crown` (niente più sguardo).

#### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| Lo specchio o la donnola | mostrargli uno specchio durante ba_gaze, o liberare una donnola entro 4 m | -40%, postura rotta 4.0 s | si paralizza davanti al riflesso | — | riga fears_weasel: lo specchio tra i consumabili |

#### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| caught | Resolve a zero e formula tenuta 2 s | `basilisk_catalogued=true` | — |
| fled | Wren sbiadisce | `basilisk_lost_hunt=true` | torna sulla roccia con metà della Resolve persa |

### Haetae

La soglia di una sala vuota con i seggi in cerchio, al centro di un villaggio della piana. Una prova di sincerità. La campanella è il segnale: una nota sola vuol dire che Wren ha detto qualcosa che contraddice i suoi appunti.

#### Righe della pagina

*As found*: "Judges. Burns not."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `shape` | appearance | seen | A lion's shape. Scales. One horn. A bell at the neck. | **observe**: da vicino mentre siede; **deduce**: il suono della campanella + la statua davanti alla sala | `outline:haetae_hall` |
| `strikes_guilty` | fear_respect | heard | It strikes the guilty and spares the innocent. | **listen**: il racconto di un capofamiglia; **observe**: la sua reazione durante un litigio | `prompt:tale_action:true_answer` |
| `guards_fire` | habit | heard | It guards houses from fire. | **deduce**: case intatte vicino alla sua statua; **listen**: un vecchio che ricorda l'incendio della piana | `map_hint:haetae_houses` |
| `sits_judgment` | place | seen | It sits where judgment is done. | **observe**: dove si ferma; **deduce**: le sale vuote con i seggi disposti in cerchio | `map_hint:haetae_hall` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `suono_campanella`: il suono della campanella
- `statua_davanti_sala`: la statua davanti alla sala
- `case_intatte_vicino_statua`: case intatte vicino alla sua statua
- `sale_vuote_seggi_disposti`: le sale vuote con i seggi disposti in cerchio

#### La prova

1. **listen**: Wren si siede nella sala e l'haetae lo guarda a lungo: nessuna domanda finché Wren non parla.
2. **questions**: Tre domande su cosa Wren ha visto nella piana. Si risponde con gli appunti; una risposta senza appunto non è una menzogna, ma non basta.
3. **proof**: Portare un fatto verificato del villaggio (chi ha acceso il fuoco nella casa vuota) che il giudizio richiede.

#### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| Rispondere con gli appunti giusti | ogni risposta sostenuta da un appunto della pagina o del taccuino | -34% | la campanella resta muta e l'haetae abbassa la testa | — | riga strikes_guilty |
| Il fatto verificato | portare la prova raccolta nel villaggio | -34% | si alza e si avvicina | — | missione del villaggio |
| Offesa: lie | una risposta che contraddice un appunto scritto | +34% | la campanella suona una nota sola e il corno colpisce: 12 danni, nessuna morte | `haetae_lied` | — |

#### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| judged | Resolve a zero con risposte vere | `haetae_judged=true`, `haetae_catalogued=true` | veglia sulle case del villaggio: nessun incendio nelle missioni della piana |
| refused | tre menzogne | `haetae_refused=true` | la prova si ripete il giorno dopo |

### Qilin

Un prato fertile nella piana secca, dopo la lite di S-PI1. Compare solo se nella lite di S-PI1 il campo è tornato a chi ne aveva diritto (HP-9). Non si combatte e non si insegue, e torna nell'epilogo.

#### Righe della pagina

*As found*: "Appears for the just."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `shape` | appearance | seen | A deer's body, an ox's tail, one horn. | **observe**: nel momento in cui compare; **deduce**: le impronte leggere che non piegano l'erba | `outline:qilin_meadow` |
| `fire_not_burn` | appearance | seen | Its fire does not burn. | **observe**: l'erba intatta sotto le fiamme; **listen**: la storia di una bambina che lo ha toccato | `sense:qilin_fire` |
| `just_rule` | fear_respect | heard | It comes only where rule is just. | **listen**: i capifamiglia che ne parlano come di un favore; **deduce**: il giardino intatto dove si è fermato | `prompt:tale_action:just_deed` |
| `harms_none` | habit | heard | It harms no living thing. | **observe**: non calpesta insetti né fiori; **listen**: il racconto di un contadino | `sense:qilin_path` |
| `leaves` | tale | heard | It leaves again, for ages. | **listen**: una canzone della piana; **deduce**: la fioritura che dura dopo la sua partenza | `map_hint:qilin_bloom` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `impronte_leggere_piegano_l`: le impronte leggere che non piegano l'erba
- `giardino_intatto_dove_fermato`: il giardino intatto dove si è fermato
- `fioritura_dura_dopo_partenza`: la fioritura che dura dopo la sua partenza

#### La prova

1. **patience**: Seguirlo senza farsi vedere per tre tratti del prato; mai correre.
2. **deed**: Un gesto equo verso il villaggio vicino (restituire una terra, dividere un raccolto).
3. **question**: Una domanda sul governo; si risponde con gli appunti della piana.

#### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| Seguirlo senza farsi vedere | restare oltre 10 m e fuori dalla sua vista per 30 s | -30% | si ferma a brucare | — | riga harms_none |
| Il gesto giusto | completare il gesto equo del villaggio | -40% | le fiamme si alzano senza bruciare | — | riga just_rule |
| La risposta sul governo | rispondere con un appunto della piana | -30% | si avvicina e si lascia guardare | — | riga just_rule |
| Offesa: unjust | correre verso di lui o un gesto ingiusto nel villaggio | +30% | le fiamme si spengono e le orecchie si abbassano; si ritira | — | — |

#### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| seen | Resolve a zero con la prova | `qilin_catalogued=true` | torna nell'epilogo a Scrivenhold |
| withdrew | offesa unjust due volte | `qilin_withdrew=true` | sparisce fino all'epilogo |

### Karkadann

Pascolo vicino a un corso d'acqua basso, 50 × 40 m; l'acqua rallenta la carica. La forza non lo doma, e la pagina lo dice. L'acqua bassa rallenta la carica; la presenza disarmata lo calma, sia in lotta sia come patto.

#### Righe della pagina

*As found*: "Charges. Tames not."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `shape` | appearance | seen | Black scaly skin. A buffalo's frame. One horn on the nose. | **observe**: da lontano mentre pascola; **fight**: rompere il corno | `highlight_part:horn` |
| `hooves` | appearance | seen | Three yellow hooves on each foot. | **observe**: le impronte vicino all'acqua; **deduce**: la forma delle tracce sul fango | `sense:karkadann_tracks` |
| `drives_elephants` | habit | heard | It drives even elephants from its plain. | **listen**: un mercante che ha perso un carro; **deduce**: nessun grande animale intorno al suo pascolo | `map_hint:karkadann_plain` |
| `force_never` | fear_respect | heard | Force never tames it. | **listen**: cacciatori falliti nella locanda; **fight**: cariche inutili contro la sua forza | `warn:force_useless` |
| `calm_before_pure` | fear_respect | heard | It grows calm before a pure girl. | **listen**: la canzone di una nonna; **observe**: si ferma di fronte a una persona disarmata e pura | `prompt:tale_action:pure_presence` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `forma_tracce_fango`: la forma delle tracce sul fango
- `nessun_grande_animale_intorno`: nessun grande animale intorno al suo pascolo

#### Fasi

| Fase | Entra a | Domanda al giocatore | Comportamento | Attacchi |
| --- | --- | --- | --- | --- |
| 1 | 100% di Resolve | Scartare all'ultimo e portarlo nell'acqua | carica a vista; dopo ogni carica si ferma e raschia | `ka_charge`, `ka_gore` |
| 2 | 50% di Resolve | Rompere il corno o calmarlo | carica più spesso e si impenna | `ka_charge`, `ka_gore`, `ka_stomp` |

#### Mosse

| Id | Mossa | Fase da | Segnale | Prep. | Attiva | Recupero | Danno / postura | Difese | Poi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `ka_charge` | Charge | 1 | rosso, da schivare: abbassa la testa e la polvere si alza dai tre zoccoli | 1.3 s | 1.0 s | 1.6 s | 26 / 45 | schivata laterale all'ultimo, acqua bassa | ka_gore, pausa |
| `ka_gore` | Upward gore | 1 | bianco, si para: il corno si abbassa fino a terra e brilla in ambra | 0.7 s | 0.3 s | 1.0 s | 22 / 35 | parata, schivata | ka_charge, ka_stomp |
| `ka_stomp` | Rearing stomp | 2 | rosso, da schivare: si impenna e resta su due zampe mezzo secondo | 1.0 s | 0.4 s | 1.2 s | 20 / 40 | uscire dal cerchio | ka_charge, pausa |

Parti: `horn` (niente più carica; la cornata colpisce meno lontano).

#### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| La presenza pura (lotta o patto) | avvicinarsi disarmata (armi riposte) e lenta mentre raschia dopo una carica | -40%, postura rotta 3.0 s | si calma e abbassa il corno | — | riga calm_before_pure |

#### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| calmed | Resolve a zero con la presenza pura, nessun colpo | `karkadann_calmed=true`, `karkadann_catalogued=true` | — |
| caught | Resolve a zero e formula tenuta 2 s | `karkadann_catalogued=true` | — |
| fled | Wren sbiadisce | `karkadann_lost_hunt=true` | torna al pascolo con metà della Resolve persa |

### Bulgasari

Un villaggio svuotato della piana: case senza chiodi, una fucina fredda, un recinto sicuro fuori dal paese. Un patto di metallo. Non va mai offerta l'arma di Wren, perché la mangia davvero e il pezzo è perso. Il fuoco lo rende più forte.

#### Righe della pagina

*As found*: "Eats iron. Cannot be killed."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `shape` | appearance | seen | A bear's body, an elephant's trunk, a rhino's eyes, a tiger's claws. | **observe**: da vicino mentre mangia; **fight**: rompere la proboscide | `highlight_part:trunk` |
| `grows` | tale | heard | It is born tiny and grows with every piece of metal. | **listen**: una vecchia che ne ricorda uno piccolo; **deduce**: le dimensioni diverse delle sue impronte | `sense:bulgasari_size` |
| `eats_weapons` | habit | seen | It eats needles, nails, tools and, above all, weapons. | **observe**: i resti del metallo nelle case svuotate; **fight**: gli sfila un'arma | `prompt:tale_action:metal_offering` |
| `fire_burns` | fear_respect | heard | Fire does not kill it. It makes it burn. | **listen**: i contadini che bruciarono un campo; **fight**: il fuoco lo infuria | `warn:fire_enrages` |
| `effigy` | habit | heard | Its image on a wall keeps nightmares and plague away. | **listen**: la gente dei villaggi vuoti; **deduce**: la sua effigie sulle colonne e sui camini | `map_hint:bulgasari_effigies` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `dimensioni_diverse_sue_impronte`: le dimensioni diverse delle sue impronte
- `effigie_sulle_colonne_camini`: la sua effigie sulle colonne e sui camini

#### Fasi

| Fase | Entra a | Domanda al giocatore | Comportamento | Attacchi |
| --- | --- | --- | --- | --- |
| 1 | 100% di Resolve | Offrire metallo comune, mai l'arma | fiuta il metallo; segue chi lo porta | `bu_snatch`, `bu_trample` |

#### Mosse

| Id | Mossa | Fase da | Segnale | Prep. | Attiva | Recupero | Danno / postura | Difese | Poi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `bu_snatch` | Trunk snatch | 1 | bianco, si para: la proboscide scatta in avanti verso l'arma sguainata | 0.6 s | 0.3 s | 1.0 s | 0 / 30 | parata, riporre l'arma | bu_trample, pausa |
| `bu_trample` | Trample | 1 | rosso, da schivare: le fessure del corpo si arrossano e scava con gli artigli | 1.1 s | 0.6 s | 1.3 s | 20 / 35 | schivata | bu_snatch, pausa |

Parti: `trunk` (non strappa più le armi).

#### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| L'offerta di metallo (patto) | posare chiodi o attrezzi (2 ferro) a distanza e farlo seguire fino al recinto | -60% | mangia, poi si siede nel recinto | `bulgasari_fed` | riga eats_weapons: le case svuotate |
| L'effigie sul camino | mostrargli un'effigie della sua forma presa da un camino | -40% | la guarda e si calma | — | riga effigy |
| Offesa: fire | usare il fuoco contro di lui | +30% | le fessure diventano rosse: più forte e più veloce per 20 s | — | — |
| Offesa: offer_weapon | offrirgli l'arma di Wren | +0% | la mangia davvero: il pezzo è perso | `bulgasari_ate_weapon` | — |

#### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| pact | Resolve a zero con l'offerta | `bulgasari_pact=true` | dono dei contadini: 2 ferro e la ricetta di una testa di ferro grezzo |
| caught | Resolve a zero con la lotta lenta e formula tenuta 2 s | `bulgasari_catalogued=true` | — |
| left | Wren sbiadisce o gli dà fuoco tre volte | `bulgasari_left=true` | si sposta al villaggio vicino; la Resolve torna piena |

## 4. Le Eight Vales

### Tengu

Il santuario sul crinale: un ponte di corda, un cedro alto e la lanterna di pietra. Tre prove senza vantarsi. Chi lotta deve parare il colpo giusto, e il ventaglio rotto si può usare contro di lui. Il dono è una lezione di spada.

#### Righe della pagina

*As found*: "Tricks. Proud."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `shape` | appearance | seen | Half bird, half man. Red face, long nose, feather fan. | **observe**: dal bosco, mentre scende sul ramo; **fight**: il ventaglio viene colpito e cade | `highlight_part:fan` |
| `peaks_shrines` | place | seen | It lives on high wooded peaks and shrines. | **observe**: le piume nere sui rami dei cedri; **deduce**: "scherzi sul sentiero" + "piume sui rami alti" | `map_hint:tengu_shrine` |
| `tests_proud` | habit | heard | It tests the proud with tricks. | **listen**: i viaggiatori che raccontano di essere stati beffati; **deduce**: "cartelli spostati" + "chi se ne vantava" | `prompt:tale_action:no_boasting` |
| `teaches_sword` | tale | heard | It teaches the sword to the worthy. | **listen**: lo spadaccino che ricorda il monte sacro; **fight**: parare un colpo preciso al momento giusto | `prompt:tale_action:sword_lesson` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `scherzi_sentiero`: scherzi sul sentiero
- `piume_rami_alti`: piume sui rami alti
- `cartelli_spostati`: cartelli spostati
- `se_vantava`: chi se ne vantava

#### Fasi

| Fase | Entra a | Domanda al giocatore | Comportamento | Attacchi |
| --- | --- | --- | --- | --- |
| 1 | 100% di Resolve | Non vantarsi; se si lotta, restare lontano dal bordo del ponte | salta tra i rami e scende solo per disarmare | `te_gust`, `te_disarm` |

#### Mosse

| Id | Mossa | Fase da | Segnale | Prep. | Attiva | Recupero | Danno / postura | Difese | Poi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `te_gust` | Fan gust | 1 | rosso, da schivare: il ventaglio si apre e le foglie si ritirano dal terreno; arco d'oro dal ventaglio | 0.9 s | 0.6 s | 1.0 s | 10 / 35 | schivata, copertura piena, lontano dal bordo | te_disarm, pausa |
| `te_disarm` | Disarm | 1 | bianco, si para: scende dal ramo con il ventaglio chiuso puntato all'arma | 0.6 s | 0.2 s | 0.9 s | 8 / 25 | parata al momento giusto | te_gust, pausa |

Parti: `fan` (niente più raffica; scrive la riga sul vento).

#### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| Le tre prove senza vantarsi (patto) | passare il ponte, rispondere alla domanda, inchinarsi; mai scegliere la battuta di vanto | -34% | ride e scende dal ramo | — | riga tests_proud |
| Parare il colpo giusto (lotta) | parare te_disarm con la parata perfetta | -30% | annuisce: è degno della lezione | — | riga teaches_sword |
| Il ventaglio contro di lui (lotta) | raccogliere il ventaglio rotto e usarlo una volta | -40%, postura rotta 4.0 s | la sua stessa raffica lo fa cadere dal ramo | — | parte fan |
| Offesa: boast | scegliere una battuta di vanto o colpire il cedro | +30% | sposta il cartello del sentiero e la prova ricomincia | — | — |

#### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| pact | Resolve a zero con le tre prove | `tengu_pact=true` | insegna la parata perfetta alla Blade: la finestra di parata sale a 0,25 s con le armi della famiglia |
| caught | Resolve a zero con la lotta e formula tenuta 2 s | `tengu_catalogued=true` | — |

### Janas

Una casa di roccia sul colle sopra i terrazzi, di notte: la porticina, tre telai d'oro. Silenzio, buio e un piccolo dono. La lotta è possibile ma sbagliata: colpirle fa fallire la prova per quella notte.

#### Righe della pagina

*As found*: "Rock-house fairies."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `shape` | appearance | seen | Tiny, lovely women in fine dress and a bright kerchief. | **observe**: dalla soglia, di notte; **fight**: le si vede quando la luce le fa scappare | `outline:janas_room` |
| `rock_rooms` | place | seen | They live in small rooms cut in the rock. | **observe**: porticine nella roccia; **deduce**: "stanze scavate" + "nessuna orma di costruttori" | `map_hint:janas_houses` |
| `golden_looms` | habit | heard | They weave on golden looms by night. | **listen**: il canto dei telai nella notte; **deduce**: "filo d'oro" + "rumore dal colle" | `sense:janas_looms` |
| `help_respect` | fear_respect | heard | They help who respects them and punish who offends. | **listen**: il vecchio che racconta di una casa aiutata; **deduce**: "sentiero spostato" + "dispetti dopo un'offesa" | `prompt:tale_action:silent_gift` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `stanze_scavate`: stanze scavate
- `nessuna_orma_costruttori`: nessuna orma di costruttori
- `filo_d_oro`: filo d'oro
- `rumore_colle`: rumore dal colle
- `sentiero_spostato`: sentiero spostato
- `dispetti_dopo_offesa`: dispetti dopo un'offesa

#### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| Silenzio e un dono | entrare di notte, senza lanterna accesa, e lasciare un filo o un piccolo dono sulla soglia | -50% | una delle janas si volta e canta più piano | `janas_gift` | riga help_respect |
| Riannodare il filo | riportare il filo d'oro caduto sul sentiero | -50% | lo prendono e lo rimettono sul telaio | — | riga golden_looms |
| Offesa: daylight | entrare di giorno o con una luce accesa | +50% | spariscono nelle crepe; dispetti per la notte: nodi, sentieri spostati, oggetti spariti | `janas_offended` | — |
| Offesa: strike | colpire una delle janas o un telaio | +100% | la prova fallisce per quella notte e la riga dei telai si scrive solo come danno | `janas_struck` | — |

#### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| pact | Resolve a zero con il silenzio e il dono | `janas_pact=true` | dono: un rocchetto di filo d'oro (materiale waxed_thread ×3 e la legatura di filo d'oro) |
| mischief | offesa daylight | `janas_offended=true` | dispetti fino alla notte dopo; poi si può riprovare |

### Simurgh

La vetta sopra le nuvole, sotto il grande albero. Si sale alla vetta e si risponde alle sue domande. Prima della formula il giocatore può scegliere di non catalogarla, e la piuma arriva comunque.

#### Righe della pagina

*As found*: "Sacred. Heals."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `shape` | appearance | seen | A huge peacock-like bird with a dog's head and lion's claws. | **observe**: dalla cresta, quando si leva; **deduce**: "piume color rame" + "orme di artigli" | `outline:simurgh_tree` |
| `carries_elephant` | habit | seen | It carries an elephant. | **observe**: l'ombra sulla valle; **listen**: il vecchio che ne ricorda il volo | `sense:simurgh_shadow` |
| `tree_of_life` | place | heard | It rests on the Tree of Life. | **listen**: il racconto dell'albero nel mare; **deduce**: "semi sparsi dal vento" + "albero invisibile" | `map_hint:simurgh_tree` |
| `burn_feather` | fear_respect | heard | Burn a feather and it will come. | **listen**: la storia del bambino abbandonato; **deduce**: "tre piume" + "la chiamata del giovane" | `prompt:tale_action:answer_well` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `piume_color_rame`: piume color rame
- `orme_artigli`: orme di artigli
- `semi_sparsi_vento`: semi sparsi dal vento
- `albero_invisibile`: albero invisibile
- `tre_piume`: tre piume
- `chiamata_giovane`: la chiamata del giovane

#### La prova

1. **climb**: Salire alla vetta (percorso del Level design); il Simurgh guarda e aspetta.
2. **questions**: Tre domande sulla sua storia: il bambino abbandonato, le tre piume, i trenta uccelli.
3. **choice**: Prima della formula il Simurgh parla: il giocatore può scegliere di non catalogarlo. La pagina si scrive comunque con le righe raccolte.

#### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| Rispondere con la sua storia | ogni risposta sostenuta da un appunto | -34% | abbassa la testa verso Wren | — | riga burn_feather |

#### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| catalogued | Resolve a zero e formula | `simurgh_catalogued=true` | dona una piuma: bruciata, la chiama una volta in aiuto (guarisce Wren del tutto) |
| let_be | il giocatore sceglie di non catalogarlo | `simurgh_let_be=true` | dona la piuma lo stesso; la pagina resta senza formula |

### Anzû

La cresta delle vette, con due ponti di corda e un nido di rocce. L'incantesimo trasforma le armi che lo colpiscono al corpo nel loro materiale grezzo. Le ali sono il bersaglio, come dice il mito.

#### Righe della pagina

*As found*: "Steals destiny."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `shape` | appearance | seen | A giant eagle with a lion's head. | **observe**: dalla vetta, quando plana; **fight**: sopravvivere alla picchiata | `outline:anzu_peak` |
| `nest` | place | seen | It nests on the highest peaks. | **observe**: il nido tra le rocce più alte; **deduce**: "ossa sul nido" + "ombre sui valichi" | `map_hint:anzu_nest` |
| `tablet` | tale | heard | It stole the Tablet of Fates. | **listen**: il racconto del furto; **deduce**: "silenzio sul mondo" + "vento improvviso" | `sense:anzu_wind` |
| `weapon_charm` | habit | heard | Its charm turns weapons to raw stuff. | **listen**: il cacciatore che ricorda frecce diventate legno e piume; **fight**: vedere l'arma trasformarsi | `warn:weapon_charm` |
| `wings_undo` | fear_respect | heard | Only a strike to the wings undoes it. | **listen**: il vecchio che dice dove colpirlo; **fight**: ferire un'ala e vedere la fuga | `highlight_part:left_wing`, `highlight_part:right_wing` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `ossa_nido`: ossa sul nido
- `ombre_valichi`: ombre sui valichi
- `silenzio_mondo`: silenzio sul mondo
- `vento_improvviso`: vento improvviso
- `charm_rule`: regola: un colpo al corpo trasforma per 10 s la testa dell'arma nel suo materiale grezzo (danno ×0,5); un colpo alle ali no

#### Fasi

| Fase | Entra a | Domanda al giocatore | Comportamento | Attacchi |
| --- | --- | --- | --- | --- |
| 1 | 100% di Resolve | Sopravvivere alla picchiata e capire che il corpo non va colpito | plana alto e scende solo per la picchiata | `an_dive`, `an_wing_gust` |
| 2 | 50% di Resolve | Colpire le ali quando si posa | si posa sul nido e attacca con gli artigli | `an_dive`, `an_wing_gust`, `an_talons` |

#### Mosse

| Id | Mossa | Fase da | Segnale | Prep. | Attiva | Recupero | Danno / postura | Difese | Poi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `an_dive` | Dive | 1 | rosso, da schivare: un'ombra che si allarga sul terreno e un grido | 1.4 s | 0.5 s | 1.6 s | 26 / 45 | schivata laterale, copertura piena | an_talons, pausa |
| `an_wing_gust` | Wing gust | 1 | rosso, da schivare: le ali si sollevano e il vento cambia direzione; sui ponti spinge verso il vuoto | 1.0 s | 1.0 s | 1.1 s | 8 / 50 | accucciarsi, lontano dal bordo | an_dive, pausa |
| `an_talons` | Talon rake | 2 | bianco, si para: si solleva sulle zampe e apre gli artigli | 0.7 s | 0.3 s | 1.0 s | 20 / 30 | parata, schivata | an_wing_gust, pausa |

Parti: `left_wing` (annulla l'incantesimo e lo fa cadere); `right_wing` (annulla l'incantesimo e lo fa cadere).

#### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| Colpire le ali | un colpo pesante a un'ala mentre è posato | -25%, postura rotta 4.0 s | cade dal nido e barcolla; l'incantesimo si spezza per 10 s | — | riga wings_undo: le ali evidenziate |

#### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| caught | Resolve a zero e formula tenuta 2 s | `anzu_catalogued=true` | — |
| fled | Wren sbiadisce o cade da un ponte | `anzu_lost_hunt=true` | torna al nido con metà della Resolve persa |

## 5. I Narrows

### Scilla

Lo stretto tra le due rupi, dalla barca: la grotta da un lato, il gorgo dall'altro. Non si combatte: si sceglie da che parte passare. La scelta resta sulla pagina come nota a margine.

#### Righe della pagina

*As found*: "Takes sailors."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `necks` | appearance | seen | Six long necks in a cave on the cliff. Three rows of teeth on every head. | **observe**: dalla barca, quando i colli scendono; **deduce**: i segni di denti sui remi spezzati + i banchi vuoti delle barche passate | `outline:scylla_cave` |
| `whelp_voice` | habit | heard | Her voice is like a whelp's. | **listen**: il guaito dalla grotta prima che scenda; **listen**: il capitano che racconta di aver sentito un cucciolo nella nebbia | `warn:whelp_cry` |
| `takes_six` | fear_respect | seen | No weapon wounds her. She takes six, always six. | **observe**: l'arpione ancora piantato nel collo; **listen**: il capitano racconta di suo padre e dell'arpione | `warn:no_weapon` |
| `nymph` | tale | heard | She was a nymph once. A jealous witch poisoned her water. A hero chose to lose six, to save the ship. | **listen**: una vecchia della riva sottovento racconta la storia della ninfa; **deduce**: la scelta fatta nello stretto + la nota a margine scritta dopo il passaggio | `prompt:tale_action:choose_side` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `segni_denti_remi_spezzati`: i segni di denti sui remi spezzati
- `banchi_vuoti_barche_passate`: i banchi vuoti delle barche passate
- `scelta_fatta_nello_stretto`: la scelta fatta nello stretto
- `nota_margine_scritta_dopo`: la nota a margine scritta dopo il passaggio

#### La prova

1. **approach**: La barca entra nello stretto; il guaito dalla grotta e il mare che gira si sentono insieme.
2. **choose**: Scegliere da che parte passare. Sotto la rupe: sei uomini persi, barca e carico salvi. Vicino al gorgo: nessuno perso, carico e mezza barca persi.
3. **note**: La scelta resta sulla pagina come nota a margine. Le armi non servono: ogni colpo è inutile.

#### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| Scegliere il passaggio | una delle due rotte, prima che i colli scendano | -100% | la barca passa | `scylla_side` | riga takes_six |

#### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| cliff | passare sotto la rupe | `scylla_side="cliff"`, `scylla_catalogued=true` | sei marinai persi; la missione dei tamburi ha meno braccia |
| whirlpool | passare vicino al gorgo | `scylla_side="whirlpool"`, `scylla_catalogued=true` | carico perso: i materiali della barca vanno ricomprati |

### Menehune

La foce del fiume di notte, con le due rive dove servono i tamburi. Un lavoro notturno da pagare e proteggere. Se riesce, costruiscono i tamburi per l'eclissi del Bakunawa.

#### Righe della pagina

*As found*: "Builds in one night."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `small_folk` | appearance | seen | Small folk, like people, only very small. | **observe**: con l'aiuto di un loro discendente, durante il lavoro; **deduce**: impronte piccolissime nel fango del fiume + attrezzi in miniatura | `outline:menehune_work` |
| `before_dawn` | habit | seen | They build in one night, and must finish before dawn. | **observe**: l'opera finita all'alba dove la sera non c'era nulla; **deduce**: la peschiera incompiuta lungo il fiume + le pietre lasciate a metà | `sense:menehune_dawn` |
| `food_pay` | fear_respect | heard | They take food as pay, most of all small river shrimp. | **listen**: un discendente che lascia cesti di gamberi sulla roccia; **deduce**: i cesti vuoti al mattino + le briciole lungo il canale | `prompt:tale_action:pay_shrimp` |
| `descendants` | fear_respect | heard | Only their own descendants can see them, and hear their hum. | **listen**: il brusio delle voci di notte, vicino al fiume; **listen**: una famiglia della riva che racconta dei suoi antenati | `map_hint:menehune_hum` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `impronte_piccolissime_fango_fiume`: impronte piccolissime nel fango del fiume
- `attrezzi_miniatura`: attrezzi in miniatura
- `peschiera_incompiuta_lungo_fiume`: la peschiera incompiuta lungo il fiume
- `pietre_lasciate_meta`: le pietre lasciate a metà
- `cesti_vuoti_mattino`: i cesti vuoti al mattino
- `briciole_lungo_canale`: le briciole lungo il canale

#### La prova

1. **find**: Seguire il brusio lungo il fiume con un loro discendente.
2. **pay**: Portare cibo, soprattutto gamberi d'acqua dolce, prima del tramonto.
3. **guard**: Proteggere la notte: tre curiosi con le lanterne arrivano dalla riva; vanno fermati o portati via senza luce. Il lavoro dura 4 minuti di gioco.

#### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| La paga in gamberi | lasciare il cesto sulla roccia prima del tramonto | -30% | il brusio comincia | — | riga food_pay |
| Proteggere la notte | nessuna luce entro 15 m dal cantiere per tutto il lavoro | -70% | all'alba i tamburi sono finiti | — | riga before_dawn |
| Offesa: bring_light | portare una luce accesa vicino al cantiere | +70% | il brusio si ferma di colpo: se ne vanno e il lavoro resta a metà | `menehune_left` | — |

#### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| built | Resolve a zero: tamburi finiti | `menehune_built=true`, `menehune_catalogued=true` | i tamburi su entrambe le rive per l'eclissi del Bakunawa |
| half | offesa bring_light | `menehune_left=true` | lavoro a metà: si riprova la notte dopo con un nuovo cesto |

## 6. Il Floe

### Qalupalik

Il bordo della banchisa, con crepe e un campo a 40 m dal mare. Si sente prima di vederlo. Il bordo del ghiaccio è il pericolo; trascinarlo lontano dall'acqua è il colpo del racconto.

#### Righe della pagina

*As found*: "Under the ice. Takes children."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `shape` | appearance | seen | Shaped like a person. A big hood. Long trailing strands, and claws. | **observe**: quando affiora da una crepa; **fight**: vederlo da vicino dopo una presa evitata | `highlight_part:hood` |
| `knock` | habit | heard | Before you see it, you hear it knock on the ice. | **listen**: il rimbombo sotto le lastre; **listen**: una madre del campo che chiama via i figli dal bordo | `warn:ice_knock` |
| `takes_children` | tale | heard | It takes those who play near the edge, and carries them under the sea. | **listen**: gli anziani del campo; **deduce**: impronte piccole che si fermano al bordo + un buco nel ghiaccio richiuso | `map_hint:qalupalik_edge` |
| `false_animal` | habit | seen | Sometimes it looks like an animal, to lure you close. | **observe**: un animale che non lascia tracce; **fight**: colpire l'esca la fa sparire in acqua | `sense:false_animal` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `impronte_piccole_fermano_bordo`: impronte piccole che si fermano al bordo
- `buco_ghiaccio_richiuso`: un buco nel ghiaccio richiuso

#### Fasi

| Fase | Entra a | Domanda al giocatore | Comportamento | Attacchi |
| --- | --- | --- | --- | --- |
| 1 | 100% di Resolve | Stare lontano dal bordo e non seguire l'esca | bussa sotto il ghiaccio; affiora solo per afferrare | `qa_knock`, `qa_grab`, `qa_lure` |
| 2 | 50% di Resolve | Liberarsi prima dell'acqua e trascinarlo fuori | esce a metà dalla crepa e trascina | `qa_grab`, `qa_drag` |

#### Mosse

| Id | Mossa | Fase da | Segnale | Prep. | Attiva | Recupero | Danno / postura | Difese | Poi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `qa_knock` | Knock on the ice | 1 | segnale sonoro: un rimbombo sordo sotto i piedi e la neve che salta, con sottotitolo | 1.5 s | 0.2 s | 1.0 s | 0 / 10 | allontanarsi dal bordo | qa_grab |
| `qa_grab` | Grab from a crack | 1 | rosso, da schivare: filamenti che affiorano e il ghiaccio che si incrina a raggiera | 1.0 s | 0.4 s | 1.2 s | 14 / 30 | arretrare, colpire le mani se presi | qa_drag, pausa |
| `qa_drag` | Drag under | 2 | rosso, da liberarsi: il cappuccio si apre; Wren scivola verso l'acqua a 1 m/s | 0.8 s | 2.0 s | 1.4 s | 18 / 40 | colpi alle mani, schivata per spezzare la presa | pausa |
| `qa_lure` | False animal | 1 | esca: un animale che non lascia tracce, o le lascia solo verso l'acqua | 2.0 s | 6.0 s | 1.0 s | 0 / 0 | non seguirlo, colpirlo | qa_grab |

Parti: `strands` (la presa è più lenta (preparazione +0,3 s)); `hood` (non può più trascinare sotto).

#### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| Trascinarlo sul ghiaccio | colpo pesante mentre è a metà fuori dalla crepa, poi tirarlo lontano dall'acqua | -40%, postura rotta 4.0 s | lontano dall'acqua si affloscia | — | riga takes_children: il campo lontano dal bordo |

#### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| caught | Resolve a zero e formula tenuta 2 s | `qalupalik_catalogued=true` | — |
| fled | Wren sbiadisce o finisce in acqua | `qalupalik_lost_hunt=true` | torna sotto il ghiaccio con metà della Resolve persa |

### Mahaha

Una distesa nella tormenta con un ruscello che non gela. La risata nel vento dice da dove arriva. Chi conosce la riga dell'ultimo sorso chiude lo scontro con un dialogo.

#### Righe della pagina

*As found*: "Laughs. Kills."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `shape` | appearance | seen | Small. A wicked grin, long fingers, razor claws. Barefoot in the snow. | **observe**: sul crinale di neve prima che si avventi; **fight**: vederlo da vicino dopo un solletico evitato | `highlight_part:long_fingers` |
| `laugh_wind` | habit | heard | You hear it laugh on the wind before it comes. | **listen**: la risatina nella tormenta; **listen**: un viandante del campo che non viaggia più da solo | `warn:wind_laugh` |
| `tickles` | habit | heard | It tickles its victims until they die laughing. | **listen**: gli anziani del campo; **fight**: il solletico che toglie il fiato durante lo scontro | `sense:mahaha_close` |
| `last_drink` | fear_respect | heard | Ask it for one last drink at the water. When it bends, push it in. | **listen**: il racconto degli anziani su come sfuggirgli; **deduce**: impronte nude che si fermano a un ruscello + nessuna che riparte | `prompt:tale_action:last_drink` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `impronte_nude_fermano_ruscello`: impronte nude che si fermano a un ruscello
- `nessuna_riparte`: nessuna che riparte

#### Fasi

| Fase | Entra a | Domanda al giocatore | Comportamento | Attacchi |
| --- | --- | --- | --- | --- |
| 1 | 100% di Resolve | Seguire la risata e non farsi prendere | gira intorno a Wren nella tormenta; la risata viene da una direzione sola | `ma_tickle`, `ma_rake` |
| 2 | 50% di Resolve | Portarlo al ruscello | si avvicina di più e attacca più spesso | `ma_tickle`, `ma_rake` |

#### Mosse

| Id | Mossa | Fase da | Segnale | Prep. | Attiva | Recupero | Danno / postura | Difese | Poi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `ma_tickle` | Tickle | 1 | rosso, da schivare: le dita si allargano e si muovono; la risata vicinissima | 0.9 s | 0.8 s | 1.1 s | 6 / 30 | scarto | ma_rake, pausa |
| `ma_rake` | Claw rake | 1 | bianco, si para: si accovaccia e il ghigno si allarga | 0.5 s | 0.2 s | 0.9 s | 16 / 20 | parata, schivata | ma_tickle, pausa |

Parti: `long_fingers` (niente più solletico).

#### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| Spezzare le dita | colpo pesante alle dita lunghe mentre prova il solletico | -25%, postura rotta 3.0 s | le unghie si spezzano e barcolla | — | riga tickles: le dita evidenziate |
| L'ultimo sorso | dialogo: chiedergli un ultimo sorso insieme al ruscello; quando si china, spingerlo | -100% | finisce nella corrente: lo scontro si chiude | — | riga last_drink |
| Non viaggiare da soli | camminare con un compagno del campo | -20% | attacca la metà delle volte | — | riga laugh_wind |

#### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| pushed | Resolve a zero con l'ultimo sorso | `mahaha_catalogued=true`, `mahaha_pushed=true` | — |
| caught | Resolve a zero e formula tenuta 2 s | `mahaha_catalogued=true` | — |
| fled | Wren sbiadisce | `mahaha_lost_hunt=true` | torna nella tormenta con metà della Resolve persa |

### Stallo

Un lago gelato con crinali, una tana e una spada di gigante piantata nel ghiaccio. La via principale è l'inganno, ma solo durante la rabbia: fuori dalla rabbia prevede le mosse ovvie. La sua spada chiude la prova.

#### Righe della pagina

*As found*: "Giant. Eats men."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `shape` | appearance | seen | Half man, half troll, far bigger than a man. He often carries a sword. | **observe**: da dietro un crinale mentre attraversa il lago; **fight**: vederlo da vicino durante un fendente schivato | `highlight_part:sword_grip` |
| `quick_anger` | habit | seen | He hates people and eats them. He is quick to anger and slow to think. | **observe**: lo si vede infuriarsi per una provocazione; **listen**: i cacciatori del campo, che lo evitano | `prompt:tale_action:enrage_and_trick` |
| `seer` | fear_respect | heard | Some of his kind can see what is coming. | **listen**: un vecchio che racconta un inganno fallito; **fight**: vederlo prevedere una mossa ovvia | `warn:seer` |
| `small_clever` | tale | heard | The small, clever one always beats him, once with his own sword. | **listen**: il racconto per i bambini del campo; **deduce**: una spada di gigante nel ghiaccio + un lago verde senza pesci | `prompt:tale_action:own_sword` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `spada_gigante_ghiaccio`: una spada di gigante nel ghiaccio
- `lago_verde_senza_pesci`: un lago verde senza pesci

#### La prova

1. **enrage**: Farlo arrabbiare con una provocazione: perde la vista del futuro mentre è furioso (12 s).
2. **trick**: Durante la rabbia, un inganno: una falsa pista, un tranello sul ghiaccio sottile. Un inganno ovvio fuori dalla rabbia non funziona: lo prevede.
3. **sword**: Togliergli la spada (colpire le mani o farla piantare nel ghiaccio) e usarla contro di lui.

#### Fasi

| Fase | Entra a | Domanda al giocatore | Comportamento | Attacchi |
| --- | --- | --- | --- | --- |
| 1 | 100% di Resolve | Farlo infuriare, poi ingannarlo; se si lotta, togliergli la spada | cammina sul lago; prevede le mosse ovvie (si ferma e tocca il sacchetto) | `st_overhead`, `st_sweep`, `st_stomp` |

#### Mosse

| Id | Mossa | Fase da | Segnale | Prep. | Attiva | Recupero | Danno / postura | Difese | Poi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `st_overhead` | Overhead cut | 1 | rosso, da schivare: la solleva con due mani sopra la testa, si sente il ringhio; può restare piantata nel ghiaccio | 1.3 s | 0.4 s | 1.8 s | 28 / 50 | scarto | st_sweep, pausa |
| `st_sweep` | Wide sweep | 1 | rosso, da schivare: le spalle girano all'indietro | 0.9 s | 0.4 s | 1.1 s | 22 / 35 | abbassarsi, salto | st_overhead, st_stomp |
| `st_stomp` | Rage stomp | 1 | rosso, da schivare: il volto diventa rosso e urla; crepe nel ghiaccio intorno | 1.0 s | 0.6 s | 1.3 s | 14 / 40 | uscire dal cerchio | st_overhead, pausa |

Parti: `sword_grip` (la spada cade: si può raccogliere).

#### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| Rabbia e inganno (prova) | un inganno riuscito durante la rabbia (falsa pista, ghiaccio sottile) | -30%, postura rotta 3.0 s | cade nel tranello e ruggisce | — | riga quick_anger |
| La sua spada (prova o lotta) | raccogliere la spada caduta e colpirlo una volta | -100% | si arrende come nel racconto: la prova si chiude | — | riga small_clever |
| Offesa: obvious_trick | un inganno fuori dalla rabbia | +15% | lo prevede: si ferma e guarda dove Wren andrà, poi colpisce lì | — | — |

#### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| tricked | Resolve a zero con gli inganni o la spada | `stallo_tricked=true`, `stallo_catalogued=true` | — |
| caught | Resolve a zero con la lotta e formula tenuta 2 s | `stallo_catalogued=true` | — |
| fled | Wren sbiadisce | `stallo_lost=true` | torna alla tana con metà della Resolve persa |

### Selkie

Una spiaggia isolata di ghiaccio e scogli, e un villaggio della costa con una cassa chiusa. Un patto intorno alla pelle, con una scelta vera: restituirla separa una famiglia, lasciarla dov'è tiene la selkie sulla terra.

#### Righe della pagina

*As found*: "Seal by sea. Woman by land."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `shape` | appearance | seen | In the sea, a seal. Without her skin, a person, very fair. | **observe**: sulla spiaggia isolata, di notte, quando danza; **deduce**: impronte di foca che finiscono e impronte di piedi che cominciano | `outline:selkie_beach` |
| `cannot_return` | fear_respect | heard | Without her skin she cannot go back to the sea. | **listen**: una vecchia che parla di una moglie venuta dal mare; **deduce**: una pelle di foca chiusa in una cassa + la donna che guarda sempre il mare | `map_hint:selkie_chest` |
| `webbed_hands` | appearance | seen | Her children sometimes have webs between their fingers. | **observe**: le mani di un bambino del villaggio; **listen**: le altre madri che ne parlano a bassa voce | `sense:webbed_hands` |
| `goes_back` | tale | heard | When she finds her skin, she goes back, and leaves them on the shore. | **listen**: la storia del pescatore che nascose la pelle; **observe**: la scelta del patto, quando la pelle torna a lei | `prompt:tale_action:return_skin` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `impronte_foca_finiscono_impronte`: impronte di foca che finiscono e impronte di piedi che cominciano
- `pelle_foca_chiusa_cassa`: una pelle di foca chiusa in una cassa
- `donna_guarda_sempre_mare`: la donna che guarda sempre il mare

#### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| Non toccare la pelle | avvicinarla restando lontano dalla roccia con la pelle | -30% | smette di guardare la pelle e ascolta | — | riga cannot_return |
| Restituire la pelle | trovare la pelle nascosta nel villaggio e riportarla | -70% | torna in mare e lascia chi l'aveva tenuta sulla riva | `selkie_skin` | riga goes_back |
| Offesa: touch_skin | andare verso la roccia della pelle | +30% | afferra la pelle e torna in mare per la notte | — | — |
| Offesa: keep_skin | tenere la pelle per sé | +100% | il patto si rompe: non si mostra più | `selkie_skin_kept` | — |

#### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| returned | pelle restituita | `selkie_skin="returned"`, `selkie_catalogued=true` | la famiglia del pescatore resta sola; il villaggio ne parla nelle missioni |
| left | pelle lasciata nella cassa | `selkie_skin="left"` | la selkie resta sulla terra e guarda il mare; la pagina si completa con le righe raccolte |
| broken | pelle tenuta per sé | `selkie_skin="kept"` | non si mostra più |

## 7. Scrivenhold

### Lamassu

La grande porta di Scrivenhold, i due guardiani ai lati. La prova della porta di Scrivenhold. Una pagina completa del Bestiario è la prova che Wren non minaccia la città.

#### Righe della pagina

*As found*: "Guards the gate."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `shape` | appearance | seen | A winged bull with a bearded human face and a horned cap. | **observe**: da vicino, davanti alla porta; **deduce**: le piume scolpite sui pilastri + le statue gemelle nei cortili dei palazzi | `outline:lamassu_gate` |
| `five_legs` | appearance | seen | From the front it stands. From the side it walks. | **observe**: girargli intorno e contare cinque zampe; **deduce**: le impronte ferme davanti e quelle in cammino di lato | `sense:five_legs` |
| `pair` | place | seen | Always one of a pair, on each side of a gate. | **observe**: ogni grande porta ne ha due; **listen**: le guardie della porta che ne parlano come di una coppia | `map_hint:lamassu_gates` |
| `never_without_cause` | fear_respect | heard | It never attacks without cause. | **listen**: un mercante che fu respinto senza un graffio; **observe**: come lasciano passare chi non minaccia la città | `prompt:tale_action:whole_page` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `piume_scolpite_pilastri`: le piume scolpite sui pilastri
- `statue_gemelle_nei_cortili`: le statue gemelle nei cortili dei palazzi
- `impronte_ferme_davanti_quelle`: le impronte ferme davanti e quelle in cammino di lato

#### La prova

1. **approach**: Avvicinarsi a mani vuote e lentamente.
2. **page**: Mostrare una pagina intera (una pagina completa del Bestiario).
3. **questions**: Rispondere alle domande dei due guardiani con gli appunti, senza mentire.

#### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| A mani vuote | arrivare alla porta camminando, con le armi riposte | -20% | le lampade sui volti restano accese | — | riga never_without_cause |
| La pagina intera | mostrare una pagina completa | -50% | abbassano la testa | — | riga never_without_cause |
| Risposte vere | ogni risposta sostenuta da un appunto | -15% | una delle ali si richiude | — | riga pair |
| Offesa: threat | correre verso la porta o sguainare un'arma | +50% | le ali si aprono appena e le lampade si spengono: la porta resta chiusa, Wren respinto ma non ferito | — | — |

#### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| passed | Resolve a zero | `lamassu_passed=true`, `lamassu_catalogued=true` | la porta si apre |
| tunnels | porta chiusa, ma il patto del munaciello è stretto | `lamassu_bypassed=true` | si entra dai cunicoli; la pagina si completa dopo, in città |

### Munaciello

I vicoli e i pozzi di Scrivenhold, di notte. Un patto di silenzio. Se riesce apre i cunicoli sotto le case, l'altra via per entrare in città.

#### Righe della pagina

*As found*: "Hides things."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `shape` | appearance | seen | A little man in a friar's habit, with a hood. | **observe**: all'imbocco di un pozzo, di notte; **listen**: un bambino che lo ha visto nel vicolo | `outline:munaciello_well` |
| `red_black_hood` | habit | seen | Red hood, good luck. Black hood, trouble. | **observe**: il cappuccio cambia colore secondo come lo si tratta; **deduce**: le case con le monete + le case con gli oggetti spariti | `sense:hood_colour` |
| `wells` | place | heard | He comes in through wells and the tunnels under the houses. | **listen**: un vecchio custode dei pozzi; **deduce**: impronte piccole sul bordo del pozzo + il cunicolo dietro la cantina | `map_hint:munaciello_tunnels` |
| `speaks_loses` | fear_respect | heard | Whoever speaks of him loses his favour. | **listen**: una donna che un tempo trovava monete e ora non più; **observe**: cosa succede quando qualcuno parla di lui ad alta voce | `prompt:tale_action:keep_secret` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `case_monete`: le case con le monete
- `case_oggetti_spariti`: le case con gli oggetti spariti
- `impronte_piccole_bordo_pozzo`: impronte piccole sul bordo del pozzo
- `cunicolo_dietro_cantina`: il cunicolo dietro la cantina

#### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| Tenere il segreto | rispondere senza nominarlo alle tre domande degli abitanti su chi lascia le monete | -60% | il cappuccio resta rosso | `munaciello_secret` | riga speaks_loses |
| Il servizio | rimettere al suo posto l'oggetto nascosto, senza dire chi l'ha preso | -40% | lascia una moneta sul davanzale di Wren | — | riga red_black_hood |
| Offesa: speak_of_him | parlare di lui a qualcuno | +100% | il cappuccio diventa nero e sparisce nel pozzo: nasconde gli oggetti di Wren | `munaciello_betrayed` | — |

#### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| pact | Resolve a zero con il segreto e il servizio | `munaciello_pact=true` | apre i cunicoli sotto le case: la via alternativa per la porta di Scrivenhold |
| betrayed | offesa speak_of_him | `munaciello_betrayed=true` | nasconde un consumabile a ogni sosta in città |

### Baku

Una casa dove un bambino si sveglia urlando, di notte. Chiamarlo una volta sola, per qualcun altro. Chiamarlo di nuovo gli fa mangiare anche un desiderio.

#### Righe della pagina

*As found*: "Eats dreams."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `shape` | appearance | seen | A bear's body, an elephant's trunk and tusks, a tiger's paws, an ox's tail. | **observe**: dalla soglia, mentre mangia un incubo; **deduce**: le impronte di tigre sotto la finestra + peli scuri e soffici sul davanzale | `outline:baku_room` |
| `sleeper_calls` | habit | seen | It comes when a sleeper calls it, and swallows the nightmare. | **observe**: chiamarlo per un bambino e guardare; **listen**: una madre che ne parla come di un amico | `prompt:tale_action:call_once` |
| `never_harms` | fear_respect | heard | It never harms people. | **listen**: gli anziani del villaggio; **observe**: passa accanto a chi dorme senza svegliarlo | `sense:baku_gentle` |
| `eats_hopes` | fear_respect | heard | Call it too often, and it eats your hopes too. | **listen**: un uomo che non sogna più nulla; **deduce**: la casa dove lo chiamano ogni notte + gli abitanti spenti e senza desideri | `warn:eats_hopes` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `impronte_tigre_sotto_finestra`: le impronte di tigre sotto la finestra
- `peli_scuri_soffici_davanzale`: peli scuri e soffici sul davanzale
- `casa_dove_chiamano_ogni`: la casa dove lo chiamano ogni notte
- `abitanti_spenti_senza_desideri`: gli abitanti spenti e senza desideri

#### La prova

1. **find**: Trovare chi ha davvero un incubo (la casa dove nessuno dorme).
2. **call**: Chiamarlo una volta sola, per un altro.
3. **let_eat**: Lasciarlo mangiare senza interromperlo e senza seguirlo quando se ne va.

#### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| Chiamarlo una volta | chiamarlo per il bambino, una volta nella notte | -50% | arriva e mangia l'incubo | — | riga sleeper_calls |
| Lasciarlo andare | non seguirlo per 20 s dopo che ha mangiato | -50% | si volta sulla soglia e si lascia guardare | — | riga never_harms |
| Offesa: call_again | chiamarlo di nuovo o per sé | +50% | la proboscide si allunga anche dopo l'incubo e la fumata diventa d'oro: mangia un desiderio, la prova fallisce per la notte | `baku_overcalled` | — |

#### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| calm_night | Resolve a zero | `baku_catalogued=true` | il bambino dorme; la famiglia aiuta Wren nella missione della città |
| emptied | offesa call_again | `baku_overcalled=true` | la famiglia si sveglia spenta; si riprova la notte dopo |

### Cadejo

La strada di campagna tra due villaggi fuori dalle mura, di notte, con cippi incisi. Due cani: il bianco accompagna, il nero insegue. Si cammina senza voltarsi e senza parlare; le parole dei cippi allontanano il nero.

#### Righe della pagina

*As found*: "Follows at night."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `shape` | appearance | seen | A shaggy dog as big as a cow, with goat's hooves. | **observe**: alla luce di un lampione; **deduce**: impronte di capra troppo grandi + odore di capra sulla strada | `outline:cadejo_road` |
| `white_black` | habit | seen | Two of them. The white guards the walker, the black hunts him. | **observe**: camminare soli di notte e guardare chi ti affianca; **listen**: un ubriaco riportato a casa sano e salvo | `prompt:tale_action:walk_with_white` |
| `eyes_chains` | appearance | seen | Blue eyes when calm, red when hostile. The black drags chains. | **observe**: gli occhi nel buio; **listen**: le catene sulla strada prima di vederlo | `highlight_part:black_chains` |
| `go_mad` | fear_respect | heard | Turn your back on it, or speak to it, and you go mad. | **listen**: la famiglia di un viandante impazzito; **deduce**: le parole sante incise sui cippi della strada + il racconto dell'oste | `warn:dont_turn` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `impronte_capra_troppo_grandi`: impronte di capra troppo grandi
- `odore_capra_strada`: odore di capra sulla strada
- `parole_sante_incise_cippi`: le parole sante incise sui cippi della strada
- `racconto_dell_oste`: il racconto dell'oste

#### Fasi

| Fase | Entra a | Domanda al giocatore | Comportamento | Attacchi |
| --- | --- | --- | --- | --- |
| 1 | 100% di Resolve | Camminare con il bianco senza voltarsi e senza parlare; tenere lontano il nero | il bianco cammina accanto a Wren; il nero segue a distanza e prova ad attaccare | `ca_black_lunge` |

#### Mosse

| Id | Mossa | Fase da | Segnale | Prep. | Attiva | Recupero | Danno / postura | Difese | Poi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `ca_black_lunge` | Black dog's lunge | 1 | rosso, da schivare: le catene smettono di tintinnare e gli occhi rossi si fanno più vicini | 1.1 s | 0.4 s | 1.3 s | 20 / 35 | schivata, parole sante, restare accanto al bianco | pausa |

Parti: `black_chains` (non si sente più quando il nero si avvicina).

#### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| Camminare con il bianco | percorrere la strada fino al villaggio senza voltarsi e senza parlare | -70% | il bianco si ferma sulla soglia e si siede | `cadejo_walked` | riga white_black |
| Le parole sante | leggere le parole di un cippo quando il nero si avvicina | -30% | il nero si allontana nel buio | — | riga go_mad |
| Offesa: turn_or_speak | voltare le spalle a uno dei due o parlargli | +30% | un ronzio sottile, la strada si sdoppia: Wren perde l'orientamento per 15 s | — | — |

#### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| pact | Resolve a zero camminando con il bianco | `cadejo_pact=true` | il bianco accompagna Wren di notte fuori dalle mura: il nero non attacca più |
| black_slain | il nero abbattuto con la lotta | `cadejo_black_slain=true` | il fetore allontana i villaggi per due giorni: niente mercanti sulla strada |
| lost | Wren sbiadisce | `cadejo_lost=true` | si riparte dal villaggio |

### Banshee

Il cortile di una casa antica vicino a un tumulo, di notte. Non si combatte e non si ferma: si ascolta il pianto e si avverte la famiglia.

#### Righe della pagina

*As found*: "Weeps before a death."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `shape` | appearance | seen | A woman with long loose hair, combing it, in a grey cloak. | **observe**: dal fondo del cortile, alla luce della finestra; **listen**: una figlia che l'ha vista dal letto della madre | `outline:banshee_yard` |
| `weeps_by_house` | habit | heard | She weeps by the house of one about to die. | **listen**: il lamento acuto nella notte; **deduce**: la casa con un malato + il suo cammino dal tumulo alla porta | `map_hint:banshee_house` |
| `does_not_bring` | fear_respect | heard | She does not bring death. She only tells of it. | **listen**: il capofamiglia di una casa antica; **observe**: il malato era già grave prima che lei arrivasse | `prompt:tale_action:let_her_weep` |
| `old_families` | tale | heard | She follows only a few old families. | **listen**: una vecchia che ricorda le notti del suo pianto; **deduce**: i nomi delle famiglie antiche sulle tombe vicino al tumulo | `sense:old_families` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `casa_malato`: la casa con un malato
- `cammino_tumulo_porta`: il suo cammino dal tumulo alla porta
- `nomi_famiglie_antiche_sulle`: i nomi delle famiglie antiche sulle tombe vicino al tumulo

#### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| Lasciarla piangere | ascoltare il lamento fino in fondo, senza avvicinarsi | -50% | il lamento si abbassa | — | riga does_not_bring |
| Avvertire la famiglia | dire alla famiglia di prepararsi | -50% | smette di pettinarsi e guarda la finestra | `banshee_family_warned` | riga weeps_by_house |
| Offesa: silence_her | cercare di farla tacere o scacciarla | +100% | i capelli si sollevano e le finestre tremano: Wren stordito, lei sparisce fino alla notte dopo | `banshee_silenced` | — |
| Offesa: touch_comb | toccare il pettine o avvicinarsi mentre si pettina | +30% | il lamento copre ogni suono per 10 s | — | — |

#### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| pact | Resolve a zero ascoltando e avvertendo | `banshee_pact=true`, `banshee_catalogued=true` | la famiglia saluta il suo malato; il capofamiglia apre a Wren l'archivio di casa |
| silenced | offesa silence_her | `banshee_silenced=true` | torna la notte dopo; la Resolve è piena |

## 8. Verifica dei dati

```text
bonnacon    via pact  righe 4 attacchi 2 azioni del racconto 2 esiti 3
basilisk    via hunt  righe 4 attacchi 3 azioni del racconto 1 esiti 2
haetae      via trial righe 4 attacchi 0 azioni del racconto 2 esiti 2
qilin       via trial righe 5 attacchi 0 azioni del racconto 3 esiti 2
karkadann   via hunt  righe 5 attacchi 3 azioni del racconto 1 esiti 3
bulgasari   via pact  righe 5 attacchi 2 azioni del racconto 2 esiti 3
tengu       via pact  righe 4 attacchi 2 azioni del racconto 3 esiti 2
janas       via pact  righe 4 attacchi 0 azioni del racconto 2 esiti 2
simurgh     via trial righe 4 attacchi 0 azioni del racconto 1 esiti 2
anzu        via hunt  righe 5 attacchi 3 azioni del racconto 1 esiti 2
scylla      via trial righe 4 attacchi 0 azioni del racconto 1 esiti 2
menehune    via trial righe 4 attacchi 0 azioni del racconto 2 esiti 2
qalupalik   via hunt  righe 4 attacchi 4 azioni del racconto 1 esiti 2
mahaha      via hunt  righe 4 attacchi 2 azioni del racconto 3 esiti 3
stallo      via trial righe 4 attacchi 3 azioni del racconto 2 esiti 3
selkie      via pact  righe 4 attacchi 0 azioni del racconto 2 esiti 3
lamassu     via trial righe 4 attacchi 0 azioni del racconto 3 esiti 2
munaciello  via pact  righe 4 attacchi 0 azioni del racconto 2 esiti 2
baku        via trial righe 4 attacchi 0 azioni del racconto 2 esiti 2
cadejo      via pact  righe 4 attacchi 1 azioni del racconto 2 esiti 3
banshee     via pact  righe 4 attacchi 0 azioni del racconto 2 esiti 2

Tempo per azzerare la Resolve (Resolve tolta al secondo in uno scontro vero)
  basilisk_hunt  : senza racconto  1.8 min, con racconto  0.6 min, risparmio  67%
  karkadann_hunt : senza racconto  1.8 min, con racconto  0.7 min, risparmio  60%
  tengu_fight    : senza racconto  2.3 min, con racconto  0.1 min, risparmio  94%
  anzu_hunt      : senza racconto  2.3 min, con racconto  0.3 min, risparmio  86%
  qalupalik_hunt : senza racconto  2.0 min, con racconto  0.8 min, risparmio  61%
  mahaha_hunt    : senza racconto  2.0 min, con racconto  0.8 min, risparmio  60%
  stallo_hunt    : senza racconto  2.2 min, con racconto  0.2 min, risparmio  91%
  mahaha (last_drink): Resolve a zero con un gesto, circa 0,1 min

Nessuna osservazione: tutte le regole rispettate.
```

I sette scontri simulati (cinque cacce, la lotta del tengu e quella dello stallo) durano da 1,8 a 2,3 minuti senza racconto e da 0,1 a 0,8 con il racconto. Il tengu e lo stallo si chiudono quasi del tutto con il racconto, perché la loro via principale non è la lotta. I minuti sono stime, da misurare nel prototipo.

## 9. Cosa resta da fare

- **Bestiario**: le schede sono Provisional; se cambia una riga, si rigenera il file JSON con lo stesso script.
- **Narrativa**: le battute delle prove (domande dell'haetae, del qilin, del Simurgh e dei lamassu) e i personaggi segnaposto (il discendente dei menehune, la famiglia della banshee).
- **Level design**: arene e percorsi elencati nella colonna dei luoghi.
- **Meccaniche** (io): le specifiche dei cinque Warden, le pagine `.tres` quando le righe sono confermate, e una creatura che sblocchi la mossa speciale del Flail (nessuno sciame nelle schede di oggi).
- **Trama**: manticora, adaro e tatzelwurm quando il ruolo della Cancelleria è deciso.
