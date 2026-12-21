## Builds the model of a Weapon from the models of its parts.
##
## The Haft is placed with its grip at the origin; the Head goes on the Haft's
## HeadSocket marker and the Binding on its BindingSocket marker. A part
## without a model is skipped, so the result can be partial or empty.
class_name WeaponVisual
extends RefCounted

const HEAD_SOCKET := &"HeadSocket"
const BINDING_SOCKET := &"BindingSocket"
## Group of every node built here, so callers can find and clear them.
const GROUP := &"weapon_visual"


## Returns a new Node3D named after the weapon. Empty if no part has a model.
static func build(weapon: Weapon) -> Node3D:
	var root := Node3D.new()
	root.name = "Weapon_%s" % weapon.display_name.validate_node_name().replace(" ", "_")
	root.add_to_group(GROUP)
	if weapon.haft == null or weapon.haft.visual == null:
		return root
	var haft := weapon.haft.visual.instantiate() as Node3D
	haft.name = "Haft"
	root.add_child(haft)
	_attach(root, haft, HEAD_SOCKET, weapon.head, "Head")
	_attach(root, haft, BINDING_SOCKET, weapon.binding, "Binding")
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
	if part == null or part.visual == null:
		return
	var socket := haft.find_child(String(socket_name), true, false) as Node3D
	var node := part.visual.instantiate() as Node3D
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
