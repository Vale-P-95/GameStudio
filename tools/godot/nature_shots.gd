## Evidence screenshots of the trees, the grass and the ground of a land (needs a display or
## xvfb). Views stand next to a tree of the layout, so they follow it when the layout changes.
##
## Usage: godot --path . res://tools/godot/nature_shots.tscn -- <out_dir> [view,view...]
## All the views of one run belong to one land.
## Environment for software renderers: NATURE_LOW=1 turns off MSAA, soft shadows and
## anisotropy; NATURE_HIDE=<node,node> hides children of the world by name.
## On a real graphics card NATURE_BENCH=1 also prints the frame time of each view (GPU and CPU
## milliseconds, average and worst of 180 frames). Run it with --disable-vsync, 1920x1080.
## NATURE_PROFILE=1 measures each view again with one thing switched off at a time, to see what
## the frame is spent on.
extends Node

## [kind of object, "rule:<dressing rule>" or "", index of it or position, eye offset (m),
## look offset (m), fov, preset].
const VIEWS := {
	"quercia_vicino":
	["tree_green", 12, Vector3(7, 1.8, 9), Vector3(0, 3.6, 0), 62.0, "plains_morning"],
	"corteccia_quercia":
	["village_oak", 0, Vector3(-3.5, 1.9, 5.5), Vector3(0, 2.4, 0), 62.0, "plains_noon"],
	"chioma": ["tree_green", 12, Vector3(3.5, 1.9, 4.5), Vector3(0, 5.0, 0), 60.0, "plains_noon"],
	"albero_oro": ["tree_gold", 6, Vector3(-8, 1.8, 9), Vector3(0, 3.4, 0), 62.0, "plains_noon"],
	"boschetto": ["tree_green", 2, Vector3(26, 3.0, 30), Vector3(0, 2.5, 0), 60.0, "plains_noon"],
	"prato":
	["", Vector3(-34, 0, 346), Vector3(0, 1.7, 0), Vector3(-20, 0.2, -20), 65.0, "plains_morning"],
	"terreno":
	["", Vector3(8, 0, 420), Vector3(0, 1.7, 0), Vector3(-6, 0.0, -9), 65.0, "plains_noon"],
	"lontano":
	["", Vector3(-20, 0, 400), Vector3(0, 34, 0), Vector3(-45, 0, -110), 60.0, "plains_morning"],
	"cespugli":
	["", Vector3(-22, 0, 372), Vector3(-3, 1.6, 4), Vector3(3, 0.5, -4), 60.0, "plains_noon"],
	"strada":
	[
		"",
		Vector3(-34, 0, 346),
		Vector3(-15, 1.7, 1),
		Vector3(-26, 0.2, -16),
		65.0,
		"plains_morning"
	],
	"parete": ["tree_green", 2, Vector3(8, 2.2, 14), Vector3(-26, 5, -6), 65.0, "plains_noon"],
	"roccia":
	["", Vector3(-150, 0, 610), Vector3(0, 1.8, 0), Vector3(-60, 7, 44), 65.0, "plains_noon"],
	"piede_roccia":
	["", Vector3(-206, 0, 640), Vector3(0, 1.7, 0), Vector3(-12, 3, 8), 65.0, "plains_morning"],
	"piazza":
	["", Vector3(-300, 0, 92), Vector3(0, 2.2, 0), Vector3(-6, 0.5, -14), 65.0, "plains_noon"],
	"detriti":
	["", Vector3(-214, 0, 643), Vector3(9, 1.7, -8), Vector3(-3, 1.5, 2), 65.0, "plains_noon"],
	"campo":
	["", Vector3(58, 0, 292), Vector3(0, 2.6, 0), Vector3(-26, 0, -34), 65.0, "plains_morning"],
	"suolo":
	["", Vector3(-26, 0, 338), Vector3(0, 1.5, 0), Vector3(-4, 0, -4), 65.0, "plains_noon"],
	"affioramento":
	["rule:outcrop_boulders", 3, Vector3(7, 1.9, 9), Vector3(0, 0.6, 0), 65.0, "plains_morning"],
	"macchia":
	["rule:thicket_oaks", 4, Vector3(12, 1.9, 13), Vector3(0, 2.0, 0), 65.0, "plains_noon"],
	"orti":
	["garden_plot_beans", 2, Vector3(5, 1.9, 5), Vector3(0, 0.6, 0), 65.0, "plains_morning"],
	"fieno": ["hay_bale", 0, Vector3(4.5, 1.7, 4), Vector3(0, 0.4, 0), 62.0, "plains_morning"],
	"ponte_legno":
	["plank_bridge", 0, Vector3(4, 1.2, 15), Vector3(0, -0.5, 0), 65.0, "plains_noon"],
	"muretto":
	["drystone_a", 6, Vector3(2.6, 1.6, 2.6), Vector3(0, 0.4, 0), 60.0, "plains_morning"],
	"muretto_notte":
	["drystone_a", 6, Vector3(2.6, 1.6, 2.6), Vector3(0, 0.4, 0), 60.0, "plains_night"],
	"controluce": ["tree_green", 12, Vector3(-9, 1.7, 7), Vector3(4, 3.2, -4), 65.0, "plains_edge"],
	"mese":
	["", Vector3(60, 0, 300), Vector3(0, 40, 0), Vector3(20, 34, -300), 34.0, "plains_noon"],
	"borgo":
	["", Vector3(-390, 0, -339), Vector3(0, 9, 0), Vector3(-32, 4, -29), 65.0, "plains_morning"],
	"borgo_arnie":
	["", Vector3(-407, 0, -374), Vector3(0, 1.7, 0), Vector3(-6, 1.2, 8), 65.0, "plains_morning"],
	"panorama":
	["", Vector3(140, 0, 420), Vector3(0, 70, 0), Vector3(-300, 0, -300), 60.0, "plains_morning"],
}

## Views of the other lands: the first word of their name picks the world.
const CEDAR_VIEWS := {
	"cedar_strada":
	["", Vector3(-150, 0, 285), Vector3(0, 1.7, 0), Vector3(-25, 2.4, -20), 68.0, "cedar_noon"],
	"cedar_corteccia":
	["giant_cedar", 10, Vector3(12, 1.9, 5), Vector3(0, 2.6, 0), 62.0, "cedar_noon"],
	"cedar_corteccia_colonna":
	["rule:columns", 40, Vector3(-3, 1.8, 5.5), Vector3(0, 2.4, 0), 62.0, "cedar_noon"],
	"cedar_sentiero":
	["", Vector3(-62, 0, 112), Vector3(3, 1.7, 14), Vector3(-6, 2.0, -12), 68.0, "cedar_morning"],
	"cedar_grande":
	["", Vector3(-12, 0, -262), Vector3(4, 2.0, 0), Vector3(-10, 9, -40), 72.0, "cedar_noon"],
	"cedar_piede":
	["", Vector3(-22, 0, -286), Vector3(2, 2.4, 0), Vector3(-10, 2.6, -14), 64.0, "cedar_noon"],
	"cedar_fuochi":
	["", Vector3(-12, 0, -262), Vector3(4, 2.0, 0), Vector3(-10, 9, -40), 72.0, "cedar_fires"],
	"cedar_guardia":
	["", Vector3(74, 0, -48), Vector3(0, 1.8, 0), Vector3(2, 7, -30), 74.0, "cedar_morning"],
	"cedar_segheria":
	["", Vector3(-80, 0, 402), Vector3(0, 2.4, 0), Vector3(30, 3, -22), 68.0, "cedar_noon"],
	"cedar_suolo":
	["", Vector3(-112, 0, 262), Vector3(0, 1.6, 0), Vector3(-4, 0, -4), 65.0, "cedar_noon"],
	"cedar_leshy_ceppo":
	["", Vector3(-190, 0, 250), Vector3(7.5, 2.3, 6.5), Vector3(-1, 1.2, -1), 65.0, "cedar_noon"],
	"cedar_leshy_arrivo":
	["", Vector3(-160, 0, 272), Vector3(3, 2.3, 2), Vector3(-10, 1.3, -8), 65.0, "cedar_noon"],
	"cedar_leshy_anello":
	["", Vector3(-300, 0, 270), Vector3(0, 2.3, 6), Vector3(0, 1.3, -10), 65.0, "cedar_noon"],
	"cedar_leshy_tronco":
	["", Vector3(-131, 0, 330), Vector3(6, 2.3, 6), Vector3(0, 0.8, 0), 65.0, "cedar_noon"],
	"cedar_leshy_muschio":
	["", Vector3(-243, 0, 316), Vector3(6, 2.3, -6), Vector3(0, 0.8, 0), 65.0, "cedar_noon"],
	"cedar_leshy_bosco":
	["", Vector3(-225, 0, 225), Vector3(5, 2.3, 5), Vector3(-6, 1.0, -8), 65.0, "cedar_noon"],
	"cedar_tronco":
	["rule:fallen_logs", 23, Vector3(3, 2.4, 9), Vector3(0, 0.6, 0), 62.0, "cedar_noon"],
	"cedar_ceppo":
	["rule:old_stumps", 12, Vector3(4, 2.6, 5), Vector3(0, 0.8, 0), 62.0, "cedar_noon"],
	"cedar_asce":
	["", Vector3(-12, 0, -278), Vector3(5, 1.7, 5), Vector3(-6, 0.8, -2), 62.0, "cedar_noon"],
	"cedar_alto":
	["", Vector3(-40, 0, 440), Vector3(0, 60, 0), Vector3(0, 40, -120), 62.0, "cedar_noon"],
}
const STILLMERE_VIEWS := {
	"stillmere_sassi":
	["rule:mossy_rocks_crags", 12, Vector3(6, 1.9, 8), Vector3(0, 0.3, 0), 60.0, "morning_woods"],
	"stillmere_masso":
	["rule:mossy_rocks", 34, Vector3(-5, 1.8, 6), Vector3(0, 0.3, 0), 58.0, "morning_hodag"],
	"stillmere_ontani":
	["", Vector3(-292, 0, 8), Vector3(0, 2.6, 0), Vector3(-24, 2.2, -22), 70.0, "morning_woods"],
	"stillmere_passerella":
	["", Vector3(-345, 0, -47), Vector3(0, 2.3, 0), Vector3(-14, 2.6, -20), 72.0, "dawn_fog"],
	"stillmere_approdo":
	["", Vector3(-195, 0, 72), Vector3(5.5, 3.6, 2.5), Vector3(-6, 0.3, -0.6), 62.0, "dawn_fog"],
	"stillmere_hodag":
	["", Vector3(-425, 0, -178), Vector3(8, 2.6, 21), Vector3(-4, 0.4, -8), 66.0, "dawn_fog"],
	"stillmere_pietra":
	["", Vector3(-195, 0, 70.2), Vector3(2.6, 1.7, 2.4), Vector3(0, 0.9, 0), 55.0, "dawn_fog"],
	"stillmere_villaggio":
	[
		"",
		Vector3(-150, 0, 175),
		Vector3(-14, 2.2, -8),
		Vector3(-46, 2.5, -80),
		65.0,
		"morning_lift"
	],
	"stillmere_strada":
	["", Vector3(-142, 0, 545), Vector3(3, 1.7, 12), Vector3(-2, 1.4, -20), 68.0, "morning_lift"],
	"stillmere_riva":
	["rule:lilies", 40, Vector3(4, 1.8, 7), Vector3(0, 0.3, 0), 65.0, "morning_hodag"],
	"stillmere_canneto":
	["", Vector3(-60, 0, 215), Vector3(0, 1.7, 0), Vector3(20, 1.0, 14), 65.0, "morning_hodag"],
	"stillmere_bosco":
	["", Vector3(-300, 0, 192), Vector3(8, 1.8, -8), Vector3(-10, 3.4, 13), 68.0, "morning_woods"],
	"stillmere_suolo":
	["", Vector3(-250, 0, 134), Vector3(0, 1.6, 0), Vector3(-4, 0, 4), 65.0, "morning_hodag"],
	"stillmere_guado":
	["", Vector3(48, 0, 385), Vector3(0, 2.4, 0), Vector3(-26, 0.4, -34), 68.0, "sunset_ford"],
	"stillmere_ontano":
	["rule:marsh_alders", 9, Vector3(7, 2.0, 9), Vector3(0, 3.6, 0), 66.0, "morning_woods"],
	"stillmere_corteccia":
	["rule:marsh_alders", 9, Vector3(3.5, 1.9, 4), Vector3(0, 2.6, 0), 66.0, "morning_woods"],
	"vales_corteccia":
	["rule:fantree_shrine", 0, Vector3(-3.5, 2.4, 6.0), Vector3(0, 2.6, 0), 62.0, "vale_morning"],
	"vales_corteccia_cedro":
	["rule:west_pines", 5, Vector3(3, 1.8, 3.5), Vector3(0, 1.8, 0), 62.0, "vale_morning"],
	"narrows_corteccia":
	["rule:lee_pines", 3, Vector3(3, 1.8, 3.5), Vector3(0, 1.8, 0), 62.0, "narrows_morning"],
	"narrows_corteccia_vento":
	["rule:windward_pines", 9, Vector3(-3, 1.8, 3.5), Vector3(0, 1.8, 0), 62.0, "narrows_morning"],
	"floe_corteccia":
	["rule:pine_1", 0, Vector3(-3.6, 2.2, -4.6), Vector3(0, 2.0, 0), 62.0, "floe_day"],
	"scrivenhold_corteccia":
	["rule:linden_gate_w_4", 0, Vector3(2.6, 1.9, 4.2), Vector3(0, 1.9, 0), 62.0, "hold_morning"],
	"stillmere_ceppo":
	["rule:marsh_stumps", 7, Vector3(3, 1.9, 4), Vector3(0, 0.6, 0), 60.0, "morning_hodag"],
	"stillmere_alto":
	["", Vector3(-140, 0, 300), Vector3(0, 60, 0), Vector3(-90, 0, -190), 62.0, "morning_lift"],
}
## Views of the new flora of each land, next to a plant of one of its rules.
const FLORA_VIEWS := {
	"stillmere_flora":
	["rule:lantern_willows", 0, Vector3(6, 2.2, 9), Vector3(0, 2.2, 0), 68.0, "morning_lift"],
	"cedar_flora":
	["rule:maple_great_clearing", 0, Vector3(6, 2.2, 9), Vector3(0, 2.2, 0), 68.0, "cedar_noon"],
	"plains_flora":
	["rule:road_poplars", 0, Vector3(6, 2.2, 9), Vector3(0, 2.2, 0), 68.0, "plains_noon"],
	"vales_flora":
	["rule:fantree_shrine", 0, Vector3(-5, 9.0, 12), Vector3(0, 2.5, 0), 68.0, "vale_morning"],
	"narrows_flora":
	["rule:road_sailleaves", 0, Vector3(6, 2.2, 9), Vector3(0, 2.2, 0), 68.0, "narrows_morning"],
	"vales_acero":
	["mountain_maple_a", 56, Vector3(3.2, 1.8, 4.2), Vector3(0, 2.0, 0), 62.0, "vale_morning"],
	"vales_acero_basso":
	["mountain_maple_b", 16, Vector3(-2.6, 1.7, 3.2), Vector3(0, 1.3, 0), 62.0, "vale_morning"],
	"vales_pino_rupe":
	["mountain_cliff_pine", 6, Vector3(-3.0, 2.0, 4.4), Vector3(0.6, 1.5, 0), 62.0, "vale_morning"],
	"narrows_pino_ciglio":
	["coast_brim_pine", 0, Vector3(4.0, 2.2, 5.5), Vector3(0, 2.4, 0), 62.0, "narrows_morning"],
	"narrows_pino_ciglio_mare":
	["coast_brim_pine", 2, Vector3(-4.5, 2.2, 5.0), Vector3(0, 2.4, 0), 62.0, "narrows_morning"],
	"vales_fiorito":
	["mountain_blossom_tree", 0, Vector3(1.5, 1.8, 5.0), Vector3(0, 1.9, 0), 62.0, "vale_morning"],
	"vales_ciliegio":
	["mountain_cherry_a", 0, Vector3(3.0, 1.7, 4.4), Vector3(0, 1.8, 0), 62.0, "vale_morning"],
	"vales_gelso":
	["mountain_mulberry", 1, Vector3(2.4, 1.7, 4.2), Vector3(0, 1.9, 0), 62.0, "vale_morning"],
	"vales_frutteto":
	["mountain_orchard_tree", 0, Vector3(2.0, 1.6, 3.6), Vector3(0, 1.3, 0), 62.0, "vale_morning"],
	"vales_muro_albero":
	[
		"mountain_ruin_wall_tree",
		0,
		Vector3(-1.5, 2.2, 5.5),
		Vector3(0, 1.8, 0),
		62.0,
		"vale_morning"
	],
	"vales_desideri":
	["mountain_wishing_tree", 0, Vector3(2.0, 2.0, 7.5), Vector3(0, 2.8, 0), 62.0, "vale_morning"],
	"floe_campana":
	["floe_bell_tree", 0, Vector3(1.8, 1.8, 4.2), Vector3(0, 1.8, 0), 62.0, "floe_day"],
	"floe_betulla":
	["floe_birch_gold", 0, Vector3(0.8, 1.2, 1.9), Vector3(0, 0.5, 0), 62.0, "floe_day"],
	"pianure_albero_secco":
	["dead_tree", 0, Vector3(3.0, 2.0, 7.0), Vector3(0, 2.8, 0), 62.0, "plains_noon"],
	"floe_albero_morto":
	["floe_dead_tree", 0, Vector3(3.0, 2.0, 4.5), Vector3(0, 1.9, 0), 62.0, "floe_day"],
	"floe_albero_morto_retro":
	["floe_dead_tree", 2, Vector3(-3.0, 2.0, 4.5), Vector3(0, 1.9, 0), 62.0, "floe_day"],
	"floe_flora": ["rule:pine_1", 0, Vector3(6, 2.2, 9), Vector3(0, 2.2, 0), 68.0, "floe_day"],
	"scrivenhold_flora":
	["rule:linden_gate_w", 0, Vector3(7, 2.5, 13), Vector3(0, 3.0, 0), 68.0, "hold_morning"],
}
const WORLDS := {
	"vales": "res://src/levels/eight_vales/eight_vales_world.tscn",
	"narrows": "res://src/levels/narrows/narrows_world.tscn",
	"floe": "res://src/levels/floe/floe_world.tscn",
	"scrivenhold": "res://src/levels/scrivenhold/scrivenhold_world.tscn",
	"cedar": "res://src/levels/cedar_deep/cedar_deep_world.tscn",
	"stillmere": "res://src/levels/stillmere/stillmere_world.tscn",
}
const PLAINS := "res://src/levels/hollow_plains/hollow_plains_world.tscn"
const BENCH_FRAMES := 180

var _world: StillmereWorld


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out_dir := args[0] if args.size() > 0 else "user://shots"
	var wanted := args[1].split(",") if args.size() > 1 else PackedStringArray(VIEWS.keys())
	DirAccess.make_dir_recursive_absolute(out_dir)
	var camera := Camera3D.new()
	camera.far = 5000.0
	add_child(camera)
	camera.current = true
	var land: String = WORLDS.get(wanted[0].get_slice("_", 0), PLAINS)
	_world = load(land).instantiate()
	_world.with_player = false
	_world.show_poi_labels = false
	var built := Time.get_ticks_msec()
	add_child(_world)
	print("world built in %d ms" % (Time.get_ticks_msec() - built))
	_hide_helpers()
	if OS.get_environment("NATURE_LOW") == "1":
		_world.apply_quality(false)
	_soften_ground_filter()
	for hidden: String in OS.get_environment("NATURE_HIDE").split(",", false):
		(_world.get_node(hidden) as Node3D).hide()
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	for view_name in wanted:
		await _shoot(camera, view_name, out_dir)
	get_tree().quit()


## Software Vulkan (lavapipe) is slow and unstable with anisotropy on the ground arrays.
func _soften_ground_filter() -> void:
	var ground := _world.terrain.material.shader_override
	ground.code = ground.code.replace("_mipmap_anisotropic", "_mipmap")


func _hide_helpers() -> void:
	for marker in get_tree().get_nodes_in_group("poi"):
		var pillar := marker.get_node_or_null("Pillar") as Node3D
		if pillar != null:
			pillar.hide()
	for box in get_tree().get_nodes_in_group("creature_placeholder"):
		(box as Node3D).hide()
	for ring in _world.find_children("ArenaRing*", "MeshInstance3D", true, false):
		(ring as Node3D).hide()


func _shoot(camera: Camera3D, view_name: String, out_dir: String) -> void:
	var view: Array = VIEWS.get(
		view_name,
		CEDAR_VIEWS.get(view_name, STILLMERE_VIEWS.get(view_name, FLORA_VIEWS.get(view_name, [])))
	)
	var at: Vector3 = view[1] if view[0] == "" else _object_spot(view[0], view[1])
	camera.fov = view[4]
	_world.apply_preset(view[5])
	camera.global_position = _above(at + view[2])
	camera.look_at(_above(at + view[3]))
	# A software renderer takes a minute per frame: nothing is drawn until the grass is ready.
	RenderingServer.render_loop_enabled = false
	for i in 4:
		await get_tree().process_frame
	for ring in _world.ground.grass:
		ring.finish()
	RenderingServer.render_loop_enabled = true
	var started := Time.get_ticks_msec()
	for i in 3:
		await get_tree().process_frame
	print("three frames in %d ms" % (Time.get_ticks_msec() - started))
	var draws := RenderingServer.get_rendering_info(
		RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME
	)
	var tris := RenderingServer.get_rendering_info(
		RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME
	)
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out_dir, view_name])
	print("saved %s: %d draw calls, %d primitives" % [view_name, draws, tris])
	if OS.get_environment("NATURE_BENCH") == "1":
		await _bench(view_name)
	if OS.get_environment("NATURE_PROFILE") == "1":
		await _profile(view_name)


## The same view with one cost switched off at a time.
func _profile(view_name: String) -> void:
	var sun := _world.sun
	var screen := get_viewport()
	var soft := RenderingServer.SHADOW_QUALITY_SOFT_HIGH
	var tries := {
		"no_shadows": [sun, "shadow_enabled", false],
		"two_splits": [sun, "directional_shadow_mode", DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS],
		"no_blend": [sun, "directional_shadow_blend_splits", false],
		"shadows_110m": [sun, "directional_shadow_max_distance", 110.0],
		"no_msaa": [screen, "msaa_3d", Viewport.MSAA_DISABLED],
		"scale_77": [screen, "scaling_3d_scale", 0.77],
		"scale_50": [screen, "scaling_3d_scale", 0.5],
		"no_glow": [_world.environment, "glow_enabled", false],
		"no_dressing": [_world.dressing, "visible", false],
		"no_terrain": [_world.terrain, "visible", false],
	}
	for what: String in tries:
		var target: Object = tries[what][0]
		var before: Variant = target.get(tries[what][1])
		target.set(tries[what][1], tries[what][2])
		await _bench("%s without %s" % [view_name, what])
		target.set(tries[what][1], before)
	RenderingServer.directional_soft_shadow_filter_set_quality(
		RenderingServer.SHADOW_QUALITY_SOFT_LOW
	)
	await _bench(view_name + " without soft_shadows")
	RenderingServer.directional_soft_shadow_filter_set_quality(soft)
	for ring in _world.ground.grass:
		ring.hide()
	await _bench(view_name + " without grass")
	for ring in _world.ground.grass:
		ring.show()
	var casters := _world.dressing.get_children().filter(
		func(node: Node) -> bool: return _casts(node as GeometryInstance3D)
	)
	for plant: GeometryInstance3D in casters:
		plant.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	await _bench(view_name + " without shadows of the plants")
	for plant: GeometryInstance3D in casters:
		plant.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON


func _casts(node: GeometryInstance3D) -> bool:
	return node != null and node.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_ON


func _bench(view_name: String) -> void:
	var screen := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(screen, true)
	for i in 30:
		await get_tree().process_frame
	var total := Vector2.ZERO
	var worst := Vector2.ZERO
	for i in BENCH_FRAMES:
		await get_tree().process_frame
		var spent := Vector2(
			RenderingServer.viewport_get_measured_render_time_gpu(screen),
			RenderingServer.viewport_get_measured_render_time_cpu(screen)
		)
		total += spent
		worst = worst.max(spent)
	var mean := total / BENCH_FRAMES
	print(
		(
			"bench %s: gpu %.2f ms (worst %.2f), cpu %.2f ms (worst %.2f), %s"
			% [
				view_name,
				mean.x,
				worst.x,
				mean.y,
				worst.y,
				RenderingServer.get_video_adapter_name()
			]
		)
	)


## Place of an object of the layout, or of the first plant of the nth cell of a dressing rule
## ("rule:<id>").
func _object_spot(kind: String, index: int) -> Vector3:
	if kind.begins_with("rule:"):
		var cells := _world.dressing.get_children().filter(
			func(node: Node) -> bool:
				return String(node.get_meta("rule_id", "")).begins_with(kind.substr(5))
		)
		var cell := cells[index % cells.size()] as MultiMeshInstance3D
		var spot := cell.position + cell.multimesh.get_instance_transform(0).origin
		return Vector3(spot.x, 0.0, spot.z)
	var seen := 0
	for item: Dictionary in _world.layout.data["objects"]:
		if item["k"] == kind:
			if seen == index:
				return Vector3(float(item["x"]), 0.0, float(item["z"]))
			seen += 1
	return Vector3.ZERO


func _above(at: Vector3) -> Vector3:
	var floor_y := _world.height_at(at.x, at.z)
	if _world.layout.has_water():
		floor_y = maxf(floor_y, _world.layout.water_level())
	return Vector3(at.x, floor_y + at.y, at.z)
