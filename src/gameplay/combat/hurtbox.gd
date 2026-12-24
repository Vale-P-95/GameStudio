## Area that receives hits and forwards them to a damageable component
## (HealthComponent for Wren, ResolveComponent for creatures).
##
## Put it on layer `player_hurtbox` (4) or `creature_hurtbox` (5). If the
## owner (`receiver`) defines `filter_hit(info: DamageInfo) -> bool`, it is
## asked first: returning false ignores the hit (dodge i-frames), and it may
## mark the hit blocked or parried and change `info.amount`.
class_name Hurtbox
extends Area3D

## Emitted after a hit got through the filter.
signal hit_received(info: DamageInfo)
## Emitted when a hit lands on a receiver that cannot take it now (a
## yielded creature): the kappa takes it as an offence after its bow.
signal hit_refused(info: DamageInfo)

## Node with `apply_damage(DamageInfo) -> float` and `can_be_hit() -> bool`.
@export var damageable: Node
## Node that owns this hurtbox. Defaults to the scene owner.
@export var receiver: Node
## Wins over the receiver's other hurtboxes hit by the same swing.
@export var hit_priority := 0


func _ready() -> void:
	monitoring = false
	monitorable = true
	if receiver == null:
		receiver = owner


## Called by a Hitbox for the second part struck by one swing: only the part
## loses strength. Returns true if the part could be hurt.
func receive_part_hit(info: DamageInfo) -> bool:
	var part := damageable as BreakablePart
	if part == null or not part.can_be_hit() or not part.damage_part(info):
		return false
	var at := global_position + Vector3.UP * 0.9
	Feedback.emit(Feedback.Tier.MEDIUM, at, Feedback.GOLD, 0.0)
	return true


## Called by a Hitbox. Returns true if the hit was taken (even if blocked).
func receive_hit(info: DamageInfo) -> bool:
	if damageable != null and not damageable.can_be_hit():
		info.target = receiver
		hit_refused.emit(info)
		return false
	info.target = receiver
	info.position = contact_point(info.direction)
	# A part still standing is "the right spot" (I-50).
	var weak_point: bool = damageable is BreakablePart and not damageable.is_broken()
	info.weak_point = weak_point
	if receiver != null and receiver.has_method("filter_hit"):
		if not receiver.filter_hit(info):
			return false
	var victim := WeaponEffects.victim_of(damageable)
	if victim != null and not info.blocked:
		WeaponEffects.before_hit(info, victim)
	if damageable != null:
		damageable.apply_damage(info)
	if victim != null and not info.blocked:
		WeaponEffects.after_hit(info, victim)
	hit_received.emit(info)
	Events.hit_landed.emit(info)
	var at := global_position + Vector3.UP * 0.9
	if info.blocked:
		Feedback.emit(Feedback.Tier.SMALL, at, Feedback.INK, 0.0)
	elif weak_point:
		Feedback.emit(Feedback.Tier.MEDIUM, at, Feedback.GOLD, Feedback.WEAK_POINT_HITSTOP)
	else:
		Feedback.emit(Feedback.Tier.MEDIUM, at, Feedback.INK, info.hitstop)
	return true


## Where a blow coming along `direction` meets this hurtbox: on the near side
## of its shape, not at its centre.
func contact_point(direction: Vector3) -> Vector3:
	var centre := global_position
	var radius := 0.4
	for child in get_children():
		var holder := child as CollisionShape3D
		if holder == null or holder.shape == null:
			continue
		centre = holder.global_position
		var box := holder.shape.get_debug_mesh().get_aabb()
		radius = minf(box.size.x, box.size.z) * 0.5
		break
	return centre - direction * radius
