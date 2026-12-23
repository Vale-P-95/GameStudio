## The Map page of the notebook (Valerio's choice: the pop-up book, proposal
## 3 of assets/art/concept/ui/mappa-proposte-2026-12-21.png).
##
## An engraved page with vines in the corners and a compass rose of pen
## nibs. Every noted place (I-15) stands up from the page as a little paper
## cut-out, with its fold line and cast shadow; around it the land is
## sketched in pencil up to a torn edge, the rest is blank parchment. The
## gold quill marks Wren; creatures already in the Bestiary are sketched in
## the margin. No text on the page: names come only as tooltips through tr().
class_name MapPage
extends Control

## Parchment of the page, a little warmer than the book.
const PARCHMENT := Color("eedcb6")

## World metres of blank page kept around the known places.
@export var padding: float = 16.0
## Smallest world span (m) the page shows, so one place is not huge.
@export var min_span: float = 70.0
## Height of a pop-up cut-out, in pixels.
@export var popup_size: float = 40.0
## Height of a creature sketch in the margin.
@export var creature_size: float = 46.0
## Width of the engraved frame and margin, in pixels.
@export var frame: float = 22.0

var _knowledge: MapKnowledge
## Roads walked before, as lines on the ground plane (D-062).
var _roads: Array[PackedVector2Array] = []
var _landmarks: Array = []
## Creatures marked by a colour ball: {at, colour}.
var _marks: Array[Dictionary] = []
var _player_position := Vector3.ZERO
var _player_forward := Vector3.FORWARD
var _has_player := false
var _creatures: Array[CreatureData] = []
var _hotspots: Array[Dictionary] = []


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_PASS
	resized.connect(queue_redraw)


## Fills the page. `landmarks` are MapLandmark nodes (known or not: the page
## frames all of them so it never jumps when a place is noted), `player`
## may be null, `creatures` are the creatures already in the Bestiary.
func show_world(
	knowledge: MapKnowledge, landmarks: Array, player: Node3D, creatures: Array[CreatureData]
) -> void:
	_knowledge = knowledge
	_landmarks = landmarks
	_has_player = player != null
	if _has_player:
		_player_position = player.global_position
		_player_forward = MapProjection.forward_of(player)
	_creatures = creatures
	_marks.clear()
	_roads.clear()
	if is_inside_tree():
		var walker := get_tree().get_first_node_in_group("road_walker") as RoadWalker
		if walker != null:
			_roads = walker.known_lines()
		for mark in CreatureMark.on_map(get_tree()):
			_marks.append({"at": mark.global_position, "colour": mark.ammo.colour})
	queue_redraw()


## World rectangle drawn on the page.
func world_rect() -> Rect2:
	var points := PackedVector2Array()
	for node: Variant in _landmarks:
		var landmark := node as MapLandmark
		if landmark != null and (_knowledge == null or _knowledge.has_sheet(landmark.sheet)):
			points.append(MapProjection.flat(landmark.global_position))
	if _has_player:
		points.append(MapProjection.flat(_player_position))
	return MapProjection.fit_rect(points, padding, min_span)


## Area of the page where the land is drawn, inside the frame.
func land_rect() -> Rect2:
	var page := Rect2(Vector2.ZERO, size).grow(-frame - 6.0)
	page.position.x += creature_size * 0.9
	page.size.x -= creature_size * 0.9
	return page


func _get_tooltip(at_position: Vector2) -> String:
	for spot in _hotspots:
		var rect: Rect2 = spot["rect"]
		if rect.has_point(at_position):
			return tr(spot["key"]) if spot.has("key") else String(spot["text"])
	return ""


func _draw() -> void:
	_hotspots.clear()
	var page := Rect2(Vector2.ZERO, size)
	draw_rect(Rect2(page.position + Vector2(3, 4), page.size), Color(UiPalette.SEPIA, 0.15))
	draw_rect(page, PARCHMENT)
	_draw_frame(page.grow(-frame * 0.5))
	if _knowledge != null:
		_draw_land()
	_draw_compass(Vector2(size.x - frame - 54.0, frame + 54.0), 40.0)
	_draw_creatures()


func _draw_land() -> void:
	var rect := world_rect()
	var land := land_rect()
	var scale := MapProjection.page_scale(rect, land)
	var places := _knowledge.shown(_landmarks)
	places.sort_custom(
		func(a: MapLandmark, b: MapLandmark) -> bool:
			return a.global_position.z < b.global_position.z
	)
	var outlines: Array[PackedVector2Array] = []
	var spots: Array[Vector2] = []
	for landmark in places:
		var spot := MapProjection.to_page(landmark.global_position, rect, land)
		spots.append(spot)
		outlines.append(
			MapProjection.torn_outline(spot, landmark.reveal_radius * scale, hash(landmark.id), 72)
		)
	for patch in MapProjection.merge_patches(outlines):
		MapSketch.draw_patch(self, patch, 6.0)
	for i in spots.size():
		for j in range(i + 1, spots.size()):
			if spots[i].distance_to(spots[j]) < land.size.length() * 0.45:
				MapSketch.draw_trail(
					self, spots[i], spots[j], Color(UiPalette.SEPIA, 0.4), 5.0, i + j
				)
	_draw_roads(rect, land, scale)
	for i in places.size():
		_draw_popup(places[i], spots[i])
	for mark in _marks:
		var spot := MapProjection.to_page(mark["at"], rect, land)
		spot = spot.clamp(land.position, land.end)
		MapSketch.draw_mark(self, spot, popup_size * 0.2, mark["colour"])
	if _has_player:
		var at := MapProjection.to_page(_player_position, rect, land)
		MapSketch.draw_quill(self, at, MapProjection.heading(_player_forward), popup_size * 0.8)


## The walked roads, inked over the pencil trails. Stretches off the page are left out.
func _draw_roads(rect: Rect2, land: Rect2, scale: float) -> void:
	var offset := land.get_center() - rect.get_center() * scale
	for road in _roads:
		var line := PackedVector2Array()
		for point in road:
			var at := point * scale + offset
			if land.has_point(at):
				line.append(at)
		if line.size() > 1:
			draw_polyline(line, Color(UiPalette.SEPIA, 0.85), 2.2, true)


## One landmark as a cut-out standing up from the page.
func _draw_popup(landmark: MapLandmark, base: Vector2) -> void:
	var s := popup_size
	# Cast shadow: the silhouette laid flat behind and to the right.
	draw_set_transform_matrix(Transform2D(0.0, Vector2(1.0, -0.32), -0.9, base + Vector2(3, 1)))
	MapSketch.draw_icon(self, landmark.kind, s, MapSketch.SHADOW, MapSketch.SHADOW, 4.0)
	# The paper backing and the sketch itself, standing.
	draw_set_transform(base)
	MapSketch.draw_icon(
		self, landmark.kind, s, PARCHMENT.lightened(0.3), PARCHMENT.lightened(0.3), 6.0
	)
	MapSketch.draw_icon(self, landmark.kind, s, UiPalette.SEPIA, PARCHMENT.lightened(0.2), 1.3)
	draw_set_transform(Vector2.ZERO)
	# Fold line where the cut-out leaves the page, with two hinge tabs.
	var half := s * 0.62
	draw_line(
		base + Vector2(-half, 1.5),
		base + Vector2(half, 1.5),
		Color(UiPalette.SEPIA, 0.55),
		1.2,
		true
	)
	for side: float in [-1.0, 1.0]:
		var corner := base + Vector2(side * half, 1.5)
		draw_line(corner, corner + Vector2(side * 4.0, 5.0), Color(UiPalette.SEPIA, 0.4), 1.0, true)
	_hotspots.append(
		{
			"rect": Rect2(base - Vector2(half, s), Vector2(half * 2.0, s + 4.0)),
			"key": landmark.tooltip_key()
		}
	)


func _draw_frame(rect: Rect2) -> void:
	var ink := Color(UiPalette.SEPIA, 0.8)
	draw_rect(rect, ink, false, 1.6)
	draw_rect(rect.grow(-5.0), Color(UiPalette.SEPIA, 0.45), false, 0.8)
	var corners := [
		[rect.position, Vector2(1, 1)],
		[Vector2(rect.end.x, rect.position.y), Vector2(-1, 1)],
		[Vector2(rect.position.x, rect.end.y), Vector2(1, -1)],
		[rect.end, Vector2(-1, -1)],
	]
	for corner: Array in corners:
		_draw_vine(corner[0], corner[1])


## A margin vine growing from a corner along both edges of the frame.
func _draw_vine(corner: Vector2, inward: Vector2) -> void:
	var ink := Color(UiPalette.SEPIA, 0.7)
	var gold := Color(UiPalette.GOLD.darkened(0.15), 0.85)
	for axis: Vector2 in [Vector2(inward.x, 0), Vector2(0, inward.y)]:
		var across := Vector2(inward.x, inward.y) - axis
		var points := PackedVector2Array()
		for i in 25:
			var t := float(i) / 24.0
			var along := axis * t * 120.0
			points.append(corner + across * (9.0 + 4.0 * sin(t * TAU * 2.0)) + along)
		draw_polyline(points, ink, 1.2, true)
		for i in range(3, 24, 5):
			var at := points[i]
			var flip := 1.0 if (i / 5) % 2 == 0 else -1.0
			var leaf_dir := (axis * 0.6 + across * flip).normalized()
			_draw_leaf(at, leaf_dir, 7.0, ink)
	draw_arc(corner + inward * 16.0, 7.0, 0.0, TAU * 0.8, 16, gold, 1.4, true)
	draw_arc(corner + inward * 16.0, 3.0, 0.0, TAU * 0.7, 10, gold, 1.0, true)


func _draw_leaf(at: Vector2, dir: Vector2, length: float, ink: Color) -> void:
	var side := dir.orthogonal() * length * 0.32
	var tip := at + dir * length
	var mid := at + dir * length * 0.5
	var leaf := PackedVector2Array([at, mid + side, tip, mid - side])
	draw_colored_polygon(leaf, Color(0.52, 0.56, 0.36, 0.5))
	var closed := leaf.duplicate()
	closed.append(at)
	draw_polyline(closed, ink, 0.8, true)


## The compass rose: four long pen nibs to the cardinal points, four short
## ones between them, a gold boss in the middle.
func _draw_compass(centre: Vector2, radius: float) -> void:
	draw_arc(centre, radius * 0.55, 0.0, TAU, 32, Color(UiPalette.SEPIA, 0.6), 1.0, true)
	for k in 4:
		var dir := Vector2.UP.rotated(PI * 0.25 + k * PI * 0.5)
		MapSketch.draw_nib(
			self, centre + dir * radius * 0.62, dir, radius * 0.5, radius * 0.11, UiPalette.SEPIA
		)
	for dir: Vector2 in [Vector2.UP, Vector2.RIGHT, Vector2.DOWN, Vector2.LEFT]:
		var length := radius * (1.0 if dir == Vector2.UP else 0.85)
		MapSketch.draw_nib(
			self, centre + dir * length, dir, length * 0.82, radius * 0.14, UiPalette.SEPIA
		)
	draw_circle(centre, radius * 0.12, UiPalette.GOLD, true, -1.0, true)
	draw_circle(centre, radius * 0.12, UiPalette.SEPIA, false, 1.0, true)


func _draw_creatures() -> void:
	var x := frame + 14.0 + creature_size * 0.4
	var y := size.y - frame - 16.0
	for data in _creatures:
		draw_set_transform(Vector2(x, y))
		MapSketch.draw_creature(
			self, data.size, creature_size, UiPalette.SEPIA, PARCHMENT.lightened(0.15)
		)
		draw_set_transform(Vector2.ZERO)
		var rect := Rect2(
			Vector2(x - creature_size * 0.5, y - creature_size), Vector2.ONE * creature_size
		)
		_hotspots.append({"rect": rect, "text": data.display_name})
		y -= creature_size * 1.35
