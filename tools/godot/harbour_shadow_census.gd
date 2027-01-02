## Who fills the shadows of the harbour: triangles and draw calls of the picture and of the shadow
## maps, whole and without one light or one place at a time. Triangles do not depend on the card, so
## it also runs in the cloud, in a small window.
##
##   godot --path . res://tools/godot/harbour_shadow_census.tscn -- <folder> <WxH>
##   [viste=porta,rupe] [luce=narrows_dusk] [posti] [solo=Sun] [senza_velo]
## With `posti` every place of the level is taken away in turn too. With `solo=` only that light
## keeps its shadow, and the meshes that throw it are told one by one. The engine counts the coat
## of water of the wet stones in the shadow too, where it is not drawn: `senza_velo` takes it away,
## for the true number. It writes censimento.json.
extends "res://tools/misure/zona_costo.gd"

const HarbourLanterns := preload("res://tools/godot/harbour_lanterns.gd")
## A place that fills the shadow with fewer triangles than this is not looked into.
const WEIGHS := 100000

const SPOTS: Dictionary[String, Vector4] = {
	"porta": Vector4(25.5, 5.01, -12.9, PI),
	"rupe": Vector4(-12.0, 23.0, -52.0, PI / 2.0),
	"banchina": Vector4(19.0, 3.5, -4.2, 1.57),
	"rupe_b": Vector4(3.9, 23.0, -52.1, 1.623),
	"galleria": Vector4(-2.7, 17.5, -4.0, PI / 2.0),
}
## The width the game is played at: a smaller window has to choose the same simple versions.
const PLAYED_WIDTH := 2560.0
## A shadow is drawn twice after a change, then only for what moves.
const SETTLED := 3

var _told := {}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var args := OS.get_cmdline_user_args()
	_folder = args[0]
	DirAccess.make_dir_recursive_absolute(_folder)
	var sides := args[1].split("x")
	get_window().size = Vector2i(int(sides[0]), int(sides[1]))
	var views := PackedStringArray(SPOTS.keys())
	var light := "narrows_dusk"
	for arg in args:
		if arg.begins_with("viste="):
			views = arg.substr(6).split(",")
		elif arg.begins_with("luce="):
			light = arg.substr(5)
	await _open_level()
	if args.has("senza_velo"):
		for drawn: GeometryInstance3D in _level.find_children(
			"*", "GeometryInstance3D", true, false
		):
			drawn.material_overlay = null
	get_viewport().mesh_lod_threshold *= float(sides[0]) / PLAYED_WIDTH
	for view in views:
		await _go(light, SPOTS[view])
		await _settle_lamps()
		var alone := ""
		for arg in args:
			if arg.begins_with("solo="):
				alone = arg.substr(5)
		if alone.is_empty():
			await _tell_view(view, args.has("posti"))
		else:
			await _tell_casters(view, alone)
		var file := FileAccess.open(_folder.path_join("censimento.json"), FileAccess.WRITE)
		file.store_string(JSON.stringify(_told, "\t"))
	get_tree().quit()


## Off and on again, one by one: on entering a place the lanterns contend for the shadow map and go
## on drawing at every frame, which on the PC lasts half a second and here a whole count.
func _settle_lamps() -> void:
	for lamp: OmniLight3D in _level.find_children("*", "OmniLight3D", true, false):
		if not lamp.is_visible_in_tree() or not lamp.shadow_enabled:
			continue
		await _without_one(lamp, &"shadow_enabled", lamp.get_parent())
		await _frames(SETTLED)


func _tell_view(view: String, places: bool) -> void:
	var rows := {}
	_told[view] = rows
	rows["tutto"] = await _count()
	await _save_picture(view)
	_say_row(view, "tutto", rows["tutto"], rows["tutto"])
	for lamp: Light3D in _level.find_children("*", "Light3D", true, false):
		if not lamp.is_visible_in_tree() or not lamp.shadow_enabled:
			continue
		var title := "ombra %s %s" % [_level.get_path_to(lamp), lamp.global_position.snappedf(0.1)]
		rows[title] = await _without_one(lamp, &"shadow_enabled", lamp.get_parent())
		_say_row(view, title, rows[title], rows["tutto"])
	rows["Wren"] = await _without_one(_level.player, &"visible", null)
	_say_row(view, "Wren", rows["Wren"], rows["tutto"])
	if not places:
		return
	for place in _level.get_children() + _level.get_node("HarbourShore").get_children():
		if place is Node3D and place.visible and not place is Light3D and place != _level.player:
			if place.name == &"HarbourShore":
				continue
			rows[String(place.name)] = await _without_one(place, &"visible", null)
			_say_row(view, place.name, rows[String(place.name)], rows["tutto"])


## The meshes that fill the shadow of the light called `alone`, the heaviest first.
func _tell_casters(view: String, alone: String) -> void:
	for lamp: Light3D in _level.find_children("*", "Light3D", true, false):
		if String(_level.get_path_to(lamp)) != alone:
			lamp.get_parent().set_process(lamp.get_parent() == _level)
			lamp.shadow_enabled = false
	var rows := {}
	_told[view] = rows
	var whole := await _count()
	rows["tutto"] = whole
	_say_row(view, "tutto", whole, whole)
	var places := _level.get_children() + _level.get_node("HarbourShore").get_children()
	for place: Node in places:
		if not place is Node3D or not place.visible or place.name == &"HarbourShore":
			continue
		if place is Light3D or place == _level.player:
			continue
		var row := await _without_one(place, &"visible", null)
		if whole["ombre"] - row["ombre"] < WEIGHS:
			continue
		rows[String(place.name)] = row
		_say_row(view, place.name, row, whole)
		for drawn: GeometryInstance3D in place.find_children(
			"*", "GeometryInstance3D", true, false
		):
			if drawn.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
				continue
			if HarbourLanterns._triangles(drawn) < WEIGHS / 10 or not drawn.is_visible_in_tree():
				continue
			var title := "%s [%d]" % [_level.get_path_to(drawn), HarbourLanterns._triangles(drawn)]
			rows[title] = await _without_one(drawn, &"visible", null)
			if whole["ombre"] - rows[title]["ombre"] > WEIGHS / 4:
				_say_row(view, title, rows[title], whole)


func _without_one(what: Node, key: StringName, keeper: Node) -> Dictionary:
	if keeper != null:
		keeper.set_process(false)
	what.set(key, false)
	var told := await _count()
	what.set(key, true)
	if keeper != null:
		keeper.set_process(true)
	return told


## Triangles and calls of one frame, once the shadows have settled.
func _count() -> Dictionary:
	await _frames(SETTLED)
	await RenderingServer.frame_post_draw
	var told := {}
	var kinds := {
		"vista": RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE,
		"ombre": RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW,
	}
	var screen := get_viewport().get_viewport_rid()
	for kind: String in kinds:
		told[kind] = RenderingServer.viewport_get_render_info(
			screen, kinds[kind], RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME
		)
		told[kind + "_chiamate"] = RenderingServer.viewport_get_render_info(
			screen, kinds[kind], RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME
		)
	return told


func _say_row(view: String, title: String, row: Dictionary, whole: Dictionary) -> void:
	print(
		(
			"CENSO|%s|%s|vista %.2f (%+.2f)|ombre %.2f (%+.2f)|chiamate %d %d"
			% [
				view,
				title,
				row["vista"] / 1e6,
				(row["vista"] - whole["vista"]) / 1e6,
				row["ombre"] / 1e6,
				(row["ombre"] - whole["ombre"]) / 1e6,
				row["vista_chiamate"],
				row["ombre_chiamate"],
			]
		)
	)


func _save_picture(view: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(_folder.path_join(view + ".png"))
