# Porto, 2560 × 1440: quanto si risparmia togliendo ogni voce (ms di scheda video)

GTX 1660 Super, driver 621.47, versione 8ba45038a, notte del 29/12/2026. Nessuna rilevazione a scheda rallentata; differenze sotto 0,3 ms non significative. I risparmi non si sommano: le voci si sovrappongono.
Punti: A rupe (-12; 23; -52) verso 90, B rupe (3,9; 23; -52,1) verso 93, C porta (25,5; 5; -12,9) verso 180, D banchina (19; 3,5; -4,2) verso 90.

| Voce tolta | A giorno | B giorno | C giorno | D giorno | A tram. | B tram. | C tram. | D tram. | Media |
|---|---|---|---|---|---|---|---|---|---|
| **tutto acceso (totale)** | 34,41 | 22,99 | 17,88 | 18,12 | 37,47 | 25,03 | 25,40 | 20,44 | 25,22 |
| tre quarti dei pixel | 19,03 | 13,08 | 9,22 | 9,61 | 20,39 | 14,05 | 11,64 | 10,83 | 13,48 |
| tutta la riva | 17,23 | 6,95 | 1,11 | 1,47 | 19,42 | 8,15 | 3,39 | 1,60 | 7,41 |
| FSR 2 qualità (67%) | 10,91 | 6,46 | 4,19 | 5,06 | 11,78 | 7,18 | 6,06 | 5,83 | 7,18 |
| ombre del sole | 11,24 | 6,77 | 3,68 | 4,30 | 6,18 | 3,56 | 4,55 | 2,16 | 5,30 |
| pini | 11,40 | 7,59 | -0,09 | 0,20 | 12,61 | 8,62 | 0,28 | -0,10 | 5,06 |
| occlusione ambientale | 5,84 | 3,92 | 2,92 | 2,71 | 5,55 | 3,71 | 2,74 | 2,40 | 3,72 |
| piante basse della riva | 9,71 | 1,95 | -0,06 | 0,14 | 11,22 | 2,50 | 0,90 | 0,12 | 3,31 |
| antialiasing | 4,60 | 2,72 | 2,33 | 2,92 | 4,84 | 2,78 | 2,31 | 3,07 | 3,20 |
| acqua | 1,65 | 2,73 | 0,54 | 3,19 | 1,67 | 2,90 | 0,84 | 3,40 | 2,12 |
| luci locali e loro ombre | 0,62 | 0,66 | 2,35 | 1,59 | 0,38 | 0,84 | 2,95 | 1,93 | 1,41 |
| post-effetti | 1,42 | 1,40 | 1,48 | 1,52 | 1,29 | 1,52 | 1,22 | 1,42 | 1,41 |
| Wren da vicino | 0,84 | 0,85 | 1,23 | 1,17 | 0,81 | 0,94 | 2,29 | 1,47 | 1,20 |
| luce indiretta | 0,04 | -0,06 | 0,60 | 0,49 | 0,02 | -0,02 | 4,66 | 2,24 | 1,00 |
| luce del cielo aperto e sua ombra | -0,05 | 0,01 | -0,07 | 0,09 | 2,99 | 1,86 | 0,81 | 1,08 | 0,84 |
| riflessi | 1,03 | 0,75 | 0,53 | 0,56 | 1,10 | 0,95 | 0,40 | 0,45 | 0,72 |
| rocce della rupe | 0,43 | 0,21 | 0,65 | 0,82 | 0,39 | 0,20 | 0,98 | 0,71 | 0,55 |
| torre | 0,23 | 0,19 | 0,19 | 1,19 | 0,09 | 0,16 | 0,28 | 1,37 | 0,46 |
| volume e nebbia | 0,61 | 0,21 | 0,21 | 0,35 | 0,64 | 0,51 | 0,16 | 0,39 | 0,38 |
| sole ombre delle luci locali | 0,04 | -0,07 | 0,91 | -0,01 | 0,04 | 0,03 | 1,22 | -0,11 | 0,26 |
| angolo delle pozze | 0,20 | -0,07 | 0,39 | 0,55 | -0,04 | -0,05 | 0,55 | 0,41 | 0,24 |
| gru | -0,04 | -0,07 | 0,03 | 0,54 | -0,01 | 0,02 | -0,04 | 0,56 | 0,12 |
| massi della riva | 0,10 | 0,05 | 0,02 | 0,08 | -0,02 | -0,05 | -0,27 | 0,00 | -0,01 |
| piante | 0,04 | 0,16 | -0,06 | 0,08 | -0,08 | -0,09 | -0,35 | -0,16 | -0,06 |
| scala e scivolo | 0,11 | -0,99 | 0,13 | 0,06 | 0,09 | -1,29 | 0,03 | -0,27 | -0,27 |

Con tutto acceso:

| | A giorno | B giorno | C giorno | D giorno | A tram. | B tram. | C tram. | D tram. |
|---|---|---|---|---|---|---|---|---|
| Triangoli (M) | 7,15 | 3,66 | 5,41 | 4,67 | 10,94 | 5,37 | 19,43 | 6,71 |
| Disegni | 229 | 263 | 389 | 365 | 357 | 410 | 1816 | 668 |
| Processore, disegno (ms) | 1,98 | 2,23 | 1,33 | 1,30 | 2,52 | 2,89 | 4,30 | 1,56 |
| Memoria video (MB) | 3006 | 3017 | 3017 | 3017 | 3061 | 3061 | 3073 | 3073 |

Non usare `cpu_gioco_ms` di costi.json: Godot aggiorna quel valore una volta al secondo con il massimo, e dentro ci sono le letture della temperatura. Tabella intera sul PC: `C:\Dev\giro-uscita\porto_compatto.csv`.
