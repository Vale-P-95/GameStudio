# PROTOTYPE - NOT FOR PRODUCTION
## Demo land for the weather field. Keys: T time-lapse, F force a storm, C clear sky,
## R release, L lightning, arrows look around.
## With `-- --shots` it saves the three screenshots, with `-- --video` the time-lapse frames.
extends Node3D

const Field := preload("res://meteo/weather_field.gd")
const SKY := preload("res://meteo/living_sky.gdshader")
const OUT := "/mnt/project-files/atmosfera-viva/meteo/"
const SUN := Vector3(-0.86, 0.36, 0.36)

var field: Field
var camera := Camera3D.new()
var _sun := DirectionalLight3D.new()
var _label := Label.new()
var _land_noise := FastNoiseLite.new()
var _environment := Environment.new()
var _random := RandomNumberGenerator.new()


func _ready() -> void:
	_random.seed = 3
	_land_noise.seed = 4
	_land_noise.frequency = 0.0022
	_land_noise.fractal_octaves = 4
	_build_light()
	_build_land()
	_build_props()
	camera.far = 9000.0
	camera.fov = 72.0
	add_child(camera)
	_look(-90.0, 9.0)
	field = Field.new()
	field.humidity = 0.5
	add_child(field)
	field.set_sun(SUN)
	var layer := CanvasLayer.new()
	layer.add_child(_label)
	_label.position = Vector2(12, 8)
	add_child(layer)
	var args := OS.get_cmdline_user_args()
	if "--shots" in args:
		_shots()
	elif "--video" in args:
		_video()


func _process(_delta: float) -> void:
	var eye := camera.global_position
	_label.visible = field.auto_run
	_label.text = (
		(
			"rain %.2f  cloud %.2f  wet %.2f  puddle %.2f  x%d\n"
			+ "T time-lapse  F storm  C clear  R free  L bolt"
		)
		% [
			field.rain_at(eye),
			field.cloud_at(eye),
			field.wetness_at(eye),
			field.puddle_at(eye),
			int(field.time_scale)
		]
	)
	# The sun light weakens under cloud; the painted shadows do the local work.
	_sun.light_energy = lerpf(1.45, 0.75, smoothstep(0.1, 0.8, field.local_cover))


func _unhandled_input(event: InputEvent) -> void:
	var key := event as InputEventKey
	if key == null or not key.pressed:
		return
	var eye := camera.global_position
	var here := Vector2(eye.x, eye.z)
	match key.keycode:
		KEY_T:
			field.time_scale = 20.0 if field.time_scale < 2.0 else 1.0
		KEY_F:
			field.force_storm(here - field.wind.normalized() * 1100.0, 650.0, 220.0)
		KEY_C:
			field.clear_sky(90.0)
		KEY_R:
			field.release()
		KEY_L:
			field.strike(here - field.wind.normalized() * 500.0)
		KEY_LEFT:
			camera.rotate_y(0.15)
		KEY_RIGHT:
			camera.rotate_y(-0.15)


## Looks toward a compass bearing (0 = -Z, 90 = +X) with a pitch in degrees.
func _look(bearing: float, pitch: float) -> void:
	camera.position = Vector3(0.0, _height(0.0, 0.0) + 6.0, 0.0)
	camera.rotation_degrees = Vector3(pitch, -bearing, 0.0)


## Runs the weather in slices, letting the CPU copy of the map arrive.
func _run(seconds: float) -> void:
	while seconds > 0.0:
		field.advance(minf(seconds, 20.0))
		seconds -= 20.0
		await get_tree().process_frame


func _frames(count: int) -> void:
	for i in count:
		await RenderingServer.frame_post_draw


func _save(file: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(OUT + file)
	print("saved ", file)


func _stats(tag: String) -> void:
	var eye := camera.global_position
	print(
		(
			"%s t=%.0f rain=%.2f cloud=%.2f wet=%.2f puddle=%.2f dispatches=%d rec=%.2fms"
			% [
				tag,
				field.sim_time,
				field.rain_at(eye),
				field.cloud_at(eye),
				field.wetness_at(eye),
				field.puddle_at(eye),
				field.dispatch_count,
				field.last_record_ms
			]
		)
	)


## The scripted afternoon: a storm comes from the west, passes, leaves east.
func _start_scenario() -> void:
	field.auto_run = false
	field.restart()
	field.force_storm(Vector2(-1800.0, -60.0), 660.0, 280.0)


func _shots() -> void:
	_start_scenario()
	await _run(30.0)
	_look(-86.0, 12.0)
	await _frames(12)
	_stats("approach")
	await _save("01_shower_approaching.png")
	# Lightning only where the map says there is a storm cell.
	var cell := field.find_storm()
	if cell.is_finite():
		field.strike(cell)
	await _frames(1)
	await _save("01b_lightning.png")
	await _run(92.0)
	_look(-80.0, 6.0)
	await get_tree().create_timer(2.5).timeout
	_stats("under")
	await _save("02_under_the_rain.png")
	await _run(95.0)
	_look(70.0, 9.0)
	await get_tree().create_timer(1.5).timeout
	_stats("after")
	await _save("03_after_rain_rainbow.png")
	_look(66.0, -9.0)
	await _frames(6)
	await _save("04_puddles.png")
	await _benchmark()
	get_tree().quit()


## Relative GPU times on the software renderer: useful only to compare passes.
func _benchmark() -> void:
	_look(-90.0, 8.0)
	var viewport := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(viewport, true)
	var composite: MeshInstance3D = field.composite
	for mode: String in ["full", "no screen pass", "no screen pass, flat sky", "full"]:
		composite.visible = mode == "full"
		var flat := mode.ends_with("flat sky")
		_environment.background_mode = Environment.BG_COLOR if flat else Environment.BG_SKY
		await _frames(4)
		var total := 0.0
		for i in 8:
			await RenderingServer.frame_post_draw
			total += RenderingServer.viewport_get_measured_render_time_gpu(viewport)
		print("llvmpipe gpu ms, ", mode, ": ", total / 8.0)


func _video() -> void:
	_start_scenario()
	await _run(12.0)
	const COUNT := 192
	const DT := 1.3
	DirAccess.make_dir_recursive_absolute("/tmp/meteo_frames")
	for i in COUNT:
		field.advance(DT)
		# The view turns from the coming storm to the bow it leaves behind.
		var turn := smoothstep(104.0, 146.0, float(i))
		_look(lerpf(-84.0, 76.0, turn), 10.0)
		if i in [50, 72]:
			var cell := field.find_storm()
			if cell.is_finite():
				field.strike(cell)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("/tmp/meteo_frames/f%03d.png" % i)
		if i % 24 == 0:
			_stats("frame %d" % i)
	get_tree().quit()


func _build_light() -> void:
	_sun.light_color = Color(1.0, 0.86, 0.64)
	_sun.light_energy = 1.45
	_sun.shadow_enabled = true
	_sun.directional_shadow_max_distance = 300.0
	add_child(_sun)
	_sun.basis = Basis.looking_at(-SUN.normalized(), Vector3.UP)
	_sun.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	var sky := Sky.new()
	var material := ShaderMaterial.new()
	material.shader = SKY
	sky.sky_material = material
	sky.radiance_size = Sky.RADIANCE_SIZE_64
	_environment.background_mode = Environment.BG_SKY
	_environment.sky = sky
	_environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_environment.ambient_light_color = Color(0.62, 0.7, 0.82)
	_environment.ambient_light_energy = 0.75
	_environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_environment.tonemap_white = 4.0
	_environment.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	_environment.fog_enabled = true
	_environment.fog_light_color = Color(0.76, 0.76, 0.72)
	_environment.fog_density = 0.00028
	_environment.fog_sky_affect = 0.0
	var world := WorldEnvironment.new()
	world.environment = _environment
	add_child(world)


## Gentle meadow near the camera, hills farther out, a lower valley to east and west.
func _height(x: float, z: float) -> float:
	var away := smoothstep(70.0, 520.0, Vector2(x, z * 1.8).length())
	var hills := (_land_noise.get_noise_2d(x, z) + 0.35) * 120.0
	var sides := smoothstep(100.0, 600.0, absf(z)) * 45.0
	return maxf(hills, -2.0) * away + sides


func _build_land() -> void:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var count := 220
	var tint := FastNoiseLite.new()
	tint.seed = 9
	tint.frequency = 0.012
	for iz in count + 1:
		for ix in count + 1:
			# Denser near the middle.
			var u := ix * 2.0 / count - 1.0
			var v := iz * 2.0 / count - 1.0
			var x := signf(u) * pow(absf(u), 1.7) * 3200.0
			var z := signf(v) * pow(absf(v), 1.7) * 3200.0
			var y := _height(x, z)
			var n := tint.get_noise_2d(x, z) * 1.6
			var fine := tint.get_noise_2d(x * 9.0, z * 9.0)
			var colour := Color("6f8f45").lerp(Color("b4a455"), clampf(n, 0.0, 1.0))
			colour = colour.lerp(Color("4c7446"), clampf(-n, 0.0, 1.0))
			colour = colour.lightened(clampf(fine * 0.3, 0.0, 0.2)).darkened(
				clampf(-fine * 0.3, 0.0, 0.2)
			)
			# An ochre track running east-west past the camera.
			var track := absf(z - 6.0 - sin(x * 0.021) * 14.0)
			colour = colour.lerp(Color("b08a5c"), smoothstep(6.0, 2.5, track))
			tool.set_color(colour)
			tool.add_vertex(Vector3(x, y, z))
	var row := count + 1
	for iz in count:
		for ix in count:
			var a := iz * row + ix
			for index: int in [a, a + 1, a + row, a + 1, a + row + 1, a + row]:
				tool.add_index(index)
	tool.generate_normals()
	var land := MeshInstance3D.new()
	land.mesh = tool.commit()
	land.material_override = _paint(Color.WHITE, true)
	add_child(land)


func _paint(colour: Color, vertex_colour := false) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = colour
	material.vertex_color_use_as_albedo = vertex_colour
	material.vertex_color_is_srgb = vertex_colour
	material.roughness = 1.0
	material.metallic_specular = 0.1
	return material


func _place(mesh: Mesh, at: Vector3, colour: Color, turn := 0.0) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	instance.mesh = mesh
	instance.position = at
	instance.rotation.y = turn
	instance.material_override = _paint(colour)
	add_child(instance)
	return instance


func _house(x: float, z: float, turn: float) -> void:
	var y := _height(x, z)
	var body := BoxMesh.new()
	body.size = Vector3(7, 4, 5)
	_place(body, Vector3(x, y + 2.0, z), Color("d9c7a0"), turn)
	var roof := PrismMesh.new()
	roof.size = Vector3(8, 3, 6)
	_place(roof, Vector3(x, y + 5.5, z), Color("a65a3c"), turn)


func _build_props() -> void:
	for spot: Vector3 in [
		Vector3(-62, -26, 0.4),
		Vector3(-84, 34, -0.3),
		Vector3(-130, -52, 1.2),
		Vector3(66, -30, 0.2),
		Vector3(105, 24, -0.8),
		Vector3(160, -60, 0.6)
	]:
		_house(spot.x, spot.y, spot.z)
	var rock := SphereMesh.new()
	rock.radial_segments = 7
	rock.rings = 4
	for i in 70:
		var x := _random.randf_range(-160.0, 160.0)
		var z := _random.randf_range(-110.0, 110.0)
		if Vector2(x, z).length() < 12.0 or absf(z - 6.0 - sin(x * 0.021) * 14.0) < 6.0:
			continue
		var stone := _place(
			rock, Vector3(x, _height(x, z), z), Color("8b8a85"), _random.randf() * TAU
		)
		var size := _random.randf_range(0.4, 2.2)
		stone.scale = Vector3(size, size * 0.6, size * 1.3)
	var crown := CylinderMesh.new()
	crown.top_radius = 0.0
	crown.bottom_radius = 3.0
	crown.height = 9.0
	crown.radial_segments = 8
	var forest := MultiMesh.new()
	forest.transform_format = MultiMesh.TRANSFORM_3D
	forest.mesh = crown
	forest.instance_count = 2600
	for i in forest.instance_count:
		var x := _random.randf_range(-900.0, 900.0)
		var z := _random.randf_range(-700.0, 700.0)
		if absf(z) < 45.0 and absf(x) < 250.0:
			z += 90.0 * signf(z)
		var size := _random.randf_range(0.7, 1.4)
		var basis := Basis.from_scale(Vector3(size, size, size))
		forest.set_instance_transform(
			i, Transform3D(basis, Vector3(x, _height(x, z) + 4.0 * size, z))
		)
	var trees := MultiMeshInstance3D.new()
	trees.multimesh = forest
	trees.material_override = _paint(Color("3f6a45"))
	add_child(trees)
