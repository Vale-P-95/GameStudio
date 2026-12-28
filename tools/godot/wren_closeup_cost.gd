## What the definitive Wren costs close up, on the screen the game is meant for: 2560x1440, native.
## Four distances (face, dialogue, game, far), the old Wren beside the new one, and the new one
## without one voice at a time: shadows, the light diffused under the skin, the soft hair ends.
## Then three lanterns at dusk, shadowed by her whole body and by the light one (OmbraWren).
##
## Usage, one command, about four minutes:
##   godot --path . --disable-vsync res://tools/godot/wren_closeup_cost.tscn \
##     -- <folder> [WxH] [--quick]
## It writes wren_costi.json, wren_costi.md and the pictures into <folder>, after every view, so
## that a run cut short still leaves what it measured. --quick tries only the working of the bench.
extends Node

const CardRest := preload("res://tools/godot/card_rest.gd")
const NEW_WREN := "res://assets/art/3d/characters/wren/definitivo/"
const OLD_WREN := "res://assets/art/3d/characters/wren/outfits/wren_outfit_default.glb"
const FULL_SIZE := Vector2i(2560, 1440)
const HEAD := Vector3(0.0, 1.66, 0.0)
const CHEST := Vector3(0.0, 1.15, 0.0)
## [title, distance from the face (m), what the camera looks at, vertical field of view (degrees)]
const VIEWS := [
	["primo piano", 0.75, HEAD, 30.0],
	["dialogo", 1.6, HEAD, 40.0],
	["gioco", 4.2, CHEST, 60.0],
	["lontano", 16.0, CHEST, 60.0],
]
## Shadows of the sun as the game sets them, and with a band of their own for the face.
const GAME := "ombre del gioco"
const BAND := "fascia d'ombra per il volto"
const ROUNDS := 3
const WARM_UP := 40
const MEASURED := 60
const FACE_BAND := 2.2
const REACH := 190.0
const MB := 1048576.0
const LANTERNS := [Vector3(1.6, 2.3, 0.9), Vector3(-1.9, 2.4, 0.4), Vector3(0.6, 2.5, -2.2)]

var _folder := ""
var _size := FULL_SIZE
var _quick := false
var _view: SubViewport
var _camera := Camera3D.new()
var _sun := DirectionalLight3D.new()
var _world := Environment.new()
var _lanterns: Array[OmniLight3D] = []
var _wren: Node3D
var _dress: WrenMateriali
var _skeleton: Skeleton3D
var _chest := -1
var _faces: Array[MeshInstance3D] = []
var _distance := 0.0
var _rows: Array[Dictionary] = []
var _memory: Dictionary[String, float] = {}


func _ready() -> void:
	var folder_read := false
	for arg in OS.get_cmdline_user_args():
		if arg == "--quick":
			_quick = true
		elif not folder_read:
			_folder = arg
			folder_read = true
		else:
			_size = Vector2i(int(arg.get_slice("x", 0)), int(arg.get_slice("x", 1)))
	DirAccess.make_dir_recursive_absolute(_folder)
	_build_stage()
	await _frames(WARM_UP)
	var bare := _video_memory()
	await _measure_all("vuoto", [GAME, BAND])
	await _bring_old()
	_memory["Wren di prima"] = _video_memory() - bare
	await _measure_all("Wren di prima", [GAME])
	await _take_away()
	await _bring_new()
	_memory["Wren definitivo"] = _video_memory() - bare
	await _measure_all("Wren definitivo", [GAME, BAND])
	await _measure_voices()
	await _measure_lanterns()
	_write()
	print("WREN|END|%.0f s" % (Time.get_ticks_msec() / 1000.0))
	get_tree().quit()


## She breathes and blinks: a still body would not pay for its skinning.
func _process(_delta: float) -> void:
	if _skeleton == null:
		return
	var time := Time.get_ticks_msec() / 1000.0
	if _chest >= 0:
		var turn := Quaternion(Vector3.RIGHT, 0.01 * sin(time * 2.0))
		_skeleton.set_bone_pose_rotation(
			_chest, _skeleton.get_bone_rest(_chest).basis.get_rotation_quaternion() * turn
		)
	for face in _faces:
		for lid: String in ["eyeBlinkLeft", "eyeBlinkRight"]:
			var shape := face.find_blend_shape_by_name(lid)
			if shape >= 0:
				face.set_blend_shape_value(shape, maxf(0.0, sin(time * 3.0) * 4.0 - 3.0))
	if _dress:
		_dress.segui(_distance)


func _build_stage() -> void:
	_view = SubViewport.new()
	_view.size = _size
	_view.own_world_3d = true
	_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	_view.msaa_3d = Viewport.MSAA_4X
	_view.screen_space_aa = Viewport.SCREEN_SPACE_AA_SMAA
	_view.positional_shadow_atlas_size = 4096
	add_child(_view)
	RenderingServer.viewport_set_measure_render_time(_view.get_viewport_rid(), true)
	RenderingServer.directional_shadow_atlas_set_size(4096, true)
	RenderingServer.sub_surface_scattering_set_scale(0.010, 0.01)
	RenderingServer.sub_surface_scattering_set_quality(
		RenderingServer.SUB_SURFACE_SCATTERING_QUALITY_MEDIUM
	)
	_camera.near = 0.05
	_view.add_child(_camera)
	var paint := ProceduralSkyMaterial.new()
	paint.sky_top_color = Color("4A8CC6")
	paint.sky_horizon_color = Color("E5E0C8")
	paint.ground_bottom_color = Color("6E5A46")
	paint.ground_horizon_color = Color("E5E0C8")
	_world.background_mode = Environment.BG_SKY
	_world.sky = Sky.new()
	_world.sky.sky_material = paint
	_world.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	_world.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var holder := WorldEnvironment.new()
	holder.environment = _world
	_view.add_child(holder)
	_sun.light_color = Color("FFD89C")
	_sun.light_energy = 2.2
	_sun.shadow_enabled = true
	_view.add_child(_sun)
	_sun.look_at_from_position(Vector3(-0.55, 0.62, 0.60), Vector3.ZERO)
	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color("7A5E44")
	wood.roughness = 0.9
	# Something for the farther shadows to do: a ground, two houses, a gate.
	for block: Array in [
		[Vector3(0, -0.05, 0), Vector3(60, 0.1, 60)],
		[Vector3(3, 2, -6), Vector3(4, 4, 3)],
		[Vector3(-4, 1.6, -9), Vector3(5, 3.2, 3)],
		[Vector3(0.9, 1.4, -3), Vector3(0.2, 2.8, 0.2)],
		[Vector3(-1.4, 1.4, -3.6), Vector3(0.2, 2.8, 0.2)],
	]:
		var piece := MeshInstance3D.new()
		var box := BoxMesh.new()
		box.size = block[1]
		piece.mesh = box
		piece.position = block[0]
		piece.material_override = wood
		_view.add_child(piece)
	for place: Vector3 in LANTERNS:
		var lantern := OmniLight3D.new()
		lantern.position = place
		lantern.light_color = Color("FFB469")
		lantern.light_energy = 2.0
		lantern.omni_range = 9.0
		lantern.shadow_enabled = true
		lantern.visible = false
		_view.add_child(lantern)
		_lanterns.append(lantern)


## In a close-up the first of four shadow bands is all hers; the game has two, for the harbour.
func _set_shadows(kind: String) -> void:
	var band := kind == BAND
	_sun.directional_shadow_max_distance = REACH
	_sun.directional_shadow_mode = (
		DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
		if band
		else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	)
	_sun.directional_shadow_split_1 = FACE_BAND / REACH if band else 0.1
	_sun.directional_shadow_split_2 = 0.07
	_sun.directional_shadow_split_3 = 0.3
	_sun.shadow_blur = 0.6 if band else 2.2
	_sun.shadow_bias = 0.012 if band else 0.03
	_sun.shadow_normal_bias = 0.5 if band else 1.0


func _bring_old() -> void:
	_wren = (load(OLD_WREN) as PackedScene).instantiate()
	await _place_wren()


func _bring_new() -> void:
	_wren = (load(NEW_WREN + "wren_intero.glb") as PackedScene).instantiate()
	_dress = WrenMateriali.new(NEW_WREN.trim_suffix("/"))
	_dress.vesti(_wren)
	await _place_wren()


func _place_wren() -> void:
	_view.add_child(_wren)
	_skeleton = _wren.find_children("*", "Skeleton3D", true, false)[0]
	_chest = _skeleton.find_bone("DEF-spine.003")
	if _chest < 0:
		_chest = _skeleton.find_bone("chest")
	if _chest < 0:
		push_warning("Wren: no chest bone, the skinning is measured on the lids only")
	for mesh: MeshInstance3D in _wren.find_children("*", "MeshInstance3D", true, false):
		if mesh.get_blend_shape_count() > 0:
			_faces.append(mesh)
	_look(VIEWS[0])
	await _frames(WARM_UP)


func _take_away() -> void:
	_faces.clear()
	_skeleton = null
	_wren.queue_free()
	_wren = null
	await _frames(10)


func _look(view: Array) -> void:
	_distance = view[1]
	_camera.fov = view[3]
	var aim: Vector3 = view[2]
	var from := aim + Vector3(0.28, 0.03, 0.96).normalized() * _distance
	_camera.look_at_from_position(from, aim)


func _measure_all(who: String, shadows: Array) -> void:
	for view: Array in VIEWS:
		_look(view)
		for kind: String in shadows:
			_set_shadows(kind)
			await _measure(view[0], who, kind)
			if who != "vuoto":
				await _picture("%s, %s, %s" % [view[0], who, kind])
	_write()


## The close-up with its band, without one voice at a time: what each of them is worth.
func _measure_voices() -> void:
	for view: Array in VIEWS.slice(0, 2):
		_look(view)
		_set_shadows(BAND)
		_sun.shadow_enabled = false
		await _measure(view[0], "Wren definitivo", "senza ombre del sole")
		_sun.shadow_enabled = true
		RenderingServer.sub_surface_scattering_set_quality(
			RenderingServer.SUB_SURFACE_SCATTERING_QUALITY_DISABLED
		)
		await _measure(view[0], "Wren definitivo", "senza luce diffusa sotto la pelle")
		RenderingServer.sub_surface_scattering_set_quality(
			RenderingServer.SUB_SURFACE_SCATTERING_QUALITY_MEDIUM
		)
		var ends: Dictionary[ShaderMaterial, Material] = {}
		for hair in _hair():
			ends[hair] = hair.next_pass
			hair.next_pass = null
		await _measure(view[0], "Wren definitivo", "senza punte sfumate dei capelli")
		for hair in ends:
			hair.next_pass = ends[hair]
		_view.msaa_3d = Viewport.MSAA_2X
		await _measure(view[0], "Wren definitivo", "bordi puliti 2X invece di 4X")
		_view.msaa_3d = Viewport.MSAA_4X
	_write()


func _measure_lanterns() -> void:
	var view: Array = VIEWS[2]
	_look(view)
	_set_shadows(GAME)
	_sun.light_energy = 0.15
	_world.background_energy_multiplier = 0.15
	for lantern in _lanterns:
		lantern.visible = true
	await _measure(view[0], "Wren definitivo", "tre lanterne, ombra del corpo intero")
	await _picture("lanterne, corpo intero")
	_dress.ombra_leggera()
	_sun.shadow_caster_mask = WrenMateriali.MASCHERA_SOLE
	for lantern in _lanterns:
		lantern.shadow_caster_mask = WrenMateriali.MASCHERA_LANTERNE
	await _measure(view[0], "Wren definitivo", "tre lanterne, ombra leggera")
	await _picture("lanterne, ombra leggera")


func _hair() -> Array[ShaderMaterial]:
	var found: Array[ShaderMaterial] = []
	for mesh: MeshInstance3D in _wren.find_children("wren_capelli*", "MeshInstance3D", true, false):
		var hair := mesh.get_surface_override_material(0) as ShaderMaterial
		if hair and hair.next_pass and hair not in found:
			found.append(hair)
	return found


## The median of each round, and the best round: whatever else the computer does only adds time.
func _measure(view: String, who: String, how: String) -> void:
	var screen := _view.get_viewport_rid()
	var best := INF
	var worst := 0.0
	var cpu := INF
	for turn in 1 if _quick else ROUNDS:
		await CardRest.rest(get_tree())
		await _frames(WARM_UP)
		var gpu: Array[float] = []
		var main: Array[float] = []
		for frame in 1 if _quick else MEASURED:
			await RenderingServer.frame_post_draw
			gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(screen))
			main.append(RenderingServer.viewport_get_measured_render_time_cpu(screen))
		gpu.sort()
		main.sort()
		best = minf(best, gpu[gpu.size() / 2])
		cpu = minf(cpu, main[main.size() / 2])
		worst = maxf(worst, gpu[int(gpu.size() * 0.95)])
	var row := {
		"vista": view,
		"chi": who,
		"come": how,
		"gpu_ms": snappedf(best, 0.01),
		"gpu_peggiore_ms": snappedf(worst, 0.01),
		"cpu_ms": snappedf(cpu, 0.01),
		"triangoli": _triangles(Viewport.RENDER_INFO_TYPE_VISIBLE),
		"triangoli_ombre": _triangles(Viewport.RENDER_INFO_TYPE_SHADOW),
	}
	_rows.append(row)
	print("WREN|", JSON.stringify(row))


func _triangles(kind: Viewport.RenderInfoType) -> int:
	return _view.get_render_info(kind, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME)


func _picture(title: String) -> void:
	await RenderingServer.frame_post_draw
	var picture := _view.get_texture().get_image()
	picture.convert(Image.FORMAT_RGB8)
	picture.save_jpg(
		_folder.path_join(title.replace(", ", "-").replace(" ", "_").replace("'", "") + ".jpg"),
		0.95
	)


func _video_memory() -> float:
	return RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / MB


func _frames(count: int) -> void:
	for frame in count if not _quick else mini(count, 2):
		await RenderingServer.frame_post_draw


func _cost(view: String, who: String, how: String) -> float:
	for row in _rows:
		if row["vista"] == view and row["chi"] == who and row["come"] == how:
			return row["gpu_ms"]
	return NAN


func _write() -> void:
	var card := RenderingServer.get_video_adapter_name()
	var lines: PackedStringArray = [
		"# Wren da vicino: quanto costa",
		"",
		(
			"Scheda: %s. Immagine: %d×%d, nativa, bordi 4X e SMAA. Tempo della scheda video."
			% [card, _size.x, _size.y]
		),
		"",
		"| Vista | Chi | Come | Tutto (ms) | Solo Wren (ms) | Peggiore (ms) | Triangoli | Nelle ombre |",
		"| --- | --- | --- | --- | --- | --- | --- | --- |",
	]
	for row in _rows:
		var bare := _cost(row["vista"], "vuoto", row["come"])
		if is_nan(bare):
			bare = _cost(row["vista"], "vuoto", BAND)
		var hers := "%.2f" % (row["gpu_ms"] - bare)
		# With the lanterns lit, or fewer samples, the empty stage measured is not the same.
		if row["chi"] == "vuoto" or "lanterne" in row["come"] or "2X" in row["come"]:
			hers = ""
		lines.append(
			(
				"| %s | %s | %s | %.2f | %s | %.2f | %d | %d |"
				% [
					row["vista"],
					row["chi"],
					row["come"],
					row["gpu_ms"],
					hers,
					row["gpu_peggiore_ms"],
					row["triangoli"],
					row["triangoli_ombre"]
				]
			)
		)
	lines.append_array(["", "Memoria video in più rispetto alla scena vuota:", ""])
	for who in _memory:
		lines.append("- %s: %.0f MB" % [who, _memory[who]])
	_save("wren_costi.md", "\n".join(lines) + "\n")
	_save(
		"wren_costi.json",
		JSON.stringify({"scheda": card, "righe": _rows, "memoria_mb": _memory}, "  ") + "\n"
	)


func _save(title: String, text: String) -> void:
	var file := FileAccess.open(_folder.path_join(title), FileAccess.WRITE)
	file.store_string(text)
