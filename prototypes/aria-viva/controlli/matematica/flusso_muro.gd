## ./scatto.sh controlli/matematica/flusso_muro.gd : a wall that is really 40 cm thick (prove.gd's
## one is 72 cm along x) drawn on maps of 0.5 m and 2 m a texel; fog lower than the crest must stay.
extends "res://flusso/prove.gd"


func _initialize() -> void:
	_rd = RenderingServer.get_rendering_device()
	for texel: float in [0.5, 2.0]:
		for half: float in [0.36, 0.2]:
			_begin()
			_land(func(x: float, z: float) -> Vector2:
				return Vector2(0.0, 3.0 if absf(x - 3.0 - z * 0.21) < half else 0.0), texel)
			_pour(func(x: float, z: float, _y: float) -> float: return 2.5 if x < -1.0 + z * 0.21 else 0.0)
			_steps(600)
			var layer := _air.get_layer(Air.Level.NEAR)
			var beyond := 0.0
			for j in range(-128, 128):
				for i in range(-128, 128):
					if (i + 0.5) * DX > 3.0 + (j + 0.5) * DX * 0.21 + 3.5:
						beyond += layer[_texel(i, j) * 2]
			print("wall %.2f m thick, map %.1f m a texel: gone through %.1f" % [half * 2.0, texel, beyond])
			_end()
	quit()
