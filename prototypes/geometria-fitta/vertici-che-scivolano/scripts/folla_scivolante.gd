# PROTOTIPO - NON PER LA PRODUZIONE (PROTOTYPE - NOT FOR PRODUCTION)
## Molte copie dello stesso oggetto, un MultiMesh per livello. La scelta è per copia, con la regola del motore
## (distanza dalla scatola), ma nello spazio della copia; lo shader è lo stesso dei pezzi e non sa in quale livello si trova.
## Qui la scelta è su CPU; con src/rendering/instance_sieve.gd la farebbe il compute, senza cambiare altro.
class_name FollaScivolante
extends Node3D

const NUMERI_PER_COPIA := 12

var dati: DatiScivolanti
var materiale: ShaderMaterial
var scorre := true
var denso := false
var copie: Array[Transform3D] = []
var gradini: Array[MultiMeshInstance3D] = []


## Crea un MultiMesh per livello con posto per tutte le copie.
func monta(p_dati: DatiScivolanti, p_materiale: ShaderMaterial, p_copie: Array[Transform3D]) -> void:
	dati = p_dati
	materiale = p_materiale
	copie = p_copie
	dati.prepara(materiale)
	for l: int in (dati.info.insiemi[0].livelli as Array).size():
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = dati.mesh_livello(0, l)
		mm.instance_count = copie.size()
		var m := MultiMeshInstance3D.new()
		m.multimesh = mm
		m.material_override = materiale
		add_child(m)
		gradini.append(m)


## Smista le copie fra i livelli e restituisce i triangoli disegnati. [param ritocco] sposta solo la scelta.
func aggiorna(camera: Vector3, k: float, ritocco := 1.0) -> int:
	k = maxf(k, float(dati.info.k_min))
	var secchi: Array[PackedFloat32Array] = []
	secchi.resize(gradini.size())
	var totale := 0
	var scatola := dati.scatola(0)
	for t: Transform3D in copie:
		# distanza dalla scatola nello spazio della copia: la rotazione non conta, la scala uniforme si semplifica
		var c := t.affine_inverse() * camera
		var q := c.clamp(scatola.position, scatola.end).distance_to(c) / (k * ritocco)
		var l := 0
		while not denso and l + 1 < gradini.size() and dati.chiave(l + 1) <= q:
			l += 1
		var b := t.basis
		secchi[l].append_array([
			b.x.x, b.y.x, b.z.x, t.origin.x, b.x.y, b.y.y, b.z.y, t.origin.y, b.x.z, b.y.z, b.z.z, t.origin.z
		])
		totale += dati.triangoli(0, l)
	for l: int in gradini.size():
		var mm := gradini[l].multimesh
		var n := secchi[l].size() / NUMERI_PER_COPIA
		mm.visible_instance_count = n
		if n > 0:
			secchi[l].resize(copie.size() * NUMERI_PER_COPIA)
			mm.buffer = secchi[l]
	materiale.set_shader_parameter(&"pixel_metro", k)
	materiale.set_shader_parameter(&"scorre", 1.0 if scorre and not denso else 0.0)
	return totale
