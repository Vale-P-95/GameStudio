# Collaudatore automatico

Wren percorre da sola una terra con il suo vero controller (gradini, scavalcamenti, nuoto) e scrive un resoconto dei difetti in ordine di gravità, con posizione, mappa e foto. Riunisce ciò che facevano a pezzi `level_walker`, `verify_*`, `hollow_plains_walk` e `popin_walk`, che restano per i controlli mirati.

I difetti sono osservazioni, non verdetti: il codice di uscita è 1 solo se il giro non si è potuto fare.

## I comandi

Nel cloud, senza scheda grafica (percorsi, collisioni, materiali, errori del registro):

```sh
godot --headless --fixed-fps 60 --path . res://tools/godot/playtester/playtester.tscn -- stillmere /tmp/giro
```

Un giro intero di Stillmere dura circa mezz'ora di calcolo: si divide in processi da 2 GB di memoria l'uno e si riunisce alla fine.

```sh
P="godot --headless --fixed-fps 60 --path . res://tools/godot/playtester/playtester.tscn -- stillmere"
$P /tmp/giro/sentieri nosurvey grid=0 &
$P /tmp/giro/fuori-1 nopaths nosurvey part=1/2 &
$P /tmp/giro/fuori-2 nopaths nosurvey part=2/2 &
wait
# Gli oggetti: con la scheda simulata, perché senza scheda le copie dei massi non hanno posto.
VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json xvfb-run -a godot --fixed-fps 60 --path . \
  res://tools/godot/playtester/playtester.tscn -- stillmere /tmp/giro/oggetti nopaths grid=0 photos=0
$P /tmp/giro/tutto merge=/tmp/giro/oggetti,/tmp/giro/sentieri,/tmp/giro/fuori-1,/tmp/giro/fuori-2
```

In Cedar Deep e Hollow Plains la scheda simulata supera i 16 GB di memoria: lì il controllo degli oggetti si fa con OpenGL (`--rendering-method gl_compatibility --rendering-driver opengl3` al posto di `VK_ICD_FILENAMES=...`), che basta per sapere dove stanno le copie.

Le foto dello stesso giro, con la scheda simulata dal processore:

```sh
VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json xvfb-run -a godot --path . --rendering-method forward_plus \
  --fixed-fps 60 --resolution 960x540 --audio-driver Dummy res://tools/godot/playtester/playtester.tscn \
  -- stillmere /tmp/giro from=/tmp/giro/resoconto.json
```

Sul PC, i sentieri con foto e fluidità (dura quanto la camminata vera, circa mezz'ora per Stillmere). `grid=0` salta il fuori strada, che si fa nel cloud. Lo strumento mette da parte la sincronia verticale, il limite di fotogrammi e la finestra scelti dal giocatore, senza salvare nulla:

```sh
godot --path . res://tools/godot/playtester/playtester.tscn -- stillmere C:/Dev/gs_bench_out/giro size=2560x1440 grid=0
```

Sul PC, i lampi (legge ogni immagine, quindi non misura i tempi): la stessa riga con `--fixed-fps 60`, la parola `flashes` in fondo e **un'altra cartella di uscita**, altrimenti copre il resoconto dei tempi.

Sul PC, un ramo contro main, in 1080p e QHD, a giri alternati, con verdetto:

```sh
godot --headless --path . --script res://tools/godot/playtester/compare_views.gd -- <cartella main> <cartella ramo> stillmere <cartella di uscita> views=village,hodag rounds=2
```

Tutte e due le cartelle devono contenere questo strumento. Basta Godot, Python non serve.

## Il controllo generale

Oltre alle terre lo strumento prova ciò che sta loro intorno. Il piano è in `production/qa/piano-controllo-generale.md`.

```sh
G="godot --headless --fixed-fps 60 --path . res://tools/godot/playtester/playtester.tscn --"
$G stillmere /tmp/giro/stillmere-dentro check=rooms,uses,creatures   # 2-5 minuti a terra
$G gear /tmp/giro/gear             # vestiti, armi, oggetti e attrezzi di Wren
$G creatures /tmp/giro/creatures   # le creature su un piano di prova
$G sentina /tmp/giro/sentina       # il dungeon, dall'ingresso alla sala grande
$G all /tmp/giro/elenco gather=/tmp/giro/stillmere/tutto,/tmp/giro/stillmere-dentro,/tmp/giro/gear
```

L'ultima riga scrive `elenco.md`, `elenco.json` e `elenco.html` (un file solo, con le foto): ogni difetto una volta, dal più grave, con tutte le sue posizioni. Se manca un resoconto si ferma, perché un elenco con un buco sembra un gioco senza difetti.

Le zone accanto alle tavole, sul PC (nel cloud luci e ombre sono semplificate), con un elenco da compilare per ogni coppia:

```sh
godot --path . res://tools/godot/playtester/playtester.tscn -- narrows C:/Dev/gs_bench_out/tavole plates size=1920x1080
```

`plates=main` fa solo i posti principali. Coppie, inquadrature e tavole senza un posto nel gioco sono in `plates.json`.

Terre: `stillmere`, `cedar_deep`, `hollow_plains`, `eight_vales`, `floe`, `narrows`, `scrivenhold`.

| Parola | Cosa fa |
| --- | --- |
| `paths=a,b` | percorre solo questi sentieri |
| `grid=<m>` | passo della griglia fuori strada (25; 0 la salta) |
| `nosurvey` | salta il controllo degli oggetti |
| `nopaths`, `part=<i>/<n>` | salta i sentieri; fa solo una parte del fuori strada: per dividere il giro in più processi |
| `merge=<cartella>,<cartella>` | non apre la terra: un solo resoconto da quelli delle parti |
| `photos=<n>` | numero massimo di foto (60) |
| `from=<resoconto.json>` | non cammina: fotografa i difetti di un giro già fatto |
| `size=<l>x<a>` | misura della finestra |
| `limit=<minuti>` | dopo tanti minuti chiude il gioco, se il giro non è finito (180) |
| `flashes` | cerca i lampi invece di misurare i tempi |
| `check=rooms,uses,creatures` | non cammina: interni, oggetti usabili, creature della terra |
| `check=camera` | non cerca blocchi: guarda la telecamera in tutta la terra (vedi sotto); con `sentina <cartella> camera` fa lo stesso nella Sentina |
| `camera=walk,turn,fight,aim,shore,rooms` | con `check=camera`: solo quelle prove |
| `paths=<nome>,<nome>`, `rooms=<nome>,<nome>` | con `check=camera`: solo quei sentieri, solo le porte che portano a quelle stanze |
| `plates`, `plates=main` | fotografa le zone accanto alle loro tavole |
| `gather=<cartella>,<cartella>` | con `all` al posto della terra: l'elenco unico |
| `selfcheck` | prova il collaudatore su difetti messi apposta; uscita 1 se non li vede |

## Cosa segnala

| Tipo | Gravità | Quando |
| --- | --- | --- |
| blocco, muro invisibile | critico | sul sentiero non passa in nessun modo; invisibile se lì non si vede nulla. Se esiste un giro più largo il testo dice quanto si allontana: grave oltre 12 m, medio sotto. Lieve se il sentiero finisce proprio lì. Grave se girandogli intorno cade sotto il terreno, medio se davanti non c'è niente di riconoscibile |
| trappola | critico | fuori strada non esce in otto direzioni, nemmeno saltando |
| caduta sotto il terreno, stato bloccato | critico | finisce sotto la mappa, o resta 10 s nella stessa mossa |
| cade dal percorso | medio | resta sotto il piano del sentiero |
| caduta alta | medio o lieve | cade da circa 4 m o più |
| posizione rotta | grave | un oggetto con posto o misura non validi |
| spostata, avviso nel registro | lieve | una scena la porta altrove; un avviso del motore |
| errore nel registro, materiale mancante, bordo aperto | grave | con lo script e la riga che lo causano |
| intralcio | medio o lieve | passa solo aggirando o saltando |
| senza collisione | medio o lieve | oggetto visibile all'altezza del corpo che Wren attraversa; medio se è grande e vicino a un sentiero |
| pop-in | medio | sparisce di colpo quando a schermo è alto almeno 40 punti su 1080 |
| scatto, zona pesante, lampo | grave o medio | solo con una scheda grafica vera |

## La telecamera

`check=camera` gioca la terra guardandosi intorno come una persona e misura la telecamera a ogni fotogramma. Le prove: i sentieri (guardandosi intorno e poi solo avanti), un giro della vista sul posto, un nemico finto che gira intorno a Wren agganciato, la mira con la fionda, il bordo dell'acqua, le stanze arredate. I totali per prova sono in `telecamera.json`.

| Tipo | Quando |
| --- | --- |
| scatto della telecamera | in un fotogramma la distanza da Wren cambia di colpo; conta la quota di distanza: critico oltre il 35%, grave oltre il 12%, medio sotto |
| telecamera che trema | va avanti e indietro più volte in mezzo secondo |
| sobbalzo | la vista si sposta di lato o in alto di colpo |
| dentro un oggetto, sott'acqua, dentro Wren | l'obiettivo è in un muro, sotto la superficie, nel corpo |
| addosso | sta a meno di un metro da Wren |
| Wren fuori vista o nascosta | lei non si vede, o c'è qualcosa davanti |
| nemico fuori vista, nascosto, dietro Wren | con l'aggancio attivo |
| percorso nascosto, mira coperta | la strada davanti, o il punto mirato, coperti da qualcosa vicino alla telecamera |

```bash
$G hollow_plains /tmp/giro/telecamera check=camera camera=turn,fight   # 3-4 minuti
$G hollow_plains /tmp/giro/case check=camera camera=rooms part=1/4      # un quarto delle stanze
```

Si lancia con `--headless --fixed-fps 60`: a passo fisso due giri uguali danno gli stessi numeri. Senza scheda grafica le copie degli oggetti ripetuti non hanno posto, quindi "per cosa" si spinge può mancare; le collisioni ci sono tutte. `tools/godot/film_camera.tscn` filma lo stesso punto con due versioni del gioco.

## Cosa non vede

Durante la camminata creature e scene sono tolte: le provano `check=creatures` e `check=uses`. I dialoghi si aprono ma non si leggono fino in fondo; lo scontro con la ruota della Sentina si avvia e si dà per vinto; la bellezza di un'inquadratura resta all'occhio. Le foto fatte con la scheda simulata hanno luci e ombre semplificate: servono a riconoscere il punto, non a giudicare la resa. Il salvataggio del giocatore non viene toccato (usa `user://playtester`).

## Il PC di Valerio

Le corse sul PC le lancia solo la sessione che gestisce le misure. Valerio ha detto sì a una sola notte di prova, il 24/12/2026: ogni altro uso automatico chiede un nuovo consenso.
