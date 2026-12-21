# Evidenze: usura del mantello per terra

| File | Cosa mostra | Come si rigenera |
| --- | --- | --- |
| `01-usura-per-terra.jpg` | Colonne: pulito, Stillmere, Cedar Deep, Hollow Plains, Eight Vales, Narrows, Floe, Scrivenhold. Righe: mantello di default e variante acqua (l'usura si somma a qualunque variante) | `xvfb-run` con lavapipe, `godot --path . res://tools/godot/capture_land_wear.tscn -- <out.png>` |

Texture da `assets/art/3d/characters/wren/scripts/wren_land_wear.py` (dump delle UV in Blender, poi pittura in UV per altezza, orientamento e rumore 3D).
Test: `tests/integration/player/test_equipment_on_wren.gd` (strato di dettaglio sopra il mantello, pulizia), `tests/unit/ui/test_customization_model.gd` (una usura per ogni terra).
