## ./scatto.sh controlli/matematica/nubi.gd : is the seam at 160 m smooth (does the kink vanish with
## the step?), and is the penumbra of the clouds as wide as the disc it stands for?
extends "res://nubi/prova.gd"


func _initialize() -> void:
	_rng.seed = 5
	_rd = RenderingServer.create_local_rendering_device()
	_map = NubiMap.new(_rd)
	_seam()
	_penumbra()
	quit()


func _seam() -> void:
	_setup(Common.to_sun(14.0, 150.0), 0.0, Common.PENUMBRA)
	for h: float in [4.0, 2.0, 1.0]:
		var rays: Array[Vector4] = []
		for i in 64:
			var turn := TAU * i / 64.0
			var dir := Vector3(cos(turn), 0.03, sin(turn)).normalized()
			for k in 5:
				rays.append(Vector4(0, 14, 0, 0))
				rays.append(Vector4(dir.x, dir.y, dir.z, 160.0 + (k - 2) * h))
		var out := _run(3, rays, 8192, 0.004)
		var kink := 0.0
		var worst := 0.0
		for i in 64:
			var v: Array[float] = []
			for k in 5:
				v.append(out[(i * 5 + k) * 2].y)
			var left := (v[2] - v[0]) / (2.0 * h)
			var right := (v[4] - v[2]) / (2.0 * h)
			kink += absf(right - left) / 64.0
			worst = maxf(worst, absf(right - left) / maxf(absf(left), 1e-9))
		print("seam, step %.1f m: mean slope change %.8f /m, worst relative to its own ray %.3f" % [h, kink, worst])


func _penumbra() -> void:
	for elevation: float in [14.0, 52.0]:
		for w: float in [0.013, 0.03, 0.06]:
			var sun := Common.to_sun(elevation, 150.0)
			_setup(sun, 0.45, w)
			var n := 300
			var points: Array[Vector3] = []
			var queries: Array[Vector4] = []
			for i in n:
				var p := Vector3(_rng.randf_range(-400, 400), 0.0, _rng.randf_range(-400, 400))
				points.append(p)
				queries.append(Vector4(p.x, p.y, p.z, 0))
				queries.append(Vector4.ZERO)
			var got := _run(0, queries)
			var r := 300.0 / sun.y * w
			var flat := Vector2(sun.x, sun.z).normalized()
			var line := "sun %.0f, w %.3f (radius %.1f m): rms against a disc wide x" % [elevation, w, r]
			for wide: float in [0.0, 0.75, 1.0, 1.25, 1.5, 2.0]:
				queries.clear()
				for p in points:
					for s in 64:
						var a := sqrt((s + 0.5) / 64.0) * r * wide
						var t := s * 2.399963
						var off := flat * (cos(t) * a / sun.y) + flat.orthogonal() * (sin(t) * a)
						queries.append(Vector4(p.x + off.x, 0.0, p.z + off.y, 0))
						queries.append(Vector4.ZERO)
				var direct := _run(0, queries)
				var sq := 0.0
				for i in n:
					var mean := 0.0
					for s in 64:
						mean += direct[(i * 64 + s) * 2].y / 64.0
					sq += (mean - got[i * 2].x) ** 2 / n
				line += "  %.2f: %.4f" % [wide, sqrt(sq)]
			print(line)
