## Where the drawn sole of each foot is, for every model with a skeleton of the pipeline: a few
## points of its underside. The bones alone do not tell how far heels, claws and toes reach, and
## the skin near the ankle follows the shin as well. Written by
## tools/godot/bake_creature_soles.gd: run it again when a model changes.
class_name CreatureSoles
extends Resource

const PATH := "res://src/gameplay/creatures/creature_soles.tres"

## File name of the model -> name of the bone -> [points in the space of the bone, the same in the
## space of the bone before it, how much each follows that one, the same in the space of the toes,
## how much each follows them].
@export var models: Dictionary[String, Dictionary] = {}


## The feet of the model that `skeleton` belongs to, by bone name; empty when it was not baked.
static func of(skeleton: Skeleton3D) -> Dictionary:
	if skeleton.owner == null:
		return {}
	var model := skeleton.owner.scene_file_path.get_file().get_basename()
	return (load(PATH) as CreatureSoles).models.get(model, {})
