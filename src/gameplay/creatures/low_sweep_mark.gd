## The tell of a low sweep (piano B1): a red-ink line on the ground around the
## creature while the sweep winds up. It says "jump".
class_name LowSweepMark
extends MeshInstance3D

## Longest radius drawn: far sweeps keep a readable ring near the body.
const MAX_RADIUS := 6.0
const WIDTH := 0.18

var _creature: Creature


func _ready() -> void:
	_creature = get_parent() as Creature
	name = "LowSweepMark"
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.albedo_color = Creature.TELEGRAPH_DODGE
	var ring := TorusMesh.new()
	ring.outer_radius = 1.0
	ring.inner_radius = 0.9
	ring.material = material
	mesh = ring
	_process(0.0)


func _process(_delta: float) -> void:
	visible = _creature != null and _creature.is_low_sweep_telegraphed()
	if not visible:
		return
	var radius := minf(_creature.current_attack.reach, MAX_RADIUS)
	ring_radius(radius)
	position = Vector3(0.0, 0.05, 0.0)


## Sets the ring to `radius` metres, its line always WIDTH wide.
func ring_radius(radius: float) -> void:
	var ring := mesh as TorusMesh
	ring.outer_radius = radius
	ring.inner_radius = radius - WIDTH
	scale = Vector3(1.0, 0.2, 1.0)
