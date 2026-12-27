## A narrow brook: a ribbon of running water laid in the groove that the terrain has for it.
## It follows the ground, so it turns into a small fall where the ground drops.
class_name Brook
extends MeshInstance3D

const WATER := preload("res://assets/art/shaders/storybook_brook.gdshader")
## Flow maps baked in Blender (tools/blender/bake_flow_map.py), by river name.
const FLOW_MAP := "res://assets/art/textures/water/flow_%s.png"
## Distance between two cross sections (m).
const STEP := 0.4
## The same for a course narrower than NARROW, whose bends would show corners.
const STEP_NARROW := 0.12
## The water over the bottom of the groove (m).
const DEPTH := 0.22
## Slope (metres down per metre) that is a full waterfall.
const FALL_SLOPE := 1.2
const VISIBLE_TO := 260.0
## Vertices of a cross section, and how much the width swells and shrinks along the course.
const ACROSS := 5
const SWELL := 0.22
## Below this width (m) a course also opens into pools, this much wider.
const NARROW := 1.5
const POOL := 1.3
const COURSE_STEP := 0.4

## Middle of the water every COURSE_STEP metres, in x and z, and its width (m) there.
var course := PackedVector2Array()
var course_width := 0.0


## `points` are x, z pairs from the spring down; `height_at` gives the ground at x, z. `look`
## replaces uniforms of the water shader (water_color, light_color, foam_color, mirror, clearness).
## With `look.flow`, the name of a baked flow map, the river runs on the lake shader instead: its
## current, its foam and a real mirror; `look.uniforms` then sets any other value of that shader.
func setup(points: Array, width: float, height_at: Callable, look := {}) -> void:
	var curve := Curve2D.new()
	for i in points.size():
		var from := _spot(points[maxi(i - 1, 0)])
		var to := _spot(points[mini(i + 1, points.size() - 1)])
		var handle := (to - from) / 6.0
		curve.add_point(_spot(points[i]), -handle, handle)
	var start := curve.sample_baked(0.0)
	position = Vector3(start.x, height_at.call(start.x, start.y), start.y)
	mesh = _build(curve, width, height_at)
	course_width = width
	for i in int(curve.get_baked_length() / COURSE_STEP) + 1:
		course.append(curve.sample_baked(i * COURSE_STEP))
	if look.has("flow"):
		material_override = _flowing(look, width, curve.get_baked_length())
	else:
		var material := ShaderMaterial.new()
		material.shader = WATER
		for key: String in look:
			material.set_shader_parameter(key, look[key])
		material_override = material
	visibility_range_end = VISIBLE_TO
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _flowing(look: Dictionary, width: float, length: float) -> ShaderMaterial:
	var material := StorybookAtmosphere.make_water_material("river")
	var water: Color = look.get("water_color", Color(0.2, 0.39, 0.46))
	var light: Color = look.get("light_color", Color(0.46, 0.65, 0.7))
	material.set_shader_parameter("deep_color", water)
	material.set_shader_parameter("shallow_color", water.lerp(light, 0.6))
	material.set_shader_parameter("foam_color", look.get("foam_color", Color(0.93, 0.95, 0.9)))
	# A dim mirror does not earn its march over the screen: under the cedars the frame is full.
	var mirror := float(look.get("mirror", 1.0))
	if mirror > 0.3:
		material.set_shader_parameter("reflection_strength", mirror)
	else:
		StorybookAtmosphere.drop_mirror(material)
	material.set_shader_parameter("sky_shine", 0.5 * mirror)
	# A hand of water hides little: the wet stones of the bed are most of what one sees.
	var clearness := clampf(float(look.get("clearness", 0.6)), 0.0, 1.0)
	material.set_shader_parameter("alpha_shallow", lerpf(0.5, 0.05, clearness))
	material.set_shader_parameter("alpha_deep", lerpf(0.9, 0.55, clearness))
	material.set_shader_parameter("depth_fade", 0.9)
	# A narrow bed: the shore bands and the soft edge of a lake would cover it all.
	material.set_shader_parameter("foam_strength", 0.0)
	material.set_shader_parameter("shore_fade", 0.25)
	material.set_shader_parameter("flow_map", load(FLOW_MAP % look["flow"]))
	material.set_shader_parameter("flow_length", length)
	material.set_shader_parameter("flow_width", width)
	var extra: Dictionary = look.get("uniforms", {})
	for key: String in extra:
		material.set_shader_parameter(key, extra[key])
	return material


func _spot(pair: Array) -> Vector2:
	return Vector2(float(pair[0]), float(pair[1]))


func _build(curve: Curve2D, width: float, height_at: Callable) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var step := STEP_NARROW if width < NARROW else STEP
	var rows := int(curve.get_baked_length() / step)
	var level := INF
	# A fall is read over STEP metres however fine the rows are, or every dip would turn white.
	var behind := roundi(STEP / step)
	var levels := PackedFloat32Array()
	for i in rows + 1:
		var along := i * step
		var at := curve.sample_baked(along)
		var ahead := curve.sample_baked(along + 0.1) - curve.sample_baked(along - 0.1)
		var bed: float = height_at.call(at.x, at.y)
		level = minf(level, bed + DEPTH)  # water never climbs
		levels.append(level)
		var back_row := maxi(i - behind, 0)
		var run := maxi(i - back_row, 1) * step
		var fall := clampf((levels[back_row] - level) / run / FALL_SLOPE, 0.0, 1.0)
		var wide := width * (1.0 + SWELL * sin(along * 1.3) * cos(along * 0.47))
		if width < NARROW:
			# A hill brook pools where it rests and pinches where it drops, or it is a pipe.
			var pool := maxf(sin(along * 0.55) * sin(along * 0.21 + 1.0), 0.0)
			wide *= (1.0 + POOL * pool) * lerpf(1.15, 0.55, fall)
		var across := ahead.normalized().orthogonal() * wide * 0.5
		for j in ACROSS:
			var side := 2.0 * j / (ACROSS - 1) - 1.0
			var spot := at + across * side
			tool.set_color(Color(fall, 0.0, 0.0))
			tool.set_uv(Vector2(0.5 + 0.5 * side, along))
			tool.add_vertex(Vector3(spot.x, level, spot.y) - position)
		if i == 0:
			continue
		for j in ACROSS - 1:
			var here := i * ACROSS + j
			var back := here - ACROSS
			for corner: int in [back, back + 1, here, back + 1, here + 1, here]:
				tool.add_index(corner)
	tool.generate_normals()
	# The lake shader bends its ripples along the tangents.
	tool.generate_tangents()
	return tool.commit()
