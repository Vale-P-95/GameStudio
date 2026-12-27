## The coast of the Floe, built at runtime from `floe_layout.json`
## (design/levels/floe/floe-level-design.md): the frozen shelf over a dark sea, the hunters' camp,
## the turquoise cave, the stairs on the bluff and the snowy upland. It reuses the generic parts of
## StillmereWorld.
class_name FloeWorld
extends StillmereWorld

const DATA_DIR := "res://src/levels/floe/data/"
const OBJECTS_PATH := DATA_DIR + "floe_objects.json"
const SERVICES_PATH := DATA_DIR + "floe_services.json"
const PEOPLE_PATH := DATA_DIR + "floe_people.json"
const ASSET_DIR := "res://assets/art/3d/environments/floe/"
## Index of the ground layers in `_terrain_layers`.
const LAYER_SNOW := 0
const LAYER_ROCK := 1
const LAYER_TROD := 2
const LAYER_ICE := 3
const LAYER_BLACK_ICE := 4
const LAYER_SHINGLE := 5
## Half width of the painted band and of its soft border, by path kind (m).
const PAINTED_PATHS := {
	"road": [1.2, 1.6], "trail": [0.55, 1.0], "tracking": [0.35, 0.9], "steps": [0.6, 0.8]
}
const GROUND_NORMAL_DEPTH := 1.0
## The low warm sun turns the cream of the painted snow to sand and the blue of the ice to teal:
## these tints bring the colours in the game back to those of the plate.
const TINTS: Dictionary[int, Color] = {
	LAYER_SNOW: Color(1.02, 1.07, 1.20),
	LAYER_ROCK: Color(0.55, 0.68, 1.0),
	LAYER_TROD: Color(0.80, 0.88, 1.04),
	LAYER_ICE: Color(1.0, 1.04, 1.20),
	LAYER_BLACK_ICE: Color(0.78, 0.90, 1.12),
	LAYER_SHINGLE: Color(1.10, 1.08, 1.10),
}
## Broad patches of slightly different snow, without the straw of the meadows.
const MACRO_TINTS: Array[Color] = [Color(0.94, 0.97, 1.0), Color(1.0, 0.98, 0.97)]
## Half width of the old beach at the foot of the bluff and of its soft border (m), how ragged
## it is and how much snow covers it.
const BEACH := {"core": 1.3, "soft": 1.8, "ragged": 2.2, "snowed": 0.75}
## One wind carved the whole coast: the drifts look the same way, more or less (degrees).
const DRIFT := "floe_snow_drift"
const DRIFT_YAW := 25.0
const DRIFT_SWING := 14.0
const DRIFT_PAINT := {
	"stone": "#EDF6FF", "deep": "#D6E2FA", "lichen": "#FFFFFF", "dust": "#E2EDFF", "ink": "#6C7CB4"
}
## Dressing rules made of ice: they wear the glacier ice of the kit instead of the stone.
const ICE_RULES: Array[String] = ["fl_ridge_a", "fl_ridge_b", "fl_rubble"]
## The pieces of the shelf and of the pack whose flat white caps are snow lying on ice.
const SNOWED_ICE: Array[String] = [
	"floe_shelf_edge_400_a", "floe_shelf_edge_400_b", "floe_sea_ice_c", "floe_sea_ice_field"
]
## The broken plates over a warm spring, and how much less snow lies on them.
const WARM_CRACK := "floe_steam_crack"
const WARM_SWEPT := 0.24
## Frozen ponds (m): full ice up to `deep` over the bottom, none past `rim`; the bottom stands at
## least `above_sea`, or the ice would run down the edge of the shelf. Where the low ground is
## less than `least` of the place there is no pond: a scrap of black on the snow reads as a stain.
const POND := {"deep": 0.2, "rim": 0.55, "above_sea": 0.9, "least": 0.35}
## Ground around what breaks the snow, as [layer, bare half width, soft border] (m): the warm
## water of a spring melts it down to the stones, a crack shows the broken sheet under it.
const RIMS: Dictionary[String, Array] = {
	"floe_spring_pool": [LAYER_SHINGLE, 4.7, 2.6],
	"floe_steam_crack": [LAYER_ICE, 2.6, 2.4],
	"floe_ice_crack": [LAYER_ICE, 1.6, 2.0],
}
## Pieces of sculpted rock by place (gen_rock.py).
const ROCK_TILES := {"camp": 5, "north": 9, "south": 7}
const SNOW_ALBEDO := "res://assets/art/environments/terrain/terrain_snow_albedo.png"
const ROCK_LOOK := {
	"rock": "narrows_gorge_cliff",
	"rock_tint": Vector3(0.80, 0.79, 0.84),
	"rock_hue": 0.3,
	"rock_metres": 5.0,
	"crease_light": 0.62,
	"rock_depth": 0.28,
	"shadow_tint": Color(0.46, 0.52, 0.72),
	"mid_tint": Color(0.94, 0.93, 0.92),
	"light_tint": Vector3(1.24, 1.18, 1.08),
	"moss_gain": 0.0,
	"moss_metres": 5.0,
	"moss_light": Color("#C6D8EC"),
	"moss_deep": Color("#8FB0D4"),
	"cushion_tint": Vector3(0.66, 0.76, 0.94),
	"ink_color": Color("#2A2624"),
}
const SEA_LOOK := {
	"deep_color": Color("#0B2A52"),
	"shallow_color": Color("#15506E"),
	"foam_color": Color("#DDEFF6"),
	"depth_fade": 2.4,
	"alpha_shallow": 0.72,
	"alpha_deep": 0.98,
	"sky_shine": 0.10,
	"foam_distance": 0.16,
	"foam_strength": 0.35,
	"wave_scale": 0.055,
	"wave_strength": 0.75,
	"fresnel_strength": 0.20,
	"fresnel_color": Color("#1C3860"),
	"reflection_strength": 0.22,
}
## Side of the sheet of the sea, to the horizon (m).
const SEA_SIZE := 6000.0
## The sun itself is small and far (one minus the cosine of its radius).
const SUN_DISC := 0.0011
## Width (0-1) and strength of the gold around the sun: the horizon itself is grey, or its orange
## turns the blue dusk mauve.
const SUN_GLOW := Vector2(0.55, 0.75)
const DECK_THICKNESS := 0.16
const THEME := "res://audio/music/mus_floe_theme_01.ogg"
const WIND_BED := "res://audio/ambience/amb_floe_01.ogg"
## Water gurgling under the lip of the ice, two takes in turn along the shore.
const SHORE_BED := "res://audio/ambience/amb_floe_water_%02d.ogg"
const SHORE_SOUND_DB := -2.0
## One point of the shore out of this many has the sound of the water.
const SHORE_SOUND_STEP := 3
const SHORE_SOUND_REACH := 42.0
## Water deeper than this is too cold to swim in: after a moment she is back on the ice (m, s).
const COLD_DEPTH := 0.9
const COLD_SECONDS := 1.4
## The loose plates of ice are no place to give her back to: there may be no way off them. Their
## colliders carry this in the name.
const LOOSE_ICE := "floe_ice_plate"

var ground_memory: GroundMemory
var objects: ObjectPlacer
var _last_dry := Vector3.INF
var _cold_time := 0.0


func _init() -> void:
	layout_path = DATA_DIR + "floe_layout.json"
	heightmap_path = DATA_DIR + "floe_height.r16"
	lighting_path = DATA_DIR + "floe_light_presets.json"
	dressing_path = DATA_DIR + "floe_dressing.json"
	landing_path = ""
	spawn_poi = "I01"
	start_preset = "floe_dusk"
	kit_frost = 0.9
	kit_atlas = "floe"
	terrain_detail = "res://assets/art/environments/ground/floe/snow_detail.png"
	ground.painted_paths = PAINTED_PATHS
	ground.path_layer = LAYER_TROD
	ground.bare_layers = [LAYER_TROD, LAYER_ICE, LAYER_BLACK_ICE, LAYER_SHINGLE]
	ground_plate = "floe"


func _ready() -> void:
	super._ready()
	_freeze_ridges()
	_paint_plates()


## What Wren treads on, for the sound of the steps.
func ground_floor(at: Vector3) -> String:
	var data := terrain.data
	var painted := data.get_control_overlay_id(at)
	if data.get_control_blend(at) < 0.5:
		painted = data.get_control_base_id(at)
	if painted in [LAYER_ICE, LAYER_BLACK_ICE]:
		return "ice"
	return "rock" if painted in [LAYER_ROCK, LAYER_SHINGLE] else "snow"


## Wind-carved snow, bare rock on the steep ground, trodden snow, the broken floes of the edge,
## black ice swept clean, the stones of the old beach.
func _terrain_layers() -> Array:
	return [
		["snow", Color("#C3DBEA")],
		["frostcliff", Color("#716D70")],
		["trodsnow", Color("#B7CCDD")],
		["seaice", Color("#6FAFCE")],
		["blackice", Color("#1C3A56")],
		["shingle", Color("#6A6460")],
	]


func _make_terrain_assets() -> Terrain3DAssets:
	var assets := super._make_terrain_assets()
	for i in assets.get_texture_count():
		assets.get_texture_asset(i).normal_depth = GROUND_NORMAL_DEPTH
	return assets


## GroundPlates takes every tint off: ours go on after it.
func _build_terrain() -> void:
	super._build_terrain()
	for layer in TINTS:
		terrain.assets.get_texture_asset(layer).albedo_color = TINTS[layer]
	for i in MACRO_TINTS.size():
		terrain.material.set_shader_param("macro_variation%d" % (i + 1), MACRO_TINTS[i])


func _paint_ground() -> void:
	# The land ends at the foot of the bluff: the waves sorted its stones before the sea froze.
	for foot: Array in layout.data["lines"]["bluff_foot"]:
		ground.paint_line(
			foot, BEACH["core"], BEACH["soft"], LAYER_SHINGLE, 1.0, BEACH["ragged"], BEACH["snowed"]
		)
	# The swell breaks the edge of the shelf in floes, all the way down to the water.
	ground.paint_line(layout.data["lines"]["coast"][0], 1.8, 2.4, LAYER_ICE)
	# The tide crack between the floating ice and the land: bare blue ice on the walls and the lips.
	for crack: Array in layout.data["lines"].get("crevasse", []):
		ground.paint_line(crack, 3.6, 1.6, LAYER_ICE)
	ground.paint_paths()
	for spot: Array in layout.data["trodden"]:
		var at := [spot[0], spot[1]]
		ground.paint_line([at, at], float(spot[2]) * 0.55, float(spot[2]) * 0.6, LAYER_TROD, 0.9)
	for sheet: Array in layout.data["bare_ice"]:
		_paint_ice(sheet)
	for item: Dictionary in layout.data["objects"]:
		if RIMS.has(item["k"]):
			var rim: Array = RIMS[item["k"]]
			var at := [item["x"], item["z"]]
			ground.paint_line([at, at], rim[1], rim[2], rim[0], 1.0, 1.5, 0.5)


## A sheet of black ice [x, z, half width, half depth], swept clean by the wind. It is water that
## gathered and froze: it fills the lowest ground of its place and never climbs a ridge.
func _paint_ice(sheet: Array) -> void:
	var half := Vector2(float(sheet[2]), float(sheet[3]))
	var core := minf(half.x, half.y)
	var along := half - Vector2.ONE * core
	var at := Vector2(float(sheet[0]), float(sheet[1]))
	var reach := Vector2i((half * 1.2).ceil())
	var heights := {}
	for x in range(int(at.x) - reach.x, int(at.x) + reach.x + 1):
		for z in range(int(at.y) - reach.y, int(at.y) + reach.y + 1):
			var spot := Vector2(x, z)
			var away := spot.distance_to(
				Geometry2D.get_closest_point_to_segment(spot, at - along, at + along)
			)
			away += ground.wear.get_noise_2d(x, z) * minf(core * 0.4, 1.6)
			if away < core * 1.2:
				heights[spot] = Vector2(height_at(x, z), away)
	var shore := float(layout.data["terrain"]["water_level_y"]) + POND["above_sea"]
	var level := pond_level(heights.values(), shore)
	if pond_share(heights.values(), level) < POND["least"]:
		return
	for spot: Vector2 in heights:
		var strength := pond_ice(heights[spot].x - level)
		strength *= 1.0 - smoothstep(core * 0.7, core * 1.2, heights[spot].y)
		if strength > 0.0:
			ground.paint_point(spot, LAYER_BLACK_ICE, strength)


## The lowest of `places` (x is the height, m) that stands above `shore`: the bottom of the pond.
static func pond_level(places: Array, shore: float) -> float:
	var lowest := INF
	for place: Vector2 in places:
		if place.x >= shore:
			lowest = minf(lowest, place.x)
	return lowest


## Part (0..1) of `places` that a pond with its bottom at `level` covers.
static func pond_share(places: Array, level: float) -> float:
	var under := places.filter(func(place: Vector2) -> bool: return pond_ice(place.x - level) > 0.3)
	return float(under.size()) / maxf(places.size(), 1.0)


## How much black ice (0..1) lies on ground `above` the bottom of its pond (m); none below it,
## where the shelf falls to the sea.
static func pond_ice(above: float) -> float:
	if above < 0.0:
		return 0.0
	return 1.0 - smoothstep(float(POND["deep"]), float(POND["rim"]), above)


## The low sun of the north lays a golden glow over the sea.
func _build_environment() -> void:
	super._build_environment()
	environment.fog_sky_affect = 0.06
	var sky := environment.sky.sky_material as ShaderMaterial
	sky.set_shader_parameter("sun_glow_size", SUN_GLOW.x)
	sky.set_shader_parameter("sun_glow_strength", SUN_GLOW.y)
	sky.set_shader_parameter("sun_disc_size", SUN_DISC)


## The sea runs to the horizon, dark and slow.
func _build_water() -> void:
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
	# The fire ring comes from the camps of the Cedar Deep.
	var kinds := ObjectPlacer.load_kinds(CedarDeepWorld.OBJECTS_PATH)
	kinds.merge(ObjectPlacer.load_kinds(OBJECTS_PATH), true)
	objects = ObjectPlacer.new()
	objects.name = "Objects"
	add_child(objects)
	_face_the_wind(layout.data["objects"])
	objects.build(layout.data["objects"], kinds, height_at)
	VillageLights.build(objects, layout.data, height_at)
	VillageLife.build(objects, PEOPLE_PATH, height_at)
	var walls := GorgeWalls.new()
	walls.name = "RockWalls"
	walls.use(ASSET_DIR + "floe_rock_walls/", ROCK_TILES, DATA_DIR + "floe_boulders.json")
	add_child(walls)
	var look := ROCK_LOOK.duplicate()
	look["moss_albedo"] = load(SNOW_ALBEDO)
	walls.build(LandDressing.load_rules(dressing_path).get("patches", {}), look)
	_build_decks()
	var tracks := SnowTracks.new()
	tracks.name = "SnowTracks"
	tracks.setup(layout.data["tracks"], height_at)
	add_child(tracks)
	var aurora := Aurora.new()
	aurora.name = "Aurora"
	add_child(aurora)
	_add_sounds()
	_add_camps()


func _face_the_wind(items: Array) -> void:
	for item: Dictionary in items:
		if item["k"] == DRIFT:
			item["yaw"] = DRIFT_YAW + sin(float(item["yaw"])) * DRIFT_SWING


## The ridges in the sea wear the glacier ice of the plates that float among them.
func _freeze_ridges() -> void:
	if dressing == null:
		return
	var ice := _ice()
	for part: Node in dressing.get_children():
		if String(part.get_meta(&"rule_id", "")) in ICE_RULES:
			(part as MultiMeshInstance3D).material_override = ice


## The flat tops of the ice show the painted snow and ice of the ground, cracked by the pressure:
## the shader reads the array the terrain already keeps, so it costs no texture memory.
func _paint_plates() -> void:
	var ice := _ice()
	var snow := TINTS[LAYER_SNOW]
	ice.set_shader_parameter("ground_albedo", terrain.assets.get_albedo_array_rid())
	ice.set_shader_parameter("snow_layer", float(LAYER_SNOW))
	ice.set_shader_parameter("black_ice_layer", float(LAYER_BLACK_ICE))
	ice.set_shader_parameter("snow_tint", Vector3(snow.r, snow.g, snow.b))
	ice.set_shader_parameter("painted", 1.0)
	# The drifts wear the snow of the ground they rise from, in the colours of the model.
	var snowed := ice.duplicate() as ShaderMaterial
	snowed.set_shader_parameter("drifted", 1.0)
	snowed.next_pass = LandDressing.stone_material(DRIFT_PAINT).next_pass
	for part: Node in objects.get_children():
		if part is MultiMeshInstance3D and String(part.name).begins_with(DRIFT):
			(part as MultiMeshInstance3D).material_override = snowed
	for piece in SNOWED_ICE:
		_wear(piece, KitLibrary.SOLID_MATERIAL, ice)
	var bare := ice.duplicate() as ShaderMaterial
	bare.set_shader_parameter("swept", WARM_SWEPT)
	_wear(WARM_CRACK, ice.resource_name, bare)


## Gives `material` to the surfaces of a kit piece that wear the one called `worn`.
func _wear(piece: String, worn: String, material: ShaderMaterial) -> void:
	for level in KitLibrary.LOD_SUFFIXES.size():
		var mesh := KitLibrary.mesh(piece, level)
		for i in mesh.get_surface_count():
			var now := mesh.surface_get_material(i)
			if now != null and now.resource_name == worn:
				mesh.surface_set_material(i, material)


## The kit outlives the land, the array of its terrain does not.
func _exit_tree() -> void:
	super._exit_tree()
	var ice := _ice()
	ice.set_shader_parameter("painted", 0.0)
	ice.set_shader_parameter("ground_albedo", null)
	_wear(WARM_CRACK, ice.resource_name, ice)


func _ice() -> ShaderMaterial:
	return KitLibrary.mesh("floe_ice_plate_a", 0).surface_get_material(0) as ShaderMaterial


func _add_camps() -> void:
	var camps := FloeCamps.new()
	camps.name = "Camps"
	camps.setup(height_at)
	add_child(camps)
	add_child(LandServices.create(SERVICES_PATH, height_at))


func _furnished_houses() -> Array[Node3D]:
	var houses: Array[Node3D] = []
	houses.assign(objects.buildings())
	return houses


## Unseen floors at the two ends of the stairs: the hero cannot step up, so every walk is one
## surface.
func _build_decks() -> void:
	var body := StaticBody3D.new()
	body.name = "Decks"
	body.collision_layer = LAYER_WORLD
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


## The land's own theme over its ambience (design/audio/identita-musicale.md).
static func land_audio() -> LandAudio:
	return LandAudio.create(THEME, WIND_BED)


## The theme and polar wind over the whole land, and the slap of the water along the edge of
## the ice.
func _add_sounds() -> void:
	add_child(land_audio())
	var shore: Array = layout.data["lines"]["coast"][0]
	for i in range(1, shore.size(), SHORE_SOUND_STEP):
		var spot := LandSpot.new()
		spot.stream = load(SHORE_BED % [floori(float(i) / SHORE_SOUND_STEP) % 2 + 1])
		spot.volume_db = SHORE_SOUND_DB
		spot.position = Vector3(float(shore[i][0]), layout.water_level(), float(shore[i][1]))
		spot.max_distance = SHORE_SOUND_REACH
		spot.unit_size = SHORE_SOUND_REACH / 8.0
		add_child(spot)


## At high quality the ground is painted once around the camera and read back (GroundMemory):
## the same picture for less work at every pixel, which the camp seen from the bluff needs.
func apply_quality(high: bool) -> void:
	super.apply_quality(high)
	# The first call comes before the terrain is built: wait for the end of _ready.
	_remember_ground.call_deferred(high)


func _remember_ground(high: bool) -> void:
	if not high:
		if ground_memory != null:
			ground_memory.forget()
		return
	if ground_memory == null:
		ground_memory = GroundMemory.new()
		ground_memory.name = "GroundMemory"
		# After a jump of the camera the whole memory is painted again: a few tiles a frame
		# take longer but keep every frame in time, and meanwhile the ground draws itself.
		ground_memory.tiles_per_frame = 4
		add_child(ground_memory)
	ground_memory.keep(terrain)


func _physics_process(delta: float) -> void:
	super._physics_process(delta)
	if player == null or terrain == null:
		return
	var at := player.global_position
	if is_indoors() or at.y > layout.water_level() - COLD_DEPTH:
		_cold_time = 0.0
		if not is_indoors() and at.y > layout.water_level() + 0.3 and player.call("is_on_floor"):
			if not _on_loose_ice(at):
				_last_dry = at
		return
	# The edge of the ice is too high to climb from the water, and the sea is deadly cold.
	_cold_time += delta
	if _cold_time > COLD_SECONDS and _last_dry.is_finite():
		_cold_time = 0.0
		player.global_position = _last_dry
		player.reset_physics_interpolation()
		player.set("velocity", Vector3.ZERO)


## True if the ground under `at` is one of the loose plates.
func _on_loose_ice(at: Vector3) -> bool:
	var ray := PhysicsRayQueryParameters3D.create(
		at + Vector3.UP * 0.5, at + Vector3.DOWN * 0.5, LAYER_WORLD
	)
	var hit := get_world_3d().direct_space_state.intersect_ray(ray)
	return not hit.is_empty() and String((hit["collider"] as Node).name).begins_with(LOOSE_ICE)
