extends Node3D
# PROTOTYPE - NOT FOR PRODUCTION
## Banco di prova: valle procedurale con boschi e villaggio, quattro impostazioni d'ombra
## a confronto. Avvio con `-- --prove` per immagini e numeri in res://out/.

const SIZE := 1024
const CHUNKS := 16

## Impostazioni a confronto: distanza di Godot, atlante, numero di cascate, mappa d'orizzonte.
const MODES := {
	"riferimento": {"dist": 900.0, "atlas": 8192, "splits": 4, "map": false},
	"lunga": {"dist": 800.0, "atlas": 4096, "splits": 4, "map": false},
	"gioco190": {"dist": 190.0, "atlas": 4096, "splits": 4, "map": false},
	"corta": {"dist": 60.0, "atlas": 4096, "splits": 2, "map": false},
	"corta_mappa": {"dist": 60.0, "atlas": 4096, "splits": 2, "map": true},
}
## Ore di prova: elevazione e azimut del sole (gradi).
const HOURS := {
	"alba": Vector2(7.0, 72.0),
	"tramonto": Vector2(14.0, -100.0),
}

var _noise := FastNoiseLite.new()
var _forest := FastNoiseLite.new()
var _rng := RandomNumberGenerator.new()
var _heights := PackedFloat32Array()
var _field := PackedFloat32Array()
var _materials: Array[ShaderMaterial] = []
var _camera := Camera3D.new()
var _sun := DirectionalLight3D.new()
var _env := Environment.new()
var _map := HorizonShadowMap.new()
var _max_height := 0.0
var _trees := 0
var _houses := 0


func _ready() -> void:
	_rng.seed = 7
	_noise.seed = 11
	_noise.frequency = 0.0042
	_noise.fractal_octaves = 4
	_forest.seed = 23
	_forest.frequency = 0.011
	_build_heights()
	var terrain := _material(0.0)
	var objects := _material(7.0)
	_build_terrain(terrain)
	_build_houses(objects)
	_build_trees(objects)
	add_child(_map)
	_map.setup(_pyramid(), _max_height + 1.0)
	for m: ShaderMaterial in _materials:
		_map.register(m)
	_build_view()
	_set_hour("tramonto")
	_set_mode("corta_mappa")
	print("scena: alberi=%d case=%d" % [_trees, _houses])
	if "--prove" in OS.get_cmdline_user_args():
		_run_proofs.call_deferred()


func _height(x: float, z: float) -> float:
	var h := _noise.get_noise_2d(x, z) * 70.0
	# Valle del villaggio e due crinali che gettano le ombre lunghe.
	var valley := exp(-(x * x) / (170.0 * 170.0) - pow(z + 60.0, 2.0) / (220.0 * 220.0))
	h = lerpf(h, 2.0, valley * 0.92)
	h += 48.0 * exp(-pow(x + 250.0 + sin(z * 0.012) * 40.0, 2.0) / (55.0 * 55.0))
	h += 38.0 * exp(-pow(x - 290.0 - sin(z * 0.017) * 35.0, 2.0) / (60.0 * 60.0))
	return h


func _build_heights() -> void:
	_heights.resize(SIZE * SIZE)
	_field.resize(SIZE * SIZE * 4)
	for j in SIZE:
		for i in SIZE:
			var h := _height(i + 0.5 - SIZE * 0.5, j + 0.5 - SIZE * 0.5)
			var k := j * SIZE + i
			_heights[k] = h
			_field[k * 4] = h
			_field[k * 4 + 1] = h
			_field[k * 4 + 2] = -1000.0
			_field[k * 4 + 3] = 1000.0
			_max_height = maxf(_max_height, h)


func _ground(x: float, z: float) -> float:
	var i := clampi(int(x + SIZE * 0.5), 0, SIZE - 1)
	var j := clampi(int(z + SIZE * 0.5), 0, SIZE - 1)
	return _heights[j * SIZE + i]


func _material(skip: float) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://spatial_world.gdshader")
	m.set_shader_parameter("self_skip", skip)
	_materials.append(m)
	return m


func _build_terrain(material: ShaderMaterial) -> void:
	var span := SIZE / CHUNKS
	for cz in CHUNKS:
		for cx in CHUNKS:
			var st := SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			var n := span / 2
			for j in n + 1:
				for i in n + 1:
					var x := -SIZE * 0.5 + cx * span + i * 2.0
					var z := -SIZE * 0.5 + cz * span + j * 2.0
					var h := _height(x, z)
					var meadow := Color(0.40, 0.52, 0.22).lerp(Color(0.66, 0.58, 0.28),
							clampf(_forest.get_noise_2d(x * 2.3, z * 2.3) + 0.4, 0.0, 1.0))
					st.set_color(meadow.lerp(Color(0.56, 0.45, 0.36), clampf((h - 38.0) / 20.0, 0.0, 1.0)))
					st.set_normal(Vector3(_height(x - 1, z) - _height(x + 1, z), 2.0,
							_height(x, z - 1) - _height(x, z + 1)).normalized())
					st.add_vertex(Vector3(x, h, z))
			for j in n:
				for i in n:
					var a := j * (n + 1) + i
					for idx: int in [a, a + 1, a + n + 1, a + 1, a + n + 2, a + n + 1]:
						st.add_index(idx)
			var mi := MeshInstance3D.new()
			mi.mesh = st.commit()
			mi.material_override = material
			add_child(mi)


func _add_tris(st: SurfaceTool, color: Color, points: Array) -> void:
	for t in range(0, points.size(), 3):
		var a: Vector3 = points[t]
		var b: Vector3 = points[t + 1]
		var c: Vector3 = points[t + 2]
		var normal := (c - a).cross(b - a).normalized()
		for v: Vector3 in [a, b, c]:
			st.set_color(color)
			st.set_normal(normal)
			st.add_vertex(v)


func _house_mesh() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var w := 4.0
	var d := 3.0
	var c: Array[Vector3] = [Vector3(-w, 0, -d), Vector3(w, 0, -d), Vector3(w, 0, d), Vector3(-w, 0, d)]
	var up := Vector3(0, 4.5, 0)
	for i in 4:
		var a := c[i]
		var b := c[(i + 1) % 4]
		_add_tris(st, Color(0.86, 0.76, 0.58), [a, a + up, b + up, a, b + up, b])
	var r0 := Vector3(-w, 7.5, 0)
	var r1 := Vector3(w, 7.5, 0)
	var roof := Color(0.66, 0.27, 0.18)
	_add_tris(st, roof, [c[0] + up, r0, r1, c[0] + up, r1, c[1] + up])
	_add_tris(st, roof, [c[2] + up, r1, r0, c[2] + up, r0, c[3] + up])
	_add_tris(st, Color(0.86, 0.76, 0.58), [c[1] + up, r1, c[2] + up, c[3] + up, r0, c[0] + up])
	return st.commit()


func _build_houses(material: ShaderMaterial) -> void:
	var mesh := _house_mesh()
	var placed: Array[Vector2] = []
	while placed.size() < 70:
		var p := Vector2(_rng.randf_range(-110, 110), _rng.randf_range(-200, 100))
		if placed.any(func(q: Vector2) -> bool: return q.distance_to(p) < 16.0):
			continue
		placed.append(p)
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.material_override = material
		var quarter := _rng.randi_range(0, 1)
		var y := _ground(p.x, p.y) - 0.3
		mi.position = Vector3(p.x, y, p.y)
		mi.rotation.y = quarter * PI * 0.5
		add_child(mi)
		var half := Vector2(4, 3) if quarter == 0 else Vector2(3, 4)
		for j in range(int(p.y - half.y + SIZE * 0.5), int(p.y + half.y + SIZE * 0.5)):
			for i in range(int(p.x - half.x + SIZE * 0.5), int(p.x + half.x + SIZE * 0.5)):
				var k := (j * SIZE + i) * 4 + 1
				_field[k] = maxf(_field[k], y + 6.0)
		_max_height = maxf(_max_height, y + 7.5)
	_houses = placed.size()


func _tree_mesh() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 5:
		var a := Vector3(cos(TAU * i / 5.0), 0, sin(TAU * i / 5.0)) * 0.35
		var b := Vector3(cos(TAU * (i + 1) / 5.0), 0, sin(TAU * (i + 1) / 5.0)) * 0.35
		var up := Vector3(0, 4.0, 0)
		_add_tris(st, Color(0.34, 0.22, 0.15), [a, b + up, a + up, a, b, b + up])
	# Chioma: ellissoide a centro y=6, raggio 3, semialtezza 3.
	var rings := 5
	var segs := 9
	var at := func(r: int, s: int) -> Vector3:
		var lat := PI * r / rings - PI * 0.5
		var lon := TAU * s / segs
		return Vector3(cos(lat) * cos(lon) * 3.0, 6.0 + sin(lat) * 3.0, cos(lat) * sin(lon) * 3.0)
	for r in rings:
		for s in segs:
			var p0: Vector3 = at.call(r, s)
			var p1: Vector3 = at.call(r, s + 1)
			var p2: Vector3 = at.call(r + 1, s)
			var p3: Vector3 = at.call(r + 1, s + 1)
			_add_tris(st, Color(0.21, 0.40, 0.20).lerp(Color(0.46, 0.55, 0.20), float(r) / rings),
					[p0, p2, p1, p1, p2, p3])
	return st.commit()


func _build_trees(material: ShaderMaterial) -> void:
	var mesh := _tree_mesh()
	var chunks := {}
	var step := 9.0
	var z := -SIZE * 0.5 + 8.0
	while z < SIZE * 0.5 - 8.0:
		var x := -SIZE * 0.5 + 8.0
		while x < SIZE * 0.5 - 8.0:
			var p := Vector2(x + _rng.randf_range(-3.5, 3.5), z + _rng.randf_range(-3.5, 3.5))
			x += step
			var village := absf(p.x) < 120.0 and p.y > -215.0 and p.y < 110.0
			var lone := _rng.randf() < 0.012
			if (_forest.get_noise_2d(p.x, p.y) < 0.12 and not lone) or (village and not lone):
				continue
			var scale_f := _rng.randf_range(0.7, 1.35)
			var y := _ground(p.x, p.y) - 0.3
			var key := Vector2i(int((p.x + SIZE * 0.5) / 128.0), int((p.y + SIZE * 0.5) / 128.0))
			if not chunks.has(key):
				chunks[key] = []
			chunks[key].append(Transform3D(Basis.from_scale(Vector3.ONE * scale_f), Vector3(p.x, y, p.y)))
			_stamp_crown(p, y + 6.0 * scale_f, 3.0 * scale_f)
			_trees += 1
		z += step
	for key: Vector2i in chunks:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = mesh
		mm.instance_count = chunks[key].size()
		for i in mm.instance_count:
			mm.set_instance_transform(i, chunks[key][i])
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.material_override = material
		add_child(mi)


## Scrive nel campo la chioma come intervallo base-cima: sotto resta aria.
func _stamp_crown(p: Vector2, center_y: float, radius: float) -> void:
	for j in range(int(p.y - radius + SIZE * 0.5), int(p.y + radius + SIZE * 0.5) + 1):
		for i in range(int(p.x - radius + SIZE * 0.5), int(p.x + radius + SIZE * 0.5) + 1):
			var off := Vector2(i + 0.5 - SIZE * 0.5, j + 0.5 - SIZE * 0.5) - p
			var q := 1.0 - off.length_squared() / (radius * radius)
			if q <= 0.0:
				continue
			var k := (j * SIZE + i) * 4
			_field[k + 2] = maxf(_field[k + 2], center_y + radius * sqrt(q))
			_field[k + 3] = minf(_field[k + 3], center_y - radius * sqrt(q))
	_max_height = maxf(_max_height, center_y + radius)


## Piramide: massimo di suolo, pieno e cima; minimo della base (non perde occlusori lontani).
func _pyramid() -> Array[PackedFloat32Array]:
	var levels: Array[PackedFloat32Array] = [_field]
	var n := SIZE
	while n > 16:
		var src: PackedFloat32Array = levels[-1]
		var half := n / 2
		var dst := PackedFloat32Array()
		dst.resize(half * half * 4)
		for j in half:
			for i in half:
				var a := (j * 2 * n + i * 2) * 4
				var b := a + 4
				var c := a + n * 4
				var d := c + 4
				var o := (j * half + i) * 4
				for ch in 3:
					dst[o + ch] = maxf(maxf(src[a + ch], src[b + ch]), maxf(src[c + ch], src[d + ch]))
				dst[o + 3] = minf(minf(src[a + 3], src[b + 3]), minf(src[c + 3], src[d + 3]))
		levels.append(dst)
		n = half
	return levels


func _build_view() -> void:
	_env.background_mode = Environment.BG_COLOR
	_env.background_color = Color(0.93, 0.72, 0.56)
	_env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_env.ambient_light_color = Color(0.45, 0.45, 0.82)
	_env.ambient_light_energy = 0.55
	_env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_env.fog_enabled = true
	_env.fog_mode = Environment.FOG_MODE_DEPTH
	_env.fog_light_color = Color(0.80, 0.66, 0.68)
	_env.fog_depth_begin = 120.0
	_env.fog_depth_end = 1500.0
	_env.fog_depth_curve = 1.0
	var we := WorldEnvironment.new()
	we.environment = _env
	add_child(we)
	_sun.light_color = Color(1.0, 0.80, 0.54)
	_sun.light_energy = 2.3
	_sun.shadow_enabled = true
	_sun.shadow_normal_bias = 1.6
	_sun.directional_shadow_fade_start = 0.85
	add_child(_sun)
	_camera.fov = 62.0
	_camera.far = 1500.0
	add_child(_camera)
	_place_camera(0.0)


## Camera sul fianco della valle; `advance` la porta avanti di tanti metri.
func _place_camera(advance: float, up := 24.0) -> void:
	var z := 205.0 - advance
	_camera.position = Vector3(25.0, maxf(_ground(25.0, z), 2.0) + up, z)
	_camera.look_at(_camera.position + Vector3(-0.08, -0.17, -1.0))


func _to_sun(elevation: float, azimuth: float) -> Vector3:
	var e := deg_to_rad(elevation)
	var a := deg_to_rad(azimuth)
	return Vector3(sin(a) * cos(e), sin(e), -cos(a) * cos(e))


func _aim_sun(to_sun: Vector3) -> void:
	_sun.look_at_from_position(to_sun * 100.0, Vector3.ZERO)
	_map.set_sun(to_sun)


func _set_hour(hour: String) -> void:
	var h: Vector2 = HOURS[hour]
	_aim_sun(_to_sun(h.x, h.y))


func _set_mode(mode: String) -> void:
	var m: Dictionary = MODES[mode]
	RenderingServer.directional_shadow_atlas_set_size(m["atlas"], true)
	_sun.directional_shadow_max_distance = m["dist"]
	if m["splits"] == 4:
		_sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
		_sun.directional_shadow_split_1 = 0.07
		_sun.directional_shadow_split_2 = 0.18
		_sun.directional_shadow_split_3 = 0.45
	else:
		_sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
		_sun.directional_shadow_split_1 = 0.3
	for material: ShaderMaterial in _materials:
		material.set_shader_parameter("hs_enabled", m["map"])


func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func _grab() -> Image:
	await RenderingServer.frame_post_draw
	return get_viewport().get_texture().get_image()


func _mask(on: bool) -> void:
	_env.fog_enabled = not on
	_env.tonemap_mode = Environment.TONE_MAPPER_LINEAR if on else Environment.TONE_MAPPER_FILMIC
	_env.ambient_light_energy = 0.0 if on else 0.55
	_env.background_color = Color(0.5, 0.5, 0.5) if on else Color(0.93, 0.72, 0.56)
	_sun.light_color = Color.WHITE if on else Color(1.0, 0.80, 0.54)
	_sun.light_energy = 1.0 if on else 2.3
	for material: ShaderMaterial in _materials:
		material.set_shader_parameter("mask_view", on)


func _info(type: int, what: int) -> int:
	return RenderingServer.viewport_get_render_info(get_viewport().get_viewport_rid(), type, what)


func _save(image: Image, name_: String) -> void:
	image.save_png("res://out/%s.png" % name_)


## Immagini e numeri: viste fisse, avanzamento della camera, sole in movimento.
func _run_proofs() -> void:
	DirAccess.make_dir_recursive_absolute("res://out")
	var stats := {"alberi": _trees, "case": _houses}
	var args := OS.get_cmdline_user_args()
	await _frames(3)
	for shot: String in ["alba", "tramonto", "alba_terra", "tramonto_terra"]:
		var hour := shot.trim_suffix("_terra")
		_place_camera(60.0 if shot != hour else 0.0, 3.5 if shot != hour else 24.0)
		_set_hour(hour)
		while not _map.is_settled():
			await _frames(1)
		for mode: String in MODES:
			_set_mode(mode)
			await _frames(4)
			_save(await _grab(), "%s_%s" % [shot, mode])
			var S := RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW
			var V := RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE
			var D := RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME
			var P := RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME
			var O := RenderingServer.VIEWPORT_RENDER_INFO_OBJECTS_IN_FRAME
			stats["%s_%s" % [shot, mode]] = {"ombra_draw": _info(S, D), "ombra_prim": _info(S, P),
					"ombra_oggetti": _info(S, O), "visibile_draw": _info(V, D), "visibile_prim": _info(V, P)}
			_mask(true)
			await _frames(3)
			_save(await _grab(), "%s_%s_maschera" % [shot, mode])
			_mask(false)
			print(shot, " ", mode, " ", stats["%s_%s" % [shot, mode]])
	_place_camera(0.0)
	if not "--solo-fisse" in args:
		# Camera che avanza: 9 pose a passi di 6 m, stesse pose per tutte le impostazioni.
		_set_hour("tramonto")
		while not _map.is_settled():
			await _frames(1)
		for mode: String in ["riferimento", "gioco190", "corta", "corta_mappa"]:
			_set_mode(mode)
			_mask(true)
			for f in 9:
				_place_camera(f * 6.0)
				await _frames(3)
				_save(await _grab(), "moto_%s_%02d" % [mode, f])
			_mask(false)
		_place_camera(0.0)
		# Sole in movimento: 0,05 gradi a fotogramma, camera ferma, sola mappa.
		_set_mode("corta_mappa")
		_mask(true)
		_map.blend_frames = 8
		_map.rows_per_frame = 256
		var before := _map.updates_done
		for f in 40:
			var h: Vector2 = HOURS["tramonto"]
			_aim_sun(_to_sun(h.x - f * 0.05, h.y))
			await _frames(1)
			_save(await _grab(), "sole_%02d" % f)
		stats["aggiornamenti_in_40_fotogrammi"] = _map.updates_done - before
		# Controprova senza dissolvenza.
		_set_hour("tramonto")
		while not _map.is_settled():
			await _frames(1)
		_map.blend_frames = 1
		for f in 40:
			var h: Vector2 = HOURS["tramonto"]
			_aim_sun(_to_sun(h.x - f * 0.05, h.y))
			await _frames(1)
			_save(await _grab(), "secco_%02d" % f)
		_mask(false)
	FileAccess.open("res://out/numeri.json", FileAccess.WRITE).store_string(JSON.stringify(stats, "  "))
	get_tree().quit()
