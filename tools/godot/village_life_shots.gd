## Watches the people of a village at work, in the real level: checks where they walk and takes
## the evidence screenshots (needs a display or xvfb).
##
## Usage: godot --path . --rendering-driver opengl3 \
##   res://tools/godot/village_life_shots.tscn -- <land> <out_dir> [mode] [ids]
## <land> is hollow_plains, cedar_deep or eight_vales. Modes:
##   "check" (default) four minutes pass, then they go home from each step: what a person
##   bumps into, feet off the floor, steps they never get home from ("lost");
##   "people" each person at each step of their day;
##   "strip" six frames of some people (ids with commas), a quarter of a second apart;
##   "views" the squares; "night" the same views while the people go home.
extends Node

const PRESETS := {
	"hollow_plains": "plains_morning",
	"cedar_deep": "cedar_noon",
	"eight_vales": "vale_morning",
}
## Eye and target of the wide views: x, metres over the ground, z.
const VIEWS := {
	"hollow_plains":
	[
		[Vector3(-325.6, 1.7, 78.6), Vector3(-331.5, 0.9, 81.8)],
		[Vector3(-305.5, 1.9, 79.5), Vector3(-314.5, 0.7, 70.5)],
		[Vector3(-300.6, 1.6, 103.6), Vector3(-301.4, 0.4, 97.0)],
	],
	"cedar_deep":
	[
		[Vector3(-34.6, 1.7, 417.2), Vector3(-39.6, 0.8, 411.6)],
		[Vector3(-22.6, 1.7, 415.4), Vector3(-17.2, 0.7, 411.6)],
		[Vector3(-34.2, 1.6, 405.6), Vector3(-37.0, 0.7, 402.4)],
	],
	"eight_vales":
	[
		[Vector3(-11.6, 1.7, 53.5), Vector3(-18.0, 0.6, 46.6)],
		[Vector3(-12.4, 1.7, 69.0), Vector3(-20.0, 0.8, 58.0)],
		[Vector3(-22.6, 1.7, 180.0), Vector3(-29.0, 0.8, 198.0)],
		[Vector3(10.8, 1.7, -1.9), Vector3(5.4, 1.9, -3.4)],
		[Vector3(8.6, 1.7, -3.9), Vector3(13.4, 0.8, -2.8)],
		[Vector3(-11.6, 1.8, -7.0), Vector3(-9.8, 0.8, -4.1)],
		[Vector3(12.6, 1.8, -54.6), Vector3(7.0, 0.8, -58.6)],
		[Vector3(13.6, 1.8, -61.4), Vector3(17.6, 0.7, -58.8)],
	],
}
## Where to look at a person from: angles from their face (rad).
const SIDES: Array[float] = [0.9, -0.9, 1.4, -1.4, 0.4, -0.4]
## Terrain3DCollision.FULL_GAME.
const COLLISION_FULL_GAME := 3
const STEP := 0.1
const WATCHED := 240.0
## Longest walk to the door (s).
const WAY_HOME := 120.0
## Knees to head: the ground and low stones do not count.
const PROBE := Vector2(0.2, 1.0)
const PROBE_HEIGHT := 1.0

var _world: StillmereWorld
var _life: VillageLife
var _camera := Camera3D.new()
var _preset := ""


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var land := args[0]
	var out_dir := args[1]
	var mode := args[2] if args.size() > 2 else "check"
	DirAccess.make_dir_recursive_absolute(out_dir)
	add_child(_camera)
	_camera.fov = 50.0
	_camera.far = 900.0
	_camera.current = true
	_world = load("res://src/levels/%s/%s_world.tscn" % [land, land]).instantiate()
	_world.with_player = false
	add_child(_world)
	# The floor of the whole land, not only around the camera: feet are checked everywhere.
	_world.terrain.collision_mode = COLLISION_FULL_GAME
	await _frames(3)
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	# That screen stops the game, and with it the terrain: it would stay as coarse as from afar.
	get_tree().paused = false
	_preset = PRESETS[land]
	_life = _world.find_children("*", "VillageLife", true, false)[0]
	# This tool moves the people itself, always by the same steps.
	_life.set_process(false)
	for routine in _life.routines:
		routine.visible = true
		routine.villager.animator.active = true
		routine.villager.animator.callback_mode_process = (
			AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		)
	match mode:
		"check":
			await _check()
		"people":
			await _people(out_dir, args[3] if args.size() > 3 else "")
		"strip":
			await _strip(out_dir, args[3])
		"views":
			await _views(out_dir, land, "")
		"night":
			_pass(3.0)
			for routine in _life.routines:
				routine.go_home(true)
			_pass(3.0)
			await _views(out_dir, land, "_night")
	get_tree().quit()


func _frames(count: int) -> void:
	for i in count:
		await get_tree().process_frame


func _pass(seconds: float) -> void:
	for i in roundi(seconds / STEP):
		for routine in _life.routines:
			_move(routine, STEP)


func _move(routine: VillagerRoutine, delta: float) -> void:
	routine.advance(delta, null)
	routine.villager.animator.advance(delta)


func _check() -> void:
	await get_tree().physics_frame
	var space := _world.get_world_3d().direct_space_state
	var capsule := CapsuleShape3D.new()
	capsule.radius = PROBE.x
	capsule.height = PROBE.y
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = capsule
	var bodies: Array[RID] = []
	for routine in _life.routines:
		bodies.append((routine.villager.get_node("Body") as AnimatableBody3D).get_rid())
	query.exclude = bodies
	for routine in _life.routines:
		var found := {}
		var gap := 0.0
		for i in roundi(WATCHED / STEP):
			_move(routine, STEP)
			gap = maxf(gap, _probe(routine, space, query, "step %d" % routine.step, found))
		var lost := []
		if routine.person.has("home"):
			for i in routine.steps().size():
				while routine.step != i or routine.phase != VillagerRoutine.Phase.STAY:
					_move(routine, STEP)
					gap = maxf(gap, _probe(routine, space, query, "from home", found))
				routine.go_home(true)
				var left := WAY_HOME
				while not routine.at_home and left > 0.0:
					_move(routine, STEP)
					left -= STEP
					if not routine.at_home:
						var way := "home from %d" % i
						gap = maxf(gap, _probe(routine, space, query, way, found))
				if not routine.at_home:
					lost.append(i)
				routine.come_out()
		print("CHECK %s: floor gap %.3f, touches %s, lost %s" % [routine.name, gap, found, lost])


## Adds to `found` what the person bumps into here; returns how far the feet are off the floor.
func _probe(
	routine: VillagerRoutine,
	space: PhysicsDirectSpaceState3D,
	query: PhysicsShapeQueryParameters3D,
	moment: String,
	found: Dictionary
) -> float:
	var at := routine.villager.global_position
	query.transform.origin = at + Vector3.UP * PROBE_HEIGHT
	for hit: Dictionary in space.intersect_shape(query, 4):
		var key := "%s %s" % [(hit["collider"] as Node).name, moment]
		if not found.has(key):
			found[key] = Vector2(at.x, at.z).snappedf(0.1)
	var ray := PhysicsRayQueryParameters3D.create(at + Vector3.UP, at + Vector3.DOWN)
	ray.exclude = query.exclude
	var floor_hit := space.intersect_ray(ray)
	if floor_hit.is_empty() or routine.current().has("sit"):
		return 0.0
	return absf(at.y - (floor_hit["position"] as Vector3).y)


func _people(out_dir: String, only: String) -> void:
	for routine in _life.routines:
		if only != "" and routine.person["id"] != only:
			continue
		for i in routine.steps().size():
			while routine.step != i or routine.phase != VillagerRoutine.Phase.STAY:
				_move(routine, STEP)
			for tick in 10:
				_move(routine, STEP)
			_frame(routine)
			await _shot("%s/%s_%d.png" % [out_dir, routine.person["id"], i])


func _strip(out_dir: String, ids: String) -> void:
	for routine in _life.routines:
		if not routine.person["id"] in ids.split(","):
			continue
		_pass(1.0)
		_frame(routine)
		for i in 6:
			_move(routine, 0.25)
			await _shot("%s/%s_strip_%02d.png" % [out_dir, routine.person["id"], i])


## In front of the person, from the first side where nothing hides them.
func _frame(routine: VillagerRoutine) -> void:
	var at := routine.villager.global_position
	var space := _world.get_world_3d().direct_space_state
	for side: float in SIDES:
		var turn := routine.villager.global_rotation.y + side
		var eye := at + Vector3(sin(turn) * 2.6, 1.6, cos(turn) * 2.6)
		eye.y = maxf(eye.y, _world.height_at(eye.x, eye.z) + 1.2)
		_camera.look_at_from_position(eye, at + Vector3.UP * 0.8)
		var ray := PhysicsRayQueryParameters3D.create(eye, at + Vector3.UP * 0.9)
		ray.exclude = [(routine.villager.get_node("Body") as AnimatableBody3D).get_rid()]
		if space.intersect_ray(ray).is_empty():
			return


func _views(out_dir: String, land: String, suffix: String) -> void:
	_pass(6.0)
	var number := 1
	for view: Array in VIEWS[land]:
		var eye := _over_ground(view[0])
		_camera.look_at_from_position(eye, _over_ground(view[1]))
		await _shot("%s/%s_%d%s.png" % [out_dir, land, number, suffix])
		number += 1


func _over_ground(point: Vector3) -> Vector3:
	return Vector3(point.x, _world.height_at(point.x, point.z) + point.y, point.z)


func _shot(path: String) -> void:
	# The terrain and the plants follow the camera one frame late, and the light goes on.
	await _frames(6)
	_world.apply_preset(_preset)
	# As in the game, but the Compatibility renderer turns the glow into a dark frame.
	_world.environment.glow_enabled = (
		RenderingServer.get_current_rendering_method() == "forward_plus"
	)
	await _frames(1)
	get_viewport().get_texture().get_image().save_png(path)
	print("saved ", path)
