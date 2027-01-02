# Cittadina di levante: piano di ampliamento

2/1/2027. Chiesta da Valerio (chat del progetto, 11:56 UTC): che cosa manca rispetto alle vecchie tavole, quali zone aggiungere e perché, una piccola cittadina con il mercato, qualche elemento fantasy, mappa dall'alto. **Stato: piano approvato, un passo alla volta (D-142, 2/1/2027). Nel gioco non è ancora cambiato niente:** il prossimo lavoro è il passo 1 in grigio.

**In breve:** una cittadina di 17 edifici a levante delle saline, su quattro livelli, costruita in quattro passi. Chiude il giro fra saline e mulino. Dai 27 luoghi del porto di oggi non si vede, quindi lì non dovrebbe costare fps.

- [Mappa dall'alto, in scala](../../../production/qa/evidence/narrows-porto/cittadina-mappa-2027-01-02.jpg) e [otto viste in grigio](../../../production/qa/evidence/narrows-porto/cittadina-grigio-2027-01-02.jpg).
- Video in grigio, dalle saline alla porta alta: `/mnt/project-files/porto-narrows/cittadina/giro-in-grigio-2027-01-02.mp4`. È reso in Blender con una sagoma che segue il percorso: non è una prova in gioco.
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
| 3 | Dogana e bilancia pubblica | Chi sbarca pesa la merce e paga; quella non pagata resta nel cortile | Tre modi per entrare: cancello, muro dal mercato, fogna | Passo furtivo |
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
| Ingombro della cittadina | circa 70 x 90 m |
| Superficie aperta fra le case | circa 4.900 m²: molo 1.070, mercato 1.450, mezzo 1.200, alta 1.210. **Quanto tutto il porto di oggi** (circa 5.000) |
| Edifici | 17, più il mercato coperto |
| Livelli | molo +3,5; mercato +6; mezzo +13; alta +21; cresta +34 |
| Dalle saline alla piazza | 64 m, 11 s di corsa |
| Dalla piazza alla porta alta | 177 m, 29 s |
| Dalla porta alta alla brughiera | 57 m, 10 s |
| Via dei carri, molo - mezzo | pendenza 10-12 gradi: la fa un carro |
| Scala dei giganti | 51 pietre; il passo più alto è 1,29 m, quindi un solo appiglio o poco più (Wren scavalca fino a 1,2 m e si appende fino a 2,2 m) |

Controllati con lo script: gli otto percorsi non hanno vuoti né urti; fra le case restano almeno 1,2 m. Il controllo è fatto sul disegno dritto, prima di curvare strade e muri. **Wren non li ha ancora percorsi.**

### Marea

Quote da `maree.md`, **scelte da Valerio (D-141, marea media)**; durata del giorno e scorrere delle ore sono ancora aperti: alta media +0,42, viva +0,67; bassa media -1,22. Con quelle:

- Il molo a +3,5 resta sempre asciutto.
- Il guado ha il fondo a -1,1. Oltre 1,2 m d'acqua Wren viene riportata indietro: nei giorni medi si passa per circa il 70% del tempo e si corre per circa il 45%.
- La fogna ha il fondo a -1,3: si passa per circa il 60% del tempo.
- **Da sistemare con le saline:** il sentiero a mare parte a +0,1 dalla spiaggia e con l'alta va sotto di 30-60 cm. È l'unica via bassa per la cittadina: va alzato, oppure si passa dalla scala della pineta.

Se l'ampiezza cambia, si cambia una riga nello script.

## Peso e fps

**Da dove si vede.** Linea di vista dalla camera alla cima di ognuna delle 17 case:

| Da | Case in vista |
| --- | --- |
| I 27 luoghi del porto di oggi | 0 |
| Molo vecchio | da 5 a 11 |
| Saline e loro scala | da 0 a 12 |
| Ciglio e mulino | 1 dal mulino, 0 dagli altri |

Dal porto quindi si può non caricare nulla; dal molo e dalle saline basta una versione leggera. È un calcolo sui volumi: gli fps si sanno solo misurando.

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

### Come riprendere il passo 1

- **Che cosa fare:** portare nel gioco i volumi di ponte, guado, molo dei pescatori e mercato. `python3 tools/blender/narrows_porto/zone/cittadina.py scrivi` li esporta in `cittadina_grigio.json`. Saline e sentiero servono solo in grigio, per arrivarci.
- **Prima di cominciare:** le quote della marea sono quelle qui sopra (D-141); alzare il sentiero a mare fra spiaggia e saline.
- **Da provare:** Wren percorre ponte, guado, molo e piazza senza bloccarsi; capriola e scavalco; misura degli fps dalla piazza e dalla porta alta, che in grigio serve anche se è del passo 4.
- **Finito quando:** c'è un video girato nel gioco con Wren, le misure sono scritte qui e Valerio l'ha visto.

## Che cosa va deciso prima di riempirla

- **Persone.** Un mercato vuoto sembra abbandonato. Il perimetro di oggi esclude i personaggi non giocanti: il passo 1 può nascere «prima dell'alba», con i banchi coperti, ma per essere vivo ne servono alcuni.
- **Commercio.** Moneta o baratto? Non c'è ancora un'economia.
- **Furtività e guardie.** Il passo furtivo c'è, chi guarda no.
- **Mondo aperto o a zone** (D-100): la proposta regge in tutti e due i casi. Consiglio senza schermate di caricamento, perché rupe e torrente coprono già il passaggio.
