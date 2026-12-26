## Proves that TextureReach changes the video memory and not the picture. At each view of the land
## it draws the same still frame three times: with the far textures small, with all of them whole,
## and whole again, which gives the noise of the drawing itself. Then it runs between the views and
## counts the frames in which a texture was coarser than the camera could tell. A view may also be
## the name of a texture, with its extension: a model that shows it is then drawn alone from the
## nearest place where the texture is still small, which is where a mistake would show.
## With WEIGH=1 it only says how much each view keeps on the card at 2560x1440.
##
## Usage (software drawing is enough for pictures and memory, not for times):
##   SCREEN=2560x1440 tools/godot/model_lab/godot_forward.sh --fixed-fps 60 --path . \
##     res://tools/godot/verify_texture_reach.tscn -- <out_dir> [view,view...]
extends Node

const Shots := preload("res://tools/godot/stillmere_shots.gd")
const MB := 1048576.0
## Metres a second of the run between two views: faster than Wren's sprint.
const RUN := 9.0
## Layer that nothing in the game draws on.
const ALONE := 1 << 18

var _world: StillmereWorld
var _camera := Camera3D.new()


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	process_mode = Node.PROCESS_MODE_ALWAYS
	DirAccess.make_dir_recursive_absolute(args[0])
	# With --fixed-fps only: frames that nobody looks at are not drawn.
	RenderingServer.render_loop_enabled = false
	add_child(_camera)
	_camera.far = 4000.0
	_world = load("res://src/levels/stillmere/stillmere_world.tscn").instantiate()
	_world.show_poi_labels = false
	# WREN=0 leaves her out, for a machine with little memory.
	_world.with_player = OS.get_environment("WREN") != "0"
	add_child(_world)
	await _frames(12)
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	for layer in get_tree().root.find_children("*", "CanvasLayer", true, false):
		(layer as CanvasLayer).visible = false
	var ground := _world.terrain.material.shader_override
	if ground != null and RenderingServer.get_video_adapter_name().contains("llvmpipe"):
		# Software drawing is unstable with anisotropy on the ground arrays (cost_lens_run.gd).
		ground.code = ground.code.replace("_mipmap_anisotropic", "_mipmap")
	_camera.current = true
	var reach: TextureReach = get_node("/root/TextureReach")
	if OS.get_environment("WEIGH") != "":
		await _weigh(reach)
		OS.kill(OS.get_process_id())
	print("REACH read in %d ms, %s" % [reach.read_msec, reach.state()])
	var names: Array = Array(args[1].split(",")) if args.size() > 1 else Shots.VIEWS.keys()
	for view: String in names:
		await _settle(reach)
		if view in Shots.VIEWS:
			_go(Shots.VIEWS[view])
			await _compare(view, args[0], reach)
		else:
			await _compare_edge(view, args[0], reach)
	await _run(names.filter(func(view: String) -> bool: return view in Shots.VIEWS), reach)
	# As when the land goes away: everything whole again, then the node goes.
	reach.close()
	while is_instance_valid(reach):
		var left := reach.weight()
		await get_tree().process_frame
		if not is_instance_valid(reach):
			print("REACH closed with %.0f of %.0f MB on the card" % [left.x, left.y])
	OS.kill(OS.get_process_id())


## Only the memory of every view, as on a 2560x1440 screen whatever the window: no pictures.
func _weigh(reach: TextureReach) -> void:
	reach.screen = Vector2(2560.0, 1440.0)
	for view: String in Shots.VIEWS:
		_go(Shots.VIEWS[view])
		await _settle(reach)
		var weight := reach.weight()
		print("REACH %s: %.0f of %.0f MB" % [view, weight.x, weight.y])


func _compare(view: String, out: String, reach: TextureReach) -> void:
	get_tree().paused = true
	Engine.time_scale = 0.0
	var shots: Array[Image] = []
	var memory: Array[float] = []
	for kind: String in ["small", "whole", "again"]:
		reach.whole = kind != "small"
		reach.slowest_msec = 0
		await _settle(reach)
		shots.append(await _picture())
		memory.append(Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / MB)
	reach.whole = false
	Engine.time_scale = 1.0
	shots[0].save_jpg("%s/%s_small.jpg" % [out, view], 0.95)
	shots[1].save_jpg("%s/%s_whole.jpg" % [out, view], 0.95)
	print(
		(
			"REACH %s: textures %.0f -> %.0f MB, difference %s, noise %s"
			% [view, memory[1], memory[0], _apart(shots[0], shots[1]), _apart(shots[1], shots[2])]
		)
	)


## Draws alone a model that shows this texture, from the nearest place where its textures are
## small, and then with the same textures whole.
func _compare_edge(file: String, out: String, reach: TextureReach) -> void:
	var entry := reach.entry_of_file(file)
	var node := entry.looks[0].node if entry != null and not entry.looks.is_empty() else null
	if node == null or entry.looks[0].texels <= 0.0:
		print("REACH %s: always whole" % file)
		return
	# On a layer of its own with its other levels of detail: the camera sees nothing else.
	var layers: Dictionary[GeometryInstance3D, int] = {}
	for look in entry.looks:
		if is_instance_valid(look.node) and look.node.get_parent() == node.get_parent():
			layers[look.node] = look.node.layers
			look.node.layers = ALONE
	_camera.cull_mask = ALONE
	var middle := node.global_transform * node.get_aabb().get_center()
	var metres := 2.0
	while metres < 80.0:
		_camera.global_position = middle + Vector3(0.6, 0.2, 0.75).normalized() * metres
		_camera.look_at(middle)
		if reach.wanted(entry, TextureReach.BEHIND) > 0:
			break
		metres += 0.5
	get_tree().paused = true
	Engine.time_scale = 0.0
	await _frames(3)
	await _settle(reach)
	var level := entry.now
	var small := await _picture()
	for one: Node in layers:
		for mate in reach.entries_of(one):
			mate.fixed = true
	await _settle(reach)
	var full := await _picture()
	_camera.cull_mask = ALONE << 1
	var empty := await _picture()
	small.save_png("%s/%s_small.png" % [out, file])
	full.save_png("%s/%s_whole.png" % [out, file])
	print("REACH %s: level %d at %.1f m from its middle" % [file, level, metres])
	print("REACH %s: difference %s" % [file, _apart(small, full)])
	print("REACH %s: the model alone against nothing, %s" % [file, _apart(full, empty)])
	for one in layers:
		one.layers = layers[one]
	_camera.cull_mask = 0xFFFFF


func _go(view: Array) -> void:
	var eye: Vector3 = view[0]
	var aim: Vector3 = view[1]
	_camera.fov = view[2] if view.size() > 2 and view[2] is float else 70.0
	_camera.global_position = eye + Vector3.UP * _world.height_at(eye.x, eye.z)
	_camera.look_at(aim + Vector3.UP * _world.height_at(aim.x, aim.z))


## Waits until every texture has the level that this view asks for.
func _settle(reach: TextureReach) -> void:
	while reach.state().y + reach.state().z > 0:
		await _frames(30)
		OS.delay_msec(10)


func _picture() -> Image:
	RenderingServer.render_loop_enabled = true
	await _frames(4)
	await RenderingServer.frame_post_draw
	var image := get_viewport().get_texture().get_image()
	RenderingServer.render_loop_enabled = false
	image.convert(Image.FORMAT_RGB8)
	return image


## Largest difference of a channel (0-255) and the share of channels that differ by more than 2.
func _apart(one: Image, other: Image) -> String:
	var a := one.get_data()
	var b := other.get_data()
	if a == b:
		return "none"
	var most := 0
	var many := 0
	for i in a.size():
		var gap := absi(a[i] - b[i])
		most = maxi(most, gap)
		many += int(gap > 2)
	return "max %d, %.4f%% over 2" % [most, 100.0 * many / a.size()]


func _run(names: Array, reach: TextureReach) -> void:
	var late := 0
	var frames := 0
	var most := 0
	var peak := 0.0
	for leg in names.size() - 1:
		var from: Vector3 = Shots.VIEWS[names[leg]][0]
		var to: Vector3 = Shots.VIEWS[names[leg + 1]][0]
		var steps := int(from.distance_to(to) / RUN * 60.0)
		for step in steps:
			var at := from.lerp(to, float(step) / steps)
			_camera.global_position = Vector3(at.x, _world.height_at(at.x, at.z) + 1.7, at.z)
			# In real time, or the disk would have no time to answer.
			OS.delay_msec(12)
			await get_tree().process_frame
			var waiting := reach.state().y
			late += int(waiting > 0)
			most = maxi(most, waiting)
			frames += 1
			peak = maxf(peak, reach.weight().x)
	print("REACH run: %d frames, %d with a texture due" % [frames, late])
	print("REACH run: at most %d due together, %.0f MB kept at most" % [most, peak])
	print("REACH run: slowest texture %d ms" % reach.slowest_msec)


func _frames(count: int) -> void:
	for i in count:
		await get_tree().process_frame
