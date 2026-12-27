## Type-safe reads of values coming from a save file. A value of the wrong type
## gives the fallback instead of a script error. Used by the save providers
## through `preload`.
extends RefCounted


static func as_int(value: Variant, fallback: int = 0) -> int:
	return int(value) if value is int or value is float else fallback


static func as_float(value: Variant, fallback: float = 0.0) -> float:
	return float(value) if value is int or value is float else fallback


static func as_bool(value: Variant, fallback: bool = false) -> bool:
	return bool(value) if value is bool or value is int or value is float else fallback


static func as_text(value: Variant, fallback: String = "") -> String:
	return String(value) if value is String or value is StringName else fallback


static func as_dict(value: Variant) -> Dictionary:
	return value if value is Dictionary else {}


static func as_array(value: Variant) -> Array:
	return value if value is Array else []


## The texts of `value`; anything else in the list is dropped.
static func as_texts(value: Variant) -> Array[String]:
	var out: Array[String] = []
	for item: Variant in as_array(value):
		if item is String or item is StringName:
			out.append(String(item))
	return out


## A position saved as [x, y, z]; zero if it is anything else.
static func as_vector3(value: Variant) -> Vector3:
	var at := as_array(value)
	if at.size() < 3:
		return Vector3.ZERO
	return Vector3(as_float(at[0]), as_float(at[1]), as_float(at[2]))
