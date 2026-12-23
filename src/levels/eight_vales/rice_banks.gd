## Curved banks of the rice terraces: a low kerb of earth on the downhill lip of every field and
## the face that drops to the field below. The ground under them has one point per metre, too few
## for a sharp step; this is only the look, the hero walks on the ground.
class_name RiceBanks
extends MeshInstance3D

const STONE := preload("res://assets/art/environments/terrain/terrain_cobble_albedo.png")
const STONE_NORMAL := preload("res://assets/art/environments/terrain/terrain_cobble_normal.png")
const EARTH := preload("res://assets/art/environments/terrain/terrain_terrace_albedo.png")
const EARTH_NORMAL := preload("res://assets/art/environments/terrain/terrain_terrace_normal.png")
## Grey-blue stones of the dry walls and the grassed earth on their top (board 35).
const STONE_TINT := Color(0.66, 0.74, 0.90)
const CAP_TINT := Color(0.80, 0.86, 0.56)
const WATER := Color(0.13, 0.42, 0.38)
const VISIBLE_TO := 260.0
## Distance between two cross sections (m).
const STEP := 0.4
## Cross section from the field to the foot: metres downhill from the lip, metres over the field.
## The last point goes down to the ground instead. The first CAP_POINTS are the grassed top, the
## rest the face of stone.
const PROFILE: Array[Vector2] = [
	Vector2(-0.42, -0.10),
	Vector2(-0.32, 0.19),
	Vector2(-0.08, 0.23),
	Vector2(0.34, 0.22),
	Vector2(0.45, 0.15),
	Vector2(0.54, -0.48),
	Vector2(0.80, 0.0),
]
const CAP_POINTS := 5
## How deep the foot of the face goes in the ground, and how far inside the lip the field is read.
const FOOT := 0.12
const FIELD_AT := 1.0
## The kerb is never ruler straight (m).
const WOBBLE := 0.07
## The water of a field: height over its floor, how far uphill it is searched and in what
## steps, and how much the floor may differ before the field is over (m).
const WATER_OVER := 0.07
const WATER_REACH := 11.0
const WATER_STEP := 0.5
const WATER_SLACK := 0.18


## `lips` are lists of [x, z] pairs with the valley on their right; `height_at` gives the
## ground at x, z.
func setup(lips: Array, height_at: Callable) -> void:
	var cap := _stuff(EARTH, EARTH_NORMAL, CAP_TINT)
	var face := _stuff(STONE, STONE_NORMAL, STONE_TINT)
	var whole := ArrayMesh.new()
	for part: Array in [[0, CAP_POINTS, cap], [CAP_POINTS - 1, PROFILE.size(), face]]:
		var tool := SurfaceTool.new()
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)
		var base := 0
		for lip: Array in lips:
			base = _add_bank(tool, lip, height_at, base, part[0], part[1])
		tool.generate_normals()
		tool.generate_tangents()
		tool.set_material(part[2])
		tool.commit(whole)
	mesh = whole
	visibility_range_end = VISIBLE_TO
	_add_water(lips, height_at)


static func _stuff(albedo: Texture2D, normal: Texture2D, tint: Color) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_texture = albedo
	material.albedo_color = tint
	material.vertex_color_use_as_albedo = true
	material.normal_enabled = true
	material.normal_texture = normal
	material.roughness = 0.95
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	return material


## A still sheet on every field, from the foot of the kerb to the bank above: it takes the sky
## as any glossy floor does, with slow ripples of noise.
func _add_water(lips: Array, height_at: Callable) -> void:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var base := 0
	for lip: Array in lips:
		var field := field_of(lip, height_at)
		var level := float(field["level"]) + WATER_OVER
		var near: PackedVector2Array = field["near"]
		var far: PackedVector2Array = field["far"]
		for i in near.size():
			for spot: Vector2 in [near[i], far[i]]:
				tool.set_normal(Vector3.UP)
				tool.set_tangent(Plane(1.0, 0.0, 0.0, 1.0))
				tool.set_uv(spot * 0.22)
				tool.add_vertex(Vector3(spot.x, level, spot.y))
		for i in near.size() - 1:
			var here := base + i * 2
			for corner: int in [here, here + 2, here + 1, here + 1, here + 2, here + 3]:
				tool.add_index(corner)
		base += near.size() * 2
	var ripples := NoiseTexture2D.new()
	ripples.seamless = true
	ripples.as_normal_map = true
	ripples.bump_strength = 2.0
	ripples.noise = FastNoiseLite.new()
	var material := StandardMaterial3D.new()
	material.albedo_color = WATER
	material.roughness = 0.08
	material.metallic_specular = 0.8
	material.normal_enabled = true
	material.normal_scale = 0.25
	material.normal_texture = ripples
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	tool.set_material(material)
	var water := MeshInstance3D.new()
	water.name = "Water"
	water.mesh = tool.commit()
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	water.visibility_range_end = VISIBLE_TO
	add_child(water)


## The flat field above a lip: its height (`level`), and its two edges, along the kerb (`near`)
## and under the bank above (`far`), point by point.
static func field_of(lip: Array, height_at: Callable) -> Dictionary:
	var curve := _curve(lip)
	var length := curve.get_baked_length()
	var sections := maxi(int(length / (STEP * 2.0)), 1)
	var near := PackedVector2Array()
	var far := PackedVector2Array()
	var levels := PackedFloat32Array()
	for i in sections + 1:
		var along := length * i / sections
		var at := curve.sample_baked(along)
		var down := _downhill(curve, along)
		var level: float = height_at.call(at.x - down.x * FIELD_AT, at.y - down.y * FIELD_AT)
		var reach := FIELD_AT
		while reach < WATER_REACH:
			var spot := at - down * (reach + WATER_STEP)
			if absf(float(height_at.call(spot.x, spot.y)) - level) > WATER_SLACK:
				break
			reach += WATER_STEP
		# The ends of a field are narrow, like the kerb that sinks there.
		reach *= smoothstep(0.0, 1.5, minf(along, length - along))
		near.append(at - down * 0.3)
		far.append(at - down * maxf(reach, 0.3))
		levels.append(level)
	levels.sort()
	return {"level": levels[levels.size() / 2], "near": near, "far": far}


static func _curve(lip: Array) -> Curve2D:
	var curve := Curve2D.new()
	for i in lip.size():
		var from := _spot(lip[maxi(i - 1, 0)])
		var to := _spot(lip[mini(i + 1, lip.size() - 1)])
		curve.add_point(_spot(lip[i]), (from - to) / 6.0, (to - from) / 6.0)
	return curve


## The valley is on the right of the line.
static func _downhill(curve: Curve2D, along: float) -> Vector2:
	var ahead := curve.sample_baked(along + 0.2) - curve.sample_baked(along - 0.2)
	return Vector2(-ahead.y, ahead.x).normalized()


## Adds the points `from`..`to` of one bank and returns the number of vertices so far.
func _add_bank(
	tool: SurfaceTool, lip: Array, height_at: Callable, base: int, from: int, to: int
) -> int:
	var curve := _curve(lip)
	var length := curve.get_baked_length()
	var sections := maxi(int(length / STEP), 1)
	for i in sections + 1:
		var along := length * i / sections
		var at := curve.sample_baked(along)
		var down := _downhill(curve, along)
		var field: float = height_at.call(at.x - down.x * FIELD_AT, at.y - down.y * FIELD_AT)
		# The ends sink in the ground.
		var rise := smoothstep(0.0, 1.2, minf(along, length - along))
		var wave := WOBBLE * (sin(along * 1.9) + sin(along * 0.83 + 1.0))
		var across := 0.0
		for j in range(from, to):
			var spot := at + down * (PROFILE[j].x + wave)
			var level := field + PROFILE[j].y + wave * 0.5
			if j == PROFILE.size() - 1:
				level = float(height_at.call(spot.x, spot.y)) - FOOT
			elif j > from:
				across += PROFILE[j].distance_to(PROFILE[j - 1])
			level = lerpf(float(height_at.call(spot.x, spot.y)) - FOOT, level, rise)
			# Worn patches: darker and yellower turf, older and newer stones.
			var worn := sin(along * 0.71 + spot.y) * sin(along * 0.23 + spot.x * 0.6 + j)
			tool.set_color(Color(1.0 + 0.16 * worn, 1.0 + 0.04 * worn, 1.0 - 0.12 * worn))
			tool.set_uv(Vector2(along, across + (0.7 if j == PROFILE.size() - 1 else 0.0)) * 0.9)
			tool.add_vertex(Vector3(spot.x, level, spot.y))
	for i in sections:
		for j in to - from - 1:
			var here := base + i * (to - from) + j
			var next := here + to - from
			for corner: int in [here, next, here + 1, here + 1, next, next + 1]:
				tool.add_index(corner)
	return base + (sections + 1) * (to - from)


static func _spot(pair: Array) -> Vector2:
	return Vector2(float(pair[0]), float(pair[1]))
