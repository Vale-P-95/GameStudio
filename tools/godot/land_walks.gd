## Walks a straight line through a land and finds by itself what changes all at once: a level of
## detail that swaps without a change-over, a thing that appears.
## Usage: godot --path . --fixed-fps 30 --resolution 1280x720 res://tools/godot/land_walks.tscn -- \
##   <out_dir> <land> <x,y,z> <x,y,z> <hour> [frames] [words]
##   <out_dir> <land> path:<name> <from metre> <hour> [frames] [words]
##   <out_dir> <land> all [words]
## Two points are the eye and what it looks at, y in metres above the ground; a path of the
## layout is followed at the height of the game camera; `all` does every walk of the land in
## walks.json, loading it once. Words:
##   speed=<m/s>    1.8 if absent (a walk); 6 is the run of Wren; 0 stands still
##   turn=<deg/s>   turns the camera meanwhile
##   back           follows the path from its end
##   noblend        the levels of detail swap at once, as before LevelBlend
##   nojpg          keeps no pictures
##   who            names the things that change level at each jump
## Writes walk_<frame>.jpg and report.json, and prints one line for each sudden change: frame,
## place in the picture, how strong (0 to 255). A frame with many of them is a jump; the last
## line counts them. walks.py runs all the lands and writes the table.
##
## How it tells a jump from the walk: each picture is reduced to the mean colour of squares of
## 32 pixels (at 1280). While one walks a square changes a little at every frame; a jump is one
## step much larger than the two before and the two after it.
extends Node

const FPS := 30.0
const WALK := 1.8
## Height of the camera of the game over the feet of Wren, and how far ahead it looks (m).
const EYE := 2.1
const AHEAD := 9.0
## Squares in which the width of the picture is divided, more or less: 32 pixels at 1280.
const SQUARES := 40
const WALKS := "res://tools/godot/walks.json"
## Frames drawn before a walk begins: the first ones are still missing things.
## The light of the painted sky is worked out in ten of them, and then comes all at once.
const SETTLING := 16
## Smallest step of a square that counts (0 to 255), and how many times its neighbours'.
const FAINT := 2.5
const TIMES := 3.0
## Squares of one frame that make a jump.
const CROWD := 12

var _world: StillmereWorld
var _camera: Camera3D
var _line := PackedVector2Array()
var _from: Vector3
var _to: Vector3
var _along := 0.0
var _halvings := 5


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	_camera = Camera3D.new()
	_camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_camera.far = 4000.0
	_camera.fov = 65.0
	add_child(_camera)
	_camera.current = true
	_world = load("res://src/levels/%s/%s_world.tscn" % [args[1], args[1]]).instantiate()
	_world.with_player = false
	_world.show_poi_labels = false
	add_child(_world)
	_calm_the_ground()
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "CanvasLayer", true, false):
		(node as CanvasLayer).hide()
	get_tree().paused = false
	var cycle := _world.get_node("DayNightCycle") as DayNightCycle
	cycle.day_minutes = 0.0
	# In its first frames the cycle reads its file and goes to the hour of the land: only after
	# that does it keep the hour of the walk.
	for i in 3:
		await get_tree().process_frame
	cycle.holding = true
	if args[2] == "all":
		var walks: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(WALKS))[args[1]]
		for walk: String in walks:
			var line := PackedStringArray()
			for word: Variant in walks[walk]:
				line.append(str(int(word)) if word is float else str(word))
			await _walk(args[0].path_join(walk), line + args.slice(3))
	else:
		await _walk(args[0], args.slice(2))
	# The teardown of a land takes minutes on a software renderer: leave at once.
	OS.kill(OS.get_process_id())


## One walk: `line` is a way of two words, the hour, the frames and the other words.
func _walk(out: String, line: PackedStringArray) -> void:
	DirAccess.make_dir_recursive_absolute(out)
	var words := _words(line)
	var cycle := _world.get_node("DayNightCycle") as DayNightCycle
	cycle.time_of_day = line[2].to_float()
	cycle.apply()
	_set_way(line, words)
	var blend: LevelBlend = null
	for node in _world.get_children():
		if node is LevelBlend:
			blend = node
			blend.enabled = not words.has("noblend")
			blend.changes = 0
	_place(0.0, 0.0)
	for i in SETTLING:
		await get_tree().process_frame
	for ring in _world.ground.grass:
		ring.finish()
	await get_tree().process_frame
	var squares: Array[PackedByteArray] = []
	var eyes := PackedVector3Array()
	# Pipelines made while drawing: each is a stop the first time one walks there.
	var made: Dictionary[int, int] = {}
	var known := _pipelines()
	var costs := {"draws": 0.0, "triangles": 0.0, "objects": 0.0}
	var across := get_viewport().get_visible_rect().size.x as int
	_halvings = maxi(roundi(log(across / float(SQUARES)) / log(2.0)), 1)
	across = across >> _halvings
	var speed := float(words.get("speed", WALK))
	var count := line[3].to_int() if line.size() > 3 else 90
	for i in count:
		_place(speed * i / FPS, float(words.get("turn", 0.0)) * i / FPS)
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var picture := get_viewport().get_texture().get_image()
		if not words.has("nojpg"):
			picture.save_jpg("%s/walk_%03d.jpg" % [out, i], 0.92)
		squares.append(_squares(picture, _halvings))
		eyes.append(_camera.global_position)
		_add_costs(costs, count)
		if _pipelines() > known:
			made[i] = _pipelines() - known
			known += made[i]
	print("== %s" % out.get_file())
	var report := _report(squares, across)
	report["costs"] = costs
	report["pipelines"] = made
	report["video_mb"] = Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0
	report["blended"] = blend.changes if blend != null else 0
	if words.has("who"):
		_name_the_guilty(report, eyes)
	var file := FileAccess.open("%s/report.json" % out, FileAccess.WRITE)
	file.store_string(JSON.stringify(report))
	file.close()
	print("mean of a frame: %s" % costs)
	print("pipelines made while walking, by frame: %s" % made)


static func _words(args: PackedStringArray) -> Dictionary[String, String]:
	var words: Dictionary[String, String] = {}
	for word in args.slice(3):
		words[word.get_slice("=", 0)] = word.get_slice("=", 1) if "=" in word else ""
	return words


## Software Vulkan (lavapipe) is unstable with anisotropy on the ground arrays.
func _calm_the_ground() -> void:
	if RenderingServer.get_video_adapter_type() != RenderingDevice.DEVICE_TYPE_CPU:
		return
	var ground: Shader = _world.terrain.material.shader_override
	if ground != null:
		ground.code = ground.code.replace("_mipmap_anisotropic", "_mipmap")


func _set_way(args: PackedStringArray, words: Dictionary[String, String]) -> void:
	_line.clear()
	if not args[0].begins_with("path:"):
		_from = _above(_world, args[0])
		_to = _above(_world, args[1])
		return
	_line = StillmereLevels.path_points(_world.layout.paths()[args[0].trim_prefix("path:")])
	if words.has("back"):
		_line.reverse()
	_along = args[1].to_float()


## Puts the camera `walked` metres along its way, turned by `turn` degrees.
func _place(walked: float, turn: float) -> void:
	if _line.is_empty():
		_camera.look_at_from_position(_from, _to)
		_camera.global_position = _from + (_to - _from).normalized() * walked
	else:
		var here := _on_line(_along + walked)
		var there := _on_line(_along + walked + AHEAD)
		_camera.look_at_from_position(here, there + Vector3.DOWN * 0.7)
	_camera.rotate_y(deg_to_rad(turn))


## The eye at a metre of the path. The ground is averaged: a step is not a jump of the picture.
func _on_line(metre: float) -> Vector3:
	var at := _spot(metre)
	var height := 0.0
	for i in range(-3, 4):
		var near := _spot(metre + i * 0.6)
		height += _floor_at(near) / 7.0
	return Vector3(at.x, height + EYE, at.y)


func _spot(metre: float) -> Vector2:
	var left := maxf(metre, 0.0)
	for i in _line.size() - 1:
		var length := _line[i].distance_to(_line[i + 1])
		if left <= length:
			return _line[i].lerp(_line[i + 1], left / maxf(length, 0.001))
		left -= length
	return _line[-1] + (_line[-1] - _line[-2]).normalized() * left


## Ground, water, or the deck and the stairs over them: what the feet would touch.
func _floor_at(at: Vector2) -> float:
	var ground := _world.height_at(at.x, at.y)
	var ray := PhysicsRayQueryParameters3D.create(
		Vector3(at.x, ground + 3.0, at.y),
		Vector3(at.x, ground - 1.0, at.y),
		StillmereWorld.LAYER_WORLD
	)
	var hit := _world.get_world_3d().direct_space_state.intersect_ray(ray)
	return maxf(ground, hit["position"].y if hit.has("position") else ground)


static func _pipelines() -> int:
	var sum := 0
	for monitor: int in [
		Performance.PIPELINE_COMPILATIONS_MESH,
		Performance.PIPELINE_COMPILATIONS_SURFACE,
		Performance.PIPELINE_COMPILATIONS_DRAW,
	]:
		sum += int(Performance.get_monitor(monitor))
	return sum


static func _add_costs(costs: Dictionary, frames: int) -> void:
	for pair: Array in [
		["draws", RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME],
		["triangles", RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME],
		["objects", RenderingServer.RENDERING_INFO_TOTAL_OBJECTS_IN_FRAME],
	]:
		costs[pair[0]] += float(RenderingServer.get_rendering_info(pair[1])) / frames


## Beside each jump, the things whose border between two levels the camera has just crossed.
func _name_the_guilty(report: Dictionary, eyes: PackedVector3Array) -> void:
	var nodes: Array[Node] = _world.find_children("*", "GeometryInstance3D", true, false)
	var borders := LevelBlend.switches_of(nodes)
	for jump: Dictionary in report["jumps"]:
		var frame: int = jump["frame"]
		var names := PackedStringArray()
		for border in borders:
			var before := eyes[frame - 1].distance_to(border.at) >= border.distance
			if before != (eyes[frame].distance_to(border.at) >= border.distance):
				names.append(
					(
						"%s/%s at %.0f m"
						% [border.near[0].get_parent().name, border.near[0].name, border.distance]
					)
				)
		jump["who"] = names
		print("frame %d: %s" % [frame, ", ".join(names)])


func _above(world: StillmereWorld, words: String) -> Vector3:
	var at := words.split_floats(",")
	return Vector3(at[0], at[1] + world.height_at(at[0], at[2]), at[2])


## The mean colour of the squares of a picture, three bytes each.
static func _squares(picture: Image, halvings: int) -> PackedByteArray:
	var side := 1 << halvings
	var width := picture.get_width() / side * side
	var height := picture.get_height() / side * side
	picture.crop(width, height)
	picture.convert(Image.FORMAT_RGB8)
	for i in halvings:
		picture.shrink_x2()
	return picture.get_data().slice(0, width / side * (height / side) * 3)


## The largest change of the three colours of each square between two pictures.
static func _steps(a: PackedByteArray, b: PackedByteArray) -> PackedInt32Array:
	var steps := PackedInt32Array()
	for i in range(0, a.size(), 3):
		var step := 0
		for c in 3:
			step = maxi(step, absi(a[i + c] - b[i + c]))
		steps.append(step)
	return steps


## The jumps of a walk: [frame, square, strength].
static func jumps(squares: Array[PackedByteArray]) -> Array[PackedInt32Array]:
	var steps: Array[PackedInt32Array] = []
	for i in squares.size() - 1:
		steps.append(_steps(squares[i], squares[i + 1]))
	var found: Array[PackedInt32Array] = []
	for i in range(2, steps.size() - 2):
		for s in steps[i].size():
			var around := [steps[i - 2][s], steps[i - 1][s], steps[i + 1][s], steps[i + 2][s]]
			around.sort()
			if steps[i][s] > FAINT and steps[i][s] > TIMES * around[2] + 0.5:
				found.append(PackedInt32Array([i + 1, s, steps[i][s]]))
	return found


func _report(squares: Array[PackedByteArray], across: int) -> Dictionary:
	var by_frame: Dictionary[int, int] = {}
	var force: Dictionary[int, int] = {}
	for jump in jumps(squares):
		by_frame[jump[0]] = by_frame.get(jump[0], 0) + 1
		force[jump[0]] = force.get(jump[0], 0) + jump[2]
		var x := jump[1] % across << _halvings
		var y := jump[1] / across << _halvings
		print("change frame %d at (%d, %d) strength %d" % [jump[0], x, y, jump[2]])
	var crowded := by_frame.keys().filter(func(f: int) -> bool: return by_frame[f] >= CROWD)
	for frame: int in crowded:
		print("JUMP frame %d: %d squares" % [frame, by_frame[frame]])
	print("walk of %d frames: %d jumps" % [squares.size(), crowded.size()])
	var strongest := by_frame.keys()
	strongest.sort_custom(func(a: int, b: int) -> bool: return force[a] > force[b])
	var total := 0
	for frame: int in force:
		total += force[frame]
	var worst: Array[Dictionary] = []
	for frame: int in strongest.slice(0, 12):
		worst.append({"frame": frame, "squares": by_frame[frame], "force": force[frame]})
	return {
		"frames": squares.size(),
		"crowded": crowded.size(),
		"force": total,
		"jumps": worst,
	}
