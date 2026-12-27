# Strumenti di Velatura

Da una terra del gioco alla rete dentro Godot. Tutto gira sul processore, senza scheda grafica; serve PyTorch.
Che cos'è e che cosa abbiamo misurato: [docs/ricerche/velatura](../../docs/ricerche/velatura/README.md).

1. **Vedute e mappe dal cielo.** `godot --path . --rendering-method forward_plus --resolution 480x270 res://tools/godot/velatura/capture.tscn -- <terra> <zone_dir> <zone.json>`.
   `zone.json` è un elenco di `{"name", "centre": [x, z], "eyes": [[x, altezza, z, giro, inclinazione, angolo, ora], ...]}`. Se si interrompe, riparte dalla zona dopo.
   Con `"things": {"count", "seed", "models": [...]}`, `"land"` e un numero in `"eyes"` la zona si riempie di personaggi, creature e oggetti: serve anche la zona `land`, la stessa senza di loro, nella stessa cartella.
2. **Lezioni.** `python tools/velatura/lesson.py <zone_dir>/<zona> <lezioni>/<zona>.pt`, una per zona: quello che la rete vede, la risposta giusta e la luce calcolata prima.
3. **Allenamento.** `python tools/velatura/train.py <lezioni> rete.pt --held <zone tenute per la prova>`.
4. **Dentro Godot.** `python tools/velatura/export.py rete.pt` riscrive `src/rendering/velatura/`. `--lesson` e `--stem` scrivono la luce di una zona.
5. **Confronto.** `compare.tscn` disegna le stesse vedute con ogni tecnica; `python tools/velatura/judge.py` misura l'errore di ognuna e controlla che Godot e PyTorch diano gli stessi numeri. Con `--fixed-fps 60` le nuvole e il vento stanno quasi fermi fra uno scatto e l'altro: senza, le immagini non si possono confrontare. Le manopole si provano nel nome: `velatura+strength=0.5`.

`velatura.glsl.in` è lo shader da modificare: quello in `src/` è scritto dallo strumento.
Se si cambia una formula in `master.py` o `baked.py`, va cambiata anche lì, e il passo 5 lo controlla.

## Ricomporre l'immagine da meno punti

1. **Passeggiate.** `godot --path . --rendering-method forward_plus --fixed-fps 60 --resolution 960x540 res://tools/godot/velatura/rebuild.tscn -- <terra> <cartella> <passeggiate.json> record`: per ogni fotogramma i punti da cui parte `SplitShading` e l'immagine piena.
   I file `.raw` vanno ridotti in `.npz` con `python tools/velatura/shrink.py <cartella>`, anche mentre arrivano: pesano 18 MB l'uno.
2. **Imparare.** `python tools/velatura/weave.py <cartella> numeri.pt --kind numbers`. I numeri imparati si copiano in `src/rendering/split_shading.gd`.
3. **Confronto.** Lo stesso comando del passo 1 con `native,fsr2_67,split_50,split_67` al posto di `record`, poi `python tools/velatura/shrink.py <cartella> --judge`.

## Materiali più leggeri che sembrino uguali

`godot --path . --rendering-method forward_plus --fixed-fps 60 --resolution 960x540 res://tools/godot/velatura/simplify.tscn -- <terra> <cartella> <viste> [ingrandimento] [gradi in basso]`
apre la terra e aspetta. Ogni file `ask_<nome>.json` messo nella cartella è una variante di uno shader (testo vecchio, testo nuovo): torna l'immagine
di ogni vista con quella variante. Con ingrandimento 2,67 i punti sono quelli di QHD. Si confronta con `<vista>__again.png`; il primo giro,
`today`, può avere la luce ancora in assestamento.

Serve molta memoria: circa 20 GB fra memoria e disco di scambio per una terra intera nel cloud.
