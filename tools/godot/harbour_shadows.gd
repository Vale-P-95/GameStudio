## Are the shadows of the sun steady and without steps under FSR 2, and how soft must they be for
## it? The harbour as the game draws it (67%, FSR 2), with the edge of the shadows one and two
## steps less soft, hard, and with no shadow at all.
##
##   godot --path . --disable-vsync res://tools/godot/harbour_shadows.tscn -- <folder> <WxH>
##   punti=costi.json
## costi.md holds the milliseconds. In <folder>/moto there is, for each view, a piece of the picture
## frame by frame: "sole", the camera still while the sun goes round twice as fast as in the game;
## "passo", the sun still while the camera slides slowly. Wind, sea and clouds stand still.
## tools/misure/tremolio.py counts in them the points that go to and fro.
extends "res://tools/godot/harbour_cost.gd"

const SHARE := 0.67
const NATIVE := "nativa"
const AS_IT_IS := "com'è"
const LESS := "ombre meno morbide di un gradino"
const MUCH_LESS := "ombre meno morbide di due gradini"
const HARD := "ombre dal bordo netto"
const NONE := "ombre del sole"
## The third place, under the gate, has hardly any shadow of the sun on the ground.
const SKIPPED := 2
const FRAMES := 16
const SETTLED := 40
## Hours the sun moves between two frames: a day lasts 24 minutes, and here half as long.
const SUN_STEP := 2.0 / 3600.0
## How far the camera slides between two frames (m).
const SLIDE := 0.005
## The piece of the picture that is kept: ground with shadows on it, as shares of the whole.
const PIECE := Rect2(0.48, 0.48, 0.5, 0.5)


## Takes steps of softness away from what the harbour asked for.
class Softness:
	var level: Node
	var less := 0:
		set(value):
			less = value
			var dusk: bool = level.get_node("OpenSky").visible
			var hour: float = level.get_node("DayNightCycle").time_of_day
			var full := RenderingServer.SHADOW_QUALITY_SOFT_HIGH
			if not dusk and not DayNightCycle.is_day(hour):
				full = RenderingServer.SHADOW_QUALITY_SOFT_ULTRA
			var asked := maxi(int(full) - value, RenderingServer.SHADOW_QUALITY_HARD)
			RenderingServer.directional_soft_shadow_filter_set_quality(
				asked as RenderingServer.ShadowQuality
			)


func _open_level() -> void:
	await super()
	_whole_scale = SHARE
	_draw_at(SHARE)


func _find_voices() -> void:
	var softness := Softness.new()
	softness.level = _level
	_say(LESS, [[softness, &"less", 1]])
	_say(MUCH_LESS, [[softness, &"less", 2]])
	_say(HARD, [[softness, &"less", 9]])
	_say(NONE, [[_level.sun, &"shadow_enabled", false]])


func _more_spots(spots: Array[Vector4]) -> Array[Vector4]:
	if spots.size() > SKIPPED:
		spots.remove_at(SKIPPED)
	return spots


func _compare(light: String, spot: Vector4) -> void:
	get_tree().paused = true
	var pace := Engine.time_scale
	Engine.time_scale = 0.0
	var place := "%s_%s" % [light, spot_name(spot)]
	await _film(place, NATIVE, true)
	await _film(place, AS_IT_IS, false)
	for title: String in _voices:
		var changes := _voices[title]
		var before: Array = []
		for change: Array in changes:
			before.append(change[0].get(change[1]))
			change[0].set(change[1], change[2])
		await _film(place, title, false)
		for i in changes.size():
			changes[i][0].set(changes[i][1], before[i])
	Engine.time_scale = pace
	get_tree().paused = false


## Both ways of moving, drawn as `how` says.
func _film(place: String, how: String, native: bool) -> void:
	if native:
		_draw_at(1.0)
	var folder := _folder.path_join("moto").path_join(place).path_join(how.validate_filename())
	var clock := _level.get_node("DayNightCycle") as DayNightCycle
	var hour := clock.time_of_day
	var there := _camera.global_transform
	for move: String in ["sole", "passo"]:
		DirAccess.make_dir_recursive_absolute(folder.path_join(move))
		for i in range(-SETTLED, 3 if _software else FRAMES):
			if move == "sole":
				clock.time_of_day = hour + SUN_STEP * i
				clock.call(&"_turn_sun", _level.sun, clock.call(&"_to_light"))
			else:
				_camera.global_transform = there.translated(there.basis.x * SLIDE * i)
			clock.call(&"_fit_shadows", _level.sun, _camera)
			await get_tree().process_frame
			await RenderingServer.frame_post_draw
			if i >= 0:
				_keep(folder.path_join(move).path_join("%02d.png" % i))
		clock.time_of_day = hour
		clock.call(&"_turn_sun", _level.sun, clock.call(&"_to_light"))
		_camera.global_transform = there
	if native:
		_draw_at(SHARE)


func _keep(path: String) -> void:
	var whole := get_viewport().get_texture().get_image()
	var size := Vector2(whole.get_size())
	var piece := whole.get_region(
		Rect2i(Vector2i(PIECE.position * size), Vector2i(PIECE.size * size))
	)
	piece.convert(Image.FORMAT_L8)
	piece.save_png(path)


## As the options of the game do: whole with 2x antialiasing, or smaller and rebuilt by FSR 2.
func _draw_at(share: float) -> void:
	var viewport := get_viewport()
	if share < 1.0:
		viewport.msaa_3d = Viewport.MSAA_DISABLED
		viewport.scaling_3d_scale = share
		viewport.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR2
		viewport.mesh_lod_threshold = GraphicsSettings.detail_for(share)
	else:
		viewport.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR
		viewport.scaling_3d_scale = 1.0
		viewport.msaa_3d = Viewport.MSAA_2X
		viewport.mesh_lod_threshold = GraphicsSettings.WHOLE_DETAIL
