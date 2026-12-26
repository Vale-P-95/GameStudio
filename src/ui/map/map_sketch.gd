## Drawing helpers for the map in the style of the notebook: pencil
## hatching on paper, sepia ink sketches, pen nibs and the gold quill
## (concepts in assets/art/concept/ui/minimappa-proposte-2026-12-21.png
## and mappa-proposte-2026-12-21.png). No text is ever drawn.
##
## Sketches are drawn around the origin with their base at (0, 0) and
## their top at (0, -size): callers place them with draw_set_transform.
class_name MapSketch
extends RefCounted

## Pencil grey for hatching and torn edges.
const PENCIL := Color(0.43, 0.41, 0.39, 0.5)
## Faint green-ochre wash of known land.
const WASH := Color(0.62, 0.66, 0.44, 0.2)
## Watercolour blue of ponds and rivers.
const WATER := Color(0.47, 0.62, 0.72, 0.45)
## Cast shadow of the pop-up cut-outs.
const SHADOW := Color(0.17, 0.11, 0.08, 0.2)
## Bronze of the pen nibs.
const NIB := Color("c8ad78")


## Draws the sketch of a landmark kind (MapLandmark.Kind) of height `s`.
## With `ink` equal to `fill` and a thick `width` it draws a silhouette.
static func draw_icon(
	ci: CanvasItem, kind: int, s: float, ink: Color, fill: Color, width := 1.2
) -> void:
	match kind:
		MapLandmark.Kind.SHELTER:
			_shelter(ci, s, ink, fill, width)
		MapLandmark.Kind.GROVE:
			_grove(ci, s, ink, fill, width)
		MapLandmark.Kind.WATER:
			_water(ci, s, ink, fill, width)
		MapLandmark.Kind.LAIR:
			_lair(ci, s, ink, fill, width)
		MapLandmark.Kind.BRIDGE:
			_bridge(ci, s, ink, fill, width)
		_:
			_stone(ci, s, ink, fill, width)


## A margin sketch of a creature of height `s`: a beast on four legs for
## large creatures, a squat river figure for small ones (CreatureData.Size).
static func draw_creature(
	ci: CanvasItem, size_class: int, s: float, ink: Color, fill: Color
) -> void:
	if size_class >= CreatureData.Size.LARGE:
		_beast(ci, s, ink, fill)
	else:
		_squat(ci, s, ink, fill)


## A splash with a torn edge and three drops, centred on `at`.
static func draw_blot(
	ci: CanvasItem, at: Vector2, r: float, colour: Color, seed_value: int
) -> void:
	var points := PackedVector2Array()
	var phase := float(seed_value % 7)
	for i in 36:
		var angle := TAU * i / 36.0
		var wave := sin(angle * 2.0 + phase) * 0.09 + sin(angle * 3.0 + phase * 1.7) * 0.1
		wave += sin(angle * 7.0 + phase * 0.6) * 0.08
		points.append(at + Vector2.from_angle(angle) * r * (0.84 + wave))
	ci.draw_colored_polygon(points, colour)
	for i in 3:
		var out := Vector2.from_angle(TAU * i / 3.0 + 0.6)
		ci.draw_circle(at + out * r * 1.15, r * 0.13, colour, true, -1.0, true)


## A creature marked by a colour ball: its blot on a paper halo, inked round.
static func draw_mark(ci: CanvasItem, at: Vector2, r: float, colour: Color) -> void:
	ci.draw_circle(at, r * 1.3, Color(UiPalette.PAPER, 0.85 * colour.a), true, -1.0, true)
	draw_blot(ci, at, r, colour, 3)
	ci.draw_circle(at, r * 1.3, Color(UiPalette.SEPIA, colour.a), false, maxf(r * 0.16, 1.0), true)


## The gold quill that marks Wren, centred on `pos`, its nib along `dir`.
static func draw_quill(ci: CanvasItem, pos: Vector2, dir: Vector2, length: float) -> void:
	var side := dir.orthogonal()
	var back := pos - dir * length * 0.5
	var tip := pos + dir * length * 0.5
	ci.draw_circle(pos, length * 0.42, Color(UiPalette.GOLD, 0.16), true, -1.0, true)
	var vane := PackedVector2Array()
	var steps := 8
	for i in steps + 1:
		var t := lerpf(0.04, 0.74, float(i) / steps)
		vane.append(back + dir * length * t + side * length * 0.17 * sin(PI * t / 0.78))
	for i in range(steps, -1, -1):
		var t := lerpf(0.04, 0.74, float(i) / steps)
		vane.append(back + dir * length * t - side * length * 0.09 * sin(PI * t / 0.78))
	ci.draw_colored_polygon(vane, UiPalette.GOLD)
	var edge := vane.duplicate()
	edge.append(vane[0])
	ci.draw_polyline(edge, UiPalette.GOLD.darkened(0.45), 1.0, true)
	for i in range(1, 6):
		var t := 0.12 * i
		var root := back + dir * length * t
		ci.draw_line(
			root,
			root + (side * 0.8 + dir * 0.6) * length * 0.12,
			UiPalette.GOLD.darkened(0.3),
			0.8,
			true
		)
	ci.draw_line(back - dir * length * 0.05, tip - dir * length * 0.16, UiPalette.SEPIA, 1.2, true)
	var nib := PackedVector2Array(
		[
			tip,
			tip - dir * length * 0.2 + side * length * 0.045,
			tip - dir * length * 0.2 - side * length * 0.045
		]
	)
	ci.draw_colored_polygon(nib, UiPalette.SEPIA)


## A pen nib whose tip is at `tip`, pointing along `dir`.
static func draw_nib(
	ci: CanvasItem, tip: Vector2, dir: Vector2, length: float, width: float, ink: Color
) -> void:
	var side := dir.orthogonal()
	var base := tip - dir * length
	var shoulder := base + dir * length * 0.42
	var outline := PackedVector2Array(
		[
			base + side * width * 0.55,
			shoulder + side * width,
			tip,
			shoulder - side * width,
			base - side * width * 0.55,
		]
	)
	ci.draw_colored_polygon(outline, NIB)
	var closed := outline.duplicate()
	closed.append(outline[0])
	ci.draw_polyline(closed, ink, 1.0, true)
	ci.draw_line(tip - dir * length * 0.08, shoulder, ink, 0.8, true)
	ci.draw_circle(shoulder - dir * length * 0.04, maxf(width * 0.18, 0.8), ink, true, -1.0, true)
	ci.draw_line(
		base + dir * length * 0.12 + side * width * 0.6,
		base + dir * length * 0.12 - side * width * 0.6,
		ink,
		0.8,
		true
	)


## A known patch of land: wash, pencil hatching and the torn edge where the
## blank paper begins.
static func draw_patch(ci: CanvasItem, outline: PackedVector2Array, spacing: float) -> void:
	# A patch cut by the rim of the disc can be a sliver with no area: there is nothing to paint.
	var triangles := Geometry2D.triangulate_polygon(outline)
	if triangles.is_empty():
		return
	RenderingServer.canvas_item_add_triangle_array(
		ci.get_canvas_item(), triangles, outline, PackedColorArray([WASH])
	)
	draw_hatching(ci, outline, spacing, Color(PENCIL, PENCIL.a * 0.45), 0.8)
	draw_torn_edge(ci, outline)


## Parallel pencil strokes clipped to `outline`.
static func draw_hatching(
	ci: CanvasItem, outline: PackedVector2Array, spacing: float, color: Color, width := 1.0
) -> void:
	var bounds := Rect2(outline[0], Vector2.ZERO)
	for point in outline:
		bounds = bounds.expand(point)
	var dir := Vector2(1.0, -0.62).normalized()
	var normal := dir.orthogonal()
	var reach := bounds.size.length()
	var centre := bounds.get_center()
	var offset := -reach * 0.5
	var row := 0
	while offset < reach * 0.5:
		var from := centre + normal * offset - dir * reach
		var to := centre + normal * offset + dir * reach
		for piece in Geometry2D.intersect_polyline_with_polygon(
			PackedVector2Array([from, to]), outline
		):
			# Short broken strokes, like a pencil lifted now and then.
			var a: Vector2 = piece[0]
			var b: Vector2 = piece[piece.size() - 1]
			var cut := 0.35 + 0.3 * float(posmod(row * 7, 5)) / 5.0
			ci.draw_line(a, a.lerp(b, cut), color, width, true)
			ci.draw_line(a.lerp(b, cut + 0.08), b, color, width, true)
		offset += spacing
		row += 1


## The ragged edge of torn paper: a pencil line and a pale fibre outside it.
static func draw_torn_edge(ci: CanvasItem, outline: PackedVector2Array) -> void:
	var fibre := Geometry2D.offset_polygon(outline, 1.6)
	if not fibre.is_empty():
		var pale: PackedVector2Array = fibre[0].duplicate()
		pale.append(fibre[0][0])
		ci.draw_polyline(pale, Color(1.0, 0.98, 0.92, 0.7), 1.6, true)
	var closed := outline.duplicate()
	closed.append(outline[0])
	ci.draw_polyline(closed, Color(UiPalette.SEPIA, 0.55), 1.0, true)


## A dashed, slightly wandering pencil path between two places.
static func draw_trail(
	ci: CanvasItem, from: Vector2, to: Vector2, color: Color, dash: float, seed_value: int
) -> void:
	var length := from.distance_to(to)
	if length < dash * 2.0:
		return
	var bend := (to - from).orthogonal().normalized() * length * 0.12
	bend *= 1.0 if posmod(seed_value, 2) == 0 else -1.0
	var control := (from + to) * 0.5 + bend
	var steps := int(length / dash)
	var previous := from
	for i in range(1, steps + 1):
		var t := float(i) / steps
		var point := from.lerp(control, t).lerp(control.lerp(to, t), t)
		if i % 2 == 1:
			ci.draw_line(previous, point, color, 1.0, true)
		previous = point


static func _stroke(ci: CanvasItem, points: PackedVector2Array, ink: Color, width: float) -> void:
	var closed := points.duplicate()
	closed.append(points[0])
	ci.draw_polyline(closed, ink, width, true)


static func _shape(
	ci: CanvasItem, points: PackedVector2Array, ink: Color, fill: Color, width: float
) -> void:
	ci.draw_colored_polygon(points, fill)
	_stroke(ci, points, ink, width)


static func _scaled(points: PackedVector2Array, s: float) -> PackedVector2Array:
	return Transform2D.IDENTITY.scaled(Vector2(s, s)) * points


static func _ellipse(centre: Vector2, radii: Vector2, points := 20) -> PackedVector2Array:
	var out := PackedVector2Array()
	for i in points:
		var angle := TAU * float(i) / float(points)
		out.append(centre + Vector2(cos(angle) * radii.x, sin(angle) * radii.y))
	return out


static func _shelter(ci: CanvasItem, s: float, ink: Color, fill: Color, w: float) -> void:
	var body := PackedVector2Array(
		[Vector2(-0.38, 0), Vector2(-0.38, -0.5), Vector2(0.38, -0.5), Vector2(0.38, 0)]
	)
	_shape(ci, _scaled(body, s), ink, fill, w)
	var roof := PackedVector2Array(
		[Vector2(-0.52, -0.46), Vector2(0.0, -1.0), Vector2(0.52, -0.46)]
	)
	_shape(ci, _scaled(roof, s), ink, fill.darkened(0.12), w)
	for i in 3:
		var y := -0.56 - 0.12 * i
		var half := 0.4 - 0.11 * i
		ci.draw_line(Vector2(-half, y) * s, Vector2(half, y) * s, ink, w * 0.6, true)
	ci.draw_rect(Rect2(Vector2(-0.09, -0.28) * s, Vector2(0.18, 0.28) * s), ink, true)


static func _tree(
	ci: CanvasItem, x: float, h: float, s: float, ink: Color, fill: Color, w: float
) -> void:
	var crown := PackedVector2Array()
	crown.append(Vector2(x, -h))
	for i in 3:
		var y := -h + h * 0.25 * (i + 1)
		var half := 0.09 + 0.05 * i
		crown.append(Vector2(x + half, y))
		crown.append(Vector2(x + half * 0.5, y))
	crown.append(Vector2(x + 0.24, -h * 0.22))
	crown.append(Vector2(x - 0.24, -h * 0.22))
	for i in range(2, -1, -1):
		var y := -h + h * 0.25 * (i + 1)
		var half := 0.09 + 0.05 * i
		crown.append(Vector2(x - half * 0.5, y))
		crown.append(Vector2(x - half, y))
	var scaled := _scaled(crown, s)
	ci.draw_line(Vector2(x, 0) * s, Vector2(x, -h * 0.22) * s, ink, w, true)
	_shape(ci, scaled, ink, fill.lerp(Color(0.45, 0.55, 0.35), 0.35), w)
	ci.draw_line(
		Vector2(x + 0.06, -h * 0.4) * s, Vector2(x + 0.14, -h * 0.3) * s, ink, w * 0.6, true
	)


static func _grove(ci: CanvasItem, s: float, ink: Color, fill: Color, w: float) -> void:
	_tree(ci, -0.3, 0.78, s, ink, fill, w)
	_tree(ci, 0.3, 0.72, s, ink, fill, w)
	_tree(ci, 0.0, 1.0, s, ink, fill, w)


static func _water(ci: CanvasItem, s: float, ink: Color, fill: Color, w: float) -> void:
	var pond := _ellipse(Vector2(0, -0.24) * s, Vector2(0.56, 0.24) * s)
	var pond_fill := fill if fill == ink else fill.lerp(Color(WATER, 1.0), 0.45)
	_shape(ci, pond, ink, pond_fill, w)
	for i in 2:
		var y := (-0.3 + 0.12 * i) * s
		var x := (-0.25 + 0.15 * i) * s
		ci.draw_arc(Vector2(x, y), 0.08 * s, PI * 1.1, PI * 1.9, 6, ink, w * 0.6, true)
		ci.draw_arc(Vector2(x + 0.16 * s, y), 0.08 * s, PI * 1.1, PI * 1.9, 6, ink, w * 0.6, true)
	for x: float in [-0.62, -0.55, 0.58]:
		ci.draw_line(Vector2(x, -0.2) * s, Vector2(x + 0.03, -0.62) * s, ink, w * 0.7, true)


static func _stone(ci: CanvasItem, s: float, ink: Color, fill: Color, w: float) -> void:
	var stone := PackedVector2Array(
		[
			Vector2(-0.2, 0),
			Vector2(-0.24, -0.6),
			Vector2(-0.1, -0.95),
			Vector2(0.08, -1.0),
			Vector2(0.21, -0.68),
			Vector2(0.2, 0)
		]
	)
	_shape(ci, _scaled(stone, s), ink, fill.darkened(0.08), w)
	ci.draw_polyline(
		PackedVector2Array(
			[Vector2(0.02, -0.82) * s, Vector2(-0.04, -0.6) * s, Vector2(0.04, -0.4) * s]
		),
		ink,
		w * 0.7,
		true
	)
	for x: float in [-0.34, -0.28, 0.3, 0.36]:
		ci.draw_line(Vector2(x, 0) * s, Vector2(x + 0.04, -0.14) * s, ink, w * 0.7, true)


static func _lair(ci: CanvasItem, s: float, ink: Color, fill: Color, w: float) -> void:
	var hill := PackedVector2Array()
	for i in 13:
		var t := float(i) / 12.0
		var x := lerpf(-0.6, 0.6, t)
		var y := -sin(PI * t) * (0.72 + 0.08 * sin(t * 17.0))
		hill.append(Vector2(x, y) * s)
	_shape(ci, hill, ink, fill.darkened(0.1), w)
	var mouth := PackedVector2Array()
	for i in 9:
		var angle := PI + PI * float(i) / 8.0
		mouth.append(Vector2(cos(angle) * 0.2, sin(angle) * 0.34) * s)
	ci.draw_colored_polygon(mouth, Color(ink, ink.a * 0.85))
	ci.draw_line(Vector2(-0.4, -0.3) * s, Vector2(-0.28, -0.42) * s, ink, w * 0.6, true)
	ci.draw_line(Vector2(0.3, -0.5) * s, Vector2(0.42, -0.36) * s, ink, w * 0.6, true)


static func _bridge(ci: CanvasItem, s: float, ink: Color, fill: Color, w: float) -> void:
	var span := PackedVector2Array([Vector2(-0.6, -0.55), Vector2(0.6, -0.55), Vector2(0.6, 0)])
	for i in 9:
		var angle := float(i) / 8.0 * PI
		span.append(Vector2(cos(angle) * 0.32, -sin(angle) * 0.34))
	span.append(Vector2(-0.6, 0))
	_shape(ci, _scaled(span, s), ink, fill.darkened(0.06), w)
	ci.draw_line(Vector2(-0.6, -0.66) * s, Vector2(0.6, -0.66) * s, ink, w * 0.8, true)
	for x: float in [-0.45, 0.45]:
		ci.draw_line(Vector2(x, -0.55) * s, Vector2(x, -0.66) * s, ink, w * 0.6, true)
	ci.draw_line(Vector2(-0.24, 0.02) * s, Vector2(0.24, 0.02) * s, Color(WATER, 0.9), w, true)


static func _beast(ci: CanvasItem, s: float, ink: Color, fill: Color) -> void:
	for x: float in [-0.32, -0.18, 0.2, 0.34]:
		ci.draw_line(Vector2(x, -0.45) * s, Vector2(x + 0.02, 0) * s, ink, 1.2, true)
	_shape(ci, _ellipse(Vector2(0, -0.55) * s, Vector2(0.46, 0.2) * s), ink, fill, 1.0)
	_shape(ci, _ellipse(Vector2(0.58, -0.68) * s, Vector2(0.16, 0.12) * s), ink, fill, 1.0)
	ci.draw_line(Vector2(0.7, -0.66) * s, Vector2(0.82, -0.6) * s, ink, 1.0, true)
	ci.draw_polyline(
		PackedVector2Array(
			[Vector2(-0.44, -0.6) * s, Vector2(-0.66, -0.7) * s, Vector2(-0.78, -0.6) * s]
		),
		ink,
		1.0,
		true
	)
	for i in 5:
		var x := -0.3 + 0.13 * i
		var top := Vector2(x + 0.03, -0.92 + absf(x) * 0.25) * s
		ci.draw_line(Vector2(x - 0.03, -0.72) * s, top, ink, 1.0, true)
		ci.draw_line(top, Vector2(x + 0.08, -0.73) * s, ink, 1.0, true)
	ci.draw_circle(Vector2(0.62, -0.71) * s, maxf(s * 0.015, 0.8), ink, true, -1.0, true)


static func _squat(ci: CanvasItem, s: float, ink: Color, fill: Color) -> void:
	ci.draw_polyline(
		PackedVector2Array(
			[Vector2(-0.18, -0.12) * s, Vector2(-0.3, -0.02) * s, Vector2(-0.18, 0) * s]
		),
		ink,
		1.2,
		true
	)
	ci.draw_polyline(
		PackedVector2Array(
			[Vector2(0.18, -0.12) * s, Vector2(0.3, -0.02) * s, Vector2(0.18, 0) * s]
		),
		ink,
		1.2,
		true
	)
	_shape(ci, _ellipse(Vector2(0, -0.36) * s, Vector2(0.27, 0.27) * s), ink, fill, 1.0)
	ci.draw_arc(Vector2(-0.05, -0.36) * s, 0.2 * s, PI * 0.6, PI * 1.4, 8, ink, 0.8, true)
	_shape(ci, _ellipse(Vector2(0, -0.76) * s, Vector2(0.18, 0.16) * s), ink, fill, 1.0)
	_shape(
		ci, _ellipse(Vector2(0, -0.92) * s, Vector2(0.11, 0.035) * s), ink, Color(WATER, 0.9), 0.8
	)
	ci.draw_line(Vector2(0.22, -0.5) * s, Vector2(0.4, -0.36) * s, ink, 1.0, true)
	ci.draw_line(Vector2(-0.22, -0.5) * s, Vector2(-0.4, -0.36) * s, ink, 1.0, true)
	ci.draw_circle(Vector2(0.07, -0.78) * s, maxf(s * 0.015, 0.8), ink, true, -1.0, true)
