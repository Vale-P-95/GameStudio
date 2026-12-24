## Draw and stow gestures (skill `godot-animation`): a one-shot over the move
## blend of PlayerAnimator, full body when standing, chest, arms and head while
## walking or running. The clips are built by wren_gesture_pack.py.
class_name WeaponGestures
extends RefCounted

const PACK := preload("res://assets/art/3d/characters/wren/char_wren_blade_gestures.glb")
const LIBRARY := &"gesture"
## Family -> [draw clip, stow clip]; the others swap at once until they have one.
const CLIPS := {
	&"blade": [&"gesture/Draw_Back", &"gesture/Stow_Back"],
	&"pole": [&"gesture/Draw_Pole", &"gesture/Stow_Pole"],
	&"crossbow": [&"gesture/Draw_Pole", &"gesture/Stow_Pole"],
	&"shortbow": [&"gesture/Draw_Bow", &"gesture/Stow_Bow"],
}
## The sling off the hip, over the first moment of the aim.
const HIP_CLIP := &"gesture/Draw_Hip"
## Share of HIP_CLIP at which the sling leaves the belt.
const HIP_SWAP := 0.45
## Share of a bow gesture over which it goes from one hand to the other.
const BOW_PASS := {true: Vector2(0.68, 0.84), false: Vector2(0.18, 0.4)}
## Share of the clip at which the weapon changes hands: draw, stow.
const SWAP := [0.45, 0.55]
## Seconds into the gesture when the standing pose under it may change unseen.
const STANCE_AT := [0.6, 0.2]
## Below this ground speed the gesture moves the whole body.
const STILL_SPEED := 0.5
## A bow keeps both arms until it has changed hands.
const BOW_CARRY_FROM := 0.85
## Share of a draw from which the carry of long weapons takes the arm.
const CARRY_FROM := 0.65
const REST_META := &"gesture_rest"

var _animator: PlayerAnimator
var _layer: AnimationNodeOneShot
var _clip: AnimationNodeAnimation
var _serial := 0
var _drawn := false
var _carry_from := CARRY_FROM


func _init(animator: PlayerAnimator) -> void:
	_animator = animator


## Adds the clips of PACK to `target` as the LIBRARY library.
static func add_clips(target: AnimationPlayer) -> void:
	if target.has_animation_library(LIBRARY):
		return
	var pack := PACK.instantiate()
	var source := pack.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	target.add_animation_library(LIBRARY, source.get_animation_library(&""))
	pack.free()


## Puts the one-shot at the end of `move_tree`, filtered to everything above
## the pelvis.
func build(move_tree: AnimationNodeBlendTree, last: StringName) -> void:
	_clip = AnimationNodeAnimation.new()
	_clip.animation = CLIPS[&"blade"][0]
	_layer = AnimationNodeOneShot.new()
	_layer.fadein_time = 0.15
	_layer.fadeout_time = 0.25
	_filter_above_pelvis(_layer, _clip.animation)
	move_tree.disconnect_node(&"output", 0)
	move_tree.add_node(&"gesture_clip", _clip)
	move_tree.add_node(&"gesture", _layer)
	move_tree.connect_node(&"gesture", 0, last)
	move_tree.connect_node(&"gesture", 1, &"gesture_clip")
	move_tree.connect_node(&"output", 0, &"gesture")


## Leaves to `layer` only what `animation` does above the pelvis.
func _filter_above_pelvis(layer: AnimationNodeOneShot, animation: StringName) -> void:
	var clip := _animator.animation_player.get_animation(animation)
	for track in clip.get_track_count():
		var path := clip.track_get_path(track)
		var bone := String(path.get_concatenated_subnames())
		var leg := PlayerAnimator.LEG_BONES.any(
			func(part: String) -> bool: return bone.contains(part)
		)
		if not leg and bone != "root" and bone != "DEF-spine" and not bone.contains("pelvis"):
			layer.set_filter_path(path, true)
	layer.filter_enabled = true


## Adds the hip reach over `last` of the aim's own tree.
func build_reach(aim_tree: AnimationNodeBlendTree, last: StringName) -> void:
	if not _animator.animation_player.has_animation(HIP_CLIP):
		return
	var clip := AnimationNodeAnimation.new()
	clip.animation = HIP_CLIP
	var layer := AnimationNodeOneShot.new()
	layer.fadein_time = 0.08
	layer.fadeout_time = 0.2
	_filter_above_pelvis(layer, HIP_CLIP)
	aim_tree.disconnect_node(&"output", 0)
	aim_tree.add_node(&"reach_clip", clip)
	aim_tree.add_node(&"reach", layer)
	aim_tree.connect_node(&"reach", 0, last)
	aim_tree.connect_node(&"reach", 1, &"reach_clip")
	aim_tree.connect_node(&"output", 0, &"reach")


## The right hand goes to the belt for the sling. Returns the seconds after
## which the sling is in it.
func reach_hip() -> float:
	if _animator.tree == null or _animator.tree.get(&"parameters/aim/reach/request") == null:
		return 0.0
	_animator.tree.set(&"parameters/aim/reach/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)
	return _animator.animation_player.get_animation(HIP_CLIP).length * HIP_SWAP


## Shows the weapon coming out or going back. Returns the seconds after which
## it changes hands; 0 means at once (no gesture: an attack, a guard or a
## family without its own clip).
func play(drawn: bool) -> float:
	var player := _animator.player
	if _animator.tree == null:
		return 0.0
	stop()
	var weapon := player.current_weapon()
	var family: StringName = weapon.family.id if weapon != null and weapon.family != null else &""
	var clips: Array = CLIPS.get(family, [])
	var asked := player.input != null and player.input.weapon_toggle_pressed
	var free := player.state == Player.State.MOVE and player.is_on_floor()
	if clips.is_empty() or not asked or not free:
		_animator.settle()
		return 0.0
	_drawn = drawn
	_carry_from = BOW_CARRY_FROM if family == &"shortbow" else CARRY_FROM
	var index := 0 if drawn else 1
	var length := _animator.animation_player.get_animation(clips[index]).length
	_clip.animation = clips[index]
	_layer.filter_enabled = false
	follow(Vector2(player.velocity.x, player.velocity.z).length())
	_animator.tree.set(
		&"parameters/move/gesture/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE
	)
	_animator.get_tree().create_timer(STANCE_AT[index], false, true).timeout.connect(
		_stance_under.bind(_serial)
	)
	return length * SWAP[index]


## Leaves the legs to the gait once Wren is on the move.
func follow(speed: float) -> void:
	if speed > STILL_SPEED:
		_layer.filter_enabled = true


## Weight of the hand's own angle for the weapon, `at` being the share of the
## gesture played: the rest is the angle it rides at on the back, so it leaves
## the back and returns to it without swinging across the face.
static func hand_weight(drawn: bool, at: float) -> float:
	if drawn:
		return smoothstep(SWAP[0], 0.95, at)
	return 1.0 - smoothstep(0.1, SWAP[1], at)


## Turns `model`, held in the hand, between the angle `seat` it has on `back`
## and its own in the grip. A long weapon instead swings the shortest way up to
## `carry`, its direction in the world when carried, whatever the wrist does.
## A blade turns its point by way of `via`, so it never flips or crosses her.
func ease_weapon(
	model: Node3D, back: Node3D, seat: Quaternion, carry := Vector3.ZERO, via := Vector3.ZERO
) -> void:
	var rest: Quaternion = model.get_meta(REST_META, model.quaternion)
	model.set_meta(REST_META, rest)
	if not running():
		model.quaternion = rest
		return
	var grip := (model.get_parent() as Node3D).global_basis
	var carried := back.global_basis.get_rotation_quaternion() * seat
	var held := grip.get_rotation_quaternion() * rest
	var tip := rest.inverse() * Vector3.FORWARD
	if carry != Vector3.ZERO:
		held = _aimed(carried, tip, carry)
	var share := hand_weight(_drawn, _played())
	var turn := carried.slerp(held, share)
	if via != Vector3.ZERO:
		var middle := _aimed(held, tip, via)
		if share < 0.5:
			turn = carried.slerp(middle, share * 2.0)
		else:
			turn = middle.slerp(held, share * 2.0 - 1.0)
	var local := grip.get_rotation_quaternion().inverse() * turn
	model.quaternion = local


## A bow comes off the back in the right hand and goes on into the left:
## `right` is the right hand's mount, `left` where it sits in the left.
func ease_bow(
	model: Node3D, right: Node3D, left: Transform3D, back: Node3D, seat: Quaternion
) -> void:
	if not running():
		return
	var at := _played()
	var over := smoothstep(BOW_PASS[_drawn].x, BOW_PASS[_drawn].y, at)
	var to_left := over if _drawn else 1.0 - over
	var carried := back.global_basis.get_rotation_quaternion() * seat
	var held := right.global_basis.get_rotation_quaternion()
	var turn := carried.slerp(held, hand_weight(_drawn, at))
	turn = turn.slerp(left.basis.get_rotation_quaternion(), to_left)
	var origin := right.global_position.lerp(left.origin, to_left)
	model.global_transform = Transform3D(Basis(turn).scaled(left.basis.get_scale()), origin)


## `turn` swung the shortest way until the model's `tip` axis points along `aim`.
static func _aimed(turn: Quaternion, tip: Vector3, aim: Vector3) -> Quaternion:
	return Quaternion((turn * tip).normalized(), aim.normalized()) * turn


## True while the gesture alone places the arms. The end of a draw hands them
## over to the carry of long weapons, so the weapon rises straight into it.
func owns_arms() -> bool:
	return running() and (not _drawn or _played() < _carry_from)


## Share of the gesture already played.
func _played() -> float:
	return (
		float(_animator.tree.get(&"parameters/move/gesture_clip/current_position"))
		/ float(_animator.tree.get(&"parameters/move/gesture_clip/current_length"))
	)


## True while a draw or a stow is on screen.
func running() -> bool:
	return _animator.tree != null and _animator.tree.get(&"parameters/move/gesture/active")


## Cuts a gesture short and settles on the stance it was leading to.
func stop() -> void:
	_serial += 1
	if not running():
		return
	_animator.tree.set(
		&"parameters/move/gesture/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_ABORT
	)
	_animator.settle()


func _stance_under(serial: int) -> void:
	if serial == _serial:
		_animator.settle()
