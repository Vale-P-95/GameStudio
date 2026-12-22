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
| `shop_bakery` | 1 forno | 7,7 x 7,5 x 6,1 | 30.201 / 9.073 / 5.204 | 1 |
| `shop_smithy` | 2 fucina | 8,1 x 5,4 x 7,5 | 40.224 / 10.668 / 6.331 | - |
| `shop_dyer` | 3 tintoria | 7,6 x 6,2 x 8,1 | 24.556 / 7.332 / 4.073 | 1 |
| `shop_potter` | 4 vasaio | 8,4 x 7,5 x 5,1 | 39.407 / 12.803 / 5.191 | 3 |
| `shop_herbalist` | 5 erborista | 7,2 x 6,5 x 6,0 | 63.875 / 10.739 / 5.374 | 1 |
| `shop_cartwright` | 6 carradore | 8,2 x 6,0 x 4,8 | 21.620 / 6.340 / 3.299 | - |
| `inn` | 7 locanda | 9,9 x 7,7 x 9,8 | 63.210 / 21.944 / 12.244 | 4 |
| `market_hall` | 8 mercato coperto | 8,1 x 8,2 x 7,7 | 52.054 / 8.766 / 4.239 | - |
| `house_hill` | 9 casa nella collina | 9,8 x 7,1 x 4,4 | 28.467 / 5.938 / 2.736 | 1 |
| `house_twin` | 10 due torri | 9,1 x 6,5 x 8,1 | 23.094 / 8.002 / 4.058 | 1 |
| `house_tower` | 11 casa torre | 6,3 x 5,5 x 10,5 | 47.596 / 16.238 / 9.700 | 2 |
| `house_aframe` | 12 casa a capanna | 6,7 x 6,8 x 8,2 | 18.158 / 5.876 / 2.843 | 1 |
| `house_courtyard` | 13 casa a corte | 8,6 x 8,6 x 5,0 | 41.563 / 8.283 / 3.246 | 1 |
| `house_bridge` | 14 casa ponte | 10,0 x 4,9 x 8,0 | 41.161 / 14.247 / 8.374 | 1 |
| `house_stepped` | 15 casa a gradoni | 7,8 x 6,8 x 7,5 | 20.632 / 6.862 / 3.057 | 3 |
| `house_wavy` | 16 casa dal tetto a onda | 10,1 x 7,3 x 4,7 | 33.190 / 7.810 / 4.256 | 1 |
| `windmill_stone` | 17 mulino di pietra | 6,2 x 6,2 x 8,7 | 23.555 / 7.897 / 4.711 | 2 |
| `windmill_stone_sails` |  | 6,3 x 1,9 x 3,2 | 3.859 / 1.127 / 467 | - |
| `elders_hall` | 18 sala degli anziani | 10,1 x 8,4 x 10,2 | 49.893 / 16.945 / 8.948 | 1 |
| `granary` | 19 granaio | 6,8 x 6,3 x 6,1 | 16.672 / 4.870 / 2.731 | 2 |
| `dovecote` | 20 colombaia | 5,9 x 4,9 x 10,2 | 24.127 / 7.031 / 3.284 | 1 |
| `washhouse` | 21 lavatoio | 7,5 x 5,8 x 4,0 | 23.932 / 7.442 / 2.691 | - |
| `windmill_wood` | 22 mulino di legno | 4,3 x 8,1 x 7,8 | 13.834 / 4.044 / 2.026 | 2 |
| `windmill_wood_sails` |  | 6,6 x 1,9 x 3,3 | 3.923 / 1.127 / 467 | - |
| `apiary` | 23 apiario | 9,8 x 6,2 x 3,0 | 44.356 / 13.851 / 5.912 | 1 |
| `ruined_tower` | 24 torre in rovina | 6,7 x 6,6 x 9,9 | 84.690 / 19.598 / 8.897 | - |
| `marsh_stilt_hut` | 25 capanna su palafitte | 7,3 x 9,5 x 10,0 | 21.826 / 5.971 / 2.404 | 1 |
| `marsh_boat_shop` | 26 cantiere delle barche | 10,9 x 6,4 x 5,4 | 28.650 / 7.272 / 3.043 | 1 |
| `forest_loggers_house` | 27 casa dei taglialegna | 9,9 x 8,5 x 5,3 | 26.805 / 7.145 / 3.391 | 1 |
| `forest_tree_house` | 28 casa sull'albero | 11,4 x 11,1 x 14,0 | 64.216 / 11.676 / 4.546 | 1 |
| `mountain_tea_shop` | 29 bottega del tè | 10,6 x 9,0 x 9,8 | 52.594 / 16.384 / 9.542 | 2 |
| `mountain_water_mill` | 30 mulino ad acqua | 7,3 x 6,6 x 7,5 | 26.855 / 9.029 / 5.388 | 2 |
| `mountain_water_mill_wheel` |  | 3,3 x 0,9 x 1,6 | 5.003 / 1.105 / 817 | - |
| `coast_fishmonger` | 31 pescivendolo | 7,0 x 7,1 x 5,2 | 24.677 / 7.373 / 3.621 | 1 |
| `coast_tide_tower` | 32 torre delle maree | 6,9 x 6,3 x 11,1 | 21.720 / 7.096 / 3.248 | 1 |
| `stables` | 33 stalle e maniscalco | 12,0 x 6,0 x 4,9 | 27.465 / 8.081 / 4.462 | - |
| `cooperage` | 34 birraio e bottaio | 10,7 x 9,3 x 6,5 | 44.135 / 15.761 / 10.169 | 2 |
| `bell_tower` | 35 torre campanaria | 5,8 x 6,1 x 12,9 | 35.027 / 12.371 / 6.789 | 2 |
| `joinery` | 36 falegname | 10,8 x 6,6 x 4,6 | 29.001 / 9.685 / 4.535 | - |
| `tithe_barn` | 37 granaio grande con cantina | 17,0 x 10,4 x 7,9 | 55.613 / 18.391 / 10.046 | 3 |
| `remembrance_house` | 38 casa del ricordo | 8,1 x 7,5 x 7,0 | 33.702 / 11.620 / 5.987 | - |
| `poultry_yard` | 39 pollaio e recinto | 7,8 x 5,3 x 3,5 | 26.628 / 5.447 / 2.558 | 1 |
| `gatehouse` | 40 porta del villaggio | 15,5 x 5,5 x 10,9 | 78.894 / 25.648 / 15.414 | 2 |
| `castle_keep` | mastio in rovina | 17,8 x 17,7 x 27,3 | 288.682 / 74.336 / 20.054 | 2 |

`castle_keep` ha muri propri (`old_wall`, `block`, `chunk`, `weather` in `keep.py`): conci irregolari, nucleo a vista nel crollo, muschio e colature nei colori dei vertici. L'edera (`ivy_leaf`, `vines` in `parts.py`) è fatta di foglie a cinque lobi, usata anche dalle chiome. Il mastio è molto grande: LOD0 sotto i 20 m, LOD2 oltre i 60 m. Base visitabile, fronte verso +Z di Godot, spigolo crollato a destra.

## Raccordi

Modulo di 3 m, fronte verso +Z in Godot. Il muro dell'edificio sta a z = -1,2 per `portico_*`, -1 per `lean_to`, -0,6 per `gallery_stair`, -0,8 per `cellar_hatch`.
Ogni campata di portico porta solo la colonna sinistra: la fila si chiude con `portico_end`. I muri `wall_retain_*` hanno una faccia sola, il terreno copre il retro.
Le `row_house_*` hanno fianchi piatti e larghezza esatta (4 o 6 m) per stare attaccate. Le `clothesline_*` hanno la quota zero nel punto d'attacco e nessuna collisione. Scale con collisione a rampa.

| File | | L x P x H (m) | LOD0 / 1 / 2 | Ante |
|---|---|---|---|---|
| `cellar_hatch` |  | 3,2 x 2,4 x 1,0 | 2.718 / 1.182 / 658 | 2 |
| `portico_bay` |  | 3,7 x 2,9 x 3,3 | 2.527 / 948 / 413 | - |
| `portico_bay_goods` |  | 3,4 x 2,9 x 3,3 | 9.603 / 1.934 / 850 | - |
| `portico_corner_in` |  | 3,0 x 3,0 x 3,3 | 2.403 / 861 / 372 | - |
| `portico_corner_out` |  | 2,9 x 2,9 x 3,4 | 2.587 / 955 / 413 | - |
| `portico_end` |  | 1,4 x 3,2 x 3,3 | 5.054 / 1.542 / 751 | - |
| `stairs_wide` |  | 6,0 x 2,7 x 1,1 | 8.348 / 2.670 / 1.455 | - |
| `stairs_ramp` |  | 3,9 x 6,2 x 2,7 | 9.710 / 3.054 / 1.178 | - |
| `arch_gate` |  | 5,6 x 2,3 x 5,3 | 17.004 / 4.624 / 2.390 | - |
| `gate_wood` |  | 4,5 x 1,5 x 3,4 | 4.384 / 1.696 / 764 | 2 |
| `row_house_4x1_a` |  | 5,1 x 6,2 x 6,0 | 9.706 / 3.480 / 1.567 | 1 |
| `row_house_4x1_b` |  | 5,0 x 6,2 x 6,0 | 21.068 / 6.050 / 3.408 | 1 |
| `row_house_4x1_c` |  | 5,0 x 6,3 x 4,9 | 12.404 / 4.302 / 2.431 | 1 |
| `row_house_4x2_d` |  | 5,0 x 6,3 x 8,3 | 18.863 / 6.603 / 3.784 | 1 |
| `row_house_4x2_e` |  | 5,1 x 6,1 x 7,3 | 16.684 / 3.950 / 2.319 | 1 |
| `row_house_4x2_f` |  | 5,1 x 6,6 x 8,3 | 16.210 / 5.400 / 2.769 | 1 |
| `row_house_6x1_d` |  | 7,0 x 6,2 x 6,0 | 24.424 / 8.294 / 4.815 | 1 |
| `row_house_6x1_e` |  | 6,9 x 6,1 x 6,0 | 15.545 / 3.921 / 1.976 | 1 |
| `row_house_6x1_f` |  | 7,1 x 6,6 x 6,0 | 17.928 / 6.386 / 3.211 | 1 |
| `row_house_6x2_a` |  | 7,1 x 6,4 x 8,3 | 18.879 / 6.253 / 2.933 | 1 |
| `row_house_6x2_b` |  | 7,0 x 6,5 x 8,3 | 30.916 / 9.042 / 5.467 | 1 |
| `row_house_6x2_c` |  | 7,0 x 6,4 x 8,3 | 20.798 / 6.536 / 3.751 | 1 |
| `lean_to` |  | 3,9 x 2,7 x 2,8 | 5.562 / 1.729 / 738 | - |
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

## Moduli su più livelli (Stillmere)

In `../../stillmere/`, script `levels.py`. Si percorrono lungo Z di Godot, origine al centro a terra. Le scale salgono verso -Z; la faccia dei muri guarda +Z e i muri si affiancano lungo X. Passerella e ponte si ripetono ogni 4 e 5 m: travi e corde combaciano. Le pedate sporgono fino a 2 cm dalla rampa di collisione.

| Modulo | Cosa | Misure x, y, z (m) | Triangoli LOD0 / 1 / 2 |
|---|---|---|---|
| `marsh_stairs_stone` | rampa di pietra: larga 4 m, sale 2 m su 3,6 m | 6,7 x 4,4 x 2,5 | 13.620 / 3.806 / 926 |
| `marsh_stairs_wood` | scala di legno: larga 1,6 m, sale 3 m su 5 m | 3,3 x 5,9 x 4,2 | 10.184 / 2.614 / 830 |
| `marsh_retain_250` | muro di sostegno a secco 4 x 2,5 m | 4,9 x 2,9 x 2,8 | 9.883 / 2.092 / 506 |
| `marsh_retain_600` | muro di sostegno a secco 4 x 6 m, con travi | 4,9 x 3,0 x 6,3 | 14.731 / 3.390 / 845 |
| `marsh_walkway_high` | passerella alta: modulo di 4 m, largo 2, piano a 3 m | 3,7 x 4,1 x 4,2 | 9.590 / 2.354 / 636 |
| `marsh_bridge_pier` | ponte con pila: 5 m di campata, carreggiata 4 m, piano a 8 m | 6,6 x 5,0 x 9,3 | 32.162 / 8.976 / 2.381 |
| `marsh_bridge_span` | ponte, sola campata di 5 m, con un'asse rotta | 4,9 x 5,1 x 9,3 | 8.254 / 1.832 / 556 |
