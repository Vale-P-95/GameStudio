## Where the grass of a land stands and how thick, for LightInMatter: one byte per square metre,
## 0 on roads, clearings and steep banks. The blades and the ground under them look in it for the
## grass between them and the sun, so both see the same edges. Read once, when the land is built.
class_name MeadowMap
extends RefCounted

## Square metres of blade over a square metre of ground at a full pixel; the same number is in
## meadow_light.gdshaderinc.
const MOST_AREA := 2.5
## Slope of the ground (height of its normal) where the grass begins and where it is full, and
## strength of the paint where it begins to thin out: those of LandGround.grows_grass.
const FLAT := Vector2(0.80, 0.93)
const PAINT_FROM := 0.05
## The same slopes on the turf of a hill (`turf_hill`), that holds on steeper banks.
const TURF_FLAT := Vector2(0.60, 0.78)
## Patches are fewer below this share of grass (GrassRing: a patch stands if its lot < 1.4 share).
const CROWDED := 1.4
## Steps of the tables: height of the grass and blade area by clump.
const STEPS := 255
## How far the lot of a patch moves its kind along the list (GrassRing).
const KIND_SPREAD := 0.125
## Bits of the control map of Terrain3D: painted by hand or by slope, and strength of the paint.
const AUTO_BIT := 1
const BLEND_SHIFT := 14

var texture: ImageTexture
## Distances from the eye (m) between which the ground stops being the soil under the blades and
## becomes the picture of a meadow (its `meadow_color`): from the end of the finest ring to that of
## the next. It carries no shade of its own past there, or the grass would stand in a dark disc.
var soil_seen := Vector2(13.0, 54.0)
## Hill of thick turf: x, z and radius (m). To be set before `read_ground`.
var turf_hill := Vector3.ZERO

var _size := 1
var _tops := PackedFloat32Array()
var _areas := PackedFloat32Array()
var _clumps := FastNoiseLite.new()


## `rings` is the `grass_rings` block of the dressing file. The finest ring says how thick the
## meadow is: the others stand for the same grass from farther away.
func _init(rings: Array, land_size: float) -> void:
	_size = int(land_size)
	var meadows := rings.filter(
		func(spec: Dictionary) -> bool:
			return not spec.get("litter", false) and not spec.get("reeds", false)
	)
	if meadows.is_empty():
		_tops.resize(STEPS + 1)
		_areas.resize(STEPS + 1)
		return
	var spec: Dictionary = meadows[0]
	var next: Dictionary = meadows[mini(1, meadows.size() - 1)]
	if spec.has("fade_out") and next.has("fade_out"):
		soil_seen = Vector2(float(spec["fade_out"][0]), float(next["fade_out"][1]))
	_clumps.seed = int(spec.get("seed", 1))
	_clumps.frequency = 1.0 / float(spec.get("clump_metres", 14.0))
	_measure(spec)


## Height (m) of the top of the grass around a patch, whatever kind the patch itself is.
func top(clump: float, share: float) -> float:
	return _tops[clampi(roundi(clump * STEPS), 0, STEPS)] * (0.45 + 0.55 * share)


## Square metres of blade over a square metre of ground.
func area(clump: float, share: float) -> float:
	var size := 0.45 + 0.55 * share
	return (
		_areas[clampi(roundi(clump * STEPS), 0, STEPS)] * size * size * minf(share * CROWDED, 1.0)
	)


## Hands the map to a material that includes meadow_light.
func dress(material: ShaderMaterial) -> void:
	material.set_shader_parameter("meadow_map", texture)
	material.set_shader_parameter("meadow_size", float(_size))


## Reads the painted ground of the land. `discs` are the round places without grass, as [centre
## (Vector2), radius (m), share of the radius that is wholly bare]; no grass below `shore` (m).
func read_ground(data: Terrain3DData, discs: Array, shore: float) -> void:
	var regions := data.get_region_locations()
	var pieces: Array[Image] = []
	pieces.resize(regions.size())
	var work := func(i: int) -> void:
		pieces[i] = _read_region(data.get_region(regions[i]), regions[i], shore)
	# Each region is read on its own: no worker touches what another writes.
	var task := WorkerThreadPool.add_group_task(work, regions.size(), -1, true)
	WorkerThreadPool.wait_for_group_task_completion(task)
	var image := Image.create_empty(_size, _size, false, Image.FORMAT_R8)
	for i in regions.size():
		var piece := pieces[i]
		image.blit_rect(
			piece,
			Rect2i(Vector2i.ZERO, piece.get_size()),
			regions[i] * piece.get_width() + Vector2i.ONE * (_size / 2)
		)
	for disc: Array in discs:
		_clear_disc(image, disc[0], disc[1], disc[2])
	set_image(image)


func set_image(image: Image) -> void:
	texture = ImageTexture.create_from_image(image)


## Height and thickness of the grass for every clump: GrassRing walks down the list of the kinds
## as the clump grows and mixes neighbours a little.
func _measure(spec: Dictionary) -> void:
	var kinds: Array = spec["kinds"]
	var limits: Array = spec["scale"]
	var low := float(limits[0])
	var high := float(limits[1])
	var patches := float(spec["per_cell"]) / float(spec["cell"]) ** 2
	for step in STEPS + 1:
		var clump := float(step) / STEPS
		var grown := 0.75 + 0.5 * clump
		var tall := 0.0
		var wide := 0.0
		for i in 9:
			var at := clump + KIND_SPREAD * (i / 4.0 - 1.0)
			var kind := clampi(int(at * kinds.size()), 0, kinds.size() - 1)
			var stand := GrassMeshes.stand(String(kinds[kind]))
			tall += stand.x / 9.0
			wide += stand.y / 9.0
		_tops.append(tall * grown * (low + high) * 0.5)
		var square := (low * low + low * high + high * high) / 3.0
		_areas.append(wide * grown * grown * square * patches)


## Slopes where grass begins and where it is full, at one spot of the land.
static func flat_at(x: float, z: float, hill: Vector3) -> Vector2:
	if hill.z <= 0.0 or Vector2(x - hill.x, z - hill.y).length() > hill.z:
		return FLAT
	return TURF_FLAT


## The grass of one region of the terrain, a pixel per metre. The same rules as
## LandGround.grows_grass, on whole maps: asking the terrain point by point takes half a minute.
func _read_region(region: Terrain3DRegion, at: Vector2i, shore: float) -> Image:
	var controls := region.control_map.get_data().to_int32_array()
	var heights := region.height_map.get_data().to_float32_array()
	var side := region.control_map.get_width()
	var noise := FastNoiseLite.new()
	noise.seed = _clumps.seed
	noise.frequency = _clumps.frequency
	noise.offset = Vector3(at.x * side, at.y * side, 0.0)
	var clumps := noise.get_image(side, side, false, false, false).get_data()
	# Bytes of a full pixel by clump, before the share of the grass.
	var full := PackedFloat32Array()
	for wide in _areas:
		full.append(wide / MOST_AREA * 255.0)
	# Rise per metre, squared, of the two slopes.
	var steep := 1.0 / (FLAT.x * FLAT.x) - 1.0
	var level := 1.0 / (FLAT.y * FLAT.y) - 1.0
	var bytes := PackedByteArray()
	bytes.resize(side * side)
	for y in side:
		var row := y * side
		var below := side if y < side - 1 else -side
		for x in side:
			var i := row + x
			var height := heights[i]
			var control := controls[i]
			var share := 1.0
			if not control & AUTO_BIT:
				var paint := ((control >> BLEND_SHIFT) & 0xFF) / 255.0
				if paint >= LandGround.GRASS_PAINT_LIMIT:
					continue
				share = 1.0 - smoothstep(PAINT_FROM, LandGround.GRASS_PAINT_LIMIT, paint)
			if height < shore:
				continue
			var rise_x := heights[i + 1 if x < side - 1 else i - 1] - height
			var rise_z := heights[i + below] - height
			var slope := rise_x * rise_x + rise_z * rise_z
			if slope > level:
				var flat := flat_at(at.x * side + x, at.y * side + y, turf_hill)
				if slope >= steep and flat == FLAT:
					continue
				share *= smoothstep(flat.x, flat.y, 1.0 / sqrt(1.0 + slope))
				if share <= 0.0:
					continue
			var size := 0.45 + 0.55 * share
			var value := full[clumps[i]] * size * size
			if share * CROWDED < 1.0:
				value *= share * CROWDED
			bytes[i] = mini(int(value), 255)
	return Image.create_from_data(side, side, false, Image.FORMAT_R8, bytes)


func _clear_disc(image: Image, centre: Vector2, radius: float, bare: float) -> void:
	var middle := centre + Vector2.ONE * (_size / 2)
	var low := Vector2i((middle - Vector2.ONE * radius).floor()).clamp(
		Vector2i.ZERO, Vector2i.ONE * _size
	)
	var high := Vector2i((middle + Vector2.ONE * radius).ceil() + Vector2.ONE).clamp(
		Vector2i.ZERO, Vector2i.ONE * _size
	)
	for y in range(low.y, high.y):
		for x in range(low.x, high.x):
			var share := smoothstep(radius * bare, radius, middle.distance_to(Vector2(x, y)))
			if share < 1.0:
				image.set_pixel(x, y, image.get_pixel(x, y) * share)
