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
## The things each one keeps by its side (S-PP2..4): a node of the kit per creature.
const KIT := "res://assets/art/3d/props/piccolo_popolo_kit/piccolo_popolo_kit.glb"
const THINGS := {"domovoj": "Domovoj", "klabautermann": "Caulker", "donna_muschio": "Moss"}
## The embers in the domovoj's pot, from the dweller's origin.
const EMBERS := Vector3(-0.2, 0.2, 0.24)
## Said when it greets Wren; the caulker spirit is only ever heard knocking in the hull.
const VOICES := {
	"domovoj": "res://audio/sfx/sfx_domovoj_voice_%02d.wav",
	"donna_muschio": "res://audio/sfx/sfx_moss_woman_voice_%02d.wav",
}
const KNOCK := "res://audio/sfx/sfx_klabautermann_knock_%02d.wav"
## Seconds between one round of knocks and the next.
const KNOCK_EVERY := 11.0
## Metres at which it greets, and at which its clips and model stop.
const GREETS_WITHIN := 4.0
const AWAKE_WITHIN := 35.0
const SHOWN_WITHIN := 60.0
const TURN_RATE := 3.0
const BLEND := 0.35

## Metres inside which it vanishes; 0 for the ones that are not shy.
var shy_radius := 0.0
var night_only := false

var _body: Node3D
var _clips: AnimationPlayer
var _greeted := false
var _creature: String
var _knock_in := 2.0
var _clock: DayNightCycle


## Places `creature` at `at`, looking along `yaw_degrees`. Without its model the spot stays empty.
static func create(creature: String, at: Vector3, yaw_degrees: float) -> LittleDweller:
	var dweller := LittleDweller.new()
	dweller.name = creature.to_pascal_case()
	dweller._creature = creature
	dweller.position = at
	dweller.rotation.y = deg_to_rad(yaw_degrees)
	var model := CreatureModel.instance(MODEL % [creature, creature])
	if model == null:
		return dweller
	CreatureInk.apply(model)
	CreaturePaint.apply(model)
	for part: GeometryInstance3D in model.find_children("*", "GeometryInstance3D", true, false):
		part.visibility_range_end = SHOWN_WITHIN
	dweller.add_child(model)
	dweller._body = model
	dweller._add_things(creature)
	dweller._clips = model.find_children("*", "AnimationPlayer", true, false)[0]
	for clip: StringName in [IDLE, TALK]:
		dweller._clips.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	dweller._clips.play(IDLE)
	return dweller


## True while the creature itself can be seen; its things are always there.
func shows() -> bool:
	return _body != null and _body.visible


func _add_things(creature: String) -> void:
	var kit := (load(KIT) as PackedScene).instantiate()
	var things := kit.get_node(THINGS[creature]) as MeshInstance3D
	kit.remove_child(things)
	kit.free()
	things.owner = null
	things.position = Vector3.ZERO
	things.visibility_range_end = SHOWN_WITHIN
	# The ink looks for meshes below the node it is given.
	var holder := Node3D.new()
	holder.name = THINGS[creature]
	holder.add_child(things)
	CreatureInk.apply(holder)
	add_child(holder)
	if creature == "domovoj":
		var glow := OmniLight3D.new()
		glow.light_color = Color(1.0, 0.55, 0.2)
		glow.light_energy = 0.6
		glow.omni_range = 2.2
		glow.distance_fade_enabled = true
		glow.distance_fade_begin = AWAKE_WITHIN
		glow.position = EMBERS
		add_child(glow)


func _process(delta: float) -> void:
	var wren := get_tree().get_first_node_in_group(&"player") as Node3D
	advance(delta, wren, _hour())


## One step, with Wren where she is (null if there is none) at `hour` on the clock.
func advance(delta: float, wren: Node3D, hour: float) -> void:
	if _body == null:
		return
	var gap := INF
	if wren != null:
		gap = wren.global_position.distance_to(global_position)
	var out := not night_only or FairyRing.is_dance_hour(hour)
	_body.visible = out and gap > shy_radius
	_clips.active = _body.visible and gap < AWAKE_WITHIN
	_knock(delta, out and gap < AWAKE_WITHIN)
	if not _clips.active:
		return
	var near := gap < GREETS_WITHIN
	# The body turns; its things stay where they were put down.
	var yaw := 0.0
	if near:
		var to := wren.global_position - global_position
		yaw = atan2(to.x, to.z) - global_rotation.y
	_body.rotation.y = lerp_angle(_body.rotation.y, yaw, 1.0 - exp(-TURN_RATE * delta))
	if near and not _greeted:
		_greeted = true
		_clips.play(BOW, BLEND)
		_clips.queue(TALK)
		if VOICES.has(_creature):
			Sfx.play_at(self, global_position + Vector3.UP * 0.4, VOICES[_creature], 3.0)
	elif not near and _greeted:
		_greeted = false
		_clips.play(IDLE, BLEND)


## The knocks are how it is found: they go on while it hides.
func _knock(delta: float, audible: bool) -> void:
	if _creature != "klabautermann" or not audible:
		return
	_knock_in -= delta
	if _knock_in > 0.0:
		return
	_knock_in = KNOCK_EVERY
	Sfx.play_at(self, global_position, KNOCK, 6.0)


func _hour() -> float:
	if _clock == null:
		_clock = get_tree().root.find_children("*", "DayNightCycle", true, false).pop_front()
	return _clock.time_of_day if _clock != null else 12.0
