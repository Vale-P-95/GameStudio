## What the new harbour of The Narrows costs on the screen it is meant for: 2560x1440, native, high
## quality, Wren with her weapons. It looks for its three worst points along the routes, then draws
## each of them whole and without one voice at a time (shadows, lights, sea, Wren...), at noon and
## at sunset, and sets the native picture beside the one rebuilt by FSR 2.
##
## Usage, one command, under eight minutes:
##   godot --path . --disable-vsync res://tools/godot/harbour_cost.tscn -- <folder> [WxH] [riva]
##   [insieme] [definitivo] [punti=costi.json]
## With `definitivo` the definitive Wren takes the place of today's in one more picture.
## With `insieme` every view is measured whole and never taken apart; with `punti=`
## it stands in the places of an earlier run: a second size of the picture takes two minutes.
## With `prova` it draws a few frames only, to prove that it runs: the figures are worth nothing.
## With `riva` it stands where rocks and plants fill the view, and looks for no other point.
## It takes the whole screen. It writes costi.json, costi.md and the pictures into <folder>, after
## every view, so that a run cut short still leaves what it measured. It stops with an error, and
## measures nothing, on a screen that is not of the size asked for.
extends Node

const CardRest := preload("res://tools/godot/card_rest.gd")
const LEVEL := "res://src/levels/narrows_porto/narrows_porto.tscn"
const WHOLE := "tutto acceso"
const FEWER := "tre quarti dei pixel"
const BED_OUT := "fondale fuori dalle ombre"
const MORE_PLACES := "posti in più per le ombre"
## How the engine shares out the shadow map of the lamps by itself.
const OLD_SHARES: Array[Viewport.PositionalShadowAtlasQuadrantSubdiv] = [
	Viewport.SHADOW_ATLAS_QUADRANT_SUBDIV_4,
	Viewport.SHADOW_ATLAS_QUADRANT_SUBDIV_4,
	Viewport.SHADOW_ATLAS_QUADRANT_SUBDIV_16,
	Viewport.SHADOW_ATLAS_QUADRANT_SUBDIV_64,
]
## The definitive Wren in the place of the one of today, still, with the same weapons.
const SWAPPED := "Wren definitivo al posto di quello di oggi"
const NEW_WREN := "res://assets/art/3d/characters/wren/definitivo"
## Inside the boat house and the house, looking at the openings: x, z, height, heading in w.
const ROOM_SPOTS: Array[Vector4] = [
	Vector4(31.4, 3.6, -13.6, PI),
	Vector4(17.6, 10.6, -29.6, PI),
]
const REBUILT := "FSR 2 qualità (67%)"
const FULL_SIZE := Vector2i(2560, 1440)
## The share of each side that FSR 2 calls "Quality".
const QUALITY_SCALE := 0.67
## The sizes harbour_options tries besides that one.
const SMALLER: Dictionary[String, float] = {
	"FSR 2 al 77%": 0.77,
	"FSR 2 al 67%": 0.67,
	"FSR 2 al 59%": 0.59,
	"FSR 2 al 50%": 0.5,
}
const POINTS := 3
## The worst points are as far apart as this (m), or they would be the same one.
const APART := 9.0
## A place to look from every so many metres of a route, looking both ways.
const STRIDE := 5.0
## The same without a graphics card, where only the working of the bench is tried.
const LONG_STRIDE := 40.0
## Physics ticks Wren takes to stand and the camera to find its place.
const STAND := 8
const SETTLE := 6
## Farther than this from her (m) the camera has been left in another place.
const FARTHEST := 8.0
## How far the eye of the game is from her face (m): it chooses how fine her meshes are.
const NEW_WREN_FROM := 4.2
## The budgets of a frame at 60 and at 30 frames a second (ms).
const BUDGET_60 := 16.7
const BUDGET_30 := 33.3
## A frame this many times the median one is a jerk.
const JERK := 2.0
## Looking for the dearest points, the card may rest every so many places.
const REST_EVERY := 10
const WARM_UP := 30
const MEASURED := 90
const LOOKED := 15
## No second round begins when it would end after this (s).
const LAST_START := 420.0
## The camera turns this much a frame before a moving picture (degrees), for so many frames.
const TURN := 0.4
const TURNING := 45
## Where the shore fills the view: x and z, the height to look for the ground from, heading in w.
const SHORE_SPOTS: Array[Vector4] = [
	Vector4(38.0, 0.6, 12.0, -0.63),
	Vector4(27.75, 0.6, 13.0, 0.24),
	Vector4(-15.5, 23.4, -51.7, 1.25),
]
## The crane and the tower from the quay, always looked at: x and z, height, heading in w.
const QUAY_SPOT := Vector4(19.0, 4.1, -4.2, 1.57)
## The works of the harbour, by name in the table and node that draws them.
const WORKS: Dictionary[String, NodePath] = {
	"torre": ^"Torre",
	"gru": ^"Gru",
	"scala e scivolo": ^"Riva",
}
## What rocks and plants of the shore are called in the table, and the nodes that draw them.
const SHORE: Dictionary[String, NodePath] = {
	"rocce della rupe": ^"Rocks",
	"massi della riva": ^"Boulders",
	"piante basse della riva": ^"Plants",
	"pini": ^"Pines",
	"angolo delle pozze": ^"TideCorner",
	"tutta la riva": ^".",
}
const MB := 1048576.0

var _level: NarrowsPorto
## The camera of the game, and the one that keeps its place while a view is measured.
var _eye: Camera3D
var _camera: Camera3D
var _folder := ""
var _software := false
## The lights to look in: all of them, or only those named among the arguments.
var _lights: Array[String] = []
## The scene that is measured.
var _scene := LEVEL
## How the picture is rebuilt when the level opens. FSR 2 switched on over a level already built
## leaves the sparks of the fires with an old buffer, and every picture with a fire in view writes
## "uniform_set is null" in the log: who measures with FSR 2 opens with it.
var _upscaler := GraphicsSettings.Upscaler.SHARP
## Share of the screen the 3D is drawn at when nothing else is asked.
var _whole_scale := 1.0
## What is really drawn, in pixels.
var _size := Vector2i.ZERO
var _began := 0
## What each voice changes: [object, property, value].
var _voices: Dictionary[String, Array] = {}
## Nodes that would put it back at the next frame, by voice.
var _stilled: Dictionary[String, Array] = {}
var _absent: Array[String] = []
## Kept alive: it follows the eyes and the skin of the definitive Wren.
var _new_dress: WrenMateriali
## Places where the eye of the game may come too near to see her.
var _rooms: Array[Vector4] = []
var _rows: Array[Dictionary] = []
var _pictures: Dictionary[String, Image] = {}
var _found: Dictionary = {}
## What went wrong: with any of it the run does not count.
var _faults: Array[String] = []


func _ready() -> void:
	_began = Time.get_ticks_msec()
	# It goes on while the level is held still for the pictures.
	process_mode = Node.PROCESS_MODE_ALWAYS
	var args := OS.get_cmdline_user_args()
	_folder = args[0] if args.size() > 0 else "user://harbour_cost"
	var every := NarrowsPorto.LIGHTS.keys()
	var asked := every.filter(func(light: String) -> bool: return args.has(light))
	_lights.assign(every if asked.is_empty() else asked)
	var size := FULL_SIZE
	if args.size() > 1:
		var sides := args[1].split("x")
		size = Vector2i(int(sides[0]), int(sides[1]))
	DirAccess.make_dir_recursive_absolute(_folder)
	_software = _only_a_try(args)
	if not await _fill_screen(size):
		get_tree().quit(1)
		return
	await _open_level()
	_find_voices()
	var only_whole := args.has("insieme")
	if only_whole:
		_voices.clear()
	if args.has("definitivo") and not RealWren.enabled():
		_bring_new_wren()
	var spots := _spots_of(args)
	if spots.is_empty() and args.has("riva"):
		spots = _shore_spots()
	elif spots.is_empty():
		spots = await _worst_spots()
		spots.append_array(_standing([QUAY_SPOT]))
	if args.has("definitivo") and not RealWren.enabled():
		_rooms = _standing(ROOM_SPOTS)
		spots.append_array(_rooms)
	spots = _more_spots(spots)
	_found["punti"] = spots.map(func(at: Vector4) -> Array: return [at.x, at.y, at.z, at.w])
	if spots.is_empty():
		_faults.append("nessun punto con terra sotto")
	# Without a graphics card this only proves that everything runs: one place in each light will do.
	if _software:
		spots = spots.slice(-1)
	for light: String in _lights:
		for spot in spots:
			await _go(light, spot)
			await _round(light, spot)
			if not only_whole:
				await _compare(light, spot)
			_write()
	for light: String in _lights:
		for spot in spots:
			if _spent() > LAST_START and not _software:
				continue
			await _go(light, spot)
			await _round(light, spot)
			_write()
	for title in _pictures:
		_pictures[title].save_png(_folder.path_join(title + ".png"))
	_write()
	print("HARBOUR|END|%.0f s" % _spent())
	get_tree().quit(0 if _faults.is_empty() else 1)


## Without a graphics card, or when asked with `prova`, a few frames only prove that it all runs.
static func _only_a_try(args: PackedStringArray) -> bool:
	return args.has("prova") or RenderingServer.get_video_adapter_name().contains("llvmpipe")


## The places to look from along `routes`: x and z, the height to look for the ground from, and the
## heading (radians) in w. The heights of a route are those of its two ends.
static func stops_along(routes: Dictionary, stride: float) -> Array[Vector4]:
	var stops: Array[Vector4] = []
	for title: String in routes:
		var points: Array = routes[title]["punti"]
		var length := 0.0
		for i in range(1, points.size()):
			length += _flat(points[i]).distance_to(_flat(points[i - 1]))
		var from := float(points[0][1])
		var climb := float(routes[title]["arrivo"]) - from
		var walked := 0.0
		for i in range(1, points.size()):
			var start := _flat(points[i - 1])
			var way := _flat(points[i]) - start
			var parts := maxi(1, ceili(way.length() / stride))
			for part in parts:
				var at := start + way * (part + 0.5) / parts
				var high := from + climb * (walked + way.length() * (part + 0.5) / parts) / length
				var yaw := atan2(-way.x, -way.y)
				stops.append(Vector4(at.x, high, at.y, yaw))
				stops.append(Vector4(at.x, high, at.y, yaw + PI))
			walked += way.length()
	return stops


## The `count` dearest of `seen` ({"at": Vector4, "ms": float}), no two nearer than `apart`.
static func dearest(seen: Array[Dictionary], count: int, apart: float) -> Array[Vector4]:
	var sorted := seen.duplicate()
	sorted.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["ms"] > b["ms"])
	var chosen: Array[Vector4] = []
	for one: Dictionary in sorted:
		var at: Vector4 = one["at"]
		var alone := true
		for other in chosen:
			alone = alone and _place(at).distance_to(_place(other)) >= apart
		if alone:
			chosen.append(at)
		if chosen.size() == count:
			break
	return chosen


## The table of one view: what each voice saves, the dearest first. `rows` may hold a voice more
## than once: its rounds are put together, the worst frame is the worst of them all.
static func table(rows: Array[Dictionary]) -> String:
	var voices: Dictionary[String, Dictionary] = {}
	for row in rows:
		var kept: Dictionary = voices.get_or_add(
			row["voce"], {"gpu": 0.0, "medio": 0.0, "peggiore": 0.0, "volte": 0, "row": row}
		)
		kept["gpu"] += float(row["gpu_ms"])
		kept["medio"] += float(row["medio_ms"])
		kept["peggiore"] = maxf(kept["peggiore"], row["peggiore_ms"])
		kept["volte"] += 1
	var whole := float(voices[WHOLE]["gpu"]) / int(voices[WHOLE]["volte"])
	var names := voices.keys()
	names.sort_custom(
		func(a: String, b: String) -> bool:
			if a == WHOLE or b == WHOLE:
				return a == WHOLE
			var left: float = float(voices[a]["gpu"]) / int(voices[a]["volte"])
			return left < float(voices[b]["gpu"]) / int(voices[b]["volte"])
	)
	var lines: Array[String] = [
		"| Voce | GPU ms | Risparmio ms | Medio | Peggiore | Triangoli (M) | Memoria MB | 3D disegnato |",
		"|---|---|---|---|---|---|---|---|",
	]
	for title: String in names:
		var kept := voices[title]
		var times := int(kept["volte"])
		var gpu: float = kept["gpu"] / times
		var row: Dictionary = kept["row"]
		var saved := "–" if title == WHOLE else "%.2f" % (whole - gpu)
		(
			lines
			. append(
				(
					"| %s | %.2f | %s | %.2f | %.2f | %.2f | %.0f | %s |"
					% [
						title if title in [WHOLE, REBUILT, SWAPPED] else "senza " + title,
						gpu,
						saved,
						kept["medio"] / times,
						kept["peggiore"],
						float(row["triangoli"]) / 1e6,
						row["memoria_mb"],
						row["risoluzione"],
					]
				)
			)
		)
	return "\n".join(lines)


static func _flat(point: Array) -> Vector2:
	return Vector2(point[0], point[2])


static func _place(at: Vector4) -> Vector3:
	return Vector3(at.x, at.y, at.z)


## The whole screen, without borders that would eat some of the pixels.
func _fill_screen(size: Vector2i) -> bool:
	var window := get_window()
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	if DisplayServer.screen_get_size() == size:
		window.mode = Window.MODE_EXCLUSIVE_FULLSCREEN
	else:
		window.mode = Window.MODE_WINDOWED
		window.size = size
	await _frames(10)
	if get_viewport().get_texture().get_image().get_size() != size:
		# Some screens do not give themselves whole: a window without a frame is as good.
		window.mode = Window.MODE_WINDOWED
		window.borderless = true
		window.size = size
		window.position = DisplayServer.screen_get_position()
		await _frames(10)
	# Going full screen may bring the wait for the screen back.
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	# The picture itself: the size of its texture is counted in the units of the interface.
	_size = get_viewport().get_texture().get_image().get_size()
	if _size != size:
		_fail("chiesti %s, disegnati %s: nessuna misura" % [size, _size])
		return false
	return true


func _open_level() -> void:
	# The choices of the player are left alone: nothing here is saved.
	var graphics: GraphicsSettings = GameSession.graphics
	graphics.auto = false
	graphics.automatic = null
	graphics.quality = GraphicsSettings.Quality.HIGH
	graphics.render_scale = 0
	graphics.antialiasing = 1
	graphics.upscaler = _upscaler
	_level = (load(_scene) as PackedScene).instantiate()
	_level.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(_level)
	_level.get_node("Overlay").visible = false
	_level.player.read_device_input = false
	_eye = get_viewport().get_camera_3d()
	_camera = Camera3D.new()
	# It jumps from place to place: drawn between two ticks it would still look from the last one.
	_camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(_camera)
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	for i in 5:
		await get_tree().process_frame
	# The comfort preset screen opens on a first launch: it pauses the game and covers the view.
	for screen in get_tree().root.find_children("*", "PresetScreen", true, false):
		screen.queue_free()
	get_tree().paused = false


func _find_voices() -> void:
	var viewport := get_viewport()
	var picture := _level.environment
	_say("ombre del sole", [[_level.sun, &"shadow_enabled", false]])
	var open_sky := _level.get_node("OpenSky")
	_say("luce del cielo aperto e sua ombra", [[open_sky, &"visible", false]], [open_sky])
	var bounced: Array = []
	var local: Array = []
	var shadows: Array = []
	var keepers: Array[Node] = []
	for lamp: Light3D in (
		_level.find_children("*", "OmniLight3D", true, false)
		+ _level.find_children("*", "SpotLight3D", true, false)
	):
		if lamp.get_parent() not in keepers:
			keepers.append(lamp.get_parent())
		# Known by the corner that made them: by day the lanterns throw no shadow either, and they
		# went by mistake among the bounced lights (E-285).
		var corner := lamp.get_parent() as FinishedCorner
		if corner != null and lamp in corner.get("_lamps"):
			bounced.append([lamp, &"visible", false])
			continue
		local.append([lamp, &"visible", false])
		if lamp.shadow_enabled:
			shadows.append([lamp, &"shadow_enabled", false])
	_say("luci locali e loro ombre", local, keepers)
	# The corners light their shadows again at every frame after sunset.
	_say("sole ombre delle luci locali", shadows, keepers)
	_say("luce indiretta", bounced + _on(picture, [&"sdfgi_enabled", &"ssil_enabled"]), keepers)
	var shade := NearShade.of(_level.get_node(^"WorldEnvironment") as WorldEnvironment)
	var shaded := _on(picture, [&"ssao_enabled"])
	if shade != null:
		shaded.append([shade, &"enabled", false])
	_say("occlusione ambientale", shaded)
	var beam := _level.get_node("ArchBeam")
	var air := _on(picture, [&"fog_enabled", &"volumetric_fog_enabled"])
	_say("volume e nebbia", air + [[beam, &"visible", false]], [beam])
	var mirrors := _on(picture, [&"ssr_enabled"])
	mirrors.append([picture, &"reflected_light_source", Environment.REFLECTION_SOURCE_DISABLED])
	for probe in _level.find_children("*", "ReflectionProbe", true, false):
		mirrors.append([probe, &"visible", false])
	_say("riflessi", mirrors)
	_say("acqua", [[_level.get_node("Sea"), &"visible", false]])
	var plants: Array = []
	for many in _level.find_children("*", "MultiMeshInstance3D", true, false):
		plants.append([many, &"visible", false])
	_say("piante", plants)
	var shore := _level.get_node_or_null("HarbourShore")
	for title in SHORE:
		_say(title, [[shore.get_node(SHORE[title]), &"visible", false]] if shore != null else [])
	for title in WORKS:
		var work := _level.get_node_or_null(WORKS[title])
		_say(title, [[work, &"visible", false]] if work != null else [])
	_say("Wren da vicino", [[_level.player, &"visible", false]])
	var finish := _on(picture, [&"glow_enabled", &"adjustment_enabled"])
	finish.append([picture, &"tonemap_mode", Environment.TONE_MAPPER_LINEAR])
	finish.append_array(_on(viewport, [&"use_debanding"]))
	_say("post-effetti", finish)
	_say(
		"antialiasing",
		[
			[viewport, &"msaa_3d", Viewport.MSAA_DISABLED],
			[viewport, &"screen_space_aa", Viewport.SCREEN_SPACE_AA_DISABLED],
			[viewport, &"use_taa", false],
		]
	)
	# The two savings of the harbour, taken away: what they save is read with the sign turned.
	_say(BED_OUT, [[_level.get_node("Sea/Bed"), &"cast_shadow", 1]])
	var shares: Array = []
	for quarter in OLD_SHARES.size():
		(
			shares
			. append(
				[
					viewport,
					StringName("positional_shadow_atlas_quad_%d" % quarter),
					OLD_SHARES[quarter],
				]
			)
		)
	_say(MORE_PLACES, shares)
	_say(FEWER, [[viewport, &"scaling_3d_scale", 0.5]])


## Of `keys`, those that are on, to be switched off.
func _on(what: Object, keys: Array[StringName]) -> Array:
	var changes: Array = []
	for key in keys:
		if what.get(key):
			changes.append([what, key, false])
	return changes


func _say(title: String, changes: Array, stilled: Array = []) -> void:
	if changes.is_empty():
		_absent.append(title)
		return
	_voices[title] = changes
	_stilled[title] = stilled


## Looks around from the whole harbour in every light, and keeps the dearest points.
func _worst_spots() -> Array[Vector4]:
	var stops := stops_along(_level.data["percorsi"], LONG_STRIDE if _software else STRIDE)
	for title: String in _level.data["luoghi"]:
		var place: Dictionary = _level.data["luoghi"][title]
		var at := NarrowsPorto.point_of(place["punto"])
		stops.append(Vector4(at.x, at.y, at.z, deg_to_rad(place["gradi"])))
	if _software:
		stops = stops.slice(0, stops.size(), 12)
	var seen: Array[Dictionary] = []
	for light: String in _lights:
		for stop in stops:
			var ground := _ground_under(stop)
			if ground == Vector3.INF:
				continue
			var at := Vector4(ground.x, ground.y, ground.z, stop.w)
			await _go(light, at)
			if not _sees_wren():
				continue
			if seen.size() % REST_EVERY == 0:
				# Minutes of looking around without a pause bring the card to its limit.
				await CardRest.rest(get_tree())
			await _frames(1 if _software else 5)
			var gpu := 0.0
			var looked := 1 if _software else LOOKED
			for i in looked:
				await get_tree().process_frame
				gpu += _gpu_ms()
			seen.append({"at": at, "ms": gpu / looked, "luce": light})
	var spots := dearest(seen, POINTS, APART)
	var looked_at: Array[Dictionary] = []
	for one in seen:
		var at: Vector4 = one["at"]
		looked_at.append({"luce": one["luce"], "punto": spot_name(at), "ms": one["ms"]})
	_found = {"punti_guardati": looked_at}
	print("HARBOUR|%.0f s|SPOTS|%d guardati|%s" % [_spent(), seen.size(), spots])
	return spots


## Of `places`, those with ground below, brought down to it.
func _standing(places: Array[Vector4]) -> Array[Vector4]:
	var spots: Array[Vector4] = []
	for spot in places:
		var ground := _ground_under(spot)
		if ground != Vector3.INF:
			spots.append(Vector4(ground.x, ground.y, ground.z, spot.w))
	return spots


## The places of an earlier run, told by `punti=its costi.json`: two sizes of the picture are to be
## set beside each other only from the same places. None if it is not told or not there.
static func _spots_of(args: PackedStringArray) -> Array[Vector4]:
	var spots: Array[Vector4] = []
	for arg in args:
		if arg.begins_with("punti="):
			var read: Variant = JSON.parse_string(FileAccess.get_file_as_string(arg.substr(6)))
			if read is Dictionary:
				for at: Array in read.get("punti", []):
					spots.append(Vector4(at[0], at[1], at[2], at[3]))
	return spots


func _shore_spots() -> Array[Vector4]:
	var spots := _standing(SHORE_SPOTS)
	_found = {"punti_guardati": spots.map(spot_name)}
	return spots


func _ground_under(stop: Vector4) -> Vector3:
	var from := _place(stop) + Vector3.UP * 1.6
	var query := PhysicsRayQueryParameters3D.create(
		from, from + Vector3.DOWN * 5.0, NarrowsPorto.WORLD_LAYER
	)
	var hit := _level.get_world_3d().direct_space_state.intersect_ray(query)
	return hit.get("position", Vector3.INF)


## Wren in `spot`, seen as the player sees her.
func _go(light: String, spot: Vector4) -> void:
	if _level.current_preset != light:
		_level.show_light(light)
	_eye.make_current()
	_level.call(&"_put", _place(spot), spot.w)
	RenderingServer.render_loop_enabled = not _software
	for i in STAND:
		await get_tree().physics_frame
	# The eye of the game settles as frames go by, and only while it is the one in use.
	await _frames(SETTLE)
	RenderingServer.render_loop_enabled = true
	_camera.global_transform = _eye.global_transform
	_camera.fov = _eye.fov
	_camera.near = _eye.near
	_camera.far = _eye.far
	_camera.cull_mask = _eye.cull_mask
	_camera.attributes = _eye.attributes
	_camera.environment = _eye.environment
	_camera.make_current()


## A trial that looks from places of its own too adds them here.
func _more_spots(spots: Array[Vector4]) -> Array[Vector4]:
	return spots


## In a corner the eye comes so near that Wren is out of the picture: no place to judge a view from.
func _sees_wren() -> bool:
	var heart := _level.player.global_position + Vector3.UP
	return _camera.is_position_in_frustum(heart) and _camera.position.distance_to(heart) < FARTHEST


## The whole view, every voice in turn, the whole view again.
func _round(light: String, spot: Vector4) -> void:
	if not _sees_wren() and not spot in _rooms:
		_fail("Wren non è nell'immagine in %s" % spot_name(spot))
	await _measure(light, spot, WHOLE)
	for title in _voices:
		await _without(light, spot, title)
	await _measure(light, spot, WHOLE)


func _without(light: String, spot: Vector4, title: String) -> void:
	var changes := _voices[title]
	var before: Array = []
	for node: Node in _stilled[title]:
		node.set_process(false)
	for change: Array in changes:
		before.append(change[0].get(change[1]))
		change[0].set(change[1], change[2])
	await _measure(light, spot, title)
	if title == SWAPPED:
		await RenderingServer.frame_post_draw
		var named := "wren_definitivo_%s_%s" % [light, spot_name(spot).validate_filename()]
		_pictures[named] = get_viewport().get_texture().get_image()
	for i in changes.size():
		var change: Array = changes[i]
		if not is_same_value(change[0].get(change[1]), change[2]):
			_fail("%s, il gioco ha rimesso %s" % [title, change[1]])
		change[0].set(change[1], before[i])
	for node: Node in _stilled[title]:
		node.set_process(true)


## Whether `now` is still what was set: the engine keeps 0.77 with fewer digits than it was given.
static func is_same_value(now: Variant, asked: Variant) -> bool:
	if now is float and asked is float:
		return is_equal_approx(now, asked)
	return now == asked


## The native picture and the one of FSR 2 of the very same instant, still and while the camera
## turns, and what FSR 2 costs.
func _compare(light: String, spot: Vector4) -> void:
	get_tree().paused = true
	await _take(light, spot, "nativa")
	_rebuild(true)
	await _take(light, spot, "fsr2")
	get_tree().paused = false
	await _measure(light, spot, REBUILT)
	_rebuild(false)


func _rebuild(on: bool) -> void:
	var viewport := get_viewport()
	if on:
		# It smooths the edges by itself.
		viewport.msaa_3d = Viewport.MSAA_DISABLED
		viewport.scaling_3d_scale = QUALITY_SCALE
		viewport.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR2
		viewport.mesh_lod_threshold = GraphicsSettings.detail_for(QUALITY_SCALE)
	else:
		viewport.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR
		viewport.scaling_3d_scale = 1.0
		viewport.msaa_3d = Viewport.MSAA_2X
		viewport.mesh_lod_threshold = GraphicsSettings.WHOLE_DETAIL


func _take(light: String, spot: Vector4, how: String) -> void:
	var title := "%s_%s_%s" % [light, spot_name(spot), how]
	await _frames(3 if _software else TURNING)
	_pictures[title + "_ferma"] = get_viewport().get_texture().get_image()
	var there := _camera.global_basis
	var turning := 3 if _software else TURNING
	for i in range(turning - 1, -1, -1):
		_camera.global_basis = Basis(Vector3.UP, deg_to_rad(TURN * i)) * there
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	_pictures[title + "_in_moto"] = get_viewport().get_texture().get_image()


## A point as the names of the files and the titles call it.
static func spot_name(spot: Vector4) -> String:
	return (
		"x%.1f_y%.1f_z%.1f_verso%d"
		% [spot.x, spot.y, spot.z, wrapi(roundi(rad_to_deg(spot.w)), 0, 360)]
	)


func _frames(count: int) -> void:
	for i in count:
		await get_tree().process_frame


func _gpu_ms() -> float:
	return RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid())


## The figures of a list of frame times (ms).
static func stats(times: Array[float]) -> Dictionary:
	if times.is_empty():
		return {}
	var ordered := times.duplicate()
	ordered.sort()
	var median: float = ordered[_rank(ordered.size(), 0.5)]
	var total := 0.0
	for one in times:
		total += one
	return {
		"fotogrammi": times.size(),
		"medio_ms": total / times.size(),
		"p50_ms": median,
		"p95_ms": ordered[_rank(ordered.size(), 0.95)],
		"p99_ms": ordered[_rank(ordered.size(), 0.99)],
		"massimo_ms": ordered[-1],
		"oltre_16_7": times.filter(func(t: float) -> bool: return t > BUDGET_60).size(),
		"oltre_33_3": times.filter(func(t: float) -> bool: return t > BUDGET_30).size(),
		"scatti": times.filter(func(t: float) -> bool: return t > median * JERK).size(),
	}


## Nearest rank: the smallest value with at least `share` of the list at or below it.
static func _rank(count: int, share: float) -> int:
	return clampi(ceili(count * share) - 1, 0, count - 1)


func _measure(light: String, spot: Vector4, title: String) -> void:
	await CardRest.rest(get_tree())
	await _frames(1 if _software else WARM_UP)
	var frames := 1 if _software else MEASURED
	var screen := get_viewport().get_viewport_rid()
	var gpu := 0.0
	var drawing := 0.0
	var playing := 0.0
	var total := 0.0
	var worst := 0.0
	var frame_times: Array[float] = []
	var card_times: Array[float] = []
	var processor_times: Array[float] = []
	# What the game works at between the start of a frame and its drawing. TIME_PROCESS would not do:
	# the engine renews it once a second, with the worst frame of that second.
	var turn: Array[int] = [Time.get_ticks_usec(), 0]
	var on_drawing := func() -> void: turn[1] = Time.get_ticks_usec() - turn[0]
	RenderingServer.frame_pre_draw.connect(on_drawing)
	await get_tree().process_frame
	turn[0] = Time.get_ticks_usec()
	var last := turn[0]
	for i in frames:
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		var spent := (now - last) / 1000.0
		last = now
		total += spent
		worst = maxf(worst, spent)
		var on_card := _gpu_ms()
		var draws := RenderingServer.viewport_get_measured_render_time_cpu(screen)
		draws += RenderingServer.get_frame_setup_time_cpu()
		var plays := turn[1] / 1000.0
		turn[0] = now
		gpu += on_card
		drawing += draws
		playing += plays
		frame_times.append(spent)
		card_times.append(on_card)
		processor_times.append(draws + plays)
	RenderingServer.frame_pre_draw.disconnect(on_drawing)
	var by_frame := stats(frame_times)
	var by_card := stats(card_times)
	var by_processor := stats(processor_times)
	var viewport := get_viewport()
	if get_tree().paused or not is_true_size(title, viewport.scaling_3d_scale, _whole_scale):
		_fail("%s, gioco in pausa o scala 3D %.2f" % [title, viewport.scaling_3d_scale])
	var card := CardRest.now()
	var drawn := Vector2i((Vector2(_size) * viewport.scaling_3d_scale).round())
	(
		_rows
		. append(
			{
				"luce": light,
				"punto": spot_name(spot),
				"voce": title,
				"gpu_ms": gpu / frames,
				"medio_ms": total / frames,
				"peggiore_ms": worst,
				"p99_ms": by_frame["p99_ms"],
				"scatti": by_frame["scatti"],
				"gpu_p99_ms": by_card["p99_ms"],
				"gpu_massimo_ms": by_card["massimo_ms"],
				"cpu_p99_ms": by_processor["p99_ms"],
				"cpu_massimo_ms": by_processor["massimo_ms"],
				"cpu_disegno_ms": drawing / frames,
				"cpu_gioco_ms": playing / frames,
				"memoria_mb": Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / MB,
				"chiamate": Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
				"triangoli": Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),
				"gradi": card.get("gradi", 0.0),
				"mhz": card.get("mhz", 0.0),
				"scala_3d": viewport.scaling_3d_scale,
				"risoluzione": "%d × %d" % [drawn.x, drawn.y],
			}
		)
	)


## Whether a voice is drawn at the scale it should: the whole screen, but for those that try
## something else.
static func is_true_size(title: String, scale: float, whole := 1.0) -> bool:
	var tried := {REBUILT: QUALITY_SCALE, FEWER: 0.5}
	tried.merge(SMALLER)
	return is_equal_approx(scale, tried.get(title, whole))


## The driver and what holds the pace: a run with other values is not to be set beside this one.
func _machine() -> String:
	var synced := DisplayServer.window_get_vsync_mode() != DisplayServer.VSYNC_DISABLED
	return (
		"Driver: %s. V-sync: %s. Limite di fps: %d. Scala 3D %d%% dove non è scritto altro."
		% [
			" ".join(OS.get_video_adapter_driver_info()),
			"acceso" if synced else "spento",
			Engine.max_fps,
			roundi(_whole_scale * 100.0),
		]
	)


## How hot the card got and how slow its clock: under its usual one the times are not to be trusted.
func _card() -> String:
	var hottest := 0.0
	var slowest := INF
	for row in _rows:
		hottest = maxf(hottest, row["gradi"])
		slowest = minf(slowest, row["mhz"])
	if hottest <= 0.0:
		return "Temperatura della scheda: non letta."
	return (
		"Scheda a fine misura: al più %.0f °C, mai sotto %.0f MHz. Pause per raffreddarla: %.0f s."
		% [hottest, slowest, CardRest.rested]
	)


## Hides the body of today and stands the definitive one in its place. The weapons stay where they
## are, the lamps see the light shadow, as they will in the game. What it adds to the video memory
## goes among the results.
func _bring_new_wren() -> void:
	var visual := _level.player.get_node("Visual") as Node3D
	var before := Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)
	var wren := (load(NEW_WREN + "/wren_intero.glb") as PackedScene).instantiate() as Node3D
	var dress := WrenMateriali.new(NEW_WREN)
	dress.vesti(wren)
	dress.ombra_leggera()
	# Her model looks along +Z, the player along -Z.
	wren.rotation.y = PI
	visual.add_child(wren)
	var changes: Array = []
	var guest := 0
	var bodies := visual.get_node("Body3D").find_children("*", "MeshInstance3D", true, false)
	for old: MeshInstance3D in bodies:
		if old.get_parent() is Skeleton3D and old.visible:
			changes.append([old, &"visible", false])
			guest |= old.layers & LitRoom.GUEST_LAYER
	var shadow := wren.find_child("OmbraWren", true, false) as MeshInstance3D
	shadow.layers |= guest
	if changes.is_empty():
		_fail("il corpo di oggi non si trova: sarebbero due Wren insieme")
	for lamp: Light3D in _level.find_children("*", "Light3D", true, false):
		if lamp is DirectionalLight3D:
			lamp.shadow_caster_mask &= WrenMateriali.MASCHERA_SOLE
		else:
			lamp.shadow_caster_mask &= WrenMateriali.MASCHERA_LANTERNE
	dress.segui(NEW_WREN_FROM)
	wren.visible = false
	changes.append([wren, &"visible", true])
	_voices[SWAPPED] = changes
	_stilled[SWAPPED] = []
	_new_dress = dress
	var added := (Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) - before) / MB
	_found["memoria_wren_definitivo_mb"] = snappedf(added, 0.1)
	_found["nota"] = "Wren definitivo fermo in posa di riposo: le animazioni non sono collegate"


func _fail(what: String) -> void:
	_faults.append(what)
	push_error("harbour_cost: " + what)


## Seconds since the start, without those the card rested.
func _spent() -> float:
	return (Time.get_ticks_msec() - _began) / 1000.0 - CardRest.rested


func _write() -> void:
	print("HARBOUR|%.0f s|%d misure" % [_spent(), _rows.size()])
	var lines: Array[String] = [
		"# Costo del porto a %d × %d" % [_size.x, _size.y],
		"",
		"Scheda: %s. Qualità alta, Wren con le armi." % RenderingServer.get_video_adapter_name(),
		_machine(),
		_card(),
		"Voci che nel porto non ci sono: %s." % (", ".join(_absent) if _absent else "nessuna"),
	]
	if not _faults.is_empty():
		lines.append("**Non valida:** %s." % "; ".join(_faults))
	var views: Dictionary[String, Array] = {}
	for row in _rows:
		var view := "%s, %s" % [NarrowsPorto.LIGHTS[row["luce"]], row["punto"]]
		views.get_or_add(view, []).append(row)
	for view in views:
		var rows: Array[Dictionary] = []
		rows.assign(views[view])
		lines.append_array(["", "## " + view, "", table(rows)])
	_save("costi.md", "\n".join(lines) + "\n")
	var all := {
		"macchina": _machine(),
		"errori": _faults,
		"misura": "%d × %d" % [_size.x, _size.y],
		"assenti": _absent,
		"righe": _rows
	}
	all.merge(_found)
	_save("costi.json", JSON.stringify(all, "  "))


func _save(title: String, text: String) -> void:
	var file := FileAccess.open(_folder.path_join(title), FileAccess.WRITE)
	if file == null:
		_fail("%s non scritto" % title)
		return
	file.store_string(text)
