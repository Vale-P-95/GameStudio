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
## In the plants of the kit the old parts go while the new ones come, all along the change: the
## two levels show as much as each other (KIT_COVER), and together they never show more.
const KIT_SPREAD := 0.75
## The bodies of a plant of the kit (stones, trunks, pots) change first and at one time, the old
## one BODY_BEHIND after the new one: a hole in one shows, and so do two together.
const BODY_BEHIND := 0.12
## A body has a volume over BODY times its surface to the power of 1.5 (a ball has 0.09, a stick
## ten times longer than wide 0.04), and counts as large between these shares of the surface.
const BODY := 0.025
const LARGE := Vector2(0.04, 0.12)
## The same two limits for the plants of the kit, matched by what is seen of them; one that
## shows more than the level before is narrowed, down to LEAST_WIDTH.
const KIT_COVER := 4.0
const KIT_GROWTH := 0.035
const LEAST_WIDTH := 0.5
## How a plant is looked at to match its levels: sides, lines of sight for each, times the widths
## are corrected, and size of a pixel one metre away (65 degrees, 1080 lines).
const SIDES := 3
const SIGHTS := 900
const TRIES := 2
const PIXEL := 0.0007
## Same as GRADUAL_PIXELS and GRADUAL_WIDEST in the shader.
const STEM_PIXELS := 1.15
const STEM_WIDEST := 2.5
## A material that shows less than this share of the plant is matched by its surface.
const LITTLE_SEEN := 0.04
## Stems thicker than this (radius, m) keep their width: a trunk hides nothing by growing.
const THIN_STEM := 0.03
## A part with more than this share of the triangles is a trunk: the new one is there first and
## the old one goes last.
const TRUNK_SHARE := 0.25
## A part this many times longer than wide thins out like a blade, the others shrink whole.
const BLADE := 5.0
## A corner is a tip when the shortest edge of its neighbour, squared, is under this share of
## its own.
const TIP := 0.2
const THICKEST := 0.6
## A far level of the kit that covers less than this share of the one before has lost its leaves:
## it is made again out of that one (_fewer_parts).
const BARE := 0.45
## A list the importer simplified is kept while it covers this share of the surface: the others
## drop whole leaves, for a cell of plants at once.
const SAME := 0.92
## Share of the triangles that stays when a level is made again, and out of a level lighter than
## LIGHT (triangles). They are chosen colour by colour: a cell of the atlas, COLOURS a side.
const KEPT := 0.33
const KEPT_OF_LIGHT := 0.48
const LIGHT := 1000
const COLOURS := 16.0
## A small body of at least this many triangles (a fruit, a bud) becomes one with eight faces when
## it is as round as a ball: its box at most BALL_LONG times longer than wide, and its surface
## over BALL_FULL of the square of the diagonal of that box (a ball has 1.05, a leaf under 0.5).
## None of them is left out of a far level: fewer and wider fruits show, on a large screen.
const BALL := 16
const PLAIN_BALL := 8
const BALL_LONG := 2.0
const BALL_FULL := 0.6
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
	"forest_moss_door",
	"forest_glow_caps",
	"forest_bracket_chunk",
	"forest_moss_mound",
	"forest_nurse_log",
	"forest_flora_outcrop",
	"coast_garden_beds",
	"hold_bed_a",
	"hold_bed_b",
	"hold_arch_garden_bed_a",
	"hold_arch_garden_bed_b",
]
const BLADE_SHADER := "res://assets/art/shaders/kit_blades.gdshader"
## Hook in the shaders of the kit, and the line that turns it on.
const HOOK := "#ifdef PLANT_LEVELS"
const DEFINE := "#define PLANT_LEVELS\n"

static var _kit: Dictionary[String, Mesh] = {}
static var _sources: Dictionary[String, Mesh] = {}
static var _widths: Dictionary[String, Dictionary] = {}
static var _bare: Dictionary[Material, Material] = {}
static var _blades: Dictionary[Material, ShaderMaterial] = {}
static var _shaders: Dictionary[Shader, Shader] = {}


## TRIAL, not for the main: GS_PLANTS names what goes back to the levels of the engine: k the
## plants of the kit, t the trees and bushes, g the grass; w and d are for the shader.
static func trial(what: String) -> bool:
	return OS.get_environment("GS_PLANTS").contains(what)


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
## `even`: a level of the kit, with the limits and the pace of those (KIT_GROWTH, KIT_SPREAD).
static func dress(
	arrays: Array, span: Vector2, kind: float, wider: float, round: bool, even := false
) -> void:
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
	var most := (KIT_GROWTH if even else MOST_GROWTH) * _size_of(points)
	var spread := KIT_SPREAD if even else SPREAD
	var behind := 0.0 if even else BEHIND
	var bodies := _bodies(arrays) if even else PackedFloat32Array()
	var ways := PackedByteArray()
	var spans := PackedByteArray()
	ways.resize(points.size() * 8)
	spans.resize(points.size() * 4)
	for v in points.size():
		var way := inward[v]
		if wider != 1.0 and (not round or way.length() < THIN_STEM):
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
		var body := 1.0 if trunk else bodies[v] if even else 0.0
		if span.x > 0.0:
			spans.encode_half(v * 4, moment(span.x, turn * (1.0 - body) * spread))
		if span.y > 0.0:
			var gone := turn * spread + behind
			gone = lerpf(gone, BODY_BEHIND if even else spread + behind, body)
			spans.encode_half(v * 4 + 2, moment(span.y, gone))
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
	# Width of a part: the mean of the shortest edges of its corners, but for those of a tip: its
	# edges are as long as the blade, and a blade of one triangle would never count as one.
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
		if nearest[other[v]] > TIP * nearest[v]:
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
		elif nearest[other[v]] > TIP * nearest[v]:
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
	var widths := _matching_widths(piece, level, steps, rebuild, source)
	if tint != Color.WHITE:
		source = LandDressing.tinted(source, tint)
	var made := ArrayMesh.new()
	for i in source.get_surface_count():
		var arrays := source.surface_get_arrays(i)
		var paint := source.surface_get_material(i)
		var label := paint.resource_name if paint != null else ""
		dress(arrays, span, 0.0, widths.get(label, 1.0), false, true)
		var kept: int = source.surface_get_format(i) & LevelMeshes.KEPT_FORMAT
		made.add_surface_from_arrays(
			Mesh.PRIMITIVE_TRIANGLES, arrays, [], _lods_of(source, i), kept | FORMAT
		)
		made.surface_set_material(i, _living(paint))
	_kit[key] = made
	return made


## How much the parts of a far level are widened, by the name of their material, to show as much
## as the level before does where the one gives way to the other.
static func _matching_widths(
	piece: String, level: int, steps: Array, rebuild: Array, source: Mesh
) -> Dictionary:
	if level == 0:
		return {}
	var key := "%s|%d|%s|%s" % [piece, level, steps, rebuild]
	if _widths.has(key):
		return _widths[key]
	var before := kit_mesh(piece, level - 1, steps, Color.WHITE, rebuild)
	var box := before.get_aabb().merge(source.get_aabb())
	var pixel := float(steps[level - 1]) * PIXEL
	var aim := _seen(_parts_of(before), {}, box, pixel)
	var whole := _areas(before)
	var own := _areas(source)
	var parts := _parts_of(source)
	var widths := {}
	var all := _sum(aim)
	for label: String in own:
		widths[label] = clampf(whole.get(label, 0.0) / own[label], 1.0, MOST_COVER)
	for i in TRIES:
		var now := _seen(parts, widths, box, pixel)
		for label: String in now:
			if aim.get(label, 0.0) > LITTLE_SEEN * all:
				var next: float = widths[label] * aim[label] / maxf(now[label], 1.0)
				widths[label] = clampf(next, LEAST_WIDTH, KIT_COVER)
	_widths[key] = widths
	return widths


## The surfaces of a mesh as _seen needs them: [material, corners, ways to the middle, indices].
static func _parts_of(mesh: Mesh) -> Array[Array]:
	var parts: Array[Array] = []
	for i in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(i)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		var ways := PackedVector3Array()
		if arrays[Mesh.ARRAY_CUSTOM2] is PackedByteArray:
			# A level that is made already: it has them.
			var bytes: PackedByteArray = arrays[Mesh.ARRAY_CUSTOM2]
			ways.resize(points.size())
			for v in points.size():
				ways[v] = Vector3(
					bytes.decode_half(v * 8),
					bytes.decode_half(v * 8 + 2),
					bytes.decode_half(v * 8 + 4)
				)
		else:
			var part := PackedInt32Array()
			var weight := PackedInt32Array()
			_part_of(index, points.size(), part, weight)
			ways = _across(points, index, part, weight.size())
		var paint := mesh.surface_get_material(i)
		var label := paint.resource_name if paint != null else ""
		parts.append([label, points, ways, index])
	return parts


## How many lines of sight, from SIDES sides, end on each material of a plant whose parts are
## widened by `widths`. As in the shader, a stem is never thinner than `pixel` (m) allows.
static func _seen(
	parts: Array[Array], widths: Dictionary, box: AABB, pixel: float
) -> Dictionary[String, float]:
	var most := KIT_GROWTH * box.size.length()
	var faces := PackedVector3Array()
	var owners := PackedStringArray()
	var ends := PackedInt32Array()
	for part in parts:
		var points: PackedVector3Array = part[1].duplicate()
		var ways: PackedVector3Array = part[2]
		var wider: float = widths.get(part[0], 1.0)
		for v in points.size():
			var half := ways[v].length()
			if half > 1e-5:
				var grown := minf(wider, 1.0 + most / half)
				grown *= clampf(STEM_PIXELS * pixel / (2.0 * half * grown), 1.0, STEM_WIDEST)
				points[v] -= ways[v] * (grown - 1.0)
		for v: int in part[3]:
			faces.append(points[v])
		owners.append(part[0])
		ends.append(faces.size() / 3)
	var body := TriangleMesh.new()
	body.create_from_faces(faces)
	var found: Dictionary[String, float] = {}
	var reach := box.size.length()
	var side := ceili(sqrt(SIGHTS))
	for turn in SIDES:
		var ahead := Vector3.FORWARD.rotated(Vector3.UP, PI * turn / SIDES)
		var right := ahead.cross(Vector3.UP)
		var wide := absf(right.x) * box.size.x + absf(right.z) * box.size.z
		for i in SIGHTS:
			var across := (i % side + fposmod(i / side * GOLDEN, 1.0)) / side - 0.5
			var up := (i / side + 0.5) / side - 0.5
			var from := box.get_center() + right * across * wide + Vector3.UP * up * box.size.y
			var hit := body.intersect_ray(from - ahead * reach, ahead)
			if not hit.is_empty():
				var owner := owners[ends.bsearch(int(hit["face_index"]), false)]
				found[owner] = found.get(owner, 0.0) + 1.0
	return found


static func _kit_source(piece: String, level: int, rebuild: Array) -> Mesh:
	var source := KitLibrary.mesh(piece, level)
	if level == 0 or source == null:
		return source
	var key := "%s|%d|%s" % [piece, level, rebuild]
	if _sources.has(key):
		return _sources[key]
	var closer := _kit_source(piece, level - 1, rebuild)
	# JSON gives the numbers as floats.
	var spoiled := rebuild.any(func(which: float) -> bool: return int(which) == level)
	if spoiled or level == 2 and _sum(_areas(source)) < BARE * _sum(_areas(closer)):
		var fewer := _fewer_parts(closer)
		_wear_paints_of(fewer, source)
		source = fewer
	_sources[key] = source
	return source


## Gives a level made again the materials of the one it replaces. The ones it comes with are of the
## nearest level and draw everything twice, for a sepia line that nobody sees from afar.
static func _wear_paints_of(made: Mesh, own: Mesh) -> void:
	var paints: Dictionary[String, Material] = {}
	for i in own.get_surface_count():
		var paint := own.surface_get_material(i)
		if paint != null:
			paints[paint.resource_name] = paint
	for i in made.get_surface_count():
		var paint := made.surface_get_material(i)
		if paint == null:
			continue
		if paints.has(paint.resource_name):
			made.surface_set_material(i, paints[paint.resource_name])
		elif paint.next_pass != null:
			if not _bare.has(paint):
				_bare[paint] = KitSurface.inked(paint, null)
			made.surface_set_material(i, _bare[paint])


## A lighter copy of `source`: some parts of each colour of the atlas stay, the largest among
## their neighbours, so the flowers stay and nothing grows out of the plant. What the others
## covered comes back with the widths (_matching_widths). Stones and pots stay whole.
static func _fewer_parts(source: Mesh) -> ArrayMesh:
	var thin := ArrayMesh.new()
	var wide := source.get_aabb().size.length() * ThinMesh.WIDE
	var triangles := _triangles(source)
	var share := KEPT_OF_LIGHT if triangles < LIGHT else KEPT
	for i in source.get_surface_count():
		var arrays := source.surface_get_arrays(i)
		var budget: float = share * arrays[Mesh.ARRAY_INDEX].size()
		_plain_balls(arrays)
		var kept := PackedInt32Array()
		var colours: Dictionary[Vector2i, Array] = {}
		var loose := 0
		for part in ThinMesh.blades(arrays):
			var look := _look_of(arrays, part)
			var solid: bool = look[1] > wide and look[0] > ThinMesh.SOLID * look[1] * look[1]
			if solid or _is_plain_ball(part):
				kept.append_array(part)
				continue
			if not colours.has(look[2]):
				colours[look[2]] = []
			colours[look[2]].append([part, look[0]])
			loose += part.size()
		var left := clampf((budget - kept.size()) / maxf(loose, 1.0), 0.0, 1.0)
		var owed := 0.0
		for colour in colours:
			owed = _keep_largest(colours[colour], left, owed, kept)
		if kept.is_empty():
			continue
		arrays[Mesh.ARRAY_INDEX] = kept
		var format: int = source.surface_get_format(i) & LevelMeshes.KEPT_FORMAT
		thin.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, format)
		thin.surface_set_material(thin.get_surface_count() - 1, source.surface_get_material(i))
	return thin


## The indices of a surface with one vertex for each place: the faces of a body do not share
## vertices in the models of the kit, and the places of the corners tell which belong together.
static func _joined(points: PackedVector3Array, index: PackedInt32Array) -> PackedInt32Array:
	var places: Dictionary[Vector3i, int] = {}
	var joined := index.duplicate()
	for i in index.size():
		var place := Vector3i((points[index[i]] * 2000.0).round())
		joined[i] = places.get_or_add(place, index[i])
	return joined


## For each vertex how much its part is a large body (0 to 1): see BODY and LARGE.
static func _bodies(arrays: Array) -> PackedFloat32Array:
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var joined := _joined(points, index)
	var whole := arrays.duplicate()
	whole[Mesh.ARRAY_INDEX] = joined
	var share: Dictionary[int, float] = {}
	var all := area(arrays)
	for part in ThinMesh.blades(whole):
		var middle := Vector3.ZERO
		for v in part:
			middle += points[v] / part.size()
		var skin := 0.0
		var volume := 0.0
		for t in range(0, part.size(), 3):
			var a := points[part[t]] - middle
			var b := points[part[t + 1]] - middle
			var c := points[part[t + 2]] - middle
			skin += (b - a).cross(c - a).length() * 0.5
			volume += a.dot(b.cross(c)) / 6.0
		var large := 0.0
		if absf(volume) > BODY * pow(skin, 1.5):
			large = smoothstep(LARGE.x, LARGE.y, skin / all)
		for v in part:
			share[v] = large
	var bodies := PackedFloat32Array()
	bodies.resize(points.size())
	for i in index.size():
		bodies[index[i]] = share[joined[i]]
	return bodies


## True for a part made by _plain_balls: eight faces that share six corners.
static func _is_plain_ball(part: PackedInt32Array) -> bool:
	var corners: Dictionary[int, bool] = {}
	for v in part:
		corners[v] = true
	return part.size() == PLAIN_BALL * 3 and corners.size() == 6


## Gives the balls of a surface eight faces, between the six corners farthest out.
static func _plain_balls(arrays: Array) -> void:
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var joined := _joined(points, index)
	var simple := PackedInt32Array()
	var taken: Dictionary[int, bool] = {}
	var whole := arrays.duplicate()
	whole[Mesh.ARRAY_INDEX] = joined
	for part in ThinMesh.blades(whole):
		if part.size() < BALL * 3:
			continue
		var ends := PackedInt32Array([part[0], part[0], part[0], part[0], part[0], part[0]])
		for v in part:
			for axis in 3:
				if points[v][axis] > points[ends[axis]][axis]:
					ends[axis] = v
				if points[v][axis] < points[ends[axis + 3]][axis]:
					ends[axis + 3] = v
		var box := Vector3.ZERO
		for axis in 3:
			box[axis] = points[ends[axis]][axis] - points[ends[axis + 3]][axis]
		var look := _look_of(arrays, part)
		var long := box[box.max_axis_index()] > BALL_LONG * box[box.min_axis_index()]
		if long or look[0] < BALL_FULL * look[1] * look[1]:
			continue
		for v in part:
			taken[v] = true
		for face in 8:
			var x := ends[0 if face & 1 else 3]
			var y := ends[1 if face & 2 else 4]
			var z := ends[2 if face & 4 else 5]
			# Engine faces turn clockwise.
			var turned := (face & 1) + (face >> 1 & 1) + (face >> 2 & 1)
			simple.append_array([x, y, z] if turned % 2 == 0 else [x, z, y])
	if taken.is_empty():
		return
	for t in range(0, index.size(), 3):
		if not taken.has(joined[t]):
			simple.append_array(index.slice(t, t + 3))
	arrays[Mesh.ARRAY_INDEX] = simple


## Of a part of a surface: its square metres, the diagonal of its box and its cell of the atlas.
static func _look_of(arrays: Array, part: PackedInt32Array) -> Array:
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var box := AABB(points[part[0]], Vector3.ZERO)
	var middle := Vector2.ZERO
	var skin := 0.0
	for t in range(0, part.size(), 3):
		var a := points[part[t]]
		var b := points[part[t + 1]]
		var c := points[part[t + 2]]
		box = box.expand(a).expand(b).expand(c)
		skin += (b - a).cross(c - a).length() * 0.5
		middle += uvs[part[t]] * 3.0 / part.size()
	return [skin, box.size.length(), Vector2i(middle * COLOURS)]


## Adds to `kept` a `share` of the triangles of `parts` ([indices, square metres], neighbours in
## a row): out of each run the largest. `owed`: indices left over from the colour before; returns
## those left for the next.
static func _keep_largest(parts: Array, share: float, owed: float, kept: PackedInt32Array) -> float:
	var best := []
	for part: Array in parts:
		owed += part[0].size() * share
		if best.is_empty() or part[1] > best[1]:
			best = part
		if owed >= best[0].size() * 0.5:
			kept.append_array(best[0])
			owed -= best[0].size()
			best = []
	return owed


static func _triangles(mesh: Mesh) -> int:
	var sum := 0
	for i in mesh.get_surface_count():
		sum += mesh.surface_get_arrays(i)[Mesh.ARRAY_INDEX].size() / 3
	return sum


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


## The paint of a plant of the kit. Plain materials cannot thin out their blades: they get a shader
## with the same look. The shaders of the kit are worn by houses and rocks too, which must not pay
## for it: only the plants wear the variant with PLANT_LEVELS.
static func _living(paint: Material) -> Material:
	if paint == null:
		return null
	if _blades.has(paint):
		return _blades[paint]
	var ready := paint as ShaderMaterial
	if ready != null and not ready.shader.code.contains(HOOK) and ready.next_pass == null:
		# The leaves of the trees always change over: they keep the paint they share.
		return ready
	var made: ShaderMaterial
	if paint is ShaderMaterial:
		made = KitSurface.copy_of(paint as ShaderMaterial)
		made.shader = _growing(made.shader)
	else:
		made = _bladed(paint as BaseMaterial3D)
	made.next_pass = _living(paint.next_pass)
	_blades[paint] = made
	# A level made out of another one brings paints that are ready.
	_blades[made] = made
	return made


## The variant of `shader` whose levels change over stem by stem; one that always does is its own.
static func _growing(shader: Shader) -> Shader:
	if not shader.code.contains(HOOK):
		return shader
	if not _shaders.has(shader):
		var made := Shader.new()
		made.code = DEFINE + shader.code
		_shaders[shader] = made
	return _shaders[shader]


static func _bladed(plain: BaseMaterial3D) -> ShaderMaterial:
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
	return made
