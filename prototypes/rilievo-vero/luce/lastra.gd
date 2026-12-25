## PROTOTYPE - NOT FOR PRODUCTION
## The proofs of the relief light. Arguments after `--`:
##   axes     bare shadow, flat slab with horizon against real geometry with shadow map, sun and UV turning
##   sheet    before / after / real geometry, low sun, for each material given
##   dolly    slab from near to far, mean brightness in the log
##   turn     one slab, the sun going round
##   lamp     one slab under a point light; story: the three tones of the ground
##   same     our light() without relief against the engine
extends Node3D

const Banco := preload("res://comune/banco.gd")
const Maps := preload("res://luce/maps.gd")
const OUT := "res://uscita/luce/"

var _sun: DirectionalLight3D
var _camera: Camera3D
var _maps := {}
var _soft := 0.05


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	var words := OS.get_cmdline_user_args()
	_sun = Banco.light(self)
	_camera = Camera3D.new()
	_camera.near = 0.02
	_camera.far = 900.0
	add_child(_camera)
	var names := words.slice(1)
	if OS.has_environment("SOFT"):
		_soft = OS.get_environment("SOFT").to_float()
	match words[0] if words.size() > 0 else "sheet":
		"axes": await _axes(names)
		"sheet": await _sheet(names)
		"dolly": await _dolly(names)
		"turn": await _turn(names)
		"lamp": await _lamp(names)
		"story": await _story(names)
		"same": await _same(names)
	get_tree().quit()


func _map(material: String, kind: String) -> Texture2D:
	var key := material + kind
	if not _maps.has(key):
		_maps[key] = Maps.texture(material, kind)
	return _maps[key]


## A square slab of `side` metres; `dense` = real geometry.
func _slab(material: String, shader: String, side: float, dense: bool = false) -> MeshInstance3D:
	var data := Banco.measures(material)
	var plane := PlaneMesh.new()
	plane.size = Vector2(side, side)
	if dense:
		plane.subdivide_width = 1023
		plane.subdivide_depth = 1023
	var skin := ShaderMaterial.new()
	skin.shader = load("res://luce/lastra_%s.gdshader" % shader)
	for pair in [["col", "col"], ["nr", "nr"], ["height_map", "h"], ["or0", "or0"], ["or1", "or1"]]:
		skin.set_shader_parameter(pair[0], _map(material, pair[1]))
	skin.set_shader_parameter("repeat_uv", Vector2.ONE * side / float(data["tile_m"]))
	skin.set_shader_parameter("near_softness", _soft)
	skin.set_shader_parameter("rise", float(data["depth_m"]) if dense else 0.0)
	var slab := MeshInstance3D.new()
	slab.mesh = plane
	slab.material_override = skin
	slab.extra_cull_margin = 1.0
	add_child(slab)
	return slab


func _grab() -> Image:
	for i in 3:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var image := get_viewport().get_texture().get_image()
	image.convert(Image.FORMAT_RGB8)
	return image


func _plain_light() -> void:
	_sun.light_color = Color.WHITE
	_sun.light_energy = 1.0
	var world: WorldEnvironment = find_children("*", "WorldEnvironment", true, false)[0]
	world.environment.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color.BLACK
	world.environment.ambient_light_energy = 0.0


## The decisive proof of the axes. Pictures and a list for luce/assi.py, which correlates them.
func _axes(names: PackedStringArray) -> void:
	var material: String = names[0]
	_plain_light()
	var side := float(Banco.measures(material)["tile_m"])
	# The slab is larger than the picture, so its edge never casts or misses a shadow.
	var rig := Node3D.new()
	add_child(rig)
	var flat := _slab(material, "shadow", side * 1.5)
	var real := _slab(material, "shadow", side * 1.5, true)
	flat.reparent(rig)
	real.reparent(rig)
	# A far, narrow lens: with an orthogonal camera Godot smears the shadow of the sun.
	_camera.position = Vector3(0, 20, 0)
	_camera.rotation_degrees = Vector3(-90, 0, 0)
	_camera.fov = rad_to_deg(2.0 * atan(side * 0.35 / 20.0))
	_camera.reparent(rig)
	_sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	_sun.directional_shadow_max_distance = 30.0
	_sun.shadow_bias = 0.02
	_sun.shadow_normal_bias = 0.5
	_sun.shadow_blur = 0.3
	RenderingServer.directional_shadow_atlas_set_size(8192, false)
	RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_HARD)
	var cases := [
		[0.0, 0.0, 1.0, 0.0], [70.0, 0.0, 1.0, 0.0], [160.0, 0.0, 1.0, 0.0], [250.0, 0.0, 1.0, 0.0],
		[20.0, 35.0, 1.0, 0.0], [110.0, 200.0, 1.0, 0.0], [200.0, 35.0, -1.0, 0.0], [290.0, 100.0, -1.0, 90.0],
	]
	for i in cases.size():
		var c: Array = cases[i]
		rig.rotation_degrees = Vector3(c[3], 0, 0) # 90: the slab is a wall
		# Sun direction in the frame of the slab, 25 degrees high.
		var a := deg_to_rad(c[0])
		var towards := Vector3(cos(a) * cos(deg_to_rad(25)), sin(deg_to_rad(25)), sin(a) * cos(deg_to_rad(25)))
		towards = rig.global_basis * towards
		_sun.global_basis = Basis.looking_at(-towards, Vector3.UP if absf(towards.y) < 0.9 else Vector3.RIGHT)
		for slab: MeshInstance3D in [flat, real]:
			slab.material_override.set_shader_parameter("turn", deg_to_rad(c[1]))
			slab.material_override.set_shader_parameter("mirror", c[2])
		for signs: Vector2 in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]:
			flat.visible = true
			real.visible = false
			flat.material_override.set_shader_parameter("frame_sign", signs)
			(await _grab()).save_png(OUT + "assi_%d_%+d%+d.png" % [i, int(signs.x), int(signs.y)])
		flat.visible = false
		real.visible = true
		(await _grab()).save_png(OUT + "assi_%d_vero.png" % i)
	flat.visible = true
	real.visible = false
	rig.rotation = Vector3.ZERO
	flat.material_override.set_shader_parameter("turn", 0.0)
	flat.material_override.set_shader_parameter("mirror", 1.0)
	flat.material_override.set_shader_parameter("view_frame", 1.0)
	print("frame against TANGENT, -BINORMAL (1 1 = same): ", (await _grab()).get_pixel(600, 300))


func _pose(side: float, turn: float = 0.0) -> void:
	_camera.fov = 34.0
	_camera.position = Vector3(0, side * 0.62, side * 0.95).rotated(Vector3.UP, turn)
	_camera.look_at(Vector3(0, 0, side * 0.03))


func _sheet(names: PackedStringArray) -> void:
	_sun.directional_shadow_max_distance = 12.0
	_sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	for material in names:
		var side := float(Banco.measures(material)["tile_m"])
		_pose(side)
		for step in [["prima", "engine", false], ["dopo", "pbr", false], ["vero", "pbr", true]]:
			var slab := _slab(material, step[1], side * 2.0, step[2])
			(await _grab()).save_png(OUT + "lastra_%s_%s.png" % [material, step[0]])
			slab.free()


func _turn(names: PackedStringArray) -> void:
	var side := float(Banco.measures(names[0])["tile_m"])
	var slab := _slab(names[0], "pbr", side * 2.0)
	slab.material_override.set_shader_parameter("turn", 0.4)
	_pose(side)
	for i in 6:
		_sun.rotation_degrees = Vector3(-22, i * 60, 0)
		(await _grab()).save_png(OUT + "giro_%d.png" % i)


func _story(names: PackedStringArray) -> void:
	for material in names:
		var side := float(Banco.measures(material)["tile_m"])
		_pose(side)
		var slab := _slab(material, "storybook", side * 2.0)
		slab.material_override.set_shader_parameter("near_softness", 0.06)
		for on in [0.0, 1.0]:
			slab.material_override.set_shader_parameter("use_relief", on)
			(await _grab()).save_png(OUT + "toni_%s_%d.png" % [material, int(on)])
		slab.free()


func _lamp(names: PackedStringArray) -> void:
	var side := float(Banco.measures(names[0])["tile_m"])
	_sun.visible = false
	var lamp := OmniLight3D.new()
	lamp.light_color = Color("#FFB060")
	lamp.light_energy = 1.5
	lamp.omni_range = side * 1.4
	lamp.position = Vector3(-side * 0.1, side * 0.13, 0)
	add_child(lamp)
	var slab := _slab(names[0], "pbr", side * 2.0)
	_pose(side)
	for on in [0.0, 1.0]:
		slab.material_override.set_shader_parameter("use_relief", on)
		(await _grab()).save_png(OUT + "lampada_%d.png" % int(on))


func _dolly(names: PackedStringArray) -> void:
	for material in names:
		var tile := float(Banco.measures(material)["tile_m"])
		_plain_light()
		_sun.shadow_enabled = false
		_sun.light_energy = 2.0
		_camera.projection = Camera3D.PROJECTION_ORTHOGONAL
		_camera.position = Vector3(0, 5, 0)
		_camera.rotation_degrees = Vector3(-90, 0, 0)
		var slab := _slab(material, "pbr", tile * 600.0)
		slab.material_override.set_shader_parameter("turn", 0.0)
		for height in [-15.0, -30.0]:
			_sun.rotation_degrees = Vector3(height, 40, 0)
			for soft in [1.0, 0.0, -1.0]: # corrected, mip as it is, no relief
				slab.material_override.set_shader_parameter("mip_softness", maxf(soft, 0.0))
				slab.material_override.set_shader_parameter("use_relief", 0.0 if soft < 0.0 else 1.0)
				var line := ""
				for tiles in [1.0, 2.0, 4.0, 8.0, 16.0, 32.0, 64.0, 128.0]:
					_camera.size = tile * tiles
					line += " %.4f" % _mean(await _grab())
				print("%s sun %d softness %d:%s" % [material, -int(height), int(soft), line])
		slab.free()


## Mean linear brightness of the central square (the height of the picture is a whole number of tiles).
func _mean(image: Image) -> float:
	var n := image.get_height()
	var left := (image.get_width() - n) / 2
	var total := 0.0
	for y in range(0, n, 2):
		for x in range(0, n, 2):
			total += image.get_pixel(left + x, y).srgb_to_linear().get_luminance()
	return total / (n * n / 4.0)


func _same(names: PackedStringArray) -> void:
	var side := float(Banco.measures(names[0])["tile_m"])
	_pose(side)
	var pictures: Array[Image] = []
	for shader in ["engine", "pbr"]:
		var slab := _slab(names[0], shader, side * 2.0)
		slab.material_override.set_shader_parameter("use_relief", 0.0)
		pictures.append(await _grab())
		slab.free()
	var worst := 0
	var total := 0.0
	var a := pictures[0].get_data()
	var b := pictures[1].get_data()
	for i in a.size():
		worst = maxi(worst, absi(a[i] - b[i]))
		total += absi(a[i] - b[i])
	print("engine against light_pbr without relief: mean %.3f, worst %d (of 255)" % [total / a.size(), worst])
