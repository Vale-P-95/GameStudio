## The same view of the real game before and after the living air. It runs on the project of the
## game without being part of it: `scatta.sh` calls it by its full path.
##
## Arguments, all optional: vista=gola,gola_guado,gola_ponte  ora=11  modo=oggi,aria,ritorno
## misura=960x540  attesa=40  uscita=/folder  quote=1 (map of the heights)  bassa=1 (low quality)
## "ritorno" is the view after the air is taken off: it must look like "oggi".
extends SceneTree

const VIEWS := "data/views.json"

var _here := ""
var _spec: Dictionary = {}
var _options := {
	"vista": "gola,gola_guado,gola_ponte",
	"ora": "",
	"modo": "oggi,aria",
	"misura": "",
	"attesa": "",
	"uscita": "",
	"quote": "0",
	"bassa": "0",
}
var _camera: Camera3D
var _failed := false


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	_here = (get_script() as Script).resource_path.get_base_dir()
	_spec = JSON.parse_string(FileAccess.get_file_as_string(_here.path_join(VIEWS)))
	if not _read_arguments():
		quit(2)
		return
	if _options["misura"] != "":
		var side: PackedStringArray = _options["misura"].split("x")
		root.size = Vector2i(int(side[0]), int(side[1]))
	DirAccess.make_dir_recursive_absolute(_options["uscita"])
	_camera = Camera3D.new()
	_camera.far = float(_spec["far_m"])
	root.add_child(_camera)
	_camera.make_current()
	# Only the wanted land is built, and only once for all its views.
	for land: String in _spec["lands"]:
		var views: Array[String] = []
		for view: String in _options["vista"].split(","):
			if _spec["views"][view]["land"] == land:
				views.append(view)
		if not views.is_empty():
			await _shoot_land(land, views)
	# Freeing a land takes minutes on a software renderer: leave at once, with an honest code.
	print("scatti: %s" % ("FALLITO" if _failed else "fatto"))
	OS.set_exit_code(1 if _failed else 0)
	OS.kill(OS.get_process_id())


func _read_arguments() -> bool:
	_options["uscita"] = _here.path_join("out")
	_options["attesa"] = str(int(_spec["wait_frames"]))
	for argument in OS.get_cmdline_user_args():
		var pair := argument.split("=")
		if pair.size() != 2 or not _options.has(pair[0]):
			if argument.begins_with("--"):
				continue  # an argument of the game, such as --god-rays
			printerr("scatti: non capisco '%s'" % argument)
			return false
		_options[pair[0]] = pair[1]
	for view: String in _options["vista"].split(","):
		if not _spec["views"].has(view):
			printerr("scatti: la vista '%s' non c'e' in %s" % [view, VIEWS])
			return false
	for mode: String in _options["modo"].split(","):
		if not mode in ["oggi", "aria", "ritorno"]:
			printerr("scatti: modo sconosciuto '%s'" % mode)
			return false
	return true


func _shoot_land(land: String, views: Array[String]) -> void:
	var spec: Dictionary = _spec["lands"][land]
	var started := Time.get_ticks_msec()
	var world: Node3D = (load(spec["scene"]) as PackedScene).instantiate()
	world.set("with_player", false)
	world.set("show_poi_labels", false)
	root.add_child(world)
	if _options["bassa"] == "1":
		world.set("high_quality", false)
		world.call("apply_quality", false)
	_calm_ground(world)
	print("%s: costruita in %d ms" % [land, Time.get_ticks_msec() - started])
	await process_frame
	# The first launch screen and the warm-up of the shaders would cover the picture.
	for node in root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	var warm_up := root.get_node_or_null(^"PipelineWarmup")
	if warm_up != null:
		warm_up.queue_free()
	paused = false
	var shots := (load(spec["shots"]) as GDScript).get_script_constant_map()["VIEWS"] as Dictionary
	for view in views:
		var shot: Array = shots[_spec["views"][view]["shot"]]
		_aim(world, shot, spec["target_above_ground"])
		var hour := float(_spec["views"][view]["hour"])
		if _options["ora"] != "":
			hour = float(_options["ora"])
		await _set_hour(world, spec["clock_preset"], hour)
		for ring: Object in (world.get("ground") as Object).get("grass"):
			ring.call("finish")
		if _options["quote"] == "1":
			await _draw_heights(world, view)
		for mode: String in _options["modo"].split(","):
			await _shoot(world, view, mode, hour)
	root.remove_child(world)
	if views.size() > 0 and _options["vista"].split(",").size() > views.size():
		world.queue_free()


## Software drawing is unstable with the anisotropic filter on the ground.
func _calm_ground(world: Node) -> void:
	var paint := world.get("terrain").get("material").get("shader_override") as Shader
	if paint != null:
		paint.code = paint.code.replace("_mipmap_anisotropic", "_mipmap")


func _aim(world: Node3D, shot: Array, target_above_ground: bool) -> void:
	var eye: Vector3 = shot[0]
	var target: Vector3 = shot[1]
	eye.y += float(world.call("height_at", eye.x, eye.z))
	if target_above_ground:
		target.y += float(world.call("height_at", target.x, target.z))
	_camera.fov = float(shot[2])
	_camera.look_at_from_position(eye, target)


## The clock of the game stops at an hour, as its own tools do.
func _set_hour(world: Node, preset: String, hour: float) -> void:
	var clock := world.get_node(^"DayNightCycle")
	clock.set("holding", false)
	world.call("apply_preset", preset)
	clock.set("day_minutes", 0.0)
	for i in 3:
		await process_frame
	clock.set("time_of_day", hour)
	clock.call("apply")
	clock.set("holding", true)


func _shoot(world: Node3D, view: String, mode: String, hour: float) -> void:
	var living: GDScript = load(_here.path_join("attach.gd"))
	if living == null:
		_fail("attach.gd non si carica")
		return
	if mode == "aria":
		var air: Node = living.call("apply", world)
		if air == null:
			_fail("l'aria non si accende: vedi gli avvisi sopra")
			return
		while not air.call("is_on"):
			await process_frame
	else:
		living.call("remove", world)
	var started := Time.get_ticks_msec()
	var frames := maxi(int(_options["attesa"]), 1)
	for i in frames:
		await RenderingServer.frame_post_draw
	var each := (Time.get_ticks_msec() - started) / float(frames)
	var path: String = _options["uscita"].path_join(
		"%s_%s_%s.png" % [view, str(hour).replace(".", "-"), mode]
	)
	if root.get_texture().get_image().save_png(path) != OK:
		_fail("non riesco a scrivere %s" % path)
	print("%s: %d fotogrammi, %.0f ms l'uno (disegno di questa macchina)" % [path, frames, each])


## The map of the ground seen from above, near window, far window and whole land.
func _draw_heights(world: Node3D, view: String) -> void:
	var settings: Object = load(_here.path_join("air_settings.gd")).call("for_world", world)
	var ground: Node = load(_here.path_join("ground_top.gd")).new()
	world.add_child(ground)
	if settings == null or not ground.call("setup", world, settings.get("data")["water"]):
		_fail("le quote non si leggono")
		return
	while not ground.call("is_built"):
		await process_frame
	var job: Variant = ground.get("job")
	var counts := [job.get("solids").size(), job.get("trunks").size(), job.get("plants").size()]
	print("quote: %d solidi, %d tronchi, %d piante" % counts)
	var times := [ground.get("collect_ms"), ground.get("worst_ms"), job.get("done_ms")]
	print("quote: lettura %.0f ms, fotogramma peggiore %.1f ms, conto a parte %d ms" % times)
	print("quote: celle di tetto %d, sotto ponti %d" % [job.closed_cells, job.open_cells])
	var folder: String = _options["uscita"]
	ground.call("picture", false).save_png(folder.path_join("quote_%s_vicino.png" % view))
	ground.call("picture", true).save_png(folder.path_join("quote_%s_lontano.png" % view))
	ground.call("picture", false, true).save_png(folder.path_join("quote_%s_terra.png" % view))
	ground.queue_free()


func _fail(why: String) -> void:
	printerr("scatti: %s" % why)
	_failed = true
