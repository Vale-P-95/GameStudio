# Registro delle misure sul PC

Generato da `python3 tools/misure/registro.py genera`: non si scrive a mano. Regola in [REGOLE.md](../REGOLE.md).

PC di riferimento: GTX 1660 Super, Godot 4.7.2 Forward+. Traguardo: 16,7 ms (60 fps) in QHD nei punti peggiori (D-086).
I ms sono di scheda video; gli fps sono 1000 diviso quei ms, non fotogrammi contati.
Due giri si confrontano vista per vista: stessa scena, stesso punto, stessa luce. Cambiano anche il commit, la temperatura e la polvere nel PC: leggi la colonna dei limiti.
Le misure di prima del 29/12 (altre terre, spesso in Full HD e in altre viste) restano nelle [schede delle tecniche](../TECNICHE.md) e non sono confrontabili con queste.

## Giri

| Giro | Che cosa | Commit | Temperatura massima | Limiti di confronto |
|---|---|---|---|---|
| 2026-12-29-1-notte | Porto e riva, voce per voce | 8ba45038a | non annotata | Prima di ogni alleggerimento, prima della torre nuova e delle barche. |
| 2026-12-29-1b-acqua | Acqua e sabbia, prima e dopo | 02d6af04b | non annotata | Mediane; viste proprie, non confrontabili con A-D. |
| 2026-12-29-2-interventi | Occlusion culling, ombre delle piante, pini e ombre meno morbide | d881713b1 | 81 °C | Prove accese e spente sulla stessa versione. |
| 2026-12-29-3-porto | Porto dopo gli interventi | d881713b1 | 78 °C | Con barche e spigoli rotti, senza la torre nuova. Scheda al più 81 °C. |
| 2026-12-29-4-pomeriggio | Porto di oggi, con la torre nuova | bf6692dba | 84 °C | Torre nuova in scena (scala e materiali diversi). PC impolverato: media 77 °C, massimo 83,6 °C, 1785-1920 MHz. |

## Dove siamo

| Vista | Luce | QHD ms | QHD fps | FHD ms | FHD fps | Memoria MB | Giro |
|---|---|---|---|---|---|---|---|
| A rupe | giorno | 24,83 | 40 | 17,34 | 58 | 3000 | 2026-12-29-4-pomeriggio |
| A rupe | tramonto | 30,26 | 33 | 21,03 | 48 | 3000 | 2026-12-29-4-pomeriggio |
| B rupe | giorno | 16,73 | 60 | 11,19 | 89 | 3000 | 2026-12-29-4-pomeriggio |
| B rupe | tramonto | 20,31 | 49 | 13,52 | 74 | 3000 | 2026-12-29-4-pomeriggio |
| C porta | giorno | 14,99 | 67 | 10,12 | 99 | 3000 | 2026-12-29-4-pomeriggio |
| C porta | tramonto | 24,60 | 41 | 17,32 | 58 | 3000 | 2026-12-29-4-pomeriggio |
| D banchina | giorno | 15,19 | 66 | 10,33 | 97 | 3000 | 2026-12-29-4-pomeriggio |
| D banchina | tramonto | 20,09 | 50 | 13,23 | 76 | 3000 | 2026-12-29-4-pomeriggio |
| x16.5_y3.5_z-14.0_verso0 | giorno | 16,57 | 60 | – | – | 3016 | 2026-12-29-2-interventi |
| x16.5_y3.5_z-14.0_verso0 | tramonto | 16,28 | 61 | – | – | 3038 | 2026-12-29-2-interventi |
| x17.3_y10.5_z-29.8_verso0 | giorno | 18,43 | 54 | – | – | 3010 | 2026-12-29-2-interventi |
| x17.3_y10.5_z-29.8_verso0 | tramonto | 14,77 | 68 | – | – | 3038 | 2026-12-29-2-interventi |
| x18.0_y23.0_z-59.5_verso0 | giorno | 17,76 | 56 | – | – | 3016 | 2026-12-29-2-interventi |
| x18.0_y23.0_z-59.5_verso0 | tramonto | 14,09 | 71 | – | – | 3038 | 2026-12-29-2-interventi |
| x34.0_y3.5_z-14.5_verso0 | giorno | 18,54 | 54 | – | – | 3016 | 2026-12-29-2-interventi |
| x34.0_y3.5_z-14.5_verso0 | tramonto | 16,47 | 61 | – | – | 3038 | 2026-12-29-2-interventi |

## Che cosa pesa di più, QHD

Togliendo un elemento alla volta; vale la misura più recente di ciascuno. Le voci si sovrappongono: non si sommano.

| # | Elemento | Media ms | Massimo ms | Dove | Giro |
|---|---|---|---|---|---|
| 1 | ombre del sole | 5,30 | 11,24 | A rupe, giorno | 2026-12-29-1-notte |
| 2 | pini | 5,06 | 12,61 | A rupe, tramonto | 2026-12-29-1-notte |
| 3 | occlusione ambientale | 3,72 | 5,84 | A rupe, giorno | 2026-12-29-1-notte |
| 4 | piante basse della riva | 3,31 | 11,22 | A rupe, tramonto | 2026-12-29-1-notte |
| 5 | antialiasing | 3,20 | 4,84 | A rupe, tramonto | 2026-12-29-1-notte |
| 6 | acqua | 2,11 | 3,40 | D banchina, tramonto | 2026-12-29-1-notte |
| 7 | luci locali e loro ombre | 1,42 | 2,95 | C porta, tramonto | 2026-12-29-1-notte |
| 8 | post-effetti | 1,41 | 1,52 | D banchina, giorno | 2026-12-29-1-notte |
| 9 | Wren da vicino | 1,20 | 2,29 | C porta, tramonto | 2026-12-29-1-notte |
| 10 | luce indiretta | 1,00 | 4,66 | C porta, tramonto | 2026-12-29-1-notte |
| 11 | luce del cielo aperto e sua ombra | 0,84 | 2,99 | A rupe, tramonto | 2026-12-29-1-notte |
| 12 | riflessi | 0,72 | 1,10 | A rupe, tramonto | 2026-12-29-1-notte |
| 13 | rocce della rupe | 0,55 | 0,98 | C porta, tramonto | 2026-12-29-1-notte |
| 14 | torre | 0,46 | 1,37 | D banchina, tramonto | 2026-12-29-1-notte |
| 15 | volume e nebbia | 0,39 | 0,64 | A rupe, tramonto | 2026-12-29-1-notte |
| 16 | sole ombre delle luci locali | 0,26 | 1,22 | C porta, tramonto | 2026-12-29-1-notte |
| 17 | angolo delle pozze | 0,24 | 0,55 | D banchina, giorno | 2026-12-29-1-notte |
| 18 | gru | 0,12 | 0,56 | D banchina, tramonto | 2026-12-29-1-notte |
| 19 | massi della riva | -0,01 | 0,10 | A rupe, giorno | 2026-12-29-1-notte |
| 20 | piante | -0,06 | 0,16 | B rupe, giorno | 2026-12-29-1-notte |
| 21 | scala e scivolo | -0,27 | 0,13 | C porta, giorno | 2026-12-29-1-notte |

## Confronto fra i giri, QHD

Fra parentesi lo scarto dal giro precedente: negativo è meglio.

| Vista (ms) | 2026-12-29-1-notte | 2026-12-29-2-interventi | 2026-12-29-3-porto | 2026-12-29-4-pomeriggio |
|---|---|---|---|---|
| A rupe, giorno | 34,41 | 32,14 (-2,27) | 32,75 (+0,61) | 24,83 (-7,92) |
| A rupe, tramonto | 37,47 | 36,33 (-1,14) | 36,12 (-0,21) | 30,26 (-5,86) |
| B rupe, giorno | 22,99 | 21,63 (-1,36) | 21,92 (+0,29) | 16,73 (-5,19) |
| B rupe, tramonto | 25,03 | 24,40 (-0,63) | 24,43 (+0,03) | 20,31 (-4,12) |
| C porta, giorno | 17,88 | 16,53 (-1,35) | 16,62 (+0,09) | 14,99 (-1,63) |
| C porta, tramonto | 25,40 | 23,92 (-1,48) | 24,88 (+0,96) | 24,60 (-0,28) |
| D banchina, giorno | 18,12 | 16,85 (-1,27) | 16,83 (-0,02) | 15,19 (-1,64) |
| D banchina, tramonto | 20,44 | 19,44 (-1,00) | 19,75 (+0,31) | 20,09 (+0,34) |
| x16.5_y3.5_z-14.0_verso0, giorno | – | 16,57 | – | – |
| x16.5_y3.5_z-14.0_verso0, tramonto | – | 16,28 | – | – |
| x17.3_y10.5_z-29.8_verso0, giorno | – | 18,43 | – | – |
| x17.3_y10.5_z-29.8_verso0, tramonto | – | 14,77 | – | – |
| x18.0_y23.0_z-59.5_verso0, giorno | – | 17,76 | – | – |
| x18.0_y23.0_z-59.5_verso0, tramonto | – | 14,09 | – | – |
| x34.0_y3.5_z-14.5_verso0, giorno | – | 18,54 | – | – |
| x34.0_y3.5_z-14.5_verso0, tramonto | – | 16,47 | – | – |

## Confronto fra i giri, FHD

Fra parentesi lo scarto dal giro precedente: negativo è meglio.

| Vista (ms) | 2026-12-29-1-notte | 2026-12-29-3-porto | 2026-12-29-4-pomeriggio |
|---|---|---|---|
| A rupe, giorno | 22,77 | 22,06 (-0,71) | 17,34 (-4,72) |
| A rupe, tramonto | 25,36 | 24,31 (-1,05) | 21,03 (-3,28) |
| B rupe, giorno | 14,57 | 14,30 (-0,27) | 11,19 (-3,11) |
| B rupe, tramonto | 16,20 | 15,88 (-0,32) | 13,52 (-2,36) |
| C porta, giorno | 11,65 | 11,00 (-0,65) | 10,12 (-0,88) |
| C porta, tramonto | 18,35 | 17,27 (-1,08) | 17,32 (+0,05) |
| D banchina, giorno | 11,87 | 11,32 (-0,55) | 10,33 (-0,99) |
| D banchina, tramonto | 13,82 | 13,22 (-0,60) | 13,23 (+0,01) |

## Cambi provati

Positivo: il cambio fa risparmiare. «Come prima» rimette il lavoro vecchio: negativo è ciò che il gioco risparmia oggi.

| Giro | Ris. | Cambio | Media ms | Min | Max |
|---|---|---|---|---|---|
| 2026-12-29-2-interventi | QHD | occlusion culling | -0,53 | -1,18 | 0,02 |
| 2026-12-29-2-interventi | QHD | ombre intere delle piante basse | -0,21 | -0,88 | 0,14 |
| 2026-12-29-2-interventi | QHD | ombre dei pini | 0,14 | -0,09 | 0,41 |
| 2026-12-29-2-interventi | QHD | bordi sfumati dei pini | 1,91 | -0,12 | 9,60 |
| 2026-12-29-2-interventi | QHD | ombre un po' meno morbide | 1,68 | 0,16 | 4,68 |

## Porto e riva, voce per voce (2026-12-29-1-notte)

Stanze, Full HD e QHD, fps medi:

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

## Acqua e sabbia, prima e dopo (2026-12-29-1b-acqua)

Acqua, ms di scheda video in QHD:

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

## Porto di oggi, con la torre nuova (2026-12-29-4-pomeriggio)

Risparmio per cambio, ms di scheda video su 18 viste in QHD (dal file del giro).

| Voce | Media | Min | Max |
|---|---|---|---|
| pini che colorano anche il nascosto | -0,844 | -5,574 | +0,082 |
| ombre di giorno morbide come prima | -0,868 | -3,064 | +0,113 |
| torre | +0,420 | -0,012 | +2,261 |
| schiuma e bagnato con le scorciatoie | +0,064 | -0,036 | +0,287 |
| bagnato solo dove serve | +0,026 | -0,119 | +0,249 |
| sabbia con le scorciatoie | +0,002 | -0,140 | +0,170 |
| 48 orme, sabbia di prima | -0,261 | -1,062 | +0,255 |
| sabbia con le scorciatoie e 48 orme | +0,019 | -0,065 | +0,191 |
| sagome d'ombra più semplici | -0,004 | -0,146 | +0,088 |
| sagome d'ombra molto più semplici | +0,023 | -0,125 | +0,133 |

## Regolarità camminando

Nessun giro ancora. La prova è `tools/godot/harbour_walk.tscn`.
