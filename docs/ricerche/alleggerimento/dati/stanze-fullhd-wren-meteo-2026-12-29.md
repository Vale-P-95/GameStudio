# Stanze, Full HD, Wren definitivo e meteo (29/12/2026)

GTX 1660 Super, versione 8ba45038a. Tempi in ms di scheda video. Obiettivo 60 fps = 16,7 ms.

## Porto e riva, tutto acceso (giorno / tramonto)

| Punto | QHD | Full HD |
|---|---|---|
| A rupe (-12; 23; -52) | 34,41 / 37,47 | 22,77 / 25,36 |
| B rupe (3,9; 23; -52,1) | 22,99 / 25,03 | 14,57 / 16,20 |
| C porta (25,5; 5; -12,9) | 17,88 / 25,40 | 11,65 / 18,35 |
| D banchina (19; 3,5; -4,2) | 18,12 / 20,44 | 11,87 / 13,82 |
| riva (38; 0,1; 12) | – | 14,64 / 14,64 |
| riva (27,8; 0,1; 13) | – | 17,88 / 18,82 |
| riva dall'alto (-15,5; 23; -51,7) | – | 22,67 / 25,85 |

## Stanze (fps medi)

| Vista | QHD 12:30 | QHD 18:24 | Full HD 12:30 | Full HD 18:24 | Triangoli nelle ombre 18:24 (M) |
|---|---|---|---|---|---|
| casa, fuoco | 49,6 | 60,7 | 72,4 | 88,2 | 3,0 |
| casa, finestre | 50,9 | 56,3 | 74,6 | 80,7 | 5,6 |
| rimessa, fondo | 49,1 | 53,6 | 72,0 | 78,5 | 4,6 |
| rimessa, mare | 52,2 | 45,9 | 76,3 | 63,2 | 14,9 |
| loggia, ovest | 54,2 | 50,2 | 78,9 | 71,1 | 7,3 |
| loggia, mare | 51,7 | 42,2 | 75,2 | 57,5 | 17,1 |
| locanda, camino | 53,7 | 65,4 | 77,7 | 93,4 | 4,8 |
| locanda, mare | 49,9 | 58,8 | 70,9 | 81,5 | 6,2 |

## Stanze, risparmio togliendo ogni voce (QHD, 18:24)

Rumore: «tutto acceso di nuovo» differisce di 0,5 ms nella rimessa e 0,05 nella casa.

| Voce tolta | Rimessa verso il mare (21,46) | Casa verso le finestre (17,32) |
|---|---|---|
| materiali delle stanze | 3,58 | 4,93 |
| ombre del sole | 3,42 | 0,79 |
| occlusione ambientale | 2,30 | 3,21 |
| antialiasing | 2,11 | 1,79 |
| FSR 2 qualità | 2,13 | 1,68 |
| luci locali e loro ombre | 1,76 | -0,09 |
| post-effetti | 1,50 | 1,25 |
| morbidezza delle ombre | 1,31 | 0,87 |
| acqua | 1,12 | -0,04 |
| Wren da vicino | 1,11 | 1,27 |
| ombra del fuoco | 1,00 | 1,54 |
| sagome d'ombra delle stanze | 0,91 | 0,97 |
| ombra del cielo aperto | 0,48 | 0,11 |

## Wren definitivo

- Nel porto, al posto di quello di oggi, fermo in posa: da -0,31 a +0,29 ms nei 12 confronti, sia QHD sia Full HD. Un solo fotogramma isolato da 61 ms (QHD, giorno, porta), da ricontrollare.
- Da solo, vuoto escluso, memoria video: 601 MB in QHD, 504 in Full HD.

| Distanza, QHD | Wren di prima | Definitivo |
|---|---|---|
| primo piano | 1,09 | 4,45 |
| dialogo | 0,67 | 2,59 |
| gioco | 0,36 | 0,51 |
| lontano | 0,30 | 0,33 |

In primo piano: la luce sotto la pelle vale circa 1,1 ms, le punte sfumate dei capelli 0,6, le ombre del sole 0,4.

## Meteo (banchina / cielo / spiaggia)

| Tempo | QHD | Full HD |
|---|---|---|
| sereno | 17,71 / 13,04 / 23,53 | 12,24 / 8,70 / 16,85 |
| tramonto | 21,24 / 14,99 / 25,65 | 14,62 / 10,23 / 18,35 |
| coperto | 19,69 / 14,33 / 25,36 | 13,36 / 9,53 / 17,82 |
| foschia | 19,12 / 14,20 / 25,00 | 13,35 / 9,01 / 17,70 |
| pioggia | 23,19 / 16,45 / 27,99 | 15,44 / 10,73 / 19,23 |
| pioggia senza bagnato | 19,62 / 14,39 / 25,29 | 13,64 / 9,76 / 17,82 |

Della pioggia pesa solo il bagnato delle superfici (2,1-3,6 ms in QHD); gocce, schizzi e gronde stanno nel rumore, i veli valgono circa 1 ms.
