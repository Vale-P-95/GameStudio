# PROTOTYPE - NOT FOR PRODUCTION
## Round two of the cloth, paper and wax, on models of the game: today's materials against the new
## light, same camera, sun and exposure. Saves one image per shot and version, then quits.
##   godot --path . res://demo2.tscn -- <output folder> [shot,shot] [prima|dopo]
extends "res://demo.gd"

const KIT := "res://tmp_assets/env/%s.glb"
const GRAIN := "res://tmp_assets/env/grain/%s"
const NEW := "res://shaders/giro2/%s.gdshader"
const EVENING := {"sun": "#7C8AC8", "energy": 0.10, "sky": "#4A5088", "fill": 0.42, "exposure": 1.3, "back": "#2C3460"}
const LANTERN_AT := Vector3(0.34, 1.817, 0.0)
const SHEET_LAYER_ONLY := 2

var _images := {}
var _kits := {}


func _init() -> void:
	_shots = {
		"01_bucato_controluce": _wash_low,
		"02_bucato_vicino": _wash_close,
		"03_bucato_radente": _wash_side,
		"04_bucato_mezzogiorno": _wash_noon,
		"05_bucato_ombra": _wash_shade,
		"20_tenda_pianura": _canopy.bind(LOW, 13.0, -160.0, Vector3(1.6, 1.5, 6.6), Vector3(0.1, 1.45, 0.0), 40.0),
		"21_tenda_pianura_sotto":
		_canopy.bind(LOW, 24.0, -165.0, Vector3(-0.5, 1.25, 2.6), Vector3(-0.1, 1.95, -0.6), 52.0),
		"22_tenda_pianura_mezzogiorno":
		_canopy.bind(NOON, 62.0, 25.0, Vector3(1.6, 1.5, 6.6), Vector3(0.1, 1.45, 0.0), 40.0),
		"23_tenda_pianura_radente":
		_canopy.bind(SIDE, 25.0, 98.0, Vector3(1.6, 1.5, 6.6), Vector3(0.1, 1.45, 0.0), 40.0),
		"24_tenda_floe_sera": _floe_tent.bind(Vector3(3.4, 1.5, 6.2), Vector3(0.0, 0.85, 0.0), 36.0, true),
		"25_tenda_floe_vicina": _floe_tent.bind(Vector3(1.9, 1.2, 2.7), Vector3(0.25, 0.85, 0.0), 42.0, true),
		"26_tenda_floe_mezzogiorno": _floe_tent.bind(Vector3(3.4, 1.5, 6.2), Vector3(0.0, 0.85, 0.0), 36.0, false),
		"30_vela": _wagon_sail.bind(LOW, 15.0, -60.0, Vector3(6.6, 1.9, 1.3), Vector3(0.0, 2.45, 0.0), 40.0),
		"31_vela_vicina": _wagon_sail.bind(LOW, 15.0, -60.0, Vector3(3.0, 1.9, 1.1), Vector3(0.1, 2.5, -0.25), 48.0),
		"32_vela_mezzogiorno":
		_wagon_sail.bind(NOON, 62.0, 60.0, Vector3(6.6, 1.9, 1.3), Vector3(0.0, 2.45, 0.0), 40.0),
		"33_vela_ombra": _wagon_sail.bind(NIGHT, 15.0, -60.0, Vector3(6.6, 1.9, 1.3), Vector3(0.0, 2.45, 0.0), 40.0),
		"35_stendardi": _banners.bind(LOW, 15.0, -165.0),
		"36_stendardi_mezzogiorno": _banners.bind(NOON, 62.0, 25.0),
		"40_lanterna": _paper_lantern.bind(Vector3(0.9, 1.55, 4.2), Vector3(0.05, 1.42, 0.0), 40.0, true),
		"41_lanterna_vicina": _paper_lantern.bind(Vector3(0.75, 1.62, 1.35), Vector3(0.33, 1.80, 0.0), 36.0, true),
		"42_lanterna_spenta": _paper_lantern.bind(Vector3(0.75, 1.62, 1.35), Vector3(0.33, 1.80, 0.0), 36.0, false),
		"43_lanterne_multimesh": _lantern_copies,
		"50_candela": _kit_candle.bind(NIGHT, true),
		"51_candela_sole": _kit_candle.bind(SIDE, false),
		"52_candela_buio": _kit_candle.bind(NIGHT, false),
	}


# --- Shots on the models of the game --------------------------------------------------------------


## The washing of round one, with the new linen.
func _washing() -> void:
	super()
	if not _new_look:
		return
	for part: MeshInstance3D in _set.find_children("*", "MeshInstance3D", true, false):
		for i in part.get_surface_override_material_count():
			var paint := part.get_surface_override_material(i) as ShaderMaterial
			if paint != null:
				part.set_surface_override_material(
					i, _paint(NEW % "linen", {"thickness_map": _thickness(), "front_gain": 1.2, "small_folds": 0.45})
				)


func _canopy(day: Dictionary, high: float, turn: float, from: Vector3, at: Vector3, view: float) -> void:
	_light(day, high, turn)
	_look_from(from, at, view)
	_ground(14.0)
	_model("hollow_plains/cloth_tent/cloth_tent", {"layer_thickness": 1.8, "loose_light": 0.05})


func _floe_tent(from: Vector3, at: Vector3, view: float, lit: bool) -> void:
	if lit:
		_light(EVENING, 30.0, 150.0)
	else:
		_light(NOON, 62.0, 25.0)
	_look_from(from, at, view)
	_ground(14.0, "#8E98A8")
	var lamp_at := Vector3(0.18, 0.62, 0.12)
	var cloth := {
		"layer_thickness": 1.6,
		"loose_light": 0.05,
		"room_closed": 0.6,
		"lamp_share": 0.6,
		"paint_gain": Vector3.ONE * 0.9
	}
	var tent := _model("floe/floe_small_tent/floe_small_tent", cloth)
	if not lit:
		return
	# The lamp of the camps of Floe, and someone inside.
	_person(Vector3(-0.42, -0.05, 0.05), "#7A4A40", 0.62)
	# The lamps of the villages cast no shadow today (VillageLights).
	_lamp(lamp_at, Color("#FF9A48"), 2.2, 8.0, 0.04, false, _new_look)
	if _new_look:
		_enclose(tent, lamp_at, 0.75)
		# What goes through the cloth falls on the snow around. The cloth stops the lamp above, so
		# this one only has the light that crossed: no shadow, and it skips the cloth itself.
		var spill := _lamp_through(lamp_at + Vector3(0.0, 0.25, 0.0), Color("#FF9A48"), 2.2, 8.0, "#C9B893", 1.6, 0.6)
		spill.light_cull_mask &= ~SHEET_LAYER_ONLY


func _wagon_sail(day: Dictionary, high: float, turn: float, from: Vector3, at: Vector3, view: float) -> void:
	_light(day, high, turn)
	_look_from(from, at, view)
	_ground(16.0)
	_model(
		"hollow_plains/field_wind_wagon/field_wind_wagon_part_sail",
		{"layer_thickness": 1.6, "own_reach": 0.08, "paint_gain": Vector3(1.05, 1.5, 2.8) * 0.86}
	)
	_box(Vector3(0.14, 4.1, 0.14), Vector3(-0.12, 2.05, 0.0), "#5E4634")
	_box(Vector3(2.0, 0.35, 3.0), Vector3(-0.9, 0.75, 0.0), "#6B4E38")
	_person(Vector3(-0.75, 0.9, -0.75), "#4E5A70", 0.95)


func _banners(day: Dictionary, high: float, turn: float) -> void:
	_light(day, high, turn)
	_look_from(Vector3(0.5, 1.7, 5.2), Vector3(0.0, 2.3, 0.0), 44.0)
	_ground(14.0)
	_model(
		"eight_vales/mountain_banners/mountain_banners",
		{"layer_thickness": 1.4, "loose_light": 0.02, "paint_gain": Vector3.ONE * 0.92}
	)


func _paper_lantern(from: Vector3, at: Vector3, view: float, lit: bool) -> void:
	if lit:
		_light(EVENING, 30.0, 150.0)
	else:
		_light(LOW, 20.0, -140.0)
	_look_from(from, at, view)
	_ground(12.0)
	_box(Vector3(5.0, 3.4, 0.2), Vector3(0.0, 1.7, -1.9), "#B7A48C")
	var paper := {
		"layer_thickness": 0.9,
		"loose_light": 0.10,
		"gap_share": 0.0,
		"hem_layers": 0.0,
		"rib_every": 0.045,
		"rib_first": 0.0,
		"rib_radius": 0.0032,
		"rib_sink": 0.0025,
		"fibre_depth": 0.9,
		"yarn_depth": 0.0,
		"grain_tiles": 3.0,
		"room_closed": 0.5,
		"lamp_share": 0.45,
		"forward_share": 0.65,
		"paint_gain": Vector3.ONE * 0.75
	}
	var post := _model("eight_vales/mountain_lantern_pole/mountain_lantern_pole", paper)
	for part: MeshInstance3D in post.find_children("*", "MeshInstance3D", true, false):
		for i in part.mesh.get_surface_count():
			var paint := part.get_surface_override_material(i) as ShaderMaterial
			if not lit and paint != null and paint.shader.resource_path.contains("kit_surface"):
				paint = paint.duplicate()
				paint.set_shader_parameter("glow_energy", 0.0)
				part.set_surface_override_material(i, paint)
	if not lit:
		return
	# The candle stands low, as in a real lantern.
	var flame_at := LANTERN_AT - Vector3(0.0, 0.09, 0.0)
	var warm := Color("#FFB060")
	if not _new_look:
		_lamp(LANTERN_AT, warm, 1.5, 7.5, 0.02, true, false)
		return
	_enclose(post, flame_at, 0.30)
	# The game's lamp lights paper and place; the paper keeps some light and tints the rest.
	_lamp(flame_at, warm, 1.5, 7.5, 0.02, true, false).light_cull_mask = SHEET_LAYER_ONLY
	var spill := _lamp_through(flame_at, warm, 1.5, 7.5, "#D8C69B", 0.9, 0.6)
	spill.light_cull_mask &= ~SHEET_LAYER_ONLY
	# Through the ring above and below nothing stops it: two cones of plain flame light.
	for way: float in [-1.0, 1.0]:
		var cone := SpotLight3D.new()
		cone.position = flame_at
		cone.rotation_degrees.x = 90.0 * way
		cone.light_color = warm
		cone.light_energy = 1.5
		cone.spot_range = 7.5
		cone.spot_angle = rad_to_deg(atan(0.125 / (0.2656 + 0.09 * way)))
		cone.spot_angle_attenuation = 0.6
		cone.light_cull_mask &= ~SHEET_LAYER_ONLY
		_set.add_child(cone)


## Copies in one MultiMesh, turned, leaning and of three sizes: each must show its own lamp in its
## own place, though they share one instance uniform.
func _lantern_copies() -> void:
	_paper_lantern(Vector3(0.0, 1.5, 4.6), Vector3(0.0, 1.5, 0.0), 36.0, true)
	if not _new_look:
		return
	var sheet: MeshInstance3D
	for part: MeshInstance3D in _set.find_children("*", "MeshInstance3D", true, false):
		if part.layers == SHEET_LAYER:
			sheet = part
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = sheet.mesh
	many.instance_count = 3
	var flame_at := LANTERN_AT - Vector3(0.0, 0.09, 0.0)
	for i in 3:
		var turn := Basis(Vector3.FORWARD, 0.5 * (i - 1)) * Basis(Vector3.UP, i * 2.0)
		turn = turn.scaled(Vector3.ONE * (0.6 + 0.4 * i))
		var place := Transform3D(turn, Vector3(-0.9 + i * 0.9, 1.5, 0.4) - turn * LANTERN_AT)
		many.set_instance_transform(i, place)
		_lamp(place * flame_at, Color("#FFB060"), 1.5, 7.5, 0.02, true, false).light_cull_mask = SHEET_LAYER_ONLY
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.layers = SHEET_LAYER
	node.material_override = sheet.material_override
	node.set_instance_shader_parameter("lamp_inside", _at(flame_at, 0.30))
	_set.add_child(node)
	(_set.get_child(2) as Node3D).visible = false


func _kit_candle(day: Dictionary, lit: bool) -> void:
	_light(day, 25.0, 115.0)
	_look_from(Vector3(0.05, 0.22, 0.50), Vector3(0.0, 0.088, 0.0), 32.0)
	_box(Vector3(1.6, 0.04, 1.0), Vector3(0.0, -0.02, 0.0), "#7A5A42")
	_box(Vector3(0.05, 0.07, 0.035), Vector3(0.155, 0.035, 0.03), "#8C5B4A")
	var candle := _model("hollow_plains/interiors/props/candle_15", {}, lit)
	if not lit:
		return
	for part: MeshInstance3D in candle.find_children("*", "MeshInstance3D", true, false):
		part.layers = SHEET_LAYER
		if _new_look:
			part.set_instance_shader_parameter("burning", 1.0)
	_lamp(Vector3(0.0, 0.158, 0.0), Color(1.0, 0.72, 0.4), 0.45, 3.0, 0.004, true, false)


# --- Pieces ---------------------------------------------------------------------------------------


## Tells the sheets of `model` where their lamp is.
func _enclose(model: Node3D, lamp_at: Vector3, wide: float) -> void:
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		part.set_instance_shader_parameter("lamp_inside", _at(lamp_at, wide))


## A second lamp that only has the light the sheet around the first one lets out. In a closed room
## T / (1 - closed * R) of the light gets across, counting every bounce between the walls.
func _lamp_through(
	at: Vector3, colour: Color, energy: float, reach: float, seen: String, thick: float, closed: float
) -> OmniLight3D:
	var paint := Color(seen).srgb_to_linear()
	var flame := colour.srgb_to_linear()
	var out := Color()
	var room := 1.0
	for i in 3:
		room = minf(room, (1.0 - paint[i]) / (1.25 * _sheet_through(clampf(paint[i], 0.005, 0.95), thick)))
	for i in 3:
		out[i] = flame[i] * room * _sheet_through(clampf(paint[i], 0.005, 0.95), thick) / (1.0 - closed * paint[i])
	var most := maxf(out.r, maxf(out.g, out.b))
	return _lamp(
		at, Color(out.r / most, out.g / most, out.b / most).linear_to_srgb(), energy * most, reach, 0.0, false, false
	)


## The transmittance of sheet.gdshaderinc for one channel.
func _sheet_through(seen: float, thick: float) -> float:
	var x := 0.5 * (1.0 / seen - seen) * thick
	var a := maxf(0.5 * (1.0 / seen + seen - seen * 2.2 / ((x * x + 2.2) * thick * thick)), 1.0005)
	var b := sqrt(a * a - 1.0)
	var r := a - b
	var e := exp(-b * thick)
	return (1.0 - r * r) * e / (1.0 - r * r * e * e)


## A kit model with the materials of the game; in the new look the baked one, with its sheets.
func _model(path: String, cloth: Dictionary, lit := true) -> Node3D:
	var state := GLTFState.new()
	var document := GLTFDocument.new()
	document.append_from_file(KIT % (path + ("_sheet" if _new_look else "")), state)
	var model := document.generate_scene(state) as Node3D
	_set.add_child(model)
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		var atlas: Texture2D = null
		for i in part.mesh.get_surface_count():
			var source := part.mesh.surface_get_material(i) as BaseMaterial3D
			if source.resource_name == "M_HP_HouseKit":
				atlas = source.albedo_texture
		for i in part.mesh.get_surface_count():
			var source := part.mesh.surface_get_material(i) as BaseMaterial3D
			var paint: Material = source
			match source.resource_name:
				"M_HP_HouseKit":
					paint = _kit_paint(source, atlas)
				"M_SHEET":
					paint = _new_sheet(path, atlas, cloth)
				"m_canvas":
					paint = _canvas()
				"m_wood":
					paint = _plain("#6B4E38")
				"M_HP_InteriorGlow":
					var fire := StandardMaterial3D.new()
					fire.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
					fire.albedo_color = Color(4.2, 2.6, 1.0) if lit else Color("#201814")
					paint = fire
				_:
					source.vertex_color_use_as_albedo = true
			part.set_surface_override_material(i, paint)
			if source.resource_name == "M_SHEET" and part.mesh.get_surface_count() > 1:
				_apart(part, i)
	return model


## Puts the sheets on a node of their own: the layer of a lamp is of the node, not of the surface.
func _apart(part: MeshInstance3D, surface: int) -> void:
	var tool := SurfaceTool.new()
	tool.create_from(part.mesh, surface)
	var node := MeshInstance3D.new()
	node.mesh = tool.commit()
	node.layers = SHEET_LAYER
	node.material_override = part.get_surface_override_material(surface)
	part.add_child(node)
	var hidden := StandardMaterial3D.new()
	hidden.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	hidden.albedo_color = Color(1, 1, 1, 0)
	part.set_surface_override_material(surface, hidden)


func _new_sheet(path: String, atlas: Texture2D, cloth: Dictionary) -> ShaderMaterial:
	if path.contains("candle"):
		return _paint(NEW % "wax", {"paint": atlas})
	var values := {"thickness_map": _thickness(), "paint": atlas}
	if path.contains("sail"):
		values["paint"] = _picture("surface_canvas_patched_albedo.png")
		values["relief"] = _picture("surface_canvas_patched_normal.png")
		values["relief_depth"] = 1.0
		values["paint_gain"] = Vector3(1.05, 1.5, 2.8)
	values.merge(cloth, true)
	return _paint(NEW % "sheet", values)


## Machine.matter("canvas") of the game.
func _canvas() -> StandardMaterial3D:
	var made := StandardMaterial3D.new()
	made.albedo_color = Color(1.05, 1.5, 2.8).linear_to_srgb()
	made.vertex_color_use_as_albedo = true
	made.roughness = 0.95
	made.albedo_texture = _picture("surface_canvas_patched_albedo.png")
	made.normal_enabled = true
	made.normal_texture = _picture("surface_canvas_patched_normal.png")
	made.cull_mode = BaseMaterial3D.CULL_DISABLED
	return made


func _kit_paint(source: BaseMaterial3D, atlas: Texture2D) -> ShaderMaterial:
	if _kits.has(source):
		return _kits[source]
	var values := {
		"albedo_atlas": atlas,
		"normal_atlas": source.normal_texture,
		"orm_atlas": source.roughness_texture if source.roughness_texture != null else _flat(Color(1.0, 0.9, 0.0)),
		"wood_grain": _picture("bark_grain_detail_albedo.webp"),
		"wood_relief": _picture("bark_grain_detail_normal_rough.webp"),
		"straw_grain": _picture("reed_detail_albedo.webp"),
		"straw_relief": _picture("reed_detail_normal_rough.webp"),
		"mineral_grain": _picture("hp_grain_albedo.png"),
		"mineral_relief": _picture("hp_grain_normal.png"),
	}
	if source.emission_enabled:
		values["glow_atlas"] = source.emission_texture
		values["glow_colour"] = source.emission
		values["glow_energy"] = source.emission_energy_multiplier
	_kits[source] = _paint(BEFORE % "kit_surface", values)
	return _kits[source]


func _picture(file: String) -> ImageTexture:
	if not _images.has(file):
		var image := Image.load_from_file(GRAIN % file)
		image.generate_mipmaps()
		_images[file] = ImageTexture.create_from_image(image)
	return _images[file]
