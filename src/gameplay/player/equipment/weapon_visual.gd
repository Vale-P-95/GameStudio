## Builds the model of a Weapon from the models of its parts, or shows its
## whole-weapon hero model when it has one.
##
## The Haft is placed with its grip at the origin; the Head goes on the Haft's
## HeadSocket marker and the Binding on its BindingSocket marker. A part
## without a model is skipped, so the result can be partial or empty.
class_name WeaponVisual
extends RefCounted

const HEAD_SOCKET := &"HeadSocket"
const BINDING_SOCKET := &"BindingSocket"
## Grafts go on GraftSocket1..3, in the order of Weapon.grafts.
const GRAFT_SOCKET_PREFIX := "GraftSocket"
## Lashing of a graft: a circle around the haft, modelled for this radius.
const GRAFT_TIE := &"Tie"
const GRAFT_TIE_RADIUS := 0.02
## Group of every node built here, so callers can find and clear them.
const GROUP := &"weapon_visual"
## Hero models grow along +Y (scripts/prepare_hero_weapon.py); weapons point
## their head along -Z, like the parts.
const HERO_BASIS := Basis(Vector3.RIGHT, -PI / 2.0)
## Gives the painted hero models bare metal with scratches (weapon_hero.gdshader).
const HERO_SHADER := preload("res://assets/art/shaders/weapon_hero.gdshader")
const HERO_STEEL := preload("res://assets/art/3d/weapons/surfaces/srf_steel_detail.webp")

## Imported material -> its hero version, so weapons built twice share it.
static var _hero_materials: Dictionary[StandardMaterial3D, ShaderMaterial] = {}


## Returns a new Node3D named after the weapon. Empty if no part has a model.
## `in_hand` shows the model that moves on its own while in use (a flail whose
## chain swings), when the weapon has one; `second` the other half of a pair of twin tools.
static func build(weapon: Weapon, in_hand := false, second := false) -> Node3D:
	var root := Node3D.new()
	root.name = "Weapon_%s" % weapon.display_name.validate_node_name().replace(" ", "_")
	root.add_to_group(GROUP)
	if weapon.shows_hero():
		var swings := in_hand and weapon.hand_scene != null
		var scene := weapon.hand_scene if swings else weapon.hero_scene
		if second and weapon.off_hand_scene != null:
			scene = weapon.off_hand_scene
		var hero := scene.instantiate() as Node3D
		hero.name = "Hero"
		var roll := Basis(Vector3.UP, deg_to_rad(weapon.hero_roll_degrees))
		hero.transform.basis = HERO_BASIS * roll * hero.transform.basis
		root.add_child(hero)
		_dress_hero(hero)
		return root
	if weapon.haft == null or weapon.haft.visual == null:
		return root
	var haft := weapon.haft.visual.instantiate() as Node3D
	haft.name = "Haft"
	root.add_child(haft)
	_attach(root, haft, HEAD_SOCKET, weapon.head, "Head")
	_attach(root, haft, BINDING_SOCKET, weapon.binding, "Binding")
	for i in mini(weapon.grafts.size(), Weapon.MAX_GRAFTS):
		var graft := weapon.grafts[i]
		if graft != null:
			_place(
				root,
				haft,
				StringName("%s%d" % [GRAFT_SOCKET_PREFIX, i + 1]),
				graft.visual,
				"Graft%d" % (i + 1)
			)
	return root


## Buckles the weapon's strap on its carried model `root`, already turned to lie on the back.
static func add_holder(root: Node3D, weapon: Weapon) -> void:
	if weapon.stow_holder == null or not weapon.shows_hero():
		return
	var holder := weapon.stow_holder.instantiate() as Node3D
	holder.name = "Holder"
	var upright := root.transform.basis.inverse()
	var wide := weapon.stow_holder_fit.y
	holder.transform = Transform3D(
		upright * HERO_BASIS * Basis.from_scale(Vector3(wide, 1.0, wide)),
		upright * Vector3.FORWARD * weapon.stow_holder_fit.x
	)
	root.add_child(holder)
	_dress_hero(holder)


## True when the haft, head and binding all have a model.
static func is_complete(weapon: Weapon) -> bool:
	for part: WeaponPart in [weapon.head, weapon.haft, weapon.binding]:
		if part == null or part.visual == null:
			return false
	return true


static func _dress_hero(hero: Node3D) -> void:
	for node in hero.find_children("*", "MeshInstance3D", true, false):
		var piece := node as MeshInstance3D
		if piece.mesh == null:
			continue
		for i in piece.mesh.get_surface_count():
			var painted := piece.get_active_material(i) as StandardMaterial3D
			if painted != null and painted.albedo_texture != null:
				piece.set_surface_override_material(i, _hero_material(painted))


static func _hero_material(painted: StandardMaterial3D) -> ShaderMaterial:
	if _hero_materials.has(painted):
		return _hero_materials[painted]
	var made := ShaderMaterial.new()
	made.shader = HERO_SHADER
	made.set_shader_parameter(&"albedo_map", painted.albedo_texture)
	made.set_shader_parameter(&"normal_map", painted.normal_texture)
	made.set_shader_parameter(&"orm_map", painted.roughness_texture)
	made.set_shader_parameter(&"colour", painted.albedo_color)
	made.set_shader_parameter(&"normal_depth", painted.normal_scale)
	made.set_shader_parameter(&"steel_detail", HERO_STEEL)
	_hero_materials[painted] = made
	return made


static func _attach(
	root: Node3D, haft: Node3D, socket_name: StringName, part: WeaponPart, label: String
) -> void:
	if part != null:
		_place(root, haft, socket_name, part.visual, label)


static func _place(
	root: Node3D, haft: Node3D, socket_name: StringName, scene: PackedScene, label: String
) -> void:
	if scene == null:
		return
	var socket := haft.find_child(String(socket_name), true, false) as Node3D
	var node := scene.instantiate() as Node3D
	node.name = label
	root.add_child(node)
	if socket != null:
		node.transform = _relative_to(root, socket)
		_fit_tie(node, socket)


## Scales a graft's lashing to the haft: the socket's distance from the haft's
## axis (Z) is the haft's radius there.
static func _fit_tie(node: Node3D, socket: Node3D) -> void:
	var tie := node.find_child(String(GRAFT_TIE), true, false) as Node3D
	if tie != null:
		var around := Vector2(socket.position.x, socket.position.y).length() / GRAFT_TIE_RADIUS
		tie.scale = Vector3(around, around, 1.0)


## Transform of `node` in `root`'s space, without needing the tree.
static func _relative_to(root: Node3D, node: Node3D) -> Transform3D:
	var xf := Transform3D.IDENTITY
	var current: Node = node
	while current != null and current != root:
		if current is Node3D:
			xf = (current as Node3D).transform * xf
		current = current.get_parent()
	return xf


## Lays gold over every mesh under `root`, stronger with `strength` (0 to 1);
## 0 takes it off (the charge levels of a heavy, mossa 14).
static func tint(root: Node, strength: float) -> void:
	var overlay: StandardMaterial3D = null
	if strength > 0.0:
		overlay = StandardMaterial3D.new()
		overlay.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		overlay.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		overlay.albedo_color = Color(0.95, 0.72, 0.25, 0.25 + 0.5 * strength)
	for node in root.find_children("*", "MeshInstance3D", true, false):
		(node as MeshInstance3D).material_overlay = overlay
