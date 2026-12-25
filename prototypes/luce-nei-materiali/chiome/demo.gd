# PROTOTYPE - NOT FOR PRODUCTION
## Crowns under the light of the game, with today's shader and with light that travels through them.
## Usage: godot --path . res://demo.tscn -- <folder> <shot> [<shot> ...]
## A shot is scene:sun:look[:level[:model]]
##   scene one, nudge (one, half a pixel aside), grove, under, lamp, wall, fence   sun back, back30, side, noon, night, nosun
##   look today, crown (round 1: both, raw, past, share), crown2 (round 2)
##   level 0..2 forces a level of detail   model oak, alder
extends Node3D

const CrownField := preload("res://crown_field.gd")
const ASSETS := "res://tmp_assets/"
const EYE := Vector3(0.0, 1.7, 15.0)
## Direction to the light, colour, energy, ambient, exposure, then the sky: zenith, horizon, lit and
## shaded clouds, horizon curve, cover. Hours 17.6, 14.8, 12.5 and 0 of the Hollow Plains.
const EVENING := ["#56639E", "#FF9748", "#FFDDAE", "#86709C", 0.7, 0.46]
const DAY := ["#2F7CCB", "#CFE0EA", "#FFF6E0", "#8E8CC0", 0.3, 0.2]
const NIGHT := ["#0F1734", "#2E3F6C", "#6A7299", "#232B48", 0.7, 0.3]
const SUNS := {
	"back": [Vector2(6, 15), "#FF9440", 1.35, "#B08C8A", 0.72, 1.35, EVENING],
	"back30": [Vector2(6, 30), "#FFC47C", 1.7, "#A99AA8", 0.69, 1.2, EVENING],
	"side": [Vector2(-90, 25), "#FFCE88", 2.45, "#99A6C4", 0.66, 1.1, DAY],
	"noon": [Vector2(180, 62), "#FFDDA4", 2.2, "#99A6C4", 0.66, 0.9, DAY],
	"night": [Vector2(20, 35), "#9DB8F5", 0.42, "#333F6E", 0.45, 0.8, NIGHT],
	"nosun": [Vector2(6, 15), "#FF9440", 0.0, "#B08C8A", 0.72, 1.35, EVENING],
}
## Colour of the plain in linear light, and how the ambient is shared out between the pieces.
const GROUND_PAINT := Color(0.72, 0.60, 0.33)
const SHADERS := {
	"today": "res://assets/art/shaders/storybook_leaves.gdshader",
	"crown2": "res://crown_leaves_2.gdshader",
}
const LOOKS := {
	"oak": {"tint": "#C2EEC0", "paint": Vector3(0.142, 0.132, 0.049)},
	"alder":
	{
		"tint": "#EDEFE4",
		"paint": Vector3(0.082, 0.137, 0.055),
		"deep_tint": Color(0.56, 0.62, 0.62),
		"sunny_tint": Color(0.96, 0.95, 0.80),
		"shadow_tint": Color(0.48, 0.54, 0.66),
		"mid_tint": Color(0.82, 0.86, 0.84),
		"light_tint": Vector3(1.30, 1.24, 1.02),
		"through_strength": 0.45,
		"sky_gain": 3.1,
		"shaft_size": 0.45,
	},
}

var _meshes: Dictionary[String, ArrayMesh] = {}
var _pictures: Dictionary[String, Texture2D] = {}
var _materials: Array[ShaderMaterial] = []
var _stage: Node3D


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 2:
		args = PackedStringArray(["", "one:back:crown"])
	get_viewport().msaa_3d = Viewport.MSAA_4X
	RenderingServer.directional_shadow_atlas_set_size(4096, true)
	for shot in args.slice(1):
		await _shoot(args[0], shot)
	if args[0] != "":
		get_tree().quit()


func _shoot(folder: String, shot: String) -> void:
	var parts := shot.split(":")
	var level := int(parts[3]) if parts.size() > 3 and parts[3] != "" else -1
	var kind := parts[4] if parts.size() > 4 else "oak"
	if _stage != null:
		_stage.free()
	_stage = Node3D.new()
	add_child(_stage)
	_materials.clear()
	_light(parts[1])
	_ground()
	var spots := [Vector3.ZERO]
	var far := 1.0
	if parts[0] == "grove":
		spots = [
			Vector3(-6.5, 0, 0), Vector3(1.0, 0, -3), Vector3(7.5, 0, 1), Vector3(-2.5, 0, -10),
			Vector3(6.0, 0, -11), Vector3(-10, 0, -8), Vector3(13, 0, -7)
		]
		far = 1.25
	for i in spots.size():
		var model := "tree_%s_a" % kind
		var tree := _tree(model, kind, level, parts[2])
		tree.position = spots[i]
		tree.rotation.y = i * 1.9
		tree.scale = Vector3.ONE * (1.0 + 0.12 * sin(i * 5.0))
	if parts[0] == "wall":
		_wall(parts[1], 9.0, 14.0)
	elif parts[0] == "fence":
		# As close as a house gets to a tree: inside what the shadow lookup jumps over.
		_wall(parts[1], 5.6, 9.0)
	if parts[0] == "lamp":
		var lamp := OmniLight3D.new()
		lamp.light_color = Color("#FFB060")
		lamp.light_energy = 3.0
		lamp.omni_range = 9.0
		lamp.shadow_enabled = true
		lamp.position = Vector3(-2.5, 2.6, 3.5)
		_stage.add_child(lamp)
	var camera := Camera3D.new()
	camera.fov = 45.0 if parts[0] == "grove" else 34.0
	_stage.add_child(camera)
	camera.look_at_from_position(EYE * far, Vector3(0.0, 4.6 if parts[0] == "grove" else 5.0, 0.0))
	if parts[0] == "nudge":
		camera.position.x += 0.005
	if parts[0] == "under":
		# What a walker sees: under the branches, eyes up toward the light.
		camera.fov = 60.0
		var ahead := _to_light(parts[1])
		var from := Vector3(-ahead.x, 0, -ahead.z).normalized() * 4.2 + Vector3(1.6, 1.7, 0)
		camera.look_at_from_position(from, Vector3(0.0, 5.0, 0.0))
	camera.current = true
	if folder == "":
		return
	for i in 4:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var name := "%s/%s.png" % [folder, shot.replace(":", "_")]
	get_viewport().get_texture().get_image().save_png(name)
	print("saved %s" % name)


func _light(sun_name: String) -> void:
	var data: Array = SUNS[sun_name]
	var to_light := _to_light(sun_name)
	var sun := DirectionalLight3D.new()
	sun.light_color = Color(data[1])
	sun.light_energy = data[2]
	sun.shadow_enabled = true
	sun.shadow_blur = 2.4
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = 150.0
	_stage.add_child(sun)
	sun.basis = Basis.looking_at(-to_light, Vector3.UP)
	RenderingServer.global_shader_parameter_set(
		&"sun_glint", Vector4(to_light.x, to_light.y, to_light.z, 0.17 if sun_name == "night" else 0.99)
	)
	_share_ambient(data, to_light)
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = _sky(data, sun_name == "night")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(data[3])
	env.ambient_light_energy = data[4]
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_white = 4.0
	env.tonemap_exposure = data[5]
	var holder := WorldEnvironment.new()
	holder.environment = env
	_stage.add_child(holder)


## Storybook sky of the game (StorybookAtmosphere.make_sky), with the colours of the hour.
func _sky(data: Array, night: bool) -> Sky:
	var noise := FastNoiseLite.new()
	noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	noise.seed = 11
	noise.frequency = 4.0 / 512.0
	noise.fractal_octaves = 4
	if not _pictures.has("clouds"):
		var image := noise.get_seamless_image(512, 512, false, false, 0.5, true)
		image.convert(Image.FORMAT_RGBA8)
		image.generate_mipmaps()
		_pictures["clouds"] = ImageTexture.create_from_image(image)
	var paint := ShaderMaterial.new()
	paint.shader = load("res://assets/art/shaders/storybook_sky.gdshader")
	paint.set_shader_parameter("cloud_noise", _pictures["clouds"])
	var hour: Array = data[6]
	paint.set_shader_parameter("sky_top_color", Color(hour[0]))
	paint.set_shader_parameter("sky_horizon_color", Color(hour[1]))
	paint.set_shader_parameter("cloud_light_color", Color(hour[2]))
	paint.set_shader_parameter("cloud_shade_color", Color(hour[3]))
	# Still clouds: every column of a comparison has the same sky.
	paint.set_shader_parameter("cloud_speed", 0.0)
	paint.set_shader_parameter("horizon_curve", hour[4])
	paint.set_shader_parameter("cloud_coverage", hour[5])
	paint.set_shader_parameter("sun_glow_color", Color(data[1]))
	paint.set_shader_parameter("ground_color", Color(data[3]).darkened(0.25))
	paint.set_shader_parameter("night_amount", 1.0 if night else 0.0)
	var sky := Sky.new()
	sky.sky_material = paint
	sky.radiance_size = Sky.RADIANCE_SIZE_64
	return sky


## The flat ambient of the hour split into zenith, sun side and ground, as DayNightCycle would do.
## The three keep the hues of the painted sky and their weighed mean stays the ambient colour, so
## the hour looks as bright as it was.
func _share_ambient(data: Array, to_light: Vector3) -> void:
	var hour: Array = data[6]
	var top := _linear(Color(hour[0]))
	var low := _linear(Color(hour[1]))
	var sun := _linear(Color(data[1])) * float(data[2]) / PI
	var zenith := top.lerp(low, 0.35)
	var sunward := low + sun * 0.5
	# Away from the sun the horizon is pale and cold: the shadow of the earth climbing the sky.
	var farside := (top + low) * 0.5
	var ground := _linear(GROUND_PAINT) * (zenith * 0.6 + sun * to_light.y)
	var ambient := _linear(Color(data[3])) * float(data[4])
	var mean := zenith * 0.30 + (sunward + farside) * 0.20 + ground * 0.30
	var scale := ambient / mean.max(Vector3.ONE * 1e-4)
	RenderingServer.global_shader_parameter_set(&"sky_zenith", zenith * scale)
	RenderingServer.global_shader_parameter_set(&"sky_sunward", sunward * scale)
	RenderingServer.global_shader_parameter_set(&"sky_farside", farside * scale)
	RenderingServer.global_shader_parameter_set(&"sky_ground", ground * scale)


static func _linear(c: Color) -> Vector3:
	var l := c.srgb_to_linear()
	return Vector3(l.r, l.g, l.b)


## Angle 0 is straight behind the tree, 180 behind the camera.
static func _to_light(sun_name: String) -> Vector3:
	var angles: Vector2 = SUNS[sun_name][0]
	var turn := deg_to_rad(angles.x)
	var up := deg_to_rad(angles.y)
	return Vector3(sin(turn) * cos(up), sin(up), -cos(turn) * cos(up))


func _ground() -> void:
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(300, 300)
	ground.mesh = plane
	ground.material_override = _paint("res://ground.gdshader")
	_stage.add_child(ground)


func _wall(sun_name: String, away: float, tall: float) -> void:
	var to_light := _to_light(sun_name)
	var flat := Vector3(to_light.x, 0, to_light.z).normalized()
	var wall := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(40, tall, 0.6)
	wall.mesh = box
	wall.material_override = _paint("res://ground.gdshader")
	# Only its shadow: the picture stays the same as without the wall.
	wall.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	_stage.add_child(wall)
	wall.look_at_from_position(flat * away + Vector3.UP * tall * 0.5, Vector3.UP * tall * 0.5)


func _paint(path: String) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = load(path)
	_materials.append(material)
	return material


func _picture(file: String) -> Texture2D:
	if not _pictures.has(file):
		var image := Image.load_from_file(
			ProjectSettings.globalize_path(file if file.begins_with("res://") else ASSETS + file)
		)
		image.generate_mipmaps()
		_pictures[file] = ImageTexture.create_from_image(image)
	return _pictures[file]


func _tree(model: String, kind: String, level: int, look: String) -> Node3D:
	var tree := Node3D.new()
	_stage.add_child(tree)
	var shown := maxi(level, 0)
	var leaves := MeshInstance3D.new()
	var fields := "chord" if look.begins_with("crown2") else "path"
	leaves.mesh = _mesh(model, "leaves", shown, fields)
	var paint := _paint(SHADERS.get(look, "res://crown_leaves.gdshader"))
	for key: String in LOOKS[kind]:
		paint.set_shader_parameter(key, LOOKS[kind][key])
	paint.set_shader_parameter("leaves_tex", _picture("tree_%s_leaves.png" % kind))
	if fields == "chord":
		paint.set_shader_parameter("relief_tex", _picture("res://fields/leaf_relief_%s.png" % kind))
	paint.set_shader_parameter("path_range", CrownField.RANGE)
	paint.set_shader_parameter("reach_range", CrownField.REACH_RANGE)
	paint.set_shader_parameter("crown_paint", LOOKS[kind]["paint"])
	paint.set_shader_parameter("own_shadow", {"raw": 0, "past": 1, "share": 2}.get(look, 3))
	leaves.material_override = paint
	leaves.set_instance_shader_parameter(&"leaf_tint", Color(String(LOOKS[kind]["tint"])))
	leaves.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	tree.add_child(leaves)
	var bark := MeshInstance3D.new()
	bark.mesh = _mesh(model, "bark", shown)
	var skin := _paint("res://assets/art/shaders/storybook_bark.gdshader")
	skin.set_shader_parameter("bark_tex", _picture("tree_%s_bark.png" % kind))
	skin.set_shader_parameter("bark_normal", _picture("tree_%s_bark_normal.png" % kind))
	bark.material_override = skin
	bark.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	tree.add_child(bark)
	# As in TreeLibrary: the second level of detail casts the shadow.
	for part: String in ["leaves", "bark"]:
		var caster := MeshInstance3D.new()
		caster.mesh = _mesh(model, part, 1, fields)
		caster.material_override = paint if part == "leaves" else skin
		caster.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		tree.add_child(caster)
	return tree


## Surface of one level, the leaves with their baked path field.
func _mesh(model: String, part: String, level: int, fields := "path") -> ArrayMesh:
	var key := "%s|%s|%d|%s" % [model, part, level, fields]
	if _meshes.has(key):
		return _meshes[key]
	var arrays: Array = CrownField.surfaces_of("%s%s_LOD%d.glb" % [ASSETS, model, level])[part]
	var flags := 0
	if part == "leaves":
		var file := FileAccess.open("res://fields/%s.%s" % [model, fields], FileAccess.READ)
		for i in level + 1:
			var count := file.get_32()
			arrays[Mesh.ARRAY_CUSTOM0] = file.get_buffer(count * 4)
			var reach := file.get_buffer(count)
			if i == level:
				var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
				for v in count:
					colors[v].a = reach[v] / 255.0
				arrays[Mesh.ARRAY_COLOR] = colors
		flags = Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, flags)
	_meshes[key] = mesh
	return mesh
