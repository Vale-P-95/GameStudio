## What sky and weather of the new harbour cost on the real GPU, with Wren and her weapons in the
## scene: today's, before anything changes, so that every later step has its number to beat.
##
## Usage (windowed, Forward+, vsync off):
##   godot --path . --rendering-method forward_plus --resolution 1920x1080 --disable-vsync \
##     res://tools/godot/harbour_sky/harbour_sky_bench.tscn -- <output folder>
## Every view is measured in every weather, then without one of its parts: the difference is what
## the part costs. Writes harbour_sky_bench.json and a picture of every view in every weather.
## With --prova it only checks that every step runs, in a few frames: its numbers mean nothing.
## The measuring is that of the sea of the harbour.
extends "res://tools/godot/harbour_water_bench.gd"

## Eye and point looked at: much sky, the quay with its arches, the whole harbour from the sand.
const PLACES: Dictionary[String, Array] = {
	"cielo": [Vector3(25.5, 5.15, -6.6), Vector3(4.0, 13.0, 2.0)],
	"banchina": [Vector3(25.5, 5.15, -6.6), Vector3(-6.0, 6.6, -14.0)],
	"dalla_spiaggia": [Vector3(27.0, 1.7, 9.0), Vector3(12.0, 5.2, -14.0)],
}
## Hour, weather as HarbourSky.as_the_game() takes it, parts hidden one at a time.
const WEATHERS: Dictionary[String, Array] = {
	"sereno": [13.0, {}, ["ombre_delle_nuvole"]],
	"tramonto": [18.4, {}, []],
	"coperto": [13.0, {"coperto": 0.7}, []],
	"pioggia": [13.0, {"coperto": 1.0, "pioggia": 1.0}, ["pioggia_che_cade", "bagnato"]],
	"foschia": [13.0, {"coperto": 0.7, "foschia": 0.043}, []],
}


func _measure_all(folder: String, _brief: bool) -> void:
	var results := {
		"gpu": RenderingServer.get_video_adapter_name(),
		"resolution": str(get_viewport().get_texture().get_size()),
		"views": {},
	}
	var wren := _player()
	if wren != null:
		wren.process_mode = Node.PROCESS_MODE_DISABLED
	results["wren"] = wren != null
	for title: String in PLACES:
		_camera.look_at_from_position(PLACES[title][0], PLACES[title][1])
		if wren != null:
			# In the picture, four steps ahead, with what she carries.
			var ahead := -_camera.global_basis.z
			ahead.y = 0.0
			var stand := _camera.global_position + ahead.normalized() * 4.0
			wren.global_position = stand + Vector3.DOWN * 1.6
		var found := {}
		for weather: String in WEATHERS:
			var spec := WEATHERS[weather]
			HarbourSky.as_the_game(_port as NarrowsPorto, spec[0], spec[1])
			found[weather] = await _measure()
			get_viewport().get_texture().get_image().save_jpg(
				"%s/%s_%s.jpg" % [folder, title, weather], 0.92
			)
			for named: String in spec[2]:
				var part := _part(named)
				part.visible = false
				found["%s_senza_%s" % [weather, named]] = await _measure()
				part.visible = true
		found["senza_cielo"] = await _measure_without_sky()
		results["views"][title] = found
		print(title, " ", found)
	var file := FileAccess.open(folder.path_join("harbour_sky_bench.json"), FileAccess.WRITE)
	file.store_string(JSON.stringify(results, "  "))
	file.close()


func _part(named: String) -> Node3D:
	if named == "ombre_delle_nuvole":
		return _port.get_node("CloudShadows") as Node3D
	var rain := _port.get_node("RainWeather")
	return rain.get("_drops" if named == "pioggia_che_cade" else "_wet") as Node3D


func _measure() -> Dictionary:
	if not "--prova" in OS.get_cmdline_user_args():
		return await super._measure()
	for i in 3:
		await get_tree().process_frame
	var one: Array[float] = [0.0, 0.0]
	return _said(one, one.duplicate())


## A clear noon with a flat colour in place of the sky and of its clouds.
func _measure_without_sky() -> Dictionary:
	var environment := (_port as NarrowsPorto).environment
	HarbourSky.as_the_game(_port as NarrowsPorto, 13.0, {})
	environment.background_mode = Environment.BG_COLOR
	var found := await _measure()
	environment.background_mode = Environment.BG_SKY
	return found
