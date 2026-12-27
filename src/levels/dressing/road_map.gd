## Where the roads of a land run, as a texture for the ground shader. Red is the distance from
## the centre line, green the half width of the road, both over REACH metres. A distance blends
## smoothly between pixels, so ruts a hand wide come out crisp from one pixel per metre.
class_name RoadMap
extends RefCounted

const REACH := 8.0


## `lines`: a list of [points, half width (m)], points being [x, z] pairs around the origin. With a
## `sway`, a Callable(x, z, half width) -> float, the road is that much narrower at a point (m).
static func build(lines: Array, land_size: float, sway := Callable()) -> Image:
	var side := int(land_size)
	var image := Image.create_empty(side, side, false, Image.FORMAT_RGH)
	image.fill(Color(1.0, 0.0, 0.0))
	for line: Array in lines:
		var points: Array = line[0]
		var half := float(line[1])
		for i in points.size() - 1:
			var a := Vector2(float(points[i][0]), float(points[i][1]))
			var b := Vector2(float(points[i + 1][0]), float(points[i + 1][1]))
			_draw_stretch(image, a, b, half, sway)
	return image


static func _draw_stretch(
	image: Image, a: Vector2, b: Vector2, half: float, sway: Callable
) -> void:
	var middle := Vector2(image.get_size()) * 0.5
	var low := (a.min(b) - Vector2.ONE * REACH + middle).floor().clamp(
		Vector2.ZERO, Vector2(image.get_size() - Vector2i.ONE)
	)
	var high := (a.max(b) + Vector2.ONE * REACH + middle).ceil().clamp(
		Vector2.ZERO, Vector2(image.get_size() - Vector2i.ONE)
	)
	for x in range(int(low.x), int(high.x) + 1):
		for y in range(int(low.y), int(high.y) + 1):
			var at := Vector2(x + 0.5, y + 0.5) - middle
			var away := at.distance_to(Geometry2D.get_closest_point_to_segment(at, a, b)) / REACH
			if away < image.get_pixel(x, y).r:
				var wide := half
				if sway.is_valid():
					wide -= float(sway.call(at.x, at.y, half))
				image.set_pixel(x, y, Color(away, wide / REACH, 0.0))
