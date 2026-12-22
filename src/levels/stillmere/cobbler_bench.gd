## The leprechaun's bench under the plank bridge (I-114, I-115). It gives
## itself away by the tick of a little hammer; once found it stays, and the
## map notes it. The cobbler himself and the hammer sound are placeholders
## until the model and the recorded sound exist.
class_name CobblerBench
extends Node3D

const TICK_SECONDS := 0.55
const HEARD_WITHIN := 40.0

## The recorded hammer tap; a synthetic click stands in while empty.
@export var tick_sound: AudioStream

var _speaker := AudioStreamPlayer3D.new()


func _ready() -> void:
	name = "CobblerBench"
	_build_bench()
	_speaker.name = "Hammer"
	_speaker.bus = &"SFX" if AudioServer.get_bus_index(&"SFX") >= 0 else &"Master"
	_speaker.stream = tick_sound if tick_sound != null else placeholder_tick()
	_speaker.max_distance = HEARD_WITHIN
	_speaker.unit_size = 5.0
	add_child(_speaker)
	var timer := Timer.new()
	timer.wait_time = TICK_SECONDS
	timer.autostart = true
	timer.timeout.connect(_speaker.play)
	add_child(timer)
	var station := Station.create("The little hammer  [E]", 2.4)
	station.name = "Station"
	station.used.connect(visit)
	add_child(station)
	var landmark := MapLandmark.new()
	landmark.name = "Landmark"
	landmark.id = &"cobbler_bench"
	landmark.kind = MapLandmark.Kind.SHELTER
	landmark.notice_radius = 4.0
	add_child(landmark)
	GameSession.map.place_noted.connect(_on_place_noted)
	Events.game_loaded.connect(_on_game_loaded)
	_fit.call_deferred()


## A dry tap of wood on leather, built in memory.
static func placeholder_tick() -> AudioStreamWAV:
	var rate := 22050
	var bytes := PackedByteArray()
	bytes.resize(int(rate * 0.06) * 2)
	for i in bytes.size() / 2:
		var t := float(i) / rate
		var sample := sin(TAU * 1900.0 * t) * exp(-t * 90.0)
		bytes.encode_s16(i * 2, int(sample * 20000.0))
	var stream := AudioStreamWAV.new()
	stream.format = AudioStreamWAV.FORMAT_16_BITS
	stream.mix_rate = rate
	stream.data = bytes
	return stream


## Opens the bench: collect what is ready, or order the next piece.
func visit(player: Node3D) -> ChoicePanel:
	var orders := GameSession.cobbler
	orders.found = true
	var panel: ChoicePanel
	if orders.order != "" and orders.ready:
		var done := load(orders.order) as WeaponPart
		panel = ChoicePanel.create(
			"The cobbler", "Done. %s, and not a stitch loose." % done.display_name
		)
		panel.add_choice(
			"Take it",
			func() -> void:
				orders.collect()
				orders.apply_to(player as Player)
		)
	elif orders.order != "":
		panel = ChoicePanel.create("The cobbler", "Not yet. Bring a creature home first.")
		panel.add_choice("Leave him to it")
	else:
		panel = ChoicePanel.create(
			"The cobbler", "One piece at a time. Come back after your next hunt."
		)
		for path in CobblerOrders.OFFERS:
			if orders.fitted.has(path):
				continue
			var part := load(path) as WeaponPart
			panel.add_choice(part.display_name, func() -> void: orders.place(path))
		panel.add_choice("Not today")
	get_tree().root.add_child(panel)
	return panel


func _fit() -> void:
	GameSession.cobbler.apply_to(get_tree().get_first_node_in_group(&"player") as Player)


func _on_place_noted(id: StringName) -> void:
	if id == &"cobbler_bench":
		GameSession.cobbler.found = true


func _on_game_loaded(_slot: int) -> void:
	_fit()


func _build_bench() -> void:
	var leather := StandardMaterial3D.new()
	leather.albedo_color = Color(0.45, 0.28, 0.14)
	var green := StandardMaterial3D.new()
	green.albedo_color = Color(0.18, 0.35, 0.2)
	# Placeholder: a low bench, a last, and a small green figure behind it.
	for piece: Array in [
		[Vector3(0.9, 0.08, 0.4), Vector3(0.0, 0.42, 0.0), leather],
		[Vector3(0.08, 0.4, 0.34), Vector3(0.36, 0.2, 0.0), leather],
		[Vector3(0.08, 0.4, 0.34), Vector3(-0.36, 0.2, 0.0), leather],
		[Vector3(0.22, 0.12, 0.1), Vector3(0.15, 0.52, 0.0), leather],
		[Vector3(0.26, 0.5, 0.2), Vector3(-0.1, 0.45, -0.38), green],
		[Vector3(0.2, 0.2, 0.2), Vector3(-0.1, 0.82, -0.38), green],
	]:
		var box := BoxMesh.new()
		box.size = piece[0]
		var mesh := MeshInstance3D.new()
		mesh.mesh = box
		mesh.material_override = piece[2]
		mesh.position = piece[1]
		add_child(mesh)
