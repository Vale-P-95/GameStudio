## Watches the people of a village at work, in the real level: checks where they walk, finds
## their roads and takes the evidence screenshots (pictures need a display or xvfb).
##
## Usage: godot --path . --rendering-driver opengl3 \
##   res://tools/godot/village_life_shots.tscn -- <land> <out_dir> [mode] [ids]
## Modes; "ids" are people with commas, all of them when missing:
##   "check" (default) every part of the day goes by, then they go home from each step: what a
##   person bumps into, feet off the floor, hands far from the work, steps they never reach;
##   "roads" the roads between the places of everybody, written to <out_dir>/<land>_roads.json
##   for tools/pipelines/village_roads.py;
##   "scan" x,z,radius[,y]: a map from above, <out_dir>/<land>_scan.png and .txt, with the
##   floors, what is in the way and the name and size of every thing;
##   "people" each person at each step of their day; "strip" six frames of some people;
##   "views" the squares of village_views/<land>.json; "night" the same while they go home.
extends Node

const VillageGround := preload("res://tools/godot/village_ground.gd")
const NearStage := preload("res://tools/godot/near_stage.gd")
const VIEWS := "res://tools/godot/village_views/%s.json"
## Where to look at a person from: angles from their face (rad).
const SIDES: Array[float] = [0.9, -0.9, 1.4, -1.4, 0.4, -0.4]
## Terrain3DCollision.FULL_GAME.
const COLLISION_FULL_GAME := 3
const STEP := 0.1
## Longest a part of the day needs to go round, and longest walk to the door (s).
const WATCHED := 420.0
const WAY_HOME := 120.0
## How far one sees in the pictures of a person and of a square (m).
const SEEN := 16.0
const SEEN_VIEW := 35.0
const HEIGHTS := [Color(0.35, 0.45, 0.35), Color(0.95, 0.9, 0.75)]

var _land := ""
var _out := ""
var _ids: PackedStringArray = []
var _world: StillmereWorld
var _life: VillageLife
var _ground: VillageGround
var _camera := Camera3D.new()
var _look: Dictionary = {}


func _ready() -> void:
	RenderingServer.render_loop_enabled = false
	var args := OS.get_cmdline_user_args()
	_land = args[0]
	_out = args[1]
	var mode := args[2] if args.size() > 2 else "check"
	if args.size() > 3 and mode != "scan":
		_ids = args[3].split(",")
	DirAccess.make_dir_recursive_absolute(_out)
	_look = JSON.parse_string(FileAccess.get_file_as_string(VIEWS % _land))
	await _open()
	match mode:
		"check":
			for routine in _wanted():
				_check(routine)
		"roads":
			_roads()
		"scan":
			_scan(args[3])
		"people":
			for routine in _wanted():
				await _people(routine)
		"strip":
			for routine in _wanted():
				await _strip(routine)
		"views":
			_pass(6.0)
			await _views("")
		"night":
			_pass(3.0)
			for routine in _life.routines:
				routine.go_home(true)
			_pass(3.0)
			await _views("_night")
	get_tree().quit()


func _open() -> void:
	add_child(_camera)
	_camera.fov = 50.0
	_camera.far = 900.0
	_camera.current = true
	_world = load("res://src/levels/%s/%s_world.tscn" % [_land, _land]).instantiate()
	_world.with_player = false
	add_child(_world)
	# The floor of the whole land, not only around the camera: feet are checked everywhere.
	_world.terrain.collision_mode = COLLISION_FULL_GAME
	await _frames(3)
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	# That screen stops the game, and with it the terrain: it would stay as coarse as from afar.
	get_tree().paused = false
	_life = _world.find_children("*", "VillageLife", true, false)[0]
	# This tool moves the people itself, always by the same steps.
	_life.set_process(false)
	var bodies: Array[RID] = []
	for routine in _life.routines:
		routine.visible = true
		routine.villager.animator.active = true
		routine.villager.animator.callback_mode_process = (
			AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		)
		bodies.append((routine.villager.get_node("Body") as AnimatableBody3D).get_rid())
	await get_tree().physics_frame
	await get_tree().physics_frame
	_ground = VillageGround.new(_world.get_world_3d(), bodies)


func _wanted() -> Array[VillagerRoutine]:
	return _life.routines.filter(
		func(who: VillagerRoutine) -> bool: return _ids.is_empty() or who.person["id"] in _ids
	)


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


## The parts of a day as [hour, steps].
static func _parts(person: Dictionary) -> Array:
	if person.has("day"):
		return person["day"].map(
			func(part: Dictionary) -> Array: return [part["from"], part["steps"]]
		)
	return [[6.0, person["steps"]]]


func _check(routine: VillagerRoutine) -> void:
	var found := {}
	var worst := {"floor": 0.0, "hands": 0.0, "where": "", "who": ""}
	var never := []
	var parts := _parts(routine.person)
	for part: Array in parts:
		routine.follow_hour(float(part[0]) + 0.01)
		var seen := {}
		var left := WATCHED
		while left > 0.0 and seen.size() < (part[1] as Array).size() + 1:
			_move(routine, STEP)
			left -= STEP
			_probe(routine, "part %s step %d" % [part[0], routine.step], found, worst)
			if routine.steps() != part[1] or routine.phase != VillagerRoutine.Phase.STAY:
				continue
			seen[routine.step] = true
			if routine.step == 0 and seen.size() == (part[1] as Array).size():
				seen["round"] = true
			_measure_hands(routine, worst)
		for i in (part[1] as Array).size():
			if not seen.has(i):
				never.append("%s:%d" % [part[0], i])
	var seats := _seats(routine, parts)
	var lost := []
	if routine.person.has("home"):
		for i in routine.steps().size():
			if routine.steps()[i].has("take") or routine.steps()[i].has("leave"):
				continue
			var wait := WATCHED
			while wait > 0.0 and (routine.step != i or routine.phase != VillagerRoutine.Phase.STAY):
				_move(routine, STEP)
				wait -= STEP
			routine.go_home(true)
			var left := WAY_HOME
			while not routine.at_home and left > 0.0:
				_move(routine, STEP)
				left -= STEP
				if not routine.at_home:
					_probe(routine, "home from %d" % i, found, worst)
			if not routine.at_home:
				lost.append(i)
			routine.come_out()
	print(
		(
			"CHECK %s: floor gap %.3f %s, hands %.2f %s, touches %s, never %s, lost %s, seats %s"
			% [
				routine.name,
				worst["floor"],
				worst["where"],
				worst["hands"],
				worst["who"],
				found,
				never,
				lost,
				seats
			]
		)
	)


## The seats that are not as high as "sit" says: [part, step, height of the seat over the floor].
func _seats(routine: VillagerRoutine, parts: Array) -> Array:
	var wrong := []
	for p in parts.size():
		var steps: Array = parts[p][1]
		for i in steps.size():
			if not steps[i].has("sit"):
				continue
			var at := Vector2(steps[i]["at"][0], steps[i]["at"][1])
			routine._floor = routine._height_of(steps[i]["at"], steps[i].get("by", ""))
			var low := routine._before_seat(steps[i]).y
			var top := _ground.floor_at(Vector3(at.x, low, at.y), 0.8, 0.3)
			if (
				not is_nan(top)
				and top > low + 0.05
				and absf(top - low - float(steps[i]["sit"])) > 0.03
			):
				wrong.append([p, i, snappedf(top - low, 0.01)])
	return wrong


## Adds to `found` what the person bumps into here, to `worst` how far the feet are off.
func _probe(routine: VillagerRoutine, moment: String, found: Dictionary, worst: Dictionary) -> void:
	var at := routine.villager.global_position
	# Who works stands against the bench.
	if routine.phase == VillagerRoutine.Phase.WALK:
		for body in _ground.blocked_by(at):
			var key := "%s %s" % [body, moment]
			if not found.has(key):
				found[key] = Vector2(at.x, at.z).snappedf(0.1)
	if routine.phase != VillagerRoutine.Phase.WALK:
		return
	var height := _ground.floor_at(at, VillagerRoutine.FLOOR_UP, 1.0)
	if not is_nan(height):
		if absf(at.y - height) > worst["floor"]:
			worst["floor"] = absf(at.y - height)
			worst["where"] = "%s %s" % [moment, at.snappedf(0.1)]


## How much farther than the arms go the point of work is.
func _measure_hands(routine: VillagerRoutine, worst: Dictionary) -> void:
	var work: Variant = routine._work_point()
	if work == null or routine._handled:
		return
	var spot := routine.villager.work_spot(routine._clip())
	var gap := (work as Vector3) - routine.villager.position - routine.villager.basis * spot
	if gap.length() > worst["hands"]:
		worst["hands"] = gap.length()
		worst["who"] = "%s %s" % [routine._clip(), work]


## Every walk of a day: from each step to the next, from each to the next part, to the door.
func _roads() -> void:
	var walks := []
	for routine in _wanted():
		var person := routine.person
		var parts := _parts(person)
		var places := []
		for p in parts.size():
			var steps: Array = parts[p][1]
			for i in steps.size():
				if steps[i].has("at"):
					places.append([p, i])
		var pairs := []
		for n in places.size():
			var here: Array = places[n]
			var same := places.filter(func(o: Array) -> bool: return o[0] == here[0])
			var next: Array = same[(same.find(here) + 1) % same.size()]
			pairs.append([here, next])
			var later := places.filter(func(o: Array) -> bool: return o[0] == here[0] + 1)
			if not later.is_empty():
				pairs.append([here, later[0]])
			if person.has("home"):
				pairs.append([here, "home"])
		if person.has("home") and not places.is_empty():
			pairs.append(["home", places[0]])
		for pair: Array in pairs:
			var from := _place(routine, parts, pair[0])
			var to := _place(routine, parts, pair[1])
			var road := _ground.road(from, to)
			if road.is_empty():
				print("NO ROAD %s %s %s -> %s %s" % [person["id"], pair[0], from, pair[1], to])
			var points := []
			for at in road:
				points.append([snappedf(at.x, 0.01), snappedf(at.z, 0.01), snappedf(at.y, 0.01)])
			walks.append({"id": person["id"], "from": pair[0], "to": pair[1], "road": points})
	var path := "%s/%s_roads.json" % [_out, _land]
	FileAccess.open(path, FileAccess.WRITE).store_string(JSON.stringify(walks))
	print("ROADS %d in %s" % [walks.size(), path])


## Where a step or the door is, on its floor.
func _place(routine: VillagerRoutine, parts: Array, which: Variant) -> Vector3:
	var data: Dictionary = {} if which is String else parts[which[0]][1][which[1]]
	var at: Array = routine.person["home"] if which is String else data["at"]
	var flat := Vector2(at[0], at[1])
	if data.has("sit"):
		# One walks to the front of the seat.
		flat += Vector2(data["face"][0] - at[0], data["face"][1] - at[1]).normalized() * 0.45
	var y := float(at[2]) if at.size() > 2 else _world.height_at(flat.x, flat.y)
	var height := _ground.floor_at(Vector3(flat.x, y, flat.y))
	return Vector3(flat.x, y if is_nan(height) else height, flat.y)


## `area` is "x,z,radius" and maybe ",y": the floor nearest to that height, or the highest.
func _scan(area: String) -> void:
	var numbers := area.split_floats(",")
	var centre := Vector2(numbers[0], numbers[1])
	var radius := numbers[2]
	var cell := 0.25
	var count := ceili(radius * 2.0 / cell)
	var scale := maxi(1, 1000 / count)
	var level := numbers[3] if numbers.size() > 3 else _world.height_at(centre.x, centre.y)
	var image := Image.create(count, count, false, Image.FORMAT_RGB8)
	var bodies := {}
	for i in count:
		for j in count:
			var x := centre.x - radius + i * cell
			var z := centre.y - radius + j * cell
			var height := _ground.floor_at(Vector3(x, level, z), 1.9, 4.0)
			if is_nan(height):
				image.set_pixel(i, j, Color(0.2, 0.25, 0.4))
				continue
			var tone: Color = HEIGHTS[0].lerp(
				HEIGHTS[1], clampf((height - level) / 4.0 + 0.5, 0, 1)
			)
			var hits := _ground.blocked_by(Vector3(x, height, z))
			for hit in hits:
				var entry: Array = bodies.get_or_add(hit, [x, x, z, z, height, 0])
				entry[0] = minf(entry[0], x)
				entry[1] = maxf(entry[1], x)
				entry[2] = minf(entry[2], z)
				entry[3] = maxf(entry[3], z)
				entry[5] += 1
			image.set_pixel(i, j, Color(0.75, 0.25, 0.2) if not hits.is_empty() else tone)
	for i in count:
		for line in range(0, count, roundi(5.0 / cell)):
			image.set_pixel(i, line, image.get_pixel(i, line).darkened(0.35))
			image.set_pixel(line, i, image.get_pixel(line, i).darkened(0.35))
	image.resize(count * scale, count * scale, Image.INTERPOLATE_NEAREST)
	image.save_png("%s/%s_scan.png" % [_out, _land])
	var text := PackedStringArray(
		[
			(
				"x from %.1f (left) to %.1f, z from %.1f (top) to %.1f; a line every 5 m; red: no room"
				% [centre.x - radius, centre.x + radius, centre.y - radius, centre.y + radius]
			)
		]
	)
	for body: String in bodies:
		var e: Array = bodies[body]
		text.append(
			"%s  x %.1f..%.1f  z %.1f..%.1f  floor %.2f" % [body, e[0], e[1], e[2], e[3], e[4]]
		)
	text.append("THINGS (name, where it stands, size)")
	for node in _world.find_children("*", "Node3D", true, false):
		var thing := node as Node3D
		var at := thing.global_position
		if Vector2(at.x, at.z).distance_to(centre) > radius or thing is VillagerRoutine:
			continue
		var is_piece := thing.scene_file_path != "" or thing is StaticBody3D
		if is_piece:
			text.append(
				(
					"%s  (%.2f, %.2f, %.2f)  yaw %.0f"
					% [thing.name, at.x, at.y, at.z, thing.global_rotation_degrees.y]
				)
			)
	FileAccess.open("%s/%s_scan.txt" % [_out, _land], FileAccess.WRITE).store_string(
		"\n".join(text)
	)
	print("SCAN %s/%s_scan.png" % [_out, _land])


func _people(routine: VillagerRoutine) -> void:
	for part: Array in _parts(routine.person):
		routine.follow_hour(float(part[0]) + 0.01, true)
		var count: int = (part[1] as Array).size()
		for i in count:
			var left := WATCHED
			while left > 0.0 and (routine.step != i or routine.phase != VillagerRoutine.Phase.STAY):
				_move(routine, STEP)
				left -= STEP
			# To the moment when the hands are on the work.
			var clip := routine._clip()
			var at := float(Villager.work_of(clip).get("at", 0.5))
			var length := routine.villager.animator.get_animation(clip).length
			while routine.villager.animator.current_animation == String(clip):
				if absf(routine.villager.animator.current_animation_position - at * length) < STEP:
					break
				routine.villager.animator.advance(STEP)
			_frame(routine)
			await _shot("%s/%s_%s_%d.png" % [_out, routine.person["id"], part[0], i], 30, SEEN)


func _strip(routine: VillagerRoutine) -> void:
	_pass(1.0)
	_frame(routine)
	for i in 6:
		_move(routine, 0.25)
		await _shot("%s/%s_strip_%02d.png" % [_out, routine.person["id"], i], 10, SEEN)


## In front of the person, from the first side where nothing hides them.
func _frame(routine: VillagerRoutine) -> void:
	var at := routine.villager.global_position
	var body := (routine.villager.get_node("Body") as AnimatableBody3D).get_rid()
	for far: float in [2.6, 1.9, 3.4]:
		for side: float in SIDES:
			var turn := routine.villager.global_rotation.y + side
			var eye := at + Vector3(sin(turn) * far, 1.6, cos(turn) * far)
			eye.y = maxf(eye.y, _world.height_at(eye.x, eye.z) + 1.2)
			_camera.look_at_from_position(eye, at + Vector3.UP * 0.8)
			if _sees(eye, at + Vector3.UP * 0.9, body) and _sees(at + Vector3.UP * 1.3, eye, body):
				return


## Nothing between two points, looked for from the first: from inside a wall it is not seen.
func _sees(from: Vector3, to: Vector3, but: RID) -> bool:
	var ray := PhysicsRayQueryParameters3D.create(from, to)
	ray.exclude = [but]
	return _world.get_world_3d().direct_space_state.intersect_ray(ray).is_empty()


func _views(suffix: String) -> void:
	var number := 1
	for view: Dictionary in _look["views"]:
		_camera.look_at_from_position(_over_ground(view["eye"]), _over_ground(view["target"]))
		await _shot("%s/%s_%d%s.png" % [_out, _land, number, suffix], 10, SEEN_VIEW)
		number += 1


## [x, metres over the ground, z]; with a fourth number the height is over that Y.
func _over_ground(point: Array) -> Vector3:
	var x := float(point[0])
	var z := float(point[2])
	var ground := float(point[3]) if point.size() > 3 else _world.height_at(x, z)
	return Vector3(x, ground + float(point[1]), z)


func _shot(path: String, settle: int, seen: float) -> void:
	# The terrain and the plants follow the camera late, the light goes on, the hands get there.
	await _frames(settle)
	_world.apply_preset(_look["preset"])
	# As in the game, but the Compatibility renderer turns the glow into a dark frame.
	_world.environment.glow_enabled = (
		RenderingServer.get_current_rendering_method() == "forward_plus"
	)
	NearStage.plain_sky(_world.environment)
	var centres: Array[Vector3] = [_camera.global_position]
	NearStage.keep(_world, centres, seen)
	var before := _world.get_node_or_null("PlainGround")
	if before != null:
		before.free()
	NearStage.plain_ground(_world, _camera.global_position, seen * 2.0)
	RenderingServer.render_loop_enabled = true
	await _frames(2)
	RenderingServer.render_loop_enabled = false
	get_viewport().get_texture().get_image().save_png(path)
	print("saved %s at %d s" % [path, Time.get_ticks_msec() / 1000])
