# PROTOTYPE - NOT FOR PRODUCTION
## Effetto del compositore che copia colore e distanza della camera di cache in due
## array di texture (uno strato per settore).
##
## Uso:
## [codeblock]
## var cattura := CatturaLontananza.new(Vector2i(512, 800), 8)
## camera.compositor = Compositor.new()
## camera.compositor.compositor_effects = [cattura]
## cattura.strato = 3  # prima di ridisegnare il settore 3
## [/codeblock]
## Le proprieta' vanno scritte dal thread principale prima del disegno; il callback gira
## sul thread di rendering.
class_name CatturaLontananza
extends CompositorEffect

const CODICE := preload("res://shaders/cattura.glsl")

var strato := 0
var vicino := 1.0
var lontano := 1000.0
## Array esposti al materiale di ricomposizione.
var colore := Texture2DArrayRD.new()
var distanza := Texture2DArrayRD.new()
## Byte occupati dai due array.
var byte_cache := 0

var _rd: RenderingDevice
var _rid: Array[RID] = []
var _shader: RID
var _pipeline: RID
var _campione: RID


func _init(dimensione: Vector2i = Vector2i(64, 64), strati: int = 8) -> void:
	effect_callback_type = EFFECT_CALLBACK_TYPE_POST_TRANSPARENT
	RenderingServer.call_on_render_thread(_costruisci.bind(dimensione, strati))
	byte_cache = dimensione.x * dimensione.y * strati * (8 + 2)


func _costruisci(dimensione: Vector2i, strati: int) -> void:
	_rd = RenderingServer.get_rendering_device()
	_shader = _rd.shader_create_from_spirv(CODICE.get_spirv())
	_pipeline = _rd.compute_pipeline_create(_shader)
	_campione = _rd.sampler_create(RDSamplerState.new())
	for formato: int in [
		RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT, RenderingDevice.DATA_FORMAT_R16_SFLOAT
	]:
		var f := RDTextureFormat.new()
		f.texture_type = RenderingDevice.TEXTURE_TYPE_2D_ARRAY
		f.format = formato
		f.width = dimensione.x
		f.height = dimensione.y
		f.array_layers = strati
		f.usage_bits = (
			RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
		)
		_rid.append(_rd.texture_create(f, RDTextureView.new()))
	colore.texture_rd_rid = _rid[0]
	distanza.texture_rd_rid = _rid[1]


## Libera le risorse sul dispositivo. Chiamare prima di perdere l'ultimo riferimento.
func libera() -> void:
	colore.texture_rd_rid = RID()
	distanza.texture_rd_rid = RID()
	for r: RID in _rid + [_shader, _campione]:
		if r.is_valid():
			_rd.free_rid(r)
	_rid.clear()
	_shader = RID()
	_campione = RID()


func _uniforme(tipo: RenderingDevice.UniformType, binding: int, ids: Array[RID]) -> RDUniform:
	var u := RDUniform.new()
	u.uniform_type = tipo
	u.binding = binding
	for id in ids:
		u.add_id(id)
	return u


func _render_callback(_tipo: int, dati: RenderData) -> void:
	var buf := dati.get_render_scene_buffers() as RenderSceneBuffersRD
	if buf == null or _rid.is_empty():
		return
	var dim := buf.get_internal_size()
	var set_u := UniformSetCacheRD.get_cache(_shader, 0, [
		_uniforme(RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE, 0, [_campione, buf.get_color_layer(0)]),
		_uniforme(RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE, 1, [_campione, buf.get_depth_layer(0)]),
		_uniforme(RenderingDevice.UNIFORM_TYPE_IMAGE, 2, [_rid[0]]),
		_uniforme(RenderingDevice.UNIFORM_TYPE_IMAGE, 3, [_rid[1]]),
	])
	var push := PackedFloat32Array([vicino, lontano]).to_byte_array()
	push.append_array(PackedInt32Array([strato, 0]).to_byte_array())
	var lista := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(lista, _pipeline)
	_rd.compute_list_bind_uniform_set(lista, set_u, 0)
	_rd.compute_list_set_push_constant(lista, push, push.size())
	_rd.compute_list_dispatch(lista, (dim.x + 7) / 8, (dim.y + 7) / 8, 1)
	_rd.compute_list_end()
