# Incontri con le creature comuni di Stillmere e Cedar Deep: specifica implementabile

21 dicembre 2026 · Specifica di design per il prototipo Godot · Stesso formato di [incontri-e-bestiario.md](incontri-e-bestiario.md) e [incontri-cedar-deep.md](incontri-cedar-deep.md)

Questo documento dà regole e numeri agli incontri con le creature **comuni** (non boss, non Warden) delle prime due terre, che finora avevano solo la scheda. I dati stanno in [data/incontri-comuni.json](data/incontri-comuni.json) e lo script [tools/balance/check_encounters.py](../../tools/balance/check_encounters.py) li controlla con le stesse regole dello slice e di Cedar Deep. Le tabelle sono generate dal file JSON.

Fonti: le nuove schede di dettaglio del bestiario `design/bestiary/schede-dettaglio/stillmere.md` e `cedar-deep.md` (PR 181, Provisional) per aspetto, comportamento, vie, righe e As found; `design/bestiary/bestiario.md`; la scala per terra del catalogo armi (`design/mechanics/data/armi-oggetti.json`: Resolve 120 e difesa 10 nella prima terra, 135 e 15 nella seconda); le regole di [incontri-e-bestiario.md](incontri-e-bestiario.md) §1; D-020, D-022 e D-046 in `docs/DECISIONS.md`.

Skill usate: `game-bosses` (una riga per mossa con segnale, impegno, difese, recupero e mosse successive; anche le creature comuni cambiano fase solo a fine azione).

## 1. Quali creature, e perché

| Creatura | Terra | Via | Luogo | Resolve | Note |
| --- | --- | --- | --- | --- | --- |
| Anguana | 1, Stillmere | patto | ruscello sopra il lago (S-AQ2) | 120 | non attacca mai; il patto è rispetto e segreto |
| Rusalka | 1, Stillmere | caccia | Still Pool (S-AQ1) | 120 | quattro ghirlande la calmano senza colpi |
| Cuero | 1, Stillmere | caccia | lago aperto, dal barchino | 120 | il ramo di rovi la rompe per 4 s |
| Mapinguari | 2, Cedar Deep | caccia | bosco umido lungo il fiume | 180 | creatura minore enorme: 1,33 volte la tabella |
| Volpe a nove code | 2, Cedar Deep | patto (con lotta possibile) | corte in rovina sulle colline | 135 | indovinello, nome, perla |

Restano fuori, e perché:

- **Kelpie.** Nella scheda è "al servizio di Lady Ilda": un signore con una creatura al suo servizio è lo schema della Cancelleria, che è in revisione (P-07). Lo specifico quando la trama decide come Lady Ilda lo tiene.
- **Sasabonsam.** Nella sceneggiatura di Cedar Deep è la creatura redatta della scena 5.5, quindi dipende anche lei dalla Cancelleria (già in sospeso in [incontri-cedar-deep.md](incontri-cedar-deep.md)). Lo scontro, senza la trama, è costruito: [incontro-sasabonsam.md](incontro-sasabonsam.md).
- **Hodag e kappa** (slice), **leshy, squonk, curupira e basajaun** (Cedar Deep) hanno già la loro specifica. **Tarantasio e Ḫumbaba** sono boss ([boss-non-letali.md](boss-non-letali.md)).

## 2. Regole comuni

Valgono le regole di [incontri-e-bestiario.md](incontri-e-bestiario.md) §1 e, nella seconda terra, quelle di [incontri-cedar-deep.md](incontri-cedar-deep.md) §1. In più:

1. **Una creatura comune dura da 1 a 3 minuti** senza il racconto, e il racconto ne fa risparmiare almeno il 40%. Lo script lo misura con lo stesso modello dello slice (un colpo a segno ogni 6-8 secondi).
2. **Ogni creatura ha una sola forma** (D-046). Le righe non cambiano la creatura: cambiano cosa Wren sa e quali gesti le vengono suggeriti.
3. **Una caccia persa non è persa per sempre.** Se Wren sbiadisce, la creatura torna al suo posto con metà della Resolve persa, e le righe scritte restano scritte.
4. **Le parti rompibili non si staccano** (D-020): una parte rotta cambia una mossa, e basta.
5. **Il patto con una creatura comune dà un dono, non una scorciatoia**: una ricetta o un materiale del catalogo armi, mai una parte del corpo.

## 3. Anguana: il canto al ruscello

Prima terra, secondaria S-AQ2. L'anguana non si combatte: il patto si chiude con tre gesti di rispetto e si rompe con una sola parola, il suo nome. Il dono è la ricetta della corda.

### Righe della pagina

*As found*: "Sings. Hides."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `goat_feet` | appearance | seen | A young woman with long loose hair. Under her dress, goat's feet. | **observe**: da lontano, mentre lava di notte; **deduce**: impronte di zoccolo + panni stesi senza nessuno | `outline:anguana_at_brook` |
| `sings_at_night` | habit | heard | At night she washes clothes in the brook and sings. | **listen**: il canto vicino all'acqua dopo il tramonto; **observe**: all'alba, panni lavati stesi sulle pietre | `map_hint:anguana_brook` |
| `generous` | fear_respect | heard | She is generous to those who respect her. She teaches useful work. | **listen**: la pastora che ha imparato da lei a fare il formaggio; **observe**: il dono lasciato dopo un gesto rispettoso | `prompt:tale_action:help_with_washing` |
| `never_her_name` | fear_respect | heard | Her name must never be spoken. Say it, and she goes back to the water. | **listen**: la storia del marito che disse il nome in un momento d'ira; **deduce**: casa vuota + bambino senza madre | `prompt:tale_action:promise_silence`, `warn:offence:speak_name` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `hoof_and_bare_prints`: riva del ruscello: impronte di zoccolo di capra accanto a piedi nudi
- `washing_at_dawn`: all'alba, panni lavati stesi sulle pietre e nessuno intorno
- `empty_house_by_brook`: una casa vuota vicino al ruscello, la culla ancora dentro
- `cradle_without_mother`: nei racconti del villaggio, un bambino cresciuto senza madre

### Fasi

| Fase | Entra a | Domanda al giocatore | Comportamento | Attacchi |
| --- | --- | --- | --- | --- |
| 1 | 100% di Resolve | Rispetto e segreto: aiutare senza guardare e senza nominare | lava e canta; si lascia avvicinare a passo lento; non attacca mai | — |

### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| Avvicinarsi al passo mentre canta | entrare entro 5 m camminando, mentre canta | -20% | continua a cantare e fa spazio sulla pietra | — | riga sings_at_night |
| Aiutarla a stendere i panni | gesto Aiutare vicino ai panni | -40% | ti passa un lenzuolo; il canto si fa più basso | — | riga generous |
| Promettere di non dire chi è | scelta di dialogo dopo l'aiuto | -40% | chiude il patto | `anguana_promise` | riga never_her_name |
| Offesa: speak_name | pronunciare il suo nome o indicarla a qualcuno | +100% | il canto si interrompe di colpo e torna nell'acqua: la prova fallisce per quella notte | — | — |
| Offesa: look_under_dress | abbassare la camera sotto la veste a meno di 4 m | +15% | tira l'orlo, smette di lavare e si ritira di qualche passo | — | — |

### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| pact | Resolve a zero con i gesti di rispetto | `anguana_pact=true` | dono: insegna a filare una corda (ricetta della corda, materiale rope) |
| left | offesa speak_name | `anguana_fled=true` | si ripresenta la notte dopo; la Resolve torna piena |


## 4. Rusalka: la danza di inizio estate

Prima terra, Still Pool. Una caccia breve che si può vincere senza colpi: chi ha letto la riga delle ghirlande lega un dono a ognuna delle quattro betulle. La difesa vera è allontanarsi dall'acqua, non parare.

### Righe della pagina

*As found*: "Dances. Drowns."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `pale_girl` | appearance | seen | A pale girl with long wet green hair, in a white dress. | **observe**: dal margine delle betulle, al tramonto; **fight**: vederla da vicino durante l'invito | `outline:rusalka_reflection` |
| `summer_dance` | habit | seen | At the start of summer she leaves the water and dances in the meadows. | **observe**: l'erba schiacciata in cerchio nel prato dopo la notte; **listen**: le donne che contano i giorni della settimana delle rusalki | `map_hint:still_pool_meadow` |
| `lures` | habit | heard | She lures young men into the water, or tickles them to death. | **listen**: la storia del giovane trovato all'alba sulla riva; **fight**: spezzare il solletico con una schivata | `sense:pull_direction` |
| `garlands` | fear_respect | heard | Cloth and garlands on the birches calm her. | **listen**: le donne che legano nastri ai rami; **deduce**: stoffe sbiadite + nessun annegato dove sono fitte | `prompt:tale_action:garland_birch`, `map_hint:four_birches` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `faded_cloth_on_birches`: stoffe sbiadite sui rami delle betulle
- `no_drowned_by_cloth`: il registro del villaggio: nessun annegato dove le stoffe sono più fitte

### Fasi

| Fase | Entra a | Domanda al giocatore | Comportamento | Attacchi |
| --- | --- | --- | --- | --- |
| 1 | 100% di Resolve | Non farsi tirare verso l'acqua | danza nel prato; tende la mano e la musica tira Wren verso lo stagno a 1,5 m/s | `ru_dance_lure`, `ru_drag` |
| 2 | 50% di Resolve | Spezzare la presa con la schivata | si avvicina ridendo; prova la presa del solletico | `ru_dance_lure`, `ru_drag`, `ru_tickle` |

### Mosse

| Id | Mossa | Fase da | Segnale | Prep. | Attiva | Recupero | Danno / postura | Difese | Poi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `ru_dance_lure` | Dance lure | 1 | rosso, da schivare: i capelli si alzano come nell'acqua e il prato si piega verso lo stagno; musica leggera; tira Wren verso l'acqua per 3 s | 1.0 s | 3.0 s | 1.2 s | 0 / 0 | allontanarsi controvento, rompere il contatto visivo (camera altrove) | ru_drag |
| `ru_drag` | Drag under | 1 | rosso, da schivare: il riflesso nello stagno si muove prima di lei; solo se Wren è entro 3 m dal bordo | 0.8 s | 0.4 s | 1.0 s | 14 / 25 | schivata di lato verso l'erba alta | pausa, ru_dance_lure |
| `ru_tickle` | Tickle | 2 | rosso, da schivare: una risata lontana, le mani che si aprono; se prende, toglie 10 di stamina ogni 0,5 s finché Wren non schiva | 0.7 s | 2.0 s | 1.1 s | 4 / 0 | schivata, schivata durante la presa la spezza | ru_drag |

### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| Ghirlanda sulla betulla | legare stoffa o ghirlanda (consumabile offering) a una delle quattro betulle; una per betulla | -25% | si ferma a guardare il nastro per 3 s; con quattro doni la caccia si chiude senza colpi | `rusalka_garlands` | riga garlands: le quattro betulle sulla mappa |

### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| calmed | quattro ghirlande, nessun colpo | `rusalka_calmed=true`, `rusalka_catalogued=true` | — |
| caught | Resolve a zero e formula tenuta 2 s | `rusalka_catalogued=true` | — |
| fled | Wren sbiadisce o finisce nello stagno profondo | `rusalka_lost_hunt=true` | torna nello stagno con metà della Resolve persa; il taccuino scrive una riga (I-33) |


## 5. Cuero: la pelle che annega

Prima terra, lago aperto. Si combatte dal barchino, quindi un po' più lentamente. Il bordo di artigli è una parte rompibile che rallenta l'avvolgimento, e il ramo di rovi del racconto la ferisce e la apre per 4 secondi.

### Righe della pagina

*As found*: "A skin that drowns."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `hide` | appearance | seen | It looks like a cow's hide floating on the water. Claws line its edges. | **observe**: dal molo, una pelle ferma dove la corrente non la porta; **fight**: vedere gli artigli quando si alza | `highlight_part:edge_claws` |
| `wraps` | habit | heard | It wraps whoever enters the water and drags them to the bottom. | **listen**: i pescatori che non ripescano mai una pelle; **fight**: liberarsi dall'avvolgimento | `sense:wrap_warning` |
| `seizes` | habit | seen | It seizes anything that falls into the water. | **observe**: un ramo che cade e sparisce; **deduce**: reti strappate + remi spariti | `prompt:tale_action:thorn_branch` |
| `thorns` | fear_respect | heard | Throw it a thorny branch. It grabs it like prey and wounds itself. | **listen**: la storia della guaritrice che salvò un villaggio; **observe**: rovi a prua nelle barche dei vecchi pescatori | `prompt:tale_action:thorn_branch`, `map_hint:bramble_shore` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `torn_nets`: reti strappate dove il lago è più calmo
- `missing_oars`: remi spariti nello stesso tratto
- `thorns_in_old_boats`: rovi tagliati tenuti a prua nelle barche dei vecchi pescatori

### Fasi

| Fase | Entra a | Domanda al giocatore | Comportamento | Attacchi |
| --- | --- | --- | --- | --- |
| 1 | 100% di Resolve | Restare fuori dalla sua portata e colpire il bordo che si alza | galleggia immobile; si sposta solo verso ciò che tocca l'acqua | `cu_wrap`, `cu_seize` |
| 2 | 50% di Resolve | Liberarsi colpendo il centro | segue il barchino; dopo un avvolgimento riuscito trascina | `cu_wrap`, `cu_drag`, `cu_seize` |

### Mosse

| Id | Mossa | Fase da | Segnale | Prep. | Attiva | Recupero | Danno / postura | Difese | Poi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `cu_wrap` | Wrap | 1 | rosso, da schivare: gli artigli del bordo si alzano tutti insieme, bagliore rosso sul bordo | 0.7 s | 0.4 s | 1.1 s | 12 / 25 | remare via, colpo al bordo che si alza (interrompe) | cu_drag, pausa |
| `cu_drag` | Drag down | 2 | rosso, da schivare: la superficie attorno si fa liscia e scura; solo dopo un avvolgimento riuscito | 0.9 s | 1.5 s | 1.2 s | 16 / 30 | tre colpi rapidi al centro | pausa 1,5 s in superficie (centro scoperto) |
| `cu_seize` | Seize | 1 | rosso, da schivare: un'increspatura corre verso l'oggetto caduto; prende remi, armi o esche | 0.8 s | 0.3 s | 1.0 s | 0 / 0 | non far cadere nulla vicino, lanciare apposta il ramo di rovi | cu_wrap |

### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| Il ramo di rovi | gettare in acqua un ramo di rovi (raccolto sulla riva dei rovi) entro 6 m dal cuero | -40%, postura rotta 4.0 s | lo afferra come una preda e si ferisce: si richiude su se stesso per 4 s | `cuero_thorned` | riga thorns: la riva dei rovi sulla mappa |

### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| caught | Resolve a zero e formula tenuta 2 s dal barchino | `cuero_catalogued=true` | — |
| fled | Wren sbiadisce o il barchino si rovescia | `cuero_lost_hunt=true` | torna immobile al largo con metà della Resolve persa; Wren riparte dal molo |


## 6. Mapinguari: l'urlo nel bosco umido

Seconda terra. È una creatura minore ma enorme, quindi la Resolve è 180 invece di 135. Il racconto dice dove colpire: l'ombelico, l'unico punto senza pelo, scoperto solo mentre urla. Due colpi all'ombelico chiudono quasi tutta la caccia.

### Righe della pagina

*As found*: "Devours."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `one_eye` | appearance | seen | An ape-faced giant with long dense fur, one eye, and a mouth from nose to belly. | **observe**: da lontano, nel giorno di festa; **fight**: rompergli la bocca ventrale | `highlight_part:belly_mouth` |
| `backward_hooves` | appearance | seen | He walks upright on donkey hooves turned backward. | **deduce**: orme all'indietro + grandi come un barile; **observe**: le orme nel fango | `sense:true_heading` |
| `navel` | fear_respect | heard | Bullets bounce off his fur. His navel is his only weakness. | **listen**: il cacciatore al campo; **fight**: colpire l'ombelico, che il libro registra | `highlight_part:navel`, `prompt:tale_action:navel_strike` |
| `bends_palms` | habit | heard | He bends palm trees to eat their fruit. | **observe**: le palme piegate lungo il fiume; **deduce**: frutti caduti + odore forte | `map_hint:bent_palms` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `backward_prints`: orme che puntano all'indietro
- `barrel_sized_prints`: orme grandi come il fondo di un barile
- `fallen_fruit`: frutti caduti sotto le palme
- `strong_smell`: un odore forte nell'aria vicino al fiume

### Fasi

| Fase | Entra a | Domanda al giocatore | Comportamento | Attacchi |
| --- | --- | --- | --- | --- |
| 1 | 100% di Resolve | Leggere l'agguato dalle fronde e dall'odore | sta nel folto; si sposta sempre al contrario di dove puntano gli zoccoli | `mp_ambush_leap`, `mp_vertical_bite` |
| 2 | 50% di Resolve | Colpire l'ombelico mentre urla | esce allo scoperto, urla e usa una palma piegata come clava | `mp_vertical_bite`, `mp_howl`, `mp_palm_swing` |

### Mosse

| Id | Mossa | Fase da | Segnale | Prep. | Attiva | Recupero | Danno / postura | Difese | Poi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `mp_ambush_leap` | Ambush leap | 1 | rosso, da schivare: le fronde si piegano e arriva un odore forte; bagliore rosso nel folto | 1.5 s | 0.4 s | 1.3 s | 22 / 40 | schivata, copertura piena | mp_vertical_bite, pausa |
| `mp_vertical_bite` | Vertical bite | 1 | bianco, parabile: la bocca si apre dal naso al ventre, arco bianco verticale | 0.6 s | 0.25 s | 0.9 s | 18 / 30 | parata, guardia, schivata | mp_howl, pausa |
| `mp_howl` | Howl | 2 | rosso, da schivare: il pelo si rizza e l'aria vibra; chi è entro 6 m perde la guardia per 2 s; mentre urla l'ombelico è scoperto | 0.8 s | 1.0 s | 1.4 s | 0 / 50 | allontanarsi oltre 6 m, colpo all'ombelico | mp_palm_swing |
| `mp_palm_swing` | Palm swing | 2 | rosso, da schivare: piega una palma con un braccio, le foglie frusciano, bagliore rosso sull'arco | 0.9 s | 0.4 s | 1.1 s | 20 / 35 | schivata, copertura piena | mp_vertical_bite, pausa |

### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| Il colpo all'ombelico | colpo pesante all'ombelico durante mp_howl | -25%, postura rotta 3.5 s | si piega in due e barcolla 3,5 s | — | riga navel: l'ombelico evidenziato |

### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| caught | Resolve a zero e formula tenuta 2 s | `mapinguari_catalogued=true` | — |
| fled | Wren sbiadisce | `mapinguari_lost_hunt=true` | torna nel folto con metà della Resolve persa; il taccuino scrive una riga (I-33) |

### In gioco (23/12/2026)

Il mapinguari vive nella Mapinguari Marsh di Cedar Deep (F01), fuori dall'asse principale. Scena `src/gameplay/creatures/mapinguari/mapinguari.tscn`, numeri in `src/resources/creatures/mapinguari.tres` e `src/resources/attacks/mp_*.tres`.

| Mossa | Come si legge e come si evita |
| --- | --- |
| Balzo d'agguato | Si acquatta, l'occhio cerca Wren. A 0,67 s smette di girarsi: il punto dove cadranno i pugni si segna a terra in rosso. Vola lì qualunque cosa faccia Wren; un tronco lo ferma |
| Morso verticale | Le labbra si aprono di lato dal naso al ventre, le braccia si allargano; il lampo bianco dice che si para |
| Urlo | Afferra le proprie labbra e le strappa di lato. L'onda arriva a 6 m, toglie postura e spinge via; oltre non tocca. L'ombelico resta scoperto fino a 0,35 s dopo l'urlo |
| Ramo strappato | Strappa dal suolo un ramo di cedro caduto, lo porta dietro la spalla destra e falcia da destra a sinistra; poi lo lascia cadere |

- **Ombelico**: fuori dall'urlo il punto non prende colpi. Un colpo pesante toglie il 25% di Resolve, scrive la riga `navel` e lo piega in due per 3,5 s.
- **Bocca**: rotta (70 punti) scrive la riga `one_eye` e toglie il morso verticale.
- **Seconda metà**: il balzo sparisce, entrano urlo e ramo.
- **Scelte da confermare**: a Cedar Deep non ci sono palme, quindi la clava è un ramo di cedro; la riga `bends_palms` resta nel libro ma le palme piegate non sono ancora nel livello.
- **Da fare**: la perdita della guardia per 2 s (Wren non ha ancora questo stato: per ora c'è il solo danno alla postura), gli indizi a terra e il fatto `mapinguari_lost_hunt`.


## 7. Volpe a nove code: la dama della corte in rovina

Seconda terra. La via principale è il patto: rispondere all'indovinello, dire che è una volpe, mostrarle il difetto del suo sogno. Chi preferisce lottare può rompere la perla, che toglie i miraggi. Servirla con un inganno la fa ridere e la prova ricomincia più difficile.

### Righe della pagina

*As found*: "Deceives."

| Riga | Categoria | Tipo | Testo | Vie per scriverla | Cosa rivela |
| --- | --- | --- | --- | --- | --- |
| `nine_tails` | appearance | seen | A fox with nine bushy tails, white for the old and gold for the new. | **observe**: vederla di spalle mentre scuote le code; **deduce**: peli bianchi + peli dorati | `highlight_part:tails` |
| `woman_shape` | habit | seen | She often takes the shape of a beautiful woman. | **observe**: la dama con l'ombra di una coda sotto il mantello; **fight**: spaventarla e vedere la coda scoprirsi | `outline:true_form`, `prompt:trial:name_the_fox` |
| `pearl` | fear_respect | heard | Her power lives in a small pearl. | **listen**: il cantastorie al rifugio; **fight**: strapparle la perla | `highlight_part:pearl` |
| `tests_men` | tale | heard | She tests men with tricks, and some she ruins. | **listen**: la storia della corte caduta in rovina; **deduce**: re senza regno + dama senza nome | `prompt:tale_action:show_the_flaw` |

Appunti sciolti (osservazioni che non scrivono una riga da sole, servono alle deduzioni):

- `white_hairs_on_path`: peli bianchi sul sentiero
- `gold_hairs_on_branch`: peli dorati su un ramo
- `king_without_realm`: un vecchio re senza regno che mendica alla corte
- `woman_without_name`: nessuno alla corte sa il nome della dama

### Fasi

| Fase | Entra a | Domanda al giocatore | Comportamento | Attacchi |
| --- | --- | --- | --- | --- |
| 1 | 100% di Resolve | Riconoscere la volpe nella dama e rispondere all'indovinello | propone un indovinello o un servizio; se Wren attacca, si sdoppia in miraggi | `fx_mirage_step`, `fx_tail_flick` |

### Mosse

| Id | Mossa | Fase da | Segnale | Prep. | Attiva | Recupero | Danno / postura | Difese | Poi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `fx_tail_flick` | Tail flick | 1 | bianco, parabile: le nove code si aprono a ventaglio, bagliore bianco sulle punte d'oro | 0.5 s | 0.2 s | 0.8 s | 8 / 20 | parata, guardia, schivata | fx_mirage_step |
| `fx_mirage_step` | Mirage step | 1 | rosso, da schivare: si sdoppia in tre volpi; solo quella vera ha la perla che brilla; le false si dissolvono al contatto | 0.7 s | 0.3 s | 1.0 s | 6 / 15 | schivata, colpire quella con la perla | fx_tail_flick, pausa |

### Azioni del racconto e offese

| Azione | Quando scatta | Resolve | Effetto | Fatto registrato | Indizio |
| --- | --- | --- | --- | --- | --- |
| Rispondere all'indovinello | scelta di dialogo giusta (la risposta si capisce dagli appunti della corte) | -50% | ride e si siede sulla radice | `fox_riddle_solved` | riga tests_men |
| Chiamarla volpe | indicare la coda che non sparisce mentre è in forma di donna | -30% | la forma di donna cade | — | riga woman_shape |
| Mostrarle l'errore | scelta di dialogo: indicare l'inganno che lei stessa ha lasciato scoperto | -40% | il suo sogno svanisce: non può più fingere con Wren | — | riga tests_men |
| Strappare la perla | rompere la parte pearl nella lotta | -30%, postura rotta 3.0 s | perde i miraggi e barcolla | `fox_pearl_taken` | riga pearl |
| Offesa: dishonest_service | accettare il servizio e non farlo | +30% | ride di Wren: la prova ricomincia con un indovinello più difficile | — | — |

### Esiti

| Esito | Condizione | Fatti | Effetto |
| --- | --- | --- | --- |
| pact | indovinello e forma vera, senza colpi | `fox_pact=true` | dono: una perla di vetro (innesto da dono, da definire nel catalogo armi); si offre al libro |
| caught | Resolve a zero con la lotta | `fox_catalogued=true`, `fox_pearl_taken=true` | — |


## 8. Verifica dei dati

```text
anguana     via pact  righe 4 attacchi 0 azioni del racconto 3 esiti 2
rusalka     via hunt  righe 4 attacchi 3 azioni del racconto 1 esiti 3
cuero       via hunt  righe 4 attacchi 3 azioni del racconto 1 esiti 2
mapinguari  via hunt  righe 4 attacchi 4 azioni del racconto 1 esiti 2
nine_tailed_fox via pact  righe 4 attacchi 2 azioni del racconto 4 esiti 2

Tempo per azzerare la Resolve (Resolve tolta al secondo in uno scontro vero)
  rusalka_hunt   : senza racconto  1.5 min, con racconto  0.8 min, risparmio  50%
  cuero_hunt     : senza racconto  1.7 min, con racconto  0.4 min, risparmio  73%
  mapinguari_hunt: senza racconto  2.1 min, con racconto  0.2 min, risparmio  89%
  nine_tailed_fox_fight: senza racconto  1.9 min, con racconto  0.3 min, risparmio  82%

Nessuna osservazione: tutte le regole rispettate.
```

Le quattro cacce durano tra 1,5 e 2,1 minuti senza racconto e tra 0,2 e 0,8 con il racconto: dentro la fascia di 1-3 minuti e con un risparmio sopra il 40%. Il mapinguari risparmia di più perché il racconto indica proprio il punto debole. I minuti sono stime, da misurare nel prototipo.

## 9. Conflitti trovati con le schede della PR 181

Le schede sono Provisional; la sceneggiatura dell'atto II (`design/narrative/act2-cedar-deep-script.md`) è il documento sorgente della storia, quindi per ora seguo lo script e scrivo il conflitto in `docs/DECISIONS.md` (C-13):

- **As found di leshy e curupira scambiati.** Risolto il 21/12/2026 (C-13): le schede ora dicono leshy "Misleads." e curupira "Leads astray.", come lo script, la specifica, i dati e il prototipo.
- **As found di Ḫumbaba.** Risolto: la scheda usa la riga dello script, "Terrible. Kills those who enter the forest.".
- **Via del curupira.** Risolto il 21/12/2026: Hunt, come nella specifica e nei dati; la scheda del bestiario è allineata. Il tabacco chiude la caccia, azzerando la Resolve.

## 10. Cosa resta da fare

- **Narrativa**: confermare le righe in inglese delle cinque creature (vengono dalle schede, alcune sono mie) e chiudere C-13.
- **Level design**: posare le quattro betulle di Still Pool, la riva dei rovi, il percorso del mapinguari lungo il fiume e la corte della volpe.
- **Meccaniche** (io): generare le pagine `.tres` di queste creature quando le righe sono confermate, e la ricetta della corda nel catalogo armi.
- **Audio**: un suono per ogni segnale della colonna "Segnale", il canto dell'anguana che si abbassa, la musica della rusalka.
- **Trama**: il kelpie e Lady Ilda, quando la Cancelleria è decisa.
