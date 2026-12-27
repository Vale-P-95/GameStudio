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
## Boulders that stand lower than this over the low sea are washed by spray (m), and the moss of
## the cliffs does not live on them.
const SPRAY := 1.2
const SPRAY_MOSS := -0.35
## Index of the ground layers in `_terrain_layers`.
const LAYER_SAND := 2
const LAYER_SHINGLE := 3
const LAYER_STONE := 4
const LAYER_SALT := 5
## Beach that rises more than this between two vertices is the foot of a cliff (m): bare rock.
const SCARP_RISE := 0.9
## The scarps are looked for this far from the drawn foot of the cliff (m).
const SCARP_REACH := 5
## Half width of the painted band and of its soft border, by path kind (m).
const PAINTED_PATHS := {"road": [1.2, 1.8], "trail": [0.6, 1.0], "street": [0.9, 0.8]}
const GROUND_NORMAL_DEPTH := 0.9
## The waves leave their cobbles in a bank between these heights over the low sea (m): the first
## and the last are its soft ends.
const SHINGLE_BAND: Array[float] = [-0.10, 0.12, 0.45, 0.85]
## How far from the water line the bank is looked for (m), and how long its cusps are (m).
const SHINGLE_REACH := 14
const SHINGLE_CUSPS := 17.0
## Nobody wades through loose cobbles twice: the paths stay clear of them (m).
const SHINGLE_OFF_PATHS := 2.2
## Share of the overlay from which a ground vertex holds the shingle, and grows no grass.
const SHINGLE_LEAST := 0.62
## Brine splashes and dries this far around a salt pan or a drying mat (m).
const SALT_SPILL := {"coast_salt_pans": 4.4, "coast_salt_mats": 2.2}
## Sand reaches this far under the sea and under the foot of the cliffs (m).
const SAND_UNDER_SEA := 26.0
const SAND_UNDER_CLIFF := 1.0
## Pieces of sculpted rock by place (gen_rock.py).
const ROCK_TILES := {"harbour": 8, "lee": 7, "south": 8, "windward": 9, "west": 7, "terraces": 4}
## The rock of the plate narrows-1: big grey-buff slabs, violet-blue in the shade.
const ROCK_LOOK := {
	"rock": "narrows_gorge_cliff",
	"rock_tint": Vector3(1.29, 1.21, 0.98),
	"rock_hue": 0.55,
	"rock_metres": 6.5,
	"rock_depth": 0.3,
	"crease_light": 0.78,
	"relief": 1.2,
	"moss_gain": 0.20,
	"moss_light": Color("#A4BC48"),
	"moss_deep": Color("#4C6C38"),
	"ink_color": Color("#403B66"),
	"shadow_tint": Color(0.50, 0.49, 0.72),
}
const SEA_LOOK := {
	"deep_color": Color("#08506E"),
	"shallow_color": Color("#38BDB8"),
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
	"fresnel_strength": 0.3,
	"fresnel_color": Color("#3A86BE"),
	"reflection_strength": 0.85,
}
## Ground the tide flats are searched over (x, z, width, depth in metres).
const FLATS_AREA := Rect2i(-96, -192, 192, 384)
## Side of the sheet of the sea, to the horizon (m).
const SEA_SIZE := 6000.0
const WHIRL_SHADER := preload("res://assets/art/shaders/whirlpool.gdshader")
const WHIRL_RINGS := 40
## The stones of the reef and of the beach: small sea stacks with the mark of the tide on them, in
## place of the mossy stones of the gorges (narrows_objects.json gives them their model).
const REEF_SHADER := preload("res://assets/art/shaders/narrows_reef.gdshader")
## The reef is the rock of the gorge walls.
const REEF_LOOK := {"library": "narrows_gorge_cliff", "library_metres": 3.0, "library_depth": 0.16}
const REEF_KINDS := "mountain_gorge_rock"
## The sea cave of the windward shore is one piece of the kit, cut out of the same cliffs.
const COVE_KIND := "coast_cove_rock"
const COVE_ROCK := "M_NR_CliffRock"
## Shallow brine of the salt pans: still, clear, lighter than the sea.
const PANS_KINDS := "coast_salt_pans"
const BRINE := {
	"deep_color": Color("#5FB9B4"),
	"shallow_color": Color("#A9DDD0"),
	"sky_shine": 0.22,
	"alpha_shallow": 0.34,
	"alpha_deep": 0.52,
	"depth_fade": 0.35,
	"wave_strength": 0.12,
	"foam_strength": 0.0,
}
## How much the grey detail of the old ground shows over the painted plate, which has its own.
const GROUND_DETAIL := 0.12
## The paving comes from the library, warmer than the slabs of the plate.
const PAVING_TINT := Color(0.86, 0.82, 0.96)
## Salt is white under the warm light of the land.
const SALT_TINT := Color(0.92, 0.97, 1.20)
const THEME := "res://audio/music/mus_narrows_theme_01.ogg"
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
	ground_plate = "narrows"
	terrain_detail = "res://assets/art/environments/terrain/detail/terrain_mud_detail.png"
	ground.painted_paths = PAINTED_PATHS
	ground.path_layer = LAYER_SAND
	ground.bare_layers = [LAYER_STONE, LAYER_SAND, LAYER_SHINGLE, LAYER_SALT]


## Headland turf with its rock teeth, rock on the steep ground, sand on the beaches and where feet
## wore the thin turf away, the shingle of the waves, slabs of the terraces, salt of the pans.
func _terrain_layers() -> Array:
	return [
		["terrace", Color("#A09A50")],
		["slate", Color("#8C7A70")],
		["silt", Color("#D8B888")],
		["shingle", Color("#7E8C84")],
		["hp_paving", Color("#B0A090")],
		["salt", Color("#E4DED2")],
	]


func _make_terrain_assets() -> Terrain3DAssets:
	var assets := super._make_terrain_assets()
	for i in assets.get_texture_count():
		assets.get_texture_asset(i).normal_depth = GROUND_NORMAL_DEPTH
	return assets


func _build_terrain() -> void:
	super._build_terrain()
	terrain.material.set_shader_param("detail_strength", GROUND_DETAIL)
	terrain.assets.get_texture_asset(LAYER_STONE).albedo_color = PAVING_TINT
	terrain.assets.get_texture_asset(LAYER_SALT).albedo_color = SALT_TINT


func _paint_ground() -> void:
	ground.paint_paths()
	_paint_beach("east", "east_sand", 1.0)
	_paint_beach("west", "west_sand", -1.0)
	ground.paint_line(layout.data["paths"]["sandbar"]["pts"], 16.0, 4.0, LAYER_SAND)
	for shore: String in ["east", "west"]:
		_paint_shingle(layout.data["lines"][shore][0])
	_paint_salt()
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
	_bare_scarps(layout.data["lines"][cliff][0])


## Where the beach climbs into the cliff behind it the ground pokes out in steep teeth: they are
## rock like the wall, not sand.
func _bare_scarps(cliff: Array) -> void:
	var data := terrain.data
	for i in range(1, cliff.size()):
		var a := Vector2(cliff[i - 1][0], cliff[i - 1][1])
		var b := Vector2(cliff[i][0], cliff[i][1])
		for step in ceili(a.distance_to(b)):
			var on := Vector2i(a.move_toward(b, step).round())
			for x in range(on.x - SCARP_REACH, on.x + SCARP_REACH + 1):
				var spot := Vector3(x, 0.0, on.y)
				if not data.has_regionp(spot) or data.get_control_overlay_id(spot) != LAYER_SAND:
					continue
				var here := height_at(x, on.y)
				var rise := maxf(
					absf(height_at(x + 1.0, on.y) - here), absf(height_at(x - 1.0, on.y) - here)
				)
				rise = maxf(rise, absf(height_at(x, on.y + 1.0) - here))
				rise = maxf(rise, absf(height_at(x, on.y - 1.0) - here))
				if rise > SCARP_RISE:
					data.set_control_auto(spot, true)


## The bank of cobbles the waves throw up along the water line: in cusps, thinning out seawards,
## where the ebb drags the small ones back, and landwards, where only storms reach.
func _paint_shingle(shore: Array) -> void:
	var sea := layout.water_level()
	var done: Dictionary[Vector2i, bool] = {}
	for i in range(1, shore.size()):
		var a := Vector2(shore[i - 1][0], shore[i - 1][1])
		var b := Vector2(shore[i][0], shore[i][1])
		for step in ceili(a.distance_to(b)):
			var on := Vector2i(a.move_toward(b, step).round())
			for x in range(on.x - SHINGLE_REACH, on.x + SHINGLE_REACH + 1):
				for z in range(on.y - 1, on.y + 2):
					if done.has(Vector2i(x, z)):
						continue
					done[Vector2i(x, z)] = true
					_shingle_at(Vector2(x, z), sea)


func _shingle_at(at: Vector2, sea: float) -> void:
	var data := terrain.data
	var spot := Vector3(at.x, 0.0, at.y)
	if not data.has_regionp(spot) or data.get_control_auto(spot):
		return
	if data.get_control_overlay_id(spot) != LAYER_SAND or data.get_control_blend(spot) < 0.9:
		return
	var over := height_at(at.x, at.y) - sea
	var held := smoothstep(SHINGLE_BAND[0], SHINGLE_BAND[1], over)
	held *= 1.0 - smoothstep(SHINGLE_BAND[2], SHINGLE_BAND[3], over)
	if held <= 0.0:
		return
	held *= smoothstep(0.0, 1.5, _off_paths(at) - SHINGLE_OFF_PATHS)
	held *= (
		0.75 + 0.45 * sin(at.y * TAU / SHINGLE_CUSPS + ground.wear.get_noise_2d(at.y, 0.0) * 5.0)
	)
	held += ground.wear.get_noise_2d(at.x * 0.8, at.y * 0.8) * 0.25
	if held < 0.32:
		return
	data.set_control_base_id(spot, LAYER_SAND)
	data.set_control_overlay_id(spot, LAYER_SHINGLE)
	data.set_control_blend(spot, clampf(held + 0.25, SHINGLE_LEAST, 1.0))


## Distance from the nearest path (m).
func _off_paths(at: Vector2) -> float:
	var nearest := INF
	var paths := layout.paths()
	for key: String in paths:
		var points: Array = paths[key]["pts"]
		for i in range(1, points.size()):
			var a := Vector2(points[i - 1][0], points[i - 1][1])
			var b := Vector2(points[i][0], points[i][1])
			var on := Geometry2D.get_closest_point_to_segment(at, a, b)
			nearest = minf(nearest, at.distance_to(on))
	return nearest


## White crust where sea water dries: around the salt pans and under the mats of the beach.
func _paint_salt() -> void:
	var data := terrain.data
	for item: Dictionary in layout.data["objects"]:
		var spill := 0.0
		for kind: String in SALT_SPILL:
			if String(item["k"]).begins_with(kind):
				spill = SALT_SPILL[kind]
		if spill <= 0.0:
			continue
		var middle := Vector2(item["x"], item["z"])
		var reach := ceili(spill) + 2
		for x in range(floori(middle.x) - reach, ceili(middle.x) + reach + 1):
			for z in range(floori(middle.y) - reach, ceili(middle.y) + reach + 1):
				var spot := Vector3(x, 0.0, z)
				if data.get_control_overlay_id(spot) == LAYER_STONE:
					continue
				var away := Vector2(x, z).distance_to(middle)
				away += ground.wear.get_noise_2d(x, z) * 2.4
				var crust := 1.0 - smoothstep(spill - 0.8, spill + 1.0, away)
				if crust < 0.3:
					continue
				data.set_control_auto(spot, false)
				data.set_control_base_id(spot, LAYER_SAND)
				data.set_control_overlay_id(spot, LAYER_SALT)
				data.set_control_blend(spot, maxf(crust, SHINGLE_LEAST))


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
	# Off the sandbar the strait is ten metres deep: she swims it, she does not walk on its bed.
	_build_swim_depth()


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
	_dress_reef()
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
	_wear(COVE_KIND, COVE_ROCK, (walls.get_child(0) as MeshInstance3D).material_override)
	_wear(PANS_KINDS, KitLibrary.WATER_MATERIAL, _brine())
	_scour_boulders(walls)
	var cave := ScyllaCave.new()
	cave.name = "ScyllaCave"
	add_child(cave)
	cave.build((walls.get_child(0) as MeshInstance3D).material_override)
	LevelDecks.build(self, layout.data["decks"])
	_build_lift()
	_build_whirlpool()
	_add_sounds()


## The boulders of the beach are bare rock: spray and salt keep the moss of the cliffs off them.
func _scour_boulders(walls: GorgeWalls) -> void:
	var bare: ShaderMaterial = null
	for node in walls.find_children("Boulders_*", "MultiMeshInstance3D", false, false):
		var group := node as MultiMeshInstance3D
		var top := -INF
		for i in group.multimesh.instance_count:
			top = maxf(top, group.multimesh.get_instance_transform(i).origin.y)
		if top > layout.water_level() + SPRAY:
			continue
		if bare == null:
			bare = group.material_override.duplicate()
			bare.set_shader_parameter("moss_gain", SPRAY_MOSS)
		group.material_override = bare


## Lays `paint` on the surfaces called `label` of every piece whose kind starts with `kind`, at
## all its levels of detail.
func _wear(kind: String, label: String, paint: Material) -> void:
	for group in objects.find_children(kind + "*", "MultiMeshInstance3D", true, false):
		var piece := (group as MultiMeshInstance3D).multimesh.mesh
		for i in piece.get_surface_count():
			var plain := piece.surface_get_material(i)
			if plain != null and plain.resource_name == label:
				piece.surface_set_material(i, paint)


func _brine() -> ShaderMaterial:
	var water := StorybookAtmosphere.make_water_material("river")
	StorybookAtmosphere.drop_mirror(water)
	for key: String in BRINE:
		water.set_shader_parameter(key, BRINE[key])
	water.resource_name = KitLibrary.WATER_MATERIAL
	return water


## The stones of the reef wear the mark of the tide.
func _dress_reef() -> void:
	var rock := ShaderMaterial.new()
	rock.shader = REEF_SHADER
	rock.set_shader_parameter("sea", layout.water_level())
	LibraryRock.wear(rock, REEF_LOOK)
	for group in objects.find_children(REEF_KINDS + "*", "MultiMeshInstance3D", true, false):
		(group as MultiMeshInstance3D).material_override = rock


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


## The land's own theme over its ambience (design/audio/identita-musicale.md).
static func land_audio() -> LandAudio:
	return LandAudio.create(THEME, HARBOUR_BED)


## The theme and the harbour over the whole land, and each voice where its piece stands.
func _add_sounds() -> void:
	add_child(land_audio())
	var voices := NarrowsAudio.new()
	voices.name = "NarrowsVoices"
	add_child(voices)
	voices.setup(layout.data, height_at, layout.water_level())
