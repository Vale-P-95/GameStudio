## One weapon part Wren owns. Grade and history live here, never in the shared
## WeaponPart resource, so upgrading one part leaves its twins alone.
class_name PartInstance
extends RefCounted

const SaveRead := preload("res://src/core/save/save_read.gd")

var uid: int
var part_id: StringName
var grade: int = 1
## Hunts won with this part (I-58).
var wear_in: int = 0
var traits: Array[StringName] = []
var note := ""


func to_dict() -> Dictionary:
	return {
		"uid": uid,
		"part_id": String(part_id),
		"grade": grade,
		"wear_in": wear_in,
		"traits": traits.map(func(t: StringName) -> String: return String(t)),
		"note": note,
	}


static func from_dict(data: Dictionary) -> PartInstance:
	var part := PartInstance.new()
	part.uid = SaveRead.as_int(data.get("uid"))
	part.part_id = StringName(SaveRead.as_text(data.get("part_id")))
	part.grade = SaveRead.as_int(data.get("grade"), 1)
	part.wear_in = SaveRead.as_int(data.get("wear_in"))
	for entry in SaveRead.as_texts(data.get("traits")):
		part.traits.append(StringName(entry))
	part.note = SaveRead.as_text(data.get("note"))
	return part
