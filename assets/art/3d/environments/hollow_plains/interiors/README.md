# Interni di Hollow Plains (22/12/2026)

Sessanta stanze arredate: trentasei per ventuno edifici di Hollow Plains, ventidue (`marsh_*`) per le case di Stillmere e due (`floe_*`) per la costa di Floe, più gli arredi sciolti di `furniture/`, fatti in Blender senza crediti dalle tavole
`assets/art/concept/environments/hollow-plains-interni-*.jpg`, `stillmere-interni-*.jpg` e `floe-interni-*.jpg`. Ogni piano è una stanza a sé. Le misure seguono l'edificio visto
da fuori, con un po' di respiro in più; finestre, botole, abbaini e grate stanno dove sono all'esterno. Fucina e carradore da
fuori sono botteghe aperte: dentro il lato aperto è chiuso da portoni con i vetri in alto. Il livello di riferimento, approvato da Valerio, è la sala comune della locanda.

| Stanza | Cosa è | Larghezza x profondità x altezza (m) | Triangoli | Oggetti sciolti | Uscite |
|---|---|---|---|---|---|
| `bakery` | Forno | 6,0 x 6,0 x 4,5 | 123.752 | 16 | fuori, `bakery_loft`, `bakery_cellar` |
| `bakery_loft` | Forno, camera sotto il tetto | 5,8 x 5,8 x 4,0 | 77.479 | 19 | `bakery` |
| `bakery_cellar` | Forno, mulino e farina | 6,0 x 6,0 x 3,5 | 85.650 | 34 | `bakery` |
| `smithy` | Fucina | 6,8 x 5,0 x 4,3 | 160.613 | 30 | fuori |
| `dyer` | Tintoria, due livelli | 5,2 x 5,2 x 5,9 | 150.414 | 22 | fuori, `dyer_attic` |
| `dyer_attic` | Tintoria, soffitta dei teli | 5,6 x 5,6 x 4,1 | 119.382 | 23 | `dyer` |
| `potter` | Vasaio | 6,6 x 4,8 x 2,7 | 137.363 | 21 | fuori, `potter_cellar` |
| `potter_cellar` | Vasaio, cava d'argilla | 6,6 x 5,0 x 2,9 | 116.748 | 29 | `potter`, fuori |
| `herbalist` | Erborista | 6,2 x 6,2 x 5,1 | 138.492 | 36 | fuori, `herbalist_cellar` |
| `herbalist_cellar` | Erborista, grotta della sorgente | 6,3 x 6,3 x 3,4 | 167.886 | 14 | `herbalist` |
| `cartwright` | Carradore | 8,0 x 5,4 x 4,6 | 105.406 | 23 | fuori |
| `inn_common` | Locanda, sala comune | 8,2 x 6,4 x 3,0 | 206.084 | 94 | fuori, `inn_cellar`, `inn_landing` |
| `inn_landing` | Locanda, pianerottolo | 8,4 x 3,5 x 2,7 | 109.328 | 22 | `inn_common`, `inn_guest`, `inn_attic`, fuori |
| `inn_guest` | Locanda, camera | 6,2 x 5,2 x 4,4 | 80.765 | 34 | `inn_landing` |
| `inn_attic` | Locanda, camerata | 8,4 x 5,9 x 3,8 | 123.299 | 31 | `inn_landing` |
| `inn_cellar` | Locanda, cantina | 8,4 x 6,0 x 3,5 | 146.306 | 42 | `inn_common`, fuori |
| `tithe_barn` | Granaio delle decime | 12,0 x 6,0 x 7,0 | 232.012 | 21 | fuori |
| `barn_cellar` | Granaio, cantina | 7,0 x 4,5 x 3,4 | 186.880 | 23 | fuori |
| `cooperage` | Bottaio | 8,0 x 6,6 x 4,4 | 111.461 | 25 | fuori |
| `gate_room` | Stanza sopra il portale | 6,5 x 4,1 x 3,8 | 140.954 | 38 | fuori |
| `bell_base` | Campanile, base e corde | 4,9 x 4,9 x 3,9 | 67.431 | 13 | fuori |
| `bell_ringer` | Campanile, stanza del campanaro | 4,5 x 4,5 x 2,8 | 91.297 | 26 | fuori |
| `keep_undercroft` | Mastio, sotterraneo | 10,0 x 7,2 x 4,0 | 113.620 | 38 | fuori, `keep_archive` |
| `keep_archive` | Mastio, archivio nascosto | 6,0 x 6,0 x 4,2 | 146.907 | 25 | `keep_undercroft` |
| `elders_hall` | Sala degli anziani | 10,0 x 7,4 x 6,5 | 321.897 | 59 | fuori |
| `elders_cellar` | Sala degli anziani, cantina | 7,0 x 5,1 x 3,0 | 180.671 | 37 | fuori |
| `tower_house` | Casa torre, piano terra | 4,6 x 4,4 x 3,0 | 174.193 | 30 | fuori, `tower_top`, `tower_cellar` |
| `tower_top` | Casa torre, stanza in cima | 5,6 x 5,2 x 5,0 | 114.374 | 27 | `tower_house` |
| `tower_cellar` | Casa torre, cantina | 4,6 x 4,4 x 2,6 | 125.567 | 26 | `tower_house` |
| `house_hill` | Casa nella collina | 7,6 x 5,1 x 3,0 | 170.066 | 52 | fuori |
| `house_twin` | Casa a due torri | 7,8 x 5,1 x 4,3 | 181.915 | 42 | fuori |
| `house_aframe` | Casa a capanna | 5,7 x 6,1 x 6,7 | 148.603 | 21 | fuori |
| `house_stepped` | Casa a gradoni | 6,2 x 5,2 x 4,0 | 278.620 | 42 | fuori |
| `house_courtyard` | Casa a corte | 7,6 x 6,8 x 3,0 | 301.169 | 54 | fuori |
| `house_bridge` | Casa ponte | 8,8 x 3,9 x 3,8 | 248.417 | 25 | fuori |
| `house_wavy` | Casa onda | 8,4 x 5,5 x 3,5 | 355.781 | 43 | fuori |
| `marsh_net_shop` | Casa a due piani, retaio | 7,0 x 5,5 x 2,8 | 254.525 | 29 | fuori |
| `marsh_net_home` | Casa a due piani, abitazione del retaio | 7,4 x 5,7 x 5,0 | 244.368 | 37 | fuori |
| `marsh_reed_shop` | Seconda casa a due piani, cestaio | 7,0 x 5,5 x 2,8 | 223.733 | 24 | fuori |
| `marsh_reed_home` | Seconda casa a due piani, abitazione del cestaio | 7,4 x 5,7 x 5,0 | 274.831 | 23 | fuori |
| `marsh_boat_house` | Casa ricavata da una barca | 8,3 x 5,1 x 3,6 | 164.485 | 33 | fuori |
| `marsh_boat_yard` | Cantiere delle barche | 9,9 x 6,8 x 4,6 | 224.939 | 19 | fuori |
| `marsh_boatmen_hall` | Sala dei barcaioli | 9,9 x 7,5 x 5,6 | 300.385 | 32 | fuori |
| `marsh_gran_house` | Casa della nonna | 7,3 x 6,2 x 5,1 | 227.893 | 39 | fuori |
| `marsh_oldest_house` | La casa più antica | 7,3 x 6,2 x 4,9 | 357.441 | 34 | fuori |
| `marsh_fisher_cabin` | Casetta del pescatore | 5,7 x 5,5 x 4,6 | 210.089 | 29 | fuori |
| `marsh_watch_room` | Torre di vedetta, stanza in cima | 6,1 x 6,1 x 4,8 | 152.546 | 23 | fuori |
| `marsh_cobbler_cabin` | Casetta del ciabattino | 5,7 x 5,5 x 4,6 | 238.849 | 30 | fuori |
| `marsh_smoke_hall` | Affumicatoio | 8,3 x 6,2 x 3,5 | 261.666 | 26 | fuori |
| `marsh_smoke_home` | Affumicatoio, casa accanto | 9,4 x 6,2 x 5,1 | 279.384 | 43 | fuori |
| `marsh_herb_house` | Casa delle erbe | 7,3 x 6,2 x 5,1 | 252.871 | 27 | fuori |
| `marsh_pickle_hall` | Bottega dei sottaceti | 8,3 x 6,2 x 3,5 | 328.789 | 30 | fuori |
| `marsh_pickle_home` | Casa sopra i sottaceti | 9,4 x 6,2 x 5,1 | 210.336 | 59 | fuori |
| `marsh_whistle_cabin` | Casetta del fischiettaio | 5,7 x 5,5 x 4,6 | 192.021 | 24 | fuori |
| `marsh_candle_cabin` | Casetta della candelaia | 5,7 x 5,5 x 4,6 | 203.085 | 36 | fuori |
| `marsh_duck_cabin` | Casetta delle anatre | 5,7 x 5,5 x 4,6 | 186.818 | 24 | fuori |
| `marsh_wash_shop` | Lavanderia | 7,0 x 5,5 x 2,8 | 150.709 | 29 | fuori |
| `marsh_wash_home` | Casa sopra la lavanderia | 7,4 x 5,7 x 5,0 | 256.873 | 34 | fuori |
| `floe_outpost_room` | Costa di Floe, avamposto della Cancelleria | 7,3 x 6,0 x 3,5 | 242.043 | 30 | fuori |
| `floe_ice_cellar` | Costa di Floe, ghiacciaia dei cacciatori | 7,7 x 7,7 x 4,4 | 272.611 | 14 | fuori |

## Misure: tutto sta su Wren

Wren è alto 1,70 m e il suo corpo nel gioco è largo 0,70 m. Regola di Valerio del 23/12/2026 (REGOLE §3.11): oggetti e stanze in proporzione a Wren, con molto pavimento libero.

- **Pavimento comodo.** `walk` misura a piedi il pavimento raggiungibile dall'arrivo. Con mezzo metro abbondante attorno (raggio 0,55 m) ne servono almeno 6 m². Sotto i 5 m² la stanza è stretta.
- **Si allarga il guscio, non i mobili.** `tools/blender/hollow_plains_interior_space.py` allarga muri, pavimento, tetto, porte e finestre. I mobili tengono la loro misura e seguono il muro a cui sono appoggiati: si apre il centro.
- **La casa vista da fuori cresce uguale.** Stillmere: 1,3 in pianta e 1,15 in altezza (`HOUSE_GROW` in `gen_layout.py`). Floe: 1,3 (`GROWN` in `gen_camp.py`).
- Le stanze di Hollow Plains hanno ancora le misure di prima: sono le prossime.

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
- Il fuoco è `HearthFire` (`src/vfx/hearth_fire.gd`), riutilizzabile fuori: fiamme animate, faville, fumo, braci che respirano e luce che trema.
- Le luci stanno dove brucia la fiamma. I lampadari sono nel gruppo `Lamps`, su un livello di disegno proprio, così non fanno ombre giganti.
- Il nodo `Props` contiene gli oggetti sciolti come `RigidBody3D` fermi sul livello 6 (valore 32), con i metadati `prop_kind`, `action`
  (`take`, `move`, `examine`) e, se servono, `item_id` e `amount`. Dopo averne spostato uno, chiamare `refresh_prop(corpo)`.
- L'archivio nascosto del mastio, con una tazza usata da poco, è una proposta di racconto: la trama può cambiarla o ignorarla.

## File

- `<stanza>/<stanza>.glb` con i gruppi `Base`, `WallBack`, `WallLeft`, `WallRight`, `WallFront`, `Ceiling`, `Lamps`; `<stanza>_collision.glb` con le collisioni semplici.
- `props/` e `props.json`: modelli degli oggetti sciolti, condivisi tra le stanze.
- Texture condivise con le case: `../hp_village_kit/hp_village_kit_albedo.png` (4K, tinta nei vertici) e `../hp_house_kit/hp_house_kit_normal.png`.
- `interior_kit.tres` (contorno seppia), `interior_foliage.tres` (foglie, due facce), `interior_glow.tres` (fiamme e vetri accesi).

## Rigenerare

`python tools/blender/hollow_plains_interiors.py assets/art/3d/environments/hollow_plains/hp_house_kit assets/art/3d/environments/hollow_plains/interiors [stanze… | furniture]`
con `bpy` 5.3. Usa `tools/blender/village_kit/`. Lo script controlla anche che ogni uscita sia raggiungibile a piedi.

`tools/blender/hollow_plains_interior_masks.py` rifà le maschere di fuoco, macchie e rumore. `tools/godot/interior_bench.tscn` misura i tempi
di quattro viste per stanza. Prima misura (GTX 1660 Super, 1920 x 1061): locanda 8,3-8,8 ms, carradore 3,8-5,0, forno 4,6-6,0, fucina 4,3-5,2,
contro un limite di 16,7 ms.

## Miglioramenti futuri

Fuoco della locanda con lingue più profonde attorno ai ciocchi e braci più larghe; qualcosa dentro la pentola; bancone con le botti come
nella tavola 4.

Prove: `production/qa/evidence/environments/hollow-plains-interni-*-2026-12-22.jpg`.

## Porte dei livelli

`InteriorVisits` (`src/levels/interiors/interior_visits.gd`) porta Wren dentro e fuori: la stanza si costruisce quando si entra e si libera quando si esce, quindi all'aperto non pesa.

- **Hollow Plains**: campo `room` nelle voci `doors` e `ways` di `hollow_plains_objects.json`.
- **Stillmere**: `src/levels/stillmere/data/stillmere_rooms.json`, case riconosciute per modulo e posizione, una stanza per anta. Le case non elencate restano chiuse; la casa di Pim (S04e) lo è di proposito, perché Gran si sente e non si vede.
- **Floe**: `doors` e `ways` di `floe_outpost` e `floe_ice_house` in `floe_objects.json`.

`step` è la distanza dall'anta a cui sta Wren (1,1 m se manca): sui ballatoi stretti va ridotta, altrimenti finisce oltre la ringhiera.
