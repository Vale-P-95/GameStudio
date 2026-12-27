# Interni di Hollow Plains (22/12/2026)

Sessanta stanze arredate: trentasei per ventuno edifici di Hollow Plains, ventidue (`marsh_*`) per le case di Stillmere e due (`floe_*`) per la costa di Floe, più gli arredi sciolti di `furniture/`, fatti in Blender senza crediti dalle tavole
`assets/art/concept/environments/hollow-plains-interni-*.jpg`, `stillmere-interni-*.jpg` e `floe-interni-*.jpg`. Ogni piano è una stanza a sé. Le misure seguono l'edificio visto
da fuori, con un po' di respiro in più; finestre, botole, abbaini e grate stanno dove sono all'esterno. Fucina e carradore da
fuori sono botteghe aperte: dentro il lato aperto è chiuso da portoni con i vetri in alto. Il livello di riferimento, approvato da Valerio, è la sala comune della locanda.

| Stanza | Cosa è | Larghezza x profondità x altezza (m) | Triangoli | Oggetti sciolti | Uscite |
|---|---|---|---|---|---|
| `bakery` | Forno | 7,5 x 7,5 x 5,04 | 188.607 | 10 | fuori, `bakery_loft`, `bakery_cellar` |
| `bakery_loft` | Forno, camera sotto il tetto | 7,25 x 7,25 x 4,48 | 125.399 | 16 | `bakery` |
| `bakery_cellar` | Forno, mulino e farina | 7,5 x 7,5 x 3,85 | 158.350 | 7 | `bakery` |
| `smithy` | Fucina | 8,5 x 6,2 x 4,8 | 165.011 | 30 | fuori |
| `dyer` | Tintoria, due livelli | 6,5 x 6,5 x 6,6 | 202.103 | 30 | fuori, `dyer_attic` |
| `dyer_attic` | Tintoria, soffitta dei teli | 7,0 x 7,0 x 4,6 | 125.056 | 23 | `dyer` |
| `potter` | Vasaio | 8,58 x 6,24 x 3,1 | 234.239 | 9 | fuori, `potter_cellar` |
| `potter_cellar` | Vasaio, cava d'argilla | 8,6 x 6,5 x 3,2 | 119.720 | 29 | `potter`, fuori |
| `herbalist` | Erborista | 7,75 x 7,75 x 5,71 | 234.230 | 9 | fuori, `herbalist_cellar` |
| `herbalist_cellar` | Erborista, grotta della sorgente | 7,9 x 7,9 x 3,7 | 237.611 | 15 | `herbalist` |
| `cartwright` | Carradore | 10,0 x 6,8 x 5,2 | 112.030 | 23 | fuori |
| `inn_common` | Locanda, sala comune | 9,8 x 7,7 x 3,3 | 320.813 | 101 | fuori, `inn_cellar`, `inn_landing` |
| `inn_landing` | Locanda, pianerottolo | 10,08 x 4,2 x 2,97 | 136.972 | 12 | `inn_common`, `inn_guest`, `inn_attic`, fuori |
| `inn_guest` | Locanda, camera | 7,4 x 6,2 x 4,8 | 87.553 | 34 | `inn_landing` |
| `inn_attic` | Locanda, camerata | 10,1 x 7,1 x 4,2 | 123.911 | 31 | `inn_landing` |
| `inn_cellar` | Locanda, cantina | 10,1 x 7,2 x 3,9 | 199.969 | 42 | `inn_common`, fuori |
| `tithe_barn` | Granaio delle decime | 12,0 x 6,0 x 7,0 | 266.593 | 26 | fuori |
| `barn_cellar` | Granaio, cantina | 9,1 x 5,8 x 3,4 | 190.350 | 23 | fuori |
| `cooperage` | Bottaio | 10,4 x 8,6 x 5,1 | 121.769 | 25 | fuori |
| `gate_room` | Stanza sopra il portale | 8,45 x 5,33 x 4,13 | 181.959 | 16 | fuori |
| `bell_base` | Campanile, base e corde | 6,1 x 6,1 x 4,3 | 67.831 | 13 | fuori |
| `bell_ringer` | Campanile, stanza del campanaro | 6,3 x 6,3 x 3,15 | 139.411 | 30 | fuori |
| `keep_undercroft` | Mastio, sotterraneo | 10,0 x 7,2 x 4,0 | 194.498 | 37 | fuori, `keep_archive` |
| `keep_archive` | Mastio, archivio nascosto | 7,5 x 7,5 x 4,62 | 191.203 | 16 | `keep_undercroft` |
| `elders_hall` | Sala degli anziani | 11,5 x 8,51 x 7,07 | 402.785 | 26 | fuori |
| `elders_cellar` | Sala degli anziani, cantina | 9,1 x 6,6 x 3,3 | 183.809 | 37 | fuori |
| `tower_house` | Casa torre, piano terra | 7,08 x 6,77 x 3,49 | 211.201 | 33 | fuori, `tower_top`, `tower_cellar` |
| `tower_top` | Casa torre, stanza in cima | 7,56 x 7,02 x 5,6 | 144.545 | 16 | `tower_house` |
| `tower_cellar` | Casa torre, cantina | 6,2 x 5,9 x 3,0 | 129.897 | 26 | `tower_house` |
| `house_hill` | Casa nella collina | 11,07 x 7,43 x 3,53 | 208.859 | 46 | fuori |
| `house_twin` | Casa a due torri | 10,1 x 6,6 x 4,9 | 184.031 | 42 | fuori |
| `house_aframe` | Casa a capanna | 8,0 x 8,5 x 8,0 | 159.695 | 21 | fuori |
| `house_stepped` | Casa a gradoni | 8,7 x 7,3 x 4,9 | 292.432 | 42 | fuori |
| `house_courtyard` | Casa a corte | 9,88 x 8,84 x 3,36 | 309.792 | 22 | fuori |
| `house_bridge` | Casa ponte | 11,0 x 4,9 x 4,2 | 252.349 | 25 | fuori |
| `house_wavy` | Casa onda | 10,92 x 7,15 x 4,02 | 313.241 | 20 | fuori |
| `marsh_net_shop` | Casa a due piani, retaio | 7,0 x 5,5 x 2,8 | 254.525 | 29 | fuori |
| `marsh_net_home` | Casa a due piani, abitazione del retaio | 7,4 x 5,7 x 5,0 | 244.368 | 37 | fuori |
| `marsh_reed_shop` | Seconda casa a due piani, cestaio | 7,0 x 5,5 x 2,8 | 223.733 | 24 | fuori |
| `marsh_reed_home` | Seconda casa a due piani, abitazione del cestaio | 7,4 x 5,7 x 5,0 | 274.831 | 23 | fuori |
| `marsh_boat_house` | Casa ricavata da una barca | 8,3 x 5,1 x 3,6 | 164.485 | 33 | fuori |
| `marsh_boat_yard` | Cantiere delle barche | 9,9 x 6,8 x 4,6 | 224.939 | 19 | fuori |
| `marsh_boatmen_hall` | Sala dei barcaioli | 9,9 x 7,5 x 5,6 | 300.385 | 32 | fuori |
| `marsh_gran_house` | Casa della nonna | 7,3 x 6,2 x 5,1 | 227.893 | 39 | fuori |
| `marsh_oldest_house` | La casa più antica | 7,3 x 6,2 x 4,9 | 357.441 | 34 | fuori |
| `marsh_fisher_cabin` | Casetta del pescatore | 6,41 x 6,12 x 4,74 | 254.082 | 43 | fuori |
| `marsh_watch_room` | Torre di vedetta, stanza in cima | 7,0 x 7,0 x 5,02 | 181.585 | 41 | fuori |
| `marsh_cobbler_cabin` | Casetta del ciabattino | 6,52 x 6,22 x 4,78 | 281.905 | 31 | fuori |
| `marsh_smoke_hall` | Affumicatoio | 8,3 x 6,2 x 3,5 | 261.666 | 26 | fuori |
| `marsh_smoke_home` | Affumicatoio, casa accanto | 9,4 x 6,2 x 5,1 | 279.384 | 43 | fuori |
| `marsh_herb_house` | Casa delle erbe | 7,3 x 6,2 x 5,1 | 252.871 | 27 | fuori |
| `marsh_pickle_hall` | Bottega dei sottaceti | 8,3 x 6,2 x 3,5 | 328.789 | 30 | fuori |
| `marsh_pickle_home` | Casa sopra i sottaceti | 9,4 x 6,2 x 5,1 | 210.336 | 59 | fuori |
| `marsh_whistle_cabin` | Casetta del fischiettaio | 6,52 x 6,22 x 4,78 | 233.281 | 21 | fuori |
| `marsh_candle_cabin` | Casetta della candelaia | 6,41 x 6,12 x 4,74 | 233.298 | 36 | fuori |
| `marsh_duck_cabin` | Casetta delle anatre | 6,52 x 6,22 x 4,78 | 220.680 | 25 | fuori |
| `marsh_wash_shop` | Lavanderia | 7,0 x 5,5 x 2,8 | 150.709 | 29 | fuori |
| `marsh_wash_home` | Casa sopra la lavanderia | 8,15 x 6,29 x 5,15 | 295.961 | 36 | fuori |
| `floe_outpost_room` | Costa di Floe, avamposto della Cancelleria | 7,28 x 5,98 x 3,48 | 279.511 | 14 | fuori |
| `floe_ice_cellar` | Costa di Floe, ghiacciaia dei cacciatori | 7,67 x 7,67 x 4,38 | 247.087 | 12 | fuori |
| `floe_bone_hall` | Costa di Floe, casa lunga fra le costole di balena | 7,24 x 10,5 x 4,02 | 338.920 | 12 | fuori |
| `floe_sled_shop` | Costa di Floe, officina delle slitte e degli arpioni | 8,4 x 6,8 x 4,2 | 338.030 | 12 | fuori |
| `ev_teahouse` | Eight Vales, casa del tè, sala | 8,9 x 6,8 x 2,92 | 283.420 | 20 | fuori, `ev_teahouse_up` |
| `ev_teahouse_up` | Eight Vales, casa del tè, camere | 7,2 x 5,5 x 4,0 | 228.604 | 20 | `ev_teahouse` |
| `ev_corner_shop` | Eight Vales, bottega d'angolo | 7,3 x 6,0 x 2,85 | 346.943 | 36 | fuori (due porte) |
| `ev_tea_shop` | Eight Vales, bottega del tè | 8,0 x 6,2 x 2,95 | 239.009 | 11 | fuori (due porte) |
| `ev_bakery` | Eight Vales, forno | 7,0 x 5,5 x 2,75 | 245.444 | 21 | fuori |
| `ev_water_mill` | Eight Vales, mulino, macine | 6,49 x 7,32 x 3,29 | 190.118 | 12 | fuori, `ev_mill_loft` |
| `ev_mill_loft` | Eight Vales, mulino, soffitta | 6,49 x 7,32 x 4,3 | 179.222 | 22 | fuori, `ev_water_mill` |
| `ev_elders_house` | Eight Vales, casa degli anziani | 7,31 x 6,5 x 4,52 | 273.201 | 33 | fuori |
| `ev_weaver_house` | Eight Vales, casa della tessitura | 7,24 x 6,32 x 4,51 | 233.757 | 7 | fuori |
| `ev_slope_house` | Eight Vales, casa sul pendio | 7,13 x 6,67 x 4,78 | 366.990 | 16 | fuori |
| `ev_balcony_house` | Eight Vales, casa col balcone | 6,0 x 5,5 x 2,8 | 242.257 | 29 | fuori, `ev_balcony_up` |
| `ev_balcony_up` | Eight Vales, casa col balcone, piano di sopra | 6,0 x 5,5 x 3,95 | 153.549 | 16 | fuori, `ev_balcony_house` |
| `ev_gate_room` | Eight Vales, torretta della porta | 6,2 x 5,6 x 4,2 | 339.064 | 16 | fuori |
| `ev_pavilion_room` | Eight Vales, padiglione ottagonale | 6,83 x 6,83 x 4,56 | 148.836 | 11 | fuori |
| `nr_loft_room` | Narrows, casa alta, stanza sul mare | 6,8 x 5,9 x 4,05 | 331.891 | 31 | fuori |
| `nr_net_store` | Narrows, casa alta, magazzino delle reti | 6,4 x 5,6 x 2,85 | 218.684 | 24 | fuori |
| `nr_drum_house` | Narrows, casa dei tamburi | 6,2 x 5,6 x 2,8 | 220.827 | 31 | fuori, `nr_drum_up` |
| `nr_drum_up` | Narrows, casa dei tamburi, piano di sopra | 6,2 x 5,6 x 3,95 | 271.543 | 16 | `nr_salt_up`, `nr_drum_house` |
| `nr_salt_house` | Narrows, casa del sale | 6,4 x 5,5 x 2,75 | 245.579 | 40 | fuori, `nr_salt_up` |
| `nr_salt_up` | Narrows, casa del sale, piano di sopra | 6,4 x 5,5 x 3,95 | 211.328 | 16 | `nr_drum_up`, `nr_salt_house` |
| `nr_shell_shop` | Narrows, bottega delle conchiglie | 6,4 x 5,8 x 2,8 | 466.709 | 44 | fuori, `nr_shell_up` |
| `nr_shell_up` | Narrows, bottega delle conchiglie, piano di sopra | 6,6 x 5,8 x 4,45 | 326.217 | 10 | `nr_shell_shop` |
| `nr_hull_cabin` | Narrows, cabina nello scafo | 7,84 x 5,71 x 3,54 | 200.021 | 32 | fuori |
| `nr_observatory` | Narrows, osservatorio, sala del telescopio | 8,6 x 8,6 x 6,9 | 320.527 | 10 | fuori, `nr_observer_home` |
| `nr_observer_home` | Narrows, osservatorio, casa del guardiano | 8,2 x 6,6 x 3,6 | 342.100 | 17 | `nr_observatory` |
| `nr_sail_loft` | Narrows, veleria nella bottega della terrazza | 7,2 x 10 x 5,4 | 378.279 | 20 | fuori |
| `nr_tide_tower` | Narrows, torre delle maree | 7,7 x 7,7 x 4,4 | 247.457 | 14 | fuori |
| `nr_quay_house` | Narrows, casa della banchina | 8,6 x 6,4 x 2,5 | 374.355 | 23 | fuori |
| `nr_lee_house` | Narrows, casa di chi fa aquiloni | 7,6 x 6,2 x 4,9 | 313.137 | 18 | fuori |
| `nr_pink_house` | Narrows, casa rosa dei due anziani | 8,4 x 6,6 x 3,12 | 344.995 | 13 | fuori |
| `cd_long_house` | Cedar Deep, casa lunga dei taglialegna | 7,8 x 6,2 x 4,35 | 261.716 | 16 | fuori |
| `cd_root_hut` | Cedar Deep, capanna fra le radici | 6,7 x 6,1 x 2,7 | 220.997 | 12 | fuori |
| `cd_a_frame` | Cedar Deep, capanna a spioventi | 6,0 x 6,2 x 5,6 | 261.787 | 27 | fuori |
| `cd_stilt_hut` | Cedar Deep, capanna sui pali | 7,42 x 6,61 x 4,09 | 296.800 | 39 | fuori |
| `cd_saw_hall` | Cedar Deep, sala delle ruote della segheria | 9,6 x 7,8 x 3,3 | 267.878 | 16 | fuori |
| `cd_great_hall` | Cedar Deep, casa alta, sala dei boscaioli | 9,9 x 7,5 x 3,15 | 294.926 | 16 | fuori, `cd_great_loft` |
| `cd_great_loft` | Cedar Deep, casa alta, stanza del registro | 8,6 x 6,9 x 4,7 | 362.576 | 10 | fuori (ballatoio), `cd_great_hall` |
| `cd_ring_west` | Cedar Deep, casa tonda a ovest, dormitorio | 7,5 x 7,5 x 4,9 | 304.165 | 11 | fuori |
| `cd_ring_east` | Cedar Deep, casa tonda a est, corderia | 7,5 x 7,5 x 4,9 | 301.411 | 9 | fuori |
| `cd_infirmary` | Cedar Deep, casa dei boscaioli, infermeria | 8,6 x 6 x 4,2 | 333.101 | 13 | fuori |
| `cd_cold_larder` | Cedar Deep, casa contro la roccia, dispensa fredda | 6,8 x 5,6 x 3,95 | 275.197 | 14 | fuori |
| `cd_carvers` | Cedar Deep, casa della loggia, bottega degli intagliatori | 9 x 6,2 x 4,25 | 340.250 | 14 | fuori |
| `cd_hearth_school` | Cedar Deep, seconda casa dei boscaioli, casa dei bambini | 8,2 x 6,2 x 2,77 | 311.753 | 11 | fuori |
| `granary_room` | Granaio tondo | 7,24 x 7,24 x 4,9 | 103.822 | 11 | fuori |
| `paper_loft` | Scrivenhold, stenditoio dei cartai | 8,4 x 8,5 x 5,4 | 229.156 | 8 | `paper_shop` |
| `sh_lock_keeper` | Scrivenhold, casa della chiusa | 8 x 6,4 x 4,9 | 307.485 | 11 | fuori |
| `sh_wing_study` | Scrivenhold, alloggio dei copisti nelle ali lunghe | 9 x 7 x 3,42 | 253.653 | 16 | fuori |
| `paper_shop` | Scrivenhold, bottega dei cartai | 8,4 x 11,0 x 4,1 | 343.778 | 12 | fuori, `paper_loft` |
| `windmill_base` | Mulino di pietra, macine e letto del mugnaio | 7,8 x 7,8 x 4,6 | 203.127 | 17 | fuori, `windmill_top` |
| `windmill_top` | Mulino di pietra, soffitta degli ingranaggi | 7,8 x 7,8 x 5,0 | 134.803 | 16 | `windmill_base`, fuori |
| `hp_row_parlour` | Case a schiera del borgo, cucina di una famiglia di sette | 7,2 x 6,4 x 2,7 | 241.646 | 31 | fuori |
| `hp_row_workroom` | Case a schiera del borgo, bottega della cappellaia | 7,2 x 6,4 x 2,7 | 283.204 | 12 | fuori |
| `hp_post_mill` | Mulino di legno su palo | 7,4 x 6,6 x 4,6 | 260.557 | 12 | fuori |

## Misure: tutto sta su Wren

Wren è alto 1,70 m e il suo corpo nel gioco è largo 0,70 m. Regola di Valerio del 23/12/2026 (REGOLE §3.11): oggetti e stanze in proporzione a Wren, con molto pavimento libero.

- **Pavimento comodo.** `walk` misura a piedi il pavimento raggiungibile dall'arrivo. Con mezzo metro abbondante attorno (raggio 0,55 m) ne servono almeno 6 m². Sotto i 5 m² la stanza è stretta.
- **Si allarga il guscio, non i mobili.** `tools/blender/hollow_plains_interior_space.py` allarga muri, pavimento, tetto, porte e finestre. I mobili tengono la loro misura e seguono il muro a cui sono appoggiati: si apre il centro.
- **La casa vista da fuori cresce uguale.** Stillmere: 1,3 in pianta e 1,15 in altezza (`HOUSE_GROW` in `gen_layout.py`). Floe: 1,3 (`GROWN` in `gen_camp.py`).
- Hollow Plains: da 1,15 a 1,4 in pianta secondo la stanza (`SPACE`), con le case esterne nella stessa scala (`s` in `hollow_plains_layout.json`). Restano come prima `tithe_barn` e `keep_undercroft`, che erano già ampie.

- **Eight Vales** nasce già a misura (`hollow_plains_interiors_14.py` e `_15.py`, nessuna voce in `SPACE`). Le case da fuori vanno portate a 1,5 in pianta e 1,25 in altezza rispetto al modello.
- **Narrows** nasce già a misura (`hollow_plains_interiors_16.py`): da 12 a 16,7 m² percorribili.
- **Narrows, seconda serie** (`_70.py` ... `_77.py`, senza la 75), a misura: osservatorio 32,7 m²; casa del guardiano 24,3; veleria 26,1; torre delle maree 22; casa della banchina 24,6; casa degli aquiloni 19,1; casa rosa 25,6 m² percorribili.
- **Floe, seconda serie** (`_78.py`, `_79.py`), a misura: casa lunga di ossa 29,2 m²; officina delle slitte 19,5 m² percorribili.
- **Hollow Plains, case a schiera e mulini di legno** (`_80.py`, `_82.py`), a misura: casa di famiglia 15,2 m²; casa della cappellaia 17; mulino su palo 19,7 m² percorribili.
- **Scrivenhold, seconda serie** (`_83.py`, `_84.py`), a misura: guardiano della chiusa 24,2 m²; alloggio dei copisti 27,6 m² percorribili.
- **Scale interne** (`_85.py`): `nr_drum_house` e `nr_shell_shop` salgono ad angolo in un vano aperto nel soffitto, larghe 1,02 m; `inn_cellar` ha sei gradini di pietra. Nel generatore `rm.sgombro` elenca i rettangoli senza oggetti sciolti; nel JSON `cam_top` dice fin dove sale la telecamera in un vano aperto. Il solaio attorno al vano va messo anche nei volumi semplici (`rm.box`), o la telecamera ci passa attraverso.
- **Scale interne, il resto** (`_86.py`): `nr_salt_house` e `ev_balcony_house` salgono ad angolo; `ev_teahouse`, `ev_water_mill`, `inn_common` e `cd_great_hall` tengono la rampa dritta ma sbucano in un vano aperto (`o86_open_well`, eseguito da `@dopo` nelle misure finali); `dyer`, `tithe_barn`, `nr_sail_loft` hanno la rampa più dolce, `herbalist_cellar` l'ha staccata dal muro, `floe_ice_cellar` e `keep_undercroft` hanno l'uscita un passo prima della volta. Nel JSON `stairs` elenca le rampe di ogni stanza, `[piede, cima, larghezza]`: con `SOLO_SCALE=1` il generatore aggiorna solo quell'elenco. **Chi tocca una scala lancia** `godot --headless --path . -s res://tools/godot/stairs_check.gd -- stanza`: chiede pendenza fino a 45° (44° se in cima si prosegue a piedi), 84 cm di passaggio, 1,75 m sopra i piedi, 90 cm liberi davanti al primo gradino e la telecamera ad almeno 1 m.
- **Cedar Deep** (`_17.py`) nasce già a misura: da 12,6 a 15,9 m² percorribili nelle case, 29,5 nella sala delle ruote. Torretta e padiglione di Eight Vales (`_18.py`): 17,8 e 12,7 m².
- **Casa alta e case tonde di Cedar Deep** (`_50.py` ... `_57.py`) nascono già a misura: sala 39,8 m²; stanza del registro 29,6 m²; dormitorio 20,4 m²; corderia 22,8 m² percorribili.
- **Altre case dei boscaioli di Cedar Deep** (`_58.py` ... `_61.py`), a misura: infermeria 20,7 m²; dispensa fredda 14,3 m²; intagliatori 22,9 m²; casa dei bambini 23 m² percorribili.
- **Revisione del 23/12/2026** (`_19.py`): dodici stanze che erano vuote, buie o di un colore solo hanno arredi, tappeti, lanterne e luce nuovi.
- **Revisione del 24/12/2026** (`_20.py` … `_29.py`): altre 51 stanze di tutte le terre, ognuna con pezzi propri e una piccola storia leggibile (la vigilia della regata, il cero dell'anno, i musici della locanda, la ruota del timone). Luce ricalcolata, pavimento percorribile mai sotto 11 m². Tavola prima e dopo: `production/qa/evidence/environments/interni-revisione-2026-12-24.jpg`. Restano da rivedere le stanze che non compaiono in nessun `enrich('…')` dei file `_19` … `_29`.
- **Veduta dipinta.** La grande apertura della casa del tè (`panorama()`) è fatta di piani distanti (cielo, nevi, cime, pini, terrazze, fiume), quindi scorre con chi cammina. Usa il materiale dei vetri e segue la luce dell'ora: dove `UV.x` è maggiore di 0 lo shader mostra il colore dipinto.

## Uso in Godot

```gdscript
var room := InteriorRoom.new()
room.room_id = &"bakery"
add_child(room)
player.global_transform = room.arrival(&"outside")
room.exit_entered.connect(func(target, body): pass)  # il livello decide dissolvenza e cambio stanza
```

- `InteriorRoom` (`src/levels/interiors/interior_room.gd`) carica modello, collisioni, luci, ambiente e uscite da `interiors.json`.
- `set_cutaway(true)` nasconde le pareti e il soffitto dal lato della camera, per una vista dall'esterno.
- `InteriorRoom.dress(nodo)` dà i materiali condivisi agli arredi di `furniture/` (misure e triangoli in `furniture.json`).
- `InteriorRoom.validate(dati)` controlla che ogni uscita abbia il ritorno e sia raggiungibile a piedi.
- La luce rimbalzata di fuochi e giorno è calcolata in Blender e scritta nei vertici (`CUSTOM0` fuoco e bordi, `CUSTOM1` giorno); le luci in
  tempo reale aggiungono lume diretto, ombre e tremolio. `set_daylight(colore, energia)` accorda finestre e luce del giorno con l'ora del gioco.
- **Luce della stanza per terra** (26/12/2026): `src/levels/interiors/data/light/<terra>.json`, valori della terra (`land`) e poi della
  stanza (`rooms`). Si toccano senza rifare il modello: `fire`, `lamp_day`, `day`, `beam`, `beam_color`, `slope`, `shade`, `shade_level`,
  `exposure`, `lights`, e `grade` solo per la terra. Il significato è in cima a `interior_room.gd`. Una stanza nuova va aggiunta al file
  della sua terra, anche vuota (`{}`): lo controlla `test_every_room_has_its_light_in_one_land`.
- Il fuoco è `HearthFire` (`src/vfx/hearth_fire.gd`), riutilizzabile fuori: fiamme animate, faville, fumo, braci che respirano e luce che trema.
- Le luci stanno dove brucia la fiamma. I lampadari sono nel gruppo `Lamps`, su un livello di disegno proprio, così non fanno ombre giganti.
- Il nodo `Props` contiene gli oggetti sciolti come `RigidBody3D` fermi sul livello 6 (valore 32), con i metadati `prop_kind`, `action`
  (`take`, `move`, `examine`) e, se servono, `item_id` e `amount`. Dopo averne spostato uno, chiamare `refresh_prop(corpo)`.
- L'archivio nascosto del mastio, con una tazza usata da poco, è una proposta di racconto: la trama può cambiarla o ignorarla.

## File

- `<stanza>/<stanza>.glb` con i gruppi `Base`, `WallBack`, `WallLeft`, `WallRight`, `WallFront`, `Ceiling`, `Lamps`; `<stanza>_collision.glb` con le collisioni semplici.
- `props/` e `props.json`: modelli degli oggetti sciolti, condivisi tra le stanze.
- Texture condivise con le case: `../hp_village_kit/hp_village_kit_albedo.png` (4K, tinta nei vertici) e `../hp_house_kit/hp_house_kit_normal.png`.
- `interior_detail_albedo.png` e `interior_detail_normal.png`: cinque superfici ravvicinate (vimini, taglio del tronco, ferro battuto, lino, intonaco), una sotto l'altra,
  1024 px ciascuna. `interior_kit.gdshader` le posa in scala reale sopra le tinte delle stanze. Quattro vengono dal catalogo comune
  `assets/art/environments/materials/surfaces/`, il taglio del tronco è generato. Si rifanno con `tools/art/interior_detail.py`.
- `interior_volume.png`: quattro superfici con volume (legno piallato, legno sbozzato, pietra lavorata, intonaco a frattazzo), 2 m per lato,
  2048 px ciascuna: pendenza in rosso e verde, altezza in blu, tono in alfa. Lo shader le posa in metri veri: il legno segue la vena del pezzo,
  pietra e intonaco il piano della parete. Si rifà con `tools/art/interior_volume.py`.
- `interior_views.png`: il paesaggio di ogni terra dietro ai vetri, ritagliato dalle tavole approvate (`tools/art/interior_views.py`). Quale
  terra e dove sta l'orizzonte: `VIEWS` in `interior_room.gd`.
- `interior_kit.tres` (contorno seppia), `interior_foliage.tres` (foglie, due facce), `interior_glow.tres` (fiamme e vetri accesi).

## Rigenerare

`python tools/blender/hollow_plains_interiors.py assets/art/3d/environments/hollow_plains/hp_house_kit assets/art/3d/environments/hollow_plains/interiors [stanze… | furniture]`
con `bpy` 5.3. Usa `tools/blender/village_kit/`. Lo script controlla anche che ogni uscita sia raggiungibile a piedi.

`tools/blender/hollow_plains_interior_masks.py` rifà le maschere di fuoco, macchie e rumore. `tools/godot/interior_bench.tscn` misura i tempi
di quattro viste per stanza. Prima misura (GTX 1660 Super, 1920 x 1061): locanda 8,3-8,8 ms, carradore 3,8-5,0, forno 4,6-6,0, fucina 4,3-5,2,
contro un limite di 16,7 ms.

### Oggetti e pavimenti (regola di Valerio, 27/12/2026)

Pavimento, porte e gradini liberi; un oggetto a terra solo se ha una funzione e sta fuori dal percorso.

- `tools/blender/hollow_plains_interior_order.py` posa gli oggetti piccoli: al massimo una scena per piano (scrivere, mangiare, pestare le
  erbe…), mai sui gradini, niente candele sui davanzali. A terra solo stivali vicino alla porta di casa e ceppi vicino al fuoco.
- `SOLO_OGGETTI=1` davanti al comando qui sopra rifà soltanto gli oggetti sciolti di `interiors.json`, senza rifare i modelli né la luce.
- `tools/art/interior_sweep.py` toglie dai modelli già illuminati briciole, trucioli, rametti e muschio a terra, e i pezzi che ingombrano
  scritti in `tools/art/interior_sweep.json` (`take`: scatole in metri; `keep`: dove la polvere del mestiere resta; `moss`: via i ciuffi verdi; `flat`: via paglia e fogli calpestati).
  Il generatore lo passa da solo alle stanze che ricostruisce.

### Tabelle che regolano le stanze

- `SPACE` e `WIDER` (`hollow_plains_interior_space.py`): quanto si allargano pianta e altezza. `WIDER` si moltiplica a `SPACE` per le stanze
  che erano ancora strette. L'interno può essere un poco più grande del guscio esterno: la porta è un passaggio, non una finestra.
- `FEW` (`hollow_plains_interiors_49.py`): numero massimo di oggetti sciolti, per lasciare i piani leggibili.
- `TONE` (stesso file): schiarisce o scurisce muri e soffitto. `GAIN` (`hollow_plains_interiors.py`): forza della luce del fuoco.

## Miglioramenti futuri

Fuoco della locanda con lingue più profonde attorno ai ciocchi e braci più larghe; qualcosa dentro la pentola; bancone con le botti come
nella tavola 4.

Prove: `production/qa/evidence/environments/hollow-plains-interni-*-2026-12-22.jpg`.

## Porte dei livelli

`InteriorVisits` (`src/levels/interiors/interior_visits.gd`) porta Wren dentro e fuori: la stanza si costruisce quando si entra e si libera quando si esce, quindi all'aperto non pesa.

- **Hollow Plains**: campo `room` nelle voci `doors` e `ways` di `hollow_plains_objects.json`.
  Le case a schiera alternano `hp_row_parlour` e `hp_row_workroom` per tipo di casa; nel mulino di legno si entra dalla porta dietro, in cima alla scala.
  Il mulino di pietra ha due ante: quella a terra dà su `windmill_base`, quella sul ballatoio su `windmill_top`. Dei due granai tondi
  (`data/zones/granai.json`) si entra nel primo, `granary_round_a`, salendo la scala a pioli; l'altro ha l'anta chiusa.
- **Scrivenhold**: `ways` di `hold_paper_bindery` in `scrivenhold_objects.json`, sulla bottega dei cartai (`paper_shop`, con la soffitta `paper_loft`).
  `ways` di `hold_mill_house` sulla casa della chiusa (`sh_lock_keeper`). Le ali lunghe con l'alloggio dei copisti (`sh_wing_study`) sono in `scrivenhold_rooms.json`, una per posto.
- **Stillmere**: `src/levels/stillmere/data/stillmere_rooms.json`, case riconosciute per modulo e posizione, una stanza per anta. Le case non elencate restano chiuse; la casa di Pim (S04e) lo è di proposito, perché Gran si sente e non si vede.
- **Floe**: `doors` e `ways` di `floe_outpost`, `floe_ice_house`, `floe_bone_hall` e `floe_sod_house` in `floe_objects.json`.
- **Eight Vales**: `src/levels/eight_vales/data/eight_vales_rooms.json`, una stanza per anta. `kinds` vale per ogni casa di quel tipo, `places` per quella che sta in un punto preciso (la casa rossa sul ripiano è di Old Tam e Old Edda).
- **Narrows**: `src/levels/narrows/data/narrows_rooms.json`, stesso formato. Tamburi e sale comunicano al piano di sopra attraverso la galleria coperta, che dalla strada non si raggiunge.
- **Cedar Deep**: `src/levels/cedar_deep/data/cedar_deep_rooms.json`, stesso formato. La casa lunga ha un vano con due battenti che danno sulla stessa stanza. Le due case tonde sono lo stesso modello: la corderia si riconosce dal punto (`places`), l'altra è il dormitorio. Lo stesso vale per le due case dei boscaioli: infermeria nel punto indicato, casa dei bambini nell'altra. Nella casa alta la scala interna unisce sala e stanza del registro, e il ballatoio dà sul piano di sopra. La porta della segheria sta sulla parete di fondo del capannone (`MILL_DOOR` in `village_kit/sawmill.py`).

Eight Vales, Narrows e Cedar Deep leggono la loro tabella con `HouseRooms` (`src/levels/interiors/house_rooms.gd`).

Una stanza con due porte sulla strada ha due uscite, `outside` e `outside_<nome>`: il campo `way` dell'anta dice da quale si entra e si esce (bottega d'angolo, bottega del tè).

`drop` è quanto è più basso il terreno ai piedi degli scalini (Eight Vales). `step` è la distanza dall'anta a cui sta Wren (1,1 m se manca): sui ballatoi stretti va ridotta, altrimenti finisce oltre la ringhiera.
