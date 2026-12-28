## Which plant grows where on a stretch of the shore. Written by
## tools/blender/narrows_porto_verde/angolo_marea.py.
class_name ShorePlanting
extends Resource

## The plant at each place: the name of its mesh without the level (armeria_a).
@export var kinds: PackedStringArray
## Where it takes root, with its turn and size: the wall stands behind it.
@export var places: Array[Transform3D]
