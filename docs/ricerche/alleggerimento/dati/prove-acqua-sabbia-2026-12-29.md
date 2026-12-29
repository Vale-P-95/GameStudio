# Porto: prove di alleggerimento, acqua e sabbia (29/12/2026)

GTX 1660 Super, ms di scheda video, con pause di raffreddamento: nessun rallentamento per il calore.

## Prove di alleggerimento (3e8926025)

Quanto si guadagna con ogni cambio; per l'occlusion culling quanto fa guadagnare tenerlo acceso. Rumore circa 0,3 ms.
A, B rupe; C porta; D banchina; E casa; F rimessa; G loggia; H locanda (nome delle stanze dedotto dalle coordinate).

### 2560 × 1440

| Vista | Totale | Filtro ombre meno pieno | Focolare con ombra ferma | Ombre del sole fino a 90 m | Occlusion culling acceso |
|---|---|---|---|---|---|
| A giorno | 34,13 | 4,40 | 0,19 | -0,45 | 0,05 |
| B giorno | 22,81 | 2,59 | 0,02 | -0,06 | 0,02 |
| C giorno | 17,20 | 1,44 | 0,07 | -0,07 | 0,64 |
| D giorno | 17,28 | 1,55 | -0,03 | -0,03 | 0,71 |
| E giorno | 19,31 | 1,47 | -0,07 | -0,15 | 0,50 |
| F giorno | 19,37 | 1,54 | -0,04 | 0,12 | 0,77 |
| G giorno | 17,33 | 1,57 | 0,36 | -0,06 | 1,37 |
| H giorno | 18,27 | 1,51 | 0,01 | -0,15 | -0,09 |
| A tramonto | 37,36 | -0,66 | 0,25 | -0,42 | -0,02 |
| B tramonto | 24,98 | 2,83 | 0,28 | -0,20 | -0,19 |
| C tramonto | 24,75 | 1,72 | -0,08 | 0,43 | 0,67 |
| D tramonto | 19,77 | 1,44 | -0,08 | -0,07 | 0,76 |
| E tramonto | 15,40 | 0,22 | 0,06 | 0,07 | 0,51 |
| F tramonto | 17,18 | 0,35 | 0,14 | 0,10 | 0,81 |
| G tramonto | 16,87 | 0,22 | 0,29 | -0,03 | 1,21 |
| H tramonto | 14,52 | 0,18 | 0,03 | -0,13 | 0,09 |

### 1920 × 1080

| Vista | Totale | Filtro ombre meno pieno | Focolare con ombra ferma | Ombre del sole fino a 90 m | Occlusion culling acceso |
|---|---|---|---|---|---|
| A giorno | 22,55 | 2,70 | 0,15 | -0,54 | 0,22 |
| B giorno | 14,45 | 1,50 | -0,01 | -0,12 | 0,14 |
| C giorno | 10,98 | 0,85 | -0,01 | -0,20 | 0,73 |
| D giorno | 11,20 | 1,00 | 0,04 | -0,02 | 0,67 |
| E giorno | 12,80 | 0,93 | -0,05 | -0,19 | 0,58 |
| F giorno | 13,18 | 0,95 | -0,01 | 0,13 | 0,76 |
| G giorno | 11,65 | 0,93 | 0,31 | 0,06 | 1,15 |
| H giorno | 12,18 | 0,91 | -0,01 | -0,34 | 0,13 |
| A tramonto | 25,27 | 2,84 | 0,00 | -0,40 | 0,17 |
| B tramonto | 16,08 | 1,72 | 0,01 | -0,21 | 0,10 |
| C tramonto | 17,11 | 0,93 | -0,01 | 0,34 | 0,65 |
| D tramonto | 12,98 | 1,04 | 0,05 | -0,03 | 0,66 |
| E tramonto | 10,16 | 0,18 | 0,05 | 0,04 | 0,51 |
| F tramonto | 11,37 | 0,11 | -0,01 | -0,11 | 0,77 |
| G tramonto | 11,51 | 0,11 | 0,19 | -0,08 | 1,19 |
| H tramonto | 9,72 | 0,14 | 0,02 | -0,13 | 0,08 |

Il -0,66 di A al tramonto in QHD è un disturbo (fotogramma da 46 ms): in Full HD lo stesso punto guadagna 2,84. Prima di toccare il filtro va confrontata l'immagine.

## Acqua, prima e dopo (02d6af04b, QHD, mediana)

| Vista | Senza mare | Prima | Dopo | Differenza | di cui bagnato |
|---|---|---|---|---|---|
| tramonto, acqua da vicino | 14,70 | 17,83 | 22,49 | +4,66 | 5,42 |
| tramonto, mare aperto | 13,26 | 16,15 | 20,47 | +4,32 | 3,37 |
| tramonto, riva e torre | 15,23 | 16,62 | 18,86 | +2,24 | 1,76 |
| tramonto, spiaggia bagnata | 13,79 | 14,21 | 20,44 | +6,23 | 4,59 |
| giorno, acqua da vicino | 13,16 | 15,95 | 20,53 | +4,58 | 3,48 |
| giorno, mare aperto | 11,84 | 15,22 | 19,76 | +4,54 | 4,54 |
| giorno, riva e torre | 14,25 | 15,36 | 19,20 | +3,84 | 2,60 |
| giorno, spiaggia bagnata | 13,16 | 13,56 | 20,06 | +6,50 | 5,91 |

Con Wren in acqua: tramonto 13,50 → 16,80, giorno 12,88 → 17,69. Memoria uguale, 2403 MB.

## Sabbia, prima e dopo (c0583bdcc, QHD, mediana)

| Vista | Prima | Dopo | Differenza |
|---|---|---|---|
| tramonto, acqua da vicino | 21,84 | 23,97 | +2,13 |
| tramonto, mare aperto | 19,41 | 22,65 | +3,24 |
| tramonto, riva e torre | 20,05 | 22,04 | +1,99 |
| tramonto, spiaggia bagnata | 19,95 | 23,99 | +4,04 |
| giorno, acqua da vicino | 19,51 | 20,66 | +1,15 |
| giorno, mare aperto | 18,80 | 20,05 | +1,25 |
| giorno, riva e torre | 18,60 | 19,57 | +0,97 |
| giorno, spiaggia bagnata | 19,01 | 21,47 | +2,46 |
| tramonto, Wren in acqua | 17,00 | 22,51 | +5,51 |
| giorno, Wren in acqua | 16,68 | 20,73 | +4,05 |

Memoria: +54 MB.
