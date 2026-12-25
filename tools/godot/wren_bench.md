# Banco di confronto di Wren

Ogni versione di Wren (clip, modello, pesi, codice dell'animator) va ripresa qui, con le stesse mosse, camere e luce.
Il banco usa il giocatore vero del gioco (`player.tscn` con vestito, stoffe e animator) comandato da un copione.

## Come si usa

Nella copia del progetto che contiene la versione da provare:

```sh
GODOT=/percorso/godot tools/godot/wren_bench.sh nome-versione            # tutte le mosse
GODOT=/percorso/godot tools/godot/wren_bench.sh nome-versione --moves=jump_still,jump_run,roll
```

Per portare il banco in un altro ramo:
`git fetch origin claude/project-thread-72y6x4 && git checkout FETCH_HEAD -- tools/godot/wren_bench.* tools/audit/wren_motion_check.py`

In cloud senza scheda grafica (llvmpipe): `apt-get install mesa-vulkan-drivers`, oppure, più veloce,
`WREN_BENCH_DRIVER="--rendering-method gl_compatibility --rendering-driver opengl3"`. Due versioni da
confrontare vanno riprese con lo stesso motore grafico.

Escono `nome.mp4` (velocità vera) e `nome_slow.mp4` (metà velocità) in `/tmp/wren_bench`. Quattro riquadri:
lato, davanti, dietro, primo piano del braccio destro. I quadri di pavimento sono larghi un metro: un piede
d'appoggio che ci scorre sopra scivola.

Mosse: `idle walk run sprint brake turn_back jump_still jump_run roll poses`.
`poses` ferma le clip e mette le articolazioni al limite (braccia alte, gomiti, polsi, anca, ginocchia, busto):
serve a giudicare modello e pesi senza dipendere dalle animazioni.

Per provare clip candidate senza importarle né toccare l'animator:
`--clips=/percorso/a.glb[,b.glb] --map=GameClip:NuovaClip[:allunga[:da:a]],...`
`allunga` è la velocità naturale della nuova andatura divisa per quella che l'animator si aspetta
(camminata 1,6, corsa 3,0, scatto 3,9 m/s); `da:a` taglia la clip in secondi.

## Controllo delle clip, articolazione per articolazione

```sh
python3 -I tools/audit/wren_motion_check.py <clip.glb> [clip ...]
```

| Difetto | Misura | Limite |
| --- | --- | --- |
| Gomma | lunghezza delle ossa | cambia al massimo dell'1% |
| Gomma | torsione dell'avambraccio / del polso (non ci sono ossa di torsione) | 60° / 50° |
| Scombinato | gomito o ginocchio al contrario / fuori dal suo piano | 10° / 25° |
| Scombinato | un'articolazione in 1/30 s | 45° |
| Scombinato | piega del polso | 65° |
| Mani | piega di ogni falange | 100° |
| Ginocchio | di fronte, verso l'interno rispetto alla linea anca-piede | 4 cm, 2 cm nelle andature |
| Ginocchio | di fronte, verso l'esterno (solo andature) | 6 cm |
| Polso (andature) | mano fuori dalla linea dell'avambraccio | 8° |
| Camminata | chi tocca terra per primo | il tallone, di almeno 0,5 cm più basso dell'avampiede |
| Camminata | pianta in appoggio | tallone e avampiede entro 2 cm |
| Testa (andature) | sguardo sotto / sopra l'orizzonte | 8° / 10° |
| Testa (andature) | inclinazione di lato, media sul ciclo | 2° |
| Testa (camminata) | sguardo medio dall'orizzonte | 5° |
| Rigido (andature) | ginocchio, oscillazione del braccio, gomito, bacino, torsione busto-bacino | almeno 50°, 20°, 10°, 2 cm, 6° |

Una clip che non passa non entra nel video per Valerio, a meno che il numero sia spiegato dal gesto
(per esempio il polso in un colpo di lama). I limiti non sostituiscono l'occhio: peso, anticipo, contatto
dei piedi e silhouette si giudicano sul video.

## Frenata

`brake` rilascia lo stick e non suona nessuna clip di frenata. `Move_Stop` parte invertendo
direzione: si prova con `--moves=turn_back`. L'animatore usa una copia rinforzata della clip,
fatta all'avvio: per scambiarla si usa `--map=combat_Move_Stop:NuovaClip`.
