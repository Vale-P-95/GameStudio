## Looks at plants one by one while the eye comes closer, and measures how much each changes at
## its levels of detail (GradualLevels).
## Usage: godot --path . --resolution 1280x720 res://tools/godot/gradual_stage.tscn -- \
##   <out.png> <catalogue json or dressing json> [word,word]
## The kinds of the file that are plants and whose name holds one of the words. Writes a sheet,
## one row for a kind, far on the left, and prints for each kind: `cover`, the largest change of
## the share of the ground it hides from one picture to the next (%), and `tone`, that of its
## mean colour (0 to 255), with the distance where they happen.
extends Node3D

const SHOTS := 18
const SIDE := 100
const GROUND := Color("#D8B060")
const APART := 300.0


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var words := args[2].split(",") if args.size() > 2 else PackedStringArray([""])
	var camera := _set_scene()
	var stands := _place(args[1], words)
	add_child(DrawDistance.new())
	for i in 5:
		await get_tree().process_frame
	for node in get_tree().root.find_children("*", "CanvasLayer", true, false):
		(node as CanvasLayer).hide()
	get_tree().paused = false
	camera.current = true
	var sheet := Image.create(
		SHOTS * (SIDE + 2), stands.size() * (SIDE + 2), false, Image.FORMAT_RGB8
	)
	# The levels of a mesh follow the size of the pixels: farther than in metres with this lens.
	var lens := camera.get_camera_projection().x.x
	var reach := DrawDistance.reach_of(lens, get_viewport().get_texture().get_width(), 1.0)
	for i in stands.size():
		if stands[i][5]:
			stands[i][3] = float(stands[i][3]) * reach
			stands[i][4] = float(stands[i][4]) * reach
		await _walk(stands[i], camera, sheet, i)
		sheet.save_png(args[0])
	print("DONE")
	get_tree().quit()


func _set_scene() -> Camera3D:
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = GROUND
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color.WHITE
	world.environment.ambient_light_energy = 0.7
	add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-40, 30, 0)
	add_child(sun)
	RenderingServer.global_shader_parameter_set(&"wind_field", Vector4(1, 0, 0, 0))
	get_viewport().msaa_3d = Viewport.MSAA_4X
	var camera := Camera3D.new()
	camera.fov = 30.0
	add_child(camera)
	return camera


## The plants of a file, far from one another: [name, place, box, first step, last step, true
## when the steps follow the size of the pixels].
func _place(path: String, words: PackedStringArray) -> Array[Array]:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	var stands: Array[Array] = []
	var placer := ObjectPlacer.new()
	add_child(placer)
	var items := []
	var kinds: Dictionary = data.get("kinds", {})
	for kind: String in kinds:
		var info: Dictionary = kinds[kind]
		if not ObjectPlacer.is_gradual(info) or not _has(kind, words):
			continue
		var steps: Array = info.get("steps", info.get("lod", ObjectPlacer.KIT_STEPS))
		var mesh := KitLibrary.mesh(String(info["kit"]), 0)
		if mesh == null:
			print("MISSING ", kind)
			continue
		items.append({"k": kind, "x": stands.size() * APART, "z": 0.0, "yaw": 0.0})
		stands.append([kind, stands.size() * APART, mesh.get_aabb(), steps[0], steps[1], false])
	placer.build(items, kinds, func(_x: float, _z: float) -> float: return 0.0)
	var seen: Dictionary[String, bool] = {}
	for rule: Dictionary in data.get("rules", []):
		if not rule.has("bush"):
			continue
		var bush: Dictionary = rule["bush"]
		for model: String in bush["model"] if bush["model"] is Array else [bush["model"]]:
			if seen.has(model) or not _has(model, words):
				continue
			seen[model] = true
			var ends: Array = (bush["lod_ends"] as Array).slice(0, 2)
			var many := MultiMesh.new()
			many.transform_format = MultiMesh.TRANSFORM_3D
			many.mesh = TreeLibrary.mesh(model, String(bush["atlas"]), ends)
			many.instance_count = 1
			many.set_instance_transform(0, Transform3D.IDENTITY)
			var node := MultiMeshInstance3D.new()
			node.multimesh = many
			node.position.x = stands.size() * APART
			node.set_instance_shader_parameter("leaf_tint", Color.WHITE)
			add_child(node)
			stands.append([model, node.position.x, many.mesh.get_aabb(), ends[0], ends[-1], true])
	return stands


func _has(label: String, words: PackedStringArray) -> bool:
	for word in words:
		if label.contains(word):
			return true
	return false


func _walk(stand: Array, camera: Camera3D, sheet: Image, row: int) -> void:
	var box: AABB = stand[2]
	var size := maxf(box.size.y, maxf(box.size.x, box.size.z)) * 1.15
	var far := float(stand[4]) * 1.4
	var near := maxf(float(stand[3]) * 0.75, size * 1.2)
	var last := PackedFloat32Array()
	var worst := [0.0, 0.0, 0.0, 0.0]
	for k in SHOTS:
		var away := far * pow(near / far, k / (SHOTS - 1.0))
		camera.position = Vector3(float(stand[1]), box.get_center().y, away)
		for i in 2:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var picture := get_viewport().get_texture().get_image()
		picture.convert(Image.FORMAT_RGB8)
		var high := picture.get_height()
		var side := int(clampf(size / (2.0 * away * tan(deg_to_rad(15.0))) * high, 8.0, high))
		var crop := picture.get_region(
			Rect2i((picture.get_width() - side) / 2, (high - side) / 2, side, side)
		)
		var now := _measure(crop)
		if not last.is_empty():
			var cover := absf(now[0] - last[0]) / maxf(last[0], 0.01) * 100.0
			var tone := maxf(absf(now[1] - last[1]), absf(now[2] - last[2]))
			tone = maxf(tone, absf(now[3] - last[3]))
			if cover > worst[0]:
				worst[0] = cover
				worst[1] = away
			if tone > worst[2]:
				worst[2] = tone
				worst[3] = away
		last = now
		crop.resize(SIDE, SIDE, Image.INTERPOLATE_NEAREST)
		sheet.blit_rect(crop, Rect2i(0, 0, SIDE, SIDE), Vector2i(k * (SIDE + 2), row * (SIDE + 2)))
	print(
		(
			"%-34s cover %5.1f%% at %5.1f m   tone %5.1f at %5.1f m   steps %s %s"
			% ([stand[0]] + worst + [stand[3], stand[4]])
		)
	)


## Share of the picture that is not the ground, and mean colour of that part (0 to 255).
static func _measure(picture: Image) -> PackedFloat32Array:
	var bytes := picture.get_data()
	var bare := [bytes[0], bytes[1], bytes[2]]
	var sums := PackedFloat32Array([0.0, 0.0, 0.0, 0.0])
	for i in range(0, bytes.size() - 2, 3):
		var off := absi(bytes[i] - bare[0]) + absi(bytes[i + 1] - bare[1])
		if off + absi(bytes[i + 2] - bare[2]) > 24:
			sums[0] += 1.0
			for c in 3:
				sums[c + 1] += bytes[i + c]
	for c in 3:
		sums[c + 1] /= maxf(sums[0], 1.0)
	sums[0] /= bytes.size() / 3.0
	return sums
