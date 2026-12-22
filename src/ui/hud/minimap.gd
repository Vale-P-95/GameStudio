## Round minimap in the top-right corner (Valerio's choice: round like
## proposal 2, with the torn page and pencil sketch of proposal 3, in
## assets/art/concept/ui/minimappa-proposte-2026-12-21.png).
##
## A paper disc inside a ring broken by four pen nibs (north, east, south,
## west; no letters). Only noted places are drawn (I-15): each one is a
## patch of pencil-hatched land with a torn edge and a sepia sketch; the
## rest stays blank paper. North is always up; the gold quill at the centre
## points where the camera looks. Creatures hit by a colour ball are blots of
## that colour, held at the rim when they are farther away. Reads the map knowledge, owns no state.
class_name Minimap
extends Control

## Diameter of the paper disc, in pixels.
@export var diameter: float = 150.0
## Distance from the top-right corner of the screen.
@export var margin := Vector2(30.0, 28.0)
## World metres from the centre to the edge of the disc.
@export var view_radius: float = 40.0
## Opacity of the paper: the world shows faintly through it.
@export_range(0.0, 1.0) var paper_alpha: float = 0.82
## Height of a landmark sketch, in pixels.
@export var icon_size: float = 15.0
## Length of the four pen nibs of the ring.
@export var nib_length: float = 17.0

## The player the map follows. Set by the HUD.
var player: Node3D
## Places Wren has a note about. GameSession.map unless set.
var knowledge: MapKnowledge
## Landmarks to draw; the "map_landmark" group of the tree when empty.
var landmarks: Array = []

var _last_key := Vector4.INF
var _last_marks := 0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var outer := diameter + nib_length * 2.0
	anchor_left = 1.0
	anchor_right = 1.0
	anchor_top = 0.0
	anchor_bottom = 0.0
	offset_left = -margin.x - outer
	offset_right = -margin.x
	offset_top = margin.y
	offset_bottom = margin.y + outer
	if knowledge == null:
		var session := get_node_or_null("/root/GameSession")
		if session != null:
			knowledge = session.get("map")


func _process(_delta: float) -> void:
	if player == null:
		return
	var dir := MapProjection.heading(MapProjection.forward_of(player))
	var count := knowledge.known().size() if knowledge != null else 0
	var pos := player.global_position
	var key := Vector4(
		snappedf(pos.x, 0.1), snappedf(pos.z, 0.1), snappedf(dir.angle(), 0.02), count
	)
	var marks := _marks_key()
	if key != _last_key or marks != _last_marks:
		_last_marks = marks
		_last_key = key
		queue_redraw()


## Where a marked creature is drawn, from the centre of the disc: held at the
## rim, `rim` pixels away, when it is farther. Pure, for tests.
static func mark_offset(world: Vector3, centre: Vector3, ppm: float, rim: float) -> Vector2:
	return MapProjection.to_minimap(world, centre, ppm).limit_length(rim)


func _marks_key() -> int:
	var spots := []
	for mark in CreatureMark.on_map(get_tree()):
		spots.append(mark.global_position.snapped(Vector3.ONE * 0.2))
	return hash(spots)


## Pixels per world metre at the current size.
func pixels_per_metre() -> float:
	return diameter * 0.5 / view_radius


## The landmarks drawn now: noted, on an owned sheet.
func shown_landmarks() -> Array[MapLandmark]:
	if knowledge == null:
		return []
	var pool := landmarks
	if pool.is_empty() and is_inside_tree():
		pool = get_tree().get_nodes_in_group(MapLandmark.GROUP)
	return knowledge.shown(pool)


func _draw() -> void:
	var c := size * 0.5
	var r := diameter * 0.5
	draw_circle(c + Vector2(1.5, 2.0), r + 2.0, Color(UiPalette.SEPIA, 0.18), true, -1.0, true)
	_draw_paper(c, r)
	if player != null:
		_draw_world(c, r)
	_draw_ring(c, r)


## The disc is cut from the same painted parchment as the book's sheets.
func _draw_paper(c: Vector2, r: float) -> void:
	var paper := UiKit.art("slip")
	var points := MapProjection.circle(c, r)
	var uvs := PackedVector2Array()
	for point in points:
		# The middle of the slip: paper only, no torn border.
		uvs.append(Vector2(0.5, 0.5) + (point - c) / r * Vector2(0.17, 0.32))
	draw_colored_polygon(points, Color(1, 1, 1, paper_alpha), uvs, paper)
	draw_circle(c, r - 1.0, Color(UiPalette.SEPIA, 0.3), false, 2.0, true)


func _draw_world(c: Vector2, r: float) -> void:
	var ppm := pixels_per_metre()
	var centre := player.global_position
	var disc := MapProjection.circle(c, r - 2.0)
	var places := shown_landmarks()
	var outlines: Array[PackedVector2Array] = []
	var spots: Array[Vector2] = []
	for landmark in places:
		var spot := c + MapProjection.to_minimap(landmark.global_position, centre, ppm)
		spots.append(spot)
		if spot.distance_to(c) > r + landmark.reveal_radius * ppm * 1.3:
			continue
		var seed_value := hash(landmark.id)
		outlines.append(MapProjection.torn_outline(spot, landmark.reveal_radius * ppm, seed_value))
	for patch in MapProjection.merge_patches(outlines):
		for clipped in Geometry2D.intersect_polygons(patch, disc):
			MapSketch.draw_patch(self, clipped, 4.0)
	for i in spots.size():
		var j := _nearest(spots, i)
		if j > i or (j >= 0 and _nearest(spots, j) != i):
			for piece in Geometry2D.intersect_polyline_with_polygon(
				PackedVector2Array([spots[i], spots[j]]), disc
			):
				MapSketch.draw_trail(
					self, piece[0], piece[piece.size() - 1], Color(UiPalette.SEPIA, 0.45), 3.0, i
				)
	for i in places.size():
		if spots[i].distance_to(c) > r - icon_size * 0.6:
			continue
		draw_set_transform(spots[i] + Vector2(0.0, icon_size * 0.45))
		MapSketch.draw_icon(self, places[i].kind, icon_size, UiPalette.SEPIA, UiPalette.PAPER, 1.0)
	draw_set_transform(Vector2.ZERO)
	for mark in CreatureMark.on_map(get_tree()):
		var offset := mark_offset(mark.global_position, centre, ppm, r - 7.0)
		MapSketch.draw_mark(self, c + offset, 5.0, mark.ammo.colour)
	var dir := MapProjection.heading(MapProjection.forward_of(player))
	MapSketch.draw_quill(self, c, dir, r * 0.36)


func _draw_ring(c: Vector2, r: float) -> void:
	var gap := 0.2
	for k in 4:
		var start := k * PI * 0.5 + gap
		var end := (k + 1) * PI * 0.5 - gap
		draw_arc(c, r + 1.0, start, end, 24, Color(UiPalette.SEPIA, 0.85), 1.4, true)
		draw_arc(c, r + 4.0, start + 0.03, end - 0.03, 24, Color(UiPalette.SEPIA, 0.5), 0.8, true)
	for dir: Vector2 in [Vector2.UP, Vector2.RIGHT, Vector2.DOWN, Vector2.LEFT]:
		var tip := c + dir * (r - 3.0)
		MapSketch.draw_nib(self, tip, -dir, nib_length, nib_length * 0.26, UiPalette.SEPIA)


static func _nearest(spots: Array[Vector2], i: int) -> int:
	var best := -1
	var best_d := INF
	for j in spots.size():
		if j == i:
			continue
		var d := spots[i].distance_squared_to(spots[j])
		if d < best_d:
			best_d = d
			best = j
	return best
