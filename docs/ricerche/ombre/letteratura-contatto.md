# Micro-ombre e ombre di contatto: letteratura e variante per noi (25/12/2026)

Etichette: **[letto]** = testo della fonte ricevuto come estratto/riassunto dallo strumento web; **[memoria]** = lo so ma non l'ho potuto verificare oggi;
**[calcolo]** = conto o simulazione mia; **[codice]** = letto in ramo di lavoro. Nessuna prova in Godot: ms e resa sono da misurare.
## 1. In breve
1. Il nostro `contact_shadows.glsl` ha già l'idea di Bend (linee condivise verso il sole). Cambiare algoritmo non toglie lo sfarfallio.
2. Lo sfarfallio ha quattro cause distinte (§3). Le più economiche da togliere: leggere **tutti** i campioni MSAA e non far passare l'ombra nella soglia dei tre toni.
3. I fili sotto 1 px non si marciano: la loro ombra va calcolata come **densità del prato ancorata al mondo**, senza rumore. È anche la parte che si vede a colpo d'occhio.
4. Capsule: solo dove il personaggio è già in ombra. Micro-ombre da AO: quasi gratis, ma servono mappe AO vere.
## 2. Tecniche pubblicate
### Bend Studio (Days Gone, SIGGRAPH 2023)
- Sole, dalla profondità; primo gioco a usarla per il sole (PS4, 2019). Pensata per il dettaglio **lontano** e come aggiunta alle mappe d'ombra **[letto]**.
- Compute su linee che convergono nel sole, letture condivise nel gruppo. Parametri: `SurfaceThickness` 0,005 e `BilinearThreshold` 0,02 (relativi alla profondità),
  `ShadowContrast` 4, 60 letture, primi 4 campioni "duri", ultimi 8 in dissolvenza **[memoria]**. Costo in ms: **non trovato**.
- Limiti: artefatti ai bordi schermo, errori parziali perché conosce solo la profondità **[letto, fonte terza]**.
- Differenze con noi **[codice]**: noi spessore in metri (0,06), portata in metri, `covers` per i fili, un byte, 1 solo campione MSAA, nessuno storico.
### Bitmask di visibilità (Therrien e altri, 2023)
- `s_b = s_f - v̂·t` (retro a spessore costante t); settori `a = floor(θmin_norm·32)`, `n = ceil((θmax-θmin)_norm·32)`; `mask |= (0xFFFFFFFF >> (32-n)) << a` (n > 0);
  visibilità `1 - bitCount(mask)/32` **[letto]**. (La formula del conteggio nell'estratto dell'articolo differisce dal codice dell'autore; qui seguo il codice.)
- Costo AO 1080p, RTX 2080: 0,51 ms (8 campioni) - 1,13 ms (16), +0,01-0,02 ms su GTAO; pulizia 0,3 ms **[letto]**. Le fonti lette lo usano per ambiente e rimbalzo, non per il sole.
- Per il sole l'idea si adatta così (**nostra estensione**): i 32 settori coprono il disco solare allargato (es. 4°), ogni occlusore ne spegne un tratto; dà penombra.
  Con linee 2D si perde la larghezza fuori dal piano. Utile per sassi e rami; per fili più stretti di un pixel non risolve nulla.
### Micro-ombre da AO
- Call of Duty WWII **[letto]**: AO come cono attorno alla normale, `cosθ = sqrt(1-V)`; `vis = clamp(N·L / max(cosθ,0.001), 0, 1)²`.
- Naughty Dog (Uncharted 4) **[letto]**: l'AO dà un mezzo angolo di cono, luce se il sole è dentro, bordo morbido; visibile soprattutto al terminatore; usata per il sole sul muschio.
  Formula diffusa: `ap = 2·V²; vis = saturate(abs(N·L) + ap - 1)` **[memoria]**. Nessun costo pubblicato; sono 3-4 istruzioni **[calcolo]**.
- Per noi meglio la seconda: con V ≥ 0,71 vale 1 ovunque. Quella di CoD con V=1 scatta a 0 oltre il terminatore, e i nostri tre toni avvolti (`N·L*0.72+0.28`) avrebbero un taglio netto.
### Capsule
- Unreal: 10 capsule, 1080p, Radeon 7870: **0,29 ms** il primo personaggio, **0,05 ms** ciascuno degli altri; mezza risoluzione, ingrandimento con profondità, scarto a riquadri **[letto]**.
  Limiti: auto-ombra sbagliata, linea dura quando sono molto morbide **[letto]**.
- The Last of Us: ellissoidi allungati e tabella dei coni, lungo la direzione dominante della luce ambiente **[solo visto, citato da altri]**.
- Sfera morbida (Quilez) **[letto]**: `ombra = smoothstep(0,1, k·d/t)`, d = distanza minima raggio-sfera, t = distanza lungo il raggio.
- Capsula **[calcolo]**: punto P del segmento più vicino al raggio, `θs = asin(min(r/|P-x|, 1))`, `φ = acos(dot(L, norm(P-x)))`,
  `occ = (1 - smoothstep(|θs-θl|, θs+θl, φ)) · min(1, (1-cosθs)/(1-cosθl))`; tra capsule `T = Π(1-occ)`.
### Vegetazione
- Ghost of Tsushima **[letto da un riassunto del talk]**: ombre vere dei fili troppo care; **sagome che approssimano l'altezza dell'erba** nelle ombre, più ombre nello spazio schermo per il dettaglio. È la divisione consigliata qui.
- Three.js (`SSSNode`) **[letto]**: lunghezza sotto 1 m, partenza sfalsata per fotogramma + TRAA, e avvisa di scie e instabilità. Unity HDRP **[letto]**: spessore alto chiude i buchi ma allarga le ombre.
- Filament, discussione 7691 **[letto]**: sfarfallio su superfici inclinate e luce radente, peggiore con più campioni; l'utente propone margini su pendenza/normale.
## 3. Perché sfarfallano i nostri fili (misura esistente: da 2,8 a 7,4 a 720p)
**A. Un solo campione** **[codice]**. Con MSAA si legge il campione 0. Un filo largo 16 mm alla base (9 mm in punta) è 1 px a circa 20 m in QHD con campo di 60°, 10 m in punta **[calcolo]**; noi marciamo fino a 45 m.
Simulazione 1D (32 passi, 24 spostamenti sotto il pixel, circa 3 fili a linea), deviazione dell'ombra fra fotogrammi **[calcolo, `/tmp/toy_contact.py`]**:

| larghezza filo | massimo, 1 camp. (oggi) | prodotto, 1 camp. | prodotto, 2 camp. | 4 camp. | copertura esatta |
|---|---|---|---|---|---|
| 0,28 px | 0,364 | 0,362 | 0,177 | 0,059 | 0,008 |
| 0,60 px | 0,220 | 0,217 | 0,078 | 0,052 | 0,017 |
| 1,0 px e oltre | sotto 0,006 | sotto 0,013 | sotto 0,036 | sotto 0,028 | sotto 0,022 |

  Quindi cambiare `max` in prodotto **da solo non serve**; servono più campioni, oppure non marciare i fili fini. Il modello ignora `covers`, vento, linee oblique e lati del ricevente.
**B. Soglia dei tre toni** **[codice + calcolo]**. L'ombra entra in `lit` e passa nei `smoothstep`: nell'erba la pendenza arriva a 2,4 invece dello 0,78 di una miscela lineare. Il rumore cresce fino a 3 volte.
**C. Un valore per pixel, due superfici**. L'ombra è calcolata per il campione 0, ma il colore è calcolato per filo **e** per suolo nello stesso pixel; in più `contact_shade()` media 4 pixel anche attraverso i bordi.
**D. Linee ancorate al sole sullo schermo**: camminando, la griglia di ricampionamento scorre sui fili (da qui il tratteggio). Vento e movimento vero dell'ombra restano in ogni caso.
## 4. Variante consigliata: "ombre divise per scala"
| Scala | Tecnica | Stabilità |
|---|---|---|
| prato, fili sotto circa 1,5 px | estinzione da mappa di densità in pianta | nessun rumore: ancorata al mondo |
| fili vicini, sassi, stecche, stivali | marcia attuale, corretta A+B+C | campioni MSAA + storico facoltativo |
| rilievo sotto il centimetro | micro-ombre da AO nella `light()` | quella delle mip |
| personaggi già in ombra | capsule sul tono d'ombra | analitica |
### 4a. Correzioni alla marcia (prima, poche righe)
```glsl
// .glsl, variante MANY_POINTS: tutti i campioni; il più vicino e quanta parte del pixel copre
void pixel(ivec2 q, out float near, out float cover) {
  near = 0.; float d[4];
  for (int s=0; s<samples; s++) { d[s] = texelFetch(depth_now,q,s).r - p.depth_far; near = max(near,d[s]); }
  cover = 0.; for (int s=0; s<samples; s++) cover += step(near*(1.-TORN), d[s]) / float(samples);
}
// il ricevente: due strati, il più vicino e il più lontano; ognuno marcia dal proprio 1/z, stesse letture condivise
T_near *= 1. - hit_near;  T_far *= 1. - hit_far;       // con cover vero il prodotto ha senso; uscita se entrambi < 0.02
// i fili fini lasciano il posto alla densità: larghezza in px, NON distanza fissa
float w = FINE / (metri_occlusore * p.pixel_angle);    // solo dove la lettura è "torn"
hit *= smoothstep(0.7, 1.5, w);
imageStore(out_rg,   q, vec4(T_near, T_far, 0, 0));    // RG8
imageStore(out_split,q, vec4(z_medio));                // R32F, scala di FRAGCOORD.z
```
```glsl
// contact_shade.gdshaderinc: sceglie lo strato, niente media fra superfici diverse
float s = FRAGCOORD.z > split ? near : far;            // Z rovesciata; texelFetch, non filtro lineare
// light(): miscela dei toni invece di spingere l'ombra nella soglia (media corretta, pendenza 0.78)
vec3 tone = mix(shadow_tint, tone3(lit_con_ATTENUATION), s);   // al posto di tone3(lit * s)
```
- `s` non si applica alle lampade; nell'erba anche il termine `through` va moltiplicato per `s`. Costo **[calcolo]**: con MSAA 2x (preimpostato nel gioco) letture da 3,8 a 7,6 per pixel, confronti raddoppiati, un'immagine R32F in più (14 MB in QHD). Se pesa: `steps` 24.
### 4b. Storico (solo se 4a non basta)
Riproiezione dalla sola camera: `T = mix(storia, T, 0.25)`, storia scartata se `|z - z_vecchio| > 2%` e stretta fra minimo e massimo dei 3×3 vicini.
Sfalsare la marcia fra fotogrammi **solo** con lo storico acceso. Rischi: scia dietro Wren e fili al vento; il gioco di norma non ha TAA che la nasconda.
### 4c. Ombra del prato da densità (la parte visibile a colpo d'occhio)
Legge di Beer: raggio verso il sole L da altezza h dentro erba alta H: `T = exp(-G · a · (H-h) / L.y)`, G ≈ 0,5, a = m² di foglia per m³ (fili/m² × area di un filo / H).
```glsl
// grass_shade.gdshaderinc, nel fragment del suolo (h=0) e dell'erba (h = v_height * H)
float grass_sun(vec2 xz, float h, vec3 L) {            // grass_map: R = densità a, G = altezza H; mip; mondo -> UV
  vec2 slope = L.xz / max(L.y, 0.12); float tau = 0., H = 1.2;           // H massima della terra, m
  for (int i=0; i<3; i++) { float y = mix(h, H, (float(i)+.5)/3.);       // 3 letture, nessun rumore casuale
    vec2 m = texture(grass_map, uv(xz + slope*(y-h))).rg;
    tau += m.r * smoothstep(m.g, m.g*0.7, y) * (H-h)/3.; }
  return exp(-0.5 * tau / max(L.y, 0.12)); }
// uso: s_totale = min(contatto, mix(1., grass_sun, peso))
```
- Mappa ~512², 80-160 m attorno alla camera, RG8, riempita da `GrassRing` quando posa una cella (stessi semi), bordi agganciati al texel; mip per il lontano. Il filtro della texture sostituisce l'antialiasing.
- Effetto atteso: macchie d'ombra viola-blu che escono dai ciuffi e si allungano col sole basso, colletto scuro al piede, punte in luce. Costo previsto 3 letture filtrate per pixel **da misurare**. Da evitare il doppio buio: l'erba ha già `AO = mix(0.45, 1, v_height)`; `sky_shade` scurisce i piedi. Regolare la luminosità media del prato contro la tavola.
### 4d. Capsule nel tono d'ombra
6-10 capsule per personaggio vicino (massimo circa 4), dagli ossi già usati dall'animazione. Direzione = sole di giorno in ombra, altrimenti zenit; θl 25-35°. Si scrive in un canale a mezza risoluzione, con scarto a riquadri.
Nella `light()`: `shadow_tint * capsule`, **senza toccare** il tono in luce: lì l'ombra vera esiste già. `sky_shade` resta com'è.
### 4e. Micro-ombre
`float V = ao; float m = clamp(abs(dot(NORMAL,LIGHT)) + 2.*V*V - 1., 0., 1.);` moltiplica `s`, solo per il sole. Primo candidato `kit_surface` (ha già ORM); le creature hanno `occlusion` a 0 finché l'ORM non ha AO vera.
Suolo: V ricavata dall'altezza va concordata con la sessione del rilievo. Con le mip V tende alla media: sfumare a 1 oltre 15-20 m.
### File da toccare
`src/rendering/contact_shadows.glsl` e `.gd` (4a, 4b, immagine in più) · `assets/art/shaders/contact_shade.gdshaderinc` · `storybook_grass`, `storybook_ramp.gdshaderinc`, `storybook_stone`, `creature_paint.gdshaderinc`,
`src/levels/terrain_quality.gd` (`light()`) · nuovi `grass_shade.gdshaderinc` e `src/rendering/grass_shade_map.gd`, con lettura da `src/levels/dressing/grass_ring.gd` · `project.godot` (globali) · prova `tools/godot/contact_shadows_shots.gd`.
### Ordine e criteri
1) miscela dei toni + tutti i campioni, film a 720p e QHD con vento **fermo** (isola A, C, D) e poi acceso; obiettivo sotto +1 sul valore senza ombre (2,8). 2) mappa di densità, sole basso, confronto con le tavole. 3) capsule. 4) micro-ombre. 5) storico solo se serve.
Bocciare se in vista d'insieme la differenza non si legge a occhio, o se il totale supera circa 1,5 ms in QHD sulla 1660 Super (tetto proposto da me, non una decisione).
## 5. Trappole
- Spessore: troppo alto = fili larghi come assi; troppo basso = buchi. Con sole nel quadro il raggio salta in profondità: tenere `thick` proporzionale alla pendenza (già fatto).
- Nella marcia la profondità media dei campioni è sbagliata (punto sospeso tra filo e suolo): mai usare quella risolta. Con MSAA spento A non migliora: lì contano solo 4c e la dissolvenza per larghezza.
- Più passi non stabilizzano; aggiungono occlusori sottili. Bordi schermo: dissolvere, o l'ombra scatta girando la camera.
- Acqua e vetro non devono leggere la mappa. Le vegetazioni con `far_fade` a puntini danno profondità bucata: ombra a puntini.
## 6. Fonti e licenze
**Lette come estratto o riassunto:** [Bend, articolo](https://bendstudio.com/blog/inside-bend-screen-space-shadows) · [Winter Crown Works](https://winter-crown-works.com/en/tech/003) · [Bitmask, articolo](https://ar5iv.labs.arxiv.org/html/2301.11376) e [codice](https://cdrinmatane.github.io/posts/ssaovb-code/) · [CoD WWII, note](https://realtimerendering.com/advances/s2018/MaterialAdvancesInWWII-course_notes.pdf) · [Uncharted 4](https://www.advances.realtimerendering.com/other/2016/naughty_dog/NaughtyDog_TechArt_Final.pdf) · [Unreal, capsule](https://dev.epicgames.com/documentation/en-us/unreal-engine/capsule-shadows-overview-in-unreal-engine) · [Unity HDRP](https://docs.unity3d.com/Packages/com.unity.render-pipelines.high-definition@17.3/manual/reference-contact-shadows-override.html) · [Quilez, sfera](https://iquilezles.org/articles/sphereshadow) · [three.js SSSNode](https://app.unpkg.com/super-three@0.185.0/files/examples/jsm/tsl/display/SSSNode.js) · [Filament 7691](https://www.github.com/google/filament/discussions/7691) · [riassunto Ghost of Tsushima](https://gist.ly/youtube-summarizer/procedural-grass-systems-in-ghost-of-tsushima-achieving-art-direction)
**Solo viste, non lette:** codice e slide di Bend ([pagina](https://www.bendstudio.com/siggraph); host bloccato dalla rete della sessione), [The Last of Us 2013](https://history.siggraph.org/learning/lighting-technology-of-the-last-of-us-by-iwanicki) (solo il sommario), Ghost of Tsushima 2021 (PDF non raggiunto), [CapsuleOcclusion](https://github.com/unitycoder/CapsuleOcclusion) (solo la presentazione).
**Licenze:** Bend: Apache 2.0 secondo la mia memoria, **da verificare nello zip prima di copiare una riga**. Codice bitmask, Quilez, Unity-Capsule-Shadows: licenza non dichiarata nelle pagine lette, quindi non copiare. three.js: MIT **[memoria]**. Unreal e Unity: non copiare. Lo pseudo-codice qui è scritto da zero dalle formule.
