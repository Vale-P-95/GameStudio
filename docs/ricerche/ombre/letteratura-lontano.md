# Ombre a media e lunga distanza, chiome e macchie di sole (letteratura + proposte, 25/12/2026)
Segni: **[L]** letto (via estratto automatico della pagina, formule da ricontrollare sull'originale), **[V]** solo visto (titolo/abstract), **[N]** derivazione nostra, **[M]** misurato qui con script numerico CPU, non in gioco. Nessun ms sulla GTX 1660 è misurato.

## In breve (ordine consigliato)
1. **Correggere `horizon_*`**: due piani di lembo solare al posto di "quota + distanza", interpolazione delle quote e non dell'ombra, lista chiome sbagliata (i cedri sono "solidi").
2. **Far ricevere l'ombra a tutto**: uniform globali negli shader nostri (foglie, erba, corteccia, pietra, world). Senza questo la tavola resta piatta: il guadagno visivo maggiore è qui.
3. **Chiome per profondità ottica** (tau), sia per l'ombra a terra sia per l'auto-ombra: un lato chiaro e uno viola-blu leggibili da lontano.
4. **Macchie di sole** come immagini del disco solare, media bloccata sulla trasmissione della chioma.
5. Cascate scorrevoli: solo con motore modificato; la mappa in pianta è già la nostra cache.

## 1. Che cosa dicono le fonti
| Tecnica | Idea utile | Costo pubblicato | Trappola |
|---|---|---|---|
| Timonen e Westerholm 2010, *Scalable Height Field Self-Shadowing* [L] | passate per linee parallele con pila = guscio convesso: O(1) ammortizzato per cella invece di O(N) | 0,30 ms per direzione, 1024², GTX 280 (+0,35 illuminazione) | una sola quota per cella; implementazione in parte CUDA |
| *Optimally Fast Soft Shadows on Curved Terrain* (arXiv 2005.06671) [L] | minimo dello scarto raggio-terreno scendendo una piramide di massimi; penombra = segmento circolare del disco | 5,4 ms contro 18,2 (100 passi fissi), 1080p, GTX 970M | la discesa "canonica" fa strisce: servono fino a 3 texel per livello; errore ai livelli grossi |
| Ambient Aperture Lighting [L] | visibilità come calotta, intersecata col disco del sole; `smoothstep` al posto dell'integrale | 39 fps contro 22 (esatta), X800, 1024x768 | visibilità statica e contigua: non per chiome |
| *High-Quality Shadows for Streaming Terrain* 2015 [L] | vicino a raggi, lontano mappa binaria precalcolata, circa 3 bit/campione per un giorno intero | fotogramma < 20 ms, 1080p, GTX Titan | poche posizioni del sole = salti; nessuna penombra |
| PCSS (NVIDIA) [L] | `w = (dR - dB)·wLuce/dB`; ricerca occlusori + PCF | 36+64 letture, circa 75 fps a 640x480, 7800 GTX | presume piani paralleli; col sole `dB` è infinito: usare `w = (dR-dB)·2·tan(0,265°)` [N] |
| Insomniac, cascate scorrevoli 2012 [L] | sposta la mappa statica di texel interi, somma lo scarto di profondità, ridisegna solo le strisce nuove, poi i mobili | niente ms; evita circa il 70% della geometria statica | bordo a 1,0, clamp near/far; **vale a sole fermo** |
| Cyberpunk 2077, 2021 [L] | fino a 4 livelli lontani, ognuno 4x il precedente, a pezzi su più fotogrammi, refresh di alcuni secondi | nessun ms nell'estratto | raccolta delle mesh non spalmabile; spreco nella scelta a intervalli |
| Fortnite VSM [L] | col sole mobile hanno **rinunciato alla cache**; il vento invalida le pagine; proxy d'ombra per alberi | solo un caso: 1,56 -> 1,08 ms (luci) | la nostra giornata è di 24 minuti (0,25°/s): stesso problema |
| AMD *Optimizing Terrain Shadows* [L] | saltare i riquadri di terreno tutti rivolti al sole | circa -50% geometria, niente ms | serve curvatura min/max per riquadro |
| Ghost of Tsushima, Patry 2021 [L] | atlante d'ombra lontana 128² per tile, per riaccendere le sonde | ombra circa 16% del costo sonde | insufficiente per interni |
| Soler e Sillion 1998 [L] | ombra = maschera occlusore **convoluta** con la sorgente; strati combinati | 170 ms a 256² (Onyx2) | errore massimo S/4 combinando 2 strati |
| Keating e Max 1999 [V] | penombra degli alberi filtrando immagini di profondità a più strati, raggio secondo la distanza | non letto | la convoluzione rende male l'auto-ombra |
| GPU Gems 3 cap. 4 [L] | cascate a 1/2/4 fotogrammi; punto di lettura spostato per dare volume alle foglie | non dato | schede di foglie: auto-ombra a lame |
| Boulanger, tesi [L in parte] | trasparenza `exp(-tau·rho·L)`; ombra netta vicino al tronco, morbida lontano | 100 alberi a 27 fps (GPU d'epoca) | capitolo con le formule delle foglie non raggiunto |
| Holdrege; CSULB [L] | macchie = immagini del sole, 1/108 della distanza, tonde solo su un piano perpendicolare, si sommano e ballano col vento | - | - |

## 2. Difetti trovati in `src/rendering/horizon_*` (letti nel codice)
- **Cedri, aceri, tigli, betulle, cachi non sono in `HorizonShadows.CROWNS`**: finiscono nel canale solido fino a terra (nessuna aria sotto). E `contains` prende parole intruse (`oak` in "cloak", `pine` in "spine"). Usare un metadato/gruppo messo da `TreeLibrary.build()`.
- **Doppia immagine col sole basso.** L'estremo dell'ombra di un albero alto h si muove di `h·dθ/sin²e`: con h = 10 m e dθ = 0,25° fa **5,7 m a 5°**, 0,75 m a 14°. `hs_lit` fonde due *risultati* (due ombre a metà). Interpolare invece le **quote**: un solo bordo che scorre, e un solo calcolo finale.
- **Penombra legata all'occlusore di massima quota** (`solid_d`): dove cambia l'occlusore la larghezza salta. Errore medio della visibilità su orizzonti 1D casuali [M]: oggi **0,088** (5°) e 0,083 (14°); con i due lembi (§3) **0,010** e 0,012. Parte del divario è voluta: 0,012 è 2,6 volte il valore fisico 0,00465 e c'è il minimo di 0,3 m. Restano casi peggiori fino a 0,6-0,7 quando due occlusori lontani tra loro toccano ciascuno un lembo.
- **Intervallo chioma con sentinelle (-4, 500) letto in bilineare**: tra cella piena e vuota la base diventa circa 250 m, l'ombra perde fino a una cella e il bordo segue la griglia. Più chiome in fila diventano una sola; opacità fissa 0,96 per un cespuglio come per un bosco.
- **`filter_nearest` + mip di massimo/minimo** per le chiome: da lontano gonfiano. Per la densità serve la **media**, non il massimo.
- **Riceve solo il terreno.** `storybook_leaves` ha già `light()` nostra, ma non legge la mappa.
- **Tre toni**: il terreno passa `lit` in due `smoothstep` (0,08-0,34 e 0,46-0,82): la penombra fisica viene ristretta e quantizzata. Vale per macchie e chiome: tarare **dopo** la rampa, non sul valore lineare.
- Da mantenere: ombre relative al suolo, riga a strisce, anello di tre mappe, fusione per distanza dell'occlusore.

## 3. Penombra dai due lembi del sole [N]
Con `a = 0,00465 rad` (raggio solare; stilizzato fino a 0,010), nella stessa marcia, per ogni cella:
`U = max_d(g(d) - d·tan(e+a)) - h0` (sotto: buio pieno), `L = max_d(g(d) - d·tan(max(e-a,0))) - h0` (sopra: sole pieno).
Un punto ad altezza `y` sul suolo ha `x = clamp(2(y-U)/(L-U) - 1, -1, 1)` e `V(x) = 1/2 + (x·sqrt(1-x²) + asin x)/PI`.
`smoothstep` sbaglia V al più di 0,039 [M]: va bene così. Per un occlusore solo, `L-U ≈ 2a·d/cos²e`, quindi la distanza si ricava e `solid_d` libera un canale.
Larghezza fisica della penombra a terra (occlusore a 100 m) [M]: **10,7 m a 5°**, 7,7 a 7°, 4,0 a 14°, 2,1 a 30°. È il segno visivo da ottenere: bordo netto al piede, molto largo in punta.
```
for d:  g = solid(d, mip)                      // stesse letture di oggi, una sottrazione in più
        U = max(U, g - d*tan_hi - h0);  L = max(L, g - d*tan_lo - h0)
uscita anticipata su L (non su U), altrimenti la penombra si tronca
shader: U = mix(U_old, U_new, blend); L = mix(...); vis = smoothstep(U, max(L, U+0.3), agl)
```
Trappole: a sole sotto 0,3° `e-a` è negativo (fermare a 0 e sfumare); non sfumare con la nebbia due volte; la luna usa lo stesso raggio ma forza minore.
Se il compute pesa: guscio convesso per linee (Timonen), una passata per direzione. Prima misurare la marcia attuale: gira solo durante gli aggiornamenti.

## 4. Chiome a profondità ottica
`T = exp(-tau)`, `tau = somma(k·rho·ds)`, `k ≈ 0,5` (foglie orientate a caso), `rho` = area fogliare/volume (m²/m³), `ds = passo/cos e`.
**Ombra a terra.** Nel compute, per 3 quote di ricevente (0,3; 3; 9 m) sommare il tratto dentro ogni chioma; lo shader interpola in quota. Più alberi in fila si sommano da soli, il vuoto sotto le chiome resta.
```
ds = stride/cos_e
for q in {0.3, 3, 9}:  y = h0 + q + d*tan_e
    dentro = clamp((min(top, y+m) - max(base, y-m))/(2m), 0, 1)   // m = mezza cella: bordo morbido
    tau[q] += 0.5 * rho(cella, mip medio) * dentro * ds
dist += incremento di tau[0.3] * d        // distanza media pesata, per il raggio delle macchie
esce: tex A = (U, L, tau0, tau1)   tex B (RG16F) = (tau2, dist/tau0)
```
Serve `rho` nel campo: `HorizonField.stamp` conosce la mesh, quindi area foglie (con alfa medio)/volume chioma, ripartita per cella. Tronco: disco solido stretto, oggi scartato sotto 1,2 m.
**Auto-ombra.** Prototipo: ellissoide in spazio locale, centro c, semiassi r. `p' = (p-c)/r; l' = l/r; A = l'·l'; b = p'·l'; C = p'·p' - 1; t = (-b + sqrt(max(b² - A·C, 0)))/A; tau = 0,5·rho·t` (t in metri verso il sole).
Definitivo [N]: precalcolare in Blender, per vertice, `tau(w) ≈ c0 + c1·w` (4 numeri in CUSTOM0, 26 direzioni di raggi sulla chioma vera, minimi quadrati). Copre chiome non ellittiche; costa un prodotto scalare. **Trappola**: i blocchi lontani fondono più alberi, quindi `MODEL_MATRIX` non è più l'albero: ruotare `c1` quando si fonde. Oggi `v_open` è la versione senza direzione: dà lo stesso buio da ogni lato.
```
tau_self = max(0, c0 + dot(c1, L_locale)) * densita_specie
T_self   = mix(0.12, 1.0, exp(-tau_self))          // fondo: luce diffusa tra foglie
vicino:  att = ATTENUATION                         // l'ombra vera dei rami
lontano: att = T_self * V_solidi * T_altri_alberi
lit = (facing*0.62+0.38) * mix(0.18, 1.0, mix(att_vicino, att_lontano, view_w))
```
Non leggere la `tau` in pianta della cella dell'albero stesso (doppio conteggio): partire dall'uscita dell'ellissoide, come oggi `skip`, ma con la lunghezza vera invece di 7 m fissi.
Da vicino moltiplicare solo un 30-40% di `T_self`: dà massa alle schede senza spegnere le foglie.

## 5. Macchie di sole sotto le chiome
**Fisica.** Foro più piccolo di `D = s/108` (s = quota chioma/sin e) → disco tondo sfocato, picco `min(1,(foro/D)²)`; foro più grande → la sua forma, orlo largo D. A terra ellisse `D x D/sin e`. Chioma a 8 m [M]: 9x10 cm a 60°, **15x30 cm a 30°**, 31x127 cm a 14°, 0,6x5 m a 7°. Quindi col sole molto basso le macchie **non esistono** più: resta un'ombra uniforme e larga; forzarle suona falso.
**Perché oggi non si vedono.** L'ombra viene da schede di foglie del LOD1, con PCF a raggio fisso in texel: o lame nette o grigio uniforme, mai dischi. A circa 100 px/m (10 m, QHD) un disco da 15 cm vale 15 px: si legge. Oltre 50-60 m sono 2-3 px: passare alla sola media T.
**Contano i ciuffi.** Foglie casuali contro raggruppate, disco 30 cm, stessa area fogliare [M]: contrasto (dev. std) 0,14 contro 0,28 (LAI 0,8), 0,09 contro 0,21 (LAI 1,6). Senza raggruppamento le macchie spariscono nella media.
**Metodo proposto [N]**: dischi analitici su griglia fissa nel piano della chioma, nessuna texture, media bloccata su T.
```
s    = (y_c - p.y)/S.y ;  q = p.xz + S.xz*s           // dove il raggio buca lo strato; S verso il sole
q   += vento(y_c, strato)*0.05..0.15                    // stesso wind_field delle foglie
R    = 0.5*stile*s/108 ;  az = normalize(S.xz)          // stile 1.5-2.5: leggibile, "dipinto"
for 9 celle attorno a q (lato >= 1.5*R/sin_e):  c = centro con hash;  a = area foro con hash
    v = q - c;  r = length(vec2(dot(v,az)*sin_e, dot(v,perp(az))))
    somma += a * (1 - smoothstep(R*0.8, R*1.05, r))      // orlo: aumentarlo con fwidth
ciuffi = rumore a bassa frequenza (1-3 m), media 1
macchie = somma/media_attesa * ciuffi
lit_chioma = clamp(T * mix(1, macchie, forza), 0, 1)
forza = f(T: 0 a T<0.03 e T>0.9) * f(distanza 35-60 m) * smoothstep(8°, 18°, e)
```
Due strati a quote diverse (0,6 e 0,9 dell'altezza), mescolati, danno parallasse quando il sole o il vento si muovono. Poiché `q` è costante lungo il raggio, la stessa macchia sale su tronchi, muri e personaggi: è ciò che la rende credibile e tridimensionale.
**Trappole**
- Non proiettare il disegno su assi perpendicolari al sole con origine nel mondo: ruotando di 0,25°/s, a 500 m scorre di circa 2 m/s. Con `q` si muove solo di `s·dθ`, circa 4-7 cm/s, come nel vero.
- Doppio buio: dentro le cascate c'è già l'ombra delle foglie. Prova A/B: dentro 35 m chiome in cascata; oppure solo tronco e rami grossi in cascata e foglie da `T·macchie`. La seconda toglie anche il disegno con alfa delle foglie ed è facile: `TreeLibrary._add_shadow` crea già un nodo `Shadow` SHADOWS_ONLY separato, basta cambiarne la mesh.
- Il clamp a 1 abbassa la media: ricalibrare `media_attesa`, o l'ombra lontana cambia tono nella dissolvenza.
- Colore: macchia calda, resto viola-blu dalla rampa; niente verde uniforme sul suolo.
- Costo: 9-18 hash per pixel solo dove `0,03 < T < 0,9` e vicino; da misurare. Con 1 strato si dimezza.

## 6. Come farlo ricevere a tutti
- **A (consigliata)**: uniform globali con le due texture, come già fa `contact_shade_map` in `contact_shadows.gd`; include unico in `storybook_leaves/_vegetation/_bark/_grass/_world/_stone`, terreno. Erba: leggere nel vertice alla base del ciuffo. Resta fuori `StandardMaterial3D`.
- **B (prova da mezza giornata)**: "foglio proxy" SHADOWS_ONLY ricavato dal campo a celle di 4 m (131 mila triangoli per foglio; solidi + sopra/sotto chiome), 1-3 draw, nelle cascate lontane di Godot: lo ricevono **tutti** i materiali. Rischi: auto-ombra del foglio sul terreno (abbassarlo e bias), va escluso vicino alla camera, atlante grossolano, penombra non fisica. Buono come rete per i glb importati.
- Cascate in cache: Godot ridisegna le direzionali a ogni fotogramma; servirebbe compilare il motore, e col sole mobile la cache rende poco (vedi Fortnite). Non farlo ora.

## 7. Prove di accettazione
Tavole a 5°, 14°, 30°, 60° in terre vere, altezza occhi e panorama, tecnica spenta/accesa: (1) punta dell'ombra visibilmente più morbida del piede; (2) lato in ombra delle chiome a 150 m distinguibile a schermo intero e in miniatura; (3) sotto un albero a 30°-60° dischi tondi/ellittici, che salgono sul personaggio; (4) media del suolo invariata entro il 3% nella fascia 35-60 m; (5) sole in moto a 5° senza doppio bordo; (6) ms sulla 1660, passata per passata, prima di accendere.

## 8. Fonti e licenze
Letti: [arXiv 2005.06671](https://arxiv.org/pdf/2005.06671) · [Timonen, tesi](https://www.doria.fi/bitstream/10024/95729/2/timonen_ville.pdf) (parziale) e [abstract](https://diglib.eg.org/handle/10.2312/CGF.v29i2pp723-731) · [Aperture](https://cse.hkust.edu.hk/~psander/docs/aperture.pdf) · [Streaming terrain](https://diglib7.eg.org/bitstream/handle/10.2312/egsh.20151014.057-060/057-060.pdf?sequence=1) · [PCSS](https://developer.download.nvidia.com/shaderlibrary/docs/shadow_PCSS.pdf) · [Insomniac](https://advances.realtimerendering.com/s2012/insomniac/Acton-CSM_Scrolling(Siggraph2012).pdf) · [Cyberpunk](https://history.siggraph.org/wp-content/uploads/2022/06/2021-Talks-Dybisz_Shadows-Optimizations-in-Cyberpunk-2077.pdf) · [Fortnite](https://www.unrealengine.com/en-US/tech-blog/virtual-shadow-maps-in-fortnite-battle-royale-chapter-4) · [AMD](https://gpuopen.com/learn/optimizing-terrain-shadows/) · [Patry](https://advances.realtimerendering.com/s2021/jpatry_advances2021/index.html) · [Soler-Sillion](https://www.graphicon.ru/oldgr/library/siggraph/98/papers/soler/soler.pdf) · [GPU Gems 3 cap. 4](https://developer.nvidia.com/gpugems/GPUGems3/gpugems3_ch04.html) · [Boulanger](https://core.ac.uk/download/236256462.pdf) (parziale) · [Holdrege](https://natureinstitute.org/in-context-48/henrike-holdrege/shadows-and-the-sun) · [CSULB](https://home.csulb.edu/~gpickett/PS112/thexp7A.pdf).
Solo visti: [Keating-Max](https://link.springer.com/chapter/10.1007/978-3-7091-6809-7_18), [Max, Illumination Under Trees](https://www.osti.gov/biblio/15002970), [Moore, Far Cry 5 GDC 2018](https://gdcvault.com/play/1025261/contactUs). Non raggiunti: Decima 2017, Hegeman (AO per alberi). **Attenzione**: il README del prototipo cita Far Cry 5 a memoria; le slide SIGGRAPH 2018 di Far Cry 5 lette qui non descrivono ombre lunghe da campo di altezze: citazione ancora da verificare.
Licenze: nessun codice copiato; articoli e slide sono sotto diritto d'autore (si usano le idee, non testi o listati); il post AMD non dichiara licenza di codice. Le formule qui sono geometria o derivazioni nostre. Beer-Lambert con k = 0,5 è conoscenza generale, non verificata su una fonte letta. Brevetti non controllati.
