# Studio: numeri, formule e verdetto

Studio delle fonti, 25/12/2026. Le sigle (G1, V7...) rimandano a [FONTI.md](../../research_notes/Streaming%20delle%20texture/FONTI.md), che dice anche quali documenti ho aperto. **Calcolo** = conto mio. **Da provare** = ipotesi. Niente è stato misurato sulla GTX 1660 Super.

## 1. La scoperta che cambia il piano
**Godot 4.8, uscito il 10/12/2026, ha già lo streaming per livelli** (sperimentale, spento di serie, Forward+ e Mobile) [G1, G6]. È lo stesso compito di `livelli/` e in parte di `bisogno/`. Noi siamo alla 4.7.2.

Come funziona [G1, G2]:
- Ogni pixel calcola il livello che serve; per ogni **materiale** resta il più dettagliato. I dati tornano alla CPU ogni 30 ms o più.
- Un thread sceglie i livelli, un altro legge il file, crea una texture nuova e sostituisce la vecchia. Non carica il solo livello mancante.
- Valori di serie: bilancio 512 MB (spento), 200 operazioni al secondo, livelli da 0 a 3, un livello in meno ogni 5 s senza richieste.

Che cosa non copre [G1]: texture array (**quindi il terreno di Terrain3D** [G8]), cubemap, 3D. Non riceve richieste da interfaccia e 2D. Il triplanare e le coordinate del mondo negli shader scritti a mano richiedono `STREAMING_LOD`.

Difetti aperti nelle copie lette [G5]: calo di qualità applicato più volte (correzione proposta); decal sfocate; texture che non si aggiornano; materiali circa 4 volte più costosi su Apple M4. L'ultimo è misurato solo su Mac: **sulla 1660 il costo non è noto**.

**Conseguenza**: `livelli/` va tenuto piccolo e usato come termine di paragone. Il lavoro che Godot non offre è in `pagine/`, `compressione/` e `oltre-4k/`. Il passaggio alla 4.8 va deciso a parte.

## 2. Quale livello serve (`bisogno/`)

**Dal pixel**, la regola di Godot 4.8 [G2]. `dx`, `dy` = variazione delle UV fra pixel vicini, `A` = anisotropia massima:
```
impronta2 = max(min(dx·dx, dy·dy), max(dx·dx, dy·dy) / A²)
livello   = floor(log2(sqrt(impronta2) * min(larghezza, altezza)))
```
Godot usa `A = 16` fisso. Il filtro di serie del motore è 4x [G7]: con 4x conviene `A = 4`, altrimenti si carica dettaglio che il filtro non usa (calcolo). Se si usa il filtro senza anisotropia, `A = 1`.

**Dalla distanza**, per il contratto del piano (calcolo, coerente con [S3]):
```
P       = altezza_disegnata / (2 * tan(fov_y / 2))
livello = log2(lato_texture * uv_per_metro * uv_scale * distanza / (P * scala_oggetto))
```
- `altezza_disegnata` è quella **prima** dell'ingrandimento (FSR), non quella dello schermo. Se il motore applica un bias ai livelli, va sommato.
- `distanza` = dal punto più vicino dell'ingombro. A distanza quasi zero il livello è 0.
- Vale per una superficie vista di fronte. Con anisotropia sufficiente resta buona anche di sbieco; senza, sovrastima il bisogno.
- Unity usa la **media** area mondo / area UV [S3]. Il nostro 95° percentile è più prudente, quindi costa più memoria. Misurare entrambi.

Con campo visivo 65° (quello del giocatore) e 1440 righe: **P ≈ 1130 pixel per metro a 1 m** (calcolo). Una 4K mostra tutto il suo dettaglio finché copre al massimo 3,6 m di superficie per ogni metro di distanza. Più di 4K serve solo su superfici più grandi di così e vicine: terreno, muri, rocce.

**Controllo**: vista a colori come Unreal: rosso 2 o più livelli mancanti, giallo 1, bianco giusto, ciano 1 di troppo, verde 2 o più [S1].

## 3. Memoria e scelta di chi ridurre (`livelli/`)

| Texture 4K a 8 bit per pixel, da livello | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| MiB (calcolo) | 21,3 | 5,3 | 1,3 | 0,33 |

- **Limitare i byte, non le operazioni.** 200 ricarichi al secondo di 4K sarebbero circa 4,2 GiB/s (calcolo). Partire da un tetto di pochi MiB per fotogramma e misurare.
- Salire un livello alla volta (3→0) carica 28 MiB invece di 21,3: **saltare direttamente** al livello giusto, se non serve un ripiego intermedio (calcolo).
- Durante lo scambio vecchia e nuova texture convivono: lasciare margine per la più grande in volo.
- **Isteresi**: Godot riduce sopra +5% del bilancio e si ferma sotto −5% [G2]. Da riprendere.
- **Chi perde per primo** [G2]: chi ha più del richiesto, poi chi manca da più tempo, poi chi libera più memoria. Unreal protegge terreno, personaggi e livelli visibili; **carica** prima il visibile e chi è più lontano dal bersaglio [S1].
- Nella 4.7.2 `texture_replace` c'è, ma libera subito la vecchia; `texture_replace_compatible`, che aggiorna i collegamenti già fatti, è solo della 4.8 [G2, G7]. **Rischio di scatti: misurare il tempo di sostituzione con molti materiali.**

## 4. Non far vedere il cambio

**Anticipo** (calcolo). Con margine `m` livelli, distanza `d` e velocità di avvicinamento `v`:
```
tempo_disponibile = d * (1 - 2^(-m)) / v
```
A 20 m e 10 m/s: 0,32 s con `m = 0,25`; 0,59 s con `m = 0,5`; 1 s con `m = 1`. Se il livello arriva in tempo, il filtro trilineare lo introduce da zero e **non si vede alcuno scatto**. È la prima difesa e non tocca gli shader.

Altre difese, in ordine:
1. Livello basso sempre in memoria: il ripiego è sfocato, mai vuoto [V1].
2. Dissolvenza nella tabella delle pagine: Battlefield 3 usa un canale dedicato [V6]. Per le texture intere serve un bias nel materiale; un autore usa 1-2 livelli al secondo [S4].
3. Se la memoria è piena, alzare il livello **per tutti**: evita che le pagine visibili si caccino a vicenda [S2].
4. Teletrasporto e dialoghi: caricare tutto prima di mostrare la scena, come `flush_texture_streaming()` [G1].
5. Rotazioni: segnare le pagine con un campo visivo un po' più largo [V2]. La camera anticipata ha dato risultati misti [V2, V3].

## 5. Texture virtuale (`pagine/`)

| Dato | Battlefield 3 [V6] | Far Cry 4, resoconto [V5] | Call of Duty [V7] | Unreal [S2] |
|---|---|---|---|---|
| Pagina | 256 | 264 | 256 (248 utili) | 128 |
| Bordo | 2 | 4 | 4, per anisotropia 8x | regolabile |
| Memoria fissa | 4096x2048 | circa 9000² | da 13² a 42² pagine | per formato |

- **Pagine per fotogramma**: da 4 (cellulari) a 20 (PC potenti) [V7].
- **Lettura dalla scheda**: 240x136 valori, usati 3 fotogrammi dopo; richieste limitate a 1/3 della memoria [V7]. In Godot `buffer_get_data_async` consegna con il ritardo della coda di fotogrammi [G7].
- **Bordo**: 4 pixel sono il minimo per i formati a blocchi 4x4 [V1]. Quota persa (calcolo): 6% con 248 utili su 256, 12% con 120 su 128. **Partire da 256 con bordo 4.**
- **Memoria** (calcolo, tre mappe a 8 bit, senza livelli interni): 22² pagine 91 MiB; 30² 169 MiB; 42² 331 MiB. Partire da 30² e contare le mancanze.
- **Dati**: 20 pagine × 3 mappe = 3,75 MiB per fotogramma (calcolo). Per noi partire da 4-8 pagine.
- **Filtro**: Far Cry 4 fa il trilineare nello shader, perché farlo in hardware costava circa il 25% di memoria in più [V5].

**La forma adatta a Godot 4.7.2**: `texture_update` riscrive **uno strato intero**, non un riquadro [G7]. Quindi:
- **Texture array, una pagina per strato**: ogni pagina si carica con una chiamata, senza texture d'appoggio, anche in BC7. Il bordo serve lo stesso. Leggere il limite con `LIMIT_MAX_TEXTURE_ARRAY_LAYERS`: può costringere a più array.
- **Un'unica texture grande**: serve una piccola texture d'appoggio e `texture_copy`, che accetta riquadri.

Prima scelta: l'array. **Da provare** con entrambe le forme, perché cambia anche il campionamento.

**CPU o lettura dalla scheda?** La CPU basta per oggetti e terreno: nessun ritardo, nessun costo nello shader. Per le pagine non vede ciò che è coperto, e su triangoli grandi sbaglia [V1]. Per `pagine/` usare la lettura a bassa risoluzione, con la CPU per l'anticipo. A un quarto di risoluzione una tesi trova pochi difetti [V2].

## 6. Formati (`compressione/`)

| Mappa | Formato | Bit per pixel [C1] | Nota |
|---|---|---|---|
| Colore in primo piano | BC7 | 8 | oltre 42 dB di qualità [C2] |
| Colore secondario | BC1 | 4 | 35-40 dB [C2]; rischio bande nelle sfumature |
| Normali | BC5 | 8 | due canali, 8 livelli per blocco; Z si ricava |
| Ruvidità, altezza, AO da sole | BC4 | 4 | meglio di BC1 per un canale |
| Più maschere insieme | BC7 o BC1 | 8 o 4 | da misurare per canale: valori slegati fra loro rendono peggio |

- Colore BC1 + normali BC5 + ruvidità BC4 = 16 bit; BC7 + BC5 + BC7 = 24 bit: **un terzo di memoria in meno** (calcolo). Solo dove l'errore non si vede.
- Confrontare l'errore delle normali **in gradi** e quello della ruvidità sulla luce, non solo in dB.
- La perdita controllata (RDO) riduce il **file** del 10-50% [C3], non la VRAM [C4]. Aiuta il disco. Sulle normali tenerla più bassa [C4].

**Compressione neurale: no.** Un set scende a circa 5 bit per pixel contro 24 [C5], ma:
- letta nello shader, NVIDIA la definisce "molto lenta" sulle schede minime; consigliata da RTX 4000 [C5]. Perfino su RTX 4090 a 4K costa 1,15-1,92 ms contro 0,49 [C6];
- decompressa al caricamento, la VRAM resta **identica** a BCn (12 MB contro 12 MB nel loro esempio) [C5]. Risparmia solo disco, con licenza propria e una libreria esterna.

## 7. Oltre il 4K (`oltre-4k/`)

**Il dettaglio vicino non si archivia.** Battlefield 3 tiene 32 campioni per metro e arriva a 500-1000 con dettaglio ripetuto [V6]. È l'ordine dei nostri 1130 pixel per metro a 1 m.

**Conservare il contrasto** nel fondere tre campioni [D1, D2], con pesi `w` che sommano a 1:
```
W  = sqrt(w1² + w2² + w3²)
x' = (w1·x1 + w2·x2 + w3·x3 - media) / W + media
```
Vale su valori a distribuzione gaussiana: il colore va trasformato prima e riportato indietro dopo con una tabellina. Pesi elevati a 4 come partenza; sotto 2 si vedono doppie immagini, da 8 in su i bordi [D2]. Adatto a muschio, sabbia, roccia; **non a mattoni o disegni** [D5].

**Alternativa più semplice**: hex-tiling, tre letture della texture originale, senza preparazione, codice MIT [D3], già portato in Godot [D4]. Le normali devono venire da un'altezza ripetibile, altrimenti appaiono inclinate.

- **Calcolare al riempimento della pagina** paga le tre letture una volta sola, non a ogni pixel di ogni fotogramma. È il motivo per unire `pagine/` e `oltre-4k/`.
- Usare **lo stesso seme e le stesse coordinate** per colore, normale, altezza e ruvidità. Generare anche il bordo dalle coordinate globali, altrimenti si vedono le giunte.
- **Ostacolo**: il compressore su scheda di Godot è di serie solo nell'editor [G7]. Una pagina generata resta non compressa (32 bit, 4 volte BC7) o serve un nostro compressore BC. **Da provare**: scrivere i blocchi in una texture intera e copiarli con `texture_copy`; i controlli non confrontano i formati [G7], ma la validità Vulkan va verificata.

## 8. Verdetto, in ordine

1. **Dettaglio generato vicino** (hex-tiling o fusione con contrasto): sì, subito. Più resa per meno memoria; funziona anche senza pagine.
2. **Livelli con bilancio in byte, isteresi e anticipo**: sì. Confrontare con la 4.8 prima di farlo crescere.
3. **Formato per mappa** (BC7, BC5, BC4, BC1): sì. Guadagno sicuro e senza rischio di scatti.
4. **Texture virtuale per terreno e grandi superfici**: sì, come prototipo. Il guadagno c'è dove una texture grande si vede solo in parte.
5. **Generazione al riempimento della pagina**: dopo il punto 4; dipende dalla compressione.
6. **Texture virtuale adattiva** (Far Cry 4): più avanti. Serve solo se l'indirizzamento su tutto il mondo non basta.
7. **Texture virtuale per ogni oggetto**: no per ora. Tocca tutti gli shader e aggiunge letture.
8. **RDO e supercompressione**: solo per lo spazio su disco.
9. **Memoria sparsa della scheda**: no. Non trovo funzioni nell'API di Godot 4.7.2 letta [G7].
10. **Compressione neurale**: no su questa scheda.

## 9. Che cosa non so
- Millisecondi reali sulla 1660: nessuna fonte li dà. Servono prove sul PC di Valerio.
- Rage (id Software): documenti non aperti [V9]. Far Cry 4: solo resoconto [V5].
- Addon Godot con texture virtuale già pronta: nella ricerca non ne ho trovati.
