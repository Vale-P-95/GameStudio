## PROTOTYPE - NOT FOR PRODUCTION
## The checks: `prove.tscn -- <shape|cost|crack|dolly|rest|view> <folder> [thing]`. Writes PNG and one
## JSON a check; `check.py` reads them.
extends Node3D

const FILES := [
	"/home/user/tools/game/assets/art/3d/environments/hollow_plains/interiors/furniture/bucket.glb",
	"/home/user/tools/game/assets/art/3d/environments/hollow_plains/field_rocks/field_rocks_LOD1.glb"
]
const DENSE := 5
const DISTANCES := [0.6, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0, 8.0, 12.0, 16.0, 24.0, 32.0]
const TEST_HEIGHT := 0.02
## Test height for the real models, as a part of their radius.
const THIN_PART := 0.008
## The thing moves by less than a fifth of a pixel a frame: with bigger steps the difference from the
## dense mesh changes because the outline moves, and pops cannot be told apart.
const DOLLY_FRAMES := 60
const DOLLY_FROM := 4.0
const DOLLY_STEP := 0.9985
## Still camera, tolerance going down by this at every frame: only the levels move. One step is
## as many levels as walking 2.8% nearer.
const SWEEP_FRAMES := 140
const SWEEP_FROM := 8.0
const SWEEP_STEP := 0.9725
const SMOOTHING := 2.0
## Tolerance (px) of each walk.
const WALKS := {"stretta": 0.35, "larga": 2.0, "rilievo": 0.35}
const FOV := 50.0

var _stage := Stage.new()
var _camera := Camera3D.new()
var _refiner: SurfaceRefiner
var _source: MeshInstance3D
var _others: Dictionary[String, MeshInstance3D] = {}
var _folder := ""
var _middle := Vector3.ZERO
var _radius := 1.0


func _ready() -> void:
	var words := OS.get_cmdline_user_args()
	_folder = words[1]
	DirAccess.make_dir_recursive_absolute(_folder)
	add_child(_stage)
	_camera.fov = FOV
	_camera.near = 0.02
	add_child(_camera)
	var report := {}
	for thing in _list(words[0] == "crack"):
		if words.size() > 2 and words[2] != thing.name:
			continue
		var shader := "res://refined.gdshader"
		if words[0] == "crack":
			shader = "res://refined_test.gdshader"
		_set_up(thing, shader)
		match words[0]:
			"shape":
				report[thing.name] = await _shape(thing)
			"cost":
				report[thing.name] = await _cost()
			"crack":
				report[thing.name] = await _crack(thing)
			"dolly":
				report[thing.name] = await _dolly(thing)
			"rest":
				report[thing.name] = await _rest(thing)
			"view":
				report[thing.name] = await _view(thing)
		_clear()
	var file := FileAccess.open(_folder.path_join(words[0] + ".json"), FileAccess.WRITE)
	file.store_string(JSON.stringify(report, "  "))
	file.close()
	get_tree().quit()


## For the cracks a real model is taken apart: its open pieces have true holes.
func _list(taken_apart: bool) -> Array[Dictionary]:
	var all := Stage.things(FILES)
	if not taken_apart:
		return all
	var list: Array[Dictionary] = []
	for thing in all:
		if not thing.has("map"):
			list.append(thing)
			continue
		var parts := RefineSource.closed_parts(thing.mesh)
		for i in parts.size():
			var one := thing.duplicate()
			one.mesh = parts[i]
			one.name = "%s_%d" % [thing.name, i]
			list.append(one)
	return list


func _set_up(thing: Dictionary, shader: String) -> void:
	_source = _stage.put(thing, Vector3.ZERO)
	var box: AABB = (thing.mesh as Mesh).get_aabb()
	_middle = box.get_center()
	_radius = box.size.length() * 0.5
	_stage.floor_node.position.y = box.position.y
	_refiner = SurfaceRefiner.new()
	_refiner.material = Stage.paint(shader, thing)
	add_child(_refiner)
	_refiner.take([_source], _stage.environment)


func _clear() -> void:
	_refiner.free()
	_source.free()
	for one in _others.values():
		one.free()
	_others.clear()


func _reference(thing: Dictionary, label: String, mesh: Mesh) -> void:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = Stage.paint("res://plain.gdshader", thing)
	node.visible = false
	add_child(node)
	_others[label] = node


## Shows one of: "refined", "source", or a reference by its label.
func _show(label: String) -> void:
	_refiner.visible = label == "refined"
	_refiner.tolerance_px = 1e9 if label == "source" else 0.35
	_source.visible = label == "refined" or label == "source"
	for key in _others:
		_others[key].visible = key == label


func _look_from(way: Vector3, gap: float) -> void:
	_camera.look_at_from_position(_middle + way.normalized() * gap, _middle)


func _flat(on: bool, back := Color.BLACK) -> void:
	_stage.sun.visible = not on
	_stage.floor_node.visible = not on
	_stage.environment.environment.ambient_light_energy = 0.0 if on else 0.7
	_stage.environment.environment.background_color = back if on else Color(0.62, 0.7, 0.78)
	for node: MeshInstance3D in [_source] + _others.values():
		(node.material_override as ShaderMaterial).set_shader_parameter(&"flat_look", on)
	_refiner.material.set_shader_parameter(&"flat_look", on)


func _shot(label := "", frames := 3) -> Image:
	for i in frames:
		await RenderingServer.frame_post_draw
	var image := get_viewport().get_texture().get_image()
	image.convert(Image.FORMAT_RGB8)
	if label != "":
		image.save_png(_folder.path_join(label + ".png"))
	return image


func _shape(thing: Dictionary) -> Dictionary:
	var read := _refiner.read_of(thing.mesh)
	_reference(thing, "dense", read.dense(DENSE))
	if thing.has("truth"):
		_reference(thing, "true", thing.truth)
	_look_from(Vector3(0.35, 0.42, 1.0), _radius * 2.7)
	var row := {
		"triangles": read.count,
		"dropped": read.dropped,
		"smooth": read.smooth_edges,
		"hard": read.hard_edges,
		"worst_mm": read.worst * 1000.0,
		"memory": _refiner.memory()
	}
	for label: String in ["source", "refined"] + _others.keys():
		_show(label)
		_flat(false)
		await _shot("%s_%s_luce" % [thing.name, label])
		_flat(true)
		await _shot("%s_%s_sagoma" % [thing.name, label])
		if label == "refined":
			row["chosen"] = _refiner.chosen()
	return row


func _cost() -> Array:
	var rows := []
	_stage.floor_node.visible = false
	for relief: float in [0.0, TEST_HEIGHT]:
		_refiner.relief_metres = relief
		for gap: float in DISTANCES:
			_look_from(Vector3(0.35, 0.42, 1.0), gap + _radius)
			var row := {"distance": gap, "relief": relief}
			for hide in [false, true]:
				_refiner.cull = hide
				await _shot()
				row["culled" if hide else "all"] = _refiner.chosen()
			rows.append(row)
	return rows


## Many views on magenta with a height that changes across seams; then the same with the seam
## rule switched off, to show that the check does see cracks.
func _crack(thing: Dictionary) -> Dictionary:
	# The walls of the real models are thin: a bigger push would turn them inside out.
	var height := TEST_HEIGHT if not thing.has("map") else _radius * THIN_PART
	_refiner.relief_metres = height * 1.4
	_refiner.material.set_shader_parameter(&"test_height", height)
	_flat(true, Color.MAGENTA)
	var views := 0
	for broken in [false, true]:
		if broken:
			_refiner.material.shader = load("res://refined_test_broken.gdshader")
		for i in 24 if not broken else 4:
			var way := Vector3(cos(i * 2.4), 1.0 - 2.0 * (i + 0.5) / 24.0, sin(i * 2.4))
			var gap: float = _radius * [1.35, 1.7, 2.6, 6.0][i % 4]
			_look_from(way, gap)
			await _shot("%s_%s_%02d" % [thing.name, "rotto" if broken else "crepe", i])
			views += 1
			if not broken and thing.has("map"):
				# The same view of the untouched mesh: a gap that is there too is not a crack.
				_show("source")
				await _shot("%s_fonte_%02d" % [thing.name, i])
				_show("refined")
	return {"views": views, "triangles": _refiner.memory().triangles}


## A slow walk towards the thing, smoothed 2x2, against a fully dense mesh in the same place.
## Three walks: tolerance as in the game; loose, so that a pop has room to show; with relief
## (there the dense one is the technique itself at the finest level everywhere).
func _dolly(thing: Dictionary) -> Dictionary:
	get_viewport().scaling_3d_scale = SMOOTHING
	# The shadow map moves by its own texels with the camera and would cover what is looked for.
	_stage.sun.shadow_enabled = false
	_stage.floor_node.visible = false
	_reference(thing, "dense", _refiner.read_of(thing.mesh).dense(DENSE))
	var plain := _refiner.material.shader
	var report := {}
	for walk: String in WALKS:
		var bumpy := walk == "rilievo"
		_refiner.relief_metres = TEST_HEIGHT * 1.4 if bumpy else 0.0
		_refiner.side_px = 8.0 * SMOOTHING
		_refiner.material.shader = load("res://refined_test.gdshader") if bumpy else plain
		var counts := []
		for i in DOLLY_FRAMES:
			var gap := _radius * DOLLY_FROM * pow(DOLLY_STEP, i)
			_look_from(Vector3(0.35, 0.42, 1.0), gap)
			var label := "%s-%s_dolly_%%s_%03d" % [thing.name, walk, i]
			_show("refined" if bumpy else "dense")
			_refiner.force_level = DENSE if bumpy else -1
			await _shot(label % "dense", 2)
			_refiner.force_level = -1
			_show("refined")
			_refiner.tolerance_px = WALKS[walk] * SMOOTHING
			await _shot(label % "morph", 2)
			counts.append(_refiner.chosen().triangles)
			_refiner.morph = false
			await _shot(label % "salto", 2)
			_refiner.morph = true
		report[walk] = counts
	_look_from(Vector3(0.35, 0.42, 1.0), _radius * DOLLY_FROM)
	for bumpy in [false, true]:
		_refiner.relief_metres = TEST_HEIGHT * 1.4 if bumpy else 0.0
		_refiner.material.shader = load("res://refined_test.gdshader") if bumpy else plain
		for kind: String in ["morph", "salto"]:
			_refiner.morph = kind == "morph"
			for i in SWEEP_FRAMES:
				var loose := SWEEP_FROM * pow(SWEEP_STEP, i)
				_refiner.tolerance_px = loose * SMOOTHING
				_refiner.side_px = 8.0 * loose * SMOOTHING
				await _shot(
					"%s-%s_fermo_%s_%03d" % [thing.name, "rilievo" if bumpy else "liscio", kind, i], 2
				)
	_refiner.morph = true
	get_viewport().scaling_3d_scale = 1.0
	return report


## Hidden behind a wall, then turned, stretched and against the dense mesh, then the
## same picture with and without the culling.
func _rest(thing: Dictionary) -> Dictionary:
	var row := {}
	var wall := MeshInstance3D.new()
	wall.mesh = BoxMesh.new()
	(wall.mesh as BoxMesh).size = Vector3(8, 8, 0.1)
	add_child(wall)
	_look_from(Vector3(0, 0, 1), _radius * 5.0)
	wall.position = _middle + Vector3(0, 0, _radius * 2.0)
	for i in 3:
		await _shot()
	row["behind_a_wall"] = _refiner.chosen()
	wall.free()
	_reference(thing, "dense", _refiner.read_of(thing.mesh).dense(DENSE))
	var turned := Transform3D(Basis.from_euler(Vector3(0.4, 1.1, 0.3)).scaled(Vector3(1.3, 0.8, 1.1)), Vector3(0.2, 0.3, 0.1))
	_source.transform = turned
	_others.dense.transform = turned
	_show("dense")
	await _shot("%s_ruotato_dense" % thing.name)
	_show("refined")
	var whole := await _shot("%s_ruotato_refined" % thing.name)
	_refiner.cull = false
	var all := await _shot()
	_refiner.cull = true
	var wrong := 0
	for y in whole.get_height():
		for x in whole.get_width():
			wrong += 1 if whole.get_pixel(x, y) != all.get_pixel(x, y) else 0
	row["pixels_changed_by_culling"] = wrong
	return row


## Lit images with the triangles drawn over, for the sheet.
func _view(thing: Dictionary) -> Dictionary:
	_look_from(Vector3(0.35, 0.42, 1.0), _radius * 2.7)
	for label: String in ["source", "refined"]:
		_show(label)
		await _shot("%s_%s" % [thing.name, label])
		get_viewport().debug_draw = Viewport.DEBUG_DRAW_WIREFRAME
		await _shot("%s_%s_fili" % [thing.name, label])
		get_viewport().debug_draw = Viewport.DEBUG_DRAW_DISABLED
	return _refiner.chosen()


func _enter_tree() -> void:
	RenderingServer.set_debug_generate_wireframes(true)
