## Music and ambience of a land (design/audio/direzione-audio.md): the
## ambience never stops; the theme plays once, then leaves a long silence
## (I-40). A bellowing creature makes the music fade away.
class_name LandAudio
extends Node

@export var music: AudioStream
@export var ambience: AudioStream

@export_group("Music")
## Level of the theme: it stays under the creatures and the marsh is heard.
@export var music_volume_db := -10.0
## Seconds before the theme is heard the first time.
@export var first_wait := 6.0
## Seconds of silence between two plays, picked at random in this range.
@export var silence_min := 90.0
@export var silence_max := 180.0
## Seconds the theme takes to fade when a creature bellows.
@export var hush_fade := 1.5

@export_group("Ambience")
@export var ambience_fade_in := 2.0
## Level of the land bed: with the theme it keeps the calm play near -24 LUFS.
@export var ambience_volume_db := -4.0

@export_group("Warden approach")
## How far music and ambience drop at the edge of a Warden's arena (I-10).
@export var approach_drop_db := -30.0

## Level change of the land bed while Wren is inside a house.
@export var indoor_drop_db := -14.0

var _indoors := false
var _approach := 0.0
var _wait := 0.0
var _hush: Tween
var _music_player := AudioStreamPlayer.new()
var _ambience_player := AudioStreamPlayer.new()


## The player of a land built from code: its theme over its ambience, by path.
static func create(theme: String, bed: String) -> LandAudio:
	var land := LandAudio.new()
	land.name = "LandAudio"
	land.music = load(theme)
	land.ambience = load(bed)
	return land


func _ready() -> void:
	# The land keeps sounding while the book is open.
	process_mode = Node.PROCESS_MODE_ALWAYS
	add_to_group(CreatureVoice.HUSH_GROUP)
	_wait = first_wait
	_music_player.name = "Music"
	_music_player.bus = &"MusicDuck"
	_music_player.stream = music
	add_child(_music_player)
	_music_player.finished.connect(_rest)
	_ambience_player.name = "Ambience"
	_ambience_player.bus = &"Ambience"
	if ambience is AudioStreamOggVorbis:
		(ambience as AudioStreamOggVorbis).loop = true
	_ambience_player.stream = ambience
	add_child(_ambience_player)
	if ambience != null:
		_ambience_player.volume_db = -40.0
		_ambience_player.play()
		create_tween().tween_property(
			_ambience_player, "volume_db", ambience_volume_db, ambience_fade_in
		)


func _process(delta: float) -> void:
	if music == null or _music_player.playing:
		return
	_wait -= delta
	if _wait <= 0.0:
		_music_player.volume_db = music_volume_db + approach_drop_db * _approach
		_music_player.play()


## Fades the theme away and starts the silence over.
func hush() -> void:
	_rest()
	if not _music_player.playing or (_hush != null and _hush.is_running()):
		return
	_hush = create_tween()
	_hush.tween_property(_music_player, "volume_db", -60.0, hush_fade)
	_hush.tween_callback(_music_player.stop)


## Draws music and ambience back as Wren nears a Warden: 0 is the calm land,
## 1 the near silence at the edge of its arena.
func set_approach(amount: float) -> void:
	amount = clampf(amount, 0.0, 1.0)
	if is_equal_approx(amount, _approach):
		return
	_approach = amount
	_ambience_player.volume_db = _bed_volume_db()
	if _music_player.playing and (_hush == null or not _hush.is_running()):
		_music_player.volume_db = music_volume_db + approach_drop_db * amount


## Behind walls the land is heard from far.
func set_indoors(inside: bool) -> void:
	_indoors = inside
	_ambience_player.volume_db = _bed_volume_db()


func _bed_volume_db() -> float:
	var walls := indoor_drop_db if _indoors else 0.0
	return ambience_volume_db + approach_drop_db * _approach + walls


func is_music_playing() -> bool:
	return _music_player.playing


func is_ambience_playing() -> bool:
	return _ambience_player.playing


func _rest() -> void:
	_wait = randf_range(silence_min, silence_max)
