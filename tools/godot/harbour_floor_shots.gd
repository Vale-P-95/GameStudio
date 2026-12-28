## Close looks at what one walks on in the harbour of The Narrows: the paving of the quay, the
## jetty and the slate roofs, dry and after the rain. Pictures to set beside the real photographs.
##
## Usage: godot --path . --rendering-method forward_plus \
##   res://tools/godot/harbour_floor_shots.tscn -- <folder> [WxH] [view,view...]
extends Node

const HarbourSky := preload("res://tools/godot/harbour_sky/harbour_sky.gd")
const LEVEL := "res://src/levels/narrows_porto/narrows_porto.tscn"
const JETTY := "res://assets/art/environments/narrows_porto/pontile.glb"
const MATERIALS := "res://assets/art/environments/narrows_porto/%s.tres"
## name: [eye, target, fov]. The quay is at y 3.5, the deck of the jetty at 0.25.
const VIEWS := {
	"selciato": [Vector3(12.0, 5.2, -1.2), Vector3(16.5, 3.5, -5.5), 62.0],
	"selciato_vicino": [Vector3(14.0, 4.55, -3.4), Vector3(15.3, 3.5, -4.9), 52.0],
	# the slates, seen from the quay's edge and close by the eaves of the loggia
	"tetto": [Vector3(8.0, 13.5, 1.0), Vector3(19.0, 9.3, -12.0), 55.0],
	"tetto_vicino": [Vector3(13.5, 11.4, -6.6), Vector3(15.6, 9.6, -10.6), 46.0],
	# the hemp of the crane beside the quay
	"corde": [Vector3(12.5, 6.6, 1.2), Vector3(7.8, 6.4, -3.4), 55.0],
	"corde_vicino": [Vector3(9.25, 7.75, -2.05), Vector3(8.15, 7.38, -3.28), 36.0],
	"pontile": [Vector3(-0.4, 1.9, 7.9), Vector3(-4.4, 0.25, 5.7), 60.0],
	"pontile_vicino": [Vector3(-2.6, 1.15, 7.0), Vector3(-3.9, 0.25, 5.9), 52.0],
}
## Frames waited before the first picture and between one view and the next, and how many of the
## last ones are drawn: enough for the shadows and the smoothing to settle. Run with --fixed-fps.
const WARM_UP := 40
const SETTLE := 16
const DRAWN := 8


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var folder := args[0] if args.size() > 0 else "user://harbour_floor"
	var size := Vector2i(1600, 900)
	if args.size() > 1:
		var sides := args[1].split("x")
		size = Vector2i(int(sides[0]), int(sides[1]))
	DirAccess.make_dir_recursive_absolute(folder)
	get_window().size = size

	var level := (load(LEVEL) as PackedScene).instantiate() as NarrowsPorto
	level.with_player = false
	add_child(level)
	_add_jetty(level)
	var camera := Camera3D.new()
	level.add_child(camera)
	camera.current = true

	for wet: bool in [false, true]:
		var rain := level.find_children("*", "HarbourRain", true, false)
		if wet:
			if rain.is_empty():
				break
			# wet means a rainy hour: a grey sky over the stones, not the blue one reflected in them
			while level.get_node_or_null("RainWeather") == null:
				get_tree().paused = false
				await get_tree().process_frame
			var hour := (level.get_node("DayNightCycle") as DayNightCycle).time_of_day
			HarbourSky.as_the_game(level, hour, {"coperto": 1.0, "pioggia": 1.0})
		var first := true
		for title: String in VIEWS:
			if args.size() > 2 and not title in args[2].split(","):
				continue
			var view: Array = VIEWS[title]
			camera.fov = view[2]
			camera.look_at_from_position(view[0], view[1])
			var wait := WARM_UP if first else SETTLE
			RenderingServer.render_loop_enabled = false
			for frame in wait:
				if frame == wait - DRAWN:
					RenderingServer.render_loop_enabled = true
				# the menus of a first start would cover the picture and stop the clock, which makes the
				# rain: without it the stones stay dry
				get_tree().paused = false
				for panel: CanvasLayer in get_tree().root.find_children("*", "CanvasLayer", true, false):
					panel.visible = false
				await get_tree().process_frame
			first = false
			await RenderingServer.frame_post_draw
			var path := "%s/%s_%s.png" % [folder, title, "bagnato" if wet else "asciutto"]
			get_viewport().get_texture().get_image().save_png(path)
			print(path)
	print(
		"memoria video (MB): texture %.0f, totale %.0f" % [
			RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1048576.0,
			RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576.0,
		]
	)
	get_tree().quit()


## The jetty of the beach, where the map of the zones puts it, in its own materials.
func _add_jetty(level: Node3D) -> void:
	if not ResourceLoader.exists(JETTY):
		return
	var jetty := (load(JETTY) as PackedScene).instantiate()
	level.add_child(jetty)
	for drawn: MeshInstance3D in jetty.find_children("*", "MeshInstance3D", true, false):
		for i in drawn.mesh.get_surface_count():
			var worn := drawn.mesh.surface_get_material(i).resource_name
			drawn.set_surface_override_material(i, load(MATERIALS % worn))
