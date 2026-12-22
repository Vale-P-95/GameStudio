## A narrow brook: a ribbon of running water laid in the groove that the terrain has for it.
## It follows the ground, so it turns into a small fall where the ground drops.
class_name Brook
extends MeshInstance3D

const WATER := preload("res://assets/art/shaders/storybook_brook.gdshader")
## Distance between two cross sections (m).
const STEP := 0.4
## The water over the bottom of the groove (m).
const DEPTH := 0.22
## Slope (metres down per metre) that is a full waterfall.
const FALL_SLOPE := 1.2
const VISIBLE_TO := 260.0


## `points` are x, z pairs from the spring down; `height_at` gives the ground at x, z.
func setup(points: Array, width: float, height_at: Callable) -> void:
	var curve := Curve2D.new()
	for i in points.size():
		var from := _spot(points[maxi(i - 1, 0)])
		var to := _spot(points[mini(i + 1, points.size() - 1)])
		var handle := (to - from) / 6.0
		curve.add_point(_spot(points[i]), -handle, handle)
	var start := curve.sample_baked(0.0)
	position = Vector3(start.x, height_at.call(start.x, start.y), start.y)
	mesh = _build(curve, width, height_at)
	var material := ShaderMaterial.new()
	material.shader = WATER
	material_override = material
	visibility_range_end = VISIBLE_TO
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _spot(pair: Array) -> Vector2:
	return Vector2(float(pair[0]), float(pair[1]))


func _build(curve: Curve2D, width: float, height_at: Callable) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rows := int(curve.get_baked_length() / STEP)
	var level := INF
	for i in rows + 1:
		var along := i * STEP
		var at := curve.sample_baked(along)
		var ahead := curve.sample_baked(along + 0.1) - curve.sample_baked(along - 0.1)
		var across := ahead.normalized().orthogonal() * width * 0.5
		var bed: float = height_at.call(at.x, at.y)
		var before := level
		level = minf(level, bed + DEPTH)  # water never climbs
		var fall := clampf((before - level) / STEP / FALL_SLOPE, 0.0, 1.0) if i > 0 else 0.0
		for side: float in [-1.0, 1.0]:
			var edge := at + across * side
			tool.set_color(Color(fall, 0.0, 0.0))
			tool.set_uv(Vector2(0.5 + 0.5 * side, along))
			tool.add_vertex(Vector3(edge.x, level, edge.y) - position)
		if i > 0:
			var last := i * 2
			for corner: int in [last - 2, last - 1, last, last - 1, last + 1, last]:
				tool.add_index(corner)
	tool.generate_normals()
	return tool.commit()
