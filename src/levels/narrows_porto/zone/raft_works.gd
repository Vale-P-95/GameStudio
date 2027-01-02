## The raft on the barrels of the wreck and the rope it runs on. The rope is made fast to a post at
## each shore and passes free through the two iron rings of the raft: who rides pulls on it. It is
## drawn here because the rings lift it wherever the raft is, and it hangs a little in between.
##
## The raft comes from tools/blender/narrows_porto/zone/zattera.py, with its origin in the middle of
## where she stands.
class_name RaftWorks
extends FinishedCorner

const ROPE := "res://assets/art/environments/narrows_porto/corda.tres"
const HEMP := Color(0.66, 0.6, 0.5)
const RAFT := "Zattera"
## Metres of rope for one repeat of its texture, and sides of the rope.
const REPEAT := 0.12
const SIDES := 8
## The longest piece of rope drawn straight (m).
const PIECE := 0.6
## The rings from the middle of where she stands: how far along the way, and where the rope lies in
## them (up, toward the rope; m).
const RING_ALONG := 1.05
const RING := Vector2(0.82, -1.70)
## The uprights and the struts, which stop her (from the middle of where she stands).
const UPRIGHT := AABB(Vector3(-0.08, 0.0, -1.48), Vector3(0.16, 0.95, 0.16))
const STRUT := AABB(Vector3(-0.12, 0.0, -1.34), Vector3(0.24, 0.55, 0.30))
const STRUT_ALONG := 0.82
## How thick what stops her at the rope is (m).
const ROPE_BODY := 0.08
## The rope is drawn again when the raft has moved this much (m).
const MOVED := 0.004

## Where the rope is made fast, on the post of each shore.
@export var fast_near := Vector3(-24.4, 1.15, 4.3)
@export var fast_far := Vector3(-2.0, 1.15, 4.3)
@export var radius := 0.021
## How low it hangs in the middle for each square metre of a stretch (1/m): it is pulled tight.
@export var slack := 0.0005
@export var rope_until := 70.0

var _carrier: ZoneCarrier
var _rope: ArrayMesh
var _shown := Vector3.INF
var _rope_body: CollisionShape3D
## Over the wheels of the tide and down to their stones, when there are (TideWorks).
var _wheels: TideWheels


## Puts the finished raft on the platform that travels. Call once, after both are in the tree.
func serve(carrier: ZoneCarrier) -> void:
	_carrier = carrier
	var looks := []
	for prefix: String in ["", FAR]:
		looks.append(find_child(prefix + RAFT, true, false))
	carrier.wear(looks)
	var guards: Array[AABB] = []
	for to: float in [-1.0, 1.0]:
		guards.append(AABB(UPRIGHT.position + Vector3.RIGHT * to * RING_ALONG, UPRIGHT.size))
		guards.append(AABB(STRUT.position + Vector3.RIGHT * to * STRUT_ALONG, STRUT.size))
	carrier.fence(guards)
	_stop_her_at_the_rope()
	var drawn := MeshInstance3D.new()
	drawn.name = "Rope"
	_rope = ArrayMesh.new()
	drawn.mesh = _rope
	var worn: StandardMaterial3D = load(ROPE).duplicate()
	worn.albedo_color = HEMP
	drawn.material_override = worn
	drawn.visibility_range_end = rope_until
	drawn.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(drawn)
	_draw_at(carrier.lies())
	set_process(true)


func _process(delta: float) -> void:
	if sun != null:
		super(delta)
	if _carrier != null:
		_draw_at(_carrier.lies())


## The line of the rope with the raft at `at`, leaning by `leans`: from post to ring, from ring to
## ring, to the post.
func way(at: Vector3, leans := Basis.IDENTITY) -> PackedVector3Array:
	var held: Array[Vector3] = [fast_near]
	for to: float in [-1.0, 1.0]:
		held.append(at + leans * Vector3(to * RING_ALONG, RING.x, RING.y))
	held.append(fast_far)
	var line := PackedVector3Array([fast_near])
	for i in range(1, held.size()):
		var length := held[i - 1].distance_to(held[i])
		var pieces := ceili(length / PIECE)
		for k in range(1, pieces + 1):
			var part := float(k) / pieces
			var low := 4.0 * slack * length * length * part * (1.0 - part)
			line.append(held[i - 1].lerp(held[i], part) + Vector3.DOWN * low)
	return line


func _draw_at(at: Transform3D) -> void:
	var ring := at * Vector3(RING_ALONG, RING.x, RING.y)
	if ring.distance_to(_shown) < MOVED:
		return
	_shown = ring
	var line := way(at.origin, at.basis)
	lay(_rope, _wheels.over(line) if _wheels != null else line, radius)


## From now on the rope runs over `wheels`, or is made fast to the posts with null.
func run_over(wheels: TideWheels) -> void:
	_wheels = wheels
	_shown = Vector3.INF
	_draw_at(_carrier.lies())
	guard_at(_carrier.place().y)


## What stops her at the rope goes up and down with the raft, whose deck is at `height` (m).
func guard_at(height: float) -> void:
	_rope_body.position.y = (fast_near.y + fast_far.y) * 0.5
	if _wheels != null:
		_rope_body.position.y = height + RING.x


## Draws in `into` a rope `thick` (m, half of it) along `line`.
static func lay(into: ArrayMesh, line: PackedVector3Array, thick: float) -> void:
	var points := PackedVector3Array()
	var normals := PackedVector3Array()
	var tangents := PackedFloat32Array()
	var uvs := PackedVector2Array()
	var index := PackedInt32Array()
	var along := 0.0
	for i in line.size():
		if i > 0:
			along += line[i].distance_to(line[i - 1])
		var on := (line[mini(i + 1, line.size() - 1)] - line[maxi(i - 1, 0)]).normalized()
		var side := on.cross(Vector3.UP).normalized()
		var up := side.cross(on)
		for j in SIDES + 1:
			var turn := TAU * j / SIDES
			var out_of := side * cos(turn) + up * sin(turn)
			var around := up * cos(turn) - side * sin(turn)
			points.append(line[i] + out_of * thick)
			normals.append(out_of)
			tangents.append_array([around.x, around.y, around.z, 1.0])
			uvs.append(Vector2(float(j) / SIDES, along / REPEAT))
			if i == 0 or j == 0:
				continue
			var here := i * (SIDES + 1) + j
			var before := here - SIDES - 1
			index.append_array([before - 1, before, here - 1, before, here, here - 1])
	var data := []
	data.resize(Mesh.ARRAY_MAX)
	data[Mesh.ARRAY_VERTEX] = points
	data[Mesh.ARRAY_NORMAL] = normals
	data[Mesh.ARRAY_TANGENT] = tangents
	data[Mesh.ARRAY_TEX_UV] = uvs
	data[Mesh.ARRAY_INDEX] = index
	into.clear_surfaces()
	into.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, data)


## A taut rope at the height of her waist: she walks around the post, not through it.
func _stop_her_at_the_rope() -> void:
	var body := StaticBody3D.new()
	body.name = "RopeBody"
	body.collision_layer = ZoneCarrier.LAYER_BODIES_ONLY
	body.collision_mask = 0
	var box := BoxShape3D.new()
	box.size = Vector3(fast_near.distance_to(fast_far), ROPE_BODY, ROPE_BODY)
	var shape := CollisionShape3D.new()
	shape.shape = box
	shape.position = (fast_near + fast_far) * 0.5
	_rope_body = shape
	body.add_child(shape)
	add_child(body)
