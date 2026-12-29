# Classifica dei costi del porto

Chiesta da Valerio il 28/12/2026. Misure fatte sul suo PC (GTX 1660 Super, driver 621.47, versione `8ba45038a`) nella notte del 29/12. Traguardo: 16,7 ms a 2560 × 1440 (D-086). Millisecondi di scheda video.
Dati: [porto in QHD](dati/porto-qhd-2026-12-29.md), [stanze, Full HD, Wren e meteo](dati/stanze-fullhd-wren-meteo-2026-12-29.md), [prove, acqua e sabbia](dati/prove-acqua-sabbia-2026-12-29.md).

**Attenzione:** i totali e la classifica sono presi prima dell'acqua e della sabbia nuove (vedi in fondo): oggi sulla riva si spende di più. Le tecniche sono nelle [candidate](tecniche-degli-studi.md).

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

## Prove di alleggerimento (QHD)

| Prova | Guadagno misurato | Immagine | Esito |
|---|---|---|---|
| Occlusion culling acceso | fino a 1,4 ms (porta 0,7, banchina 0,7, loggia 1,4); nulla sulla rupe | Identica: 0 punti diversi in tutte le 16 viste | Da tenere |
| Filtro delle ombre meno morbido | 1,4-4,4 ms in 11 viste su 16; 0,2-0,35 in 4; una misura scartata (rupe A al tramonto, 2,8 in Full HD) | Cambia le ombre in 10 viste su 16, fino al 3,3% dei punti (B al tramonto) | Solo dopo il tuo sì sul confronto |
| Focolare con ombra ferma | al massimo 0,4 ms | 0 punti diversi da ferma; si giudica in movimento | Non vale |
| Ombre del sole fino a 90 m | da -0,5 a +0,4 ms | Cambia le ombre lontane, fino al 4,2% dei punti (A di giorno) | Scartata |

I punti diversi sono contati contro la scena com'è, in QHD (3.686.400 punti), con il controllo a 0 in tutte le viste.

**Che cosa si vede** (immagini ferme in QHD, guardate il 29/12): al tramonto sulla rupe la ghiaia in ombra diventa più dura e più scura; di giorno, sulla rupe e sulla banchina, la differenza si distingue a fatica anche ingrandendo. Quindi si può ridurre la morbidezza solo di giorno: a mezzogiorno sulla rupe vale 4,4 ms. In movimento i bordi delle ombre vanno ancora guardati. La tavola è nella discussione del lavoro, non nel repo, per non pesare su Git LFS.

Sulle ombre a 90 m: la misura controlla che il gioco non rimetta la distanza, ma in diversi punti i triangoli aumentano. La mia ipotesi è che le fasce d'ombra, ravvicinate, facciano disegnare più volte gli stessi pezzi. Non l'ho verificata.

## Acqua e sabbia nuove (QHD, viste della riva)

| Novità | Quanto costa in più, misurato | Note |
|---|---|---|
| Acqua | da 2,2 a 6,5 ms | Il bagnato delle superfici da solo 1,8-5,9 ms |
| Sabbia | da 1,0 a 4,0 ms; 4,1-5,5 con Wren in acqua | 54 MB di memoria in più |

Sono viste diverse dai punti A-D, misurate in momenti diversi: non si sommano alla tabella qui sopra.

## Proposta: cinque interventi, in quest'ordine

"Misurato" viene dalle prove sul PC. "Stimato" è un mio giudizio a partire da quanto costa la voce intera: **non è una misura**.

| # | Elemento e dove | Tecnica | Guadagno in QHD | Rischio per l'immagine |
|---|---|---|---|---|
| 1 | Porta, banchina, stanze | Occlusion culling con sagome semplici | **Misurato**: 0,5-1,4 ms dove ci sono muri; nulla sulla rupe | Nessuno nelle viste provate: 0 punti diversi |
| 2 | Pini e piante basse, rupe | Carte ritagliate sulla forma, meno strati, livelli di dettaglio più vicini, niente ombra ai pezzi piccoli | **Stimato**: 5-9 ms in tutto sulla rupe | Medio: sagoma delle chiome e passaggi di livello |
| 3 | Ombre del sole, ovunque | Sagome d'ombra semplici per rocce, stanze verso il mare e piante lontane | **Stimato**: 1-3 ms (la voce intera costa 2-11) | Basso-medio: forma delle ombre |
| 4 | Filtro delle ombre, ovunque | Un gradino in meno di morbidezza | **Misurato**: 1,4-4,4 ms nella maggior parte delle viste | Si vede: ombre meno morbide. Decidi tu sul confronto |
| 5 | Bagnato e acqua, riva | Calcolare il bagnato solo dove arriva il mare e con meno onde | **Stimato**: 1-3 ms sulla riva | Basso-medio: l'asciugatura |

**Ordine di lavoro:** 1 è già pronto nella prova e va solo portato nel gioco. Poi 2, che è il più grosso, con chi cura piante e rocce. Poi 3, insieme a 2 perché le piante fanno ombra. 4 appena hai guardato le coppie. 5 con chi cura l'acqua. Dopo ciascuno si rifà la stessa misura.

## Dove si arriva se riescono tutti

I guadagni si sovrappongono (piante e ombre soprattutto), quindi non li sommo. Sono stime.

| Punto | Oggi | Con tutti e cinque, stimato | Traguardo |
|---|---|---|---|
| Rupe A al tramonto | 37,4 ms | circa 25-30 ms | 16,7 ms |
| Porta al tramonto | 25,4 ms | circa 20-22 ms | 16,7 ms |

**Così non si arriva a 60 fps in questi due punti.** Sulla rupe, anche togliendo del tutto la riva restano circa 18 ms. Per chiudere la distanza serve disegnare meno pixel (FSR 2 al 67% ha risparmiato 11,8 ms sulla rupe e 6 alla porta, sulla scena di oggi), e quello cambia l'immagine: va guardato e scelto da te.

## Interventi avviati il 29/12

Valerio ha scelto l'1 e il 2. Prove nel cloud (disegno senza scheda video, quindi niente millisecondi):

- **Occlusion culling nel gioco:** nelle viste provate i punti diversi stanno sotto quelli che cambiano da soli tra due scatti. Aggiunge 2-4 secondi al caricamento nel cloud.
- **Ombre leggere delle piante basse:** immagine invariata allo stesso modo. Sulla rupe 0,8 milioni di triangoli in meno (13%) e disegni quasi dimezzati; sulla banchina quasi nulla.
- **Pini:** non ancora alleggeriti. La misura sul PC deve prima dire se pesano le ombre o i bordi delle foglie contro il cielo (due voci nuove in `harbour_trials`).

Il guadagno in millisecondi è da misurare.

## Risultati del giro breve sugli interventi (29/12, GTX 1660 Super)

Porto di `d881713b1` (con barche e spigoli rotti, senza la torre nuova della PR 934, che ha scala e materiali diversi). Wren con le armi, pause di raffreddamento, scheda non ancora pulita: al più 81 °C, mai sotto 1815 MHz. I gradi di ogni riga sono nei `costi.json` in [dati/interventi-2026-12-29/](dati/interventi-2026-12-29/).

| Porto di oggi | QHD | Full HD |
|---|---|---|
| Millisecondi per fotogramma, 8 viste | 16,8-36,3 (28-60 fps) | 11,2-24,5 (41-90 fps) |
| Memoria video | circa 3,0 GB | circa 2,9 GB |

| Voce, QHD | Giorno | Tramonto | Esito |
|---|---|---|---|
| Occlusion culling (guadagno) | 0,1-1,2 ms | 0-1,1 ms | Da tenere |
| Ombre leggere delle piante basse (guadagno) | 0-0,4 ms | 0-0,9 ms | Poco, da tenere |
| Ombre dei pini (costo) | 0-0,4 ms | 0-0,3 ms | Non è lì il costo |
| Bordi sfumati dei pini (costo) | 5,7-8,2 ms in due viste, circa 0 altrove | 6,9-9,6 ms in due viste | Il bersaglio: serve un modo più leggero che dia la stessa immagine |
| Ombre un po' meno morbide (guadagno) | 1,5-4,0 ms | 0,2-4,7 ms | Scelte da Valerio solo di giorno, nel gioco dal 29/12 |

I danni della PR 932 non hanno un costo misurabile (entro 0,3 ms, in più e in meno). Differenze sotto 0,3 ms non sono affidabili. Al tramonto i triangoli non coincidono fra il giro degli interventi e il porto di oggi: confrontare le voci solo dentro lo stesso giro. Il materiale delle tele non si è caricato (manca `canvas_patched_normal_rough.webp` nella copia parziale, da aggiungere a `tools/misure/percorsi.txt`): il loro costo non è contato.


## Giro del pomeriggio del 29/12 e il punto peggiore

Dati: [giro-2026-12-29-pomeriggio](dati/giro-2026-12-29-pomeriggio.md). Nel gioco: sabbia, schiuma e velo bagnato leggeri (0 punti diversi). Scartate le sagome d'ombra semplificate.

**Rupe A al tramonto: 30,3 ms (33 fps), ne vanno tolti 13,6.** Le voci qui sotto vengono dalla notte del 29/12, prima degli alleggerimenti: quello che resta oggi è dedotto, non misurato, e le voci si sovrappongono.

| Voce | Notte del 29/12 | Dopo gli interventi |
|---|---|---|
| Pini | 12,6 ms | circa 7 (tolti 5,6 misurati) |
| Piante basse della riva | 11,2 ms | circa 10 |
| Ombre del sole | 6,2 ms | non rimisurate |
| Occlusione ambientale | 5,6 ms | non rimisurata |
| Antialiasing | 4,8 ms | non rimisurato |
| Luce del cielo aperto e sua ombra | 3,0 ms | non rimisurata |

Proposte a parità di immagine, **stime non misurate**, non iniziate:

1. Carte di foglie ritagliate sulla forma, per pini e piante basse: meno superficie vuota da disegnare. Stima 2-4 ms.
2. Piante piccole fuori dall'ombra del cielo aperto (ombra già molto sfumata), da confrontare. Stima 1-2 ms.

Insieme porterebbero il punto a circa 24-27 ms: non a 60 fps.
