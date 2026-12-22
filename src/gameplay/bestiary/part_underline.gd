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
const SHADER := preload("res://src/shaders/ink_underline.gdshader")
## Width and height of the painted stroke, metres (the art is 460 x 150).
const STROKE_SIZE := Vector2(1.4, 0.456)
## Seconds the pen takes to draw it.
const DRAW_TIME := 0.35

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


## The kit's gold pen stroke under the part, seen through the body.
func _draw_line(part: BreakablePart) -> void:
	if _line != null:
		_line.queue_free()
		_line = null
	if part == null or part.resolve == null:
		return
	var shape := _shape_of(part)
	if shape == null:
		return
	_line = _stroke()
	shape.add_child(_line)
	var material := (_line.mesh as QuadMesh).material as ShaderMaterial
	var reveal := func(value: float) -> void: material.set_shader_parameter(&"reveal", value)
	_line.create_tween().tween_method(reveal, 0.0, 1.0, DRAW_TIME).set_ease(Tween.EASE_OUT)


## The painted stroke below the part, drawn over everything.
func _stroke() -> MeshInstance3D:
	var material := ShaderMaterial.new()
	material.shader = SHADER
	material.set_shader_parameter(&"stroke", UiKit.art("underline_mark"))
	material.set_shader_parameter(&"reveal", 0.0)
	var quad := QuadMesh.new()
	quad.size = STROKE_SIZE
	quad.center_offset = Vector3(0.0, -0.2, 0.0)
	quad.material = material
	var stroke := MeshInstance3D.new()
	stroke.mesh = quad
	stroke.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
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
