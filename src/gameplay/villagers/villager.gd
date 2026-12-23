## A villager of the lands: one of the figures of villagers.json, dressed, animated and
## ready to be placed in a level.
##
## Pick the figure in the inspector (or use `create`), then drive it with
## `play`. All figures share one animation library, made for the mannequin
## skeleton: only the hips move in space, scaled to each figure's legs, so the
## feet do not slide. Move the node at `walk_speed` while a walk plays.
## A figure with a "model" wears its own colours on the shape of another one.
## Numbers come from villagers.json, written by the export of the models
## (assets/art/3d/characters/villagers/README.md).
class_name Villager
extends Node3D

const DATA_PATH := "res://src/resources/villagers/villagers.json"
const MODELS := "res://assets/art/3d/characters/villagers/"
const OUTLINE_SHADER := preload("res://assets/art/shaders/ink_outline.gdshader")
## Order of the surfaces' materials in the models.
const PARTS: Array[StringName] = [&"head", &"body", &"extra"]
const HEAD_BONE := "DEF-head"
const HAND_BONES: Array[String] = ["DEF-hand.L", "DEF-hand.R"]
## How far the head turns to follow somebody (degrees, each side and up or down) and how long
## it takes to turn (s).
const GLANCE_SIDE := 65.0
const GLANCE_UP := 25.0
const GLANCE_TIME := 0.45

static var _file: Dictionary = {}
static var _clips: AnimationLibrary
static var _materials: Dictionary[String, ShaderMaterial] = {}

## Which villager this is: a key of villagers.json.
@export var figure: StringName = &"pim"
## Clip played when the villager enters the scene; empty for the figure's own.
@export var start_clip: StringName = &""

## The model, its skeleton and its player; ready after `_ready`.
var model: Node3D
var skeleton: Skeleton3D
var animator: AnimationPlayer

var _data: Dictionary = {}
var _settings: Dictionary = {}
var _glance: LookAtModifier3D
var _legs: SeatedLegs
var _glance_fade: Tween


## A villager by name, to add to a level from code.
static func create(who: StringName, clip: StringName = &"") -> Villager:
	var villager := Villager.new()
	villager.name = String(who).to_pascal_case()
	villager.figure = who
	villager.start_clip = clip
	return villager


## Names of all the figures.
static func figures() -> PackedStringArray:
	return PackedStringArray((_read()["figures"] as Dictionary).keys())


func _ready() -> void:
	var file := _read()
	_settings = file["settings"]
	assert(file["figures"].has(String(figure)), "Unknown villager: %s" % figure)
	_data = file["figures"][String(figure)]
	var path := "%s%s/%s.glb" % [MODELS, _shape(), _shape()]
	model = (load(path) as PackedScene).instantiate() as Node3D
	model.name = "Model"
	add_child(model)
	skeleton = model.find_children("*", "Skeleton3D", true, false)[0]
	skeleton.motion_scale = _data["motion_scale"]
	_dress()
	_proportion()
	animator = AnimationPlayer.new()
	animator.name = "AnimationPlayer"
	model.add_child(animator)
	animator.add_animation_library(&"", _library())
	animator.playback_default_blend_time = _settings["blend_time"]
	play(start_clip if start_clip != &"" else StringName(_data["idle"]))
	add_child(WorkSounds.new(self))


## Plays a clip of the shared library and shows the tool only when that clip
## holds it. False when the clip does not exist.
func play(clip: StringName, speed: float = 1.0) -> bool:
	if not animator.has_animation(clip):
		return false
	animator.play(clip, -1.0, speed)
	var tool := model.find_child("Tool", true, false) as Node3D
	if tool != null:
		# A hammer or a ladle stays in hand between one job and the next.
		tool.visible = (
			String(clip) in _data["tool_clips"] or String(clip) in _data.get("carry_clips", [])
		)
	return true


## The clip to walk with: whoever holds a staff or a basket keeps it in hand.
func walk_clip() -> StringName:
	for clip: String in _data["tool_clips"]:
		if clip.begins_with("Walk"):
			return StringName(clip)
	return &"Walk"


## The clip of the figure at rest.
func idle_clip() -> StringName:
	return StringName(_data["idle"])


## Turns the head to follow `target`, within what a neck can do; null looks ahead again.
func glance(target: Node3D) -> void:
	if _glance == null:
		if target == null:
			return
		_glance = LookAtModifier3D.new()
		_glance.name = "Glance"
		_glance.bone_name = HEAD_BONE
		_glance.forward_axis = SkeletonModifier3D.BONE_AXIS_PLUS_Z
		_glance.primary_rotation_axis = Vector3.AXIS_Y
		_glance.use_angle_limitation = true
		_glance.symmetry_limitation = true
		_glance.primary_limit_angle = deg_to_rad(GLANCE_SIDE * 2.0)
		_glance.secondary_limit_angle = deg_to_rad(GLANCE_UP * 2.0)
		_glance.influence = 0.0
		skeleton.add_child(_glance)
	if target != null:
		_glance.target_node = _glance.get_path_to(target)
	if _glance_fade != null:
		_glance_fade.kill()
	_glance_fade = create_tween().set_trans(Tween.TRANS_SINE)
	_glance_fade.tween_property(_glance, "influence", 0.8 if target != null else 0.0, GLANCE_TIME)


## Ground speed, in m/s, at which the walk clips do not slide.
func walk_speed() -> float:
	return _data["walk_speed"]


## Sits on a seat: `top` is the middle of the seat's surface, `facing` the way
## the villager looks. On a seat higher than `seat_height` the thighs slope down until the
## feet are `ground` high (world Y); without `ground` they stay up in the air.
func sit(top: Vector3, facing: Vector3, clip: StringName = &"Sitting_Idle", ground := NAN) -> void:
	var forward := Vector3(facing.x, 0.0, facing.z).normalized()
	global_basis = Basis.looking_at(-forward)
	global_position = seat_spot(top, forward)
	reach_down(0.0 if is_nan(ground) else maxf(global_position.y - ground, 0.0))
	play(clip)


## Where the villager stands to sit on the seat whose surface has its middle in `top`.
func seat_spot(top: Vector3, forward: Vector3) -> Vector3:
	var spot := top + forward * float(_data["seat_back"])
	spot.y = top.y - seat_height()
	return spot


## Lowers the feet of somebody seated by `drop` metres, sloping the thighs; 0 for no change.
func reach_down(drop: float) -> void:
	if _legs == null:
		if drop <= 0.0:
			return
		_legs = SeatedLegs.new()
		_legs.name = "SeatedLegs"
		skeleton.add_child(_legs)
	_legs.drop = drop


## Height of a seat, in metres, that keeps both feet on the ground.
func seat_height() -> float:
	return _data["seat_height"]


## Head and hands at the size that matches the other figures and Wren
## (design/art/proporzioni.md). The clips only rotate the bones, so the scale stays.
func _proportion() -> void:
	_scale_bone(HEAD_BONE, _data.get("head_scale", 1.0))
	var hand: float = _data.get("hand_scale", 1.0)
	for bone in HAND_BONES:
		_scale_bone(bone, hand)
	_keep_tool_size(hand)


func _scale_bone(bone: String, factor: float) -> void:
	var index := skeleton.find_bone(bone)
	assert(index >= 0, "Missing bone: %s" % bone)
	skeleton.set_bone_pose_scale(index, Vector3.ONE * factor)


## The tool is skinned to a hand: undoes the hand's scale on it, so that staffs
## and oars still reach the ground.
func _keep_tool_size(hand: float) -> void:
	var tool := model.find_child("Tool", true, false) as MeshInstance3D
	if tool == null or tool.skin == null or is_equal_approx(hand, 1.0):
		return
	var skin := tool.skin.duplicate() as Skin
	for bind in skin.get_bind_count():
		var bone := skin.get_bind_name(bind)
		if bone == &"":
			bone = skeleton.get_bone_name(skin.get_bind_bone(bind))
		if String(bone) in HAND_BONES:
			skin.set_bind_pose(bind, skin.get_bind_pose(bind).scaled(Vector3.ONE / hand))
	tool.skin = skin


## The figure whose model this one wears.
func _shape() -> String:
	return _data.get("model", String(figure))


## Materials, distance versions and outline on the meshes of the model.
func _dress() -> void:
	var ranges: Array = _settings["lod_distances"]
	var levels: Array = []
	for node in model.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		for surface in mesh.mesh.get_surface_count():
			var part := StringName(mesh.mesh.surface_get_material(surface).resource_name)
			# Far away the line is thinner than a pixel, and it costs as much as the body.
			mesh.set_surface_override_material(
				surface, _material(part, not mesh.name.ends_with("LOD2"))
			)
		if mesh.name.begins_with("Body_LOD"):
			var level := int(String(mesh.name).right(1))
			mesh.visibility_range_begin = ranges[level]
			levels.append(mesh)
			mesh.visibility_range_end = ranges[level + 1]
		else:
			mesh.visibility_range_end = ranges[1]
	levels.append(_shadow(levels, ranges[2]))
	# Room for the arms and legs: the box of a skinned mesh is the one of its rest pose.
	LodBounds.share(model, levels, 0.5)


## The middle version, without outline, casts the shadow up to `end` metres in place of the two
## nearer ones: in the shadow nobody sees the difference, and each cascade draws it again.
func _shadow(levels: Array, end: float) -> MeshInstance3D:
	var middle: MeshInstance3D
	for mesh: MeshInstance3D in levels:
		if mesh.name.ends_with("LOD2"):
			continue
		mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if mesh.name.ends_with("LOD1"):
			middle = mesh
	var shadow := middle.duplicate() as MeshInstance3D
	shadow.name = "Shadow"
	shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	shadow.visibility_range_begin = 0.0
	shadow.visibility_range_end = end
	for surface in shadow.mesh.get_surface_count():
		var part := StringName(shadow.mesh.surface_get_material(surface).resource_name)
		shadow.set_surface_override_material(surface, _material(part, false))
	middle.get_parent().add_child(shadow)
	return shadow


## The figure's own colours over the relief shared by the figures of its base.
func _material(part: StringName, outlined := true) -> ShaderMaterial:
	var key := "%s_%s" % [figure, part]
	if not outlined:
		return _without_line(key, part)
	if _materials.has(key):
		return _materials[key]
	var plain := StandardMaterial3D.new()
	plain.resource_name = key
	plain.albedo_texture = load("%s%s/%s.jpg" % [MODELS, figure, key])
	plain.roughness = _settings["roughness"]
	if part != &"extra":
		plain.normal_enabled = true
		var relief := "%sshared/%s_%s_normal.png" % [MODELS, _data["base"], part]
		if part == &"head" and _data["own_head_normal"]:
			relief = "%s%s/%s_%s_normal.png" % [MODELS, _shape(), _shape(), part]
		plain.normal_texture = load(relief)
	var ink := ShaderMaterial.new()
	ink.shader = OUTLINE_SHADER
	var line: Dictionary = _settings["outline"]
	var thin: float = line["head_factor"] if part == &"head" else 1.0
	ink.set_shader_parameter(&"ink", Color(String(line["color"])))
	ink.set_shader_parameter(&"width", float(line["width"]) * thin)
	ink.set_shader_parameter(&"distance_gain", float(line["distance_gain"]) * thin)
	ink.set_shader_parameter(&"max_width", float(line["max_width"]) * thin)
	plain.next_pass = ink
	# The paint of the creatures: in the shade the face keeps its colours, as the land does.
	_materials[key] = CreaturePaint.painted(plain)
	return _materials[key]


func _without_line(key: String, part: StringName) -> ShaderMaterial:
	var far := key + "_far"
	if not _materials.has(far):
		var material := _material(part).duplicate() as ShaderMaterial
		material.next_pass = null
		_materials[far] = material
	return _materials[far]


static func _library() -> AnimationLibrary:
	if _clips == null:
		var scene := (load(MODELS + "villager_anims.glb") as PackedScene).instantiate()
		var player := scene.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
		_clips = player.get_animation_library(&"")
		scene.free()
	return _clips


static func _read() -> Dictionary:
	if _file.is_empty():
		_file = JSON.parse_string(FileAccess.get_file_as_string(DATA_PATH))
	return _file
