# Luce e ombre

Torna all'[indice di tutte le tecniche](../TECNICHE.md). Come si compila una scheda: [modello](../TECNICHE.md#modello-di-scheda).

### Ombra del sole con metà letture
- **Che cosa fa:** Calcola il bordo morbido delle ombre del sole con metà delle letture, senza differenze visibili.
- **Stato:** in gioco. In Pianure, Stillmere, Narrows e Floe. Le altre terre leggevano già 8 punti.
- **Dove sta:** PR 642; [tech/tecniche-nuove-rendering-2026-12.md](../tech/tecniche-nuove-rendering-2026-12.md) §1.
- **Costo:** PC, QHD: da 0,6 a 1,4 ms in meno (PR 638 e 642).
- **Fonte:** adattata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/tecniche-rendering/ombra-del-sole.jpg)
- **Esito in breve:** 0,6-1,4 ms in meno sul PC
- **Problema:** il bordo morbido dell'ombra costa caro, perché ogni punto dello schermo legge la mappa delle ombre 16 volte.
- **Come funziona:** si legge 8 volte e si allarga la sfumatura (`sun_shadow_blur` da 1,6 a 2,4, poi 2,2 con le [ombre morbide](#ombre-morbide-che-non-tremano)). Il bordo resta uguale.
- **Come si usa:** è già attiva. Si torna indietro rimettendo i due valori.
- **Misurato:** PC, QHD: da 0,6 a 1,4 ms in meno (PR 638 e 642). Cloud, 1080p: differenza media dell'immagine 0,14 su 255.
- **Limiti:** con 4 letture da vicino si vede la grana. In movimento lo sfarfallio è stato controllato solo nel cloud.
- **Verdetto:** **Buona, adottata:** PC, QHD, 0,6-1,4 ms in meno, differenza media 0,14 su 255 (cloud). Manca il controllo dello sfarfallio sul PC; Full HD non misurato.

### Ombre del porto con metà letture e bordo uguale
- **Che cosa fa:** Con FSR 2 le ombre di sole e cielo aperto leggono la loro mappa 8 volte invece di 16, e il bordo resta largo uguale.
- **Stato:** in prova. Nel porto, di giorno e al tramonto, solo con FSR 2; aspetta la misura sul PC.
- **Dove sta:** `src/levels/narrows_porto/narrows_porto.gd` (`half_readings`, `SAME_EDGE`); banco `tools/godot/harbour_soft.tscn`, elenco `tools/misure/misure_ombre_meta.json`.
- **Costo:** da misurare sul PC.
- **Fonte:** adattata da [Ombra del sole con metà letture](#ombra-del-sole-con-metà-letture) e da Call of Duty: Advanced Warfare ([ricerca](../ricerche/alleggerimento/README.md)).
- **Immagine:** [prima, dopo e versione scartata, in una scena di prova](../../production/qa/evidence/narrows-porto/ombre-meta-letture-scena-di-prova-2027-01-02.jpg)
- **Problema:** al tramonto ogni punto legge 16 volte la mappa del sole e 16 quella del cielo. Il 29/12 un gradino in meno faceva risparmiare in media 1,1 ms in QHD, ma il bordo si stringeva.
- **Come funziona:** quel gradino dimezza le letture e insieme porta il raggio da 3 a 2 punti della mappa. La sfumatura allargata di 1,5 volte rimette il raggio a 3, anche per lo scarto che evita le macchie. FSR 2 gira le letture a ogni fotogramma e ne fa la media.
- **Come si usa:** è automatica. Senza FSR 2, di notte e in qualità bassa resta tutto com'era. `half_readings = false` rimette le 16 letture.
- **Misurato:** cloud, scena di prova a 1280 × 720 con FSR 2 al 67%, non il porto. Differenza media dalle 16 letture, tramonto e mezzogiorno: 0,17 e 0,13 su 255. Le stesse 16 letture rifatte due volte danno 0,12 e 0,11; il bordo stretto 0,23 e 0,15. In movimento i punti che tremano sono gli stessi (0,34 contro 0,36 su mille al tramonto, 0,50 e 0,50 a mezzogiorno).
- **Limiti:** ingrandendo tre volte si vede una grana lieve nelle ombre sottili e lontane al tramonto. Da guardare nel porto vero, sul PC.

### Ombra del cielo aperto tenuta ferma
- **Che cosa fa:** Terrebbe in memoria l'ombra della luce del cielo, che non gira mai, invece di ridisegnarla a ogni fotogramma.
- **Stato:** solo studiata. Prima si misura quanto può rendere al massimo.
- **Dove sta:** banco `tools/godot/harbour_soft.tscn`, voce "ridisegno dell'ombra del cielo".
- **Costo:** da misurare sul PC.
- **Fonte:** nostra, sull'idea delle ombre in memoria di Unity HDRP ([ricerca](../ricerche/alleggerimento/README.md)).
- **Problema:** Godot tiene in memoria solo le ombre di lampade e faretti, mai quelle delle luci come il sole.
- **Come funziona:** la luce del cielo diventerebbe un faretto lontano e stretto. Il banco toglie dalla mappa tutto ciò che vi si disegna e lascia le letture: il risparmio è il massimo ottenibile.
- **Limiti:** letto nel codice di Godot 4.7.2, la mappa di un faretto parte sempre da 2,5 cm e quella delle lampade ha 16 bit: a 300 m restano circa 5 gradini di profondità, quindi l'ombra non funzionerebbe. Servono 32 bit, cioè il doppio della memoria per tutte le ombre delle lampade. Inoltre Wren perderebbe l'ombra di questa luce e il sole avrebbe la mappa intera, con il bordo da ritarare.

### Ombre morbide che non tremano
- **Che cosa fa:** Tiene ferme le ombre mentre il sole gira: niente bordi che tremano o scattano.
- **Stato:** in gioco. In tutte le terre con il ciclo del giorno.
- **Dove sta:** `src/rendering/steady_sun.gd`, `src/levels/atmosphere/day_night_cycle.gd`; prova `tests/unit/rendering/test_steady_sun.gd`; immagini `production/qa/evidence/rendering/ombre-morbide-prima-dopo.jpg` e `ombre-sei-terre-prima-dopo.jpg`. Scheda dalla PR 801.
- **Costo:** CPU circa 0,04 ms a fotogramma, nessuna lettura in più della mappa, circa 5% di triangoli d'ombra in più (cinque viste di Stillmere). Sul PC (GTX 1660 Super, QHD, Stillmere vista peggiore, 6 giri alternati, 27/12): 18,40 → 18,30 ms, GPU 17,92 → 17,84, p99 19,6 invariato, memoria video uguale (4284 MB).
- **Fonte:** inventata.
- **Esito in breve:** bordi sfumati a ogni distanza e sole che gira a ogni fotogramma, senza letture in più
- **Problema:** i bordi delle ombre erano a gradini e punteggiati, e tutte le ombre scattavano cinque volte al secondo (segnalato da Valerio il 26/12/2026).
- **Come funziona:** tre cause, tre rimedi.
  1. *Il sole girava a scatti.* Il ciclo lo spostava ogni 0,2 s: ora a ogni fotogramma. Da solo non basta: Godot aggancia i punti della mappa delle ombre a una griglia che passa per l'origine del mondo, e a 600 m dall'origine un centesimo di grado la fa scorrere di 10 cm: ogni bordo si ritaglia altrove. `SteadySun` fa girare la luce attorno a chi guarda: sopra di lui la griglia si sposta solo di passi fissi, interi per la fascia vicina. Per riuscirci usa il rollio della luce, che non si vede, e uno scarto di direzione sotto 0,01 gradi circa. Il passo è un punto dell'ultima fascia, un quinto o un decimo: più si è vicini all'origine, più un passo gira la luce, e l'ombra lunga di una cosa alta si vedeva saltare. I raggi delle quattro fasce stanno in proporzione 1:2:5:10, così un passo intero vale un numero intero di punti in tutte.
  2. *I tre toni tagliavano il bordo.* La sfumatura passava dentro le soglie della luce a tre toni e ne usciva come due gradini con la grana sopra. Ora il tono in luce si calcola a parte e l'ombra sfuma fra i due toni finiti (`storybook_ramp.gdshaderinc`, suolo, cortecce, pietre, erba, scogliere).
  3. *La sfumatura spariva lontano.* Godot tiene uguale in metri la larghezza del bordo: nella terza e quarta fascia restava meno di un punto della mappa. I nuovi confini delle fasce la tengono più larga.
- **Come si usa:** agisce da sola. Chi scrive uno shader con i toni non moltiplica `ATTENUATION` dentro le soglie: sfuma fra i due toni finiti. Chi cambia la grandezza della mappa delle ombre scrive anche `SteadySun.map_side`. Prova: `tools/godot/shadow_film.tscn`.
- **Misurato:** scena di prova su lavapipe, 1280×720, terra a circa 390 m dall'origine, pixel che cambiano di colpo tra un fotogramma e l'altro: prima fino a 3373 a ogni scatto del sole (5 volte al secondo); con la sola sfumatura nuova 735; con il sole mosso a ogni fotogramma ma griglia libera circa 590 sempre; con `SteadySun` circa 0, massimo 2. Vicino all'origine 9-24. Stillmere vera (cloud, 1280×720, vento fermo, 4 secondi, 300 m dall'origine): alla riva i salti passano da circa 1300 pixel ogni 0,2 s a circa 120 per fotogramma, senza picchi; alla casa da circa 2450 a circa 800 ogni 0,2 s, tutti sulle ombre sottili delle case lontane. Le altre sei terre (cloud, 1280×720, fermi per un secondo; punti dello schermo che cambiano a uno scatto, su immagine un poco sfocata come la vede l'occhio, prima e dopo): in primo piano Cedar Deep 415 → 55, Pianure 871 → 363, Eight Vales 9099 → 5543, Narrows 1404 → 1174, Scrivenhold 3179 → 461, Floe 10022 → 8150 benché lì le ombre siano ora molto più scure; in lontananza Cedar Deep 5531 → 2079, Eight Vales 1982 → 869, Scrivenhold 8242 → 1288, Pianure e Narrows uguali, Floe 171 → 266. CPU circa 0,04 ms a fotogramma, nessuna lettura in più della mappa, circa 5% di triangoli d'ombra in più (cinque viste di Stillmere). Sul PC (GTX 1660 Super, QHD, Stillmere vista peggiore, 6 giri alternati, 27/12): 18,40 → 18,30 ms, GPU 17,92 → 17,84, p99 19,6 invariato, memoria video uguale (4284 MB). Misurato il commit b0f0305c; dopo sono cambiati solo la grandezza del passo del sole e un colore di Floe.
- **Limiti:** quando il campo visivo cambia (mira, corsa) la griglia si ricalcola. Al confine tra due fasce il bordo si sposta ancora di 2-3 cm, ma la sfumatura (larga uguale prima e dopo, 18 cm) lo copre: prima era un gradino netto. La griglia sta ferma attorno a chi guarda: oltre i 100 m circa, a ogni suo passo le ombre più sottili (gronde di paglia) si ritagliano ancora un poco. Chiome ed erba mosse dal vento cambiano comunque ombra. Le foglie tengono le loro soglie.
- **Toni:** il tono d'ombra del suolo (`ground.tones` nel file di allestimento) va scelto guardando un'ombra portata, non solo il lato in ombra: a Floe era così chiaro che sulla neve né Wren né le tende facevano ombra.
- **Scartate:** griglia libera vicino all'origine e passi interi ovunque (primo valore scelto): contando solo i punti che cambiano molto sembravano meglio, ma con la penombra larga tante piccole variazioni si vedono come un tremito (Narrows 1870 punti a fotogramma contro 184); `directional_shadow_blend_splits` (bordi ancora più regolari da lontano, ma raddoppia le letture: circa 1 ms); 4 letture con fasce sfumate (stesso costo di oggi, ma grana visibile).

### Luce che scivola nei momenti della trama
- **Che cosa fa:** Quando la trama cambia l'ora o il tempo, la luce ci arriva in cinque secondi invece che di colpo.
- **Stato:** in gioco. In tutte le terre con momenti di trama, e al riposo.
- **Dove sta:** `src/levels/atmosphere/light_fade.gd`, `day_night_cycle.gd`; test `tests/unit/levels/test_light_fade.gd`. Scheda dalla PR 815.
- **Costo:** non misurato.
- **Fonte:** inventata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/luce-e-dettagli/pianure-da-mezzogiorno-a-sera.jpg)
- **Esito in breve:** sole, cielo e pioggia non cambiano più in un fotogramma
- **Problema:** quando la trama chiedeva un'altra ora o un altro tempo, sole, cielo, foschia e pioggia cambiavano in un solo fotogramma.
- **Come funziona:** `LightFade` ricorda la luce di prima e in 5 secondi la porta a quella nuova. Se il sole deve saltare in un altro punto del cielo passa una nuvola: la sua luce e le ombre si spengono dove erano e tornano dal lato nuovo, così nessuna ombra corre sul terreno.
- **Come si usa:** `DayNightCycle.slide_to(terra, luce)`. `apply_preset` resta immediato, per caricamenti e strumenti.
- **Misurato:** Pianure, da mezzogiorno a sera a 12 fotogrammi al secondo: il passo più grande fra due immagini è 4 su 255, contro 39 quando cambiava tutto insieme. Il lavoro in più dura solo i 5 secondi.
- **Limiti:** l'orologio salta subito: solo ciò che si vede scivola. I lampioni si accendono in 5 secondi.

### Massi e radici con ombra leggera
- **Che cosa fa:** Massi e radici fanno ombra con un modello più semplice: l'ombra sembra la stessa.
- **Stato:** in gioco. A Cedar Deep, Stillmere (radici) e Narrows (massi) (PR 804).
- **Dove sta:** `src/levels/cedar_deep/gorge_walls.gd`, `src/levels/dressing/land_dressing.gd`, prova `tests/unit/levels/test_light_shadows.gd`.
- **Costo:** Lente dei costi nel cloud, a 2560: triangoli delle ombre 2,75 → 1,49 milioni alla pozza, 2,80 → 1,21 alla polla, 3,38 → 1,83 alla cascata. PC (QHD, 2 giri per parte): torrente 18,5-20,2 ms prima e 18,5-19,7 dopo, villaggio 23,9 e 23,4-23,9, memoria uguale: **nessun guadagno misurabile**.
- **Fonte:** adattata.
- **Esito in breve:** triangoli delle ombre quasi dimezzati sul torrente di Cedar Deep, stessa immagine; sul PC nessun guadagno misurabile
- **Problema:** nelle viste sul torrente di Cedar Deep i massi della gola e le radici lunghe dei cedri davano al sole la maglia intera, in ogni fascia: fino a due terzi dei triangoli delle ombre. Un gruppo largo 32 m contiene quasi sempre la camera, quindi il motore non passa mai al livello leggero, e abbassare `lod_bias` da vicino non serve (provato: i massi restavano interi).
- **Come funziona:** l'ombra la getta una copia con una maglia che parte già leggera: 450-570 triangoli per un masso (da 3.100-4.500), il secondo livello per le radici (360 da 8.800).
- **Come si usa:** automatico in `GorgeWalls` e `LandDressing._add_roots`.
- **Misurato:** lente dei costi nel cloud, a 2560: triangoli delle ombre 2,75 → 1,49 milioni alla pozza, 2,80 → 1,21 alla polla, 3,38 → 1,83 alla cascata. Primi piani con sole basso senza differenze visibili. PC (QHD, 2 giri per parte): torrente 18,5-20,2 ms prima e 18,5-19,7 dopo, villaggio 23,9 e 23,4-23,9, memoria uguale: **nessun guadagno misurabile**.
- **Limiti:** su questa scheda i triangoli delle ombre non sono il collo di bottiglia: contare i triangoli non basta, serve la mappa dei costi prima di scegliere un taglio.
- **Verdetto:** **Non buona per la fluidità:** triangoli delle ombre quasi dimezzati ma sul PC (QHD) nessun guadagno misurabile (torrente 18,5-20,2 ms contro 18,5-19,7). Resta in gioco perché l'immagine non cambia.

### Umore di luce delle stanze
- **Che cosa fa:** Dà a ogni stanza una luce propria di giorno e di notte, con il sole che entra dalle finestre.
- **Stato:** in gioco. In tutte le 115 stanze (26/12). Costo sul PC da misurare.
- **Dove sta:** `src/levels/interiors/interior_room.gd`, `assets/art/shaders/interior_kit_body.gdshaderinc`. Scheda dalla PR 853.
- **Costo:** non misurato.
- **Fonte:** inventata.
- **Esito in breve:** giorno e notte diversi, sole dalle finestre e angoli freddi in 115 stanze senza una luce in più
- **Problema:** di giorno le finestre non illuminavano quasi nulla, giorno e notte si somigliavano e tutto era dello stesso ambra; nelle tavole ci sono pozze calde, sole sul pavimento e angoli viola.
- **Come funziona:** la luce rimbalzata è già nei vertici (fuoco e giorno separati), quindi basta pesarla di nuovo: di giorno le lampade scendono e il giorno sale; il sole delle finestre è cinque volte più forte; un colore freddo riempie solo i punti che né fuoco né finestre raggiungono (tre righe nello shader, nessuna luce in più); una [tavolozza](#tavolozza-della-terra) per terra.
- **Come si usa:** un file per terra in `src/levels/interiors/data/light/`, senza rifare i modelli.
- **Che cosa abbiamo imparato:** il fascio nell'aria deve crescere meno della macchia a terra (`RIBBON_SHARE`), altrimenti il sole diventa foschia. Il colore degli angoli va tenuto poco saturo: un blu pieno trasforma mobili scuri e tende verdi in macchie blu.
- **Limiti:** non cambia i materiali: legni e pietre troppo arancio restano tali. Le feritoie strette danno macchie piccole.

### Tavolozza della terra
- **Che cosa fa:** Avvicina ombre, contrasto e colori di ogni terra a quelli della sua tavola.
- **Stato:** in gioco. Valori propri di ogni terra. Costo sul PC da misurare.
- **Dove sta:** `src/rendering/land_grade.gd`, `src/levels/atmosphere/day_night_cycle.gd`. Scheda dalla PR 785.
- **Costo:** Cloud: circa 1 MB di memoria video a terra. Millisecondi non misurati.
- **Fonte:** adattata.
- **Esito in breve:** ombre, contrasto e colori verso le tavole, una lettura per punto
- **Problema:** nelle tavole le ombre sono brune o blu profonde e i toni medi scuri; nel gioco erano viola e slavate.
- **Come funziona:** una tabella 3D di colori (33 per lato) che il passaggio finale di Godot legge una volta per punto. Si calcola in OKLab, dove cambiare la luminosità non cambia la tinta: contrasto sopra e sotto un perno, viola delle ombre verso il bruno, azzurri più pieni. Di notte svanisce in 9 gradini. `leaf` [saturazione, giro in radianti] tocca soltanto i verdi e li porta verso l'oliva, senza spegnere rossi, legno e cielo.
- **Come si usa:** blocco `grade` in `day_cycle` nel file dei preset di luce della terra; `--no-land-grade` la spegne per confrontare. I valori si provano con il [laboratorio della luce](strumenti.md#laboratorio-della-luce).
- **Misurato:** cloud: circa 1 MB di memoria video a terra. Test in `tests/unit/rendering/test_land_grade.gd`.
- **Prima la direzione del sole:** se la tavola è in controluce, nessuna tinta la imita. Si gira `sun_turn` finché il sole sta dove lo mette la tavola, poi si toccano i colori: ambiente viola, `umber` più basso, `fog_sun_scatter` quasi a zero, perché un sole arancione su un cielo azzurro lo ingrigisce. Gratis, è solo un angolo (Narrows, 26/12).
- **Cielo azzurro con orizzonte dorato:** oro e blu si mescolano nel mezzo e danno malva. Si tiene `horizon_curve` molto basso (0,03 a Floe), così l'oro resta una striscia e il calore lo portano le nuvole (`cloud_light`) e l'alone del sole.
- **Ombre che si vedono:** prima di scurirle si abbassa il sole (`noon_elevation` 32 nelle Hollow Plains, 30 a Floe): facciate, muri e carretti le gettano da soli. Poi si dà loro il colore della tavola con l'ambiente viola e `grade.shadow`.
- **Limiti:** cambia tutta l'immagine, quindi corregge la tinta ma non può inventare una luce che manca. Non è il filtro abbandonato con D-050: niente grana, carta o vignetta. Fiori e stoffe viola restano viola.

### Luce d'ombra dal cielo dipinto
- **Che cosa fa:** Colora le ombre con l'azzurro del cielo da sopra e il riflesso del suolo da sotto.
- **Stato:** in gioco. Nelle terre che la chiedono. Costo sul PC da misurare.
- **Dove sta:** `src/levels/atmosphere/`, `assets/art/shaders/storybook_sky.gdshader`.
- **Costo:** non misurato.
- **Fonte:** adattata.
- **Esito in breve:** l'ombra prende azzurro da sopra e colore del suolo da sotto
- **Problema:** l'ombra aveva un colore solo, viola, uguale da ogni lato.
- **Come funziona:** la luce ambiente viene in parte dal cielo già dipinto: chi guarda in su prende l'azzurro, chi guarda in giù il colore del suolo (`ground`), come un rimbalzo caldo.
- **Come si usa:** `sky_light` (0-1), `ground_drop` e `ground` per ora, nei preset di luce.
- **Limiti:** non sa se qualcosa copre il cielo: per quello c'è la PR 720, che si può sommare.
- **Attenzione ai colori opposti:** un orizzonte arancio sotto un cielo blu dà malva anche in alto, e la neve lo prende. Al Floe l'orizzonte è grigio caldo e l'oro sta solo nell'alone del sole.
- **Foschia blu su tronchi rossi:** dà viola e rosa. A Cedar Deep la foschia è grigio-azzurra (#4A707A di giorno) e si chiude già a 100 m: il colore dei cedri lontani scende da 0,10 a 0,03 di croma OKLab (tavola 0,02). Una foschia più verde toglie ancora viola ma porta tutto al turchese. Accorciando la distanza va abbassata la densità di notte, o il buio si schiarisce.
- **Prima il verso del sole, poi i colori:** a Cedar Deep la tavola è in controluce. Girare il percorso del sole dietro il villaggio (`sun_turn` 115, `noon_elevation` 40) ha avvicinato luce e contrasto più di ogni tinta.

### Stanze con luce nei vertici e tabelle
- **Che cosa fa:** Illumina le stanze con una luce calcolata prima e poche tabelle da regolare.
- **Stato:** in gioco. Nei 115 interni.
- **Dove sta:** README degli interni, PR 756.
- **Costo:** Millisecondi e memoria video sul PC non misurati.
- **Fonte:** inventata
- **Esito in breve:** 115 interni senza texture proprie, regolati da poche tabelle
- **Problema:** stanze strette, troppi oggetti piccoli sui piani, muri troppo chiari o scuri.
- **Come funziona:** la luce si calcola in Blender e si salva nei colori dei vertici. Quattro tabelle per stanza regolano ampiezza (`SPACE`, `WIDER`), numero di oggetti sciolti (`FEW`) e tinta di muri e soffitto (`TONE`), senza rifare gli arredi.
- **Come si usa:** `tools/blender/hollow_plains_interiors.py`. Prima si prova con luce rapida, poi si fa quella finale (`CAMPIONI=96`).
- **Misurato:** luce finale 3-12 minuti per stanza, cloud, 25/12/2026. Millisecondi e memoria video sul PC non misurati.
- **Stanze tonde (25/12/2026):** il guscio curvo (tronchi, assi dipinte, tetto a cono di assi, pavimento a raggiera) sta in `_57.py`; gli arredi si posano per angolo e distanza dal muro, e quelli lunghi (letti, attaccapanni) sono curvi in origine.
- **Lavoro in parallelo:** prima una stanza d'esempio che fissa tavolozza e tratto, poi una famiglia di oggetti per file (`_51.py` ... `_56.py`), ognuna provata da sola in una stanza vuota; il montaggio resta a una mano sola.
- **Una stanza per aiutante (26/12/2026):** le stanze dalla `_70.py` in poi sono nate insieme, un file e un prefisso `oNN_` a testa, con la stessa scheda di regole e tre giri di foto. Chi monta controlla solo la tavola di sei viste, la pianta percorribile e il numero di triangoli. Le facce al rovescio (dischi e profili torniti) escono nere: si riconoscono già nella foto rapida (E-164).
- **Limiti:** ogni spostamento di un arredo fisso chiede di rifare la luce. L'interno allargato può superare il guscio esterno.

### Ombra di un edificio affidata a forme piene
- **Che cosa fa:** Forme semplici e invisibili fanno l'ombra al posto di migliaia di pietre.
- **Stato:** nel porto di prova. Usata nella loggia.
- **Dove sta:** [scena](../../src/levels/narrows_porto/finished_corner.gd). PR 889.
- **Costo:** 56 triangoli al posto di circa 350 mila, e il sole basso non filtra fra le pietre. Sul PC, davanti alla loggia al tramonto, da 13,8 a 8,2 ms (insieme alla correzione del sole). Risoluzione da verificare.
- **Fonte:** adattata.
- **Problema:** il sole ridisegnava pietre, ardesie e lastre di un edificio intero, e quello basso filtrava fra le pietre.
- **Come funziona:** Ombra di un edificio dettagliato affidata a scatole e falde piene che nessuno vede (`Ombra`, solo ombre); pietre, ardesie e lastre non entrano nel passaggio delle ombre.
- **Esito:** 56 triangoli al posto di circa 350 mila, e il sole basso non filtra fra le pietre. Sul PC, davanti alla loggia al tramonto, da 13,8 a 8,2 ms (insieme alla correzione del sole).
- **Misurato:** PC, davanti alla loggia al tramonto: 13,8 → 8,2 ms, insieme alla correzione del sole. Risoluzione non annotata.
- **Verdetto:** **Buona:** 56 triangoli al posto di circa 350 mila; davanti alla loggia al tramonto da 72 a 122 fps (13,8 → 8,2 ms). Il numero comprende anche la correzione del sole e la risoluzione non è annotata.

### Sagome d'ombra con meno triangoli
- **Che cosa fa:** Le forme che non si vedono e fanno solo ombra passano prima a un livello di dettaglio più leggero.
- **Stato:** scartata
- **Dove sta:** niente nel codice.
- **Costo:** nessuno in più: i livelli di dettaglio li ha già fatti l'importazione.
- **Fonte:** adattata. È il `lod_bias` di Godot.
- **Esito in breve:** nessun guadagno misurato
- **Problema:** le sagome d'ombra delle stanze hanno da 114.000 a 360.000 triangoli e il sole le ridisegna in più fasce.
- **Come funziona:** `lod_bias` sotto 1 fa scegliere prima il livello più grossolano; vale solo per chi ha `SHADOWS_ONLY`, quindi niente di visibile cambia forma.
- **Come si usa:** non si usa.
- **Misurato:** PC (GTX 1660 Super, 2560 × 1440), 5.808 sagome con `lod_bias` 0,5 e 0,2, 18 viste: −0,00 e +0,02 ms in media, fra −0,15 e +0,13, cioè rumore ([misure](../ricerche/alleggerimento/dati/giro-2026-12-29-pomeriggio.md)).
- **Limiti:** i millisecondi non cambiano: il costo delle ombre in quelle viste non sta nei triangoli di queste sagome.
- **Verdetto:** **Non buona:** PC, QHD, differenza fra −0,00 e +0,02 ms in media, cioè rumore. Scartata.

### Luce rimbalzata sotto i portici
- **Che cosa fa:** Due luci deboli imitano il sole che rimbalza dal lastricato sotto la loggia.
- **Stato:** nel porto di prova. Usata nella loggia.
- **Dove sta:** [scena](../../src/levels/narrows_porto/finished_corner.gd). PR 889.
- **Costo:** Tre luci costavano 0,7 ms sul PC. Risoluzione da verificare.
- **Fonte:** adattata.
- **Come funziona:** Luce rimbalzata sotto i portici: due luci senza ombra che seguono altezza e colore del sole (`FinishedCorner`).
- **Esito:** Senza, l'interno prende solo l'azzurro del cielo e di giorno sembra cupo. Tre luci costavano 0,7 ms sul PC.

### Luce fredda dal cielo aperto
- **Che cosa fa:** Quando il sole è dietro le case, illumina i fronti con la luce del cielo.
- **Stato:** nel porto di prova. Usata al tramonto nel porto.
- **Dove sta:** [scena](../../src/levels/narrows_porto/open_sky.gd). PR 889.
- **Costo:** non misurato.
- **Fonte:** nostra.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/fronte-finito-2026-12-28.jpg)
- **Come funziona:** Luce fredda dal cielo aperto quando il sole è dietro le case (`OpenSky`), con meno luce uguale dappertutto.
- **Esito:** Con la sola luce diffusa il fronte in ombra era piatto; questa ha una direzione e un'ombra, e si spegne di giorno. Usa `SKY_MODE_LIGHT_ONLY`, o il cielo disegna un secondo sole.

### Lanterne con lamine di corno
- **Che cosa fa:** La luce della lanterna esce dalle lamine e fa ombre vere.
- **Stato:** nel porto di prova. Usata nel porto.
- **Dove sta:** [modello](../../tools/blender/narrows_porto/lanterne.py). PR 889.
- **Costo:** non misurato. La versione scartata, con ombre da sole forme semplici, risparmiava 0,1-1,2 ms (risoluzione da verificare).
- **Fonte:** nostra.
- **Immagine:** [prima e dopo](../../production/qa/evidence/narrows-porto/notte-prima-dopo-2026-12-28.jpg)
- **Come funziona:** Lanterne con lamine di corno: bagliore nello shader, luce con ombra che parte dentro la lanterna.
- **Esito:** La lanterna stessa non fa ombra, o il corno chiuderebbe la fiamma; scartato: ombra solo da forme semplici (`shadow_caster_mask`), perché risparmia 0,1-1,2 ms ma lascia filtrare la luce fra le pietre e toglie l'ombra a Wren e agli oggetti; senza ombra la luce passava i muri fino alla scala.

### Luce rimbalzata cotta per sorgente
- **Che cosa fa:** Calcola prima come cielo, fuoco e sole rimbalzano nella stanza e li mescola secondo l'ora.
- **Stato:** nel porto di prova. Usata nella casa dei pescatori.
- **Dove sta:** [script](../../tools/blender/narrows_porto/cuoci_luce.py), [scena](../../src/levels/narrows_porto/lit_room.gd). PR 889.
- **Costo:** 437 mila punti, 10 MB, zero luci aggiunte. Millisecondi non misurati.
- **Fonte:** inventata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-casa-pescatori/02-tre-ore-sul-pc.jpg)
- **Come funziona:** Luce rimbalzata di una stanza cotta per sorgente (`cuoci_luce.py`): un valore per punto della maglia, otto strati (cielo, fuoco, sole a sei ore) in una sola immagine, pesati ogni fotogramma con colore e forza di adesso.
- **Esito:** La stanza segue l'ora e il respiro del fuoco senza luci finte; 437 mila punti, 10 MB, zero luci aggiunte. Niente UV da impacchettare né cuciture. Va rifatta quando cambia la maglia: `controlla_luce.py` lo dice.
- **Togliere un oggetto da una stanza finita:** [togli_dalla_stanza.py](../../tools/blender/narrows_porto/togli_dalla_stanza.py) leva dal modello e dalla sua ombra i corpi dentro una scatola e ricuoce la luce negli stessi punti. Con `ANTE` leva porte e scuri, usando come scatole i loro ingombri nella scena (locanda, 1/1/2027). Se dove stava l'oggetto resta una macchia nera, [luce_in_prestito.py](../../tools/blender/narrows_porto/luce_in_prestito.py) dà a quei punti la luce del punto simile più vicino, senza ricuocere. Rifare la stanza dallo script spostava invece pietre e assi, perché i pezzi comuni sono cambiati dopo. Ricottura della casa dei pescatori: rapporto mediano con la luce approvata 1,0 in tutti gli strati, circa 20 minuti in cloud.

### Occhio che si apre su due livelli
- **Che cosa fa:** Fa vedere insieme la stanza buia e la finestra chiara.
- **Stato:** nel porto di prova. Usata nella casa dei pescatori.
- **Dove sta:** [scena](../../src/levels/narrows_porto/lit_room.gd). PR 889.
- **Costo:** non misurato.
- **Fonte:** adattata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-casa-pescatori/01-tavole-e-gioco.jpg)
- **Come funziona:** Occhio che si apre su due livelli: i rimbalzi alzati, il sole diretto abbassato, e solo il resto con l'esposizione.
- **Esito:** Una stanza vera è cento volte più buia della banchina: con la sola esposizione o si brucia la finestra o si perde la parete. Così si leggono insieme, come nella tavola.

### Finestre riflesse calcolate
- **Che cosa fa:** Pavimento bagnato e pentole riflettono porta e finestre.
- **Stato:** nel porto di prova. Usata nella casa dei pescatori.
- **Dove sta:** [shader](../../src/levels/narrows_porto/room_surface.gdshaderinc). PR 889.
- **Costo:** non misurato.
- **Fonte:** inventata.
- **Come funziona:** Finestre riflesse calcolate come rettangoli esatti nello shader.
- **Esito:** Pavimento bagnato e pentole mostrano porta e finestre senza sonde di riflessione; dove non arriva cielo il riflesso si spegne.

### Fiamma con un volume
- **Che cosa fa:** Un fuoco con profondità, che muove insieme luce, ombre e braci.
- **Stato:** nel porto di prova. Usata nella casa dei pescatori.
- **Dove sta:** [fuoco](../../src/levels/narrows_porto/room_fire.gd). PR 889.
- **Costo:** non misurato.
- **Fonte:** adattata.
- **Come funziona:** Fiamma con un volume: sei lingue seguite dall'occhio in trenta passi, che respirano a 1,5 / √larghezza giri al secondo e muovono insieme luce, ombre e braci.
- **Esito:** Un valore solo per fiamma, lampada e strato di luce rimbalzata: il fuoco non sembra incollato.

### Grana della luce tolta fra vicini
- **Che cosa fa:** Ripulisce le macchie dalla luce calcolata della stanza.
- **Stato:** nel porto di prova. Usata in `cuoci_luce.py`.
- **Dove sta:** [script](../../tools/blender/narrows_porto/cuoci_luce.py). PR 889.
- **Costo:** non misurato.
- **Fonte:** adattata.
- **Come funziona:** Grana della luce tolta con la media fra vicini nello spazio, pesata su distanza, verso e differenza, dopo aver escluso i punti murati.
- **Esito:** Senza, i muri larghi restano a macchie e il cielo di fuori cola negli angoli dalle teste delle assi.

### Forma semplice per l'ombra della stanza
- **Che cosa fa:** Un modello ridotto fa le ombre al posto della stanza vera.
- **Stato:** nel porto di prova. Usata nella casa dei pescatori.
- **Dove sta:** [script](../../tools/blender/narrows_porto/ombra_stanza.py). PR 889.
- **Costo:** da 5 a 7 fotogrammi al secondo in più sul PC, a 1920 × 1080.
- **Fonte:** adattata.
- **Problema:** la maglia intera della stanza veniva disegnata anche per fare ombra.
- **Come funziona:** Forma semplice che fa le ombre al posto della stanza: la maglia già cotta ridotta a un quarto dei triangoli (`ombra_stanza.py`), il modello vero non ne fa.
- **Esito:** Da 5 a 7 fps in più sul PC con ombre uguali a vista.
- **Misurato:** PC, 1920 × 1080: da 5 a 7 fps in più, ombre uguali a vista.
- **Verdetto:** **Buona:** da 5 a 7 fps in più sul PC in Full HD con ombre uguali a vista. Fps assoluti e QHD non annotati.

### Sonda per la luce di chi entra
- **Che cosa fa:** Dà a Wren la luce della stanza invece di quella di fuori.
- **Stato:** nel porto di prova. Usata nella casa dei pescatori.
- **Dove sta:** [scena](../../src/levels/narrows_porto/lit_room.gd). PR 889.
- **Costo:** non misurato.
- **Fonte:** adattata.
- **Come funziona:** Sonda di riflessione usata solo per la luce d'ambiente di chi si muove in una stanza cotta, riempita ogni ora con le tre quote di cielo, fuoco e sole.
- **Esito:** Senza, Wren in casa riceve il cielo di fuori e resta azzurro; la sonda va larga 35 cm oltre le pareti, o i piedi restano fuori.

### Ombra morbida di Wren sulla luce cotta
- **Che cosa fa:** Fa toccare terra a Wren anche dove non arriva il sole.
- **Stato:** nel porto di prova. Usata nella casa dei pescatori.
- **Dove sta:** [shader](../../src/levels/narrows_porto/room_surface.gdshaderinc). PR 889.
- **Costo:** non misurato.
- **Fonte:** adattata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-casa-pescatori/03-wren-di-notte-sul-pc.jpg)
- **Come funziona:** Ombra morbida di un personaggio sulla luce cotta: poche sfere lungo il corpo che nascondono parte della stanza, calcolate nello shader.
- **Esito:** Wren tocca terra anche dove non arriva luce diretta, senza passate in più.

### Wren al riparo dal cielo
- **Che cosa fa:** Entrando in casa, Wren perde il colore del sole in circa un metro.
- **Stato:** nel porto di prova. Usata nella casa dei pescatori.
- **Dove sta:** [scena](../../src/levels/narrows_porto/lit_room.gd). PR 889.
- **Costo:** non misurato.
- **Fonte:** inventata.
- **Come funziona:** Personaggio al riparo dal cielo: la tinta d'ombra dei suoi materiali scende al 12% di giorno e al 50% di notte entrando in una stanza cotta, in circa un metro, e torna uguale uscendo.
- **Esito:** La pittura di Wren teneva il colore del sole anche sotto un tetto, e al tramonto era arancio; col 12% anche di notte spariva nel buio.

### Fiamma che si adatta all'occhio
- **Che cosa fa:** Tiene la fiamma leggibile di giorno e di notte.
- **Stato:** nel porto di prova. Usata nella casa dei pescatori.
- **Dove sta:** [fuoco](../../src/levels/narrows_porto/room_fire.gd). PR 889.
- **Costo:** non misurato.
- **Fonte:** inventata.
- **Come funziona:** Fiamma che si adatta all'occhio: la sua luminosità è divisa per l'apertura del momento.
- **Esito:** Di notte la fiamma non diventa una macchia bianca, di giorno non sparisce.

### Fuliggine che beve la luce
- **Che cosa fa:** Toglie il riflesso alle superfici annerite dal fuoco.
- **Stato:** nel porto di prova. Usata nella casa dei pescatori.
- **Dove sta:** [shader](../../src/levels/narrows_porto/room_surface.gdshaderinc). PR 889.
- **Costo:** non misurato.
- **Fonte:** inventata.
- **Come funziona:** Fuliggine che beve la luce: sotto un certo buio del colore si spengono riflesso e metallo.
- **Esito:** Il fondo del paiolo vicino alla fiamma faceva un disco bianco.

### Trapianto della luce cotta
- **Che cosa fa:** Dopo un ritocco piccolo riusa la luce già calcolata.
- **Stato:** nel porto di prova. Usata in `cuoci_luce.py`.
- **Dove sta:** [script](../../tools/blender/narrows_porto/cuoci_luce.py). PR 889.
- **Costo:** non misurato.
- **Fonte:** inventata.
- **Come funziona:** Trapianto della luce cotta: dopo un ritocco a un oggetto piccolo ogni punto nuovo prende la luce del vecchio più vicino che guarda dalla stessa parte.
- **Esito:** Venti secondi al posto di venti minuti; oltre un punto nuovo su venti, o a più di 5 cm, lo script si ferma e chiede la cottura vera.

### Ombre di contatto
- **Che cosa fa:** Aggiunge l'ombra sottile dove un oggetto tocca terra.
- **Stato:** spenta. Nessuno shader del gioco la legge.
- **Dove sta:** `src/rendering/contact_shadows.gd` e `.glsl`; prova `tools/godot/contact_shadows_shots.tscn`; [tech](../tech/tecniche-nuove-rendering-2026-12.md) §6. Scheda dalla PR 685.
- **Costo:** Millisecondi **non misurati**, stima 0,7-1,3 ms in QHD.
- **Fonte:** adattata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/tecniche-rendering/ombre-di-contatto.jpg)
- **Esito in breve:** da vicino i fili d'erba sfarfallano
- **Problema:** l'erba non sta nella mappa delle ombre, quindi non fa ombra e sembra appoggiata.
- **Come funziona:** prima dei colori un calcolo parte da ogni punto dello schermo e cerca verso il sole se qualcosa lo copre. Il risultato toglie solo la luce del sole: lampade, cielo e ciò che è già in ombra non cambiano.
- **Come si usa:** `effect.sun = sole; ContactShadows.apply(world_environment, effect)`, e gli shader devono includere `contact_shade.gdshaderinc`.
- **Misurato:** cloud: differenza 0 su muro in ombra, lampada e cielo; il prato si scurisce da 128 a 120 su 255. Millisecondi **non misurati**, stima 0,7-1,3 ms in QHD.
- **Limiti:** le ombre dei fili sottili sono tratteggiate e da vicino sfarfallano di più (da 2,8 a 7,4 nella prova a 720p, ombre in movimento comprese). Per stivali e sassi vicini il guadagno è minimo. Il 25/12 provate nel borgo sui soli oggetti e sul suolo (`MicroShadows`, tolta): alla fontana cambia lo 0,1% dei punti, alla macina il 3,9%, e a occhio non si vede. **Scartate** per gli oggetti: quel compito resta a `SkyShade`. Nel cloud la profondità con bordi lisci 2x si legge vuota: provare con 4x o senza. Agisce solo su ciò che è a schermo.

### Luce del cielo che sa che cosa la copre
- **Che cosa fa:** Scurisce la luce del cielo sotto chiome, tetti e pareti.
- **Stato:** spenta. Resa approvata da Valerio il 24/12/2026; si accende se la misura sul PC rientra nei limiti (1080p sotto 16,7 ms; in QHD al massimo +0,8 ms, oppure comunque sotto 16,7 ms).
- **Dove sta:** `src/rendering/sky_shade.gd` e `.glsl`; [tech](../tech/tecniche-nuove-rendering-2026-12.md) §9. Scheda dalla PR 685.
- **Costo:** Millisecondi **non misurati**, stima 1,4 ms in QHD; la mappa dei costi ha le righe "con luce del cielo coperta, giri 2" (piena) e "giri 1" (leggera).
- **Fonte:** adattata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/tecniche-rendering/luce-del-cielo.jpg)
- **Esito in breve:** resa approvata; PR 720 aspetta la misura sul PC
- **Problema:** la luce d'ambiente è un colore caldo uguale ovunque: sotto gronde, chiome e muri non c'è buio, e l'ombra ha la tinta del sole.
- **Come funziona:** dalla profondità dell'immagine si calcola, a metà risoluzione, quanto cielo è coperto attorno a ogni punto e quanta luce rimbalza dalle cose vicine. Il risultato va al motore al posto della sua occlusione, che resta spenta: vale per tutti i materiali senza toccarne gli shader. La luce d'ambiente vira al viola-blu ma tiene la forza decisa dall'ora e dal tempo.
- **Come si usa:** `SkyShade.apply(world_environment, SkyShade.new())`; con `null` si toglie. Manopole: `radius`, `power`, `sky_hue`, `sky_share`, `sky_fill`, `on_lights`, `bounce`.
- **Misurato:** cloud: camminando nel prato non sfarfalla più di oggi (6,8 su 255 con e senza; borgo non misurato), prato più scuro del 4% (rosso da 165 a 156 su 255 dopo la regolazione, prima 149). Di notte le ombre si approfondiscono senza perdere le finestre. Versione leggera, `SkyShade.new(1)`: a occhio uguale. Millisecondi **non misurati**, stima 1,4 ms in QHD; la mappa dei costi ha le righe "con luce del cielo coperta, giri 2" (piena) e "giri 1" (leggera).
- **Limiti:** vede solo ciò che è sullo schermo; il prato perde un poco d'oro; negli interni si fa da parte, perché le stanze hanno già la loro luce e la loro occlusione; provata in Hollow Plains, e in Cedar Deep senza le texture del suolo; non provata con il disegno su filo separato.

### Occlusione letta dalla profondità
- **Che cosa fa:** Tiene il buio sotto gronde, ai piedi dei muri e fra le piante, senza far disegnare due volte i materiali.
- **Stato:** nel porto di prova. Approvata da Valerio il 2/1/2027 (D-134).
- **Dove sta:** `src/rendering/near_shade.gd` e `.glsl`; banco `tools/godot/harbour_shade.tscn`, elenco `tools/misure/misure_occlusione.json`.
- **Costo:** PC, QHD, FSR 2 al 67%, c10c59c44 (con la PR 1069): da 4,9 a 8,1 fps medi in più dell'occlusione del motore; costa da 0,8 a 1,5 fps rispetto a non averne nessuna. Senza la PR 1069 (480ea75bc) il guadagno era da 4,1 a 5,6 fps, a memoria invariata.
- **Fonte:** adattata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/occlusione-leggera-2027-01-02.jpg)
- **Esito in breve:** 4,9-8,1 fps in più sul PC, immagine quasi uguale; approvata
- **Problema:** con l'occlusione del motore accesa il primo passaggio scrive anche le normali: ogni foglia e roccia esegue due volte il suo materiale intero. L'effetto in sé, a qualità media, legge solo 10 punti a metà risoluzione.
- **Come funziona:** lo stesso calcolo del motore (ASSAO, qualità media, metà risoluzione, due sfocature), ma la pendenza di ogni punto si ricava dalla profondità. Il risultato va al motore al posto del suo, come fa [SkyShade](#luce-del-cielo-che-sa-che-cosa-la-copre).
- **Come si usa:** `NearShade.take_over(world_environment)` prende raggio, forza e sfumature dall'ambiente e spegne quella del motore; `give_back` rimette tutto com'era. Non insieme a SkyShade.
- **Misurato:** PC con la PR 1069 (c10c59c44):

  | Vista, fps medi (1% peggiore) | Motore | Leggera |
  | --- | --- | --- |
  | Promontorio, mezzogiorno | 45,9 (43) | 52,1 (48) |
  | Promontorio, tramonto | 41,8 (39) | 46,7 (43) |
  | Pineta, mezzogiorno | 47,6 (44) | 55,7 (51) |
  | Pineta, tramonto | 44,5 (42) | 51,1 (48) |

  Prima, senza la PR 1069 (480ea75bc), fps medi (1% peggiore):

  | Vista | Motore | Leggera | Spenta, con le normali | Spenta |
  | --- | --- | --- | --- | --- |
  | Promontorio, mezzogiorno | 41,3 (38) | 46,3 (43) | 41,7 | 47,2 |
  | Promontorio, tramonto | 38,0 (35) | 42,1 (39) | 38,4 | 42,9 |
  | Pineta, mezzogiorno | 41,3 (39) | 46,9 (44) | 41,6 | 47,7 |
  | Pineta, tramonto | 38,1 (36) | 42,6 (40) | 38,5 | 43,6 |

  Le normali scritte dal motore erano quasi tutto il costo. Nelle 16 foto QHD del PC la luminosità media cambia di 0,04-0,45 su 255; stivali, erba, sassi e piedi dei muri a occhio sono uguali. Cambia di più un gruppo di foglie dietro il tronco della gomena, al promontorio: fino a 26-35 su 255 più chiaro in un riquadro di 40 pixel, perché questa non legge le normali piegate delle chiome. Cloud, scena di prova con FSR 2: differenza media 0,6 su 255 dall'occlusione del motore. Toglie la riga scura che quella del motore lascia sul bordo basso dell'immagine.
- **Limiti:** non vede il rilievo finto delle texture né le normali piegate delle chiome. A risoluzione piena con MSAA nel cloud non si vede nessuna delle due; sul PC anche lì le due immagini sono quasi uguali. Nelle stanze con un ambiente proprio si fa da parte.

### Ombre d'orizzonte
- **Che cosa fa:** Dà alle cose lontane l'ombra di colline e case senza ridisegnarle tutte.
- **Stato:** spenta. Solo Hollow Plains. Si accende se la misura sul PC la conferma.
- **Dove sta:** `src/rendering/horizon_*`; misura `tools/godot/shade_compare.tscn`; [confronti](../../production/qa/evidence/ombre-e-volume/README.md); [ricerche](../ricerche/ombre/README.md). Scheda dalla PR 723.
- **Costo:** Cloud, alle 7: chiamate di disegno delle ombre all'arrivo da 1881 a 399, dall'alto da 782 a 21; triangoli nelle ombre da 1,18 milioni a 395 mila e da 631 a 114 mila. Millisecondi sul PC **non misurati**.
- **Fonte:** adattata.
- **Esito in breve:** ombre lontane con meno disegni; costo non misurato
- **Problema:** oltre l'ombra di Godot gli oggetti sembrano appoggiati sul nulla, e disegnare ombre lontane costa caro.
- **Come funziona:** la terra vista dall'alto diventa una mappa di altezze (suolo, case, chiome con la loro base). Un calcolo sulla scheda segue da ogni punto due raggi, al bordo alto e al bordo basso del sole: fra i due c'è la penombra. Entro 40-51 m resta l'ombra di Godot, oltre subentra la mappa. Si rifà solo quando il sole si sposta, a strisce, e sfuma dalla vecchia alla nuova. Gli shader si modificano in memoria, senza toccare i file.
- **Come si usa:** `-- --horizon-shadows` all'avvio, `true` nella riga di `hollow_plains_world.gd`, oppure `set_enabled(true)` durante il gioco.
- **Limiti:** celle da 1,5 m, quindi vicino alle case le ombre di alberi affiancati possono fondersi; i materiali standard di Godot e le mesa non la ricevono; ombre brune come quelle di oggi, non viola.

### Luce che attraversa i materiali
- **Che cosa fa:** Fa passare la luce attraverso foglie, erba e altri materiali sottili.
- **Stato:** spenta. Chiome e prato sono pronti in `src/`. Ghiaccio, tende, lanterne, pelo e neve sono solo prototipi.
- **Dove sta:** `src/rendering/light_in_matter.gd`, `src/rendering/crown_field.gd`, `src/levels/dressing/meadow_map.gd`, `assets/art/shaders/crown_*` e `meadow_*`, `prototypes/luce-nei-materiali/`, ricerche in `docs/ricerche/luce-nei-materiali/`. Scheda dalla PR 728.
- **Costo:** Memoria: al massimo 66 KB per modello di albero, 2,4 MB per la mappa del prato. Millisecondi e memoria video sul PC **non misurati**.
- **Fonte:** adattata.
- **Immagine:** [prima e dopo](../../production/qa/evidence/luce-nei-materiali/pianure-prima-e-dopo.jpg)
- **Esito in breve:** netta da vicino e a mezzogiorno; costo non misurato
- **Problema:** la luce si ferma alla superficie. Le chiome sono un blocco unico, l'erba è chiara fino alla radice, il ghiaccio brilla anche al buio, tende e lanterne sono cartoni opachi.
- **Come funziona:** per ogni punto quattro numeri dicono quanta materia c'è fra lui e l'aria aperta, in ogni direzione. Dal sole si ricava quanta luce arriva e con che colore, calcolato dalla materia e non scelto a mano (Kubelka-Munk per i fogli sottili, assorbimento per ghiaccio e corpi spessi). Ogni modello di albero porta un piccolo volume; il prato usa una formula e una mappa di dove cresce l'erba, fatta al caricamento.
- **Come si usa:** aggiungere `-- light-in-matter` all'avvio, oppure `LightInMatter.use(true)` prima di caricare una terra. Un albero nuovo si prepara con `tools/art/crown_light/bake_crowns.py`; senza, tiene l'aspetto di oggi. Confronti: `tools/godot/light_in_matter_shots.tscn`.
- **Misurato:** cloud: nelle Pianure la luminosità media resta entro il 2% di oggi di giorno, con masse di foglie in luce e in ombra e steli scuri alla base ([prima e dopo](../../production/qa/evidence/luce-nei-materiali/pianure-prima-e-dopo.jpg)). Chiome: 237 operazioni per punto contro 256, ma 718 per vertice contro 230. Erba: 2236 per punto contro 2185, circa 1620 per vertice contro 1219. Suolo: 7006 contro 6859. Memoria: al massimo 66 KB per modello di albero, 2,4 MB per la mappa del prato. Millisecondi e memoria video sul PC **non misurati**.
- **Limiti:** il guadagno è netto da vicino e a mezzogiorno, piccolo da lontano e sulle querce verdi con il sole dietro. L'erba sfarfalla un po' di più (55-70% in più sui dettagli fini). Di giorno le lampade non illuminano le chiome. Canne, felci e fiori restano come oggi.
- **Scartati per strada:** pelle e capelli di Wren, piume, membrane delle ali: nessun guadagno visibile. Il ghiaccio perde ancora contro oggi al crepuscolo.
- **Provato: Luce in pelle e capelli di Wren, piume e ali:** scartata. nessun guadagno visibile.

### Luce di Cycles nei vertici per i modelli grigi
- **Che cosa fa:** Calcola la luce una volta negli angoli delle superfici, per girare video di prova del porto grigio.
- **Stato:** strumento in uso.
- **Dove sta:** `tools/blender/narrows_porto/interni.py` e `interni.html`. PR 887.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** inventata.
- **Esito in breve:** video di prova con luce vera senza rendere ogni fotogramma
- **Come:** ogni faccia si divide in quadretti di 13 cm, Cycles calcola la luce una volta sola negli angoli, il browser disegna i fotogrammi con Wren animata. Una stanza chiede 1-3 minuti di calcolo, 400 fotogrammi circa 40 secondi.
- **Attenzione:** gli angoli esatti cadono dentro i pezzi vicini e diventano neri. Si leggono su una copia dei quadretti rientrata del 14% e staccata di 4 mm, poi si fa la media fra gli angoli in comune. Le facce girate al contrario restano nere: prima si orientano.
- **Limite:** le ombre hanno la finezza dei quadretti. Serve per decidere spazi e composizione, non per le immagini finali.

### Luce morbida cotta nei modelli
- **Che cosa fa:** Cuoceva nei modelli un'ombra dolce negli incavi.
- **Stato:** scartata.
- **Dove sta:** non unita; confronto in `production/qa/evidence/environments/luce-morbida-2026-12-25.jpg`.
- **Costo:** non misurato.
- **Fonte:** trovata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/environments/luce-morbida-2026-12-25.jpg)
- **Esito in breve:** su paesano e casa la differenza quasi non si vede
- **Perché si era provata:** consigliata dalla ricerca sui video (terzo giro): un'ombra ambiente dolce già nel modello.
- **Come funzionava:** luce del cielo e incavi calcolati in Blender; nella texture per un paesano (`net_mender`), nei colori dei vertici per una casa (`coast_house_pink`), perché le case condividono le texture. Nessuna memoria in più.
- **Perché no:** sul paesano il cambiamento quasi non si vede, e i pezzi sovrapposti (scialle, occhi) uscivano neri e sono rimasti fuori. Sulla casa le pareti sotto il tetto sono un po' più profonde, ma ogni edificio e ogni suo livello di dettaglio andrebbe ricotto, e la PR 720 fa lo stesso lavoro mentre si gioca. Da riprendere solo se la 720 costa troppo.

### Macchie di sole sotto le chiome
- **Che cosa fa:** Disegnava a terra le macchie di sole che filtrano fra le foglie.
- **Stato:** scartata.
- **Dove sta:** codice non unito; lo studio è in [ricerche/ombre](../ricerche/ombre/README.md). Scheda dalla PR 741.
- **Costo:** non misurato.
- **Fonte:** adattata.
- **Esito in breve:** sull'erba fitta diventano puntini
- **Perché si era provata:** l'ombra degli alberi è una macchia piena, senza la luce che filtra.
- **Come funzionava:** immagini tonde del sole disegnate a terra e sull'erba dove la chioma ha un varco.
- **Perché no:** cloud, 25/12/2026: sull'erba fitta diventano puntini, e la vista peggiora rispetto a oggi.

### Ombre che si allargano con la distanza
- **Che cosa fa:** Sfumava le ombre quanto più erano lontane da ciò che le fa.
- **Stato:** scartata.
- **Dove sta:** [scena](../../src/levels/narrows_porto/narrows_porto.gd). PR 889.
- **Costo:** fino a 1,8 ms in più sul PC. Risoluzione da verificare.
- **Fonte:** provata.
- **Come funziona:** Ombre che si allargano con la distanza (`light_angular_distance` 0,5) con sfumatura 2 e filtro massimo.
- **Esito:** Nel cloud sembrava pulita, sulla GTX 1660 Super lascia gradini e puntini, costa fino a 1,8 ms in più e al tramonto fa entrare il sole nelle stanze chiuse. Con angolo 0 e sfumatura 1 le ombre sono pulite; mappa da 8192 non serve. Nei primi piani in movimento fa anche tremare l'ombra dei capelli sul viso (E-267, 29/12).

### Strati di luce salvati senza schermo
- **Che cosa fa:** Salvava la luce delle stanze direttamente da Godot senza schermo.
- **Stato:** scartata.
- **Dove sta:** [scena](../../src/levels/narrows_porto/casa_pescatori.tscn). PR 889.
- **Costo:** non misurato.
- **Fonte:** provata.
- **Come funziona:** Strati di luce salvati da Godot senza schermo come `Texture2DArray`.
- **Esito:** Il disegno finto della modalità senza schermo salva una risorsa vuota: meglio un EXR a strisce con l'importatore `2d_array_texture`.

### Sole che entra in una stanza cotta solo dalle sue aperture
- **Che cosa fa:** Dentro una stanza il sole batte solo dove passa davvero da una porta o da una finestra.
- **Stato:** nel porto di prova. Nelle quattro stanze.
- **Dove sta:** [room_surface.gdshaderinc](../../src/levels/narrows_porto/room_surface.gdshaderinc).
- **Costo:** millisecondi non misurati da soli.
- **Fonte:** inventata.
- **Esito in breve:** niente lame di sole negli angoli chiusi
- **Problema:** le ombre in tempo reale lasciano passare lame di sole nelle fessure degli angoli.
- **Come funziona:** lo shader segue il raggio fino al muro di facciata e guarda se cade in uno dei sei rettangoli delle aperture.

### Candele senza lampade
- **Che cosa fa:** Le candele accese illuminano la stanza senza aggiungere una sola luce in tempo reale.
- **Stato:** nel porto di prova. Nella locanda.
- **Dove sta:** [cuoci_luce.py](../../tools/blender/narrows_porto/cuoci_luce.py), [candle_flames.gd](../../src/levels/narrows_porto/candle_flames.gd).
- **Costo:** nessuna luce in più per nove candele; le fiamme sono un disegno solo. Millisecondi non misurati da soli.
- **Fonte:** inventata.
- **Esito in breve:** nove candele, zero luci in tempo reale
- **Come funziona:** ogni candela vale un ventesimo del fuoco ed è calcolata nello stesso strato di luce; nel gioco resta la goccia di fiamma.

### Riflessi del mare sulle volte
- **Che cosa fa:** La luce del sole rimbalzata dal mare corre sui soffitti delle stanze aperte sull'acqua.
- **Stato:** nel porto di prova. Nella loggia e nella rimessa.
- **Dove sta:** [room_surface.gdshaderinc](../../src/levels/narrows_porto/room_surface.gdshaderinc).
- **Costo:** millisecondi non misurati da soli.
- **Fonte:** adattata.
- **Esito in breve:** una stanza sull'acqua si riconosce dal soffitto
- **Come funziona:** due onde di luce si incrociano, solo dove arriva la luce del sole rimbalzata già calcolata.

### Pulizia della luce calcolata nei punti
- **Che cosa fa:** Toglie puntini e macchie dalla luce calcolata in Blender, senza ricalcolarla.
- **Stato:** strumento in uso. Per le quattro stanze del porto.
- **Dove sta:** [cuoci_luce.py](../../tools/blender/narrows_porto/cuoci_luce.py), [pezzi_veri.py](../../tools/blender/narrows_porto/pezzi_veri.py).
- **Costo:** nessuno nel gioco.
- **Fonte:** adattata.
- **Esito in breve:** pareti pulite senza nuovi calcoli
- **Come funziona:** un punto non supera la terza più chiara delle vicine; sulle pareti lisce segue una media larga che rispetta gli spigoli. Il fondo dei giunti è diviso in quadretti da 30 cm, perché con quattro angoli soli la luce del mare arrivava fin nell'ombra.
- **Provato e scartato:** la mediana, che lasciava chiazze scure.

### Ombre del sole un gradino meno morbide di giorno
- **Che cosa fa:** Di giorno filtra le ombre del sole del porto con meno campioni. Con il sole basso era già così, di notte restano le più morbide.
- **Stato:** nel porto di prova. Scelta da Valerio il 29/12.
- **Dove sta:** `_filter_shadows` in `src/levels/narrows_porto/narrows_porto.gd` (`SHADOW_QUALITY_SOFT_HIGH`); la voce "ombre di giorno morbide come prima" di `tools/godot/harbour_trials.gd` la confronta con quella di prima.
- **Costo:** nessuno in più.
- **Fonte:** inventata (impostazione del motore).
- **Esito in breve:** 1,5-4 ms in meno di giorno, bordi delle ombre un po' più netti
- **Problema:** di giorno il porto usava il filtro più morbido (`SOFT_ULTRA`).
- **Come funziona:** `SOFT_HIGH` di giorno e, come prima, con il sole basso, quindi tra giorno e alba o tramonto non cambia nulla; `SOFT_ULTRA` resta di notte.
- **Come si usa:** niente da fare, è automatico.
- **Misurato:** PC (GTX 1660 Super, 2560 × 1440), da fermo: 1,5-4,0 ms di giorno.
- **Limiti:** in movimento non ancora controllate: il prossimo giro sul PC conta i punti che saltano fra un passo e l'altro.
- **Verdetto:** **Buona con riserva:** PC, QHD, 1,5-4,0 ms in meno di giorno, bordi un po' più netti, scelta da Valerio. Manca il controllo in movimento e Full HD.
### Ombra dei capelli da una forma liscia
- **Che cosa fa:** Toglie il tremolio dell'ombra dei capelli sul viso di Wren nei primi piani.
- **Stato:** in prova. Non è nel gioco; serve solo ai primi piani con ombre fini.
- **Dove sta:** `tools/blender/wren/anima/ombra_capelli.py`. PR 890.
- **Costo:** 9.000 triangoli nelle ombre, al posto delle ciocche. Millisecondi non misurati.
- **Fonte:** pratica comune, script nostro
- **Problema:** le ciocche sono più sottili di un punto della mappa delle ombre: la loro ombra compare e sparisce a ogni passo.
- **Come funziona:** i capelli diventano un volume a cubetti di 6 mm, lisciato e rientrato di 18 mm; le ciocche si vedono ma non fanno ombra, la fa il volume, che segue l'osso della testa. Con un rientro di 6 mm l'ombra sulla tempia era troppo larga.
- **Misurato (29/12, GTX 1660 Super, rientro 6 mm):** variazione fra fotogrammi su tempia e guancia, con testa ferma nell'inquadratura: ciocche 1,61, forma liscia 0,45, nessuna ombra dei capelli 0,23.
- **Con il sole del porto:** 0,22 in tutti e tre i casi. Le ombre coprono 130 m e la prima fascia è larga circa 12 m: l'ombra dei capelli sul viso non si disegna, quindi non trema ma manca. Misurato con quei valori nella scena di prova, non nel porto intero. Rifatto il 29/12 nel porto vero sulla GTX 1660 Super (24 fotogrammi per caso, di profilo a tre quarti): 1,12 con le ciocche, 1,16 con la forma liscia, 1,19 senza ombra, cioè lo stesso valore entro il rumore. In gioco oggi l'ombra dei capelli non trema; la forma liscia serve quando si aggiunge la fascia d'ombra per i primi piani.
