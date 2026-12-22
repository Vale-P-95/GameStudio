# Kit del villaggio (Blender, zero crediti)

41 edifici diversi e 43 pezzi di raccordo per comporre luoghi interi, secondo la decisione D-055. Concept: `assets/art/concept/environments/villaggio-{1-botteghe,2-case,3-strutture,4-altre-terre,5-seconda-serie}-concept.jpg`.
Tutti usano l'atlante di questa cartella (legni, pietre e intonaco quasi bianchi, colore nei vertici) e la mappa delle normali di
[`hp_house_kit`](../hp_house_kit/README.md): forme e colori cambiano, i materiali restano gli stessi, così il villaggio resta coordinato.
Regole d'uso (superfici, contorno, ombra dal solo LOD2, cambio LOD) uguali a quelle di `hp_house_kit`.

Gli edifici delle altre terre stanno nella cartella della terra: `marsh_*` in `stillmere`, `forest_*` in `cedar_deep`, `mountain_*` in `eight_vales`, `coast_*` in `narrows`. Puntano agli atlanti di `hollow_plains`: non spostarli da soli.

## Porte, botole e parti mobili

`stats.json` elenca per ogni pezzo misure, triangoli e `porte`. Le coordinate sono di Blender: in Godot `(x, y, z)` diventa `(x, z, -y)`.

- Porte: origine sul cardine, `rotation_degrees.y = rot_z` chiusa, `rot_z + apri` aperta. Dietro c'è un fondo scuro: l'interno è una scena a parte.
- Botole (`incl` presente): `Basis(UP, rot_z) * Basis(RIGHT, incl) * Basis(FORWARD, apri)`, angoli in radianti.
- `windmill_*_sails` e `mountain_water_mill_wheel` vanno nel punto `mozzo` e girano attorno all'asse Z di Godot.

## Edifici

| File | Tavola | L x P x H (m) | LOD0 / 1 / 2 | Porte |
|---|---|---|---|---|
| `shop_bakery` | 1 forno | 7,7 x 7,5 x 6,1 | 35.061 / 10.474 / 5.784 | 1 |
| `shop_smithy` | 2 fucina | 8,1 x 6,0 x 7,5 | 47.382 / 12.244 / 7.085 | - |
| `shop_dyer` | 3 tintoria | 7,6 x 6,2 x 8,1 | 35.496 / 9.052 / 4.619 | 1 |
| `shop_potter` | 4 vasaio | 8,4 x 7,5 x 5,1 | 45.371 / 14.235 / 5.713 | 3 |
| `shop_herbalist` | 5 erborista | 7,2 x 6,5 x 6,0 | 67.705 / 11.416 / 5.567 | 1 |
| `shop_cartwright` | 6 carradore | 8,2 x 6,1 x 4,8 | 22.700 / 6.440 / 3.299 | - |
| `inn` | 7 locanda | 9,9 x 8,1 x 9,8 | 85.496 / 26.115 / 14.105 | 4 |
| `market_hall` | 8 mercato coperto | 8,2 x 8,2 x 7,7 | 54.994 / 9.126 / 4.239 | - |
| `house_hill` | 9 casa nella collina | 9,8 x 7,1 x 4,4 | 38.449 / 8.089 / 3.569 | 1 |
| `house_twin` | 10 due torri | 9,1 x 6,5 x 8,1 | 27.656 / 9.489 / 4.762 | 1 |
| `house_tower` | 11 casa torre | 6,4 x 5,6 x 10,5 | 57.188 / 17.598 / 10.056 | 2 |
| `house_aframe` | 12 casa a capanna | 6,8 x 7,1 x 8,2 | 24.394 / 7.702 / 3.449 | 1 |
| `house_courtyard` | 13 casa a corte | 9,0 x 8,7 x 5,0 | 53.061 / 10.705 / 4.142 | 1 |
| `house_bridge` | 14 casa ponte | 10,1 x 4,9 x 8,0 | 49.171 / 15.795 / 8.771 | 1 |
| `house_stepped` | 15 casa a gradoni | 8,5 x 6,8 x 7,5 | 23.588 / 7.704 / 3.485 | 3 |
| `house_wavy` | 16 casa dal tetto a onda | 10,7 x 7,4 x 4,7 | 47.956 / 11.293 / 5.634 | 1 |
| `windmill_stone` | 17 mulino di pietra | 6,2 x 6,2 x 8,7 | 26.201 / 8.190 / 4.711 | 2 |
| `windmill_stone_sails` |  | 6,3 x 1,9 x 3,2 | 3.859 / 1.127 / 467 | - |
| `elders_hall` | 18 sala degli anziani | 10,8 x 9,0 x 10,2 | 65.823 / 20.383 / 10.232 | 1 |
| `granary` | 19 granaio | 6,8 x 6,3 x 6,1 | 18.216 / 5.386 / 2.731 | 2 |
| `dovecote` | 20 colombaia | 5,9 x 4,9 x 10,2 | 26.791 / 7.380 / 3.393 | 1 |
| `washhouse` | 21 lavatoio | 7,5 x 5,8 x 4,0 | 23.932 / 7.442 / 2.691 | - |
| `windmill_wood` | 22 mulino di legno | 4,3 x 8,1 x 7,8 | 16.340 / 4.296 / 2.026 | 2 |
| `windmill_wood_sails` |  | 6,6 x 1,9 x 3,3 | 3.923 / 1.127 / 467 | - |
| `apiary` | 23 apiario | 9,8 x 6,2 x 3,0 | 45.552 / 14.087 / 5.912 | 1 |
| `ruined_tower` | 24 torre in rovina | 6,7 x 6,6 x 9,9 | 84.690 / 19.598 / 8.897 | - |
| `marsh_stilt_hut` | 25 capanna su palafitte | 7,3 x 9,5 x 10,0 | 23.618 / 6.139 / 2.404 | 1 |
| `marsh_boat_shop` | 26 cantiere delle barche | 10,9 x 6,4 x 5,4 | 30.768 / 7.566 / 3.043 | 1 |
| `forest_loggers_house` | 27 casa dei taglialegna | 9,9 x 8,5 x 5,3 | 26.897 / 7.145 / 3.391 | 1 |
| `forest_tree_house` | 28 casa sull'albero | 11,4 x 11,1 x 14,0 | 65.776 / 11.836 / 4.546 | 1 |
| `mountain_tea_shop` | 29 bottega del tè | 10,6 x 9,0 x 9,8 | 66.104 / 17.626 / 9.542 | 2 |
| `mountain_water_mill` | 30 mulino ad acqua | 7,3 x 6,6 x 7,5 | 32.617 / 10.200 / 5.739 | 2 |
| `mountain_water_mill_wheel` |  | 3,3 x 0,9 x 1,6 | 5.003 / 1.105 / 817 | - |
| `coast_fishmonger` | 31 pescivendolo | 7,0 x 7,1 x 5,2 | 28.071 / 8.046 / 3.849 | 1 |
| `coast_tide_tower` | 32 torre delle maree | 6,9 x 6,3 x 11,1 | 23.306 / 7.179 / 3.334 | 1 |
| `stables` | 33 stalle e maniscalco | 12,2 x 6,2 x 4,9 | 39.781 / 10.594 / 5.243 | - |
| `cooperage` | 34 birraio e bottaio | 10,7 x 9,3 x 6,5 | 58.697 / 19.016 / 11.185 | 2 |
| `bell_tower` | 35 torre campanaria | 5,9 x 6,1 x 12,9 | 37.021 / 12.760 / 6.908 | 2 |
| `joinery` | 36 falegname | 10,8 x 6,9 x 4,6 | 41.517 / 11.840 / 5.330 | - |
| `tithe_barn` | 37 granaio grande con cantina | 17,0 x 10,7 x 7,9 | 71.929 / 21.786 / 11.300 | 3 |
| `remembrance_house` | 38 casa del ricordo | 8,1 x 7,5 x 7,0 | 35.562 / 11.920 / 5.987 | - |
| `poultry_yard` | 39 pollaio e recinto | 7,8 x 5,3 x 3,5 | 27.192 / 5.519 / 2.558 | 1 |
| `gatehouse` | 40 porta del villaggio | 15,5 x 5,5 x 10,9 | 85.756 / 26.805 / 15.662 | 2 |
| `castle_keep` | mastio in rovina | 17,6 x 17,8 x 27,3 | 287.616 / 74.667 / 20.285 | 2 |

`castle_keep` ha muri propri (`old_wall`, `block`, `chunk`, `weather` in `keep.py`): conci irregolari, nucleo a vista nel crollo, muschio e colature nei colori dei vertici. L'edera (`ivy_leaf`, `vines` in `parts.py`) è fatta di foglie a cinque lobi, usata anche dalle chiome. Il mastio è molto grande: LOD0 sotto i 20 m, LOD2 oltre i 60 m. Base visitabile, fronte verso +Z di Godot, spigolo crollato a destra.

## Raccordi

Modulo di 3 m, fronte verso +Z in Godot. Il muro dell'edificio sta a z = -1,2 per `portico_*`, -1 per `lean_to`, -0,6 per `gallery_stair`, -0,8 per `cellar_hatch`.
Ogni campata di portico porta solo la colonna sinistra: la fila si chiude con `portico_end`. I muri `wall_retain_*` hanno una faccia sola, il terreno copre il retro.
Le `row_house_*` hanno fianchi piatti e larghezza esatta (4 o 6 m) per stare attaccate. Le `clothesline_*` hanno la quota zero nel punto d'attacco e nessuna collisione. Scale con collisione a rampa.

| File | | L x P x H (m) | LOD0 / 1 / 2 | Ante |
|---|---|---|---|---|
| `cellar_hatch` |  | 3,2 x 2,4 x 1,0 | 2.718 / 1.182 / 658 | 2 |
| `portico_bay` |  | 3,7 x 2,9 x 3,3 | 2.767 / 988 / 413 | - |
| `portico_bay_goods` |  | 3,4 x 2,9 x 3,3 | 9.843 / 1.974 / 850 | - |
| `portico_corner_in` |  | 3,0 x 3,0 x 3,3 | 2.403 / 861 / 372 | - |
| `portico_corner_out` |  | 2,9 x 3,0 x 3,4 | 2.947 / 1.015 / 413 | - |
| `portico_end` |  | 1,4 x 3,2 x 3,3 | 5.054 / 1.542 / 751 | - |
| `stairs_wide` |  | 6,0 x 2,7 x 1,1 | 8.348 / 2.670 / 1.455 | - |
| `stairs_ramp` |  | 3,9 x 6,2 x 2,7 | 9.710 / 3.054 / 1.178 | - |
| `arch_gate` |  | 5,6 x 2,4 x 5,3 | 17.724 / 4.724 / 2.390 | - |
| `gate_wood` |  | 4,5 x 1,7 x 3,4 | 5.164 / 1.756 / 764 | 2 |
| `row_house_4x1_a` |  | 5,1 x 6,9 x 6,0 | 14.908 / 4.776 / 1.994 | 1 |
| `row_house_4x1_b` |  | 5,0 x 6,5 x 6,0 | 26.116 / 6.816 / 3.656 | 1 |
| `row_house_4x1_c` |  | 5,0 x 6,6 x 4,9 | 19.950 / 5.256 / 2.736 | 1 |
| `row_house_4x2_d` |  | 5,0 x 6,6 x 8,3 | 24.691 / 7.688 / 4.104 | 1 |
| `row_house_4x2_e` |  | 5,1 x 6,4 x 7,3 | 25.594 / 5.977 / 2.967 | 1 |
| `row_house_4x2_f` |  | 5,1 x 7,0 x 8,3 | 22.988 / 6.750 / 3.123 | 1 |
| `row_house_6x1_d` |  | 7,0 x 7,0 x 6,0 | 31.728 / 9.790 / 5.406 | 1 |
| `row_house_6x1_e` |  | 6,9 x 6,6 x 6,0 | 25.761 / 5.660 / 2.480 | 1 |
| `row_house_6x1_f` |  | 7,1 x 6,7 x 6,0 | 26.586 / 8.012 / 3.761 | 1 |
| `row_house_6x2_a` |  | 7,0 x 6,7 x 8,3 | 29.359 / 8.569 / 3.593 | 1 |
| `row_house_6x2_b` |  | 7,0 x 6,7 x 8,3 | 42.748 / 11.045 / 6.099 | 1 |
| `row_house_6x2_c` |  | 7,0 x 7,2 x 8,3 | 29.974 / 8.398 / 4.390 | 1 |
| `lean_to` |  | 3,9 x 2,7 x 2,8 | 5.802 / 1.769 / 738 | - |
| `gallery_stair` |  | 6,4 x 1,4 x 3,7 | 6.364 / 2.232 / 933 | - |
| `castle_arch` |  | 9,2 x 2,7 x 7,2 | 26.300 / 6.251 / 3.242 | - |
| `castle_wall_arcade` |  | 6,6 x 3,0 x 5,5 | 26.006 / 5.987 / 2.978 | - |
| `castle_wall_broken` |  | 6,9 x 3,4 x 5,5 | 20.932 / 4.421 / 1.948 | - |
| `stall_vegetables` |  | 3,1 x 2,3 x 2,6 | 10.552 / 2.472 / 1.182 | - |
| `stall_cloth` |  | 3,3 x 2,2 x 2,6 | 4.974 / 1.654 / 836 | - |
| `stall_pottery` |  | 3,4 x 2,2 x 2,6 | 4.670 / 2.028 / 823 | - |
| `ring_bench` |  | 5,0 x 4,6 x 0,6 | 7.058 / 2.042 / 811 | - |
| `clothesline_6` |  | 6,1 x 0,1 x 0,1 | 1.795 / 475 / 141 | - |
| `clothesline_10` |  | 10,1 x 0,1 x 0,1 | 2.547 / 771 / 205 | - |
| `threshing_floor` |  | 16,7 x 15,9 x 0,6 | 21.734 / 6.594 / 2.289 | - |
| `wall_low_straight` |  | 3,9 x 1,6 x 1,1 | 5.047 / 1.252 / 674 | - |
| `wall_low_corner` |  | 2,4 x 1,9 x 1,1 | 5.939 / 1.630 / 989 | - |
| `wall_low_end` |  | 4,1 x 1,5 x 1,1 | 7.369 / 2.236 / 899 | - |
| `wall_retain_120_straight` |  | 3,6 x 1,3 x 1,5 | 5.142 / 812 / 314 | - |
| `wall_retain_120_corner` |  | 2,3 x 2,4 x 1,5 | 5.748 / 1.040 / 429 | - |
| `wall_retain_120_end` |  | 3,9 x 1,8 x 1,5 | 7.010 / 1.982 / 736 | - |
| `wall_retain_250_straight` |  | 3,8 x 1,4 x 2,8 | 5.896 / 1.004 / 419 | - |
| `wall_retain_250_corner` |  | 2,4 x 2,3 x 2,8 | 7.266 / 1.534 / 672 | - |
| `wall_retain_250_end` |  | 4,1 x 2,1 x 2,8 | 9.136 / 2.534 / 1.048 | - |

## Come rifarli

```
python tools/blender/village_kit/atlas.py <hp_house_kit_albedo.png> <uscita.png>
python tools/blender/village_kit/build.py <cartella atlante case> <uscita> [nomi...]
```

Semi fissi, circa 30 secondi in un processo. Un pezzo nuovo è una funzione in `shops.py`, `houses.py`, `structures.py`, `lands.py` o `links.py`.

## Verifiche

- 290 file visibili: nessun triangolo di area zero, nessun UV fuori dall'atlante, nessuna normale nulla, due superfici nell'ordine giusto.
- Render in Godot 4.7.2 Forward+ (renderer software) di fronte e dal retro, con confronto con le tavole: `production/qa/evidence/environments/villaggio-*-2026-12-22.jpg`.
- Da fare nel livello: tempo di fotogramma sulla GTX 1660 Super, collisioni camminate, aspetto dei LOD durante il cambio.

Differenze volute dai concept: 9 e 16 hanno porte ad arco e non tonde; 29 ha tetti dritti e una teiera come insegna; la roccia di 30 appartiene al terreno.

## Usura e oggetti ai muri

`wear.py` si carica dopo `parts.py` e ne sostituisce le primitive: intonaco scrostato su mattoni o pietre, macchie e colature nei colori dei vertici, travi sbozzate con cavicchi e fenditure, tegole scivolate, spezzate o sollevate, muschio, cardini e serrature. Usa semi propri: porte e finestre restano dove erano. `clutter` appoggia ai muri liberi delle case abitate (`LIVED` in `build.py`) cataste, sacchi, botti, ruote, scope e secchi, lontano da porte e finestre; catasta e botti hanno la loro scatola di collisione.

`hp_village_kit_relief.png` è la normale di questo kit: il rilievo pulito di Material Maker con in più la grana di pietra e intonaco (`relief.py`). Rugosità, ombre nelle fughe e metallo vengono da `hp_house_kit_orm.png`. Le mappe sono già collegate nei GLB.

`base.py` rifà `house_a`, `house_b`, `house_long`, `house_thatch`, `barn` e `house_ruin` con i moduli di `hp_house_kit`, un seme per ogni modulo e la stessa usura. Si costruiscono solo se richieste per nome: `build.py <atlante> <uscita> house_a house_b ...`.

Confronto prima e dopo: `production/qa/evidence/environments/villaggio-usura-prima-dopo-2026-12-22.jpg`.

## Moduli su più livelli (Stillmere)

In `../../stillmere/`, script `levels.py`. Si percorrono lungo Z di Godot, origine al centro a terra. Le scale salgono verso -Z; la faccia dei muri guarda +Z e i muri si affiancano lungo X. Passerella e ponte si ripetono ogni 4 e 5 m: travi e corde combaciano. Le pedate sporgono fino a 2 cm dalla rampa di collisione.

| Modulo | Cosa | Misure x, y, z (m) | Triangoli LOD0 / 1 / 2 |
|---|---|---|---|
| `marsh_stairs_stone` | rampa di pietra: larga 4 m, sale 2 m su 3,6 m | 6,7 x 4,4 x 2,5 | 13.620 / 3.806 / 926 |
| `marsh_stairs_wood` | scala di legno: larga 1,6 m, sale 3 m su 5 m | 3,3 x 5,9 x 4,2 | 10.184 / 2.614 / 830 |
| `marsh_retain_250` | muro di sostegno a secco 4 x 2,5 m | 4,9 x 2,9 x 2,8 | 9.883 / 2.092 / 506 |
| `marsh_retain_600` | muro di sostegno a secco 4 x 6 m, con travi | 4,9 x 3,0 x 6,3 | 14.731 / 3.390 / 845 |
| `marsh_walkway_high` | passerella alta: modulo di 4 m, largo 2, piano a 3 m | 3,7 x 4,1 x 4,2 | 9.590 / 2.354 / 636 |
| `marsh_bridge_pier` | ponte con pila: 5 m di campata, carreggiata 4 m, piano a 8 m | 6,6 x 5,0 x 9,3 | 33.522 / 8.976 / 2.381 |
| `marsh_bridge_span` | ponte, sola campata di 5 m, con un'asse rotta | 4,9 x 5,1 x 9,3 | 8.254 / 1.832 / 556 |
