## The refuge workbench: builds weapons from owned parts and takes them apart.
##
## Building is atomic: everything is checked first, then the parts are
## consumed and the weapon created in one step. Taking apart returns every
## part, so experimenting costs nothing (design section 3).
class_name WeaponBench
extends RefCounted

## Owned parts and grafts by id, with counts.
var inventory: Dictionary[StringName, int] = {}
## Why the last build failed, for the UI.
var last_error := ""


## Adds `count` of a part or graft to the inventory.
func add(component: Resource, count: int = 1) -> void:
	var id: StringName = component.get("id")
	inventory[id] = inventory.get(id, 0) + count


func count_of(id: StringName) -> int:
	return inventory.get(id, 0)


## Builds a weapon, or returns null and sets `last_error`.
func build(
	weapon_name: String,
	family: WeaponFamily,
	head: WeaponPart,
	haft: WeaponPart,
	binding: WeaponPart,
	grafts: Array[Graft] = [],
) -> Weapon:
	var weapon := Weapon.new()
	weapon.display_name = weapon_name
	weapon.family = family
	weapon.head = head
	weapon.haft = haft
	weapon.binding = binding
	weapon.grafts = grafts.duplicate()
	var errors := weapon.validate()
	if not errors.is_empty():
		last_error = ", ".join(errors)
		return null
	var needed: Dictionary[StringName, int] = {}
	for component in weapon.components():
		var id: StringName = component.get("id")
		needed[id] = needed.get(id, 0) + 1
	for id in needed:
		if count_of(id) < needed[id]:
			last_error = "not enough %s" % id
			return null
	for id in needed:
		inventory[id] -= needed[id]
	last_error = ""
	return weapon


## Returns every part and graft of `weapon` to the inventory.
func disassemble(weapon: Weapon) -> void:
	for component in weapon.components():
		if component != null:
			add(component)
