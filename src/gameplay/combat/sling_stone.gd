## A shot in flight, a sling's stone or a bow's arrow: a moving Hitbox that
## frees itself on impact.
class_name SlingStone
extends Hitbox

const DEFAULT_GRAVITY_SCALE := 0.3

## Ball thrown when the kind is unknown, the radius of the ball models and their outline (m).
const PLAIN_BALL := "river_stone"
const MODEL_RADIUS := 0.08
const OUTLINE := 0.0012

@export var speed: float = 28.0
@export var lifetime: float = 2.0
@export var gravity_scale: float = DEFAULT_GRAVITY_SCALE

var velocity := Vector3.ZERO
## What was thrown; null for a plain stone.
var ammo: SlingAmmoData
## Where a spent arrow goes back to; null for stones.
var quiver: SlingPouch
var _age := 0.0


## Creates a ready-to-add stone.
static func create(
	from: Node,
	attack_data: AttackData,
	dir: Vector3,
	stone_speed: float,
	kind: SlingAmmoData = null
) -> SlingStone:
	var stone := SlingStone.new()
	stone.attacker = from
	stone.speed = stone_speed
	stone.ammo = kind
	stone.velocity = dir.normalized() * stone_speed
	stone.collision_layer = 0
	# World (1) for bodies, creature hurtboxes (5) for areas.
	stone.collision_mask = 1 | 16
	var shape := CollisionShape3D.new()
	var sphere := SphereShape3D.new()
	sphere.radius = 0.12
	shape.shape = sphere
	stone.add_child(shape)
	stone.attack = attack_data
	if kind != null and kind.scene != null:
		var model := kind.scene.instantiate() as Node3D
		model.position.z = kind.scene_length
		stone.add_child(model)
		stone.basis = facing_basis(stone.velocity)
		return stone
	var ball := String(kind.id) if kind != null else PLAIN_BALL
	var ball_size := kind.ball_radius if kind != null else MODEL_RADIUS
	stone.add_child(KitPiece.create("sling_%s" % ball, OUTLINE, ball_size / MODEL_RADIUS))
	return stone


## Turns -Z along `along`.
static func facing_basis(along: Vector3) -> Basis:
	if along.length_squared() < 0.0001:
		return Basis.IDENTITY
	var up := Vector3.UP if absf(along.normalized().y) < 0.99 else Vector3.RIGHT
	return Basis.looking_at(along, up)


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
	hit_confirmed.connect(_on_hit)
	activate(attack)


## A marking ball leaves its colour on the creature it strikes.
func _on_hit(info: DamageInfo) -> void:
	var struck := info.target as Node3D
	if ammo != null and ammo.marks() and struck != null and struck.is_in_group(LockOn.GROUP):
		CreatureMark.apply(struck, ammo, global_position, velocity)
	if _is_arrow() and struck != null and struck.is_in_group(LockOn.GROUP):
		Sfx.play_at(get_parent(), global_position, "res://audio/wren/wren_arrow_flesh_%02d.wav")
	queue_free()


## A stone on wood is heard where it lands; the stone itself is gone at once.
func _on_body_entered(body: Node3D) -> void:
	if body is SlingTarget:
		(body as SlingTarget).strike(global_position, velocity)
	_sound_on(body)
	if (
		ammo != null
		and ammo.recoverable
		and not ammo.scene_path.is_empty()
		and not body is SlingTarget
	):
		SpentArrow.plant(self, global_position, get_parent())
	queue_free()


func _is_arrow() -> bool:
	return ammo != null and not ammo.scene_path.is_empty()


## What the shot sounds like where it stops.
func _sound_on(body: Node3D) -> void:
	var struck := PlayerSounds.step_for(String(body.name), false)
	var wood := struck == &"wren_step_wood"
	var format := ""
	if _is_arrow():
		if wood:
			format = "res://audio/wren/wren_arrow_wood_%02d.wav"
		elif struck == &"wren_step_stone":
			format = "res://audio/wren/wren_arrow_stone_%02d.wav"
	elif wood:
		format = "res://audio/sfx/sfx_stone_wood_%02d.wav"
	elif not body is SlingTarget:
		format = "res://audio/wren/wren_stone_ground_%02d.wav"
	if format != "":
		Sfx.play_at(get_parent(), global_position, format)


func _physics_process(delta: float) -> void:
	_age += delta
	if _age > lifetime:
		queue_free()
		return
	velocity.y -= 9.8 * gravity_scale * delta
	_advance(velocity * delta)
	if is_queued_for_deletion():
		return
	if ammo != null and ammo.scene != null:
		global_basis = facing_basis(velocity)
	super._physics_process(delta)


## Moves by `step` without skipping what lies on the way: a full shot covers
## almost a metre per tick, more than a wall or a creature's paw.
func _advance(step: Vector3) -> void:
	var query := PhysicsRayQueryParameters3D.create(
		global_position, global_position + step, collision_mask
	)
	query.collide_with_areas = true
	if attacker is CollisionObject3D:
		query.exclude = [(attacker as CollisionObject3D).get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty():
		global_position += step
		return
	# A hurtbox is struck by the overlap of the next tick, a body right here.
	global_position = hit["position"]
	if hit["collider"] is PhysicsBody3D:
		_on_body_entered(hit["collider"])
