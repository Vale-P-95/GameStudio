# Film delle animazioni di Wren in Godot

Prova a sé, fuori dal gioco: Wren nuovo, con i materiali definitivi e la luce dei Narrows, esegue le sei animazioni da più inquadrature.

- `regia.gd`, `regia.tscn`: le 20 inquadrature. Dopo `--`: `solo=corre` una mossa sola, `salta=20` un fotogramma ogni venti, `avvio=2` meno attesa iniziale.
- `palco.gd`: banchina, luce, inquadrature e pose lette dai file delle animazioni.
- `gira.gd`: controlla tutto, prova un secondo di film, poi gira un filmato per mossa: `Godot --headless --path <cartella> -s res://gira.gd`. L'esito è in `film/<data>/esito.txt`.
- `prepara.gd`: monta altrove la cartella dei film dai file del repository.
- `anim/`: le sei animazioni base, i dati dei due colpi e la spada definitiva (LFS, 38 MB). Non sono nel gioco.

Da soli non partono: prima si monta la cartella, che contiene anche modello, texture e shader di [`definitivo/`](../../assets/art/3d/characters/wren/definitivo/LEGGIMI.md) e le superfici di `library3d/`. Servono i file LFS scaricati e 6 GB liberi.

```
Godot --headless --path <repo>/prototypes/wren-animazioni -s res://prepara.gd -- dove=<cartella nuova>
Godot --headless --path <cartella nuova> -s res://gira.gd
```

In alternativa la stessa cartella sta nel pacchetto `wren/animazioni/pacchetto-pc/wren-film.zip` dei file del progetto. In ogni inquadratura resta sempre la stessa versione del modello.
Inquadrature provate nel cloud: [tavola](../../production/qa/evidence/wren-definitivo/film-inquadrature.jpg).
Come nascono le animazioni: [TECNICHE](../../docs/TECNICHE.md#salti-capriole-e-colpi-da-movimento-catturato).

## Prove brevi
`prova.tscn` legge `prova.json` (elenco di scene o di pose ferme, formato in testa a `prova.gd`) e salva i fotogrammi in PNG nella cartella data con `dove=`. Serve per confronti prima e dopo e per le pose chiave, senza rifare tutto il film.
Una scena con `seq` mette più mosse in fila e muove anche occhi e palpebre. `salti.tscn` fa lo stesso su una banchina con un varco di 4,6 m e un bordo alto 3 m, con la traiettoria di salto del gioco.
