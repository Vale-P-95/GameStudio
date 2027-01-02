## How the realistic Wren stands with the sword in hand (D-156): on guard when danger is near or a
## blow was just struck, at ease otherwise, with a step between the two so that no foot slides.
## RealWren asks it for the clip whenever she stands still.
##
## Clips and numbers come from `tools/blender/wren/gioco/attesa.py`.
class_name SwordStance
extends RefCounted

const DATA := preload("res://assets/art/3d/characters/wren/definitivo/wren_attesa.json")
const AT_REST := &"Fermo"
const AT_EASE := &"Calma"
const ON_GUARD := &"Allerta"

## Danger near: with the sword in hand she stands on guard for as long as it is true. Whoever
## threatens her turns it on and off; a creature that has her as target does it by itself.
var alert := false
## The stance her feet are in, or are going to; nothing while she moves.
var current: StringName
## The clip of the step to it, or nothing.
var step: StringName
## Takes the feet to a stance when no clip does.
var feet := StanceSteps.new()

var _player: Player
## Seconds on guard still owed to the last blow.
var _guard_left := 0.0
var _second := 0.0


func _init(player: Player) -> void:
	_player = player
	feet.name = "StanceSteps"


## Called on every tick: a blow keeps her on guard for a while.
func watch(striking: bool, delta: float) -> void:
	_guard_left = _player.stats.sword_guard_time if striking else maxf(_guard_left - delta, 0.0)


func is_on_guard() -> bool:
	return alert or _guard_left > 0.0 or _player.is_in_combat()


## She does something else: the next time she chooses a stance from where her feet are.
func leave() -> void:
	if current != &"":
		feet.stop()
	current = &""
	step = &""


## The clip and the second of it to show; nothing when she stands without the sword.
func advance(delta: float) -> Array:
	var wanted := AT_REST
	if _player.weapon_drawn:
		wanted = ON_GUARD if is_on_guard() else AT_EASE
	_second += delta
	if current == &"":
		_settle(wanted)
		if wanted != AT_REST:
			feet.begin(places(wanted))
	elif step != &"" and wanted != current and step == step_between(wanted, current):
		var back := step_between(current, wanted)
		_second = step_back(_second, lasts(step), lasts(back))
		step = back
		current = wanted
	elif step != &"" and _second >= lasts(step):
		_settle(current)
	elif step == &"" and wanted != current:
		feet.stop()
		step = step_between(current, wanted)
		if step == &"":  # no clip for this change: the feet find their way
			feet.begin(places(wanted))
		current = wanted
		_second = 0.0
	if step != &"":
		return [step, _second]
	return [] if current == AT_REST else [current, fposmod(_second, lasts(current))]


func _settle(stance: StringName) -> void:
	current = stance
	step = &""
	_second = 0.0


## How the sheath hangs from the hips, turn and place, or nothing when as always: on guard the
## thigh pushes it out.
func sheath() -> Array:
	return DATA.data[String(ON_GUARD)]["fodero"] if current == ON_GUARD else []


static func has_clip(id: StringName) -> bool:
	return (DATA.data as Dictionary).has(String(id))


static func lasts(id: StringName) -> float:
	return DATA.data[String(id)]["dura"]


## True when `next` begins in the very pose in which `clip`, a step, ends. Pure.
static func follows(clip: StringName, next: StringName) -> bool:
	return has_clip(clip) and next != &"" and String(clip).ends_with("_" + next)


## The step that takes the feet from one stance to another, or nothing when there is none. Pure.
static func step_between(from: StringName, to: StringName) -> StringName:
	var id := StringName("%s_%s" % [from, to])
	return id if has_clip(id) else &""


## Left and right foot of a stance, in the space of the model. Pure.
static func places(stance: StringName) -> Array[Transform3D]:
	var out: Array[Transform3D] = []
	for n: Array in DATA.data["piedi"][String(stance)]:
		var turn := Quaternion(n[3], n[4], n[5], n[6]).normalized()
		out.append(Transform3D(Basis(turn), Vector3(n[0], n[1], n[2])))
	return out


## Where the way back begins when a step is left at `second` of its `whole`. Pure.
static func step_back(second: float, whole: float, back: float) -> float:
	return back * (1.0 - clampf(second / whole, 0.0, 1.0))
