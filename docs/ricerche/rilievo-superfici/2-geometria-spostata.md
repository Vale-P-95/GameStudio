# Rilievo delle superfici, 2: spostare geometria vera

Studio del 25/12/2026. Obiettivo: 4-20 cm di rilievo vero (profondità, silhouette, ombre) su terra, roccia, corteccia, muri e tetti, in Godot 4.7.2 Forward+, QHD, GTX 1660 Super 6 GB.

**Come leggere i numeri.** [F] = letto nella fonte citata; [S] = letto nei sorgenti di Godot 4.7.2 o Terrain3D 1.1.0; [C] = calcolato qui; [Stima] = da misurare sul PC. **Nessun millisecondo è stato misurato sulla 1660 Super.** Camera di riferimento: FOV verticale 65° (`player.tscn`), occhio a 2,2 m, 2560×1440.

## 0. In breve

1. **Muri, tetti, strade, corteccia: cuocere il rilievo nella mesh, fuori dal gioco**, con triangoli messi solo dove servono (inserzione golosa o decimazione). A parità di errore bastano 6-11 volte meno triangoli di una griglia [C]. Nessun costo nuovo nello shader, ombre e silhouette gratis, crepe risolvibili a mano.
2. **Terreno: accendere la tessellazione che Terrain3D 1.1 ha già**, con misure scelte e due correzioni al suo buffer. È il prototipo che costa meno lavoro.
3. **Superfici arbitrarie vicine alla camera: toppe istanziate** con comandi indiretti (fattore per spigolo, stile Reyes/Karis/Hable ridotto). Solo se 1 e 2 non bastano.

Da scartare: tessellazione hardware e mesh shader (Godot non li offre ai materiali), CBT, micro-mesh, triangoli da 1-2 pixel ovunque.

## 1. La matematica comune

**Metri per pixel** alla distanza d: `p(d) = c·d`, con `c = 2·tan(FOV/2)/1440 = 8,85·10⁻⁴`. A 5 m un pixel vale 4,4 mm, a 20 m 17,7 mm.

**Fin dove il rilievo si vede.** Un'ampiezza A vista di profilo copre `A/(c·d)` pixel. Scende sotto 2 pixel a `d = A/(2c)`: 4 cm → 23 m, 10 cm → 56 m, 20 cm → 113 m. Oltre basta la normal map. Lo spostamento va sfumato a zero prima di quel punto.

**Quanto deve essere fitta la mesh.** Per descrivere una forma larga f servono almeno circa 4 vertici: spazio ≤ f/4. Un ciottolo di 10 cm chiede 2,5 cm; una fuga fra pietre di 3 cm ne chiede meno di 1.

**Quanti triangoli su un suolo piano.** Con lato `e` pixel (misurato di traverso), fra le distanze d₁ e d₂ e con campo orizzontale θ = 1,69 rad:
`N = 2θ/(e·c)² · ln(d₂/d₁)`. Fra 3 e 40 m [C]:

| lato e | triangoli visibili |
|---|---|
| 4 px | 700 mila |
| 6 px | 311 mila |
| 8 px | 175 mila |

Il numero cresce solo con il logaritmo della distanza, ma con il quadrato della finezza.

**Il costo nascosto: i quad.** La scheda colora a blocchi di 2×2 pixel; ogni triangolo che tocca un blocco lo paga intero. Simulazione su griglie di triangoli rettangoli, orientamento casuale [C]:

| lato (px) | area (px) | triangoli a schermo pieno QHD | pixel colorati rispetto ai visibili |
|---|---|---|---|
| 1 | 0,5 | 7,4 M | ×4,0 |
| 2 | 2 | 1,84 M | ×3,1 |
| 2,8 | 4 | 0,92 M | ×2,5 |
| 4 | 8 | 0,46 M | ×2,1 |
| 6 | 18 | 0,20 M | ×1,7 |
| 8 | 32 | 0,12 M | ×1,5 |
| 16 | 128 | 0,03 M | ×1,3 |

**Conseguenza decisiva.** L'idea "triangoli da 2-4 pixel a ogni distanza" qui è un errore: il gioco è limitato dai pixel e il suolo si colora in un solo passaggio Forward+. Con 2-4 pixel di area il materiale del terreno costerebbe 2,5-3 volte tanto. Nanite può permetterselo perché ha un rasterizzatore software e colora a parte. **Obiettivo per noi: 8 pixel di lato, minimo 6; scendere a 4 solo sulle silhouette.**
Riccio (2014) misurava il calo già sotto gli 8×8 pixel per triangolo su GPU del tempo [F]. Benyoub e Dupuy (2024) puntano a circa 49 pixel per triangolo [F].

**Tempo per i triangoli.** Hable (2026), su RTX 3070: 0,36 ms per milione di triangoli in un passaggio illuminato, 0,81 ms con quattro ombre [F]. La 1660 Super ha 3 GPC [F, scheda TU116]; supponendola 2-3 volte più lenta: 1,6-2,5 ms per milione con quattro ombre [Stima]. Un tetto di **400-500 mila triangoli di rilievo in vista** resta quindi vicino a 1 ms, più il sovraccosto dei quad.

**Ampiezza e normali.** Punto spostato: `P' = P + n·A·(h(uv) − h₀)`. L'errore di profilo in pixel è `|errore di altezza|/(c·d)`. Per la luce conviene tenere la normal map: la mesh dà le forme grandi, la mappa i dettagli sotto lo spazio fra i vertici.
Attenzione a non contare due volte le forme grandi: la normal map completa va applicata alle normali della superficie **liscia**, non a quelle della mesh spostata. Terrain3D fa così [S].

## 2. Clipmap, anelli e geomorph

**Idea.** Griglie concentriche centrate sulla camera, ognuna con passo doppio della precedente (Losasso e Hoppe 2004; Asirvatham e Hoppe 2005). CDLOD (Strugar 2010) usa un quadtree al posto degli anelli e fa dipendere il livello dalla distanza 3D.

**Matematica.** Morph al bordo: `z' = (1−α)·z_fine + α·z_grosso`, con α che sale da 0 a 1 nell'ultimo tratto (n/10 nell'articolo [F]). Le griglie si muovono a scatti di due passi, così i vertici campionano sempre gli stessi punti e il suolo non "nuota".

**Conto.** Anello con passo s e lato mezzo `2M·s`: in pixel il lato vale `1/(c·M)` al bordo interno e metà a quello esterno, **qualunque sia l'anello**. Quindi M da solo decide la finezza:

| M | bordo interno | bordo esterno |
|---|---|---|
| 48 | 23,5 px | 11,8 px |
| 64 | 17,7 px | 8,8 px |
| 96 | 11,8 px | 5,9 px |
| 128 | 8,8 px | 4,4 px |
| 256 | 4,4 px | 2,2 px |

Memoria quasi nulla: la griglia è una sola, le altezze stanno in texture.

**Artefatti.** Triangoli sprecati lontano: visti di striscio, oltre 16-30 m sono già sotto il pixel. Con M=128 la mediana scende sotto 3 px di area dal secondo anello e sotto 1,5 dal terzo [C]. Gli anelli non sanno dove il rilievo è liscio. Sporgenze a strapiombo impossibili.

**Giudizio.** Giusto per il suolo. Terrain3D lo fa già: non riscriverlo.

## 3. Terrain3D 1.1: la tessellazione che abbiamo già

Verificato sul tag `v1.1.0-stable`: documentazione e i due shader dello spostamento coincidono con il ramo principale.

**Come funziona [S].** Non è tessellazione hardware. `tessellation_level` T (0-6, predefinito 0) aggiunge T anelli più fini dentro il LOD0; il passo minimo è `vertex_spacing/2ᵀ`. Le altezze delle texture, già mescolate con pesi, rotazioni e anti-ripetizione, vengono dipinte in un atlante: SubViewport di `4M·T × 4M` pixel, uno per anello, ridipinto solo quando la griglia scatta. Il vertex shader lo legge e sposta il vertice lungo la normale del terreno, con morph fra livelli.

**Parametri.** `mesh_size` M (8-256, pari, predefinito 48), `mesh_lods` L (1-10, 7), `vertex_spacing` (1 m), `displacement_scale` globale (0-2), `displacement_sharpness` (0,25); per texture `displacement_scale` (predefinito **0**: senza questo non si muove niente) e `displacement_offset`. La documentazione consiglia T basso, M alto, spacing 1, e avverte del costo "potenzialmente significativo" senza dare numeri [F].

**Conti [C]** (triangoli del clipmap; "inviati" = tile che toccano l'inquadratura, per un passaggio):

| M, T, L | passo vicino | raggio del passo fine | raggio totale | totale | inviati |
|---|---|---|---|---|---|
| 48, 0, 7 (oggi di serie) | 100 cm | 96 m | 6,1 km | 0,41 M | 0,20 M |
| 48, 4, 7 | 6,2 cm | 6 m | 6,1 km | 0,63 M | 0,31 M |
| **64, 5, 5** | **3,1 cm** | **4 m** | **2,0 km** | **1,02 M** | **0,48 M** |
| **96, 5, 4** | **3,1 cm** | **6 m** | **1,5 km** | **2,06 M** | **1,0 M** |
| 128, 5, 6 | 3,1 cm | 8 m | 8,2 km | 4,46 M | 2,2 M |
| 192, 6, 6 | 1,6 cm | 6 m | 12,3 km | 10,9 M | 5,5 M |

Gli inviati si pagano nel pre-passaggio di profondità, nel colore e in ogni livello di ombra che li contiene. M vale per tutti gli anelli: alzarlo per il vicino raddoppia anche i lontani inutili. Rimedio: **abbassare L** finché il terreno copre l'orizzonte (raggio = `2M·2^(L−1)·spacing`).

**Limiti trovati nei sorgenti [S]:**
- **Atlante a 8 bit.** Il viewport non chiede HDR. Il passo di altezza è `2·G/255`, con G = `displacement_scale` globale: a G = 1 sono **7,8 mm**, scalini visibili. A G = 0,05 e scala della texture alzata in proporzione si ottiene un'escursione massima di 10 cm con passi di **0,4 mm**. Regola: G basso, scale per texture alte.
  Dal codice l'escursione da picco a picco è `2·G·k`, con `k = scala_texture·0,04/(scala_controllo·uv_scale)` e altezza finale tagliata fra 0 e 1. La documentazione parla di ±0,5 m a G = 1, il codice sembra dare ±1 m: da verificare con la vista di debug.
- **Aliasing.** Legge le altezze a mip 0. Con 4096 px su 3 m un texel vale 0,73 mm e un vertice sta ogni 31 mm: si pescano picchi a caso. Correzione: `lod = log2(passo_vertici/texel)` ≈ 5,4, tramite `buffer_shader_override`.
- **Collisioni ferme.** La fisica non vede lo spostamento: usare `displacement_offset` per portare la cima dei sassi al livello dei piedi.
- **Solo piano XZ.** Sulle pareti ripide conta la proiezione laterale; niente sporgenze.
- **Ombre.** Il terreno deve avere `cast_shadows` acceso per proiettare il rilievo; Eight Vales oggi lo tiene spento.
- **Il nostro shader.** Il codice dello spostamento entra nel materiale solo se T > 0 quando viene generato. `TerrainQuality` genera e modifica un override: T va impostato **prima**, e i suoi controlli vanno rilanciati.

**Vettori di movimento.** Dopo ogni scatto il plugin chiama `instance_teleport` [S]: nessuna scia falsa.

**Costo.** Atlante M=96, T=5: 1920×384, 2,9 MB; ridipinto camminando, costo piccolo [Stima 0,05-0,2 ms]. Geometria con ombre più quad: 2-3 ms con (96, 5, 4), 1-1,5 ms con (64, 5, 5) [Stima].

**Giudizio: prototipo A.** Limite di forma: a 3 cm di passo si vedono sassi e zolle da 12 cm in su, non la ghiaia. Mettere `clipmap_target` su Wren, non sulla camera che le sta metri dietro: il cerchio fine cade dove si guarda.

## 4. Semplificazione adattiva: tessere e pezzi scolpiti

**Idea.** Partire dalla mappa di altezza e tenere solo i triangoli necessari a un errore massimo ε.

- **Inserzione golosa** (Garland e Heckbert): due triangoli, poi si aggiunge il punto con l'errore maggiore, in Delaunay. Costo tipico `O((m+n) log m)` [F]. Versioni pronte: `hmm` di Fogleman, `delatin` di Mapbox, `pydelatin`.
- **RTIN / Martini**: albero di triangoli rettangoli su griglia 2ᵏ+1 (Evans e altri). Velocissimo e senza giunti a T, ma meno adattivo.

**Prova fatta qui [C]**: canale alfa di quattro nostre mappe (`assets/art/environments/materials/gorge/`), ridotte a 513×513 dopo una sfocatura di 1 texel, tessera ipotizzata 2,5 m, rilievo 10 cm. Triangoli per tessera:

| mappa | ε 8 mm | ε 16 mm | ε 32 mm | Martini, ε 8 | griglia con errore p99 simile a ε 8 |
|---|---|---|---|---|---|
| gorge_rock | 19 046 | 8 252 | 2 002 | 48 451 | 131 072 |
| wet_stone | 11 714 | 5 080 | 2 212 | 29 518 | 131 072 |
| bank_earth | 11 886 | 5 074 | 1 736 | 29 284 | 131 072 |
| cedar_bark | 21 040 | 6 828 | 2 294 | 49 686 | 131 072 |

L'inserzione golosa usa **2,4-2,5 volte meno triangoli di Martini** e **6-11 volte meno di una griglia**. L'errore massimo è rispettato esattamente; Martini lo supera fino a circa 1,8 volte (14,5 mm su 8), perché controlla solo i punti medi.

**Livelli di dettaglio.** Con 1 pixel di errore di profilo, `d = ε/c`:

| ε | si usa da | triangoli per m² (media) | area media del triangolo a quella distanza, di fronte |
|---|---|---|---|
| 4 mm | 4,5 m | 6 100 | 10 px |
| 8 mm | 9 m | 2 500 | 6 px |
| 16 mm | 18 m | 1 000 | 4 px |
| 32 mm | 36 m | 330 | 3 px |

Accettando 2 pixel di errore ogni livello si usa a metà distanza e i triangoli hanno area 4 volte maggiore (12-40 px): **è la regola consigliata**. In pratica ε 8 mm da 4,5 m, 16 da 9 m, 32 da 18 m, mesh piatta oltre 36 m. Sotto i 4,5 m il livello da 4 mm.

**Esempio.** Muro 4×3 m, 12 m²: 30 mila triangoli a ε 8, 12 mila a ε 16, 4 mila a ε 32. Tronco largo 80 cm fino a 3 m di altezza: 7,5 m², circa 25 mila a ε 8.

**Memoria.** Circa 20 byte per triangolo (mezzo vertice da 24-28 byte più tre indici da 2) [Stima]: muro con tutti i livelli da 8 mm in giù circa 1 MB. Cento pezzi diversi: 100 MB. Serve quindi un **kit** ripetuto, non pezzi unici ovunque. Oltre 65 535 vertici per superficie gli indici raddoppiano.

**Due modi d'uso:**
- **a) Cotto nel pezzo (consigliato per il costruito).** In Blender: suddividere, spostare lungo normali continue, decimare a ε, esportare con livelli. Godot lo tratta come una mesh qualsiasi: ombre, occlusione, livelli automatici, movimento.
- **b) Tessera istanziata.** Una mesh per materiale, ripetuta su muri piani, strade, rovine. Il bordo deve essere identico in ogni livello e periodico: fissare prima i punti del bordo, uguali a sinistra e destra, poi inserire quelli interni. Sul terreno il vertex shader somma l'altezza del suolo. Non segue rotazioni libere e miscele dell'anti-ripetizione: per variare servono 2-4 tessere con bordi in comune.

**Artefatti.** Triangoli sottili (l'inserzione golosa non li evita); salti fra livelli, da nascondere con dissolvenza o morph; decimare per errore di altezza non protegge le linee del disegno.

**Giudizio: prototipo B, il migliore rapporto fra resa e costo.** Il lavoro sta tutto nella filiera di produzione.

## 5. Tessellazione adattiva sulla scheda

**Reyes in tempo reale (Karis, Epic, 2026).** Limiti, divisione, "dicing", rasterizzazione. Il fattore di ogni spigolo dipende **solo da quello spigolo**: `F = lunghezza_proiettata/DiceRate`, 2 pixel di serie in Unreal [F]. Così due toppe vicine producono gli stessi vertici sul lato comune. I disegni interni stanno in una tabella precalcolata: con fattore massimo 16, 816 voci anziché 4096 [F]. Il dicing uniforme produce il 69% dei triangoli della disposizione D3D [F]. Le toppe passano da un rasterizzatore software: per noi è fuori portata. Principio già in DiagSplit (Fisher e altri 2009).

**Hable (SIGGRAPH Advances 2026).** Tutto in compute, senza estensioni, provato su WebGPU: fattori per spigolo indipendenti, tabelle da 1,6 MB, buffer per 16 M di triangoli e vertici da 704 MB [F]. È la prova che si può fare senza mesh shader. In proporzione, 0,5 M di triangoli chiedono circa 22 MB.

**Versione possibile in Godot: "toppe istanziate".**
1. Il pezzo ha una mesh a bassa risoluzione. Un compute legge i suoi triangoli da un buffer nostro, scarta quelli fuori vista e calcola `F = 2^⌈log₂(L/(e·c·d))⌉`, fra 1 e 16, per ogni spigolo.
2. Ogni toppa finisce nel MultiMesh indiretto della sua classe (griglie triangolari con 1, 2, 4, 8 o 16 segmenti: 1, 4, 16, 64, 256 triangoli). Cinque disegni per materiale.
3. Il vertex shader ricava le coordinate baricentriche dal vertice della griglia, interpola posizione, UV e normale dei tre angoli, legge l'altezza e sposta.
4. **Lati senza crepe:** se il vicino chiede meno, i vertici del lato si agganciano ai suoi: `t' = round(t·F_lato)/F_lato`. I triangoli in più diventano degeneri.

**Conto.** Con e = 8 px e 60% dello schermo coperto: circa 70 mila triangoli ideali; con potenze di 2, scorci e parti nascoste 200-300 mila [Stima]. Dati per toppa: 20 float del MultiMesh (80 byte) con indici agli angoli in una texture; 100 mila toppe = 8 MB.

**Artefatti.** Salti quando F raddoppia (serve morph), aliasing senza mip giusto, normali e UV da riscrivere in ogni materiale. Sfiorare i 256 triangoli per toppa spreca vertici.

**Giudizio: prototipo C, eventuale.** Utile se vogliamo rilievo fine su molte superfici diverse senza cuocerle. Chiede molto più codice di A e B, e ogni materiale va adattato.

## 6. Concurrent Binary Trees e LEB

**Idea.** Triangoli bisecati sul lato più lungo (LEB). Un campo di bit dice quali esistono; una somma ad albero sopra il campo permette di trovare la foglia k con una ricerca binaria, tutto in parallelo (Dupuy 2020). La versione 2024 (Benyoub e Dupuy) usa l'albero come gestore di una riserva di triangoli e parte da mesh qualsiasi.

**Numeri 2024 [F]**, su AMD 6800 XT: aggiornamento 0,08-0,1 ms; disegno 1,7-1,9 ms per scene planetarie; 64-128 mila triangoli; circa 7 MiB; circa 49 pixel per triangolo.

**In Godot.** I compute ci sono, il disegno passerebbe da MultiMesh indiretti. Serve reimplementare divisione, fusione e materiali; un passo di divisione per fotogramma, quindi ritardo nei movimenti rapidi. L'articolo usa indici a 64 bit.

**Giudizio: scartare.** Risolve la scala planetaria con zoom continuo. Le nostre terre sono piccole e gli anelli di Terrain3D coprono già il caso.

## 7. Micro-mesh, mesh shader, tessellazione hardware

- **Micro-mesh di NVIDIA:** accelerate dalle RTX 40; l'esempio ufficiale `vk_displacement_micromaps` è archiviato dal 31/01/2025 e dichiarato superato da RTX Mega Geometry [F]. **Scartare.**
- **Mesh shader:** introdotti con Turing (Kubisch 2018 [F]). Che la GTX 1660 Super li esponga **non è stato verificato** su un documento ufficiale. In Godot 4.7.2 non importa: il motore commenta "mesh shader (not implemented yet)" [S]. **Scartare.**
- **Tessellazione hardware:** RenderingDevice espone gli stadi `TESSELATION_CONTROL`/`EVALUATION` e le primitive a toppe, e Vulkan li abilita [S]. Gli shader `spatial` no. Usarla vorrebbe dire disegnare da un CompositorEffect con luci, ombre, nebbia e materiali rifatti da noi. **Scartare.**

## 8. Crepe: da dove vengono e come si evitano

Dudash (NVIDIA, sessione GDC12): due triangoli condividono la posizione ma non i dati (normale o UV), quindi si spostano in modo diverso [F]. Epic conferma che Nanite dinamico si apre su spigoli vivi e cuciture UV, senza correzione prevista: il consiglio è un solo gruppo di levigatura o geometria in più [F].

| Causa | Rimedio per noi |
|---|---|
| Spigolo vivo (muro d'angolo) | **Due normali**: una per la luce, una media di tutte le facce nello stesso punto, usata solo per spostare (salvata in `CUSTOM0`). Meglio ancora uno smusso di 1-3 cm |
| Cucitura UV | UV "dominante" sul lato comune, oppure portare h al valore medio negli ultimi centimetri, oppure altezza letta da coordinate del mondo |
| Livelli diversi | Fattore per spigolo, morph, o bordo uguale in ogni livello |
| Spigolo spostato di punta | La media delle normali accorcia lo spostamento: dividere per `max(n·n_faccia, 0,5)` |
| Bordi aperti (soglie, finestre) | Spostamento 0 al bordo, oppure un risvolto di 10-20 cm verso l'interno |

Cuocendo in Blender (prototipo B) tutto questo si risolve una volta e si controlla a occhio.

## 9. Che cosa permette davvero Godot 4.7.2

Letto nei sorgenti del tag `4.7.2-stable`.

| Strumento | Esito |
|---|---|
| **MultiMesh indiretto** (dalla 4.4, GH-99455; `draw_indirect` GH-97247) | Sì, con `multimesh_allocate_data(..., use_indirect=true)`. Un comando di 5 interi per superficie. La scheda può scrivere anche `indexCount` e `firstIndex`, non solo le istanze. Un solo comando per superficie, non una lista |
| **Quando si scrive il comando** | Impostare la mesh ricrea il buffer: allocare prima, mesh dopo, e richiedere il RID (il progetto lo fa già) |
| **Livelli automatici** | Non compatibili: il comando ha il numero di indici del livello 0. Una mesh per livello, come `LevelMeshes`. Anche nei MultiMesh normali il livello è scelto una volta per tutto il nodo |
| **`multimesh_get_buffer_rd_rid`** (GH-98788) | Buffer di archiviazione scrivibile da compute: 12 float, +4 colore, +4 dati propri |
| **Passaggio delle ombre** | Usa lo stesso comando della camera, uguale per tutte le cascate. Chi è scartato per la camera sparisce anche dalle ombre: servono **due MultiMesh**, uno senza ombre e uno `SHADOWS_ONLY` con lista propria |
| **`custom_aabb`** | Obbligatorio: il motore non legge ciò che scrive la scheda. Allargarlo dell'ampiezza del rilievo. Un box enorme toglie il taglio per inquadratura e per cascata: dividere in celle |
| **Vettori di movimento** | Il vertex shader gira due volte, con trasformazione e tempo precedenti ma **con gli uniform e le texture di adesso**. Rilievo fermo nel mondo: corretto. Rilievo che cambia (impronte, neve): vettori mancanti. Griglie che scattano: `instance_teleport` |
| **`Texture2DRD` nel vertex shader** | Sì, è una texture normale per il materiale; il progetto la usa già (`touch_field`, `footprint_field`). Creare sul dispositivo principale con uso di campionamento, leggere con `textureLod` o `texelFetch` |
| **Buffer di mesh scrivibili da compute** | **No per l'uso pubblico.** `vertex_buffer` nasce scrivibile solo con ossa o blend shape, e RenderingServer non dà il suo RID. Restano `mesh_surface_update_vertex_region` da CPU, oppure i dati in texture letti dal vertex shader |
| **`shadow_mesh`** | ArrayMesh ammette una mesh per le ombre: **corretto dai prototipi:** Godot la usa anche nel pre-passaggio di profondità, quindi una versione più grossa buca l'immagine; serve un nodo a parte che fa solo ombra |
| **Conteggi** | Le primitive disegnate con comandi indiretti non entrano nelle statistiche: leggere il comando, come `InstanceSieve.chosen()` |

**Novità 4.6 e 4.7.** Nel registro delle modifiche non c'è nessuna voce su mesh shader, tessellazione nei materiali o nuovi buffer di mesh. La 4.7 aggiunge l'infrastruttura Vulkan per il ray tracing (GH-99119), dichiarata sperimentale (GH-118377) e inutile per la nostra scheda. La 4.5 permette di muovere mesh senza vettori di movimento (GH-105437). La proposta 5995 sulla tessellazione resta senza una realizzazione integrata, per quanto trovato.

**Che cosa il progetto fa già** (`src/rendering/instance_sieve.gd`): istanze vagliate una per una in compute (inquadratura, profondità del fotogramma prima, distanza), un MultiMesh indiretto per livello, `custom_aabb`, ordinamento. Accetta solo nodi **senza ombra**, almeno 24 istanze, contenuto fermo. È la base pronta per le tessere 4b e per C: mancano la lista delle ombre e, per C, la scrittura dei fattori di spigolo.

## 10. Piano di prova

| Prova | Che cosa | Si tiene se |
|---|---|---|
| **A. Terreno** | Terrain3D (64, 5, 5) e (96, 5, 4), G = 0,05, mip corretto nel buffer, centro su Wren; con e senza ombre del terreno | ≤ 1,5 ms in più in QHD a piedi; nessuno scalino, nessun salto camminando |
| **B. Pezzo cotto** | Un muro di pietra 4×3 m con angolo, un tetto e un tronco: ε 8/16/32 mm, nodo di sola ombra a 16-32 mm | ≤ 1 ms con 10 pezzi in vista; ≤ 1 MB a pezzo; spigoli senza fessure |
| **C. Toppe** (solo dopo) | Un materiale, e = 8 px, cinque classi | Rilievo pari a B, costo ≤ 1,3 volte B |

Misurare sempre tre immagini: rilievo spento, mesh spostata ma con materiale di colore unico, tutto acceso. La differenza fra le ultime due mostra il costo dei quad. Per il vicinissimo, dove 3 cm non bastano, il rilievo nel pixel shader (altro capitolo) può completare la mesh, non sostituirla.

## Fonti

**Articoli e presentazioni**
- F. Losasso, H. Hoppe, *Geometry clipmaps: Terrain rendering using nested regular grids*, ACM TOG 23(3), 2004. https://hhoppe.com/proj/geomclipmap/ : anelli e aggiornamento.
- A. Asirvatham, H. Hoppe, *Terrain Rendering Using GPU-Based Geometry Clipmaps*, GPU Gems 2, cap. 2. https://developer.nvidia.com/gpugems/gpugems2/part-i-geometric-complexity/chapter-2-terrain-rendering-using-gpu-based-geometry : morph, blocchi, triangoli degeneri. Anno 2005 non riportato nella pagina letta.
- F. Strugar, *CDLOD*, 2010. https://github.com/fstrugar/CDLOD : riassunto, articolo, sorgenti. Letto il README.
- J. Dupuy, *Concurrent Binary Trees (with application to longest edge bisection)*, PACMCGIT 3(2), 2020. https://diglib.eg.org/items/ffc60768-31d5-4cad-bc84-d1d383d63f37/full : letto il riassunto.
- A. Benyoub, J. Dupuy, *Concurrent Binary Trees for Large-Scale Game Components*, 2024. https://arxiv.org/pdf/2407.02215 : tempi, memoria, pixel per triangolo.
- M. Garland, P. Heckbert, *Fast Triangular Approximation of Terrains and Height Fields*, 1997. https://people.eecs.berkeley.edu/%7Ejrs/meshpapers/GarlandHeckbert.pdf : inserzione golosa e complessità. La prima versione è del 1995, *Fast Polygonal Approximation of Terrains and Height Fields* (https://www.mgarland.org/files/papers/scape.pdf, trovata ma non letta).
- W. Evans e altri, *Right-Triangulated Irregular Networks*, rapporto TR97-09, 1997. https://cs.arizona.edu/sites/default/files/TR97-09.pdf : trovato, non letto; citato dal README di Martini.
- M. Fisher e altri, *DiagSplit*, ACM TOG 28(5), 2009. https://graphics.stanford.edu/%7emdfisher/Data/DiagSplit.pdf : fattori per spigolo senza crepe.
- J. Hable, *Adaptive Tessellation and Subdivision*, SIGGRAPH Advances 2026. https://advances.realtimerendering.com/s2026/content/Adaptive%20Tessellation%20and%20Subdivision_7.pdf : tessellazione in compute, tempi su RTX 3070, memoria.
- B. Dudash, *My Tessellation Has Cracks!*, NVIDIA, GDC 2012 (anno dal nome del file). https://developer.download.nvidia.com/assets/gamedev/files/gdc12/GDC12_DUDASH_MyTessellationHasCracks.pdf : cause e rimedi.

**Blog e forum**
- B. Karis, serie *Nanite Tessellation*, 2026: https://graphicrants.blogspot.com/2026/02/possible-approaches-for-tessellation.html (alternative scartate), https://graphicrants.blogspot.com/2026/02/how-to-tessellate.html (fattori, tabelle), https://graphicrants.blogspot.com/2026/02/nanite-reyes.html (toppe, limiti).
- Forum Unreal, risposta Epic sulle cuciture UV: https://forums.unrealengine.com/t/nanite-tessellation-discontinuity-along-uv-seams/2682261
- C. Riccio, *How bad are small triangles on GPU and why?*, 2014. https://www.g-truc.net/post-0662.html : misure per dimensione.
- C. Kubisch, *Introduction to Turing Mesh Shaders*, NVIDIA, 2018. https://developer.nvidia.com/blog/introduction-turing-mesh-shaders
- Tom's Hardware, GTX 1660 (TU116, 3 GPC): https://www.tomshardware.com/reviews/nvidia-geforce-gtx-1660-turing-tu116,6027.html
- NVIDIA Micro-Mesh: https://developer.nvidia.com/rtx/ray-tracing/micro-mesh ; esempio archiviato: https://github.com/nvpro-samples/vk_displacement_micromaps

**Codice e documentazione**
- Terrain3D `v1.1.0-stable`: https://github.com/TokisanGames/Terrain3D : `doc/docs/displacement.md`, `src/terrain_3d_mesher.cpp`, `src/terrain_3d.cpp`, `src/shaders/displacement*.glsl`, `main.glsl`.
- Godot `4.7.2-stable`: https://github.com/godotengine/godot : `servers/rendering/renderer_rd/storage_rd/mesh_storage.cpp`, `forward_clustered/render_forward_clustered.cpp`, `scene_forward_clustered.glsl`, `rendering_device.cpp`, `doc/classes/RenderingServer.xml`, `CHANGELOG.md` (4.4-4.7: fonte delle PR citate, che non sono state aperte una per una).
- Proposta Godot sulla tessellazione: https://github.com/godotengine/godot-proposals/issues/5995
- Mapbox Martini https://npmjs.com/package/@mapbox/martini ; Delatin https://github.com/mapbox/delatin ; hmm https://github.com/fogleman/hmm

**Non verificato:** costo reale di ogni strada sulla 1660 Super; supporto dei mesh shader su TU116; licenza di `hmm`; uso di `Texture2DRD` in shader `spatial` di vertice con i nostri formati oltre a quelli già in uso.
