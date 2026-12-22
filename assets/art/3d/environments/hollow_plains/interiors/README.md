# Interni di Hollow Plains (22/12/2026)

Sedici stanze arredate per gli otto edifici del villaggio e 131 arredi sciolti, fatti in Blender senza crediti dalle tavole
`assets/art/concept/environments/hollow-plains-interni-*.jpg`. Ogni piano è una stanza a sé. Le misure seguono l'edificio visto
da fuori, con un po' di respiro in più; finestre, botole, abbaini e grate stanno dove sono all'esterno. Fucina e carradore restano
tettoie aperte e non hanno altri piani.

| Stanza | Cosa è | Larghezza x profondità x altezza (m) | Triangoli | Uscite |
|---|---|---|---|---|
| `bakery` | Forno | 6,0 x 6,0 x 4,5 | 54.292 | fuori, `bakery_loft`, `bakery_cellar` |
| `bakery_loft` | Forno, camera sotto il tetto | 5,8 x 5,8 x 4,0 | 57.221 | `bakery` |
| `bakery_cellar` | Forno, mulino e farina | 6,0 x 6,0 x 3,5 | 60.549 | `bakery` |
| `smithy` | Fucina | 6,8 x 5,0 x 4,3 | 64.202 | fuori |
| `dyer` | Tintoria, due livelli | 5,2 x 5,2 x 5,9 | 59.152 | fuori, `dyer_attic` |
| `dyer_attic` | Tintoria, soffitta dei teli | 5,6 x 5,6 x 4,1 | 62.344 | `dyer` |
| `potter` | Vasaio | 6,6 x 4,8 x 2,7 | 49.604 | fuori, `potter_cellar` |
| `potter_cellar` | Vasaio, cava d'argilla | 6,6 x 5,0 x 2,9 | 90.640 | `potter` |
| `herbalist` | Erborista | 6,2 x 6,2 x 5,1 | 69.159 | fuori, `herbalist_cellar` |
| `herbalist_cellar` | Erborista, grotta della sorgente | 6,3 x 6,3 x 3,4 | 140.687 | `herbalist` |
| `cartwright` | Carradore | 8,0 x 5,4 x 4,6 | 39.642 | fuori |
| `inn_common` | Locanda, sala comune | 8,2 x 6,4 x 3,0 | 84.617 | fuori, `inn_cellar`, `inn_landing` |
| `inn_landing` | Locanda, pianerottolo | 8,4 x 3,5 x 2,7 | 49.855 | `inn_common`, `inn_guest`, `inn_attic`, fuori |
| `inn_guest` | Locanda, camera | 6,2 x 5,2 x 4,4 | 52.809 | `inn_landing` |
| `inn_attic` | Locanda, camerata | 8,4 x 5,9 x 3,8 | 72.641 | `inn_landing` |
| `inn_cellar` | Locanda, cantina | 8,4 x 6,0 x 3,5 | 68.663 | `inn_common` |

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
- Per ora le luci sono solo in tempo reale, con ombre sulle prime due di ogni stanza.

## File

- `<stanza>/<stanza>.glb` con i gruppi `Base`, `WallBack`, `WallLeft`, `WallRight`, `WallFront`, `Ceiling`; `<stanza>_collision.glb` con le collisioni semplici.
- Texture condivise con le case: `../hp_village_kit/hp_village_kit_albedo.png` (4K, tinta nei vertici) e `../hp_house_kit/hp_house_kit_normal.png`.
- `interior_kit.tres` (contorno seppia), `interior_foliage.tres` (foglie, due facce), `interior_glow.tres` (fiamme e vetri accesi).

## Rigenerare

`python tools/blender/hollow_plains_interiors.py assets/art/3d/environments/hollow_plains/hp_house_kit assets/art/3d/environments/hollow_plains/interiors [stanze… | furniture]`
con `bpy` 5.3. Serve `tools/blender/village_kit/` (PR 336). Lo script controlla anche che ogni uscita sia raggiungibile a piedi.

Prove: `production/qa/evidence/environments/hollow-plains-interni-*-2026-12-22.jpg`.
