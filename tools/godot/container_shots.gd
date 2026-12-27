## Contact sheets of the treasure containers in the engine, with the game's materials and outline.
## Usage: godot_forward.sh -s res://tools/godot/container_shots.gd -- <out folder> [lands...]
## For each land: <land>_closed.png, <land>_open.png (six containers) and <land>_cache.png
## (the sign, the cache closed and the cache open).
extends SceneTree

const LANDS := [
	"stillmere", "cedar_deep", "hollow_plains", "eight_vales", "narrows", "floe", "scrivenhold"
]
const KINDS := ["bundle", "basket", "long_case", "trunk", "casket", "page_case"]
const PLACES := [
	Vector3(-1.45, 0, -0.8),
	Vector3(-0.2, 0, -0.8),
	Vector3(1.35, 0, -0.8),
	Vector3(-1.35, 0, 0.8),
	Vector3(0.05, 0, 0.8),
	Vector3(1.25, 0, 0.8)
]

var _camera: Camera3D
var _floor: MeshInstance3D


func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0] if not args.is_empty() else "user://containers"
	DirAccess.make_dir_recursive_absolute(out)
	_stage()
	var lands: Array = args.slice(1) if args.size() > 1 else LANDS
	for land: String in lands:
		var shown: Array = []
		for i in KINDS.size():
			var model := ContainerModel.create("%s_%s" % [land, KINDS[i]])
			model.position = PLACES[i]
			root.add_child(model)
			shown.append(model)
		_frame(Vector3(0, 0.18, 0.05), 3.9)
		await _shot(out.path_join(land + "_closed.png"))
		for model: ContainerModel in shown:
			model.open(true)
		await _shot(out.path_join(land + "_open.png"))
		for model: ContainerModel in shown:
			model.queue_free()
		await _caches(land, out)
	quit()


func _caches(land: String, out: String) -> void:
	var marker := ContainerModel.create(land + "_cache_sign")
	var shut := ContainerModel.create(land + "_cache")
	var opened := ContainerModel.create(land + "_cache")
	var all := [marker, shut, opened]
	var box := []
	for model: ContainerModel in all:
		root.add_child(model)
		box.append(_bounds(model))
	opened.open(true)
	var x := 0.0
	var low := 0.0
	var high := 0.5
	for i in all.size():
		var b: AABB = box[i]
		all[i].position.x = x - b.position.x
		x += b.size.x + 0.5
		low = minf(low, b.position.y)
		high = maxf(high, b.end.y)
	for model: ContainerModel in all:
		model.position.x -= (x - 0.5) / 2.0
	_floor.position.y = low - 0.02
	_frame(Vector3(0, (high + low) / 2.0, 0), maxf(x, (high - low) * 2.0) * 1.08)
	await _shot(out.path_join(land + "_cache.png"))
	_floor.position.y = 0.0
	for model: ContainerModel in all:
		model.queue_free()


func _bounds(model: Node3D) -> AABB:
	var box := AABB()
	var first := true
	for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		if not mesh.visible:
			continue
		var part := mesh.global_transform * mesh.get_aabb()
		box = part if first else box.merge(part)
		first = false
	return box


func _frame(target: Vector3, width: float) -> void:
	var way := Vector3(0.22, 0.82, 1.0).normalized()
	_camera.size = width
	_camera.position = target + way * 20.0
	_camera.look_at(target)


func _stage() -> void:
	var world := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.78, 0.72, 0.62)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.72, 0.72, 0.86)
	env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.ssao_enabled = true
	env.ssao_radius = 0.12
	world.environment = env
	root.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.light_color = Color(1.0, 0.93, 0.8)
	sun.light_energy = 0.95
	sun.rotation_degrees = Vector3(-48, -34, 0)
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 40.0
	root.add_child(sun)
	_camera = Camera3D.new()
	_camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	root.add_child(_camera)
	_floor = MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(40, 40)
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color(0.56, 0.5, 0.42)
	paint.roughness = 1.0
	plane.material = paint
	_floor.mesh = plane
	root.add_child(_floor)


func _shot(path: String) -> void:
	for i in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(path)
	print("SHOT ", path)
