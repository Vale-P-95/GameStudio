# Ombra e luce dentro l'erba: letteratura e variante consigliata (25/12/2026)
Etichette: [L] letto nella fonte, [R] riassunto di terzi, [N] nostro calcolo, [S] stima mai misurata.

## 1. Che cosa fa oggi il nostro codice [N, dal codice]
- `storybook_grass.gdshader`: `AO` 0.45->1 lungo il filo. `AO` in Godot scala l'ambiente; `light()` non usa `v_height` per il sole diretto. **La radice prende tanto sole quanto la punta**: il buio alla base è quasi solo colore (`root_color`).
- Le normali dei fili sono quasi verticali (UP*1.6 + out*0.7): N·L non separa ciuffi in luce e in ombra. Senza un termine nuovo la forma del ciuffo non può leggersi.
- `cast_shadow` spento, 2,16 pezze/m² vicino, larghe circa 1,2 m, su griglia sparpagliata: **tappeto quasi uniforme**. L'altezza varia solo con un rumore di 14 m e a caso per pezza.
- Densità fogliare (LAI, m² di lama per m² di suolo) ricavata da `KINDS` e dai `grass_rings` di Hollow Plains, spighe escluse:
  vicino 0,40 (dry), 0,90 (meadow), 1,14 (tall), 0,75 (barley); medio 0,2-0,7; lontano 0,4. **Cambia da anello ad anello**: se l'ombra usasse la densità vera si vedrebbe il cambio di LOD.

## 2. Formule utilizzabili
**Beer-Lambert nel fogliame** (lezione di Berkeley [L]), θ = altezza del sole:
`T = exp(-Ω·G·L/sin θ)`; L = LAI attraversato; G = 0,5 per foglie a caso; Ω < 1 fogliame a ciuffi, 1 a caso, > 1 regolare.
- Foglie verticali [formula nota, non riletta]: `G = (2/π)·cos θ`. A 20° k = G/sin θ vale 1,46 (a caso) o 1,75 (verticali): la differenza non si vede, usare G = 0,5.
- Prato uniforme alto H, punto a quota z: `τ(z) = k·LAI·(1 - z/H)`. Con lama rastremata `(1 - z/H)^1.5` [N].

**Forma generale, con altezze e densità variabili** [N]: a(x) = LAI/H = densità per metro (m⁻¹)
`τ(x,z) = G · Σ_i a(x + L_xz·s_i) · clamp(H(x + L_xz·s_i) - z - s_i·L_y, 0, δ)/δ · Δs`
- Il raggio esce dall'erba dopo `s_xz = (Hmax - z)/tan θ`: con H = 0,5 m sono 0,4 m a 50°, 1,4 m a 20°, 2,6 m a 11°, 4,8 m a 6°. È anche la **lunghezza dell'ombra del bordo del prato su un sentiero**.
- Su pendenza: al posto di tan θ usare `tan θ - dot(gradiente, dir_sole)`.

**Più strati in una texture** (Deep Opacity Maps [L]): gli strati seguono la superficie d'inizio dei capelli e ogni frammento somma opacità al suo strato e a quelli dietro; 3 strati bastano dove le fette regolari ne chiedono 256. Per l'erba la superficie è il suolo: 4 quote in RGBA.

**Quota di erba al sole vista dall'occhio, prato uniforme** [N, mezzo torbido]:
`P_sole = kv/(ks + kv) · (1 - exp(-(ks+kv)·LAI)) / (1 - exp(-kv·LAI))`, con kv = G/sin(angolo di vista).
Con il sole alle spalle le due visibilità sono correlate e P_sole -> 1 ("hot spot", noto in telerilevamento; formula di Kuusk non riletta).

**Economiche, già usate da altri**: AO lineare con l'altezza del vertice (Boulanger [L]); `selfshadow = clamp(pow(h, 1.5), 0, 1)` sul colore (GPUOpen [L]); colore × coordinata verticale (Jahrmann 2013 [L]). Sono tutte *indipendenti dal sole*: danno base scura, non ombra.

## 3. Prova numerica: che cosa si vede davvero [N]
Sezione 2D del volume, occhio a 1,7 m, LAI 1,1, altezza media 0,5 m; T = luce del sole sui punti visibili. p10-p90 lungo la vista a 20 m, sole di fronte:
| Prato | sole 11° | sole 20° | sole 50° |
|---|---|---|---|
| piatto | 0,70-0,76 | 0,81-0,86 | 0,91-0,93 |
| onda di 14 m (come oggi) | 0,70-0,77 | 0,81-0,86 | 0,91-0,93 |
| ciuffi di 1,2 m, H 0,18-0,82 | 0,24-0,50 | 0,43-0,63 | 0,71-0,83 |
| ciuffi di 3 m, H 0,18-0,82 | **0,16-0,68** | **0,41-0,80** | 0,72-0,90 |

**Conclusione che decide il progetto:** Beer-Lambert su un prato uniforme, ad altezza occhi, è quasi solo uno scurimento piatto, perché si vedono le punte. Il contrasto nasce da **dislivelli di 1-4 m di passo**: servono ciuffi alti e bassi *veri*, con lo stesso campo che muove la geometria e l'ombra.
Con il sole alle spalle il contrasto a 3 m si dimezza circa (0,56-0,73 a 11°): provare sempre nelle due direzioni. Modello 2D: indica l'ordine di grandezza, non l'immagine finale.

## 4. Che cosa fanno gli altri, e costi pubblicati
- **Ghost of Tsushima** [R: diapositive di un seminario LIRIS sul talk GDC 2021]: ombra vera dei fili giudicata troppo cara. Il terreno viene alzato all'altezza dell'erba nella mappa delle ombre, con profondità retinata; le ombre a schermo aggiungono il dettaglio. Circa 83.000 fili disegnati su 1 milione, **2,5 ms su PS4** per l'erba; costo delle ombre non pubblicato nelle fonti lette. Ciuffi di Voronoi che decidono altezza e verso; da lontano la normale diventa quella del ciuffo.
- **Horizon Zero Dawn** [R: trascrizione automatica, incerta]: vegetazione nelle cascate 0 e 1 con maglie semplificate, ombre circa 9% del fotogramma; AO precalcolata nel colore di vertice.
- **Crysis**, GPU Gems 3 cap. 16 [L]: AO nell'alfa di vertice, luce dell'erba per vertice perché il riempimento costa.
- **Boulanger** [L in parte]: ombre fra fili con maschera su cilindro e mappa di AO sul terreno; 10-16 fps su 7800 GTX. Il paragrafo con le formule d'ombra (4.2.6) non era leggibile.
- **Jahrmann 2017** [L]: 398.000 fili, 8,1 ms totali su GTX 780M a 1024×768; ombre e AO assenti. **Habel 2007** [L]: 140 fps su 7900 GT, ombra propria lasciata al futuro.
- **Deep Opacity Maps** [L]: GeForce 8800, 150.000 segmenti: 154 fps senza ombre, 114 con 3 strati, 2,3 con 128 fette classiche.
- **GodotGrass** [L]: ombre in mappa "very high performance cost", consiglia di imitarle con i colori.
Non ho trovato un gioco che pubblichi un campo di profondità ottica dell'erba verso il sole, per suolo e fili insieme: è la parte nostra (ricerca breve, non prova di novità).

## 5. Variante consigliata: "campo d'ombra del prato"
Una sola funzione `H(x,z)` decide altezza dei fili, ombra sui fili e ombra sul suolo.
1. **Maschera** `M`: `allowed()` cotto una volta a 0,5 m/punto (R8), così l'ombra finisce dove finisce l'erba (sentieri!).
2. **Ciuffi** `C`: due letture di `patch_noise_tex`, passi 3 m e 1,2 m. `H = Hbase · M · mix(0.4, 1.5, C)`. Il vertice scala il filo con lo stesso fattore.
3. **Compute** 512², 0,25 m/punto (128 m attorno alla camera, a scatti di un punto), RGBA8 = trasmittanza a 4 quote. Si rifà solo quando la camera passa di punto o il sole gira più di circa 0,3°.
4. **Lettura**: una per vertice nei fili (varying), una per punto nel suolo.
```glsl
// compute: per ogni punto della mappa. sun_xz normalizzato, tan_e = tan(altezza) - dot(grad suolo, sun_xz)
const float HMAX = 1.2; vec4 z = vec4(0.0, 0.17, 0.45, 1.0) * HMAX; // piu' fitte in basso
tan_e = max(tan_e, 0.10);                       // sotto 6 gradi non si allunga oltre
float len = HMAX / tan_e, ds = len / 12.0;      // 12 passi, massimo 12 m
float sec_e = sqrt(1.0 + tan_e * tan_e);        // metri veri per metro in pianta
vec4 tau = vec4(0.0);
for (int i = 0; i < 12; i++) {
    float s = (float(i) + 0.5) * ds;            // niente retino: la mappa e' ferma nel mondo
    vec2 q = p + sun_xz * s;
    float h = tuft_height(q);                   // M e C
    vec4 inside = clamp((h - (z + s * tan_e)) / 0.12 + 0.5, 0.0, 1.0) * step(0.03, h);
    tau += 0.5 * density * inside * ds * sec_e; // density in 1/m, uguale per tutti gli anelli
}
imageStore(meadow_shade, texel, exp(-tau));
// vertex() dell'erba, dopo il vento
float up = max(world.y - root.y, 0.0);
v_sun = mix(1.0, at_height(textureLod(meadow_shade, uv(root.xz), 0.0), up), near_w); // near_w: 1 -> 0 fra 48 e 60 m
// light(): solo il sole, dentro la rampa a tre toni
float sun = LIGHT_IS_DIRECTIONAL ? clamp(mix(1.0, v_sun / t_ref, strength), 0.0, 1.0) : 1.0;
float lit = clamp(dot(NORMAL, LIGHT) * 0.6 + 0.4, 0.0, 1.0) * ATTENUATION * sun; // e through *= sun
// suolo: stesso fattore con il canale r (quota 0)
```
- `t_ref`: T medio delle punte per quell'altezza del sole, calcolato una volta su CPU: tiene l'esposizione del prato e lascia il contrasto.
- **Il fattore entra prima delle soglie**: a sole 20° e normale verticale `lit` è circa 0,6; T < 0,57 porta al tono medio, T < 0,17 all'ombra viola piena. Così il viola viene dalla rampa, senza nuovi colori.
- Valori di partenza: density 2,5-4 m⁻¹ (LAI 1,2-2 su 0,5 m, più del vero apposta), strength 0,8.
- Oltre 60 m: `P_sole` come tono medio, oppure ombra di `C` letta una volta verso il sole (1 lettura, senza mappa).
- Con `touch_field`: dove l'erba è calpestata abbassare `H`; la scia si scava anche nell'ombra.
**Costo** [S]: circa 260.000 punti × 12 passi × 3 letture = 9 M letture, 0,2-0,4 ms nel fotogramma in cui si rifà, 0 negli altri; lettura nei vertici 0,1-0,3 ms (6-7 milioni di vertici prima degli scarti); suolo < 0,1 ms in QHD. Memoria 1 MB. **Da misurare sulla 1660 Super.**

**Ordine di prova:** (a) solo ciuffi in geometria; (b) + mappa sui fili; (c) + suolo. Se (b) non si vede rispetto ad (a) a 20° e 11°, fermarsi. Viste: sole di fronte, alle spalle, di lato; sentiero al bordo del prato.

## 6. Trappole
- **Senza ciuffi non rende** (§3). Prima la geometria, poi l'ombra; vanno accesi insieme.
- **Doppio buio**: `root_color`, `AO` 0,45, `sky_shade`, ombre di contatto. L'AO resta per l'ambiente, il fattore tocca solo il sole; con questa accesa, `contact_shadows` sull'erba va tolto o ridotto.
- **Cambio d'anello**: il campo non deve dipendere da pezza, `kind` o anello. L'altezza della pezza oggi viene dal `kind`: `H` usa un'altezza media per zona.
- **Suolo lontano**: dove i fili sono spariti (105-140 m) un suolo ancora ombreggiato farebbe un anello scuro. Sfumare con la stessa `near_w`.
- **Quota sul filo**: interpolare T, non τ, su fili di 2-3 pieghe dà gradini; se si vedono, passare τ e fare `exp` nel frammento.
- **Vento**: leggere la mappa alla radice, non alla punta mossa, o l'ombra sfarfalla.
- **Sole basso**: a 6° l'ombra supera i ciuffi e tutto diventa scuro; per questo `tan_e` ha un minimo e serve `t_ref`.
- **Punto della mappa**: 0,25 m non risolve i fili; ombre filo su filo restano alle ombre di contatto entro 10-15 m.
- **Terreno alzato alla Tsushima**: in Godot richiede una maglia "solo ombra" del terreno, che scurisce anche ciò che sta nell'erba (stivali, sassi) e costa in tutte le cascate. Seconda scelta.
- **Lampade**: non toccarle, il campo vale per una sola direzione. Di notte usare la luna o strength 0.
- `patch_noise_tex` è filtrata a gradini (avviso nel suo include): per `H` applicare la stessa curva di `patch_wash`.

## 7. Fonti e licenze
**Lette (almeno in parte, tramite estrazione automatica del testo: ricontrollare le formule prima di citarle altrove):**
- Berkeley ESPM 129, lezione 8 (2014): nature.berkeley.edu/biometlab/espm129/notes/
- Tesi di Boulanger: core.ac.uk/download/236256462.pdf (tagliata a §4.2.5)
- Yuksel e Keyser, Deep Opacity Maps, 2008: cemyuksel.com/research/deepopacity/
- Jahrmann 2013 e 2017, Habel 2007: cg.tuwien.ac.at/research/publications/
- GPU Gems 3 cap. 16: developer.nvidia.com/gpugems/GPUGems3/gpugems3_ch16.html
- GPUOpen, Procedural grass rendering (tranne la coda): gpuopen.com/learn/mesh_shaders/mesh_shaders-procedural_grass_rendering/
- GodotGrass: github.com/2Retr0/GodotGrass; Rademan, Unity-Grass: cainrademan.github.io/Unity-Grass/
- Seminario LIRIS (Tsushima): origami.projet.liris.cnrs.fr/topics/gdl/gdl_talk_49/; trascrizione Horizon: cnblogs.com/cainiao001/p/10635721.html

**Solo viste o non raggiungibili:** talk GDC Tsushima (gdcvault 1027214) e Horizon (1025530), non visti; Patry SIGGRAPH 2021, errore di lettura; formula hot spot di Kuusk, documento illeggibile.
**Licenze:** GodotGrass MIT. Rademan: "not intended for commercial use", non copiare codice. GPUOpen: licenza non vista, non copiare. Articoli: si usano le idee, non testo o codice. Lo pseudo-codice del §5 è scritto da noi.
