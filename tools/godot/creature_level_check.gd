## The creatures where the player meets them: size beside Wren, feet on the ground, sepia line,
## legibility in the light of the land, and the cost of a real fight.
##
## Usage (windowed, Forward+):
##   godot --path . --resolution 1920x1080 --disable-vsync \
##     res://tools/godot/creature_level_check.tscn -- <land> <creature> <out> [shots|fight|cost|pan]
##     [seconds=<n>] [hour=<0-24>] [noink] [cinema] [far=<x>] [lift=<x>]
## `shots` freezes the creature in its idle and saves the game view, a side view with Wren next
## to it and the feet. `fight` lets its brain run against a Wren who walks up, strikes and
## dodges, and writes the frame times to <out>/<creature>_fight.json.
## `cost` tells the creature from the land: GPU time with it, without it and without its line,
## with v-sync off and on. `pan` turns the camera slowly around it, for a film.
## `cinema` films the fight from the side; use it with --write-movie <file>.avi --fixed-fps 30.
extends Node

const LANDS := {
	"stillmere": "res://src/levels/stillmere/stillmere_world.tscn",
	"cedar_deep": "res://src/levels/cedar_deep/cedar_deep_world.tscn",
}
const FOLK := {
	"leprecauno": "",
	"fata_tonda": "res://assets/art/creatures/fata_tonda/fata_tonda_rigged.glb",
	"fata_uomo": "res://assets/art/creatures/fata_uomo/fata_uomo_rigged.glb",
}
## Metres from the creature's centre at which Wren starts.
const START := {"tarantasio": 15.0, "humbaba": 9.0, "hodag": 9.0, "kappa": 5.0, "sasabonsam": 3.0}
## Metres from the centre at which her blade reaches the body.
const REACH := {"tarantasio": 9.0, "humbaba": 2.6, "hodag": 3.0, "kappa": 1.8}
const FRAME_BUDGET_MS := 16.7
const SIZE := Vector2i(1920, 1080)
const DODGE_LEAD := 0.12
const STRIKE_EVERY := 0.7

var _world: StillmereWorld
var _player: Player
var _body: Node3D
var _camera: Camera3D
var _clock: Node
var _hour := -1.0
var _side := Vector3.RIGHT
var _dodge_in := -1.0
var _strike_in := 1.0
var _fighting := false
var _reach := 3.0
var _tall := 2.0


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 3 or not LANDS.has(args[0]):
		printerr("usage: -- <land> <creature> <out> [shots|fight]")
		get_tree().quit(1)
		return
	var id: String = args[1]
	var out: String = args[2]
	DirAccess.make_dir_recursive_absolute(out)
	_world = load(LANDS[args[0]]).instantiate()
	_world.with_player = true
	_world.show_poi_labels = false
	add_child(_world)
	await _frames(5)
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	var hour := _number(args, "hour=", -1.0)
	for node in _world.find_children("*", "DayNightCycle", true, false):
		node.set("day_minutes", 0.0)
		_clock = node
	_hour = hour
	# The settings of the player cap the frames and choose the window: not here.
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	get_window().mode = Window.MODE_WINDOWED
	get_window().size = SIZE
	_player = _world.player as Player
	_player.read_device_input = false
	for node in get_tree().get_nodes_in_group("creature_spawn"):
		if String(node.get_meta("creature_id")) == id:
			_body = node as Node3D
	if FOLK.has(id):
		_body = _folk(id)
	if _body == null:
		printerr("no creature ", id)
		get_tree().quit(1)
		return
	if args.has("noink"):
		_strip_ink()
	await _meet(id)
	if args.has("pan"):
		await _pan(
			_number(args, "seconds=", 5.0), _number(args, "far=", 1.0), _number(args, "lift=", 0.12)
		)
	elif args.has("cost"):
		await _cost(id, out)
	elif args.has("fight"):
		await _fight(id, out, _number(args, "seconds=", 40.0), args.has("cinema"))
	else:
		await _shots(id, out)
	get_tree().quit()


## The leprechaun at his bench, and a fairy beside him: no land has the fairies yet.
func _folk(id: String) -> Node3D:
	var cobbler := _world.find_child("Leprechaun", true, false) as Node3D
	if id == "leprecauno" or cobbler == null:
		return cobbler
	var fairy := (load(FOLK[id]) as PackedScene).instantiate() as Node3D
	_world.add_child(fairy)
	var at := cobbler.global_position + Vector3(0.9, 0.0, 2.3)
	at.y = _floor(at + Vector3.UP * 1.5)
	fairy.global_position = at
	CreatureInk.apply(fairy)
	var player := fairy.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if player != null:
		for clip in player.get_animation_list():
			if clip.to_lower().contains("idle") or clip.to_lower().contains("respiro"):
				player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
				player.play(clip)
				break
	return fairy


## Puts Wren in front of the creature, on the side of the middle of its ground.
func _meet(id: String) -> void:
	var at := _body.global_position
	var arena: Dictionary = {} if FOLK.has(id) else _world.layout.arena(id)
	var middle: Array = arena.get("center", [at.x, at.z + 10.0])
	var way := Vector3(float(middle[0]) - at.x, 0.0, float(middle[1]) - at.z)
	way = Vector3.BACK if way.length() < 2.0 else way.normalized()
	_side = way.cross(Vector3.UP)
	_reach = REACH.get(id, 3.0)
	var stand := at + way * float(START.get(id, 2.5))
	if _body is Creature:
		stand.y = _ground(stand) + 0.3
		var creature := _body as Creature
		creature.bt_player.set_active(false)
		creature.visual.global_basis = Basis.looking_at(way, Vector3.UP)
	else:
		stand.y = _floor(stand + Vector3.UP * 1.5) + 0.1
	_player.global_position = stand
	_player.velocity = Vector3.ZERO
	_player.camera_rig.yaw = atan2(way.x, way.z)
	_player.camera_rig.snap()
	# The terrain collision and the scattered plants gather around her first.
	await _frames(90)
	print(
		(
			"%s: creature %s, wren %s, on floor %s"
			% [id, _body.global_position, _player.global_position, _player.is_on_floor()]
		)
	)


func _shots(id: String, out: String) -> void:
	await _save("%s/%s_game.jpg" % [out, id])
	for node in get_tree().root.find_children("*", "CanvasLayer", true, false):
		(node as CanvasLayer).visible = false
	_camera = Camera3D.new()
	_camera.far = 4000.0
	add_child(_camera)
	_camera.make_current()
	var box := _box(_body)
	print("%s: height %.2f, length %.2f" % [id, box.size.y, maxf(box.size.x, box.size.z)])
	# Wren a step in front of it: both are seen whole from the side.
	var span := maxf(box.size.y * 1.3, maxf(box.size.x, box.size.z) * 0.62)
	var ahead := _side.cross(Vector3.UP) * -1.0
	var foot := _body.global_position + ahead * (_reach_of(box, ahead) + 0.9)
	foot.y = _floor(foot + Vector3.UP * 1.5) + 0.1
	_player.visual.rotation.y = atan2(ahead.x, ahead.z)
	_player.global_position = foot
	await _frames(40)
	var target := _body.global_position + Vector3.UP * box.size.y * 0.45
	await _look(target + _side * span * 1.5 + Vector3.UP * box.size.y * 0.25, target, 45.0)
	await _save("%s/%s_side.jpg" % [out, id])
	var corner := (_side + ahead).normalized()
	await _look(target + corner * span * 1.3 + Vector3.UP * box.size.y * 0.1, target, 45.0)
	await _save("%s/%s_front.jpg" % [out, id])
	var toes := _body.global_position + Vector3.UP * box.size.y * 0.08
	await _look(toes + corner * span * 0.9 + Vector3.UP * 0.5, toes, 28.0)
	await _save("%s/%s_feet.jpg" % [out, id])


func _fight(id: String, out: String, seconds: float, cinema: bool) -> void:
	var creature := _body as Creature
	creature.attack_started.connect(
		func(attack: AttackData) -> void:
			_dodge_in = attack.windup + creature.extra_windup - DODGE_LEAD
	)
	_player.lock_on.set_target(creature)
	creature.bt_player.blackboard.set_var(&"target", _player)
	if creature.has_method(&"start_wrestle"):
		creature.call(&"start_wrestle", _player)
	creature.bt_player.set_active(true)
	_tall = _box(_body).size.y
	if cinema:
		for node in get_tree().root.find_children("*", "CanvasLayer", true, false):
			(node as CanvasLayer).visible = false
		_camera = Camera3D.new()
		_camera.far = 4000.0
		_camera.fov = 42.0
		add_child(_camera)
		_camera.make_current()
		_camera.global_position = _wanted_view()
	_fighting = true
	await _frames(60)
	var rid := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(rid, true)
	var walls: Array[float] = []
	var gpus: Array[float] = []
	var cpus: Array[float] = []
	var physics := 0.0
	var physics_all: Array[float] = []
	var draws := 0
	var attacks: Dictionary[String, int] = {}
	creature.attack_started.connect(
		func(attack: AttackData) -> void:
			attacks[String(attack.id)] = attacks.get(String(attack.id), 0) + 1
	)
	var started := Time.get_ticks_msec()
	var played := 0.0
	var last := Time.get_ticks_usec()
	while played < seconds:
		await RenderingServer.frame_post_draw
		played = (
			played + get_process_delta_time()
			if cinema
			else (Time.get_ticks_msec() - started) / 1000.0
		)
		var now := Time.get_ticks_usec()
		walls.append((now - last) / 1000.0)
		last = now
		gpus.append(RenderingServer.viewport_get_measured_render_time_gpu(rid))
		cpus.append(RenderingServer.viewport_get_measured_render_time_cpu(rid))
		physics_all.append(Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0)
		physics = maxf(physics, physics_all[-1])
		draws = maxi(
			draws,
			RenderingServer.get_rendering_info(
				RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME
			)
		)
		# Neither of the two may fall: the fight has to last.
		_player.health.reset()
		if creature.resolve.resolve < creature.resolve.max_resolve * 0.35:
			creature.resolve.apply_offense(creature.resolve.max_resolve)
	_fighting = false
	var over := walls.filter(func(ms: float) -> bool: return ms > FRAME_BUDGET_MS).size()
	var report := {
		"gpu": RenderingServer.get_video_adapter_name(),
		"resolution": str(get_window().size),
		"frames": walls.size(),
		"wall_ms": _spread(walls),
		"gpu_ms": _spread(gpus),
		"cpu_render_ms": _spread(cpus),
		"physics_ms": _spread(physics_all),
		"physics_ms_max": snappedf(physics, 0.01),
		"over_budget_percent": snappedf(100.0 * over / walls.size(), 0.01),
		"draw_calls_max": draws,
		"attacks": attacks,
	}
	var file := FileAccess.open("%s/%s_fight.json" % [out, id], FileAccess.WRITE)
	file.store_string(JSON.stringify(report, "  "))
	file.close()
	print(id, " ", JSON.stringify(report))


## Wren's hands: close in, strike, roll aside just before the blow lands.
func _physics_process(delta: float) -> void:
	if not _fighting:
		return
	var input := _player.input
	input.dodge_pressed = false
	input.attack_light_pressed = false
	var gap := _body.global_position - _player.global_position
	gap.y = 0.0
	input.move = Vector2(0, -1) if gap.length() > _reach else Vector2.ZERO
	if _player.lock_on.target == null:
		_player.lock_on.set_target(_body)
	if _dodge_in >= 0.0:
		_dodge_in -= delta
		if _dodge_in < 0.0:
			input.move = Vector2(1, 0)
			input.dodge_pressed = true
			_strike_in = STRIKE_EVERY
			return
	if (_body as Creature).resolve.is_stunned():
		# She steps back and lets it rise: a creature kept on its knees shows no attacks.
		input.move = Vector2(0, 1) if gap.length() < _reach + 2.0 else Vector2.ZERO
		return
	_strike_in -= delta
	if _strike_in <= 0.0 and gap.length() <= _reach + 0.5:
		input.attack_light_pressed = true
		_strike_in = STRIKE_EVERY


func _process(delta: float) -> void:
	# The scenes that she walks into set their own light: the hour asked for wins.
	if _clock != null and _hour >= 0.0:
		_clock.set("holding", false)
		_clock.set("time_of_day", _hour)
	if not _fighting or _camera == null:
		return
	var weight := 1.0 - exp(-2.5 * delta)
	_camera.global_position = _camera.global_position.lerp(_wanted_view(), weight)
	_camera.look_at(_middle())


func _middle() -> Vector3:
	return (
		_body.global_position.lerp(_player.global_position, 0.55)
		+ Vector3.UP * maxf(_tall * 0.45, 0.9)
	)


func _wanted_view() -> Vector3:
	var spread := maxf(_body.global_position.distance_to(_player.global_position), _reach)
	var away := maxf(4.0 + spread * 1.25, _tall * 2.0)
	var view := _middle() + _side * away + Vector3.UP * (1.2 + spread * 0.25)
	view.y = maxf(view.y, _ground(view) + 1.0)
	return view


## Height of the first solid thing under a point: a pier is above the ground of the lake.
func _floor(from: Vector3) -> float:
	var query := PhysicsRayQueryParameters3D.create(from, from + Vector3.DOWN * 40.0, 1)
	var hit := _world.get_world_3d().direct_space_state.intersect_ray(query)
	return _ground(from) if hit.is_empty() else (hit["position"] as Vector3).y


func _pan(seconds: float, far: float, lift: float) -> void:
	for node in get_tree().root.find_children("*", "CanvasLayer", true, false):
		(node as CanvasLayer).visible = false
	_player.global_position += _side.cross(Vector3.UP) * -12.0
	_camera = Camera3D.new()
	_camera.far = 4000.0
	_camera.fov = 38.0
	add_child(_camera)
	_camera.make_current()
	var box := _box(_body)
	var target := box.get_center() + Vector3.UP * box.size.y * lift
	var away := maxf(box.size.y * 1.9, maxf(box.size.x, box.size.z) * 1.3) * far
	var played := 0.0
	while played < seconds:
		var turn := lerpf(-0.45, 0.55, smoothstep(0.0, 1.0, played / seconds))
		var way := (_side.cross(Vector3.UP) * -1.0).rotated(Vector3.UP, turn)
		_camera.global_position = target + way * away + Vector3.UP * box.size.y * 0.05
		_camera.look_at(target)
		await get_tree().process_frame
		played += get_process_delta_time()


func _cost(id: String, out: String) -> void:
	var rid := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(rid, true)
	var report := {
		"window": str(get_window().size),
		"picture": str(get_viewport().get_texture().get_image().get_size()),
		"scale_3d": get_viewport().scaling_3d_scale,
		"msaa": get_viewport().msaa_3d,
	}
	for synced: bool in [false, true]:
		DisplayServer.window_set_vsync_mode(
			DisplayServer.VSYNC_ENABLED if synced else DisplayServer.VSYNC_DISABLED
		)
		for there: bool in [true, false]:
			_body.visible = there
			await _frames(60)
			var gpus: Array[float] = []
			for i in 400:
				await RenderingServer.frame_post_draw
				gpus.append(RenderingServer.viewport_get_measured_render_time_gpu(rid))
			var key := "%s_%s" % ["vsync" if synced else "free", "creature" if there else "land"]
			report[key] = _spread(gpus)
	_body.visible = true
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	_strip_ink()
	await _frames(60)
	var bare: Array[float] = []
	for i in 400:
		await RenderingServer.frame_post_draw
		bare.append(RenderingServer.viewport_get_measured_render_time_gpu(rid))
	report["free_no_line"] = _spread(bare)
	var file := FileAccess.open("%s/%s_cost.json" % [out, id], FileAccess.WRITE)
	file.store_string(JSON.stringify(report, "  "))
	file.close()
	print(id, " ", JSON.stringify(report))


## Metres from the middle of the creature to the end of its box on one side.
func _reach_of(box: AABB, way: Vector3) -> float:
	var out := box.get_support(way) - _body.global_position
	return maxf(out.dot(way), 0.3)


func _strip_ink() -> void:
	for node in _body.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		for surface in mesh.get_surface_override_material_count():
			var material := mesh.get_surface_override_material(surface)
			if material != null:
				material.next_pass = null


func _ground(at: Vector3) -> float:
	return _world.height_at(at.x, at.z)


func _box(root: Node3D) -> AABB:
	var box := AABB()
	for node in root.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		if not mesh.is_visible_in_tree() or mesh.mesh == null:
			continue
		var part := mesh.global_transform * mesh.get_aabb()
		box = part if box.size == Vector3.ZERO else box.merge(part)
	return box


func _look(from: Vector3, target: Vector3, fov: float) -> void:
	from.y = maxf(from.y, _ground(from) + 0.4)
	_camera.fov = fov
	_camera.global_position = from
	_camera.look_at(target)
	await _frames(30)


func _save(path: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg(path, 0.92)


func _spread(values: Array[float]) -> Dictionary:
	var sorted := values.duplicate()
	sorted.sort()
	var total := 0.0
	for value: float in sorted:
		total += value
	return {
		"mean": snappedf(total / sorted.size(), 0.01),
		"p95": snappedf(sorted[int(sorted.size() * 0.95)], 0.01),
		"p99": snappedf(sorted[int(sorted.size() * 0.99)], 0.01),
		"max": snappedf(sorted[-1], 0.01),
	}


func _number(args: PackedStringArray, key: String, fallback: float) -> float:
	for word in args:
		if word.begins_with(key):
			return float(word.trim_prefix(key))
	return fallback


func _frames(count: int) -> void:
	for i in count:
		await get_tree().process_frame
