## The Narrows, built at runtime from `narrows_layout.json`
## (design/levels/narrows/narrows-level-design.md): the stepped harbour of the lee shore, the
## windward village, the sandbar that joins them at low tide and the strait between two cliffs.
class_name NarrowsWorld
extends StillmereWorld

## In the hull of the rowboat north of the Lee Harbour (S-PP3).
const CAULKER_SPOT := Vector3(24.8, 10.5, 3.0)
## The moon mirror stands on top of the Pine Spur, looking over the whole strait.
const MIRROR_SPOT := Vector2(42.4, -61.0)
const TIDE_FLATS := preload("res://src/levels/narrows/tide_flats.gd")
const TERRACE_LIFT := preload("res://src/levels/narrows/terrace_lift.gd")
const DATA_DIR := "res://src/levels/narrows/data/"
const OBJECTS_PATH := DATA_DIR + "narrows_objects.json"
const PEOPLE_PATH := DATA_DIR + "narrows_people.json"
const ROOMS_PATH := DATA_DIR + "narrows_rooms.json"
## The pieces of the far shore: stilt houses and salt pans (gen_farshore.py).
const FARSHORE_PATH := DATA_DIR + "narrows_farshore.json"
const ROCK_DIR := "res://assets/art/3d/environments/narrows/narrows_rock_walls/"
## Index of the ground layers in `_terrain_layers`.
const LAYER_ROCK := 1
const LAYER_SAND := 2
const LAYER_PATH := 3
const LAYER_STONE := 4
## Half width of the painted band and of its soft border, by path kind (m).
const PAINTED_PATHS := {"road": [1.2, 1.8], "trail": [0.6, 1.0], "street": [0.9, 0.8]}
const GROUND_UV_SCALE := 0.16
const STONE_UV_SCALE := 0.42
const GROUND_NORMAL_DEPTH := 0.9
const TINTS: Dictionary[int, Color] = {
	0: Color(0.84, 0.76, 0.66),
	LAYER_ROCK: Color(0.98, 0.86, 0.80),
	LAYER_SAND: Color(1.07, 0.98, 1.16),
	LAYER_PATH: Color(1.00, 0.90, 0.74),
	LAYER_STONE: Color(0.86, 0.82, 0.96)
}
## Sand reaches this far under the sea and under the foot of the cliffs (m).
const SAND_UNDER_SEA := 26.0
const SAND_UNDER_CLIFF := 1.0
## Pieces of sculpted rock by place (gen_rock.py).
const ROCK_TILES := {"harbour": 8, "lee": 7, "south": 8, "windward": 9, "west": 7, "terraces": 4}
const ROCK_LOOK := {
	"rock_tint": Vector3(1.92, 1.68, 1.16),
	"moss_gain": 0.22,
	"moss_light": Color("#98A050"),
	"moss_deep": Color("#56703A"),
	"ink_color": Color("#3A2A2C"),
	"shadow_tint": Color(0.64, 0.58, 0.55),
}
const SEA_LOOK := {
	"deep_color": Color("#0C5A72"),
	"shallow_color": Color("#5CD0C4"),
	"foam_color": Color("#F4FBF4"),
	"depth_fade": 4.2,
	"alpha_shallow": 0.5,
	"alpha_deep": 0.96,
	"sky_shine": 0.32,
	"foam_distance": 0.34,
	"foam_strength": 0.9,
	"glitter": 1.0,
	"wave_scale": 0.07,
	"wave_strength": 0.85,
	"fresnel_strength": 0.24,
	"fresnel_color": Color("#4E9CC0"),
	"reflection_strength": 0.35,
}
## Ground the tide flats are searched over (x, z, width, depth in metres).
const FLATS_AREA := Rect2i(-96, -192, 192, 384)
## Side of the sheet of the sea, to the horizon (m).
const SEA_SIZE := 6000.0
const WHIRL_SHADER := preload("res://assets/art/shaders/whirlpool.gdshader")
const WHIRL_RINGS := 40
const HARBOUR_BED := "res://audio/ambience/amb_narrows_harbour_01.ogg"

var objects: ObjectPlacer


func _init() -> void:
	layout_path = DATA_DIR + "narrows_layout.json"
	heightmap_path = DATA_DIR + "narrows_height.r16"
	lighting_path = DATA_DIR + "narrows_light_presets.json"
	dressing_path = DATA_DIR + "narrows_dressing.json"
	landing_path = ""
	gathering_path = DATA_DIR + "narrows_farshore_gathering.json"
	spawn_poi = "N01"
	start_preset = "narrows_noon"
	kit_atlas = "narrows"
	terrain_detail = "res://assets/art/environments/terrain/detail/terrain_hill_detail.png"
	ground.painted_paths = PAINTED_PATHS
	ground.path_layer = LAYER_PATH
	ground.bare_layers = [LAYER_STONE, LAYER_SAND]


## Dry headland grass, rock on the steep ground, sand, beaten earth, slabs of the terraces.
func _terrain_layers() -> Array:
	return [
		["terrace", Color("#A09A50")],
		["slate", Color("#8C7A70")],
		["silt", Color("#D8B888")],
		["dirt", Color("#A88C64")],
		["hp_paving", Color("#B0A090")],
	]


func _make_terrain_assets() -> Terrain3DAssets:
	var assets := super._make_terrain_assets()
	for i in assets.get_texture_count():
		var asset: Terrain3DTextureAsset = assets.get_texture_asset(i)
		asset.uv_scale = STONE_UV_SCALE if i == LAYER_STONE else GROUND_UV_SCALE
		asset.normal_depth = GROUND_NORMAL_DEPTH
		asset.albedo_color = TINTS.get(i, Color.WHITE)
	return assets


func _paint_ground() -> void:
	ground.paint_paths()
	_paint_beach("east", "east_sand", 1.0)
	_paint_beach("west", "west_sand", -1.0)
	ground.paint_line(layout.data["paths"]["sandbar"]["pts"], 16.0, 4.0, LAYER_SAND)
	for floor_rect: Array in layout.data["paved"]:
		var from := Vector2(floor_rect[0], floor_rect[1])
		var to := Vector2(floor_rect[2], floor_rect[3])
		var corners := [[from.x, from.y], [to.x, from.y], [to.x, to.y], [from.x, to.y]]
		ground.paint_area(corners, LAYER_STONE)


## Sand from under the sea to the foot of the cliff; `side` is 1 where the land lies east.
func _paint_beach(shore: String, cliff: String, side: float) -> void:
	var edge: Array = []
	for point: Array in layout.data["lines"][shore][0]:
		edge.append([float(point[0]) - side * SAND_UNDER_SEA, point[1]])
	var back: Array = []
	for point: Array in layout.data["lines"][cliff][0]:
		back.append([float(point[0]) + side * SAND_UNDER_CLIFF, point[1]])
	back.reverse()
	ground.paint_area(edge + back, LAYER_SAND)


## The wet flats of low water over both shores, from the quay to the sandbar and beyond.
func _build_tide_flats() -> void:
	var flats: Node3D = TIDE_FLATS.new()
	flats.name = "TideFlats"
	add_child(flats)
	flats.build(
		FLATS_AREA, height_at, layout.water_level(), layout.data["paved"] + layout.data["dry"]
	)


## The sea runs to the horizon, clear over the sand and deep blue in the strait.
func _build_water() -> void:
	_build_tide_flats()
	var plane := PlaneMesh.new()
	plane.size = Vector2.ONE * SEA_SIZE
	var water := MeshInstance3D.new()
	water.name = "Water"
	water.mesh = plane
	var material := StorybookAtmosphere.make_water_material("lake")
	for key: String in SEA_LOOK:
		material.set_shader_parameter(key, SEA_LOOK[key])
	water.material_override = material
	water.position.y = layout.water_level()
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(water)


func _build_level_content() -> void:
	# Barrels and benches come from the Hollow Plains, the rope bridge from the Cedar Deep.
	var kinds := ObjectPlacer.load_kinds(HollowPlainsWorld.OBJECTS_PATH)
	kinds.merge(ObjectPlacer.load_kinds(CedarDeepWorld.OBJECTS_PATH), true)
	kinds.merge(ObjectPlacer.load_kinds(OBJECTS_PATH), true)
	kinds.merge(ObjectPlacer.load_kinds(FARSHORE_PATH), true)
	objects = ObjectPlacer.new()
	objects.name = "Objects"
	add_child(objects)
	objects.build(layout.data["objects"], kinds, height_at)
	_build_limbs(kinds)
	var mirror := Machine.create("coast_moon_mirror", "narrows_mirror")
	mirror.position = Vector3(
		MIRROR_SPOT.x, height_at.call(MIRROR_SPOT.x, MIRROR_SPOT.y), MIRROR_SPOT.y
	)
	add_child(mirror)
	VillageLights.build(objects, layout.data, height_at)
	VillageLife.build(objects, PEOPLE_PATH, height_at)
	var caulker := LittleDweller.create("klabautermann", CAULKER_SPOT, -54.0)
	caulker.night_only = true
	caulker.shy_radius = 7.0
	add_child(caulker)
	var walls := GorgeWalls.new()
	walls.name = "RockWalls"
	walls.use(ROCK_DIR, ROCK_TILES, DATA_DIR + "narrows_boulders.json")
	add_child(walls)
	walls.build(LandDressing.load_rules(dressing_path).get("patches", {}), ROCK_LOOK)
	# One material for walls, boulders and cave: most of the strait is rock on screen.
	(walls.get_child(0) as MeshInstance3D).material_override.set_shader_parameter(
		"skip_unseen", true
	)
	var cave := ScyllaCave.new()
	cave.name = "ScyllaCave"
	add_child(cave)
	cave.build((walls.get_child(0) as MeshInstance3D).material_override)
	LevelDecks.build(self, layout.data["decks"])
	_build_lift()
	_build_whirlpool()
	_add_sounds()


## Solid limbs for the kinds that bend out of their collision box (the twisted pines): a capsule
## for every stretch of the `limbs` points of the kind, in metres of the unscaled piece.
func _build_limbs(kinds: Dictionary) -> void:
	var body := StaticBody3D.new()
	body.name = "Limbs"
	body.collision_layer = ObjectPlacer.LAYER_WORLD
	add_child(body)
	for item: Dictionary in layout.data["objects"]:
		var info: Dictionary = kinds.get(item["k"], {})
		if not info.has("limbs"):
			continue
		var x := float(item["x"])
		var z := float(item["z"])
		var ground := float(item["y"]) if item.has("y") else height_at(x, z)
		var turn := Basis(Vector3.UP, deg_to_rad(float(item["yaw"])))
		var scale_by := float(item.get("s", 1.0))
		var points: Array[Vector3] = []
		for point: Array in info["limbs"]:
			var local := Vector3(point[0], point[1], point[2])
			points.append(Vector3(x, ground, z) + turn * local * scale_by)
		var radius := float(info["limb_radius"]) * scale_by
		for i in range(1, points.size()):
			var way := points[i] - points[i - 1]
			var capsule := CapsuleShape3D.new()
			capsule.radius = radius
			capsule.height = way.length() + radius * 2.0
			var part := CollisionShape3D.new()
			part.shape = capsule
			part.position = (points[i - 1] + points[i]) * 0.5
			part.quaternion = Quaternion(Vector3.UP, way.normalized())
			body.add_child(part)


## The hoist between the top step of the harbour and the sail terrace.
func _build_lift() -> void:
	var lift: Node3D = TERRACE_LIFT.new()
	lift.name = "TerraceLift"
	add_child(lift)
	lift.build(layout.data["lift"])


## The houses of the harbour with a furnished inside, each with its doors in meta "doors".
func _furnished_houses() -> Array[Node3D]:
	return HouseRooms.furnish(objects, ROOMS_PATH)


## The whirl that drinks the sea down, [x, z, radius].
func _build_whirlpool() -> void:
	var spec: Array = layout.data["whirlpool"]
	var disc := PlaneMesh.new()
	disc.size = Vector2.ONE * float(spec[2]) * 2.0
	disc.subdivide_width = WHIRL_RINGS
	disc.subdivide_depth = WHIRL_RINGS
	var paint := ShaderMaterial.new()
	paint.shader = WHIRL_SHADER
	paint.set_shader_parameter("ripples", ChimneySmoke.FLOW_NOISE)
	disc.material = paint
	var whirl := MeshInstance3D.new()
	whirl.name = "Whirlpool"
	whirl.mesh = disc
	whirl.position = Vector3(float(spec[0]), layout.water_level() + 0.12, float(spec[1]))
	whirl.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(whirl)


## The harbour over the whole land, and each voice where its piece stands.
func _add_sounds() -> void:
	var bed := LandAudio.new()
	bed.name = "LandAudio"
	bed.ambience = load(HARBOUR_BED)
	add_child(bed)
	var voices := NarrowsAudio.new()
	voices.name = "NarrowsVoices"
	add_child(voices)
	voices.setup(layout.data, height_at, layout.water_level())
