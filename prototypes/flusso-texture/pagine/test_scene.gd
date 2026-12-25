# PROTOTYPE - NOT FOR PRODUCTION
extends Node3D
## Test scene: ground and wall share the 16K texture, the ball has the 4K one. The same meshes can be
## drawn with whole textures (reference) or through the page cache.

const VtLayout := preload("res://vt_layout.gd")
const VtPageFile := preload("res://vt_page_file.gd")
const VtPageTree := preload("res://vt_page_tree.gd")
const VtPool := preload("res://vt_pool.gd")
const VtStreamer := preload("res://vt_streamer.gd")
const VtFeedback := preload("res://vt_feedback.gd")
const VtBlockChain := preload("res://vt_block_chain.gd")
const DATA := "/tmp/vt/data/"
const FORMATS: Array[int] = [
	RenderingDevice.DATA_FORMAT_BC7_UNORM_BLOCK, RenderingDevice.DATA_FORMAT_BC5_UNORM_BLOCK
]

var camera := Camera3D.new()
var items: Array[MeshInstance3D] = []
var item_vt: Array[int] = []  # Index in SOURCES of each item.
var sources: Array = [["wall16k", 16384], ["wall4k", 4096]]
var trees: Array[VtPageTree] = []
var build_msec := 0
var _feedbacks := 0
var _full: Array[Texture2DRD] = []
var _full_rids: Array[RID] = []


func _init() -> void:
	var ground := PlaneMesh.new()
	ground.size = Vector2(16, 16)
	var ball := SphereMesh.new()
	ball.radius = 1.3
	ball.height = 2.6
	_add(ground, Transform3D.IDENTITY, 0)
	_add(ground, Transform3D(Basis(Vector3.RIGHT, PI / 2), Vector3(0, 8, -8)), 0)
	_add(ball, Transform3D(Basis.IDENTITY, Vector3(3.0, 1.3, -2.0)), 1)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-38, 35, 0)
	sun.light_energy = 1.0
	add_child(sun)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color(0.45, 0.55, 0.65)
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color(0.55, 0.62, 0.7)
	world.environment.ambient_light_energy = 0.35
	world.environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	add_child(world)
	camera.fov = 65.0
	camera.cull_mask = 1
	add_child(camera)
	var start := Time.get_ticks_msec()
	for index in items.size():
		var tree := VtPageTree.new()
		var size: int = sources[item_vt[index]][1]
		tree.build(items[index].mesh, 0, VtLayout.new().level_count(size), size)
		trees.append(tree)
	build_msec = Time.get_ticks_msec() - start


func _add(mesh: Mesh, place: Transform3D, vt: int) -> void:
	var item := MeshInstance3D.new()
	item.mesh = mesh
	item.transform = place
	add_child(item)
	items.append(item)
	item_vt.append(vt)


## `define`: "" (sampler of the card), "EXPLICIT_GRAD" or "VT_SHADER_PROBES".
## `skip`: finest levels of the 16K texture to leave out (2 = the same picture at 4K). First call only.
func use_full_textures(define := "", skip := 0) -> void:
	if _full.is_empty():
		_load_full(skip)
	var shader := _variant(preload("res://full_surface.gdshader"), define)
	for index in items.size():
		var material := ShaderMaterial.new()
		material.shader = shader
		material.set_shader_parameter("full_albedo", _full[item_vt[index] * 2])
		material.set_shader_parameter("full_normal", _full[item_vt[index] * 2 + 1])
		items[index].material_override = material


static func _variant(source: Shader, define: String) -> Shader:
	if define.is_empty():
		return source
	var variant := Shader.new()
	variant.code = source.code.replace("//VARIANT", "#define " + define)
	return variant


func full_bytes() -> int:
	var total := 0
	for source: Array in sources:
		total += VtBlockChain.level_start(source[1], 32) * 2
	return total


func _load_full(skip: int) -> void:
	var rd := RenderingServer.get_rendering_device()
	for source: Array in sources:
		for map in 2:
			var dropped := skip if source[1] == 16384 else 0
			var side: int = source[1] >> dropped
			var description := RDTextureFormat.new()
			description.format = FORMATS[map] as RenderingDevice.DataFormat
			description.width = side
			description.height = side
			description.mipmaps = roundi(log(side / 4.0) / log(2.0)) + 1
			description.usage_bits = (
				RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_CAN_UPDATE_BIT
			)
			var path: String = DATA + source[0] + [".bc7", ".bc5"][map]
			var chain := FileAccess.get_file_as_bytes(path).slice(VtBlockChain.level_start(source[1], dropped))
			_full_rids.append(rd.texture_create(description, RDTextureView.new(), [chain]))
			var texture := Texture2DRD.new()
			texture.texture_rd_rid = _full_rids[-1]
			_full.append(texture)


## Opens the page files cut with `layout` and returns a streamer with both textures registered.
func make_streamer(layout: VtLayout, slots: int) -> VtStreamer:
	var streamer := VtStreamer.new(VtPool.new(layout, slots, FORMATS))
	for source: Array in sources:
		streamer.add(VtPageFile.open("%s%s_%d_%d.vtp" % [DATA, source[0], layout.border, layout.mips]))
	return streamer


## `probes`: anisotropy computed in the shader (the software renderer ignores it in textureGrad).
func use_pages(streamer: VtStreamer, two_reads := false, probes := false) -> void:
	var defines := PackedStringArray()
	if two_reads:
		defines.append_array(["TWO_READS", "VT_PAYLOAD 128.0", "VT_BORDER 4.0", "VT_ANISOTROPY 3.0", "VT_NO_FADE"])
	if probes:
		defines.append("VT_SHADER_PROBES")
	var shader := _variant(preload("res://vt_surface.gdshader"), "\n#define ".join(defines))
	for index in items.size():
		var material := ShaderMaterial.new()
		material.shader = shader
		material.set_shader_parameter("vt_table", streamer.table_textures[item_vt[index]])
		material.set_shader_parameter("vt_albedo", streamer.pool.textures[0])
		material.set_shader_parameter("vt_normal", streamer.pool.textures[1])
		items[index].material_override = material


func set_view_mode(mode: int) -> void:
	for item in items:
		(item.material_override as ShaderMaterial).set_shader_parameter("view_mode", mode)


func add_feedback(shrink: int, screen: Vector2i) -> VtFeedback:
	var feedback := VtFeedback.new()
	feedback.layer = 1 << (19 - _feedbacks)
	_feedbacks += 1
	add_child(feedback)
	feedback.set_up(camera, screen, shrink)
	return feedback


## Pages for a camera placed at `place`, from the trees, each one once.
func wanted(screen: Vector2, bias: float, place: Transform3D) -> PackedInt64Array:
	var keys := PackedInt64Array()
	var view := VtPageTree.View.from(place, deg_to_rad(camera.fov), screen)
	view.lod_bias = bias
	for index in items.size():
		trees[index].collect(view, items[index].global_transform, item_vt[index], keys)
	var unique: Dictionary[int, bool] = {}
	for key in keys:
		unique[key] = true
	return PackedInt64Array(unique.keys())


func free_full() -> void:
	for item in items:
		item.material_override = null
	for index in _full.size():
		_full[index].texture_rd_rid = RID()
		RenderingServer.get_rendering_device().free_rid(_full_rids[index])
	_full.clear()
	_full_rids.clear()
