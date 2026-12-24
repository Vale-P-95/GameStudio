# Kit del villaggio (Blender, zero crediti)

41 edifici diversi e 43 pezzi di raccordo per comporre luoghi interi, secondo la decisione D-055. Concept: `assets/art/concept/environments/villaggio-{1-botteghe,2-case,3-strutture,4-altre-terre,5-seconda-serie}-concept.jpg`.
Tutti usano l'atlante di questa cartella (legni, pietre e intonaco quasi bianchi, colore nei vertici) e la mappa delle normali di
[`hp_house_kit`](../hp_house_kit/README.md): forme e colori cambiano, i materiali restano gli stessi, così il villaggio resta coordinato.
Regole d'uso (superfici, contorno, ombra dal solo LOD2, cambio LOD) uguali a quelle di `hp_house_kit`.

Gli edifici delle altre terre stanno nella cartella della terra: `marsh_*` in `stillmere`, `forest_*` in `cedar_deep`, `mountain_*` in `eight_vales`, `coast_*` in `narrows`, `hold_*` in `scrivenhold`. Puntano agli atlanti di `hollow_plains`: non spostarli da soli.

## Porte, botole e parti mobili

`stats.json` elenca per ogni pezzo misure, triangoli e `porte`. Le coordinate sono di Blender: in Godot `(x, y, z)` diventa `(x, z, -y)`.

- Porte: origine sul cardine, `rotation_degrees.y = rot_z` chiusa, `rot_z + apri` aperta. Dietro c'è un ingresso vero, profondo circa un metro (3 m nei portoni di `tithe_barn` e `cooperage`), chiuso da una parete in penombra: l'interno abitabile resta una scena a parte e la porta va usata come soglia.
- Botole (`incl` presente): `Basis(UP, rot_z) * Basis(RIGHT, incl) * Basis(FORWARD, apri)`, angoli in radianti.
- `windmill_*_sails` e `mountain_water_mill_wheel` vanno nel punto `mozzo` e girano attorno all'asse Z di Godot.

## Edifici

| File | Tavola | L x P x H (m) | LOD0 / 1 / 2 | Porte |
|---|---|---|---|---|
| `shop_bakery` | 1 forno | 7,7 x 7,5 x 6,1 | 36.131 / 13.559 / 6.236 | 1 |
| `shop_smithy` | 2 fucina | 8,2 x 5,6 x 7,5 | 48.168 / 16.136 / 7.695 | - |
| `shop_dyer` | 3 tintoria | 7,6 x 6,2 x 8,1 | 43.497 / 10.762 / 4.981 | 1 |
| `shop_potter` | 4 vasaio | 8,5 x 7,5 x 5,1 | 48.326 / 16.150 / 5.952 | 3 |
| `shop_herbalist` | 5 erborista | 7,2 x 6,5 x 6,0 | 70.257 / 14.525 / 6.158 | 1 |
| `shop_cartwright` | 6 carradore | 8,2 x 6,1 x 4,8 | 24.438 / 6.940 / 3.609 | - |
| `inn` | 7 locanda | 11,0 x 8,0 x 9,8 | 101.964 / 35.819 / 16.182 | 4 |
| `market_hall` | 8 mercato coperto | 8,2 x 8,2 x 7,7 | 54.254 / 9.754 / 4.251 | - |
| `house_hill` | 9 casa nella collina | 9,8 x 7,1 x 4,4 | 34.273 / 9.104 / 3.551 | 1 |
| `house_twin` | 10 due torri | 9,1 x 6,5 x 8,1 | 34.917 / 13.720 / 6.098 | 1 |
| `house_tower` | 11 casa torre | 6,5 x 5,5 x 10,5 | 57.796 / 20.118 / 10.261 | 2 |
| `house_aframe` | 12 casa a capanna | 6,8 x 6,8 x 8,2 | 24.625 / 7.356 / 3.223 | 1 |
| `house_courtyard` | 13 casa a corte | 8,7 x 8,6 x 5,0 | 55.973 / 12.333 / 4.493 | 1 |
| `house_bridge` | 14 casa ponte | 10,1 x 4,9 x 8,0 | 54.594 / 21.288 / 10.162 | 1 |
| `house_stepped` | 15 casa a gradoni | 7,8 x 6,8 x 7,5 | 33.982 / 9.774 / 3.875 | 3 |
| `house_wavy` | 16 casa dal tetto a onda | 10,1 x 7,4 x 4,7 | 52.339 / 13.025 / 5.969 | 1 |
| `windmill_stone` | 17 mulino di pietra | 6,2 x 6,2 x 8,7 | 26.873 / 9.707 / 4.851 | 2 |
| `windmill_stone_sails` |  | 6,3 x 1,9 x 3,2 | 4.245 / 1.255 / 467 | - |
| `elders_hall` | 18 sala degli anziani | 11,0 x 8,6 x 10,2 | 74.546 / 24.667 / 10.643 | 1 |
| `granary` | 19 granaio | 6,8 x 6,3 x 6,1 | 21.819 / 5.618 / 2.815 | 2 |
| `dovecote` | 20 colombaia | 5,9 x 5,0 x 10,2 | 24.889 / 9.163 / 3.520 | 1 |
| `washhouse` | 21 lavatoio | 7,5 x 5,8 x 4,0 | 23.927 / 8.400 / 2.755 | - |
| `windmill_wood` | 22 mulino di legno | 4,3 x 8,1 x 7,8 | 19.812 / 4.346 / 2.026 | 2 |
| `windmill_wood_sails` |  | 6,6 x 1,9 x 3,3 | 4.297 / 1.267 / 467 | - |
| `apiary` | 23 apiario | 9,9 x 6,4 x 3,0 | 44.522 / 15.346 / 4.679 | 1 |
| `ruined_tower` | 24 torre in rovina | 6,7 x 6,6 x 9,9 | 74.790 / 22.986 / 8.897 | - |
| `marsh_stilt_hut` | 25 capanna su palafitte | 7,8 x 9,6 x 10,0 | 28.222 / 7.349 / 2.740 | 1 |
| `marsh_boat_shop` | 26 cantiere delle barche | 10,9 x 6,4 x 5,7 | 42.425 / 9.620 / 3.305 | 1 |
| `forest_loggers_house` | 27 casa dei taglialegna | 10,2 x 9,0 x 5,3 | 72.769 / 19.479 / 5.770 | 1 |
| `forest_tree_house` | 28 casa sull'albero | 11,4 x 11,1 x 14,0 | 68.563 / 13.366 / 4.546 | 1 |
| `mountain_tea_shop` | 29 bottega del tè | 10,6 x 9,0 x 9,8 | 94.362 / 22.924 / 10.374 | 2 |
| `mountain_water_mill` | 30 mulino ad acqua | 7,3 x 6,7 x 8,3 | 44.338 / 13.223 / 6.264 | 2 |
| `mountain_water_mill_wheel` |  | 3,3 x 0,9 x 1,6 | 5.005 / 1.331 / 817 | - |
| `coast_fishmonger` | 31 pescivendolo | 7,9 x 7,3 x 5,5 | 64.355 / 21.099 / 6.481 | 1 |
| `coast_tide_tower` | 32 torre delle maree | 6,9 x 6,4 x 11,1 | 20.509 / 6.986 / 3.284 | 1 |
| `stables` | 33 stalle e maniscalco | 12,0 x 6,2 x 4,9 | 48.047 / 11.923 / 5.514 | - |
| `cooperage` | 34 birraio e bottaio | 10,7 x 9,3 x 6,5 | 54.537 / 21.619 / 11.307 | 2 |
| `bell_tower` | 35 torre campanaria | 5,9 x 6,1 x 12,9 | 38.648 / 14.303 / 7.167 | 2 |
| `joinery` | 36 falegname | 10,8 x 6,6 x 4,6 | 36.429 / 12.437 / 5.554 | - |
| `tithe_barn` | 37 granaio grande con cantina | 17,0 x 10,4 x 7,9 | 69.431 / 24.954 / 11.753 | 3 |
| `remembrance_house` | 38 casa del ricordo | 8,1 x 7,5 x 7,0 | 31.892 / 13.342 / 5.987 | - |
| `poultry_yard` | 39 pollaio e recinto | 7,8 x 5,3 x 3,5 | 29.393 / 5.855 / 2.580 | 1 |
| `gatehouse` | 40 porta del villaggio | 15,5 x 5,5 x 10,9 | 75.252 / 32.226 / 16.020 | 2 |
| `castle_keep` | mastio in rovina | 17,8 x 17,7 x 25,0 | 290.405 / 74.962 / 19.968 | 2 |

`castle_keep` ha muri propri (`old_wall`, `block`, `chunk`, `weather` in `keep.py`): conci irregolari, nucleo a vista nel crollo, muschio e colature nei colori dei vertici. L'edera (`ivy_leaf`, `vines` in `parts.py`) è fatta di foglie a cinque lobi, usata anche dalle chiome. Il mastio è molto grande: LOD0 sotto i 20 m, LOD2 oltre i 60 m. Base visitabile, fronte verso +Z di Godot, spigolo crollato a destra.

## Raccordi

Modulo di 3 m, fronte verso +Z in Godot. Il muro dell'edificio sta a z = -1,2 per `portico_*`, -1 per `lean_to`, -0,6 per `gallery_stair`, -0,8 per `cellar_hatch`.
Ogni campata di portico porta solo la colonna sinistra: la fila si chiude con `portico_end`. I muri `wall_retain_*` hanno una faccia sola, il terreno copre il retro.
Le `row_house_*` hanno fianchi piatti e larghezza esatta (4 o 6 m) per stare attaccate. Le `clothesline_*` hanno la quota zero nel punto d'attacco e nessuna collisione. Scale con collisione a rampa.

| File | | L x P x H (m) | LOD0 / 1 / 2 | Ante |
|---|---|---|---|---|
| `cellar_hatch` |  | 3,2 x 2,4 x 1,0 | 2.568 / 1.222 / 658 | 2 |
| `portico_bay` |  | 3,7 x 2,9 x 3,3 | 2.926 / 1.260 / 413 | - |
| `portico_bay_goods` |  | 3,3 x 2,9 x 3,3 | 10.121 / 2.486 / 790 | - |
| `portico_corner_in` |  | 3,0 x 3,0 x 3,3 | 2.610 / 1.107 / 360 | - |
| `portico_corner_out` |  | 3,0 x 2,9 x 3,4 | 3.122 / 1.117 / 413 | - |
| `portico_end` |  | 1,4 x 3,2 x 3,3 | 4.477 / 1.816 / 751 | - |
| `stairs_wide` |  | 6,0 x 2,7 x 1,2 | 6.660 / 3.134 / 1.455 | - |
| `stairs_ramp` |  | 3,9 x 6,2 x 2,7 | 9.093 / 3.214 / 1.178 | - |
| `arch_gate` |  | 5,6 x 2,3 x 5,3 | 15.961 / 5.815 / 2.390 | - |
| `gate_wood` |  | 4,5 x 1,6 x 3,4 | 5.250 / 1.832 / 764 | 2 |
| `row_house_4x1_a` |  | 5,1 x 6,4 x 6,0 | 18.827 / 5.305 / 2.229 | 1 |
| `row_house_4x1_b` |  | 5,0 x 6,3 x 6,0 | 23.655 / 7.764 / 3.796 | 1 |
| `row_house_4x1_c` |  | 5,0 x 6,6 x 4,9 | 26.231 / 6.930 / 3.105 | 1 |
| `row_house_4x2_d` |  | 5,0 x 6,4 x 8,3 | 24.900 / 8.643 / 4.208 | 1 |
| `row_house_4x2_e` |  | 5,1 x 6,2 x 7,3 | 29.047 / 6.010 / 3.025 | 1 |
| `row_house_4x2_f` |  | 5,1 x 6,7 x 8,3 | 27.761 / 7.431 / 3.342 | 1 |
| `row_house_6x1_d` |  | 7,0 x 6,5 x 6,0 | 31.423 / 10.890 / 5.335 | 1 |
| `row_house_6x1_e` |  | 6,9 x 6,5 x 6,0 | 33.162 / 7.099 / 2.850 | 1 |
| `row_house_6x1_f` |  | 7,1 x 6,7 x 6,0 | 36.261 / 9.880 / 4.226 | 1 |
| `row_house_6x2_a` |  | 7,1 x 6,6 x 8,3 | 41.306 / 10.064 / 4.039 | 1 |
| `row_house_6x2_b` |  | 7,0 x 6,8 x 8,3 | 44.091 / 12.658 / 6.179 | 1 |
| `row_house_6x2_c` |  | 7,0 x 7,2 x 8,3 | 41.034 / 10.250 / 4.844 | 1 |
| `lean_to` |  | 3,9 x 2,7 x 2,8 | 6.690 / 2.003 / 738 | - |
| `gallery_stair` |  | 6,4 x 1,4 x 3,7 | 7.076 / 2.365 / 933 | - |
| `castle_arch` |  | 9,2 x 2,7 x 7,2 | 23.528 / 7.535 / 3.242 | - |
| `castle_wall_arcade` |  | 6,7 x 3,0 x 5,5 | 22.732 / 7.557 / 2.978 | - |
| `castle_wall_broken` |  | 6,9 x 3,4 x 5,5 | 18.726 / 5.215 / 1.948 | - |
| `stall_vegetables` |  | 3,1 x 2,3 x 2,6 | 10.704 / 2.500 / 1.182 | - |
| `stall_cloth` |  | 3,3 x 2,2 x 2,6 | 5.744 / 1.784 / 836 | - |
| `stall_pottery` |  | 3,4 x 2,2 x 2,6 | 4.822 / 2.044 / 823 | - |
| `ring_bench` |  | 5,0 x 4,6 x 0,6 | 6.142 / 2.570 / 811 | - |
| `clothesline_6` |  | 6,1 x 0,5 x 0,1 | 10.229 / 2.553 / 324 | - |
| `clothesline_10` |  | 10,1 x 0,6 x 0,1 | 19.514 / 4.779 / 572 | - |
| `threshing_floor` |  | 16,7 x 15,9 x 0,6 | 17.587 / 7.910 / 2.289 | - |
| `wall_low_straight` |  | 3,9 x 1,6 x 1,1 | 3.892 / 1.544 / 674 | - |
| `wall_low_corner` |  | 2,4 x 1,9 x 1,1 | 4.607 / 2.040 / 989 | - |
| `wall_low_end` |  | 4,1 x 1,5 x 1,1 | 6.648 / 2.574 / 899 | - |
| `wall_retain_120_straight` |  | 3,7 x 1,5 x 1,6 | 5.783 / 1.046 / 314 | - |
| `wall_retain_120_corner` |  | 2,3 x 2,4 x 1,6 | 5.938 / 1.200 / 540 | - |
| `wall_retain_120_end` |  | 3,9 x 2,0 x 1,6 | 6.196 / 1.055 / 357 | - |
| `wall_retain_250_straight` |  | 3,8 x 1,5 x 3,0 | 8.987 / 1.392 / 419 | - |
| `wall_retain_250_corner` |  | 2,5 x 2,6 x 2,9 | 10.234 / 1.824 / 709 | - |
| `wall_retain_250_end` |  | 4,0 x 1,9 x 2,9 | 10.478 / 1.905 / 559 | - |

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
- Appoggi e rovesci, controllati da `build.py` a ogni rigenerazione: `hang_up` porta il filo di ogni lanterna fino a ciò che ha sopra (o aggiunge una staffa), `line_backs` fodera le facce di cui si vedrebbe il retro da fuori. I pezzi col dorso nel terreno (muri di sostegno, rupi, banchine) restano aperti dietro: l'elenco è `SEPOLTI` in `craft.py`.
- Corde da 17 mm in su: tre trefoli attorcigliati nel solo LOD0; più sottili restano lisce.
- Grane di `assets/art/environments/materials/gorge/` provate come dettaglio triplanare: sulla corteccia aggiungono poco, sulle assi la fibra va di traverso (le assi girano, la proiezione no). Non sono collegate; per usarle servirebbe una seconda UV lungo la fibra.

Differenze volute dai concept: 9 e 16 hanno porte ad arco e non tonde; 29 ha tetti dritti e una teiera come insegna; la roccia di 30 appartiene al terreno.

## Usura e oggetti ai muri

`wear.py` si carica dopo `parts.py` e ne sostituisce le primitive: intonaco scrostato su mattoni o pietre, macchie e colature nei colori dei vertici, travi sbozzate con cavicchi e fenditure, tegole scivolate, spezzate o sollevate, muschio, cardini e serrature. Usa semi propri: porte e finestre restano dove erano. `clutter` appoggia ai muri liberi delle case abitate (`LIVED` in `build.py`) cataste, sacchi, botti, ruote, scope e secchi, lontano da porte e finestre; catasta e botti hanno la loro scatola di collisione.

`hp_village_kit_relief.png` è la normale di questo kit: il rilievo pulito di Material Maker con in più la grana di pietra e intonaco (`relief.py`). Rugosità, ombre nelle fughe e metallo vengono da `hp_house_kit_orm.png`. Le mappe sono già collegate nei GLB.

`base.py` rifà `house_a`, `house_b`, `house_long`, `house_thatch`, `barn` e `house_ruin` con i moduli di `hp_house_kit`, un seme per ogni modulo e la stessa usura. Si costruiscono solo se richieste per nome: `build.py <atlante> <uscita> house_a house_b ...`.

Confronto prima e dopo: `production/qa/evidence/environments/villaggio-usura-prima-dopo-2026-12-22.jpg`.

### Mestiere e segni di chi ci abita

- `craft.py` si carica dopo `wear.py`: pietre spaccate una per una con facce e angoli rotti propri, cantonali ammorsati (`quoins`), intonaco con crepe, rappezzi, colature e strappi su mattoni, pietrame o cannicciato, vetri piccoli inclinati uno per uno, tende. `door`, `win`, `arch_win`, `round_win`, `niche` e `depth_room` annotano un vano con `hole`; `finish` alla fine lo taglia in tutto quello che lo copre.
- `tales.py`: gli oggetti che raccontano chi ci abita. `WHO` e `ROWS` dicono quali vanno a ogni edificio, `TALES` li mette a mano dove serve. Chi aggiunge una casa abitata le assegna due o tre segni qui.
- `relief.py` ridisegna pietra e intonaco nell'atlante e nel rilievo: `python3 relief.py <albedo da atlas.py> <hp_house_kit_relief.png> <cartella>`. Va lanciato sull'uscita di `atlas.py`, mai su un atlante già passato.
- `light.py` va lanciato per ultimo, sulla cartella con le due mappe finite: ridipinge le teste dei tronchi e scrive `hp_village_kit_glow.png`, la mappa di emissione di finestre, lanterne e braci. È collegata solo nei GLB che hanno qualcosa di acceso; chi sostituisce `M_HP_HouseKit` deve conservare `emission_texture`. Per spegnere le luci di giorno basta portare a 0 `emission_energy_multiplier`.

Confronti: `production/qa/evidence/environments/villaggio-mestiere-{concept,prima-dopo,dettagli}-2026-12-22.jpg`.

## Moduli su più livelli (Stillmere)

In `../../stillmere/`, script `levels.py`. Si percorrono lungo Z di Godot, origine al centro a terra. Le scale salgono verso -Z; la faccia dei muri guarda +Z e i muri si affiancano lungo X. Passerella e ponte si ripetono ogni 4 e 5 m: travi e corde combaciano. Le pedate sporgono fino a 2 cm dalla rampa di collisione.

| Modulo | Cosa | Misure x, y, z (m) | Triangoli LOD0 / 1 / 2 |
|---|---|---|---|
| `marsh_stairs_stone` | rampa di pietra: larga 4 m, sale 2 m su 3,6 m | 6,7 x 4,4 x 2,5 | 14.181 / 3.946 / 926 |
| `marsh_stairs_wood` | scala di legno: larga 1,6 m, sale 3 m su 5 m | 3,3 x 5,9 x 4,2 | 13.896 / 2.752 / 830 |
| `marsh_retain_250` | muro di sostegno a secco 4 x 2,5 m | 4,9 x 2,9 x 2,8 | 10.075 / 2.092 / 506 |
| `marsh_retain_600` | muro di sostegno a secco 4 x 6 m, con travi | 4,9 x 3,0 x 6,3 | 15.151 / 3.390 / 845 |
| `marsh_walkway_high` | passerella alta: modulo di 4 m, largo 2, piano a 3 m | 3,7 x 4,1 x 4,2 | 12.568 / 2.396 / 636 |
| `marsh_bridge_pier` | ponte con pila: 5 m di campata, carreggiata 4 m, piano a 8 m | 6,6 x 5,0 x 9,3 | 39.641 / 9.292 / 2.405 |
| `marsh_bridge_span` | ponte, sola campata di 5 m, con un'asse rotta | 4,9 x 5,1 x 9,3 | 12.408 / 2.056 / 556 |

## Gola e villaggio dei boscaioli (Cedar Deep)

In `../../cedar_deep/`, script `cedar.py` e `cedar_rites.py` (radura dei Sette Fuochi e crinale di guardia, concept `cedar-deep-great-cedars` e `cedar-deep-watch-ridge`). Concept: `01-cedar-ponti` e `02-cedar-boscaioli` dei dieci ambienti approvati il 22/12/2026. Tronchi di riferimento: raggio 3,5 m.
I ponti corrono lungo X con l'origine a metà luce e quota 0 al piano di arrivo. Scala di radici e scivolo hanno l'origine al piede e salgono verso -Z di Godot. Anello, chiocciola e case sui tronchi hanno quota 0 al piano di calpestio; anello e chiocciola sono centrati sull'asse del tronco.

| Pezzo | Cosa | Misure x, y, z (m) | Triangoli LOD0 / 1 / 2 | Porte |
|---|---|---|---|---|
| `forest_log_bridge` | ponte: cedro abbattuto e spianato, luce 18 m, piano largo 2,4 m, corrimano di corda | 21,3 x 4,2 x 1,6 | 114.214 / 6.928 / 1.900 | - |
| `forest_rope_bridge_18` | ponte di corda: luce 18 m, largo 1,4 m, freccia 1 m | 21,1 x 3,4 x 1,7 | 28.498 / 3.556 / 1.222 | - |
| `forest_root_stairs` | scala di pietra e radici: larga 2 m, sale 2,5 m in 4 m; le rampe si mettono in fila | 3,8 x 4,9 x 3,6 | 23.784 / 3.646 / 1.222 | - |
| `forest_log_slide` | scivolo in un mezzo tronco: dislivello 6 m in 12 m | 4,0 x 13,3 x 7,3 | 28.492 / 3.584 / 864 | - |
| `forest_trunk_ring` | passerella ad anello per tronchi di raggio 3,5 m: piano da 3,7 a 5,6 m, varchi a +X e -X | 11,4 x 11,5 x 1,6 | 20.546 / 5.812 / 1.752 | - |
| `forest_spiral_stair` | chiocciola attorno allo stesso tronco: sale 6 m in 120 gradi e arriva a +X | 7,4 x 5,0 x 7,1 | 8.233 / 2.254 / 1.155 | - |
| `forest_trunk_ring_hatch` | come `forest_trunk_ring`, con botola fra 4 e 52 gradi da +X verso +Z per chi arriva dalla chiocciola | 11,6 x 11,6 x 1,6 | 21.832 / 5.684 / 1.787 | - |
| `forest_rope_rail` | corrimano di corda, modulo di 3 m lungo X, paletto a X = 0 | 3,0 x 0,5 x 1,1 | 3.076 / 399 / 91 | - |
| `forest_rope_rail_end` | paletto di testa: la corda arriva solo da -X; per l'altro capo si gira di 180 gradi | 1,9 x 0,6 x 1,2 | 2.930 / 361 / 67 | - |
| `forest_lantern_post` | palo con lanterna di corno, luce a circa 1,9 m | 1,2 x 1,0 x 2,6 | 6.583 / 1.258 / 654 | - |
| `forest_ledge_roots` | radici e muschio che pendono da un ciglio: origine sul bordo, roccia dietro, scende 2,4 m | 4,2 x 1,6 x 0,5 | 30.218 / 4.164 / 467 | - |
| `forest_tool_shed` | tettoia degli attrezzi con segoni, accette e banco | 7,8 x 5,3 x 4,4 | 36.046 / 8.173 / 2.472 | - |
| `forest_crane` | gru a mano con puleggia, rete e argano | 4,9 x 3,2 x 4,7 | 13.836 / 2.550 / 894 | - |
| `forest_saw_trestle` | cavalletto con tronco e segone a due mani | 5,4 x 3,7 x 1,7 | 9.836 / 2.080 / 727 | - |
| `forest_log_pile` | grande catasta, teste verso il davanti | 5,8 x 6,2 x 2,8 | 14.958 / 5.520 / 1.863 | - |
| `forest_log_giant` | tronco gigante a terra, raggio 1,25 m, lungo 9 m | 11,8 x 3,9 x 2,5 | 20.755 / 2.083 / 294 | - |
| `forest_stump_axe` | ceppo con accetta e legna spaccata | 2,7 x 2,3 x 1,4 | 6.883 / 1.314 / 462 | - |
| `forest_fire_ring` | falò con treppiede, paiolo e tre panche | 5,4 x 5,4 x 1,8 | 13.776 / 5.572 / 2.227 | - |
| `forest_ring_house` | casa tonda appesa a un tronco: origine al centro della casa, asse del tronco 5,7 m dietro (-Z in Godot) | 7,2 x 8,3 x 5,4 | 49.233 / 10.517 / 3.481 | 1 |
| `forest_bell_house` | casa alta col tetto a campana, due balconi, una porta a terra e una sul balcone | 8,2 x 8,5 x 12,1 | 101.887 / 17.763 / 5.315 | 2 |
| `forest_gallery_house` | casa lunga di tronchi rossi con galleria, due porte | 12,0 x 8,3 x 6,4 | 79.857 / 16.168 / 4.581 | 2 |
| `forest_cliff_house` | deposito di pietra da addossare alla roccia, che sta dietro (-Z in Godot) | 8,5 x 7,0 x 4,3 | 45.826 / 8.844 / 2.307 | 1 |
| `forest_great_roots` | corona di radici del grande cedro dei Sette Fuochi: undici contrafforti attorno a un tronco di raggio 7 m (non incluso), origine al centro del tronco; varco libero di circa 5 m verso il fronte (+Z in Godot), un poco a destra, per la pozza | 33,5 x 34,6 x 7,3 | 44.713 / 12.414 / 3.235 | - |
| `forest_fallen_giant` | cedro gigante schiantato, lungo 18 m e largo 3,2: capo a schegge verso -X, capo cavo verso +X (la collisione è piena) | 21,9 x 5,9 x 5,4 | 21.663 / 4.136 / 1.019 | - |
| `forest_fungus_log` | tronco muschioso lungo 7 m con funghi a mensola arancio e felci | 8,7 x 2,1 x 1,9 | 11.529 / 2.393 / 608 | - |
| `forest_cairn_axe` | tumulo di pietre muschiate con la scure piantata in cima e una striscia di stoffa rossa (si muove al vento) | 2,5 x 2,4 x 2,5 | 7.112 / 2.484 / 1.085 | - |
| `forest_hook_chain` | catena arrugginita con gancio: origine in alto, pende 6 m sotto. Senza collisione | 0,5 x 0,3 x 6,3 | 3.867 / 1.698 / 739 | - |
| `forest_rope_ladder` | scala di corda, pende da 12 m fino a terra, pioli ogni 0,38 m. Senza collisione | 1,0 x 0,5 x 12,1 | 7.249 / 1.281 / 330 | - |
| `forest_claw_bark` | cinque solchi di artiglio da posare su un tronco di raggio 3,5 m con asse sull'origine: centro a 6 m, davanti (+Z in Godot). Senza collisione | 2,4 x 0,6 x 3,0 | 4.983 / 1.481 / 301 | - |

## Borgo sotto la rovina

Script `ruins.py`, concept `hollow-plains-insieme-borgo-sotto-rovina.jpg`. I muri di contenimento `wall_retain_*` (anche `straight`, che è la variante a, `corner` ed `end`) hanno i conci del mastio, il ciglio erboso e l'edera a tralci; origine e ingombro non cambiano e i moduli si affiancano ogni 3 m lungo X. Le mura di cresta si leggono dai due lati e salgono verso +X.

| Pezzo | Cosa | Misure x, y, z (m) | Triangoli LOD0 / 1 / 2 |
|---|---|---|---|
| `wall_retain_250_b` | muro a secco alto 2,5 m, variante b, 3 m, senza edera | 3,7 x 1,7 x 3,0 | 4.807 / 1.268 / 342 |
| `wall_retain_250_c` | variante c, 3 m, edera fitta | 3,8 x 1,7 x 3,0 | 10.071 / 1.442 / 447 |
| `wall_retain_250_bulge` | spanciatura e breccia con le pietre a terra, 3 m | 3,6 x 2,1 x 2,9 | 9.469 / 1.808 / 614 |
| `wall_retain_250_half` | modulo da 1,5 m per le curve strette | 2,4 x 1,7 x 2,9 | 4.744 / 812 / 265 |
| `wall_retain_120_b` | muro a secco alto 1,2 m, variante b, 3 m, senza edera | 3,8 x 1,7 x 1,7 | 3.903 / 900 / 262 |
| `wall_retain_120_c` | variante c, 3 m, edera fitta | 3,8 x 1,6 x 1,6 | 5.763 / 1.052 / 319 |
| `wall_retain_120_bulge` | spanciatura e breccia con le pietre a terra, 3 m | 3,8 x 2,3 x 1,6 | 7.193 / 1.350 / 525 |
| `wall_retain_120_half` | modulo da 1,5 m per le curve strette | 2,4 x 1,7 x 1,7 | 2.900 / 578 / 204 |
| `stairs_worn` | gradoni consumati: passaggio 3,4 m, sale 3,25 m su 7,8 m, origine al centro come `stairs_ramp` | 5,7 x 8,1 x 3,6 | 11.766 / 2.947 / 1.511 |
| `stairs_worn_curve` | gradoni consumati ad arco di 35 gradi, passaggio 4,5 m, sale 3,25 m; origine al centro della corda di 7,8 m, esce verso +X | 7,0 x 9,9 x 3,5 | 12.129 / 2.963 / 1.510 |
| `stairs_worn_curve_m` | la stessa, specchiata | 6,9 x 9,9 x 3,5 | 12.270 / 2.965 / 1.508 |
| `beehive_skep` | arnia di paglia sfusa sul banchetto | 1,5 x 1,3 x 1,0 | 1.676 / 526 / 145 |
| `castle_crest_a` | mura di cresta, 6 m, alte circa 4 m | 6,8 x 4,7 x 4,5 | 27.630 / 4.737 / 1.114 |
| `castle_crest_b` | mura di cresta, 6 m, alte circa 6 m | 7,0 x 4,2 x 6,9 | 29.752 / 6.236 / 1.368 |
| `castle_crest_c` | mura di cresta, 6 m, alte circa 8 m, due finestre | 6,7 x 3,8 x 8,4 | 34.851 / 7.930 / 1.967 |
| `castle_arch_great` | grande arco a sesto acuto: luce 6 m, alto 8,5 m | 11,6 x 3,8 x 9,1 | 41.906 / 8.645 / 2.323 |

## Villaggio su palafitte (Stillmere)

In `../../stillmere/`, script `marsh.py`, concept `05-stillmere-palafitte.jpg`. La quota 0 è il pelo dell'acqua e i pali scendono a -2 m: ogni palafitta si può alzare fino a 1,4 m se il fondo è vicino. Attrezzi, panni e stenditoi hanno la quota 0 sul piano dove poggiano (0,6 m sul pontile). `tar_hull` fa lo scafo a fasciame sovrapposto e serve anche a `marsh_boat_shop`.

| Modulo | Cosa | Misure x, y, z (m) | Triangoli LOD0 / 1 / 2 | Porte |
|---|---|---|---|---|
| `marsh_house_small` | palafitta piccola, piano a 3 m, timpano sul fronte, scala a pioli | 5,7 x 6,4 x 7,8 | 47.389 / 10.863 / 3.323 | 1 |
| `marsh_house_gable` | palafitta media, piano a 3 m, ballatoio su tre lati | 8,7 x 7,3 x 8,4 | 66.314 / 14.729 / 4.510 | 1 |
| `marsh_house_two` | palafitta a due livelli: bottega a 1,2 m, casa e ballatoio a 3,6 m | 7,8 x 6,5 x 9,0 | 80.520 / 18.257 / 5.627 | 2 |
| `marsh_smokehouse` | affumicatoio: magazzino a 1,2 m, casa dal capo tondo e balcone a 4,1 m, lanterna di fumo sul tetto | 11,4 x 9,1 x 11,1 | 110.636 / 25.425 / 8.932 | 2 |
| `marsh_boat_house` | barca-bottega: scafo nero di pece su piano a 1,2 m, laboratorio aperto a 1,9 m | 11,0 x 6,1 x 8,0 | 58.573 / 12.459 / 3.890 | 1 |
| `marsh_watchtower` | torre di vedetta storta: quattro rampe esterne percorribili da 0,9 a 9,3 m, casotto con lanterna | 8,1 x 7,0 x 14,7 | 59.974 / 13.663 / 5.388 | 1 |
| `marsh_pier_4` | pontile: modulo di 4 m, largo 2,6, piano a 0,6 m | 4,7 x 4,0 x 1,6 | 8.035 / 1.651 / 291 | 0 |
| `marsh_pier_4_b` | pontile, variante con un'asse mancante | 4,9 x 4,2 x 1,6 | 13.283 / 2.213 / 462 | 0 |
| `marsh_pier_end` | testa di pontile con lanterna, scaletta e nasse (il lato aperto guarda -Z) | 4,7 x 4,5 x 2,9 | 17.919 / 3.393 / 879 | 0 |
| `marsh_catwalk_6` | passerella di corda: campata di 6 m, larga 1,3; capi a 1,2 m, centro a 0,95 m | 3,7 x 6,3 x 2,4 | 14.213 / 1.417 / 390 | 0 |
| `marsh_reed_boat` | barca di canne, galleggia a quota 0 | 5,4 x 1,7 x 1,2 | 10.116 / 2.214 / 537 | 0 |
| `marsh_net_rack` | stenditoio di reti, 4 m | 4,7 x 1,4 x 2,3 | 18.496 / 3.997 / 671 | 0 |
| `marsh_fish_rack` | essiccatoio di pesce, 3 m | 4,2 x 2,2 x 2,4 | 6.748 / 2.875 / 1.057 | 0 |
| `marsh_laundry` | panni stesi, 4 m | 4,7 x 1,2 x 2,4 | 7.007 / 1.644 / 220 | 0 |
| `marsh_fish_traps` | gruppo di nasse e barile | 3,1 x 2,5 x 0,9 | 14.469 / 2.399 / 669 | 0 |
| `marsh_reed_bed` | canneto con tife e ninfee, senza collisione | 4,7 x 3,3 x 2,8 | 3.118 / 624 / 70 | 0 |
| `marsh_reed_bed_b` | canneto piccolo | 3,3 x 2,9 x 2,4 | 2.030 / 336 / 46 | 0 |

Confronto: `production/qa/evidence/environments/stillmere-palafitte-concept-2026-12-22.jpg`.

## Borgo di montagna (Eight Vales)

In `../../eight_vales/`, script `vales.py`, concept `06-eight-vales-borgo.jpg`. Tetti d'ardesia ricurvi con travi di colmo rialzate, chiazze di neve e muschio, lanterne rosse. Terrazze di 3 m: il ciglio del muro sta sulla linea del modulo e il terreno dietro parte circa 0,5 m più indietro, perché il muro è inclinato. Scale e muri nascono da `ruins.py` con la pietra più chiara (`in_stone`). Bottega del tè e mulino hanno gli stessi tetti; nomi e origini non cambiano.

| Modulo | Cosa | Misure x, y, z (m) | Triangoli LOD0 / 1 / 2 | Porte |
|---|---|---|---|---|
| `mountain_house_green` | casa col timpano a travi verdi, porta verde, tetto ricurvo | 6,2 x 6,3 x 5,4 | 36.687 / 8.812 / 3.506 | 1 |
| `mountain_house_red` | casa bassa con porta rossa e tettoia laterale | 7,2 x 5,1 x 5,0 | 32.354 / 7.628 / 3.547 | 1 |
| `mountain_bakery` | forno in intonaco rosso: due bocche accese, tenda a righe, banco del pane | 7,4 x 6,0 x 5,0 | 52.825 / 8.432 / 3.317 | 1 |
| `mountain_corner_shop` | bottega d'angolo con due banchi, barili e tendine | 7,0 x 6,5 x 5,4 | 52.286 / 12.476 / 5.044 | 2 |
| `mountain_teahouse` | casa da tè a due piani, legno verde e rosso, ballatoio, lanterne | 8,7 x 7,7 x 8,3 | 89.273 / 21.304 / 8.195 | 1 |
| `mountain_pavilion` | padiglione ottagonale col tetto verde | 6,2 x 6,5 x 5,7 | 27.935 / 6.554 / 2.976 | 1 |
| `mountain_gatehouse` | torretta di arrivo del ponte, porta a 0,9 m, scala di pietra | 4,8 x 5,4 x 4,5 | 26.215 / 7.336 / 2.952 | 1 |
| `mountain_house_balcony` | casa alta col ballatoio | 7,5 x 5,5 x 7,1 | 50.673 / 11.890 / 5.592 | 2 |
| `mountain_covered_bridge` | ponte coperto: modulo di 6 m lungo X, quota 0 al piano | 7,0 x 3,4 x 3,6 | 14.800 / 3.404 / 1.630 | - |
| `mountain_bridge_pillar` | pila di pietra per il ponte: testa a -0,3 m, scende 5 m | 3,6 x 3,4 x 0,2 | 12.123 / 5.234 / 2.588 | - |
| `mountain_bridge_arc` | ponticello ad arco, 5 m lungo X, sale 0,55 m | 6,4 x 2,4 x 1,4 | 4.268 / 1.168 / 684 | - |
| `mountain_banners` | stendardi su corda tra due pali | 5,5 x 1,1 x 3,9 | 4.658 / 800 / 279 | - |
| `mountain_retain_300_straight` | muro di sostegno chiaro 3 x 3 m | 3,7 x 1,7 x 3,5 | 10.235 / 1.600 / 462 | - |
| `mountain_retain_300_b` | lo stesso, variante b | 3,7 x 1,8 x 3,4 | 5.251 / 1.322 / 353 | - |
| `mountain_retain_300_c` | lo stesso, variante c | 3,6 x 1,8 x 3,5 | 12.089 / 1.768 / 502 | - |
| `mountain_retain_300_half` | mezzo modulo, 1,5 m | 2,3 x 1,7 x 3,4 | 5.672 / 1.088 / 334 | - |
| `mountain_retain_300_corner` | angolo | 2,4 x 2,4 x 3,4 | 9.490 / 2.042 / 742 | - |
| `mountain_retain_300_end` | testata | 3,7 x 2,3 x 3,4 | 11.996 / 2.043 / 638 | - |
| `mountain_retain_120_straight` | muretto 3 x 1,2 m | 3,9 x 1,6 x 1,6 | 6.381 / 1.152 / 349 | - |
| `mountain_retain_120_b` | lo stesso, variante b | 3,6 x 1,6 x 1,6 | 3.579 / 922 / 270 | - |
| `mountain_stairs` | scala consumata larga 2,6 m, sale 3,25 m | 4,9 x 8,4 x 3,7 | 11.943 / 2.929 / 1.493 | - |
| `mountain_stairs_curve` | la stessa in curva di 35 gradi | 7,0 x 9,8 x 3,4 | 12.210 / 2.973 / 1.519 | - |
| `mountain_stairs_curve_m` | la curva specchiata | 7,2 x 9,8 x 3,5 | 11.799 / 2.974 / 1.517 | - |
| `mountain_paving_a` | lastricato 4 x 4 m, sporge 6 cm, bordo sfrangiato; si ruota di 90 gradi per variare; senza collisione, vale quella del terreno | 4,3 x 4,5 x 0,3 | 3.423 / 1.300 / 200 | - |
| `mountain_paving_b` | lo stesso, variante b | 4,4 x 4,4 x 0,3 | 3.333 / 1.670 / 240 | - |
| `mountain_irises` | ciuffo di iris viola, senza collisione | 0,8 x 0,9 x 0,9 | 3.234 / 302 / 80 | - |

## Piazza e cortile dei mestieri

Script `square.py`, concept `hollow-plains-insieme-piazza-mercato` e `hollow-plains-insieme-cortile-mestieri`. Nella stessa revisione: `shop_smithy` ha un focolare con arco di conci, mucchio di carboni accesi, cappa e pareti annerite; le fiamme non ci sono più, fuoco e luce si mettono nel punto locale (-1,35, 1,15, -0,85) di Godot. `house_bridge` ha la volta in conci e un lampione al centro del passaggio: fiamma nel punto (0, 2,2, 0), sotto restano 2 m liberi.

| Pezzo | Cosa | Misure x, y, z (m) | Triangoli LOD0 / 1 / 2 |
|---|---|---|---|
| `well_roofed` | pozzo tondo con tettoia di scandole, verricello, secchio appeso e due a terra | 3,1 x 3,0 x 3,2 | 13.119 / 4.998 / 1.908 |
| `trough_stone` | vasca di pietra con acqua, cannella su palo, due secchi; pelo dell'acqua a 0,6 m | 2,8 x 2,2 x 1,1 | 4.195 / 1.584 / 622 |
| `garden_wall_250` | muro di cinta intonacato con zoccolo e copertina, 3 m lungo X, alto 2,5 m, spesso 0,4 | 3,7 x 1,6 x 2,5 | 5.393 / 1.662 / 810 |
| `garden_wall_250_b` | lo stesso, variante b con edera sul davanti | 3,5 x 1,5 x 2,5 | 9.630 / 2.086 / 921 |
| `garden_wall_250_c` | lo stesso, variante c | 3,5 x 1,4 x 2,5 | 5.666 / 2.060 / 1.029 |
| `garden_wall_pillar` | pilastro 0,7 x 0,7 m, alto 2,9, per angoli, testate e cancelli | 1,7 x 1,7 x 3,0 | 4.387 / 2.616 / 1.340 |

## Porto di Narrows

In `../../narrows/`, script `coast.py`, concept `09-narrows-porto.jpg`. Intonaco rosa, legno verde mare, legno di deriva sui colmi. `coast_fishmonger` ha ora il tetto di valve a ventaglio e l'insegna intagliata a pesce, `coast_tide_tower` il cappuccio della porta tondo e gli scogli sfaccettati: nomi, porte e origini non cambiano.

| Modulo | Cosa | Misure x, y, z (m) | Triangoli LOD0 / 1 / 2 | Porte |
|---|---|---|---|---|
| `coast_house_pink` | casa rosa di testa: timpano sul fronte, zoccolo di pietra, scala e ballatoio a destra (piano interno a 0,95 m) | 6,5 x 6,7 x 6,1 | 47.846 / 14.268 / 6.242 | 1 |
| `coast_house_pink_long` | casa rosa lunga con loggia di legno (piano a 0,45 m) | 9,6 x 5,4 x 5,4 | 47.479 / 12.602 / 5.816 | 1 |
| `coast_boat_cabin_a` | capanna rosa sotto uno scafo rovesciato legato con funi, camino di ferro | 7,1 x 5,4 x 5,4 | 27.010 / 7.592 / 2.877 | 1 |
| `coast_boat_cabin_b` | la stessa idea, più piccola e senza camino | 6,5 x 5,2 x 4,9 | 25.304 / 6.748 / 2.616 | 1 |
| `coast_net_house` | casa delle reti: torre di pietra di 3 m e casotto di legno con ballatoio. Il retro si accosta a un gradone di 3 m, da cui si entra | 5,4 x 4,8 x 6,7 | 70.862 / 19.038 / 6.805 | 2 |
| `coast_quay_house` | casa bassa di assi rosse con tettoia e pesci appesi | 9,4 x 5,3 x 4,7 | 34.701 / 9.893 / 4.524 | 1 |
| `coast_house_teal` | `coast_house_pink` in color acqua con imposte corallo, per la riva sopravvento (piano interno a 0,95 m) | 6,5 x 6,7 x 6,1 | 47.831 / 14.280 / 6.273 | 1 |
| `coast_house_teal_long` | `coast_house_pink_long` in un acqua più scuro, con loggia di legno (piano a 0,45 m) | 9,6 x 5,4 x 5,4 | 47.060 / 12.326 / 5.681 | 1 |
| `coast_boat_cabin_teal` | `coast_boat_cabin_a` in color acqua: capanna sotto lo scafo rovesciato | 7,0 x 5,4 x 5,4 | 26.718 / 7.354 / 2.787 | 1 |
| `coast_quay_house_teal` | `coast_quay_house` in color acqua | 9,3 x 5,2 x 4,7 | 33.903 / 9.441 / 4.296 | 1 |
| `coast_loft_house` | loft delle reti: zoccolo di pietra, stanza di legno col timpano sul fronte, ballatoio con grandi reti appese e scala esterna (ballatoio a 2,6 m) | 5,9 x 5,3 x 6,7 | 74.826 / 19.686 / 7.246 | 2 |
| `coast_gallery_houses` | due case rosa alte unite da una galleria coperta a 2,55 m, con passaggio sotto | 10,3 x 5,3 x 6,4 | 82.864 / 21.422 / 9.399 | 4 |
| `coast_shell_house` | casa stretta a due piani, piano alto a sbalzo, tetto ripido di conchiglie rosa, banco e pesci appesi | 5,5 x 5,2 x 6,8 | 62.518 / 17.772 / 6.760 | 1 |
| `coast_quay_300_a` | banchina, modulo di 3 m: muro, pali, cordolo, lastricato profondo 2 m. Calpestio a 2 m sopra la sabbia | 3,9 x 3,6 x 2,5 | 5.844 / 1.665 / 443 |  |
| `coast_quay_300_b` | come sopra, con scaletta e attrezzi | 3,9 x 3,6 x 2,6 | 10.845 / 2.663 / 726 |  |
| `coast_quay_300_corner` | come sopra, con lo spigolo a destra | 4,0 x 3,5 x 2,9 | 6.506 / 2.243 / 630 |  |
| `coast_quay_300_deck` | come sopra, con pontile di legno che sporge 2,75 m | 4,0 x 5,5 x 2,9 | 14.974 / 3.629 / 957 |  |
| `coast_quay_300_steps` | come sopra, con la scala di legno fino alla sabbia | 4,0 x 6,0 x 2,9 | 8.861 / 2.021 / 629 |  |
| `coast_stairs` | scala di pietra stretta tra i gradoni: sale 3,25 m su 7,8 m, paletti e corda | 3,9 x 8,1 x 4,2 | 12.990 / 3.225 / 1.657 |  |
| `coast_smack` | barca da pesca con albero, sartie e vela raccolta, in secca sui puntelli | 6,9 x 4,4 x 5,4 | 27.561 / 6.374 / 1.755 |  |
| `coast_rowboat` | barca a remi | 4,1 x 2,3 x 1,2 | 12.266 / 3.748 / 1.008 |  |
| `coast_rowboat_teal` | barca a remi con corso verde mare | 3,8 x 2,2 x 1,2 | 12.182 / 3.672 / 996 |  |
| `coast_catch` | pescato: casse di pesce, nasse, galleggianti e rete | 3,4 x 1,8 x 1,2 | 19.685 / 5.145 / 1.338 |  |

`coast_loft_house`, `coast_gallery_houses` e `coast_shell_house` stanno in coda a `ALL` in `build.py` (dizionario `CRAG` di `coast.py`), così i semi dei pezzi già approvati non cambiano. Nel catalogo `narrows_objects.json` le case sono `building` con le loro ante (`doors`, dalle `porte` di `stats.json`: `at` = x, z, -y).

Per montarlo: sabbia a quota 0, banchina a 2 m, primo gradone a 5,25 m, secondo a 8,5 m (una `coast_stairs` tra un livello e l'altro). `coast_net_house` va sul primo gradone, col retro contro il secondo. Le barche appoggiano a quota 0 con la prua verso -X; in acqua si abbassano di circa 0,25 m. I conci e i pali della banchina scendono 0,5 m sotto la sabbia.

## Mercato di Scrivenhold

In `../../scrivenhold/`, script `hold.py`, concept `08-scrivenhold-mercato.jpg`. Conci color crema, intonaco chiaro, ardesia azzurra, travi scure. Prefisso `hold_`.

| Modulo | Cosa | Misure x, y, z (m) | Triangoli LOD0 / 1 / 2 | Porte |
|---|---|---|---|---|
| `hold_wing_400_a` | ala su portico aperto, passo 4 m | 5,1 x 6,1 x 8,4 | 23.920 / 5.287 / 2.306 | 1 |
| `hold_wing_400_dormer` | come sopra, con abbaino | 5,1 x 6,1 x 8,6 | 26.063 / 5.861 / 2.698 | 1 |
| `hold_wing_400_gate` | ala con portone chiuso | 5,1 x 6,0 x 8,4 | 19.381 / 4.712 / 2.099 |  |
| `hold_wing_400_shop` | ala con porta, vetrina e insegna | 5,1 x 6,5 x 8,4 | 21.006 / 4.942 / 2.127 |  |
| `hold_wing_end` | testata con timpano a travi e camino, si accosta al capo destro di una fila (origine sul giunto) | 1,4 x 5,9 x 9,6 | 15.441 / 5.174 / 2.169 |  |
| `hold_corner_house` | casa d'angolo con androne, abbaino e camino | 7,8 x 7,7 x 11,9 | 63.736 / 18.297 / 7.408 |  |
| `hold_timber_house` | casa a graticcio sporgente su base di pietra | 6,3 x 6,7 x 10,5 | 44.419 / 12.032 / 5.248 |  |
| `hold_clock_tower` | torre dell'orologio, quadranti sui quattro lati | 5,8 x 5,8 x 19,6 | 48.181 / 19.518 / 8.122 |  |
| `hold_terrace_400` | terrazza con balaustra sopra il portico, passo 4 m, piano a 3,6 m | 4,9 x 5,9 x 4,7 | 16.436 / 5.611 / 1.992 | 1 |
| `hold_stairs_360` | scala esterna al piano alto: sale 3,6 m in 5,4 m, più 1,5 m di pianerottolo (origine al piede) | 3,5 x 8,0 x 4,2 | 21.031 / 10.434 / 4.143 |  |
| `hold_plaza_stairs` | scala tra le due piazze: sale 1,6 m in 3 m (origine al piede) | 4,3 x 4,1 x 2,2 | 6.308 / 3.428 / 1.397 |  |
| `hold_plaza_wall_300` | muro tra le due piazze, 3 m, con parapetto | 3,8 x 1,5 x 2,3 | 2.130 / 800 / 359 |  |
| `hold_plaza_wall_300_b` | come sopra, con targa e lanterna | 3,8 x 1,6 x 2,3 | 2.435 / 938 / 411 |  |
| `hold_plaza_pillar` | pilastro d'angolo con vaso | 1,6 x 1,6 x 3,4 | 4.043 / 1.030 / 454 |  |
| `hold_fountain` | fontana con coppa e zampilli | 5,8 x 5,9 x 3,0 | 26.314 / 4.120 / 1.443 |  |
| `hold_stall_bread` | banco del pane | 3,6 x 2,2 x 2,6 | 14.749 / 1.560 / 859 |  |
| `hold_stall_greens` | banco degli ortaggi | 3,7 x 2,1 x 2,6 | 11.065 / 2.406 / 1.334 |  |
| `hold_stall_books` | banco di libri e carte | 3,6 x 2,1 x 2,6 | 4.399 / 1.468 / 902 |  |
| `hold_stall_cloth` | banco delle stoffe | 3,6 x 2,2 x 2,6 | 3.849 / 1.552 / 902 |  |
| `hold_topiary_a` | alberello potato a palla | 1,7 x 1,5 x 2,4 | 15.646 / 891 / 242 |  |
| `hold_topiary_b` | alberello a due palle | 1,6 x 1,8 x 2,5 | 15.189 / 997 / 290 |  |
| `hold_handcart` | carretto a mano | 2,8 x 1,8 x 1,0 | 6.894 / 1.256 / 688 |  |
| `hold_paving_a` | lastricato 4 x 4 m (senza collisione) | 4,4 x 4,4 x 0,3 | 3.553 / 1.510 / 220 |  |
| `hold_paving_b` | variante | 4,4 x 4,5 x 0,3 | 3.173 / 1.320 / 240 |  |

Per montarlo: piazza bassa a quota 0, corte alta a 1,6 m. Le ali si accostano a passo di 4 m con la fronte 2,4 m davanti all'origine; `hold_terrace_400` entra nella stessa fila. Un capo di fila visibile vuole `hold_wing_end`, altrimenti si vede il portico in sezione.

## Viale della Cancelleria (Scrivenhold)

In `../../scrivenhold/`, script `avenue.py`, concept `07-scrivenhold-viale.jpg`. Conci squadrati grigi, ardesia blu inchiostro, imposte blu, stendardi color ceralacca. Prefisso `hold_`.

| Modulo | Cosa | Misure x, y, z (m) | Triangoli LOD0 / 1 / 2 | Porte |
|---|---|---|---|---|
| `hold_palazzo_800_a` | palazzo a schiera, passo 8 m, quattro piani: imposte blu, due balconi, stendardo | 8,9 x 6,7 x 17,9 | 66.170 / 14.512 / 7.197 | - |
| `hold_palazzo_800_b` | come sopra, con balcone continuo al primo piano e tre abbaini | 9,0 x 6,7 x 17,9 | 69.590 / 15.085 / 7.537 | - |
| `hold_palazzo_800_c` | come sopra, con portone carraio e finestre a coppie | 9,0 x 6,8 x 17,9 | 62.414 / 14.160 / 7.130 | - |
| `hold_sky_gallery` | galleria sospesa su mezzo arco: esce dal muro 8,6 m, corridoio e loggia, piano a 6,9 m | 4,6 x 9,5 x 11,2 | 35.243 / 6.448 / 2.500 | 1 |
| `hold_chancellery` | palazzo della Cancelleria: 14 m, sei colonne giganti, timpano, torretta con orologio | 15,1 x 10,7 x 27,2 | 90.909 / 29.444 / 14.157 | - |
| `hold_grand_stairs` | scalea larga 8 m: sale 1,6 m in 3,6 m (origine al piede) | 9,3 x 4,8 x 2,6 | 2.173 / 1.462 / 855 | - |
| `hold_canal_400` | canale incassato, passo 4 m, luce 3,6 m, acqua a -1,3 m, ringhiere | 4,5 x 4,1 x 1,0 | 6.447 / 1.168 / 327 | - |
| `hold_canal_400_bridge` | come sopra, con ponticello ad arco largo 3 m | 5,0 x 4,1 x 1,4 | 13.497 / 2.942 / 1.295 | - |
| `hold_street_lamp` | lampione di ghisa, luce a circa 3,1 m | 1,3 x 1,6 x 4,0 | 1.966 / 763 / 331 | - |
| `hold_notice_board` | bacheca con sei fogli senza testo leggibile | 2,9 x 1,1 x 2,9 | 3.888 / 1.290 / 385 | - |
| `hold_bollards` | tre paletti con catena, 3 m | 3,7 x 1,3 x 1,0 | 1.555 / 484 / 171 | - |
| `hold_paving_grey` | selciato grigio 4 x 4 m | 4,5 x 4,4 x 0,3 | 3.503 / 1.280 / 200 | - |

Per montarlo: terrazze ogni 16 m, ciascuna 1,6 m più alta, con `hold_grand_stairs` al centro e `hold_plaza_wall_300` ai lati. I palazzi si accostano a passo di 8 m con la fronte 2,6 m davanti all'origine; i fianchi sono lisci, quindi un capo di fila visibile va coperto. La Cancelleria sporge di 0,9 m rispetto ai palazzi che le stanno accanto. `hold_sky_gallery` si appoggia al muro di un palazzo con la sua origine sulla linea della facciata. Il canale vuole un buco di 3,6 m nel terreno, profondo 2,2 m. Le luci dei lampioni le mette il livello.

## Costa di Floe

In `../../floe/`, script `floe.py`, concept `10-floe-costa.jpg`. Ossa e corna, pelli cucite, roccia grigio bruna, ghiaccio turchese. Prefisso `floe_`. Il falò del concept è `forest_fire_ring` (Cedar Deep).

| Modulo | Cosa | Misure x, y, z (m) | Triangoli LOD0 / 1 / 2 | Porte |
|---|---|---|---|---|
| `floe_bone_hall` | sala lunga di costole di balena e pelli cucite, porta blu, spina dorsale sul colmo | 8,5 x 10,5 x 3,9 | 70.002 / 13.662 / 3.195 | - |
| `floe_tent_a` | tenda di pelli a dieci lati, corna in cima, tiranti e frange | 6,1 x 5,7 x 3,5 | 21.389 / 4.164 / 1.037 | - |
| `floe_tent_b` | come sopra, più bassa | 6,1 x 5,6 x 3,3 | 20.345 / 3.967 / 973 | - |
| `floe_sod_house` | casa di pietra col tetto di zolle | 8,0 x 6,2 x 2,5 | 50.779 / 11.605 / 2.481 | - |
| `floe_fish_rack` | rastrelliera col pesce ad asciugare | 4,1 x 1,0 x 2,2 | 4.439 / 1.380 / 427 | - |
| `floe_sled` | slitta carica | 3,6 x 1,3 x 1,0 | 8.816 / 2.667 / 791 | - |
| `floe_windbreak_300` | paravento di pelli, passo 3 m | 3,7 x 1,1 x 1,5 | 5.512 / 1.329 / 295 | - |
| `floe_windbreak_corner` | paravento ad angolo | 2,7 x 2,8 x 1,7 | 9.153 / 2.111 / 517 | - |
| `floe_cairn` | ometto di pietre con corna | 2,9 x 2,3 x 2,3 | 9.126 / 2.727 / 1.007 | - |
| `floe_brazier` | braciere su treppiede | 1,8 x 1,7 x 1,7 | 3.815 / 1.197 / 367 | - |
| `floe_banner_post` | palo con stendardo | 2,0 x 1,5 x 3,6 | 4.271 / 1.327 / 431 | - |
| `floe_supplies` | rotoli di pelle, legna, barile, cesta | 2,9 x 1,9 x 0,6 | 5.369 / 1.647 / 531 | - |
| `floe_ice_cave` | grotta di ghiaccio, bocca larga circa 6 m, profonda circa 10; roccia a blocchi e dorso innevato | 15,4 x 14,6 x 9,4 | 13.521 / 4.148 / 1.245 | - |
| `floe_cliff_600_a` | rupe alta 7,4 m, passo 6 m | 7,5 x 6,7 x 7,7 | 8.565 / 1.991 / 453 | - |
| `floe_cliff_600_b` | come sopra, variante | 7,5 x 6,7 x 7,7 | 8.565 / 1.961 / 453 | - |
| `floe_cliff_corner` | angolo sporgente di 90 gradi: unisce due rupe (origine sul capo di partenza) | 6,1 x 6,4 x 7,6 | 8.603 / 1.952 / 494 | - |
| `floe_cliff_stairs` | costone di roccia con la scala: 12 m, da quota 0 a 7,4 (origine al piede) | 12,1 x 13,3 x 7,8 | 35.807 / 7.271 / 2.271 | - |
| `floe_snow_stairs` | rampa sola: sale 2,4 m in 4 m | 3,6 x 4,5 x 2,9 | 8.447 / 1.569 / 565 | - |
| `floe_snow_hill` | dosso con rocce, sul piano alto; i fianchi non si salgono | 14,0 x 11,0 x 3,1 | 7.091 / 1.613 / 393 | - |
| `floe_snow_rock_a` | scoglio spaccato innevato | 4,9 x 3,9 x 2,4 | 5.951 / 1.342 / 373 | - |
| `floe_snow_rock_b` | come sopra, basso | 4,2 x 3,0 x 1,0 | 6.077 / 1.402 / 373 | - |
| `floe_snow_ground_400_a` | neve in rilievo 4 x 4 m | 4,0 x 4,0 x 0,1 | 1.859 / 399 / 33 | - |
| `floe_snow_ground_400_b` | come sopra, con impronte di zampa | 4,0 x 4,0 x 0,0 | 3.290 / 1.599 / 33 | - |
| `floe_snow_ground_400_c` | come sopra, con solchi di slitta e passi | 4,0 x 4,0 x 0,1 | 2.427 / 927 / 33 | - |
| `floe_snow_drift` | cumulo portato dal vento | 4,6 x 2,3 x 0,7 | 989 / 240 / 63 | - |
| `floe_shelf_edge_400_a` | bordo della banchisa, passo 4 m, mare a -1,2 | 4,0 x 3,2 x 0,1 | 1.700 / 448 / 102 | - |
| `floe_shelf_edge_400_b` | come sopra, variante | 4,0 x 3,3 x 0,1 | 2.106 / 620 / 102 | - |
| `floe_ice_plate_a` | lastre galleggianti (quota 0 = pelo dell'acqua) | 5,3 x 3,6 x 0,6 | 848 / 379 / 110 | - |
| `floe_ice_plate_b` | come sopra, variante | 4,1 x 3,1 x 0,2 | 1.224 / 518 / 110 | - |
| `floe_ice_crystals_a` | cristalli di ghiaccio | 3,3 x 2,3 x 2,3 | 1.434 / 311 / 78 | - |
| `floe_ice_crystals_b` | come sopra, bassi e larghi | 3,4 x 2,4 x 0,7 | 1.938 / 467 / 69 | - |
| `floe_iceberg_a` | iceberg con guglia (quota 0 = pelo dell'acqua) | 16,6 x 13,0 x 7,5 | 6.438 / 1.583 / 289 | - |
| `floe_iceberg_b` | iceberg a tavola | 12,9 x 10,0 x 3,0 | 6.438 / 1.583 / 289 | - |
| `floe_whale_bones` | scheletro di balena sulla neve: si passa fra le costole | 7,5 x 22,7 x 5,1 | 24.055 / 7.354 / 1.555 | - |
| `floe_serac_a` | torre di ghiaccio spezzata | 9,1 x 7,2 x 6,2 | 8.762 / 2.039 / 387 | - |
| `floe_serac_b` | torre di ghiaccio bassa e larga | 11,1 x 5,9 x 3,0 | 8.871 / 2.033 / 387 | - |
| `floe_ice_arch` | arco di ghiaccio con stalattiti: ci si passa sotto | 15,0 x 5,7 x 6,1 | 6.948 / 1.582 / 321 | - |
| `floe_rock_tor` | torrione di roccia con neve sulle cenge | 9,9 x 7,8 x 6,8 | 10.463 / 2.499 / 645 | - |
| `floe_mountain_a` | montagna da sfondo | 90,0 x 60,0 x 38,1 | 16.931 / 4.233 / 1.059 | - |
| `floe_mountain_b` | come sopra, due cime | 70,0 x 48,0 x 29,8 | 16.931 / 4.233 / 1.059 | - |

Per montarla: neve in rilievo a griglia di 4 m sotto tutto il campo, cumuli sopra le giunte, bordo della banchisa verso il mare. Le rupi vanno in fila a passo 6 m sul piano e a 5,5 m in curva; `floe_cliff_stairs` si infila fra due rupi col fondo 0,5 m dentro la fila. Il piano alto è a 7,4 m, con `floe_snow_hill` dietro per spezzare la linea. Montagne a 150-250 m e iceberg a 40-100 m chiudono l'orizzonte. Dentro la grotta serve una luce turchese.

### La riva dei cacciatori

Script `floe_coast.py`, concept 10 e capitolo 11. Zero crediti.

| Modulo | Cosa | Misure x, y, z (m) | Triangoli LOD0 / 1 / 2 | Porte |
|---|---|---|---|---|
| `floe_jetty_300` | modulo del pontile, passo 3 m lungo Z, largo 2,2: piano a quota 0 come la banchisa, mare a -1,2; costola con lanterna | 3,3 x 3,1 x 1,8 | 14.168 / 2.918 / 461 | - |
| `floe_jetty_end` | testata del pontile: arco di costole, quattro gradini (collisione a rampa, 33 gradi) e pianale basso a -0,8 per le barche | 3,3 x 5,5 x 2,5 | 20.194 / 4.069 / 808 | - |
| `floe_jetty_ramp` | rampa di 3 m che scende di 0,5 dal piano verso +Z, senza gradini | 2,7 x 3,1 x 0,8 | 8.033 / 1.284 / 286 | - |
| `floe_umiak` | barca di pelli da carico, 7 m; in acqua va a quota mare -0,28 | 8,3 x 2,1 x 1,4 | 36.054 / 5.777 / 1.222 | - |
| `floe_kayak` | kayak di pelle con arpione, pagaia e galleggiante; in acqua a quota mare -0,16 | 5,1 x 0,8 x 0,6 | 10.900 / 2.215 / 564 | - |
| `floe_hull_shed` | rimessa sotto uno scafo rovesciato, si entra; dentro un kayak in riparazione | 6,7 x 9,1 x 3,4 | 74.705 / 20.898 / 4.922 | - |
| `floe_sled_shop` | bottega delle slitte: tettoia di pelli, slitta in costruzione, banco | 6,2 x 5,4 x 3,0 | 29.927 / 7.757 / 2.419 | - |
| `floe_ice_house` | ghiacciaia di blocchi di neve | 6,1 x 5,5 x 2,1 | 11.880 / 4.652 / 1.563 | - |
| `floe_outpost` | avamposto della Cancelleria, cubo di pietra grigia col sigillo di ceralacca | 8,0 x 7,4 x 4,9 | 45.489 / 20.462 / 5.431 | 1 |
| `floe_snowbank_den` | riparo scavato nella neve (scena con Calla), stanza 3 x 2,6 alta 1,9 | 8,6 x 8,0 x 2,7 | 13.793 / 3.714 / 1.182 | - |
| `floe_hide_rack` | telaio con due pelli tese | 3,8 x 1,6 x 2,6 | 9.898 / 2.458 / 765 | - |
| `floe_harpoon_stand` | rastrelliera di arpioni e galleggianti di foca | 2,3 x 1,2 x 2,4 | 13.269 / 3.073 / 925 | - |
| `floe_log_pile` | catasta di legni di mare con telo | 3,3 x 2,0 x 0,8 | 10.572 / 3.218 / 1.229 | - |
| `floe_drum` | tamburo del campo con orca e lupo dipinti | 2,0 x 1,2 x 2,0 | 5.497 / 1.976 / 528 | - |
| `floe_breathing_hole` | buco nel ghiaccio dell'akhlut; si posa sul ghiaccio senza forarlo | 5,0 x 4,8 x 0,4 | 4.409 / 1.521 / 256 | - |
| `floe_wolf_tracks` | otto orme verso il mare, si ripetono ogni 4 m; sulla neve in rilievo vanno alzate di 3 o 4 cm | 0,7 x 3,9 x 0,0 | 2.667 / 1.737 / 1.121 | - |

Aperture, in coordinate Godot del pezzo (fronte +Z), per collegare gli interni:

| Pezzo | Centro della soglia | Larghezza x altezza | Interno |
|---|---|---|---|
| `floe_hull_shed` | 0; 0; 3,1 | 3,0 x 2,4 | già modellato, si entra senza cambio di scena |
| `floe_snowbank_den` | 0; 0; 2,4 | 1,2 x 1,5 | già modellato; il cunicolo finisce a z 0,9 |
| `floe_outpost` | 0; 0,42; 2,37 | 1,05 x 2,05 | stanza `floe_outpost_room`; anta `floe_outpost_door.glb` in `stats.json`, gradini con collisione a rampa |
| `floe_ice_house` | 0; 0; 2,24 | 0,84 x 1,0 | stanza `floe_ice_cellar`; portello chiuso, soglia a filo di terra |

Il pontile parte dal bordo della banchisa: prima `floe_jetty_300` col centro 1,2 m oltre il bordo, poi un modulo ogni 3 m e la testata in fondo. La collisione del piano è una lastra continua da un modulo all'altro. Per appoggiarlo più in alto, `floe_jetty_ramp` va girata di 180 gradi all'attacco e il pontile alzato di 0,5 m.

## Gola di bambù (Eight Vales)

In `../../eight_vales/`, script `bamboo.py`, concept `04-eight-vales-bambu.jpg`. Canneto, aceri rossi, rupi muschiate e ponte vermiglio. Prefisso `mountain_`.

| Modulo | Cosa | Misure x, y, z (m) | Triangoli LOD0 / 1 / 2 | Porte |
|---|---|---|---|---|
| `mountain_bamboo_a` | macchia di bambù alta | 5,8 x 5,9 x 10,9 | 28.415 / 4.569 / 325 | - |
| `mountain_bamboo_b` | macchia giovane, metà altezza | 4,4 x 3,9 x 5,9 | 11.867 / 1.959 / 195 | - |
| `mountain_bamboo_c` | fila fitta, per fare parete | 8,4 x 4,9 x 10,8 | 47.869 / 7.389 / 569 | - |
| `mountain_maple_a` | acero rosso a palchi | 6,1 x 4,9 x 5,1 | 45.261 / 7.469 / 2.651 | - |
| `mountain_maple_b` | acero basso, da roccia o riva | 3,9 x 2,7 x 2,0 | 35.413 / 5.815 / 2.053 | - |
| `mountain_cliff_pine` | pino a nuvola che sporge dal ciglio (verso -X) | 5,9 x 3,1 x 3,8 | 45.459 / 10.171 / 2.358 | - |
| `mountain_red_bridge` | ponte vermiglio ad arco: luce 14 m, freccia 1,5, capi a quota 0 | 14,9 x 3,0 x 3,1 | 14.901 / 3.797 / 1.649 | - |
| `mountain_bridge_pier` | pilone di pietra alto 6 m (quota 0 = testa): se ne impilano | 3,9 x 4,0 x 0,2 | 6.576 / 2.414 / 1.145 | - |
| `mountain_gorge_cliff_600_a` | rupe muschiata alta 8 m, passo 6 m, fianchi chiusi | 7,6 x 6,7 x 8,6 | 10.389 / 2.061 / 323 | - |
| `mountain_gorge_cliff_600_b` | come sopra, variante | 7,6 x 6,8 x 8,6 | 11.893 / 2.089 / 317 | - |
| `mountain_gorge_cliff_corner` | angolo sporgente di 90 gradi (origine sul capo di partenza) | 6,1 x 6,4 x 8,5 | 12.235 / 2.030 / 298 | - |
| `mountain_gorge_rock_a` | masso muschiato con felci | 3,6 x 3,2 x 2,3 | 4.163 / 967 / 279 | - |
| `mountain_gorge_rock_b` | come sopra, basso | 2,5 x 2,0 x 1,0 | 3.777 / 963 / 273 | - |
| `mountain_ford_stone` | pietra da guado | 2,0 x 1,6 x 0,4 | 2.495 / 599 / 132 | - |
| `mountain_path_steps` | gradoni di lastre: salgono 1,2 m in 3,6 m, corda a destra; in fila | 4,0 x 4,1 x 2,1 | 8.776 / 2.663 / 1.077 | - |
| `mountain_path_landing` | pianerottolo di lastre, piano a quota 0,10 | 4,9 x 2,6 x 0,4 | 4.548 / 1.767 / 764 | - |
| `mountain_rest_shelter` | riparo del viandante col tetto d'ardesia, panca e tavolino | 5,1 x 3,9 x 3,9 | 8.154 / 2.515 / 847 | - |
| `mountain_moss_lantern` | lanterna di pietra muschiata | 1,5 x 1,1 x 1,6 | 1.804 / 671 / 353 | - |
| `mountain_fall_frame` | cornice della cascata, salto di 6 m | 8,8 x 7,0 x 7,2 | 9.119 / 2.311 / 548 | - |
| `mountain_fall_water` | acqua ferma della cascata: si toglie dove il livello usa il proprio shader | 8,3 x 5,3 x 5,7 | 13.519 / 3.119 / 497 | - |
| `mountain_wild_bank` | riva con iris, felci e fiorellini | 4,3 x 2,2 x 1,2 | 12.974 / 1.885 / 457 | - |
| `mountain_pool_shore` | riva di ciottoli, passo 4 m, acqua verso -Y: nasconde il bordo fra acqua e terreno | 5,2 x 2,6 x 0,6 | 15.745 / 4.019 / 889 | - |
| `mountain_undergrowth_a` | sottobosco: felci, muschio, foglie d'acero cadute | 3,9 x 4,0 x 0,4 | 7.068 / 991 / 127 | - |
| `mountain_undergrowth_b` | come sopra, con arbusti e germogli di bambù | 4,0 x 3,4 x 1,5 | 7.544 / 1.389 / 211 | - |

**Terza superficie.** I pezzi con foglie o petali hanno, dopo erba e kit, una superficie `M_HP_HouseLeaf`: doppia faccia, colori ai vertici, niente contorno seppia (il `next_pass` va solo sulla superficie 1, altrimenti le foglie diventano marroni). Ora ce l'ha anche `mountain_irises`, che aveva i petali scuri.

**Per montarla.** Rupi in fila a passo 6 m, col terreno del livello che finisce 1 m dietro il ciglio. Lungo l'acqua `mountain_pool_shore`, dietro `mountain_wild_bank` e massi, sul suolo nudo `mountain_undergrowth_*`: senza questi tre la gola sembra vuota. Le chiome sono pesanti: LOD1 da circa 20 m e LOD2 da 45. Lo sfondo della prova usa `floe_mountain_*`. Sottobosco, rive e acqua non hanno collisione.

## Santuario fra gli ontani (Stillmere)

In `../../stillmere/`, script `shrine.py`, concept `03-stillmere-ontani.jpg`.

| Pezzo | Cos'è | Ingombro (m) | Triangoli LOD0 / 1 / 2 | Quote |
|---|---|---|---|---|
| `marsh_rib_arch` | costola di gigante: due zanne d'osso scheggiate, si passa in mezzo | 9,0 x 3,2 x 7,8 | 23.323 / 4.041 / 1.114 | piedi a x = ±2,75, luce 7 m |
| `marsh_shrine_altar` | lastra su due ceppi di pietra, nastri votivi, lanterna, ciotole | 3,7 x 2,9 x 1,7 | 6.235 / 1.963 / 728 | piano a 1,12 |
| `marsh_shrine_aedicule` | edicola a capanna con candele e figurina | 3,2 x 2,2 x 2,6 | 13.017 / 4.942 / 1.994 | fronte +Z |
| `marsh_stone_bridge_6` | ponticello ad arco, campata 6 m lungo X, piano largo 2,4 | 7,7 x 5,2 x 1,4 | 29.530 / 7.896 / 2.332 | capi a 0, colmo a 0,9, spalle a -1,4 |
| `marsh_moss_steps` | gradini diseguali e muschiati, 3,8 m verso -Z in Godot, larghi 2,6 | 5,4 x 4,5 x 2,2 | 47.054 / 5.103 / 1.338 | da 0 a 2,0 |
| `marsh_alder_a` | ontano contorto su radici a trampolo, alto 10,8 | 7,9 x 7,0 x 10,8 | 17.852 / 4.117 / 1.160 | 0 = pelo dell'acqua, radici a -0,9 |
| `marsh_alder_b` | come sopra, doppia curva, alto 9,5 | 7,0 x 7,1 x 9,5 | 16.839 / 3.560 / 1.023 | come sopra |
| `marsh_stump_step` | ceppo da guado | 1,5 x 1,5 x 0,4 | 4.023 / 610 / 188 | piano a 0,32 |
| `marsh_lily_pads` | tappeto di ninfee con tre fiori | 3,3 x 2,8 x 0,1 | 1.947 / 1.051 / 685 | 0 = pelo dell'acqua, senza collisione |
| `marsh_boardwalk_4` | passerella di assi con pali legati, 4 m lungo X, larga 1,8 | 4,8 x 3,6 x 0,9 | 6.141 / 1.299 / 329 | piano a 0,40 |
| `marsh_boardwalk_curve_l` | parte da (-2, 0) verso +X e gira di 30 gradi verso il fondo; esce a x = 1,82, z = -1,02 in Godot | 4,9 x 4,0 x 1,0 | 6.536 / 1.199 / 339 | piano a 0,40 |
| `marsh_boardwalk_curve_r` | specchiata, verso il fronte; esce a x = 1,82, z = +1,02 | 5,1 x 3,8 x 0,9 | 6.375 / 1.247 / 334 | piano a 0,40 |

- Due rampe di `marsh_moss_steps` con `mountain_path_landing` fra l'una e l'altra portano a un ripiano a 4 m. I fianchi del colle si vestono con `mountain_gorge_rock_*` e `mountain_undergrowth_*`.
- Il muschio (`moss`) e i nastri stanno nella terza superficie (`M_HP_HouseLeaf`): niente contorno, colori dei vertici.
- `marsh_moss_steps` è pesante da vicino: LOD1 da circa 15 m. I tempi non sono stati misurati sulla GTX 1660 Super.
- Collisioni: ponticello, gradini e passerelle si percorrono; altare, edicola, zanne, tronchi, ceppi e parapetti fermano il giocatore. Fra le radici più esterne degli ontani si passa.

## Campi e orti (Hollow Plains)

Script `farm.py`, concept `hollow-plains-elementi-ripetibili-sheet` e `hollow-plains-insieme-fattoria-aia`. Sostituiscono le forme a scatole di `hollow_plains_shapes.gd`, con le stesse misure e la stessa origine.

| Pezzo | Cos'è | Ingombro (m) | Triangoli LOD0 / 1 / 2 | Note |
|---|---|---|---|---|
| `hay_bale_a` | balla di fieno legata, impilabile | 1,8 x 1,3 x 0,8 | 1.463 / 495 / 21 | 1,2 x 0,7 x 0,8 |
| `hay_bale_b` | balla più chiara con un mucchietto di paglia davanti | 1,9 x 1,5 x 0,7 | 1.899 / 669 / 41 | come sopra |
| `firewood_stack_a` | tondelli fra paletti | 2,2 x 0,9 x 1,1 | 3.857 / 1.053 / 601 | - |
| `firewood_stack_b` | legna spaccata, ceppo con l'accetta | 2,3 x 1,1 x 1,0 | 1.641 / 983 / 579 | - |
| `farm_plough` | aratro con avantreno | 2,5 x 0,9 x 0,9 | 2.858 / 1.091 / 547 | avanza verso +X |
| `sheep_pen` | recinto 10 x 10 m con cancello aperto | 10,9 x 10,6 x 1,4 | 11.421 / 3.768 / 1.079 | varco di 2 m sul lato +Z |
| `garden_cabbage` | cavoli verdi e viola | 4,1 x 2,5 x 0,4 | 18.087 / 4.111 / 1.059 | 4 x 2,4, senza collisione |
| `garden_beans` | fagioli su capanne di pertiche | 4,1 x 2,5 x 1,8 | 28.509 / 5.087 / 1.651 | come sopra, alto 1,7 |
| `garden_squash` | zucche fra le foglie | 4,1 x 2,5 x 0,6 | 15.927 / 3.321 / 751 | come sopra |
| `garden_herbs` | lavanda, salvia, rosmarino, timo, calendule | 4,1 x 2,5 x 0,6 | 18.879 / 3.973 / 1.283 | come sopra |
| `wayside_shrine` | edicola del viandante col tetto erboso e la coppa di bronzo | 1,5 x 1,3 x 1,5 | 8.328 / 1.512 / 658 | fronte +Z |
| `bones_a` | cassa toracica mezza sepolta | 1,9 x 1,4 x 0,6 | 8.001 / 3.285 / 1.172 | senza collisione |
| `bones_b` | cranio di bue e ossa sparse | 1,7 x 1,6 x 0,5 | 5.741 / 1.625 / 600 | senza collisione |
| `plank_bridge_18` | ponte di assi, 18 m lungo X, largo 3,2, parapetto di corda | 20,2 x 6,1 x 1,2 | 45.279 / 9.497 / 2.557 | piano a 0,06, cavalletti a -3,3 |

- Gli orti sono fitti da vicino (15-26 mila triangoli): LOD1 da circa 12 m, LOD2 da circa 35 m. Oltre i 40 m si possono spegnere le loro ombre: nel gioco le ombre del sole sono la voce più pesante.
- Il ponte si percorre e le corde fermano il giocatore; nel recinto si entra solo dal varco.

## Panni stesi

`clothesline_6`, `clothesline_10` e `marsh_laundry` portano capi veri: lenzuola piegate sulla corda, camicie (anche appese dall'orlo),
brache, vesti, calze, grembiuli e teli. La stoffa nasce da un cartamodello ed è lasciata cadere da una simulazione scritta in
`tools/blender/village_kit/linen.py` (distanze fra i punti, peso, un filo d'aria), quindi le pieghe sono geometria e non disegno.

- La stoffa sta in una superficie sua, `M_HP_HouseCloth`: doppia faccia, colori dei vertici, niente contorno. `KitCloth.dress()`
  (chiamata da `KitLibrary.mesh`) le dà `storybook_linen.gdshader`: trama, righe, quadri o fasce, luce in trasparenza e vento
  da `wind_field`. Chi carica i GLB senza `KitLibrary` deve chiamarla da sé, altrimenti i panni restano fermi e in tinta unita.
- UV della stoffa: `u = (disegno + metri in larghezza / 2,4 + 0,5) / 4`, `v = metri sotto la corda / 2`.
- Quota 0 delle due `clothesline` è l'attacco della corda; il capo più lungo arriva 1,45 m più in basso.

## Conca del Tarantasio e arene di Stillmere

Modelli in `tools/blender/village_kit/sink.py`, cartella `environments/stillmere/`, messi in scena da `src/levels/stillmere/sink_props.gd`
con le posizioni di `stillmere_layout.json`. Quota 0 = pelo dell'acqua (per leva e barra di ghiaia, il terreno).

| Pezzo | Cosa è | Triangoli LOD0 / 1 / 2 |
|---|---|---|
| `marsh_islet_a`, `marsh_islet_b` | isolotto di canne, raggio 9 m: rive in pendenza, si sale da ogni lato | 56.900 / 7.200 / 830 |
| `marsh_wreck_a`, `marsh_wreck_b` | relitto 9 x 3 m, copertura piena | 23.300 / 4.300 / 940 |
| `marsh_mooring_post` | palo d'ormeggio con cima e anello | 2.900 / 480 / 74 |
| `marsh_trap_lever` | leva della trappola dei tronchi, cima verso +Z di Godot | 6.200 / 1.700 / 530 |
| `marsh_gravel_bar` | barra di ghiaia 6 x 14 m, piana al centro | 30.300 / 10.600 / 2.000 |
| `marsh_ink_rim` | orlo di fango e radici di una sorgente, raggio 3,5 m, senza collisione | 11.200 / 2.800 / 590 |
| `marsh_fever_reeds_a`, `marsh_fever_reeds_b` | ciuffo di canne della febbre, 3 m, senza collisione | 5.100 / 730 / 32 |

L'inchiostro vivo è un disco con `living_ink.gdshader`: `alive` a 1 si muove con fili d'oro, a 0 è fermo e opaco.

## Ceppo delle offerte (Cedar Deep)

`forest_offering_stump`, cartella `environments/cedar_deep/`: ceppo di cedro largo 1,6 m e alto 1 m con radici, muschio, funghi, ciotola,
pane, mele, spighe, candele e nastri. 15.700 / 4.100 / 1.100 triangoli, collisione a cilindro di dodici lati. Sostituisce `OfferingStump`
di `cedar_deep_world.gd`, da collegare quando la PR 436 è in main.

## Cose da campo e da mano

Modelli in `tools/blender/village_kit/hand.py`, messi in scena da `KitPiece` (`src/levels/kit/kit_piece.gd`: tre livelli di dettaglio,
nessuna collisione, contorno più sottile per le cose piccole).

| Pezzo | Dove si vede | Triangoli LOD0 / 1 / 2 |
|---|---|---|
| `camp_fire_base` | base di `src/vfx/fire.tscn`, diametro 1 m | 9.700 / 3.600 / 1.000 |
| `bait_laid` | esca posata (`Bait`) | 2.300 / 740 / 220 |
| `snare_loop` | laccio teso (`Snare`), raggio 0,8 m | 2.700 / 920 / 280 |
| `sling_river_stone`, `sling_clay_shot`, `sling_colour_ball` | proiettili della fionda (`SlingStone`), raggio 8 cm, centro nell'origine | 900 / 300 / 40-130 |

## Mura, chiuse e terrazze di Scrivenhold

In `../../scrivenhold/`, script `city.py` (e `avenue.py` per il palazzo con androne), concept `07-scrivenhold-viale.jpg`. Le scale salgono verso −Z di Godot.

| Pezzo | Cosa è | Misure (m) | Triangoli LOD0 / 1 / 2 |
|---|---|---|---|
| `hold_cobbles_400` | cubetti del viale, si affianca senza giunti; `_b` seconda versione. Senza collisione | 4,0 x 4,1 x 0,5 | 3.049 / 336 / 63 |
| `hold_kerb_400` | cordolo fra carreggiata e marciapiede, senza collisione | 1,0 x 4,0 x 0,5 | 197 / 112 / 45 |
| `hold_palazzo_800_arch` | palazzo con androne passante largo 3 m | 8,9 x 6,7 x 17,9 | 60.785 / 13.978 / 6.892 |
| `hold_palazzo_800_bay` | palazzo con bovindo e timpano, pietra calda, imposte rosso cera, gronda a 11,8 m | 9,0 x 7,0 x 16,7 | 66.800 / 15.300 / 7.800 |
| `hold_palazzo_800_tall` | palazzo alto in pietra grigio azzurra, balcone lungo, balaustra sul tetto, due stendardi, gronda a 14,9 m | 9,1 x 6,7 x 19,8 | 73.300 / 17.100 / 8.100 |
| `hold_palazzo_end` | testata di pietra di una fila di palazzi, origine sul giunto | 1,6 x 5,6 x 18,2 | 22.726 / 6.859 / 4.148 |
| `hold_rampart_160` | muro di terrazza con balaustra, dislivello 1,6 m | 4,0 x 1,6 x 2,7 | 2.269 / 994 / 368 |
| `hold_rampart_300` | come sopra, 3 m; `_b` seconda versione | 3,8 x 1,6 x 4,3 | 2.773 / 1.238 / 519 |
| `hold_rampart_480` | come sopra, 4,8 m; `_b` seconda versione | 3,6 x 1,4 x 5,9 | 2.959 / 1.304 / 540 |
| `hold_rampart_pier` | pilastro del muro; anche `_160` e `_480` | 1,7 x 2,0 x 5,5 | 2.668 / 596 / 247 |
| `hold_stair_block_160` | rampa del viale fra due spalle di pietra, 1,6 m | 10,0 x 6,2 x 3,5 | 6.350 / 1.178 / 469 |
| `hold_stair_block_320` | come sopra, 3,2 m | 10,0 x 6,3 x 5,0 | 5.050 / 1.308 / 494 |
| `hold_terrace_400_stair` | modulo di terrazza con scala | 5,0 x 5,9 x 4,7 | 10.463 / 4.250 / 1.506 |
| `hold_lock_160` | chiusa del canale, salto 1,6 m | 5,6 x 2,0 x 2,6 | 5.670 / 1.048 / 501 |
| `hold_lock_320` | chiusa del canale, salto 3,2 m | 5,8 x 1,8 x 4,2 | 5.998 / 1.134 / 539 |
| `hold_canal_mouth` | bocca del canale nel muro | 5,5 x 3,7 x 5,9 | 7.245 / 2.916 / 894 |
| `hold_city_wall_800` | mura merlate, passo 8 m | 9,0 x 4,5 x 8,3 | 9.226 / 2.455 / 949 |
| `hold_wall_tower` | torre delle mura | 7,4 x 7,6 x 19,9 | 36.736 / 10.278 / 5.415 |
| `hold_city_gate` | porta della città con due torri | 22,3 x 7,8 x 23,1 | 87.035 / 26.218 / 14.175 |
| `hold_guardian_plinth` | basamento di un lamassu | 4,4 x 5,9 x 1,5 | 2.005 / 544 / 293 |

## Oggetti di storia (24/12/2026)

Quindici oggetti dalle tavole 209-221 (`tools/blender/village_kit/story_props.py`), solo quelli che nel gioco non c'erano:
`marsh_fog_horn`, `marsh_toy_boats`, `forest_tally_board`, `forest_boot_bench`, `forest_resin_tap`, `forest_cone_shrine`,
`field_abandoned_table`, `mountain_lot_drum` (otto gettoni), `coast_shore_prows`, `coast_salt_trough`, `floe_story_box`,
`floe_ice_fishing`, `hold_message_post`, `hold_page_bin`, `hold_sickbed`. Non sono ancora posati nei livelli.

## Le otto macchine (tavole 222-223, 24/12/2026)

Generate da `tools/blender/village_kit/machines.py`. Ogni macchina ha il corpo fisso (`<nome>.glb`, con LOD e collisione)
e le parti mobili in `<nome>_part_<parte>.glb`, con l'origine nel perno. In `stats.json`, voce `parti`: `pos` (perno, in metri,
assi Blender: Z in alto, fronte -Y; relativo alla parte indicata in `su`, se presente), `asse`, `moto` (`rot` in gradi o `slide`
in metri) e `corsa`. Cosa fa ciascuna nel gioco: `design/mechanics/macchine.md`.

Le macchine non usano l'atlante del villaggio: ogni superficie si chiama `m_<materia>` e prende le superfici 4K
condivise secondo `src/levels/machines/materials.json` (letto sia da `machines.py` sia da `machine.gd`). Le UV sono in
metri e si ripetono.
