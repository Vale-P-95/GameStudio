# Grafica, prestazioni e bug

Stato al 25/12/2026, ore 16 (Italia). Le PR in corso cambiano in fretta: prima di riprendere controlla la PR su GitHub.

## Stato
- **Passaggi morbidi nel porto (2/1/2027, PR 1124, non ancora unita):** edifici, rocce, pini, alghe e ciuffi sfumano fra modello vicino e
  lontano invece di cambiare di colpo ([scheda](../tecniche/fluidita.md)). Gli scatti nella pineta scendono di dieci volte.
  Sul PC (QHD, FSR 2 al 67%) la pineta perde 3-4 fps e case-veleria circa mezzo: 68,3 → 64,5 di giorno, 63,1 → 60,1 al tramonto (f7e9a7111).
  Nel cloud, camminando, i pini a metà cambio facevano due volte la stessa ombra: tolta, i triangoli d'ombra in più scendono da 8% a 2%.
  **Da rimisurare sul PC prima di unire**, soglia meno di 1 fps; se non basta, la pineta resta fuori dai passaggi morbidi.
  I due fermi da 130 ms sono spariti, confermato sul PC; le distanze di pini, erba e rocce lontane si rivedono dopo la PR 1068.
- **Foglie più leggere (2/1/2027, PR 1121, misurate, non ancora nel gioco):** tre modifiche separate: [vento calcolato nel mondo](../TECNICHE.md#vento-delle-foglie-calcolato-nel-mondo), [foglie lette meno fini con FSR 2](../TECNICHE.md#foglie-lette-meno-fini-con-fsr-2) e [foglie senza rilievo dal secondo livello](../TECNICHE.md#foglie-senza-rilievo-dal-secondo-livello). Misurate sul PC tutte insieme (a5ff1a1df, QHD, FSR 2 al 67%, fps medi e 1% peggiore): di giorno promontorio 57,4 (53) → 59,5 (52), rupe A 68,5 (59) → 71,3 (61), pineta 57,2 (53) → 60,1 (56); al tramonto promontorio 51,2 (48) → 53,4 (49), rupe A 61,7 (56) → 64,5 (57), pineta 52,9 (48) → 55,2 (44). **Deroga:** vento (fino a 0,21 ms) e rilievo (fino a 0,298 ms) restano anche sotto la soglia di 0,3 ms, perché l'immagine quasi non cambia e il guadagno c'è. La lettura meno fine (fino a 0,58 ms, da sola 0,2-1,5 fps, nitidezza -1,3-2%) resta per scelta di Valerio (D-150). I millisecondi sono della sola scheda video: tutte insieme 0,59-0,98, che sul fotogramma intero sono 0,57-0,84. **Limite:** un solo avvio, e l'1% peggiore in pineta al tramonto è sceso da 48 a 44: si ripete con almeno tre avvii.
- **Ricerca di tecniche, terzo giro (2/1/2027):** cinque proposte, nessuna ancora provata ([ricerca](../ricerche/alleggerimento/tecniche-nuove-giro-3-2027-01-02.md)). Le prove di tutti i giri, con ordine e soglie, sono nella [scaletta](../ricerche/alleggerimento/scaletta-prove.md).
- **Lavori del 2/1/2027 ancora aperti (non sono nel gioco):** sfumatura del terreno (PR 1100). I numeri sono nelle rispettive PR; prima di riprendere controlla il loro stato.
- **Piante basse della riva (2/1/2027, PR 1089, nel gioco):** vento con l'orologio del mare e fili d'erba con meno tratti ([scheda](../TECNICHE.md#fili-derba-con-meno-tratti)). Misurato sul PC (c63ca5bdb, QHD, FSR 2 al 67%, mediana di tre giri, fps medi e 1% peggiore) con anche i ciuffi dettagliati solo fino a 5 m: promontorio 45,8 (42) → 50,1 (46) di giorno e 42,2 (39) → 46,2 (43) al tramonto, rupe A 54,8 (51) → 60,4 (57) e 50,4 (47) → 55,6 (51), pineta invariata. Il cambio a 5 m da solo vale 0,9-1,6 fps, ma fra 5 e 8 m i ciuffi hanno foglie visibilmente più larghe: Valerio ha scelto di restare a 8 m (D-137). **Manca:** la misura esatta senza i 5 m e la prova insieme all'occlusione leggera (PR 1093). La festuca costa ancora 8-9 fps.
- **Occlusione ambientale del porto (2/1/2027, PR 1093):** la versione leggera dà sul PC da 4,9 a 8,1 fps medi in più, insieme agli alleggerimenti della PR 1069 ([scheda](../TECNICHE.md#occlusione-letta-dalla-profondità)). Approvata da Valerio (D-134). Misura su c10c59c44, QHD, FSR 2 al 67%:

  | Vista, fps medi (1% peggiore) | Motore | Leggera |
  | --- | --- | --- |
  | Promontorio, mezzogiorno | 45,9 (43) | 52,1 (48) |
  | Promontorio, tramonto | 41,8 (39) | 46,7 (43) |
  | Pineta, mezzogiorno | 47,6 (44) | 55,7 (51) |
  | Pineta, tramonto | 44,5 (42) | 51,1 (48) |

- **Memoria video del porto, passi 2 e 5 (2/1/2027, PR 1065):** misurata sul PC (371588ab6 → 6a7468642, FSR 2 al 67%): fps invariati in 15 viste in QHD e Full HD; memoria del gioco 148 MB in meno (QHD da 3751 a 3603 MB, Full HD da 3570 a 3422). Il conto di immagini e modelli sta a 2756 MB su un tetto di 3300 ([come funziona](../tech/memoria-texture.md)).
- **Fiori della scogliera (PR 1073) e passaggi fra i terreni (PR 1082):** misure sul PC in [Narrows](narrows.md).
- **Finte stanze dietro le finestre, nel gioco (2/1/2027, PR 1102):** lontano da casa dei pescatori e locanda si vedono le loro fotografie, con profondità e luce giuste; fino a 87 MB in meno contati dai file, 63 in media dai 16 luoghi del porto, in più rispetto alle superfici da vicino ([scheda](../TECNICHE.md#stanza-finta-dietro-le-finestre)). I 128 MB in più al ritorno alla locanda sono un buffer di passaggio di Godot ([errore](../errori/E-270102-memoria-del-gioco-che-cresce.md)); che non occupa la scheda; tolta l'attesa del disco che dava lo scatto saltando alla locanda, e dopo un salto lo schermo resta coperto finché la stanza è vera. Sul PC circa 250 MB in meno sulla scheda alla spiaggia, zero alla locanda. Approvate da Valerio (D-139): correndo la stanza diventa vera oltre i 18 m e il cambio non si nota.
- **Superfici delle stanze solo da vicino (2/1/2027, entrata con la PR 1102):** misurata sul PC in QHD: 168 MB in meno solo alla rupe A, massimo della scheda e fps medi invariati, 1% peggiore in loggia da 63 a 55. Nessun doppio caricamento trovato ([scheda](../TECNICHE.md#texture-intere-solo-da-vicino)).
- **Promontorio e pineta alleggeriti (2/1/2027, PR 1069):** ombre dell'erba con la forma del livello lontano, stanze oltre 25 m fuori dall'ombra del sole, pini a bordo netto con FSR 2, vento spento sul livello più lontano. Misurato sul PC (3728e6d001, QHD, FSR 2 al 67%, mediana di tre giri, fps medi e 1% peggiore):

  | Vista | Prima | Dopo |
  | --- | --- | --- |
  | Promontorio, mezzogiorno | 41,0 (39) | 45,2 (42) |
  | Promontorio, tramonto | 37,8 (36) | 41,4 (39) |
  | Pineta, mezzogiorno | 41,4 (39) | 48,0 (45) |
  | Pineta, tramonto | 38,2 (36) | 44,5 (42) |

  I valori "dopo" comprendono anche i livelli lontani delle rocce, poi tolti perché dentro il rumore (0,0-0,4 fps). I 60 fps non sono raggiunti. Togliendo del tutto una voce: le piante basse della riva valgono 18-19 fps al promontorio, i pini 8-10 in pineta, gli altri alberi fino a 0,5. **Prossimo passo:** alleggerire le piante basse della riva; i pini da sostituire li sceglie Valerio. Immagini prima e dopo guardate solo nel cloud.
- **Nove pini da sostituire, prova (2/1/2027, da misurare e da approvare):** via i pini 2, 5, 7, 9, 11, 13, 16, 17 e 18 della pianta, al loro posto cinque corbezzoli, un leccio e un Hawserwood, con chiome staccate di almeno 0,5 m e tronchi ad almeno 3,5 m dal ciglio. **Il gioco non li usa:** posti in `semina_alberi.py prova`, file in `tools/godot/nove_pini/`, viste con `nine_pines_shots.tscn`, misura con `tools/misure/misure_nove_pini.json` (promontorio e pineta, mezzogiorno e tramonto). I triangoli restano quasi uguali (pineta 9,96 milioni oggi, 10,04 con il cambio, ombre comprese): un guadagno può venire solo dagli aghi sovrapposti, e lo dice la misura sul PC. [Viste prima e dopo](../../production/qa/evidence/narrows-porto/nove-pini-prima-dopo-2027-01-02.jpg). Decide Valerio.
- **Memoria del porto, passo 1 del piano degli fps (1/1/2027, D-128):** con il Wren realistico non si caricano più il vecchio corpo, le armi vecchie e gli oggetti rapidi, circa 1 GB secondo la lente ([scheda](../TECNICHE.md#modelli-letti-dal-disco-solo-quando-si-vedono)). Immagine e suoni restano gli stessi. Misurato sul PC (29e5b2c68 e 87f3a5c3e, mezzogiorno, FSR 2 al 67%, 3 giri alternati, valore centrale). Fps medi e, fra parentesi, 1% peggiore:

  | Scheda e memoria | Rupe A | Rupe B | Porta | Banchina |
  | --- | --- | --- | --- | --- |
  | QHD, prima | 50 (46) | 65 (58) | 73 (63) | 70 (61) |
  | QHD, dopo | 50 (46) | 65 (59) | 73 (64) | 70 (62) |
  | QHD con 768 MB occupati, prima | 21 (13) | 25 (21) | 25 (16) | 25 (21) |
  | QHD con 768 MB occupati, dopo | 49 (45) | 64 (57) | 71 (62) | 69 (60) |
  | Full HD, prima | 69 (61) | 94 (78) | 106 (87) | 100 (82) |
  | Full HD, dopo | 69 (61) | 93 (80) | 106 (89) | 99 (83) |
  | Full HD con 768 MB occupati, prima | 65 (57) | 85 (71) | 93 (77) | 89 (75) |
  | Full HD con 768 MB occupati, dopo | 68 (61) | 91 (78) | 103 (86) | 98 (83) |

  Il passo 1 evita il crollo quando la memoria si riempie; a memoria libera gli fps non cambiano. Memoria del gioco in QHD da 4.822 a 3.734 MB; massimo della scheda da 5.543 a 4.386 MB in QHD e da 5.338 a 4.354 in Full HD. In QHD la rupe A resta a 50 fps e l'1% peggiore è sotto i 60 anche alla rupe B: lì servono gli altri passi del piano.
- **Porto di oggi, misure dell'1/1/2027** (commit f5dcc663f, FSR 2 al 67%, camminata su 31 percorsi, giorno e tramonto):

  | Camminando | QHD | Full HD |
  | --- | --- | --- |
  | Media | 30-32 fps | 86-95 fps |
  | 1% peggiore | 26-27 fps | 66-71 fps |
  | Memoria video del gioco | 4,7-4,8 GB | 4,5-4,6 GB |

  Il traguardo dei 60 fps (D-086) non è raggiunto in QHD. La scheda arriva a 5,8 GB su 6: la memoria video è la causa più probabile, non ancora dimostrata. Nella camminata il registro ripeteva migliaia di volte `Parameter "uniform_set" is null`: veniva dal banco di misura, non dal gioco ([errore](../errori/E-270102-il-banco-di-misura-accende.md)). Dettagli nel [registro delle misure](../misure/REGISTRO.md).
- **Ombre al tramonto (2/1/2027, passo 4 del [piano](../ricerche/alleggerimento/piano-2027-01-01.md)):** alla porta il peso era l'ombra del sole, basso dietro la rupe, più che le lanterne. Ora il sole non ridisegna ciò che è già al buio, le sagome delle stanze sono divise in parti e Wren fa ombra leggera anche fuori: 22,5 → 12,7 milioni di triangoli d'ombra, stessa immagine ([scheda](../TECNICHE.md#il-sole-basso-non-ridisegna-ciò-che-è-già-al-buio)). Sul PC (GTX 1660 Super, FSR 2 al 67%) la porta al tramonto passa da 46 a 53 fps in QHD e da 62 a 75 in Full HD, la banchina da 56 a 60 e da 77 a 85; la rupe resta uguale. Immagine uguale in 72 punti. Unita con la PR 1068; in QHD la porta al tramonto resta sotto i 60. Secondo passo: un elenco oggetto per oggetto toglie dall'ombra del sole altri 2,3 milioni di triangoli su 6,2, con la stessa immagine in 72 punti (PR 1098). Sul PC la porta al tramonto passa da 54 a 56 fps in QHD (1% peggiore da 47 a 51) e da 76 a 80 in Full HD; banchina, rupe e mezzogiorno restano quasi uguali. In QHD mancano ancora 4 fps ai 60. **Ombre fuori dalla vista: calcolate e non fatte** (2/1/2027). Alla porta valgono circa 1 fps in QHD (al massimo 2), alla rupe A meno di 1: lì il sole disegna in tutto 1,4 milioni di triangoli e il peso sta altrove ([conti](../TECNICHE.md#il-sole-basso-non-ridisegna-ciò-che-è-già-al-buio)). **Prossimo passo:** per la rupe A piante basse (PR 1089) e occlusione (PR 1093), poi rimisurare rupe A e porta al tramonto.
- **Porto di The Narrows, misure del 29/12** (GTX 1660 Super, porto intero, quattro viste di giorno e al tramonto; scene in parte diverse, confronto indicativo):

  | Giro | QHD | Full HD |
  | --- | --- | --- |
  | Notte | 26-55 fps | 39-85 fps |
  | Mattina | 28-60 fps | 41-90 fps |
  | Pomeriggio | 33-67 fps | 48-99 fps |
  | Sera, con FSR 2 al 67% | 48-88 fps | 67-129 fps |

  Con FSR 2 al 67% (D-096) tutte le viste in Full HD e 5 su 8 in QHD stanno sopra i 60. Restano sopra i 16,7 ms (D-086) la rupe A, 18,2 di giorno e 20,7 al tramonto, e la porta al tramonto, 18,7. A risoluzione piena la rupe al tramonto è a 29,5. Alleggeriti a parità di immagine pini, piante basse, sabbia, schiuma e bagnato; ombre meno morbide solo di giorno (D-092). Scartate le sagome d'ombra semplici. **Prossimo passo:** pulizia del PC, poi lo stesso giro con `tools/misure/misure_confronto.json` (la temperatura della CPU è rimandata); guardare FSR 2 nelle altre terre. Tutte le prove, con classifica e confronti, nel [registro delle misure](../misure/REGISTRO.md); il piano con gli esiti è [qui](../ricerche/alleggerimento/piano-2026-12-29.md).
- **Setaccio degli sprechi nel porto (2/1/2027):** [elenco per guadagno](../ricerche/alleggerimento/setaccio-2027-01-02.md). Tolte le copie per le ombre che il motore non usa: 33 MB, stessa immagine ([scheda](../TECNICHE.md#copie-per-le-ombre-che-nessuno-legge)). Riaccesi sulla mappa intera i muri che nascondono: circa un quinto di oggetti disegnati in meno; escluse 23 sagome troppo grandi, in QHD a mezzogiorno banchina da 69 a 72 fps, porta da 72 a 75, fondo della cava da 58 a 59, nessuna vista peggiora; memoria del gioco 30 MB in meno ([scheda](../TECNICHE.md#muri-che-nascondono-nel-porto)). Lo spreco più grande rimasto sono gli interni, circa 590 MB caricati anche quando Wren è fuori. [Quarto giro](../ricerche/alleggerimento/setaccio-quarto-giro-2027-01-02.md): tolte 50 espressioni mai usate dal viso di Wren, 41 MB in meno sul PC con la stessa immagine; immagini di spada e fodero dimezzate con il sì di Valerio (D-140), 96 MB in meno sul PC; il velo d'acqua tolto da 140 pezzi asciutti non dava guadagno ed è rimasto com'era. **Prossimo passo:** provare un altro ordine per le sagome che nascondono.
- **Superfici con volume nelle sette terre (26/12):** atlanti degli edifici con altezza vera, rupi, massi e dieci terreni rifatti ([tecnica](../TECNICHE.md#atlante-con-volume-e-rocce-della-libreria)). Millisecondi in QHD da misurare sul PC.
- Nuvole e sfondi lontani cotti con la luce in tutte le terre (26/12): meno conti nello shader del cielo, circa 11 MB in più per terra, 69 in meno a Eight Vales. Millisecondi in QHD da misurare sul PC.
- Acqua di tutte le terre rifatta nell'aspetto (26/12): rive ferme e bagnate, fondali visibili, riflessi veri ([scheda](../TECNICHE.md#riva-ferma-e-acqua-limpida)). Costo in QHD da misurare. Dopo viene il movimento: onde nelle altre terre, scie, spruzzi, nuoto di Wren.
- Grafica automatica per ogni PC, controllo di memoria video, collaudatore automatico, libreria di 99 materiali.
- Ombre lunghe, ciuffi, chiome come volumi, luce nelle foglie, acqua e meteo vivi: fatti e SPENTI o in prototipo.
- In corso: aria con volume (732), rilievo vero, texture caricate quando servono.
- Case, rocce, oggetti e persone cambiano modello in dissolvenza, e nessun gruppo cambia più a pochi passi da Wren ([scheda](../TECNICHE.md#cambio-in-dissolvenza-fra-modello-vicino-e-lontano), PR 794). Misurato sul PC: nessun costo apprezzabile.
- Tutte le vernici di una terra si preparano durante il caricamento ([scheda](../TECNICHE.md#vernici-di-una-terra-preparate-in-caricamento)); nei momenti della trama la luce scivola in 5 secondi ([scheda](../TECNICHE.md#luce-che-scivola-nei-momenti-della-trama)); le case tengono il modello ricco fino a 29-34 m (7-14% di triangoli in più a Narrows); gli oggetti semplici fanno di nuovo ombra. Millisecondi da misurare sul PC.
- Geometria da vicino: sassi e foglie veri nelle Pianure, scaglie del Tarantasio. Prototipi pronti, fermi in attesa della misura in QHD ([stato](../../prototypes/geometria-fitta/STATO.md)).
- Tavolozza per terra, luce d'ombra dal cielo e sfumature senza bande: accese in cinque terre, costo in QHD da misurare (si confronta con `--no-land-grade`).
- Chiome e foglie più piene e dettagliate da vicino: 53 piante e 6 pezzi dei villaggi nelle sette terre; +5,6 MB di texture ([scheda](../TECNICHE.md#chiome-a-rametti-dal-bordo-ritagliato), 26/12). Millisecondi da misurare sul PC.
- **Lanterne che ridisegnavano sempre (2/1/2027):** i 4 milioni di triangoli in più alla banchina al tramonto venivano dalle felci della PR 1073: mosse dal vento vicino alle lanterne, facevano rifare l'ombra di muri e stanze a ogni fotogramma. Con una sagoma ferma, sul PC in QHD al tramonto: porta da 53 a 55 fps, banchina da 63 a 64; in Full HD da 76 a 78 e da 90 a 94 ([scheda](../TECNICHE.md#piante-ferme-nellombra-delle-lanterne)). Approvata da Valerio (D-133). **Prossimo passo:** l'ombra del sole alla porta, 8,7 milioni su 9,8: la secca della nave, a 70 m, ne fa 1,2.
- Ombre del sole morbide e ferme: il sole gira a ogni fotogramma con la griglia delle ombre agganciata (`SteadySun`), la penombra sfuma tra i due toni finiti. Accese in tutte le terre, costo in QHD sul PC nullo (27/12, Stillmere vista peggiore, 6 giri alternati: 18,40 → 18,30 ms, scheda video 17,92 → 17,84, memoria video uguale a 4284 MB) ([tecnica](../TECNICHE.md#ombre-morbide-che-non-tremano)).
- **Terzo giro in cerca di sprechi (2/1/2027):** il porto non prepara più il laccio delle Hollow Plains (circa 26 MB) e la luce del lampo è accesa solo durante il lampo; tutto ciò che è stato guardato è nella [pagina del giro](../ricerche/alleggerimento/setaccio-terzo-giro-2027-01-02.md). Ridotte anche le immagini di 13 materiali, 281 MB in meno contati all'importazione (D-135). Da misurare sul PC.
- **Ruvidità e occlusione in formato leggero (2/1/2027):** sedici immagini del porto pesano la metà, da 17 MB in meno lontano dalle case a 73 con tutte le stanze vicine (calcolati). Sul PC in QHD 50 MB in meno alla spiaggia e 73 davanti alla locanda, stessi fps, riflessi uguali a occhio ([scheda](../tecniche/fluidita.md#ruvidità-e-occlusione-in-formato-leggero)).

## Decisioni e perché
- **Traguardo di progetto (Valerio, 28/12/2026, D-086):** 60 fotogrammi al secondo stabili a 2560 × 1440, cioè 16,7 ms anche nei punti peggiori, sulla GTX 1660 Super con la grafica voluta; memoria video sotto il tetto con Wren e armi in scena.
- Jolt attivo; Terrain3D resta alla 1.1.0 (D-054).
- Niente filtro carta (D-050).

## PR
- Unite: 297, 536, 650, 666, 696, 726, 728, 733, 741.
- Aperte: 251, 523, 732, 759.

## Problemi aperti
- Edera, muschio ed erbe che comparivano avvicinandosi a muri e case (E-200): i modelli lontani di tutti i pezzi delle sette terre si ricavano ora da quello vicino ([scheda](../TECNICHE.md#modello-leggero-ricavato-da-quello-ricco)) e un controllo li confronta su ogni PR. Sottobosco, salvia, stipa e grano ora tengono tutti i fili anche da lontano. Restano le chiome degli alberi grandi (lavoro sulle piante) e il bambù fitto, che si notano ancora un poco.
- Molte tecniche non sono mai state misurate in millisecondi sul PC.
- PR 523 (mipmap) e 251 (skill) aperte da giorni.
- Collaudatore automatico (PR 666): l'uso automatico sul PC non è attivo.
- Difetti di posizionamento ancora aperti (ambienti/oggetti-sospesi nella cartella condivisa).

## Prossimo passo
- **Porto, 1/1/2027:** in QHD gli fps sono crollati (27-36 camminando), quasi certamente per la memoria video piena. Passi da 1 a 5 approvati (D-128), si parte dal vecchio Wren: [piano del 1/1/2027](../ricerche/alleggerimento/piano-2027-01-01.md).

- **Da provare, 2/1/2027:** cinque tecniche nuove in ordine, nessuna ancora misurata, con l'esito delle sette di prima: [secondo giro](../ricerche/alleggerimento/tecniche-nuove-giro-2-2027-01-02.md). Prima: ombre con metà letture e stesso bordo.
- **Sette tecniche nuove, esito al 2/1/2027:** la 2 (niente vento oltre 26 m) e la 3 (pini a ritaglio netto con FSR 2) sono nel gioco con la PR 1069; la 4 (lanterna e piante) è approvata e aspetta l'unione (PR 1095); la 1 (Direct3D 12) è in coda sul PC; la 5, la 6 e la 7 non sono provate: [altre tecniche degli studi](../ricerche/alleggerimento/tecniche-nuove-2027-01-02.md).

Un giro unico di misure sul PC, poi decidere quali tecniche accendere.

## Dove leggere
- [tecniche](../TECNICHE.md)
- [errori](../ERRORI.md)
- [misure](../tech/misure-prestazioni.md)
- [registro delle misure](../misure/REGISTRO.md)
- [memoria texture](../tech/memoria-texture.md)
