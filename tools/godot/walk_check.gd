## Walks a straight line through a land and finds by itself what changes all at once: a level of
## detail that swaps without a change-over, a thing that appears.
## Usage: godot --path . --fixed-fps 30 --resolution 1280x720 res://tools/godot/walk_check.tscn -- \
##   <out_dir> <land> <x,y,z> <x,y,z> <hour> [frames]
## The two points are the eye and what it looks at, y in metres above the ground. The walk is at
## STEP metres a frame toward the second one. Writes walk_<frame>.jpg and prints one line for each
## sudden change: frame, place in the picture, how strong (0 to 255). A frame with many of them is
## a jump; the last line counts them.
##
## How it tells a jump from the walk: each picture is reduced to the mean colour of squares of
## 32 pixels. While one walks a square changes a little at every frame; a jump is one step much
## larger than the two before and the two after it.
extends Node

const STEP := 0.06
const HALVINGS := 5
## Smallest step of a square that counts (0 to 255), and how many times its neighbours'.
const FAINT := 2.5
const TIMES := 3.0
## Squares of one frame that make a jump.
const CROWD := 12


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0]
	DirAccess.make_dir_recursive_absolute(out)
	var camera := Camera3D.new()
	camera.far = 4000.0
	camera.fov = 65.0
	add_child(camera)
	camera.current = true
	var world: StillmereWorld = (
		load("res://src/levels/%s/%s_world.tscn" % [args[1], args[1]]).instantiate()
	)
	world.with_player = false
	world.show_poi_labels = false
	add_child(world)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "CanvasLayer", true, false):
		(node as CanvasLayer).hide()
	get_tree().paused = false
	var from := _above(world, args[2])
	var to := _above(world, args[3])
	var ahead := (to - from).normalized() * STEP
	camera.look_at_from_position(from, to)
	for i in 3:
		await get_tree().process_frame
	var cycle := world.get_node("DayNightCycle") as DayNightCycle
	cycle.day_minutes = 0.0
	cycle.time_of_day = args[4].to_float()
	cycle.apply()
	cycle.holding = true
	for ring in world.ground.grass:
		ring.finish()
	var squares: Array[PackedByteArray] = []
	var across := 1
	for i in args[5].to_int() if args.size() > 5 else 90:
		camera.global_position = from + ahead * i
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var picture := get_viewport().get_texture().get_image()
		picture.save_jpg("%s/walk_%03d.jpg" % [out, i], 0.97)
		squares.append(_squares(picture))
		across = picture.get_width() >> HALVINGS
	_report(squares, across)
	get_tree().quit()


func _above(world: StillmereWorld, words: String) -> Vector3:
	var at := words.split_floats(",")
	return Vector3(at[0], at[1] + world.height_at(at[0], at[2]), at[2])


## The mean colour of the squares of a picture, three bytes each.
static func _squares(picture: Image) -> PackedByteArray:
	var side := 1 << HALVINGS
	var width := picture.get_width() / side * side
	var height := picture.get_height() / side * side
	picture.crop(width, height)
	picture.convert(Image.FORMAT_RGB8)
	for i in HALVINGS:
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


func _report(squares: Array[PackedByteArray], across: int) -> void:
	var by_frame: Dictionary[int, int] = {}
	for jump in jumps(squares):
		by_frame[jump[0]] = by_frame.get(jump[0], 0) + 1
		var x := jump[1] % across << HALVINGS
		var y := jump[1] / across << HALVINGS
		print("change frame %d at (%d, %d) strength %d" % [jump[0], x, y, jump[2]])
	var crowded := by_frame.keys().filter(func(f: int) -> bool: return by_frame[f] >= CROWD)
	for frame: int in crowded:
		print("JUMP frame %d: %d squares" % [frame, by_frame[frame]])
	print("walk of %d frames: %d jumps" % [squares.size(), crowded.size()])
