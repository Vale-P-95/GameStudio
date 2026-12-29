class_name VoltoVivo
extends RefCounted
## Palpebre e sguardo di Wren: legge <mossa>_volto.json e li applica al modello, dopo le ossa.
## Gli occhi non hanno un osso: ogni bulbo gira attorno al suo centro, dentro la testa.

const GRADI_PIENI := 28.0

var _sk: Skeleton3D
var _pelle: Array[MeshInstance3D] = []
var _bulbi: Array = []  # [maglia, centro nella posa di riposo]
var _osso := -1


func _init(wren: Node3D, sk: Skeleton3D) -> void:
	_sk = sk
	_osso = sk.find_bone("DEF-head")
	for m: MeshInstance3D in wren.find_children("*", "MeshInstance3D", true, false):
		if m.mesh.get_blend_shape_count() > 0:
			_pelle.append(m)
		if m.name.begins_with("wren_occhio") or m.name.begins_with("wren_cornea"):
			var lato := "dx" if "_dx" in m.name else "sx"
			var bulbo := wren.find_child("wren_occhio_" + lato, true, false) as MeshInstance3D
			_bulbi.append([m, bulbo.mesh.get_aabb().get_center()])


static func leggi(percorso: String) -> Dictionary:
	if not FileAccess.file_exists(percorso):
		return {}
	return JSON.parse_string(FileAccess.get_file_as_string(percorso))


## `dati` come li restituisce leggi(); `t` in secondi.
func applica(dati: Dictionary, t: float) -> void:
	var v := [0.0, 0.0, 0.0]
	if not dati.is_empty():
		var tutti: Array = dati["valori"]
		v = tutti[clampi(roundi(t * dati["fps"]), 0, tutti.size() - 1)]
	var lato: float = v[1]
	var su: float = v[2]
	var pesi := {
		"eyeBlinkLeft": v[0],
		"eyeBlinkRight": v[0],
		"eyeLookOutLeft": maxf(lato, 0.0) / GRADI_PIENI,
		"eyeLookInRight": maxf(lato, 0.0) / GRADI_PIENI,
		"eyeLookInLeft": maxf(-lato, 0.0) / GRADI_PIENI,
		"eyeLookOutRight": maxf(-lato, 0.0) / GRADI_PIENI,
		"eyeLookUpLeft": maxf(su, 0.0) / GRADI_PIENI,
		"eyeLookUpRight": maxf(su, 0.0) / GRADI_PIENI,
		"eyeLookDownLeft": maxf(-su, 0.0) / GRADI_PIENI,
		"eyeLookDownRight": maxf(-su, 0.0) / GRADI_PIENI,
	}
	for m in _pelle:
		for nome: String in pesi:
			var i := m.find_blend_shape_by_name(nome)
			if i >= 0:
				m.set_blend_shape_value(i, clampf(pesi[nome], 0.0, 1.0))
	var testa := _sk.get_bone_global_pose(_osso) * _sk.get_bone_global_rest(_osso).affine_inverse()
	var giro := Basis(Vector3.UP, deg_to_rad(lato)) * Basis(Vector3.RIGHT, deg_to_rad(-su))
	for b: Array in _bulbi:
		var c: Vector3 = b[1]
		var nel_posto := Transform3D(giro, c - giro * c)
		(b[0] as MeshInstance3D).transform = testa * nel_posto * testa.affine_inverse()
