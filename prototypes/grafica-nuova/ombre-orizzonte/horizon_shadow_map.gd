class_name HorizonShadowMap
extends Node
# PROTOTYPE - NOT FOR PRODUCTION
## Ombre da campo di altezze per il sole, sulla RenderingDevice globale.
##
## Il campo (suolo, pieni, chiome con base) si costruisce una volta; la mappa d'ombra si ricalcola
## solo quando il sole si muove di almeno [member sun_threshold_deg], a strisce, e passa dalla
## vecchia alla nuova con una dissolvenza, cosi' non si vedono scatti.

## Lato del campo e della mappa in celle (potenza di due).
@export var size: int = 1024
## Metri per cella.
@export var cell: float = 1.0
## Crescita del passo di marcia con la distanza (0 = sempre una cella, piu' caro).
@export var growth: float = 0.025
## Righe calcolate per fotogramma durante un aggiornamento.
@export var rows_per_frame: int = 64
## Movimento minimo del sole (gradi) prima di ricalcolare.
@export var sun_threshold_deg: float = 0.25
## Fotogrammi della dissolvenza tra mappa vecchia e nuova.
@export var blend_frames: int = 30
## Ampiezza della penombra per metro di distanza dall'occlusore.
@export var penumbra_per_meter: float = 0.012

var _rd: RenderingDevice
var _shader: RID
var _pipeline: RID
var _field: RID
var _samplers: Array[RID] = []
var _shadow: Array[RID] = []
var _cdist: Array[RID] = []
var _sets: Array[RID] = []
var _tex_shadow: Array[Texture2DRD] = []
var _tex_cdist: Array[Texture2DRD] = []
var _field_tex := Texture2DRD.new()
var _materials: Array[ShaderMaterial] = []
var _max_height := 0.0
var _front := -1
var _prev := -1
var _work := -1
var _row := 0
var _blend := 1.0
var _suns: Array[Vector3] = [Vector3.UP, Vector3.UP, Vector3.UP]
var _wanted := Vector3.UP
## Numero di aggiornamenti completi eseguiti (per le misure).
var updates_done := 0


## Carica il campo: `levels` sono le mip (piramide massima per R,G,B; minima per A) come float RGBA.
func setup(levels: Array[PackedFloat32Array], max_height: float) -> void:
	_max_height = max_height
	var data := PackedByteArray()
	for level: PackedFloat32Array in levels:
		data.append_array(level.to_byte_array())
	RenderingServer.call_on_render_thread(_init_rd.bind(data, levels.size()))


## Aggiunge un materiale che legge la mappa (usa horizon_shadow.gdshaderinc).
func register(material: ShaderMaterial) -> void:
	_materials.append(material)
	material.set_shader_parameter("hs_field", _field_tex)
	material.set_shader_parameter("hs_world", size * cell)
	material.set_shader_parameter("hs_penumbra", penumbra_per_meter)


## Direzione (dal mondo verso il sole) da seguire.
func set_sun(to_sun: Vector3) -> void:
	_wanted = to_sun.normalized()


## Vero se la mappa mostrata e' quella del sole richiesto e la dissolvenza e' finita.
func is_settled() -> bool:
	return _front >= 0 and _work < 0 and _blend >= 1.0 and not _moved(_suns[_front])


func _moved(from: Vector3) -> bool:
	return rad_to_deg(from.angle_to(_wanted)) > sun_threshold_deg


func _process(_delta: float) -> void:
	if _rd == null:
		return
	if _blend < 1.0:
		_blend = minf(1.0, _blend + 1.0 / blend_frames)
		_publish()
	elif _work < 0 and (_front < 0 or _moved(_suns[_front])):
		# Anello di tre: la nuova va nel posto che non e' ne' mostrato ne' in uscita.
		_work = (_front + 1) % 3
		_row = 0
		_suns[_work] = _wanted
	if _work >= 0:
		# La primissima mappa si calcola tutta insieme (dietro il caricamento).
		var rows := size if _front < 0 else mini(rows_per_frame, size - _row)
		RenderingServer.call_on_render_thread(_dispatch.bind(_work, _row, rows, _suns[_work]))
		_row += rows
		if _row >= size:
			_prev = _front if _front >= 0 else _work
			_blend = 0.0 if _front >= 0 else 1.0
			_front = _work
			_work = -1
			updates_done += 1
			_publish()


func _publish() -> void:
	for m: ShaderMaterial in _materials:
		m.set_shader_parameter("hs_new", _tex_shadow[_front])
		m.set_shader_parameter("hs_new_dist", _tex_cdist[_front])
		m.set_shader_parameter("hs_old", _tex_shadow[_prev])
		m.set_shader_parameter("hs_old_dist", _tex_cdist[_prev])
		m.set_shader_parameter("hs_sun_new", _sun_param(_suns[_front]))
		m.set_shader_parameter("hs_sun_old", _sun_param(_suns[_prev]))
		m.set_shader_parameter("hs_blend", _blend)


func _sun_param(s: Vector3) -> Vector3:
	var flat := Vector2(s.x, s.z)
	var n := flat.normalized()
	return Vector3(n.x, n.y, s.y / maxf(flat.length(), 0.0001))


func _init_rd(data: PackedByteArray, mips: int) -> void:
	_rd = RenderingServer.get_rendering_device()
	var file: RDShaderFile = load("res://horizon_shadow.glsl")
	_shader = _rd.shader_create_from_spirv(file.get_spirv())
	_pipeline = _rd.compute_pipeline_create(_shader)
	_field = _texture(RenderingDevice.DATA_FORMAT_R32G32B32A32_SFLOAT, mips, [data],
			RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT)
	_field_tex.texture_rd_rid = _field
	for filter: int in [RenderingDevice.SAMPLER_FILTER_LINEAR, RenderingDevice.SAMPLER_FILTER_NEAREST]:
		var state := RDSamplerState.new()
		state.min_filter = filter
		state.mag_filter = filter
		state.mip_filter = RenderingDevice.SAMPLER_FILTER_NEAREST
		state.max_lod = mips
		_samplers.append(_rd.sampler_create(state))
	var usage := RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
	for i in 3:
		_shadow.append(_texture(RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT, 1, [], usage))
		_cdist.append(_texture(RenderingDevice.DATA_FORMAT_R16_SFLOAT, 1, [], usage))
		var a := Texture2DRD.new()
		a.texture_rd_rid = _shadow[i]
		_tex_shadow.append(a)
		var b := Texture2DRD.new()
		b.texture_rd_rid = _cdist[i]
		_tex_cdist.append(b)
		var uniforms: Array[RDUniform] = []
		for s in 2:
			var u := RDUniform.new()
			u.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
			u.binding = s
			u.add_id(_samplers[s])
			u.add_id(_field)
			uniforms.append(u)
		for t in 2:
			var u := RDUniform.new()
			u.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE
			u.binding = 2 + t
			u.add_id(_shadow[i] if t == 0 else _cdist[i])
			uniforms.append(u)
		_sets.append(_rd.uniform_set_create(uniforms, _shader, 0))


func _texture(format: int, mips: int, data: Array, usage: int) -> RID:
	var f := RDTextureFormat.new()
	f.format = format
	f.width = size
	f.height = size
	f.mipmaps = mips
	f.usage_bits = usage
	return _rd.texture_create(f, RDTextureView.new(), data)


func _dispatch(target: int, row: int, rows: int, sun: Vector3) -> void:
	var s := _sun_param(sun)
	var push := PackedFloat32Array([s.x, s.y, s.z, cell, growth, _max_height]).to_byte_array()
	push.append_array(PackedInt32Array([row, size]).to_byte_array())
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipeline)
	_rd.compute_list_bind_uniform_set(list, _sets[target], 0)
	_rd.compute_list_set_push_constant(list, push, push.size())
	_rd.compute_list_dispatch(list, ceili(size / 8.0), ceili(rows / 8.0), 1)
	_rd.compute_list_end()


func _exit_tree() -> void:
	for m: ShaderMaterial in _materials:
		for p: String in ["hs_field", "hs_new", "hs_new_dist", "hs_old", "hs_old_dist"]:
			m.set_shader_parameter(p, null)
	for t: Texture2DRD in _tex_shadow + _tex_cdist:
		t.texture_rd_rid = RID()
	_field_tex.texture_rd_rid = RID()
	if _rd != null:
		RenderingServer.call_on_render_thread(_free_rd)


func _free_rd() -> void:
	for r: RID in _sets + _shadow + _cdist + _samplers + [_field, _pipeline, _shader]:
		if r.is_valid() and (not r in _sets or _rd.uniform_set_is_valid(r)):
			_rd.free_rid(r)
