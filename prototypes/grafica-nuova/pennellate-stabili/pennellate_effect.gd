# PROTOTYPE - NOT FOR PRODUCTION
## Pennellate frattali ancorate alle superfici: un effetto di compositore che, dopo il disegno
## opaco (triangolo a schermo pieno fuso per moltiplicazione), ricostruisce posizione e normale nel mondo e modula luce e tinta dei lontani con
## pennellate di grandezza quasi costante a schermo ma ferme sulle superfici.
## Uso: aggiungerlo a `Compositor.compositor_effects` della camera o del WorldEnvironment.
## Solo Forward+, una vista, camera prospettica; con o senza MSAA.
class_name PennellateEffect
extends CompositorEffect

const CODICE := preload("res://pennellate.glsl")

## Cosa scrive l'effetto. I modi diversi da DIPINTO servono alle prove.
enum Modo { DIPINTO, DATI, NORMALI }

@export_group("Dove agisce")
## Sotto questa distanza (m) non succede niente.
@export_range(0.0, 100.0, 0.5) var inizio := 14.0
## Metri lungo cui l'effetto sale da zero a pieno.
@export_range(0.5, 100.0, 0.5) var salita := 18.0
## Attenuazione nella nebbia (densità esponenziale; 0 = nessuna). Metà di quella
## dell'ambiente di prova, o le masse lontane spariscono.
@export_range(0.0, 0.1, 0.0005) var densita_nebbia := 0.002

@export_group("Pennellata")
## Lunghezza di un tratto a schermo, in pixel riferiti a 1080 righe.
@export_range(6.0, 80.0, 1.0) var tratto_pixel := 30.0
## Forza della modulazione di luminosità.
@export_range(0.0, 1.5, 0.01) var forza := 0.65
## Forza della modulazione di tinta.
@export_range(0.0, 1.0, 0.01) var tinta := 0.8
## Tinta (moltiplicatore) dei tocchi in luce.
@export var tinta_luce := Color(1.14, 1.04, 0.80)
## Tinta (moltiplicatore) dei tocchi in ombra.
@export var tinta_ombra := Color(0.84, 0.83, 1.22)
## Quanto il suolo visto di taglio allarga le pennellate (limite inferiore del seno).
@export_range(0.02, 1.0, 0.01) var taglio_minimo := 0.08
@export_group("Sole")
## Direzione (nel mondo) che va verso il sole. Va data dalla scena.
@export var verso_sole := Vector3(0.6, 0.6, 0.5)
## Quanto il fianco delle masse verso il sole si accende e quello opposto va in ombra.
@export_range(0.0, 2.0, 0.05) var peso_fianco := 0.9

@export_group("Prove")
@export var modo := Modo.DIPINTO
## Controllo negativo: pennellate incollate allo schermo invece che al mondo.
@export var incollate_allo_schermo := false

var _rd: RenderingDevice
var _shader: RID
## Una pipeline per formato di destinazione e per fusione.
var _pipeline := {}
var _vicino: RID
var _morbido: RID
var _foglio: RID
var _dati: RID
var _immagine: Image


func _init() -> void:
	effect_callback_type = EFFECT_CALLBACK_TYPE_POST_OPAQUE
	needs_normal_roughness = true
	access_resolved_depth = true
	_immagine = FoglioPennellate.dipingi()
	RenderingServer.call_on_render_thread(_prepara)


func _notification(che: int) -> void:
	if che != NOTIFICATION_PREDELETE or _rd == null:
		return
	for rid: RID in [_shader, _vicino, _morbido, _foglio, _dati]:
		if rid.is_valid():
			_rd.free_rid(rid)


func _prepara() -> void:
	_rd = RenderingServer.get_rendering_device()
	if _rd == null:
		return
	_shader = _rd.shader_create_from_spirv(CODICE.get_spirv())
	_vicino = _rd.sampler_create(RDSamplerState.new())
	var stato := RDSamplerState.new()
	stato.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	stato.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	stato.mip_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	stato.repeat_u = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	stato.repeat_v = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	stato.use_anisotropy = true
	stato.anisotropy_max = 8.0
	stato.max_lod = 16.0
	_morbido = _rd.sampler_create(stato)
	var forma := RDTextureFormat.new()
	forma.format = RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM
	forma.width = _immagine.get_width()
	forma.height = _immagine.get_height()
	forma.mipmaps = _immagine.get_mipmap_count() + 1
	forma.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
	_foglio = _rd.texture_create(forma, RDTextureView.new(), [_immagine.get_data()])
	_dati = _rd.uniform_buffer_create(224)


func _render_callback(_tipo: int, dati_resa: RenderData) -> void:
	var buffer := dati_resa.get_render_scene_buffers() as RenderSceneBuffersRD
	if _rd == null or not _shader.is_valid() or buffer == null:
		return
	var misura := buffer.get_internal_size()
	var normali := buffer.get_texture(&"forward_clustered", &"normal_roughness")
	if misura.x == 0 or not normali.is_valid():
		return
	var scena := dati_resa.get_render_scene_data()
	var lente := scena.get_cam_projection()
	var camera := scena.get_cam_transform()
	_scrivi_dati(lente.inverse(), camera, misura, 2.0 / absf(lente.y.y))
	var campioni := buffer.get_msaa_3d() != RenderingServer.VIEWPORT_MSAA_DISABLED
	var colore := buffer.get_color_layer(0, campioni)
	var tela := FramebufferCacheRD.get_cache_multipass([colore], [], 1)
	var gruppi := [
		_uniforme(1, RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE, [_vicino, buffer.get_depth_layer(0)]),
		_uniforme(2, RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE, [_vicino, normali]),
		_uniforme(3, RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE, [_morbido, _foglio]),
		_uniforme(4, RenderingDevice.UNIFORM_TYPE_UNIFORM_BUFFER, [_dati]),
	]
	var insieme := UniformSetCacheRD.get_cache(_shader, 0, gruppi)
	_rd.capture_timestamp("pennellate_da")
	var lista := _rd.draw_list_begin(tela)
	_rd.draw_list_bind_render_pipeline(lista, _pipeline_per(tela, colore))
	_rd.draw_list_bind_uniform_set(lista, insieme, 0)
	_rd.draw_list_draw(lista, false, 1, 3)
	_rd.draw_list_end()
	_rd.capture_timestamp("pennellate_a")


## Moltiplica il colore gia' disegnato; nei modi di prova lo sostituisce.
func _pipeline_per(tela: RID, colore: RID) -> RID:
	var formato := _rd.framebuffer_get_format(tela)
	var chiave := Vector2i(formato, int(modo))
	if _pipeline.has(chiave):
		return _pipeline[chiave]
	var campioni := RDPipelineMultisampleState.new()
	campioni.sample_count = _rd.texture_get_format(colore).samples
	var allegato := RDPipelineColorBlendStateAttachment.new()
	if modo == Modo.DIPINTO:
		allegato.enable_blend = true
		allegato.src_color_blend_factor = RenderingDevice.BLEND_FACTOR_DST_COLOR
		allegato.dst_color_blend_factor = RenderingDevice.BLEND_FACTOR_ZERO
		allegato.src_alpha_blend_factor = RenderingDevice.BLEND_FACTOR_ZERO
		allegato.dst_alpha_blend_factor = RenderingDevice.BLEND_FACTOR_ONE
	var fusione := RDPipelineColorBlendState.new()
	fusione.attachments = [allegato]
	_pipeline[chiave] = _rd.render_pipeline_create(_shader, formato, RenderingDevice.INVALID_FORMAT_ID,
			RenderingDevice.RENDER_PRIMITIVE_TRIANGLES, RDPipelineRasterizationState.new(), campioni,
			RDPipelineDepthStencilState.new(), fusione)
	return _pipeline[chiave]


func _scrivi_dati(inversa: Projection, camera: Transform3D, misura: Vector2i, apertura: float) -> void:
	var f := PackedFloat32Array()
	for colonna: Vector4 in [inversa.x, inversa.y, inversa.z, inversa.w]:
		f.append_array([colonna.x, colonna.y, colonna.z, colonna.w])
	var b := camera.basis
	for c: Vector3 in [b.x, b.y, b.z]:
		f.append_array([c.x, c.y, c.z, 0.0])
	f.append_array([camera.origin.x, camera.origin.y, camera.origin.z, 1.0])
	# Ampiezza di un pixel a un metro, e lato del foglio in metri per metro di distanza.
	var pixel := apertura / misura.y
	var lato := tratto_pixel / 1080.0 * apertura * FoglioPennellate.LATO / FoglioPennellate.TRATTO
	f.append_array([misura.x, misura.y, pixel, lato])
	f.append_array([inizio, salita, densita_nebbia, taglio_minimo])
	# Tinte portate a luminanza 1: cambiano il colore, la luce la decide solo `forza`.
	var calda := tinta_luce / tinta_luce.get_luminance()
	var fredda := tinta_ombra / tinta_ombra.get_luminance()
	f.append_array([calda.r, calda.g, calda.b, forza])
	f.append_array([fredda.r, fredda.g, fredda.b, tinta])
	f.append_array([float(modo), peso_fianco, 1.0 if incollate_allo_schermo else 0.0, 0.0])
	var s := verso_sole.normalized()
	f.append_array([s.x, s.y, s.z, atan2(s.z, s.x)])
	var byte := f.to_byte_array()
	byte.resize(224)
	_rd.buffer_update(_dati, 0, byte.size(), byte)


func _uniforme(posto: int, tipo: RenderingDevice.UniformType, rid: Array) -> RDUniform:
	var u := RDUniform.new()
	u.uniform_type = tipo
	u.binding = posto
	for r: RID in rid:
		u.add_id(r)
	return u
