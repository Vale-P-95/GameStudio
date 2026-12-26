## Blockout of Stillmere built at runtime from `stillmere_layout.json`
## (design/levels/stillmere/stillmere-level-design.md, section 6).
## Everything is untextured primitives at true scale: terrain, water, POI pillars,
## paths, the village boxes and the three arenas. The geometry numbers come from the
## JSON, never from this script, so a new run of gen_layout.py changes the level.
class_name StillmereWorld
extends Node3D

## A scene trigger was entered for the first time (the id is the dialogue title).
signal scene_triggered(scene_id: String)
## The player rested at a rest point and the light moved on to `preset_name`.
signal rested(poi_id: String, preset_name: String)

const GroundHeight := preload("res://src/levels/ground_height.gd")
const PLAYER_SCENE_PATH := "res://src/gameplay/player/player.tscn"
const LAYER_WORLD := 1
const LAYER_PLAYER_BODY := 2
## Physics layer of the creature bodies (layer 3 = bit value 4).
const LAYER_CREATURE_BODY := 4
const LAYER_SWIM := 64
const THIN_FLATS_SCRIPT := "res://src/gameplay/creatures/tarantasio/thin_flats.gd"
const THIN_FLATS_SIDES := 24
const THIN_FLATS_DEPTH := 2.0
const THIN_FLATS_HEIGHT := 2.0
## Slope (0-1) above which the auto shader shows the hill layer.
const TERRAIN_AUTO_SLOPE := 1.0
## The lake of the plates: peat green, darker where it is deep. The other lands have their own.
const LAKE_DEEP := Color("#1B4A46")
const LAKE_SHALLOW := Color("#468072")
## A scene trigger is never smaller than this (m).
const TRIGGER_MIN_RADIUS := 4.0
## Terrain3D collision mode "Dynamic / Game" (the addon exposes no named constant).
const COLLISION_DYNAMIC_GAME := 1

## Finished creature scenes by arena id. A creature whose scene is missing (or not merged yet)
## keeps its coloured box. Each one stands with its feet on the ground at the spot of the layout.
const CREATURE_SCENES := {
	"hodag": "res://src/gameplay/creatures/hodag/hodag.tscn",
	"kappa": "res://src/gameplay/creatures/kappa/kappa.tscn",
	"tarantasio": "res://src/gameplay/creatures/tarantasio/tarantasio.tscn",
}

const LANDING_DIR := "res://assets/art/3d/environments/landing/"
const PROP_DRYING_RACK := "res://assets/art/3d/environments/props/prop_drying_rack.glb"
const PROP_LOG_PILE := "res://assets/art/3d/environments/props/prop_log_pile.glb"

const KIND_COLORS := {
	"entry": Color(0.1, 0.1, 0.1),
	"quest": Color(0.85, 0.64, 0.1),
	"lore": Color(0.24, 0.43, 0.69),
	"rest": Color(0.18, 0.62, 0.37),
	"creature": Color(0.75, 0.22, 0.17),
	"vista": Color(0.49, 0.36, 0.65),
	"item": Color(0.29, 0.64, 0.64),
	"shortcut": Color(0.76, 0.42, 0.1),
	"barrier": Color(0.54, 0.54, 0.54),
	"inkwell": Color(0.08, 0.07, 0.17),
	"reserved": Color(0.6, 0.6, 0.6),
}
const PATH_STYLE := {
	"road": [Color(0.45, 0.33, 0.2), 4.0],
	"trail": [Color(0.5, 0.4, 0.25), 1.6],
	"tracking": [Color(0.8, 0.5, 0.15), 1.0],
	"shortcut": [Color(0.76, 0.42, 0.1), 1.2],
	"boardwalk": [Color(0.35, 0.25, 0.15), 1.9],
	"punt": [Color(0.2, 0.4, 0.6), 1.0],
}
## Half width of the painted band and of its soft border, by path kind (m).
const MARSH_PATHS := {
	"road": [1.6, 2.0],
	"trail": [0.7, 1.5],
	"tracking": [0.35, 1.0],
	"shortcut": [0.45, 1.2],
}
const LAYER_BANK := 2
const MARSH_UV_SCALE := 0.12
## The painted mud is redder than the banks of the concepts, and the wet one so dark that a path
## reads as a black ribbon.
const GROUND_TINTS := {
	"mud": Color(0.80, 0.90, 1.02),
	"marsh": Color(0.92, 0.95, 0.98),
	"wetmud": Color(1.75, 1.62, 1.50),
	"bank": Color(1.25, 1.22, 1.20),
}
## Boardwalk planks float this far above the higher of terrain and water (design 5.2).
const BOARDWALK_LIFT := 0.35

@export var layout_path: String = StillmereLayout.DEFAULT_PATH
@export var heightmap_path: String = StillmereLayout.HEIGHTMAP_PATH
@export var spawn_poi: String = "S01"
@export var with_player: bool = true
## Development only: poles and names of the POIs, rings of the arenas.
@export var show_poi_labels: bool = false
## Light preset applied at the start (see data/stillmere_light_presets.json).
@export var start_preset: String = "dawn_fog"
## Prop scatter rules of this land (empty: no vegetation).
@export_file("*.json") var landing_path := "res://src/levels/stillmere/data/stillmere_landing.json"
@export_file("*.json") var levels_path := "res://src/levels/stillmere/data/stillmere_levels.json"
@export var dressing_path: String = "res://src/levels/stillmere/data/stillmere_dressing.json"
## JSON of the gathering points (empty: the land has none).
@export_file("*.json") var gathering_path: String = ""
## Higher graphics quality measured on the GTX 1660 Super (design/art/art-direction.md, PR 215
## and 216): soft shadows on a 4096 atlas, MSAA 2x, anisotropic 8x, light glow. SSAO stays off.
@export var high_quality: bool = true
## Side of the shadow map of the sun at high quality. A land where the sun draws a whole forest
## can halve it: under the crowns the shadows are soft anyway.
@export var shadow_map_size: int = 4096
## Softness of the shadow edges: a finer one costs more where shadows fill the view.
@export var shadow_filter := RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM
## Softness of the edge of the sun's shadow. MEDIUM reads 8 points in a circle 2 wide, HIGH reads
## 16 in one 3 wide: 2.4 here gives the edge that HIGH had with 1.6, for half the readings.
@export var sun_shadow_blur := 2.4
## The grass parts where Wren and the creatures walk and rises again (MeadowSteps). Off until it
## is measured on the reference PC.
@export var grass_feels_steps := false
## The 4K textures of far models leave the video memory until the camera is near (TextureReach).
@export var far_textures_small := true
## How far the sun casts shadows (m). A shorter reach makes the near ones finer and lighter.
@export var shadow_distance: float = 190.0
## Light preset file of this land.
@export var lighting_path: String = StillmereLighting.DEFAULT_PATH
## The hodag's second phase (charge and roar) is off the first time, as the onboarding asks.
@export var hodag_phase_2_enabled: bool = false

## Folder of the ground painted from the plate of the land (GroundPlates); empty for the old layers.
var ground_plate := ""
var terrain_detail := "res://assets/art/environments/terrain/detail/terrain_marsh_detail.png"
var layout: StillmereLayout
var terrain: Terrain3D
var player: Node3D
## The doors of the furnished houses; null in a land that has none.
var visits: InteriorVisits
var arena_state: StillmereArenaState
var lighting: StillmereLighting
var sun: DirectionalLight3D
var environment: Environment
## Name of the light preset currently applied.
var current_preset: String = ""
var dressing: LandDressing
var ground := LandGround.new()
## Tint of the bare stone of the buildings (see KitSurface.set_stone_tint).
var stone_tint := Vector3.ONE
## Atlas that dresses all the kit pieces here (see KitSurface.set_place_atlas).
var kit_atlas := ""
## Weather painted on the kit pieces here (see KitSurface.set_weather): masonry grime, frost.
var kit_grime := 0.0
var kit_frost := 0.0

## Gathering points, pick-ups, the rest key and the bench (D-057).
var field: FieldInteraction

var _inkwell_materials: Dictionary[String, ShaderMaterial] = {}
var _fired_triggers: Dictionary[String, bool] = {}


func _init() -> void:
	# Only here: a land built on this one names its own plate or keeps the old layers.
	if get_script() == StillmereWorld:
		ground_plate = "stillmere"
		ground = MarshGround.new()
	ground.painted_paths = MARSH_PATHS
	ground.path_layer = LAYER_BANK


func _ready() -> void:
	layout = StillmereLayout.load_file(layout_path)
	if layout == null:
		push_error("Stillmere: layout not found at %s" % layout_path)
		return
	_prepare_layout()
	arena_state = StillmereArenaState.new()
	arena_state.name = "ArenaState"
	arena_state.inkwell_changed.connect(_on_inkwell_changed)
	add_child(arena_state)
	KitSurface.set_stone_tint(stone_tint)
	# The marsh has its own walls, stones and reed roofs; the lands built on this one keep theirs.
	if kit_atlas == "" and get_script() == StillmereWorld:
		kit_atlas = "stillmere"
	KitSurface.set_place_atlas(kit_atlas)
	KitSurface.set_weather(kit_grime, kit_frost)
	_build_environment()
	apply_quality(high_quality)
	_build_terrain()
	# On the layer of the water, which only Wren adds to her mask.
	add_child(EdgeWalls.new(layout.terrain_size(), LAYER_SWIM))
	if layout.has_water():
		_build_water()
	_build_paths()
	_build_pois()
	_build_level_content()
	_build_triggers()
	_build_rest_points()
	# No fern takes root where the weapons of the land wait.
	WeaponFinds.tread(layout.data, WeaponFindsData.land_id(layout_path))
	if dressing_path != "":
		dressing = ground.build(self)
	lighting = StillmereLighting.load_file(lighting_path)
	if lighting != null:
		apply_preset(start_preset)
	_build_atmosphere()
	add_child(DrawDistance.new())
	add_child(LevelBlend.new())
	add_child(PaintWarmup.new())
	if with_player:
		_spawn_player()
	if grass_feels_steps and not ground.grass.is_empty():
		var steps := MeadowSteps.new()
		steps.name = "MeadowSteps"
		add_child(steps)
		steps.setup(ground.grass, player)
	# Only here: the lands built on this one still have to be measured on the reference PC.
	if far_textures_small and get_script() == StillmereWorld:
		TextureReach.watch(self, player)


func _exit_tree() -> void:
	KitSurface.set_place_atlas("")
	KitSurface.set_weather(0.0, 0.0)


## Paints the control map of the terrain. The lands add their own strokes before the paths.
func _paint_ground() -> void:
	MarshMargins.paint(ground, terrain, layout, LandDressing.load_rules(dressing_path))
	# Trodden mud around the houses, the fires and the landing.
	for spot: Array in LandDressing.load_rules(dressing_path).get("worn", []):
		var at := [spot[0], spot[1]]
		var reach := float(spot[2])
		ground.paint_line([at, at], reach * 0.3, reach * 0.8, LAYER_BANK, float(spot[3]))
	# Under the planks lies bare mud: no blade comes up between them.
	var paths := layout.paths()
	for key: String in paths:
		if paths[key]["kind"] == "boardwalk":
			var walk := []
			for point in Boardwalk.line(StillmereLevels.path_points(paths[key])):
				walk.append([point.x, point.y])
			ground.paint_line(walk, 1.15, 0.9, LAYER_BANK)
	ground.paint_paths()


## Ground layers as [name, colour] pairs, from the colour palette of the visual bible.
## Layer 0 is the flat ground, 1 the steep ground, 2 the beaten earth, 3 the mud that dries where
## a pool draws back, 4 the stones that running water leaves (MarshMargins). Lands override this.
func _terrain_layers() -> Array:
	var layers := [
		["marsh", Color("#7E8F5A")], ["bank", Color("#6A5238")], ["wetmud", Color("#4A3A2A")]
	]
	# These two exist only in the ground painted from the plate.
	if not ground_plate.is_empty():
		layers.append_array([["cracked", Color("#70573D")], ["pebbles", Color("#3C4248")]])
	return layers


## Hook for subclasses: a land's village, arenas and creature placeholders (here the Landing).
func _build_level_content() -> void:
	_build_village()
	LandingSet.build(self, landing_path)
	StillmereLevels.build(self, levels_path)
	LandSpot.add_marsh(self, height_at, layout.water_level())
	# The pier too stands on bare mud, or tall grass comes up between its planks.
	for line: Array in (
		StillmereLevels.deck_lines(levels_path) + StillmereLevels.yard_lines(levels_path)
	):
		ground.paint_line(line, 1.5, 0.9, LAYER_BANK)
	# Before the dressing: no alder takes root in a stair or in a house.
	layout.data["trodden"] = (
		StillmereLevels.footprints(levels_path)
		+ HodagTraces.footprints()
		+ FairyRing.footprints()
		+ LittleFolkMarket.footprints()
		+ MarshLights.footprints()
		+ WildManScenes.footprints()
	)
	KelpieScenes.settle(self, LAYER_BANK)
	_build_hodag_arena()
	_build_kappa_ford()
	_build_hollow()
	_build_placeholders()
	_build_thin_flats()
	# Only here: the other lands override this hook, and have no landing and no hodag.
	add_child(StillmereDetails.create(layout, height_at))


## Graphics quality switch (same values as the style test, `_apply_quality`). `high` false
## restores the starting values.
func apply_quality(high: bool) -> void:
	RenderingServer.directional_shadow_atlas_set_size(shadow_map_size if high else 2048, true)
	RenderingServer.directional_soft_shadow_filter_set_quality(
		shadow_filter if high else RenderingServer.SHADOW_QUALITY_SOFT_LOW
	)
	sun.shadow_blur = sun_shadow_blur if high else 1.0
	var viewport := get_viewport()
	viewport.msaa_3d = Viewport.MSAA_2X if high else Viewport.MSAA_DISABLED
	viewport.anisotropic_filtering_level = (
		Viewport.ANISOTROPY_8X if high else Viewport.ANISOTROPY_DISABLED
	)
	environment.ssao_enabled = false
	environment.glow_enabled = high
	environment.glow_intensity = 0.35
	environment.glow_bloom = 0.0
	environment.glow_hdr_threshold = 1.0


## Applies a light preset by name and remembers it. Returns false for an unknown name.
func apply_preset(preset_name: String) -> bool:
	if lighting == null or not lighting.apply(preset_name, sun, environment):
		return false
	StorybookAtmosphere.apply_sky(environment.sky, lighting.presets[preset_name])
	current_preset = preset_name
	return true


## Rest at a rest point: the light moves on to the next preset of the chapter. Returns the
## name of the new preset, or an empty string when there is no light data.
func rest(poi_id: String = "") -> String:
	if field != null:
		field.restock()
	if lighting == null:
		return ""
	var next := lighting.next_preset(current_preset)
	if next == "" or not DayNightCycle.slide_to(self, next):
		return ""
	rested.emit(poi_id, next)
	return next


func _physics_process(_delta: float) -> void:
	if player == null or terrain == null:
		return
	# Measured from Wren's feet: on a pier over the lake she is dry.
	var at := player.global_position
	# Rooms sit far under the land (InteriorVisits): no water there, whatever lies above.
	var depth := -1.0 if is_indoors() else layout.water_level() - maxf(at.y, height_at(at.x, at.z))
	player.set("environment_speed_scale", StillmereWater.speed_scale(depth))
	player.set("sprint_allowed", not StillmereWater.blocks_sprint(depth))
	player.set("water_surface_y", layout.water_level() if depth > 0.0 else NAN)


## True while Wren is in one of the rooms behind a door.
func is_indoors() -> bool:
	return visits != null and visits.current_room != InteriorRoom.OUTSIDE


## Height of the lake over a world position, NAN where the ground is dry.
func lake_surface_at(at: Vector3) -> float:
	var level := layout.water_level()
	return level if level > height_at(at.x, at.z) and not is_indoors() else NAN


## A land may add to the loaded layout before anything is built from it.
func _prepare_layout() -> void:
	pass


## A land may dig or level its heightmap before the terrain takes it.
func _shape_terrain(heights: Image) -> void:
	WeaponFinds.dig(heights, WeaponFindsData.land_id(layout_path), layout.water_level())


## Terrain height at a world position, from Terrain3D.
func height_at(x: float, z: float) -> float:
	return GroundHeight.at(terrain, x, z)


func _build_environment() -> void:
	var sky := StorybookAtmosphere.make_sky()
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.fog_enabled = true
	env.fog_light_color = Color(0.72, 0.74, 0.7)
	env.fog_density = 0.0016
	# The fog veils the painted sky only in part, so the clouds still read through the haze.
	env.fog_sky_affect = 0.3
	environment = env
	var world_env := WorldEnvironment.new()
	world_env.name = "WorldEnvironment"
	world_env.environment = env
	add_child(world_env)
	sun = DirectionalLight3D.new()
	sun.name = "Sun"
	sun.rotation_degrees = Vector3(-50.0, -35.0, 0.0)
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = 150.0
	add_child(sun)


## Reflection probes and low mist from the `atmosphere` block of the preset file. The mist
## lies on the lake: cards scattered over the lake ellipse of the layout (bible section 7,
## "always keep a low band of mist on the lake").
func _build_atmosphere() -> void:
	if lighting == null or lighting.atmosphere.is_empty():
		return
	StorybookAtmosphere.build_probes(self, lighting.atmosphere.get("reflection_probes", []))
	var mist: Dictionary = lighting.atmosphere.get("mist", {})
	if not mist.is_empty() and layout.data.has("lake"):
		var surface := func(x: float, z: float) -> float:
			return maxf(height_at(x, z), layout.water_level()) - 0.5
		var points := StorybookAtmosphere.ellipse_points(
			layout.data["lake"], int(mist.get("count", 40)), int(mist.get("seed", 7)), surface
		)
		StorybookAtmosphere.build_mist_spec(self, points, mist)


func _build_terrain() -> void:
	terrain = Terrain3D.new()
	terrain.name = "Terrain"
	terrain.region_size = Terrain3D.SIZE_256
	terrain.vertex_spacing = 1.0
	# Blockout: no texture layers yet, but a real renderer needs an assets list and a material.
	terrain.assets = _make_terrain_assets()
	GroundPlates.apply(terrain.assets, ground_plate)
	terrain.material = Terrain3DMaterial.new()
	terrain.material.auto_shader_enabled = true
	add_child(terrain)
	var half := layout.terrain_size() / 2.0
	var size := int(layout.terrain_size())
	var image: Image = Terrain3DUtil.load_image(
		heightmap_path,
		ResourceLoader.CACHE_MODE_IGNORE,
		layout.height_range(),
		Vector2i(size, size)
	)
	var rules := LandDressing.load_rules(dressing_path)
	MarshPools.carve(image, layout, rules.get("pools", {}))
	MarshPools.round_off(image, layout)
	_shape_terrain(image)
	terrain.data.import_images([image, null, null], Vector3(-half, 0.0, -half), 0.0, 1.0)
	terrain.collision_mode = COLLISION_DYNAMIC_GAME
	# Terrain3D shows the overlay on flat ground, so the flat layer is it and the steep one the base.
	# Set once the data exists and the material has its shader, or the values are lost.
	terrain.material.set_shader_param("auto_base_texture", 1)
	terrain.material.set_shader_param("auto_overlay_texture", 0)
	terrain.material.set_shader_param("auto_slope", rules.get("auto_slope", TERRAIN_AUTO_SLOPE))
	TerrainQuality.apply(terrain, terrain_detail, 0)
	ground.setup(terrain, layout, rules, height_at)


## Placeholder ground layers from the colour palette of the visual bible (section 4): sage
## grass for the flat marsh, ochre earth where the slope is steep, dark mud for the banks.
func _make_terrain_assets() -> Terrain3DAssets:
	var assets := Terrain3DAssets.new()
	var layers := _terrain_layers()
	for i in layers.size():
		var asset := Terrain3DTextureAsset.new()
		asset.name = layers[i][0]
		GroundPlates.dress(asset, ground_plate, layers[i][1])
		asset.uv_scale = MARSH_UV_SCALE
		asset.albedo_color = GROUND_TINTS.get(layers[i][0], Color.WHITE)
		assets.set_texture_asset(i, asset)
	return assets


func _build_water() -> void:
	var size := layout.terrain_size()
	var plane := PlaneMesh.new()
	plane.size = Vector2(size, size)
	var material := StorybookAtmosphere.make_water_material("lake")
	material.set_shader_parameter("deep_color", LAKE_DEEP)
	material.set_shader_parameter("shallow_color", LAKE_SHALLOW)
	var water := MeshInstance3D.new()
	water.name = "Water"
	water.mesh = plane
	water.material_override = material
	water.position.y = layout.water_level()
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(water)
	var rings := WaterRippleField.new()
	rings.name = "WaterRipples"
	rings.material = material
	rings.surface = lake_surface_at
	add_child(rings)
	LandSpot.add_lake_shore(self, layout.data.get("lake", {}), layout.water_level())
	_build_swim_depth()


## Where the lake is deeper than Wren can stand she swims with her head out: a floor that only
## she touches holds her up. Under dry land and in the shallows the ground is above it.
func _build_swim_depth() -> void:
	var body := StaticBody3D.new()
	body.name = "SwimDepth"
	body.collision_layer = LAYER_SWIM
	body.collision_mask = 0
	var shape := CollisionShape3D.new()
	var slab := BoxShape3D.new()
	slab.size = Vector3(layout.terrain_size(), 1.0, layout.terrain_size())
	shape.shape = slab
	body.add_child(shape)
	body.position.y = layout.water_level() - StillmereWater.DEEP_MIN - slab.size.y * 0.5
	add_child(body)


func _build_paths() -> void:
	var root := Node3D.new()
	root.name = "Paths"
	add_child(root)
	var paths := layout.paths()
	for key: String in paths:
		var info: Dictionary = paths[key]
		var style: Array = PATH_STYLE.get(info["kind"], [Color.WHITE, 1.0])
		var flat := StillmereLevels.path_points(info)
		var points := PackedVector3Array()
		if info["kind"] == "boardwalk":
			points = Boardwalk.deck(
				Boardwalk.line(flat), height_at, layout.water_level(), BOARDWALK_LIFT
			)
		else:
			for pt in flat:
				points.append(Vector3(pt.x, height_at(pt.x, pt.y) + 0.08, pt.y))
		var curve := Curve3D.new()
		for p in points:
			curve.add_point(p)
		var path := Path3D.new()
		path.name = key
		path.curve = curve
		path.set_meta("kind", info["kind"])
		path.set_meta("in_slice", info.get("slice", false))
		root.add_child(path)
		if info["kind"] == "boardwalk":
			Boardwalk.build(path, points, float(style[1]))
		elif info["kind"] != "punt" and _needs_ribbon(info["kind"]):
			_add_ribbon(path, points, float(style[1]), style[0])
	if ground.is_painted():
		_paint_ground()
		ground.finish_paint()


## Steps, bridges and stepping stones are built objects: a kind of path without a colour of its
## own has no ribbon, or a flat white band would show through them.
func _needs_ribbon(kind: String) -> bool:
	return PATH_STYLE.has(kind) and not ground.paints(kind)


func _add_ribbon(parent: Node3D, points: PackedVector3Array, width: float, color: Color) -> void:
	parent.add_child(PathRibbon.build(points, width, color))


func _build_pois() -> void:
	var root := Node3D.new()
	root.name = "POIs"
	add_child(root)
	for entry: Dictionary in layout.pois():
		var marker := Marker3D.new()
		marker.name = entry["id"]
		marker.position = Vector3(float(entry["x"]), float(entry["y"]), float(entry["z"]))
		marker.add_to_group("poi")
		for key: String in ["name", "zone", "phase", "kind", "quests", "dialogue", "lore", "note"]:
			marker.set_meta(key, entry[key])
		root.add_child(marker)
		var color: Color = KIND_COLORS.get(entry["kind"], Color.GRAY)
		if entry["phase"] == "F":
			color = Color(0.7, 0.7, 0.7, 0.5)
		if show_poi_labels:
			_add_pillar(marker, color, entry["phase"] == "F")
			var label := Label3D.new()
			label.text = entry["id"]
			label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			label.fixed_size = true
			label.pixel_size = 0.0007
			label.no_depth_test = true
			label.position.y = 7.5
			marker.add_child(label)
		if entry["kind"] == "inkwell":
			_add_inkwell(marker, entry)


func _add_pillar(parent: Node3D, color: Color, ghost: bool) -> void:
	var mesh := CylinderMesh.new()
	mesh.top_radius = 0.25
	mesh.bottom_radius = 0.25
	mesh.height = 6.0
	var material := _flat(color)
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	if ghost:
		material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	var instance := MeshInstance3D.new()
	instance.mesh = mesh
	instance.material_override = material
	instance.position.y = 3.0
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(instance)


## Spring of living ink (D-042): it stirs while its creature is free and lies still when quiet.
## The one at the bottom of the lake shows as a dark stain on the water, so it has no rim.
func _add_inkwell(parent: Node3D, entry: Dictionary) -> void:
	var height := maxf(0.05, layout.water_level() - float(entry["y"]) + 0.05)
	var on_ground := height < 0.5
	_inkwell_materials[entry["id"]] = SinkProps.add_ink_spring(
		parent, float(entry["r"]) * 0.5, height, on_ground
	)


func _on_inkwell_changed(inkwell_id: String, state: StringName) -> void:
	var material: ShaderMaterial = _inkwell_materials.get(inkwell_id)
	if material != null:
		material.set_shader_parameter("alive", float(state == StillmereArenaState.ALIVE))


## The Landing stone. Houses and racks are kit pieces placed by StillmereLevels.
func _build_village() -> void:
	var root := Node3D.new()
	root.name = "Village"
	add_child(root)
	root.add_child(LandingStone.create(layout.poi_position("S04a")))
	LandSpot.add_stilt_village(root, layout.poi_position("S04c") + Vector3.UP * 2.0)
	LandSpot.add_shrine(root, layout.poi_position("S09b") + Vector3.UP * 2.0)


## A modelled prop (glb) on a box collider. The model origin is its centre on the ground;
## when the glb is missing a plain box of the collider size stands in.
func _add_prop(
	parent: Node3D,
	node_name: String,
	path: String,
	pos: Vector3,
	yaw: float,
	collider: Vector3,
	textured := false
) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.name = node_name
	body.collision_layer = LAYER_WORLD
	body.position = pos
	body.rotation_degrees.y = yaw
	var box := BoxShape3D.new()
	box.size = collider
	var shape := CollisionShape3D.new()
	shape.shape = box
	shape.position.y = collider.y * 0.5
	body.add_child(shape)
	if ResourceLoader.exists(path):
		var model := (load(path) as PackedScene).instantiate()
		body.add_child(model)
		if not textured:
			# The blockout models are painted with vertex colours; their glb material does
			# not read them. Textured models (`textured` true) keep their own materials.
			var paint := StandardMaterial3D.new()
			paint.vertex_color_use_as_albedo = true
			for node in model.find_children("*", "MeshInstance3D", true, false):
				(node as MeshInstance3D).material_override = paint
	else:
		_add_box_mesh(body, collider, Color(0.55, 0.45, 0.35))
	parent.add_child(body)
	return body


func _build_hodag_arena() -> void:
	var data := layout.arena("hodag")
	var root := Node3D.new()
	root.name = "HodagArena"
	add_child(root)
	var center: Array = data["center"]
	_add_ring(
		root,
		Vector3(float(center[0]), height_at(float(center[0]), float(center[1])), float(center[1])),
		float(data["rx"]),
		Color(0.75, 0.22, 0.17)
	)
	ArenaWood.add_logs(root, data["logs"], height_at)
	ArenaWood.add_stumps(root, data["stumps"], height_at)
	var lever: Array = data["trap"]["lever"]
	var foot := Vector3(float(lever[0]), 0.0, float(lever[1]))
	foot.y = height_at(foot.x, foot.z)
	var drop: Array = data["trap"]["drop"]
	# The rope of the lever runs toward the ramp of logs.
	var yaw := rad_to_deg(atan2(float(drop[0]) - foot.x, float(drop[1]) - foot.z))
	SinkProps.add_piece(root, "TrapLever", "marsh_trap_lever", foot, yaw)


func _build_kappa_ford() -> void:
	var data := layout.arena("kappa")
	var root := Node3D.new()
	root.name = "KappaFord"
	add_child(root)
	var center: Array = data["center"]
	_add_ring(
		root,
		Vector3(float(center[0]), height_at(float(center[0]), float(center[1])), float(center[1])),
		float(data["r"]),
		Color(0.75, 0.22, 0.17)
	)
	var bar: Dictionary = data["wrestle_bar"]
	var bar_at := Vector3(float(bar["x"]), 0.0, float(bar["z"]))
	bar_at.y = height_at(bar_at.x, bar_at.z)
	SinkProps.add_piece(root, "WrestleBar", "marsh_gravel_bar", bar_at, float(bar["yaw"]))
	for key: String in ["bow_spot", "kappa_spot", "offering_ledge", "post"]:
		var spot: Array = data[key]
		var marker := Marker3D.new()
		marker.name = key
		marker.position = Vector3(
			float(spot[0]), height_at(float(spot[0]), float(spot[1])), float(spot[1])
		)
		root.add_child(marker)


func _build_hollow() -> void:
	var data := layout.arena("tarantasio")
	var root := Node3D.new()
	root.name = "Hollow"
	add_child(root)
	var center: Array = data["center"]
	_add_ring(
		root,
		Vector3(float(center[0]), 0.1, float(center[1])),
		float(data["rx"]),
		Color(0.75, 0.22, 0.17)
	)
	var water := layout.water_level()
	SinkProps.add_islets(root, data["islands"], water)
	SinkProps.add_wrecks(root, data["wrecks"], water)
	SinkProps.add_mooring_posts(root, data["mooring_posts"], water)
	for reed: Dictionary in data["yellow_reeds"]:
		_add_fever_zone(root, reed)


## Yellow reeds exhale the fever fog: an Area3D in the group `fever_fog` (design 4.3, phase 2).
func _add_fever_zone(parent: Node3D, reed: Dictionary) -> void:
	var area := Area3D.new()
	area.name = reed["id"]
	area.add_to_group("fever_fog")
	area.collision_layer = 0
	area.collision_mask = 2
	area.position = Vector3(float(reed["x"]), 1.0, float(reed["z"]))
	var shape := CylinderShape3D.new()
	shape.radius = float(reed["r"])
	shape.height = 3.0
	var collider := CollisionShape3D.new()
	collider.shape = shape
	area.add_child(collider)
	var water_y := layout.water_level() - area.position.y
	SinkProps.add_fever_reeds(area, shape.radius, water_y, String(reed["id"]).hash())
	parent.add_child(area)


## One Area3D per scene (dialogue title) at its POI: fires once when the player enters.
func _build_triggers() -> void:
	var root := Node3D.new()
	root.name = "SceneTriggers"
	add_child(root)
	for entry: Dictionary in layout.pois():
		for scene_id: String in entry["dialogue"]:
			var area := Area3D.new()
			area.name = scene_id
			area.add_to_group("scene_trigger")
			area.collision_layer = 0
			area.collision_mask = LAYER_PLAYER_BODY
			area.position = Vector3(float(entry["x"]), float(entry["y"]) + 1.0, float(entry["z"]))
			var shape := SphereShape3D.new()
			shape.radius = maxf(float(entry["r"]) * 0.8, TRIGGER_MIN_RADIUS)
			var collider := CollisionShape3D.new()
			collider.shape = shape
			area.add_child(collider)
			area.body_entered.connect(_on_trigger_entered.bind(scene_id))
			root.add_child(area)


## One Area3D per rest POI (kind "rest"): the interact action there calls `rest()`.
func _build_rest_points() -> void:
	var root := Node3D.new()
	root.name = "RestPoints"
	add_child(root)
	for entry: Dictionary in layout.pois():
		if entry["kind"] != "rest":
			continue
		var area := Area3D.new()
		area.name = entry["id"]
		area.add_to_group("rest_point")
		area.collision_layer = 0
		area.collision_mask = LAYER_PLAYER_BODY
		area.position = Vector3(float(entry["x"]), float(entry["y"]) + 1.0, float(entry["z"]))
		area.set_meta("poi_id", entry["id"])
		var shape := SphereShape3D.new()
		shape.radius = maxf(float(entry["r"]), TRIGGER_MIN_RADIUS)
		var collider := CollisionShape3D.new()
		collider.shape = shape
		area.add_child(collider)
		root.add_child(area)


func _on_trigger_entered(body: Node3D, scene_id: String) -> void:
	if body != player or _fired_triggers.has(scene_id):
		return
	_fired_triggers[scene_id] = true
	var preset := lighting.preset_for_scene(scene_id) if lighting != null else ""
	if preset != "":
		DayNightCycle.slide_to(self, preset)
	scene_triggered.emit(scene_id)


## Boxes at the size of the bestiary sheets, standing where each creature will be.
func _build_placeholders() -> void:
	var root := Node3D.new()
	root.name = "CreaturePlaceholders"
	add_child(root)
	var hodag := layout.arena("hodag")
	var kappa := layout.arena("kappa")
	var tara := layout.arena("tarantasio")
	var specs := [
		["hodag", hodag["lair"], Vector3(2.0, 2.0, 4.0)],
		["kappa", kappa["kappa_spot"], Vector3(0.8, 1.1, 0.8)],
		["tarantasio", tara["center"], Vector3(4.0, 3.0, 18.0)],
	]
	for spec: Array in specs:
		var at: Array = spec[1]
		var size: Vector3 = spec[2]
		var pos := Vector3(float(at[0]), 0.0, float(at[1]))
		var floor_y := maxf(height_at(pos.x, pos.z), layout.water_level())
		var scene_path: String = CREATURE_SCENES.get(spec[0], "")
		if scene_path != "" and ResourceLoader.exists(scene_path):
			var creature: Node3D = (load(scene_path) as PackedScene).instantiate()
			creature.name = String(spec[0]).capitalize()
			creature.position = Vector3(pos.x, floor_y, pos.z)
			creature.add_to_group("creature_spawn")
			creature.set_meta("creature_id", spec[0])
			if spec[0] == "hodag":
				creature.set_meta("phase_2_enabled", hodag_phase_2_enabled)
			root.add_child(creature)
			continue
		pos.y = floor_y + size.y * 0.5
		var node := _add_solid(
			root, "%sPlaceholder" % spec[0], pos, size, Color(0.7, 0.2, 0.2, 1.0)
		)
		node.add_to_group("creature_placeholder")
		node.add_to_group("creature_spawn")
		node.set_meta("creature_id", spec[0])
		if spec[0] == "hodag":
			node.set_meta("phase_2_enabled", hodag_phase_2_enabled)


## The thin flats of the Sink: an Area3D on the layout ellipse that strands any creature with
## `strand()` (the Tarantasio) entering it. The ellipse is a convex prism, as non-uniform scales
## are not reliable on physics shapes. Skipped when the script is not in the project.
func _build_thin_flats() -> void:
	if not ResourceLoader.exists(THIN_FLATS_SCRIPT):
		return
	var flats: Dictionary = layout.arena("tarantasio").get("thin_flats", {})
	if flats.is_empty():
		return
	var area := Area3D.new()
	area.name = "ThinFlats"
	area.set_script(load(THIN_FLATS_SCRIPT))
	area.collision_layer = 0
	area.collision_mask = LAYER_CREATURE_BODY
	var centre := Vector3(float(flats["x"]), 0.0, float(flats["z"]))
	centre.y = maxf(height_at(centre.x, centre.z), layout.water_level())
	area.position = centre
	var points := PackedVector3Array()
	for i in THIN_FLATS_SIDES:
		var angle := TAU * i / THIN_FLATS_SIDES
		var x := cos(angle) * float(flats["rx"])
		var z := sin(angle) * float(flats["rz"])
		points.append(Vector3(x, -THIN_FLATS_DEPTH, z))
		points.append(Vector3(x, THIN_FLATS_HEIGHT, z))
	var shape := ConvexPolygonShape3D.new()
	shape.points = points
	var collider := CollisionShape3D.new()
	collider.shape = shape
	area.add_child(collider)
	area.add_to_group("thin_flats")
	add_child(area)


func _spawn_player() -> void:
	var spawn := layout.poi_position(spawn_poi)
	# Loaded at run time: the player scripts need the Events autoload, which tools may start late.
	var player_scene: PackedScene = load(PLAYER_SCENE_PATH)
	player = player_scene.instantiate()
	player.name = "Player"
	player.position = Vector3(spawn.x, spawn.y + 0.5, spawn.z)
	player.set("collision_mask", int(player.get("collision_mask")) | LAYER_SWIM)
	add_child(player)
	(player as Player).camera_rig.water = lake_surface_at
	terrain.collision_target = player
	field = FieldInteraction.new()
	field.name = "FieldInteraction"
	field.setup(self, player, GameSession.stores)
	add_child(field)
	var walker := RoadWalker.new()
	walker.name = "RoadWalker"
	walker.setup(scene_file_path, layout.paths(), player as Player, GameSession.travel)
	add_child(walker)
	var hud := Hud.new()
	hud.name = "Hud"
	hud.player = player
	add_child(hud)
	_open_doors()


## Puts the ways in at the doors of the houses that have furnished rooms.
func _open_doors() -> void:
	var houses := _furnished_houses()
	if houses.is_empty():
		return
	visits = InteriorVisits.new()
	visits.name = "InteriorVisits"
	visits.setup(player, get_node("WorldEnvironment") as WorldEnvironment, _outdoors())
	add_child(visits)
	for house in houses:
		visits.add_building(house, house.get_meta(&"doors"))


## Hook for subclasses: the houses with an inside, their door entries in meta "doors".
func _furnished_houses() -> Array[Node3D]:
	return StillmereLevels.furnished(self)


## What is not drawn while the player is in a room: everything that stands in the open.
func _outdoors() -> Array[Node3D]:
	var shown: Array[Node3D] = []
	for child in get_children():
		var node := child as Node3D
		if node != null and node.visible and node != player and node != field:
			shown.append(node)
	return shown


func _add_box_shape(body: Node3D, size: Vector3) -> void:
	var shape := BoxShape3D.new()
	shape.size = size
	var collider := CollisionShape3D.new()
	collider.shape = shape
	body.add_child(collider)


func _add_box_mesh(body: Node3D, size: Vector3, color: Color) -> void:
	var mesh := BoxMesh.new()
	mesh.size = size
	var instance := MeshInstance3D.new()
	instance.mesh = mesh
	instance.material_override = _flat(color)
	body.add_child(instance)


## A static box with collision, centred on `pos`.
func _add_solid(
	parent: Node3D, node_name: String, pos: Vector3, size: Vector3, color: Color
) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.name = node_name
	body.collision_layer = LAYER_WORLD
	body.position = pos
	_add_box_shape(body, size)
	_add_box_mesh(body, size, color)
	parent.add_child(body)
	return body


func _add_solid_cylinder(
	parent: Node3D, node_name: String, pos: Vector3, radius: float, height: float, color: Color
) -> void:
	var body := StaticBody3D.new()
	body.name = node_name
	body.collision_layer = LAYER_WORLD
	body.position = pos
	var shape := CylinderShape3D.new()
	shape.radius = radius
	shape.height = height
	var collider := CollisionShape3D.new()
	collider.shape = shape
	body.add_child(collider)
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius
	mesh.bottom_radius = radius
	mesh.height = height
	var instance := MeshInstance3D.new()
	instance.mesh = mesh
	instance.material_override = _flat(color)
	body.add_child(instance)
	parent.add_child(body)


## Thin unshaded ring that shows the footprint of an arena; no collision.
func _add_ring(parent: Node3D, pos: Vector3, radius: float, color: Color) -> void:
	if not show_poi_labels:
		return
	var mesh := TorusMesh.new()
	mesh.inner_radius = radius - 0.4
	mesh.outer_radius = radius
	mesh.rings = 48
	mesh.ring_segments = 4
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var instance := MeshInstance3D.new()
	instance.name = "ArenaRing"
	instance.mesh = mesh
	instance.material_override = material
	instance.position = pos + Vector3(0.0, 0.3, 0.0)
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(instance)


func _flat(color: Color) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	return material
