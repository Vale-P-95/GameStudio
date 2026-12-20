## Area that deals one AttackData while active.
##
## Off by default. `activate()` turns it on for one swing; each hurtbox is
## hit at most once per activation. Layer 0, mask = the opposing hurtbox
## layer (creature_hurtbox for the player, player_hurtbox for creatures).
class_name Hitbox
extends Area3D

## Emitted for every hurtbox that accepted the hit.
signal hit_confirmed(info: DamageInfo)

## Node credited as the attacker. Defaults to the scene owner.
@export var attacker: Node

var attack: AttackData
var _active := false
var _already_hit: Array[Area3D] = []


func _ready() -> void:
	monitorable = false
	monitoring = false
	if attacker == null:
		attacker = owner
	area_entered.connect(_try_hit)


func _physics_process(_delta: float) -> void:
	if not _active or not monitoring:
		return
	for area in get_overlapping_areas():
		_try_hit(area)


## Starts a swing with `attack_data`.
func activate(attack_data: AttackData) -> void:
	attack = attack_data
	_already_hit.clear()
	_active = true
	set_deferred("monitoring", true)


## Ends the swing.
func deactivate() -> void:
	_active = false
	set_deferred("monitoring", false)


func is_active() -> bool:
	return _active


func _try_hit(area: Area3D) -> void:
	if not _active or not (area is Hurtbox) or area in _already_hit:
		return
	var hurtbox: Hurtbox = area
	if hurtbox.receiver == attacker:
		return
	_already_hit.append(area)
	var info := DamageInfo.from_attack(attack, attacker, hurtbox.receiver)
	var from := (attacker as Node3D).global_position if attacker is Node3D else global_position
	var dir := hurtbox.global_position - from
	dir.y = 0.0
	info.direction = dir.normalized()
	if hurtbox.receive_hit(info):
		hit_confirmed.emit(info)
