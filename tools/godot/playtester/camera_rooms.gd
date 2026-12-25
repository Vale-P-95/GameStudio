## Plays every furnished room behind the doors of a land with the eye on the camera: walks between
## the farthest corners of the floor looking around, and turns the view on the spot in each.
## The way through the doors is that of the survey of the rooms; what that survey reports about
## doors and furniture is thrown away here.
extends "res://tools/godot/playtester/room_survey.gd"

const CameraMeter := preload("res://tools/godot/playtester/camera_meter.gd")
const CameraGaze := preload("res://tools/godot/playtester/camera_gaze.gd")
const VisualIndex := preload("res://tools/godot/playtester/visual_index.gd")

## Corners visited in a room.
const CORNERS := 6
## Ticks of a whole turn on the spot, and the heights of the view it is done at (rad).
const TURN_TICKS := 150
const PITCHES: Array[float] = [-0.21, -0.6, 0.15]
const PHASE := "interni"

var _meter: CameraMeter
var _gaze := CameraGaze.new()
var _outdoors: VisualIndex
## {which, of how many}: only that share of the rooms is played.
var _share: Array[int] = [1, 1]


func _init(
	world: StillmereWorld, meter: CameraMeter, outdoors: VisualIndex, share: Array[int]
) -> void:
	super(world, FindingBook.new())
	_meter = meter
	_outdoors = outdoors
	_share = share


func _measure(room: StringName, _from: StringName) -> void:
	var exits: Dictionary = {}
	_measured[room] = exits
	await _rest()
	var origin := _origin()
	var size: Array = _rooms[String(room)]["size"]
	var half := Vector2(float(size[0]), float(size[1])) * 0.5
	var area := Rect2(Vector2(origin.x, origin.z) - half, half * 2.0)
	var flood := _flood()
	flood.fill(
		_free_start(_hero.global_position), area, ROOM_CELL, _hero.stats.step_height, ROOM_DROP
	)
	for way: Area3D in _room_node().find_children("Exit_*", "Area3D", false, false):
		var at := _nearest(flood, way)
		exits[_target(way)] = (
			flood.spots[at] - origin
			if at >= 0
			else way.global_position - Vector3.UP * CHEST - origin
		)
	if flood.spots.is_empty() or _measured.size() % _share[1] != _share[0] % _share[1]:
		return
	var index := VisualIndex.new()
	index.build(_room_node(), [])
	_meter.use_index(index)
	_meter.ground = Callable()
	_meter.extra = {"room": String(room), "origin": _numbers(origin)}
	_meter.begin(PHASE, String(room))
	var last := 0
	for corner in corners_of(flood.spots, CORNERS):
		await _look_around(flood, last, corner)
		last = corner
	_hero.input.move = Vector2.ZERO
	_meter.begin("", "")
	_meter.extra = {}
	_meter.use_index(_outdoors)
	_meter.ground = _world.height_at


## Walks to the corner along the floor and turns the view there.
func _look_around(flood: FloorFlood, _from: int, corner: int) -> void:
	# The floor knows only the ways from the start: she begins each of them there.
	await _stand(flood.spots[0])
	_meter.skip()
	_gaze.restart()
	var line := flood.way_to(corner)
	var next := 0
	for i in 900:
		while next < line.size() - 1 and _flat_gap(line[next]) < 0.35:
			next += 1
		if _flat_gap(line[-1]) < 0.3:
			break
		var way := _hero.global_position.direction_to(line[next]) * Vector3(1.0, 0.0, 1.0)
		if way.length() < 0.01:
			way = Vector3.FORWARD
		var look := _gaze.next(MovementMath.yaw_of(way))
		_hero.camera_rig.yaw = look["yaw"]
		_hero.camera_rig.pitch = look["pitch"]
		var stick := way.normalized().rotated(Vector3.UP, -float(look["yaw"]))
		_hero.input.move = Vector2(stick.x, stick.z) * 0.7
		await _tree.physics_frame
	_hero.input.move = Vector2.ZERO
	var start := _hero.camera_rig.yaw
	for pitch in PITCHES:
		for i in TURN_TICKS:
			_hero.camera_rig.yaw = start + TAU * smoothstep(0.0, 1.0, float(i) / TURN_TICKS)
			_hero.camera_rig.pitch = move_toward(_hero.camera_rig.pitch, pitch, 0.03)
			await _tree.physics_frame


## The spots farthest from one another, the first one farthest from the start.
static func corners_of(spots: PackedVector3Array, count: int) -> PackedInt32Array:
	var gaps := PackedFloat32Array()
	for spot in spots:
		gaps.append(spot.distance_to(spots[0]))
	var out := PackedInt32Array()
	while out.size() < mini(count, spots.size()):
		var best := 0
		for i in gaps.size():
			if gaps[i] > gaps[best]:
				best = i
		if gaps[best] < 0.5 and not out.is_empty():
			break
		out.append(best)
		for i in gaps.size():
			gaps[i] = minf(gaps[i], spots[i].distance_to(spots[best]))
	return out


func _flat_gap(to: Vector3) -> float:
	var gap := to - _hero.global_position
	return Vector2(gap.x, gap.z).length()
