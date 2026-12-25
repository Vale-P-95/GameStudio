# PROTOTYPE - NOT FOR PRODUCTION
## Test bench: the same shot drawn by the clusters, by the dense mesh or by the engine's own levels
## of detail, one image a frame, with what the card counted. See README.md for the arguments.
extends Node3D

const FIELD_OF_VIEW := 50.0
const SETTLE := 3

var _args := {
	"mode": "clusters",
	"data": "/home/user/tools/data/grappoli",
	"pack": "arco",
	"out": "/tmp/grappoli",
	"from": "9.0",
	"to": "2.0",
	"frames": "1",
	"turn": "22",
	"height": "1.55",
	"error": "1.0",
	"shadow_error": "3.0",
	"copies": "1",
	"debug": "0",
	"hide": "1",
	"cone": "1",
	"magenta": "0",
	"shadows": "1",
	"settle": "1",
	"pops": "0",
	"look_away": "0",
}
var _camera := Camera3D.new()
var _environment := WorldEnvironment.new()
var _clusters: ClusterGeometry
var _middle := Vector3.ZERO


func _ready() -> void:
	for word in OS.get_cmdline_user_args():
		var pair := word.split("=", true, 1)
		if pair.size() == 2 and _args.has(pair[0]):
			_args[pair[0]] = pair[1]
	DirAccess.make_dir_recursive_absolute(_args.out)
	_light()
	add_child(_camera)
	_camera.fov = FIELD_OF_VIEW
	_camera.near = 0.05
	_camera.far = 400.0
	_camera.current = true
	if _args.mode == "cycle":
		_cycle.call_deferred()
		return
	if _args.mode == "clusters":
		_show_clusters()
	else:
		_show_dense(_args.mode == "engine")
	_run.call_deferred()


func _run() -> void:
	var frames := int(_args.frames)
	var rows := PackedStringArray()
	_aim(0.0)
	for i in SETTLE:
		await RenderingServer.frame_post_draw
	for frame in frames:
		var before := _camera.position
		_aim(float(frame) / maxi(1, frames - 1))
		if _args.pops == "1" and _clusters != null:
			# The new view with the detail of the old one: against the next image, only the pop.
			_clusters.judge_from = before
			await RenderingServer.frame_post_draw
			_save("%s/%03d_old.png" % [_args.out, frame])
			_clusters.judge_from = Vector3.INF
		for i in int(_args.settle):
			await RenderingServer.frame_post_draw
		_save("%s/%03d.png" % [_args.out, frame])
		var row := {"frame": frame, "distance": _camera.position.distance_to(_middle)}
		if _clusters != null:
			var picked := _clusters.chosen()
			row["camera"] = picked[0]
			row["shadows"] = picked[1]
		else:
			var view := get_viewport().get_viewport_rid()
			row["triangles"] = RenderingServer.viewport_get_render_info(
				view,
				RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE,
				RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME
			)
			# All the cascades together.
			row["shadow_triangles"] = RenderingServer.viewport_get_render_info(
				view,
				RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW,
				RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME
			)
		rows.append(JSON.stringify(row))
	var file := FileAccess.open(_args.out + "/numbers.jsonl", FileAccess.WRITE)
	file.store_string("\n".join(rows) + "\n")
	file.close()
	get_tree().quit()


## Loads and drops everything a few times: the memory of the card must come back to where it was.
func _cycle() -> void:
	for turn in 5:
		for i in SETTLE:
			await RenderingServer.frame_post_draw
		_print_memory("empty, turn %d" % turn)
		_show_clusters()
		_aim(0.0)
		for i in SETTLE:
			await RenderingServer.frame_post_draw
		_print_memory("loaded, turn %d" % turn)
		_clusters.free()
		_clusters = null
		_environment.compositor = null
	get_tree().quit()


func _print_memory(moment: String) -> void:
	var texture := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED)
	var buffer := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED)
	print("%s: textures %d, buffers %d bytes" % [moment, texture, buffer])


func _save(path: String) -> void:
	get_viewport().get_texture().get_image().save_png(path)


## Equal steps in the logarithm of the distance: the same growth on screen every frame.
func _aim(along: float) -> void:
	var from := float(_args.from)
	var away := from * pow(float(_args.to) / from, along)
	var turn := deg_to_rad(float(_args.turn))
	_middle = Vector3(0.05, float(_args.height), 0.0)
	_camera.position = _middle + Vector3(sin(turn), 0.06, cos(turn)).normalized() * away
	var target := _middle if _args.look_away == "0" else _camera.position * 2.0 - _middle
	_camera.look_at(target + (Vector3.DOWN * 1.2 if _args.look_away == "1" else Vector3.ZERO))


func _light() -> void:
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-38, 58, 0)
	sun.light_energy = 2.4
	sun.light_color = Color(1.0, 0.93, 0.82)
	sun.shadow_enabled = _args.shadows == "1"
	sun.directional_shadow_max_distance = 40.0
	sun.shadow_bias = 0.03
	sun.shadow_normal_bias = 1.0
	add_child(sun)
	var world := Environment.new()
	world.background_mode = Environment.BG_COLOR
	world.background_color = Color(0.55, 0.62, 0.72)
	world.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.ambient_light_color = Color(0.62, 0.72, 0.9)
	world.ambient_light_energy = 0.55
	if _args.magenta == "1":
		world.background_color = Color(1, 0, 1)
	_environment.environment = world
	add_child(_environment)
	if _args.magenta != "1":
		var ground := MeshInstance3D.new()
		var plane := PlaneMesh.new()
		plane.size = Vector2(300, 300)
		ground.mesh = plane
		var soil := StandardMaterial3D.new()
		soil.albedo_color = Color(0.33, 0.34, 0.24)
		soil.roughness = 1.0
		ground.material_override = soil
		add_child(ground)


func _places() -> Array[Transform3D]:
	var places: Array[Transform3D] = [Transform3D.IDENTITY]
	for i in range(1, int(_args.copies)):
		# A colonnade going away, every one turned and sized its own way.
		var side := -1.0 if i % 2 == 1 else 1.0
		var basis := Basis(Vector3.UP, i * 1.3).scaled(Vector3.ONE * (0.8 + 0.1 * (i % 5)))
		places.append(Transform3D(basis, Vector3(side * 4.5, 0.0, -5.0 * ((i + 1) / 2))))
	return places


func _show_clusters() -> void:
	var asset := ClusterAsset.open(_args.data + "/%s.grap" % _args.pack)
	if asset == null:
		get_tree().quit(1)
		return
	var paint := ShaderMaterial.new()
	paint.shader = preload("res://stone_clusters.gdshader")
	paint.set_shader_parameter(&"debug_view", int(_args.debug))
	var shape := ShaderMaterial.new()
	shape.shader = preload("res://cluster_shadow.gdshader")
	_clusters = ClusterGeometry.new()
	_clusters.pixel_error = float(_args.error)
	_clusters.shadow_pixel_error = float(_args.shadow_error)
	_clusters.skip_hidden = _args.hide == "1"
	_clusters.skip_facing_away = _args.cone == "1"
	add_child(_clusters)
	_clusters.watch_depth(_environment)
	_clusters.show_asset(asset, _places(), paint, shape)
	print(
		"asset %d bytes, working memory %d bytes, dispatches a frame %d"
		% [asset.bytes_on_disk(), _clusters.working_bytes(), 2 * (asset.depth + 1)]
	)


func _show_dense(own_levels: bool) -> void:
	var file := FileAccess.open(_args.data + "/arco.dense", FileAccess.READ)
	var vertices := file.get_32()
	var indices := file.get_32()
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = file.get_buffer(vertices * 12).to_vector3_array()
	arrays[Mesh.ARRAY_NORMAL] = file.get_buffer(vertices * 12).to_vector3_array()
	arrays[Mesh.ARRAY_TANGENT] = file.get_buffer(vertices * 16).to_float32_array()
	arrays[Mesh.ARRAY_TEX_UV] = file.get_buffer(vertices * 8).to_vector2_array()
	arrays[Mesh.ARRAY_COLOR] = file.get_buffer(vertices * 16).to_color_array()
	arrays[Mesh.ARRAY_INDEX] = file.get_buffer(indices * 4).to_int32_array()
	var mesh: ArrayMesh
	if own_levels:
		# What the importer of the engine does with a scene.
		var importer := ImporterMesh.new()
		importer.add_surface(Mesh.PRIMITIVE_TRIANGLES, arrays)
		importer.generate_lods(60.0, 25.0, [])
		print("levels of the engine: %d" % importer.get_surface_lod_count(0))
		mesh = importer.get_mesh()
	else:
		mesh = ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var paint := ShaderMaterial.new()
	paint.shader = preload("res://stone_dense.gdshader")
	paint.set_shader_parameter(&"debug_view", int(_args.debug))
	for place in _places():
		var node := MeshInstance3D.new()
		node.mesh = mesh
		node.material_override = paint
		node.transform = place
		add_child(node)
