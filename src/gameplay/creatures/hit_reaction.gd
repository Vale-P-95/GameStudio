## How a creature's body answers, in code and on top of whatever clip plays:
## it shudders while a blow is held, leans away from it and springs back,
## flashes, and its outline gathers light through a windup with a glint just
## before the strike. Visual only: it never touches timing or collision.
class_name HitReaction
extends Node

## Seconds before the strike at which the glint fires.
const GLINT_LEAD := 0.2
const SPRING := 190.0
const DAMPING := 17.0
const FLASH_FADE := 9.0
## Height of the glint over the feet, by body size.
const GLINT_HEIGHT: Array[float] = [1.0, 1.7, 2.6, 3.6]
## Attacks at least this shaky that do not travel hit the ground hard.
const SLAM_SHAKE := 0.3

## Metres of shudder and degrees of lean, light and heavy.
@export var jitter_light := 0.045
@export var jitter_heavy := 0.09
@export var lean_light := 7.0
@export var lean_heavy := 13.0

var fx: ImpactFx
var flash := 0.0
var charge := 0.0

var _creature: Creature
var _model: Node3D
var _lean := Vector2.ZERO
var _lean_speed := Vector2.ZERO
var _jitter_left := 0.0
var _jitter := 0.0
var _jitter_axis := Vector3.RIGHT
var _frame := 0
var _applied_position := Vector3.ZERO
var _applied_lean := Vector2.ZERO
var _last_usec := 0
var _glinted := false
var _struck := false


func _ready() -> void:
	_creature = get_parent() as Creature
	_model = _creature.visual.get_node_or_null("Model") as Node3D
	fx = ImpactFx.new()
	add_child(fx)
	_creature.resolve.damaged.connect(hit)
	_creature.resolve.posture_broken.connect(_on_posture_broken)
	_creature.attack_started.connect(_on_attack_started)
	_last_usec = Time.get_ticks_usec()


## A blow landed: shudder, lean, flash, slash and debris.
func hit(info: DamageInfo) -> void:
	var strong := info.heavy or info.weak_point
	_jitter = jitter_heavy if strong else jitter_light
	_jitter_left = maxf(info.hitstop, 0.05) + 0.06
	flash = 1.0 if strong else 0.7
	var direction := info.direction
	if direction == Vector3.ZERO:
		direction = -_creature.facing()
	_jitter_axis = direction.cross(Vector3.UP).normalized()
	if _model != null:
		var frame := _creature.visual.global_basis.orthonormalized()
		frame *= Basis(Vector3.UP, _model.rotation.y)
		var local := frame.inverse() * direction
		var amount := deg_to_rad(lean_heavy if strong else lean_light)
		_lean_speed += Vector2(local.z, -local.x) * amount * 17.0
	var at := info.position
	if at == Vector3.ZERO:
		at = _creature.get_lock_on_point()
	var tilt := randf_range(-0.7, 0.7) + (PI * 0.25 if info.heavy else -PI * 0.2)
	var tint := Color(1.0, 0.82, 0.35) if info.weak_point else Color(1.0, 0.84, 0.5)
	fx.star(at, 1.6 if strong else 1.05, tilt, tint, 1.0 if strong else 0.6)
	fx.debris(at, direction, _creature.data.surface, 1.0 if strong else 0.6)


func _process(delta: float) -> void:
	var now := Time.get_ticks_usec()
	var real := minf((now - _last_usec) / 1_000_000.0, 0.05)
	_last_usec = now
	_jitter_left = maxf(_jitter_left - real, 0.0)
	flash = move_toward(flash, 0.0, FLASH_FADE * real)
	_step_attack_tell()
	_paint()
	if _model == null:
		return
	# The lean runs on game time, so hit-stop holds the body where it was hit.
	var step := minf(delta, 1.0 / 30.0)
	_lean_speed += (-SPRING * _lean - DAMPING * _lean_speed) * step
	_lean += _lean_speed * step
	var shake := Vector3.ZERO
	if _jitter_left > 0.0:
		_frame += 1
		var side := 1.0 if _frame % 2 == 0 else -1.0
		var strength := _jitter * GameSession.accessibility.shake_strength
		shake = _creature.visual.global_basis.inverse() * _jitter_axis * side * strength
	_model.position += shake - _applied_position
	_model.rotation.x += _lean.x - _applied_lean.x
	_model.rotation.z += _lean.y - _applied_lean.y
	_applied_position = shake
	_applied_lean = _lean


func _step_attack_tell() -> void:
	var left := _creature.strike_in
	var attack := _creature.current_attack
	if left < 0.0 or attack == null:
		if _struck and _creature.is_attacking():
			_struck = false
			_slam(attack)
		charge = 0.0
		return
	_struck = true
	charge = clampf(1.0 - left / maxf(attack.windup, 0.01), 0.0, 1.0)
	if left > GLINT_LEAD or _glinted or attack.jumpable:
		return
	_glinted = true
	flash = maxf(flash, 0.45)
	var colour := Creature.TELEGRAPH_PARRYABLE if attack.parryable else Creature.TELEGRAPH_DODGE
	var head := _creature.global_position + _creature.facing() * 0.5
	head.y += GLINT_HEIGHT[_creature.data.size]
	fx.star(head, 1.1, 0.0, colour, 1.0)


func _slam(attack: AttackData) -> void:
	if attack == null or attack.shake < SLAM_SHAKE or attack.travel_speed > 0.0:
		return
	var at := _creature.global_position + _creature.facing() * minf(attack.reach, 4.0) * 0.6
	fx.ring(at, clampf(attack.reach, 2.0, 7.0))


func _paint() -> void:
	var overlay := _overlay()
	if overlay == null:
		return
	overlay.set_shader_parameter(&"charge", charge)
	overlay.set_shader_parameter(
		&"flash", 0.0 if GameSession.accessibility.reduce_flashing else flash
	)


func _on_attack_started(_attack: AttackData) -> void:
	_glinted = false


func _on_posture_broken() -> void:
	_lean_speed.x -= deg_to_rad(lean_heavy) * 20.0
	fx.ring(_creature.global_position, 5.0)
	fx.star(_creature.get_lock_on_point(), 2.4, 0.3, Color(1.0, 0.82, 0.35), 1.0)


## The overlay the creature draws its tell with; null on a placeholder body.
func _overlay() -> ShaderMaterial:
	if _model == null:
		return null
	for node in _model.find_children("*", "MeshInstance3D", true, false):
		return (node as MeshInstance3D).material_overlay as ShaderMaterial
	return null
