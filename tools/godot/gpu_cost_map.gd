## Where the milliseconds of the graphics card go: every view of a land is drawn whole, then
## without one part at a time (ground, grass, dressing, houses, shadow, fog...). With the engine's
## `--gpu-profile` the time of every pass comes too. `tools/audit/gpu_cost_map.py` starts this
## scene, reads both and writes the table.
##
## Usage: godot --gpu-profile --path . --resolution 2560x1440 \
##   res://tools/godot/gpu_cost_map.tscn -- <land> <view,view...> [rounds] [only] [pictures folder]
## `only` is `all`, `rebuild` (just the ways to draw fewer points and put the picture together
## again) or `ground` (just the ground as it is, read whole from afar, and hidden).
## With a folder, the variants that change the picture itself are saved there to be judged by eye.
## The views are those of `tools/godot/<land>_shots.gd`.
extends Node

const WARM_UP := 30
const MEASURED := 60
## A part with fewer things to draw than this is not worth a line of its own.
const FEWEST_DRAWN := 3
## Points a side drawn by the ways that rebuild the picture.
const REBUILT_SHARES: Array[float] = [0.67, 0.5]
const MEGABYTE := 1048576.0
## The shaders of the leaves, and what to change in them to see what the crowns cost. A soft edge
## (alpha to coverage) sends leaves to the transparent pass; without it they are drawn as solids.
const LEAVES: Array[Shader] = [
	preload("res://assets/art/shaders/storybook_leaves.gdshader"),
	preload("res://assets/art/shaders/crown_leaves.gdshader"),
]
const LEAF_CHANGES: Dictionary[String, Dictionary] = {
	"senza foglie, ombre tenute":
	{"VERTEX *= far_shown(": "VERTEX *= (IN_SHADOW_PASS ? 1.0 : 0.0) * far_shown("},
	"foglie con bordo netto":
	{
		"cull_disabled, alpha_to_coverage": "cull_disabled",
		"ALPHA_ANTIALIASING_EDGE = 0.3;": "",
		"ALPHA_TEXTURE_COORDINATE = texel;": "",
	},
}

## Variants whose picture is worth looking at, and not only their time.
const SEEN: Array[String] = ["tutto", "foglie con bordo netto", "bordi e colori separati al 50%"]

var _pictures := ""
var _world: Node3D
var _parts: Dictionary[String, Array] = {}
## Pictures drawn besides the one on screen, whose time counts too.
var _beside: Array[RID] = []


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var land := args[0]
	var views := args[1].split(",")
	var rounds := int(args[2]) if args.size() > 2 else 2
	var only := args[3] if args.size() > 3 else "all"
	_pictures = args[4] if args.size() > 4 else ""
	var shots: Dictionary = load("res://tools/godot/%s_shots.gd" % land).get(&"VIEWS")
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	var camera := Camera3D.new()
	camera.far = 4000.0
	add_child(camera)
	camera.current = true
	_world = load("res://src/levels/%s/%s_world.tscn" % [land, land]).instantiate()
	_world.set("with_player", false)
	_world.set("show_poi_labels", false)
	add_child(_world)
	await get_tree().process_frame
	# The comfort preset screen opens on a first launch: it pauses the game and covers the view.
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	if RenderingServer.get_video_adapter_name().contains("llvmpipe"):
		var ground: Shader = _world.get("terrain").material.shader_override
		ground.code = ground.code.replace("_mipmap_anisotropic", "_mipmap")
	_find_parts()
	for view_name in views:
		var view: Array = shots[view_name]
		await _set_light(view[3])
		camera.fov = view[2]
		camera.global_position = _above(view[0])
		camera.look_at(_above(view[1]))
		for i in 4:
			await get_tree().process_frame
		for ring: GrassRing in _world.get("ground").grass:
			ring.finish()
		for round_index in rounds:
			await _measure(view_name, "tutto")
			if only == "rebuild":
				await _rebuilt(view_name)
				await _measure(view_name, "tutto")
				continue
			if only == "ground":
				await _ground_read_whole(view_name)
				await _without(view_name, "terreno")
				await _measure(view_name, "tutto")
				continue
			for part in _parts:
				await _without(view_name, part)
			await _measure(view_name, "tutto")
			await _settings(view_name)
	print("COSTMAP|END")
	get_tree().quit()


## The nodes of each part: the ones every land has, then what else the world holds that draws.
func _find_parts() -> void:
	var ground: LandGround = _world.get("ground")
	_parts["terreno"] = [_world.get("terrain")]
	_parts["erba"] = Array(ground.grass)
	_parts["decorazione"] = [_world.get("dressing")]
	_parts["particelle"] = _world.find_children("*", "GPUParticles3D", true, false)
	_parts["luci"] = (
		_world.find_children("*", "OmniLight3D", true, false)
		+ _world.find_children("*", "SpotLight3D", true, false)
	)
	var known: Array = _parts["terreno"] + _parts["erba"] + _parts["decorazione"]
	for child in _world.get_children():
		if child is not Node3D or child in known:
			continue
		var drawn := child.find_children("*", "GeometryInstance3D", true, false).size()
		if drawn >= FEWEST_DRAWN or child is GeometryInstance3D:
			# field_1, field_2... count as one part.
			var part := "nodo %s" % String(child.name).rstrip("0123456789_@")
			_parts.get_or_add(part, []).append(child)


func _without(view_name: String, part: String) -> void:
	var hidden: Array[Node3D] = []
	for node: Node3D in _parts[part]:
		if node != null and node.visible:
			node.hide()
			hidden.append(node)
	if not hidden.is_empty():
		await _measure(view_name, "senza " + part)
	for node in hidden:
		node.show()


## What the whole picture pays for: shadow, glow, fog, smooth edges, and half the pixels a side,
## which tells the work of the pixels from that of the shapes.
func _settings(view_name: String) -> void:
	var viewport := get_viewport()
	var environment: Environment = _world.get("environment")
	var sun: DirectionalLight3D = _world.get("sun")
	await _switched(view_name, "senza ombra del sole", sun, "shadow_enabled", false)
	await _switched(view_name, "senza bagliore", environment, "glow_enabled", false)
	await _switched(view_name, "senza nebbia", environment, "fog_enabled", false)
	await _switched(view_name, "senza volume", environment, "volumetric_fog_enabled", false)
	await _switched(view_name, "senza MSAA", viewport, "msaa_3d", Viewport.MSAA_DISABLED)
	await _leaves(view_name)
	await _switched(view_name, "meta pixel per lato", viewport, "scaling_3d_scale", 0.5)
	# What drawing edges and colours apart could give: as many edge points as pixels on the
	# screen, a quarter of the colours.
	var edges := viewport.msaa_3d
	viewport.msaa_3d = Viewport.MSAA_4X
	await _switched(view_name, "meta pixel per lato, bordi 4x", viewport, "scaling_3d_scale", 0.5)
	viewport.msaa_3d = edges
	await _ground_read_whole(view_name)
	await _rebuilt(view_name)
	# What the light of the sky that knows what covers it would cost.
	for node: WorldEnvironment in _world.find_children("*", "WorldEnvironment", true, false):
		for slices: int in [2, 1]:
			SkyShade.apply(node, SkyShade.new(slices))
			await _measure(view_name, "con luce del cielo coperta, giri %d" % slices)
		SkyShade.apply(node, null)
		# And what a small network that guesses it for the whole land would cost instead.
		var velatura := Velatura.new()
		Velatura.apply(node, velatura)
		await _measure(view_name, "con Velatura (rete)")
		velatura.with_network = false
		await _measure(view_name, "con Velatura (solo luce calcolata prima)")
		Velatura.apply(node, null)


## The ground as it was before it read fewer layers from afar.
func _ground_read_whole(view_name: String) -> void:
	var ground: Shader = _world.get("terrain").material.shader_override
	var code := ground.code
	var whole := code
	for far: float in [TerrainQuality.FAR_CORNER_REACH, TerrainQuality.FAR_LAYER_REACH]:
		whole = whole.replace(
			"mix(%.2f, %.2f, smoothstep(" % [TerrainQuality.LAYER_REACH, far],
			"mix(%.2f, %.2f, smoothstep(" % [TerrainQuality.LAYER_REACH, TerrainQuality.LAYER_REACH]
		)
	ground.code = whole
	await _measure(view_name, "terreno letto per intero da lontano")
	ground.code = code


## Fewer points drawn, and what puts the full picture together again: the whole price of each way.
func _rebuilt(view_name: String) -> void:
	var viewport := get_viewport()
	var edges := viewport.msaa_3d
	for share: float in REBUILT_SHARES:
		viewport.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR
		viewport.scaling_3d_scale = share
		await _measure(view_name, "FSR 1 al %d%%" % roundi(share * 100.0))
		# FSR 2 smooths the edges by itself: the ones of the graphics card would be paid twice.
		viewport.msaa_3d = Viewport.MSAA_DISABLED
		viewport.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR2
		await _measure(view_name, "FSR 2 al %d%%" % roundi(share * 100.0))
		viewport.msaa_3d = edges
	viewport.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR
	viewport.scaling_3d_scale = 1.0
	for share: float in [0.5, 0.67]:
		var split := SplitShading.new()
		split.share = share
		add_child(split)
		var small := split.small.get_viewport_rid()
		RenderingServer.viewport_set_measure_render_time(small, true)
		_beside.append(small)
		await _measure(view_name, "bordi e colori separati al %d%%" % roundi(share * 100.0))
		_beside.clear()
		split.queue_free()
		await get_tree().process_frame


func _leaves(view_name: String) -> void:
	var whole: Array[String] = []
	for shader in LEAVES:
		whole.append(shader.code)
	for label in LEAF_CHANGES:
		for index in LEAVES.size():
			var code := whole[index]
			var changes := LEAF_CHANGES[label]
			for old: String in changes:
				assert(old in code, "gpu_cost_map: «%s» is no longer in the leaf shaders" % old)
				code = code.replace(old, changes[old])
			LEAVES[index].code = code
		await _measure(view_name, label)
	for index in LEAVES.size():
		LEAVES[index].code = whole[index]


func _switched(view_name: String, label: String, on: Object, key: String, value: Variant) -> void:
	var before: Variant = on.get(key)
	if before == value:
		return
	on.set(key, value)
	await _measure(view_name, label)
	on.set(key, before)


func _measure(view_name: String, variant: String) -> void:
	var software := RenderingServer.get_video_adapter_name().contains("llvmpipe")
	var warm := 2 if software else WARM_UP
	var frames := 2 if software else MEASURED
	for i in warm:
		await get_tree().process_frame
	print("COSTMAP|BEGIN|%s|%s" % [view_name, variant])
	var viewport := get_viewport().get_viewport_rid()
	var total := 0.0
	for i in frames:
		await get_tree().process_frame
		total += RenderingServer.viewport_get_measured_render_time_gpu(viewport)
		for other in _beside:
			total += RenderingServer.viewport_get_measured_render_time_gpu(other)
	var draws := RenderingServer.get_rendering_info(
		RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME
	)
	var triangles := RenderingServer.get_rendering_info(
		RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME
	)
	var memory := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED)
	print("COSTMAP|DONE|%.3f|%d|%d|%d" % [total / frames, draws, triangles, memory / MEGABYTE])
	if _pictures != "" and variant in SEEN:
		var file := "%s/%s_%s.png" % [_pictures, view_name, variant.replace(" ", "_")]
		var error := get_viewport().get_texture().get_image().save_png(file)
		if error != OK:
			push_error("gpu_cost_map: %s not saved (%s)" % [file, error_string(error)])


func _set_light(light: String) -> void:
	if not light.is_valid_float():
		_world.call("apply_preset", light)
		return
	var cycle := _world.get_node("DayNightCycle") as DayNightCycle
	cycle.day_minutes = 0.0
	for i in 2:
		await get_tree().process_frame
	cycle.time_of_day = light.to_float()
	cycle.apply()
	cycle.holding = true


func _above(at: Vector3) -> Vector3:
	return Vector3(at.x, _world.call("height_at", at.x, at.z) + at.y, at.z)
