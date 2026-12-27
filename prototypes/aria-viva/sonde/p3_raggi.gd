## Sonda 3: raggi di sole con ombre vere. Legge l'atlante delle ombre del motore (RID trovato),
## rifa' in GDScript le matrici delle quattro cascate, scrive luce+densita' nella storia della
## nebbia (spazio della camera di PRIMA) e riempie i bordi scoperti dal movimento.
## Uso: run.sh p3_raggi.gd -- [mossa] [senzabordo] [confronta]
extends SceneTree
const Base := preload("base.gd")
const CODE := """#version 450
layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;
layout(set = 0, binding = 0) uniform sampler2D atlas;
layout(std430, set = 0, binding = 1) restrict readonly buffer B {
	mat4 cam; mat4 shadow[4]; vec4 splits; vec4 ranges; vec4 sizes; vec4 sunward; vec4 more; mat4 to_prev;
} b;
layout(rgba16f, set = 0, binding = 2) uniform restrict writeonly image3D volume;
layout(r32ui, set = 0, binding = 3) uniform restrict writeonly uimage3D dens;
layout(r32ui, set = 0, binding = 4) uniform restrict writeonly uimage3D emis;
layout(push_constant, std430) uniform P { int kind; float sigma; float length_m; float spread; } p;
float seen(vec3 world, float z) {
	int i = z < b.splits.x ? 0 : z < b.splits.y ? 1 : z < b.splits.z ? 2 : 3;
	if (z > b.splits.w) return 1.0;
	vec3 at = (b.shadow[i] * vec4(world, 1.0)).xyz;
	float depth = textureLod(atlas, at.xy, 0.0).r;
	return at.z + 0.0005 >= depth ? 1.0 : 0.0;
}
float hash(vec3 v) { return fract(sin(dot(v, vec3(12.9898, 78.233, 37.719))) * 43758.5453); }
void main() {
	ivec3 at = ivec3(gl_GlobalInvocationID); ivec3 size = imageSize(volume);
	if (any(greaterThanEqual(at, size))) return;
	vec3 unit = (vec3(at) + 0.5) / vec3(size);
	unit.z = pow(unit.z, p.spread);
	vec3 v = vec3((unit.xy * 2.0 - 1.0) * mix(b.sizes.xy, b.sizes.zw, unit.z), -p.length_m * unit.z);
	v.y = -v.y;
	if (p.kind == 1) { // il motore qui non trova la storia?
		vec3 q = (b.to_prev * vec4(v, 1.0)).xyz;
		q.y = -q.y; q.z /= -p.length_m;
		q.xy = q.xy / mix(b.sizes.xy, b.sizes.zw, q.z) * 0.5 + 0.5;
		q.z = pow(q.z, 1.0 / p.spread);
		if (all(greaterThan(q, vec3(0.0))) && all(lessThan(q, vec3(1.0)))) return;
	}
	vec3 world = (b.cam * vec4(v, 1.0)).xyz;
	float s = p.sigma * exp(-max(world.y, 0.0) * 0.1);
	float mu = dot(normalize(mat3(b.cam) * v), b.sunward.xyz);
	float g = 0.5;
	float phase = (1.0 - g * g) / (12.566 * pow(1.0 + g * g - 2.0 * g * mu, 1.5));
	vec3 light = vec3(1.0, 0.85, 0.6) * 9.0 * phase * seen(world, -v.z) + vec3(0.05, 0.07, 0.11);
	if (p.kind == 0) { imageStore(volume, at, vec4(light * s, s)); return; }
	float n = hash(vec3(at));
	imageStore(dens, at, uvec4(uint(s * 1024.0 + n)));
	uvec3 e = uvec3(light * s * vec3(511.0, 511.0, 255.0) + n);
	imageStore(emis, at, uvec4(e.r << 21 | e.g << 10 | e.b));
}"""


## Le cascate come in renderer_scene_cull.cpp:2146 (4 parti, camera prospettica, un solo sole).
static func cascades(sun: DirectionalLight3D, cam: Transform3D, lens: Camera3D, aspect: float, atlas: float) -> Dictionary:
	var side := atlas / 2.0
	var far := minf(sun.directional_shadow_max_distance, lens.far)
	var cuts: Array[float] = [lens.near]
	for part: float in [sun.directional_shadow_split_1, sun.directional_shadow_split_2, sun.directional_shadow_split_3]:
		cuts.append(lens.near + part * (far - lens.near))
	cuts.append(far)
	var turn := sun.global_basis.orthonormalized()
	var out: Array[Projection] = []
	var ranges := Vector4.ZERO
	for i in 4:
		var from := cuts[i - 1] if i > 0 and sun.directional_shadow_blend_splits else cuts[i]
		var ends: Array[Vector3] = []
		var middle := Vector3.ZERO
		for z: float in [from, cuts[i + 1]]:
			var tall := z * tan(deg_to_rad(lens.fov) * 0.5)
			for x: float in [-1.0, 1.0]:
				for y: float in [-1.0, 1.0]:
					ends.append(cam * Vector3(x * tall * aspect, y * tall, -z))
					middle += ends[-1] / 8.0
		var radius := 0.0
		for end in ends:
			radius = maxf(radius, middle.distance_to(end))
		radius *= side / (side - 2.0)
		var low := turn.z.dot(middle) - radius
		var high := turn.z.dot(middle) + radius + sun.directional_shadow_pancake_size
		var soft := 0.0
		if sun.light_angular_distance > 0.0:
			soft = tan(deg_to_rad(sun.light_angular_distance)) * (high - low)
		var unit := (radius + soft) * 4.0 / side
		var x0 := snappedf(turn.x.dot(middle) - radius - soft, unit)
		var x1 := snappedf(turn.x.dot(middle) + radius + soft, unit)
		var y0 := snappedf(turn.y.dot(middle) - radius - soft, unit)
		var y1 := snappedf(turn.y.dot(middle) + radius + soft, unit)
		var deep := high - low
		ranges[i] = deep
		var place := Vector2(i & 1, i >> 1) * 0.5
		# mondo -> (u, v, profondita'): 1 vicino al sole, 0 in fondo.
		var kx := 0.5 / (x1 - x0)
		var ky := 0.5 / (y1 - y0)
		var kz := 1.0 / deep
		out.append(Projection(
			Vector4(turn.x.x * kx, turn.y.x * ky, turn.z.x * kz, 0),
			Vector4(turn.x.y * kx, turn.y.y * ky, turn.z.y * kz, 0),
			Vector4(turn.x.z * kx, turn.y.z * ky, turn.z.z * kz, 0),
			Vector4(place.x - x0 * kx, place.y - y0 * ky, 1.0 - high * kz, 1)
		))
	return {"maps": out, "splits": Vector4(cuts[1], cuts[2], cuts[3], cuts[4]), "ranges": ranges}


class Head:
	extends CompositorEffect
	var owner: Dictionary
	var fill_edges := true
	var trap: Base.Trap
	var maps := {}
	var last := {}
	var last_cam := Transform3D()
	var shader: RID
	var pipe: RID
	var soft: RID
	var buffer: RID
	var mine: RID
	func _render_callback(_t: int, d: RenderData) -> void:
		var rd := RenderingServer.get_rendering_device()
		var cam := d.get_render_scene_data().get_cam_transform()
		if trap == null:
			shader = Base.compile(rd, CODE)
			pipe = rd.compute_pipeline_create(shader)
			soft = rd.sampler_create(RDSamplerState.new())
			buffer = rd.storage_buffer_create(576)
			trap = Base.Trap.new(rd)
			trap.open()
		elif maps.has("storia"):
			go(rd, 0, last_cam, cam)
			if fill_edges:
				go(rd, 1, cam, cam)
		last_cam = cam
		last = cascades(owner.sun, cam, owner.cam, 640.0 / 360.0, 4096.0)
	func cascades(a: DirectionalLight3D, b: Transform3D, c: Camera3D, e: float, f: float) -> Dictionary:
		return owner.make.call(a, b, c, e, f)
	func go(rd: RenderingDevice, kind: int, cam: Transform3D, now: Transform3D) -> void:
		var f := PackedFloat32Array()
		_mat(f, Projection(cam))
		for m: Projection in last.maps:
			_mat(f, m)
		var c: Camera3D = owner.cam
		var t := tan(deg_to_rad(c.fov) * 0.5)
		var near := Vector2(t * 16.0 / 9.0, t) * c.near
		var end := Vector2(t * 16.0 / 9.0, t) * 64.0
		for v: Vector4 in [last.splits, last.ranges, Vector4(near.x, near.y, end.x, end.y), _v4(owner.sun.global_basis.z), Vector4()]:
			f.append_array([v.x, v.y, v.z, v.w])
		_mat(f, Projection(last_cam.affine_inverse() * now))
		var bytes := f.to_byte_array()
		rd.buffer_update(buffer, 0, bytes.size(), bytes)
		var form := rd.texture_get_format(maps.storia)
		var push := PackedInt32Array([kind]).to_byte_array()
		push.append_array(PackedFloat32Array([0.05, 64.0, 2.0]).to_byte_array())
		var image := RenderingDevice.UNIFORM_TYPE_IMAGE
		Base.run(rd, shader, pipe, [
			Base.uniform(RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE, 0, [soft, maps.ombre]),
			Base.uniform(RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER, 1, [buffer]),
			Base.uniform(image, 2, [maps.storia]), Base.uniform(image, 3, [maps.densita]),
			Base.uniform(image, 4, [maps.emissione]),
		], push, Vector3i(ceili(form.width / 8.0), ceili(form.height / 8.0), form.depth))
	func _v4(v: Vector3) -> Vector4:
		return Vector4(v.x, v.y, v.z, 0)
	func _mat(f: PackedFloat32Array, m: Projection) -> void:
		for i in 4:
			f.append_array([m[i].x, m[i].y, m[i].z, m[i].w])


class Tail:
	extends CompositorEffect
	var head: Head
	func _render_callback(_t: int, _d: RenderData) -> void:
		var rd := RenderingServer.get_rendering_device()
		if not head.maps.is_empty():
			return
		var names := ["densita", "luce_u", "emissione"]
		for rid in head.trap.close():
			var f := rd.texture_get_format(rid)
			if f.texture_type == RenderingDevice.TEXTURE_TYPE_2D and f.width == 4096:
				head.maps["ombre"] = rid
			elif f.format == RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT:
				head.maps[{136: "luce", 265: "storia", 9: "finale"}[f.usage_bits]] = rid
			elif f.format == RenderingDevice.DATA_FORMAT_R32_UINT:
				head.maps[names.pop_front()] = rid
		print(head.maps)
var s: Dictionary
var n := 0
var args: PackedStringArray
func _initialize() -> void:
	args = OS.get_cmdline_user_args()
	s = Base.scene(root)
	s.make = cascades
	for i in 7:
		Base._box(root, Vector3(-9 + i * 3.0, 3, -14), Vector3(1.8, 7, 0.6), Color(0.3, 0.3, 0.3))
	Base._box(root, Vector3(0, 7, -14), Vector3(22, 2.5, 0.6), Color(0.3, 0.3, 0.3))
	s.sun.rotation_degrees = Vector3(-28, 200, 0)
	RenderingServer.environment_set_volumetric_fog_filter_active(false)
	RenderingServer.environment_set_volumetric_fog_volume_size(96, 96)
	var e: Environment = s.env
	e.background_color = Color(0.1, 0.13, 0.2)
	e.volumetric_fog_enabled = true
	e.volumetric_fog_density = 0.0
	e.volumetric_fog_length = 64.0
	e.volumetric_fog_ambient_inject = 0.0
	e.volumetric_fog_temporal_reprojection_amount = 1.0
	var a := Head.new()
	a.owner = s
	a.fill_edges = "senzabordo" not in args
	a.effect_callback_type = CompositorEffect.EFFECT_CALLBACK_TYPE_PRE_OPAQUE
	var b := Tail.new()
	b.head = a
	b.effect_callback_type = CompositorEffect.EFFECT_CALLBACK_TYPE_POST_OPAQUE
	s.node.compositor.compositor_effects = [a, b]
func _process(_d: float) -> bool:
	n += 1
	if "mossa" in args:
		s.cam.position.x = n * 0.3 - 4.0
		s.cam.rotation.y = n * 0.03 - 0.4
	if n < 14:
		return false
	root.get_texture().get_image().save_png("user://p3_%s.png" % "_".join(args))
	return true
