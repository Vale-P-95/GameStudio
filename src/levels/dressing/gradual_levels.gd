## Writes in the meshes what gradual.gdshaderinc needs to pass from one level of detail to the
## next without a jump: for every vertex the way to the middle of its stem, and the distances
## where its part grows and thins out. The engine swaps a whole MultiMesh at once, in one frame:
## the parts of a level start to change at FROM of its distance, each on its own, and the swap
## comes at LATER, when there is nothing left to see.
class_name GradualLevels
extends RefCounted

## The engine swaps the levels at this many times the distance the data ask for. The two stand on
## both sides of it: what is drawn for longer on one is saved on the other.
const LATER := 1.09
const FROM := 0.84
## Share of the way between the two where the last part starts, and how much later than the new
## parts the old ones go: a plant is never thinner in the middle.
const SPREAD := 0.5
const BEHIND := 0.25
## A far level has fewer parts: they are widened until they cover what the first one covers, up
## to this much.
const MOST_COVER := 1.5
## No corner moves by more than this share of the size of the plant to widen its part.
const MOST_GROWTH := 0.02
## Stems thicker than this (radius, m) keep their width: a trunk hides nothing by growing.
const THIN_STEM := 0.03
## A part with more than this share of the triangles is a trunk: the new one is there first and
## the old one goes last.
const TRUNK_SHARE := 0.25
## A part this many times longer than wide thins out like a blade, the others shrink whole.
const BLADE := 5.0
const THICKEST := 0.6
## A far level of the kit that covers less than this share of the one before has lost its leaves:
## it is made again out of that one (ThinMesh).
const BARE := 0.5
## A list the importer simplified is kept while it covers this share of the surface: the others
## drop whole leaves, for a cell of plants at once.
const SAME := 0.92
const GOLDEN := 0.618034
const FORMAT := (
	(Mesh.ARRAY_CUSTOM_RGBA_HALF << Mesh.ARRAY_FORMAT_CUSTOM2_SHIFT)
	| (Mesh.ARRAY_CUSTOM_RG_HALF << Mesh.ARRAY_FORMAT_CUSTOM3_SHIFT)
)
## Pieces of the building kit that are plants, by the words of their name.
const PLANTS: Array[String] = [
	"bush",
	"shrub",
	"grass",
	"tuft",
	"iris",
	"irises",
	"bamboo",
	"reed",
	"fern",
	"lavender",
	"wheat",
	"undergrowth",
	"blooms",
	"blossom",
	"thrift",
	"plant",
	"saxifrage",
	"lichen",
	"kelp",
	"berry",
	"rice",
	"chrysanthemums",
	"mulberry",
	"flowers",
	"sage",
	"pine",
	"wisteria",
	"krummholz",
	"willow",
	"birch",
	"fiddlehead",
	"maple",
	"cherry",
	"orchard",
	"tree",
	"sapling",
	"lotus",
	"toadstools",
	"herbs",
	"rosemary",
	"bougainvillea",
	"glasswort",
	"lemon",
	"ivy",
	"windpine",
	"succulent",
	"poppies",
	"thistle",
	"cabbage",
	"beans",
	"squash",
	"topiary",
	"hedge",
	"pear",
]
const NOT_PLANTS: Array[String] = [
	"crag",
	"stairs",
	"pergola",
	"fence",
	"wall",
	"trays",
	"sacks",
	"roller",
	"platform",
	"lantern",
	"hut",
	"ruin",
]
## Beds and clumps whose name does not tell that something grows there.
const PLANTED: Array[String] = [
	"mountain_tea_bed",
	"mountain_wild_bank",
	"mushroom_cluster",
	"coast_garden_beds",
	"hold_bed_a",
	"hold_bed_b",
	"hold_arch_garden_bed_a",
	"hold_arch_garden_bed_b",
]
const BLADE_SHADER := "res://assets/art/shaders/kit_blades.gdshader"

static var _kit: Dictionary[String, Mesh] = {}
static var _blades: Dictionary[BaseMaterial3D, ShaderMaterial] = {}


## True for a piece of the kit whose levels change over stem by stem.
static func is_plant(piece: String) -> bool:
	if piece in PLANTED:
		return true
	var words := piece.split("_")
	for word in words:
		if word in NOT_PLANTS:
			return false
	for word in words:
		if word in PLANTS:
			return true
	return false


## True when every material of a mesh can follow the change: opaque, and with a shader that reads
## the data. A piece with ice, water or cloth of its own keeps its plain levels.
static func can_change(mesh: Mesh) -> bool:
	for i in mesh.get_surface_count() if mesh != null else 0:
		var paint := mesh.surface_get_material(i)
		if paint is BaseMaterial3D:
			var see_through := (paint as BaseMaterial3D).transparency
			if see_through != BaseMaterial3D.TRANSPARENCY_DISABLED:
				return false
		elif paint is ShaderMaterial:
			if not (paint as ShaderMaterial).shader.code.contains("gradual("):
				return false
	return mesh != null


## Square metres of the triangles of a surface.
static func area(arrays: Array) -> float:
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var sum := 0.0
	for t in range(0, index.size(), 3):
		var a := points[index[t]]
		sum += (points[index[t + 1]] - a).cross(points[index[t + 2]] - a).length()
	return sum * 0.5


## How much the parts of a level are widened to cover `whole` (m²) with `own`.
static func cover(whole: float, own: float) -> float:
	return clampf(whole / own, 1.0, MOST_COVER) if own > 0.0 else 1.0


## Adds the data to `arrays`, one level of a model. `span`: distances (m) where this level takes
## over from the one before and gives way to the next, 0 for none. `kind`: see CUSTOM2.w in the
## shader. `round`: the parts are stems with a body (bark), not blades and leaves.
static func dress(arrays: Array, span: Vector2, kind: float, wider: float, round: bool) -> void:
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var part := PackedInt32Array()
	var weight := PackedInt32Array()
	_part_of(index, points.size(), part, weight)
	var inward := (
		_to_the_core(arrays, points, index)
		if round
		else _across(points, index, part, weight.size())
	)
	var most := MOST_GROWTH * _size_of(points)
	var ways := PackedByteArray()
	var spans := PackedByteArray()
	ways.resize(points.size() * 8)
	spans.resize(points.size() * 4)
	for v in points.size():
		var way := inward[v]
		if wider > 1.0 and (not round or way.length() < THIN_STEM):
			var grown := minf(wider, 1.0 + most / maxf(way.length(), 1e-5))
			points[v] -= way * (grown - 1.0)
			way *= grown
		ways.encode_half(v * 8, way.x)
		ways.encode_half(v * 8 + 2, way.y)
		ways.encode_half(v * 8 + 4, way.z)
		ways.encode_half(v * 8 + 6, kind)
		var own := maxi(part[v], 0)
		var turn := fposmod(own * GOLDEN, 1.0)
		var trunk := part[v] >= 0 and weight[own] * 3 > index.size() * TRUNK_SHARE
		if span.x > 0.0:
			spans.encode_half(v * 4, moment(span.x, 0.0 if trunk else turn * SPREAD))
		if span.y > 0.0:
			spans.encode_half(v * 4 + 2, moment(span.y, (1.0 if trunk else turn) * SPREAD + BEHIND))
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_CUSTOM2] = ways
	arrays[Mesh.ARRAY_CUSTOM3] = spans


static func _size_of(points: PackedVector3Array) -> float:
	var low := Vector3.INF
	var high := -Vector3.INF
	for at in points:
		low = low.min(at)
		high = high.max(at)
	return (high - low).length() if not points.is_empty() else 0.0


## Distance of a change that starts at `share` of the way between FROM and LATER.
static func moment(end: float, share: float) -> float:
	return end * lerpf(FROM, LATER, share)


## The parts of a surface: the triangles that follow one another and share corners.
static func _part_of(
	index: PackedInt32Array, count: int, part: PackedInt32Array, weight: PackedInt32Array
) -> void:
	part.resize(count)
	part.fill(-1)
	for t in range(0, index.size(), 3):
		var a := index[t]
		var b := index[t + 1]
		var c := index[t + 2]
		var own := maxi(part[a], maxi(part[b], part[c]))
		if own < 0:
			own = weight.size()
			weight.append(0)
		weight[own] += 1
		if part[a] < 0:
			part[a] = own
		if part[b] < 0:
			part[b] = own
		if part[c] < 0:
			part[c] = own


## From each vertex to the middle of its blade, across it; to the middle of its part when that is
## not a blade. The tip of a blade has no width and stays.
static func _across(
	points: PackedVector3Array, index: PackedInt32Array, part: PackedInt32Array, parts: int
) -> PackedVector3Array:
	var nearest := PackedFloat32Array()
	nearest.resize(points.size())
	nearest.fill(INF)
	var other := PackedInt32Array()
	other.resize(points.size())
	for t in range(0, index.size(), 3):
		for side in 3:
			var a := index[t + side]
			var b := index[t + (side + 1) % 3]
			var gap := points[a].distance_squared_to(points[b])
			if gap < nearest[a]:
				nearest[a] = gap
				other[a] = b
			if gap < nearest[b]:
				nearest[b] = gap
				other[b] = a
	var low := PackedVector3Array()
	var high := PackedVector3Array()
	low.resize(parts)
	high.resize(parts)
	low.fill(Vector3.INF)
	high.fill(-Vector3.INF)
	# Width of a part: the mean of the shortest edges of its corners.
	var width := PackedFloat32Array()
	var corners := PackedInt32Array()
	width.resize(parts)
	corners.resize(parts)
	for v in points.size():
		var own := part[v]
		if own < 0:
			continue
		low[own] = low[own].min(points[v])
		high[own] = high[own].max(points[v])
		width[own] += sqrt(nearest[v])
		corners[own] += 1
	var ways := PackedVector3Array()
	ways.resize(points.size())
	for v in points.size():
		var own := part[v]
		if own < 0:
			continue
		if (high[own] - low[own]).length() * corners[own] < BLADE * width[own]:
			ways[v] = (low[own] + high[own]) * 0.5 - points[v]
		elif nearest[other[v]] > 0.2 * nearest[v]:
			ways[v] = (points[other[v]] - points[v]) * 0.5
	return ways


## From each vertex to the core of its stem: half of the way to the other side of the bark.
static func _to_the_core(
	arrays: Array, points: PackedVector3Array, index: PackedInt32Array
) -> PackedVector3Array:
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var faces := PackedVector3Array()
	faces.resize(index.size())
	for i in index.size():
		faces[i] = points[index[i]]
	var body := TriangleMesh.new()
	body.create_from_faces(faces)
	var ways := PackedVector3Array()
	ways.resize(points.size())
	for v in points.size():
		var way := -normals[v]
		var hit := body.intersect_ray(points[v] + way * 0.0005, way)
		if not hit.is_empty():
			var deep := points[v].distance_to(hit["position"])
			if deep < THICKEST:
				ways[v] = way * deep * 0.5
	return ways


## One level of a plant of the building kit, a node of its own, with the data of its change.
## `steps`: distances (m) where level 0 gives way to 1 and 1 to 2. `rebuild`: the levels (1, 2)
## not to take from the model, which has spoiled them, but to make out of the one before
## (`rebuild` in the catalogue).
static func kit_mesh(
	piece: String, level: int, steps: Array, tint := Color.WHITE, rebuild: Array = []
) -> Mesh:
	var key := "%s|%d|%s|%s|%s" % [piece, level, steps, tint, rebuild]
	if _kit.has(key):
		return _kit[key]
	var source := _kit_source(piece, level, rebuild)
	if source == null or level > 0 and source == KitLibrary.mesh(piece, level - 1):
		return source
	var span := Vector2(
		float(steps[level - 1]) if level > 0 else 0.0, float(steps[level]) if level < 2 else 0.0
	)
	if tint != Color.WHITE:
		source = LandDressing.tinted(source, tint)
	var whole := _areas(KitLibrary.mesh(piece, 0))
	var own := _areas(source)
	var made := ArrayMesh.new()
	for i in source.get_surface_count():
		var arrays := source.surface_get_arrays(i)
		var paint := source.surface_get_material(i)
		var label := paint.resource_name if paint != null else ""
		dress(arrays, span, 0.0, cover(whole.get(label, 0.0), own[label]), false)
		var kept: int = source.surface_get_format(i) & LevelMeshes.KEPT_FORMAT
		made.add_surface_from_arrays(
			Mesh.PRIMITIVE_TRIANGLES, arrays, [], _lods_of(source, i), kept | FORMAT
		)
		made.surface_set_material(i, _living(paint))
	_kit[key] = made
	return made


static func _kit_source(piece: String, level: int, rebuild: Array) -> Mesh:
	var source := KitLibrary.mesh(piece, level)
	if level == 0 or source == null:
		return source
	var closer := _kit_source(piece, level - 1, rebuild)
	# JSON gives the numbers as floats.
	var spoiled := rebuild.any(func(which: float) -> bool: return int(which) == level)
	if spoiled or level == 2 and _sum(_areas(source)) < BARE * _sum(_areas(closer)):
		return ThinMesh.of(closer, true)
	return source


## Square metres of the surfaces of a mesh, by the name of their material.
static func _areas(mesh: Mesh) -> Dictionary[String, float]:
	var found: Dictionary[String, float] = {}
	for i in mesh.get_surface_count():
		var paint := mesh.surface_get_material(i)
		var label := paint.resource_name if paint != null else ""
		found[label] = found.get(label, 0.0) + area(mesh.surface_get_arrays(i))
	return found


static func _sum(areas: Dictionary[String, float]) -> float:
	return areas.values().reduce(func(sum: float, own: float) -> float: return sum + own, 0.0)


## The simpler index lists the importer has put in a surface, without those that lose leaves.
static func _lods_of(mesh: Mesh, surface: int) -> Dictionary:
	var arrays := mesh.surface_get_arrays(surface)
	var whole := area(arrays)
	var lods := {}
	var data := RenderingServer.mesh_get_surface(mesh.get_rid(), surface)
	for level: Dictionary in data.get("lods", []):
		arrays[Mesh.ARRAY_INDEX] = LevelMeshes.read_index(data, level["index_data"])
		if area(arrays) >= SAME * whole:
			lods[float(level["edge_length"])] = arrays[Mesh.ARRAY_INDEX]
	return lods


## Plain materials cannot thin out their blades: they get a shader with the same look.
static func _living(paint: Material) -> Material:
	var plain := paint as BaseMaterial3D
	if plain == null:
		return paint
	if not _blades.has(plain):
		var made := ShaderMaterial.new()
		made.resource_name = plain.resource_name
		made.shader = load(BLADE_SHADER)
		made.set_shader_parameter("albedo", plain.albedo_color)
		if plain.albedo_texture != null:
			made.set_shader_parameter("albedo_tex", plain.albedo_texture)
		made.set_shader_parameter("vertex_paint", plain.vertex_color_use_as_albedo)
		made.set_shader_parameter("roughness", plain.roughness)
		made.set_shader_parameter("metallic", plain.metallic)
		made.set_shader_parameter("specular", plain.metallic_specular)
		if plain.normal_enabled:
			made.set_shader_parameter("normal_tex", plain.normal_texture)
			made.set_shader_parameter("normal_depth", plain.normal_scale)
		made.next_pass = plain.next_pass
		_blades[plain] = made
	return _blades[plain]
