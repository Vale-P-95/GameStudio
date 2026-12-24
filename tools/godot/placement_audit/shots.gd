## Photographs what `analyze.py` found: one picture per finding, the object framed from two
## sides with a red box around it.
##
## Usage: xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --rendering-driver opengl3 \
##   res://tools/godot/placement_audit/shots.tscn -- <land|room:ID> <out_dir> [per_name] [max]
extends Node

const Dump := preload("res://tools/godot/placement_audit/dump.gd")


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var land := args[0]
	var out := args[1]
	var per_name := int(args[2]) if args.size() > 2 else 2
	var most := int(args[3]) if args.size() > 3 else 40
	var found: Array = JSON.parse_string(
		FileAccess.get_file_as_string(out.path_join("findings.json"))
	)
	var world: Node
	if land.begins_with("room:"):
		var room := InteriorRoom.new()
		add_child(room)
		room.build(StringName(land.trim_prefix("room:")), InteriorRoom.load_data())
		world = room
	else:
		world = load(Dump.scene_of(land)).instantiate()
		for key in ["with_player", "show_poi_labels"]:
			if key in world:
				world.set(key, false)
		add_child(world)
	var camera := Camera3D.new()
	camera.fov = 55.0
	camera.near = 0.05
	camera.far = 600.0
	add_child(camera)
	camera.current = true
	for i in 30:
		await get_tree().process_frame
	get_tree().paused = false
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	for layer in get_tree().root.find_children("*", "CanvasLayer", true, false):
		(layer as CanvasLayer).visible = false
	if world.has_method("apply_preset"):
		world.apply_preset("noon")
	# A plain even light: what counts is where the thing stands.
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-55.0, 30.0, 0.0)
	sun.light_energy = 1.1
	add_child(sun)
	# A software renderer: no shadows and a short view, or a picture takes a minute.
	for light in get_tree().root.find_children("*", "DirectionalLight3D", true, false):
		(light as DirectionalLight3D).shadow_enabled = false
	get_viewport().scaling_3d_scale = 0.75
	var box := MeshInstance3D.new()
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.albedo_color = Color.RED
	paint.no_depth_test = true
	add_child(box)
	var taken: Dictionary = {}
	var count := 0
	for k in found.size():
		var f: Dictionary = found[k]
		var key := "%s_%s" % [f["type"], f["name"]]
		taken[key] = int(taken.get(key, 0)) + 1
		if int(taken[key]) > per_name or count >= most:
			continue
		count += 1
		var at := Vector3(f["pos"][0], f["pos"][1], f["pos"][2])
		var size := Vector3(f["size"][0], f["size"][1], f["size"][2])
		box.mesh = _frame(size, paint)
		box.global_position = at
		var reach := clampf(size.length() * 1.5, 2.0, 40.0)
		camera.far = reach + 60.0
		var views: Array[Image] = []
		for turn: float in [0.7, 3.8]:
			var eye := at + Vector3(sin(turn), 0.35, cos(turn)) * reach
			if land.begins_with("room:"):
				eye = _room_eye(land.trim_prefix("room:"), at, size, turn)
			if world.has_method("height_at"):
				eye.y = maxf(eye.y, float(world.height_at(eye.x, eye.z)) + 0.8)
			camera.look_at_from_position(eye, at)
			for i in 2:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			var view := get_viewport().get_texture().get_image()
			view.resize(640, 360)
			views.append(view)
		var joined := Image.create(1280, 360, false, views[0].get_format())
		for i in 2:
			joined.blit_rect(views[i], Rect2i(0, 0, 640, 360), Vector2i(640 * i, 0))
		joined.save_jpg(out.path_join("%03d_%s.jpg" % [k, key.validate_filename()]), 0.85)
	print("shots: %d" % count)
	get_tree().quit()


## Inside a room the camera stays between the walls: it looks from the side of the middle of the
## room, a little to the left and to the right.
func _room_eye(id: String, at: Vector3, size: Vector3, turn: float) -> Vector3:
	var room: Dictionary = InteriorRoom.load_data()["rooms"][id]
	var half := Vector2(float(room["size"][0]), float(room["size"][1])) * 0.5 - Vector2.ONE * 0.3
	var inward := Vector3(-at.x, 0.0, -at.z)
	inward = Vector3.BACK if inward.length() < 0.2 else inward.normalized()
	var angle := 0.7 if turn < 2.0 else -0.7
	var reach := clampf(size.length() * 3.0, 0.9, 2.5)
	var eye := at + inward.rotated(Vector3.UP, angle) * reach
	eye.x = clampf(eye.x, -half.x, half.x)
	eye.z = clampf(eye.z, -half.y, half.y)
	eye.y = maxf(at.y + reach * (0.15 if turn < 2.0 else 0.6), 0.5)
	return eye


func _frame(size: Vector3, paint: Material) -> ImmediateMesh:
	var mesh := ImmediateMesh.new()
	mesh.surface_begin(Mesh.PRIMITIVE_LINES, paint)
	var half := size * 0.5 + Vector3.ONE * 0.03
	for a in 8:
		for bit: int in [1, 2, 4]:
			if a & bit:
				continue
			for corner: int in [a, a | bit]:
				mesh.surface_add_vertex(
					Vector3(
						half.x if corner & 1 else -half.x,
						half.y if corner & 2 else -half.y,
						half.z if corner & 4 else -half.z
					)
				)
	mesh.surface_end()
	return mesh
