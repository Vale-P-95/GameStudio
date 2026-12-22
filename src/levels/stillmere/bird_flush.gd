## Animals give warning (I-122): as Wren crosses into the Warden's reach a
## flock bursts up and flies away from the lake. It is written in the
## notebook; the frogs fall silent with the rest of the land (WardenApproach).
class_name BirdFlush
extends Node3D

const NOTE := &"birds_rise"
const BIRDS := 14
const MODEL := preload("res://assets/art/3d/environments/stillmere/marsh_bird/marsh_bird.glb")
## Wing beats per second.
const BEAT_HZ := 2.6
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
	for i in BIRDS:
		var bird := make_bird()
		bird.scale = Vector3.ONE * (1.15 + (i % 4) * 0.12)
		bird.position = ahead + Vector3(sin(i * 2.4) * 4.0, 0.3 + (i % 3) * 0.2, cos(i * 1.7) * 4.0)
		add_child(bird)
		var heading := away.rotated(Vector3.UP, sin(i * 5.1) * 0.22)
		bird.look_at(bird.global_position + heading + Vector3.UP * 0.45)
		_birds.append(bird)
		_speeds.append(heading * (4.0 + i % 4) + Vector3.UP * (2.5 + (i % 5) * 0.4))
	_cry.global_position = ahead
	_cry.play()
	GameSession.bestiary.add_note(NOTE)


func count() -> int:
	return _birds.size()


func _process(delta: float) -> void:
	if time_left <= 0.0:
		return
	time_left -= delta
	var age := LIFETIME - time_left
	# The climb eases off as the flock gains height.
	var climb := lerpf(1.3, 0.35, clampf(age / LIFETIME, 0.0, 1.0))
	for i in _birds.size():
		var bird := _birds[i]
		bird.position += Vector3(_speeds[i].x, _speeds[i].y * climb, _speeds[i].z) * delta
		pose(bird, age + i * 0.137, glide_amount(age, i))
		bird.rotation.x = lerpf(0.45, 0.08, clampf(age / 3.0, 0.0, 1.0))
	if time_left <= 0.0:
		_clear()


## The modelled marsh bird, painted with its vertex colours.
static func make_bird() -> Node3D:
	var bird := MODEL.instantiate() as Node3D
	var plumage := StandardMaterial3D.new()
	plumage.vertex_color_use_as_albedo = true
	plumage.cull_mode = BaseMaterial3D.CULL_DISABLED
	plumage.roughness = 0.75
	for mesh: MeshInstance3D in bird.find_children("*", "MeshInstance3D", true, false):
		mesh.material_override = plumage
	return bird


## 0 while bird `index` beats its wings, 1 while it glides: the first seconds
## are all effort, then each one rests its wings in turn.
static func glide_amount(age: float, index: int) -> float:
	if age < 2.0:
		return 0.0
	var cycle := fposmod(age + index * 0.53, 2.4)
	return smoothstep(1.3, 1.55, cycle) * (1.0 - smoothstep(2.15, 2.4, cycle))


## Sets the wings at `time` seconds: a quick downstroke with the wingtips
## trailing the arm, or held up a little and still when gliding.
static func pose(bird: Node3D, time: float, glide: float) -> void:
	var phase := time * TAU * BEAT_HZ
	var arm := lerpf(sin(phase + 0.45 * sin(phase)) * 0.75 + 0.08, 0.16, glide)
	var tip := lerpf(sin(phase - 1.1) * 0.6, -0.06, glide)
	for side: Array in [["Wing_L", "Tip_L", -1.0], ["Wing_R", "Tip_R", 1.0]]:
		var wing := bird.get_node(String(side[0])) as Node3D
		wing.rotation.z = arm * float(side[2])
		(wing.get_node(String(side[1])) as Node3D).rotation.z = tip * float(side[2])


func _clear() -> void:
	for bird in _birds:
		bird.queue_free()
	_birds.clear()
	_speeds.clear()
