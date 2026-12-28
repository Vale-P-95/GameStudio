## What the sea of the new harbour costs on the real GPU, with Wren and her weapons in the scene.
##
## Usage (windowed, Forward+, vsync off):
##   godot --path . --rendering-method forward_plus --resolution 1920x1080 --disable-vsync \
##     res://tools/godot/harbour_water_bench.tscn -- <output folder>
## Every view is measured with the sea hidden, whole, and whole but for one of its parts: the
## difference is what the sea, or the part, costs. Takes about three minutes. Writes
## harbour_water_bench.json and a picture of every view.
extends Node

const LEVEL := "res://src/levels/narrows_porto/narrows_porto.tscn"
const GREY := preload("res://src/levels/narrows_porto/greybox.gdshader")
const WARMUP := 40
const FRAMES := 120
const MB := 1048576.0
const LIGHTS: Array[String] = ["narrows_noon", "narrows_dusk"]
## Eye and point looked at.
const VIEWS: Dictionary[String, Array] = {
	"mare_aperto": [Vector3(-11.0, 1.6, -24.0), Vector3(-20.0, 0.6, -46.0)],
	"riva_e_torre": [Vector3(-14.0, 1.8, 6.0), Vector3(-2.0, 0.0, -8.0)],
	"spiaggia_bagnata": [Vector3(-5.0, 1.2, 13.0), Vector3(-8.5, -0.3, 11.0)],
	"acqua_da_vicino": [Vector3(-10.5, 1.4, -17.0), Vector3(-6.0, -0.2, -13.0)],
}
## What changes on the water in each case.
const CASES: Dictionary[String, Dictionary] = {
	"mare_nascosto": {},
	"mare_intero": {},
	"senza_riflessi": {"reflections": 0.0},
	"senza_onde_ai_muri": {"lapping": 0.0, "edge_side": 0.0},
	"senza_luce_sul_fondo": {"caustics": 0.0},
	"senza_bagnato": {},
	"con_pioggia": {"rain": 1.0},
	"con_un_barile": {},
}


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var folder := args[0] if args.size() > 0 else "user://harbour_water_bench"
	DirAccess.make_dir_recursive_absolute(folder)
	var port: Node3D = (load(LEVEL) as PackedScene).instantiate()
	add_child(port)
	for i in WARMUP:
		await get_tree().process_frame
	(port.get("player") as Node).process_mode = Node.PROCESS_MODE_DISABLED
	port.set_physics_process(false)
	var sea := port.get_node("Sea") as HarbourSea
	var paint := sea.water.material_override as ShaderMaterial
	var camera := Camera3D.new()
	camera.fov = 55.0
	add_child(camera)
	camera.make_current()
	var screen := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(screen, true)
	var results := {
		"gpu": RenderingServer.get_video_adapter_name(),
		"resolution": str(get_viewport().get_visible_rect().size),
		"views": {},
	}
	for light in LIGHTS:
		port.call("show_light", light)
		for title: String in VIEWS:
			camera.look_at_from_position(VIEWS[title][0], VIEWS[title][1])
			var found := {}
			for case: String in CASES:
				found[case] = await _measure_case(case, sea, paint, screen)
				if case == "mare_intero":
					get_viewport().get_texture().get_image().save_jpg(
						"%s/%s_%s.jpg" % [folder, light, title], 0.92
					)
			results["views"]["%s_%s" % [light, title]] = found
			print(light, " ", title, " ", found)
	var file := FileAccess.open(folder.path_join("harbour_water_bench.json"), FileAccess.WRITE)
	file.store_string(JSON.stringify(results, "  "))
	file.close()
	get_tree().quit()


## Measures one of CASES and puts the water back as it was. The sea itself says `rain` and the
## things afloat at every frame: for those two it stands still.
func _measure_case(case: String, sea: HarbourSea, paint: ShaderMaterial, screen: RID) -> Dictionary:
	sea.water.visible = case != "mare_nascosto"
	sea.set_process(not (case in ["con_pioggia", "con_un_barile"]))
	var before := {}
	for title: String in CASES[case]:
		before[title] = paint.get_shader_parameter(title)
		paint.set_shader_parameter(title, CASES[case][title])
	if case == "con_un_barile":
		var one := PackedVector4Array([Vector4(-7.5, -14.5, 0.3, 0.2)])
		one.resize(HarbourSea.MAX_FLOATS)
		paint.set_shader_parameter(&"floats", one)
		paint.set_shader_parameter(&"float_count", 1)
	if case == "senza_bagnato":
		_dry(sea.get_parent(), true)
	var found := await _measure(screen)
	_dry(sea.get_parent(), false)
	paint.set_shader_parameter(&"float_count", 0)
	for title: String in before:
		paint.set_shader_parameter(title, before[title])
	return found


## Takes the wet away from sand and stone, or gives it back.
func _dry(root: Node, dry: bool) -> void:
	for piece: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		for material: Material in [piece.material_override, piece.material_overlay]:
			var paint := material as ShaderMaterial
			if paint != null and paint.shader in [GREY, HarbourSea.WET_COAT]:
				paint.set_shader_parameter(&"drying", Vector2.ZERO if dry else null)


func _measure(screen: RID) -> Dictionary:
	for i in WARMUP:
		await get_tree().process_frame
	var gpu: Array[float] = []
	var frames: Array[float] = []
	var last := Time.get_ticks_usec()
	for i in FRAMES:
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		frames.append((now - last) / 1000.0)
		last = now
		gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(screen))
	gpu.sort()
	frames.sort()
	return {
		"gpu_ms": snappedf(gpu[FRAMES / 2], 0.01),
		"worst_ms": snappedf(frames[int(FRAMES * 0.99) - 1], 0.01),
		"video_mb": snappedf(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / MB, 0.1),
	}
