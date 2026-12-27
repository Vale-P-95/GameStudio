## The trees built by tools/blender/trees (make_tree, make_conifer, make_forest_floor): bark and
## leaves painted by the house
## renderer batches a wood into a few draw calls and every tree picks its own level.
class_name TreeLibrary
extends RefCounted

## What a mesh is for: many plants in a MultiMesh; a node with one plant (LodMesh.join, `alone`);
## the shadow of that one, whose levels swap at once, far from the eye: a shadow with two levels
## in it would cost more than the change is worth.
enum Use { CELL, ALONE, SHADOW }

const DIR := "res://assets/art/3d/environments/trees/"
const LEAVES_SHADER := preload("res://assets/art/shaders/storybook_leaves.gdshader")
const BARK_SHADER := preload("res://assets/art/shaders/storybook_bark.gdshader")
## Barks made by tools/art/bark: which model wears which, and the look of each (barks.json).
const BARKS_FILE := DIR + "textures/bark/barks.json"
const LEVELS := 3
## Distance (m) at which each level gives way to the next, for a tree at scale 1 seen by a
## 65 degree camera on a 1080 line screen. The engine scales it for other screens and sizes.
const LOD_ENDS: Array[float] = [28.0, 75.0]
## Leaf atlases that wear the bark of another species.
const BARK_OF := {
	"shrub": "oak",
	"maple": "oak",
	"stillmere_flora": "alder",
	"cedar_deep_flora": "cedar",
	"hollow_plains_flora": "alder",
	"eight_vales_flora": "oak",
	"narrows_flora": "cedar",
	"floe_flora": "alder",
	"scrivenhold_flora": "oak"
}
## Looks that use the pictures of another species.
const PICTURES_OF := {"fallen_cedar": "cedar"}
## Moss and lichen of the bark by species, over the values of the shader.
const BARK_LOOK := {
	# Barks of the flora of a land that borrows the pictures of another species (BARK_OF): the
	# pale poplar of the plains, the blue grey pine of the ice, the near black linden.
	"hollow_plains_flora": {"weathering": Vector3(1.55, 1.5, 1.42), "moss_amount": 0.2},
	"floe_flora": {"weathering": Vector3(0.72, 0.86, 1.08), "moss_amount": 0.0},
	"scrivenhold_flora": {"weathering": Vector3(0.42, 0.42, 0.58), "moss_amount": 0.15},
	# Dead wood on the ground: the red has washed out to grey brown and moss covers the top.
	"fallen_cedar":
	{
		"weathering": Vector3(0.66, 1.22, 1.34),
		"normal_depth": 1.4,
		"moss_patches": 0.35,
		"moss_color": Color("#4F6330"),
		"moss_amount": 0.92,
		"moss_reach": 0.5,
		"lichen_color": Color("#8B917A"),
		"lichen_amount": 0.4,
	},
	"cedar":
	{
		"normal_depth": 1.4,
		"moss_patches": 0.85,
		"moss_color": Color("#46582C"),
		"moss_amount": 0.8,
		"moss_reach": 0.5,
		"lichen_color": Color("#7E8468"),
		"lichen_amount": 0.24,
	},
	"alder":
	{
		"moss_color": Color("#74803F"),
		"moss_amount": 0.75,
		"lichen_color": Color("#C4C4AC"),
		"lichen_amount": 0.45,
		"shadow_tint": Color(0.42, 0.41, 0.56),
		"mid_tint": Color(0.80, 0.75, 0.70),
		"light_tint": Vector3(1.12, 1.02, 0.84),
	},
}

## Light on the leaves by species, over the values of the shader: a cedar wood is dark, its
## shadows are blue and little light comes through the needles.
const LEAF_LOOK := {
	# The small plants of a land (tools/blender/flora): flat leaves and petals keep their own
	# colours, and are not dissolved when seen edge-on like the sprays of a crown.
	"stillmere_flora":
	{
		"deep_tint": Color(0.62, 0.62, 0.70),
		"sunny_tint": Color(1.0, 0.98, 0.90),
		"tone_variation": 0.18,
		"shadow_tint": Color(0.38, 0.40, 0.56),
		"mid_tint": Color(0.66, 0.68, 0.66),
		"light_tint": Vector3(0.98, 0.95, 0.82),
		"through_strength": 0.22,
		"edge_dissolve": 0.0,
		# Petals and fruits share these sheets: they keep more of their own colour.
		"patch_variation": 0.65,
		"mass_depth": 0.4,
	},
	"maple":
	{
		# Boards 04 and 06: coral, orange and vermilion crowns, bright, with sky between the layers.
		"deep_tint": Color(0.66, 0.48, 0.58),
		"sunny_tint": Color(1.0, 0.98, 0.84),
		"tone_variation": 0.42,
		"cloud_gaps": 0.75,
		"shadow_tint": Color(0.50, 0.40, 0.56),
		"mid_tint": Color(0.86, 0.84, 0.80),
		"light_tint": Vector3(1.30, 2.30, 3.00),
		"band_low": 0.26,
		"band_high": 0.66,
		"through_color": Color(0.94, 0.50, 0.22),
		"through_strength": 0.42,
	},
	"alder":
	{
		"deep_tint": Color(0.56, 0.62, 0.62),
		"sunny_tint": Color(0.96, 0.95, 0.80),
		"shadow_tint": Color(0.48, 0.54, 0.66),
		"mid_tint": Color(0.82, 0.86, 0.84),
		"light_tint": Vector3(1.30, 1.24, 1.02),
		"through_strength": 0.45,
	},
	"cedar":
	{
		"deep_tint": Color(0.50, 0.58, 0.66),
		"sunny_tint": Color(0.94, 0.94, 0.72),
		"shadow_tint": Color(0.42, 0.50, 0.66),
		"mid_tint": Color(0.80, 0.86, 0.80),
		"light_tint": Vector3(1.46, 1.36, 0.98),
		"through_strength": 0.3,
		# Needles are fine lines already: more relief would turn them into stripes.
		"leaf_relief": 0.35,
		# Boughs of the giants are wide: so are the patches.
		"patch_waves": 0.4,
		"patch_variation": 1.0,
		"patch_warm": Vector3(2.0, 1.5, 0.6),
		"patch_cool": Vector3(0.88, 0.94, 1.05),
		# Seen from below, a giant is all underside: the tones come from its boughs instead.
		"mass_depth": 0.4,
		"air_hue": Vector3(1.0, 1.6, 2.75),
		"air_amount": 0.95,
	},
}

## Median linear brightness of the leaves of each atlas, the point their relief starts from.
const LEAF_MID := {
	"alder": 0.106,
	"cedar": 0.059,
	"maple": 0.126,
	"oak": 0.125,
	"shrub": 0.130,
	"vale_garden": 0.252,
	"cedar_deep_flora": 0.135,
	"eight_vales_flora": 0.203,
	"floe_flora": 0.195,
	"hollow_plains_flora": 0.289,
	"narrows_flora": 0.198,
	"scrivenhold_flora": 0.106,
	"stillmere_flora": 0.205,
}

## The lands whose small plants wear the look of "stillmere_flora".
const FLORA_ATLASES: Array[String] = [
	"cedar_deep_flora",
	"hollow_plains_flora",
	"eight_vales_flora",
	"narrows_flora",
	"floe_flora",
	"scrivenhold_flora",
]

## Levels (1, 2) not to take from the model, which has spoiled them (another colour, no flowers,
## another outline), but to make out of the one before with as many triangles (ThinMesh.matched).
const REBUILD: Dictionary[String, Array] = {
	"tree_glasswort_a": [1, 2],
	"tree_treefern_a": [2],
	"tree_lily_cream_a": [2],
	"tree_foxglove_purple_a": [2],
	"tree_thrift_a": [1, 2],
	"tree_geranium_a": [1, 2],
	"tree_marigold_a": [1, 2],
	"tree_starwort_a": [1, 2],
	"tree_lotus_a": [1, 2],
	"tree_lichen_coral_a": [1, 2],
	"tree_iris_a": [1, 2],
	"tree_spiderlily_a": [1, 2],
	"tree_bellflower_a": [1, 2],
	"tree_avens_a": [1, 2],
	"tree_rotlog_coral_a": [1, 2],
}
## Pictures of the atlas that the spoiled level 2 of a model has well done: cells of
## ThinMesh.PICTURES.
const GOOD_PICTURES: Dictionary[String, Array] = {
	"tree_thrift_a": [Vector2i(2, 7), Vector2i(3, 7)],  # The flowers.
	"tree_spiderlily_a": [Vector2i(3, 7), Vector2i(8, 3)],  # Leaves and stems.
	"tree_bellflower_a": [Vector2i(8, 3)],  # The stems.
}

static var _meshes: Dictionary[String, Mesh] = {}
static var _rebuilt: Dictionary[String, Mesh] = {}
static var _materials: Dictionary[String, ShaderMaterial] = {}
static var _barks: Dictionary = {}


## Lets go of what the land just left has loaded (LandMemory).
static func forget() -> void:
	_meshes.clear()
	_rebuilt.clear()
	_materials.clear()


## Number of levels of detail of a model: LOD_ENDS plus the far one.
static func level_count() -> int:
	return LEVELS


## Mesh of a model ("tree_oak_a") wearing the paint of `atlas` ("oak"). The levels of detail
## live inside it, so one node or one MultiMesh is enough. Null when a file is missing.
## While LightInMatter is on, the leaves of a model with a baked CrownField wear crown_leaves.
## `finest` skips the levels before it: the mesh that casts the shadow starts from the second.
## "cedar@narrows" is the atlas "cedar" with the bark that land gives to its trees.
## One more distance in `ends` than the models need adds a last level, made by ThinMesh.
## `use`: what the mesh is for (Use).
static func mesh(
	model: String, atlas: String, ends: Array = LOD_ENDS, finest: int = 0, use := Use.CELL
) -> Mesh:
	var lit := LightInMatter.is_on()
	var land := atlas.get_slice("@", 1) if atlas.contains("@") else ""
	var key := "%s|%s|%s|%d%s" % [model, atlas, ends, finest, "|lit" if lit else ""]
	key += "|%d" % use
	if _meshes.has(key):
		return _meshes[key]
	atlas = atlas.get_slice("@", 0)
	var levels: Array[Mesh] = []
	for level in range(finest, LEVELS):
		var source := _level(model, level)
		if source == null:
			return null
		levels.append(source)
	if ends.size() >= levels.size():
		levels.append(ThinMesh.of(levels[-1]))
	var joined := ArrayMesh.new()
	for part: String in ["bark", "leaves", "cut"]:
		var whole := 0.0
		for level in finest:
			whole = maxf(whole, LodMesh.area_of(_level(model, level), part))
		LodMesh.join(joined, levels, ends, part, use != Use.SHADOW, use == Use.ALONE, whole)
		if joined.get_surface_count() > 0:
			var last := joined.get_surface_count() - 1
			if joined.surface_get_material(last) == null:
				var paint: ShaderMaterial = null
				if lit and part == "leaves":
					paint = _crown_material(model, atlas)
				if part == "bark" and not bark_of(model, land).is_empty():
					paint = bark_material(bark_of(model, land))
				joined.surface_set_material(last, paint if paint != null else material(part, atlas))
	_meshes[key] = joined
	return joined


## Triangles of one level of a mesh made by `mesh`; level 0 is the finest.
static func triangles(model: String, level: int) -> int:
	var source := _level(model, level)
	return source.get_faces().size() / 3 if source != null else 0


## One level of a model, its own or the one that stands in for it (REBUILD).
static func _level(model: String, level: int) -> Mesh:
	var own := LandDressing.mesh_from_scene("%s%s_LOD%d.glb" % [DIR, model, level])
	if own == null or level not in REBUILD.get(model, []):
		return own
	var key := "%s|%d" % [model, level]
	if not _rebuilt.has(key):
		var good: Array = GOOD_PICTURES.get(model, []) if level == 2 else []
		_rebuilt[key] = ThinMesh.matched(_level(model, level - 1), own, level, good)
	return _rebuilt[key]


## Shared material of a part of the trees that use `atlas`: "leaves", "bark", or "cut" (sawn faces
## and shelf fungi).
static func material(part: String, atlas: String) -> ShaderMaterial:
	var wearer := atlas
	if part == "bark":
		atlas = BARK_OF.get(atlas, atlas)
	var key := "%s|%s" % [part, wearer if part == "bark" and BARK_LOOK.has(wearer) else atlas]
	if _materials.has(key):
		return _materials[key]
	var paint := ShaderMaterial.new()
	var pictures: String = PICTURES_OF.get(atlas, atlas)
	var texture := "%stextures/tree_%s_%s.png" % [DIR, pictures, part]
	paint.shader = LEAVES_SHADER if part == "leaves" else BARK_SHADER
	paint.set_shader_parameter("%s_tex" % ("leaves" if part == "leaves" else "bark"), load(texture))
	if part == "cut":
		paint.set_shader_parameter("moss_amount", 0.0)
		paint.set_shader_parameter("normal_depth", 0.0)
	if part == "leaves":
		var look := "stillmere_flora" if atlas in FLORA_ATLASES else atlas
		_set_look(paint, LEAF_LOOK.get(look, {}))
		if LEAF_MID.has(pictures):
			paint.set_shader_parameter("leaf_mid", LEAF_MID[pictures])
	if part == "bark":
		var normal := "%stextures/tree_%s_bark_normal.png" % [DIR, pictures]
		paint.set_shader_parameter("bark_normal", load(normal))
		_set_look(paint, BARK_LOOK.get(atlas, {}))
		_set_look(paint, BARK_LOOK.get(wearer, {}) if wearer != atlas else {})
	_materials[key] = paint
	return paint


## Name of the bark a model wears ("oak_plains"), "" when it still wears the one of its atlas.
## A land can give its own bark to a model that grows in more than one ("lands" in BARKS_FILE).
static func bark_of(model: String, land: String = "") -> String:
	var own: Dictionary = (_bark_facts()["lands"] as Dictionary).get(land, {})
	return String(own.get(model, (_bark_facts()["models"] as Dictionary).get(model, "")))


static func _bark_facts() -> Dictionary:
	if _barks.is_empty():
		_barks = JSON.parse_string(FileAccess.get_file_as_string(BARKS_FILE))
	return _barks


## Shared material of a bark of BARKS_FILE. Moss, lichen and light come from its "look".
static func bark_material(bark: String) -> ShaderMaterial:
	var key := "coat|%s" % bark
	if _materials.has(key):
		return _materials[key]
	var paint := ShaderMaterial.new()
	paint.shader = BARK_SHADER
	var base := "%stextures/bark/tree_bark_%s" % [DIR, bark]
	paint.set_shader_parameter("bark_tex", load(base + "_albedo.webp"))
	paint.set_shader_parameter("bark_normal", load(base + "_normal.webp"))
	paint.set_shader_parameter("moss_tex", load(DIR + "textures/bark/bark_moss.webp"))
	var foot := String((_bark_facts()["feet"] as Dictionary).get(bark, ""))
	if not foot.is_empty():
		var old := "%stextures/bark/tree_bark_%s" % [DIR, foot]
		paint.set_shader_parameter("foot_tex", load(old + "_albedo.webp"))
		paint.set_shader_parameter("foot_normal", load(old + "_normal.webp"))
	var look: Dictionary = (_bark_facts()["looks"] as Dictionary).get(bark, {})
	for value: String in look:
		var given: Variant = look[value]
		if given is String:
			given = Color(String(given))
		elif given is Array:
			given = Vector3(given[0], given[1], given[2])
		paint.set_shader_parameter(value, given)
	_materials[key] = paint
	return paint


## The leaves of one model under the light that travels inside its crown; null without a field.
## A material per model costs no draw call: two models never share one.
static func _crown_material(model: String, atlas: String) -> ShaderMaterial:
	var key := "crown|%s|%s" % [model, atlas]
	if not _materials.has(key):
		var field := CrownField.of(model)
		var paint: ShaderMaterial = null
		if field != null and field.paints.has(atlas):
			paint = material("leaves", atlas).duplicate() as ShaderMaterial
			field.dress(paint, atlas)
		_materials[key] = paint
	return _materials[key]


static func _set_look(paint: ShaderMaterial, look: Dictionary) -> void:
	for value: String in look:
		paint.set_shader_parameter(value, look[value])


## A tree ready to be added to the scene. `spec`: model (name, or a list of variants picked by
## `variant`), atlas, leaf_tint (colour, optional) or leaf_tints (a palette,
## one colour per tree), leaf_gain (optional, over 1 where a tint must add what a green leaf
## does not have, as blue), scale (optional), visible_to (m), lod_ends
## (optional, m: a giant keeps its finest level for longer), lod_bias (optional, under 1 for the
## trees at the back of a wood: the same mesh, with no memory of its own, thins out sooner).
static func build(spec: Dictionary, at: Transform3D, variant: int = 0) -> MeshInstance3D:
	var tree := MeshInstance3D.new()
	tree.transform = at.scaled_local(Vector3.ONE * float(spec.get("scale", 1.0)))
	var models: Array = spec["model"] if spec["model"] is Array else [spec["model"]]
	var model := String(models[variant % models.size()])
	var ends: Array = spec.get("lod_ends", LOD_ENDS)
	# From afar the leaves thin out as in the far blocks of LandDressing.
	var far := [float(ends[-1]) * LandDressing.THIN_FROM] if ends.size() == LEVELS - 1 else []
	tree.mesh = mesh(model, String(spec["atlas"]), Array(ends) + far, 0, Use.ALONE)
	if tree.mesh == null:
		push_warning("TreeLibrary: %s is not complete" % model)
	tree.visibility_range_end = float(spec.get("visible_to", 900.0))
	tree.lod_bias = float(spec.get("lod_bias", 1.0))
	tree.set_instance_shader_parameter("leaf_tint", _tint_of(spec, variant))
	tree.set_instance_shader_parameter("plant_size", tree.scale.y)
	# `shadow_level`: level of detail the shadow starts from; `shadow`: false for the trees at the
	# back of a wood, that stand in the shade of the others.
	var level := int(spec.get("shadow_level", 1))
	# From the last level on, the shadow shares the thin mesh of the dressing (LandDressing).
	var shade := ends.slice(level) if level < LEVELS - 1 else [LandDressing.THIN_SHADOW]
	if spec.get("shadow", true):
		_add_shadow(tree, mesh(model, String(spec["atlas"]), shade, level, Use.SHADOW))
	else:
		tree.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return tree


## The shadow of a tree comes from its second level of detail: a giant would draw all its leaves
## again in every cascade of the sun.
static func _add_shadow(tree: MeshInstance3D, light: Mesh) -> void:
	if light == null:
		return
	var caster := MeshInstance3D.new()
	caster.name = "Shadow"
	caster.mesh = light
	caster.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	caster.visibility_range_end = tree.visibility_range_end
	caster.set_instance_shader_parameter("plant_size", tree.scale.y)
	tree.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	tree.add_child(caster)


## Colour of one tree: the tint of the kind with a small change of its own.
static func _tint_of(spec: Dictionary, variant: int) -> Color:
	var tints: Array = spec.get("leaf_tints", [spec.get("leaf_tint", "#FFFFFF")])
	var tint := Color(String(tints[hash(variant * 7 + 3) % tints.size()]))
	var shift := float(hash(variant) % 100) / 100.0 - 0.5
	var toned := Color(tint.r * (1.0 + shift * 0.16), tint.g * (1.0 + shift * 0.05), tint.b)
	return toned * float(spec.get("leaf_gain", 1.0))
