## What each part of a view of the Eight Vales costs on the real GPU.
##
## Usage (Forward+, a GPU, vsync off):
##   godot --path . --rendering-method forward_plus --resolution 1920x1080 --disable-vsync \
##     res://tools/godot/eight_vales_bench.tscn -- <out.json> [views]
## For every view it measures the frame as in the game, then switches off one part at a time and
## writes how many milliseconds the frame gets shorter.
extends Node

const WORLD := preload("res://src/levels/eight_vales/eight_vales_world.tscn")
## Camera (height above the ground), target and field of view, as in eight_vales_shots.
const VIEWS: Dictionary[String, Array] = {
	"gola": [Vector3(4.0, 3.6, 151.0), Vector3(0.5, 53.0, 112.0), 58.0],
	"gola_scale": [Vector3(13.5, 1.8, 139.0), Vector3(-1.0, 53.0, 116.0), 78.0],
	"piazza": [Vector3(8.0, 1.8, 0.0), Vector3(4.0, 82.0, -22.0), 78.0],
}
const HOUR := 10.5
const WARMUP := 20
const FRAMES := 90
## Parts lighter than this (ms) are left out of the report.
const REPORT_FROM := 0.08
const ENVIRONMENT_PARTS: Array[StringName] = [
	&"glow_enabled",
	&"ssao_enabled",
	&"ssil_enabled",
	&"ssr_enabled",
	&"sdfgi_enabled",
	&"fog_enabled",
	&"volumetric_fog_enabled",
	&"adjustment_enabled",
]

var _screen: RID
var _cell := RegEx.create_from_string("_-?[0-9]+_-?[0-9]+.*$")


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out_path := args[0] if args.size() > 0 else "user://eight_vales_bench.json"
	var wanted := args[1].split(",") if args.size() > 1 else PackedStringArray(VIEWS.keys())
	_screen = get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(_screen, true)
	var camera := Camera3D.new()
	camera.far = 4000.0
	add_child(camera)
	camera.current = true
	var world: EightValesWorld = WORLD.instantiate()
	world.with_player = false
	world.show_poi_labels = false
	add_child(world)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	await _set_morning(world)
	var report := {"gpu": RenderingServer.get_video_adapter_name()}
	report["resolution"] = str(get_viewport().get_visible_rect().size)
	for view_name in wanted:
		var view: Array = VIEWS[view_name]
		var spot: Vector3 = view[0]
		spot.y += world.height_at(spot.x, spot.z)
		camera.fov = view[2]
		camera.global_position = spot
		camera.look_at(view[1], Vector3.UP)
		for i in 180:
			await get_tree().process_frame
		report[view_name] = await _weigh(world)
		print(view_name, " ", JSON.stringify(report[view_name]))
	var file := FileAccess.open(out_path, FileAccess.WRITE)
	file.store_string(JSON.stringify(report, "  ", false))
	file.close()
	get_tree().quit()


## The hour of the gorge pictures, held still.
func _set_morning(world: EightValesWorld) -> void:
	var cycle := world.get_node("DayNightCycle") as DayNightCycle
	world.apply_preset("vale_noon")
	cycle.day_minutes = 0.0
	for i in 2:  # the cycle sees the preset and jumps to its hour: set ours after that
		await get_tree().process_frame
	cycle.time_of_day = HOUR
	cycle.apply()
	cycle.holding = true


func _weigh(world: EightValesWorld) -> Dictionary:
	var whole := await _measure()
	var costs: Dictionary[String, float] = {}
	for part in ENVIRONMENT_PARTS:
		if world.environment.get(part):
			world.environment.set(part, false)
			costs["env " + part] = whole - await _measure()
			world.environment.set(part, true)
	for light: Light3D in world.find_children("*", "DirectionalLight3D", true, false):
		if light.visible and light.shadow_enabled:
			light.shadow_enabled = false
			costs["shadows " + light.name] = whole - await _measure()
			light.shadow_enabled = true
	var groups := _groups(world)
	for group: String in groups:
		var nodes: Array = groups[group]
		for node: Node3D in nodes:
			node.visible = false
		costs[group] = whole - await _measure()
		for node: Node3D in nodes:
			node.visible = true
	var waters := _set_reflection(world, 0.0)
	costs["water reflections"] = whole - await _measure()
	for water in waters:
		water.set_shader_parameter("reflection_strength", waters[water])
	var size := get_viewport().scaling_3d_scale
	get_viewport().scaling_3d_scale = size * 0.5
	costs["half the pixels per side"] = whole - await _measure()
	get_viewport().scaling_3d_scale = size
	# The frame again at the end: how far the clock of the card moved meanwhile.
	var result := {"whole": whole, "whole_again": await _measure()}
	var names := costs.keys()
	names.sort_custom(func(a: String, b: String) -> bool: return costs[a] > costs[b])
	for part: String in names:
		if absf(costs[part]) >= REPORT_FROM:
			result[part] = snappedf(costs[part], 0.01)
	return result


## Sets how much the waters mirror and gives back what each of them had.
func _set_reflection(world: Node3D, strength: float) -> Dictionary[ShaderMaterial, Variant]:
	var before: Dictionary[ShaderMaterial, Variant] = {}
	for part: GeometryInstance3D in world.find_children("*", "GeometryInstance3D", true, false):
		var look := part.material_override as ShaderMaterial
		if look != null and look.shader == StorybookAtmosphere.WATER_SHADER:
			before[look] = look.get_shader_parameter("reflection_strength")
			look.set_shader_parameter("reflection_strength", strength)
	return before


## Visible nodes to switch off together: the children of the world, and their children by name.
func _groups(world: Node3D) -> Dictionary[String, Array]:
	var groups: Dictionary[String, Array] = {}
	for child in world.get_children():
		if not child is Node3D or not child.visible or child is Light3D:
			continue
		groups[String(child.name).rstrip("0123456789")] = (
			groups.get(String(child.name).rstrip("0123456789"), []) + [child]
		)
		for part in child.get_children():
			if part is VisualInstance3D and part.visible:
				var key := "%s/%s" % [child.name, _kind(part)]
				groups[key] = groups.get(key, []) + [part]
	return groups


## The name of a part without its cell: `mountain_bamboo_b_-2_9_LOD` is `mountain_bamboo_b`.
func _kind(part: Node) -> String:
	var kind := _cell.sub(String(part.name).trim_prefix("@").get_slice("_far_", 0), "")
	kind = kind.rstrip("0123456789_-@")
	return kind if not kind.is_empty() else part.get_class()


func _measure() -> float:
	for i in WARMUP:
		await get_tree().process_frame
	var total := 0.0
	for i in FRAMES:
		await get_tree().process_frame
		total += RenderingServer.viewport_get_measured_render_time_gpu(_screen)
	return snappedf(total / FRAMES, 0.01)
