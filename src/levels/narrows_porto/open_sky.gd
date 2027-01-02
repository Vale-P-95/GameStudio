## The light of the open sky over the sea when the sun is behind the houses: soft, cool and from one
## side, so that stones, arches and stairs keep their shape in the shade.
## It lights things only: the painted sky and the sea do not take it for a second sun.
class_name OpenSky
extends DirectionalLight3D

@export var sun: DirectionalLight3D
## Its strength with the sun on the horizon.
@export var strength := 0.6


func _ready() -> void:
	sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	shadow_caster_mask &= ~(
		FinishedCorner.SUN_ONLY_LAYER
		| LitRoom.SHAPE_LAYER
		| LitRoom.SUN_LAYER
		| ShorePlants.LOW_LAYER
		| SunShade.SHADED_LOW_LAYER
	)
	# A lit room has the light of the sky worked out already: this one only slips in at the corners.
	light_cull_mask &= ~LitRoom.ROOM_LAYER


func _process(_delta: float) -> void:
	# The height of the light itself, moon included: this is the fill of a sun low behind the
	# houses, and under the moon it stays off.
	light_energy = strength * FinishedCorner.dusk(sun.global_basis.z.y)
	visible = light_energy > 0.01
