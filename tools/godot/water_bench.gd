## A small shore for judging the water shaders in seconds: a flat beach, posts, a hut, a boulder and
## the paint of one land. Usage: ... water_bench.tscn -- <out_dir> [shader dir label]
extends Node3D

const LOOKS := {
	"narrows": ["lake", "res://src/levels/narrows/narrows_world.gd", "SEA_LOOK"],
	"floe": ["lake", "res://src/levels/floe/floe_world.gd", "SEA_LOOK"],
	"scrivenhold": ["ford", "res://src/levels/scrivenhold/scrivenhold_world.gd", "CANAL_LOOK"],
	"eight_vales": ["ford", "res://src/levels/eight_vales/eight_vales_world.gd", "POOL_LOOK"],
}


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	DirAccess.make_dir_recursive_absolute(args[0])
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_SKY
	env.environment.sky = Sky.new()
	env.environment.sky.sky_material = ProceduralSkyMaterial.new()
	env.environment.tonemap_mode = Environment.TONE_MAPPER_AGX
	add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-28.0, 160.0, 0.0)
	sun.shadow_enabled = true
	sun.light_energy = 1.3
	add_child(sun)
	var toward := sun.global_basis.z
	RenderingServer.global_shader_parameter_set(
		&"sun_glint", Vector4(toward.x, toward.y, toward.z, 0.9)
	)
	RenderingServer.global_shader_parameter_set(&"wind_field", Vector4(0.8, 0.6, 1.0, 0.0))
	_ground()
	_box(Vector3(5.0, 4.0, 4.0), Vector3(-7.0, 1.6, -14.0), Color(0.55, 0.3, 0.18))
	_box(Vector3(6.0, 0.4, 5.0), Vector3(-7.0, 3.8, -14.0), Color(0.75, 0.62, 0.3))
	for i in 6:
		_box(Vector3(0.2, 3.0, 0.2), Vector3(-3.0 + i * 1.6, 0.0, -9.0), Color(0.3, 0.2, 0.13))
	_box(Vector3(1.4, 1.0, 1.1), Vector3(2.2, -0.1, -2.6), Color(0.5, 0.5, 0.48))
	# A net hung between two posts: what breaks a mirror into dots.
	for i in 9:
		_box(Vector3(1.6, 0.02, 0.02), Vector3(-0.6, 0.5 + i * 0.12, -9.0), Color(0.5, 0.4, 0.26))
		_box(Vector3(0.02, 1.0, 0.02), Vector3(-1.3 + i * 0.18, 0.98, -9.0), Color(0.5, 0.4, 0.26))
	var water := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(200.0, 200.0)
	plane.subdivide_depth = 120
	plane.subdivide_width = 120
	water.mesh = plane
	add_child(water)
	# As the lands draw it, but for their 2x: the software renderer of the cloud has only 4x.
	get_viewport().msaa_3d = Viewport.MSAA_4X
	var eye := Camera3D.new()
	eye.fov = 60.0
	add_child(eye)
	var names := ["stillmere"]
	names.append_array(LOOKS.keys())
	# A second argument, "stillmere,narrows", draws only those looks: a quick check of one change.
	var wanted := args[1].split(",") if args.size() > 1 else PackedStringArray()
	if not wanted.is_empty():
		names = names.filter(func(look: String) -> bool: return look in wanted)
	for look: String in names:
		var kind := "lake"
		var values := {}
		if look != "stillmere":
			kind = LOOKS[look][0]
			values = load(LOOKS[look][1]).get_script_constant_map()[LOOKS[look][2]]
		var paint := StorybookAtmosphere.make_water_material(kind)
		if look == "stillmere":
			for key: String in StillmereWorld.LAKE_LOOK:
				paint.set_shader_parameter(key, StillmereWorld.LAKE_LOOK[key])
		for key: String in values:
			paint.set_shader_parameter(key, values[key])
		water.material_override = paint
		if look == "stillmere":
			water.mesh = WaterMotion.graded_grid(900.0, 160)
			paint.set_shader_parameter("wave_height", 1.0)
		else:
			water.mesh = plane
		await _shot(
			eye, "%s/%s_low.jpg" % [args[0], look], Vector3(3.0, 1.7, 2.0), Vector3(-3.0, 0.0, -7.0)
		)
		await _shot(
			eye,
			"%s/%s_sun.jpg" % [args[0], look],
			Vector3(3.0, 1.9, -6.0),
			Vector3(6.2, 0.3, -15.0)
		)
		# From the height of a quay, down on a wall and a hull close by.
		await _shot(
			eye,
			"%s/%s_quay.jpg" % [args[0], look],
			Vector3(1.0, 3.3, -5.0),
			Vector3(-3.0, 0.2, -11.5)
		)
	if wanted.is_empty() or "falls" in wanted:
		water.material_override = StorybookAtmosphere.make_water_material("lake")
		for key: String in StillmereWorld.LAKE_LOOK:
			water.material_override.set_shader_parameter(key, StillmereWorld.LAKE_LOOK[key])
		await _falls(eye, args[0])
	if wanted.is_empty() or "splash" in wanted:
		water.material_override = StorybookAtmosphere.make_water_material("lake")
		for key: String in StillmereWorld.LAKE_LOOK:
			water.material_override.set_shader_parameter(key, StillmereWorld.LAKE_LOOK[key])
		await _splashes(eye, args[0])
	if wanted.is_empty() or "brooks" in wanted:
		await _brooks(eye, args[0])
	OS.kill(OS.get_process_id())


func _shot(eye: Camera3D, path: String, from: Vector3, at: Vector3) -> void:
	eye.look_at_from_position(from, at)
	for i in 6:
		# The page of the first launch would stop the game and cover it.
		get_tree().paused = false
		for layer: CanvasLayer in get_tree().root.find_children("*", "CanvasLayer", true, false):
			layer.visible = false
		await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg(path, 0.92)


## Flat mud that dips under the water, one metre in twenty, with bumps, then falls away.
func _ground() -> void:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var side := 240
	for j in side + 1:
		for i in side + 1:
			var x := (float(i) / side - 0.5) * 50.0
			var z := (float(j) / side - 0.5) * 50.0
			var y := _height(x, z)
			if x < 0.0 and z < 5.0:
				y = _bank(x, z)
			var pebble := (
				0.75
				+ (
					0.35
					* fposmod(sin(floorf(x * 3.0) * 12.9 + floorf(z * 3.0) * 78.2) * 43758.5, 1.0)
				)
			)
			tool.set_color(Color(0.62, 0.5, 0.33) * pebble)
			tool.add_vertex(Vector3(x, y, z))
	for j in side:
		for i in side:
			var a := j * (side + 1) + i
			for k: int in [a, a + 1, a + side + 1, a + 1, a + side + 2, a + side + 1]:
				tool.add_index(k)
	tool.generate_normals()
	var paint := StandardMaterial3D.new()
	paint.vertex_color_use_as_albedo = true
	paint.vertex_color_is_srgb = true
	var node := MeshInstance3D.new()
	node.mesh = tool.commit()
	node.material_override = paint
	add_child(node)


## The same mud with a steep bank, on triangles one metre wide like the ground of the game.
func _bank(x: float, z: float) -> float:
	var at := Vector2(floorf(x), floorf(z))
	var part := Vector2(x, z) - at
	var drop := func(p: Vector2) -> float:
		return _height(p.x, p.y) - 0.45 * smoothstep(1.0, 3.0, -p.y + sin(p.x * 1.7) * 1.2)
	if part.x + part.y < 1.0:
		var corner: float = drop.call(at)
		return (
			corner
			+ part.x * (drop.call(at + Vector2.RIGHT) - corner)
			+ part.y * (drop.call(at + Vector2.DOWN) - corner)
		)
	var far: float = drop.call(at + Vector2.ONE)
	return (
		far
		+ (1.0 - part.x) * (drop.call(at + Vector2.DOWN) - far)
		+ (1.0 - part.y) * (drop.call(at + Vector2.RIGHT) - far)
	)


func _height(x: float, z: float) -> float:
	var y := z * 0.05 + 0.05 * sin(x * 1.1) * cos(z * 0.9) + 0.02 * sin(x * 4.0 + z * 3.0)
	if z < -5.0:
		y += (z + 5.0) * 0.18
	# The groove of the brook, with a step half way down.
	if z > 5.0:
		y += 0.5 * smoothstep(14.0, 14.8, z)
		y -= 0.42 * (1.0 - smoothstep(0.3, 1.5, absf(x - 0.8 * sin(z * 0.5))))
	return y


## The foot of the waterfalls: the wide one of the forest and the spout of a lock.
func _falls(eye: Camera3D, out: String) -> void:
	var lock: Dictionary = (
		load("res://src/levels/scrivenhold/scrivenhold_world.gd").get_script_constant_map()
	)
	_box(Vector3(9.0, 3.4, 1.5), Vector3(4.0, 1.4, -13.2), Color(0.36, 0.35, 0.34))
	for spec: Array in [[2.4, 3.1, 3.2, {}], [6.8, 3.1, 1.2, lock["LOCK_LOOK"]]]:
		var fall := Waterfall.new()
		fall.setup(spec[2], spec[1], 0.0, false, spec[3])
		fall.position = Vector3(spec[0], spec[1], -12.4)
		add_child(fall)
	await _shot(eye, out + "/falls_low.jpg", Vector3(3.6, 1.7, -4.5), Vector3(4.0, 0.6, -11.0))
	await _shot(eye, out + "/falls_quay.jpg", Vector3(3.6, 3.4, -6.5), Vector3(3.6, 0.0, -10.5))
	for i in 12:
		await RenderingServer.frame_post_draw
	await _shot(eye, out + "/falls_sun.jpg", Vector3(3.6, 3.4, -6.5), Vector3(3.6, 0.0, -10.5))


## The same groove with the water of every brook of the game.
func _brooks(eye: Camera3D, out: String) -> void:
	var cedar: Dictionary = (
		load("res://src/levels/cedar_deep/cedar_deep_world.gd").get_script_constant_map()
	)
	var vales: Dictionary = (
		load("res://src/levels/eight_vales/eight_vales_world.gd").get_script_constant_map()
	)
	var plains: Dictionary = (
		load("res://src/levels/hollow_plains/hollow_plains_world.gd").get_script_constant_map()
	)
	var looks := {
		"river": cedar["RIVER_LOOK"],
		"rill": cedar["RILL_LOOK"],
		"vales": vales["STREAM_LOOK"],
		"plains": plains["BROOK_LOOK"].merged({"flow": "hill_brook"}),
	}
	var points := []
	for i in 11:
		var z := 24.0 - i * 1.9
		points.append([0.8 * sin(z * 0.5), z])
	for i in 9:
		var z := 9.0 + i * 1.3
		_box(
			Vector3(0.35, 0.3, 0.4),
			Vector3(
				0.8 * sin(z * 0.5) + 0.5 * sin(i * 2.4), _height(0.8 * sin(z * 0.5), z) + 0.13, z
			),
			Color(0.45, 0.44, 0.42)
		)
	for look: String in looks:
		var brook := Brook.new()
		brook.setup(points, 2.4, _height, looks[look])
		add_child(brook)
		await _shot(
			eye, "%s/%s_low.jpg" % [out, look], Vector3(1.6, 2.5, 7.0), Vector3(0.0, 0.5, 13.0)
		)
		await _shot(
			eye, "%s/%s_sun.jpg" % [out, look], Vector3(-1.2, 2.9, 18.6), Vector3(0.4, 0.4, 12.5)
		)
		brook.free()


func _box(size: Vector3, at: Vector3, color: Color) -> void:
	var node := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	node.mesh = mesh
	node.position = at
	node.material_override = StandardMaterial3D.new()
	node.material_override.albedo_color = color
	add_child(node)


## A running step and a fall from high up, side by side, a few frames after they broke the water.
func _splashes(eye: Camera3D, out: String) -> void:
	var from := Vector3(0.2, 1.5, 0.4)
	for after: int in [3, 8, 13]:
		# Also clears the first page of the game away.
		await _shot(eye, "%s/splash_00.jpg" % out, from, Vector3(0.2, 0.5, -4.0))
		var step := WaterSplash.spawn(self, Vector3(-1.0, 0.0, -4.0), Vector3(4.0, 0.0, 0.0), 0.2)
		var fall := WaterSplash.spawn(self, Vector3(1.2, 0.0, -4.0), Vector3.ZERO, 1.0)
		for i in after:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("%s/splash_%02d.jpg" % [out, after], 0.92)
		step.queue_free()
		fall.queue_free()
