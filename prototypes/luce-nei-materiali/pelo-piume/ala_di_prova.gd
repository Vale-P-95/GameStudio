# PROTOTYPE - NOT FOR PRODUCTION
## A spread wing to test the light, not a model for the game: two rows of real vanes that overlap
## as they do on a bird (no asset of the game has feathers with a map yet).
class_name TestWing

const ACROSS := 10
const ALONG := 28
const CREAM := Color(0.80, 0.70, 0.54)
const BARS := Color(0.24, 0.15, 0.09)


static func surface() -> Dictionary:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var first := 0
	for row in 3:
		var count: int = [15, 13, 11][row]
		for i in count:
			var t := float(i) / float(count - 1)
			var root := Vector3(0.05 + 0.44 * t, 1.12 + 0.10 * sin(t * 2.6), 0.0)
			var turn := lerpf(PI * 1.02, PI * 0.56, pow(t, 1.5))
			var length: float = lerpf(0.34, 0.50, sin(t * 2.2)) * [1.0, 0.55, 0.3][row]
			var layer := 0.016 * row + 0.0014 * (i % 2)
			first = _feather(tool, root, turn, length, [0.030, 0.027, 0.024][row], layer, first)
	tool.generate_normals()
	tool.generate_tangents()
	return {
		"arrays": tool.commit_to_arrays(), "material": null, "name": "", "place": Transform3D.IDENTITY
	}


## UV: x across the vane (0.5 is the shaft), y from root to tip.
static func _feather(
	tool: SurfaceTool, root: Vector3, turn: float, length: float, wide: float, layer: float, first: int
) -> int:
	var way := Vector3(sin(turn), cos(turn), 0.0)
	var side := Vector3(way.y, -way.x, 0.0)
	for j in ALONG + 1:
		var v := float(j) / ALONG
		var half := wide * pow(clampf(v * 6.0, 0.0, 1.0), 0.6) * sqrt(maxf(1.0 - pow(v, 5.0), 0.0))
		for i in ACROSS + 1:
			var u := float(i) / ACROSS
			var s := u * 2.0 - 1.0
			# Vanes lean over their neighbour and bend back at the tip.
			var depth := layer + 0.004 * s + 0.002 * (1.0 - s * s) - 0.03 * v * v
			var bar := smoothstep(0.35, 0.6, sin(v * 26.0 + absf(s) * 1.6) * 0.5 + 0.5 - 0.15 * (1.0 - v))
			var paint := CREAM.lerp(BARS, maxf(bar * 0.75, smoothstep(0.86, 0.97, v)))
			tool.set_color(paint.srgb_to_linear())
			tool.set_uv(Vector2(u, v))
			tool.add_vertex(root + way * (v * length) + side * (s * half) + Vector3(0, 0, depth))
	for j in ALONG:
		for i in ACROSS:
			var a := first + j * (ACROSS + 1) + i
			for k: int in [a, a + 1, a + ACROSS + 1, a + 1, a + ACROSS + 2, a + ACROSS + 1]:
				tool.add_index(k)
	return first + (ALONG + 1) * (ACROSS + 1)
