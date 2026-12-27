## One collectible in the world (D-057): a thing to pick up, an inscription to
## read or a view to sketch. Unlike a gathering point it never grows back.
## A row with "container" is kept in one (ContainerModel.place): it opens and stays there, open.
class_name CollectibleSpot
extends Area3D

const REACH := 2.0
const SMALL_SCALE := 1.4
## Models already at their true size.
const STANDING: Array[String] = ["post", "slab", "charcoal", "cairn", "seven", "notice", "seat"]
const MODELS := "res://assets/art/3d/props/collectibles/coll_%s.glb"
const OUTLINE := "res://assets/art/shaders/ink_outline.gdshader"
const OUTLINE_WIDTH := 0.003
const OUTLINE_GAIN := 0.0006
## What the interact key does with each family.
const PROMPTS := {&"tale": "UI.HUD.READ_TALE", &"sketch": "UI.HUD.DRAW_SKETCH"}
## And with each kind of container.
const OPENINGS := {"casket": "UI.HUD.OPEN_CASKET", "page_case": "UI.HUD.BREAK_SEAL"}

var id: StringName
var family: StringName
## Gold motes rising over what is still to be found: seen above the grass,
## without a mark on any map.
var _motes: CPUParticles3D
var _box: ContainerModel
var _kind := ""


static func create(row: Dictionary, player_layer: int) -> CollectibleSpot:
	var spot := CollectibleSpot.new()
	spot.id = StringName(row["id"])
	spot.family = StringName(row["family"])
	spot.name = String(spot.id)
	spot.add_to_group(&"machine_hint")
	spot.collision_layer = 0
	spot.collision_mask = player_layer
	var shape := SphereShape3D.new()
	shape.radius = REACH
	var collider := CollisionShape3D.new()
	collider.shape = shape
	collider.position.y = 0.8
	spot.add_child(collider)
	if row.has("container"):
		spot.rotation_degrees.y = float(row.get("yaw", 0.0))
		spot._box = ContainerModel.place(row, spot)
		spot._kind = ContainerModel.kind_of(row["container"])
	else:
		spot._build_look(String(row["model"]))
	spot._motes = make_motes()
	if spot._box != null:
		fit_motes(spot._motes, spot._box)
	spot.add_child(spot._motes)
	return spot


func prompt_key() -> String:
	return PROMPTS.get(family, OPENINGS.get(_kind, "UI.HUD.TAKE_KEEPSAKE"))


## Seconds before what is inside shows, once opened.
func reveal_time() -> float:
	return _box.open_time() * WeaponSpot.SEEN_AT if _box != null else 0.0


## Once the words are said the pages are in Wren's bag.
func clear_out() -> void:
	if _box != null:
		_box.empty()


## Things picked up leave the world; inscriptions, views and containers stay where they are.
func on_found(at_once := false) -> void:
	set_deferred("monitoring", false)
	_motes.visible = false
	if _box != null:
		_box.open(at_once or not is_inside_tree())
	elif not PROMPTS.has(family):
		visible = false


static func make_motes() -> CPUParticles3D:
	var glow := Gradient.new()
	glow.set_color(0, Color(1.0, 0.86, 0.45, 1.0))
	glow.set_color(1, Color(1.0, 0.7, 0.2, 0.0))
	var dot := GradientTexture2D.new()
	dot.gradient = glow
	dot.fill = GradientTexture2D.FILL_RADIAL
	dot.fill_from = Vector2(0.5, 0.5)
	dot.fill_to = Vector2(0.5, 0.0)
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	paint.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	paint.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	paint.vertex_color_use_as_albedo = true
	paint.albedo_texture = dot
	var quad := QuadMesh.new()
	quad.size = Vector2(0.06, 0.06)
	quad.material = paint
	var fade := Gradient.new()
	fade.set_color(0, Color(1, 1, 1, 0))
	fade.set_color(1, Color(1, 1, 1, 0))
	fade.add_point(0.3, Color.WHITE)
	var motes := CPUParticles3D.new()
	motes.name = "Motes"
	motes.mesh = quad
	motes.amount = 12
	motes.lifetime = 3.2
	motes.preprocess = 3.2
	motes.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	motes.emission_sphere_radius = 0.22
	motes.direction = Vector3.UP
	motes.spread = 12.0
	motes.gravity = Vector3.ZERO
	motes.initial_velocity_min = 0.18
	motes.initial_velocity_max = 0.34
	motes.scale_amount_min = 0.5
	motes.scale_amount_max = 1.2
	motes.color_ramp = fade
	motes.position.y = 0.3
	motes.visibility_range_end = 40.0
	motes.visibility_range_end_margin = 6.0
	motes.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	motes.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return motes


## Makes the motes rise from the lid of `box`, as wide as it is.
static func fit_motes(motes: CPUParticles3D, box: ContainerModel) -> void:
	var around := box.lid_box()
	if not around.has_volume():
		return
	var look := ContainerLook.part("motes")
	motes.amount = int(look["amount"])
	(motes.mesh as QuadMesh).size = Vector2.ONE * float(look["size"])
	motes.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	motes.emission_box_extents = Vector3(around.size.x * 0.5, 0.03, around.size.z * 0.5)
	motes.position = around.get_center()
	motes.visibility_range_end = float(look["seen_to"])


func _build_look(model_id: String) -> void:
	var path := MODELS % model_id
	if not ResourceLoader.exists(path):
		push_warning("Collectible: no model at %s" % path)
		return
	var model := (load(path) as PackedScene).instantiate() as Node3D
	add_child(model)
	# Hand-sized things are drawn a little larger than life, to be read from a few steps.
	if model_id not in STANDING:
		model.scale = Vector3.ONE * SMALL_SCALE
	var ink := ShaderMaterial.new()
	ink.shader = load(OUTLINE)
	ink.set_shader_parameter("width", OUTLINE_WIDTH)
	ink.set_shader_parameter("distance_gain", OUTLINE_GAIN)
	for node in model.find_children("*", "MeshInstance3D", true, false):
		var mesh := (node as MeshInstance3D).mesh
		for surface in mesh.get_surface_count():
			var paint := mesh.surface_get_material(surface) as BaseMaterial3D
			if paint != null:
				paint.vertex_color_use_as_albedo = true
		var hull := MeshInstance3D.new()
		hull.mesh = mesh
		hull.material_override = ink
		hull.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.add_child(hull)
