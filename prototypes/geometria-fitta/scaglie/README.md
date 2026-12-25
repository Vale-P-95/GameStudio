# PROTOTYPE - NOT FOR PRODUCTION: scaglie cresciute sulla pelle

**Ipotesi.** Geometria vera, cresciuta dalla pelle di un modello animato, fa leggere il Tarantasio come pelle viva di rettile, da vicino e a 4 m.
**Stato.** Confermata a occhio su `confronto.jpg` (a sinistra il gioco oggi, a destra con le scaglie, stessa camera), con renderer software. Nessun tempo GPU misurato.
**Uso consigliato.** Creature a scaglie. **Non** i tetti: sulla casa dell'erborista le tavole guadagnano poco o peggiorano; il codice resta (`host=tetto`), l'uso no.

## Come funziona

1. **Semina, una volta sola** (`semina/creatura.py`). Ogni scaglia è un punto su un triangolo della pelle, con contorno di 16 raggi.
2. **Ogni frame, sulla GPU.** Un compute deforma i vertici con le ossa, un altro sceglie le scaglie visibili e scrive tre liste indirette (128, 32, 8 triangoli) con passaggio continuo.
3. **Crescita.** Sotto 4 px la scaglia non c'è, a 10 px è intera (Tarantasio). A crescita zero ha il colore della pelle dipinta.

La pelle del Tarantasio:

- **File sfalsate.** Le celle dipinte erano grandi e rotonde. I nuovi semi si dispongono (40 giri di rilassamento) con una distanza allungata lungo il corpo e
  "a losanga": 1,6:1 sul fianco, 1,4:1 sul dorso, 12 cm di mediana. La taglia cresce con continuità verso ventre e dorso e cala sugli arti. Angoli vivi smussati.
- **Vernice senza le vecchie righe.** Ogni scaglia ha una pezza 24×24 presa dalla pelle. I semi del pittore (`squame.py`) si ricavano esatti, quindi le sue righe si tolgono
  dal colore e dal rilievo. Restano nell'alfa e svaniscono mentre la scaglia cresce.
- **Sovrapposizione.** Punta 1,38 della cella, larghezza 1,2 (stretta del 15% in punta), radice 1,1, alzata 0,03/0,14, cresta e solchi fini. Ombra sotto la fila sopra.
  Con i valori della revisione (alzata -0,02/0,11, larghezza 1,10) fra una scaglia e l'altra si vedeva la pelle vecchia.
- **Normali.** Seguono la pelle con una quadrica per scaglia.
- **Escluse**: testa (primo 16,5% della lunghezza), spine, artigli, pinna, pieghe troppo strette. Piastre del ventre come dipinte.

## Numeri

19.760 scaglie. Triangoli aggiunti a 2560×1440, camera verso il fianco (tutto intero: 2.529.280):

| 1 m | 2 m | 3 m | 4 m | 8 m | 16 m | 32 m |
|---|---|---|---|---|---|---|
| 51.520 | 182.304 | 231.240 | 150.400 | 113.616 | 92.112 | 43.704 |

**Carrellata** 18 → 2 m, 40 frame a 640×360, contro tutte le scaglie intere al doppio della risoluzione (differenze 0..255):

| | Differenza media | Scatto massimo del quadro | Blocco 24 px: 99° percentile / massimo |
|---|---|---|---|
| Tecnica | 6,91 | 1,04 | 8,1 / 22,9 |
| Accese di colpo | 6,48 | 1,80 | 9,9 / 20,9 |
| Sola pelle | 10,33 | 0,78 | 11,7 / 32,2 |

Lo scatto del quadro cala del 42%; nel blocco peggiore la crescita **non** aiuta.

| Memoria | Byte |
|---|---|
| Pezze colore e normali, BC7 con mipmap | 30,5 MB (122 MB sciolte; PSNR colore 47,6 dB, normali 35,7 dB) |
| Liste, dal numero di scaglie dell'ospite | 3,6 MB (per 5.000 elementi: 1,2; prima 7,7 fissi) |
| Vertici, indici, semi, tabelle | 3,8 MB |
| Profondità condivisa a 1440p (metà risoluzione, lontano e vicino) | 22,4 MB, una per ambiente |

Correzioni, con la prova:

- **Distacco in cammino**: `get_global_transform_interpolated()`. Ospite a 1,4 m/s con 10 passi di fisica al secondo: 0,00 cm (14 cm con `global_transform`); immagine identica a quella ferma (`task=walk`).
- **Scaglie nascoste**: margine dall'oggetto più vicino davanti, proiezione esatta della sfera anche ai bordi, raggio vero del contorno, moto dell'ospite animato contato intero.
  Giro a 7 m/s: fino all'8% di triangoli in meno; in 15 frame su un solo frame qualche pixel isolato diverso, media 0,0000 (`task=hidden`).
- **Ospite nascosto, liberato o tolto** (`remove_host`): zero elementi, memoria restituita; si può riaggiungere (`task=leave`).
- **Una sola mappa di profondità** per più `SurfaceGrowth`; sparisce con l'ultima.
- **Normali al bordo contro la pelle**: mediana da 5,9° a 2,3°, 90° percentile da 19,4° a 8,4°.
- **Ossa**: scarto massimo dalla formula 0,44 mm su 20.965 vertici.

## Limiti

- Nella piega del gomito restano poche schegge appuntite. Le piastre del ventre sono lisce.
- Al confine con la testa si passa in circa un metro alle celle dipinte. A 1440p, fra circa 12 e 30 m, le scaglie frontali svaniscono e torna l'aspetto a ciottoli della texture:
  per toglierlo va ridipinta la pelle con questi semi.
- Da vicinissimo la vernice è morbida: la pelle ha circa 8 mm per texel. Le scaglie sono più grandi e più regolari di quelle del concept, e la pelle resta più chiara.
- A 3 m sono 231.000 triangoli per una creatura: con più draghi insieme serve un tetto (`room`).
- Il gioco esportato non sa comprimere in BC7: `task=pack` va lanciato con l'editor, una volta, dopo la semina.
- Nessun vettore di movimento: con FSR2 possibili scie. Non provato. Non provati LOD1/LOD2 dell'ospite e più copie.
- Ombre delle scaglie spente. All'uscita Godot segnala una texture non liberata.

## Rifare i dati

Python con numpy, scipy, trimesh, opencv, Pillow. `D` è la cartella dei dati (`data=`; predefinita `DEFAULT_OUT` in `scripts/bench.gd`). Picco di memoria 1,5 GB.

1. Copiare i file veri (non i puntatori LFS) in `D/game/`: `tarantasio.glb` e `tarantasio_rigged.glb` da `assets/art/creatures/tarantasio/`;
   per il tetto la casa e le texture `surface_cedar_shakes_*` da `assets/art/3d/environments/cedar_deep/`, con lo stesso percorso.
2. `python semina/immagini.py D/game/tarantasio_rigged.glb D/host/tex`
3. `python semina/creatura.py D/game D/host/tex/T_Tarantasio_BC.png D/host/tex/T_Tarantasio_N.jpeg D/tarantasio.celle`
4. `godot --path . -- host=tarantasio task=pack data=D`
5. Solo per il tetto: `python semina/tetto.py <casa.glb> M_surface_cedar_shakes <albedo.jpg> <normal.jpg> D/tetto.celle`

Banco: `godot --path . -- host=tarantasio|tetto|tail|roof task=show|look|dolly|motion|steps|counts|verify|walk|hidden|leave|pack|shadow out=<cartella> data=D [only=fianco,dorso]`.
Numeri della carrellata: `python semina/confronta.py <cartella> tarantasio`. Tavola: `python semina/tavola.py <cartella> confronto.jpg` (dopo `look`, `motion`, `steps`).
