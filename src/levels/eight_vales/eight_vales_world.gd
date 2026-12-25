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
const GROUND_UV_SCALE := 0.16
const GROUND_NORMAL_DEPTH := 0.9
const STONE_UV_SCALE := 0.5
const WIND_BED := "res://audio/ambience/amb_eight_vales_01.ogg"
const FALL_BED := "res://audio/ambience/amb_cedar_gorge_01.ogg"
const BROOK_BED := "res://audio/ambience/amb_brook_pools_%02d.ogg"
## One point of the brook out of this many has its sound.
const BROOK_SOUND_STEP := 3
## The moss of the vale is warmer than the painted terraces, its paths greyer than the gravel.
const TINTS: Dictionary[int, Color] = {
	0: Color(0.82, 0.76, 0.52),
	LAYER_SLATE: Color(0.84, 0.98, 0.90),
	LAYER_PATH: Color(0.70, 0.76, 0.84),
	LAYER_MUD: Color(0.56, 0.66, 0.56)
}
## Pieces of sculpted rock by place (gen_rock.py).
const ROCK_TILES := {"gorge": 4, "edge": 6, "crag": 5}
const ROCK_LOOK := {
	"rock_tint": Vector3(0.80, 1.06, 1.30),
	"moss_gain": 0.24,
	"moss_light": Color("#93A443"),
	"moss_deep": Color("#3A5A34"),
	"ink_color": Color("#2C3444"),
	"shadow_tint": Color(0.40, 0.46, 0.80),
}
## Water of the vale: jade in the pool, clear and quick in the stream.
const POOL_LOOK := {
	"deep_color": Color("#04697E"),
	"shallow_color": Color("#1FBCA6"),
	"foam_color": Color("#F2FBF6"),
	"depth_fade": 2.8,
	"alpha_shallow": 0.30,
	"alpha_deep": 0.82,
	"sky_shine": 0.18,
	"foam_distance": 0.24,
	"foam_bands": 3.0,
	"wave_scale": 0.16,
	"wave_strength": 0.42,
	"fresnel_strength": 0.10,
	"fresnel_color": Color("#BFE6E4"),
	"reflection_strength": 0.55,
}
const STREAM_LOOK := {
	"water_color": Color("#1C7F86"),
	"light_color": Color("#7FD8CC"),
	"foam_color": Color("#F4FBF8"),
	"flow_speed": 0.9,
	"mirror": 0.5,
	"clearness": 0.7,
	"threads": 0.45,
}
const DECK_THICKNESS := 0.16
const BROOK_WIDTH := 1.9
const SHELF_WIDTH := 4.6
## Side of a square of the pool mesh, and how far it runs under the shore (m).
const POOL_CELL := 0.75
const POOL_UNDER := 0.5
## The arcs of colours in the spray of the two falls, radius in metres.
const RAINBOWS: Array[float] = [6.5, 8.0]
const CLOUD_LEVEL := 24.0

var objects: ObjectPlacer

var _rescue_data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(RESCUE_PATH))
var _rescue := WedgeRescue.new(_rescue_data)


func _init() -> void:
	# As in Cedar Deep: the walls of the gorge close the view, and a shorter reach is lighter.
	shadow_filter = RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM
	sun_shadow_blur = 1.6
	shadow_distance = 140.0
	layout_path = DATA_DIR + "eight_vales_layout.json"
	heightmap_path = DATA_DIR + "eight_vales_height.r16"
	lighting_path = DATA_DIR + "eight_vales_light_presets.json"
	dressing_path = DATA_DIR + "eight_vales_dressing.json"
	landing_path = ""
	spawn_poi = "V01"
	start_preset = "vale_morning"
	terrain_detail = "res://assets/art/environments/terrain/detail/terrain_hill_detail.png"
	ground.painted_paths = PAINTED_PATHS
	ground.path_layer = LAYER_PATH
	ground.bare_layers = [LAYER_STONE, LAYER_MUD]


## Moss and grass, slate on the steep ground, gravel paths, village paving, mud of the rice.
func _terrain_layers() -> Array:
	return [
		["terrace", Color("#7F9A4E")],
		["slate", Color("#6C7FA3")],
		["gravel", Color("#8E8778")],
		["hp_paving", Color("#B0A890")],
		["mud", Color("#5C5638")],
	]


func _make_terrain_assets() -> Terrain3DAssets:
	var assets := super._make_terrain_assets()
	for i in assets.get_texture_count():
		var asset: Terrain3DTextureAsset = assets.get_texture_asset(i)
		asset.uv_scale = GROUND_UV_SCALE
		asset.normal_depth = GROUND_NORMAL_DEPTH
		asset.albedo_color = TINTS.get(i, Color.WHITE)
	assets.get_texture_asset(LAYER_STONE).uv_scale = STONE_UV_SCALE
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
	for spot: Array in data["paved"]:
		var at := [spot[0], spot[1]]
		ground.paint_line([at, at], float(spot[2]), float(spot[3]), LAYER_STONE)
	ground.paint_line(data["paths"]["village_street"]["pts"], 1.4, 0.7, LAYER_STONE)
	ground.paint_line(data["paths"]["shop_lane"]["pts"], 1.2, 0.7, LAYER_STONE)


func _build_level_content() -> void:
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
	walls.build(LandDressing.load_rules(dressing_path).get("patches", {}), ROCK_LOOK)
	# Steep ground hides behind the sculpted walls, which cast its shadow already.
	terrain.cast_shadows = RenderingServer.SHADOW_CASTING_SETTING_OFF
	var horizon := HighHorizon.new()
	horizon.name = "HighHorizon"
	horizon.setup(ASSET_DIR + "vale_mountains/", CLOUD_LEVEL)
	add_child(horizon)
	horizon.add_spires(LandDressing.load_rules(FAR_PATH), CLOUD_LEVEL)
	_build_decks()
	_build_plugs()
	_build_streams()
	_build_pool()
	var banks := RiceBanks.new()
	banks.name = "RiceBanks"
	banks.setup(layout.data["lines"]["rice_lips"], height_at)
	add_child(banks)
	var props := ValeProps.new()
	props.name = "ValeProps"
	add_child(props)
	props.setup({}, height_at)
	VillageLife.build(self, PEOPLE_PATH, height_at)
	_add_sounds()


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
	var count := Vector2i((reach * 2.0 / POOL_CELL).ceil())
	for i in count.x:
		for j in count.y:
			var from := Vector2(i, j) * POOL_CELL - reach
			var middle := (from + Vector2.ONE * POOL_CELL * 0.5) / reach
			if middle.length() > 1.0 or not _is_wet(from, pool, level):
				continue
			for corner: Vector2 in [
				Vector2.ZERO, Vector2.RIGHT, Vector2.DOWN, Vector2.RIGHT, Vector2.ONE, Vector2.DOWN
			]:
				var at := from + corner * POOL_CELL
				tool.set_normal(Vector3.UP)
				tool.set_tangent(Plane(1.0, 0.0, 0.0, 1.0))
				tool.add_vertex(Vector3(at.x, 0.0, at.y))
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


## Mountain wind over the whole land, the roar at the foot of each fall and the water of the
## brook along the village.
func _add_sounds() -> void:
	var bed := LandAudio.new()
	bed.name = "LandAudio"
	bed.ambience = load(WIND_BED)
	add_child(bed)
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
