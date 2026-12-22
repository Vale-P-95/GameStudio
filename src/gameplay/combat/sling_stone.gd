## A stone thrown by the sling: a moving Hitbox that frees itself on impact.
class_name SlingStone
extends Hitbox

const DEFAULT_GRAVITY_SCALE := 0.3

@export var speed: float = 28.0
@export var lifetime: float = 2.0
@export var gravity_scale: float = DEFAULT_GRAVITY_SCALE

var velocity := Vector3.ZERO
var _age := 0.0


## Creates a ready-to-add stone.
static func create(
	from: Node, attack_data: AttackData, dir: Vector3, stone_speed: float
) -> SlingStone:
	var stone := SlingStone.new()
	stone.attacker = from
	stone.speed = stone_speed
	stone.velocity = dir.normalized() * stone_speed
	stone.collision_layer = 0
	# World (1) for bodies, creature hurtboxes (5) for areas.
	stone.collision_mask = 1 | 16
	var shape := CollisionShape3D.new()
	var sphere := SphereShape3D.new()
	sphere.radius = 0.12
	shape.shape = sphere
	stone.add_child(shape)
	var mesh := MeshInstance3D.new()
	var sphere_mesh := SphereMesh.new()
	sphere_mesh.radius = 0.08
	sphere_mesh.height = 0.16
	mesh.mesh = sphere_mesh
	stone.add_child(mesh)
	stone.attack = attack_data
	return stone


## The point to throw at so a stone thrown at `speed` drops onto `target`.
## Lifts the target by the fall over the flight time (small at sling speeds).
static func lead_for_drop(
	origin: Vector3, target: Vector3, speed: float, gravity := DEFAULT_GRAVITY_SCALE
) -> Vector3:
	var flight := origin.distance_to(target) / maxf(speed, 0.01)
	var drop := 0.5 * 9.8 * gravity * flight * flight
	return target + Vector3.UP * drop


func _ready() -> void:
	super._ready()
	body_entered.connect(_on_body_entered)
	hit_confirmed.connect(func(_info: DamageInfo) -> void: queue_free())
	activate(attack)


## A stone on wood is heard where it lands; the stone itself is gone at once.
func _on_body_entered(body: Node3D) -> void:
	if PlayerSounds.step_for(String(body.name), false) == &"wren_step_wood":
		var knock := AudioStreamPlayer3D.new()
		knock.stream = load("res://audio/sfx/sfx_stone_wood_01.wav")
		knock.bus = &"SFX"
		knock.finished.connect(knock.queue_free)
		get_parent().add_child(knock)
		knock.global_position = global_position
		knock.play()
	queue_free()


func _physics_process(delta: float) -> void:
	_age += delta
	if _age > lifetime:
		queue_free()
		return
	velocity.y -= 9.8 * gravity_scale * delta
	global_position += velocity * delta
	super._physics_process(delta)
