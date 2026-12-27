# Narrows

Stato al 25/12/2026, ore 16 (Italia). Le PR in corso cambiano in fretta: prima di riprendere controlla la PR su GitHub.

## Stato
- **Fronte del porto finito (27/12, notte):** loggia del pesce, porta, scala, rimessa delle barche, tre case della terrazza e lastricato della banchina, al posto dei blocchi grigi ([fronte](../../production/qa/evidence/narrows-porto/fronte-finito-2026-12-28.jpg), [porta e scala](../../production/qa/evidence/narrows-porto/porta-e-scala-2026-12-28.jpg), [come si rifà](../../assets/art/environments/narrows_porto/README.md)). Restano grigi: rupi, torre, gru, barche, veleria, locanda, seconda scala, interno di Casa 2. Da fare: prova sul PC dell'insieme, scelta della pendenza del tetto della loggia, camminata di Valerio.
- **Luce e mare nel porto di prova (27/12):** mezzogiorno e tramonto (tasto H, J fa scorrere le ore), sole con il suo vero percorso che al tramonto passa nell'arco, mare con onde che girano verso la spiaggia, si rompono e bagnano la sabbia ([mare](../TECNICHE.md#mare-che-conosce-la-riva), [sole](../TECNICHE.md#sole-con-il-suo-vero-percorso)). Sul PC di Valerio: circa 5 ms e 1,5 GB a 1080p con Wren e armi, prima di ombre morbide e spruzzi. Wren in acqua fa cerchi e spruzzi e rallenta ([immagini](../../production/qa/evidence/narrows-porto/passi-in-acqua-2026-12-27.jpg)). Mancano: alba, pomeriggio, notte e mareggiata, suono. In corso: primo angolo finito di circa 10×10 m davanti alla loggia del pesce.
- **Porto nuovo, scena di prova (27/12):** `src/levels/narrows_porto/narrows_porto.tscn`, modello grigio percorribile, separato dalla terra attuale. Si apre con `godot --path . res://src/levels/narrows_porto/narrows_porto.tscn`. Tasti: B cambia telecamera (parte da "Proposta", scelta da Valerio), rotella distanza, K e L posizione di Wren, N luogo dopo. Le misure stanno solo in `tools/blender/narrows_porto/pianta.py`; dopo ogni modifica si lancia `esporta.py`. I 15 percorsi si ripetono nei test, avanti e indietro. La telecamera segue Wren attraverso porte e arcate; resta uno scatto ai gradini della gru.
- **Nascondiglio acceso (27/12):** la cassa nella fessura si apre e dà il lanciasagole, balestra fatta con due remi ([armi](../../design/mechanics/armi-oggetti-valuta.md#15-dove-si-trovano-le-armi-delle-terre)).
- **Scale e ingressi (27/12):** via le reti davanti a due case del quartiere rosa e la scala di banchina davanti alla pescheria; liberata la porta della schiera con bottega; il ponte del relitto ora regge ([controllo](../TECNICHE.md#controllo-degli-accessi), ripetuto nei test).
- **Oggetti da vicino (26/12):** botti, casse, cesti, panche, sacchi e i 23 lampioni a braccio sono quelli rifatti; controllati al loro posto, poggiano a terra. La fiammella dei lampioni ora sta nella lanterna, non sul palo.
- **Camini e pezzi sospesi (26/12):** il collare di pietre in cima ai camini tondi era staccato dalla canna; ora il comignolo si allarga e lo regge (`round_chimney` in `parts.py`, modelli corretti con `tools/pipelines/chimney_collar_fix.py`). Riattaccata l'edera di sei case `coast_lee_*` e la trave di `coast_terrace_hoist`. Le case rosa e la casa della banchina prendono la correzione quando vengono ricostruite.
- **Superfici con volume (26/12):** intonaco salato, pietra di banchina e legno scrostato con spessore; rupe, massi, scogli e pendii con strati e fratture, sabbia di marea nuova. Costo sul PC da misurare ([tecnica](../TECNICHE.md#atlante-con-volume-e-rocce-della-libreria)).
- **Vita negli ambienti (26/12):** gabbiani che risalgono la rupe e stanno sui pali, granchi sulla riva, sale e schiuma nel vento, reti, insegne e lanterne che dondolano. Dati in `src/levels/life/`, `src/levels/wildlife/data/` e `src/levels/kit/data/sway/` ([tecnica](../TECNICHE.md#vita-dellaria-stormi-pulviscolo-sciami)). Costo sul PC da misurare.
- **Dal collaudo a piedi (26/12):** la casetta sotto lo scafo a (42; 2,4) è girata di 180° e la sua porta si raggiunge dal sentiero (il retro, visto dal porto, ha due finestre accese). I luoghi sull'acqua prendono la quota dal pontile e non dal fondale: le scene `c10_unbound` e `c10_page` ora possono partire. Il banco del pesce della terrazza è fuori dal vicolo. La canapa delle reti ha un modello (`gather_hemp`) e sta nel punto libero accanto alla rastrelliera. Controllo delle porte: 30, nessuna irraggiungibile.
- **Forme della tavola (26/12, sera):** otto costruzioni del porto rimodellate (pescheria, due case-barca, affumicatoio, due case rosa, casa delle reti, faro) nei file `late_narrows_*.py` del kit, con porte, piante e collisioni di prima. Scale di pietra incassate fra massi e zolle al posto dei nastri grigi (`coast_stairs`, nuova `coast_harbour_climb`). Rupe del porto a lastroni larghi rotti da cenge d'erba (`BROAD` in `gen_rock.py`). [Prima e dopo](../../production/qa/evidence/environments/narrows-alla-tavola-3-2026-12-26.jpg). **Restano lontani dalla tavola:** il promontorio dritto dietro la pescheria (nella tavola c'è mare aperto con un borgo lontano), le case più piccole nell'inquadratura, il colore viola della roccia, la striscia di terreno nudo fra pontile e scala.
- **Ricomposta sulla tavola (26/12):** porto inquadrato come la tavola 09 (`gen_porto.py`): case su quattro ripiani contro la rupe, sperone col pino e ponte di corda percorribile, casa rosa sui pali, barca in secca. Tolte quattro case nascoste; la casa a ballatoio che porta alle stanze del tamburo e del sale è nel vicolo dietro (70,9; 13,4). Restano diversi il promontorio lungo dietro il borgo e il colore della roccia. Prima e dopo: `production/qa/evidence/environments/narrows-tavola-2026-12-26.jpg`.
- Cielo e sfondo lontano (26/12): cumuli bianchi come nella tavola; oltre le due rive proseguono rupi rosse con abeti, capo dopo capo, e lo stretto resta aperto a nord. Si regola in `tools/art/sky/ranges/narrows.py` e nel blocco `range` dei preset di luce ([tecnica](../TECNICHE.md#nuvole-e-sfondi-lontani-cotti-con-la-luce)).
- Nuvole (27/12): una dozzina di forme diverse che nascono, viaggiano col vento e si sciolgono; non più una striscia fissa. Si regolano nel blocco `clouds` dei preset di luce ([tecnica](../TECNICHE.md#nuvole-che-vivono)). Costo sul PC da misurare.
- Cortecce: i cedri hanno una variante propria, grigio argento e consumata dal sale; i pini del ciglio hanno placche sbiancate; tronchi, ceppo e radici portate dal mare rifatti: [elenco](../../design/art/cortecce-per-terra.md).
- Porto, terrazze, palafitte e saline della riva ovest, superfici 4K.
- Quartiere rosa su quattro strade con bucato, reti e casse (`extra_lee.py`), osservatorio, grotta-approdo, scogli (PR 753 e 771).
- Luce portata verso le tavole, rivista il 26/12: cielo azzurro pieno, nuvole bianco caldo, sera dorata e non più malva (`narrows_light_presets.json`, blocco `grade`). Il sole del pomeriggio ora sta di fronte a sinistra, come nella tavola (`sun_turn` -128; era -135 nella PR 836, scelto su foto senza le pareti di roccia, E-210): luce radente e calda sulla rupe, riflesso dorato sul mare, ombre viola che vengono verso chi guarda, tramonto dietro i pini. La mattina illumina il porto da davanti. Provato anche con le ombre della PR 801.
- Interni (26/12): sette stanze nuove (osservatorio con ballatoio, casa del guardiano, veleria, torre delle maree, casa della banchina, casa degli aquiloni, casa rosa) e 18 case che prima restavano chiuse ora si aprono. Restano chiuse: pescheria, casa delle reti, case basse e botteghe del quartiere rosa, palafitte, vicolo della riva ovest. Tutte le 36 porte hanno la soglia a terra e libera: la casa a ballatoio del porto è 0,9 m più indietro (i gradini finivano nel vuoto), banco del pesce, reti e panca non chiudono più due scalette del quartiere rosa. Scale di `nr_drum_house` e `nr_shell_shop` rifatte ad angolo, con pianerottolo e vano aperto nel soffitto; `nr_shell_up` ha 7,7 m² comodi (erano 5,2). `nr_salt_house` ha ancora la vecchia rampa dritta: si sale, ma è ripida.
- Scale interne (26/12): tutte a misura di Wren. La casa del sale sale ad angolo, con parapetto di pesci segati nel legno e il cassone del sale nel sottoscala; nella veleria la rampa è più dolce e la panca non sta più davanti. Controllo: `tools/godot/stairs_check.gd`.
- Chiome e foglie più piene e dettagliate da vicino: edera, gelsomino, cipresso e pino della costa ([scheda](../TECNICHE.md#chiome-a-rametti-dal-bordo-ritagliato), 26/12). Millisecondi da misurare sul PC.
- Luce, ombra e nervature nelle chiome (cedri, cespugli): fatto, in attesa della misura sul PC ([scheda](../TECNICHE.md#toni-di-luce-ombra-e-singola-foglia-nelle-chiome), 26/12).
- **Acqua (26/12, PR 840):** rupe, palafitte e barche si specchiano, via le stelline, riva bagnata. Da rifare: le pozze azzurre dipinte sulla spiaggia.

## Decisioni e perché

## PR
- Unite: 566, 682, 683, 693, 753, 764, 771.
- Aperte: 716 (sentieri delle terrazze).

## Problemi aperti
- Viste sul PC e non corrette: lampione con fiamma fuori, scogli a facce piatte, lastre rossicce squadrate, ciuffi neri alla base del palo.
- Vista terrazze in QHD 17,88 ms, sopra il limite.
- Un pino davanti alla porta di una casa barca e uno scrigno dentro il banco del pesce (PR 696).
- Dalla tavola mancano la fila di case contro la rupe, i pini contorti e l'osservatorio a padiglione.
- L'argano sta sulla spiaggia: nella tavola è su una terrazza di pietra accanto a una casa.

## Prossimo passo
Correggere i difetti della riva ovest.

## Dove leggere
- [livelli](../../design/levels/narrows/)
- cartella condivisa: notes/narrows-riva-ovest-prossimo-passo.md
