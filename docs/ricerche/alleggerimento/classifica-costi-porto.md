# Classifica dei costi del porto

Chiesta da Valerio il 28/12/2026. Misure fatte sul suo PC (GTX 1660 Super, driver 621.47, versione `8ba45038a`) nella notte del 29/12. Traguardo: 16,7 ms a 2560 × 1440 (D-086). Millisecondi di scheda video.
Dati: [porto in QHD](dati/porto-qhd-2026-12-29.md), [stanze, Full HD, Wren e meteo](dati/stanze-fullhd-wren-meteo-2026-12-29.md). Le tecniche sono nelle [candidate](tecniche-degli-studi.md).

**La vegetazione è la prima cosa da guardare:** pini (voce 2) e piante basse (voce 4) stanno tra le prime quattro, e sulla rupe al tramonto arrivano a 12,6 e 11,2 ms.

Le singole voci sono state misurate solo in QHD. In Full HD ci sono i totali per punto, qui sotto.

## Quanto manca

| Punto | QHD giorno / tramonto | Da togliere in QHD | Full HD giorno / tramonto |
|---|---|---|---|
| A, rupe | 34,4 / 37,5 | 17,7 / 20,8 | 22,8 / 25,4 |
| B, rupe | 23,0 / 25,0 | 6,3 / 8,3 | 14,6 / 16,2 |
| C, porta | 17,9 / 25,4 | 1,2 / 8,7 | 11,7 / 18,4 |
| D, banchina | 18,1 / 20,4 | 1,4 / 3,7 | 11,9 / 13,8 |

Togliendo tre quarti dei pixel si risparmiano in media 13,5 ms su 25,2: il grosso del tempo si spende a colorare i punti, più che a disegnare le forme.

## Classifica (porto, QHD)

Media su 4 punti, di giorno e al tramonto. La quota è sul fotogramma medio (25,2 ms). **Le voci si sovrappongono: non si sommano.**
"Misurato" è quanto si risparmia **togliendo del tutto** la voce: è il tetto. Il guadagno di una tecnica che lascia l'immagine uguale sarà più piccolo, e **non lo stimo finché non è provato**.
"Utile" vuol dire che il lavoro si vede. "Spreco probabile" è un'ipotesi da confermare con immagini prima e dopo.

| # | Voce | Misurato, media | Quota | Massimo | Utile o spreco | Che cosa lo riduce | Guadagno provato |
|---|---|---|---|---|---|---|---|
| 1 | Ombre del sole | 5,3 | 21% | 11,2 (A, giorno) | Utile; in parte spreco probabile (forme intere ridisegnate) | Sagome d'ombra semplici, meno piante che fanno ombra, distanza 90 m | da provare (90 m in coda) |
| 2 | Pini | 5,1 | 20% | 12,6 (A, tramonto) | Utile dove si vedono; il costo è con ogni probabilità negli strati di foglie sovrapposti | Carte ritagliate sulla forma, meno strati dentro la chioma, vernice più semplice, ombra dal modello leggero | da provare |
| 3 | Occlusione ambientale | 3,7 | 15% | 5,8 (A, giorno) | Utile | Qualità o risoluzione dell'effetto, con confronto | da provare |
| 4 | Piante basse della riva | 3,3 | 13% | 11,2 (A, tramonto) | Spreco probabile: 6-9 milioni di triangoli | Livelli di dettaglio più vicini, niente ombra ai pezzi piccoli | da provare |
| 5 | Antialiasing | 3,2 | 13% | 4,8 (A, tramonto) | Utile | Nessuna che lasci l'immagine uguale; si riduce con meno bordi di foglie | – |
| 6 | Acqua | 2,1 | 8% | 3,4 (D, tramonto) | Utile | Riflessi e rifrazione a metà risoluzione, con confronto | da provare |
| 7 | Luci locali e loro ombre | 1,4 | 6% | 3,0 (C, tramonto) | Utile | Ombre ferme tenute in memoria | da provare (focolare in coda) |
| 8 | Post-effetti | 1,4 | 6% | 1,5 | Utile | Niente per ora | – |
| 9 | Wren da vicino | 1,2 | 5% | 2,3 (C, tramonto) | Utile | Niente per ora | – |
| 10 | Luce indiretta | 1,0 | 4% | 4,7 (C, tramonto) | Utile al tramonto | Calcolata una volta e salvata nei modelli | da provare |
| 11 | Cielo aperto e sua ombra | 0,8 | 3% | 3,0 (A, tramonto) | Utile | Meno oggetti che gli fanno ombra | da provare |
| 12 | Riflessi | 0,7 | 3% | 1,1 | Utile | Niente per ora | – |

Sotto 0,6 ms di media: rocce della rupe, torre, nebbia, angolo delle pozze, gru, massi. Non sono un bersaglio.

## Da guardare a parte

- **Alla porta, al tramonto**, i triangoli passano da 5,4 a 19,4 milioni e i disegni da 389 a 1816 rispetto al giorno. Spreco probabile: di sera le luci ridisegnano la scena per le ombre.
- **Scala e scivolo** tolti fanno costare di più (fino a 1,3 ms in B): coprono cose che poi verrebbero disegnate. È un indizio a favore dell'occlusion culling in quel punto.
- **Sulla rupe**, pini e piante basse sono le prime due voci. Anche a Full HD la rupe A resta sopra i 16,7 ms.

## Stanze (QHD, sera)

| Voce | Rimessa verso il mare (21,5 ms) | Casa verso le finestre (17,3 ms) | Utile o spreco |
|---|---|---|---|
| Materiali delle stanze | 3,6 | 4,9 | Utile; alleggerire le vernici dove il dettaglio non si legge |
| Ombre del sole | 3,4 | 0,8 | Verso il mare ridisegnano 15-17 milioni di triangoli: spreco probabile |
| Occlusione ambientale | 2,3 | 3,2 | Utile |
| Antialiasing | 2,1 | 1,8 | Utile |
| Ombra del fuoco | 1,0 | 1,5 | Utile; candidata a restare ferma |

## Wren e meteo

- Il Wren definitivo pesa come quello di oggi alla distanza di gioco; in primo piano costa 4,5 ms in QHD (luce sotto la pelle 1,1, punte dei capelli 0,6).
- Della pioggia pesa il bagnato delle superfici: 2,1-3,6 ms in QHD. Gocce, schizzi e gronde non si distinguono dal rumore.

## Ordine di lavoro proposto

1. Pini e piante basse sulla rupe (con chi cura piante e rocce).
2. Ombre del sole: sagome, piante e distanza.
3. Ombre delle luci alla porta, di sera.
4. Vernici delle stanze e bagnato.

Dopo ogni modifica si rifà la stessa misura, stessi punti e stesse luci, e qui si aggiunge la colonna del dopo.

## Ancora in arrivo

Le prove di occlusion culling, ombre a 90 m, focolare fermo e filtro delle ombre (`harbour_trials`), in QHD e Full HD.
