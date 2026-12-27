## PROTOTYPE - NOT FOR PRODUCTION
## Test house: carved pieces (or the same pieces flat, with the normal map only) in the shared light.
## Arguments after "--": view=near|door|eave|4|12|30|trunk  roof=terracotta|cedar|thatch  flat=1
##   level=0..3 (force one level)  clay=1  back=magenta  high=1 (sun)  wire=1  horizon=0  at=<metres>
##   extra=<piece>   out=<file.png>
extends Node3D

const Bench := preload("res://comune/banco.gd")
const Carved := preload("res://scolpito/carved_mesh.gd")
const DIR := "res://scolpito/cotto/"
const WALL := Vector3(4.6, 2.42, 3.4)
const PITCH := 40.0
## name: [camera, target, vertical field of view]
const VIEWS := {
	"near": [Vector3(3.6, 1.5, 1.45), Vector3(2.75, 1.25, 0.0), 65.0],
	"corner": [Vector3(5.6, 1.35, 1.1), Vector3(4.45, 1.1, -0.05), 65.0],
	"eave": [Vector3(5.2, 1.7, 2.6), Vector3(3.6, 2.45, 0.2), 60.0],
	"4": [Vector3(6.4, 1.6, 3.6), Vector3(3.2, 1.75, -0.4), 65.0],
	"12": [Vector3(9.6, 1.9, 10.2), Vector3(2.2, 1.8, -1.0), 38.0],
	"30": [Vector3(18.0, 2.6, 25.0), Vector3(2.0, 1.8, -1.0), 16.0],
	"trunk": [Vector3(0.3, 1.5, 3.6), Vector3(-1.6, 1.0, 0.9), 60.0],
	"roof": [Vector3(5.4, 3.6, 3.6), Vector3(3.2, 2.7, -0.3), 55.0],
	"front": [Vector3(2.3, 1.6, 7.0), Vector3(2.3, 1.9, 0.0), 50.0],
}

var _args := {}
var _materials := {}


func _ready() -> void:
	for word in OS.get_cmdline_user_args():
		var parts := word.split("=", true, 1)
		_args[parts[0]] = parts[1] if parts.size() > 1 else "1"
	get_viewport().msaa_3d = Viewport.MSAA_4X
	get_viewport().mesh_lod_threshold = float(_args.get("pixels", "1"))
	var sun := Bench.light(self, Bench.SUN_HIGH if _args.has("high") else Bench.SUN_LOW)
	sun.shadow_bias = 0.03
	sun.directional_shadow_max_distance = 60.0
	if _args.has("back"):
		_magenta()
	_build(_args.get("roof", "terracotta"))
	var view: Array = VIEWS[_args.get("view", "4")]
	var camera := Camera3D.new()
	add_child(camera)
	camera.position = view[0]
	if _args.has("at"):
		camera.position = view[1] + (view[0] - view[1]).normalized() * float(_args.at)
	camera.look_at(view[1])
	camera.fov = float(_args.get("fov", view[2]))
	camera.near = 0.05
	if _args.has("wire"):
		RenderingServer.set_debug_generate_wireframes(true)
		get_viewport().debug_draw = Viewport.DEBUG_DRAW_WIREFRAME
	var out: String = _args.get("out", "res://uscita/scolpito/prova.png")
	await Bench.shoot(self, ProjectSettings.globalize_path(out))
	print("%s primitives %d objects %d" % [out.get_file(),
		RenderingServer.viewport_get_render_info(get_viewport().get_viewport_rid(),
			RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME),
		RenderingServer.viewport_get_render_info(get_viewport().get_viewport_rid(),
			RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_OBJECTS_IN_FRAME)])
	get_tree().quit()


func _build(roof: String) -> void:
	_piece("muro")
	_piece("basamento")
	_piece("falda_" + roof)
	_piece("falda_" + roof, Transform3D(Basis(Vector3.UP, PI), Vector3(WALL.x, 0, -WALL.z)))
	_piece("colmo_" + roof)
	_piece("tronco", Transform3D(Basis(Vector3.UP, 0.6), Vector3(-1.75, 0, 0.75)))
	for at in [Vector3(1.95, 0.2, 0.42), Vector3(1.97, 0.2, 0.86), Vector3(1.96, 0.55, 0.64)]:
		var turn := Basis(Vector3.FORWARD, PI / 2) * Basis(Vector3.UP, at.x * 40.0 + at.z * 9.0)
		_piece("ciocco", Transform3D(turn, at))
		var cap := CylinderMesh.new()
		cap.top_radius = 0.125
		cap.bottom_radius = 0.125
		cap.height = 1.44
		var cut := _plain(cap, Color("#C79A62"), at + Vector3(0.75, 0, 0))
		cut.basis = turn
	if _args.has("extra"):
		_piece(_args.extra, Transform3D(Basis(Vector3.UP, -0.5), Vector3(3.0, 0, 1.3)))
	_ground()
	_timber(roof)


func _piece(name: String, at := Transform3D.IDENTITY) -> void:
	var flat := _args.has("flat")
	var piece := Carved.read(DIR + ("piatto_" if flat else "") + name + ".bin", int(_args.get("level", "-1")))
	var node := MeshInstance3D.new()
	node.mesh = piece.mesh
	node.material_override = _material(piece.info.material, 0.0 if flat else 1.0)
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.transform = at
	add_child(node)
	var shade := MeshInstance3D.new()
	shade.mesh = piece.shadow
	shade.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	shade.transform = at
	var both := StandardMaterial3D.new()
	both.cull_mode = BaseMaterial3D.CULL_DISABLED
	shade.material_override = both
	add_child(shade)


func _material(name: String, relief: float) -> ShaderMaterial:
	if not _materials.has(name):
		var m := ShaderMaterial.new()
		m.shader = preload("res://scolpito/carved.gdshader")
		m.set_shader_parameter("col_map", Bench.texture(name, "col"))
		m.set_shader_parameter("nr_map", Bench.texture(name, "nr"))
		for k in ["or0", "or1"]:
			var image := Image.load_from_file(ProjectSettings.globalize_path(DIR + name + "_" + k + ".png"))
			image.generate_mipmaps()
			m.set_shader_parameter(k, ImageTexture.create_from_image(image))
		m.set_shader_parameter("relief", relief * float(_args.get("horizon", "1")))
		m.set_shader_parameter("clay", float(_args.get("clay", "0")))
		_materials[name] = m
	return _materials[name]


func _ground() -> void:
	var plane := PlaneMesh.new()
	plane.size = Vector2(120, 120)
	var m := StandardMaterial3D.new()
	m.albedo_texture = Bench.texture("straw_grass", "col")
	m.albedo_color = Color(0.8, 0.8, 0.8)
	m.normal_enabled = true
	m.normal_texture = Bench.texture("straw_grass", "nr")
	m.uv1_scale = Vector3(40, 40, 1)
	if _args.has("clay"):
		m = StandardMaterial3D.new()
		m.albedo_color = Color(0.45, 0.45, 0.45)
	var node := MeshInstance3D.new()
	node.mesh = plane
	node.material_override = m
	add_child(node)


func _plain(mesh: Mesh, color: Color, at: Vector3) -> MeshInstance3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.45, 0.45, 0.45) if _args.has("clay") else color
	m.roughness = 0.85
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = m
	node.position = at
	add_child(node)
	return node


func _box(size: Vector3, at: Vector3, color := Color("#5B4030")) -> MeshInstance3D:
	var box := BoxMesh.new()
	box.size = size
	return _plain(box, color, at)


## Door, window, beams: plain boxes, the same in both houses.
func _timber(roof: String) -> void:
	_box(Vector3(WALL.x - 0.62, 2.3, WALL.z - 0.62), Vector3(WALL.x / 2, 1.15, -WALL.z / 2), Color("#17110D"))
	for i in 5:
		_box(Vector3(0.172, 2.0, 0.05), Vector3(0.84 + i * 0.18, 1.0, -0.2), Color("#6A4A33").darkened(0.08 * (i % 3)))
	for y in [0.45, 1.6]:
		_box(Vector3(0.86, 0.09, 0.03), Vector3(1.2, y, -0.16), Color("#2A2523"))
	for x in [2.70, 3.55, 3.125]:
		_box(Vector3(0.07, 0.95, 0.07), Vector3(x, 1.515, -0.2))
	for y in [1.09, 1.94, 1.55]:
		_box(Vector3(0.9, 0.06, 0.06), Vector3(3.125, y, -0.2))
	var tilt := deg_to_rad(PITCH)
	var lift: float = {"terracotta": 0.01, "cedar": 0.03, "thatch": 0.07}[roof]
	var verge: float = {"terracotta": 0.364, "cedar": 0.318, "thatch": 0.318}[roof]
	var run := (WALL.z / 2 + float({"terracotta": 0.3, "cedar": 0.3, "thatch": 0.17}[roof])) / cos(tilt)
	for side: float in [1.0, -1.0]:
		var basis := Basis(Vector3.RIGHT, tilt * side)
		var along: Vector3 = basis * Vector3(0, 0, side)
		var peak := Vector3(0, WALL.y + tan(tilt) * WALL.z / 2, -WALL.z / 2)
		var up: Vector3 = basis * Vector3.UP
		var ceiling := _box(Vector3(WALL.x + verge * 2, 0.05, run + 0.04), peak + Vector3(WALL.x / 2, 0, 0) + along * run / 2 + up * lift, Color("#6E4F37"))
		ceiling.basis = basis
		for i in 9:
			var rafter := _box(Vector3(0.09, 0.12, run - 0.05), peak + Vector3(-0.2 + i * (WALL.x + 0.4) / 8.0, 0, 0) + along * run / 2 - up * 0.05)
			rafter.basis = basis


func _magenta() -> void:
	for child in get_children():
		if child is WorldEnvironment:
			child.environment.background_mode = Environment.BG_COLOR
			child.environment.background_color = Color(1, 0, 1)
