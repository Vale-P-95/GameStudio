## The beam that a low sun sends through the sea arch, over the water and up to the quay: a painted
## shaft, the same as in the woods, laid along the light. It is there only for the few minutes when
## the sun stands in line with the tunnel, and costs one additive mesh.
class_name ArchBeam
extends MeshInstance3D

const SHAFT := preload("res://assets/art/shaders/storybook_light_shaft.gdshader")

## The sun whose light comes through.
@export var sun: DirectionalLight3D
## Middle of the mouth of the tunnel toward the sea, at the height of the water (m).
@export var mouth := Vector3(-25.0, -0.3, -62.0)
## Way out of the tunnel toward the sun, on the ground (x, z).
@export var axis := Vector2(-8.5, -17.0)
## Half width and height of the tunnel, and how far the beam gets (m).
@export var opening := Vector2(5.0, 10.0)
@export var reach := 85.0
## The beam is whole within the first angle from the axis and gone at the second (degrees).
@export var spread := Vector2(4.0, 16.0)
@export var strength := 0.5


func _ready() -> void:
	var tube := CylinderMesh.new()
	tube.top_radius = 1.0
	tube.bottom_radius = 1.0
	tube.height = 1.0
	tube.cap_top = false
	tube.cap_bottom = false
	tube.radial_segments = 32
	mesh = tube
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var paint := ShaderMaterial.new()
	paint.shader = SHAFT
	paint.set_shader_parameter(&"edge_softness", 2.0)
	paint.set_shader_parameter(&"near_fade", 5.0)
	paint.set_shader_parameter(
		&"shaft_noise", StorybookAtmosphere.noise_texture(128, 5.0, 3, 71, false)
	)
	material_override = paint


func _process(_delta: float) -> void:
	var to_light := sun.global_basis.z
	var share := share_through(to_light, axis, opening.y / Vector2(axis).length(), spread)
	visible = share > 0.01 and sun.light_energy > 0.01
	if not visible:
		return
	# The end that fades over a longer way is the one far from the sun.
	var along := -to_light
	var side := along.cross(Vector3.UP).normalized()
	var turned := Basis(side * opening.x, along * reach, side.cross(along) * opening.y)
	global_transform = Transform3D(turned, mouth + along * reach * 0.5)
	var paint := material_override as ShaderMaterial
	paint.set_shader_parameter(&"shaft_color", sun.light_color)
	paint.set_shader_parameter(&"intensity", strength * share)


## How much of the light gets through a tunnel along `way` (x, z): all of it in line with the axis,
## none past the second angle of `edges`, or when the sun stands higher than `slope` lets in.
static func share_through(to_light: Vector3, way: Vector2, slope: float, edges: Vector2) -> float:
	var flat := Vector2(to_light.x, to_light.z)
	if to_light.y <= 0.0 or flat.length() < 0.01:
		return 0.0
	var off := rad_to_deg(absf(flat.angle_to(way)))
	var rise := to_light.y / flat.length()
	return (1.0 - smoothstep(edges.x, edges.y, off)) * (1.0 - smoothstep(slope * 0.4, slope, rise))
