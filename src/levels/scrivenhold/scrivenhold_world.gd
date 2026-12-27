## Scrivenhold, the capital of the Chancellery, built at runtime from `scrivenhold_layout.json`
## (design/levels/scrivenhold/scrivenhold-level-design.md): the camp outside the walls, the gate of
## the guardians, the avenue that climbs five terraces beside its canal, the market on two levels
## and the clock garden that joins them. It reuses the generic parts of StillmereWorld.
class_name ScrivenholdWorld
extends StillmereWorld

const DATA_DIR := "res://src/levels/scrivenhold/data/"
const OBJECTS_PATH := DATA_DIR + "scrivenhold_objects.json"
const ROOMS_PATH := DATA_DIR + "scrivenhold_rooms.json"
const PEOPLE_PATH := DATA_DIR + "scrivenhold_people.json"
const SERVICES_PATH := DATA_DIR + "scrivenhold_services.json"
const ASSET_DIR := "res://assets/art/3d/environments/scrivenhold/"
## Index of the ground layers in `_terrain_layers`.
const LAYER_GRAVEL := 2
const LAYER_COBBLE := 3
const LAYER_PAVING := 4
## Ground layer of the names used by the `paved` list of the layout.
const PAVED_LAYERS := {"cobble": LAYER_COBBLE, "paving": LAYER_PAVING}
## Half width of the painted band and of its soft border, by path kind (m). The streets are
## paved already by the `paved` areas.
const PAINTED_PATHS := {"road": [2.0, 1.8], "trail": [0.8, 1.1]}
const GROUND_NORMAL_DEPTH := 1.0
## The grain of the hills close to the camera, kept faint: on cut stone it reads as orange peel.
const GRAIN_STRENGTH := 0.15
## Ink-blue water between stone banks, still enough to mirror the lamps.
## The water that spills over the locks: clear and blue as the canal, white only in its threads. In
## the full sun of the square the snowy white of the great falls burnt out.
const LOCK_LOOK := {
	"white_color": Color("#A9B6C4"),
	"boil_color": Color("#A2B0C0"),
	"mid_color": Color("#6E86A6"),
	"deep_color": Color("#2B3F6E"),
	"clear": 0.12,
	"strands": 2.2,
	"soft_foot": 1.0,
}
const CANAL_LOOK := {
	"deep_color": Color("#101A48"),
	"shallow_color": Color("#27407C"),
	"foam_color": Color("#C6D2F0"),
	"depth_fade": 1.4,
	"alpha_shallow": 0.86,
	"alpha_deep": 0.97,
	"sky_shine": 0.22,
	"foam_distance": 0.05,
	"foam_strength": 0.2,
	"wave_scale": 0.22,
	"wave_strength": 0.22,
	"reflection_strength": 0.9,
}
const CITY_BED := "res://audio/ambience/amb_scrivenhold_01.ogg"
const CANAL_BED := "res://audio/ambience/amb_plains_stream_01.ogg"
const LOCK_REACH := 30.0
## Unseen ledge under the water, along both walls of the canal: from the bed (2.2 m under the quay)
## the parapet is out of reach, so Wren could never leave the water.
const CANAL_LEDGE_WIDTH := 0.6
const CANAL_LEDGE_DEPTH := 0.35
const CANAL_HALF_CLEAR := 1.66
const CANAL_BED_DROP := 2.2
## Height of the quay over the water (m).
const CANAL_QUAY_RISE := 1.27
## Pieces of the street that keep the rain: they mirror the lamps.
const WET_PIECES: Array[String] = [
	"hold_kerb_400",
	"hold_paving_grey",
	"hold_flags_400",
	"hold_flags_400_b",
	"hold_square_inlay",
	"hold_grand_stairs",
	"hold_stair_block_160",
	"hold_stair_block_320",
]
## The light stone of the kit under the blue evening of the avenue.
const WET_TINT := Color(0.74, 0.80, 0.95)
const WETNESS := 0.85
## The avenue is laid with the setts of the plate: the ones of the ground layer, so they cost no
## video memory, with their relief. They take the place of the old modelled slabs, piece by piece.
const SETTS := "hold_cobbles_400"
const SETTS_SHADER := preload("res://assets/art/shaders/library3d.gdshader")
const SETTS_TOP := 0.06
const SETTS_DEPTH := 0.06
const SETTS_TINT := Color(0.90, 0.92, 0.84)
## Setts of the avenue after the rain, by night; the sun dries them.
const SETTS_WET := 0.6
## Outside the walls the pavement lasts where carts and feet kept the meadow off it: whole beside
## the road through the gate, eaten by grass farther away (m from the middle of the road).
const GATE_ROAD := 1.5
const GATE_WHOLE := 4.0
const GATE_GONE := 15.0
## South of this line lies the ground outside the walls, and here the setts give way to the gravel.
const WALL_FOOT := 95.6
const APRON_END := 110.0
const APRON_FADE := 5.0
## Setts that still show through the grass at the foot of the wall.
const OVERGROWN := 0.34
## Glow of the glass of the street lamps.
const LAMP_GLASS := 6.0
## Relief of the pale limestone: at full strength its brush strokes read as rust in the low sun.
const LIMESTONE_RELIEF := 0.35
const DRESSED := "scrivenhold_stone"

var objects: ObjectPlacer


func _ready() -> void:
	add_to_group(RainWeather.STONE_GROUP)
	super._ready()
	# The rows of houses hide most of the city from the streets.
	get_viewport().use_occlusion_culling = true


func _exit_tree() -> void:
	super._exit_tree()
	get_viewport().use_occlusion_culling = false


func _init() -> void:
	# The streets are narrow: a shorter reach of the shadows is lighter and finer.
	shadow_filter = RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM
	shadow_distance = 120.0
	layout_path = DATA_DIR + "scrivenhold_layout.json"
	heightmap_path = DATA_DIR + "scrivenhold_height.r16"
	lighting_path = DATA_DIR + "scrivenhold_light_presets.json"
	dressing_path = DATA_DIR + "scrivenhold_dressing.json"
	landing_path = ""
	spawn_poi = "K01"
	start_preset = "hold_dusk"
	kit_grime = 0.85
	kit_atlas = "scrivenhold"
	ground_plate = "scrivenhold"
	terrain_detail = "res://assets/art/environments/terrain/detail/terrain_hill_detail.png"
	ground.painted_paths = PAINTED_PATHS
	ground.path_layer = LAYER_GRAVEL
	ground.bare_layers = [LAYER_COBBLE, LAYER_PAVING]


## Meadow outside the walls and in the clock garden, slate on steep ground, gravel on the road,
## slate setts of the city, flags of the market. Painted from the plate of the rocks and terrains
## (tools/art/scrivenhold_masonry.py), which also gives their size.
func _terrain_layers() -> Array:
	return [
		["terrace", Color("#7F9A4E")],
		["slate", Color("#6C7FA3")],
		["gravel", Color("#8E8778")],
		["cobble", Color("#8E8C86")],
		["hp_paving", Color("#C2B8A3")],
	]


func _make_terrain_assets() -> Terrain3DAssets:
	var assets := super._make_terrain_assets()
	for i in assets.get_texture_count():
		var asset: Terrain3DTextureAsset = assets.get_texture_asset(i)
		asset.normal_depth = GROUND_NORMAL_DEPTH
	return assets


## The anti-repetition of the lands turns and shifts a texture from one cell to the next: right for
## earth and grass, but it breaks the courses of a pavement in the middle of a stone.
func _build_terrain() -> void:
	super._build_terrain()
	for i: int in [LAYER_COBBLE, LAYER_PAVING]:
		var paving := terrain.assets.get_texture_asset(i)
		paving.detiling_rotation = 0.0
		paving.detiling_shift = 0.0
	terrain.material.set_shader_param("detail_strength", GRAIN_STRENGTH)


func _paint_ground() -> void:
	ground.paint_paths()
	var areas: Array[Rect2] = []
	for area: Array in layout.data["paved"]:
		var low := Vector2(area[0], area[1])
		var high := Vector2(area[2], area[3])
		var corners := [[low.x, low.y], [high.x, low.y], [high.x, high.y], [low.x, high.y]]
		ground.paint_area(corners, PAVED_LAYERS[area[4]])
		areas.append(Rect2(low, high - low))
	ground.fray_edges(areas, [LAYER_COBBLE, LAYER_PAVING])
	_wear_the_apron()


## The pavement in front of the gate has no straight edge: the grass grows back between the setts
## where nobody walks, and the gravel of the road is trodden into its last courses.
func _wear_the_apron() -> void:
	var data := terrain.data
	for area: Array in layout.data["paved"]:
		if float(area[3]) <= WALL_FOOT or PAVED_LAYERS[area[4]] != LAYER_COBBLE:
			continue
		for x in range(ceili(area[0]), floori(area[2]) + 1):
			for z in range(ceili(WALL_FOOT), floori(area[3]) + 1):
				var spot := Vector3(x, 0.0, z)
				var worn := ground.wear.get_noise_2d(x * 1.7, z * 1.7)
				var away := absf(x - GATE_ROAD) + worn * 6.0
				var kept := 1.0 - smoothstep(GATE_WHOLE, GATE_GONE, away)
				# Its far end, all but the lane of the wheels, thins out too.
				var to_end := APRON_END - z + worn * 4.0
				kept *= smoothstep(-0.5, APRON_FADE, to_end)
				kept = maxf(
					kept, OVERGROWN * smoothstep(-0.1, 0.5, worn) * smoothstep(0.0, 3.0, to_end)
				)
				if absf(x - GATE_ROAD) < PAINTED_PATHS["road"][0] + 1.0 + worn:
					_wear_the_lane(spot, kept)
				else:
					data.set_control_blend(spot, kept)


func _build_level_content() -> void:
	# Barrels, carts and benches come from the Hollow Plains, the camp fire from the Cedar Deep.
	var kinds := ObjectPlacer.load_kinds(HollowPlainsWorld.OBJECTS_PATH)
	kinds.merge(ObjectPlacer.load_kinds(CedarDeepWorld.OBJECTS_PATH), true)
	kinds.merge(ObjectPlacer.load_kinds(OBJECTS_PATH), true)
	objects = ObjectPlacer.new()
	objects.name = "Objects"
	add_child(objects)
	objects.build(layout.data["objects"], kinds, height_at)
	_dress_the_stone()
	_lay_the_setts()
	_build_occluders()
	VillageLights.build(objects, layout.data, height_at)
	VillageLife.build(objects, PEOPLE_PATH, height_at)
	WetStreet.build(self, layout.data)
	LevelDecks.build(self, layout.data["decks"])
	_build_canal()
	_build_locks()
	var bed := LandAudio.new()
	bed.name = "LandAudio"
	bed.ambience = load(CITY_BED)
	add_child(bed)
	var voices := ScrivenholdAudio.new()
	voices.name = "CityVoices"
	voices.setup(layout.data["objects"])
	add_child(voices)
	add_child(LandServices.create(SERVICES_PATH, height_at))


## The houses of the city with a furnished inside: the bindery, the lock house and four wings.
func _furnished_houses() -> Array[Node3D]:
	var houses := HouseRooms.furnish(objects, ROOMS_PATH)
	for house in objects.buildings():
		for door: Dictionary in house.get_meta(&"doors"):
			if door.has("room") and not house in houses:
				houses.append(house)
	return houses


## The materials of the city: wet stone on the avenue, since it has just rained, and brighter
## glass in the street lamps.
func _dress_the_stone() -> void:
	for piece in WET_PIECES:
		_retouch(piece, WET_TINT, "wet", WETNESS)
	for inked: bool in [false, true]:
		KitSurface.limestone(inked).normal_scale = LIMESTONE_RELIEF
	_retouch("hold_street_lamp", Color.WHITE, "glow_energy", LAMP_GLASS)


## Under the wheels setts turn into gravel, never into grass: the stronger of the two is the
## overlay, and it always holds more than a meadow would grow on.
func _wear_the_lane(spot: Vector3, kept: float) -> void:
	var stone := kept >= 0.5
	terrain.data.set_control_base_id(spot, LAYER_GRAVEL if stone else LAYER_COBBLE)
	terrain.data.set_control_overlay_id(spot, LAYER_COBBLE if stone else LAYER_GRAVEL)
	terrain.data.set_control_blend(
		spot, maxf(kept if stone else 1.0 - kept, LandGround.GRASS_PAINT_LIMIT)
	)


## One flat sheet for every slab of the avenue, at every distance: the relief is in the material,
## which follows the world, so the courses run on from one sheet to the next.
func _lay_the_setts() -> void:
	var setts := ShaderMaterial.new()
	setts.shader = SETTS_SHADER
	for pair: Array in [["albedo_height", "albedo"], ["normal_rough", "normal"]]:
		setts.set_shader_parameter(
			pair[0], load(GroundPlates.path(ground_plate, "cobble", pair[1]))
		)
	# As the terrain, which halves the scale of its layers.
	setts.set_shader_parameter("tile_m", GroundPlates.metres(ground_plate)["cobble"] * 2.0)
	setts.set_shader_parameter("depth_m", SETTS_DEPTH)
	setts.set_shader_parameter("tint", SETTS_TINT)
	# Reading another part of the tile from afar would lay the courses over one another.
	setts.set_shader_parameter("far_break", 0.0)
	var sheet := PlaneMesh.new()
	sheet.size = Vector2.ONE * 4.0
	sheet.center_offset.y = SETTS_TOP
	sheet.material = setts
	for group in objects.find_children(SETTS + "*", "MultiMeshInstance3D", true, false):
		(group as MultiMeshInstance3D).multimesh.mesh = sheet
	var clock := Timer.new()
	clock.name = "SettsDrying"
	clock.wait_time = WetStreet.UPDATE_EVERY
	clock.autostart = true
	clock.timeout.connect(_dry_the_setts.bind(setts))
	add_child(clock)


func _dry_the_setts(setts: ShaderMaterial) -> void:
	var day := get_node_or_null("DayNightCycle") as DayNightCycle
	if day != null:
		var sunny := 1.0 - WetStreet.streak_share(day.time_of_day)
		setts.set_shader_parameter("wet", SETTS_WET * (1.0 - sunny))


## Gives the solid surfaces of a piece their own copy of the kit material.
func _retouch(piece: String, tint: Color, key: String, value: float) -> void:
	for level in KitLibrary.LOD_SUFFIXES.size():
		var mesh := KitLibrary.mesh(piece, level)
		for i in mesh.get_surface_count():
			var before := mesh.surface_get_material(i) as ShaderMaterial
			if before != null and before.resource_name == KitLibrary.SOLID_MATERIAL:
				var after := KitSurface.tinted(before, tint)
				after.set_shader_parameter(key, value)
				# The name marks the work as done: the meshes stay in memory between two visits.
				after.resource_name = DRESSED
				mesh.surface_set_material(i, after)


## Plain boxes inside the houses, [middle, size, yaw]: what stands behind them is not drawn.
func _build_occluders() -> void:
	var holder := Node3D.new()
	holder.name = "Occluders"
	add_child(holder)
	for spec: Array in layout.data["occluders"]:
		var box := BoxOccluder3D.new()
		box.size = Vector3(spec[1][0], spec[1][1], spec[1][2])
		var occluder := OccluderInstance3D.new()
		occluder.occluder = box
		occluder.position = Vector3(spec[0][0], spec[0][1], spec[0][2])
		occluder.rotation.y = deg_to_rad(float(spec[2]))
		holder.add_child(occluder)


## One sheet of water for each stretch of the canal, between two locks.
func _build_canal() -> void:
	var material := StorybookAtmosphere.make_water_material("ford")
	for key: String in CANAL_LOOK:
		material.set_shader_parameter(key, CANAL_LOOK[key])
	for i in layout.data["canal"].size():
		var reach: Dictionary = layout.data["canal"][i]
		var plane := PlaneMesh.new()
		plane.size = Vector2(float(reach["width"]), float(reach["south"]) - float(reach["north"]))
		plane.subdivide_depth = 12
		var water := MeshInstance3D.new()
		water.name = "Canal%d" % i
		water.mesh = plane
		water.material_override = material
		water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var middle := (float(reach["south"]) + float(reach["north"])) * 0.5
		water.position = Vector3(float(reach["x"]), float(reach["y"]), middle)
		add_child(water)
	_build_canal_ledges()


## The ledge of every stretch of the canal (CANAL_LEDGE_WIDTH): a slab from the bed to just
## under the water, against each wall.
func _build_canal_ledges() -> void:
	var body := StaticBody3D.new()
	body.name = "CanalLedges"
	body.collision_layer = ObjectPlacer.LAYER_WORLD
	add_child(body)
	for reach: Dictionary in layout.data["canal"]:
		var bed := float(reach["y"]) + CANAL_QUAY_RISE - CANAL_BED_DROP
		var top := float(reach["y"]) - CANAL_LEDGE_DEPTH
		var box := BoxShape3D.new()
		var length := float(reach["south"]) - float(reach["north"])
		box.size = Vector3(CANAL_LEDGE_WIDTH, top - bed, length)
		var middle := (float(reach["south"]) + float(reach["north"])) * 0.5
		for side: float in [-1.0, 1.0]:
			var part := CollisionShape3D.new()
			part.shape = box
			var x := float(reach["x"]) + side * (CANAL_HALF_CLEAR - CANAL_LEDGE_WIDTH * 0.5)
			part.position = Vector3(x, (top + bed) * 0.5, middle)
			body.add_child(part)


func _build_locks() -> void:
	var falls: Array = layout.data["falls"]
	for i in falls.size():
		var spec: Dictionary = falls[i]
		var fall := Waterfall.new()
		fall.name = "LockFall%d" % i
		fall.position = Vector3(float(spec["x"]), float(spec["top"]), float(spec["z"]))
		fall.setup(
			float(spec["width"]), float(spec["top"]) - float(spec["foot"]), 0.0, false, LOCK_LOOK
		)
		add_child(fall)
		var spot := LandSpot.new()
		spot.stream = load(CANAL_BED)
		spot.position = Vector3(float(spec["x"]), float(spec["foot"]) + 0.5, float(spec["z"]))
		spot.max_distance = LOCK_REACH
		spot.unit_size = LOCK_REACH / 8.0
		add_child(spot)
