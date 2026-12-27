## The lands keep their models and paints in shared caches, so that a hundred houses load one mesh.
## A cache outlives its land: without this, the marsh would stay in video memory inside the castle.
class_name LandMemory
extends RefCounted


## Empties the caches of the land just left. Call it once that land is freed and before the next
## one is built; what is still in use elsewhere stays alive on its own.
static func release() -> void:
	KitLibrary.forget()
	KitSurface.forget()
	TreeLibrary.forget()
	GradualLevels.forget()
	CliffDressing.forget()
	SinkProps.forget()
	PropVariety.forget()
	SentinaProps.forget()
	Machine.forget()
