## Test bench. Arguments after `--`:
##   task=look|dolly|motion|counts|verify|shadow|show   out=<folder>
##   host=tail|roof|feather|tarantasio|tetto   frames=<of the dolly>   data=<folder of the real hosts>
## The last two are assets of the game, copied in the data folder (see README).
## `show` (the default) flies around the tail and the roof on a real card: keys 1 technique,
## 2 everything (reference), 3 plain switch, 4 only the relief map, 5 mesh levels in colour.
extends Node3D

const DEFAULT_OUT := "/home/user/tools/data/scaglie"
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
		"fianco": [Vector3(3.4, 2.6, 1.9), Vector3(0.9, 1.7, 0.6)],
		"spalla": [Vector3(4.6, 2.9, 6.2), Vector3(1.0, 1.7, 2.6)],
		"dorso": [Vector3(1.6, 3.6, -1.2), Vector3(0.0, 2.3, 1.4)],
		"collo": [Vector3(3.2, 3.3, 5.6), Vector3(0.4, 2.7, 4.2)],
		"coda": [Vector3(2.4, 1.9, -6.6), Vector3(0.1, 0.9, -4.6)],
		"ventre": [Vector3(3.3, 0.5, 1.0), Vector3(0.6, 0.9, 0.2)],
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
const HERB_HOUSE := "game/assets/art/3d/environments/cedar_deep/forest_herb_house/forest_herb_house.glb"
const REFERENCE_SCALE := 2.0
const COUNT_DISTANCES: Array[float] = [1.0, 2.0, 3.0, 5.0, 8.0, 12.0, 16.0, 24.0, 32.0]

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
var _player: AnimationPlayer
var _shadows := SurfaceGrowth.Shadows.APART


func _ready() -> void:
	for argument in OS.get_cmdline_user_args():
		var pair := argument.split("=")
		match pair[0]:
			"task": _task = pair[1]
			"host": _host_name = pair[1]
			"out": _out = pair[1]
			"data": _data = pair[1]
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
		growth.room.x = 12000
	growth.shadows = _shadows
	growth.setup(ElementSpec.shingle(), Hosts.roof_texture())
	await growth.add_host(roof, Hosts.roof_guide, Hosts.roof_sizes)
	_growths.append(growth)


## The Tarantasio, or the roof of the herbalist's house, as the game has them.
func _grow_real() -> void:
	var growth := SurfaceGrowth.new()
	growth.shadows = _shadows
	if _task != "show":
		growth.room.x = 12000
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
			var picture := Image.load_from_file(_data.path_join("tarantasio_toppe_%s.png" % part[1]))
			picture.generate_mipmaps()
			skin[part[0]] = ImageTexture.create_from_image(picture)
	var spec := ElementSpec.painted_scale() if creature else ElementSpec.painted_shake()
	growth.setup(spec, material.albedo_texture, skin)
	growth.add_painted_host(host, cells, creature)
	_growths.append(growth)
	_tail = host if creature else null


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
		var view: Array = VIEWS[_host_name][label]
		_camera.look_at_from_position(view[0], view[1])
		await _frames(3)
		await _save("con_" + label)
		print(label, " ", growth.chosen())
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
			"at %.1f m: %s triangles %d shadows %d"
			% [distance, got.instances, got.triangles, got.shadow_triangles]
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
