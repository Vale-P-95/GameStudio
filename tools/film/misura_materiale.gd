extends SceneTree
# godot --path . --resolution 1600x900 -s res://_misura.gd  : tempo della scheda video, materiale normale contro materiale comune
const A := "res://assets/art/creatures/"
const L := ["hodag/hodag_rigged", "kappa/kappa_rigged", "humbaba/humbaba_rigged", "tarantasio/tarantasio_rigged", "sasabonsam/sasabonsam_rigged", "homo_salvadego/homo_salvadego_rigged", "leshy/leshy_rigged"]


func _init() -> void:
	for i in 5:
		await process_frame
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var e := WorldEnvironment.new()
	e.environment = Environment.new()
	e.environment.background_mode = Environment.BG_COLOR
	e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.environment.ambient_light_color = Color("#9FB59B")
	root.add_child(e)
	var l := DirectionalLight3D.new()
	l.rotation_degrees = Vector3(-35, 40, 0)
	l.shadow_enabled = true
	root.add_child(l)
	var c := Camera3D.new()
	c.fov = 50
	root.add_child(c)
	c.global_position = Vector3(0, 1.6, 6.5)
	c.make_current()
	var rid := root.get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(rid, true)
	var ink = load("res://src/gameplay/creatures/creature_ink.gd")
	var paint = load("res://src/gameplay/creatures/creature_paint.gd")
	var groups: Array[Node3D] = []
	for g in 2:
		var holder := Node3D.new()
		root.add_child(holder)
		groups.append(holder)
		for i in L.size():
			var m: Node3D = (load(A + L[i] + ".glb") as PackedScene).instantiate()
			holder.add_child(m)
			m.position = Vector3((i - 3) * 1.6, 0, 0)
			ink.apply(m)
			if g == 1:
				paint.apply(m)
	for turn in 4:
		for g in 2:
			groups[g].visible = true
			groups[1 - g].visible = false
			for i in 60:
				await process_frame
			var sum := 0.0
			for i in 300:
				await process_frame
				sum += RenderingServer.viewport_get_measured_render_time_gpu(rid)
			print("MISURA giro %d %s %.3f ms" % [turn, ["normale", "comune"][g], sum / 300.0])
	quit()
