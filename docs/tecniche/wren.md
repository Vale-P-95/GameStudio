# Wren: pelle, capelli, occhi e abiti

Torna all'[indice di tutte le tecniche](../TECNICHE.md). Come si compila una scheda: [modello](../TECNICHE.md#modello-di-scheda).

### Pelle, occhi e capelli di Wren di oggi
- **Che cosa fa:** Dà a Wren pelle morbida, labbro umido, occhi che seguono lo sguardo e capelli con una fascia di luce.
- **Stato:** in gioco. È la Wren di adesso; quella nuova è in prova nelle altre schede di questa pagina.
- **Dove sta:** `assets/art/shaders/wren_skin.gdshader`, `wren_eye.gdshader`, `wren_hair.gdshader`, `wren_surface.gdshaderinc`. PR non annotata.
- **Costo:** non misurato.
- **Fonte:** nostra; scheda ricavata dal codice il 28/12/2026.
- **Immagine:** [occhi nel gioco](../../production/qa/evidence/wren-volto/11-occhi-finale.jpg)

### Dettaglio ripetibile per i vestiti dei personaggi
- **Che cosa fa:** Aggiunge trama di lino, lana e cuoio ai vestiti visti da vicino.
- **Stato:** in prova. (28/12). Materiali consegnati, non ancora montati su Wren.
- **Dove sta:** script in `tools/art/material_maker/`, grafi in `assets/art/characters/wren/materials/`. Scheda dalla PR 901.
- **Costo:** Memoria calcolata in BC7, circa 2,7 MB a materiale e 5,3 MB le maschere. Millisecondi non misurati.
- **Fonte:** nostra.
- **Problema:** il colore del modello è uno solo per tutto l'atlante e da vicino cuoio e tessuti sono lisci.
- **Come funziona:** tasselli 1024 con normali e un dettaglio impacchettato (moltiplicatore del colore neutro, rugosità, occlusione fine), tolte le variazioni larghe per non mostrare la ripetizione. Grana da scansioni CC0; cordino e filo da un nodo shader di Material Maker. Le maschere di usura nascono dalla geometria (pieghe, bordi, sfregamento) sulle UV esistenti.
- **Come si usa:** `tools/art/material_maker/garment_surfaces.py <cartella> [--godot <bin> --mm <dir>]` e `wren_wear_masks.py <glb> <png>`. Nessun credito.
- **Trappole:** le pieghe lunghe di una scansione si riconoscono subito in un tassello di 12 cm (scegliere il ritaglio più uniforme); le costine del farsetto sono già nel modello e non vanno rifatte nel tassello.

### Testa da viste ravvicinate
- **Che cosa fa:** Costruisce la testa partendo da viste ravvicinate della tavola, molto più precise.
- **Stato:** in prova.
- **Dove sta:** [confronto](../../production/qa/evidence/wren-definitivo/testa-quattro-generatori.jpg), [prompt, job e viste](../../assets/ai-generated/prompts/wren-presa-testa-2026-12-27.md). PR 890.
- **Costo:** non misurato.
- **Fonte:** inventata
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/wren-definitivo/testa-quattro-generatori.jpg)
- **Esito in breve:** teste grandi il doppio e tre quarti veri portano lo scarto del profilo da 3,4 a 0,8 mm
- **Problema:** la prima testa 3D di Wren non gli somigliava. Nelle viste di partenza la testa era alta 640 pixel e mancavano i tre quarti.
- **Come funziona:** due tavole 4K con tre teste l'una (fronte, tre quarti, profilo; poi l'altro lato e la nuca), stessa scala e stessa riga degli occhi. Ogni vista si ritaglia su grigio uniforme e va al generatore nell'ordine che chiede.
- **Come si usa:** `python tools/blender/wren/testa_viste.py MODELLO.glb CARTELLA NOME GIRO ALTEZZA_TESTA luce,creta fronte,trequarti_sx,profilo_sx`, poi si confrontano i contorni con la tavola.
- **Misurato:** scarto medio del contorno del viso, cloud, 27/12/2026, su una testa di 23,5 cm:

| Generatore | Crediti | Profilo | Tre quarti | Fronte | Texture | In breve |
|---|---|---|---|---|---|---|
| Meshy 7.1 | 46 | 0,8 mm | 1,3 mm | 1,1 mm | 2K | forma più fedele e giovane, pelle morbida, solchi nei capelli |
| Tripo H3.1 | 18 | 0,9 mm | 2,6 mm | 0,7 mm | 4K | pelle migliore, pieghe attorno alla bocca che invecchiano |
| Rodin 2.5 | 38 | 2,3 mm | 2,1 mm | 2,4 mm | 4K | più lentiggini, testa più profonda dell'8%, segni scuri sulla fronte |
| Hunyuan 3.1 | 22 | 3,4 mm | 3,9 mm | 1,0 mm | 4K | partito dalle viste vecchie: confronto non alla pari |
- **Lezione (Valerio, 27/12/2026):** per i prossimi modelli si parte da Meshy per la forma e da Tripo per la pelle, nelle versioni più recenti e alla qualità massima, sempre da viste ravvicinate. L'unione delle due è riuscita ([scheda](#unione-elastica-di-due-teste-generate)). Per i corpi vestiti vale l'inverso: **Meshy per la forma dei volti, Tripo per i corpi vestiti** (28/12/2026), perché Tripo rende più netti unghie, bracciale, stivali e fibbia. Anche la mano destra viene da Tripo.
- **Limiti:** il contorno non dice nulla su occhi e pieghe, che si guardano nelle viste in creta. Una prova sola per generatore e un solo volto: su corpi, creature e oggetti la coppia non è ancora stata provata.

### Atlante delle ciocche da curve
- **Che cosa fa:** Disegna le ciocche di capelli in Blender e le raccoglie in una sola immagine.
- **Stato:** in prova.
- **Dove sta:** `tools/blender/wren/capelli_atlante.py`. PR 890.
- **Costo:** non misurato.
- **Fonte:** adattata
- **Esito in breve:** otto ciocche disegnate in Blender, colori presi dalla tavola, senza crediti
- **Problema:** i capelli di Wren vanno rifatti a strisce, e serve una texture di ciocche vere.
- **Come funziona:** Blender disegna otto tipi di ciocca con curve e li fotografa in una texture 4K; una seconda texture porta radice-punta, numero del filo e profondità.
- **Come si usa:** `python tools/blender/wren/capelli_atlante.py CARTELLA`.
- **Misurato:** non misurato in gioco: le strisce non sono ancora montate sulla testa.
- **Limiti:** i colori vengono dalla tavola del volto; se cambia, va rifatta.

### Unione elastica di due teste generate
- **Che cosa fa:** Unisce la forma di una testa generata con la pelle di un'altra.
- **Stato:** in prova.
- **Dove sta:** [confronto](../../production/qa/evidence/wren-definitivo/testa-meshy-tripo-contro-solo-tripo.jpg). PR 890.
- **Costo:** non misurato.
- **Fonte:** inventata
- **Immagine:** [confronto](../../production/qa/evidence/wren-definitivo/testa-meshy-tripo-contro-solo-tripo.jpg)
- **Esito in breve:** forma di Meshy e pelle di Tripo sulla stessa testa, scarto mediano 0,01 mm dalla forma
- **Problema:** Meshy ha la forma migliore, Tripo la pelle migliore, ma le due teste non coincidono.
- **Come funziona:** 478 punti del volto trovati sulle due teste danno la prima corrispondenza; una deformazione elastica in cinque giri porta Tripo su Meshy. Il colore si cuoce sulla testa finale; dalle normali di Tripo si prende solo il dettaglio sotto 2,5 mm.
- **Come si usa:** passi 01-12 in `tools/blender/wren/testa/`.
- **Misurato:** testa finale contro forma scolpita, cloud, 28/12/2026: mediana 0,01 mm, 99% entro 0,2 mm. Contro la testa solo Tripo la somiglianza con la tavola è pari (circa 1,5 mm di fronte), ma Tripo scava pieghe che invecchiano.
- **Limiti:** orecchie, orli e bocca vanno trattati a parte. Provata su un volto solo.

### Topologia MakeHuman adattata al volto
- **Che cosa fa:** Dà al volto una maglia ordinata, con anelli attorno a occhi e bocca, che si può animare.
- **Stato:** in prova.
- **Dove sta:** `tools/blender/wren/testa/05_base_makehuman.py`, `06_avvolgi.py`. PR 890.
- **Costo:** non misurato.
- **Fonte:** adattata. Maglia base di MakeHuman e unità facciali ARKit, licenza CC0, prese dal pacchetto Python `anny` 0.6.2.
- **Esito in breve:** maglia pulita da 17.905 vertici, pronta per 52 espressioni
- **Problema:** le teste generate hanno triangoli a caso: palpebre e labbra non si possono animare.
- **Come funziona:** la maglia si stende sulla forma, con anelli concentrici attorno a occhi e bocca appoggiati sul bulbo e sulle labbra.
- **Come si usa:** passi 05-07.
- **Misurato:** 17.905 vertici, circa 10-13 texel per mm sul volto a 4K.
- **Limiti:** le 52 espressioni non sono ancora trasferite. Instant Meshes è servito solo per le prove; QuadriFlow è stato provato e scartato.
- **Provato: QuadriFlow per la testa:** scartata. provato sulla forma e scartato: per le espressioni servono anelli su occhi e bocca.

### Capelli guidati dalla tavola
- **Che cosa fa:** Legge dalla tavola verso e volume dei capelli e ci posa le ciocche.
- **Stato:** in prova.
- **Dove sta:** [confronto](../../production/qa/evidence/wren-definitivo/testa-e-capelli-tavola-e-modello.jpg). PR 890.
- **Costo:** 69.346 triangoli nella prima versione, 97.610 nella seconda; il guscio è coperto dalle viste al 94%. Costo in gioco non misurato.
- **Fonte:** inventata
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/wren-definitivo/testa-e-capelli-tavola-e-modello.jpg)
- **Esito in breve:** verso dei fili e volume letti dalle quattro viste, senza crediti
- **Problema:** strisce disposte con regole scritte a mano davano un altro taglio: poco volume, ciuffo dritto, rosa fuori posto, ciocche a corda.
- **Come funziona:** le quattro viste della tavola si allineano alla testa; il tensore di struttura legge il verso dei fili, la sagoma dà lo spessore. Verso e volume finiscono su un guscio attorno alla testa; ogni striscia lo segue dalla radice e si ferma dove nella tavola i capelli finiscono.
- **Come si usa:** passi 16-22; il secondo argomento di `22_capelli.py` è il seme.
- **Secondo giro (28/12/2026):** le strisce strette da 3-7 mm con molti fili uguali parevano corde. Ora sono larghe 8-14 mm, con meno fili e più grossi, tono diverso per ciocca e onda lunga in fase con le vicine. Un'onda più corta di 5 cm sembra crespa.
- **Limiti:** la vista di profilo della tavola non coincide in profondità con quella di fronte, quindi si allinea per punti estremi. Il contrasto dei fili è ancora nel materiale di Blender: va cotto nell'atlante prima di Godot.
- **Scartato:** DiffLocks, che ricostruisce i capelli da una foto, non provato: la [licenza](https://difflocks.is.tue.mpg.de/license.html) è di un istituto di ricerca e va verificata.
- **Riflesso in controluce:** con l'indice di rifrazione normale (1,5) la sommità diventava grigia. In Blender 1,12, con riflesso tinto di bruno.
- **Provato: DiffLocks (capelli da una foto):** scartata. licenza di un istituto di ricerca, da verificare prima di un uso commerciale.

### Colletto e lacci costruiti sul collo
- **Che cosa fa:** Costruisce colletto e lacci veri attorno al collo.
- **Stato:** in prova.
- **Dove sta:** `tools/blender/wren/corpo/colletto.py`, chiamato da `05_pezzi.py`. PR 890.
- **Costo:** non misurato.
- **Fonte:** inventata
- **Esito in breve:** pezzi veri al posto del disegno spiegazzato
- **Problema:** nel modello generato colletto, camicia e lacci erano pieghe fuse e disegno strisciato.
- **Come funziona:** si misura il raggio del collo per angolo e altezza e il colletto si costruisce a quella distanza, con spessore, cordoncino e orlo di lino. La giacca si allarga dove lo toccherebbe. Il fianco del farsetto si liscia, poi si posano lacci e occhielli veri. Dove le tavole non vedono, il panno pulito copre il residuo nero del generatore.
- **Limiti:** le altezze sono scritte per questo abito.

### Colore della pelle dalla tavola
- **Che cosa fa:** Porta la pelle del modello al colore della tavola.
- **Stato:** in prova.
- **Dove sta:** `tools/blender/wren/testa/32_pelle_tavola.py`. PR 890.
- **Costo:** non misurato.
- **Fonte:** inventata
- **Immagine:** [prima e dopo](../../production/qa/evidence/wren-definitivo/volto-quattro-luci-prima-dopo.jpg)
- **Esito in breve:** scarto del volto da 7,5 a 0,8
- **Problema:** la pelle generata era più arancione della tavola e aveva perso lentiggini e barba corta.
- **Come funziona:** si confrontano i rapporti rosso/verde e verde/blu in cinque punti del volto, che non dipendono dalla luce, e si applica un solo guadagno a volto e mani. Sopracciglia, lentiggini e peli corti si aggiungono sulla texture intera, senza bordi.
- **Lezione:** la resa del render può mentire: «Khronos PBR Neutral» scurisce e satura i colori scuri (E-250).
- **Misurato:** scarto del volto dalla tavola da 7,5 a 0,8; stivali da 8,7 a 2,3.
- **Difetti dipinti su un solo lato:** se in creta la forma è pulita, `34_piega_occhio.py` prende lo stesso punto del viso dall'altro lato e lo fonde con un passaggio morbido, su colore e normali. Provato sulla piega sotto l'occhio sinistro: nessun bordo visibile a 10 cm.
- **Iride e pupilla:** il riflesso sta solo sulla cornea. Se riflette anche l'iride, la pupilla diventa grigia.

### Cavità ricolorate dalla forma
- **Che cosa fa:** Ripulisce narici e orecchie e le scurisce solo dove la forma è davvero cava.
- **Stato:** in prova.
- **Dove sta:** `tools/blender/wren/testa/35_narici_orecchie.py`, con `zona_texel.py`. PR 890.
- **Costo:** non misurato.
- **Fonte:** inventata
- **Esito in breve:** narici e orecchie senza macchie né bordi, un passaggio da 30 secondi
- **Problema:** portando la pelle di Tripo sulla forma di Meshy, narici e orecchie avevano macchie nere e buchi dipinti fuori posto.
- **Come funziona:** per ogni vertice si misura quanta luce arriva guardando solo la forma entro 12 mm. La pelle della zona si ricostruisce dai texel buoni attorno, poi il bruno si aggiunge solo dove la forma è davvero cava. Le normali della zona tornano lisce, perché il dettaglio grande è già nella forma.
- **Lezione:** se in creta la parte è giusta, il difetto è nel colore. Il passaggio fra la zona e la pelle deve seguire anche la profondità, altrimenti dietro l'orecchio resta un bordo a denti.
- **Limiti:** la pelle ricostruita è più liscia di quella attorno.

### Pelle viva sopra la base
- **Che cosa fa:** Aggiunge lentiggini, rossore e pori in punti precisi del viso.
- **Stato:** in prova.
- **Dove sta:** `tools/blender/wren/testa/37_pelle_viva.py`. PR 890.
- **Costo:** non misurato.
- **Fonte:** inventata
- **Esito in breve:** lentiggini, rossore e pori messi in punti 3D del viso, 40 secondi
- **Problema:** portata verso il colore della tavola, la pelle era giusta in media ma liscia e uniforme.
- **Come funziona:** rossore e lentiggini si danno come punti 3D sul viso (centro, raggio, quantità), non come disegno sulla texture. Lo stesso passaggio aggiunge i pori a colore e normali.
- **Lezione:** al primo tentativo naso e guance sembravano scottati. La tavola ha un rossore debole e caldo, con lentiggini piccole, scure e rade fino a mandibola e collo: il confronto va fatto affiancando lo stesso ritaglio, non a memoria.

### Rilievo dell'orecchio accentuato
- **Che cosa fa:** Rende leggibili le pieghe dell'orecchio.
- **Stato:** in prova.
- **Dove sta:** `tools/blender/wren/testa/36_orecchie_forma.py`. PR 890.
- **Costo:** non misurato.
- **Fonte:** inventata
- **Esito in breve:** pieghe leggibili senza rifare la forma
- **Problema:** nella base le pieghe dell'orecchio erano poco profonde, e senza le macchie dipinte l'orecchio sembrava liscio.
- **Come funziona:** la differenza fra la forma e la sua versione ammorbidita si amplifica, con un tetto di 1,3 mm. Cresta e solchi ricevono poi una tinta più chiara o più scura in `35_narici_orecchie.py`: la forma da sola non basta, perché la luce che passa nella pelle spiana le pieghe.
- **Limiti:** ammorbidendo troppo (60 passaggi) il bordo si assottiglia; ne bastano 14.

### Riga e rosa dei capelli guidate
- **Che cosa fa:** Sistema la riga e il punto da cui partono i capelli, con onde naturali.
- **Stato:** in prova.
- **Dove sta:** `tools/blender/wren/testa/24_capelli_rifiniti.py`. PR 890.
- **Costo:** sul PC, a 1920 × 1080, tutta Wren: 8,8-9,0 ms in primo piano, 1,6 ms a distanza di gioco; 421 MiB di memoria video. La tabella è più sotto.
- **Fonte:** inventata
- **Esito in breve:** niente raggiera di fronte, onde che si incrociano
- **Problema:** tutte le ciocche partivano da un punto visibile di fronte e cadevano dritte.
- **Come funziona:** la rosa si sposta di 66 mm verso la nuca, e davanti il verso si apre ai due lati di una riga morbida. L'onda ha passo 46-66 mm e ampiezza 3-7 mm, con direzioni che variano fra ciocche vicine. I fili che escono troppo dal profilo della tavola si scartano.
- **Provato e scartato:** onda di 38-50 mm con ampiezza fino a 8,5 mm: capelli ricci, non mossi.
- **Pelle sotto i capelli:** si scurisce con la maschera del cuoio, altrimenti la riga sembra calva.
- **Bordi in Godot:** il taglio netto dell'alfa con antialias 2x lasciava i fili seghettati al sole. Con `depth_prepass_alpha` la parte piena scrive la profondità e i bordi si sfumano.
- **Costo sul PC:** (GTX 1660 SUPER, 1920x1080, Wren intero da 279.440 triangoli, senza armi né ambiente, due lanci; scena vuota 0,35 ms):

| Distanza | Scena intera | Solo capelli sfumati | Solo capelli a taglio netto |
|---|---|---|---|
| Primo piano (0,62 m) | 8,8-9,0 ms | 5,2 ms | 1,9 ms |
| Gioco (3,2 m) | 1,6 ms | 0,2-0,25 ms | 0,15-0,17 ms |
- **Memoria video di Wren intero:** 421 MiB; le texture dei capelli ne occupano 27, la loro mesh è contata con il corpo.
- **Lezione:** i bordi sfumati da vicino costano 3,3 ms in più del taglio netto. Vanno tenuti solo dove si vedono.
- **Misurato:** 86.930 triangoli, prima 97.610.

### Tavole riportate sul modello
- **Che cosa fa:** Riporta le viste approvate sul corpo, come pelle e stoffa del modello.
- **Stato:** in prova.
- **Dove sta:** `tools/blender/wren/corpo/`, script 04, 08, 11 e 14. PR 890.
- **Costo:** non misurato.
- **Fonte:** inventata
- **Esito in breve:** le viste approvate diventano la texture 4K del corpo, senza crediti e senza cuciture visibili
- **Problema:** la texture di Tripo è più sfocata delle viste da cui nasce, e le viste non combaciano al pixel con la forma.
- **Come funziona:** si rende il modello con la stessa inquadratura della vista, il flusso ottico (DIS di OpenCV) sposta la vista sulla sagoma del render, poi ogni punto della texture prende il colore dalla vista che lo guarda di fronte. Dove nessuna vista arriva resta Tripo, corretto nel tono pezzo per pezzo. La grana della tavola dà anche il rilievo fine.
- **Limiti:** nei fianchi la mano copre il vestito: attorno ai salti di profondità serve un margine largo, altrimenti la pelle finisce sulla stoffa. Le viste di fianco della mano deformano le dita: si usano solo dorso e palmo.

### Abiti separati da un pezzo solo
- **Che cosa fa:** Divide il modello generato in giacca, farsetto, braghe, stivali e bracciale.
- **Stato:** in prova.
- **Dove sta:** `tools/blender/wren/corpo/05_pezzi.py`. PR 890.
- **Costo:** non misurato.
- **Fonte:** inventata
- **Esito in breve:** giacca, farsetto, braghe, stivali e bracciale tagliati per zona e colore
- **Problema:** il modello generato è un guscio unico: la giacca non può muoversi e sotto non c'è nulla.
- **Come funziona:** ogni faccia riceve un nome da posizione, colore e vicini. I bordi tagliati si voltano verso l'interno, la giacca riceve una fodera e sotto l'apertura si costruisce il farsetto che manca. Il bracciale non si salvava, ed è stato rifatto come tubo con spacco e lacci veri, con il cuoio preso dalla tavola degli abiti smontati.
- **Provato e scartato:** cancellare i lacci dal bracciale con il ritocco dell'immagine lasciava macchie.

### Espressioni dal volto MakeHuman
- **Che cosa fa:** Dà al volto 52 espressioni, denti e lingua.
- **Stato:** in prova.
- **Dove sta:** `tools/blender/wren/testa/30_espressioni.py`. PR 890.
- **Costo:** non misurato.
- **Fonte:** adattata
- **Esito in breve:** 52 espressioni, denti uno per uno e lingua sulla testa nuova
- **Problema:** la testa nuova non aveva espressioni, denti né lingua.
- **Come funziona:** la testa usa la topologia di MakeHuman (CC0), quindi i suoi spostamenti di labbra, guance e sopracciglia si trasportano sulla forma nuova. Il battito delle palpebre è costruito a parte perché l'occhio è più grande. Denti, gengive e lingua sono procedurali.
- **Limiti:** nella «a» i denti di sopra si vedono poco. Provate a occhio otto espressioni su 52.

### Peli più sottili di un pixel
- **Che cosa fa:** Tiene leggibili ciglia e sopracciglia più sottili di un punto dello schermo.
- **Stato:** in prova. Non nel gioco.
- **Dove sta:** `prototypes/volto-materiali/nostri/wren_peli.gdshader`, `tools/blender/wren/testa/39_peli_sguardo.py`. PR 890.
- **Costo:** non misurato.
- **Fonte:** inventata
- **Problema:** ciglia e sopracciglia modellate diventavano una fila di puntini neri, anche con MSAA e SMAA, perché la pelle con diffusione passa da un'immagine a parte.
- **Come funziona:** il vertice allarga il filo fino a 1,5 pixel e lo rende trasparente quanto lo ha allargato. La mezza larghezza vera sta nella seconda UV.
- **Da sapere:** quella larghezza è una misura: se il modello cambia scala va scalata anche lei.

### Strisce dei capelli ritagliate sul dipinto
- **Che cosa fa:** Ritaglia le ciocche sul disegno, così la scheda video non calcola il vuoto.
- **Stato:** in prova. Non nel gioco.
- **Dove sta:** `tools/blender/wren/testa/41_capelli_stretti.py`. PR 890.
- **Costo:** Sul PC (GTX 1660 SUPER, 1920x1080, mediana di due corse, Wren intero): primo piano da 9,1 a 7,5 ms, dialogo da 4,0 a 3,55; a distanza di gioco nessuna differenza.
- **Fonte:** pratica comune, script nostro
- **Problema:** il 58% dell'area delle strisce era trasparente, e la scheda video la calcolava lo stesso.
- **Come funziona:** ogni anello di vertici si stringe fino al bordo del dipinto, con 14 pixel di margine per le mipmap. Posizione e UV scorrono insieme, quindi l'immagine non cambia.
- **Misurato:** area da 14.710 a 10.352 cm² (−30%). Sul PC (GTX 1660 SUPER, 1920x1080, mediana di due corse, Wren intero): primo piano da 9,1 a 7,5 ms, dialogo da 4,0 a 3,55; a distanza di gioco nessuna differenza.
- **Provato e scartato:** togliere le ciocche mai visibili. Da 60 direzioni solo 43 su 3.104 coprono meno di 20 pixel: non conviene.

### Versioni per la distanza con le espressioni
- **Che cosa fa:** Tre versioni di Wren per la distanza, che conservano le espressioni.
- **Stato:** in prova. Non nel gioco.
- **Dove sta:** `tools/blender/wren/corpo/24_lod.py`. PR 890.
- **Costo:** 267.829 triangoli da vicino, 117.852 dalla distanza di gioco, 25.096 da lontano. Millisecondi non misurati.
- **Fonte:** inventata
- **Problema:** Wren intera pesa 267.829 triangoli anche quando è lontana.
- **Come funziona:** Blender riduce ogni pezzo e interpola pesi e UV; le espressioni si riportano dal pezzo intero con le coordinate dentro il triangolo più vicino. I capelli perdono anelli, poi ciocche, e quelle rimaste si allargano.
- **Misurato:** 267.829 triangoli da vicino, 117.852 dalla distanza di gioco, 25.096 da lontano. A 3,4 m le due immagini differiscono in media di 0,56 su 255 (rendering in Cycles, rumore compreso).
- **Sul PC:** (GTX 1660 SUPER, 1920x1080, mediana di due corse, scena vuota di 0,36 ms compresa):

| Distanza | Intera | Media | Leggera |
|---|---|---|---|
| Primo piano | 7,5 ms | | |
| Dialogo | 3,55 | 2,65 | |
| Gioco | 1,10 | 0,91 | |
| Lontano | 0,61 | 0,54 | 0,48 |
- **Memoria:** 652 MiB con le tre versioni caricate (95 di mesh, 426 di texture; la scena vuota ne usa 204). Senza armi né ambiente.
- **Lezione:** Blender crea le espressioni nuove già accese: senza azzerarle il volto è deformato.
- **Verdetto:** **Buona con riserva:** PC, 1920 × 1080, dialogo 3,55 → 2,65 ms, gioco 1,10 → 0,91, lontano 0,61 → 0,48. Misurata in scena vuota, QHD no, e non è nel gioco.

### Solo le espressioni del viso che si usano
- **Che cosa fa:** All'importazione di Wren tiene le espressioni del viso che il gioco muove e lascia fuori dalla memoria le altre.
- **Stato:** nel porto di prova.
- **Dove sta:** [face_shapes_import.gd](../../src/gameplay/player/face_shapes_import.gd), indicato in `wren_intero.glb.import`; test `tests/unit/player/test_face_shapes_import.gd`.
- **Costo:** nessuno a schermo.
- **Fonte:** nostra.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/volto-espressioni-prima-dopo-2027-01-02.jpg)
- **Esito in breve:** 43 MB di memoria in meno, stessa immagine
- **Problema:** il viso porta 52 espressioni per pelle, ciglia e sopracciglia, e il gioco ne muove due, le palpebre. Ognuna tiene in memoria una copia dei punti.
- **Come funziona:** toglie dai dati importati i blocchi delle espressioni non usate e non tocca nient'altro. Il file di Blender le conserva tutte. Le forme che non sono del viso, come le correzioni del vestito, restano.
- **Come si usa:** quando serve un'altra espressione (bocca per i dialoghi, sopracciglia) si aggiunge il suo nome a `USED` e si reimporta.
- **Misurato:** cloud: espressioni da 45,8 a 2,6 MB, file importato da 57,9 a 19,2 MB. Gli altri dati dei 74 pezzi sono identici byte per byte. Zero pixel diversi a 640 × 640 con occhi aperti, a metà e chiusi, davanti e dietro; fra occhi aperti e chiusi i pixel cambiano, quindi la prova vede il movimento. PC, 2/1/2027, commit c6f2df00 e 38401804: memoria di Godot da 3.543,9 a 3.502,5 MB, 41 in meno; battito di ciglia come prima.
- **Limiti:** un nome non elencato in `USED` non muove niente. Il giorno dei dialoghi una parte di questi MB torna.
- **Verdetto:** **Buona:** 41 MB in meno sul PC, stessa immagine.

### Immagini di spada e fodero a metà lato
- **Che cosa fa:** Le sei immagini di spada e fodero entrano nel gioco a 2048 invece che a 4096.
- **Stato:** nel porto di prova.
- **Dove sta:** `process/size_limit=2048` nei sei `.png.import` di `assets/art/3d/characters/wren/definitivo/spada/`.
- **Costo:** nessuno.
- **Fonte:** pratica comune.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/spada-fodero-dimezzate-vicino-2027-01-02.jpg)
- **Esito in breve:** 96 MB di immagini in meno sul PC; a distanza di gioco non si nota
- **Problema:** due oggetti piccoli occupavano 134 MB, più del necessario alla distanza da cui si guardano.
- **Come funziona:** l'importazione riduce l'immagine; l'originale resta a piena misura.
- **Come si usa:** per tornare indietro si rimette `process/size_limit=0`.
- **Misurato:** PC, GTX 1660 Super, QHD, 2/1/2027, commit 37794059, una misura per versione: immagini nel contatore di Godot da 3.234,5 a 3.138,5 MB. L'intera scheda resta a 3.960 MB, perché la sua memoria cresce a blocchi. Cloud: a 5 m cambiano 1-2 punti, a 50 cm circa 3.000 su 921.600 ([conti](../ricerche/alleggerimento/setaccio-quarto-giro-2027-01-02.md)).
- **Limiti:** a mezzo metro cuoio, cuciture e lama sono un po' meno nitidi.
- **Verdetto:** **Buona:** scelta da Valerio con il confronto davanti (D-140).

### Capelli mossi da quattro ossa
- **Che cosa fa:** Muove i capelli con quattro ossa, lasciando ferme le radici.
- **Stato:** in prova.
- **Dove sta:** `tools/blender/wren/corpo/26_capelli_ossa.py`. PR 890.
- **Costo:** non misurato.
- **Fonte:** pratica comune, script nostro
- **Come funziona:** quattro ossa figlie della testa (avanti, dietro, ai lati) prendono peso solo verso le punte; le radici restano ferme sul cranio.

### Human Shaders sul volto di Wren
- **Che cosa fa:** Materiali realistici per pelle, occhi e velo umido, presi da un progetto libero e adattati.
- **Stato:** in prova. Non nel gioco.
- **Dove sta:** `prototypes/volto-materiali/`, immagini in `production/qa/evidence/wren-definitivo/riepilogo-notte.jpg`. PR 890.
- **Costo:** non misurato.
- **Fonte:** adattata da [Human Shaders](https://github.com/matmadness/humanshaders) di MatMADNESS, licenza MIT
- **Problema:** pelle e occhi con i materiali normali sembrano duri nei primi piani.
- **Che cosa abbiamo corretto nella copia:** l'occlusione si moltiplicava a ogni luce; la luce che attraversa le orecchie ignorava le ombre e arrossava anche naso e labbro; il rumore cambiava nel tempo; la diffusione si spegneva oltre un metro; il rilievo si leggeva tre volte per ogni luce.
- **Risultati sul PC:** (GTX 1660 SUPER, 1920x1080, media di due misure, tutta la scena di prova):

| Distanza | Normale | Pelle di Godot | Originale | Nostra |
|---|---|---|---|---|
| Primo piano, mezzogiorno | 4,99 ms | 5,70 | 5,66 | 5,53 |
| Dialogo, mezzogiorno | 2,66 | 3,18 | 3,10 | 3,20 |
| Gioco (3,2 m), mezzogiorno | 0,84 | 1,29 | 1,27 | 1,28 |
| Gioco (3,2 m), lanterna | 0,97 | 1,60 | 1,59 | 1,59 |
- **Capelli:** nel primo piano di mezzogiorno pesano 1,8 ms, a distanza di gioco 0,14.
- **Con i capelli del secondo giro (97.610 triangoli):** la nostra versione a mezzogiorno costa 5,8-6,1 ms in primo piano, 3,3-3,4 a distanza di dialogo e 1,32-1,34 a distanza di gioco. I capelli pesano 2,0-2,3 ms in primo piano e circa 0,19 in gioco. Memoria 622 MiB, di cui 451 di texture. Tre corse, tutte con un altro Godot aperto: la scena vuota è rimasta a 0,36-0,37 ms, ma una corsa pulita manca.
- **Memoria:** 604 MiB, di cui 435 di texture, con tutte le versioni caricate insieme. Quella di ogni versione da sola non è misurata.
- **Lezione:** le tre pelli avanzate costano uguale, entro l'errore di misura. Alla distanza di gioco non si distinguono: lì basta il materiale normale, che risparmia 0,4-0,6 ms.
- **Vicino e lontano (28/12):** ogni effetto della nostra pelle cala fra 1,8 e 3 m fino a coincidere con il materiale leggero, poi si cambia materiale. A 3,1 m la differenza media è 0,14-0,17 su 255: il cambio non si vede.
- **Limiti:** manca il confronto con `wren_skin` e `wren_eye`, legati al volto vecchio. La scansione Digital Emily del pacchetto non va usata: licenza non chiara.

### Confronto con ottica lunga
- **Che cosa fa:** Confronta volto e tavola con un'ottica che non deforma i lineamenti.
- **Stato:** strumento in uso.
- **Dove sta:** [misura](../../production/qa/evidence/wren-definitivo/testa-larghezza-del-viso.jpg). PR 890.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** adattata
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/wren-definitivo/testa-larghezza-del-viso.jpg)
- **Esito in breve:** una camera a 68 cm stringeva il viso del 5-9%: era l'ottica, non il modello
- **Problema:** il viso di Wren sembrava più stretto della tavola.
- **Come funziona:** la tavola è disegnata senza prospettiva; una camera a 68 cm ingrandisce naso e bocca e fa rientrare guance e mandibola. Si confronta con camera ortografica o ad almeno 2 m con lo zoom.
- **Come si usa:** `16_testa_calva.py`, poi `misura_larghezze.py`.
- **Misurato:** mandibola su altezza occhi-mento: tavola 0,99, camera a 68 cm 0,91, ortografica 1,00. Zigomi 1,19, 1,13 e 1,22.
- **Limiti:** i punti automatici sbagliano sulle palpebre scure: occhi e iride vanno misurati a mano su una griglia.

### Wren definitiva in Godot come in Blender
- **Che cosa fa:** Porta in Godot il volto, le mani e i vestiti approvati, quasi indistinguibili dal render di Blender.
- **Stato:** in prova. Aspetto approvato da Valerio il 28/12/2026; nel repository, non ancora nel gioco.
- **Dove sta:** `assets/art/3d/characters/wren/definitivo/` (istruzioni in `LEGGIMI.md`), script in `tools/blender/wren/primi_piani/`.
- **Costo:** non misurato. Si misura con `tools/godot/wren_closeup_cost.tscn` a 2560x1440, dentro la prova unica sul PC.
- **Fonte:** nostra; pelle e occhi adattati da [Human Shaders](https://github.com/matmadness/humanshaders) di MatMADNESS, licenza MIT.
- **Immagine:** [Blender e Godot a confronto](../../production/qa/evidence/wren-primi-piani/tavola-finale.jpg)
- **Come funziona:** la luce del cielo che arriva in ogni punto si cuoce in Blender, nei vertici o in una mappa, e lo shader la usa al posto dell'occlusione approssimata; l'iride ha fibre in rilievo, ombra propria e luce che si concentra dal lato opposto; i capelli hanno un secondo passaggio che sfuma solo le punte; otto stoffe stanno in una sola texture a strati.
- **Trappole:** una divisione per un canale che può valere zero dà un punto non valido, e la diffusione della pelle lo allarga in un rettangolo nero ([E-270](../ERRORI.md)); le fodere con le stesse UV del cuoio non possono leggere la luce dalla stessa mappa ([E-271](../ERRORI.md)).

### Fascia d'ombra per il volto
- **Che cosa fa:** Fa tornare sul viso le ombre di capelli, naso e mento senza perdere quelle dello sfondo.
- **Stato:** in prova.
- **Dove sta:** `_set_shadows` in `tools/godot/wren_closeup_cost.gd`.
- **Costo:** non misurato: sono due passaggi d'ombra in più, da accendere solo nei primi piani.
- **Fonte:** pratica comune, valori nostri.
- **Immagine:** [ombre del gioco, fascia e ombra corta](../../production/qa/evidence/wren-primi-piani/ombre-regole-del-porto.jpg)
- **Problema:** con due fasce fino a 190 m la prima copre 19 m, e un'ombra larga come una ciocca non ha abbastanza punti per esistere.
- **Come funziona:** quattro fasce, la prima di 2,2 m tutta per Wren; sfocatura 0,6, scostamento 0,012, scostamento lungo la normale 0,5.
- **Scartata:** ombra che finisce a 2,2 m: il volto è uguale, ma lo sfondo resta senza ombre.

### Ombra leggera per le lanterne
- **Che cosa fa:** Una copia di Wren di 27 mila triangoli che proietta soltanto l'ombra delle lanterne, al posto dei 302 mila del corpo intero.
- **Stato:** in prova.
- **Dove sta:** pezzo `OmbraWren` in `wren_intero.glb`, `ombra_leggera()` in `wren_materiali.gd`, script `tools/blender/wren/primi_piani/71_ombra.py`.
- **Costo:** un undicesimo dei triangoli per ogni lanterna; millisecondi non misurati.
- **Fonte:** pratica comune, script nostro.
- **Problema:** il corpo intero di Wren, 302 mila triangoli, veniva ridisegnato nell'ombra di ogni lanterna.
- **Immagine:** [corpo intero a sinistra, ombra leggera a destra](../../production/qa/evidence/wren-primi-piani/ombra-leggera-lanterna.jpg)
- **Come funziona:** la versione da lontano di ogni pezzo, unita in uno solo, 2 mm più dentro della superficie vera; le ciocche sono strette al 60% perché senza trasparenza farebbero un'ombra gonfia. Il sole continua a usare il corpo vero.
- **Misurato:** sul muro cambia in modo visibile lo 0,26% dei punti dell'immagine, tutti sul bordo dell'ombra (senza scheda video, una sola posa).
- **Trappole:** il materiale deve essere visto dai due lati, altrimenti nell'ombra si aprono dei buchi dove i vestiti sono gusci aperti.
- **Verdetto:** **Non ancora giudicabile:** un undicesimo dei triangoli e 0,26% di punti diversi, ma millisecondi mai misurati.

### Vita chiusa sotto farsetto e giacca
- **Che cosa fa:** Toglie i buchi neri che si aprivano in vita quando Wren si piega o alza una gamba.
- **Stato:** in prova. Fatta il 29/12, provata in Godot in corsa, discesa e scavalco.
- **Dove sta:** `tools/blender/wren/primi_piani/73_vita_braghe.py`, applicato a `assets/art/3d/characters/wren/definitivo/`; lo stesso script sistema anche i `.blend` delle mosse. PR 890.
- **Costo:** stesse texture. Sul modello pieno 1.608 triangoli in più su 302 mila; il file cresce di circa 0,2 MB.
- **Fonte:** inventata
- **Problema:** le braghe finivano 3 cm sopra l'orlo del farsetto, con la texture nera dove il farsetto copriva la cottura. L'orlo seguiva le cosce con pesi suoi ed entrava a punte nella stoffa. Sotto la giacca la luce cotta era a chiazze nere.
- **Come funziona:** le braghe salgono di 5,5 cm sotto la cintura e prendono la stoffa pulita di sotto, capovolta come in un risvolto. L'orlo prende i pesi del punto di braghe che ha sotto, mediati per angolo e quota: così i due strati del farsetto e i LOD si muovono insieme. Sulla schiena il farsetto sale di altri 11 cm con i pesi della giacca, e la luce dei vertici sostituisce quella cotta. La fibbia resta rigida.
- **Trappole:** un controllo solo in Blender non basta: i puntini neri sull'orlo si vedevano solo con i materiali di Godot.
- **Confronto:** [prima e dopo in Godot](../../production/qa/evidence/wren-definitivo/vita-prima-dopo.jpg).
- **Limite:** `OmbraWren`, l'ombra leggera delle lanterne, ha ancora la vita di prima.

### Ginocchio e risvolto dello stivale
- **Che cosa fa:** Tiene pulito il ginocchio di Wren quando la gamba si chiude molto.
- **Stato:** in prova. Fatta il 29/12 dopo la segnalazione di Valerio, poi rifatta lo stesso giorno perché oltre i 90° era ancora deforme, e smagrita perché Valerio la vedeva gonfia. Provata in Blender su camminata, corsa, scavalco e arrampicata; in Godot è da guardare.
- **Dove sta:** `tools/blender/wren/primi_piani/74_risvolto_stivale.py` e `75_ginocchio_tondo.py`, applicati a `assets/art/3d/characters/wren/definitivo/` e ai `.blend` delle mosse; spinta della rotula in `aiuti` di `tools/blender/wren/scheletro.py` e in `bulge` di `src/gameplay/player/limb_helpers.gd` (rientra di 14 mm in tutti e due). PR 890 e 953.
- **Costo:** stesse texture e stesse ossa; il file del modello cresce di circa 0,1 MB.
- **Fonte:** inventata
- **Problema:** il risvolto prendeva fino al 45% del movimento da coscia e ginocchio: a gamba piegata il cuoio si schiacciava e il ginocchio si appiattiva.
- **Come funziona:** i pesi cambiano intorno alla gamba. Davanti la stoffa passa dalla coscia allo stinco su quasi 18 cm e segue un arco; dietro ci passa in 8 cm, come una grinza vera, e la coscia arriva fino allo stivale. Dietro il polpaccio il risvolto cede del 18% e la stoffa sotto fa lo stesso, così nessuno dei due buca l'altro. La stoffa che ora si scopre sotto il risvolto, nera nella texture, prende quella buona di sopra.
- **Confronto:** [il ginocchio dello scavalco, dopo](../../production/qa/evidence/wren-definitivo/scavalco-ginocchio-corretto.jpg).
- **Confronto della seconda versione:** [quattro pose, prima e dopo](../../production/qa/evidence/wren-definitivo/ginocchio-tondo.jpg). Versione smagrita: [salita e orlo](../../production/qa/evidence/wren-definitivo/ginocchio-asciutto-orlo.jpg), [camminata e corsa](../../production/qa/evidence/wren-definitivo/ginocchio-camminata-corsa.jpg).
- **Trappole:** le mosse salvate prima hanno pesi e chiavi del ginocchio vecchi: si passano da `75_ginocchio_tondo.py mossa.blend uscita.blend`, che riscrive tutti e due.
- **Scartato:** rotula spinta fuori di 18 mm oltre i 60°: nascondeva l'appiattimento ma faceva uno spigolo. Spinta di 6 mm in fuori con la curva di 20 cm: tondo ma gonfio.

### Orlo e cintura del farsetto
- **Che cosa fa:** Tiene pulito l'orlo del farsetto quando le cosce si alzano, e chiusa la vita dietro quando la schiena si curva.
- **Stato:** in prova. Fatta il 29/12, provata in Blender su salita e scavalco; in Godot è da guardare.
- **Dove sta:** `tools/blender/wren/primi_piani/77_orlo_liscio.py`, applicato a `assets/art/3d/characters/wren/definitivo/` e ai `.blend` delle mosse. PR 953.
- **Costo:** nessuno: cambiano solo i pesi.
- **Fonte:** inventata
- **Problema:** punti a pochi millimetri avevano pesi diversi di un decimo, che a coscia alzata diventano quasi un centimetro.
- **Come funziona:** i pesi si mediano su 3 cm di stoffa fino a 1,05 m da terra, sfumano a 1,08 e valgono per i due strati del farsetto, per i LOD e per le braghe che stanno sotto. Al centro il gluteo si divide fra bacino e coscia, così bastano quattro ossa. Da 1,04 m in su la cintura segue solo il bacino: con un decimo di coscia scendeva e apriva una fessura nera. Lo strato di sotto del farsetto segue la schiena e non il bacino, così la giacca non si apre quando Wren si curva; la linguetta davanti segue tutta il suo osso. Il bordo dietro della cintura, tagliato a denti, è una riga dritta a 1,066 m; la cima delle braghe rientra di 6 mm; due facce rovesciate sono spianate.
- **Scartato:** mediare solo il farsetto: al centro le braghe lo bucavano. Togliere di netto il quinto osso: faceva una tacca nel mezzo. Sfumare più in basso, fra 1,00 e 1,045 m: restavano due macchie scure fra le pieghe dietro.

### Avambraccio dentro la manica
- **Che cosa fa:** Toglie la macchia scura che si apriva nella piega del gomito a braccio piegato.
- **Stato:** in prova. Fatta il 29/12, provata in Blender; in Godot è da guardare.
- **Dove sta:** `tools/blender/wren/primi_piani/76_avambraccio.py`, applicato a `assets/art/3d/characters/wren/definitivo/`. PR 953.
- **Costo:** stesse texture; circa 480 triangoli in più sul modello pieno e 0,06 MB nel file.
- **Fonte:** inventata
- **Problema:** la pelle finiva 4 cm dopo il gomito e la manica, ritirandosi, scopriva il bordo aperto.
- **Come funziona:** il bordo si prolunga di 5 cm verso il gomito, un poco più stretto, con gli stessi pesi.

### Collo cucito alla testa
- **Che cosa fa:** Toglie dal collo di Wren le striature simili a cicatrici, le macchie e la riga orizzontale.
- **Stato:** in prova. Fatto dopo la segnalazione di Valerio (29/12) e approvato da lui lo stesso giorno.
- **Dove sta:** `tools/blender/wren/primi_piani/72_collo.py`, applicato a `assets/art/3d/characters/wren/definitivo/`. PR 890.
- **Costo:** nessuno: stesse texture, stessa memoria video, 13 vertici in più su tutti e tre i livelli insieme.
- **Fonte:** inventata
- **Problema:** la fascia di pelle sotto la testa prendeva i punti della mappa dal volto a triangoli stirati, che attraversavano fronte e capelli. All'unione testa e fascia avevano normali diverse di 35-65°, da cui la riga.
- **Come funziona:** la fascia ha un pezzo di mappa suo, steso, in un angolo libero di quella del volto, alla stessa densità della testa. Il suo colore parte punto per punto da quello della testa lungo l'unione; la grana viene dalla fronte, la pelle più pulita. Le normali si distendono su 2,5 cm uguali sui due lati, e la mappa di rilievo torna piatta all'unione.
- **Il volto non si tocca:** le mappe cambiano solo sotto il mento, sfumando fra 1,59 e 1,555 m di altezza.
- **Confronto:** [prima e dopo](../../production/qa/evidence/wren-definitivo/collo-prima-dopo.jpg), stessa inquadratura e stessa luce.

### Maglia ordinata stesa su un corpo generato
- **Che cosa fa:** Dà al corpo generato da Tripo una maglia regolare, che si piega bene, e lo riporta alle misure delle viste approvate.
- **Stato:** in prova. Corpo nuovo di Wren senza vestiti (D-115).
- **Dove sta:** [script](../../tools/blender/wren/corpo-nuovo/README.md), da `00_tripo.py` a `03_volumi.py`.
- **Costo:** 53.514 punti con la testa. Nel gioco non misurato.
- **Fonte:** adattata; corpo MakeHuman CC0 dal pacchetto [anny](https://github.com/naver/anny) 0.6.2.
- **Immagine:** [vista, prima e dopo](../../production/qa/evidence/wren-corpo-nuovo/pieghe-0-confronto.jpg)
- **Problema:** il modello di Tripo ha due milioni di triangoli senza ordine, vene e muscoli troppo incisi, ed è più largo delle viste di 5-25 mm.
- **Come funziona:** prima si portano ossa e lunghezze di MakeHuman nella posa di Tripo, poi la maglia si stende con uno spostamento molto liscio e simmetrico, che non può copiare le vene. Infine ogni fetta di corpo si stringe fino al contorno delle viste.
- **Misurato:** quasi ovunque entro 1-2 mm dalle viste. Punti peggiori: 8 mm vicino all'ascella, 4 mm nello spessore alto del torace, 3 mm alle caviglie.
- **Limiti:** anche addominali e muscoli piccoli escono più morbidi che nelle viste.

### Pieghe del corpo da carne simulata
- **Che cosa fa:** Fa piegare gomiti, polsi, spalle, ginocchia e anche senza che si schiaccino o si assottiglino.
- **Stato:** in prova. Pieghe approvate da Valerio in Blender (D-115); provata in Godot, il corpo completo e corretto approvato da Valerio l'1/1/2027.
- **Dove sta:** [script](../../tools/blender/wren/corpo-nuovo/README.md), da `03b_rilievo.py` a `08_blender.py`; nel gioco `src/gameplay/player/limb_correctives.gd`, dopo `limb_helpers.gd`.
- **Costo:** quattro ossa al massimo per punto. Memoria delle 50 forme: 54,9 MiB in un pezzo solo, 28,7 MiB con il corpo diviso in pezzi che portano solo le forme che li muovono. Millisecondi sul PC non misurati.
- **Fonte:** adattata.
- **Immagine:** [gomiti](../../production/qa/evidence/wren-corpo-nuovo/pieghe-1-gomiti.jpg), [polsi](../../production/qa/evidence/wren-corpo-nuovo/pieghe-2-polsi.jpg), [spalle](../../production/qa/evidence/wren-corpo-nuovo/pieghe-3-spalle.jpg), [ginocchia e anche](../../production/qa/evidence/wren-corpo-nuovo/pieghe-4-ginocchia-anche.jpg)
- **Problema:** con i soli pesi il gomito si appiattisce e la spalla si svuota: fino a 25 mm di errore.
- **Come funziona:** una simulazione lenta, fatta una volta sola, trova la forma della carne per ogni posa (volume conservato, pelle che si tocca senza entrare). Da lì si ricavano i pesi e poi le forme correttive, accese dall'angolo dell'osso. Il gioco non simula nulla. La spalla si corregge anche sulle viste approvate a braccia aperte.
- **Misurato:** in cloud, ad angoli mai usati per calcolare le correzioni, scarto massimo dalla carne simulata: gomito 1,1 mm a 30°, 2,8 a 75°, 5,6 a 130°; ginocchio 1,7, 3,0 e 5,7 (a 132°); polso 2,4 a 35°. Il volume del corpo cambia al massimo del 2,3%. Il file di Blender coincide con il calcolo entro 0,25 mm, salvo il polso piegato a 60° (2,9 mm).
- **In Godot:** pelle identica al calcolo (0,00 mm) con gomito a 130°, braccia aperte, alte e incrociate e accosciata; polso a 60° 2,9 mm, misurato prima dell'ultima correzione dell'asse e non rifatto.
- **Gomito, rilievo e bicipite:** oltre 90° la punta si stringe e si arrotonda, scostandosi apposta fino a 8,8 mm dalla simulazione; il bicipite si gonfia con la piega; il rilievo di addome e schiena viene da Tripo, senza vene. [Prima e adesso](../../production/qa/evidence/wren-corpo-nuovo/completo-5-gomito-prima-e-adesso.jpg).
- **Limiti:** le braccia sopra la testa non hanno una vista approvata con cui confrontarle. A 130° il gomito resta un po' appuntito, con una fessura sottile nella piega.
- **Provato e scartato:** fidarsi della sola simulazione per la spalla: l'ascella scendeva 50 mm più in basso che nella vista (E-314).

### Testa e mani cucite al corpo
- **Che cosa fa:** Unisce la testa e le mani già approvate al corpo nuovo in una sola pelle, senza riga al collo e ai polsi.
- **Stato:** in prova. Aspetto approvato da Valerio (D-122); non è ancora nel gioco.
- **Dove sta:** [script](../../tools/blender/wren/corpo-nuovo/README.md), da `11_cuoci.py` a `16_gioco.py`.
- **Costo:** 109 mila triangoli di pelle e pantaloncini, senza occhi e capelli; vertici e forme di tutto il personaggio 65-82 MiB nelle prove, compresa la memoria delle viste. Millisecondi sul PC non misurati.
- **Fonte:** nostra.
- **Immagine:** [collo e polso da vicino](../../production/qa/evidence/wren-corpo-nuovo/completo-2-giunzioni.jpg)
- **Problema:** testa, mani e corpo vengono da modelli diversi, con punti, colore e lucentezza diversi.
- **Come funziona:** i pezzi si tagliano con un piano e si ricuciono sullo stesso anello di punti, con pesi e normali in comune. Il colore del corpo prende la tinta di testa e mani agli anelli e la porta in mezzo sfumando; anche la ruvidezza parte dagli anelli. Il dettaglio viene dalle viste approvate, tolte luce e ombre dipinte. La mano sinistra è la destra specchiata.
- **Misurato:** nessun lato aperto e nessun lato con più di due facce su tutta la pelle. Testa e mani alla misura di prima; 1,785 m scalzo, senza capelli.
- **Tinta (1/1/2027):** nelle viste approvate busto, arti e collo sono più dorati del volto. Il rapporto verde/blu del busto di fronte era 1,45 contro 1,64 della vista, ora è 1,63; il volto era già a 1,45 contro 1,46 e non cambia. Il passaggio sfuma fra collo e mento e sul dorso della mano (`CALDA` in `15_colore.py`). Poi anche il volto ha preso una parte della stessa tinta, uguale ovunque (`VOLTO`): in media 1, 0,9 e 2,5 livelli per canale, lineamenti e imperfezioni identici. [Prima e dopo](../../production/qa/evidence/wren-vestiti/5-volto-prima-dopo.jpg). Di profilo la punta del naso sembrava bianca: era il riflesso della luce principale. La ruvidezza sale solo lì, fino al 28%; tinta e lineamenti non cambiano, i punti bruciati del volto passano da 35 a 0 ([naso](../../production/qa/evidence/wren-vestiti/5-naso.jpg), E-357).
- **Normali delle forme correttive:** si calcolano nella posa finita e si riportano indietro attraverso le ossa. Calcolate a riposo lasciavano segni scuri dove le ossa si mescolano molto.
- **Limiti:** sulla nuca, sotto i capelli, da molto vicino resta una lieve differenza di tono; di schiena la vista approvata è più arancione del modello. Mancano le versioni per la distanza.

### Stivali, cintura e bracciale
- **Che cosa fa:** Mette addosso al corpo nuovo stivali con risvolto, cintura con fibbia, borsa e pendenti, e bracciale allacciato, costruiti come oggetti veri.
- **Stato:** in prova. Approvati da Valerio (D-129); montati nel gioco in attesa del suo sì.
- **Dove sta:** [script](../../tools/blender/wren/accessori/README.md).
- **Costo:** 27.978 triangoli (stivali 15.006, bracciale 3.764, cintura e borsa 6.776, ferri 2.432), due fogli di texture da 2048. Tolti i piedi e i calzoni dentro lo stivale, il personaggio ne perde circa 23 mila. Millisecondi sul PC non misurati.
- **Fonte:** nostra.
- **Immagine:** [figura intera](../../production/qa/evidence/wren-vestiti/13-tavola-intero.jpg), [pezzi da vicino](../../production/qa/evidence/wren-vestiti/13-tavola-pezzi.jpg), [pose](../../production/qa/evidence/wren-vestiti/13-tavola-pose.jpg)
- **Problema:** gli accessori vecchi erano tagliati dal modello generato, fusi con il vestito e senza chiusure vere.
- **Come funziona:** ogni pezzo è una griglia regolare con misure in metri, così cuciture, fori e punti si disegnano in millimetri. Lo stivale nasce dalle sezioni di piede e polpaccio; le pieghe vengono da cuoio più lungo dello spazio che ha, lasciato assestare una volta sola sopra la gamba. La cintura si scrive in coordinate proprie (lungo il giro, in altezza, in fuori). Il farsetto sotto la cintura prende i suoi stessi pesi e le sue stesse forme correttive. I pendenti sono una striscia di nodi che cade per gravità, non si allunga e poggia su farsetto e coscia, calcolata una volta per ogni forma dell'anca (`pendente` in `monta.py`); a coscia alta quello davanti resta coperto dalla piega dell'anca. La borsa è rigida: quando la coscia sale si apre in fuori e scorre lungo la cintura fino a 8 cm. I calzoni si stringono piano da metà coscia alla bocca dello stivale, tenendo le loro pieghe. La pelle sotto il bracciale rientra di 4,8 mm.
- **Colore:** mediana in Godot contro tavola indossata, differenza ΔE00: risvolto 0,5, gambale 2,0, borsa 2,4, bracciale 1,8, cintura 2,6.
- **Limiti:** il contatto fra pelle, panno e cuoio è stata controllato solo a occhio nelle pose di prova, non misurato. La borsa contro farsetto e calzoni, calcolata con il farsetto corto: 4 mm al massimo da accosciato, 12 mm in un punto con la coscia a 90° (prima circa 25). La suola porta il terreno 10 mm sotto il piede nudo. Nessuna versione per la distanza.
- **Provato e scartato:** pendenti rigidi su un cardine (E-270101-pendenti-cintura-wren-rigidi-coscia); stringere i calzoni solo sotto il ginocchio: restava uno scalino (E-270101-scalino-calzoni-wren-ginocchio).

### Mosse portate su uno scheletro di misure diverse
- **Che cosa fa:** fa fare al Wren vestito tutte le mosse già approvate, senza rianimarle.
- **Stato:** in gioco, approvata da Valerio il 2/1/2027 (PR 1087).
- **Dove sta:** `mosse.py`, `corpo.py` e `orecchio.py` in [gioco](../../tools/blender/wren/gioco/README.md); foto con `tools/godot/wren_pose.gd`.
- **Costo:** nessuno durante il gioco. Modello: 275.619 triangoli da vicino contro 302 mila di prima, 30.152 da lontano. Texture in BC7 da 297 a 263 MiB (calcolate dalle misure dei fogli), buffer da 111 a 117 MiB (letti in Godot). Millisecondi sul PC non misurati.
- **Fonte:** nostra.
- **Immagine:** [mosse prima e dopo](../../production/qa/evidence/wren-vestiti/15-nel-gioco-mosse.jpg), [riferimento, prima e dopo](../../production/qa/evidence/wren-vestiti/15-nel-gioco.jpg)
- **Problema:** il corpo nuovo ha spalle, braccia e bacino di misure diverse: con le mosse di prima mani e piedi finirebbero fuori posto.
- **Come funziona:** tronco e testa girano quanto giravano; caviglie e dita arrivano nello stesso punto e con la stessa direzione di prima; gomiti e ginocchia si ricalcolano con la lunghezza vera delle ossa, piegando dalla stessa parte. Elsa e manovella si spostano con le dita. Da fermo (`Fermo`, `Guarda`, `Giacca`, `Spalle`) le mani non toccano nulla: lì il gomito tiene l'angolo di prima e la mano scende con la spalla; quando sale a toccare qualcosa torna al punto di prima. Torsione e forme correttive le calcola il gioco (`LimbHelpers`, `LimbCorrectives`), per ultime. I fogli di texture tengono solo i rettangoli ancora visibili, alla stessa risoluzione: il corpo passa da 4096 a 1536.
- **Misurato:** 28 mosse; l'unico arto che non arriva è nella risalita sul bordo, di 1 mm.
- **Limiti:** ogni mossa nuova fatta sullo scheletro di prima va passata da `mosse.py`. L'impugnatura della spada si calcola a parte: [presa nel gioco](animazioni.md#presa-della-spada-nel-gioco).

### Materiali di un capo portati su un capo nuovo
- **Che cosa fa:** dà a giacca, calzoni e stivali nuovi il cuoio e la lana del Wren di prima, con pieghe, cuciture e usura al loro posto.
- **Stato:** in gioco, approvata da Valerio il 2/1/2027 (PR 1087).
- **Dove sta:** `riporta.py`, `cintura.py` e `ossa.gd` in [gioco](../../tools/blender/wren/gioco/README.md).
- **Costo:** nessun foglio in più. Ombre cotte a metà misura: texture da 263 a circa 246 MiB (calcolate dalle misure dei fogli). Modello da 275.619 a 273.446 triangoli. Millisecondi sul PC non misurati.
- **Fonte:** nostra; colori e rilievi sono quelli ricavati dalla tavola 3 per il Wren del 28/12.
- **Immagine:** [tavola, oggi e nuovo](../../production/qa/evidence/wren-vestiti/16-fermo.jpg), [da vicino](../../production/qa/evidence/wren-vestiti/16-vicino.jpg), [mosse](../../production/qa/evidence/wren-vestiti/16-mosse.jpg), [contorno delle spalle](../../production/qa/evidence/wren-vestiti/16-spalle.jpg)
- **Problema:** i capi nuovi avevano cuoio liscio o a macchie; i fogli di prima sono disegnati per un'altra maglia e un altro corpo.
- **Come funziona:** il capo nuovo, portato alle misure del corpo di prima, si adagia sul capo di prima restando liscio. Ogni punto del suo foglio legge da lì, con un raggio, colore, rilievo, ruvidità e ombra. La forma adagiata resta anche al modello, così pieghe dipinte e pieghe vere coincidono. Le zone che prima stavano coperte (fondo manica, orlo e vita dei calzoni) prendono, specchiata, la stoffa accanto. Il farsetto tiene la sua trapunta e prende solo la grana della lana. Borsa e pendagli sono rigidi e girano attorno alla cintura del minimo che serve per non entrare nella coscia.
- **Misurato:** distanza tra capo nuovo e capo di prima 0,3-0,4 mm a metà dei punti. Spalle sulla tavola 3: mezza larghezza a 1,40 m 24,2 cm, tavola 25,1, prima della correzione 27,5. Borsa con la coscia a 45 gradi: gira di 21 gradi; prima la forma correttiva la spostava fino a 15 cm.
- **Limiti:** al gomito la manica resta 3-4 cm più in fuori della tavola, perché l'osso del braccio nuovo è più in fuori: si cambia solo cambiando il corpo. Colletto della giacca senza la cucitura doppia di prima. Con la coscia oltre 110 gradi borsa e pendagli entrano nella coscia fino a 3 cm.
- **Provato e scartato:** leggere anche il farsetto dal capo di prima: sotto giacca e cintura quel foglio è vuoto.

### Camicia e farsetto in vista, suola e fibbia
- **Che cosa fa:** toglie la giacca e mostra camicia e farsetto interi senza buchi al giro manica; dà a stivali e cintura una suola cucita e una fibbia forgiata.
- **Stato:** in gioco, approvata da Valerio il 2/1/2027 (PR 1087).
- **Dove sta:** `giro_manica` in `corpo.py` e `dettagli.py` in [gioco](../../tools/blender/wren/gioco/README.md); `GIACCA=1` rimonta la giacca.
- **Costo:** modello da 273.446 a 276.406 triangoli; da lontano da 29.984 a 30.311. I fogli della giacca non si caricano più. Millisecondi sul PC non misurati.
- **Fonte:** nostra; forme da tavola 3 e dal Wren del 28/12.
- **Immagine:** [tavola, oggi e nuovo](../../production/qa/evidence/wren-vestiti/18-fermo.jpg), [da vicino](../../production/qa/evidence/wren-vestiti/18-vicino.jpg), [mosse](../../production/qa/evidence/wren-vestiti/18-mosse.jpg)
- **Problema:** la camicia coperta dal farsetto era tolta fino al bordo, e senza giacca dal giro manica si vedeva il vuoto; alzando le spalle la camicia bucava il farsetto.
- **Come funziona:** tornano 35 mm di camicia sotto il farsetto. Lì pesi e forme correttive sono quelli del farsetto, e in 2 cm fuori dal giro tornano quelli della camicia: i due strati si muovono insieme. Suola e tacco sono fasce costruite sul contorno della suola di prima, con costa, solco, guardolo e taglio del tacco; colore e rilievo sono disegnati negli stessi rettangoli del foglio. La fibbia usa l'anello di prima, ingrossato e battuto, che passa davanti alla cintura; il capo di cuoio gli gira attorno.
- **Misurato:** con le mani al posto di prima, da fermo il gomito piegava di 40 gradi invece di 19-24 (poi corretto in `mosse.py`): le spalle nuove sono 2,4 cm più basse e 2 cm più larghe e le mani sono allo stesso posto. A braccio nudo, nella stessa posa, la forma è naturale ([prova](../../production/qa/evidence/wren-vestiti/17-causa-braccia.jpg)). Dopo la correzione nessuna stoffa buca in cinque mosse riviste da vicino (arrampicata, appiglio, spalle, salto lungo, discesa), nel volteggio alto e in corsa, accovacciato, colpo e fermo; le altre mosse non sono state riguardate dopo.
- **Limiti:** la tavola 3 ha la giacca, quindi per camicia e spalle del farsetto non c'è un riferimento diretto.

### Farsetto accorciato senza risimularlo
- **Che cosa fa:** alza l'orlo di un capo già approvato senza cambiarne forma, pieghe e trapunta.
- **Stato:** in prova. Approvato da Valerio (D-131); non è nel gioco.
- **Dove sta:** `03c_accorcia.py` in [vestiti](../../tools/blender/wren/vestiti/README.md).
- **Costo:** farsetto da 13.660 a 13.144 triangoli, stesse 30 forme. Millisecondi sul PC non misurati.
- **Fonte:** nostra.
- **Immagine:** [riferimento, prima e dopo](../../production/qa/evidence/wren-vestiti/14-farsetto-corto.jpg), [due lunghezze](../../production/qa/evidence/wren-vestiti/14-farsetto-due-lunghezze.jpg), [pose](../../production/qa/evidence/wren-vestiti/14-farsetto-pose.jpg)
- **Problema:** togliere le file di quadrati in basso lascia un orlo a scalini; schiacciare la falda deforma la trapunta; risimulare cambia un capo approvato.
- **Come funziona:** la rete di quadrati scorre in su lungo la stoffa di prima. Ogni punto prende posizione, pesi e forme correttive dal punto di stoffa su cui arriva. Orlo, laccio e cuciture si ridisegnano alla quota nuova. I calzoni restano accesi fino a 55 mm sopra l'orlo, perché a braccia alzate il farsetto sale, e il loro rientro comincia sotto l'orlo, altrimenti sul fianco si vede un gradino.
- **Misurato:** sulla tavola 3 l'orlo sta a 94-96 cm, sul modello era a 86: la differenza è 8 cm, non i 5 stimati prima. Ora è a 94.
- **Limiti:** sotto l'orlo si vede l'allacciatura dei calzoni, che nella tavola è una patta cucita. Le pose di corsa sono di prova, non l'animazione del gioco.

### Giacca di cuoio sopra il farsetto

- **Che cosa fa:** veste il corpo nuovo con la giacca di cuoio aperta, maniche arrotolate e fodera di lino, che segue il busto anche a braccia aperte.
- **Stato:** in prova. Approvata da Valerio (D-130); non è ancora nel gioco.
- **Dove sta:** [script](../../tools/blender/wren/vestiti/README.md), capo `giacca`.
- **Costo:** 14.992 triangoli e 38 forme correttive; con gli altri tre capi circa 61 mila sugli 84 mila previsti. Maniche e busto della camicia e il dietro del farsetto si spengono sotto la giacca. Millisecondi e memoria sul PC non misurati.
- **Fonte:** nostra.
- **Immagine:** [riferimento, prima e dopo](../../production/qa/evidence/wren-vestiti/9-giacca-in-piedi.jpg), [da vicino](../../production/qa/evidence/wren-vestiti/10-giacca-da-vicino.jpg), [dodici pose](../../production/qa/evidence/wren-vestiti/11-giacca-movimenti.jpg), [ascella prima e dopo](../../production/qa/evidence/wren-vestiti/12-giacca-ascella.jpg)
- **Problema:** il cuoio è liscio e lucido: ogni gradino o normale sbagliata si vede molto più che su lana e lino.
- **Come funziona:** come [camicia e calzoni](#camicia-e-calzoni-da-stoffa-simulata), ma poggia sul farsetto già caduto, 7 mm sopra, posa per posa. Il busto tiene la forma del taglio, le maniche hanno fino al 17% di cuoio in più e fanno pieghe ad anello. È costruita come una giacca vera: sprone, cucitura centrale tenuta da 21 punti di laccio, maniche in due pezzi, bordo ribattuto, risvolto di lino. Il risvolto è rigido e segue solo l'avambraccio. La giacca usa le normali vere di ogni posa, riportate a riposo (`normali_vere` in `04_cuci.py`). Nel cavo dell'ascella la stoffa resta a 4-6 mm dalla pelle (`cavo` in `base.py`): così la manica si stacca a 1,29 m, vicino all'ascella vera (1,31). Il bordo davanti si liscia nella posa finita, non nella sola forma.
- **Misurato:** in cloud, nelle pose di prova: pelle che esce 0% ovunque, tranne gomito a 130° (0,07%) e braccia incrociate (0,11%), nelle pieghe. Farsetto che buca: al massimo 0,05%. Colore in Godot contro tavola: schiena 113, 80, 56 contro 111, 81, 56; petto 147, 106, 75 contro 120, 88, 61 (punto in piena luce, più chiaro).
- **Limiti:** cuoio un po' a macchie e pieghe delle maniche più morbide della tavola, da riguardare nella rifinitura del vestito completo; cucitura sotto l'ascella irregolare da vicinissimo a braccia alzate; nessuna versione per la distanza.
- **Provato e scartato:** distendere le forme sopra la spalla per togliere le macchie scure: facce rovesciate da 8 a 47, la causa erano le normali (E-387).

### Camicia e calzoni da stoffa simulata
- **Che cosa fa:** Veste il corpo nuovo con camicia, calzoni e farsetto separati che cadono con pieghe proprie e seguono ogni posa senza far uscire la pelle.
- **Stato:** in prova. I tre capi sono approvati da Valerio (D-127); non sono ancora nel gioco.
- **Dove sta:** [script](../../tools/blender/wren/vestiti/README.md), da `01_forma.py` a `05_tavole.py`.
- **Costo:** 45.962 triangoli in tutto (camicia 16.074, calzoni 16.228, farsetto 13.660, lacci compresi) sugli 84 mila previsti per il vestito intero; 38 forme correttive la camicia, 20 i calzoni, 30 il farsetto. Millisecondi e memoria sul PC non misurati.
- **Fonte:** nostra.
- **Immagine:** [in piedi](../../production/qa/evidence/wren-vestiti/1-in-piedi.jpg), [prima e adesso](../../production/qa/evidence/wren-vestiti/2-camicia-e-calzoni-prima-e-adesso.jpg), [farsetto](../../production/qa/evidence/wren-vestiti/3-farsetto.jpg), [da vicino, sopra](../../production/qa/evidence/wren-vestiti/4-da-vicino-sopra.jpg), [da vicino, sotto](../../production/qa/evidence/wren-vestiti/4-da-vicino-sotto.jpg), [dodici pose](../../production/qa/evidence/wren-vestiti/5-dodici-pose.jpg), [braccia aperte](../../production/qa/evidence/wren-vestiti/6-braccia-aperte.jpg), [correzioni al farsetto](../../production/qa/evidence/wren-vestiti/7-correzioni-farsetto.jpg), [correzioni nelle pose](../../production/qa/evidence/wren-vestiti/8-correzioni-pose.jpg)
- **Problema:** le maniche vecchie erano fuse col corpo e si deformavano con lui.
- **Come funziona:** una superficie larga attorno al corpo viene tagliata agli orli e rifatta a quadrati regolari. Una simulazione lenta, fatta una volta sola, la fa cadere a riposo e in ogni posa delle correttive del corpo. Le differenze diventano forme con gli stessi nomi e angoli di quelle del corpo. Ogni forma lavora solo nella sua zona (anca o ginocchio, spalla o gomito), poi tutte insieme si accordano su 18 pose di prova e 16 miste. Il gioco non simula nulla. Le pieghe nascono da onde oblique e da stoffa in più a macchie; molle larghe e un attrito leggero le tengono ampie e diffuse fino alla caviglia. Sotto la camicia i calzoni rientrano di 10 mm e la cintura si nasconde insieme al laccio. La gamba dei calzoni segue l'inviluppo del polpaccio invece del muscolo, così cade dritta; la stoffa in più sta solo fra ginocchio e stivale. La camicia è attillata (D-123): in ogni posa della spalla, fianco, dorsali e ascella si tirano verso la pelle fino alla luce che hanno a riposo, 5-9 mm, mentre petto e schiena al centro restano tesi e non ricalcano il rilievo minuto. Il farsetto poggia sulla camicia e, in basso, sui calzoni; trapunta, orli e laccio sono rilievo nella texture più 12 incroci di corda in geometria. Il colletto del farsetto è diritto: attorno al collo la superficie segue il collo e non riempie la conca verso la spalla. Il bordo del giro manica sta sempre 8 mm sopra la camicia. Da accosciato la camicia fa ponte sulla piega dell'anca invece di entrarci. La camicia coperta dal farsetto è un pezzo a parte, `wren_camicia_sotto`, che si spegne quando il farsetto è indossato. Nella prova Godot il bordo della lana ha una peluria leggera (`peluria` nello shader della prova, non ancora in quello del gioco).
- **Misurato:** in cloud, con tutta la pelle al suo posto. Calzoni: 0% in tutte le pose, tranne accosciata (0,21%, al massimo 15,2 mm). Camicia: 1,01% dei punti in accosciata (fino a 31,6 mm) e 0,40% a gamba alzata, dentro la piega dell'anca, sotto i calzoni: nelle foto non si vede pelle. Quella pelle nel modello di gioco è tolta. Distanza della camicia dalla pelle attorno all'ascella a braccia aperte: 95 punti su 100 entro 16 mm, prima circa 54. Calzoni attraverso la camicia, prima di farli rientrare di 10 mm: 2,16% in accosciata. Farsetto: al massimo 0,16% (accosciata, fino a 27,4 mm nella piega dell'anca).
- **Colore:** mediana in Godot contro tavola: calzoni, coscia 68, 58, 53 contro 67, 55, 50, piega 69, 59, 54 contro 60, 51, 45; farsetto 102, 93, 77 contro 94, 85, 70 (tavola indossata) e 102, 91, 71 (tavola smontata). Il lino non è stato rimisurato su questa versione: prima era 179, 159, 139 contro 171, 151, 130.
- **Limiti:** il colletto della camicia resta nascosto sotto quello del farsetto, mentre nella tavola spunta appena; il farsetto fa una piega gonfia al fianco a gamba molto alzata; cucitura confusa nell'angolo basso del giro manica; contorno dei calzoni un po' sfaccettato da vicino e sotto lo stivale non rifinito. Mancano le versioni per la distanza.
- **Provato e scartato:** chiudere la fessura della camicia facendo rientrare i calzoni: si strappavano (E-373). Sommare le correttive di anca e ginocchio senza dividerle per zona: in accosciata la pelle usciva sul 18% dei punti (E-372). Più stoffa distribuita uguale ovunque: pieghe a fisarmonica (E-355).
