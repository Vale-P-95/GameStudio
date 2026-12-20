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


## Called by a Hitbox. Returns true if the hit was taken (even if blocked).
func receive_hit(info: DamageInfo) -> bool:
	if damageable != null and not damageable.can_be_hit():
		return false
	info.target = receiver
	if receiver != null and receiver.has_method("filter_hit"):
		if not receiver.filter_hit(info):
			return false
	if damageable != null:
		damageable.apply_damage(info)
	hit_received.emit(info)
	Events.hit_landed.emit(info)
	var tier := Feedback.Tier.SMALL if info.blocked else Feedback.Tier.MEDIUM
	var stop := 0.0 if info.blocked else info.hitstop
	Feedback.emit(tier, global_position + Vector3.UP * 0.9, Feedback.INK, stop)
	return true
