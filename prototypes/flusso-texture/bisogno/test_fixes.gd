# PROTOTYPE - NOT FOR PRODUCTION
extends SceneTree
## Headless tests of the defects found by the reviews.
## Run: godot --headless --path . -s test_fixes.gd      (exit code 1 when something fails)

const Shapes := preload("shapes.gd")
const TestScene := preload("test_scene.gd")

var _failed := 0
var _world := Node3D.new()
var _camera := Camera3D.new()
var _textures: Dictionary[String, Texture2D] = {}


func _initialize() -> void:
	await process_frame
	root.add_child(_world)
	root.add_child(_camera)
	for test: Callable in [
		_bias_of_temporal, _camera_offset, _vertex_read, _instance_uniform, _nested_include,
		_unloaded_land, _nodes_come_and_go, _spawned_later, _thread_same_answer, _thread_is_fast,
		_thread_and_freed_nodes,
	]:
		var before := _failed
		test.call()
		print("%s  %s" % ["ok  " if _failed == before else "FAIL", test.get_method()])
		for child in _world.get_children():
			child.free()
		_camera.transform = Transform3D()
	print("FAILED: %d" % _failed if _failed else "all passed")
	quit(1 if _failed else 0)


func _check(good: bool, what: String) -> void:
	if not good:
		_failed += 1
		print("      ", what)


func _need() -> SceneNeed:
	var need := SceneNeed.new()
	need.height = 1440.0
	return need


func _body(path: String, at: Vector3, mesh: Mesh = null) -> MeshInstance3D:
	var body := MeshInstance3D.new()
	body.mesh = mesh if mesh != null else Shapes.quad(Vector2(2.0, 2.0), Vector2.ONE, 2)
	var material := StandardMaterial3D.new()
	if not _textures.has(path):
		_textures[path] = TestScene.texture(path)
	material.albedo_texture = _textures[path]
	body.material_override = material
	body.position = at
	_world.add_child(body)
	return body


func _bias_of_temporal() -> void:
	var window := root as Viewport
	window.scaling_3d_scale = 0.67
	var scale := log(0.67) / log(2.0)
	window.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR
	_check(absf(NeededLevel.viewport_bias(window) - scale) < 0.001, "FSR 1 has no half level")
	window.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR2
	_check(absf(NeededLevel.viewport_bias(window) - scale + 0.5) < 0.001, "FSR 2 counts as TAA")
	window.use_taa = true
	_check(absf(NeededLevel.viewport_bias(window) - scale + 0.5) < 0.001, "not twice with TAA")
	window.use_taa = false
	window.scaling_3d_scale = 1.0
	window.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR


func _camera_offset() -> void:
	var need := _need()
	_body("res://side.png", Vector3(4.2, 1.0, -2.0))
	_camera.position = Vector3(4.0, 1.0, 0.0)
	var moved: Dictionary = need.needs(_camera, _world).duplicate()
	_camera.position = Vector3.ZERO
	_camera.h_offset = 4.0
	_camera.v_offset = 1.0
	var shifted := need.needs(_camera, _world)
	_check(moved.size() == 1 and shifted == moved, "offset %s, moved %s" % [shifted, moved])
	# A turn of the camera takes the offset eye along.
	var ahead := need.poses(_camera, Vector3.ZERO, Vector3(0.0, PI, 0.0), 1.0)
	_check(ahead[2].position().distance_to(Vector3(-4.0, 1.0, 0.0)) < 0.001, "half a turn: %s" % ahead[2].position())
	_camera.h_offset = 0.0
	_camera.v_offset = 0.0


func _shader_level(code: String, path := "") -> float:
	var shader := Shader.new()
	if path != "":
		shader.take_over_path(path)
	shader.code = "shader_type spatial;\nuniform sampler2D map : filter_linear_mipmap;\n" + code
	var material := ShaderMaterial.new()
	material.shader = shader
	material.set_shader_parameter("map", TestScene.texture("res://map.png"))
	var body := _body("res://unused.png", Vector3(0.0, 0.0, -20.0))
	body.material_override = material
	var level: float = _need().needs(_camera, _world).get("res://map.png", INF)
	body.free()
	return level


func _vertex_read() -> void:
	_check(_shader_level("void fragment() { ALBEDO = texture(map, UV).rgb; }") > 1.0, "in fragment(): by distance")
	_check(_shader_level("void vertex() { if (UV.x > 0.0) { VERTEX.y += 1.0; } VERTEX.y += texture(map, UV).r; }\nvoid fragment() { ALBEDO = texture(map, UV).rgb; }") == 0.0, "in vertex(): level 0")


func _instance_uniform() -> void:
	_check(_shader_level("instance uniform float k = 4.0;\nvoid fragment() { ALBEDO = texture(map, UV * k).rgb; }") == 0.0, "scale of the instance: unknown, level 0")


func _nested_include() -> void:
	var folder := "user://inc/sub/deep"
	DirAccess.make_dir_recursive_absolute(folder)
	_write("user://inc/sub/outer.gdshaderinc", "#include \"deep/inner.gdshaderinc\"\n")
	_write(folder + "/inner.gdshaderinc", "vec3 pick(vec2 at) { return textureLod(map, at, 0.0).rgb; }\n")
	_check(_shader_level("#include \"sub/outer.gdshaderinc\"\nvoid fragment() { ALBEDO = pick(UV) + texture(map, UV).rgb; }", "user://inc/a.gdshader") == 0.0, "read inside a nested relative include")


func _write(path: String, text: String) -> void:
	FileAccess.open(path, FileAccess.WRITE).store_string(text)


## A land that goes away leaves neither meshes nor groups nor paths.
func _unloaded_land() -> void:
	for how: String in ["forget", "just freed"]:
		MeshClusters.forget()
		var need := _need()
		var land := Node3D.new()
		_world.add_child(land)
		var meshes: Array[WeakRef] = []
		for i in 5:
			var body := _body("res://land%d.png" % i, Vector3(i, 0, -9))
			body.reparent(land)
			meshes.append(weakref(body.mesh))
		var stays := _body("res://stays.png", Vector3(0, 0, -9))
		need.needs(_camera, _world)
		_check(need.paths().size() == 6 and MeshClusters.kept() == 6, "six before")
		if how == "forget":
			need.forget(land)
		land.free()
		_check(meshes.all(func(mesh: WeakRef) -> bool: return mesh.get_ref() == null), how + ": no mesh kept alive")
		need.begin(need.poses(_camera))
		need.step(0)
		_check(need.paths() == ["res://stays.png"] and need.size() == Vector2i(1, 1), how + ": paths %s" % [need.paths()])
		_check(MeshClusters.kept() == 1, how + ": %d groups kept" % MeshClusters.kept())
		need.forget()
		stays.free()
		MeshClusters.prune()
		_check(need.paths().is_empty() and MeshClusters.kept() == 0, how + ": empty after forget()")


## Adding and removing one at a time gives what refresh() gives.
func _nodes_come_and_go() -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = 5
	var need := _need()
	need.refresh(_world)
	var there: Array[MeshInstance3D] = []
	for i in 300:
		if there.size() > 10 and dice.randf() < 0.45:
			var gone: MeshInstance3D = there.pop_at(dice.randi() % there.size())
			need.remove(gone)
			gone.free()
		else:
			var body := _body("res://p%d.png" % (dice.randi() % 40), Vector3(dice.randf_range(-20, 20), 0, dice.randf_range(-40, 0)))
			there.append(body)
			need.add(body)
		if i % 29 == 0 or i == 299:
			need.begin(need.poses(_camera))
			need.step(0)
			var whole := _need()
			_check(need.levels == whole.needs(_camera, _world), "same as refresh() after %d changes" % i)
			var a := need.paths()
			var b := whole.paths()
			a.sort()
			b.sort()
			_check(a == b and need.size() == whole.size(), "same paths")
	var kept := there[0]
	(kept.material_override as StandardMaterial3D).albedo_texture = TestScene.texture("res://changed.png")
	need.add(kept)
	need.begin(need.poses(_camera))
	need.step(0)
	_check(need.paths().has("res://changed.png"), "add() again reads a new material")
	need.add(kept)
	need.remove(kept)
	need.step(0)
	_check(not need.paths().has("res://changed.png"), "remove() wins over an add() not read yet")


## Hooked to the tree, which tells of a node before its script has given it a material.
func _spawned_later() -> void:
	var need := _need()
	need.refresh(_world)
	node_added.connect(need.add)
	node_removed.connect(need.remove)
	var body := MeshInstance3D.new()
	_world.add_child(body)
	body.position.z = -5.0
	body.mesh = BoxMesh.new()
	var material := StandardMaterial3D.new()
	material.albedo_texture = TestScene.texture("res://spawned.png")
	body.material_override = material
	_round(need)
	_round(need)
	_check(need.levels.has("res://spawned.png"), "a node spawned after refresh() is asked for")
	body.free()
	_check(need.paths().is_empty(), "and forgotten when it leaves")
	node_added.disconnect(need.add)
	node_removed.disconnect(need.remove)


## A round over frames of a millisecond. Returns how many.
func _round(need: SceneNeed, budget := 500, lead := 0.0) -> int:
	need.begin(need.poses(_camera, Vector3(6, 0, 0), Vector3(0, 1, 0), lead))
	var frames := 1
	while not need.step(budget):
		OS.delay_usec(1000)
		frames += 1
	return frames


func _crowd(count: int) -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = 8
	var shapes: Array[Mesh] = [BoxMesh.new(), Shapes.rock(1), TorusMesh.new()]
	var materials: Array[Material] = []
	for i in 50:
		var material := StandardMaterial3D.new()
		material.albedo_texture = TestScene.texture("res://c%d.png" % i)
		materials.append(material)
	for i in count:
		var body := MeshInstance3D.new()
		body.mesh = shapes[i % 3]
		body.material_override = materials[dice.randi() % 50]
		body.position = Vector3(dice.randf_range(-90, 90), 0, dice.randf_range(-90, 90))
		_world.add_child(body)


func _thread_same_answer() -> void:
	_crowd(300)
	var need := _need()
	need.refresh(_world)
	for i in 10:
		_camera.rotation.y = i * 0.7
		_round(need, 300, 0.5)
		var threaded := need.levels
		need.begin(need.poses(_camera, Vector3(6, 0, 0), Vector3(0, 1, 0), 0.5))
		need.step(0)
		_check(threaded == need.levels and not threaded.is_empty(), "thread and main thread agree, view %d" % i)


func _thread_is_fast() -> void:
	_crowd(2000)
	var need := _need()
	need.refresh(_world)
	_round(need, 500, 0.5)
	# Counted in work of the main thread, not in time, so that a busy machine does not matter.
	var steps := 0
	need.begin(need.poses(_camera, Vector3(6, 0, 0), Vector3(0, 1, 0), 0.5))
	while need._task < 0:
		_check(not need.step(500), "the sums are not done here")
		steps += 1
	_check(steps <= 20, "2000 objects: %d steps of 0.5 ms on the main thread" % steps)
	need.step(0)


## Nodes, and the whole SceneNeed, may go away while the task runs.
func _thread_and_freed_nodes() -> void:
	_crowd(1000)
	var need := _need()
	need.refresh(_world)
	need.begin(need.poses(_camera, Vector3(6, 0, 0), Vector3(0, 1, 0), 0.5))
	while need._task < 0:
		need.step(500)
	for child in _world.get_children():
		if child.get_index() % 2 == 0:
			need.remove(child)
		child.free()
	_body("res://new.png", Vector3(0, 0, -5))
	need.add(_world.get_child(0))
	while not need.step(500):
		OS.delay_usec(500)
	_round(need)
	_round(need)
	_check(need.paths() == ["res://new.png"] and need.levels.keys() == ["res://new.png"], "only the new one: %s" % [need.levels])
	_crowd(1000)
	need.refresh(_world)
	need.begin(need.poses(_camera))
	while need._task < 0:
		need.step(500)
	need = null
