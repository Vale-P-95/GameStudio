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

const PLAYER_SCENE_PATH := "res://src/gameplay/player/player.tscn"
const LAYER_WORLD := 1
const LAYER_PLAYER_BODY := 2
## Physics layer of the creature bodies (layer 3 = bit value 4).
const LAYER_CREATURE_BODY := 4
const THIN_FLATS_SCRIPT := "res://src/gameplay/creatures/tarantasio/thin_flats.gd"
const THIN_FLATS_SIDES := 24
const THIN_FLATS_DEPTH := 2.0
const THIN_FLATS_HEIGHT := 2.0
const TERRAIN_TEXTURE_SIZE := 64
const TERRAIN_TEXTURE_DIR := "res://assets/art/environments/terrain"
## Slope (0-1) above which the auto shader shows the hill layer.
const TERRAIN_AUTO_SLOPE := 1.0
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
const PROP_STILT_HOUSE := LANDING_DIR + "landing_stilt_house/landing_stilt_house.glb"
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
	"boardwalk": [Color(0.35, 0.25, 0.15), 1.6],
	"punt": [Color(0.2, 0.4, 0.6), 1.0],
}
## Boardwalk planks float this far above the higher of terrain and water (design 5.2).
const BOARDWALK_LIFT := 0.35

@export var layout_path: String = StillmereLayout.DEFAULT_PATH
@export var heightmap_path: String = StillmereLayout.HEIGHTMAP_PATH
@export var spawn_poi: String = "S01"
@export var with_player: bool = true
@export var show_poi_labels: bool = true
## Light preset applied at the start (see data/stillmere_light_presets.json).
@export var start_preset: String = "dawn_fog"
## Prop scatter rules of this land (empty: no vegetation).
@export_file("*.json") var landing_path := "res://src/levels/stillmere/data/stillmere_landing.json"
@export var dressing_path: String = "res://src/levels/stillmere/data/stillmere_dressing.json"
## Higher graphics quality measured on the GTX 1660 Super (design/art/art-direction.md, PR 215
## and 216): soft shadows on a 4096 atlas, MSAA 2x, anisotropic 8x, light glow. SSAO stays off.
@export var high_quality: bool = true
## Light preset file of this land.
@export var lighting_path: String = StillmereLighting.DEFAULT_PATH
## The hodag's second phase (charge and roar) is off the first time, as the onboarding asks.
@export var hodag_phase_2_enabled: bool = false

var layout: StillmereLayout
var terrain: Terrain3D
var player: Node3D
var arena_state: StillmereArenaState
var lighting: StillmereLighting
var sun: DirectionalLight3D
var environment: Environment
## Name of the light preset currently applied.
var current_preset: String = ""
var dressing: LandDressing

var _inkwell_materials: Dictionary[String, StandardMaterial3D] = {}
var _fired_triggers: Dictionary[String, bool] = {}


func _ready() -> void:
	layout = StillmereLayout.load_file(layout_path)
	if layout == null:
		push_error("Stillmere: layout not found at %s" % layout_path)
		return
	arena_state = StillmereArenaState.new()
	arena_state.name = "ArenaState"
	arena_state.inkwell_changed.connect(_on_inkwell_changed)
	add_child(arena_state)
	_build_environment()
	apply_quality(high_quality)
	_build_terrain()
	if layout.has_water():
		_build_water()
	_build_paths()
	_build_pois()
	_build_level_content()
	_build_triggers()
	_build_rest_points()
	_build_dressing()
	lighting = StillmereLighting.load_file(lighting_path)
	if lighting != null:
		apply_preset(start_preset)
	_build_atmosphere()
	if with_player:
		_spawn_player()


## Vegetation and rocks scattered by LandDressing from `dressing_path`.
func _build_dressing() -> void:
	var rules := LandDressing.load_rules(dressing_path)
	if rules.is_empty():
		return
	dressing = LandDressing.new()
	dressing.name = "Dressing"
	add_child(dressing)
	dressing.build(rules, layout, layout.terrain_size(), height_at)


## Ground layers as [name, colour] pairs, from the colour palette of the visual bible.
## Layer 0 is the flat ground, 1 the steep ground, 2 the banks. Subclasses override this.
func _terrain_layers() -> Array:
	return [["marsh", Color("#7E8F5A")], ["hill", Color("#8A7B62")], ["mud", Color("#5A4A38")]]


## Hook for the subclasses: the village, the arenas and the creature placeholders of a land.
## Stillmere builds the Landing and its three arenas here.
func _build_level_content() -> void:
	_build_village()
	LandingSet.build(self, landing_path)
	_build_hodag_arena()
	_build_kappa_ford()
	_build_hollow()
	_build_placeholders()
	_build_thin_flats()


## Graphics quality switch (same values as the style test, `_apply_quality`). `high` false
## restores the starting values.
func apply_quality(high: bool) -> void:
	RenderingServer.directional_shadow_atlas_set_size(4096 if high else 2048, true)
	RenderingServer.directional_soft_shadow_filter_set_quality(
		(
			RenderingServer.SHADOW_QUALITY_SOFT_HIGH
			if high
			else RenderingServer.SHADOW_QUALITY_SOFT_LOW
		)
	)
	sun.shadow_blur = 1.6 if high else 1.0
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
	if lighting == null:
		return ""
	var next := lighting.next_preset(current_preset)
	if next == "" or not apply_preset(next):
		return ""
	rested.emit(poi_id, next)
	return next


func _physics_process(_delta: float) -> void:
	if player == null or terrain == null:
		return
	var depth := (
		layout.water_level() - height_at(player.global_position.x, player.global_position.z)
	)
	player.set("environment_speed_scale", StillmereWater.speed_scale(depth))
	player.set("sprint_allowed", not StillmereWater.blocks_sprint(depth))


## Terrain height at a world position, from Terrain3D.
func height_at(x: float, z: float) -> float:
	return terrain.data.get_height(Vector3(x, 0.0, z))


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
	var atmo := lighting.atmosphere
	for spec: Dictionary in atmo.get("reflection_probes", []):
		var at: Array = spec["at"]
		var ext: Array = spec["extents"]
		add_child(
			StorybookAtmosphere.make_reflection_probe(
				Vector3(at[0], at[1], at[2]), Vector3(ext[0], ext[1], ext[2])
			)
		)
	var mist: Dictionary = atmo.get("mist", {})
	if mist.is_empty() or not layout.data.has("lake"):
		return
	var lake: Dictionary = layout.data["lake"]
	var centre: Array = lake["c"]
	var rng := RandomNumberGenerator.new()
	rng.seed = int(mist.get("seed", 7))
	var points := PackedVector3Array()
	for i in int(mist.get("count", 40)):
		var angle := rng.randf() * TAU
		var radius := sqrt(rng.randf_range(0.15, 1.0))
		var x := float(centre[0]) + cos(angle) * float(lake["a"]) * radius
		var z := float(centre[1]) + sin(angle) * float(lake["b"]) * radius
		points.append(Vector3(x, maxf(height_at(x, z), layout.water_level()) - 0.5, z))
	var size: Array = mist.get("size", [34.0, 7.0])
	StorybookAtmosphere.build_mist(
		self,
		points,
		Vector2(size[0], size[1]),
		Color(mist.get("color", "#C9D4CF")),
		float(mist.get("opacity", 0.45))
	)


func _build_terrain() -> void:
	terrain = Terrain3D.new()
	terrain.name = "Terrain"
	terrain.region_size = Terrain3D.SIZE_256
	terrain.vertex_spacing = 1.0
	# Blockout: no texture layers yet, but a real renderer needs an assets list and a material.
	terrain.assets = _make_terrain_assets()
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
	terrain.data.import_images([image, null, null], Vector3(-half, 0.0, -half), 0.0, 1.0)
	terrain.collision_mode = COLLISION_DYNAMIC_GAME
	# Terrain3D blends the overlay in proportion to flatness (1 on flat ground), so the flat
	# layer is the overlay and the steep one the base. Set after the data exists, when the
	# material has built its shader, or the values are lost.
	terrain.material.set_shader_param("auto_base_texture", 1)
	terrain.material.set_shader_param("auto_overlay_texture", 0)
	terrain.material.set_shader_param("auto_slope", TERRAIN_AUTO_SLOPE)


## Placeholder ground layers from the colour palette of the visual bible (section 4): sage
## grass for the flat marsh, ochre earth where the slope is steep, dark mud for the banks.
func _make_terrain_assets() -> Terrain3DAssets:
	var assets := Terrain3DAssets.new()
	var layers := _terrain_layers()
	for i in layers.size():
		var asset := Terrain3DTextureAsset.new()
		asset.name = layers[i][0]
		asset.albedo_texture = _layer_texture(layers[i][0], "albedo", layers[i][1], true)
		asset.normal_texture = _layer_texture(layers[i][0], "normal", Color(0.5, 0.5, 1.0), false)
		asset.uv_scale = 0.05
		assets.set_texture_asset(i, asset)
	return assets


## The painted texture of a ground layer (tools/art/make_terrain_textures.py), or the flat
## fallback when the file is missing. Albedo and normal must share one size for Terrain3D.
func _layer_texture(layer: String, kind: String, color: Color, noisy: bool) -> Texture2D:
	var path := "%s/terrain_%s_%s.png" % [TERRAIN_TEXTURE_DIR, layer, kind]
	if ResourceLoader.exists(path):
		return load(path)
	return _flat_texture(color, noisy)


func _flat_texture(color: Color, noisy: bool) -> ImageTexture:
	var image := Image.create(TERRAIN_TEXTURE_SIZE, TERRAIN_TEXTURE_SIZE, true, Image.FORMAT_RGBA8)
	image.fill(color)
	if noisy:
		var rng := RandomNumberGenerator.new()
		rng.seed = hash(color.to_html())
		for y in TERRAIN_TEXTURE_SIZE:
			for x in TERRAIN_TEXTURE_SIZE:
				image.set_pixel(x, y, color.lightened(rng.randf_range(-0.06, 0.06)))
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)


func _build_water() -> void:
	var size := layout.terrain_size()
	var plane := PlaneMesh.new()
	plane.size = Vector2(size, size)
	var material := StorybookAtmosphere.make_water_material("lake")
	var water := MeshInstance3D.new()
	water.name = "Water"
	water.mesh = plane
	water.material_override = material
	water.position.y = layout.water_level()
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(water)


func _build_paths() -> void:
	var root := Node3D.new()
	root.name = "Paths"
	add_child(root)
	var paths := layout.paths()
	for key: String in paths:
		var info: Dictionary = paths[key]
		var style: Array = PATH_STYLE.get(info["kind"], [Color.WHITE, 1.0])
		var points := PackedVector3Array()
		for pt: Array in info["pts"]:
			var x := float(pt[0])
			var z := float(pt[1])
			var lift := 0.08
			var y := height_at(x, z)
			if info["kind"] == "boardwalk":
				y = maxf(y, layout.water_level()) + BOARDWALK_LIFT
				lift = 0.0
			points.append(Vector3(x, y + lift, z))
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
			_add_boardwalk(path, points, float(style[1]), style[0])
		elif info["kind"] != "punt":
			_add_ribbon(path, points, float(style[1]), style[0])


func _add_ribbon(parent: Node3D, points: PackedVector3Array, width: float, color: Color) -> void:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for i in points.size():
		var tangent := (
			(points[mini(i + 1, points.size() - 1)] - points[maxi(i - 1, 0)]).normalized()
		)
		var side := tangent.cross(Vector3.UP).normalized() * width * 0.5
		surface.set_normal(Vector3.UP)
		surface.set_uv(Vector2(0.0, float(i)))
		surface.add_vertex(points[i] - side)
		surface.set_normal(Vector3.UP)
		surface.set_uv(Vector2(1.0, float(i)))
		surface.add_vertex(points[i] + side)
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	var instance := MeshInstance3D.new()
	instance.name = "Ribbon"
	instance.mesh = surface.commit()
	instance.material_override = material
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(instance)


func _add_boardwalk(parent: Node3D, points: PackedVector3Array, width: float, color: Color) -> void:
	for i in points.size() - 1:
		var a := points[i]
		var b := points[i + 1]
		var length := a.distance_to(b)
		var body := StaticBody3D.new()
		body.name = "Plank%d" % i
		body.collision_layer = LAYER_WORLD
		var mid := (a + b) * 0.5
		body.position = mid
		body.look_at_from_position(mid, b, Vector3.UP)
		var size := Vector3(width, 0.25, length)
		_add_box_shape(body, size)
		_add_box_mesh(body, size, color)
		parent.add_child(body)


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
		_add_pillar(marker, color, entry["phase"] == "F")
		if show_poi_labels:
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
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	if ghost:
		material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	var instance := MeshInstance3D.new()
	instance.name = "Pillar"
	instance.mesh = mesh
	instance.material_override = material
	instance.position.y = 3.0
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(instance)


## Black pool of living ink (D-042): a dark disc whose glow switches off when quiet.
func _add_inkwell(parent: Node3D, entry: Dictionary) -> void:
	var mesh := CylinderMesh.new()
	mesh.top_radius = float(entry["r"]) * 0.5
	mesh.bottom_radius = mesh.top_radius
	mesh.height = 0.1
	var material := StandardMaterial3D.new()
	material.albedo_color = Color(0.02, 0.02, 0.06)
	material.emission_enabled = true
	material.emission = Color(0.55, 0.45, 0.1)
	material.emission_energy_multiplier = 0.6
	var instance := MeshInstance3D.new()
	instance.name = "InkPool"
	instance.mesh = mesh
	instance.material_override = material
	instance.position.y = maxf(0.05, layout.water_level() - float(entry["y"]) + 0.05)
	parent.add_child(instance)
	_inkwell_materials[entry["id"]] = material


func _on_inkwell_changed(inkwell_id: String, state: StringName) -> void:
	var material: StandardMaterial3D = _inkwell_materials.get(inkwell_id)
	if material != null:
		material.emission_enabled = state == StillmereArenaState.ALIVE


## The Landing: houses on stilts and drying racks, sized as in design 5.2 (6 x 8 m, ridge 5.5 m).
func _build_village() -> void:
	var root := Node3D.new()
	root.name = "Village"
	add_child(root)
	# House id -> footprint (x, z) of the box collider; the model is 6 x 8 m and turns to fit.
	var houses := {
		"S04b": Vector3(8.0, 4.5, 6.0),
		"S04c": Vector3(6.0, 5.5, 8.0),
		"S04e": Vector3(6.0, 5.5, 8.0)
	}
	for id: String in houses:
		var size: Vector3 = houses[id]
		var yaw := 90.0 if size.x > size.z else 0.0
		_add_prop(
			root,
			id + "_house",
			PROP_STILT_HOUSE,
			layout.poi_position(id),
			yaw,
			Vector3(minf(size.x, size.z), 5.5, maxf(size.x, size.z)),
			true
		)
	_add_prop(
		root,
		"DryingRacks",
		PROP_DRYING_RACK,
		layout.poi_position("S04d"),
		0.0,
		Vector3(6.0, 2.0, 1.0)
	)
	var dock := layout.poi_position("S04a")
	_add_solid(
		root,
		"DockStone",
		dock + Vector3(0.0, 0.7, 0.0),
		Vector3(1.2, 1.4, 1.2),
		Color(0.5, 0.5, 0.5)
	)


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
	for i in (data["logs"] as Array).size():
		var log_data: Dictionary = data["logs"][i]
		var length := float(log_data["len"])
		var pos := Vector3(float(log_data["x"]), 0.0, float(log_data["z"]))
		pos.y = height_at(pos.x, pos.z) + 0.6
		var body := StaticBody3D.new()
		body.name = "Log%d" % i
		body.collision_layer = LAYER_WORLD
		body.position = pos
		body.rotation_degrees.y = float(log_data["yaw"])
		var mesh := CylinderMesh.new()
		mesh.top_radius = 0.6
		mesh.bottom_radius = 0.6
		mesh.height = length
		var shape := CylinderShape3D.new()
		shape.radius = 0.6
		shape.height = length
		var mesh_instance := MeshInstance3D.new()
		mesh_instance.mesh = mesh
		mesh_instance.material_override = _flat(Color(0.4, 0.28, 0.16))
		var collider := CollisionShape3D.new()
		collider.shape = shape
		for node: Node3D in [mesh_instance, collider]:
			node.rotation_degrees.x = 90.0
			body.add_child(node)
		root.add_child(body)
	var stumps := StaticBody3D.new()
	stumps.name = "Stumps"
	stumps.collision_layer = LAYER_WORLD
	root.add_child(stumps)
	var multimesh := MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	var stump_mesh := CylinderMesh.new()
	stump_mesh.top_radius = 0.4
	stump_mesh.bottom_radius = 0.5
	stump_mesh.height = 0.8
	multimesh.mesh = stump_mesh
	var stump_points: Array = data["stumps"]
	multimesh.instance_count = stump_points.size()
	for i in stump_points.size():
		var pt: Array = stump_points[i]
		var pos := Vector3(float(pt[0]), height_at(float(pt[0]), float(pt[1])) + 0.4, float(pt[1]))
		multimesh.set_instance_transform(i, Transform3D(Basis.IDENTITY, pos))
		var collider := CollisionShape3D.new()
		var shape := CylinderShape3D.new()
		shape.radius = 0.45
		shape.height = 0.8
		collider.shape = shape
		collider.position = pos
		stumps.add_child(collider)
	var stump_instance := MultiMeshInstance3D.new()
	stump_instance.multimesh = multimesh
	stump_instance.material_override = _flat(Color(0.45, 0.33, 0.2))
	root.add_child(stump_instance)
	for pool: Dictionary in data["pools"]:
		var pos := Vector3(
			float(pool["x"]), height_at(float(pool["x"]), float(pool["z"])) + 0.05, float(pool["z"])
		)
		_add_disc(root, pos, float(pool["r"]), Color(0.2, 0.15, 0.1), "Pool")
	var lever: Array = data["trap"]["lever"]
	_add_solid(
		root,
		"TrapLever",
		Vector3(
			float(lever[0]), height_at(float(lever[0]), float(lever[1])) + 0.5, float(lever[1])
		),
		Vector3(0.4, 1.0, 0.4),
		Color(0.9, 0.7, 0.2)
	)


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
	var bar_node := _add_solid(
		root,
		"WrestleBar",
		Vector3(
			float(bar["x"]), height_at(float(bar["x"]), float(bar["z"])) + 0.2, float(bar["z"])
		),
		Vector3(float(bar["wid"]), 0.4, float(bar["len"])),
		Color(0.55, 0.5, 0.42)
	)
	bar_node.rotation_degrees.y = float(bar["yaw"])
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
	for island: Dictionary in data["islands"]:
		var pos := Vector3(float(island["x"]), 0.4, float(island["z"]))
		_add_solid_cylinder(
			root, island["id"], pos, float(island["r"]), 0.8, Color(0.3, 0.42, 0.25)
		)
	for wreck: Dictionary in data["wrecks"]:
		var pos := Vector3(float(wreck["x"]), 0.6, float(wreck["z"]))
		var node := _add_solid(
			root,
			wreck["id"],
			pos,
			Vector3(float(wreck["wid"]), 1.2, float(wreck["len"])),
			Color(0.4, 0.3, 0.2)
		)
		node.rotation_degrees.y = float(wreck["yaw"])
	for post: Dictionary in data["mooring_posts"]:
		_add_solid_cylinder(
			root,
			post["id"],
			Vector3(float(post["x"]), 1.0, float(post["z"])),
			0.2,
			2.0,
			Color(0.35, 0.25, 0.15)
		)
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
	var mesh := CylinderMesh.new()
	mesh.top_radius = shape.radius
	mesh.bottom_radius = shape.radius
	mesh.height = 2.0
	var material := StandardMaterial3D.new()
	material.albedo_color = Color(0.9, 0.82, 0.2, 0.35)
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	var instance := MeshInstance3D.new()
	instance.mesh = mesh
	instance.material_override = material
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	area.add_child(instance)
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


func _unhandled_input(event: InputEvent) -> void:
	if player == null or not event.is_action_pressed("interact"):
		return
	for node in get_tree().get_nodes_in_group("rest_point"):
		var area := node as Area3D
		if area != null and area.overlaps_body(player):
			rest(String(area.get_meta("poi_id")))
			get_viewport().set_input_as_handled()
			return


func _on_trigger_entered(body: Node3D, scene_id: String) -> void:
	if body != player or _fired_triggers.has(scene_id):
		return
	_fired_triggers[scene_id] = true
	var preset := lighting.preset_for_scene(scene_id) if lighting != null else ""
	if preset != "":
		apply_preset(preset)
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
		var ground := maxf(height_at(pos.x, pos.z), layout.water_level())
		var scene_path: String = CREATURE_SCENES.get(spec[0], "")
		if scene_path != "" and ResourceLoader.exists(scene_path):
			var creature: Node3D = (load(scene_path) as PackedScene).instantiate()
			creature.name = String(spec[0]).capitalize()
			creature.position = Vector3(pos.x, ground, pos.z)
			creature.add_to_group("creature_spawn")
			creature.set_meta("creature_id", spec[0])
			if spec[0] == "hodag":
				creature.set_meta("phase_2_enabled", hodag_phase_2_enabled)
			root.add_child(creature)
			continue
		pos.y = ground + size.y * 0.5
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
	add_child(player)
	terrain.collision_target = player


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


func _add_disc(
	parent: Node3D, pos: Vector3, radius: float, color: Color, node_name: String
) -> void:
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius
	mesh.bottom_radius = radius
	mesh.height = 0.05
	var instance := MeshInstance3D.new()
	instance.name = node_name
	instance.mesh = mesh
	instance.material_override = _flat(color)
	instance.position = pos
	parent.add_child(instance)


## Thin unshaded ring that shows the footprint of an arena; no collision.
func _add_ring(parent: Node3D, pos: Vector3, radius: float, color: Color) -> void:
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
