# PROTOTYPE - NOT FOR PRODUCTION
extends Node3D
## Demo pond for LivingWater. Keys: R rain, Space or left click a stone in the water,
## C swaps to the current flat water. `-- --shoot` records the stills and the video.

const LivingWaterScript := preload("res://acqua/living_water.gd")
const LIVING := preload("res://acqua/shaders/spatial_env_living_water.gdshader")
const FLAT := preload("res://acqua/shaders/flat_water_current.gdshader")
const BED := preload("res://acqua/shaders/spatial_env_pond_bed.gdshader")
const OUT_DIR := "/mnt/project-files/atmosfera-viva/acqua/"
const FRAMES_DIR := "/tmp/living_water_frames/"
const RAIN_RATE := 420.0
const PREROLL_FRAMES := 150
const VIDEO_FRAMES := 180

var water: LivingWaterScript
var _clock := 0.0
var _camera: Camera3D
var _surface: MeshInstance3D
var _living: ShaderMaterial
var _flat: ShaderMaterial
var _boat: Node3D
var _swimmer: Node3D
var _wader: Node3D
var _rain: CPUParticles3D
var _paused := false
var _rng := RandomNumberGenerator.new()
var _noise := FastNoiseLite.new()
var _steps: Array[Dictionary] = []
var _step_timer := 0.0
var _jump_timer := 0.0
var _label: Label


func _ready() -> void:
	_rng.seed = 11
	_noise.seed = 5
	_noise.frequency = 0.16
	_build_environment()
	_build_ground()
	_build_rocks()
	_build_jetty()
	_build_reeds()
	water = LivingWaterScript.new()
	water.name = "LivingWater"
	add_child(water)
	_build_surface()
	_build_actors()
	# Colliders must reach the physics server before the bed is baked.
	await get_tree().physics_frame
	await get_tree().physics_frame
	var start := Time.get_ticks_msec()
	water.setup(water.bake_bed_from_physics())
	print("bed bake: %d ms" % (Time.get_ticks_msec() - start))
	water.register_material(_living)
	_flat.set_shader_parameter("ripple_count", 0)
	if "--shoot" in OS.get_cmdline_user_args():
		_shoot()


func _process(delta: float) -> void:
	if _paused:
		return
	_clock += delta
	_move_actors(_clock)
	_jumps(delta)
	_living.set_shader_parameter("water_time", _clock)
	_flat.set_shader_parameter("water_time", _clock)
	_update_step_rings(delta)


# A fish breaking the surface now and then.
func _jumps(delta: float) -> void:
	_jump_timer -= delta
	if _jump_timer <= 0.0:
		_jump_timer = 0.9
		var at := Vector3(_rng.randf_range(-5.5, 5.5), 0.0, _rng.randf_range(-3.8, 3.8))
		water.splash(at, 0.28, 0.09, 0.12)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_R:
			_set_rain(water.rain_rate <= 0.0)
		elif event.keycode == KEY_C:
			_set_flat(_surface.material_override == _living)
		elif event.keycode == KEY_SPACE:
			var at := Vector3(_rng.randf_range(-5, 5), 0, _rng.randf_range(-4, 4))
			water.splash(at, 0.35, 0.16, 0.6)
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		var from := _camera.project_ray_origin(event.position)
		var dir := _camera.project_ray_normal(event.position)
		if dir.y < -0.01:
			water.splash(from + dir * (-from.y / dir.y), 0.35, 0.16, 0.6)


# Height of the ground (negative under water): an irregular bowl with a sloping beach.
func ground_height(x: float, z: float) -> float:
	var wobble := _noise.get_noise_2d(x * 1.3, z * 1.3)
	var r := Vector2(x / 10.5, z / 7.6).length() + wobble * 0.16
	var depth := 1.7 * (1.0 - smoothstep(0.35, 1.0, r))
	var rise := smoothstep(1.0, 1.35, r) * 0.9 + maxf(r - 1.0, 0.0) * 0.5
	var bumps := _noise.get_noise_2d(x * 5.0, z * 5.0) * 0.07
	return rise - depth + bumps


func _set_rain(on: bool) -> void:
	water.rain_rate = RAIN_RATE if on else 0.0
	_rain.emitting = on
	_rain.visible = on


func _set_flat(on: bool) -> void:
	_surface.material_override = _flat if on else _living
	_label.text = "Acqua attuale (piatta)" if on else "LivingWater (simulata)"


func _build_environment() -> void:
	var sky_material := ProceduralSkyMaterial.new()
	sky_material.sky_top_color = Color(0.44, 0.60, 0.70)
	sky_material.sky_horizon_color = Color(0.86, 0.86, 0.78)
	sky_material.ground_horizon_color = Color(0.62, 0.66, 0.55)
	sky_material.ground_bottom_color = Color(0.24, 0.28, 0.20)
	var sky := Sky.new()
	sky.sky_material = sky_material
	var environment := Environment.new()
	environment.background_mode = Environment.BG_SKY
	environment.sky = sky
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	environment.ambient_light_energy = 0.75
	environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	environment.tonemap_white = 4.0
	var holder := WorldEnvironment.new()
	holder.environment = environment
	add_child(holder)
	var sun := DirectionalLight3D.new()
	sun.light_color = Color(1.0, 0.89, 0.70)
	sun.light_energy = 1.25
	sun.rotation_degrees = Vector3(-38, -38, 0)
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 45.0
	add_child(sun)
	_camera = Camera3D.new()
	_camera.fov = 46.0
	add_child(_camera)
	_camera.look_at_from_position(Vector3(0.0, 9.6, 11.6), Vector3(0.0, -0.6, 0.2))
	var layer := CanvasLayer.new()
	add_child(layer)
	_label = Label.new()
	_label.position = Vector2(22, 16)
	_label.add_theme_font_size_override("font_size", 26)
	_label.add_theme_color_override("font_outline_color", Color(0.08, 0.07, 0.05))
	_label.add_theme_constant_override("outline_size", 8)
	_label.text = "LivingWater (simulata)"
	layer.add_child(_label)


func _solid(mesh: Mesh, material: Material, collide: bool, at := Vector3.ZERO) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	instance.mesh = mesh
	instance.material_override = material
	instance.position = at
	add_child(instance)
	if collide:
		instance.create_trimesh_collision()
	return instance


func _paint(color: Color) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = 0.95
	material.metallic_specular = 0.15
	return material


func _build_ground() -> void:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var cells := 160
	var side := 40.0
	for z in cells + 1:
		for x in cells + 1:
			var px := -side * 0.5 + side * x / cells
			var pz := -side * 0.5 + side * z / cells
			tool.add_vertex(Vector3(px, ground_height(px, pz), pz))
	for z in cells:
		for x in cells:
			var i := z * (cells + 1) + x
			for index: int in [i, i + 1, i + cells + 1, i + 1, i + cells + 2, i + cells + 1]:
				tool.add_index(index)
	tool.generate_normals()
	var material := ShaderMaterial.new()
	material.shader = BED
	_solid(tool.commit(), material, true)


func _rock(at: Vector3, size: Vector3, tint: float) -> void:
	var sphere := SphereMesh.new()
	sphere.radial_segments = 11
	sphere.rings = 7
	var arrays := sphere.get_mesh_arrays()
	var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_smooth_group(-1)
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	for index in indices:
		var v := vertices[index]
		var bulge := 1.0 + _noise.get_noise_3dv(v * 14.0 + at) * 0.55
		tool.add_vertex(v * 2.0 * size * bulge)
	tool.generate_normals()
	var rock := _solid(tool.commit(), _paint(Color(0.48, 0.47, 0.42) * tint), true, at)
	rock.rotation.y = _rng.randf() * TAU


func _build_rocks() -> void:
	_rock(Vector3(1.7, -0.25, -1.3), Vector3(0.95, 0.85, 0.75), 1.0)
	_rock(Vector3(2.8, -0.2, -0.7), Vector3(0.4, 0.42, 0.45), 0.9)
	_rock(Vector3(-3.4, -0.2, -3.0), Vector3(0.7, 0.6, 0.6), 1.05)
	_rock(Vector3(7.6, -0.15, 2.9), Vector3(0.75, 0.55, 0.7), 0.95)
	_rock(Vector3(-0.9, -0.95, 2.4), Vector3(0.6, 0.45, 0.5), 1.1)
	for i in 34:
		var angle := _rng.randf() * TAU
		var at := Vector2(cos(angle) * 10.4, sin(angle) * 7.5) * _rng.randf_range(0.97, 1.14)
		var s := _rng.randf_range(0.16, 0.55)
		var y := ground_height(at.x, at.y) + s * 0.2
		_rock(Vector3(at.x, y, at.y), Vector3(s, s * 0.7, s), _rng.randf_range(0.85, 1.2))


func _cylinder(radius: float, height: float, sides: int = 10) -> CylinderMesh:
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius * 0.85
	mesh.bottom_radius = radius
	mesh.height = height
	mesh.radial_segments = sides
	return mesh


func _box(size: Vector3) -> BoxMesh:
	var mesh := BoxMesh.new()
	mesh.size = size
	return mesh


func _build_jetty() -> void:
	var wood := _paint(Color(0.50, 0.36, 0.22))
	var dark := _paint(Color(0.33, 0.24, 0.17))
	for i in 5:
		for side: float in [-0.6, 0.6]:
			var at := Vector3(-8.8 + i * 1.15, -0.55, 1.2 + side + i * 0.12)
			_solid(_cylinder(0.15, 2.2), dark, true, at)
	for i in 24:
		var plank := _solid(
			_box(Vector3(0.21, 0.07, 1.6)),
			wood,
			false,
			Vector3(-9.6 + i * 0.235, 0.56 + _rng.randf() * 0.025, 1.2 + i * 0.024)
		)
		plank.rotation.y = -0.1 + _rng.randf_range(-0.04, 0.04)
	for at: Vector2 in [Vector2(-1.8, -4.2), Vector2(-1.0, -4.5), Vector2(5.4, -3.2)]:
		_solid(_cylinder(0.17, 2.6), dark, true, Vector3(at.x, -0.45, at.y))


func _build_reeds() -> void:
	var green := _paint(Color(0.47, 0.52, 0.22))
	var head := _paint(Color(0.45, 0.27, 0.13))
	for cluster: Vector2 in [
		Vector2(-6.5, -5.0),
		Vector2(-4.8, -5.9),
		Vector2(7.0, -4.6),
		Vector2(9.0, -1.6),
		Vector2(-8.0, 4.8),
		Vector2(5.6, 6.2)
	]:
		for i in 38:
			var at := cluster + Vector2(_rng.randfn(0.0, 0.55), _rng.randfn(0.0, 0.35))
			var h := _rng.randf_range(0.7, 1.5)
			var y := maxf(ground_height(at.x, at.y), -0.35) + h * 0.5 - 0.05
			var reed := _solid(_cylinder(0.022, h, 4), green, false, Vector3(at.x, y, at.y))
			reed.rotation = Vector3(
				_rng.randf_range(-0.14, 0.14), 0.0, _rng.randf_range(-0.14, 0.14)
			)
			if i % 6 == 0:
				_solid(_cylinder(0.05, 0.22, 6), head, false, Vector3(at.x, y + h * 0.5, at.y))


func _build_surface() -> void:
	var plane := PlaneMesh.new()
	plane.size = Vector2(30.0, 24.0)
	plane.subdivide_width = 299
	plane.subdivide_depth = 239
	_living = ShaderMaterial.new()
	_living.shader = LIVING
	_flat = ShaderMaterial.new()
	_flat.shader = FLAT
	_flat.set_shader_parameter("wave_height", 0.3)
	_flat.set_shader_parameter("deep_color", Color("#4F6B66"))
	_flat.set_shader_parameter("shallow_color", Color("#8FAEA3"))
	_flat.set_shader_parameter("normal_a", _normal_noise(1))
	_flat.set_shader_parameter("normal_b", _normal_noise(2))
	_surface = _solid(plane, _living, false)
	_surface.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _normal_noise(seed_value: int) -> NoiseTexture2D:
	var noise := FastNoiseLite.new()
	noise.seed = seed_value
	noise.frequency = 0.02
	var texture := NoiseTexture2D.new()
	texture.noise = noise
	texture.seamless = true
	texture.as_normal_map = true
	texture.bump_strength = 4.0
	return texture


func _part(parent: Node3D, mesh: Mesh, color: Color, at: Vector3, turn := Vector3.ZERO) -> void:
	var instance := MeshInstance3D.new()
	instance.mesh = mesh
	instance.material_override = _paint(color)
	instance.position = at
	instance.rotation_degrees = turn
	parent.add_child(instance)


func _person(cloth: Color) -> Node3D:
	var person := Node3D.new()
	add_child(person)
	var torso := CapsuleMesh.new()
	torso.radius = 0.24
	torso.height = 0.95
	var head := SphereMesh.new()
	head.radius = 0.19
	head.height = 0.38
	_part(person, torso, cloth, Vector3(0, 0.12, 0))
	_part(person, head, Color(0.80, 0.56, 0.40), Vector3(0, 0.76, 0))
	_part(person, _cylinder(0.3, 0.14, 12), Color(0.30, 0.19, 0.12), Vector3(0, 0.93, 0))
	for side: float in [-1.0, 1.0]:
		var arm := _box(Vector3(0.11, 0.11, 0.62))
		_part(person, arm, cloth, Vector3(side * 0.3, 0.2, 0.18), Vector3(12, side * 22.0, 0))
	return person


func _build_boat() -> Node3D:
	var boat := Node3D.new()
	add_child(boat)
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_smooth_group(-1)
	# Cross sections from stern to bow (+z): half width and keel height.
	var sections: Array[Vector3] = [
		Vector3(0.42, -0.12, -1.3),
		Vector3(0.62, -0.22, -0.6),
		Vector3(0.64, -0.24, 0.3),
		Vector3(0.42, -0.18, 0.95),
		Vector3(0.02, 0.02, 1.55)
	]
	for i in sections.size() - 1:
		var a := sections[i]
		var b := sections[i + 1]
		for side: float in [-1.0, 1.0]:
			var rim_a := Vector3(side * a.x, 0.38, a.z)
			var rim_b := Vector3(side * b.x, 0.38, b.z)
			var keel_a := Vector3(side * a.x * 0.45, a.y, a.z)
			var keel_b := Vector3(side * b.x * 0.45, b.y, b.z)
			for v: Vector3 in [rim_a, rim_b, keel_b, rim_a, keel_b, keel_a]:
				tool.add_vertex(v)
			var mid_a := Vector3(0, a.y, a.z)
			var mid_b := Vector3(0, b.y, b.z)
			for v: Vector3 in [keel_a, keel_b, mid_b, keel_a, mid_b, mid_a]:
				tool.add_vertex(v)
	var first := sections[0]
	for v: Vector3 in [
		Vector3(-first.x, 0.38, first.z),
		Vector3(first.x, 0.38, first.z),
		Vector3(0, first.y, first.z)
	]:
		tool.add_vertex(v)
	tool.generate_normals()
	var hull := MeshInstance3D.new()
	hull.mesh = tool.commit()
	var wood := _paint(Color(0.55, 0.30, 0.17))
	wood.cull_mode = BaseMaterial3D.CULL_DISABLED
	hull.material_override = wood
	boat.add_child(hull)
	# A raised floor keeps the water surface from showing inside the hull.
	_part(boat, _box(Vector3(0.96, 0.04, 1.75)), Color(0.42, 0.24, 0.14), Vector3(0, 0.25, -0.25))
	_part(boat, _box(Vector3(0.5, 0.04, 0.6)), Color(0.42, 0.24, 0.14), Vector3(0, 0.25, 0.75))
	for z: float in [-0.7, 0.2]:
		_part(boat, _box(Vector3(1.15, 0.06, 0.2)), Color(0.72, 0.55, 0.32), Vector3(0, 0.34, z))
	_part(boat, _box(Vector3(0.4, 0.42, 0.28)), Color(0.66, 0.20, 0.14), Vector3(0, 0.42, -0.7))
	var head := SphereMesh.new()
	head.radius = 0.17
	head.height = 0.34
	_part(boat, head, Color(0.80, 0.56, 0.40), Vector3(0, 0.82, -0.7))
	for side: float in [-1.0, 1.0]:
		var oar := _box(Vector3(1.5, 0.04, 0.09))
		_part(
			boat,
			oar,
			Color(0.72, 0.55, 0.32),
			Vector3(side * 0.95, 0.2, -0.2),
			Vector3(0, 0, side * -16.0)
		)
	return boat


func _build_actors() -> void:
	_boat = _build_boat()
	_swimmer = _person(Color(0.70, 0.22, 0.14))
	_wader = _person(Color(0.82, 0.62, 0.22))
	_move_actors(0.0)
	water.add_body(_boat, 0.65, 0.12, 0.95, 0.05)
	water.add_body(_swimmer, 0.45, 0.13, 0.12, 0.14)
	water.add_body(_wader, 0.34, 0.11, 0.0, 0.12)
	var leaf_mesh := _cylinder(0.17, 0.012, 9)
	for i in 26:
		var leaf := Node3D.new()
		add_child(leaf)
		var colour := Color(0.36, 0.48, 0.18) if i % 4 else Color(0.82, 0.55, 0.16)
		_part(leaf, leaf_mesh, colour, Vector3.ZERO)
		leaf.scale = Vector3.ONE * _rng.randf_range(0.55, 1.15)
		leaf.position = Vector3(_rng.randf_range(-6.5, 6.5), 0.01, _rng.randf_range(-4.5, 4.8))
		water.add_floater(leaf)
	_rain = CPUParticles3D.new()
	_rain.amount = 900
	_rain.lifetime = 0.7
	_rain.preprocess = 0.7
	_rain.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	_rain.emission_box_extents = Vector3(12, 0.1, 9)
	_rain.direction = Vector3(0.1, -1, 0.05)
	_rain.spread = 1.0
	_rain.initial_velocity_min = 10.0
	_rain.initial_velocity_max = 12.0
	_rain.position = Vector3(0, 7, 0)
	var streak := _box(Vector3(0.012, 0.42, 0.012))
	var pale := _paint(Color(0.86, 0.91, 0.93, 0.5))
	pale.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	pale.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	streak.material = pale
	_rain.mesh = streak
	_rain.emitting = false
	_rain.visible = false
	add_child(_rain)


func _place(node: Node3D, at: Vector3, ahead: Vector3) -> void:
	node.position = at
	node.rotation.y = atan2(ahead.x - at.x, ahead.z - at.z)


func _boat_at(t: float) -> Vector3:
	var a := t * 0.46 - 1.2
	return Vector3(2.6 + cos(a) * 4.0, 0.0, 0.3 + sin(a) * 3.4)


func _swim_at(t: float) -> Vector3:
	var a := t * 0.42 + 2.2
	return Vector3(-3.1 + cos(a) * 2.5, -0.28 + sin(t * 5.0) * 0.035, -0.2 + sin(a * 2.0) * 1.5)


func _wade_at(t: float) -> Vector3:
	var x := -3.4 + sin(t * 0.22) * 3.6
	var z := 4.9 + sin(t * 0.41) * 0.5
	return Vector3(x, maxf(ground_height(x, z), -0.7) + 0.5 + absf(sin(t * 4.5)) * 0.04, z)


func _move_actors(t: float) -> void:
	_place(_boat, _boat_at(t) + Vector3(0, sin(t * 1.7) * 0.025, 0), _boat_at(t + 0.1))
	_place(_swimmer, _swim_at(t), _swim_at(t + 0.1))
	_place(_wader, _wade_at(t), _wade_at(t + 0.1))


# The rings the game draws today, so the comparison is fair.
func _update_step_rings(delta: float) -> void:
	_step_timer -= delta
	if _step_timer <= 0.0:
		_step_timer = 0.45
		for node: Node3D in [_swimmer, _wader]:
			_steps.push_front({"at": Vector2(node.position.x, node.position.z), "born": _clock})
		_steps.resize(mini(_steps.size(), 12))
	var rings: Array[Vector4] = []
	for ring in _steps:
		var at: Vector2 = ring["at"]
		rings.append(Vector4(at.x, at.y, _clock - float(ring["born"]), 1.0))
	_flat.set_shader_parameter("ripples", rings)
	_flat.set_shader_parameter("ripple_count", rings.size())


func _frames(count: int) -> void:
	for i in count:
		await get_tree().process_frame


func _grab(path: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(path)


func _shoot() -> void:
	DirAccess.make_dir_recursive_absolute(OUT_DIR)
	DirAccess.make_dir_recursive_absolute(FRAMES_DIR)
	var args := OS.get_cmdline_user_args()
	var quick := "--quick" in args
	var viewport := get_viewport()
	var rid := viewport.get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(rid, true)
	# Warm up the simulation without paying for the 3D view.
	viewport.disable_3d = true
	await _frames(PREROLL_FRAMES)
	viewport.disable_3d = false
	var total := 1 if quick else VIDEO_FRAMES
	var sim_ms: Array[float] = []
	var frame_ms: Array[float] = []
	_label.visible = false
	for i in total:
		await get_tree().process_frame
		await _grab(FRAMES_DIR + "f%04d.png" % i)
		sim_ms.append(water.gpu_ms)
		frame_ms.append(RenderingServer.viewport_get_measured_render_time_gpu(rid))
		if quick:
			var raw := water.debug_read_surface()
			var side := water.resolution
			Image.create_from_data(side, side, false, Image.FORMAT_RGBAH, raw).save_exr(
				"/tmp/surface.exr"
			)
		if i == 0 or i == 90:
			get_viewport().get_texture().get_image().save_png(OUT_DIR + "living_%03d.png" % i)
	sim_ms.sort()
	frame_ms.sort()
	print(
		(
			"llvmpipe median: compute %.2f ms, viewport %.2f ms, dispatches last frame %d"
			% [sim_ms[total / 2], frame_ms[total / 2], water.dispatch_count]
		)
	)
	# Side by side: freeze the world and swap only the water material.
	_paused = true
	water.process_mode = Node.PROCESS_MODE_DISABLED
	_label.visible = true
	_set_flat(true)
	await _frames(3)
	await _grab(OUT_DIR + "compare_current.png")
	_set_flat(false)
	await _frames(3)
	await _grab(OUT_DIR + "compare_living.png")
	# Close view of wakes, foam and caustics.
	_label.visible = false
	var home := _camera.global_transform
	var focus_point := _boat.global_position.lerp(Vector3(1.7, 0, -1.0), 0.4)
	_camera.look_at_from_position(focus_point + Vector3(0.5, 4.2, 5.0), focus_point)
	await _frames(3)
	await _grab(OUT_DIR + "close_wake.png")
	_camera.global_transform = home
	_paused = false
	water.process_mode = Node.PROCESS_MODE_INHERIT
	_set_rain(true)
	viewport.disable_3d = true
	await _frames(45)
	viewport.disable_3d = false
	await _frames(4)
	await _grab(OUT_DIR + "rain.png")
	get_tree().quit()
