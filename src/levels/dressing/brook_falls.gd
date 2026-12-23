## The leaps of a hill brook: where the ground drops, a torn sheet of white water flies from the
## lip over the ledges to the foot, with foam and spray under the tall ones. Without it the brook
## only lies on the steps of the rock, a flat ribbon.
class_name BrookFalls
extends RefCounted

## Metres down per metre that make a course leap, the shortest leap worth a sheet (m), and the
## flat stretch that two steps of one leap can have between them (m).
const STEEP := 0.6
const MIN_DROP := 1.2
const GAP := 1.7
## A leap this tall boils and raises spray at its foot.
const SPRAY_DROP := 3.0
const COLUMNS := 8
const STRANDS := 0.55
## The water over the rock it flies over, and how much it arches in the middle (m).
const LIFT := 0.3
const ARCH := 0.2


## The leaps of a water level sampled every `step` metres, as [first, last] indices.
static func leaps(levels: PackedFloat32Array, step: float) -> Array[Vector2i]:
	var found: Array[Vector2i] = []
	var first := -1
	var last := -1
	for i in range(1, levels.size()):
		if (levels[i - 1] - levels[i]) / step < STEEP:
			continue
		if first >= 0 and (i - 1 - last) * step > GAP:
			_keep(found, levels, Vector2i(first, last))
			first = -1
		if first < 0:
			first = i - 1
		last = i
	if first >= 0:
		_keep(found, levels, Vector2i(first, last))
	return found


## Hangs a sheet on `brook` for every leap of its course.
static func build(
	brook: Node3D, curve: Curve2D, width: float, height_at: Callable, levels: PackedFloat32Array
) -> void:
	var step := curve.get_baked_length() / maxf(levels.size() - 1, 1.0)
	var index := 0
	for leap: Vector2i in leaps(levels, step):
		var span := Vector2(leap.x, leap.y) * step
		var heights := Vector2(levels[leap.x], levels[leap.y])
		var part := MeshInstance3D.new()
		part.name = "Fall%d" % index
		part.mesh = _sheet(curve, span, heights, width, height_at, brook.position)
		var water := ShaderMaterial.new()
		water.shader = Waterfall.SHEET
		water.set_shader_parameter("flow_noise", Waterfall.NOISE)
		water.set_shader_parameter("width", width * 1.8)
		water.set_shader_parameter("speed", 2.4)
		part.material_override = water
		part.visibility_range_end = Brook.VISIBLE_TO
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		brook.add_child(part)
		if heights.x - heights.y >= SPRAY_DROP:
			var at := curve.sample_baked(span.y)
			var foot := Waterfall.new()
			foot.name = "Foot%d" % index
			foot.position = Vector3(at.x, heights.y, at.y) - brook.position
			brook.add_child(foot)
			foot.splash(width * 1.6, heights.x - heights.y)
		index += 1


static func _keep(found: Array[Vector2i], levels: PackedFloat32Array, leap: Vector2i) -> void:
	if levels[leap.x] - levels[leap.y] >= MIN_DROP:
		found.append(leap)


## A sheet from the lip to the foot: it falls faster than the slope and flies over the ledges.
static func _sheet(
	curve: Curve2D,
	span: Vector2,
	heights: Vector2,
	width: float,
	height_at: Callable,
	origin: Vector3
) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rows := maxi(ceili((span.y - span.x) / 0.35), 4)
	var run := 0.0
	var before := heights.x
	for i in rows + 1:
		var share := float(i) / rows
		var along := lerpf(span.x, span.y, share)
		var at := curve.sample_baked(along)
		var ahead := curve.sample_baked(along + 0.1) - curve.sample_baked(along - 0.1)
		# Ragged, never a ribbon of one width: it narrows and spreads as it goes.
		var ragged := 1.0 + 0.3 * sin(along * 2.6) * sin(along * 1.1 + 1.0)
		var across := ahead.normalized().orthogonal() * width * lerpf(0.8, 2.1, share) * ragged
		var flight := lerpf(heights.x, heights.y, pow(share, 1.25))
		run += Vector2((span.y - span.x) / rows, before - flight).length()
		before = flight
		for j in COLUMNS + 1:
			var side := float(j) / COLUMNS - 0.5
			var spot := at + across * side
			var rock: float = height_at.call(spot.x, spot.y)
			var y := maxf(flight, rock + LIFT) + ARCH * cos(side * PI)
			# Green: how much of the sheet is loose strands, with the rock showing between.
			tool.set_color(Color(share, STRANDS, 0.0))
			tool.set_uv(Vector2(side + 0.5, run))
			tool.add_vertex(Vector3(spot.x, y, spot.y) - origin)
	var line := COLUMNS + 1
	for i in rows:
		for j in COLUMNS:
			var a := i * line + j
			for corner: int in [a, a + 1, a + line, a + 1, a + line + 1, a + line]:
				tool.add_index(corner)
	tool.generate_normals()
	return tool.commit()
