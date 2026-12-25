## The ground at the edge of the water of the marsh, by what the water does there:
## - the Slow drags its stones along: dark pebbles lie on its bed and as high as its floods reach;
## - the waves of the lake wash the mud off the open shores; where reeds stand the mud stays;
## - the still pools draw back in summer: the rim they leave, and the hollows that dried up whole,
##   crack into plates.
## Everything else keeps its turf. Numbers in the `margins` block of the dressing
## file; a land without the block is not touched.
class_name MarshMargins
extends RefCounted

const LAYER_CRACKED := 3
const LAYER_PEBBLES := 4
## Ways in which a vertex looks for the water of its pool.
const LOOKS := 8
## Same noise as the reed beds of LandGround: stones only where no reeds stand.
const REED_SEED := 909
const REED_FREQUENCY := 0.03


## Paints the margins. `rules` is the dressing file: `margins` holds detail (strength of the fine
## grass drawing, 0-1), stream (half width and flood height, m), lake (depth and
## height of the washed band, m), pool (height of the cracked rim and
## how far its water may be, m), dried (size of a hollow, m, share 0-1 and height, m).
static func paint(
	ground: LandGround, terrain: Terrain3D, layout: StillmereLayout, rules: Dictionary
) -> void:
	var spec: Dictionary = rules.get("margins", {})
	if spec.is_empty() or not layout.has_water():
		return
	# The fine detail drawn over every layer is grass: on stones and mud it must be faint.
	terrain.material.set_shader_param("detail_strength", float(spec["detail"]))
	var margins := Margins.new(terrain, layout, spec)
	for region: Terrain3DRegion in terrain.data.get_regions_active():
		var corner := region.location * terrain.region_size
		var heights := region.height_map.get_data().to_float32_array()
		var side := region.height_map.get_width()
		for z in side:
			for x in side:
				var over := heights[z * side + x] - margins.water
				if over > margins.highest or over < margins.lowest:
					continue
				var at := corner + Vector2i(x, z)
				var stones := margins.stones(at, over)
				if stones > 0.04:
					ground.paint_point(at, LAYER_PEBBLES, stones)
					continue
				var plates := margins.plates(at, over)
				if plates > 0.04:
					ground.paint_point(at, LAYER_CRACKED, plates)


## What is known of the water while the ground is painted.
class Margins:
	var water: float
	var highest: float
	var lowest: float

	var _terrain: Terrain3D
	var _stream: Array
	var _lake: Dictionary
	var _stream_spec: Dictionary
	var _lake_spec: Dictionary
	var _pool: Dictionary
	var _dried: Dictionary
	var _reeds := FastNoiseLite.new()
	var _hollows := FastNoiseLite.new()
	var _ragged := FastNoiseLite.new()

	func _init(terrain: Terrain3D, layout: StillmereLayout, spec: Dictionary) -> void:
		_terrain = terrain
		water = layout.water_level()
		_stream = layout.data.get("stream", {}).get("pts", [])
		_lake = layout.data.get("lake", {})
		_stream_spec = spec["stream"]
		_lake_spec = spec["lake"]
		_pool = spec["pool"]
		_dried = spec["dried"]
		highest = maxf(float(_stream_spec["flood"]), float(_lake_spec["height"]))
		highest = maxf(highest, maxf(float(_pool["height"]), float(_dried["height"])))
		lowest = -maxf(float(_stream_spec["depth"]), float(_lake_spec["depth"]))
		_reeds.seed = REED_SEED
		_reeds.frequency = REED_FREQUENCY
		_hollows.seed = 1212
		_hollows.frequency = 1.0 / float(_dried["metres"])
		_ragged.seed = 77
		_ragged.frequency = 0.23

	## Pebbles (0-1) at a vertex that lies `over` the water.
	func stones(at: Vector2i, over: float) -> float:
		var worn := _ragged.get_noise_2d(at.x, at.y)
		var here := 0.0
		var wide := float(_stream_spec["half_width"])
		var away := _to_stream(at) + worn * 3.0
		if away < wide + 2.5:
			here = 1.0 - smoothstep(wide, wide + 2.5, away)
			var flood := float(_stream_spec["flood"])
			here *= 1.0 - smoothstep(flood * 0.5, flood, over + worn * 0.12)
		var ring := _to_lake(at)
		if absf(ring) < 0.14:
			var top := float(_lake_spec["height"])
			var open := 1.0 - smoothstep(-0.05, 0.12, _reeds.get_noise_2d(at.x, at.y))
			open *= 1.0 - smoothstep(top * 0.5, top, over + worn * 0.10)
			open *= 1.0 - smoothstep(0.10, 0.14, absf(ring))
			here = maxf(here, open)
		return here

	## Cracked mud (0-1): the rim of a pool, or a hollow that dried up whole.
	func plates(at: Vector2i, over: float) -> float:
		var worn := _ragged.get_noise_2d(at.x, at.y)
		var share := 1.0 - 2.0 * float(_dried["share"])
		var hollow := _hollows.get_noise_2d(at.x, at.y) * 2.0
		var dry := smoothstep(share, share + 0.22, hollow + worn * 0.25)
		var ceiling := float(_dried["height"])
		dry *= 1.0 - smoothstep(ceiling * 0.8, ceiling, over)
		dry *= smoothstep(-0.05, 0.02, over)
		var top := float(_pool["height"])
		var rim := 1.0 - smoothstep(top * 0.45, top, over + worn * 0.14)
		rim *= smoothstep(-0.16, -0.04, over)
		if rim > dry and _to_lake(at) > 0.14 and _has_water_near(at):
			return rim
		return dry if _to_lake(at) > 0.14 else 0.0

	func _has_water_near(at: Vector2i) -> bool:
		var reach := float(_pool["reach"])
		for i in LOOKS:
			var look := Vector2(at) + Vector2.from_angle(TAU * i / LOOKS) * reach
			var height := _terrain.data.get_height(Vector3(roundf(look.x), 0.0, roundf(look.y)))
			if is_finite(height) and height < water - 0.05:
				return true
		return false

	## Metres from the middle of the stream.
	func _to_stream(at: Vector2i) -> float:
		var least := INF
		var spot := Vector2(at)
		for i in _stream.size() - 1:
			var a := Vector2(float(_stream[i][0]), float(_stream[i][1]))
			var b := Vector2(float(_stream[i + 1][0]), float(_stream[i + 1][1]))
			var on := Geometry2D.get_closest_point_to_segment(spot, a, b)
			least = minf(least, spot.distance_squared_to(on))
		return sqrt(least)

	## How far out of the lake ellipse (0 on its line, in shares of its size), INF without a lake.
	func _to_lake(at: Vector2i) -> float:
		if _lake.is_empty():
			return INF
		var out := Vector2(at) - Vector2(float(_lake["c"][0]), float(_lake["c"][1]))
		return (out / Vector2(float(_lake["a"]), float(_lake["b"]))).length() - 1.0
