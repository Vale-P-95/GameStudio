## The refuge workbench: builds weapons from owned parts and takes them apart.
##
## Building is atomic: everything is checked first, then the parts are
## consumed and the weapon created in one step. Taking apart returns every
## part, so experimenting costs nothing (design section 3).
class_name WeaponBench
extends RefCounted

## What Wren owns. Built weapons are recorded here, so they survive a save.
var stores: Stores
## Why the last build failed, for the UI.
var last_error := ""

var _built: Dictionary[Weapon, WeaponInstance] = {}


func _init(owned: Stores = null) -> void:
	stores = owned if owned != null else Stores.new()


## Adds `count` of a part or graft to the stores.
func add(component: Resource, count: int = 1) -> void:
	if component is Graft:
		stores.add_graft((component as Graft).id, count)
		return
	var part := component as WeaponPart
	for i in count:
		stores.add_part(part.id, part.grade)


## Loose parts or grafts of `id`.
func count_of(id: StringName) -> int:
	return stores.part_count(id) + stores.grafts.get(id, 0)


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
	var instance := WeaponInstance.new()
	instance.uid = stores.next_uid()
	instance.custom_name = weapon_name
	instance.family_id = family.id
	instance.head = stores.take_part(head.id)
	instance.haft = stores.take_part(haft.id)
	instance.binding = stores.take_part(binding.id)
	for graft in weapon.grafts:
		instance.graft_ids.append(graft.id)
		stores.add_graft(graft.id, -1)
	stores.weapons.append(instance)
	_built[weapon] = instance
	last_error = ""
	return weapon


## Returns every part and graft of `weapon` to the stores. A weapon built
## here gives back the same part instances; a found one gives new ones.
func disassemble(weapon: Weapon) -> void:
	var instance: WeaponInstance = _built.get(weapon)
	if instance == null:
		for component in weapon.components():
			if component != null:
				add(component)
		return
	_built.erase(weapon)
	stores.weapons.erase(instance)
	for part: PartInstance in [instance.head, instance.haft, instance.binding]:
		stores.put_part(part)
	for id in instance.graft_ids:
		stores.add_graft(id)


## The Weapon of a saved instance, from resources looked up by id.
## Returns null if one of them is missing.
func restore(instance: WeaponInstance, families: Dictionary, components: Dictionary) -> Weapon:
	var weapon := Weapon.new()
	weapon.display_name = instance.custom_name
	weapon.family = families.get(instance.family_id)
	weapon.head = components.get(instance.head.part_id)
	weapon.haft = components.get(instance.haft.part_id)
	weapon.binding = components.get(instance.binding.part_id)
	var grafts: Array[Graft] = []
	for id in instance.graft_ids:
		var graft: Graft = components.get(id)
		if graft == null:
			return null
		grafts.append(graft)
	weapon.grafts = grafts
	if not weapon.validate().is_empty():
		return null
	_built[weapon] = instance
	return weapon
