## The underline (piano del combattimento, A1): hits on one part load it with
## ink until it is underlined in gold; a heavy blow or an aimed stone on it
## then breaks posture much harder and writes the part's line. One part of a
## creature at a time. A child of the creature's ResolveComponent.
class_name PartUnderline
extends Node

## The underlined part changed; null when none is.
signal changed(part: BreakablePart)

const NODE_NAME := ^"PartUnderline"
## Hits to underline a part; one less when its line is already in the book.
const HITS := 3
const HITS_KNOWN := 2
const DURATION := 8.0
## Posture multiplier of the blow that uses the underline.
const POSTURE_BONUS := 2.5

var underlined: BreakablePart = null
var time_left := 0.0

var _hits: Dictionary[BreakablePart, int] = {}
var _line: MeshInstance3D


## The underline of the creature that owns `resolve`, made on first use.
static func of(resolve: ResolveComponent) -> PartUnderline:
	var found := resolve.get_node_or_null(NODE_NAME) as PartUnderline
	if found == null:
		found = PartUnderline.new()
		found.name = "PartUnderline"
		resolve.add_child(found)
	return found


## Counts a hit on `part`, or spends the underline with it.
func struck(part: BreakablePart, info: DamageInfo) -> void:
	if part == underlined:
		if _exploits(info):
			_spend(part, info)
		return
	if underlined != null:
		return
	_hits[part] = _hits.get(part, 0) + 1
	if _hits[part] >= hits_needed(part):
		_set_underlined(part)


## Hits needed for `part` today.
func hits_needed(part: BreakablePart) -> int:
	var known := GameSession.bestiary.has_line(part.creature_id, part.line_id)
	return HITS_KNOWN if known else HITS


## Runs the underline's clock down.
func tick(delta: float) -> void:
	if underlined == null:
		return
	time_left -= delta
	if time_left <= 0.0 or not is_instance_valid(underlined) or underlined.is_broken():
		_set_underlined(null)


func _physics_process(delta: float) -> void:
	tick(delta)


## Heavy blows and aimed stones; the quick stone only interrupts.
static func _exploits(info: DamageInfo) -> bool:
	return info.heavy or (info.ranged and not info.interrupts_charge)


func _spend(part: BreakablePart, info: DamageInfo) -> void:
	_set_underlined(null)
	if part.line_id != &"" and part.creature_id != &"":
		GameSession.bestiary.add_line(part.creature_id, part.line_id)
	# The hit itself still deals its own posture: add only the bonus.
	part.resolve.damage_posture(info.poise_damage * (POSTURE_BONUS - 1.0))


func _set_underlined(part: BreakablePart) -> void:
	underlined = part
	time_left = DURATION if part != null else 0.0
	_hits.clear()
	_draw_line(part)
	changed.emit(part)


## A gold pen stroke under the part, seen through the body.
func _draw_line(part: BreakablePart) -> void:
	if _line != null:
		_line.queue_free()
		_line = null
	if part == null or part.resolve == null:
		return
	var shape := _shape_of(part)
	if shape == null:
		return
	_line = _stroke(Vector2(1.05, 0.13), UiPalette.SEPIA, 0)
	_line.add_child(_stroke(Vector2(0.98, 0.07), UiPalette.GOLD, 1))
	shape.add_child(_line)


## One flat stroke below the part, drawn over everything.
func _stroke(size: Vector2, color: Color, priority: int) -> MeshInstance3D:
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.albedo_color = color
	material.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	material.no_depth_test = true
	material.render_priority = priority
	var quad := QuadMesh.new()
	quad.size = size
	quad.center_offset = Vector3(0.0, -0.45, 0.0)
	quad.material = material
	var stroke := MeshInstance3D.new()
	stroke.mesh = quad
	return stroke


## The collision shape of the hurtbox that stands for `part`.
func _shape_of(part: BreakablePart) -> Node3D:
	var body := part.resolve.get_parent()
	for node in body.find_children("*", "Area3D", true, false):
		var box := node as Hurtbox
		if box != null and box.damageable == part:
			var shapes := box.find_children("*", "CollisionShape3D", false, false)
			return shapes[0] as Node3D if not shapes.is_empty() else box
	return null
