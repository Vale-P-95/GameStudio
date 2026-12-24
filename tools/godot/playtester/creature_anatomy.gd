## What a creature is made of, looked at without moving it: its numbers and texts, sounds, clips,
## colours, and the shapes that stop Wren or take her blows against the body that is drawn.
extends RefCounted

const FindingBook := preload("res://tools/godot/playtester/finding_book.gd")
const Figure := preload("res://tools/godot/playtester/creature_figure.gd")

## Clips that a creature without a CreatureAnimator asks for by name in its own script.
const OWN_CLIPS: Dictionary[String, Array] = {
	"sasabonsam":
	[
		&"PerchIdle",
		&"Ambush",
		&"AmbushIdle",
		&"PerchHit",
		&"Idle",
		&"Walk",
		&"TiredIdle",
		&"TiredWalk",
		&"Hit",
		&"Yield",
		&"Descend",
		&"Climb",
		&"Fall"
	],
	"wild_man":
	[
		&"Idle",
		&"Study",
		&"Talk",
		&"Walk",
		&"CarryIdle",
		&"SitIdle",
		&"ClubUp",
		&"ClubDown",
		&"StandUp",
		&"Scare",
		&"Hit",
		&"Sniff",
		&"Teach"
	],
	"leshy":
	[
		&"Idle",
		&"Watch",
		&"Walk",
		&"Vanish",
		&"Part",
		&"Bow",
		&"StepAside",
		&"Laugh",
		&"Regard",
		&"Mislead"
	],
	"squonk": [&"Idle", &"Weep", &"Walk", &"Run", &"Notice", &"Tremble", &"Melt"],
}
## How much of the drawn body the solid and the vulnerable shapes cover, and how far they stick
## out of it: less or more than this, and blows pass through or hit the air.
const BODY_COVER := Vector3(0.3, 0.6, 0.25)
const HURT_COVER := Vector3(0.45, 0.7, 0.4)
const STICKS_OUT := 0.35
const STICKS_OUT_LEAST := 0.5

## Measures by creature, for whoever reads the numbers and not only the defects.
var facts: Dictionary = {}

var _book: FindingBook
var _italian := load("res://locale/it.po") as Translation


func _init(book: FindingBook) -> void:
	_book = book


func check_data(id: String, data: CreatureData) -> void:
	var missing := PackedStringArray()
	if data.display_name == "":
		missing.append("nome")
	if data.page_as_found == "":
		missing.append("testo della pagina")
	if data.page_lines.is_empty():
		missing.append("righe da scoprire")
	if data.attacks.is_empty() and data.disposition == CreatureData.Disposition.HOSTILE:
		missing.append("attacchi")
	if String(data.id) != id:
		missing.append('sigla giusta (è "%s")' % data.id)
	if data.max_resolve <= 0.0 or data.run_speed <= 0.0 or data.sight_range <= 0.0:
		missing.append("tenacia, velocità o vista maggiori di zero")
	for attack in data.attacks:
		if attack == null or attack.id == &"" or attack.reach <= 0.0 or attack.active <= 0.0:
			missing.append('numeri dell\'attacco "%s"' % (attack.id if attack != null else &"?"))
	if not missing.is_empty():
		note(
			"creatura, dati incompleti",
			FindingBook.Severity.SERIOUS,
			id,
			"nei suoi dati manca: %s." % ", ".join(missing)
		)
	# The name is not looked for: most are the same in both languages.
	var said: Array[String] = [data.page_as_found]
	for line in data.page_lines:
		said.append(line.text)
	if data.passage != null:
		said.append_array([data.passage.display_name, data.passage.description])
	_check_words(id, said)


## The English text is the key: without a line in the Italian file it stays in English.
func _check_words(id: String, said: Array[String]) -> void:
	var alone := PackedStringArray()
	for text in said:
		if text != "" and _italian != null and String(_italian.get_message(text)) == "":
			alone.append('"%s"' % text.left(50))
	if not alone.is_empty():
		note(
			"creatura, testo non tradotto",
			FindingBook.Severity.MEDIUM,
			id,
			"%d testi della sua pagina non hanno l'italiano: %s." % [alone.size(), ", ".join(alone)]
		)


func check_sounds(id: String, creature: Creature) -> void:
	var missing := PackedStringArray()
	var voice := creature.get_node_or_null("Voice") as CreatureVoice
	var foley := creature.get_node_or_null("Foley") as CreatureFoley
	if voice == null:
		missing.append("la voce")
	else:
		if voice.bellow == null:
			missing.append("il verso con cui si accorge di Wren")
		for attack in creature.data.attacks:
			if voice.attack_warnings.get(attack.id, voice.warning) == null:
				missing.append("l'avviso dell'attacco %s" % attack.id)
	if foley == null:
		missing.append("i rumori del corpo")
	else:
		if not foley.players.has(&"hurt"):
			missing.append("il lamento quando è colpita")
		if (
			CreatureFoley.STRIDES.get(creature.data.id, 0.0) > 0.0
			and not foley.players.has(&"step")
		):
			missing.append("i passi")
	if not missing.is_empty():
		note(
			"creatura, suono mancante",
			FindingBook.Severity.MINOR,
			id,
			"non si sente: %s." % ", ".join(missing)
		)


func check_clips(id: String, creature: Creature) -> void:
	var clips := _player_of(creature)
	if clips == null:
		note(
			"creatura, animazione mancante",
			FindingBook.Severity.SERIOUS,
			id,
			"il modello non ha animazioni."
		)
		return
	var animator := creature.find_children("*", "CreatureAnimator", false, false)
	if animator.is_empty():
		check_own_clips(id, creature)
		return
	var prefix := "" if (animator[0] as CreatureAnimator).library == null else "creature/"
	var wanted: Array[StringName] = [&"Idle", &"Walk", &"Run", &"Hit", &"Yield"]
	for attack in creature.data.attacks:
		if not clips.has_animation(prefix + String(attack.id)) and not wanted.has(&"Attack"):
			wanted.append(&"Attack")
	_report_clips(id, clips, wanted, prefix)


## Those named in the script of the creature, and one for each attack.
func check_own_clips(id: String, body: Node3D) -> void:
	var wanted: Array[StringName] = []
	wanted.assign(OWN_CLIPS.get(id, []))
	if body is Creature:
		for attack in (body as Creature).data.attacks:
			wanted.append(attack.id)
	_report_clips(id, _player_of(body), wanted, "")


func _report_clips(
	id: String, clips: AnimationPlayer, wanted: Array[StringName], prefix: String
) -> void:
	var missing := PackedStringArray()
	for clip in wanted:
		if not clips.has_animation(prefix + String(clip)):
			missing.append(clip)
	if not missing.is_empty():
		note(
			"creatura, animazione mancante",
			FindingBook.Severity.SERIOUS,
			id,
			"il gioco le chiede animazioni che il modello non ha: %s." % ", ".join(missing)
		)
	var root := clips.get_node_or_null(clips.root_node)
	var lost := PackedStringArray()
	for clip in clips.get_animation_list():
		var animation := clips.get_animation(clip)
		var dead := 0
		for track in animation.get_track_count():
			dead += 0 if _moves_something(root, animation.track_get_path(track)) else 1
		if animation.length <= 0.0 or dead > animation.get_track_count() / 2:
			lost.append(clip)
	if not lost.is_empty():
		note(
			"creatura, animazione mancante",
			FindingBook.Severity.SERIOUS,
			id,
			"animazioni vuote o fatte per un altro scheletro: %s." % ", ".join(lost)
		)


static func _moves_something(root: Node, path: NodePath) -> bool:
	var node := root.get_node_or_null(NodePath(path.get_concatenated_names()))
	if node is Skeleton3D and path.get_subname_count() > 0:
		return (node as Skeleton3D).find_bone(path.get_concatenated_subnames()) >= 0
	return node != null


func _player_of(body: Node3D) -> AnimationPlayer:
	if body is Squonk:
		return (body as Squonk).body.clips()
	var found := body.find_children("*", "AnimationPlayer", true, false)
	return found[0] as AnimationPlayer if not found.is_empty() else null


## Surfaces with neither a picture nor a colour of their own come out white.
func check_look(id: String, body: Node3D) -> void:
	var bare := PackedStringArray()
	var seen := 0
	for node in model_of(body).find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		if mesh.mesh == null:
			bare.append("%s (senza forma)" % mesh.name)
			continue
		for surface in mesh.mesh.get_surface_count():
			seen += 1
			var material := mesh.material_override
			if material == null:
				material = mesh.get_active_material(surface)
			if not _has_colour(material):
				bare.append("%s, superficie %d" % [mesh.name, surface])
	facts[id]["surfaces"] = seen
	if seen == 0:
		note(
			"creatura, aspetto",
			FindingBook.Severity.CRITICAL,
			id,
			"non si vede: non ha un modello."
		)
	elif not bare.is_empty():
		note(
			"creatura, aspetto",
			FindingBook.Severity.SERIOUS,
			id,
			"parti senza colore né immagine: %s." % ", ".join(bare)
		)


static func _has_colour(material: Material) -> bool:
	if material is BaseMaterial3D:
		var plain := material as BaseMaterial3D
		return (
			plain.albedo_texture != null
			or plain.vertex_color_use_as_albedo
			or plain.emission_enabled
			or plain.albedo_color != Color.WHITE
		)
	var paint := material as ShaderMaterial
	if paint == null or paint.shader == null:
		return false
	# Water, tears and lights draw themselves: only the paint of the bodies needs a picture.
	if not paint.shader in [CreaturePaint.CLOSED, CreaturePaint.THIN]:
		return true
	var tint: Variant = paint.get_shader_parameter(&"tint")
	return paint.get_shader_parameter(&"skin_tex") != null or tint != Color.WHITE


static func model_of(body: Node3D) -> Node3D:
	if body is Squonk:
		return (body as Squonk).body
	for path: NodePath in [^"Visual", ^"Model"]:
		if body.has_node(path):
			return body.get_node(path) as Node3D
	return body


## The shapes that stop Wren and those that her blade can strike against the drawn body.
func check_fit(id: String, creature: Creature, drawn: AABB) -> void:
	var frame := Transform3D(creature.visual.global_basis, creature.global_position)
	frame = frame.orthonormalized().affine_inverse()
	var solid := AABB()
	for node in creature.find_children("*", "CollisionShape3D", false, false):
		solid = Figure.joined(solid, node as CollisionShape3D, frame)
	var hurt := AABB()
	for area in creature.find_children("*", "Hurtbox", true, false):
		for node in area.find_children("*", "CollisionShape3D", false, false):
			hurt = Figure.joined(hurt, node as CollisionShape3D, frame)
	facts[id]["drawn"] = numbers(drawn)
	facts[id]["solid"] = numbers(solid)
	facts[id]["hurt"] = numbers(hurt)
	_compare(id, "la parte solida", solid, drawn, BODY_COVER)
	_compare(id, "la zona che si può colpire", hurt, drawn, HURT_COVER)


func _compare(id: String, what: String, shape: AABB, drawn: AABB, cover: Vector3) -> void:
	var kind := "creatura, ingombro"
	if shape.size == Vector3.ZERO:
		note(kind, FindingBook.Severity.SERIOUS, id, "%s non c'è." % what)
		return
	var common := shape.intersection(drawn)
	var names := ["larghezza", "altezza", "lunghezza"]
	for axis in 3:
		var share := common.size[axis] / maxf(drawn.size[axis], 0.01)
		var out := maxf(
			shape.end[axis] - drawn.end[axis], drawn.position[axis] - shape.position[axis]
		)
		if share < cover[axis]:
			note(
				kind,
				FindingBook.Severity.MEDIUM,
				"%s, %s" % [id, names[axis]],
				(
					"%s copre solo il %d%% della %s del corpo che si vede (%.1f m)."
					% [what, roundi(share * 100.0), names[axis], drawn.size[axis]]
				)
			)
		elif out > maxf(STICKS_OUT_LEAST, drawn.size[axis] * STICKS_OUT):
			note(
				kind,
				FindingBook.Severity.MEDIUM,
				"%s, %s" % [id, names[axis]],
				"%s sporge di %.1f m oltre il corpo che si vede (%s)." % [what, out, names[axis]]
			)


static func numbers(box: AABB) -> Array:
	return [box.position, box.end].map(
		func(v: Vector3) -> Array:
			return [snappedf(v.x, 0.01), snappedf(v.y, 0.01), snappedf(v.z, 0.01)]
	)


## A defect of the creature itself: the same one in every land.
func note(kind: String, severity: FindingBook.Severity, id: String, text: String) -> void:
	var who := id.get_slice(",", 0)
	_book.add(kind, severity, Vector3.ZERO, id, "%s: %s" % [who, text], {"bench": true}, true)
