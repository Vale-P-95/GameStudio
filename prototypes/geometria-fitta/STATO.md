# Geometria che si infittisce da vicino: stato al 25/12/2026

In pausa per il limite di consumo. Tutto è prototipo, spento nel gioco. Nessun millisecondo è stato misurato su una scheda vera.

| Cartella | Esito nel cloud |
|---|---|
| `minuteria/` | Ciottoli, foglie, rametti ed erbette veri attorno alla camera: il guadagno visivo più forte. 546 mila triangoli in terza persona, 34 MB. Manca la prova su un terreno del gioco. |
| `scaglie/` | Scaglie e scandole che escono dalla superficie già dipinta. Netto da vicino sul Tarantasio, moderato sul tetto. Molto da vicino il fianco ricorda l'acciottolato. |
| `suddivisione/` | Arrotonda oggetti tondi con pochi triangoli (secchio, giara, sassi). Non serve a case e assi, da evitare sui personaggi. |
| `grappoli/` | Modelli da 2 milioni di triangoli senza salti; conviene solo entro 3 m circa. |
| `vertici-che-scivolano/` | Nessun salto né crepa con mesh normali; conviene solo da vicino su oggetti grandi e densi. |

Studi: `docs/ricerche/geometria-fitta/`, `docs/tech/geometria-gpu-godot-4.7.md`.
Viste vere del gioco e lanciatore: `/mnt/project-files/geometria-fitta/vista.tgz`. Lì il difetto peggiore è il suolo piatto, poi muri, tronchi e scale di pietra.

## Prossimi passi

1. Controllo indipendente di matematica, codice e resa (3 sotto-agenti), non ancora fatto.
2. `minuteria` sulle Pianure vere, con prima e dopo alla stessa inquadratura.
3. `suddivisione` su una lista di oggetti tondi; `scaglie` su una seconda creatura.
4. Scheda in `docs/TECNICHE.md`, indice delle fonti in `docs/ricerche/geometria-fitta/README.md`, pull request.
5. Misura in QHD con Wren in scena e memoria video, solo per la versione finale.
6. Da verificare: il margine fisso (1,2 m) di `src/rendering/instance_sieve.glsl` potrebbe scartare poco quando la camera si muove.
