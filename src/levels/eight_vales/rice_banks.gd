## Curved banks of the rice terraces: a low earth walk on the downhill lip of every field, ragged
## and patched with turf, stones set along its shoulder, and the face of stone that drops to the
## field below. The ground under them has one point per metre, too few for a sharp
## step; this is only the look, the hero walks on the ground.
class_name RiceBanks
extends MeshInstance3D

const STONE := preload("res://assets/art/environments/terrain/terrain_cobble_albedo.png")
const STONE_NORMAL := preload("res://assets/art/environments/terrain/terrain_cobble_normal.png")
const EARTH := preload("res://assets/art/environments/terrain/terrain_terrace_albedo.png")
const EARTH_NORMAL := preload("res://assets/art/environments/terrain/terrain_terrace_normal.png")
## Grey-blue stones of the dry face (board 35) and the earth on their top.
const STONE_TINT := Color(0.58, 0.64, 0.74)
const CAP_TINT := Color(1.62, 1.02, 1.42)
## Paint of the top over its texture, whose green CAP_TINT turns neutral: damp earth on the water
## side, then trodden earth with turf that comes and goes.
const WET_EARTH := Color(0.44, 0.36, 0.27)
const EARTH_TONE := Color(0.72, 0.62, 0.47)
const TURF := Color(0.64, 0.82, 0.38)
const WATER := Color(0.13, 0.42, 0.38)
const VISIBLE_TO := 260.0
## Distance between two cross sections (m).
const STEP := 0.4
## Cross section from the field to the foot: metres downhill from the lip, metres over the field.
## The last point goes down to the ground instead. The first CAP_POINTS are the top, a low earth
## walk with a worn middle and a ragged shoulder, the rest the face of stone under it.
const PROFILE: Array[Vector2] = [
	Vector2(-0.52, -0.12),
	Vector2(-0.36, 0.09),
	Vector2(-0.20, 0.17),
	Vector2(0.04, 0.14),
	Vector2(0.24, 0.21),
	Vector2(0.37, 0.10),
	Vector2(0.38, -0.14),
	Vector2(0.52, -0.46),
	Vector2(0.80, 0.0),
]
const CAP_POINTS := 6
## How far the earth and the stones stray from the section (m), and size of a stone of the face.
const RAGGED := 0.07
const FACE_STONE := 0.62
## The low stones set along the shoulder: step between them, how many places are empty, and
## their half sizes along, across and upwards (m).
const KERB_STEP := 0.72
const KERB_GAPS := 0.38
const KERB_SMALL := Vector3(0.17, 0.12, 0.10)
const KERB_LARGE := Vector3(0.36, 0.20, 0.19)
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
## Length over which a field closes at its ends (m).
const FIELD_END := 3.0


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
		if part[0] > 0:
			for lip: Array in lips:
				base = _add_kerb(tool, lip, height_at, base)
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
	material.vertex_color_is_srgb = true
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
	var ways := PackedVector2Array()
	var reaches := PackedFloat32Array()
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
		# The ends of a field are round, like the kerb that sinks there.
		var tip := clampf(minf(along, length - along) / FIELD_END, 0.0, 1.0)
		reaches.append(reach * sqrt(1.0 - (1.0 - tip) * (1.0 - tip)))
		near.append(at - down * 0.3)
		ways.append(down)
		levels.append(level)
	# The ground has one point per metre: without this the far edge comes out in steps.
	for i in sections + 1:
		var sum := 0.0
		for j in range(i - 2, i + 3):
			sum += reaches[clampi(j, 0, sections)]
		var reach := minf(sum / 5.0, reaches[i] + WATER_STEP)
		far.append(near[i] - ways[i] * maxf(reach - 0.3, 0.0))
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
			var stray := _stray(along, j)
			var spot := at + down * (PROFILE[j].x + wave + stray.x)
			var level := field + PROFILE[j].y + wave * 0.5 + stray.y
			if j == PROFILE.size() - 1:
				level = float(height_at.call(spot.x, spot.y)) - FOOT
			elif j > from:
				across += PROFILE[j].distance_to(PROFILE[j - 1])
			level = lerpf(float(height_at.call(spot.x, spot.y)) - FOOT, level, rise)
			tool.set_color(_paint_at(along, j))
			tool.set_uv(Vector2(along, across + (0.7 if j == PROFILE.size() - 1 else 0.0)) * 0.5)
			tool.add_vertex(Vector3(spot.x, level, spot.y))
	for i in sections:
		for j in to - from - 1:
			var here := base + i * (to - from) + j
			var next := here + to - from
			for corner: int in [here, next, here + 1, here + 1, next, next + 1]:
				tool.add_index(corner)
	return base + (sections + 1) * (to - from)


## How far point `j` of the section strays there: clods on the top, whole stones on the face.
static func _stray(along: float, j: int) -> Vector2:
	if j == 0 or j == PROFILE.size() - 1:
		return Vector2.ZERO
	var place := roundi(along / STEP)
	if j >= CAP_POINTS:
		place = floori(along / FACE_STONE + j * 0.5)
	return Vector2(_chance(place, j) - 0.5, _chance(place, j + 40) - 0.5) * RAGGED * 2.0


## Damp at the water, turf in patches on the shoulders, bare earth where feet pass; older and
## newer stones on the face, darker at the foot.
static func _paint_at(along: float, j: int) -> Color:
	if j >= CAP_POINTS:
		var worn := _chance(floori(along / FACE_STONE + j * 0.5), j + 80)
		var deep := 0.62 + 0.46 * worn - 0.10 * (j - CAP_POINTS)
		return Color(deep, deep * lerpf(1.0, 1.06, worn), deep * 0.96)
	if j <= 1:
		return WET_EARTH
	var patch := (
		sin(along * 0.71 + j * 0.9) * sin(along * 0.27 + 1.3) + _chance(int(along), j) - 0.5
	)
	var bare := 0.55 if j == 3 else 0.0
	var tone := EARTH_TONE.lerp(TURF, smoothstep(-0.75, 0.15, patch - bare))
	return tone * (0.84 + 0.30 * _chance(roundi(along / STEP), j + 20))


## The low stones along the shoulder of a bank, half sunk in it, one here and three there.
func _add_kerb(tool: SurfaceTool, lip: Array, height_at: Callable, base: int) -> int:
	var curve := _curve(lip)
	var length := curve.get_baked_length()
	var salt := int(length * 7.0)
	for i in range(2, int(length / KERB_STEP) - 1):
		if _chance(i, salt) < KERB_GAPS:
			continue
		var along := (i + (_chance(i, salt + 1) - 0.5) * 0.5) * KERB_STEP
		var at := curve.sample_baked(along)
		var down := _downhill(curve, along)
		var field: float = height_at.call(at.x - down.x * FIELD_AT, at.y - down.y * FIELD_AT)
		var half := KERB_SMALL.lerp(KERB_LARGE, _chance(i, salt + 2) ** 1.6)
		var spot := at + down * (0.30 + 0.12 * _chance(i, salt + 3))
		var turn := (_chance(i, salt + 4) - 0.5) * 0.7 + PI * 0.5 - down.angle()
		var frame := Transform3D(Basis(Vector3.UP, turn), Vector3(spot.x, field + 0.12, spot.y))
		base = _add_stone(tool, frame, half, i * 31 + salt, base)
	return base


## A rough stone: three rings of six corners, wide at the belt, and a tilted top.
static func _add_stone(
	tool: SurfaceTool, frame: Transform3D, half: Vector3, salt: int, base: int
) -> int:
	var shade := 0.78 + 0.42 * _chance(salt, 5)
	var rings: Array[Vector2] = [Vector2(0.86, -1.0), Vector2(1.0, 0.15), Vector2(0.66, 0.92)]
	for ring in rings.size():
		for k in 6:
			var angle := TAU * (k + (_chance(salt + k, 6) - 0.5) * 0.5) / 6.0
			var wide := rings[ring].x * (0.84 + 0.32 * _chance(salt + k, 7 + ring))
			var high := rings[ring].y * half.y + 0.05 * (_chance(salt + k, 11 + ring) - 0.5)
			var corner := Vector3(cos(angle) * half.x * wide, high, sin(angle) * half.z * wide)
			var green := 0.10 * ring
			tool.set_color(Color(shade * (1.0 - green), shade, shade * (1.0 - green * 1.8)))
			tool.set_uv(Vector2(corner.x + salt * 0.37, corner.z + corner.y) * 0.16)
			tool.add_vertex(frame * corner)
	for ring in 2:
		for k in 6:
			var here := base + ring * 6 + k
			var next := base + ring * 6 + (k + 1) % 6
			for corner: int in [here, next, here + 6, next, next + 6, here + 6]:
				tool.add_index(corner)
	for k in range(1, 5):
		for corner: int in [base + 12, base + 12 + k, base + 13 + k]:
			tool.add_index(corner)
	return base + 18


## A number from 0 to 1 that is always the same for the same place.
static func _chance(place: int, salt: int) -> float:
	return float(absi(hash(Vector2i(place, salt))) % 1000) / 999.0


static func _spot(pair: Array) -> Vector2:
	return Vector2(float(pair[0]), float(pair[1]))
