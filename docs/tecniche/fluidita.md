# Fluidità e memoria

Torna all'[indice di tutte le tecniche](../TECNICHE.md). Come si compila una scheda: [modello](../TECNICHE.md#modello-di-scheda).

### Dissolvenza in lontananza
- **Che cosa fa:** Le cose lontane appaiono e spariscono sfumando, invece di comparire a blocchi.
- **Stato:** in gioco.
- **Dove sta:** `src/levels/dressing/draw_distance.gd`; test `tests/unit/levels/test_draw_distance.gd`.
- **Costo:** PC: fotogrammi oltre 20 ms da 26-39 a 1-2 a Stillmere e da 30-37 a 4-6 nelle Pianure, insieme al limite sulla creazione dell'erba (PR 462). Risoluzione da verificare.
- **Fonte:** adattata.
- **Esito in breve:** niente più comparse a blocchi
- **Problema:** erba, rocce, cespugli, fiumi e pareti comparivano o sparivano a blocchi (E-62, E-70, E-71).
- **Come funziona:** Godot nasconde un gruppo di oggetti tutto insieme, misurando dal suo centro. `DrawDistance` tiene in vita il gruppo più a lungo e fa ritirare ogni cosa per conto suo, rimpicciolendola nello shader o sfumandola a puntini. I pezzi grandi restano finché il loro bordo più vicino è lontano abbastanza.
- **Come si usa:** agisce da sola. Per shader e oggetti nuovi valgono le regole di [tech/pop-in.md](../tech/pop-in.md).
- **Misurato:** PC: fotogrammi oltre 20 ms da 26-39 a 1-2 a Stillmere e da 30-37 a 4-6 nelle Pianure, insieme al limite sulla creazione dell'erba (PR 462). Bambù che sfuma fra 90 e 109 m; comparse nel Floe da 185 a 8 punti dello schermo (PR 561).
- **Limiti:** uno shader nuovo che non include `far_fade.gdshaderinc` torna a far comparire le cose di colpo.
- **Verdetto:** **Buona.** Sul PC i fotogrammi oltre 20 ms scendono da 26-39 a 1-2 a Stillmere e da 30-37 a 4-6 nelle Pianure, insieme al limite sulla creazione dell'erba: il merito delle due cose non è separato. Fps medi e risoluzione non annotati.

### Stesso punto di misura per i livelli di dettaglio
- **Che cosa fa:** Tutti i pezzi di una casa cambiano versione alla stessa distanza, così nessuno sparisce correndo.
- **Stato:** in gioco.
- **Dove sta:** `src/levels/dressing/lod_bounds.gd`.
- **Costo:** non misurato.
- **Fonte:** inventata.
- **Esito in breve:** le case non spariscono correndo
- **Problema:** correndo verso una casa, per un istante non si disegnava (E-73).
- **Come funziona:** un oggetto ha più versioni, dettagliata da vicino e semplice da lontano. Ognuna misurava la distanza dal proprio centro. Ora hanno tutte lo stesso riquadro.
- **Come si usa:** `LodBounds.share(radice, parti)` quando si costruiscono i livelli.
- **Misurato:** 55 pezzi su 82 avevano centri diversi di oltre 2 cm (PR 486).
- **Limiti:** vale solo per chi lo chiama.
- **Verdetto:** **Buona come correzione di un difetto**, non come guadagno di fluidità: toglie la sparizione delle case in corsa. Manca un confronto prima e dopo in gioco: 55 pezzi su 82 è la misura del difetto, non del risultato.

### Cambio in dissolvenza fra modello vicino e lontano
- **Che cosa fa:** Quando un oggetto passa dalla versione vicina a quella lontana, le due sfumano l'una nell'altra.
- **Stato:** in gioco. In tutte le terre e, dal 2/1/2027, nel porto di The Narrows, per tutto ciò che non è pianta bassa.
- **Dove sta:** `src/rendering/level_blend.gd`, `src/rendering/twin_code.gd`; test `tests/unit/rendering/test_level_blend.gd`. Scheda dalla PR 794.
- **Costo:** PC, QHD, due giri per versione: Stillmere con i paesani svegli 16,38 → 16,36 ms (p95 18,71 → 19,04), memoria 4290 MB invariata; corsa verso il borgo delle Pianure 18,94 → 18,50 ms (p95 21,7 → 22,0), memoria 3705 → 3725 MB; Cloud, 28 camminate nelle sette terre: triangoli da 0 a 10% in più, oggetti disegnati da 0 a 17% in più, da 0 a 19 MB in più.
- **Fonte:** inventata.
- **Esito in breve:** case, rocce, oggetti e persone non cambiano più modello in un fotogramma
- **Problema:** case, rocce, oggetti e persone passavano dal modello vicino a quello lontano in un solo fotogramma. La sfumatura di Godot dipende dalla distanza: chi si ferma sul confine la vede a metà, e tiene sempre accesi materiali più costosi.
- **Come funziona:** `LevelBlend` segue la distanza di ogni coppia di modelli. Al confine li mostra insieme per 0,45-1,2 secondi, più a lungo quanto più la cosa è grande sullo schermo: i punti che uno lascia sono quelli che l'altro prende. Solo in quel momento i due modelli indossano una copia della loro vernice che sa sfumare; prima e dopo hanno quella normale, senza costo. Se il modello vicino faceva già l'ombra con la forma di quello lontano, come i pini, durante il cambio quell'ombra si disegna una volta sola, intera. Le copie si preparano durante il caricamento, per non fermare il gioco al primo cambio. Si preparano di nuovo quando si accende o si spegne FSR 2, TAA o MSAA, perché la scheda vuole programmi diversi. Il modello vicino torna via un poco più lontano di dove è arrivato (fino al 5%), così chi cammina sul confine non lo fa cambiare avanti e indietro.
- **Come si usa:** un nodo `LevelBlend` nella terra; trova da solo le coppie. Una cosa che non può ritirarsi in altro modo ci entra con `LevelBlend.end_at(nodo, distanza)`. Regole per i gruppi in [tech/pop-in.md](../tech/pop-in.md).
- **Controlli:** `python3 tools/godot/walks.py <cartella> [terra]` cammina, corre e gira in ogni terra e segnala i fotogrammi in cui una zona cambia di colpo, con triangoli, oggetti disegnati e memoria video; `--compare prima dopo` mette a fianco due versioni. `tools/godot/level_check.tscn -- <terra> <cartella>` fotografa ogni coppia di modelli alla distanza del cambio e ogni vernice a metà cambio.
- **Misurato:** PC, QHD, due giri per versione: Stillmere con i paesani svegli 16,38 → 16,36 ms (p95 18,71 → 19,04), memoria 4290 MB invariata; corsa verso il borgo delle Pianure 18,94 → 18,50 ms (p95 21,7 → 22,0), memoria 3705 → 3725 MB; 164 cambi in 15 secondi senza fermi legati ai cambi. Cloud, 28 camminate nelle sette terre: triangoli da 0 a 10% in più, oggetti disegnati da 0 a 17% in più, da 0 a 19 MB in più.
- **Limiti:** la dissolvenza nasconde il momento del cambio, non le differenze fra i due modelli: dove quello lontano ha meno dettagli, chi guarda fisso li vede sciogliersi in un secondo. Per questo gli edifici cambiano un terzo più lontano di quanto chiede il catalogo (`KitBuilding.LATER` 1,3): 29-34 m. Costo a Narrows, il borgo più fitto: 7-14% di triangoli in più (con 1,5 erano 13-19%); i millisecondi vanno misurati sul PC, e se pesano si riporta a 1. Quelli più pesanti restano a 12-20 m.
- **Attenzioni:** i punti si scartano alla fine dello shader, altrimenti quelli accanto leggono le immagini alla grandezza sbagliata; un'immagine passata allo shader con il solo numero (`RID`) la conosce soltanto il renderer, e va chiesta a lui.
- **Verdetto:** **Buona per l'immagine, quasi neutra per i tempi.** PC, QHD: Stillmere 61 → 61 fps (16,38 → 16,36 ms; p95 53 → 53), corsa alle Pianure 53 → 54 fps (18,94 → 18,50 ms; p95 46 → 45). Costa fino al 10% di triangoli e al 17% di oggetti disegnati in più. Full HD non misurato; manca la misura a Narrows, dove i triangoli crescono del 7-14%. Porto, PC, QHD con FSR 2 al 67%, mediana di 9 passaggi (1d3cc70e8 → 08096c117), fps medi e 1% peggiore: pineta 67,7 (58) → 63,3 (53) a mezzogiorno e 62,7 (54) → 59,7 (50) al tramonto; case-veleria 73,9 → 73,4 e 67,8 → 67,6, memoria uguale. I due fermi da 130 ms (E-270102-i-passaggi-morbidi-fermavano-il) non ci sono più. In pineta, camminando, da 1 a 4 pini sono sempre a metà cambio: la loro ombra doppia valeva circa il 5% dei triangoli d'ombra, e ora non c'è più (fps da rimisurare sul PC).

### Ciuffi che sfumano da soli fra un livello e l'altro
- **Che cosa fa:** Le piante basse del porto passano dal modello ricco a quello leggero sciogliendosi a puntini, senza che nessuno script le segua.
- **Stato:** in gioco.
- **Dove sta:** `assets/art/environments/narrows_riva/passaggio.gdshaderinc`, `ShorePlants._band` in `src/levels/narrows_porto/riva/shore_plants.gd`; test `tests/unit/levels/test_shore_plants.gd`.
- **Costo:** processore (cloud, senza scheda video, 6 m/s): promontorio da 30,5 a 0,4 ms nel fotogramma peggiore, mediana 0,03 ms. Millisecondi della scheda video da misurare sul PC.
- **Fonte:** inventata.
- **Esito in breve:** migliaia di ciuffi senza scatti e senza lavoro per il processore
- **Problema:** il porto ha circa 30.000 cambi di ciuffi. Seguiti uno a uno da `LevelBlend` costavano fino a 30 ms in un fotogramma camminando sul promontorio, con 696 cambi insieme.
- **Come funziona:** il materiale di ogni livello conosce la fascia di metri in cui arriva e quella in cui se ne va (1,2 m, circa un quarto di secondo al passo, uguale da vicino e da lontano; chi sparisce del tutto ha fino a 8 m, perché lì non si disegna niente due volte). Nella fascia i due livelli si disegnano insieme e ogni punto dello schermo ne mostra uno solo. Il riquadro di ogni ciuffo ha il centro al piede, da dove misura anche lo shader: così nessun livello si disegna senza mostrare niente. Ciò che fa solo ombra passa in 0,6 m (`SHADE_BAND`), perché il sole lo disegna più volte. La fascia sta prima del vecchio confine, quindi il modello ricco non si disegna mai più lontano di prima.
- **Come si usa:** agisce da sola per ogni pianta di `ShorePlants` fatta solo di `foglie_porto.gdshader`. Le altre (pini, rocce, mucchi di alghe) restano a `LevelBlend`.
- **Misurato:** stesso giro prima e dopo: `LevelBlend` segue 1.262 cambi invece di 32.989. Punti dello schermo che cambiano nel fotogramma peggiore (cloud, 640 × 360, senza ombre, al passo): pineta da 11,1 a 1,1 per mille a mezzogiorno e da 8,3 a 1,0 al tramonto; promontorio da 4,4 a 2,1; scaletta da 0,5 a 0,1. Pineta camminando (960 × 540, FSR 2): triangoli +9%, oggetti disegnati +13%, memoria uguale ([immagine](../../production/qa/evidence/narrows-porto/passaggi-morbidi-2027-01-02.jpg)).
- **Camminando in pineta (cloud, media di 6 punti nei primi 18 m, rispetto al gioco senza passaggi):** nelle ombre da +8,1% a +2,1% di triangoli, con una sola ombra per pino e la fascia delle ombre a 0,6 m; in vista +5,6%, invariato. Con le ombre dei ciuffi cambiate di colpo si arrivava a +0,8%, ma l'ombra di un ginestrone a 8 m scattava di 12 livelli su 255 (un solo punto guardato, 480 × 270, blocchi di 8 punti); con 0,6 m di 3: non adottato.
- **Da dove veniva il costo:** cloud, da fermi, 7 punti della pineta, togliendo una parte alla volta (`voci=`): in vista 88.000 triangoli in più su 1,07 milioni (+8%) e nelle ombre 65.000 su 0,66 (+10%); in vista 82.000 su 88.000 e nelle ombre 48.000 su 65.000 vengono dalla fascia dei ciuffi, il resto quasi tutto da `LevelBlend`. Con la fascia a 1,2 m e il centro al piede: +49.000 (+5%) e +33.000 (+5%). Con 0,6 m scenderebbe ancora, ma il cambio si nota leggermente di più (11,6 invece di 8,2): non adottata. Scatti a fascia stretta, due punti della pineta a mezzogiorno e al tramonto (640 × 360, senza ombre, blocchi di 8 punti, livelli su 255): cambio di colpo 27 e 56, fascia larga 8,2 e 7,7, fascia stretta 8,2 e 7,7.
- **Limiti:** chi si ferma dentro la fascia vede i due modelli mescolati finché non si sposta. I pini vicini sono più scuri di quelli lontani: la dissolvenza addolcisce il cambio, non toglie la differenza.
- **Attenzioni:** la distanza si misura sempre dalla telecamera del gioco (`MAIN_CAM_INV_VIEW_MATRIX`), altrimenti nel disegno delle ombre conterebbe quella dalla luce (E-170). Il `discard` qui è ammesso perché queste foglie sono già ritagliate.
- **Verdetto:** **Buona per l'immagine e per il processore, costa in pineta.** PC, QHD con FSR 2 al 67%, insieme a `LevelBlend`: pineta 68 → 63 fps a mezzogiorno e 63 → 60 al tramonto, altrove 1-2 in meno. Poi la fascia è stata stretta a 1,2 m: **da rimisurare sul PC**. Full HD non misurato.

### Scambio di terra con le raccolte svuotate
- **Che cosa fa:** Viaggiando fra due terre, la prima esce davvero dalla memoria prima che entri la seconda.
- **Stato:** in gioco. Per ogni viaggio fra due terre (strada, barca, porte, pagina di viaggio, ricarica dal menu di pausa).
- **Dove sta:** `src/levels/travel/land_swap.gd`, `land_memory.gd`; passaggi in `src/levels/travel/data/passages.json`; test `tests/integration/levels/test_castle_passages.gd`. Scheda dalla PR 885.
- **Costo:** Memoria video e tempi sul PC da misurare.
- **Fonte:** inventata.
- **Esito in breve:** due terre mai in memoria insieme; sul PC da misurare
- **Problema:** le terre tengono modelli e vernici in raccolte condivise (`KitLibrary`, `SinkProps`, `SentinaProps` e altre), così cento case caricano un modello solo. Quelle raccolte restavano piene anche dopo aver lasciato la terra: la palude sarebbe rimasta in memoria video dentro il castello. In più la terra vecchia veniva liberata solo dopo aver costruito la nuova.
- **Come funziona:** `LandSwap.go` toglie la terra dalla scena, aspetta due fotogrammi che sia liberata, svuota le raccolte (`LandMemory.release`) e solo allora costruisce la nuova. Lo schermo è coperto dalla pagina del viaggio o dal buio di una porta. La luce che si lascia si ritrova al ritorno.
- **Come si usa:** automatico. Una raccolta nuova che sopravvive alla sua terra deve avere un `forget()` ed essere aggiunta a `LandMemory`.
- **Misurato:** nel cloud, contando i file della terra ancora caricati: dopo il passaggio da Stillmere al castello ne resta 1 della palude, quanti a gioco appena aperto (prima 10), e gli alberi non più usati spariscono (prima restavano tutti). Un giro completo Stillmere, castello, Sentina, castello, Stillmere, castello finisce con lo stesso numero di risorse del primo arrivo (2.356). Memoria video e tempi sul PC da misurare
- **Limiti:** tornando indietro la terra si ricarica da capo: il caricamento dura quanto il primo.
- **Verdetto:** **Buona per i file in memoria, da confermare sul PC.** Nel cloud la palude lascia 1 file caricato invece di 10. Mancano memoria video e tempi di caricamento sul PC.

### Vernici di una terra preparate in caricamento
- **Che cosa fa:** Prepara tutti i materiali di una terra durante il caricamento, per non avere fermi camminando.
- **Stato:** in gioco. In tutte le terre.
- **Dove sta:** `src/rendering/paint_warmup.gd`; test `tests/unit/rendering/test_paint_warmup.gd`. Scheda dalla PR 815.
- **Costo:** non misurato.
- **Fonte:** adattata (è la pratica consigliata da Godot, "pipeline compilations"; qui la lista si trova da sola).
- **Esito in breve:** nessun fermo la prima volta che si incontra una vernice
- **Problema:** la scheda video prepara un piccolo programma per ogni tipo di vernice la prima volta che la disegna. Incontrato camminando, ognuno è un fermo (sul PC uno era di 153 ms).
- **Come funziona:** `PaintWarmup` guarda tutto ciò che c'è nella terra e riconosce i tipi diversi: vernice, ombra, tipo di modello, scheletro. Di ogni tipo disegna davanti alla telecamera un granello di 0,2 mm, molto più piccolo di un pixel, per i primi 30 fotogrammi. Poi i granelli spariscono e non resta alcun costo.
- **Come si usa:** automatico. Colori, numeri e immagini diversi non contano: due vernici con lo stesso programma usano un solo granello.
- **Controlli:** `land_walks` stampa le vernici preparate mentre si cammina: deve restare vuoto.
- **Misurato:** le vernici di una terra si preparano tutte al caricamento (91 tipi a Narrows, 112 nelle Pianure, 115 a Stillmere). Vernici preparate correndo verso il borgo di Narrows: da 6 a 0; nelle altre camminate delle sette terre restano 0
- **Limiti:** ciò che nasce a gioco avviato con una vernice mai vista prepara la sua in quel momento.
- **Attenzioni:** i campioni delle foglie si vedono, perché il vento le sposta in metri veri, e tutti contano fra i disegni: chi apre una terra copre lo schermo con `ScreenFade.lift_over`, chi misura o fotografa aspetta `PaintWarmup.over` (E-179).
- **Verdetto:** **Buona per le vernici preparate in gioco**: correndo verso il borgo di Narrows da 6 a 0. Mancano i tempi dei fotogrammi prima e dopo sul PC e quanto si allunga il caricamento.

### Effetti preparati in caricamento
- **Che cosa fa:** Prepara in caricamento scintille, colpi e altri effetti, così il primo non fa scattare il gioco.
- **Stato:** in gioco.
- **Dove sta:** `src/vfx/pipeline_warmup.gd`; test `tests/unit/vfx/test_pipeline_warmup.gd`. Scheda dalla PR 670.
- **Costo:** non misurato.
- **Fonte:** adattata.
- **Esito in breve:** evita lo scatto al primo effetto; non misurato
- **Problema:** la prima volta che compare un effetto la scheda deve preparare il suo programma, e il gioco fa uno scatto.
- **Come funziona:** appena c'è una camera 3D, ogni effetto viene disegnato una volta dietro uno schermo nero.
- **Come si usa:** automatico. Un effetto creato a gioco avviato va aggiunto qui; il test elenca quelli attesi. Il laccio si prepara solo se Wren lo ha alla cintura: nel porto teneva in memoria circa 26 MB di texture delle Hollow Plains.
- **Misurato:** non misurato. Manca la durata del fotogramma al primo effetto, con e senza la preparazione, sul PC.
- **Limiti:** copre solo gli effetti dell'elenco.
- **Verdetto:** **Non ancora giudicabile:** nessuna prova registrata.

### Terreno: un passaggio dove il suolo è uniforme
- **Che cosa fa:** Dove il suolo è di un solo tipo, il terreno prende una strada di calcolo più corta.
- **Stato:** in gioco.
- **Dove sta:** `src/levels/terrain_quality.gd`, PR 619.
- **Costo:** PC: da 0 a 0,5 ms (PR 619). La stima iniziale era 3 ms.
- **Fonte:** adattata.
- **Esito in breve:** fino a 0,5 ms in meno sul PC
- **Problema:** il plugin del terreno legge le texture quattro volte per punto, anche quando il risultato è identico.
- **Come funziona:** se i quattro angoli hanno lo stesso suolo, si legge una volta sola.
- **Come si usa:** automatico.
- **Misurato:** cloud: immagine uguale (differenza massima 1 su 255), il 63-76% del suolo prende la via breve. PC: da 0 a 0,5 ms (PR 619). La stima iniziale era 3 ms.
- **Limiti:** se il plugin cambia il suo shader, va ricontrollato.
- **Verdetto:** **Buona, guadagno piccolo.** PC: da 0 a 0,5 ms in meno, immagine uguale (differenza massima 1 su 255). Mancano fps e risoluzione.

### Terreno: solo gli strati che si vedono
- **Che cosa fa:** Il terreno legge solo gli strati di suolo che si vedono davvero in quel punto.
- **Stato:** in gioco. In tutte le terre (PR 727).
- **Dove sta:** `src/levels/terrain_quality.gd` (`only_seen_layers`), prova `tests/unit/levels/test_terrain_quality.gd`.
- **Costo:** PC (QHD, Wren e armi, tutta la PR 727): pozza 19,76 → 18,74 ms, polla 19,67 → 18,53, cascata 21,57 → 19,62, arrivo delle Pianure 18,21 → 16,96, Stillmere 19,52 → 19,63 (rumore).
- **Fonte:** inventata.
- **Esito in breve:** un terzo di letture in meno a Cedar Deep, stessa immagine; circa 1,2 ms in meno alle Pianure
- **Problema:** a Cedar Deep quasi tutto il suolo mescola muschio e terra rossa secondo la pendenza, quindi "un passaggio dove è uniforme" non scatta mai: 7 strati su 8 letti per punto, due texture ciascuno.
- **Come funziona:** il plugin pesa ogni strato con una potenza molto ripida (40) di quota più altezza. Uno strato, o un angolo, con una quota più bassa di 0,7 rispetto al più forte non può vincere: non si legge.
- **Come si usa:** automatico, `LAYER_REACH` in `TerrainQuality`.
- **Misurato:** cloud, solo suolo: strati letti 6,6 → 5,0 alla pozza e 7,4 → 4,6 alla polla di Cedar Deep; punti che cambiano di più di 8 su 255: 0,09% e 0,28% (Stillmere 0,02-0,39%). Con 0,5 si dimezzano le letture ma le chiazze di terra rossa prendono bordi dritti: scartato. PC (QHD, Wren e armi, tutta la PR 727): pozza 19,76 → 18,74 ms, polla 19,67 → 18,53, cascata 21,57 → 19,62, arrivo delle Pianure 18,21 → 16,96, Stillmere 19,52 → 19,63 (rumore).
- **Limiti:** se il plugin cambia il suo shader, la modifica si toglie da sola e avvisa.
- **Verdetto:** **Buona.** PC, QHD, dati di tutta la PR 727 (non della sola tecnica): pozza 51 → 53 fps, polla 51 → 54, cascata 46 → 51, Pianure 55 → 59, Stillmere 51 → 51. Full HD non misurato.

### Memoria del suolo
- **Che cosa fa:** Ricorda il colore del suolo già calcolato e lo riusa finché non serve rifarlo.
- **Stato:** in gioco. A Floe con qualità alta (PR 718). Spenta nelle altre terre; nelle Pianure è pronta insieme alla luce del cielo (PR 720 aperta, da misurare).
- **Dove sta:** `src/rendering/ground_memory.gd` e `ground_memory_code.gd`; E-101; [tech](../tech/tecniche-nuove-rendering-2026-12.md) §2.
- **Costo:** PC, QHD: 1,4-2,4 ms in meno nelle viste dall'alto, niente a piedi. Memoria video in più: circa 680-850 MB (PR 638).
- **Fonte:** adattata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/tecniche-rendering/memoria-del-suolo.jpg)
- **Esito in breve:** aiuta dall'alto, non a piedi; usa molta memoria
- **Problema:** il terreno rimescola a ogni fotogramma le stesse texture, che non cambiano mai.
- **Come funziona:** dipinge il suolo una volta, visto dall'alto, in tre anelli attorno alla camera, poi lo rilegge. Camminando dipinge solo le strisce nuove.
- **Come si usa:** a Floe si accende da sola con la qualità alta. Si prova con `tools/godot/rendering_ideas_probe.tscn`.
- **Misurato:** PC, QHD: 1,4-2,4 ms in meno nelle viste dall'alto, niente a piedi. Memoria video in più: circa 680-850 MB (PR 638). Floe, cloud: vista del campo circa 17% più svelta; sul PC non misurato qui.
- **Limiti:** in gioco si sta quasi sempre a piedi, dove l'erba copre il suolo. A Stillmere la memoria video è già quasi al limite.
- **Verdetto:** **Buona con riserva, solo dall'alto.** PC, QHD: 1,4-2,4 ms in meno nelle viste dall'alto, niente a piedi, al prezzo di 680-850 MB di memoria video. Full HD non misurato.

### Compressione BC7 delle texture dei modelli
- **Che cosa fa:** Comprime le immagini dei modelli per la scheda video: stessa risoluzione, meno della metà della memoria.
- **Stato:** in gioco. Va lanciata su ogni copia del progetto dopo un aggiornamento con modelli nuovi.
- **Dove sta:** [tech/memoria-texture.md](../tech/memoria-texture.md), PR 726 e 735.
- **Costo:** fa risparmiare memoria video: a Cedar Deep da 2754 a 1227 MB di texture (cloud). Millisecondi non misurati.
- **Fonte:** trovata.
- **Immagine:** [prima e dopo](../../production/qa/evidence/texture-bc7/cedar-deep-prima-dopo.jpg)
- **Esito in breve:** evita il crash di memoria, sulle copie dove è stata lanciata
- **Verdetto:** **Buona per la memoria:** le texture di Cedar Deep scendono da 2754 a 1227 MB (meno 55%) con differenza media di 0,8-1,2 su 255. Misura fatta nel cloud; tempi dei fotogrammi non misurati.
- **Problema:** Godot estrae le immagini dai `.glb` e le lascia non compresse: un 4K occupa 85 MB invece di 21. Le Pianure andavano in crash (E-134).
- **Come funziona:** uno script segna le immagini e Godot le rilegge in BC7, un formato che la scheda legge direttamente.
- **Come si usa:** `tools/godot/memory_lens/import_compresso.bat` (o `.sh`); controllo con `verify_vram.tscn -- <terra>`.
- **Misurato:** cloud, Cedar Deep: da 2754 a 1227 MB di texture; differenza media nei primi piani 0,8-1,2 su 255.
- **Limiti:** la prima volta dura ore. Va fatta anche prima di esportare il gioco. Il limite è 4,5 GB di picco per terra (REGOLE §3.12).

### Modello leggero ricavato da quello ricco
- **Che cosa fa:** Il modello leggero si ricava da quello ricco, così pietre e foglie restano allo stesso posto.
- **Stato:** in gioco. Per tutti i pezzi del kit, nelle sette terre (`relod.py`), e per le piante basse e l'edera (`relevel.py`).
- **Dove sta:** `tools/blender/village_kit/relod.py`, `tools/blender/flora/relevel.py`; test `tests/unit/levels/test_same_shape_levels.gd`. Scheda dalla PR 821.
- **Costo:** non misurato.
- **Fonte:** inventata.
- **Immagine:** [prima e dopo](../../production/qa/evidence/luce-e-dettagli/castello-edera-prima-dopo.jpg)
- **Esito in breve:** pietre, tegole, edera ed erbe restano uguali quando un pezzo cambia modello
- **Problema:** `build.py` costruiva ogni livello da capo, con meno pietre e circa metà delle foglie. Avvicinandosi il muro si ridisegnava e l'edera compariva, anche in dissolvenza: la dissolvenza addolcisce il cambio, non lo nasconde.
- **Come funziona:** si parte dal modello ricco e si porta un vertice alla volta su un suo vicino, sempre dove l'immagine cambia meno, finché restano i triangoli del vecchio modello leggero. Il costo di una mossa somma luce, colore, superficie perduta e superficie spazzata dai bordi, pesati con quanto la faccia è visibile (48 raggi) e con quanto spicca su ciò che ha intorno: finestre, frutti e insegne si tolgono per ultimi. Il terzo livello si ricava dal secondo nello stesso modo.
- **Foglie:** le isole piccole e sottili (foglie, fili, muschio, petali, frutti) si allargano quanto basta per coprire la stessa superficie di prima, con lo stesso colore medio. Quelle sparite le coprono le vicine entro mezzo metro. Nei pezzi quasi tutti di foglie (bambù), da oltre 30 m, possono crescere fino a quattro volte. È l'idea di Cook e altri, [Stochastic Simplification of Aggregate Detail](https://graphics.pixar.com/library/StochasticSimplification/) (2007).
- **Ciuffi e cespugli:** se il pezzo è fatto quasi solo di fili e foglie si prova anche `spikes`: ogni filo diventa un triangolo solo, con stessa superficie, colore sfumato uguale e stesso piede e cima (erba) o stesso centro (foglie). Tutti i fili restano: prima ne spariva fino al 90%. Stipa da 45 m: 298 triangoli invece di 414, e la parte che cambia scende da 0,53 a 0,09. `TUFTS` dice quanti triangoli in più può avere ogni ciuffo.
- **Scelta:** ogni pezzo prova più tagli; `pop_check` li confronta con il modello ricco alla distanza vera del cambio e tiene il migliore. Se il cambio si nota ancora concede altri triangoli, con un tetto che dipende da quante copie ci sono nella terra. Se niente migliora, il file resta com'è.
- **In più:** con `--slim` spariscono dal modello ricco le facce da cui nessun raggio esce per almeno 1 m (castello da 306 a 249 mila triangoli).
- **Come si usa:** `python tools/blender/village_kit/relod.py <cartella del pezzo>` (numpy, scipy, embreex, pillow; Blender non serve). `build.py` lo lancia da solo su ogni pezzo che costruisce. Per le piante: `python tools/blender/flora/relevel.py tree_<nome>`.
- **Risultati:** ([castello di corsa, prima e dopo](../../production/qa/evidence/luce-e-dettagli/castello-edera-prima-dopo.jpg)) su 1.542 pezzi il verde cambiava a vista in 484 al primo cambio e in 459 al secondo; ora i cambi da rifare sono 176 su 3.084, quasi tutti ciuffi, cespugli e alberi. Costo misurato nel cloud, sulla stessa camminata: castello da 1,34 a 1,50 milioni di triangoli e di corsa da 1,75 a 2,06; Eight Vales da 2,2-2,6 a 2,7-3,1. Memoria video da 1.240 a 1.316 MB nelle Pianure e da 632 a 669 in Eight Vales, senza Wren. Millisecondi sul PC da misurare.
- **Misurato:** cloud, su 1.542 pezzi: cambi visibili da 484 al primo cambio e 459 al secondo a 176 in tutto su 3.084. Castello 1,34 → 1,50 milioni di triangoli, memoria video nelle Pianure 1240 → 1316 MB. Millisecondi sul PC non misurati.
- **Limiti:** il bambù fitto e gli steli del grano, a centinaia, si notano ancora un poco. Gli alberi grandi hanno la chioma costruita a parte, da un altro generatore. I pezzi con un secondo colore per vertice (`COLOR_1`: cedri) si saltano.
- **Provato e scartato:** `Decimate` di Blender (mescola il nero delle fughe con le pietre: muro scuro); rimettere il verde del modello ricco sulle pietre di quello vecchio (le pietre cambiano lo stesso); togliere fili d'erba a caso invece che i meno visibili (peggio nelle prove sul grano); contare la superficie persa senza quella spazzata dai bordi (un pezzo di muro scivolava sulla porta, i tetti si aprivano: E-201).
- **Verdetto:** **Buona per l'immagine, costa in triangoli e memoria.** I cambi di modello visibili scendono da 943 a 176; nel cloud i triangoli del castello salgono da 1,34 a 1,50 milioni (da 1,75 a 2,06 di corsa) e la memoria video nelle Pianure da 1240 a 1316 MB. Mancano i fps sul PC.

### Facce che nessuno vede
- **Che cosa fa:** Toglie dai modelli le facce nascoste dentro i muri.
- **Stato:** in gioco. Per i pezzi `late_*` del kit dei villaggi.
- **Dove sta:** `tools/blender/village_kit/lean.py`. Scheda dalla PR 753.
- **Costo:** non misurato.
- **Fonte:** adattata.
- **Esito in breve:** meno triangoli a pari aspetto
- **Problema:** teste di trave dentro il muro, retro delle pietre, tavole sepolte: triangoli pagati e mai visti.
- **Come funziona:** da ogni triangolo partono raggi sui due lati, e altri 500 mila arrivano da fuori. Se nessuno passa, la faccia si toglie.
- **Come si usa:** automatico in `tools/blender/village_kit/build.py`, livelli di dettaglio 0 e 1.
- **Misurato:** confronto a raggi con il pezzo intero: diverso dallo 0,005% allo 0,06%. Sulla scena intera il guadagno è minimo.
- **Limiti:** guarda il pezzo da solo; non sa che cosa gli altri pezzi coprono.
- **Verdetto:** **Buona per l'immagine, guadagno trascurabile:** differenza dal pezzo intero fra 0,005% e 0,06%, sulla scena intera il guadagno è minimo. Nessuna misura di fps o di triangoli risparmiati annotata.

### Atlante dei riflessi a 8 posti
- **Che cosa fa:** Prenota meno posti per i riflessi e libera memoria video.
- **Stato:** nel porto di prova. Usata in tutto il progetto (`project.godot`).
- **Dove sta:** [progetto](../../project.godot). PR 889.
- **Costo:** fa risparmiare memoria video: la prima sonda di una scena ne prenotava 520 MB. Millisecondi non misurati.
- **Fonte:** adattata.
- **Problema:** Godot prenota memoria video per 64 riflessi anche quando la scena ne usa uno solo.
- **Come funziona:** Atlante dei riflessi a 8 posti al posto dei 64 di fabbrica.
- **Esito:** La prima sonda di una scena prenotava 520 MB di memoria video; la scena che ne usa di più ne ha una.
- **Misurato:** con 64 posti la prima sonda di una scena prenotava 520 MB. Manca la misura con 8 posti.
- **Verdetto:** **Buona per la memoria, manca il numero finale.** La prima sonda prenotava 520 MB con 64 posti; la memoria dopo il cambio a 8 non è annotata. Millisecondi non misurati.

### Texture caricate solo quando servono
- **Che cosa fa:** Carica le immagini grandi solo quando servono e le toglie quando ci si allontana.
- **Stato:** in prova. Sul ramo [`claude/project-thread-supmeb`](https://github.com/Vale-P-95/GameStudio/tree/claude/project-thread-supmeb/prototypes/flusso-texture). Non provato in una terra vera.
- **Dove sta:** Scheda dalla PR 760.
- **Costo:** Millisecondi **non misurati**.
- **Fonte:** adattata.
- **Esito in breve:** da 672 a 251 MB nel corridoio di prova
- **Problema:** la scheda ha 6 GB e tiene in memoria texture intere anche per oggetti lontani.
- **Come funziona ed esito nel cloud:** - **Livelli:** di ogni texture si tiene solo la risoluzione che la vista richiede. Corridoio di prova da 672 a 251 MB di picco, senza cambiare gli shader. È la strada scelta.
  - **Pagine:** solo i quadratini visibili. Un 16K in 101 MB invece di 725, ma correndo in QHD il 10% dei punti resta morbido.
  - **Formato scelto mappa per mappa:** solo 13% in meno di BC7.
  - **Oltre il 4K:** dettaglio calcolato quando serve. Bene su tessuto e muratura; la corteccia sembra sughero.
- **Misurato:** solo cloud. Millisecondi **non misurati**.
- **Prossimo passo:** Cedar Deep vera, con Wren e le armi.
- **Verdetto:** **Promettente, non ancora adottabile:** nel corridoio di prova il picco scende da 672 a 251 MB (cloud). Mancano la prova in una terra vera e i millisecondi sul PC.

### Regista del fotogramma
- **Che cosa fa:** Distribuisce i lavori pesanti su più fotogrammi, così nessuno dura troppo.
- **Stato:** in prova. (prototipo separato, non agganciato al gioco).
- **Dove sta:** [prototypes/grafica-nuova/regista-fotogramma](../../prototypes/grafica-nuova/regista-fotogramma/README.md). Scheda dalla PR 723.
- **Costo:** non misurato sul PC. Nel banco simulato i fotogrammi oltre 16,7 ms scendono da 229 a 2.
- **Fonte:** adattata.
- **Esito in breve:** nessuno scatto attuale nasce da lì
- **Problema:** istanziare e costruire tutto insieme dà scatti.
- **Come funziona:** i lavori diventano passi piccoli, eseguiti entro il tempo che resta.
- **Come si usa:** progetto Godot autonomo, comandi nel suo README.
- **Misurato:** cloud, resto del gioco simulato: fotogrammi oltre 16,7 ms da 229 a 2. Millisecondi sul PC non misurati.
- **Limiti:** non accorcia un passo grosso; l'anticipo sul movimento non ha dato vantaggi.
- **Verdetto per ora (25/12/2026):** non si aggancia. Nelle misure esistenti nessuno scatto del gioco viene dal creare oggetti mentre si gioca; l'erba ha già il suo limite di 3 ms. Da riaprire se `popin_walk bench` sul PC mostra picchi con `process_ms` alto e nodi nuovi.
- **Verdetto:** **Non adottata per ora:** nella simulazione i fotogrammi oltre 16,7 ms scendono da 229 a 2, ma nessuno scatto misurato nel gioco nasce dal creare oggetti. Manca la misura sul PC.

### Lontananza in cartolina
- **Che cosa fa:** Sostituisce il paesaggio lontano con immagini aggiornate ogni tanto.
- **Stato:** in prova. (prototipo separato, non agganciato al gioco).
- **Dove sta:** [prototypes/grafica-nuova/lontananza-in-cartolina](../../prototypes/grafica-nuova/lontananza-in-cartolina/README.md). Scheda dalla PR 723.
- **Costo:** Millisecondi sul PC non misurati.
- **Fonte:** adattata.
- **Esito in breve:** si rompe guardando dall'alto
- **Problema:** nelle vedute molto lavoro sta lontano e cambia poco.
- **Come funziona:** il lontano si disegna di rado in una cache e si ricompone con la parallasse.
- **Come si usa:** progetto Godot autonomo, comandi nel suo README.
- **Misurato:** cloud: draw da circa 500 a 100 da fermi. Millisecondi sul PC non misurati.
- **Limiti:** si rompe dall'alto; guadagno gonfiato dalla scena di prova.
- **Verdetto:** **Non buona allo stato attuale:** da fermi i disegni scendono da circa 500 a 100 (cloud), ma si rompe guardando dall'alto e la scena di prova gonfia il guadagno. Millisecondi sul PC non misurati.

### Grafica automatica
- **Che cosa fa:** Abbassa e rialza da sola la qualità per restare fluida.
- **Stato:** spenta. Di default, finché Valerio non vede il confronto. Si accende dal menu Grafica.
- **Dove sta:** `src/core/settings/auto_graphics.gd` e `auto_graphics_driver.gd`; [note di prova](../../production/qa/evidence/grafica-automatica/README.md). Scheda dalla PR 670.
- **Costo:** non misurato.
- **Fonte:** adattata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/grafica-automatica/menu.jpg)
- **Esito in breve:** aspetta il confronto di Valerio
- **Problema:** lo stesso gioco deve restare fluido su computer diversi.
- **Come funziona:** fa una prima scelta in base a scheda e schermo, poi guarda il tempo della scheda. Se è lenta abbassa a gradini la risoluzione del 3D e, per ultimo, la qualità. Se c'è margine risale. Sotto il 100% l'immagine si ricostruisce con FSR 1.
- **Come si usa:** menu Grafica, "Grafica automatica". Confronto sul PC: `tools/godot/graphics_compare.tscn`.
- **Misurato:** non misurata sul PC.
- **Limiti:** sotto il 100% l'immagine perde qualcosa; da controllare contorno, erba e foglie in movimento.
- **Verdetto:** **Non ancora giudicabile:** manca qualsiasi misura sul PC e il confronto visto da Valerio.

### Bordi pieni, colori su un quarto dei punti
- **Che cosa fa:** Calcola i colori su un quarto dei punti e tiene i bordi a piena finezza.
- **Stato:** spenta. (in `main` dalla PR 661).
- **Dove sta:** `src/rendering/split_shading*.gd` e `.glsl` (PR 661); [tech](../tech/tecniche-nuove-rendering-2026-12.md) §8.
- **Costo:** PC, QHD (27/12/2026, Cedar Deep): villaggio 25,53 → 19,23 ms, torrente 18,51 → 12,90.
- **Fonte:** adattata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/tecniche-rendering/bordi-e-colori-separati.jpg)
- **Esito in breve:** immagine più morbida; sul PC toglie 5,6-6,3 ms in Cedar Deep
- **Problema:** in QHD quasi tutto il tempo cresce con il numero di punti da colorare.
- **Come funziona:** bordi e fili d'erba restano a piena risoluzione, i colori si calcolano su un quarto dei punti. L'immagine si ricompone usando anche i fotogrammi precedenti.
- **Come si usa:** si accende aggiungendo il nodo `SplitShading` sotto la vista della terra.
- **Misurato:** cloud, errore medio su 255 contro un'immagine di riferimento: 3,4-4,7, contro 2,6-3,2 del disegno normale e 5,0-6,3 dell'FSR 2 di Godot a parità di punti. PC, QHD (27/12/2026, Cedar Deep): villaggio 25,53 → 19,23 ms, torrente 18,51 → 12,90.
- **Limiti:** immagine più morbida; non provata con Wren e creature in movimento; non va sommata all'FSR 2.
- **Verdetto:** **Veloce ma peggiora l'immagine, resta spenta.** PC, QHD, Cedar Deep: villaggio 39 → 52 fps, torrente 54 → 78; immagine più morbida (errore 3,4-4,7 contro 2,6-3,2 su 255). Non provata con Wren; Full HD non misurato.

### Scelta pianta per pianta sulla scheda grafica ("setaccio")
- **Che cosa fa:** La scheda video sceglie da sola quali piante disegnare.
- **Stato:** spenta. (in `main` dalla PR 669). Entra solo con almeno 1 ms in meno sul PC, senza picchi peggiori e dopo che Valerio ha visto il confronto.
- **Dove sta:** `src/rendering/instance_sieve.gd` e `.glsl`, `far_depth.gd`; [tech/setaccio-istanze.md](../tech/setaccio-istanze.md).
- **Costo:** Cloud, conteggi: triangoli in meno dal 21% al 58% (borgo delle Pianure da 7,0 a 2,9 milioni); al cantiere di Cedar Deep chiamate di disegno da 3665 a 1481. Millisecondi **non misurati**.
- **Fonte:** adattata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/setaccio-istanze/hollow_plains_borgo.jpg)
- **Esito in breve:** 21-58% di triangoli in meno; millisecondi non misurati
- **Problema:** Godot sceglie cosa disegnare a celle di piante, quindi disegna anche ciò che è fuori vista, nascosto o troppo fine.
- **Come funziona:** la scheda grafica controlla ogni pianta e ogni sasso e disegna solo quelli che servono, con il dettaglio giusto. Alberi e cespugli tengono il dettaglio di oggi, perché cambiandolo perdono rami (E-105).
- **Come si usa:** nessun livello lo usa. Prova sul PC: `tools/godot/instance_sieve_probe.tscn -- <terra> <viste> <cartella>`, lanciata con `tools/godot/model_lab/godot_forward.sh`.
- **Misurato:** cloud, conteggi: triangoli in meno dal 21% al 58% (borgo delle Pianure da 7,0 a 2,9 milioni), disegni al cantiere di Cedar Deep da 3665 a 1481. Millisecondi sul PC non misurati.
- **Limiti:** non tocca ombre, collisioni, erba ad anelli e pezzi dei kit. Più memoria video (circa 50 MB nella prima prova sulle Pianure). Dopo una svolta secca un oggetto può comparire con un fotogramma di ritardo.
- **Verdetto:** **Non ancora giudicabile:** 21-58% di triangoli in meno nel cloud, ma per adottarla serve almeno 1 ms in meno sul PC, che non è stato misurato.

### Precisione di calcolo adattiva (VRS)
- **Che cosa fa:** Calcolava meno colori nelle zone piatte dell'immagine.
- **Stato:** scartata.
- **Dove sta:** `src/rendering/adaptive_shading.gd` e `.glsl`, spento. Scheda dalla PR 670.
- **Costo:** PC: 0 ms. Risoluzione da verificare.
- **Fonte:** trovata.
- **Esito in breve:** 0 ms guadagnati sul PC
- **Perché si era provata:** calcolare un colore ogni 2×2 punti nelle zone piatte.
- **Misurato:** PC: 0 ms. Cloud: salta solo l'11% dei colori, quasi tutti nel cielo e nel prato lontano (E-102).
- **Perché no:** il nostro stile ha pennellate e fili d'erba ovunque.
- **Verdetto:** **Non buona:** sul PC 0 ms guadagnati. Scartata.

### Altre prove di alleggerimento
- **Che cosa fa:** Quattro prove per disegnare meno: oggetti coperti, ombre più corte, celle più piccole, letture condivise.
- **Stato:** scartata.
- **Dove sta:** PR 583, non unita; PR 462.
- **Costo:** non misurato.
- **Fonte:** adattata.
- **Problema:** cercare altri modi di disegnare meno.
- **Esito in breve:** nessun guadagno, o immagine cambiata
- **Note:** Occlusion culling a Eight Vales, ombre a metà distanza, celle di piante da 20 m e letture di texture condivise sul terreno (PR 583, non unita) non hanno dato guadagno o cambiavano l'immagine (E-74). Le ombre fuse fra un livello e l'altro (`blend_splits`) costavano circa 1,1 ms (PR 462).
- **Misurato:** occlusion culling a Eight Vales, ombre a metà distanza, celle di piante da 20 m e letture condivise sul terreno: nessun guadagno o immagine cambiata (E-74), numeri non annotati.
- **Verdetto:** **Non buone:** nessun guadagno o immagine cambiata. Unico numero registrato: le ombre fuse fra due livelli (`blend_splits`) costavano circa 1,1 ms. Per le altre tre prove non sono annotati i numeri.

### Passare a Godot 4.8 per il caricamento delle texture
- **Che cosa fa:** Passare a una versione più nuova del motore per caricare le texture a pezzi.
- **Stato:** scartata.
- **Dove sta:** `prototypes/flusso-texture/godot-48/` sul ramo `claude/project-thread-supmeb`. Scheda dalla PR 760.
- **Costo:** non misurato.
- **Fonte:** trovata.
- **Esito in breve:** arriva in ritardo ed è sperimentale
- **Perché si era provato:** la 4.8 ha un caricamento delle texture già pronto.
- **Misurato:** cloud, stesso corridoio: 57 fotogrammi sfocati su 466, contro 1 del nostro prototipo.
- **Perché no:** arriva in ritardo, è sperimentale e chiede una versione più nuova del plugin LimboAI. Si resta alla 4.7.2; da rivedere quando sarà stabile.
- **Verdetto:** **Non buona per ora:** 57 fotogrammi sfocati su 466 contro 1 del nostro prototipo (cloud). Nessuna misura sul PC.

### Ombre leggere delle stanze
- **Che cosa fa:** Le ombre di fuoco, cielo e sole ridisegnano solo ciò che possono mostrare, con la stessa immagine.
- **Stato:** nel porto di prova. Nelle quattro stanze.
- **Dove sta:** [plain_shadow.gd](../../src/rendering/plain_shadow.gd), [room_fire.gd](../../src/levels/narrows_porto/room_fire.gd), [lit_room.gd](../../src/levels/narrows_porto/lit_room.gd), [open_sky.gd](../../src/levels/narrows_porto/open_sky.gd).
- **Costo:** Cloud, con Wren armata, triangoli in tutto il fotogramma: rimessa di sera da 13,8 a 6,3 milioni, casa di sera da 8,1 a 4,8, casa di giorno da 6,5 a 4,4, locanda di sera da 9,3 a 6,7, loggia di sera da 6,9 a 6,0. Millisecondi da misurare sul PC.
- **Fonte:** adattata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/ombre-leggere-stanze.jpg)
- **Esito in breve:** fino alla metà dei triangoli, stessa immagine
- **Problema:** Wren vestita e armata conta mezzo milione di triangoli e veniva ridisegnata intera in ogni ombra; il fuoco di una stanza ridisegnava tutto il porto.
- **Come funziona:** Wren fa ombra con una copia ridotta che si vede solo nelle ombre. Il fuoco guarda solo la sagoma della stanza e chi ci sta dentro. La sua mappa ha due facce invece di sei, tranne nella locanda. Sole e cielo ridisegnano la sagoma di una stanza solo se le si è entro 10 m. Da 10 a 15 m di distanza l'ombra del fuoco smette anche di oscillare, e la luce ferma tiene quella già disegnata.
- **Come si usa:** una lampada nuova dentro una stanza deve vedere `LitRoom.SHAPE_LAYER`; una di fuori può escluderlo.
- **Misurato:** cloud, triangoli del fotogramma: rimessa di sera 13,8 → 6,3 milioni, casa di sera 8,1 → 4,8, casa di giorno 6,5 → 4,4, locanda 9,3 → 6,7, loggia 6,9 → 6,0. Millisecondi sul PC non misurati.
- **Provato e scartato:** togliere l'occlusione ambientale dentro le stanze cambia un poco i colori di Wren; due facce sole nella locanda disegnano righe sulle pareti lontane.
- **Verdetto:** **Buona sui triangoli, da confermare in fps.** Cloud: rimessa di sera da 13,8 a 6,3 milioni, casa di sera da 8,1 a 4,8, locanda da 9,3 a 6,7, stessa immagine. Manca la misura sul PC prima e dopo.

### Il sole basso non ridisegna ciò che è già al buio
- **Che cosa fa:** Al tramonto toglie dall'ombra del sole tutto ciò che la rupe e i muri tengono già in ombra, con la stessa immagine.
- **Stato:** nel porto di prova.
- **Dove sta:** [sun_shade.gd](../../src/levels/narrows_porto/sun_shade.gd), [sun_shade_map.gd](../../src/levels/narrows_porto/sun_shade_map.gd), la mappa `data/sun_shade.tres`, [bake.py](../../tools/pipelines/sun_shade/bake.py), sagome in parti in [shape_pieces.gd](../../src/levels/narrows_porto/shape_pieces.gd).
- **Costo:** mappa di 1,3 MB nel gioco, circa 11 MB in memoria; 100 oggetti guardati a fotogramma. Guadagno: alla porta al tramonto 7 fps in QHD e 13 in Full HD, alla banchina 4 e 8; con l'elenco per oggetto altri 2 e 4 alla porta, 1 e 1 alla banchina (GTX 1660 Super, FSR 2 al 67%, 2/1/2027).
- **Fonte:** nostra.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/sole-basso/porta-sera.jpg)
- **Esito in breve:** alla porta al tramonto da 46 a 53 fps in QHD e da 62 a 75 in Full HD
- **Problema:** alla porta al tramonto il sole è 2 gradi sopra il mare, dietro la rupe. Disegnava nella sua ombra 15,4 milioni di triangoli, quattro volte ciò che si vede, quasi tutti di cose già al buio. Le lanterne, sospettate all'inizio, ne facevano 5.
- **Come funziona:** la mappa dice, per ogni quadrato di 2 m e ogni sedicesimo d'ora, a quali altezze tra il sole e quel punto c'è sempre la rupe o un muro. Chi ci sta tutto dentro passa su uno strato che solo il sole non guarda: lanterne, fuochi e cielo lo disegnano come prima. Rupe e muri della mappa restano disegnati, tranne quelli che stanno all'ombra di altri muri, quindi ogni ombra c'è ancora. I quadrati sono larghi: una facciata subito dietro un muro non ci stava mai tutta. Per questo la mappa tiene anche un elenco degli oggetti fermi, uno per uno, calcolato sui loro triangoli veri; un oggetto spostato o cambiato non è più riconosciuto e torna alla regola dei quadrati. I passi sono di un sedicesimo d'ora. Conta come riparo solo la faccia che il sole disegna davvero: gran parte della rupe è una pelle a una faccia sola e, vista da dietro, non fa ombra. Wren segue la stessa regola mentre cammina. Da subito, e non più solo dopo essere entrata in una stanza, Wren fa ombra con la sua forma semplice. Le sagome delle stanze, pezzi unici fino a 350.000 triangoli, sono divise in cubi di 4 m all'importazione: ogni faccia dell'ombra di una lanterna disegna solo i suoi. Il pezzo intero non sta più nella memoria video: serve solo al caricamento, per l'occlusion culling.
- **Come si usa:** se cambiano rupe, case (circa 11 minuti di calcolo) o percorso del sole si rifà la mappa con i due comandi scritti in `bake.py`; `tests/integration/levels/test_sun_shade.gd` avvisa quando serve. `SunShade.active = false` rimette tutto nell'ombra, per il confronto.
- **Misurato:** cloud, triangoli d'ombra con Wren alla porta al tramonto: 22,5 → 12,7 milioni (sole 15,4 → 8,7, lanterne e fuochi 5,7 → 2,9), chiamate 3367 → 2865; rupe A al tramonto 5,3 → 4,7. Immagini a 960 × 540 in sei viste: nessuna differenza sulla rupe, al massimo 1-3 livelli su 255 alla porta e di giorno, meno di 30 pixel oltre i 2 livelli alle lanterne e nella loggia. L'ombra leggera di Wren cambia in più, oltre i 12 livelli, 76 pixel del pavimento della loggia la sera, 7 alle lanterne e 5 alla porta di giorno. Sul PC (GTX 1660 Super, commit 43aaddcd e 0283db8e, FSR 2 al 67%, tre giri alternati, mediana, tra parentesi l'1% peggiore): QHD al tramonto porta 46 (42) → 53 (49), banchina 56 (52) → 60 (56), rupe A 50 → 51, rupe B 66 uguale; Full HD al tramonto porta 62 (57) → 75 (65), banchina 77 (66) → 85 (73), rupe A 71 e B 94 uguali; a mezzogiorno porta 72 → 73 in QHD e 104 → 107 in Full HD, banchina 69 → 70 e 98 → 100, rupe uguale. Un fps è rumore. Triangoli in tutto al tramonto: porta 27,8 → 17,3 milioni, banchina 16,1 → 12,1. Memoria invariata, 3.621 MB in QHD. Su 72 punti al tramonto, con il taglio acceso e spento, nessuno oltre la soglia: al massimo 11 pixel diversi su 518.400. Controllo per raggi su circa 300.000 punti d'ombra in 12 ore del giorno: con la mappa corretta nessuna ombra persa, con la prima fino a 4.870.
- **Elenco per oggetto (2/1/2027), cloud:** ombra del sole alla porta al tramonto, senza contare il velo d'acqua ([errore](../errori/E-270102-il-conto-dei-triangoli-d.md)), 6,20 → 3,94 milioni di triangoli, chiamate 2182 → 1751. Ombre perse: 1 punto su 5,4 milioni, in tutto il porto e in 12 ore diverse. Immagini in 8 viste, cinque ore diverse, 640 × 360: zero punti diversi ([immagine](../../production/qa/evidence/narrows-porto/ombra-sole-elenco-2027-01-02.jpg)); togliendo l'ombra del sole ne cambiano da 65.000 a 124.000.
- **Elenco per oggetto, PC (2/1/2027):** GTX 1660 Super, commit 11211133 e f5673b51, FSR 2 al 67%, tre giri alternati, mediana, tra parentesi l'1% peggiore. QHD al tramonto: porta 54 (47) → 56 (51) fps, banchina 61 (57) → 62 (55), rupe A 50 (47) → 50 (46). QHD a mezzogiorno, entro il rumore: porta 77 uguale, banchina 74 → 73. Full HD al tramonto: porta 76 (67) → 80 (69), banchina 89 (74) → 90 (77). Immagine uguale in 72 punti al tramonto, memoria invariata.
- **Ombre che cadono fuori dalla vista (2/1/2027), solo calcolato:** per ogni oggetto si è cercato con i raggi dove cade la sua ombra alla porta al tramonto (ramo alla PR 1098, f541f852). Dei 3,94 milioni di triangoli disegnati, 2,03 sono di oggetti la cui ombra non si vede. Di questi, 0,85 sono muri che reggono l'ombra di altri oggetti e non si possono togliere da soli; dei restanti 1,18, i 36 oggetti oltre 10.000 triangoli ne valgono 0,88. Sul PC i 2,3 milioni tolti con l'elenco per oggetto hanno reso circa 0,66 ms, quindi la stima è 0,25 ms, meno di 1 fps in QHD (da 56 a circa 57), e 2 fps togliendo anche i muri. Alla rupe A al tramonto l'ombra del sole è in tutto 1,45 milioni di triangoli, di cui 0,65 in oggetti oltre 3.000: anche togliendola intera si arriverebbe da 50 a circa 51 fps. Mezzogiorno non calcolato. Stime, non misure sul PC.
- **Livelli leggeri di rupi, secca e cava (2/1/2027), letti dai modelli importati:** l'importazione li chiede per tutti, ma molte rocce restano senza: 36 superfici su 51 in `riva_porto`, 33 su 40 in `cava_terra`, 3 su 3 in `cantina_rupe`. La secca invece li ha quasi tutti (185 su 226), però a 40 m ne usa ancora il 98% dei triangoli, perché il primo livello si scosta troppo dalla forma vera. Farli a mano sulle rocce di riva, cava e cantina, dimezzandole, toglierebbe alla porta circa mezzo milione di triangoli d'ombra: non vale il rischio di cambiare il profilo delle rupi.
- **Limiti:** serve quando il sole è basso o coperto: a mezzogiorno toglie poco. Le cose che si muovono da sole (gru, montacarichi, sacchi, zattere) restano sempre disegnate nell'ombra. La lanterna della rimessa ha 35 piante mosse dal vento nel suo raggio e quindi ridisegna la sua ombra a ogni fotogramma (0,7 milioni di triangoli): toglierle dalla sua ombra va prima guardato.
- **Calcolato e scartato:** non disegnare gli oggetti la cui ombra cade fuori dalla vista: meno di 1 fps, in cambio di un controllo a ogni fotogramma, di una mappa in più da rifare a ogni modifica e del rischio di ombre che compaiono girando la camera.
- **Provato e scartato:** contare come riparo anche le facce viste da dietro: in 12 punti su 72 lasciava macchie di luce sulle rocce lontane ([errore](../errori/E-270102-la-mappa-dell-ombra-conta.md)). Anche altezze in un solo intervallo per quadrato invece che a gradini: lasciava fuori loggia e riva, 4,5 milioni tolti invece di 7,5.
- **Verdetto:** **Da tenere.** 7 fps in più in QHD e 13 in Full HD nella vista che pesava di più, immagine uguale. In QHD la porta al tramonto resta sotto i 60.

### Copie per le ombre che nessuno legge
- **Che cosa fa:** Toglie dalla memoria video la seconda copia dei modelli quando il motore non può usarla.
- **Stato:** nel porto di prova.
- **Dove sta:** [shadow_twins.gd](../../src/levels/narrows_porto/shadow_twins.gd), chiamato alla fine della costruzione da [narrows_zone.gd](../../src/levels/narrows_porto/zone/narrows_zone.gd); test `tests/unit/levels/test_shadow_twins.gd`.
- **Costo:** nessuno a schermo; un controllo solo al caricamento (0,22 s in cloud).
- **Fonte:** adattata. Regola `uses_shared_shadow_material()` di Godot 4.7.2.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/copie-per-ombre-prima-dopo-2027-01-02.jpg)
- **Esito in breve:** 33 MB di memoria video in meno, stessa immagine
- **Problema:** l'importazione aggiunge a ogni modello una copia della forma per ombre e profondità. Nel porto sono 1.203 copie, 190 MB. Con foglie che si muovono, stoffe a due facce e bordi ritagliati il motore disegna sempre il modello intero, e la copia resta inutile.
- **Come funziona:** a porto costruito guarda i materiali di chi mostra ogni modello. Se nessuno può leggere la copia, la toglie. Basta un solo uso possibile per tenerla.
- **Come si usa:** chi cambia la regola del motore (nuova versione di Godot) ricontrolla `uses_shared_shadow_material()` in `scene_shader_forward_clustered.h`.
- **Misurato:** cloud, porto con le PR 1064, 1065 e 1068: buffer da 887,8 a 855,0 MB, 383 modelli. Su 375 di quei modelli, disegnati insieme con il sole e le ombre, zero pixel diversi; spegnendo le ombre ne cambiano molti, quindi la prova le vede.
- **Limiti:** altri modelli hanno superfici miste: la loro copia serve in parte e resta. Una vernice che diventa piena dopo il caricamento farebbe ombra dal modello intero: stessa immagine, ombra un poco più lenta.
- **Verdetto:** **Buona**, guadagno piccolo e invisibile. PC: 30 MB in meno di memoria del gioco con tutta la PR 1074.

### Muri che nascondono nel porto
- **Che cosa fa:** Quello che sta dietro muri, tetti e rocce non viene disegnato (occlusion culling).
- **Stato:** nel porto di prova.
- **Dove sta:** `src/levels/narrows_porto/harbour_occluders.gd`, `narrows_porto.gd`.
- **Costo:** sagome semplici fatte al caricamento, al massimo 40.000 triangoli in tutto, disegnate dal processore. Guadagno: 0,5-1,4 ms di scheda video vicino ai muri, nulla sulla rupe (GTX 1660 Super, 2560 × 1440, 29/12/2026, [misure](../ricerche/alleggerimento/dati/prove-acqua-sabbia-2026-12-29.md)).
- **Fonte:** funzione di Godot; le sagome ricavate dalle forme d'ombra sono nostre.
- **Esito in breve:** immagine identica in 16 viste ferme, 0,5-1,4 ms in meno vicino ai muri
- **Problema:** il porto disegnava anche stanze e piante coperte dai muri.
- **Come funziona:** le forme grigie, le forme d'ombra di case e stanze e le rocce lontane, rese semplici, fanno da schermo.
- **Come si usa:** agisce da sola nel porto. `tools/godot/harbour_trials.tscn` la spegne per confronto.
- **Misurato:** PC, QHD, 29/12: 0,5-1,4 ms in meno vicino ai muri; acceso contro spento su tutte le viste, media 0,53 ms e massimo 1,18 ([registro](../misure/REGISTRO.md), giro 2).
- **Ritrovata spenta, 2/1/2027:** la mappa intera (`narrows_zone.gd`) costruisce il porto per conto suo e non la chiamava, quindi nel gioco non agiva. Ora la chiama. La prima versione cancellava cose in vista in due punti ([errore](../errori/E-270102-i-muri-che-nascondono-cancellavano.md)): 23 sagome troppo grandi sono ora escluse. Cloud, 666 viste lungo tutti i percorsi, in sei direzioni: zero diverse, in media circa 3.000 oggetti disegnati invece di 3.680. PC, QHD, FSR 2 al 67%, con le 23 sagome escluse (43aaddcdd e 69be13e25), fps medi e 1% peggiore: a mezzogiorno banchina da 69 (61) a 72 (64), porta da 72 (64) a 75 (66), fondo della cava da 58 (50) a 59 (56), prima rupe da 54 (47) a 55 (49); al tramonto banchina da 55 (52) a 57 (54), porta da 46 (43) a 47 (44), fondo della cava da 53 (49) a 54 (51). Nelle altre viste nessun cambiamento. Immagine sul PC a mezzogiorno, circa 720 viste: al massimo 5 punti diversi su 518.400, oggetti disegnati 17% in meno. Ombre al tramonto non confrontate. Con tutte le sagome, nelle viste aperte il processore lavorava 0,1-0,4 ms in più. Stessa dimenticanza per la ripartizione della mappa d'ombra delle lampade: al tramonto fino a mezzo milione di triangoli d'ombra in meno.
- **Limiti:** controllata con immagini ferme: in movimento va guardata. Nelle Pianure non dava guadagno (E-74). Non nasconde le ombre.
- **Verdetto:** **Buona:** 0,5-1,4 ms di scheda video in meno vicino ai muri (QHD), nulla sulla rupe, immagine identica in 16 viste ferme. Nel giro per interventi la media è 0,53 ms. Manca il controllo in movimento e la misura in Full HD.

### Cittadina che si carica da vicino
- **Che cosa fa:** La cittadina di levante compare intera solo quando Wren ci arriva; da lontano se ne disegna la sagoma.
- **Stato:** nel porto di prova, scena a parte (`narrows_town.tscn`).
- **Dove sta:** `src/levels/narrows_porto/zone/levante_town.gd`, `levante_town.tscn` (le stanze da cui si vede e da cui si carica).
- **Costo:** dal porto di oggi 856 triangoli, oppure 8.333 dove il mare è aperto; nella cittadina 17.861. Sul PC dal porto non toglie fps.
- **Fonte:** pratica comune (caricare il mondo a zone); scritta da noi.
- **Esito in breve:** nel cloud il terreno è pronto prima che Wren arrivi; sul PC il porto costa uguale
- **Problema:** una zona in più, sempre in memoria, peserebbe anche sul porto da cui non si vede.
- **Come funziona:** tre stati (niente, sagoma, tutta) scelti da stanze invisibili. I volumi si leggono e si costruiscono in un altro filo del processore, poi si scambiano in un solo fotogramma. Le rupi all'orizzonte restano sempre. Se Wren arrivasse prima del terreno, il gioco lo aspetta.
- **Come si usa:** da solo nella scena. Le stanze si spostano nell'editor; `test_narrows_town_walk.gd` controlla che da nessun luogo si veda qualcosa che non c'è.
- **Misurato:** cloud: di corsa dalle saline, la cittadina è intera prima del ponte. PC, 2/1/2027 (`town_cost.tscn`, QHD pieno senza FSR 2, un avvio per scena): cinque posti del porto fra -1,0 e +7,3 fps, memoria -6 MB.
- **Limiti:** prova sui volumi in grigio; con i modelli veri il tempo di caricamento e la memoria vanno rimisurati. Il passaggio fra sagoma e cittadina intera non è stato guardato in movimento.
- **Verdetto:** **Buona, in grigio:** dal porto non costa fps. Manca la prova degli scatti mentre si corre dalle saline al ponte.

### Ombre leggere delle piante basse
- **Che cosa fa:** I ciuffi d'erba gettano l'ombra con la forma più semplice, e quelli lontani non ne gettano.
- **Stato:** nel porto di prova.
- **Dove sta:** `src/levels/narrows_porto/riva/shore_plants.gd` (`light_above`, `far_unshaded_under`), `harbour_shore.tscn`.
- **Costo:** nessuna memoria in più. Guadagno sul PC: 0,21 ms in media in QHD (29/12/2026).
- **Fonte:** pratica comune (ombre con un livello di dettaglio più basso).
- **Esito in breve:** meno triangoli d'ombra, guadagno piccolo
- **Problema:** le piante basse portano 6-9 milioni di triangoli, e il sole li disegna più volte per le ombre.
- **Come funziona:** sopra 1.500 triangoli il ciuffo vicino proietta il secondo livello; il terzo livello, oltre 26 m, non proietta per le piante più basse di 70 cm.
- **Come si usa:** `lightened = false` rimette le ombre intere, per il confronto.
- **Misurato:** PC, QHD, 29/12: rimettendo le ombre intere il fotogramma costa 0,21 ms in più in media, fino a 0,88 ([registro](../misure/REGISTRO.md), giro 2).
- **Limiti:** le ombre dei fili vicini cambiano disegno: da guardare sulle immagini.
- **Verdetto:** **Buona, guadagno piccolo, immagine da guardare.** PC, QHD: 0,21 ms in meno in media e fino a 0,88. Le ombre dei fili vicini cambiano disegno e il confronto visivo non è annotato; Full HD non misurato.

### Ombra del ciuffo lontano sui ciuffi a mezza distanza
- **Che cosa fa:** L'erba fra 8 e 26 m getta l'ombra con la forma del livello lontano.
- **Stato:** nel porto di prova.
- **Dove sta:** `src/levels/narrows_porto/riva/shore_plants.gd` (`middle_lightened`, `MIDDLE_ABOVE`).
- **Costo:** un nodo d'ombra in più per ciuffo sopra i 250 triangoli. Fa guadagnare 0,7-1,1 fps al promontorio (PC, QHD, FSR 2 al 67%, 2/1/2027).
- **Fonte:** pratica comune (ombre con un livello di dettaglio più basso).
- **Esito in breve:** 0,7-1,1 fps in più al promontorio, 0,3-0,5 in pineta, immagine uguale
- **Problema:** il sole ridisegna ogni filo fino a quattro volte; sul promontorio i ciuffi a mezza distanza valevano da soli un quarto delle ombre.
- **Come si usa:** agisce dove `light_above` è acceso; `middle_lightened = false` rimette le ombre di prima.
- **Misurato:** cloud, mezzogiorno, triangoli d'ombra: promontorio 7,21 → 5,56 milioni, pineta 6,01 → 5,45. Cambia più di 8 livelli su 255 lo 0,09% dei punti (controllo 0).
- **Verdetto:** **Buona:** PC, QHD, FSR 2 al 67%, 2/1/2027: promontorio +0,7 di giorno e +1,1 al tramonto; pineta +0,3 e +0,5, che è nel rumore.

### Piante ferme nell'ombra delle lanterne
- **Che cosa fa:** Le piante vicine a una lanterna le prestano una sola sagoma ferma: la lanterna disegna le ombre una volta e le tiene, invece di rifarle a ogni fotogramma.
- **Stato:** nel porto di prova.
- **Dove sta:** `src/levels/narrows_porto/lantern_shade.gd`, chiamata da `NarrowsZone` e `NarrowsPorto`; test `tests/integration/levels/test_narrows_lantern_shade.gd`.
- **Costo:** un oggetto in più, solo ombra, per ogni pianta vicina a una lanterna.
- **Fonte:** inventata, dal codice di Godot 4.7.2 (`renderer_scene_cull.cpp`, `material_is_animated`).
- **Esito in breve:** da 1 a 4 fps in più al tramonto, 1,6-2,1 milioni di triangoli in meno
- **Problema:** Godot tiene l'ombra di una lampada finché lì dentro non si muove niente, ma un materiale con `TIME` per lui si muove sempre. Bastava una felce nel raggio e la lanterna ridisegnava muri, tetti e stanze a ogni fotogramma, sei volte. In più le lampade ignorano la distanza di visibilità: tutti i livelli di ogni pianta finivano nell'ombra insieme.
- **Come funziona:** la pianta vera passa su uno strato che le lanterne saltano e il sole no; una copia che fa solo ombra, con le foglie senza vento, sta su uno strato che solo lanterne e fuochi disegnano.
- **Come si usa:** niente da fare per le piante di `ShorePlants`. Un oggetto con `TIME` nel materiale vicino a una lanterna va escluso dalla sua ombra o reso fermo. Si conta con `tools/godot/harbour_shadow_census.tscn`.
- **Misurato sul PC** (f08e8324 → e2dbcb55, GTX 1660 Super, FSR 2 al 67%, tre giri alternati, mediana; fps medi e 1% peggiore): in QHD porta al tramonto 53 (49) → 55 (50), banchina al tramonto 63 (57) → 64 (58), banchina di giorno 72 uguale; in Full HD 76 (66) → 78 (69), 90 (78) → 94 (81), di giorno 106 → 107. Triangoli in QHD al tramonto: porta 16,5 → 14,9 milioni, banchina 11,2 → 9,3. Processore 0,4-0,6 ms in meno, memoria uguale.
- **Contato in cloud:** triangoli, tramonto, vista più ombre, con la PR 1068: porta 15,8 → 12,3 milioni, banchina 11,1 → 8,5. Senza la 1068: porta 23,8 → 17,9, banchina 14,2 → 9,7. Di giorno le lanterne sono spente e non cambia nulla. [Immagine](../../production/qa/evidence/narrows-porto/lanterne-ferme/felci-prima-dopo.jpg) con texture ridotte.
- **Limiti:** l'ombra fatta dalla lanterna non oscilla più con la pianta. Se Wren è vicina la lanterna ridisegna comunque, perché si muove lei: nel conto in cloud era ferma, e per questo sul PC si guadagna meno. Con una sagoma che si muove al suo posto tornano 1,9 milioni alla porta (tre lanterne e il fuoco della rimessa) e 0,4 alla banchina.
- **Verdetto:** **Guadagno piccolo ma misurato.** Valerio ha approvato l'ombra ferma (D-133).

### Stanze lontane fuori dall'ombra del sole
- **Che cosa fa:** Oltre 25 m la sagoma di una stanza non entra più nell'ombra del sole e i suoi arredi passano prima ai livelli leggeri.
- **Stato:** nel porto di prova. Nelle quattro stanze.
- **Dove sta:** `src/levels/narrows_porto/lit_room.gd` (`SUN_LAYER`, `SUN_NEAR`, `FAR_DETAIL`).
- **Costo:** nessuno. Fa guadagnare 0,5-2 fps (PC, QHD, FSR 2 al 67%, 2/1/2027).
- **Fonte:** inventata, dopo aver contato che cosa pesa vista per vista.
- **Esito in breve:** 0,5-2 fps in più, immagine uguale
- **Problema:** di giorno il sole ridisegnava le sagome di tutte e quattro le stanze da qualunque punto del porto, anche se la regola scritta era "entro 10 m": valeva solo per il cielo aperto.
- **Come si usa:** `lightened = false` su una stanza rimette com'era, per il confronto. Una lampada di fuori esclude anche `LitRoom.SUN_LAYER`.
- **Misurato:** cloud, mezzogiorno, promontorio: ombre 7,21 → 5,81 milioni, in vista 7,64 → 7,21. Al tramonto il sole è dietro la facciata e si alleggerisce solo ciò che è in vista.
- **Verdetto:** **Buona:** PC, QHD, FSR 2 al 67%, 2/1/2027: promontorio +1,7 di giorno e +0,5 al tramonto, pineta +2,0 e +0,9.

### Livelli di dettaglio per rocce con le UV spezzate
- **Che cosa fa:** Dà alle rupi e alla secca i livelli lontani che Godot non riusciva a fare.
- **Stato:** scartata.
- **Dove sta:** tolta dal gioco; il codice è nella PR 1069, commit b0a4fdb9 (`rock_import.gd`).
- **Costo:** nessun guadagno: 0,0-0,4 fps, dentro il rumore (PC, QHD, FSR 2 al 67%, 2/1/2027).
- **Fonte:** inventata.
- **Esito in breve:** meno triangoli, ma nessun fps in più
- **Problema:** le UV delle rocce sono fatte di migliaia di isole. Il semplificatore non può togliere uno spigolo su una cucitura: nessuno dei circa 960.000 triangoli di roccia aveva livelli lontani. Lo shader però non legge mai le UV, perché stende la grana dalla posizione nel mondo.
- **Come funziona:** all'importazione si tolgono UV e tangenti e si generano i livelli, per il colore e per l'ombra.
- **Come si usa:** solo per i materiali elencati in `UNWRAPPED`, che non leggono le UV.
- **Misurato:** cloud, pineta a mezzogiorno: 0,26 milioni in meno in vista e altrettanti nelle ombre; promontorio 0,05 e 0,07.
- **Limiti:** guadagno piccolo dove la roccia è vicina.
- **Verdetto:** **Non buona:** PC, QHD, FSR 2 al 67%, 2/1/2027: promontorio +0,2 e 0,0 fps, pineta +0,4 e +0,3, con 0,5 di rumore fra i giri. Scartata.

### Vento spento sulle foglie lontane
- **Che cosa fa:** Il livello più lontano di piante basse e pini sta fermo: da lì il vento sposta circa un punto.
- **Stato:** nel porto di prova.
- **Dove sta:** `assets/art/environments/narrows_riva/foglie_porto_ferme.gdshader`, `aghi_netti_fermi.gdshader`; li mette `shore_plants.gd`.
- **Costo:** nessuno. Fa guadagnare 0,5-0,8 fps (PC, QHD, FSR 2 al 67%, 2/1/2027).
- **Fonte:** pratica comune (Fortnite, Horizon Zero Dawn); il motivo è nel [codice di Godot](../ricerche/alleggerimento/README.md).
- **Esito in breve:** 0,5-0,8 fps in più, stessa immagine da fermi
- **Problema:** con FSR 2 tutto ciò che si muove con `TIME` passa in una passata a parte, dove il vertice si calcola due volte.
- **Come funziona:** la stessa formula del vento con il tempo fermo a zero: ogni pianta resta piegata a modo suo.
- **Verdetto:** **Buona, ma piccola:** PC, QHD, FSR 2 al 67%, 2/1/2027: promontorio +0,8 di giorno e +0,7 al tramonto, pineta +0,5 e +0,5; il rumore arriva a 0,5.

### Vento delle piante con l'orologio del mare
- **Che cosa fa:** Le piante basse si muovono come prima, ma il tempo del vento lo dà il gioco e non il motore.
- **Stato:** nel porto di prova. PR 1089.
- **Dove sta:** `assets/art/environments/narrows_riva/foglie_porto.gdshader` (`OROLOGIO`), `foglie_porto.gdshaderinc`; il tempo è `water_time`, che porta avanti `harbour_sea.gd`.
- **Costo:** nessuno. Fa guadagnare 1,1-1,9 fps da solo (PC, QHD, FSR 2 al 67%, 2/1/2027).
- **Fonte:** inventata, leggendo il codice di Godot 4.7.2.
- **Esito in breve:** 1,1-1,9 fps in più, stessa immagine
- **Problema:** con `TIME` nello shader il motore calcola due volte ogni vertice e disegna le foglie in una passata a parte, per dire a FSR 2 di quanto si sono mosse.
- **Come funziona:** la formula del vento è la stessa. FSR 2 vede le foglie come ferme: in un fotogramma si spostano di meno di un quinto di punto, e non lasciano scie.
- **Come si usa:** solo per movimenti così piccoli, e solo dove c'è `HarbourSea`: senza, le foglie stanno ferme. Gli aghi dei pini usano ancora `TIME`.
- **Misurato:** cloud, scena ridotta con FSR 2 al 67% e camera ferma: nessuna scia ingrandendo; i punti che cambiano fra i due orologi (5,2%) sono quanti ne cambiano fra due riprese con `TIME` (4,9%), nitidezza 25,5 e 25,4. PC: nel gioco già alleggerito 1,1-1,9 fps, quanto togliere del tutto il vento; con l'erba di prima erano 2,0-3,8.
- **Limiti:** non provato a 30 fotogrammi al secondo né con la camera in movimento. Il motore non sa più che le foglie si muovono: nelle lampade che tengono la loro ombra le foglie restano ferme, come già deciso per le lanterne (D-133).
- **Verdetto:** **Buona:** PC, QHD, FSR 2 al 67%, 2/1/2027: 1,1-1,9 fps da solo nel gioco alleggerito, senza differenze visibili da fermi.

### Vento delle foglie calcolato nel mondo
- **Che cosa fa:** La spinta del vento si somma alla foglia già al suo posto nel mondo, senza riportarla prima nel modello.
- **Stato:** in prova: misurata sul PC, resta; entra con la PR 1121.
- **Dove sta:** `assets/art/environments/narrows_riva/foglie_porto.gdshaderinc`, `chiome_alberi.gdshaderinc` e i nove shader che li usano (`render_mode world_vertex_coords`); test `tests/unit/levels/test_shore_plants.gd`.
- **Costo:** nessuno. Fa guadagnare fino a 0,21 ms.
- **Fonte:** pratica di Godot, trovata leggendo il codice ([ricerca](../ricerche/alleggerimento/tecniche-nuove-giro-2-2027-01-02.md), n. 2).
- **Esito in breve:** stessa immagine, salvo arrotondamenti
- **Problema:** per ogni vertice si calcolava la matrice inversa del modello, e subito dopo il motore rimoltiplicava per quella diritta: i due conti si annullavano.
- **Come funziona:** con `world_vertex_coords` il motore consegna i vertici già nel mondo.
- **Come si usa:** chi include uno dei due file deve chiedere `world_vertex_coords`; un test lo controlla. Confronto: `tools/godot/harbour_leaves.tscn`, voce "conto inutile nel vento".
- **Misurato:** cloud, scena ridotta a risoluzione piena: cambia lo 0,01% dei punti sulle piante basse, nessuno sugli alberi. PC (a5ff1a1df, QHD, FSR 2 al 67%, 2/1/2027, un solo avvio, tolta dalla versione nuova): guadagno in tutte e sei le viste, fino a 0,21 ms; cambia al massimo lo 0,16% dei punti.
- **Limiti:** il guadagno è sotto la soglia di 0,3 ms. Resta in deroga, decisa il 2/1/2027 dal coordinatore: l'immagine quasi non cambia e il guadagno c'è in ogni vista.

### Foglie lette meno fini con FSR 2
- **Che cosa fa:** Con FSR 2 le immagini delle foglie si leggono alla finezza che decide il motore, senza la nitidezza in più chiesta dal nostro shader.
- **Stato:** in prova: misurata sul PC, resta per scelta di Valerio (D-150); entra con la PR 1121.
- **Dove sta:** variabile globale `leaf_sharpness` (`project.godot`), letta da `foglie_porto.gdshaderinc` e `chiome_alberi.gdshaderinc`; la imposta `shore_plants.gd` (`sharpness_for`).
- **Costo:** un po' di nitidezza. Fa guadagnare fino a 0,58 ms.
- **Fonte:** codice di Godot 4.7.2 ([ricerca](../ricerche/alleggerimento/tecniche-nuove-giro-2-2027-01-02.md), n. 5).
- **Esito in breve:** foglie appena più morbide: si nota solo ingrandendo
- **Problema:** con FSR 2 al 67% Godot legge già tutto più fine di 0,58 livelli; le foglie ne chiedevano altri 0,7.
- **Come funziona:** vale 0 con FSR 2 e 1 senza: a risoluzione piena le foglie restano come prima.
- **Come si usa:** confronto con `tools/godot/harbour_leaves.tscn`, voce "immagini lette più fini", e `tools/misure/foglie_confronto.py`.
- **Misurato:** cloud, scena ridotta, 640 × 360 con FSR 2 al 67%, camera ferma: cambia il 5% dei punti; nitidezza -2,5% sulle piante basse e -6% su pini e alberi; luce della scena quasi uguale (-0,1 e +0,5 su 255). In movimento il brulichio non cambia, ma quella ripresa è a bassa risoluzione. PC (a5ff1a1df, QHD, FSR 2 al 67%, 2/1/2027, un solo avvio, tolta dalla versione nuova): fino a 0,58 ms; cambia il 3-10% dei punti, nitidezza -1,3-2%, aghi di pino al tramonto un po' più chiari; in movimento sfarfallio uguale entro lo 0,3%, in pineta al tramonto +2%.
- **Limiti:** toglie circa il 4% di nitidezza agli aghi (QHD, pineta): Valerio l'ha vista e accettata.

### Foglie senza rilievo dal secondo livello
- **Che cosa fa:** Le piante basse oltre i primi metri (5-8 secondo la pianta) non leggono più il rilievo della singola foglia.
- **Stato:** in prova: misurata sul PC, resta; entra con la PR 1121.
- **Dove sta:** `foglie_porto_lisce.gdshader`, `foglie_porto_ferme_lisce.gdshader` in `assets/art/environments/narrows_riva/`; li mette `shore_plants.gd` (`flat_of`).
- **Costo:** nessuno. Il banco della PR 1089 dava 1,1-2,1 fps con una versione un po' più leggera; questa fa guadagnare fino a 0,298 ms.
- **Fonte:** pratica comune (materiali più semplici da lontano).
- **Esito in breve:** nessuna differenza a occhio nelle immagini del cloud
- **Problema:** dal secondo livello il rilievo di una foglia è più piccolo di un punto dello schermo, ma costava una lettura fine e i conti per girare la luce.
- **Come funziona:** la luce segue la forma della carta. Quanta luce attraversa la foglia si legge ancora, dalla copia piccola della stessa immagine: con un valore unico per tutte le specie petali ed erba cambierebbero tono.
- **Come si usa:** solo piante basse: gli aghi dei pini tengono il rilievo, gli alberi pieni lo perdono già al terzo livello. Confronto: voce "rilievo dal secondo livello" dello stesso banco.
- **Misurato:** cloud, stessa scena: cambia lo 0,3% dei punti, quanto fra due riprese uguali; nitidezza -1%, luce uguale. PC (a5ff1a1df, QHD, FSR 2 al 67%, 2/1/2027, un solo avvio, tolta dalla versione nuova): fino a 0,298 ms; cambia al massimo lo 0,08% dei punti.
- **Limiti:** resta una lettura, quindi rende meno della prova della PR 1089. È appena sotto la soglia di 0,3 ms: resta in deroga, per la stessa ragione del vento.

### Fili d'erba con meno tratti
- **Che cosa fa:** I ciuffi di festuca hanno fili fatti di meno pezzi.
- **Stato:** nel porto di prova. PR 1089.
- **Dove sta:** `src/levels/narrows_porto/riva/fescue_blades.gd`, `cliff_import.gd`; test `tests/unit/levels/test_fescue_blades.gd`.
- **Costo:** nessuno. Fa guadagnare 0,7-1,0 fps da solo (PC, QHD, FSR 2 al 67%, 2/1/2027).
- **Fonte:** pratica comune (fili d'erba con meno segmenti da lontano).
- **Esito in breve:** circa un terzo di triangoli in meno nei ciuffi vicini
- **Problema:** la festuca da sola vale 11-15 fps. Al promontorio sono 2,5 milioni di triangoli entro 26 m, con fili spesso più sottili di un punto.
- **Come funziona:** all'importazione il filo vicino passa da 5 tratti a 3, quello a mezza distanza da 3 a 2 e diventa largo 1,3 volte, per non far sembrare il ciuffo più rado. Spighe e cespugli non cambiano.
- **Misurato:** cloud, triangoli per ciuffo: festuca a 2.700 → 1.760 da vicino e 552 → 408 a mezza distanza, b 3.780 → 2.520 e 774 → 588, c 1.700 → 1.020 e 342 → 228. PC, con l'orologio del mare e i ciuffi dettagliati solo fino a 5 m: promontorio da 45,8 a 50,1 fps di giorno e da 42,2 a 46,2 al tramonto, rupe A da 54,8 a 60,4 e da 50,4 a 55,6.
- **Limiti:** i fili larghi, visti a meno di 8 m, fanno sembrare il ciuffo più grezzo.
- **Provato e scartato:** disegnare il secondo e il terzo livello senza ritagliare la sagoma: 0,1-0,3 fps, nel rumore. Luce calcolata sui vertici: da -0,4 a +0,4 fps. Ciuffi dettagliati solo fino a 5 m: 0,9-1,6 fps, scartato da Valerio (D-137) per le foglie visibilmente più larghe fra 5 e 8 m ([confronto](../../production/qa/evidence/narrows-porto/ciuffi-5-metri-prima-dopo-2027-01-02.jpg)).
- **Verdetto:** **Buona**, guadagno piccolo: PC, QHD, FSR 2 al 67%, 2/1/2027: 0,7-1,0 fps da sola.

### Regolarità misurata camminando
- **Che cosa fa:** Misura la durata di ogni fotogramma lungo i percorsi del porto, per trovare gli scatti che le medie nascondono.
- **Stato:** strumento in uso.
- **Dove sta:** [prova](../../tools/godot/harbour_walk.gd) e [registro delle misure](../misure/REGISTRO.md).
- **Costo:** nessuno nel gioco.
- **Fonte:** adattata dal banco del porto.
- **Come funziona:** Wren viene posato fotogramma per fotogramma lungo ogni percorso alla velocità di camminata (7,5 cm a fotogramma), due volte; si scrivono media, 95° e 99° percentile, massimo, scatti e i punti peggiori.
- **Misurato:** il 29/12/2026, 68 passaggi in QHD e 68 in Full HD, nessuno scatto; il tratto più pesante è il Ponte di corda al tramonto, 25,0 e 17,5 ms di media.
- **Limiti:** la fisica e le animazioni di Wren non girano, si misura il disegno.

### FSR 2 al 67% e scheda Prestazioni
- **Che cosa fa:** Disegna il 3D più piccolo e lo ricostruisce alla grandezza dello schermo; chi gioca sceglie quanto dal menu Prestazioni.
- **Stato:** in gioco. Accesa di partenza al 67% (D-096).
- **Dove sta:** `src/core/settings/graphics_settings.gd`, `src/ui/settings/graphics_screen.gd`, `src/ui/menu/options_hub.gd`, prova `tools/godot/harbour_options.tscn`. PR 955.
- **Costo:** guadagno medio nel porto 5,3 ms in QHD e 3,3 in Full HD, fino a 8,8 e 5,3 sulla rupe al tramonto; circa 42 MB di memoria video in più in QHD (GTX 1660 Super, 29/12/2026, contro la risoluzione piena con il suo antialiasing).
- **Fonte:** trovata (FSR 2.2 di Godot).
- **Esito in breve:** il guadagno più grande misurato, circa un quarto del fotogramma
- **Problema:** a risoluzione piena il porto in QHD non arriva a 60 fps, soprattutto al tramonto.
- **Come funziona:** in QHD disegna 1715 × 965 punti, in Full HD 1286 × 724, e li unisce a quelli dei fotogrammi prima. Fa anche da antialiasing, quindi l'altro si spegne.
- **Misurato:** media delle 8 viste, QHD / Full HD: piena 20,6 / 14,0 ms; 77% 17,3 / 11,9; 67% 15,3 / 10,7; 59% 13,8 / 9,9; 50% 12,3 / 9,0. Con il sole in movimento le ombre stanno ferme come a risoluzione piena; con la camera che scivola l'immagine trema meno, tranne sulla banchina in QHD, dove trema di più anche senza ombre.
- **Limiti:** misurata nel porto; nelle altre terre va guardata. Ingrandendo due volte, il bordo delle ombre ha un pettine finissimo.
- **Provato e scartato:** ombre meno morbide di un gradino con FSR 2 acceso: fino a 1,6 ms in meno al tramonto in QHD, ma il bordo si stringe e si vede.
- **Verdetto:** **Buona, adottata.** Media di 8 viste nel porto: QHD da 49 a 65 fps, Full HD da 71 a 93, con circa 42 MB di memoria video in più in QHD. Restano sotto i 60 fps in QHD la rupe al tramonto (48) e la porta al tramonto (54). Nelle altre terre non è stata guardata.

### Limite a 30 fotogrammi al secondo
- **Che cosa fa:** Tiene il gioco a 30 fotogrammi regolari, per chi preferisce un ritmo costante.
- **Stato:** in gioco. Scelta del menu Prestazioni, spenta di partenza.
- **Dove sta:** `src/core/settings/graphics_settings.gd`; prova `tools/godot/harbour_walk.tscn`. PR 955.
- **Costo:** nessuno.
- **Fonte:** trovata (funzione di Godot).
- **Problema:** dove il gioco non arriva a 60 fps il ritmo cambia da un punto all'altro.
- **Esito in breve:** ritmo regolare, nessuno scatto in 34 passaggi
- **Misurato:** al tramonto con v-sync, 33,3 ms di media; il fotogramma più lungo 36,5 ms in QHD e 36,7 in Full HD (GTX 1660 Super, 29/12/2026).
- **Verdetto:** **Buona per chi vuole un ritmo costante:** al tramonto 33,3 ms di media, fotogramma più lungo 36,5 ms in QHD e 36,7 in Full HD, nessuno scatto. Non aumenta gli fps.

### Piante piccole fuori dall'ombra del cielo aperto
- **Che cosa fa:** Le piante sotto i 70 cm non entrano nell'ombra della luce del cielo, dove non lasciavano traccia.
- **Stato:** nel porto di prova.
- **Dove sta:** `src/levels/narrows_porto/riva/shore_plants.gd` (`LOW`, `LOW_LAYER`), `src/levels/narrows_porto/open_sky.gd`. PR 955.
- **Costo:** al tramonto 0,46 ms in meno sulla rupe A in QHD e 0,35 in Full HD; 0,07 e 0,06 di media (GTX 1660 Super, 29/12/2026).
- **Fonte:** nostra.
- **Problema:** le piante sotto i 70 cm venivano disegnate nell'ombra della luce del cielo senza lasciare traccia.
- **Esito in breve:** immagine identica, guadagno piccolo al tramonto
- **Misurato:** nessun punto diverso nelle viste confrontate.
- **Provato e scartato:** togliere tutte le piante basse: 0,74 ms in meno sulla rupe, ma cambiano 10.284 punti.
- **Verdetto:** **Buona, guadagno piccolo:** al tramonto sulla rupe A 0,46 ms in meno in QHD e 0,35 in Full HD (media delle viste 0,07 e 0,06), immagine identica.

### Luci delle stanze a metà memoria e tetto per il porto
- **Che cosa fa:** Le quattro stanze occupano meno memoria con la stessa immagine, e GitHub avvisa quando il porto cresce troppo.
- **Stato:** in gioco. Nelle quattro stanze; il controllo gira su ogni PR.
- **Dove sta:** [tech/memoria-texture.md](../tech/memoria-texture.md), `tools/ci/scene_memory.py`, `tools/ci/scene_memory.gd`.
- **Costo:** fa risparmiare 138 MB (66 di luci, 71 di copie per le ombre), calcolati nel cloud. Fps da misurare sul PC.
- **Fonte:** inventata.
- **Immagine:** [prima e dopo](../../production/qa/evidence/narrows-porto/memoria/luci-stanze-prima-dopo-2027-01-01.jpg)
- **Esito in breve:** 138 MB in meno, stessa immagine
- **Problema:** le luci cotte delle stanze stavano in memoria a 8 byte per punto, e Godot faceva una seconda copia dei modelli per ombre che le stanze non proiettano.
- **Come funziona:** le luci sono in RGBE, 4 byte per punto. I modelli delle stanze non fanno ombra e le loro sagome sono già leggere: la copia in più è spenta nell'importazione. Il controllo somma i pesi di ciò che la scena carica e li confronta con l'elenco salvato.
- **Come si usa:** istruzioni, tetto e che cosa fare quando si supera in [tech/memoria-texture.md](../tech/memoria-texture.md).
- **Misurato:** cloud, 51 coppie di foto a 1280 × 720 in quattro stanze e tre ore: differenza massima 1 su 255, tranne un solo pixel a 5. Una stanza per volta, senza Wren, texture ridotte in entrambe le versioni.
- **Provato e scartato:** compressione BC6H delle luci, errore medio del 6-10%.
- **Limiti:** il conteggio viene dai file, non dalla scheda.
- **Verdetto:** **Buona per la memoria, da confermare in fps.** Cloud: 138 MB in meno e immagine uguale. Manca la misura sul PC prima e dopo.

### Ruvidità e occlusione in formato leggero
- **Che cosa fa:** Le immagini che dicono quanto una superficie è ruvida e dove fa ombra occupano metà memoria, a pari risoluzione.
- **Stato:** in gioco, sedici immagini del porto.
- **Dove sta:** `compress/high_quality=false` nei `.import` delle `_orm` elencate in [tech/memoria-texture.md](../tech/memoria-texture.md#ruvidità-e-occlusione-in-bc1).
- **Costo:** fa risparmiare fino a 72,7 MB, calcolati dal formato: 17,3 ovunque (esterni) e altri 55,3 nel punto peggiore, con tutte le stanze vicine. Da quando le texture intere delle stanze si leggono solo da vicino, lontano dalle case restano quasi solo i 17,3. Fps: nessun guadagno atteso.
- **Fonte:** trovata. Unreal comprime così le maschere dei materiali.
- **Immagine:** [oggi, leggero e differenza](../../production/qa/evidence/narrows-porto/ruvidita-formato-leggero-2027-01-02.jpg)
- **Esito in breve:** da 17 a 73 MB in meno secondo il luogo, uguale a occhio a mezzo metro
- **Problema:** le `_orm` erano in BC7, 16 byte ogni 4 × 4 punti, come i colori.
- **Come funziona:** BC1 ne usa 8. La ruvidità sta nel verde, il canale che BC1 conserva meglio.
- **Come si usa:** un'immagine alla volta, solo dopo il confronto. Passa se a 0,5 m, controluce, meno dell'1% dei pixel cambia di oltre 8 su 255, asciutta e bagnata, a mezzogiorno e al tramonto, e se nel gioco i riflessi restano uguali a occhio.
- **Misurato:** PC, QHD, FSR 2 al 67%, tre giri alternati (24aefde00 e b1a05792b, 2/1/2027): contatore di Godot da 2992 a 2942 MB alla spiaggia e da 3383 a 3310 davanti alla locanda; fps uguali entro 0,4. Riflessi uguali a occhio in 10 coppie di foto senza FSR 2, anche sul bagnato al tramonto; pixel oltre 8 alla locanda 0,12% asciutta e 0,26% bagnata. Cloud, compressore di Godot 4.7.2, 27 immagini in una scena di prova piana, ritaglio al 100% di 2560 × 1440. Nelle sedici scelte la ruvidità si sposta in media di 1,5-3,4 su 255 (BC7 0,0-0,5) e i pixel oltre 8 sono al massimo lo 0,71%. Anche la pietra della banchina bagnata dalla marea, con il suo shader: 0%.
- **Provato e scartato:** sale grosso (12% dei pixel, chiazze visibili), tessuto grezzo, legno di barca, intonaco, terra dell'orto, ardesia lontana, legno, corteccia, ardesia, corno: fra 1 e 5%, per 12 MB in tutto. Ferro, ferro battuto e vernice: sbaglia il metallo.
- **Limiti:** sul PC la conta dei pixel vale solo alla locanda: in banchina le nuvole erano in posizioni diverse e sulla spiaggia asciutta la camera era spostata di poco, quindi lì c'è solo il giudizio a occhio. Alla spiaggia il calo (50 MB) è più dei 17 calcolati, motivo non cercato. Nella prova in cloud luci e cielo non sono quelli del porto e i materiali senza il loro colore (corda, terracotta, testa di ceppo, stoccafisso, tela) sono provati su un grigio. Un'immagine con il canale del metallo tutto a zero finirebbe in un altro formato, pesante come BC7.
- **Verdetto:** **Buona per la memoria.** Sul PC da 50 a 73 MB in meno, stessi fps, riflessi uguali a occhio.

### Texture intere solo da vicino
- **Che cosa fa:** Un luogo tiene sempre in memoria una copia piccola delle sue texture (512 pixel); quelle intere si leggono dal disco quando la telecamera si avvicina ed escono quando se ne va. Non manca mai niente: se il disco è in ritardo, per un momento un muro è meno nitido.
- **Stato:** in prova, nelle quattro stanze del porto.
- **Dove sta:** `src/rendering/near_textures.gd` (`NearTextures`), usata da `LitRoom`; copie in `interni/lontano/`, fatte da `tools/pipelines/copie_lontane.py`; prova in `tools/godot/near_rooms_check.tscn`; test `tests/unit/rendering/test_near_textures.gd`.
- **Costo:** nessuno a schermo; sul filo principale al massimo 0,15 ms per fotogramma nella prova, senza scheda video. Scatti e fps sul PC da misurare.
- **Fonte:** inventata; è la parte semplice del caricamento delle texture a richiesta, che Godot ha solo dalla 4.8.
- **Esito in breve:** sul PC 168 MB in meno solo lontano da ogni stanza; picco e fps invariati
- **Problema:** le superfici delle stanze sono 4096 pixel e restavano sulla scheda anche con Wren sulla spiaggia, quando la scheda ne legge solo i livelli piccoli.
- **Come funziona:** oltre 8 m dalla stanza uno schermo di 1440 righe non mostra più di 180 pixel al metro, e la copia da 512 ne ha almeno altrettanti. L'intera si chiede a 20 m (8 più 2 secondi di corsa a 6 m/s) e si lascia a 26, così andando avanti e indietro sul confine non si rilegge. Lettura in secondo piano, una texture per volta; un solo cambio per fotogramma.
- **Come si usa:** si crea un `NearTextures`, gli si dà `box` (lo spazio del luogo nel mondo), lo si aggiunge sotto il luogo e per ogni texture si chiama `wear(materiale, parametro, percorso)`. Prima si fanno le copie: `python3 tools/pipelines/copie_lontane.py FILE...`. Una texture senza copia resta sempre intera. Gli strumenti che fotografano o misurano subito dopo un salto chiamano `fetch_now()` sul gruppo `near_textures`.
- **Misurato:** prova del 2/1/2027 su una macchina senza scheda video (solo le quattro stanze). Memoria delle texture: lontano 222 MB, vicino a casa e locanda 594, loggia 514, rimessa 446; allontanandosi torna a 222. Correndo a 6 m/s da 45 m le texture sono tutte intere dopo 0,5-1,3 secondi dalla richiesta, a oltre 12 m dalla stanza. Foto in QHD da 8 m con copie piccole e con texture intere, di giorno e al tramonto: differenza media sotto 0,25 su 255, singoli pixel fino a 51, niente che si veda a occhio (`production/qa/evidence/narrows-porto/memoria/stanze-da-vicino-prima-dopo-2027-01-02.jpg`). **Sul PC (2/1/2027, QHD, mezzogiorno, commit 9667ff5d7 contro ad2121ae8):** memoria contata da Godot alla rupe A da 3606 a 3438 MB, spiaggia -16, davanti alla loggia +56, vicino alle stanze +140; massimo della scheda invariato (circa 4370 MB), fps medi invariati nelle 9 viste, 1% peggiore in loggia da 63 a 55 (causa non chiarita), nessuno scatto entrando e uscendo.
- **I 140 MB in più:** non sono texture doppie. Nella prova con le quattro stanze vicine insieme, 36 texture su 36 esistono una volta sola. Dopo il primo caricamento il totale di Godot resta più alto di 120 MB senza che crescano né texture né buffer, e al secondo giro non aumenta. Spiegazione più probabile, dal codice di Godot 4.7.2: i buffer di trasferimento (`_acquire_transfer_worker`), che crescono e non si restituiscono. Sono chiesti come memoria del processore, quindi non dovrebbero occupare la scheda. Da confermare leggendo la memoria della scheda vista per vista. Caricare una texture per volta in tutto il gioco non li riduce: provato e tolto.
- **Limiti:** le texture condivise escono solo quando sono lontani tutti i luoghi che le usano: davanti alla loggia pietra, legno e calce restano. `intonaco_calce` (64 MB) la usano anche i muri esterni (`calce.tres`) e non esce mai. Luci cotte e modelli delle stanze (circa 190 MB) restano sempre caricati, tranne in casa e locanda ([stanza finta](#stanza-finta-dietro-le-finestre)).
- **Verdetto:** **Da rivedere**: nel porto, raccolto, quasi ovunque una stanza è entro 20 m e il picco non scende. Può servire quando le zone saranno di più e lontane fra loro.

### Stanza finta dietro le finestre
- **Che cosa fa:** Da lontano una stanza non è in memoria: al suo posto si vedono le sue fotografie, stese sulla sagoma che già serve per le ombre. Hanno la profondità giusta mentre si cammina e la luce dell'ora e del fuoco. La stanza vera entra a 20 m ed esce a 26.
- **Stato:** in gioco, nella casa dei pescatori e nella locanda.
- **Dove sta:** `src/levels/narrows_porto/room_photo.gdshader`, `room_swap.gd` (`RoomSwap`) e `lit_room.gd`; punti di ripresa in `*_foto.tres` (`RoomPhoto`); fotografie fatte da `tools/godot/photo_rooms/photo_rooms.sh`; test `tests/unit/levels/test_narrows_room_photos.gd`.
- **Costo:** meno della stanza vera: su una macchina senza scheda video la vista di fronte passa da 6085 a 4726 ms alla locanda e da 6920 a 4569 alla casa (22 e 34% in meno; conta solo il rapporto). Sul PC gli fps medi non cambiano da fermi né camminando (casa 71, locanda 63).
- **Fonte:** idea di Valerio (2/1/2027), dall'«interior mapping» di Joost van Dongen usato in Marvel's Spider-Man; qui adattata alle nostre stanze vere.
- **Esito in breve:** fino a 87 MB in meno con due stanze, 63 in media dai luoghi del porto; differenza quasi invisibile
- **Problema:** modelli e luci cotte delle stanze restavano sulla scheda video anche con Wren sulla spiaggia.
- **Come funziona:** ogni punto della sagoma cerca il suo colore nella fotografia che lo vede meglio: tre da fuori e sei per ogni punto dentro la stanza. L'immagine tiene anche la distanza, così un punto nascosto a una fotografia si cerca in un'altra. Una seconda serie, più piccola, tiene la luce: cielo, fuoco, sei ore di sole e riflesso della finestra. Lo shader le somma con gli stessi valori della stanza vera. La stanza vera si legge in secondo piano, si veste fuori scena quattro superfici per fotogramma e prende il posto delle foto in un fotogramma solo: nella ripresa il cambio non si vede. Dopo un salto il gioco non si ferma ad aspettarla: lo schermo resta coperto finché la stanza è vera, al massimo 5 s (`PaintWarmup.over`, gruppo `still_coming`, `LitRoom.is_missing`). Vale per caricamento, porte, viaggio rapido, ritorno dopo una sconfitta, caduta in mare e tasto N delle prove. Chi aggiunge un altro salto deve coprire lo schermo e aspettare `PaintWarmup.over`.
- **Come si usa:** si scrive `STANZA_foto.tres` con i punti di ripresa, si lancia `bash tools/godot/photo_rooms/photo_rooms.sh STANZA` e si mette la risorsa in `photo` della scena. **Le foto si rifanno dopo ogni modifica a modello, materiali o luce della stanza.** Confronto: `photo_rooms_check.tscn`; ripresa nel porto intero: `photo_rooms_film.tscn`.
- **Misurato:** PC, QHD, e6de630b: camminando (4,5 m/s) e correndo (6 m/s) la stanza diventa vera sempre oltre i 18 m; fotogramma più lungo 31 ms alla casa, 17-26 alla locanda; in quel punto vera e finta a occhio sono uguali, ingrandendo si vedono puntini chiari nelle finestre della locanda e dietro la rete della casa (`production/qa/evidence/narrows-porto/memoria/stanza-finta-cambio-di-corsa-pc-2027-01-02.jpg`). Tasto N su 34 luoghi: nessuna foto vista; un solo salto coperto, schermo nero 212-264 ms e libero dopo 911-938. Salto diretto spiaggia-locanda, 4 volte: nessuna foto, nero 332-369 ms, libero dopo 1020-1067, fotogramma più lungo 24-32. Scheda video del PC, QHD, 39643301, tre giri identici: 4187 MB alla spiaggia e 4443 alla locanda, contro 4436-4443 ovunque senza stanze al volo: circa 250 MB liberi alla spiaggia, zero alla locanda (insieme alle texture da vicino). Prima misura, PC in QHD il 2/1/2027, insieme alle texture da vicino (5830f1bb0 e d8f94ac9): contatore del gioco da 3564 a 3172 MB alla rupe A, a inizio giro, e da 3569 a 3556 alla locanda, a fine giro. Alla locanda la casa è a circa 22 m e chi ne arriva la tiene ancora: il vantaggio lì è quasi nullo. Prova di andata e ritorno con le quattro stanze, senza scheda video: 237 MB lontano, 447 davanti alla locanda, 296 di nuovo lontano; 274 dopo avere visto la rimessa, quando casa e locanda non erano ancora entrate, quindi gran parte del resto non viene da loro. Memoria contata dai file: escono 98,3 MB (casa 35,2, locanda 63,1), le foto ne costano 11,4, guadagno 86,9 con tutte e due le stanze lontane. Calcolato sulle distanze, dai 16 luoghi del porto il guadagno medio è 63 MB: 87 da banchina, rimessa, torre e spiaggia, 56 da loggia e strada delle case (la casa è entro 20 m), 31 davanti alla locanda, zero alla veleria, dove sono vicine tutte e due. Tornando da vicino la stanza vera resta fino a 26 m e la media scende a 53. Con la soglia a 12 m sarebbe 70: troppo poco per rischiare di vedere il cambio. Una lettura doppia dello stesso file (calce, modello, luce cotta) dà sempre la stessa risorsa, senza copie. Foto dalla stessa posizione a 12 m, stanza vera e finta: differenza media intorno a 1 su 255 di fronte; da 6 m, dove nel gioco c'è già la stanza vera, si notano la rete più chiara, il pavimento meno nitido e lucido e piccoli punti sui bordi (`production/qa/evidence/narrows-porto/memoria/stanze-finte-prima-dopo-2027-01-02.jpg`).
- **Provato e scartato:** aspettare il disco quando si arriva di colpo sotto i 5 m: sul PC uno scatto di 129-146 ms. Senza scheda video l'attesa della lettura era 554-584 ms e la vestizione 8-12 (58 la prima volta). Senza l'attesa (39643301, PC, QHD, FSR 2 al 67%) il fotogramma più lungo scende da 133-167 a 19-35 ms, ma le foto restano 23-24 fotogrammi, circa 0,3 s, e da dentro la stanza si notano parecchio: sfocate, bordi strappati, buchi dietro la scala (`production/qa/evidence/narrows-porto/memoria/stanza-finta-dopo-un-salto-pc-2027-01-02.jpg`). Per questo lo schermo si copre. La scatola vuota con una foto sola, come nei palazzi di Spider-Man: qui mobili, reti e soppalco si sarebbero appiattiti. Fotografie solo da dentro: la rete si stampava sull'armadio e le porte viste di lato avevano buchi; risolto con le tre riprese da fuori.
- **Limiti:** la sagoma delle ombre (15 MB nelle due stanze) resta in memoria. Ogni rientro rilegge texture grandi e può far salire il contatore di 128 MB per volta, fino a un tetto, senza occupare la scheda: è un buffer di Godot ([errore](../errori/E-270102-memoria-del-gioco-che-cresce.md)). Loggia e rimessa sono aperte sul davanti e qui non sono state provate. Le stanze vere contano intere nel tetto della memoria, che guarda il punto peggiore.
- **Verdetto:** **Da tenere.** Approvata da Valerio (D-139): circa 250 MB in meno sulla scheda lontano dalle case, stessi fps, cambio che non si nota.

### Modelli letti dal disco solo quando si vedono
- **Che cosa fa:** Le armi, gli oggetti rapidi e i vestiti tengono nei loro dati solo il nome del modello: le immagini entrano in memoria quando qualcosa li mostra ed escono quando nessuno li usa più.
- **Stato:** in gioco.
- **Dove sta:** `src/data/lazy_scene.gd`, usata da `Weapon`, `WeaponPart`, `WeaponFamily`, `SlingAmmoData`, `QuickToolData` e `Outfit`; il corpo vecchio di Wren in `src/gameplay/player/old_body.tscn`, scelto da `Player._choose_body`; test `tests/unit/player/test_wren_memory.gd`.
- **Costo:** nessuno: a memoria libera gli stessi fps, in QHD e in Full HD.
- **Fonte:** inventata.
- **Esito in breve:** 1,1 GB di memoria in meno nel porto e niente crollo in QHD quando la memoria si riempie
- **Problema:** con il Wren realistico acceso, il vecchio corpo e tutte le sue armi erano nascosti ma caricati: `player.tscn` e `player_stats.tres` li nominavano, e Godot carica tutto ciò che un file nomina.
- **Come funziona:** nei `.tres` il modello è un percorso di testo (`hero_scene_path`), non un collegamento. La proprietà con il nome di prima (`hero_scene`) lo carica quando qualcuno la legge. Con il Wren realistico nessuno la legge.
- **Come si usa:** per sapere se un modello c'è si guarda il percorso (`hero_scene_path.is_empty()`), perché leggere `hero_scene` lo carica. Ciò che serve all'improvviso si tiene pronto prima, come `EquipmentRig._keep_at_hand`. Uno strumento che ha bisogno del corpo vecchio spegne `game/wren/realistic` prima di creare Wren.
- **Misurato:** lente della memoria sul PC dell'1/1/2027, prima della modifica: vecchio Wren 345 MB, armi 372 MB, superfici delle armi 224 MB, oggetti rapidi 64 MB. Dopo, nessuno di questi file è più collegato alla scena del porto né resta in memoria con Wren in scena. PC, 4 viste ferme a mezzogiorno, FSR 2 al 67%, 3 giri alternati (29e5b2c68 e 87f3a5c3e): in QHD con 768 MB occupati apposta da 21-25 a 49-71 fps, 1% peggiore da 13-21 a 45-62; in Full HD da 65-93 a 68-103. A memoria libera 50-73 in QHD prima e dopo. Memoria del gioco in QHD da 4.822 a 3.734 MB. Immagini di Wren (fodero, mano, colpo, corsa) identiche pixel per pixel, in una scena di prova con texture ridotte.
- **Limiti:** basta un `preload` o un collegamento in una scena per riportare tutto in memoria: il test segue i collegamenti dal giocatore e dice chi li ha rimessi.
- **Verdetto:** **Buona.** Non rende il gioco più veloce a memoria libera, ma toglie il crollo quando la scheda è piena.
