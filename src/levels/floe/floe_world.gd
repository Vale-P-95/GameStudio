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
const LAYER_ROCK := 1
const LAYER_TROD := 2
const LAYER_ICE := 3
## Half width of the painted band and of its soft border, by path kind (m).
const PAINTED_PATHS := {
	"road": [1.2, 1.6], "trail": [0.55, 1.0], "tracking": [0.35, 0.9], "steps": [0.6, 0.8]
}
const GROUND_UV_SCALE := 0.11
const ROCK_UV_SCALE := 0.022
const GROUND_NORMAL_DEPTH := 0.8
const TINTS: Dictionary[int, Color] = {
	0: Color(0.80, 0.90, 1.10),
	LAYER_ROCK: Color(0.55, 0.68, 1.0),
	LAYER_TROD: Color(0.86, 0.94, 1.14),
	LAYER_ICE: Color(0.72, 0.88, 1.12)
}
## Pieces of sculpted rock by place (gen_rock.py).
const ROCK_TILES := {"camp": 5, "north": 9, "south": 7}
const SNOW_ALBEDO := "res://assets/art/environments/terrain/terrain_snow_albedo.png"
const ROCK_LOOK := {
	"rock_tint": Vector3(0.40, 0.52, 0.95),
	"rock_metres": 6.0,
	"shadow_tint": Color(0.46, 0.52, 0.72),
	"mid_tint": Color(0.94, 0.93, 0.92),
	"light_tint": Vector3(1.24, 1.18, 1.08),
	"moss_gain": 0.0,
	"moss_metres": 5.0,
	"moss_light": Color("#DCEBF3"),
	"moss_deep": Color("#9DBFD8"),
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
## Width (0-1) and strength of the glow around the sun.
const SUN_GLOW := Vector2(0.60, 0.80)
const DECK_THICKNESS := 0.16
const WIND_BED := "res://audio/ambience/amb_floe_01.ogg"
const SHORE_BED := "res://audio/ambience/amb_lake_shore_02.ogg"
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
	terrain_detail = "res://assets/art/environments/terrain/detail/terrain_hill_detail.png"
	ground.painted_paths = PAINTED_PATHS
	ground.path_layer = LAYER_TROD
	ground.bare_layers = [LAYER_TROD, LAYER_ICE]


## What Wren treads on, for the sound of the steps.
func ground_floor(at: Vector3) -> String:
	var data := terrain.data
	var painted := data.get_control_overlay_id(at)
	if data.get_control_blend(at) < 0.5:
		painted = data.get_control_base_id(at)
	if painted == LAYER_ICE:
		return "ice"
	return "rock" if painted == LAYER_ROCK else "snow"


## Wind-blown snow, bare rock on the steep ground, trodden snow, old sea ice.
func _terrain_layers() -> Array:
	return [
		["snow", Color("#C3DBEA")],
		["frostcliff", Color("#716D70")],
		["trodsnow", Color("#B7CCDD")],
		["seaice", Color("#6FAFCE")],
	]


func _make_terrain_assets() -> Terrain3DAssets:
	var assets := super._make_terrain_assets()
	for i in assets.get_texture_count():
		var asset: Terrain3DTextureAsset = assets.get_texture_asset(i)
		asset.uv_scale = GROUND_UV_SCALE
		asset.normal_depth = GROUND_NORMAL_DEPTH
		asset.albedo_color = TINTS.get(i, Color.WHITE)
	assets.get_texture_asset(LAYER_ROCK).uv_scale = ROCK_UV_SCALE
	return assets


func _paint_ground() -> void:
	# The broken edge of the shelf is bare ice, all the way down to the water.
	ground.paint_line(layout.data["lines"]["coast"][0], 1.8, 2.4, LAYER_ICE)
	ground.paint_paths()
	for spot: Array in layout.data["trodden"]:
		var at := [spot[0], spot[1]]
		ground.paint_line([at, at], float(spot[2]) * 0.55, float(spot[2]) * 0.6, LAYER_TROD, 0.9)
	for sheet: Array in layout.data["bare_ice"]:
		_paint_ice(sheet)


## A sheet of bare ice [x, z, half width, half depth], swept clean by the wind.
func _paint_ice(sheet: Array) -> void:
	var half := Vector2(float(sheet[2]), float(sheet[3]))
	var core := minf(half.x, half.y)
	var along := half - Vector2.ONE * core
	var at := Vector2(float(sheet[0]), float(sheet[1]))
	var from := at - along
	var to := at + along
	ground.paint_line([[from.x, from.y], [to.x, to.y]], core * 0.7, core * 0.5, LAYER_ICE)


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
	objects.build(layout.data["objects"], kinds, height_at)
	VillageLights.build(objects, layout.data, height_at)
	VillageLife.build(objects, PEOPLE_PATH, height_at)
	var walls := GorgeWalls.new()
	walls.name = "RockWalls"
	walls.use(ASSET_DIR + "floe_rock_walls/", ROCK_TILES, DATA_DIR + "floe_boulders.json")
	add_child(walls)
	var look := ROCK_LOOK.duplicate()
	look["moss_albedo"] = load(SNOW_ALBEDO)
	look["rock_albedo"] = load(KitLibrary.FLOE_ROCK % "albedo")
	look["rock_normal"] = load(KitLibrary.FLOE_ROCK % "normal")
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


## Polar wind over the whole land, and the slap of the water along the edge of the ice.
func _add_sounds() -> void:
	var bed := LandAudio.new()
	bed.name = "LandAudio"
	bed.ambience = load(WIND_BED)
	add_child(bed)
	var shore: Array = layout.data["lines"]["coast"][0]
	for i in range(1, shore.size(), SHORE_SOUND_STEP):
		var spot := LandSpot.new()
		spot.stream = load(SHORE_BED)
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
