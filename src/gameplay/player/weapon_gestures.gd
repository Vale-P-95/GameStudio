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
}
## Share of the clip at which the weapon changes hands: draw, stow.
const SWAP := [0.45, 0.55]
## Seconds into the gesture when the standing pose under it may change unseen.
const STANCE_AT := [0.6, 0.2]
## Below this ground speed the gesture moves the whole body.
const STILL_SPEED := 0.5

var _animator: PlayerAnimator
var _layer: AnimationNodeOneShot
var _clip: AnimationNodeAnimation
var _serial := 0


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
	var clip := _animator.animation_player.get_animation(_clip.animation)
	for track in clip.get_track_count():
		var path := clip.track_get_path(track)
		var bone := String(path.get_concatenated_subnames())
		var leg := PlayerAnimator.LEG_BONES.any(
			func(part: String) -> bool: return bone.contains(part)
		)
		if not leg and bone != "root" and bone != "DEF-spine" and not bone.contains("pelvis"):
			_layer.set_filter_path(path, true)
	move_tree.disconnect_node(&"output", 0)
	move_tree.add_node(&"gesture_clip", _clip)
	move_tree.add_node(&"gesture", _layer)
	move_tree.connect_node(&"gesture", 0, last)
	move_tree.connect_node(&"gesture", 1, &"gesture_clip")
	move_tree.connect_node(&"output", 0, &"gesture")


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


## True while a draw or a stow owns the arms.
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
