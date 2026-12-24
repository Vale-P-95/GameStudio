## One of the small folk who stays in one place: the house spirit by the loom, the moss
## woman at her stumps, the caulker spirit in a beached boat. They turn to whoever comes
## near and greet once. A shy one is out only at night and is gone when Wren comes close,
## because seeing it means the boat will sink.
class_name LittleDweller
extends Node3D

const IDLE := &"Idle"
const TALK := &"Talk"
const BOW := &"Bow"
const MODEL := "res://assets/art/creatures/%s/%s_rigged.glb"
## Metres at which it greets, and at which its clips and model stop.
const GREETS_WITHIN := 4.0
const AWAKE_WITHIN := 35.0
const SHOWN_WITHIN := 60.0
const TURN_RATE := 3.0
const BLEND := 0.35

## Metres inside which it vanishes; 0 for the ones that are not shy.
var shy_radius := 0.0
var night_only := false

var _clips: AnimationPlayer
var _greeted := false
var _rest_yaw := 0.0
var _clock: DayNightCycle


## Places `creature` at `at`, looking along `yaw_degrees`.
static func create(creature: String, at: Vector3, yaw_degrees: float) -> LittleDweller:
	var dweller := LittleDweller.new()
	dweller.name = creature.to_pascal_case()
	dweller.position = at
	dweller._rest_yaw = deg_to_rad(yaw_degrees)
	dweller.rotation.y = dweller._rest_yaw
	var model := (load(MODEL % [creature, creature]) as PackedScene).instantiate() as Node3D
	CreatureInk.apply(model)
	CreaturePaint.apply(model)
	for part: GeometryInstance3D in model.find_children("*", "GeometryInstance3D", true, false):
		part.visibility_range_end = SHOWN_WITHIN
	dweller.add_child(model)
	dweller._clips = model.find_children("*", "AnimationPlayer", true, false)[0]
	for clip: StringName in [IDLE, TALK]:
		dweller._clips.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	dweller._clips.play(IDLE)
	return dweller


func _process(delta: float) -> void:
	var wren := get_tree().get_first_node_in_group(&"player") as Node3D
	advance(delta, wren, _hour())


## One step, with Wren where she is (null if there is none) at `hour` on the clock.
func advance(delta: float, wren: Node3D, hour: float) -> void:
	var gap := INF
	if wren != null:
		gap = wren.global_position.distance_to(global_position)
	var out := not night_only or FairyRing.is_dance_hour(hour)
	visible = out and gap > shy_radius
	_clips.active = visible and gap < AWAKE_WITHIN
	if not _clips.active:
		return
	var near := gap < GREETS_WITHIN
	var yaw := _rest_yaw
	if near:
		var to := wren.global_position - global_position
		yaw = atan2(to.x, to.z)
	rotation.y = lerp_angle(rotation.y, yaw, 1.0 - exp(-TURN_RATE * delta))
	if near and not _greeted:
		_greeted = true
		_clips.play(BOW, BLEND)
		_clips.queue(TALK)
	elif not near and _greeted:
		_greeted = false
		_clips.play(IDLE, BLEND)


func _hour() -> float:
	if _clock == null:
		_clock = get_tree().root.find_children("*", "DayNightCycle", true, false).pop_front()
	return _clock.time_of_day if _clock != null else 12.0
