# 1. Rilievo nel pixel shader: attraversare la mappa di altezza

Ricerca del 25/12/2026. Bersaglio: Godot 4.7.2 Forward+, GTX 1660 Super 6 GB, QHD, 16,7 ms in tutto, rilievo 4-20 cm su tile di 2-4 m.

**Quanto fidarsi.** `[A]` = pagina o PDF aperto, ma letto tramite estrazione automatica: prima di usare un numero in una decisione, ricontrollarlo sul PDF.
`[V]` = visto solo nei risultati di ricerca o citato da altri. `[N]` = conto, deduzione o prova nostra. `[?]` = non verificato.
Nessun millisecondo qui è misurato sul PC di Valerio.

## 0. In breve
1. **Base:** ricerca lineare con passi adattivi più una secante, uscita anticipata, livello di mip fissato fuori dal ciclo, dissolvenza a distanza.
   Alle altezze che ci interessano regge il confronto con i metodi più raffinati a parità di letture (§3).
2. **Sfida alla base:** mappa di coni nel secondo canale della mappa di altezza, versione corretta del 2024. Stessa funzione, altro passo.
3. **Silhouette:** la mesh è il **guscio esterno**, si scava verso l'interno con curvatura quadratica e `discard`. Serve a tronchi, bordi di tetto e spigoli.
4. **Ombra propria:** seconda marcia corta verso il sole nel `fragment`, 8-12 letture.
5. Scrivere `DEPTH` costa e in Forward+ ha un difetto noto (§6). Si accende solo dove un altro oggetto tocca il rilievo.
6. La famiglia "tessellation-free" 2021-2026 è per ray tracing: da studiare, non da portare.

## 1. Geometria comune
Spazio tangente del punto in cui il raggio entra, faccia del guscio a quota 1, fondo a quota 0.

- `H` altezza del rilievo in metri, `L` lato della tile in metri, `h(u) ∈ [0,1]` altezza lineare.
- `V = (Vx, Vy, Vz)` direzione dal punto verso la camera, normalizzata; `θ` angolo dalla normale, `Vz = cos θ`.
- Raggio, con `t ∈ [0,1]` che è la **profondità** scesa: `u(t) = u0 + S·t`, `z(t) = 1 − t`, `S = −(H/L) · V.xy / Vz` (in unità di tile).
- Distanza dal rilievo: `g(t) = (1 − t) − h(u(t))`. Si cerca la **prima** radice di `g`.
- Spostamento laterale massimo in metri: `H·tan θ`. Con H = 10 cm: 10 cm a 45°, 57 cm a 80°, 95 cm a 84°.

È quest'ultima riga a decidere i costi: a terra, con l'occhio a 1,7 m, si è a 80° già a 9,6 m di distanza.

**Quanto si vede.** Con campo verticale di 60° un pixel QHD copre `a = 2·tan(30°)/1440 ≈ 0,80 mrad`. Rilievo in pixel alla distanza `d`:

`p ≈ H·sin θ / (d·a)`

A p = 4 si arriva a circa 12 m (H = 4 cm), 31 m (10 cm), 62 m (20 cm). Oltre basta la normal map `[N]`.

## 2. Tecniche di ricerca dell'incontro
### 2.1 Parallax semplice, iterativo e POM

**Idea.** POM (Tatarchuk 2006 `[A]`): si cammina a passi uguali finché `g` cambia segno, poi si interseca il segmento.

- Passi: `N = lerp(N_max, N_min, N·V)`; nei suoi esempi 8-50 e 8-40.
- Secante fra l'ultimo punto fuori (`t_a`, `g_a > 0`) e il primo dentro (`t_b`, `g_b ≤ 0`): `t* = t_a + (t_b − t_a) · g_a / (g_a − g_b)`.
- LOD: sopra una soglia di mip (4 negli esempi) solo normal map, con miscela nell'ultimo livello.

**Costo:** N letture più quelle della secante. **Artefatti:** gradini a strati, punte sottili saltate, silhouette piatte (lo dichiara lei stessa), profondità non scritta.
**Iterativo** senza intervallo (3-4 letture): secondo Szirmay-Kalos e Umenhoffer `[A]` è "veloce ma non sicuro", può mancare il primo incontro.
**Godot:** diretto. **Giudizio:** POM con secante è la nostra base; l'iterativo solo a distanza o per rilievi sotto 2-3 cm.

### 2.2 Relief mapping: lineare più binaria o secante
**Idea** (Policarpo, Oliveira, Comba 2005 `[V]`): poche letture lineari per trovare l'intervallo, poi raffinamento.

- Binaria: dopo `k` letture l'incertezza è `(t_b − t_a)/2^k`. Robusta, guadagna un bit a lettura.
- Secante: se nell'intervallo il profilo è quasi dritto, una lettura vale 3-4 della binaria. La rassegna `[A]` ritiene di solito sufficienti 1-2 passi.

**Artefatto di fondo:** il raffinamento non recupera un incontro saltato dalla fase lineare. **Giudizio:** secante, 1 lettura; binaria solo dopo i coni rilassati.

*Contact refinement* (riparte con passo fine dentro l'intervallo): esiste uno shader per Godot su godotshaders.com `[V]`, pagina non aperta e licenza non letta.

### 2.3 Cone step mapping, rilassato e "robusto"
**Idea** (Dummer 2006, citato in tutti i lavori successivi): ogni texel `u` conserva l'apertura del cono più largo, con vertice sul rilievo, che resta vuoto.

- Cono conservativo: `c(u) = min_v ‖v − u‖ / (h(v) − h(u))` sui `v` più alti di `u` (tile per unità di altezza).
- Passo. Il punto di uscita dal cono soddisfa `|S|·Δt = c·(g − Δt)`, quindi **`Δt = c·g / (|S| + c)`**. Coincide con il listato di GPU Gems 3 `[A]`.
- Cono **rilassato** (Policarpo e Oliveira 2007 `[A]`): più largo, il raggio può forare la superficie **una sola volta**; poi binaria. Esempio: 15 passi più 6.
- La mappa di coni **non** va mipmappata con la media: si prende il **minimo** del gruppo, oppure si legge senza filtro `[A]`.

**Correttezza.** Baboud, Eisemann e Seidel `[A]`: i coni rilassati originali valgono solo per raggi che partono dal piano superiore, altrimenti aprono buchi; il tetto di passi deforma le silhouette.
*Robust Cone Step Mapping* (Bán, Valasek, Bálint, Vad, EGSR 2024 `[A]`) mostra che anche i coni conservativi sbagliano con il filtro bilineare e corregge così:

- apertura sostituita dal minimo dei 3×3 vicini: `C_ij = min_{k,l∈{−1,0,1}} C_{i+k,j+l}`;
- passo minimo: mai meno della distanza fino al prossimo bordo di cella del texel;
- generazione esatta dei coni rilassati: 11 ms per 512² su RX 5700.

| Metodo (RX 5700, Full HD, mappa 512², tetto 200) `[A]` | ms |
|---|---|
| Rilassato 2007 corretto, più binaria | 0,64 |
| Conservativo corretto, più binaria | 0,85 |
| Rilassato esatto corretto (il più solido) | 0,89 |
| Ricerca lineare, 200 passi | 1,88 |
| Ricerca lineare, 32 passi ("artefatti gravi") | 0,56 |
| Quadtree (QDM) | 2,31 |
| Maximum mipmap (Tevs) | 2,83 |

**Preparazione.** *Quick cone map* (Valasek e Bán, Eurographics 2022 `[A]`), Θ(N² log N) dalla piramide dei massimi: 1,1 ms a 1024² e 20,5 ms a 4096² su RTX 2060. Quindi anche a gioco avviato, se servisse.

**Vincoli per noi `[N]`:**

- La tile va trattata come ciclica quando si calcolano i coni.
- Coni e **anti-ripetizione** (tile ruotate o spezzate) non convivono: alla giunzione il cono mente. Lì serve la ricerca lineare.
- Miscela di strati (terreno): con pesi costanti `h = Σ wᵢhᵢ` vale il cono **conservativo** `1/c = Σ wᵢ/cᵢ`; con `h = max(hᵢ)` vale `c = min cᵢ`. Con i coni rilassati no.
- Cambiare `H` o `L` non obbliga a ricalcolare: se `c` è salvata per altezza unitaria, `H/L` entra solo in `S`.

**Giudizio:** seconda tecnica da provare, soprattutto su muri, tetti e corteccia (uno strato, UV continue).

### 2.4 Piramide dei massimi: Tevs 2008, QDM
**Idea** (Tevs, Ihrke, Seidel 2008 `[A]`): il mip di livello `l` conserva il **massimo** di 2×2 texel. Se il raggio passa sopra il massimo della cella salta tutta la cella, altrimenti scende di livello.

- Attraversamento: con `M_l` massimo della cella, il raggio la tocca solo se all'uscita `z(t_uscita) < M_l`. Se no `t ← t_uscita` e si può risalire; se sì `t ← max(t, 1 − M_l)` e `l ← l − 1`.
- LOD: ci si ferma al livello la cui cella è già più piccola del pixel.
- Preparazione: 7,5 ms per 4096² su GeForce 8800 Ultra. Memoria: +1/3.

**Numeri del loro articolo** (1024×768, 8800 Ultra): a 1024² coni rilassati 227 fps, piramide con LOD 90, uniforme più binaria 56; a 4096² piramide 77, uniforme 9. Vince contro la **lineare fine** quando la mappa è enorme.
**Perché per noi no:** Bán 2024 la dà circa 3 volte più lenta dei coni; Baboud 2011 la trova meno efficiente anche oltre 4096². Diramazioni e salti di mip rompono la cache.
Il rilievo che si vede copre di solito pochi centinaia di texel di raggio, non l'intera tile.
**QDM** (Drobot, GDC Europe 2009 e GPU Pro) è la variante per giochi, con miscela di altezze: scheda GDC `[A]` senza contenuto, slide non lette `[?]`.
**Giudizio:** scartata per la vista. Resta utile l'idea della piramide per **ombre lunghe**: Jung e altri 2020 `[A]` scendono circa 5 livelli con al massimo 3 letture ciascuno (GTX 970M, Full HD: 5,4 ms per frame contro 18,2 a passi uniformi).

### 2.5 Distance functions
Donnelly, GPU Gems 2 `[A]`: texture 3D di distanze (256×256×16), `p ← p + dir·D(p)`, 16 letture (8 se il rilievo è morbido).
**Contro:** a 1024×1024×32 sono 32 MB per materiale a 8 bit `[N]` e i sassi piccoli spariscono.
Il seguito moderno è *Backface Distance Fields* (Bán, Bálint, Valasek 2025 `[A]`): 9-22% più veloce dello sphere tracing, ma sempre su volumi. **Giudizio:** scartata.

## 3. Prova nostra: quante letture servono davvero `[N]`
Conto in numpy, non immagini né millisecondi: ciottoli sintetici di circa 18 cm su tile di 3 m, mappa 256², 20 000 raggi casuali, verità con 2000 passi.
Percentuale di raggi con errore oltre 2 cm lungo la vista; fra parentesi le letture medie.

| H, angolo | Lineare 16 + sec. | Lineare 24 + sec. | Lineare 32 + sec. | Coni conservativi, tetto 24 | Coni rilassati approssimati, tetto 24 + 5 binarie |
|---|---|---|---|---|---|
| 5 cm, 80° | 1,5 | 0,9 | 0,7 | 0,6 (9,9) | 1,2 (14,9) |
| 10 cm, 65° | 0,8 | 0,5 | 0,4 | 0,3 (8,6) | 1,1 (14,3) |
| 10 cm, 75° | 2,3 | 1,4 | 1,0 | 1,8 (11,2) | 2,0 (15,5) |
| 10 cm, 80° | 5,6 | 3,4 | 2,3 | 6,2 (13,3) | 3,6 (16,3) |
| 10 cm, 84° | 15,1 | 8,4 | 5,9 | 14,2 (16,0) | 6,5 (17,7) |
| 20 cm, 75° | 9,4 | 5,6 | 3,6 | 10,8 (14,7) | 5,4 (17,0) |
| 20 cm, 84° | 50,5 | 31,8 | 20,1 | 31,1 (19,8) | 12,6 (20,3) |

La lineare qui è contata senza uscita anticipata: in pratica spende meno. I coni contano una lettura per passo (altezza e cono nella stessa texture).

**Che cosa ne ricaviamo**

- **Regola dei passi:** l'errore resta al 3-6% quando il passo laterale è circa **1/7 della forma dominante** `D`: `N ≈ 7·H·tan θ / D`. Va ritrovata sulle nostre mappe.
- Fino a 10 cm e 80° i metodi si equivalgono a parità di letture: i coni devono guadagnarsi il posto sul PC. Vincono con 20 cm o a 84°.
- Coni con tetto basso (8-12) sono **peggio** della lineare: il raggio si ferma prima e il rilievo "nuota". Mai sotto 16.
- **20 cm visti radenti non si risolvono nel pixel a costo umano**: quella parte spetta alla geometria.

La prova usa una sola mappa a bassa risoluzione e coni rilassati approssimati (non quelli esatti del 2024). Non riproduce crepe sottili, dove i coni dovrebbero rendere di più.

## 4. Silhouette corrette
### 4.1 Guscio esterno con curvatura quadratica (la scelta consigliata)

**Idea** (Oliveira e Policarpo, rapporto RP-351, 2005: la pagina dell'autore lo descrive `[A]`, il PDF non è stato trovato; formule dalla rassegna di Szirmay-Kalos e Umenhoffer `[A]`).
Attorno al punto la superficie si approssima con `h_q(u,v) = a·u² + b·u·v + c·v²`. Invece di curvare la superficie si curva il raggio, e se esce senza aver toccato nulla si scarta il pixel.

Forma che useremmo, con la mesh gonfiata di `H` e curvatura `κ` nella direzione del raggio (convessa positiva, `κ = κ₁cos²φ + κ₂sin²φ`) `[N]`:

`z(s) = H − s·cos θ + ½·κ·s²·sin²θ`   (`s` = metri lungo il raggio, `z` = altezza sopra il fondo)

- Il raggio esce dal guscio in `s_out = 2·cos θ / (κ·sin²θ)`: nessun incontro prima di `s_out` ⇒ `discard`.
- Può mancare anche il fondo solo se `cot²θ < 2κH`. Tronco di raggio 25 cm e H = 4 cm: oltre 60°, cioè l'ultimo 13% circa della larghezza per lato. Altrove `discard` non scatta mai.
- Tronchi e colonne sono cilindri: `κ` è una costante del materiale. Per mesh qualsiasi: due curvature per vertice, ai minimi quadrati sui vicini, da Blender in `CUSTOM0`.
- Pareti e tetti piani: nessuna curvatura; si scarta quando `u(t)` esce dal rettangolo della parete (limiti nei dati del vertice). È quanto descrive anche 80 Level per UE5 `[A]`.

**Artefatti:** la quadrica è un'approssimazione locale, si vedono scatti dove `κ` cambia bruscamente; le giunte UV tagliano il raggio.
**Costo:** nessuna lettura in più, ma `discard` riduce l'early-Z.
**MSAA:** il ritaglio avviene per pixel e non per campione, quindi il bordo scavato **non** è lisciato dal nostro MSAA `[N]`. Da provare `alpha_to_coverage`; con FSR 2 o TAA il problema si attenua.

### 4.2 Prismi e shell mapping
- **Hirche, Ehlert, Guthe, Doggett 2004** `[A]` (solo scheda): ogni triangolo estruso lungo le normali diventa un prisma, il pixel shader ci marcia dentro; secondo i lavori successivi il prisma è diviso in 3 tetraedri.
- **Jeschke, Mantler, Wimmer 2007** `[A]`: i tetraedri danno pieghe visibili lungo i bordi; la versione liscia è 2,3-4,3 volte più lenta, quella curva altre 2,2-3,8.
- **Dachsbacher e Tatarchuk 2007** `[A]`: niente tetraedri, facce laterali bilineari e gradiente di texture costante lungo il raggio. Radeon X1950: 79 fps per una sfera di 500 triangoli.

**Godot:** niente geometry shader, i prismi andrebbero costruiti prima: fino a 8 triangoli per triangolo e molto ridisegno sovrapposto, proprio dove siamo limitati dai pixel. **Giudizio:** scartati.

### 4.3 Fin
Strisce perpendicolari ai bordi di silhouette, come per il pelo: nessuna fonte aperta le usa per altezze tileable `[?]`. In Godot vanno generate per tutti gli spigoli e nascoste nel vertex shader.
**Giudizio:** solo come geometria vera e mirata (creste di tetto, spigoli di muro, orli di roccia), che è modellazione.

## 5. Ombra propria verso il sole
Stessa marcia dal punto trovato `(u*, z*)` verso `L`, con `S_L = (H/L_tile)·L.xy/L.z` e quota che **sale**: `z(r) = z* + r`, `r ∈ [0, 1 − z*]`.

- Ombra dura: esiste `r` con `h(u* + S_L·r) > z* + r`.
- Ombra morbida (nella linea di Tatarchuk, ridotta a una formula `[N]`): `ombra = saturate( k · max_i ( (h_i − z* − r_i) / r_i ) )`. Il rapporto è la pendenza che copre il sole, quindi la penombra si allarga con la distanza dall'ostacolo. `k` si regola a occhio.
- Letture concentrate vicino al punto: `r_i = (1 − z*)·(i/n)²`, `n = 8`; 12 con sole basso.
- Si salta quando `N·L ≤ 0`, se `z* > 0,97`, o se `p < 4 px`.
- Limite della corsa laterale: `H/tan(elevazione)`: a 10° di sole 10 cm fanno 57 cm. Oltre 60 cm si taglia e si sfuma.

**Dove metterla in Godot.** `light()` gira per ogni luce e il `fragment` non conosce la direzione del sole. Quindi: direzione in un parametro globale, marcia nel `fragment`, risultato in una varying, e in `light()` si moltiplica per `ATTENUATION` solo se `LIGHT_IS_DIRECTIONAL`. Il progetto usa già globali e un `light()` comune (`storybook_ramp.gdshaderinc`).
La documentazione consente di passare dati da `fragment()` a `light()` con le varying `[A]`. Naughty Dog dichiara "parallax shadows" sul muschio di Uncharted 4 "dove ce lo possiamo permettere" `[A]`.

**Ombre ricevute da altri oggetti.** `LIGHT_VERTEX` è la copia scrivibile di `VERTEX` per luci e ombre `[A]`. Attenzione `[N]`: se ci si mette il punto scavato e la mesh proietta ombra, quel punto sta **sotto** la mesh e risulta tutto in ombra.
Si usa il punto dello stesso raggio di sole che giace sulla mesh:

`LIGHT_VERTEX = P + L · d / max(N·L, 0,15)`   (`P` punto scavato in spazio vista, `d` profondità sotto la mesh in metri)

Così l'ombra di Wren segue i sassi e non nasce ombra spuria. Sulle lampade l'errore è di pochi centimetri.

## 6. Profondità, early-Z e passata delle ombre
**Come si scrive:** `vec4 c = PROJECTION_MATRIX * vec4(P, 1.0); DEPTH = c.z / c.w;`. Se `DEPTH` è scritta in un ramo va scritta in tutti `[A]`. Godot usa Z invertita `[V]`.

**Che cosa si perde**

1. *Early-Z.* La scheda non può scartare prima dello shader un pixel di cui non conosce la profondità. La "profondità conservativa" (`depth_less`/`depth_greater`) lo recupera in parte: nella prova di Pettineo, 8,7 ms senza scrittura, 11,8 con, 9,5 conservativa (HD 5830, 720p) `[A]`.
   Il nostro guscio scava solo verso l'interno, quindi rispetterebbe la condizione, ma la pagina di Godot sugli shader spaziali non offre la parola chiave `[A]`.
2. *Marcia doppia.* In Forward+ c'è una passata di profondità prima del colore: con `DEPTH` o `discard` anche quella deve eseguire la marcia. È una deduzione `[N]`: il sorgente di Godot non è stato leggibile da qui.
3. *Puntini neri.* Difetto segnalato sul forum: la profondità delle due passate non coincide e alcuni pixel falliscono la prova; nessuna soluzione pulita, un utente lo conferma nel luglio 2026 sulla 4.7 `[A]`.
   Da provare: la stessa funzione senza rumore dipendente dal tempo, passi interi, nessuna derivata nel calcolo della profondità.
4. *Passata delle ombre.* Lo shader vedrebbe la direzione della luce e rifarebbe la marcia per ogni cascata. Esiste `IN_SHADOW_PASS` `[A]` (assente nella pagina della 4.4: verificare sulla 4.7.2). Con `IN_SHADOW_PASS` si esce subito: niente marcia, `DEPTH = FRAGCOORD.z`.

**Regola proposta**

| Superficie | `DEPTH` | `discard` | Proietta ombra |
|---|---|---|---|
| Terreno | no all'inizio; sì solo se i contatti di erba, piedi e sassi stonano | no | mesh liscia |
| Muri e tetti | no | solo ai bordi, variante separata | mesh liscia |
| Tronchi vicini | no | sì, solo LOD0 | mesh liscia |
| Rocce con oggetti incastrati | prova A/B | no | mesh liscia |

Senza `DEPTH`, SSAO e ombre di contatto (che leggono la profondità) vedono la mesh liscia: l'ombra propria del §5 e l'AO della texture devono bastare.

## 7. Mip, gradienti, aliasing
- **Mai derivate della UV spostata:** salta da un pixel all'altro e crea cuciture di mip. Prima del ciclo `dx = dFdx(uv)`, `dy = dFdy(uv)`; colore e normale finali con `textureGrad(tex, u*, dx, dy)`. Lo fanno Tatarchuk e Donnelly `[A]`.
- **Altezza a mip costante:** `textureLod(altezza, u, λ)`, con `λ = max(0, log2(N_tex·√|dx × dy|) + b)`. La media geometrica dei due assi evita che di taglio il rilievo si appiattisca; `b` fra 0 e 0,5 `[N]`.
  Arrotondando `λ` all'intero si evita la trilineare, che costa il doppio; miscela solo se si vedono salti.
- **4096 non servono per l'altezza.** Su 3 m un texel è 0,73 mm; un pixel QHD copre 0,8 mm a 1 m e 3,2 mm a 4 m. Consigliato **R (altezza) o RG (altezza e cono) separata, 1024 o 2048**, BC4/BC5. Leggere 20 volte l'albedo a 4096 per il suo alfa spreca cache e banda `[N]`.
  Verificare che l'alfa compresso non lasci terrazze: 8 bit su 20 cm sono gradini di 0,8 mm.
- **Sfumatura a distanza:** scala `H` con `smoothstep(3, 6, p)`; a `p < 3` ramo spento con un vero `if` sul pixel. Unity HDRP espone la stessa idea come "Fading mip level start", con passi minimi e massimi e "Depth Offset" facoltativo `[A]`.
- **TAA e jitter.** Con TAA si può sfasare la partenza di una frazione di passo per pixel e usare metà passi (80 Level descrive passi variati a dithering, risolti dal TAA `[A]`).
  Da noi il predefinito è MSAA: il rumore **resterebbe visibile**. Si accende solo con FSR 2, mai insieme a `DEPTH` (§6.3). I vettori di moto vengono dalla mesh, non dal rilievo: possibili scie nei solchi `[N]`.
- **Sfarfallio speculare:** di taglio il rilievo accosta normali lontane; alzare `ROUGHNESS` con la varianza della normale nel mip.

## 8. Famiglia "senza tassellazione" per ray tracing
| Lavoro | Idea | Numeri letti | Per noi |
|---|---|---|---|
| Thonat e altri, 2021 `[A]` scheda | gerarchia min-max sulla mappa, limiti proiettati al volo sulla mesh | nessuno nella scheda | no: serve un raggio che attraversa la mesh |
| RMIP, Thonat e altri, 2023 `[A]` scheda | inverte lo spostamento, limiti su rettangoli allungati | da 2 a circa 10 volte lo stato dell'arte | no; utile l'idea dei **rettangoli allungati** lungo il raggio |
| Ogaki, 2023 `[A]` scheda | raggi curvi come funzioni razionali di grado 2 in spazio texture | nessuno nella scheda | la nostra parabola (§4.1) ne è la versione povera |
| Hoetzlein, 2025 `[A]` | prismi a offset paralleli: il raggio torna lineare in texture | 40-60% sopra RMIP sui raggi primari, RTX 4090 | conferma: offset paralleli = marcia semplice. L'autore lo **sconsiglia per i terreni** |
| Xu, Zhou, Budge, 2026 `[A]` | quadtree con **piano inclinato più residuo** invece di min-max | 3,4 volte Ogaki in media, RTX 6000 Ada | idea buona per il futuro: 3-4 canali per nodo |
| NIST, Du e altri, 2026 `[A]` | rete neurale che piega i contorni dell'immagine | 7,7 ms a 1080p su RTX 5090 | impossibile sulla nostra scheda |

Prima di adottare idee di questa famiglia: esistono brevetti su strutture simili (US11908063, US12494012 `[V]`).
Per i campi di altezza in raster c'è un confronto recente (Malyshau 2026 `[A]`): marcia fino a 128 passi più bisezione contro 5 alternative; la **mesh** vince in media su tutte le schede (RTX 5070: 0,50 contro 0,79 ms a 1280×800).

## 9. Nei giochi
- **Crimson Desert** (2026): analisi di sviluppatori esterni indicano POM con silhouette su muri e suolo, visibile anche nella profondità; difetto notato, tremolio ai bordi. **Non confermato** da Pearl Abyss `[A]`.
- **CryEngine**: "Silhouette POM" nella documentazione; il testo dell'articolo non è risultato leggibile `[V]`.
- **Uncharted 4**: parallax occlusion e ombre parallax da mappa di altezza, muschio compreso; nessun costo dichiarato `[A]`.
- **Terreno di Call of Duty** (Etienne 2023 `[A]`): spostamento **sui vertici** dove c'è la tassellazione, dati BC4 in pagine virtuali; nel pixel solo un parallax economico sul ghiaccio.
- **Rise of the Tomb Raider** `[A]`: neve deformata con compute e tassellazione, non nel pixel.

Quadro coerente: forme grandi nella geometria, forme piccole nel pixel, ombre proprie come primo guadagno visivo.

## 10. Costo stimato sulla GTX 1660 Super `[N]`
La scheda ha 88 unità texture a 1,78 GHz `[A]`: al massimo 157 miliardi di letture bilineari al secondo, cioè **circa 42 letture per pixel QHD per millisecondo**, in teoria.
Da Bán 2024 (il rapporto fra le due schede è nostro, con i dati della RX 5700 a memoria `[?]`): lineare da 32 a 200 passi = +1,32 ms in Full HD su RX 5700, cioè 7,9 µs a passo. Con 1,78 volte i pixel e circa 1,6 volte meno letture al secondo della nostra scheda: **circa 22 µs a passo a schermo pieno**.

| Caso a schermo pieno | Letture medie | Stima ottimista | Con cache fredda (×2-3) |
|---|---|---|---|
| Lineare 8-24 + secante | 12-16 | 0,35 ms | 0,7-1,1 ms |
| Più ombra propria a 8 | 20-24 | 0,55 ms | 1,1-1,7 ms |
| Più `DEPTH` (marcia doppia) | 32-40 | 0,9 ms | 1,8-2,7 ms |

Il tetto che proporrei è **1,5 ms** nella vista a piedi: Pianure in QHD è già sopra i 16,7 ms in alcune viste (`docs/tech/tecniche-nuove-rendering-2026-12.md`), quindi il rilievo va pagato con un risparmio altrove.

## 11. Che cosa prototipare
**P1. Lineare adattivo + secante + ombra del sole** (terreno, muri, tetti)

| Parametro | Partenza | Intervallo |
|---|---|---|
| Passi vista | `clamp(ceil(7·H·tan θ / D), 8, 24)` | massimo 32 ad alta qualità |
| Raffinamento | 1 secante | 0-2 |
| Limite di `tan θ` | 6 (circa 80°), poi `H` cala | 4-8 |
| Mappa di altezza | R BC4 1024, mip intero, `b = 0,25` | 1024-2048 |
| Letture ombra | 8, spaziatura quadratica | 6-12 |
| Dissolvenza | da 6 a 3 px di rilievo | 8-4 se costa |
| `H` | terra 4-6 cm, muri 4-8, roccia 8-12 | oltre 12 cm: geometria |
| `DEPTH`, `discard` | spenti | - |

**P2. Coni nello stesso shader** (muri, tetti, corteccia, una sola mappa): RG BC5 1024, `√c` nel secondo canale per usare meglio gli 8 bit, minimo 3×3, mip con il **minimo**, passo minimo fino al bordo di cella,
tetto 16-24. Prima i conservativi con 1 secante; poi i rilassati **esatti** del 2024 con 4-5 binarie. Si tiene solo se a parità d'immagine toglie almeno il 20% del tempo di P1.

**P3. Guscio curvo con silhouette** (tronchi LOD0, colonne, spigoli): P1 più la parabola del §4.1, mesh gonfiata di `H`, `κ` costante sui cilindri, `discard`, uscita immediata in `IN_SHADOW_PASS`, solo entro 12-15 m.

**Prove da fare:** stessa camera a 45°, 70°, 80° e in movimento; P1 contro verità a 256 passi; tempo della scheda in QHD con `DEPTH` spenta e accesa; ricerca dei puntini neri; bordo del tronco con MSAA 2x, `alpha_to_coverage` e FSR 2.

**Da scartare:** iterativo senza intervallo (rilievo oltre 3 cm), piramide dei massimi/QDM per la vista, distanze 3D, prismi e tetraedri, fin generiche, tutta la famiglia ray tracing, scrittura di `DEPTH` ovunque.

## 12. Fonti
Aperte `[A]`, con tipo e contenuto.

**Ricerca dell'incontro**

- [POM, corso SIGGRAPH](https://advances.realtimerendering.com/s2006/Chapter5-Parallax_Occlusion_Mapping_for_detailed_surface_rendering.pdf) (Capitolo, Tatarchuk 2006): listati completi, passi adattivi, LOD per mip, ombra morbida; [GPU Gems 3, cap. 18](https://developer.nvidia.com/gpugems/gpugems3/part-iii-rendering/chapter-18-relaxed-cone-stepping-relief-mapping) (Capitolo, Policarpo e Oliveira 2007): coni rilassati, shader, mip dei coni.
- [Robust Cone Step Mapping](https://diglib.eg.org/bitstreams/c6853f7d-4962-412f-927e-462fe29031d1/download) (Articolo, Bán e altri 2024): correzioni, confronto a tempi con QDM e maxmip; [Quick Cone Map Generation on the GPU](https://diglib.eg.org/bitstream/handle/10.2312/egs20221021/013-016.pdf) (Articolo breve, Valasek e Bán 2022): generazione in millisecondi, tempi su RTX 2060.
- [Precomputed Safety Shapes](https://graphics.tudelft.nl/~eisemann/publications/Baboud2011HeightField/article.pdf) (Preprint TVCG, Baboud, Eisemann, Seidel (circa 2011)): errori dei coni rilassati, confronto con maxmip; [Maximum Mipmaps](https://pure.mpg.de/pubman/item/item_1325622_5/component/file_3590464/i3d08.pdf) (Articolo I3D, Tevs, Ihrke, Seidel 2008): algoritmo, tabelle fino a 4096².
- [Soft Shadows with Maximum Mipmaps](https://arxiv.org/pdf/2005.06671) (Preprint, Jung, Schrempp, Son 2020): ombre lunghe su terreno in O(log N); [GPU Gems 2, cap. 8](https://developer.nvidia.com/gpugems/gpugems2/part-i-geometric-complexity/chapter-8-pixel-displacement-mapping-distance-functions) (Capitolo, Donnelly 2005): mappe di distanza 3D, derivate della UV di base.
- [Backface Distance Fields](https://scitepress.org/Papers/2025/132517/132517.pdf) (Articolo, Bán, Bálint, Valasek 2025): campi di distanza rilassati; [Displacement Mapping on the GPU](https://page.mi.fu-berlin.de/block/htw-lehre/wise2012_2013/bel_und_rend/skripte/szirmay2006.pdf) (Rassegna, Szirmay-Kalos e Umenhoffer): confronto di tutti i metodi classici, silhouette quadratiche.
- [Relief Texture Mapping](https://www.inf.ufrgs.br/~oliveira/RTM.html) (Pagina dell'autore, Oliveira): elenco dei lavori, compreso RP-351 e i rilievi non a campo di altezza.

**Silhouette e gusci**

- [scheda](https://graphicsinterface.org/?p=4776) (Articolo GI 2004, Hirche e altri): solo riassunto; [Prism POM](https://core.ac.uk/download/49976609.pdf) (Articolo, Dachsbacher e Tatarchuk 2007): prismi senza tetraedri, ombre da massimi.
- [Smooth and Curved Shell Mapping](https://www.cg.tuwien.ac.at/research/publications/2007/JESCHKE-2007-ISC/JESCHKE-2007-ISC-Preprint.pdf) (Articolo EGSR 2007, Jeschke e altri): difetti dei tetraedri, gusci lisci.

**Senza tassellazione e raster recente**

- [scheda](https://history.siggraph.org/?p=214200) (Articolo SA 2021, Thonat e altri): solo riassunto; [scheda RMIP](https://history.siggraph.org/?p=214426) (Articolo SA 2023, Thonat e altri): solo riassunto.
- [scheda](https://history.siggraph.org/?p=214452) (Articolo SA 2023, Ogaki): riassunto e bibliografia; [Projective Displacement Mapping](https://arxiv.org/html/2502.02011v1) (Articolo, Hoetzlein 2025): prismi paralleli, confronto con RMIP.
- [Geometric Queries on Tessellation-Free Displaced Surfaces](https://arxiv.org/pdf/2610.21584) (Preprint, Xu, Zhou, Budge 2026): nodi con piano e residuo, confronto con Ogaki; [Six Ways to Draw Vangers](https://arxiv.org/pdf/2608.17390) (Preprint, Malyshau 2026): marcia contro mesh su 5 schede.
- [NIST](https://arxiv.org/pdf/2602.23754) (Preprint, Du e altri (anno dedotto dal codice arXiv)): contorni lisci in spazio immagine.

**Motori e strumenti**

- [funzioni D3D11](https://therealmjp.github.io/posts/d3d11-features) (Articolo, Pettineo): profondità conservativa misurata; [spatial shader, stable](https://docs.godotengine.org/en/stable/_sources/tutorials/shaders/shader_reference/spatial_shader.rst.txt) (Documentazione Godot): `DEPTH`, `LIGHT_VERTEX`, `IN_SHADOW_PASS`.
- [puntini neri con DEPTH](https://forum.godotengine.org/t/black-speckles-when-using-depth/74152), [pixel depth offset](https://forum.godotengine.org/t/pixel-depth-offset/57041) (Forum Godot): difetto della prepass, codice, `LIGHT_VERTEX`; [Displacement Mode](https://docs.unity3d.com/Packages/com.unity.render-pipelines.high-definition@8.3/manual/Displacement-Mode.html) (Documentazione Unity HDRP): parametri di un POM in produzione.
- [GTX 1660 Super](https://www.techspot.com/specs/gpu/211051-nvidia-geforce-gtx-1660-super.html) (Scheda tecnica): unità texture, frequenza, banda.

**Giochi**

- [POM con silhouette in UE5](https://80.lv/articles/how-to-create-rich-surface-details-like-crimson-desert-using-pom-silhouettes) (Intervista, 80 Level 2026): ritaglio ai bordi, passi a dithering; [analisi di Crimson Desert](https://shazoo.ru/2026/04/15/182427/razrabotciki-iutuber-sdelal-razbor-togo-kak-crimson-desert-sozdaet-realisticnye-poverxnosti-sten-i-zemli-bez-poteri-proizvoditelnosti) (Notizia, Shazoo 2026): ipotesi esterna, non dello studio.
- [Technical Art di Uncharted 4](https://www.advances.realtimerendering.com/other/2016/naughty_dog/NaughtyDog_TechArt_Final.pdf) (Slide, Naughty Dog 2016): accenni a parallax e ombre; [Large Scale Terrain Rendering](https://advances.realtimerendering.com/s2023/Etienne%28ATVI%29-Large%20Scale%20Terrain%20Rendering%20with%20notes%20%28Advances%202023%29.pdf) (Slide, Etienne (Activision) 2023): spostamento virtuale BC4.
- [Rise of the Tomb Raider](https://history.siggraph.org/wp-content/uploads/2022/10/2015-Talks-Michels_Labs-R_D-Rendering-Techniques-in-Rise-of-the-Tomb-Raider.pdf) (Talk SIGGRAPH 2015): neve con tassellazione; [Quadtree Displacement Mapping](https://gdcvault.com/play/10093/Quadtree-Displacement-Mapping-with-Height) (Scheda GDC 2009, Drobot): solo titolo e autore.

Solo trovate `[V]`: [Silhouette POM di CryEngine](https://cryengine.com/docs/static/engines/cryengine-3/categories/1114113/pages/1048726) (testo non leggibile), [Contact Refinement su godotshaders](https://godotshaders.com/shader/contact-refinement-parallax-mapping/),
[Z invertita in Godot](https://godotengine.org/article/introducing-reverse-z/), brevetti [US11908063](https://patents.google.com/patent/US11908063) e [US12494012](https://patents.google.com/patent/US12494012).

**Non verificato, da chiudere prima del codice:** sorgente di `scene_forward_clustered.glsl` della 4.7 (che cosa fa davvero la prepass con `DEPTH` e `discard`, quale direzione ha `VIEW` nella passata ombre);
testo integrale di RP-351, Hirche 2004, Thonat 2021 e Ogaki 2023; slide di Drobot; il POM integrato di `StandardMaterial3D`; la presenza di `IN_SHADOW_PASS` nella 4.7.2.
