# Edifici e oggetti

Torna all'[indice di tutte le tecniche](../TECNICHE.md). Come si compila una scheda: [modello](../TECNICHE.md#modello-di-scheda).

### Kit dei contenitori
- **Che cosa fa:** Casse, bauli e barili animati che si aprono e contengono oggetti.
- **Stato:** in gioco. I contenitori sono posati nelle sette terre.
- **Dove sta:** `assets/art/3d/props/containers/`. Scheda dalla PR 722.
- **Costo:** Cloud: fino a circa 54 mila triangoli a contenitore, 81 MB di GLB in tutto. Millisecondi non misurati.
- **Fonte:** inventata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/contenitori/contenitori.jpg)
- **Esito in breve:** 56 modelli animati senza crediti
- **Problema:** 56 contenitori con apertura propria, senza crediti e senza texture nuove.
- **Come funziona:** script Blender sopra i kit di armi e oggetti; parti con perno e passi di un'unica animazione `open` (o una forma che si trasforma), superfici 4K condivise. Ai materiali morbidi (intrecci, corde, stoffe) si abbassa la maschera degli spigoli, altrimenti lo shader li consuma e li sbiadisce.
- **Come si usa:** `tools/blender/containers/build.py`, poi `link_weapon_materials.py`; in gioco `ContainerModel.create(...)`.
- **Limiti:** un solo livello di dettaglio; prestazioni sul PC non misurate.

### Luoghi con una funzione, letti da un elenco
- **Che cosa fa:** Banchi, soste, vedette e punti di pesca si aggiungono scrivendo una riga in un elenco.
- **Stato:** in gioco. A Scrivenhold e a Floe.
- **Dove sta:** Scheda dalla PR 762.
- **Costo:** Millisecondi e memoria sul PC **non misurati**.
- **Fonte:** inventata.
- **Esito in breve:** banchi, soste, vedette e pesca si aggiungono a una terra senza codice nuovo
- **Problema:** i luoghi nuovi erano solo scenografia, e ogni terra avrebbe chiesto codice proprio.
- **Come funziona:** `LandServices` (`src/levels/services/`) legge `<terra>_services.json` e costruisce segni sulla mappa, vedette, macchine, banchi, soste, lenze e cera calda; l'altezza viene dal terreno. I prezzi sono quelli del documento di design e una prova li confronta.
- **Misurato:** cloud: Wren, mossa come da un giocatore, sale la torre, usa il montacarichi nei due sensi e raggiunge ogni banco (`tools/godot/verify_scrivenhold_services.tscn`). Millisecondi e memoria sul PC **non misurati**.
- **Regole:** [luoghi-con-funzione.md](../../design/mechanics/luoghi-con-funzione.md).

### Oggetti di scena da vicino a doghe, vimini e funi
- **Che cosa fa:** Rifà gli oggetti con doghe, vimini e funi vere al posto dei disegni.
- **Stato:** in gioco. Su 37 arredi sciolti (tutte le terre) e 18 pezzi del kit (Pianure, Stillmere, Narrows, Cedar Deep, Eight Vales, Scrivenhold).
- **Dove sta:** `tools/blender/props_fine/`.
- **Costo:** I modelli dei 55 oggetti, tutti insieme, passano da 7,0 a 20,2 MB di memoria video; nessuna texture nuova. Millisecondi sul PC non misurati ([arredi](../../production/qa/evidence/oggetti-da-vicino/arredi-prima-dopo.jpg), [campi, lampioni e Scrivenhold](../../production/qa/evidence/oggetti-da-vicino/campi-lampioni-scrivenhold-prima-dopo.jpg)).
- **Fonte:** inventata.
- **Immagine:** [prima e dopo](../../production/qa/evidence/oggetti-da-vicino/arredi-prima-dopo.jpg)
- **Esito in breve:** 55 oggetti con giunti veri, senza texture nuove né crediti
- **Problema:** secchi, botti, sgabelli e staccionate avevano da 130 a 900 triangoli: pareti lisce con la venatura stirata, cesti con un disegno sfocato al posto dell'intreccio, vanghe in piedi da sole.
- **Come funziona:** una libreria di parti vere (doghe, cerchi ribattuti, assi con bordo consumato, pali torniti, funi ritorte, vimini, chiodi) prende colore dall'atlante comune. Ogni oggetto tiene nome, origine, ingombro e appoggio di quello che sostituisce, quindi le disposizioni delle terre non cambiano.
- **Come si usa:** `tools/blender/props_fine/run.py <hp_house_kit> <interiors> [nomi]` per gli arredi; `tools/blender/village_kit/build.py` per i pezzi del kit (file `props_fine/kit_*.py`), poi `relod.py` sulle cartelle rifatte. Foto con la luce e i materiali del gioco: `tools/godot/props_stage.tscn`.
- **Misurato:** cloud, 26/12. I modelli dei 55 oggetti, tutti insieme, passano da 7,0 a 20,2 MB di memoria video; nessuna texture nuova. Millisecondi sul PC non misurati ([arredi](../../production/qa/evidence/oggetti-da-vicino/arredi-prima-dopo.jpg), [campi, lampioni e Scrivenhold](../../production/qa/evidence/oggetti-da-vicino/campi-lampioni-scrivenhold-prima-dopo.jpg)).
- **Nelle terre:** cloud, 26/12, stesse inquadrature prima e dopo, senza Wren e armi, texture importate a 1024 px. Memoria dei modelli dell'intera terra: Hollow Plains 813 → 825 MB, Scrivenhold 432 → 437, Cedar Deep 382 → 387, Eight Vales 362 → 365; texture uguali. Appoggio a terra e luce uguali a prima ([tavola](../../production/qa/evidence/oggetti-da-vicino/nelle-terre-prima-dopo.jpg)). Narrows fotografata dopo l'unione: tutto a posto, corretta la fiammella dei lampioni; a Stillmere e Floe nessuno di questi oggetti è sparso all'aperto. `pop_check.py`: 36 cambi di modello, 0 da rifare.
- **Limiti:** le stanze già costruite tengono i vecchi arredi nel proprio GLB finché non si rifanno. `relod.py` prima della PR 846 toglieva la catena ai due lampioni e la lanterna restava sospesa; con la versione di ora no. I colori si giudicano nel gioco: in Blender il legno del kit sembra più caldo di quanto è (`f_warm` compensa).

### Ricomporre un borgo sulla sua tavola
- **Che cosa fa:** Sposta gli edifici di un borgo finché l'inquadratura coincide con la tavola.
- **Stato:** in gioco.
- **Dove sta:** `design/levels/cedar-deep/gen_village.py`, `gen_gorge_rock.py`, `tools/blender/village_kit/late_cedar*.py`; `design/levels/floe/campo.py`, `narrows/gen_porto.py`, `scrivenhold/gen_city.py`, `eight-vales/extra_borgo.py`, `hollow-plains/recompose_borgo.py`, `stillmere/tavola_villaggio.py`. Scheda dalla PR 786.
- **Costo:** non misurato.
- **Fonte:** inventata.
- **Esito in breve:** stessa inquadratura della tavola, pezzi spostati dai dati
- **Che cosa fa:** avvicina un villaggio già costruito alla sua tavola senza rifarne i modelli.
- **Come:** si mette una telecamera fissa nel punto da cui è disegnata la tavola (`villaggio_tavola` in `cedar_deep_shots.gd`), si elencano le differenze di posizione, quota e primo piano, poi si cambiano solo i dati di `gen_village.py`. Terreno, roccia, strade e percorsi dei paesani si rigenerano.
- **Attenzioni:** la strada va scavata prima di alzare la terrazza, altrimenti taglia lo sperone; la zona di roccia scolpita sfuma negli ultimi 6 m, quindi va tenuta più larga della parete; i posti dei paesani (anche i punti di uscita) seguono l'edificio a cui appartengono; dove il cortile è battuto si aggiunge un poligono `bare` alle regole del verde.
- **Secondo giro, prima le masse:** spostare i pezzi non basta se le proporzioni non sono quelle della tavola. Si misura quanto occupa ogni massa nella tavola (altezza della casa, larghezza dei tronchi, cielo libero) e si cambiano solo quelle: una casa più alta, i due alberi scalati, pochi alberi lontani ripetuti per chiudere il cielo. I piccoli oggetti del primo piano si tolgono, non si aggiungono. Il confronto si fotografa nel formato della tavola, non in 16:9, altrimenti ai lati entra vuoto che la tavola non ha.
- **Terzo giro, i conti prima delle foto:** posizione e quota di un pezzo si ricavano dalla tavola con la proiezione della telecamera (spostamento sullo schermo = distanza laterale x focale / profondità), poi si scatta una foto sola di conferma. Le distanze fra i pezzi si misurano sui vertici dei `.glb` messi al loro posto, prima di importare.
- **Quarto giro, vicino e lontano insieme:** ogni cosa sparsa (cuscini di muschio, attrezzi, erbe, pietre) ha un sorteggio suo (`random.Random` con un seme preso dal nome o dalla forma), non quello comune: così i tre modelli mostrano gli stessi pezzi nello stesso posto. Poi il LOD1 si ricava dal ricco con `relod.py`: sulla casa dei boscaioli la parte che cambia aspetto a 28,6 m scende dal 27% al 5%. Per il LOD2 `relod.py` è stato provato e scartato: con così pochi triangoli le tinte delle assi si mescolano (da 13 a 18% sulla casa con la loggia), meglio il modello costruito apposta.
- **Quinto giro, un aiutante per edificio (Narrows, 26/12):** quando la composizione è giusta ma le case restano generiche, ogni edificio si rifà da solo contro il proprio ritaglio della tavola, in un file `late_<terra>_<pezzo>.py` che sostituisce il vecchio per nome. Si dichiarano intoccabili porta, pianta dei muri e scatole di collisione: così interni, percorsi e abitanti non si muovono, e il layout cambia solo per i fumi. Quello che avvicina di più è il contorno: colmi insellati, punte rialzate, gronde spesse, tronchi curvi al posto di quelli dritti.
- **Rupe a lastroni e cenge:** in `rock_sculpt.py` la voce facoltativa `broad` allarga le lastre (3,7 m invece di 1,9) e spinge fuori la roccia sotto ogni cengia: sopra resta un ripiano che prende l'erba da solo, perché il muschio segue la normale. Le terre che non la chiedono escono identiche.
- **Fili d'erba ai muri:** `SAME_TUFTS` in `hollow_plains_house_kit.py`: per i pezzi `forest_` cinque fili per ciuffo in tutti i modelli, invece di 16, 6 e 3.
- **Bosco che chiude il cielo in ogni direzione:** oltre alla vista della tavola si fotografano quattro lati da cinque punti dove il giocatore cammina, e i giganti si mettono dove manca il bosco (`BOSCO_GIRO`), scegliendo il punto con un conto: lontano da strade, acqua e oggetti, su terra piana. Per non pagare triangoli si usa `lod_bias` sull'albero (`TreeLibrary.build`): stesso modello già in memoria, che si alleggerisce prima. Cambiare invece `lod_ends` crea una seconda copia del modello (+6 MB).
- **Fogliame viola da una foglia verde:** una tinta moltiplica, quindi non può aggiungere il blu che la foglia non ha: al sole usciva salmone. `leaf_gain` porta la tinta sopra 1. La foschia resta grigio-azzurra: se vira al viola tinge anche i tronchi vicini.
- **Vene del legno:** `log`, `plank` e `root` seguono la lunghezza vera del pezzo; oltre 2,2 m la vena si specchia invece di stirarsi. Le teste dei tronchi vogliono una tinta quasi bianca: l'atlante ha già gli anelli dorati e una tinta ocra li scurisce.
- **Colore, trovare la causa:** stessa vista a bassa risoluzione, cambiando una cosa sola per volta (tinte della corteccia, poi foschia), e media dei colori negli stessi riquadri della tavola.
- **Neve modellata contro brina comune (Floe, 26/12):** la brina di `kit_surface.gdshader` imbianca tutto ciò che guarda in su, e un falò rifatto con cura tornava bianco come il resto. I pezzi vicini al fuoco o usati di continuo si elencano in `KitLibrary.SWEPT` con quanta brina togliere (0..1): resta solo la neve modellata.
- **Neve posata sui pezzi (Floe, 26/12):** superficie `M_HP_FloeSnow` (`M_SNOW` nel kit): nel gioco prende la neve del terreno in proiezione dal mondo, con la tinta `FLOE_DRIFT_TINT` che la accorda al manto. Mai la zona intonaco dell'atlante, che su Floe è pelle cucita.
- **Roccia bruna in primo piano (Floe, 26/12):** superficie `M_HP_FloeBluff` (`M_BLUFF` nel kit): colore dai vertici, grana e fratture con volume dalla [libreria](superfici.md#atlante-con-volume-e-rocce-della-libreria) (`FLOE_BLUFF_ROCK`), nessuna texture nuova. La superficie dell'osso, usata prima, da vicino sembrava legno. Per un masso alto 2,6 m visto a due metri servono circa 11.000 triangoli: con 5.000 si vedevano le facce.
- **Telecamera ricavata, non cercata a occhio:** dalla riga dell'orizzonte, dal campo visivo e da una cosa di misura nota (una porta, una casa del kit) si calcolano altezza, distanza e lato dell'occhio. A Floe la prima telecamera a occhio era troppo lontana e faceva sembrare sbagliate cose già giuste.
- **Senza spostare il caso:** se la terra è seminata con numeri casuali, si scava e si sposta per ultimo, a pezzi già posati (`baia.py`, `rupe.py`, `campo.py` a Floe, `gen_porto.py` a Narrows): il resto della terra non cambia.
- **Che cosa segue una casa spostata:** luci, fumi, cumuli di neve, posti dei paesani, orme, casse e soprattutto le stanze di `*_rooms.json`, che riconoscono la casa dal punto in cui sta. Alla fine si passa `doors_check.gd` su tutta la terra.
- **Secondo passaggio:** quando i pezzi sono al posto giusto ma la scena non somiglia ancora, di solito si toglie: sagome grandi in un arco solo, un punto luce, oggetti sparsi via (Floe, 82 pezzi in meno), case di tre quarti invece che di fronte, un lato aperto sul vuoto (Eight Vales).
- **Misure:** `land_views` aspetta la fine di `PaintWarmup` prima di fotografare. Nei primi 30 fotogrammi i campioni di vernice contavano come disegni (4.503 invece di 1.039 nella stessa vista) e alcuni si vedevano nella foto.
- **Senza aggiungere peso:** a Stillmere, al limite della memoria video, si è ricomposto il villaggio spostando, girando e scalando solo pezzi già posati (`tavola_villaggio.py`): 9-12% di triangoli in meno. Un edificio con scale, dopo averlo scalato, si risale con la capsula di Wren.
- **Quando i pezzi sono a posto ma le forme no:** si misura ogni edificio sulla tavola (larghezza, altezza, spessore) e si rifa' solo quello, tenendo porte, solai e collisioni, cosi' stanze e percorsi non cambiano. Un sotto-agente per edificio, ognuno col suo `late_*.py`; alla fine un solo passaggio per uniformare colori e facce (Pianure e Stillmere, 26/12).
- **Applicata il 26/12 a:** Floe, Narrows, Scrivenhold (due tavole), Eight Vales, Pianure, Stillmere.
- **Attenzioni alla scala:** un albero ingrandito ha radici, lanterne, anelli e corpo solido da ricalcolare; `object_placer.gd` ora scala anche il raggio solido del tronco.

### Scala ad angolo con il vano aperto
- **Che cosa fa:** Una scala ad angolo con il soffitto aperto, dove Wren e la telecamera passano senza urtare.
- **Stato:** in gioco. In tre case delle Strette e una delle Valli (26/12/2026); il solo vano aperto, sopra la rampa dritta di prima, in casa da tè, mulino ad acqua, locanda e sala dei boscaioli.
- **Dove sta:** E-177, README degli interni. Scheda dalla PR 820.
- **Costo:** circa 33.000-43.000 triangoli e 5 MB di memoria video in più per stanza (cloud, 26/12/2026). Millisecondi non misurati.
- **Fonte:** adattata
- **Esito in breve:** Wren e telecamera salgono senza toccare il soffitto, in stanze di 6 m
- **Problema:** in una stanza di 6 m una rampa dritta lascia poco posto davanti al primo gradino, e sotto un soffitto chiuso la telecamera finisce addosso a Wren.
- **Come funziona:** tre gradini lungo un muro, pianerottolo nell'angolo, nove gradini lungo l'altro muro. Sopra la rampa il soffitto si apre sui muri del piano di sopra. `cam_top` alza il limite della telecamera e il solaio attorno al vano la ferma altrove.
- **Come si usa:** `o85_turn_stair` in `tools/blender/hollow_plains_interiors_85.py`, con legno, tinte, parapetto e pomo di ogni casa. Dove manca l'angolo libero basta `o86_open_well` (`_86.py`): taglia il soffitto già fatto sopra la rampa esistente e chiude il vano con travi, muri e solaio per la telecamera.
- **Prova in locale:** il giro `check=rooms` e `check=camera camera=rooms` gira nel cloud in circa 2 minuti su un progetto ridotto, con i soli `.glb` della terra.
- **Misurato:** Wren nascosta 11 s su 392 di giro nelle case delle Strette, contro 14 su 405 della vecchia rampa, e mai sulla scala; circa 33.000-43.000 triangoli e 5 MB di memoria video in più per stanza (cloud, 26/12/2026). Sul PC non misurato.
- **Limiti:** chiede un angolo libero di 3,3 x 1,9 m; il piano di sopra non si vede dal vano, è un cambio di stanza.

### Porto grigio portato in Godot come dati
- **Che cosa fa:** La scena costruisce da sola muri e collisioni leggendo un file di testo.
- **Stato:** nel porto di prova. Usata nel porto di prova.
- **Dove sta:** [scena](../../src/levels/narrows_porto/narrows_porto.gd). PR 889.
- **Costo:** un file di testo da 130 kB. Millisecondi non misurati.
- **Fonte:** inventata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/porto-grigio-2026-12-27.jpg)
- **Come funziona:** Modello grigio portato in Godot come dati (`esporta.py` → `porto_grigio.json`): la scena costruisce da sola maglie e collisioni, senza `.glb`.
- **Esito:** Un solo file di testo da 130 kB, si rigenera in due secondi quando cambia `pianta.py`. Camminando si trovano difetti che i raggi non vedono: fessure accanto alle scale e un vuoto di 25 m dietro la locanda.

### Edificio costruito pietra per pietra
- **Che cosa fa:** Uno script mette ogni pietra, tegola e asse, tutte un po' diverse.
- **Stato:** nel porto di prova. Usata nel primo angolo del porto.
- **Dove sta:** [script](../../tools/blender/narrows_porto/angolo_loggia.py). PR 889.
- **Costo:** 470 mila triangoli per loggia, lastricato e oggetti. Millisecondi non misurati.
- **Fonte:** inventata.
- **Immagine:** [confronto](../../production/qa/evidence/narrows-porto/angolo-loggia-confronto-2026-12-27.jpg)
- **Come funziona:** Edificio costruito pietra per pietra da script (`pezzi_veri.py`): blocchi smussati e storti, conci d'arco, ardesie, assi, botti a doghe, vimini intrecciato, ognuno con la sua tinta nei vertici e la grana girata a caso.
- **Esito:** Si rifà in 6 secondi dalle misure della pianta, quindi una correzione degli spazi non butta via niente. 470 mila triangoli per loggia, lastricato e oggetti, zero crediti. Le pietre vanno tagliate sul dorso dell'arco: con giunti inclinati vengono schegge.

### Un aiutante per edificio con pezzi comuni
- **Che cosa fa:** Più edifici crescono insieme con gli stessi pezzi e restano nello stesso stile.
- **Stato:** nel porto di prova. Usata per porta, scala, rimessa e case.
- **Dove sta:** [script](../../tools/blender/narrows_porto/). PR 889.
- **Costo:** non misurato.
- **Fonte:** inventata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/porta-e-scala-2026-12-28.jpg)
- **Come funziona:** Un sotto-agente per edificio, tutti con la stessa libreria di pezzi, lo stesso esempio approvato, un tetto di triangoli e un'anteprima in Cycles da 30 secondi (`anteprima.py`).
- **Esito:** Quattro edifici in circa 16 minuti, nello stesso stile senza uniformarli dopo; ognuno scrive solo file propri e la scena la monta una sola sessione.

### Ardesie e ceste semplificate da lontano
- **Che cosa fa:** Da lontano sostituisce tegole e vimini fini con un'immagine che non tremola.
- **Stato:** nel porto di prova. Usata per tetti (24 m) e ceste (8 m).
- **Dove sta:** [cottura](../../tools/blender/narrows_porto/tetto_lontano.py). PR 889.
- **Costo:** 4 MB in tutto. Millisecondi non misurati.
- **Fonte:** nostra.
- **Come funziona:** Ardesie da lontano cotte in una texture che si ripete, con cambio netto (`far_from` in `FinishedCorner`).
- **Esito:** Lastre e vimini più fini di un pixel tremolano a ogni passo, le mipmap no; 4 MB in tutto. Le lastre di bordo sono ripetute identiche dall'altra parte: nessuna giunta. Scartati: il passaggio a puntini di Godot (si vede attraverso la cesta) e la cesta liscia senza intreccio (sembra un secchio). Il tremolio si misura con `tools/godot/shimmer_check.tscn`.
- **Misurato:** scelta contro due alternative scartate (puntini di Godot e cesta liscia). Il tremolio si misura con `shimmer_check`, ma i numeri non sono annotati; millisecondi non misurati.
- **Verdetto:** **Buona contro il tremolio; effetto sulla fluidità non misurato.** Costa 4 MB.

### Torre a facce con pietre piegate sugli spigoli
- **Che cosa fa:** Una torre ottagonale in cui le pietre d'angolo sono intere, una lunga e una corta, e non due muri accostati. In alto una galleria più larga del fusto, portata da mensole; gli spigoli dal lato del vento sono rotti davvero.
- **Stato:** nel porto di prova. Usata per la torre della luce, rifatta il 29/12 alle misure nuove (22,7 m, galleria a 17,5 m); lo stesso giorno la scala di pietra a giro ha preso il posto dei pioli e il fusto è passato a calce consumata su pietra scura (scelte di Valerio). Sempre il 29/12, su richiesta di Valerio, la scala non è più appesa: posa su un muro pieno dal primo all'ultimo gradino. Una prima versione, piena solo in basso e con un arco sopra la tavola di marea, è stata respinta.
- **Dove sta:** [script](../../tools/blender/narrows_porto/torre.py), dopo ogni modifica alle misure si rilanciano `esporta.py`, `mare.py`, `tetti.py`, `posa_porto.py` e `zone.py`; misure in [pianta.py](../../tools/blender/narrows_porto/pianta.py), [fuoco](../../src/levels/narrows_porto/light_tower.gd). PR 910, 934 e 938. Scala e calce: [scala_a_giro.py](../../tools/blender/narrows_porto/scala_a_giro.py). Base della scala: [base_scala.py](../../tools/blender/narrows_porto/base_scala.py).
- **Costo:** 534 mila triangoli da vicino (con la scala appesa 456 mila, con i pioli 359 mila), 84 mila da lontano. File 28,5 MB (con la scala appesa 22,8). Il muro è diviso in due pezzi, verso il paese (53 mila) e verso il largo (185 mila), che passano alla versione lontana a 24 e 22 m. Nessuna texture nuova. Millisecondi da misurare sul PC.
- **Fonte:** nostra.
- **Immagine:** [base della scala, prima e dopo](../../production/qa/evidence/narrows-porto/torre-base-scala-2026-12-29.jpg), [torre finale](../../production/qa/evidence/narrows-porto/torre-calce-scala-2026-12-29.jpg), [con i pioli](../../production/qa/evidence/narrows-porto/torre-finita-2026-12-29.jpg), [prima versione](../../production/qa/evidence/narrows-porto/torre-gru-2026-12-28.jpg)
- **Come funziona:** ogni pietra d'angolo è un blocco solo, piegato lungo lo spigolo, con una riga di punti proprio sulla piega; i corsi girano alla stessa quota su tutte le facce e si fermano alle quote di porta e feritoie. La rete delle pietre si dirada sopra la testa, ma resta fitta sul lato della gru. Il fusto è diviso in due pezzi a 9,4 m, così dalla banchina la parte alta è già quella lontana.
- **Danni:** `ROTTI` dice quale spigolo, a che quota e quanto; ogni pietra si rompe a piani inclinati, non a onde, e dove manca più di 15 cm la pietra non c'è e si vede il pietrame. `TOLTE` elenca le quattro pietre uscite dal muro. Le due pietre dell'angolo del parapetto sono quelle posate lì accanto.
- **Versione lontana e ombra:** lo stesso script, con gli stessi numeri a caso, rifà ogni pezzo a spigoli vivi: stesse tinte negli stessi posti, un ottavo dei triangoli. La tinta lontana si scurisce del 20-25% (`OMBRA_DELLE_GIUNTE`), perché mancano giunte e smussi. L'ombra è un corpo pieno di poche facce, un dito dentro le pietre (`Ombra_<pezzo>` nel modello; senza, la getta la versione lontana: `far_shadows` in `FinishedCorner`).
- **Base della scala:** un muro pieno a otto lati, dalle lastre al fondale (−1,6 m) o alla banchina, da 14° (accanto alla porta) a 326° (l'arrivo in galleria). La faccia sta a 4,95 m dall'asse in basso e 4,55 in cima (`GIRO.facciata`), le lastre escono di 7 cm: niente archi, mensole o sbalzi. In cima un cordone di conci inclinati riceve i gradini. Il muro finisce accanto alla porta con una testa a cantoni chiari. La tavola di marea sta sull'ultimo lato, sopra il ripiano, che per questo si è allargato di 1,2 m verso la gru; la fune esce da una bocca nel muro (`BOCCA`). L'acqua esce da cinque doccioni e dagli scoli; tre feritoie della torre restano aperte, svasate nel muro nuovo. Pietre a zone (scisto, pietra scura, licheni, rappezzi di arenaria), fascia di marea. La prova è `test_the_winding_stairs_stand_on_masonry`: cerca il pieno sotto ogni gradino, al centro e vicino all'orlo, fino all'acqua.
- **Pietre che nessuno vede:** `togli` elimina i pezzi sepolti per intero (torre dietro il muro, muro dentro il ripiano) e `pezzi_veri.murato` non fa i fianchi delle pietre dietro la malta: il secondo da solo vale 78 mila triangoli, senza differenze a vista.
- **Scala a giro:** 60 lastre murate, misure in `pianta.GIRO`. Si cammina larghi da 1,4 a 1,8 m; in cima la testa resta fuori dalle mensole della galleria. Il corpo di Wren sale su una rampa liscia che tocca gli spigoli dei gradini, i piedi trovano i gradini veri. A ponente sei gradini hanno la punta consumata e la cima è strappata, ma il muro sotto è intero. La prova è `test_the_winding_stairs_of_the_tower_up_and_down`, telecamera compresa.
- **Calce caduta:** una pelle sola, una griglia avvolta alla torre. Dove è sana sta 3 cm fuori dalle pietre, dove è caduta scende dietro: il bordo lo disegnano le pietre stesse. Cade dal lato del vento, al piede e attorno alle lastre murate. Le pietre tutte coperte si tolgono dal modello.
- **Foro e fumo (1/1/2027):** il tetto ha in cima un foro a otto lati (`FORO`, 72 cm di raggio) annerito dalla fuliggine, coperto da un cappello di bronzo su otto colonnine (`CAPPELLO`, `ALZATO`): la pioggia resta fuori, il fumo esce tutto attorno. Due fumi a sei luci in `light_tower.gd`: una colonna dalla fiamma al foro, e sopra un anello largo quanto il cappello che si richiude e piega col vento. [Prima e dopo](../../production/qa/evidence/narrows-porto/culla-fumo-lanterne-anelli-2027-01-01.jpg).
- **Tinta:** pietra scura nel fusto, cantonali, fasce e gradini chiari: così la torre si stacca dalla banchina, che le somigliava troppo. Il gioco legge la tinta dei vertici lineare: un grigio 0,33 sembra chiaro, per la pietra scura serve circa 0,2. Vicino al bordo della calce la pietra tiene un velo chiaro: senza, da lontano le chiazze sembravano il manto di una mucca. In pieno sole il fuoco dà il 12% della sua luce (`fire_by_day`), la sera tutta.
- **Errori da non rifare:** con pochi punti la pietra d'angolo tagliava lo spigolo e spuntava la malta; con le rotture fatte di seni la pietra sembrava un cartone delle uova; lastre e mensole della scala avevano le facce rovesciate (E-281); la malta di due muri sullo stesso piano sfarfalla.

### Banchina, scala e scivolo dalla linea della salita
- **Che cosa fa:** Muri, gradini e rampa di pietra che si tagliano da soli sulla pendenza; i bassi sono scuri e verdi dove arriva la marea.
- **Stato:** nel porto di prova. Usata per scala sull'acqua, scivolo delle barche, spalle e undici parapetti.
- **Dove sta:** [script](../../tools/blender/narrows_porto/riva.py). PR 910.
- **Costo:** 265 mila triangoli da vicino in 14 pezzi, 39 mila da lontano, nessuna texture nuova. Millisecondi da misurare sul PC.
- **Fonte:** nostra.
- **Immagine:** [scala e scivolo](../../production/qa/evidence/narrows-porto/scala-scivolo-2026-12-28.jpg)
- **Come funziona:** lo scivolo nasce in piano, lastre e guide insieme, e poi prende la pendenza; le pietre dei fianchi sopra la linea si schiacciano su di essa e quelle tutte sopra si tolgono. Godot misura la distanza dal centro del pezzo, quindi un muro lungo passa alla versione lontana più tardi: lo script stampa la distanza giusta per ognuno.

### Barche a fasciame, asse per asse
- **Che cosa fa:** Due barche a doppia prua, con corsi, costole, caviglie, banchi, vela serrata e cime: una sotto la gru, una sullo scivolo.
- **Stato:** nel porto di prova dal 29/12.
- **Dove sta:** [script](../../tools/blender/narrows_porto/barche.py), ingombri in `pianta.py` (`BARCA_VELA`, `BARCA_REMI`), nodo `Barche`, prova `test_narrows_boats.gd`.
- **Come funziona:** una funzione sola dà il punto dello scafo per lunghezza e altezza; ogni asse, costola, orlo e banco la segue, quindi tutto combacia. All'interno i corsi si accavallano di 4 mm: senza, fra le assi passava la luce. Chiglia e dritti sono un corpo solo curvato. Alga solo fuori e sotto la linea dell'acqua, sale e sole sui colori dei vertici. La vela è un tubo con pieghe lunghe, stretto dalle rizze, sul materiale nuovo `tela`.
- **La funzione decide la forma:** l'albero sta a proravia della stiva perché la gru gira verso est, e lì l'avrebbe urtato; il pennone è brandeggiato verso il mare e nella stiva non ci sono banchi, così la cesta scende fino al paiolato (0,56 m). Sotto l'orlo la gru non gira. La barca a remi poggia su tre rulli di traverso alle guide, con le zeppe, e la trattiene una cima all'anello in banchina.
- **Collisioni:** scafo cavo a prismi. Le sponde sono larghe 24 cm: Wren cerca l'orlo 20 cm oltre la faccia che tocca, e con sponde sottili non riusciva a salire.
- **Costo:** 122 mila triangoli da vicino, 12 mila da lontano, circa 11 MB in più di memoria video con la trama della tela, già in libreria, compressa e con mipmap. Millisecondi da misurare sul PC.
- **Fonte:** nostra; tavola 7.
- **Immagine:** [prima e dopo](../../production/qa/evidence/narrows-porto/barche-2026-12-29.jpg)

### Cengia di roccia sul filo del grigio
- **Che cosa fa:** Una strada bassa di roccia viva sotto un muro di terrazza: masso caduto, tratto crollato da saltare, scala di pietra, scala di corda, anelli e cime.
- **Stato:** nel porto di prova dal 29/12, solo nella scena con le zone nuove (`narrows_zone.tscn`, nodi `Cengia` e `CengiaPiante`).
- **Dove sta:** [script](../../tools/blender/narrows_porto/zone/cengia.py): `cengia.py USCITA.glb PIANTE.tres`; prova `test_the_finished_pieces_take_their_place` e i percorsi "Lungo la cengia", "Ritorno per la cengia", "Su per la scala di corda". Da rilanciare dopo `zone.py`.
- **Come funziona:** il volume grigio si rimaglia a 8,5 cm e si scolpisce con gli stessi strati della rupe (`rupe_strati.py`, calcolati dal posto nel mondo): roccia nuova e vecchia continuano l'una nell'altra. Dove Wren mette i piedi la superficie scende al massimo di qualche centimetro dal filo delle collisioni, che restano quelle del grigio; sott'acqua la roccia è libera di sporgere e rientrare.
- **La funzione decide la forma:** il masso viene dalla nicchia che si vede sopra di lui, con i bordi sui piani degli strati; ha gli strati storti perché è caduto. I doccioni scolano la terrazza e lasciano la striscia scura sul muro. La roccia si abbassa dietro la scala di corda, così i pioli si leggono sulle pietre chiare. Accanto al varco la rupe scende dritta (`posa_porto.py`, gruppo veleria): prima aveva un gradino basso che sembrava una strada.
- **Parapetti con un varco:** `leaves` in `FinishedCorner` toglie da un modello già fatto i pezzi che un altro sostituisce. I due parapetti finiti chiudevano la scala e la scala di corda.
- **Costo:** 365 mila triangoli da vicino in 16 pezzi, 87 mila da lontano, file da 24 MB. Nessuna texture nuova: `rupe.tres` usa quelle della riva. Millisecondi e memoria video da misurare sul PC.
- **Fonte:** nostra; tavole 7 e 8, tavola di dettaglio della cantina.
- **Immagine:** [cengia finita](../../production/qa/evidence/narrows-porto/cengia-2026-12-29.jpg)
- **Errori da non rifare:** una nicchia fatta con un ovale sembrava un uovo; un anello su una pietra quadrata applicata sembrava incollato, ora la roccia ha una faccia piana dove si inchioda la piastra; con `replaces` sparisce tutto il pezzo grigio, quindi anche il pavimento sopra: va rifatto insieme al muro.

### Protezioni che si vedono al posto delle barriere invisibili
- **Che cosa fa:** Reti ad asciugare, vele, graticci, sbarre e una siepe dove Wren non può passare, così il limite ha una ragione che si legge.
- **Stato:** nel porto di prova dal 29/12, solo nella scena con le zone nuove (nodi `Protezioni`, `ProtezioniPiante`, `ScaleAlte`).
- **Dove sta:** [protezioni](../../tools/blender/narrows_porto/zone/protezioni.py): `protezioni.py USCITA.glb PIANTE.tres`; [scale alte](../../tools/blender/narrows_porto/zone/scale_alte.py): `scale_alte.py USCITA.glb`. Le barriere (`argini`) stanno in `zone/revisione.py`; prove `test_nobody_gets_on_a_roof` e `test_the_finished_pieces_take_their_place`. Da rilanciare dopo `zone.py`.
- **Come funziona:** la collisione resta la barriera del grigio, il modello le dà un motivo: la veleria stende vele e reti da rattoppare, i pescatori le reti al vento, i graticci riparano la scala, il ginestrone chiude il ciglio alle pecore. Il muro accanto alla casa 3 sale oltre la gronda anche nel grigio. I pali stanno nello spessore del parapetto, quindi nessuno ci cammina contro.
- **Rete da pesca:** tenuta su in punti a distanze diverse, ricade a festoni; vicino ai legacci le maglie si stringono e scendono a colonna, in basso si ammucchia sul muro.
- **Vela:** i due lembi fanno le stesse pieghe nello stesso verso, altrimenti si attraversano; toppe e ferzi seguono la stessa superficie.
- **Dove finisce la barriera:** comincia e finisce con il muro o il riparo che si vede. Quella accanto alla scala delle case chiudeva anche il passaggio dal terrazzo alla scala (E-306); ora tutti i percorsi del porto si camminano anche nella scena a zone.
- **Porte, imposte e ginestroni:** dal 1/1/2027 fermano il corpo di Wren, non la telecamera né le mani (strato 3). Le ante le scrive [ante.py](../../tools/blender/narrows_porto/ante.py) dalle misure delle stanze; i ginestroni oltre 0,9 m hanno un cuore solido calcolato all'avvio in `shore_plants.gd`, quindi segue le piante quando si spostano.
- **Graticcio:** verghe che passano davanti e dietro ai paletti, un pannello per gradone.
- **Scale alte:** usano i gradini di `scala_porta.py`, che accetta altre misure cambiandone le variabili (`prepara`).
- **Costo:** protezioni 762 mila triangoli da vicino in 29 pezzi e 92 mila da lontano, 45 MB; scale alte 173 mila e 40 mila, 11 MB. Nessuna texture nuova. Millisecondi e memoria video da misurare sul PC.
- **Fonte:** nostra; tavole 2-5 e 4.
- **Immagine:** [prima e dopo](../../production/qa/evidence/narrows-porto/protezioni-2026-12-29.jpg)
- **Errori da non rifare:** la prima rete, tesa e a maglie uguali, sembrava una recinzione metallica moderna; dopo la riva nuova il gioco non disegnava più i parapetti grigi delle zone, che però fermavano ancora Wren.

### Orti a secco dentro il porto, con terreno e piante propri
- **Che cosa fa:** Muretti a secco, aiuole coltivate, rastrelliere di stoccafisso, vasca con sorgente e canaletta, muro della strada con gli appigli per arrampicarsi.
- **Stato:** nel porto di prova dal 29/12, solo nella scena con le zone nuove (nodi `Orti`, `OrtiTerra`, `Ortaggi`, `OrtiErba`).
- **Dove sta:** [orti](../../tools/blender/narrows_porto/zone/orti.py), [materiali](../../tools/blender/narrows_porto/zone/materiali_orti.py), [foglie](../../tools/blender/narrows_porto_verde/foglie_orto.py) e [ortaggi](../../tools/blender/narrows_porto_verde/ortaggi.py); prove `test_the_gardens_have_the_plateau_to_themselves` e `test_every_rack_is_seen_where_it_stops_her`. Da rilanciare dopo `zone.py`.
- **Come funziona:** `HarbourShore.leaves` toglie il prato dell'altopiano, `ShorePlants.clearings` toglie cespugli e pini dentro uno o più poligoni, `NarrowsZone.finished_walls` tiene solida la parete da scalare senza disegnare il riquadro giallo. Il terreno nuovo è spianato dentro gli orti e si raccorda al vecchio al bordo.
- **Muro della strada:** nasce intero, poi ogni sasso va al suo tratto, così fra un tratto e l'altro non resta una giunta dritta. Pancia, corsi fuori bolla e un rappezzo di scaglie scure dal bordo storto raccontano una frana. Gli appigli sono lastre sporgenti 39 cm, alternate a destra e a sinistra, più chiare del muro attorno.
- **Superfici nuove:** pietra con licheni e terra d'orto da scansioni, quercia argentata dal sole, pelle e carne dello stoccafisso; il pesce si muove al vento (`stoccafisso.gdshader`).
- **Ortaggi:** cavoli, cavolo marino in fiore, porri, cipolle, fave: tre forme e tre livelli ciascuno, un solo foglio di foglie.
- **Costo:** circa 520 mila triangoli da vicino divisi in 24 pezzi, 27 MB di modelli. Texture: circa 159 MB in BC7, calcolati dalle dimensioni. Millisecondi e memoria sul PC non misurati.
- **Fonte:** nostra; tavola 1 (due riquadri in alto) e tavola 2 di orti, corderia e vedetta. Scansioni Poly Haven, CC0.
- **Immagine:** [tavola, prima e dopo](../../production/qa/evidence/narrows-porto/orti-2026-12-29.jpg)
- **Errori da non rifare:** legature di corda modellate a nodo costavano 200 mila triangoli a rastrelliera, ora sono giri di filo leggeri; un muro fatto a tratti separati mostrava una riga verticale a ogni giunta; le sei rastrelliere erano finite su una fila sola (E-280); con la tinta dei vertici vicina a 1 la vasca bagnata sembrava slavata contro il muro: la pietra umida sta sotto 0,45; dove la pancia del muro rientrava, i sassi sparivano dentro il blocco grigio.

### Corderia e vedetta: pietrame tagliato attorno alle aperture, legno di barca, sacchi di tela
- **Che cosa fa:** Lo strumento che torce le funi con lo spiazzo dei sacchi dietro la veleria, e la capanna di guardia sul ciglio con gradini, tetto praticabile, corno d'allarme e sperone di roccia.
- **Stato:** nel porto di prova dal 29/12, solo nella scena con le zone nuove (nodi `Corderia`, `CorderiaTerra`, `CorderiaErba`, `Vedetta`, `VedettaTerra`, `VedettaErba`).
- **Dove sta:** [corderia](../../tools/blender/narrows_porto/zone/corderia.py), [vedetta](../../tools/blender/narrows_porto/zone/vedetta.py), [materiali](../../tools/blender/narrows_porto/zone/materiali_corderia.py); prove `test_ropewalk_and_lookout_are_seen_where_they_stop_her` e `test_the_lookout_stands_on_its_ground`. Da rilanciare dopo `zone.py` o se cambia `riva_porto.glb`.
- **Come funziona:** `muratura()` fa una faccia di pietrame e taglia ogni sasso contro porte, finestre e linea dei gradini, invece di nasconderlo; cantoni, stipiti e davanzali di arenaria coprono il taglio come in un muro vero. `rifai()` rifà un prato della riva: spianato e battuto nella zona, raccordato al vecchio al bordo, con le stesse tinte. Il terreno della vedetta è anche quello su cui si cammina (`grounds`).
- **Corderia:** ruota, cinghia, tre ganci, cono scanalato e slitta stanno sulla stessa linea e nell'ordine in cui lavorano; la slitta ha scavato due solchi, i sacchi una conca. Ogni sacco nasce attorno al punto da cui pende, pronto a dondolare.
- **Sperone:** voxel sulle misure del grigio e `rilievo()` della rupe nello stesso posto del mondo, così gli strati continuano; i ripiani sono rotti e scendono verso il mare.
- **Superfici nuove:** scisto rugginoso, arenaria mangiata dal sale, legno di barca dipinto e scagliato, tela dei sacchi, corno di bue. Riusate: licheni, quercia argentata, calce, legno, lastra.
- **Costo:** corderia 295 mila triangoli da vicino in 11 pezzi, vedetta 394 mila in 11 pezzi, più le versioni lontane; 33 MB di modelli. Texture: circa 132 MB in BC7, calcolati dalle dimensioni. Millisecondi e memoria sul PC non misurati.
- **Fonte:** nostra; grigio approvato il 29/12 e tavola 2 di orti, corderia e vedetta. Scansioni Poly Haven, CC0.
- **Immagine:** [tavola, grigio e modelli finiti](../../production/qa/evidence/narrows-porto/corderia-vedetta-2026-12-29.jpg)
- **Errori da non rifare:** la canapa con la trama della corda sembrava una bambola di paglia: le fibre sciolte usano la vena del legno; la legatura di una matassa va attorno ai suoi fianchi, non nel vuoto in mezzo; un ripiano di roccia lasciato piano dal voxel sembra una mensola: va mosso anche in altezza.

### Casotto del montacarichi, cava e anelli d'ormeggio: macchina che si muove, fronte tagliato a lastroni
- **Che cosa fa:** Il casotto in cima al pozzo con la pedana che sale davvero alle sue funi, la cava di ardesia con la pineta dietro, e gli anelli per salire dalla spiaggia alla banchina.
- **Stato:** nel porto di prova dal 30/12, solo nella scena con le zone nuove (nodi `Casotto`, `Cava`, `CavaTerra`, `CavaPiante`, `PinetaAlberi`, `Anelli`).
- **Dove sta:** [casotto](../../tools/blender/narrows_porto/zone/casotto.py), [cava](../../tools/blender/narrows_porto/zone/cava.py), [fronte e suolo](../../tools/blender/narrows_porto/zone/cava_rupe.py), [anelli](../../tools/blender/narrows_porto/zone/anelli.py), [hoist_works.gd](../../src/levels/narrows_porto/zone/hoist_works.gd); prove `test_platforms_carry_her_there_and_back` e `test_the_gardens_have_the_plateau_to_themselves`.
- **Anelli (1/1/2027):** la piastra entra circa 5 cm nella pietra, con quattro borchie grosse; l'occhiello esce dalla piastra, l'anello pesa su di lui e tocca il muro. Prima la piastra sfiorava la pietra e l'anello sembrava sospeso (E-300). [Prima e dopo](../../production/qa/evidence/narrows-porto/culla-fumo-lanterne-anelli-2027-01-01.jpg).
- **Montacarichi:** la fune ha lunghezza costante, quindi il contrappeso scende quanto sale la pedana e le due ruote girano di conseguenza; il telaio della pedana alza le due metà della sbarra quando arriva. Le funi le disegna il gioco, perché crescono e calano. Dal 1/1/2027 la pedana pende da quattro funi dritte agli angoli, legate a un bilanciere di quercia sopra la testa di Wren: prima si univano al centro e le passavano attraverso. Angoli e tacca del contrappeso hanno un ingombro che viaggia con la pedana (`ZoneCarrier.fence`), e la pedana non parte finché lei è sotto la sbarra ([prima e dopo](../../production/qa/evidence/narrows-porto/ingombri-2027-01-01.jpg)).
- **Chi la tira (1/1/2027, schema scelto da Valerio):** l'asse sta 3,9 m sopra il cortile, così fra il nodo e la ruota restano 1,6 m di fune a vista anche con la pedana in cima; muri e tetto sono saliti di 1,4 m. Sullo stesso asse, contro il muro di ponente, gira la ruota del tiro, larga quasi due metri (raggio 0,95 contro 0,42: si fatica meno della metà). Dietro la ruota il timpano ha un'apertura col telaio di quercia: contro la pietra in ombra le razze non si leggevano, contro il cielo sì. La sua fune ad anello corre nei 10 cm fra pedana e muro, quindi non tocca nessun passaggio. Riferimenti: argano di Salisbury (XIV secolo) e ruote da cava sopra il pozzo; l'unione con contrappeso e fune tirata da bordo è nostra, documentata solo più tardi. Wren non tira ancora la fune: è un'animazione da concordare. A 2 m/s la fune del tiro correrebbe a 4,5 m/s: quando la tirerà, la corsa va rallentata ([prima e dopo](../../production/qa/evidence/narrows-porto/montacarichi-2027-01-01.jpg)).
- **Rinforzo in ferro e catene (1/1/2027, chiesto da Valerio; «molto meglio», D-116):** travi, guide e tavole più grosse (longheroni 20 × 24 cm, tavole 7,5 cm), catena di tondo da 28 mm fra pedana, ruota e contrappeso, quattro catene da 20 mm con gancio e occhio agli angoli, fasce, perni e staffe di ferro, contrappeso di tre pietre in una gabbia di ferro. Resta di canapa solo la fune ad anello che si tira a mano. Le maglie le posa il gioco (`HoistWorks`, tre `MultiMesh`): a pedana ferma niente si ricalcola, in moto si riposano solo quelle sulla ruota; le altre scorrono intere. Una maglia ogni 9,5 cm, così si appoggia alla gola della ruota. Ingombri e passaggi non cambiano.
- **Controllo funzionale (1/1/2027, chiesto da Valerio):** forza seguita dalla pedana al muro e incastri misurati sui triangoli lungo tutta la corsa. Corretti: l'asse del rinvio attraversava le razze della ruota del tiro (ora si ferma prima e pende da una trave posata sugli architravi); i montanti della sbarra stavano sulla corsa della pedana (ora sono in piedi sulla soglia, e la sbarra la alza un dito di ferro del bilanciere, con l'angolo calcolato dal contatto in `HoistWorks.bar_lift`); in cantina le zeppe della guida di levante finivano nel vuoto (ora montante doppio e tre traverse fino alla roccia); il contrappeso scendeva senza guide (ora due regoli con ganasce); due catene d'angolo non si agganciavano agli occhi; la traversa del bilanciere non aveva la piastra sotto; la fune a mano attraversava una guida in basso (ora gira in una tacca verso la roccia). Restano a contatto solo i pezzi che devono toccarsi.
- **Conto del carico:** pedana, bilanciere e catene circa 1,6 t più 1 t di merce fanno circa 2,6 t; una catena a maglia corta da 28 mm porta in sicurezza circa 6,2 t (tabella del 1926), cioè margine 2,4. Con le travi di prima la traversa avrebbe lavorato a circa 66 MPa contro i 10-12 che una quercia regge: era davvero troppo sottile. Pesi e limite della quercia sono stime nostre. Una persona sola alla ruota non solleva una tonnellata: servirebbero più braccia o un argano.
- **Catene nel Medioevo:** attestate su gru portuali ad Amburgo (1497), Wesel (1523) e Neuss (1559), ma la fune era più comune; ferri sul legno a Treviri nel 1406/07; carichi di circa 2 t ([Matheus, Hafenkrane](https://www.regionalgeschichte.net/fileadmin/Superportal/Bibliothek/Autoren/Matheus/matheus-hafenkrane.pdf), pp. 29 e 36). Portate: [New Zealand Gazette 1926](https://gazette.howison.co.nz/nzg/1926/issue/61/page/2688).
- **Cava:** `taglio()` divide il fronte in lastroni fra banchi e tagli ritti e li fa solo rientrare, mai sporgere: Wren tocca ancora il grigio e passaggi e appigli restano quelli. La parte lavorata sfuma nella rupe naturale. Blocchi con i segni dei cunei, uno a metà dello spacco.
- **Spiaggia:** gli anelli e le pietre passanti stanno davanti alla parete invisibile da scalare (`finished_walls`). Il banco di roccia dell'angolo di marea si insabbia a lingue prima di arrivare al bordo della sua maglia ([banco_sfumato.py](../../tools/blender/narrows_porto_verde/banco_sfumato.py)): cambia solo il colore, non le quote.
- **Costo:** triangoli da vicino: casotto 376 mila più circa 31 mila di catena posata dal gioco (dal rinforzo dell'1/1; prima 355 mila), cava 578 mila in pezzi separati, fronte e rupe 381 mila alleggeriti dal motore, anelli 13 mila. 59 MB di modelli, nessuna texture nuova. Millisecondi e memoria sul PC non misurati.
- **Fonte:** nostra; tavole della cantina sul mare e della cava approvate il 28/12, forma del grigio invariata.
- **Immagine:** [resa in Godot](../../production/qa/evidence/narrows-porto/casotto-cava-spiaggia-2026-12-30.jpg)
- **Errori da non rifare:** E-291, E-307. I blocchi con la texture dello scisto sembravano granito arrugginito: ora sono la pietra grigia del porto virata al blu.

### Relitto della secca: nave spezzata con ordinate vere e pittura che si scrosta
- **Che cosa fa:** La nave spezzata della secca: fasciame a corsi sovrapposti, ordinate, bagli, ponte, stiva, cabina, rampa e puntelli, costruiti asse per asse sulle misure del grigio.
- **Stato:** in prova dal 1/1/2027 (nodo `Relitto` nella scena con le zone nuove). Nave nera (D-118): poppa, prua, ponte, argano e albero fatti; restano grigi carico, arredi e tutta la roccia della secca.
- **Dove sta:** [relitto_nave.py](../../tools/blender/narrows_porto/zone/relitto_nave.py), misure in [relitto.py](../../tools/blender/narrows_porto/zone/relitto.py), materiali in [materiali.py](../../tools/blender/narrows_porto/superfici/materiali.py).
- **Scafo:** il fasciame sta nei 7 cm esterni del muro grigio, le ordinate occupano il resto dello spessore: Wren tocca ancora il grigio. Le ordinate forti stanno dove il grigio aveva le sue, le altre non sporgono più di 4 cm dal muro grigio. `striscia()` piega un'asse su una superficie qualunque, `schegge()` ne consuma la punta.
- **Pittura:** ogni asse porta un materiale solo (rosso, ocra, pece, nudo), scelto dal suo corso in `mano_poppa()` e in `specchio()`; una su otto è stata cambiata e resta nuda. La vernice si scrosta nello shader comune `superficie_porto`. La prima versione la scriveva nel colore dei vertici: sembrava una macchia piatta.
- **Assi che si leggono:** contano lo smusso scuro sui bordi, il tono diverso per asse (da 0,70 a 1,06) e il corso da 31 cm invece di 42; la grana fitta da sola faceva rumore.
- **Cabina:** `fodera()` chiude con assi ritte lo spazio fra una costa e l'altra, così le coste escono dalla parete per metà.
- **Materiali:** nomi in `MATERIE`, UV in metri veri; nove varianti nuove senza immagini proprie. `legno_marcio` è troppo scuro per la stiva: la sua sostituta è `stiva_legno`. `relitto_nave.py` decide da sé da che parte guarda ogni faccia: ricalcolare le normali in Blender le rovesciava sulle assi con due materiali.
- **Nave nera, prua e alberatura:** [relitto_prua.py](../../tools/blender/narrows_porto/zone/relitto_prua.py) e [relitto_alberatura.py](../../tools/blender/narrows_porto/zone/relitto_alberatura.py). La polena nasce da solidi fusi con `REMESH`, poi ridotti e incisi; le vele cadono davvero (`cade`), da lontano con una maglia su quattro; `CimaCaduta` e `CimaAlzata` si scambiano con il cancello. Il nero vero (albedo 0,011) in ombra era un buco: a 0,03 e neutro si leggono le tavole e al sole resta nero; una vernice calda con molto rovere scoperto faceva la prua marrone.
- **Costo:** nave nera, 320 mila triangoli visibili da vicino (327 mila nel file), 59 mila da lontano, 22 MB.
- **Costo, passo 1:** 154 mila triangoli da vicino in 16 pezzi, circa 33 mila da lontano (prima 716 mila), modello di 13 MB, nessuna texture nuova. Il risparmio viene dai punti messi solo dove la forma cambia, dai chiodi a cinque facce e dalle travi a otto lati; i pochi legni grossi restano quelli ad ascia (`fine=True`). Memoria video e fps sul PC non misurati.
- **Fonte:** nostra; tavole approvate il 28/12/2026 e fonti in [relitti e cocche](../ricerche/relitti-e-cocche/README.md).
- **Immagine:** [tavola, prima e dopo](../../production/qa/evidence/narrows-porto/relitto-passo1-2027-01-01.jpg)
### Secca del relitto: banco di roccia a strati su cui si cammina davvero, e pontiletto su pali
- **Che cosa fa:** La secca dove è arenata la nave: banco, dieci scogli, quattro scogli da salire, sei pozze, ciottoli, alghe, pontiletto e pali della fune.
- **Stato:** nel porto di prova dal 1/1/2027, nodi `SeccaTerra` e `Secca`; approvata da Valerio l'1/1/2027; sabbia nella quantità chiesta da lui alle 20:27 UTC.
- **Dove sta:** [secca_rupe.py](../../tools/blender/narrows_porto/zone/secca_rupe.py), [secca_pontiletto.py](../../tools/blender/narrows_porto/zone/secca_pontiletto.py), materiali `roccia_secca` e `roccia_lame`; prova `test_the_reef_is_walked_on_the_rock_one_sees`.
- **Come funziona:** il banco è una quota calcolata punto per punto (`suolo()`): strati inclinati verso il mare, fratture che li sfalsano, bordo a cenge. Il rilievo si calma vicino a nave, percorsi e punti in cui Wren compare. Il banco disegnato è anche il terreno solido (`gives_ground_to` toglie il grigio); scogli e pontiletto restano solidi sulla scatola grigia. Gli scogli sono pacchi di lastre fusi, con un nocciolo pieno, dentro l'ingombro del grigio.
- **Sabbia:** `sabbia()` stende un velo liscio, largo 21 cm per maglia, alla quota media della roccia attorno: riempie i bassi e la roccia ne esce da sola, così il bordo è netto senza altre texture. Porta il materiale `spiaggia` della riva (umido e ghiaia nei vertici) ed è terreno solido: i passi suonano di sabbia. 19 mila triangoli per circa 230 m²; dopo la prima prova (180 m²) Valerio ne ha chiesta un po' di più. Le orme sono quelle della spiaggia ([foto](../../production/qa/evidence/narrows-porto/secca-orme-2027-01-01.jpg)): sopra 0,35 m `harbour_sand.gd` chiede al terreno se è sabbia, perché lì può essere anche roccia o legno (prova `test_narrows_reef_prints.gd`).
- **Materiali:** lo shader dei massi della riva con la linea di marea abbassata a -0,05: a 0,52 tutta la secca sembrava metallo bagnato. Le alghe usano il foglio della riva, in tre livelli di dettaglio.
- **Costo:** banco 132 mila triangoli in 20 pezzi, scogli 129 mila, ciottoli 34 mila, pontiletto e pali 44 mila (1.300 da lontano); alghe 310 mila in tutto da vicino, ma disegnate solo nelle celle accanto. 43 MB, nessuna texture nuova. Fps e memoria sul PC non misurati; il primo posto da cui togliere, se serve, sono scogli e ciottoli, che non hanno una versione lontana.
- **Fonte:** nostra; tavole approvate il 28/12/2026.
- **Immagine:** [tavola, prima e dopo](../../production/qa/evidence/narrows-porto/secca-relitto-2027-01-01.jpg)
- **Errori da non rifare:** E-362. Una condizione scritta per un pezzo (il tavolato) che vale per tutta la quota lascia un gradino dritto lungo metri: gli scavi si pesano con la distanza, non con un taglio. Strati troppo regolari sembrano denti di sega.

### Pontile, cancello dello scivolo e panca: incastri veri e due ante disuguali
- **Che cosa fa:** sostituisce tre pezzi grigi con costruzioni in cui si vede che cosa regge che cosa, e fa aprire davvero il cancello.
- **Stato:** nel porto di prova dal 1/1/2027, nodi `Pontile`, `Cancello` e `Panca`; approvati da Valerio l'1/1/2027.
- **Dove sta:** [pontile_cancello_panca.py](../../tools/blender/narrows_porto/zone/pontile_cancello_panca.py), [zone_gate.gd](../../src/levels/narrows_porto/zone/zone_gate.gd), voce `ante_aperte` in [zone.py](../../tools/blender/narrows_porto/zone/zone.py); prova `test_gate_of_the_slide_opens_its_two_leaves_out_of_the_way`.
- **Come funziona:** traverse incassate nei pali e chiuse da un perno, travi lunghe sopra, assi che finiscono sul filo dei pali. Il cancello ha un'anta da 1,6 m che gira verso il piazzale e una da 3,4 m che gira verso la cava, perché due ante uguali urterebbero lo scivolo. I gangheri stanno nella fessura fra montante e anta, così l'anta ruota senza entrare nel legno. Chiuso e aperto sono la stessa costruzione, girata attorno al perno; aperto, la sbarra torna nei due ganci dell'anta larga. Le ante aperte fermano Wren con due scatole scritte nella pianta.
- **Costo:** da vicino pontile 70 mila triangoli in 3 pezzi, cancello 41 mila in 2, panca 5 mila; da lontano 2.700 in tutto. Nessuna texture nuova: usa quelle delle superfici del porto. Millisecondi e memoria sul PC non misurati.
- **Fonte:** nostra, sulle tavole approvate da Valerio l'1/1/2027; perni, colate di ruggine e piede scuro dei pali confrontati con foto vere di pontili.
- **Immagine:** [tavola, grigio e modello](../../production/qa/evidence/narrows-porto/pontile-cancello-panca-2027-01-01.jpg)
- **Errori da non rifare:** nell'anteprima di Blender nascondere i pezzi `Lontano_*`, altrimenti si sovrappongono e sembrano macchie sul legno. Il verso di un'anta aperta si controlla sul pezzo disegnato, non solo sulla scatola che ferma Wren: la stretta era disegnata dalla parte opposta e la prova passava lo stesso; ora la prova legge anche il disegno. Su un cancello grande `trave_vecchia` (tagliata d'ascia) sembra pietra ondulata: per le assi serve il legno segato di `assi_calpestate`. Il ferro nuovo su legno scuro sparisce: `ferro_cancello` è più chiaro e meno metallico. Il colore dei vertici moltiplica: per sbiancare un legno caldo serve un tono freddo, e una tinta del materiale più alta. Ogni lato si guarda anche al sole: dalla cava il cancello lo prende alle 11, a mezzogiorno è in ombra.

### Zattera a fune e pareti della banchina: che galleggia e che chiude
- **Che cosa fa:** sostituisce la zattera grigia con una di sei botti che viaggia lungo una fune tesa, e chiude con pietra vera i punti in cui si vedeva il blocco grigio della banchina.
- **Stato:** nel porto di prova dal 1/1/2027, nodi `Banchina` e `ZatteraBotti`; tavola della zattera e modello approvati da Valerio l'1/1/2027.
- **Dove sta:** [zattera.py](../../tools/blender/narrows_porto/zone/zattera.py), [banchina.py](../../tools/blender/narrows_porto/zone/banchina.py), [raft_works.gd](../../src/levels/narrows_porto/zone/raft_works.gd), fossa dell'approdo in `scava_l_approdo` di [zone.py](../../tools/blender/narrows_porto/zone/zone.py); prove `test_the_quay_shows_no_grey` e `test_the_raft_floats_and_runs_on_its_rope`.
- **Come sta su la zattera:** assi su sei correnti, correnti imbullonati a quattro traverse, traverse posate dove una botte finisce e l'altra comincia, cunei ai lati, due legature doppie per botte. Sei botti chiuse spostano circa 1,7 t (conto sulle misure, non una prova), la zattera con Wren ne pesa circa 0,85.
- **Fune:** la disegna il gioco, perché gli anelli la sollevano dove passa la zattera e fra un punto e l'altro pende un poco. Si ricalcola solo mentre la zattera si muove. Ferma Wren all'altezza della vita, non la telecamera.
- **Fondale:** alla spiaggia c'erano 5-30 cm d'acqua e le botti pescano 38 cm: la zattera sarebbe stata in secca. Davanti al pontile la sabbia è scavata a -0,85; cambia solo la quota, non le onde.
- **Materiali che viaggiano:** macchie, alghe e balani di `superficie_porto.gdshader` stanno fermi nel mondo; su un pezzo che si muove gli scorrerebbero addosso. L'interruttore `viaggia` li attacca al pezzo e lascia la marea all'altezza del mare (`zattera_*.tres`, nessuna immagine nuova).
- **Banchina:** il blocco grigio non si disegna più. Dentro restano anime piatte color malta, che si vedono solo in fondo alle fessure; a levante c'è il muro che mancava, con i cantonali, e sotto le lastre attorno alla scala un corso di pietre.
- **Costo:** zattera 103 mila triangoli da vicino e 10 mila da 16 m in poi, un pezzo; banchina 547 KB. Millisecondi e memoria sul PC non misurati.
- **Fonte:** nostra, sulla tavola approvata; traghetti a fune (Wikipedia, «Cable ferry») e ponte di botti in Erodiano 8.4. Nessuna foto vera di zattere di botti guardata: Wikimedia rifiutava i download.
- **Immagine:** [tavola, prima e dopo](../../production/qa/evidence/narrows-porto/zattera-banchina-2027-01-01.jpg)
- **Diverso dalla tavola:** le tre correzioni di D-125, quattro traverse invece di tre perché così poggiano sulle botti, il puntone va in diagonale verso la fila di botti.
- **Errori da non rifare:** E-353. Una botte di sole doghe lascia vedere la schiuma nelle fessure, come puntini bianchi: dentro serve un corpo scuro. In Blender le tavole incatramate sembravano giuste, nel gioco erano arancioni: la tinta si giudica in Godot.

### Discesa agli scogli e scaletta del montacarichi: gradini di tre pietre, rupe a terrazze, botola che si apre da sotto
- **Che cosa fa:** Le tre rampe che dal ciglio della vedetta scendono alla secca, e le tre scale a pioli dietro il montacarichi, dalla cantina al cortile della locanda.
- **Stato:** nel porto di prova dal 29/12, solo nella scena con le zone nuove (nodi `Discesa`, `DiscesaTerra`, `DiscesaPiante`, `Scaletta`, `ScalettaTerra`).
- **Dove sta:** [discesa](../../tools/blender/narrows_porto/zone/discesa.py), [scaletta](../../tools/blender/narrows_porto/zone/scaletta.py), botola in `botole` di [revisione](../../tools/blender/narrows_porto/zone/revisione.py) e [zone_gate.gd](../../src/levels/narrows_porto/zone/zone_gate.gd); prove `test_every_new_route_there`, `test_every_new_route_back`, `test_the_ladders_beside_the_hoist_take_her_down_once_the_hatch_is_open`.
- **Come funziona:** la rupe è un pezzo solo a terrazze, rimagliato e mosso col `rilievo()` della riva; quanto può uscire o rientrare dipende dal posto: al filo dove si cammina, rotta verso il mare, ferma sotto il parapetto che ci poggia. Lo spostamento passa per una tangente iperbolica: tagliato di netto lasciava pareti lisce.
- **Materiali con un motivo:** rampa alta in lastre di scisto, quella di mezzo scavata nella roccia e consumata al centro, quella bassa in arenaria mangiata dal sale con le alghe in fondo; fune negli anelli dalla parte della rupe, in basso il ferro è marcito e la fune non c'è più; beccucci per l'acqua dei ripiani; copertine cadute e rifatte.
- **Scaletta:** pioli lisci dove si mettono i piedi, tre cambiati, lanterne accese ai ripiani su bracci murati nella roccia (`al_muro_accesa` in `lanterne.py`), nicchia a colpi di piccone. La botola si apre solo da sotto: la scorciatoia si guadagna.
- **Cantina e pozzo:** `grotta()` scolpisce l'aria (unione di volumi, poi `rilievo()` verso fuori, normali girate) e fa pareti, volta e pavimento in un pezzo solo; la roccia si ritira e non sporge mai, così Wren tocca ancora il grigio. Arredi nella scheda della cantina, qui sotto.
- **Costo:** discesa 422 mila triangoli da vicino in 11 pezzi più 70 mila di rupe; scaletta 188 mila in 9 pezzi più 47 mila di nicchia, grotta e pilastri; versioni lontane a parte. Nessuna texture nuova. Millisecondi e memoria sul PC non misurati.
- **Fonte:** nostra; forma del grigio invariata, materiali dalle tavole della secca e della corderia.
- **Immagine:** [prima e dopo](../../production/qa/evidence/narrows-porto/discesa-scaletta-2026-12-29.jpg)
- **Errori da non rifare:** E-286 e E-287.

### Cantina sul mare: arredi da approdo e rupe tagliata attorno ai vuoti
- **Che cosa fa:** La cantina sotto la locanda è il posto dove la merce arriva dal mare e sale col montacarichi: barca all'ormeggio, bitte e cime, botti su travi, sale e casse sollevati dall'umido, banco per pulire il pesce, scaffale, remi a parete, lanterne murate nella roccia.
- **Stato:** nel porto di prova dal 30/12, solo nella scena con le zone nuove (nodi `Cantina`, `CantinaRupe`), da far vedere a Valerio.
- **Dove sta:** [cantina.py](../../tools/blender/narrows_porto/zone/cantina.py), [cantina_rupe.py](../../tools/blender/narrows_porto/zone/cantina_rupe.py), ingombri in `zone.py`; prova `test_ropewalk_lookout_and_cellar_are_seen_where_they_stop_her`.
- **Lanterne (1/1/2027):** quattro, su un braccio di ferro con una zocca di quercia murata, perché la roccia non è piana e la sola piastra resterebbe staccata. Posizioni in `LUMI`, le luci in `lumi` di `zone.py`, 39 cm più in fuori. Prima pendevano da funi di metri dalla volta (E-300). La prova è `test_narrows_zone_finished.gd`. [Prima e dopo](../../production/qa/evidence/narrows-porto/culla-fumo-lanterne-anelli-2027-01-01.jpg).
- **Come funziona:** ogni arredo ha sotto il suo grigio, che resta come collisione. La rupe disegnata per il porto passava dentro la sala e ne chiudeva a vista bocca e porta sul mare: nella scena a zone tre suoi pezzi sono sostituiti da copie senza i triangoli dentro i vuoti; `riva_porto.glb` non cambia. Una roccia in piedi (`STIPITE` in `massi_spiaggia.py`) chiude lo stipite di levante della bocca.
- **Costo:** 353 mila triangoli da vicino, versioni lontane a parte; 19 MB di modelli, nessuna texture nuova. Memoria video stimata circa 20-25 MB. Millisecondi e memoria sul PC non misurati.
- **Fonte:** nostra; materiali già nel porto, nessun credito.
- **Immagine:** [spiaggia, bocca e cantina](../../production/qa/evidence/narrows-porto/massi-cantina-2026-12-30.jpg)
- **Errori da non rifare:** E-290.

### Ponte di corda e veleria: ciò che si vede porta davvero il peso
- **Che cosa fa:** Il ponte fra la locanda e il promontorio, con piloni e ancoraggi, e la veleria vista da fuori, con sportelli alzati, pennone e vela stesa.
- **Stato:** nel porto di prova dal 1/1/2027, solo nella scena con le zone nuove (nodi `Ponte`, `Veleria`), in attesa del parere di Valerio. Materiali nuovi della PR 1017, più due varianti senza immagini nuove: `blocchi_al_sole` (piloni chiari e asciutti) e `tela_ocra` (vela tinta di fresco).
- **Dove sta:** [ponte.py](../../tools/blender/narrows_porto/zone/ponte.py), [veleria.py](../../tools/blender/narrows_porto/zone/veleria.py); prova [test_bridge_and_sail_loft.gd](../../tests/integration/levels/test_bridge_and_sail_loft.gd).
- **Cambiare materiale:** i nomi stanno in cima a ogni script e `TINTE` dice quanto la tinta dei pezzi pesa su ciascuno. `vesti` (in `ponte.py`) cambia materiale anche alle parti fatte dagli attrezzi comuni; le funi grosse girano le UV, perché la gomena corre lungo U.
- **Ponte, come regge:** quattro funi passano sotto le assi e si avvolgono su una soglia di quercia per parte; i corrimano attraversano i piloni in un occhio di ferro e finiscono su una bitta piantata nella terra. Le assi sono cucite alle funi con una cima sola, le pendine legano corrimano e tavolato. Sotto i piloni di levante la rupe rientra fino a 60 cm: un muro di sostegno entra nella roccia e li porta.
- **Ponte, misure:** il grigio scende a gradini di mezzo metro, le assi seguono la curva che passa per il mezzo di ogni gradino (scarto massimo circa 4 cm). A ponente le assi cominciano dove finisce il prato (x = -11,94): prima sarebbero sotto terra. I piloni si allargano in basso solo verso fuori: il passaggio resta di 1,80 m.
- **Veleria:** il grigio è pieno, quindi gli sportelli alzati darebbero su un muro invisibile: stecche di quercia fitte, come nelle finestre senza vetro, dicono che da lì non si entra, e dietro si vedono banco, rotoli di tela e cime. Gli sportelli si alzano oltre l'orizzonte, sopra la testa di Wren.
- **Vela:** il pennone del grigio passa sopra il parapetto di ponente. L'orlo sfiora terra e, prima del parapetto, sale e lo scavalca; una cima adugliata occupa l'angolo dove la collisione della vela arriva ancora a terra. La tela è appesa a sei occhi; le pieghe partono dagli occhi e dai quattro angoli e restano entro 14 cm, più 16 di vento, per non allontanarsi dalla collisione. Gli spigoli vivi sono tolti dalla stoffa: con la smussatura a 38° le pieghe ripide venivano a denti. Il colore uniforme viene dallo strato `vernice` del materiale, come una cera.
- **Differenze dalla tavola:** niente scala di pietra a levante (lì c'è la scala alta), zoccolo di 62 cm invece di oltre un metro, piloni larghi 1 m alla base invece di circa 1,5. Vale il percorso giocabile.
- **Costo:** ponte 315.000 triangoli da vicino e 10.400 da lontano, veleria 440.000 e 17.900; 37,1 MB di modelli. Immagini usate: circa 91 MB calcolati (BC7), in comune con locanda e relitto quando le useranno. Memoria e ms sul PC non misurati.
- **Fonte:** nostra; tavole 4 e 2-3 del porto. Nessun credito. Foto vere (D-106) non ancora raccolte: Wikimedia Commons ha rifiutato tutte le richieste del 1/1/2027 (errore 429).
- **Immagine:** [tavola, grigio e modello](../../production/qa/evidence/narrows-porto/ponte-veleria-2027-01-01.jpg)
- **Errori da non rifare:** con `falda_leggera` le ardesie a volte finivano a filo di quelle sotto e potevano sfarfallare (circa 0,1 m²): `alza=0.048` le stacca. Le tinte scelte per i vecchi materiali scuriscono troppo i nuovi, che hanno già il loro colore.

### Massi in fondo alla spiaggia: rocce della riva adattate all'impronta del grigio
- **Che cosa fa:** i 16 massi grigi che chiudono la spiaggia sono 57 rocce finite di sei forme, con 80 sassi caduti ai piedi; due grandi uguali non stanno mai vicine con la stessa faccia in su.
- **Stato:** nel porto di prova dal 30/12; rifatti il 1/1/2027 dopo gli screen di Valerio (fila di massi uguali, massi cavi); approvati da Valerio lo stesso giorno.
- **Dove sta:** [massi_spiaggia.py](../../tools/blender/narrows_porto/zone/massi_spiaggia.py) scrive `massi_spiaggia.tres` e `schegge_spiaggia.tres` in `src/levels/narrows_porto/zone/` (nodi `HarbourShore/BeachEnd` e `BeachChips`); [massi_interi.py](../../tools/blender/narrows_porto_verde/massi_interi.py) costruisce le rocce; prova `test_beach_boulders.gd`.
- **Come funziona:** ogni gruppo ha una roccia grande scelta a mano (forma e faccia in su), poi rocce di forma diversa che riempiono il volume grigio sporgendo il meno possibile (sporgenze 0-8%, vuoti 9-30%: la fila ora non è più pari). Si usano solo le facce con il piede largo. La collisione è quella delle rocce finite.
- **Costo:** tre forme nuove da scansioni CC0, livelli da 9000, 2600 e 700 triangoli; fogli da 2K, circa 32 MB stimati in BC7. Nelle viste della spiaggia da 50 a 160 mila triangoli in più. Millisecondi sul PC non misurati.
- **Fonte:** nostra, su scansioni di Poly Haven.
- **Immagine:** [prima e dopo](../../production/qa/evidence/narrows-porto/massi-stoviglie-cirri-2027-01-01.jpg)
- **Errori da non rifare:** E-321, E-322.

### Stoviglie diverse sulle mensole
- **Che cosa fa:** sulle mensole della casa dei pescatori e della locanda ci sono scodelle impilate, piatti ritti, boccali, caraffe, fiaschi e vasi chiusi, al posto di 38 brocche quasi uguali.
- **Stato:** nel porto di prova dal 1/1/2027, approvate da Valerio.
- **Dove sta:** [stoviglie.py](../../tools/blender/narrows_porto/stoviglie.py), da lanciare sui modelli che hanno ancora le brocche vecchie. Per la locanda le mette anche `locanda_interno.py` quando la stanza si ricostruisce da capo; la casa dei pescatori ricostruita da capo ha ancora le brocche vecchie e va ripassata.
- **Come funziona:** toglie le brocche dal modello finito e dalla sagoma delle ombre e mette i pezzi nuovi. La luce della stanza è già cotta: per ogni punto si fa la media di quella intorno che guarda dalla stessa parte e si usa il texel che le somiglia di più.
- **Costo:** casa da 213 a 224 mila triangoli, locanda da 108 a 153 mila; nessuna texture nuova. Millisecondi sul PC non misurati.
- **Fonte:** nostra, nessun credito.
- **Immagine:** [prima e dopo](../../production/qa/evidence/narrows-porto/massi-stoviglie-cirri-2027-01-01.jpg)
- **Limiti:** sul muro restano le ombre morbide delle brocche vecchie, finché la luce della stanza non si ricuoce.
- **Errori da non rifare:** E-323.

### Corno d'allarme: uno squillo di sintesi con la risposta delle scogliere
- **Che cosa fa:** Dal tetto della vedetta Wren suona il corno: uno squillo di tre secondi e quattro echi sempre più sordi.
- **Stato:** nel porto di prova dal 29/12, nodo `Corno`; suono provvisorio, da rivedere nello studio audio.
- **Dove sta:** [alarm_horn.gd](../../src/levels/narrows_porto/zone/alarm_horn.gd), [sintesi](../../tools/audio/alarm_horn.py); prova `test_the_horn_is_blown_from_the_roof`.
- **Come funziona:** parziali che si aprono con la forza del fiato, attacco che sale alla nota, aria al bocchino, risonanze sotto i 1500 Hz. Non si risuona finché gli echi non sono finiti.
- **Costo:** un file mono da 6 secondi, nessun credito.
- **Fonte:** nostra.
- **Errori da non rifare:** nessuno finora. Controllato con le misure del segnale, non ancora ascoltato in gioco.

### Sacco che dondola: doppio pendolo smorzato, senza corpo solido
- **Che cosa fa:** I due sacchi della corderia si piegano al collo e oscillano quando Wren li colpisce o ci passa contro.
- **Stato:** nel porto di prova dal 29/12, nodi `Sacco0` e `Sacco1`.
- **Dove sta:** [hanging_sack.gd](../../src/levels/narrows_porto/zone/hanging_sack.gd); prove `test_hanging_sack.gd` e `test_her_sword_swings_the_sack_and_her_shoulder_moves_it`.
- **Come funziona:** due tratti, corda e sacco, integrati nel passo fisso. Il colpo arriva dal hurtbox come a un nemico: circa 8° un fendente leggero, 23° uno pesante. Chi ci cammina contro lo spinge piano.
- **Costo:** due pendoli, fermi quando non oscillano; nessuna texture. Millisecondi non misurati.
- **Fonte:** nostra.
- **Errori da non rifare:** un corpo solido qui diventa una sporgenza e Wren ci si arrampica sopra.

### Ritoccare un oggetto in un modello finito, e finestre con una stanza finta
- **Che cosa fa:** cambia un solo oggetto di un modello del porto senza muovere gli altri, anche dentro le stanze con la luce già calcolata; dà profondità alle finestre dei muri pieni.
- **Stato:** nel porto di prova dal 1/1/2027, da far vedere a Valerio.
- **Dove sta:** [innesta.py](../../tools/blender/narrows_porto/innesta.py), [rifai_pezzi.py](../../tools/blender/narrows_porto/zone/rifai_pezzi.py), [aggiungi_alla_stanza.py](../../tools/blender/narrows_porto/aggiungi_alla_stanza.py), [sale_grosso.py](../../tools/blender/narrows_porto/sale_grosso.py), [stanza_finta.gdshader](../../assets/art/environments/narrows_porto/stanza_finta.gdshader).
- **Come funziona:** il pezzo nuovo si esporta da solo e prende il posto della maglia con lo stesso nome. In una stanza ogni punto nuovo usa la luce del punto più vicino che guarda dalla stessa parte, preso ad almeno 16 cm: accanto ci sono facce nascoste, nere. La finestra calcola nello shader una stanza di 3,4 x 2,5 x 3 m con travi e tenda; il sole non la illumina, perché l'ombra della gronda sul vetro la farebbe sembrare un telo. Le legature seguono il giro più corto attorno ai legni (inviluppo convesso delle sezioni).
- **Costo:** circa 27 mila triangoli in più fra i sei stenditoi, 2 MB di modelli; una texture di sale da 512 px in tre mappe (circa 1 MB di memoria video). Ms sul PC non misurati.
- **Fonte:** nostra, nessun credito.
- **Immagine:** [prima e dopo](../../production/qa/evidence/narrows-porto/oggetti-agganciati-2027-01-01.jpg)
- **Errori da non rifare:** E-311, E-312.

### Vuoti nei muri finiti: un modello solo di riempimenti, trovati con i raggi
- **Che cosa fa:** chiude i punti dei muri, delle scale e degli archi del porto da cui si vedeva il cielo o il buio, senza rifare i modelli già approvati.
- **Stato:** nel porto di prova dal 1/1/2027, nodo `Riempimenti` della scena a zone; da far vedere a Valerio.
- **Dove sta:** [riempimenti.py](../../tools/blender/narrows_porto/zone/riempimenti.py) scrive `riempimenti.glb`; prova `test_the_walls_have_no_holes_to_look_through`.
- **Come funziona:** dalle viste degli screen si lanciano raggi contro tutti i modelli del porto: dove passano c'è il vuoto. Ogni vuoto prende quello che avrebbe un muro vero, con gli stessi aiutanti degli edifici (stessa pietra, stessi giunti): letto di malta sotto i gradini, cuore dietro lo spigolo e sopra l'arco, corsi interi sotto un parapetto. Nei muretti a secco un raggio ogni centimetro trova i buchi neri larghi più di 5 cm, e una scaglia della stessa misura li chiude.
- **Bocca della cantina:** `RiempieCantina` è roccia scolpita con gli stessi strati della cengia (`rupe_strati.py`), da blocchi fusi in una maglia sola; dove si passa si ritira, verso il mare sporge fino a mezzo metro. `cantina_rupe.py` toglie prima le falde tagliate.
- **Stanze con la luce calcolata:** un vuoto si chiude nel modello della stanza, non qui, e la luce si ricalcola una volta alla fine (`cuoci_luce.py`, poi `ombra_stanza.py`). La malta vuole `malta_fitta=True` e la luce delle pietre accanto (`coperte`), o i giunti vengono neri.
- **Costo:** 144 mila triangoli in nove pezzi sparsi nel porto, 78 mila negli orti (LOD automatici di Godot); nessuna texture nuova; sei pezzi fanno ombra. Ms sul PC non misurati.
- **Fonte:** nostra, nessun credito.
- **Immagine:** [prima e dopo](../../production/qa/evidence/narrows-porto/muri-senza-vuoti-2027-01-01.jpg)
- **Errori da non rifare:** E-335, E-336, E-340, E-341. Se si rifà un edificio si rilancia anche `riempimenti.py`, che ne legge le misure.

### Piante da raccogliere negli orti
- **Che cosa fa:** quattro piante curative con sagoma e colore diversi, riconoscibili da lontano, da raccogliere o masticare per un effetto a tempo.
- **Stato:** nel porto di prova dal 29/12, scena con le zone nuove; da approvare sulle immagini.
- **Dove sta:** [modelli](../../tools/blender/narrows_porto/zone/piante_orto.py), [posti](../../src/levels/narrows_porto/data/orti_erbe.json), [raccolta](../../src/levels/narrows_porto/herb_garden.gd), [effetto](../../src/data/tonic.gd)
- **Come funziona:** foglie modellate con nervature, spessore, orli mossi e rovinati, foglie vecchie in basso, senza ritagli in trasparenza né contorno; due esemplari diversi per pianta, con la zolla di terra al piede. Colore per vertice moltiplicato per un foglio di venature 4096 con la sua mappa dei rilievi, uno solo per tutte: lo stende `GatherPoint`, non sta dentro i modelli. La raccolta, le scorte e la cintura sono quelle delle altre terre; un tonico alla volta.
- **In mano (2/1/2027):** un modello suo, `gather_orto_<pianta>_mano.glb`, a grandezza vera e senza terra, con la luce che passa nelle foglie; prima si vedeva la pianta intera rimpicciolita, con la zolla scura. La pianta a terra si chiude nella mano in 0,12 s e poi sparisce, altrimenti FSR 2 ne lascia macchie nell'aria. Si rifanno con `piante_orto.py` e l'opzione `mano`; da 7 a 16 mila triangoli. [Prima e dopo](../../production/qa/evidence/narrows-porto/camera-orti-piante-in-mano-2027-01-02.jpg).
- **Costo:** da 23 a 61 mila triangoli per esemplare, 297 mila gli otto insieme (LOD automatici di Godot); circa 43 MB di memoria video stimati per il foglio 4K e i rilievi. Ms e memoria sul PC da misurare.
- **Fonte:** metodo nostro, sulle tecniche di `ortaggi.py` e sulla raccolta D-057; richiesta di Valerio del 29/12/2026.
- **Immagine:** [le quattro piante nel gioco](../../production/qa/evidence/narrows-porto/piante-curative-2026-12-29.jpg)
- **Errori da non rifare:** foglioline a maglia fitta nel cuscino (178 mila triangoli); Godot non usa da solo il colore per vertice su questi modelli, va acceso sul materiale; colori saturi e uniformi e foglie lisce sembrano plastica accanto ai cavoli; denti e onda forti sulle foglie larghe sembrano carta accartocciata; zolla chiara e liscia sembra un disco di carta.

### Locanda da fuori: intonaco che cade sulla pietra, vite a foglie vere, tavole intagliate
- **Che cosa fa:** L'esterno della locanda con frontone, camino, scuri, portale, pergola con la vite, due tavoli con le panche e due botti, al posto dei blocchi grigi.
- **Stato:** nel porto di prova, approvata da Valerio (1/1/2027).
- **Dove sta:** [modello](../../tools/blender/narrows_porto/zone/locanda_fuori.py), [foglie](../../tools/blender/narrows_porto/zone/foglia_vite.py), [scena](../../src/levels/narrows_porto/zone/locanda_fuori.tscn); prova `test_the_benches_the_chimney_and_the_panes_of_the_inn_stop_her`. Da rilanciare se cambia `pianta.py`.
- **Come funziona:** Ogni misura viene dalla pianta grigia. `VESTE`, in cima allo script, dice quale materiale porta ogni parte: per cambiarlo basta quella riga, le UV restano in metri.
- **Intonaco:** la parete è una maglia fitta che affonda dietro il pietrame dove la calce è caduta; il bordo della rottura è geometria, le pietre si costruiscono solo lì. Cade sotto i davanzali e al piede, dove ristagna l'acqua.
- **Vite:** 4.300 foglie piegate lungo la nervatura, su tre ceppi attorcigliati ai pali; quattro foglie disegnate da script guardando foto vere (iNaturalist, CC0). Le muove il vento delle altre piante.
- **Costo:** 522 mila triangoli da vicino in 18 pezzi, 61 mila da lontano. Immagini: 70 MB in più nella prova in Godot senza scheda video (superfici nuove del porto, da dividere con veleria, ponte e gli altri pezzi; 2,7 MB sono le foglie). Geometria: circa 20 MB, calcolati. In quattro viste: da 0,09 a 0,46 milioni di triangoli e da 27 a 176 disegni in più. Millisecondi e memoria sul PC non misurati.
- **Colori:** `intonaco_locanda`, `trave_locanda`, `trave_pergola` `ceppo_vite` e `ardesia_locanda` sono varianti di tinta delle superfici nuove, senza immagini in più: con i colori di base pali e travi venivano quasi neri accanto alla tavola.
- **Tetto:** ogni lastra ha il suo tono, da quasi nera a grigia, e qualcuna è scivolata; da lontano restano le stesse lastre con due facce l'una, così il tetto non cambia disegno.
- **Porta e finestre:** vetri soffiati un po' storti (`vetro_soffiato`), ognuno con un ingombro; una fodera di tavole copre le spalle di pietra della stanza, che da fuori venivano bianche. Le ante della porta stanno aperte sul muro. Ante e scuri sono solo fuori: quelli di dentro sono stati tolti e la luce della stanza ricalcolata, perché ogni apertura ne aveva due coppie.
- **Fonte:** nostra; tavola 4 (metà destra) e tavola 2-3 del porto.
- **Immagine:** [tavola, grigio e modello](../../production/qa/evidence/narrows-porto/locanda-fuori-2027-01-01.jpg)
- **Diverso dalla tavola:** finestre, pergola lunga e stretta e terrazza a livello del prato sono quelle del grigio, perché lì passa la strada del ponte e dentro c'è la stanza vera. Camino e panche hanno un ingombro nuovo; la strada resta libera.
- **Errori da non rifare:** il nero fra le pietre dietro un'anta tolta non era un buco ma luce mancante: prima di tappare si guarda la luce cotta; il piano unico con le ardesie cotte fa un tetto piatto da metà piazza; foglie tutte giovani al sole sembrano fluorescenti, servono ocra e secche; un tappeto di lastre davanti alla porta, con i bordi dritti sul sentiero, sembra uno zerbino: basta la soglia consumata.

### Molo vecchio: conci a secco, fasce della marea e cose che galleggiano
- **Che cosa fa:** il molo con il gancio (D-132, D-136), 12 m più al largo (D-146), al posto dei blocchi grigi: muro e parapetto di granito, lastricato, scala d'attracco, riparo del guardiano, segnale di fuoco, merci, breccia, massi appesi alle botti, alga che di notte si accende.
- **Stato:** nel porto di prova, scena `narrows_wider.tscn`, approvato da Valerio (2/1/2027); il gioco apre ancora la scena di prima.
- **Dove sta:** [modello](../../tools/blender/narrows_porto/zone/molo.py), [codice](../../src/levels/narrows_porto/zone/old_mole.gd), [pietra](../../assets/art/environments/narrows_porto/granito_molo.gdshader), [alga](../../assets/art/environments/narrows_porto/alga_risacca.gdshader); prove in `tests/integration/levels/test_old_mole.gd`. Da rilanciare se cambia `ampliamento.py`, che dà tutte le misure.
- **Perché regge:** conci grandi posati a secco; quelli del parapetto sono legati da chiavi di quercia a coda di rondine e grappe di ferro; alla breccia si vede il riempimento di sassi; 159 massi al largo rompono l'onda prima del muro.
- **Marea:** la pietra porta le fasce della marea intera (da -1,47 a +0,67 m, D-141) a quote fisse: dall'alto licheni, crosta scura dello spruzzo, velo verde, balani, pietra bruna sotto i fuchi. Con la bassa si scoprono da sole. La scala scende fino a -1,70.
- **Botti e alga:** `HarbourSea.carry()` porta i due massi su onde e marea e il cavo si allunga fra anello e trave. L'alga legge le stesse onde del mare e brilla solo nella fascia che l'acqua sta muovendo. La notte la dice l'orologio, non l'altezza del sole: di notte al suo posto c'è la luna a 15 gradi, che `FinishedCorner.dusk()` prende per giorno.
- **Costo:** circa 247 mila triangoli da vicino in 24 pezzi (erano 474 mila), 89 mila da lontano (passaggio fra 16 e 30 m). Il tetto di progetto è 150 e 10 mila. `molo.glb` pesa circa 18 MB (erano 26); nessuna immagine nuova. Millisecondi e memoria sul PC non misurati.
- **Come si tolgono i triangoli che non si vedono:** prima [facce_nascoste.py](../../tools/blender/narrows_porto/zone/facce_nascoste.py) lancia raggi da ogni faccia e toglie quelle da cui nessuno esce all'aperto (giunti e retro dei conci): 74 mila in meno, forma e normali identiche. Le facce con un lato oltre 45 cm restano sempre. Poi [sfoltisci.py](../../tools/blender/narrows_porto/zone/sfoltisci.py) toglie i punti che spostano la superficie meno di un limite: 12 mm su muri, breccia e testa, 6 mm sul resto; le ardesie del tetto e le versioni lontane non si toccano. I pezzi lunghi della radice sono divisi in due, così passano prima alla versione lontana.
- **Fonte:** nostra; tavole D-132.
- **Immagine:** [tavola, prima e dopo lo spostamento](../../production/qa/evidence/narrows-porto/molo-al-largo-2027-01-02.jpg), [grigio e modello](../../production/qa/evidence/narrows-porto/molo-vecchio-2027-01-02.jpg)
- **Errori da non rifare:** nelle versioni lontane i blocchi hanno facce piane, e se la malta si riconosce dalle facce piane diventano neri anche loro; fra i conci passa il cielo se dietro non c'è un nocciolo scuro; un piano con le UV schiacciate su una riga prende luce a caso; nel `.glb` di Blender maglie diverse possono dividersi gli stessi indici, e chi li riscrive sul posto rovina le altre; togliere le facce a blocchi interi bucava i conci e faceva sparire la malta, si guarda triangolo per triangolo; sfoltire le ardesie scurisce il tetto; prima di dare a un taglio la colpa dei filetti bianchi a pelo d'acqua si rifà la foto del modello intero: compaiono anche lì.

### Saline: vasche nella roccia, pozzo che si riempie con la marea, uova che dicono quanto è salata l'acqua
- **Che cosa fa:** la prima parte delle saline (D-132) al posto dei blocchi grigi: roccia, sentiero dalla spiaggia, quattro vasche, tre chiuse, pozzo di mare con la sua bocca, bilanciere, canale, mucchi di sale, rastrello, uova di terracotta. La [casa del sale](#casa-del-sale-una-stanza-aperta-con-fuoco-fumo-e-vapore) è la seconda parte; scala e rupe sono ancora grigie.
- **Stato:** nel porto di prova, scena `narrows_wider.tscn`, approvato da Valerio (2/1/2027, D-158); il gioco apre ancora la scena di prima.
- **Dove sta:** [modello](../../tools/blender/narrows_porto/zone/saline.py), [codice](../../src/levels/narrows_porto/zone/salt_pans.gd), [pietra](../../assets/art/environments/narrows_porto/pietra_saline.gdshader), [sale](../../assets/art/environments/narrows_porto/sale_grosso.gdshader), [salamoia](../../assets/art/environments/narrows_porto/salamoia.gdshader); prove in `tests/integration/levels/test_salt_pans.gd`. Da rilanciare se cambia `ampliamento.py`, che dà misure, livelli e densità e scrive `data/saline.json`.
- **Il giro dell'acqua:** con l'alta il mare supera una soglia a +0,40 m ed entra nel pozzo; quando scende, il pozzo ne trattiene fino alla soglia. Il bilanciere la alza nel canale, poi scende da sola: ogni vasca ha il pelo un po' più basso della precedente (+1,16, +1,13, +1,10), e nella vasca del sale resta solo nella fossetta.
- **Uova:** `SaltPans` confronta la densità di ogni uovo (1,07, 1,13, 1,19) con quella della vasca (1,04, 1,09, 1,15, 1,20): ne galleggiano 0, 1, 2 e 3. L'altezza a galla è quella vera di una sfera. `set_brine()` cambia la vasca e le uova salgono o scendono da sole; `is_ready()` dice se si raccoglie.
- **Marea e passaggi:** il sentiero sale in 5 m fino a +0,92, sopra l'alta viva (+0,67): si bagna solo l'attacco sulla spiaggia. È largo 4,5 m e fra le vasche ce ne sono 3 (D-147).
- **Costo:** circa 67 mila triangoli da vicino (tetto della parte 110 mila) e 5 mila da lontano (8 mila); il programma si ferma se si superano. `saline.glb` pesa 3 MB, nessuna immagine nuova. La salamoia non legge lo schermo. Millisecondi e memoria sul PC non misurati.
- **Fonte:** nostra; tavole D-132.
- **Immagine:** [tavola, grigio e modello](../../production/qa/evidence/narrows-porto/saline-parte-1-2027-01-02.jpg)
- **Errori da non rifare:** il sale sparso ovunque sembra neve, va raccolto attorno alle vasche e nelle crepe; uova da 17 cm non si leggono a 5 m, a 24 sì; il legno del molo qui diventa quasi nero, serve la quercia argentata; conche di sale tutte uguali e sparse dappertutto dall'alto sembrano timbri, vanno a gruppi e di misure diverse; dove la griglia delle onde finisce dietro un'isola la cresta salta da una riga all'altra e il salto si ripete fino all'orizzonte: lo toglie `_cuci_levante` in `ampliamento.py`.

### Casa del sale: una stanza aperta con fuoco, fumo e vapore
- **Che cosa fa:** la seconda parte delle saline (D-132) al posto dei blocchi grigi: casa di pietrame con tetto di ardesie, aia lastricata, fascine di ginestrone, focolare con la padella di ferro chiodato, cesto che scola. Si entra e si gira attorno al fuoco.
- **Stato:** nel porto di prova, scena `narrows_wider.tscn`, da far approvare a Valerio; il gioco apre ancora la scena di prima.
- **Dove sta:** [modello](../../tools/blender/narrows_porto/zone/casa_sale.py), messo insieme da [saline.py](../../tools/blender/narrows_porto/zone/saline.py); [codice](../../src/levels/narrows_porto/zone/salt_pans.gd); materiale dei muri `muro_saline.tres`; prove in `tests/integration/levels/test_salt_pans.gd`.
- **Come funziona:** fuoco e fumo sono quelli già nel porto: `RoomFire` sotto la padella, tre `SmokeColumn` per camino, lucerna del tetto e padella che bolle. I posti li scrive `ampliamento.py` in `data/saline.json`. La luce del fuoco si ferma contro i muri della casa (`RoomFire.stopped_by`) e dal focolare esce solo dalla bocca. Il sale che risale dal piede dei muri è nello shader della pietra (`risale`), più fitto in basso e nelle fughe.
- **Non è una `LitRoom`:** la porta è sempre aperta e la stanza prende la luce di fuori; la fuliggine è nei colori dei vertici.
- **Costo:** tutte le saline 144 mila triangoli da vicino (67 la prima parte, 77 questa, tetto di questa 75) e 15,8 mila da lontano (il progetto ne dava 12). Restano circa 36 mila per scala e rupe. `saline.glb` non ha immagini nuove. Millisecondi e memoria sul PC non misurati.
- **Fonte:** nostra; tavole D-132.
- **Immagine:** [tavola, grigio e modello](../../production/qa/evidence/narrows-porto/saline-parte-2-2027-01-02.jpg)
- **Errori da non rifare:** le facce nascoste di una stanza si cercano con raggi corti ([E-270102](../errori/E-270102-nella-casa-del-sale-sparivano.md)); il sale nei giunti con il materiale del sale fa righe bianche da disegno, basta una malta chiara; la versione lontana con pochi sassi grandi si vede cambiare, i giunti devono restare; due pezzi grigi con lo stesso nome si nascondono a vicenda (`focolare` era anche nel relitto).
