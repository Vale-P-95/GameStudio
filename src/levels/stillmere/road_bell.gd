## The travellers' bell on the Archive road (I-156): the first thing Wren can
## aim the sling at, well before anything that bites. A stone makes it ring and
## swing; the wind moves it a little.
class_name RoadBell
extends Node3D

const MODEL := "res://assets/art/3d/environments/stillmere/road_bell/road_bell.glb"
const RING := "res://audio/sfx/sfx_bell_road_01.wav"
## Middle of the bell under its hook, and its size for the collision, metres.
const BELL_CENTRE := Vector3(0.0, -0.33, 0.0)
const BELL_RADIUS := 0.25
const BELL_HEIGHT := 0.5
const POST_SIZE := Vector3(0.24, 3.0, 0.24)

## Swing speed given by a stone, radians per second for each m/s.
@export var push: float = 0.085
## Natural speed of the swing (radians per second) and how fast it dies.
@export var swing_rate: float = 5.2
@export var damping: float = 0.55
@export var max_angle_degrees: float = 38.0
## Sway in the wind, degrees.
@export var wind_degrees: float = 1.2

## Swing around X and Z, radians, and its speed.
var swing := Vector2.ZERO
var _speed := Vector2.ZERO
var _bell: Node3D
var _voice: AudioStreamPlayer3D
var _time := 0.0


func _ready() -> void:
	var model := (load(MODEL) as PackedScene).instantiate() as Node3D
	add_child(model)
	_bell = model.find_child("Bell", true, false) as Node3D
	for node in model.find_children("*", "MeshInstance3D", true, false):
		_ink(node as MeshInstance3D)
	var post := StaticBody3D.new()
	post.collision_layer = StillmereWorld.LAYER_WORLD
	var trunk := BoxShape3D.new()
	trunk.size = POST_SIZE
	post.add_child(_shape(trunk))
	post.position.y = POST_SIZE.y * 0.5
	add_child(post)
	var target := SlingTarget.new()
	target.name = "Target"
	target.collision_layer = StillmereWorld.LAYER_WORLD
	target.collision_mask = 0
	var barrel := CylinderShape3D.new()
	barrel.radius = BELL_RADIUS
	barrel.height = BELL_HEIGHT
	target.add_child(_shape(barrel))
	add_child(target)
	target.position = to_local(_bell.global_position) + BELL_CENTRE
	target.struck.connect(_on_struck)
	_voice = AudioStreamPlayer3D.new()
	_voice.stream = load(RING)
	_voice.bus = &"SFX"
	_voice.unit_size = 14.0
	_voice.max_polyphony = 3
	target.add_child(_voice)


func _process(delta: float) -> void:
	_time += delta
	step(delta)
	var wind := deg_to_rad(wind_degrees) * sin(_time * 1.3) * (0.6 + 0.4 * sin(_time * 0.37))
	_bell.rotation = Vector3(swing.x + wind * 0.4, 0.0, swing.y + wind)


## Advances the swing by `delta` seconds: a damped pendulum.
func step(delta: float) -> void:
	_speed -= swing * swing_rate * swing_rate * delta
	_speed *= exp(-damping * delta)
	swing += _speed * delta
	swing = swing.limit_length(deg_to_rad(max_angle_degrees))


func _on_struck(at: Vector3, velocity: Vector3) -> void:
	# The bell hangs down, so a push toward +Z turns it back around X.
	var way := global_basis.inverse() * velocity
	_speed += Vector2(-way.z, way.x) * push
	_voice.pitch_scale = randf_range(0.985, 1.015)
	_voice.play()
	Feedback.emit(Feedback.Tier.SMALL, at, Feedback.GOLD, 0.0)


static func _shape(shape: Shape3D) -> CollisionShape3D:
	var node := CollisionShape3D.new()
	node.shape = shape
	return node


## The thin sepia outline of the world, on each surface.
static func _ink(mesh: MeshInstance3D) -> void:
	for i in mesh.mesh.get_surface_count():
		var inked := mesh.mesh.surface_get_material(i).duplicate() as Material
		inked.next_pass = LandDressing.ink_material()
		mesh.set_surface_override_material(i, inked)
