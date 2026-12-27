# Il moto dell'aria: nebbia che scorre, ristagna, si apre e svanisce

Studio del 25/12/2026. Nessun codice di gioco modificato.

**Come leggere le etichette.** `[F]` = ricavato dalla fonte collegata: ho letto la pagina o il PDF attraverso uno strumento che ne riassume il testo, quindi le formule vanno ricontrollate sull'originale prima di citarle. `[M]` = ricordato, da verificare. `[P]` = proposta nostra. `[N]` = provato qui con un piccolo programma numerico (numpy, su CPU, non nel repo). I costi sulla GTX 1660 Super sono **stime**: nessuno è stato misurato.

## 1. In breve

- La nebbia di valle è uno **strato sottile di aria fredda**: pesa un po' più dell'aria attorno, scende i pendii, riempie le conche, gira attorno alle case. Il servizio meteo tedesco lo calcola così, con un solo strato 2D (KLAM_21).
- Consiglio lo stesso modello in piccolo: due mappe 256×256 che seguono la camera (512 m e 2 km), 15 passi al secondo sulla vicina e circa 4 sulla lontana.
- Non serve la "proiezione" dei fluidi classici: è la gravità a spingere l'aria attorno agli ostacoli. Risparmiamo 40-80 iterazioni per passo.
- Il modello provato qui conserva la massa, lascia piatta la nebbia ferma, non attraversa un muro sottile e scorre con la camera senza salti (§8).
- Precedente vicino: in Saros (2026) una simulazione di fluido che segue il giocatore muove la densità della nebbia `[F]` ([PlayStation Blog](https://blog.playstation.com/2026/06/17/the-vfx-tech-behind-saros-from-ngp-to-graphite/)).

## 2. Cosa abbiamo già e come si riusa

| Pezzo | Cosa dà | Uso nell'aria |
|---|---|---|
| `wind_field` (globale) | xy direzione fissa per terra, z forza (1 = brezza), w raffica | unico vento. Serve una sola conversione in m/s: `W = xy · z · W1`, con `W1` ≈ 2,5 m/s da tarare `[P]` |
| `storybook_cloud_shadows` | copertura da rumore, deriva 6 m/s, multiplica lo schermo | la formula della copertura va in un file condiviso (§5.4) |
| `weather_common.gdshaderinc` (prototipo) | `sun_blocked(world)`: segue già il sole fino alla base delle nubi | è la forma giusta della funzione unica; quella in gioco oggi usa solo xz, senza l'inclinazione del sole |
| `weather_sim.glsl` (prototipo) | avvezione semi-lagrangiana, mappa toroidale di 4 km | umidità e pioggia come sorgenti; la sua avvezione **non** conserva la massa |
| `TouchField` | finestra 256² su 40 m, corpi, raffiche, indirizzamento toroidale | stesso schema di finestra; stessa lista di corpi e raffiche per aprire la nebbia |
| `DayNightCycle` | giornata di 24 minuti reali | 1 ora di gioco = 1 minuto reale: scala i tempi di nascita e fine della nebbia |

Vincoli: D-026 esclude la "volumetrica" e D-053 le nuvole volumetriche (prevede nebbia a carte). Il moto è solo una mappa 2D, ma per usarlo in una resa con volume va proposta una modifica a Valerio.

## 3. Le tecniche, una per una

Simboli: `dx` lato cella, `dt` passo, `b` quota del suolo, `h` spessore dello strato, `η = b + h` superficie, `u,v` velocità sulle facce, `W` vento, `g'` gravità ridotta.

### 3.1 Strato sottile di aria fredda (acque basse, gas pesante, KLAM_21)
**Idea.** Si tiene un solo spessore per cella. L'aria fredda si comporta come acqua leggerissima: stesse equazioni, gravità 100 volte più debole.
```
g' = g (ρ−ρa)/ρa ≈ g ΔT/T        ΔT = 3 K → 0,10 m/s²
∂h/∂t + ∇·(h u) = sorgenti
∂u/∂t + u·∇u = −g' ∇(b+h) − Cd|u|u/h + Ci|W−u|(W−u)/h
```
- KLAM_21 `[F]`: griglia sfalsata (Arakawa C), trasporto "a monte" (donor cell), differenze centrate, un termine per il vento regionale, afflusso zero ai bordi, celle da 10 a 500 m; perdita di calore 30 W/m² per i prati, 16,8 per il bosco, 0 per l'acqua; ΔT di riferimento 3 K; drenaggio osservato 0,4-1,0 m/s ([Sievers e Kossmann 2016](https://www.metsoc.org.nz/resources/Documents/weather_and_climate/2-24_sievers-and-kossmann_2016.pdf)). Difetti dichiarati: niente vento che cambia con la quota, niente onde interne, aria sopra neutra.
- TWODEE-2 `[F, solo sommario]`: spessore, due velocità e densità medie per gas pesanti su terreno complesso ([Folch e altri](https://www.earth-prints.org/handle/2122/4539)). L'equazione sopra è la forma comune `[M]`.
- Correnti dense, IMEX_SfloW2D v2 `[F]`: aria inglobata `E = ε|u|`, `ε = 0,075/√(1+718·Ri^2,4)`, `Ri = g'h/|u|²`; attrito implicito; nessuna condizione sul fronte ([GMD 2023](https://nora.nerc.ac.uk/id/eprint/536723/1/gmd-16-6309-2023.pdf)).
- Drenaggio catabatico `[F]`: misure con Cd totale 0,01 e getti di 4-5 m/s a 8-15 m dal suolo su pendio di 1,6° ([Haiden e Whiteman 2005](https://home.chpc.utah.edu/~whiteman/homepage/articles/Haiden2005J%20Appl%20Meteorol.pdf)). Velocità di regime `u = √(g' s h / Cd)`, con `s` pendenza `[M]`, confermata dal nostro schema `[N]`.

**Stabilità.** Schema centrale: `dt ≤ dx / (4 max(|u|+√(g'h)))` `[F]`. Con h = 10 m l'onda va a 1 m/s, quindi il limite viene dal vento.

### 3.2 Come si discretizza: tre strade
**a) Tubi virtuali** (Mei 2007) `[F]` ([PDF](https://core.ac.uk/download/52631892.pdf)). Ogni cella ha quattro flussi uscenti:
```
f_i = max(0, f_i + dt·A·g·Δη_i/l)      K = min(1, h·dx²/(Σf·dt))      f_i *= K
h  += dt (Σ entranti − Σ uscenti)/dx²
```
Conserva la massa e non va mai sotto zero. Difetti: niente inerzia trasportata, velocità d'onda che non dipende da h `[M]`. Costo pubblicato: 1,29 ms a 256² su 8800 GTX (con l'erosione). Sea of Thieves la usa per l'acqua sul ponte `[F]` ([talk 2018](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf)). Versione moderna a più strati: 0,17-0,23 ms a 256² su RTX 3070 `[F]` ([VMV 2024](https://diglib.eg.org/bitstream/handle/10.2312/vmv20241211/vmv20241211.pdf)).

**b) Griglia sfalsata con h a monte** (Chentanez e Müller 2010) `[F]` ([PDF](https://matthias-research.github.io/pages/publications/hfFluid.pdf)). Velocità limitata a `0,5 dx/dt`, h ≥ 0, spessore ridotto con `h_max = 2dx/(g dt)`, faccia chiusa se il livello è sotto il suolo asciutto vicino. Costo: 0,75 ms a 128² su GTX 480. Il taglio `h ≥ 0` da solo può creare massa `[M]`: usiamo il limitatore K di (a). **È la base che consiglio.**

**c) Volumi finiti di Kurganov-Petrova** `[F]` ([articolo](https://www.math.umd.edu/~tadmor/centpack/publications/files/KT%20positive%20SW%20CMS2007-centpack.pdf)). Bilanciato e positivo, buono per le onde d'urto, che la nebbia non ha. Costo: 387 passi/s a 512² su GTX 285 ([Brodtkorb](https://andreas.folk.ntnu.no/papers/sw10.pdf)). Lì la precisione singola dà errori di massa in casi piatti e bagnati.

**Suolo a gradini.** Ricostruzione idrostatica: spessore visto dalla faccia `h* = max(0, η − max(b_L,b_R))` `[F]`. Difetto noto: se il gradino supera h, la corrente sul pendio risulta troppo lenta ([Delestre 2012](https://ar5iv.labs.arxiv.org/html/1206.4986)). Nella nostra variante la spinta usa il dislivello intero e il difetto non compare nelle prove `[N]`.

### 3.3 Fluidi stabili 2D con proiezione e ostacoli
**Idea.** L'aria non si comprime: si sposta il campo, poi si toglie la parte che si accumula. Nascono vortici dietro gli ostacoli.
```
avvezione:   u*(x) = u(x − u dt)
divergenza:  D = (u_R − u_L + v_T − v_B)/dx           (facce solide: u = u_solido)
Jacobi:      p = (Σ_fluidi p_n − dx² D)/n_fluidi       (vicino solido: p_n = p)
correzione:  u −= (p_R − p_L)/dx sulle facce fluide
```
**Stabilità:** incondizionata per l'avvezione `[M]`. **Costo** `[F]`: 40-80 iterazioni di Jacobi, sotto 20 l'errore si vede; 128² a oltre 80 passi/s su GeForce FX 5950 ([GPU Gems 38](https://developer.nvidia.com/gpugems/GPUGems/gpugems_ch38.html)). Ostacoli mobili e scivolamento: [GPU Gems 3, cap. 30](https://developer.nvidia.com/gpugems/GPUGems3/gpugems3_ch30.html). **Difetti:** perde vortici e massa; in 2D l'aria non può passare sopra un muro. Non adatto come motore della nebbia di valle.

### 3.4 Vorticità
**Idea.** Restituire i mulinelli che la griglia grossa mangia. `ω = ∂v/∂x − ∂u/∂y`, `N = ∇|ω|/(|∇|ω||+ε)`, `u += dt·ε_v·dx·(N_y ω, −N_x ω)` `[M]`. **Stabilità:** è una forza esplicita, tenere `ε_v` basso e la velocità limitata. **Difetto:** rompe la quiete se non è spenta dove |u| è piccola. **Scelta:** no; i ricci li disegna il rumore (3.6), a costo minore.

### 3.5 Avvezione: MacCormack, BFECC, conservativa
- **MacCormack** `[F]`: `φ̂ = A(φ)`, `φ' = A⁻¹(φ̂)`, `φ_nuovo = φ̂ + (φ − φ')/2`, poi limite fra minimo e massimo dei vicini. Due avvezioni; BFECC ne vuole tre, circa 50% in più. Secondo ordine, stabile ([Selle](https://www.academia.edu/13497521/An_Unconditionally_Stable_MacCormack_Method)). **Non conserva la massa** `[M]`: va bene per colore e dettaglio, non per h.
- **Semi-lagrangiana conservativa** (Lentine; Chentanez e Müller 2012) `[F]`: normalizza i pesi e redistribuisce il mancante; tre passaggi "scatter" con atomiche ([PDF](https://matthias-research.github.io/pages/publications/masscon_sca.pdf)). Utile solo per passi molto lunghi. Per noi no.
- **Flusso a monte** `[M]`: `φ_i += (dt/dx)(F_L − F_R)`, `F = u·φ_monte`. Conserva la massa all'arrotondamento; stabile se `dt·Σ uscite/dx ≤ 1`. Difetto: sfuma i bordi. Per la nebbia è un pregio, il dettaglio arriva dal rumore. **Scelto.**

### 3.6 Curl noise e confine degli ostacoli
**Idea.** Un campo turbolento finto ma senza accumuli: rotore di un rumore.
```
u = ∂ψ/∂y, v = −∂ψ/∂x       ψ = A(x)·N(x/L,t)·ramp(d(x)/d0)
ramp(r) = 15/8 r − 5/4 r³ + 3/8 r⁵   per |r|<1, altrimenti ±1
```
`[F]` [Bridson 2007](https://www.dneg.com/wp-content/uploads/2022/11/2007.pdf): l'ampiezza moltiplica ψ, mai la velocità. Vortici di diametro circa L, velocità circa A/L. **Stabilità:** nessun passo, sempre stabile. **Difetti** `[F]`: spigoli a metà strada fra due ostacoli e scorrimento falso lungo i muri ([Ding e Batty 2023](https://cs.uwaterloo.ca/~c2batty/papers/Ding2023/Differentiable_Curl_Noise.pdf), che però è troppo caro: secondi per fotogramma). Inoltre ψ = 0 su ogni ostacolo è sbagliato con vento uniforme: ogni ostacolo vuole la **propria** costante `[M]`. **Uso:** solo dettaglio, non trasporto.

### 3.7 Flow map a due fasi
**Idea.** Trascina il rumore con la velocità simulata; prima che si stiri troppo riparte, nascosto da una seconda copia sfasata di mezzo periodo.
```
f_k = fract(t/T + k/2 + n(x)),  k = 0,1      w_k = 1 − |1 − 2 f_k|     (w_0 + w_1 = 1)
N = Σ w_k · noise(x − u·T·(f_k − ½) + salto_k)
contrasto: N' = ½ + (N − ½)/√(w_0² + w_1²)                              [P]
```
`[F]` [Catlike Coding](https://catlikecoding.com/unity/tutorials/flow/texture-distortion/) (sfasamento n(x), "salto" 0,2-0,25) e [Vlachos, Portal 2](https://www.advances.realtimerendering.com/s2010/Vlachos-Waterflow(SIGGRAPH%202010%20Advanced%20RealTime%20Rendering%20Course).pdf): 2 letture e 21 istruzioni in più. **Limite:** `|∇u|·T` ≲ 1 `[P]`, altrimenti strisce: con T = 6-8 s va bene. **Difetto:** pulsazione, ridotta da n(x); u deve cambiare piano (mediarla su circa 1 s).

### 3.8 Finestra scorrevole toroidale
**Idea.** I dati non si spostano: cambia quale luogo rappresenta ogni texel. Si riempiono solo le strisce nuove, a forma di "L" o "+" `[F]` ([Hoppe, geometry clipmaps](https://hhoppe.com/gpugcm.pdf)). `TouchField` lo fa già.
```
C = round(camera/dx)          luogo del texel i:  I = i + N·round((C − i)/N)
nuovo se |I − C_prima| ≥ N/2  →  riempi dal livello grosso
```
**Stabilità:** nessuna condizione in più; la camera deve muoversi meno di N/2 celle fra due passi, altrimenti si ripartisce. **Difetti:** se il bordo parte da zero la nebbia "nasce" ai lati. Rimedio: riempirlo dalla mappa grossa e avvicinare le 8 celle esterne a essa. Occorre che dietro la giunzione toroidale nessun flusso passi (facce chiuse o valore del livello grosso).

### 3.9 Nascita e fine della nebbia
Dati `[F]`: il raffreddamento in cima condensa 40-70 g/m² all'ora e rinnova l'acqua in 0,5-2 ore; il sole ne evapora 10-15, il suolo caldo fino a 30 ([Wærsted 2017](https://acp.copernicus.org/articles/17/10811/2017/acp-17-10811-2017.pdf)). Cima di solito sotto 200 m; acqua 0,2-0,4 g/m³; fine tipica in 15-30 minuti, dal basso; profilo che cresce fino al 60-80% dello spessore nella fase matura e invertito nella nebbia sottile ([Nurowska 2025](https://acp.copernicus.org/articles/25/13493/2025/acp-25-13493-2025.pdf)).
```
q = acqua per m² (g/m²)          q_eq(h) = ½ α Γ h² + c0 h       (forma da Nurowska)
∂q/∂t|sorg = N_notte (q_eq − q)⁺/τ_c − E_sole·S(x)·luce − q/τ_s      (mai sotto zero)
```
La perdita è **costante per m²**: svaniscono prima i bordi sottili e le parti al sole, resta un'isola nel fondo. Con la giornata di 24 minuti: `τ_c` ≈ 30-120 s reali, scomparsa in 15-30 s se fedele; consiglio 60-90 s per godersela `[P]`. Accelerare solo sorgenti e perdite, mai il moto.

### 3.10 Passaggio dei corpi
- Nella griglia da 2 m entrano solo carri, creature grandi, colpi d'ala: velocità imposta `u ← mix(u, V_corpo, 1−e^(−k·dentro·dt))`, sempre stabile.
- Per Wren serve una mappa fine: 128² su 64 m (0,5 m), 30 Hz. `s` = quota di nebbia tolta (0-1), `w` = velocità della scia:
```
s ← s(x − (u+w)dt);  s ← max(s, impronta);  s ← s·e^(−dt/τ);  w ← w·e^(−dt/0,8 s)
τ = r/√(g'h)     (raggio 1 m, h = 2,5 m → 2 s; allungare a 4-6 s per lettura)   [P]
q_visto = q·(1 − s·smoothstep(1,2, 0,6, (y−b)/altezza_corpo))
```
Qui la massa non è conservata: è un velo sopra la simulazione, non dentro. God of War `[F, analisi di terzi]`: volume 32×32×16 a celle di 1 m, primo compute del fotogramma ([Mamoniem](https://mamoniem.com/behind-the-pretty-frames-god-of-war/)).

### 3.11 Profilo verticale
**Idea.** La mappa dà q e h; il volume si ricava con una formula, senza simulare in 3D. Con `s = clamp((y−b)/h, 0, 1)` `[P]`:
```
β(y) = κ (q/h)·2(1 − 3s² + 2s³)               integrale verticale = κ q esatto
sopra(s) = 1 − 2(s − s³ + s⁴/2)               quota di colonna sopra s: 1 a terra, 0 in cima
κ = 3/(2 ρ_acqua r) ≈ 0,17 m²/g con r = 9 µm;  0,3 g/m³ → β ≈ 0,05/m, visibilità circa 78 m    [M]
```
La foschia di fondo resta un esponenziale con integrale chiuso `[F]` ([Analytic media](https://zero-radiance.github.io/post/analytic-media)): `τ = σb/(n v₃)·e^(−n x₃)(e^(n v₃ u) − 1)`. Tsushima usa esponenziale più sigmoide in quota, variazione locale con particelle, griglia 128×64×64, circa 0,5 ms su PS4 `[F]` ([Patry 2021](https://advances.realtimerendering.com/s2021/jpatry_advances2021/index.html)).

### 3.12 Ombre di nuvole: una funzione sola per suolo e aria
```
N(P) = copertura(P.xz + S.xz/max(S.y,0,08)·(H_nubi − P.y) − deriva)     S = verso il sole
V(P) = 1 − forza·N(P)
suolo:  colore·V·exp(−κ q/ max(S.y,0,08))      aria: dL = β·V(P)·e^(−τ_sole)·fase·e^(−τ_occhio) ds
τ_sole(P) = κ q·sopra(s)/max(S.y,0,08)
```
Beer in tutte e due le direzioni, colonna presa come localmente uniforme `[P]`. **Regola:** l'ombra moltiplica il suolo **prima** di comporre l'aria; l'aria calcola la propria. Se si moltiplica lo schermo finito, l'aria si scurisce due volte. Yōtei usa una mappa d'ombra nello spazio della luce, da cui escono i raggi lontani, e "bersagli" per far cadere un raggio dove serve `[F]` ([PlayStation Blog](https://blog.playstation.com/?p=411201)). **Stabilità:** funzione di posizione e tempo, nessuno stato. **Difetto:** con sole basso la proiezione si allunga; sfumarla sotto 5°.

### 3.13 Polvere e vapore
- **Polvere:** stessa conservazione di q, seconda quantità. `sorgente = E·max(0,|W|²−W_t²)·asciutto`, `perdita = v_s·c` con v_s = 0,05-0,3 m/s `[M]`. Asciutto dalla mappa del bagnato. Dopo un colpo: impronta con h iniziale 1-2 m.
- **Vapore** (acqua calda, suolo bagnato al sole): è **leggero**, le acque basse non valgono. Colonna che sale: `∂h/∂t = w0`, `∂q/∂t = sorgente − q/τ`, trasportata dal vento, g' = 0. Sorgente = `bagnato · sole · V(P)`: fuma dove arriva il sole dopo la pioggia `[P]`.
- **Stabilità:** decadimenti con `e^(−dt/τ)`, sempre stabili.

## 4. Cosa fanno i giochi

| Gioco | Moto dell'aria | Fonte |
|---|---|---|
| Ghost of Tsushima | vento = un vettore modulato da rumore; "vorticle" (centinaia) solo per gli effetti; le particelle leggono in anticipo la quota del suolo; "nessun vero modello di fluido" | `[F]` [Game Developer](https://gamedeveloper.com/design/using-vorticles-to-simulate-wind-in-i-ghost-of-tsushima-i-) |
| Ghost of Yōtei (2025) | aggiunge volumi di nebbia locali e mappa d'ombra delle nuvole | `[F]` §3.12 |
| God of War | fluido 3D su GPU attorno al giocatore per il vento | `[F]` [GDC](https://gdcvault.com/play/1025972/Wind-Simulation-in-God-of) |
| RDR2 | mappa 2D della nebbia: quota di partenza, distanza, densità; meteo e ora la cambiano; aree a mano. Fonte secondaria, slide originali non lette | `[F]` [DTF](https://dtf.ru/id17412/62607-kak-v-red-dead-redemption-2-ustroeny-vizualnye-effekty) |
| Horizon | nubi a voxel e uno strato basso "come nebbia" con moto a vortice; sulla nebbia di valle non ho trovato nulla di pubblico | `[F]` [blog](https://blog.playstation.com/?p=377555) |
| Sea of Thieves | nuvole come mesh spostate dal vento; nessun sistema di nebbia descritto | `[F]` §3.2 |
| Assassin's Creed 4 | un'ottava di Perlin mossa dal vento, circa 1,1 ms in tutto | `[F]` [Wronski 2014](https://www.advances.realtimerendering.com/s2014/wronski/bwronski_volumetric_fog_siggraph2014.pdf) |
| Saros (2026) | fluido che segue il giocatore e trasporta la densità | `[F]` §1 |

Nelle fonti lette **nessuno** descrive aria fredda che scende i pendii e riempie le conche del mondo aperto. Non prova che non esista, ma è lo spazio per una tecnica nostra.

## 5. Modello consigliato: "aria pesante" a due livelli

### 5.1 Griglia e dati
| Livello | Celle | Lato | Passo | Copre |
|---|---|---|---|---|
| Vicino | 256² | 2 m | 1/15 s | 512 m |
| Lontano | 256² | 8 m | 4/15 s | 2048 m |
| Scia | 128² | 0,5 m | 1/30 s | 64 m |

Per livello: `(h,q)` RG32F ×2, `(u,v)` RG16F ×2, suolo `(b, z_u, z_v, attrito)` RGBA32F, mappa di lettura RGBA16F. Fa 48 byte per cella, circa 3,1 MB; in totale **circa 6,5 MB** con la scia. `z_u`, `z_v` = cresta più alta **lungo la faccia**: suolo, muri, case. Così un muro di 40 cm ferma la nebbia anche con celle di 2 m. Siepi e alberi: attrito, non cresta. Portici e ponti non sono rappresentati: usare il suolo sotto.

### 5.2 Un passo (tre passaggi compute, gruppi 8×8)
Faccia sinistra della cella i (L = i−1, R = i); la v è identica.
```
1. VELOCITÀ
   bm = max(b_L,b_R);  z = max(z_u, bm)
   ũ = u avvetta all'indietro (bilineare)
   se z > bm:  a_L = max(η_L,z), a_R = max(η_R,z)   altrimenti a = η
   H = max(max(0, max(η_L,η_R) − z), 0,25)
   k = Ci|W_x − ũ|/H
   u = [ũ − dt g'(a_R − a_L)/dx + dt k W_x] / [1 + dt(Cd·|u|/H + k + r)]
   u = clamp(u, ±dx/(4 dt))
   h_m = max(0, (u>0 ? η_L : η_R) − z);   se h_m < 1e-4: u = 0
2. LIMITE   K_i = min(1, h_i / (dt/dx · Σ uscite u h_m))
3. MASSA    F = u·h_m·K_monte      G = F·(q/h)_monte
   h += dt/dx (F_in − F_out) + dt·S_h       q += dt/dx (G_in − G_out) + dt·S_q
```
Valori di partenza: g' 0,10; Cd 0,02 (bosco 0,1); Ci 0,004; **r = 0,02 1/s**. Senza `r` la conca dondola per oltre 20 minuti; con `r` si appiana in circa 5 `[N]`.
`S_h = raffreddamento(notte, prato/bosco/acqua) − h/τ_h(giorno, vento)`; `S_q` da §3.9. L'aria che entra dall'alto aumenta h, non q: la nebbia si diluisce. Appena il sole scalda, `τ_h` cala.

### 5.3 Stabilità e bordi
- `clamp` a un quarto di cella per passo: con quattro lati aperti la cella non può svuotarsi oltre il contenuto; K lo garantisce comunque.
- Onda: `√(g'h)·dt/dx ≤ 0,5` → h fino a 2250 m sul vicino: mai un problema. Velocità massima 7,5 m/s su entrambi i livelli.
- **h e q a 32 bit, obbligatorio.** Con tutto a 16 bit la massa sbaglia del 2,7% in 20 minuti e la nebbia non si ferma mai (0,48 m/s residui). Con h, q a 32 e u a 16 bit va bene `[N]`.
- **Bordo vicino:** celle nuove `h = max(0, η_lontano(x) − b)`, interpolando η **pesato con h**, altrimenti la nebbia si arrampica sulle sponde; q in proporzione; nelle 8 celle esterne `h += α(h_lontano − h)` con α fino a 0,25. **Bordo lontano:** entra zero, esce libero (come KLAM_21); oltre 1 km foschia semplice.
- All'ingresso in una terra: 200-300 passi di riscaldamento sul lontano, spalmati nel caricamento.

### 5.4 Dal moto all'immagine
- Quarto passaggio: mappa di lettura `(η, q, u, v)` con η estesa oltre la riva (media pesata con h), così basta una lettura bilineare. Con η in metri assoluti a 16 bit si perde precisione: salvare `η − quota di riferimento`.
- Densità finale: `β(x,y)·(0,35 + 1,3·N')`, con N' da §3.7 mosso da `mix(u, W, s²)`: fondo lento, cima portata dal vento. Ombra e raggi da §3.12, scia da §3.10.
- **Vento attorno ai rilievi** (per foschia alta, polvere, foglie): la direzione è fissa per terra, quindi si calcola **una volta** a 8 m e si moltiplica per la forza. Vento a massa coerente `[M]`: `∇·(H∇φ) = ∇·(H W)`, `u₀ = W − ∇φ`, con H spessore d'aria sotto un coperchio e `H_faccia = 0` nei muri; `φ = (Σ H_f φ_n − dx·D)/ΣH_f`, D = somma delle uscite `H_f W`.

### 5.5 Costo atteso (stima, da misurare)
Il vicino tocca circa 10 MB per passo: 0,05-0,15 ms sulla 1660 Super. Media a 60 fps: vicino 1 fotogramma su 4, lontano 1 su 16, scia 1 su 2 a un quarto delle celle → **circa 0,03-0,07 ms medi, picchi intorno a 0,15-0,2**. I due livelli non devono mai cadere nello stesso fotogramma. Fra due passi si interpola la mappa di lettura nel tempo.

## 6. Alternativa più economica: conche precalcolate
Nessuna simulazione nel gioco; tutto si prepara per terra.
1. **Livelli delle conche** (priority-flood): per ogni punto quota di sfioro `Z(x)` e numero di conca; per conca una curva volume → livello.
2. **Un numero per conca:** `dV/dt = afflusso·notte − V/τ(sole, vento)`; livello `L_c` dalla curva, `h = max(0, L_c − b)`. Superficie piatta per costruzione.
3. **Veli sui pendii:** corrente fissa `u = u₀·forza` lungo gli impluvi, h dal bacino a monte.
4. Rumore a due fasi, scia, profilo e ombre come sopra.

Memoria circa 1 MB, costo di simulazione quasi zero. Si perde: nebbia che trabocca, si ammucchia col vento contro un muro, reagisce a colpi grandi. È anche il **ripiego per schede deboli** e può dare lo stato iniziale del modello completo.

## 7. Limiti noti del modello consigliato
Un solo strato: niente rotoli, niente nebbia sotto e sopra un ponte. Il rumore finge i ricci. Aria più leggera (vapore) fuori dal modello. Livello vicino e lontano hanno suoli diversi: il livello delle pozze può differire (§8, prova 6). Un muro alto con vento accumula nebbia fino in cima e poi trabocca: è fisico, ma va guardato. Serve la quota del suolo in una texture che segue la finestra.

## 8. Prove numeriche
Fatte qui in numpy, terreni sintetici; da rifare sul compute vero, con le stesse soglie, più immagini.

| # | Prova | Esito qui `[N]` | Soglia proposta |
|---|---|---|---|
| 1 | Conca ondulata, nebbia già piana, 3000 passi | velocità 4·10⁻⁷ m/s, dislivello 1,4 µm (32 bit) | < 1 mm, < 1 mm/s |
| 2 | Nebbia lasciata sul fianco di una conca liscia (r 0,02) | dislivello 18 cm a 5 min, 1,2 cm a 10, 0 a 20 | < 5 cm a 10 min |
| 3 | Massa e acqua, bordi chiusi, 18 000 passi a 32 bit | errore 9·10⁻⁷ e 2·10⁻⁷; q/h resta 0,200 | < 10⁻⁴; h ≥ 0 sempre |
| 4 | Muro sottile di 3 m | nebbia 2,5 m: passa **0**. Nebbia 5 m: si ferma a 3,04 m, il resto oltre. Casa: dentro 0 | 0 esatto sotto cresta |
| 5 | Pendio lungo, regime `√(g's h/Cd)` | 0,672 contro 0,675 m/s; 1,091 contro 1,091 | < 5% |
| 6 | Finestra 64² che scorre a 2 m/s per 66 celle | cambio massimo in un passo: 3,7 mm con scorrimento, 3,9 mm senza. Scarto dal calcolo intero: medio 10 cm, massimo 41 cm | nessun picco agli scorrimenti |
| 7 | Terreno casuale di 30 m, vento 9,4 m/s, 3000 passi | massa esatta, h ≥ 0, nessuna esplosione | nessun NaN |

Lo scarto della prova 6 viene dal livello lontano a 8 m ed è continuo, non un salto. La prova usava uno spostamento dell'array: l'indirizzamento toroidale va provato a parte (stato identico al bit prima e dopo lo scorrimento, nelle celle rimaste).
**Da aggiungere:** profilo (somma numerica di β = κq entro 0,1%); ombra uguale a terra e in aria per y → b; bilancio aperto (Δmassa = sorgenti + bordi); teletrasporto; costo su GPU vera.

## 9. Ordine di lavoro proposto
1. Compute del solo livello vicino su una valle di prova, con le prove 1-7. 2. Misura sulla 1660 Super. 3. Livello lontano e finestra. 4. Mappa di lettura, profilo e funzione unica delle ombre. 5. Nascita e fine nel ciclo del giorno. 6. Scia, polvere, vapore.

**Da decidere con Valerio:** eccezione a D-026/D-053; quanto deve durare la nebbia all'alba.
**Non verificato:** slide originali di RDR2 e di Nubis³ (non raggiungibili), testo completo di TWODEE-2, equazioni esatte di KLAM_21 (illeggibili nell'estrazione).
