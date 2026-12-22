## One weapon part Wren owns. Grade and history live here, never in the shared
## WeaponPart resource, so upgrading one part leaves its twins alone.
class_name PartInstance
extends RefCounted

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
	part.uid = int(data.get("uid", 0))
	part.part_id = StringName(data.get("part_id", ""))
	part.grade = int(data.get("grade", 1))
	part.wear_in = int(data.get("wear_in", 0))
	for entry: String in data.get("traits", []):
		part.traits.append(StringName(entry))
	part.note = data.get("note", "")
	return part
