## A thing the sea has taken: a cask, a crate, a plank, a sack of salt. Water holds up each part of
## it by what that part displaces, drags it along and gets inside it; the solid world, the other
## things and the sand are the physics engine's. Three ways to be, chosen by SeaDrift: worked out in
## full near who plays, riding the waves farther off, asleep when nothing can move it.
class_name DriftingBody
extends RigidBody3D

## It struck the water, or something hard, at this speed (m/s).
signal struck(at: Vector3, speed: float, wet: bool)

enum Way { FREE, RIDING, ASLEEP }

## Water that goes along with it (share of what it displaces), and resistance going through it.
const ADDED := 0.5
const DRAG := 0.9
## Weak friction of slow water (1/s), and of turning in it: plain and by speed.
const SLOW := 0.35
const TURNING := Vector2(1.1, 1.3)
## Rolling resistance on wet sand (share of its weight).
const SINKS := 0.13
## Slower than this (m/s, rad/s) for this long (s) it is still.
const STILL := 0.025
const STILL_FOR := 0.8
## Spring of a rope that holds it (1/s²), how soon it stops shaking (1/s) and the hardest it pulls
## (m/s²).
const ROPE_STIFF := 70.0
const ROPE_CALMS := 7.0
const ROPE_MOST := 40.0
## Ticks between two readings of the map of the sea.
const READS := 6
const HITS := 0.7
## As it rides it looks this far ahead for what is solid (m).
const AHEAD := 0.25

var stuff: DriftStuff
var sea: HarbourSea
var stream: SeaStream
var way := Way.FREE
## Share of it under water, and share of its hollow already full.
var wetted := 0.0
var flooded := 0.0
## Someone stands on it: where (in the world) and how heavy (kg). Read at each step, then gone.
var load_at := Vector3.ZERO
var load_mass := 0.0

## The ropes that hold it: where each is made fast (x, y, z) and how long it is (w), and where on it
## they are tied (from its middle).
var ties: Array[Vector4] = []
var tied_at := Vector3.ZERO
## Speed (m/s) at which the water here turns it away from where it would be in the way.
var steered := Vector3.ZERO

var _points: PackedVector3Array
## Half the height one point stands for (m).
var _half := 0.1
var _here := Color()
var _wind := Vector2.RIGHT
## The water around it now (height, slope along x and z), as last read, and what a step adds.
var _surface := Vector3.ZERO
var _last := Vector3.INF
var _goes := Vector3.ZERO
var _ticks := 0
var _still := 0.0
## Riding: how its middle stands over the water (m), and how it is turned on it.
var _over := 0.0
var _turned := Basis.IDENTITY
var _before := Vector3.ZERO
## Something solid is in its way as it rides.
var _stopped := false


func set_up(of: DriftStuff, in_sea: HarbourSea, with: SeaStream) -> void:
	stuff = of
	sea = in_sea
	stream = with
	_points = of.points()
	_half = of.half_height()
	_ticks = get_instance_id() % READS
	mass = of.mass
	custom_integrator = true
	can_sleep = true
	contact_monitor = true
	max_contacts_reported = 2
	center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	center_of_mass = Vector3.DOWN * of.low
	freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
	collision_layer = NarrowsZone.BODY_LAYER
	collision_mask = NarrowsPorto.WORLD_LAYER | NarrowsZone.BODY_LAYER
	var skin := PhysicsMaterial.new()
	skin.friction = of.grip
	skin.bounce = of.bounce
	physics_material_override = skin
	var hold := CollisionShape3D.new()
	hold.shape = of.shape()
	add_child(hold)


func look(at: Vector3) -> void:
	_here = sea.sea_at(Vector2(at.x, at.z))
	_wind = sea.blows()


## Height of the water over its middle and how it leans, from three readings around it.
func _plane(at: Vector3) -> Vector3:
	var reach := maxf(stuff.size.x, stuff.size.z) * 0.35
	var spot := Vector2(at.x, at.z)
	var a := sea.waves_over(spot + Vector2(reach, 0.0), _here, sea.time, _wind)
	var b := sea.waves_over(spot + Vector2(-reach, reach) * 0.866, _here, sea.time, _wind)
	var c := sea.waves_over(spot + Vector2(-reach, -reach) * 0.866, _here, sea.time, _wind)
	var back := (b + c) * 0.5
	var far := reach * 1.866
	return Vector3(
		sea.level + back + (a - back) * reach * 0.866 / far,
		(a - back) / far,
		(b - c) / (reach * 1.732)
	)


func _integrate_forces(state: PhysicsDirectBodyState3D) -> void:
	var delta := state.step
	_ticks += 1
	var at := state.transform * center_of_mass
	if _ticks % READS == 0:
		look(at)
	# The waves are read every other step, and go on alike in between.
	if _ticks % 2 == 0 or not _last.is_finite():
		var read := _plane(at)
		_goes = (read - _last) * 0.5 if _last.is_finite() else Vector3.ZERO
		_last = read
		_surface = read
	else:
		_surface += _goes
	var plane := _surface
	var basis := state.transform.basis
	# Each point holds up its share of the volume.
	var deep := maxf(plane.x - _here.a, 0.0)
	var wet := 0.0
	var push := Vector3.ZERO
	var torque := Vector3.ZERO
	var up := Vector3(-plane.y, 1.0, -plane.z).normalized()
	if deep > HarbourSea.FILM:
		for point in _points:
			var arm := basis * (point - center_of_mass)
			var top := plane.x + plane.y * arm.x + plane.z * arm.z - at.y - arm.y
			var share := clampf(top / (_half * 2.0) + 0.5, 0.0, 1.0)
			if share <= 0.0:
				continue
			wet += share
			torque += arm.cross(up) * share
			push += up * share
	wet /= _points.size()
	# The water that got in stands inside as high as outside, and holds nothing up.
	var lift := _holds(wet) / maxf(wet, 0.001) / _points.size()
	lift *= FloatingHull.WATER * FloatingHull.GRAVITY
	push *= lift
	torque *= lift
	# The water inside is carried by the water outside, but it has to be moved with the rest.
	var inside := stuff.hollow * flooded * FloatingHull.WATER
	var high_in := inside * maxf(flooded - wet, 0.0)
	var heavy := mass + inside + ADDED * stuff.volume * FloatingHull.WATER * wet
	push.y -= (mass + high_in) * FloatingHull.GRAVITY
	if load_mass > 0.0:
		var weighs := Vector3.DOWN * load_mass * FloatingHull.GRAVITY
		push += weighs
		torque += (load_at - at).cross(weighs)
		heavy += load_mass
		load_mass = 0.0
	if not ties.is_empty():
		var arm := basis * (tied_at - center_of_mass)
		var pull := _held(at + arm, state.linear_velocity + state.angular_velocity.cross(arm))
		push += pull * heavy
		torque += arm.cross(pull * heavy)
	var came := state.linear_velocity
	var turned := state.angular_velocity
	var speed := came + push / heavy * delta
	var turning := turned
	# As heavy to turn as to move.
	turning += state.inverse_inertia_tensor * torque * (mass / heavy) * delta
	if wet > 0.0:
		var flow := stream.at(Vector2(at.x, at.z), _here, 1.0 if at.y > plane.x - 0.6 else 0.0)
		var against := flow + steered - speed
		var side := pow(stuff.volume, 2.0 / 3.0) * wet
		var held := 0.5 * FloatingHull.WATER * DRAG * side * against.length() / heavy + SLOW * wet
		speed += against * (1.0 - exp(-held * delta))
		var slows := (TURNING.x + TURNING.y * turning.length()) * wet
		turning *= exp(-slows * delta)
	if state.get_contact_count() > 0:
		# It sinks a little into the sand it rolls on: on a beach no cask rolls by itself.
		var rests := clampf(-push.y / (mass * FloatingHull.GRAVITY), 0.0, 1.0)
		var slows := SINKS * FloatingHull.GRAVITY * rests / (stuff.size.y * 0.5)
		turning = turning.move_toward(Vector3.ZERO, slows * delta)
	_note(state, at, plane.x, wet)
	wetted = wet
	if stuff.leaks > 0.0:
		flooded = move_toward(flooded, wet, stuff.leaks * delta)
	state.linear_velocity = speed
	state.angular_velocity = turning
	_before = speed
	# As the solid world left it, before its weight pulls at it again.
	var moves := maxf(came.length(), turned.length() * 0.3) > STILL
	_still = 0.0 if moves or state.get_contact_count() == 0 else _still + delta
	if _still > STILL_FOR:
		_still = 0.0
		way = Way.ASLEEP
		set_deferred(&"sleeping", true)


## What its ropes do to it (m/s²) at a point of it that goes at `speed`: nothing while slack.
func _held(from: Vector3, speed: Vector3) -> Vector3:
	var pull := Vector3.ZERO
	for tie in ties:
		var way := Vector3(tie.x, tie.y, tie.z) - from
		var far := way.length()
		if far <= tie.w:
			continue
		way /= far
		var hard := (far - tie.w) * ROPE_STIFF - speed.dot(way) * ROPE_CALMS
		pull += way * clampf(hard, 0.0, ROPE_MOST)
	return pull


## Tells who listens of the blows worth hearing or seeing.
func _note(state: PhysicsDirectBodyState3D, at: Vector3, top: float, wet: float) -> void:
	if wetted < 0.05 and wet >= 0.05 and _before.y < -HITS:
		struck.emit(Vector3(at.x, top, at.z), _before.length(), true)
	if state.get_contact_count() == 0:
		return
	var lost := (state.linear_velocity - _before).length()
	if lost > HITS:
		struck.emit(state.get_contact_collider_position(0), lost, false)


## Nothing moves it until the water does: whether that water is here now. Called now and then.
func is_called() -> bool:
	var at := global_position
	look(at)
	var top := sea.level + _here.g * sea.swell * 1.1
	var bottom := maxf(at.y - _tall() * 0.5, _here.a)
	var share := clampf((top - bottom) / _tall(), 0.0, 1.0)
	if share <= 0.02:
		return false
	var weighs := (mass - _holds(share) * FloatingHull.WATER) * FloatingHull.GRAVITY
	if weighs <= 0.0:
		return true
	var runs := (
		stream.hardest(_here) + stream.steady(_here, stream.lie(Vector2(at.x, at.z))).length()
	)
	var side := pow(stuff.volume, 2.0 / 3.0) * share
	return 0.5 * FloatingHull.WATER * DRAG * side * runs * runs > weighs * stuff.grip * 0.7


## Water it takes the place of (m³) with that `share` of it under.
func _holds(share: float) -> float:
	return maxf(stuff.volume * share - stuff.hollow * minf(flooded, share), 0.0)


func wake() -> void:
	if way == Way.RIDING:
		_stand_clear()
		freeze = false
		var flow := stream.at(Vector2(global_position.x, global_position.z), _here)
		linear_velocity = flow
		_before = flow
	way = Way.FREE
	_last = Vector3.INF
	_still = 0.0
	sleeping = false


## Over the ground that is really there: the map of the bed it rode on knows no stones.
func _stand_clear() -> void:
	var at := global_position
	var from := at + Vector3.UP * _tall()
	var asks := PhysicsRayQueryParameters3D.create(
		from, at + Vector3.DOWN * _tall() * 0.5, NarrowsPorto.WORLD_LAYER
	)
	var hit := get_world_3d().direct_space_state.intersect_ray(asks)
	if not hit.is_empty():
		global_position.y = maxf(at.y, hit["position"].y + _tall() * 0.5)


## From now on it only follows the waves.
func begin_ride() -> void:
	look(global_position)
	var plane := _plane(global_position)
	_over = global_position.y - plane.x
	_turned = _tilt(plane).inverse() * global_basis
	way = Way.RIDING
	freeze = true


func ride(delta: float) -> void:
	_ticks += 1
	var at := global_position
	if _ticks % READS == 0:
		look(at)
	var plane := _plane(at)
	var goes := stream.steady(_here, stream.lie(Vector2(at.x, at.z)))
	var goes_on := Vector3(goes.x, 0.0, goes.y) + steered
	if _ticks % READS == 0:
		# Left dry it lies where it is, and nothing solid lets it through.
		_stopped = plane.x < _here.a + HarbourSea.FILM
		_stopped = _stopped or test_move(global_transform, goes_on.normalized() * AHEAD)
	if not _stopped:
		at += goes_on * delta
	for tie in ties:
		var fast := Vector2(tie.x, tie.z)
		var flat := Vector2(at.x, at.z) - fast
		# As far as the rope lets it go, with the depth it has to reach.
		var room := sqrt(maxf(tie.w * tie.w - (at.y - tie.y) * (at.y - tie.y), 0.01))
		flat = fast + flat.limit_length(room)
		at = Vector3(flat.x, at.y, flat.y)
	# On the sand as soon as there is no water for it.
	at.y = maxf(plane.x + _over, _here.a + _tall() * 0.5)
	global_transform = Transform3D(_tilt(plane) * _turned, at)


## The waves it makes: as wide as it lies now, as deep as it sits.
func stir(water: StirredWater) -> void:
	var id := get_instance_id()
	var share := wetted if way == Way.FREE else 0.4
	if share <= 0.01:
		water.leave(id)
		return
	var b := global_basis
	# Its longest side seen from above gives the heading.
	var long := b.x if stuff.size.x >= stuff.size.z else b.z
	var yaw := atan2(-long.z, long.x)
	var flat := maxf(Vector2(long.x, long.z).length(), 0.3)
	var half := Vector2(maxf(stuff.size.x, stuff.size.z) * flat, minf(stuff.size.x, stuff.size.z))
	var spot := Vector2(global_position.x, global_position.z)
	water.press(id, global_position, yaw, half * 0.5, _tall() * share, stream.at(spot, _here))


func is_afloat() -> bool:
	return wetted > 0.05 and get_contact_count() == 0


func _tilt(plane: Vector3) -> Basis:
	return Basis(Quaternion(Vector3.UP, Vector3(-plane.y, 1.0, -plane.z).normalized()))


## How high it stands as it lies now (m).
func _tall() -> float:
	var b := global_basis
	if stuff.form == DriftStuff.Form.CASK:
		# Round: however it has rolled, it stands as high.
		return absf(b.x.y) * stuff.size.x + sqrt(maxf(1.0 - b.x.y * b.x.y, 0.0)) * stuff.size.y
	return absf(b.x.y) * stuff.size.x + absf(b.y.y) * stuff.size.y + absf(b.z.y) * stuff.size.z
