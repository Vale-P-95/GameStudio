## ./scatto.sh controlli/matematica/flusso_finestra.gd : change of reference height, new cells taken
## from the wide level, fast bodies, precision of the read map.
extends "res://flusso/prove.gd"


func _initialize() -> void:
	_rd = RenderingServer.get_rendering_device()
	var flat := func(_x: float, _z: float) -> Vector2: return Vector2.ZERO
	for to: Vector3 in [Vector3(600, 60, 0), Vector3(600, 100, 0), Vector3(24, 81, 0), Vector3(24, -90, 0)]:
		_begin()
		_air.use_far = true
		_land(flat)
		for level: int in [Air.Level.FAR, Air.Level.NEAR]:
			var layer := PackedFloat32Array()
			layer.resize(SIDE * SIDE * 2)
			for k in SIDE * SIDE:
				layer[k * 2] = 3.0
				layer[k * 2 + 1] = 0.6
			_air.set_layer(level, layer)
		_air.follow(to)
		var t := _totals()
		print("flat land, 3 m of fog, eye goes to %s: near level h from %.2f to %.2f m" % [to, t.least, t.most])
		_end()
	# Steep land with no fog at all in the wide level: what do new near cells receive?
	_begin()
	_air.use_far = true
	_land(func(x: float, z: float) -> Vector2:
		var y := 12.0 * sin(x * 0.11) * cos(z * 0.13)
		return Vector2(y, y))
	print("empty wide level on rough land: near h sum %.4f, most %.3f" % [_totals().h, _totals().most])
	_end()
	_begin()
	_air.use_far = true
	_land(func(x: float, z: float) -> Vector2:
		var y: float = Valle.height(x, z)
		return Vector2(y, y))
	print("empty wide level, comune/valle: near h sum %.4f, most %.3f" % [_totals().h, _totals().most])
	_end()
	# Read map: top of a slowly rising layer, eye 30 m over it or at the limit of the reference.
	for height: float in [2.0, 40.0, 70.0]:
		_begin()
		_land(func(_x: float, _z: float) -> Vector2: return Vector2(-height, -height))
		_pour(func(_x: float, _z: float, _y: float) -> float: return 3.0)
		var layer := PackedFloat32Array()
		layer.resize(SIDE * SIDE * 2)
		for k in SIDE * SIDE:
			layer[k * 2] = 3.0 + (k % 97) / 97.0 * 0.3
			layer[k * 2 + 1] = 0.6
		var grid: Air.Grid = _air._levels[0]
		_rd.texture_update(grid.layer[grid.now], 0, layer.to_byte_array())
		for i in 200:
			_air._read(Air.Level.NEAR, false)
		var got := _rd.texture_get_data(_air.near_map, 0)
		var worst := 0.0
		for k in SIDE * SIDE:
			worst = maxf(worst, absf(got.decode_half(k * 8) - (-height + layer[k * 2])))
		print("read map after 200 readings, ground %.0f m under the reference: top wrong by %.3f m at most" % [height, worst])
		_end()
	for fast: float in [20.0, 60.0, 400.0]:
		_begin()
		_land(flat)
		_pour(func(_x: float, _z: float, _y: float) -> float: return 3.0)
		_air._placed = true
		var first := _totals()
		var top := 0.0
		for i in 60:
			_air.step(1.0 / 15.0, Vector2.ZERO, 0.0, [Vector4(0, 0, 0, 4.0), Vector4(fast, 0, 1.8, 0)])
			top = maxf(top, _fastest())
		var t := _totals()
		print("body %.0f m/s radius 4 m: broken %d, mass %s, fastest %.1f, thickest %.2f m" % [fast, t.broken, _e(t.h / first.h - 1.0), top, t.most])
		_end()
	quit()
