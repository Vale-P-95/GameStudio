# Evidenze: oggetti rapidi in mano

| File | Cosa mostra | Come si rigenera |
| --- | --- | --- |
| `01-oggetti-in-mano.png` | Esca, fumo, cetriolo e benda nella mano libera di Wren a metà del gesto | `xvfb-run` con lavapipe, `godot --path . res://tools/godot/capture_quick_tools.tscn -- <out.png>` |

Modelli da `assets/art/3d/props/quick_tools/build_quick_tools.py`. Test: `tests/integration/player/test_equipment_on_wren.gd`.
