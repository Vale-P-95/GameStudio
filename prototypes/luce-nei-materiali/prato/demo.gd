# PROTOTYPE - NOT FOR PRODUCTION
## The meadow of the Hollow Plains with the grass shader of today and with light that travels
## through the grass. Usage: godot --path . res://demo.tscn -- <folder> <view>:<look>[:<clock>] ...
##   view back, side, noon, front, knee, shade, night, gust   look today, meadow, meadow+ground
##   clock: second of the wind (default 0); `a-b/n` films n frames from a to b
extends Node3D

## [angle of the sun from the view (0 = ahead) and height], light, energy, ambient, energy,
## exposure, sky top, horizon, curve, fog. Hours 17.6, 14.8, 12.5, 0 of the Hollow Plains.
const HOURS := {
	"dusk": ["#FF9440", 1.35, "#B08C8A", 0.72, 1.35, "#56639E", "#FF9748", 0.7, "#E9B883", 0.0009],
	"day": ["#FFCE88", 2.45, "#99A6C4", 0.66, 1.1, "#2F7CCB", "#CFE0EA", 0.3, "#A6A4BE", 0.0004],
	"noon": ["#FFDDA4", 2.2, "#99A6C4", 0.66, 0.9, "#2F7CCB", "#CFE0EA", 0.3, "#A3B4CC", 0.0003],
	"night": ["#9DB8F5", 0.42, "#333F6E", 0.45, 0.8, "#0F1734", "#2E3F6C", 0.7, "#2E3858", 0.0014],
}
## View: hour, sun, eye height (m), tilt of the view (degrees), field of view.
const VIEWS := {
	"back": ["dusk", Vector2(14, 12), 1.7, -9.0, 60.0],
	"side": ["day", Vector2(-90, 25), 1.7, -11.0, 60.0],
	"noon": ["noon", Vector2(180, 62), 1.7, -11.0, 60.0],
	"front": ["dusk", Vector2(180, 12), 1.7, -9.0, 60.0],
	"knee": ["dusk", Vector2(14, 12), 0.55, 0.0, 50.0],
	"kneeside": ["dusk", Vector2(75, 14), 0.6, -4.0, 45.0],
	"shade": ["dusk", Vector2(14, 12), 1.7, -9.0, 60.0],
	"night": ["night", Vector2(14, 35), 1.7, -9.0, 60.0],
	"gust_away": ["dusk", Vector2(-60, 12), 6.0, -14.0, 60.0],
	"gust": ["dusk", Vector2(-60, 12), 6.0, -14.0, 60.0],
}

## A place of the land with tall grass on one hand and short on the other.
const SPOT := Vector2(0, 122)

var _stage: Node3D


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 2:
		args = PackedStringArray(["", "back:meadow+ground"])
	get_viewport().msaa_3d = Viewport.MSAA_4X
	RenderingServer.directional_shadow_atlas_set_size(2048, true)
	for shot in args.slice(1):
		await _shoot(args[0], shot)
	if args[0] != "":
		get_tree().quit()


func _shoot(folder: String, shot: String) -> void:
	var parts := shot.split(":")
	var view: Array = VIEWS[parts[0]]
	if _stage != null:
		_stage.free()
	_stage = Node3D.new()
	add_child(_stage)
	var to_light := _light(HOURS[view[0]], view[1])
	var camera := Camera3D.new()
	camera.fov = view[4]
	_stage.add_child(camera)
	camera.position = Vector3(SPOT.x, height_at(SPOT.x, SPOT.y) + float(view[2]), SPOT.y)
	camera.rotation_degrees.x = view[3]
	camera.current = true
	_meadow(parts[1], camera.position)
	if parts[0] == "shade":
		_wall(to_light)
	var clocks: Array[float] = [float(parts[2]) if parts.size() > 2 else 0.0]
	if parts.size() > 2 and parts[2].contains("/"):
		var span := parts[2].split("/")
		var ends := span[0].split("-")
		clocks.clear()
		for i in int(span[1]):
			clocks.append(lerpf(float(ends[0]), float(ends[1]), i / float(int(span[1]) - 1)))
	# The gust runs toward the sun in `gust`, away from it in `gust_away`.
	var wind := Vector2(0.94, 0.33)
	if parts[0].begins_with("gust"):
		wind = Vector2(to_light.x, to_light.z).normalized() * (-1.0 if parts[0] == "gust_away" else 1.0)
	RenderingServer.global_shader_parameter_set(&"wind_field", Vector4(wind.x, wind.y, 1.0, 0.35))
	if folder == "":
		return
	for i in clocks.size():
		RenderingServer.global_shader_parameter_set(&"demo_clock", clocks[i])
		for wait in (3 if i == 0 else 1):
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var name := "%s/%s_%s%s.png" % [
			folder, parts[0], parts[1].replace("+", "_"), "_%02d" % i if clocks.size() > 1 else ""
		]
		get_viewport().get_texture().get_image().save_png(name)
		print("saved %s" % name)


## Low swells of ground, a metre high.
static func height_at(x: float, z: float) -> float:
	return 0.55 * sin(x * 0.045 + 0.6) + 0.55 * sin(z * 0.06 + 1.1) + 0.25 * sin((x + z) * 0.11)


func _light(hour: Array, angles: Vector2) -> Vector3:
	var turn := deg_to_rad(angles.x)
	var up := deg_to_rad(angles.y)
	var to_light := Vector3(sin(turn) * cos(up), sin(up), -cos(turn) * cos(up))
	var sun := DirectionalLight3D.new()
	sun.light_color = Color(hour[0])
	sun.light_energy = hour[1]
	sun.shadow_enabled = true
	sun.shadow_blur = 2.4
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = 120.0
	_stage.add_child(sun)
	sun.basis = Basis.looking_at(-to_light, Vector3.UP)
	RenderingServer.global_shader_parameter_set(
		&"sun_glint", Vector4(to_light.x, to_light.y, to_light.z, 0.5)
	)
	var paint := ShaderMaterial.new()
	paint.shader = load("res://sky.gdshader")
	paint.set_shader_parameter("top", Color(hour[5]))
	paint.set_shader_parameter("horizon", Color(hour[6]))
	paint.set_shader_parameter("curve", hour[7])
	var env := Environment.new()
	env.sky = Sky.new()
	env.sky.sky_material = paint
	env.background_mode = Environment.BG_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(hour[2])
	env.ambient_light_energy = hour[3]
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_white = 4.0
	env.tonemap_exposure = hour[4]
	env.fog_enabled = true
	env.fog_light_color = Color(hour[8])
	env.fog_density = float(hour[9]) * 2.0
	env.fog_sky_affect = 0.0
	var holder := WorldEnvironment.new()
	holder.environment = env
	_stage.add_child(holder)
	return to_light


func _meadow(look: String, eye: Vector3) -> void:
	var data: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string("res://hollow_plains_grass.json")
	)
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var side := 121
	for i in side * side:
		var x := (i % side - side / 2) * 5.0
		var z := (i / side - side / 2) * 5.0
		tool.set_normal(Vector3(height_at(x - 1, z) - height_at(x + 1, z), 2, height_at(x, z - 1) - height_at(x, z + 1)).normalized())
		tool.add_vertex(Vector3(x, height_at(x, z), z))
	for i in side * side:
		if i % side < side - 1 and i / side < side - 1:
			for corner: int in [i, i + 1, i + side, i + 1, i + side + 1, i + side]:
				tool.add_index(corner)
	var ground := MeshInstance3D.new()
	ground.mesh = tool.commit()
	var soil := ShaderMaterial.new()
	soil.shader = load("res://ground.gdshader")
	soil.set_shader_parameter("under_grass", 1.0 if look.ends_with("+ground") else 0.0)
	GroundPatches.apply(soil, data["patches"])
	ground.material_override = soil
	_stage.add_child(ground)
	GrassRing.shader = load(
		"res://grass_today.gdshader" if look == "today" else "res://meadow_grass.gdshader"
	)
	for spec: Dictionary in data["grass_rings"]:
		var ring := GrassRing.new()
		_stage.add_child(ring)
		ring.setup(spec, data["patches"], height_at, func(_x: float, _z: float) -> float: return 1.0)
		ring.follow(eye)
		ring.finish()


## Only its shadow: the picture stays the same as without the wall.
func _wall(to_light: Vector3) -> void:
	var wall := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(400, 60, 0.6)
	wall.mesh = box
	wall.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	_stage.add_child(wall)
	var flat := Vector3(to_light.x, 0, to_light.z).normalized()
	var here := Vector3(SPOT.x, 15.0, SPOT.y)
	wall.look_at_from_position(here + flat * 70.0, here)
