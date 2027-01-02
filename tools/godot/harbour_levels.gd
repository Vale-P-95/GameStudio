## Everything in the harbour that changes with the distance, and how much the change is seen while
## one walks.
##
##   godot --headless --path . res://tools/godot/harbour_levels.tscn -- <folder> censimento|costo
##   godot --path . --resolution 960x540 --fixed-fps 60 --disable-vsync \
##     res://tools/godot/harbour_levels.tscn -- "film=<route>@<from m>@<metres>;..." \
##     [spoglio] [passo=4.5] [luce=narrows_noon|narrows_dusk] [modi=fermo,colpo,dissolve] [alto=1.6]
## `censimento` writes cambi.json: each border with its size on the screen (degrees), the triangles
## of its levels, and where along the routes it is crossed in view.
## `costo` writes costo.json: how long LevelBlend takes along the routes.
## `film` walks a piece of a route, and again for each of `modi`: `fermo` holds the nearest levels
## for ever, `colpo` lets the engine swap them, `dissolve` uses LevelBlend.
## `salti=<route>@<metre>@<metres>;...` stands there and brings every border nearer instead, always
## `spoglio` and without FSR: what changes between two frames is the swap of the levels alone.
## `voci=<route>@<metres between two looks>` takes away one part of the soft change at a time and
## tells what it weighs: triangles and things drawn, in view and in the shadows, and the time of
## the graphics card. Shadows and effects stay on. Writes voci.json. At each look the first frames
## are thrown away, `tutto` is measured first and last, and the other parts go forwards and then
## backwards: what comes first after a step seems slower than it is. The saving of a part is told
## against the mean of the two `tutto`, and `rumore` is how far those two are from each other.
## `voci=` stands still, and trees change only while one walks:
## `cammino=<route>[@<from m>@<metres>]` walks it once for each part instead, `giri=` times (4), a
## step a frame as harbour_walk does. The times are means over the walk, of the graphics card and
## of the whole frame. Writes cammino.json.
## `spoglio` leaves out shadows, mist and ambient occlusion: without a video card a frame takes a
## tenth of the time. Wind, water and hours
## stand still. The jumps are counted by tools/misure/salti_livelli.py.
extends Node

const LEVEL := "res://src/levels/narrows_porto/zone/narrows_zone.tscn"
const Walk := preload("res://tools/godot/harbour_walk.gd")
const WARM := 8
const HIGH_UP := 30.0
const HALF_VIEW := 45.0
const FSR := 0.67
## What `voci=` takes away, one at a time, besides nothing at all (WHOLE).
const PARTS: Array[String] = [
	"meta' fascia",
	"fascia",
	"fascia e vernice",
	"fascia delle ombre",
	"alberi e oggetti",
	"niente",
]
const WHOLE := "tutto"
const WHOLE_AGAIN := "tutto di nuovo"
## Frames thrown away after a step, and after each part taken away.
const SETTLE := 45
const SETTLE_PART := 12
const PASSES := {
	"vista": RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE,
	"ombre": RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW,
}
const COUNTS := {
	"triangoli": RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME,
	"disegni": RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME,
	"oggetti": RenderingServer.VIEWPORT_RENDER_INFO_OBJECTS_IN_FRAME,
}


## Brings every border of the harbour nearer, a little at a time.
class Shift:
	var _nodes: Array[GeometryInstance3D] = []
	var _blend: LevelBlend
	var _soft: bool
	var _far := 0.0

	func _init(level: Node, blend: LevelBlend, soft: bool) -> void:
		_blend = blend
		_soft = soft
		for node: GeometryInstance3D in level.find_children("*", "GeometryInstance3D", true, false):
			if node.visibility_range_begin > 0.0 or node.visibility_range_end > 0.0:
				if not soft or node.has_meta(ShorePlants.ENDS):
					_nodes.append(node)
		if soft:
			# They are looked at where they stand, like things that move.
			for stretch in blend._due:
				blend._movers.append_array(blend._due[stretch])
			blend._due.clear()

	func by(metres: float) -> void:
		_far += metres
		for node in _nodes:
			var ends := Vector2(node.visibility_range_begin, node.visibility_range_end)
			if not _soft:
				ends = node.get_meta(ShorePlants.ENDS, ends)
			_range(
				node,
				maxf(ends.x - _far, 0.01) if ends.x > 0.0 else 0.0,
				maxf(ends.y - _far, 0.01) if ends.y > 0.0 else 0.0
			)
		for switch in _blend._movers if _soft else []:
			switch.distance -= metres
		for key: Array in ShorePlants.banded() if _soft else {}:
			var paint := ShorePlants.banded()[key] as ShaderMaterial
			for part: int in 2:
				var band: Vector2 = key[part + 1]
				paint.set_shader_parameter(
					[&"arriva", &"parte"][part],
					band - Vector2.ONE * _far if band.y > 0.0 else Vector2.ZERO
				)

	func undo() -> void:
		by(-_far)

	static func _range(node: GeometryInstance3D, begin: float, end: float) -> void:
		RenderingServer.instance_geometry_set_visibility_range(
			node.get_instance(),
			begin,
			end,
			0.0,
			0.0,
			RenderingServer.VISIBILITY_RANGE_FADE_DISABLED
		)


var _level: NarrowsPorto
var _camera: Camera3D
var _blend: LevelBlend
var _told: Dictionary[String, String] = {}
## The leaves that never leave out dots, and their shaders.
var _whole: Dictionary[Material, Material] = {}
var _whole_shaders: Dictionary[Shader, Shader] = {}


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var folder := args[0]
	DirAccess.make_dir_recursive_absolute(folder)
	for arg in args.slice(1):
		var parts := arg.split("=")
		_told[parts[0]] = parts[1] if parts.size() > 1 else ""
	# Nothing to look at until the harbour stands.
	RenderingServer.render_loop_enabled = false
	_camera = Camera3D.new()
	_camera.far = 4000.0
	_camera.fov = 60.0
	_camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(_camera)
	_level = (load(LEVEL) as PackedScene).instantiate()
	_level.with_player = false
	add_child(_level)
	_camera.make_current()
	_blend = _level.get_node("LevelBlend")
	_blend.warms = false
	for i in 3:
		await get_tree().process_frame
	# The comfort screen of a first launch covers the view and stops the game.
	for screen in get_tree().root.find_children("*", "PresetScreen", true, false):
		screen.queue_free()
	get_tree().paused = false
	for i in 3:
		await get_tree().physics_frame
	if _told.has("costo"):
		await _cost(folder)
	elif _told.has("voci"):
		await _parts(folder)
	elif _told.has("cammino"):
		await _parts_walking(folder)
	elif _told.has("salti"):
		await _jumps(folder)
	elif _told.has("censimento"):
		_save(folder.path_join("cambi.json"), _census())
	else:
		await _film(folder)
	get_tree().quit()


## How long LevelBlend takes at each step of every route (ms), and how many paints it has to copy.
func _cost(folder: String) -> void:
	_blend.set_process(false)
	var began := Time.get_ticks_usec()
	_blend._process(0.0)
	var told := {"avvio_ms": (Time.get_ticks_usec() - began) / 1000.0}
	var step := float(_told.get("passo", "6")) / 60.0
	var routes: Dictionary = _level.data["percorsi"]
	for title: String in routes:
		var times: Array[float] = []
		var most := 0
		for place in Walk.places_along(routes[title], step):
			_stand(Vector4(place.x, place.y + 1.6, place.z, place.w))
			began = Time.get_ticks_usec()
			_blend._process(1.0 / 60.0)
			times.append((Time.get_ticks_usec() - began) / 1000.0)
			most = maxi(most, _blend._changing.size())
		var first: float = times.pop_front()
		times.sort()
		told[title] = {
			"taglio_ms": first,
			"mediano_ms": times[times.size() / 2],
			"p99_ms": times[int(times.size() * 0.99)],
			"massimo_ms": times[-1],
			"insieme": most,
		}
	var kinds: Dictionary[String, bool] = {}
	for node: GeometryInstance3D in _level.find_children("*", "GeometryInstance3D", true, false):
		if node.visibility_range_begin <= 0.0 and node.visibility_range_end <= 0.0:
			continue
		for paint in LevelBlend.paints_of(node):
			_blend.twin_of(paint)
			var mesh := LevelBlend.mesh_of(node)
			kinds["%s %s %s" % [paint, LevelBlend.vertex_kind(mesh), node.cast_shadow]] = true
	told["copie"] = {
		"vernici": _blend._twins.size(), "shader": _blend._shaders.size(), "prove": kinds.size()
	}
	_save(folder.path_join("costo.json"), told)
	await get_tree().process_frame


## What each part of the soft change weighs along a route.
func _parts(folder: String) -> void:
	_picture_of_qhd()
	var view := get_viewport()
	var told := (_told["voci"] as String).split("@")
	var places := Walk.places_along(_level.data["percorsi"][told[0]], float(told[1]))
	var looks := int(_told.get("sguardi", "1"))
	var rows: Array[Dictionary] = []
	for i in places.size():
		var feet := _ground(places[i])
		_take_away(WHOLE)
		_stand(Vector4(feet.x, feet.y + 1.6, feet.z, places[i].w))
		await _let_pass(SETTLE)
		for part in order_at(i):
			_take_away(part)
			await _let_pass(SETTLE_PART)
			var row := {"x": feet.x, "z": feet.z, "punto": i, "voce": part}
			row["ms"] = await _card_time(looks)
			row.merge(_weight_by_pass(view))
			rows.append(row)
		_save(folder.path_join("voci.json"), {"riassunto": savings(rows), "righe": rows})
	print("LIVELLI|voci|%d punti|%s" % [places.size(), savings(rows)])


## The light, the picture and the meshes as in QHD with FSR 2.
func _picture_of_qhd() -> void:
	_still()
	_level.show_light(_told.get("luce", "narrows_noon"))
	var view := get_viewport()
	view.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR2
	view.scaling_3d_scale = FSR
	# The meshes thin out by the dots of the screen: a small window must ask for those of QHD.
	view.mesh_lod_threshold *= DisplayServer.window_get_size().x / 2560.0
	RenderingServer.viewport_set_measure_render_time(view.get_viewport_rid(), true)
	RenderingServer.render_loop_enabled = true


## The same while she walks: the trees she passes are in the middle of their change.
func _parts_walking(folder: String) -> void:
	_picture_of_qhd()
	var told := (_told["cammino"] as String).split("@")
	var places := Walk.places_along(_level.data["percorsi"][told[0]], Walk.STEP_M)
	if told.size() > 2:
		var first := int(float(told[1]) / Walk.STEP_M)
		places = places.slice(first, first + int(float(told[2]) / Walk.STEP_M))
	var spots: Array[Vector4] = []
	for place in places:
		var feet := _ground(place)
		spots.append(Vector4(feet.x, feet.y + 1.6, feet.z, place.w))
	# Once for nothing: what is seen for the first time is made ready there.
	_take_away(WHOLE)
	await _walk(spots)
	var rows: Array[Dictionary] = []
	for i in int(_told.get("giri", "4")):
		for part in order_at(i):
			_take_away(part)
			_stand(spots[0])
			await _let_pass(SETTLE)
			var row := {"giro": i, "voce": part}
			row.merge(await _walk(spots))
			rows.append(row)
		_save(folder.path_join("cammino.json"), {"riassunto": savings(rows), "righe": rows})
	print("LIVELLI|cammino|%d passi|%s" % [spots.size(), savings(rows)])


## Means over a walk: the time of the card and of the frame (ms), what is drawn, and how many
## things are in the middle of a change.
func _walk(spots: Array[Vector4]) -> Dictionary:
	var view := get_viewport()
	var sums := {"ms": 0.0, "fotogramma_ms": 0.0, "cambiano": 0.0}
	var before := Time.get_ticks_usec()
	for spot in spots:
		_stand(spot)
		await RenderingServer.frame_post_draw
		var now := Time.get_ticks_usec()
		var seen := _weight_by_pass(view)
		seen["ms"] = RenderingServer.viewport_get_measured_render_time_gpu(view.get_viewport_rid())
		seen["fotogramma_ms"] = (now - before) / 1000.0
		seen["cambiano"] = _blend._changing.size()
		before = now
		for what: String in seen:
			sums[what] = sums.get(what, 0.0) + seen[what]
	for what: String in sums:
		sums[what] /= spots.size()
	return sums


## The parts in the order they are measured at the look number `i`.
static func order_at(i: int) -> Array[String]:
	var order := PARTS.duplicate()
	if i % 2 == 1:
		order.reverse()
	order.push_front(WHOLE)
	order.push_back(WHOLE_AGAIN)
	return order


## How many ms each part gives back on the average, against the mean of the two `tutto`.
static func savings(rows: Array[Dictionary]) -> Dictionary:
	var sums := {}
	for row in rows:
		sums[row["voce"]] = sums.get(row["voce"], 0.0) + row["ms"]
	if not sums.has(WHOLE_AGAIN):
		return {}
	var looks := 0
	for row in rows:
		looks += int(row["voce"] == WHOLE_AGAIN)
	var whole: float = (sums[WHOLE] + sums[WHOLE_AGAIN]) * 0.5
	var told := {
		WHOLE: whole / looks,
		"rumore": absf(sums[WHOLE] - sums[WHOLE_AGAIN]) / looks,
	}
	for part in PARTS:
		told[part] = (whole - sums[part]) / looks
	return told


func _let_pass(frames: int) -> void:
	for i in frames:
		await get_tree().process_frame


## The middle one of the times (ms) the graphics card takes for so many frames.
func _card_time(frames: int) -> float:
	var spent: Array[float] = []
	for i in frames:
		await RenderingServer.frame_post_draw
		spent.append(
			RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid())
		)
	spent.sort()
	return spent[frames / 2]


## The paint that looks like `worn` and cannot pass from a level to the next.
func _whole_of(worn: ShaderMaterial) -> ShaderMaterial:
	if not _whole.has(worn):
		if not _whole_shaders.has(worn.shader):
			var shader := Shader.new()
			shader.code = worn.shader.code.replace("#include", "#define INTERE\n#include")
			_whole_shaders[worn.shader] = shader
		var whole := worn.duplicate() as ShaderMaterial
		whole.shader = _whole_shaders[worn.shader]
		_whole[worn] = whole
	return _whole[worn]


## `tutto` is the game as it is; `fascia` changes the low plants at once, still with the shader that
## could blend them, and `fascia e vernice` also takes that away from the shader.
func _take_away(part: String) -> void:
	_blend.enabled = part not in ["alberi e oggetti", "niente"]
	# The metres by which the next level comes later.
	var later := ShorePlants.BAND * 0.5 if part == "meta' fascia" else 0.0
	for key: Array in ShorePlants.banded():
		var paint := ShorePlants.banded()[key] as ShaderMaterial
		var comes: Vector2 = key[1]
		var goes: Vector2 = key[2]
		if is_equal_approx(comes.y - comes.x, ShorePlants.BAND):
			comes.x += later
		if is_equal_approx(goes.y - goes.x, ShorePlants.BAND):
			goes.x += later
		paint.set_shader_parameter(&"arriva", comes)
		paint.set_shader_parameter(&"parte", goes)
	for node: GeometryInstance3D in _level.find_children("*", "MeshInstance3D", true, false):
		if not node.has_meta(ShorePlants.ENDS):
			continue
		var drawn := node as MeshInstance3D
		var only_shadow := (
			drawn.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		)
		var bare := part in ["fascia e vernice", "niente"]
		var at_once := bare or part == "fascia" or part == "fascia delle ombre" and only_shadow
		var ends: Vector2 = drawn.get_meta(ShorePlants.ENDS)
		if not at_once:
			ends = Vector2(drawn.visibility_range_begin, drawn.visibility_range_end)
			if ends.x > 0.0 and not only_shadow:
				ends.x += later
		Shift._range(drawn, ends.x, ends.y)
		for i in drawn.mesh.get_surface_count():
			var worn := drawn.get_surface_override_material(i)
			if at_once:
				worn = drawn.mesh.surface_get_material(i)
			if bare:
				worn = _whole_of(worn as ShaderMaterial)
			RenderingServer.instance_set_surface_override_material(
				drawn.get_instance(), i, worn.get_rid()
			)


## Triangles and things drawn in view and in the shadows.
static func _weight_by_pass(view: Viewport) -> Dictionary:
	var told := {}
	for pass_name: String in PASSES:
		for what: String in COUNTS:
			told[pass_name + " " + what] = RenderingServer.viewport_get_render_info(
				view.get_viewport_rid(), PASSES[pass_name], COUNTS[what]
			)
	return told


func _census() -> Dictionary:
	var nodes: Array[Node] = _level.find_children("*", "GeometryInstance3D", true, false)
	var switches := LevelBlend.switches_of(nodes)
	var paired: Dictionary[Node, bool] = {}
	var borders: Array[Dictionary] = []
	for switch in switches:
		for node in switch.near + switch.far:
			paired[node] = true
		borders.append(_border(switch))
	var routes: Dictionary = _level.data["percorsi"]
	for title: String in routes:
		var metre := 0.0
		for place in Walk.places_along(routes[title], 0.25):
			_cross(switches, borders, title, metre, _ground(place), place.w)
			metre += 0.25
	var loose: Array[Dictionary] = []
	var whole: Array[Dictionary] = []
	for node: GeometryInstance3D in nodes:
		var what := {
			"nome": str(_level.get_path_to(node)),
			"da": node.visibility_range_begin,
			"a": node.visibility_range_end,
			"sfuma": node.visibility_range_fade_mode,
			"triangoli": _triangles(node),
			"livelli_godot": _engine_levels(node),
		}
		if paired.has(node):
			continue
		if node.visibility_range_begin > 0.0 or node.visibility_range_end > 0.0:
			loose.append(what)
		else:
			whole.append(what)
	return {"cambi": borders, "senza_coppia": loose, "sempre_interi": whole}


func _border(switch: LevelBlend.Switch) -> Dictionary:
	var size := rad_to_deg(2.0 * atan(switch.radius / maxf(switch.distance, 0.1)))
	return {
		"nome": str(_level.get_path_to(switch.near[0])),
		"distanza": switch.distance,
		"raggio": switch.radius,
		"gradi": size,
		"secondi": switch.seconds,
		"sparisce": switch.far.is_empty(),
		"triangoli_vicino": _sum(switch.near),
		"triangoli_lontano": _sum(switch.far),
		"passaggi": [],
	}


## Notes the borders crossed in view at this place of a route.
func _cross(
	switches: Array[LevelBlend.Switch],
	borders: Array[Dictionary],
	title: String,
	metre: float,
	feet: Vector3,
	yaw: float
) -> void:
	var eye := feet + Vector3.UP * 1.6
	var ahead := Vector3(-sin(yaw), 0.0, -cos(yaw))
	for i in switches.size():
		var switch := switches[i]
		var far := switch.at.distance_to(eye) >= switch.distance
		if metre > 0.0 and far != switch.is_far:
			var aside := rad_to_deg(ahead.angle_to(switch.at - eye))
			if aside < HALF_VIEW:
				(borders[i]["passaggi"] as Array).append([title, metre, roundf(aside)])
		switch.is_far = far


func _film(folder: String) -> void:
	_still()
	var light: String = _told.get("luce", "narrows_noon")
	_level.show_light(light)
	var viewport := get_viewport()
	viewport.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR2
	viewport.scaling_3d_scale = FSR
	if _told.has("spoglio"):
		_strip()
	RenderingServer.render_loop_enabled = true
	for piece: String in (_told["film"] as String).split(";"):
		var told := piece.split("@")
		await _film_piece(folder.path_join(told[0]), told[0], float(told[1]), float(told[2]))


## The eye stands still at each of the told places, and every border comes nearer as if she walked
## away: two frames differ for the change of the levels alone, and not for the steps.
func _jumps(folder: String) -> void:
	_still()
	_level.show_light(_told.get("luce", "narrows_noon"))
	_strip()
	RenderingServer.render_loop_enabled = true
	var step := float(_told.get("passo", "4.5")) / 60.0
	for piece: String in (_told["salti"] as String).split(";"):
		var told := piece.split("@")
		var place := Walk.places_along(_level.data["percorsi"][told[0]], 0.05)[int(
			float(told[1]) / 0.05
		)]
		var feet := _ground(place)
		var at := Vector4(feet.x, feet.y + 1.6, feet.z, place.w)
		for mode: String in (_told.get("modi", "colpo,dissolve") as String).split(","):
			var into := folder.path_join(told[0]).path_join(mode)
			DirAccess.make_dir_recursive_absolute(into)
			_choose(mode)
			# Away and back: after a cut each thing takes its level at once, with the borders moved.
			_stand(at + Vector4(0.0, 500.0, 0.0, 0.0))
			await get_tree().process_frame
			await get_tree().process_frame
			var shift := Shift.new(_level, _blend, mode == "dissolve")
			shift.by(-step * 4.0)
			_stand(at)
			for i in WARM:
				await get_tree().process_frame
			var before := _blend.changes
			for i in int(float(told[2]) / step):
				_stand(at)
				shift.by(step)
				if DisplayServer.get_name() == "headless":
					await get_tree().process_frame
					continue
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png(into.path_join("%04d.png" % i))
			print("LIVELLI|%s|%s|%d cambi" % [told[0], mode, _blend.changes - before])
			shift.undo()


## Without shadows, mist and ambient occlusion.
func _strip() -> void:
	_level.environment.ssao_enabled = false
	_level.environment.volumetric_fog_enabled = false
	for lamp: Light3D in _level.find_children("*", "Light3D", true, false):
		lamp.shadow_enabled = false
		if lamp is OmniLight3D:
			lamp.visible = false
			lamp.get_parent().process_mode = Node.PROCESS_MODE_DISABLED
	# A lamp may hang from the harbour itself.
	_blend.process_mode = Node.PROCESS_MODE_ALWAYS


## Walks one piece of a route, once for each mode.
func _film_piece(folder: String, title: String, from: float, metres: float) -> void:
	var step := float(_told.get("passo", "4.5")) / 60.0
	var places := Walk.places_along(_level.data["percorsi"][title], step)
	var first := int(from / step)
	places = places.slice(first, first + int(metres / step))
	var tall := float(_told.get("alto", "1.6"))
	var spots: Array[Vector4] = []
	for place in places:
		var feet := _ground(place)
		spots.append(Vector4(feet.x, feet.y + tall, feet.z, place.w))
	_smooth(spots)
	var work := {}
	for mode: String in (_told.get("modi", "fermo,colpo,dissolve") as String).split(","):
		var into := folder.path_join(mode)
		DirAccess.make_dir_recursive_absolute(into)
		_choose(mode)
		_stand(spots[0])
		for i in WARM:
			await get_tree().process_frame
		var rows: Array[Array] = []
		for i in spots.size():
			_stand(spots[i])
			if DisplayServer.get_name() == "headless":
				await get_tree().process_frame
				continue
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(into.path_join("%04d.png" % i))
			rows.append(_weight())
		work[mode] = rows
		print(
			(
				"LIVELLI|%s|%s|%d fotogrammi|%d cambi|%d ms"
				% [title, mode, spots.size(), _blend.changes, Time.get_ticks_msec()]
			)
		)
	_save(folder.path_join("peso.json"), {"voci": ["triangoli", "disegni", "MB"], "modi": work})


func _choose(mode: String) -> void:
	_blend.enabled = mode == "dissolve"
	var hold := mode == "fermo"
	# The low plants blend in their shader: outside `dissolve` they are always solid.
	for key: Array in ShorePlants.banded():
		var paint := ShorePlants.banded()[key] as ShaderMaterial
		paint.set_shader_parameter(&"arriva", key[1] if mode == "dissolve" else Vector2.ZERO)
		paint.set_shader_parameter(&"parte", key[2] if mode == "dissolve" else Vector2.ZERO)
	for node: GeometryInstance3D in _level.find_children("*", "GeometryInstance3D", true, false):
		if node.visibility_range_begin <= 0.0 and node.visibility_range_end <= 0.0:
			continue
		if hold:
			# Nearest levels for ever, the others never.
			var never := node.visibility_range_begin > 0.0
			Shift._range(node, 9000.0 if never else 0.0, 0.0)
		elif mode == "colpo":
			var ends: Vector2 = node.get_meta(
				ShorePlants.ENDS, Vector2(node.visibility_range_begin, node.visibility_range_end)
			)
			Shift._range(node, ends.x, ends.y)
		else:
			Shift._range(node, node.visibility_range_begin, node.visibility_range_end)


## Nothing moves but the eye.
func _still() -> void:
	for kind: String in ["WindField", "HarbourWeather", "HarbourSwell"]:
		for node in _level.find_children("*", kind, true, false):
			node.process_mode = Node.PROCESS_MODE_DISABLED
	RenderingServer.global_shader_parameter_set(&"wind_field", Vector4(0.94, 0.33, 0.0, 0.0))


func _stand(at: Vector4) -> void:
	_camera.global_position = Vector3(at.x, at.y, at.z)
	_camera.rotation = Vector3(-0.05, at.w, 0.0)


## Steps and corners would shake the eye: each place is the middle of those around it.
func _smooth(spots: Array[Vector4]) -> void:
	var read := spots.duplicate()
	for i in spots.size():
		var sum := Vector4.ZERO
		var near := 0
		for j in range(maxi(i - 20, 0), mini(i + 21, read.size())):
			sum += read[j]
			near += 1
		spots[i].y = sum.y / near
		spots[i].w = sum.w / near


## The ground under a place of a route, or the height of the route where nothing holds her: a bridge
## of ropes, a ladder.
func _ground(place: Vector4) -> Vector3:
	var from := Vector3(place.x, place.y + 2.2, place.z)
	var query := PhysicsRayQueryParameters3D.create(
		from, from + Vector3.DOWN * HIGH_UP, NarrowsPorto.WORLD_LAYER
	)
	var hit := _level.get_world_3d().direct_space_state.intersect_ray(query)
	return Vector3(place.x, place.y, place.z) if hit.is_empty() else hit["position"]


static func _weight() -> Array:
	return [
		RenderingServer.get_rendering_info(
			RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME
		),
		RenderingServer.get_rendering_info(
			RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME
		),
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576,
	]


static func _sum(nodes: Array[GeometryInstance3D]) -> int:
	var sum := 0
	for node in nodes:
		if node.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
			sum += _triangles(node)
	return sum


static func _triangles(node: GeometryInstance3D) -> int:
	var mesh := LevelBlend.mesh_of(node)
	if mesh == null:
		return 0
	var sum := 0
	for i in mesh.get_surface_count():
		var count := RenderingServer.mesh_get_surface(mesh.get_rid(), i)
		sum += int(count.get("index_count", count.get("vertex_count", 0))) / 3
	var many := node as MultiMeshInstance3D
	return sum * (many.multimesh.instance_count if many != null else 1)


static func _engine_levels(node: GeometryInstance3D) -> int:
	var mesh := LevelBlend.mesh_of(node)
	var most := 0
	for i in mesh.get_surface_count() if mesh is ArrayMesh else 0:
		var told := RenderingServer.mesh_get_surface(mesh.get_rid(), i)
		most = maxi(most, (told.get("lods", []) as Array).size())
	return most


static func _save(path: String, told: Dictionary) -> void:
	var file := FileAccess.open(path, FileAccess.WRITE)
	file.store_string(JSON.stringify(told, " "))
