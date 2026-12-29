## Measures how much roofs and baskets of the new harbour of The Narrows shimmer as the camera walks
## by, with the near meshes everywhere ("vicine") and with the far ones taking over ("lontane").
## The camera slides sideways 5 mm a frame: what is finer than a pixel flashes on and off, what is
## not moves smoothly. The number is the mean flicker of a pixel, in levels out of 255.
## It needs a graphics card:
##
##   godot --path . --resolution 1920x1080 res://tools/godot/shimmer_check.tscn -- [folder]
##
## With a folder it also saves a picture of each view.
extends Node

const LEVEL := preload("res://src/levels/narrows_porto/narrows_porto.tscn")
const FRAMES := 48
const SLIDE := 0.005
## Frames for shadows and textures to settle.
const SETTLE := 40
## Name, eye, target, and the part of the picture looked at (shares of width and height).
const VIEWS: Array[Array] = [
	["tetti dal molo", Vector3(20, 6, 26), Vector3(22, 9, -12), Rect2(0.2, 0.36, 0.7, 0.2)],
	[
		"tetto dalla terrazza",
		Vector3(3, 12.2, -8),
		Vector3(24, 9.6, -13),
		Rect2(0.3, 0.35, 0.5, 0.3)
	],
	["ceste", Vector3(21.5, 5.0, 4.5), Vector3(22.6, 3.8, -9), Rect2(0.42, 0.4, 0.16, 0.2)],
]
const FOV := 50.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var level: NarrowsPorto = LEVEL.instantiate()
	level.with_player = false
	add_child(level)
	await get_tree().process_frame
	for screen in get_tree().root.find_children("*", "PresetScreen", true, false):
		screen.queue_free()
	get_tree().paused = false
	var camera := Camera3D.new()
	camera.fov = FOV
	add_child(camera)
	camera.current = true
	var folder := "" if OS.get_cmdline_user_args().is_empty() else OS.get_cmdline_user_args()[0]
	for far: bool in [false, true]:
		_use_far(level, far)
		for view in VIEWS:
			camera.look_at_from_position(view[1], view[2])
			for i in SETTLE:
				await get_tree().process_frame
			var title := "lontane" if far else "vicine"
			print("%s, %s: %.2f" % [view[0], title, await _flicker(camera, view[3])])
			if folder != "":
				var picture := get_viewport().get_texture().get_image()
				picture.save_jpg("%s/%s %s.jpg" % [folder, view[0], title], 0.92)
	get_tree().quit()


func _use_far(level: Node, far: bool) -> void:
	for corner: FinishedCorner in level.find_children("*", "FinishedCorner", true, false):
		for title in corner.far_from:
			var near := corner.find_child(title, true, false) as GeometryInstance3D
			var other := corner.find_child(FinishedCorner.FAR + title, true, false) as Node3D
			near.visibility_range_end = corner.far_from[title] if far else 0.0
			other.visible = far


## Mean of |a - 2b + c| over three frames in a row: zero for what slides evenly.
func _flicker(camera: Camera3D, part: Rect2) -> float:
	var past: Array[PackedByteArray] = []
	var sum := 0.0
	var count := 0
	for frame in FRAMES:
		camera.position += camera.basis.x * SLIDE
		await RenderingServer.frame_post_draw
		var picture := get_viewport().get_texture().get_image()
		var size := Vector2(picture.get_size())
		picture = picture.get_region(Rect2i(part.position * size, part.size * size))
		picture.convert(Image.FORMAT_L8)
		past.append(picture.get_data())
		if past.size() < 3:
			continue
		# One pixel in seven: enough for a mean, and quick.
		for i in range(0, past[2].size(), 7):
			sum += absf(past[0][i] - 2 * past[1][i] + past[2][i])
			count += 1
		past.pop_front()
	return sum / count
