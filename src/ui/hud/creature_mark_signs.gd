## A blot of colour over every creature marked by a colour ball that Wren can
## see (armi-oggetti-valuta.md, 7: "marca a vista per 10 minuti"). Hidden when
## something solid stands in between; the minimap shows it anyway.
class_name CreatureMarkSigns
extends Control

const WORLD_MASK := 1

## Farthest distance (m) at which the sign is drawn.
@export var sight_range: float = 80.0
@export var sign_radius: float = 11.0
## Metres above the lock-on point.
@export var lift: float = 1.3

var _seen: Array[Dictionary] = []


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)


func _physics_process(_delta: float) -> void:
	var before := _seen.size()
	_seen = seen_marks()
	if before > 0 or not _seen.is_empty():
		queue_redraw()


## Marks in view now: {at, colour, fade, seed}.
func seen_marks() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return out
	for mark in CreatureMark.on_map(get_tree()):
		var point := mark.point()
		var distance := camera.global_position.distance_to(point)
		if distance > sight_range or not camera.is_position_in_frustum(point):
			continue
		if _is_covered(camera, point, mark):
			continue
		var at := camera.unproject_position(point + Vector3.UP * lift)
		var fade := clampf(mark.time_left / CreatureMark.FADE_TIME, 0.0, 1.0)
		out.append({"at": at, "colour": mark.ammo.colour, "fade": fade})
	return out


func _is_covered(camera: Camera3D, point: Vector3, mark: CreatureMark) -> bool:
	var query := PhysicsRayQueryParameters3D.create(camera.global_position, point, WORLD_MASK)
	var body := mark.get_parent() as CollisionObject3D
	if body != null:
		query.exclude = [body.get_rid()]
	return not camera.get_world_3d().direct_space_state.intersect_ray(query).is_empty()


func _draw() -> void:
	for sign in _seen:
		var fade: float = sign["fade"]
		MapSketch.draw_mark(self, sign["at"], sign_radius, Color(sign["colour"], fade))
