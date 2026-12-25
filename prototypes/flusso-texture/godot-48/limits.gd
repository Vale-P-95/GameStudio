# PROTOTYPE - NOT FOR PRODUCTION
extends Node3D
## What the streaming of Godot 4.8 follows and what it does not: one 4K texture per case, all of them
## close enough to need level 0. Prints the level that each one holds after three seconds.
## SLOW=1 SCENE=limits.tscn bash run.sh limits

const FOLDER := "/tmp/flusso-48"
const WITH_UV := "shader_type spatial; uniform sampler2D map : source_color, repeat_enable; void fragment() { ALBEDO = texture(map, UV).rgb; }"
const WORLD := """shader_type spatial; uniform sampler2D map : source_color, repeat_enable; varying vec3 place;
void vertex() { place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() { ALBEDO = texture(map, place.xy * 0.02).rgb; }"""
const WORLD_TOLD := """shader_type spatial; uniform sampler2D map : source_color, repeat_enable; varying vec3 place;
void vertex() { place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec2 uv = place.xy * 0.02;
	vec2 dx = dFdx(uv); vec2 dy = dFdy(uv);
	STREAMING_LOD = 0.5 * log2(max(max(dot(dx, dx), dot(dy, dy)), 1e-30)) + 12.0;
	ALBEDO = texture(map, uv).rgb;
}"""
# The shader repeats the picture 40 times more than the UV says: a coarser level would do.
const SCALED_UV := "shader_type spatial; uniform sampler2D map : source_color, repeat_enable; void fragment() { ALBEDO = texture(map, UV * 40.0).rgb; }"

var _cases: Dictionary[String, Texture2D] = {}
var _next := 0


func _ready() -> void:
	var camera := Camera3D.new()
	camera.position = Vector3(0, 0, 4)
	add_child(camera)
	_quad("StandardMaterial3D", _standard(_texture("StandardMaterial3D")))
	_quad("custom shader, UV", _shader(WITH_UV, _texture("custom shader, UV")))
	_quad("custom shader, world coordinates", _shader(WORLD, _texture("custom shader, world coordinates")))
	_quad("the same with STREAMING_LOD", _shader(WORLD_TOLD, _texture("the same with STREAMING_LOD")))
	_quad("custom shader, UV * 40 (needs a coarser level)", _shader(SCALED_UV, _texture("custom shader, UV * 40 (needs a coarser level)")))
	_multimesh(_standard(_texture("MultiMesh")))
	_skinned(_standard(_texture("skinned mesh")))
	var decal := Decal.new()
	decal.texture_albedo = _texture("Decal")
	decal.position = Vector3(0, 0, 0)
	decal.rotation.x = PI / 2
	add_child(decal)
	var sprite := TextureRect.new()
	sprite.texture = _texture("TextureRect (UI)")
	sprite.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	sprite.size = Vector2(300, 300)
	add_child(sprite)
	_run.call_deferred()


func _run() -> void:
	for i: int in 3:
		await get_tree().create_timer(1.0).timeout
	for i: int in 10:
		await RenderingServer.frame_post_draw
	for name: String in _cases:
		print("LIMIT %s: level %d" % [name, _level(_cases[name])])
	var texture: Texture2D = _cases["StandardMaterial3D"]
	print("LIMIT class %s, is CompressedTexture2D %s, get_image() %s, has_alpha() %s" % [
		texture.get_class(), texture is CompressedTexture2D, texture.get_image().get_size(), texture.has_alpha()])
	var layers := Texture2DArray.new()
	var image := texture.get_image()
	print("LIMIT Texture2DArray from streamed images: error %d, %s, not a StreamedTexture2D" % [
		layers.create_from_images([image, image]), layers.get_class()])
	var ordinary: Texture2D = load("/tmp/flusso-livelli/m0_colour.ctex")
	_standard(ordinary)
	print("LIMIT ordinary .ctex (not imported again): level %d" % _level(ordinary))
	get_viewport().get_texture().get_image().save_jpg("/tmp/flusso-48/limits.jpg")
	get_tree().quit()


func _texture(name: String) -> Texture2D:
	var texture: Texture2D = load("%s/m%d_colour.stex" % [FOLDER, _next])
	_cases[name] = texture
	_next += 1
	return texture


func _level(texture: Texture2D) -> int:
	var device := RenderingServer.get_rendering_device()
	var format := device.texture_get_format(RenderingServer.texture_get_rd_texture(texture.get_rid()))
	return roundi(log(4096.0 / format.width) / log(2.0))


func _standard(texture: Texture2D) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.albedo_texture = texture
	return material


func _shader(code: String, texture: Texture2D) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = Shader.new()
	material.shader.code = code
	material.set_shader_parameter("map", texture)
	return material


func _place(index: int) -> Vector3:
	return Vector3((index % 4) * 1.4 - 2.1, 0.7 - (index / 4) * 1.4, 0)


# A metre shows 2% of the picture: 82 texels on about 88 pixels, so level 0 is needed.
func _mesh() -> ArrayMesh:
	var arrays: Array = QuadMesh.new().get_mesh_arrays()
	var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	for i: int in uvs.size():
		uvs[i] *= 0.02
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


func _quad(_name: String, material: Material) -> void:
	var instance := MeshInstance3D.new()
	instance.mesh = _mesh()
	instance.material_override = material
	instance.position = _place(_next - 1)
	add_child(instance)


func _multimesh(material: Material) -> void:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = _mesh()
	many.instance_count = 2
	many.set_instance_transform(0, Transform3D(Basis(), _place(_next - 1)))
	many.set_instance_transform(1, Transform3D(Basis(), Vector3(0, 0, -200)))
	var instance := MultiMeshInstance3D.new()
	instance.multimesh = many
	instance.material_override = material
	add_child(instance)


func _skinned(material: Material) -> void:
	var skeleton := Skeleton3D.new()
	skeleton.add_bone("root")
	skeleton.position = _place(_next - 1)
	add_child(skeleton)
	var arrays: Array = _mesh().surface_get_arrays(0)
	var count: int = arrays[Mesh.ARRAY_VERTEX].size()
	var bones := PackedInt32Array()
	bones.resize(count * 4)
	var weights := PackedFloat32Array()
	for i: int in count:
		weights.append_array([1.0, 0.0, 0.0, 0.0])
	arrays[Mesh.ARRAY_BONES] = bones
	arrays[Mesh.ARRAY_WEIGHTS] = weights
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var instance := MeshInstance3D.new()
	instance.mesh = mesh
	instance.material_override = material
	instance.skin = skeleton.create_skin_from_rest_transforms()
	skeleton.add_child(instance)
	instance.skeleton = NodePath("..")
