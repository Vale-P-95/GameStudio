# Prova delle creature nei livelli - 23/12/2026

Commit provato: 5b1b25ed. PC: GTX 1660 SUPER. Tutto con `res://tools/godot/creature_level_check.tscn`.
Nessun SCRIPT ERROR o SHADER ERROR in import, scatti, misure e film.

- `tavole/<creatura>_ore12.jpg`: game, side, front, feet alle 12.
- `tavole/sera_notte_game.jpg`: viste game alle 18.5 e alle 23.
- `json/<creatura>_fight_<ink|noink>.json`: 40 s di combattimento alle 12, con e senza contorno.
- `film/`: `fight cinema seconds=14 hour=12`, a 30 fps, a velocità normale e rallentati 2x.
- `creature_level_check.patch`: aggiunge `physics_ms` (media, p95, p99, max) al json; prima c'era solo il massimo.

Attenzione:
- la finestra non arriva a 1920x1080 (risulta 1172x648, i film 1152x648).
- il tempo per frame è fermo a 16,67 ms nonostante `--disable-vsync`, quindi c'è un tetto a 60 fps. La "percentuale oltre 16,7" è solo oscillazione attorno al tetto.
