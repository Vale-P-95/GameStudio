## How a material of a finished room looks: the textures it wears and how it takes the light.
class_name RoomLook
extends Resource

## First part of the name of its textures in assets/art/environments/narrows_porto; empty: none.
@export var texture := ""
## Repeats of the texture for each one the mesh was unwrapped for.
@export var repeats := 1.0
## The texture has its grain the other way from the unwrapping: turned by a quarter.
@export var turned := false
## Evens out how dark the texture is, so that the colour of the vertices is the one that is seen.
@export var gain := Vector3.ONE
## The blue of its ORM texture says where there is paint: only there it takes the vertex colour.
@export var painted := false
## The texture again, four times smaller, over itself: keeps its grain sharp under the nose.
@export_range(0.0, 1.0) var fine := 0.0
@export var normal_depth := 1.0
## Water: how fast its ripples run along the unwrapping (m/s); 0 for everything that stands still.
@export var flow := 0.0
## Multiplies the roughness of the texture.
@export var roughness := 1.0
## Multiplies the blue of the ORM texture, or stands alone without one.
@export_range(0.0, 1.0) var metallic := 0.0
## Seen from both sides, and lit through.
@export var cloth := false
@export var through := Color.BLACK
