# Terra: l'aria attaccata al gioco vero

Questa cartella è il ponte fra i prototipi dell'aria e le terre del gioco. È **spenta di fabbrica**: nessun file del gioco la richiama
e nessun file del gioco è stato toccato. Si accende da fuori, si spegne, e tutto torna com'era.

## I pezzi

| File | Che cosa fa |
|---|---|
| `ground_top.gd` | dice all'aria dove appoggiarsi: quota del suolo (o dell'acqua) e cima di ciò che ferma il vento, in due mappe che seguono la camera: vicina 256² a 2 m, lontana 256² a 8 m |
| `ground_job.gd` | il conto vero, fatto a parte per non fermare il gioco |
| `air_settings.gd` | ora, sole, vento e pioggia del gioco → numeri dell'aria |
| `data/cedar_deep.json`, `data/eight_vales.json` | tutti i numeri dell'aria di quelle due terre: **si tarano qui**, non nel codice |
| `data/ground.json` | regole per case, ponti e alberi |
| `attach.gd` | `LivingAir.apply(terra)` accende, `LivingAir.remove(terra)` spegne |
| `land_fill.gd`, `land_fill.glslinc` | foschia e nebbia bassa sul terreno vero, date al volume |
| `land_flow.gd` | fa scorrere la nebbia di `flusso/` sul terreno vero |
| `scatti.gd`, `scatta.sh`, `data/views.json` | la stessa inquadratura prima e dopo |
| `prova.gd` | prova di soli numeri |
| `prova_aggancio.gd` | accende e spegne l'aria sulla valle di prova e controlla che torni tutto a posto |

## Le due mappe

- `near_heights`, `far_heights` (RG32F): rosso = suolo, verde = cima degli ostacoli, in metri del mondo. Dove non c'è nulla sono uguali.
- `near_marks`, `far_marks` (RGBA8): rosso = attrito dei tronchi, verde = chioma sopra la testa, blu = acqua, trasparenza = ponte o gronda.
- `near_flow`, `far_flow` (RGBA32F, solo con `flusso/`): le stesse quote più l'attrito, nella forma che `flusso/` chiede.
- `window(false)` e `window(true)`: angolo x, angolo z, lato, lato di una cella.

Regole scelte:
- **Alberi**: mai muri. I tronchi rallentano l'aria; la chioma è stimata dal tronco (i modelli delle foglie non si leggono).
- **Ponti e gronde**: l'aria ci passa sotto. Se invece il pezzo in alto è chiuso tutto intorno da muri, è il tetto di una casa e la casa è piena.
- **Acqua**: l'aria poggia sul pelo dell'acqua, non sul fondo (pozza, fiumi e ruscelli scritti nel file della terra).
- **Cose piccole** (sotto 0,8 m di altezza o 1,5 m di lato): non contano.

La terra si legge una volta sola, a pezzetti di 3 ms per fotogramma, e il conto gira su un altro filo. Dopo, seguire la camera vuol dire
ritagliare una mappa già pronta ogni 16 m (vicina) o 64 m (lontana).

## Che cosa si spegne mentre l'aria è accesa

Raggi dipinti (`LightShafts`), fogli di nebbia (`Mist`), nebbia semplice del motore e `--god-rays`. La nebbia del leshy, che chiude la vista per storia, resta.
Nelle stanze l'aria si fa da parte. Se manca la cartella `volume/`, `apply` non cambia nulla e lo dice; se manca `flusso/`, la nebbia bassa resta ferma.

## Scattare prima e dopo

```
GAME=/home/user/banco /home/user/GameStudio/prototypes/aria-viva/terra/scatta.sh vista=gola modo=oggi,aria misura=960x540
```

Non si copia niente nel gioco: Godot apre il progetto del gioco e prende il nostro programma con il percorso completo. Per questo non serve
togliere `.gdignore`, né importare di nuovo.

| Argomento | Valori | Se manca |
|---|---|---|
| `vista` | `gola`, `gola_guado` (Cedar), `gola_ponte` (Eight Vales), separate da virgola | tutte e tre |
| `ora` | per esempio `7` o `17.5` | quella del confronto: 11, 12,5 e 10,5 |
| `modo` | `oggi`, `aria`, `ritorno` (dopo averla spenta: deve essere uguale a `oggi`) | `oggi,aria` |
| `misura` | `960x540` | `960x540` |
| `attesa` | fotogrammi prima dello scatto | 40 |
| `uscita` | cartella | `terra/out/` |
| `quote` | `1` disegna anche le quote dall'alto | 0 |
| `bassa` | `1` = qualità bassa del gioco | 0 |

Con una scheda video vera usa lo schermo; senza, disegna in software (lento): `LIMIT=3000` sono i secondi massimi, `SOFTWARE=1` lo forza.
Su Windows, dalla cartella del gioco: `godot --path . --rendering-method forward_plus --resolution 1920x1080 -s C:/percorso/aria-viva/terra/scatti.gd -- vista=gola`.

Disegno delle quote: grigio = suolo (più chiaro = più alto), blu = acqua, rosso = ostacolo, verde = alberi, giallo = ponte o gronda. Il nord è in alto.

## Prove

```
godot --headless --path prototypes/aria-viva -s terra/prova.gd
SIZE=320x180 LIMIT=900 ./scatto.sh terra/prova_aggancio.gd -- valle 7 8
```

## Stato

Non ancora provata con l'aria accesa su una terra vera del gioco. `attach.gd` aggancia `volume/`: va spostato su `aria/`. Vedi `../STATO.md`.
