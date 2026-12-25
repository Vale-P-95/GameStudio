## The model of a treasure container or hidden cache (design/mechanics/scrigni-e-ricompense.md),
## ready to be placed: the value trim chosen, the thin sepia outline, and the opening motion.
## Only the model: what is inside and when it opens belong to whoever places it.
class_name ContainerModel
extends Node3D

const MODELS := "res://assets/art/3d/props/containers/prop_%s.glb"
const OUTLINE := preload("res://assets/art/shaders/ink_outline.gdshader")
const CLIP := "open"
const OUTLINE_WIDTH := 0.0025
const OUTLINE_GAIN := 0.0005
const OUTLINE_MAX := 0.006
## Value trims in the GLB: the plain model is the common one.
const TIERS: Array[StringName] = [&"iron", &"copper"]

static var _ink: ShaderMaterial

var _player: AnimationPlayer


## `kind` is a file name without "prop_", like "stillmere_trunk"; `tier`: "", &"iron", &"copper".
static func create(kind: String, tier: StringName = &"") -> ContainerModel:
	var scene := load(MODELS % kind) as PackedScene
	if scene == null:
		push_warning("ContainerModel: no model named %s" % kind)
		return null
	var node := ContainerModel.new()
	node.name = kind.to_pascal_case()
	var model := scene.instantiate() as Node3D
	node.add_child(model)
	for trim in TIERS:
		var part := model.find_child("Tier_%s" % trim, true, false) as Node3D
		if part != null:
			part.visible = trim == tier
	for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		_ink_mesh(mesh)
	var players := model.find_children("*", "AnimationPlayer", true, false)
	node._player = players[0] if not players.is_empty() else null
	return node


## Whether this model has an opening (the far-away signs of the caches do not).
func can_open() -> bool:
	return _player != null and _player.has_animation(CLIP)


## Plays the opening once; it stays open. With `at_once`, shows it already open (a saved game).
func open(at_once := false) -> void:
	if not can_open():
		return
	_player.get_animation(CLIP).loop_mode = Animation.LOOP_NONE
	_player.play(CLIP)
	if at_once:
		_player.seek(_player.current_animation_length, true)


## Seconds the opening lasts, 0 without one.
func open_time() -> float:
	return _player.get_animation(CLIP).length if can_open() else 0.0


static func _ink_mesh(mesh: MeshInstance3D) -> void:
	if _ink == null:
		_ink = ShaderMaterial.new()
		_ink.shader = OUTLINE
		_ink.set_shader_parameter("width", OUTLINE_WIDTH)
		_ink.set_shader_parameter("distance_gain", OUTLINE_GAIN)
		_ink.set_shader_parameter("max_width", OUTLINE_MAX)
	for i in mesh.mesh.get_surface_count():
		var paint := mesh.get_active_material(i)
		# Glass and ice stay without a line: the hull would show through them.
		if not paint is ShaderMaterial:
			continue
		var copy := paint.duplicate() as ShaderMaterial
		copy.next_pass = _ink
		mesh.set_surface_override_material(i, copy)
