## A weapon family: the shared moveset (Pole, Blade, Sling...).
##
## Weapons are many, movesets are few (design section 3). The moves here
## hold multipliers; a Weapon turns them into absolute attacks.
class_name WeaponFamily
extends Resource

@export var id: StringName
@export var display_name: String
@export var ranged := false
## How it shoots when carried in the hands (a bow); null for melee families and
## for the sling, which is always with Wren.
@export var shot: ShotProfile
## A shooting weapon held by the right hand (a crossbow); a bow is in the left.
@export var held_right := false
## Kinds of shots for `shot`, in the order the ammunition key steps through them.
@export var ammo: Array[SlingAmmoData] = []
## Worn on the hip while a weapon of this family is carried; its nodes
## QuiverArrow1..8 show the shots left.
@export_file("*.glb", "*.tscn") var quiver_scene_path := ""
## Light attack chain, in combo order.
@export var light_moves: Array[AttackData] = []
## Heavy attack; charged by holding when its `charge_time` is above 0.
@export var heavy_move: AttackData
## Heavy right after a light (piano del moveset, mossa 15). Null: `heavy_move`.
@export var heavy_followup_move: AttackData
## Light while sprinting (mossa 16). Null: first light.
@export var running_move: AttackData
## Attack in the air, active until landing (mossa 17). Null: none.
@export var air_move: AttackData
## Light right after a dodge (mossa 18). Null: first light.
@export var dodge_move: AttackData
## Light right after a parry or a perfect dodge (mossa 24). Empty: none.
@export var counter_move: AttackData
## Light next to a stunned creature (mossa 19). Empty: none.
@export var page_strike_move: AttackData
## Base stamina per swing before the haft's weight.
@export var base_stamina_cost: float = 10.0
## Start and end of the swing trail, in metres from the grip. A weapon can
## override it.
@export var trail_span := Vector2(0.6, 1.8)
## How far from the back a stowed weapon of this family rides, in metres.
@export var stow_lift: float = 0.0

## The models, read from disk only when something shows them (see LazyScene).
var quiver_scene: PackedScene:
	get:
		return LazyScene.fetch(quiver_scene_path)
	set(value):
		quiver_scene_path = LazyScene.path_of(value)
