# PROTOTYPE - NOT FOR PRODUCTION
## Shoots one model under the lights of the game, with today's paint and with the coat.
##   ... res://demo.tscn -- model=basajaun lights=back,side,noon looks=today,coat
extends Node3D

## The hours of the game (hold_dawn, hold_morning, hold_noon, hold_night). Azimuth is measured
## from the camera: 0 lights the face, 180 comes from behind.
const LIGHTS := {
	"back": ["#FFB47C", 1.6, 13.0, 155.0, "#7C88BC", 0.62, 1.35],
	"side": ["#FFAE58", 2.4, 26.0, 85.0, "#6A6CC4", 0.40, 1.25],
	"noon": ["#FFEFD4", 2.0, 60.0, 20.0, "#90A8D0", 0.56, 1.15],
	"shade": ["#FFB47C", 1.6, 13.0, 155.0, "#7C88BC", 0.62, 1.35],
	"night": ["#7F92F4", 0.42, 42.0, 150.0, "#33468A", 0.42, 1.3],
}
const TODAY := preload("res://shaders/oggi/creature_paint_thin.gdshader")
const TODAY_HAIR := preload("res://shaders/oggi/wren_hair.gdshader")
const COAT := preload("res://shaders/creature_coat.gdshader")
const VANES := preload("res://shaders/feather.gdshader")
const TODAY_VERTEX := preload("res://shaders/oggi/creature_paint_vertex.gdshader")

var _args := {"model": "basajaun", "lights": "back,side,noon", "looks": "today,coat", "zoom": "full"}
var _sun := DirectionalLight3D.new()
var _env := Environment.new()
var _camera := Camera3D.new()
var _wall := MeshInstance3D.new()
var _model := Node3D.new()


func _ready() -> void:
	for word in OS.get_cmdline_user_args():
		_args[word.get_slice("=", 0)] = word.get_slice("=", 1)
	_stage()
	var spec: Dictionary = CoatModels.LIST[_args["model"]]
	_build(spec)
	var view: Array = spec["views"][_args["zoom"]]
	var centre: Vector3 = view[0]
	var turn := deg_to_rad(float(view[2]))
	_camera.fov = 30.0
	_camera.position = centre + Vector3(sin(turn), float(view[3]), cos(turn)) * float(view[1])
	_camera.look_at_from_position(_camera.position, centre)
	for light: String in (_args["lights"] as String).split(","):
		_set_light(light, turn, centre)
		for look: String in (_args["looks"] as String).split(","):
			_dress(spec, look)
			for i in 3:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			var shot := get_viewport().get_texture().get_image()
			var file := "res://shots/_%s_%s_%s_%s.png" % [_args["model"], _args["zoom"], light, look]
			shot.save_png(ProjectSettings.globalize_path(file))
			print("SHOT ", file)
	get_tree().quit()


func _stage() -> void:
	_env.background_mode = Environment.BG_COLOR
	_env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_env.tonemap_white = 4.0
	_env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	var world := WorldEnvironment.new()
	world.environment = _env
	add_child(world)
	_sun.shadow_enabled = true
	_sun.directional_shadow_max_distance = 30.0
	_sun.shadow_blur = 1.2
	add_child(_sun)
	add_child(_camera)
	add_child(_model)
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(80, 80)
	ground.mesh = plane
	var grass := StandardMaterial3D.new()
	grass.albedo_color = Color("#5d6b3c")
	grass.roughness = 1.0
	ground.material_override = grass
	ground.position.y = -3.0 if _args["model"] == "tarabuso" else 0.0
	add_child(ground)
	var box := BoxMesh.new()
	box.size = Vector3(14, 14, 0.2)
	_wall.mesh = box
	_wall.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	add_child(_wall)


func _set_light(light: String, turn: float, centre: Vector3) -> void:
	var v: Array = LIGHTS[light]
	_sun.light_color = Color(v[0])
	_sun.light_energy = v[1]
	var azimuth := turn + deg_to_rad(float(v[3]))
	var high := deg_to_rad(float(v[2]))
	var to_sun := Vector3(sin(azimuth) * cos(high), sin(high), cos(azimuth) * cos(high))
	_sun.basis = Basis.looking_at(-to_sun, Vector3.UP)
	RenderingServer.global_shader_parameter_set(
		&"sun_glint", Vector4(to_sun.x, to_sun.y, to_sun.z, 1.0)
	)
	_env.ambient_light_color = Color(v[4])
	_env.ambient_light_energy = v[5]
	_env.tonemap_exposure = v[6]
	_env.background_color = Color("#1d2547") if light == "night" else Color("#8d9bb4")
	if light in ["back", "shade"]:
		_env.background_color = Color("#6d7590")
	_wall.visible = light == "shade"
	_wall.position = centre + to_sun * 6.0
	_wall.basis = _sun.basis


func _build(spec: Dictionary) -> void:
	var index := 0
	for surface in CoatModels.surfaces(spec["file"]):
		var arrays: Array = surface["arrays"]
		var flags := 0
		var coat := CoatModels.has_coat(_args["model"], surface, index)
		if coat:
			var part := "_%d" % index if int(spec["mesh"]) == -2 else ""
			var path := "res://tmp_assets/%s%s.coat" % [_args["model"], part]
			var bytes := FileAccess.get_file_as_bytes(path)
			var half := bytes.size() / 2
			var first := PackedByteArray()
			var second := PackedByteArray()
			first.resize(half)
			second.resize(half)
			for i in half / 4:
				first.encode_u32(i * 4, bytes.decode_u32(i * 8))
				second.encode_u32(i * 4, bytes.decode_u32(i * 8 + 4))
			arrays[Mesh.ARRAY_CUSTOM0] = first
			arrays[Mesh.ARRAY_CUSTOM1] = second
			flags = (
				Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT
				| Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT
			)
		arrays[Mesh.ARRAY_BONES] = null
		arrays[Mesh.ARRAY_WEIGHTS] = null
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, flags)
		var node := MeshInstance3D.new()
		node.mesh = mesh
		node.transform = surface["place"]
		var plain := surface["material"] as BaseMaterial3D
		if plain == null:
			plain = StandardMaterial3D.new()
		_shrink(plain)
		node.set_meta(&"plain", plain)
		node.set_meta(&"coat", coat)
		_model.add_child(node)
		index += 1


## Textures as the importer leaves them: half size here, with mipmaps.
func _shrink(plain: BaseMaterial3D) -> void:
	for slot in [
		BaseMaterial3D.TEXTURE_ALBEDO,
		BaseMaterial3D.TEXTURE_NORMAL,
		BaseMaterial3D.TEXTURE_ROUGHNESS,
		BaseMaterial3D.TEXTURE_AMBIENT_OCCLUSION,
	]:
		var texture := plain.get_texture(slot)
		if texture == null:
			continue
		var image := texture.get_image()
		if image.get_width() > 2048:
			image.resize(2048, 2048, Image.INTERPOLATE_BILINEAR)
		image.generate_mipmaps()
		plain.set_texture(slot, ImageTexture.create_from_image(image))


func _dress(spec: Dictionary, look: String) -> void:
	for node: MeshInstance3D in _model.get_children():
		var plain: BaseMaterial3D = node.get_meta(&"plain")
		var paint := ShaderMaterial.new()
		var coat: bool = node.get_meta(&"coat")
		if coat and look == "coat":
			paint.shader = VANES if spec.has("feathers") else COAT
			for key: String in spec["coat"]:
				paint.set_shader_parameter(key, spec["coat"][key])
			paint.set_shader_parameter(&"hairs_per_metre", spec["hairs"])
		elif coat and _args["model"] == "wren":
			paint.shader = TODAY_HAIR
			paint.set_shader_parameter(&"all_hair", 1.0)
			paint.set_shader_parameter(&"hair_shade_tint", Color(0.66, 0.62, 0.68))
		else:
			paint.shader = TODAY_VERTEX if spec.has("feathers") else TODAY
		paint.set_shader_parameter(&"tint", plain.albedo_color)
		paint.set_shader_parameter(&"roughness", plain.roughness)
		paint.set_shader_parameter(&"relief", plain.normal_scale)
		if coat and look == "coat" and _args["model"] == "wren":
			# The colour correction wren_hair.gdshader makes on the same texture.
			paint.set_shader_parameter(&"tint", Color(0.72, 0.73, 0.76).linear_to_srgb())
		if plain.albedo_texture != null:
			paint.set_shader_parameter(&"skin_tex", plain.albedo_texture)
			paint.set_shader_parameter(&"base_tex", plain.albedo_texture)
		if plain.normal_enabled and plain.normal_texture != null:
			paint.set_shader_parameter(&"relief_tex", plain.normal_texture)
		if plain.roughness_texture != null:
			paint.set_shader_parameter(&"orm_tex", plain.roughness_texture)
			paint.set_shader_parameter(&"occlusion", 1.0 if plain.ao_enabled else 0.0)
		node.material_override = paint
