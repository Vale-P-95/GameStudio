# Equipaggiamento visibile su Wren (21/12/2026)

| File | Cosa mostra |
| --- | --- |
| `01-godot-asta-in-mano-roncola-sulla-schiena.png` | Godot 4.7.2, `test_range`, Wren fermo. In mano c'è la pertica (asta di frassino, puntale di ferro, legatura di filo cerato), costruita dai pezzi dall'`EquipmentRig`. Sulla schiena, in diagonale, c'è la roncola in asta (seconda arma da mischia). La fionda è arrotolata sul fianco destro. |
| `02-cappotto-prima-dopo.jpg` | Blender, Cycles. Sopra i pesi vecchi, sotto i nuovi, in quattro pose: corsa, scatto di fronte, scatto di lato, capriola. Pannelli e borsa seguono il bacino. Il pannello davanti segue di più la gamba, così il ginocchio alzato non lo buca. |
| `03-pezzi-e-innesti-v01.jpg` | Blender, vista dall'alto. Prima riga i 14 manici, seconda le 18 teste, terza le 6 legature, quarta i 16 innesti (ingranditi 4 volte). |
| `04-varianti-mantello-blender.jpg` | Blender. Da sinistra: il mantello rilegato di base, la variante cerata (acqua), quella tinta con la corteccia della febbre e quella di lana (freddo). Cambia colore solo la tela chiara; pelle, cuoio e capelli restano com'erano. |
| `05-godot-quattro-look.jpg` | Godot 4.7.2, catturato con `tools/godot/capture_outfit.gd`. I quattro look in gioco: base con il kit alla cintura, cerato con il cappello di tela cerata, corteccia con la maschera, lana con il berretto di pelliccia. |
| `06-accessori-blender.jpg` | Blender. Cappello cerato, berretto di pelliccia, maschera di corteccia e kit del rilegatore (bende, fumo, pallottole d'argilla, lacci) sul fianco destro dietro. |

Cattura:

```
godot --path . --windowed --write-movie out/look.png --quit-after 45 -s res://tools/godot/capture_outfit.gd -- res://src/resources/equipment/outfits/outfit_water.tres
godot --path . --windowed --write-movie out/idle.png --quit-after 60 -s res://tools/godot/capture_scene.gd -- res://src/levels/test_range/test_range.tscn ""
```

Test: la suite GdUnit4 completa dava 126 casi al primo blocco 141 al secondo e 143 al terzo, 0 errori e 0 fallimenti. Tra questi ci sono `tests/unit/equipment/` (WeaponVisual, EquipmentRig) e `tests/integration/player/test_equipment_on_wren.gd`.
