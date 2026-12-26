# Celle contro formula: il giudizio

> PROTOTIPO, 25/12/2026. Giudice: `controlli/confronto/`. Foglio: `out/confronto/foglio.jpg`.
> **celle** = `volume/` (aria in 122x75x80 celle del motore). **formula** = `frazione/` (frazione illuminata a mezza risoluzione, 12 letture d'ombra).

## Verdetto

1. **Per fedeltà vince la formula**, in tutte e quattro le viste, da ferma e in moto.
2. **Per il gioco conviene partire dalle celle.** Costano circa un terzo (stima), trattano bene fuoco, vetro e bordi con MSAA; la formula qui sbaglia per come è fatta, non per un numero da regolare.
3. **Le celle così come sono non bastano**: oltre 160 m l'aria finisce e i monti restano puliti e scuri. Prima vanno corrette (sotto).

## Come si è confrontato

Stessa funzione di densità per tutti (`aria.glslinc`: due strati, banco ondulato, sbuffo, polvere in casa, ombra di nuvole), stesso sole, cielo, fase (0,75 / -0,2 / 0,35), portata 400 m. Tolti perché uno dei due non li ha: tinte dell'aria, tetto che ferma il cielo, più rimbalzi, ombra dell'aria su sé stessa, rumore, luce "artistica" in più. Quindi le foto non hanno lo stile del gioco: la casa è azzurra apposta.
Luce e trasmittanza si leggono dalla foto stessa, con le superfici nere e poi chiarissime. Verità: `riferimento/` a 512 passi (192 in moto, 256 a 1280x720 per l'MSAA).

## Da fermi, 640x360 (media / 95% dei punti; L = chiarezza 0-100)

| Vista | Metodo | Luce | Trasmittanza | L visto | Luce entro 160 m | Contrasto dei raggi (vero) | Neri vicini (vero) |
|---|---|---|---|---|---|---|---|
| bosco | celle | 4,9% / 25% | 0,019 / 0,102 | 0,74 / 4,2 | 0,6% | 2,66 (2,76) | +5,3 (+5,4) |
| | formula | 0,5% / 2,0% | 0,001 / 0,001 | 0,13 / 0,5 | 0,3% | 2,80 | +5,4 |
| casa | celle | 4,5% / 8,0% | 0,011 / 0,019 | 0,28 / 0,6 | 4,5% | 1,10 (1,09) | +16,2 (+16,7) |
| | formula | 0,6% / 1,4% | 0,001 / 0,003 | 0,04 / 0,1 | 0,6% | 1,09 | +16,6 |
| valle | celle | 10,1% / 42% | 0,049 / 0,195 | 0,63 / 3,7 | 1,7% | - | +26,2 (+25,7) |
| | formula | 0,5% / 1,9% | 0,001 / 0,004 | 0,06 / 0,2 | 0,3% | - | +25,7 |
| muro | celle | 4,7% / 21% | 0,028 / 0,128 | 0,64 / 3,9 | 1,3% | 1,13 (1,15) | +16,1 (+15,8) |
| | formula | 0,6% / 2,6% | 0,001 / 0,003 | 0,13 / 0,5 | 0,5% | 1,12 | +15,8 |

- Quasi tutto l'errore delle celle è oltre 160 m. Vicino la differenza fra i due non si vede, salvo in casa: strisce verticali deboli sui muri (le fette delle celle) e aria un po' troppo sottile.
- La formula ha punti isolati sbagliati fra foglie e cielo (109 punti oltre 5 L nel bosco, fino a 35 L).
- I neri salgono oltre il +2 del patto anche nel riferimento: dipende da quest'aria di prova, non dai metodi.
- Celle allungate a 400 m (`portata=400`): errore medio della luce 10,1% -> 2,9% in valle e 4,9% -> 1,3% nel bosco, ma entro 160 m peggiora (1,7% -> 2,6% e 0,6% -> 0,8%). Rimedio rapido, non definitivo.
- Con i soli due strati (nel bosco) il risultato è lo stesso: 5,3% le celle, 0,4% la formula.

## In moto (16 foto, 7 m/s e mezzo grado a foto; in casa un'asse passa davanti al sole)

| | bosco celle | bosco formula | casa celle | casa formula | limite |
|---|---|---|---|---|---|
| Sfarfallio, 95% | 0,39 | 0,45 | 0,14 | 0,10 | 0,5 |
| Scia vicino ai bordi, 95% | 2,0 | 1,5 | 1,2 | 0,97 | 1,0 |
| Gradini, % dei punti | 0,04 | 0,00 | 0,01 | 0,00 | 0,5 |
| Distanza dal vero, media / 95% | 0,73 / 3,5 | 0,32 / 1,4 | 0,59 / 1,4 | 0,32 / 0,9 | - |

Lo sfarfallio del riferimento stesso è 0,46 nel bosco: nessuno dei due ne aggiunge. Il difetto che si vede: nelle celle, in casa, il raggio della finestra destra manca del tutto nella foto 12 e c'è se la camera si ferma. L'ombra dell'asse resta indietro di vari fotogrammi. Nella formula il ritardo c'è, ma il raggio si legge.

## Trasparenze e MSAA

| Prova | Celle | Formula |
|---|---|---|
| Vetro a 15 m, fondo lontano | giusto (0,06 L) | 3,5 L troppo scuro: riceve l'aria del fondo |
| Acqua nella nebbia, 60% opaca | 0,3 L | 0,5 L |
| Fiamma additiva a 12 m davanti ai monti | resta il 97% (rosso e verde) | resta il **53%**, 14 L in meno: spenta e rosata |
| Foglie contro il cielo con MSAA, errore di colore (senz'aria 5,6) | 6,5 nel bosco, 4,3 al muro | **11,3** nel bosco, 4,9 al muro |

- La fiamma sbagliata si vede subito e peggiora con l'aria fitta: davanti a un fondo coperto sparirebbe quasi.
- Con MSAA la formula lascia un **orlo azzurro di un punto** attorno alle foglie: l'aria arriva quando i bordi sono già mescolati, con una sola profondità per punto. Senza MSAA l'orlo non c'è. Su tutti i bordi insieme la media le resta favorevole (1,6 L contro 1,9 nel bosco): il difetto è concentrato.

## Costo in QHD (conteggi dal codice; i millisecondi sono STIME, mai misurati su scheda)

| | Celle | Formula |
|---|---|---|
| Punti di lavoro | 732.000 celle, uguali a ogni risoluzione | 921.600 a mezza risoluzione + 3.686.400 interi |
| Letture d'ombra | 2,9 M (a gruppi di 4) | 11,1 M |
| Letture totali | circa 20 M (3 M del motore stimati) | circa 83 M |
| Calcoli di densità | 1,5 M | 11,1 M |
| Memoria | 42 MB (15,7 propri + 26,4 del motore) | 22 MB |
| **GTX 1660 Super, stima** | **0,8-1,3 ms** | **3-5 ms** |

- Nella formula pesa soprattutto trovare i 12 punti sul raggio (7 giri di Newton ciascuno). Ridurli è la prima cosa da provare.
- La densità di prova è solo conti. Se `flusso/` leggerà texture, la formula paga 7-8 volte tante letture.
- Indizio, non misura: in disegno software a 2560x1440 (una prova sola) le celle aggiungono 5,8 s su una trentina di fotogrammi, la formula 17 s.

## Errori nelle celle

Nessuno impedisce di usarle e non ho corretto codice: ho provato solo la portata a 400 m, che è un parametro. Da fare, in ordine:

1. **Coda oltre i 160 m** con la forma chiusa della formula (due strati, tutto al sole), sommata nel materiale e nel cielo. È la correzione che conta. Non provata.
2. **Ritardo dei raggi**: più peso al fotogramma nuovo dove l'ombra cambia, e riprovare l'asse in casa.
3. **Strisce in casa**: l'errore sembra di circa mezza fetta nella lettura del motore (ipotesi, non verificata).

## Dove il perdente resta migliore

La **formula** è meglio per lontananze, interni fermi, raggi in moto e memoria (metà), e non dipende dalla nebbia del motore. Va tenuta per la coda lontana, per foto e filmati senza MSAA né fuoco, e come seconda verità veloce.

## Limiti di questa prova

Una sola valle, 640x360, disegno software. In QHD le celle hanno la stessa griglia, quindi ogni cella copre più punti; la formula invece si affina. Vento fermo. Le stime in ms hanno un errore possibile di due volte: decide la prova sulla scheda vera. Entrambi trovano le ombre con un trucco sugli interni di Godot 4.7.2.

Rifare: `controlli/confronto/giro.sh "metodo=celle vista=casa"` (parole in testa a `gara.gd`), poi `misura.py foto|moto|vetri|msaa` e `foglio.py`.
