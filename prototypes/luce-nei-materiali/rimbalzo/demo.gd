# PROTOTYPE - NOT FOR PRODUCTION
## The five places of the test, as the game draws them today and with the bounce, same camera, sun
## and exposure. Usage: demo.tscn -- [out=/folder] [light=side,low,noon,night] [place=name,..]
extends Node3D

const ASSETS := "res://tmp_assets/"
## Elevation, turn of the sun from the camera (0 = behind the eye), colour, energy, ambient colour
## and energy, exposure. After the clock of the Hollow Plains.
const LIGHTS := {
	"side": [38.0, NAN, "#FFD491", 1.9, "#99A6C4", 0.66, 1.0],
	"low": [12.0, 160.0, "#FF9440", 1.35, "#B08C8A", 0.72, 1.35],
	"noon": [62.0, 15.0, "#FFDDA4", 2.2, "#99A6C4", 0.66, 0.9],
	"night": [30.0, NAN, "#8FA6DC", 0.0, "#5A68A0", 0.5, 1.15],
}
## Place of the eye around the figure: turn, height, distance, how far aside it looks.
const VIEWS := {
	"terra_rossa": [65.0, 1.25, 3.6, 0.0],
	"erba": [65.0, 1.25, 3.6, 0.0],
	"muro_ocra": [15.0, 1.25, 3.8, 0.22],
	"sotto_albero": [65.0, 1.25, 3.6, 0.0],
	"porta": [25.0, 1.25, 3.8, 0.0],
}

var _args := {}
var _data := SceneData.read()
var _field := BounceField.new()
var _sun := DirectionalLight3D.new()
var _camera := Camera3D.new()
var _env := Environment.new()
## Node, surface, material of today, material with the bounce.
var _dressed: Array[Array] = []
var _wren := Node3D.new()


func _ready() -> void:
	for arg in OS.get_cmdline_user_args():
		var pair := arg.split("=")
		_args[pair[0]] = pair[1] if pair.size() > 1 else ""
	_env.background_mode = Environment.BG_COLOR
	_env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_env.tonemap_white = 4.0
	var world := WorldEnvironment.new()
	world.environment = _env
	add_child(world)
	_sun.shadow_enabled = true
	_sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	_sun.directional_shadow_max_distance = 45.0
	_sun.shadow_normal_bias = 1.6
	add_child(_sun)
	_camera.fov = 26.0
	add_child(_camera)
	_build_land()
	_build_tree()
	_build_wren()
	_field.sun = _sun
	_field.set_process(false)
	add_child(_field)
	SceneData.fill(_field, _data)
	await get_tree().process_frame
	await _shoot()
	get_tree().quit()


func _shoot() -> void:
	var out: String = _args.get("out", "user://")
	for light: String in _args.get("light", "side").split(","):
		for station: Dictionary in _data["stations"]:
			var name: String = station["name"]
			if _args.has("place") and not name in _args["place"].split(","):
				continue
			_place(light, station)
			_field.refresh(_camera.global_position, 2)
			for bounce: bool in [false, true]:
				_wear(bounce)
				for i in 2:
					await RenderingServer.frame_post_draw
				var picture := get_viewport().get_texture().get_image()
				picture.save_png("%s/%s_%s_%s.png" % [out, light, name, "dopo" if bounce else "prima"])


func _place(light: String, station: Dictionary) -> void:
	var values: Array = LIGHTS[light]
	var view: Array = VIEWS[station["name"]]
	var at := Vector3(station["at"][0], 0.0, station["at"][1])
	var turn := deg_to_rad(view[0])
	var toward := Vector3(sin(turn), 0.0, cos(turn))
	var aside := toward.cross(Vector3.UP) * float(view[3])
	_wren.position = at
	_wren.rotation.y = turn - 0.35
	_camera.position = at + toward * float(view[2]) + Vector3.UP * float(view[1]) - aside
	_camera.look_at(at + Vector3.UP * 1.02 - aside)
	var azimuth: float = _data["sun"]["azimuth"]
	if not is_nan(values[1]):
		azimuth = float(view[0]) + float(values[1])
	_sun.basis = Basis.looking_at(-SceneData.to_sun(values[0], azimuth))
	_sun.light_color = Color(String(values[2]))
	_sun.light_energy = values[3]
	_env.ambient_light_color = Color(String(values[4]))
	_env.ambient_light_energy = values[5]
	_env.tonemap_exposure = values[6]
	_env.background_color = Color("#B9CBD8") if light != "night" else Color("#1C2440")
	if light == "low":
		_env.background_color = Color("#E8B486")


func _wear(bounce: bool) -> void:
	for one in _dressed:
		(one[0] as MeshInstance3D).set_surface_override_material(one[1], one[3 if bounce else 2])


func _build_land() -> void:
	var size := SceneData.LAND_SIZE * SceneData.LAND_METRES
	var land := PlaneMesh.new()
	land.size = Vector2.ONE * size
	land.subdivide_width = 47
	land.subdivide_depth = 47
	var image := Image.create_empty(1024, 1024, false, Image.FORMAT_RGBAH)
	for y in 1024:
		for x in 1024:
			var at := (Vector2(x, y) + Vector2.ONE * 0.5) / 1024.0 * size - Vector2.ONE * size * 0.5
			# A ragged border: earth is not cut with a ruler.
			at += Vector2(sin(at.y * 3.1) + sin(at.y * 7.7), sin(at.x * 2.7) + sin(at.x * 8.3)) * 0.12
			image.set_pixel(x, y, SceneData.paint_at(_data, at))
	_piece(land, Vector3.ZERO, Color.WHITE, ImageTexture.create_from_image(image))
	for box: Dictionary in _data["boxes"]:
		var mesh := BoxMesh.new()
		mesh.size = Vector3(box["half"][0] * 2.0, box["top"] - box["bottom"], box["half"][1] * 2.0)
		var at := Vector3(box["middle"][0], (box["top"] + box["bottom"]) * 0.5, box["middle"][1])
		_piece(mesh, at, SceneData.colour(box["paint"]))


func _piece(mesh: Mesh, at: Vector3, paint: Color, map: Texture2D = null) -> void:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.position = at
	add_child(node)
	var pair: Array[ShaderMaterial] = []
	for name: String in ["land_today", "land_bounce"]:
		var material := ShaderMaterial.new()
		material.shader = load("res://shaders/%s.gdshader" % name)
		material.set_shader_parameter("paint", Vector3(paint.r, paint.g, paint.b))
		if map != null:
			material.set_shader_parameter("map", map)
		pair.append(material)
	_dressed.append([node, 0, pair[0], pair[1]])


func _model(file: String) -> Node:
	var state := GLTFState.new()
	var document := GLTFDocument.new()
	if document.append_from_file(ProjectSettings.globalize_path(ASSETS + file), state) != OK:
		return null
	return document.generate_scene(state)


func _picture(file: String) -> Texture2D:
	var image := Image.load_from_file(ProjectSettings.globalize_path(ASSETS + file))
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)


## The oak of the game with its own shaders, the same before and after.
func _build_tree() -> void:
	var scene := _model("tree_oak_a_LOD0.glb")
	if scene == null:
		return
	add_child(scene)
	(scene as Node3D).position = Vector3(6.0, 0.0, -12.0)
	var bark := ShaderMaterial.new()
	bark.shader = load("res://shaders/oggi/storybook_bark.gdshader")
	bark.set_shader_parameter("bark_tex", _picture("tree_oak_bark.png"))
	bark.set_shader_parameter("bark_normal", _picture("tree_oak_bark_normal.png"))
	var leaves := ShaderMaterial.new()
	leaves.shader = load("res://shaders/oggi/storybook_leaves.gdshader")
	leaves.set_shader_parameter("leaves_tex", _picture("tree_oak_leaves.png"))
	for node: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		for i in node.mesh.get_surface_count():
			var is_leaf := node.mesh.surface_get_material(i).resource_name == "leaves"
			node.set_surface_override_material(i, leaves if is_leaf else bark)


## Wren with the light of the game; the jacket is dyed white.
func _build_wren() -> void:
	add_child(_wren)
	var scene := _model("wren_outfit_default.glb")
	if scene == null:
		return
	_wren.add_child(scene)
	for node: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		for i in node.mesh.get_surface_count():
			var plain := node.mesh.surface_get_material(i) as BaseMaterial3D
			if plain.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
				continue
			var pair: Array[ShaderMaterial] = []
			for path: String in ["oggi/wren_body", "wren_body_bounce"]:
				pair.append(_painted(plain, load("res://shaders/%s.gdshader" % path)))
			_dressed.append([node, i, pair[0], pair[1]])


func _painted(plain: BaseMaterial3D, shader: Shader) -> ShaderMaterial:
	var paint := ShaderMaterial.new()
	paint.shader = shader
	paint.set_shader_parameter("tint", plain.albedo_color)
	paint.set_shader_parameter("roughness", plain.roughness)
	paint.set_shader_parameter("metallic", plain.metallic)
	paint.set_shader_parameter("shine", plain.metallic_specular)
	paint.set_shader_parameter("relief", plain.normal_scale)
	paint.set_shader_parameter("base_tex", plain.albedo_texture)
	if plain.normal_enabled and plain.normal_texture != null:
		paint.set_shader_parameter("relief_tex", plain.normal_texture)
	if plain.roughness_texture != null:
		paint.set_shader_parameter("orm_tex", plain.roughness_texture)
	if plain.ao_enabled and plain.ao_texture != null:
		paint.set_shader_parameter("occlusion_tex", plain.ao_texture)
	paint.set_shader_parameter("shade_tint", Color(0.68, 0.65, 0.72))
	var name := plain.resource_name
	if name.contains("Head") or name.contains("Mani"):
		paint.set_shader_parameter("wrap", 0.35)
		paint.set_shader_parameter("blush_edge", Color(0.07, 0.03, 0.025))
		paint.set_shader_parameter("shade_tint", Color(0.72, 0.68, 0.72))
	if name == "M_WrenDefault":
		paint.set_shader_parameter("whiten", 1.0)
	return paint
