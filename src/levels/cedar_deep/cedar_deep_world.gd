## Blockout of Cedar Deep built at runtime from `cedar_deep_layout.json`
## (design/levels/cedar-deep/cedar-deep-level-design.md, section 6).
## It reuses the generic parts of StillmereWorld (terrain, paths, POIs, scene triggers, rest
## points, light presets) and adds the land's own pieces as untextured primitives: the
## Timber Yard, the leshy ring, the Watch Ridge cedars with platforms and rope bridges, the
## Great Cedars plateau with its seven fires, the river and the two creatures.
## All positions come from the JSON; the sizes below are blockout values, not gameplay values.
class_name CedarDeepWorld
extends StillmereWorld

## Where the moss woman stands [x, z].
const MOSS_WOMAN_SPOT := Vector2(-45.0, 458.2)
## Half width of the painted band and of its soft border, by path kind (m).
const PAINTED_PATHS := {
	"road": [1.3, 1.7],
	"loop": [0.9, 1.6],
	"trail": [0.7, 1.5],
	"return": [0.5, 1.4],
	"slide": [1.6, 1.8],
	"tracking": [0.35, 1.0],
	"rope": [0.3, 1.0],
}
## Ground layers: moss and grass, needle litter under the great cedars, trodden earth.
const LAYER_NEEDLES := 1
const LAYER_EARTH := 2
## Sawdust and chips where the loggers cut, wet mud along the river.
const LAYER_SAWDUST := 3
const LAYER_MUD := 4
## The red earth that a cut slope shows, under the banks held by roots.
const LAYER_RED_EARTH := 5
## Trees that shed the litter: full radius and soft border of the needles, at scale 1 (m).
const LITTER_TREES := {"giants": [4.6, 4.0], "columns": [1.6, 2.4]}
const LITTER_STRENGTH := 0.8
## The cart road of the village (plate 02): painted core and soft border, then the half width of
## the pale mud where the ground shader draws the ruts, and of the band without needles (m).
const YARD_ROAD: Array[float] = [1.9, 1.0]
const YARD_ROAD_HALF := 2.3
const YARD_SWEPT := 2.2
## The yard round the trestle: brown earth instead of the red of the land, orange chips.
const YARD_LOOK := {
	"at": [-28.0, 398.0, 30.0, 40.0],
	"earth": Vector3(1.0, 1.90, 3.2),
	"chips": Vector3(1.25, 0.85, 0.55),
	"turf": Vector3(1.30, 1.25, 1.0),
	"mud": Color("#7A5D42"),
	"sky": Color("#5E9CEB"),
}
const GROUND_NORMAL_DEPTH := 0.8
## The modelled cedars of the two arenas. They keep the cylinder of the blockout as collider.
const RIDGE_CEDAR := {
	"model": ["tree_cedar_giant_a", "tree_cedar_giant_b"],
	"atlas": "cedar",
	"lod_ends": [60.0, 170.0],
	"visible_to": 1100.0,
	"foot": [4.8, 3.5],
}
const GREAT_CEDAR := {
	"model": "tree_cedar_great", "atlas": "cedar", "lod_ends": [140.0, 320.0], "visible_to": 1400.0
}
## The axes that Humbaba planted in the ground, one step apart, and how far they show (m).
const AXE := "tree_cedar_axe"
const AXE_STEP := 1.25
const AXE_ENDS: Array[float] = [14.0, 40.0]
const AXE_RANGE := 140.0
## Fallen trunk that stands for the covers of the Watch Ridge, its length (m).
const MODEL_COVER := "forest_log_giant/forest_log_giant"
const COVER_LENGTH := 9.0
const PEOPLE_PATH := "res://src/levels/cedar_deep/data/cedar_deep_people.json"
const ROOMS_PATH := "res://src/levels/cedar_deep/data/cedar_deep_rooms.json"
const CEDAR_HEIGHT := 45.0
const GREAT_CEDAR_HEIGHT := 70.0
const PLATFORM_RADIUS := 4.5
const PLATFORM_THICKNESS := 0.4
## The stones of the stream fill half the picture from the bank: no texture read that cannot show.
const ROCK_LOOK := {
	"skip_unseen": true,
	"rock": "narrows_gorge_cliff",
	"rock_metres": 5.0,
	"rock_depth": 0.28,
	"rock_hue": 0.4,
	"crease_light": 0.60,
	"shade_break": 1.0,
	"rock_tint": Vector3(0.44, 0.47, 0.70),
}
## The falls of the Cedar Run: green clear water between thin white threads (plate 103).
const FALL_LOOK := {
	"mid_color": Color("#8FCFC6"),
	"deep_color": Color("#2F8583"),
	"strands": 2.6,
	"clear": 0.09,
	"soft_foot": 0.35,
	"mist": 0.15,
	"mist_depth": 1.4,
}
## The water fills the groove that the terrain has for it.
const SAWMILL_BOULDERS := "res://src/levels/cedar_deep/data/cedar_deep_sawmill_boulders.json"
const STREAM_BOULDERS := "res://src/levels/cedar_deep/data/cedar_deep_stream_boulders.json"
const RIVER_WIDTH := 4.6
const RIVER_LOOK := {
	"water_color": Color("#0F4A52"),
	"light_color": Color("#2F9A96"),
	"foam_color": Color("#E4EEE6"),
	"mirror": 0.3,
	"flow": "cedar_run",
	# Clear water (plate 103, D-068): the bed shows, foam rings the stones, the sun barely draws on it.
	"uniforms":
	{
		"alpha_shallow": 0.1,
		"alpha_deep": 0.62,
		"depth_fade": 1.1,
		"foam_strength": 0.7,
		"foam_distance": 0.17,
		"glitter": 0.3,
		"caustics": 0.07,
		"sky_shine": 0.4,
	},
}
## The spills that join the river: the same water, shallow and without its baked current.
const RILL_LOOK := {
	"water_color": Color("#2B4F48"),
	"light_color": Color("#6E9C8E"),
	"foam_color": Color("#E4EEE6"),
	"mirror": 0.05,
	"clearness": 1.6,
	"threads": 0.9,
	"ragged": 0.7,
	"strokes": 0.35,
}
const SPRING_DEEP := Color("#1E5A66")
const SPRING_SHALLOW := Color("#4FA3A0")
const SPRING_VISIBLE_TO := 160.0
const OBJECTS_PATH := "res://src/levels/cedar_deep/data/cedar_deep_objects.json"
## Rope bridge of the kit and the span it is built for (m).
const ROPE_BRIDGE := "forest_rope_bridge_18"
## The levels change by the distance from the middle of the span (m).
const ROPE_BRIDGE_STEPS: Array[float] = [26.0, 60.0]
const ROPE_BRIDGE_REACH := 420.0
const ROPE_BRIDGE_SPAN := 18.0
const FIRE_HEIGHT := 1.2
const FIRE_LIGHT_RANGE := 22.0
const CLUE_COLOR := Color(0.24, 0.43, 0.69)
const BARK := Color(0.33, 0.22, 0.14)
const LOG_WOOD := Color(0.5, 0.36, 0.2)
const CEDAR_DIR := "res://assets/art/3d/environments/cedar_deep/"
const MODEL_PLATFORM := CEDAR_DIR + "cedar_tree_platform/cedar_tree_platform.glb"
const MODEL_FIRE_BASIN := CEDAR_DIR + "cedar_fire_basin/cedar_fire_basin.glb"
## Height of the refined platform model: its deck sits this far above the model origin.
const VFX_FIRE := "res://src/vfx/fire.tscn"
const PLATFORM_MODEL_HEIGHT := 3.3
const HUMBABA_SCENE := "res://src/gameplay/creatures/humbaba/humbaba.tscn"
const MAPINGUARI_SCENE := "res://src/gameplay/creatures/mapinguari/mapinguari.tscn"
const SASABONSAM_SCENE := "res://src/gameplay/creatures/sasabonsam/sasabonsam.tscn"
## How far along his bough the sasabonsam sits, from the bark (m). The bough is the dead one below
## the platform and the crown, so that his head shows against the wood.
const SASABONSAM_PERCH := 2.6
const AUDIO_DIR := "res://audio/"
const FIRE_BEDS := [
	"ambience/amb_seven_fires_01.ogg",
	"ambience/amb_seven_fires_02.ogg",
	"ambience/amb_hearth_01.ogg",
]
const SAW_TAKES := ["sfx/sfx_amb_saw_far_01.wav", "sfx/sfx_amb_saw_far_02.wav"]
const YARD_BED := "ambience/amb_timber_yard_01.ogg"
const WHEEL_BED := "ambience/amb_sawmill_wheel_01.ogg"
const CASCADE_BED := "ambience/amb_sawmill_cascade_01.ogg"
const GLADE_BED := "ambience/amb_stump_clearing_01.ogg"
const MOSS_DOORS := ["sfx/sfx_moss_door_01.wav", "sfx/sfx_moss_door_02.wav"]
## Where the wheel turns, from the foot of the flume piece (m).
const WHEEL_UNDER_FLUME := Vector3(-0.66, 1.7, 0.0)
## The middle of the channel and the saw bench under its far end, from the same foot.
const ALONG_FLUME := Vector3(4.0, 3.5, 0.0)
const SAW_BENCH := Vector3(-9.0, 1.0, -2.0)
const FLUME_BEDS := ["ambience/amb_sawmill_flume_01.ogg", "ambience/amb_sawmill_flume_02.ogg"]
const SAW_BEDS := ["ambience/amb_sawmill_saw_01.ogg", "ambience/amb_sawmill_saw_02.ogg"]
const GORGE_BED := "ambience/amb_cedar_gorge_01.ogg"
const CUTTERS_BED := "ambience/amb_cutters_village_01.ogg"
const CEDAR_CREAK := "sfx/sfx_amb_cedar_creak_01.wav"
## Radius of the bare hollow under each place where the squonk weeps (m).
const SQUONK_HOLLOW := 0.95

var objects: ObjectPlacer
## The banks of red earth: their places are found when the ground is painted.
var _banks: RedBanks
var _bank_spots: Array[Transform3D] = []


func _init() -> void:
	layout_path = "res://src/levels/cedar_deep/data/cedar_deep_layout.json"
	heightmap_path = "res://src/levels/cedar_deep/data/cedar_deep_height.r16"
	lighting_path = "res://src/levels/cedar_deep/data/cedar_deep_light_presets.json"
	spawn_poi = "C01"
	# Gorge on the GTX 1660 Super: 1.6 ms less, and no visible change under the crowns.
	shadow_map_size = 2048
	# 0.8 ms less in the gorge on a GTX 1660 Super, with the same look.
	shadow_filter = RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM
	sun_shadow_blur = 2.0
	# The trunks and the mist close the view long before.
	shadow_distance = 140.0
	start_preset = "cedar_morning"
	gathering_path = "res://src/levels/cedar_deep/data/cedar_deep_gathering.json"
	dressing_path = "res://src/levels/cedar_deep/data/cedar_deep_dressing.json"
	landing_path = ""
	ground_plate = "cedar_deep"
	terrain_detail = "res://assets/art/environments/terrain/detail/terrain_humus_detail.png"
	ground.painted_paths = PAINTED_PATHS
	ground.path_layer = LAYER_EARTH
	# Forest paths: moss eats into them, needles cover them.
	ground.path_ragged = 2.6
	ground.path_threadbare = 0.45
	ground.path_litter = 0.35


## The air with volume needs the finished land. How to turn it off: living_air.gd.
func _ready() -> void:
	super._ready()
	LivingAir.follow_quality(self, high_quality)


func apply_quality(high: bool) -> void:
	super.apply_quality(high)
	if is_node_ready():
		LivingAir.follow_quality(self, high)


## The outposts join the layout here: it is loaded by now and nothing is built or painted yet.
func _build_environment() -> void:
	CedarOutposts.merge_into(layout.data)
	var road: Array = layout.data["lines"]["yard_road"][0]
	ground.cart_roads = [[road, YARD_ROAD_HALF]]
	ground.swept = [[road, YARD_SWEPT]]
	# Nor where they saw, split and cook.
	var middle := Vector2(YARD_LOOK["at"][0], YARD_LOOK["at"][1])
	for spot: Array in layout.data["yard_paint"]["earth"] + layout.data["yard_paint"]["sawdust"]:
		if middle.distance_to(Vector2(spot[0], spot[1])) < YARD_LOOK["at"][3]:
			var at := [spot[0], spot[1]]
			ground.swept.append([[at, at], float(spot[2]) + float(spot[3])])
	super._build_environment()


## Forest floor, from the swatches of the plate cedar-deep-1-rocce-terreni: moss, needle litter
## on the steep ground, trodden earth, chips of the loggers, wet mud, the red earth of the cuts.
func _terrain_layers() -> Array:
	return [
		["humus", Color("#4A4034")],
		["needles", Color("#2F4A3A")],
		["cedar", Color("#7A5A46")],
		["straw", Color("#C08A4E")],
		["mud", Color("#3E2E26")],
		["red_earth", Color("#8A3A1E")]
	]


## Rain washes the needles off the steep ground: red earth shows there, with moss on it.
func _build_terrain() -> void:
	super._build_terrain()
	terrain.material.set_shader_param("auto_base_texture", LAYER_RED_EARTH)


func _make_terrain_assets() -> Terrain3DAssets:
	var assets := super._make_terrain_assets()
	for i in assets.get_texture_count():
		assets.get_texture_asset(i).normal_depth = GROUND_NORMAL_DEPTH
	return assets


## Wet mud where the river runs, red earth where a slope is cut, trodden earth in the yard and at
## the camps, then the paths. The needles come later, when the trees stand (_paint_litter).
func _paint_ground() -> void:
	var river: Dictionary = layout.data["river"]
	ground.paint_line(river["pts"], RIVER_WIDTH * 0.5, 2.5, LAYER_MUD)
	var walled: Array = LandDressing.load_rules(dressing_path)["cliffs"].get("skip", [])
	_banks = RedBanks.new()
	_banks.name = "RedBanks"
	_bank_spots = _banks.find(layout, height_at, walled)
	RedBanks.paint(ground, _bank_spots, LAYER_RED_EARTH)
	var yard: Dictionary = layout.data["yard_paint"]
	_paint_spots(yard["earth"], LAYER_EARTH)
	for poi: Dictionary in layout.pois():
		if poi["kind"] in ["rest", "quest"] and float(poi["r"]) < 20.0:
			var at := [poi["x"], poi["z"]]
			var reach := float(poi["r"])
			ground.paint_line([at, at], reach * 0.3, reach * 0.4, LAYER_EARTH)
	ground.paint_paths()
	# Moss does not eat into the road of the village: the carts pass every day.
	var road: Array = layout.data["lines"]["yard_road"][0]
	ground.paint_line(road, YARD_ROAD[0], YARD_ROAD[1], LAYER_EARTH, 1.0, 0.5)
	# Over the paint of the road, which would win as the stronger one.
	_paint_spots(yard["sawdust"], LAYER_SAWDUST)


## Needles lie where they fall: round the foot of each great cedar, but not on paths and banks.
func _paint_litter() -> void:
	if dressing == null:
		return
	for part in dressing.get_children():
		var reach: Array = LITTER_TREES.get(part.get_meta("rule_id", ""), [])
		if reach.is_empty() or not part.has_meta("spots"):
			continue
		for spot: Transform3D in part.get_meta("spots"):
			var at := (part as Node3D).position + spot.origin
			var size := spot.basis.y.length()
			var foot := [at.x, at.z]
			ground.paint_line(
				[foot, foot],
				float(reach[0]) * size,
				float(reach[1]) * size,
				LAYER_NEEDLES,
				LITTER_STRENGTH
			)
	ground.finish_paint()


## Round patches of one layer: [x, z, full radius, soft border].
func _paint_spots(spots: Array, layer: int) -> void:
	for spot: Array in spots:
		var at := [spot[0], spot[1]]
		ground.paint_line([at, at], float(spot[2]), float(spot[3]), layer)


func _build_level_content() -> void:
	# The barrels, carts and tools of the villages are the ones of the Hollow Plains kit.
	var kinds := ObjectPlacer.load_kinds(HollowPlainsWorld.OBJECTS_PATH)
	kinds.merge(ObjectPlacer.load_kinds(OBJECTS_PATH), true)
	kinds.merge(layout.data.get(CedarOutposts.KINDS_KEY, {}), true)
	objects = ObjectPlacer.new()
	objects.name = "Objects"
	add_child(objects)
	objects.build(layout.data["objects"], kinds, height_at)
	VillageLights.build(objects, layout.data, height_at)
	_build_machines()
	_build_river()
	_build_springs()
	_build_cuts()
	var walls := GorgeWalls.new()
	walls.name = "GorgeWalls"
	add_child(walls)
	walls.build(LandDressing.load_rules(dressing_path).get("patches", {}), ROCK_LOOK)
	_build_sawmill(LandDressing.load_rules(dressing_path).get("patches", {}))
	_build_timber_yard()
	_sound_stump_clearing()
	_add_moss_woman()
	VillageLife.build(self, PEOPLE_PATH, height_at)
	_build_leshy_ring()
	# Before the dressing: no cedar takes root in what he leaves for Wren to find.
	(layout.data["trodden"] as Array).append_array(LeshyClues.footprints())
	_build_watch_ridge()
	_build_great_cedars()
	_build_cedar_creatures()
	var camp := layout.poi_position("C06a") + Vector3.UP * 3.0
	_add_spot(self, "CuttersVillage", load(AUDIO_DIR + CUTTERS_BED), camp, 55.0)
	_build_squonk_glen()


## The great machines of the forest, where the layout places them.
func _build_machines() -> void:
	for spot: Dictionary in layout.data.get("machines", []):
		var machine := Machine.create(spot["kind"], spot["key"])
		machine.position = Vector3(spot["x"], spot["y"], spot["z"])
		machine.rotation.y = deg_to_rad(spot["yaw"])
		add_child(machine)


## Cedar Deep is "closed, almost without sky" (art direction): the atmosphere is golden
## light shafts between the trunks and low mist on the forest floor, both scattered around
## the points of interest so the player meets them along the paths.
func _build_atmosphere() -> void:
	super._build_atmosphere()
	_paint_litter()
	TerrainQuality.dress_yard(terrain, YARD_LOOK)
	if lighting == null:
		return
	var shafts: Dictionary = lighting.atmosphere.get("light_shafts", {})
	if not shafts.is_empty():
		# The shafts fall at an angle of their own: a low sun would lay them along the ground.
		var light_dir := -sun.global_transform.basis.z
		var level := Vector3(light_dir.x, 0.0, light_dir.z).normalized()
		light_dir = level.rotated(
			level.cross(Vector3.UP).normalized(), -deg_to_rad(float(shafts.get("steep", 58.0)))
		)
		StorybookAtmosphere.build_light_shafts(
			self,
			_points_around_pois(shafts),
			light_dir,
			float(shafts.get("height", 38.0)),
			Color(shafts.get("color", "#E8C468")) * float(shafts.get("strength", 1.0))
		)
	var mist: Dictionary = lighting.atmosphere.get("ground_mist", {})
	if not mist.is_empty():
		StorybookAtmosphere.build_mist_spec(self, _points_around_pois(mist), mist)


## Ground points scattered around every POI: `per_poi` of them within `spread` metres.
func _points_around_pois(spec: Dictionary) -> PackedVector3Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = int(spec.get("seed", 1))
	var spread := float(spec.get("spread", 15.0))
	var points := PackedVector3Array()
	for poi: Dictionary in layout.data["pois"]:
		if poi["id"] in spec.get("skip", []):
			continue
		for i in int(spec.get("per_poi", 1)):
			var x := float(poi["x"]) + rng.randf_range(-spread, spread)
			var z := float(poi["z"]) + rng.randf_range(-spread, spread)
			points.append(_ground(x, z) - Vector3(0.0, 0.3, 0.0))
	return points


func _ground(x: float, z: float) -> Vector3:
	return Vector3(x, height_at(x, z), z)


func _build_river() -> void:
	var river := Brook.new()
	river.name = "River"
	river.setup(layout.data["river"]["pts"], RIVER_WIDTH, height_at, RIVER_LOOK)
	add_child(river)
	ground.run_water(river)
	var gorge: AudioStream = load(AUDIO_DIR + GORGE_BED)
	var points: Array = layout.data["river"]["pts"]
	for i in range(1, points.size() - 1, 2):
		var at := _ground(float(points[i][0]), float(points[i][1]))
		_add_spot(river, "Gorge%d" % i, gorge, at + Vector3.UP, 45.0)
	for spot: Array in layout.data.get("falls", []):
		var fall := Waterfall.new()
		fall.name = "StreamFall"
		fall.position = Vector3(float(spot[0]), float(spot[1]), float(spot[2]))
		fall.rotation_degrees.y = float(spot[3])
		fall.setup(float(spot[4]), float(spot[5]), 0.0, true, FALL_LOOK)
		river.add_child(fall)
		fall.global_position = fall.position
	# The spill of the pool among the roots, down to the river.
	for spill: Dictionary in layout.data.get("rills", []):
		var rill := Brook.new()
		rill.name = "Rill_%s" % spill["piece"]
		var head: Dictionary = spill["head"]
		# No grass grows in the pool, nor in the bed of the rill.
		var basin: Array = spill["basin"]
		ground.bare_spots.append(Vector3(basin[0], basin[1], basin[2]))
		for at: Array in spill["pts"]:
			ground.bare_spots.append(Vector3(at[0], at[1], 1.4))
		var course: Array = [head["at"]] + spill["pts"]
		rill.setup(course, float(spill["width_m"]), _spill_height.bind(head), RILL_LOOK)
		add_child(rill)
		ground.run_water(rill)


## The bed of a rill: level with its pool up to the sill, then down to the ground in a short drop.
func _spill_height(x: float, z: float, head: Dictionary) -> float:
	var ground := height_at(x, z)
	var away := Vector2(x, z).distance_to(Vector2(head["at"][0], head["at"][1]))
	var drop := smoothstep(float(head["flat"]), float(head["drop"]), away)
	return maxf(ground, lerpf(float(head["y"]) + 0.01 - Brook.DEPTH, ground, drop))


## The banks of red earth held by roots and the stones laid at the bare fords: nothing is solid.
func _build_cuts() -> void:
	if _banks != null:
		add_child(_banks)
		var patches: Dictionary = LandDressing.load_rules(dressing_path).get("patches", {})
		_banks.build(_bank_spots, ground_plate, patches)
	var stones := FordStones.new()
	stones.name = "FordStones"
	add_child(stones)
	stones.build(layout, layout.data["river"]["pts"], height_at)


## The still water of the springs of the outposts, a disc inside each stone rim.
func _build_springs() -> void:
	for spring: Array in layout.data.get("springs", []):
		var disc := CylinderMesh.new()
		disc.top_radius = float(spring[3])
		disc.bottom_radius = disc.top_radius
		disc.height = 0.02
		disc.cap_bottom = false
		disc.radial_segments = 32
		var material := StorybookAtmosphere.make_water_material("river")
		# A clear pool under the crowns: no march over the screen, the stones show through.
		material.set_shader_parameter("deep_color", SPRING_DEEP)
		material.set_shader_parameter("shallow_color", SPRING_SHALLOW)
		StorybookAtmosphere.drop_mirror(material)
		material.set_shader_parameter("foam_strength", 0.0)
		material.set_shader_parameter("shore_fade", 0.2)
		material.set_shader_parameter("alpha_shallow", 0.6)
		var water := MeshInstance3D.new()
		water.name = "Spring"
		water.mesh = disc
		water.material_override = material
		water.position = Vector3(float(spring[0]), float(spring[1]), float(spring[2]))
		water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		water.visibility_range_end = SPRING_VISIBLE_TO
		add_child(water)


## The moving water of the sawmill, the boulders around its step and those of the whole stream.
func _build_sawmill(patches: Dictionary) -> void:
	var water := SawmillWater.new()
	water.name = "SawmillWater"
	water.setup(layout.data["sawmill_water"])
	add_child(water)
	_sound_sawmill(water, layout.data["sawmill_water"])
	for rows: String in [SAWMILL_BOULDERS, STREAM_BOULDERS]:
		var stones := GorgeWalls.new()
		stones.name = "SawmillBoulders" if rows == SAWMILL_BOULDERS else "StreamBoulders"
		stones.use(GorgeWalls.DIR, {}, rows)
		add_child(stones)
		stones.build(patches, ROCK_LOOK)


## The wheel under the mouth of the flume and the step of the stream below it.
func _sound_sawmill(water: Node3D, data: Dictionary) -> void:
	var flume: Array = data["flume"]
	var wheel := Vector3(flume[0], flume[1], flume[2]) + WHEEL_UNDER_FLUME
	_add_spot(water, "WheelSound", load(AUDIO_DIR + WHEEL_BED), wheel, 32.0)
	var cascade: Array = data["cascade"]
	var fall := Vector3(cascade[0], cascade[1] - float(cascade[5]) * 0.5, cascade[2])
	_add_spot(water, "CascadeSound", load(AUDIO_DIR + CASCADE_BED), fall, 28.0)
	var channel := Vector3(flume[0], flume[1], flume[2]) + ALONG_FLUME
	_add_spot(water, "FlumeSound", _either(FLUME_BEDS), channel, 20.0)
	# The blade works beside the wheel that drives it, and rests between two logs.
	var bench := Vector3(flume[0], flume[1], flume[2]) + SAW_BENCH
	_add_spot(water, "SawSound", _either(SAW_BEDS), bench, 36.0)


## The houses of the hamlet with a furnished inside, each with its doors in meta "doors".
func _furnished_houses() -> Array[Node3D]:
	return HouseRooms.furnish(objects, ROOMS_PATH)


## A looping stream that keeps one of `takes`, picked when the land loads.
func _either(takes: Array) -> AudioStream:
	return load(AUDIO_DIR + takes[randi() % takes.size()])


## The moss woman stands by the great notched stump (S-PP4).
func _add_moss_woman() -> void:
	var at := _ground(MOSS_WOMAN_SPOT.x, MOSS_WOMAN_SPOT.y)
	add_child(LittleDweller.create("donna_muschio", at, 40.0))


## The Notched Stump Clearing: the hush of the moss folk and, now and then, one of their doors.
func _sound_stump_clearing() -> void:
	var at := layout.poi_position("C11d")
	var here := _ground(at.x, at.z)
	_add_spot(self, "StumpClearing", load(AUDIO_DIR + GLADE_BED), here + Vector3.UP, 26.0)
	var doors := AudioStreamRandomizer.new()
	for take: String in MOSS_DOORS:
		doors.add_stream(-1, load(AUDIO_DIR + take))
	_add_spot(self, "MossDoor", doors, here + Vector3.UP * 0.2, 14.0, Vector2(9.0, 24.0))


func _build_timber_yard() -> void:
	var yard: Dictionary = layout.data["timber_yard"]
	var center: Array = yard["c"]
	var root := Node3D.new()
	root.name = "TimberYard"
	add_child(root)
	var origin := _ground(float(center[0]), float(center[1]))
	_add_ring(root, origin, float(yard["r"]), Color(0.76, 0.42, 0.1))
	_add_spot(root, "YardBed", load(AUDIO_DIR + YARD_BED), origin + Vector3.UP * 2.0, 60.0)
	var saws := AudioStreamRandomizer.new()
	for take: String in SAW_TAKES:
		saws.add_stream(-1, load(AUDIO_DIR + take))
	# Past the edge of the yard: the saw is heard, never seen.
	var saw_at := origin + Vector3(-1.5, 0.0, -1.0) * float(yard["r"])
	saw_at.y = height_at(saw_at.x, saw_at.z) + 2.0
	_add_spot(root, "FarSaw", saws, saw_at, 140.0, Vector2(20.0, 45.0))


func _build_leshy_ring() -> void:
	var data := layout.arena("leshy")
	var center: Array = data["center"]
	var root := Node3D.new()
	root.name = "LeshyRing"
	add_child(root)
	_add_ring(
		root, _ground(float(center[0]), float(center[1])), float(data["r"]), Color(0.18, 0.62, 0.37)
	)
	for clue: Dictionary in data["clues"]:
		var at := _ground(float(clue["x"]), float(clue["z"]))
		var marker := Marker3D.new()
		marker.name = "Clue_%s" % clue["id"]
		marker.position = at
		marker.add_to_group("leshy_clue")
		root.add_child(marker)
		if show_poi_labels:
			_add_pillar(marker, CLUE_COLOR, false)
	var exit_at: Array = data["exit"]
	var exit_marker := Marker3D.new()
	exit_marker.name = "Exit"
	exit_marker.position = _ground(float(exit_at[0]), float(exit_at[1]))
	exit_marker.add_to_group("leshy_exit")
	root.add_child(exit_marker)
	if show_poi_labels:
		_add_pillar(exit_marker, Color(0.85, 0.64, 0.1), false)


## The five giant cedars of the Watch Ridge, their platforms and the rope bridges between.
func _build_watch_ridge() -> void:
	var data := layout.arena("sasabonsam")
	var root := Node3D.new()
	root.name = "WatchRidge"
	add_child(root)
	var platform_tops: Dictionary[String, Vector3] = {}
	for cedar: Dictionary in data["cedars"]:
		var ground_at := _ground(float(cedar["x"]), float(cedar["z"]))
		var radius := float(cedar["trunk_r"])
		_add_solid_cylinder(
			root,
			"Cedar_%s" % cedar["id"],
			ground_at + Vector3(0.0, CEDAR_HEIGHT * 0.5, 0.0),
			radius,
			CEDAR_HEIGHT,
			BARK
		)
		_dress_cedar(root, "Cedar_%s" % cedar["id"], ground_at, RIDGE_CEDAR)
		var trunk := root.get_node("Cedar_%s" % cedar["id"]) as Node3D
		var middle := Vector3.DOWN * CEDAR_HEIGHT * 0.5
		var foot := TrunkBodies.new().foot(Transform3D(Basis(), middle), RIDGE_CEDAR["foot"])
		trunk.find_children("*", "CollisionShape3D", true, false)[0].add_sibling(foot)
		var top := ground_at + Vector3(0.0, float(cedar["platform_y"]), 0.0)
		platform_tops[cedar["id"]] = top
		_add_solid_cylinder(
			root,
			"Platform_%s" % cedar["id"],
			top - Vector3(0.0, PLATFORM_THICKNESS * 0.5, 0.0),
			PLATFORM_RADIUS,
			PLATFORM_THICKNESS,
			LOG_WOOD
		)
		_dress_platform(root, String(cedar["id"]), ground_at, float(cedar["platform_y"]))
	for bridge: Dictionary in data["rope_bridges"]:
		var a: Vector3 = platform_tops[bridge["a"]]
		var b: Vector3 = platform_tops[bridge["b"]]
		_add_rope_bridge(root, "RopeBridge_%s_%s" % [bridge["a"], bridge["b"]], a, b)
	for hook: Dictionary in data["hook_anchors"]:
		var at := _ground(float(hook["x"]), float(hook["z"]))
		var marker := _add_marker(root, "HookAnchor", at + Vector3(0.0, 8.0, 0.0))
		marker.add_to_group("hook_anchor")
	for cover: Dictionary in data["cover"]:
		var at := _ground(float(cover["x"]), float(cover["z"]))
		var box := _add_solid(
			root,
			"Cover",
			at + Vector3(0.0, 1.0, 0.0),
			Vector3(1.5, 2.0, float(cover["len"])),
			Color(0.3, 0.25, 0.2)
		)
		box.rotation_degrees.y = float(cover["yaw"])
		_dress_cover(box, float(cover["len"]))


## The rope bridge of the kit between the rims of two platforms, stretched to the distance.
func _add_rope_bridge(root: Node3D, label: String, a: Vector3, b: Vector3) -> void:
	var way := (b - a).normalized()
	var span := a.distance_to(b) - PLATFORM_RADIUS * 2.0
	var across := way.cross(Vector3.UP).normalized()
	var frame := Basis(way, across.cross(way), across)
	var bridge := StaticBody3D.new()
	bridge.name = label
	bridge.collision_layer = LAYER_WORLD
	bridge.transform = Transform3D(frame, (a + b) * 0.5)
	var stretch := Vector3(span / ROPE_BRIDGE_SPAN, 1.0, 1.0)
	var model := Node3D.new()
	model.scale = stretch
	bridge.add_child(model)
	KitBuilding.add_levels(model, ROPE_BRIDGE, ROPE_BRIDGE, ROPE_BRIDGE_REACH, ROPE_BRIDGE_STEPS)
	for pair: Array in KitLibrary.shapes(ROPE_BRIDGE):
		var source := pair[0] as ConcavePolygonShape3D
		if source == null:
			continue
		var faces := source.get_faces()
		for i in faces.size():
			faces[i] = (pair[1] as Transform3D) * faces[i] * stretch
		var shape := ConcavePolygonShape3D.new()
		shape.set_faces(faces)
		var collider := CollisionShape3D.new()
		collider.shape = shape
		bridge.add_child(collider)
	root.add_child(bridge)


## Hides the cylinder of a giant cedar, which stays as collider, and puts the modelled tree in
## its place. The roots stop the player with the shape of their coarsest level.
func _dress_cedar(root: Node3D, trunk: String, at: Vector3, spec: Dictionary) -> void:
	var holder := root.get_node(trunk) as Node3D
	for mesh_node in holder.find_children("*", "MeshInstance3D", true, false):
		(mesh_node as Node3D).hide()
	var variant := absi(hash(trunk))
	var turn := Transform3D(Basis(Vector3.UP, float(variant % 628) * 0.01), at)
	var tree := TreeLibrary.build(spec, turn, variant)
	tree.name = "%sTree" % trunk
	root.add_child(tree)


## Hides the box of a cover, which stays as collider, inside a fallen trunk along its length.
func _dress_cover(box: Node3D, length: float) -> void:
	for mesh_node in box.find_children("*", "MeshInstance3D", true, false):
		(mesh_node as Node3D).hide()
	for level: Array in [["", 0.0, 60.0], ["_LOD1", 60.0, 320.0]]:
		var path := "%s%s%s.glb" % [CEDAR_DIR, MODEL_COVER, level[0]]
		var trunk := (load(path) as PackedScene).instantiate() as Node3D
		trunk.position = Vector3.DOWN * 1.15
		trunk.rotation.y = PI * 0.5
		trunk.scale = Vector3(length / COVER_LENGTH, 1.0, 1.0)
		for node: GeometryInstance3D in trunk.find_children("*", "GeometryInstance3D", true, false):
			node.visibility_range_begin = level[1]
			node.visibility_range_end = level[2]
		box.add_child(trunk)


## A row of old axes in place of the bar of the blockout.
func _dress_axe_line(line: Node3D, length: float) -> void:
	for mesh_node in line.find_children("*", "MeshInstance3D", true, false):
		(mesh_node as Node3D).hide()
	var axes := MultiMesh.new()
	axes.transform_format = MultiMesh.TRANSFORM_3D
	axes.mesh = TreeLibrary.mesh(AXE, "cedar", AXE_ENDS)
	axes.instance_count = int(length / AXE_STEP)
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(AXE)
	for i in axes.instance_count:
		var x := (i + 0.5) * AXE_STEP - length * 0.5 + rng.randf_range(-0.15, 0.15)
		var z := rng.randf_range(-0.25, 0.25)
		var at := line.position + Vector3(x, 0.0, z)
		var lean := Basis(Vector3.RIGHT, rng.randf_range(-0.16, 0.16))
		var turn := Basis(Vector3.UP, PI * 0.5 + rng.randf_range(-0.35, 0.35))
		var frame := (lean * turn).scaled(Vector3.ONE * rng.randf_range(0.95, 1.25))
		var foot := Vector3(x, height_at(at.x, at.z) - line.position.y, z)
		axes.set_instance_transform(i, Transform3D(frame, foot))
	var row := MultiMeshInstance3D.new()
	row.name = "Axes"
	row.multimesh = axes
	row.visibility_range_end = AXE_RANGE
	line.add_child(row)


## Puts the refined platform model around the trunk and hides the blockout disc, which stays
## as the walkable collider.
func _dress_platform(root: Node3D, cedar_id: String, foot: Vector3, platform_y: float) -> void:
	if not ResourceLoader.exists(MODEL_PLATFORM):
		return
	var disc := root.get_node("Platform_%s" % cedar_id) as Node3D
	for mesh_node in disc.find_children("*", "MeshInstance3D", true, false):
		(mesh_node as Node3D).hide()
	var model := (load(MODEL_PLATFORM) as PackedScene).instantiate() as Node3D
	model.name = "PlatformModel_%s" % cedar_id
	model.position = foot + Vector3(0.0, platform_y - PLATFORM_MODEL_HEIGHT, 0.0)
	root.add_child(model)


## The plateau of the Great Cedars: the great cedar, the seven fires and the axe line.
func _build_great_cedars() -> void:
	var data := layout.arena("humbaba")
	var root := Node3D.new()
	root.name = "GreatCedars"
	add_child(root)
	var center: Array = data["center"]
	_add_ring(
		root, _ground(float(center[0]), float(center[1])), float(data["r"]), Color(0.75, 0.22, 0.17)
	)
	var cedar: Dictionary = data["great_cedar"]
	var cedar_at := _ground(float(cedar["x"]), float(cedar["z"]))
	_add_solid_cylinder(
		root,
		"GreatCedar",
		cedar_at + Vector3(0.0, GREAT_CEDAR_HEIGHT * 0.5, 0.0),
		float(cedar["trunk_r"]),
		GREAT_CEDAR_HEIGHT,
		BARK
	)
	_dress_cedar(root, "GreatCedar", cedar_at, GREAT_CEDAR)
	for fire: Dictionary in data["fires"]:
		var at := _ground(float(fire["x"]), float(fire["z"]))
		_add_fire(root, String(fire["id"]), at)
	var creak_at := cedar_at + Vector3.UP * 12.0
	var creak: AudioStream = load(AUDIO_DIR + CEDAR_CREAK)
	_add_spot(root, "CedarCreak", creak, creak_at, 70.0, Vector2(15.0, 40.0))
	var axe: Dictionary = data["axe_line"]
	var axe_at := _ground(float(axe["x"]), float(axe["z"]))
	var line := _add_solid(
		root,
		"AxeLine",
		axe_at + Vector3(0.0, 0.05, 0.0),
		Vector3(float(axe["len"]), 0.1, 0.6),
		Color(0.85, 0.64, 0.1)
	)
	line.collision_layer = 0
	_dress_axe_line(line, float(axe["len"]))


func _add_fire(parent: Node3D, fire_id: String, at: Vector3) -> void:
	var holder := Node3D.new()
	holder.name = "Fire_%s" % fire_id
	holder.position = at
	holder.add_to_group("humbaba_fire")
	parent.add_child(holder)
	var bed: AudioStream = load(AUDIO_DIR + FIRE_BEDS[parent.get_child_count() % FIRE_BEDS.size()])
	_add_spot(holder, "Crackle", bed, Vector3.UP, 30.0).volume_db = -8.0
	var has_basin := ResourceLoader.exists(MODEL_FIRE_BASIN)
	if has_basin:
		holder.add_child((load(MODEL_FIRE_BASIN) as PackedScene).instantiate())
	if ResourceLoader.exists(VFX_FIRE):
		var fire := (load(VFX_FIRE) as PackedScene).instantiate() as Node3D
		fire.position.y = 0.4 if has_basin else 0.0
		holder.add_child(fire)
		return
	var mesh := CylinderMesh.new()
	var flame_scale := 0.5 if has_basin else 1.0
	mesh.top_radius = 0.7 * flame_scale
	mesh.bottom_radius = 0.9 * flame_scale
	mesh.height = FIRE_HEIGHT * flame_scale
	var material := StandardMaterial3D.new()
	material.albedo_color = Color(0.9, 0.45, 0.1)
	material.emission_enabled = true
	material.emission = Color(1.0, 0.55, 0.15)
	var instance := MeshInstance3D.new()
	instance.mesh = mesh
	instance.material_override = material
	instance.position.y = FIRE_HEIGHT * 0.5 * flame_scale + (0.4 if has_basin else 0.0)
	holder.add_child(instance)
	var light := OmniLight3D.new()
	light.light_color = Color(1.0, 0.65, 0.3)
	light.omni_range = FIRE_LIGHT_RANGE
	light.position.y = 2.0
	holder.add_child(light)


## The adversaries of the land, as playable scenes: Ḫumbaba at the keeper's spot, the
## sasabonsam on his bough, watching who walks below, the mapinguari in his marsh.
func _build_cedar_creatures() -> void:
	var root := Node3D.new()
	root.name = "Creatures"
	add_child(root)
	_place_humbaba(root)
	_place_sasabonsam(root)
	_place_mapinguari(root)


func _place_humbaba(root: Node3D) -> void:
	var humbaba := CreatureModel.instance(HUMBABA_SCENE)
	if humbaba == null:
		return
	var keeper: Array = layout.arena("humbaba")["keeper_spot"]
	humbaba.name = "Humbaba"
	humbaba.position = _ground(float(keeper[0]), float(keeper[1]))
	_register_creature(root, humbaba, "humbaba")


func _place_sasabonsam(root: Node3D) -> void:
	var hunter := CreatureModel.instance(SASABONSAM_SCENE) as Sasabonsam
	if hunter == null:
		return
	var arena := layout.arena("sasabonsam")
	var cedar: Dictionary = arena["cedars"][2]
	var trunk := _ground(float(cedar["x"]), float(cedar["z"]))
	var center: Array = arena["center"]
	var inward := Vector3(float(center[0]) - trunk.x, 0.0, float(center[1]) - trunk.z).normalized()
	hunter.name = "Sasabonsam"
	# The bough grows across his gaze, so his legs hang in front of it over the path.
	var along := inward.cross(Vector3.UP)
	var seat := trunk + along * (float(cedar["trunk_r"]) + SASABONSAM_PERCH)
	seat.y = height_at(seat.x, seat.z) + Sasabonsam.PERCH_HEIGHT
	hunter.position = seat
	(hunter.get_node("Visual") as Node3D).rotation.y = MovementMath.yaw_of(inward)
	hunter.ground = height_at
	hunter.bough = _add_bough(root, seat - along * SASABONSAM_PERCH, along)
	_register_creature(root, hunter, "sasabonsam")


## The mapinguari crouches in his marsh, off the main road, facing the trail that leads there.
func _place_mapinguari(root: Node3D) -> void:
	var mapinguari := CreatureModel.instance(MAPINGUARI_SCENE) as Mapinguari
	if mapinguari == null:
		return
	var marsh := layout.poi_position("F01")
	var trail: Array = layout.data["paths"]["mapinguari_trail"]["pts"]
	var back := Vector3(trail[-2][0] - marsh.x, 0.0, trail[-2][1] - marsh.z)
	mapinguari.name = "Mapinguari"
	mapinguari.position = _ground(marsh.x, marsh.z)
	(mapinguari.get_node("Visual") as Node3D).rotation.y = MovementMath.yaw_of(back)
	_register_creature(root, mapinguari, "mapinguari")


## A thick broken bough that leaves the bark of the trunk under `from`, towards `along`.
func _add_bough(root: Node3D, from: Vector3, along: Vector3) -> SasabonsamBough:
	var bough := SasabonsamBough.new()
	bough.name = "SasabonsamBough"
	bough.seat_from_bark = SASABONSAM_PERCH
	bough.position = from + Vector3.DOWN * SasabonsamBough.RADIUS
	bough.rotation.y = atan2(-along.z, along.x)
	root.add_child(bough)
	return bough


func _register_creature(root: Node3D, creature: Node3D, creature_id: String) -> void:
	creature.add_to_group("creature_spawn")
	creature.set_meta("creature_id", creature_id)
	root.add_child(creature)


## The squonk weeps in its glen at dusk and dissolves if someone runs at it (D-038).
func _build_squonk_glen() -> void:
	var squonk := Squonk.new()
	squonk.name = "Squonk"
	squonk.position = _ground(layout.poi_position("C05a").x, layout.poi_position("C05a").z)
	squonk.height_at = height_at
	squonk.hour_of_day = _hour
	add_child(squonk)
	# Its pool of tears must show among the moss.
	for spot in squonk.temper.spots:
		ground.bare_spots.append(
			Vector3(squonk.position.x + spot.x, squonk.position.z + spot.y, SQUONK_HOLLOW)
		)


## The hour on the clock of the land; noon if it has none.
func _hour() -> float:
	var clock := get_node_or_null(^"DayNightCycle") as DayNightCycle
	return clock.time_of_day if clock != null else 12.0


## A looping LandSpot, or a detail heard every `pause.x` to `pause.y` seconds.
func _add_spot(
	parent: Node3D,
	node_name: String,
	stream: AudioStream,
	pos: Vector3,
	reach: float,
	pause := Vector2.ZERO
) -> LandSpot:
	var spot := LandSpot.new()
	spot.name = node_name
	spot.stream = stream
	spot.position = pos
	spot.max_distance = reach
	spot.unit_size = reach / 8.0
	spot.pause_min = pause.x
	spot.pause_max = pause.y
	parent.add_child(spot)
	return spot


func _add_marker(parent: Node3D, node_name: String, pos: Vector3) -> Marker3D:
	var marker := Marker3D.new()
	marker.name = node_name
	marker.position = pos
	parent.add_child(marker)
	return marker
