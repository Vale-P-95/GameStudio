# Material Maker e superfici stilizzate dipinte a mano: ricerca su YouTube (26/12/2026)

Niente installato, niente scaricato, repository non modificato. **Nessuna delle tre tecniche è stata provata**: gli effetti attesi sono stime mie.

## Conteggi

- Ricerche su YouTube: **32** (WebSearch: 0).
- Video aperti: **6**. Con fotogrammi guardati: **6** (7 fotogrammi utili). Con trascrizione letta: **5** (in 3 casi non fino in fondo).
- Browser: scheda nascosta, quindi alcune schermate uscivano grigie; pubblicità saltate, audio spento.

## Ricerche fatte

1. material maker stylized hand painted texture tutorial
2. material maker stylized stone tutorial
3. material maker Minipoly custom node stylized
4. substance designer stylized roof tiles 2025
5. stylized hand painted rock texture substance designer 2026 breakdown
6. 手描き風 テクスチャ Substance Designer 石 スタイライズ
7. 卡通手绘风格 Substance Designer 石头 教程
8. 스타일라이즈 서브스턴스 디자이너 돌 텍스처 튜토리얼
9. stylized wood texture painterly procedural blender 2025 brush strokes
10. painterly brush stroke normal map stylized material voronoi blender
11. stylized ground texture grass dirt blend heightmap tutorial 2025
12. текстура камня стилизация substance designer урок
13. texture peinte à la main substance designer stylisé toit
14. textura estilizada pintada a mano substance designer madera tutorial
15. stylized trim sheet roof wood stone substance painter 2025
16. GDC stylized texture art pipeline hand painted environment
17. stochastic texture tiling hide repetition terrain shader godot 4
18. breaking texture repetition stylized terrain macro variation
19. substance designer slope blur stylized stone chisel strokes
20. stylized painterly texture from procedural noise flood fill gradient
21. vertex color blend stylized stone moss godot 4 shader
22. material maker slope blur flood fill stylized 2025
23. Stylized Station Arcane style texture blender hand painted stone wall
24. Kuwahara filter texture painterly material bake
25. Material Maker tutorial español texturas estilizadas
26. Material Maker 教程 手绘 贴图
27. Материал Maker урок стилизованная текстура
28. histogram preserving tiling hex tiling shader tutorial godot
29. paint gradient ambient occlusion curvature into albedo stylized texture procedural
30. stylized terrain height blend painterly edges shader 2026
31. stylized wood grain knots planks substance designer 2026
32. thatched roof stylized material substance designer

## Video visti

| Video | Canale, data | Minuti utili | Che cosa mostrano i fotogrammi |
|---|---|---|---|
| [Painterly normals in Substance and Blender](https://www.youtube.com/watch?v=K2-r_pcbO1k) (11 min) | Celso Teixeira, 26/06/2026 | 0:17-0:50 perché; 3:01-4:31 si "sbaffa" la mappa delle normali in spazio oggetto; 7:08-8:52 risultato in Blender | 8:32: busto in Blender, grigio, ombre morbide con passaggi fusi; nodi a sinistra |
| [Make Your 3D look PAINTED with Hand Painted Normal Maps](https://www.youtube.com/watch?v=F_8u_Yg-v8o) (16 min) | Summer Day Studios, 23/11/2026 | 1:25-2:54 pennellate e graffi nel colore; 3:13-7:40 pennellate larghe nelle normali, con tinte prese da altri punti del modello | 7:40: elmo in Substance Painter, la superficie liscia diventa a facce, come pennellate in rilievo |
| [This Material Makes Any Texture Painterly](https://www.youtube.com/watch?v=AVf8bPOulkI) (25 min) | SouthernShotty, 05/09/2026 | 0:35-1:55 filtro tipo Kuwahara sulla texture (media della zona più uniforme attorno al punto), in due angoli fusi; poi costruzione dei nodi | 0:00: rana maga con materiali pittorici, vista intera e primo piano; 10:01: costruzione dei nodi |
| [Making Deadlock Style Textures In Material Maker](https://www.youtube.com/watch?v=XfMCpjomkSM) (7 min) | NoPoly, circa inizio 12/2026 | 1:02-3:44 bordi scheggiati: multi-warp della forma delle piastrelle con rumori Crystals e Voronoi, soglia; 3:52-5:53 tre strati di sbavature (directional warp, Kuwahara, slope blur); 6:01-6:57 colore | 6:31: grafo di Material Maker, sfera a scacchi rossa e chiara, riferimento dal gioco accanto |
| [how i make stylized materials in blender](https://www.youtube.com/watch?v=mNlL77U0IL8) (9 min) | lassyla, circa 08/2026 | 2:06-4:40 Voronoi Manhattan distorto da rumore basso e da rumore fitto in una sola direzione; 5:10-6:05 usa la posizione delle celle per spostare le normali | 7:01: sfera con sfumatura blu e macchie irregolari a tocchi; nodi sotto |
| [Stylized Scallop Wall](https://www.youtube.com/watch?v=yQK7iQgH4M0) (8 min) | canale non annotato dalla pagina (nei risultati di ricerca: Adayas Galvao), 23/12/2026 | solo un fotogramma, senza trascrizione | 7:29: Substance Designer, muro a scaglie con rilievo ben leggibile; niente da aggiungere ai nostri tetti a scaglie |

## Le 3 tecniche più promettenti

Tutte e tre si provano sulla libreria in `assets/art/environments/library3d/` e sul codice `tools/art/material_maker/lib3d/`.
In questo contenitore ci sono numpy e PIL, non scipy; Godot, Blender e Material Maker non li ho trovati (c'è lavapipe in `/opt`): per le viste nel motore vanno rimessi.

### 1. Pennellate dentro la mappa delle normali (video di Teixeira, Summer Day, lassyla)

- **Idea:** il rilievo è diviso in "tocchi" allungati; dentro ogni tocco la normale è quasi costante (quella del centro, un poco inclinata a caso), con bordi irregolari. La luce si spezza a facce, come una pennellata, e ha volume.
- **Prova:** script numpy, solo lettura, su `drystone_wall`, `boulder_mossy`, `cliff_sandstone`. Celle di Voronoi Manhattan ripetibili (avvolte ai bordi), coordinate distorte da un rumore largo e da uno fitto in una direzione; orientare i tocchi lungo le curve di livello dell'altezza; miscela 30-60% con la normale originale, rinormalizzata. Confronto prima e dopo con `lit()` di `build.py` a due direzioni di luce, poi un masso vero in Godot o Blender con sole radente, da vicino e a 10 m.
- **Atteso:** resa più "scolpita e dipinta" su roccia e pietra; nessuna memoria in più. Rischi: a distanza le mipmap la cancellano; troppo forte sembra plastica ammaccata o fa luccichii in movimento.
- **Da tenere presente:** Valerio ha scartato le "pennellate ancorate in lontananza" perché serve tridimensionalità. Qui le pennellate stanno nel rilievo e da vicino, ma va mostrato prima di estenderle.

### 2. Filtro Kuwahara cotto nelle texture (SouthernShotty, NoPoly)

- **Idea:** toglie la grana fine e lascia chiazze piatte con bordi netti, cioè l'aspetto "a pennello". Si cuoce nella texture: nel gioco non costa nulla. Material Maker ha già il nodo Kuwahara.
- **Prova:** funzione numpy con bordi avvolti (quattro quadranti, poi la variante a due angoli), raggio 4-12 px a 2048; applicarla al colore, e in seconda prova anche alle normali (rinormalizzando). Candidati: i suoli cuciti dalle tavole in `assets/art/environments/ground/`, `weathered_planks`, `thatch_layered`, `hollow_fieldstone`. Foglio 2x2 vicino, lontano, illuminato; poi una terra in Godot con la stessa inquadratura accanto alla tavola.
- **Atteso:** più vicino alle tavole dove oggi c'è "rumore" fotografico o generato; poco effetto sulle ricette GLSL già a campiture. Rischi: con raggio grande impasta le fughe sottili; l'altezza non va filtrata con lo stesso raggio senza controllo.
- Nel repository non ho trovato Kuwahara né slope blur.

### 3. Bordi scheggiati e sbavature colorate a strati (NoPoly, Material Maker)

- **Idea:** deformare la forma di mattoni, lastre o scandole con due o tre rumori a celle e tagliare a soglia: si ottengono scheggiature nette sugli spigoli. Sopra, tre famiglie di macchie direzionali passate per Kuwahara, ognuna con la sua tinta.
- **Prova:** su un solo materiale a elementi (`cedar_shingles`, `vales_slab` o `granite_setts`). Le ricette della libreria sono GLSL dentro un nodo shader: aggiungere la distorsione delle coordinate vicino alle fughe, che abbassa l'altezza e scopre il colore di fondo; poi `build.py <lavoro> <nome> --sheet`. Senza Material Maker si può fare una bozza in numpy partendo da `_albedo_height` e `_normal_rough`, ricavando le fughe dall'altezza.
- **Atteso:** pietre e tegole meno "da computer", leggibili anche a media distanza perché cambia la sagoma dei pezzi. Rischi: ripetizione visibile se le schegge sono troppo grandi; la filettatura chiara sugli spigoli (già provata e messa da parte) non va riproposta come parte di questa.

**Ordine consigliato:** 2 (la più semplice da scrivere), poi 1, poi 3.

## Scartato e perché

Guardati:
- **Muro a scaglie in Substance Designer:** un risultato, nessuna spiegazione letta; le scaglie le abbiamo (`slate_scales`, `cedar_shingles`).
- **Trasparenza ai bordi con Fresnel** (lassyla 6:36): funziona solo su forme tonde, lo dice l'autrice.
- **Normali in spazio oggetto su un modello intero** (Teixeira): non si applica alle texture ripetibili; si riprende solo l'idea dello sbaffo.
- **Pennellate a mano in Substance Painter:** manuale e con programma a pagamento; serve la versione procedurale.

Non aperti (giudizio dal solo titolo):
- Tutorial di tetti, assi e rocce in Substance Designer (3dEx, Poly Doorway, Kalyson e altri): programma a pagamento, materiali che la libreria ha già.
- Anti-ripetizione in Godot, Unity e Unreal: il README dei materiali prevede già detiling, variazione macro e doppia scala di Terrain3D; per hex tiling in Godot 4 non è emerso niente di solido (un video di quwatz_ e uno di Leo Haener-Pope, non guardati).
- Trim sheet e filo chiaro sugli spigoli: già annotati nei giri precedenti.
- Da riprendere eventualmente: "I Built Substance Designer's SLOPE BLUR node in Blender" (3DCEPTION), "How to Choose Colors for Stylized Textures" (Aysu, in coreano), "Create Trim Sheet textures with Material Maker" (Profesor Shader), "Stylized Trunk" e "Cracked Ground" (Minipoly, Material Maker).
