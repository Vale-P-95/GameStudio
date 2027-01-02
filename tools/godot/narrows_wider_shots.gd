## Pictures of the three new places of The Narrows, with Wren where she would stand.
##
##   godot --path . --rendering-method forward_plus --resolution 1280x720 \
##     res://tools/godot/narrows_wider_shots.tscn -- <folder> [names, by comma]
## With `gioco:` before a name the camera is the one of the game, behind her.
extends Node

const LEVEL := preload("res://src/levels/narrows_porto/zone/narrows_wider.tscn")
const UNSEEN: Array[NodePath] = [
	^"RelittoDentro",
	^"Relitto",
	^"Cantina",
	^"Anelli",
	^"Corderia",
	^"Scaletta",
	^"CantinaRupe",
	^"Orti",
	^"Vedetta",
	^"Protezioni"
]
const SHOWN: Array[String] = ["Rocks", "Boulders", "BeachEnd", "Pines", "PinetaAlberi"]
const SETTLE := 5
## Where Wren stands, where she looks, and for the views from outside the eye, its aim, its width.
const VIEWS: Dictionary[String, Array] = {
	"molo_alto":
	[Vector3(38, 2.6, 38), Vector3(-1, 0, 1), Vector3(62, 26, 78), Vector3(22, 0, 24), 50.0],
	"molo_varco":
	[
		Vector3(31.4, 2.6, 41.7),
		Vector3(-0.87, 0, 0.49),
		Vector3(21, 5.2, 34.5),
		Vector3(28.5, 1.4, 43.5),
		55.0
	],
	"molo_testa": [Vector3(5, 2.6, 47), Vector3(0.35, 0, -1)],
	"molo_entrata":
	[Vector3(2.3, 2.6, 37), Vector3(0, 0, -1), Vector3(-34, 20, 16), Vector3(8, 0, 40), 50.0],
	"molo_gancio": [Vector3(2.3, 2.6, 42.5), Vector3(0, 0, -1)],
	"molo_blocco": [Vector3(44.4, 2.6, 26.8), Vector3(-0.5, 0, 0.87)],
	"saline_alto":
	[Vector3(99, 1.25, -2), Vector3(0, 0, -1), Vector3(128, 27, 20), Vector3(98, 3, -22), 50.0],
	"saline_scala": [Vector3(102.2, 16.5, -42.3), Vector3(0.1, 0, 1)],
	"saline_aia": [Vector3(103, 1.25, 1), Vector3(-0.8, 0, -0.5)],
	"saline_vasche": [Vector3(105, 1.2, -11), Vector3(0, 0, -1)],
	"ciglio_alto":
	[
		Vector3(60.5, 34, -71.5),
		Vector3(-0.8, 0, 0.5),
		Vector3(20, 62, -22),
		Vector3(62, 30, -70),
		45.0
	],
	"ciglio_rampa": [Vector3(69, 25.1, -66.9), Vector3(1, 0, 0)],
	"ciglio_parete": [Vector3(65.5, 23, -62.6), Vector3(-1, 0, -0.05)],
	"ciglio_brughiera": [Vector3(80, 34, -76.5), Vector3(-1, 0, 0.35)],
	"ciglio_paranco": [Vector3(36, 34, -60.5), Vector3(-0.45, 0, 1)],
}


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var names: PackedStringArray = (
		args[1].split(",") if args.size() > 1 else PackedStringArray(VIEWS.keys())
	)
	DirAccess.make_dir_recursive_absolute(args[0])
	var level: NarrowsWider = LEVEL.instantiate()
	# Without a graphics card the whole harbour does not fit in memory: what no view shows stays out.
	if args.has("leggero"):
		get_node("/root/PipelineWarmup").set_process(false)
		for room in level.find_children("*", "LitRoom", true, false):
			room.free()
		for plants: ShorePlants in level.find_children("*", "ShorePlants", true, false):
			if not SHOWN.has(String(plants.name)):
				plants.free()
		for path in UNSEEN:
			level.get_node(path).free()
	add_child(level)
	(level.get_node("Overlay") as CanvasLayer).visible = false
	for title in names:
		var view := VIEWS[title]
		level._put(view[0], MovementMath.yaw_of(view[1]))
		var eye: Camera3D = null
		if view.size() > 2:
			eye = Camera3D.new()
			level.add_child(eye)
			eye.fov = view[4]
			eye.far = 3000.0
			eye.look_at_from_position(view[2], view[3])
			eye.make_current()
		for tick in SETTLE:
			_clear_the_view()
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(args[0].path_join(title + ".png"))
		print("fatta ", title)
		if eye != null:
			eye.free()
	get_tree().quit()


## The first launch asks for the comfort presets, pausing the game: here nobody answers.
func _clear_the_view() -> void:
	for asked: Node in get_tree().root.find_children("*", "PresetScreen", true, false):
		asked.queue_free()
	for layer: CanvasLayer in get_tree().root.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	get_tree().paused = false
