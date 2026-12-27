## Pictures and film of the footprints on a small test ground: snow on the left, mud on the right,
## each with a walk of boots and a walk of large paws.
##
## Usage (needs a display, or xvfb-run):
##   godot --path . res://tools/godot/footprint_shots.tscn -- <out dir> stills [side] [span]
##   godot --path . --fixed-fps 24 res://tools/godot/footprint_shots.tscn -- <out dir> film
## `stills` also times the ground with and without prints. On a software renderer read only the
## counts it prints, not the times.
extends Node3D

const BOOTS := {
	"kind": FootprintField.Kind.BOOT,
	"size": Vector2(0.15, 0.33),
	"stride": 0.66,
	"side": 0.11,
	"depth": 0.10,
	"drag": 0.26
}
const PAWS := {
	"kind": FootprintField.Kind.PAW,
	"size": Vector2(0.40, 0.44),
	"stride": 0.86,
	"side": 0.26,
	"depth": 0.14
}
## A foot sinks less in mud, and does not scrape it.
const IN_MUD := 0.5
const TEXTURES := "res://assets/art/environments/terrain/terrain_%s_%s.png"
const HIGH_SUN := Vector3(-52.0, 35.0, 0.0)
const LOW_SUN := Vector3(-11.0, 65.0, 0.0)

var _field := FootprintField.new()
var _ground := ShaderMaterial.new()
var _sun := DirectionalLight3D.new()
var _sky := Environment.new()
var _camera := Camera3D.new()
var _out := ""


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	_out = args[0]
	DirAccess.make_dir_recursive_absolute(_out)
	if args.size() > 2:
		_field.side = int(args[2])
	if args.size() > 3:
		_field.span = float(args[3])
	_lay_ground()
	add_child(_sun)
	add_child(_camera)
	_camera.fov = 60.0
	add_child(_field)
	_field.dress(_ground)
	_field.lit_by(_sun)
	# The comfort screen opens on a first launch: it pauses the game and covers the view.
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "CanvasLayer", true, false):
		node.queue_free()
	get_tree().paused = false
	if args[1] == "film":
		await _film()
	else:
		await _stills()
	get_tree().quit()


static func height_at(x: float, z: float) -> float:
	return sin(x * 0.45 + 1.0) * cos(z * 0.38) * 0.18


func _lay_ground() -> void:
	_ground.shader = preload("res://tools/godot/footprint_ground.gdshader")
	for pair: Array in [["snow", "snow"], ["mud", "mud"]]:
		_ground.set_shader_parameter(pair[0], load(TEXTURES % [pair[1], "albedo"]))
		_ground.set_shader_parameter(pair[0] + "_bent", load(TEXTURES % [pair[1], "normal"]))
	# One metre between two vertices, like the terrain of the lands.
	var plane := PlaneMesh.new()
	plane.size = Vector2(40.0, 40.0)
	plane.subdivide_width = 39
	plane.subdivide_depth = 39
	var shape := SurfaceTool.new()
	var arrays := plane.get_mesh_arrays()
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	for i in points.size():
		points[i].y = height_at(points[i].x, points[i].z)
	arrays[Mesh.ARRAY_VERTEX] = points
	shape.create_from_arrays(arrays)
	shape.generate_normals()
	var ground := MeshInstance3D.new()
	ground.mesh = shape.commit()
	ground.material_override = _ground
	add_child(ground)
	_sky.background_mode = Environment.BG_COLOR
	_sky.background_color = Color("#A9C3D8")
	_sky.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_sky.ambient_light_color = Color("#A9BCD8")
	_sky.tonemap_mode = Environment.TONE_MAPPER_AGX
	var world := WorldEnvironment.new()
	world.environment = _sky
	add_child(world)


func _light(low: bool) -> void:
	_sun.rotation_degrees = LOW_SUN if low else HIGH_SUN
	_sun.light_color = Color("#FFD2A0") if low else Color("#FFF4E2")
	_sun.light_energy = 1.0 if low else 0.9
	_sky.ambient_light_energy = 0.30 if low else 0.40


## The whole walk at once: boots straight on, paws that come in from the side and cross them.
func _walk_all(middle: float, surface: FootprintField.Surface) -> void:
	_walk(BOOTS, Vector2(middle - 0.6, 4.0), Vector2(middle - 0.2, -7.0), surface)
	_walk(PAWS, Vector2(middle + 1.5, 4.0), Vector2(middle - 1.6, -7.0), surface)


func _walk(gait: Dictionary, from: Vector2, to: Vector2, surface: FootprintField.Surface) -> void:
	var way := (to - from).normalized()
	var count := int(from.distance_to(to) / float(gait["stride"]))
	for i in count:
		_step(gait, from + way * i * float(gait["stride"]), way, surface, i % 2 == 0)


func _step(
	gait: Dictionary, at: Vector2, way: Vector2, surface: FootprintField.Surface, left: bool
) -> void:
	var on_snow := surface == FootprintField.Surface.SNOW
	var depth := float(gait["depth"]) * (1.0 if on_snow else IN_MUD)
	var foot := at + way.orthogonal() * float(gait["side"]) * (1.0 if left else -1.0)
	var spot := Vector3(foot.x, height_at(foot.x, foot.y), foot.y)
	var ahead := Vector3(way.x, 0.0, way.y)
	var size: Vector2 = gait["size"]
	if on_snow and gait.has("drag"):
		var toes := spot + ahead * size.y * 0.35
		var reach := float(gait["stride"]) * float(gait["drag"])
		_field.furrow(toes, toes + ahead * reach, size.x * 0.4, depth * 0.35, surface)
	_field.stamp(spot, ahead, gait["kind"], size, depth, surface, left)


func _look(from: Vector3, to: Vector3) -> void:
	_camera.look_at_from_position(from, to)


func _stills() -> void:
	print("map: %.1f MB" % (FootprintField.bytes_of_map(_field.side) / 1048576.0))
	_light(false)
	for i in 6:  # the first frames come out black
		await RenderingServer.frame_post_draw
	for land: Array in [["snow", -4.0], ["mud", 4.0]]:
		var middle := float(land[1])
		_look(Vector3(middle, 2.1, 4.2), Vector3(middle, 0.0, -0.6))
		await _shoot(land[0] + "_untouched")
	_walk_all(-4.0, FootprintField.Surface.SNOW)
	_walk_all(4.0, FootprintField.Surface.MUD)
	for i in 12:
		await get_tree().process_frame
	_field.haste = 0.0
	for land: Array in [["snow", -4.0], ["mud", 4.0]]:
		var middle := float(land[1])
		for low: bool in [false, true]:
			_light(low)
			var tag: String = land[0] + ("_low" if low else "_high")
			_look(Vector3(middle, 2.1, 4.2), Vector3(middle, 0.0, -0.6))
			await _shoot(tag)
			_look(Vector3(middle - 0.1, 1.15, 2.1), Vector3(middle - 0.1, 0.0, 0.7))
			await _shoot(tag + "_near")
			_set_steps(0, 0)
			await _shoot(tag + "_near_flat")
			_set_steps(4, 0)
			await _shoot(tag + "_near_dug")
			_set_steps(4, 4)
			_look(Vector3(middle + 0.1, 1.5, 1.3), Vector3(middle + 0.1, 0.0, 0.9))
			await _shoot(tag + "_above")
	await _come_back()
	await _time()


func _set_steps(dig: int, shade: int) -> void:
	_ground.set_shader_parameter("footprint_dig_steps", dig)
	_ground.set_shader_parameter("footprint_shade_steps", shade)


## Goes away until the map holds other ground, comes back and compares the two pictures.
func _come_back() -> void:
	var pictures: Array[Image] = []
	for trip in 2:
		_look(Vector3(-4.0, 2.1, 4.2), Vector3(-4.0, 0.0, -0.6))
		for i in 4:
			await RenderingServer.frame_post_draw
		pictures.append(get_viewport().get_texture().get_image())
		if trip == 0:
			var before := _field.drawn_texels()
			for i in 60:
				_look(Vector3(-4.0, 2.1, 4.2 + i), Vector3(-4.0, 0.0, -0.6 + i))
				await get_tree().process_frame
			print("texels drawn along 60 m: %d" % (_field.drawn_texels() - before))
	var gap: Dictionary = pictures[0].compute_image_metrics(pictures[1], false)
	print("after coming back: largest difference %.1f of 255" % gap["max"])


## Milliseconds of the frame on the graphics card with and without prints, same view.
func _time() -> void:
	var port := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(port, true)
	_look(Vector3(-4.0, 2.1, 4.2), Vector3(-4.0, 0.0, -0.6))
	for on: bool in [false, true, false, true]:
		_ground.set_shader_parameter("with_prints", on)
		var sum := 0.0
		for i in 24:
			await RenderingServer.frame_post_draw
			if i >= 8:
				sum += RenderingServer.viewport_get_measured_render_time_gpu(port)
		print("prints %s: %.2f ms" % ["on" if on else "off", sum / 16.0])


func _shoot(tag: String) -> void:
	for i in 4:
		await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(_out.path_join(tag + ".png"))


## Boots cross the snow and paws the mud, then the clock runs and the tracks soften.
func _film() -> void:
	_light(true)
	var feet: Array[Dictionary] = []
	for walk: Array in [
		[BOOTS, Vector2(-1.7, 3.2), Vector2(-1.3, -4.0), FootprintField.Surface.SNOW, 26],
		[PAWS, Vector2(-3.3, 3.2), Vector2(-3.0, -4.0), FootprintField.Surface.SNOW, 34],
		[BOOTS, Vector2(3.0, 3.2), Vector2(3.3, -4.0), FootprintField.Surface.MUD, 26],
		[PAWS, Vector2(1.5, 3.2), Vector2(1.6, -4.0), FootprintField.Surface.MUD, 34]
	]:
		feet.append({"walk": walk, "pair": _puppets(walk[0]), "taken": -1})
	_look(Vector3(0.0, 2.7, 4.6), Vector3(0.0, 0.0, 0.0))
	for i in 6:
		await get_tree().process_frame
	var number := 0
	for frame in 240:
		for one in feet:
			_move_puppets(one, frame)
		if frame == 132:
			# The whole life of the prints in the last four seconds.
			_field.haste = _field.snow_life / 4.6
			_field.aging_tiles_per_frame = 16
		await RenderingServer.frame_post_draw
		var picture := get_viewport().get_texture().get_image()
		picture.convert(Image.FORMAT_RGB8)
		picture.save_jpg(_out.path_join("f%04d.jpg" % number), 0.93)
		number += 1
	print("texels drawn: %d" % _field.drawn_texels())


func _puppets(gait: Dictionary) -> Array[MeshInstance3D]:
	var out: Array[MeshInstance3D] = []
	var size: Vector2 = gait["size"]
	for i in 2:
		var foot := MeshInstance3D.new()
		var shape := CapsuleMesh.new()
		shape.radius = size.x * 0.42
		shape.height = size.y * 0.95
		foot.mesh = shape
		var paint := StandardMaterial3D.new()
		paint.albedo_color = Color("#5A4030") if gait == BOOTS else Color("#3E4650")
		foot.material_override = paint
		add_child(foot)
		out.append(foot)
	return out


## Each foot rests for half of its cycle and flies for the other half.
func _move_puppets(one: Dictionary, frame: int) -> void:
	var walk: Array = one["walk"]
	var gait: Dictionary = walk[0]
	var stride := float(gait["stride"])
	var way: Vector2 = (walk[2] - walk[1]).normalized()
	var count := int(walk[1].distance_to(walk[2]) / stride)
	var run := frame / (float(walk[4]) * 0.5)
	var landed := int(run)
	var pair: Array = one["pair"]
	for foot: MeshInstance3D in pair:
		foot.visible = landed < count
	if landed >= count:
		return
	for i in 2:
		var ours := landed if landed % 2 == i else landed - 1
		var fly := 0.0 if ours == landed else run - landed
		var at: Vector2 = walk[1] + way * stride * (ours + 2.0 * smoothstep(0.0, 1.0, fly))
		at += way.orthogonal() * float(gait["side"]) * (1.0 if i == 0 else -1.0)
		var up := sin(fly * PI) * 0.16 + float(gait["size"].x) * 0.18
		var foot: MeshInstance3D = pair[i]
		foot.position = Vector3(at.x, height_at(at.x, at.y) + up, at.y)
		foot.basis = Basis(Vector3.UP, atan2(-way.x, -way.y)) * Basis(Vector3.RIGHT, PI * 0.5)
	if landed != one["taken"]:
		one["taken"] = landed
		_step(gait, walk[1] + way * stride * landed, way, walk[3], landed % 2 == 0)
