## What the passive skills change (D-057). The numbers are the "mods" of each
## node in skill_tree.json: a factor on a PlayerStats field or on a tool, or a
## chance for what is not a factor.
class_name SkillEffects
extends RefCounted

## PlayerStats fields a skill can scale.
const STATS: Array[StringName] = [
	&"max_stamina",
	&"parry_window",
	&"dodge_cost",
	&"roll_cost",
	&"fall_damage_per_metre",
	&"slide_time",
	&"climb_grip",
	&"climb_free_time",
]


## Product of the factors `key` gets from the unlocked skills (1 with none).
static func factor(skills: SkillTree, key: StringName) -> float:
	var out := 1.0
	for id in skills.unlocked:
		out *= float(skills.info(id).get("mods", {}).get(String(key), 1.0))
	return out


## Sum of the chances `key` gets from the unlocked skills (0 with none).
static func chance(skills: SkillTree, key: StringName) -> float:
	var out := 0.0
	for id in skills.unlocked:
		out += float(skills.info(id).get("mods", {}).get(String(key), 0.0))
	return clampf(out, 0.0, 1.0)


## Sets every scalable field of `stats` from `base` and the unlocked skills.
static func apply(stats: PlayerStats, base: PlayerStats, skills: SkillTree) -> void:
	for field in STATS:
		stats.set(field, float(base.get(field)) * factor(skills, field))


## `tool` as Wren uses it: a tuned copy when a skill changes it, else itself.
static func tune_tool(tool: QuickToolData, skills: SkillTree) -> QuickToolData:
	var heal := 1.0
	var gesture := 1.0
	var lasting := 1.0
	match tool.kind:
		QuickToolData.Kind.BANDAGE:
			heal = factor(skills, &"tool_heal")
			gesture = factor(skills, &"bandage_time")
		QuickToolData.Kind.REMEDY:
			heal = factor(skills, &"tool_heal")
		QuickToolData.Kind.SMOKE:
			lasting = factor(skills, &"smoke_time")
	if heal == 1.0 and gesture == 1.0 and lasting == 1.0:
		return tool
	var tuned := tool.duplicate() as QuickToolData
	tuned.amount *= heal
	tuned.gesture_time *= gesture
	tuned.duration *= lasting
	return tuned
