## Small plants built in code for the scatter: a leafy shrub and a clump of flowers. They are
## painted by the wind shader from base to tip, so they carry no texture and no vertex colour.
class_name PlantMeshes
extends RefCounted

const SHRUB_LEAVES := 90
const FLOWER_STEMS := 7
const PETALS := 6
## Angle between two leaves that never lines them up (golden angle, radians).
const GOLDEN := 2.39996


## A round shrub about 1 m wide and 0.8 m tall: pointed leaf sprays over a dome.
static func shrub() -> Mesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in SHRUB_LEAVES:
		var level := (i + 0.5) / SHRUB_LEAVES
		var turn := GOLDEN * i
		var ring := sqrt(1.0 - level * level)
		var out := Vector3(cos(turn) * ring, level, sin(turn) * ring)
		var shell := 0.62 + 0.38 * float((i * 7) % 11) / 10.0
		var root := Vector3(out.x * 0.42, out.y * 0.55, out.z * 0.42) * shell
		var side := out.cross(Vector3.UP).normalized() * 0.06
		var middle := root + out * 0.1 + Vector3.UP * 0.04
		var tip := root + out * 0.2 + Vector3.UP * 0.12
		surface.set_normal((out + Vector3.UP * 0.4).normalized())
		for point: Vector3 in [root, middle + side, tip, root, tip, middle - side]:
			surface.add_vertex(point)
	return surface.commit()


## A clump of thin stems up to 0.6 m tall, each with a small open flower at the top.
static func flowers() -> Mesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in FLOWER_STEMS:
		var turn := GOLDEN * i
		var out := Vector3(cos(turn), 0.0, sin(turn))
		var root := out * 0.05 * (i % 3)
		var head := out * (0.08 + 0.05 * (i % 4)) + Vector3.UP * (0.6 - 0.035 * ((i * 3) % 5))
		var side := Vector3(-out.z, 0.0, out.x) * 0.008
		surface.set_normal((Vector3.UP + out * 0.5).normalized())
		for point: Vector3 in [root - side, root + side, head]:
			surface.add_vertex(point)
		_add_flower(surface, head, (Vector3.UP + out * 0.7).normalized())
	return surface.commit()


static func _add_flower(surface: SurfaceTool, head: Vector3, facing: Vector3) -> void:
	var across := facing.cross(Vector3.RIGHT).normalized()
	var beside := facing.cross(across)
	for i in PETALS:
		var a := TAU * i / PETALS
		var b := a + TAU / PETALS * 0.8
		surface.add_vertex(head)
		surface.add_vertex(head + (across * cos(a) + beside * sin(a)) * 0.055 + facing * 0.012)
		surface.add_vertex(head + (across * cos(b) + beside * sin(b)) * 0.055 + facing * 0.012)
