## The lowest of the Eight Vales, built at runtime from `eight_vales_layout.json`
## (design/levels/eight-vales/eight-vales-level-design.md): the bamboo gorge with its jade pool,
## the two waterfalls and the red bridge, the rice terraces and the village on eleven shelves above
## the sea of clouds. It reuses the generic parts of StillmereWorld.
class_name EightValesWorld
extends StillmereWorld

const DATA_DIR := "res://src/levels/eight_vales/data/"
const PEOPLE_PATH := DATA_DIR + "eight_vales_people.json"
const OBJECTS_PATH := DATA_DIR + "eight_vales_objects.json"
const FAR_PATH := DATA_DIR + "eight_vales_far.json"
const ROOMS_PATH := DATA_DIR + "eight_vales_rooms.json"
const LEDGES_PATH := DATA_DIR + "eight_vales_ledges.json"
const WedgeRescue := preload("res://src/levels/eight_vales/wedge_rescue.gd")
const RESCUE_PATH := DATA_DIR + "eight_vales_rescue.json"
const ASSET_DIR := "res://assets/art/3d/environments/eight_vales/"
## Index of the ground layers in `_terrain_layers`.
const LAYER_SLATE := 1
const LAYER_PATH := 2
const LAYER_STONE := 3
const LAYER_MUD := 4
## Half width of the painted band and of its soft border, by path kind (m).
const PAINTED_PATHS := {"road": [1.5, 1.8], "trail": [0.7, 1.1], "street": [1.3, 0.8]}
## The steep sides of the trails: how far from the middle they are looked for (m), and how steep
## (rise over run).
const SIDE_REACH := 5.0
const SIDE_SLOPE := 0.65
const WALL_SLOPE := 0.8
## The knolls west of the village (x, z, m) whose bare rock pierces the sculpted walls, and the drop
## to the next point (m) from which their ground is all turf, and all slate.
const BARE_KNOLL := Rect2i(-52, -27, 23, 24)
const KNOLL_TURF := 0.35
const KNOLL_ROCK := 0.75
## The tone of its slate runs between these, as the folds of the sculpted wall do. Its leaves are
## drawn finer than on the great slopes (percent, as Terrain3D counts it).
const KNOLL_TONES: Array[Color] = [Color(0.64, 0.66, 0.78), Color(0.90, 0.91, 1.0)]
const KNOLL_SCALE := -60.0
## How far from the lip of a fall its spray keeps the rock bare (m), and from which drop to the next
## metre of ground: the flat shelves keep their turf.
const SPRAY_REACH := 7.0
const SPRAY_DROP := 0.7
## Half the width of the hewn wall behind a fall (m).
const FALL_WALL := 4.0
const GRAIN := 0.1
const GROUND_NORMAL_DEPTH := 0.9
const THEME := "res://audio/music/mus_eight_vales_theme_01.ogg"
const WIND_BED := "res://audio/ambience/amb_eight_vales_01.ogg"
const FALL_BED := "res://audio/ambience/amb_cedar_gorge_01.ogg"
const BROOK_BED := "res://audio/ambience/amb_brook_pools_%02d.ogg"
## One point of the brook out of this many has its sound.
const BROOK_SOUND_STEP := 3
## Pieces of sculpted rock by place (gen_rock.py).
const ROCK_TILES := {"gorge": 4, "edge": 6, "crag": 5}
## The walls wear the slate of the plate, the same that shows on the steep ground around them.
const ROCK_LOOK := {
	"rock": "vales_cliff",
	"rock_metres": 7.0,
	"rock_depth": 0.32,
	"rock_hue": 0.4,
	"crease_light": 0.74,
	"rock_tint": Vector3(1.00, 1.05, 1.36),
	"moss_gain": 0.06,
	"moss_metres": 5.0,
	"moss_light": Color("#84B162"),
	"moss_deep": Color("#4B7F41"),
	"ink_color": Color("#2C3048"),
}
## The walls and stairs of the village are cut from the same slate: the stone of the building kit
## comes out olive without this.
const STONE_TINT := Vector3(0.96, 1.0, 1.38)
## The loose rocks of the kit were painted brown: they fell from these walls too.
const KIT_ROCKS: Array[String] = [
	"mountain_gorge_rock_a", "mountain_gorge_rock_b", "mountain_ford_stone"
]
const KIT_ROCK_TINT := Color(0.95, 1.05, 1.24)
## Water of the vale: jade in the pool, clear and quick in the stream.
const POOL_LOOK := {
	"deep_color": Color("#04697E"),
	"shallow_color": Color("#1FBCA6"),
	"foam_color": Color("#F2FBF6"),
	"depth_fade": 3.4,
	"alpha_shallow": 0.18,
	"alpha_deep": 0.76,
	"sky_shine": 0.18,
	"foam_distance": 0.24,
	"foam_bands": 3.0,
	"wave_scale": 0.16,
	"wave_strength": 0.42,
	"fresnel_strength": 0.10,
	"fresnel_color": Color("#BFE6E4"),
	"reflection_strength": 0.8,
}
const STREAM_LOOK := {
	"water_color": Color("#1C7F86"),
	"light_color": Color("#7FD8CC"),
	"foam_color": Color("#F4FBF8"),
	"flow_speed": 0.9,
	"mirror": 0.5,
	"clearness": 0.8,
	"threads": 0.45,
}
const DECK_THICKNESS := 0.16
const BROOK_WIDTH := 1.9
const SHELF_WIDTH := 4.6
## Side of a square of the pool mesh, and how far it runs under the shore (m).
const POOL_CELL := 0.75
const POOL_UNDER := 0.5
## Where the pool runs out into the river (m from its middle): its sheet goes on there, and between
## these two distances it sinks under the ribbon of the river.
const POOL_OUTLET := Rect2(-5.5, 6.0, 12.0, 14.0)
const POOL_SINKS := Vector2(14.0, 18.0)
## The arcs of colours in the spray of the two falls, radius in metres.
const RAINBOWS: Array[float] = [6.5, 8.0]
const CLOUD_LEVEL := 24.0

var objects: ObjectPlacer

## Surface and own material of each rock of the kit turned to slate.
var _kit_paint: Dictionary[Mesh, Array] = {}
var _rescue_data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(RESCUE_PATH))
var _rescue := WedgeRescue.new(_rescue_data)


func _init() -> void:
	# As in Cedar Deep: the walls of the gorge close the view, and a shorter reach is lighter.
	shadow_filter = RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM
	shadow_distance = 140.0
	layout_path = DATA_DIR + "eight_vales_layout.json"
	heightmap_path = DATA_DIR + "eight_vales_height.r16"
	lighting_path = DATA_DIR + "eight_vales_light_presets.json"
	dressing_path = DATA_DIR + "eight_vales_dressing.json"
	landing_path = ""
	spawn_poi = "V01"
	start_preset = "vale_morning"
	ground_plate = "eight_vales"
	stone_tint = STONE_TINT
	terrain_detail = "res://assets/art/environments/terrain/detail/terrain_hill_detail.png"
	ground.painted_paths = PAINTED_PATHS
	ground.path_layer = LAYER_PATH
	ground.bare_layers = [LAYER_STONE, LAYER_MUD]


## Turf, slate on the steep ground, river gravel on beds and paths, slabs in the village, mud of the
## rice: painted from the plate of the land (tools/art/ground_plates/eight_vales.json).
func _terrain_layers() -> Array:
	return [
		["terrace", Color("#7F9A4E")],
		["slate", Color("#6C7FA3")],
		["gravel", Color("#8E8778")],
		["hp_paving", Color("#B0A890")],
		["mud", Color("#5C5638")],
	]


## The leaves of the slate and the slabs of the village are longer than the step of the ground:
## turned at every point, as the turf is against repeats, they would melt into each other.
func _build_terrain() -> void:
	super._build_terrain()
	for i: int in [LAYER_SLATE, LAYER_STONE]:
		var asset := terrain.assets.get_texture_asset(i)
		asset.detiling_rotation = 0.0
		asset.detiling_shift = 0.0
	# The grain of the old photographic ground would cover the painted strokes.
	terrain.material.set_shader_param("detail_strength", GRAIN)
	TerrainQuality.sides_by_face(terrain)
	_hollow_beside_the_falls()


## The hewn wall behind a fall stands a metre behind the ground on both sides of the water, and the
## squares of the ground came out through it: there the cliff steps back one metre. Under the water
## nothing moves, or the stream would fall too soon.
func _hollow_beside_the_falls() -> void:
	for fall: Dictionary in layout.data["falls"]:
		var half := float(fall["width"]) * 0.5
		var middle := (float(fall["top"]) + float(fall["foot"])) * 0.5
		var x := roundf(float(fall["x"]) - FALL_WALL)
		while x <= float(fall["x"]) + FALL_WALL:
			if absf(x - float(fall["x"])) > half:
				_step_back(x, float(fall["z"]), middle)
			x += 1.0
	terrain.data.update_maps(Terrain3DRegion.TYPE_HEIGHT)


## Lowers to the foot the last point above `middle` of the column `x`, near the lip at `z`.
func _step_back(x: float, z: float, middle: float) -> void:
	for ahead: int in [2, 1, 0, -1, -2]:
		var row := z + ahead
		if height_at(x, row) > middle:
			var foot := height_at(x, row + 2.0)
			terrain.data.set_height(Vector3(x, 0.0, row), foot)
			terrain.data.set_height(Vector3(x, 0.0, row + 1.0), foot)
			return


func _make_terrain_assets() -> Terrain3DAssets:
	var assets := super._make_terrain_assets()
	for i in assets.get_texture_count():
		var asset: Terrain3DTextureAsset = assets.get_texture_asset(i)
		asset.normal_depth = GROUND_NORMAL_DEPTH
	return assets


func _paint_ground() -> void:
	var data := layout.data
	for row: Array in data["lines"]["rice_rows"]:
		ground.paint_line(row, 0.35, 0.35, LAYER_MUD)
	# The whole of every field is mud under water: no meadow grows in it.
	for lip: Array in data["lines"]["rice_lips"]:
		var field := RiceBanks.field_of(lip, height_at)
		var far: PackedVector2Array = field["far"]
		far.reverse()
		var shape: Array = []
		for spot: Vector2 in (field["near"] as PackedVector2Array) + far:
			shape.append([spot.x, spot.y])
		ground.paint_area(shape, LAYER_MUD)
	ground.paint_line(data["river"]["pts"], float(data["river"]["width_m"]) * 0.5, 1.4, LAYER_PATH)
	ground.paint_line(data["outflow"], 3.2, 2.0, LAYER_PATH)
	ground.paint_line(data["brook"], BROOK_WIDTH * 0.6, 0.8, LAYER_PATH)
	var pool: Dictionary = data["pool"]
	ground.paint_line([pool["c"], pool["c"]], float(pool["a"]), 2.0, LAYER_PATH)
	ground.paint_paths()
	_turf_on_the_steep_sides()
	_turf_behind_the_walls()
	_slate_behind_the_falls()
	_slate_on_the_knoll()
	for spot: Array in data["paved"]:
		var at := [spot[0], spot[1]]
		ground.paint_line([at, at], float(spot[2]), float(spot[3]), LAYER_STONE)
	ground.paint_line(data["paths"]["village_street"]["pts"], 1.4, 0.7, LAYER_STONE)
	ground.paint_line(data["paths"]["shop_lane"]["pts"], 1.2, 0.7, LAYER_STONE)


## Gravel does not lie on a steep side: where a trail runs along one, turf holds the earth and joins
## the moss of the sculpted rock beside it, as on the top of the cliff of the plate.
func _turf_on_the_steep_sides() -> void:
	for path: Dictionary in layout.paths().values():
		if not PAINTED_PATHS.has(path["kind"]):
			continue
		var line := PackedVector2Array()
		for point: Array in path["pts"]:
			line.append(Vector2(float(point[0]), float(point[1])))
		for i in line.size() - 1:
			var low := (line[i].min(line[i + 1]) - Vector2.ONE * SIDE_REACH).floor()
			var high := (line[i].max(line[i + 1]) + Vector2.ONE * SIDE_REACH).ceil()
			for x in range(int(low.x), int(high.x) + 1):
				for z in range(int(low.y), int(high.y) + 1):
					var at := Vector2(x, z)
					var near := Geometry2D.get_closest_point_to_segment(at, line[i], line[i + 1])
					if at.distance_to(near) < SIDE_REACH and _slope_at(at) > SIDE_SLOPE:
						_lay_turf(at)


## Where the sculpted walls stand, the steep ground behind them comes out here and there over their
## top: it wears the turf of the top of a cliff, so it joins their moss.
func _turf_behind_the_walls() -> void:
	for area: Array in LandDressing.load_rules(dressing_path)["cliffs"]["skip"]:
		for x in range(int(area[0]), int(area[1]) + 1):
			for z in range(int(area[2]), int(area[3]) + 1):
				if _slope_at(Vector2(x, z)) > WALL_SLOPE:
					_lay_turf(Vector2(x, z))


## Beside and behind a fall the spray leaves bare slate. The steps there are so tall that one square
## of ground covers metres of height: turf and rock by turns drew a chessboard on the cliff.
func _slate_behind_the_falls() -> void:
	for fall: Dictionary in layout.data["falls"]:
		var lip := Vector2(float(fall["x"]), float(fall["z"]))
		var reach := Vector2(float(fall["width"]) * 0.5, 0.0) + Vector2.ONE * SPRAY_REACH
		for x in range(int(lip.x - reach.x), int(lip.x + reach.x) + 1):
			for z in range(int(lip.y - reach.y), int(lip.y + reach.y) + 1):
				if _drop_at(Vector2(x, z)) > SPRAY_DROP:
					_lay(Vector2(x, z), LAYER_SLATE, 0.0)
					terrain.data.set_color(Vector3(x, 0.0, z), KNOLL_TONES[0])
					terrain.data.set_control_scale(Vector3(x, 0.0, z), KNOLL_SCALE)


## The knoll is the same rock as the wall that wraps it: slate on every side that falls away, turf
## only where earth can lie.
func _slate_on_the_knoll() -> void:
	var folds := FastNoiseLite.new()
	folds.seed = 5
	folds.frequency = 0.28
	for x in range(BARE_KNOLL.position.x, BARE_KNOLL.end.x):
		for z in range(BARE_KNOLL.position.y, BARE_KNOLL.end.y):
			var drop := _drop_at(Vector2(x, z))
			if drop <= KNOLL_TURF:
				continue
			# Tongues of moss come down the sides, as on the wall.
			var tongue := smoothstep(0.15, 0.35, folds.get_noise_2d(x + 90.0, z))
			var turf := maxf(1.0 - smoothstep(KNOLL_TURF, KNOLL_ROCK, drop), tongue)
			_lay(Vector2(x, z), LAYER_SLATE, turf)
			var tone := smoothstep(-0.35, 0.35, folds.get_noise_2d(x, z))
			var spot := Vector3(x, 0.0, z)
			var paint := KNOLL_TONES[0].lerp(KNOLL_TONES[1], tone).lerp(Color.WHITE, turf)
			terrain.data.set_color(spot, paint)
			terrain.data.set_control_scale(spot, KNOLL_SCALE)
	terrain.data.update_maps(Terrain3DRegion.TYPE_COLOR)


func _lay_turf(at: Vector2) -> void:
	_lay(at, 0, 0.0)


## One layer at a point of the ground, with a share of `turf` (0-1) over it.
func _lay(at: Vector2, layer: int, turf: float) -> void:
	var spot := Vector3(at.x, 0.0, at.y)
	if not terrain.data.has_regionp(spot):
		return
	terrain.data.set_control_auto(spot, false)
	terrain.data.set_control_base_id(spot, layer)
	terrain.data.set_control_overlay_id(spot, 0)
	terrain.data.set_control_blend(spot, turf)


## Rise over run of the ground, on two metres.
func _slope_at(at: Vector2) -> float:
	var east := height_at(at.x + 1.0, at.y) - height_at(at.x - 1.0, at.y)
	var south := height_at(at.x, at.y + 1.0) - height_at(at.x, at.y - 1.0)
	return Vector2(east, south).length() * 0.5


## How far the ground falls or climbs to the steepest of the four points beside this one (m): unlike
## a slope across it, it sees both sides of a crest.
func _drop_at(at: Vector2) -> float:
	var here := height_at(at.x, at.y)
	var drop := 0.0
	for way: Vector2 in [Vector2.RIGHT, Vector2.LEFT, Vector2.DOWN, Vector2.UP]:
		drop = maxf(drop, absf(height_at(at.x + way.x, at.y + way.y) - here))
	return drop


func _build_level_content() -> void:
	_turn_kit_rocks_to_slate()
	# The barrels, gardens and tools of the villages are the ones of the Hollow Plains kit.
	var kinds := ObjectPlacer.load_kinds(HollowPlainsWorld.OBJECTS_PATH)
	kinds.merge(ObjectPlacer.load_kinds(OBJECTS_PATH), true)
	objects = ObjectPlacer.new()
	objects.name = "Objects"
	add_child(objects)
	var ledges: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(LEDGES_PATH))
	objects.build(layout.data["objects"] + ledges["objects"], kinds, height_at)
	VillageLights.build(objects, layout.data, height_at)
	var walls := GorgeWalls.new()
	walls.name = "RockWalls"
	walls.use(ASSET_DIR + "vale_rock_walls/", ROCK_TILES, DATA_DIR + "eight_vales_boulders.json")
	add_child(walls)
	var look := ROCK_LOOK.duplicate()
	# The moss is the turf itself, so that no seam shows where rock and ground meet.
	look["moss_albedo"] = load(GroundPlates.path(ground_plate, "terrace", "albedo"))
	walls.build(ground.patches(), look)
	# Steep ground hides behind the sculpted walls, which cast its shadow already.
	terrain.cast_shadows = RenderingServer.SHADOW_CASTING_SETTING_OFF
	var horizon := HighHorizon.new()
	horizon.name = "HighHorizon"
	horizon.setup(CLOUD_LEVEL)
	add_child(horizon)
	horizon.add_spires(LandDressing.load_rules(FAR_PATH), CLOUD_LEVEL, look["moss_albedo"])
	_build_decks()
	_build_plugs()
	_build_streams()
	_build_pool()
	var banks := RiceBanks.new()
	banks.name = "RiceBanks"
	banks.setup(layout.data["lines"]["rice_lips"], height_at, ground.patches())
	add_child(banks)
	var props := ValeProps.new()
	props.name = "ValeProps"
	add_child(props)
	props.setup({}, height_at)
	VillageLife.build(self, PEOPLE_PATH, height_at)
	_add_sounds()


## The kit keeps one mesh per piece for the whole game, and the Narrows use the same rocks: they
## get their own paint back when this land is left.
func _turn_kit_rocks_to_slate() -> void:
	for piece in KIT_ROCKS:
		for level in KitLibrary.LOD_SUFFIXES.size():
			var mesh := KitLibrary.mesh(piece, level)
			if mesh == null or _kit_paint.has(mesh):
				continue
			for i in mesh.get_surface_count():
				var paint := mesh.surface_get_material(i) as ShaderMaterial
				if paint != null and paint.resource_name == KitLibrary.SOLID_MATERIAL:
					_kit_paint[mesh] = [i, paint]
					mesh.surface_set_material(i, KitSurface.tinted(paint, KIT_ROCK_TINT))


func _exit_tree() -> void:
	super._exit_tree()
	for mesh in _kit_paint:
		mesh.surface_set_material(_kit_paint[mesh][0], _kit_paint[mesh][1])
	_kit_paint.clear()


## The houses of the village with a furnished inside, each with its doors in meta "doors".
func _furnished_houses() -> Array[Node3D]:
	return HouseRooms.furnish(objects, ROOMS_PATH)


## Unseen floors where the pieces and the ground do not meet: ford, ledges, sills of stairs and
## bridges. The hero cannot step up, so every walk is one surface.
func _build_decks() -> void:
	var body := StaticBody3D.new()
	body.name = "Decks"
	body.collision_layer = ObjectPlacer.LAYER_WORLD
	add_child(body)
	for deck: Array in layout.data["decks"]:
		for i in range(1, deck.size() - 1):
			var from := Vector3(deck[i][0], deck[i][1], deck[i][2])
			var to := Vector3(deck[i + 1][0], deck[i + 1][1], deck[i + 1][2])
			var way := to - from
			var plank := BoxShape3D.new()
			plank.size = Vector3(float(deck[0]), DECK_THICKNESS, way.length())
			var part := CollisionShape3D.new()
			part.shape = plank
			var turn := Basis.looking_at(way.normalized())
			var middle := (from + to) * 0.5 - turn.y * DECK_THICKNESS * 0.5
			part.transform = Transform3D(turn, middle)
			body.add_child(part)


## Unseen blocks in the pits of the rock walls where a floor holds the hero but no jump leaves.
func _build_plugs() -> void:
	var body := StaticBody3D.new()
	body.name = "Plugs"
	body.collision_layer = ObjectPlacer.LAYER_WORLD
	add_child(body)
	for plug: Dictionary in _rescue_data["plugs"]:
		var box := BoxShape3D.new()
		box.size = Vector3(plug["size"][0], plug["size"][1], plug["size"][2])
		var part := CollisionShape3D.new()
		part.shape = box
		part.position = Vector3(plug["top"][0], plug["top"][1] - box.size.y * 0.5, plug["top"][2])
		body.add_child(part)


func _build_streams() -> void:
	var data := layout.data
	var river: Dictionary = data["river"]
	var courses := {
		"River": [river["pts"], float(river["width_m"])],
		"ShelfStream": [data["shelf_stream"], SHELF_WIDTH],
		"Outflow": [data["outflow"], SHELF_WIDTH],
		"Brook": [data["brook"], BROOK_WIDTH],
	}
	for course: String in courses:
		var stream := Brook.new()
		stream.name = course
		stream.setup(courses[course][0], float(courses[course][1]), height_at, STREAM_LOOK)
		add_child(stream)
		ground.run_water(stream)
	var falls: Array = data["falls"]
	for i in falls.size():
		var spec: Dictionary = falls[i]
		var top := float(spec["top"]) + Brook.DEPTH
		var fall := Waterfall.new()
		fall.name = "Waterfall%d" % i
		fall.position = Vector3(float(spec["x"]), top, float(spec["z"]))
		fall.throw = float(spec.get("throw", Waterfall.THROW))
		fall.setup(float(spec["width"]), top - float(spec["foot"]), RAINBOWS[i])
		add_child(fall)
	for spec: Dictionary in data.get("spouts", []):
		var jet := Waterfall.new()
		jet.name = "Spout"
		jet.lip = 0.12
		jet.throw = float(spec["throw"])
		jet.position = Vector3(float(spec["x"]), float(spec["y"]), float(spec["z"]))
		jet.rotation_degrees.y = float(spec["yaw"])
		jet.setup(float(spec["width"]), float(spec["drop"]), 0.0, false)
		add_child(jet)


## The pool is a sheet of its own, at its own level: squares wherever the ground is under water.
func _build_pool() -> void:
	var pool: Dictionary = layout.data["pool"]
	var level := float(pool["y"])
	var reach := Vector2(float(pool["a"]), float(pool["b"])) + Vector2.ONE * 3.0
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var count := Vector2i(((reach + POOL_OUTLET.end.max(reach)) / POOL_CELL).ceil())
	for i in count.x:
		for j in count.y:
			var from := Vector2(i, j) * POOL_CELL - reach
			var middle := from + Vector2.ONE * POOL_CELL * 0.5
			var inside := (middle / reach).length() <= 1.0 or POOL_OUTLET.has_point(middle)
			if not inside or not _is_wet(from, pool, level):
				continue
			for corner: Vector2 in [
				Vector2.ZERO, Vector2.RIGHT, Vector2.DOWN, Vector2.RIGHT, Vector2.ONE, Vector2.DOWN
			]:
				var at := from + corner * POOL_CELL
				tool.set_normal(Vector3.UP)
				tool.set_tangent(Plane(1.0, 0.0, 0.0, 1.0))
				tool.add_vertex(Vector3(at.x, _pool_sinks(at, pool, level), at.y))
	tool.index()
	var water := MeshInstance3D.new()
	water.name = "Pool"
	water.mesh = tool.commit()
	water.position = Vector3(float(pool["c"][0]), level, float(pool["c"][1]))
	var material := StorybookAtmosphere.make_water_material("ford")
	for key: String in POOL_LOOK:
		material.set_shader_parameter(key, POOL_LOOK[key])
	water.material_override = material
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(water)


## How far under its level the sheet of the pool lies at `at` (m from its middle, 0 or less): at the
## outlet it slides under the water of the river, along an uneven line.
func _pool_sinks(at: Vector2, pool: Dictionary, level: float) -> float:
	var share := smoothstep(POOL_SINKS.x, POOL_SINKS.y, at.y + 0.5 * sin(at.x * 1.9))
	if share <= 0.0:
		return 0.0
	var bed := height_at(float(pool["c"][0]), float(pool["c"][1]) + at.y)
	return share * minf(bed + Brook.DEPTH * 0.7 - level, 0.0)


func _is_wet(from: Vector2, pool: Dictionary, level: float) -> bool:
	for corner: Vector2 in [Vector2.ZERO, Vector2.RIGHT, Vector2.DOWN, Vector2.ONE]:
		var at := from + corner * POOL_CELL
		var x := float(pool["c"][0]) + at.x
		var z := float(pool["c"][1]) + at.y
		if height_at(x, z) < level + POOL_UNDER:
			return true
	return false


## The only deep water of this land.
func lake_surface_at(at: Vector3) -> float:
	return NAN if is_indoors() else water_surface_at(at.x, at.z)


## Height of the water at a point, NAN where the land is dry: only the pool is deep.
func water_surface_at(x: float, z: float) -> float:
	var pool: Dictionary = layout.data["pool"]
	var away := Vector2(x - float(pool["c"][0]), z - float(pool["c"][1]))
	away /= Vector2(float(pool["a"]), float(pool["b"]))
	var level := float(pool["y"])
	return level if away.length() < 1.15 and height_at(x, z) < level else NAN


func _physics_process(delta: float) -> void:
	if player == null or terrain == null:
		return
	_free_wedged(delta)
	var at := player.global_position
	var level := NAN if is_indoors() else water_surface_at(at.x, at.z)
	var depth := level - height_at(at.x, at.z) if is_finite(level) else 0.0
	player.set("environment_speed_scale", StillmereWater.speed_scale(depth))
	player.set("sprint_allowed", not StillmereWater.blocks_sprint(depth))
	player.set("water_surface_y", level)


## Puts Wren back on her feet when she hangs wedged behind a rock wall.
func _free_wedged(delta: float) -> void:
	if not player.can_process() or is_indoors():
		return
	var held := [Player.State.CLIMB, Player.State.LEDGE, Player.State.VAULT]
	var at := player.global_position
	if not _rescue.is_wedged(delta, at, player.is_on_floor(), not player.state in held):
		return
	player.global_position = _rescue.refuge(at, _nearest_path_spot(at))
	player.reset_physics_interpolation()
	player.velocity = Vector3.ZERO
	# No landing of a long fall for the step back onto the ground.
	player.set(&"_was_on_floor", true)


## The point of the paths nearest to `from`, standing on what is there (ground, deck, stairs).
func _nearest_path_spot(from: Vector3) -> Vector3:
	var flat := Vector2(from.x, from.z)
	var best := Vector2.INF
	for path: Dictionary in layout.paths().values():
		var points: Array = path["pts"]
		for i in points.size() - 1:
			var spot := Geometry2D.get_closest_point_to_segment(
				flat,
				Vector2(points[i][0], points[i][1]),
				Vector2(points[i + 1][0], points[i + 1][1])
			)
			if spot.distance_squared_to(flat) < best.distance_squared_to(flat):
				best = spot
	var ground := height_at(best.x, best.y)
	var ray := PhysicsRayQueryParameters3D.create(
		Vector3(best.x, ground + 4.0, best.y),
		Vector3(best.x, ground - 1.0, best.y),
		ObjectPlacer.LAYER_WORLD
	)
	var hit := get_world_3d().direct_space_state.intersect_ray(ray)
	var top: float = (hit["position"] as Vector3).y if not hit.is_empty() else ground
	return Vector3(best.x, top + 0.1, best.y)


## Thin mist where the falls land and along the edge over the clouds.
func _build_atmosphere() -> void:
	super._build_atmosphere()
	if lighting == null:
		return
	var points := PackedVector3Array()
	var mist: Dictionary = lighting.atmosphere.get("vale_mist", {})
	for spot: Array in mist.get("at", []):
		points.append(Vector3(float(spot[0]), float(spot[1]), float(spot[2])))
	if not points.is_empty():
		StorybookAtmosphere.build_mist_spec(self, points, mist)


## The land's own theme and mountain wind (design/audio/identita-musicale.md).
static func land_audio() -> LandAudio:
	return LandAudio.create(THEME, WIND_BED)


## The theme and mountain wind over the whole land, the roar at the foot of each fall and the
## water of the brook along the village.
func _add_sounds() -> void:
	add_child(land_audio())
	for fall: Dictionary in layout.data["falls"]:
		var foot := Vector3(float(fall["x"]), float(fall["foot"]) + 1.0, float(fall["z"]))
		_add_water_sound(FALL_BED, foot, 55.0)
	var brook: Array = layout.data["brook"]
	for i in range(1, brook.size(), BROOK_SOUND_STEP):
		var at := Vector2(float(brook[i][0]), float(brook[i][1]))
		_add_water_sound(
			BROOK_BED % (i % 2 + 1), Vector3(at.x, height_at(at.x, at.y) + 0.3, at.y), 25.0
		)


func _add_water_sound(path: String, at: Vector3, reach: float) -> void:
	var spot := LandSpot.new()
	spot.stream = load(path)
	spot.position = at
	spot.max_distance = reach
	spot.unit_size = reach / 8.0
	add_child(spot)
