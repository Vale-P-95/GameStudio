# Telecamera in ogni ambiente: misura prima e dopo (25/12/2026)

Stesso giro automatico con la telecamera di `main` e con quella nuova: un terzo dei sentieri di ogni terra, 24 punti di prova per terra (giro della vista, nemico finto che gira intorno, mira), il bordo dell'acqua, un quarto delle stanze, tutta la Sentina (con la pianta precedente a quella unita stanotte). Cloud, `--headless --fixed-fps 60`, comando `check=camera` in `tools/godot/playtester/README.md`.

Ogni casella: prima → dopo. Scatto grave: la distanza da Wren cambia di oltre il 12% in un fotogramma; critico: oltre il 35%.

| Dove | Minuti | Scatti gravi o critici | di cui critici | Tremolii | Dentro Wren (s) | Sott'acqua (s) | Dentro oggetti (s) | Wren nascosta (s) | Nemico fuori vista (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Pianure (Hollow), aperto | 20 | 175 → 7 | 93 → 0 | 6 → 0 | 4 → 0 | 0 → 0 | 4 → 1 | 2 → 1 | 0 → 0 |
| Stillmere, aperto | 18 | 60 → 0 | 41 → 0 | 1 → 0 | 0 → 0 | 2 → 0 | 2 → 1 | 1 → 1 | 0 → 0 |
| Eight Vales, aperto | 9 | 266 → 5 | 156 → 0 | 15 → 0 | 1 → 0 | 0 → 1 | 15 → 7 | 11 → 6 | 1 → 1 |
| Floe, aperto | 13 | 271 → 21 | 170 → 3 | 13 → 0 | 2 → 0 | 7 → 5 | 5 → 3 | 6 → 4 | 0 → 0 |
| Narrows, aperto | 14 | 352 → 0 | 204 → 0 | 17 → 0 | 4 → 0 | 24 → 8 | 8 → 8 | 9 → 9 | 0 → 0 |
| Scrivenhold, aperto | 9 | 322 → 19 | 210 → 0 | 4 → 0 | 17 → 2 | 0 → 0 | 14 → 11 | 22 → 14 | 0 → 0 |
| Cedar Deep, aperto | 22 | 151 → 9 | 92 → 1 | 5 → 1 | 6 → 1 | 0 → 0 | 7 → 3 | 14 → 12 | 2 → 2 |
| Sentina | 8 | 248 → 10 | 109 → 1 | 23 → 0 | 15 → 1 | 8 → 0 | 10 → 3 | 8 → 5 | 0 → 1 |
| Pianure (Hollow), stanze | 11 | 666 → 51 | 275 → 2 | 8 → 2 | 122 → 2 | 0 → 0 | 42 → 16 | 25 → 11 | 0 → 0 |
| Stillmere, stanze | 8 | 427 → 38 | 178 → 1 | 3 → 2 | 41 → 2 | 0 → 0 | 44 → 5 | 16 → 3 | 0 → 0 |
| Eight Vales, stanze | 5 | 296 → 31 | 138 → 1 | 0 → 1 | 34 → 1 | 0 → 0 | 35 → 3 | 25 → 5 | 0 → 0 |
| Floe, stanze | 1 | 19 → 5 | 10 → 0 | 0 → 1 | 12 → 0 | 0 → 0 | 8 → 4 | 5 → 3 | 0 → 0 |
| Narrows, stanze | 3 | 150 → 51 | 67 → 5 | 1 → 2 | 18 → 2 | 0 → 0 | 26 → 9 | 21 → 8 | 0 → 0 |
| Cedar Deep, stanze | 2 | 115 → 18 | 50 → 1 | 1 → 0 | 16 → 0 | 0 → 0 | 8 → 2 | 5 → 1 | 0 → 0 |
| **Totale** | 143 | 3518 → 265 | 1793 → 15 | 97 → 9 | 291 → 12 | 41 → 14 | 226 → 78 | 169 → 82 | 3 → 4 |

Costo della telecamera nella Sentina, processore del cloud: 0,09-0,18 ms per fotogramma. Il PC non è ancora misurato. Un fotogramma intero, senza disegno, passa da 0,8 a 1,1 ms (mediana di 2100 fotogrammi accanto a una porta stretta).

Nelle stanze i secondi sott'acqua di prima (circa 230) sono tolti dalla tabella: la telecamera vecchia chiedeva la quota del lago anche al chiuso, dove le stanze stanno sotto il mondo, e la misura non vale.

A Scrivenhold il giro non trova stanze. I secondi sott'acqua di Narrows sono in gran parte Wren che cammina sul fondo del mare a nove metri di profondità vicino a (-12, 74): non è un difetto della telecamera, va verificato da chi segue l'acqua.

## Difetti di prima, i peggiori per tipo

**Scatto della telecamera** (critico): 811 posti

- Eight Vales (11, 73, 6): In un fotogramma la telecamera passa da 0.30 a 4.87 m da Wren (combattimento), per «mountain_retain_120_b_0_0_body, che non si vede».
- Sentina (44, -2, 32): In un fotogramma la telecamera passa da 0.33 a 5.03 m da Wren (combattimento), per niente di vicino.
- Sentina (44, -2, 31): In un fotogramma la telecamera passa da 5.05 a 0.33 m da Wren (combattimento), per «@StaticBody3D@445, che non si vede».

**Telecamera dentro un oggetto** (critico): 10 posti

- Stillmere, stanze (-159, -400, 65): Per 2.48 s la telecamera è dentro «marsh_net_shop».
- Eight Vales, stanze (3, -400, -8): Per 1.52 s la telecamera è dentro «ev_bakery».
- Pianure, stanze (-319, -397, 69): Per 1.52 s la telecamera è dentro «dyer».

**Telecamera dentro Wren** (critico): 49 posti

- Pianure, stanze (-330, -400, 83): Per 2.8 s la telecamera è nel corpo di Wren, spinta da «smithy_col, che non si vede».
- Eight Vales, stanze (8, -400, -7): Per 2.0 s la telecamera è nel corpo di Wren, spinta da «Shafts».
- Pianure, stanze (-336, -400, 81): Per 2.0 s la telecamera è nel corpo di Wren, spinta da «smithy_col, che non si vede».

**Telecamera sott'acqua** (critico): 19 posti

- Stillmere, stanze (-164, -400, 65): Per 22.2 s la telecamera è sotto la superficie.
- Stillmere, stanze (-158, -400, 79): Per 22.2 s la telecamera è sotto la superficie.
- Stillmere, stanze (-124, -400, 79): Per 9.3 s la telecamera è sotto la superficie.

**Wren fuori dall'inquadratura** (critico): 4 posti

- Cedar Deep (73, 80, -76): Per 0.7 s Wren è fuori dall'inquadratura (la vista guarda altrove).
- Pianure (-408, 38, -371): Per 0.4 s Wren è fuori dall'inquadratura (la vista guarda altrove).
- Cedar Deep (77, 79, -75): Per 0.3 s Wren è fuori dall'inquadratura (la vista guarda altrove).

**Scatto della telecamera** (grave): 408 posti

- Eight Vales (-4, 113, -108): In un fotogramma la telecamera passa da 5.00 a 3.70 m da Wren (giro sul posto), per il terreno.
- Eight Vales (20, 73, 2): In un fotogramma la telecamera passa da 3.59 a 4.98 m da Wren (combattimento), per niente di vicino.
- Eight Vales, stanze (26, -400, -24): In un fotogramma la telecamera passa da 2.42 a 1.80 m da Wren (interni), per «ev_gate_room_col, che non si vede».

**Telecamera dentro un oggetto** (grave): 394 posti

- Cedar Deep, stanze (48, -400, 196): Per 0.98 s la telecamera è dentro «cd_saw_hall».
- Narrows, stanze (52, -400, 12): Per 0.98 s la telecamera è dentro «nr_salt_house».
- Narrows, stanze (52, -400, -15): Per 0.93 s la telecamera è dentro «nr_hull_cabin».

**Telecamera dentro Wren** (grave): 120 posti

- Scrivenhold (36, 2, 52): Per 1.0 s la telecamera è nel corpo di Wren, spinta da «hold_terrace_400_stair».
- Narrows, stanze (58, -400, -30): Per 1.0 s la telecamera è nel corpo di Wren, spinta da «Shafts».
- Narrows, stanze (52, -400, -15): Per 1.0 s la telecamera è nel corpo di Wren, spinta da «nr_hull_cabin».

**Telecamera che trema** (grave): 89 posti

- Cedar Deep, stanze (51, -400, 196): La telecamera va avanti e indietro 5 volte in mezzo secondo (interni), per «cd_saw_hall_col, che non si vede».
- Sentina (25, 0, 12): La telecamera va avanti e indietro 5 volte in mezzo secondo (giro sul posto), per «doorframe».
- Sentina (-16, 2, 9): La telecamera va avanti e indietro 5 volte in mezzo secondo (combattimento), per «SentinaGraybox, pezzo senza nome».

**Wren nascosta** (grave): 11 posti

- Cedar Deep (85, 82, -117): Per 2.6 s Wren non si vede: davanti c'è «tree_cedar_giant_b».
- Pianure, stanze (-39, -400, 292): Per 1.8 s Wren non si vede: davanti c'è «barn_cellar».
- Eight Vales, stanze (8, -400, -7): Per 1.5 s Wren non si vede: davanti c'è «ev_bakery».

**Telecamera addosso** (grave): 3 posti

- Sentina (32, 0, 6): Per 5.2 s la telecamera sta a meno di un metro da Wren, spinta da «SentinaGraybox, pezzo senza nome».
- Scrivenhold (36, 2, 53): Per 4.5 s la telecamera sta a meno di un metro da Wren, spinta da «Body, che non si vede».
- Scrivenhold (50, 2, 53): Per 1.6 s la telecamera sta a meno di un metro da Wren, spinta da «hold_stairs_360».

**Telecamera sott'acqua** (grave): 5 posti

- Floe (-42, 7, 31): Per 0.7 s la telecamera è sotto la superficie.
- Narrows (-50, 10, -7): Per 0.7 s la telecamera è sotto la superficie.
- Floe (-42, 7, 30): Per 0.7 s la telecamera è sotto la superficie.

**Mira coperta** (grave): 2 posti

- Scrivenhold (50, 2, 53): Per 2.8 s il mirino punta contro «hold_stairs_360», vicino alla telecamera.
- Scrivenhold (36, 2, 53): Per 2.8 s il mirino punta contro «hold_terrace_400_stair», vicino alla telecamera.

**Nemico fuori dall'inquadratura** (grave): 2 posti

- Cedar Deep (7, 52, 61): Per 1.6 s il nemico agganciato è fuori dall'inquadratura (vista stretta o distanza corta).
- Eight Vales (27, 90, -31): Per 1.3 s il nemico agganciato è fuori dall'inquadratura (vista stretta o distanza corta).

## Difetti rimasti, i peggiori per tipo

**Scatto della telecamera** (critico): 13 posti

- Cedar Deep (-201, 12, 417): In un fotogramma la telecamera passa da 1.79 a 0.66 m da Wren (sentieri), per «forest_saw_rack».
- Cedar Deep, stanze (51, -400, 196): In un fotogramma la telecamera passa da 1.18 a 0.52 m da Wren (interni), per «cd_saw_hall_col, che non si vede».
- Pianure, stanze (-38, -400, 292): In un fotogramma la telecamera passa da 2.19 a 1.36 m da Wren (interni), per niente di vicino.
- Sentina (45, 3, 17): In un fotogramma la telecamera passa da 4.38 a 2.58 m da Wren (sentieri), per «@StaticBody3D@307, che non si vede».

**Wren fuori dall'inquadratura** (critico): 13 posti

- Stillmere, stanze (-262, -400, 78): Per 0.2 s Wren è fuori dall'inquadratura (la vista guarda altrove).
- Eight Vales, stanze (2, -400, -53): Per 0.2 s Wren è fuori dall'inquadratura (la vista guarda altrove).
- Pianure, stanze (-281, -400, 72): Per 0.2 s Wren è fuori dall'inquadratura (la vista guarda altrove).
- Narrows, stanze (52, -400, 12): Per 0.2 s Wren è fuori dall'inquadratura (la vista guarda altrove).

**Telecamera dentro un oggetto** (critico): 1 posti

- Narrows (38, 13, 11): Per 1.05 s la telecamera è dentro «coast_quay_house».

**Telecamera sott'acqua** (critico): 1 posti

- Narrows (-12, 8, 69): Per 7.4 s la telecamera è sotto la superficie.

**Telecamera dentro un oggetto** (grave): 264 posti

- Scrivenhold (-9, -1, 50): Per 0.83 s la telecamera è dentro «hold_canal_400_bridge».
- Sentina (47, -2, 45): Per 0.80 s la telecamera è dentro «tarantasio_rigged».
- Narrows (37, 13, -23): Per 0.78 s la telecamera è dentro «coast_fishmonger».
- Cedar Deep (77, 79, -75): Per 0.78 s la telecamera è dentro «forest_log_giant».

**Scatto della telecamera** (grave): 130 posti

- Stillmere, stanze (-157, -400, 76): In un fotogramma la telecamera passa da 1.53 a 1.14 m da Wren (interni), per «marsh_fisher_cabin_col, che non si vede».
- Narrows, stanze (58, -400, -30): In un fotogramma la telecamera passa da 0.56 a 0.58 m da Wren (interni), per niente di vicino.
- Floe, stanze (25, -400, 30): In un fotogramma la telecamera passa da 1.00 a 0.76 m da Wren (interni), per «floe_ice_cellar».
- Scrivenhold (17, 5, 28): In un fotogramma la telecamera passa da 2.77 a 1.91 m da Wren (combattimento), per «hold_palazzo_800_arch».

**Telecamera addosso** (grave): 42 posti

- Scrivenhold (50, 2, 53): Per 5.1 s la telecamera sta a meno di un metro da Wren, spinta da «hold_terrace_400_stair».
- Pianure, stanze (-288, -400, 69): Per 4.7 s la telecamera sta a meno di un metro da Wren, spinta da niente di vicino.
- Scrivenhold (36, 2, 53): Per 4.0 s la telecamera sta a meno di un metro da Wren, spinta da «hold_stairs_360».
- Scrivenhold (36, 2, 53): Per 3.2 s la telecamera sta a meno di un metro da Wren, spinta da «Body, che non si vede».

**Telecamera dentro Wren** (grave): 33 posti

- Scrivenhold (50, 2, 53): Per 1.0 s la telecamera è nel corpo di Wren, spinta da «hold_terrace_400_stair».
- Stillmere, stanze (-126, -400, 79): Per 0.7 s la telecamera è nel corpo di Wren, spinta da «marsh_watch_room_col, che non si vede».
- Eight Vales, stanze (-4, -397, -14): Per 0.5 s la telecamera è nel corpo di Wren, spinta da niente di vicino.
- Cedar Deep (77, 79, -75): Per 0.5 s la telecamera è nel corpo di Wren, spinta da «Cover, che non si vede».

**Telecamera sott'acqua** (grave): 12 posti

- Floe (-33, 8, -0): Per 0.9 s la telecamera è sotto la superficie.
- Eight Vales (-7, 38, 143): Per 0.9 s la telecamera è sotto la superficie.
- Floe (-42, 7, 30): Per 0.7 s la telecamera è sotto la superficie.
- Floe (-42, 7, 31): Per 0.7 s la telecamera è sotto la superficie.

**Wren nascosta** (grave): 5 posti

- Cedar Deep (85, 82, -117): Per 2.6 s Wren non si vede: davanti c'è «tree_cedar_giant_b».
- Pianure, stanze (-324, -399, 87): Per 2.5 s Wren non si vede: davanti c'è «bakery_cellar».
- Eight Vales, stanze (8, -400, -7): Per 1.7 s Wren non si vede: davanti c'è «ev_bakery».
- Sentina (49, -2, 46): Per 1.5 s Wren non si vede: davanti c'è «tarantasio_rigged».

**Telecamera che trema** (grave): 9 posti

- Narrows, stanze (54, -400, -32): La telecamera va avanti e indietro 5 volte in mezzo secondo (interni), per niente di vicino.
- Narrows, stanze (58, -400, -30): La telecamera va avanti e indietro 5 volte in mezzo secondo (interni), per niente di vicino.
- Cedar Deep (5, 56, 57): La telecamera va avanti e indietro 5 volte in mezzo secondo (combattimento), per niente di vicino.
- Stillmere, stanze (-194, -400, 112): La telecamera va avanti e indietro 5 volte in mezzo secondo (interni), per «marsh_duck_cabin».

**Mira coperta** (grave): 2 posti

- Scrivenhold (50, 2, 53): Per 2.5 s il mirino punta contro «hold_terrace_400_stair», vicino alla telecamera.
- Scrivenhold (36, 2, 53): Per 2.5 s il mirino punta contro «hold_terrace_400_stair», vicino alla telecamera.

**Nemico fuori dall'inquadratura** (grave): 2 posti

- Cedar Deep (7, 52, 61): Per 1.6 s il nemico agganciato è fuori dall'inquadratura (vista stretta o distanza corta).
- Eight Vales (27, 90, -31): Per 1.3 s il nemico agganciato è fuori dall'inquadratura (vista stretta o distanza corta).

## Residui ripresi lo stesso giorno

- **Nicchia tra le scale di Scrivenhold (50, 53):** la vista ora si allarga di 14 gradi ogni volta che un muro è subito dietro, non solo in combattimento. Si vedono testa e spalle di Wren invece dei soli capelli. La distanza resta sotto il metro: lo spazio è largo un metro e mezzo.
- **Cedri giganti:** il tronco solido era largo 3,2-3,5 m, il legno disegnato alla base ne misura in media 5. I cedri sparsi e i cinque della cresta hanno ora una base solida di 4,8 m a scala 1. I cedri con scale e porte non sono toccati, perché la base larga le chiuderebbe. Nel giro dei sentieri di Cedar Deep gli scatti gravi passano da 3 a 1 e quelli critici da 1 a 0.
- **Aperto:** vicino a (85, -118) il sentiero passa a 5,5 m dal centro del cedro T4, dentro le radici più sporgenti (fino a 6,7 m), e Wren resta coperta per 2,6 secondi. Si risolve spostando il sentiero di due metri.
