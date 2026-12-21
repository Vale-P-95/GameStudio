# Pezzi d'arma modulari

Ogni `WeaponPart` (`src/resources/weapons/parts/*.tres`) ha nel campo `visual` il suo modello GLB, preso da `parts/`. `WeaponVisual` (`src/gameplay/player/equipment/weapon_visual.gd`) monta l'arma a partire dai pezzi. `EquipmentRig` la aggancia a Wren: l'arma attiva va in mano, le altre armi da mischia sulla schiena e quella a distanza sul fianco.

## Convenzioni

- L'unità è il metro. In Blender l'asse dell'arma è +Y, che in Godot diventa -Z dopo l'export Y-up.
- L'origine di un **Haft** (manico) è il punto della presa. Il manico contiene due empty: `HeadSocket` (dove inizia la testa) e `BindingSocket` (dove sta la legatura).
- **Head** (testa) e **Binding** (legatura) partono dalla propria origine e crescono lungo +Y.
- Stile: low poly, colori pieni dalla palette dell'art direction, niente texture. Ogni pezzo ha al massimo qualche centinaio di triangoli.

## Pezzi (v01)

| File | Famiglia | Triangoli |
| --- | --- | --- |
| `wpn_haft_ash_pole.glb` | Pole | 28 |
| `wpn_head_iron_cap.glb` | Pole | 56 |
| `wpn_head_billhook.glb` | Pole | 72 |
| `wpn_binding_waxed_cord.glb` | tutte | 140 |
| `wpn_haft_leather_strap.glb` | Sling | 72 |
| `wpn_head_river_stone.glb` | Sling | 20 |
| `wpn_haft_oak_handle.glb` | Blade | 56 |
| `wpn_head_sickle.glb` | Blade | 88 |
| `wpn_binding_leather_wrap.glb` | Blade | 168 |

Per rifarli:

```
blender -b --factory-startup --python scripts/build_weapon_parts.py -- parts
```

## Da fare

Mancano gli altri pezzi del catalogo (`design/mechanics/data/armi-oggetti.json`, 35 pezzi), i punti di aggancio per gli innesti, il segno dei pezzi rodati e il kit del rilegatore alla cintura.
