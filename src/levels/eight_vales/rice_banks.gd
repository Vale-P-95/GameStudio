## Banks of the rice terraces, after the plate eight-vales-1-rocce-terreni: a rim of earth holds the
## water of every field, and a dry wall of fitted stones holds the earth over the field below. The
## ground under them has one point per metre, too few for a sharp step; this is only the look, the
## hero walks on the ground.
class_name RiceBanks
extends MeshInstance3D

const SHADER := preload("res://src/levels/eight_vales/rice_bank.gdshader")
## Layers of the ground of the land worn by the earth of the banks.
const LAND := "eight_vales"
## Pieces of dry wall (tools/blender/rocks/make_vales_rocks.py), looking along +Z.
const WALLS: Array[String] = ["ev_drystone_a", "ev_drystone_b", "ev_drystone_c"]
## Distance (m) at which each level of detail of a wall gives way to the next.
const WALL_LODS: Array[float] = [8.0, 28.0]
const WALL_HEIGHT := 1.30
## One piece of wall every so many metres: a little less than its length, the stones interlock.
const WALL_STEP := 1.2
## Side of the squares the pieces are drawn by (m).
const WALL_CELL := 10.0
## The upper edge of the wall: metres downhill from the lip, metres over the field.
const WALL_TOP := Vector2(0.50, 0.13)
## The ground under a bank has one point per metre and comes out in mounds: the wall stands where
## the ground is this close to the field below (m), at most so much further out, and feels for it
## this far.
const MOUND := 0.2
const PUSH_MOST := 0.85
const PUSH_FEEL := 1.0
const PUSH_STEP := 0.1
## Slate of the vale, with moss in the joints and mud splashed on the foot.
const STONE := {
	"stone": "#6A82AE",
	"deep": "#37446E",
	"lichen": "#86A048",
	"dust": "#5E6060",
	"moss": "#5C8A28",
	"library": "vales_cliff",
	"library_metres": 1.6,
	"library_depth": 0.04,
	"library_grow": 0.0
}
## Jade over the mud, and thin where the mud comes up to the surface between the rows.
const WATER := Color(0.25, 0.56, 0.60, 0.93)
const WATER_THIN := Color(0.44, 0.50, 0.38, 0.30)
## Side of the images of the water (pixels) and how often they repeat per metre.
const WATER_PIXELS := 256
const WATER_SCALE := 0.13
const VISIBLE_TO := 260.0
## Distance between two cross sections (m).
const STEP := 0.4
## Cross section from the field to the foot: metres downhill from the lip, metres over the field.
## The last point goes down to the ground instead. The first CAP_POINTS are the earth on top, the
## rest the earth behind the stones, seen only in their joints.
const PROFILE: Array[Vector2] = [
	Vector2(-0.46, -0.10),
	Vector2(-0.36, 0.10),
	Vector2(-0.22, 0.20),
	Vector2(-0.02, 0.21),
	Vector2(0.18, 0.19),
	Vector2(0.36, 0.18),
	Vector2(0.45, 0.09),
	Vector2(0.44, -0.10),
	Vector2(0.62, -0.95),
]
const CAP_POINTS := 7
## Share of mud, and how wet, of each point of the cap: the turf starts where feet do not tread.
const MUD: Array[float] = [1.0, 1.0, 0.95, 0.72, 0.36, 0.05, 0.10]
const WET: Array[float] = [1.0, 0.7, 0.15, 0.0, 0.0, 0.0, 0.0]
## Hand-pressed lumps of the rim (m).
const LUMPS := 0.035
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
## ground at x, z; `patches` are the colours of the land (GroundPatches).
func setup(lips: Array, height_at: Callable, patches := {}) -> void:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var base := 0
	for lip: Array in lips:
		base = _add_bank(tool, lip, height_at, base)
	tool.generate_normals()
	tool.generate_tangents()
	tool.set_material(_earth(patches))
	mesh = tool.commit()
	visibility_range_end = VISIBLE_TO
	_add_walls(lips, height_at)
	_add_water(lips, height_at)


static func _earth(patches: Dictionary) -> ShaderMaterial:
	var paint := ShaderMaterial.new()
	paint.shader = SHADER
	paint.set_shader_parameter("turf_albedo", load(GroundPlates.path(LAND, "terrace", "albedo")))
	paint.set_shader_parameter("mud_albedo", load(GroundPlates.path(LAND, "mud", "albedo")))
	paint.set_shader_parameter("mud_normal", load(GroundPlates.path(LAND, "mud", "normal")))
	GroundPatches.apply(paint, patches)
	return paint


## The dry walls: pieces that follow each lip, in small groups so that only the near ones show
## every stone. The bank behind them casts their shadow.
func _add_walls(lips: Array, height_at: Callable) -> void:
	var groups: Dictionary[Vector3i, Array] = {}
	var turn := 0
	for lip: Array in lips:
		var curve := _curve(lip)
		var length := curve.get_baked_length()
		for i in int(length / WALL_STEP):
			var spot := _wall_at(curve, (i + 0.5) * WALL_STEP, length, height_at)
			# Never the same piece twice in a row.
			turn = (turn + 1 + int(absf(spot.origin.x * 7.0)) % 2) % WALLS.size()
			var cell := Vector3i(
				floori(spot.origin.x / WALL_CELL), turn, floori(spot.origin.z / WALL_CELL)
			)
			if not groups.has(cell):
				groups[cell] = []
			groups[cell].append(spot)
	var paint := LandDressing.stone_material(STONE)
	for cell in groups:
		var origin: Vector3 = (groups[cell][0] as Transform3D).origin
		var many := MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_3D
		many.mesh = _wall_mesh(WALLS[cell.y])
		many.instance_count = groups[cell].size()
		for i in many.instance_count:
			many.set_instance_transform(i, (groups[cell][i] as Transform3D).translated(-origin))
		var part := MultiMeshInstance3D.new()
		part.name = "Wall_%d_%d_%d" % [cell.x, cell.y, cell.z]
		part.position = origin
		part.multimesh = many
		part.material_override = paint
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		part.visibility_range_end = VISIBLE_TO
		add_child(part)


func _wall_at(curve: Curve2D, along: float, length: float, height_at: Callable) -> Transform3D:
	var at := curve.sample_baked(along)
	var down := _downhill(curve, along)
	var spot := at + down * (WALL_TOP.x + _wave(along) + _push_at(curve, along, height_at))
	var field: float = height_at.call(at.x - down.x * FIELD_AT, at.y - down.y * FIELD_AT)
	var top := field + WALL_TOP.y + _wave(along) * 0.5
	top = lerpf(float(height_at.call(spot.x, spot.y)) - FOOT, top, _rise_at(along, length))
	var out := Vector3(down.x, 0.0, down.y)
	return Transform3D(
		Basis(Vector3.UP.cross(out), Vector3.UP, out), Vector3(spot.x, top - WALL_HEIGHT, spot.y)
	)


static func _wall_mesh(model: String) -> Mesh:
	var levels: Array[Mesh] = []
	for level in WALL_LODS.size() + 1:
		levels.append(
			LandDressing.mesh_from_scene("%s%s_LOD%d.glb" % [CliffDressing.DIR, model, level])
		)
	var joined := ArrayMesh.new()
	LodMesh.join(joined, levels, WALL_LODS)
	return joined


## How much further out than its usual place the wall stands, to keep the mounds of the ground
## behind it: the most asked within PUSH_FEEL on both sides, eased.
static func _push_at(curve: Curve2D, along: float, height_at: Callable) -> float:
	var sum := 0.0
	for i in range(-2, 3):
		var most := 0.0
		for j in range(-1, 2):
			var spot := clampf(
				along + (i * 0.5 + j) * PUSH_FEEL * 0.5, 0.0, curve.get_baked_length()
			)
			most = maxf(most, _mound_at(curve, spot, height_at))
		sum += most
	return sum / 5.0


static func _mound_at(curve: Curve2D, along: float, height_at: Callable) -> float:
	var at := curve.sample_baked(along)
	var down := _downhill(curve, along)
	var foot: Vector2 = at + down * 2.0
	var low: float = height_at.call(foot.x, foot.y)
	var push := PUSH_MOST
	while push > 0.0:
		var spot := at + down * (WALL_TOP.x + push)
		if float(height_at.call(spot.x, spot.y)) > low + MOUND:
			return minf(push + PUSH_STEP, PUSH_MOST)
		push -= PUSH_STEP
	return 0.0


## The kerb is never ruler straight.
static func _wave(along: float) -> float:
	return WOBBLE * (sin(along * 1.9) + sin(along * 0.83 + 1.0))


## The ends of a bank sink in the ground (0 under it, 1 full height).
static func _rise_at(along: float, length: float) -> float:
	return smoothstep(0.0, 1.2, minf(along, length - along))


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
				tool.set_uv(spot * WATER_SCALE)
				tool.add_vertex(Vector3(spot.x, level, spot.y))
		for i in near.size() - 1:
			var here := base + i * 2
			for corner: int in [here, here + 1, here + 2, here + 1, here + 3, here + 2]:
				tool.add_index(corner)
		base += near.size() * 2
	var ripples := NoiseTexture2D.new()
	ripples.width = WATER_PIXELS
	ripples.height = WATER_PIXELS
	ripples.seamless = true
	ripples.as_normal_map = true
	ripples.bump_strength = 2.0
	ripples.noise = FastNoiseLite.new()
	(ripples.noise as FastNoiseLite).frequency = 0.03
	var material := StandardMaterial3D.new()
	material.albedo_texture = _shallows()
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.roughness = 0.08
	material.metallic_specular = 0.45
	material.normal_enabled = true
	material.normal_scale = 0.25
	material.normal_texture = ripples
	tool.set_material(material)
	var water := MeshInstance3D.new()
	water.name = "Water"
	water.mesh = tool.commit()
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	water.visibility_range_end = VISIBLE_TO
	add_child(water)


## Where the water of a field is deep and where the worked mud nearly comes out of it.
func _shallows() -> NoiseTexture2D:
	var noise := FastNoiseLite.new()
	noise.seed = 8
	noise.frequency = 0.014
	var ramp := Gradient.new()
	ramp.offsets = PackedFloat32Array([0.30, 0.48])
	ramp.colors = PackedColorArray([WATER_THIN, WATER])
	var image := NoiseTexture2D.new()
	image.width = WATER_PIXELS
	image.height = WATER_PIXELS
	image.seamless = true
	image.noise = noise
	image.color_ramp = ramp
	return image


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


## Adds one bank and returns the number of vertices so far.
func _add_bank(tool: SurfaceTool, lip: Array, height_at: Callable, base: int) -> int:
	var curve := _curve(lip)
	var length := curve.get_baked_length()
	var sections := maxi(int(length / STEP), 1)
	var points := PROFILE.size()
	for i in sections + 1:
		var along := length * i / sections
		var at := curve.sample_baked(along)
		var down := _downhill(curve, along)
		var field: float = height_at.call(at.x - down.x * FIELD_AT, at.y - down.y * FIELD_AT)
		var rise := _rise_at(along, length)
		var wave := _wave(along)
		var push := _push_at(curve, along, height_at)
		var across := 0.0
		for j in points:
			var on_top := j < CAP_POINTS
			var lump := LUMPS * sin(along * 3.7 + j * 1.9) * sin(along * 1.3 + j * 0.7)
			var out := PROFILE[j].x + wave + (lump if j < CAP_POINTS - 2 else 0.0)
			# The turf on top widens as far as the wall stands out.
			var spot := at + down * (out + push * smoothstep(3.0, 5.0, float(j)))
			var level := field + PROFILE[j].y + wave * 0.5 + (lump if on_top else 0.0)
			if j == points - 1:
				level = float(height_at.call(spot.x, spot.y)) - FOOT
			if j > 0:
				across += PROFILE[j].distance_to(PROFILE[j - 1])
			level = lerpf(float(height_at.call(spot.x, spot.y)) - FOOT, level, rise)
			tool.set_color(Color(MUD[j], WET[j], 0.0) if on_top else Color(1.0, 0.0, 1.0))
			tool.set_uv(Vector2(along, across))
			tool.add_vertex(Vector3(spot.x, level, spot.y))
	for i in sections:
		for j in points - 1:
			var here := base + i * points + j
			var next := here + points
			for corner: int in [here, next, here + 1, here + 1, next, next + 1]:
				tool.add_index(corner)
	return base + (sections + 1) * points


static func _spot(pair: Array) -> Vector2:
	return Vector2(float(pair[0]), float(pair[1]))
