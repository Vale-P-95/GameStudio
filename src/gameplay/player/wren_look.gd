## Paints Wren: the textures of the model under Wren's own light (assets/art/shaders/wren_*),
## with soft skin, live eyes, shining locks and clothes that keep their colours in the shade.
## Nothing of the GLB changes; each surface is told apart by the name of its material.
class_name WrenLook

const BODY := preload("res://assets/art/shaders/wren_body.gdshader")
const SKIN := preload("res://assets/art/shaders/wren_skin.gdshader")
const HAIR := preload("res://assets/art/shaders/wren_hair.gdshader")
const EYE := preload("res://assets/art/shaders/wren_eye.gdshader")
## Gains over the face texture that lift the mask painted around the eyes.
const SOCKET_GAIN := preload("res://assets/art/shaders/wren_socket_gain.png")
const FACE_SCRIPT := preload("res://src/gameplay/player/wren_face.gd")
const FACE_NODE := "WrenFace"
const INK := preload("res://assets/art/shaders/wren_ink.gdshader")
## Metres of the line, a little finer than a creature of Wren's size: the camera stays close.
const INK_WIDTH := 0.0006


## Paints every mesh under `model`.
static func dress(model: Node) -> void:
	if model is MeshInstance3D:
		dress_mesh(model)
	for node in model.find_children("*", "MeshInstance3D", true, false):
		dress_mesh(node)


## Paints the surfaces of `mesh` that still wear a plain material, and gives the face its life.
## `wear` is the dirt of the land, laid over the clothes.
static func dress_mesh(mesh: MeshInstance3D, wear: CoatWear = null) -> void:
	if mesh.mesh == null:
		return
	var face: Array[ShaderMaterial] = []
	var eyes: Array[ShaderMaterial] = []
	for surface in mesh.mesh.get_surface_count():
		var worn := mesh.get_active_material(surface) as ShaderMaterial
		if worn != null and worn.shader == BODY:
			_soil(worn, wear, is_unrolled(mesh.mesh, surface), surface == 0)
		var plain := mesh.get_active_material(surface) as BaseMaterial3D
		if not takes_paint(plain):
			continue
		var paint := painted(plain)
		if paint.shader == BODY:
			_soil(paint, wear, is_unrolled(mesh.mesh, surface), surface == 0)
		mesh.set_surface_override_material(surface, paint)
		if paint.shader == SKIN:
			face.append(paint)
		elif paint.shader == EYE:
			eyes.append(paint)
	if eyes.is_empty():
		return
	var life := mesh.get_node_or_null(FACE_NODE)
	if life == null:
		life = FACE_SCRIPT.new()
		life.name = FACE_NODE
		mesh.add_child(life)
	life.setup(face, eyes)


## Lays the dirt on one material. Outfits with the unrolled body in their second UV take it on every
## piece of cloth and leather; the older coats only on the first surface, in their own layout.
## No wear cleans the piece.
static func _soil(paint: ShaderMaterial, wear: CoatWear, unrolled: bool, first: bool) -> void:
	paint.set_shader_parameter(&"wear_unrolled", 0.0)
	paint.set_shader_parameter(&"wear_tex", null)
	paint.set_shader_parameter(&"wear_mask", null)
	if wear == null:
		return
	if unrolled and wear.unrolled != null:
		paint.set_shader_parameter(&"wear_tex", wear.unrolled)
		paint.set_shader_parameter(&"wear_unrolled", 1.0)
	elif not unrolled and first and wear.albedo != null and wear.mask != null:
		paint.set_shader_parameter(&"wear_tex", wear.albedo)
		paint.set_shader_parameter(&"wear_mask", wear.mask)


## True when the surface carries the unrolled body in its second UV.
static func is_unrolled(mesh: Mesh, surface: int) -> bool:
	var solid := mesh as ArrayMesh
	return solid != null and (solid.surface_get_format(surface) & Mesh.ARRAY_FORMAT_TEX_UV2) != 0


static func takes_paint(material: BaseMaterial3D) -> bool:
	return (
		material != null
		and material.transparency == BaseMaterial3D.TRANSPARENCY_DISABLED
		and material.shading_mode != BaseMaterial3D.SHADING_MODE_UNSHADED
	)


## The shader of the surface whose material is called `material_name`.
static func shader_for(material_name: String) -> Shader:
	if material_name.ends_with("_Skin_Head"):
		return SKIN
	if material_name.ends_with("_Eyes_Head"):
		return EYE
	if material_name.ends_with("_Face_Head") or material_name.ends_with("_Locks_Hair"):
		return HAIR
	return BODY


## The same surface as `plain` under Wren's light.
static func painted(plain: BaseMaterial3D) -> ShaderMaterial:
	var paint := ShaderMaterial.new()
	paint.resource_name = plain.resource_name
	paint.shader = shader_for(plain.resource_name)
	paint.set_shader_parameter(&"tint", plain.albedo_color)
	paint.set_shader_parameter(&"roughness", plain.roughness)
	paint.set_shader_parameter(&"metallic", plain.metallic)
	paint.set_shader_parameter(&"shine", plain.metallic_specular)
	paint.set_shader_parameter(&"relief", plain.normal_scale)
	if plain.albedo_texture != null:
		paint.set_shader_parameter(&"base_tex", plain.albedo_texture)
	if plain.normal_enabled and plain.normal_texture != null:
		paint.set_shader_parameter(&"relief_tex", plain.normal_texture)
	if plain.roughness_texture != null:
		paint.set_shader_parameter(&"orm_tex", plain.roughness_texture)
	if plain.ao_enabled and plain.ao_texture != null:
		paint.set_shader_parameter(&"occlusion_tex", plain.ao_texture)
	if paint.shader == BODY or paint.shader == HAIR:
		paint.next_pass = _line(plain.albedo_texture, paint.shader == HAIR)
	if paint.shader == BODY:
		paint.set_shader_parameter(&"shade_tint", Color(0.68, 0.65, 0.72))
	if paint.shader == SKIN:
		paint.set_shader_parameter(&"wrap", 0.35)
		paint.set_shader_parameter(&"socket_gain", SOCKET_GAIN)
		paint.set_shader_parameter(&"blush_edge", Color(0.07, 0.03, 0.025))
		paint.set_shader_parameter(&"shade_tint", Color(0.72, 0.68, 0.72))
	elif paint.shader == HAIR:
		# The ears and the forehead share this surface: lit like the face they meet.
		paint.set_shader_parameter(&"wrap", 0.35)
		paint.set_shader_parameter(&"blush_edge", Color(0.07, 0.03, 0.025))
		paint.set_shader_parameter(&"shade_tint", Color(0.72, 0.68, 0.72))
		paint.set_shader_parameter(&"hair_shade_tint", Color(0.66, 0.62, 0.68))
		var loose := plain.resource_name.ends_with("_Locks_Hair")
		paint.set_shader_parameter(&"all_hair", 1.0 if loose else 0.0)
	elif paint.shader == EYE:
		paint.set_shader_parameter(&"shade_tint", Color(0.82, 0.76, 0.76))
	return paint


## The thin sepia line of the storybook, as on the creatures (design/art/art-direction.md, D-049).
## The face, with its eyes and mouth, has none: a line would blacken them.
static func _line(skin: Texture2D, hair_only: bool) -> ShaderMaterial:
	var line := ShaderMaterial.new()
	line.shader = INK
	line.set_shader_parameter(&"width", INK_WIDTH)
	line.set_shader_parameter(&"hair_only", hair_only)
	line.set_shader_parameter(&"distance_gain", CreatureInk.DISTANCE_GAIN)
	line.set_shader_parameter(&"max_width", CreatureInk.FAR_WIDTH)
	if skin != null:
		line.set_shader_parameter(&"skin", skin)
	return line
