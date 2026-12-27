## The Wild Man of Stillmere (design/mechanics/incontro-uomo-selvatico.md): he is not
## fought. He leans on his club, studies whoever comes, talks and teaches. Struck, he
## frightens: the club comes down, leaves fall, and the shout drives Wren back unhurt.
##
## The node is the ground under his feet; he looks along its +Z. Who tells him where to be
## and what to say is WildManScenes.
class_name WildMan
extends Node3D

## He got to the end of `walk`.
signal arrived
## Wren struck him, or swung a weapon at him twice.
signal wronged
## The club hit the ground at `at`.
signal pounded(at: Vector3)

## How he rests between two gestures.
enum Rest { PLANTED, SEATED }

const LOOPS: Array[StringName] = [&"Idle", &"Study", &"Talk", &"Walk", &"CarryIdle", &"SitIdle"]
const REST_CLIPS: Array[StringName] = [&"Idle", &"SitIdle"]
## Ground speed of the clip "Walk" (m/s) and how fast he turns while walking (rad/s).
const WALK_SPEED := 1.104
const TURN_SPEED := 1.9
## Pose memory of his body: how much it gives, how much the muscles swell, how quickly it
## comes back (see CreatureData). Hair, beard and herbs hang by themselves.
const FLESH := Vector3(0.9, 0.2, 1.9)
## Seconds to blend between two clips, and to get up to walking speed.
const BLEND := 0.35
const START_TIME := 0.5
## Seconds in which the pace dies when something cuts the walk short.
const STOP_TIME := 0.3
## Closer than this to a point of the walk, the next one is taken (m).
const REACHED := 0.3
## He stops while Wren stands this close in front of him (m).
const POLITE := 1.3
## Half the angle, in radians, of what counts as in front of him.
const IN_FRONT := 0.75
## Seconds of the clip "Scare" at which the club lands and the shout starts.
const POUND_AT := 1.02
const SHOUT_AT := 1.9
## Where the club lands, from his feet.
const CLUB_TIP := Vector3(-0.56, 0.0, 0.3)
## The shout pushes whoever is this close (m), this hard (m/s). It never takes health.
const SHOUT_REACH := 5.0
const SHOUT_PUSH := 7.0
## A swing this close to him is an insult; the second within this time wrongs him (m, s).
const INSULT_REACH := 4.0
const INSULT_TIME := 12.0
## He keeps his eyes on Wren from this far (m).
const NOTICE := 14.0
const SOUND := "res://audio/sfx/sfx_wild_man_%s_%02d.wav"
## Sounds of the clips: clip, second, sound. Missing files are simply not heard.
const CUES: Array[Array] = [
	[&"Sniff", 1.35, &"sniff"],
	[&"Sniff", 2.27, &"sniff"],
	[&"Teach", 6.42, &"club"],
	[&"Hit", 0.12, &"grunt"],
	[&"Scare", POUND_AT, &"club"],
	[&"Scare", SHOUT_AT, &"shout"],
]

## Callable(x, z) -> float: height of the ground.
var ground := Callable()
## Whom he watches; found in the group "player" when left empty.
var wren: Node3D
var rest := Rest.PLANTED
## The pose memory on his body; null when it is off.
var living: LivingBody

var _queue: Array[StringName] = []
var _way: Array[Vector2] = []
var _pace := 0.0
var _last_at := 0.0
var _insult_left := 0.0
## Gestures asked for while he was busy: all the short ones, and the last loop.
var _wanted: Array[StringName] = []
var _sounds: Dictionary[StringName, AudioStreamPlayer3D] = {}
var _gaze := SasabonsamGaze.new()
var _footing := CreatureFooting.new()

@onready var _clips: AnimationPlayer = $Model.find_children("*", "AnimationPlayer", true, false)[0]
@onready var _skeleton: Skeleton3D = $Model.find_children("*", "Skeleton3D", true, false)[0]
@onready var _leaves: LeafFall = $LeafFall


func _ready() -> void:
	for clip in LOOPS:
		_clips.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	_clips.animation_finished.connect(_on_clip_finished)
	_gaze.name = "Gaze"
	_footing.name = "Footing"
	_footing.configure(self, _skeleton)
	_skeleton.add_child(_footing)
	_skeleton.add_child(_gaze)
	CreatureInk.apply($Model)
	CreaturePaint.apply($Model)
	living = LivingBody.attach($Model, self)
	if living != null:
		living.tune(FLESH.x, FLESH.y, FLESH.z)
	for cue in CUES:
		_add_sound(cue[2])
	_play(_rest_clip(), 0.0)


func _physics_process(delta: float) -> void:
	_insult_left = maxf(_insult_left - delta, 0.0)
	_find_wren()
	var near := wren != null and _flat_distance(wren.global_position) < NOTICE
	_gaze.target = wren if near and not is_frightening() else null
	if is_walking():
		_walk(delta)
	elif _pace > 0.0:
		_coast(delta)
	_footing.in_gait = is_walking() and current_clip() == &"Walk"
	_run_cues()


## True from the first step to the last, the club going up and down included.
func is_walking() -> bool:
	return not _way.is_empty()


## True while he pounds and shouts.
func is_frightening() -> bool:
	return current_clip() == &"Scare" or &"Scare" in _queue


## Clip being played.
func current_clip() -> StringName:
	return _clips.current_animation


## Plays a gesture once he is free to: after the walk, or after he got up. Loops go on until
## `settle` or the next gesture; the others go back to rest by themselves.
func gesture(clip: StringName) -> void:
	if is_walking() or is_frightening() or current_clip() in [&"StandUp", &"ClubDown"]:
		_want(clip)
	elif rest == Rest.SEATED:
		_stand_up()
		_want(clip)
	elif current_clip() != clip:
		_wanted.clear()
		_play(clip)


## Back to the rest he is in.
func settle() -> void:
	_wanted.clear()
	if not is_walking() and not is_frightening() and current_clip() in LOOPS:
		_play(_rest_clip())


## Shoulders the club and walks through `way` (x, z), then plants it again.
func walk(way: Array[Vector2]) -> void:
	if way.is_empty() or is_frightening():
		return
	var moving := is_walking()
	_way = way.duplicate()
	if moving:
		return
	_pace = 0.0
	if rest == Rest.SEATED:
		_stand_up()
		_queue.append(&"ClubUp")
	else:
		_queue.assign([])
		_play(&"ClubUp")


## Puts him somewhere at once, looking at `toward` (x, z).
func stand_at(at: Vector2, toward: Vector2, how: Rest = Rest.PLANTED) -> void:
	_way.clear()
	_queue.clear()
	_wanted.clear()
	_pace = 0.0
	rest = how
	position = Vector3(at.x, _height(at), at.y)
	rotation.y = atan2(toward.x - at.x, toward.y - at.y)
	_play(_rest_clip(), 0.0)


## The club comes down, he makes himself huge and shouts.
func frighten() -> void:
	if is_frightening():
		return
	_way.clear()
	_wanted.clear()
	_queue.clear()
	if rest == Rest.SEATED:
		_stand_up()
	elif _shouldered():
		_play(&"ClubDown")
	else:
		_play(&"Scare", 0.15)
		return
	_queue.append(&"Scare")


## Hurtbox hook: no blow takes anything from him, but he does not forget it.
func filter_hit(info: DamageInfo) -> bool:
	if info.attacker != null and info.attacker.is_in_group(&"player"):
		_wrong()
	return false


## True if a push from him reaches `who`.
func reaches(who: Node3D) -> bool:
	return _flat_distance(who.global_position) <= SHOUT_REACH


func _find_wren() -> void:
	if is_instance_valid(wren):
		return
	wren = get_tree().get_first_node_in_group(&"player") as Node3D
	if wren != null and wren.has_signal(&"attack_started"):
		wren.connect(&"attack_started", _on_swing)


## A weapon swung under his nose: he makes himself big once, the second time he has had enough.
func _on_swing(_attack: AttackData) -> void:
	if is_frightening() or _flat_distance(wren.global_position) > INSULT_REACH:
		return
	if _insult_left > 0.0:
		_wrong()
		return
	_insult_left = INSULT_TIME
	if rest == Rest.PLANTED and not is_walking() and _queue.is_empty():
		_play(&"Hit", 0.12)


func _wrong() -> void:
	if is_frightening():
		return
	_insult_left = 0.0
	frighten()
	wronged.emit()


func _want(clip: StringName) -> void:
	_wanted.assign(_wanted.filter(func(old: StringName) -> bool: return not old in LOOPS))
	if not clip in _wanted:
		_wanted.append(clip)


func _stand_up() -> void:
	rest = Rest.PLANTED
	_queue.clear()
	_play(&"StandUp")


func _shouldered() -> bool:
	return current_clip() in [&"Walk", &"CarryIdle", &"ClubUp"]


func _rest_clip() -> StringName:
	return REST_CLIPS[rest]


func _play(clip: StringName, blend := BLEND) -> void:
	_last_at = -0.001
	_clips.play(clip, blend)


func _on_clip_finished(clip: StringName) -> void:
	if not _queue.is_empty():
		_play(_queue.pop_front(), 0.2)
	elif clip == &"ClubUp":
		_play(&"Walk")
	elif not _wanted.is_empty():
		_play(_wanted.pop_front())
	else:
		_play(_rest_clip())
	if clip == &"ClubDown" and not is_frightening():
		arrived.emit()


## He always goes the way he looks, and turns as he goes: no foot ever slides sideways.
func _walk(delta: float) -> void:
	if not current_clip() in [&"Walk", &"CarryIdle"]:
		return
	var here := Vector2(position.x, position.z)
	var left := _way[0] - here
	var looks := Vector2(sin(rotation.y), cos(rotation.y))
	var passed := left.length() < 1.2 and left.dot(looks) < 0.0
	if left.length() < REACHED or passed:
		_way.pop_front()
		if _way.is_empty():
			_coast(delta)
			_play(&"ClubDown")
			return
		left = _way[0] - here
	var blocked := _blocked(looks, left)
	_pace = move_toward(_pace, 0.0 if blocked else _braking(left.length()), delta / START_TIME)
	if (_pace == 0.0) != (current_clip() == &"CarryIdle"):
		_play(&"CarryIdle" if _pace == 0.0 else &"Walk")
	if current_clip() == &"Walk":
		_clips.speed_scale = maxf(_pace, 0.3)
	var turn := angle_difference(rotation.y, atan2(left.x, left.y))
	rotation.y += clampf(turn, -TURN_SPEED * delta, TURN_SPEED * delta) * _pace
	here += Vector2(sin(rotation.y), cos(rotation.y)) * WALK_SPEED * _pace * delta
	position = Vector3(here.x, _height(here), here.y)


## Nobody stops in one instant: the last of the pace dies while the next clip comes in.
func _coast(delta: float) -> void:
	_pace = move_toward(_pace, 0.0, delta / STOP_TIME)
	var at := Vector2(position.x, position.z)
	at += Vector2(sin(rotation.y), cos(rotation.y)) * WALK_SPEED * _pace * delta
	position = Vector3(at.x, _height(at), at.y)


## Share of the pace he may keep with `left` metres to go, to arrive already slow.
func _braking(left: float) -> float:
	if _way.size() > 1:
		return 1.0
	return clampf(sqrt(maxf(left - REACHED, 0.0) / (0.5 * WALK_SPEED * START_TIME)), 0.3, 1.0)


## Wren stands in his way: close, before him, and the way goes through them.
func _blocked(looks: Vector2, way: Vector2) -> bool:
	if wren == null:
		return false
	var to := Vector2(wren.global_position.x, wren.global_position.z)
	to -= Vector2(global_position.x, global_position.z)
	if to.length() > POLITE:
		return false
	return absf(to.angle_to(looks)) < IN_FRONT and absf(to.angle_to(way)) < IN_FRONT


func _run_cues() -> void:
	if current_clip() != &"Walk":
		_clips.speed_scale = 1.0
	var clip := current_clip()
	var now := _clips.current_animation_position if clip != &"" else 0.0
	for cue in CUES:
		if cue[0] == clip and cue[1] > _last_at and cue[1] <= now:
			_sounds[cue[2]].play()
			if clip == &"Scare":
				if cue[1] == POUND_AT:
					_pound()
				else:
					_shout()
	_last_at = now


func _pound() -> void:
	var at := to_global(CLUB_TIP)
	Feedback.emit(Feedback.Tier.LARGE, at, Feedback.DUST, 0.0)
	_leaves.shake_down()
	pounded.emit(at)


## Air and fear, not a blow: Wren is pushed back and keeps all their health.
func _shout() -> void:
	if wren == null or not reaches(wren):
		return
	var push := DamageInfo.new()
	push.attacker = self
	push.parryable = false
	push.knockback = SHOUT_PUSH
	push.direction = wren.global_position - global_position
	push.direction.y = 0.0
	push.direction = push.direction.normalized()
	for node in wren.find_children("*", "Area3D", true, false):
		if node is Hurtbox:
			(node as Hurtbox).receive_hit(push)
			return


func _height(at: Vector2) -> float:
	return float(ground.call(at.x, at.y)) if ground.is_valid() else position.y


func _flat_distance(to: Vector3) -> float:
	return Vector2(to.x - global_position.x, to.z - global_position.z).length()


func _add_sound(sound: StringName) -> void:
	if _sounds.has(sound):
		return
	var player := AudioStreamPlayer3D.new()
	player.bus = &"SFX"
	player.unit_size = 9.0
	player.max_distance = 70.0
	player.position.y = 0.2 if sound == &"club" else 1.8
	var takes := AudioStreamRandomizer.new()
	takes.random_pitch = 1.05
	var n := 1
	while ResourceLoader.exists(SOUND % [sound, n]):
		takes.add_stream(-1, load(SOUND % [sound, n]))
		n += 1
	player.stream = takes if n > 1 else null
	add_child(player)
	_sounds[sound] = player
