# Giro 2 - 23/12/2026, commit provato f1fd6cd0

GTX 1660 SUPER, finestra 1920x1080 (verificata nei json e negli scatti).
Nessun SCRIPT ERROR o SHADER ERROR in import, scatti, misure e film.

- `test_gdunit4.log`: 5 file di test, 31 casi, 0 errori, 0 fallimenti.
- `tavole/<creatura>_ore12.jpg`: viste game, side, front e feet alle 12.
- `tavole/sera_notte_game.jpg`: hodag, tarantasio, humbaba e sasabonsam alle 18.5 e alle 23.
- `json/*_ink.json`: fight alle 12 per 40 s, con il contorno.
- `json/*_noink.json`: ripetizione senza contorno, perché la GPU superava 16,7 ms. Humbaba è ripetuto per confronto.
- `film/`: `fight cinema seconds=14 hour=12` a 30 fps, a velocità normale e rallentati 2x. Escono a 1152x648 anche con `--resolution 1280x720`.
