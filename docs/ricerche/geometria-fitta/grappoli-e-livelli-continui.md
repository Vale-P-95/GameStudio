# Grappoli e livelli di dettaglio continui: cosa dice la letteratura, cosa vale per noi
Stato al 25/12/2026. Bersaglio: GTX 1660 Super, 2560x1440, Godot 4.7.2 di serie, senza mesh shader e senza atomiche a 64 bit sulle immagini.
**[A]** = pagina aperta (dove il sito era chiuso alla shell, letta con lo strumento web, che ne restituisce un riassunto: le cifre vanno ricontrollate sull'originale prima di citarle fuori da qui). **[V]** = vista solo nei risultati di ricerca. **[C]** = codice letto in locale. **[M]** = misura nostra, solo conteggi, su CPU.

## In breve
1. Il taglio per grappoli funziona senza mesh shader e senza fessure, ma le prestazioni di Nanite vengono in buona parte dal disegno software dei triangoli minuscoli, che noi non abbiamo.
2. Vale per **pochi oggetti grandi e vicini** (rocce, rovine, radici, statue). Da lontano, per oggetti piccoli e per fogliame a foglie staccate, meglio i livelli normali.
3. Soglia: 1 pixel di errore. Il passaggio si può ammorbidire **senza aprire fessure** con una regola in più (sotto): provata nei conti, non ancora disegnata.
4. Grappoli da 64 triangoli, riempiti al 91%. Il costo vero dell'istanza a misura fissa non è il riempimento ma i vertici: 3 per triangolo invece di 0,74.

## Il taglio: formula e condizioni
Errore a schermo in pixel, da `clusterlod.h` [C], con `H` = altezza in pixel e `P = cot(fov verticale / 2)`:

```
e(gruppo) = errore / max(|centro - camera| - raggio, piano_vicino) * P * 0.5 * H
disegna il grappolo se:  e(gruppo a cui appartiene) > t
                     E  (è geometria originale  OPPURE  e(gruppo da cui è nato) <= t)
```
È la stessa regola di Nanite ("errore del genitore troppo alto E il nostro abbastanza piccolo") [1]. Ogni grappolo decide da solo, in parallelo. Con istanze scalate, centro, raggio ed errore vanno moltiplicati per la scala massima.

Il risultato non ha fessure né doppioni solo se valgono **tutte** queste condizioni:
1. **Bordo del gruppo bloccato** durante la semplificazione, e gruppi che a ogni livello scavalcano i bordi vecchi: altrimenti restano righe fitte che non si semplificano mai [1][2].
2. **Una decisione per gruppo**: tutti i grappoli usano la stessa sfera e lo stesso errore, quelli del gruppo. Mai la sfera del singolo grappolo, che serve solo a scartare ciò che è fuori vista [C][2].
3. **Errore che non cala mai salendo**: `errore = max(errore dei figli, errore nuovo)`, e la sfera del genitore contiene quelle dei figli. Senza la seconda parte la prospettiva può rovesciare l'ordine [2][C].
4. **Stessa camera, stessa soglia, stessa precisione** per tutti i grappoli di un passaggio. La scelta si fa una volta e si riusa.
5. Gruppo che non si semplifica più: errore infinito (`FLT_MAX`), cioè resta sempre disponibile. Più radici sono ammesse [C].

Prova nostra [M]: sfera frastagliata chiusa, 3,1 milioni di triangoli, 8 camere, 1440p, fov 70.

| Metodo | Bordi aperti (somma di 8 viste) |
|---|---|
| sfera ed errore del gruppo, grappoli da 64 o 128, soglia 1 o 2 px | **0** |
| sfera del singolo grappolo (violazione 2) | 42.423 con 64; 47.865 con 128 |
| metà dei grappoli decisa da una camera più lontana del 5% (violazione 4) | 33.464 con 64; 27.637 con 128 |

## Che errore non si vede
- Nanite: sotto 1 pixel le due versioni sono "impercettibilmente diverse", **e** il TAA è fatto per fondere differenze sotto il pixel [1]. Bevy e meshoptimizer usano lo stesso valore [3][4]. Nanite nelle ombre accetta 2 pixel [1].
- Hoppe lavorava tra 0,5 e 2 pixel su 600x600, senza TAA e con sagome semplici, e proponeva la trasformazione graduale proprio per togliere gli scatti [5][6]. Nessuna fonte aperta misura una soglia percettiva: 1 pixel è una pratica condivisa, non una prova.
- L'errore è di **posizione**. Normali e coordinate della texture cambiano luce e disegno anche con la sagoma ferma: vanno pesate nella semplificazione. Bevy ammette che i pesi sono arbitrari e che le texture non sono coperte [4]; l'autore di nanite-webgpu ha dovuto abbassare la soglia per colpa delle normali su un viso [7].
- Senza TAA attivo, 1 pixel non è garantito invisibile: riflessi e bordi netti possono scattare. Per questo serve il passaggio graduale.

## Passaggio graduale dentro il taglio
Nanite scarta l'idea perché costa a ogni fotogramma o chiede molti dati [1]. I Progressive Buffers la usano con un peso calcolato nel vertex shader e la condizione che ai bordi i pesi coincidano; il vertice raddoppia, a 28 byte [8]. Hoppe 1998 dà le trasformazioni a tempo di esecuzione [6]; il brevetto US6426750 risulta scaduto su Google Patents [9].
Regola che proponiamo (deduzione nostra). Mentre l'errore del gruppo scende verso la soglia, i suoi grappoli scivolano verso la forma semplificata:

```
w = clamp(1 - (e(gruppo) - t) / (b * t), 0, 1)       uguale per tutto il gruppo
posizione = mix(p, bersaglio, w)                      bersaglio = p per i vertici che restano (bordo compreso)
errore del genitore >= (1 + b) * errore del figlio    parametro simplify_error_merge_previous = 1 + b
```

La terza riga è essenziale: garantisce che un gruppo sia fermo (`w = 0`) finché accanto c'è ancora la versione fine di un suo pezzo. Conta dei vertici condivisi che ricevono due spostamenti diversi, 9 distanze [M]:

| Fattore del genitore | Fascia b | Vertici discordi | Triangoli in più |
|---|---|---|---|
| 1,00 (di serie) | 0,50 | **1.234** | - |
| 1,25 | 0,25 | 0 | 0,2% |
| 1,50 | 0,50 | 0 | 2% |
| 2,00 | 1,00 | 0 | 36% |

Da scegliere: **1,25 o 1,50**, con b = 0,25 o 0,50. Limiti: `clusterlod.h` non dà il bersaglio dei vertici tolti. Va calcolato, per esempio col punto più vicino sulla superficie semplificata: a `w = 1` le due forme quasi coincidono, non esattamente. Anche normale e UV vanno mescolate. I vertici doppi sulle cuciture (stessa posizione, UV diverse) devono avere lo stesso bersaglio. Costo: una seconda posizione da leggere per vertice.

## Quanto grande il grappolo
Costruzione con `clusterlod.h`, stessa forma [M]. "Pieni": triangoli veri su posti disponibili.

| Triangoli max | Pieni (tutto) | Pieni (nel taglio) | Vertici per triangolo con indici propri | Triangoli nel taglio, media |
|---|---|---|---|---|
| **64** | 96,2% | 91,6% | 0,74 | 211 mila |
| 128 | 95,7% | 90,9% | 0,67 | 231 mila |

- Fuori dal taglio: con 32 pieni al 96,5% e 0,85 vertici per triangolo, con 256 al 95,1% e 0,62.
- Una forma regolare è il caso facile: su modelli con molte cuciture il riempimento va rimisurato. Bevy 0.14 scendeva al 20% nel caso peggiore, 0.15 al 76% [4].
- Con 64 l'occlusione scarta circa l'80%, con 256 il 66% [10]. Assassin's Creed Unity usava 64 in un disegno a istanze a misura fissa, con triangoli nulli [11]. Nanite usa 128 [1], ma per un'altra strada.
- **Scelta: 64.** Provare 128 sul PC solo se il limite risulta il numero di istanze.

## Disegnare senza mesh shader
| Strada | Memoria | Cosa si sa | In Godot di serie |
|---|---|---|---|
| Un indice compattato, scritto dal calcolo | circa 12 byte a triangolo | la più veloce per Bevy, 10-20% a memoria dell'autore [3] | **no**: il motore non espone il buffer degli indici né lo crea scrivibile [C] |
| Lista di triangoli senza indici | 4 byte a triangolo | scelta di Bevy 0.14 [3] | solo con un'istanza per triangolo: da scartare |
| Istanze a misura fissa, avanzi degenerati | un'istanza a grappolo | Bevy: "molto male", gli avanzi occupano le unità fisse [3], con riempimento basso | **sì**, MultiMesh indiretta |

- La bocciatura di Bevy pesa soprattutto con grappoli mezzi vuoti. Al 91% lo spreco è circa un decimo, ma **va misurato sulla scheda**.
- Il problema vero: tutti i grappoli condividono lo stesso indice, quindi il riuso dei vertici si perde: 192 esecuzioni per 64 triangoli contro circa 46, **oltre 4 volte**. Il vertex shader deve essere minimo: poche `texelFetch`, dati impacchettati. Alternative: strisce a topologia fissa (come [11]) o pezze a griglia, che riusano i vertici (8x8 quadri: 81 vertici per 128 triangoli).
- Su NVIDIA Pascal i vertici vanno a lotti di 96 indici, con al massimo 32 vertici diversi [12]: ordinare i triangoli del grappolo aiuta solo se si recupera il riuso.
- NVIDIA indica i mesh shader come sostituti delle istanze per i pezzi piccoli [13]: strada nota come non ideale. Il vertice degenerato va messo in un punto unico e finito, non NaN: evita sorprese nelle ombre e nei calcoli derivati (scelta prudente nostra).

## Numeri misurati da altri
| Fonte | Scheda | Risultato |
|---|---|---|
| Pettett 2024 [14] | **GTX 1660**, mesh shader | 500-2500 draghi: taglio 1,41-2,27 ms, livelli normali 2,58-4,10. Statua Lucy vicina: 1,28 contro 9,15 ms |
| Bevy 0.14 [3] | RTX 3080, 2240x1260 | solo hardware: 2,78 ms, di cui 1,85 di disegno (3092 conigli, senza materiali) |
| Bevy 0.15 [4] | RTX 3080 | altra scena: 4,97 → 0,93 ms, passando al disegno software e ad altre ottimizzazioni |
| Assassin's Creed Unity [11] | Xbox One, 1080p | 250 mila oggetti: 2,3 ms in tutto; scarto dei grappoli 0,13 ms |
| CuRast 2026 [15] | RTX 5090 | 28,7 M triangoli: hardware 1,4-2,4 ms, software 0,64; con poca geometria vince l'hardware di 10 volte |
| Nanite [1] | non riportata qui | disegno software in media 3 volte più veloce del loro migliore hardware |

`vk_lod_clusters` di NVIDIA usa mesh shader [2]: utile per struttura e regole, non per i tempi. Nessuna fonte trovata misura il nostro caso (istanze a misura fissa, vertici da texture) su Turing.

## Triangoli piccoli
- L'hardware ombreggia a blocchi di 2x2 pixel: un triangolo da 1 pixel paga 4. Unendo i blocchi, su triangoli da 1 pixel il lavoro cala di 8 volte [16]: è la misura dello spreco. Vale per il passaggio colore, che in Forward+ è caro.
- Nanite passa al software sotto i 32 pixel di **lunghezza** [1]: per loro l'hardware perde il confronto già ben prima del pixel.
- La soglia guarda l'errore, non la misura del triangolo: una pietra ruvida chiede triangoli da un pixel. Mettere quindi un limite alla densità: fermare i dati fini a 3-4 pixel per lato alla distanza minima di gioco e lasciare il resto alle normali. (Valore di partenza nostro, da tarare.) Esiste anche `simplify_error_edge_limit`, che abbassa l'errore dove i lati sono corti [C].

## Quando conviene
Stessa forma, raggio circa 1, soglia 1 px, senza scarto fuori vista. Il livello unico è scelto con l'errore massimo del livello, più severo di quello che fa Godot [M]:

| Distanza dalla superficie (in raggi) | Taglio | Livello unico | Rapporto |
|---|---|---|---|
| 0,17 | 454 mila | 3.146 mila | 6,9 |
| 1 | 284 mila | 785 mila | 2,8 |
| 4 | 108 mila | 196 mila | 1,8 |
| 19 e oltre | 13 mila | 12 mila | 0,9-1,0 |

- **Vince**: oggetto grande rispetto alla distanza, profondità diverse nello stesso modello, molte parti nascoste o fuori quadro.
- **Perde**: oggetti piccoli o lontani; modelli sotto poche migliaia di triangoli; scene con poca geometria (Bevy avverte di un costo fisso molto più alto [17]). Contando i vertici ripetuti, 1,5-1,8 in meno di triangoli da noi non basta: usarlo **entro 2-3 raggi**, e oltre consegnare al livello normale con lo stesso errore.
- **Fogliame**: foglie staccate non si fondono, si possono solo togliere, e la chioma si dirada. Karis lo indica come limite [1]; Epic ha aggiunto prima la compensazione dell'area e poi i voxel [18]. Un personaggio con parti sottili si è fermato a 3 mila triangoli su 44 mila [7]. `simplify_dilate_borders` attenua la perdita [C]. Per noi: tronchi e radici sì, foglie ed erba no.

## Trappole in Godot
- **Profondità, poi colore.** Ogni grappolo si disegna due volte, più le ombre: fino a 6 passaggi. Lista e parametri scritti una volta sola per fotogramma, prima di tutto. `gl_Position` è già `invariant` [C]: stesso calcolo, stessa profondità.
- **Ombre, 4 cascate.** La lista è unica: ciò che è fuori quadro non fa ombra, e la lista intera può essere ridisegnata per ogni cascata. Un materiale con `vertex()` proprio non può usare la maglia ridotta per le ombre [C]. Proposta: oggetto della camera senza ombre, più uno "solo ombra" con taglio non limitato all'inquadratura e soglia 2-4 px. Due tagli diversi possono macchiare d'ombra la superficie: Nanite corregge con un breve raggio a schermo [1], noi con lo scostamento, da provare con luce radente.
- **TAA e vettori di movimento.** Il posto N della lista cambia grappolo a ogni fotogramma. Se il buffer lo scrive solo il calcolo, il motore non lo marca come mobile [C] e dovrebbe bastare il movimento della camera (da verificare a schermo). Se invece la CPU tocca le istanze, il motore raddoppia il buffer, **ne cambia il RID** e confronta il posto N col posto N di prima: movimento falso [C]. Quindi solo oggetti fermi, nessuna scrittura CPU dopo l'avvio, RID riletto se serve. `custom_aabb` a mano: il motore non legge ciò che scrive il calcolo.
- **Occlusione in due passate.** Schema: disegna con la profondità di ieri, ricostruisci, riprova gli scartati, disegna quelli apparsi [1][2][11]. Seconda passata quasi gratis in AC Unity (meno di 0,01 ms di disegno). Il taglio deve restare identico tra le due; si riprova solo la visibilità [2]. In Godot di serie non risulta un punto in cui infilare la seconda passata dentro la stessa profondità (deduzione, non provata): usare una sola passata con margine, come `far_depth.gd`. Non ricordare "visibile ieri" per grappolo: il grappolo di ieri può non essere nel taglio di oggi [3].

## Ordine di prova consigliato
1. Una roccia, grappoli da 64, fattore 1,25, prova dei bordi aperti come test automatico.
2. Sul PC, **prima di altro**: stessa roccia con maglia normale a pari triangoli contro istanze a misura fissa. Se costa oltre il doppio, passare a griglie o strisce a topologia fissa.
3. Poi il passaggio graduale, le ombre separate, la consegna al livello normale.

## Fonti
1. [A] Karis, *Nanite: A Deep Dive*, SIGGRAPH 2021. [PDF](https://advances.realtimerendering.com/s2021/Karis_Nanite_SIGGRAPH_Advances_2021_final.pdf). Solo testo.
2. [A] NVIDIA, *vk_lod_clusters*, con `lod_generation.md` e `raster_twopass_culling.md`. [GitHub](https://github.com/nvpro-samples/vk_lod_clusters). Codice Apache 2.0.
3. [A] JMS55, *Virtual Geometry in Bevy 0.14*. [Pagina](https://jms55.github.io/posts/2024-06-09-virtual-geometry-bevy-0-14). Codice Bevy: MIT o Apache 2.0 (licenza non riaperta oggi).
4. [A] JMS55, *Bevy 0.15*. [Pagina](https://jms55.github.io/posts/2024-11-14-virtual-geometry-bevy-0-15); Kapoulkine, *Billions of triangles in minutes*. [Pagina](https://zeux.io/2025/09/30/billions-of-triangles-in-minutes/).
5. [A] Hoppe, *View-Dependent Refinement of Progressive Meshes*, 1997. [PDF](https://www.cs.princeton.edu/courses/archive/spr01/cs598b/papers/hoppe97.pdf).
6. [A, solo scheda] Hoppe, *Smooth View-Dependent LOD Control*, 1998. [Pagina](https://hhoppe.com/proj/svdlod/).
7. [A] Matuszczyk, *nanite-webgpu*. [GitHub](https://github.com/Scthe/nanite-webgpu). Codice MIT.
8. [A] Sander e Mitchell, *Progressive Buffers*, SIGGRAPH 2006. [PDF](https://advances.realtimerendering.com/s2006/Chapter1-Out-of-Core_Rendering_of_Large_Meshes_with_Progressive_Buffers.pdf).
9. [A] US6426750, *Run-time geomorphs*. [Google Patents](https://patents.google.com/patent/US6426750). Non è un parere legale.
10. [A] Kapoulkine, *Meshlet size tradeoffs*, 2023. [Pagina](https://zeux.io/2023/01/16/meshlet-size-tradeoffs/).
11. [A] Haar e Aaltonen, *GPU-Driven Rendering Pipelines*, SIGGRAPH 2015. [PDF](https://advances.realtimerendering.com/s2015/aaltonenhaar_siggraph2015_combined_final_footer_220dpi.pdf).
12. [A] Riassunto di Kerbl e altri 2018, *Revisiting the Vertex Cache* (GTX 1080 Ti). [Pagina](https://erkaman.github.io/posts/kerbl2018_tldr.html).
13. [A] NVIDIA, *Introduction to Turing Mesh Shaders*. [Pagina](https://developer.nvidia.com/blog/introduction-turing-mesh-shaders).
14. [A] Pettett e altri, *Multiresolution Mesh Rendering*, 2024. [PDF](https://www.cl.cam.ac.uk/~rkm38/pdfs/pettett2024_multiresolution_mesh_rendering.pdf). Risoluzione e soglia non dichiarate.
15. [A] *CuRast*, TU Wien, 2026. [arXiv](https://arxiv.org/html/2604.21749v1). CC BY-SA 4.0 (testo) [V].
16. [A, solo riassunto] *Reducing Shading on GPUs using Quad-Fragment Merging*, 2010. [Pagina](https://www.microsoft.com/en-us/research/?p=159994).
17. [A] Bevy, documentazione di `MeshletPlugin`. [docs.rs](https://docs.rs/bevy_pbr/latest/src/bevy_pbr/meshlet/mod.rs.html).
18. [A] Epic, *Nanite Foliage*. [Pagina](https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-foliage?lang=en-US).
19. [C] *meshoptimizer*, `demo/clusterlod.h`, 12/12/2026, MIT. [GitHub](https://github.com/zeux/meshoptimizer). *Godot* 4.7.2, MIT: `mesh_storage.cpp`, `render_forward_clustered.cpp`, `scene_forward_clustered.glsl`.
20. [M] Prove nostre: `/home/user/tools/data/letteratura-lod/misura/m.cpp` e `m2.cpp` (fuori dal repository; si compilano con `g++ -O2 -std=c++17` insieme a `meshoptimizer/src/*.cpp`).
