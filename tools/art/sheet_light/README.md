# Modelli compagni per la luce nelle tele

`bake_sheets.py` prepara i modelli che il gioco carica quando LightInCloth è acceso: la tela (o pelle, o carta) diventa una superficie a parte, `M_SHEET`, che lo shader può attraversare con la luce. I modelli di oggi vengono solo letti. Serve soltanto numpy.

## Cuocere un pezzo

```bash
# 1. Guardare di che pezzi è fatto il modello: centro, area, dorso, colore, cella dell'atlante, materiale
python3 -I tools/art/sheet_light/bake_sheets.py list floe/floe_small_tent
# 2. Scrivere la ricetta in recipes/<famiglia>.json
# 3. Cuocere: tutti i livelli di dettaglio insieme, meno di un minuto
python3 -I tools/art/sheet_light/bake_sheets.py bake floe_small_tent
python3 -I tools/art/sheet_light/bake_sheets.py bake --family floe
# Prove dello strumento
python3 -I tools/art/sheet_light/test_bake_sheets.py
```

Opzioni, prima del comando: `--models <cartella environments>` se qui i GLB sono puntatori LFS, `--out <cartella>` per provare senza toccare il repository, `--recipes <cartella>`.
Uscita: 0 tutto bene; 1 un controllo fallito, non scrive nulla e dice dove guardare il risultato; 2 ricetta impossibile, con il motivo.
Dopo ogni cottura **guardare il pezzo** da due lati, oggi accanto a nuovo: i controlli non vedono una piega brutta.

Scrive in `assets/art/3d/environments/sheets/<pezzo>/` i GLB (senza immagini) e `<pezzo>.json` per il gioco: `look`, `paint` (materiale di oggi che dà il colore alla tela) e, se ci sono, `shader`, `lamp`, `ribs`.

## La ricetta

```json
{"land": "floe", "pieces": {"floe_small_tent": {"kind": "tent", "cloth": {"cells": ["cloth"]}, "single": "skip", "thick": "skip", "lamp": "auto"}}}
```

| Campo | Significato |
|---|---|
| `kind` | `tent` telo teso e picchettato; `canopy` tettoia; `banner` drappo appeso; `sail` vela al vento; `hide` pelle rigida; `still` divide soltanto, forma di oggi; `lantern` carta di una lanterna, forma di oggi |
| `cloth` | come si trova la tela: `cells` (nomi o `[x0, y0, x1, y1]` in pixel dell'atlante 4K), `materials`, `pieces` (`[x, y, z, area]`, copiati da `list`). Si possono unire |
| `exclude`, `exclude_colour` | pezzi trovati che non sono tela, `[x, y, z, area]`; oppure tutti quelli di un colore, `[r, g, b]` come lo stampa `list` (la neve sulle tende: `[0.88, 0.95, 0.98]`) |
| `single`, `thick` | faccia senza dorso: `take` o `skip`; corpo chiuso spesso: `split` (prende la luce, forma di oggi) o `skip`. Senza risposta il pezzo è rifiutato |
| `min_area`, `thickness` | area minima di un telo (0,45 m²); distanza massima tra fronte e dorso (0,04 m) |
| `look` | `canvas`, `linen`, `paper`, `hide`, `wool` (valori in `sheets/looks.json`); `shader` ne cambia alcuni per il pezzo |
| `slack` | stoffa in più: 1.01 = 1%. Oppure `[larghezza, altezza]` |
| `push`, `wind`, `gravity` | vento lungo il lato esterno (negativo = verso l'interno), vento nel mondo, peso: in quote di gravità |
| `stiff`, `memory` | resistenza alle pieghe; quanto restano le pieghe già modellate |
| `pin` | la tela è ferma dove legno o corde sono più vicini di così (0,05 m) |
| `pins`, `pin_top`, `hem_held` | punti fermi `[x, y, z, raggio]`; fascia in alto ferma, in metri; tutto il bordo fermo |
| `foot`, `pegs` | sotto questa altezza la tela è picchettata, un picchetto ogni `pegs` metri |
| `follow`, `hold` | pezzi `[x, y, z, area]` che devono seguire la tela, o tenerla. Di solito non servono: toppe, cuciture e neve seguono da sole, legno e corde lunghe tengono |
| `edge`, `budget` | lato minimo dei triangoli (0,07 m); triangoli del pezzo intero rispetto a oggi (1,8; non oltre 2) |
| `max_move`, `box`, `max_bytes` | limiti dei controlli: spostamento della tela, dell'ingombro, peso del file |
| `lamp` | `"auto"` (centro della stanza) o `[x, y, z, raggio]` |
| `ribs` | stecche della lanterna in metri: `every`, `first`, `radius`, `sink` |
| `source`, `land`, `paint`, `note` | file di partenza se non è `<land>/<pezzo>/<pezzo>`; terra; materiale del colore; appunto |

## Cosa controlla

Rilegge il file scritto: nessuna immagine, nessun NaN, normali unitarie; ciò che non è tela identico numero per numero, salvo quello che è cucito sulla tela; legno fermo; pieghe nel legno non oltre 1 cm; toppe staccate dal telo; area e ingombro; UV2 in metri (0,8-1,25); colori nella stessa cella; triangoli e peso; stessa tela in ogni livello.

## Se qualcosa non va

- *nothing holds these sheets*: aggiungere `pins`, `pin_top` o `hem_held`.
- *the cloth moved* oppure pancia troppo profonda: meno `slack` e `push`; per una tettoia `hem_held`.
- *the recipe finds other pieces* in LOD1 o LOD2: usare `cells` o `materials` invece di `pieces`.
- *cannot tell the two sides*: `kind: "still"`, o `thick: "split"`.

## Limiti

Un solo colore di partenza per pezzo. Un solo nodo con una mesh, senza trasformazioni, scheletro o compressione. La tela non urta sé stessa né un altro telo. UV2 ha giunture tra zone piane diverse: niente motivi continui da un lato all'altro. In LOD1 e LOD2 l'orlo non è scritto. Le ombre degli strati dietro valgono per la forma ferma.
