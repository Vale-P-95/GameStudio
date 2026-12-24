## Aiming and shooting for Wren (piano del moveset, mosse 20-21): the sling,
## always with her, or the bow while it is the weapon in her hands.
##
## Split out of `Player`; it drives the player through `p`.
class_name PlayerShooter
extends RefCounted

var p: Player
## A shot left in this aim and the reload has not ended yet.
var fired := false
## Attacks of the weapon that shoots now, uncharged.
var quick_attack: AttackData
var aimed_attack: AttackData
var profile: ShotProfile
## The weapon that shoots now.
var weapon: Weapon
## The bow's arrows; null until a bow is equipped.
var quiver: SlingPouch
var _quick := false
var _on_release := true
var _reload_left := 0.0


func _init(player: Player) -> void:
	p = player


## Chooses what shoots: `held` when it is a bow, else the sling.
func equip(held: Weapon) -> void:
	var bow := held.family.shot != null
	weapon = held if bow else p.stats.ranged_weapon
	if weapon == null:
		quick_attack = null
		aimed_attack = null
		return
	profile = weapon.family.shot if bow else ShotProfile.from_sling(p.stats)
	quick_attack = weapon.build_attack(weapon.family.light_moves[0])
	aimed_attack = weapon.build_attack(weapon.family.heavy_move)
	if bow and (quiver == null or quiver.kinds != weapon.family.ammo):
		quiver = SlingPouch.new(weapon.family.ammo)


## True while the weapon in Wren's hands is a bow.
func has_bow() -> bool:
	return weapon != null and weapon.family.shot != null


## The shots the ammunition key steps through now.
func pouch() -> SlingPouch:
	return quiver if has_bow() else p.pouch


## True when this tick's presses ask for a shot. With a bow in her hands the
## attack buttons shoot too: light is the quick shot, heavy aims.
func wants_to_start() -> bool:
	if quick_attack == null:
		return false
	if p.input.sling_pressed:
		return true
	return has_bow() and (p.input.attack_light_pressed or p.input.attack_heavy_pressed)


func start() -> void:
	fired = false
	_quick = false
	_on_release = true
	_reload_left = 0.0
	if has_bow():
		p.weapon_drawn = true
	p._set_state(Player.State.AIM)


## A tap shoots a quick shot; the sling's breaks long creature windups. Holding
## aims over the shoulder and letting go shoots, stronger the longer Wren has
## aimed. A light press shoots and keeps aiming (letting go then only lowers
## the weapon); the guard cancels.
func process(delta: float) -> void:
	_reload_left = maxf(_reload_left - delta, 0.0)
	var held := _is_held()
	if not _quick and not held and p._state_time < profile.tap_time:
		_quick = true
	if _quick:
		p.velocity = MovementMath.approach(p.velocity, Vector3.ZERO, p.stats.acceleration, delta)
		if not fired and p._state_time >= quick_attack.windup:
			fired = _shoot(quick_attack, 0.0)
		if p._state_time >= quick_attack.windup + quick_attack.recovery:
			p._set_state(Player.State.MOVE)
		return
	if p.input.block_held or (not held and not _on_release):
		p._set_state(Player.State.MOVE)
		return
	if not held:
		# The rest of the state is the quick shot's follow-through.
		fired = _shoot(aimed_attack, charge())
		_quick = true
		p._state_time = quick_attack.windup
		return
	if _reload_left <= 0.0:
		fired = false
	var dir := MovementMath.camera_relative(p.input.move, p.camera_yaw)
	var speed := p.stats.walk_speed * profile.aim_walk
	p.velocity = MovementMath.approach(p.velocity, dir * speed, p.stats.acceleration, delta)
	p.visual.rotation.y = MovementMath.yaw_of(SlingAim.direction(p))
	if p.input.dodge_pressed and p._dodge_cooldown_left <= 0.0:
		p._try_dodge(dir)
	elif p.input.attack_light_pressed and _reload_left <= 0.0:
		fired = _shoot(aimed_attack, charge())
		_on_release = false
		_reload_left = profile.reload_time
		if has_bow():
			# Every arrow is drawn anew; a sling keeps whirling.
			p._state_time = profile.tap_time


## Aim charge 0-1: time spent aiming past the tap, over the charge time.
func charge() -> float:
	if p.state != Player.State.AIM or _quick:
		return 0.0
	var held := p._state_time - profile.tap_time
	if has_bow():
		held -= _reload_left
	return clampf(held / maxf(profile.charge_time, 0.01), 0.0, 1.0)


## How far the string is pulled, 0-1, for the bow's model and the arms.
func draw_amount() -> float:
	if p.state != Player.State.AIM or not has_bow() or fired or quiver.count(quiver.current()) == 0:
		return 0.0
	if _quick:
		return clampf(p._state_time / maxf(quick_attack.windup, 0.01), 0.0, 1.0) * 0.5
	# Quick at first, slower as the limbs stiffen.
	return 1.0 - pow(1.0 - charge(), 2.0)


## True while Wren aims over the shoulder.
func is_aiming() -> bool:
	return p.state == Player.State.AIM and not _quick and p._state_time >= profile.tap_time


func _is_held() -> bool:
	return p.input.sling_held or (has_bow() and p.input.attack_heavy_held)


func _shoot(attack: AttackData, power: float) -> bool:
	var ammo := pouch().current()
	if has_bow() and pouch().count(ammo) == 0:
		return false
	if attack == null or not p.stamina.spend(attack.stamina_cost):
		return false
	var launch := SlingAim.launch(p, power)
	p.visual.rotation.y = MovementMath.yaw_of(Vector3(launch[1].x, 0.0, launch[1].z))
	ammo = pouch().take()
	var shot := SlingAmmoData.load_shot(attack, weapon, profile, ammo, power)
	var stone := SlingStone.create(p, shot, launch[1], launch[1].length(), ammo)
	stone.gravity_scale = profile.gravity_scale
	stone.lifetime = profile.lifetime
	if has_bow():
		stone.quiver = quiver
	p.get_parent().add_child(stone)
	stone.global_position = launch[0]
	p.stone_thrown.emit(stone)
	return true
