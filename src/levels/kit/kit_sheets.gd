## The cloth, hide and paper of the building kit while LightInCloth is on. A piece with sheets has
## a companion model, `<ROOT><piece>/<piece>.glb` with the same levels as the original: same look,
## but the sheets are a surface of their own (SHEET_MATERIAL) that the light can cross. The other
## surfaces keep the names of the original and take its materials.
##
## `<piece>.json` beside it: {"look": a key of looks.json, "paint": the material of today that the
## sheet is painted with (the atlas when missing), "shader": {values that differ from the look},
## "lamp": [x, y, z, radius of the room] in metres of the model when a flame can burn inside,
## "lamp_seen": mean colour of the sheet around it, "ribs": {"every", "first", "radius", "sink",
## "stops"} for the rings of a paper lantern}.
##
## A lamp burns inside a copy only where the land puts one there: [method nest], from VillageLights.
class_name KitSheets
extends RefCounted

const ROOT := "res://assets/art/3d/environments/sheets/"
const LOOKS := ROOT + "looks.json"
const SHEET_MATERIAL := "M_SHEET"
const SHADER := "res://assets/art/shaders/kit_sheet.gdshader"
const WASHING_SHADER := "res://assets/art/shaders/storybook_linen_lit.gdshader"
## Surfaces with this first word are matters of the machines (sails), not of the atlas.
const MATTER_PREFIX := "m_"
## By path: every kit piece would otherwise bring the machines with it.
const MACHINE := "res://src/levels/machines/machine.gd"
## Values that a sheet shares with the wood around it, under the same names (KitSurface).
const SHARED_VALUES: Array[StringName] = [&"albedo_atlas", &"grime", &"frost"]
## Lamp of a piece (mesh space, w = radius) and the light it lets out, kept on its meshes.
const LAMP := &"sheet_lamp"
const FILTER := &"sheet_filter"
## Places of the copies, kept on their MultiMesh.
const SPOTS := &"sheet_spots"
const SPOTS_FROM := &"sheet_spots_from"
## A lamp this close (m) to where a flame would burn goes in, in a small lantern too.
const NEAR_LAMP := 0.5
## Two levels of one piece ask for the same lamp: it is there already (m).
const SAME_SPOT := 0.02
## Limits of the painted colour and most of a slanted beam, as in kit_sheet_light.gdshaderinc.
const PAINT_LOW := 0.005
const PAINT_HIGH := 0.95
const MOST := 1.25
const LUMA := Vector3(0.2126, 0.7152, 0.0722)

static var _looks: Dictionary = {}
static var _specs: Dictionary[String, Dictionary] = {}
static var _made: Dictionary[Array, ShaderMaterial] = {}
static var _washing: ShaderMaterial


## The model of `piece` that light can cross, dressed like `today`, or `today` itself when there is
## no companion at that level of detail (`suffix` = "", "_LOD1", ...). `land` picks the atlas as in
## KitSurface; `inked` adds the sepia outline of the closest level.
static func companion(
	today: Mesh, piece: String, suffix: String, land: String, inked: bool
) -> Mesh:
	var found := LandDressing.mesh_from_scene("%s%s/%s%s.glb" % [ROOT, piece, piece, suffix])
	if today == null or found == null:
		return today
	dress(found, today, spec(piece), land, inked)
	return found


## Gives the surfaces of `target` the materials of `today` with the same name, and its sheets a
## material made after `about` (the content of a <piece>.json).
static func dress(target: Mesh, today: Mesh, about: Dictionary, land: String, inked: bool) -> void:
	var paints: Dictionary[String, Material] = {}
	for i in today.get_surface_count():
		var paint := today.surface_get_material(i)
		if paint != null:
			paints[paint.resource_name] = paint
	var source := _source_of(paints, String(about.get("paint", KitLibrary.SOLID_MATERIAL)))
	for i in target.get_surface_count():
		var given := target.surface_get_material(i)
		var label := given.resource_name if given != null else ""
		if label == SHEET_MATERIAL:
			target.surface_set_material(i, _sheet(source, about, land, inked))
		elif paints.has(label):
			target.surface_set_material(i, paints[label])
		else:
			push_warning("KitSheets: today's model has no material %s" % label)
	if about.has("lamp"):
		var at: Array = about["lamp"]
		target.set_meta(LAMP, Vector4(at[0], at[1], at[2], at[3]))
		target.set_meta(FILTER, light_let_out(values_of(about), _lamp_seen(about)))


## What <piece>.json says; empty when there is none.
static func spec(piece: String) -> Dictionary:
	if not _specs.has(piece):
		_specs[piece] = _read("%s%s/%s.json" % [ROOT, piece, piece])
	return _specs[piece]


## Shader values of a piece: those of its look, then its own.
static func values_of(about: Dictionary) -> Dictionary:
	var values := look(String(about.get("look", "canvas"))).duplicate()
	values.erase("lamp_seen")
	values.merge(about.get("shader", {}), true)
	var ribs: Dictionary = about.get("ribs", {})
	for key: String in ribs:
		values["rib_%s" % key] = ribs[key]
	return values


static func look(name: String) -> Dictionary:
	if _looks.is_empty():
		_looks = _read(LOOKS)
	if not _looks.has(name):
		push_warning("KitSheets: unknown look %s" % name)
	return _looks.get(name, {})


## The material of all the washing on the lines (KitCloth).
static func washing() -> ShaderMaterial:
	if _washing == null:
		_washing = ShaderMaterial.new()
		_washing.resource_name = KitCloth.CLOTH_MATERIAL
		_washing.shader = load(WASHING_SHADER)
		_washing.set_shader_parameter("mineral_grain", load(KitSurface.MINERAL % "albedo"))
		_set_values(_washing, look("washing"))
	return _washing


## Makes room for one number per copy in a MultiMesh of a piece that can hold a lamp. Copies share
## the uniforms of their node, so the number says which of them have it lit. To be called before
## the copies are counted; any other piece is left as it is. `spots` are the places the copies are
## given, now or later, less `origin`: a MultiMesh that moves by physics steps cannot be read.
static func prepare(copies: MultiMesh, spots: Array[Transform3D], origin := Vector3.ZERO) -> void:
	if copies.mesh != null and copies.mesh.has_meta(LAMP):
		copies.use_custom_data = true
		copies.set_meta(SPOTS, spots)
		copies.set_meta(SPOTS_FROM, origin)


## Puts the `lamps` of a land inside the pieces under `host` that they were meant for: the light
## moves where the flame of that copy burns, every level of detail of the copy knows it, and what
## leaves the sheet takes its colour. The place around stays as bright as the layout asks. Returns
## the numbers of the lamps that went in: their light_energy is new, and nobody need paint a flame
## for them. The lamps are children of a node that stands at the origin of `host`.
static func nest(host: Node3D, lamps: Array[OmniLight3D]) -> Array[int]:
	var nested: Array[int] = []
	for node: GeometryInstance3D in host.find_children("*", "GeometryInstance3D", true, false):
		if node is MultiMeshInstance3D:
			_nest_copies(host, node, lamps, nested)
		elif node is MeshInstance3D and _holds_lamp((node as MeshInstance3D).mesh):
			var mesh := (node as MeshInstance3D).mesh
			var which := _move_in(_to(host, node), mesh, lamps, nested)
			if which >= 0:
				node.set_instance_shader_parameter(&"lamp_inside", mesh.get_meta(LAMP))
	return nested


## Share of the light that crosses `layers` sheets of the linear colour `seen`: sheet_cross() of
## kit_sheet_light.gdshaderinc.
static func crossing(seen: Vector3, thickness: float, loose: float, layers := 1.0) -> Vector3:
	var paint := seen.clampf(PAINT_LOW, PAINT_HIGH)
	var strongest := paint[paint.max_axis_index()]
	var through := Vector3.ZERO
	var room := 1.0
	for i in 3:
		var r := paint[i]
		var x := 0.5 * (1.0 / r - r) * thickness
		var thin := 2.2 / ((x * x + 2.2) * thickness * thickness)
		var a := maxf(0.5 * (1.0 / r + r - r * thin), 1.0005)
		var b := sqrt(a * a - 1.0)
		var pile := (a - b) * (a - b)
		var left := exp(-b * thickness * layers)
		var share := (1.0 - pile) * left / (1.0 - pile * left * left)
		share += (1.0 - share) * sqrt(r / strongest) * loose * exp(1.0 - layers)
		through[i] = share
		room = minf(room, (1.0 - r) / (MOST * share))
	return through * room


## Linear colour of the light of a lamp that comes out of the sheet around it, counting what the
## walls send to each other, at the same brightness as the naked lamp: T / (1 - closed R).
static func light_let_out(values: Dictionary, seen: Color) -> Vector3:
	var linear := seen.srgb_to_linear()
	var paint := Vector3(linear.r, linear.g, linear.b)
	var out := crossing(
		paint, float(values.get("layer_thickness", 1.6)), float(values.get("loose_light", 0.05))
	)
	out /= Vector3.ONE - paint * float(values.get("room_closed", 0.6))
	return out / out.dot(LUMA)


## What the sheet is painted with today: the atlas, a matter of the machines or a material of its
## own; null when today's model has nothing of that name.
static func _source_of(paints: Dictionary[String, Material], label: String) -> BaseMaterial3D:
	var paint: Material = paints.get(label)
	if paint == null:
		return null
	if label.begins_with(MATTER_PREFIX):
		return load(MACHINE).matter(label.trim_prefix(MATTER_PREFIX))
	# The model was already dressed: its shader remembers where it comes from.
	if paint.has_meta("kit_key"):
		return (paint.get_meta("kit_key") as Array)[0]
	return paint as BaseMaterial3D


## One material for every atlas, look and ink. It follows the place (atlas, weather) as the wood
## does, because KitSurface keeps it among its copies.
static func _sheet(
	source: BaseMaterial3D, about: Dictionary, land: String, inked: bool
) -> ShaderMaterial:
	var values := values_of(about)
	var seen := _lamp_seen(about)
	var key := [source, land, inked, values, seen]
	if _made.has(key):
		return _made[key]
	var made := ShaderMaterial.new()
	made.resource_name = SHEET_MATERIAL
	made.shader = load(SHADER)
	made.set_shader_parameter("mineral_grain", load(KitSurface.MINERAL % "albedo"))
	var ink: Material = LandDressing.ink_material() if inked else null
	if source == null:
		push_warning("KitSheets: a sheet without a paint")
	elif source.resource_name != KitLibrary.SOLID_MATERIAL:
		var gain := source.albedo_color.srgb_to_linear()
		made.set_shader_parameter("albedo_atlas", source.albedo_texture)
		if source.normal_texture != null:
			made.set_shader_parameter("normal_atlas", source.normal_texture)
			made.set_shader_parameter("relief_depth", 1.0)
		made.set_shader_parameter("paint_gain", Vector3(gain.r, gain.g, gain.b))
	if about.has("lamp"):
		made.set_shader_parameter("lamp_filter", light_let_out(values, seen))
	_set_values(made, values)
	if source != null and source.resource_name == KitLibrary.SOLID_MATERIAL:
		var wood := KitSurface.from(source, land)
		for value in SHARED_VALUES:
			made.set_shader_parameter(value, wood.get_shader_parameter(value))
		made.set_meta("kit_key", wood.get_meta("kit_key"))
		made = KitSurface.inked(made, ink) as ShaderMaterial
	else:
		made.next_pass = ink
	_made[key] = made
	return made


static func _set_values(made: ShaderMaterial, values: Dictionary) -> void:
	for value: String in values:
		var given: Variant = values[value]
		if given is Array:
			given = Vector3(given[0], given[1], given[2])
		elif given is String:
			given = Color(given)
		made.set_shader_parameter(value, given)


static func _lamp_seen(about: Dictionary) -> Color:
	var own: String = look(String(about.get("look", "canvas"))).get("lamp_seen", "#FFFFFF")
	return Color(String(about.get("lamp_seen", own)))


static func _holds_lamp(mesh: Mesh) -> bool:
	return mesh != null and mesh.has_meta(LAMP)


static func _nest_copies(
	host: Node3D, node: MultiMeshInstance3D, lamps: Array[OmniLight3D], nested: Array[int]
) -> void:
	var many := node.multimesh
	if many == null or not _holds_lamp(many.mesh) or not many.has_meta(SPOTS):
		return
	var spots: Array[Transform3D] = many.get_meta(SPOTS)
	var from := Transform3D(Basis.IDENTITY, -(many.get_meta(SPOTS_FROM) as Vector3))
	var to_host := _to(host, node) * from
	var lit := false
	for i in spots.size():
		if _move_in(to_host * spots[i], many.mesh, lamps, nested) >= 0:
			many.set_instance_custom_data(i, Color(1.0, 0.0, 0.0, 0.0))
			lit = true
	if lit:
		var flame: Vector4 = many.mesh.get_meta(LAMP)
		flame.w = -flame.w
		node.set_instance_shader_parameter(&"lamp_inside", flame)


## Puts the nearest free lamp in the copy of `mesh` at `place`; a lamp that another level of
## detail of the same copy has already called in is found where it is. Returns its number, or -1.
static func _move_in(
	place: Transform3D, mesh: Mesh, lamps: Array[OmniLight3D], nested: Array[int]
) -> int:
	var flame: Vector4 = mesh.get_meta(LAMP)
	var spot := place * Vector3(flame.x, flame.y, flame.z)
	var best := -1
	var least := maxf(flame.w * place.basis.get_scale().x, NEAR_LAMP)
	for i in lamps.size():
		var far := lamps[i].position.distance_to(spot)
		if far <= least and (far <= SAME_SPOT or not nested.has(i)):
			best = i
			least = far
	if best >= 0 and not nested.has(best):
		nested.append(best)
		lamps[best].position = spot
		_colour(lamps[best], mesh.get_meta(FILTER))
	return best


## A colour has no channel above one: what is over goes in the energy.
static func _colour(lamp: OmniLight3D, let_out: Vector3) -> void:
	var naked := lamp.light_color.srgb_to_linear()
	var out := Vector3(naked.r, naked.g, naked.b) * let_out
	var most := out[out.max_axis_index()]
	out /= most
	lamp.light_color = Color(out.x, out.y, out.z).linear_to_srgb()
	lamp.light_energy *= most


static func _to(host: Node3D, node: Node3D) -> Transform3D:
	var place := Transform3D.IDENTITY
	var step: Node = node
	while step != host and step is Node3D:
		place = (step as Node3D).transform * place
		step = step.get_parent()
	return place


static func _read(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	return parsed if parsed is Dictionary else {}
