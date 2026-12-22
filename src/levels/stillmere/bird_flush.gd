## Animals give warning (I-122): as Wren crosses into the Warden's reach a
## flock bursts up and flies away from the lake. It is written in the
## notebook; the frogs fall silent with the rest of the land (WardenApproach).
class_name BirdFlush
extends Node3D

const NOTE := &"birds_rise"
const BIRDS := 14
const LIFETIME := 6.0

## Seconds left of the current flock; zero when none is up.
var time_left := 0.0
var _birds: Array[Node3D] = []
var _speeds: Array[Vector3] = []


## Sends a flock up `ahead` of the player, away from `from`.
func flush(ahead: Vector3, from: Vector3) -> void:
	_clear()
	time_left = LIFETIME
	var away := ahead - from
	away.y = 0.0
	away = away.normalized()
	var mesh := _wings()
	for i in BIRDS:
		var bird := MeshInstance3D.new()
		bird.mesh = mesh
		bird.position = ahead + Vector3(sin(i * 2.4) * 4.0, 0.3 + (i % 3) * 0.2, cos(i * 1.7) * 4.0)
		add_child(bird)
		bird.look_at_from_position(bird.position, bird.position + away)
		_birds.append(bird)
		_speeds.append(away * (4.0 + i % 4) + Vector3.UP * (2.5 + (i % 5) * 0.4))
	GameSession.bestiary.add_note(NOTE)


func count() -> int:
	return _birds.size()


func _process(delta: float) -> void:
	if time_left <= 0.0:
		return
	time_left -= delta
	for i in _birds.size():
		_birds[i].position += _speeds[i] * delta
		# Wing beat.
		_birds[i].scale.y = 0.2 + 0.8 * absf(sin((LIFETIME - time_left) * 14.0 + i))
	if time_left <= 0.0:
		_clear()


func _clear() -> void:
	for bird in _birds:
		bird.queue_free()
	_birds.clear()
	_speeds.clear()


static func _wings() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for side: float in [-1.0, 1.0]:
		tool.add_vertex(Vector3(0.0, 0.0, -0.18))
		tool.add_vertex(Vector3(side * 0.55, 0.22, 0.05))
		tool.add_vertex(Vector3(0.0, 0.0, 0.14))
	var material := StandardMaterial3D.new()
	material.albedo_color = UiPalette.LIVING_INK
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	var mesh := tool.commit()
	mesh.surface_set_material(0, material)
	return mesh
