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
## Group of every node built here, so callers can find and clear them.
const GROUP := &"weapon_visual"
## Hero models grow along +Y (scripts/prepare_hero_weapon.py); weapons point
## their head along -Z, like the parts.
const HERO_BASIS := Basis(Vector3.RIGHT, -PI / 2.0)


## Returns a new Node3D named after the weapon. Empty if no part has a model.
static func build(weapon: Weapon) -> Node3D:
	var root := Node3D.new()
	root.name = "Weapon_%s" % weapon.display_name.validate_node_name().replace(" ", "_")
	root.add_to_group(GROUP)
	if weapon.shows_hero():
		var hero := weapon.hero_scene.instantiate() as Node3D
		hero.name = "Hero"
		var roll := Basis(Vector3.UP, deg_to_rad(weapon.hero_roll_degrees))
		hero.transform.basis = HERO_BASIS * roll * hero.transform.basis
		root.add_child(hero)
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


## True when the haft, head and binding all have a model.
static func is_complete(weapon: Weapon) -> bool:
	for part: WeaponPart in [weapon.head, weapon.haft, weapon.binding]:
		if part == null or part.visual == null:
			return false
	return true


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
