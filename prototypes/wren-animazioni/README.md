# Film delle animazioni di Wren in Godot

Prova a sé, fuori dal gioco: Wren nuovo, con i materiali definitivi e la luce dei Narrows, esegue le sei animazioni da più inquadrature.

- `regia.gd`, `regia.tscn`: le 18 inquadrature. Dopo `--`: `solo=corre` una mossa sola, `salta=20` un fotogramma ogni venti, `avvio=2` meno attesa iniziale.
- `film.gd`: banchina, luce e pose lette dai file delle animazioni.
- `gira.gd`: controlla tutto, prova un secondo di film, poi gira un filmato per mossa: `Godot --headless --path <cartella> -s res://gira.gd`. L'esito è in `film/<data>/esito.txt`.

Da soli non partono: modello, texture, shader e animazioni stanno nel pacchetto `wren/animazioni/pacchetto-pc/wren-film.zip` dei file del progetto. La scelta fra Human Shaders e materiale normale è quella del gioco e dipende dalla distanza.
Come nascono le animazioni: [TECNICHE](../../docs/TECNICHE.md#salti-capriole-e-colpi-da-movimento-catturato).
