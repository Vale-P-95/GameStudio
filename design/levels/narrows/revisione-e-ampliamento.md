# Porto di The Narrows: revisione della mappa e ampliamento a passi

Proposta del 29/12/2026. **Valerio ha scelto il 29/12 di partire dalla revisione in grigio** (passo 0); molo, saline e ciglio si decidono dopo averla provata. Pagina con le piante: https://claude.ai/artifact/RUrSFEv6ThrDKew5XgJ5YD. Base: D-079 e [costruire-le-zone.md](costruire-le-zone.md). Fonti: [ricerca](../../../docs/ricerche/revisione-mappa-porto/README.md).

Misure prese dal modello grigio del 28/12 (`zone_grigio.json`, `porto_grigio.json`). Coordinate di gioco: x verso est, z verso sud, y in alto. Percorsi non provati camminando, millisecondi non misurati.

## Stato del grigio (29/12/2026)

Il passo 0 è costruito in grigio: `tools/blender/narrows_porto/zone/revisione.py`, chiamato da `zone.py`, scrive in `zone_grigio.json`. Il porto finito e `porto_grigio.json` non cambiano. Scena: `src/levels/narrows_porto/zone/narrows_zone.tscn`. In giallo le pareti che si scalano.

Wren completa da sola i 10 percorsi con salti e arrampicate (`test_every_climb_and_jump_of_the_review`), con le mosse che il gioco ha già. [Immagini](../../../production/qa/evidence/narrows-porto/revisione-grigio-2026-12-29.jpg). Le immagini mostrano ancora la via dei tetti e la torre di prima. Per filmarli: `zone_tour.tscn -- film=CARTELLA part=review grey=1`.

Cambi rispetto alla pianta approvata, nati costruendo:
- **Tetti, tolti (Valerio, 29/12, dopo il video):** in questo scenario non ci si cammina. Con il salto ci si arrivava comunque da veleria, terrazza delle reti, scale e altopiano, anche sopra i parapetti chiusi: otto barriere invisibili (`argini`) fermano Wren e non la telecamera, e `test_nobody_gets_on_a_roof` prova 16 punti. Nel modello finito al loro posto serve qualcosa di visibile: rete stesa, graticcio, muro più alto. Lo stesso passaggio resta aperto nella scena del solo porto (`narrows_porto.tscn`), che qui non si tocca.
- **Mosse dei tetti a terra:** scavalco e salto sono sulla cengia, la capriola nella caduta di 4 m dalla strada agli orti. Discesa rapida dal cortile alla cantina: la scaletta accanto al montacarichi, fatta il 29/12, con la botola che si apre da sotto.
- **Vedetta:** il suo tetto piano con parapetto resta, perché è un posto di guardia con la sua scala.
- **Torre, misure riviste (Valerio, 29/12):** tabella qui sotto. **Dal 29/12 niente pioli:** Valerio ha scelto una scala di pietra che gira intorno al fusto (60 gradini, larga 1,15 m, corda e tratto rovinato) e la calce consumata su pietra scura.
- **Cengia:** masso e varco sono sul percorso obbligato per la cantina. Chi cade in acqua torna sull'ultimo punto asciutto.
- **Barca sotto la gru:** ha la stiva aperta, con il fondo a 0,5 m, per ricevere la cesta.

### Misure della torre

| Misura | Prima | Ora | Tavola approvata | Perché |
| --- | --- | --- | --- | --- |
| Altezza dal mare alla cima | 17,5 m | 22,7 m | circa 22,7 m | La tavola; resta sotto il piano della locanda (+23) |
| Quota della galleria | +14 | +17,5 | circa +17,9 | Stesso livello della veleria (+17) |
| Larghezza alla base | 5,8 m | 6,8 m | circa 6,2 m | Regge la galleria larga |
| Larghezza in galleria | 4,4 m | 6,8 m | circa 5,2 m | Passaggio per Wren; sporge di 0,6 m su mensole |
| Passaggio intorno al fuoco | circa 1,3 m | 2,6 m | | Regola dei 2 m |
| Altezza sotto il tetto | 2,0 m | 3,3 m | circa 2,4 m | La telecamera sta a 3-3,2 m da Wren |
| Salita alla galleria | pioli, 8,4 m | scala a giro, 11,9 m | scala interna | si fa a piedi |

Le misure della tavola sono lette dall'immagine sulla sagoma dell'uomo (1,75 m). [Prima e dopo](../../../production/qa/evidence/narrows-porto/torre-grigia-prima-dopo-2026-12-29.jpg). La torre finita (`torre_luce.glb`) ha ancora le misure vecchie: nella scena delle zone è nascosta, il modello nuovo è il primo della lista qui sotto. **Torre e percorsi confermati da Valerio il 29/12.**

Restano fuori: interno della veleria, portone (con le saline).

## Ordine dei modelli finiti

Proposta del 29/12/2026, dopo la conferma del grigio. Prima ciò che sta sul percorso obbligato o ha già una tavola approvata.

| Passo | Cosa | Tavola | Mossa di Wren che serve |
| --- | --- | --- | --- |
| 1 | Torre nuova con scala a giro, ripiano e galleria: **fatta il 29/12**, da misurare sul PC | tavola 1, c'è; scala a giro, calce e mensole sono aggiunte | nessuna, si sale a piedi |
| 2 | Cengia: masso, varco, scala di corda, anelli d'ormeggio, muro e pavimento della terrazza: **fatta il 29/12**, da misurare sul PC | tavole 7 e 8, per roccia e attrezzi | Scavalco, scala, arrampicata |
| 3 | Reti, graticci e muri al posto delle otto barriere dei tetti; parapetti mancanti; sbarre alle porte chiuse; scale alte in pietra: **fatte il 29/12**, da misurare sul PC | tavola 2-5 | |
| 4 | Barca sotto la gru e barca a remi sulle guide | tavola 7 | **Finite il 29/12** |
| 5 | Orti, rastrelliere, parete dell'altopiano: **fatti il 29/12**, da misurare sul PC | tavola 1 di orti, corderia e vedetta | Appiglio, arrampicata |
| 6 | Corderia con i sacchi: **fatta il 29/12**, da misurare sul PC. Scala accanto al montacarichi, sacchi che dondolano e discesa agli scogli: **fatti il 29/12** | grigio approvato il 29/12, tavola 2 per materiali e oggetti | Scala a pioli |
| 7 | Capanna della vedetta: **fatta il 29/12** con lo sperone di roccia, da misurare sul PC | grigio approvato il 29/12, tavola 2 per materiali e oggetti | nessuna, si sale a piedi |

**Aggiunte al grigio il 29/12**, perché ogni cosa abbia un uso: vasca degli orti ai piedi del muro della strada, riempita da una piccola sorgente della rupe, mucchio d'alghe per concime, tettoia sulla ruota della corderia. Nei modelli finiti il prato dell'altopiano va spianato attorno alle aiuole: oggi le copre.

Per i passi 5-7 le tavole sono fatte il 29/12: [prompt, allegati e correzioni](../../../assets/ai-generated/prompts/orti-corderia-vedetta-2026-12-29.md). Valerio ha approvato orti, scesa dalla strada e materiali con oggetti; ha chiesto più spazio attorno ai sacchi e gradini di pietra alla vedetta.

**Superfici (Valerio, 29/12):** non ripetere sempre le stesse, variare tipi di materiale e colori, renderle vissute e un po' rovinate; se serve se ne creano di nuove con Material Maker.

**Corretto in grigio il 29/12** ([viste](../../../production/qa/evidence/narrows-porto/sacchi-vedetta-grigio-2026-12-29.jpg)):

- **Sacchi:** uno spiazzo loro di circa 16 x 7 m dietro la veleria, telaio di traverso. Davanti e dietro restano 7-8 m; ai lati 3 m. La spada (2,1 m) a giro completo non tocca nulla, la capriola fa i suoi 4 m, la telecamera resta oltre 4,5 m: lo controlla `test_the_sacks_leave_room_for_sword_roll_and_camera`.
- **Strumento delle corde:** sul fianco di ponente, lungo il parapetto: ruota sotto la tettoia, tre cavalletti, slitta dietro la vela. La fune scende da 14 a 8 m; quelle lunghe si fanno a tratti giuntati. Accanto si gira intorno alla veleria.
- **Vedetta:** gradini di pietra sul fianco di levante (2,75 m, si sale guardando il porto), porta aperta, finestra bassa sul mare con panca e braciere, corno su un sostegno di legno sul tetto. Sotto c'è uno sperone di roccia: la capanna prima sporgeva nel vuoto. Due pini spostati, uno le cresceva dentro. Il muretto davanti alla finestra è alto 0,5 m, per vedere il mare da seduti. Ogni passo si misura sul PC in ms e memoria video prima del successivo.

**Animazioni:** le quattro mosse sono in coda nel lavoro su Wren, dopo colpo pesante, Wren fermo e i due salti. Ordine consigliato per la mappa: scavalco, scala a pioli (la più usata: vedetta, cengia, relitto), appiglio, arrampicata. Fino ad allora valgono quelle del vecchio Wren.

## Zone vuote

| N. | Zona | Misura | Proposta | Peso stimato |
| --- | --- | --- | --- | --- |
| 1 | Altopiano a +19 (x 30..54, z -52..-19) | 756 m² | Orti con muretti a secco, rastrelliere per seccare il pesce, passaggio veleria-cava | Basso |
| 2 | Dietro la veleria, +17 | 150 m² | Corderia: spazio lungo e dritto; due sacchi per provare i colpi | Basso |
| 3 | Promontorio | 312 m² | Capanna della vedetta: orientarsi dall'alto | Modello basso, vista media |
| 4 | Spiaggia | 646 m² | Resta aperta; si sposta solo la barca sotto la gru | Nullo |
| 5 | Cengia 34 m, strada della cava 33 m, discesa 47 m | | Mosse ai punti 12 e 13; la discesa resta com'è | Basso |

## Oggetti e bordi da correggere

6. **Gru:** gancio a circa 5 m dalla barca. Barca in secca, puntellata, sotto il gancio. File della sessione della gru: solo segnalato.
7. **Barca a remi sul piazzale** (x 36,4..37,9): lascia 1,4 m contro i 2 m di regola. Va sulle guide dello scivolo.
8. **Torre:** porta chiusa. Scala di pietra a giro fino alla luce (punto 15).
9. **Altre cinque porte chiuse** (case 1 e 3, veleria, deposito del sale, portone): veleria e portone si aprono con i loro lavori, le altre mostrano sbarra, catenaccio o reti.
10. **Bordi:** 16 m scoperti dietro la veleria su 16,5 m di caduta (105 danni su 100 di vita) e 11 m nel cortile della locanda. I 24 blocchi invisibili sopra i parapetti impediscono lo scavalco: varco solo nei punti dei salti.

Minore: la scala accanto al montacarichi, promessa nella scheda, manca nel grigio.

## Salti e arrampicate

| N. | Dove | Misure | Mosse |
| --- | --- | --- | --- |
| 11 | Via dei tetti | Tolta il 29/12 | |
| 12 | Cengia | Masso 0,9 m, varco 1,8 m, scala di corda 10 m | Scavalco, salto, scala |
| 13 | Altopiano | Appiglio 2 m dalla veleria, parete 4 m dalla strada | Appiglio, arrampicata |
| 14 | Blocchi della cava | 1,2, 1,3 e 2,5 m: serve una lastra da 0,4 m | Appiglio |
| 15 | Torre | Scala a giro da +5,6 a +17,5 | A piedi |
| 16 | Muro della banchina, x 3 | 3,5 m sugli anelli d'ormeggio | Arrampicata |

**Movimenti del nuovo Wren da creare:** scavalco, appiglio, scala, arrampicata. Il codice c'è già (`player_stats.gd`), le animazioni sono del vecchio Wren. Salto e capriola hanno la base nuova; l'atterraggio va corretto. Nessuna mossa nuova da zero.

## Ampliamento, un passo alla volta

> **2/1/2027:** posizioni, misure e funzioni delle tre zone sono riviste in [zone-mancanti.md](zone-mancanti.md), proposta da approvare. Valgono quelle, se Valerio le approva.

| Ordine | Zona | Area | Giro | Manca oggi | Peso stimato |
| --- | --- | --- | --- | --- | --- |
| 0 | Revisione dentro il porto | 0 | | Tutto quanto sopra | Basso |
| 1 | Molo vecchio, a sud | circa 350 m² | 69 m, 12 s di corsa | Inizio tranquillo, primo salto, attracco in acqua profonda | Pochi modelli, vista pesante |
| 2 | Saline di levante, a est | circa 800 m² | 142 m, 24 s | Raccolta, scontro in piano, origine del sale; chiude il giro | Medio |
| 3 | Ciglio e mulino, a nord, +34 | circa 500 m² | 70 m, 12 s, salite escluse | Arrampicata lunga, vista dell'isola; corda che scende alla locanda | Alto: solo dopo pini e piante alleggeriti |

Totale circa 1.650 m² in più su 5.000. Aree e posizioni si fissano nel grigio. Lo script delle scorciatoie dà 19 luoghi, 32 combinazioni, nessun blocco: si torna sempre a spiaggia e locanda.

Non proposti: secondo villaggio, altra grotta, barca da guidare, nuoto, scivolate.

## Contraddizioni segnalate, non risolte

- La tavola approvata del portone mostra una strada e colline: su un'isola diventano il sentiero delle saline.
- La parete nord era approvata senza appigli: il ciglio ne aggiunge una via.
- I documenti descrivono The Narrows con due rive e come capitolo 10. Se ne parla quando riprende la trama.
- Alcuni documenti prevedono il nuoto; il codice riporta all'ultimo punto asciutto. Si consiglia di tenere il codice.
