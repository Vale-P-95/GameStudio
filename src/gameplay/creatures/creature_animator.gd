## Plays a creature's skeletal clips from its state (design: animazioni
## delle creature, ondata 2). Child of a Creature; finds the AnimationPlayer
## inside `Visual/Model` and adds `library` to it.
##
## Without a `library`, the clips are taken from the model's own
## AnimationPlayer (Blender rigs export them with the same six names); the
## locomotion clips are then set to loop here, because glTF carries no flag.
##
## The library holds six clips with fixed names: Idle, Walk, Run (looping)
## and Attack, Hit, Yield (one-shot). The Attack clip is time-scaled so its
## contact frame lands when the hitbox turns on (end of the windup).
##
## A model may also carry one clip per attack, named after `AttackData.id`,
## and a Roar clip. Those are authored on the attack's own timeline (windup,
## active, recovery), so each blow has its own tell; Attack is the fallback.
class_name CreatureAnimator
extends Node

const LIBRARY := &"creature"
const IDLE := &"Idle"
const WALK := &"Walk"
const RUN := &"Run"
const ATTACK := &"Attack"
const HIT := &"Hit"
const YIELD := &"Yield"
const ROAR := &"Roar"
## Posture broken, as long as the stun; a model without it plays Hit.
const STAGGER := &"Stagger"
## Exhausted loops of a cracked posture (piano A2), kept in their own library.
const TIRED_LIBRARY := &"tired"
const TIRED_IDLE := &"TiredIdle"
const TIRED_WALK := &"TiredWalk"
const TIRED_RUN := &"TiredRun"
## Slowest and fastest playback of a gait that still reads as a gait.
const SLOWEST_GAIT := 0.5
const FASTEST_GAIT := 1.8
## Longest crossfade into a blow, a hit or a yield, seconds.
const SNAP_BLEND := 0.14
## How fast the measured turn rate follows the body, per second: gently when a
## turn begins, at once when it ends, so the feet stop with the body.
const TURN_EASE := 10.0
const TURN_STOP_EASE := 25.0
## Share of the Hit clip felt from the spine up during a blow of its own: the tell must
## still be read.
const FELT_IN_ATTACK := 0.4
const FELT_IN_ATTACK_HEAVY := 0.7

@export var library: AnimationLibrary
## Ground speed (m/s) at which the Walk clip's feet do not slide.
@export var walk_speed: float = 1.2
## Ground speed (m/s) at which the Run clip's feet do not slide.
@export var run_speed: float = 4.0
## Metres from the body's axis to its feet: turning on the spot walks them round
## at this radius instead of spinning a standing body. 0 = the clip stays Idle.
@export var turn_radius: float = 0.0
## Below this speed the creature stands.
@export var idle_threshold: float = 0.15
## Fraction of the Attack clip where the blow connects.
@export_range(0.05, 0.95) var attack_contact: float = 0.4
## Crossfade between clips, seconds.
@export var blend_time: float = 0.2
## Skeleton-only scene with TiredIdle and TiredWalk for this creature's rig
## (tools/creature_pipeline/blender/rig_clips_tired.py). Optional.
@export var tired_clips: PackedScene
## The same two loops as a ready library, for two-legged rigs
## (tools/godot/build_tired_biped.gd). Used instead of `tired_clips` when set.
@export var tired_library: AnimationLibrary
## Ground speed at which the TiredWalk feet do not slide, as a share of walk_speed.
@export var tired_stride: float = 0.5
## Ground speed (m/s) at which the TiredRun feet do not slide: the limping chase
## of a cracked posture. 0 = no such clip, the normal gait takes over.
@export var tired_run_speed: float = 0.0
## Crossfade into and out of the exhausted loops, seconds.
@export var tired_blend_time: float = 0.6
## Share of the Yield clip where a held pose stops (down on one knee).
@export_range(0.05, 1.0) var pose_hold_at: float = 0.45

var _player: AnimationPlayer
var _creature: Creature
var _one_shot := &""
var _prefix := ""
var _holding := false
## Clip second of the blow and the speed to use from there on (0 = none).
var _contact_at := 0.0
var _speed_after_contact := 1.0
## True while a clip named after the running attack plays.
var _on_timeline := false
var _last_yaw := 0.0
var _hit_layer: HitLayer
var _footing: CreatureFooting
var _turn_rate := 0.0


func _ready() -> void:
	_creature = get_parent() as Creature
	_player = _find_player()
	if _creature == null or _player == null:
		push_warning("CreatureAnimator: missing creature or model AnimationPlayer")
		set_physics_process(false)
		return
	if not _creature.is_node_ready():
		# Children are ready before the parent fills its @onready fields.
		set_physics_process(false)
		await _creature.ready
		set_physics_process(true)
	if library != null:
		_prefix = "%s/" % LIBRARY
		if not _player.has_animation_library(LIBRARY):
			_player.add_animation_library(LIBRARY, library)
	else:
		for clip in [IDLE, WALK, RUN]:
			if _player.has_animation(clip):
				_player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	_creature.animated = true
	_last_yaw = _creature.visual.global_rotation.y
	_add_tired_clips()
	_add_body_layers()
	_creature.attack_started.connect(_on_attack_started)
	_creature.roar_started.connect(_on_roar_started)
	_creature.resolve.damaged.connect(_on_damaged)
	_creature.resolve.posture_broken.connect(_on_posture_broken)
	_creature.resolve.yielded.connect(_play_one_shot.bind(YIELD, 1.0))
	if _creature.has_signal(&"bowed_back"):
		_creature.connect(&"bowed_back", _play_one_shot.bind(YIELD, 1.0))
	if _creature.has_signal(&"pose_held"):
		_creature.connect(&"pose_held", _on_pose_held)
	if _creature.has_signal(&"offended"):
		_creature.connect(&"offended", _clear_one_shot)
	_player.animation_finished.connect(_on_animation_finished)
	_play(IDLE, 1.0)


## The two layers worked out over the clips: blows felt by the trunk, then feet that stand.
func _add_body_layers() -> void:
	var skeletons := _creature.visual.find_children("*", "Skeleton3D", true, false)
	if skeletons.is_empty():
		return
	var skeleton := skeletons[0] as Skeleton3D
	_hit_layer = HitLayer.new()
	_hit_layer.name = "HitLayer"
	var clip := _player.get_animation(_full(HIT)) if _player.has_animation(_full(HIT)) else null
	_hit_layer.configure(clip, skeleton)
	skeleton.add_child(_hit_layer)
	var footing := CreatureFooting.new()
	footing.name = "Footing"
	if not footing.configure(_creature, skeleton):
		footing.free()
		return
	skeleton.add_child(footing)
	_footing = footing


func _physics_process(delta: float) -> void:
	_measure_turn(delta)
	_yield_to_the_steps()
	if _footing != null:
		_footing.in_gait = _one_shot == &"" and _ground_speed() > idle_threshold
		# A blow, a fall or a roar has weight of its own.
		_footing.weight.share = 1.0 if _one_shot == &"" else 0.0
	if _holding:
		var clip := _player.get_animation(_full(YIELD))
		if (
			_player.is_playing()
			and _player.current_animation_position >= clip.length * pose_hold_at
		):
			_player.pause()
		return
	if _blow_was_broken():
		_play_one_shot(HIT, 1.0)
	if _one_shot == YIELD or (_one_shot != &"" and _player.is_playing()):
		if _contact_at > 0.0 and _player.current_animation_position >= _contact_at:
			_player.speed_scale = _speed_after_contact
			_contact_at = 0.0
		return
	_one_shot = &""
	var speed := feet_speed(
		_ground_speed(), _turn_rate, turn_radius, run_threshold(walk_speed, run_speed)
	)
	var clip := locomotion_clip(speed, idle_threshold, walk_speed, run_speed)
	if _creature.has_tired_clips and _creature.resolve.is_cracked():
		var tired := tired_clip(speed)
		if tired != &"":
			_play_tired(tired, speed)
			return
	var leaving := String(_player.current_animation).begins_with("%s/" % TIRED_LIBRARY)
	_play(clip, locomotion_scale(clip, speed, walk_speed, run_speed), _blend(leaving))


func _ground_speed() -> float:
	return Vector2(_creature.velocity.x, _creature.velocity.z).length()


## A body that walks off must move its legs: the roar or the reel that was playing gives way
## to the gait, and the rest of the reel goes on from the spine up.
func _yield_to_the_steps() -> void:
	if _one_shot not in [HIT, ROAR] or _ground_speed() < idle_threshold * 2.0:
		return
	if _one_shot == HIT and _hit_layer != null:
		_hit_layer.strike(0.0, false, 1.0, _player.current_animation_position, blend_time)
	_clear_one_shot()


func _measure_turn(delta: float) -> void:
	var yaw := _creature.visual.global_rotation.y
	if delta > 0.0:
		var rate := absf(angle_difference(_last_yaw, yaw)) / delta
		var ease_rate := TURN_EASE if rate > _turn_rate else TURN_STOP_EASE
		_turn_rate = lerpf(_turn_rate, rate, 1.0 - exp(-ease_rate * delta))
	_last_yaw = yaw


## The exhausted loop whose steps cover `speed`: idle, the dragged walk, then the
## limping chase. Empty when none does, and the caller keeps the normal gait.
func tired_clip(speed: float) -> StringName:
	if speed < idle_threshold:
		return TIRED_IDLE
	if speed <= walk_speed * tired_stride * FASTEST_GAIT:
		return TIRED_WALK
	var can_chase := tired_run_speed > 0.0 and speed <= tired_run_speed * FASTEST_GAIT
	return TIRED_RUN if can_chase and _player.has_animation(_tired(TIRED_RUN)) else &""


func _play_tired(clip: StringName, speed: float) -> void:
	var scale := 1.0
	if clip == TIRED_WALK:
		scale = clampf(speed / (walk_speed * tired_stride), SLOWEST_GAIT, FASTEST_GAIT)
	elif clip == TIRED_RUN:
		scale = clampf(speed / tired_run_speed, SLOWEST_GAIT, FASTEST_GAIT)
	var full := _tired(clip)
	if _player.current_animation != full:
		_player.play(full, tired_blend_time)
	_player.speed_scale = scale


func _tired(clip: StringName) -> StringName:
	return StringName("%s/%s" % [TIRED_LIBRARY, clip])


func _blend(leaving_tired: bool) -> float:
	return tired_blend_time if leaving_tired else blend_time


## Copies the exhausted loops of `tired_clips` onto the model's player.
func _add_tired_clips() -> void:
	if tired_library != null:
		_player.add_animation_library(TIRED_LIBRARY, tired_library)
		_creature.has_tired_clips = true
		return
	if tired_clips == null:
		return
	var scene := tired_clips.instantiate()
	var found := scene.find_children("*", "AnimationPlayer", true, false)
	var library_of_tired := AnimationLibrary.new()
	if not found.is_empty():
		for clip in [TIRED_IDLE, TIRED_WALK, TIRED_RUN]:
			var source := found[0] as AnimationPlayer
			if not source.has_animation(clip):
				continue
			var copy := source.get_animation(clip).duplicate() as Animation
			copy.loop_mode = Animation.LOOP_LINEAR
			library_of_tired.add_animation(clip, copy)
	scene.free()
	if library_of_tired.has_animation(TIRED_IDLE) and library_of_tired.has_animation(TIRED_WALK):
		_player.add_animation_library(TIRED_LIBRARY, library_of_tired)
		_creature.has_tired_clips = true


## Ground speed the feet must cover: the body's own, or the arc they walk when it
## turns on the spot. A turn alone never breaks into a run (`run_from`).
static func feet_speed(speed: float, turn_rate: float, radius: float, run_from: float) -> float:
	return maxf(speed, minf(turn_rate * radius, run_from * 0.99))


## Speed where the walk gives way to the run: the midpoint of the two natural
## speeds, or sooner when short legs cannot walk that fast.
static func run_threshold(walk_natural: float, run_natural: float) -> float:
	return minf((walk_natural + run_natural) * 0.5, walk_natural * FASTEST_GAIT)


## Idle, Walk or Run for a ground speed.
static func locomotion_clip(
	speed: float, idle_below: float, walk_natural: float, run_natural: float
) -> StringName:
	if speed < idle_below:
		return IDLE
	if speed < run_threshold(walk_natural, run_natural):
		return WALK
	return RUN


## Playback speed that keeps the feet planted, clamped to stay readable.
static func locomotion_scale(
	clip: StringName, speed: float, walk_natural: float, run_natural: float
) -> float:
	match clip:
		WALK:
			return clampf(speed / walk_natural, SLOWEST_GAIT, FASTEST_GAIT)
		RUN:
			return clampf(speed / run_natural, SLOWEST_GAIT, FASTEST_GAIT)
	return 1.0


## Playback speed that brings the contact frame to the end of `windup`.
static func attack_scale(clip_length: float, contact: float, windup: float) -> float:
	if windup <= 0.0:
		return 1.0
	return clampf(clip_length * contact / windup, 0.5, 3.0)


## True when a parry, a stone or a stun cut the attack short while its own
## clip still has something to show: the body must not finish the blow.
func _blow_was_broken() -> bool:
	if not _on_timeline or _creature.is_attacking():
		return false
	_on_timeline = false
	return _player.current_animation_length - _player.current_animation_position > 0.2


## Playback speeds of a clip authored on the attack's timeline: x until the
## contact, y after it. `extra_windup` only stretches the tell.
static func timeline_scale(clip_length: float, attack: AttackData, extra_windup: float) -> Vector2:
	var after := clip_length / maxf(attack.total_time(), 0.01)
	if attack.windup <= 0.0:
		return Vector2(after, after)
	return Vector2(after * attack.windup / (attack.windup + extra_windup), after)


func _on_attack_started(attack: AttackData) -> void:
	if not _player.has_animation(_full(attack.id)):
		var length := _player.get_animation(_full(ATTACK)).length
		_play_one_shot(ATTACK, attack_scale(length, attack_contact, attack.windup))
		return
	var clip_length := _player.get_animation(_full(attack.id)).length
	var speeds := timeline_scale(clip_length, attack, _creature.extra_windup)
	_speed_after_contact = speeds.y
	_play_one_shot(attack.id, speeds.x)
	_contact_at = attack.windup * speeds.y
	_on_timeline = true


func _on_roar_started(duration: float) -> void:
	if not _player.has_animation(_full(ROAR)):
		return
	var length := _player.get_animation(_full(ROAR)).length
	_play_one_shot(ROAR, clampf(length / maxf(duration, 0.1), 0.6, 1.6))


## A held pose (Ḫumbaba down on one knee): the Yield clip, then free again.
func _on_pose_held(held: bool) -> void:
	_holding = held
	if held:
		_play_one_shot(YIELD, 1.0)
	else:
		_clear_one_shot()
		_player.stop()


func _on_posture_broken() -> void:
	_play_one_shot(STAGGER if _player.has_animation(_full(STAGGER)) else HIT, 1.0)


## Standing still the whole body reels; on the move, in a blow or already reeling only the
## trunk does, over the clip that plays.
func _on_damaged(info: DamageInfo) -> void:
	if _one_shot == YIELD:
		return
	var busy := _creature.is_attacking()
	var reeling := _one_shot in [HIT, STAGGER]
	var whole := not busy and not reeling and _ground_speed() < idle_threshold * 2.0
	if whole:
		_play_one_shot(HIT, 1.0)
	if _hit_layer == null:
		return
	var left := Vector3.UP.cross(_creature.facing())
	var felt := 1.0
	if whole:
		felt = 0.0
	elif busy:
		felt = FELT_IN_ATTACK_HEAVY if info.heavy else FELT_IN_ATTACK
	_hit_layer.strike(left.dot(info.direction), info.heavy, felt)


func _play_one_shot(clip: StringName, speed: float) -> void:
	_contact_at = 0.0
	_on_timeline = false
	_one_shot = clip
	# stop() also throws away the pose to blend from: only for the same clip again,
	# or every blow would cut in from the walk in a single frame.
	if _player.current_animation == _full(clip):
		_player.stop()
	_play(clip, speed, blend_into(speed))


## Crossfade into a one-shot, seconds: quick clips take over sooner, so the tell
## still reads from its first frames.
func blend_into(speed: float) -> float:
	return minf(blend_time, SNAP_BLEND / maxf(speed, 0.5))


func _clear_one_shot() -> void:
	_one_shot = &""


func _on_animation_finished(anim: StringName) -> void:
	if anim == _full(YIELD):
		return
	if anim == _full(_one_shot):
		_one_shot = &""


func _play(clip: StringName, speed: float, blend := -1.0) -> void:
	var full := _full(clip)
	if _player.current_animation == full:
		_player.speed_scale = speed
		return
	_player.play(full, blend if blend >= 0.0 else blend_time)
	_player.speed_scale = speed


func _full(clip: StringName) -> StringName:
	return StringName(_prefix + clip)


func _find_player() -> AnimationPlayer:
	var model := get_parent().get_node_or_null("Visual/Model")
	if model == null:
		return null
	var found := model.find_children("*", "AnimationPlayer", true, false)
	return found[0] as AnimationPlayer if not found.is_empty() else null
