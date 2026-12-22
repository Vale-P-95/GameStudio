## The leprechaun of the shoemaker's bench: he hammers a sole with uneven blows, looks his
## work over, lays the hammer down to talk and picks it up again. The tap is heard on the
## frame the hammer lands. Feet, tools and clips share one frame of reference: metres, the
## origin under him, +Z towards the bench (tools/blender/cobbler_kit.py builds the tools
## there and tools/creature_pipeline/clip_piccolo_popolo.py aims the hand there).
class_name CobblerAtWork
extends Node3D

## The hammer lands on the sole.
signal struck

const MODEL := "res://assets/art/creatures/leprecauno/leprecauno_rigged.glb"
const KIT := "res://assets/art/3d/props/cobbler_kit/cobbler_kit.glb"
const OUTLINE_SHADER := "res://assets/art/shaders/ink_outline.gdshader"
## The plank stand he works on, and how far his feet are from the middle of the bench.
const STAND_HEIGHT := 0.137
const BENCH_DISTANCE := 0.41
## Seconds of the clip "Hammer" at which the hammer lands; after the last he checks the sole.
const BLOWS: Array[float] = [0.0, 34 / 60.0, 68 / 60.0, 102 / 60.0, 136 / 60.0, 170 / 60.0]
## Seconds at which the hand lets go of the hammer and takes it again.
const LAID_AT := 0.62
const TAKEN_AT := 0.52
## Slant of the handle in the fist, degrees, and the fist from the bone of the hand.
const GRIP_SLANT := 28.0
const GRIP_ALONG := 0.9
const GRIP_PALM := Vector3(0.02, 0.0, 0.0)
## The face of the hammer from the grip, and where it rests on the bench.
const HAMMER_FACE := Vector3(0.0, -0.03, 0.115)
const RESTING_FACE := Vector3(-0.165, 0.325, 0.285)
const RESTING_TURN := 10.0
const RESTING_LIFT := 1.0
const BLENDS: Dictionary[StringName, float] = {
	&"Hammer": 0.12, &"HammerDown": 0.22, &"HammerUp": 0.25, &"Talk": 0.35, &"HammerBow": 0.3
}
## Sepia line around him and his tools: a few millimetres, he is seen from close.
const INK_WIDTH := 0.0006
const INK_GAIN := 0.0005
const INK_MAX := 0.006
## The eyes are their own meshes and have no line.
const EYE := "Occhio"

var _clips: AnimationPlayer
var _hammer: Node3D
var _fist: BoneAttachment3D
var _in_fist := Transform3D.IDENTITY
var _attending := false
var _last := 0.0


func _ready() -> void:
	var body := (load(MODEL) as PackedScene).instantiate() as Node3D
	add_child(body)
	_clips = body.find_children("*", "AnimationPlayer", true, false)[0]
	for clip: StringName in [&"Hammer", &"Talk"]:
		_clips.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	_clips.animation_finished.connect(_on_clip_finished)
	var tools := (load(KIT) as PackedScene).instantiate() as Node3D
	tools.name = "Tools"
	add_child(tools)
	_hammer = tools.get_node("Hammer")
	_add_fist(body.find_children("*", "Skeleton3D", true, false)[0])
	_take_hammer()
	_ink([body, tools])
	_play(&"Hammer")


func _process(_delta: float) -> void:
	var clip := _clips.current_animation
	var now := _clips.current_animation_position if clip != "" else 0.0
	match clip:
		"Hammer":
			if lands_between(_last, now):
				struck.emit()
		"HammerDown":
			if now >= LAID_AT:
				_lay_hammer()
		"HammerUp":
			if now >= TAKEN_AT:
				_take_hammer()
	_last = now


## True if a blow lands after `from` and not later than `to`, in seconds of the clip, which
## starts over when `to` comes before `from`.
static func lands_between(from: float, to: float) -> bool:
	return BLOWS.any(
		func(blow: float) -> bool:
			return (blow > from and blow <= to) if to >= from else (blow > from or blow <= to)
	)


## True while the hammer is in his hand.
func holds_hammer() -> bool:
	return _hammer.get_parent() == _fist


## Clip being played.
func current_clip() -> StringName:
	return _clips.current_animation


## Somebody speaks to him: he lays the hammer down and answers, even while the world waits.
func attend() -> void:
	_attending = true
	process_mode = Node.PROCESS_MODE_ALWAYS
	match current_clip():
		&"Hammer":
			_play(&"HammerDown")
		&"HammerBow":
			_play(&"Talk")


## The talk is over: he bows a little, the shoe is in front of him, and goes back to work.
func resume() -> void:
	_attending = false
	process_mode = Node.PROCESS_MODE_INHERIT
	if current_clip() == &"Talk":
		_play(&"HammerBow")


func _on_clip_finished(clip: StringName) -> void:
	match clip:
		&"HammerDown":
			_lay_hammer()
			_play(&"Talk" if _attending else &"HammerUp")
		&"HammerBow":
			_play(&"Talk" if _attending else &"HammerUp")
		&"HammerUp":
			_take_hammer()
			_play(&"HammerDown" if _attending else &"Hammer")


func _play(clip: StringName) -> void:
	_last = 0.0
	_clips.play(clip, BLENDS[clip])


## A place in the right hand where the handle goes, from the rest pose of the skeleton.
func _add_fist(skeleton: Skeleton3D) -> void:
	var hand := skeleton.find_bone("hand.R")
	var fingers := skeleton.find_bone("fingers.R")
	var rest := skeleton.get_bone_global_rest(hand)
	var grip := rest.origin.lerp(skeleton.get_bone_global_rest(fingers).origin, GRIP_ALONG)
	var slant := Basis(Vector3.RIGHT, deg_to_rad(GRIP_SLANT))
	_in_fist = rest.affine_inverse() * Transform3D(slant, grip + GRIP_PALM)
	_fist = BoneAttachment3D.new()
	_fist.name = "Fist"
	skeleton.add_child(_fist)
	_fist.bone_name = skeleton.get_bone_name(hand)


func _take_hammer() -> void:
	if not holds_hammer():
		_hammer.reparent(_fist, false)
		_hammer.transform = _in_fist


func _lay_hammer() -> void:
	if holds_hammer():
		_hammer.reparent(self, false)
		var turn := Basis(Vector3.UP, deg_to_rad(RESTING_TURN))
		turn *= Basis(Vector3.RIGHT, deg_to_rad(-RESTING_LIFT))
		_hammer.transform = Transform3D(turn, RESTING_FACE - turn * HAMMER_FACE)


## Thin sepia line, as on the buildings and the creatures.
func _ink(pieces: Array[Node]) -> void:
	var line := ShaderMaterial.new()
	line.shader = load(OUTLINE_SHADER)
	line.set_shader_parameter("width", INK_WIDTH)
	line.set_shader_parameter("distance_gain", INK_GAIN)
	line.set_shader_parameter("max_width", INK_MAX)
	var meshes: Array[Node] = []
	for piece in pieces:
		meshes.append_array(piece.find_children("*", "MeshInstance3D", true, false))
	for mesh: MeshInstance3D in meshes:
		if mesh.name.contains(EYE):
			continue
		for i in mesh.mesh.get_surface_count():
			var inked := mesh.get_active_material(i).duplicate() as Material
			inked.next_pass = line
			mesh.set_surface_override_material(i, inked)
