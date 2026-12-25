<!-- PROTOTYPE - NOT FOR PRODUCTION -->
# Godot 4.8: lo streaming del motore a confronto con il nostro

**Domanda:** conviene passare dalla 4.7.2 alla 4.8 per avere lo streaming delle texture già pronto?
**Risposta breve:** no, non ora e non per questo motivo. Funziona e copre bene i materiali normali, ma è sperimentale, arriva sempre un po' in ritardo e chiede una LimboAI più nuova.

## Misure
Stesso corridoio di `livelli/`: 42 texture, 960x540, stesso cammino di 70 m e poi il salto. Disco simulato a 500 MB/s, 60 fotogrammi al secondo simulati. "Sfocato visibile" = almeno un pixel diverso di oltre 8 su 255 dalla versione tutta caricata. Memoria delle sole texture, tutto caricato: 672 MB (rimisurato con la 4.8).

| | Nostro, tetto 256 | 4.8, tetto 256 | 4.8, senza tetto (di serie) |
|---|---|---|---|
| Memoria media / picco, 9 m/s | 226 / 251 MB | 212 / **273** MB | 405 / 611 MB |
| Memoria media / picco, 5 m/s | 222 / 251 MB | 212 / **273** MB | non provato |
| Fotogrammi sfocati visibili, 9 m/s | 1 / 466 | 57 / 466 | 32-37 / 466 (due prove) |
| Fotogrammi sfocati visibili, 5 m/s | 0 / 840 | 20 / 840 | non provato |
| Differenza massima in cammino, 9 m/s (0-255) | 17 | 112 | 102 |
| Dopo il salto, ultimo fotogramma sfocato visibile | 42° | quasi tutto a posto al 46°, ma **una mappa resta sfocata** per tutti i 120 osservati | 14° (ma aveva ancora molto in memoria) |
| Passo più lungo sul thread principale | 14 ms (`step`, macchina carica); scambio 3,6 ms | 0,4 ms, solo scambi (vedi sotto) | 0,2 ms |

- **Perché arriva tardi:** il motore chiede un livello solo quando un pixel lo mostra già; poi sale un livello alla volta, rileggendo ogni volta tutta la catena. Noi chiediamo 0,4 s prima. Quando i livelli sono arrivati, l'immagine è uguale (differenza massima 1).
- **Perché una mappa resta sfocata:** superato il tetto del 5%, il motore scende sotto il 95% (243 MB) e la richiesta che manca non ci sta. Rimedio: un tetto più largo del necessario.
- `flush_texture_streaming()`, 6 fotogrammi dopo il salto e senza tetto, non ha migliorato niente (15 fotogrammi contro 14).
- **I tempi sul thread principale non sono alla pari.** Il nostro comprende le decisioni in GDScript; il loro solo gli scambi arrivati fra due disegni, non quelli durante il disegno. Le decisioni della 4.8 stanno su un altro thread: un vantaggio vero.

## Che cosa segue e che cosa no
Provato con `limits.tscn` (una texture 4K per caso, tutte bisognose del livello 0) e letto nel sorgente `4.8-stable`.

| Caso | Esito |
|---|---|
| Materiali standard, MultiMesh, mesh con scheletro, shader nostri con `UV` | funziona |
| Shader con coordinate del mondo | resta al livello 3 (512 px per una 4K), finché non si scrive `STREAMING_LOD` nello shader. Con quella riga funziona, ma lo shader non è più adatto alla 4.7 |
| Shader che moltiplica le `UV` | carica più del necessario: guarda le `UV` prima della moltiplicazione |
| Decal, interfaccia | restano al livello 3: servono texture importate nel modo normale |
| Texture array | non seguite (quindi il terreno di Terrain3D) |
| Texture non compresse o senza perdita | l'importatore non le offre: comprime sempre, salvo HDR. Mancano anche il limite di misura e l'opzione senza mip |
| Esportazione | un `.pck` con texture streamed funziona (Linux, eseguito con l'editor; modelli di esportazione non provati) |
| Codice | la classe è `StreamedTexture2D`, non `CompressedTexture2D`; `get_image()` dà la misura piena; `has_alpha()` dice sempre no |

- **Va reimportato tutto:** ogni texture passa a "Texture2D Streamed" (file `.stex`). Quelle normali funzionano come prima, senza streaming. Da noi: 313 texture compresse con mip in `assets/`; 28 shader su 94 non nominano `UV` e vanno controllati.
- **Impostazioni** (`rendering/textures/streaming/`): `enabled` (al riavvio), `memory_budget_enabled` e `memory_budget_mb` (spento, 512), `min_lod` 0, `max_lod` 3, `max_ops_per_second` 200, `inactivity_decay_rate_ms` 5000. Nessuna precedenza né anticipo da script.
- **Costo della misura sulla scheda:** nessun passaggio in più; ogni pixel dei materiali seguiti calcola il livello e scrive in un buffer (4 byte per materiale, riletto al massimo ogni 30 ms). **I millisecondi sulla 1660 non sono noti.** Una segnalazione aperta parla di materiali 4 volte più cari su Apple M4 (125124).
- **Altre segnalazioni aperte** (viste il 25/12/2026): 125316 calo di qualità applicato più volte, 124180 texture che non si aggiornano, 124229 decal.

## Rischio del passaggio alla 4.8
- **LimboAI 1.8.1: non supportata.** Il file dichiara un minimo (4.2) e nessun massimo, quindi si carica. Un albero e una macchina a stati minimi hanno funzionato senza schermo. Ma gli autori indicano 4.6-4.7 per la 1.8 e la 1.9 per la 4.8: va aggiornata prima.
- **Terrain3D 1.1.0:** dichiara minimo 4.5, si carica e crea il nodo. **Il disegno non è verificato**: la mia scena minima va in crash con lavapipe sia con la 4.8 sia con la 4.7.2.
- Aprire il progetto con la 4.8 riscrive file: solo in una copia. Anche la CI va cambiata. Gli altri addon e il gioco non sono stati provati.

## Raccomandazione
1. **Restare sulla 4.7.2** e tenere `livelli/` piccolo: in questo corridoio rispetta meglio il tetto e non si fa vedere.
2. **Riparlarne** quando i difetti 125316 e 125124 sono chiusi e LimboAI 1.9 è provata. Allora: copia del progetto, prova sulla 1660 con streaming acceso e spento, millisecondi e immagini.
3. Se si passerà per altri motivi, il motore può sostituire `livelli/` per gli oggetti; terreno, decal e `pagine/` restano a parte.

## Come è stato misurato
`bash run.sh <nome> --speed=9 --budget=256` (prima `make_stex.gd`, che riscrive le stesse texture di `livelli/`; 705 MB in `/tmp/flusso-48`). `SLOW=1 DISK=0 SCENE=limits.tscn bash run.sh limits` per i casi. Lavapipe impiega circa 0,3 s a fotogramma: `slow_world.c` rallenta l'orologio e il disco che il motore vede, così ogni fotogramma vale 1/60 s. Il disco e il tempo sono quindi simulati, come in `livelli/`; i dati "nostri" vengono dalle sue prove, non rifatte.
