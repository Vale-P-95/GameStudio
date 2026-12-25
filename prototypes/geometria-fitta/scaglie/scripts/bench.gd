# PROTOTYPE - NOT FOR PRODUCTION
## Test bench. Arguments after `--`:
##   task=look|dolly|motion|counts|verify|shadow|show   out=<folder>
##   host=tail|roof|feather|tarantasio|tetto   frames=<of the dolly>   data=<folder of the real hosts>
## The last two are assets of the game, copied in the data folder (see README).
## `show` (the default) flies around the tail and the roof on a real card: keys 1 technique,
## 2 everything (reference), 3 plain switch, 4 only the relief map, 5 mesh levels in colour.
extends Node3D

const DEFAULT_OUT := "/home/user/tools/data/scaglie2"
const LOOK_DISTANCES: Array[float] = [0.7, 2.2, 5.0]
const JOINT_LOOK := Vector3(-0.05, 0.08, 0.22)
const JOINT_EYE := Vector3(-0.15, 0.75, 0.95)
const MOTION_STEP := 0.45
## Far and near end of the dolly and frames, by host.
const DOLLY: Dictionary[String, Vector2] = {
	"tail": Vector2(9.0, 1.3), "roof": Vector2(16.0, 1.3), "feather": Vector2(9.0, 1.3),
	"tarantasio": Vector2(18.0, 2.0), "tetto": Vector2(22.0, 2.5),
}
## Name: eye, target. The snout of the Tarantasio looks at +Z.
const VIEWS: Dictionary[String, Dictionary] = {
	"tarantasio": {
		"vicino": [Vector3(2.3, 2.0, 1.4), Vector3(0.9, 1.7, 0.6)],
		"fianco": [Vector3(5.2, 1.7, 1.6), Vector3(0.9, 1.5, 0.6)],
		"dorso": [Vector3(2.2, 4.0, -1.6), Vector3(0.0, 2.2, 1.0)],
		"collo": [Vector3(4.4, 3.2, 6.4), Vector3(0.6, 2.4, 4.0)],
		"radente": [Vector3(2.0, 2.1, 3.9), Vector3(1.0, 1.7, 0.4)],
		"ombra": [Vector3(5.2, 1.7, 1.6), Vector3(0.9, 1.5, 0.6)],
		"intero": [Vector3(11.5, 4.2, 8.0), Vector3(0.0, 1.2, 0.0)],
	},
	"tetto": {
		"gronda": [Vector3(1.6, 2.7, 4.4), Vector3(0.6, 2.6, 1.9)],
		"falda": [Vector3(2.6, 4.7, 3.6), Vector3(0.3, 3.2, 1.4)],
		"strada": [Vector3(3.6, 1.6, 7.0), Vector3(0.2, 2.9, 1.0)],
		"intera": [Vector3(6.5, 4.6, 9.0), Vector3(0.0, 2.0, 0.0)],
	},
}
## Clip, moment (0..1), bone to look at, eye from there.
const MOMENTS: Array[Array] = [
	["Walk", 0.3, "hind_lower.L", Vector3(2.4, 0.9, 1.0)],
	["Walk", 0.8, "front_lower.L", Vector3(2.2, 0.9, 1.4)],
	["t_tail_sweep", 0.45, "tail_03", Vector3(2.0, 1.8, -1.6)],
	["t_tail_sweep", 0.45, "tail_01", Vector3(-2.4, 1.6, -1.2)],
	["Roar", 0.5, "neck_01", Vector3(2.8, 1.2, 1.4)],
]
const SUN := Vector3(-38, 52, 0)
const SUN_BEHIND := Vector3(-14, 230, 0) # for the view "ombra": the flank is in its own shade
const HERB_HOUSE := "game/assets/art/3d/environments/cedar_deep/forest_herb_house/forest_herb_house.glb"
const WALK_SPEED := 1.4 # m/s
const WALK_TICKS := 10 # few, so that the frames fall between the steps
const SWEEP := 0.12 # m a frame: 7 m/s at 60 frames
const REFERENCE_SCALE := 2.0
const COUNT_DISTANCES: Array[float] = [1.0, 2.0, 3.0, 4.0, 8.0, 16.0, 32.0]

var _task := "show"
var _host_name := "tail"
var _out := DEFAULT_OUT
var _camera: Camera3D
var _environment: WorldEnvironment
var _sun: DirectionalLight3D
var _growths: Array[SurfaceGrowth] = []
var _tail: MeshInstance3D
var _clock := 0.0
var _frames_of_dolly := 40
var _data := DEFAULT_OUT
var _only := PackedStringArray() # views to take, without the bare skin (all, with it)
var _player: AnimationPlayer
var _shadows := SurfaceGrowth.Shadows.NONE


func _ready() -> void:
	for argument in OS.get_cmdline_user_args():
		var pair := argument.split("=")
		match pair[0]:
			"task": _task = pair[1]
			"host": _host_name = pair[1]
			"out": _out = pair[1]
			"data": _data = pair[1]
			"only": _only = pair[1].split(",")
			"frames": _frames_of_dolly = int(pair[1])
			"shadows": _shadows = int(pair[1]) as SurfaceGrowth.Shadows
	DirAccess.make_dir_recursive_absolute(_out)
	_stage()
	if _task == "show":
		await _grow_tail(ElementSpec.scale(), Vector3(-1.2, 0.9, 0))
		await _grow_roof(Vector3(0, 2.6, -4.5))
		for growth in _growths:
			growth.start(_environment)
		return
	var started := Time.get_ticks_msec()
	if _host_name in VIEWS:
		_grow_real()
	elif _host_name == "roof":
		await _grow_roof(Vector3(0, 1.6, 0))
	else:
		var what := ElementSpec.feather() if _host_name == "feather" else ElementSpec.scale()
		await _grow_tail(what, Vector3(-2.0, 0.9, 0))
		Hosts.bend_tail(_tail, 0.6)
	var growth := _growths[0]
	growth.start(_environment)
	var seeds := growth.hosts[0].seeds
	print(
		"seeds ", seeds.count, " build_ms ",
		Time.get_ticks_msec() - started, " triangles_host ", seeds.triangle_count, " bytes ",
		growth.bytes(), " per_anchor ", float(seeds.anchors.size()) / seeds.count
	)
	await _frames(4)
	match _task:
		"look": await _look(growth)
		"dolly": await _dolly(growth)
		"motion": await _motion(growth)
		"counts": await _counts(growth)
		"verify": await _verify(growth)
		"shadow": await _shadow(growth)
		"pack": _pack()
		"walk": await _walk(growth)
		"hidden": await _hidden(growth)
		"steps": await _steps(growth)
		"leave": await _leave(growth)
	get_tree().quit()


func _process(delta: float) -> void:
	if _task != "show" or _tail == null:
		return
	_clock += delta
	Hosts.bend_tail(_tail, _clock)
	var turn := _clock * 0.15
	_camera.position = Vector3(sin(turn) * 3.0, 1.9, 2.4 + 1.4 * cos(turn * 1.7))
	_camera.look_at(Vector3(0, 1.0, 0))


func _unhandled_key_input(event: InputEvent) -> void:
	var key := (event as InputEventKey).keycode
	for growth in _growths:
		match key:
			KEY_1: growth.mode = SurfaceGrowth.Mode.NORMAL
			KEY_2: growth.mode = SurfaceGrowth.Mode.ALL
			KEY_3: growth.mode = SurfaceGrowth.Mode.SNAP
			KEY_4: growth.visible = not growth.visible
			KEY_5: growth.show_levels(event.is_pressed())


func _stage() -> void:
	_environment = WorldEnvironment.new()
	var env := Environment.new()
	# The light of the sky comes from above, as in the arenas of the game.
	var air := ProceduralSkyMaterial.new()
	air.sky_top_color = Color(0.5, 0.56, 0.6)
	air.sky_horizon_color = Color(0.74, 0.74, 0.66)
	air.ground_horizon_color = Color(0.45, 0.43, 0.36)
	air.ground_bottom_color = Color(0.2, 0.18, 0.13)
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	env.sky.sky_material = air
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.8
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	_environment.environment = env
	add_child(_environment)
	_sun = DirectionalLight3D.new()
	_sun.rotation_degrees = SUN
	_sun.light_color = Color(1.0, 0.93, 0.80)
	_sun.light_energy = 2.4
	_sun.shadow_enabled = true
	_sun.directional_shadow_max_distance = 40.0
	add_child(_sun)
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(80, 80)
	ground.mesh = plane
	var earth := StandardMaterial3D.new()
	earth.albedo_color = Color(0.33, 0.30, 0.23)
	earth.roughness = 1.0
	ground.material_override = earth
	add_child(ground)
	_camera = Camera3D.new()
	_camera.fov = 50.0
	_camera.near = 0.05
	add_child(_camera)
	_camera.look_at_from_position(Vector3(0, 2, 5), Vector3(0, 0.9, 0))


func _grow_tail(what: ElementSpec, at: Vector3) -> void:
	_tail = Hosts.tail(null)
	var skeleton := _tail.get_parent() as Skeleton3D
	skeleton.position = at
	add_child(skeleton)
	var growth := SurfaceGrowth.new()
	add_child(growth)
	# The reference draws every element with the finest mesh.
	if _task != "show":
		growth.room.x = 1000000
	growth.shadows = _shadows
	growth.setup(what, Hosts.tail_texture())
	await growth.add_host(_tail, Hosts.tail_guide, Hosts.tail_sizes, true, true)
	_growths.append(growth)


func _grow_roof(at: Vector3) -> void:
	var roof := Hosts.roof(null)
	roof.position = at
	add_child(roof)
	var growth := SurfaceGrowth.new()
	add_child(growth)
	# The reference draws every element with the finest mesh.
	if _task != "show":
		growth.room.x = 1000000
	growth.shadows = _shadows
	growth.setup(ElementSpec.shingle(), Hosts.roof_texture())
	await growth.add_host(roof, Hosts.roof_guide, Hosts.roof_sizes)
	_growths.append(growth)


## The Tarantasio, or the roof of the herbalist's house, as the game has them.
func _grow_real() -> void:
	var growth := SurfaceGrowth.new()
	growth.shadows = _shadows
	if _task != "show":
		growth.room.x = 1000000
	add_child(growth)
	var creature := _host_name == "tarantasio"
	var scene := _load_glb(_data.path_join("game/tarantasio_rigged.glb" if creature else HERB_HOUSE))
	add_child(scene)
	var cells := CellSeeds.read(_data.path_join(_host_name + ".celle"))
	var host: MeshInstance3D
	var material: BaseMaterial3D
	for node: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		for i in node.mesh.get_surface_count():
			var one := node.mesh.surface_get_material(i) as BaseMaterial3D
			if one.resource_name in ["M_Tarantasio", "M_surface_cedar_shakes"]:
				host = node
				material = one
	var skin: Dictionary[StringName, Variant] = {&"host_normal": material.normal_texture}
	if creature:
		_player = scene.find_children("*", "AnimationPlayer", true, false)[0]
		_player.play("Idle")
		_player.advance(0.4)
		_player.pause()
		for part: Array in [[&"patch_colour", "colore"], [&"patch_normal", "normali"]]:
			skin[part[0]] = _picture(_data.path_join("tarantasio_toppe_%s" % part[1]))
	var spec := ElementSpec.hide() if creature else ElementSpec.painted_shake()
	if creature:
		growth.grow_from = 4.0
		growth.grown_at = 10.0
	growth.setup(spec, material.albedo_texture, skin)
	growth.add_painted_host(host, cells, creature)
	_growths.append(growth)
	_tail = host if creature else null


## The compressed picture if there is one (task=pack makes it), else the loose one.
func _picture(path: String) -> Texture2D:
	if _task != "pack" and FileAccess.file_exists(path + ".res"):
		return ResourceLoader.load(path + ".res")
	var picture := Image.load_from_file(path + ".png")
	picture.generate_mipmaps()
	return ImageTexture.create_from_image(picture)


func _load_glb(path: String) -> Node3D:
	var reader := GLTFDocument.new()
	var state := GLTFState.new()
	if reader.append_from_file(path, state) != OK:
		push_error("Copy the asset first (README): %s" % path)
	return reader.generate_scene(state)


func _frames(count: int) -> void:
	for i in count:
		await RenderingServer.frame_post_draw


func _save(label: String) -> void:
	await _frames(1)
	get_viewport().get_texture().get_image().save_png("%s/%s_%s.png" % [_out, _host_name, label])


## The camera at `distance` from the point it looks at.
func _aim(distance: float) -> void:
	if _host_name in VIEWS:
		var view: Array = VIEWS[_host_name]["fianco" if _host_name == "tarantasio" else "falda"]
		var goal: Vector3 = view[1]
		_camera.look_at_from_position(goal + ((view[0] as Vector3) - goal).normalized() * distance, goal)
		return
	if _host_name == "roof":
		var mid := Hosts.roof_point(Vector2(0.55, 0.62)) + Vector3(0, 1.6, 0)
		_camera.look_at_from_position(mid + Vector3(0.42, 0.32, 0.85).normalized() * distance, mid)
		return
	var skeleton := _tail.get_parent() as Skeleton3D
	var mid := skeleton.to_global(skeleton.get_bone_global_pose(6).origin) + Vector3(0, 0.16, 0)
	_camera.look_at_from_position(mid + Vector3(0.35, 0.42, 0.84).normalized() * distance, mid)


func _only_map(growth: SurfaceGrowth, on: bool) -> void:
	growth.visible = not on


func _plain(growth: SurfaceGrowth, on: bool) -> void:
	(growth.hosts[0].node.material_override as ShaderMaterial).set_shader_parameter(&"plain", on)


func _look(growth: SurfaceGrowth) -> void:
	if _host_name in VIEWS:
		await _look_real(growth)
		return
	for distance: float in LOOK_DISTANCES:
		_aim(distance)
		await _frames(3)
		var tag := "%03d" % roundi(distance * 10)
		await _save("tech_" + tag)
		print(distance, " tech ", growth.chosen())
		growth.show_levels(true)
		await _save("levels_" + tag)
		growth.show_levels(false)
		_only_map(growth, true)
		await _save("map_" + tag)
		_plain(growth, true)
		await _save("plain_" + tag)
		_plain(growth, false)
		_only_map(growth, false)
		growth.mode = SurfaceGrowth.Mode.ALL
		get_viewport().scaling_3d_scale = REFERENCE_SCALE
		await _frames(1)
		await _save("all_" + tag)
		get_viewport().scaling_3d_scale = 1.0
		print(distance, " all ", growth.chosen())
		growth.mode = SurfaceGrowth.Mode.NORMAL
	growth.hosts[0].relief.get_image().save_png("%s/%s_relief.png" % [_out, _host_name])
	growth.shape.map.get_image().save_png("%s/%s_shape.png" % [_out, _host_name])


func _look_real(growth: SurfaceGrowth) -> void:
	for label: String in VIEWS[_host_name]:
		if not _only.is_empty() and label not in _only:
			continue
		_sun.rotation_degrees = SUN_BEHIND if label == "ombra" else SUN
		var view: Array = VIEWS[_host_name][label]
		_camera.look_at_from_position(view[0], view[1])
		await _frames(3)
		await _save("con_" + label)
		print(label, " ", growth.chosen())
		if _only.is_empty():
			growth.visible = false
			await _save("senza_" + label)
			growth.visible = true


## The same view with each way to cast shadows (`shadows=` 0, 1, 2) and with every element.
func _shadow(growth: SurfaceGrowth) -> void:
	_sun.rotation_degrees = Vector3(-24, 60, 0)
	_aim(5.0)
	await _frames(3)
	await _save("ombra_%d" % _shadows)
	print("shadows ", _shadows, " ", growth.chosen())
	growth.mode = SurfaceGrowth.Mode.ALL
	await _frames(2)
	await _save("ombra_%d_tutti" % _shadows)


## One frame a step, as in the game: what depends on the frame before is tested too.
func _dolly(growth: SurfaceGrowth) -> void:
	for how: String in ["all", "tech", "snap", "map"]:
		growth.mode = (
			{
				"all": SurfaceGrowth.Mode.ALL,
				"snap": SurfaceGrowth.Mode.SNAP,
			}
			. get(how, SurfaceGrowth.Mode.NORMAL)
		)
		_only_map(growth, how == "map")
		get_viewport().scaling_3d_scale = REFERENCE_SCALE if how == "all" else 1.0
		var ends := DOLLY[_host_name]
		_aim(ends.x)
		await _frames(4)
		for i in _frames_of_dolly:
			_aim(ends.x * pow(ends.y / ends.x, float(i) / (_frames_of_dolly - 1)))
			await _save("dolly_%s_%03d" % [how, i])


## The Tarantasio in the middle of two of its clips: do the cells follow, and what do the joints do?
func _motion_real(growth: SurfaceGrowth) -> void:
	for clip: Array in MOMENTS:
		_player.play(clip[0])
		_player.seek(_player.get_animation(clip[0]).length * float(clip[1]), true)
		_player.pause()
		var skeleton := _tail.get_parent() as Skeleton3D
		var joint := skeleton.to_global(
			skeleton.get_bone_global_pose(skeleton.find_bone(clip[2])).origin
		)
		_camera.look_at_from_position(joint + (clip[3] as Vector3), joint)
		await _frames(3)
		var label := "%s_%s" % [clip[0], clip[2]]
		await _save("moto_%s_con" % label)
		print(label, " ", growth.chosen())
		growth.visible = false
		await _save("moto_%s_senza" % label)
		growth.visible = true


func _motion(growth: SurfaceGrowth) -> void:
	if _host_name == "tarantasio":
		await _motion_real(growth)
		return
	_camera.look_at_from_position(Vector3(0.7, 3.0, 3.3), Vector3(-0.2, 0.95, 0.1))
	for i in 6:
		Hosts.bend_tail(_tail, i * MOTION_STEP, 0.8)
		await _frames(2)
		await _save("motion_%d" % i)
	Hosts.bend_tail(_tail, 0.0, 0.0)
	# One joint bent hard: the scales close up inside and open outside.
	var skeleton := _tail.get_parent() as Skeleton3D
	for angle: float in [0.0, 0.55]:
		for b in [5, 6, 7]:
			skeleton.set_bone_pose_rotation(b, Quaternion(Vector3.UP, -angle))
		var bend := skeleton.to_global(skeleton.get_bone_global_pose(6).origin) + JOINT_LOOK
		_camera.look_at_from_position(bend + JOINT_EYE, bend)
		await _frames(3)
		await _save("joint_%d" % roundi(angle * 100))
	print("moving ", growth.chosen())


## Run it at 1280x720: twice the pixels a side, the choice is the one of the target, 2560x1440.
func _counts(growth: SurfaceGrowth) -> void:
	get_viewport().scaling_3d_scale = 2.0
	for distance in COUNT_DISTANCES:
		_aim(distance)
		await _frames(3)
		var got := growth.chosen()
		print(
			"at %.1f m: %s triangles %d" % [distance, got.instances, got.triangles]
		)
	print("everything: ", growth.hosts[0].seeds.count * growth.shape.triangles(0))


## Are the vertices skinned on the card where the engine draws them?
func _verify(growth: SurfaceGrowth) -> void:
	var host := growth.hosts[0]
	if _tail == null:
		print("rigid host: nothing to verify")
		return
	if _host_name == "tarantasio":
		_player.play("t_tail_sweep")
		_player.seek(_player.current_animation_length * 0.45, true)
		_player.pause()
	else:
		Hosts.bend_tail(_tail, 1.7)
	await _frames(2)
	var got := growth.skinned_places(host)
	var arrays := host.plain_mesh.surface_get_arrays(0)
	var skeleton := _tail.get_parent() as Skeleton3D
	var worst := 0.0
	# Sown offline, the vertices are a part of the mesh in another order: found again by their place.
	var same: Dictionary[Vector3i, int] = {}
	if host.seeds is CellSeeds:
		for i in (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array).size():
			same[Vector3i((arrays[Mesh.ARRAY_VERTEX][i] * 20000.0).round())] = i
	var lost := 0
	for v in got.size():
		var i := v
		if host.seeds is CellSeeds:
			var rest := Vector3(
				host.seeds.vertices.decode_float(v * 32),
				host.seeds.vertices.decode_float(v * 32 + 4),
				host.seeds.vertices.decode_float(v * 32 + 8)
			)
			i = same.get(Vector3i((rest * 20000.0).round()), -1)
			if i < 0:
				lost += 1
				continue
		var p := Vector3.ZERO
		for k in 4:
			var b: int = arrays[Mesh.ARRAY_BONES][i * 4 + k]
			var place := skeleton.get_bone_global_pose(b) * host.node.skin.get_bind_pose(b)
			p += place * (arrays[Mesh.ARRAY_VERTEX][i] as Vector3) * arrays[Mesh.ARRAY_WEIGHTS][i * 4 + k]
		worst = maxf(worst, p.distance_to(got[v]))
	print("worst distance between card and formula: %.6f m on %d vertices, %d not found" % [worst, got.size(), lost])


## Packs the pictures of the scales in BC7. It needs the editor's own encoder: run it once, after sowing.
func _pack() -> void:
	for part: String in ["colore", "normali"]:
		var path := _data.path_join("tarantasio_toppe_" + part)
		var loose := Image.load_from_file(path + ".png")
		loose.generate_mipmaps()
		var tight := loose.duplicate() as Image
		if tight.compress(Image.COMPRESS_BPTC, Image.COMPRESS_SOURCE_GENERIC) != OK:
			push_error("No BC7 encoder in this build")
			return
		var back := tight.duplicate() as Image
		back.decompress()
		back.convert(Image.FORMAT_RGBA8)
		print(
			part, " bytes ", loose.get_data_size(), " -> ", tight.get_data_size(), " format ",
			tight.get_format(), " error ", loose.compute_image_metrics(back, false)
		)
		ResourceSaver.save(ImageTexture.create_from_image(tight), path + ".res", ResourceSaver.FLAG_COMPRESS)


## The host walks at WALK_SPEED, moved by the physics and drawn between its steps: do the scales stand
## where the skin is drawn? Each frame is compared with the same place held still.
func _walk(growth: SurfaceGrowth) -> void:
	var body := (_player.get_parent() as Node3D)
	var start := body.position
	var view: Array = VIEWS[_host_name]["fianco"]
	_camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	Engine.physics_ticks_per_second = WALK_TICKS
	get_tree().physics_interpolation = true
	body.reset_physics_interpolation()
	var step := func() -> void: body.position.x += WALK_SPEED / WALK_TICKS
	get_tree().physics_frame.connect(step)
	var host := growth.hosts[0]
	var worst_now := 0.0
	var worst_before := 0.0
	var shots: Array[Image] = []
	var places: Array[Transform3D] = []
	for i in 12:
		_camera.look_at_from_position(view[0] + body.position - start, view[1] + body.position - start)
		await _frames(1)
		var drawn := host.node.get_global_transform_interpolated()
		worst_now = maxf(worst_now, host.place.origin.distance_to(drawn.origin))
		worst_before = maxf(worst_before, host.node.global_position.distance_to(drawn.origin))
		if i > 8:
			shots.append(get_viewport().get_texture().get_image())
			places.append(_camera.global_transform)
			places.append(drawn)
	get_tree().physics_frame.disconnect(step)
	get_tree().physics_interpolation = false
	print("scales off the skin: %.2f cm now, %.2f cm with global_transform" % [worst_now * 100.0, worst_before * 100.0])
	var home := host.node.global_transform.affine_inverse() * body.global_transform
	for i in shots.size():
		_camera.global_transform = places[i * 2]
		body.global_transform = places[i * 2 + 1] * home
		await _frames(3)
		var still := get_viewport().get_texture().get_image()
		print("walking against still: ", shots[i].compute_image_metrics(still, false))
		shots[i].save_png("%s/passo_%d.png" % [_out, i])


## Hides, shows, frees hosts and stops growths while they work; one depth map for two growths.
func _leave(growth: SurfaceGrowth) -> void:
	_camera.look_at_from_position(Vector3(5.2, 1.7, 1.6), Vector3(0.9, 1.5, 0.6))
	var maps := func() -> int:
		return _environment.compositor.compositor_effects.filter(
			func(e: CompositorEffect) -> bool: return e is FarDepth
		).size()
	var memory := func() -> int: return RenderingServer.get_rendering_device().get_memory_usage(RenderingDevice.MEMORY_BUFFERS)
	await _frames(4)
	print("shown ", growth.chosen().instances, " lists ", growth.bytes().lists, " maps ", maps.call())
	_grow_tail(ElementSpec.scale(), Vector3(3, 0.9, 2))
	await _frames(6)
	var second := _growths[1]
	second.start(_environment)
	await _frames(4)
	print("second growth ", second.chosen().instances, " maps ", maps.call())
	var host := growth.hosts[0]
	host.node.hide()
	await _frames(3)
	print("hidden ", growth.chosen().instances)
	host.node.show()
	await _frames(3)
	print("shown again ", growth.chosen().instances)
	var before: int = memory.call()
	_tail.get_parent().queue_free()
	await _frames(4)
	print("second host freed: hosts ", second.hosts.size(), " ", second.chosen().instances, " buffers ", (memory.call() - before) / 1024, " KB")
	second.queue_free()
	await _frames(3)
	print("second growth gone: maps ", maps.call())
	before = memory.call()
	growth.remove_host(host)
	await _frames(3)
	print("removed: hosts ", growth.hosts.size(), " ", growth.chosen().instances, " buffers ", (memory.call() - before) / 1024, " KB")
	growth.add_painted_host(host.node, host.seeds as CellSeeds, true)
	await _frames(3)
	print("added again ", growth.chosen().instances)
	growth.queue_free()
	await _frames(3)
	print("all gone: maps ", maps.call())


## Six moments of the walk, the front leg from near.
func _steps(growth: SurfaceGrowth) -> void:
	for i in 6:
		_player.play("Walk")
		_player.seek(_player.get_animation("Walk").length * i / 6.0, true)
		_player.pause()
		_camera.look_at_from_position(Vector3(4.6, 1.9, 5.0), Vector3(1.2, 1.2, 3.2))
		await _frames(3)
		await _save("passo_%d" % i)
	print("steps ", growth.chosen())


## The eye runs around the body, SWEEP metres a frame, with and without the test of what is hidden:
## a pixel that differs is a scale left out by mistake.
func _hidden(growth: SurfaceGrowth) -> void:
	var map := growth._depth
	for i in 16:
		var turn := 0.4 + i * SWEEP / 4.5
		_camera.look_at_from_position(Vector3(sin(turn) * 4.5, 2.2, 1.0 + cos(turn) * 4.5), Vector3(0, 1.6, 1.0))
		await _frames(1)
		var with := get_viewport().get_texture().get_image()
		var few := growth.chosen()
		growth._depth = null
		await _frames(1)
		var without := get_viewport().get_texture().get_image()
		var many := growth.chosen()
		growth._depth = map
		if i > 0:
			var off := with.compute_image_metrics(without, false)
			print("frame %d: triangles %d of %d, difference mean %.4f max %d" % [i, few.triangles, many.triangles, off.mean, off.max])
