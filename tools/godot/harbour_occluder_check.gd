## Looks for what occlusion culling hides by mistake on the whole map of The Narrows: along every
## route, turned every way, the same view with and without it must be the same picture.
##
##   godot --path . --resolution 480x270 res://tools/godot/harbour_occluder_check.tscn -- <what>
##
## where <what> is nothing, `part of` (as 0 3) or `at x y z`.
##
## Two numbers split the routes among several runs. `at` looks closely around one place.
## Every model is painted flat in its own colour: it runs without a graphics card, and a model that
## vanishes shows even in the shade. A shape found too full goes in HarbourOccluders.LOOSE: what
## stands over 1 m in front of all that is seen is written beside each shape ("SHAPE").
extends Node3D

const ZONE := preload("res://src/levels/narrows_porto/zone/narrows_zone.tscn")
const Walk := preload("res://tools/godot/harbour_walk.gd")
const STEP := 5.0
const EYES := 2.0
const BEHIND := 3.0
const TURNS: Array[int] = [0, 60, 120, 180, 240, 300]
const SHOWN := 1
const SHAPES := 2
const FAR := 250.0
const FLAT := """shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, shadows_disabled, ambient_light_disabled;
uniform float id = 0.0;
uniform bool depth = false;
vec3 linear(vec3 c) {
	return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(vec3(0.04045), c));
}
void fragment() {
	float d = clamp(-VERTEX.z, 0.0, 250.0) / 250.0 * 65025.0;
	float high = floor(d / 255.0);
	vec3 p = NODE_POSITION_WORLD;
	vec3 own = fract(sin(vec3(dot(p, vec3(12.9, 78.2, 37.7)), dot(p, vec3(39.3, 11.1, 83.1)),
			dot(p, vec3(73.1, 52.2, 9.1)))) * 437.5);
	ALBEDO = depth ? linear(vec3(high, floor(d - high * 255.0), id) / 255.0) : own;
}
"""

var _eye := Camera3D.new()
var _paint := ShaderMaterial.new()
var _names: Array[String] = ["-"]
var _paints: Array[ShaderMaterial] = []


func _ready() -> void:
	RenderingServer.render_loop_enabled = false
	_paint.shader = Shader.new()
	_paint.shader.code = FLAT
	_paints.append(_paint)
	var level: NarrowsZone = ZONE.instantiate()
	level.with_player = false
	add_child(level)
	await get_tree().process_frame
	var args := OS.get_cmdline_user_args()
	var eyes := _places(level, args)
	_copy(level)
	level.queue_free()
	await get_tree().process_frame
	var screen := get_viewport()
	screen.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR
	screen.scaling_3d_scale = 1.0
	screen.use_taa = false
	screen.use_debanding = false
	# Coarse models: the processor draws them, and what vanishes vanishes whole.
	screen.mesh_lod_threshold = 24.0
	RenderingServer.set_default_clear_color(Color.BLACK)
	for over: Node in get_tree().root.find_children("*", "CanvasItem", true, false):
		(over as CanvasItem).visible = false
	_eye.far = 4000.0
	add_child(_eye)
	_eye.make_current()
	get_tree().paused = true
	process_mode = Node.PROCESS_MODE_ALWAYS
	RenderingServer.render_loop_enabled = true
	await _look(eyes)
	get_tree().quit()


func _places(level: NarrowsZone, args: PackedStringArray) -> Array[Transform3D]:
	var eyes: Array[Transform3D] = []
	if args.size() == 4 and args[0] == "at":
		var middle := Vector3(float(args[1]), float(args[2]), float(args[3]))
		for turn in range(0, 360, 12):
			for behind: float in [0.0, 2.0, 3.5]:
				for high: float in [1.6, 2.4]:
					eyes.append(_eye_at(middle + Vector3.UP * high, turn, behind))
		return eyes
	var part := int(args[0]) if args.size() > 1 else 0
	var of := int(args[1]) if args.size() > 1 else 1
	var count := 0
	for title: String in level.data["percorsi"]:
		for place in Walk.places_along(level.data["percorsi"][title], STEP):
			count += 1
			if count % of != part:
				continue
			for turn in TURNS:
				eyes.append(_eye_at(Vector3(place.x, place.y + EYES, place.z), turn, BEHIND))
	return eyes


func _eye_at(at: Vector3, turn: float, behind: float) -> Transform3D:
	var way := Basis.from_euler(Vector3(deg_to_rad(-8.0), deg_to_rad(turn), 0.0))
	return Transform3D(way, at + Basis(Vector3.UP, deg_to_rad(turn)).z * behind)


## The models seen, and the occluders both as such and as models of their own layer.
func _copy(level: Node) -> void:
	for seen: MeshInstance3D in level.find_children("*", "MeshInstance3D", true, false):
		var shadow_only := (
			seen.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		)
		# What covers the whole screen, as the shadows of the clouds, is no model.
		if seen.mesh == null or shadow_only or seen.extra_cull_margin > 1000.0:
			continue
		if not seen.is_visible_in_tree() or seen.name == &"CloudShadows":
			continue
		var model := _model(seen.mesh, _paint, SHOWN, seen.global_transform)
		for what: StringName in [
			&"visibility_range_begin", &"visibility_range_end", &"lod_bias", &"extra_cull_margin"
		]:
			model.set(what, seen.get(what))
	for hiding: OccluderInstance3D in level.find_children("*", "OccluderInstance3D", true, false):
		var shape := hiding.occluder as ArrayOccluder3D
		var occluder := OccluderInstance3D.new()
		occluder.occluder = shape
		add_child(occluder)
		occluder.global_transform = hiding.global_transform
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = shape.vertices
		arrays[Mesh.ARRAY_INDEX] = shape.indices
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var paint := _paint.duplicate() as ShaderMaterial
		paint.set_shader_parameter(&"id", float(_names.size()))
		_paints.append(paint)
		_names.append(str(hiding.name))
		_model(mesh, paint, SHAPES, hiding.global_transform)


func _model(mesh: Mesh, paint: Material, layer: int, at: Transform3D) -> MeshInstance3D:
	var model := MeshInstance3D.new()
	model.mesh = mesh
	model.material_override = paint
	model.layers = layer
	model.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(model)
	model.global_transform = at
	return model


func _look(eyes: Array[Transform3D]) -> void:
	var drawn := [0, 0]
	var wrong := 0
	var covered := {}
	var too_full := {}
	# The first pictures of a run are not settled yet.
	for turn in 5:
		_eye.global_transform = eyes[0]
		await _picture(SHOWN, turn % 2 == 1, false)
	for eye in eyes:
		_eye.global_transform = eye
		var open := await _picture(SHOWN, false, false)
		drawn[0] += get_viewport().get_render_info(
			Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_OBJECTS_IN_FRAME
		)
		var hidden := await _picture(SHOWN, true, false)
		drawn[1] += get_viewport().get_render_info(
			Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_OBJECTS_IN_FRAME
		)
		if open != hidden:
			wrong += 1
			var turn := roundi(rad_to_deg(eye.basis.get_euler().y))
			print("WRONG|%d points|%s|%d" % [_unlike(open, hidden), eye.origin, turn])
		_weigh(
			await _picture(SHOWN, false, true),
			await _picture(SHAPES, false, true),
			covered,
			too_full
		)
	for id: int in covered:
		var share: float = 100.0 * too_full.get(id, 0) / covered[id]
		print("SHAPE|%5.1f%%|%d|%s" % [share, covered[id], _names[id]])
	var each := maxi(eyes.size(), 1)
	print("END|%d views|%d wrong|%d -> %d models" % [each, wrong, drawn[0] / each, drawn[1] / each])


func _picture(layer: int, hiding: bool, depth: bool) -> PackedByteArray:
	_eye.cull_mask = layer
	get_viewport().use_occlusion_culling = hiding
	for paint in _paints:
		paint.set_shader_parameter(&"depth", depth)
	for frame in 2:
		await RenderingServer.frame_post_draw
	var image := get_viewport().get_texture().get_image()
	image.convert(Image.FORMAT_RGB8)
	return image.get_data()


func _unlike(one: PackedByteArray, other: PackedByteArray) -> int:
	var count := 0
	for i in range(0, one.size(), 3):
		if one.slice(i, i + 3) != other.slice(i, i + 3):
			count += 1
	return count


## Counts, for each shape, its points and those with nothing seen close behind them.
func _weigh(
	seen: PackedByteArray, shapes: PackedByteArray, covered: Dictionary, too_full: Dictionary
) -> void:
	# One point in seven is enough.
	for i in range(0, shapes.size() - 2, 21):
		var id := shapes[i + 2]
		if id == 0 or id >= _names.size():
			continue
		covered[id] = covered.get(id, 0) + 1
		var shape_far := _metres(shapes, i)
		var seen_far := _metres(seen, i)
		if seen_far == 0.0 or seen_far - shape_far > 1.0 + shape_far * 0.02:
			too_full[id] = too_full.get(id, 0) + 1


func _metres(picture: PackedByteArray, i: int) -> float:
	return (picture[i] * 255 + picture[i + 1]) / 65025.0 * FAR
