## The house at the head of the goods hoist and all that moves with it: the oak platform hangs
## from an iron chain that goes over the two wheels of the house and holds a long stone on the other
## side. The stone comes down as the platform goes up. The thin rope without an end goes around the
## great wheel on the same axle: it is the one pulled by who rides. At the top the frame of the
## platform lifts the two halves of the bar.
##
## The parts come from tools/blender/narrows_porto/zone/casotto.py, each with its origin where it
## turns or hangs; the chain is laid here link by link and the rope is drawn here, because they
## grow and shorten.
class_name HoistWorks
extends FinishedCorner

const ROPE := "res://assets/art/environments/narrows_porto/corda.tres"
const HEMP_OLD := Color(0.66, 0.54, 0.38)
## Metres of rope for one repeat of its texture, and sides of a rope.
const REPEAT := 0.12
const SIDES := 9
## Pieces of a quarter of turn around a wheel.
const PIECES := 8
## The iron finger of the yoke that lifts each half of the bar: how far from its pin it stands, how
## high over the platform, and from its middle to the middle of the bar when they touch (m).
const BAR_ARM := 0.3
const BAR_FINGER := 2.085
const BAR_TOUCH := 0.0735
const BAR_UP := deg_to_rad(78.9)
## The one link the model brings, and how much lighter or darker than it the links are by turns.
const LINK := "Maglia"
const LINK_SHADES: Array[float] = [1.0, 0.86, 1.1, 0.94, 1.04]
## Where a chain goes up at each corner of the platform, and the notch the stone goes through behind
## it, from the middle of the platform: they stop her.
const CORNER := Vector2(1.405, 1.395)
const CORNER_CHAIN := Vector3(0.08, 1.95, 0.08)
const NOTCH := AABB(Vector3(-0.58, 0.0, -1.5), Vector3(1.16, 1.95, 0.2))

## Where the chain lies on the wheel of the platform, on the one behind it and on the great one that
## is pulled (radius, m).
@export var big_radius := 0.42
@export var back_radius := 0.25
@export var pull_radius := 0.95
## Where the great wheel stands along the axle, and how low the endless rope reaches (m).
@export var pull_x := 4.955
@export var loop_foot := 2.1
## How much nearer to the rock it turns down there, behind the guide of the platform (m).
@export var loop_back := 0.052
## From the platform to the middle of the first link, over its yoke, and from the ring of the stone
## to the middle of the last (m).
@export var knot := 2.444
@export var ring_link := 0.11
## How much longer the chain gets for each link (m): about, because their number is whole.
@export var link_step := 0.095
@export var hand_radius := 0.014
## Height of the ring of the stone with the platform all the way up (m).
@export var weight_low := 3.66
@export var ropes_until := 45.0

## How many links the chain has, besides the one on the yoke.
var links := 0

var _carrier: ZoneCarrier
var _parts: Dictionary[String, Array] = {}
var _axle := Vector3.ZERO
var _back := Vector3.ZERO
var _weight_at := Vector3.ZERO
## The links over the platform, those on the wheels and those over the stone: the first and the last
## go up and down in one piece, only the few on the wheels are laid again at every step.
var _rising: MultiMeshInstance3D
var _turning: MultiMeshInstance3D
var _falling: MultiMeshInstance3D
var _step := 0.0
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
			var foot := Vector3(x - CORNER_CHAIN.x * 0.5, 0.0, z - CORNER_CHAIN.z * 0.5)
			guards.append(AABB(foot, CORNER_CHAIN))
	carrier.fence(guards)
	_forge()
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
	var pin := (_parts["SbarraOvest"][0] as Node3D).position
	var over := height + BAR_FINGER - pin.y
	if over <= -BAR_TOUCH:
		return 0.0
	var away := Vector2(BAR_ARM, over).length()
	return minf((atan2(over, BAR_ARM) + asin(minf(BAR_TOUCH / away, 1.0))) / BAR_UP, 1.0)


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
	_lay_chain(height, ring)
	_draw_loop(pulled * pull_radius / big_radius)


func _turn(title: String, to: Vector3) -> void:
	for part: Node3D in _parts[title]:
		part.rotation = to


## Makes the chain out of the link of the model. It is always as long, with a whole number of links.
func _forge() -> void:
	var link := find_child(LINK, true, false) as MeshInstance3D
	var forged := link.mesh
	var iron := link.get_surface_override_material(0)
	for prefix: String in ["", FAR]:
		find_child(prefix + LINK, true, false).free()
	var height := _carrier.near.y
	var length := _rise(height) + _over_the_wheels() + _fall(weight_height(height))
	# Even, so that the last link is turned as the first: both hang from a ring.
	links = 2 * roundi(length / link_step * 0.5)
	_step = length / links
	_rising = _links_of("Rising", forged, iron, ceili(_rise(_carrier.near.y) / _step) + 1)
	_falling = _links_of(
		"Falling", forged, iron, ceili(_fall(weight_height(_carrier.far.y)) / _step) + 1
	)
	_turning = _links_of("Turning", forged, iron, ceili(_over_the_wheels() / _step) + 2)
	for i in _rising.multimesh.instance_count:
		_set_link(_rising.multimesh, i, i, Transform3D(Basis.IDENTITY, Vector3.UP * i * _step))
	for i in _falling.multimesh.instance_count:
		var at := Transform3D(Basis.IDENTITY, Vector3.UP * i * _step)
		_set_link(_falling.multimesh, i, links - i, at)


func _links_of(title: String, mesh: Mesh, iron: Material, count: int) -> MultiMeshInstance3D:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true
	many.mesh = mesh
	many.instance_count = count
	var drawn := MultiMeshInstance3D.new()
	drawn.name = title
	drawn.multimesh = many
	drawn.material_override = iron
	drawn.visibility_range_end = ropes_until
	drawn.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(drawn)
	return drawn


## Puts the link number `link` of the chain in the place `slot`: each is turned a quarter from the
## one before.
func _set_link(many: MultiMesh, slot: int, link: int, at: Transform3D) -> void:
	if link % 2 == 0:
		at.basis = at.basis * Basis(Vector3.UP, PI * 0.5)
	many.set_instance_transform(slot, at)
	var shade := LINK_SHADES[link * 3 % LINK_SHADES.size()]
	many.set_instance_color(slot, Color(shade, shade, shade))


## Metres of chain from the platform up to the big wheel.
func _rise(height: float) -> float:
	return _axle.y - height - knot


## Metres of chain from the wheel behind down to the stone.
func _fall(ring_height: float) -> float:
	return _back.y - ring_height - ring_link


func _over_the_wheels() -> float:
	return (big_radius + back_radius) * PI * 0.5 + _axle.z - _back.z


## The place on the wheels `along` metres after the chain touches the first: over it, level to the
## one behind and down it.
func _on_the_wheels(along: float) -> Transform3D:
	var quarter := big_radius * PI * 0.5
	var level := _axle.z - _back.z
	var middle := _axle
	var radius := big_radius
	var turn := along / big_radius
	if along > quarter + level:
		middle = _back
		radius = back_radius
		turn = PI * 0.5 + (along - quarter - level) / back_radius
	elif along > quarter:
		middle.z -= along - quarter
		turn = PI * 0.5
	var at := middle + Vector3(0.0, sin(turn), cos(turn)) * radius
	return Transform3D(Basis(Vector3.RIGHT, -turn), at)


## From the yoke up to the big wheel, over it, over the one behind and down to the stone.
func _lay_chain(height: float, ring: Vector3) -> void:
	_rising.position = Vector3(_axle.x, height + knot, _axle.z + big_radius)
	_falling.position = ring + Vector3.UP * ring_link
	var rise := _rise(height)
	var first := floori(rise / _step) + 1
	var last := links - floori(_fall(ring.y) / _step) - 1
	_rising.multimesh.visible_instance_count = first
	_falling.multimesh.visible_instance_count = links - last
	_turning.multimesh.visible_instance_count = last - first + 1
	for link in range(first, last + 1):
		_set_link(_turning.multimesh, link - first, link, _on_the_wheels(link * _step - rise))


func _draw_loop(run: float) -> void:
	var middle := Vector3(pull_x, _axle.y, _axle.z)
	var foot := Vector3(pull_x - loop_back, loop_foot, _axle.z)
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
