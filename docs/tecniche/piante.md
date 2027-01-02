# Piante

Torna all'[indice di tutte le tecniche](../TECNICHE.md). Come si compila una scheda: [modello](../TECNICHE.md#modello-di-scheda).

### Radure morbide nella semina
- **Che cosa fa:** Apre una radura attorno a un luogo senza cancellare gli alberi vicini.
- **Stato:** in gioco. A Cedar Deep (PR 727).
- **Dove sta:** `src/levels/dressing/scatter_history.gd`; E-161.
- **Costo:** Nessun costo in gioco, si decide in caricamento.
- **Fonte:** inventata
- **Esito in breve:** una polla sta fra le radici di un cedro senza far sparire i cedri attorno
- **Problema:** una radura toglieva ogni cedro gigante entro 10 metri, perché di solito protegge i sentieri dalle radici.
- **Come funziona:** una riga di `trodden` con un quarto valore toglie erba, felci e tronchi caduti che la toccano, ma lascia in piedi gli alberi al bordo.
- **Come si usa:** `[x, z, raggio, 1]` nel layout; vale per le terre con `scatter_base`.
- **Limiti:** sui sentieri non si usa: lì le radici darebbero fastidio.

### Piante del porto: muri, rupe e pini
- **Che cosa fa:** Fa crescere dalle fughe del muro armeria, finocchio marino, felce e muschio, e in cima alle rupi festuca, ginestrone, erica e pini quasi dritti.
- **Stato:** nel porto di prova. Posa intera del 28/12.
- **Dove sta:** `tools/blender/narrows_porto_verde/{foglie_porto,pianta_viva,piante_muro,piante_rupe,angolo_marea}.py`, `src/levels/narrows_porto/riva/shore_plants.gd`. PR 899.
- **Costo:** 8.000 posti disegnati con tre livelli; misura voce per voce in arrivo. Memoria: un foglio da 11 MB, calcolato dalle dimensioni.
- **Fonte:** inventata, guardando foto vere di ogni specie.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/porto-verde-2026-12-28.jpg)
- **Problema:** armeria, finocchio marino, felce e muschio devono nascere dalle fughe vere fra le pietre, non stare incollati al muro, e reggere lo sguardo da 30 cm.
- **Come funziona:** uno script Blender costruisce ogni pianta foglia per foglia (rosette, forche a tre, fogliette a coppie) già in tre livelli: i livelli lontani usano meno foglie, più larghe. Tutte pescano da un solo foglio di foglie e fiori. Un secondo script lancia raggi contro il muro, trova dove la pietra rientra e sceglie le fughe sopra la linea di marea, a gruppi. La lista dei punti è un file di dati letto da `ShorePlants`. Il vento è quello comune del gioco. In cima alla rupe i cespugli sono cupole di rametti incrociati, più basse verso il mare; il pino è un tronco vero con palchi di rami e un ciuffo di aghi a ogni punta.
- **Come si usa:** [come si rifà](../../assets/art/environments/narrows_riva/README.md); si aggiunge un nodo `ShorePlants` con libreria, lista e materiale.
- **Misurato:** da vicino da 800 a 30.000 triangoli a pianta (14.000 il pino grande), nel livello lontano da 54 a 2.300. Un solo foglio da 11 MB per tutte in BC7, calcolati dalle dimensioni. Millisecondi sul PC non misurati.
- **Limiti:** ogni pianta è un disegno a sé: per una rupe intera servirà raggrupparle. Il cambio di livello è netto, con 0,3 m di sovrapposizione.
- **Provato e scartato:** pini con pochi ciuffi piccoli a tre piani (rami nudi contro il cielo: ora più ciuffi lungo ogni ramo, un terzo più grandi e a due piani, con gli stessi triangoli), prato di un solo verde sotto i ciuffi (tappeto liscio: ora paglia, erba bassa, aghi secchi e terra nuda si alternano nello shader), radice in fondo alla fuga (la pietra inghiottiva la pianta: ora sta 1 cm sotto la faccia), cuscini di muschio con le sole tessere stese (parevano sassi lisci: una su tre sta ritta), teste di armeria con i fiori tutti rivolti in fuori (palline di carta), alga rossa con cinque biforcazioni (pareva un pettine: ora quattro, più larghe), ulva a nastri con venature (insalata: ora lamine larghe e lisce), specie sparse a distanze regolari (carta da parati: ora gruppi attorno allo scolo e nelle fughe più fonde), aghi di pino fitti e ritaglio allargato da lontano (palette piene: ora a mazzetti, e oltre i 9 m una stella di pochi raggi larghi, perché gli aghi fini nelle copie ridotte si fondono e il pino pareva una quercia), bordi sfumati (`alpha_to_coverage`) su tutte le piante (il motore smette di disegnare insieme le copie uguali: da 88 a 1.066 chiamate nella rupe di prova; ora solo sulle chiome dei pini, 91), cespugli a cupola (parevano potati: ora la sagoma si rompe in teste diverse, con getti lunghi e fiori solo a gruppi), fuco tagliato tutto alla stessa altezza (una frangia: ora corte e lunghe insieme, pietra nuda in mezzo), petali su tessere piatte da vicino (dischi: ora cinque petali modellati).

### Fiori della scogliera seminati per suolo, vento e umidità
- **Che cosa fa:** Porta armeria, finocchio marino, felce e muschio in tutto il porto, ciascuno dove nascerebbe davvero, al posto di una parte dei ciuffi d'erba ripetuti.
- **Stato:** in gioco dal 2/1/2027, dopo la domanda di Valerio sui fiori tutti uguali.
- **Dove sta:** `tools/blender/narrows_porto_verde/{piante_scogliera,semina_scogliera}.py`, `tools/godot/ground_faces.gd`, nodi `CliffPlants` e `CrackPlants` in `harbour_shore.tscn`, liste `scogliera_terra.tres` e `scogliera_fughe.tres`.
- **Costo:** nessuna texture nuova, 2,7 MB di forme in memoria video. Su dieci viste i triangoli vanno da −11% (vedetta) a +1,6% (muro degli orti); le chiamate di disegno salgono in tutte, da 17 a 185 (cava da 286 a 418, torre da 2.295 a 2.480). Sul PC (a87eca8ee → 39e58098d, QHD, 2/1/2027): di giorno nessuna differenza di fps; al tramonto banchina da 59 a 56 e porta da 47 a 45, per le felci vicine alle lanterne; memoria +2 MB.
- **Fonte:** inventata, guardando foto vere di ogni specie.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/fiori-scogliera-2027-01-02.jpg)
- **Esito in breve:** circa 1.170 piante di quattro specie al posto di 1.228 ciuffi
- **Problema:** quattro specie erano pronte ma crescevano solo nell'angolo di marea; nel resto del porto c'erano soltanto festuca, erica e ginestrone. Le forme del muro, piatte dietro, non stanno in piedi su un prato.
- **Come funziona:** armeria e finocchio hanno altre tre forme, tonde da ogni lato, sullo stesso foglio di foglie. La scena `ground_faces.tscn` esporta le superfici che si vedono; la semina misura per ogni ciuffo quanto è vicino l'orlo o la roccia (suolo sottile) e quanto è esposto al mare, aggiunge macchie irregolari e una preferenza per i posti vicini ai sentieri, poi sostituisce il ciuffo. Nei muri cerca le fughe con i raggi: armeria e finocchio al sole, felce e muschio all'ombra e dove l'acqua cola.
- **Come si usa:** `harbour_plants.tscn` e `ground_faces.tscn`, poi `semina_scogliera.py CARTELLA` una volta sola su liste senza queste piante (comandi in testa al file).
- **Limiti:** percorsi e pareti con appigli restano liberi. Se cambia il terreno si usa `riappoggia.py`; le piante nelle fughe non si riappoggiano, si riseminano.
- **Provato e scartato:** semina decisa solo da suolo e vento (finiva quasi tutta sull'orlo della cava, dove nessuno passa), forme da muro posate sul prato (mezze piante viste da dietro), tre forme e muschio specchiato nelle fughe (più chiamate di disegno senza differenza visibile: ora due forme, mai specchiate).

### Cinque fiori di costa in tre livelli sullo stesso foglio
- **Che cosa fa:** Aggiunge silene marina, vulneraria, camomilla di mare, jasione e ombelico di Venere senza texture né materiali nuovi.
- **Stato:** in gioco dal 2/1/2027 (scelta di Valerio, 00:36 UTC).
- **Dove sta:** `tools/blender/narrows_porto_verde/fiori_porto.py`, `fiori_2027` in `foglie_porto.py`, `assets/art/environments/narrows_riva/fiori_porto.glb`; semina in `semina_composta.py` (parti comuni in `semina_comune.py`), nodi `Flowers` e `Pennyworts` in `harbour_shore.tscn`, liste `fiori_terra.tres` e `fiori_fughe.tres`.
- **Costo:** nessuna texture nuova: petali e foglie stanno nei due spazi che nel foglio erano vuoti. File di 3,2 MB. Triangoli da vicino da 1.400 a 9.900, da 7 m da 160 a 1.480, da 22 m da 38 a 318. Su quindici viste uguali, prima e dopo (1280 × 720, disegno software), i triangoli cambiano fra -1,2% e +2,3% e le chiamate di disegno salgono da 1 a 66. Memoria video: circa 2 MB in più (le forme). Sul PC (GTX 1660 Super, FSR 2 al 67%, mediana di 3 giri): in QHD da -1 a 0 fps in 14 viste, in Full HD da -2 a +1; il promontorio al tramonto in Full HD, ripetuto con 12 misure per versione, dà la stessa media (circa 57,5 fps) e un 1% peggiore tra 49 e 55 con i fiori; un calo a 29 è uscito nella versione senza fiori, quindi non viene da loro e la causa non è nota.
- **Fonte:** inventata, guardando foto vere di ogni specie ([elenco](../ricerche/vegetazione-costiera/README.md)).
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/cinque-fiori-semina-2027-01-02.jpg)
- **Esito in breve:** cinque specie riconoscibili, zero texture in più, 1.085 piante al posto di 840 ciuffi
- **Problema:** nel porto i fiori erano di pochi tipi, e ogni foglio o materiale nuovo costa memoria e chiamate di disegno.
- **Come funziona:** da vicino ogni petalo, calice e campanella è modellato. Le versioni leggere nascono dalle stesse foglie: ne resta una ogni tre, poi una ogni dieci circa, allargata per coprire la stessa area, e il fiore diventa un disegno intero con gli stessi colori. Nei capolini la luce segue la palla e non il singolo fiorellino, così la testa non diventa scura da vicino e chiara da lontano.
- **Dove nascono:** secondo il disegno di [fiori composti dall'alto](#fiori-composti-dallalto-zona-per-zona). La prima semina, una specie per ogni tipo di suolo ma con gruppetti uguali ovunque, è stata scartata: sembrava a caso.
- **Come si usa:** un nodo `ShorePlants` con questa libreria, materiale `foglie_rupe`, distanze 7, 22 e 120 m (9, 20 e 60 nelle fughe). Per riseminare: liste di prima da git, poi `harbour_plants.tscn`, `ground_faces.tscn` e `semina_composta.py CARTELLA`.
- **Misurato (banco di prova nel cloud, punti di uno schermo a 1440 righe, versione vicina contro leggera alla distanza del cambio):** nelle quattro specie da terra i punti coperti cambiano fra -15% e +20%, la tinta media al massimo di 19 su 255.
- **Limiti:** il cambio resta netto, non sfumato: si giudica camminando nel porto. Su un fondo scuro il rovescio delle foglie è quasi nero.
- **Provato e scartato:** ombelico con foglie tutte della stessa luce (all'ombra si fondevano in una macchia verde piatta, come un adesivo: ora la conca è più scura dell'orlo, le foglie contro il muro più scure di quelle davanti, e ogni pianta è girata a modo suo), due forme per specie nella stessa zona (fino a 129 chiamate di disegno in più per vista: ora una forma per specie in ogni parte del porto), jasione sparsa su tutta la cima dei muretti (piante in mezzo a lastre lisce), ombelico sulla rupe curva (la roccia lo inghiotte), lana del calice fino a metà fiore (la vulneraria pareva una margherita grigia), fiorellini della vulneraria aperti a raggiera (margherite: ora scaglie lanose embricate che chiudono il capolino), steli a strisce in croce (se ne vedeva il rovescio, neri: ora tre facce, stessi triangoli), foglia della camomilla con tredici coppie di fili (da vicino una felce piena), silene con i soli getti (buco in mezzo: ora un tappeto di foglie basse).

### Fiori composti dall'alto, zona per zona
- **Che cosa fa:** Distribuisce i fiori del porto secondo un disegno visto dall'alto: un colore per zona, masse fitte, vuoti voluti.
- **Stato:** in gioco dal 2/1/2027, scelta da Valerio (D-143); fps sul PC da misurare.
- **Dove sta:** disegno in `tools/blender/narrows_porto_verde/composizione_fiori.json`, semina in `semina_composta.py`, liste in `src/levels/narrows_porto/riva/` e `zone/`.
- **Costo:** su sette viste uguali, prima e dopo (1280 × 720, disegno software): chiamate di disegno da -1% a -14%, triangoli da -12% a +5% (il massimo al piede dello scivolo). Sul PC (GTX 1660 Super, QHD con FSR 2 al 67%, tre giri alternati, 12 viste) undici cambiano di meno di 1 fps; lo scivolo dal basso al tramonto va da 70,1 a 69,4. Memoria +2 MB.
- **Fonte:** inventata, dall'osservazione di Valerio del 2/1/2027.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/fiori-composizione-mappa-2027-01-02.jpg)
- **Esito in breve:** ogni zona si riconosce dal suo colore, con meno piante di prima
- **Problema:** ogni specie aveva lo stesso numero di gruppetti e la stessa distanza in tutto il porto: tutte ovunque, nessuna dominante.
- **Come funziona:** ogni massa è una linea con una larghezza in ogni punto. I posti si cercano a caso dentro la massa, sul prato, fuori da percorsi, cespugli e cubi delle lanterne; la distanza fra le piante cresce verso il bordo e un rumore lo frastaglia. I ciuffi d'erba coperti lasciano il posto. L'armeria dei prati fuori dalle masse torna festuca.
- **Come si usa:** si cambia il disegno, poi `harbour_plants.tscn`, `ground_faces.tscn` e `semina_composta.py CARTELLA USCITA` partendo dalle liste di 47e99ac3; si copiano in `riva/` e `zone/` le liste di USCITA, e quelle che non ha scritto si lasciano come in 47e99ac3.
- **Limiti:** jasione e silene si leggono solo da vicino; la massa gialla di levante si vede da pochi punti del percorso.
- **Provato e scartato:** masse larghe e rade (belle sulla mappa, invisibili camminando), jasione sul prato alto sopra la cava e sotto la strada (troppo pallida da sei metri), misura media delle piante (vulneraria ora 1,28 volte, jasione 1,15).

### Piante sempre a terra nel porto
- **Che cosa fa:** Trova nel gioco ogni pianta staccata da terra o a sbalzo e la riporta sul terreno, spostandola il meno possibile.
- **Stato:** in gioco dal 1/1/2027, dopo la segnalazione di Valerio del 31/12 (E-296).
- **Dove sta:** `tools/godot/{planted_ground,harbour_plants}.gd`, `tools/blender/narrows_porto_verde/{orlo_a_terra,riappoggia}.py`, prova `tests/integration/levels/test_narrows_plants_grounded.gd`.
- **Costo:** niente durante il gioco; la misura di 10.700 piante dura circa 40 s.
- **Fonte:** inventata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/piante-a-terra-2027-01-01.jpg)
- **Esito in breve:** da oltre 250 piante e 5 alberi in aria a nessuno; due soli ciuffi d'erba tolti
- **Problema:** le liste di posa nascono prima degli scavi e non sanno che il terreno è cambiato.
- **Come funziona:** dalla scena a zone, dai modelli che si vedono e non dai solidi, partono raggi verso il basso dal gambo e da 24 punti del piede di ogni pianta. Chi ha il terreno poco sotto scende; chi è a sbalzo o sopra un vuoto va nel punto di prato più vicino che la regge tutta, fuori da percorsi, sentieri e altri cespugli. L'orlo del prato del promontorio, prima sospeso di mezzo metro, scende sulla roccia negli ultimi 90 cm e si ritira dove la roccia ha una tacca.
- **Come si usa:** dopo ogni cambio di terreno o rocce: `harbour_plants.tscn`, poi `riappoggia.py` (comandi in testa ai file). `vedetta.py` rifà il prato piano: dopo si rilancia `orlo_a_terra.py`.
- **Limiti:** vale per il porto a zone, quello che si gioca; nella scena `narrows_porto.tscn` senza zone gli alberi spostati non combaciano col vecchio terreno. Le piante nate nelle fessure di muri e pareti non si toccano. Gli altri prati alti hanno ancora un orlo staccato dalla roccia (lavoro sui vuoti).

### Mucchio d'alghe degli orti
- **Che cosa fa:** Un cumulo di alghe di spiaggia che si riconosce come concime: nastri di laminaria, ciuffi di fuco, lattuga di mare, una forca piantata dentro.
- **Stato:** nel porto di prova dal 1/1/2027, da far vedere a Valerio.
- **Dove sta:** `tools/blender/narrows_porto_verde/mucchio_alghe.py` (chiamato da `ortaggi.py`), `tools/blender/narrows_porto/zone/forca.py`, `laminaria.tres`.
- **Costo:** 13.020 triangoli da vicino, 2.634 e 594 da lontano; forca 1.050 e 132; 2,7 MB di memoria video in più. Millisecondi sul PC non misurati.
- **Fonte:** inventata, su venti foto vere ([fonti](../../assets/art/environments/narrows_riva/README.md)).
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/alghe-crepe-2027-01-01.jpg)
- **Problema:** il mucchio di prima, opaco e marrone, sembrava un rigonfiamento di terra (screen 153134).
- **Come funziona:** 40 piante, ognuna con quattro-sei nastri a ventaglio, scendono lungo cinque forcate buttate vicine e si stendono per terra; una su tre scavalca la cima. Sopra stanno sette gambi tondi arrotolati, e una scia di nastri caduti va verso le aiuole. Sotto c'è un cuore scuro chiuso, così non si vede attraverso. Il nastro è largo 7-13 cm, liscio e lucido, con l'orlo ondulato; fuco, ulva e alga rossa usano il foglio della riva.
- **Limiti:** nastri stretti con venature o rilievo fitto sembrano paglia o legno; troppi nastri sbiancati, verdi o rossi sembrano una mimetica; una cupola regolare sembra una tenda.

### Alberi pieni del porto: chiome a palchi senza trasparenza
- **Che cosa fa:** Dà al porto alberi dalla chioma piena (corbezzolo, leccio, Hawserwood) che sfarfallano meno dei pini.
- **Stato:** in gioco dal 29/12, accanto a tutti i pini; quali pini togliere lo decide Valerio.
- **Dove sta:** `tools/blender/narrows_porto_verde/{foglie_alberi,alberi_porto,semina_alberi}.py`, `assets/art/environments/narrows_riva/chiome_alberi.gdshaderinc`, `src/levels/narrows_porto/riva/harbour_shore.tscn` (nodi `TrialTrees` e `TrialTufts`).
- **Costo:** circa 54 MB di memoria video, calcolati dalle dimensioni; millisecondi sul PC non misurati.
- **Fonte:** inventata, guardando una tavola generata e foto vere di corbezzolo.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/alberi-nuovi-2026-12-29.jpg)
- **Esito in breve:** nel cloud a 20 m disegnarli costa circa un terzo di un pino e lo sfarfallio con FSR 2 scende di 36-52%
- **Problema:** gli aghi dei pini sono più sottili di un punto: servono bordi sfumati nella passata dei trasparenti, cari, e in movimento sfarfallano lo stesso.
- **Come funziona:** ogni carta porta una fronda di rosette, piena al centro e aperta sull'orlo, tagliata sul contorno del disegno. Il ritaglio è netto: le foglie entrano nella passata di sola profondità e ogni punto si colora una volta. Quasi metà delle carte sta in piedi, così il bordo è fatto di foglie. Sulla pelle esterna, dove c'è aria, nascono centinaia di rametti piccoli (quattro triangoli l'uno, foglie staccate) che puntano ognuno altrove e rompono il contorno. La normale segue la chioma intera più che la singola nuvola, con uno scarto a caso per fronda: se segue la nuvola, ogni ciuffo sembra una palla. Il tronco è una pelle sola: rami e radici si fondono in un campo di distanze, poi si riducono, e le UV seguono il ramo più vicino.
- **Radici nel terreno:** `semina_alberi.py` legge dal prato vero la forma del suolo attorno a ogni posto e la salva in `harbour_trial_feet.tres`; al caricamento `TrialTrees` piega su quella il piede dell'albero (fino a 1,5 m, la chioma non si muove) e ci posa sopra la terra, ammucchiata contro le radici, con lo stesso materiale del prato: ai bordi scende sotto e la giunta non si vede. Le radici serpeggiano, si dividono e finiscono sotto terra. Attorno, foglie cadute e ciuffi d'erba, e i cespugli lasciano libero il tronco. [Prima e dopo](../../production/qa/evidence/narrows-porto/alberi-radici-2026-12-29.jpg).
- **Posti dal 1/1/2027:** la cava aveva tolto il terreno sotto tre alberi: Hawserwood in cima al pendio accanto allo scivolo (56,6; -20,6), corbezzoli sullo stesso pendio (54,8; -8,8 e 53,3; -15,0), leccio fra viottolo e muro degli orti (49,8; -36,0).
- **Chiome che non si toccano:** fra un albero pieno e un pino resta almeno mezzo metro d'aria, misurato sulle foglie (Valerio, 29/12). Chi sposta un albero lo ricontrolla.
- **Rame nel vento:** nell'Hawserwood ogni foglia ha un numero a caso nel canale alfa delle normali; quando l'onda della raffica lo supera, la foglia si gira e diventa rame. Da lontano la fronda prende il rame in proporzione, così il cambio di livello non si vede.
- **Come si usa:** [come si rifà](../../assets/art/environments/narrows_riva/README.md). Livelli a 14, 45 e 700 m; il terzo non ha vento né rilievo; l'ombra di chi è vicino la fa il secondo.
- **Misurato (cloud, scheda video simulata, 960 × 720, un albero alla volta, tolto il campo vuoto):** a 20 m pini 52-60 ms, alberi nuovi 15-20; a 6 m pini 107-128, nuovi 48-90. Valgono solo come confronto. Sfarfallio con la camera che cammina, su 255, a 20 m con FSR 2 al 67%: pini 19,7-20,6, corbezzolo 12,7, leccio 9,9, Hawserwood 11,1; a 70 m pini 16,1-17,0, nuovi 9,3-11,6. Si rifà con `tools/godot/harbour_tree_compare.tscn` e `tools/misure/sfarfallio_alberi.py`.
- **Limiti:** non misurato sul PC. Più triangoli dei pini da vicino (22.200-34.800 contro 11.700-13.300, ombra esclusa). Le misure sopra sono di prima delle radici nuove: circa 1.700 triangoli di legno in più ad albero, più terra, foglie cadute e ciuffi.
- **Provato e scartato:** una rosetta grande per carta (sembrano cavoli), carte tutte stese sulla nuvola (piastre), chiome compatte (grumi, senza rami né cielo), rame a carte intere (macchie, e salto al cambio di livello), bordo fatto solo di carte grandi (da 10-20 m la chioma pareva fatta di pochi blocchi lisci), radici corte uguali per ogni terreno (sull'orlo restavano sospese come tentacoli).

### Aggiungere un luogo senza spostare il bosco
- **Che cosa fa:** Aggiunge un sentiero o un oggetto senza rimescolare il bosco già approvato.
- **Stato:** in gioco. A Cedar Deep (`luoghi.json`).
- **Dove sta:** `src/levels/dressing/scatter_history.gd`, `src/levels/cedar_deep/cedar_outposts.gd`. Scheda dalla PR 886.
- **Costo:** Nessun costo in gioco, si decide in caricamento.
- **Fonte:** inventata
- **Esito in breve:** un sentiero o un oggetto nuovo non rimescola gli alberi già approvati
- **Problema:** ogni sentiero o oggetto nuovo cambia il sorteggio, e tutto il bosco già approvato si rimescola.
- **Come funziona:** il file del luogo porta con sé `scatter_base`: l'elenco di ciò che è arrivato dopo. La semina fa il sorteggio di sempre, poi toglie solo ciò che cade sui posti nuovi.
- **Come si usa:** voci `trodden_later`, `objects_later`, `pois_later`, `paths_later`, `remade` in un file di `data/outposts/`; `CedarOutposts` le unisce a quelle della terra.
- **Limiti:** per ora solo Cedar Deep unisce gli avamposti così.

### Erba: meno lavoro per ciò che non si vede
- **Che cosa fa:** Non disegna i ciuffi d'erba che nessuno può vedere.
- **Stato:** in gioco.
- **Dove sta:** `assets/art/shaders/storybook_grass.gdshader`, `src/levels/dressing/grass_ring.gd`.
- **Costo:** Ciuffi saltati: 0,05% di punti diversi nell'immagine, millisecondi non misurati (PR 560).
- **Fonte:** adattata.
- **Esito in breve:** immagine quasi uguale; millisecondi non misurati
- **Problema:** l'erba pesa molto, anche per i ciuffi fuori dalla dissolvenza e per i fili lontani più sottili di un punto dello schermo.
- **Come funziona:** i ciuffi fuori dalle distanze non calcolano colori, vento e onde (tutte le terre). Nelle Pianure, fra 20 e 32 m, una parte dei fili si corica; le spighe restano.
- **Come si usa:** la seconda parte si regola con `thin_share` e `thin_over` (0 la spegne).
- **Misurato:** ciuffi saltati: 0,05% di punti diversi nell'immagine, millisecondi non misurati (PR 560). Fili coricati: nessuna misura annotata.
- **Limiti:** il guadagno in millisecondi non è noto.
- **Verdetto:** **Non ancora giudicabile:** immagine quasi uguale (0,05% di punti diversi), millisecondi mai misurati.

### Cortecce con rilievo inciso nel tronco
- **Che cosa fa:** Incide le scanalature della corteccia nella forma del tronco, non solo nel disegno.
- **Stato:** in gioco. Su tutti gli alberi di `trees/` e su alberi, ceppi, tronchi caduti e rampicanti dei kit dei villaggi (circa 50 pezzi): `bark_limbs.py` raccoglie i tubi di legno dalle funzioni già scritte, scarta la loro superficie e li ricostruisce con corteccia e innesti, senza toccare chiome e collisioni.
- **Dove sta:** `tools/art/bark/`, `tools/blender/trees/bark_relief.py`, `storybook_bark.gdshader`, `docs/ricerche/cortecce/`. Scheda dalla PR 782.
- **Costo:** non misurato.
- **Fonte:** adattata
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/cortecce/27-cortecce.jpg)
- **Esito in breve:** tutti gli alberi di `trees/` rifatti, 34 ricette, 30 cortecce nel gioco; millisecondi non misurati
- **Problema:** cortecce piatte a linee ondulate, tronchi lisci come tubi, muschio a macchie verdi.
- **Come funziona:** uno script costruisce in metri placche, strisce o pelli, e usa scansioni libere solo come grana. La stessa altezza sposta la superficie del tronco; Blender poi mette i triangoli dove ci sono gli spigoli. Il muschio è fatto di cuscini che partono dai solchi. Dove un ramo nasce dal tronco, le due superfici diventano una pelle sola (minimo morbido delle distanze), con la stessa luce: niente taglio netto. Brina e sale si posano sul lato del vento; la stessa forma cambia colore da una terra all'altra.
- **Come si usa:** [tools/art/bark/README.md](../../tools/art/bark/README.md); quale corteccia per quale terra in [design/art/cortecce-per-terra.md](../../design/art/cortecce-per-terra.md).
- **Misurato (cloud, 25/12/2026):** corteccia del primo livello dei tronchi da 5.000-17.200 a 9.700-44.900 triangoli; ceppi, tronchi caduti e radici da 400-1.900 a 6.600-10.100; gli altri livelli non crescono. Calcolati: 22 MB di memoria video per corteccia grande (2048×4096), 5,6 MB per quelle da 1024×2048, 1,4 MB per il muschio comune. Millisecondi sul PC non misurati.
- **Limiti:** il rilievo vero c'è solo sul tronco e solo entro 28 metri; i rami hanno la sola texture. Gli export non portano tangenti: le calcola Godot all'importazione (`meshes/ensure_tangents`).
- **Nel kit dei villaggi:** `tools/blender/village_kit/bark_limbs.py` raccoglie fusto, rami e radici mentre il pezzo si costruisce e li rifà con gli stessi tubi, senza toccare i sorteggi: chiome e collisioni restano uguali. `KitLibrary` riconosce la superficie `M_HP_Bark_<nome>`. `twist` fa girare la fibra del legno attorno al fusto. Il fusto scende 45 cm sotto terra, altrimenti su un pendio si vede il fondo aperto.
- **Colore e luce:** una corteccia giusta da sola può diventare arancio sotto una luce calda. `weathering` nel suo `look` toglie rosso senza rifare la texture (cedri giganti di Cedar Deep, ciliegi e gelsi di Eight Vales).

### Chiome a rametti dal bordo ritagliato
- **Che cosa fa:** Riempie le chiome con rametti veri, senza buchi né cupole di carta.
- **Stato:** in gioco. In 53 piante di `environments/trees`, nell'albero spinoso delle Pianure e in 5 alberi dei villaggi (ciliegi, frutteto, gelso, pino della costa).
- **Dove sta:** Scheda dalla PR 858.
- **Costo:** Triangoli di foglie del modello vicino da -10% a +60% secondo la pianta. Una texture in più (`tree_vale_garden_leaves.png`, 2048, BC7): circa 5,6 MB di memoria video, dove ci sono quegli alberi. Millisecondi sul PC non misurati.
- **Fonte:** inventata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/chiome-piene/querce-cespugli-ontani.jpg)
- **Esito in breve:** chiome piene senza buchi né legno nudo, rametti veri al posto delle cupole di carta; millisecondi non misurati sul PC
- **Problema:** le chiome erano rade, con i rami nudi in vista, carte viste di taglio come righe e, nei villaggi, cupole lisce con foglietti quadrati.
- **Come funziona:** ogni carta porta un rametto dipinto ed è tagliata sul contorno del disegno, quindi non si paga il vuoto trasparente. I rametti stanno sui fianchi dei rami, sotto il legno e attorno al fusto; carte scure al centro chiudono i buchi e fanno profondità. Le carte ruotano verso chi guarda da terra e sono arcuate: di taglio non diventano righe. Per posto e numero si sceglie ogni volta il rametto più lontano da quelli già messi. Nei cedri alti i rami si raccolgono a piani, con ombra alla base di ogni piano.
- **Come si usa:** `make_tree.py`, `make_conifer.py` (con `conifer_sprays.py`), le terre in `tools/blender/flora/` (con `lush_wetwood.py`, `lush_openland.py`, `lush_northcoast.py`). Per un pezzo del kit: `spray_crown.py`, materiale `M_HP_Leaves_<atlante>`; `kit_library.gd` gli mette le foglie del gioco (vento, luce attraverso). Poi i modelli lontani: `relevel.py` per le piante basse, `respray.py` per gli alberi del kit.
- **Controlli:** `tools/godot/foliage_stage.tscn` fotografa molte piante in un giro solo, con la luce della loro terra. `pop_check.py` legge ora l'atlante dei rametti.
- **Misurato:** cloud, a parità di tronco. Triangoli di foglie del modello vicino da -10% a +60% secondo la pianta. Una texture in più (`tree_vale_garden_leaves.png`, 2048, BC7): circa 5,6 MB di memoria video, dove ci sono quegli alberi. Millisecondi sul PC non misurati.
- **Scartate per strada:** rametti piatti stesi sopra il ramo (spariscono di taglio), ventagli di carte, carte tangenti alla cupola, foglie di geometria piegata (sembrano carta), aghi troppo fitti (si fondono in una foglia), code del glicine tutte larghe uguali, scelta a caso delle carte per i livelli lontani.
- **Limiti:** nei due ciliegi le cime al sole tendono al pesca, colore dello shader delle foglie. Restano da rifare `mountain_mound_shrub`, `mountain_cloud_shrub`, `mountain_blossom_tree`, `hold_arch_garden_hedge`.
- **Prove:** `production/qa/evidence/chiome-piene/`, prima a sinistra e dopo a destra.

### Toni di luce, ombra e singola foglia nelle chiome
- **Che cosa fa:** Dà a ogni foglia un tono un po' diverso, fra luce e ombra.
- **Stato:** in gioco. (PR in attesa della misura sul PC).
- **Dove sta:** `assets/art/shaders/leaf_tones.gdshaderinc`, letto da `storybook_leaves` e `crown_leaves`. Scheda dalla PR 862.
- **Costo:** solo calcoli, nessuna lettura di texture, triangolo o MB in più. La prima versione leggeva anche l'immagine sfocata: stesso aspetto, ma sul PC p99 da 19,6 a 26,0 e 21,9 ms nel villaggio di Cedar Deep (27/12), quindi scartata.
- **Fonte:** inventata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/foglie-luce-ombra/dentro-le-terre.jpg)
- **Esito in breve:** chiome non più di un solo verde, coste e tessuto leggibili da vicino; millisecondi da misurare sul PC
- **Problema:** le chiome si leggevano come un blocco di un solo verde e le foglie come sagome colorate (richiesta di Valerio, 26/12/2026).
- **Come funziona:** tre passaggi nello shader delle foglie: macchie larghe calde e fredde calcolate dal punto del mondo, quindi uguali in tutti i livelli di dettaglio e nei blocchi lontani; parti rivolte in basso fredde e scure, cime calde e chiare, con le parti fredde che prendono anche un poco dell'azzurro dell'aria (una tinta da sola può soltanto scurire un verde puro); ogni foglia confrontata con la luminosità tipica del suo atlante (`LEAF_MID`), così coste e bordi risaltano da vicino e svaniscono da soli lontano. Negli atlanti ogni foglia ha un tono suo, tessuto, coste doppie (scura e chiara) e qualche bordo ingiallito.
- **Come si usa:** da sola, su ogni albero di `TreeLibrary`. Regole in `LEAF_LOOK`: `patch_variation`, `patch_waves`, `mass_depth`, `air_amount`, `leaf_relief`. Atlanti: `tree_textures.py`, `conifer_sprays.py`, `own_tone` in `tools/blender/flora/atlas.py`.
- **Limiti:** gli aghi hanno rilievo basso (0,3) o diventano strisce; petali e frutti stanno negli stessi atlanti e tengono toni più tenui. Il tono di ogni foglia viene dal suo posto: sagome e modelli lontani restano identici.
- **Immagini:** `production/qa/evidence/foglie-luce-ombra/`.

### Piante nelle fughe del muro
- **Che cosa fa:** Fa nascere armeria, finocchio marino, felci e muschio dalle fughe vere del muro.
- **Stato:** nel porto di prova. Nell'angolo campione del porto dei Narrows.
- **Dove sta:** `tools/blender/narrows_porto_verde/{foglie_porto,piante_muro,angolo_marea}.py`, `src/levels/narrows_porto/riva/shore_plants.gd`. PR 899.
- **Costo:** Da vicino da 700 a 17.600 triangoli a pianta, da 18 m in poi fra 54 e 1.840. Texture 11 MB in BC7, calcolati dalle dimensioni. Millisecondi sul PC non misurati.
- **Fonte:** inventata, guardando foto vere di ogni specie.
- **Problema:** armeria, finocchio marino, felce e muschio devono nascere dalle fughe vere fra le pietre, non stare incollati al muro, e reggere lo sguardo da 30 cm.
- **Come funziona:** uno script Blender costruisce ogni pianta foglia per foglia (rosette, forche a tre, fogliette a coppie) già in tre livelli: i livelli lontani usano meno foglie, più larghe. Tutte pescano da un solo foglio di foglie e fiori. Un secondo script lancia raggi contro il muro, trova dove la pietra rientra e sceglie le fughe sopra la linea di marea, a gruppi. La lista dei punti è un file di dati letto da `ShorePlants`. Il vento è quello comune del gioco.
- **Come si usa:** [come si rifà](../../assets/art/environments/narrows_riva/README.md); si aggiunge un nodo `ShorePlants` con libreria, lista e materiale.
- **Limiti:** ogni pianta è un disegno a sé: per una rupe intera servirà raggrupparle. Il cambio di livello è netto, con 0,3 m di sovrapposizione.
- **Provato e scartato:** radice in fondo alla fuga (la pietra inghiottiva la pianta: ora sta 1 cm sotto la faccia), cuscini di muschio con le sole tessere stese (parevano sassi lisci: una su tre sta ritta), teste di armeria con i fiori tutti rivolti in fuori (palline di carta), alga rossa con cinque biforcazioni (pareva un pettine: ora quattro, più larghe).

### Prato più fermo e micro-ombre a terra
- **Che cosa fa:** Riduce il tremolio del prato e aggiunge piccole ombre fra i fili.
- **Stato:** in prova. Sul ramo [`claude/project-thread-kemd8m`](https://github.com/Vale-P-95/GameStudio/tree/claude/project-thread-kemd8m), spente.
- **Dove sta:** Scheda dalla PR 760.
- **Costo:** non misurato.
- **Fonte:** adattata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/ombre-e-volume/prato-piu-fermo.jpg)
- **Esito in breve:** prato migliorato; micro-ombre mai avviate
- **Problema:** il prato a ciuffi sfarfalla camminando; sassi, assi e stivali non fanno ombra dove toccano terra.
- **Come funziona:** valori nuovi per il prato a ciuffi; per le micro-ombre, quelle di contatto limitate a suolo e oggetti solidi, così l'erba non sfarfalla.
- **Misurato:** cloud: differenza fra fotogrammi +5% rispetto a oggi, contro +14% prima dei valori nuovi. Micro-ombre **mai avviate**.
- **Limiti:** le micro-ombre si scartano se la differenza non si vede a colpo d'occhio.

### Terreno che sente chi passa
- **Che cosa fa:** L'erba si piega dove passa Wren o una creatura e poi si rialza.
- **Stato:** spenta. (`grass_feels_steps` è falso).
- **Dove sta:** `src/rendering/touch_field.gd`, `touch_field.glsl`, `meadow_steps.gd` (PR 647); E-103.
- **Costo:** Memoria prevista meno di 1 MB. Tempo sulla scheda **non ancora misurato** sul PC (la stima è sotto 0,2 ms).
- **Fonte:** adattata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/tecniche-rendering/erba-che-sente-chi-passa.jpg)
- **Esito in breve:** manca la prova in uno scontro vero
- **Problema:** Wren e le creature attraversano l'erba senza toccarla.
- **Come funziona:** una griglia di 40 m attorno alla camera, calcolata sulla scheda grafica. Dove passa un corpo l'erba si corica, resta calpestata, si rialza in una decina di secondi. I colpi d'ala la scuotono.
- **Come si usa:** `grass_feels_steps` sulla terra. Filmato e tempi: `tools/godot/touch_field_film.tscn`.
- **Limiti:** non provata in uno scontro vero; fino a 16 corpi e 8 raffiche insieme.

### Foglie disegnate come solide
- **Che cosa fa:** Disegna le foglie come oggetti pieni, per non colorare più volte lo stesso punto.
- **Stato:** spenta. Da misurare sul PC. Nel gioco non è acceso.
- **Dove sta:** `tools/godot/gpu_cost_map.gd`; gli shader sono `storybook_leaves.gdshader` e `crown_leaves.gdshader`. Scheda dalla PR 888.
- **Costo:** Cloud, soli cedri del villaggio, 1080p con bordi 4x: tempo del disegno software da 636-800 a 595-600 ms.
- **Fonte:** inventata.
- **Esito in breve:** meno colori ripetuti sulle chiome
- **Problema:** `alpha_to_coverage` con `ALPHA_ANTIALIASING_EDGE` fa passare tutte le chiome nella passata dei trasparenti di Godot, in ordine dal fondo: i bordi delle foglie si colorano più volte nello stesso punto. Nel villaggio di Cedar Deep quella passata vale 4,67 ms in QHD, ma quanta parte siano le foglie non è ancora misurato.
- **Come funziona:** senza bordo sfumato, solo con `ALPHA_SCISSOR_THRESHOLD`, le foglie si disegnano fra gli oggetti solidi. Le carte sono già tagliate sul contorno del disegno, quindi il bordo lo ammorbidisce l'MSAA.
- **Come si usa:** la mappa dei costi misura le varianti "foglie con bordo netto" e "senza foglie, ombre tenute".
- **Misurato:** cloud, soli cedri del villaggio, 1080p con bordi 4x: tempo del disegno software da 636-800 a 595-600 ms. Contro un'immagine a pixel doppi per lato, l'errore medio su 255 va da 2,55 a 2,69 e lo sfarfallio con la camera in movimento da 1,95 a 2,01.
- **Limiti:** la scheda software non sa fare i bordi 2x del gioco; provati solo gli alberi di Cedar Deep, non le piante delle altre terre.

### Ciuffi e conche nel prato
- **Che cosa fa:** Fa crescere il prato a ciuffi e conche, con luci e ombre fra i ciuffi.
- **Stato:** spenta. Solo Hollow Plains. Scelta da Valerio il 25/12/2026: si accende dopo la misura in QHD. **Alternativa** alla parte prato di "Luce che attraversa i materiali": se quella è accesa, questa non parte.
- **Dove sta:** `src/rendering/meadow_shade*`; prova in movimento `tools/godot/meadow_walk_check.tscn`; [confronti](../../production/qa/evidence/ombre-e-volume/README.md). Scheda dalla PR 741.
- **Costo:** Millisecondi sul PC **non misurati**: i fili più larghi coprono più punti, quindi la misura va rifatta con questa versione.
- **Fonte:** adattata.
- **Esito in breve:** scelta da Valerio; si accende dopo la misura in QHD
- **Problema:** l'erba è un tappeto alto uguale, con la stessa luce alla radice e in punta.
- **Come funziona:** un solo campo di altezze attorno a chi guarda decide quanto cresce ogni ciuffo e ferma il sole lungo il suo raggio. La luce non viene tolta ma spostata: misurata contro la media di pochi metri attorno, va sulle cime e lascia viola le conche. Vicino a strade e case l'erba tiene l'altezza di oggi.
- **Come si usa:** `-- --meadow-shade`, `true` nella riga di `hollow_plains_world.gd`, oppure `set_enabled(true)`. Manopole: `shape`, `turn`, `splay`, `violet`, `ground_shade`.
- **Contro lo sfarfallio (dal metodo di [Ghost of Tsushima](https://www.youtube.com/watch?v=Ibe1JBF5i5Y), minuto 14):** ogni filo porta scritta la propria larghezza e si allarga quando è di taglio o più sottile di 1,5 punti dello schermo (`ms_pixel`, `ms_side`); i fili di un ciuffo prendono una luce sola; spighe e fili lontani vanno verso il colore del ciuffo (`ms_ears`, `ms_far`).
- **Misurato:** cloud, camminando a passi di 6 cm: differenza fra un fotogramma e l'altro 14,2 su 255 contro 15,6 di oggi (-9%; in lontananza -12%) con i bordi lisci 4x, 20,8 contro 22,3 (-7%) senza bordi lisci e con il vento. La prima versione era sopra oggi del 12%. Prato più chiaro del 3-4% a 720p. Quando la mappa si sposta con chi cammina, entro 25 m la luce non cambia affatto e la sua media al massimo dello 0,3%: nessun salto. Millisecondi sul PC **non misurati**: i fili più larghi coprono più punti, quindi la misura va rifatta con questa versione.
- **Limiti:** a mezzogiorno si vede poco; in campo aperto l'erba più alta può coprire oggetti piccoli e creature.

### Chiome come volumi
- **Che cosa fa:** Tratta la chioma come una massa piena, più scura all'interno.
- **Stato:** spenta. Solo Hollow Plains. Scelta da Valerio il 25/12/2026: si accende dopo la misura in QHD. **Alternativa** alla parte chiome di "Luce che attraversa i materiali": se quella è accesa, questa non trova foglie da vestire.
- **Dove sta:** `src/rendering/canopy_*`; [confronti](../../production/qa/evidence/ombre-e-volume/README.md). Scheda dalla PR 741.
- **Costo:** Cloud: accensione 0,67 s, circa 0,4 MB più la copia delle mesh. Millisecondi sul PC **non misurati**.
- **Fonte:** adattata.
- **Esito in breve:** scelta da Valerio; si accende dopo la misura in QHD
- **Problema:** le chiome sono un blocco di un solo verde.
- **Come funziona:** per ogni foglia si calcola una volta quante foglie ha attorno in sei direzioni, e il numero sta in otto byte del vertice. Il sole si spegne attraversandole: lato chiaro, lato freddo, solchi scuri. Vale per tutti i livelli di dettaglio e non legge texture in più. Il calcolo si fa all'accensione, quindi un albero nuovo non va preparato.
- **Come si usa:** `-- --canopy-volume`, `true` nella riga di `hollow_plains_world.gd`, oppure `set_enabled(true)`. Manopola: `density`.
- **Limiti:** veste solo gli alberi presenti all'accensione; al tramonto il lato in ombra è quasi una tinta sola.

### Masse di piante nel modello grigio
- **Che cosa fa:** Decide posti e quantità delle piante con forme semplici, prima di modellarle.
- **Stato:** strumento in uso.
- **Dove sta:** `tools/blender/narrows_porto_verde/verde.py`. Scheda dalla PR 896.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** inventata.
- **Come funziona:** Masse di piante nel modello grigio, prima di modellare.
- **Esito:** Posti, quantità e vento si decidono con un video, e un controllo conta le piante finite sui passaggi.

### Corteccia da immagine generata o da scansione pura
- **Che cosa fa:** Usava come corteccia una sola immagine, senza altezza vera.
- **Stato:** scartata.
- **Dove sta:** [prove](../ricerche/cortecce/README.md). Scheda dalla PR 782.
- **Costo:** non misurato.
- **Fonte:** adattata.
- **Come funziona:** Corteccia da immagine generata o da scansione pura.
- **Esito:** Luce dipinta, niente altezza vera, giunte e bande visibili.

### Pini sfumati senza colorare il nascosto
- **Che cosa fa:** Tiene i bordi sfumati delle chiome dei pini senza colorare le foglie coperte da altre foglie.
- **Stato:** nel porto di prova.
- **Dove sta:** `assets/art/environments/narrows_riva/chiome_porto.gdshader`; la voce "pini che colorano anche il nascosto" di `tools/godot/harbour_trials.gd` la confronta con la versione di prima.
- **Costo:** nessuno in più.
- **Fonte:** inventata, dopo aver letto il codice di Godot 4.7.2 (`scene_shader_forward_clustered`).
- **Esito in breve:** immagine uguale nel cloud; sul PC fino a 5,6 ms in meno
- **Problema:** i bordi sfumati mettono le chiome nella passata dei trasparenti, dove `depth_draw_always` faceva scrivere la profondità a ogni foglia. Sul PC costavano 6-10 ms in due viste (29/12).
- **Come funziona:** Godot disegna già prima la sola profondità della parte piena degli aghi. Con `depth_draw_opaque` la passata dei colori la legge senza riscriverla, e la scheda può scartare le foglie nascoste prima di colorarle.
- **Come si usa:** `render_mode cull_disabled, depth_draw_opaque, alpha_to_coverage;`
- **Misurato:** cloud (Compatibility, 960 × 540, soli pini, bordi 2x): cambia lo 0,08% dei punti oltre 8 livelli su 255, punti isolati sui bordi (controllo: 0); sfarfallio con la camera in movimento uguale (19,39 contro 19,40 e 13,84 contro 13,84 su 255).
- **Misurato sul PC (29/12, GTX 1660 Super, QHD, 18 viste):** 0,84 ms in media e fino a 5,57 in meno; cambiano punti isolati in 4 viste ([dati](../ricerche/alleggerimento/dati/giro-2026-12-29-pomeriggio.md)).
- **Limiti:** nella frangia di due aghi sovrapposti vince l'ultimo disegnato e non il più vicino. La prova delle immagini e dello sfarfallio non è stata fatta con Forward+.
- **Verdetto:** **Buona:** PC, QHD, 0,84 ms in meno in media e fino a 5,57, con punti isolati diversi in 4 viste su 18. Full HD non misurato.

### Pini a bordo netto con FSR 2
- **Che cosa fa:** Quando FSR 2 ricostruisce l'immagine, gli aghi dei pini si ritagliano netti come le altre foglie ed escono dai trasparenti.
- **Stato:** nel porto di prova.
- **Dove sta:** `assets/art/environments/narrows_riva/{aghi_netti,aghi_netti_fermi}.gdshader`, `foglie_porto.gdshaderinc`; li sceglie `ShorePlants.sharp_needles` in `shore_plants.gd`.
- **Costo:** nessuno. Fa guadagnare 4,0-4,6 fps in pineta e 1,2-1,4 al promontorio (PC, QHD, FSR 2 al 67%, 2/1/2027).
- **Fonte:** inventata, dopo aver letto il codice di Godot 4.7.2.
- **Esito in breve:** 4-4,6 fps in più in pineta; il pino resta l'albero più pesante
- **Problema:** i bordi sfumati servono all'antialias MSAA. Con FSR 2 il gioco lo spegne, ma i pini restavano fra i trasparenti: si coloravano più volte, FSR 2 non conosceva il loro movimento e la chioma usciva seghettata.
- **Come funziona:** `ShorePlants` guarda come si ricostruisce l'immagine e cambia lo shader del materiale. Senza FSR 2 tornano i bordi sfumati.
- **Il tono:** fra gli opachi la chioma riceve anche l'occlusione calcolata sullo schermo, che la scuriva quasi della metà. Lo shader scrive la luce da sé e schiarisce cielo (`cielo`) e sole (`sole`) fino al tono di prima, misurato sulle immagini della pineta. Se cambia l'occlusione del porto, i due numeri si rifanno.
- **Misurato (cloud, scheda simulata, 960 × 720, FSR 2 al 67%, 20 m, un albero alla volta):** campo vuoto 80 ms, pino sfumato 852, pino netto 99, leccio 81, corbezzolo 74, Hawserwood 81. Valgono solo come confronto: tolto il campo vuoto, il pino netto costa ancora 19 ms e gli altri alberi circa 1. Sfarfallio camminando, su 255: pino 20,1 → 18,9, leccio 13,1.
- **Limiti:** la chioma è simile, non identica: bordi più puliti e ombre interne un poco più morbide. Quando passa una nuvola il pino ora scurisce con il terreno e con gli altri alberi (fino a un terzo): prima restava acceso, perché `cloud_shadows.gd` stende l'ombra prima dei trasparenti.
- **Verdetto:** **Buona:** PC, QHD, FSR 2 al 67%, 2/1/2027: pineta +4,0 fps di giorno e +4,6 al tramonto, promontorio +1,2 e +1,4. Togliendo del tutto i pini se ne guadagnerebbero ancora 8-10 in pineta.

### Foglie ritagliate sulla forma
- **Che cosa fa:** Le carte che portano le foglie delle piante basse seguono la forma della foglia, così la scheda disegna meno punti trasparenti.
- **Stato:** nel porto di prova.
- **Dove sta:** `src/levels/narrows_porto/riva/leaf_trim.gd`, `leaf_import.gd`, `leaf_outlines.json`; contorni da `tools/art/leaf_outlines.py`. PR 955.
- **Costo:** 0,26 ms in meno di media in QHD e 0,05 in Full HD; sulla rupe A 1,00 e 0,47 di giorno, 0,90 e 0,29 al tramonto (GTX 1660 Super, 29/12/2026).
- **Fonte:** adattata (ritaglio delle carte di vegetazione, pratica comune).
- **Esito in breve:** guadagno sulla rupe, differenza che a occhio non si vede
- **Problema:** gran parte di ogni carta è vuota, ma la scheda la controlla lo stesso, più volte dove le piante si coprono.
- **Come funziona:** all'importazione della libreria ogni carta diventa un poligono attorno al contorno della sua foglia.
- **Misurato:** a vento fermo sulla rupe A cambiano 21.735 punti su 3,7 milioni (0,6%), sparsi; il colore medio resta uguale.
- **Limiti:** l'immagine non è identica punto per punto.
- **Provato e scartato:** lo stesso sugli aghi dei pini: 0,06 ms in QHD e 0,02 in Full HD, troppo poco.
- **Verdetto:** **Buona:** sulla rupe A di giorno 1,00 ms in meno in QHD e 0,47 in Full HD (media 0,26 e 0,05); cambia lo 0,6% dei punti, non si vede a occhio.
