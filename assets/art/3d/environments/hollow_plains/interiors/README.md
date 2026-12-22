# Interni di Hollow Plains (22/12/2026)

Ventiquattro stanze arredate per dodici edifici, più gli arredi sciolti di `furniture/`, fatti in Blender senza crediti dalle tavole
`assets/art/concept/environments/hollow-plains-interni-*.jpg`. Ogni piano è una stanza a sé. Le misure seguono l'edificio visto
da fuori, con un po' di respiro in più; finestre, botole, abbaini e grate stanno dove sono all'esterno. Fucina e carradore restano
tettoie aperte e non hanno altri piani. Il livello di riferimento, approvato da Valerio, è la sala comune della locanda.

| Stanza | Cosa è | Larghezza x profondità x altezza (m) | Triangoli | Oggetti sciolti | Uscite |
|---|---|---|---|---|---|
| `bakery` | Forno | 6,0 x 6,0 x 4,5 | 97.072 | 14 | fuori, `bakery_loft`, `bakery_cellar` |
| `bakery_loft` | Forno, camera sotto il tetto | 5,8 x 5,8 x 4,0 | 77.479 | 19 | `bakery` |
| `bakery_cellar` | Forno, mulino e farina | 6,0 x 6,0 x 3,5 | 85.650 | 34 | `bakery` |
| `smithy` | Fucina | 6,8 x 5,0 x 4,3 | 146.581 | 32 | fuori |
| `dyer` | Tintoria, due livelli | 5,2 x 5,2 x 5,9 | 150.414 | 22 | fuori, `dyer_attic` |
| `dyer_attic` | Tintoria, soffitta dei teli | 5,6 x 5,6 x 4,1 | 119.382 | 23 | `dyer` |
| `potter` | Vasaio | 6,6 x 4,8 x 2,7 | 82.091 | 21 | fuori, `potter_cellar` |
| `potter_cellar` | Vasaio, cava d'argilla | 6,6 x 5,0 x 2,9 | 116.748 | 29 | `potter`, fuori |
| `herbalist` | Erborista | 6,2 x 6,2 x 5,1 | 87.364 | 36 | fuori, `herbalist_cellar` |
| `herbalist_cellar` | Erborista, grotta della sorgente | 6,3 x 6,3 x 3,4 | 142.086 | 14 | `herbalist` |
| `cartwright` | Carradore | 8,0 x 5,4 x 4,6 | 88.540 | 23 | fuori |
| `inn_common` | Locanda, sala comune | 8,2 x 6,4 x 3,0 | 206.084 | 94 | fuori, `inn_cellar`, `inn_landing` |
| `inn_landing` | Locanda, pianerottolo | 8,4 x 3,5 x 2,7 | 74.129 | 19 | `inn_common`, `inn_guest`, `inn_attic`, fuori |
| `inn_guest` | Locanda, camera | 6,2 x 5,2 x 4,4 | 80.765 | 34 | `inn_landing` |
| `inn_attic` | Locanda, camerata | 8,4 x 5,9 x 3,8 | 123.299 | 31 | `inn_landing` |
| `inn_cellar` | Locanda, cantina | 8,4 x 6,0 x 3,5 | 88.104 | 39 | `inn_common`, fuori |
| `tithe_barn` | Granaio delle decime | 12,0 x 6,0 x 7,0 | 204.654 | 24 | fuori |
| `barn_cellar` | Granaio, cantina | 7,0 x 4,5 x 3,4 | 95.896 | 15 | fuori |
| `cooperage` | Bottaio | 8,0 x 6,6 x 4,4 | 111.461 | 25 | fuori |
| `gate_room` | Stanza sopra il portale | 6,5 x 4,1 x 3,8 | 86.454 | 34 | fuori |
| `bell_base` | Campanile, base e corde | 4,9 x 4,9 x 3,9 | 67.431 | 13 | fuori |
| `bell_ringer` | Campanile, stanza del campanaro | 4,5 x 4,5 x 2,8 | 76.633 | 26 | fuori |
| `keep_undercroft` | Mastio, sotterraneo | 10,0 x 7,2 x 4,0 | 113.620 | 38 | fuori, `keep_archive` |
| `keep_archive` | Mastio, archivio nascosto | 6,0 x 6,0 x 4,2 | 146.907 | 25 | `keep_undercroft` |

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
