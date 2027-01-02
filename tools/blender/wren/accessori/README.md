# Stivali, cintura e bracciale di Wren sul corpo nuovo

Si montano sopra camicia, calzoni, farsetto e giacca. [Come funziona](../../../../docs/tecniche/wren.md#stivali-cintura-e-bracciale), [piano](../../../../design/art/wren-vestiti-piano.md). Approvati da Valerio (D-129); non sono nel gioco.

## Che cosa serve

- Lo stesso Python e la stessa cartella di lavoro di [vestiti](../vestiti/README.md), con i dati del farsetto e dei calzoni in `ve/`. Servono gli script di `vestiti/` e `corpo-nuovo/` nella versione con la giacca.
- Risultati già pronti (griglie, texture, prova Godot, pose) in `/mnt/project-files/wren/vestiti-nuovi/accessori/lavoro.tgz`.

## Ordine

| Comando | Che cosa fa | Scrive |
| --- | --- | --- |
| `stivale.py` | forma dal piede, pieghe del gambale (circa 35 s) | `ve/stivale.npz` |
| `monta.py prepara [x]` | tutti i pezzi con pesi, forme correttive e texture; con `x` senza texture | `ve/accessori.pkl`, `texture/` |
| `monta.py unisci <personaggio.glb> <uscita.glb> [leggero]` | aggiunge i pezzi, infila i calzoni nello stivale, toglie i piedi; `leggero` salta capelli e camicia | il GLB |
| `tavole.py <tavola-3.png> <cartella>` | riferimento, prima e dopo, dalle foto `/tmp/prima_NN.png` e `/tmp/dopo_NN.png` | `13-tavola-*.jpg` |
| `tavole_farsetto.py <tavola-3.png> <cartella>` | farsetto corto: riferimento, prima e dopo, due lunghezze, pose | `14-farsetto-*.jpg` |

`pezze.py` contiene le parti comuni: griglie, cordoni, bordi del cuoio, punti, fori e fogli di texture. `vedi3.py` è un'anteprima veloce senza Godot. Nelle foto si spengono `wren_camicia_sotto`, `wren_camicia_maniche`, `wren_farsetto_sotto` e `wren_calzoni_laccio`, coperti dai capi sopra.
