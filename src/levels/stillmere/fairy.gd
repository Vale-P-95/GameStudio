## One of the fairies of the reeds: 35 cm, always on the wing. It is told where to be and
## what to look at, and gets there on a soft spring, leaning into its flight; the clip follows
## from how fast it goes. FairyRing decides the rest.
class_name Fairy
extends Node3D

const IDLE := &"Idle"
const WALK := &"Walk"
const RUN := &"Run"
const DANCE := &"Dance"
const BOW := &"Bow"
const LOOPS: Array[StringName] = [IDLE, WALK, RUN, DANCE]
## The spring that pulls it to its place (1/s2) and its damping (1/s): just short of critical,
## so it settles with a breath and never swings.
const PULL := 9.0
const DAMPING := 5.4
const TOP_SPEED := 3.2
const TOP_PUSH := 9.0
## Speeds (m/s) from which it flies and hurries, and how far below them it stops doing so.
const FLIES_AT := 0.35
const HURRIES_AT := 1.4
const SLACK := 0.15
## Lean for each m/s, its limit, and how fast it turns (1/s).
const LEAN := 0.22
const LEAN_MAX := 0.5
const TURN_RATE := 4.5
const BLEND := 0.35

## Where it wants to be, in the space of its parent.
var goal := Vector3.ZERO
## What it faces, in the space of its parent. While dancing it faces the way it flies.
var watched := Vector3.FORWARD
var dancing := false
var velocity := Vector3.ZERO
## Share of its size it shows, 0..1: it comes and goes by growing and shrinking, never at once.
var shown := 1.0:
	set(value):
		if shown == value:
			return
		shown = value
		visible = shown > 0.0
		if visible:
			basis = basis.orthonormalized().scaled(Vector3.ONE * shown)

var _clips: AnimationPlayer
var _bowing := false
var _yaw := 0.0
var _lean := Vector2.ZERO


## Takes the instantiated model; `beat` staggers the clips so no two fairies move alike.
func setup(model: Node3D, beat: float) -> void:
	add_child(model)
	CreatureInk.apply(model)
	CreaturePaint.apply(model)
	_clips = model.find_children("*", "AnimationPlayer", true, false)[0]
	for clip in LOOPS:
		_clips.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	_clips.animation_finished.connect(func(_clip: StringName) -> void: _bowing = false)
	_clips.speed_scale = 0.94 + 0.12 * beat
	_clips.play(IDLE)
	_clips.seek(beat * _clips.current_animation_length, true)


## A greeting; it stays where it is until the bow is over.
func bow() -> void:
	_bowing = true
	_clips.play(BOW, BLEND)


## Moves by `delta` seconds towards `goal`.
func fly(delta: float) -> void:
	velocity = steer(position, velocity, goal, delta)
	position += velocity * delta
	var level := Vector2(velocity.x, velocity.z)
	var look := Vector2(watched.x - position.x, watched.z - position.z)
	if dancing and level.length() > SLACK:
		look = level
	if look.length_squared() > 0.0001:
		_yaw = lerp_angle(_yaw, atan2(look.x, look.y), 1.0 - exp(-TURN_RATE * delta))
	# The lean is felt in its own axes: forward when it goes ahead, aside when it slips aside.
	var own := level.rotated(_yaw)
	var lean := (Vector2(-own.x, own.y) * LEAN).limit_length(LEAN_MAX)
	_lean = _lean.lerp(lean, 1.0 - exp(-TURN_RATE * delta))
	var leaning := Basis.from_euler(Vector3(_lean.y, 0.0, _lean.x))
	basis = (Basis(Vector3.UP, _yaw) * leaning).scaled(Vector3.ONE * maxf(shown, 0.001))
	if not _bowing:
		_show(clip_for(velocity.length(), _clips.current_animation, dancing))


## Stops the clip when nobody is near enough to see it.
func rest(asleep: bool) -> void:
	_clips.active = not asleep


## The speed after `delta` seconds on the spring from `at` to `to`.
static func steer(at: Vector3, speed: Vector3, to: Vector3, delta: float) -> Vector3:
	var push := ((to - at) * PULL - speed * DAMPING).limit_length(TOP_PUSH)
	return (speed + push * delta).limit_length(TOP_SPEED)


## The clip for a flight at `speed`; `playing` keeps it from flickering at the thresholds.
static func clip_for(speed: float, playing: StringName, in_dance: bool) -> StringName:
	if speed > HURRIES_AT - (SLACK if playing == RUN else 0.0):
		return RUN
	if in_dance:
		return DANCE
	if speed > FLIES_AT - (SLACK if playing == WALK or playing == RUN else 0.0):
		return WALK
	return IDLE


func _show(clip: StringName) -> void:
	if _clips.current_animation != clip:
		_clips.play(clip, BLEND)
