# Equipaggiamento visibile su Wren (21/12/2026)

| File | Cosa mostra |
| --- | --- |
| `01-godot-asta-in-mano-roncola-sulla-schiena.png` | Godot 4.7.2, `test_range`, Wren fermo. In mano c'è la pertica (asta di frassino, puntale di ferro, legatura di filo cerato), costruita dai pezzi dall'`EquipmentRig`. Sulla schiena, in diagonale, c'è la roncola in asta (seconda arma da mischia). La fionda è arrotolata sul fianco destro. |
| `02-cappotto-prima-dopo.jpg` | Blender, Cycles. Sopra i pesi vecchi, sotto i nuovi, in quattro pose: corsa, scatto di fronte, scatto di lato, capriola. Pannelli e borsa seguono il bacino. Il pannello davanti segue di più la gamba, così il ginocchio alzato non lo buca. |
| `03-pezzi-e-innesti-v01.jpg` | Blender, vista dall'alto. Prima riga i 14 manici, seconda le 18 teste, terza le 6 legature, quarta i 16 innesti (ingranditi 4 volte). |

Cattura:

```
godot --path . --windowed --write-movie out/idle.png --quit-after 60 -s res://tools/godot/capture_scene.gd -- res://src/levels/test_range/test_range.tscn ""
```

Test: la suite GdUnit4 completa dava 126 casi al primo blocco e 141 al secondo, 0 errori e 0 fallimenti. Tra questi ci sono `tests/unit/equipment/` (WeaponVisual, EquipmentRig) e `tests/integration/player/test_equipment_on_wren.gd`.
