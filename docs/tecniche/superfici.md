# Superfici, suolo e sabbia

Torna all'[indice di tutte le tecniche](../TECNICHE.md). Come si compila una scheda: [modello](../TECNICHE.md#modello-di-scheda).

### Grotta nella roccia scolpita, dentro una terra all'aperto
- **Che cosa fa:** Una grotta con la volta, scolpita nella roccia, in cui si entra a piedi dalla terra all'aperto.
- **Stato:** in gioco. A Cedar Deep (la conca della sorgente).
- **Dove sta:** `design/levels/rock_sculpt.py`; E-242. Scheda dalla PR 886.
- **Costo:** 24.996 triangoli per tutta la conca, nessuna texture nuova. Millisecondi non misurati.
- **Fonte:** inventata
- **Esito in breve:** una grotta con volta, dove si entra a piedi, dentro una terra all'aperto
- **Problema:** `rock_sculpt.py` faceva solo pareti: una grotta con volta, dove si entra a piedi, usciva aperta sul cielo.
- **Come funziona:** un luogo può chiedere quattro cose in più. `skin` alza un dosso sopra il terreno, `solid` ci scava dentro la grotta e ne tiene la volta, `dressed` mette roccia anche dove il suolo è in piano, `shade` scurisce i vertici verso il fondo. Il terreno resta il pavimento, la bocca è un pezzo del kit con radici modellate.
- **Come si usa:** `design/levels/cedar-deep/gen_hollow.py` è l'esempio; le terre che non chiedono queste voci escono identiche.
- **Limiti:** il buio del fondo è dipinto nei vertici, non segue la luce.

### Scogli e pietrame da scansioni portati al colore del porto
- **Che cosa fa:** Porta scansioni di scogli veri al colore del porto e li riveste con la stessa marea degli scogli.
- **Stato:** nel porto di prova. Posa intera del 28/12.
- **Dove sta:** `tools/blender/narrows_porto_verde/{massi_scansione,rocce_rupe}.py`. PR 899.
- **Costo:** Memoria 11 MB in BC7 per il lastrone, calcolata dalle dimensioni. Millisecondi sul PC non misurati.
- **Fonte:** adattata, da scansioni CC0 di Poly Haven.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/porto-fedelta-2026-12-28.jpg)
- **Problema:** uno scoglio modellato a mano sembra finto, e una scansione africana arancione non sta accanto alla banchina.
- **Come funziona:** lo stesso script dei massi toglie il colore e tiene luce e rilievo su un grigio caldo; lo shader dei massi aggiunge la grana della pietra e la linea di marea. La scansione si riduce a tre livelli. I ciottoli cadono uno a uno su una mappa di altezze, i grossi per primi.
- **Come si usa:** [come si rifà](../../assets/art/environments/narrows_riva/README.md); pezzi e posizioni in una lista `ShorePlanting`.
- **Misurato:** lastrone 15.000, 4.200 e 1.100 triangoli. Texture 11 MB in BC7, calcolati dalle dimensioni. Millisecondi sul PC non misurati.
- **Limiti:** va bene per pezzi isolati, non per una parete: vedi la rupe a strati qui sotto.
- **Provato e scartato:** pezzi di rupe scansionati messi in fila sulle pareti (142 pezzi: ognuno ha i suoi strati e la sua ombra, e da lontano la parete è un mucchio di massi tondi; costavano 54 MB in più. Sostituiti dalla rupe a strati), scoglio con la sua sabbia scansionata attorno (macchie grigie sulla sabbia vera: si taglia), lastrone posato sulla sabbia (pareva appoggiato lì: ora affonda del 42%), colletto di sabbia modellata attorno al lastrone (con la sabbia nuova restava un cerchio scuro, e sui prati era sabbia fuori posto), fascia nera con orlo netto (a pixel da lontano: ora sfuma e la muovono le fessure della scansione), ciottoli appoggiati sempre sul più alto (ometti di sassi), ciottoli in chiazze ovali (toppe tutte uguali: ora fasce irregolari al piede della rupe, con gruppi, vuoti e pietre mezze sepolte).

### Rupe a strati in un pezzo solo
- **Che cosa fa:** Trasforma i blocchi grigi di una rupe in una parete unica, con strati inclinati, fratture e cenge che continuano da un capo all'altro.
- **Stato:** nel porto di prova. Posa del 28/12.
- **Dove sta:** `tools/blender/narrows_porto_verde/rupe_strati.py`, chiamato da `posa_porto.py`; `masso_marea.gdshader` con `rupe_fondo.tres`. PR 899.
- **Costo:** Memoria 11 MB in BC7, 54 in meno dei pezzi scansionati che sostituisce. Millisecondi sul PC non misurati.
- **Fonte:** inventata, con una scansione CC0 di Poly Haven ([cliff_side](https://polyhaven.com/a/cliff_side)) per la grana.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/porto-fedelta-2026-12-28.jpg)
- **Problema:** una parete fatta di pezzi accostati si legge come un mucchio di massi: gli strati si interrompono a ogni pezzo.
- **Come funziona:** i blocchi grigi si fondono in un volume solo. Ogni punto si sposta secondo la sua quota nel mondo, misurata lungo un piano inclinato: banchi di spessore diverso, fessure verticali condivise, gradini ogni 3-6 m. Così strati e fratture passano da una parete all'altra senza cuciture. La cima si arrotonda e si rompe. La grana della scansione si stende dai tre lati con la stessa inclinazione. La maglia si riduce e si divide in tratti da 14 m, che Godot scarta e alleggerisce da solo. Le piante crescono sui gradini; vicino ai percorsi restano solo rilievi piccoli.
- **Come si usa:** [come si rifà](../../assets/art/environments/narrows_riva/README.md); inclinazione, banchi e gradini sono costanti in cima allo script.
- **Misurato:** cinque rupi, 227.000 poligoni al livello più vicino. Vista della spiaggia da 6,7 a 5,1 milioni di triangoli disegnati, a 1280×720 nel cloud.
- **Limiti:** una sola direzione degli strati per tutto il porto. Strapiombi più profondi di circa mezzo metro vanno messi nel modello grigio.
- **Provato e scartato:** scansione stesa com'è (le sue fasce scure larghe un metro diventavano scie orizzontali da lontano: ora si tolgono le chiazze larghe e restano crepe e grana), fratture verticali tutte aperte uguali (scacchiera: ora circa metà sono strette), strati tutti dello stesso spessore (muro di mattoni), rilievo tagliato vicino ai percorsi (pareti lisce: ora forme grandi smorzate e blocchi piccoli interi), cima piatta del blocco grigio (da lontano era una scatola).

### Rive e rupi posate sul modello grigio
- **Che cosa fa:** Riveste rupi, spiaggia e promontorio del porto grigio senza spostare le misure collaudate a piedi.
- **Stato:** nel porto di prova. Posa intera del 28/12.
- **Dove sta:** `tools/blender/narrows_porto_verde/posa_porto.py`, `src/levels/narrows_porto/riva/harbour_shore.{gd,tscn}`. PR 899.
- **Costo:** Memoria delle texture da 194 a 172 MB, calcolata dalle dimensioni. Millisecondi sul PC non misurati.
- **Fonte:** inventata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/porto-fedelta-2026-12-28.jpg)
- **Problema:** rivestire decine di metri di rupi e una spiaggia senza spostare di un centimetro le misure già collaudate a piedi, e senza che un masso finisca su un percorso.
- **Come funziona:** uno script legge le misure del porto in grigio. I blocchi di roccia diventano la [rupe a strati](#rupe-a-strati-in-un-pezzo-solo); pietre sciolte solo al piede. Dove passa il giocatore la terra è battuta e piatta, altrove ha gobbe. Le piante si posano lanciando raggi dall'alto: solo dove c'è terra, non dove esce la roccia, e sulle cenge larghe. Alla fine ogni percorso viene misurato: se una roccia ne occupa uno, lo script si ferma. Nel gioco `HarbourShore` toglie i pezzi grigi che sostituisce e dà collisione vera a spiaggia, promontorio, massi e tronchi raggiungibili.
- **Come si usa:** [come si rifà](../../assets/art/environments/narrows_riva/README.md).
- **Misurato:** posa intera in 20 secondi; 58 rocce, 31 massi, 5.600 piante e 13 pini. Texture da 194 a 172 MB, calcolati dalle dimensioni. Ombre dei pezzi pesanti gettate dal secondo livello: vista della rupe est da 9,0 a 7,4 milioni di triangoli, stessa immagine a occhio (cloud, 960×540).
- **Limiti:** I piani della locanda e della veleria hanno erba e terra provvisorie, finché non si pavimentano.
- **Provato e scartato:** prato steso intero sotto locanda e veleria (nella locanda copriva il pavimento vero di pochi millimetri, e si camminava sull'erba: ora si apre sulla pianta dei muri, col taglio nascosto sotto di essi e la soglia chiusa), muro della banchina nuovo sopra quello vecchio della loggia (due facce nello stesso punto: la vecchia usciva a macchie chiare dagli orli netti, e sembrava un difetto della fascia di marea; ora il vecchio non si costruisce più, 47.000 triangoli in meno), file di pezzi una sopra l'altra a piombo (sotto restava un vuoto scuro: ora ogni fila arretra e parte più in basso); arco tutto coperto di pezzi scansionati (un mucchio di massi: ora solo ai piedi); rupe di fondo con lo scoglio basso della riva (liscia e marrone: ora una parete fessurata); prato steso fino all'orlo del rettangolo (lembi d'erba sospesi: ora finisce dove finisce la roccia); orlo frastagliato delle scansioni prolungato com'è (il fianco diventava una tenda a strisce: ora l'orlo si distende a ogni passo e ha lo spigolo vivo, e gli spigoli della rupe portano pezzi messi in diagonale); spiaggia con la sola sabbia scansionata (liscia e uguale da lontano: ora increspature del vento a chiazze, gusci sparsi e sabbia asciutta più chiara).

### Raccordi fra i fogli del terreno
- **Che cosa fa:** Chiude le fessure fra prati, muri e rupi da cui si vedeva il mare.
- **Stato:** nel porto di prova. Messa il 1/1/2027.
- **Dove sta:** `tools/blender/narrows_porto/zone/{vuoti,raccordi}.py`, `tools/godot/harbour_surfaces.tscn`, nodo `Raccordi` in `narrows_zone.tscn`.
- **Costo:** 21.448 triangoli, 1,9 MB, nessuna texture nuova; triangoli per fotogramma fra +0,1 e +0,9% in dieci viste, misurati con i primi 16.384. Millisecondi sul PC non misurati.
- **Fonte:** inventata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/vuoti-terreno-2027-01-01.jpg)
- **Problema:** ogni terreno è un foglio tagliato sulla sua forma grigia, senza niente dietro: dove due fogli non si toccano si vede il mare.
- **Come funziona:** `harbour_surfaces` scrive ciò che il gioco disegna. Da lì cinque tipi di pezzi: l'orlo basso vero di rupi e fronti continua in giù; il prato si allarga fin sotto il muro o la rupe accanto; dietro una crepa stretta si mette la pelle della forma grigia, sempre più indietro dei fogli visibili; dove una parete scolpita finisce prima del suo grigio, gli ultimi metri si ripetono specchiati e combaciano da soli (testa della cava); lungo lo scivolo un piede di roccia basso copre l'orlo dentellato della parete; sotto uno spigolo che sporge con il taglio piatto si mette una mensola di roccia che lo raccorda alla rupe (dietro la locanda). I materiali si stendono sul mondo, quindi il disegno continua senza stacco.
- **Come si usa:** [come si rifà](../../assets/art/environments/narrows_porto/README.md). `vuoti.py` elenca i posti sospetti visti dagli occhi di Wren: è un elenco da guardare, non il conto dei difetti, perché una rupe guardata di striscio dà lo stesso segnale.
- **Controlli:** `test_no_gap_in_the_ground_shows_the_sea` guarda undici punti dagli screen di Valerio.
- **Limiti:** si rilancia quando cambia un terreno. Una parete specchiata va bene per pochi metri: su tratti lunghi la simmetria si vede. Se in un posto nuovo due fogli non si toccano, va aggiunto un pezzo a mano in `raccordi.py`.
- **Provato e scartato:** roccia di fondo sotto tutto il porto (117.734 triangoli, 10,9 MB, 5-14% di triangoli in più a fotogramma nella prima prova, e restavano fori e schegge).

### Suoli cuciti dalle tavole approvate
- **Che cosa fa:** Ricava i terreni che si ripetono dalle tavole approvate, senza giunte visibili.
- **Stato:** in gioco. Nelle sette terre.
- **Dove sta:** [README dei suoli](../../assets/art/environments/ground/README.md).
- **Costo:** Memoria dei suoli nelle Pianure da 213 a 64 MB (PR 743). Nelle altre sei da 128-213 a 30-75 MB, calcolata e non misurata (PR 749).
- **Fonte:** adattata.
- **Immagine:** [prima e dopo](../../production/qa/evidence/terreni/narrows-tavola-prima-dopo.jpg)
- **Esito in breve:** terreni vicini alle tavole e più leggeri
- **Problema:** i terreni erano generici e pesanti, lontani dalle tavole.
- **Come funziona:** dai campioni dipinti di una tavola si prendono tasselli che combaciano bene, si uniscono lungo il taglio meno visibile e si ottiene un quadrato che si ripete senza giunture (image quilting, Efros e Freeman 2001). Altezza, normali e rugosità si leggono dalla luce dipinta.
- **Come si usa:** `tools/art/ground_from_plate.py <tavola> <ricetta.json> <cartella>`, poi `ground_plate` nel mondo della terra. Nessun credito.
- **Limiti:** al massimo sei strati a 2048, tutti della stessa misura. L'altezza ricavata dal dipinto può essere al contrario: i solchi delle Pianure lo erano (E-142).

### Sabbia della spiaggia a cinque stati, con orme
- **Che cosa fa:** Sabbia asciutta, compatta, increspata, con conchiglie e smossa, con le orme di uno stivale che l'onda cancella.
- **Stato:** in gioco; le orme dal 2/1/2027 anche sulla mappa intera. Materiali e scena di prova in questa cartella di strumenti; il montaggio nel porto è sul ramo del porto.
- **Dove sta:** `tools/art/material_maker/sand_surfaces.py`, `sand_beach/`; nel porto `sabbia.gdshader` e `harbour_sand.gd`.
- **Costo:** 54 MB di memoria video in più. Da 1,0 a 4,0 ms in più secondo la vista, 4,1-5,5 con Wren in acqua ([misure](../ricerche/alleggerimento/dati/prove-acqua-sabbia-2026-12-29.md), GTX 1660 Super, 2560 × 1440, 29/12/2026).
- **Fonte:** adattata. Scansioni CC0 per grana e colore.
- **Problema:** la sabbia del porto era piatta e uguale ovunque.
- **Come funziona:** cinque superfici da 1,9 m; increspature e calpestio da un nodo shader di Material Maker; conchiglie e sassolini disegnati in Python. Nel porto lo stato è scelto da quota sul mare e bagnato di `shore_at`; le orme sono mappe di altezza che agiscono solo su normale e colore, quindi geometria e collisioni non si muovono.
- **Limiti:** un rumore fine sul bordo dell'orma diventa a denti di sega; il bagnato non va dipinto nella texture; la scansione di gusci triti da sola sembrava terra screpolata. Il rosso dei vertici della spiaggia vale «lontano dalle pozze»: ai bordi deve restare 0,5, o contro il fondale compare una riga (E-310).

### Orme scavate nella sabbia, che franano e si bagnano
- **Che cosa fa:** Gli stivali di Wren scavano la sabbia asciutta: la buca ha fondo, pareti in ombra e bordo rialzato, e quando il piede si alza le pareti franano. Nella sabbia bagnata l'orma è bassa e netta, con la suola leggibile, finché un'onda la cancella.
- **Stato:** in gioco. Aspetto e costo approvati da Valerio il 2/1/2027 (D-145). Sostituisce le 48 orme disegnate nella sabbia.
- **Dove sta:** `sand_prints.gdshaderinc`, `sabbia.gdshader` e `harbour_sand.gd` in `src/levels/narrows_porto/`; mappa in `src/rendering/footprint_field.gd` e `.glsl`; piedi e granelli in `src/vfx/treading_feet.gd` e `sand_spray.gd`; affondamento in `foot_planter.gd` (`sink`).
- **Costo:** circa 8 MB di memoria video per le due mappe. Processore: 0,2 ms per fotogramma con 55 orme e 0,3 con 315, misurati in cloud mentre la macchina faceva altro.
- **Fonte:** adattata dalla mappa delle orme nella neve già nostra. Riferimento per il comportamento: un video indicato da Valerio il 2/1/2027, visto in fermi immagine.
- **Problema:** le orme erano un disegno su sabbia piatta, tutte uguali: niente buca, niente movimento, al massimo 48.
- **Come funziona:** due mappe seguono la telecamera: una fine (10 m, 1 cm per punto) e una larga (31 m, 4 cm). In ogni punto c'è quanto la sabbia è scesa o salita. Lo shader cerca il fondo della buca lungo lo sguardo e poi guarda verso il sole per sapere che cosa fa ombra; nessun vertice si muove. L'orma nasce quando il piede è davvero fermo a terra, letta dalle ossa. Uscito il piede, le pareti scendono sotto i 34 gradi in circa un secondo; correndo la punta spinge indietro un mucchietto. Quota sul mare e bagnato decidono fra asciutto e bagnato, quindi la marea che sale cambia anche le orme.
- **Misurato:** PC (GTX 1660 Super, 2560 × 1440, FSR 2 al 67%), commit 4da6bd77a contro 0f8968ef9, fps medi, 2/1/2027. Senza orme: asciutta 101,7 → 100,2 di giorno e 89,2 → 87,0 al tramonto. Con orme vicine: asciutta 102,0 → 99,9 e 89,2 → 87,0; bagnasciuga 90,7 → 99,0 e 77,1 → 80,9. Memoria da 5,6 a 9 MB in più. Poi i quadrati di mappa senza orme non si leggono più (2d7a50103): in spiaggia 63,6 → 62,8 di giorno e 59,2 → 58,3 al tramonto contro la base, guadagno dell'alleggerimento non misurabile. Un blocco al primo granello, 1,4 s in cloud a memoria vuota, è tolto preparandone uno nascosto all'avvio (ora 3 ms); sul PC da confermare.
- **Limiti:** la buca è scavata alla vista, non nella forma: di profilo, radente, il bordo resta piatto. Le ombre vere (di Wren, dei massi) non scendono nella buca.
- **Provato e scartato:** bordo alto 5 cm (sembrava un cordolo e faceva ombre false); scurire la parete in ombra e insieme girarla via dal sole (buca nera: l'ombra va contata una volta sola); abbassare tutto il corpo per affondare (i piedi venivano rialzati dall'appoggio: ora scende l'appoggio stesso); granelli con il materiale pronto di Godot (diventavano bianchi, vedi errori).
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/sabbia-viva-2027-01-02.jpg)

### Sabbia senza i conti che non si vedono
- **Che cosa fa:** La sabbia salta i sorteggi che non arrivano nell'immagine e cerca le orme solo nel riquadro dove ce ne sono.
- **Stato:** in gioco
- **Dove sta:** `src/levels/narrows_porto/sabbia.gdshader`; il riquadro delle orme lo dà `harbour_sand.gd`.
- **Costo:** nessuno in più.
- **Fonte:** inventata.
- **Esito in breve:** identica sul PC; le orme non costano più
- **Problema:** con 48 orme a terra ogni punto di sabbia, anche lontano, le scorre tutte cinque volte. Le misure fatte finora non lo vedono, perché nella scena di prova Wren non cammina.
- **Come funziona:** fuori dal riquadro che contiene le orme il giro si salta; le conchiglie, il calpestio e il pezzo girato si sorteggiano solo dove possono comparire.
- **Come si usa:** niente da fare, è automatico.
- **Misurato:** PC (GTX 1660 Super, 2560 × 1440), 0 punti diversi in 18 viste, da fermo e in movimento. Senza orme il guadagno è nullo; 48 orme costavano 0,26 ms in media e fino a 1,06, con questa versione 0,02 ([misure](../ricerche/alleggerimento/dati/giro-2026-12-29-pomeriggio.md)).
- **Limiti:** misurato con orme lontane: dentro il riquadro delle orme vere il costo resta. Sul processore 48 orme costano circa 0,05 ms ogni sessantesimo di secondo (misura in cloud, 2/1/2027).
- **Verdetto:** **Buona:** PC, QHD, con 48 orme il loro costo scende da 0,26 a 0,02 ms in media (massimo 1,06 prima), immagine identica; senza orme non cambia nulla. Manca la prova con le orme vicine.

### Libreria di materiali 3D
- **Che cosa fa:** Una raccolta di pietre, legni e suoli con rilievo, uguale per tutte le terre.
- **Stato:** in gioco. In uso in parte: alcuni strati fanno da suolo in alcune terre. Lo shader con rilievo e ombra propria e i 35 pezzi modulari non sono ancora montati in nessun livello.
- **Dove sta:** [README della libreria](../../assets/art/environments/library3d/README.md), PR 733.
- **Costo:** 11,3 MB di memoria video per materiale a 2048, 3,3 MB a 1024 (calcolati). Millisecondi **non misurati**.
- **Fonte:** adattata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/materiali-libreria/materiali-vicino.jpg)
- **Esito in breve:** suolo di molte terre, rupi e massi; i pezzi modulari non sono ancora montati
- **Problema:** ogni terra si rifaceva le superfici da capo, spesso piatte.
- **Come funziona:** 89 ricette Python fanno lavorare Material Maker, che produce colore, altezza, normali, rugosità e gli orizzonti con cui il rilievo si fa ombra da solo.
- **Come si usa:** `Library3D.material("hollow_fieldstone")`. Prima di creare una superficie, cercarla qui.
- **Limiti:** 68 materiali controllati solo su tavole piatte. Un materiale nuovo sostituisce il vecchio, non si aggiunge.

### Superfici proprie di Stillmere
- **Che cosa fa:** Dà a Stillmere le sue superfici, diverse da quelle delle altre terre.
- **Stato:** in gioco. (PR 654).
- **Dove sta:** PR 654.
- **Costo:** Memoria video in più circa 45 MB. Millisecondi non misurati.
- **Fonte:** adattata.
- **Esito in breve:** ogni terra ha le sue superfici
- **Problema:** gli edifici di Stillmere usavano le texture del villaggio delle Pianure.
- **Come funziona:** un atlante 4K composto dalle superfici dipinte già esistenti, con la stessa disposizione, così nessun modello cambia.
- **Come si usa:** `tools/art/material_maker/surface_atlas.py`.
- **Limiti:** confrontato con un render di Blender, non nel gioco.

### Atlante con volume e rocce della libreria
- **Che cosa fa:** Fa sporgere pietre, tavole e tegole delle case e dà grana vera alle rocce, senza toccare i modelli.
- **Stato:** in gioco. Nelle sette terre.
- **Dove sta:** `assets/art/shaders/kit_relief.gdshaderinc`, `library_rock.gdshaderinc`, `gorge_rock.gdshader`, `src/levels/dressing/library_rock.gd`, foto con `tools/godot/surface_closeups.tscn`. Scheda dalla PR 843.
- **Costo:** Calcolato in BC7 con mipmap: atlante da 5,6 a 22,4 MB per terra, roccia di una terra da 2,8 a 11,2 MB, Floe 45 MB in meno (tolta una roccia da 4096), terreni invariati. Millisecondi sul PC da misurare.
- **Fonte:** inventata (parallasse e ombra propria sono note; nuovo è metterle in un atlante condiviso senza tangenti né modelli rifatti).
- **Esito in breve:** intonaci, pietre, tavole e tetti di tutte le case si scavano e si fanno ombra senza toccare un modello
- **Problema:** quasi tutti gli edifici e gli oggetti di una terra vestono un solo atlante 4K, ma le sue normali erano a 2048 e l'intonaco (ovunque) e la pietra (Narrows, Scrivenhold) non avevano rilievo. Rupi e massi di quattro terre usavano una sola roccia da 1024; i sassi sparsi non avevano nessuna texture.
- **Come funziona:** `atlas_volume.py` tiene la disposizione dell'atlante e il tono medio di ogni zona, ci stende facciate nuove fatte con Material Maker e scrive in una texture 4096 pendenza, altezza e quanto cielo vede ogni incavo (`<terra>_kit_volume.webp`). `kit_relief.gdshaderinc` ricava gli assi del disegno dalle derivate (i modelli non hanno tangenti), segue lo sguardo dentro il rilievo entro 12-20 m e rifà la strada verso il sole per l'ombra. La profondità è in pixel di atlante, quindi segue la misura del disegno sul pezzo. Per le rocce `library_rock.gdshaderinc` divide la texture per la sua media: la tinta scelta per la terra resta, entrano grana, fratture e ombre.
- **Come si usa:** `python3 tools/art/material_maker/atlas_volume.py <terra> <cartella basi>`, con il piano in `tools/art/material_maker/atlas_volume/<terra>.json`. Per una roccia: `"library": "vales_cliff", "library_metres": 1.6, "library_depth": 0.05` nel blocco `stone` di una regola o in `cliffs`; per le pareti `"rock"` in `ROCK_LOOK`. Sotto i 45 cm la profondità va a 0.
- **Misurato:** calcolato in BC7 con mipmap: atlante da 5,6 a 22,4 MB per terra, roccia di una terra da 2,8 a 11,2 MB, Floe 45 MB in meno (tolta una roccia da 4096), terreni invariati. Millisecondi sul PC da misurare. Prima e dopo in `production/qa/evidence/environments/superfici-volume-2026-12-26.jpg`.
- **Limiti:** il contorno di un pezzo resta quello del modello. Dove l'UV è stirata più di 3-7 volte (alcune travi e bugne) o il pezzo è dipinto con pochi pixel (foglie, stoffe) la profondità si spegne, altrimenti compaiono puntini. Le parti prese da un tratto stirato dell'atlante restano striate: va rifatta l'UV del modello.
- **Ombre che seguono le crepe (27/12):** nelle pareti le ombre larghe dipinte nei vertici erano nuvole morbide e facevano sembrare sfocata una roccia nitida. `shade_break` (0-1, spento se non richiesto) le rompe con l'altezza della roccia: il buio va nelle crepe, la luce sugli spigoli. In uso a Cedar Deep; da provare a Narrows ed Eight Vales.
- **Provato: Roccia della libreria sotto la tinta di un masso:** in uso. rupi, massi e sassi prendono grana e fratture vere e tengono i colori della terra.

### Colle di zolla
- **Che cosa fa:** Tiene erboso un colle ripido: la roccia esce solo dove è a picco.
- **Stato:** in gioco. Sul colle del castello di Hollow Plains.
- **Dove sta:** `src/levels/dressing/land_ground.gd`, `meadow_map.gd`, `cliff_dressing.gd`, `src/levels/terrain_quality.gd`; prova `tests/unit/levels/test_hill_turf.gd`. Scheda dalla PR 861.
- **Costo:** non misurato.
- **Fonte:** inventata.
- **Esito in breve:** un colle resta erboso anche a 60 gradi e la rupe esce solo dove è a picco, senza toccare altezze né modelli
- **Problema:** oltre 35-50 gradi il terreno passava da solo ad argilla, lo shader ci dipingeva roccia a strati, l'erba si fermava e i moduli di rupe uscivano a riquadri isolati. La tavola mostra zolla secca con poche pietre.
- **Come funziona:** un disco `ground.turf_hill` [x, z, raggio] nel file di arredo. Dentro, lo shader non dipinge la roccia, `LandGround.paint_turf` stende lo strato d'erba con chiazze di ghiaia e bordo irregolare, e `MeadowMap.flat_at` lascia crescere i ciuffi su pendii più ripidi (la stessa regola vale per i ciuffi e per la mappa della luce). In `cliffs.steeper` [x0, x1, z0, z1, pendenza] i moduli di rupe partono da una pendenza maggiore, così restano in gruppi continui.
- **Come si usa:** si scrivono i due campi, più regole di pietre e cespugli con `area` e `min_slope`; in `_paint_ground` si chiama `ground.paint_turf(<strato di ghiaia>)` prima delle altre pitture.
- **Limiti:** un solo colle per terra; i ciuffi restano verticali, quindi sulle pareti a picco serve la rupe.

### Buca asciutta nel terreno a un metro
- **Che cosa fa:** Scava una fossa stretta in un terreno che ha una sola altezza per metro.
- **Stato:** in gioco. In Hollow Plains (la fossa del grano).
- **Dove sta:** `src/levels/gathering/weapon_finds.gd`, `tools/blender/containers/land_hollow_plains.py` (`sod`). Scheda dalla PR 883.
- **Costo:** non misurato.
- **Fonte:** inventata.
- **Esito in breve:** una fossa di 1,2 m entra in un terreno con un'altezza per metro senza che si veda lo scavo
- **Problema:** il terreno ha un'altezza per metro: una fossa di 1,2 m non ci sta, e con un buco vero si vedono i pendii intorno.
- **Come funziona:** la riga del contenitore ha `"hollow": [raggio, profondità]`. `WeaponFinds.dig` spiana il cerchio alla quota `y` e abbassa solo i quattro punti attorno al centro; una striscia di zolla nel modello copre i pendii, con erba sempre più rada e secca verso il bordo. Un piano invisibile sotto la zolla regge Wren.
- **Come si usa:** il centro va a metà fra i punti (coordinate che finiscono in ,5), la zolla arriva ad almeno 1,75 m.
- **Perché la zolla si fonda col prato:** è un pezzo a parte (`Sod`) senza contorno né ombra, perché su fili di 5 mm il contorno diventa tutto inchiostro; normali quasi verso l'alto e niente ombra cotta (`kit._as_ground`); tinte `plainsoil` e `plainstraw` misurate sui pixel del prato alla luce della terra.
- **Limiti:** una sola fossa quadrata di un metro; più larga vuole più punti e più zolla.

### Orme disegnate lungo i giri dei paesani
- **Che cosa fa:** Disegna sulla neve le piste lasciate dai giri quotidiani dei paesani.
- **Stato:** in gioco. A Floe.
- **Dove sta:** `design/levels/floe/gen_camp.py` (`tracks`), `src/levels/dressing/snow_tracks.gd`, `assets/art/shaders/snow_print.gdshader`. Scheda dalla PR 771.
- **Costo:** Cloud: memoria delle texture uguale (1266 MB). Millisecondi non misurati.
- **Fonte:** inventata.
- **Esito in breve:** le piste dicono dove si cammina, senza calcoli mentre si gioca
- **Problema:** le orme sparse a caso non portano da nessuna parte.
- **Come funziona:** il generatore legge i percorsi veri dei paesani e posa più file di orme lungo ciascuno, più fitte dove passano in tanti. Ogni orma è un solo incavo, suola e tacco, con il fondo più scuro.
- **Come si usa:** si rilancia `design/levels/floe/gen_layout.py --install` quando cambia un percorso.
- **Limiti:** sono fisse; non registrano i passi di chi gioca.

### Base del masso che prende la terra
- **Che cosa fa:** La base del masso si sporca di terra e prende un'ombra dove tocca il suolo.
- **Stato:** in gioco.
- **Dove sta:** [prova](../ricerche/video-youtube/prove/roccia_al_suolo.md). Scheda dalla PR 843.
- **Costo:** nessuna memoria in più. Millisecondi non misurati.
- **Fonte:** trovata.
- **Come funziona:** Base del masso che prende la terra.
- **Esito:** Bordo irregolare di polvere e ombra di contatto, nessuna memoria.

### Intonaco scrostato con spessore
- **Che cosa fa:** Dà profondità vera ai bordi dell'intonaco caduto.
- **Stato:** nel porto di prova. Usata nella loggia.
- **Dove sta:** [materiali](../../assets/art/environments/narrows_porto/README.md). PR 889.
- **Costo:** non misurato.
- **Fonte:** adattata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/angolo-loggia-vicino-2026-12-27.jpg)
- **Come funziona:** Intonaco scrostato con spessore: parallasse profonda sulla mappa di altezza e riga d'ombra dipinta sotto ogni scaglia.
- **Esito:** La profondità in Godot si conta in unità di UV: su un materiale da 4 m basta `heightmap_scale` 0,35.

### Pochi danni nel porto, scelti a mano
- **Che cosa fa:** Rompe il muro solo dove c'è un motivo: la facciata della Casa 1 sulla terrazza (crepa che sale dal crollo per le fughe, due pietre cadute ai piedi) quattro spigoli sulla banchina (stipite della porta del porto, due del pilastro di mezzo della rimessa, quello verso il mare) e due più in alto (la testa del muro all'arrivo della scala, l'angolo della Casa 3), con la sagoma che cambia e i blocchi ai piedi.
- **Stato:** in prova. Nei pezzi del porto, millisecondi ancora da misurare sul PC.
- **Dove sta:** `tools/blender/narrows_porto/danni.py` (dati e agganci a `blocco` e a `Cantiere.finisci`), `tools/blender/bordi_vissuti/` (schegge e crepe).
- **Costo:** nei quattro pezzi 307.286 → 355.828 triangoli (+16%, livelli lontani compresi), dati delle forme circa +2 MB (stima), nessuna texture nuova.
- **Fonte:** inventata
- **Esito in breve:** pochi spigoli rotti davvero, ognuno con il suo perché; il resto del muro esce identico
- **Problema:** muri e spigoli tutti perfetti per un porto antico. Le sole scheggiature sulle facce, con i ciottoli a terra, non si leggevano.
- **Come funziona:** ogni spigolo rotto è una riga di dati: posizione, verso, morsi (quota, mezza altezza, fondo) e motivo. Si infittiscono solo le facce attraversate dalla frattura, i punti oltre rientrano (ne resta un quinto di rilievo, così davanti e dietro non combaciano), la malta va un dito più dentro, la trama sulle facce rotte si rimette di piatto. Con `SENZA_DANNI=1` i pezzi escono identici byte per byte.
- **Come si usa:** si aggiunge una riga in `danni.py` e si ricostruisce il pezzo.
- **Limiti:** uno spigolo si legge quando lo si vede contro il cielo o contro un fondo chiaro; sui muri piccoli, bassi o in ombra sembra una macchia (provate e tolte due teste di muro lungo la scala). Le collisioni restano quelle del porto in grigio. La riva e lo scivolo sono esclusi: lo script di oggi non rigenera il pezzo salvato.

### Scansioni libere rielaborate per il porto
- **Che cosa fa:** Parte da fotografie misurate di intonaco, ardesia e pietra e le avvicina alle tavole.
- **Stato:** nel porto di prova. Usata nel primo angolo del porto.
- **Dove sta:** [materiali](../../assets/art/environments/narrows_porto/README.md). PR 889.
- **Costo:** 4K compresse BC7, 167 MB per quattro materiali condivisi da tutto il porto. Millisecondi non misurati.
- **Fonte:** adattata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/angolo-loggia-vicino-2026-12-27.jpg)
- **Come funziona:** Scansioni libere CC0 di Poly Haven rielaborate in `materiali_veri.py`: intonaco a scaglie con rumore e celle, ardesia con licheni, pietra neutralizzata.
- **Esito:** Più vicine alle tavole delle superfici dipinte di `library3d`; 4K compresse BC7, 167 MB per quattro materiali condivisi da tutto il porto.

### Molti materiali da poche immagini, invecchiati dal posto
- **Che cosa fa:** dà al porto 29 superfici diverse e mai uguali fra loro con 16 coppie di immagini.
- **Stato:** in prova. Da montare nei modelli: i primi sono locanda, veleria, ponte e relitto.
- **Dove sta:** `assets/art/environments/narrows_porto/superficie_porto.gdshader`, [indice](../../assets/art/environments/narrows_porto/superfici/README.md), script in `tools/blender/narrows_porto/superfici/`, maschere in `tools/art/material_maker/harbour_masks.py`.
- **Costo:** 137 MB di memoria video con tutto caricato (calcolato, BC7 con mipmap); 8-11 MB un'immagine nuova da 2K, niente una variante. Millisecondi sul PC **non misurati**.
- **Fonte:** adattata.
- **Come funziona:** colore e altezza in un'immagine, normale, ruvidità e occlusione nell'altra (due letture invece di tre). Maschere comuni, lette dal posto nel mondo, mettono licheni, muschio, colature, vernice caduta, riga della marea e balani; una lettura sette volte più larga decide le zone, così il disegno non torna. Entro 11 m una trama fitta aggiunge fibre e grana. I balani e la gomena sono modellati in Blender e cotti; gli altri partono da scansioni CC0 con tavolozza, spacchi e rilievo nostri.
- **Come si usa:** il nome della superficie in Blender è il nome del materiale; lati in `LATI` di `pezzi_veri.py`. Una variante è una voce in `materiali.py`. L'alfa dei vertici a 0 bagna il pezzo.
- **Misurato:** [foto vera, Godot da vicino e da lontano](../../production/qa/evidence/narrows-porto/materiali-nuovi-2027-01-01.jpg), in una scena di prova con la luce di mezzogiorno del porto, non nel livello.
- **Limiti:** costa più letture per pixel di un materiale semplice: sugli oggetti piccoli e lontani conviene spegnere ciò che non serve (licheni, muschio e denti a 0 non si leggono). La marea vale per il livello 0,92 m: chi è più in alto o in basso cambia `marea`. Nelle tinte sopra 1 il colore sale molto più in fretta (sono valori sRGB).

### Mappe del porto a 2K dove il 4K non aggiunge niente
- **Che cosa fa:** libera memoria video dai materiali di oggi senza togliere dettaglio.
- **Stato:** solo studiata. Proposta a Valerio, non applicata.
- **Dove sta:** `process/size_limit=2048` nei `.import` delle immagini elencate sotto; nessun file grafico cambia.
- **Costo:** circa 190 MB in meno (calcolato); sul PC **non misurato**.
- **Fonte:** inventata.
- **Come funziona:** ogni mappa è stata ridotta a metà e riportata a 4K; dove la differenza è minima (oltre 37 dB) il 4K tiene solo rumore.
- **Misurato:** `orm` di arenaria 43,7 dB, pietra_licheni 41,9, scisto 43,1, quercia_argento 40,6, terra_orto 38,5 (16 MB l'una); negli interni `orm` di intonaco_calce 37,3, legno_calpestato 39,8, legno_chiaro 38,7, muro_conci 47,1, pietra_scalpellata 44,5, rovere_scuro 39,2; `legno_chiaro_normali` 66,4.
- **Limiti:** il guadagno vale solo per i materiali caricati insieme: dal porto si recuperano gli 80 MB degli esterni, gli altri quando una stanza è aperta. Prima di applicarla serve un confronto nel gioco, stessa inquadratura, da vicino.

### Lastre del selciato e assi del pontile da scansioni, a confronto con le foto
- **Che cosa fa:** Dà al selciato del porto e al pontile una superficie propria, diversa da quella dei muri e delle travi.
- **Stato:** nel porto di prova. Lastre e fughe sui modelli della banchina; il pontile è stato rifatto l'1/1/2027 ([scheda](edifici.md#pontile-cancello-dello-scivolo-e-panca-incastri-veri-e-due-ante-disuguali)).
- **Dove sta:** `tools/blender/narrows_porto/materiali_esterni.py`, `pontile.py`, `lastricato` in `pezzi_veri.py`; scatti con `tools/godot/harbour_floor_shots.tscn`.
- **Costo:** calcolato in BC7 con mipmap: lastre 48 MB, assi 48 MB, fughe 3 MB. Millisecondi non misurati.
- **Fonte:** adattata. Scansioni CC0 di Poly Haven, toni presi dalla tavola dei materiali e da foto vere.
- **Immagine:** [foto vere e gioco a confronto](../../production/qa/evidence/narrows-porto/esterni-selciato-pontile-2026-12-28.jpg)
- **Problema:** selciato e muri portavano la stessa pietra, e il legno la stessa vena di travi, porte e mobili.
- **Come funziona:** della roccia si tiene solo il chiaroscuro, ricolorato grigio caldo come nella tavola 6, con grana di minerali, licheni e terra nelle crepe. Le vene della scansione corrono tutte in diagonale: si girano a chiazze, si smorzano e ogni lastra ha il suo verso e la sua scala. Bordi consumati, fughe di sabbia con terra a chiazze. Le tavole si fanno ritagliando il dentro di ogni asse della scansione, senza i giunti, poi argento lungo la vena, macchie e spacchi. Il pontile ha un'asse per pezzo, con larghezza, storta e tinta sue.
- **Limiti:** il bagnato (velo scuro, lucido, pozze) lo dà la pioggia del porto (PR 904); con la nuova luce le lastre al sole tendono al crema; la grana a puntini va guardata in movimento; le foto di confronto vengono da un altro luogo e da un'altra luce.

### Ardesia dei tetti dallo spacco di una scansione
- **Che cosa fa:** Dà ai tetti del porto lastre grigio azzurre lisce come nella tavola 6, al posto di una superficie granulosa e gialla.
- **Stato:** nel porto di prova, sui tetti vicini e su quelli lontani.
- **Dove sta:** `ardesia` in `tools/blender/narrows_porto/materiali_esterni.py`; tetti lontani con `tetto_lontano.py`; scatti `tetto` e `tetto_vicino` di `tools/godot/harbour_floor_shots.tscn`.
- **Costo:** stesse misure di prima (colore e normali 4K, orm 2K): memoria invariata. Millisecondi non misurati.
- **Fonte:** adattata. Scansione CC0 di Poly Haven `patterned_slate_tiles`, toni dalla tavola dei materiali.
- **Immagine:** [tetto vero, tavola e gioco a confronto](../../production/qa/evidence/narrows-porto/tetti-ardesia-2026-12-28.jpg)
- **Problema:** la superficie veniva da una roccia: da asciutta sembrava granito con molto lichene giallo, da bagnata nera e a grani scintillanti.
- **Come funziona:** dalla scansione si ritagliano solo pezzi interni alle lastre, mai le fughe, e si accostano sfumando: resta lo spacco e spariscono i giunti, che in gioco li fanno le lastre modellate. Colore grigio azzurro rifatto sopra il chiaroscuro, poco lichene, muschio a chiazze, rilievo leggero così l'acqua resta lucida.
- **Limiti:** al sole resta più chiazzata della tavola; le tinte per lastra stanno nei modelli e non sono cambiate.

### Corda di canapa da scansione
- **Che cosa fa:** Dà alle cime del porto trefoli, solchi e fibre presi da una corda vera.
- **Stato:** nel porto di prova.
- **Dove sta:** `corda` in `tools/blender/narrows_porto/materiali_esterni.py`; scatti `corde` e `corde_vicino` di `tools/godot/harbour_floor_shots.tscn`.
- **Costo:** due mappe da 1024 invece che da 512: circa 2,8 MB in BC7 con mipmap, 2 MB in più. Millisecondi non misurati.
- **Fonte:** adattata. Scansione CC0 `Rope001` di ambientCG.
- **Immagine:** [prima e dopo](../../production/qa/evidence/narrows-porto/corde-2026-12-29.jpg)
- **Problema:** la fibra era disegnata da formule, con solchi morbidi e tutti uguali.
- **Come funziona:** la scansione, 2:1, si stringe in un quadrato che si ripete; il colore diventa quasi neutro perché la tinta di ogni cima sta nei vertici, e le pendenze di lato si alzano per compensare.
- **Limiti:** in gioco la differenza si vede solo da vicino; le spire sul tamburo della gru restano squadrate per la loro forma, non per la mappa.

### Trama vista due volte
- **Che cosa fa:** Ripete la trama più in piccolo, così la superficie resta nitida da vicino.
- **Stato:** nel porto di prova. Usata nella casa dei pescatori.
- **Dove sta:** [shader](../../src/levels/narrows_porto/room_surface.gdshaderinc). PR 889.
- **Costo:** non misurato.
- **Fonte:** adattata.
- **Come funziona:** Trama vista due volte, la seconda 4,3 volte più piccola sopra la prima.
- **Esito:** Le superfici da 2 m restano nitide a 40 cm senza texture più grandi.

### Sabbie della spiaggia e orme
- **Che cosa fa:** Cinque sabbie che si ripetono (asciutta, compatta, increspata, con conchiglie, smossa) e le orme di Wren sull'asciutto e sul bagnato.
- **Stato:** in prova. Base approvata il 28/12/2026; correzioni di orme, colore e conchiglie in corso, poi entra nel porto di prova.
- **Dove sta:** `/mnt/project-files/materiali/sabbia/` (texture, tavola e note). PR non ancora aperta.
- **Costo:** non misurato.
- **Fonte:** nostra, fatta con Material Maker e confrontata con foto vere.
- **Immagine:** tavola di prova nella pagina delle tecniche; il file è `/mnt/project-files/materiali/sabbia/tavola-sabbia.jpg`
- **Come funziona:** ogni sabbia copre 1,9 metri di lato con colore, rilievo e altezza a 2048 punti. L'altezza va da 0,6 cm (compatta) a 5,5 cm (smossa). Il bagnato non è nel disegno: lo dà [Riva che resta bagnata](acqua.md#riva-che-resta-bagnata).
- **Limiti:** oggi sta in una scena a parte, con un'acqua semplificata.

### Superfici realistiche degli interni: un nodo shader dentro Material Maker
- **Che cosa fa:** Crea legno, pietra e intonaco realistici per gli interni, con l'usura regolabile.
- **Stato:** in prova. Su quindici superfici (28/12); Valerio le ha viste nella prima versione ("buona base"). Non usate nel gioco.
- **Dove sta:** grafi in `assets/art/environments/materials/interiors/`. Scheda dalla PR 892.
- **Costo:** Memoria calcolata in BC7: 21,3 MB per mappa a 4096. Millisecondi non misurati.
- **Fonte:** nostra.
- **Problema:** le superfici della libreria sono dipinte e con le fughe scure; agli interni del porto servono realistiche e senza linee.
- **Come funziona:** ogni superficie è un solo nodo shader (GLSL con rumori periodici) in un grafo `.ptex`: si apre nella GUI e i cursori Wear e Variant rifanno le varianti. Material Maker ricava le normali; lo script calcola l'occlusione.
- **Come si usa:** `tools/art/material_maker/interior_surfaces.py <cartella> --godot <bin> --mm <sorgenti di Material Maker>`. Nessun credito.
- **Misurato:** quindici superfici (sei a 4096, quattro a 2048, cinque a 1024) in circa 6 minuti nel cloud (lavapipe); bordi senza giunte (salto ai bordi non superiore a quello fra pixel vicini). Memoria calcolata in BC7: 21,3 MB per mappa a 4096. Millisecondi non misurati.
- **Trappole:** Material Maker esporta la profondità, non l'altezza (va invertita); usura da passaggio, acqua e fumo va per posizione nello shader di gioco, non nella texture.

### Superfici degli interni dalle scansioni CC0
- **Che cosa fa:** Parte da fotografie misurate di materiali veri per le superfici degli interni.
- **Stato:** in prova. (28/12), su richiesta di Valerio di puntare al fotorealismo. Non usate nel gioco.
- **Dove sta:** fonti in `docs/ricerche/superfici-interni/README.md`. Scheda dalla PR 892.
- **Costo:** non misurato.
- **Fonte:** nostra.
- **Problema:** il solo disegno a nodi resta "disegnato" (corteccia a strisce, legni uniformi).
- **Come funziona:** si parte da scansioni di materiali veri (Poly Haven, CC0): il legno si ritaglia dentro le assi e si
  ricompone senza giunti, il colore si porta verso la tavola, i rilievi a mano del nodo si sommano alle normali.
- **Come si usa:** `tools/art/material_maker/photo_surfaces.py <cartella> --made <uscita di interior_surfaces.py>`.
- **Trappole:** una scansione di 1 m ripetuta si nota; scegliere da 2 m quando c'è. La forma vista di profilo (trefoli,
  intreccio, placche) va modellata: la superficie porta solo la grana.

### Terra che sfuma sui confini e cuori dei muretti
- **Che cosa fa:** toglie i tagli netti fra un terreno e l'altro e chiude le fessure dei muretti, su tutta la mappa.
- **Stato:** in prova. Nel porto, da far vedere a Valerio.
- **Dove sta:** `tools/blender/narrows_porto/zone/{fossi,passaggi,cuori,fondazioni,rovesci,prato_sopra,ciuffi_bordi,spiana_lama}.py`, `assets/art/environments/narrows_riva/orlo_terreno.gdshader` e `prato.gdshaderinc`, pezzi `lembo_passaggio_*`, `lembo_cuore_*`, `fondazione_*`, `lembo_mensola_*`, `lembo_spigolo_*`, `rovescio_*` e `prato_fosso_*` in `raccordi.glb`; ciuffi e sassi in `cava_piante.tres` e `schegge_spiaggia.tres`.
- **Costo:** 126 mila triangoli su tutta la mappa (11.005 i rovesci, 49.803 le fasce, 24.492 i cuori, 22.952 i conci di fondazione, 15.426 la roccia sotto, 2.558 fossi e spigolo) in riquadri da 16 e 32 m, file da 7 MB, nessuna texture nuova, nessuna ombra. Sul PC la PR 1082 costa fino a 4 fps sulla strada della cava (da 75 a 71), 0-2 altrove, e 4 MB; i rovesci non sono ancora misurati.
- **Fonte:** nostra
- **Immagine:** [schermo, prima e dopo](../../production/qa/evidence/narrows-porto/passaggi-terreno-2027-01-02.jpg)
- **Esito in breve:** confini sfumati su circa 2.470 m, fessure degli screen chiuse, parapetti che poggiano, sguardi sospetti da 1.434 a 382
- **Problema:** ogni terreno è un foglio a sé e finisce con un taglio dritto; fra le pietre dei muretti e sotto il primo corso si vedeva il cielo.
- **Come funziona:** una griglia di raggi dall'alto ogni 25 cm trova i confini. Sopra ci si stende una fascia di terra con lo stesso materiale del prato: dove è piena coincide col foglio sotto, ai lati sparisce a macchie. Ai piedi dei muri sale di pochi centimetri; sulla roccia più bassa avanza di un passo in più. Dentro ogni parapetto una lastra di pietra, nascosta dietro i conci, scende fino alla roccia.
- **Fondazioni:** dove sotto un parapetto la rupe rientra, un corso di conci (gli stessi del parapetto degli orti) poggia su una mensola di roccia che torna nella parete; dove davanti c'è terra, i conci scendono fino a terra. Sulla rampa della cava il muretto è diventato un muro che regge il terrapieno.
- **Fossi:** fra la strada della cava e la rupe c'era un taglio largo un metro e fondo venti. Lo colma una falda di terra che sale ai piedi della parete; una pelle di roccia copre lo spigolo a schegge.
- **Rovesci:** ogni foglio si vede da un lato solo. Dove il suo orlo resta scoperto, da dietro si vedono il cielo e qualche scheggia appesa: `rovesci.py` ripete lì lo stesso foglio girato, di roccia ([prima e dopo](../../production/qa/evidence/narrows-porto/ultimi-buchi-2027-01-02.jpg)).
- **Roccia sotto le strade:** in 31 punti della cava la roccia usciva dalla terra da meno di un millimetro a un centimetro e mezzo. `prato_sopra.py` la abbassa fino a 8 mm sotto; la terra non si muove.
- **Varchi:** dove una strada passa da un foglio all'altro (`VARCHI`) la ghiaia continua e l'erba resta ai lati, a lingue.
- **Come si usa:** dopo `raccordi.py`: `fossi.py CARTELLA`, di nuovo `harbour_surfaces.tscn`, poi `passaggi.py`, `cuori.py` e `fondazioni.py` con la stessa cartella, poi `rovesci.py` (dopo aver riesportato i fogli cambiati), infine `ciuffi_bordi.py`. `prato_sopra.py` va subito dopo `cava_rupe.py`. Alla fine si rifà la mappa dell'ombra del sole con `tools/pipelines/sun_shade/bake.py`, perché i pezzi di `raccordi.glb` sono fra le pareti che contano. Chi cambia una rupe lancia anche la prova delle piante a terra: spianare la piega al pozzo ne aveva lasciate tre in aria. `passaggi.py CARTELLA conta` dice quanti metri di confine ci sono. `spiana_lama.py` si rilancia dopo `cantina_rupe.py`.
- **Misurato:** 20 m di suolo contro suolo, 812 m contro muri e rupi, 1.636 m contro roccia in piano. Buchi da 846 punti di vista, 1,3 milioni di sguardi: sospetti da 1.434 a 382. I rimasti guardati sono tettoie aperte, cancelli e punti dove Wren non arriva. Fessure sottili: da 235 a 203 su 3,3 milioni, quasi tutte sotto i tetti. Dei gruppi sospetti di `vuoti.py` (402 il 2/1, con sguardi a caso) solo 72 attraversavano un foglio di spalle, 215 sguardi su 2,1 milioni; dopo i rovesci 52 gruppi e 175 sguardi, quasi tutti cigli d'erba visti da sotto contro il cielo.
- **Prove:** `test_soil_lies_where_two_grounds_meet`, `test_no_rock_comes_through_the_roads_of_the_quarry` e `test_no_gap_in_the_ground_shows_the_sea` in `tests/integration/levels/test_narrows_zone_finished.gd`.
- **Alleggerita (2/1/2027):** dove la fascia copre del tutto (il 53% della sua superficie, contando anche la grana) scrive prima la profondità, così il suolo sotto non si colora più: `depth_prepass_alpha`, come i [pini](piante.md#pini-sfumati-senza-colorare-il-nascosto). Chi indossa il materiale non deve fare ombra: con questa passata la farebbe.
  - **Misurato sul PC (2/1/2027, QHD, FSR 2 al 67%, 3 giri alternati, fps medi e 1% peggiore):** inizio della strada della cava 70,7 (62) → 71,7 (63), strada della cava 73,9 (62) → 74,5 (65); ogni giro del dopo batte quello del prima. Limite: solo mezzogiorno e solo in questi due punti. Su orti, piazzale e fondo della cava, misurati insieme al passo scartato qui sotto, non cambia niente.
  - **Scartato, non guadagna:** fermarsi dopo quattro letture su dieci dove la fascia è trasparente (il 21% della superficie). Differenze fra -0,4 e +0,2 fps, cioè rumore.
  - **Scartati dai conti:** fermarsi solo dove `COLOR.b` è sotto 0,1 (il 4% della superficie) e un pezzo opaco a parte per il centro (solo l'1% sta in triangoli pieni in tutti e tre gli angoli).
  - **Che cosa dice la misura:** si recupera solo circa 1 dei 4 fps persi con la PR 1082. Il resto può venire dagli altri pezzi della stessa PR (cuori, conci, roccia, ciuffi e sassi ai bordi): non misurato. Per saperlo si nasconde un gruppo alla volta sul PC.
  - **Immagine:** [prima e dopo](../../production/qa/evidence/narrows-porto/passaggi-leggeri-2027-01-02.jpg). Cloud, 960 × 600, otto viste nello stesso istante: cambia oltre 8 livelli su 255 al massimo lo 0,26% dei punti, dove due pieghe di terra si accavallano e ora vince la più vicina. Sul PC, senza FSR 2 e a scena ferma, cambia al massimo lo 0,1% dei punti (controllo: 0): strisce sottili sul bordo fra prato e ghiaia, non distinguibili a occhio.
- **Limiti:** la sabbia contro i muri e le aiuole non sono trattate. Dove la roccia sotto il bordo scende di oltre 20 cm il taglio si vede ancora.

### Geometria che si infittisce da vicino
- **Che cosa fa:** Aggiunge forma vera a suolo e scaglie solo quando si è vicini.
- **Stato:** in prova. Cinque prototipi, nessuno acceso nel gioco. Due vanno avanti (minuteria e scaglie), uno resta per pochi oggetti tondi (suddivisione), due sono fermi.
- **Dove sta:** `prototypes/geometria-fitta/` ([stato e difetti aperti](../../prototypes/geometria-fitta/STATO.md)), [ricerche](../ricerche/geometria-fitta/README.md), [limiti del motore](../tech/geometria-gpu-godot-4.7.md). Scheda dalla PR 760.
- **Costo:** Millisecondi **non misurati**.
- **Fonte:** adattata
- **Immagine:** [prima e dopo](../../prototypes/geometria-fitta/minuteria/gioco/prima-dopo.jpg)
- **Esito in breve:** suolo delle Pianure e pelle del Tarantasio cambiano a colpo d'occhio; costo non misurato
- **Problema:** da vicino il suolo è vuoto, la pelle delle creature è dipinta e i bordi dei modelli mostrano gli spigoli.
- **Come funziona ed esito nel cloud:** - **Minuteria:** cumuli di sassi, ghiaia, foglie, paglia e rametti veri, posati e scelti a ogni fotogramma dalla scheda grafica, senza comparse visibili. Provata nelle Pianure vere: si vede a colpo d'occhio su strada, cerchio di pietre e alberi, quasi niente in piazza ([prima e dopo](../../prototypes/geometria-fitta/minuteria/gioco/prima-dopo.jpg)). In QHD fino a 307 mila triangoli, 98 MB.
  - **Scaglie:** scaglie sovrapposte che crescono dalla pelle e seguono lo scheletro. Sul Tarantasio, in scena di prova, netto fino a 4 m ([confronto](../../prototypes/geometria-fitta/scaglie/confronto.jpg)): 231 mila triangoli a 3 m, circa 60 MB. Scartata per i tetti.
  - **Suddivisione:** arrotonda oggetti tondi con pochi triangoli (secchio, giara). Non serve a case e assi, da evitare sui personaggi. Ha difetti aperti con oggetti in movimento.
  - **Grappoli** (ferma): il dettaglio si sceglie pezzo per pezzo su modelli da 2 milioni di triangoli. Nessun guadagno visibile sui livelli di Godot; contando i vertici conviene solo entro circa 3 m.
  - **Vertici che scivolano** (ferma): cambio di dettaglio senza salti (al massimo 1 su 255), ma senza guadagno visibile.
- **Come si usa:** README di ogni cartella. Sul PC: `minuteria/gioco/prova_pc.tscn` dopo `porta.sh`.
- **Misurato:** solo cloud. Millisecondi **non misurati**.
- **Limiti:** Wren affonda fino allo stinco nei cumuli (manca la collisione) e l'erba li attraversa; fra 12 e 30 m sul Tarantasio ricompaiono le vecchie celle dipinte; non provati TAA, corsa a cavallo e suolo in rilievo acceso.

### Contatto col suolo per le rocce
- **Che cosa fa:** Fa passare gradualmente la base della roccia nel terreno.
- **Stato:** in prova.
- **Dove sta:** [prova](../ricerche/video-youtube/prove/roccia_al_suolo.md). Scheda dalla PR 838.
- **Costo:** nessuna memoria in più. Millisecondi non misurati.
- **Fonte:** adattata.
- **Come funziona:** Contatto col suolo per le rocce.
- **Esito:** La base passa nel terreno, senza memoria; visto su un masso di prova.

### Impronte su neve e fango
- **Che cosa fa:** Lascia le impronte dei passi su neve e fango.
- **Stato:** spenta. Il terreno del gioco non la legge ancora.
- **Dove sta:** `src/rendering/footprint_field.gd`, `.glsl`, `footprint_ground.gdshaderinc`; prova `tools/godot/footprint_shots.tscn`; [tech](../tech/tecniche-nuove-rendering-2026-12.md) §B. Scheda dalla PR 685.
- **Costo:** Memoria 5,2 MB. Millisecondi **non misurati**, stima sotto 0,2 ms.
- **Fonte:** adattata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/tecniche-rendering/impronte.jpg)
- **Esito in breve:** il terreno non le legge ancora
- **Problema:** neve e fango restano intatti dove si cammina, e una pista non si può seguire (I-128).
- **Come funziona:** ogni impronta sta in una lista con forma (stivale, zampa, zoccolo, solco), profondità ed età. Una mappa di 20 m attorno alla camera, 2 cm a punto, ridisegna solo i riquadri che cambiano. Tornando sul posto le impronte ci sono ancora, invecchiate.
- **Come si usa:** nodo `FootprintField`, poi `dress(materiale)`, `lit_by(sole)` e `stamp(...)` a ogni piede che tocca terra.
- **Misurato:** cloud: allontanandosi 60 m e tornando l'immagine è identica. Memoria 5,2 MB. Millisecondi **non misurati**, stima sotto 0,2 ms.
- **Limiti:** tracce deboli sulla neve a sole alto; svaniscono a circa 14 m davanti alla camera; non si salvano su disco; non ancora legate ai piedi animati; zoccolo e `follow()` mai guardati a schermo.

### Rilievo vero delle superfici
- **Che cosa fa:** Fa sporgere davvero sassi e selciato, anche nel profilo e sotto i piedi.
- **Stato:** spenta. Suolo pronto in `src/`, ma nessuna terra lo accende; mura, muretti a secco e fontana delle Pianure **in gioco**; edifici e tronchi solo prototipi.
- **Dove sta:** `src/rendering/ground_relief*`, `tools/relief/`, `prototypes/rilievo-vero/`; [ricerche](../ricerche/rilievo-superfici/README.md). Scheda dalla PR 730.
- **Costo:** 88 mila triangoli e 3,3 MB di memoria video per cinque strati (cloud). Millisecondi sul PC non misurati.
- **Fonte:** adattata.
- **Immagine:** [prima e dopo](../../production/qa/evidence/rilievo-suolo/prima-e-dopo.jpg)
- **Esito in breve:** cambia a colpo d'occhio; manca la misura sul PC
- **Problema:** terra, selciati, tetti e tronchi sono piatti con una normal map: niente spessore, niente contorno.
- **Come funziona:** un anello di triangoli fitti (1,6 cm ai piedi) segue Wren e si sposta con l'altezza delle texture del suolo; il dettaglio più fine lo trova una ricerca corta nel pixel; orizzonti precalcolati dicono dove il rilievo si fa ombra da solo. Il terreno liscio si apre sotto l'anello con un foro quadrato. Pezzi nuovi: mesh scolpite dalla mappa di altezza. Muri già fatti: ogni pietra ritagliata a tagli piani e UV ricotte ([prova](../../prototypes/rilievo-vero/rocce/README.md)), a pari triangoli.
- **Come si usa:** `tools/relief/bake_ground_relief.py` cuoce orizzonti e altezze di una terra; poi `GroundRelief.apply(terreno, sole, strati)` dopo `paint_storybook`, `follow(posizione)` a ogni fotogramma, `lift_at(punto)` per gli oggetti posati. I piedi si adattano da soli: `FootPlanter` (Wren) e `CreatureFooting` (creature) chiedono la quota a `DrawnGround`, che risponde solo se il raggio ha toccato quel terreno. Un `FootprintField` deve vestire anche `material()`. Vuole altezze vere nell'alfa del colore (1 = sporgente): la luminanza del dipinto non basta. Lastre e selciati senza rotazione anti-ripetizione, altrimenti le pietre si tagliano.
- **Misurato:** cloud: selciato, strada e greto delle Pianure cambiano a colpo d'occhio ([prima e dopo](../../production/qa/evidence/rilievo-suolo/prima-e-dopo.jpg)); 88 mila triangoli; 3,3 MB di memoria video per cinque strati; `lift_at` 0,002-0,015 ms (prima 0,03-0,04 sulla stessa macchina) e combacia con la forma disegnata. Piedi di Wren con le clip vere: punti sepolti da 0,5-2,4 a 0,1-1,1 cm (95° percentile), 0,01-0,05 ms in più per tick. Millisecondi sul PC **non misurati**: la prova è pronta in `tools/godot/ground_relief_bench.gd`. La prima versione era stimata 3-5 ms in QHD; questa sceglie le texture prima di leggerle e non rifà i conti del terreno.
- **Limiti:** sui pendii ripidi si spegne da solo; erba, abitanti e fisica stanno ancora sul suolo liscio (fino a 10 cm nei solchi); Wren è [provato nel gioco](../../production/qa/evidence/rilievo-suolo/piedi-di-wren.jpg), fra le creature solo Tarantasio e solo coi numeri. Oltre i 30 m manca la seconda scala delle texture; si fondono due strati per punto, non di più. Quando l'anello si sposta di 10 cm a telecamera ferma cambia lo 0,3% dei pixel del selciato, lo 0,03% in modo netto: punti isolati sul bordo delle pietre. In corsa i tremolii sono 0,29-0,33% dei punti contro 0,25-0,28% del suolo di oggi, dall'alto 0,19 contro 0,10. Muri ritagliati: bene mura, muretti a secco e fontana ([nel gioco](../../production/qa/evidence/rilievo-suolo/muri-prima-e-dopo.jpg)); i muri di sostegno perdono carattere e vanno lasciati. Mura, muretti a secco e fontana delle Pianure sono già in gioco così.
- **Scartati per strada:** mappe di coni (12-16% di letture in più), tessellazione di Terrain3D (arrotonda i sassi, più triangoli), ritaglio del contorno sui tronchi del gioco (scopre il guscio dell'inchiostro).
- **Strati definitivi delle Pianure:** cotti con `tools/relief/lands/hollow_plains.json` in `assets/art/environments/ground/hollow_plains/hollow_plains_relief.tres` (4,0 MB di memoria video per sei strati). Profondità scelte a schermo: paglia 5 cm, sentiero 4, ghiaia 7, solchi 12, selciato 5,5, argilla 7 ([prima e dopo](../../production/qa/evidence/rilievo-suolo/strati-definitivi-prima-e-dopo.jpg)). Sui pendii il rilievo arriva fin dove la terra smette di prendere le texture dall'alto (`side_view`: 44 gradi nelle Pianure, 33 altrove).
- **Provato: Coni, tessellazione e ritaglio dei bordi:** scartata. più letture, sassi arrotondati, contorno scoperto.

### Pennellate ancorate in lontananza
- **Che cosa fa:** Aggiungeva pennellate sopra l'immagine per rompere le masse lontane.
- **Stato:** scartata.
- **Dove sta:** codice tolto; si ritrova nella storia della PR 723.
- **Costo:** non misurato.
- **Fonte:** inventata.
- **Esito in breve:** Valerio: non basta pennellare, serve tridimensionalità
- **Perché si era provata:** erba, chiome e suolo lontani sono masse uniformi.
- **Come funzionava:** un passaggio del Compositor aggiungeva a schermo masse di ciuffi ancorate alle superfici.
- **Perché no:** Valerio (25/12/2026): non basta «pennellare qui e là», servono tecniche che aggiungano dettaglio e tridimensionalità. Niente filtri o decorazioni sopra l'immagine.

### Sfaccettature nella normale
- **Che cosa fa:** Spezzava la luce sulle superfici come colpi di pennello.
- **Stato:** scartata.
- **Dove sta:** [prova](../ricerche/video-youtube/README.md#prove). Scheda dalla PR 838.
- **Costo:** non misurato.
- **Fonte:** adattata.
- **Come funziona:** Sfaccettature nella normale (pennellate).
- **Esito:** Sembra una mimetica.

### Filtro Kuwahara sulle texture
- **Che cosa fa:** Semplificava le immagini dei materiali come un dipinto.
- **Stato:** scartata.
- **Dove sta:** [prova](../ricerche/video-youtube/README.md#prove). Scheda dalla PR 838.
- **Costo:** non misurato.
- **Fonte:** trovata.
- **Come funziona:** Filtro Kuwahara sulle texture.
- **Esito:** Quasi invisibile sui materiali della libreria.

### Filo chiaro dipinto sugli spigoli
- **Che cosa fa:** Schiariva gli spigoli per farli leggere meglio.
- **Stato:** scartata. Messa da parte.
- **Dove sta:** [prova](../ricerche/video-youtube/README.md#la-prova-fatta-filo-chiaro-sugli-spigoli). Scheda dalla PR 832.
- **Costo:** non misurato.
- **Fonte:** adattata.
- **Come funziona:** Filo chiaro dipinto sugli spigoli.
- **Esito:** Si vede poco: la libreria dipinge già cavità e creste.
