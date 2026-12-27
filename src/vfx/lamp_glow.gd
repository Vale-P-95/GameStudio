## What lit lamps show: a painted flame behind the glass, a shaped halo and, at night, a few
## moths (assets/art/shaders/lamp_glow.gdshader). All the lamps of one owner share one draw and
## no light: the owner keeps its OmniLight3D and makes it waver with [method flicker].
class_name LampGlow
extends MultiMeshInstance3D

const SHADER := "res://assets/art/shaders/lamp_glow.gdshader"
## Kit pieces with a glass to fill: height of its middle over the foot (m) and half size (m),
## measured on the glow faces of the models. "out" is how far the glass hangs in front of the
## post (m, along the +Z of the piece); a lantern on top of its post has none.
const GLASS := {
	"hold_street_lamp": {"height": 3.12, "half": Vector2(0.22, 0.26)},
	"forest_lantern_post": {"height": 1.89, "half": Vector2(0.142, 0.18)},
	"marsh_lamp_post": {"height": 2.125, "half": Vector2(0.135, 0.125), "out": 0.55},
	"floe_ice_lantern": {"height": 0.5, "half": Vector2(0.16, 0.28)},
	"floe_hide_lantern": {"height": 0.4, "half": Vector2(0.14, 0.22)},
}
const MOTHS := 3
const HALO_RADIUS := 0.8
## Room around a lamp that the vertex shader may draw in (m).
const BOUNDS := 1.5


## Where the glass of the piece `kind` is, from the foot of a piece turned by `yaw` degrees.
static func glass_offset(kind: String, yaw: float) -> Vector3:
	var glass: Dictionary = GLASS[kind]
	var hung := Vector3(0.0, float(glass["height"]), float(glass.get("out", 0.0)))
	return Basis(Vector3.UP, deg_to_rad(yaw)) * hung


## One draw for all `lamps`, each a Dictionary made by [method lamp].
static func create(lamps: Array[Dictionary]) -> LampGlow:
	var glow := LampGlow.new()
	glow.name = "LampGlow"
	var paint := ShaderMaterial.new()
	paint.shader = load(SHADER)
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true
	many.use_custom_data = true
	many.mesh = _cards()
	many.instance_count = lamps.size()
	for i in lamps.size():
		var spec := lamps[i]
		var half: Vector2 = spec["half"]
		var reach: float = spec["halo"]
		var colour: Color = spec["colour"]
		colour.a = 1.0 if spec["flame"] else 0.0
		many.set_instance_transform(i, Transform3D(Basis.IDENTITY, spec["at"]))
		many.set_instance_color(i, colour)
		many.set_instance_custom_data(
			i, Color(half.x, half.y, float(spec["seed"]), -reach if spec["moths"] else reach)
		)
	glow.multimesh = many
	glow.material_override = paint
	glow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return glow


## Describes one lamp whose glass is centred on `at` (in the space of the glow).
static func lamp(
	at: Vector3,
	colour: Color,
	half: Vector2,
	noise_seed: int,
	flame := true,
	moths := false,
	halo := HALO_RADIUS
) -> Dictionary:
	return {
		"at": at,
		"colour": colour,
		"half": half,
		"seed": noise_seed,
		"flame": flame,
		"moths": moths,
		"halo": halo,
	}


## Share of its energy that a lamp gives at `time` seconds, about 1: a slow breath and a quick
## shiver, the same for the same seed. The shader repeats it for the glass.
static func flicker(time: float, noise_seed: int) -> float:
	var slow := FlickerLight.value_noise(time * 1.7, noise_seed) - 0.5
	var quick := FlickerLight.value_noise(time * 7.5, noise_seed + 101) - 0.5
	return 1.0 + slow * 0.16 + quick * 0.09


## The time of the owner and how dark it is (0 high sun, 1 night).
func tick(time: float, night: float) -> void:
	var paint := material_override as ShaderMaterial
	paint.set_shader_parameter(&"clock", time)
	paint.set_shader_parameter(&"night", night)


## Halo, flame and moths as quads on the spot: the shader places them. UV2.x says which is which.
static func _cards() -> ArrayMesh:
	var points := PackedVector3Array()
	var kinds := PackedVector2Array()
	var indices := PackedInt32Array()
	for part in 2 + MOTHS:
		var first := points.size()
		for corner: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
			points.append(Vector3(corner.x, corner.y, 0.0))
			kinds.append(Vector2(part, 0.0))
		for k: int in [0, 1, 2, 0, 2, 3]:
			indices.append(first + k)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_TEX_UV2] = kinds
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	mesh.custom_aabb = AABB(-Vector3.ONE * BOUNDS, Vector3.ONE * BOUNDS * 2.0)
	return mesh
