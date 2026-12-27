## Where the milliseconds of the graphics card go: every view of a land is drawn whole, then
## without one part at a time (ground, grass, dressing, houses, shadow, fog...). With the engine's
## `--gpu-profile` the time of every pass comes too. `tools/audit/gpu_cost_map.py` starts this
## scene, reads both and writes the table.
##
## Usage: godot --gpu-profile --path . --resolution 2560x1440 \
##   res://tools/godot/gpu_cost_map.tscn -- <land> <view,view...> [rounds] [kinds] \
##   [pictures folder]
## With `kinds` the parts are that many kinds of thing, the heaviest in each view (feather_grass_a,
## heath_shrubs...): to find which one costs more than in another version.
## With a folder, the variants that change the picture itself are saved there to be judged by eye.
## The views are those of `tools/godot/<land>_shots.gd`.
extends Node

const WARM_UP := 30
const MEASURED := 60
## A part with fewer things to draw than this is not worth a line of its own.
const FEWEST_DRAWN := 3
## Pictures to wait after a shader has changed: until its own version is ready the engine draws
## with a slower one.
const COMPILED := 300
const GRADUAL := "res://assets/art/shaders/gradual.gdshaderinc"
## Work of gradual.gdshaderinc taken away one piece at a time: [name, words, words instead].
const LIGHTER := [
	["senza allargare gli steli", "if (lines > 0.0) {", "if (false) {"],
	[
		"senza passaggio graduale",
		"if (inward == vec4(0.0) && span == vec2(0.0)) {",
		"if (true) {",
	],
]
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
const SEEN: Array[String] = ["tutto", "foglie con bordo netto", "bordi e colori separati"]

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
	if _is_software():
		var ground: Shader = _world.get("terrain").material.shader_override
		ground.code = ground.code.replace("_mipmap_anisotropic", "_mipmap")
	var kinds := int(args[3]) if args.size() > 3 else 0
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
		if kinds > 0:
			_find_kinds(camera, kinds)
		for round_index in rounds:
			await _measure(view_name, "tutto")
			for part in _parts:
				await _without(view_name, part)
			await _measure(view_name, "tutto")
			await _settings(view_name)
		if kinds > 0 and FileAccess.file_exists(GRADUAL):
			for lighter: Array in LIGHTER:
				await _lighten(view_name, lighter, rounds)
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


## The heaviest kinds of thing in sight of `eye`, by the name of their nodes without the number of
## the cell and of the level.
func _find_kinds(eye: Camera3D, most: int) -> void:
	_parts.clear()
	var number := RegEx.create_from_string("(_-?\\d+)*(_LOD\\d|_far)*(_-?\\d+)*$")
	var found: Dictionary[String, Array] = {}
	var weight: Dictionary[String, int] = {}
	for node: GeometryInstance3D in _world.find_children("*", "GeometryInstance3D", true, false):
		var named: Node = node
		while String(named.name).contains("@") or named.name == &"Shadow":
			named = named.get_parent()
		var kind := number.sub(String(named.name), "")
		found.get_or_add(kind, []).append(node)
		if _in_sight(node, eye):
			weight[kind] = weight.get(kind, 0) + _triangles(node)
	var kinds := weight.keys()
	kinds.sort_custom(func(a: String, b: String) -> bool: return weight[a] > weight[b])
	for kind: String in kinds.slice(0, most):
		_parts[kind] = found[kind]


func _in_sight(node: GeometryInstance3D, eye: Camera3D) -> bool:
	var box := node.global_transform * node.get_aabb()
	var away := box.get_center().distance_to(eye.global_position)
	var ends := node.visibility_range_end
	if not node.is_visible_in_tree() or away < node.visibility_range_begin:
		return false
	if ends > 0.0 and away > ends:
		return false
	for plane in eye.get_frustum():
		if range(8).all(func(i: int) -> bool: return plane.is_point_over(box.get_endpoint(i))):
			return false
	return true


## Triangles of the finest level, times the copies.
func _triangles(node: GeometryInstance3D) -> int:
	var many := (node as MultiMeshInstance3D).multimesh if node is MultiMeshInstance3D else null
	var mesh := many.mesh if many != null else node.get(&"mesh") as Mesh
	var count := 0
	if mesh is ArrayMesh:
		for i in mesh.get_surface_count():
			count += (mesh as ArrayMesh).surface_get_array_index_len(i) / 3
	return count * (many.instance_count if many != null else 1)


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
	# The same, woven back into a full picture: what the player would really get and pay.
	var split := SplitShading.new()
	add_child(split)
	var small := split.small.get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(small, true)
	_beside.append(small)
	await _measure(view_name, "bordi e colori separati")
	_beside.clear()
	split.queue_free()
	await get_tree().process_frame
	# What the light of the sky that knows what covers it would cost.
	for node: WorldEnvironment in _world.find_children("*", "WorldEnvironment", true, false):
		for slices: int in [2, 1]:
			SkyShade.apply(node, SkyShade.new(slices))
			await _measure(view_name, "con luce del cielo coperta, giri %d" % slices)
		SkyShade.apply(node, null)


## The picture with less work in the change of levels of the plants.
func _lighten(view_name: String, lighter: Array, rounds: int) -> void:
	var shared := (load(GRADUAL) as ShaderInclude).code
	var line := '#include "%s"' % GRADUAL
	var before: Dictionary[Shader, String] = {}
	for shader in _shaders_with(line):
		before[shader] = shader.code
	for shader in before:
		var light := shared.replace(lighter[1], lighter[2])
		shader.code = before[shader].replace(line, light)
	for i in COMPILED if not _is_software() else 2:
		await get_tree().process_frame
	for i in rounds:
		await _measure(view_name, lighter[0])
	for shader in before:
		shader.code = before[shader]
	for i in COMPILED if not _is_software() else 2:
		await get_tree().process_frame


func _shaders_with(line: String) -> Array[Shader]:
	var found: Array[Shader] = []
	for file in DirAccess.get_files_at("res://assets/art/shaders"):
		if file.ends_with(".gdshader"):
			var shader := load("res://assets/art/shaders/" + file) as Shader
			if shader != null and shader.code.contains(line):
				found.append(shader)
	return found


func _is_software() -> bool:
	return RenderingServer.get_video_adapter_name().contains("llvmpipe")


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
	var software := _is_software()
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
	print("COSTMAP|DONE|%.3f|%d|%d" % [total / frames, draws, triangles])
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
