## Measures the stairs inside the furnished rooms: how steep they are, how much room Wren has at
## their sides, over her head and before the first step, and how far from her the camera can stand.
## It reads the flights from "stairs" of interiors.json and builds only the rooms that have some,
## so it takes less than a minute and needs no land.
##
##   godot --headless --path . -s res://tools/godot/stairs_check.gd            all the rooms
##   godot --headless --path . -s res://tools/godot/stairs_check.gd -- dyer    these rooms only
extends SceneTree

## Limits: slope (deg), then clear width, head room, room before the first step, camera arm (m).
## Wren is 0.70 wide and 1.70 tall.
const STEEPEST := 44.95
## The same where she walks past the top: a steeper one stops her against the floor above.
const STEEPEST_ON := 44.0
const NARROWEST := 0.84
const LOWEST := 1.75
const SHORTEST := 0.9
const NEAREST := 1.0
const TALL := 1.7
## Size of the area of a way through (see InteriorRoom.exit_size).
const WAY := Vector3(1.1, 2.0, 1.1)
const RADIUS := 0.35
## What is over her head is looked for from here (m).
const CHIN := 1.2
## Distance between two measures along a flight (m).
const PACE := 0.15
## The rays look this far (m).
const REACH := 4.0
const ARM := 2.4
const PIVOT := 1.6
const PITCH := -0.21
const DRAWN := 128
## How far from the first step she may stand before going up (m).
const STANDS: Array[float] = [0.05, 0.2, 0.35]
## Heights over the steps where the width is measured (m).
const SIDES: Array[float] = [0.6, 1.0, 1.4]

var _space: PhysicsDirectSpaceState3D
var _faults := 0


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var data := InteriorRoom.load_data()
	var only := OS.get_cmdline_user_args()
	var rooms: Dictionary = data["rooms"]
	var flights := 0
	for id: String in rooms:
		var stairs: Array = rooms[id].get("stairs", [])
		if stairs.is_empty() or (not only.is_empty() and not only.has(id)):
			continue
		var room := InteriorRoom.new()
		root.add_child(room)
		if not room.build(StringName(id), data):
			print("-- ", id, ": model missing")
			room.free()
			continue
		await physics_frame
		await physics_frame
		_space = room.get_world_3d().direct_space_state
		for i in stairs.size():
			if float(stairs[i][1][1]) - float(stairs[i][0][1]) < 0.1:
				continue
			flights += 1
			_flight(id, i, stairs, rooms[id])
		room.free()
		await physics_frame
	print("STAIRS ", flights, " faults ", _faults)
	quit()


func _flight(id: String, index: int, stairs: Array, data: Dictionary) -> void:
	var foot := _at(stairs[index][0])
	var top := _at(stairs[index][1])
	var flat := Vector3(top.x - foot.x, 0.0, top.z - foot.z)
	var along := flat.normalized()
	var side := along.cross(Vector3.UP)
	var slope := rad_to_deg(atan2(top.y - foot.y, flat.length()))
	var wide := INF
	var head := INF
	var low_at := 0.0
	var near_at := 0.0
	var arm := INF
	var ceiling := InteriorVisits.camera_top_of(data)
	var steepest := STEEPEST
	if index == stairs.size() - 1 and not _leaves(top, data["exits"]):
		steepest = STEEPEST_ON
	var count := ceili(flat.length() / PACE)
	for i in count + 1:
		var spot := foot.lerp(top, float(i) / count)
		if _leaves(spot, data["exits"]):
			break
		for high in SIDES:
			var from := spot + Vector3.UP * high
			wide = minf(wide, _free(from, side, 1) + _free(from, -side, 1))
		for off: float in [-0.12, 0.0, 0.12]:
			var chin := spot + side * off + Vector3.UP * CHIN
			var room_above := CHIN + _free(chin, Vector3.UP, 1 | DRAWN)
			if room_above < head:
				head = room_above
				low_at = spot.y
		var pivot := minf(PIVOT, ceiling - spot.y)
		pivot = minf(pivot, 0.5 + _free(spot + Vector3.UP * 0.5, Vector3.UP, 1 | DRAWN) - 0.23)
		# Whichever way she looks: a wall behind her is of no harm if the view has room elsewhere.
		var best := 0.0
		for way: Vector3 in [along, -along, side, -side]:
			var back := (way + Vector3.UP * tan(-PITCH)).normalized()
			best = maxf(best, minf(_free(spot + Vector3.UP * pivot, back, 1 | DRAWN), ARM))
		if best < arm:
			arm = best
			near_at = spot.y
	# A flight that goes on from a landing has its room before it on the flight below.
	var before := INF
	if index == 0:
		before = _before(foot, along, side)
	var faults := PackedStringArray()
	# Without a measure the way through is at the foot: nobody climbs this one.
	if slope > steepest and is_finite(wide):
		faults.append("steep")
	if wide < NARROWEST:
		faults.append("narrow")
	if head < LOWEST:
		faults.append("low")
	if before < SHORTEST:
		faults.append("no room before")
	if arm < NEAREST:
		faults.append("camera")
	_faults += 0 if faults.is_empty() else 1
	var line := "%s %s/%d slope %.0f width %.2f head %.2f (%.1f) before %.2f camera %.2f (%.1f) %s"
	var mark := "ok" if faults.is_empty() else "NO"
	print(
		line % [mark, id, index, slope, wide, head, low_at, before, arm, near_at, ", ".join(faults)]
	)


## A way through answers as soon as her body touches it: some at the foot of the stairs, the others
## before she is at the top.
func _leaves(spot: Vector3, exits: Array) -> bool:
	for exit: Dictionary in exits:
		var at := _at(exit["at"])
		var gap := (spot - at).abs()
		var half := WAY.x * 0.5 + RADIUS
		if gap.x < half and gap.z < half and spot.y + TALL > at.y and spot.y < at.y + WAY.y:
			return true
	return false


## Longest way her body can come from, straight on or from a side, to stand before the first step.
func _before(foot: Vector3, along: Vector3, side: Vector3) -> float:
	var body := CapsuleShape3D.new()
	body.radius = RADIUS - 0.03
	body.height = 1.4
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = body
	query.collision_mask = 1
	var best := 0.0
	for gap in STANDS:
		# The walls are hollow for the physics: past one of them she would stand in the open.
		if _free(foot + Vector3.UP * 1.1, -along, 1) < 2.0 * RADIUS + gap - 0.03:
			break
		for off: float in [0.0, -0.12, 0.12]:
			query.transform.origin = foot - along * (RADIUS + gap) + side * off + Vector3.UP * 1.1
			query.motion = Vector3.ZERO
			if not _space.intersect_shape(query, 1).is_empty():
				continue
			for way: Vector3 in [-along, side, -side]:
				query.motion = way * 1.5
				best = maxf(best, _space.cast_motion(query)[0] * 1.5)
	return best


func _free(from: Vector3, way: Vector3, mask: int) -> float:
	var ray := PhysicsRayQueryParameters3D.create(from, from + way * REACH, mask)
	ray.hit_from_inside = true
	var hit := _space.intersect_ray(ray)
	return REACH if hit.is_empty() else from.distance_to(hit["position"])


func _at(raw: Array) -> Vector3:
	return Vector3(raw[0], raw[1], raw[2])
