## The house at the head of the goods hoist and all that moves with it: the oak platform hangs
## from a rope that goes over the two wheels of the house and holds a long stone on the other
## side. The stone comes down as the platform goes up. The thin rope without an end goes around the
## great wheel on the same axle: it is the one pulled by who rides. At the top the frame of the
## platform lifts the two halves of the bar.
##
## The parts come from tools/blender/narrows_porto/zone/casotto.py, each with its origin where it
## turns or hangs; the ropes are drawn here, because they grow and shorten.
class_name HoistWorks
extends FinishedCorner

const ROPE := "res://assets/art/environments/narrows_porto/corda.tres"
const HEMP := Color(0.74, 0.58, 0.37)
const HEMP_OLD := Color(0.66, 0.54, 0.38)
## Metres of rope for one repeat of its texture, and sides of a rope.
const REPEAT := 0.12
const SIDES := 9
## Pieces of a quarter of turn around a wheel.
const PIECES := 8
## How high over the way in the bar starts to rise, and where it is all up (m under the stop).
const BAR_FROM := 1.1
const BAR_TO := 0.12
const BAR_UP := deg_to_rad(87.0)
## Where a rope goes up at each corner of the platform, and the notch the stone goes through behind
## it, from the middle of the platform: they stop her.
const CORNER := Vector2(1.405, 1.395)
const CORNER_ROPE := Vector3(0.08, 1.95, 0.08)
const NOTCH := AABB(Vector3(-0.58, 0.0, -1.5), Vector3(1.16, 1.95, 0.2))

## Where the rope lies on the wheel of the platform, on the one behind it and on the great one that
## is pulled (radius, m).
@export var big_radius := 0.42
@export var back_radius := 0.25
@export var pull_radius := 0.95
## Where the great wheel stands along the axle, and how low the endless rope reaches (m).
@export var pull_x := 4.955
@export var loop_foot := 2.1
## From the platform to the knot over its yoke (m).
@export var knot := 2.27
@export var rope_radius := 0.028
@export var hand_radius := 0.014
## Height of the ring of the stone with the platform all the way up (m).
@export var weight_low := 2.78
@export var ropes_until := 45.0

var _carrier: ZoneCarrier
var _parts: Dictionary[String, Array] = {}
var _axle := Vector3.ZERO
var _back := Vector3.ZERO
var _weight_at := Vector3.ZERO
var _rope: ArrayMesh
var _loop: ArrayMesh
var _shown := INF


## Hangs the works on the platform that travels. Call once, after both are in the tree.
func serve(carrier: ZoneCarrier) -> void:
	_carrier = carrier
	for title: String in [
		"RuotaGrande", "Rinvio", "Pedana", "Contrappeso", "SbarraOvest", "SbarraEst"
	]:
		_parts[title] = []
		for prefix: String in ["", FAR, SHADOW + "_"]:
			var part := find_child(prefix + title, true, false) as Node3D
			if part == null:
				continue
			part.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
			_parts[title].append(part)
	_axle = (_parts["RuotaGrande"][0] as Node3D).position
	_back = (_parts["Rinvio"][0] as Node3D).position
	_weight_at = (_parts["Contrappeso"][0] as Node3D).position
	carrier.wear(_parts["Pedana"])
	var guards: Array[AABB] = [NOTCH]
	for x: float in [-CORNER.x, CORNER.x]:
		for z: float in [-CORNER.y, CORNER.y]:
			var foot := Vector3(x - CORNER_ROPE.x * 0.5, 0.0, z - CORNER_ROPE.z * 0.5)
			guards.append(AABB(foot, CORNER_ROPE))
	carrier.fence(guards)
	_rope = _strand(HEMP)
	_loop = _strand(HEMP_OLD)
	_show_at(carrier.height())
	# A corner without sun or lanterns sleeps: this one has the works to turn.
	set_process(true)


func _process(delta: float) -> void:
	if sun != null:
		super(delta)
	if _carrier != null:
		_show_at(_carrier.height())


## Height of the ring of the stone with the platform at `height`: the rope is always as long.
func weight_height(height: float) -> float:
	return weight_low + _carrier.far.y - height


## How far up the bar is, from 0 (across the way in) to 1, with the platform at `height`.
func bar_lift(height: float) -> float:
	return smoothstep(_carrier.far.y - BAR_FROM, _carrier.far.y - BAR_TO, height)


func _show_at(height: float) -> void:
	if is_equal_approx(height, _shown):
		return
	_shown = height
	var pulled := height - _carrier.near.y
	_turn("RuotaGrande", Vector3(-pulled / big_radius, 0.0, 0.0))
	_turn("Rinvio", Vector3(-pulled / back_radius, 0.0, 0.0))
	var up := bar_lift(height) * BAR_UP
	_turn("SbarraOvest", Vector3(0.0, 0.0, up))
	_turn("SbarraEst", Vector3(0.0, 0.0, -up))
	var ring := Vector3(_weight_at.x, weight_height(height), _weight_at.z)
	for part: Node3D in _parts["Contrappeso"]:
		part.position = ring
	_draw_rope(height, ring)
	_draw_loop(pulled * pull_radius / big_radius)


func _turn(title: String, to: Vector3) -> void:
	for part: Node3D in _parts[title]:
		part.rotation = to


## From the knot up to the big wheel, over it, over the one behind and down to the stone.
func _draw_rope(height: float, ring: Vector3) -> void:
	var way := PackedVector3Array()
	way.append(Vector3(_axle.x, height + knot, _axle.z + big_radius))
	_go_over(way, _axle, big_radius, 0.0, PI * 0.5)
	_go_over(way, _back, back_radius, PI * 0.5, PI)
	way.append(ring + Vector3.UP * 0.06)
	_lay(_rope, way, rope_radius, 0.0)


func _draw_loop(run: float) -> void:
	var middle := Vector3(pull_x, _axle.y, _axle.z)
	var foot := Vector3(pull_x, loop_foot, _axle.z)
	var way := PackedVector3Array()
	_go_over(way, middle, pull_radius, 0.0, PI)
	_go_over(way, foot, pull_radius, PI, TAU)
	way.append(way[0])
	_lay(_loop, way, hand_radius, -run)


## Adds the points of a turn around a wheel, from the front (0) over the top to the back (PI).
func _go_over(
	way: PackedVector3Array, middle: Vector3, radius: float, from: float, to: float
) -> void:
	var pieces := roundi(PIECES * (to - from) / (PI * 0.5))
	for i in pieces + 1:
		var turn := lerpf(from, to, float(i) / pieces)
		way.append(middle + Vector3(0.0, sin(turn), cos(turn)) * radius)


func _strand(color: Color) -> ArrayMesh:
	var drawn := MeshInstance3D.new()
	drawn.mesh = ArrayMesh.new()
	var worn: StandardMaterial3D = load(ROPE).duplicate()
	worn.albedo_color = color
	drawn.material_override = worn
	drawn.visibility_range_end = ropes_until
	drawn.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(drawn)
	return drawn.mesh


## Lays a rope through the points, all in a plane across the axles. `run`: metres it has slid.
static func _lay(mesh: ArrayMesh, way: PackedVector3Array, radius: float, run: float) -> void:
	var points := PackedVector3Array()
	var normals := PackedVector3Array()
	var tangents := PackedFloat32Array()
	var uvs := PackedVector2Array()
	var index := PackedInt32Array()
	var along := run
	for i in way.size():
		if i > 0:
			along += way[i].distance_to(way[i - 1])
		var on := (way[mini(i + 1, way.size() - 1)] - way[maxi(i - 1, 0)]).normalized()
		var side := on.cross(Vector3.RIGHT).normalized()
		for j in SIDES + 1:
			var turn := TAU * j / SIDES
			var out_of := side * sin(turn) + Vector3.RIGHT * cos(turn)
			var around := side * cos(turn) - Vector3.RIGHT * sin(turn)
			points.append(way[i] + out_of * radius)
			normals.append(out_of)
			tangents.append_array([around.x, around.y, around.z, 1.0])
			uvs.append(Vector2(float(j) / SIDES, along / REPEAT))
			if i == 0 or j == 0:
				continue
			var here := i * (SIDES + 1) + j
			var before := here - SIDES - 1
			index.append_array([before - 1, here - 1, before, before, here - 1, here])
	var data := []
	data.resize(Mesh.ARRAY_MAX)
	data[Mesh.ARRAY_VERTEX] = points
	data[Mesh.ARRAY_NORMAL] = normals
	data[Mesh.ARRAY_TANGENT] = tangents
	data[Mesh.ARRAY_TEX_UV] = uvs
	data[Mesh.ARRAY_INDEX] = index
	mesh.clear_surfaces()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, data)
