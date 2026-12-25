## Wren's skill tree (D-057): four branches of three tiers, bought with points
## earned in the world, no levels. The nodes are data (skill_tree.json). Combat
## and the other systems ask is_unlocked(); the two active skills carried are
## in `equipped`. Saved by GameSession under "skills".
class_name SkillTree
extends RefCounted

signal changed

const SaveRead := preload("res://src/core/save/save_read.gd")
const DATA := "res://src/data/skills/skill_tree.json"

## Points ever earned.
var points: int = 0
var unlocked: Array[StringName] = []
## Active skills carried, one entry per slot (&"" when empty).
var equipped: Array[StringName] = []

var _nodes: Dictionary[StringName, Dictionary] = {}
var _tiers: Array = []
## Sources already paid out, so a fight or a page never pays twice.
var _sources: Dictionary[StringName, bool] = {}


func _init(path: String = DATA) -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	_tiers = data["tiers"]
	for node: Dictionary in data["skills"]:
		_nodes[StringName(node["id"])] = node
	equipped.resize(int(data["active_slots"]))
	equipped.fill(&"")


## Every skill id, in the order of the data.
func ids() -> Array[StringName]:
	return _nodes.keys()


## The data of skill `id` (branch, tier, flow_cost, weapon), or empty.
func info(id: StringName) -> Dictionary:
	return _nodes.get(id, {})


func is_unlocked(id: StringName) -> bool:
	return unlocked.has(id)


func is_active(id: StringName) -> bool:
	return info(id).has("flow_cost")


## Flow an active skill spends; 0 for a passive or unknown one.
func flow_cost(id: StringName) -> float:
	return float(info(id).get("flow_cost", 0.0))


## Points `id` costs.
func cost(id: StringName) -> int:
	return int(_tiers[int(_nodes[id]["tier"]) - 1]["cost"])


## Points spent in `branch`, or in the whole tree.
func spent(branch: String = "") -> int:
	var total := 0
	for id in unlocked:
		if branch == "" or _nodes[id]["branch"] == branch:
			total += cost(id)
	return total


func available() -> int:
	return points - spent()


## A creature newly written in the book is worth a point, once.
func on_creature_catalogued(creature_id: StringName) -> void:
	earn(StringName("page_%s" % creature_id))


## Adds `amount` points for `source` (a page, a warden, a task). False if that
## source has already paid.
func earn(source: StringName, amount: int = 1) -> bool:
	if _sources.has(source) or amount <= 0:
		return false
	_sources[source] = true
	points += amount
	changed.emit()
	return true


## Points that must already be spent in the branch before `id` opens.
func branch_points_needed(id: StringName) -> int:
	return int(_tiers[int(_nodes[id]["tier"]) - 1]["branch_points"])


func can_unlock(id: StringName) -> bool:
	if not _nodes.has(id) or is_unlocked(id) or available() < cost(id):
		return false
	return spent(_nodes[id]["branch"]) >= branch_points_needed(id)


func unlock(id: StringName) -> bool:
	if not can_unlock(id):
		return false
	unlocked.append(id)
	changed.emit()
	return true


## Gives every point back (free at a rest).
func refund_all() -> void:
	unlocked.clear()
	equipped.fill(&"")
	changed.emit()


## Carries the active skill `id` in `slot` (&"" empties it). A skill already in
## another slot moves.
func equip(slot: int, id: StringName) -> bool:
	if slot < 0 or slot >= equipped.size():
		return false
	if id != &"" and not (is_active(id) and is_unlocked(id)):
		return false
	var other := equipped.find(id)
	if id != &"" and other != -1:
		equipped[other] = &""
	equipped[slot] = id
	changed.emit()
	return true


func save_state() -> Dictionary:
	return {
		"points": points,
		"sources": _sources.keys().map(func(s: StringName) -> String: return String(s)),
		"unlocked": unlocked.map(func(s: StringName) -> String: return String(s)),
		"equipped": equipped.map(func(s: StringName) -> String: return String(s)),
	}


func load_state(state: Dictionary) -> void:
	points = SaveRead.as_int(state.get("points"))
	_sources.clear()
	for source in SaveRead.as_texts(state.get("sources")):
		_sources[StringName(source)] = true
	unlocked.clear()
	for id in SaveRead.as_texts(state.get("unlocked")):
		if _nodes.has(StringName(id)):
			unlocked.append(StringName(id))
	equipped.fill(&"")
	var saved := SaveRead.as_array(state.get("equipped"))
	for slot in mini(saved.size(), equipped.size()):
		var id := StringName(SaveRead.as_text(saved[slot]))
		if is_unlocked(id):
			equipped[slot] = id
	changed.emit()
