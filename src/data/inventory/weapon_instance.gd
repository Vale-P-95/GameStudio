## A weapon built at the bench. It holds the owned parts it was made from, so
## taking it apart (even after a load) returns exactly those.
class_name WeaponInstance
extends RefCounted

const SaveRead := preload("res://src/core/save/save_read.gd")

var uid: int
var custom_name := ""
var family_id: StringName
var head: PartInstance
var haft: PartInstance
var binding: PartInstance
var graft_ids: Array[StringName] = []


func to_dict() -> Dictionary:
	return {
		"uid": uid,
		"custom_name": custom_name,
		"family_id": String(family_id),
		"head": head.to_dict(),
		"haft": haft.to_dict(),
		"binding": binding.to_dict(),
		"grafts": graft_ids.map(func(g: StringName) -> String: return String(g)),
	}


static func from_dict(data: Dictionary) -> WeaponInstance:
	var weapon := WeaponInstance.new()
	weapon.uid = SaveRead.as_int(data.get("uid"))
	weapon.custom_name = SaveRead.as_text(data.get("custom_name"))
	weapon.family_id = StringName(SaveRead.as_text(data.get("family_id")))
	weapon.head = PartInstance.from_dict(SaveRead.as_dict(data.get("head")))
	weapon.haft = PartInstance.from_dict(SaveRead.as_dict(data.get("haft")))
	weapon.binding = PartInstance.from_dict(SaveRead.as_dict(data.get("binding")))
	for entry in SaveRead.as_texts(data.get("grafts")):
		weapon.graft_ids.append(StringName(entry))
	return weapon
