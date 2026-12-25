# PROTOTYPE - NOT FOR PRODUCTION
## The scene of the prototype, one description (scena.json) for the drawing, the field and the
## path tracer.
class_name SceneData

const LAND_SIZE := 192
const LAND_METRES := 0.5


static func read() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://scena.json"))


static func colour(paint: Array) -> Color:
	return Color(paint[0], paint[1], paint[2])


static func paint_at(data: Dictionary, at: Vector2) -> Color:
	for patch: Dictionary in data["patches"]:
		var r: Array = patch["rect"]
		if at.x >= r[0] and at.y >= r[1] and at.x < r[2] and at.y < r[3]:
			return colour(patch["paint"])
	return colour(data["ground"])


## Direction toward the sun.
static func to_sun(elevation: float, azimuth: float) -> Vector3:
	var e := deg_to_rad(elevation)
	var a := deg_to_rad(azimuth)
	return Vector3(cos(e) * sin(a), sin(e), cos(e) * cos(a))


static func sun_from(data: Dictionary) -> Vector3:
	return to_sun(data["sun"]["elevation"], data["sun"]["azimuth"])


## Gives the field the land and the things of the scene.
static func fill(field: BounceField, data: Dictionary) -> void:
	var heights := Image.create_empty(LAND_SIZE, LAND_SIZE, false, Image.FORMAT_RF)
	var paints := Image.create_empty(LAND_SIZE, LAND_SIZE, false, Image.FORMAT_RGBAH)
	var corner := -Vector2.ONE * LAND_SIZE * LAND_METRES * 0.5
	for y in LAND_SIZE:
		for x in LAND_SIZE:
			paints.set_pixel(x, y, paint_at(data, corner + (Vector2(x, y) + Vector2.ONE * 0.5) * LAND_METRES))
	field.set_land(heights, paints, corner, LAND_METRES)
	for box: Dictionary in data["boxes"]:
		var m: Array = box["middle"]
		var h: Array = box["half"]
		field.add_box(
			Vector2(m[0], m[1]), Vector2(h[0], h[1]), 0.0, box["bottom"], box["top"], colour(box["paint"])
		)
	for crown: Dictionary in data["crowns"]:
		var m: Array = crown["middle"]
		var r: Array = crown["radii"]
		field.add_crown(
			Vector3(m[0], m[1], m[2]), Vector3(r[0], r[1], r[2]), crown["density"], colour(crown["leaf"])
		)
