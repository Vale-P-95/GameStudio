## Blockout of the Hollow Plains built at runtime from `hollow_plains_layout.json`
## (design/levels/hollow-plains/hollow-plains-level-design.md). It reuses the generic parts of
## StillmereWorld (terrain, POIs, scene triggers, rest points, light presets) and adds the
## painted roads, fields and dry stream, the hand-placed objects and the creature boxes.
class_name HollowPlainsWorld
extends StillmereWorld

const DATA_DIR := "res://src/levels/hollow_plains/data/"
const OBJECTS_PATH := DATA_DIR + "hollow_plains_objects.json"
const TINT_PATH := DATA_DIR + "hollow_plains_tint.png"
const ZONES_PATH := DATA_DIR + "hollow_plains_zones.png"
## Index of the ground layers in `_terrain_layers`.
const LAYER_DIRT := 1
const LAYER_GRAVEL := 2
const LAYER_PLOUGHED := 3
const LAYER_STONE := 4
## Half width of the painted band and of its soft border, by path kind (m).
const PAINTED_PATHS := {"road": [2.2, 2.6], "trail": [0.9, 1.8], "return": [0.5, 1.4]}

## Ground texture: metres per repeat are 1 / scale. The three-tone light of paint_storybook
## keeps the low sun from drawing every straw as a black line, so the relief stays strong.
const GROUND_UV_SCALE := 0.14
const GROUND_NORMAL_DEPTH := 0.9
## The painted earth is darker than the dusty roads of the concept (#A97A50).
const DIRT_TINT := Color(1.38, 1.32, 1.26)
## Flame, embers, smoke and light of the forge.
const VFX_FIRE := "res://src/vfx/fire.tscn"
## Distance where the lamps of the villages start to fade (m).
const LAMP_FADE := 55.0
## The pale flagstones of the squares, about a metre each.
const STONE_UV_SCALE := 0.55
## Painted ground above this blend (0-1) carries no grass.
const GRASS_PAINT_LIMIT := 0.6
## Width of the grass that grows over the border of a field, and of its trodden margin (m).
const FIELD_GRASS := 1.2
const FIELD_MARGIN := 4.0

var objects: ObjectPlacer
var grass: Array[GrassRing] = []
var zones: LandZones
var cliffs: CliffDressing
var visits: InteriorVisits
var _wear := FastNoiseLite.new()


func _init() -> void:
	_wear.seed = 606
	_wear.frequency = 0.16
	layout_path = DATA_DIR + "hollow_plains_layout.json"
	heightmap_path = DATA_DIR + "hollow_plains_height.r16"
	lighting_path = DATA_DIR + "hollow_plains_light_presets.json"
	dressing_path = DATA_DIR + "hollow_plains_dressing.json"
	landing_path = ""
	spawn_poi = "HP01"
	start_preset = "plains_morning"
	terrain_detail = "res://assets/art/environments/terrain/detail/terrain_hill_detail.png"


## Dry grass on the flat, sienna earth on slopes and roads, stream gravel, ploughed fields.
func _terrain_layers() -> Array:
	return [
		["straw", Color("#D8B35A")],
		["dirt", Color("#B5683A")],
		["gravel", Color("#8C8478")],
		["furrows", Color("#7A4A30")],
		["hp_paving", Color("#C9A077")],
	]


func _make_terrain_assets() -> Terrain3DAssets:
	var assets := super._make_terrain_assets()
	for i in assets.get_texture_count():
		var asset: Terrain3DTextureAsset = assets.get_texture_asset(i)
		asset.uv_scale = GROUND_UV_SCALE
		asset.normal_depth = GROUND_NORMAL_DEPTH
	assets.get_texture_asset(LAYER_DIRT).albedo_color = DIRT_TINT
	assets.get_texture_asset(LAYER_STONE).uv_scale = STONE_UV_SCALE
	return assets


## The terrain with the colour of each zone multiplied over the painted ground.
func _build_terrain() -> void:
	super._build_terrain()
	var rules := LandDressing.load_rules(dressing_path)
	if rules.has("ground"):
		TerrainQuality.paint_storybook(
			terrain, rules["ground"], rules.get("patches", {}), _road_map()
		)
	zones = LandZones.load_from(TINT_PATH, ZONES_PATH, layout.terrain_size())
	if zones == null:
		return
	var tint := zones.ground_image()
	var side := int(terrain.region_size)
	var corner := int(layout.terrain_size()) / 2
	for at: Vector2i in terrain.data.get_region_locations():
		var from := at * side + Vector2i.ONE * corner
		var region := terrain.data.get_region(at)
		region.color_map = tint.get_region(Rect2i(from, Vector2i.ONE * side))
	terrain.data.update_maps(Terrain3DRegion.TYPE_COLOR)


func _road_map() -> Image:
	var lines := []
	var paths := layout.paths()
	for key: String in paths:
		var band: Array = PAINTED_PATHS.get(paths[key]["kind"], [])
		if not band.is_empty():
			lines.append([paths[key]["pts"], band[0]])
	return RoadMap.build(lines, layout.terrain_size())


## The scattered dressing, the thick grass that follows the camera and the far horizon.
func _build_dressing() -> void:
	var rules := LandDressing.load_rules(dressing_path)
	var patches: Dictionary = rules.get("patches", {})
	dressing = LandDressing.new()
	dressing.name = "Dressing"
	add_child(dressing)
	dressing.build(rules, layout, layout.terrain_size(), height_at, zones)
	if rules.has("horizon"):
		var horizon := HorizonRing.new()
		horizon.name = "Horizon"
		horizon.setup(rules["horizon"], layout.terrain_size() * 0.5, height_at, patches)
		add_child(horizon)
	if rules.has("cliffs"):
		cliffs = CliffDressing.new()
		cliffs.name = "Cliffs"
		add_child(cliffs)
		cliffs.build(rules["cliffs"], patches, layout, layout.terrain_size(), height_at)
	for spec: Dictionary in rules.get("grass_rings", []):
		var ring := GrassRing.new()
		ring.name = "GrassRing%d" % grass.size()
		var allowed := _holds_litter if spec.get("litter", false) else _grows_grass
		ring.setup(spec, patches, height_at, allowed, zones)
		add_child(ring)
		grass.append(ring)


## Grass (0-1) stays inside the land and thins out towards roads, squares, fields and stream.
func _grows_grass(x: float, z: float) -> float:
	var half := layout.terrain_size() * 0.5 - 1.0
	if absf(x) > half or absf(z) > half:
		return 0.0
	var spot := Vector3(x, 0.0, z)
	var data := terrain.data
	# On a steep bank, painted or not, the bare earth shows.
	var flat := smoothstep(0.80, 0.93, data.get_normal(spot).y)
	if data.get_control_auto(spot):
		return flat
	return flat * (1.0 - smoothstep(0.05, GRASS_PAINT_LIMIT, data.get_control_blend(spot)))


## Pebbles, twigs and straw (0-1) lie everywhere but on slabs and ploughed soil; the roads
## hold fewer of them.
func _holds_litter(x: float, z: float) -> float:
	var half := layout.terrain_size() * 0.5 - 1.0
	if absf(x) > half or absf(z) > half:
		return 0.0
	var spot := Vector3(x, 0.0, z)
	var data := terrain.data
	if data.get_control_auto(spot):
		return 0.35
	if data.get_control_overlay_id(spot) in [LAYER_PLOUGHED, LAYER_STONE]:
		return 0.0
	return 0.35 + 0.35 * sin(PI * data.get_control_blend(spot))


## The roads are painted on the ground; the ribbons of the generic blockout stay hidden and
## keep only their curves (Path3D), which other systems read.
func _build_paths() -> void:
	super._build_paths()
	for path in get_node("Paths").get_children():
		var ribbon := path.get_node_or_null("Ribbon") as Node3D
		if ribbon != null:
			ribbon.hide()
	_paint_ground()


## With the player come the doors of the houses that have furnished rooms.
func _spawn_player() -> void:
	super._spawn_player()
	visits = InteriorVisits.new()
	visits.name = "InteriorVisits"
	var outdoors: Array[Node3D] = [sun, objects, dressing]
	outdoors.append_array(grass)
	if cliffs != null:
		outdoors.append(cliffs)
	visits.setup(player, get_node("WorldEnvironment") as WorldEnvironment, outdoors)
	add_child(visits)
	for building in objects.buildings():
		visits.add_building(building, building.get_meta(&"doors"))


func _build_level_content() -> void:
	objects = ObjectPlacer.new()
	objects.name = "Objects"
	add_child(objects)
	objects.build(layout.data["objects"], ObjectPlacer.load_kinds(OBJECTS_PATH), height_at)
	for course: Dictionary in layout.data.get("brooks", []):
		var brook := Brook.new()
		brook.name = String(course["id"]).to_pascal_case()
		brook.setup(course["pts"], float(course["width_m"]), height_at)
		objects.add_child(brook)
		_add_brook_sound(course["pts"])
	_add_land_bed()
	for spec: Array in layout.data.get("fires", []):
		var fire := (load(VFX_FIRE) as PackedScene).instantiate() as Node3D
		var at := Vector3(float(spec[0]), 0.0, float(spec[1]))
		fire.position = at + Vector3.UP * (height_at(at.x, at.z) + float(spec[2]))
		fire.scale = Vector3.ONE * float(spec[3])
		objects.add_child(fire)
		LandSpot.add_fire(objects, fire.position, 0)
	for lamp: Array in layout.data.get("lamps", []):
		objects.add_child(_lamp(lamp))
	if show_poi_labels:
		_build_creature_boxes()


## The wind over the dry grass, with crows far away: the plains have no theme yet.
func _add_land_bed() -> void:
	var bed := LandAudio.new()
	bed.name = "LandAudio"
	bed.ambience = load("res://audio/ambience/amb_plains_day_01.ogg")
	add_child(bed)


## The hill brook trickles at three points along its course.
func _add_brook_sound(points: Array) -> void:
	var stream: AudioStream = load("res://audio/ambience/amb_plains_stream_01.ogg")
	for i in [2, points.size() / 2, points.size() - 3]:
		var at := Vector2(float(points[i][0]), float(points[i][1]))
		var spot := LandSpot.new()
		spot.name = "Brook%d" % i
		spot.stream = stream
		spot.position = Vector3(at.x, height_at(at.x, at.y) + 0.3, at.y)
		spot.unit_size = 3.0
		spot.max_distance = 25.0
		objects.add_child(spot)


## A warm light of the villages from [x, z, height, colour, energy, range]; it fades out far
## away, where the lit windows are enough.
func _lamp(spec: Array) -> OmniLight3D:
	var light := OmniLight3D.new()
	var x := float(spec[0])
	var z := float(spec[1])
	light.position = Vector3(x, height_at(x, z) + float(spec[2]), z)
	light.light_color = Color(String(spec[3]))
	light.light_energy = float(spec[4])
	light.omni_range = float(spec[5])
	light.distance_fade_enabled = true
	light.distance_fade_begin = LAMP_FADE
	light.distance_fade_length = LAMP_FADE * 0.4
	return light


## Paints the control map of the terrain: stream first, then village squares and fields, and
## the roads on top.
func _paint_ground() -> void:
	var stream: Dictionary = layout.data["stream"]
	_paint_line(stream["pts"], float(stream["width_m"]) * 0.4, 3.0, LAYER_GRAVEL)
	for village: Dictionary in layout.data["villages"]:
		_paint_line([village["c"], village["c"]], float(village["r"]) * 0.45, 16.0, LAYER_DIRT)
	for spot: Array in layout.data["trodden"]:
		var at := [spot[0], spot[1]]
		_paint_line([at, at], float(spot[2]) * 0.8, float(spot[2]) * 0.35, LAYER_DIRT)
	for spot: Array in layout.data.get("worn", []):  # low grass: a thin coat of earth
		var at := [spot[0], spot[1]]
		_paint_line([at, at], float(spot[2]) * 0.3, float(spot[2]) * 0.8, LAYER_DIRT, spot[3])
	for field: Dictionary in layout.data["fields"]:
		_paint_field(field)
	var paths := layout.paths()
	for key: String in paths:
		var band: Array = PAINTED_PATHS.get(paths[key]["kind"], [])
		if not band.is_empty():
			_paint_line(paths[key]["pts"], float(band[0]), float(band[1]), LAYER_DIRT)
	for lane: Dictionary in layout.data.get("lanes", []):
		_paint_line(lane["pts"], float(lane["width_m"]) * 0.5, 0.9, LAYER_DIRT)
	for course: Dictionary in layout.data.get("brooks", []):
		_paint_line(course["pts"], float(course["width_m"]) * 0.6, 1.0, LAYER_GRAVEL)
	for area: Dictionary in layout.data.get("paved", []):
		_paint_area(area["poly"], LAYER_STONE)
	terrain.data.update_maps(Terrain3DRegion.TYPE_CONTROL)


## `strength` (0-1) is the paint at the heart of the line.
func _paint_line(points: Array, core: float, soft: float, layer: int, strength := 1.0) -> void:
	var reach := core + soft
	for i in points.size() - 1:
		var a := Vector2(float(points[i][0]), float(points[i][1]))
		var b := Vector2(float(points[i + 1][0]), float(points[i + 1][1]))
		var low := (a.min(b) - Vector2.ONE * reach).floor()
		var high := (a.max(b) + Vector2.ONE * reach).ceil()
		for x in range(int(low.x), int(high.x) + 1):
			for z in range(int(low.y), int(high.y) + 1):
				var at := Vector2(x, z)
				var away := at.distance_to(Geometry2D.get_closest_point_to_segment(at, a, b))
				# Worn edges, never parallel to the road.
				away += _wear.get_noise_2d(x, z) * minf(core * 0.55, 1.6)
				if away < reach:
					_paint_point(at, layer, strength * (1.0 - smoothstep(core, reach, away)))


## Covers a polygon with one layer, over whatever was painted before.
func _paint_area(points: Array, layer: int) -> void:
	var shape := PackedVector2Array()
	for point: Array in points:
		shape.append(Vector2(float(point[0]), float(point[1])))
	var box := Rect2(shape[0], Vector2.ZERO)
	for point in shape:
		box = box.expand(point)
	var data := terrain.data
	for x in range(ceili(box.position.x), floori(box.end.x) + 1):
		for z in range(ceili(box.position.y), floori(box.end.y) + 1):
			if Geometry2D.is_point_in_polygon(Vector2(x, z), shape):
				data.set_control_blend(Vector3(x, 0.0, z), 0.0)
				_paint_point(Vector2(x, z), layer, 1.0)


func _paint_field(field: Dictionary) -> void:
	var rules := LandDressing.load_rules(dressing_path)
	var ploughed := PloughedField.new()
	ploughed.setup(field, height_at, rules.get("field_soil", {}), rules.get("patches", {}))
	add_child(ploughed)
	var x := int(field["c"][0])
	var z := int(field["c"][1])
	var reach := int(Vector2(float(field["size"][0]), float(field["size"][1])).length() * 0.5) + 2
	for dx in range(x - reach, x + reach + 1):
		for dz in range(z - reach, z + reach + 1):
			var away := ploughed.edge_distance(dx, dz) + _wear.get_noise_2d(dx, dz) * 0.8
			if away >= -FIELD_GRASS:
				continue
			# Trodden earth along the border: the grass grows into it and hides the edge.
			var layer := LAYER_DIRT if away > -FIELD_MARGIN else LAYER_PLOUGHED
			_paint_point(Vector2(dx, dz), layer, clampf(-away - FIELD_GRASS, 0.0, 1.0))


## Blends `layer` over the straw at one ground vertex; the strongest paint wins.
func _paint_point(at: Vector2, layer: int, strength: float) -> void:
	var data := terrain.data
	var spot := Vector3(at.x, 0.0, at.y)
	if not data.get_control_auto(spot) and data.get_control_blend(spot) > strength:
		return
	data.set_control_auto(spot, false)
	data.set_control_base_id(spot, 0)
	data.set_control_overlay_id(spot, layer)
	data.set_control_blend(spot, strength)


## One box per arena at the size of the layout. Khodumodumo has no box: the Warden of the open
## field is far larger than an arena prop and arrives with its own scene.
func _build_creature_boxes() -> void:
	var root := Node3D.new()
	root.name = "CreaturePlaceholders"
	add_child(root)
	for id: String in layout.data["arenas"]:
		var arena := layout.arena(id)
		var center: Array = arena["center"]
		var x := float(center[0])
		var z := float(center[1])
		if id == "khodumodumo":
			_add_ring(
				root, Vector3(x, height_at(x, z), z), float(arena["r"]), KIND_COLORS["creature"]
			)
			continue
		var s: Array = arena["creature_size"]
		var size := Vector3(float(s[0]), float(s[1]), float(s[2]))
		var box := _add_solid(
			root,
			"%sPlaceholder" % id,
			Vector3(x, height_at(x, z) + size.y * 0.5, z),
			size,
			Color(0.7, 0.2, 0.2)
		)
		box.add_to_group("creature_placeholder")
		box.set_meta("creature_id", id)
