# Verifica matematica delle ombre d'orizzonte

Prove: `verifica/verifica.py` (25 s; uscita in `verifica/esito.txt`). `campo.py` trascrive campo, mip, compute e lettura;
`verita.py` calcola i raggi esatti su scatole, ellissoidi, tronchi e suolo (suolo a passo 0,25-0,5 m).
Celle da 1,5 m come nelle Hollow Plains (1536 m / 1024). Sole minimo 11 gradi, come in `day_night_cycle.gd:189`.
Limite: e una trascrizione numpy, non l'uscita della scheda; la scena e sintetica. I percorsi sono in `ramo di lavoro/src/rendering/`.

## Giudizio
La geometria di base e giusta: piano d'ombra `g - d*tan`, unione degli intervalli delle chiome, verso del sole, `skip`, uv e celle, mip.
Sulla scena intera a 11 gradi (58% dell'area in ombra) la soglia sbaglia su 2,1% di area (ombra falsa) + 2,8% (persa).
Presi da soli, pero: case +15% di area d'ombra, alberi +30%, colline -5%. Una parte dell'eccesso viene dalle celle da 1,5 m, non da un difetto.

## Difetti confermati, in ordine di gravita

### 1. Torri e muri alti e sottili perdono l'ombra lontana (alta)
`horizon_shadow.glsl:37-44`. I solidi sono letti con filtro lineare sui mip: fra due centri di texel l'altezza si dimezza, e il passo (fino a 1,41 texel) puo saltare la punta.
- Torre larga 6 m, alta 90 m, letta a 240 m: altezza d'ombra fra -0,01 e 1,01 volte la vera secondo l'allineamento (cioe a volte sparisce). Larga 3 m, alta 30 m, a 86 m: 0,50-1,00.
- Muro da 4,5 m: persa il 13,5% della lunghezza d'ombra se alto 40 m, il 24% se alto 60 m. Da 3 m alto 20 m: 10%.
- Case e alberi normali (10 m, ombra 51 m a 11 gradi) restano quasi tutti al livello 0: il difetto del passo li tocca poco.

Correzione provata: `level = ceil(log2(stride/cell))`; suolo da `field_linear.r`, solido da `field_nearest.g` quando supera R di oltre 0,5 m, e il massimo dei due. Ombra persa 0% in tutti i muri provati, torri 0,98-1,03. Costo: una lettura in piu per passo; ombra falsa nella scena da 2,05 a 2,38%.

### 2. Anello d'ombra falso attorno alle chiome sospese (alta)
`horizon_shadow.gdshaderinc:27-34`, con le sentinelle -4 di `horizon_shadow.glsl:33,65`. Base e cima sono interpolate con (-4, -4) prima del confronto: la banda scende e attraversa il suolo.
- Fra una cella con banda 1,8-6,8 m (suolo in luce) e una vuota (in luce) il buio arriva a 0,96.
- Una chioma 6x6 m, 3-8 m: 16,7 m2 di ombra falsa contro 168 giusti a 11 gradi; 6,1 contro 74 a 30 gradi; 0 a 62.

Correzione provata: confronto su ognuna delle 4 celle, poi interpolazione del risultato (come il PCF; `textureGather` o `texelFetch`). Ombra falsa 2,05 -> 1,86% a 11 gradi, 2,14 -> 1,92% a 25. A 62 gradi l'ombra persa sale da 0,31 a 0,52%. Costo: 8 letture invece di 2 per mappa (5 gather).

### 3. Manca la meta esterna della penombra (media)
`horizon_shadow.glsl:46` e `:50`. Si tiene il punto piu ALTO: sul piano il suolo vicino (d = una cella, v = -0,29 m) batte sempre un ostacolo lontano appena sotto l'orizzonte. Resta `solid_d` = 1,5 m, quindi penombra minima. Per le chiome `n.x > 0` taglia allo stesso modo. La luce salta invece di sfumare.
- Blocco alto 60 m, ombra lunga 309 m: fra due celle vicine la luce passa da 1,00 a 0,47. Corretto: salto massimo 0,29.
- A 31 m il difetto non si vede (i minimi di 0,3 m coprono tutto).

Correzione provata: con `w = clamp(d*penumbra, 0.3, 8)` e `r = (v - 0.35)/w`, tenere il massimo di `r < 1 ? r : 1 + (v - 0.35 - w)`; per le chiome `n.x > -wc`, e uscita dal ciclo a `max_height - drop - h0 < max(solid, 0) - wc`. Il push constant va allargato per `penumbra` (32 -> 48 byte).

### 4. Il tronco abbassa la base della chioma (media)
`horizon_field.gd:94-96`. I punti del tronco oltre 1,2 m contano come chioma: la cella del tronco (0,5 m veri) diventa un muro largo 1,5 m da 1,2 m in su, e la luce non passa sotto.
- Con la base presa solo dalla chioma: ombra falsa 2,05 -> 1,79% a 11 gradi e 2,14 -> 1,88% a 25; persa +0,07 a 11 gradi (l'ombra dei tronchi).

Correzione: escludere le superfici o i materiali del tronco dal campione; se la mesh e unica, scartare i punti entro un raggio dall'asse sotto la base della chioma.

### 5. Tetti bucati nelle mesh grandi o ingrandite (media, dipende dalle mesh)
`horizon_field.gd:17,84,154`. Al massimo 2000 punti, e l'area e quella della mesh NON scalata.
- Celle senza tetto: 30x20 m 3,6%; 60x40 m 45%; 200x100 m 90%; mesh 6x4x1 m in scala 10: 93%. Fino a 12x10 m: 0%.
- Non ho misurato quali mesh vere superano il limite. Nelle Hollow Plains le rocce arrivano a scala 3,3 (`hollow_plains_dressing.json`): densita 11 volte minore.

Correzione: area moltiplicata per la scala (nuvola per mesh e fascia di scala) e limite legato alle celle coperte, oppure rasterizzare i triangoli nelle celle.

### 6. Lo scarto fisso di 0,35 m accorcia le ombre (media-bassa)
`horizon_shadow.gdshaderinc:26`. E verticale: a 11 gradi vale 0,35/tan = 1,8 m di ombra in meno; sulle colline l'ombra perde il 5% dell'area. Il bordo di un muro alto 6 m risulta 2,6 m piu corto (scarto + griglia).
Con 0,10: ombra persa 2,83 -> 2,25% a 11 gradi e 0,94 -> 0,56% a 25; falsa +0,08 a 11, -0,06 a 25. Prima di abbassarlo, controllare i LOD di Terrain3D: li `pos.y` puo scostarsi dal campo (non provato). In alternativa, per il solo terreno, fissare `agl` senza usare `pos.y`.

### 7. L'aggiornamento e quasi continuo (media-bassa, costo)
`horizon_shadow_map.gd:16-20`. Il sole gira a 0,28 gradi/s alle 7 e alle 17,8: la soglia di 0,25 gradi scatta ogni 0,9 s, ma un giro dura 46 fotogrammi (0,77 s a 60/s, 1,53 s a 30/s). Alba e tramonto sono quindi quasi sempre in calcolo o in dissolvenza (due mappe lette), e a 30/s la mappa resta indietro.
Correzione: righe e dissolvenza legate al tempo, non ai fotogrammi, e costo misurato in questo stato.

### 8. Minori
- **Larghezza della penombra** (`inc:29`): `d*0,012` e verticale e uguale a ogni elevazione. A 11 gradi, a 103 m, il modello pieno da una fascia di 10,7 m contro 4,5 veri. Il termine fisico e circa `0,0046*d/cos^2(elevazione)`. Puo essere una scelta di stile.
- **Passaggio con Godot** (`horizon_shadows.gd:82`, `fade_start` 0,85): per ostacoli vicini il buio scende a 0,82 a 53,4 m sull'asse, a 1,00 gia a 30 gradi dall'asse. Quasi invisibile. Si chiude finendo `hs_view_fade` a 51 m.
- **`growth` = 0** (`horizon_shadow.glsl:36`): 400 passi finiscono a 600 m, un muro da 200 m a 690 m non fa ombra. Con 0,025 bastano 140 passi. Limitare `growth` o legare i passi a `size`.
- **Sole sotto l'orizzonte**: tutto in ombra, senza errori, ma il ciclo arriva al bordo del campo. Nel gioco non succede (minimo 11 gradi).

## Verificato senza difetti
- **Luna**: usa la stessa luce, quindi la mappa la segue. Il salto da ovest a est cade con energia vicina a zero.
- **Sole allo zenit**: nessuna divisione per zero.
- **Formati**: RGBA16F contro 32 bit cambia la luce al massimo di 0,0014 a terra e 0,0076 a 10 m. Il filtro lineare su RGBA32F e facoltativo in Vulkan: va controllato con `texture_is_format_supported_for_usage`/scheda minima, non provato qui.
- **Dimensioni**: `_centre`, `_index`, uv del compute e della lettura coincidono anche con 1,5 m. Fuori dal campo la marcia si ferma: rilievi oltre la terra non fanno ombra.
- **Terreno in pendenza**: suolo da solo, ombra falsa 0,02%; i massimi dei mip non creano auto-ombra visibile.

## Ordine consigliato
1, 2 e 4 insieme (forma dell'ombra), poi 3 e 6 (bordi), poi 5 dopo aver contato le mesh oltre il limite.
