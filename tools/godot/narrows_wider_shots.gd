## Pictures of the three new places of The Narrows, with Wren where she would stand.
##
##   godot --path . --rendering-method forward_plus --resolution 1280x720 \
##     res://tools/godot/narrows_wider_shots.tscn -- <folder> [names, by comma]
## With `nave` after the names a cog in true size lies alongside the mole.
## With `marea=0.67` the sea stands at that height (m).
## With `gioco:` before a name the camera is the one of the game, behind her.
extends Node

const LEVEL := preload("res://src/levels/narrows_porto/zone/narrows_wider.tscn")
const CogHull := preload("res://tests/integration/levels/cog_hull.gd")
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
const SHOWN: Array[String] = [
	"Rocks", "Boulders", "BeachEnd", "Pines", "PinetaAlberi", "MoloScogliera"
]
const SETTLE := 5
## Where Wren stands, where she looks, and for the views from outside the eye, its aim, its width.
const VIEWS: Dictionary[String, Array] = {
	"molo_alto":
	[Vector3(38, 2.6, 50), Vector3(-1, 0, 1), Vector3(62, 26, 90), Vector3(22, 0, 36), 50.0],
	"molo_varco":
	[
		Vector3(31.4, 2.6, 53.7),
		Vector3(-0.87, 0, 0.49),
		Vector3(21, 5.2, 46.5),
		Vector3(28.5, 1.4, 55.5),
		55.0
	],
	"molo_testa": [Vector3(5, 2.6, 59), Vector3(0.35, 0, -1)],
	"molo_entrata":
	[Vector3(2.3, 2.6, 49), Vector3(0, 0, -1), Vector3(-34, 20, 28), Vector3(8, 0, 52), 50.0],
	"molo_gancio": [Vector3(2.3, 2.6, 54.5), Vector3(0, 0, -1)],
	"molo_blocco": [Vector3(44.4, 2.6, 38.8), Vector3(-0.5, 0, 0.87)],
	# The same frames as the four pictures of the approved sheet, and two close ones.
	"molo_punta":
	[
		Vector3(2.3, 2.6, 59),
		Vector3(0, 0, -1),
		Vector3(3.1, 4.5, 53.5),
		Vector3(-1.5, 5.3, 42),
		65.0
	],
	"molo_carico":
	[
		Vector3(14, 2.6, 62.5),
		Vector3(-1, 0, 0),
		Vector3(24.2, 4.7, 58.6),
		Vector3(7, 2.0, 59.6),
		65.0
	],
	"molo_breccia":
	[
		Vector3(20, 2.6, 59),
		Vector3(1, 0, -0.5),
		Vector3(23.2, 4.5, 58.3),
		Vector3(34.5, 2.6, 51.6),
		65.0
	],
	"molo_scala":
	[
		Vector3(9, 2.6, 59.6),
		Vector3(0, 0, -1),
		Vector3(17.5, 1.6, 51.5),
		Vector3(8.5, 0.8, 58.3),
		60.0
	],
	"molo_marea":
	[
		Vector3(20, 2.6, 59),
		Vector3(0, 0, -1),
		Vector3(23.2, 0.7, 53.6),
		Vector3(26.6, 0.3, 56.4),
		60.0
	],
	"molo_botti":
	[
		Vector3(20, 2.6, 59),
		Vector3(0, 0, -1),
		Vector3(23.6, 4.2, 57.4),
		Vector3(22.6, -0.6, 53),
		65.0
	],
	"molo_riparo":
	[
		Vector3(36, 2.6, 48),
		Vector3(0, 0, -1),
		Vector3(31.2, 4.2, 50.2),
		Vector3(34.8, 3.7, 52),
		65.0
	],
	"molo_alga":
	[
		Vector3(9, 2.6, 59.6),
		Vector3(0, 0, -1),
		Vector3(13.6, 1.5, 53.6),
		Vector3(10.6, 0.2, 57.4),
		60.0
	],
	# The mole from where it is seen every day, from above, and from the sea at the mouth.
	"molo_spiaggia":
	[Vector3(27.75, 0, 7), Vector3(0, 0, 1), Vector3(27.5, 2.2, 5.5), Vector3(26, 1.6, 40), 70.0],
	"molo_torre":
	[Vector3(25.5, 3.5, -7), Vector3(0, 0, 1), Vector3(-2.2, 19.2, -2.6), Vector3(18, 0, 42), 60.0],
	"molo_pianta":
	[Vector3(5, 2.6, 59), Vector3(0, 0, -1), Vector3(16, 74, 44), Vector3(16, 0, 38), 58.0],
	"molo_nave":
	[Vector3(9, 2.6, 59.6), Vector3(0, 0, -1), Vector3(-26, 13, 26), Vector3(16, 1, 51), 42.0],
	"saline_alto":
	[Vector3(99, 1.25, -2), Vector3(0, 0, -1), Vector3(128, 27, 20), Vector3(98, 3, -22), 50.0],
	"saline_scala": [Vector3(102.2, 16.5, -42.3), Vector3(0.1, 0, 1)],
	"saline_aia": [Vector3(103, 1.25, 1), Vector3(-0.8, 0, -0.5)],
	"saline_vasche": [Vector3(105, 1.2, -11), Vector3(0, 0, -1)],
	# The same frames as the pictures of the approved sheets, and close ones.
	"saline_tavola1":
	[
		Vector3(105, 1.2, -21.3),
		Vector3(0, 0, 1),
		Vector3(108.5, 9.5, -37),
		Vector3(104.5, 0, -12),
		62.0
	],
	"saline_tavola2":
	[Vector3(105, 1.2, -21.3), Vector3(0, 0, 1), Vector3(134, 17, 12), Vector3(102, 1, -18), 50.0],
	"saline_tavola4":
	[
		Vector3(105, 1.2, -21.3),
		Vector3(0, 0, 1),
		Vector3(113.6, 3.1, -9.0),
		Vector3(110.5, 1.3, -20),
		68.0
	],
	"saline_tavola3":
	[
		Vector3(103, 1.25, 1),
		Vector3(-0.8, 0, -0.5),
		Vector3(105.5, 2.7, 1.6),
		Vector3(91.5, 3.7, -6.2),
		50.0
	],
	"saline_casa_porta":
	[
		Vector3(92.2, 1.2, -3.2),
		Vector3(-1, 0, -0.3),
		Vector3(96.6, 2.7, -3.0),
		Vector3(88, 2.1, -5.4),
		60.0
	],
	"saline_casa_dentro":
	[
		Vector3(88.6, 1.2, -6.6),
		Vector3(-1, 0, 0.4),
		Vector3(89.6, 2.9, -6.9),
		Vector3(84.6, 1.9, -4.7),
		72.0
	],
	"saline_casa_scolatoio":
	[
		Vector3(88.0, 1.2, -6.6),
		Vector3(0.4, 0, 1),
		Vector3(86.9, 2.7, -7.0),
		Vector3(89.6, 1.9, -3.0),
		65.0
	],
	"saline_fascine":
	[
		Vector3(92, 1.2, -10.5),
		Vector3(-1, 0, 0),
		Vector3(95.5, 3.0, -13.0),
		Vector3(87, 2.2, -8.5),
		60.0
	],
	"saline_uova":
	[
		Vector3(105, 1.2, -21.3),
		Vector3(0, 0, 1),
		Vector3(99.3, 2.35, -11.3),
		Vector3(97.9, 0.95, -13.1),
		50.0
	],
	"saline_uova_seconda":
	[
		Vector3(105, 1.2, -21.3),
		Vector3(0, 0, 1),
		Vector3(109.0, 2.35, -22.3),
		Vector3(107.8, 1.05, -24.0),
		50.0
	],
	"saline_bocca":
	[
		Vector3(105, 1.2, -21.3),
		Vector3(0, 0, 1),
		Vector3(123.0, 2.4, -19.5),
		Vector3(117.5, 0.3, -16),
		55.0
	],
	"saline_sentiero":
	[
		Vector3(60, 1.0, 6.3),
		Vector3(1, 0, -0.2),
		Vector3(43, 3.4, 11.5),
		Vector3(66, 0.5, 4.0),
		60.0
	],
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
	# Without Wren only the views that have an eye of their own.
	level.with_player = not args.has("senza_wren")
	# Without a graphics card the whole harbour does not fit in memory: what no view shows stays out.
	if args.has("leggero"):
		get_node("/root/PipelineWarmup").set_process(false)
		for room in level.find_children("*", "LitRoom", true, false):
			room.free()
		var solid: Array[ShorePlants] = (level.get_node("HarbourShore") as HarbourShore).solid_rocks
		for plants: ShorePlants in level.find_children("*", "ShorePlants", true, false):
			if not SHOWN.has(String(plants.name)) and not solid.has(plants):
				plants.free()
		for path in UNSEEN:
			level.get_node(path).free()
	add_child(level)
	(level.get_node("Overlay") as CanvasLayer).visible = false
	for arg in args:
		if arg.begins_with("marea="):
			(level.get_node("Sea") as HarbourSea).level = arg.trim_prefix("marea=").to_float()
	if args.has("nave"):
		_moor_a_cog(level)
	for title in names:
		var view := VIEWS[title]
		if level.with_player:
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
		var drawn := RenderingServer.get_rendering_info(
			RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME
		)
		print("fatta %s, %d triangoli" % [title, drawn])
		if eye != null:
			eye.free()
	get_tree().quit()


## Only her shape, where the way she comes in ends: it says how big a ship is, not how she looks.
func _moor_a_cog(level: NarrowsWider) -> void:
	var ways: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(CogHull.WAYS))
	var at: Array = ways["entrata"][-1]
	var sea: HarbourSea = level.get_node("Sea")
	var cog := Node3D.new()
	cog.transform = CogHull.between(at, at, 1.0, sea.level)
	level.add_child(cog)
	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color(0.36, 0.24, 0.14)
	wood.roughness = 0.9
	var hull := MeshInstance3D.new()
	hull.mesh = CogHull.drawn()
	hull.material_override = wood
	cog.add_child(hull)
	var mast := MeshInstance3D.new()
	var pole := CylinderMesh.new()
	pole.height = 20.0
	pole.bottom_radius = 0.3
	pole.top_radius = 0.16
	mast.mesh = pole
	mast.position.y = pole.height / 2.0
	mast.material_override = wood
	cog.add_child(mast)


## The first launch asks for the comfort presets, pausing the game: here nobody answers.
func _clear_the_view() -> void:
	for asked: Node in get_tree().root.find_children("*", "PresetScreen", true, false):
		asked.queue_free()
	for layer: CanvasLayer in get_tree().root.find_children("*", "CanvasLayer", true, false):
		layer.visible = false
	get_tree().paused = false
