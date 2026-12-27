class_name ArenaRing
extends MeshInstance3D
## Thin unshaded ring that shows the footprint of an arena in a blockout; no collision.


func _init(pos: Vector3, radius: float, color: Color) -> void:
	var ring := TorusMesh.new()
	ring.inner_radius = radius - 0.4
	ring.outer_radius = radius
	ring.rings = 48
	ring.ring_segments = 4
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	name = "ArenaRing"
	mesh = ring
	material_override = material
	position = pos + Vector3(0.0, 0.3, 0.0)
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
