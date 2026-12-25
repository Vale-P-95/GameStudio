## PROTOTYPE - NOT FOR PRODUCTION
## The square of the Empty Village rebuilt small: low ring wall and dry fountain at the place and
## turn they have in the game, with a dry stone wall and two rocks beside them. Real shaders of the
## game (kit_surface, storybook_stone, land_line) and real atlases, old and re-cut stones in turn.
## Arguments after --: out=<folder> views=a,b  only=prima|dopo|lod1  tones=0 (engine light on the
## kit, as in the game today) grey=1 (shape only)  game=<repository with the real textures>
extends Node3D

const Banco := preload("res://comune/banco.gd")
const PIECES := "res://uscita/rocce/glb/"
const TONES := """
void light() {
	float lit = clamp(dot(NORMAL, LIGHT) * 0.72 + 0.28, 0.0, 1.0) * ATTENUATION;
	float t1 = smoothstep(0.08, 0.34, lit);
	float t2 = smoothstep(0.46, 0.82, lit);
	vec3 tone = mix(vec3(0.342, 0.285, 0.539), vec3(0.955, 0.888, 0.787), t1);
	tone = mix(tone, vec3(1.30, 1.24, 1.12), t2);
	DIFFUSE_LIGHT += LIGHT_COLOR * tone * (1.0 / PI);
}
"""
## eye, target, field of view
const VIEWS := {
	"muretto_vicino": [Vector3(7.95, 1.2, 5.5), Vector3(6.75, 0.3, 4.1), 60.0],
	"muretto_gioco": [Vector3(8.6, 1.75, 8.4), Vector3(4.6, 0.25, 3.6), 55.0],
	"fontana_vicino": [Vector3(4.1, 1.35, 2.75), Vector3(2.9, 0.45, 1.9), 60.0],
	"fontana_gioco": [Vector3(5.6, 1.9, 5.0), Vector3(-0.3, 0.55, 0.0), 55.0],
	"secco_vicino": [Vector3(20.6, 1.15, 1.6), Vector3(20.2, 0.62, 0.0), 55.0],
	"secco_gioco": [Vector3(22.6, 1.8, 4.8), Vector3(20.3, 0.5, 0.0), 50.0],
	"masso_vicino": [Vector3(28.6, 1.25, 2.6), Vector3(28.0, 0.55, 0.0), 55.0],
	"masso_gioco": [Vector3(31.0, 1.8, 5.2), Vector3(29.6, 0.4, 0.0), 50.0],
	"mura_vicino": [Vector3(40.4, 1.5, 3.2), Vector3(40.0, 1.3, 0.0), 60.0],
	"mura_gioco": [Vector3(44.0, 1.8, 8.0), Vector3(43.0, 1.5, 0.0), 60.0],
}
## piece, place, turn, size
const SET := [
	["threshing_floor", Vector3.ZERO, 36.0, 1.0],
	["dry_fountain", Vector3(0, 0.06, 0), 20.0, 1.0],
	["drystone_a", Vector3(18.6, 0, 0), 0.0, 1.0],
	["drystone_a", Vector3(21.8, 0, 0), 0.0, 1.0],
	["field_rocks", Vector3(24.8, 0, 0.6), 0.0, 1.0],
	["rock_field_a", Vector3(28.0, 0, 0), 25.0, 1.3],
	["rock_field_a", Vector3(31.2, -0.05, -0.8), 200.0, 1.7],
	["borgo_town_wall", Vector3(40, 0, 0), 0.0, 1.0],
	["cistern_wall", Vector3(47, 0, 0), 0.0, 1.0],
]
const VILLAGE := ["threshing_floor"]  # pieces that wear the village atlas

var _args := {}
var _game := "/home/user/GameStudio/"
var _materials := {}


func _ready() -> void:
	for word in OS.get_cmdline_user_args():
		_args[word.get_slice("=", 0)] = word.get_slice("=", 1)
	_game = _args.get("game", _game)
	_light()
	_ground()
	var camera := Camera3D.new()
	add_child(camera)
	var out: String = _args.get("out", "res://uscita/rocce/")
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
	var names: Array = (
		Array(String(_args["views"]).split(",")) if _args.has("views") else VIEWS.keys()
	)
	for look: String in String(_args.get("only", "prima,dopo")).split(","):
		var stage := _stage({"prima": "_prima", "dopo": "", "lod1": "_LOD1"}[look])
		for view: String in names:
			camera.fov = VIEWS[view][2]
			camera.position = VIEWS[view][0]
			camera.look_at(VIEWS[view][1])
			for i in 3:
				await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s%s_%s.png" % [out, view, look])
			print(
				(
					"%s %s primitives %d"
					% [
						view,
						look,
						RenderingServer.viewport_get_render_info(
							get_viewport().get_viewport_rid(),
							RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE,
							RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME
						)
					]
				)
			)
		stage.free()
	get_tree().quit()


func _light() -> void:
	var sun := Banco.light(self, Banco.SUN_LOW)
	sun.light_energy = 1.5
	for node in get_children():
		if node is WorldEnvironment:
			node.environment.tonemap_white = 4.0
			node.environment.ambient_light_energy = 0.6


func _ground() -> void:
	var shader := Shader.new()
	shader.code = (
		"shader_type spatial;\nuniform sampler2D paint : source_color, repeat_enable,"
		+ " filter_linear_mipmap;"
		+ "varying vec2 at;\nvoid vertex() { at = VERTEX.xz / 3.0; }\n"
		+ "void fragment() { ALBEDO = texture(paint, at).rgb * vec3(0.74, 0.70, 0.86);"
		+ " ROUGHNESS = 1.0; SPECULAR = 0.0; }\n"
		+ TONES
	)
	var paint := ShaderMaterial.new()
	paint.shader = shader
	paint.set_shader_parameter("paint", _image("/home/user/rocce_lav/lib/hollow_pale_path.webp"))
	var plane := PlaneMesh.new()
	plane.size = Vector2(160, 160)
	var ground := MeshInstance3D.new()
	ground.mesh = plane
	ground.material_override = paint
	add_child(ground)


func _stage(suffix: String) -> Node3D:
	var stage := Node3D.new()
	add_child(stage)
	for spec: Array in SET:
		var path := ProjectSettings.globalize_path("%s%s%s.glb" % [PIECES, spec[0], suffix])
		if not FileAccess.file_exists(path):
			continue
		var piece := MeshInstance3D.new()
		piece.mesh = _mesh(path, spec[0])
		piece.position = spec[1]
		piece.rotation_degrees.y = spec[2]
		piece.scale = Vector3.ONE * float(spec[3])
		stage.add_child(piece)
	return stage


func _mesh(path: String, piece: String) -> ArrayMesh:
	var document := GLTFDocument.new()
	var state := GLTFState.new()
	document.append_from_file(path, state)
	var source := state.meshes[0].mesh.get_mesh()
	var made := ArrayMesh.new()
	for i in source.get_surface_count():
		var tool := SurfaceTool.new()
		tool.create_from(source, i)
		tool.generate_tangents()
		tool.commit(made)
		made.surface_set_material(i, _material(source.surface_get_material(i).resource_name, piece))
	return made


func _material(label: String, piece: String) -> Material:
	if _args.has("grey") and not label.contains("Grass"):
		var clay := StandardMaterial3D.new()
		clay.albedo_color = Color(0.72, 0.68, 0.62)
		clay.roughness = 1.0
		return clay
	var key := label + ("v" if piece in VILLAGE else "h")
	if _materials.has(key):
		return _materials[key]
	var land := _game + "assets/art/3d/environments/hollow_plains/"
	var made: Material
	if label.contains("Grass"):
		var leaf := StandardMaterial3D.new()
		leaf.albedo_texture = _image(land + "hp_house_kit/hp_house_kit_albedo.png")
		leaf.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
		leaf.vertex_color_use_as_albedo = true
		leaf.cull_mode = BaseMaterial3D.CULL_DISABLED
		made = leaf
	elif label == "stone":
		var stone := ShaderMaterial.new()
		stone.shader = _shader("storybook_stone.gdshader", false)
		for pair: Array in [
			["stone", "#A89684"], ["deep", "#6E5C58"], ["lichen", "#BDAE72"], ["dust", "#A98460"]
		]:
			stone.set_shader_parameter("%s_color" % pair[0], Color(pair[1]))
		stone.next_pass = _ink()
		made = stone
	else:
		var kit := ShaderMaterial.new()
		kit.shader = _shader("kit_surface.gdshader", _args.get("tones", "1") == "1")
		var atlas := (
			"hollow_plains_kit/hollow_plains_kit_%s.png"
			if piece in VILLAGE
			else "hollow_plains_house/hollow_plains_house_%s.png"
		)
		kit.set_shader_parameter("albedo_atlas", _image(land + atlas % "albedo"))
		kit.set_shader_parameter("normal_atlas", _image(land + atlas % "relief"))
		kit.set_shader_parameter(
			"orm_atlas", _image(land + "hollow_plains_house/hollow_plains_house_orm.png")
		)
		kit.set_shader_parameter("mineral_grain", _image(land + "hp_house_kit/hp_grain_albedo.png"))
		kit.set_shader_parameter(
			"mineral_relief", _image(land + "hp_house_kit/hp_grain_normal.png")
		)
		kit.set_shader_parameter("stone_tint", Vector3(1.58, 1.38, 1.16))
		kit.next_pass = _ink()
		made = kit
	_materials[key] = made
	return made


func _ink() -> ShaderMaterial:
	var ink := ShaderMaterial.new()
	ink.shader = _shader("land_line.gdshader", false)
	return ink


## A shader of the game read from the repository, without its includes and project globals.
func _shader(file: String, tones: bool) -> Shader:
	var dir := ProjectSettings.globalize_path("res://../../assets/art/shaders/")
	var code := FileAccess.get_file_as_string(dir + file)
	code = code.replace(
		'#include "res://assets/art/shaders/far_fade.gdshaderinc"',
		FileAccess.get_file_as_string(dir + "far_fade.gdshaderinc")
	)
	code = code.replace("global uniform float street_drying;", "const float street_drying = 1.0;")
	code = code.replace("_mipmap_anisotropic", "_mipmap")
	var made := Shader.new()
	made.code = code + (TONES if tones else "")
	return made


func _image(path: String) -> ImageTexture:
	var image := Image.load_from_file(path)
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)
