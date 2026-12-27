## The same view of the real game before and after the living air. It runs on the project of the
## game without being part of it: `scatta.sh` calls it by its full path.
##
## Arguments, all optional: vista=gola,gola_guado,gola_ponte  ora=11  modo=oggi,aria,ritorno
## misura=960x540  attesa=40  uscita=/folder  quote=1 (map of the heights)  bassa=1 (low quality)
## gioco=1 (the air of the game,
## not the one of the prototype)
## "ritorno" is the view after the air is taken off: it must look like "oggi".
##
## ordini=/file.json keeps the land open and shoots what the file asks, again and again, without
## loading: write it, wait for it to disappear, look at the pictures, write another. A list of
## {"nome", "vista" or "occhio", "mira" (x, height over the ground, z) and "fov", "ora", "modo",
## "attesa", "misura", "dati" (values that replace those of the file of the land, block by block),
## "rifai" (the fog runs from the start again), "gela" (after the shot the picture is kept),
## "fermo" (only the air is drawn again, over the kept picture), "senza_sole" (the sun is put out:
## what is left tells sunlit ground from shade), "stato" (writes down the state of the land),
## "registra" (that many frames written for `ripeti.gd`, only with gioco=1), "passo" and "gira" (how
## far the camera goes, in metres, and turns, in degrees, at each of them), "tempo" (a preset of
## light in place of the hour, such as a storm), "leshy" (0-1, the mist of the leshy's ring)};
## {"fine": true} closes.
extends SceneTree

const VIEWS := "data/views.json"
const AIR := "res://src/rendering/living_air/living_air.gd"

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
	"gioco": "0",
	"ordini": "",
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
	if _failed:
		quit(1)
	else:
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
	# The game spreads the reflected sky over many frames: here the water of the night would
	# still mirror the sky of the day.
	(world.get("environment") as Environment).sky.process_mode = Sky.PROCESS_MODE_QUALITY
	# The game asks for two edge points a pixel, but the software card only knows one and four:
	# with two the depth reads all zero (sky everywhere) and nobody says so.
	if root.msaa_3d == Viewport.MSAA_2X and OS.has_environment("VK_ICD_FILENAMES"):
		root.msaa_3d = Viewport.MSAA_4X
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
		var shot := _shot_of(_spec["views"][view], shots)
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
	if _options["ordini"] != "":
		await _obey(world, spec, shots)
	root.remove_child(world)
	if views.size() > 0 and _options["vista"].split(",").size() > views.size():
		world.queue_free()


## Software drawing is unstable with the anisotropic filter on the ground.
func _calm_ground(world: Node) -> void:
	var paint := world.get("terrain").get("material").get("shader_override") as Shader
	if paint != null:
		paint.code = paint.code.replace("_mipmap_anisotropic", "_mipmap")


## [eye, target, fov] of a view: its own, or one of the tools of the game.
static func _shot_of(view: Dictionary, shots: Dictionary) -> Array:
	if view.has("shot"):
		return shots[view["shot"]]
	var eye: Array = view["eye"]
	var to: Array = view["target"]
	return [Vector3(eye[0], eye[1], eye[2]), Vector3(to[0], to[1], to[2]), view["fov"]]


func _aim(world: Node3D, shot: Array, target_above_ground: bool) -> void:
	var eye: Vector3 = shot[0]
	var target: Vector3 = shot[1]
	var layout: Object = world.get("layout")
	var ground := float(world.call("height_at", eye.x, eye.z))
	if layout != null and layout.call("has_water"):
		# Over a lake or the sea the height is counted from the water, as from a boat.
		ground = maxf(ground, float(layout.call("water_level")))
	eye.y += ground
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
	var living: GDScript = load(AIR if _options["gioco"] == "1" else _here.path_join("attach.gd"))
	if living == null:
		_fail("attach.gd non si carica")
		return
	if mode == "aria":
		var air: Node = living.call("apply", world)
		if air == null:
			_fail("l'aria non si accende: vedi gli avvisi sopra")
			return
		await _until_settled(air)
	else:
		living.call("remove", world)
	await _picture("%s_%s_%s" % [view, str(hour).replace(".", "-"), mode], int(_options["attesa"]))


## Reading the ground and running the fog take many frames: nothing of the land is drawn meanwhile.
func _until_settled(air: Node) -> void:
	root.disable_3d = true
	# If the camera has just jumped, the air must have the time to notice it.
	for i in 20:
		await process_frame
	while not (air.call("is_on") and air.call("is_settled")):
		await process_frame
	root.disable_3d = false


func _picture(name: String, wait: int) -> void:
	var started := Time.get_ticks_msec()
	var frames := maxi(wait, 1)
	for i in frames:
		await RenderingServer.frame_post_draw
	var each := (Time.get_ticks_msec() - started) / float(frames)
	var path: String = _options["uscita"].path_join(name + ".png")
	if root.get_texture().get_image().save_png(path) != OK:
		_fail("non riesco a scrivere %s" % path)
	print("%s: %d fotogrammi, %.0f ms l'uno (disegno di questa macchina)" % [path, frames, each])
	print("occhio %s, guarda %s" % [_camera.global_position, -_camera.global_basis.z])


func _obey(world: Node3D, spec: Dictionary, shots: Dictionary) -> void:
	var living: GDScript = load(AIR if _options["gioco"] == "1" else _here.path_join("attach.gd"))
	var file: String = _options["ordini"]
	print("ordini: aspetto %s" % file)
	while true:
		root.disable_3d = true
		while not FileAccess.file_exists(file):
			OS.delay_msec(200)
			await process_frame
		var orders: Variant = JSON.parse_string(FileAccess.get_file_as_string(file))
		root.disable_3d = false
		for order: Dictionary in orders if orders is Array else []:
			if order.has("fine"):
				return
			await _shoot_order(world, spec, shots, order, living)
		DirAccess.remove_absolute(file)


func _shoot_order(
	world: Node3D, spec: Dictionary, shots: Dictionary, order: Dictionary, living: GDScript
) -> void:
	var still: bool = order.get("fermo", false)
	if not still:
		_freeze(world, false)
		if order.has("misura"):
			var side: PackedStringArray = str(order["misura"]).split("x")
			root.size = Vector2i(int(side[0]), int(side[1]))
		var shot: Array = []
		if order.has("occhio"):
			var own := {"eye": order["occhio"], "target": order["mira"], "fov": order["fov"]}
			shot = _shot_of(own, shots)
		else:
			shot = _shot_of(_spec["views"][order["vista"]], shots)
		_aim(world, shot, spec["target_above_ground"])
		if order.has("tempo"):
			world.get_node(^"DayNightCycle").set("holding", false)
			world.call("apply_preset", order["tempo"])
			for i in 3:
				await process_frame
		else:
			await _set_hour(world, spec["clock_preset"], float(order["ora"]))
		if order.has("leshy"):
			var mist := LeshyMist.new()
			mist.amount = float(order["leshy"])
			mist.apply(world.get("environment"))
		for ring: Object in (world.get("ground") as Object).get("grass"):
			ring.call("finish")
	(world.get("sun") as Light3D).visible = not order.get("senza_sole", false)
	if order.get("modo", "aria") == "aria":
		if living.get("effect_instead") == null:
			living.set("effect_instead", _tool_air())
		if not await _tune(world, order, living):
			return
	else:
		living.call("remove", world)
	await _picture(order["nome"], int(order.get("attesa", _options["attesa"])))
	if order.has("registra"):
		await _record(world.get_node(^"LivingAir").get("effect"), order)
	if order.get("stato", false):
		_write_state(world, order["nome"])
	if order.get("gela", false):
		var effect: Object = world.get_node(^"LivingAir").get("effect")
		effect.call("keep")
		while not effect.get("frozen"):
			await process_frame
		_freeze(world, true)


## Frames in a row, written in a folder each, with the camera on the move if asked.
func _record(effect: Object, order: Dictionary) -> void:
	var step: Array = order.get("passo", [0.0, 0.0, 0.0])
	for i in int(order["registra"]):
		if i > 0:
			_camera.translate_object_local(Vector3(step[0], step[1], step[2]))
			_camera.rotate_y(deg_to_rad(float(order.get("gira", 0.0))))
		effect.set("wanted", _options["uscita"].path_join("%s/%02d" % [order["nome"], i]))
		await RenderingServer.frame_post_draw


## frozen_air.gd or recorder.gd as if it stood beside the effect, which looks there for its shaders.
func _tool_air() -> GDScript:
	var game: bool = _options["gioco"] == "1"
	var file := "recorder.gd" if game else "frozen_air.gd"
	var beside := AIR.get_base_dir() if game else _here.path_join("../aria").simplify_path()
	var made := GDScript.new()
	made.source_code = FileAccess.get_file_as_string(_here.path_join(file))
	made.resource_path = beside.path_join(file)
	if made.reload() != OK:
		_fail("%s non si compila" % file)
	return made


## Nothing of the land is drawn any more, only the air over the last picture; or all as before.
func _freeze(world: Node3D, still: bool) -> void:
	_camera.cull_mask = 0 if still else 0xFFFFF
	world.get("sun").set("shadow_enabled", not still)
	var air := world.get_node_or_null(^"LivingAir")
	if air != null and not still:
		air.get("effect").call("thaw")


## The air on, with the numbers of an order in place of those of the file.
func _tune(world: Node3D, order: Dictionary, living: GDScript) -> bool:
	var air: Node = living.call("apply", world)
	if air == null:
		_fail("l'aria non si accende")
		return false
	var fresh: bool = not air.call("is_on")
	await _until_settled(air)
	var data: Dictionary = air.get("settings").data
	var own: Dictionary = order.get("dati", {})
	for block: String in own:
		if own[block] is Dictionary:
			(data[block] as Dictionary).merge(own[block], true)
		else:
			data[block] = own[block]
	if order.get("rifai", false) or fresh:
		if air.get("flow") != null:
			air.get("flow").call("renumber", data["flow"])
		air.call("settle")
		await _until_settled(air)
	return true


## Everything of the land that the air may touch, one line each: two files compared with `diff` tell
## whether the return is exact, even where the picture moves by itself (clouds, wind).
func _write_state(world: Node3D, name: String) -> void:
	var lines := PackedStringArray()
	var add := func(owner_name: String, thing: Object) -> void:
		for property in thing.get_property_list():
			if property["usage"] & PROPERTY_USAGE_STORAGE:
				lines.append(
					"%s.%s = %s" % [owner_name, property["name"], thing.get(property["name"])]
				)
	for holder: WorldEnvironment in world.find_children("*", "WorldEnvironment", true, false):
		add.call("ambiente", holder.environment)
		lines.append("compositor = %s" % holder.compositor)
	for light: Light3D in world.find_children("*", "DirectionalLight3D", true, false):
		add.call(str(light.name), light)
	for node: VisualInstance3D in world.find_children("*", "VisualInstance3D", true, false):
		lines.append("%s %s %d" % [world.get_path_to(node), node.visible, node.layers])
	lines.append(
		(
			"ombre = %s"
			% ProjectSettings.get_setting("rendering/lights_and_shadows/directional_shadow/size")
		)
	)
	var file := FileAccess.open(
		(_options["uscita"] as String).path_join(name + "_stato.txt"), FileAccess.WRITE
	)
	file.store_string("\n".join(lines))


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
