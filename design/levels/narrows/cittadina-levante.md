# Cittadina di levante: piano di ampliamento

2/1/2027. Chiesta da Valerio (chat del progetto, 11:56 UTC): che cosa manca rispetto alle vecchie tavole, quali zone aggiungere e perché, una piccola cittadina con il mercato, qualche elemento fantasy, mappa dall'alto. **Stato: piano approvato, un passo alla volta (D-142, 2/1/2027). Il passo 1 in grigio è nel gioco, in una scena a parte** (`narrows_town.tscn`; il gioco apre ancora quella di prima): Wren percorre ponte, guado, molo e mercato. Allargato e approvato da Valerio (D-147). Gli fps sul PC in grigio vanno bene. **Passo 3, dogana, fogna e scala dei giganti: in grigio nel gioco, approvate da Valerio (D-161)**; mancano gli fps sul PC ([che cosa c'è](#passo-3-in-grigio-dogana-fogna-e-scala-dei-giganti)). **Passo 4, cortile d'armi, casa della marea e porta alta: in grigio nel gioco, aspetta il giudizio di Valerio** ([che cosa c'è](#passo-4-in-grigio-cortile-darmi-casa-della-marea-e-porta-alta)). **Passo 2, le botteghe: in grigio nel gioco, approvate da Valerio (D-151)**; mancano gli fps sul PC ([che cosa c'è](#passo-2-in-grigio-le-botteghe)).

**In breve:** una cittadina di 17 edifici a levante delle saline, su quattro livelli, costruita in quattro passi. Chiude il giro fra saline e mulino. Dalle strade e dalle case del porto di oggi non si vede; dalla spiaggia, dalla torre, dalla zattera e dal ponte del relitto se ne vede la sagoma oltre il mare.

- [Mappa dall'alto, in scala](../../../production/qa/evidence/narrows-porto/cittadina-mappa-2027-01-02.jpg) e [otto viste in grigio](../../../production/qa/evidence/narrows-porto/cittadina-grigio-2027-01-02.jpg).
- Video in grigio, dalle saline alla porta alta: `/mnt/project-files/porto-narrows/cittadina/giro-in-grigio-2027-01-02.mp4`. È reso in Blender con una sagoma che segue il percorso: non è una prova in gioco.
- **Allargata il 2/1/2027 (D-147):** mappa, viste e primo video sono di prima e mostrano strade più strette; valgono ancora per le zone e il loro ordine. Le misure nuove sono in [Larghezze](#larghezze).
- Volumi e misure: `python3 tools/blender/narrows_porto/zone/cittadina.py`. I nomi sono provvisori.

## Che cosa manca rispetto alle tavole

| Tavole | Che cosa manca nel gioco |
| --- | --- |
| Del porto realistico (27/12 - 2/1) | Solo molo vecchio, saline, ciglio con il mulino: approvati (D-132), da modellare |
| Confini del porto (27/12) | Oltre il portone della pineta la tavola mostra una strada fra prati e colline. Su un'isola è diventata la scala delle saline |
| Interni | Veleria, deposito del sale, case 1 e 3: chiusi di proposito |
| Fase iniziale fantasy, **non valide come regola** (D-099) | Mercato coperto, quattro botteghe (corde, pesce, vele, carte), osservatorio delle maree, affumicatoio, palafitte |

Il mercato c'era già nelle prime tavole. Qui tornano, rifatti in chiave realistica, mercato, botteghe, affumicatoio e osservatorio; le palafitte no, perché non avrebbero una funzione.

Prima di oggi non esistevano tavole, mappe o video per andare oltre le tre zone approvate.

## Perché a levante

| Posto | Pro | Contro | Esito |
| --- | --- | --- | --- |
| **Valle a levante delle saline** | La rupe alta 28 m la nasconde al porto; il sale è accanto; unisce saline e mulino in un giro | Si passa dalle saline, che vanno fatte prima | **Scelto** |
| Brughiera, dietro il mulino | Terreno piano | A 34 m dal mare: il mercato del pesce non avrebbe senso | No |
| Riva opposta, a ponente | Veduta bella | Si vedrebbe da tutto il porto: pesa ovunque | No |
| Dentro il porto attuale | Nessuna strada nuova | Non c'è spazio; è dove mancano già fps | No |

## Le zone

I numeri sono quelli della mappa.

| N. | Zona | Nel mondo | Nel gioco | Mossa o meccanica |
| --- | --- | --- | --- | --- |
| 1 | Ponte e guado | Il torrente porta acqua dolce e divide saline e cittadina | Il ponte è sempre aperto; il guado è più corto per chi sale al torrente, ma si chiude con l'alta | Leggere la marea |
| 2 | Molo dei pescatori | Gradini larghi dove le barche scaricano; bottega delle corde, magazzino del pesce | Arrivo, primo sguardo sulla piazza | Raccolta |
| 3 | Dogana e bilancia pubblica | Chi sbarca pesa la merce e paga; quella non pagata resta nel cortile | Quattro modi per entrare: casa, cancello, muro dal mercato, fogna | Passo furtivo |
| 4 | Fogna dei contrabbandieri | Scolo del cortile, usato per evitare la dogana | Ingresso nascosto che si riempie con l'alta | Marea e furtività insieme |
| 5 | Mercato delle costole | Piazza coperta, sette banchi, pozzo | Cuore della cittadina, punto di riferimento | Commercio, ascoltare |
| 6 | Forgia | Ancore, chiodi, ferri per le barche | Affilare e riparare la spada | Cura dell'arma |
| 7 | Affumicatoio e bottai | Il sale delle saline e il pesce del molo diventano scorte in botte. Sta a levante: il vento da sud-ovest porta via il fumo | Cibo; fumo che copre chi passa | Raccolta, furtività |
| 8 | Erborista e lavatoio | Compra le erbe degli orti; acqua dolce per la strada | Dà uno scopo alle quattro piante che Wren già raccoglie; sosta | Uso delle erbe |
| 9 | Cortile d'armi | Le guardie della dogana si allenano | 21 x 13 m liberi, tre bersagli: la spada a giro occupa 2,1 m, la capriola 4 m | Combattere senza rischio |
| 10 | Casa della marea | Tiene gli orari del mare per barche, salinai e guado | Orari della marea sulla mappa | Orientarsi |
| 11 | Porta alta e cresta | Via asciutta verso mulino e locanda; si sbarra la notte | Si apre da dentro: la prima volta si arriva dal basso, poi è una scorciatoia | Scorciatoia |
| 12 | Scala dei giganti | Basalto a colonne accanto alla cascata | 33 m di salita di pietra in pietra, senza scala | Scavalco e appiglio |

La catena è una sola: il torrente dà acqua, le saline il sale, il molo il pesce, i bottai il legno; l'affumicatoio li unisce, la dogana li pesa, il mercato li vende, il mulino manda farina dalla cresta.

### In che ordine si impara

1. Molo vecchio: guardare, saltare, scavalcare.
2. Saline: raccogliere.
3. Ponte e mercato: nessun pericolo, si guarda e si parla.
4. Guado: primo appuntamento con la marea; se si sbaglia si torna sulla riva.
5. Cortile d'armi: colpi contro la paglia.
6. Dogana: furtività con una via facile e due difficili.
7. Scala dei giganti o fogna: tutto insieme, facoltativo.
8. Porta alta: vista su tutto e ritorno veloce a casa.

Nessuna via facoltativa serve per arrivare in cima, quindi non si resta bloccati.

## Elementi fantasy

Regola del progetto: il fantasy viene da una natura grandiosa e dall'ingegno degli abitanti, non da magie sparse. Nessuno di questi fissa la trama.

| | Elemento | Nel mondo | Nel gioco | Come funziona |
| --- | --- | --- | --- | --- |
| A | **Costole del mercato** | Ossa di una bestia di mare enorme, trovate dai primi abitanti e usate come travi | Si riconosce la piazza da lontano | Nove archi fino a circa 8,5 m su zoccoli di pietra; assi e vela sopra. Nell'Artico i Thule coprivano davvero le case con ossa di balena ([Canadian Encyclopedia](https://thecanadianencyclopedia.ca/en/article/thule-winter-house)) |
| B | **Lumi d'alga** | Vasi d'acqua di mare con la *swell wrack*, l'alga già proposta per il molo: fa luce se l'acqua si muove | Il vento accende quelli in strada. Wren può portarne uno: **corre e fa luce, striscia e resta al buio** | Nessuna luce vera per vaso: emissione nel materiale |
| C | **Canne della marea** | Il mare che sale spinge l'aria da una grotta nelle canne | Si sente da lontano che il guado sta per chiudersi, senza scritte | È il principio dell'organo di Blackpool, che suona nelle ore intorno all'alta marea ([fonte](https://en.wikipedia.org/wiki/Blackpool_High_Tide_Organ)) |
| D | **Scala dei giganti** | La gente dice che l'hanno fatta i giganti | La salita lunga | È geologia vera: al Giant's Causeway le colonne arrivano a circa 12 m ([fonte](https://www.wikiwand.com/en/articles/Giants_Causeway)). La nostra è più alta: qui sta l'invenzione |

**Approvati tutti e quattro (D-142):** ognuno ha un compito e A, C e D si vedono o si sentono anche da fuori. Se sono troppi, il primo da togliere è D, che si può fare come rupe normale con appigli.

## Misure

| Voce | Valore |
| --- | --- |
| Ingombro della cittadina | circa 70 x 105 m: il molo esce 10 m più al largo, il resto non si sposta |
| Superficie aperta fra le case | circa 5.600 m²: molo 1.230, mercato 1.900 (era 1.450), mezzo 1.250, alta 1.220. **Poco più di tutto il porto di oggi** (circa 5.000) |
| Edifici | 17, più il mercato coperto |
| Livelli | molo +3,5; mercato +6; mezzo +13; alta +21; cresta +34 |
| Dalle saline alla piazza | 76 m, 13 s di corsa |
| Dalla piazza alla porta alta | 194 m, 32 s |
| Dalla porta alta al mulino | 68 m, 11 s |
| Via dei carri, molo - mezzo | pendenza 12 gradi: la fa un carro |
| Scala dei giganti | 47 pietre e due soste larghe; il passo più alto è 1,30 m (Wren scavalca fino a 1,2 m; con il salto si appende fino a circa 3,3 m, misurato nel gioco) |

Controllati con lo script: i dieci percorsi non hanno vuoti né urti. **Nel gioco Wren li percorre tutti, andata e ritorno,** senza fermarsi e con la telecamera sempre oltre 1,2 m da lei (`test_narrows_town_walk.gd`).

### Larghezze

**Regola per tutti i passi (D-147).** Larghezza libera, fra muri, banchi e parapetti. Conti: un corpo occupa 0,6 m, chi si ferma a un banco 0,8 m, un carretto 1,8 m con le ruote; la capriola di Wren copre 4 m e la spada a giro 2,1 m.

| Posto | Almeno | Perché |
| --- | --- | --- |
| Piazza, molo davanti alle botteghe | 12 m | Un duello al centro con 4 m di capriola per parte, la telecamera dietro e gente attorno |
| Via, ponte, strada fra le case | 5,5 m | Due carretti che si incrociano, oppure un carretto e due persone per parte |
| Corsia fra i banchi | 5 m | Clienti fermi da tutte e due le parti e due file che passano in mezzo |
| Scala fra i livelli | 4,5 m | Tre persone affiancate e spazio per la telecamera |
| Porta | 4 m | Un carretto e una persona |
| Bottega, pavimento libero | 4 m | Chi lavora, un aiutante, un cliente e la telecamera |
| Vicolo | 2 m | Pochi e voluti: due persone che si sfiorano. Con il passo 2 sono cinque: fra le case, dei bottai, del fumo, sotto la rupe e la corsia fra i fuochi, più la scala del guado e l'orto |

**Misure vere.**

- Strade delle città nuove medievali francesi: 6-10 m; vicoli 5-6 m, a volte 2-2,5 m; piazze del mercato di solito 50-55 m per lato ([Bastide](https://en.wikipedia.org/wiki/Bastide)).
- Via regia nelle *Leges Henrici Primi* (1114-1118): tanto larga che due carri si incrocino, circa 20 piedi, 6 m ([Designing Buildings](https://www.designingbuildings.co.uk/wiki/The_history_of_the_dimensions_and_design_of_roads%2C_streets_and_carriageways)).
- Ponte medievale di Twyford, citato nel 1325: circa 4 m fra i parapetti ([Kent County Council](https://heritage.kent.gov.uk/Monument/MKE1079)). Il nostro ne ha 6: è più largo del vero, per lasciare posto alla telecamera e a chi si incrocia.
- Per la porta non ho trovato una misura medievale sicura: i 4 m vengono solo dal conto del carretto.

**Prima e dopo** ([viste dalla stessa telecamera](../../../production/qa/evidence/narrows-porto/cittadina-larghezze-prima-dopo-2027-01-02.jpg)).

| Posto | Prima | Dopo |
| --- | --- | --- |
| Piazza del mercato, fra costole e banchi | 4,8 m | 12,8 m, lunga 38 |
| Corsia sotto le costole | 3,2 m | 6,3 m |
| Via dei carri | 4,3 m | 6,3 m, con 4 m in piano per voltare in piazza |
| Ponte | 4 m | 6 m |
| Gradini della piazza | 6 m | 8 m |
| Scala lunga e scala alta | 3,5 e 3,4 m | 5 m |
| Molo davanti alle botteghe | 11,1 m | 13,4 m |
| Molo davanti alla dogana | 6,4 m | 9,6 m |
| Strada di mezzo | 6,5 m | 7,7 m |
| Scala del guado | 2,4 m | 3 m |
| Rampe e varco della porta alta | 2,3 e 2,2 m | 4,3 e 4,2 m |

Le regole sono in `LARGHEZZE` e i 55 posti misurati in `MISURE`, in `cittadina.py`: lo script si ferma se un posto è più stretto, e lo stesso controllo gira nel gioco. Le misure sono prese dopo la curva del disegno, che in alto stringe di un quinto: lo ha trovato la prova nel gioco. Chi aggiunge una strada aggiunge la sua misura.

### Marea

Quote da `maree.md`, **scelte da Valerio (D-141, marea media)**; durata del giorno e scorrere delle ore sono ancora aperti: alta media +0,42, viva +0,67; bassa media -1,22. Con quelle:

- Il molo a +3,5 resta sempre asciutto. Allargandolo di 10 m al largo, guado, foce e sentiero a mare non si sono spostati; dal molo vecchio restano più di 80 m, anche con lo spostamento di D-146.
- Il guado ha il fondo a -1,1. Oltre 1,2 m d'acqua Wren viene riportata indietro: nei giorni medi si passa per circa il 70% del tempo e si corre per circa il 45%.
- La fogna ha il fondo a -1,3: si passa per circa il 62% del tempo. Il ripiano nascosto della grotta si raggiunge per circa il 35%, intorno all'alta ([passo 3](#passo-3-in-grigio-dogana-fogna-e-scala-dei-giganti)).
- **Sentiero a mare, alzato:** sale da +0,1 sulla spiaggia a +0,92 in cinque metri e poi resta 25 cm sopra l'alta viva. Si bagna solo l'attacco sulla spiaggia. È quello delle saline (`SENTIERO` in `ampliamento.py`, D-158): lo script della cittadina non ne disegna più uno suo.

Le quote stanno solo in `src/levels/narrows_porto/data/harbour_tide.json`: le leggono il gioco (`HarbourTide`) e lo script della cittadina, che ne ricava guado e sentiero. Se cambiano, si cambia quel file e si rilancia lo script. Nella scena il tasto U passa da una marea all'altra; Y accende la marea di ogni luce, come nel porto ([maree](maree.md)).

## Peso e fps

**Da dove si vede.** Linea di vista dalla camera alla cima di ognuna delle 17 case:

| Da | Case in vista |
| --- | --- |
| Strade, case e cava del porto di oggi | 0 |
| Spiaggia, piede e galleria della torre, zattera, ponte del relitto | la sagoma: molo, cortile della dogana, tetti |
| Testa e strada della cava, pineta | 1 o 2 tetti e la cresta |
| Molo vecchio | da 5 a 11 |
| Saline e loro scala | da 0 a 12 |
| Ciglio e mulino | 1 dal mulino, 0 dagli altri |

Corretto il 2/1/2027 dalla prova nel gioco: il primo conto diceva zero da tutti i luoghi, perché guardava solo la cima delle case.

**Come si carica** (`levante_town.gd`, tutto in sottofondo; [scheda](../../../docs/tecniche/fluidita.md#cittadina-che-si-carica-da-vicino)):

| Dove è Wren | Che cosa c'è | Triangoli |
| --- | --- | --- |
| Ovunque | la riga delle rupi all'orizzonte | 856 |
| Dove il mare è aperto, saline, strada della cava, pineta | anche la sagoma, senza niente su cui camminare | 7.477 in più |
| Dal ponte in là, e dal ciglio | tutta, con i volumi da calpestare, al posto della sagoma | 17.005 |

**Muri che nascondono: il posto è finito.** Il porto usa già 39.994 dei 40.000 triangoli concessi agli schermi di `harbour_occluders.gd`, e 337 forme restano fuori. La cittadina non ne usa nessuno. **Conto della cittadina, dal passo 2:** 20 sagome, 632 triangoli su un tetto di 2.000, presenti solo quando la cittadina è intera. Sono le case chiuse e i terrapieni, più piccoli del vero di 25-40 cm. Con il grigio non fanno guadagnare niente, perché ogni materiale è un pezzo solo per tutta la cittadina: il guadagno si misura con i modelli, che vanno divisi per casa.

**Per i modelli che verranno.** I muri delle case sono blocchi chiusi, quindi buoni come schermi; i lati vanno a passi di mezzo metro e le altezze di 20 cm, così gli stessi pezzi si ripetono. Pochi materiali in comune fra le case farebbero risparmiare memoria (stima fino a 200 MB su 350, `tecniche-nuove-giro-3`): è una **proposta**, la sceglie Valerio.

**Tetto proposto**, non misura. Il conto del porto è 2.756 MB, meno i 281 della PR 1103, più i 190 delle tre zone: circa 2.665 MB su 3.300.

| Passo | Memoria video | Triangoli da vicino | Da lontano |
| --- | --- | --- | --- |
| 1. Ponte, molo, mercato | 130 MB | 300 mila | 15 mila |
| 2. Forgia, affumicatoio, bottai, erborista, lavatoio | 90 MB | 250 mila | 8 mila |
| 3. Dogana, fogna, scala dei giganti | 80 MB | 250 mila | 12 mila |
| 4. Cortile d'armi, casa della marea, terrazza e porta alta | 50 MB | 200 mila | 10 mila |

Totale 350 MB, circa 3.015 con il porto. Restano fuori le persone, che non sono ancora state progettate.

- Ogni passo è una scena a parte, caricata in sottofondo quando si arriva al ponte o alla porta alta e tolta quando si esce.
- I muri fra i livelli, alti 7-8 m, nascondono i livelli vicini.
- **Rischio maggiore:** dalla porta alta si vede tutta la cittadina insieme, come oggi dal promontorio, dove siamo a 45 fps. Si misura quel punto già con il grigio.
- Il mare davanti al molo è aperto: le onde non sono calcolate.

## Ordine dei lavori

1. Scelta di Valerio su zone ed elementi: **fatta**, D-142.
2. Grigio in Godot del passo 1, con Wren che cammina davvero e la misura dalla porta alta.
3. Tavole a colori: prima soggetti, numero, modello e costo, poi il suo sì.
4. Modelli, un passo alla volta, con una misura sul PC fra l'uno e l'altro. Prima vengono molo, saline e ciglio, perché la strada passa di lì.

### Passo 1 in grigio: che cosa c'è e che cosa manca

- **Da provare a mano:** `godot --path . res://src/levels/narrows_porto/zone/narrows_town.tscn`. Si parte dal ponte; N cambia luogo, U la marea.
- **Video girato nel gioco:** `/mnt/project-files/porto-narrows/cittadina/passo-1-nel-gioco-2027-01-02.mp4`, con Wren comandata dal suo controller vero ([fotogrammi](../../../production/qa/evidence/narrows-porto/cittadina-passo-1-2027-01-02.jpg)). Volumi in grigio, girato nel cloud: non dice niente sugli fps. **Video dopo D-147**, con sagome di gente e un carretto solo per la scala (`town_tour.tscn`, `folk=1`): `/mnt/project-files/porto-narrows/cittadina/passo-1-allargato-2027-01-02.mp4`.
- **Marea e guado:** con la bassa media e con il mare di oggi si passa; con l'alta media il guado è chiuso e Wren torna a riva.
- **Banco e piazza:** scavalca il banco di pietra del mercato e fa la capriola in piazza.
- **Cambiato provando:** piedi della scala del guado e della porta alta più larghi, via dei carri in piano due metri e mezzo prima, perché lì la telecamera le finiva addosso.
- **Mare a levante:** la mappa delle onde finisce a x = 106. Più in là il mare usa i valori del bordo: onde e guado in quella zona sono approssimati.
- **Fps sul PC, misurati il 2/1/2027** (commit 3817ace72, GTX 1660 Super, QHD a risoluzione piena, **senza FSR 2**: non si confrontano col quadro al 67%; un avvio per scena, 4 misure per vista). Strumento: `tools/godot/town_cost.tscn`, con e senza `prima`.

| Posto | Giorno, senza → con | Tramonto, senza → con |
| --- | --- | --- |
| Banchina | 58,9 → 59,6 | 48,6 → 48,9 |
| Ponte della locanda | 46,4 → 46,9 | 38,7 → 39,0 |
| Testa del molo vecchio | 88,4 → 88,4 | 72,2 → 71,8 |
| Saline | 102,4 → 109,7 | 88,9 → 92,8 |
| Mulino | 116,9 → 117,5 | 103,3 → 102,3 |
| Ponte del torrente | 121,7 | 103,0 |
| Molo dei pescatori | 110,3 | 93,1 |
| Piazza del mercato | 114,4 | 95,9 |
| Costole | 116,1 | 97,7 |
| Porta alta | 110,4 | 94,2 |

  Dal porto di oggi la cittadina non toglie fps. Il guadagno alle saline non ha una causa trovata: con un solo avvio per scena può essere variazione fra un avvio e l'altro. **Limite:** sono volumi in grigio; materiali, case vere e luci costeranno di più. Manca la prova degli scatti di corsa dalle saline al ponte.
- **Giudizio di Valerio:** sì, 2/1/2027 (D-147). Il passo 2 è cominciato su un ramo a parte.

### Passo 2 in grigio: le botteghe

[Mappa aggiornata](../../../production/qa/evidence/narrows-porto/cittadina-passo-2-mappa-2027-01-02.jpg), [fotogrammi dal gioco](../../../production/qa/evidence/narrows-porto/cittadina-passo-2-2027-01-02.jpg), video con Wren `/mnt/project-files/porto-narrows/cittadina/passo-2-botteghe-2027-01-02.mp4`. Nel gioco: tasto N, luoghi Forgia, Affumicatoio, Bottai, Erborista, Lavatoio. Le sagome di gente sono solo nel video.

| Zona | Come funziona davvero | Che cosa serve nel gioco |
| --- | --- | --- |
| **Forgia** | Di pietra, aperta sulla piazza. Il carbone scende dalla via dei carri per uno scivolo; focolare alto con cappa, mantice dietro, acqua accanto al fuoco, incudine a un passo e mezzo, ancore finite fuori | La mola sta alla luce, accanto all'ingresso: lì si affila e si ripara la spada |
| **Affumicatoio** | Tre tappe in fila: il pesce si apre e si sala sotto la tettoia, sta in salamoia nei tini, pende nella camera sopra due fossi di brace. Il fumo esce dal colmo e dalla porta di dietro | Si attraversa da parte a parte. Il vento da sud-ovest chiude il fumo nel vicolo dietro: è la via coperta per la furtività |
| **Bottai** | Aperta a sud sul cortile, dove le doghe stagionano in pile incrociate. Il braciere sta dentro, sotto lo sfiato, e brucia i trucioli; altra legna va ai fuochi vicini | Cortile largo, doghe basse da scavalcare, barili alti come riparo |
| **Erborista** | Casa chiusa con il banco alla finestra; erbe all'ombra del portico, aiuole al sole, cisterna di acqua pulita | Si consegnano le erbe senza entrare. Sullo scaffale ci sono i **lumi d'alga** piccoli da prendere in prestito |
| **Lavatoio** | Quattro vasche sempre più basse: conca, risciacquo, lavaggio, abbeveratoio. Così l'acqua sporca non torna indietro; poi lo scolo in strada e il torrente | Sosta, rumore d'acqua che copre i passi |

- **Elemento fantasy di questo passo: i lumi d'alga (B).** Chi li tiene vivi è l'erborista. Quello accanto al getto del lavatoio resta acceso anche senza vento, perché l'acqua lo muove: insegna la regola senza scritte. Nel vicolo del fumo non ce ne sono: lì si resta al buio. Costole, canne e scala dei giganti sono degli altri passi.
- **Aggiunta non prevista dal piano: il canale dell'acqua.** La strada di mezzo è 12 m più in alto del torrente, quindi al lavatoio l'acqua non arrivava. Ora un canale di pietra la prende dalla cascata, corre sul bordo della terrazza alta e cade nelle vasche. Esempio vero: le *levadas* di Madera.
- **Cambiato rispetto al passo 1:** forgia, affumicatoio e bottai erano blocchi chiusi, ora ci si entra; l'erborista è più stretto per fare posto all'orto; due lumi spostati dai passaggi.
- **Fonti:** nella fucina il focolare alto, la cappa e l'acqua accanto al fuoco ([Historical Metallurgy Society](https://historicalmetallurgy.org/media/mxiorxzr/hmsdatasheet303.pdf)); nell'affumicatoio di Lubec ogni edificio fa una tappa, e le aringhe pendono da bastoni sopra un fuoco lento ([Stato del Maine](https://www.maine.gov/sos/maineatlas/explore-the-atlas/mccurdy-smokehouse)); braciere a trucioli sotto una botola e barile d'aringhe alto 79 cm ([bottai di Terranova](https://journals.lib.unb.ca/index.php/MCR/article/download/16964/18235?inline=1)); lavatoi al coperto e abbeveratoi separati per non sporcare l'acqua ([Restauro e conservazione](https://www.restauroeconservazione.info/fontane-lavatoi-abbeveratoi/?print=pdf)). Non hanno una fonte le distanze fra focolare e incudine e l'ordine delle quattro vasche: sono ragionamento nostro.
- **Provato nel gioco** (`test_narrows_town_walk.gd`, 13 prove su 13): Wren percorre tutte le vie, comprese le tre nuove, andata e ritorno; la telecamera non entra nei muri e resta oltre 1,2 m; 31 larghezze; guado aperto con la bassa e chiuso con l'alta; scavalca le doghe. Le cinque zone stanno a +6 e +13 m: la marea non le tocca.
- **Materiali in comune:** solo quelli già usati nella cittadina, più il fumo.
- **Giudizio di Valerio:** sì, 2/1/2027, canale compreso (D-151).
- **Mancano:** gli fps sul PC (`town_cost.tscn` ora misura anche i cinque posti nuovi). Il fumo è un segnaposto trasparente; nascondersi nel fumo, affilare la spada, consegnare le erbe e portare il lume non funzionano ancora.
- **Spazio lasciato, niente costruito:** persone, commercio e guardie.

### Passo 3 in grigio: dogana, fogna e scala dei giganti

**Stato: in grigio nel gioco, approvato da Valerio il 2/1/2027 con tutte le aggiunte (D-161).** [Mappa aggiornata](../../../production/qa/evidence/narrows-porto/cittadina-passo-3-mappa-2027-01-02.jpg), [fotogrammi dal gioco](../../../production/qa/evidence/narrows-porto/cittadina-passo-3-2027-01-02.jpg), video con Wren `/mnt/project-files/porto-narrows/cittadina/passo-3-dogana-fogna-scala-2027-01-02.mp4`. Nel gioco: tasto N, luoghi Dogana, Cortile della dogana, Bocca della fogna, Grotta, Scala dei giganti; tasto U per la marea.

| Zona | Come funziona davvero | Che cosa serve nel gioco |
| --- | --- | --- |
| **Dogana** | Chi sbarca pesa sulla bilancia del molo, entra, paga al banco. Dietro stanno registri, scrivania e cassa; una porta dà sul cortile murato con la merce non pagata | Casa e cancello sono le vie facili. Dal mercato si salta nel cortile dove manca il parapetto, e si risale dalla cassa appoggiata al muro. I muri sono alti 3,6 m: più di quanto Wren arrivi a prendere |
| **Fogna** | È lo scolo del cortile, aperto sul mare. Ci si arriva dai gradini del pesce, lungo la roccia su cui poggia il molo | Con la bassa si cammina fino alla bocca; con l'alta il mare la chiude e riporta Wren a riva |
| **Grotta sotto il mercato** | Grotta di mare più vecchia della piazza, alta quasi 7 m. I contrabbandieri ci hanno lasciato una banchina, una zattera e un ripiano | Vedi sotto: la marea fa da porta e da ascensore |
| **Scala dei giganti** | Colonne di basalto accanto alla cascata, 33 m | Scavalco e appiglio. Due soste larghe circa 5 m: una verso il guado e il mare, una verso la cascata |

**La marea come meccanica.** Le due vie si aprono in momenti opposti, quindi conviene conoscere gli orari:

| Mare | Bocca della fogna | Zattera | Ripiano nascosto |
| --- | --- | --- | --- |
| Basso (-1,22) e di oggi (-0,30) | aperta | sul fondo, o troppo bassa | fuori portata |
| Alto (+0,42 e +0,67) | chiusa | sale con il mare | ci si arriva dalla zattera |

- Chi è dentro quando il mare sale non resta bloccato: la banchina è 15 cm sopra l'alta viva e la scala porta nel cortile.
- Si può anche fare al contrario: entrare dalla dogana con l'alta, prendere la roba dal ripiano e uscire dal mare quando si abbassa.
- Una riga di alghe sui muri dice fin dove arriva l'acqua, anche all'asciutto.
- L'acqua è quella del porto, al livello unico del mare (`HarbourTide`): qui non c'è una fisica nuova. La zattera (`tide_raft.gd`) segue il livello, non le onde.

**Respiro (D-147).** Cortile 7,5 m liberi, cancello 4,3, galleria 4,4, grotta 15 x 12 m. Strettoie volute, sempre da 2 m in su: il varco nell'inferriata, la scala dello scolo, il passaggio dietro le merci.

**Aggiunte non previste dal piano, approvate (D-161):**

1. **La grotta sotto il mercato**, con zattera e ripiano nascosto. Il piano aveva solo un condotto largo 2,4 m sotto il cortile.
2. **Il piede del molo:** la roccia che la bassa scopre, e i gradini del pesce più lunghi per arrivarci. Senza, la bocca si raggiungeva solo a nuoto.
3. **Lo scolo aperto**, 4,5 x 6 m, con una scala dritta al posto dei pioli: con i pioli la telecamera finiva a 30 cm da Wren.
4. **Le due soste** sulla scala dei giganti.
5. **La casa della dogana si visita**, e il vicolo dietro è chiuso: prima si entrava nel cortile girandole attorno.

- **Elemento fantasy di questo passo:** la scala dei giganti (D), già approvata. Nella grotta ci sono due lumi d'alga (B).
- **Provato nel gioco:** percorsi nei due sensi, larghezze, bocca aperta e chiusa, uscita con l'alta viva, ripiano raggiungibile solo con l'alta (anche provando a saltare di corsa dal pontile), muro del cortile, scala dei giganti su e giù (`test_narrows_town_walk.gd`, `test_narrows_town_tide.gd`).
- **Senza fonte:** misure di dogana, fogna e grotta sono ragionamento nostro.
- **Mancano:** fps sul PC (`town_cost.tscn` misura anche i cinque posti nuovi); la prova con il mare che si muove davvero, perché lo scorrere delle ore è ancora aperto. Le onde dentro la grotta sono quelle del mare aperto. Guardie, passo furtivo nella dogana e oggetti da prendere non funzionano ancora.

### Passo 4 in grigio: cortile d'armi, casa della marea e porta alta

**Stato: in grigio nel gioco, aspetta il giudizio di Valerio.** [Mappa aggiornata](../../../production/qa/evidence/narrows-porto/cittadina-passo-4-mappa-2027-01-02.jpg), [viste dal gioco](../../../production/qa/evidence/narrows-porto/cittadina-passo-4-2027-01-02.jpg), video con Wren `/mnt/project-files/porto-narrows/cittadina/passo-4-cortile-marea-porta-2027-01-02.mp4`. Nel gioco: tasto N, luoghi Cortile d'armi, Casa della marea, Canne della marea, Porta alta, Porta alta da fuori; tasto U per la marea.

| Zona | Come funziona davvero | Che cosa serve nel gioco |
| --- | --- | --- |
| **Cortile d'armi** | Le guardie devono fermare chi non paga, a terra e a bordo. Cerchio di sabbia per i duelli, pali di paglia per i colpi, tettoia con le spade di legno e l'acqua; un varco dà sul corpo di guardia | Si prova la spada senza rischio: il palo si piega sotto il colpo e torna dritto. Uno sta da solo, due sono vicini per la spada a giro |
| **Casa della marea** | Il custode dice a barche, salinai e carrettieri quando il guado è aperto. Un galleggiante nel pozzo muove un segno lungo una tavola: un metro di mare è un metro di tavola. La tacca larga è il limite del guado | Si attraversa da parte a parte. Dentro si legge il mare esatto; fuori lo si capisce da lontano con il cesto |
| **Terrazza alta** | Case, frutteto e canne sul bordo che guarda il guado | Giro completo attorno alle case, senza vicoli ciechi |
| **Porta alta** | Si sbarra da dentro. Il muro, alto 4,2 m, arriva fin sul vuoto | La prima volta si apre solo da dentro, poi resta aperta: è la scorciatoia per mulino e locanda. Dalla corte si vede tutta la cittadina |

**Chi arriva dalla brughiera e trova chiuso non resta bloccato:** scende dalla scala dei giganti, oppure torna dalle saline.

**Il cesto e la marea.** Sale quando il mare supera -0,15 m, 25 cm prima che il guado si chiuda:

| Mare | Cesto | Guado |
| --- | --- | --- |
| Basso (-1,47 e -1,22) e di oggi (-0,30) | giù | aperto |
| Alto (+0,42 e +0,67) | su | chiuso |

Le tre zone stanno a +13, +21 e +34 m: nessuna marea le bagna.

**Respiro (D-147).** Cerchio 14,9 m nel punto più stretto, varco del corpo di guardia 4,6, corte della porta oltre 12, porta 4,6 fra i pilastri, stanza della marea 4,5. Strettoie volute, da 2 m in su: la strada davanti al corpo di guardia e il passaggio dietro le case alte.

**Aggiunte non previste dal piano, da approvare:**

1. **La murata finta** nel cortile: una cassa da scavalcare e un ponte alto 2,9 m da prendere con salto e appiglio. Le guardie ci provano l'abbordaggio; il giocatore ci prova le mosse che servono sulla scala dei giganti.
2. **Il pozzo con il galleggiante** e la tavola nella casa della marea.
3. **Il cesto sull'albero**, largo 2 m, visibile dalla riva del guado: a quella distanza resta comunque piccolo nell'immagine.
4. **Muro, corte e casetta del portinaio** alla porta alta. Nel piano la porta era un arco isolato, e le si girava attorno.
5. **La porta guarda a ponente**, verso il mulino, in asse con l'ultima rampa; prima guardava a nord.

- **Elemento fantasy di questo passo:** le canne della marea (C), già approvate. Per ora non suonano.
- **Fonti:** palo alto quanto un uomo e armi da esercizio pesanti il doppio, da Vegezio al *Poem of the Pell* del Quattrocento ([ARMA](https://www.thearma.org/essays/pell/pellhistory.htm)); pozzo di calma e galleggiante appeso ([NOAA](https://oceanservice.noaa.gov/education/tutorial_tides/tides10_oldmeasure.html)): sono strumenti dell'Ottocento, qui anticipati come ingegno degli abitanti; palle issate per dire quanta acqua c'è sulla barra di un porto, a Irvine ([Irvine Harbourside](https://irvineharbourside.org/places_pilothouse.php)). Senza fonte: la murata finta, le misure del cortile e della porta.
- **Provato nel gioco:** tutti i percorsi della cittadina nei due sensi; le 55 larghezze; i tre posti con la bassa viva e l'alta viva; porta chiusa da fuori e muro che non si scala in quattro punti; porta che si apre da dentro e resta aperta; palo colpito con la spada; murata; cesto e guado d'accordo a tutte e cinque le maree (`test_narrows_town_walk.gd`, `test_narrows_town_high.gd`).
- **Mancano:** giudizio di Valerio; fps sul PC (`town_cost.tscn` misura anche i posti nuovi); il suono delle canne; gli orari sulla mappa e la porta sbarrata di notte, che aspettano lo scorrere delle ore; le guardie.

## Che cosa va deciso prima di riempirla

- **Persone.** Un mercato vuoto sembra abbandonato. Il perimetro di oggi esclude i personaggi non giocanti: il passo 1 può nascere «prima dell'alba», con i banchi coperti, ma per essere vivo ne servono alcuni.
- **Commercio.** Moneta o baratto? Non c'è ancora un'economia.
- **Furtività e guardie.** Il passo furtivo c'è, chi guarda no.
- **Mondo aperto o a zone** (D-100): la proposta regge in tutti e due i casi. Consiglio senza schermate di caricamento, perché rupe e torrente coprono già il passaggio.
