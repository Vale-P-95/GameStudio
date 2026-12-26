# 01 · La luce nell'aria: tecniche in tempo reale
Studio del 25/12/2026, solo ricerca. Obiettivo: nebbia che scorre, raggi e foschia **calcolati nel volume**, su GTX 1660 Super in QHD (2560×1440), circa 1 ms in tutto e meno di 60 MB.

**Come leggere le etichette**
- **[L]** letto alla fonte in questa sessione. Pagine e PDF sono passati da un estrattore di testo: i numeri sono quelli estratti, i grafici non li ho visti. Il codice di Godot e di Hillaire 2020 l'ho letto direttamente.
- **[R]** ricordato, non riletto: da confermare prima di usarlo.
- **[C]** calcolato qui, con piccoli test Python. **[S]** stima mia, non una misura.

**Conflitto da risolvere prima di scrivere codice.** D-026 ("senza SDFGI, SSR e volumetrica") e D-053 (nebbia a carte e raggi additivi) in [DECISIONS.md](../../DECISIONS.md) escludono oggi la volumetrica di base. Nel codice c'è però già un'opzione spenta per PC potenti: `god_rays` (argomento `--god-rays`) in `src/levels/atmosphere/day_night_cycle.gd`, che accende quella di Godot con portata 90 m. Serve una nuova decisione di Valerio.

## 1. Le basi comuni
Simboli: `σs` diffusione, `σt` estinzione (1/m), `ω = σs/σt` albedo, `τ` profondità ottica, `T = exp(-τ)` trasmittanza, `p` funzione di fase (1/sr), `V` visibilità del sole (0 o 1).
```
L(D) = T(D)·Lsuperficie + ∫0..D T(t)·σs(t)·[ V(t)·Esole·p(θ) + ambiente ] dt
```
**Passo che conserva l'energia** (Hillaire 2015). `S` è la luce diffusa nel passo, già moltiplicata per `σs`:
```glsl
float Tstep = exp(-sigmaT * dt);
vec3  Sint  = (S - S * Tstep) / max(sigmaT, 1e-5);   // integrale esatto nel passo
L += T * Sint;  T *= Tstep;                           // prima L, poi T
```
La stessa forma è nel [codice di Hillaire 2020](https://github.com/sebh/UnrealEngineSkyAtmosphere/blob/master/Resources/RenderSkyRayMarching.hlsl) e in [Godot 4.7](https://github.com/godotengine/godot/blob/4.7-stable/servers/rendering/renderer_rd/shaders/environment/volumetric_fog_process.glsl) [L].
Errore dei metodi ingenui con un solo passo [C]:

| τ del passo | T presa a fine passo | T presa a inizio passo | T presa a metà |
|---|---|---|---|
| 0,05 | −2% | +3% | circa 0 |
| 0,5 | −23% | +27% | −1% |
| 1 | −42% | +58% | −4% |
| 3 | −84% | +216% | −30% |

### L'idea più utile per noi [C]
Se albedo, sole e fase sono costanti lungo il raggio, e l'attenuazione del sole nell'aria è già dentro `Esole`, un tratto illuminato fra `t0` e `t1` vale **esattamente**:
```
L = ω·Esole·p(θ)·(T(t0) - T(t1))        // vale con qualsiasi densità
```
Quindi basta conoscere la **frazione illuminata** `Vm`, un numero fra 0 e 1:
```glsl
// t_i scelti a passi uguali di trasmittanza, non di distanza
Vm = media(V(t_i));
L  = omega * (1.0 - T) * (Esole * p * Vm + ambiente);
```
`T` si calcola a piena risoluzione con una formula chiusa. Solo `Vm`, senza scala di luce, si calcola in piccolo. È un campionamento per importanza noto; l'uso combinato con la nebbia ad altezza è la nostra proposta.
Test: 16 campioni, 400 schemi di ombra casuali, scarto quadratico medio di L [C]:

| Aria | A passi di trasmittanza | A passi di distanza, pesi esatti | Ingenuo |
|---|---|---|---|
| Densa (1−T fra 0,85 e 1) | 0,054–0,073 | 0,174–0,210 | 0,186–0,219 |
| Sottile (σ 12 volte minore) | 0,011–0,044 | 0,022–0,043 | 0,023–0,044 |

Con aria densa l'errore è circa 3 volte minore a parità di campioni. Con aria sottile (1−T fra 0,14 e 0,44) il vantaggio si riduce o sparisce, secondo la direzione: lì servono altri accorgimenti (rumore e accumulo).

## 2. Nebbia ad altezza in forma chiusa
**Idea.** Densità `σ(y) = σ0·exp(-b·y)`: l'integrale lungo il raggio si risolve con una formula, senza passi. Fonti: [Quilez](https://iquilezles.org/articles/fog/) [L], [Wenzel 2006](https://advances.realtimerendering.com/s2006/Chapter6-Real-time%20Atmospheric%20Effects%20in%20Games.pdf) [L].
```glsl
// A = densità all'occhio = sigma0*exp(-b*ro.y);  k = b*rd.y;  t = distanza
float E(float x){ return abs(x) < 1e-2 ? 1.0 - x*0.5 + x*x/6.0 : (1.0 - exp(-x)) / x; }
float tau = A * t * E(k * t);
float T   = exp(-tau);

// inversa: distanza a cui si raggiunge tau (per i passi a trasmittanza uguale)
float tDaTau(float tau){ float q = k*tau/A;
  return abs(q) < 1e-3 ? (tau/A)*(1.0 + 0.5*q) : -log(1.0 - q) / k; }   // esiste solo se q < 1

// ombra dell'aria sul sole, sole ad altezza angolare con seno sinH > 0
float tauSole = sigma0 * exp(-b*y) / (b * max(sinH, 0.05));
```
- **Attenzione a Quilez:** la sua densità è `a·exp(-b·y)`. Alcune versioni in rete usano `a/b` al posto di `a`: cambia il significato del cursore [R].
- **Costo pubblicato:** 18 istruzioni in shader model 2.0 (Wenzel) [L]; da noi meno di 0,1 ms a QHD [S]. **Difetti:** da sola non fa raggi né chiazze; divisione per zero con raggio orizzontale (Wenzel usa una soglia 0,01); mal condizionata in float32 (vedi §9).
- **Licenza:** nessuna dichiarata nelle due pagine. La formula è matematica: la riscriviamo noi.

## 3. Froxel (celle 3D allineate alla vista)
**Idea.** Griglia 3D dentro il cono della telecamera: si scrive la densità, si illumina ogni cella, si integra dal vicino al lontano. Ogni pixel legge una sola volta la griglia.

| Lavoro | Griglia | Costo pubblicato | Note [L] |
|---|---|---|---|
| [Wronski 2014](https://www.advances.realtimerendering.com/s2014/wronski/bwronski_volumetric_fog_siggraph2014.pdf), AC4 | 160×90×64 o ×128 | circa **1,1 ms**; densità e luce 0,43 | Piattaforma non scritta (Xbox One [R]); portata 50–128 m; ombre ridotte a 1024×256 e sfocate (ESM) |
| [Hillaire 2015](https://www.slideshare.net/DICEStudio/physically-based-and-unified-volumetric-rendering-in-frostbite), Frostbite | celle 8×8 px, 64 fette | PS4 900p: **2,95 ms**; con celle 16×16 **0,83 ms** | Sole +0,5; storia +0,4; Halton e 5% di fotogramma nuovo |
| [Stojanovic 2023](https://diglib7.eg.org/bitstream/handle/10.2312/hpg20231136/055-064.pdf) | 240×135×128 | RTX 3090 1080p: 1,10–4,58 ms (riferimento, una vista) | Griglia d'ombra condivisa: conviene solo da circa 8 viste |
| [Traverse, 10/2026](https://traverse.nl/blog/shadowing-newly-revealed-froxels/) | celle 8×8 px, 64 fette | "in media 1 ms", scheda non detta | Cura le celle appena scoperte (§7) |
| [Strand 2026](https://www.mattiasstrand.com/posts/volumetric-fog/) | 240×135×64 | nessuno | Peso storia 0,95, ridotto se la vista corre |
```glsl
// fette a potenza (Godot, spread = 2) oppure esponenziali
float z = zFine * pow((s + jitter) / N, spread);
float z = zNear * pow(zFine / zNear, (s + jitter) / N);
```
- **Difetti:** bordi grossolani, sfarfallio, scie, luce che trapela dietro i muri (celle più grandi degli oggetti), poca portata.
- **Memoria [C]:** 160×90×64 in RGBA16F = 7 MB a volume (4 volumi circa 28 MB); 320×180×64 = 28 MB l'uno, fuori budget con la storia.

**Red Dead Redemption 2 (Bauer 2019).** Le [diapositive](https://advances.realtimerendering.com/s2019/index.htm) (232 MB) non si sono aperte: ho letto solo il riassunto e gli [appunti di un partecipante](https://carlos-lopez-garces.github.io/blog/misc/2019-08-02-siggraph-2019). Celle 3D vicino, ray marching lontano, profondità min/max a scacchiera, lo stesso sistema per vista, riflessi e luce del cielo. **Nessun costo verificato.** La lezione è "vicino a celle, lontano a raggi".

**007 First Light ([Müller 2026](https://advances.realtimerendering.com/s2026/content/AlexanderMueller_Smolder_Siggraph26.pdf))** [L]: nebbia a froxel, fumi a parte con ray marching. Niente filtro temporale proprio, solo TAA; rumore blu che cambia a ogni fotogramma. Hanno **scartato** il mezzo formato con ingrandimento e condividono invece i campioni di luce fra pixel vicini. Costi non presenti nel testo.

**Cosa fa già Godot 4.7** [L, codice MIT]
- 64×64×64 di base (larghezza corretta con il formato), portata 64 m, `spread` 2, peso storia 0,9, sfocatura a 7 punti nei tre assi.
- Integrazione che conserva l'energia; fase HG; ombra addolcita con `exp(min(0, z - d)*zRange*10)`.
- La storia si scarta **solo** fuori dal cono o con valori non validi: nessun rifiuto per celle scoperte. Il manuale avvisa delle scie.
- Il jitter è uguale per tutte le celle (16 punti di Halton), non è rumore blu. [Fonte ufficiale](https://godotengine.org/article/fog-volumes-arrive-in-godot-4): "efficiente anche su schede integrate", ma nessun millisecondo.

## 4. Raggi con mappa ombre: ray marching, epipolare, min/max
**4a. Marching a bassa risoluzione.** Per ogni pixel piccolo, 8–32 letture della mappa ombre con partenza variata.
Formula: §1. [Arm 2017](https://developer.arm.com/community/arm-community-blogs/b/mobile-graphics-and-gaming-blog/posts/clustered-volumetric-fog) lavora a larghezza/4 × altezza/4 con storia `mix(storia, nuovo, 1/16)`, senza ms; codice solo per uso non commerciale [L]. Difetti: rumore, aloni ai bordi, scie.

**4b. Epipolare ([Engelhardt e Dachsbacher 2010](https://faculty.digipen.edu/~gherron/references/References/LightEffects/VolumetricLighting/espmss10.pdf))** [L]. Lungo le linee che escono dal sole sullo schermo la luce cambia piano: si campiona rado lungo la linea, si infittisce ai salti di profondità, si interpola.
- Costo, HD 4850 a 1080p, 1024 linee: 1,2 linee + 6,0 salti + 16,7 marching + 4,4 interpolazione = **28 ms**. Solo mezzo omogeneo, diffusione singola.
```glsl
vec2 dir = normalize(uvBordo - uvSole);          // una linea per punto del bordo schermo
vec2 uv  = mix(uvIngresso, uvUscita, i / (N-1)); // ingresso: tagliare se il sole è fuori
```
**4c. Min/max 1D ([Chen, Baran e altri 2011](https://groups.csail.mit.edu/graphics/mmvs/mmvs.pdf))** [L]. La mappa ombre viene raddrizzata: ogni piano che contiene occhio e sole diventa una riga. Su ogni riga un albero di minimi e massimi permette di saltare tratti tutti in luce o tutti in ombra.
```glsl
// nodo con [dMin,dMax] delle profondità d'ombra; il raggio nel tratto sta in [zMin,zMax]
if (zMax <= dMin) { illuminato: L += T(t0) - T(t1); salta; }
else if (zMin > dMax) { in ombra: salta; }
else scendi di un livello;
```
- Costo, GTX 480 a 1280×960, sola diffusione, ombre 4096: 7 (terreno), 11 (chiesa), **24 ms (alberi)**. Il bosco è il caso peggiore: è proprio il nostro. Assume mezzo omogeneo e fase isotropa.

**4d. Yusov, Intel ([aggiornamento](https://www.intel.com/content/dam/develop/external/us/en/documents/outdoor-light-scattering-update.pdf))** [L]. Unisce 4b e 4c. HD 5000 a 1280×720: marching 2,5 ms, 1,6 ms con tabella; fotogramma intero 11,3 → 10,0 ms. Tabella 4D da circa 32 MB. Servono 512–1024 linee.
- Codice riusabile: [DiligentFX](https://github.com/DiligentGraphics/DiligentFX) Apache 2.0; [versione TypeScript](https://github.com/takram-design-engineering/three-geospatial) che calcola solo la **lunghezza d'ombra**, MIT [L].
- Difetti: sole vicino al bordo o al centro, più cascate d'ombra, salti fra linee in movimento, molta complessità.

**4e. NVIDIA GDC 2016** ([note](https://developer.download.nvidia.com/gameworks/events/GDC2016/Fast%20Flexible%20Physically-Based%20Volumetric%20Light%20Scattering%20-%20Notes.pdf)) [L]: dalla mappa ombre si costruisce una mesh; facce davanti sommano, dietro sottraggono `F(t)`. Nessun ms nel testo. Usa la stessa idea delle differenze del §1.

## 5. Atmosfera e foschia lontana: Hillaire 2020
[Articolo](https://diglib7.eg.org/bitstream/handle/10.1111/cgf14050/v39i4pp013-022.pdf), [codice MIT](https://github.com/sebh/UnrealEngineSkyAtmosphere) [L]. Quattro piccole tabelle al posto di calcoli lunghi; la diffusione multipla diventa una serie geometrica.
```
f_ms = ∫4π Lf·(1/4π) dω,  Lf = ∫ σs·T dt        // frazione che si ridiffonde
F_ms = 1/(1 - f_ms)                              // deve valere f_ms < 1
Ψ_ms = L_secondoOrdine · F_ms                    // aggiunta: σs·Ψ_ms per passo
```
| Tabella | Misura / passi | ms su NVIDIA 1080 |
|---|---|---|
| Trasmittanza | 256×64 / 40 | 0,01 |
| Diffusione multipla | 32×32 / 20, 64 direzioni | 0,07 |
| Cielo | 200×100 / 30 | 0,05 |
| Prospettiva aerea | 32×32×32 / 30, fino a 32 km | 0,04 |

Totale 0,31 ms a 720p. Difetti dichiarati: deriva di tinta con diffusione molto alta; isotropia dopo il secondo rimbalzo.
**Per noi:** il cielo è già dipinto, quindi serve solo l'idea della **piccola griglia lontana 32³** con i colori dei nostri preset: costa quasi niente.

## 6. Funzioni di fase
Convenzione usata qui: `c = dot(direzioneVista, direzioneVersoIlSole)`, `c = 1` guardando il sole, `g > 0` in avanti. **[PBR Book](https://pbr-book.org/4ed/Volume_Scattering/Phase_Functions) usa il segno opposto** (`+2gc`) [L].
```glsl
const float I4PI = 0.0795774715;
float HG(float c,float g){ float d=1.0+g*g-2.0*g*c; return I4PI*(1.0-g*g)/(d*sqrt(d)); }
float Schlick(float c,float g){ float k=1.55*g-0.55*g*g*g; float d=1.0-k*c; return I4PI*(1.0-k*k)/(d*d); }
float CornetteShanks(float c,float g){ float d=1.0+g*g-2.0*g*c;
  return 1.5*I4PI*(1.0-g*g)*(1.0+c*c)/((2.0+g*g)*d*sqrt(d)); }
float Draine(float c,float g,float a){ return HG(c,g)*(1.0+a*c*c)/(1.0+a*(1.0+2.0*g*g)/3.0); }
```
HG e Draine lette alla fonte; Schlick e Cornette-Shanks [R], ma **tutte integrano a 1,0000 sulla sfera** [C]. Il `g` però non è intercambiabile: chiesto 0,8 la media vera del coseno è 0,80 (HG), 0,87 (Schlick), 0,84 (Cornette-Shanks) [C].

**[Jendersie e d'Eon 2023](https://research.nvidia.com/labs/rtr/approximate-mie/publications/approximate-mie.pdf)** [L]: nebbia vera, dato il diametro `d` delle gocce fra 5 e 50 µm.
```
p = (1-wD)·HG(c,gHG) + wD·Draine(c,gD,α)
gHG = exp(-0.0990567/(d-1.67154))        gD = exp(-2.20679/(d+3.91029) - 0.428934)
α   = exp(3.62489 - 8.29288/(d+5.52825)) wD = exp(-0.599085/(d-0.641583) - 0.665888)
```
- Coefficienti controllati per coerenza [C]: a d = 5, 10, 20, 50 l'integrale è 1,0. Costo e licenza del codice non dichiarati. Per `d` sotto 5 ci sono altre formule nel [supplemento](https://research.nvidia.com/labs/rtr/approximate-mie/publications/approximate-mie-supplemental.pdf).
- **Difetto pratico:** il picco verso il sole vale 101 a d = 5, 587 a d = 10 e 18.670 a d = 50 [C]. Va limitato o allargato, altrimenti sfarfalla e fa esplodere il glow.
- **Scelta per lo stile dipinto [S]:** due lobi HG, `mix(HG(c,0.75), HG(c,-0.2), 0.35)`, valori da tarare a occhio. Frostbite usa g 0,8 e −0,5, miscela 0,5, per le nuvole ([2016](https://www.slideshare.net/DICEStudio/physically-based-sky-atmosphere-and-cloud-rendering-in-frostbite)) [L].

**Diffusione multipla a ottave ([Wrenninge, Oz](https://fpsunflower.github.io/ckulla/data/oz_volumes.pdf))** [L]. Si sommano copie della luce sempre più deboli, meno assorbite e meno direzionali.
```glsl
for (int i=0;i<N;i++) L += sigmaS * pow(b,i) * Esole * fase(c, g*pow(c0,i)) * exp(-pow(a,i)*tauSole);
```
- Valori di partenza degli autori: N = 8, a = b = c0 = 0,5. In tempo reale bastano 2–3 [S]. Nessun costo in ms per la nebbia.
- **Energia [C]:** la luce totale lungo il sole cresce come `Σ(b/a)^i`. Con a = b = 0,5 e N = 8 vale 8 volte la diffusione singola; con a = 0,5, b = 0,25 vale 2. Serve almeno `b ≤ a` e comunque una normalizzazione.

**Multipla come sfocatura.** [CESCG 2018](https://cgg.mff.cuni.cz/~tomas/publications/pub-cescg-real-time-scattering/paper.pdf) [L]: l'immagine nella nebbia si sfoca con livelli MIP, `k = log2(W/0.86)`; GTX 660, 4,8 ms a 1080p. Sfoca però la scena: è un filtro sull'immagine, **fuori dalla nostra regola**.

## 7. Rumore, accumulo, ingrandimento, scie
**Jitter.** [STBN 2022](https://arxiv.org/pdf/2112.09629) [L]: rumore blu anche nel tempo; 64×64×16 occupa 64 kB. Avverte che animare il rumore blu 2D con il rapporto aureo ne rovina la qualità nello spazio. [FAST 2024](https://media.contentapi.ea.com/content/dam/ea/seed/presentations/seed-id3-2024-spatio-temporal-sampling-paper.pdf) [L]: rumore ottimizzato per il filtro che lo ripulirà; con 4 passi e filtro 5×5 errore 0,0078 contro 0,0150 del rumore bianco. [Codice](https://github.com/electronicarts/fastnoise) con licenza di tipo BSD [L, letta la parte iniziale]. Le texture si generano una volta e poi costano una lettura.

**Accumulo.** `storia = mix(storiaRiproiettata, nuovo, α)`. Campioni equivalenti `(2-α)/α` [C]:

| α | Campioni equivalenti | Scia al 50% / al 10% (fotogrammi) |
|---|---|---|
| 0,05 | 39 | 13,5 / 45 |
| 0,10 | 19 | 6,6 / 22 |
| 0,20 | 9 | 3,1 / 10 |

**Rifiuto delle scie**
```glsl
float nuovoDt = length(posMondo - camPrec);
bool ok = all(greaterThan(uvPrec,vec2(0))) && all(lessThan(uvPrec,vec2(1)))
       && abs(profPrec - nuovoDt) < 0.05 * nuovoDt;          // regola lineare, soglia da tarare
vec3 h = clamp(storia, media - 1.25*dev, media + 1.25*dev);  // finestra 3x3, valori [R]
float a = ok ? 0.1 : 1.0;                                    // e più campioni dove !ok
```
- Accumulare **la sola visibilità** `Vm`, non la luce: così colore del sole, fase e densità possono cambiare senza scie [S].
- Un raggio di luce non ha un'unica profondità: la riproiezione sul fondo è approssimata. Usare la distanza media pesata.
- Traverse 2026 [L]: per le sole celle scoperte, 12 campioni e sfocatura 3×3×3; rumore ridotto di circa 5,2 volte. Presume **sole fermo**; il nostro ciclo giorno e notte va controllato.

**Ingrandimento bilaterale** ([Gjoel, da INSIDE](https://gist.github.com/pixelmager/a4364ea18305ed5ca707d89ddc5f8743)) [L, licenza non indicata]:
```glsl
vec4 w = bilineare / (abs(prof4 - profPiena) + eps);   // eps relativo alla profondità
float v = dot(w, v4) / dot(w, vec4(1.0));
```
Difetto: i campioni sbagliati pesano poco ma pesano. Se nessuno dei 4 è buono si usa il più vicino in profondità. NVIDIA 2016 preferisce il bilineare semplice a mezza risoluzione, il bilaterale a un quarto [L].

## 8. Le tre architetture più promettenti
**Vincolo del motore, il più importante.** In Godot 4.7 le classi esposte a `CompositorEffect` danno colore, profondità, velocità e matrici, **non la mappa ombre del sole** [L, classi `RenderSceneBuffersRD` e `RenderSceneData`]. Tre strade: (1) mappa ombre nostra, con visuale ortografica dal sole a 1024² e soli oggetti grandi, aggiornata a turni; (2) campo di altezze del terreno e delle chiome; (3) modifica del motore. **La strada 1 aggiunge un costo di geometria che va misurato e non è nelle stime qui sotto.**

Metodo di stima [S]: GTX 1660 Super circa 5 TFLOPS contro 1,84 di PS4 [R], fattore 2,7. Da Frostbite: 2 ns a cella su PS4, circa 0,75 ns per noi; sole da solo circa 0,13 ns a lettura. L'errore può essere del doppio.

### A. "Frazione illuminata": formula chiusa più marching piccolo (consigliata)
1. A 640×360, 8–16 letture d'ombra a passi uguali di trasmittanza, con STBN: si scrive solo `Vm` e la correzione di densità `m` data dal rumore che scorre.
2. Accumulo con rifiuto.
3. A QHD: `tau = m·tauChiusa`, poi ingrandimento di `Vm` e formula del §1, con due lobi di fase e ambiente dal preset.
- **Costo [S]:** marching 0,25–0,5 · accumulo 0,05 · composizione QHD 0,2–0,3 → **0,5–0,85 ms**. Memoria **circa 5–10 MB**, più 2–4 MB per una mappa ombre 1024² nostra.
- **Pregi:** bordi degli oggetti netti (T è a piena risoluzione), errori limitati fra 0 e 1, portata lunga, stile guidato dai preset.
- **Limiti:** poche luci locali; con densità molto irregolare `m` è un'approssimazione; gli oggetti trasparenti devono calcolare `T` e leggere `Vm` da soli.

### B. Froxel di Godot vicino, formula chiusa lontano
Volumetrica nativa a 96–128×64, portata 40–64 m, shader `fog` nostro per la nebbia che scorre; oltre, la formula del §2 con raccordo.
- **Costo [S]:** 0,5–1,2 ms secondo griglia e filtro; il fattore d'incertezza è alto perché non ho trovato misure pubblicate. Memoria circa 15–35 MB.
- **Pregi:** usa già le ombre del motore, le luci locali e gli oggetti trasparenti. **È la prova più rapida: si misura subito accendendo `--god-rays`.** **Limiti:** scie e jitter non modificabili senza toccare il motore; bordi morbidi; è meno "nostra".

### C. Froxel nostri 160×90×64 con cura delle celle scoperte
Celle con visibilità e densità separate, storia sulla sola visibilità, lista delle celle scoperte (Traverse), integrazione del §1, griglia lontana 32³.
- **Costo [S]:** 0,92 M celle × 0,75 ns = 0,7 + composizione 0,2–0,3 → **0,9–1,1 ms**, al limite. Memoria 25–40 MB.
- **Pregi:** la più generale, con luci locali, trasparenti e foschie a strati. **Limiti:** la più lunga da scrivere, richiede comunque la mappa ombre.

**Scartata per ora:** epipolare con min/max. È elegante per il solo sole, ma ha il caso peggiore nel bosco e i costi pubblicati, anche riportati alla nostra scheda, restano sopra 1 ms [S].
**Ordine proposto:** misurare B in una scena vera; costruire A e confrontarla con un riferimento a 512 passi; passare a C solo se servono molte luci locali.

## 9. Trappole matematiche da controllare con test numerici
1. **`(1-exp(-x))/x` vicino a zero** [C]. In float32 l'errore è 0,02% a x = 1e-4, 4,6% a 1e-6, 40% a 1e-7. Con la serie sotto 0,01 l'errore resta sotto 1e-6. La soglia secca di Wenzel lascia un gradino di circa 0,5% a x = 0,01: test di continuità.
2. **Raggio in giù e lontano:** `exp(-k·t)` trabocca se `k·t < -88`. Limitare e controllare che `τ` cresca sempre con `t`.
3. **Inversa della distanza:** `1 - k·τ/A` deve restare maggiore di 0. Test: `tau(tDaTau(x)) = x`.
4. **`(S - S·T)/σ` in mezza precisione** [C]: a τ = 0,01 errore 1,9%, a 1e-4 il risultato è zero. Calcolare in float32 e salvare solo il risultato. `max(σ, 1e-5)` scurisce l'aria con σ più piccola: provare anche l'aria quasi vuota.
5. **Prova della fornace bianca:** ω = 1, ambiente 1, senza ombre: L + T deve fare 1 con 4, 16 e 64 passi.
6. **Indipendenza dai passi:** dividere un tratto omogeneo in due non deve cambiare L né T.
7. **Fase:** integrale sulla sfera 1 per ogni `g`; segno provato guardando il sole; `sqrt` e divisioni finite a c = 1.
8. **Ottave:** controllare la somma dell'energia e che con N = 1 si torni alla diffusione singola.
9. **Interpolare T, non τ, dà un altro valore** [C]: fra τ = 0 e 4 la media di T è 0,51, `exp(-τ medio)` è 0,14. Scegliere una regola e usarla ovunque.
10. **Unità:** z della vista non è distanza lungo il raggio; `dt` va moltiplicato per `1/cos` dell'angolo, altrimenti la nebbia cambia ruotando la telecamera.
11. **Storia con pochi bit** [C]: con mantissa a 6 bit e α = 0,05 da 0,5 a 1 ci si ferma a 0,92; con α = 0,1 a 0,97. In 16 bit arriva a 0,995. Niente formati R11G11B10 per la storia.
12. **Jitter a media 0,5** e una sola volta: doppio jitter o centro di cella sfasato spostano i raggi. Test: media di 64 fotogrammi contro riferimento a 512 passi.
13. **Fine cella o centro:** Godot scrive il valore integrato a fine fetta; leggerlo come centro sposta la nebbia di mezza fetta.
14. **Storia indipendente dal fotogramma:** usare `α = 1 - pow(1-α60, dt*60)`, altrimenti le scie cambiano con i fps.
15. **Colore:** comporre in lineare prima del tonemap, moltiplicando la scena per T una volta sola: attenzione alla nebbia di `Environment` già attiva nei nostri preset.

## 10. Cosa resta non verificato
- Diapositive di Bauer 2019, piattaforma esatta di Wronski, [Kovalovs 2020](https://history.siggraph.org/learning/volumetric-effects-of-the-last-of-us-part-two-by-kovalovs) (letto solo il riassunto).
- [Stadlbauer 2025](https://onlinelibrary.wiley.com/doi/10.1111/cgf.70051) sulla cache di radianza: solo il titolo. Elek 2013 sulla diffusione nello spazio schermo: solo il titolo.
- Tutti i costi sulla GTX 1660 Super: non ho trovato misure pubblicate, vanno presi sul PC di Valerio.
