# Incontri di Cedar Deep: specifica implementabile

21 dicembre 2026 · Specifica di design per il prototipo Godot · Stesso formato di [incontri-e-bestiario.md](incontri-e-bestiario.md)

Questo documento trasforma gli incontri di Cedar Deep (leshy, squonk, curupira, basajaun, Ḫumbaba) in dati pronti per il codice. I numeri stanno in [data/incontri-cedar-deep.json](data/incontri-cedar-deep.json), lo script [tools/balance/check_encounters.py](../../tools/balance/check_encounters.py) controlla le regole, e [tools/scripts/gen_bestiary_pages.py](../../tools/scripts/gen_bestiary_pages.py) genera le pagine del Bestiario in `src/resources/bestiary/` (catalogo `cedar_deep_catalog.tres`). Le tabelle sono generate dal file JSON.

Fonti: la sceneggiatura del capitolo 5 in `design/narrative/act2-cedar-deep-script.md` (scene 5.1-5.10 e pagine del Bestiario), il ritmo in `design/levels/cedar-deep/cedar-deep-pacing.md` (proposta di Ispirazioni, non canone), le schede di `design/bestiary/bestiario.md`, la terra in `design/narrative/regioni-e-creature.md`, le decisioni D-020, D-037, D-038 e D-046 in `docs/DECISIONS.md`, e la scala di Resolve per terra del catalogo armi (`design/mechanics/data/armi-oggetti.json`, Cedar Deep è la seconda terra).

Skill usate: `game-bosses` (una riga per mossa con segnale, impegno, difese, recupero e mosse successive; cambio di fase solo a fine azione) e `godot-resources` (pagine come Resource generate dai dati). Le regole di ritmo (sette fuochi come sette decisioni, micro-riposi, nessuna fase oltre 3 minuti, labirinto che si rompe da solo) vengono dal documento del ritmo di Cedar Deep.

**Sasabonsam (23/12/2026).** Lo scontro è costruito e ha un documento suo, [incontro-sasabonsam.md](incontro-sasabonsam.md); i dati sono nello stesso JSON. Resta in sospeso solo il suo ruolo nella trama.

**In sospeso, perché dipende dalla Cancelleria** (D-046, trama in revisione): il sasabonsam redatto della scena 5.5 e l'inchiostro vivo che si guadagna togliendo la redazione, le battute di Lord Fell su Chancery e Redactor (5.1, 5.7), la paga della Chancery al cacciatore dello squonk (5.3), e il costo in inchiostro di Annotate. Qui le note a margine dello script diventano **righe udite** della pagina: nell'atto II si possono scrivere.

**Curupira e basajaun non sono nello script.** Li propongo come incontri secondari della terra (la scheda di `regioni-e-creature.md` li elenca tra le altre creature). Luoghi, pastore e cacciatori sono segnaposto: li scrive la Narrativa e li posa il Level design.

## 1. Regole in più per l'atto II

Valgono tutte le regole della sezione 1 di [incontri-e-bestiario.md](incontri-e-bestiario.md). In più:

1. **Le righe udite si scrivono.** Nello slice una riga udita si ricorda e basta. Nell'atto II, quando Wren impara a scrivere ciò che sente (`Story.teach`), `BestiaryDiscovery.write_heard` scrive tutte le righe udite ricordate, e da lì `route_completed(..., write_heard_lines = true)` le scrive subito. L'inchiostro resta diverso: le righe viste in inchiostro comune, quelle udite nella grafia inclinata di Wren.
2. **Una riga può essere solo una scelta.** La riga dello squonk ha due vie, ma le vie rendono possibile la scelta e non scrivono niente da sole (`PageLineData.by_choice`). La scrive il dialogo, se il giocatore lo sceglie.
3. **Appunti sciolti.** Alcune osservazioni non scrivono una riga ma servono a una deduzione (i ceppi ai grandi cedri, i sentieri del margine). Stanno nella pagina come appunti, e `route_completed` li aggiunge al taccuino come ogni altra osservazione.
4. **Un labirinto si rompe da solo.** Ogni 90 secondi di giro compare un indizio nuovo, e la prima via d'uscita deve comparire entro 5 minuti anche per chi non ha parlato con nessuno. Lo script lo controlla.
5. **Un combattimento lungo è fatto di fasi corte.** Nessuna fase supera 3 minuti senza racconto, e tra una fase e l'altra c'è un respiro di 20 secondi in cui la creatura non attacca e non perde Resolve.
6. **Due vie con lo stesso peso.** Quando un Warden ha patto e forza, il patto non è una scorciatoia (almeno 15 minuti) e le due vie chiedono lo stesso numero di decisioni. Lo script conta entrambe le cose.

## 2. Leshy: camminare in tondo (5.2)

Il bosco basso, dopo il rifugio (A1). Il leshy non si combatte mai: è un **labirinto con un patto**. Tre boscaioli girano in tondo da due giorni. Tensione 2, circa 15 minuti nel ritmo proposto. Il percorso ad anello e i punti degli indizi vanno posati dal Level design.

### Righe della pagina

*As found*: "Misleads."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `no_shadow` | appearance | seen | Man-shaped, bearded with moss, his coat on backwards. He casts no shadow. | **observe**: 5.2: un uomo tra i tronchi al margine del giro, visto dalla radura dove cade la luce; non si avvicina mai oltre i 20 m; **deduce**: appunti: erba schiacciata in pieno sole senza ombra + muschio strappato a altezza d'uomo | `highlight_part:coat`, `outline:leshy_in_trunks` |
| `offering` | fear_respect | heard | Protects hunters and herders who leave him an offering. | **listen**: 5.2, la moglie del boscaiolo (c5_leshy_wife); **observe**: primo indizio del giro (90 s): un ceppo con briciole vecchie e cristalli di sale | `prompt:tale_action:bread_and_salt`, `map_hint:offering_stump` |
| `inside_out` | fear_respect | heard | If he turns you round, wear your coat inside out and the path returns. | **listen**: 5.2, la moglie del boscaiolo (c5_leshy_wife); **observe**: terzo indizio del giro (270 s): una giacca appesa al rovescio su un ramo, proprio dove il sentiero si apre | `prompt:tale_action:coat_inside_out` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `no_shadow_mark`: secondo indizio del giro (180 s): erba schiacciata in pieno sole, e nessuna ombra sopra
- `moss_on_bark`: quarto indizio del giro (360 s): muschio strappato dalla corteccia ad altezza d'uomo, come una barba strofinata

Le righe `offering` e `inside_out` nello script arrivano con `Story.add_note`. Qui sono righe udite dalla moglie del boscaiolo; si possono anche trovare nel giro, così chi non le parla esce lo stesso.

### Il labirinto

Gli indizi compaiono sempre nello stesso ordine, uno ogni 90 secondi di giro: il ceppo con pane e sale vecchi (90 s), l'erba senza ombra (180 s), la giacca al rovescio (270 s), il muschio strappato (360 s). La prima via d'uscita (il ceppo, quindi l'offerta) compare dopo 90 secondi. Ogni giro cambia anche un suono, così il giocatore sente che il bosco si muove.

### Fasi

| Fase | Entra a | Domanda al giocatore | Comportamento | Attacchi |
| --- | --- | --- | --- | --- |
| 1 | 100% di Resolve | Capire che il bosco non si combatte: offrire o girarsi il cappotto | non attacca mai; il sentiero riporta Wren al punto di partenza; ogni giro cambia un suono (un picchio, un ruscello, le voci dei tre boscaioli) | — |

### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| Pane e sale sul ceppo | posare l'offerta (pane e sale, consumabile offering) sul ceppo del primo indizio | -100% | il leshy guarda il pane a lungo, poi si sposta: il sentiero compare dove stava e i tre boscaioli escono dal giro | `leshy_offered` | riga offering: il ceppo sulla mappa e il prompt |
| Il cappotto al rovescio | gesto Cappotto al rovescio in qualunque punto del giro | -100% | una risata senza suono, come vento in una siepe: il sentiero torna e il leshy sparisce | — | riga inside_out: il gesto compare come prompt |
| Offesa: strike_leshy | colpire il leshy o un albero vivo dentro il giro | +0% | sparisce e il giro ricomincia da capo (+90 s prima del prossimo indizio); gli indizi già trovati restano | — | — |

### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| offered | pane e sale sul ceppo | `leshy_offered=true` | i tre boscaioli escono dal giro; il leshy si offre al libro (offer_catalogue): Wren sceglie se catalogarlo |
| outwitted | cappotto al rovescio | `leshy_offered=false` | il sentiero torna; il leshy si offre comunque al libro; in 5.8 Ḫumbaba non lo nomina |

Entrambi gli esiti chiamano `Story.offer_catalogue("leshy")`: Wren sceglie se catalogarlo. Il fatto `leshy_offered` torna in 5.8, dove Ḫumbaba ringrazia per il pane.

## 3. Squonk: le lacrime nel sacco (5.3)

Il crepuscolo sotto gli abeti. Niente combattimento, niente caccia: **è la lezione che alcune pagine restano quasi vuote**. Tensione 2, circa 8 minuti. Lo squonk non entra mai nel libro.

### Righe della pagina

*As found*: "Unseen."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `tears` | habit | seen | Cannot be caught. Dissolves into tears. | **observe**: 5.3: il sacco del cacciatore, dentro solo acqua e qualche bolla; **listen**: 5.3, il cacciatore (c5_squonk) | `outline:tear_trail` |

### La prova

1. **listen**: ascoltare il cacciatore e guardare dentro il sacco (le due vie rendono possibile la riga, non la scrivono)
2. **choose**: scegliere: scrivere la riga 'Cannot be caught. Dissolves into tears.' oppure lasciare la pagina vuota
3. **dusk**: facoltativo: ad altri crepuscoli, sotto gli abeti, lo squonk si può vedere da più di 12 m restando accucciati; sotto i 6 m o correndo si scioglie e torna il crepuscolo dopo in un altro punto (D-038)

### In gioco (22/12/2026)

Dalle 18 alle 21 lo squonk piange nella Squonk Glen (C05a), ogni crepuscolo in uno di cinque punti, sotto un ultimo raggio dorato. I numeri
stanno in `src/resources/creatures/squonk_temper.tres`, il comportamento in `src/gameplay/creatures/squonk/squonk.gd`.

| Cosa fa Wren | Cosa fa lo squonk |
| --- | --- |
| Resta oltre 12 m | Piange, si alza, cambia posto lasciando una scia di lacrime |
| Si avvicina piano o lo fissa | Si accorge, si gira di spalla e trema; se lei insiste fugge una volta, poi si scioglie |
| Si ferma, o si inchina | La paura scende e torna a piangere |
| Corre entro 12 m, o arriva entro 6 m | Si scioglie: pioggia fine, una pozza a terra, e torna il crepuscolo dopo in un altro punto |

Nel gioco Wren non può accucciarsi: al suo posto contano l'inchino e lo stare fermi.

### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| written | — | `squonk_tears_written=true` | una riga sola: la pagina è completa |
| left_blank | — | `squonk_left_blank=true` | la pagina resta col solo nome |

## 4. Curupira: il fischio nel sottobosco (proposta)

Una radura di caccia nel bosco basso, con felci alte e tre tronchi cavi (proposta: 50 × 40 m). Incontro facoltativo, tensione 3, 6-8 minuti. Va messo **lontano da 5.5**: il ritmo chiede un riposo dopo ogni picco, quindi il posto giusto è il tratto tra 5.1 e 5.2 o tra 5.3 e 5.4. Insegna a **non fidarsi di ciò che si sente**: la voce falsa ha sempre un sottotitolo con l'eco, così funziona anche senza audio. Resolve 135 e difesa 15, come una creatura minore della seconda terra nel catalogo armi.

### Righe della pagina

*As found*: "Leads astray."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `backward_feet` | appearance | seen | Small and red-haired, with feet turned backwards. Its tracks point the wrong way. | **observe**: orme nel fango che sembrano andare verso il campo dei cacciatori, ma la rugiada è rotta nell'altro senso; **fight**: la prima volta che barcolla, i piedi si vedono da vicino | `outline:true_trail`, `map_hint:curupira_hollow` |
| `voices` | habit | heard | It whistles like a forest bird and speaks in borrowed voices, to draw hunters off the path. | **listen**: campo dei cacciatori: 'Ho sentito mio fratello chiamare dal burrone. Mio fratello era a casa.'; **observe**: un fischio che risponde da due punti insieme, sopra la radura | `sense:false_voice_marker`, `prompt:tale_action:answer_whistle` |
| `offering` | fear_respect | heard | Leave it tobacco and it lets you hunt. Take too much and you never find the way home. | **listen**: campo dei cacciatori, il più vecchio; **observe**: un tronco cavo con piume vecchie, punte di freccia e un rotolo di tabacco | `prompt:tale_action:leave_tobacco`, `map_hint:hollow_tree` |

### Fasi

| Fase | Entra a | Domanda al giocatore | Comportamento | Attacchi |
| --- | --- | --- | --- | --- |
| 1 | 100% di Resolve | Riconoscere la voce falsa e non seguirla | non resta mai allo scoperto: chiama con voci prese in prestito da un punto e attacca da un altro, tra le felci alte | `cp_branch_lash`, `cp_vine_snare`, `cp_decoy_call` |
| 2 | 50% di Resolve | Seguire le orme al contrario fino alla tana | velocità ×1,2; corre tra tre tronchi cavi e tira baccelli; le orme che lascia portano nel senso sbagliato | `cp_branch_lash`, `cp_vine_snare`, `cp_seed_volley` |

### Mosse

| Id | Mossa | Fase da | Segnale | Prep. | Attiva | Recupero | Danno / postura | Difese | Poi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `cp_branch_lash` | Branch lash | 1 | bianco, parabile: tira indietro un ramo flessibile, scricchiolio, bagliore bianco sul ramo | 0.5 s | 0.2 s | 0.7 s | 9 / 20 | parata, guardia, schivata | cp_vine_snare, pausa |
| `cp_vine_snare` | Vine snare | 1 | rosso, da schivare: le felci davanti a Wren si chinano tutte verso di lui, fischio basso, cerchio rosso di 2 m a terra; se prende, Wren resta fermo 1,5 s | 0.8 s | 0.4 s | 0.9 s | 6 / 25 | schivata fuori dal cerchio | cp_branch_lash, cp_decoy_call |
| `cp_decoy_call` | Voice decoy | 1 | rosso, da schivare: si porta le mani alla bocca; una voce nota chiama da un altro punto; sottotitolo con l'eco per l'accessibilità | 1.0 s | 0.0 s | 1.2 s | 0 / 0 | non seguire la voce; con la riga voices la voce falsa ha un segno | cp_vine_snare |
| `cp_seed_volley` | Seed volley | 2 | rosso, da schivare: si arrampica su un tronco cavo e carica tre baccelli, bagliore rosso sulla mano, schiocco di guscio | 0.7 s | 0.6 s | 1.0 s | 7 / 15 | schivata, copertura piena | pausa 1 s a terra (fianco scoperto) |

### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| Il tabacco nel tronco cavo | posare l'offerta (tabacco, consumabile offering) nel tronco cavo prima di colpirlo, o se Wren non l'ha colpito negli ultimi 30 s | -100% | un fischio d'uccello vero, una volta; la voce falsa tace e il curupira si siede sul tronco | `curupira_offered` | riga offering: il tronco cavo sulla mappa |
| Le orme al contrario | seguire le orme nel senso opposto a quello che indicano fino alla tana (tronco cavo grande) durante la fase 2 | -20%, postura rotta 3.0 s | lo sorprende nella tana: postura rotta per 3 s | — | riga backward_feet: la pista vera è evidenziata |
| Rispondere al fischio | gesto Fischio entro 1 s dal suo fischio d'uccello | -10% | incuriosito, esce dalle felci e resta scoperto 4 s | — | riga voices |
| Offesa: fell_young_tree | colpo pesante su un albero vivo nella radura, o colpirlo dopo l'offerta | +40% | per 60 s la mappa perde i segnalini: Wren deve ritrovare la strada da sé; l'offerta non vale più | `curupira_offended` | — |

Il gesto **Fischio** è nuovo: entra nel menu dei gesti accanto a Inchino. Il tabacco è un'**offerta del racconto** (il consumabile `offering` del catalogo armi, una per creatura).

### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| offered | tabacco nel tronco cavo | `curupira_offered=true` | dono: in Cedar Deep le orme ingannevoli non confondono più la mappa; il curupira si offre al libro |
| caught | Resolve a zero e formula tenuta 2 s | `curupira_catalogued=true` | — |
| fled | Wren sbiadisce o esce dalla radura oltre 30 m | `curupira_lost_hunt=true` | torna nella tana con metà della Resolve persa; il taccuino scrive una riga su com'è andata (I-33) |

## 5. Basajaun: il grido prima della tempesta (proposta)

I pascoli alti, sopra il bosco. Incontro facoltativo, benevolo, senza combattimento: **una prova di ascolto**. Lega la tempesta della scena A2 (la pioggia indebolisce Wren) a una creatura che avvisa. La scena A2 non cambia: il basajaun avvisa delle tempeste che vengono dopo, nei pascoli alti.

### Righe della pagina

*As found*: "Watches."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `bells` | habit | seen | When he is near, the sheep shake their bells. | **observe**: pascoli alti: tutto il gregge suona insieme e non c'è vento; **listen**: il pastore dei pascoli alti | `sense:bell_direction` |
| `storm_cry` | habit | seen | He cries out before the storm and the wolf, to warn the herders. | **observe**: sul pendio: un grido enorme, e mezzo minuto dopo la pioggia; **listen**: il pastore dei pascoli alti | `sense:storm_warning_30s`, `map_hint:shelters` |
| `crafts` | tale | heard | Once only the basajaun knew how to sow wheat and work iron. A man tricked them and carried the secrets away. | **listen**: il pastore, la sera, se Wren chiede da dove viene il grano; **observe**: in fondo alla grotta: attrezzi antichissimi e un sacco di semi | `prompt:trial:ask_not_take` |

### La prova

1. **find**: trovarlo: si muove senza farsi vedere; i campanacci dicono la direzione; si vede solo restando fermi vicino al gregge per 10 s
2. **heed**: quando grida, raggiungere un riparo prima della pioggia (30 s); la pioggia indebolisce Wren (stamina massima -30% finché è bagnato, legato all'indizio della scena A2)
3. **ask_or_take**: nella sua grotta scegliere: chiedere un mestiere, oppure prenderlo come l'uomo del racconto

### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| taught | — | `basajaun_trust=true` | dono: una ricetta di legatura dal catalogo armi (da scegliere); in Cedar Deep le tempeste arrivano con il suo grido; si offre al libro |
| took | — | `basajaun_tricked=true` | Wren ha la stessa ricetta, ma il basajaun non grida più per lei: le tempeste arrivano senza avviso |

È una scelta con un costo, come vuole il racconto basco: chi prende il segreto con l'inganno ha la ricetta, ma perde l'avviso. Il dono rispetta D-020: viene da una via pacifica, non dal corpo della creatura.

## 6. Ḫumbaba: il guardiano (5.6-5.9)

Il cuore della foresta, sotto il grande cedro, dove c'è l'inkwell maggiore. Cerchio dei grandi cedri di raggio 45 m (proposta), 9 tronchi come coperture piene, radici in superficie che partono dal centro. Oltre il cerchio Ḫumbaba non insegue. Resolve 1120 in **sette fuochi da 160**, postura 260, pelle coriacea, difesa 20.

**Taglia.** Ḫumbaba è alto circa 7 m (deciso da Valerio il 22/12/2026; prima 4,5 m). Nella scena di prova la portata è di 7 m per il colpo di pugno, 5,8 m per il rovescio e 5,2 m per il pestone, e la telecamera si allontana quando Wren lo aggancia. Il raggio di 45 m del cerchio resta invariato.

**La Resolve è il doppio del Warden di tabella** (560 per la seconda terra), per scelta: la via della forza è la via lunga, ed è giusto che lo sia, perché il racconto la accorcia del 60% e il patto non ha bisogno di colpi. Se Valerio preferisce il valore di tabella, ogni fuoco dura metà.

### Righe della pagina

*As found*: "Terrible. Kills those who enter the forest."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `set_to_guard` | fear_respect | heard | Set there to keep the trees and to frighten people. He watches without rest. | **listen**: 5.4, la capanna dei vecchi boscaioli (c5_old_cutters); **observe**: le pietre di confine all'inizio dei grandi cedri: un gigante scolpito con le mani aperte sopra gli alberi | `map_hint:cedar_ring`, `prompt:tale_action:step_out_of_ring`, `dialogue:c5_humbaba_margin` |
| `felling_calls_him` | habit | heard | It is felling a great cedar that calls him. Not walking. Cutting. | **listen**: 5.4, il secondo boscaiolo (c5_old_cutters); **deduce**: appunti: undici ceppi con le croci ai grandi cedri + nessuna croce sui sentieri del margine | `map_hint:felling_sites`, `prompt:tale_action:read_aloud` |
| `seven_splendours` | appearance | seen | Seven splendours wrap him like armour. He lives with his seven sons. | **listen**: 5.4, il vecchio boscaiolo; **observe**: nell'avvicinamento a 5.6, i sette fuochi visti da lontano tra i tronchi; **fight**: il primo fuoco spento nella via della forza | `highlight_part:splendours`, `hud:fires_left` |
| `king_and_companion` | tale | heard | A king and his companion came for fame and timber. They killed him and his sons. The companion was doomed to die for it. | **listen**: 5.4, la domanda 'How does the tale end?'; **observe**: un bassorilievo consumato vicino all'inkwell sotto le radici: due uomini e un gigante, uno lo colpisce al collo | `highlight_part:neck`, `prompt:tale_action:neck_strike` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `stumps_at_great_cedars`: undici ceppi freschi ai grandi cedri, ognuno vicino a una croce di legno
- `edge_paths_unharmed`: i sentieri del margine, battuti da chi raccoglie funghi: nessuna croce

`felling_calls_him` si deduce collegando due appunti sciolti. Ḫumbaba è un Warden, quindi il collegamento si conferma solo a blocchi di tre (I-32).

### La prova (5.6): una domanda

Ḫumbaba fa una sola domanda e Wren risponde in uno di due modi: "What would make you stop?" porta al patto (`humbaba_path = "pact"`), "I was sent to put you on the page" porta alla forza (`humbaba_path = "force"`). Con la riga `set_to_guard` Wren cita il margine e Ḫumbaba risponde "That is new" (variante già nello script). Prima della domanda, un lungo avvicinamento in cui si vedono i sette fuochi da lontano e il suono si ritira (I-10): è lì che si osserva `seven_fires_far`.

### Via del patto (5.7-5.8)

A Wren non serve combattere. Al cantiere legge la pagina ad alta voce, margini compresi, e le seghe si fermano (`felling_stopped`). Poi torna da Ḫumbaba e gli legge ciò che ha scritto. Il primo splendore si spegne da solo e Ḫumbaba resta di guardia (`humbaba_bound = false`).

**Unica azione del racconto che chiede le righe.** La lettura al cantiere legge proprio le righe `set_to_guard` e `felling_calls_him`, quindi senza di loro non si può fare: è l'eccezione alla regola 2. Non chiude porte, perché ogni riga ha due vie e i vecchi boscaioli restano sempre lì. Se ne manca una, Wren dice che deve tornare da loro.

### Via della forza (5.9): sette fuochi

**Cambio di fase:** A fine azione: il fuoco si spegne, Ḫumbaba si inginocchia e respira per 20 s; in quei 20 s non attacca e non perde Resolve, il suono si ritira (I-78). Se Wren sbiadisce, i fuochi spenti restano spenti: si riparte dal fuoco in corso.

#### Fuochi

| Fase | Entra a | Domanda al giocatore | Comportamento | Attacchi |
| --- | --- | --- | --- | --- |
| 1 | 100% di Resolve | Parare i pugni | lento, a due passi dal grande cedro; ogni pugno è largo e leggibile | `h_fist_sweep`, `h_backhand` |
| 2 | 86% di Resolve | Schivare il pestone e colpire il collo mentre è inginocchiato | si avvicina; dopo il pestone resta in ginocchio 1,5 s | `h_fist_sweep`, `h_backhand`, `h_stomp` |
| 3 | 71% di Resolve | La voce è il diluvio: ripararsi dietro un tronco | si allontana al centro del cerchio e grida | `h_fist_sweep`, `h_flood_voice` |
| 4 | 57% di Resolve | La parola è fuoco: stare fuori dalle radici | le radici dei cedri si accendono a turno | `h_stomp`, `h_fire_word` |
| 5 | 43% di Resolve | Il respiro è morte: stare sopravvento | il vento gira ogni 20 s; le foglie lo mostrano | `h_backhand`, `h_death_breath` |
| 6 | 29% di Resolve | Le radici: non stare fermi | le radici cercano Wren dove resta fermo più di 2 s | `h_root_grasp`, `h_flood_voice` |
| 7 | 14% di Resolve | Tutto insieme: l'ultimo fuoco chiede tutto ciò che hanno insegnato gli altri (I-55) | usa ogni mossa, mai due rosse di fila | `h_fist_sweep`, `h_stomp`, `h_flood_voice`, `h_fire_word`, `h_death_breath`, `h_root_grasp` |

Ogni fuoco insegna o verifica una sola abilità, e l'ultimo le chiede tutte (I-55). Le tre mosse del mito ("la sua voce è il diluvio, la sua parola è fuoco, il suo respiro è morte") sono i fuochi 3, 4 e 5.

#### Mosse

| Id | Mossa | Fase da | Segnale | Prep. | Attiva | Recupero | Danno / postura | Difese | Poi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `h_fist_sweep` | Fist sweep | 1 | bianco, parabile: ritira il braccio fino alla spalla, i nodi del volto si stringono, bagliore bianco sul pugno, legno che si piega | 0.8 s | 0.3 s | 1.0 s | 22 / 35 | parata, guardia, schivata | h_backhand, pausa |
| `h_backhand` | Backhand | 1 | bianco, parabile: ruota il busto dall'altra parte, il dorso della mano si illumina di bianco | 0.6 s | 0.25 s | 0.8 s | 16 / 25 | parata, guardia, schivata | h_fist_sweep, pausa |
| `h_stomp` | Stomp | 2 | rosso, da schivare: alza un piede grande come un tronco, cadono aghi di cedro, anello rosso a terra | 1.0 s | 0.3 s | 1.4 s | 26 / 45 | schivata, copertura piena, salto | inginocchiato 1,5 s (collo scoperto) |
| `h_flood_voice` | Flood voice | 3 | rosso, da schivare: gonfia il petto, i sette fuochi si piegano verso Wren, il bosco tace un attimo, cono rosso di 60 gradi; spinge indietro di 6 m | 1.2 s | 1.5 s | 1.2 s | 12 / 60 | copertura piena dietro un tronco di cedro, schivata fuori dal cono | h_fist_sweep, pausa |
| `h_fire_word` | Word of fire | 4 | rosso, da schivare: dice una parola sola, le radici si accendono di rosso e il fuoco corre lungo le radici verso Wren; le radici accese restano 6 s | 0.9 s | 2.0 s | 1.1 s | 18 / 20 | stare fuori dalle radici, salto, schivata | h_stomp, pausa |
| `h_death_breath` | Death breath | 5 | rosso, da schivare: si china e inspira a lungo, le foglie a terra corrono verso di lui, poi una nube grigia di 12 m che va col vento (le foglie mostrano il vento); 5 danni al secondo dentro | 1.3 s | 3.0 s | 1.5 s | 5 / 0 | stare sopravvento, uscire dal cerchio dei cedri | h_backhand |
| `h_root_grasp` | Root grasp | 6 | rosso, da schivare: la terra si crepa sotto Wren, aghi che saltano, scricchiolio, cerchio rosso di 2,5 m sotto i piedi; se prende, tiene Wren 1 s | 0.9 s | 0.5 s | 1.2 s | 14 / 30 | schivata fuori dal cerchio | h_flood_voice, h_fist_sweep |

#### Parti

| Parte | Rompibile | Effetto |
| --- | --- | --- |
| Splendori (7, 80 punti ciascuno, uno per fuoco) | Sì | Colpirlo mentre Ḫumbaba è in recupero lo spegne prima; Resolve -3% |
| Collo | No | Punto debole quando è inginocchiato dopo `h_stomp`; con la riga `king_and_companion` è evidenziato |

I sette figli del racconto stanno sulla pagina e non nel combattimento: Wren non li incontra.

### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| Il colpo al collo (force) | colpo pesante al collo mentre è inginocchiato dopo h_stomp | -4%, postura rotta 2.0 s | barcolla 2 s (danno doppio) | — | riga king_and_companion: il collo è evidenziato |
| Spegnere lo splendore (force) | rompere lo splendore del fuoco in corso (80 punti) durante i suoi recuperi | -3% | il fuoco in corso cala; con tutti e sette spenti resta un vecchio grande come una collina | — | riga seven_splendours |
| Uscire dal cerchio (force) | uscire dal cerchio dei grandi cedri | +0% | torna al grande cedro e non insegue: Wren respira; se resta fuori oltre 20 s Ḫumbaba recupera metà della Resolve persa nel fuoco in corso | — | riga set_to_guard: il cerchio sulla mappa |
| Leggere ad alta voce al cantiere (pact) | 5.7: leggere la pagina a Lord Fell davanti ai boscaioli, con le righe set_to_guard e felling_calls_him | -100% | le seghe si fermano; in 5.8 il primo splendore si spegne da solo | `felling_stopped` | riga felling_calls_him; se manca una riga, Wren dice che deve tornare dai vecchi boscaioli |
| Offesa: felling_blow | colpo pesante su un grande cedro dentro il cerchio | +10% | il fuoco in corso cresce del 10% e la mossa seguente è h_flood_voice; nella via del patto Ḫumbaba si alza e la scena 5.8 aspetta che Wren esca dal cerchio | — | — |

### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| pact | via del patto: lettura al cantiere (5.7) e lettura a Ḫumbaba (5.8) | `humbaba_path="pact"`, `felling_stopped=true`, `humbaba_bound=false` | Passage `keeper_ward` (forma del patto: protegge) |
| force | via della forza: sette fuochi spenti e formula tenuta 2 s (5.9) | `humbaba_path="force"`, `humbaba_bound=true`, `humbaba_catalogued=true` | Passage `keeper_ward` (forma della forza: spaventa) |
| fled | Wren sbiadisce nei sette fuochi | `humbaba_lost_hunt=true` | torna al grande cedro; il fuoco in corso si riaccende pieno, quelli spenti restano spenti; Wren riparte dall'inkwell maggiore |

### Il Passage: proposta

Lo script chiede un "guardian's ward" che protegge nella via del patto e spaventa nella via della forza, con nome e numeri da Meccaniche. Proposta, decide Valerio: ***Keeper's ward*** (`keeper_ward`), ricarica 40 s.

- **Forma del patto:** un cerchio di 4 m attorno a Wren per 6 s; le creature minori non entrano, e i colpi presi fanno metà danno alla postura.
- **Forma della forza:** un grido che fa barcollare le creature minori entro 6 m (postura -40) e fa indietreggiare i Warden di un passo.

## 7. Verifica dei dati

```text
leshy       via pact  righe 3 attacchi 0 azioni del racconto 2 esiti 2
squonk      via trial righe 1 attacchi 0 azioni del racconto 0 esiti 2
curupira    via hunt  righe 3 attacchi 4 azioni del racconto 3 esiti 3
basajaun    via trial righe 3 attacchi 0 azioni del racconto 0 esiti 2
sasabonsam  via hunt  righe 4 attacchi 4 azioni del racconto 1 esiti 2
humbaba     via trial righe 4 attacchi 7 azioni del racconto 4 esiti 3

Tempo per azzerare la Resolve (Resolve tolta al secondo in uno scontro vero)
  curupira_hunt  : senza racconto  1.7 min, con racconto  0.7 min, risparmio  62%
  humbaba_force  : senza racconto 11.7 min, con racconto  4.5 min, risparmio  62%
  sasabonsam     : senza racconto  4.7 min, con racconto  2.2 min, risparmio  53%
  leshy (bread_and_salt): Resolve a zero con un gesto, circa 0,1 min
  leshy (coat_inside_out): Resolve a zero con un gesto, circa 0,1 min
  curupira (leave_tobacco): Resolve a zero con un gesto, circa 0,1 min

humbaba: minuti per fase senza racconto 1.6, 1.8, 1.6, 1.6, 1.6, 1.7, 1.6; riposi tra le fasi 2.0 min

leshy: senza ascoltare nessuno, la prima via d'uscita appare dopo 90 s di giro

humbaba: vie
  pact  : scene 5.6, 5.7, 5.8, circa 28 min, 7 decisioni
  force : scene 5.6, 5.9, circa 26 min, 7 decisioni

Nessuna osservazione: tutte le regole rispettate.
```

Chi conosce il racconto risparmia circa il 60% del curupira e dei sette fuochi. Il leshy e il curupira con il tabacco si risolvono in un gesto. Con i 20 secondi di respiro tra i fuochi e le scene, la via della forza dura circa 26 minuti e quella del patto circa 28: hanno peso uguale e chiedono 7 decisioni ciascuna, come chiede il documento del ritmo. I minuti sono stime, da misurare nel prototipo.

## 8. Cosa cambia nel codice

- `PageLineData.by_choice`: la riga si scrive solo da una scelta di dialogo. `route_completed` la salta.
- `BestiaryDiscovery.route_completed(..., write_heard_lines)`: nell'atto II le righe udite si scrivono subito.
- `BestiaryDiscovery.write_heard(book, catalog)`: quando l'atto II insegna a scrivere ciò che si sente, scrive tutte le righe udite ricordate.
- Il generatore delle pagine legge sia lo slice sia Cedar Deep, aggiunge gli appunti sciolti alle pagine e scrive `cedar_deep_catalog.tres`.
- Test: `tests/unit/bestiary/test_cedar_deep_pages.gd` (10 casi). Le pagine dello slice non cambiano.

## 9. Test di accettazione

1. Ogni riga di Cedar Deep ha almeno due vie (test GdUnit4 e `check_encounters.py`).
2. Ascoltare la moglie del boscaiolo nell'atto I ricorda `offering` e `inside_out` e già mostra i prompt; nell'atto II le scrive.
3. Nessuna via scrive la riga dello squonk; la scrive solo la scelta in `c5_squonk`.
4. Il collegamento dei due appunti per `felling_calls_him` resta in attesa fino al blocco di tre.
5. Nel labirinto del leshy, la prima via d'uscita compare entro 90 s di giro senza parlare con nessuno.
6. Nei sette fuochi nessuna fase dura più di 3 minuti senza racconto, e il respiro di 20 s non toglie Resolve.
7. Il cambio di fuoco avviene solo a fine azione; se Wren sbiadisce, i fuochi spenti restano spenti.
8. Colpire un grande cedro nel cerchio fa crescere il fuoco in corso e la mossa seguente è `h_flood_voice`.
9. Le due vie di Ḫumbaba scrivono i fatti di 5.8 e 5.9 (`humbaba_path`, `felling_stopped`, `humbaba_bound`).
10. `check_encounters.py --strict design/mechanics/data/incontri-cedar-deep.json` passa.

## 10. Cosa resta da fare

- **Narrativa**: battute per il curupira (cacciatori) e il basajaun (pastore), se Valerio tiene i due incontri; la scena 5.5 e il ruolo della Cancelleria.
- **Level design**: l'anello del leshy con i quattro punti degli indizi, la radura del curupira, i pascoli e la grotta del basajaun, il cerchio dei grandi cedri con radici e coperture.
- **Meccaniche** (io): la ricetta di legatura del basajaun nel catalogo armi, e `graft_cedar_trace` quando Valerio approva il Passage.
- **Audio**: un suono per ogni segnale della colonna "Segnale", il silenzio tra i fuochi (I-78), l'eco delle voci false del curupira.
- **Prototipo**: il gesto Fischio e il gesto Cappotto al rovescio.
