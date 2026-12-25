# PROTOTYPE - NOT FOR PRODUCTION
extends SubViewport
## The other way to know the pages: draw a small picture of page numbers and read it back without waiting.
## follow() adds to a mesh a copy with feedback.gdshader on its own layer; the main camera must not see it.
## Example: `feedback.set_up(camera, 8); ... var keys := feedback.take()`

const VtLayout := preload("res://vt_layout.gd")
const SHADER := preload("res://feedback.gdshader")

var layer := 1 << 19  ## Cull layer of the copies; one per feedback view.
var shrink := 8
var last_parse_usec := 0
var frames_waited := 0
var pending := false
var _camera: Camera3D
var _main: Camera3D
var _bytes := PackedByteArray()
var _asked_at := 0
var _levels: Dictionary[int, int] = {}  # Id -> level count.


func set_up(main_camera: Camera3D, screen: Vector2i, shrink_ := 8) -> void:
	_main = main_camera
	shrink = shrink_
	size = screen / shrink
	msaa_3d = Viewport.MSAA_DISABLED
	positional_shadow_atlas_size = 0
	render_target_update_mode = SubViewport.UPDATE_ALWAYS
	_camera = Camera3D.new()
	_camera.cull_mask = layer
	_camera.environment = Environment.new()
	_camera.environment.background_mode = Environment.BG_COLOR
	_camera.environment.background_color = Color.BLACK
	add_child(_camera)
	sync()


func follow(instance: MeshInstance3D, vt_id: int, pages_side: int, uv_scale := Vector2.ONE) -> void:
	_levels[vt_id] = roundi(log(pages_side) / log(2.0)) + 1
	var copy := MeshInstance3D.new()
	copy.mesh = instance.mesh
	copy.layers = layer
	copy.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var material := ShaderMaterial.new()
	material.shader = SHADER
	material.set_shader_parameter("pages_side", float(pages_side))
	material.set_shader_parameter("shrink", float(shrink))
	material.set_shader_parameter("vt_id", vt_id)
	material.set_shader_parameter("uv_scale", uv_scale)
	copy.material_override = material
	instance.add_child(copy)


func sync() -> void:
	_camera.global_transform = _main.global_transform
	_camera.fov = _main.fov
	_camera.near = _main.near
	_camera.far = _main.far


## Starts a readback; the picture arrives some frames later.
func ask() -> void:
	if pending:
		return
	pending = true
	_asked_at = Engine.get_frames_drawn()
	var rid := RenderingServer.texture_get_rd_texture(get_texture().get_rid())
	RenderingServer.get_rendering_device().texture_get_data_async(rid, 0, _received)


func _received(bytes: PackedByteArray) -> void:
	_bytes = bytes
	pending = false
	frames_waited = Engine.get_frames_drawn() - _asked_at


## Pages in the last picture (coarse to fine, ancestors added) with the pixels that want each of them.
func take(with_ancestors := true) -> Dictionary[int, int]:
	return parse(_bytes, with_ancestors)


## Stalls until the picture is here. Checks only.
func take_now(with_ancestors := false) -> Dictionary[int, int]:
	var rid := RenderingServer.texture_get_rd_texture(get_texture().get_rid())
	return parse(RenderingServer.get_rendering_device().texture_get_data(rid, 0), with_ancestors)


func parse(bytes: PackedByteArray, with_ancestors: bool) -> Dictionary[int, int]:
	var start := Time.get_ticks_usec()
	var raw: Dictionary[int, int] = {}
	var previous := 0
	var run := 0
	for texel in bytes.to_int32_array():
		if texel == previous:
			run += 1
			continue
		raw[previous] = raw.get(previous, 0) + run
		previous = texel
		run = 1
	raw[previous] = raw.get(previous, 0) + run
	var pages: Dictionary[int, int] = {}
	for texel in raw:
		var tag := (texel >> 16) & 0xFF
		if tag < 16:
			continue
		var level := tag & 15
		var x := texel & 0xFF
		var y := (texel >> 8) & 0xFF
		var vt := (tag >> 4) - 1
		var key := VtLayout.key(vt, level, x, y)
		pages[key] = pages.get(key, 0) + raw[texel]
		while with_ancestors and level < _levels[vt] - 1:
			level += 1
			x >>= 1
			y >>= 1
			key = VtLayout.key(vt, level, x, y)
			if pages.has(key):
				break
			pages[key] = 0
	last_parse_usec = Time.get_ticks_usec() - start
	return pages
