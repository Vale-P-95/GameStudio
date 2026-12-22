## Blockout of Cedar Deep built at runtime from `cedar_deep_layout.json`
## (design/levels/cedar-deep/cedar-deep-level-design.md, section 6).
## It reuses the generic parts of StillmereWorld (terrain, paths, POIs, scene triggers, rest
## points, light presets) and adds the land's own pieces as untextured primitives: the
## Timber Yard, the leshy ring, the Watch Ridge cedars with platforms and rope bridges, the
## Great Cedars plateau with its seven fires, the river and the creature placeholders.
## All positions come from the JSON; the sizes below are blockout values, not gameplay values.
class_name CedarDeepWorld
extends StillmereWorld

## Half width of the painted band and of its soft border, by path kind (m).
const PAINTED_PATHS := {
	"road": [1.9, 2.4],
	"loop": [0.9, 1.6],
	"trail": [0.7, 1.5],
	"return": [0.5, 1.4],
	"slide": [1.6, 1.8],
	"tracking": [0.35, 1.0],
	"rope": [0.3, 1.0],
}
## Ground layers: moss and grass, needle litter on the steep ground, trodden red earth.
const LAYER_EARTH := 2
const GROUND_UV_SCALE := 0.14
const GROUND_NORMAL_DEPTH := 0.8
## The trodden earth of the concept is a brown under fallen needles, not a red.
const EARTH_TINT := Color(0.56, 0.70, 0.82)
## The modelled cedars of the two arenas. They keep the cylinder of the blockout as collider.
const RIDGE_CEDAR := {
	"model": ["tree_cedar_giant_a", "tree_cedar_giant_b"],
	"atlas": "cedar",
	"lod_ends": [90.0, 220.0],
	"visible_to": 1100.0,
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
const CEDAR_HEIGHT := 45.0
const GREAT_CEDAR_HEIGHT := 70.0
const PLATFORM_RADIUS := 4.5
const PLATFORM_THICKNESS := 0.4
const ROPE_BRIDGE_WIDTH := 1.2
const RIVER_WIDTH := 5.0
const FIRE_HEIGHT := 1.2
const FIRE_LIGHT_RANGE := 22.0
const CLUE_COLOR := Color(0.24, 0.43, 0.69)
const BARK := Color(0.33, 0.22, 0.14)
const LOG_WOOD := Color(0.5, 0.36, 0.2)
const CEDAR_DIR := "res://assets/art/3d/environments/cedar_deep/"
const MODEL_HALL := CEDAR_DIR + "cedar_timber_hall/cedar_timber_hall.glb"
const MODEL_PLATFORM := CEDAR_DIR + "cedar_tree_platform/cedar_tree_platform.glb"
const MODEL_FIRE_BASIN := CEDAR_DIR + "cedar_fire_basin/cedar_fire_basin.glb"
## Height of the refined platform model: its deck sits this far above the model origin.
const VFX_FIRE := "res://src/vfx/fire.tscn"
const PLATFORM_MODEL_HEIGHT := 3.3
const HALL_OFFSET := Vector3(-14.0, 0.0, -10.0)
const HALL_COLLIDER := Vector3(12.0, 5.3, 10.4)
const AUDIO_DIR := "res://audio/"
const FIRE_BEDS := ["ambience/amb_seven_fires_01.ogg", "ambience/amb_seven_fires_02.ogg"]
const SAW_TAKES := ["sfx/sfx_amb_saw_far_01.wav", "sfx/sfx_amb_saw_far_02.wav"]
const YARD_BED := "ambience/amb_timber_yard_01.ogg"
const CEDAR_CREAK := "sfx/sfx_amb_cedar_creak_01.wav"


func _init() -> void:
	layout_path = "res://src/levels/cedar_deep/data/cedar_deep_layout.json"
	heightmap_path = "res://src/levels/cedar_deep/data/cedar_deep_height.r16"
	lighting_path = "res://src/levels/cedar_deep/data/cedar_deep_light_presets.json"
	spawn_poi = "C01"
	start_preset = "cedar_morning"
	dressing_path = "res://src/levels/cedar_deep/data/cedar_deep_dressing.json"
	landing_path = ""
	terrain_detail = "res://assets/art/environments/terrain/detail/terrain_humus_detail.png"
	ground.painted_paths = PAINTED_PATHS
	ground.path_layer = LAYER_EARTH


## Forest floor: humus, needle litter on the steep ground, red cedar bark earth on the banks.
func _terrain_layers() -> Array:
	return [["humus", Color("#4A4034")], ["needles", Color("#2F4A3A")], ["cedar", Color("#7A5A46")]]


func _make_terrain_assets() -> Terrain3DAssets:
	var assets := super._make_terrain_assets()
	for i in assets.get_texture_count():
		var asset: Terrain3DTextureAsset = assets.get_texture_asset(i)
		asset.uv_scale = GROUND_UV_SCALE
		asset.normal_depth = GROUND_NORMAL_DEPTH
	assets.get_texture_asset(LAYER_EARTH).albedo_color = EARTH_TINT
	return assets


## Trodden earth in the yard and at the camps, the bed of the river, then the paths.
func _paint_ground() -> void:
	var river: Dictionary = layout.data["river"]
	ground.paint_line(river["pts"], RIVER_WIDTH * 0.5, 2.5, LAYER_EARTH)
	var yard: Dictionary = layout.data["timber_yard"]
	ground.paint_line([yard["c"], yard["c"]], float(yard["r"]) * 0.42, 14.0, LAYER_EARTH)
	for poi: Dictionary in layout.pois():
		if poi["kind"] in ["rest", "quest"] and float(poi["r"]) < 20.0:
			var at := [poi["x"], poi["z"]]
			var reach := float(poi["r"])
			ground.paint_line([at, at], reach * 0.3, reach * 0.4, LAYER_EARTH)
	super._paint_ground()


func _build_level_content() -> void:
	_build_river()
	_build_timber_yard()
	_build_leshy_ring()
	_build_watch_ridge()
	_build_great_cedars()
	_build_cedar_placeholders()


## Cedar Deep is "closed, almost without sky" (art direction): the atmosphere is golden
## light shafts between the trunks and low mist on the forest floor, both scattered around
## the points of interest so the player meets them along the paths.
func _build_atmosphere() -> void:
	super._build_atmosphere()
	if lighting == null:
		return
	var shafts: Dictionary = lighting.atmosphere.get("light_shafts", {})
	if not shafts.is_empty():
		var light_dir := -sun.global_transform.basis.z
		StorybookAtmosphere.build_light_shafts(
			self,
			_points_around_pois(shafts),
			light_dir,
			float(shafts.get("height", 38.0)),
			Color(shafts.get("color", "#E8C468"))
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
		for i in int(spec.get("per_poi", 1)):
			var x := float(poi["x"]) + rng.randf_range(-spread, spread)
			var z := float(poi["z"]) + rng.randf_range(-spread, spread)
			points.append(_ground(x, z) - Vector3(0.0, 0.3, 0.0))
	return points


func _ground(x: float, z: float) -> Vector3:
	return Vector3(x, height_at(x, z), z)


func _build_river() -> void:
	var river: Dictionary = layout.data["river"]
	var points := PackedVector3Array()
	for pt: Array in river["pts"]:
		var bed := _ground(float(pt[0]), float(pt[1]))
		points.append(bed + Vector3(0.0, 0.15, 0.0))
	var root := Node3D.new()
	root.name = "River"
	add_child(root)
	_add_ribbon(root, points, RIVER_WIDTH, Color(0.16, 0.3, 0.38))
	var ribbon := root.get_node("Ribbon") as MeshInstance3D
	ribbon.material_override = StorybookAtmosphere.make_water_material("river")


func _build_timber_yard() -> void:
	var yard: Dictionary = layout.data["timber_yard"]
	var center: Array = yard["c"]
	var root := Node3D.new()
	root.name = "TimberYard"
	add_child(root)
	var origin := _ground(float(center[0]), float(center[1]))
	_add_ring(root, origin, float(yard["r"]), Color(0.76, 0.42, 0.1))
	# Log piles: four stacks at the corners of the yard, 3 m x 2 m x 8 m each, and a drying rack.
	for i in 4:
		var angle := deg_to_rad(45.0 + 90.0 * i)
		var at := origin + Vector3(cos(angle), 0.0, sin(angle)) * float(yard["r"]) * 0.5
		var pos := Vector3(at.x, height_at(at.x, at.z), at.z)
		_add_prop(root, "LogPile%d" % i, PROP_LOG_PILE, pos, 90.0 * i, Vector3(3.0, 2.0, 8.0))
	_add_spot(root, "YardBed", load(AUDIO_DIR + YARD_BED), origin + Vector3.UP * 2.0, 60.0)
	var saws := AudioStreamRandomizer.new()
	for take: String in SAW_TAKES:
		saws.add_stream(-1, load(AUDIO_DIR + take))
	# Past the edge of the yard: the saw is heard, never seen.
	var saw_at := origin + Vector3(-1.5, 0.0, -1.0) * float(yard["r"])
	saw_at.y = height_at(saw_at.x, saw_at.z) + 2.0
	_add_spot(root, "FarSaw", saws, saw_at, 140.0, Vector2(20.0, 45.0))
	var hall_at := origin + HALL_OFFSET
	hall_at.y = height_at(hall_at.x, hall_at.z)
	_add_prop(root, "TimberHall", MODEL_HALL, hall_at, 0.0, HALL_COLLIDER, true)
	_add_prop(
		root,
		"DryingRack",
		PROP_DRYING_RACK,
		origin + Vector3(8.0, 0.0, 8.0),
		20.0,
		Vector3(6.0, 2.0, 1.0)
	)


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
		_add_pillar(marker, CLUE_COLOR, false)
	var stump: Array = data["offering_stump"]
	var stump_at := _ground(float(stump[0]), float(stump[1]))
	_add_solid_cylinder(
		root, "OfferingStump", stump_at + Vector3(0.0, 0.5, 0.0), 0.8, 1.0, Color(0.4, 0.28, 0.16)
	)
	var exit_at: Array = data["exit"]
	var exit_marker := Marker3D.new()
	exit_marker.name = "Exit"
	exit_marker.position = _ground(float(exit_at[0]), float(exit_at[1]))
	exit_marker.add_to_group("leshy_exit")
	root.add_child(exit_marker)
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
		var mid := (a + b) * 0.5
		var plank := StaticBody3D.new()
		plank.name = "RopeBridge_%s_%s" % [bridge["a"], bridge["b"]]
		plank.collision_layer = LAYER_WORLD
		plank.position = mid - Vector3(0.0, PLATFORM_THICKNESS * 0.5, 0.0)
		plank.look_at_from_position(plank.position, b - Vector3(0.0, PLATFORM_THICKNESS * 0.5, 0.0))
		var size := Vector3(ROPE_BRIDGE_WIDTH, 0.15, a.distance_to(b))
		_add_box_shape(plank, size)
		_add_box_mesh(plank, size, Color(0.35, 0.25, 0.15))
		root.add_child(plank)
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


## Boxes standing where the two fights happen: sasabonsam up on a platform, Humbaba at the
## keeper's spot. Sizes are provisional until the bestiary sheets give final dimensions.
func _build_cedar_placeholders() -> void:
	var root := Node3D.new()
	root.name = "CreaturePlaceholders"
	add_child(root)
	var sasa := layout.arena("sasabonsam")
	var top_cedar: Dictionary = sasa["cedars"][2]
	var sasa_pos := _ground(float(top_cedar["x"]), float(top_cedar["z"]))
	sasa_pos.y += float(top_cedar["platform_y"]) + 1.5
	var size_sasa := Vector3(1.6, 3.0, 1.6)
	var hum := layout.arena("humbaba")
	var keeper: Array = hum["keeper_spot"]
	var hum_pos := _ground(float(keeper[0]), float(keeper[1]))
	hum_pos.y += 3.0
	var size_hum := Vector3(3.0, 6.0, 3.0)
	var specs := [["sasabonsam", sasa_pos, size_sasa], ["humbaba", hum_pos, size_hum]]
	for spec: Array in specs:
		var node := _add_solid(
			root, "%sPlaceholder" % spec[0], spec[1], spec[2], Color(0.7, 0.2, 0.2, 1.0)
		)
		node.add_to_group("creature_placeholder")
		node.set_meta("creature_id", spec[0])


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
