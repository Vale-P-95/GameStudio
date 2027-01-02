## Photographs the Wren of the game, with the real player scene, at chosen seconds of chosen
## clips: to compare two versions of the model with the same pose, camera and light.
##
## godot --path . -s tools/godot/wren_pose.gd -- <out folder> <pixels> <shot> [shot...]
## shot = name:clip:second:sword:yaw,pitch,x,y,z,width   clip as in the tree (real/Fermo),
## sword = 0 in the sheath, 1 in hand. The camera looks at x,y,z of the model, `width` metres wide.
## Prints triangles and video memory of the first shot.
extends SceneTree

const FOV := 20.0


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var side := int(args[1])
	var view := SubViewport.new()
	view.size = Vector2i(side * 3 / 4, side)
	view.msaa_3d = Viewport.MSAA_4X
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	view.own_world_3d = true
	root.add_child(view)
	_light(view)
	await process_frame
	var before := _memory()
	var player := (load("res://src/gameplay/player/player.tscn") as PackedScene).instantiate()
	player.set("read_device_input", false)
	view.add_child(player)
	for i in 20:
		await physics_frame
	# An autoload may have paused the game at the menu.
	player.process_mode = Node.PROCESS_MODE_ALWAYS
	player.set_physics_process(false)
	var wren: Node = player.get("real_wren")
	wren.set_physics_process(false)
	var tree: AnimationTree = wren.get("tree")
	var camera := Camera3D.new()
	camera.fov = FOV
	camera.near = 0.1
	view.add_child(camera)
	camera.make_current()
	(wren.get("_planter") as Object).set("active_weight", 0.0)
	for arg in args.slice(2):
		var part := arg.split(":")
		(wren.get("_shot") as AnimationNodeAnimation).animation = StringName(part[1])
		for blend: String in ["hand", "arms"]:
			tree.set("parameters/%s/blend_amount" % blend, 0.0)
		tree.set("parameters/pick/blend_amount", 1.0)
		var in_hand := part[3] == "1"
		(wren.get("_hand_sword") as Node3D).visible = in_hand
		(wren.get("_sheathed_sword") as Node3D).visible = not in_hand
		var grip: Object = wren.get("_grip")
		(wren.get("_hand_sword") as Node3D).transform = grip.call("sword_at", 0.0)
		grip.set("held", 1.0 if in_hand else 0.0)
		grip.set("lowered", 0.0)
		if in_hand and not "Colpo" in part[1]:
			tree.set("parameters/hand/blend_amount", 1.0)
		var v := part[4].split_floats(",")
		var turn := Basis(Vector3.UP, deg_to_rad(v[0])) * Basis(Vector3.RIGHT, deg_to_rad(-v[1]))
		var far := v[5] * 2.0 / 3.0 / tan(deg_to_rad(FOV * 0.5))
		var model: Node3D = wren.get("model")
		camera.global_transform = (
			model.global_transform
			* Transform3D(turn, Vector3(v[2], v[3], v[4]) + turn * Vector3(0, 0, far))
		)
		for i in 6:
			tree.set("parameters/shot_at/seek_request", float(part[2]))
			await physics_frame
			await process_frame
		await RenderingServer.frame_post_draw
		view.get_texture().get_image().save_png("%s/%s.png" % [args[0], part[0]])
	var drawn := view.get_render_info(
		Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME
	)
	var now := _memory()
	print("POSE triangles %d, meshes %.1f MiB" % [drawn, (now.x - before.x) / 1048576.0])
	quit()


func _memory() -> Vector2:
	return Vector2(
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED),
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED)
	)


static func _light(view: SubViewport) -> void:
	RenderingServer.sub_surface_scattering_set_scale(0.010, 0.01)
	RenderingServer.directional_shadow_atlas_set_size(4096, true)
	var world := WorldEnvironment.new()
	var air := Environment.new()
	air.background_mode = Environment.BG_COLOR
	air.background_color = Color(0.45, 0.47, 0.5)
	air.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.ambient_light_color = Color(0.86, 0.9, 1.0)
	air.ambient_light_energy = 0.9
	air.sky = Sky.new()
	air.sky.sky_material = ProceduralSkyMaterial.new()
	air.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	air.ssao_enabled = true
	air.ssao_radius = 0.15
	world.environment = air
	view.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.light_energy = 1.3
	sun.light_color = Color(1.0, 0.96, 0.9)
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 15.0
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.shadow_bias = 0.02
	sun.shadow_normal_bias = 0.6
	sun.rotation_degrees = Vector3(-40.0, 145.0, 0.0)
	view.add_child(sun)
	var floor_body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = WorldBoundaryShape3D.new()
	floor_body.add_child(shape)
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(40.0, 40.0)
	ground.mesh = plane
	floor_body.add_child(ground)
	view.add_child(floor_body)
