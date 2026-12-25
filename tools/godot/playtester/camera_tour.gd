## Plays a whole land with the eye on the camera: walks every path looking around, turns the view
## on the spot beside houses, trees and rocks, fights a stand-in foe there, aims, goes in and out of
## the water and through every room. The same land gives the same round, before and after a change.
##
## Usage: `var totals: Dictionary = await CameraTour.new(world, book).run(parts, share)`.
extends RefCounted

const FindingBook := preload("res://tools/godot/playtester/finding_book.gd")
const VisualIndex := preload("res://tools/godot/playtester/visual_index.gd")
const HeroDriver := preload("res://tools/godot/playtester/hero_driver.gd")
const Track := preload("res://tools/godot/playtester/track.gd")
const CameraMeter := preload("res://tools/godot/playtester/camera_meter.gd")
const CameraGaze := preload("res://tools/godot/playtester/camera_gaze.gd")
const CameraStation := preload("res://tools/godot/playtester/camera_station.gd")
const CameraRooms := preload("res://tools/godot/playtester/camera_rooms.gd")

const PARTS: Array[String] = ["walk", "turn", "fight", "aim", "shore", "rooms"]
## Metres of path between two stations, and most stations of a land.
const STATION_STEP := 9.0
const STATIONS := 24
## Solid things this near make a station worth stopping at (m).
const CROWDED := 4.5
## The water is looked for this far from a path (m).
const SHORE := 30.0

## With names here, only the doors that lead to these rooms.
var only_rooms := PackedStringArray()
var meter: CameraMeter

var _world: StillmereWorld
var _hero: Player
var _tree: SceneTree
var _index := VisualIndex.new()
var _driver: HeroDriver
var _gaze := CameraGaze.new()
var _station: CameraStation


func _init(world: StillmereWorld, book: FindingBook) -> void:
	_world = world
	_hero = world.player as Player
	_tree = world.get_tree()
	_index.build(world, [_hero, world.terrain])
	# What the walker finds about blocks and falls is the business of the other round.
	_driver = HeroDriver.new(world, FindingBook.new(), _index)
	_driver.gaze = _gaze.next
	_driver.interrupted.connect(_gaze.restart)
	meter = CameraMeter.new(_hero, book, _index)
	meter.ground = world.height_at
	meter.water = world.lake_surface_at
	world.add_child(meter)
	_driver.interrupted.connect(meter.skip)
	_station = CameraStation.new(_hero, meter)


## `ways` as the playtester lists them; `share` is [number, of how many], from 1.
func run(ways: Dictionary, parts: PackedStringArray, share: Array[int]) -> Dictionary:
	var names := ways.keys()
	var mine := {}
	for i in names.size():
		if i % share[1] == share[0] - 1:
			mine[names[i]] = ways[names[i]]
	var spots := _stations(mine)
	# The camera glides to Wren when a land opens.
	await _wait(90)
	if parts.has("walk"):
		await _walk(mine)
	for part: String in ["turn", "fight", "aim"]:
		if parts.has(part):
			for spot: Vector3 in spots:
				await _at_station(part, spot)
			print("camera %s: %d stations" % [part, spots.size()])
	if parts.has("shore"):
		await _go_to_shore(mine)
	if parts.has("rooms"):
		var rooms: Dictionary = await CameraRooms.new(_world, meter, _index, share).run(only_rooms)
		print("camera rooms: ", rooms)
	meter.finish()
	return meter.totals


func _walk(ways: Dictionary) -> void:
	for way_name: String in ways:
		var line: PackedVector2Array = ways[way_name]["line"]
		var back := line.duplicate()
		back.reverse()
		for pass_name: String in ["sentieri", "sentieri, sguardo avanti"]:
			_gaze.calm = pass_name != "sentieri"
			meter.begin(pass_name, way_name)
			var follow := _follow_way.bind(meter)
			_tree.physics_frame.connect(follow)
			await _driver.follow(way_name, back if _gaze.calm else line, ways[way_name]["height"])
			_tree.physics_frame.disconnect(follow)
		print("camera walked %s, %.0f s of play" % [way_name, meter.played / 60.0])
	_gaze.calm = false


func _follow_way(to: CameraMeter) -> void:
	var flat := _hero.velocity * Vector3(1.0, 0.0, 1.0)
	to.way = flat.normalized() if flat.length() > 1.0 else Vector3.ZERO


## Places along the paths with something solid near, spread over the land.
func _stations(ways: Dictionary) -> PackedVector3Array:
	var found: Array = []
	for way_name: String in ways:
		var track := Track.new(ways[way_name]["line"])
		var metre := 3.0
		while metre < track.length:
			var at := track.at(metre)
			metre += STATION_STEP
			var height: float = ways[way_name]["height"].call(at)
			if is_nan(height) or is_nan(_world.height_at(at.x, at.y)):
				continue
			var spot := Vector3(at.x, height, at.y)
			var near := _things_near(spot)
			if (
				near > 0
				and not found.any(
					func(f: Array) -> bool: return (f[1] as Vector3).distance_to(spot) < 5.0
				)
			):
				found.append([near, spot])
	# The most crowded first, then back in the order of the paths.
	var chosen := found.duplicate()
	chosen.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	chosen = chosen.slice(0, STATIONS)
	var out := PackedVector3Array()
	for one: Array in found:
		if chosen.has(one):
			out.append(one[1])
	return out


func _things_near(spot: Vector3) -> int:
	var count := 0
	for thing in _index.around(spot + Vector3.UP * 1.5, CROWDED):
		if thing.box.size.y > 1.2 and not VisualIndex.is_soft(thing):
			count += 1
	return count


func _at_station(part: String, spot: Vector3) -> void:
	if not await _driver.place(Vector2(spot.x, spot.z), spot.y):
		return
	await _wait(12)
	await _station.play(part, "")


## Into the water and out again wherever a path comes near it, with the view low.
func _go_to_shore(ways: Dictionary) -> void:
	var done := PackedVector3Array()
	for way_name: String in ways:
		var track := Track.new(ways[way_name]["line"])
		var metre := 0.0
		while metre < track.length and done.size() < 12:
			var at := track.at(metre)
			metre += 15.0
			var wet := _water_near(at)
			if not wet.is_finite():
				continue
			var spot := Vector3(at.x, 0.0, at.y)
			if Array(done).any(func(o: Vector3) -> bool: return o.distance_to(spot) < 40.0):
				continue
			done.append(spot)
			await _wade(way_name, at, wet)
	print("camera shore: %d places" % done.size())


func _wade(way_name: String, dry: Vector2, wet: Vector2) -> void:
	if not await _driver.place(dry, NAN):
		return
	meter.begin("bordo dell'acqua", way_name)
	var rig := _hero.camera_rig
	for goal: Vector2 in [wet, dry]:
		for i in 420:
			var to := Vector3(
				goal.x - _hero.global_position.x, 0.0, goal.y - _hero.global_position.z
			)
			if to.length() < 1.0:
				break
			var look := _gaze.next(MovementMath.yaw_of(to))
			rig.yaw = look["yaw"]
			rig.pitch = 0.1 + 0.3 * sin(i / 60.0 * 1.3)
			var stick := to.normalized().rotated(Vector3.UP, -rig.yaw)
			_hero.input.move = Vector2(stick.x, stick.z)
			await _tree.physics_frame
	_hero.input.move = Vector2.ZERO
	meter.begin("", "")


## The nearest spot with a metre of water, in sixteen directions, or INF.
func _water_near(at: Vector2) -> Vector2:
	for far: float in [6.0, 12.0, 20.0, SHORE]:
		for i in 16:
			var spot := at + Vector2.RIGHT.rotated(TAU * i / 16.0) * far
			var bed := _world.height_at(spot.x, spot.y)
			if is_nan(bed):
				continue
			var surface := _world.lake_surface_at(Vector3(spot.x, bed, spot.y))
			if not is_nan(surface) and surface - bed > 1.0:
				return spot
	return Vector2.INF


func _wait(ticks: int) -> void:
	for i in ticks:
		await _tree.physics_frame
