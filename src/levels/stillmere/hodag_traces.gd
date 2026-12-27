## The things the hodag leaves behind, one to see at each place of scene 1.2:
## two stumps gouged by its horns and the vent that reeks. The third trace is
## only a sound: the bellow from the clearing.
class_name HodagTraces
extends Node3D

## Stumps [x, z], turned so that the gouges face the way Wren comes from.
const STUMPS: Array[Vector2] = [Vector2(-384.2, -112.2), Vector2(-380.3, -105.0)]
const VENT := Vector2(-405.0, -153.0)
## A point of the walk from the landing: the gouges look at it.
const FROM := Vector2(-300.0, -40.0)
const REEK := Color(0.72, 0.66, 0.2, 0.34)


## Discs [x, z, radius] that the dressing keeps free, so the traces are seen.
static func footprints() -> Array:
	var discs := [[VENT.x, VENT.y, 3.0]]
	for at in STUMPS:
		discs.append([at.x, at.y, 1.8])
	return discs


## Builds the traces on the ground given by `ground` (Callable(x, z) -> height).
static func create(ground: Callable) -> HodagTraces:
	var traces := HodagTraces.new()
	traces.name = "HodagTraces"
	for at in STUMPS:
		var stump := StillmereLevels.single("marsh_gouged_stump")
		stump.position = Vector3(at.x, ground.call(at.x, at.y), at.y)
		var look := FROM - at
		stump.rotation.y = atan2(look.x, look.y)
		traces.add_child(stump)
	var vent := StillmereLevels.single("marsh_reek_vent")
	vent.position = Vector3(VENT.x, ground.call(VENT.x, VENT.y), VENT.y)
	traces.add_child(vent)
	var reek := _reek()
	reek.position = vent.position + Vector3.UP * 0.3
	traces.add_child(reek)
	return traces


## A slow yellow cloud that drifts off the vent.
static func _reek() -> CPUParticles3D:
	var puff := GradientTexture2D.new()
	puff.fill = GradientTexture2D.FILL_RADIAL
	puff.fill_from = Vector2(0.5, 0.5)
	puff.fill_to = Vector2(0.5, 0.02)
	puff.gradient = Gradient.new()
	puff.gradient.colors = PackedColorArray([Color.WHITE, Color(1.0, 1.0, 1.0, 0.0)])
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	material.billboard_keep_scale = true
	material.vertex_color_use_as_albedo = true
	material.albedo_texture = puff
	var quad := QuadMesh.new()
	quad.size = Vector2(1.1, 1.1)
	quad.material = material
	var fade := Gradient.new()
	fade.offsets = PackedFloat32Array([0.0, 0.2, 1.0])
	fade.colors = PackedColorArray([Color(REEK, 0.0), REEK, Color(REEK, 0.0)])
	var grow := Curve.new()
	grow.add_point(Vector2(0.0, 0.35))
	grow.add_point(Vector2(1.0, 1.6))
	var smoke := CPUParticles3D.new()
	smoke.name = "Reek"
	smoke.mesh = quad
	smoke.amount = 26
	smoke.lifetime = 5.0
	smoke.preprocess = 5.0
	smoke.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	smoke.emission_sphere_radius = 0.25
	smoke.direction = Vector3(0.4, 1.0, 0.2)
	smoke.spread = 18.0
	smoke.gravity = Vector3(0.06, 0.02, 0.0)
	smoke.initial_velocity_min = 0.25
	smoke.initial_velocity_max = 0.55
	smoke.scale_amount_curve = grow
	smoke.color_ramp = fade
	smoke.visibility_range_end = 90.0
	smoke.visibility_range_end_margin = 12.0
	smoke.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	return smoke
