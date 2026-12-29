extends Node
## The finished rooms of the harbour of The Narrows in one go: a photo of every view at three hours,
## then GPU time, frame rate, triangles and video memory with Wren and her weapons in the scene.
##
## Usage (windowed, Forward+, vsync off):
##   godot --path . --disable-vsync
##     res://tools/godot/narrows_rooms_bench.tscn -- FOLDER [seconds for each point, 0: photos only]
##     [rooms: casa,rimessa,loggia,locanda] [voci] [prova | 1920x1080]
## "voci" also measures what each part of the picture costs in ITEM_VIEWS (narrows_rooms_items.gd),
## and FSR 2 against the picture with every pixel drawn, with a photo of each. "prova" draws a small
## picture, to try the script where there is no graphics card: its times are worth nothing.
## Writes NAME_HOUR.jpg, misure.json and misure.md in FOLDER
## and closes by itself: 0 and "finito": true if all
## went well, 1 and "errore" if the picture is not NATIVE. With 20 seconds a point: ten minutes,
## six more with "voci", and the time the card takes to cool down before each room.

const Items := preload("res://tools/godot/narrows_rooms_items.gd")
const CardRest := preload("res://tools/godot/card_rest.gd")
const LEVEL := "res://src/levels/narrows_porto/narrows_porto.tscn"
const PHOTO_HOURS: Array[float] = [12.5, 18.4, 21.5]
const BENCH_HOURS: Array[float] = [12.5, 18.4]
## What the player's screen shows (QHD): every pixel is drawn, nothing is enlarged.
const NATIVE := Vector2i(2560, 1440)
const FULL_HD := Vector2i(1920, 1080)
const TRY_OUT := Vector2i(640, 360)
const WARM_UP := 4.0
const SETTLE := 1.6
const SPAN := 78.0
## Room, view and hour where the parts are measured one by one, and for how long each (s).
const ITEM_VIEWS := [["rimessa", "mare", 18.4], ["casa", "finestre", 18.4]]
const ITEM_SECONDS := 5.0
## The best quality of FSR 2: it draws two thirds of each side.
const FSR_SHARE := 1.0 / 1.5
## The card slows down when it is hot: each room starts from here (degrees), or after this long (s).
const COOL := 65
const COOLING := 90.0
const SENSORS := "temperature.gpu,clocks.gr,power.draw,utilization.gpu"
## Of each room: where Wren stands, then its views, from and to, in the axes of the plan (x, y
## towards the mountain, height). The first two are measured.
const ROOMS := {
	"casa":
	{
		"wren": Vector3(17.6, 29.6, 10.5),
		"fuoco": [Vector3(18.6, 27.0, 12.1), Vector3(19.8, 32.9, 11.4)],
		"finestre": [Vector3(19.8, 32.0, 12.1), Vector3(16.6, 26.2, 11.8)],
		"letto": [Vector3(19.9, 27.2, 12.1), Vector3(14.8, 32.4, 11.3)],
	},
	"rimessa":
	{
		"wren": Vector3(31.4, 13.6, 3.5),
		"fondo": [Vector3(32.0, 10.8, 5.1), Vector3(34.6, 18.0, 5.0)],
		"mare": [Vector3(30.6, 17.2, 5.2), Vector3(35.5, 10.5, 5.2)],
		"focolare": [Vector3(33.8, 16.4, 5.1), Vector3(30.0, 17.8, 4.4)],
		"fuori": [Vector3(31.0, 5.5, 5.2), Vector3(34.0, 14.0, 5.3)],
	},
	"loggia":
	{
		"wren": Vector3(17.6, 13.4, 3.5),
		"ovest": [Vector3(21.9, 12.4, 5.2), Vector3(12.0, 14.9, 4.8)],
		"mare": [Vector3(13.2, 16.4, 5.1), Vector3(18.5, 9.0, 4.8)],
		"est": [Vector3(10.6, 11.4, 5.1), Vector3(20.0, 15.6, 4.6)],
		"fuori": [Vector3(16.5, 4.0, 5.2), Vector3(16.5, 14.0, 5.2)],
	},
	"locanda":
	{
		"wren": Vector3(17.0, 60.9, 23.0),
		"camino": [Vector3(15.6, 58.3, 24.8), Vector3(24.0, 59.6, 24.9)],
		"mare": [Vector3(22.8, 61.3, 24.7), Vector3(16.6, 55.5, 25.0)],
		"scala": [Vector3(19.0, 55.9, 24.7), Vector3(18.0, 63.5, 25.0)],
		"banco": [Vector3(18.8, 57.6, 24.6), Vector3(12.5, 60.3, 24.4)],
		"soppalco": [Vector3(13.9, 61.4, 28.1), Vector3(23.0, 58.4, 25.2)],
		"fuori": [Vector3(18.0, 50.5, 24.6), Vector3(18.0, 58.0, 25.2)],
	},
}

var _level: NarrowsPorto
var _camera: Camera3D
var _folder := ""
var _result := {}
var _size := NATIVE


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	_folder = args[0] if not args.is_empty() else "user://stanze"
	var seconds := float(args[1]) if args.size() > 1 else 20.0
	var rooms: Array = Array(args[2].split(",")) if args.size() > 2 else ROOMS.keys()
	if args.has("prova"):
		_size = TRY_OUT
	elif args.has("1920x1080"):
		_size = FULL_HD
	DirAccess.make_dir_recursive_absolute(_folder)
	var driver := OS.get_video_adapter_driver_info()
	_result = {
		"scheda": RenderingServer.get_video_adapter_name(),
		"driver": " ".join(driver),
		"godot": Engine.get_version_info()["string"],
		"secondi_per_punto": seconds,
		"prova": _size == TRY_OUT,
		"finito": false,
		"punti": [],
		"voci": [],
	}
	_plain_graphics()
	_fill_the_screen()
	_level = (load(LEVEL) as PackedScene).instantiate()
	add_child(_level)
	_level.player.read_device_input = false
	_level.get_node("Overlay").hide()
	_level.get_node("DayNightCycle").day_minutes = 0.0
	_camera = Camera3D.new()
	_camera.near = 0.05
	# It jumps from view to view: smoothed between two of them it would draw the one before.
	_camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_camera.fov = SPAN
	_camera.keep_aspect = Camera3D.KEEP_WIDTH
	add_child(_camera)
	_camera.make_current()
	await _wait(WARM_UP)
	GameSession.graphics.apply_picture(get_viewport(), _level)
	await _wait(SETTLE)
	if not await _is_native():
		return
	for room: String in rooms:
		_level._put(_from_plan(ROOMS[room]["wren"]), 0.0)
		for hour in PHOTO_HOURS:
			_set_hour(hour)
			for title: String in ROOMS[room]:
				if title != "wren":
					_look(ROOMS[room][title])
					await _wait(SETTLE)
					await RenderingServer.frame_post_draw
					var file := "%s/%s_%s_%s.jpg" % [_folder, room, title, _clock_of(hour)]
					get_viewport().get_texture().get_image().save_jpg(file, 0.92)
	if seconds > 0.0:
		for room: String in rooms:
			_level._put(_from_plan(ROOMS[room]["wren"]), 0.0)
			await _cool_down()
			for hour in BENCH_HOURS:
				_set_hour(hour)
				for title: String in ROOMS[room].keys().slice(1, 3):
					_look(ROOMS[room][title])
					await _wait(WARM_UP)
					if not await _is_native():
						return
					var point := {"stanza": room, "vista": title, "ora": _clock_of(hour)}
					point.merge(await _measure(seconds))
					_result["punti"].append(point)
					print(point)
					_write()
	if args.has("voci"):
		for spot: Array in ITEM_VIEWS:
			if rooms.has(spot[0]) and not await _measure_items(spot[0], spot[1], spot[2]):
				return
	_result["finito"] = true
	_write()
	print("STANZE FINITE")
	get_tree().quit()


## Every part of the picture taken away in turn in one view, then FSR 2. False if the picture is not
## the right one.
func _measure_items(room: String, title: String, hour: float) -> bool:
	_level._put(_from_plan(ROOMS[room]["wren"]), 0.0)
	_set_hour(hour)
	_look(ROOMS[room][title])
	await _cool_down()
	await _wait(WARM_UP)
	if not await _is_native():
		return false
	var seconds := ITEM_SECONDS if _size != TRY_OUT else 0.5
	var items := Items.new(_level, get_viewport())
	for item in Items.ITEMS:
		items.take_away(item)
		await _wait(SETTLE)
		await _note_item(room, title, hour, item, seconds)
	items.put_back()
	var view := get_viewport()
	view.scaling_3d_scale = FSR_SHARE
	view.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR2
	await _wait(WARM_UP)
	await _note_item(room, title, hour, "FSR 2 qualità", seconds)
	view.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR
	view.scaling_3d_scale = 1.0
	await _wait(SETTLE)
	return true


func _note_item(room: String, title: String, hour: float, item: String, seconds: float) -> void:
	var file := "%s/voce_%s_%s.png" % [_folder, room, item.replace(",", "").replace(" ", "_")]
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(file)
	var point := {"stanza": room, "vista": title, "ora": _clock_of(hour), "voce": item}
	point.merge(await _measure(seconds))
	_result["voci"].append(point)
	print(point)
	_write()


## Waits, drawing very little, until the card is cool enough to give its best again.
func _cool_down() -> void:
	if _sensors().is_empty():
		return
	Engine.max_fps = 5
	var end := Time.get_ticks_msec() + int(COOLING * 1000.0)
	while Time.get_ticks_msec() < end and int(_sensors().get("temperatura", 0)) > COOL:
		await _wait(3.0)
	Engine.max_fps = 0


## Temperature, clock, power and load of the card, or nothing where they cannot be read.
static func _sensors() -> Dictionary:
	var told: Array = []
	var ask := ["--query-gpu=" + SENSORS, "--format=csv,noheader,nounits"]
	if OS.execute("nvidia-smi", ask, told) != 0 or told.is_empty():
		return {}
	var read := str(told[0]).strip_edges().split_floats(",")
	if read.size() < 4:
		return {}
	return {"temperatura": read[0], "mhz": read[1], "watt": read[2], "uso": read[3]}


## The settings saved on this computer must not lower the picture behind our back: the usual ones of
## the game, by hand, every pixel drawn. Nothing is saved.
func _plain_graphics() -> void:
	var settings: GraphicsSettings = GameSession.graphics
	var usual := GraphicsSettings.new()
	settings.auto = false
	settings.automatic = null
	settings.quality = GraphicsSettings.Quality.HIGH
	settings.render_scale = 0
	settings.upscaler = GraphicsSettings.Upscaler.SIMPLE
	settings.antialiasing = usual.antialiasing
	settings.vsync = false
	Engine.max_fps = 0
	Engine.time_scale = 1.0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)


func _fill_the_screen() -> void:
	var window := get_window()
	if DisplayServer.screen_get_size(window.current_screen) == _size:
		window.mode = Window.MODE_EXCLUSIVE_FULLSCREEN
	else:
		window.mode = Window.MODE_WINDOWED
		window.borderless = true
		window.size = _size


## The first start asks about accessibility and holds the game: here nobody answers.
func _let_it_run() -> void:
	for screen in get_tree().root.find_children("*", "PresetScreen", true, false):
		screen.queue_free()
	get_tree().paused = false


## The pixels of the picture itself: the size of its texture is told in units of the interface.
func _drawn_size() -> Vector2i:
	await RenderingServer.frame_post_draw
	return get_viewport().get_texture().get_image().get_size()


## Whether what is on screen is what we say we measure; if not, says why and closes with an error.
func _is_native() -> bool:
	var drawn := await _drawn_size()
	var view := get_viewport()
	if drawn == _size and is_equal_approx(view.scaling_3d_scale, 1.0) and not get_tree().paused:
		return true
	_result["errore"] = (
		"immagine %s, scala 3D %.2f, in pausa %s: servono %s, 1.00, false"
		% [drawn, view.scaling_3d_scale, get_tree().paused, _size]
	)
	printerr("STANZE FERMATE: ", _result["errore"])
	_write()
	get_tree().quit(1)
	return false


func _write() -> void:
	var report := FileAccess.open(_folder + "/misure.json", FileAccess.WRITE)
	report.store_string(JSON.stringify(_result, "\t") + "\n")
	report.close()
	var page := FileAccess.open(_folder + "/misure.md", FileAccess.WRITE)
	page.store_string(page_of(_result))
	page.close()


## The measures as a page to read, with what each part of the picture costs.
static func page_of(result: Dictionary) -> String:
	var lines: Array[String] = ["# Stanze del porto", ""]
	var title := "%s, driver %s, %s."
	lines.append(title % [result["scheda"], result["driver"], result["godot"]])
	if result["prova"]:
		lines.append("**Prova senza scheda grafica: i tempi non valgono.**")
	var head := "| GPU ms | Fps | Ombre, milioni | Memoria MB | Gradi | Risoluzione |"
	var ruler := "|---|---|---|---|---|---|"
	lines.append_array(["", "| Vista " + head, "|---" + ruler])
	for point: Dictionary in result["punti"]:
		var view := "%s, %s, %s" % [point["stanza"], point["vista"], point["ora"]]
		lines.append("| %s %s" % [view, _row_of(point)])
	var whole := {}
	for point: Dictionary in result["voci"]:
		var room: String = point["stanza"]
		if not whole.has(room):
			whole[room] = point["ms_gpu"]
			var view := "%s, %s, %s" % [room, point["vista"], point["ora"]]
			lines.append_array(["", "## Voce per voce: " + view, ""])
			lines.append_array(["| Tolta | Risparmio ms " + head, "|---|---" + ruler])
		var saved: float = whole[room] - point["ms_gpu"]
		lines.append("| %s | %.2f %s" % [point["voce"], saved, _row_of(point)])
	return "\n".join(lines) + "\n"


static func _row_of(point: Dictionary) -> String:
	var card: Dictionary = point["scheda"]
	return (
		"| %.2f | %.1f | %.1f | %.0f | %s | %s |"
		% [
			point["ms_gpu"],
			point["fps_medi"],
			point["milioni_di_triangoli_nelle_ombre"],
			point["mb_video"],
			card.get("temperatura", "–"),
			point["risoluzione"],
		]
	)


func _set_hour(hour: float) -> void:
	_level.get_node("DayNightCycle").time_of_day = hour
	_level.get_node("DayNightCycle").apply()


func _look(way: Array) -> void:
	_camera.look_at_from_position(_from_plan(way[0]), _from_plan(way[1]))
	_camera.make_current()


## Frames and GPU time of `seconds` from where the camera is.
func _measure(seconds: float) -> Dictionary:
	await CardRest.rest(get_tree())
	var view := get_viewport().get_viewport_rid()
	var size := await _drawn_size()
	RenderingServer.viewport_set_measure_render_time(view, true)
	for i in 10:  # reading the picture back has stopped the card for a moment
		await get_tree().process_frame
	var times: Array[float] = []
	var gpu: Array[float] = []
	var drawing: Array[float] = []
	var playing: Array[float] = []
	var last := Time.get_ticks_usec()
	var end := last + int(seconds * 1e6)
	while last < end:
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		times.append((now - last) / 1e6)
		gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(view))
		drawing.append(
			(
				RenderingServer.viewport_get_measured_render_time_cpu(view)
				+ RenderingServer.get_frame_setup_time_cpu()
			)
		)
		playing.append(Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0)
		last = now
	# Read at once, while the card is still at work.
	var card := _sensors()
	var kind := RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW
	times.sort()
	var worst := times.slice(-maxi(1, times.size() / 100))
	return {
		"scheda": card,
		"milioni_di_triangoli_nelle_ombre": snappedf(_drawn(view, kind) / 1e6, 0.1),
		"risoluzione": "%dx%d" % [size.x, size.y],
		"scala_3d": get_viewport().scaling_3d_scale,
		"ms_gpu": snappedf(_sum(gpu) / gpu.size(), 0.01),
		"ms_cpu_disegno": snappedf(_sum(drawing) / drawing.size(), 0.01),
		"ms_cpu_gioco": snappedf(_sum(playing) / playing.size(), 0.01),
		"fps_medi": snappedf(times.size() / _sum(times), 0.1),
		"fps_1_basso": snappedf(worst.size() / _sum(worst), 0.1),
		"milioni_di_triangoli":
		snappedf(_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, 0.1),
		"mb_video": roundi(_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576.0),
	}


static func _drawn(view: RID, kind: RenderingServer.ViewportRenderInfoType) -> float:
	var what := RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME
	return float(RenderingServer.viewport_get_render_info(view, kind, what))


static func _info(what: RenderingServer.RenderingInfo) -> float:
	return float(RenderingServer.get_rendering_info(what))


func _wait(seconds: float) -> void:
	_let_it_run()
	await get_tree().create_timer(seconds, true, false, true).timeout
	_let_it_run()


static func _sum(numbers: Array) -> float:
	return numbers.reduce(func(total: float, one: float) -> float: return total + one, 0.0)


static func _clock_of(hour: float) -> String:
	return "%02d-%02d" % [int(hour), roundi(fmod(hour, 1.0) * 60.0)]


static func _from_plan(at: Vector3) -> Vector3:
	return Vector3(at.x, at.z, -at.y)
