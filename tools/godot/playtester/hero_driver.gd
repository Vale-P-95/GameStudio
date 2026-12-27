## Plays Wren with her own controller: follows a path, crosses open ground, notices when she does
## not advance, tries what a player would try to get free, and writes down where it went wrong.
extends RefCounted

## The tool itself is about to keep the game busy, or has moved Wren: not a time to measure.
signal interrupted

const FindingBook := preload("res://tools/godot/playtester/finding_book.gd")
const VisualIndex := preload("res://tools/godot/playtester/visual_index.gd")
const Track := preload("res://tools/godot/playtester/track.gd")
const FloorFlood := preload("res://tools/godot/playtester/floor_flood.gd")

const NEAR := 0.8
## More than this in one tick is not a step: a scene of the land has moved her (m).
const CARRIED := 8.0
const LOOK_AHEAD := 1.6
## No advance of STEP metres in this many ticks: she is stuck.
const PATIENCE := 75
const STEP := 0.4
## A climb or a pull up is not a wall: more time (ticks).
const PATIENCE_MOVING := 420
## This far under the ground she has fallen through it (m).
const UNDER := 1.2
## This far under nobody needs to ask the surface (m).
const FAR_UNDER := 6.0
## Landing faster than this hurts: 13 m/s is a fall of some 7 m.
const HARD_FALL := 13.0
## Ways out tried on a path: [side of the step, seconds, jump, severity when it works].
const WAYS := [
	[1.0, 0.5, false, FindingBook.Severity.MINOR],
	[-1.0, 0.5, false, FindingBook.Severity.MINOR],
	[1.0, 1.2, false, FindingBook.Severity.MEDIUM],
	[-1.0, 1.2, false, FindingBook.Severity.MEDIUM],
	[0.0, 0.0, true, FindingBook.Severity.MEDIUM],
	[1.0, 0.6, true, FindingBook.Severity.MEDIUM],
	[-1.0, 0.6, true, FindingBook.Severity.MEDIUM],
	[1.0, 2.5, false, FindingBook.Severity.MEDIUM],
	[-1.0, 2.5, false, FindingBook.Severity.MEDIUM],
]
## A longer way round is looked for this far from the obstacle, on a grid of this size (m).
const ROUND_REACH := 30.0
const ROUND_CELL := 0.4
## Where the path may be met again after the obstacle (m).
const ROUND_MEETS: Array[float] = [4.0, 6.0, 8.0, 10.0, 13.0, 16.0, 20.0]
## Farther from the path than this, a way round is a defect of its own (m).
const ROUND_LONG := 12.0
## Pressed into a wall there is no floor around her: the way round is also tried from this far
## back along the path (m).
const ROUND_BACKS: Array[float] = [0.0, 4.0, 8.0, 14.0]
## A path that ends against something has brought her there: its last metres are not a block.
const LAST_METRES := 4.0
const HERO_RADIUS := 0.35
const HERO_TALL := 1.7
const HERO_STEP := 0.35
const HERO_DROP := 1.0
## This far under the way she is no longer on it (m).
const OFF_FLOOR := 1.0
## Farther than this from the path she is no longer walking along it (m).
const OFF_LINE := 6.0
## A deck up to this far over the line of the path is the one to walk on (m).
const DECK := 2.4
## Getting this far from a corner means that she is not trapped (m).
const FREE := 3.0

var walked := 0.0
var ticks := 0
## Where the player looks while she walks: takes the yaw of the way, gives {yaw, pitch}. Without it
## the view turns toward the way, as one does who only wants to get there.
var gaze := Callable()
## Where she is going, for the report of an error met on the way.
var label := ""

var _world: StillmereWorld
var _hero: Player
var _book: FindingBook
var _index: VisualIndex
var _tree: SceneTree
var _last := Vector3.ZERO
var _in_state := 0
var _state := Player.State.MOVE
var _last_move := Player.State.MOVE
var _carried := false
var _fell_trying := false


func _init(world: StillmereWorld, book: FindingBook, index: VisualIndex) -> void:
	_world = world
	_hero = world.player as Player
	_book = book
	_index = index
	_tree = world.get_tree()
	_hero.read_device_input = false
	_hero.landed.connect(_on_landed)


## Walks a path from end to end. `height` gives the height of the way at a spot, or NAN.
func follow(path: String, line: PackedVector2Array, height: Callable) -> void:
	label = path
	var track := Track.new(line)
	var best := await _place_on(track, 0.0, height)
	var mark := best
	var still := 0
	while best < track.length - NEAR:
		var turn := track.turn_after(best, LOOK_AHEAD)
		if turn < INF and _flat().distance_to(track.at(turn)) < NEAR:
			best = turn + 0.01
		_steer(track.at(minf(best + LOOK_AHEAD, turn)))
		await _tick()
		best = maxf(best, minf(_metre_on(track, best, 3.0), turn))
		if _carried:
			best = await _place_on(track, best + 3.0, height)
			mark = best
			still = 0
			continue
		if best - mark > STEP:
			mark = best
			still = 0
			continue
		still += 1
		if _fell_under():
			best = await _place_on(track, best + 3.0, height)
		elif still > (PATIENCE_MOVING if _is_climbing() else PATIENCE):
			best = await _get_past(track, best, height)
		else:
			continue
		mark = best
		still = 0
	_stop()


## Crosses open ground from spot to spot. Walls are fine here; a place with no way out is not.
func wander(spots: PackedVector2Array) -> void:
	label = "fuori strada"
	await place(spots[0], NAN)
	for i in range(1, spots.size()):
		var goal := spots[i]
		if i % 50 == 0:
			print("off road %d of %d, %.1f km" % [i, spots.size(), walked / 1000.0])
		if _flat().distance_to(spots[i - 1]) > 40.0:
			await place(spots[i - 1], NAN)
		var closest := _flat().distance_to(goal)
		var still := 0
		while closest > 2.0:
			_steer(goal)
			await _tick()
			var now := _flat().distance_to(goal)
			if now < closest - STEP:
				closest = now
				still = 0
				continue
			still += 1
			if _fell_under():
				await place(goal, NAN)
				break
			if still > PATIENCE:
				if not await _breaks_free():
					_report_trap()
					await place(goal, NAN)
				break
	_stop()


## Walks out of the land at `from`: is there something that keeps her in the world?
func leave_land(from: Vector2, outward: Vector2) -> void:
	label = "bordo della mappa"
	if not await place(from, NAN):
		return
	var edge := _world.layout.terrain_size() * 0.5
	for i in 420:
		_steer(_flat() + outward * 5.0)
		await _tick()
		var at := _hero.global_position
		if absf(at.x) > edge + 1.0 or absf(at.z) > edge + 1.0:
			_book.add(
				"bordo aperto",
				FindingBook.Severity.SERIOUS,
				Vector3(from.x, _world.height_at(from.x, from.y), from.y),
				"bordo",
				(
					"Al bordo della mappa niente ferma Wren: cade nel vuoto. Da verificare se "
					+ "ci si arriva a piedi: qui è stata messa vicino al bordo."
				),
				{},
				true
			)
			break
	_stop()


## Stands Wren at a spot, on the highest floor within reach of `height`. False if the spot is
## taken by something solid.
func place(at: Vector2, height: float) -> bool:
	_stop()
	interrupted.emit()
	var ground := _world.height_at(at.x, at.y)
	if is_nan(ground):
		return false
	var top := ground if is_nan(height) else maxf(ground, height)
	_hero.velocity = Vector3.ZERO
	_hero.global_position = Vector3(at.x, top + 0.6, at.y)
	_hero._set_state(Player.State.MOVE)
	# Terrain3D builds its collision around her a few frames later.
	for i in 10:
		_hero.velocity = Vector3.ZERO
		_hero.global_position = Vector3(at.x, top + 0.6, at.y)
		await _tree.physics_frame
	var ray := PhysicsRayQueryParameters3D.create(
		Vector3(at.x, top + DECK, at.y), Vector3(at.x, ground - 1.0, at.y), _hero.collision_mask
	)
	ray.exclude = [_hero.get_rid()]
	var hit := _space().intersect_ray(ray)
	if not hit.is_empty():
		top = (hit["position"] as Vector3).y
	_hero.global_position = Vector3(at.x, top + 0.05, at.y)
	_hero.reset_physics_interpolation()
	# The way down to here was not a fall, and old wounds are not of this place.
	_hero.traversal.forget_fall()
	_hero.health.reset()
	if _hero.camera_rig != null:
		_hero.camera_rig.snap()
	_carried = false
	_last = _hero.global_position
	return _is_free(_hero.global_position)


func position() -> Vector3:
	return _hero.global_position


## Puts her on the path at `metre`, or further on where there is room.
func _place_on(track: Track, metre: float, height: Callable) -> float:
	while metre < track.length:
		var at := track.at(metre)
		if await place(at, height.call(at)):
			return metre
		metre += 1.0
	return track.length


## Stuck on a path: tries the ways of a player and reports what it took.
func _get_past(track: Track, best: float, height: Callable) -> float:
	var stuck_at := _hero.global_position
	var floor_height: float = height.call(track.at(best))
	if stuck_at.y < floor_height - OFF_FLOOR:
		_book.add(
			"cade dal percorso",
			FindingBook.Severity.MEDIUM,
			Vector3(track.at(best).x, floor_height, track.at(best).y),
			label,
			(
				"Sul percorso %s Wren finisce %.1f m sotto il piano del sentiero e resta lì."
				% [label, floor_height - stuck_at.y]
			)
		)
		return await _place_on(track, best + 3.0, height)
	var wall := _wall_ahead(track.at(best + LOOK_AHEAD))
	interrupted.emit()
	_fell_trying = false
	for way: Array in WAYS:
		_hero.global_position = stuck_at
		_hero.velocity = Vector3.ZERO
		_hero.stamina.configure(_hero.stats)
		var got := await _try_way(track, best, way)
		if got > best + 1.2:
			var how := "aggirandolo" if not way[2] else "saltando"
			_book.add(
				"intralcio",
				way[3] if wall["node"] != "" else FindingBook.Severity.MINOR,
				stuck_at,
				label,
				(
					"Sul percorso %s Wren va a sbattere contro %s; si passa solo %s."
					% [label, wall["name"], how]
				),
				wall
			)
			return got
	var unseen: bool = wall["unseen"]
	var severity := FindingBook.Severity.CRITICAL
	var end := "non trova modo di passare"
	var again := best + 3.0
	var way_round := {}
	for back in ROUND_BACKS:
		var start := track.at(maxf(best - back, 0.0))
		var ground: float = height.call(start)
		var from := stuck_at if back == 0.0 else Vector3(start.x, ground, start.y)
		if way_round.is_empty() and not is_nan(ground):
			way_round = _way_round(track, best, from)
	if track.length - best < LAST_METRES:
		severity = FindingBook.Severity.MINOR
		end = "il sentiero finisce lì dentro"
	elif not way_round.is_empty():
		var far: float = way_round["far"]
		again = way_round["metre"]
		severity = FindingBook.Severity.MEDIUM
		if far > ROUND_LONG:
			severity = FindingBook.Severity.SERIOUS
		end = "per passare deve allontanarsi di %.0f m dal sentiero" % far
	elif wall["node"] == "":
		# Nothing in front of her: more likely the round went wrong than the land.
		severity = FindingBook.Severity.MEDIUM
	elif _fell_trying:
		severity = FindingBook.Severity.SERIOUS
		end = "girandogli intorno cade sotto il terreno: da provare a mano"
	_book.add(
		"muro invisibile" if unseen else "blocco",
		severity,
		stuck_at,
		label,
		"Sul percorso %s Wren si ferma contro %s e %s." % [label, wall["name"], end],
		wall
	)
	return await _place_on(track, again, height)


## The floor around an obstacle, when it leads back to the path: the metre where it meets it and
## how far from the path it goes. Empty when there is no such way.
func _way_round(track: Track, best: float, from: Vector3) -> Dictionary:
	var flood := FloorFlood.new(
		_world.get_world_3d().direct_space_state,
		StillmereWorld.LAYER_WORLD,
		[_hero.get_rid()],
		HERO_RADIUS,
		HERO_TALL
	)
	var reach := Vector2(ROUND_REACH, ROUND_REACH)
	var area := Rect2(Vector2(from.x, from.z) - reach, reach * 2.0)
	if not flood.fill(from, area, ROUND_CELL, HERO_STEP, HERO_DROP):
		return {}
	for ahead in ROUND_MEETS:
		var metre := best + ahead
		if metre > track.length:
			break
		var goal := track.at(metre)
		for i in flood.spots.size():
			if Vector2(flood.spots[i].x, flood.spots[i].z).distance_to(goal) > NEAR:
				continue
			var far := 0.0
			for spot in flood.way_to(i):
				far = maxf(far, track.distance_to(Vector2(spot.x, spot.z)))
			return {"metre": metre, "far": far}
	return {}


## The metre of the path she has reached, or `best` when she is not on it.
func _metre_on(track: Track, best: float, ahead: float) -> float:
	var metre := track.nearest(_flat(), best, best + ahead)
	return metre if track.at(metre).distance_to(_flat()) < OFF_LINE else best


func _try_way(track: Track, best: float, way: Array) -> float:
	var ahead := track.at(best + LOOK_AHEAD)
	var forward := _flat().direction_to(ahead)
	var side := Vector2(-forward.y, forward.x) * float(way[0])
	for i in int(float(way[1]) * 60.0):
		_steer(_flat() + (side + forward * 0.25) * 5.0)
		await _tick()
		if _fell_under():
			_fell_trying = true
			return best
	_hero.input.jump_pressed = way[2]
	var got := best
	for i in 90:
		_steer(track.at(got + LOOK_AHEAD))
		await _tick()
		if _fell_under():
			_fell_trying = true
			return best
		got = maxf(got, _metre_on(track, best, 6.0))
		if got > best + 1.5 and _hero.is_on_floor():
			break
	return got


## What stops her: name, node, and whether there is anything to see there.
func _wall_ahead(goal: Vector2) -> Dictionary:
	var feet := _hero.global_position
	var way := _flat().direction_to(goal)
	var forward := Vector3(way.x, 0.0, way.y)
	var motion := KinematicCollision3D.new()
	var from := _hero.global_transform.translated(Vector3.UP * 0.05)
	if not _hero.test_move(from, forward * 0.5, motion):
		return {"name": "qualcosa di non riconosciuto", "node": "", "unseen": false}
	var body := motion.get_collider() as Node
	if _is_terrain(body):
		return {"name": "un pendio troppo ripido", "node": "Terrain", "unseen": false}
	var point := motion.get_position()
	var chest := Vector3(feet.x, clampf(point.y, feet.y + 0.2, feet.y + 1.6), feet.z)
	var to_wall := (point - chest) * Vector3(1.0, 0.0, 1.0)
	var beyond := chest + to_wall.normalized() * (to_wall.length() + 0.9)
	var piece := ""
	# Slim beams need more than one ray, and one that comes back finds what she already stands in.
	for lift: float in [0.0, -0.35, 0.35]:
		var up := Vector3.UP * lift
		for ray: Array in [[chest, beyond], [beyond, chest]]:
			if piece == "":
				piece = _index.first_between(ray[0] + up, ray[1] + up)
	return {
		"name": "«%s»" % (piece if piece != "" else _readable(body)),
		"node": String(_world.get_path_to(body)),
		"unseen": piece == "",
		"contact": [snappedf(point.x, 0.01), snappedf(point.y, 0.01), snappedf(point.z, 0.01)],
	}


## The first name on the way up that was not made by the engine.
func _readable(node: Node) -> String:
	var at := node
	while at != null and at != _world:
		if not String(at.name).begins_with("@") and not at is CollisionShape3D:
			return String(at.name)
		at = at.get_parent()
	return String(node.name)


## Eight directions, with a jump: true when one of them leads away.
func _breaks_free() -> bool:
	var corner := _hero.global_position
	for i in 8:
		_hero.global_position = corner
		_hero.velocity = Vector3.ZERO
		_hero.stamina.configure(_hero.stats)
		var way := Vector2.RIGHT.rotated(TAU * i / 8.0)
		for tick in 200:
			_steer(_flat() + way * 5.0)
			_hero.input.jump_pressed = tick % 40 == 39
			await _tick()
			if _fell_under():
				await place(Vector2(corner.x, corner.z), NAN)
				return true
			if _flat().distance_to(Vector2(corner.x, corner.z)) > FREE:
				return true
	_hero.global_position = corner
	return false


func _report_trap() -> void:
	var at := _hero.global_position
	var walls := PackedStringArray()
	for i in 8:
		var way := Vector2.RIGHT.rotated(TAU * i / 8.0)
		var wall_name: String = _wall_ahead(_flat() + way * 2.0)["name"]
		if not walls.has(wall_name):
			walls.append(wall_name)
	_book.add(
		"trappola",
		FindingBook.Severity.CRITICAL,
		at,
		"fuori strada",
		"Wren resta incastrata: da qui non esce né camminando né saltando (%s)." % ", ".join(walls)
	)


## True, with a line in the book, when she is under the ground and not in a cave.
func _fell_under() -> bool:
	var at := _hero.global_position
	var ground := _world.height_at(at.x, at.z)
	if is_nan(ground) or at.y > ground - UNDER or _hero.is_on_floor():
		return false
	# The height map answers by whole metres: beside a step only the real surface tells.
	if at.y > ground - FAR_UNDER and not _terrain_over(at, ground):
		return false
	_book.add(
		"caduta sotto il terreno",
		FindingBook.Severity.CRITICAL,
		Vector3(at.x, ground, at.z),
		label,
		(
			"Wren finisce sotto il terreno e cade (%s, ultima mossa %s)."
			% [label, Player.State.keys()[_last_move]]
		)
	)
	return true


func _terrain_over(at: Vector3, ground: float) -> bool:
	var top := Vector3(at.x, ground + 4.0, at.z)
	var ray := PhysicsRayQueryParameters3D.create(top, at + Vector3.UP * 0.4, 1, [_hero.get_rid()])
	for i in 8:
		var hit := _space().intersect_ray(ray)
		if hit.is_empty():
			return false
		if _is_terrain(hit["collider"]):
			return true
		ray.exclude += [hit["rid"]]
	return false


func _is_terrain(body: Object) -> bool:
	return body == null or body == _world.terrain or _world.terrain.is_ancestor_of(body as Node)


func _on_landed(speed: float) -> void:
	if speed > HARD_FALL and label != "":
		_book.add(
			"caduta alta",
			FindingBook.Severity.MEDIUM if label != "fuori strada" else FindingBook.Severity.MINOR,
			_hero.global_position,
			label,
			"Wren cade da circa %.0f m (%s)." % [speed * speed / 2.0 / 19.6, label]
		)


## One tick of the game, with the distance walked and the states she cannot leave.
func _tick() -> void:
	await _tree.physics_frame
	ticks += 1
	var at := _hero.global_position
	var step := at.distance_to(_last)
	if step > CARRIED:
		_carried = true
		_book.add(
			"spostata",
			FindingBook.Severity.MINOR,
			_last,
			label,
			"Una scena sposta Wren di %.0f m in un colpo (%s)." % [step, label]
		)
	if step < 1.0:
		walked += step
	_last = at
	_in_state = _in_state + 1 if _hero.state == _state else 0
	_state = _hero.state
	if _state != Player.State.MOVE:
		_last_move = _state
	if _in_state == 600 and _state != Player.State.MOVE and _state != Player.State.CLIMB:
		_book.add(
			"stato bloccato",
			FindingBook.Severity.CRITICAL,
			at,
			label,
			"Wren resta 10 secondi nello stato %s." % Player.State.keys()[_state]
		)
		_hero._set_state(Player.State.MOVE)


func _is_climbing() -> bool:
	return _hero.state != Player.State.MOVE


## Pushes the stick toward a spot, and turns the view that way as a player does.
func _steer(goal: Vector2) -> void:
	var way := _flat().direction_to(goal)
	var forward := Vector3(way.x, 0.0, way.y)
	var yaw := _hero.camera_yaw
	if _hero.camera_rig != null:
		if gaze.is_valid():
			var look: Dictionary = gaze.call(MovementMath.yaw_of(forward))
			yaw = look["yaw"]
			_hero.camera_rig.pitch = look["pitch"]
		else:
			yaw = lerp_angle(_hero.camera_rig.yaw, MovementMath.yaw_of(forward), 0.04)
		_hero.camera_rig.yaw = yaw
	var stick := forward.rotated(Vector3.UP, -yaw)
	_hero.input.move = Vector2(stick.x, stick.z)


func _stop() -> void:
	_hero.input.move = Vector2.ZERO


func _flat() -> Vector2:
	return Vector2(_hero.global_position.x, _hero.global_position.z)


func _space() -> PhysicsDirectSpaceState3D:
	return _hero.get_world_3d().direct_space_state


func _is_free(at: Vector3) -> bool:
	var query := PhysicsShapeQueryParameters3D.new()
	var capsule := (_hero.body_shape.shape as CapsuleShape3D).duplicate() as CapsuleShape3D
	capsule.radius -= 0.06
	capsule.height -= 0.5
	query.shape = capsule
	query.transform.origin = at + Vector3.UP * (capsule.height * 0.5 + 0.42)
	query.collision_mask = _hero.collision_mask
	query.exclude = [_hero.get_rid()]
	return _space().intersect_shape(query, 1).is_empty()
