## Gives a creature's body the pose memory: [PoseMemory] last on the skeleton, a copy
## of each mesh with the softness map ([LivingMesh]) and the living variants of the
## creature shaders. Call [method attach] after CreatureInk and CreaturePaint; give
## the overlays [method dress] so they swing with the skin.
class_name LivingBody
extends Node

const PAINT := preload("res://assets/art/shaders/creature_paint.gdshader")
const PAINT_THIN := preload("res://assets/art/shaders/creature_paint_thin.gdshader")
const INK := preload("res://assets/art/shaders/creature_ink.gdshader")
const LIVING := {
	PAINT: preload("res://assets/art/shaders/creature_paint_living.gdshader"),
	PAINT_THIN: preload("res://assets/art/shaders/creature_paint_thin_living.gdshader"),
	INK: preload("res://assets/art/shaders/creature_ink_living.gdshader"),
}
const ROWS := 6
## Farthest the flesh goes from the bone, as a share of the body's size.
const MAX_OFFSET := 0.07
## Beyond this many metres from the camera a swing is a pixel or two: the body rests.
const REST_BEYOND := 60.0
const CHECK_EVERY := 0.5

## Off: creatures are drawn as before (to compare and to measure the cost).
static var enabled := true
## Living meshes, shared by every creature of a kind. The ones that [code]living_import.gd[/code]
## mapped at import are used as they are; the others are worked out here, once.
static var _meshes := {}

var memory: PoseMemory
var skeleton: Skeleton3D

var _binds: PackedInt32Array
var _floats := PackedFloat32Array()
var _image: Image
var _texture: ImageTexture
var _check_in := 0.0
var _materials: Array[ShaderMaterial] = []


## Null when the model has no skinned body, or when [member enabled] is off.
static func attach(model: Node3D, body: Node3D) -> LivingBody:
	var skeletons := model.find_children("*", "Skeleton3D", true, false)
	if not enabled or skeletons.is_empty():
		return null
	var living := LivingBody.new()
	living.name = "LivingBody"
	if not living._setup(skeletons[0], model, body):
		living.free()
		return null
	model.add_child(living)
	return living


func _process(delta: float) -> void:
	_check_in -= delta
	if _check_in > 0.0:
		return
	_check_in = CHECK_EVERY
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return
	var away := camera.global_position.distance_to(skeleton.global_position)
	set_resting(away > REST_BEYOND or not skeleton.is_visible_in_tree())


## A resting body costs nothing: no springs, no texture to send, flesh on the bones.
func set_resting(resting: bool) -> void:
	if memory.active != resting:
		return
	memory.active = not resting
	memory.reset()
	if resting:
		_send_rest()


## Whether [param shader] is the storybook paint of a living body.
static func is_paint(shader: Shader) -> bool:
	return shader == LIVING[PAINT] or shader == LIVING[PAINT_THIN]


## The character of this body, from its [CreatureData].
func tune(give: float, muscle: float, frequency: float) -> void:
	memory.frequency = frequency
	for material in _materials:
		material.set_shader_parameter(&"flesh_amount", give)
		material.set_shader_parameter(&"muscle_amount", muscle)


## Makes [param material] (an overlay on the meshes) read this body's pose memory.
func dress(material: ShaderMaterial, shader: Shader) -> void:
	material.shader = shader
	material.set_shader_parameter(&"bone_data", _texture)
	_materials.append(material)
	if _materials.size() > 1:
		for amount: StringName in [&"flesh_amount", &"muscle_amount"]:
			material.set_shader_parameter(amount, _materials[0].get_shader_parameter(amount))


func _setup(target: Skeleton3D, model: Node3D, body: Node3D) -> bool:
	skeleton = target
	var meshes := LivingMesh.skinned(model)
	if meshes.is_empty():
		return false
	# One bone texture serves the whole body and its overlays: the meshes of a
	# creature share their binds. A mesh that does not is left as it was.
	_binds = LivingMesh.bind_bones(meshes[0], skeleton)
	meshes = meshes.filter(
		func(m: MeshInstance3D) -> bool: return LivingMesh.bind_bones(m, skeleton) == _binds
	)
	_floats.resize(_binds.size() * ROWS * 4)
	_image = Image.create_from_data(
		_binds.size(), ROWS, false, Image.FORMAT_RGBAF, _floats.to_byte_array()
	)
	_texture = ImageTexture.create_from_image(_image)
	# Until the first pose arrives (a game that starts paused) the flesh stays on the bones.
	_send_rest()
	var size := 0.5
	for mesh in meshes:
		size = maxf(size, mesh.mesh.get_aabb().size.length() * 0.6)
	var reach := PackedFloat32Array()
	for mesh in meshes:
		var key := mesh.mesh
		if LivingMesh.is_mapped(key):
			_meshes[key] = key
		elif not _meshes.has(key):
			if reach.is_empty():
				reach = LivingMesh.radii(meshes, skeleton)
			_meshes[key] = LivingMesh.build(mesh, skeleton, reach)
		var materials: Array[Material] = []
		for surface in mesh.mesh.get_surface_count():
			materials.append(mesh.get_surface_override_material(surface))
		mesh.mesh = _meshes[key]
		for surface in materials.size():
			mesh.set_surface_override_material(surface, _living(materials[surface]))
		mesh.extra_cull_margin = size * 0.25
	memory = PoseMemory.new()
	memory.name = "PoseMemory"
	memory.body = body
	memory.max_offset = MAX_OFFSET * size * _scale_of(skeleton)
	for bone in skeleton.get_bone_count():
		if LivingMesh.hangs_loose(skeleton.get_bone_name(bone)):
			memory.hanging.append(bone)
	memory.updated.connect(_upload)
	# After the layers that other nodes add to the skeleton as they get ready.
	skeleton.add_child.call_deferred(memory)
	return true


## The same material on the living shader, with its parameters and next passes.
func _living(material: Material) -> Material:
	var shaded := material as ShaderMaterial
	if shaded == null:
		# Plain surfaces (eyes, lights) are rigid: only their line needs the variant.
		if material != null and material.next_pass != null:
			var copy := material.duplicate() as Material
			copy.next_pass = _living(material.next_pass)
			return copy
		return material
	var out := shaded.duplicate() as ShaderMaterial
	if LIVING.has(shaded.shader):
		out.shader = LIVING[shaded.shader]
		out.set_shader_parameter(&"bone_data", _texture)
		_materials.append(out)
	if shaded.next_pass != null:
		out.next_pass = _living(shaded.next_pass)
	return out


func _send_rest() -> void:
	var width := _binds.size()
	_floats.fill(0.0)
	for i in width:
		for r in 3:
			_floats[(r * width + i) * 4 + r] = 1.0
	_send()


func _upload() -> void:
	var to_local := PoseMemory.placed(skeleton).affine_inverse()
	var width := _binds.size()
	for i in width:
		var bone := _binds[i]
		var offset := (
			to_local * memory.lagged[bone] * skeleton.get_bone_global_pose(bone).affine_inverse()
		)
		for r in 3:
			var at := (r * width + i) * 4
			_floats[at] = offset.basis.x[r]
			_floats[at + 1] = offset.basis.y[r]
			_floats[at + 2] = offset.basis.z[r]
			_floats[at + 3] = offset.origin[r]
		_floats[(3 * width + i) * 4] = memory.flex[bone]
		var before := skeleton.get_bone_parent(bone)
		if before >= 0:
			_put(4, i, skeleton.get_bone_global_pose(before).origin)
			_put(5, i, skeleton.get_bone_global_pose(bone).origin)
	_send()


func _put(row: int, column: int, value: Vector3) -> void:
	var at := (row * _binds.size() + column) * 4
	_floats[at] = value.x
	_floats[at + 1] = value.y
	_floats[at + 2] = value.z


func _send() -> void:
	_image.set_data(_binds.size(), ROWS, false, Image.FORMAT_RGBAF, _floats.to_byte_array())
	_texture.update(_image)


static func _scale_of(node: Node3D) -> float:
	var scale := 1.0
	var at: Node = node
	while at is Node3D:
		scale *= (at as Node3D).scale.abs().x
		at = at.get_parent()
	return scale
