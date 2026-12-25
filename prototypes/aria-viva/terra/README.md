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
| `land_flow.gd` | fa scorrere la nebbia di `flusso/` sul terreno vero e la passa ad `aria/` |
| `frozen_air.gd` | solo per tarare: tiene ferma la scena e ridisegna la sola aria |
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
- **Orli dei dirupi**: un argine basso (`cliffs` in `data/ground.json`) trattiene la nebbia sull'altopiano. Senza, restava appesa davanti alla parete.
- **Cose piccole** (sotto 0,8 m di altezza o 1,5 m di lato): non contano.

La terra si legge una volta sola, a pezzetti di 3 ms per fotogramma, e il conto gira su un altro filo. Dopo, seguire la camera vuol dire
ritagliare una mappa già pronta ogni 16 m (vicina) o 64 m (lontana).

## Che cosa si spegne mentre l'aria è accesa

Raggi dipinti (`LightShafts`), fogli di nebbia (`Mist`), nebbia semplice del motore e `--god-rays`. La nebbia del leshy, che chiude la vista per storia, resta.
Con `cloud_on_ground` maggiore di zero si nasconde anche `CloudShadows`: le nuvole le disegna l'aria, forti quanto quelle del gioco in quell'ora.
Nelle stanze l'aria si fa da parte. Se manca la cartella `aria/`, `apply` non cambia nulla e lo dice; se manca `flusso/`, non c'è nebbia bassa.

## Come segue la terra

- **Fondo della valle.** Cedar va da 4 a 180 m di quota. La foschia si misura dal fondo della valle intorno alla camera (`floor_reach_m`, `floor_share`), che si sposta piano (`floor_follow_s`).
  Se la camera salta (viaggio rapido, cambio di scena) prende subito il fondo nuovo e la nebbia si ridistribuisce.
- **Mappa delle ombre.** L'effetto legge la dimensione dal progetto, ma ogni terra ha la sua: finché l'aria è accesa il progetto dice quella vera, poi torna com'era.

## Tarare

In `data/<terra>.json`:

| Blocco | Che cosa regola |
|---|---|
| `keys` | per ora del giorno: `sigma` e `height` (foschia bassa), `far_sigma` (aria lontana), tinte, `sun_gain` e `shade_gain` (luce nell'aria al sole e in ombra), `flow_gain` (quanta nebbia che scorre). **Ogni riga deve avere tutte le voci** |
| `effect` | i numeri di `aria/living_air_settings.gd`, passati così come sono |
| `flow` | i numeri di `flusso/`: freddo, perdite, giri di partenza |
| `quality` | 1 = media di `aria/`; 0 = piena |

Per provare tanti numeri in fretta, `scatti.gd` con `ordini=/percorso/ordini.json` resta aperto e legge elenchi di foto (le voci sono in testa al file):
`"gela": true` tiene ferma la scena, poi `"fermo": true` con `"dati": {...}` ridisegna solo l'aria: circa 0,15 s a fotogramma invece di 10-25.

## Scattare prima e dopo

```
GAME=/home/user/banco /home/user/GameStudio/prototypes/aria-viva/terra/scatta.sh vista=gola modo=oggi,aria misura=960x540
```

Non si copia niente nel gioco: Godot apre il progetto del gioco e prende il nostro programma con il percorso completo. Per questo non serve
togliere `.gdignore`, né importare di nuovo.

| Argomento | Valori | Se manca |
|---|---|---|
| `vista` | `gola`, `gola_guado`, `gola_sole`, `bosco_sole`, `villaggio` (Cedar), `gola_ponte` (Eight Vales), separate da virgola | tutte |
| `ora` | per esempio `7` o `17.5` | quella scritta in `data/views.json` |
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

L'aria è accesa su Cedar e sulle Eight Vales, nel progetto vero, senza toccare i file del gioco. Foto in `out/` (`cedar_*`, `vales_*`).
Le foto "aria" sono fatte tenendo ferma la scena e ridisegnando l'aria per 32 fotogrammi: è la stessa aria, già assestata.

Provato nel gioco (Cedar, `gola`, ore 11):
- **Ritorno**: 35 mila righe di stato (ambiente, luci, visibilità di ogni oggetto) identiche prima e dopo. Le foto non sono uguali punto per punto perché intanto le nuvole si spostano.
- **Ombre**: dove l'aria crede che batta il sole coincide a occhio con le ombre disegnate a terra (tronchi, ponte, felci). Non c'è un numero.
- **Altre viste**: provate sulla valle finta, un ritratto con mondo suo non sporca l'aria. Una seconda vista sullo **stesso** mondo prenderebbe anche lei l'aria: oggi il gioco non ne ha.

Misure con `metro/resa.py --vista bosco` (prima → dopo, voluto fra parentesi). I riquadri di queste viste li abbiamo scelti noi:

| | Letto della gola 8:30 | Bosco 8:30 | Guado 12:30 | Gola 11:00 |
|---|---|---|---|---|
| B1 il nero vicino sale di (≤ 2) | **9,0** | **10,1** | **4,9** | 2,7 |
| B2 nero lontano meno vicino (30-40) | -1 → **14** | 3 → 24,5 | -8 → **5** | 7 → **8** |
| B6 aria al sole meno ombra (18-28) | 3 → 40 | - | 2 → 12 | - |
| B7 distanza fra le tinte (≥ 5) | 0,7 → 33 | - | 9 → 17 | - |
| B8 raggio / accanto, in alto (3-6) | 0,8 → 3,5 | - | - | - |

In grassetto i bocciati. Restano bocciati anche quasi tutti gli scalini fra i piani (B3) del guado e della gola: i tronchi lì sono tutti vicini fra loro.

## Difetti aperti

- Il primo piano si schiarisce troppo la mattina (B1): si paga per avere i raggi. Da ridurre senza perderli.
- Alle 11 il fondo della gola è più grigio che azzurro: la tavola approvata ha `#7383AD`, noi `#6E6268`.
- A mezzogiorno dal guado i raggi quasi non si vedono.
- Eight Vales: guardata una sola inquadratura, alle 7:30 e alle 10:30. Notte, tramonto e pioggia non guardati in nessuna delle due terre.

## Differenze fra questo banco e il gioco vero

- Disegno in software: nessun tempo della scheda video. Memoria da `aria/README.md`: circa 21 MB in QHD (qualità media) più circa 10 MB di nebbia, **stimati**.
- MSAA 4x invece di 2x: in software con 2x la profondità arriva vuota e tutto si copre di nebbia. **Da verificare sul PC con 2x.**
- Texture a 1024, senza filtro anisotropo sul suolo; mancano personaggi, audio e interfaccia; la pioggia parte a metà (errori nel registro, non dell'aria).
- I puntini neri sulle corde dei ponti ci sono anche senz'aria.
