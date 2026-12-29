## The one rope of the crane of the harbour. Its tail is held by an iron staple on the axle of the
## wheel; it lies on the axle turn beside turn, leaves it straight for the sheave at the tip of
## the boom, goes over it and comes down to the hook. Winding up lays new turns next to the
## others: there are more of them, and the place where the rope leaves the axle moves along it.
##
## Everything is in the frame of the house: the boom points to +z, the axle lies along x.
class_name CraneRope
extends Node3D

const MATERIAL := "res://assets/art/environments/narrows_porto/corda.tres"
const TINT := Color(0.6, 0.44, 0.25)
const RADIUS := 0.019
## Metres of rope for one repeat of its texture.
const REPEAT := 0.12
## From the middle of one turn to the next (m): they touch.
const PITCH := 0.0385
## Pieces of a whole turn on the axle and on the sheave, and sides of the rope.
const PIECES := 36
const SIDES := 10
## Turns that stay on the axle with the load all the way down: they hold it, not the staple.
const DEAD_TURNS := 2.0
## The tail (rad): how much lies on the axle before the first turn, how far of it is out of the
## wood, how far it moves aside (m), and how deep it ends (m).
const TAIL := deg_to_rad(85.0)
const TAIL_OUT := deg_to_rad(60.0)
const TAIL_ASIDE := 0.04
const TAIL_DEEP := 0.06
## The end of the rope is in the eye of the hook: it stops where the eye begins (m).
const EYE := 0.045
## Vertices of one ring of the rope, whose last closes on the first.
const RING := SIDES + 1

## Turns with the wheel: on it lie the turns of rope. Its far end is hidden by `sees_turns`.
var barrel: Node3D

var _axle: Vector3
var _sheave: Vector3
var _drum: float
var _groove: float
## Rope out with the wheel at angle 0 (m).
var _rope_out: float
## Middle of the first turn along the axle, from the middle of the wheel (m).
var _first := 0.0
## Angle of the wheel (rad) with nothing but the tail on it.
var _empty := 0.0
## From the middle of the axle, where the rope leaves it, and of the sheave, where it lands on it.
var _over := Vector3.UP
var _length := 0.0
var _arc_length := 0.0
var _pieces_shown := -1
var _turns: MeshInstance3D
var _lead: MeshInstance3D
var _arc: MeshInstance3D
var _fall: MeshInstance3D
var _turns_data: Array = []
var _turns_index := PackedInt32Array()


## `tail`: where the first turn begins, from the model: along the axle from the middle of the wheel
## (m), and angle from the top of the wheel toward the boom (rad). `most` and `least` are the
## longest and shortest rope left out, `rope_out` the one with the wheel at angle 0 (m).
func set_up(
	axle: Vector3, sheave: Vector3, radii: Vector2, tail: Vector2, ropes: Vector3, sees_turns: float
) -> void:
	_axle = axle
	_sheave = sheave
	_drum = radii.x
	_groove = radii.y
	_rope_out = ropes.x
	_first = tail.x
	var along := (_sheave - Vector3(_sheave.x, _axle.y, _axle.z)).normalized()
	_over = Vector3(0.0, along.z, -along.y)
	_empty = _empty_at(tail.y, wound_at(ropes.y) - DEAD_TURNS * TAU)
	barrel = Node3D.new()
	barrel.name = "Barrel"
	barrel.position = _axle
	add_child(barrel)
	_turns = _part(barrel, ArrayMesh.new())
	_turns.visibility_range_end = sees_turns
	_lay_turns(wound_at(ropes.z))
	var strand := CylinderMesh.new()
	strand.top_radius = RADIUS
	strand.bottom_radius = RADIUS
	strand.radial_segments = SIDES
	strand.rings = 1
	strand.cap_top = false
	strand.cap_bottom = false
	_lead = _part(self, strand)
	_fall = _part(self, strand.duplicate())
	_arc = _part(self, _make_arc())
	show_at(_rope_out)


## The angle of the wheel (rad) with this much rope left out.
func wound_at(payout: float) -> float:
	return (_rope_out - payout) / _drum


## Turns of rope on the axle with this much left out, without the tail.
func turns_at(payout: float) -> float:
	return (wound_at(payout) - _empty) / TAU


## Where the rope leaves the axle, in the house.
func leaves_at(payout: float) -> Vector3:
	var aside := _axle.x + _first + PITCH * turns_at(payout)
	return Vector3(aside, _axle.y, _axle.z) - _over * _drum


## How far the rope is from the straight way to the sheave (rad): too much, and it climbs over the
## turns beside it or jumps off the sheave.
func fleet_angle(payout: float) -> float:
	return absf((_sheave + _over * _groove - leaves_at(payout)).normalized().x)


## Lays the rope for this much of it left out between the sheave and the hook.
func show_at(payout: float) -> void:
	barrel.rotation.x = wound_at(payout)
	_show_turns(wound_at(payout))
	var from := leaves_at(payout)
	var to := _sheave + _over * _groove
	_length = from.distance_to(to)
	(_lead.mesh as CylinderMesh).height = _length
	_lead.transform = Transform3D(
		Basis(Quaternion(Vector3.DOWN, (to - from) / _length)), (from + to) * 0.5
	)
	_run(_lead, _length, -payout)
	_run(_arc, 0.0, _length - payout)
	_run(_fall, payout - EYE, _length + _arc_length - payout)


## The part that comes down to the hook, `down` being the way it hangs.
func hang(tip: Vector3, down: Vector3, payout: float) -> void:
	var upright := Basis(Quaternion(Vector3.DOWN, down))
	_fall.transform = Transform3D(upright, tip + down * (payout - EYE) * 0.5)
	(_fall.mesh as CylinderMesh).height = payout - EYE


## The last angle of the wheel, not over `most`, at which the first turn begins at `tail`.
func _empty_at(tail: float, most: float) -> float:
	# What leaves the axle at angle `leaving` of the house lies at `leaving - wound` on the wheel.
	var leaving := atan2(-_over.z, -_over.y)
	return most - fposmod(most - (leaving - tail), TAU)


## Middle of the rope on the axle that was laid with the wheel at `wound`, in its frame.
func _on_axle(wound: float) -> Vector3:
	var lies := (-_over).rotated(Vector3.RIGHT, -wound)
	var aside := _first + PITCH * (wound - _empty) / TAU
	var from_middle := _drum
	if wound < _empty:
		var back := _empty - wound
		aside = _first - TAIL_ASIDE * smoothstep(0.0, deg_to_rad(45.0), back)
		from_middle -= TAIL_DEEP * smoothstep(TAIL_OUT, TAIL, back)
	return Vector3(aside, 0.0, 0.0) + lies * from_middle


## All the turns there can be; `_show_turns` draws the ones there are.
func _lay_turns(most: float) -> void:
	var step := TAU / PIECES
	var middles := PackedVector3Array()
	var along := PackedFloat32Array()
	for i in ceili((most - _empty + TAIL) / step) + 2:
		var wound := _empty - TAIL + i * step
		middles.append(_on_axle(wound))
		along.append((wound * _drum - _rope_out) / REPEAT)
	_turns_data = _tube(middles, along)
	_turns_index = _turns_data[Mesh.ARRAY_INDEX]


func _show_turns(wound: float) -> void:
	var pieces := ceili((wound - _empty + TAIL) / (TAU / PIECES) - 0.001)
	if pieces == _pieces_shown:
		return
	_pieces_shown = pieces
	_turns_data[Mesh.ARRAY_INDEX] = _turns_index.slice(0, pieces * SIDES * 6)
	var mesh := _turns.mesh as ArrayMesh
	mesh.clear_surfaces()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, _turns_data)


## Over the sheave, from where the rope lands on it to where it falls.
func _make_arc() -> ArrayMesh:
	var turn := _over.angle_to(Vector3.BACK)
	_arc_length = turn * _groove
	var middles := PackedVector3Array()
	var along := PackedFloat32Array()
	var pieces := ceili(turn / (TAU / PIECES))
	for i in pieces + 1:
		var share := float(i) / pieces
		middles.append(_sheave + _over.rotated(Vector3.RIGHT, turn * share) * _groove)
		along.append(_arc_length * share / REPEAT)
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, _tube(middles, along))
	return mesh


## A rope through these points, `along` it the texture, made as the side of a CylinderMesh whose
## bottom is the end: so the strands go on from one part to the next.
static func _tube(middles: PackedVector3Array, along: PackedFloat32Array) -> Array:
	var points := PackedVector3Array()
	var normals := PackedVector3Array()
	var tangents := PackedFloat32Array()
	var uvs := PackedVector2Array()
	var index := PackedInt32Array()
	for i in middles.size():
		var on := middles[mini(i + 1, middles.size() - 1)] - middles[maxi(i - 1, 0)]
		var back := Vector3.RIGHT.cross(-on).normalized()
		var side := (-on).cross(back).normalized()
		for j in RING:
			var turn := TAU * j / SIDES
			var out_of := side * sin(turn) + back * cos(turn)
			var around := side * cos(turn) - back * sin(turn)
			points.append(middles[i] + out_of * RADIUS)
			normals.append(out_of)
			tangents.append_array([around.x, around.y, around.z, 1.0])
			uvs.append(Vector2(float(j) / SIDES, along[i]))
			if i == 0 or j == 0:
				continue
			var here := i * RING + j
			var before := here - RING
			index.append_array([before - 1, before, here - 1, before, here, here - 1])
	var data := []
	data.resize(Mesh.ARRAY_MAX)
	data[Mesh.ARRAY_VERTEX] = points
	data[Mesh.ARRAY_NORMAL] = normals
	data[Mesh.ARRAY_TANGENT] = tangents
	data[Mesh.ARRAY_TEX_UV] = uvs
	data[Mesh.ARRAY_INDEX] = index
	return data


## Moves the strands along a part of the rope: `by` metres of it have gone past its beginning. The
## `length` is that of a CylinderMesh, whose side takes only half of the texture; 0 for the others.
func _run(part: MeshInstance3D, length: float, by: float) -> void:
	var worn := part.material_override as StandardMaterial3D
	if length > 0.0:
		worn.uv1_scale.y = 2.0 * length / REPEAT
	worn.uv1_offset.y = fposmod(by / REPEAT, 1.0)


func _part(holder: Node3D, mesh: Mesh) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	part.mesh = mesh
	var worn: StandardMaterial3D = load(MATERIAL).duplicate()
	worn.albedo_color = TINT
	part.material_override = worn
	holder.add_child(part)
	return part
