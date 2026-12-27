## PROTOTYPE - NOT FOR PRODUCTION
## Bench of the pixel relief: a small house (tiles), a thatched hut, a trunk and a paved yard.
## ./esegui.sh res://pixel/prova.tscn -- [walls=drystone_wall] [sun=low|high] [swell=<metres>] shot[;shot...]
##   shot = view:mode[:word...]   ->   uscita/pixel/<view>_<mode>[_word...].png
##   modes: off (normal map only) flat (march, no cut) on (march and cut) cones truth (256 steps)
##   words: reads walked fade (debug), sunmarch sunref nosun, nobend, dx=<metres to the right>
##   move:<view>:<mode>  40 pictures, 1 cm to the right each
extends Node3D

const BENCH := preload("res://comune/banco.gd")
const EDGES := preload("res://pixel/bordi.gd")
const RELIEF := preload("res://pixel/materiale.gd")
const OUT := "res://uscita/pixel/"
## eye, target, vertical field of view
const VIEWS := {
	"corner_1_5": [Vector3(3.25, 1.55, 3.0), Vector3(2.0, 1.25, 2.0), 60.0],
	"corner_4": [Vector3(4.9, 1.7, 4.6), Vector3(1.7, 1.35, 1.6), 60.0],
	"corner_12": [Vector3(10.0, 1.7, 10.4), Vector3(1.2, 1.7, 0.5), 50.0],
	"graze": [Vector3(-2.6, 1.6, 2.28), Vector3(2.0, 1.25, 1.98), 60.0],
	"edge": [Vector3(-0.2, 1.75, 3.0), Vector3(2.0, 1.5, 2.0), 50.0],
	"eave": [Vector3(0.5, 1.3, 3.6), Vector3(0.2, 2.6, 2.3), 55.0],
	"roof": [Vector3(3.6, 3.6, 4.6), Vector3(0.6, 2.9, 1.6), 50.0],
	"thatch": [Vector3(-3.4, 1.5, 4.2), Vector3(-6.0, 2.5, 1.9), 60.0],
	"trunk": [Vector3(5.7, 1.6, 1.0), Vector3(6.2, 1.5, -0.6), 60.0],
	"trunk_4": [Vector3(4.0, 1.7, 3.0), Vector3(6.2, 1.9, -0.6), 60.0],
	"ground": [Vector3(5.0, 1.6, 6.5), Vector3(3.6, 0.0, 3.6), 60.0],
	"atlas": [Vector3(11.2, 1.6, 2.2), Vector3(10.0, 1.2, 0.0), 60.0],
	"wide": [Vector3(1.0, 1.9, 9.0), Vector3(0.4, 1.7, 0.0), 65.0],
}
## Metres the wall meshes grow before the relief digs into them.
var _swell := 0.0
var _materials: Array[ShaderMaterial] = []
var _camera := Camera3D.new()
var _world: Environment
var _sun: DirectionalLight3D


func _ready() -> void:
	var walls := "drystone_wall"
	var at := BENCH.SUN_LOW
	var shots := PackedStringArray()
	for word in OS.get_cmdline_user_args():
		if word.begins_with("walls="):
			walls = word.trim_prefix("walls=")
		elif word.begins_with("sun="):
			at = BENCH.SUN_HIGH if word == "sun=high" else BENCH.SUN_LOW
		elif word.begins_with("swell="):
			_swell = float(word.trim_prefix("swell="))
		else:
			shots.append_array(word.split(";", false))
	_sun = BENCH.light(self, at)
	for child in get_children():
		if child is WorldEnvironment:
			_world = child.environment
	_build(walls)
	add_child(_camera)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	for shot in shots:
		var words := Array(shot.split(":"))
		if words[0] == "move":
			words.pop_front()
			for i in 40:
				await _shoot(words, i * 0.01, "move/%s_%02d" % ["_".join(words), i])
		else:
			await _shoot(words, 0.0, "_".join(words))
	get_tree().quit()


func _shoot(words: Array, right: float, file: String) -> void:
	var view: Array = VIEWS[words[0]]
	var mode: String = words[1]
	_camera.fov = view[2]
	_camera.look_at_from_position(view[0], view[1])
	_camera.position += _camera.basis.x * right
	var debug := 0
	var shadow := 0
	var bend := true
	for word: String in words.slice(2):
		debug = {"reads": 1, "walked": 2, "fade": 3}.get(word, debug)
		shadow = {"sunmarch": 1, "sunref": 2, "nosun": 3}.get(word, shadow)
		bend = bend and word != "nobend"
	_world.background_mode = Environment.BG_SKY if debug == 0 else Environment.BG_COLOR
	_world.background_color = Color.BLACK
	_world.tonemap_mode = Environment.TONE_MAPPER_FILMIC if debug == 0 else Environment.TONE_MAPPER_LINEAR
	for m in _materials:
		m.shader = m.get_meta("cones" if mode == "cones" else ("plain" if mode in ["off", "flat"] else "full"))
		m.set_shader_parameter("relief_on", mode != "off")
		m.set_shader_parameter("truth_steps", 256 if mode == "truth" else 0)
		m.set_shader_parameter("view_mode", debug)
		m.set_shader_parameter("shadow_mode", 3 if mode == "off" else shadow)
		m.set_shader_parameter("bend_shadows", bend)
		m.set_shader_parameter("sun_dir", _sun.global_basis.z)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT + "move"))
	var from := Time.get_ticks_msec()
	await BENCH.shoot(self, OUT + file + ".png")
	print("%s  %d ms" % [file, Time.get_ticks_msec() - from])


func _build(walls: String) -> void:
	_box(walls, Vector3(4.0, 2.7, 4.0), Vector3(0.0, 1.25, 0.0), 0.035)
	_roof("terracotta_tiles", Vector3(0.0, 2.52, 2.32), 5.0, 2.95, 30.0, 0.16, 0.0)
	_box("mortared_fieldstone", Vector3(3.2, 2.4, 3.6), Vector3(-6.2, 1.1, 0.0), 0.03)
	_roof("thatch_layered", Vector3(-6.2, 2.05, 2.35), 4.2, 3.3, 42.0, 0.26, 0.05)
	var trunk := CylinderMesh.new()
	trunk.top_radius = 0.33
	trunk.bottom_radius = 0.382
	trunk.height = 5.0
	trunk.radial_segments = 24
	trunk.rings = 1
	trunk.cap_top = false
	trunk.cap_bottom = false
	var bark: Dictionary = RELIEF.measures("conifer_bark")
	_add(_tile(trunk, Vector2(2.0, 5.0 / bark["tile_m"])), "conifer_bark", "RELIEF_SHELL", Vector3(6.2, 2.4, -0.6), {"inflate_m": 0.02})
	var ground := PlaneMesh.new()
	ground.size = Vector2(36.0, 36.0)
	_add(_tile(ground, Vector2(12.0, 12.0)), "granite_setts", "", Vector3.ZERO)
	# a pole and a beam: their shadows must bend over the stones
	for part: Array in [[Vector3(0.07, 3.0, 0.07), Vector3(-0.4, 1.5, 3.1)], [Vector3(0.05, 0.05, 2.0), Vector3(3.0, 0.9, 1.0)]]:
		var pole := MeshInstance3D.new()
		var box := BoxMesh.new()
		box.size = part[0]
		pole.mesh = box
		pole.position = part[1]
		var wood := StandardMaterial3D.new()
		wood.albedo_color = Color("#5b4632")
		pole.material_override = wood
		add_child(pole)
	# one strip of an atlas, 2.4 m tall, that repeats only along the wall
	var panel := _quad_box(Vector3(5.0, 2.4, 0.4), Vector2(1.0 / 9.6, 0.25 / 2.4), Vector2(0.0, 0.25))
	_add(EDGES.build(panel), "atlas", "RELIEF_ATLAS", Vector3(10.0, 1.2, 0.0), {
		"atlas_box": Vector4(0.0, 0.25, 0.0, 0.25), "worn_m": 0.03})


func _box(name: String, size: Vector3, at: Vector3, worn: float) -> void:
	var tile: float = RELIEF.measures(name)["tile_m"]
	var mesh := _quad_box(size, Vector2.ONE / tile, Vector2.ZERO)
	_add(EDGES.build(mesh, [], _swell), name, "RELIEF_EDGE", at, {"worn_m": worn})


## Two slabs over a building: `foot` is the middle of the front eave, `length` along the ridge.
func _roof(name: String, foot: Vector3, length: float, run: float, pitch: float, thick: float, worn: float) -> void:
	var tile: float = RELIEF.measures(name)["tile_m"]
	for back in 2:
		var mesh := _quad_box(Vector3(length, thick, run), Vector2.ONE / tile, Vector2.ZERO)
		var node := _add(EDGES.build(mesh, [Vector3.UP]), name, "RELIEF_EDGE", Vector3.ZERO, {"worn_m": worn, "corner_wrap": false})
		node.basis = Basis(Vector3.UP, PI * back) * Basis(Vector3.RIGHT, deg_to_rad(pitch))
		var side := Vector3(foot.x, foot.y, foot.z * (1.0 - 2.0 * back))
		node.position = side + node.basis * Vector3(0.0, thick * 0.5, -run * 0.5)


## A box whose uv are metres times `density`, running on around the vertical corners.
func _quad_box(size: Vector3, density: Vector2, offset: Vector2) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var h := size * 0.5
	var start := 0.0
	# front, right, back, left
	for f in 4:
		var turn := Basis(Vector3.UP, f * PI / 2.0)
		var wide := size.x if f % 2 == 0 else size.z
		var out := h.z if f % 2 == 0 else h.x
		_quad(st, turn, wide, size.y, out, start, density, offset)
		start += wide
	_quad(st, Basis(Vector3.RIGHT, -PI / 2.0), size.x, size.z, h.y, 0.0, density, offset)
	_quad(st, Basis(Vector3.RIGHT, PI / 2.0), size.x, size.z, h.y, 0.0, density, offset)
	st.index()
	return st.commit()


func _quad(st: SurfaceTool, turn: Basis, wide: float, tall: float, out: float, start: float, density: Vector2, offset: Vector2) -> void:
	for corner: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
		st.set_normal(turn.z)
		st.set_uv(offset + Vector2(start + corner.x * wide, corner.y * tall) * density)
		st.add_vertex(turn * Vector3((corner.x - 0.5) * wide, (0.5 - corner.y) * tall, out))


func _tile(mesh: PrimitiveMesh, times: Vector2) -> ArrayMesh:
	var arrays := mesh.get_mesh_arrays()
	var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	for i in uv.size():
		uv[i] *= times
	arrays[Mesh.ARRAY_TEX_UV] = uv
	var out := ArrayMesh.new()
	out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return out


func _add(mesh: Mesh, name: String, define: String, at: Vector3, values: Dictionary = {}) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.position = at
	var words := [] if define == "" else [define]
	if define == "RELIEF_ATLAS":
		words.append("RELIEF_EDGE")
	var material: ShaderMaterial = RELIEF.make(name, words, values)
	material.set_meta("full", material.shader)
	material.set_meta("cones", RELIEF.make(name, words + (["RELIEF_CONES"] if name != "atlas" else [])).shader)
	material.set_meta("plain", RELIEF.make(name, ["RELIEF_ATLAS"] if name == "atlas" else []).shader)
	_materials.append(material)
	node.material_override = material
	add_child(node)
	return node
