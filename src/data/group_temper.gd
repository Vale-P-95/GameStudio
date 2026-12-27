## How a creature behaves in a fight with others while another one holds the attack.
##
## One per creature, inside its CreatureData. The characters come from the bestiary: the
## hodag bellows from afar, the kappa crowds in to wrestle, the mapinguari goes round
## behind (design/mechanics/scontri-di-gruppo.md). A creature alone never uses it.
class_name GroupTemper
extends Resource

## Metres from Wren at which it waits.
@export var ring: float = 6.5
## How close it dares to come when it cuts in and goes off again.
@export var near: float = 4.0
## Added to its claim on the next attack: the bold go first more often.
@export var boldness: float = 0.0

@export_group("What it does while it waits")
## Weights of each: they need not add up to anything.
## Walks an arc round Wren.
@export var circle: float = 1.0
## Goes round to Wren's back and stands there.
@export var flank: float = 0.4
## Runs in close, then away.
@export var probe: float = 0.4
## Stands, faces Wren and calls.
@export var menace: float = 0.4
## Stands and watches.
@export var watch: float = 0.4
## Seconds a call lasts.
@export var menace_time: float = 1.2
