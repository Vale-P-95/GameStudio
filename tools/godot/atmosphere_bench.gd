## Frame time of sky, water, mist and light shafts (D-053) on the real GPU.
##
## Usage (windowed, Forward+, vsync off):
##   godot --path . --rendering-method forward_plus --resolution 1920x1080 \
##     --disable-vsync res://tools/godot/atmosphere_bench.tscn -- <out.json>
## For every view it measures the GPU time over 240 frames with the atmosphere on, then with
## it off (procedural sky, plain water, no mist, shafts or probe), and writes the averages.
extends Node

const FRAMES := 240
const WARMUP := 60
const LEVELS := {
	"stillmere": "res://src/levels/stillmere/stillmere_world.tscn",
	"cedar_deep": "res://src/levels/cedar_deep/cedar_deep_world.tscn",
}
const VIEWS := {
	"stillmere":
	{
		"lake_village": [Vector3(-110, 1.8, 20), Vector3(-200, 4, 80), "dawn_fog"],
		"lake_sky": [Vector3(60, 2.3, -40), Vector3(200, 30, -140), "morning_lift"],
		"ford_sunset": [Vector3(-20, 4.3, 392), Vector3(20, 0, 350), "sunset_ford"],
	},
	"cedar_deep":
	{
		"forest_rays": [Vector3(-45, 0, 405), Vector3(-30, 8, 360), "cedar_morning"],
		"forest_noon": [Vector3(-95, 0, 335), Vector3(-130, 10, 290), "cedar_noon"],
	},
}

var _results: Dictionary = {}


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out_path := args[0] if args.size() > 0 else "user://atmosphere_bench.json"
	var viewport_rid := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(viewport_rid, true)
	_results["gpu"] = RenderingServer.get_video_adapter_name()
	_results["resolution"] = str(get_viewport().get_visible_rect().size)
	for level: String in LEVELS:
		var camera := Camera3D.new()
		camera.far = 4000.0
		add_child(camera)
		camera.current = true
		var world: StillmereWorld = load(LEVELS[level]).instantiate()
		world.with_player = false
		world.show_poi_labels = false
		add_child(world)
		await get_tree().process_frame
		for node in get_tree().root.find_children("*", "PresetScreen", true, false):
			node.queue_free()
		# The preset screen pauses the tree; the nodes of the land must run while measuring.
		get_tree().paused = false
		var views: Dictionary = VIEWS[level]
		for view_name: String in views:
			var view: Array = views[view_name]
			world.apply_preset(view[2])
			var pos: Vector3 = view[0]
			pos.y += maxf(world.height_at(pos.x, pos.z), world.layout.water_level()) + 1.7
			camera.global_position = pos
			camera.look_at(view[1], Vector3.UP)
			var on := await _measure(viewport_rid)
			var saved := _atmosphere_off(world)
			var off := await _measure(viewport_rid)
			_atmosphere_on(world, saved)
			_results["%s/%s" % [level, view_name]] = {
				"gpu_ms_on": on, "gpu_ms_off": off, "cost_ms": snappedf(on - off, 0.01)
			}
			print(view_name, " on ", on, " off ", off)
		world.queue_free()
		camera.queue_free()
		await get_tree().process_frame
	var file := FileAccess.open(out_path, FileAccess.WRITE)
	file.store_string(JSON.stringify(_results, "  "))
	file.close()
	print("written ", out_path)
	get_tree().quit()


func _measure(viewport_rid: RID) -> float:
	for i in WARMUP:
		await get_tree().process_frame
	var total := 0.0
	for i in FRAMES:
		await get_tree().process_frame
		total += RenderingServer.viewport_get_measured_render_time_gpu(viewport_rid)
	return snappedf(total / FRAMES, 0.01)


## Swaps the D-053 pieces for the old ones and returns what it needs to put them back.
func _atmosphere_off(world: StillmereWorld) -> Dictionary:
	var saved := {"sky": world.environment.sky.sky_material, "water": {}, "hidden": []}
	var plain_sky := ProceduralSkyMaterial.new()
	world.environment.sky.sky_material = plain_sky
	for node in world.find_children("*", "", true, false):
		if node.name in ["Mist", "LightShafts", "WaterReflection"] and node.visible:
			node.visible = false
			saved["hidden"].append(node)
		elif node is MeshInstance3D and node.material_override is ShaderMaterial:
			var mat := node.material_override as ShaderMaterial
			if mat.shader == StorybookAtmosphere.WATER_SHADER:
				saved["water"][node] = mat
				var plain := StandardMaterial3D.new()
				plain.albedo_color = Color(0.16, 0.3, 0.38, 0.62)
				plain.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
				node.material_override = plain
	return saved


func _atmosphere_on(world: StillmereWorld, saved: Dictionary) -> void:
	world.environment.sky.sky_material = saved["sky"]
	for node: Node3D in saved["hidden"]:
		node.visible = true
	for node: MeshInstance3D in saved["water"]:
		node.material_override = saved["water"][node]
