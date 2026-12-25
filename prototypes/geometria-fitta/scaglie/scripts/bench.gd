## Test bench. Arguments after `--`:
##   task=look|dolly|motion|counts|verify|show   host=tail|roof|feather   out=<folder>
## `show` (the default) flies around the tail and the roof on a real card: keys 1 technique,
## 2 everything (reference), 3 plain switch, 4 only the relief map, 5 mesh levels in colour.
extends Node3D

const DEFAULT_OUT := "/home/user/tools/data/scaglie"
const LOOK_DISTANCES: Array[float] = [0.7, 2.2, 5.0]
const JOINT_LOOK := Vector3(-0.05, 0.08, 0.22)
const JOINT_EYE := Vector3(-0.15, 0.75, 0.95)
const MOTION_STEP := 0.45
const DOLLY_FRAMES := 96
const DOLLY_FAR := 16.0
const DOLLY_NEAR := 1.3
const REFERENCE_SCALE := 2.0
const COUNT_DISTANCES: Array[float] = [0.7, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0, 8.0, 12.0, 16.0, 24.0]

var _task := "show"
var _host_name := "tail"
var _out := DEFAULT_OUT
var _camera: Camera3D
var _environment: WorldEnvironment
var _sun: DirectionalLight3D
var _growths: Array[SurfaceGrowth] = []
var _tail: MeshInstance3D
var _clock := 0.0


func _ready() -> void:
	for argument in OS.get_cmdline_user_args():
		var pair := argument.split("=")
		match pair[0]:
			"task": _task = pair[1]
			"host": _host_name = pair[1]
			"out": _out = pair[1]
	DirAccess.make_dir_recursive_absolute(_out)
	_stage()
	if _task == "show":
		await _grow_tail(ElementSpec.scale(), Vector3(-1.2, 0.9, 0))
		await _grow_roof(Vector3(0, 2.6, -4.5))
		for growth in _growths:
			growth.start(_environment)
		return
	var started := Time.get_ticks_msec()
	if _host_name == "roof":
		await _grow_roof(Vector3(0, 1.6, 0))
	else:
		var what := ElementSpec.feather() if _host_name == "feather" else ElementSpec.scale()
		await _grow_tail(what, Vector3(-2.0, 0.9, 0))
		Hosts.bend_tail(_tail, 0.6)
	var growth := _growths[0]
	growth.start(_environment)
	var seeds := growth.hosts[0].seeds
	print(
		"seeds ", seeds.count, " rows ", seeds.rows, " solver ", seeds.solver_steps, " build_ms ",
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
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.56, 0.66, 0.74)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.62, 0.72, 0.86)
	env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	_environment.environment = env
	add_child(_environment)
	_sun = DirectionalLight3D.new()
	_sun.rotation_degrees = Vector3(-38, 52, 0)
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
		growth.room.x = 12000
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
		growth.room.x = 12000
	growth.setup(ElementSpec.shingle(), Hosts.roof_texture())
	await growth.add_host(roof, Hosts.roof_guide, Hosts.roof_sizes)
	_growths.append(growth)


func _frames(count: int) -> void:
	for i in count:
		await RenderingServer.frame_post_draw


func _save(label: String) -> void:
	await _frames(1)
	get_viewport().get_texture().get_image().save_png("%s/%s_%s.png" % [_out, _host_name, label])


## The camera at `distance` from the point it looks at.
func _aim(distance: float) -> void:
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
		_aim(DOLLY_FAR)
		await _frames(4)
		for i in DOLLY_FRAMES:
			_aim(DOLLY_FAR * pow(DOLLY_NEAR / DOLLY_FAR, float(i) / (DOLLY_FRAMES - 1)))
			await _save("dolly_%s_%03d" % [how, i])


func _motion(growth: SurfaceGrowth) -> void:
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


func _counts(growth: SurfaceGrowth) -> void:
	for distance in COUNT_DISTANCES:
		_aim(distance)
		await _frames(3)
		var got := growth.chosen()
		print("at %.1f m: %s triangles %d" % [distance, got.instances, got.triangles])
	print("everything: ", growth.hosts[0].seeds.count * growth.shape.triangles(0))


## Are the vertices skinned on the card where the engine draws them?
func _verify(growth: SurfaceGrowth) -> void:
	var host := growth.hosts[0]
	if _tail == null:
		print("rigid host: nothing to verify")
		return
	Hosts.bend_tail(_tail, 1.7)
	await _frames(2)
	var got := growth.skinned_places(host)
	var arrays := host.plain_mesh.surface_get_arrays(0)
	var skeleton := _tail.get_parent() as Skeleton3D
	var worst := 0.0
	for i in got.size():
		var p := Vector3.ZERO
		for k in 4:
			var b: int = arrays[Mesh.ARRAY_BONES][i * 4 + k]
			var place := skeleton.get_bone_global_pose(b) * host.node.skin.get_bind_pose(b)
			p += place * (arrays[Mesh.ARRAY_VERTEX][i] as Vector3) * arrays[Mesh.ARRAY_WEIGHTS][i * 4 + k]
		worst = maxf(worst, p.distance_to(got[i]))
	print("worst distance between card and formula: %.6f m" % worst)
