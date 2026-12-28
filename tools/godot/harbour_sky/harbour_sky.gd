## The new harbour under true skies and under ours, from the same places and with the sun on the
## same side (README.md here). The true sky is a photo all around: it is the background and it
## lights the harbour. Ours is what the game shows today at that hour and in that weather.
## Exposure and tone are those of the harbour on both sides.
## Keys: 1-5 the weather, V true or ours, C the next place, space stops the time.
##
## Pictures and films, after `harbour_sky.tscn --`:
## <out_dir> <places> <seconds> <fps> <width> <height> [weathers|all] [sides|all] [changes]
## writes <out_dir>/<place>/<weather>_<side>/0000.jpg; confronto.py puts them side by side.
## `changes` tries other values on our side, as JSON: {"sky": {shader parameter: value},
## "environment": {property: value}, "sun": {property: value}}. A colour is "#rrggbb".
## {"sagome": true} saves the shapes without light too, for sagome.py.
extends Node

const PORT := "res://src/levels/narrows_porto/narrows_porto.tscn"
const PHOTO_SKY := preload("res://tools/godot/water_tanks/tank_sky.gdshader")
const SHAPES := preload("res://tools/godot/harbour_sky/sagome.gdshader")
const FOLDER := "res://tools/godot/harbour_sky/"
## Wren standing still, only for the place that looks at them.
const WREN := "res://assets/art/3d/characters/wren/char_wren_v01.glb"
const WREN_AT := Vector3(21.6, 6.0, -7.6)
const SIDES: Array[String] = ["vero", "nostro"]
## Eye, point looked at, angle of view (degrees).
const PLACES: Dictionary[String, Array] = {
	"largo": [Vector3(27.0, 1.7, 9.0), Vector3(12.0, 5.2, -14.0), 62.0],
	"mare": [Vector3(25.5, 5.15, -6.6), Vector3(-6.0, 6.6, -14.0), 62.0],
	"cielo": [Vector3(25.5, 5.15, -6.6), Vector3(4.0, 13.0, 2.0), 75.0],
	"sole": [Vector3(6.0, 6.2, -7.0), Vector3(-9.0, 7.4, -22.0), 70.0],
	"stanza": [Vector3(16.6, 12.5, -32.0), Vector3(16.0, 11.7, -26.2), 70.0],
	"wren": [Vector3(24.0, 5.1, -6.2), Vector3(21.2, 4.6, -7.9), 48.0],
	"selciato": [Vector3(12.0, 5.2, -1.2), Vector3(16.5, 3.5, -5.5), 62.0],
	"selciato_vicino": [Vector3(14.0, 4.55, -3.4), Vector3(15.3, 3.5, -4.9), 52.0],
	"pietra": [Vector3(24.6, 5.0, -5.4), Vector3(18.0, 3.6, -12.6), 55.0],
}
## Seconds the clouds and the sea run before the first picture.
const EARLY := 20.0
const SETTLE := 10
## Frames it needs after the picture changes size.
const FITS := 4
## Contrast that the eye still sees at the distance called visibility: ln(1 / 0.02).
const LAST_SEEN := 3.912

var weather := 0
var side := 1
var place := 0
var running := true

var _specs: Array = []
var _port: NarrowsPorto
var _clock: DayNightCycle
var _camera := Camera3D.new()
var _ours: Sky
var _photos: Dictionary[String, Sky] = {}
var _changes: Dictionary = {}
var _words := Label.new()


func _ready() -> void:
	_specs = JSON.parse_string(FileAccess.get_file_as_string(FOLDER + "cieli/condizioni.json"))
	_port = (load(PORT) as PackedScene).instantiate()
	_port.with_player = false
	add_child(_port)
	_clock = _port.get_node("DayNightCycle") as DayNightCycle
	_camera.far = 4000.0
	add_child(_camera)
	_camera.make_current()
	# The clock reads its hours and hangs rain and clouds.
	for i in 3:
		await get_tree().process_frame
	_ours = _port.environment.sky
	var args := OS.get_cmdline_user_args()
	if args.size() >= 6:
		if "wren" in args[1].split(","):
			_stand_wren()
		_film(args)
		return
	_words.position = Vector2(24.0, 18.0)
	add_child(_words)
	_show()


func _stand_wren() -> void:
	var body := (load(WREN) as PackedScene).instantiate() as Node3D
	_port.add_child(body)
	var ground := (_port.get_node("Rain") as HarbourRain).highest_over(WREN_AT)
	body.position = Vector3(WREN_AT.x, ground, WREN_AT.z)
	body.rotation.y = 1.0


func _process(delta: float) -> void:
	if _ours != null and running and OS.get_cmdline_user_args().is_empty():
		_clock.call("_move_clouds", delta)


func _unhandled_input(event: InputEvent) -> void:
	var key := event as InputEventKey
	if _ours == null or key == null or not key.pressed or key.echo:
		return
	match key.physical_keycode:
		KEY_V:
			side = 1 - side
		KEY_C:
			place = (place + 1) % PLACES.size()
		KEY_SPACE:
			running = not running
			_port.get_node("Sea").set_process(running)
		_:
			var asked := key.physical_keycode - KEY_1
			if asked < 0 or asked >= _specs.size():
				return
			weather = asked
	_show()


func _show() -> void:
	var spec: Dictionary = _specs[weather]
	_words.text = "%s, %s   (1-5 tempo, V vero o nostro, C luogo)" % [spec["nome"], SIDES[side]]
	light(spec, side == 0)
	_look(PLACES.keys()[place])


func _look(where: String) -> void:
	_camera.fov = PLACES[where][2]
	_camera.look_at_from_position(PLACES[where][0], PLACES[where][1])


## Lights the harbour for `spec`: with the photo when `true_sky`, or as the game does today.
func light(spec: Dictionary, true_sky: bool) -> void:
	_port.environment.sky = _ours
	as_the_game(_port, float(spec["ora"]), spec["gioco"])
	if true_sky:
		(_port.get_node("RainWeather") as RainWeather).amount = 0.0
		(_port.get_node("Rain") as HarbourRain).set_soak(0.0)
		# What weighs on ground and sea: the shadows of our clouds are not those of the photo.
		(_port.get_node("CloudShadows") as Node3D).visible = false
		_light_as_photo(spec)
	else:
		_try(_port.environment)


## The weather `game` ("coperto" and "pioggia" from 0 to 1, "foschia" as its mist or none) at
## `hour`, with the tools the game has today. The clock stands still.
static func as_the_game(port: NarrowsPorto, hour: float, game: Dictionary) -> void:
	var clock := port.get_node("DayNightCycle") as DayNightCycle
	# The clock runs the weather of the game: a day with this much of a shower at this hour.
	clock.set("_showers", {"chance": 1.0, "hours": 9.0, "peak": game.get("coperto", 0.0)})
	clock.day = _wet_day(hour) if game.has("coperto") else 0
	clock.time_of_day = hour
	clock.day_minutes = 0.0
	clock.set_process(false)
	var weather := port.get_node("Weather") as HarbourWeather
	weather.overcast = game.get("coperto", 0.0)
	weather.mist = 1.0 if game.has("foschia") else 0.0
	clock.apply()
	var rain := float(game.get("pioggia", 0.0))
	(port.get_node("RainWeather") as RainWeather).amount = rain
	(port.get_node("Rain") as HarbourRain).set_soak(rain)
	(port.get_node("CloudShadows") as Node3D).visible = true
	port.sun.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_AND_SKY
	port.environment.fog_sky_affect = 0.0


func _light_as_photo(spec: Dictionary) -> void:
	var sun := _port.sun
	var environment := _port.environment
	var toward := sun.global_basis.z
	# The photo turns until its sun stands where the sun of the game stands.
	var turn := float(spec["sole_colonna"]) - atan2(toward.x, -toward.z) / TAU
	turn += float(spec.get("gira", 0.0)) / 360.0
	environment.sky = _photo(spec, turn)
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	environment.ambient_light_sky_contribution = 1.0
	environment.ambient_light_energy = 1.0
	environment.fog_density = 0.0
	sun.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	sun.light_energy = spec["sole_forza"]
	var tint: Array = spec["sole_colore"]
	sun.light_color = Color(tint[0], tint[1], tint[2]).linear_to_srgb()
	var up := deg_to_rad(float(spec["sole_gradi"]))
	var flat := Vector3(toward.x, 0.0, toward.z).normalized()
	if float(spec["sole_forza"]) > 0.0:
		sun.basis = Basis.looking_at(-(flat * cos(up) + Vector3.UP * sin(up)))
		var glint := minf(sun.light_energy, 0.99)
		var way := sun.basis.z
		RenderingServer.global_shader_parameter_set(
			&"sun_glint", Vector4(way.x, way.y, way.z, glint)
		)
	else:
		RenderingServer.global_shader_parameter_set(&"sun_glint", Vector4.ZERO)
	if spec.has("visibilita"):
		# Mist takes the light of the sky it stands in; its thickness is the law of visibility.
		environment.fog_density = LAST_SEEN / float(spec["visibilita"])
		var air: Array = spec["aria"]
		environment.fog_light_color = Color(air[0], air[1], air[2]).linear_to_srgb()


func _photo(spec: Dictionary, turn: float) -> Sky:
	var title: String = spec["cielo"]
	if not _photos.has(title):
		var paint := ShaderMaterial.new()
		paint.shader = PHOTO_SKY
		var picture := Image.load_from_file(FOLDER + "cieli/%s.hdr" % title)
		paint.set_shader_parameter(&"photo", ImageTexture.create_from_image(picture))
		paint.set_shader_parameter(&"gain", float(spec["guadagno"]))
		paint.set_shader_parameter(&"ceiling", float(spec["tetto"]))
		var sky := Sky.new()
		sky.sky_material = paint
		_photos[title] = sky
	(_photos[title].sky_material as ShaderMaterial).set_shader_parameter(&"turn", turn)
	return _photos[title]


## A day of the game when it is raining its most at `hour`.
static func _wet_day(hour: float) -> int:
	for day in range(1, 400):
		if Showers.amount(day, hour, {"chance": 1.0, "hours": 9.0, "peak": 1.0}) > 0.99:
			return day
	return 0


func _try(environment: Environment) -> void:
	var paint := environment.sky.sky_material as ShaderMaterial
	for title: String in _changes.get("sky", {}):
		paint.set_shader_parameter(title, _value(_changes["sky"][title]))
	for title: String in _changes.get("environment", {}):
		environment.set(title, _value(_changes["environment"][title]))
	for title: String in _changes.get("sun", {}):
		_port.sun.set(title, _value(_changes["sun"][title]))


static func _value(said: Variant) -> Variant:
	return Color(said) if said is String else said


func _film(args: PackedStringArray) -> void:
	var fps := float(args[3])
	var frames := maxi(roundi(float(args[2]) * fps), 1)
	var whole := Vector2i(int(args[4]), int(args[5]))
	# The depth copy is empty with it on a computer without a graphics card (E-207).
	get_viewport().msaa_3d = Viewport.MSAA_DISABLED
	var weathers := PackedStringArray()
	if args.size() > 6 and args[6] != "all":
		weathers = args[6].split(",")
	var sides := PackedStringArray(SIDES)
	if args.size() > 7 and args[7] != "all":
		sides = args[7].split(",")
	_changes = JSON.parse_string(args[8]) if args.size() > 8 else {}
	var sea := _port.get_node("Sea") as HarbourSea
	for spec: Dictionary in _specs:
		if not weathers.is_empty() and not String(spec["nome"]) in weathers:
			continue
		for shown in sides:
			light(spec, shown == "vero")
			for where in args[1].split(","):
				_look(where)
				var folder := args[0].path_join(where).path_join("%s_%s" % [spec["nome"], shown])
				DirAccess.make_dir_recursive_absolute(folder)
				sea.time = EARLY
				# Without a graphics card a large frame takes long: the place settles in a small one.
				get_window().size = whole / 4 if whole.x > 1280 else whole
				for i in SETTLE:
					await get_tree().process_frame
				get_window().size = whole
				for i in FITS:
					await get_tree().process_frame
				for n in frames:
					sea.time = EARLY + n / fps
					_clock.call("_move_clouds", 1.0 / fps)
					await RenderingServer.frame_post_draw
					get_viewport().get_texture().get_image().save_jpg(
						folder.path_join("%04d.jpg" % n), 0.93
					)
				if _changes.get("sagome", false):
					await _save_shapes(folder.path_join("sagome.png"))
				print(folder)
	get_tree().quit()


func _save_shapes(path: String) -> void:
	var paint := ShaderMaterial.new()
	paint.shader = SHAPES
	paint.render_priority = Material.RENDER_PRIORITY_MAX
	var sheet := MeshInstance3D.new()
	var quad := QuadMesh.new()
	quad.size = Vector2(2.0, 2.0)
	sheet.mesh = quad
	sheet.material_override = paint
	sheet.extra_cull_margin = 16384.0
	add_child(sheet)
	# No tone, no glow: the distance as it is.
	_camera.environment = Environment.new()
	for i in 2:
		await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(path)
	_camera.environment = null
	sheet.free()
