## Under FSR 2 the harbour chooses the lighter levels of its models by the dots really drawn
## (GraphicsSettings.detail_by_drawn_dots). What it saves, and whether it is seen: as the game draws
## it (67%), against the engine by itself and a step in between.
##
##   godot --path . --disable-vsync res://tools/godot/harbour_far_detail.tscn -- <folder> [WxH]
##   [solo_foto]
##   godot --path . --resolution 320x180 res://tools/godot/harbour_far_detail.tscn -- <folder> conta
## In costi.md the saving of BEFORE and MIDDLE comes with the sign turned: -1 means that the game
## saves 1 ms. Each view leaves in <folder>/foto pictures of the same instant. In <folder>/cammino,
## at noon, there is the middle of the picture frame by frame while the camera goes ahead at her
## pace: a model that changes level in view is seen there. tools/misure/scatti_dettaglio.py reads
## both.
## BEFORE is taken twice: what changes between the two is noise.
## `conta` only counts the triangles along every route, and needs no graphics card: the window may
## be small, the levels are those of QHD. It writes triangoli.json.
extends "res://tools/godot/harbour_shadows.gd"

const ZONE := "res://src/levels/narrows_porto/zone/narrows_zone.tscn"
const Weigh := preload("res://tools/godot/harbour_weigh.gd")
const BEFORE := "dettaglio sui punti dello schermo (com'era prima, soglia 1)"
const MIDDLE := "PROVA soglia 1,25"
const HALFWAY := 1.25
## The floor of the quarry from its two ends, the foot of the slide, the slate yard, then those of
## harbour_weigh: x, z, the height to look for the ground from and the heading in w.
const QUARRY: Array[Vector4] = [
	Vector4(74.0, 14.0, -34.5, PI / 2.0),
	Vector4(59.0, 14.0, -31.5, -PI / 2.0),
	Vector4(41.7, 3.5, -7.2, PI / 2.0),
	Vector4(66.0, 14.0, -34.0, PI / 2.0),
]
const OTHERS: Array[String] = ["porta", "promontorio"]
const LAPS := 3
## Frames FSR 2 takes to build a still picture, and those of a walk, at 4.5 m/s.
const STILL := 40
const WALK := 40
const PACE := 0.075
const QHD_WIDE := 2560.0
## Metres between two places of `conta`; one in so many of them is looked from.
const COUNT_STRIDE := 12.0
const COUNT_ONE_IN := 5
const PASSES := {
	"vista": RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE,
	"ombre": RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW,
}

var _only_pictures := false
var _done: Dictionary[String, bool] = {}


func _ready() -> void:
	_scene = ZONE
	var args := OS.get_cmdline_user_args()
	_only_pictures = args.has("solo_foto")
	if args.has("conta"):
		await _count(args[0])
		return
	_upscaler = GraphicsSettings.Upscaler.TEMPORAL
	super()


func _find_voices() -> void:
	var screen := get_viewport()
	_say(BEFORE, [[screen, &"mesh_lod_threshold", GraphicsSettings.WHOLE_DETAIL]])
	_say(MIDDLE, [[screen, &"mesh_lod_threshold", HALFWAY]])


func _worst_spots() -> Array[Vector4]:
	var known := QUARRY.duplicate()
	for view in OTHERS:
		known.append(Weigh.VIEWS[view])
	var spots := _standing(known)
	if spots.size() != known.size():
		_fail("terra trovata in %d viste su %d" % [spots.size(), known.size()])
	return spots


## harbour_cost adds the quay.
func _more_spots(spots: Array[Vector4]) -> Array[Vector4]:
	return spots.slice(0, QUARRY.size() + OTHERS.size())


func _round(light: String, spot: Vector4) -> void:
	var view := light + spot_name(spot)
	if _only_pictures or _done.has(view):
		return
	_done[view] = true
	for lap in 1 if _software else LAPS:
		for title in _voices:
			await _measure(light, spot, WHOLE)
			await _without(light, spot, title)
		await _measure(light, spot, WHOLE)


func _compare(light: String, spot: Vector4) -> void:
	get_tree().paused = true
	var pace := Engine.time_scale
	Engine.time_scale = 0.0
	var place := "%s_%s" % [light, spot_name(spot)]
	var screen := get_viewport()
	var ours := screen.mesh_lod_threshold
	var ways: Dictionary[String, float] = {
		"prima": GraphicsSettings.WHOLE_DETAIL,
		"prima2": GraphicsSettings.WHOLE_DETAIL,
		"soglia_125": HALFWAY,
		"dopo": ours,
	}
	for title in ways:
		screen.mesh_lod_threshold = ways[title]
		await _same_shift()
		await _frames(4 if _software else STILL)
		await RenderingServer.frame_post_draw
		var folder := _folder.path_join("foto").path_join(place)
		DirAccess.make_dir_recursive_absolute(folder)
		screen.get_texture().get_image().save_png(folder.path_join(title + ".png"))
		if light == "narrows_noon":
			await _walk_ahead(_folder.path_join("cammino").path_join(place).path_join(title))
	screen.mesh_lod_threshold = ours
	Engine.time_scale = pace
	get_tree().paused = false


## FSR 2 shifts the picture a little at every frame, in a round of so many: two ways are set side by
## side only if each begins at the same point of it, or the shift would look like a change.
func _same_shift() -> void:
	var drawn := floorf(_size.x * SHARE)
	var turns := floori(8.0 * pow(_size.x / drawn, 2.0))
	while Engine.get_frames_drawn() % turns != 0:
		await get_tree().process_frame


## The camera alone goes ahead: Wren and the world stand still, so only the levels tell one way
## from another.
func _walk_ahead(folder: String) -> void:
	DirAccess.make_dir_recursive_absolute(folder)
	var there := _camera.global_transform
	var ahead := -Vector3(there.basis.z.x, 0.0, there.basis.z.z).normalized()
	for i in 3 if _software else WALK:
		_camera.global_transform = there.translated(ahead * PACE * i)
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var whole := get_viewport().get_texture().get_image()
		var size := Vector2(whole.get_size())
		var middle := whole.get_region(Rect2i(size * 0.25, size * 0.5))
		middle.convert(Image.FORMAT_L8)
		middle.save_png(folder.path_join("%02d.png" % i))
	_camera.global_transform = there


## Triangles in view and in the shadows at each place, for each threshold. Everything wears one
## plain paint: the count stays the same, and there are no shaders to compile. Wren is left out.
func _count(folder: String) -> void:
	DirAccess.make_dir_recursive_absolute(folder)
	RenderingServer.render_loop_enabled = false
	_level = (load(ZONE) as PackedScene).instantiate()
	_level.with_player = false
	add_child(_level)
	_camera = Camera3D.new()
	_camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_camera.far = 4000.0
	_camera.fov = Weigh.FOV
	add_child(_camera)
	_camera.make_current()
	for i in 5:
		await get_tree().physics_frame
	var blend := _level.get_node_or_null(^"LevelBlend") as LevelBlend
	if blend != null:
		blend.enabled = false
	_undress()
	var spots := _worst_spots()
	var stops := stops_along(_level.data["percorsi"], COUNT_STRIDE)
	spots.append_array(_standing(stops.slice(0, stops.size(), COUNT_ONE_IN)))
	process_mode = Node.PROCESS_MODE_ALWAYS
	var rows: Array[Dictionary] = []
	for light: String in NarrowsPorto.LIGHTS:
		_level.show_light(light)
		for spot in spots if light == "narrows_noon" else spots.slice(0, QUARRY.size()):
			await _count_from(light, spot, rows)
		_save_rows(folder, rows)
	get_tree().quit()


## From where the eye of the game stands when Wren is in `spot`.
func _count_from(light: String, spot: Vector4, rows: Array[Dictionary]) -> void:
	var back := Vector3(sin(spot.w), 0.0, cos(spot.w)) * Weigh.BEHIND
	_camera.position = _place(spot) + back + Vector3.UP * Weigh.ABOVE
	_camera.rotation = Vector3(deg_to_rad(-Weigh.DOWN), spot.w, 0.0)
	RenderingServer.render_loop_enabled = false
	get_tree().paused = false
	await _frames(3)
	# Nothing moves between one threshold and the next.
	get_tree().paused = true
	RenderingServer.render_loop_enabled = true
	var screen := get_viewport()
	var small := (screen as Window).size.x / QHD_WIDE
	# What hides the rest is known one frame later.
	await _frames(3)
	for dots: float in [GraphicsSettings.WHOLE_DETAIL, HALFWAY, GraphicsSettings.detail_for(SHARE)]:
		screen.mesh_lod_threshold = dots * small
		await _frames(2)
		await RenderingServer.frame_post_draw
		var row := {"luce": light, "punto": spot_name(spot), "soglia": dots}
		for title: String in PASSES:
			row[title] = RenderingServer.viewport_get_render_info(
				screen.get_viewport_rid(),
				PASSES[title],
				RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME
			)
		rows.append(row)


func _undress() -> void:
	var screen := get_viewport()
	screen.msaa_3d = Viewport.MSAA_DISABLED
	screen.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR
	for key in Weigh.PLAIN_WITHOUT:
		_level.environment.set(key, false)
	for screen_of in get_tree().root.find_children("*", "PresetScreen", true, false):
		screen_of.queue_free()
	var plain := StandardMaterial3D.new()
	for node: GeometryInstance3D in _level.find_children("*", "GeometryInstance3D", true, false):
		if not (node is GPUParticles3D or node is CPUParticles3D):
			node.material_override = plain


func _save_rows(folder: String, rows: Array[Dictionary]) -> void:
	var file := FileAccess.open(folder.path_join("triangoli.json"), FileAccess.WRITE)
	file.store_string(JSON.stringify(rows, " "))
