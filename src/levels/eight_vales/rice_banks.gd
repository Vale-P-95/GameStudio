## Curved banks of the rice terraces: a low kerb of earth on the downhill lip of every field and
## the face that drops to the field below. The ground under them has one point per metre, too few
## for a sharp step; this is only the look, the hero walks on the ground.
class_name RiceBanks
extends MeshInstance3D

const EARTH := preload("res://assets/art/environments/terrain/terrain_dirt_albedo.png")
const EARTH_NORMAL := preload("res://assets/art/environments/terrain/terrain_dirt_normal.png")
const TINT := Color(0.92, 0.92, 0.74)
const VISIBLE_TO := 260.0
## Distance between two cross sections (m).
const STEP := 0.4
## Cross section from the field to the foot: metres downhill from the lip, metres over the field.
## The last point goes down to the ground instead.
const PROFILE: Array[Vector2] = [
	Vector2(-0.45, -0.12),
	Vector2(-0.32, 0.20),
	Vector2(-0.05, 0.30),
	Vector2(0.26, 0.26),
	Vector2(0.40, 0.08),
	Vector2(0.78, 0.0),
]
## How deep the foot of the face goes in the ground, and how far inside the lip the field is read.
const FOOT := 0.12
const FIELD_AT := 1.0
## The kerb is never ruler straight (m).
const WOBBLE := 0.07


## `lips` are lists of [x, z] pairs with the valley on their right; `height_at` gives the
## ground at x, z.
func setup(lips: Array, height_at: Callable) -> void:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var base := 0
	for lip: Array in lips:
		base = _add_bank(tool, lip, height_at, base)
	tool.generate_normals()
	tool.generate_tangents()
	mesh = tool.commit()
	var material := StandardMaterial3D.new()
	material.albedo_texture = EARTH
	material.albedo_color = TINT
	material.normal_enabled = true
	material.normal_texture = EARTH_NORMAL
	material.roughness = 0.95
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	material_override = material
	visibility_range_end = VISIBLE_TO


## Adds one bank and returns the number of vertices so far.
func _add_bank(tool: SurfaceTool, lip: Array, height_at: Callable, base: int) -> int:
	var curve := Curve2D.new()
	for i in lip.size():
		var from := _spot(lip[maxi(i - 1, 0)])
		var to := _spot(lip[mini(i + 1, lip.size() - 1)])
		curve.add_point(_spot(lip[i]), (from - to) / 6.0, (to - from) / 6.0)
	var length := curve.get_baked_length()
	var sections := maxi(int(length / STEP), 1)
	for i in sections + 1:
		var along := length * i / sections
		var at := curve.sample_baked(along)
		var ahead := curve.sample_baked(along + 0.2) - curve.sample_baked(along - 0.2)
		# The valley is on the right of the line.
		var down := Vector2(-ahead.y, ahead.x).normalized()
		var field: float = height_at.call(at.x - down.x * FIELD_AT, at.y - down.y * FIELD_AT)
		# The ends sink in the ground.
		var rise := smoothstep(0.0, 1.2, minf(along, length - along))
		var wave := WOBBLE * (sin(along * 1.9) + sin(along * 0.83 + 1.0))
		var across := 0.0
		for j in PROFILE.size():
			var spot := at + down * (PROFILE[j].x + wave)
			var level := field + PROFILE[j].y + wave * 0.5
			if j == PROFILE.size() - 1:
				level = float(height_at.call(spot.x, spot.y)) - FOOT
			elif j > 0:
				across += PROFILE[j].distance_to(PROFILE[j - 1])
			level = lerpf(float(height_at.call(spot.x, spot.y)) - FOOT, level, rise)
			tool.set_uv(Vector2(along, across + (0.7 if j == PROFILE.size() - 1 else 0.0)) * 0.6)
			tool.add_vertex(Vector3(spot.x, level, spot.y))
	for i in sections:
		for j in PROFILE.size() - 1:
			var here := base + i * PROFILE.size() + j
			var next := here + PROFILE.size()
			for corner: int in [here, next, here + 1, here + 1, next, next + 1]:
				tool.add_index(corner)
	return base + (sections + 1) * PROFILE.size()


func _spot(pair: Array) -> Vector2:
	return Vector2(float(pair[0]), float(pair[1]))
