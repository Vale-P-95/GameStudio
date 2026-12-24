## The ground around the viewer feels who walks on it: grass opens where Wren or a creature
## passes, stays trodden for a while and swings back; a wing beat or a heavy blow runs through the
## meadow as a ring. One small compute shader on the graphics card, whatever the number of blades
## (God of War and Horizon do it this way; Godot has nothing like it).
##
## Usage: add the node, `touch(body, radius)` for every body, `dress(material)` for every grass
## material, `gust(...)` for the blows.
class_name TouchField
extends Node

const SHADER := preload("res://src/rendering/touch_field.glsl")
const SIDE := 256
const MOST_BODIES := 16
const MOST_GUSTS := 8
const GUST_SPEED := 14.0
const PUSH_BYTES := 48
## The two lines of the grass shader this file works on.
const HEAD_LINE := "void vertex() {"
const LIFT_LINE := "		if (floats > 0.0) {"
const HEAD := """// Set by TouchField. The window is its centre and half its width: 0 means no
// field.
uniform sampler2D touch_map : filter_linear, repeat_enable, hint_default_black;
uniform vec4 touch_window = vec4(0.0);
uniform float trodden_shade : hint_range(0.0, 1.0) = 0.45;

"""
const LEAN := """		if (touch_window.z > 0.0) {
			// The whole blade feels what its foot feels, or its corners would be torn apart.
			vec2 foot = (MODEL_MATRIX * vec4(UV.x, 0.0, UV.y, 1.0)).xz;
			vec2 from_centre = abs(foot - touch_window.xy) / touch_window.z;
			float felt = 1.0 - smoothstep(0.8, 0.97, max(from_centre.x, from_centre.y));
			if (felt > 0.0) {
				vec2 lean = textureLod(touch_map, foot / (touch_window.z * 2.0), 0.0).xy * felt;
				// Each blade gives way a little more or less than the next one.
				lean *= 0.82 + 0.3 * fract(v_tone * 5.0);
				float bent = min(length(lean), 0.97);
				float tall = max(rest.y - root.y, 0.0) * shown;
				float curve = mix(0.8, 1.0, v_height);
				world.xz = mix(world.xz, rest.xz, bent * 0.6) + lean * tall * curve;
				world.y -= tall * bent * bent * 0.95 * curve;
				// A blade that lies down shows its side and lets the shade of the meadow through.
				v_patch *= 1.0 - trodden_shade * bent;
			}
		}
"""

## Width of the ground that feels (m).
@export var span := 40.0
## How fast the blades swing (1/s²) and how soon they stop (1/s).
@export var stiffness := 95.0
@export var damping := 3.2
## Seconds for trodden grass to stand up again.
@export var recovery := 14.0

var _bodies: Array[Dictionary] = []
var _gusts: Array[Dictionary] = []
var _materials: Array[ShaderMaterial] = []
var _picture := Texture2DRD.new()
var _centre := Vector2.ZERO
var _blank := true
var _quiet := 0.0
var _shader := RID()
var _pipeline := RID()
var _lean := RID()
var _speed := RID()
var _touches := RID()
var _set := RID()


func _ready() -> void:
	RenderingServer.call_on_render_thread(_prepare)


func _exit_tree() -> void:
	for material in _materials:
		material.set_shader_parameter("touch_window", Vector4.ZERO)
	RenderingServer.call_on_render_thread(_release)


## `body` parts the grass within `radius` metres. `weight` 0..1 is how trodden it leaves it.
func touch(body: Node3D, radius: float, weight := 0.95) -> void:
	_bodies.append({"node": body, "radius": radius, "weight": weight, "at": body.global_position})


func forget(body: Node3D) -> void:
	_bodies = _bodies.filter(func(entry: Dictionary) -> bool: return entry["node"] != body)


## A ring of air that leaves `at` and dies at `reach` metres. `force` 1 is a wing beat.
func gust(at: Vector3, reach: float, force := 1.0) -> void:
	if _gusts.size() >= MOST_GUSTS:
		_gusts.pop_front()
	_gusts.append({"at": Vector2(at.x, at.z), "reach": reach, "force": force, "age": 0.0})
	_quiet = 0.0


## Lets a grass material read the field. The shader is written again only the first time.
func dress(material: ShaderMaterial) -> bool:
	if not material.shader.code.contains("uniform sampler2D touch_map"):
		var code := with_touch(material.shader.code)
		if code == material.shader.code:
			push_warning("TouchField: the grass shader changed, it will not feel anything")
			return false
		var shader := Shader.new()
		shader.code = code
		var kept := {}
		for uniform: Dictionary in material.shader.get_shader_uniform_list():
			kept[uniform["name"]] = material.get_shader_parameter(uniform["name"])
		material.shader = shader
		for key: String in kept:
			if kept[key] != null:
				material.set_shader_parameter(key, kept[key])
	material.set_shader_parameter("touch_map", _picture)
	_materials.append(material)
	return true


## The grass shader with the lines that read the field, or the same code if it has changed.
static func with_touch(code: String) -> String:
	if not code.contains(HEAD_LINE) or not code.contains(LIFT_LINE):
		return code
	return code.replace(HEAD_LINE, HEAD + HEAD_LINE).replace(LIFT_LINE, LEAN + LIFT_LINE)


## Bodies and gusts as the shader reads them, always the same length.
static func packed(
	bodies: Array[PackedFloat32Array], gusts: Array[PackedFloat32Array]
) -> PackedByteArray:
	var numbers := PackedFloat32Array()
	for i in MOST_BODIES:
		numbers.append_array(bodies[i] if i < bodies.size() else _zeros())
	for i in MOST_GUSTS:
		numbers.append_array(gusts[i] if i < gusts.size() else _zeros())
	return numbers.to_byte_array()


static func _zeros() -> PackedFloat32Array:
	var out := PackedFloat32Array()
	out.resize(8)
	return out


func _process(delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null or delta <= 0.0:
		return
	# The field sits in front of the camera, where the grass is seen.
	var ahead := -camera.global_basis.z
	var wanted := Vector2(camera.global_position.x, camera.global_position.z)
	wanted += Vector2(ahead.x, ahead.z).limit_length(1.0) * span * 0.25
	var before := _centre
	_centre = wanted.snapped(Vector2.ONE * span / SIDE)
	var bodies := _packed_bodies()
	var gusts := _packed_gusts(delta)
	_quiet = 0.0 if not bodies.is_empty() or not gusts.is_empty() else _quiet + delta
	for material in _materials:
		material.set_shader_parameter(
			"touch_window", Vector4(_centre.x, _centre.y, span * 0.5, 0.0)
		)
	# Nothing moves any more: the last picture holds.
	if _quiet > recovery * 4.0 and before == _centre and not _blank:
		return
	var order := PackedFloat32Array([_centre.x, _centre.y, before.x, before.y, span, delta])
	var bytes := order.to_byte_array()
	bytes.append_array(PackedInt32Array([bodies.size(), gusts.size()]).to_byte_array())
	bytes.append_array(PackedFloat32Array([stiffness, damping, recovery]).to_byte_array())
	bytes.append_array(PackedInt32Array([1 if _blank else 0]).to_byte_array())
	_blank = false
	RenderingServer.call_on_render_thread(_step.bind(bytes, packed(bodies, gusts)))


func _packed_bodies() -> Array[PackedFloat32Array]:
	var out: Array[PackedFloat32Array] = []
	_bodies = _bodies.filter(func(e: Dictionary) -> bool: return is_instance_valid(e["node"]))
	for entry in _bodies:
		var at: Vector3 = entry["node"].global_position
		var was: Vector3 = entry["at"]
		entry["at"] = at
		if was.distance_to(at) > 3.0:  # carried elsewhere, not walked
			was = at
		var walker := entry["node"] as CharacterBody3D
		if walker != null and not walker.is_on_floor():
			continue
		if out.size() < MOST_BODIES and Vector2(at.x, at.z).distance_to(_centre) < span:
			out.append(
				PackedFloat32Array(
					[was.x, was.z, at.x, at.z, entry["radius"], entry["weight"], 0.0, 0.0]
				)
			)
	return out


func _packed_gusts(delta: float) -> Array[PackedFloat32Array]:
	var out: Array[PackedFloat32Array] = []
	for entry in _gusts:
		entry["age"] += delta
	_gusts = _gusts.filter(
		func(e: Dictionary) -> bool: return e["age"] * GUST_SPEED < float(e["reach"])
	)
	for entry in _gusts:
		var front: float = entry["age"] * GUST_SPEED
		var left := 1.0 - front / float(entry["reach"])
		var at: Vector2 = entry["at"]
		out.append(
			PackedFloat32Array(
				[at.x, at.y, front, 1.3, entry["force"] * 90.0 * left, 0.0, 0.0, 0.0]
			)
		)
	return out


# Everything below runs on the render thread.


func _prepare() -> void:
	var rd := RenderingServer.get_rendering_device()
	if rd == null:
		return
	_shader = rd.shader_create_from_spirv(SHADER.get_spirv())
	_pipeline = rd.compute_pipeline_create(_shader)
	_lean = _map(rd, RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT)
	_speed = _map(rd, RenderingDevice.DATA_FORMAT_R16G16_SFLOAT)
	var empty := packed([], [])
	_touches = rd.storage_buffer_create(empty.size(), empty)
	_set = (
		rd
		. uniform_set_create(
			[
				_uniform(RenderingDevice.UNIFORM_TYPE_IMAGE, 0, _lean),
				_uniform(RenderingDevice.UNIFORM_TYPE_IMAGE, 1, _speed),
				_uniform(RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER, 2, _touches),
			],
			_shader,
			0
		)
	)
	_picture.texture_rd_rid = _lean


func _step(order: PackedByteArray, touches: PackedByteArray) -> void:
	if not _set.is_valid():
		return
	var rd := RenderingServer.get_rendering_device()
	rd.buffer_update(_touches, 0, touches.size(), touches)
	var list := rd.compute_list_begin()
	rd.compute_list_bind_compute_pipeline(list, _pipeline)
	rd.compute_list_bind_uniform_set(list, _set, 0)
	rd.compute_list_set_push_constant(list, order, order.size())
	rd.compute_list_dispatch(list, SIDE / 8, SIDE / 8, 1)
	rd.compute_list_end()


func _release() -> void:
	_picture.texture_rd_rid = RID()
	var rd := RenderingServer.get_rendering_device()
	if rd == null:
		return
	for thing: RID in [_set, _touches, _lean, _speed, _pipeline, _shader]:
		if thing.is_valid():
			rd.free_rid(thing)
	_set = RID()


func _map(rd: RenderingDevice, format: RenderingDevice.DataFormat) -> RID:
	var description := RDTextureFormat.new()
	description.width = SIDE
	description.height = SIDE
	description.format = format
	description.usage_bits = (
		RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
		| RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
	)
	return rd.texture_create(description, RDTextureView.new())


func _uniform(kind: RenderingDevice.UniformType, binding: int, thing: RID) -> RDUniform:
	var out := RDUniform.new()
	out.uniform_type = kind
	out.binding = binding
	out.add_id(thing)
	return out
