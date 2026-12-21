# Wren al posto del manichino (21/12/2026)

Prove della sostituzione del manichino con il modello di Wren nel prototipo (`src/gameplay/player/player.tscn`).

| File | Cosa mostra |
| --- | --- |
| `01-base-hunyuan.jpg` | Base grezza Hunyuan 3D v3 (200k facce) da fronte, 3/4, lato e retro |
| `02-low-poly-28k.jpg` | Low poly da 28k triangoli con la texture originale |
| `03-pose-animazioni-blender.jpg` | Dodici clip trasferite (fermo, camminata, corsa, scatto, attacco, capriola, salto, colpo, guardia, interazione, morte, accovacciato) |
| `04`-`08-godot-*.png` | Godot 4.7.2, scena `test_range`, catturate con `tools/godot/capture_scene.gd` e Movie Maker (Vulkan software, lavapipe): fermo col bastone, scatto, corsa laterale, attacco leggero, capriola |

Come si rifanno le catture (con display, o `xvfb-run` in container):

```
godot --path . --windowed --write-movie out/run.png --quit-after 70 -s res://tools/godot/capture_scene.gd -- res://src/levels/test_range/test_range.tscn "10:move_forward,12:sprint"
```

Test: suite GdUnit4 completa, 113 casi, 0 errori; `test_every_clip_name_is_in_the_wren_body` controlla che le 13 clip usate da `PlayerAnimator` esistano nel nuovo GLB.
