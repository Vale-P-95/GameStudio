# Evidenze: clip di Wren per famiglia d'arma

| File | Cosa mostra | Come si rigenera |
| --- | --- | --- |
| `01-clip-per-famiglia.jpg` | Una riga per famiglia (asta due volte: affondo e colpo dall'alto, poi lama, attrezzi doppi, maglio, correggiato, uncino, fionda, balestra). Prima colonna: idle d'impugnatura (mira per fionda e balestra); poi l'attacco al 25, 45, 60 e 85% | `xvfb-run` con lavapipe, `godot --path . res://tools/godot/capture_weapon_clips.tscn -- <out.png> 30` |

Le clip nascono da `assets/art/3d/characters/wren/scripts/wren_weapon_clips.py` (pose chiave, IK a due ossa, pugno chiuso) ed escono con `wren_export.py`.
Test: `tests/unit/player/test_player_animator.gd` (clip presenti nel GLB, idle per ogni famiglia, scelta dell'attacco).
