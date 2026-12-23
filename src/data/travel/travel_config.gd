## Numbers of travel on the map (D-062, design/mechanics/piano-spostamenti.md).
## One instance: `src/resources/travel/travel_config.tres`.
class_name TravelConfig
extends Resource

## Marks a guide asks for one trip (armi-oggetti-valuta.md, section 9).
@export var fare: int = 5
## Sprint speed on a road Wren has already walked, out of combat (m/s).
@export var road_speed: float = 9.0
## Seconds to go from the sprint to the full road speed.
@export var road_ramp: float = 0.6
## How close to a road counts as being on it (m).
@export var road_reach: float = 3.0
## A walked stretch is learnt once Wren is this far from it (m): a new road is never fast.
@export var learn_distance: float = 30.0
## Length of the stretches a road is cut into (m).
@export var stretch: float = 4.0
