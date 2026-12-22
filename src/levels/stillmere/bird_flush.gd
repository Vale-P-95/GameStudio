## Animals give warning (I-122): as Wren crosses into the Warden's reach a
## flock bursts up and flies away from the lake. It is written in the
## notebook; the frogs fall silent with the rest of the land (WardenApproach).
class_name BirdFlush
extends Node3D

const NOTE := &"birds_rise"
const BIRDS := 14
const LIFETIME := 6.0
const SOUND := "res://audio/sfx/sfx_bird_flush_01.wav"

## Seconds left of the current flock; zero when none is up.
var time_left := 0.0
var _birds: Array[Node3D] = []
var _speeds: Array[Vector3] = []
var _cry := AudioStreamPlayer3D.new()


func _ready() -> void:
	_cry.stream = load(SOUND)
	_cry.bus = &"SFX"
	_cry.unit_size = 14.0
	add_child(_cry)


## Sends a flock up `ahead` of the player, away from `from`.
func flush(ahead: Vector3, from: Vector3) -> void:
	_clear()
	time_left = LIFETIME
	var away := ahead - from
	away.y = 0.0
	away = away.normalized()
	var material := _ink()
	var body := _body_mesh()
	var wing := _wing_mesh()
	for i in BIRDS:
		var bird := _bird(body, wing, material)
		bird.position = ahead + Vector3(sin(i * 2.4) * 4.0, 0.3 + (i % 3) * 0.2, cos(i * 1.7) * 4.0)
		add_child(bird)
		bird.look_at(bird.global_position + away)
		_birds.append(bird)
		_speeds.append(away * (4.0 + i % 4) + Vector3.UP * (2.5 + (i % 5) * 0.4))
	_cry.global_position = ahead
	_cry.play()
	GameSession.bestiary.add_note(NOTE)


func count() -> int:
	return _birds.size()


func _process(delta: float) -> void:
	if time_left <= 0.0:
		return
	time_left -= delta
	for i in _birds.size():
		_birds[i].position += _speeds[i] * delta
		var beat := sin((LIFETIME - time_left) * 11.0 + i * 1.3) * 0.7
		(_birds[i].get_node("Left") as Node3D).rotation.z = -beat
		(_birds[i].get_node("Right") as Node3D).rotation.z = beat
	if time_left <= 0.0:
		_clear()


func _clear() -> void:
	for bird in _birds:
		bird.queue_free()
	_birds.clear()
	_speeds.clear()


## A marsh bird in ink: rounded body, head, beak, fan tail and two wings
## that hinge at the shoulder. It faces -Z.
static func _bird(body: Mesh, wing: Mesh, material: Material) -> Node3D:
	var bird := Node3D.new()
	var trunk := MeshInstance3D.new()
	trunk.mesh = body
	trunk.material_override = material
	bird.add_child(trunk)
	for side: float in [-1.0, 1.0]:
		var half := MeshInstance3D.new()
		half.name = "Left" if side < 0.0 else "Right"
		half.mesh = wing
		half.material_override = material
		half.position = Vector3(side * 0.05, 0.02, -0.04)
		half.scale.x = side
		bird.add_child(half)
	return bird


static func _ink() -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = UiPalette.LIVING_INK
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	return material


## Rings along the spine, from beak to tail: [z, half width, half height, lift].
static func _body_mesh() -> ArrayMesh:
	var rings := [
		[-0.34, 0.004, 0.004, 0.04],
		[-0.26, 0.014, 0.014, 0.045],
		[-0.22, 0.042, 0.042, 0.05],
		[-0.16, 0.032, 0.032, 0.035],
		[-0.06, 0.07, 0.065, 0.0],
		[0.06, 0.055, 0.05, 0.0],
		[0.16, 0.018, 0.012, 0.0],
		[0.30, 0.085, 0.004, 0.0],
	]
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	const SIDES := 8
	for r in rings.size() - 1:
		for k in SIDES:
			var quad: Array[Vector3] = []
			for corner: Array in [[r, k], [r + 1, k], [r + 1, k + 1], [r, k + 1]]:
				var ring: Array = rings[corner[0]]
				var angle := TAU * float(corner[1]) / SIDES
				quad.append(Vector3(cos(angle) * ring[1], ring[3] + sin(angle) * ring[2], ring[0]))
			for index: int in [0, 1, 2, 0, 2, 3]:
				tool.add_vertex(quad[index])
	return tool.commit()


## One wing, out along +X: broad at the shoulder, three feather tips.
static func _wing_mesh() -> ArrayMesh:
	var outline: Array[Vector3] = [
		Vector3(0.0, 0.0, -0.08),
		Vector3(0.22, 0.03, -0.11),
		Vector3(0.44, 0.04, -0.06),
		Vector3(0.60, 0.03, 0.02),
		Vector3(0.47, 0.025, 0.02),
		Vector3(0.55, 0.02, 0.09),
		Vector3(0.39, 0.02, 0.06),
		Vector3(0.42, 0.01, 0.14),
		Vector3(0.24, 0.01, 0.09),
		Vector3(0.0, 0.0, 0.10),
	]
	var flat := PackedVector2Array()
	for point in outline:
		flat.append(Vector2(point.x, point.z))
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for index in Geometry2D.triangulate_polygon(flat):
		tool.add_vertex(outline[index])
	return tool.commit()
