## One call makes a skinned model "alive": adds the pose memory to its skeleton,
## works out the vertex maps and swaps the materials.
class_name LivingBody
extends Node

const SKIN := preload("living_skin.gdshader")
const INK := preload("living_ink.gdshader")
const ROWS := 6

var memory: PoseMemory
var skeleton: Skeleton3D

var _parts: Array = []  # [binds, Image, ImageTexture, PackedFloat32Array, mesh in skeleton space]
## Vertex maps already worked out, shared by every copy of the same mesh.
static var _maps := {}
var _materials: Array[ShaderMaterial] = []


static func attach(model: Node) -> LivingBody:
	var skeletons := model.find_children("*", "Skeleton3D", true, false)
	if skeletons.is_empty():
		return null
	var body := LivingBody.new()
	body.name = "LivingBody"
	model.add_child(body)
	body._setup(skeletons[0], model.find_children("*", "MeshInstance3D", true, false))
	return body


func set_parameter(parameter: StringName, value: Variant) -> void:
	for material in _materials:
		material.set_shader_parameter(parameter, value)


func _setup(target: Skeleton3D, meshes: Array) -> void:
	skeleton = target
	memory = PoseMemory.new()
	skeleton.add_child(memory)
	memory.updated.connect(_upload)
	var size := 0.5
	for node in meshes:
		var shape := (node as MeshInstance3D).mesh
		if shape != null:
			size = maxf(size, shape.get_aabb().size.length() * 0.6)
	memory.max_offset = 0.07 * size
	# One measure of the body for all its meshes: a tail tip modelled apart must
	# swing exactly like the tail it sits on.
	var radii := VertexMap.radii(meshes, skeleton)
	for node in meshes:
		var mesh := node as MeshInstance3D
		if mesh.mesh == null or mesh.skin == null:
			continue
		var binds := VertexMap.bind_bones(mesh, skeleton)
		var floats := PackedFloat32Array()
		floats.resize(binds.size() * ROWS * 4)
		var within := _within(mesh)
		var image := Image.create_from_data(binds.size(), ROWS, false, Image.FORMAT_RGBAF, floats.to_byte_array())
		var texture := ImageTexture.create_from_image(image)
		_parts.append([binds, image, texture, floats, within])
		for surface in mesh.mesh.get_surface_count():
			var found := mesh.get_active_material(surface)
			# A custom shader must include living_motion itself: replacing it would lose its look.
			if found is ShaderMaterial:
				continue
			var source := found as BaseMaterial3D
			var key := [mesh.mesh, surface, mesh.name]
			if not _maps.has(key):
				_maps[key] = VertexMap.build(mesh, surface, skeleton, radii, within)
			var map: Dictionary = _maps[key]
			var material := ShaderMaterial.new()
			material.shader = SKIN
			var ink := ShaderMaterial.new()
			ink.shader = INK
			material.next_pass = ink
			for m: ShaderMaterial in [material, ink]:
				m.set_shader_parameter(&"bone_data", texture)
				m.set_shader_parameter(&"vertex_map", map.texture)
				_materials.append(m)
			if source != null:
				material.set_shader_parameter(&"albedo_map", source.albedo_texture)
				material.set_shader_parameter(&"albedo_tint", source.albedo_color)
				material.set_shader_parameter(&"orm_map", source.roughness_texture)
				material.set_shader_parameter(&"roughness_value", source.roughness)
				material.set_shader_parameter(&"has_normal", source.normal_enabled)
				material.set_shader_parameter(&"normal_map", source.normal_texture)
			mesh.set_surface_override_material(surface, material)
		# The deformation can leave the box the mesh was culled by.
		mesh.extra_cull_margin = size * 0.5


func _within(mesh: MeshInstance3D) -> Transform3D:
	if not mesh.is_inside_tree():
		return Transform3D.IDENTITY
	return skeleton.global_transform.affine_inverse() * mesh.global_transform


func _upload() -> void:
	var to_local := PoseMemory.placed(skeleton).affine_inverse()
	for part in _parts:
		var binds: PackedInt32Array = part[0]
		var floats: PackedFloat32Array = part[3]
		var width := binds.size()
		var within: Transform3D = part[4]
		var without := within.affine_inverse()
		for i in width:
			var bone := binds[i]
			var back := skeleton.get_bone_global_pose(bone).affine_inverse()
			_write(floats, width, i, 0, without * to_local * memory.lagged[bone] * back * within)
			floats[(3 * width + i) * 4] = memory.flex[bone]
			# The bone that ends on this joint, for the muscle that wraps it.
			var parent := maxi(skeleton.get_bone_parent(bone), 0)
			_point(floats, width, i, 4, without * skeleton.get_bone_global_pose(parent).origin)
			_point(floats, width, i, 5, without * skeleton.get_bone_global_pose(bone).origin)
		var image: Image = part[1]
		image.set_data(width, ROWS, false, Image.FORMAT_RGBAF, floats.to_byte_array())
		(part[2] as ImageTexture).update(image)


static func _write(floats: PackedFloat32Array, width: int, column: int, row: int, t: Transform3D) -> void:
	for r in 3:
		var at := ((row + r) * width + column) * 4
		floats[at] = t.basis.x[r]
		floats[at + 1] = t.basis.y[r]
		floats[at + 2] = t.basis.z[r]
		floats[at + 3] = t.origin[r]


static func _point(floats: PackedFloat32Array, width: int, column: int, row: int, point: Vector3) -> void:
	var at := (row * width + column) * 4
	floats[at] = point.x
	floats[at + 1] = point.y
	floats[at + 2] = point.z
