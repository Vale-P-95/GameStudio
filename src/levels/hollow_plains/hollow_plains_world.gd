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

## Ground texture: metres per repeat are 1 / scale; a softer relief than the default, because
## the low sun of this land turns every straw of the texture into a black line.
const GROUND_UV_SCALE := 0.09
const GROUND_NORMAL_DEPTH := 0.35
## The painted straw and dirt are greyer than the palette (#D8B35A, #B5683A): these tints bring
## them back to it.
const STRAW_TINT := Color(1.32, 1.12, 0.8)
const DIRT_TINT := Color(1.6, 1.14, 0.72)
## The pale flagstones of the squares, about a metre each.
const STONE_UV_SCALE := 0.15
## Painted ground above this blend (0-1) carries no grass.
const GRASS_PAINT_LIMIT := 0.35

var objects: ObjectPlacer
var grass: GrassRing
var zones: LandZones
var visits: InteriorVisits


func _init() -> void:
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
		["mud", Color("#7A4A30")],
		["hp_paving", Color("#C9A077")],
	]


func _make_terrain_assets() -> Terrain3DAssets:
	var assets := super._make_terrain_assets()
	for i in assets.get_texture_count():
		var asset: Terrain3DTextureAsset = assets.get_texture_asset(i)
		asset.uv_scale = GROUND_UV_SCALE
		asset.normal_depth = GROUND_NORMAL_DEPTH
	assets.get_texture_asset(0).albedo_color = STRAW_TINT
	assets.get_texture_asset(LAYER_DIRT).albedo_color = DIRT_TINT
	assets.get_texture_asset(LAYER_STONE).uv_scale = STONE_UV_SCALE
	return assets


## The terrain with the colour of each zone multiplied over the painted ground.
func _build_terrain() -> void:
	super._build_terrain()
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


## The scattered dressing, the thick grass that follows the camera and the far horizon.
func _build_dressing() -> void:
	var rules := LandDressing.load_rules(dressing_path)
	dressing = LandDressing.new()
	dressing.name = "Dressing"
	add_child(dressing)
	dressing.build(rules, layout, layout.terrain_size(), height_at, zones)
	if rules.has("horizon"):
		var horizon := HorizonRing.new()
		horizon.name = "Horizon"
		horizon.setup(rules["horizon"], layout.terrain_size() * 0.5, height_at)
		add_child(horizon)
	var spec: Dictionary = rules.get("grass_ring", {})
	if spec.is_empty():
		return
	grass = GrassRing.new()
	grass.name = "GrassRing"
	grass.setup(spec, height_at, _grows_grass, zones)
	add_child(grass)


## Grass stays inside the land and off roads, squares, fields and the stream bed.
func _grows_grass(x: float, z: float) -> bool:
	var half := layout.terrain_size() * 0.5 - 1.0
	if absf(x) > half or absf(z) > half:
		return false
	var spot := Vector3(x, 0.0, z)
	var data := terrain.data
	return data.get_control_auto(spot) or data.get_control_blend(spot) < GRASS_PAINT_LIMIT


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
	if grass != null:
		outdoors.append(grass)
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
	if show_poi_labels:
		_build_creature_boxes()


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


func _paint_line(points: Array, core: float, soft: float, layer: int) -> void:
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
				if away < reach:
					_paint_point(at, layer, 1.0 - smoothstep(core, reach, away))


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
	var ploughed := PloughedField.new()
	ploughed.setup(field, height_at)
	add_child(ploughed)
	var x := int(field["c"][0])
	var z := int(field["c"][1])
	var reach := int(Vector2(float(field["size"][0]), float(field["size"][1])).length() * 0.5) + 2
	for dx in range(x - reach, x + reach + 1):
		for dz in range(z - reach, z + reach + 1):
			var away := ploughed.edge_distance(dx, dz)
			if away < 1.5:
				_paint_point(Vector2(dx, dz), LAYER_PLOUGHED, clampf(1.0 - away, 0.0, 1.0))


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
