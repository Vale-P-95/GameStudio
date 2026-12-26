## ./scatto.sh controlli/matematica/flusso_precisione.gd : does the 16-bit speed keep up on a gentle
## slope? Run it also in a copy of the project with rg32f speeds (see matematica.md).
extends "res://flusso/prove.gd"


func _initialize() -> void:
	_rd = RenderingServer.get_rendering_device()
	for slope: float in [0.02, 0.005]:
		_begin()
		_land(func(x: float, _z: float) -> Vector2: return Vector2(-slope * x, -slope * x))
		_pour(func(_x: float, _z: float, _y: float) -> float: return 6.0)
		var s := _air.settings
		var u := 0.0
		var said := "slope %.3f: seconds, map, exact:" % slope
		for block in 6:
			_steps(600)
			for i in 600:
				var dt := 1.0 / 15.0
				var k := s.wind_drag * u / 6.0
				u = (u + dt * s.gravity * slope) / (1.0 + dt * (s.drag * u / 6.0 + k + s.damping))
			var bytes := _air.get_speed(Air.Level.NEAR)
			said += "  %d s %.4f %.4f" % [(block + 1) * 40, bytes.decode_half(_texel(0, 0) * 4), u]
		print(said)
		_end()
	quit()
