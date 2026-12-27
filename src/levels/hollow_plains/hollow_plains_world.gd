## Blockout of the Hollow Plains built at runtime from `hollow_plains_layout.json`
## (design/levels/hollow-plains/hollow-plains-level-design.md). It reuses the generic parts of
## StillmereWorld (terrain, POIs, scene triggers, rest points, light presets) and adds the
## painted roads, fields and dry stream, the hand-placed objects and the creature boxes.
class_name HollowPlainsWorld
extends StillmereWorld

## Where the domovoj waits [x, z], by the loom.
const THEME := "res://audio/music/mus_hollow_plains_theme_01.ogg"
const DAY_BED := "res://audio/ambience/amb_plains_day_01.ogg"
const DOMOVOJ_SPOT := Vector2(-90.4, 321.4)
## Warm cream of the walls and of the ruined keep, the lightest note of the village (concept
## hollow-plains-insieme-borgo-sotto-rovina.jpg).
const STONE_TINT := Vector3(1.58, 1.38, 1.16)
const DATA_DIR := "res://src/levels/hollow_plains/data/"
## The hill brook: clear water over earth and stones, a little green, the sky only at a low angle.
const BROOK_LOOK := {
	"water_color": Color("#3A5A50"),
	"light_color": Color("#86A596"),
	"mirror": 0.8,
	"clearness": 0.8,
}
const OBJECTS_PATH := DATA_DIR + "hollow_plains_objects.json"
const PEOPLE_PATH := DATA_DIR + "hollow_plains_people.json"
const TINT_PATH := DATA_DIR + "hollow_plains_tint.png"
const ZONES_PATH := DATA_DIR + "hollow_plains_zones.png"
## Index of the ground layers in `_terrain_layers`.
const LAYER_DIRT := 1
const LAYER_GRAVEL := 2
const LAYER_PLOUGHED := 3
const LAYER_STONE := 4
## Earth that lay under water and cracked as it dried.
const LAYER_CLAY := 5
## Half width of the painted band and of its soft border, by path kind (m).
const PAINTED_PATHS := {
	"road": [2.2, 2.6], "trail": [0.9, 1.8], "return": [0.5, 1.4], "tracking": [0.3, 1.0]
}

## The three-tone light of paint_storybook keeps the low sun from drawing every
## straw as a black line, so the relief stays strong.
const GROUND_NORMAL_DEPTH := 0.9
## The earth of a kitchen garden: half length of its heart line and full width around it (m).
const GARDEN_HALF := 1.0
const GARDEN_CORE := 1.5
## Width of the grass that grows over the border of a field, and of its trodden margin (m).
const FIELD_GRASS := 1.2
const FIELD_MARGIN := 4.0

## Shade that knows what covers it, over a ground kept painted (LandFinish).
@export var fine_finish := true

var objects: ObjectPlacer
var _zones: Dictionary = {}
var _finish: LandFinish


func _init() -> void:
	ground.painted_paths = PAINTED_PATHS
	ground.path_layer = LAYER_DIRT
	ground.bare_layers = [LAYER_PLOUGHED, LAYER_STONE, LAYER_CLAY]
	layout_path = DATA_DIR + "hollow_plains_layout.json"
	heightmap_path = DATA_DIR + "hollow_plains_height.r16"
	lighting_path = DATA_DIR + "hollow_plains_light_presets.json"
	dressing_path = DATA_DIR + "hollow_plains_dressing.json"
	landing_path = ""
	gathering_path = DATA_DIR + "hollow_plains_gathering.json"
	stone_tint = STONE_TINT
	kit_atlas = "hollow_plains"
	ground_plate = "hollow_plains"
	spawn_poi = "HP01"
	start_preset = "plains_morning"
	terrain_detail = "res://assets/art/environments/terrain/detail/terrain_hill_detail.png"


func _ready() -> void:
	super()
	if fine_finish and terrain != null:
		_finish = LandFinish.new()
		_finish.name = "LandFinish"
		add_child(_finish)
		_finish.setup(get_node("WorldEnvironment") as WorldEnvironment, terrain, high_quality)


## The finish goes with the rest of the high quality.
func apply_quality(high: bool) -> void:
	super(high)
	if _finish != null:
		_finish.set_shown(high)


func _prepare_layout() -> void:
	_zones = HollowPlainsZones.load_all()
	HollowPlainsZones.merge(layout.data, _zones)


func _shape_terrain(heights: Image) -> void:
	HollowPlainsZones.carve(heights, layout.data.get("carve", []))
	super._shape_terrain(heights)


## Dry grass on the flat, pale sand on slopes and roads, broken stone in the stream bed and
## cracked mud beside it, ploughed fields.
func _terrain_layers() -> Array:
	return [
		["straw", Color("#D8B35A")],
		["dirt", Color("#B5683A")],
		["gravel", Color("#8C8478")],
		["furrows", Color("#7A4A30")],
		["hp_paving", Color("#C9A077")],
		["clay", Color("#B9733A")],
	]


func _make_terrain_assets() -> Terrain3DAssets:
	var assets := super._make_terrain_assets()
	for i in assets.get_texture_count():
		var asset: Terrain3DTextureAsset = assets.get_texture_asset(i)
		asset.normal_depth = GROUND_NORMAL_DEPTH
	return assets


## The terrain with the colour of each zone multiplied over the painted ground.
func _build_terrain() -> void:
	super._build_terrain()
	# On the slopes the rain washed the sand off and the rust earth shows.
	terrain.material.set_shader_param("auto_base_texture", LAYER_CLAY)
	# The turn that hides the repeat of the other grounds would cut the flagstones.
	var paving := terrain.assets.get_texture_asset(LAYER_STONE)
	paving.detiling_rotation = 0.0
	paving.detiling_shift = 0.0
	ground.zones = LandZones.load_from(TINT_PATH, ZONES_PATH, layout.terrain_size())
	if ground.zones == null:
		return
	var tint := ground.zones.ground_image()
	var side := int(terrain.region_size)
	var corner := int(layout.terrain_size()) / 2
	for at: Vector2i in terrain.data.get_region_locations():
		var from := at * side + Vector2i.ONE * corner
		var region := terrain.data.get_region(at)
		region.color_map = tint.get_region(Rect2i(from, Vector2i.ONE * side))
	terrain.data.update_maps(Terrain3DRegion.TYPE_COLOR)


## The paved squares are terrain too: the footsteps ask what is painted there.
func ground_floor(at: Vector3) -> String:
	var data := terrain.data
	var painted := data.get_control_overlay_id(at)
	if data.get_control_blend(at) < 0.5:
		painted = data.get_control_base_id(at)
	if data.get_control_auto(at):
		return ""
	if painted == LAYER_GRAVEL:
		return "gravel"
	return "paving" if painted == LAYER_STONE else ""


func _furnished_houses() -> Array[Node3D]:
	var houses: Array[Node3D] = []
	houses.assign(objects.buildings())
	return houses


func _outdoors() -> Array[Node3D]:
	var shown: Array[Node3D] = [sun, objects, dressing]
	shown.append_array(ground.grass)
	if ground.cliffs != null:
		shown.append(ground.cliffs)
	return shown


func _build_level_content() -> void:
	objects = ObjectPlacer.new()
	objects.name = "Objects"
	add_child(objects)
	var kinds := HollowPlainsZones.kinds_with(ObjectPlacer.load_kinds(OBJECTS_PATH), _zones)
	objects.build(layout.data["objects"], kinds, height_at)
	for course: Dictionary in layout.data.get("brooks", []):
		var brook := Brook.new()
		brook.name = String(course["id"]).to_pascal_case()
		var look := BROOK_LOOK.merged({"flow": String(course["id"])})
		brook.setup(course["pts"], float(course["width_m"]), height_at, look)
		objects.add_child(brook)
		ground.run_water(brook)
		_add_brook_sound(course["pts"])
	RottenBoard.build(objects, layout.data.get("rotten_boards", []), LAYER_PLAYER_BODY)
	_build_machines()
	for pool: Dictionary in layout.data.get("pools", []):
		_add_pool(pool)
	_add_land_bed()
	add_child(HorizonShadows.new(false))  # long shadows from a map: true turns them on
	add_child(MeadowShade.new(false))  # tufts and the shade inside the grass: true turns it on
	add_child(CanopyVolume.new(false))  # crowns shaded as bodies: true turns them on
	VillageLights.build(objects, layout.data, height_at)
	VillageLife.build(objects, PEOPLE_PATH, height_at)
	_add_house_spirit()
	if show_poi_labels:
		_build_creature_boxes()


## Still water in a stone basin: a flat rectangle at its own height, in its own colours.
func _add_pool(pool: Dictionary) -> void:
	var from := Vector2(float(pool["x0"]), float(pool["z0"]))
	var to := Vector2(float(pool["x1"]), float(pool["z1"]))
	var plane := PlaneMesh.new()
	plane.size = to - from
	var material := StorybookAtmosphere.make_water_material("lake")
	material.set_shader_parameter("deep_color", Color(String(pool["deep"])))
	material.set_shader_parameter("shallow_color", Color(String(pool["shallow"])))
	# Clear at the steps, dark in the middle: the stones of the basin go down out of sight.
	material.set_shader_parameter("depth_fade", 2.6)
	material.set_shader_parameter("alpha_shallow", 0.3)
	material.set_shader_parameter("foam_strength", 0.0)
	var water := MeshInstance3D.new()
	water.name = "Pool"
	water.mesh = plane
	water.material_override = material
	var middle := (from + to) * 0.5
	water.position = Vector3(middle.x, float(pool["y"]), middle.y)
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	objects.add_child(water)


## The domovoj waits by the loom of the empty house (S-PP2).
func _add_house_spirit() -> void:
	var at := Vector3(DOMOVOJ_SPOT.x, height_at(DOMOVOJ_SPOT.x, DOMOVOJ_SPOT.y), DOMOVOJ_SPOT.y)
	add_child(LittleDweller.create("domovoj", at, -45.0))


## The great machines of the plains (the sail wagon), where the zone files place them. "to" is
## where a wagon rolls to, as an [x, z] offset on the ground.
func _build_machines() -> void:
	for spot: Dictionary in layout.data.get("machines", []):
		var machine := Machine.create(spot["kind"], spot["key"])
		var x := float(spot["x"])
		var z := float(spot["z"])
		var to: Array = spot.get("to", [0.0, 0.0])
		var rise := height_at(x + float(to[0]), z + float(to[1])) - height_at(x, z)
		machine.position = Vector3(x, height_at(x, z), z)
		machine.rotation.y = deg_to_rad(float(spot["yaw"]))
		machine.destination = Vector3(float(to[0]), rise, float(to[1]))
		add_child(machine)


## The land's own theme over its ambience (design/audio/identita-musicale.md).
static func land_audio() -> LandAudio:
	return LandAudio.create(THEME, DAY_BED)


## The theme over the wind in the dry grass, with crows far away.
func _add_land_bed() -> void:
	add_child(land_audio())
	for village: Dictionary in layout.data["villages"]:
		var centre: Array = village["c"]
		var spot := LandSpot.new()
		spot.name = "PlainsVillage"
		spot.stream = load("res://audio/ambience/amb_plains_village_01.ogg")
		spot.unit_size = 6.0
		spot.max_distance = float(village["r"]) * 1.5
		spot.position = Vector3(centre[0], height_at.call(centre[0], centre[1]) + 2.0, centre[1])
		add_child(spot)
	_add_orchard_sound(layout.data["objects"])


## The abandoned orchard: heard from the middle of its fruit trees.
func _add_orchard_sound(pieces: Array) -> void:
	var sum := Vector2.ZERO
	var trees := 0
	for piece: Dictionary in pieces:
		if piece["k"] == "orchard_tree":
			sum += Vector2(float(piece["x"]), float(piece["z"]))
			trees += 1
	if trees == 0:
		return
	var at := sum / trees
	var spot := LandSpot.new()
	spot.name = "Orchard"
	spot.stream = load("res://audio/ambience/amb_orchard_village_01.ogg")
	spot.unit_size = 7.0
	spot.max_distance = 40.0
	spot.position = Vector3(at.x, height_at(at.x, at.y) + 2.0, at.y)
	add_child(spot)


## The hill brook trickles at three points along its course.
func _add_brook_sound(points: Array) -> void:
	for i in [2, points.size() / 2, points.size() - 3]:
		var at := Vector2(float(points[i][0]), float(points[i][1]))
		var spot := LandSpot.new()
		spot.name = "Brook%d" % i
		spot.stream = load("res://audio/ambience/amb_brook_pools_%02d.ogg" % (i % 2 + 1))
		spot.position = Vector3(at.x, height_at(at.x, at.y) + 0.3, at.y)
		spot.unit_size = 3.0
		spot.max_distance = 25.0
		objects.add_child(spot)


## Paints the control map of the terrain: stream first, then village squares and fields, and
## the roads on top.
func _paint_ground() -> void:
	ground.paint_turf(LAYER_GRAVEL)
	# No grass grows through the water of a basin, and its bed is earth, not prairie.
	for pool: Dictionary in layout.data.get("pools", []):
		var corner := Vector2(float(pool["x0"]), float(pool["z0"]))
		var far := Vector2(float(pool["x1"]), float(pool["z1"]))
		ground.fill_basin(Rect2(corner, far - corner))
		var bed_of := [[corner.x, corner.y], [far.x, corner.y], [far.x, far.y], [corner.x, far.y]]
		ground.paint_area(bed_of, LAYER_DIRT)
	var stream: Dictionary = layout.data["stream"]
	# The stream shrank as it dried: cracked mud where the water used to reach, stones in its bed.
	var bed := float(stream["width_m"])
	ground.paint_line(stream["pts"], bed * 0.75, 2.5, LAYER_CLAY)
	ground.paint_line(stream["pts"], bed * 0.4, 1.5, LAYER_GRAVEL)
	for village: Dictionary in layout.data["villages"]:
		ground.paint_line(
			[village["c"], village["c"]], float(village["r"]) * 0.45, 16.0, LAYER_DIRT
		)
	for spot: Array in layout.data["trodden"]:
		var at := [spot[0], spot[1]]
		ground.paint_line([at, at], float(spot[2]) * 0.8, float(spot[2]) * 0.35, LAYER_DIRT)
	for spot: Array in layout.data.get("worn", []):  # low grass: a thin coat of earth
		var at := [spot[0], spot[1]]
		ground.paint_line(
			[at, at], float(spot[2]) * 0.3, float(spot[2]) * 0.8, LAYER_DIRT, float(spot[3])
		)
	for field: Dictionary in layout.data["fields"]:
		_paint_field(field)
	_paint_gardens()
	ground.paint_paths()
	for lane: Dictionary in layout.data.get("lanes", []):
		ground.paint_line(lane["pts"], float(lane["width_m"]) * 0.5, 0.9, LAYER_DIRT)
	for course: Dictionary in layout.data.get("brooks", []):
		ground.paint_line(course["pts"], float(course["width_m"]) * 0.6, 1.0, LAYER_GRAVEL)
	for area: Dictionary in layout.data.get("paved", []):
		ground.paint_area(area["poly"], LAYER_STONE)


## Earth under the kitchen gardens: without it the wild grass grows through the cabbages.
func _paint_gardens() -> void:
	for item: Dictionary in layout.data["objects"]:
		if not String(item["k"]).begins_with("garden_plot"):
			continue
		var size := float(item.get("s", 1.0))
		var middle := Vector2(float(item["x"]), float(item["z"]))
		var along := Vector2.from_angle(-deg_to_rad(float(item["yaw"]))) * GARDEN_HALF * size
		var ends := [middle - along, middle + along]
		var line := ends.map(func(at: Vector2) -> Array: return [at.x, at.y])
		ground.paint_line(line, GARDEN_CORE * size, 0.9, LAYER_DIRT)


func _paint_field(field: Dictionary) -> void:
	var rules := LandDressing.load_rules(dressing_path)
	var ploughed := PloughedField.new()
	ploughed.setup(field, height_at, rules.get("field_soil", {}), ground.patches())
	add_child(ploughed)
	var x := int(field["c"][0])
	var z := int(field["c"][1])
	var reach := int(Vector2(float(field["size"][0]), float(field["size"][1])).length() * 0.5) + 2
	for dx in range(x - reach, x + reach + 1):
		for dz in range(z - reach, z + reach + 1):
			var away := ploughed.edge_distance(dx, dz) + ground.wear.get_noise_2d(dx, dz) * 0.8
			if away >= -FIELD_GRASS:
				continue
			# Trodden earth along the border: the grass grows into it and hides the edge.
			var layer := LAYER_DIRT if away > -FIELD_MARGIN else LAYER_PLOUGHED
			ground.paint_point(Vector2(dx, dz), layer, clampf(-away - FIELD_GRASS, 0.0, 1.0))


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
