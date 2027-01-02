## What fills a view of the harbour: triangles and draws of every piece, in the picture and in the
## shadows, counted by the renderer with only that piece shown. No times: a container without a
## graphics card counts the same as the PC, because nothing here depends on how fast it draws.
##
##   godot --path . res://tools/godot/harbour_weigh.tscn -- <folder> [WxH]
##   [narrows_noon] [narrows_dusk] [viste=pineta,promontorio] [fondo=HarbourShore,Cava]
##   [prima | tecniche | foto [passi=8]]
## `fondo` weighs the children of those nodes one by one too. `prima` weighs without what was made
## lighter (TECHNIQUES); `tecniche` weighs the whole view only, without and with each of them.
## `foto` weighs nothing: it saves each view before, before again (what moves by itself), with each
## technique alone (not with `insieme`) and with all; `passi=8` adds as many steps of half a metre
## forward, before and after, to see the levels change. `leggera` does without the effects on the
## whole picture, for a machine with little memory.
## Levels of detail depend on the size of the picture: it is drawn small, and the threshold of the
## levels is brought down as much, so that the meshes are those of 2560x1440 with FSR 2 at 67%.
extends Node

const ZONE := "res://src/levels/narrows_porto/zone/narrows_zone.tscn"
## The engine chooses the levels by the width of the screen, whatever FSR 2 draws the 3D at.
const GAME_WIDTH := 2560.0
## Where Wren stands, and her heading in w. The eye is behind her as in the game.
const VIEWS: Dictionary[String, Vector4] = {
	"promontorio": Vector4(-24.0, 23.1, -49.7, 4.939),
	"pineta": Vector4(79.8, 24.0, -60.0, PI / 2.0),
	"rupe_a": Vector4(-12.0, 23.4, -52.0, PI / 2.0),
	"porta": Vector4(25.5, 5.4, -12.9, PI),
	"banchina": Vector4(19.0, 4.1, -4.2, 1.57),
}

## The eye of the game stands this far behind her and over her feet (m), and looks down a little.
const BEHIND := 3.9
const ABOVE := 2.1
const DOWN := 6.0
const FOV := 65.0

## What the picture does without when only the count is asked.
const PLAIN_WITHOUT: Array[StringName] = [
	&"sdfgi_enabled",
	&"ssil_enabled",
	&"ssao_enabled",
	&"ssr_enabled",
	&"fog_enabled",
	&"volumetric_fog_enabled",
	&"glow_enabled",
]

## What can be taken back while it runs, to compare.
const TECHNIQUES: Array[String] = ["erba", "aghi", "vento", "stanze", "rocce"]
const ROCK_MESHES: Array[String] = ["rupe_fondo", "cava", "roccia_lame", "roccia_secca"]
const FRAMES := 6
## What is nearer than this (m) may throw its shadow into the picture from behind.
const NEARBY := 30.0
## A rock with this lod_bias never steps down to a lighter level.
const WHOLE_ROCK := 1000.0
## Seconds of the world before it stops for the pictures: the eye gets used to the light.
const SETTLE := 1.5

var _rocks: Array[MeshInstance3D] = []
var _out: Dictionary = {}
var _folder := ""
var _level: NarrowsZone
var _camera: Camera3D


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var args := OS.get_cmdline_user_args()
	_folder = args[0]
	DirAccess.make_dir_recursive_absolute(_folder)
	var size := Vector2i(428, 241)
	var views: PackedStringArray = ["promontorio", "pineta"]
	var deep: PackedStringArray = []
	var steps := 0
	for arg in args:
		if arg.begins_with("viste="):
			views = arg.substr(6).split(",")
		elif arg.begins_with("fondo="):
			deep = arg.substr(6).split(",")
		elif arg.begins_with("passi="):
			steps = int(arg.substr(6))
		elif arg.get_slice_count("x") == 2 and arg.get_slice("x", 0).is_valid_int():
			size = Vector2i(int(arg.get_slice("x", 0)), int(arg.get_slice("x", 1)))
	var lights := NarrowsPorto.LIGHTS.keys().filter(func(l: String) -> bool: return args.has(l))
	if lights.is_empty():
		lights = ["narrows_noon"]
	get_window().size = size
	# The effects of the whole game, drawn once: not in these views, and a lot of memory here.
	get_node(^"/root/PipelineWarmup").set_process(false)
	RenderingServer.render_loop_enabled = false
	_level = (load(ZONE) as PackedScene).instantiate()
	_level.with_player = false
	add_child(_level)
	_rocks = rocks_of(_level)
	if args.has("prima"):
		_lighten([])
	if not args.has("foto"):
		_make_plain()
	elif args.has("leggera"):
		for effect: StringName in PLAIN_WITHOUT:
			_level.environment.set(effect, false)
		_leave_out_of_sight(views)
	_camera = Camera3D.new()
	_camera.fov = FOV
	_camera.far = 4000.0
	add_child(_camera)
	_camera.make_current()
	var viewport := get_viewport()
	viewport.msaa_3d = Viewport.MSAA_DISABLED
	viewport.scaling_3d_scale = 1.0
	viewport.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR
	if args.has("foto"):
		# As a new game draws it; the needles of the pines are cut in another way without.
		viewport.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR2
		viewport.scaling_3d_scale = 0.67
	viewport.mesh_lod_threshold *= size.x / GAME_WIDTH
	for light: String in lights:
		_level.show_light(light)
		for view in views:
			_stand(VIEWS[view])
			if args.has("foto"):
				await _take(VIEWS[view], "%s_%s" % [view, light], steps)
				continue
			for i in 5:
				await get_tree().process_frame
			RenderingServer.render_loop_enabled = true
			get_tree().paused = not args.has("tecniche")
			if args.has("tecniche"):
				await _weigh_techniques("%s, %s" % [view, light])
			else:
				await _weigh_view("%s, %s" % [view, light], deep)
			get_tree().paused = false
			RenderingServer.render_loop_enabled = false
	var file := FileAccess.open(_folder.path_join("peso.json"), FileAccess.WRITE)
	file.store_string(JSON.stringify(_out, "\t"))
	file.close()
	get_tree().quit()


static func rocks_of(level: Node) -> Array[MeshInstance3D]:
	var rocks: Array[MeshInstance3D] = []
	for drawn: MeshInstance3D in level.find_children("*", "MeshInstance3D", true, false):
		for i in drawn.mesh.get_surface_count() if drawn.mesh else 0:
			var worn := drawn.mesh.surface_get_material(i)
			if worn != null and worn.resource_name in ROCK_MESHES:
				rocks.append(drawn)
				break
	return rocks


## Keeps only the techniques named in `on`.
func _lighten(on: Array) -> void:
	for one in _level.find_children("*", "", true, false):
		if one is ShorePlants:
			one.middle_lightened = on.has("erba")
			one.sharp_needles = on.has("aghi")
		elif one is LitRoom:
			one.lightened = on.has("stanze")
	for leaves in ShorePlants.still_leaves():
		leaves.set(&"shader", ShorePlants.STILL_LEAVES if on.has("vento") else ShorePlants.LEAVES)
	for rock in _rocks:
		rock.lod_bias = 1.0 if on.has("rocce") else WHOLE_ROCK


func _take(spot: Vector4, title: String, steps: int) -> void:
	Engine.time_scale = 1.0
	# The choices of a first launch open by themselves, and stop the world.
	for i in 10:
		await get_tree().process_frame
	for asking in get_tree().root.find_children("*", "PresetScreen", true, false):
		asking.queue_free()
	get_tree().paused = false
	await get_tree().create_timer(SETTLE).timeout
	RenderingServer.render_loop_enabled = true
	for i in 4:
		await RenderingServer.frame_post_draw
	Engine.time_scale = 0.0
	await _shoot(title + "_prima", [])
	await _shoot(title + "_prima2", [])
	if not OS.get_cmdline_user_args().has("insieme"):
		for one in TECHNIQUES:
			await _shoot(title + "_" + one, [one])
	await _shoot(title + "_dopo", TECHNIQUES)
	var ahead := Basis(Vector3.UP, spot.w) * Vector3.FORWARD * 0.5
	for i in range(1, steps + 1):
		_stand(spot + Vector4(ahead.x, 0.0, ahead.z, 0.0) * i)
		await _shoot("%s_passo%d_prima" % [title, i], [])
		await _shoot("%s_passo%d_dopo" % [title, i], TECHNIQUES)
	Engine.time_scale = 1.0
	RenderingServer.render_loop_enabled = false


func _shoot(title: String, on: Array) -> void:
	_lighten(on)
	# FSR 2 builds the picture out of some frames.
	for i in FRAMES:
		await RenderingServer.frame_post_draw
	print("FOTO|%s|%s" % [title, await _count()])
	get_viewport().get_texture().get_image().save_png(_folder.path_join(title + ".png"))


## Takes away what is far from the eye and behind it: its paints would be made ready all the same.
func _leave_out_of_sight(views: PackedStringArray) -> void:
	for drawn: GeometryInstance3D in _level.find_children("*", "GeometryInstance3D", true, false):
		var box := drawn.global_transform * drawn.get_aabb()
		var needed := false
		for view in views:
			var spot := VIEWS[view]
			var eye := Vector3(spot.x, spot.y, spot.z)
			var ahead := Basis(Vector3.UP, spot.w) * Vector3.FORWARD
			var near := eye.clamp(box.position, box.end).distance_to(eye) < NEARBY
			needed = needed or near or (box.get_support(ahead) - eye).dot(ahead) > 0.0
		if not needed:
			if drawn is MeshInstance3D:
				drawn.mesh = null
			else:
				drawn.visible = false


## Everything in one plain paint: the count stays, and no shader has to be made ready.
func _make_plain() -> void:
	var plain := StandardMaterial3D.new()
	plain.cull_mode = BaseMaterial3D.CULL_DISABLED
	for drawn: GeometryInstance3D in _level.find_children("*", "GeometryInstance3D", true, false):
		drawn.material_override = plain
	var picture: Environment = _level.environment
	for effect: StringName in PLAIN_WITHOUT:
		picture.set(effect, false)


func _stand(spot: Vector4) -> void:
	var turn := Basis(Vector3.UP, spot.w)
	_camera.global_basis = turn * Basis(Vector3.RIGHT, deg_to_rad(-DOWN))
	_camera.global_position = (
		Vector3(spot.x, spot.y + ABOVE, spot.z) + turn * Vector3.BACK * BEHIND
	)


func _weigh_view(title: String, deep: PackedStringArray) -> void:
	var whole := await _count()
	var pieces: Dictionary[String, Array] = {"TUTTO": whole}
	var parts: Array[Node3D] = []
	for child in _level.get_children():
		if child is Node3D and child.visible and not child is Light3D:
			parts.append(child)
	for part in parts:
		part.visible = false
	pieces["(resto)"] = await _count()
	for part in parts:
		part.visible = true
		pieces[part.name] = await _count()
		if deep.has(String(part.name)):
			if part is ShorePlants:
				await _weigh_plants(part, pieces)
			else:
				await _weigh_inside(part, pieces)
		part.visible = false
	for part in parts:
		part.visible = true
	_out[title] = pieces
	var names := pieces.keys()
	names.sort_custom(
		func(a: String, b: String) -> bool:
			return pieces[a][0] + pieces[a][2] > pieces[b][0] + pieces[b][2]
	)
	print("PESO|%s|triangoli in vista, disegni, triangoli nelle ombre, disegni nelle ombre" % title)
	for named: String in names:
		print("PESO|%s|%s|%s" % [title, named, pieces[named]])


func _weigh_techniques(title: String) -> void:
	var counted: Dictionary[String, Array] = {}
	_lighten([])
	counted["prima"] = await _count()
	for one in TECHNIQUES:
		_lighten([one])
		counted[one] = await _count()
	_lighten(TECHNIQUES)
	counted["dopo"] = await _count()
	_out[title] = counted
	for named in counted:
		print("PESO|%s|%s|%s" % [title, named, counted[named]])


func _weigh_inside(part: Node3D, pieces: Dictionary[String, Array]) -> void:
	var inner: Array[Node3D] = []
	for child in part.get_children():
		if child is Node3D and child.visible:
			inner.append(child)
	for one in inner:
		one.visible = false
	for one in inner:
		one.visible = true
		pieces["%s/%s" % [part.name, one.name]] = await _count()
		if one is ShorePlants:
			await _weigh_plants(one, pieces)
		one.visible = false
	for one in inner:
		one.visible = true


## The plants of one planting by kind and level: `ginestrone_a_l0` and so on.
func _weigh_plants(plants: ShorePlants, pieces: Dictionary[String, Array]) -> void:
	var by_mesh: Dictionary[String, Array] = {}
	for drawn: MeshInstance3D in plants.find_children("*", "MeshInstance3D", false, false):
		var named := "?"
		for kind: String in plants._meshes:
			if plants._meshes[kind] == drawn.mesh:
				named = kind
		if drawn.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
			named += " ombra"
		(by_mesh.get_or_add(named, []) as Array).append(drawn)
		drawn.visible = false
	for named in by_mesh:
		for drawn: MeshInstance3D in by_mesh[named]:
			drawn.visible = true
		pieces["%s: %s" % [plants.name, named]] = await _count()
		for drawn: MeshInstance3D in by_mesh[named]:
			drawn.visible = false
	for named in by_mesh:
		for drawn: MeshInstance3D in by_mesh[named]:
			drawn.visible = true


## [triangles seen, draws, triangles in the shadows, draws in the shadows]
func _count() -> Array:
	for i in 2:
		await RenderingServer.frame_post_draw
	var screen := get_viewport().get_viewport_rid()
	var counted := []
	for kind: int in [
		RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE,
		RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW,
	]:
		for what: int in [
			RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME,
			RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME,
		]:
			counted.append(RenderingServer.viewport_get_render_info(screen, kind, what))
	return counted
