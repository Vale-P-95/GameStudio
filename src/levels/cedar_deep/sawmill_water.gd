## The moving water of the sawmill on the Cedar Run: the strip that runs down the flume and spills
## on the wheel, and the white step of the stream just below it.
class_name SawmillWater
extends Node3D

## Half the width of the water in the flume (m), its length, and its height at the mouth and the
## top.
const HALF := 0.43
const LENGTH := 8.0
const MOUTH := 3.26
const TOP := 3.76
## How far the spill is thrown past the mouth and how far it drops onto the wheel (m).
const THROW := 0.66
const DROP := 1.55
const CHANNEL_ROWS := 10
const FALL_ROWS := 10
const COLUMNS := 5
const SPEED := 1.9
const VISIBLE_TO := 220.0


## `data` is the "sawmill_water" entry of the layout: "flume" [x, y, z] of the flume piece and
## "cascades": each
## [x, y of the water above, z, yaw in degrees, width, drop].
func setup(data: Dictionary) -> void:
	var flume: Array = data["flume"]
	var strip := MeshInstance3D.new()
	strip.name = "FlumeWater"
	strip.mesh = _flume()
	strip.position = Vector3(flume[0], flume[1], flume[2])
	var water := ShaderMaterial.new()
	water.shader = Waterfall.SHEET
	water.set_shader_parameter("flow_noise", Waterfall.NOISE)
	water.set_shader_parameter("width", HALF * 2.0)
	water.set_shader_parameter("speed", SPEED)
	strip.material_override = water
	strip.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	strip.visibility_range_end = VISIBLE_TO
	add_child(strip)
	# Two uneven tongues with a stone between them, rather than one straight sheet.
	for cascade: Array in data["cascades"]:
		var fall := Waterfall.new()
		fall.name = "Cascade%d" % get_child_count()
		fall.position = Vector3(cascade[0], cascade[1], cascade[2])
		fall.rotation_degrees.y = float(cascade[3])
		# No spray: on a step this low it hides the stones in a fog.
		fall.setup(float(cascade[4]), float(cascade[5]), 0.0, false)
		add_child(fall)


## The channel runs toward -X and then arcs down. UV.y counts metres along it; COLOR.r says how far
## the water has fallen, as the shader of the waterfalls reads it.
func _flume() -> ArrayMesh:
	var spine: Array[Vector3] = []  # x, y, share of the fall
	for row in CHANNEL_ROWS + 1:
		var x := LENGTH * (1.0 - float(row) / CHANNEL_ROWS)
		spine.append(Vector3(x, lerpf(MOUTH, TOP, x / LENGTH), 0.28))
	for row in range(1, FALL_ROWS + 1):
		var u := float(row) / FALL_ROWS
		spine.append(Vector3(-THROW * u, MOUTH - DROP * u * u - 0.06 * u, 0.3 + 0.6 * u))
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var along := 0.0
	for row in spine.size():
		var spot := spine[row]
		if row > 0:
			along += Vector2(spot.x, spot.y).distance_to(
				Vector2(spine[row - 1].x, spine[row - 1].y)
			)
		for column in COLUMNS + 1:
			var across := float(column) / COLUMNS
			tool.set_color(Color(spot.z, 0.0, 0.0))
			tool.set_uv(Vector2(across, along))
			tool.add_vertex(Vector3(spot.x, spot.y, (across - 0.5) * HALF * 2.0))
	var side := COLUMNS + 1
	for row in spine.size() - 1:
		for column in COLUMNS:
			var a := row * side + column
			for index: int in [a, a + side, a + 1, a + 1, a + side, a + side + 1]:
				tool.add_index(index)
	tool.generate_normals()
	return tool.commit()
