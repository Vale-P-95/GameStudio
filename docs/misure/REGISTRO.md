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
| 2026-12-29-5a-base | Porto di sera, voce per voce, e camminata | b7c4fa1fd | 82 °C | PC impolverato. CPU: temperatura non registrata. È il «prima» della pulizia: si ripete identico dopo. Al tramonto la voce «luce indiretta» è in realtà delle lanterne (E-285). |
| 2026-12-29-5b-ombre | Chi costa nelle ombre del sole | 96ae4f109 | 82 °C | PC impolverato. CPU: temperatura non registrata. |
| 2026-12-29-5c-foglie | Foglie ritagliate e piante piccole | 0a0025db0 | 82 °C | PC impolverato. CPU: temperatura non registrata. |
| 2026-12-29-5d-limite | Limite a 30 fps con v-sync, camminata al tramonto | 96ae4f109 | 79 °C | PC impolverato. CPU: temperatura non registrata. |
| 2026-12-29-5e-zone | Orti, corderia e vedetta | 9a9793103 | 81 °C | PC impolverato. CPU: temperatura non registrata. Un primo giro fermato a 88,2 °C: 5 minuti senza pause per un errore della prova (E-282), dati scartati. |
| 2026-12-29-5f-dopo | Porto dopo gli alleggerimenti, risoluzione piena, e FSR 2 a quattro scale | 9a9793103 | 82 °C | PC impolverato. CPU: temperatura non registrata. In più rispetto al giro di base: orti, corderia e vedetta in scena. |
| 2026-12-29-5g-gioco | Come si gioca adesso: alleggerimenti e FSR 2 al 67% | 9a9793103 | non annotata | PC impolverato. CPU: temperatura non registrata. Stesso giro di 5f; l'immagine è ricostruita da 1715 × 965 (QHD) e 1286 × 724 (Full HD), quindi non è a pari risoluzione con i giri di prima. |

## Temperature, uso e consumo

Media / massimo mentre la scheda video lavora (uso oltre il 50%). «–»: non registrato.

| Giro | GPU °C | CPU °C | GPU % | CPU % | GPU W | GPU MHz | CPU MHz | Memoria video MB | RAM MB |
|---|---|---|---|---|---|---|---|---|---|
| 2026-12-29-5a-base | 77 / 82 | – | 94 / 100 | – | 115 / 129 | 1849 / 1890 | – | 4454 / 4933 | – |
| 2026-12-29-5b-ombre | 77 / 82 | – | 90 / 100 | – | 112 / 130 | 1849 / 1905 | – | 4344 / 5334 | – |
| 2026-12-29-5c-foglie | 77 / 82 | – | 88 / 100 | – | 107 / 128 | 1852 / 1905 | – | 4194 / 4400 | – |
| 2026-12-29-5e-zone | 76 / 81 | – | 91 / 100 | 9 / 18 | 115 / 127 | 1851 / 1905 | 4256 / 4292 | 4574 / 4625 | 10476 / 10647 |
| 2026-12-29-5f-dopo | 77 / 82 | – | 92 / 100 | 9 / 23 | 117 / 129 | 1849 / 1905 | 4250 / 4280 | 4714 / 5192 | 11726 / 12150 |

## Dove siamo

| Vista | Luce | QHD ms | QHD fps | FHD ms | FHD fps | Memoria MB | Giro |
|---|---|---|---|---|---|---|---|
| A rupe | giorno | 18,23 | 55 | 13,24 | 76 | 3056 | 2026-12-29-5g-gioco |
| A rupe | tramonto | 20,70 | 48 | 14,84 | 67 | 3056 | 2026-12-29-5g-gioco |
| B rupe | giorno | 13,00 | 77 | 8,91 | 112 | 3056 | 2026-12-29-5g-gioco |
| B rupe | tramonto | 14,37 | 70 | 10,13 | 99 | 3056 | 2026-12-29-5g-gioco |
| C porta | giorno | 11,88 | 84 | 8,17 | 122 | 3056 | 2026-12-29-5g-gioco |
| C porta | tramonto | 18,66 | 54 | 13,47 | 74 | 3056 | 2026-12-29-5g-gioco |
| D banchina | giorno | 11,39 | 88 | 7,76 | 129 | 3056 | 2026-12-29-5g-gioco |
| D banchina | tramonto | 13,81 | 72 | 9,35 | 107 | 3056 | 2026-12-29-5g-gioco |
| x-21.5_y23.3_z-48.5_verso63 | giorno | 21,85 | 46 | 14,89 | 67 | 3459 | 2026-12-29-5e-zone |
| x-21.5_y23.3_z-48.5_verso63 | tramonto | 25,93 | 39 | 17,41 | 57 | 3459 | 2026-12-29-5e-zone |
| x16.5_y3.5_z-14.0_verso0 | giorno | 16,57 | 60 | – | – | 3016 | 2026-12-29-2-interventi |
| x16.5_y3.5_z-14.0_verso0 | tramonto | 16,28 | 61 | – | – | 3038 | 2026-12-29-2-interventi |
| x17.3_y10.5_z-29.8_verso0 | giorno | 18,43 | 54 | – | – | 3010 | 2026-12-29-2-interventi |
| x17.3_y10.5_z-29.8_verso0 | tramonto | 14,77 | 68 | – | – | 3038 | 2026-12-29-2-interventi |
| x18.0_y23.0_z-59.5_verso0 | giorno | 17,76 | 56 | – | – | 3016 | 2026-12-29-2-interventi |
| x18.0_y23.0_z-59.5_verso0 | tramonto | 14,09 | 71 | – | – | 3038 | 2026-12-29-2-interventi |
| x32.0_y23.0_z-53.6_verso251 | giorno | 14,98 | 67 | 10,31 | 97 | 3459 | 2026-12-29-5e-zone |
| x32.0_y23.0_z-53.6_verso251 | tramonto | 18,58 | 54 | 12,80 | 78 | 3459 | 2026-12-29-5e-zone |
| x34.0_y3.5_z-14.5_verso0 | giorno | 18,54 | 54 | – | – | 3016 | 2026-12-29-2-interventi |
| x34.0_y3.5_z-14.5_verso0 | tramonto | 16,47 | 61 | – | – | 3038 | 2026-12-29-2-interventi |
| x36.0_y19.0_z-45.0_verso281 | giorno | 14,46 | 69 | 9,93 | 101 | 3459 | 2026-12-29-5e-zone |
| x36.0_y19.0_z-45.0_verso281 | tramonto | 16,73 | 60 | 11,27 | 89 | 3459 | 2026-12-29-5e-zone |
| x6.9_y17.0_z-34.5_verso0 | giorno | 15,07 | 66 | 10,82 | 92 | 3459 | 2026-12-29-5e-zone |
| x6.9_y17.0_z-34.5_verso0 | tramonto | 17,04 | 59 | 11,79 | 85 | 3459 | 2026-12-29-5e-zone |

## Che cosa pesa di più, QHD

Togliendo un elemento alla volta; vale la misura più recente di ciascuno. Le voci si sovrappongono: non si sommano.

| # | Elemento | Media ms | Massimo ms | Dove | Giro |
|---|---|---|---|---|---|
| 1 | ombre del sole | 3,56 | 5,54 | A rupe, giorno | 2026-12-29-5a-base |
| 2 | occlusione ambientale | 3,55 | 5,78 | A rupe, tramonto | 2026-12-29-5a-base |
| 3 | antialiasing | 2,86 | 4,65 | A rupe, tramonto | 2026-12-29-5a-base |
| 4 | piante basse della riva | 2,86 | 10,39 | A rupe, tramonto | 2026-12-29-5a-base |
| 5 | pini | 2,61 | 7,20 | A rupe, tramonto | 2026-12-29-5a-base |
| 6 | acqua | 1,93 | 2,96 | D banchina, tramonto | 2026-12-29-5a-base |
| 7 | luce del cielo aperto e sua ombra | 1,79 | 5,26 | A rupe, tramonto | 2026-12-29-5a-base |
| 8 | post-effetti | 1,41 | 1,53 | A rupe, tramonto | 2026-12-29-5a-base |
| 9 | Wren da vicino | 1,33 | 3,30 | C porta, tramonto | 2026-12-29-5a-base |
| 10 | luci locali e loro ombre | 1,31 | 2,75 | C porta, tramonto | 2026-12-29-5a-base |
| 11 | luce indiretta | 1,11 | 5,00 | C porta, tramonto | 2026-12-29-5a-base |
| 12 | riflessi | 0,67 | 1,01 | A rupe, giorno | 2026-12-29-5a-base |
| 13 | torre | 0,38 | 1,57 | D banchina, tramonto | 2026-12-29-5a-base |
| 14 | volume e nebbia | 0,34 | 0,61 | A rupe, giorno | 2026-12-29-5a-base |
| 15 | rocce della rupe | 0,26 | 0,72 | C porta, tramonto | 2026-12-29-5a-base |
| 16 | sole ombre delle luci locali | 0,23 | 0,95 | C porta, giorno | 2026-12-29-5a-base |
| 17 | angolo delle pozze | 0,15 | 0,48 | C porta, tramonto | 2026-12-29-5a-base |
| 18 | gru | 0,12 | 0,47 | D banchina, tramonto | 2026-12-29-5a-base |
| 19 | massi della riva | 0,03 | 0,12 | B rupe, tramonto | 2026-12-29-5a-base |
| 20 | piante | 0,01 | 0,11 | A rupe, giorno | 2026-12-29-5a-base |
| 21 | scala e scivolo | -0,27 | 0,12 | C porta, giorno | 2026-12-29-5a-base |

## Che cosa pesa di più, FHD

Togliendo un elemento alla volta; vale la misura più recente di ciascuno. Le voci si sovrappongono: non si sommano.

| # | Elemento | Media ms | Massimo ms | Dove | Giro |
|---|---|---|---|---|---|
| 1 | ombre del sole | 2,57 | 3,98 | A rupe, giorno | 2026-12-29-5a-base |
| 2 | piante basse della riva | 2,26 | 7,79 | A rupe, tramonto | 2026-12-29-5a-base |
| 3 | occlusione ambientale | 2,15 | 3,47 | A rupe, giorno | 2026-12-29-5a-base |
| 4 | antialiasing | 1,93 | 3,16 | A rupe, tramonto | 2026-12-29-5a-base |
| 5 | pini | 1,72 | 4,66 | A rupe, tramonto | 2026-12-29-5a-base |
| 6 | acqua | 1,24 | 2,05 | D banchina, tramonto | 2026-12-29-5a-base |
| 7 | luce del cielo aperto e sua ombra | 1,23 | 3,52 | A rupe, tramonto | 2026-12-29-5a-base |
| 8 | Wren da vicino | 0,89 | 2,60 | C porta, tramonto | 2026-12-29-5a-base |
| 9 | luci locali e loro ombre | 0,87 | 2,11 | C porta, tramonto | 2026-12-29-5a-base |
| 10 | post-effetti | 0,81 | 0,95 | D banchina, tramonto | 2026-12-29-5a-base |
| 11 | luce indiretta | 0,79 | 3,75 | C porta, tramonto | 2026-12-29-5a-base |
| 12 | riflessi | 0,41 | 0,57 | A rupe, tramonto | 2026-12-29-5a-base |
| 13 | torre | 0,29 | 1,17 | D banchina, tramonto | 2026-12-29-5a-base |
| 14 | rocce della rupe | 0,22 | 0,75 | C porta, tramonto | 2026-12-29-5a-base |
| 15 | volume e nebbia | 0,22 | 0,37 | A rupe, tramonto | 2026-12-29-5a-base |
| 16 | sole ombre delle luci locali | 0,20 | 0,74 | C porta, tramonto | 2026-12-29-5a-base |
| 17 | angolo delle pozze | 0,14 | 0,49 | D banchina, tramonto | 2026-12-29-5a-base |
| 18 | gru | 0,09 | 0,52 | D banchina, tramonto | 2026-12-29-5a-base |
| 19 | massi della riva | 0,01 | 0,12 | D banchina, tramonto | 2026-12-29-5a-base |
| 20 | piante | -0,01 | 0,10 | D banchina, tramonto | 2026-12-29-5a-base |
| 21 | scala e scivolo | -0,11 | 0,20 | C porta, tramonto | 2026-12-29-5a-base |

## Confronto fra i giri, QHD

Fra parentesi lo scarto dal giro precedente: negativo è meglio.

| Vista (ms) | 2026-12-29-1-notte | 2026-12-29-2-interventi | 2026-12-29-3-porto | 2026-12-29-4-pomeriggio | 2026-12-29-5a-base | 2026-12-29-5e-zone | 2026-12-29-5f-dopo | 2026-12-29-5g-gioco |
|---|---|---|---|---|---|---|---|---|
| A rupe, giorno | 34,41 | 32,14 (-2,27) | 32,75 (+0,61) | 24,83 (-7,92) | 24,79 (-0,04) | – | 24,56 (-0,23) | 18,23 (-6,33) |
| A rupe, tramonto | 37,47 | 36,33 (-1,14) | 36,12 (-0,21) | 30,26 (-5,86) | 30,85 (+0,59) | – | 29,45 (-1,40) | 20,70 (-8,75) |
| B rupe, giorno | 22,99 | 21,63 (-1,36) | 21,92 (+0,29) | 16,73 (-5,19) | 16,94 (+0,21) | – | 16,73 (-0,21) | 13,00 (-3,73) |
| B rupe, tramonto | 25,03 | 24,40 (-0,63) | 24,43 (+0,03) | 20,31 (-4,12) | 20,48 (+0,17) | – | 19,23 (-1,25) | 14,37 (-4,86) |
| C porta, giorno | 17,88 | 16,53 (-1,35) | 16,62 (+0,09) | 14,99 (-1,63) | 15,24 (+0,25) | – | 15,22 (-0,02) | 11,88 (-3,34) |
| C porta, tramonto | 25,40 | 23,92 (-1,48) | 24,88 (+0,96) | 24,60 (-0,28) | 24,70 (+0,10) | – | 24,75 (+0,05) | 18,66 (-6,09) |
| D banchina, giorno | 18,12 | 16,85 (-1,27) | 16,83 (-0,02) | 15,19 (-1,64) | 15,13 (-0,06) | – | 15,13 (+0,00) | 11,39 (-3,74) |
| D banchina, tramonto | 20,44 | 19,44 (-1,00) | 19,75 (+0,31) | 20,09 (+0,34) | 19,51 (-0,58) | – | 19,50 (-0,01) | 13,81 (-5,69) |
| x-21.5_y23.3_z-48.5_verso63, giorno | – | – | – | – | – | 21,85 | – | – |
| x-21.5_y23.3_z-48.5_verso63, tramonto | – | – | – | – | – | 25,93 | – | – |
| x16.5_y3.5_z-14.0_verso0, giorno | – | 16,57 | – | – | – | – | – | – |
| x16.5_y3.5_z-14.0_verso0, tramonto | – | 16,28 | – | – | – | – | – | – |
| x17.3_y10.5_z-29.8_verso0, giorno | – | 18,43 | – | – | – | – | – | – |
| x17.3_y10.5_z-29.8_verso0, tramonto | – | 14,77 | – | – | – | – | – | – |
| x18.0_y23.0_z-59.5_verso0, giorno | – | 17,76 | – | – | – | – | – | – |
| x18.0_y23.0_z-59.5_verso0, tramonto | – | 14,09 | – | – | – | – | – | – |
| x32.0_y23.0_z-53.6_verso251, giorno | – | – | – | – | – | 14,98 | – | – |
| x32.0_y23.0_z-53.6_verso251, tramonto | – | – | – | – | – | 18,58 | – | – |
| x34.0_y3.5_z-14.5_verso0, giorno | – | 18,54 | – | – | – | – | – | – |
| x34.0_y3.5_z-14.5_verso0, tramonto | – | 16,47 | – | – | – | – | – | – |
| x36.0_y19.0_z-45.0_verso281, giorno | – | – | – | – | – | 14,46 | – | – |
| x36.0_y19.0_z-45.0_verso281, tramonto | – | – | – | – | – | 16,73 | – | – |
| x6.9_y17.0_z-34.5_verso0, giorno | – | – | – | – | – | 15,07 | – | – |
| x6.9_y17.0_z-34.5_verso0, tramonto | – | – | – | – | – | 17,04 | – | – |

## Confronto fra i giri, FHD

Fra parentesi lo scarto dal giro precedente: negativo è meglio.

| Vista (ms) | 2026-12-29-1-notte | 2026-12-29-3-porto | 2026-12-29-4-pomeriggio | 2026-12-29-5a-base | 2026-12-29-5e-zone | 2026-12-29-5f-dopo | 2026-12-29-5g-gioco |
|---|---|---|---|---|---|---|---|
| A rupe, giorno | 22,77 | 22,06 (-0,71) | 17,34 (-4,72) | 17,32 (-0,02) | – | 17,07 (-0,25) | 13,24 (-3,83) |
| A rupe, tramonto | 25,36 | 24,31 (-1,05) | 21,03 (-3,28) | 21,24 (+0,21) | – | 20,18 (-1,06) | 14,84 (-5,34) |
| B rupe, giorno | 14,57 | 14,30 (-0,27) | 11,19 (-3,11) | 11,21 (+0,02) | – | 11,11 (-0,10) | 8,91 (-2,20) |
| B rupe, tramonto | 16,20 | 15,88 (-0,32) | 13,52 (-2,36) | 13,65 (+0,13) | – | 13,21 (-0,44) | 10,13 (-3,08) |
| C porta, giorno | 11,65 | 11,00 (-0,65) | 10,12 (-0,88) | 10,22 (+0,10) | – | 10,15 (-0,07) | 8,17 (-1,98) |
| C porta, tramonto | 18,35 | 17,27 (-1,08) | 17,32 (+0,05) | 17,40 (+0,08) | – | 17,19 (-0,21) | 13,47 (-3,72) |
| D banchina, giorno | 11,87 | 11,32 (-0,55) | 10,33 (-0,99) | 10,22 (-0,11) | – | 10,18 (-0,04) | 7,76 (-2,42) |
| D banchina, tramonto | 13,82 | 13,22 (-0,60) | 13,23 (+0,01) | 13,26 (+0,03) | – | 13,06 (-0,20) | 9,35 (-3,71) |
| x-21.5_y23.3_z-48.5_verso63, giorno | – | – | – | – | 14,89 | – | – |
| x-21.5_y23.3_z-48.5_verso63, tramonto | – | – | – | – | 17,41 | – | – |
| x32.0_y23.0_z-53.6_verso251, giorno | – | – | – | – | 10,31 | – | – |
| x32.0_y23.0_z-53.6_verso251, tramonto | – | – | – | – | 12,80 | – | – |
| x36.0_y19.0_z-45.0_verso281, giorno | – | – | – | – | 9,93 | – | – |
| x36.0_y19.0_z-45.0_verso281, tramonto | – | – | – | – | 11,27 | – | – |
| x6.9_y17.0_z-34.5_verso0, giorno | – | – | – | – | 10,82 | – | – |
| x6.9_y17.0_z-34.5_verso0, tramonto | – | – | – | – | 11,79 | – | – |

## Cambi provati

Positivo: il cambio fa risparmiare. «Come prima» rimette il lavoro vecchio: negativo è ciò che il gioco risparmia oggi.

| Giro | Ris. | Cambio | Media ms | Min | Max |
|---|---|---|---|---|---|
| 2026-12-29-2-interventi | QHD | occlusion culling | -0,53 | -1,18 | 0,02 |
| 2026-12-29-2-interventi | QHD | ombre intere delle piante basse | -0,21 | -0,88 | 0,14 |
| 2026-12-29-2-interventi | QHD | ombre dei pini | 0,14 | -0,09 | 0,41 |
| 2026-12-29-2-interventi | QHD | bordi sfumati dei pini | 1,91 | -0,12 | 9,60 |
| 2026-12-29-2-interventi | QHD | ombre un po' meno morbide | 1,68 | 0,16 | 4,68 |
| 2026-12-29-5b-ombre | QHD | ombre del sole | 3,51 | 2,16 | 5,52 |
| 2026-12-29-5b-ombre | QHD | tutte le forme nelle ombre | 1,76 | 0,56 | 5,25 |
| 2026-12-29-5b-ombre | QHD | morbidezza delle ombre | 2,90 | 0,75 | 6,69 |
| 2026-12-29-5b-ombre | QHD | ombra: loggia del pesce | 0,05 | -0,15 | 0,28 |
| 2026-12-29-5b-ombre | QHD | ombra: porta del porto | 0,06 | -0,05 | 0,16 |
| 2026-12-29-5b-ombre | QHD | ombra: scala della porta | 0,01 | -0,07 | 0,12 |
| 2026-12-29-5b-ombre | QHD | ombra: rimessa delle barche | 0,02 | -0,08 | 0,22 |
| 2026-12-29-5b-ombre | QHD | ombra: case della terrazza | 0,04 | -0,08 | 0,11 |
| 2026-12-29-5b-ombre | QHD | ombra: CasaPescatori | 0,03 | -0,01 | 0,09 |
| 2026-12-29-5b-ombre | QHD | ombra: RimessaInterno | 0,15 | -0,05 | 0,73 |
| 2026-12-29-5b-ombre | QHD | ombra: LoggiaInterno | 0,20 | -0,08 | 1,18 |
| 2026-12-29-5b-ombre | QHD | ombra: LocandaInterno | 0,02 | -0,04 | 0,10 |
| 2026-12-29-5b-ombre | QHD | ombra: Stenditoi | 0,01 | -0,15 | 0,14 |
| 2026-12-29-5b-ombre | QHD | ombra: gru | -0,01 | -0,15 | 0,08 |
| 2026-12-29-5b-ombre | QHD | ombra: torre | -0,03 | -0,18 | 0,05 |
| 2026-12-29-5b-ombre | QHD | ombra: scala e scivolo | -0,06 | -0,17 | 0,07 |
| 2026-12-29-5b-ombre | QHD | ombra: Barche | -0,01 | -0,11 | 0,13 |
| 2026-12-29-5b-ombre | QHD | ombra: Wren | 0,45 | -0,13 | 2,19 |
| 2026-12-29-5b-ombre | QHD | ombra: angolo delle pozze | 0,04 | -0,19 | 0,38 |
| 2026-12-29-5b-ombre | QHD | ombra: rocce della rupe | 0,09 | -0,24 | 0,67 |
| 2026-12-29-5b-ombre | QHD | ombra: massi della riva | -0,03 | -0,29 | 0,07 |
| 2026-12-29-5b-ombre | QHD | ombra: piante basse | 0,48 | 0,03 | 1,45 |
| 2026-12-29-5b-ombre | QHD | ombra: pini | 0,13 | 0,02 | 0,47 |
| 2026-12-29-5b-ombre | QHD | ombra: rupe, prati e muro della riva | 0,07 | -0,28 | 0,20 |
| 2026-12-29-5b-ombre | QHD | ombra: pezzi grigi | 0,01 | -0,11 | 0,14 |
| 2026-12-29-5b-ombre | FHD | ombre del sole | 2,55 | 1,61 | 4,10 |
| 2026-12-29-5b-ombre | FHD | tutte le forme nelle ombre | 1,58 | 0,48 | 4,70 |
| 2026-12-29-5b-ombre | FHD | morbidezza delle ombre | 2,03 | 0,92 | 4,18 |
| 2026-12-29-5b-ombre | FHD | ombra: loggia del pesce | 0,02 | -0,10 | 0,19 |
| 2026-12-29-5b-ombre | FHD | ombra: porta del porto | 0,00 | -0,06 | 0,13 |
| 2026-12-29-5b-ombre | FHD | ombra: scala della porta | -0,02 | -0,17 | 0,12 |
| 2026-12-29-5b-ombre | FHD | ombra: rimessa delle barche | 0,03 | -0,08 | 0,11 |
| 2026-12-29-5b-ombre | FHD | ombra: case della terrazza | 0,01 | -0,07 | 0,10 |
| 2026-12-29-5b-ombre | FHD | ombra: CasaPescatori | -0,03 | -0,11 | 0,03 |
| 2026-12-29-5b-ombre | FHD | ombra: RimessaInterno | 0,10 | -0,13 | 0,64 |
| 2026-12-29-5b-ombre | FHD | ombra: LoggiaInterno | 0,20 | -0,04 | 1,03 |
| 2026-12-29-5b-ombre | FHD | ombra: LocandaInterno | -0,01 | -0,12 | 0,05 |
| 2026-12-29-5b-ombre | FHD | ombra: Stenditoi | -0,02 | -0,12 | 0,06 |
| 2026-12-29-5b-ombre | FHD | ombra: gru | -0,01 | -0,09 | 0,05 |
| 2026-12-29-5b-ombre | FHD | ombra: torre | -0,01 | -0,08 | 0,08 |
| 2026-12-29-5b-ombre | FHD | ombra: scala e scivolo | -0,01 | -0,13 | 0,04 |
| 2026-12-29-5b-ombre | FHD | ombra: Barche | -0,05 | -0,24 | 0,02 |
| 2026-12-29-5b-ombre | FHD | ombra: Wren | 0,28 | -0,10 | 1,54 |
| 2026-12-29-5b-ombre | FHD | ombra: angolo delle pozze | 0,05 | -0,17 | 0,37 |
| 2026-12-29-5b-ombre | FHD | ombra: rocce della rupe | 0,07 | -0,10 | 0,63 |
| 2026-12-29-5b-ombre | FHD | ombra: massi della riva | 0,02 | -0,20 | 0,17 |
| 2026-12-29-5b-ombre | FHD | ombra: piante basse | 0,49 | -0,00 | 1,43 |
| 2026-12-29-5b-ombre | FHD | ombra: pini | 0,16 | -0,05 | 0,45 |
| 2026-12-29-5b-ombre | FHD | ombra: rupe, prati e muro della riva | 0,07 | -0,09 | 0,35 |
| 2026-12-29-5b-ombre | FHD | ombra: pezzi grigi | -0,03 | -0,21 | 0,06 |
| 2026-12-29-5c-foglie | QHD | foglie ritagliate, piante basse | 0,26 | -0,06 | 1,00 |
| 2026-12-29-5c-foglie | QHD | foglie ritagliate, pini | 0,06 | -0,08 | 0,25 |
| 2026-12-29-5c-foglie | QHD | foglie ritagliate, tutte | 0,26 | -0,23 | 1,03 |
| 2026-12-29-5c-foglie | QHD | piante sotto 0,7 m fuori dall'ombra del cielo | 0,07 | -0,06 | 0,46 |
| 2026-12-29-5c-foglie | QHD | tutte le piante basse fuori dall'ombra del cielo | 0,11 | -0,09 | 0,74 |
| 2026-12-29-5c-foglie | FHD | foglie ritagliate, piante basse | 0,05 | -0,24 | 0,47 |
| 2026-12-29-5c-foglie | FHD | foglie ritagliate, pini | 0,02 | -0,05 | 0,16 |
| 2026-12-29-5c-foglie | FHD | foglie ritagliate, tutte | 0,07 | -0,24 | 0,52 |
| 2026-12-29-5c-foglie | FHD | piante sotto 0,7 m fuori dall'ombra del cielo | 0,06 | -0,06 | 0,35 |
| 2026-12-29-5c-foglie | FHD | tutte le piante basse fuori dall'ombra del cielo | 0,13 | -0,03 | 0,71 |
| 2026-12-29-5e-zone | QHD | orti | 0,74 | -0,06 | 2,20 |
| 2026-12-29-5e-zone | QHD | corderia | 0,07 | -0,05 | 0,33 |
| 2026-12-29-5e-zone | QHD | vedetta | 0,23 | -0,05 | 0,93 |
| 2026-12-29-5e-zone | FHD | orti | 0,57 | -0,05 | 1,63 |
| 2026-12-29-5e-zone | FHD | corderia | 0,07 | -0,04 | 0,38 |
| 2026-12-29-5e-zone | FHD | vedetta | 0,18 | -0,06 | 0,71 |
| 2026-12-29-5f-dopo | QHD | FSR 2 al 77% | 3,27 | 1,78 | 5,71 |
| 2026-12-29-5f-dopo | QHD | FSR 2 al 67% | 5,32 | 3,34 | 8,75 |
| 2026-12-29-5f-dopo | QHD | FSR 2 al 59% | 6,76 | 4,40 | 10,65 |
| 2026-12-29-5f-dopo | QHD | FSR 2 al 50% | 8,27 | 5,50 | 12,94 |
| 2026-12-29-5f-dopo | FHD | FSR 2 al 77% | 2,10 | 1,10 | 3,61 |
| 2026-12-29-5f-dopo | FHD | FSR 2 al 67% | 3,29 | 1,98 | 5,34 |
| 2026-12-29-5f-dopo | FHD | FSR 2 al 59% | 4,16 | 2,62 | 6,50 |
| 2026-12-29-5f-dopo | FHD | FSR 2 al 50% | 5,07 | 3,21 | 7,89 |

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

## Orti, corderia e vedetta (2026-12-29-5e-zone)

Memoria video di ciascuna: orti 92,6 MB, corderia 32,0 MB, vedetta 231,7 MB.

## Come si gioca adesso: alleggerimenti e FSR 2 al 67% (2026-12-29-5g-gioco)

Ombre in movimento con FSR 2 al 67% (commit 8c69e051d): con il sole che gira, i punti che vanno avanti e indietro sono al massimo 0,07 su mille in Full HD e in QHD, di giorno e al tramonto: ferme. Un gradino di morbidezza in meno farebbe risparmiare al tramonto 1,1 ms in QHD e 0,7 in Full HD, ma il bordo si stringe e si vede: scartato.

## Regolarità camminando

| Giro | Ris. | Luce | Percorso | Passaggio | Medio | p95 | p99 | Massimo | Scatti |
|---|---|---|---|---|---|---|---|---|---|
| 2026-12-29-5a-base | QHD | giorno | Dalla spiaggia alla porta | primo | 15,47 | 16,71 | 17,75 | 19,07 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Dalla spiaggia alla porta | secondo | 15,50 | 16,67 | 17,05 | 17,32 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Dalla porta alle case | primo | 15,05 | 17,35 | 17,59 | 18,28 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Dalla porta alle case | secondo | 14,92 | 17,03 | 17,42 | 17,95 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Strada delle case | primo | 11,89 | 14,01 | 14,38 | 14,52 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Strada delle case | secondo | 12,04 | 14,18 | 14,78 | 15,90 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Dalle case alla veleria | primo | 15,17 | 16,72 | 17,33 | 17,45 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Dalle case alla veleria | secondo | 15,00 | 16,40 | 17,25 | 17,78 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Dalla veleria alla locanda | primo | 15,63 | 16,97 | 17,29 | 17,39 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Dalla veleria alla locanda | secondo | 15,68 | 17,05 | 17,34 | 17,42 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Dalla locanda al ponte | primo | 16,53 | 17,58 | 17,79 | 18,18 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Dalla locanda al ponte | secondo | 16,53 | 17,36 | 18,04 | 18,12 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Uscita a piedi | primo | 13,19 | 15,18 | 16,12 | 16,41 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Uscita a piedi | secondo | 13,20 | 15,14 | 16,16 | 16,34 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Lungo la banchina | primo | 14,62 | 15,95 | 16,35 | 16,56 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Lungo la banchina | secondo | 14,58 | 15,83 | 16,36 | 16,57 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Alla rimessa | primo | 16,65 | 17,98 | 18,37 | 18,47 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Alla rimessa | secondo | 16,63 | 18,09 | 18,84 | 18,89 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Dentro la loggia | primo | 15,12 | 16,33 | 16,85 | 16,97 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Dentro la loggia | secondo | 15,01 | 16,13 | 16,77 | 16,84 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Alla torre | primo | 13,64 | 15,58 | 16,68 | 16,68 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Alla torre | secondo | 13,73 | 15,72 | 16,65 | 16,65 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Alla gru | primo | 14,02 | 17,14 | 17,30 | 17,30 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Alla gru | secondo | 14,06 | 17,20 | 17,35 | 17,35 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Dentro la casa | primo | 15,46 | 17,40 | 17,94 | 17,94 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Dentro la casa | secondo | 15,49 | 17,26 | 17,38 | 17,38 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Dentro la locanda | primo | 15,73 | 17,44 | 17,74 | 18,32 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Dentro la locanda | secondo | 15,95 | 17,55 | 18,36 | 18,89 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Attorno alla tavola della locanda | primo | 17,03 | 18,19 | 18,73 | 19,23 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Attorno alla tavola della locanda | secondo | 16,88 | 18,01 | 18,87 | 19,50 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Dietro il banco della locanda | primo | 15,43 | 16,63 | 17,10 | 17,58 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Dietro il banco della locanda | secondo | 15,43 | 16,68 | 17,03 | 17,78 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Ponte di corda | primo | 20,53 | 25,80 | 26,66 | 26,69 | 0 |
| 2026-12-29-5a-base | QHD | giorno | Ponte di corda | secondo | 20,37 | 25,82 | 26,46 | 26,51 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Dalla spiaggia alla porta | primo | 20,05 | 22,55 | 23,25 | 23,98 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Dalla spiaggia alla porta | secondo | 20,10 | 22,51 | 23,37 | 23,57 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Dalla porta alle case | primo | 18,76 | 23,07 | 23,33 | 23,45 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Dalla porta alle case | secondo | 18,72 | 23,03 | 23,37 | 23,44 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Strada delle case | primo | 14,00 | 15,91 | 16,72 | 17,10 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Strada delle case | secondo | 14,02 | 15,76 | 16,77 | 16,81 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Dalle case alla veleria | primo | 16,68 | 18,08 | 19,00 | 21,73 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Dalle case alla veleria | secondo | 16,53 | 17,95 | 18,61 | 19,08 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Dalla veleria alla locanda | primo | 17,11 | 19,15 | 19,81 | 20,17 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Dalla veleria alla locanda | secondo | 17,03 | 19,11 | 19,76 | 19,91 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Dalla locanda al ponte | primo | 19,18 | 20,89 | 21,49 | 21,59 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Dalla locanda al ponte | secondo | 19,05 | 20,76 | 21,31 | 21,82 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Uscita a piedi | primo | 14,95 | 17,05 | 17,36 | 17,63 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Uscita a piedi | secondo | 14,97 | 17,12 | 17,38 | 18,15 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Lungo la banchina | primo | 19,51 | 21,50 | 21,95 | 22,44 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Lungo la banchina | secondo | 19,58 | 21,72 | 22,18 | 22,30 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Alla rimessa | primo | 18,75 | 20,80 | 21,51 | 22,02 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Alla rimessa | secondo | 18,75 | 21,00 | 21,52 | 21,75 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Dentro la loggia | primo | 19,68 | 22,07 | 22,80 | 22,83 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Dentro la loggia | secondo | 19,50 | 21,83 | 22,50 | 22,70 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Alla torre | primo | 16,66 | 18,59 | 19,40 | 19,40 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Alla torre | secondo | 16,65 | 18,36 | 19,48 | 19,48 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Alla gru | primo | 17,93 | 22,43 | 22,82 | 22,82 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Alla gru | secondo | 17,92 | 22,20 | 23,13 | 23,13 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Dentro la casa | primo | 14,57 | 15,77 | 16,41 | 16,41 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Dentro la casa | secondo | 14,52 | 15,80 | 16,71 | 16,71 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Dentro la locanda | primo | 14,93 | 17,39 | 18,06 | 18,86 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Dentro la locanda | secondo | 14,98 | 17,64 | 18,16 | 19,11 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Attorno alla tavola della locanda | primo | 15,45 | 17,06 | 17,32 | 17,71 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Attorno alla tavola della locanda | secondo | 15,31 | 16,95 | 17,54 | 18,84 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Dietro il banco della locanda | primo | 14,59 | 16,70 | 17,04 | 17,74 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Dietro il banco della locanda | secondo | 14,66 | 16,69 | 16,80 | 17,56 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Ponte di corda | primo | 24,95 | 30,68 | 31,48 | 31,88 | 0 |
| 2026-12-29-5a-base | QHD | tramonto | Ponte di corda | secondo | 24,78 | 30,76 | 31,40 | 31,72 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Dalla spiaggia alla porta | primo | 11,00 | 13,16 | 13,32 | 13,59 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Dalla spiaggia alla porta | secondo | 10,99 | 13,11 | 13,37 | 13,69 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Dalla porta alle case | primo | 10,34 | 13,21 | 13,43 | 13,57 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Dalla porta alle case | secondo | 10,40 | 13,22 | 13,34 | 13,62 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Strada delle case | primo | 8,07 | 10,36 | 10,51 | 10,70 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Strada delle case | secondo | 8,07 | 10,28 | 10,60 | 10,74 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Dalle case alla veleria | primo | 10,09 | 12,17 | 12,62 | 13,12 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Dalle case alla veleria | secondo | 10,12 | 12,04 | 12,60 | 12,62 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Dalla veleria alla locanda | primo | 10,53 | 12,88 | 13,10 | 13,23 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Dalla veleria alla locanda | secondo | 10,55 | 12,83 | 13,20 | 13,30 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Dalla locanda al ponte | primo | 11,04 | 12,93 | 13,11 | 13,52 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Dalla locanda al ponte | secondo | 11,04 | 12,79 | 13,03 | 13,21 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Uscita a piedi | primo | 8,64 | 11,03 | 11,22 | 11,26 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Uscita a piedi | secondo | 8,65 | 11,31 | 11,51 | 11,63 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Lungo la banchina | primo | 9,85 | 11,60 | 11,90 | 15,97 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Lungo la banchina | secondo | 9,80 | 11,58 | 11,88 | 12,03 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Alla rimessa | primo | 11,55 | 13,52 | 14,00 | 14,34 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Alla rimessa | secondo | 11,53 | 13,62 | 13,86 | 14,22 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Dentro la loggia | primo | 10,29 | 12,06 | 12,35 | 12,55 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Dentro la loggia | secondo | 10,29 | 12,11 | 12,26 | 12,54 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Alla torre | primo | 8,97 | 11,44 | 11,63 | 11,63 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Alla torre | secondo | 9,00 | 11,58 | 11,90 | 11,90 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Alla gru | primo | 9,66 | 13,45 | 13,52 | 13,52 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Alla gru | secondo | 9,69 | 13,52 | 13,66 | 13,66 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Dentro la casa | primo | 10,74 | 13,04 | 13,53 | 13,53 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Dentro la casa | secondo | 10,75 | 13,00 | 13,34 | 13,34 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Dentro la locanda | primo | 11,08 | 13,30 | 13,77 | 13,96 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Dentro la locanda | secondo | 10,97 | 13,25 | 13,69 | 13,85 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Attorno alla tavola della locanda | primo | 11,93 | 13,68 | 14,47 | 14,64 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Attorno alla tavola della locanda | secondo | 11,91 | 13,71 | 14,26 | 14,33 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Dietro il banco della locanda | primo | 10,84 | 13,22 | 13,38 | 13,39 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Dietro il banco della locanda | secondo | 10,89 | 13,01 | 13,39 | 13,43 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Ponte di corda | primo | 14,25 | 17,88 | 18,40 | 18,84 | 0 |
| 2026-12-29-5a-base | FHD | giorno | Ponte di corda | secondo | 14,16 | 17,68 | 17,84 | 18,62 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Dalla spiaggia alla porta | primo | 13,99 | 15,97 | 16,34 | 17,13 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Dalla spiaggia alla porta | secondo | 14,04 | 16,06 | 16,86 | 17,07 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Dalla porta alle case | primo | 13,03 | 16,24 | 16,91 | 17,25 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Dalla porta alle case | secondo | 12,88 | 15,80 | 16,73 | 16,90 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Strada delle case | primo | 9,57 | 12,12 | 12,61 | 12,97 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Strada delle case | secondo | 9,60 | 12,15 | 12,37 | 12,57 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Dalle case alla veleria | primo | 11,21 | 13,22 | 13,82 | 17,88 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Dalle case alla veleria | secondo | 11,05 | 13,05 | 13,43 | 13,74 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Dalla veleria alla locanda | primo | 11,42 | 14,26 | 14,61 | 14,85 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Dalla veleria alla locanda | secondo | 11,44 | 14,24 | 14,64 | 14,96 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Dalla locanda al ponte | primo | 12,91 | 14,58 | 15,02 | 15,90 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Dalla locanda al ponte | secondo | 12,80 | 14,46 | 15,20 | 15,47 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Uscita a piedi | primo | 9,86 | 12,58 | 13,10 | 13,30 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Uscita a piedi | secondo | 9,89 | 12,46 | 12,71 | 13,13 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Lungo la banchina | primo | 13,46 | 15,51 | 16,98 | 17,28 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Lungo la banchina | secondo | 13,53 | 15,63 | 17,38 | 17,56 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Alla rimessa | primo | 13,15 | 15,26 | 15,92 | 16,68 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Alla rimessa | secondo | 13,19 | 15,46 | 16,12 | 16,34 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Dentro la loggia | primo | 13,70 | 15,59 | 16,46 | 16,72 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Dentro la loggia | secondo | 13,75 | 15,75 | 16,77 | 16,89 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Alla torre | primo | 10,90 | 13,06 | 13,23 | 13,23 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Alla torre | secondo | 10,97 | 13,22 | 13,49 | 13,49 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Alla gru | primo | 12,42 | 15,76 | 16,71 | 16,71 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Alla gru | secondo | 12,34 | 15,80 | 16,84 | 16,84 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Dentro la casa | primo | 9,91 | 11,75 | 12,19 | 12,19 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Dentro la casa | secondo | 9,96 | 11,85 | 12,11 | 12,11 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Dentro la locanda | primo | 10,70 | 13,44 | 14,54 | 15,00 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Dentro la locanda | secondo | 10,71 | 13,52 | 14,27 | 14,45 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Attorno alla tavola della locanda | primo | 10,94 | 12,92 | 13,87 | 13,94 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Attorno alla tavola della locanda | secondo | 10,88 | 12,83 | 13,57 | 13,61 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Dietro il banco della locanda | primo | 10,69 | 13,54 | 13,87 | 13,95 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Dietro il banco della locanda | secondo | 10,68 | 13,72 | 13,82 | 14,47 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Ponte di corda | primo | 17,15 | 21,15 | 22,25 | 22,52 | 0 |
| 2026-12-29-5a-base | FHD | tramonto | Ponte di corda | secondo | 17,47 | 22,68 | 23,70 | 23,93 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Dalla spiaggia alla porta | primo | 33,33 | 33,68 | 34,12 | 35,44 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Dalla spiaggia alla porta | secondo | 33,33 | 33,62 | 33,79 | 34,19 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Dalla porta alle case | primo | 33,33 | 33,99 | 34,53 | 34,94 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Dalla porta alle case | secondo | 33,33 | 33,77 | 35,09 | 36,54 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Strada delle case | primo | 33,33 | 33,65 | 33,94 | 34,03 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Strada delle case | secondo | 33,33 | 33,72 | 33,98 | 34,23 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Dalle case alla veleria | primo | 33,33 | 33,68 | 33,97 | 34,30 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Dalle case alla veleria | secondo | 33,33 | 33,72 | 34,01 | 34,19 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Dalla veleria alla locanda | primo | 33,33 | 33,64 | 33,80 | 34,09 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Dalla veleria alla locanda | secondo | 33,33 | 33,68 | 33,90 | 34,45 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Dalla locanda al ponte | primo | 33,33 | 33,63 | 33,68 | 33,72 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Dalla locanda al ponte | secondo | 33,33 | 33,72 | 33,83 | 33,90 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Uscita a piedi | primo | 33,33 | 33,61 | 33,72 | 33,77 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Uscita a piedi | secondo | 33,33 | 33,97 | 34,15 | 34,35 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Lungo la banchina | primo | 33,33 | 33,65 | 33,83 | 33,89 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Lungo la banchina | secondo | 33,33 | 33,64 | 34,00 | 34,26 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Alla rimessa | primo | 33,33 | 33,81 | 33,90 | 33,97 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Alla rimessa | secondo | 33,33 | 33,59 | 33,80 | 33,81 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Dentro la loggia | primo | 33,33 | 33,68 | 33,85 | 33,87 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Dentro la loggia | secondo | 33,34 | 34,02 | 34,38 | 34,52 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Alla torre | primo | 33,33 | 33,71 | 34,38 | 34,38 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Alla torre | secondo | 33,34 | 34,09 | 34,62 | 34,62 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Alla gru | primo | 33,33 | 33,92 | 34,41 | 34,41 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Alla gru | secondo | 33,33 | 33,81 | 34,31 | 34,31 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Dentro la casa | primo | 33,33 | 33,69 | 34,16 | 34,16 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Dentro la casa | secondo | 33,33 | 34,09 | 34,34 | 34,34 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Dentro la locanda | primo | 33,33 | 33,80 | 34,02 | 34,13 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Dentro la locanda | secondo | 33,33 | 33,65 | 33,97 | 34,47 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Attorno alla tavola della locanda | primo | 33,34 | 33,85 | 34,61 | 35,57 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Attorno alla tavola della locanda | secondo | 33,33 | 34,24 | 34,64 | 34,87 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Dietro il banco della locanda | primo | 33,34 | 33,73 | 35,16 | 35,58 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Dietro il banco della locanda | secondo | 33,33 | 33,77 | 33,94 | 33,99 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Ponte di corda | primo | 33,33 | 33,75 | 34,00 | 34,34 | 0 |
| 2026-12-29-5d-limite | QHD | tramonto | Ponte di corda | secondo | 33,32 | 33,97 | 34,61 | 35,57 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Dalla spiaggia alla porta | primo | 33,33 | 34,02 | 34,41 | 35,57 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Dalla spiaggia alla porta | secondo | 33,33 | 33,91 | 34,31 | 34,69 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Dalla porta alle case | primo | 33,33 | 33,81 | 34,50 | 34,93 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Dalla porta alle case | secondo | 33,34 | 33,93 | 35,18 | 35,33 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Strada delle case | primo | 33,33 | 34,10 | 34,61 | 35,18 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Strada delle case | secondo | 33,33 | 33,97 | 34,79 | 35,54 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Dalle case alla veleria | primo | 33,33 | 33,85 | 34,52 | 36,18 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Dalle case alla veleria | secondo | 33,33 | 33,85 | 34,15 | 34,52 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Dalla veleria alla locanda | primo | 33,33 | 33,69 | 34,05 | 34,42 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Dalla veleria alla locanda | secondo | 33,33 | 34,00 | 35,30 | 36,66 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Dalla locanda al ponte | primo | 33,33 | 34,09 | 34,92 | 35,28 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Dalla locanda al ponte | secondo | 33,33 | 33,88 | 34,51 | 36,03 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Uscita a piedi | primo | 33,34 | 33,88 | 34,21 | 34,24 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Uscita a piedi | secondo | 33,33 | 33,97 | 34,68 | 35,34 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Lungo la banchina | primo | 33,33 | 33,95 | 34,61 | 35,03 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Lungo la banchina | secondo | 33,33 | 33,92 | 34,94 | 35,72 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Alla rimessa | primo | 33,33 | 34,54 | 36,32 | 36,70 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Alla rimessa | secondo | 33,33 | 34,16 | 35,00 | 35,85 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Dentro la loggia | primo | 33,34 | 33,93 | 34,76 | 35,44 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Dentro la loggia | secondo | 33,33 | 34,28 | 35,93 | 36,05 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Alla torre | primo | 33,33 | 33,74 | 33,94 | 33,94 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Alla torre | secondo | 33,34 | 33,97 | 34,39 | 34,39 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Alla gru | primo | 33,33 | 33,66 | 34,09 | 34,09 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Alla gru | secondo | 33,34 | 34,08 | 35,93 | 35,93 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Dentro la casa | primo | 33,34 | 33,71 | 34,49 | 34,49 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Dentro la casa | secondo | 33,35 | 34,35 | 35,01 | 35,01 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Dentro la locanda | primo | 33,33 | 33,84 | 34,90 | 36,47 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Dentro la locanda | secondo | 33,33 | 33,68 | 33,99 | 35,04 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Attorno alla tavola della locanda | primo | 33,33 | 33,76 | 34,18 | 34,28 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Attorno alla tavola della locanda | secondo | 33,33 | 33,64 | 34,49 | 34,53 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Dietro il banco della locanda | primo | 33,33 | 33,59 | 33,83 | 33,85 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Dietro il banco della locanda | secondo | 33,33 | 33,82 | 34,86 | 35,07 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Ponte di corda | primo | 33,33 | 34,01 | 34,30 | 34,55 | 0 |
| 2026-12-29-5d-limite | FHD | tramonto | Ponte di corda | secondo | 33,33 | 33,99 | 34,97 | 36,45 | 0 |
