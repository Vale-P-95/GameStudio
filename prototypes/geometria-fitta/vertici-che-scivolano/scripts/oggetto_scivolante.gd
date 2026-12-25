# PROTOTIPO - NON PER LA PRODUZIONE (PROTOTYPE - NOT FOR PRODUCTION)
## Oggetto grande a pezzi: ogni pezzo sceglie il livello col LOD del motore, lo shader fa scivolare i vertici.
## Lontano, un'unica mesh prende il posto dei pezzi (parente di visibilità) con la stessa identica forma.
## Chiamare [method aggiorna] quando cambia la vista (risoluzione, campo visivo, soglia di LOD), la rotazione o la scala.
class_name OggettoScivolante
extends Node3D

## SCIVOLA = la tecnica; SCATTO = stessi livelli senza scivolamento, per confronto.
enum Modo { SCIVOLA, SCATTO }

const MARGINE_FASCE := 0.95 ## Uno scivolamento deve cominciare prima di questa frazione della propria fine.

var dati: DatiScivolanti
var materiale: ShaderMaterial
var modo := Modo.SCIVOLA
## Moltiplica solo la scelta del motore, non lo shader: serve alla prova degli scambi.
var ritocco := 1.0
## Moltiplica la qualità, come lod_bias: 2 = scambi al doppio della distanza. Le fasce lo seguono, niente crepe.
@export var dettaglio := 1.0
## Falso = ignora la rotazione, per mostrare nelle prove che cosa si rompe.
var tieni_conto_rotazione := true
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


## Scatola vera di un pezzo. MeshInstance3D.get_aabb() qui è vuota: le superfici arrivano dal RenderingServer.
static func scatola(m: MeshInstance3D) -> AABB:
	return (m.mesh as ArrayMesh).custom_aabb


## Quanto la rotazione allarga le scatole: Godot misura la distanza dalla scatola allineata agli assi del mondo.
func allargamento() -> float:
	var b := global_basis.orthonormalized()
	var dritto := true
	for v: Vector3 in [b.x, b.y, b.z]:
		dritto = dritto and v.abs()[v.abs().max_axis_index()] > 0.99999
	if dritto or not tieni_conto_rotazione:
		return 1.0
	var minimo := INF
	for k: int in range(1, maxi(dati.salto(), 1) + 1):
		minimo = minf(minimo, dati.diametro(k))
	var largo := 1.0
	for m: MeshInstance3D in pezzi:
		largo = maxf(largo, (Transform3D(b) * scatola(m)).size.length() / minimo)
	if lontano:
		var a := scatola(lontano)
		largo = maxf(largo, (Transform3D(b) * a).size.length() / a.size.length())
	return largo


## Allinea shader e motore alla vista. [param k] viene da [method pixel_metro]. Restituisce il lod_bias usato.
func aggiorna(k: float) -> float:
	# Sotto un certo K le fasce si accavallerebbero: si alza il lod_bias (più dettaglio del dovuto, mai crepe).
	var largo := allargamento()
	var bias := dettaglio
	for l: int in range(1, dati.livelli() - 1):
		var spazio := MARGINE_FASCE * dati.chiave(l + 1) - dati.chiave(l)
		bias = maxf(bias, dati.diametro(l) * largo / (spazio * k))
	materiale.set_shader_parameter(&"pixel_metro", k)
	materiale.set_shader_parameter(&"scorre", 1.0 if modo == Modo.SCIVOLA else 0.0)
	for m: MeshInstance3D in pezzi:
		m.lod_bias = bias * ritocco
		m.set_instance_shader_parameter(&"taratura", Vector2(bias, largo))
	if lontano:
		var scala := global_basis.get_scale().abs()
		lontano.lod_bias = bias * ritocco
		lontano.set_instance_shader_parameter(&"taratura", Vector2(bias, largo))
		lontano.visibility_range_begin = (
			(k * bias * dati.chiave(dati.salto()) + scatola(lontano).size.length() * 0.5)
			* maxf(scala.x, maxf(scala.y, scala.z))
		)
	return bias
