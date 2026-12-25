## Oggetto grande a pezzi: ogni pezzo sceglie il livello col LOD del motore, lo shader fa scivolare i vertici.
## Lontano, un'unica mesh prende il posto dei pezzi (parente di visibilità) con la stessa identica forma.
## Chiamare [method aggiorna] quando cambia la vista (risoluzione, campo visivo, soglia di LOD) o la scala.
class_name OggettoScivolante
extends Node3D

enum Modo { SCIVOLA, SCATTO, DENSO }

## Con questo lod_bias il motore resta sempre al livello più denso.
const BIAS_DENSO := 1.0e6

var dati: DatiScivolanti
var materiale: ShaderMaterial
var modo := Modo.SCIVOLA
## Moltiplica solo la scelta del motore, non lo shader: serve alla prova degli scambi.
var ritocco := 1.0
var pezzi: Array[MeshInstance3D] = []
var lontano: MeshInstance3D


## Crea i nodi. Esempio: [code]oggetto.monta(dati, materiale)[/code].
func monta(p_dati: DatiScivolanti, p_materiale: ShaderMaterial) -> void:
	dati = p_dati
	materiale = p_materiale
	dati.prepara(materiale)
	for i: int in dati.quanti():
		var m := MeshInstance3D.new()
		m.mesh = dati.mesh_insieme(i)
		m.material_override = materiale
		add_child(m)
		if dati.salto() >= 0 and i == dati.quanti() - 1:
			lontano = m
		else:
			pezzi.append(m)
	if lontano:
		for m: MeshInstance3D in pezzi:
			m.visibility_parent = m.get_path_to(lontano)


## Pixel per metro a un metro di distanza, divisi per la soglia di LOD: la stessa misura che usa Godot
## (Projection.get_lod_multiplier, Viewport.mesh_lod_threshold, scaling_3d_scale).
static func pixel_metro(vista: Viewport, camera: Camera3D) -> float:
	var larga := float((vista as Window).size.x if vista is Window else (vista as SubViewport).size.x)
	return larga * camera.get_camera_projection().x.x * 0.5 * vista.scaling_3d_scale / vista.mesh_lod_threshold


## Allinea shader e motore alla vista. [param k] viene da [method pixel_metro].
func aggiorna(k: float) -> void:
	# Sotto K minimo le fasce si accavallerebbero: si alza il lod_bias (più dettaglio del dovuto, mai crepe).
	var bias := maxf(1.0, float(dati.info.k_min) / k)
	if modo == Modo.DENSO:
		bias = BIAS_DENSO
	materiale.set_shader_parameter(&"pixel_metro", k * bias)
	materiale.set_shader_parameter(&"scorre", 1.0 if modo == Modo.SCIVOLA else 0.0)
	for m: MeshInstance3D in pezzi:
		m.lod_bias = bias * ritocco
	if lontano:
		var scala := global_basis.get_scale().abs()
		var s := maxf(scala.x, maxf(scala.y, scala.z))
		lontano.lod_bias = bias * ritocco
		lontano.visibility_range_begin = (
			(k * bias * dati.chiave(dati.salto()) + (lontano.mesh as ArrayMesh).custom_aabb.size.length() * 0.5) * s
		)
