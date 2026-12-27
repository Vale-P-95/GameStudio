## Where the frame time of the two high views of the village goes, on real hardware: each view is
## measured as it is, then once for every part switched off alone. The difference from "tutto" is
## what that part costs.
##
## Usage: godot --path . --resolution 2560x1440 res://tools/godot/village_probe.tscn -- <out.json>
## [filter]. With a filter, only "tutto" and the parts whose name contains it are measured.
## Do not run it on software rendering: the numbers mean nothing there.
extends Node

const Shots := preload("res://tools/godot/hollow_plains_shots.gd")
const WANTED: Array[String] = ["borgo_alto", "piazza_alto"]
const WARMUP_FRAMES := 90
const MEASURED_FRAMES := 180
## Part name: the text of the ground shader to replace, and what replaces it.
const TERRAIN_SWITCHES := {
	"terreno_un_passaggio": ["if (bilerp && !one_ground) {", "if (false) {"],
	"terreno_normali_semplici":
	[
		"cross region artifacts\n\tif (bilerp) {",
		"cross region artifacts\n\tif (bilerp && v_vertex.y > 1e9) {"
	],
	"terreno_senza_dettaglio":
	["texture(detail_tex, v_vertex.xz / detail_metres).rgb * 2.0", "vec3(1.0)"],
	"terreno_senza_scala_lontana":
	["if (far_factor > 0. && any(", "if (false && far_factor > 0. && any("],
	"terreno_senza_proiezione": ["if (i_normal.y <= 0.84)", "if (i_normal.y <= -2.0)"],
}

var _world: HollowPlainsWorld
var _camera: Camera3D
var _undo: Array[Callable] = []


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out_path := args[0] if args.size() > 0 else "user://village_probe.json"
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	_camera = Camera3D.new()
	_camera.far = 4000.0
	add_child(_camera)
	_camera.current = true
	_world = load("res://src/levels/hollow_plains/hollow_plains_world.tscn").instantiate()
	_world.with_player = false
	_world.show_poi_labels = false
	add_child(_world)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	_world.apply_preset("plains_noon")
	var report := {"gpu": RenderingServer.get_video_adapter_name(), "views": {}}
	var parts: Dictionary[String, Callable] = {
		"tutto": func() -> void: pass,
		"ombre_sole": _no_sun_shadows,
		"ombre_a_meta_distanza": _short_shadows,
		"ombre_luci_locali": _no_local_shadows,
		"ssao_ssil": _no_screen_occlusion,
		"nebbia_volumetrica_e_bagliore": _no_fog_glow,
		"erba": _no_grass,
		"oggetti": _hide_class.bind("ObjectPlacer"),
		"edifici": _hide_class.bind("KitBuilding"),
		"terreno": _hide_class.bind("Terrain3D"),
		"istanze_multimesh": _hide_class.bind("MultiMeshInstance3D"),
		"contorni": _no_outlines,
		"grana_vicina": _no_grain,
		"scala_77": _smaller,
		"terreno_senza_pittura": _terrain_code.bind(TerrainQuality.STORYBOOK_PAINT, ""),
		"terreno_un_solo_angolo":
		_terrain_code.bind("bool bilerp = region_mip", "bool bilerp = false && region_mip"),
		"terreno_senza_ombra": _no_terrain_shadow,
		"ombre_delle_piante": _no_plant_shadows,
		"anisotropia_2x": _less_anisotropy,
	}
	# One piece of the ground shader switched off at a time, the rest left as it is
	for part: String in TERRAIN_SWITCHES:
		var switch: Array = TERRAIN_SWITCHES[part]
		parts[part] = _terrain_code.bind(switch[0], switch[1])
	var filter := args[1] if args.size() > 1 else ""
	for view_name in WANTED:
		var view: Array = Shots.VIEWS[view_name]
		_camera.fov = view[2]
		_camera.global_position = _above(view[0])
		_camera.look_at(_above(view[1]))
		var found := {}
		for part: String in parts:
			if filter and part != "tutto" and not part.contains(filter):
				continue
			parts[part].call()
			found[part] = await _measure()
			while not _undo.is_empty():
				_undo.pop_back().call()
			print(view_name, " ", part, " ", found[part])
		report["views"][view_name] = found
	var file := FileAccess.open(out_path, FileAccess.WRITE)
	file.store_string(JSON.stringify(report, "\t"))
	file.close()
	print("written ", out_path)
	get_tree().quit()


## Sets a property and remembers how to put it back.
func _turn(target: Object, property: StringName, value: Variant) -> void:
	_undo.append(target.set.bind(property, target.get(property)))
	target.set(property, value)


func _all(type: String) -> Array[Node]:
	return get_tree().root.find_children("*", type, true, false)


func _no_sun_shadows() -> void:
	for light in _all("DirectionalLight3D"):
		_turn(light, &"shadow_enabled", false)


func _short_shadows() -> void:
	for light: DirectionalLight3D in _all("DirectionalLight3D"):
		_turn(
			light, &"directional_shadow_max_distance", light.directional_shadow_max_distance * 0.5
		)


func _no_local_shadows() -> void:
	for type: String in ["OmniLight3D", "SpotLight3D"]:
		for light in _all(type):
			_turn(light, &"shadow_enabled", false)


func _no_screen_occlusion() -> void:
	for node: WorldEnvironment in _all("WorldEnvironment"):
		_turn(node.environment, &"ssao_enabled", false)
		_turn(node.environment, &"ssil_enabled", false)


func _no_fog_glow() -> void:
	for node: WorldEnvironment in _all("WorldEnvironment"):
		_turn(node.environment, &"volumetric_fog_enabled", false)
		_turn(node.environment, &"glow_enabled", false)


func _no_grass() -> void:
	for ring in _world.ground.grass:
		_turn(ring, &"visible", false)


func _hide_class(type: String) -> void:
	# find_children only knows engine classes: script classes are matched by their name
	for node in get_tree().root.find_children("*", "Node3D", true, false):
		var script := node.get_script() as Script
		var named := script != null and script.get_global_name() == type
		if named or node.is_class(type):
			_turn(node, &"visible", false)


func _kit_materials() -> Array:
	return KitSurface._cache.values() + KitSurface._copies


func _no_outlines() -> void:
	for material: ShaderMaterial in _kit_materials():
		_turn(material, &"next_pass", null)


func _no_grain() -> void:
	for material: ShaderMaterial in _kit_materials():
		for pair: Array in [["fade_from", 0.0], ["fade_to", 0.01]]:
			var before: Variant = material.get_shader_parameter(pair[0])
			_undo.append(material.set_shader_parameter.bind(pair[0], before))
			material.set_shader_parameter(pair[0], pair[1])


func _smaller() -> void:
	_turn(get_viewport(), &"scaling_3d_scale", 0.77)


## Measures the ground with a piece of its shader changed: what that piece costs.
func _terrain_code(from: String, to: String) -> void:
	var shader := _world.terrain.material.shader_override
	var code := shader.code
	if not code.contains(from):
		push_warning("village_probe: the terrain shader has no '%s'" % from.left(40))
		return
	_undo.append(shader.set_code.bind(code))
	shader.code = code.replace(from, to)


func _no_terrain_shadow() -> void:
	_turn(_world.terrain, &"cast_shadows", RenderingServer.SHADOW_CASTING_SETTING_OFF)


func _no_plant_shadows() -> void:
	for node: GeometryInstance3D in _all("MultiMeshInstance3D"):
		if node.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
			_turn(node, &"visible", false)
		else:
			_turn(node, &"cast_shadow", GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)


func _less_anisotropy() -> void:
	_turn(get_viewport(), &"anisotropic_filtering_level", Viewport.ANISOTROPY_2X)


func _measure() -> Dictionary:
	for i in WARMUP_FRAMES:
		await get_tree().process_frame
	var total := 0.0
	var gpu := 0.0
	var cpu := 0.0
	var viewport := get_viewport().get_viewport_rid()
	for i in MEASURED_FRAMES:
		var from := Time.get_ticks_usec()
		await get_tree().process_frame
		total += (Time.get_ticks_usec() - from) / 1000.0
		gpu += RenderingServer.viewport_get_measured_render_time_gpu(viewport)
		cpu += RenderingServer.viewport_get_measured_render_time_cpu(viewport)
	return {
		"mean_ms": snappedf(total / MEASURED_FRAMES, 0.01),
		"gpu_ms": snappedf(gpu / MEASURED_FRAMES, 0.01),
		"render_cpu_ms": snappedf(cpu / MEASURED_FRAMES, 0.01),
		"draws":
		RenderingServer.get_rendering_info(
			RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME
		),
		"triangles":
		RenderingServer.get_rendering_info(
			RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME
		),
	}


func _above(at: Vector3) -> Vector3:
	return Vector3(at.x, _world.height_at(at.x, at.z) + at.y, at.z)
