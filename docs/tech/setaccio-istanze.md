# Setaccio delle istanze e lente dei costi

Stato al 24/12/2026: prototipo, **spento**. Nessun livello lo usa: lo accende solo la scena di prova. Entra nel gioco se sul PC guadagna almeno 1 ms, senza picchi peggiori, e dopo che Valerio ha visto il confronto.

## Il problema

Alberi, cespugli, erba alta e sassi sparsi sono divisi in celle larghe 16-64 metri, una MultiMesh per cella. Per ogni cella Godot fa una scelta sola:

- se un angolo è nell'inquadratura, disegna tutta la cella;
- il livello di dettaglio dell'elemento più vicino vale per tutti gli altri;
- quello che sta dietro una casa o una parete si disegna lo stesso.

Il contatore di Godot non lo fa vedere: per una MultiMesh con livelli di dettaglio conta i triangoli di **una** sola istanza (`render_forward_clustered.cpp`, 4.7.2). Per questo c'è la lente.

## La lente dei costi

`tools/godot/cost_lens/`: per ogni inquadratura elenca gli oggetti in ordine di triangoli, e per ognuno quanti sono fuori vista (`outside`), nascosti (`hidden`) o più fini di quanto la loro distanza chieda (`finer`), più il costo nelle ombre. Dà osservazioni, non giudizi.

```
tools/godot/model_lab/godot_forward.sh --path . res://tools/godot/cost_lens/cost_lens_run.tscn -- <terra> <vista,vista> <cartella> [larghezza=2560]
```

È un conto di triangoli, non di millisecondi. Funziona anche nel cloud.

## Il setaccio

`src/rendering/instance_sieve.gd` e `.glsl`. Prima di ogni fotogramma un programma di calcolo guarda ogni pianta e ogni sasso da solo:

1. è fuori dall'inquadratura o oltre la sua distanza: non si disegna;
2. è dietro qualcosa nella profondità del fotogramma prima (`far_depth.gd`), con un margine per lo spostamento della camera: non si disegna;
3. altrimenti riceve un livello di dettaglio. Erba e sassi quello della loro distanza; alberi e cespugli quello che il motore dà oggi a tutta la cella, perché da un livello all'altro perdono rami e si vedrebbe.

Tutte le celle di un tipo diventano poche chiamate di disegno indirette, scritte dalla scheda grafica. `take(terra, ambiente)` prende in carico, `give_back()` rimette tutto com'era.

Restano al motore: ombre, collisioni, erba ad anelli attorno al giocatore, pezzi dei kit con un nodo per livello, gruppi sotto le 24 istanze.

## Conti nel cloud

Triangoli della camera a 2560 di larghezza, in migliaia. "Prima" è la lente; "dopo" toglie quelli presi in carico e aggiunge quelli scelti dalla scheda.

| Inquadratura | Triangoli prima | dopo | in meno | Chiamate prima | dopo | Differenza media dell'immagine (su 255) |
|---|---|---|---|---|---|---|
| Pianure, borgo | 7048 | 2925 | 58% | 1359 | 1108 | 2,19 |
| Pianure, borgo_alto | 5176 | 2723 | 47% | 1404 | 1135 | 0,96 |
| Pianure, piazza_alto | 2675 | 2101 | 21% | 2164 | 2135 | 0,29 |
| Cedar Deep, cantiere | 4004 | 2535 | 37% | 3665 | 1481 | 0,10 |

Le immagini con e senza setaccio sono in `production/qa/evidence/setaccio-istanze/`.

## Da misurare sul PC

```
tools/godot/model_lab/godot_forward.sh --path . res://tools/godot/instance_sieve_probe.tscn -- hollow_plains borgo,borgo_alto,piazza_alto <cartella>
tools/godot/model_lab/godot_forward.sh --path . res://tools/godot/instance_sieve_probe.tscn -- cedar_deep cantiere,segheria_alto <cartella>
```

Alterna spento e acceso tre volte per vista, poi un giro completo della camera per i picchi. Scrive `sieve_<terra>.json` con millisecondi della scheda, fotogramma mediano e p99, chiamate e memoria video.

## Limiti noti

- Le immagini nel cloud hanno già le tinte delle foglie corrette (PR a parte): senza quella correzione i cespugli vicini cambierebbero colore, perché il setaccio porta la tinta giusta.
- Prendere in carico una terra costa circa un secondo nel cloud: andrà fatto durante il caricamento.
- Le chiome si disegnano prima delle altre trasparenze. Raggi di luce, nebbia e acqua risultano al posto giusto nelle viste provate; da riguardare sull'acqua vicina.
- Nel cloud i millisecondi non valgono: il disegno software non dice nulla sulla GTX 1660 Super.
- Il disegno software non ha due campioni per pixel: con MSAA 2x la profondità torna vuota. Le due scene di prova spengono l'MSAA solo lì.
- Una cosa coperta nel fotogramma prima e scoperta di colpo (svolta secca dietro un muro) può arrivare con un fotogramma di ritardo. Il margine copre lo spostamento della camera, non una porta che si apre.
- Le ombre pesano quanto la camera (borgo_alto: 3,7 milioni di triangoli). È il passo successivo.
- La memoria video sale: le istanze stanno anche nelle liste della scheda, una per livello. Nelle Pianure la prima prova dava 50 MB in più.

## Fonti

`research_notes/Ottimizzazione Godot senza perdere qualità/FONTI.md`, sezione "Scelta di cosa disegnare fatta dalla scheda grafica".
