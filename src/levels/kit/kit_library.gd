## Loads the pieces of the Blender building kit once and hands out shared meshes and shapes.
## A piece lives in `<ROOT><name>/`: `<name>.glb`, `_LOD1`, `_LOD2` and `_collision`
## (assets/art/3d/environments/hollow_plains/hp_house_kit/README.md). Every mesh reads one
## atlas; the thin sepia outline goes on the solid surface of the nearest LOD only.
class_name KitLibrary
extends RefCounted

const ROOT := "res://assets/art/3d/environments/"
## Land folder of a piece, by the first word of its name; the others are of Hollow Plains.
const LANDS := {
	"forest": "cedar_deep/",
	"marsh": "stillmere/",
	"mountain": "eight_vales/",
	"coast": "narrows/",
	"floe": "floe/",
	"hold": "scrivenhold/"
}
## Pieces with these first words wear the atlas of their own land.
const ATLAS_LANDS := {"forest": "cedar_deep", "mountain": "eight_vales"}
const SOLID_MATERIAL := "M_HP_HouseKit"
## The textured stone of Cedar Deep's great rocks, inked like the timber.
const ROCK_MATERIAL := "M_CD_Rock"
const SURFACE_PREFIX := "M_surface_"
## Faces of running water in a piece (the cascade of the spring): the river water of the game.
const WATER_MATERIAL := "M_cedar_water"
## Dark green water that lets the pebbles show, as in the pool of plate 103.
const WATER_LOOK := {
	"deep_color": Color("#0F4A52"),
	"shallow_color": Color("#2B7E7C"),
	"sky_shine": 0.12,
	"alpha_shallow": 0.4,
	"alpha_deep": 0.75,
	"depth_fade": 0.6,
}
## Pieces that water runs over, with how wet their timber is.
const SOAKED := {"forest_waterwheel": 1.0, "forest_log_flume": 0.75}
## Pieces kept clear of frost by a fire or by the hands that use them, with how much of it is gone:
## the snow on them is the one modelled on the piece.
const SWEPT: Dictionary[String, float] = {
	"floe_fire_ring": 1.0,
	"floe_fire_seats_a": 0.85,
	"floe_fire_seats_b": 0.85,
	"floe_log_bundle": 0.75,
	"floe_travel_sled": 0.75,
}
const LEAF_MATERIAL := "M_HP_HouseLeaf"
## Surfaces worn by the rock (see LibraryRock) and the ice of the Floe.
const FLOE_ROCK := {"library": "floe_lichen_rock", "library_metres": 3.0, "library_depth": 0.20}
const FLOE_ICE := "res://assets/art/environments/materials/floe/floe_ice_%s.webp"
## Pieces whose loose surface is snow: they wear the one of the ground.
const FLOE_SNOWY: Array[String] = ["floe_ice_plate", "floe_sea_ice", "floe_snow_"]
## Snow lying on a piece of the Floe: in the atlas its place is taken by sewn hide.
const SNOW_MATERIAL := "M_HP_FloeSnow"
## On the ground it lies against the terrain, whose light tint is warm: this one meets it.
const FLOE_DRIFT_TINT := Color(1.07, 1.03, 0.99)
const FLOE_SNOW_TINT := Color(0.84, 0.90, 0.98)
const FLOE_BONE := "res://assets/art/environments/materials/floe/floe_bone_%s.webp"
const FLOE_WOOD := "res://assets/art/environments/materials/floe/floe_wood_%s.webp"
## Surface of the GLB -> shader.
const FLOE_SURFACES: Dictionary[String, String] = {
	"M_HP_FloeRock": "floe_rock",
	"M_HP_FloeIce": "floe_ice",
	"M_HP_FloeBone": "floe_grain",
	"M_HP_FloeWood": "floe_grain",
}
const SANDSTONE_MATERIAL := "M_HP_GorgeRock"
const SANDSTONE := {
	"stone": "#CDC1B4",
	"deep": "#B9ABA8",
	"dust": "#CDB993",
	"library": "hollow_sandstone",
	"library_metres": 4.0,
	"library_depth": 0.2,
	"library_grow": 0.0
}
## The brown bluff of the Floe: the spur of the ice cave and the outcrops by the road. On the
## board it is a grey brown: nearly all the red painted on the model goes.
const BLUFF_MATERIAL := "M_HP_FloeBluff"
const FLOE_BLUFF_ROCK := {
	"stone": "#D6D2D2",
	"deep": "#A8A6B8",
	"dust": "#DCDEE8",
	"library": "narrows_gorge_cliff",
	"library_metres": 5.0,
	"library_depth": 0.22,
	"library_grow": 0.0,
	"library_hue": 0.15
}
## Rocks shaped by nature that were painted with the masonry of the atlas, stretched over the
## boulder: they wear a rock of the library of their land, with no seams and breaks of their own.
## Light and dark stay the ones painted on the mesh, with little of its brown.
const ERRATIC := {
	"stone": "#DDE3F2",
	"deep": "#AEB5CC",
	"dust": "#8E8468",
	"moss": "#B4C46A",
	"library": "stillmere_grey_erratic",
	"library_metres": 2.6,
	"library_depth": 0.14,
	"library_grow": 0.5,
	"library_hue": 0.35
}
const FIELD_ROCK := {
	"stone": "#A87A52",
	"deep": "#7C5843",
	"dust": "#CDB993",
	"library": "hollow_sandstone",
	"library_metres": 2.4,
	"library_depth": 0.12,
	"library_grow": 0.5,
	"library_hue": 0.35
}
const ROCK_PAINTED_HUE := 0.12
## Rows of the atlas (0..1) with stone, plaster and turf: above them timber, below straw and rope.
const STONE_ROWS := Vector2(0.25, 0.75)
const CARVED_META := &"carved"
const NATURAL_ROCKS: Dictionary[String, Dictionary] = {
	"marsh_crag": ERRATIC,
	"marsh_menhir": ERRATIC,
	"marsh_islet_a": ERRATIC,
	"marsh_islet_b": ERRATIC,
	"field_rocks": FIELD_ROCK,
	"balanced_rock": FIELD_ROCK
}
## Faces of pale limestone: graded from the shared stone_city surface, not from the atlas.
const LIMESTONE_MATERIAL := "M_HP_Limestone"
## Trunks and limbs of the village trees that wear a bark of tools/art/bark: the name follows.
const BARK_PREFIX := "M_HP_Bark_"
## Crowns of the village trees made of painted sprays: the leaf atlas of TreeLibrary follows.
const SPRAYS_PREFIX := "M_HP_Leaves_"
const LEAF_SHADER := "res://assets/art/shaders/kit_leaves.gdshader"
## Pieces of this land have living leaves (wind, light through them), by the word after the
## land in their name; "" is the look of the others.
const LEAF_LAND := "mountain"
const LEAF_LOOKS := {
	"": {"tall": 1.6, "sway_amplitude": 0.05},
	# Board 04: deep green with blue shade in the heart of the clump, gold only at the tips.
	"bamboo":
	{
		"tall": 9.0,
		"sway_amplitude": 0.10,
		"tint": Vector3(0.24, 0.47, 0.32),
		"deep_tint": Vector3(0.26, 0.46, 0.50),
		"sunny_tint": Vector3(1.30, 1.16, 0.78),
		"through_color": Color(0.42, 0.66, 0.20),
		"through_strength": 0.30,
	},
}
const GRASS_MATERIAL := "M_HP_HouseGrass"
## The creepers, ferns and tufts on the stone and the banks of this land are green as moss (boards
## 04 and 06): the shared leaf atlas is pale. By the word after the land; straw stays straw.
const GREEN_PIECES: Array[String] = [
	"retain", "undergrowth", "wild", "bamboo", "pool", "path", "gorge", "ford", "stairs", "fern"
]
const GREEN_TINT := Color(0.60, 0.74, 0.60)
## The ivy on the great walls of the village covers the whole hill: darker, so the stone reads.
const WALL_GREEN_TINT := Color(0.38, 0.54, 0.36)
## Ink of the pieces of a land, by the first word of their name; the others keep the common
## sepia. The stones and the plots of the vale are open at the back: where a gap shows the
## inside, the ink fills it, and the common one read as patches of orange clay.
const LAND_INKS := {"mountain": Color("#2C2A2C")}
const LOD_SUFFIXES: Array[String] = ["", "_LOD1", "_LOD2"]

static var _meshes: Dictionary[String, Mesh] = {}
static var _shapes: Dictionary[String, Array] = {}
static var _inks: Dictionary[String, ShaderMaterial] = {}
static var _carved: Dictionary[Dictionary, ShaderMaterial] = {}
static var _floe_snow := {}
static var _floe_materials: Dictionary[String, ShaderMaterial] = {}


## Mesh of a piece at a level of detail (0 near, 2 far); the nearest existing one when the
## piece has fewer levels, null when the piece is missing.
static func mesh(piece: String, level: int, folder := "") -> Mesh:
	var key := "%s%s" % [piece, LOD_SUFFIXES[level]]
	if _meshes.has(key):
		return _meshes[key]
	var path := "%s%s.glb" % [_folder(folder if folder != "" else piece), key]
	var found := LandDressing.mesh_from_scene(path)
	if found == null and level > 0:
		found = mesh(piece, level - 1, folder)
	KitCloth.dress(found)
	_wear_bark(found)
	_wear_sprays(found)
	_add_grain(found, ATLAS_LANDS.get(piece.get_slice("_", 0), ""))
	if found != null and SOAKED.has(piece):
		_soak(found, SOAKED[piece])
	if found != null and SWEPT.has(piece):
		_sweep(found, SWEPT[piece])
	if found != null and level == 0:
		_add_outline(found, _ink_of(piece.get_slice("_", 0)))
	_add_floe_surfaces(found)
	_carve(found, SANDSTONE_MATERIAL, SANDSTONE)
	_carve(found, BLUFF_MATERIAL, FLOE_BLUFF_ROCK, 0.12)
	_carve_natural(found, piece)
	_lay_floe_snow(found, SNOW_MATERIAL)
	if FLOE_SNOWY.any(piece.begins_with):
		_lay_floe_snow(found, LEAF_MATERIAL)
	if found != null:
		_face_with_limestone(found, level == 0)
		_run_water(found)
	if found != null and piece.begins_with(LEAF_LAND):
		_enliven_leaves(found, piece.get_slice("_", 1))
		if piece.get_slice("_", 1) in GREEN_PIECES:
			_green_grass(found, piece.get_slice("_", 1) == "retain")
	KitSway.dress(found, piece)
	_meshes[key] = found
	return found


## The same surfaces as mesh() for a piece placed as a scene of its own: the atlas of its land with
## grain and relief, or a rock of the library. The materials go on the shared mesh, once.
static func dress(target: Mesh, piece: String) -> void:
	_add_grain(target, ATLAS_LANDS.get(piece.get_slice("_", 0), ""))
	_carve_natural(target, piece)


static func _folder(piece: String) -> String:
	return "%s%s%s/" % [ROOT, LANDS.get(piece.get_slice("_", 0), "hollow_plains/"), piece]


## Collision of a piece as [Shape3D, Transform3D] pairs; empty when it has none. A shape takes no
## scale from its node: a piece placed `size` times larger has shapes of its own.
static func shapes(piece: String, size := 1.0) -> Array:
	if not is_equal_approx(size, 1.0):
		return _grown_shapes(piece, snappedf(size, 0.01))
	if _shapes.has(piece):
		return _shapes[piece]
	var found := []
	var path := "%s%s_collision.glb" % [_folder(piece), piece]
	if ResourceLoader.exists(path):
		var scene := (load(path) as PackedScene).instantiate()
		for node in scene.find_children("*", "CollisionShape3D", true, false):
			var collider := node as CollisionShape3D
			var at := collider.transform
			var parent := collider.get_parent() as Node3D
			while parent != null and parent != scene:
				at = parent.transform * at
				parent = parent.get_parent() as Node3D
			found.append([collider.shape, at])
		scene.free()
	_shapes[piece] = found
	return found


static func _grown_shapes(piece: String, size: float) -> Array:
	var key := "%s*%s" % [piece, size]
	if _shapes.has(key):
		return _shapes[key]
	var grown := []
	var wider := Transform3D(Basis.from_scale(Vector3.ONE * size), Vector3.ZERO)
	for pair: Array in shapes(piece):
		var shape := (pair[0] as Shape3D).duplicate() as Shape3D
		if shape is ConcavePolygonShape3D:
			var faces := (shape as ConcavePolygonShape3D).get_faces()
			(shape as ConcavePolygonShape3D).set_faces(wider * faces)
		elif shape is ConvexPolygonShape3D:
			(shape as ConvexPolygonShape3D).points = wider * (shape as ConvexPolygonShape3D).points
		elif shape is BoxShape3D:
			(shape as BoxShape3D).size *= size
		var at: Transform3D = pair[1]
		grown.append([shape, Transform3D(at.basis, at.origin * size)])
	_shapes[key] = grown
	return grown


## A copy of a loose piece of furniture with the shared materials of the interiors, for the
## goods and tools that stand outside the houses.
static func dressed(source: Mesh) -> Mesh:
	var copy := source.duplicate() as Mesh
	for i in copy.get_surface_count():
		var material := copy.surface_get_material(i)
		var label := material.resource_name if material != null else ""
		var pick := "interior_kit"
		if label.contains("Glow"):
			pick = "interior_glow"
		elif label.contains("Grass"):
			pick = "interior_foliage"
		copy.surface_set_material(i, load("%s/%s.tres" % [InteriorRoom.ASSET_DIR, pick]))
	return copy


## The solid surface gets the grain of its matter up close and the stone colour of the land.
static func _wear_bark(target: Mesh) -> void:
	for i in target.get_surface_count() if target != null else 0:
		var plain := target.surface_get_material(i)
		if plain != null and plain.resource_name.begins_with(BARK_PREFIX):
			var bark := plain.resource_name.trim_prefix(BARK_PREFIX)
			target.surface_set_material(i, TreeLibrary.bark_material(bark))


## The crown wears the leaves of a tree atlas, with their wind and their light.
static func _wear_sprays(target: Mesh) -> void:
	for i in target.get_surface_count() if target != null else 0:
		var plain := target.surface_get_material(i)
		if plain != null and plain.resource_name.begins_with(SPRAYS_PREFIX):
			var atlas := plain.resource_name.trim_prefix(SPRAYS_PREFIX)
			target.surface_set_material(i, TreeLibrary.material("leaves", atlas))


static func _add_grain(target: Mesh, land: String) -> void:
	for i in target.get_surface_count() if target != null else 0:
		var plain := target.surface_get_material(i) as BaseMaterial3D
		if plain != null and plain.resource_name == SOLID_MATERIAL:
			target.surface_set_material(i, KitSurface.from(plain, land))


static func _face_with_limestone(target: Mesh, inked: bool) -> void:
	for i in target.get_surface_count():
		var flat := target.surface_get_material(i)
		if flat != null and flat.resource_name == LIMESTONE_MATERIAL:
			target.surface_set_material(i, KitSurface.limestone(inked))


static func _run_water(target: Mesh) -> void:
	for i in target.get_surface_count():
		var flat := target.surface_get_material(i)
		if flat != null and flat.resource_name == WATER_MATERIAL:
			var water := StorybookAtmosphere.make_water_material("river")
			StorybookAtmosphere.drop_mirror(water)
			water.set_shader_parameter("foam_strength", 0.0)
			for key: String in WATER_LOOK:
				water.set_shader_parameter(key, WATER_LOOK[key])
			water.resource_name = WATER_MATERIAL
			target.surface_set_material(i, water)


static func _soak(target: Mesh, amount: float) -> void:
	for i in target.get_surface_count():
		var plain := target.surface_get_material(i) as ShaderMaterial
		if plain != null and plain.resource_name == SOLID_MATERIAL:
			target.surface_set_material(i, KitSurface.soaked(plain, amount))


## Takes the frost of the place off the solid faces of a piece.
static func _sweep(target: Mesh, amount: float) -> void:
	for i in target.get_surface_count():
		var plain := target.surface_get_material(i) as ShaderMaterial
		if plain != null and plain.resource_name == SOLID_MATERIAL:
			target.surface_set_material(i, KitSurface.swept(plain, amount))


## The slate and the ice of the Floe: surfaces of their own with the shared textures.
static func _add_floe_surfaces(target: Mesh) -> void:
	for i in target.get_surface_count() if target != null else 0:
		var plain := target.surface_get_material(i)
		if plain != null and FLOE_SURFACES.has(plain.resource_name):
			target.surface_set_material(i, _floe_material(plain.resource_name))


## A rock modelled by itself keeps the colours painted on its vertices and takes grain, breaks and
## their shade from the library: the surface `label` wears `look` (see LandDressing.stone_material).
static func _carve(target: Mesh, label: String, look: Dictionary, hue := 1.0) -> void:
	for i in target.get_surface_count() if target != null else 0:
		var plain := target.surface_get_material(i)
		if plain == null or plain.resource_name != label:
			continue
		target.surface_set_material(i, _rock_material(label, look, hue))


static func _rock_material(label: String, look: Dictionary, hue: float) -> ShaderMaterial:
	if not _carved.has(look):
		var rock := LandDressing.stone_material(look)
		rock.resource_name = label
		rock.set_shader_parameter("lichen", 0.0)
		rock.set_shader_parameter("painted_hue", hue)
		_carved[look] = rock
	return _carved[look]


## The stone of a natural rock on a surface of its own that wears the library; the ropes, poles and
## planks tied to it keep the kit.
static func _carve_natural(target: Mesh, piece: String) -> void:
	var whole := target as ArrayMesh
	if whole == null or not NATURAL_ROCKS.has(piece) or whole.has_meta(CARVED_META):
		return
	whole.set_meta(CARVED_META, true)
	var made := []
	for i in whole.get_surface_count():
		var paint := whole.surface_get_material(i)
		var arrays := whole.surface_get_arrays(i)
		if paint == null or paint.resource_name != SOLID_MATERIAL:
			made.append([arrays, paint])
			continue
		var parts := _stone_and_rest(arrays)
		if not parts[1].is_empty():
			var rest := arrays.duplicate()
			rest[Mesh.ARRAY_INDEX] = parts[1]
			made.append([rest, paint])
		arrays[Mesh.ARRAY_INDEX] = parts[0]
		made.append(
			[arrays, _rock_material(SOLID_MATERIAL, NATURAL_ROCKS[piece], ROCK_PAINTED_HUE)]
		)
	whole.clear_surfaces()
	for part: Array in made:
		whole.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, part[0])
		whole.surface_set_material(whole.get_surface_count() - 1, part[1])


## Triangles of a kit surface as [on the stone and earth of the atlas, on its other zones].
static func _stone_and_rest(arrays: Array) -> Array[PackedInt32Array]:
	var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var stone := PackedInt32Array()
	var rest := PackedInt32Array()
	for t in range(0, indices.size(), 3):
		var drawn := (uvs[indices[t]].y + uvs[indices[t + 1]].y + uvs[indices[t + 2]].y) / 3.0
		var into := stone if drawn >= STONE_ROWS.x and drawn < STONE_ROWS.y else rest
		into.append_array(indices.slice(t, t + 3))
	return [stone, rest]


## The crust on the ice plates: the snow of the ground, laid from above, over the shades painted
## on the mesh. The cream plaster of the atlas made them look like torn paper.
static func _lay_floe_snow(target: Mesh, label: String) -> void:
	for i in target.get_surface_count() if target != null else 0:
		var plain := target.surface_get_material(i)
		if plain != null and plain.resource_name == label:
			target.surface_set_material(i, _snow_of_the_floe(label))


## Made at its first use, so the other lands never load the snow.
static func _snow_of_the_floe(label: String) -> StandardMaterial3D:
	if not _floe_snow.has(label):
		var snow := StandardMaterial3D.new()
		snow.resource_name = LEAF_MATERIAL
		snow.albedo_texture = load(FloeWorld.SNOW_ALBEDO)
		snow.albedo_color = FLOE_DRIFT_TINT if label == SNOW_MATERIAL else FLOE_SNOW_TINT
		snow.vertex_color_use_as_albedo = true
		snow.uv1_triplanar = true
		snow.uv1_world_triplanar = true
		snow.uv1_scale = Vector3.ONE * 0.25
		snow.roughness = 0.85
		_floe_snow[label] = snow
	return _floe_snow[label]


## Bone and wood keep the thin sepia ink of the kit. No ink hull on slate and ice: on hard
## faceted blocks it opens at every edge and shows as broken strokes.
static func _floe_material(label: String) -> ShaderMaterial:
	if _floe_materials.has(label):
		return _floe_materials[label]
	var made := ShaderMaterial.new()
	made.resource_name = label
	var file: String = FLOE_SURFACES[label]
	made.shader = load("res://assets/art/shaders/%s.gdshader" % file)
	if file == "floe_rock":
		LibraryRock.wear(made, FLOE_ROCK)
		made.set_shader_parameter("snow_albedo", load(FloeWorld.SNOW_ALBEDO))
	elif file == "floe_ice":
		made.set_shader_parameter("ice_albedo", load(FLOE_ICE % "albedo"))
		made.set_shader_parameter("ice_normal", load(FLOE_ICE % "normal"))
	else:
		var bony := label == "M_HP_FloeBone"
		var path := FLOE_BONE if bony else FLOE_WOOD
		made.set_shader_parameter("grain_albedo", load(path % "albedo"))
		made.set_shader_parameter("grain_normal", load(path % "normal"))
		# Linear luminance of the two albedo textures.
		made.set_shader_parameter("mean", 0.616 if bony else 0.068)
		made.set_shader_parameter("strength", 0.6 if bony else 0.55)
		made.set_shader_parameter("along_uv", not bony)
		# Not KitSurface.inked: its copies are re-dressed with the atlas of each land.
		made.next_pass = LandDressing.ink_material()
	_floe_materials[label] = made
	return made


## The atlas faces and the faces with a shared surface of their own get the sepia outline;
## the cut-out bunches of herbs do not.
static func _is_solid(name: String) -> bool:
	return (
		name == SOLID_MATERIAL
		or (name.begins_with(SURFACE_PREFIX) and not name.contains("herb_bundle"))
	)


static func _ink_of(land: String) -> ShaderMaterial:
	if not LAND_INKS.has(land):
		return LandDressing.ink_material()
	if not _inks.has(land):
		var ink := LandDressing.ink_material().duplicate() as ShaderMaterial
		ink.set_shader_parameter("ink", LAND_INKS[land])
		_inks[land] = ink
	return _inks[land]


static func _add_outline(target: Mesh, ink: ShaderMaterial) -> void:
	for i in target.get_surface_count():
		var material := target.surface_get_material(i)
		if (
			material != null
			and (material.resource_name == ROCK_MATERIAL or _is_solid(material.resource_name))
		):
			target.surface_set_material(i, KitSurface.inked(material, ink))


static func _green_grass(target: Mesh, on_wall := false) -> void:
	for i in target.get_surface_count():
		var pale := target.surface_get_material(i) as BaseMaterial3D
		if pale != null and pale.resource_name == GRASS_MATERIAL:
			var green := pale.duplicate() as BaseMaterial3D
			green.albedo_color *= WALL_GREEN_TINT if on_wall else GREEN_TINT
			target.surface_set_material(i, green)


static func _enliven_leaves(target: Mesh, plant: String) -> void:
	for i in target.get_surface_count():
		var flat := target.surface_get_material(i) as BaseMaterial3D
		if flat == null or flat.resource_name != LEAF_MATERIAL:
			continue
		var living := ShaderMaterial.new()
		living.resource_name = LEAF_MATERIAL
		living.shader = load(LEAF_SHADER)
		living.set_shader_parameter("paint_tex", flat.albedo_texture)
		var look: Dictionary = LEAF_LOOKS.get(plant, LEAF_LOOKS[""])
		for key: String in look:
			living.set_shader_parameter(key, look[key])
		target.surface_set_material(i, living)
