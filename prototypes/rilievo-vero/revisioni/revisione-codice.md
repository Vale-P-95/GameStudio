# Revisione indipendente del codice e del costo (25/12/2026)

Base: sorgenti Godot `4.7.2-stable` (scaricati, righe citate), specifica Vulkan, tre prove mie (scena da 640×360; anello in creta a 1280×720; compressione delle mappe).
**Nessun millisecondo è misurato**: le stime hanno le ipotesi scritte. Riletti anche i file di `gioco/` arrivati durante la revisione (stato delle 02:25).

Etichette: **[P]** provato da me, **[S]** letto nei sorgenti o nella specifica, **[D]** dedotto dal codice, da provare sulla scheda vera.

## 1. Difetti, in ordine di gravità

### Gravi
1. **[P][S] `RELIEF_EDGE` e `RELIEF_SHELL` finiscono nella passata trasparente.** `pixel/relief_surface.gdshaderinc:257-259` + `pixel/materiale.gd:21`.
   `ALPHA_ANTIALIASING_EDGE` rende vero `uses_alpha_pass()` (`scene_shader_forward_clustered.h`), e il colore si disegna dopo il cielo, da lontano a vicino.
   - Chi legge `hint_screen_texture` (nel gioco `hearth_haze.gdshader`, `howl_ring.gdshader`) **vede il cielo al posto del muro**: provato, un riquadro di foschia davanti al muro diventa un buco azzurro; con il solo `ALPHA_SCISSOR_THRESHOLD` no.
   - L'ordine è per centro dell'oggetto: una nebbia davanti all'estremità lontana di un muro lungo **sparisce**, dipinta sopra dal muro. Provato.
   - Correzione: `discard` (o scissor senza `ALPHA_ANTIALIASING_EDGE` e senza `alpha_to_coverage`): resta opaco, con test di profondità EQUAL. Si perde il livello intermedio sul bordo. `render_priority = -128` cura solo l'ordine, non la texture dello schermo.
   - La variante degli edifici in `gioco/edifici/kit_surface_relief.gdshader` è opaca e non ha il difetto.
2. **[D] Terreno del prototipo sotto l'anello tolto anche dalle ombre.** `suolo/plain.gdshader:16-21` abbassa di 3 m o manda a NaN i vertici in ogni passata, e l'anello non proietta: entro 32 m dossi e rive non fanno più ombra. La prova su terreno quasi piano non può vederlo.
   Correzione: con `IN_SHADOW_PASS` abbassare solo di circa 0,4 m. **Già corretto** in `gioco/suolo/terrain_relief.gd:154`.
3. **[P] Riquadri dell'anello troppo bassi.** `suolo/ring.gd:8` (`TALL = 8`): nelle Pianure il 20,9% dei punti ha un dislivello oltre 8 m entro 32 m (10,1% entro 16 m). Il pezzo viene scartato dall'inquadratura e resta il buco. **Già corretto** in `terrain_relief.gd:213` (altezza più metà pezzo): regge fino a 45° di pendenza.
4. **[D] `LIGHT_VERTEX` spostato fino a circa 0,8 m.** `pixel/relief_surface.gdshaderinc:254`, uguale in `kit_surface_relief.gdshader:293`: `(under + 0,01) / 0,15` quando il sole è radente o dietro.
   Nei sorgenti (`scene_forward_clustered.glsl:1366-1375`) quel punto sostituisce `vertex` per **tutto**: lampade, `VIEW` in `light()`, nebbia, decalcomanie, scelta della cascata. Le lanterne vicino ai muri illuminano dal punto sbagliato.
   Correzione: spostare solo se `dot(sun, mesh_n) > 0,15`, massimo `2 × profondità`, altrimenti usare il punto trovato.
5. **[D] NaN possibili sulla scheda vera.**
   - `relief_surface.gdshaderinc:147`: `1.0 / dot(px, a)` senza protezione (`relief_gradients` ce l'ha). Su quad di taglio diventa infinito; un NaN nel colore passa al bagliore e allo storico di FSR 2 e SplitShading.
   - `luce/relief_light.gdshaderinc:38`: `atan(0, 0)`, indefinito in GLSL, con luce perpendicolare a una faccia piana. Correzione: sommare 1e-5 a `dir.x`.
   - `luce/light_pbr.gdshaderinc:25`: ruvidità 0 e `nl = 0` danno 0/0. Correzione: `max(ROUGHNESS, 0.03)`.

### Medi
6. **[D] Derivate dentro un ramo che cambia da pixel a pixel.** `relief_surface.gdshaderinc:142-149` (`fade > 0`): valore indefinito in GLSL. Lavapipe le calcola bene, NVIDIA può dare rumore sulla fascia dove il rilievo si spegne. Portare `dFdx/dFdy` di `VERTEX` ed `edge_m` prima dell'`if`. Le righe 121-122 sono innocue (condizione costante sul triangolo). I cicli usano già `textureLod`: corretti.
7. **[S] La polarizzazione dei mip vale anche per `textureLod`.** Vulkan: `λ' = λ_base + sampler.bias`, anche con LOD esplicito. SplitShading mette −1 (`split_shading.gd:48`), FSR 2 circa −0,6 o meno. L'anello legge quindi, **nel vertice**, altezze più fini del passo della mesh (`suolo/ground.gdshaderinc:65,70`, `relief_ground.gdshaderinc:124`): punte e tremolio. Aggiungere la correzione al LOD del vertice con un uniform. Nessuna fessura: le griglie sbagliano insieme.
8. **[S] `AO` annullata da SkyShade.** L'ambiente è `ambiente × AO × (1 − ssil.a) + ssil × albedo`: con `sky_share` 0,7 il 70% ignora `AO`. Scrivono in `AO`: `ring.gdshader:43`, `relief_surface:241`, `carved.gdshader:48`. Usare `RELIEF_SETUP` di `luce/`, che mette l'occlusione nell'albedo.
9. **[D] Pezzi scalati.** `relief_surface:63-66`: il gradiente delle UV si moltiplica per la scala, va invece diviso; anche `CUSTOM0` resta in metri del modello. Con scala 1,2 la parallasse sbaglia del 44%. Dividere per il quadrato della scala.
10. **[D] `own_sun` usa un solo `sun_dir` per materiale** (`relief_surface:25,246`), applicato a ogni luce direzionale: alba e tramonto con sole e luna sbagliano, e ogni materiale va aggiornato. Calcolarlo in `light()` con `LIGHT`.
11. **[D] Le impronte.** `footprint_at()` calcola `dFdx(spot)`. Con il punto della marcia le derivate saltano ai bordi dei sassi: passare le derivate della mesh e il punto trovato. L'impronta non abbassa il rilievo.
12. **[P] Erba e piedi.** Il rilievo si scosta dal suolo liscio (1°/99° percentile, massimo): paglia −2,3/+7,4 (8,7) cm, solchi −7,9/+4,8 (7,0), sentiero −3,3/+1,6, ciottoli −4,3/+0,8. Su paglia e solchi i piedi affondano fino a 7-9 cm, e l'erba parte sotto o sopra. Alzare `LEVEL` della paglia, 4-6 cm di profondità, oppure leggere la stessa altezza per piedi ed erba.
13. **[D] Buchi del terreno e bordi della mappa.** `ground.gdshaderinc:35-38` non legge il bit "buco" né le regioni; `texelFetch` fuori mappa è indefinito. Il buco è già trattato in `relief_ground.gdshaderinc:73`.

### Lievi
14. `ground.gdshaderinc:68`: soglia fissa −0,14 m; fra paglia (cima +8,7 cm) e solchi (fondo −7,9 cm) il secondo materiale entra con uno scalino fino a circa 2,6 cm. Usare `massimo del secondo − minimo del primo`.
15. Cambio di qualità: `relief_on`, `horizon_on`, `march_steps` sono uniform. A 0 restano la mesh fitta e, nei muri, le letture degli orizzonti. Alla qualità bassa serve un altro shader e l'anello rimosso.
16. Shader composti a gioco avviato (`materiale.gd:24`, `terrain_relief.gd:37`): compilazione al primo uso, cioè uno scatto. Preparare i materiali al caricamento.
17. Soglia di dissolvenza dei muri in pixel di `VIEWPORT_SIZE`: con SplitShading (mezzo lato) il rilievo si spegne a metà distanza.
18. `carved_mesh.gd:72`: verso della tangente sempre +1, quindi niente UV specchiate. Il limite è scritto nel README.

## 2. Che cosa ho cercato di smentire e regge
- **Ombre dei muri tagliati:** `casts_shadows()` risulterebbe falso, ma `material_casts_shadows()` torna comunque vero: l'ombra c'è, e si vede in `corner_4_on.png`.
- **Marcia doppia con ritaglio:** vero. In prepass resta solo ciò che serve all'alfa. Senza `discard`, e senza passata delle normali, la prepass non ha uscite e il driver toglie il pixel shader.
- **Passata delle normali:** SSAO, SSR, SDFGI o `hint_normal_roughness_texture` raddoppierebbero tutta la marcia dell'anello. Oggi in `src/` nessuno la chiede; SkyShade accende l'SSAO **dopo** la scelta della passata.
- **Vettori di movimento:** corretti. L'indirizzo del vertice è fermo nel mondo e il nuovo `target` vale per entrambe le posizioni; `custom_aabb` non segna l'oggetto come mosso.
- **EQUAL fra prepass e colore:** sicuro, `invariant gl_Position` è dichiarato (riga 185).
- **`custom_aabb` a ogni fotogramma:** 24 aggiornamenti dell'albero, trascurabile con ombre spente.
- **`IN_SHADOW_PASS`:** esiste e funziona in vertice e pixel (`shader_types.cpp:83`).
- **Non usare `shadow_mesh` più grossa:** vero, serve anche alla prepass (righe 4228-4250).
- **Uniform array:** `vec4 relief_layer[32]` = 512 byte in std140, corretto. Un `float[32]` costerebbe uguale.
- **Varying scritti in `fragment()`:** ammessi e senza interpolazione.
- **Precisione:** passo 1/64 m esatto; a 768 m dal centro la posizione ha 0,06 mm di risoluzione. Bene per le terre di oggi (massimo 1536 m).

## 3. Letture e campionatori

| Shader | letture medie per pixel | caso peggiore possibile | texture |
|---|---|---|---|
| anello | 5,1 passi (circa 6,6 letture trilineari), 1-2 finali, **16 `texelFetch` per la normale**, 1 quota, 4-8 anisotrope | 16 passi × 2 materiali = 32, +2 +17 +8 | 7 |
| anello nel gioco | 8 `texelFetch`, 1-8 altezze per la miscela, circa 5-7 di marcia, 2 orizzonti, **più** il materiale Terrain3D | 8 + 8 + 14 + 2 + materiale | +3 |
| muro/tetto (`EDGE`) | 4,3-5,3 per passata **× 2**, più 4 anisotrope | visto 44 per passata (88), teorico 50 per passata | 5 |
| piano senza taglio | 4,1 + 4 anisotrope | visto 26 | 5 |
| scolpito | 4 anisotrope | 4 | 4 |

Pixel che marciano, dalle immagini `*_reads.png`: 38-57% a distanza normale, fino all'87-92% da vicino; 95° percentile 6-14.

## 4. Triangoli e quad overdraw
Anello: 155.648 triangoli e circa 81 mila vertici, inviati in prepass e colore = **311 mila**; ombre 0 (620 mila con le ombre accese, dal README). Il piano di prova manda 520 mila triangoli alle 4 cascate.

Pixel ombreggiati entro 14 m, calcolati rasterizzando l'anello su terreno piatto dalla camera di gioco (corsie = pixel compresi gli aiutanti dei quad 2×2):

| Mesh | triangoli | QHD MSAA 2x: corsie | contro griglia da 1 m | SplitShading (720p, 4x) | contro griglia da 1 m |
|---|---|---|---|---|---|
| 1 m | - | 2,38 M | 1,00 | 0,63 M | 1,00 |
| **1,56 cm, metà = 64 (scelta)** | 155.648 | 3,95 M | **1,66** | 1,65 M | **2,6** |
| 1,56 cm, metà = 32 | 38.912 | 3,14 M | 1,32 | 1,11 M | 1,8 |
| 3,1 cm, metà = 48 | 73.728 | 3,48 M | 1,46 | 1,33 M | 2,1 |

Il costo nascosto è questo: **tutto** il materiale del terreno si paga 1,3-1,7 volte nella zona vicina, e SplitShading perde buona parte del vantaggio. Il solo passo da 3,1 cm con metà 64 cambia poco (3,82 M): conta il numero di celle, non il passo.

Prova con metà = 32 (creta, errore medio sull'immagine intera): camera di gioco 6,2 → 6,7, radente 4,8 → 5,6; il 4-6% dei pixel cambia oltre 16/255, quasi solo oltre 10 m, perché anche la dissolvenza si accorcia (9,6-13 m).

## 5. Memoria video

| Voce | giusto | come è oggi nei prototipi |
|---|---|---|
| Altezza 1024 con mip | BC4 0,67 MiB | R8 1,33; RG16F 5,33 (il canale dei coni è inutile: coni scartati) |
| Due orizzonti 1024 | BC7 2,67 MiB | RGBA8 10,7 |
| **Per materiale** | **3,3 MiB** | 12-16 |
| Suolo Pianure (5 strati) | 17 MiB (più 53 di colore e normale 2048, se non sostituiscono quelli attuali) | 60 |
| Atlante edifici, mappe a 2048 | 13,3 MiB ciascuno, 27 i due | 53 ciascuno |
| Muri, tetti, roccia (8 materiali) | 27 MiB | 100-130 |
| Anello | 3 MiB | uguale |
| Kit scolpito | circa 1 MB a pezzo, 30-40 per 30 pezzi | uguale |

Totale ragionevole **75-120 MiB per terra** oltre a oggi (esclusi colore e normale nuovi). Da sommare alla memoria del suolo (680 MB) se si accende.

Compressione provata su ciottoli e sentiero:
- **BC4 altezza:** errore medio 1,1 livelli, massimo 13 (0,3 mm e 3 mm su 6 cm). Buona.
- **BC7 orizzonti:** medio 3 livelli (0,65-0,77° sull'angolo), 8% dei valori oltre 8 livelli, massimo 214. Accettabile con penombra da 1,7° in su: guardare i picchi.
- **BC3**, cioè l'importazione predefinita senza "alta qualità": 1,1-1,2°, 13-16% oltre 8 livelli. Da evitare.
- `Image.compress()` a gioco avviato (`ground_layers.gd:61`) va sostituita con texture importate; la normale in BC1/BC3 perde precisione.

## 6. Stima in ms (GTX 1660 Super, QHD, MSAA 2x)
Ipotesi: 157 miliardi di letture bilineari/s teoriche, usate al 40%; trilineare = 2, anisotropa ×4 sul suolo = 4 in media; 2,5 TFLOP utili; 1-1,5 miliardi di triangoli/s; 70% del suolo libero da erba e oggetti; terreno attuale 5-6 ms in 1080p (misura in `docs/tech/`). Letture e calcolo in parte si sovrappongono. Margine: fattore 2.

| Voce | caso medio | caso peggiore |
|---|---|---|
| Anello: vertici e triangoli (due passate) | 0,25-0,4 | 0,5 |
| Anello: marcia e orizzonti | 1,1-2,1 | 3,0 |
| Anello: materiale del terreno ripagato per i quad (+66% da vicino) | 1,5-3 | 4 |
| **Suolo in tutto** | **3-5** | **7** |
| Muri/tetti `EDGE` (20% dello schermo; 60% da vicino) | 0,3-0,6 | 0,8-1,8 |
| Scolpito, 10 pezzi con ombre | 0,6-1,1 | 1,5 |
| Ombre dell'anello, se accese | +0,5-0,7 | 1 |

Il README di `pixel/` (0,3-0,7 ms) è credibile a distanza normale e ottimista da vicino. Quello di `suolo/` ha ragione che il rischio è nel pixel, ma non conta i quad. **Così com'è, il suolo non entra nel budget di oggi.**

## 7. I tre risparmi più grandi
1. **Meno celle e un pixel più leggero sull'anello** (stima 1,5-2,5 ms). Metà = 48, poi 32, tenendo la marcia: −12% / −21% di corsie in QHD, −19% / −33% con SplitShading. Metà 32 cambia un po' il fondo, oltre 10 m: provare prima 48. Nello stesso passaggio dare all'anello la sola strada "un materiale" dove la quota dominante supera 0,95, senza rifare la miscela di Terrain3D.
2. **Non calcolare due volte la stessa cosa** (0,5-1 ms). Nel prototipo la normale liscia costa 16 `texelFetch` per pixel: calcolarla nel vertice. Nel gioco `material_relief()` rilegge altezze, controllo e anti-ripetizione che `fragment()` di Terrain3D legge poco dopo: riusare quei valori. Immagine uguale.
3. **Orizzonti e ritaglio solo dove servono** (0,4-0,8 ms). Orizzonti con `filter_linear_mipmap` senza anisotropia (sono già sfumati per mip; il kit lo fa già) e spenti dove la forza è 0. `EDGE` solo su una striscia di 15-20 cm lungo i lati liberi e materiale opaco senza `discard` all'interno: la marcia in prepass sparisce da circa l'80% dei pixel del muro.

## 8. Per `src/`: che cosa manca agli standard
- Il codice va riscritto, non spostato (`.claude/rules/prototype-code.md`); `src/` non può includere file da `prototypes/`.
- Valori in una risorsa (`.tres`) per terra: profondità, livello, raggio, passi, penombra. Oggi sono costanti in `ring.gd`, `land.gd`, `materiale.gd`, `terrain_relief.gd`.
- Commenti di documentazione sulle API pubbliche (`build`, `follow`, `border`, `reach`), tipi al posto dei `Dictionary` dei pezzi, terreno e sole iniettati invece di `find_children`.
- Test unitari facili: `border()` su metri interi, conteggio dei triangoli, cella e scatto, `bordi.gd` (distanze e gradienti), sostituzioni del codice di Terrain3D (devono fallire se il plugin cambia), riquadri su pendio.
- Una decisione scritta (ADR): anello, passata trasparente vietata per i muri, formati delle texture. Schermate in `production/qa/evidence/`.

## 9. Da misurare sul PC
1. Anello in QHD: spento, solo mesh, mesh + marcia, tutto; metà 64 / 48 / 32; con SplitShading, MSAA 2x e FSR 2. Leggere a parte prepass e opaco.
2. Muro con `EDGE`, con `discard`, piatto: a 1,5 e 4 m.
3. Dieci pezzi scolpiti contro dieci piatti, con ombre.
4. Fascia di dissolvenza dei muri, sole allo zenit e quad di taglio: cercare punti neri o tremolanti che lavapipe non mostra.
5. Camminata con SplitShading: tremolio della mesh dovuto alla polarizzazione dei mip.
6. Primo uso dei materiali (scatto di compilazione) e memoria video vera.
