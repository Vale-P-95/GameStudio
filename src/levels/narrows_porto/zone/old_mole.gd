## The old mole in its finished look (D-132, D-136): what is still, as any finished corner, and the
## two things that follow the sea. The boulders slung between barrels, waiting to close the breach,
## ride the waves and the tide on their hawsers; the swell wrack on the edges glows by night where a
## wave moves it.
##
## The model comes from tools/blender/narrows_porto/zone/molo.py.
class_name OldMole
extends FinishedCorner

const FLOAT := "Galleggiante"
const HAWSER := "Gomena"
const WRACK := "Alghe"
## What of a float stops a body: the barrels and the beams over them (m, from the still water).
const DECK := Vector3(3.0, 0.95, 1.95)
const DECK_MIDDLE := 0.02
## Half of its length, which the sea pushes as one thing (m).
const REACH := 1.3
## Where the hawser is made fast on the float, from its middle (m).
const CLEAT := Vector3(0.0, 0.52, 0.62)

## The sea that carries them.
@export var sea: HarbourSea
## Tells the night: the moon takes the place of the sun and stands higher than dusk() looks for.
@export var clock: DayNightCycle
## Where each float lies (x, z), its turn (degrees), and the ring in the wall its hawser runs to.
@export var berths := PackedVector3Array()
@export var rings := PackedVector3Array()

var _floats: Array[Node3D] = []
var _hawsers: Array[Node3D] = []
var _wrack: ShaderMaterial
var _night := -1.0


func _ready() -> void:
	super()
	for i in berths.size():
		_launch(i)
	var drawn := find_child(WRACK, true, false) as MeshInstance3D
	_wrack = drawn.get_surface_override_material(0)
	set_process(true)


func _process(delta: float) -> void:
	if sun != null:
		super(delta)
	if clock != null:
		_light_wrack(DayNightCycle.night_amount(clock.time_of_day))
	for i in _hawsers.size():
		_hawsers[i].transform = hawser_pose(rings[i], _floats[i].global_transform * _cleat(i))


## The sea is built after its places: its map is told to the wrack when there is one.
func _light_wrack(night: float) -> void:
	if sea == null or sea.chart == null or is_equal_approx(night, _night):
		return
	if _night < 0.0:
		sea.tell(_wrack)
	_night = night
	_wrack.set_shader_parameter(&"notte", night)


## The things afloat.
func floats() -> Array[Node3D]:
	return _floats


## Where a hawser one metre long, hanging along +Z, has to be to go from `ring` to `cleat`.
static func hawser_pose(ring: Vector3, cleat: Vector3) -> Transform3D:
	var way := cleat - ring
	var turn := Basis.looking_at(-way.normalized(), Vector3.UP)
	return Transform3D(turn * Basis.from_scale(Vector3(1.0, 1.0, way.length())), ring)


func _launch(i: int) -> void:
	var afloat := Node3D.new()
	afloat.name = "Float%d" % i
	add_child(afloat)
	afloat.position = Vector3(berths[i].x, sea.level if sea != null else 0.0, berths[i].y)
	var turned := AnimatableBody3D.new()
	turned.rotation_degrees.y = berths[i].z
	afloat.add_child(turned)
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = DECK
	shape.shape = box
	shape.position.y = DECK_MIDDLE
	turned.add_child(shape)
	for drawn in find_children("*%s%d" % [FLOAT, i], "MeshInstance3D", true, false):
		drawn.reparent(turned, false)
	_floats.append(afloat)
	if sea != null:
		sea.carry(afloat, REACH, 0.0)
	var hawser := Node3D.new()
	hawser.name = "Hawser%d" % i
	add_child(hawser)
	for drawn in find_children("*" + HAWSER, "MeshInstance3D", true, false):
		if drawn.get_parent() is not Node3D or drawn.get_parent().name.begins_with("Hawser"):
			continue
		hawser.add_child(drawn.duplicate())
		if i == berths.size() - 1:
			drawn.hide()
	_hawsers.append(hawser)


## The side of the float that looks at its ring.
func _cleat(i: int) -> Vector3:
	var at := Basis(Vector3.UP, deg_to_rad(berths[i].z))
	var toward := rings[i] - _floats[i].position
	var side := signf((at.inverse() * toward).z)
	return at * (CLEAT * Vector3(1.0, 1.0, side))
