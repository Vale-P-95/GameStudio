# Rilievo delle superfici, 3: luce e filtro
Ricerca del 25/12/2026. Bersaglio: GTX 1660 Super 6 GB, QHD, 16,7 ms in tutto, Godot 4.7.2 Forward+.
Etichette: `[A]` = fonte aperta e letta tramite strumento (a volte da copia salvata; formule da ricontrollare sul PDF quando indicato);
`[V]` = vista solo nei risultati di ricerca; `[S]` = letto nel sorgente di Godot 4.7.2; `[M]` = misurato da noi per questo studio;
`[N]` = proposta nostra, senza fonte. **Nessun tempo in ms sulla 1660 Super è stato misurato**: va fatto prima di decidere.
## 0. In breve
1. **Ombra propria**: mappa d'orizzonte a 8 direzioni, tangente dell'elevazione, 2 texture BC7, 1024 px per materiale. Due letture valgono per tutte le luci.
2. **AO**: ricavata dagli stessi orizzonti (integrale coseno), con il rimbalzo colorato di Jimenez. Nel nostro motore **non va scritta in `AO`**: SkyShade ne cancella circa il 70% (§5.1).
3. **Filtro**: pendenze medie nella normale, varianza delle pendenze nella rugosità, calcolate per mip fuori dal gioco (LEAN/LEADR ridotto a uno scalare).
4. **Mip dell'orizzonte**: mediana del blocco, non media, più una larghezza di penombra per mip (13 numeri per materiale). Con la media le ombre spariscono da lontano.
5. **Distanza**: la geometria svanisce, l'illuminazione no. Normale, orizzonte e rugosità descrivono sempre il rilievo intero, quindi non c'è salto di luce.
## 1. Notazione
- `h(x,y)` altezza in metri = `alfa * A`; `A` ampiezza (0,04-0,20 m); `c` = metri per texel = lato tile / px.
- Pendenze `p = dh/dx`, `q = dh/dy`; normale `n = normalize(-p, -q, 1)`. Se cambia `A` di un fattore `k`: pendenze e tangenti dell'orizzonte per `k`, varianze per `k²`.
- `t(phi)` = tangente dell'orizzonte verso l'azimut `phi`; `e = atan(t)`; `V` = visibilità del sole (0-1).
- Terna del tile: `T`, `B`, `Ng` (normale **macro**, non quella della normal map). `Lt = (L·T, L·B, L·Ng)`.
- Godot: `alpha_ggx = ROUGHNESS²` `[S]`. Quindi `alpha² = ROUGHNESS⁴`.
## 2. Ombra propria
### 2.1 Horizon mapping (Max 1988; Sloan e Cohen 2000)
**Idea.** Per ogni texel si salva, per K azimut, quanto è alto l'orizzonte; il sole è visibile se sta sopra. Costo indipendente dalla lunghezza dell'ombra.

    t(x, phi) = max( 0, max su d>0 di [h(x + d*u_phi) - h(x)] / d )
    V_netta   = tan(theta_sole) > t(x, phi_sole)

Il brevetto di Sloan e Cohen (depositato nel 2001) descrive proprio 8 direzioni in due texture a 4 canali (N NE E SE / S SO O NO), interpolate con funzioni di base a somma 1 `[A]`.
Brevetto concesso il 5/9/2006: la scadenza non è indicata nella pagina, quindi è da verificare, non da dare per scontata. Forsyth preferisce la **tangente** al seno, perché si interpola meglio, e indica 8 direzioni come tipiche e 16 per i primi piani `[A]`.

**Interpolazione** (K = 8, `k = floor(8*phi/2pi)`, `f` parte frazionaria): `t = mix(t_k, t_(k+1 mod 8), f)`.

**Memoria e letture.** BC7 = 8 bit/texel `[A]`. Due BC7 con mip: 1024 px = 2,7 MB; 2048 = 10,7 MB; 4096 = 42,7 MB. Due letture per strato, qualunque sia il numero di luci.

**Artefatti.** Ombre che "scattano" tra le direzioni se K è basso; vale per un rilievo su base quasi piana (gli spigoli e le curve forti sbagliano); non vede altri oggetti; i bordi delle isole UV non sono periodici.

**Giudizio: SÌ, è la base.**
### 2.2 Quante direzioni e quale codifica: prova sulle nostre mappe `[M]`
Alfa di `gorge_rock` (A 12 cm), `bank_earth` (6 cm), `cedar_bark` (8 cm) in `assets/art/environments/materials/gorge/`, ridotte a 512 px su 3 m (5,9 mm/texel), riferimento a 64 direzioni con passo di un texel, 12 azimut, penombra ±1,5°.
Numeri: errore medio assoluto di `V` con il sole a 15 / 30 / 45°.

| Codifica | canali | roccia | terra | corteccia |
|---|---|---|---|---|
| (quota in ombra vera) | - | 0,45 / 0,25 / 0,13 | 0,18 / 0,06 / 0,02 | 0,38 / 0,18 / 0,08 |
| 4 direzioni | 4 | 0,068 / 0,045 / 0,028 | 0,059 / 0,018 / 0,007 | 0,057 / 0,035 / 0,019 |
| **8 direzioni, 8 bit** | 8 | 0,037 / 0,020 / 0,011 | 0,030 / 0,008 / 0,003 | 0,027 / 0,014 / 0,007 |
| 16 direzioni | 16 | 0,012 / 0,005 / 0,002 | 0,009 / 0,002 / 0,001 | 0,007 / 0,003 / 0,001 |
| Fourier, ordine 1 | 3 | 0,152 / 0,109 / 0,065 | 0,078 / 0,024 / 0,009 | 0,161 / 0,087 / 0,042 |
| Fourier, ordine 2 | 5 | 0,047 / 0,023 / 0,010 | 0,036 / 0,008 / 0,003 | 0,036 / 0,013 / 0,005 |
| Fourier, ordine 3 | 7 | 0,038 / 0,018 / 0,009 | 0,025 / 0,006 / 0,002 | 0,031 / 0,012 / 0,005 |
| Cono (normale piegata + apertura) | 3 | 0,139 / 0,098 / 0,075 | 0,073 / 0,023 / 0,012 | 0,151 / 0,084 / 0,052 |

- **8 direzioni bastano**; 4 sono il gradino economico; 16 non valgono il doppio della memoria.
- Gli 8 bit non aggiungono errore con `u = sqrt(clamp(t/2, 0, 1))`, `t = 2u²`. Oltre 63° di sole il valore satura: accettabile, le ombre lì sono minime. La compressione BC7 vera non è stata provata.
- Il cono sbaglia quasi quanto 3 coefficienti di Fourier: buono per il cielo, non per il sole.
- **Risoluzione**: orizzonte a metà risoluzione rispetto all'altezza, su roccia: errore di `N·L*V` 0,027 contro 0,011 a piena e 0,103 senza orizzonte (sole a 15°, media 0,19). Dimezzare toglie la finezza dei contatti ma conserva quasi tutto il guadagno.
### 2.3 Precalcolo esatto e periodico
Timonen e Westerholm (2010) percorrono la mappa per linee e tengono in una pila l'inviluppo convesso dei punti già visti: costo O(1) ammortizzato per punto, contro O(N) della ricerca diretta; esatto sulla direzione centrale del settore. La tesi avverte che sotto circa 15 direzioni si possono vedere bande nella luce d'ambiente `[A]`.

**Versione periodica `[N]`**: con passo intero `(a,b)` coprimo, le linee su una mappa toroidale N=2^k si chiudono dopo N passi. Un occlusore più lontano di un periodo ha sempre un gemello più vicino e della stessa altezza, quindi più ripido: basta un giro. Si percorrono 2N punti all'indietro e si tiene il risultato dei primi N.

    pila vuota                                   // L = c * sqrt(a² + b²)
    per i = 2N-1 ... 0:
        v = h(i mod N)
        finché pila ha >= 2 elementi e (h2 - v)*(x1 - i) >= (h1 - v)*(x2 - i): togli la cima
              // (x1,h1) = cima, (x2,h2) = quello sotto
        se i < N:  t(i) = max(0, (h1 - v) / (L * (x1 - i)))      // 0 se pila vuota
        metti (i, v)

- Direzioni a 0/45/90°: passi (1,0), (1,1)... leggono solo texel veri, quindi esatte per la mappa campionata. **8 direzioni = solo questi passi, nessun ricampionamento.** Con 16, i passi (2,1) e (1,2) stanno a 26,6° e 63,4° (non 22,5°) e saltano i mezzi texel.
- Verifica `[M]`: differenza massima dalla forza bruta 2,4e-7 (tangente). Tempo in C su 4 core: 0,18 s per direzione a 4096², 0,01 s a 1024². Otto direzioni a 4096: circa 1,5 s. Il precalcolo non è un problema.
- Lavorare in **metri**: rapporto tra ampiezza e tile sbagliato = ombre sbagliate. Se il tile non è quadrato servono due valori di `c`.
### 2.4 Penombra dal disco solare
Il Sole ha diametro apparente 1919" (NASA) `[A]`, cioè raggio `w0 = 0,2665° = 0,00465 rad`. Con l'orizzonte localmente rettilineo, la frazione di disco visibile è esatta:

    x = clamp( (theta_sole - atan(t)) / w, -1, 1 )
    V = 0.5 + ( asin(x) + x*sqrt(1 - x²) ) / pi            // versione economica: smoothstep(-w, w, delta)

È la stessa forma usata con mappe d'orizzonte di Fourier da Fritsch e altri (HPG 2025) `[A]`.
Il sole vero è quasi netto a questa scala: sporgenza di 10 cm, sole a 30°: penombra di circa 4 mm. Usiamo quindi `w = max(w0, w_stile, w_mip, fwidth(delta)/2)`, con `w_stile` 1-2° per il nostro disegno morbido.
`fwidth` va calcolato fuori dai rami. Per evitare `atan` e `asin`: confronto tra tangenti e larghezza `w*(1 + tan²theta)`.
### 2.5 Varianti
| Tecnica | Idea | Memoria / letture | Giudizio |
|---|---|---|---|
| Ambient Aperture (Oat e Sander) `[A]` | cielo visibile = calotta; sole = calotta; ombra = area dell'intersezione, con `smoothstep` tra "dentro" e "fuori" | 3 canali, 1 lettura | No per il sole; Godot usa già la formula per l'occlusione speculare `[S]` |
| Bent cone (Klehm 2011) `[A, solo sommario]` | normale piegata più cono, nello schermo | idem | Solo per la direzione dell'ambiente |
| Ellisse (Heidrich 2000) `[A]` | ellisse delle direzioni libere nel piano tangente, 6 valori: `1 - lx²/r1² - ly²/r2² >= 0` | 6 canali, 2 letture | No: costa quanto le 8 direzioni ed è più approssimata per ammissione degli autori |
| Fourier (Fritsch 2025) `[A]` | `alpha(phi) = somma X_k(phi)`, 16 coefficienti in 4 mip | mezzi float; 8 bit davano difetti visibili | Interessante per pianeti; a parità di letture qui non vince |
| Piramide + armoniche (Snyder 2008) `[A]` | orizzonte calcolato ogni frame, 16-32 azimut | 2,5 fps a 1024² sull'hardware di allora | No: il nostro rilievo è fermo |
| AO come cono (Chan 2018) `[A]` | `cos a = sqrt(1-AO)`; `V = clamp(N·L/cos a, 0, 1)²` | zero | **Ripiego** per qualità bassa: oscura le cavità ma non dà ombre orientate |
| Raggi nella mappa verso il sole | 8-16 letture lungo `Lt` | zero memoria | Piano B: più nitido, ma il costo cresce con il sole basso e si ripete per ogni luce |
## 3. Occlusione d'ambiente e rimbalzo
**AO dagli orizzonti, base piana** (basta per cominciare): `A = media su k di cos²(e_k) = media di 1/(1 + t_k²)`.
Misure `[M]`: media 0,83 roccia, 0,95 terra, 0,88 corteccia; nei punti più chiusi (5° percentile) 0,48 / 0,77 / 0,59.

**Con la normale di dettaglio** (Jimenez 2016, eq. 7-8 `[A]`): per ogni fetta di azimut, `g` = angolo tra l'asse verticale e la normale proiettata sulla fetta, `th1 = -(pi/2 - e(phi+pi))`, `th2 = pi/2 - e(phi)`:

    a = 1/4 * ( -cos(2*th1 - g) + cos g + 2*th1*sin g ) + 1/4 * ( -cos(2*th2 - g) + cos g + 2*th2*sin g )
    A = media sulle fette di ( |n proiettata| * a )

con `th1`, `th2` limitati all'emisfero della normale (`g ± pi/2`). Si fa fuori dal gioco, non per pixel.

**Rimbalzo colorato** (eq. 10 `[A]`), per canale, `rho` = albedo lineare:

    G = max( A, ((a*A - b)*A + c)*A )
    a = 2.0404*rho - 0.3324;   b = 4.7951*rho - 0.6417;   c = 2.7552*rho + 0.6903

Gli interstizi restano scuri ma **tinti e caldi**, non grigi: adatto al nostro dipinto. È un adattamento a tre rimbalzi con albedo uniforme. Il `max` è una protezione nostra.
**Memoria**: 1 canale BC4 = 0,5 byte/texel (0,7 MB a 1024 con mip); si può calcolare dagli 8 valori già letti, a costo zero di memoria. Il filtro nei mip è la media semplice.
**Giudizio: SÌ**, con raggio limitato al rilievo (al massimo 20-30 cm); sopra lavora SkyShade.
## 4. Filtro
### 4.1 Le tecniche
- **Toksvig 2004** `[A]`: la normale media si accorcia dove il rilievo è vario; `ft = |Na| / (|Na| + s(1-|Na|))`, esponente `s' = ft*s`. Economica, ma serve non rinormalizzare e i BC5 a due canali perdono la lunghezza (Z ricostruita). **No in gioco; sì come idea di precalcolo.**
- **Lunghezza → rugosità GGX** (Chan 2018 `[A]`): relazione più adatta a GGX, invertibile fuori dal gioco. Alternativa valida.
- **LEAN 2010** `[A]`: si filtrano i momenti delle pendenze. `B = (p, q)`, `M = (p², pq, q²)`, `Sigma = M - B Bᵀ`; rugosità di base sommata alla diagonale. Raccomanda 16 bit; con 8 bit il riflesso si deforma. **No completo**: due texture a 16 bit in più per un riflesso anisotropo che su terra e pietra asciutte non si vede.
- **CLEAN** (Baker, GDC 2011): riduzione di LEAN; esiste nei risultati, ma non ho potuto aprire una fonte che ne dia le formule. **Non verificato, non usato come base.**
- **LEADR 2013** `[A]`: estende LEAN allo spostamento, con schermatura e ombra coerenti. 5 momenti in due texture; scala di altezza `k` = momenti primi per `k`, secondi per `k²`. Ombra media lontana:

      G = 1 / (1 + Lam(V) + Lam(L));   nu(w) = (cot th - mu(phi)) / (sqrt2 * sigma(phi))
      Lam = (1 - 1.259 nu + 0.396 nu²) / (3.535 nu + 2.181 nu²)  se nu < 1.6, altrimenti 0

  Ipotesi: pendenze gaussiane, visibilità scorrelata dalla normale, superficie localmente piana. **Prendiamo il principio, non le due texture.** Per l'ombra lontana usiamo §4.3; `Lam` non va moltiplicato sopra il termine G del GGX, che con la rugosità gonfiata lo contiene già.
- **Wu e altri 2019** `[A]`: riduce lo spostamento e recupera ombre e rimbalzi con una funzione di scala; 20-30 minuti di calcolo per modello. Riferimento di qualità, troppo per noi.
- **Limitatore di Godot** `[S]`: attivo di fabbrica (0,25; limite 0,18), derivato da Tokuyoshi e Kaplanyan. Toglie sfarfallio dalle normali **a schermo**, quindi copre la geometria spostata e non i mip. Resta attivo: i due filtri coprono scale diverse. Nota: Godot somma il termine a `ROUGHNESS²`, l'articolo ad `alpha²`.
### 4.2 Ricetta: varianza nella rugosità
Per Beckmann `alpha² = 2 sigma²` (Heitz 2014 `[A]`). Con `sigma² = (sx² + sy²)/2`, isotropo:

    tr_l = E_l[p²] + E_l[q²] - E_l[p]² - E_l[q]²       // sul blocco 2^l x 2^l, da pendenze in metri
    ROUGHNESS_l = min( 1, (ROUGHNESS_0⁴ + tr_l)^(1/4) )
    normale_l   = normalize( -E_l[p], -E_l[q], 1 )     // si mediano le PENDENZE, non le normali

Per GGX è un'equivalenza approssimata. `tr` sull'intero tile `[M]`: 1,25 roccia, 0,20 terra, 0,65 corteccia: da lontano la roccia satura a 1. Su materiali asciutti (rugosità 0,8) la terra passa solo a 0,88: **il filtro conta soprattutto sul bagnato**, dove 0,3 diventa 0,68 ed evita lo sfarfallio.
Il bagnato si applica alla rugosità **di base**, poi si somma `tr_l`; se la pozza è piana, `tr` va a zero con la normale.
Per questo conviene salvare `tr_l` (codificato `sqrt(tr/2)`) in un canale invece della sola rugosità finale. In gioco: zero letture in più se sta in un canale libero.

**Pipeline**: i mip vanno scritti da noi; un DDS con mip viene caricato così com'è `[S]` (il lettore conserva la catena). L'import di Godot ha anche `roughness/src_normal`, un filtro generico meno preciso, che non conosce `A`.
### 4.3 Mip dell'orizzonte
Mediare l'orizzonte non media l'ombra. Errore medio di `V` a 15 / 30 / 45° sulla roccia `[M]`:

| | mip 3 (8x8) | mip 5 (32x32) |
|---|---|---|
| media di `t`, stessa penombra | 0,220 / 0,168 / 0,107 | 0,385 / 0,275 / 0,129 |
| media e varianza per texel (raddoppia i canali) | 0,085 / 0,056 / 0,031 | 0,130 / 0,099 / 0,040 |
| **mediana di `t` + una larghezza `s_l` per mip** `[N]` | 0,115 / 0,087 / 0,068 | 0,062 / 0,062 / 0,077 |

    V_l = 1 / (1 + exp( -1.702 * (tan(theta) - t_med) / s_l ))

`s_l` si trova ai minimi quadrati quando si genera il materiale (roccia: 0,16 / 0,29 / 0,44 / 0,51 ai mip 2 / 3 / 5 / 7; terra: 0,05 / 0,08 / 0,14 / 0,19). Si interpola con `textureQueryLod(...).y`, o dalle derivate dopo l'eventuale rotazione delle UV.
Da mip 0 si passa con continuità: `V = mix(V_disco, V_l, smoothstep(0, 2, lod))`. Risultato: da lontano il terreno resta scurito della giusta quota (errore sistematico entro 0,06), invece di schiarirsi.
Limite: la media di un'ombra non coincide con la media del tono a tre fasce; ci si ferma qui.
### 4.4 Mip dell'altezza
- Per spostare: **media** (conserva il volume). Centrare su zero: `h - media(tile)`, così la dissolvenza non alza né abbassa il suolo.
- Per i raggi (POM, relief): serve anche il **massimo** in una piramide separata; la media fa bucare le creste.
- L'alfa di un BC7 ha da 0 a 8 bit `[A]`, scelti blocco per blocco: su 20 cm, 8 bit = 0,8 mm. Meglio altezza in BC4 a parte se si vedono gradini, e pendenze calcolate dalla sorgente a 16 bit, mai dall'altezza compressa.
### 4.5 Spostamento → normale → rugosità senza salti
Becker e Max (1993) hanno posto il problema: tre metodi (spostamento, normale, BRDF) resi coerenti tra loro e scelti con distanza, angolo e frequenza `[A, sommario]`. Conservazione della varianza delle pendenze:

    var totale = var( grad h_g ) + var( grad(h_p - h_g) ) + tr_p
                 geometria          normale                  rugosità        // g = mip della maglia, p = mip del pixel

1. **La normale di shading viene sempre dalla mappa**, con la pendenza intera al mip del pixel, mai sommata alla normale della geometria già spostata: altrimenti il rilievo conta due volte. Con maglia spostata si usa la normale macro come base.
2. Orizzonte e AO sono anch'essi riferiti al piano macro: non cambiano mentre la geometria svanisce.
3. Ampiezza geometrica `D(d) * h_g`, con mip continuo `g = max(0, log2(passo maglia / c))`: la maglia non legge frequenze che non può reggere.
4. Si toglie geometria quando sporge meno di pochi pixel. Caso peggiore, vista radente:

       px = A * 1440 / (2 * d * tan(fov/2));     D = smoothstep(1.0, 3.0, px)

   Con 60° verticali: 1 px a 50 m per 4 cm, a 125 m per 10 cm, a 249 m per 20 cm. È il limite di qualità; il budget può imporre distanze minori.
5. Restano due cose non conservate: parallasse e silhouette. Per questo la dissolvenza va in pixel e non in metri fissi, larga almeno un'ottava di distanza.
## 5. Dentro il gioco, senza contare due volte
### 5.1 Che cosa fa davvero il motore `[S]`
- `ATTENUATION` del sole contiene **solo** la shadow map; per lampade contiene anche la distanza.
- `AO` del materiale e SSAO si combinano con `min(ao, ssao)`; quel valore moltiplica l'ambiente. Sulla luce diretta agisce solo in proporzione ad `AO_LIGHT_AFFECT`, e **su tutte le luci**: non è un'ombra direzionale.
- Dopo, se SSIL è attivo: `ambiente = ambiente*(1 - ssil.a) + ssil.rgb*albedo`. SkyShade scrive lì `ssil.a = sky_share = 0,7`: **il 70% dell'ambiente non vede l'`AO` del materiale**, ma solo quella di schermo. Vale già oggi per l'ORM del kit.
- SkyShade è spento di fabbrica e in `src/` non risulta un punto che lo accenda. La soluzione sotto vale in entrambi i casi.
- `LIGHT_VERTEX` cambia il punto usato per ricevere le ombre `[S]`: con POM o relief vi si scrive il punto spostato, così le ombre altrui si piegano sul rilievo.
### 5.2 Le regole
| Rischio di doppio conto | Regola |
|---|---|
| shadow map e orizzonte vedono la stessa cresta | sole: `min(ATTENUATION, V)`, non il prodotto. Lampade: **prodotto**, perché lì `ATTENUATION` è anche distanza |
| rilievo spostato dentro la shadow map | la maglia fine **non** proietta ombre; proietta quella liscia. L'ombra interna è dell'orizzonte. Eccezione: grandi sporgenze (sassi, travi), che sono modelli |
| SkyShade vede il rilievo nella profondità | AO precalcolata a raggio corto e attenuata dove la geometria è spostata: `A' = mix(A, 1, 0.5*D)` (0,5 da tarare a occhio) |
| AO applicata al sole | mai: il sole ha già `V`. `AO_LIGHT_AFFECT = 0` nel materiale; resta lo 0,2 di `on_lights`, scelta di stile di SkyShade |
| AO di ORM e AO dell'altezza nel kit | una sola: `min(orm.r, A)`, prima del rimbalzo |

**AO che arriva davvero all'ambiente `[N]`**: diretta e ambiente vengono entrambe moltiplicate per `ALBEDO` dopo `light()` `[S]`. Si mette `G` nell'albedo e lo si toglie dalla sola luce diretta:

    // fragment(), dopo aver calcolato ALBEDO e G (con l'albedo pulito)
    ALBEDO *= G;  AO = 1.0;  v_cavity = G;                // varying da fragment a light
    // light(): DIFFUSE_LIGHT += ... / max(v_cavity, vec3(0.05));

Non serve toccare SkyShade né il motore. Vale solo per superfici non metalliche (in Godot l'albedo entra nel riflesso dei metalli): sui metalli si lascia la via `AO`. Costo: una divisione per luce.
### 5.3 Terreno a tre toni (`STORYBOOK_LIGHT`)
    varying vec4 v_hor0;  varying vec4 v_hor1;            // le 8 tangenti, lette in fragment() e passate a light() [S]
    varying vec3 v_tx;  varying vec3 v_ty;  varying vec3 v_tz;   // terna macro in spazio vista
    // light()
    vec3 lt = vec3(dot(LIGHT, v_tx), dot(LIGHT, v_ty), dot(LIGHT, v_tz));
    float v = horizon_visible(lt);                         // §2.4 e §4.3
    float relief_shade = mix(relief_floor, 1.0, v);        // relief_floor circa 0.35
    float att = LIGHT_IS_DIRECTIONAL ? min(ATTENUATION, relief_shade) : ATTENUATION * relief_shade;
    float lit = clamp(dot(NORMAL, LIGHT) * 0.72 + 0.28, 0.0, 1.0) * att;
    // t1, t2, tone come oggi;  tone / max(v_cavity, 0.05)

- `reach` delle lampade continua a usare `ATTENUATION` pura, altrimenti il rilievo spegne la lampada invece di scurire il tono.
- `relief_floor` evita che ogni solco cada nel viola d'ombra pieno: con 0,35 il solco scende al tono medio, sotto 0,2 va verso il viola. È la manopola artistica principale.
- Le soglie `smoothstep(0.08, 0.34)` e `(0.46, 0.82)` stringono la penombra: serve `w_stile` più largo che nel PBR.
- **Rotazioni**: `DETILE_ROTATION` gira le UV cella per cella. Le direzioni dell'orizzonte vanno girate con lo stesso angolo (come la normale), o le ombre puntano altrove. Stesso problema documentato per il POM (80 Level 2026 `[A]`). Vale anche per le facce del triplanare, con segni e assi propri.
- **Costo**: il plugin può mescolare fino a 8 strati. L'orizzonte si legge **solo per lo strato dominante** (2 letture, massimo 4 nella zona di miscela) e si spegne oltre la distanza in cui `t_med` è uniforme (mip 7: basta una costante per materiale).
- La `bump` da derivate dentro `STORYBOOK_PAINT` (zolle, solchi) resta fuori dall'orizzonte: ampiezza da ridurre dove entra il rilievo vero, per non sommare due rilievi scorrelati.
### 5.4 Kit edifici (`kit_surface.gdshader`)
- Oggi non ha `light()`. Scriverne una sostituisce tutta la luce diretta `[S]`: vanno rifatti Burley, GGX (`alpha = ROUGHNESS²`), Schlick e il caso `LIGHT_IS_AREA`. In cambio si ha l'ombra vera; `relief_floor = 0`, il PBR non ne ha bisogno. L'ombra moltiplica diffusa **e** speculare.
- Alternativa senza `light()`: `AO_LIGHT_AFFECT`. **Scartata**, perché scurisce insieme sole e lampade senza direzione.
- L'atlante non è un tile: l'orizzonte periodico va calcolato sui tile sorgente **prima** di comporre l'atlante, a strisce (periodiche solo lungo la fibra), senza guardare oltre il bordo della striscia. Se il rilievo passa a tile dedicati per zona, il problema sparisce: preferibile.
- Servono tangenti corrette nel GLB; lo scorrimento `stone_shift` non ruota, quindi non dà problemi.
- La trama vicina (`*_relief`) resta solo normale: è sotto il millimetro.
## 6. Bilancio per materiale (tile 3 m)
| Mappa | Formato | px | MB con mip | Letture |
|---|---|---|---|---|
| Albedo + altezza (c'è già) | BC7 | 4096 | 21,3 | 1 |
| Pendenze/normale | BC5 | 4096 (2048) | 21,3 (5,3) | 1 |
| Rugosità base + `sqrt(tr/2)` | BC5 | 1024 | 1,3 | 1 |
| Orizzonte, 8 direzioni | 2 x BC7 lineare | 1024 (2048) | 2,7 (10,7) | 2 |
| AO | dagli 8 valori, o BC4 | - (1024) | 0 (0,7) | 0 (1) |

Aggiunta tipica: **circa 4 MB e 3 letture per materiale**. Dieci materiali: 40 MB, contro oltre 400 MB di albedo e normali a 4096: il problema di memoria sono quelle, non l'orizzonte.
Da misurare sulla 1660 Super, in QHD, terreno a tutto schermo: luce attuale; + orizzonte; + AO; + mip corretti. Soglia proposta: non oltre 0,5 ms in tutto.
## 7. Novità 2020-2026 e che cosa ne facciamo
- **Orizzonti in serie di Fourier** (HPG 2025) `[A]`: conferma il metodo e la formula del disco; compressione utile con molte direzioni.
- **NDF nello spazio proiettato** (Tokuyoshi e Kaplanyan, JCGT 2021) `[A]`: `alpha'² = alpha² + min(2*s²*(|dn/dx|² + |dn/dy|²), 0.18)`, con `s² = 1/(2pi)`. Affine al limitatore già in Godot.
- **NeuMIP** (2021) `[V]`: materiali neurali con mip. No: reti per pixel su una 1660 Super e lontano dal nostro stile.
- **Position-Normal Manifold** (arXiv 2505.08985) `[V]`: scintille su normali ad alta risoluzione. Non serve qui.
- **POM solo ombra sopra la geometria** (80 Level 2026) `[A]`: conferma la divisione dei ruoli, geometria per le masse e ombra fine separata con controllo artistico.
## 8. Ordine di lavoro e prove
1. Generatore fuori dal gioco: pendenze, `tr_l`, orizzonti (§2.3), AO, mip a mediana, `s_l`. Prova: confronto con la forza bruta su una mappa piccola.
2. Una lastra di roccia con sole che gira: le ombre devono restare attaccate alle creste, anche ruotando la lastra e le UV.
3. Carrello da 1 a 200 m con luminosità media della lastra registrata: nessun gradino e deriva contenuta (proposta: entro 3%).
4. Confronto SkyShade acceso/spento e shadow map accesa/spenta: nei solchi nessun nero doppio.
5. Tempi in QHD sulla 1660 Super, poi scelta tra 4 e 8 direzioni.
## 9. Fonti
**Aperte `[A]`**
- Articolo (scheda): [Max, Horizon mapping: shadows for bump-mapped surfaces, The Visual Computer 4(2), 1988](https://scilit.com/publications/77785cc5607e66997a2a8a6f5d1ce443). Solo dati bibliografici; testo non letto.
- Articolo (scheda): [Sloan e Cohen, Interactive Horizon Mapping, 2000](https://api.crossref.org/works/10.1007%2F978-3-7091-6303-0_25). Dati bibliografici, pp. 281-286.
- Brevetto: [US 7102647, Interactive horizon mapping, Sloan e Cohen](https://patents.justia.com/patent/7102647). 8 direzioni, basi, due texture.
- Articolo: [Forsyth, Self-shadowing Bumpmap using 3D Texture Hardware](https://tomforsyth1000.github.io/papers/Tom_Forsyth_Self_Shadowing_Bumpmaps.pdf). Anno non indicato; tangente contro seno, numero di direzioni.
- Articolo: [Heidrich, Daubert, Kautz, Seidel, Illuminating Micro Geometry Based on Precomputed Visibility, 2000](https://www.jankautz.com/publications/illummicroSIG00.pdf). Ellisse di visibilità.
- Tesi: [Timonen, Scalable Algorithms for Height Field Illumination, 2014](https://www.doria.fi/bitstream/10024/95729/2/timonen_ville.pdf). Inviluppo convesso per linee; include Timonen e Westerholm 2010.
- Articolo (sommario): [Timonen, Line-Sweep Ambient Obscurance, 2013](https://diglib.eg.org/items/15b59d27-b234-4406-a50a-f4031d335895). Stessa idea nello schermo.
- Articolo: [Snyder e Nowrouzezahrai, Fast Soft Self-Shadowing on Dynamic Height Fields, 2008](https://diglib.eg.org/bitstreams/23913506-9c0e-4653-8259-33a69a0cdef6/download). Orizzonti ricalcolati e armoniche.
- Articolo: [Fritsch e altri, Fast Planetary Shadows using Fourier-Compressed Horizon Maps, HPG 2025](https://elib.dlr.de/216096/1/hpg20251171.pdf). Fourier, disco solare, tempi e memoria.
- Note di corso: [Oat e Sander, Ambient Aperture Lighting, SIGGRAPH 2006](https://advances.realtimerendering.com/s2006/Chapter8-Ambient_Aperture_Lighting.pdf). Calotte e intersezione.
- Articolo (sommario): [Klehm e altri, Bent Normals and Cones in Screen-space, 2011](https://publications.graphics.tudelft.nl/papers/485).
- Rapporto: [Jimenez, Wu, Pesce, Jarabo, Practical Realtime Strategies for Accurate Indirect Occlusion, 2016](https://www.iryoku.com/downloads/Practical-Realtime-Strategies-for-Accurate-Indirect-Occlusion.pdf). Integrale, rimbalzo, occlusione speculare; ricontrollare le costanti sul PDF.
- Note di corso: [Chan, Material Advances in Call of Duty: WWII, 2018](https://realtimerendering.com/advances/s2018/MaterialAdvancesInWWII-course_notes.pdf). AO come cono, lunghezza della normale e GGX.
- Articolo: [Olano e Baker, LEAN Mapping, 2010](https://www.cse.chalmers.se/edu/year/2011/course/TDA361/Advanced%20Computer%20Graphics/LEANMapping.pdf). Momenti, formati, costi.
- Articolo: [Dupuy e altri, LEADR, 2013](https://perso.liris.cnrs.fr/victor.ostromoukhov/publications/pdf/SAsia2013-LEADR.pdf). Spostamento e riflettanza insieme.
- Nota tecnica: [Toksvig, Mipmapping Normal Maps, 2004](https://developer.download.nvidia.com/whitepapers/2006/Mipmapping_Normal_Maps.pdf). Formula ricostruita da testo rovinato: ricontrollare.
- Articolo: [Heitz, Understanding the Masking-Shadowing Function, JCGT 2014](https://www.jcgt.org/published/0003/02/03/paper.pdf). `alpha² = 2 sigma²`.
- Articolo: [Tokuyoshi e Kaplanyan, Stable Geometric Specular Antialiasing with Projected-Space NDF Filtering, JCGT 2021](https://www.jcgt.org/published/0010/02/02/paper-lowres.pdf).
- Articolo: [Wu, Zhao, Yan, Ramamoorthi, Accurate Appearance Preserving Prefiltering, 2019](https://par.nsf.gov/servlets/purl/10148553).
- Articolo (sommario): [Becker e Max, Smooth transitions between bump rendering algorithms, 1993](https://history.siggraph.org/?p=118607).
- Dati: [NASA, Sun Fact Sheet](https://nssdc.gsfc.nasa.gov/planetary/factsheet/sunfact.html?level=1). Diametro apparente.
- Documentazione: [Microsoft, compressione a blocchi](https://learn.microsoft.com/en-ie/Windows/Win32/direct3d11/texture-block-compression-in-direct3d-11). BC4, BC5, BC7.
- Intervista: [80 Level, dettagli con POM e silhouette, 2026](https://80.lv/articles/how-to-create-rich-surface-details-like-crimson-desert-using-pom-silhouettes).
- Sorgente: [scene_forward_clustered.glsl](https://raw.githubusercontent.com/godotengine/godot/4.7.2-stable/servers/rendering/renderer_rd/shaders/forward_clustered/scene_forward_clustered.glsl) e [scene_forward_lights_inc.glsl](https://raw.githubusercontent.com/godotengine/godot/4.7.2-stable/servers/rendering/renderer_rd/shaders/scene_forward_lights_inc.glsl), Godot 4.7.2. AO, SSIL, limitatore, `light()`.

**Solo viste `[V]`**: [NeuMIP](https://arxiv.org/pdf/2104.02789); [Position-Normal Manifold](https://arxiv.org/pdf/2505.08985); [articolo originale Timonen e Westerholm 2010](https://diglib.eg.org/handle/10.2312/CGF.v29i2pp723-731).
**Non verificate**: formule di CLEAN; scadenza del brevetto US 7102647; pagina di Godot sugli shader spaziali (il testo utile non si è caricato: usato il sorgente).
