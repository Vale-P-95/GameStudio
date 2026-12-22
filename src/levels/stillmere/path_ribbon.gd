## A flat ribbon along a line: paths of the lands without a painted ground, and the water of rivers.
class_name PathRibbon
extends RefCounted


static func build(points: PackedVector3Array, width: float, color: Color) -> MeshInstance3D:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for i in points.size():
		var tangent := (
			(points[mini(i + 1, points.size() - 1)] - points[maxi(i - 1, 0)]).normalized()
		)
		var side := tangent.cross(Vector3.UP).normalized() * width * 0.5
		surface.set_normal(Vector3.UP)
		surface.set_uv(Vector2(0.0, float(i)))
		surface.add_vertex(points[i] - side)
		surface.set_normal(Vector3.UP)
		surface.set_uv(Vector2(1.0, float(i)))
		surface.add_vertex(points[i] + side)
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	var instance := MeshInstance3D.new()
	instance.name = "Ribbon"
	instance.mesh = surface.commit()
	instance.material_override = material
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return instance
