# Suddivisione adattiva e geometria minuta vicino alla camera
Studio di letteratura del 25/12/2026, per chi scrive i prototipi su Godot 4.7.2 (GTX 1660 Super, 2560×1440, circa +1,5 ms e +150 MB).

**Come leggere.** [A] = pagina o codice aperto; [V] = visto solo nei risultati di ricerca; [D] = deduzione nostra, con il controllo fatto. Le pagine [A] sono state lette con uno strumento che le riassume: prima di copiare una costante, riaprire la fonte. I millisecondi sono di altre schede: danno proporzioni, non previsioni.

**Simboli.** `K` = altezza schermo in pixel / (2·tan(fov/2)); `d` = distanza (m); `ε` = errore ammesso (px); `L` = lunghezza del lato (m); `θ` = angolo fra le normali ai due capi (rad); `n` = segmenti sul lato; `ℓ` = log2 n, con la virgola.

## 1. In breve
1. **Suddividere triangoli in compute, senza albero persistente.** I CBT servono a pianeti e terreni; per creature, rocce e pezzi bastano fattori per lato ricalcolati ogni fotogramma e un'espansione in compute.
2. **Tutto ciò che decide un lato usa solo dati del lato.** Fattore, posizione, spostamento, livello di mip: se entra un dato del triangolo si apre una crepa.
3. **Fattori con la virgola.** Nanite usa fattori interi e scatta a ogni cambio; Hable (2026) mostra come evitarlo. La nostra variante a potenze di due è verificata in §3.
4. **Il numero di segmenti segue la curvatura, non solo la distanza.** Un lato piatto e senza rilievo resta a 1.
5. **Geometria minuta: ogni elemento ha un rango fisso**, e compare quando la densità alla sua distanza supera quel rango, crescendo da larghezza zero.

## 2. Suddivisione senza stadi di tassellazione: le strade
| Strada | Come evita le crepe | Pregi | Difetti per noi |
|---|---|---|---|
| **CBT su bisettori** [1] | ogni taglio si propaga ai vicini in catena; la mesh resta sempre conforme | aggiornamento sotto 0,1 ms su 6800 XT, 7 MiB, bacino da 128k elementi | stato da mantenere per oggetto, indici a 64 bit, molti passaggi, stesso oggetto ripetuto = stato ripetuto; cambi discreti; codice senza licenza |
| **Tabella di motivi** (Nanite) [2] | vertici del lato dipendono solo dal fattore del lato | 69% dei triangoli rispetto al motivo D3D; una lettura di tabella | fattori interi: scatta |
| **Parallelogramma troncato** (Hable 2026) [3][4] | punti del lato in 1D, funzione del solo lato | continuo da 1 a 256 segmenti; codice MIT | tabelle fino a 1,4 MB, codice complesso, i triangoli perdono la simmetria |
| **Toppe istanziate a potenze di due** (§3) | classe del lato e scorrimento comuni ai due triangoli | poche mesh, un `MultiMesh` indiretto per classe, codice breve | in media 2,16 volte i triangoli ideali `n²` [D]: `3/ln 4` |
| **DiagSplit** [5] | fattore del lato campionato sul lato, tagli diagonali | robusto con spostamenti forti | ricorsione e molti campioni: troppo caro per lato (stesso giudizio di [2]) |

- **CBT, i numeri utili [1].** Criterio: area sullo schermo, bersaglio circa 49 px per triangolo nella scena d'acqua; il codice sovrastima l'area agli angoli radenti (`lerp(2, 1, pow(VdotN, 0.2))`) e non usa lo zero come soglia per la faccia nascosta, perché lì oscilla. Da riusare: la soglia prudente ai bordi.
- **Tetto dei costi.** Hable: su RTX 3070 circa 0,36 ms per milione di triangoli generati e disegnati una volta, 0,81 con 4 ombre [3]. La nostra scheda è più lenta: partire da **un tetto di 300-500 mila triangoli aggiunti**, da misurare sul PC [D].
- **Perché scrivere i triangoli in un buffer:** G-buffer, ombre e passata di profondità rileggono la stessa geometria, senza rifare rilievo e campionamenti [3].
- **Karis (2026) [6]** scarta shell mapping, micromap in raster e grappoli sintetizzati: con salti ×2 di dettaglio si paga almeno il 33% di triangoli in più, e i triangoli generati non raggiungono mai l'efficienza di quelli semplificati prima. Conseguenza: **il dettaglio che si può preparare prima va preparato prima** (grappoli); la suddivisione serve dove la memoria non basta.

### Fattore per lato
- Nanite [2]: `n = L·K / (d·DiceRate)`, lato **non spostato** e trattato come perpendicolare alla vista, `DiceRate` = 2 px. Il lato proiettato vero non va bene: può valere zero anche quando il rilievo si vede.
- Curvatura [D], dalla freccia dell'arco `s ≈ L·θ/8` che cala come `1/n²`:

```
n_curva   = sqrt( L·θ·K / (8·d·ε) )
n_rilievo = min( L·K / (d·passo_px), L / passo_texel )   // oltre il texel non c'è altro da scoprire
n         = clamp( max(n_curva, n_rilievo·peso_rilievo), 1, n_max )
```

- `d` va presa sul lato (per esempio il minimo dei due capi, come fa [7]), mai al centro del triangolo. `peso_rilievo` va precalcolato **per lato**, dall'altezza massima vicino al lato.
- Hable propone la stessa idea: errore = distanza fra punto medio di Phong e punto medio lineare [3]. La formula esatta non è nelle diapositive.
- Fattore oltre la tabella [2][7]: tagliare prima il triangolo con la stessa tabella, `split = ceil(n/n_max)`. Meglio evitarlo: scegliere `n_max` = 8 o 16 e fermarsi.

## 3. Regola continua a potenze di due (nostra, verificata)
Ogni triangolo base è un'istanza di una griglia triangolare con `N = 2^ceil(ℓ_toppa)`, `ℓ_toppa = max(ℓ dei tre lati)`. Bastano 5 mesh: N = 1, 2, 4, 8, 16.

- **Vertice interno nuovo** (indice dispari a quel livello), genitori A e B sulla griglia precedente, `m = ℓ_toppa − (ceil(ℓ_toppa) − 1)`: `P = mix( (P(A)+P(B))/2, P(t), m )`.
- **Vertice di lato**: `e = ceil(ℓ_lato)`; l'indice si aggancia per difetto alla griglia `2^e`; se poi è dispari, `P = mix( P(A), P(t), m_lato )`, con A il genitore **dal capo iniziale**. Il verso del lato è lo stesso per i due triangoli: dal vertice di posizione con numero minore.
- Attenzione: sul lato si **scorre dal genitore**, non dal punto medio. Con il punto medio i vertici sono gli stessi per i due vicini, ma l'interno della toppa scatta quando `ℓ_lato < ℓ_toppa`.
- **Prova [D]** (Python, triangolo con rilievo ampio 0,11, 150 punti, soglie intere 0→3, tre combinazioni di fattori): salto massimo agli interi **1,7·10⁻⁷** con lo scorrimento, **6,5·10⁻²** con il punto medio, nessun buco. È una prova della matematica, non dello shader.
- Se i triangoli in più pesano troppo: tabella pronta di `vk_tessellated_clusters` [7], 286 motivi fino a 11 segmenti, 7059 vertici e 8398 triangoli, circa 62 KB, **Apache-2.0**. È intera, quindi scatta. **Non** usare la versione precedente derivata da Unreal: il codice la segnala come soggetta alla licenza Epic.
- Conteggio dei motivi con fattori ordinati [2]: `N(N+1)(N+2)/6`, cioè 120 per 8, 286 per 11, 816 per 16.

## 4. Levigare la base: Phong o PN
- **Phong** [8]: `p = Σ bᵢ·Pᵢ`; `πᵢ(p) = p − ((p−Pᵢ)·Nᵢ)·Nᵢ`; `P = (1−α)·p + α·Σ bᵢ·πᵢ(p)`.
- **PN** [9]: per ogni lato `C = (2A + B − ((B−A)·N_A)·N_A)/3`; centro `B111 = E + (E−V)/2`, con E media dei sei punti di lato e V media dei vertici; superficie cubica di Bézier.
- **Quale α [D].** Su un arco di cerchio, rigonfiamento a metà lato diviso quello vero:

| angolo fra le normali | Phong α = 1 | Phong α = 0,5 | PN |
|---|---|---|---|
| 10° | 1,99 | 0,99 | 0,99 |
| 30° | 1,90 | 0,95 | 0,95 |
| 60° | 1,62 | 0,81 | 0,81 |

  Quindi **α = 0,5**: a metà lato vale quanto PN e costa meno. Unity usa 0,5 come valore iniziale dell'esempio [10]. Valori più alti gonfiano.
- La levigatura cambia la silhouette della base: per il confronto col modello denso, la base dev'essere **ottenuta dal denso** e il rilievo misurato rispetto alla superficie levigata.

## 5. Spostamento senza crepe
Cause elencate da Dudash [11]: normali diverse sullo stesso lato, cuciture UV, ordine delle operazioni in virgola mobile, sottomesh con materiali diversi. Rimedi, in ordine di preferenza:

1. **Tre insiemi di dati distinti [D]:** normale di spostamento *saldata per posizione*; normale di shading, che resta spezzata sugli spigoli vivi; numero di posizione, per ordinare i capi del lato. Su uno spigolo a 90° la normale saldata allarga l'angolo: ridurre lì l'altezza con una maschera per vertice.
2. **Rilievo letto in spazio oggetto** (triplanare o rumore procedurale sulla posizione base): stessa posizione, stesso valore, nessun problema di UV. È la scelta migliore per rocce e terreno.
3. **UV dominanti** [11], se serve la mappa con UV: ogni vertice e ogni lato ha un proprietario; quando una coordinata baricentrica è *esattamente* zero si campiona con le UV del proprietario. Servono 2 UV per vertice d'angolo e 4 per lato.
4. **PN-AEN** [9]: 9 indici per triangolo; i punti di controllo del lato si mediano con quelli del vicino. Non serve se le normali sono già saldate.
5. **Saldatura dopo il calcolo** [3]: passata su lati e angoli. Solo se il resto non basta.
- **Bit identici:** baricentriche con quantizzazione simmetrica attorno a 0,5 (1,0 → 32768 in [7], 65534 in [2]); capi sempre nello stesso ordine; `precise` in GLSL. Il più semplice: la compute scrive le posizioni di lato con la stessa funzione e gli stessi argomenti.
- **Mip dello spostamento:** `λ = log2(spaziatura_vertici·texel_per_metro)`, da `d` e non dal triangolo, continuo, uguale sui due lati. Senza, il rilievo sfarfalla.
- **Scatola dell'oggetto** allargata dell'altezza massima (`custom_aabb`), altrimenti il motore la scarta ai bordi dello schermo.

### Micro-mesh: le idee da prendere [12][13]
- Spostamento lungo direzione interpolata: `P = Σ bᵢ·Pᵢ + h·Σ bᵢ·Dᵢ`. La direzione `Dᵢ` massimizza il minimo prodotto scalare con le normali delle facce attorno: più robusta della normale media.
- Livello per area uniforme: `s = l + ½·log2(area/area_media)`; vicini al massimo a un livello di distanza, un bit per lato dimezza i segmenti. Con §3 il vincolo cade.
- 11 bit per altezza, circa 7 già senza artefatti visibili: 1 byte per microvertice è un punto di partenza credibile. Compressione media 15:1 sui modelli provati.
- **Memoria [D]:** N = 16 dà 153 microvertici per triangolo base, cioè 153 byte: 100 mila triangoli base unici = 15 MB.
- DJM (2026) [13]: base migliore, errore 0,130 contro 0,226 a 256 suddivisioni; 15 minuti per la base e solo mesh chiuse. Da provare solo se la decimazione semplice delude.

## 6. Geometria minuta: dove, quanta, come sfuma
### Collocazione deterministica
- **Eliminazione dei campioni** (Yuksel) [14]: da M = 3N punti casuali si tolgono quelli di peso massimo, `w = Σ (1 − min(d, 2r)/2r)⁸`, `r = sqrt(A/(2√3·N))`. Ripetendo per N/2, N/4… e invertendo l'ordine si ha un elenco in cui **ogni prefisso è rumore blu**. È il rango che ci serve. Calcolo una volta sola, prima.
- **In gioco [D]:** una piastrella periodica di 1024 punti `(x, y, rango)`, cioè 8-16 KB, ripetuta su celle agganciate al mondo; `hash(cella, indice)` decide specchio, rotazione di 90°, scala e variante. La distanza dell'eliminazione va presa periodica. Ruotare o specchiare per cella rompe il rumore blu sui bordi: provare, e se si vedono coppie troppo vicine usare 4-8 piastrelle compatibili.
- **Horizon** [15]: mappa di densità, poi soglia ordinata su punti a spaziatura uniforme scalati con l'ingombro, poi altezza e normale. Tipi con la stessa impronta si sommano a strati con **doppia soglia** (`somma_prima ≤ rango < somma_dopo`): così un punto riceve un solo oggetto. Circa 250 µs medi di GPU. Due tipi non si compenetrano mai, ed è la regola per ghiaia, foglie e rametti.
- **Su una mesh** (scaglie, licheni): stesso elenco per triangolo in baricentriche, con conteggio `area·densità`. Per scaglie ordinate [16]: esagonale da una linea guida, poi Voronoi centrato **anisotropo** con campo di direzioni levigato. È lavoro da preparazione, non da fotogramma: precalcolare siti e direzioni, in gioco solo istanze.

### Densità continua e dissolvenza
Da Cook (Pixar) [17], con rango `x ∈ [0,1)`, quota viva `λ` e mezza finestra `t` (Cook usa 0,1 fisso e `area = f/λ`; `t`, `c` e `m` qui sotto sono una nostra correzione [D]):

```
λ(d) = min(1, (d0/d)^p)                       // p = 1 è il valore di Cook; p = 2 tiene circa costante il numero per pixel
t    = 0.1·λ ;  c = λ + t                     // finestra che si stringe con λ: a λ = 0 non resta nessuno, a λ = 1 ci sono tutti
f    = clamp((c + t − x)/(2t), 0, 1)          // 0 = assente, cresce con continuità
m    = c ≤ 1−t ? c : 1 − (1+t−c)²/(4t)        // media di f su tutti i ranghi
area = f/m                                    // compensa chi è sparito
```

- Verificato in Python: l'area totale resta 1 per λ da 0,01 a 1. Con la finestra fissa di Cook, invece, a λ = 1 l'ultimo elemento è a metà e a λ = 0 qualcuno resta.
- Erba: `area` va tutta in larghezza. Sassi e foglie: scala lineare `sqrt(area)`, con tetto 1,3-1,5 perché oltre si notano crescere [D]. Preferire densità bassa e forma giusta a sassi gonfiati.
- Il rango **non** deve dipendere da posizione, taglia, orientamento o colore, altrimenti cambia l'aspetto medio. Meno elementi e più grandi fanno salire il contrasto. Cook lo riporta giù avvicinando i colori alla media: `c' = c̄ + sqrt(λ)·(c − c̄)`.
- **Sotto 1 pixel** non disegnare: `f` moltiplicato per `smoothstep(0.7, 1.5, raggio·K/d)`; al loro posto resta il materiale del suolo, con **lo stesso colore medio** della ghiaia. Senza questo passaggio di consegne si vede un anello.
- **AMD, erba con mesh shader** [18]: `F = lerp(32, 2, pow(sat(d/(1,05·d_max)), 0,75))`, fili `ceil(F)`, larghezza ×`32/F`, ultimo filo ×`frac(F)`. Attenzione [D]: per F intero `frac` vale 0 e l'ultimo filo manca; usare `F − (ceil(F) − 1)`. È la stessa matematica di sopra, in compute e indiretto senza mesh shader.
- **Livelli di mesh dell'elemento:** filo da 15 e 7 vertici, con il passaggio che piega i 15 sulla forma dei 7 prima dello scambio [19]. Per i sassi: §3 su un ottaedro o icosaedro base, 8-20 triangoli da lontano, 128-320 da vicino.
- **Erba in *Ghost of Tsushima*:** circa 1 milione di fili valutati, 83 mila disegnati, 2,5 ms su PS4 [19]; ombre dei fili giudicate troppo care, sostituite da altezza approssimata e ombre in spazio schermo [20]. La diapositiva che dà i numeri non nomina il gioco; un secondo articolo gli attribuisce 83 mila fili e 2,5 ms [21].
- **Alberi AMD (2025)** [22]: anello per anello con fattore proprio (niente crepe), foglie tolte e le altre ingrandite, e un **regolatore**: se il fotogramma sfora si abbassa prima il parametro che si nota meno, con limite alla velocità del cambio. Da copiare come idea: `ε` e `d0` guidati dal tempo misurato.
- **Rivestire una mesh con elementi** (Raad 2025) [23]: un elemento per faccia e per vertice, risoluzione proporzionale a `sqrt(area_schermo)`, scarto con cono di normali. Codice **CC BY-NC: non utilizzabile** in un gioco in vendita; l'idea sì.

## 7. Come entra in Godot 4.7.2 [D, letto nel sorgente del motore]
- Il comando indiretto ha 5 interi per superficie; il motore lo riempie alla creazione e poi tocca solo `instanceCount`. In `render_forward_clustered.cpp` disegna con `draw_list_draw_indirect`, un comando per superficie.
- **Schema A, primo prototipo.** Compute: fattori per lato → scarto (tronco, faccia nascosta prudente, Hi-Z) → una lista per classe N. Ogni istanza porta trasformata dell'oggetto, numero del triangolo e tre `ℓ` in `INSTANCE_CUSTOM`. Il vertex shader legge il triangolo base da texture e applica §3-§5. Un disegno per classe e per materiale.
- **Schema B, se i triangoli di A sono troppi.** Compute espande in un elenco `(toppa, triangolo)` da 4 byte per triangolo; si disegna una mesh di 64 triangoli ripetuta `ceil(T/64)` volte, con `VERTEX_ID` e numero di blocco. 500 mila triangoli = 2 MB di elenco; il vertex shader gira 3 volte per triangolo.
- **Ombre.** Stessa lista della camera = spariscono i proiettori fuori campo. Proposta: mesh base solo-ombra per tutto l'oggetto, abbassata verso l'interno di una quota pari all'altezza massima; dettaglio senza ombra propria nella mappa, più ombre di contatto. Rischio: luce che filtra alle basi e auto-ombra; da guardare con sole basso. Ghiaia ed elementi sotto 5 cm: fuori dalle mappe d'ombra.
- **Tetto fisso ai buffer:** contatore atomico, e scrittura solo se `posto < capienza`; il conteggio del comando va limitato alla capienza. Se si sfora, alzare `ε` nel fotogramma dopo, non troncare la lista (lampeggerebbe).
- Animati con scheletro: il vertex shader dovrebbe leggere le posizioni già deformate. Non studiato: partire da rocce, terreno e architettura.

## 8. Prove da chiedere al prototipo
Crepe: sfondo magenta, fattori casuali per lato, UV spezzate, zero pixel magenta nella sagoma. Scatti: carrellata lenta contro il modello denso, la differenza fra fotogrammi vicini non salta quando `ℓ` passa un intero. Densità: somma di `area` per anello di distanza, costante entro il 5%. Conti: triangoli per classe, scartati e tenuti, byte per oggetto e totali; tempi solo sul PC di Valerio.

## Fonti
1. Benyoub, Dupuy, *Concurrent Binary Trees for Large-Scale Game Components*, HPG 2024 — [arXiv](https://arxiv.org/abs/2407.02215) [A in parte], testo CC BY 4.0; [codice](https://github.com/AnisB/large_cbt) [A], **nessuna licenza trovata: non copiare**. [libcbt](https://github.com/jdupuy/libcbt) [A solo la licenza]: MIT o dominio pubblico.
2. Karis, [How to tessellate](https://graphicrants.blogspot.com/2026/02/how-to-tessellate.html), 2026 [A]. Vedi anche [Variable sized work](https://graphicrants.blogspot.com/2026/03/variable-sized-work.html) [A].
3. Hable, [Adaptive Tessellation and Subdivision](https://advances.realtimerendering.com/s2026/content/Adaptive%20Tessellation%20and%20Subdivision_7.pdf), SIGGRAPH 2026 [A]; codice d'esempio dichiarato MIT.
4. Hable, [Compute tessellation with clamped parallelograms](https://filmicworlds.com/blog/compute-tessellation-with-clamped-parallelograms/), 2026 [A]; codice MIT, in due pagine HTML con JavaScript.
5. Fisher e altri, [DiagSplit](https://graphics.stanford.edu/%7emdfisher/Data/DiagSplit.pdf), 2009 [A].
6. Karis, [Possible approaches for tessellation](https://graphicrants.blogspot.com/2026/02/possible-approaches-for-tessellation.html), 2026 [A].
7. NVIDIA, [vk_tessellated_clusters](https://github.com/nvpro-samples/vk_tessellated_clusters) [A, letto il codice]: Apache-2.0, tabella compresa.
8. Boubekeur, Alexa, [Phong Tessellation](https://perso.telecom-paristech.fr/boubek/papers/PhongTessellation/), 2008 [A solo la pagina]; formule da [Phong Tessellation and PN Polygons](https://diglib7.eg.org/bitstream/handle/10.2312/egsh20171012/049-052.pdf), 2017 [A].
9. McDonald, Kilgard, [PN-AEN Triangles](https://developer.download.nvidia.com/whitepapers/2010/PN-AEN-Triangles-Whitepaper.pdf), 2010 [A].
10. Unity, [esempi di tassellazione](https://docs.unity.com/en-us/engine/6000.6/manual/materials-and-shaders/shaders/writing-shaders-birp/writing-surface/sl-surface-shader-examples/tessellation) [A].
11. Dudash, [My Tessellation Has Cracks](https://developer.download.nvidia.com/assets/gamedev/files/gdc12/GDC12_DUDASH_MyTessellationHasCracks.pdf), GDC 2012 [A].
12. Maggiordomo, Moreton, Tarini, [Micro-Mesh Construction](https://micromesh.di.unimi.it/micromesh_construction_LOWRES.pdf), 2023 [A]. [vk_displacement_micromaps](https://github.com/nvpro-samples/vk_displacement_micromaps): Apache-2.0 [A solo la licenza].
13. [DJM: Compact Base Meshes for Displacement Mapping](https://arxiv.org/pdf/2606.22880), 2026 [A]; licenza del codice non trovata.
14. Yuksel, [Sample Elimination](https://www.cemyuksel.com/research/sampleelimination/sampleelimination.pdf), 2015 [A].
15. van Muijden, [GPU-Based Procedural Placement in Horizon Zero Dawn](https://www.slideshare.net/slideshow/gpubased-procedural-placement-in-horizon-zero-dawn/72897079), GDC 2017 [A, solo testo delle diapositive].
16. Landreneau, Schaefer, [Scales and Scale-like Structures](https://people.engr.tamu.edu/schaefer/research/scales.pdf), 2010 [A].
17. Cook e altri, [Stochastic Simplification of Aggregate Detail](https://graphics.pixar.com/library/StochasticSimplification/paper.pdf), 2007 [A].
18. AMD, [Procedural grass rendering](https://gpuopen.com/learn/mesh_shaders/mesh_shaders-procedural_grass_rendering/) [A in parte]; licenza del codice non trovata.
19. [Diapositive sull'erba procedurale](https://origami.projet.liris.cnrs.fr/topics/gdl/gdl_talk_49/GDL26.03_2025.pdf), gruppo GDL, 2025 [A].
20. Wohllaib, [Procedural Grass in Ghost of Tsushima](https://gdcvault.com/play/1027214/contactUs), GDC 2021 [A solo la scheda]; contenuto da un [riassunto di terzi](https://gist.ly/youtube-summarizer/procedural-grass-systems-in-ghost-of-tsushima-achieving-art-direction) [A].
21. [What We Can Learn From Grass in Ghost of Tsushima](https://hashnode.com/posts/what-we-can-learn-from-grass-in-ghost-of-tsushima-renders/69e130b2ffbb787634eb9ef4) [A, solo l'introduzione]. In Godot: [GodotGrass](https://github.com/2Retr0/GodotGrass) [A], MIT, piastrelle da CPU con cambi di livello visibili per ammissione dell'autore.
22. AMD e HS Coburg, [Real-Time GPU Tree Generation](https://gpuopen.com/download/Real-Time_GPU_Tree_Generation.pdf), HPG 2025 [A].
23. Raad e altri, [Real-time Procedural Resurfacing Using GPU Mesh Shader](https://diglib.eg.org/handle/10.1111/cgf70075), 2025 [A il riassunto]; [codice](https://github.com/andarael/resurfacing) [A], CC BY-NC 4.0.
Non aperti: Horizon in PDF e *Procedural Generation with GPU Work Graphs* (AMD): errore del sito. [Watertight Incremental Heightfield Tessellation](https://www.cg.tuwien.ac.at/research/publications/2022/cornel-2022-wih/cornel-2022-wih-paper.pdf) [V], possibile lettura per il terreno.
