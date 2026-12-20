## A stone thrown by the sling: a moving Hitbox that frees itself on impact.
class_name SlingStone
extends Hitbox

@export var speed: float = 28.0
@export var lifetime: float = 2.0
@export var gravity_scale: float = 0.3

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


func _ready() -> void:
	super._ready()
	body_entered.connect(func(_body: Node3D) -> void: queue_free())
	hit_confirmed.connect(func(_info: DamageInfo) -> void: queue_free())
	activate(attack)


func _physics_process(delta: float) -> void:
	_age += delta
	if _age > lifetime:
		queue_free()
		return
	velocity.y -= 9.8 * gravity_scale * delta
	global_position += velocity * delta
	super._physics_process(delta)
