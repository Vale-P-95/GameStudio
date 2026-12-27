## What Wren carries into a scene that has no FieldInteraction, such as the castle: the weapons and
## the belt she chose, and what her passive skills give her. Without it she would arrive bare.
class_name TravellerKit
extends RefCounted


## Dresses `player`, just built by her scene, with the kit of this game.
static func carry(player: Player) -> void:
	var catalog := ItemCatalog.new()
	FieldInteraction.bind_belt(player, GameSession.stores, catalog)
	var base := player.stats
	player.stats = base.duplicate() as PlayerStats
	player.tools.skills = GameSession.skills
	SkillEffects.apply(player.stats, base, GameSession.skills)
	player.stamina.max_stamina = player.stats.max_stamina
	player.stamina.current = player.stamina.max_stamina
	ArsenalFit.apply(player, GameSession.arsenal)
