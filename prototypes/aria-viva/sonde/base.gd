## Attrezzi comuni delle sonde: scena minima, calcolo compilato al volo, ricerca dei RID interni.
extends RefCounted



## Terreno, due pilastri, un vetro trasparente, cielo, sole con ombre.
static func scene(root: Window, msaa := false) -> Dictionary:
	if msaa:
		root.msaa_3d = Viewport.MSAA_4X
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-35, 130, 0)
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 60.0
	root.add_child(sun)
	var cam := Camera3D.new()
	cam.position = Vector3(0, 2, 8)
	cam.far = 200.0
	root.add_child(cam)
	_box(root, Vector3(0, -0.5, 0), Vector3(80, 1, 80), Color(0.4, 0.4, 0.4))
	_box(root, Vector3(-3, 3, -4), Vector3(1.5, 6, 1.5), Color(0.6, 0.5, 0.4))
	_box(root, Vector3(1, 3, -8), Vector3(1.5, 6, 1.5), Color(0.6, 0.5, 0.4))
	var glass := _box(root, Vector3(3.2, 2, -2), Vector3(2.5, 3, 0.1), Color(1, 1, 1, 0.5))
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.2, 0.3, 0.5)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color.WHITE
	env.ambient_light_energy = 0.3
	var node := WorldEnvironment.new()
	node.environment = env
	node.compositor = Compositor.new()
	root.add_child(node)
	return {"sun": sun, "cam": cam, "glass": glass, "env": env, "node": node}


static func _box(root: Node, at: Vector3, size: Vector3, colour: Color) -> MeshInstance3D:
	var one := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	var skin := StandardMaterial3D.new()
	skin.albedo_color = colour
	if colour.a < 1.0:
		skin.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mesh.material = skin
	one.mesh = mesh
	one.position = at
	root.add_child(one)
	return one


static func compile(rd: RenderingDevice, code: String) -> RID:
	var source := RDShaderSource.new()
	source.source_compute = code
	var spirv := rd.shader_compile_spirv_from_source(source)
	if spirv.compile_error_compute != "":
		push_error(spirv.compile_error_compute)
	return rd.shader_create_from_spirv(spirv)


static func uniform(type: int, binding: int, ids: Array) -> RDUniform:
	var u := RDUniform.new()
	u.uniform_type = type
	u.binding = binding
	for id: RID in ids:
		u.add_id(id)
	return u


static func run(
	rd: RenderingDevice, shader: RID, pipe: RID, set0: Array[RDUniform], push: PackedByteArray,
	groups: Vector3i
) -> void:
	var list := rd.compute_list_begin()
	rd.compute_list_bind_compute_pipeline(list, pipe)
	rd.compute_list_bind_uniform_set(list, UniformSetCacheRD.get_cache(shader, 0, set0), 0)
	if not push.is_empty():
		rd.compute_list_set_push_constant(list, push, push.size())
	rd.compute_list_dispatch(list, groups.x, groups.y, groups.z)
	rd.compute_list_end()


## Le texture che il motore crea fra open() e close() si trovano per forza di logica: un RID e'
## (contatore globale << 32 | posto libero), e i posti liberi si riusano in ordine inverso.
class Trap:
	const SEATS := 24
	var rd: RenderingDevice
	var seats: Array[int] = []
	var first := 0

	func _init(device: RenderingDevice) -> void:
		rd = device

	func open() -> void:
		seats.clear()
		var made := _make(SEATS)
		for rid in made:
			seats.append(rid.get_id() & 0xffffffff)
		first = made[-1].get_id() >> 32
		made.reverse()
		for rid in made:
			rd.free_rid(rid)

	func close() -> Array[RID]:
		var mark := _make(1)[0]
		var last := mark.get_id() >> 32
		rd.free_rid(mark)
		var found: Array[RID] = []
		for counter in range(first + 1, last):
			for seat in seats:
				var rid := rid_from_int64(counter << 32 | seat)
				if rd.texture_is_valid(rid):
					found.append(rid)
		return found

	func _make(count: int) -> Array[RID]:
		var form := RDTextureFormat.new()
		form.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
		form.width = 1
		form.height = 1
		var made: Array[RID] = []
		for i in count:
			made.append(rd.texture_create(form, RDTextureView.new()))
		return made
