## Keeps the things the sea has taken, and spends on them only what is seen: in full the nearest few
## that the water moves, the others riding the waves, and nothing at all for what lies still.
class_name SeaDrift
extends Node3D

const KINDS := "res://src/levels/narrows_porto/data/galleggianti.json"
## Things worked out in full at once, and how far from who plays (m).
const MOST := 8
const NEAR := 22.0
## Farther than this (m) they stay where they are.
const SEEN := 70.0
## Seconds between two looks at who sleeps and who is near.
const LOOKS := 0.25
## Push of her body on a thing in her way (N), and her weight (kg).
const SHOVE := 220.0
const WREN := 62.0
## Blow (m/s) that throws the most water.
const SPLASHES := 4.0
## How hard the water turns things away from a place to keep clear (m/s), and from how far (m).
const STEERS := 0.45
const STEERS_FROM := 1.2

var sea: HarbourSea
var stream: SeaStream
var things: Array[DriftingBody] = []
var wren: Player
## Places where they would be in the way (x, z): the water turns what floats away from them.
var clear: Array[Rect2] = []

var _kinds: Dictionary
var _look_left := 0.0
var _eye := Vector3.INF


func set_up(in_sea: HarbourSea, with: SeaStream) -> void:
	sea = in_sea
	stream = with
	_kinds = JSON.parse_string(FileAccess.get_file_as_string(KINDS))


## Puts a thing of `kind` in the harbour; not `drawn`, only its body is there.
func drop(kind: String, at: Transform3D, drawn := false) -> DriftingBody:
	var thing := DriftingBody.new()
	var stuff := DriftStuff.from(_kinds[kind])
	thing.set_up(stuff, sea, stream)
	thing.name = kind.to_pascal_case()
	thing.transform = at
	if drawn:
		thing.add_child(DriftLooks.of(kind, stuff))
	add_child(thing, true)
	thing.look(at.origin)
	thing.struck.connect(_on_struck.bind(thing))
	things.append(thing)
	return thing


func _physics_process(delta: float) -> void:
	_look_left -= delta
	if _look_left <= 0.0:
		_look_left = LOOKS
		_choose()
	for thing in things:
		if thing.way == DriftingBody.Way.RIDING:
			if thing.global_position.distance_to(_eye) < SEEN:
				thing.ride(delta)
		if sea.stirred != null and thing.way != DriftingBody.Way.ASLEEP:
			thing.stir(sea.stirred)
	if wren != null:
		_meet_wren(delta)


## Who is worked out, who rides, who sleeps on.
func _choose() -> void:
	_eye = _watcher()
	var near := things.duplicate()
	near.sort_custom(
		func(a: DriftingBody, b: DriftingBody) -> bool:
			return (
				a.global_position.distance_squared_to(_eye)
				< b.global_position.distance_squared_to(_eye)
			)
	)
	var awake := 0
	for thing: DriftingBody in near:
		var far := thing.global_position.distance_to(_eye)
		thing.steered = _steer(thing.global_position)
		# The engine puts to sleep by itself what hardly moves; what others strike, it wakes.
		if thing.way == DriftingBody.Way.ASLEEP or thing.sleeping:
			if thing.sleeping and (far > SEEN or not thing.is_called()):
				continue
			thing.wake()
		if awake < MOST and far < NEAR:
			awake += 1
			if thing.way == DriftingBody.Way.RIDING:
				thing.wake()
		elif thing.way == DriftingBody.Way.FREE and (thing.is_afloat() or far > SEEN):
			thing.begin_ride()


## The shortest way out of the places to keep clear, as a speed.
func _steer(at: Vector3) -> Vector3:
	var spot := Vector2(at.x, at.z)
	for place in clear:
		var room := place.grow(STEERS_FROM)
		if not room.has_point(spot):
			continue
		var outs: Array[Vector2] = [
			Vector2(spot.x - room.position.x, 0.0),
			Vector2(spot.x - room.end.x, 0.0),
			Vector2(0.0, spot.y - room.position.y),
			Vector2(0.0, spot.y - room.end.y),
		]
		var best := outs[0]
		for out in outs:
			# Never toward a wall: there the bed stands higher than the sea.
			var to := spot - out - out.normalized()
			if out.length() < best.length() and sea.bed_at(to) < sea.level:
				best = out
		return Vector3(-best.x, 0.0, -best.y).normalized() * STEERS
	return Vector3.ZERO


func _watcher() -> Vector3:
	if wren != null:
		return wren.global_position
	var camera := get_viewport().get_camera_3d()
	return camera.global_position if camera != null else Vector3.ZERO


## She shoves what is in her way and weighs on what is under her feet.
func _meet_wren(delta: float) -> void:
	for i in wren.get_slide_collision_count():
		var hit := wren.get_slide_collision(i)
		var thing := hit.get_collider() as DriftingBody
		if thing == null:
			continue
		if thing.way != DriftingBody.Way.FREE:
			thing.wake()
		if hit.get_normal().y > 0.6:
			thing.load_at = hit.get_position()
			thing.load_mass = WREN
			continue
		var into := -hit.get_normal() * Vector3(1.0, 0.0, 1.0)
		var wants := Vector3(wren.input.move.x, 0.0, wren.input.move.y).length()
		if into.length() < 0.1 or wants < 0.1:
			continue
		thing.apply_impulse(into.normalized() * SHOVE * delta, hit.get_position() - thing.position)


func _on_struck(at: Vector3, speed: float, wet: bool, thing: DriftingBody) -> void:
	if not wet or at.distance_to(_eye) > NEAR:
		return
	var hard := clampf(speed / SPLASHES, 0.1, 1.0)
	if sea.splash != null:
		sea.splash.burst(at, hard, thing.linear_velocity)
	if sea.rings != null:
		sea.rings.add(at, 0.6 + hard)
