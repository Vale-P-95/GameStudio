## The model of a treasure container or hidden cache (design/mechanics/scrigni-e-ricompense.md),
## ready to be placed: the value trim chosen, the thin sepia outline, and the opening motion.
## Only the model: what is inside and when it opens belong to whoever places it.
## A row of the land's data places one: "container" (the model), "tier", and
## - "on": [model path, scale, height of its top in the model], the thing it stands on;
## - "sign": [x, y, z], where the sign that gives a cache away stands;
## - "with": [[prop of the binder's kit, x, z, turn, scale], ...], what its owner left there.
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
const KINDS: PackedStringArray = [
	"bundle", "basket", "long_case", "trunk", "casket", "page_case", "cache"
]

## Parts of the models that Wren takes away.
const INSIDE: PackedStringArray = ["Coins", "Goods", "Pages"]
## The part that carries on the ground of the land: like the grass, no outline and no shadow.
const SOD := &"Sod"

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
		if mesh.name == SOD:
			mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			continue
		_ink_mesh(mesh)
	var players := model.find_children("*", "AnimationPlayer", true, false)
	node._player = players[0] if not players.is_empty() else null
	return node


## "stillmere_long_case" is a "long_case".
static func kind_of(model_id: String) -> String:
	for known in KINDS:
		if model_id.ends_with("_" + known):
			return known
	return ""


## Builds in `parent` the container of a row, with what is around it.
static func place(row: Dictionary, parent: Node3D) -> ContainerModel:
	var model_id := String(row["container"])
	var box := create(model_id, StringName(row.get("tier", "")))
	parent.add_child(WeaponSpot.near_only(box))
	if row.has("on"):
		var stand := (load(row["on"][0]) as PackedScene).instantiate() as Node3D
		stand.scale = Vector3.ONE * float(row["on"][1])
		parent.add_child(WeaponSpot.near_only(stand))
		box.position.y = float(row["on"][2]) * stand.scale.y
		var size := WeaponSpot.bounds(stand).size
		parent.add_child(WeaponSpot.solid(Vector3(size.x, box.position.y, size.z)))
	if row.has("sign"):
		# Drawn from any distance: it is there to be noticed.
		var mark := create(model_id + "_sign")
		mark.position = Vector3(row["sign"][0], row["sign"][1], row["sign"][2])
		parent.add_child(mark)
	for entry: Array in row.get("with", []):
		var thing := WeaponSpot.prop(entry[0])
		thing.position = Vector3(entry[1], 0.0, entry[2])
		thing.rotation_degrees.y = entry[3]
		thing.scale = Vector3.ONE * float(entry[4])
		parent.add_child(thing)
	return box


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
		empty()


## What was inside is Wren's now.
func empty() -> void:
	for part in INSIDE:
		var goods := find_child(part, true, false) as Node3D
		if goods != null:
			goods.visible = false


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
