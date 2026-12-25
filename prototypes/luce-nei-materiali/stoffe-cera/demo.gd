# PROTOTYPE - NOT FOR PRODUCTION
## Cloth, paper and wax, today's shaders against the light that goes through the matter: same
## models, camera, sun and exposure. Saves one image per shot and version, then quits.
##   godot --path . -- <output folder> [shot,shot] [before|after]
extends Node3D

const BEFORE := "res://shaders/before/%s.gdshader"
const AFTER := "res://shaders/%s.gdshader"
## Presets of Hollow Plains and Stillmere: sun, sky fill, exposure, background.
const LOW := {"sun": "#FFB878", "energy": 1.25, "sky": "#8078A4", "fill": 0.68, "exposure": 1.3, "back": "#D9B79A"}
const SIDE := {"sun": "#FFD38E", "energy": 1.25, "sky": "#8E90C0", "fill": 0.55, "exposure": 1.1, "back": "#B9C6D6"}
const NOON := {"sun": "#FFF0D0", "energy": 1.25, "sky": "#93A0C4", "fill": 0.5, "exposure": 0.9, "back": "#A9C6E2"}
const DUSK := {"sun": "#7C8AC8", "energy": 0.12, "sky": "#4A5088", "fill": 0.5, "exposure": 1.3, "back": "#3A4270"}
const NIGHT := {"sun": "#9DB8F5", "energy": 0.0, "sky": "#333F6E", "fill": 0.45, "exposure": 1.3, "back": "#141B38"}
## Sheets of the scenes: thickness of a layer and share of holes.
const CANVAS := Vector2(2.0, 0.012)
const SAIL := Vector2(1.4, 0.015)
const PAPER := Vector2(0.8, 0.0)

## Sheets draw on this layer too: a lamp inside a small lantern casts no shadow of its paper.
const SHEET_LAYER := 2

var _set: Node3D
var _new_look := false
var _environment := Environment.new()
var _camera := Camera3D.new()
var _sun := DirectionalLight3D.new()
var _shots := {
	"01_bucato_controluce": _wash_low,
	"02_bucato_vicino": _wash_close,
	"03_bucato_radente": _wash_side,
	"04_bucato_mezzogiorno": _wash_noon,
	"05_bucato_ombra": _wash_shade,
	"06_vela_controluce": _sail_low,
	"07_vela_notte": _sail_night,
	"08_tenda_lampada": _tent_lamp,
	"09_tenda_mezzogiorno": _tent_noon,
	"10_lanterne_crepuscolo": _lanterns,
	"11_lanterne_spente_sole": _lanterns_day,
	"12_candela_accesa": _candle_lit,
	"13_candela_spenta_sole": _candle_sun,
	"14_candela_buio": _candle_dark,
	"15_vela_sole_largo": _sail_wide_sun,
	"16_bucato_lontano": _wash_far.bind(0.0),
	"17_bucato_lontano_mezzo_pixel": _wash_far.bind(0.5),
}


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0] if args.size() > 0 else "user://"
	var only := args[1].split(",") if args.size() > 1 else PackedStringArray()
	_environment.background_mode = Environment.BG_COLOR
	_environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_environment.tonemap_white = 4.0
	var world := WorldEnvironment.new()
	world.environment = _environment
	add_child(world)
	add_child(_camera)
	_sun.shadow_enabled = true
	_sun.shadow_blur = 1.6
	_sun.shadow_normal_bias = 1.6
	_sun.directional_shadow_max_distance = 60.0
	add_child(_sun)
	# The wind is off so that both versions show the same folds.
	RenderingServer.global_shader_parameter_set(&"wind_field", Vector4(0.94, 0.33, 0.0, 0.0))
	for shot: String in _shots:
		if not only.is_empty() and not only.has(shot.left(2)):
			continue
		for look: String in ["prima", "dopo"]:
			if args.size() > 2 and args[2] != look:
				continue
			_new_look = look == "dopo"
			if _set != null:
				_set.free()
			_set = Node3D.new()
			add_child(_set)
			_sun.light_angular_distance = 0.0
			(_shots[shot] as Callable).call()
			for i in 4:
				await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s/%s_%s.png" % [out, shot, look])
	get_tree().quit()


# --- Shots ----------------------------------------------------------------------------------------


func _wash_low() -> void:
	_light(LOW, 15.0, -165.0)
	_look_from(Vector3(-0.2, 1.35, 4.6), Vector3(-0.1, 1.42, 0.0), 48.0)
	_washing()


func _wash_close() -> void:
	_light(LOW, 15.0, -165.0)
	_look_from(Vector3(-1.75, 1.45, 1.75), Vector3(-1.55, 1.45, 0.0), 48.0)
	_washing()


func _wash_side() -> void:
	_light(SIDE, 25.0, 98.0)
	_look_from(Vector3(-0.2, 1.35, 4.6), Vector3(-0.1, 1.42, 0.0), 48.0)
	_washing()


func _wash_noon() -> void:
	_light(NOON, 62.0, 25.0)
	_look_from(Vector3(-0.2, 1.35, 4.6), Vector3(-0.1, 1.42, 0.0), 48.0)
	_washing()


func _wash_shade() -> void:
	_light(LOW, 15.0, -165.0)
	_look_from(Vector3(-0.2, 1.35, 4.6), Vector3(-0.1, 1.42, 0.0), 48.0)
	_washing()
	_box(Vector3(14.0, 9.0, 0.3), Vector3(0.0, 4.5, -4.0), "#6E6A78")


## Seen from 16 m, moved by a share of a pixel: what changes between the two is shimmer.
func _wash_far(pixels: float) -> void:
	_light(LOW, 15.0, -165.0)
	var across := pixels * 2.0 * 16.0 * tan(deg_to_rad(20.0)) / 540.0
	_look_from(Vector3(across, 1.35, 16.0), Vector3(across, 1.42, 0.0), 40.0)
	_washing()


func _sail_low() -> void:
	_light(LOW, 15.0, -168.0)
	_sail_scene()


func _sail_wide_sun() -> void:
	_light(LOW, 15.0, -168.0)
	# Half a degree of sun: the shadow on the cloth softens with the distance of what casts it.
	_sun.light_angular_distance = 0.5
	_sail_scene()


func _sail_night() -> void:
	_light(NIGHT, 15.0, -168.0)
	_sail_scene()


func _tent_lamp() -> void:
	_light(DUSK, 30.0, 150.0)
	_look_from(Vector3(0.9, 1.3, 5.2), Vector3(0.0, 0.95, 0.0), 40.0)
	_tent(true)


func _tent_noon() -> void:
	_light(NOON, 62.0, 25.0)
	_look_from(Vector3(0.9, 1.3, 5.2), Vector3(0.0, 0.95, 0.0), 40.0)
	_tent(false)


func _lanterns() -> void:
	_light(DUSK, 30.0, 150.0)
	_look_from(Vector3(0.0, 1.6, 1.75), Vector3(0.0, 1.62, 0.0), 40.0)
	_lantern_row(true)


func _lanterns_day() -> void:
	_light(LOW, 20.0, -140.0)
	_look_from(Vector3(0.0, 1.6, 1.75), Vector3(0.0, 1.62, 0.0), 40.0)
	_lantern_row(false)


func _candle_lit() -> void:
	_light(NIGHT, 30.0, 40.0)
	_look_from(Vector3(0.0, 0.17, 0.52), Vector3(0.0, 0.098, 0.0), 32.0)
	_candle(true)


func _candle_sun() -> void:
	_light(SIDE, 25.0, 115.0)
	_look_from(Vector3(0.0, 0.17, 0.52), Vector3(0.0, 0.098, 0.0), 32.0)
	_candle(false)


func _candle_dark() -> void:
	_light(NIGHT, 30.0, 40.0)
	_look_from(Vector3(0.0, 0.17, 0.52), Vector3(0.0, 0.098, 0.0), 32.0)
	_candle(false)


# --- Sets -----------------------------------------------------------------------------------------


func _light(preset: Dictionary, elevation: float, azimuth: float) -> void:
	var high := deg_to_rad(elevation)
	var turn := deg_to_rad(azimuth)
	var to_light := Vector3(sin(turn) * cos(high), sin(high), cos(turn) * cos(high))
	_sun.basis = Basis.looking_at(-to_light, Vector3.UP)
	_sun.light_color = Color(String(preset["sun"]))
	_sun.light_energy = preset["energy"]
	_sun.visible = _sun.light_energy > 0.0
	RenderingServer.global_shader_parameter_set(
		&"sun_glint", Vector4(to_light.x, to_light.y, to_light.z, 1.0)
	)
	_environment.ambient_light_color = Color(String(preset["sky"]))
	_environment.ambient_light_energy = preset["fill"]
	_environment.tonemap_exposure = preset["exposure"]
	_environment.background_color = Color(String(preset["back"]))


func _look_from(from: Vector3, at: Vector3, view: float) -> void:
	_camera.fov = view
	_camera.near = 0.02
	_camera.look_at_from_position(from, at)


## The washing line of the village, as the game has it.
func _washing() -> void:
	_ground(12.0)
	var state := GLTFState.new()
	var document := GLTFDocument.new()
	# The textures of the wood and of the rope stay in the game: only the cloth is judged here.
	state.set_handle_binary_image_mode(GLTFState.HANDLE_BINARY_IMAGE_MODE_DISCARD_TEXTURES)
	document.append_from_file("res://tmp_assets/clothesline_6_layers.glb", state)
	var line := document.generate_scene(state) as Node3D
	line.position.y = 2.15
	_set.add_child(line)
	for part: MeshInstance3D in line.find_children("*", "MeshInstance3D", true, false):
		for i in part.mesh.get_surface_count():
			var source := part.mesh.surface_get_material(i)
			if source.resource_name == "M_HP_HouseCloth":
				part.set_surface_override_material(
					i, _paint(
						AFTER % "linen_light" if _new_look else BEFORE % "storybook_linen",
						{"thickness_map": _thickness()} if _new_look else {}
					)
				)
			else:
				part.set_surface_override_material(i, _plain("#8C6B4A"))
	for x: float in [-3.05, 3.05]:
		_box(Vector3(0.11, 2.4, 0.11), Vector3(x, 1.2, 0.0), "#6B4E38")
	# A fence behind the washing: its shadow has to be seen through the cloth.
	for x: float in [-2.55, -0.62, 1.5]:
		_box(Vector3(0.09, 1.75, 0.09), Vector3(x, 0.87, -1.1), "#5E4634")
	_box(Vector3(5.4, 0.08, 0.05), Vector3(0.0, 1.3, -1.1), "#5E4634")


func _sail_scene() -> void:
	_look_from(Vector3(0.5, 1.45, 5.4), Vector3(0.0, 1.55, 0.0), 42.0)
	_ground(14.0)
	var size := Vector2(3.6, 2.5)
	var shape := func(at: Vector2) -> Vector3:
		var u := at.x / size.x
		var v := at.y / size.y
		var belly := sin(u * PI) * sin(v * PI) * 0.38
		# Pulled between its corners, the cloth makes slack folds that fan out from the top.
		var fold := sin(at.x * 11.0 + at.y * 2.2) * 0.022 * v
		fold += sin((at.x - at.y) * 6.0 + 1.0) * 0.02 * sin(u * PI)
		return Vector3(at.x - size.x * 0.5, 2.85 - at.y + 0.07 * sin(u * PI) * v, belly + fold)
	var node := _sheet(size, Vector2i(90, 62), shape, not _new_look)
	if _new_look:
		node.material_override = _sheet_paint(SAIL, "#EFE3C8", "#C05A3C")
		(node.material_override as ShaderMaterial).set_shader_parameter("panel_width", 0.6)
		(node.material_override as ShaderMaterial).set_shader_parameter(
			"patch_at", Vector4(2.62, 1.75, 0.17, 0.14)
		)
	else:
		node.material_override = _paint(
			BEFORE % "storybook_cloth",
			{"albedo_texture": _striped(size, "#EFE3C8", "#C05A3C", 0.6), "albedo_color": Color.WHITE, "amplitude": 0.0}
		)
	for x: float in [-1.85, 1.85]:
		_box(Vector3(0.09, 3.0, 0.09), Vector3(x, 1.5, 0.0), "#6B4E38")
	_person(Vector3(-0.75, 0.0, -0.75), "#4E5A70")
	_box(Vector3(0.1, 3.4, 0.1), Vector3(1.0, 1.7, -2.6), "#5E4634")


func _tent(lit: bool) -> void:
	_ground(12.0)
	var half := Vector2(1.55, 1.35)
	var high := 1.95
	var slope := Vector2(half.y, high).length()
	var sheets: Array[MeshInstance3D] = []
	for side: float in [1.0, -1.0]:
		var wall := func(at: Vector2) -> Vector3:
			var t := at.y / slope
			var sag := sin(t * PI) * 0.07 * (0.75 + 0.25 * cos(at.x * TAU / 0.78))
			var x := (at.x - half.x) * side
			return Vector3(x, high * (1.0 - t) - sag * 0.6, side * (half.y * t - sag))
		sheets.append(_sheet(Vector2(half.x * 2.0, slope), Vector2i(64, 40), wall))
	for side: float in [1.0, -1.0]:
		var gable := func(at: Vector2) -> Vector3:
			var t := at.y / high
			var z := (at.x - half.y) * minf(t, 1.0)
			return Vector3(side * half.x, high * (1.0 - t), -side * z)
		sheets.append(_sheet(Vector2(half.y * 2.0, high), Vector2i(24, 24), gable))
	var lamp_at := Vector3(-0.12, 0.95, -0.42)
	for sheet in sheets:
		if _new_look:
			sheet.material_override = _sheet_paint(CANVAS, "#D9C49A", "#D9C49A")
			(sheet.material_override as ShaderMaterial).set_shader_parameter("yarn_depth", 0.45)
			(sheet.material_override as ShaderMaterial).set_shader_parameter("lamp_room_closed", 0.5)
			if lit:
				sheet.set_instance_shader_parameter("lamp_inside", _at(lamp_at, 0.95))
		else:
			sheet.material_override = _kit("#D9C49A")
	for x: float in [-1.55, 1.55]:
		_box(Vector3(0.07, 2.15, 0.07), Vector3(x, 1.07, 0.0), "#6B4E38")
	_person(Vector3(0.28, 0.0, 0.12), "#7A4A40", 0.76)
	_box(Vector3(0.05, 1.9, 0.05), Vector3(-0.95, 0.95, 0.1), "#6B4E38")
	if lit:
		_lamp(lamp_at, Color("#FFB267"), 1.5, 7.0, 0.05)


func _lantern_row(lit: bool) -> void:
	_ground(8.0)
	_box(Vector3(2.2, 0.05, 0.05), Vector3(0.0, 2.0, 0.0), "#4C382C")
	var kinds: Array[Array] = [
		[-0.52, 0.15, 0.30, "#F2E6C8"], [0.0, 0.19, 0.34, "#E0583C"], [0.52, 0.13, 0.40, "#E3B65A"]
	]
	for kind: Array in kinds:
		var wide: float = kind[1]
		var tall: float = kind[2]
		var middle := Vector3(kind[0], 1.62, 0.0)
		var round_ := TAU * wide
		var ribs := 0.034
		var body := func(at: Vector2) -> Vector3:
			var t := at.y / tall * 2.0 - 1.0
			# The paper sinks between two rings.
			var sink := 0.0045 * pow(sin(at.y / ribs * PI), 2.0)
			var r := wide * pow(1.0 - pow(absf(t), 2.6) * 0.72, 0.5) - sink
			var turn := at.x / wide
			return middle + Vector3(sin(turn) * r, -t * tall * 0.5, cos(turn) * r)
		var node := _sheet(Vector2(round_, tall), Vector2i(72, 72), body)
		var flame_at := middle - Vector3(0.0, tall * 0.12, 0.0)
		for y: float in [-0.5, 0.5]:
			_disc(middle + Vector3(0.0, y * tall, 0.0), wide * 0.56, 0.018, "#3A2A22")
		_box(Vector3(0.008, 0.38 - tall * 0.5, 0.008), middle + Vector3(0.0, 0.19 + tall * 0.25, 0.0), "#3A2A22")
		if _new_look:
			var paper := _sheet_paint(PAPER, kind[3], kind[3])
			paper.set_shader_parameter("panel_width", round_ / 8.0)
			paper.set_shader_parameter("panel_overlap", 0.009)
			paper.set_shader_parameter("hem_width", 0.012)
			paper.set_shader_parameter("rib_every", ribs)
			paper.set_shader_parameter("grain_tiles", 3.4)
			paper.set_shader_parameter("fibre_depth", 1.8)
			paper.set_shader_parameter("yarn_depth", 0.0)
			paper.set_shader_parameter("weave_depth", 0.0)
			paper.set_shader_parameter("own_layers_reach", 0.0)
			paper.set_shader_parameter("lamp_share", 0.16)
			paper.set_shader_parameter("lamp_room_closed", 0.85)
			node.material_override = paper
			if lit:
				node.set_instance_shader_parameter("lamp_inside", _at(flame_at, wide))
		else:
			var paint := _kit(kind[3])
			if lit:
				paint.set_shader_parameter("glow_atlas", _flat(Color.WHITE))
				paint.set_shader_parameter("glow_colour", Color(String(kind[3])))
				paint.set_shader_parameter("glow_energy", 1.0)
			node.material_override = paint
		if lit:
			_lamp(flame_at, Color("#FFB267"), 1.0, 5.0, 0.02, true)


func _candle(lit: bool) -> void:
	_box(Vector3(1.6, 0.04, 1.0), Vector3(0.0, -0.032, 0.0), "#7A5A42")
	_disc(Vector3(0.0, -0.006, 0.0), 0.062, 0.010, "#5B6478")
	_disc(Vector3(0.0, -0.001, 0.0), 0.040, 0.006, "#5B6478")
	_box(Vector3(0.05, 0.07, 0.035), Vector3(0.115, 0.022, 0.03), "#8C5B4A")
	var wax := MeshInstance3D.new()
	wax.mesh = _candle_mesh()
	wax.layers = SHEET_LAYER
	_set.add_child(wax)
	if _new_look:
		wax.material_override = _paint(AFTER % "wax_light", {})
		wax.set_instance_shader_parameter("burning", 1.0 if lit else 0.0)
	else:
		wax.material_override = _kit("#F6E7C2")
	_box(Vector3(0.0022, 0.014, 0.0022), Vector3(0.0, 0.156, 0.0), "#201814")
	if not lit:
		return
	var flame := MeshInstance3D.new()
	var drop := SphereMesh.new()
	drop.radius = 0.0062
	drop.height = 0.034
	flame.mesh = drop
	flame.position = Vector3(0.0, 0.178, 0.0)
	flame.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var fire := StandardMaterial3D.new()
	fire.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	fire.albedo_color = Color(4.2, 2.6, 1.0)
	flame.material_override = fire
	_set.add_child(flame)
	_lamp(Vector3(0.0, 0.180, 0.0), Color(1.0, 0.72, 0.4), 0.45, 3.0, 0.004, true)


# --- Pieces ---------------------------------------------------------------------------------------


func _at(place: Vector3, wide: float) -> Vector4:
	return Vector4(place.x, place.y, place.z, wide)


func _lamp(at: Vector3, colour: Color, energy: float, reach: float, size: float, through := false, shadow := true) -> OmniLight3D:
	var light := OmniLight3D.new()
	light.position = at
	light.light_color = colour
	light.light_energy = energy
	light.omni_range = reach
	light.light_size = size
	light.shadow_enabled = shadow
	light.shadow_bias = 0.02
	light.shadow_normal_bias = 1.0
	if through:
		# A paper lantern does not stop its own light, or the street under it would stay dark.
		light.shadow_caster_mask &= ~SHEET_LAYER
	_set.add_child(light)
	return light


func _paint(shader: String, values: Dictionary) -> ShaderMaterial:
	var made := ShaderMaterial.new()
	made.shader = load(shader)
	for key: String in values:
		made.set_shader_parameter(key, values[key])
	return made


## The building kit material of the game with a flat atlas of one colour.
func _kit(colour: String) -> ShaderMaterial:
	return _paint(
		BEFORE % "kit_surface",
		{
			"albedo_atlas": _flat(Color.WHITE),
			"orm_atlas": _flat(Color(1.0, 0.9, 0.0)),
			"glow_atlas": _flat(Color.BLACK),
			"tint": Color(colour),
			"grain_colour": 0.0,
			"grain_depth": 0.0,
		}
	)


func _sheet_paint(matter: Vector2, colour: String, second: String) -> ShaderMaterial:
	return _paint(
		AFTER % "sheet_light",
		{
			"layer_thickness": matter.x,
			"gap_share": matter.y,
			"paint": Color(colour),
			"paint_second": Color(second),
			"own_layers_reach": 0.05,
			"thickness_map": _thickness(),
		}
	)


func _flat(colour: Color) -> ImageTexture:
	var dot := Image.create(4, 4, false, Image.FORMAT_RGB8)
	dot.fill(colour)
	return ImageTexture.create_from_image(dot)


func _thickness() -> ImageTexture:
	var image := Image.load_from_file("res://shaders/thickness_map.png")
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)


## The painted sail of today: stripes, sewn hems and seams are only darker lines of the texture.
func _striped(size: Vector2, first: String, second: String, panel: float) -> ImageTexture:
	var image := Image.create(720, 500, false, Image.FORMAT_RGB8)
	for y in 500:
		for x in 720:
			var at := Vector2(x + 0.5, y + 0.5) / Vector2(720.0, 500.0) * size
			var colour := Color(second if int(at.x / panel) % 2 == 1 else first)
			var rim := minf(minf(at.x, size.x - at.x), minf(at.y, size.y - at.y))
			if absf(rim - 0.05) < 0.005 or fposmod(at.x, panel) < 0.008:
				colour = colour.darkened(0.25)
			image.set_pixel(x, y, colour)
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)


## A sheet drawn by `shape`, from metres along it to a place. Front face on the +Z side of a sheet
## whose U goes right and V goes down.
func _sheet(size: Vector2, cells: Vector2i, shape: Callable, whole := false) -> MeshInstance3D:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for j in cells.y + 1:
		for i in cells.x + 1:
			var at := Vector2(i, j) / Vector2(cells) * size
			var step := 0.004
			var across: Vector3 = shape.call(at + Vector2(step, 0.0)) - shape.call(at - Vector2(step, 0.0))
			var down: Vector3 = shape.call(at + Vector2(0.0, step)) - shape.call(at - Vector2(0.0, step))
			tool.set_normal(down.cross(across).normalized())
			tool.set_uv(at / size if whole else at)
			tool.set_uv2(size)
			tool.set_color(Color.WHITE)
			tool.add_vertex(shape.call(at))
	for j in cells.y:
		for i in cells.x:
			var a := j * (cells.x + 1) + i
			var b := a + cells.x + 1
			for index: int in [a, a + 1, b, a + 1, b + 1, b]:
				tool.add_index(index)
	var node := MeshInstance3D.new()
	node.mesh = tool.commit()
	node.layers = SHEET_LAYER
	_set.add_child(node)
	return node


## Turned candle with a raised rim round the pool and a few runs of wax.
func _candle_mesh() -> ArrayMesh:
	var profile: Array[Vector2] = [
		Vector2(0.0325, 0.0), Vector2(0.032, 0.02), Vector2(0.032, 0.05), Vector2(0.032, 0.08),
		Vector2(0.032, 0.105), Vector2(0.032, 0.125), Vector2(0.032, 0.14), Vector2(0.0318, 0.150),
		Vector2(0.0312, 0.1545), Vector2(0.0300, 0.1562), Vector2(0.0286, 0.1550),
		Vector2(0.0272, 0.1520), Vector2(0.0250, 0.1502), Vector2(0.0120, 0.1500), Vector2(0.0, 0.1500)
	]
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var around := 96
	for p in profile:
		for i in around + 1:
			var turn := TAU * i / around
			var run := pow(maxf(sin(turn * 3.0 + 0.6), 0.0), 10.0)
			run += 0.8 * pow(maxf(sin(turn * 5.0 + 2.0), 0.0), 16.0)
			var end := 0.075 + 0.045 * sin(turn * 2.0 + 1.0)
			var r := p.x + (0.0030 * run * smoothstep(end, end + 0.012, p.y) if p.x > 0.031 else 0.0)
			var lip := 0.0005 * sin(turn * 2.0 + 0.8) * smoothstep(0.147, 0.155, p.y)
			tool.set_smooth_group(0)
			tool.set_color(Color.WHITE)
			tool.set_uv(Vector2.ZERO)
			tool.add_vertex(Vector3(sin(turn) * r, p.y + lip, cos(turn) * r))
	for j in profile.size() - 1:
		for i in around:
			var a := j * (around + 1) + i
			var b := a + around + 1
			for index: int in [a, b, a + 1, a + 1, b, b + 1]:
				tool.add_index(index)
	tool.generate_normals()
	return tool.commit()


func _person(at: Vector3, coat: String, size := 1.0) -> void:
	var before := _set.get_child_count()
	var skin := "#C99B7C"
	_capsule(at + Vector3(-0.09, 0.42, 0.0), 0.075, 0.86, 3.0, "#3E3A44")
	_capsule(at + Vector3(0.10, 0.42, 0.0), 0.075, 0.86, -4.0, "#3E3A44")
	_capsule(at + Vector3(0.0, 1.10, 0.0), 0.17, 0.66, 0.0, coat)
	_capsule(at + Vector3(-0.27, 1.06, 0.0), 0.05, 0.62, -14.0, coat)
	_capsule(at + Vector3(0.30, 1.26, 0.0), 0.05, 0.56, 62.0, coat)
	_capsule(at + Vector3(0.0, 1.53, 0.0), 0.095, 0.23, 0.0, skin)
	_disc(at + Vector3(0.0, 1.60, 0.0), 0.20, 0.02, "#8A6E48")
	_disc(at + Vector3(0.0, 1.65, 0.0), 0.10, 0.09, "#8A6E48")
	for i in range(before, _set.get_child_count()):
		var part := _set.get_child(i) as Node3D
		part.position = at + (part.position - at) * size
		part.scale *= size


func _capsule(at: Vector3, radius: float, tall: float, lean: float, colour: String) -> void:
	var shape := CapsuleMesh.new()
	shape.radius = radius
	shape.height = tall
	_solid(shape, at, colour).rotation_degrees.z = lean


func _disc(at: Vector3, radius: float, tall: float, colour: String) -> void:
	var shape := CylinderMesh.new()
	shape.top_radius = radius
	shape.bottom_radius = radius
	shape.height = tall
	_solid(shape, at, colour)


func _box(size: Vector3, at: Vector3, colour: String) -> void:
	var shape := BoxMesh.new()
	shape.size = size
	_solid(shape, at, colour)


func _ground(wide: float, colour := "#7F8A58") -> void:
	_box(Vector3(wide * 2.0, 0.1, wide * 2.0), Vector3(0.0, -0.05, 0.0), colour)


func _solid(shape: Mesh, at: Vector3, colour: String) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = shape
	node.position = at
	node.material_override = _plain(colour)
	_set.add_child(node)
	return node


func _plain(colour: String) -> StandardMaterial3D:
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color(colour)
	paint.roughness = 0.95
	return paint
