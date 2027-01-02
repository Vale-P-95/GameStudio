## Grey figures of people and a hand cart, to judge how wide the streets are in films and pictures
## (D-147). They are only looked at: nothing of them is solid, and the game never loads them.
extends Node3D

const TALL := 1.72
const PACE := 1.3
const SKIN := Color(0.46, 0.46, 0.48)
const WOOD := Color(0.34, 0.33, 0.32)
## Width of the cart over the wheels (m).
const CART := 1.8
## How far above and below a point of the plan the ground is looked for (m).
const REACH := 1.4

## JSON: "fermi" [[x, y, z, degrees]], "vanno" [[[x, y, z], ...]], "carretto" [[x, y, z], ...].
var plan := ""

var _walkers: Array[Node3D] = []
var _ways: Array[Curve3D] = []
var _clock := 0.0


func _ready() -> void:
	var folk: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(plan))
	for at: Array in folk.get("fermi", []):
		var one := _person()
		one.position = Vector3(at[0], at[1], at[2])
		one.rotation.y = deg_to_rad(at[3])
	for way: Array in folk.get("vanno", []):
		_send(_person(), way)
	if not folk.get("carretto", []).is_empty():
		_send(_cart(), folk["carretto"])


## Each goes to the end of its way and comes back, and starts from its own place along it.
func _physics_process(delta: float) -> void:
	_clock += delta
	for i in _walkers.size():
		var far := _ways[i].get_baked_length()
		var gone := fposmod(_clock * PACE + i * 3.7, far * 2.0)
		var back := gone > far
		var along := far * 2.0 - gone if back else gone
		var here := _ways[i].sample_baked(along)
		var next := _ways[i].sample_baked(clampf(along + (-0.6 if back else 0.6), 0.0, far))
		_walkers[i].position = _grounded(here)
		var way := next - here
		if Vector2(way.x, way.z).length() > 0.1:
			_walkers[i].rotation.y = atan2(-way.x, -way.z)


func _send(one: Node3D, way: Array) -> void:
	var curve := Curve3D.new()
	for at: Array in way:
		curve.add_point(Vector3(at[0], at[1], at[2]))
	_walkers.append(one)
	_ways.append(curve)


func _grounded(at: Vector3) -> Vector3:
	var ray := PhysicsRayQueryParameters3D.create(
		at + Vector3.UP * REACH, at + Vector3.DOWN * REACH, NarrowsPorto.WORLD_LAYER
	)
	var hit := get_world_3d().direct_space_state.intersect_ray(ray)
	return at if hit.is_empty() else hit["position"]


func _person() -> Node3D:
	var one := Node3D.new()
	add_child(one)
	var body := CapsuleMesh.new()
	body.radius = 0.23
	body.height = TALL - 0.3
	_part(one, body, Vector3(0.0, body.height * 0.5, 0.0), SKIN).scale.z = 0.75
	var head := SphereMesh.new()
	head.radius = 0.12
	head.height = 0.3
	_part(one, head, Vector3(0.0, TALL - 0.15, 0.0), SKIN)
	return one


func _cart() -> Node3D:
	var cart := Node3D.new()
	add_child(cart)
	var bed := BoxMesh.new()
	bed.size = Vector3(1.2, 0.5, 2.2)
	_part(cart, bed, Vector3(0.0, 1.0, 1.6), WOOD)
	for side: float in [-1.0, 1.0]:
		var wheel := CylinderMesh.new()
		wheel.top_radius = 0.6
		wheel.bottom_radius = 0.6
		wheel.height = 0.1
		var at := Vector3(side * (CART * 0.5 - 0.05), 0.6, 1.7)
		_part(cart, wheel, at, WOOD).rotation.z = PI / 2.0
		var shaft := BoxMesh.new()
		shaft.size = Vector3(0.07, 0.07, 1.6)
		_part(cart, shaft, Vector3(side * 0.42, 0.95, -0.2), WOOD)
	var puller := _person()
	puller.reparent(cart, false)
	return cart


static func _part(holder: Node3D, mesh: PrimitiveMesh, at: Vector3, tint: Color) -> Node3D:
	var surface := StandardMaterial3D.new()
	surface.albedo_color = tint
	surface.roughness = 0.9
	mesh.material = surface
	var part := MeshInstance3D.new()
	part.mesh = mesh
	part.position = at
	holder.add_child(part)
	return part
