## A thing that floats, worked out as the sea works it out: each part of its bottom is pushed up by
## the water it displaces, its weight pulls at the middle of its mass, the waves drag it along, the
## lines pull only when they are taut and the sand stops it. Lift, roll, pitch and drift come out of
## these forces; none of them is written by hand.
##
## It knows nothing of the scene: `surface` and `stream` tell it the sea, `step` moves it. In its
## own space heights are from under the keel, and the bow and the stern lie along x.
class_name FloatingHull
extends RefCounted

const WATER := 1025.0
const GRAVITY := 9.81
## Resistance of the water to going sideways and ahead (drag coefficients).
const SIDEWAYS := 1.1
const AHEAD := 0.25
## How much water goes along with the hull (share of its mass): ahead, up and down, sideways.
const DRAGGED := Vector3(0.1, 1.0, 0.8)
## Stiffness (N/m) and damping (N s/m) of the sand under one foot, and its grip (1/s of her mass).
const SAND_STIFF := 3.0e5
const SAND_DAMP := 1.2e4
const GRIP := 6.0

## Mass (kg) and where its middle is.
var mass := 1500.0
var weight_at := Vector3.ZERO
## Radii of gyration about x (roll), y (yaw), z (pitch), water included (m).
var gyration := Vector3(1.0, 1.7, 1.7)
## Share of the critical damping of rolling, yawing and pitching, and of going up and down.
var turning_damped := Vector3(0.09, 0.15, 0.25)
var heave_damped := 0.25
## The bottom in columns: middle (x, z) and lowest point of each, its area (m²) and height (m).
var columns := PackedVector3Array()
var areas := PackedFloat32Array()
var heights := PackedFloat32Array()
## Side under water from the beam and from the bow (m²), at the draught it floats at.
var side := Vector2(0.6, 2.2)
## Points that can touch the bed, and its height (m).
var feet := PackedVector3Array()
var bed := -INF
## Lines: where each is made fast on the hull and on the land, its length (m), and how hard it pulls
## when stretched (N/m).
var bitts := PackedVector3Array()
var moorings := PackedVector3Array()
var lengths := PackedFloat32Array()
var line_stiff := 5000.0
var line_damp := 900.0
## Pull of each line in the last step (N).
var pulls := PackedFloat32Array()

## Height of the water (m) at a spot (x, z), and how it moves along there (m/s).
var surface := Callable()
var stream := Callable()
## Who stands on it: where (in the world) and how heavy (kg).
var load_at := Vector3.ZERO
var load_mass := 0.0
## A pull from outside (N), and where it takes hold (in the world): who hauls it along a rope.
var haul := Vector3.ZERO
var haul_at := Vector3.ZERO

var place := Transform3D.IDENTITY
var speed := Vector3.ZERO
## Turning speed in the world (rad/s).
var turning := Vector3.ZERO
## Share of the bottom under water, and speed of the water against it going up and down (m/s).
var wetted := 0.0
var slap := 0.0

## Stiffness of the hull in calm water: up and down (N/m), roll and pitch (N m/rad).
var _holds := Vector3.ONE
## The water around it in the step before.
var _flow := Vector3.INF
## Forces waiting for the next step (N), and where each takes hold (in the world).
var _pushes := PackedVector3Array()
var _pushes_at := PackedVector3Array()


## Gives it a bottom in slices along x. `half_beams` are its half widths at the waterline, evenly
## from end to end of `half_length`; `rise` is how much higher the bottom lies at the side
## than at the keel (share of the half width). Two columns a slice, where they roll as the full
## width does.
func shape(half_beams: PackedFloat32Array, half_length: float, rise: float, height: float) -> void:
	columns.clear()
	areas.clear()
	heights.clear()
	var long := half_length * 2.0 / half_beams.size()
	for i in half_beams.size():
		var half := half_beams[i]
		var out := half / sqrt(3.0)
		for to: float in [-1.0, 1.0]:
			columns.append(Vector3((i + 0.5) * long - half_length, rise * out, to * out))
			areas.append(long * half)
			heights.append(height - rise * out)


## Ends the description: the mass is that of the water it displaces at `draught`. Call it last.
func float_at(draught: float) -> void:
	mass = displaced(draught) * WATER
	var around := Vector3.ZERO
	var flat := 0.0
	var lift := 0.0
	for i in columns.size():
		flat += areas[i]
		around.x += areas[i] * columns[i].z * columns[i].z
		around.z += areas[i] * columns[i].x * columns[i].x
		var wet := clampf(draught - columns[i].y, 0.0, heights[i])
		lift += areas[i] * wet * (columns[i].y + wet * 0.5)
	lift /= maxf(mass / WATER, 0.001)
	var push := WATER * GRAVITY
	var over := mass * GRAVITY * (weight_at.y - lift)
	_holds = Vector3(push * around.x - over, push * flat, push * around.z - over)
	pulls.resize(lengths.size())


## Water displaced (m³) upright with `draught` (m) from the keel.
func displaced(draught: float) -> float:
	var sum := 0.0
	for i in columns.size():
		sum += areas[i] * clampf(draught - columns[i].y, 0.0, heights[i])
	return sum


## Seconds of a full swing in calm water, by the sums: roll, up and down, pitch.
func periods() -> Vector3:
	return Vector3(
		TAU * gyration.x * sqrt(mass / maxf(_holds.x, 1.0)),
		TAU * sqrt(mass * (1.0 + DRAGGED.y) / _holds.y),
		TAU * gyration.z * sqrt(mass / maxf(_holds.z, 1.0))
	)


## Hits it in the world at `at` with `blow` (N s): who jumps aboard, a cask that falls.
func strike(at: Vector3, blow: Vector3) -> void:
	speed += blow / mass
	turning += _turned((at - place * weight_at).cross(blow))


## A force (N) that lasts, taking hold in the world at `at`: a sail, an oar, the rudder. It acts in
## the next step only, so whoever pushes calls it before every step. Any number of them add up.
func push(at: Vector3, force: Vector3) -> void:
	_pushes_at.append(at)
	_pushes.append(force)


## Goes on by `delta` seconds.
func step(delta: float) -> void:
	var basis := place.basis
	var middle := place * weight_at
	var force := Vector3.DOWN * mass * GRAVITY
	var torque := Vector3.ZERO
	# The water that holds it up, column by column; it pushes along the slope of the wave too.
	var wet_area := 0.0
	var flat := 0.0
	for i in columns.size():
		var at := place * columns[i]
		var deep := clampf(surface.call(i, Vector2(at.x, at.z)) - at.y, 0.0, heights[i])
		flat += areas[i]
		if deep <= 0.0:
			continue
		wet_area += areas[i]
		var push := WATER * GRAVITY * areas[i] * deep
		force.y += push
		# It pushes at the middle of the water the column takes the place of.
		torque += (at + basis.y * deep * 0.5 - middle).cross(Vector3.UP * push)
	wetted = wet_area / maxf(flat, 0.001)
	var flow: Vector3 = stream.call(Vector2(middle.x, middle.z))
	slap = flow.y - speed.y
	var along := Vector3(basis.x.x, 0.0, basis.x.z).normalized()
	var across := Vector3(-along.z, 0.0, along.x)
	# The slope of a wave pushes it as it pushes the water it takes the place of.
	var gains := (flow - _flow) / delta if _flow.is_finite() else Vector3.ZERO
	_flow = flow
	for axis: Array in [[along, DRAGGED.x], [across, DRAGGED.z]]:
		var way: Vector3 = axis[0]
		var goes := Vector3(gains.x, 0.0, gains.z).dot(way)
		force += way * goes * mass * (1.0 + axis[1]) * wetted
	# Sideways and ahead it meets the water that moves with the waves.
	var against := Vector3(flow.x, 0.0, flow.z) - Vector3(speed.x, 0.0, speed.z)
	var ahead := against.dot(along)
	var beside := against.dot(across)
	var drag := 0.5 * WATER * wetted
	force += along * drag * AHEAD * side.x * ahead * (absf(ahead) + 0.15)
	force += across * drag * SIDEWAYS * side.y * beside * (absf(beside) + 0.15)
	var heavy := mass * (1.0 + DRAGGED.y * wetted)
	force.y += 2.0 * heave_damped * sqrt(_holds.y * heavy) * wetted * slap
	var spin := basis.transposed() * turning
	var stiff := Vector3(maxf(_holds.x, 1.0), _holds.z * 0.3, _holds.z)
	var held := Vector3.ZERO
	for axis in 3:
		held[axis] = -(
			2.0 * turning_damped[axis] * gyration[axis] * sqrt(stiff[axis] * mass) * spin[axis]
		)
	torque += basis * held * maxf(wetted, 0.3)
	if load_mass > 0.0:
		var weighs := Vector3.DOWN * load_mass * GRAVITY
		force += weighs
		torque += (load_at - middle).cross(weighs)
	if haul != Vector3.ZERO:
		force += haul
		torque += (haul_at - middle).cross(haul)
	for i in _pushes.size():
		force += _pushes[i]
		torque += (_pushes_at[i] - middle).cross(_pushes[i])
	_pushes.clear()
	_pushes_at.clear()
	for i in lengths.size():
		var from := place * bitts[i]
		var pull := _line(i, from, from - middle)
		force += pull
		torque += (from - middle).cross(pull)
	var grounded := 0
	for foot in feet:
		var at := place * foot
		var sunk := bed - at.y
		if sunk <= 0.0:
			continue
		grounded += 1
		var falls := speed.y + turning.cross(at - middle).y
		var push := Vector3.UP * maxf(sunk * SAND_STIFF - falls * SAND_DAMP, 0.0)
		force += push
		torque += (at - middle).cross(push)
	# What is heavy for the water too.
	var share := mass * (Vector3.ONE + DRAGGED * wetted)
	speed.y += force.y / share.y * delta
	speed += along * force.dot(along) / share.x * delta
	speed += across * force.dot(across) / share.z * delta
	turning += _turned(torque) * delta
	if grounded > 0:
		var left := exp(-GRIP * delta)
		speed.x *= left
		speed.z *= left
		turning.y *= left
	_move(middle, delta)


func _move(middle: Vector3, delta: float) -> void:
	var angle := turning.length() * delta
	if angle > 1e-7:
		place.basis = (Basis(turning.normalized(), angle) * place.basis).orthonormalized()
	place.origin = middle + speed * delta - place.basis * weight_at


## What a push to turn does to the turning speed.
func _turned(torque: Vector3) -> Vector3:
	var inside := place.basis.transposed() * torque
	return place.basis * (inside / (gyration * gyration * mass))


func _line(i: int, from: Vector3, arm: Vector3) -> Vector3:
	var way := moorings[i] - from
	var far := way.length()
	var over := far - lengths[i]
	if over <= 0.0:
		pulls[i] = 0.0
		return Vector3.ZERO
	way /= far
	var runs := -(speed + turning.cross(arm)).dot(way)
	pulls[i] = maxf(over * line_stiff + runs * line_damp, 0.0)
	return way * pulls[i]
