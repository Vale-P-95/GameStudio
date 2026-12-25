## PROTOTYPE - NOT FOR PRODUCTION
## The checks: `prove.tscn -- <shape|cost|crack|dolly|rest|load|kit> <folder> [names]`, names
## separated by commas. Writes PNG and one JSON a check; `check.py` reads them.
extends Node3D

## Cuts of the reference: 4^level triangles for each, and the most triangles it may have.
const DENSE := 5
const DENSE_MOST := 600000
const DISTANCES := [0.6, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0, 8.0, 12.0, 16.0, 24.0, 32.0]
const TEST_HEIGHT := 0.02
## Test height for the real models, as a part of their radius.
const THIN_PART := 0.004
const CRACK_VIEWS := 12
## The thing moves by less than a fifth of a pixel a
## frame, or the outline itself changes the picture and pops cannot be told apart.
const DOLLY_FRAMES := 40
const DOLLY_FROM := 4.0
const DOLLY_STEP := 0.9985
## Still camera, tolerance going down by this at every frame: only the levels move. One step is
## as many levels as walking 2.8% nearer.
const SWEEP_FRAMES := 90
const SWEEP_FROM := 5.0
const SWEEP_STEP := 0.9725
const SMOOTHING := 2.0
const TOLERANCE := 0.35
const FOV := 50.0
const WAY := Vector3(0.35, 0.42, 1.0)

var _stage := Stage.new()
var _camera := Camera3D.new()
var _refiner: SurfaceRefiner
var _source: MeshInstance3D
var _others: Dictionary[String, MeshInstance3D] = {}
var _folder := ""
var _middle := Vector3.ZERO
var _radius := 1.0


func _enter_tree() -> void:
	RenderingServer.set_debug_generate_wireframes(true)


func _ready() -> void:
	var words := OS.get_cmdline_user_args()
	_folder = words[1]
	DirAccess.make_dir_recursive_absolute(_folder)
	add_child(_stage)
	_camera.fov = FOV
	_camera.near = 0.02
	add_child(_camera)
	var wanted := words[2].split(",") if words.size() > 2 else PackedStringArray()
	var file_name := _folder.path_join(words[0] + ".json")
	var report := {}
	if FileAccess.file_exists(file_name):
		report = JSON.parse_string(FileAccess.get_file_as_string(file_name))
	var files := []
	for one: String in Stage.MODELS:
		if wanted.is_empty() or one in wanted:
			files.append(one)
	for thing in Stage.things(files):
		if not wanted.is_empty() and not thing.name in wanted:
			continue
		if words[0] == "load":
			report[thing.name] = _load_times(thing)
			continue
		if words[0] == "crack" and not thing.has("tint"):
			thing.mesh = RefineSource.closed_parts(thing.mesh)
			thing.real = true
			if thing.mesh == null:
				report[thing.name] = "nessuna parte chiusa"
				continue
		if words[0] == "kit":
			_dress(thing)
		await _set_up(thing)
		match words[0]:
			"shape", "kit":
				report[thing.name] = await _shape(thing)
			"cost":
				report[thing.name] = await _cost()
			"crack":
				report[thing.name] = await _crack(thing)
			"dolly":
				report[thing.name] = await _dolly(thing)
			"rest":
				report[thing.name] = await _rest(thing)
		_clear()
	var file := FileAccess.open(file_name, FileAccess.WRITE)
	file.store_string(JSON.stringify(report, "  "))
	file.close()
	get_tree().quit()


func _set_up(thing: Dictionary) -> void:
	_source = _stage.put(thing)
	var box: AABB = (thing.mesh as Mesh).get_aabb()
	_middle = box.get_center()
	_radius = box.size.length() * 0.5
	_stage.floor_node.position.y = box.position.y
	_refiner = SurfaceRefiner.new()
	_refiner.environment = _stage.environment
	add_child(_refiner)
	var refusal := _refiner.refine(_source)
	if refusal != "":
		push_error("%s: %s" % [thing.name, refusal])
	await _settle()


func _settle() -> void:
	while not _refiner.is_settled():
		await get_tree().process_frame


func _clear() -> void:
	_refiner.free()
	_source.free()
	for one in _others.values():
		one.free()
	_others.clear()


func _reference(thing: Dictionary, label: String, mesh: Mesh) -> void:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.visible = false
	node.material_override = _source.material_override
	if node.material_override == null and mesh.get_surface_count() == _source.mesh.get_surface_count():
		for i in mesh.get_surface_count():
			node.set_surface_override_material(i, _source.get_active_material(i))
	add_child(node)
	_others[label] = node


func _dense(thing: Dictionary) -> ArrayMesh:
	var read := RefineSource.of(thing.mesh, SurfaceRefiner.LEVELS - 1)
	var level := DENSE
	while read.count * (1 << 2 * level) > DENSE_MOST:
		level -= 1
	return read.dense(level)


## Shows one of: "refined", "source", or a reference by its label.
func _show(label: String) -> void:
	_refiner.visible = label == "refined"
	_source.visible = label == "refined" or label == "source"
	for key in _others:
		_others[key].visible = key == label


func _look_from(way: Vector3, gap: float) -> void:
	_camera.look_at_from_position(_middle + way.normalized() * gap, _middle)


## Everything in flat green: only the outline counts.
func _flat(on: bool, back := Color.BLACK) -> void:
	_stage.sun.visible = not on
	_stage.floor_node.visible = not on
	_stage.environment.environment.ambient_light_energy = 0.0 if on else 0.7
	_stage.environment.environment.background_color = back if on else Color(0.62, 0.7, 0.78)
	for node: MeshInstance3D in [_source] + _others.values():
		if on:
			node.set_meta(&"own", node.material_override)
			var green := StandardMaterial3D.new()
			green.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			green.albedo_color = Color.GREEN
			node.material_override = green
		else:
			node.material_override = node.get_meta(&"own", node.material_override)
	_refiner.refresh()
	await _settle()


func _shot(label := "", frames := 3) -> Image:
	for i in frames:
		await RenderingServer.frame_post_draw
	var image := get_viewport().get_texture().get_image()
	image.convert(Image.FORMAT_RGB8)
	if label != "":
		image.save_png(_folder.path_join(label + ".png"))
	return image


func _shape(thing: Dictionary) -> Dictionary:
	var read := RefineSource.of(thing.mesh, SurfaceRefiner.LEVELS - 1)
	if thing.has("truth"):
		_reference(thing, "true", thing.truth)
	_reference(thing, "dense", _dense(thing))
	_look_from(WAY, _radius * 2.7)
	var row := {
		"triangles": read.count,
		"dropped": read.dropped,
		"smooth": read.smooth_edges,
		"hard": read.hard_edges,
		"worst_mm": read.worst * 1000.0,
		"memory": _refiner.memory()
	}
	for close in [false, true]:
		if close:
			_look_from(Vector3(0.7, 0.55, 0.75), _radius * 1.45)
		var tail := "_vicino" if close else ""
		for label: String in ["source", "refined"] + _others.keys():
			_show(label)
			await _shot("%s_%s_luce%s" % [thing.name, label, tail])
			if label == "refined":
				row["chosen" + tail] = _refiner.chosen()
			if label in ["source", "refined"]:
				get_viewport().debug_draw = Viewport.DEBUG_DRAW_WIREFRAME
				await _shot("%s_%s_fili%s" % [thing.name, label, tail])
				get_viewport().debug_draw = Viewport.DEBUG_DRAW_DISABLED
		await _flat(true)
		for label: String in ["source", "refined"] + _others.keys():
			_show(label)
			await _shot("%s_%s_sagoma%s" % [thing.name, label, tail])
		await _flat(false)
	return row


func _cost() -> Array:
	var rows := []
	_stage.floor_node.visible = false
	for gap: float in DISTANCES:
		_look_from(WAY, gap + _radius)
		var row := {"distance": gap}
		for hide in [false, true]:
			_refiner.cull = hide
			await _shot()
			row["culled" if hide else "all"] = _refiner.chosen()
		rows.append(row)
	_stage.floor_node.visible = true
	return rows


## Many views on magenta with a height that changes across seams; then the same with the seam
## rule switched off, to show that the check does see cracks.
func _crack(thing: Dictionary) -> Dictionary:
	# The walls of the real models are thin: a bigger push would turn them inside out.
	var height := TEST_HEIGHT if not thing.has("real") else _radius * THIN_PART
	_refiner.height_file = "res://height_test.gdshaderinc"
	_refiner.height_parameters = {&"test_height": height}
	_refiner.relief_metres = height * 1.4
	await _flat(true, Color.MAGENTA)
	var most := 0
	for broken in [false, true]:
		if broken:
			_refiner.defines = ["BREAK_SEAMS"]
			_refiner.refresh()
			await _settle()
		for i in CRACK_VIEWS if not broken else 4:
			var way := Vector3(cos(i * 2.4), 1.0 - 2.0 * (i + 0.5) / CRACK_VIEWS, sin(i * 2.4))
			_look_from(way, _radius * [1.35, 1.7, 2.6, 6.0][i % 4])
			_show("refined")
			await _shot("%s_%s_%02d" % [thing.name, "rotto" if broken else "crepe", i])
			most = maxi(most, _refiner.chosen().triangles)
			if not broken:
				# The same view of the untouched mesh: a gap that is there too is not a crack.
				_show("source")
				await _shot("%s_fonte_%02d" % [thing.name, i])
	await _flat(false)
	return {"triangles": _refiner.memory().triangles, "most_drawn": most}


## A slow walk towards the thing, smoothed 2x2, against a fully dense mesh in the same place; then
## a still camera with the tolerance that tightens.
func _dolly(thing: Dictionary) -> Dictionary:
	get_viewport().scaling_3d_scale = SMOOTHING
	# The shadow map moves by its own texels with the camera and would cover what is looked for.
	_stage.sun.shadow_enabled = false
	_stage.floor_node.visible = false
	_reference(thing, "dense", _dense(thing))
	var counts := []
	for i in DOLLY_FRAMES:
		_look_from(WAY, _radius * DOLLY_FROM * pow(DOLLY_STEP, i))
		var label := "%s_dolly_%%s_%03d" % [thing.name, i]
		_show("dense")
		await _shot(label % "dense", 2)
		_show("refined")
		_refiner.tolerance_px = TOLERANCE * SMOOTHING
		await _shot(label % "morph", 2)
		counts.append(_refiner.chosen().triangles)
	_look_from(WAY, _radius * DOLLY_FROM)
	for kind: String in ["morph", "salto"]:
		_refiner.morph = kind == "morph"
		for i in SWEEP_FRAMES:
			_refiner.tolerance_px = SWEEP_FROM * pow(SWEEP_STEP, i) * SMOOTHING
			await _shot("%s_fermo_%s_%03d" % [thing.name, kind, i], 2)
	get_viewport().scaling_3d_scale = 1.0
	_stage.sun.shadow_enabled = true
	_stage.floor_node.visible = true
	return {"triangles": counts}


## Behind a wall; turned, stretched and mirrored against the dense mesh; the same picture with and
## without the culling; shadows alone against those of the dense mesh; given back.
func _rest(thing: Dictionary) -> Dictionary:
	var row := {}
	_look_from(WAY, _radius * 2.7)
	_show("source")
	var before := await _shot("%s_prima" % thing.name)
	row["changed_by_itself"] = _apart(before, await _shot(), 0)
	# The moment of the swap: all the triangles whole, so the refined surface is the source mesh.
	_show("refined")
	_refiner.force_level = 0
	row["changed_by_swap"] = _apart(before, await _shot("%s_scambio" % thing.name), 8)
	_refiner.force_level = -1
	var wall := MeshInstance3D.new()
	wall.mesh = BoxMesh.new()
	(wall.mesh as BoxMesh).size = Vector3(8, 8, 0.1) * _radius
	add_child(wall)
	_look_from(Vector3(0, 0, 1), _radius * 5.0)
	wall.position = _middle + Vector3(0, 0, _radius * 2.0)
	_show("refined")
	await _shot("", 4)
	row["behind_a_wall"] = _refiner.chosen()
	wall.free()
	_look_from(WAY, _radius * 2.7)
	_reference(thing, "dense", _dense(thing))
	for mirror in [false, true]:
		var by := Vector3(-1.3 if mirror else 1.3, 0.8, 1.1)
		var turned := Transform3D(Basis.from_euler(Vector3(0.4, 1.1, 0.3)) * Basis.from_scale(by), _middle * 0.1)
		_source.transform = turned
		_others.dense.transform = turned
		var tail := "_specchio" if mirror else "_ruotato"
		_show("dense")
		var truth := await _shot("%s%s_dense" % [thing.name, tail])
		_show("refined")
		var whole := await _shot("%s%s_refined" % [thing.name, tail])
		row["far_from_dense" + tail] = _apart(whole, truth, 24)
		_refiner.cull = false
		row["changed_by_culling" + tail] = _apart(whole, await _shot(), 0)
		_refiner.cull = true
	_source.transform = Transform3D.IDENTITY
	_others.dense.transform = Transform3D.IDENTITY
	# A low sun: shadows of the refined shape, then of the source mesh, as many tolerances away.
	var sun := _stage.sun.rotation_degrees
	_stage.sun.rotation_degrees = Vector3(-14, 75, 0)
	_show("dense")
	var low := await _shot("%s_solebasso_dense" % thing.name)
	_show("refined")
	for kind: String in ["refined", "ombra_grezza"]:
		_refiner.shadow_tolerance_px = 1.0 if kind == "refined" else 1e9
		row["shadow_far_from_dense_" + kind] = _apart(
			await _shot("%s_solebasso_%s" % [thing.name, kind]), low, 24
		)
	_refiner.shadow_tolerance_px = 1.0
	_stage.sun.rotation_degrees = sun
	_refiner.give_back(_source)
	row["changed_after_give_back"] = _apart(before, await _shot("%s_reso" % thing.name), 0)
	return row


## Pixels that differ by more than `least` in some channel.
func _apart(a: Image, b: Image, least: int) -> int:
	var one := a.get_data()
	var two := b.get_data()
	var sum := 0
	for i in range(0, one.size(), 3):
		if maxi(absi(one[i] - two[i]), maxi(absi(one[i + 1] - two[i + 1]), absi(one[i + 2] - two[i + 2]))) > least:
			sum += 1
	return sum


## CPU: working out the record against loading it from disk.
func _load_times(thing: Dictionary) -> Dictionary:
	var start := Time.get_ticks_usec()
	var record := RefineRecord.of(thing.mesh)
	var worked := Time.get_ticks_usec() - start
	var path := "user://%s.res" % thing.name
	ResourceSaver.save(record, path, ResourceSaver.FLAG_COMPRESS)
	start = Time.get_ticks_usec()
	ResourceLoader.load(path, "", ResourceLoader.CACHE_MODE_IGNORE)
	return {
		"triangles": record.count,
		"work_ms": worked / 1000.0,
		"load_ms": (Time.get_ticks_usec() - start) / 1000.0,
		"bytes": record.bytes(),
		"bytes_a_triangle": float(record.bytes()) / record.count,
		"file_bytes": FileAccess.get_file_as_bytes(path).size()
	}


## The outdoor material of the game (a ShaderMaterial) with the textures of the model.
func _dress(thing: Dictionary) -> void:
	const HOME := "/home/user/GameStudio/assets/art/shaders/"
	var code := FileAccess.get_file_as_string(HOME + "kit_surface.gdshader")
	var fade := FileAccess.get_file_as_string(HOME + "far_fade.gdshaderinc")
	code = code.replace('#include "res://assets/art/shaders/far_fade.gdshaderinc"', fade)
	code = code.replace("global uniform float street_drying;", "uniform float street_drying;")
	var shader := Shader.new()
	shader.code = code
	var dull := Image.create_empty(1, 1, false, Image.FORMAT_RGB8)
	dull.fill(Color(1.0, 0.85, 0.0))
	var mesh: ArrayMesh = thing.mesh
	for i in mesh.get_surface_count():
		var old := mesh.surface_get_material(i) as BaseMaterial3D
		var paint := ShaderMaterial.new()
		paint.shader = shader
		paint.set_shader_parameter(&"albedo_atlas", old.albedo_texture)
		paint.set_shader_parameter(&"normal_atlas", old.normal_texture)
		paint.set_shader_parameter(&"orm_atlas", ImageTexture.create_from_image(dull))
		mesh.surface_set_material(i, paint)
